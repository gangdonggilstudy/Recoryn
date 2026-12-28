"""G09a a-2b1 unit rows (seal build/g-p09a/a2/seal/case-space.md c813ee1a, addendum r6).

The cooperative resource-use backend (S0) of `recoryn.storage._coordination`: anchor keys from
one stat source, the fixed per-user control namespace (LOCALAPPDATA redirected per test), real
LockFileEx S/X bytes shared in one process by counts and exclusive across processes, the header
and the normal-admission table of addendum r6 R6-3. Expectations are hand literals.
"""

from __future__ import annotations

import dataclasses
import json
import os
import sqlite3
import subprocess
import sys
from collections.abc import Iterator
from contextlib import closing, suppress
from pathlib import Path
from typing import Any

import pytest

from recoryn.app import maintenance as entry
from recoryn.domain import StateConflict, ValidationError
from recoryn.maintenance import (
    ControlReason,
    DatasetLayout,
    MaintenanceError,
    RolePath,
    control_reason,
)
from recoryn.storage import Library
from recoryn.storage import _coordination as c
from recoryn.storage import _library_db as ldb

pytestmark = pytest.mark.unit

BUSY = ("MAINTENANCE_BUSY",)
RESUME = ("MAINTENANCE_RESUME_REQUIRED",)
CONTROL = ("MAINTENANCE_CONTROL_UNAVAILABLE",)


@pytest.fixture
def control(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    base = tmp_path / "localappdata"
    base.mkdir()
    monkeypatch.setenv("LOCALAPPDATA", str(base))
    return base / "Recoryn" / "control" / "v1"


@pytest.fixture
def db(tmp_path: Path) -> Path:
    path = tmp_path / "data" / "library.sqlite"
    path.parent.mkdir()
    path.write_bytes(b"x")
    return path


@pytest.fixture(params=["alone", "foreign"])
def earlier_holder(
    request: pytest.FixtureRequest, control: Path, tmp_path_factory: pytest.TempPathFactory
) -> Iterator[Path | None]:
    """CF-02 (a-2b1 CI fix): a live holder that an earlier test left in this process's anchor
    registry, as in a CI shard run; the registry checks are about the test's own anchors only."""
    if request.param == "alone":
        yield None
        return
    other = tmp_path_factory.mktemp("earlier") / "held.sqlite"
    other.write_bytes(b"x")
    key = c._key_of_file(other)
    held = c._try_byte(key, c.USE_BYTE, exclusive=False)
    assert held is not None
    try:
        yield c._anchor_path(key)
    finally:
        held.release()


class FakeClock:
    def __init__(self) -> None:
        self.now = 100.0

    def clock(self) -> float:
        return self.now

    def wait(self, seconds: float) -> None:
        self.now += seconds


def args(error: pytest.ExceptionInfo[StateConflict]) -> tuple[object, ...]:
    return error.value.args


def test_s0_key_is_the_physical_file_not_the_path_string(db: Path) -> None:
    """ID-01 basis (decisions a-2b r1 BQ-4): a case alias is the same (volume, file) key."""
    key = c._key_of_file(db)
    alias = Path(str(db).upper())
    assert str(alias) != str(db)
    assert c._key_of_file(alias) == key
    assert key.kind == "DB" and c._key_of_directory(db.parent).kind == "DIR"
    assert c._key_of_directory(db.parent) != c._AnchorKey(key.volume_id, key.file_id, "DIR")
    assert len(key.name()) == 64 and key.encoded().startswith((2).to_bytes(4, "big") + b"v1")


def test_s0_missing_localappdata_is_a_closed_refusal(
    db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HC-04 basis (addendum r6 R6-3): not MAINTENANCE_BUSY; the cause is the environment
    (addendum r7 R7-1)."""
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    with pytest.raises(StateConflict) as refused:
        c._admission_state(c._key_of_file(db), deadline=c._backend_clock() + 1)
    assert args(refused) == CONTROL
    assert control_reason(refused.value) is ControlReason.NAMESPACE_UNAVAILABLE


def test_s0_shared_bytes_count_in_one_process(
    control: Path, db: Path, earlier_holder: Path | None
) -> None:
    before = set(c._anchors)  # CF-02: what earlier tests still hold is not this test's
    key = c._key_of_file(db)
    deadline = c._backend_clock() + 1
    first = c._take_byte(key, c.USE_BYTE, exclusive=False, deadline=deadline)
    second = c._take_byte(key, c.USE_BYTE, exclusive=False, deadline=deadline)
    assert c._try_byte(key, c.USE_BYTE, exclusive=True) is None  # S held: no X
    admission = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)  # other bytes independent
    assert admission is not None
    admission.release()
    first.release()
    assert c._try_byte(key, c.USE_BYTE, exclusive=True) is None  # one S still held
    second.release()
    exclusive = c._try_byte(key, c.USE_BYTE, exclusive=True)
    assert exclusive is not None
    exclusive.release()
    assert set(c._anchors) == before  # the last holder closed the shared handle
    assert earlier_holder is None or earlier_holder in c._anchors
    assert (control / (key.name() + ".anchor")).exists()  # the file stays (no GC)


CHILD = """
import os, sys
os.environ["LOCALAPPDATA"] = sys.argv[1]
from pathlib import Path
from recoryn.storage import _coordination as c
key = c._key_of_file(Path(sys.argv[2]))
held = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)
print("X" if held is not None else "FAIL", flush=True)
sys.stdin.readline()
"""


def test_s0_exclusive_admission_in_another_process_makes_normal_admission_busy(
    control: Path, db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A live maintenance elsewhere holds byte 0 X: a normal admission retries inside the
    remaining budget, then MAINTENANCE_BUSY at the deadline (fake clock); after the holder
    leaves, the same admission succeeds."""
    clock = FakeClock()
    monkeypatch.setattr(c, "_backend_clock", clock.clock)
    monkeypatch.setattr(c, "_backend_wait", clock.wait)
    tree_src = str(Path(c.__file__).resolve().parents[2])  # the tree under test (r10 S3-2)
    child = subprocess.Popen(
        [sys.executable, "-c", CHILD, str(control.parents[2]), str(db)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, "PYTHONPATH": tree_src},
    )
    assert child.stdout is not None and child.stdin is not None
    try:
        assert child.stdout.readline().strip() == "X"
        key = c._key_of_file(db)
        with pytest.raises(StateConflict) as refused:
            c._admission_state(key, deadline=clock.now + 10.0)
        assert args(refused) == BUSY
        assert clock.now >= 110.0  # the whole remaining budget, no new 10 s
    finally:
        child.stdin.write("\n")
        child.stdin.flush()
        child.wait(timeout=30)
        child.stdin.close()
        child.stdout.close()
    c._admission_state(c._key_of_file(db), deadline=clock.now + 1.0)  # OPEN/0: no header


def write_header(control: Path, key: c._AnchorKey, state: str, generation: int = 1) -> Path:
    admission = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)
    assert admission is not None
    try:
        c._write_header(key, c._Header(key.encoded().hex(), "n" * 32, generation, state), admission)
    finally:
        admission.release()
    return control / (key.name() + ".header")


def test_s0_header_write_needs_admission_x(control: Path, db: Path) -> None:
    key = c._key_of_file(db)
    shared = c._try_byte(key, c.ADMISSION_BYTE, exclusive=False)
    assert shared is not None
    try:
        with pytest.raises(ValidationError) as refused:  # misuse, not a control state (r7 R7-1)
            c._write_header(key, c._Header(key.encoded().hex(), "n", 1, "OPEN"), shared)
        assert refused.value.args == ("MAINTENANCE_AUTHORITY_INVALID",)
    finally:
        shared.release()
    assert not (control / (key.name() + ".header")).exists()


@pytest.mark.parametrize(
    ("case", "expected"),
    [
        ("OPEN", None),
        ("CLOSED", RESUME),
        ("NOT_JSON", CONTROL),
        ("INTEGRITY", CONTROL),
        ("OTHER_KEY", CONTROL),
        ("EXTRA_FIELD", CONTROL),
    ],
)
def test_s0_normal_admission_reads_the_header(
    control: Path, db: Path, case: str, expected: tuple[str, ...] | None
) -> None:
    """Addendum r6 R6-3 table: OPEN admits; CLOSED with no live holder needs a resume; a
    damaged header is a closed refusal, never repaired (its bytes stay)."""
    key = c._key_of_file(db)
    header = write_header(control, key, "CLOSED" if case == "CLOSED" else "OPEN")
    if case != "OPEN" and case != "CLOSED":
        value = json.loads(header.read_text("utf-8"))
        if case == "NOT_JSON":
            header.write_bytes(b"{")
        else:
            if case == "INTEGRITY":
                value["generation"] = 2
            elif case == "OTHER_KEY":
                value["original_key"] = "00"
            else:
                value["extra"] = 1
            header.write_text(json.dumps(value), "utf-8")
    before = header.read_bytes()
    if expected is None:
        c._admission_state(key, deadline=c._backend_clock() + 1.0)
    else:
        with pytest.raises(StateConflict) as refused:
            c._admission_state(key, deadline=c._backend_clock() + 1.0)
        assert args(refused) == expected
        cause = ControlReason.HEADER_CORRUPT if expected == CONTROL else None
        assert control_reason(refused.value) is cause  # addendum r7 R7-1
    assert header.read_bytes() == before


def tree(base: Path) -> list[tuple[str, int, bytes]]:
    return [
        (
            path.relative_to(base).as_posix(),
            path.is_dir(),
            b"" if path.is_dir() else path.read_bytes(),
        )
        for path in sorted(base.rglob("*"))
    ]


@pytest.mark.parametrize("row", ["CV-01", "CV-02", "CV-03", "CV-04", "CV-05"])
def test_c0_control_read_creates_nothing(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, db: Path, row: str
) -> None:
    """Addendum r7 R7-4: the C0 read reports the durable control state and creates no file or
    directory (no mkdir, anchor, lock or temporary file)."""
    base = tmp_path / "localappdata"
    base.mkdir()
    monkeypatch.setenv("LOCALAPPDATA", str(base))
    key = c._key_of_file(db)
    namespace = base / "Recoryn" / "control" / "v1"
    if row == "CV-02":
        c._try_byte(key, c.ADMISSION_BYTE, exclusive=False).release()  # type: ignore[union-attr]
        assert (namespace / (key.name() + ".anchor")).exists()
    elif row in ("CV-03", "CV-04"):
        write_header(namespace, key, "CLOSED", 4)
        if row == "CV-04":
            (namespace / (key.name() + ".header")).write_bytes(b"{")
    elif row == "CV-05":
        monkeypatch.delenv("LOCALAPPDATA")
    before = tree(base)
    if row in ("CV-04", "CV-05"):
        with pytest.raises(StateConflict) as refused:
            c._peek_control(key)
        assert args(refused) == CONTROL
        expected = {
            "CV-04": ControlReason.HEADER_CORRUPT,
            "CV-05": ControlReason.NAMESPACE_UNAVAILABLE,
        }
        assert control_reason(refused.value) is expected[row]
    else:
        view = c._peek_control(key)
        assert (view.state, view.generation) == {
            "CV-01": ("OPEN", 0),
            "CV-02": ("OPEN", 0),
            "CV-03": ("CLOSED", 4),
        }[row]
    assert tree(base) == before
    if row == "CV-01":
        assert not (base / "Recoryn").exists()


class OtherConflict(StateConflict):
    pass


def test_control_reason_reads_only_the_exact_refusal() -> None:
    """MAG-72 pair (addendum r7 R7-1/R7-9): the reader gives a value only for the exact type
    with args (code,) and a closed ControlReason; message text is never read."""
    exact = c._control_refusal(ControlReason.HEADER_UNREADABLE)
    assert type(exact) is StateConflict and exact.args == CONTROL
    assert control_reason(exact) is ControlReason.HEADER_UNREADABLE
    plain = StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")
    assert control_reason(plain) is None
    for wrong in (
        OtherConflict("MAINTENANCE_CONTROL_UNAVAILABLE"),
        StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE", "HEADER_CORRUPT"),
        StateConflict("MAINTENANCE_BUSY"),
        ValidationError("MAINTENANCE_CONTROL_UNAVAILABLE"),
    ):
        wrong.control_reason = ControlReason.HEADER_CORRUPT  # type: ignore[attr-defined]
        assert control_reason(wrong) is None
    plain.control_reason = "HEADER_CORRUPT"  # type: ignore[attr-defined]
    assert control_reason(plain) is None  # a plain string is not the closed enum


# --- S1-S3 authority API (canonical §3 :852-858) ---------------------------------------------

INVALID = ("MAINTENANCE_AUTHORITY_INVALID",)


def birth_of(path: Path) -> tuple[c._BirthReservation, c._BoundUse, c._EffectPermit]:
    reservation = c._reserve_birth(
        c.ProducerKind.LIBRARY_CONTROL, c.BirthCandidate(path.parent, path.name, "library")
    )
    prepared = c._acquire_use(reservation, remaining=1.0)
    use = c._revalidate_use(prepared)
    permit = c._admit_effect(use, c.EffectKind.BIRTH, remaining=1.0)
    return reservation, use, permit


def test_s1_existing_file_birth_holds_use_until_the_real_close(control: Path, db: Path) -> None:
    reservation, use, permit = birth_of(db)
    key = c._key_of_file(db)
    assert use.key == key and c._pending_births  # one pending primary birth
    assert c._try_byte(key, c.ADMISSION_BYTE, exclusive=True) is None  # the effect cut holds S
    c._validate_fast(permit, use.nonce, c.EffectKind.BIRTH)
    c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce))
    assert not c._pending_births and reservation.state == "DONE"
    admission = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)  # the cut is over
    assert admission is not None
    admission.release()
    assert c._try_byte(key, c.USE_BYTE, exclusive=True) is None  # the use is still held
    c._close_use(use, c._ActualCloseReceipt(use.nonce))
    exclusive = c._try_byte(key, c.USE_BYTE, exclusive=True)
    assert exclusive is not None
    exclusive.release()


def test_s1_missing_file_birth_binds_the_created_file(control: Path, tmp_path: Path) -> None:
    """ID-04 basis: the nearest existing parent's use S + namespace X until the created file's
    actual key is bound; no path-only rebind."""
    path = tmp_path / "new" / "deeper" / "jobs.sqlite"
    reservation, use, permit = birth_of(path)
    parent_key = c._key_of_directory(tmp_path)
    assert use.key == parent_key
    assert c._try_byte(parent_key, c.NAMESPACE_BYTE, exclusive=False) is None  # namespace X
    with pytest.raises(StateConflict) as second:  # one primary pending birth
        c._reserve_birth(
            c.ProducerKind.JOB_ATTEMPT, c.BirthCandidate(path.parent, path.name, "library")
        )
    assert args(second) == BUSY
    path.parent.mkdir(parents=True)
    path.write_bytes(b"db")
    c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce, path))
    assert use.key == c._key_of_file(path) == reservation.target_key
    namespace = c._try_byte(parent_key, c.NAMESPACE_BYTE, exclusive=True)
    assert namespace is not None  # released after the bind
    namespace.release()
    c._close_use(use, c._ActualCloseReceipt(use.nonce))


def test_s1_parent_replaced_before_the_pin_is_busy_without_rebind(
    control: Path, tmp_path: Path, earlier_holder: Path | None
) -> None:
    """ID-05 basis: the parent sampled at reservation (P17) is replaced before the use is
    acquired (P18); revalidation refuses with BUSY and binds nothing."""
    before = set(c._anchors)  # CF-02
    parent = tmp_path / "p"
    parent.mkdir()
    reservation = c._reserve_birth(
        c.ProducerKind.JOB_ATTEMPT, c.BirthCandidate(parent, "jobs.sqlite", "jobs")
    )
    parent.rename(tmp_path / "p17")
    parent.mkdir()  # P18 at the same path
    prepared = c._acquire_use(reservation, remaining=1.0)
    with pytest.raises(StateConflict) as refused:
        c._revalidate_use(prepared)
    assert args(refused) == BUSY
    assert not c._pending_births and not (parent / "jobs.sqlite").exists()
    assert set(c._anchors) == before
    assert earlier_holder is None or earlier_holder in c._anchors


@pytest.mark.parametrize("api", ["acquire", "revalidate", "admit", "validate", "finish", "close"])
def test_s1_forged_or_old_epoch_objects_grant_nothing(
    control: Path, db: Path, monkeypatch: pytest.MonkeyPatch, api: str
) -> None:
    """MAG-30..56 instance guards: a same-field copy, or an object of an old issuer (a new
    root epoch), is refused with the closed authority error."""
    import dataclasses

    reservation, use, permit = birth_of(db)
    original_issuer = c._issuer
    completed = False
    try:  # addendum r20: a failing row (a mutant) leaves no birth or lock behind
        forged = {
            "acquire": lambda: c._acquire_use(dataclasses.replace(reservation), remaining=1.0),
            "revalidate": lambda: c._revalidate_use(
                c._PreparedUse(c._issuer, "n", reservation, [])
            ),
            "admit": lambda: c._admit_effect(dataclasses.replace(use), c.EffectKind.BIRTH),
            "validate": lambda: c._validate_fast(
                dataclasses.replace(permit), use.nonce, c.EffectKind.BIRTH
            ),
            "finish": lambda: c._finish_effect(
                dataclasses.replace(permit), c._ActualEffectReceipt(permit.nonce)
            ),
            "close": lambda: c._close_use(
                dataclasses.replace(use), c._ActualCloseReceipt(use.nonce)
            ),
        }[api]
        assert _refusal(forged) == INVALID
        monkeypatch.setattr(c, "_issuer", c._Issuer())  # a new root epoch
        old = {
            "acquire": lambda: c._acquire_use(reservation, remaining=1.0),
            "revalidate": lambda: c._revalidate_use(
                c._PreparedUse(reservation.issuer, "n", reservation, [])
            ),
            "admit": lambda: c._admit_effect(use, c.EffectKind.BIRTH),
            "validate": lambda: c._validate_fast(permit, use.nonce, c.EffectKind.BIRTH),
            "finish": lambda: c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce)),
            "close": lambda: c._close_use(use, c._ActualCloseReceipt(use.nonce)),
        }[api]
        assert _refusal(old) == INVALID
        completed = True
    finally:
        monkeypatch.setattr(c, "_issuer", original_issuer)  # not undo(): keep LOCALAPPDATA
        if completed:
            c._abort_birth(reservation, use, permit)
        else:  # a mutant may already have released a part: give back what is left
            for part in ((None, None, permit), (None, use, None), (reservation, None, None)):
                with suppress(Exception):
                    c._abort_birth(*part)


@pytest.mark.parametrize("api", ["validate", "finish", "close"])
def test_s1_wrong_nonce_is_refused(control: Path, db: Path, api: str) -> None:
    """MAG-50..56 nonce guards: the right object with another nonce grants nothing."""
    reservation, use, permit = birth_of(db)
    call = {
        "validate": lambda: c._validate_fast(permit, "0" * 32, c.EffectKind.BIRTH),
        "finish": lambda: c._finish_effect(permit, c._ActualEffectReceipt("0" * 32)),
        "close": lambda: c._close_use(use, c._ActualCloseReceipt("0" * 32)),
    }[api]
    with pytest.raises(ValidationError) as refused:
        call()
    assert refused.value.args == INVALID
    c._abort_birth(reservation, use, permit)


def _refusal(call: Any) -> tuple[object, ...]:
    """The refusal's args; a wrongly granted object (a mutant) first gives back what it holds,
    so the row fails with no leaked lock and no error."""
    try:
        granted = call()
    except ValidationError as error:
        return tuple(error.args)
    if isinstance(granted, c._PreparedUse):
        c._release_all(granted.locks)
    elif isinstance(granted, c._BoundUse):
        c._abort_birth(None, granted, None)
    elif isinstance(granted, c._EffectPermit):
        c._abort_birth(None, None, granted)  # addendum r20: a wrongly admitted effect
    return ("GRANTED",)


def _use_free(db: Path) -> bool:
    """No use S is held on the db key: its use X can be taken right now (and is given back)."""
    exclusive = c._try_byte(c._key_of_file(db), c.USE_BYTE, exclusive=True)
    if exclusive is None:
        return False
    exclusive.release()
    return True


@pytest.mark.parametrize("row", ["AG-01", "AG-02", "RG-01"])
def test_mag_guard_isolated(
    control: Path, db: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    """Addendum r18 (MAG-32..34 after HEAVY hv1): one guard part at a time, on an object that is
    still usable, so the state and used checks cannot hide a missing part. AG-01: a same-field
    copy of a RESERVED reservation (identity alone would pass it, MAG-33). AG-02: a RESERVED
    reservation of an old root epoch (its own issuer's set alone would pass it, MAG-32). RG-01:
    an issued prepared use of an old root epoch (MAG-34). The original then proceeds normally."""
    reservation = c._reserve_birth(
        c.ProducerKind.LIBRARY_CONTROL, c.BirthCandidate(db.parent, db.name, "library")
    )
    original_issuer = c._issuer
    prepared: c._PreparedUse | None = None
    use: c._BoundUse | None = None
    permit: c._EffectPermit | None = None
    try:
        if row == "AG-01":
            copy = dataclasses.replace(reservation)
            assert _refusal(lambda: c._acquire_use(copy, remaining=1.0)) == INVALID
            assert reservation.state == "RESERVED" and _use_free(db)
        elif row == "AG-02":
            monkeypatch.setattr(c, "_issuer", c._Issuer())  # a new root epoch
            assert _refusal(lambda: c._acquire_use(reservation, remaining=1.0)) == INVALID
            monkeypatch.setattr(c, "_issuer", original_issuer)  # not undo(): keep LOCALAPPDATA
            assert reservation.state == "RESERVED" and _use_free(db)
        else:
            issued = prepared = c._acquire_use(reservation, remaining=1.0)
            held = list(issued.locks)
            monkeypatch.setattr(c, "_issuer", c._Issuer())  # a new root epoch
            assert _refusal(lambda: c._revalidate_use(issued)) == INVALID
            monkeypatch.setattr(c, "_issuer", original_issuer)  # not undo(): keep LOCALAPPDATA
            assert not issued.used and issued.locks == held and not _use_free(db)  # no bind
        if prepared is None:
            prepared = c._acquire_use(reservation, remaining=1.0)  # the original still works
        use = c._revalidate_use(prepared)
        permit = c._admit_effect(use, c.EffectKind.BIRTH, remaining=1.0)
    finally:  # addendum r19: a failing row (a mutant) leaves no birth or lock behind
        monkeypatch.setattr(c, "_issuer", original_issuer)  # not undo(): keep LOCALAPPDATA
        if use is None and prepared is not None:
            c._release_all(prepared.locks)  # a prepared use that was never bound
        c._abort_birth(reservation, use, permit)
    assert _use_free(db) and not c._pending_births


# --- S11 completeness seal and S4 C1 (design-s4-s11.md) ----------------------------------


def born(path: Path, kind: c.ProducerKind = c.ProducerKind.LIBRARY_CONTROL) -> c._BirthScope:
    scope = c._birth_open(kind, path, "library")
    c._birth_finish(scope)
    return scope


def test_s11_seal_needs_known_and_covered_participants(control: Path, db: Path) -> None:
    key = c._key_of_file(db)
    with pytest.raises(StateConflict) as unknown:  # REG-01 basis: no participant here
        c._seal_completeness(frozenset({key}), domain="CORE")
    assert args(unknown) == BUSY
    scope = born(db)
    c._expect(scope.use, c.ProducerKind.JOB_ATTEMPT)
    with pytest.raises(StateConflict) as partial:  # REG-03 basis: an expected peer missing
        c._seal_completeness(frozenset({key}), domain="CORE")
    assert args(partial) == BUSY
    peer = born(db, c.ProducerKind.JOB_ATTEMPT)
    seal = c._seal_completeness(frozenset({key}), domain="CORE")  # the positive control
    assert seal.keys == frozenset({key}) and seal.domain == "CORE"
    c._birth_close(peer)
    with pytest.raises(StateConflict) as stale:  # REG-05 basis: a participant changed
        c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    assert args(stale) == BUSY
    c._birth_close(scope)


def test_s4_c1_closes_admission_and_publishes_closed_header(control: Path, db: Path) -> None:
    key = c._key_of_file(db)
    scope = born(db)
    seal = c._seal_completeness(frozenset({key}), domain="CORE")
    with pytest.raises(StateConflict) as other:  # REG-04 basis: another physical set
        c._prepare_freeze(
            seal, request=frozenset({key, c._key_of_directory(db.parent)}), entry="CORE"
        )
    assert args(other) == BUSY
    with pytest.raises(StateConflict) as operating:  # REG-07 basis: the domain differs
        c._prepare_freeze(seal, request=frozenset({key}), entry="OPERATING")
    assert args(operating) == BUSY
    preparation = c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    assert not (control / (key.name() + ".header")).exists()  # no header advance in prepare
    owner = c._commit_c1(preparation, seal)
    header = c._read_header(key)
    assert header is not None and (header.state, header.generation) == ("CLOSED", 1)
    assert owner.accepted[key] == frozenset({scope.use})
    with pytest.raises(StateConflict) as birth:  # CT-B basis: the gate is closed
        c._reserve_birth(c.ProducerKind.JOB_ATTEMPT, c.BirthCandidate(db.parent, db.name, "jobs"))
    assert args(birth) == BUSY
    with pytest.raises(StateConflict) as effect:
        c._admit_effect(scope.use, c.EffectKind.WORK_ACCEPT, remaining=0.05)
    assert args(effect) == BUSY
    c._release_c1(owner)
    header = c._read_header(key)
    assert header is not None and (header.state, header.generation) == ("OPEN", 2)
    permit = c._admit_effect(scope.use, c.EffectKind.WORK_ACCEPT, remaining=1.0)
    c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce))
    c._birth_close(scope)


def test_s4_pending_birth_or_effect_cut_makes_prepare_busy(control: Path, db: Path) -> None:
    """CT-A basis: a birth reservation (RAM) or an effect cut (admission S) wins the cut; the
    aborted preparation is never reused and the header stays OPEN/g (FX-AB basis)."""
    key = c._key_of_file(db)
    scope = born(db)
    seal = c._seal_completeness(frozenset({key}), domain="CORE")
    reservation = c._reserve_birth(
        c.ProducerKind.JOB_ATTEMPT, c.BirthCandidate(db.parent, db.name, "jobs")
    )
    with pytest.raises(StateConflict) as pending:
        c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    assert args(pending) == BUSY
    c._abort_birth(reservation, None, None)
    permit = c._admit_effect(scope.use, c.EffectKind.WORK_ACCEPT, remaining=1.0)
    with pytest.raises(StateConflict) as cut:
        c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    assert args(cut) == BUSY
    c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce))
    preparation = c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    c._abort_freeze(preparation)
    with pytest.raises(ValidationError) as reused:
        c._commit_c1(preparation, seal)
    assert reused.value.args == INVALID
    assert c._read_header(key) is None  # still OPEN/0
    again = c._admit_effect(scope.use, c.EffectKind.WORK_ACCEPT, remaining=1.0)  # fresh permit
    c._finish_effect(again, c._ActualEffectReceipt(again.nonce))
    c._birth_close(scope)


# --- addendum r8: session namespace (CF), S12 observation (OB), REG rows, MAG pairs ----------


def test_session_control_namespace_is_redirected(tmp_path_factory: pytest.TempPathFactory) -> None:
    """CF-01 (addendum r8 R8-2): with no fixture of its own, a test sees the per-session
    LOCALAPPDATA below basetemp (the runner's own value lies outside basetemp)."""
    base = Path(os.environ["LOCALAPPDATA"]).resolve()
    assert base.is_relative_to(tmp_path_factory.getbasetemp().resolve())
    assert base.is_dir()


def sqlite_file(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as made:
        made.execute("CREATE TABLE t(x)")
        made.commit()
    return path


@pytest.mark.parametrize("row", ["OB-01", "OB-02", "OB-03", "OB-04", "OB-05"])
def test_s12_coordinator_observation(control: Path, tmp_path: Path, row: str) -> None:
    """Addendum r8 R8-6: the coordinator state of one DB, read only; never a new coordinator."""
    root = tmp_path / "root"
    if row == "OB-05":
        seen = ldb._observe(root / "library.sqlite")
        assert (seen.state, seen.owners, seen.quiescent) == ("ABSENT", 0, True)
        return
    if row == "OB-01":
        path = sqlite_file(root / "plain.sqlite")
        before = dict(ldb._coordinators)
        seen = ldb._observe(path)
        assert (seen.state, seen.owners, seen.quiescent) == ("ABSENT", 0, True)
        assert dict(ldb._coordinators) == before  # nothing registered by the read
        return
    if row == "OB-04":
        path = sqlite_file(root / "plain.sqlite")
        made = ldb._coordinator_for(path)
        assert (ldb._observe(path).state, ldb._observe(path).owners) == ("LIVE", 0)
        made.begin_close()
        assert ldb._observe(path).state == "CLOSING" and not ldb._observe(path).quiescent
        made.retire()
        assert ldb._observe(path).state == "RETIRED" and ldb._observe(path).quiescent
        return
    library = Library(root)
    try:
        seen = ldb._observe(root / "library.sqlite")
        assert seen.state == "LIVE" and seen.owners >= 1 and not seen.quiescent
    finally:
        library.close()
    if row == "OB-03":
        assert ldb._observe(root / "library.sqlite").quiescent


REG_ROWS = [
    "G09a-GS05-REG-01",
    "G09a-GS05-REG-02",
    "G09a-GS05-REG-03",
    "G09a-GS05-REG-04",
    "G09a-GS05-REG-05",
    "G09a-GS05-REG-07",
]


def facade_for(root: Path, db: Path) -> entry.MaintenanceFacade:
    layout = DatasetLayout(root, (RolePath("jobs", db),))
    return entry._assemble_core(layout, factory=entry._core_factory())


def request(db: Path) -> frozenset[c._AnchorKey]:
    return frozenset({c._key_of_file(db), c._key_of_directory(db.parent)})


def closed(error: pytest.ExceptionInfo[MaintenanceError]) -> tuple[object, object, object]:
    return (error.value.code, error.value.phase, error.value.disposition)


@pytest.mark.parametrize("row", REG_ROWS)
def test_registration_completion_binding(control: Path, tmp_path: Path, row: str) -> None:
    """GS05 REG (canonical :1172-1178, work-reg-literal.txt): only a complete, current, same
    domain registry seal admits C1; caller claims, foreign or old seals and another domain are
    MAINTENANCE_BUSY with no retire, header, before-image or DDL; owners and handles stay."""
    root = tmp_path / "root"
    db = sqlite_file(root / "jobs.sqlite")
    data = db.read_bytes()
    facade = facade_for(root, db)
    handle = sqlite3.connect(db)  # an existing owner's handle, kept through the refusal
    try:
        if row in ("G09a-GS05-REG-01", "G09a-GS05-REG-02"):
            claim: object = None if row.endswith("01") else [True, []]
            with pytest.raises(MaintenanceError) as refused:  # UNKNOWN: no participant here
                entry._close_admission(facade, claimed_complete=claim)
            assert closed(refused) == ("MAINTENANCE_BUSY", None, None)
        elif row == "G09a-GS05-REG-03":
            j = born(db, c.ProducerKind.JOB_ATTEMPT)
            c._expect(j.use, c.ProducerKind.GATEWAY_HANDOFF)  # the registered producer expects B
            with pytest.raises(StateConflict) as partial:
                c._seal_completeness(request(db), domain="CORE")
            assert args(partial) == BUSY
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(facade)
            assert closed(refused) == ("MAINTENANCE_BUSY", None, None)
            b = born(db, c.ProducerKind.GATEWAY_HANDOFF)  # only the coverage differs
            seal = c._seal_completeness(request(db), domain="CORE")
            assert seal.keys == request(db)
            c._birth_close(b)
            c._birth_close(j)
        elif row == "G09a-GS05-REG-04":
            other_root = tmp_path / "other"
            other = sqlite_file(other_root / "jobs.sqlite")
            foreign_owner = born(other)
            foreign = c._seal_completeness(request(other), domain="CORE")  # genuine, root A
            mine = born(db)
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(facade, seal=foreign)
            assert closed(refused) == ("MAINTENANCE_BUSY", None, None)
            assert c._read_header(c._key_of_file(other)) is None  # foreign DB untouched
            assert not foreign_owner.use.closed
            c._birth_close(mine)
            c._birth_close(foreign_owner)
        elif row == "G09a-GS05-REG-05":
            first = born(db)
            old = c._seal_completeness(request(db), domain="CORE")  # epoch n
            c._birth_close(first)
            replacement = born(db)  # the participant instance is replaced: epoch n+2
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(facade, seal=old)
            assert closed(refused) == ("MAINTENANCE_BUSY", None, None)
            c._birth_close(replacement)
        else:
            scope = born(db)
            seal = c._seal_completeness(request(db), domain="CORE")  # genuine, current CORE
            with pytest.raises(MaintenanceError) as operating:
                entry._assemble_operating(
                    DatasetLayout(root, (RolePath("jobs", db),)),
                    factory=entry._OperatingFactoryReceipt("trusted-entry"),
                )
            assert closed(operating) == ("MAINTENANCE_BUSY", None, None)
            with pytest.raises(StateConflict) as domain:
                c._prepare_freeze(seal, request=request(db), entry="OPERATING")
            assert args(domain) == BUSY
            assert all(c._read_header(key) is None for key in request(db))
            owner = entry._close_admission(facade, seal=seal)  # the same seal at the core entry
            assert all(c._read_header(key).state == "CLOSED" for key in request(db))  # type: ignore[union-attr]
            c._release_c1(owner)
            c._birth_close(scope)
        if row != "G09a-GS05-REG-07":
            assert all(c._read_header(key) is None for key in request(db))  # retire/header 0
        assert handle.execute("SELECT count(*) FROM t").fetchone() == (0,)  # handle usable
    finally:
        handle.close()
    assert db.read_bytes() == data  # no DDL, no before-image, source bytes unchanged
    assert not c._frozen and not c._pending_births


def old_issuer_call(monkeypatch: pytest.MonkeyPatch, call: Any) -> None:
    original_issuer = c._issuer
    monkeypatch.setattr(c, "_issuer", c._Issuer())  # a new root epoch
    try:
        with pytest.raises(ValidationError) as stale:
            call()
        assert stale.value.args == INVALID
    finally:
        monkeypatch.setattr(c, "_issuer", original_issuer)  # not undo(): keep LOCALAPPDATA


def test_mag_reserve_prepare_commit_instance_and_identity(
    control: Path, db: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MAG-30..49 for the APIs the earlier pair does not take: `_reserve_birth` (its parent
    use), `_prepare_freeze` (its seal) and `_commit_c1` (its preparation): a same-field copy
    and an old-issuer object both grant nothing; the genuine object then works."""
    key = c._key_of_file(db)
    scope = born(db)
    candidate = c.BirthCandidate(db.parent, "child", "credential")
    with pytest.raises(ValidationError) as copied_parent:
        c._reserve_birth(
            c.ProducerKind.CHUNK_WRITER, candidate, parent=dataclasses.replace(scope.use)
        )
    assert copied_parent.value.args == INVALID
    old_issuer_call(
        monkeypatch,
        lambda: c._reserve_birth(c.ProducerKind.CHUNK_WRITER, candidate, parent=scope.use),
    )
    seal = c._seal_completeness(frozenset({key}), domain="CORE")
    with pytest.raises(ValidationError) as copied_seal:
        c._prepare_freeze(dataclasses.replace(seal), request=frozenset({key}), entry="CORE")
    assert copied_seal.value.args == INVALID
    old_issuer_call(
        monkeypatch, lambda: c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    )
    preparation = c._prepare_freeze(seal, request=frozenset({key}), entry="CORE")
    with pytest.raises(ValidationError) as copied_preparation:
        c._commit_c1(dataclasses.replace(preparation), seal)
    assert copied_preparation.value.args == INVALID
    old_issuer_call(monkeypatch, lambda: c._commit_c1(preparation, seal))
    owner = c._commit_c1(preparation, seal)  # the genuine pair still works
    c._release_c1(owner)
    c._birth_close(scope)


@pytest.mark.parametrize("api", ["acquire", "revalidate", "admit"])
def test_mag_tickets_are_used_once(control: Path, db: Path, api: str) -> None:
    """MAG-50..52 and MAG-73 (addendum r9): a reservation is acquired once, a prepared use is
    bound once (the second bind would be a use with no lock) and a closed use admits nothing."""
    reservation = c._reserve_birth(
        c.ProducerKind.LIBRARY_CONTROL, c.BirthCandidate(db.parent, db.name, "library")
    )
    prepared = c._acquire_use(reservation, remaining=1.0)
    if api == "acquire":
        with pytest.raises(ValidationError) as again:
            c._acquire_use(reservation, remaining=1.0)
        assert again.value.args == INVALID
    use = c._revalidate_use(prepared)
    if api == "revalidate":
        with pytest.raises(ValidationError) as again:
            c._revalidate_use(prepared)
        assert again.value.args == INVALID
    permit = c._admit_effect(use, c.EffectKind.BIRTH, remaining=1.0)
    c._finish_effect(permit, c._ActualEffectReceipt(permit.nonce))
    c._close_use(use, c._ActualCloseReceipt(use.nonce))
    if api == "admit":
        with pytest.raises(ValidationError) as again:
            c._admit_effect(use, c.EffectKind.WORK_ACCEPT, remaining=1.0)
        assert again.value.args == INVALID
    exclusive = c._try_byte(c._key_of_file(db), c.USE_BYTE, exclusive=True)
    assert exclusive is not None  # no orphan use is left holding the file
    exclusive.release()


# --- addendum r10: platform refusal, persistent-format golden, release keeps releasing --------


def test_non_windows_refuses_before_any_msvcrt_import(
    control: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Addendum r10 S3-1: off Windows the anchor is a closed NAMESPACE_UNAVAILABLE refusal
    that comes before `import msvcrt` (a missing module would raise ImportError instead)."""
    monkeypatch.setattr(c.sys, "platform", "linux")
    monkeypatch.setitem(sys.modules, "msvcrt", None)  # importing it now would fail
    with pytest.raises(StateConflict) as refused:
        c._Anchor(control / "probe.anchor")
    assert args(refused) == CONTROL
    assert control_reason(refused.value) is ControlReason.NAMESPACE_UNAVAILABLE


# Hand literals, computed from the persistent format alone (length-prefixed UTF-8 fields
# "v1", volume, file, kind; sha256 hex name; JSON header with sort_keys), not by the product.
GOLDEN_ENCODED = bytes.fromhex("00000002763100000004313233340000000435363738000000024442")
GOLDEN_NAME = "cf0cb8435620bb815e68d277e4ef8b4dcf498859313c3bc4f3674a462812419c"
GOLDEN_NONCE = "0123456789abcdef0123456789abcdef"
GOLDEN_INTEGRITY = "94286d298d4a5805725d9d2884439b75641b9d265433ddb2b682a7a2d795edcb"
GOLDEN_HEADER = (
    b'{"generation": 3, "integrity": '
    b'"94286d298d4a5805725d9d2884439b75641b9d265433ddb2b682a7a2d795edcb", '
    b'"nonce": "0123456789abcdef0123456789abcdef", '
    b'"original_key": "00000002763100000004313233340000000435363738000000024442", '
    b'"state": "CLOSED"}'
)


def test_golden_anchor_name(control: Path) -> None:
    """GL-01 (addendum r10 S3-3): a fixed key's encoded bytes and anchor file name."""
    key = c._AnchorKey(1234, 5678, "DB")
    assert key.encoded() == GOLDEN_ENCODED
    assert key.name() == GOLDEN_NAME
    assert c._anchor_path(key).name == GOLDEN_NAME + ".anchor"


def test_golden_header_bytes(control: Path) -> None:
    """GL-02 (addendum r10 S3-3): a fixed header's integrity and its exact file bytes."""
    key = c._AnchorKey(1234, 5678, "DB")
    header = c._Header(GOLDEN_ENCODED.hex(), GOLDEN_NONCE, 3, "CLOSED")
    assert header.integrity() == GOLDEN_INTEGRITY
    admission = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)
    assert admission is not None
    try:
        c._write_header(key, header, admission)
    finally:
        admission.release()
    assert (control / (GOLDEN_NAME + ".header")).read_bytes() == GOLDEN_HEADER


def test_release_all_keeps_releasing_after_an_unlock_failure(
    control: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, earlier_holder: Path | None
) -> None:
    """RL-01 (addendum r10 S3-6, MAG-75): the first UnlockFileEx failure does not leak the
    other locks or the anchor handles; the failure is raised once, after everything else."""
    before = set(c._anchors)  # CF-02
    first, second = sqlite_file(tmp_path / "a.sqlite"), sqlite_file(tmp_path / "b.sqlite")
    keys = [c._key_of_file(first), c._key_of_file(second)]
    held = [c._try_byte(key, c.ADMISSION_BYTE, exclusive=True) for key in keys]
    assert all(lock is not None for lock in held)
    real_unlock = c._OSLocks.unlock
    calls: list[int] = []

    def failing_once(handle: int, byte: int) -> None:
        calls.append(byte)
        if len(calls) == 1:
            raise c._control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
        real_unlock(handle, byte)

    monkeypatch.setattr(c._OSLocks, "unlock", staticmethod(failing_once))
    with pytest.raises(StateConflict) as failed:
        c._release_all([lock for lock in held if lock is not None])
    assert args(failed) == CONTROL
    assert len(calls) == 2  # the second lock was still released
    monkeypatch.setattr(c._OSLocks, "unlock", real_unlock)  # not undo(): keep LOCALAPPDATA
    assert set(c._anchors) == before  # every anchor handle this test opened was closed
    assert earlier_holder is None or earlier_holder in c._anchors
    for key in keys:  # the OS locks are gone with the closed handles
        again = c._try_byte(key, c.ADMISSION_BYTE, exclusive=True)
        assert again is not None
        again.release()


def _pcm(sequence: int = 0) -> Any:
    from recoryn.domain import AudioFormat, PCMBlock

    sample = b"\x01\x00" * 2
    return PCMBlock("s", "mic", "e", sequence, AudioFormat(48_000, 1), 2, sample, 0, 0)


@pytest.mark.parametrize("row", ["CF-01a", "CF-01b", "CF-01c", "CF-01d"])
def test_held_writer_retires_at_unhold(control: Path, tmp_path: Path, row: str) -> None:
    """CF-01 (a-2b1 CI fix, fix note F-1): the recording sealer holds a writer across seal(); an
    abort or a failed seal while held defers the retire of the library root's use to unhold(),
    which must finish it, or the use and its anchor outlive the writer until the process ends."""
    from recoryn.storage import ChunkWriter

    root = tmp_path / "library"
    root.mkdir()
    before = set(c._anchors)
    writer = ChunkWriter(root, _pcm(), "c")
    assert writer._resource is not None
    use = writer._resource.use
    anchor = c._anchor_path(use.key)
    assert anchor in c._anchors and not use.closed
    writer.append(_pcm())
    writer.hold()
    if row == "CF-01a":  # the sealer's path when its writer was aborted before sealing
        writer.abort()
        assert writer._resource is not None and anchor in c._anchors  # held: deferred
    elif row == "CF-01b":  # a seal that fails at publication, then the sealer aborts
        writer.path.mkdir(parents=True)  # the final bundle appears before publication
        with pytest.raises(FileExistsError):
            writer.seal()
        assert writer._failed and writer._resource is not None and anchor in c._anchors
        writer.abort()
        assert writer._resource is not None and anchor in c._anchors
    elif row == "CF-01c":  # a held seal that succeeds keeps its capability until unhold
        writer.seal()
        assert writer.capability is not None and writer._resource is not None
    else:  # CF-01d: unhold of an open writer retires nothing
        writer.unhold()
        assert writer._resource is not None and anchor in c._anchors and not use.closed
        writer.abort()
        assert writer._resource is None and use.closed
        assert set(c._anchors) == before
        return
    writer.unhold()
    assert writer._resource is None and use.closed
    assert use not in c._participants.get(use.key, set())
    assert set(c._anchors) == before  # the library root's anchor handle is closed


@pytest.mark.parametrize("when", ["after-close", "during-close"])
@pytest.mark.parametrize("mode", ["abort", "seal"])
def test_unhold_retires_only_after_the_close_returns(
    control: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, mode: str, when: str
) -> None:
    """CF-03 (a-2b1 CI fix r2, review A2B1-CIF-REV-01, note amendment 1): _closed is set before
    the streams are closed; an unhold during an abort or seal close returns at once without
    retiring, the root use keeps its S (no X on the key) until the close returned, and then the
    closer retires it; its scope is closed exactly once."""
    import threading

    from recoryn.storage import ChunkWriter, chunks

    root = tmp_path / "library"
    root.mkdir()
    before = set(c._anchors)
    writer = ChunkWriter(root, _pcm(), "c")
    writer.append(_pcm())
    writer.hold()
    scope = writer._resource
    assert scope is not None
    use = scope.use
    closes: list[object] = []
    real_birth_close = chunks._birth_close

    def counted(candidate: Any) -> None:
        if candidate is scope:
            closes.append(candidate)
        real_birth_close(candidate)

    monkeypatch.setattr(chunks, "_birth_close", counted)
    entered, go = threading.Event(), threading.Event()
    stream = writer._pcm
    assert stream is not None

    class HeldClose:  # the payload stream; only its close waits for the test
        def __getattr__(self, name: str) -> Any:
            return getattr(stream, name)

        def close(self) -> None:
            entered.set()
            assert go.wait(30)
            stream.close()

    writer._pcm = HeldClose()  # type: ignore[assignment]
    errors: list[str] = []

    def finish() -> None:
        try:
            writer.abort() if mode == "abort" else writer.seal()
        except BaseException as error:  # noqa: BLE001 - reported below
            errors.append(repr(error))

    worker = threading.Thread(target=finish, name=f"cf03-{mode}")
    unholder: threading.Thread | None = None
    worker.start()
    try:
        assert entered.wait(30)
        assert writer._closed and not use.closed  # logically closed, still closing
        if when == "during-close":
            unholder = threading.Thread(target=writer.unhold, name="cf03-unhold")
            unholder.start()
            unholder.join(5)
            assert not unholder.is_alive()  # unhold never waits for a running operation
            assert writer._resource is not None and not use.closed  # the closer retires later
            exclusive = c._try_byte(use.key, c.USE_BYTE, exclusive=True)
            if exclusive is not None:
                exclusive.release()
            assert exclusive is None  # the use still holds its S while the file closes
        go.set()
        worker.join(30)
        assert not worker.is_alive() and errors == []
        if unholder is None:
            writer.unhold()
        else:
            unholder.join(30)
            assert not unholder.is_alive()
        assert writer._resource is None and use.closed
        writer.abort()  # a later abort and unhold retire nothing again
        writer.unhold()
        assert len(closes) == 1
    finally:
        go.set()
        worker.join(30)
        if unholder is not None:
            unholder.join(30)
    assert set(c._anchors) == before
