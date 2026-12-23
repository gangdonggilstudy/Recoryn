"""U2 P hand programs: real SQL, supplied connections, and bounded crash cuts."""

from __future__ import annotations

import hashlib
import json
import os
import subprocess
import sys
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from recoryn.content import Claim, ContentStore, Segment, SummarySelectionExpectation
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.jobs import JobState, JobStore
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import _library_db as lanes
from recoryn.storage import library as library_module
from recoryn.storage.deletion_history import HistoryClockSample

pytestmark = pytest.mark.integration
P_IDS = tuple(f"G04-HU2-P{i:02d}" for i in range(1, 25))
PAYLOAD = b"\x11\x00" * 96000
EVENTS_OLD = [("CREATED", 0), ("RECORDING", 1), ("INTERRUPTED", 2)]
EVENTS_READY = [*EVENTS_OLD, ("FINALIZING", 3)]
EVENTS_NEW = [*EVENTS_READY, ("FINALIZED", 4)]
CHUNK = {
    "schema_version": 1,
    "session_id": "old",
    "track_id": "mic",
    "epoch_id": "e1",
    "chunk_id": "oldchunk",
    "format": {"schema_version": 1, "sample_rate": 48000, "channels": 1, "sample_type": "s16le"},
    "frame_count": 96000,
    "byte_count": 192000,
    "relative_path": "sessions/old/tracks/mic/e1/oldchunk",
    "sha256": hashlib.sha256(PAYLOAD).hexdigest(),
    "first_sequence": 0,
    "last_sequence": 0,
    "block_count": 1,
}


def rows(library: Library) -> tuple[tuple[Any, ...], list[tuple[str, int]]]:
    connection = library_module.sqlite3.connect(library.db_path.as_uri() + "?mode=ro", uri=True)
    try:
        row = connection.execute(
            "SELECT state,state_version,generation,finalized_chunks,manifest_sync_pending "
            "FROM sessions WHERE session_id='old'"
        ).fetchone()
        events = connection.execute(
            "SELECT kind,state_version FROM storage_events WHERE session_id='old' ORDER BY event_id"
        ).fetchall()
        return row, events
    finally:
        connection.close()


def prepare(library: Library) -> dict[str, bytes]:
    library.create_session("old")
    library.transition("old", SessionState.RECORDING, 0)
    block = PCMBlock(
        "old",
        "mic",
        "e1",
        0,
        AudioFormat(48000, 1),
        96000,
        PAYLOAD,
        1000000,
        1000000,
        device_frame_position=0,
    )
    writer = ChunkWriter(library.root, block, chunk_id="oldchunk")
    try:
        writer.append(block)
        descriptor = writer.seal()
        # Compare product descriptor against a hand mapping; it is not the expected generator.
        assert descriptor.to_dict() == CHUNK
        library.register_chunk(descriptor)
    finally:
        writer.abort()
    library.transition("old", SessionState.INTERRUPTED, 1)
    assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
    row, events = rows(library)
    assert row == ("INTERRUPTED", 2, 3, None, 1)
    assert events == EVENTS_OLD
    return media(library.root)


def media(root: Path) -> dict[str, bytes]:
    base = root / "sessions/old/tracks"
    return {p.relative_to(base).as_posix(): p.read_bytes() for p in base.rglob("*") if p.is_file()}


def ready(library: Library) -> None:
    library.transition("old", SessionState.FINALIZING, 2)
    assert rows(library) == (("FINALIZING", 3, 4, None, 1), EVENTS_READY)


def assert_new(library: Library, *, pending: int | None = None) -> None:
    row, events = rows(library)
    assert row[:3] == ("FINALIZED", 4, 5)
    assert json.loads(row[3]) == [CHUNK]
    assert row[4] in (0, 1) if pending is None else row[4] == pending
    assert events == EVENTS_NEW


def actor(operation):
    result, errors = [], []

    def run():
        try:
            result.append(operation())
        except BaseException as error:
            errors.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    return thread, result, errors


def join(value):
    thread, result, errors = value
    thread.join(10)
    assert not thread.is_alive(), "finite cleanup bound; timeout is not a positive oracle"
    assert errors == [], errors
    return result


class NativeProbe:
    """Forward native calls, observing only the actual FINAL transaction."""

    def __init__(self, native, state):
        self.native, self.state = native, state

    def __getattr__(self, name):
        return getattr(self.native, name)

    def execute(self, sql, parameters=()):
        statement = " ".join(sql.upper().split())
        if self.state["armed"]:
            self.state["sql"].append(statement)
        if statement == "BEGIN IMMEDIATE":
            section = getattr(self.state["library"]._sql_current, "value", None)
            purpose = section.purpose if section is not None else None
            self.state["purpose"] = purpose
            self.state["updated"] = False
            self.state["target_transaction"] = (
                self.state["armed"] and purpose == "_finalize_session"
            )
            if self.state["target_transaction"]:
                self.state["cut"]("begin")
        cursor = self.native.execute(sql, parameters)
        if (
            self.state["target_transaction"]
            and statement.startswith("UPDATE SESSIONS SET STATE=?")
            and parameters[0] == "FINALIZED"
        ):
            self.state["updated"] = True
            self.state["cut"]("update")
        return cursor

    def commit(self):
        if not self.state["updated"]:
            result = self.native.commit()
            self.state["other_commits"].append(self.state["purpose"])
            return result
        self.state["cut"]("commit-entry")
        result = self.native.commit()
        self.state["commits"] += 1
        self.state["cut"]("commit-return")
        return result

    def rollback(self):
        result = self.native.rollback()
        if self.state["updated"]:
            self.state["rollbacks"] += 1
            self.state["cut"]("rollback-return")
        return result


def instrument(library: Library, patch, cut):
    state = {
        "library": library,
        "armed": False,
        "updated": False,
        "target_transaction": False,
        "purpose": None,
        "sql": [],
        "commits": 0,
        "other_commits": [],
        "rollbacks": 0,
        "cut": cut,
    }
    original_check, original_manifest = lanes._ConnectionLoan._check, library._manifest
    proxies = {}

    def check(loan):
        native = original_check(loan)
        if loan.owner is library._sql_owner and loan.lane == "M":
            return proxies.setdefault(native, NativeProbe(native, state))
        return native

    def manifest(sid):
        result = original_manifest(sid)
        if result["state"] == "FINALIZING":
            state["armed"] = True
        return result

    patch.setattr(lanes._ConnectionLoan, "_check", check)
    patch.setattr(library, "_manifest", manifest)
    return state


def publish_intent(library: Library) -> None:
    # Actual staged/fsynced/publication path, without running removal afterward.
    library._stage_intent("old", 4)
    assert (library.root / "deletion-journal/old.json").is_file()


def guarded_case(case, library, clock, patch):
    ready(library)
    binding = (library._authority.instance, library._authority.epoch)
    guard = library._metadata_commit_guard
    reached = []

    def checked(*args):
        reached.append(True)
        if case in (3, 7):
            if case == 7:
                # A separately committed deletion publisher cannot get D while this
                # transaction holds it; publish at the authorized intent cut instead.
                with library._mutex:
                    library._publish_intent("old", 4)
            clock[:] = [131000000000, 131000000000]
        elif case == 5:
            library.invalidate_deletion_history()
        elif case == 6:
            library._authority.instance = "foreign-instance"
        return guard(*args)

    patch.setattr(library, "_metadata_commit_guard", checked)
    with pytest.raises(ValidationError) as raised:
        library.finalize_session("old", history_binding=binding)
    assert raised.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
    assert reached == [True]
    assert rows(library) == (("FINALIZING", 3, 4, None, 1), EVENTS_READY)
    assert library._sql_owner.coordinator.snapshot() == ()


def native_error_case(case, library, patch):
    ready(library)
    primary = OSError("hand-commit-primary")
    secondary = OSError("hand-rollback-secondary")
    read_error = OSError("hand-read-secondary")
    seen = []

    def cut(phase):
        if phase == ("commit-entry" if case in (9, 12) else "commit-return"):
            seen.append(primary)
            raise primary
        if phase == "rollback-return" and case == 12:
            seen.append(secondary)
            raise secondary

    state = instrument(library, patch, cut)
    with pytest.raises(OSError) as raised:
        library.finalize_session("old")
    assert raised.value is primary and seen[0] is primary
    if case in (9, 12):
        assert rows(library) == (("FINALIZING", 3, 4, None, 1), EVENTS_READY)
        assert state["commits"] == 0 and state["rollbacks"] == 1
    else:
        assert_new(library, pending=1)
        assert state["commits"] == 1
        assert "old" in library._sql_fenced
        if case == 10:
            reconciliation_negative_subtraces(library)
            assert_public_reconciled(library, case)
    if case == 12:
        assert secondary in seen
        assert any("rollback" in note for note in primary.__notes__)
    patch.undo()
    if case == 11:
        original = lanes._ConnectionLoan.execute
        query = "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?"

        def unreadable(loan, sql, parameters=()):
            if loan.owner is library._sql_owner and sql == query and parameters == ("old",):
                assert loan.lane == "R" and loan.request is None
                native = loan._check()
                assert native.in_transaction
                assert native is not library._sql_owner._slots["M"].connection
                cursor = original(loan, sql, parameters)
                cursor.close()
                seen.append(read_error)
                raise read_error
            return original(loan, sql, parameters)

        with pytest.MonkeyPatch.context() as read_patch:
            read_patch.setattr(lanes._ConnectionLoan, "execute", unreadable)
            with pytest.raises(OSError) as followup:
                library.get_session("old")
            assert followup.value is read_error
        assert seen == [primary, read_error]
        assert raised.value is primary and "old" in library._sql_fenced
        (library.root.parent / "P11-read-negative-subtrace.json").write_text(
            json.dumps(
                {
                    "same_actual_read_error": followup.value is read_error,
                    "read_error_type": type(followup.value).__name__,
                    "read_error_args": followup.value.args,
                    "explicit_read_fault_after_real_R_execute": True,
                    "same_original_commit_primary": raised.value is primary,
                    "fence_stamp": library._sql_fenced.version("old"),
                    "positive": 0,
                }
            ),
            encoding="utf8",
        )
        # Named subtrace of the same P11: after a real R snapshot is returned,
        # another thread completes real close before the final RAM recheck.
        returned, closed = threading.Event(), threading.Event()
        trace, target = [], []
        owner = library._sql_owner
        original_execute, original_returned = lanes._ConnectionLoan.execute, owner._returned

        def read(loan, sql, parameters=()):
            cursor = original_execute(loan, sql, parameters)
            if loan.owner is owner and sql == query and parameters == ("old",):
                assert loan.lane == "R" and loan._check().in_transaction
                target.append(loan)
                trace.append("R_QUERY")
            return cursor

        def returned_loan(loan):
            result = original_returned(loan)
            if target and loan is target[0]:
                assert loan.closed
                trace.append("R_RETURN")
                returned.set()
                assert closed.wait(5)
            return result

        def close():
            assert returned.wait(5)
            trace.append("CLOSE_BEGIN")
            try:
                library.close()
                trace.append("CLOSE_END")
            finally:
                closed.set()

        def recheck():
            try:
                library.get_session("old")
            except BaseException as actual:
                trace.append("CLOSED_REJECT")
                return actual
            pytest.fail("closed reconciliation returned a positive result")

        with pytest.MonkeyPatch.context() as close_patch:
            close_patch.setattr(lanes._ConnectionLoan, "execute", read)
            close_patch.setattr(owner, "_returned", returned_loan)
            closer = actor(close)
            manager = actor(recheck)
            try:
                result = join(manager)
            finally:
                closed.set()
                join(closer)
        assert len(result) == 1 and type(result[0]) is ValueError
        assert result[0].args == ("Library is closed",)
        assert "old" in library._sql_fenced and library._connection is None
        assert trace == ["R_QUERY", "R_RETURN", "CLOSE_BEGIN", "CLOSE_END", "CLOSED_REJECT"]
        (library.root.parent / "P11-close-subtrace.json").write_text(
            json.dumps(
                {
                    "trace": trace,
                    "type": type(result[0]).__name__,
                    "args": result[0].args,
                    "positive": 0,
                    "fence_retained": True,
                }
            ),
            encoding="utf8",
        )
    elif case == 10:
        assert library._sql_fenced.version("old") > 0
        assert library.finalize_session("old")["state"] == "FINALIZED"
        # R13HAND01(2): stamp 0 after the strict write reconciliation.
        assert library._sql_fenced.version("old") == 0
        assert_new(library, pending=0)
        # R13HAND01(4): query-only and strict-entry variants of the R12 contention subtraces.
        for mode in ("root", "S", "root-after-R", "budget", "uncertain"):
            for entry in ("query", "strict"):
                _r12_entry_wait_case(library.root.parent, patch, mode, entry)
        _r12_entry_wait_case(library.root.parent, patch, "capture-default", "strict")
    assert library._sql_owner.coordinator.snapshot() == ()


def ram_error_case(case, library, patch):
    ready(library)
    state = instrument(library, patch, lambda phase: None)
    primary = RuntimeError("hand-RAM-publication")
    coordinator = library._sql_owner.coordinator
    committed = coordinator.committed
    observed = []

    def publish(request):
        if state["updated"] and state["commits"] == 1:
            observed.append(primary)
            raise primary
        return committed(request)

    patch.setattr(coordinator, "committed", publish)
    with pytest.raises(RuntimeError) as raised:
        library.finalize_session("old")
    assert raised.value is primary and observed == [primary]
    assert_new(library, pending=1)
    assert "old" in library._sql_fenced
    assert_public_reconciled(library, case)
    patch.undo()
    if case == 13:
        # R13HAND01(2): stamp 0 only after the strict write reconciliation.
        assert library.finalize_session("old")["state"] == "FINALIZED"
        assert library._sql_fenced.version("old") == 0
        assert_new(library, pending=0)
    if case == 14:
        path = library.root
        library.close()
        with Library(path) as restarted:
            assert restarted.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
            assert restarted.deletion_history_instance != library.deletion_history_instance
            assert restarted.finalize_session("old")["state"] == "FINALIZED"
            assert_new(restarted, pending=0)
    assert coordinator.snapshot() == ()


def assert_public_reconciled(library, case):
    """Root-approved P contract: same hand tuple after a real committed R snapshot."""
    query = (
        "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?"
    )
    original = lanes._ConnectionLoan.execute
    observed = []
    stamp = library._sql_fenced.version("old")
    assert stamp > 0

    def read(loan, sql, parameters=()):
        result = original(loan, sql, parameters)
        if loan.owner is library._sql_owner and sql == query and parameters == ("old",):
            assert loan.lane == "R" and loan.request is None
            assert not library._sql_root_owned() and loan._check().in_transaction
            assert loan._check() is not library._sql_owner._slots["M"].connection
            observed.append("REAL_COMMITTED_R")
        return result

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(lanes._ConnectionLoan, "execute", read)
        session = library.get_session("old")
    assert (session.state.value, session.state_version) == ("FINALIZED", 4)
    assert observed == ["REAL_COMMITTED_R"]
    # R13HAND01(1): the query-only read keeps the fence stamp.
    assert library._sql_fenced.version("old") == stamp
    assert_new(library, pending=1)
    (library.root.parent / f"P{case:02d}-public-reconcile.json").write_text(
        json.dumps(
            {
                "trace": observed,
                "state": session.state.value,
                "version": session.state_version,
                "generation_hand": 5,
                "pending_hand": 1,
                "stamp_before": stamp,
                "stamp_after": stamp,
                "query_only": True,
            }
        ),
        encoding="utf8",
    )


def reconciliation_negative_subtraces(library):
    """P10: deterministic deadline and concurrent real-publication stamp cuts."""
    query = (
        "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?"
    )
    observations = []
    for entry, mode in (
        ("query", "budget"),
        ("query", "stamp"),
        ("strict", "budget"),
        ("strict", "stamp"),
    ):
        returned, changed = threading.Event(), threading.Event()
        clock = [1000.0]
        trace, target, commits, errors = [], [], [], []
        owner = library._sql_owner
        before = library._sql_fenced.version("old")
        assert before > 0
        original_time = library_module.time
        original_execute, original_returned = lanes._ConnectionLoan.execute, owner._returned
        coordinator = owner.coordinator
        original_committed = coordinator.committed
        explicit = RuntimeError("explicit-stamp-after-real-commit")

        class Clock:
            def __getattr__(self, name, original_time=original_time):
                return getattr(original_time, name)

            def monotonic(self, clock=clock):
                return clock[0]

        def read(
            loan, sql, parameters=(), original_execute=original_execute, target=target, owner=owner
        ):
            result = original_execute(loan, sql, parameters)
            if loan.owner is owner and sql == query and parameters == ("old",):
                assert loan.lane == "R" and loan.request is None
                assert not library._sql_root_owned() and loan._check().in_transaction
                target.append(loan)
            return result

        def returned_loan(
            loan,
            original_returned=original_returned,
            target=target,
            trace=trace,
            returned=returned,
            changed=changed,
        ):
            result = original_returned(loan)
            if target and loan is target[0]:
                assert loan.closed and not library._sql_root_owned()
                trace.append("R_RETURN")
                returned.set()
                assert changed.wait(5), "peer must finish the deterministic cut"
            return result

        def committed(
            request, original_committed=original_committed, commits=commits, explicit=explicit
        ):
            result = original_committed(request)
            current = getattr(library._sql_current, "value", None)
            if current is not None and current.purpose == "P10-concurrent-stamp":
                assert current.view.commit_returned
                commits.append("REAL_COMMIT_RETURN")
                raise explicit
            return result

        def peer(
            returned=returned,
            changed=changed,
            mode=mode,
            clock=clock,
            trace=trace,
            explicit=explicit,
            errors=errors,
        ):
            assert returned.wait(5)
            try:
                if mode == "budget":
                    clock[0] = 1001.25
                    trace.append("CLOCK_EXCEEDS_1_SECOND")
                else:
                    try:
                        with (
                            library._sql_bound_scope("health"),
                            library._sql_section("old", write=True, purpose="P10-concurrent-stamp"),
                            library._transaction() as connection,
                        ):
                            assert connection.execute("SELECT 1").fetchone()[0] == 1
                    except RuntimeError as actual:
                        assert actual is explicit
                        errors.append(actual)
                    trace.append("NEW_STAMP_AFTER_REAL_COMMIT")
            finally:
                changed.set()

        with pytest.MonkeyPatch.context() as patch:
            patch.setattr(library_module, "_entry_clock", Clock().monotonic)
            patch.setattr(lanes._ConnectionLoan, "execute", read)
            patch.setattr(owner, "_returned", returned_loan)
            patch.setattr(coordinator, "committed", committed)
            other = actor(peer)
            session = rejected = None
            try:
                if entry == "query" and mode == "stamp":
                    # R13HAND01(3): one stamp change, then a new stable R cut succeeds.
                    session = library.get_session("old")
                else:
                    with pytest.raises(StateConflict) as raised:
                        if entry == "query":
                            library.get_session("old")
                        else:
                            # R13HAND01(3,4): strict control/write entry reconciliation.
                            library._reconcile_entry_target("old", retry_contention=True)
                    rejected = raised.value
                    assert rejected.args == ("SESSION_OPERATION_IN_PROGRESS",)
            finally:
                changed.set()
                join(other)
        assert all(loan.closed for loan in target)
        after = library._sql_fenced.version("old")
        if mode == "budget":
            assert len(target) == 1
            assert after == before
            assert trace == ["R_RETURN", "CLOCK_EXCEEDS_1_SECOND"]
            assert commits == errors == []
        else:
            assert after > before
            assert trace == ["R_RETURN", "NEW_STAMP_AFTER_REAL_COMMIT"]
            assert commits == ["REAL_COMMIT_RETURN"] and errors == [explicit]
            if entry == "query":
                assert len(target) == 2
                assert session is not None
                assert (session.state.value, session.state_version) == ("FINALIZED", 4)
            else:
                # An old snapshot never clears a newer fence on the strict path.
                assert len(target) == 1
        assert_new(library, pending=1)
        observations.append(
            {
                "entry": entry,
                "mode": mode,
                "trace": trace,
                "stamp_before": before,
                "stamp_after": after,
                "clock": clock[0],
                "R_cuts": len(target),
                "result": None if session is None else [session.state.value, session.state_version],
                "error_type": None if rejected is None else type(rejected).__name__,
                "error_args": None if rejected is None else rejected.args,
                "real_commit": commits,
                "explicit_post_commit_fault": mode == "stamp",
                "positive": 0,
            }
        )
    (library.root.parent / "P10-unresolved-reconcile-subtraces.json").write_text(
        json.dumps(observations), encoding="utf8"
    )


def job_case(case, root):
    if case == 23:
        with JobStore(root / "standalone.sqlite") as jobs:
            job = jobs.create("STT", "hand-input")
            attempt = jobs.claim(job.job_id, "worker")
            result = jobs.complete_with(
                job.job_id, attempt.attempt_id, attempt.fence, lambda c: "result"
            )
            assert result is not None
            assert jobs.get(job.job_id).state == JobState.SUCCEEDED
            assert not (root / "sessions").exists()
        return
    with (
        Library(root) as library,
        ContentStore(library) as content,
        JobStore(library.db_path) as jobs,
    ):
        library.create_session("session")
        job = jobs.create("STT", "hand-input")
        jobs.bind_session(job.job_id, "session")
        attempt = jobs.claim(job.job_id, "worker")
        if case == 21:
            supplied = []
            create = content._create_transcript
            with pytest.MonkeyPatch.context() as patch:

                def observed(connection, *args, **kwargs):
                    supplied.append(connection)
                    assert connection is jobs._db
                    return create(connection, *args, **kwargs)

                patch.setattr(content, "_create_transcript", observed)
                revision = content.publish_transcript(
                    jobs, attempt, "session", [Segment("s1", 0, 1, "literal")]
                )
                assert jobs.get(job.job_id).state == JobState.SUCCEEDED
                assert jobs.get(job.job_id).result_ref == revision
                assert (
                    content.publish_transcript(
                        jobs, attempt, "session", [Segment("s1", 0, 1, "literal")]
                    )
                    == revision
                )
                assert len(supplied) == 1
            assert len(content.list_revisions("session")) == 1
        elif case == 22:
            observed = []

            def publisher(connection):
                assert connection is jobs._db
                try:
                    connection.execute("UPDATE jobs SET fence=fence+1")
                except library_module.sqlite3.DatabaseError as error:
                    observed.append(error)
                    raise
                pytest.fail("protected jobs SQL was accepted")

            with pytest.raises(library_module.sqlite3.DatabaseError) as raised:
                jobs.complete_with(job.job_id, attempt.attempt_id, attempt.fence, publisher)
            assert raised.value is observed[0] and raised.value.sqlite_errorcode == 23
            assert jobs.get(job.job_id).state == JobState.RUNNING
            assert (
                jobs.get(job.job_id).result_ref is None and content.list_revisions("session") == []
            )
            assert jobs._db.execute("SELECT 1").fetchone()[0] == 1
        else:
            transcript = content.create_transcript("session", [Segment("s1", 0, 1, "literal")])
            summary = content.create_summary("session", transcript, [Claim("literal", ("s1",))])
            snapshot = content.selection_state("session")
            assert snapshot["transcript_id"] == transcript and snapshot["transcript_version"] == 1
            expected = SummarySelectionExpectation(
                "session",
                transcript,
                0,
                snapshot["summary_id"],
                snapshot["summary_version"],
                snapshot["summary_settings_key"],
            )
            events = content._db.execute(
                "SELECT * FROM content_events ORDER BY event_id"
            ).fetchall()
            assert content.select_summary_candidate("session", summary, expected=expected) is False
            assert content.selection_state("session") == snapshot
            assert (
                content._db.execute("SELECT * FROM content_events ORDER BY event_id").fetchall()
                == events
            )


def pause_marker(marker, value):
    marker.write_text(value, encoding="ascii")
    threading.Event().wait(60)
    raise AssertionError("parent did not terminate the paused child")


def crash_child(case, root, marker):
    clock = [100000000000, 100000000000]
    with Library(root, history_clock=lambda: HistoryClockSample(*clock)) as library:
        prepare(library)
        ready(library)
        origin = Path(library_module.__file__).resolve()
        marker.with_suffix(".origin.json").write_text(
            json.dumps(
                {
                    "pid": os.getpid(),
                    "ppid": os.getppid(),
                    "cwd": str(Path.cwd()),
                    "library": str(origin),
                    "raw_sha256": hashlib.sha256(origin.read_bytes()).hexdigest(),
                }
            ),
            encoding="utf8",
        )
        with pytest.MonkeyPatch.context() as patch:
            phases = {15: "begin", 16: "update", 17: "commit-entry", 18: "commit-return"}

            def cut(phase):
                if phases.get(case) == phase:
                    pause_marker(marker, phase)

            instrument(library, patch, cut)
            if case == 19:
                atomic = library_module.atomic_json

                def publish(path, value):
                    result = atomic(path, value)
                    if Path(path).name == "manifest.json" and value.get("state") == "FINALIZED":
                        pause_marker(marker, "manifest-renamed")
                    return result

                patch.setattr(library_module, "atomic_json", publish)
            if case == 20:
                held = threading.Event()

                def borrower():
                    with library._sql_section("old", write=True):
                        held.set()
                        with library._without_root():
                            threading.Event().wait(60)

                worker = threading.Thread(target=borrower, daemon=True)
                worker.start()
                assert held.wait(5)
                close_native = library._sql_owner._close_native

                def close():
                    pause_marker(marker, "close-entered-held-lease")
                    return close_native()

                patch.setattr(library._sql_owner, "_close_native", close)
                library.close()
            else:
                library.finalize_session("old")
        raise AssertionError("child missed the requested cut")


CHILD = r"""
import json, pathlib, platform, runpy, sys
root, module, case, database, marker, packages = sys.argv[1:]
sys.path[:0] = [str(pathlib.Path(root)/"src"), root, packages]
platform.uname()
def guard(event, args):
    if event.startswith("socket."):
        raise RuntimeError("NETWORK_FORBIDDEN:"+event)
sys.addaudithook(guard)
namespace = runpy.run_path(module)
namespace["crash_child"](int(case), pathlib.Path(database), pathlib.Path(marker))
"""


def killed_case(case, tmp_path):
    root = Path(library_module.__file__).resolve().parents[3]
    marker = tmp_path / "marker"
    database = tmp_path / "crashed"
    import pytest as pytest_module

    command = [
        sys._base_executable,
        "-I",
        "-B",
        "-c",
        CHILD,
        str(root),
        str(Path(__file__).resolve()),
        str(case),
        str(database),
        str(marker),
        str(Path(pytest_module.__file__).parent.parent),
    ]
    with (tmp_path / "child.log").open("wb") as output:
        process = subprocess.Popen(command, cwd=root, stdout=output, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 15
            while not marker.exists() and process.poll() is None and time.monotonic() < deadline:
                time.sleep(0.01)
            assert marker.exists(), (
                process.poll(),
                (tmp_path / "child.log").read_text("utf8", errors="replace"),
            )
            assert process.poll() is None
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(10)
    origin = json.loads(marker.with_suffix(".origin.json").read_text("utf8"))
    assert origin["pid"] == process.pid
    assert Path(origin["library"]) == Path(library_module.__file__).resolve()
    assert (
        origin["raw_sha256"]
        == hashlib.sha256(Path(library_module.__file__).read_bytes()).hexdigest()
    )
    original = media(database)
    assert original["mic/e1/oldchunk/audio.pcm"] == PAYLOAD
    with Library(database) as reopened:
        assert reopened.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
        row, events = rows(reopened)
        if case in (15, 16, 20):
            assert row == ("FINALIZING", 3, 4, None, 1) and events == EVENTS_READY
        elif case == 17:
            assert (row[:3], events) in [
                (("FINALIZING", 3, 4), EVENTS_READY),
                (("FINALIZED", 4, 5), EVENTS_NEW),
            ]
            if row[0] == "FINALIZED":
                assert json.loads(row[3]) == [CHUNK]
            else:
                assert row[3] is None
        else:
            assert_new(reopened, pending=1)
        if case == 19:
            manifest = json.loads((database / "sessions/old/manifest.json").read_text("utf8"))
            assert manifest["chunks"] == [CHUNK] and manifest["state_version"] == 4
        assert reopened.finalize_session("old")["state"] == "FINALIZED"
        assert_new(reopened, pending=0)
        assert media(database) == original


@pytest.mark.parametrize("case", range(1, 25), ids=P_IDS)
def test_commit_publish_race(case, tmp_path, monkeypatch):
    if case >= 21:
        job_case(case, tmp_path)
        return
    if case >= 15:
        killed_case(case, tmp_path)
        return
    clock = [100000000000, 100000000000]
    with Library(tmp_path / "library", history_clock=lambda: HistoryClockSample(*clock)) as library:
        original = prepare(library)
        if case == 1:
            ready(library)
            entered, release, queued = threading.Event(), threading.Event(), threading.Event()
            order = []
            guard, publish = library._metadata_commit_guard, library._publish_intent

            def held(*args):
                entered.set()
                # The guard is called under R; release R only for this test barrier.
                with library._without_root():
                    assert release.wait(5)
                result = guard(*args)
                order.append("guard")
                return result

            def published(*args, **kwargs):
                result = publish(*args, **kwargs)
                order.append("intent")
                return result

            queue = library._sql_owner.coordinator
            request = queue.request

            def requested(*args, **kwargs):
                token = request(*args, **kwargs)
                if threading.current_thread().name == "delete-actor":
                    queued.set()
                return token

            monkeypatch.setattr(library, "_metadata_commit_guard", held)
            monkeypatch.setattr(library, "_publish_intent", published)
            monkeypatch.setattr(queue, "request", requested)
            manager = actor(lambda: library.finalize_session("old"))
            assert entered.wait(5)
            deletion = None
            try:

                def delete():
                    threading.current_thread().name = "delete-actor"
                    return library.delete_session("old")

                deletion = actor(delete)
                assert queued.wait(5)
                assert "intent" not in order
            finally:
                release.set()
                join(manager)
                if deletion is not None:
                    join(deletion)
            assert order[0] == "guard" and "intent" in order
            return
        if case == 2:
            ready(library)
            publish_intent(library)
            with pytest.raises(StateConflict, match="DELETE_PENDING"):
                library.finalize_session("old")
            assert rows(library) == (("FINALIZING", 3, 4, None, 1), EVENTS_READY)
        elif case in (3, 5, 6, 7):
            if case == 7:
                with Library(
                    tmp_path / "initial", history_clock=lambda: HistoryClockSample(*clock)
                ) as initial:
                    prepare(initial)
                    publish_intent(initial)
                    clock[:] = [131000000000, 131000000000]
                    with pytest.raises(ValidationError) as raised:
                        initial.finalize_session("old")
                    assert raised.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
                    assert rows(initial) == (("INTERRUPTED", 2, 3, None, 1), EVENTS_OLD)
                    clock[:] = [100000000000, 100000000000]
            guarded_case(case, library, clock, monkeypatch)
        elif case == 4:
            ready(library)
            reached = []

            def advance(phase):
                if phase == "commit-entry":
                    reached.append(True)
                    clock[:] = [131000000000, 131000000000]

            observed = instrument(library, monkeypatch, advance)
            assert library.finalize_session("old")["state"] == "FINALIZED"
            (tmp_path / "P04-commit-observation.json").write_text(
                json.dumps(
                    {
                        "FINAL_commits": observed["commits"],
                        "other_purposes": observed["other_commits"],
                        "sql": observed["sql"],
                    }
                ),
                encoding="utf8",
            )
            assert reached == [True]
            assert_new(library)
            with pytest.raises(ValidationError, match="DELETION_HISTORY_UNAVAILABLE"):
                library.check_management_history()
        elif case == 8:
            ready(library)
            manifest = library._manifest
            reached = []

            def changed(sid):
                result = manifest(sid)
                if not reached:
                    reached.append(True)
                    connection = library_module.sqlite3.connect(library.db_path)
                    try:
                        connection.execute(
                            "UPDATE sessions SET generation=generation+1 WHERE session_id='old'"
                        )
                        connection.commit()
                    finally:
                        connection.close()
                return result

            monkeypatch.setattr(library, "_manifest", changed)
            with pytest.raises(StateConflict, match="STALE_SESSION_VERSION"):
                library.finalize_session("old")
            assert reached == [True]
            assert rows(library) == (("FINALIZING", 3, 5, None, 1), EVENTS_READY)
        elif case in (9, 10, 11, 12):
            native_error_case(case, library, monkeypatch)
        elif case in (13, 14):
            ram_error_case(case, library, monkeypatch)
        else:
            pytest.fail("unknown hand P row")
        assert media(library.root) == original


def test_commit_publish_selection_audit(request):
    assert len(P_IDS) == len(set(P_IDS)) == 24
    assert P_IDS[0] == "G04-HU2-P01" and P_IDS[-1] == "G04-HU2-P24"
    assert EVENTS_READY == [("CREATED", 0), ("RECORDING", 1), ("INTERRUPTED", 2), ("FINALIZING", 3)]
    assert EVENTS_NEW == [*EVENTS_READY, ("FINALIZED", 4)]
    selected = [item.nodeid for item in request.session.items]
    expected = {
        f"tests/integration/test_commit_publish_races.py::test_commit_publish_race[{name}]"
        for name in P_IDS
    }
    expected.add(
        "tests/integration/test_commit_publish_races.py::test_commit_publish_selection_audit"
    )
    actual = [
        name
        for name in selected
        if name.startswith("tests/integration/test_commit_publish_races.py::")
    ]
    assert len(actual) == 25 and set(actual) == expected
    assert len(selected) == len(set(selected))
    # Stage-2 literal inventory is distinct from executing future stage-3 D/I/AUD02.
    declared = {
        family: count
        for family, count in [("L", 24), ("A", 12), ("D", 12), ("I", 14), ("P", 24), ("AUD", 3)]
    }
    assert sum(declared.values()) == 89


def _r12_entry_wait_case(tmp_path, patch, mode, entry):
    """Existing P10: actual native fence plus real try root/S contention.

    R13HAND01(4): ``strict`` keeps the original R12 oracle on the strict entry
    reconciliation; ``query`` is the public query-only chunks read.
    """
    folder = tmp_path / ("r12-" + mode if entry == "strict" else "r12-query-" + mode)
    folder.mkdir()
    primary = OSError("explicit-R12-after-real-COMMIT")
    waits, reads, trace = [], [], []
    held, release, peer_done = threading.Event(), threading.Event(), threading.Event()
    peers = []
    with Library(folder / "library") as target:
        prepare(target)
        ready(target)
        with patch.context() as setup:

            def committed(phase):
                if phase == "commit-return":
                    raise primary

            state = instrument(target, setup, committed)
            with pytest.raises(OSError) as raised:
                target.finalize_session("old")
            assert raised.value is primary and state["commits"] == 1
        assert_new(target, pending=1)
        stamp = target._sql_fenced.version("old")
        assert stamp > 0
        root = target._mutex
        session = target._session_locks["old"]
        real_wait = getattr(library_module, "_entry_wait", library_module._registration_wait)
        real_execute = lanes._ConnectionLoan.execute
        real_returned = target._sql_owner._returned
        read_targets = []
        clock = [1000.0]
        read_failure = OSError("explicit-R12-R-read-failure-after-real-execute")

        def peer(lock):
            with lock:
                held.set()
                assert release.wait(5), "barrier cleanup bound, not a positive oracle"
            peer_done.set()

        def begin_peer(lock):
            assert not peers
            t = threading.Thread(target=peer, args=(lock,), name="r12-peer-" + mode)
            peers.append(t)
            t.start()
            assert held.wait(5)

        def wait(delay):
            assert not target._sql_root_owned()
            waits.append(delay)
            trace.append("OUTSIDE_ROOT_WAIT")
            if mode == "budget":
                clock[0] = 1001.0
            release.set()
            assert peer_done.wait(5)
            if mode != "budget":
                real_wait(delay)

        query = "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?"

        def execute(loan, sql, parameters=()):
            cursor = real_execute(loan, sql, parameters)
            if loan.owner is target._sql_owner and sql == query and parameters == ("old",):
                assert loan.lane == "R" and not target._sql_root_owned()
                reads.append("REAL_R")
                read_targets.append(loan)
                if mode == "uncertain":
                    cursor.close()
                    raise read_failure
            return cursor

        def returned(loan):
            result = real_returned(loan)
            if mode == "root-after-R" and read_targets and loan is read_targets[0]:
                assert loan.closed and not target._sql_root_owned()
                begin_peer(root)
            return result

        actual = None
        try:
            with patch.context() as local:
                local.setattr(library_module, "_entry_wait", wait, raising=False)
                local.setattr(lanes._ConnectionLoan, "execute", execute)
                local.setattr(target._sql_owner, "_returned", returned)
                if mode == "budget":
                    local.setattr(library_module, "_entry_clock", lambda: clock[0])
                if mode in ("root", "budget"):
                    begin_peer(root)
                elif mode in ("S", "capture-default"):
                    begin_peer(session)

                def call():
                    if mode == "capture-default":
                        return target._reconcile_entry_target("old")
                    if entry == "strict":
                        return target._reconcile_entry_target("old", retry_contention=True)
                    return target.chunks("old")

                if mode in ("budget", "capture-default"):
                    with pytest.raises(StateConflict) as rejected:
                        call()
                    actual = rejected.value
                    assert actual.args == ("SESSION_OPERATION_IN_PROGRESS",)
                    assert target._sql_fenced.version("old") == stamp and reads == []
                    assert len(waits) == (1 if mode == "budget" else 0)
                elif mode == "uncertain":
                    with pytest.raises(OSError) as rejected:
                        call()
                    actual = rejected.value
                    assert actual is read_failure
                    assert target._sql_fenced.version("old") == stamp and waits == []
                    assert reads == ["REAL_R"]
                elif entry == "strict":
                    assert call() is None
                    assert target._sql_fenced.version("old") == 0
                    assert 1 <= len(waits) <= 1000
                    assert all(0 < value <= 0.001 for value in waits)
                    assert reads == ["REAL_R"] * (2 if mode == "root-after-R" else 1)
                else:
                    values = call()
                    assert [value.to_dict() for value in values] == [CHUNK]
                    # R13HAND01(1): query-only read keeps the stamp and needs no S.
                    assert target._sql_fenced.version("old") == stamp
                    assert len(waits) == (0 if mode == "S" else 1)
                    assert all(0 < value <= 0.001 for value in waits)
                    assert reads == ["REAL_R"] * (2 if mode == "root-after-R" else 1)
            if entry == "strict" and mode in ("root", "S", "root-after-R"):
                assert [value.to_dict() for value in target.chunks("old")] == [CHUNK]
        finally:
            release.set()
            for peer_thread in peers:
                peer_thread.join(5)
                assert not peer_thread.is_alive()
            (folder / "entry-wait.json").write_text(
                json.dumps(
                    {
                        "mode": mode,
                        "entry": entry,
                        "native_commit_returned": True,
                        "actual_commit_primary": type(primary).__name__,
                        "stamp_before": stamp,
                        "stamp_after": target._sql_fenced.version("old"),
                        "waits": waits,
                        "trace": trace,
                        "R": reads,
                        "error": {"type": type(actual).__name__, "args": actual.args}
                        if actual
                        else None,
                        "explicit_read_fault": mode == "uncertain",
                        "clock_deadline": 1001.0 if mode == "budget" else None,
                        "fake_ACK_or_native_return": False,
                    },
                    indent=2,
                ),
                encoding="utf8",
            )
        assert_new(target, pending=1)
        assert target._sql_owner.coordinator.snapshot() == ()
