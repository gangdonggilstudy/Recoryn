"""DEF-FINALIZE-RECEIPT: management work renews a short deletion-history receipt at its refresh
points, so a long recover verification no longer leaves finalize_unfinished DEFERRED forever.

Sealed case-space build/def-finalize-receipt/case-space.md (23 rows, section 4) with addenda
r1..r4 (25 rows; r4 is build/def-finalize-receipt/r2/case-space-addendum-r4.md). The history
clock is the real clock plus one offset on both monotonic and UTC (continuity kept); offsets
change only at the sealed seams (verify_bundle, the health-phase and finalize-phase first
detail page, after a helper returns, a _manifest / write_manifest wrapper), never during a
history scan. Expected values are hand facts; the catalog is read with raw SELECTs.
"""

from __future__ import annotations

import json
import sqlite3
import sys
import threading
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import deletion_history as history_module
from recoryn.storage import library as library_module
from recoryn.storage.deletion_history import HistoryClockSample

pytestmark = pytest.mark.integration

FMT = AudioFormat(48000, 1)
LIFETIME_S = 30.0
MARGIN_S = 15.0  # hand value of the sealed M (case-space section 1.1)
NS = 1_000_000_000


def block(seq: int) -> PCMBlock:
    return PCMBlock("s1", "mic", "e1", seq, FMT, 4, bytes([seq, 0]) * 4, 1000 + seq, 2000 + seq)


def unfinished(library: Library, chunks: int = 3) -> None:
    """Session s1, INTERRUPTED, with ``chunks`` registered one-block chunks (4 frames each)."""
    library.create_session("s1")
    library.transition("s1", SessionState.RECORDING, 0)
    for seq in range(chunks):
        writer = ChunkWriter(library.root, block(seq), f"c{seq}")
        writer.append(block(seq))
        library.register_chunk(writer.seal())
    library.transition("s1", SessionState.INTERRUPTED, 1)


def raw(library: Library, sql: str) -> Any:
    with sqlite3.connect(library.db_path) as db:
        value = db.execute(sql).fetchone()
    db.close()
    return value


class ShiftClock:
    """Real time plus one offset on both clocks; span and precision stay the real ones."""

    def __init__(self) -> None:
        self.offset = 0

    def __call__(self) -> HistoryClockSample:
        now = HistoryClockSample.now()
        return HistoryClockSample(
            now.monotonic_ns + self.offset, now.utc_ns + self.offset, now.span_ns, now.precision_ns
        )


class Probe:
    """Records the refresh points and verify calls; runs the row's seam actions."""

    def __init__(self, library: Library, clock: ShiftClock, patch: pytest.MonkeyPatch) -> None:
        self.library, self.clock = library, clock
        self.sites: list[tuple[str, float | None, bool]] = []  # caller, life left, verified
        self.verifies = 0
        self.lock_states: list[tuple[bool, bool]] = []  # root free, no SQL section
        self.context: list[str] = []
        # (recover call number, bundle number inside that recover) -> seam action; a bundle
        # verified outside a recover (the manifest) never triggers one
        self.on_bundle: dict[tuple[int, int], Callable[[], None]] = {}
        self.recovers = 0
        self.after_helper: dict[str, Callable[[], None]] = {}
        self.on_details: dict[str, Callable[[], None]] = {}
        self.on_manifest: Callable[[], None] | None = None
        self.on_write_manifest: Callable[[], None] | None = None
        self.health: list[dict[str, Any]] = []
        self.verdicts: list[dict[str, Any]] = []  # health_recovery as _recover_session saw it
        self.write_manifests = 0
        self.points: list[tuple[str, float | None]] = []
        probe = self
        real_helper = Library._refresh_finalization_history
        real_verify = Library.verify_deletion_history
        real_bundle = library_module.verify_bundle
        real_details = Library.capture_health_details
        real_recover_health = Library._recover_capture_health
        real_finalize = Library._finalize_session
        real_manifest = Library._manifest
        real_write = Library.write_manifest
        real_recover = Library._recover_session
        bundles = [0]

        def helper(lib: Library) -> Any:
            caller = sys._getframe(1).f_code.co_name
            left = probe.left()
            probe.points.append(("helper:" + caller, left))
            before = probe.verifies
            try:
                return real_helper(lib)
            finally:
                probe.sites.append((caller, left, probe.verifies > before))
                action = probe.after_helper.pop(caller, None)
                if action is not None:
                    action()

        def verify(lib: Library, *args: Any, **kwargs: Any) -> Any:
            probe.verifies += 1
            mutex = getattr(lib._mutex, "_is_owned", lambda: False)
            probe.lock_states.append(
                (not mutex(), getattr(lib._sql_current, "value", None) is None)
            )
            return real_verify(lib, *args, **kwargs)

        def bundle(path: Path) -> Any:
            result = real_bundle(path)
            if probe.context and probe.context[-1] == "recover":
                bundles[0] += 1
                action = probe.on_bundle.pop((probe.recovers, bundles[0]), None)
                if action is not None:
                    action()
            return result

        def recover(lib: Library, session_id: str) -> Any:
            probe.recovers += 1
            bundles[0] = 0
            probe.context.append("recover")
            try:
                return real_recover(lib, session_id)
            finally:
                probe.context.pop()

        def details(lib: Library, *args: Any, **kwargs: Any) -> Any:
            where = probe.context[-1] if probe.context else ""
            action = probe.on_details.pop(where, None)
            if action is not None:
                action()
            return real_details(lib, *args, **kwargs)

        def recover_health(lib: Library, session_id: str) -> Any:
            probe.points.append(("recover_health", probe.left()))
            probe.context.append("health")
            try:
                value = real_recover_health(lib, session_id)
            finally:
                probe.context.pop()
            probe.health.append(value)
            if real_renewed is None:  # BASE: this is the verdict _recover_session records
                probe.verdicts.append(value)
            return value

        def finalize(lib: Library, *args: Any, **kwargs: Any) -> Any:
            probe.context.append("finalize")
            try:
                return real_finalize(lib, *args, **kwargs)
            finally:
                probe.context.pop()

        def manifest(lib: Library, *args: Any, **kwargs: Any) -> Any:
            if probe.context and probe.context[-1] == "finalize" and probe.on_manifest:
                action, probe.on_manifest = probe.on_manifest, None
                value = real_manifest(lib, *args, **kwargs)
                action()
                return value
            return real_manifest(lib, *args, **kwargs)

        def write(lib: Library, *args: Any, **kwargs: Any) -> Any:
            probe.write_manifests += 1
            value = real_write(lib, *args, **kwargs)
            if probe.on_write_manifest is not None and probe.context[-1:] == ["recover"]:
                action, probe.on_write_manifest = probe.on_write_manifest, None
                action()
            return value

        real_renewed = getattr(Library, "_renewed_capture_health", None)
        if real_renewed is not None:  # the candidate's verdict may come from the renewal step

            def renewed(lib: Library, session_id: str) -> Any:
                value = real_renewed(lib, session_id)
                probe.verdicts.append(value)
                return value

            patch.setattr(Library, "_renewed_capture_health", renewed)
        patch.setattr(Library, "_refresh_finalization_history", helper)
        patch.setattr(Library, "verify_deletion_history", verify)
        patch.setattr(library_module, "verify_bundle", bundle)
        patch.setattr(Library, "_recover_session", recover)
        patch.setattr(Library, "capture_health_details", details)
        patch.setattr(Library, "_recover_capture_health", recover_health)
        patch.setattr(Library, "_finalize_session", finalize)
        patch.setattr(Library, "_manifest", manifest)
        patch.setattr(Library, "write_manifest", write)

    def left(self) -> float | None:
        state = self.library._authority
        receipt = state.receipt
        if receipt is None:
            return None
        now = state.clock()
        elapsed = max(
            now.monotonic_ns - receipt.started.monotonic_ns + now.span_ns,
            now.utc_ns - receipt.started.utc_ns,
        )
        return LIFETIME_S - elapsed / NS

    def jump(self, seconds: float) -> None:
        self.clock.offset += int(seconds * NS)

    def set_left(self, target: float) -> None:
        left = self.left()
        assert left is not None
        self.jump(left - target)

    def renewed(self, caller: str) -> int:
        return sum(1 for site, _, verified in self.sites if site == caller and verified)


@pytest.fixture
def lab(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Any:
    clock = ShiftClock()
    library = Library(tmp_path / "library", history_clock=clock)
    unfinished(library)
    assert library.verify_deletion_history()["status"] == "READY"
    probe = Probe(library, clock, monkeypatch)
    try:
        yield library, probe
    finally:
        library.close()


def finalized_state(library: Library) -> str:
    return raw(library, "SELECT state FROM sessions WHERE session_id='s1'")[0]


# --- FR-1 / FR-1b / FR-1c: the long verification ----------------------------------------


def test_fr_01_a_long_verification_finalizes(lab: Any) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.jump(35)
    result = library.finalize_unfinished("s1")
    assert result["state"] == "FINALIZED" and result["chunk_count"] == 3
    assert result["frame_count"] == 12
    assert probe.renewed("_renewed_capture_health") == 1
    assert finalized_state(library) == "FINALIZED"


def test_fr_01b_a_retry_with_a_fresh_receipt_is_final(lab: Any) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.jump(35)
    library.finalize_unfinished("s1")
    assert library.verify_deletion_history()["status"] == "READY"  # CLI-like fresh start
    probe.on_bundle[(2, 3)] = lambda: probe.jump(35)
    again = library.finalize_unfinished("s1")
    assert again["already_finalized"] is True and again["finalized"] is True
    assert finalized_state(library) == "FINALIZED"


def test_fr_01c_an_expired_receipt_is_still_refused_at_admission(lab: Any) -> None:
    library, probe = lab
    probe.jump(35)  # direct Library use without a renewal: admission stays fail-closed
    before = raw(library, "SELECT state,state_version FROM sessions WHERE session_id='s1'")
    with pytest.raises(ValidationError, match="DELETION_HISTORY_UNAVAILABLE"):
        library.finalize_unfinished("s1")
    assert raw(library, "SELECT state,state_version FROM sessions WHERE session_id='s1'") == before
    assert probe.verifies == 0


# --- FR-2 / FR-2b / FR-3 / FR-4: refusals stay refusals -----------------------------------


@pytest.mark.parametrize("how", ["public-invalidate", "needs-fresh"])
def test_fr_02_an_invalidation_before_the_refresh_defers(lab: Any, how: str) -> None:
    library, probe = lab

    def invalidate() -> None:
        probe.jump(35)
        if how == "public-invalidate":
            library.invalidate_deletion_history()
        else:  # structural: the authority demands a fresh scan, the receipt object stays
            library._authority.needs_fresh = True

    probe.on_bundle[(1, 3)] = invalidate
    result = library.finalize_unfinished("s1")
    assert result["finalized"] is False
    assert result["health_recovery"]["code"] == "DELETION_HISTORY_UNAVAILABLE"
    assert probe.verifies == 0 and finalized_state(library) != "FINALIZED"


def test_fr_02b_an_invalidation_during_the_refresh_publishes_nothing(
    lab: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, probe = lab
    real = Library._verify_deletion_history_impl
    armed = [False]

    def impl(lib: Library, *args: Any, **kwargs: Any) -> Any:
        if armed[0]:
            armed[0] = False
            lib.invalidate_deletion_history()  # the receipt epoch moves under the scan
        return real(lib, *args, **kwargs)

    monkeypatch.setattr(Library, "_verify_deletion_history_impl", impl)

    def arm() -> None:
        probe.jump(35)
        armed[0] = True

    probe.on_bundle[(1, 3)] = arm
    result = library.finalize_unfinished("s1")
    assert result["finalized"] is False
    assert result["health_recovery"]["code"] == "DELETION_HISTORY_UNAVAILABLE"
    assert library.deletion_history_status()["status"] == "UNAVAILABLE"
    assert finalized_state(library) != "FINALIZED"


def test_fr_03_an_unreadable_journal_at_the_refresh_defers_and_keeps_the_manifest_step(
    lab: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, probe = lab
    real = library._read_journal
    broken = [False]

    def read_journal(*args: Any, **kwargs: Any) -> Any:
        if broken[0]:
            raise PermissionError("journal unreadable for this refresh")
        return real(*args, **kwargs)

    monkeypatch.setattr(library, "_read_journal", read_journal)

    def arm() -> None:
        # Addendum r2 R2-4: the receipt is still valid (10 s < M); only the refresh fails,
        # so going on to the health recovery (MR-4) would finalize.
        probe.set_left(10.0)
        broken[0] = True

    def heal() -> None:
        broken[0] = False

    probe.on_bundle[(1, 3)] = arm
    probe.after_helper["_renewed_capture_health"] = heal
    result = library.finalize_unfinished("s1")
    broken[0] = False
    assert result["finalized"] is False
    assert result["health_recovery"]["status"] == "DEFERRED"
    # Addendum r3 R3-2 (structural): a failed refresh stops before the health recovery;
    # the verifier's own invalidation makes going on (MR-4) defer too, so only this sees it.
    assert probe.health == []
    assert probe.write_manifests >= 1  # the manifest step still ran
    assert finalized_state(library) != "FINALIZED"


def test_fr_04_a_deletion_intent_still_refuses_after_a_refresh(lab: Any) -> None:
    library, probe = lab

    def intent() -> None:
        probe.jump(35)
        journal = library.root / "deletion-journal"
        journal.mkdir(exist_ok=True)
        (journal / "s1.json").write_text(
            json.dumps(
                {
                    "schema_version": 1,
                    "session_id": "s1",
                    "generation": 1,
                    "state": "DELETE_REQUESTED",
                }
            ),
            encoding="utf-8",
        )
        # Addendum r2 (DFS-01): the DB projection at the same seam, the two statements of
        # Library._project_intent in one transaction, so the history is consistent (BOTH).
        with sqlite3.connect(library.db_path) as db:
            db.execute(
                "INSERT INTO deleted_sessions VALUES('s1',1,'DELETE_PENDING') "
                "ON CONFLICT(session_id) DO UPDATE SET generation=excluded.generation"
            )
            db.execute("UPDATE sessions SET generation=1 WHERE session_id='s1'")
        db.close()

    probe.on_bundle[(1, 3)] = intent
    # Addendum r2 R2-3 (나): the one measured outcome. A same-session intent made during its
    # own recover is refused by the verifier (fail-closed); the DEFERRED reply's own state
    # read (get_session, as on BASE) then refuses with DELETE_PENDING. Risk: BASE agrees.
    with pytest.raises(StateConflict) as refused:
        library.finalize_unfinished("s1")
    assert refused.value.args == ("DELETE_PENDING",)
    assert probe.verdicts[-1:] == [
        {"status": "DEFERRED", "code": "DELETION_HISTORY_UNAVAILABLE", "has_unknown": True}
    ]
    assert finalized_state(library) != "FINALIZED"


def test_fr_04b_the_health_authority_still_decides_after_a_refresh(
    lab: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Addendum r2 R2-3 (나) 2: MR-5's row. The management health authority's deletion
    decision is injected (BOTH: a consistent intent); after the refresh it still refuses."""
    library, probe = lab
    real = library._job_authority_state

    def deciding() -> None:
        probe.jump(35)
        monkeypatch.setattr(
            library,
            "_job_authority_state",
            lambda session_id: "BOTH" if session_id == "s1" else real(session_id),
        )

    probe.on_bundle[(1, 3)] = deciding
    result = library.finalize_unfinished("s1")
    assert result["finalized"] is False
    assert probe.health[-1:] == [
        {"status": "DEFERRED", "code": "DELETE_PENDING", "has_unknown": True}
    ]
    assert result["health_recovery"] == probe.health[-1]
    assert finalized_state(library) != "FINALIZED"


# --- FR-5..FR-10: scope, threshold, locks, instance ---------------------------------------


def test_fr_05_a_recording_stop_never_refreshes(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from recoryn.app.recording import RecordingService

    clock = ShiftClock()
    with Library(tmp_path / "library", history_clock=clock) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="s")
        service.start()
        data = b"\x17\x22" * 4
        sample = PCMBlock("s", "mic", service.epochs["mic"], 0, FMT, 4, data, 0, 0, 0)
        assert service.submit(sample)
        service._defer_health()
        probe = Probe(library, clock, monkeypatch)
        clock.offset += int(31 * NS)  # the receipt expired: a capture scope needs none
        try:
            assert service.stop(timeout=60)["state"] == "FINALIZED"
        finally:
            service.join_writer()
        assert probe.verifies == 0
        assert all(not verified for _, _, verified in probe.sites)


def test_fr_06_a_fresh_receipt_is_not_refreshed(lab: Any) -> None:
    library, probe = lab
    result = library.finalize_unfinished("s1")
    assert result["state"] == "FINALIZED" and probe.verifies == 0


def test_fr_07_recover_session_recovers_the_health_too(lab: Any) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.jump(35)
    result = library.recover_session("s1")
    assert result["health_recovery"]["status"] != "DEFERRED"


def test_fr_08_a_concurrent_audit_does_not_defer(lab: Any) -> None:
    library, probe = lab
    outcome: list[str] = []

    def audit() -> None:
        probe.jump(35)  # the last jump, then the audit scans (sealed order)
        thread = threading.Thread(
            target=lambda: outcome.append(library.verify_deletion_history()["status"])
        )
        thread.start()
        thread.join(30)

    probe.on_bundle[(1, 3)] = audit
    result = library.finalize_unfinished("s1")
    assert outcome == ["READY"]
    assert result["state"] == "FINALIZED"


def test_fr_09_the_refresh_runs_off_root_and_outside_sql(lab: Any) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.jump(35)
    library.finalize_unfinished("s1")
    assert probe.lock_states and all(free and outside for free, outside in probe.lock_states)


def test_fr_10_another_instance_is_never_refreshed(lab: Any) -> None:
    library, probe = lab

    def other() -> None:
        probe.jump(35)
        library._authority.instance = "another-instance"  # structural injection

    probe.on_bundle[(1, 3)] = other
    result = library.finalize_unfinished("s1")
    assert result["finalized"] is False and probe.verifies == 0


# --- FR-11..FR-13 --------------------------------------------------------------------------


def test_fr_11_cli_finalize_succeeds_after_a_long_verification(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: Any
) -> None:
    from recoryn import cli

    root = tmp_path / "library"
    with Library(root) as library:
        unfinished(library)
    offset = [0]
    real_mono, real_utc = history_module._monotonic_ns, history_module._utc_ns
    monkeypatch.setattr(history_module, "_monotonic_ns", lambda: real_mono() + offset[0])
    monkeypatch.setattr(history_module, "_utc_ns", lambda: real_utc() + offset[0])
    real_bundle = library_module.verify_bundle
    calls = [0]

    def bundle(path: Path) -> Any:
        result = real_bundle(path)
        calls[0] += 1
        if calls[0] == 3:
            offset[0] += 35 * NS
        return result

    monkeypatch.setattr(library_module, "verify_bundle", bundle)
    code = cli.main(["--root", str(root), "finalize", "s1"])
    capsys.readouterr()
    assert code == 0


def test_fr_12_an_already_final_session_reports_final(lab: Any) -> None:
    library, probe = lab
    assert library.finalize_unfinished("s1")["state"] == "FINALIZED"
    probe.on_bundle[(2, 3)] = lambda: probe.jump(35)
    again = library.finalize_unfinished("s1")
    assert again["already_finalized"] is True and again["finalized"] is True


def test_fr_13_a_verifier_sqlite_error_defers_and_keeps_the_manifest_step(
    lab: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, probe = lab
    armed = [False]
    real = Library._verify_deletion_history_impl

    def impl(lib: Library, *args: Any, **kwargs: Any) -> Any:
        if armed[0]:
            raise sqlite3.OperationalError("injected verifier failure")
        return real(lib, *args, **kwargs)

    monkeypatch.setattr(Library, "_verify_deletion_history_impl", impl)

    def arm() -> None:
        probe.jump(35)
        armed[0] = True

    probe.on_bundle[(1, 3)] = arm
    result = library.finalize_unfinished("s1")
    armed[0] = False
    assert result["finalized"] is False
    assert result["health_recovery"] == {
        "status": "DEFERRED",
        "code": "HEALTH_RECOVERY_PENDING",
        "has_unknown": True,
    }
    assert probe.write_manifests >= 1
    with pytest.raises(ValidationError, match="DELETION_HISTORY_UNAVAILABLE"):
        # The next management call is refused at admission because the receipt expired
        # (+35 s above): the raw sqlite3 error is no known lane failure, so verify did not
        # invalidate the authority (addendum r4 R4-3).
        library.finalize_unfinished("s1")


# --- FR-14..FR-18: the threshold at all three refresh points ------------------------------


def test_fr_14_a_valid_but_short_receipt_is_renewed_before_the_health(lab: Any) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.set_left(1.0)
    probe.on_details["health"] = lambda: probe.jump(2.0)  # the health phase outlives 1 s
    result = library.finalize_unfinished("s1")
    first = next(
        left
        for point, left in probe.points
        if point in ("helper:_renewed_capture_health", "recover_health")
    )
    assert first is not None and 0.5 < first < 1.5  # the row's premise
    assert result["state"] == "FINALIZED"
    assert probe.renewed("_renewed_capture_health") == 1


@pytest.mark.parametrize(
    ("left", "renewals"),
    [pytest.param(MARGIN_S + 2, 0, id="FR-15a"), pytest.param(MARGIN_S - 2, 1, id="FR-15b")],
)
def test_fr_15_the_margin_boundary(lab: Any, left: float, renewals: int) -> None:
    library, probe = lab
    probe.on_bundle[(1, 3)] = lambda: probe.set_left(left)
    result = library.finalize_unfinished("s1")
    assert result["state"] == "FINALIZED"
    assert sum(1 for _, _, verified in probe.sites if verified) == renewals
    assert probe.renewed("_renewed_capture_health") == renewals


def test_fr_16_the_finalize_commit_point_renews_a_short_receipt(lab: Any) -> None:
    library, probe = lab
    probe.on_manifest = lambda: probe.set_left(1.0)  # right before the :4355 refresh point
    probe.after_helper["_finalize_session"] = lambda: probe.jump(2.0)
    result = library.finalize_unfinished("s1")
    left = next(left for site, left, _ in probe.sites if site == "_finalize_session")
    assert left is not None and 0.5 < left < 1.5  # the row's premise (addendum r4 R4-2)
    assert result["state"] == "FINALIZED"
    assert probe.renewed("_finalize_session") == 1


def test_fr_16b_the_commit_binding_refuses_a_changed_epoch(lab: Any) -> None:
    library, probe = lab
    probe.on_manifest = lambda: probe.set_left(1.0)

    def new_epoch() -> None:
        library.invalidate_deletion_history()
        assert library.verify_deletion_history()["status"] == "READY"  # valid, other epoch

    probe.after_helper["_finalize_session"] = new_epoch
    with pytest.raises(ValidationError, match="DELETION_HISTORY_UNAVAILABLE"):
        library.finalize_unfinished("s1")
    assert finalized_state(library) != "FINALIZED"


def test_fr_17_the_finalize_unfinished_point_renews_a_short_receipt(lab: Any) -> None:
    library, probe = lab
    probe.on_write_manifest = lambda: probe.set_left(1.0)  # the recover's manifest step
    probe.on_details["finalize"] = lambda: probe.jump(2.0)  # inside _finalize_session's pages
    result = library.finalize_unfinished("s1")
    left = next(left for site, left, _ in probe.sites if site == "finalize_unfinished")
    assert left is not None and 0.5 < left < 1.5  # the row's premise (addendum r4 R4-2)
    assert result["state"] == "FINALIZED"
    assert probe.renewed("finalize_unfinished") == 1


def test_fr_18_an_unexpected_verifier_error_propagates(
    lab: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    library, probe = lab
    armed = [False]
    real = Library._verify_deletion_history_impl

    def impl(lib: Library, *args: Any, **kwargs: Any) -> Any:
        if armed[0]:
            raise TypeError("injected verifier bug")
        return real(lib, *args, **kwargs)

    monkeypatch.setattr(Library, "_verify_deletion_history_impl", impl)

    def arm() -> None:
        probe.set_left(10.0)  # below M: the refresh runs and meets the bug
        armed[0] = True

    probe.on_bundle[(1, 3)] = arm
    pending = raw(library, "SELECT manifest_sync_pending FROM sessions WHERE session_id='s1'")
    with pytest.raises(TypeError, match="injected verifier bug"):
        library.finalize_unfinished("s1")
    armed[0] = False
    assert probe.write_manifests == 0  # no manifest step after an unexpected failure
    assert (
        raw(library, "SELECT manifest_sync_pending FROM sessions WHERE session_id='s1'") == pending
    )
    assert finalized_state(library) == "INTERRUPTED"


@pytest.mark.parametrize(
    ("name", "code"),
    [
        pytest.param("_AdmissionStalled", "REGISTRATION_ADMISSION_STALLED", id="FR-18b-admission"),
        pytest.param(
            "_PublicationStalled", "REGISTRATION_PUBLICATION_STALLED", id="FR-18b-publication"
        ),
        pytest.param("_HealthDeferred", "HEALTH_WRITE_DEFERRED", id="FR-18b-health"),
    ],
)
def test_fr_18b_a_stall_at_the_recover_refresh_propagates(
    lab: Any, monkeypatch: pytest.MonkeyPatch, name: str, code: str
) -> None:
    """FR-18b (addendum r4 R4-1, DFR-R1-01): a stall out of the recover refresh point is never
    a DEFERRED verdict: it propagates like FR-18 and no manifest step runs. Thrown at the helper
    boundary: inside the verifier, verify_deletion_history would catch it as a ValueError."""
    library, probe = lab
    stall = getattr(library_module, name)
    armed = [False]
    inner = Library._refresh_finalization_history  # the Probe's recorder around the helper

    def refresh(lib: Library) -> Any:
        if armed[0]:
            armed[0] = False
            raise stall(code)
        return inner(lib)

    monkeypatch.setattr(Library, "_refresh_finalization_history", refresh)
    probe.on_bundle[(1, 3)] = lambda: armed.__setitem__(0, True)  # the next helper call
    pending = raw(library, "SELECT manifest_sync_pending FROM sessions WHERE session_id='s1'")
    with pytest.raises(stall, match=code):
        library.finalize_unfinished("s1")
    assert probe.write_manifests == 0  # no manifest step after a stall
    assert (
        raw(library, "SELECT manifest_sync_pending FROM sessions WHERE session_id='s1'") == pending
    )
    assert finalized_state(library) == "INTERRUPTED"
