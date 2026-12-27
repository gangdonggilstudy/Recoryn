"""U2 hand lane/queue oracles. Actual store routes become connected in stage 2."""

from __future__ import annotations

import json
import sqlite3
import sys
import threading
import time
from contextlib import ExitStack, contextmanager
from dataclasses import replace
from pathlib import Path

import pytest

from recoryn.content import ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict
from recoryn.jobs import JobState, JobStore
from recoryn.storage import ChunkWriter, Library, _coordination
from recoryn.storage import _library_db as db
from recoryn.storage import library as library_module

pytestmark = pytest.mark.unit
L_IDS = tuple(f"G04-HU2-L{i:02d}" for i in range(1, 25))
A_IDS = tuple(f"G04-HU2-A{i:02d}" for i in range(1, 13))


class Clock:
    def __init__(self):
        self.now = 100.0

    def __call__(self):
        return self.now


@pytest.fixture
def model(tmp_path):
    path = tmp_path / "library.sqlite"
    connection = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    connection.execute("PRAGMA journal_mode=WAL").close()
    connection.execute("PRAGMA user_version=1").close()
    connection.execute("CREATE TABLE counter(n INTEGER NOT NULL)").close()
    connection.execute("INSERT INTO counter VALUES(7)").close()
    connection.execute("CREATE TABLE deleted_sessions(session_id TEXT,generation INTEGER)").close()
    connection.close()
    identity = db._DatabaseIdentity.read(path)
    owner_key, run, cap = object(), object(), object()

    def genuine(owner, actual_run, capability):
        return owner is owner_key and actual_run is run and capability is cap

    clock = Clock()
    queue = db._WriteCoordinator(identity, capture_check=genuine, clock=clock)
    owner = db._DatabaseOwner(queue, authority_owner=True)
    yield path, owner, queue, clock, (owner_key, run, cap)
    # Test actors must explicitly return requests before this owner drain.
    assert not queue.snapshot(), "a test left a pending/granted request"
    owner.close()


def request(queue, binding, *, kind="management", deadline=None):
    proof = queue.capture_proof(*binding) if kind == "capture" else None
    return queue.request(kind, proof=proof, deadline=deadline)


@contextmanager
def grant(queue, binding, *, kind="management"):
    token = request(queue, binding, kind=kind)
    queue.acquire(token)
    try:
        yield token
    finally:
        queue.finish(token)


def scalar(owner, sql="SELECT n FROM counter"):
    with owner.borrow("R") as loan:
        return loan.execute(sql).fetchone()[0]


def actor(function):
    entered, result, errors = threading.Event(), [], []

    def run():
        entered.set()
        try:
            result.append(function())
        except BaseException as error:
            errors.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    assert entered.wait(2)
    return thread, result, errors


def joined(value):
    thread, result, errors = value
    thread.join(5)
    assert not thread.is_alive(), "finite cleanup timeout; not a mutation kill oracle"
    assert not errors, errors
    return result


def store_case(case, tmp_path, monkeypatch):
    with Library(tmp_path) as library, ContentStore(library) as content:
        library.create_session("session")
        if case == 22:
            connections, nested_library = [], []
            original_live, original_get = content._live, library.get_session
            inside = [False]

            def get(*args, **kwargs):
                if inside[0]:
                    nested_library.append(True)
                return original_get(*args, **kwargs)

            def live(connection, session_id):
                connections.append(connection)
                inside[0] = True
                try:
                    return original_live(connection, session_id)
                finally:
                    inside[0] = False

            monkeypatch.setattr(library, "get_session", get)
            monkeypatch.setattr(content, "_live", live)
            revision = content.create_transcript("session", [Segment("s1", 0, 1, "literal")])
            assert content.transcript(revision)["segments"][0]["text"] == "literal"
            assert connections and all(isinstance(c, sqlite3.Connection) for c in connections)
            assert nested_library == [], "Content SQL must not reenter Library SQL"
            return
        with JobStore(library.db_path) as jobs:
            job = jobs.create("STT", "literal-input")
            jobs.bind_session(job.job_id, "session")
            attempt = jobs.claim(job.job_id, "worker")
            if case == 21:
                _library_boundary_subtraces(tmp_path, monkeypatch)
                original = content._create_transcript
                supplied, same = [], []

                def create(connection, *args, **kwargs):
                    supplied.append(connection)
                    same.append(connection is jobs._db)
                    return original(connection, *args, **kwargs)

                monkeypatch.setattr(content, "_create_transcript", create)
                revision = content.publish_transcript(
                    jobs, attempt, "session", [Segment("s1", 0, 1, "literal")]
                )
                assert supplied and same == [True]
                assert all(isinstance(c, sqlite3.Connection) for c in supplied)
                assert jobs.get(job.job_id).state == JobState.SUCCEEDED
                assert jobs.get(job.job_id).result_ref == revision
                assert len(content.list_revisions("session")) == 1
                return
            with sqlite3.connect(library.db_path) as preparation:
                preparation.execute("CREATE TABLE callback_values(value TEXT)")
            preparation.close()
            primary, seen = RuntimeError("literal-callback-failure"), []

            def publisher(connection):
                assert isinstance(connection, sqlite3.Connection)
                assert connection is jobs._db
                connection.execute("INSERT INTO callback_values VALUES('candidate')")
                if case == 23:
                    seen.append(primary)
                    raise primary
                try:
                    connection.execute("UPDATE jobs SET fence=fence+1")
                except sqlite3.DatabaseError as actual:
                    seen.append(actual)
                    raise
                pytest.fail("protected SQL did not reach the native authorizer")

            with pytest.raises(RuntimeError if case == 23 else sqlite3.DatabaseError) as raised:
                jobs.complete_with(job.job_id, attempt.attempt_id, attempt.fence, publisher)
            assert raised.value is seen[0]
            if case == 24:
                assert raised.value.sqlite_errorcode == 23
            assert jobs.get(job.job_id).state == JobState.RUNNING
            with sqlite3.connect(library.db_path) as observation:
                assert observation.execute("SELECT COUNT(*) FROM callback_values").fetchone() == (
                    0,
                )
            observation.close()
            observed = []

            def allowed(connection):
                observed.append(
                    tuple(connection.execute("SELECT COUNT(*) FROM callback_values").fetchone())
                )
                return "good"

            assert (
                jobs.complete_with(
                    job.job_id, attempt.attempt_id, attempt.fence, allowed
                ).result_ref
                == "good"
            )
            assert observed == [(0,)]


def _fetch_cleanup_subtrace(tmp_path):
    """L14: actual native fetch primary + explicitly injected close secondary."""
    observations = []

    def run(route, fail_fetch, fail_close):
        primaries, calls, closes = [], [], []
        secondary = OSError("explicit-cursor-close-secondary")

        class Cursor(sqlite3.Cursor):
            def fetchone(self):
                try:
                    return super().fetchone()
                except BaseException as actual:
                    primaries.append(actual)
                    raise

            def fetchall(self):
                try:
                    return super().fetchall()
                except BaseException as actual:
                    primaries.append(actual)
                    raise

            def close(self):
                super().close()
                closes.append("actual-close-returned")
                if fail_close:
                    raise secondary

        class Connection(sqlite3.Connection):
            def execute(self, sql, parameters=()):
                return self.cursor(factory=Cursor).execute(sql, parameters)

        native = sqlite3.connect(":memory:", factory=Connection)

        def expression(value):
            calls.append(value)
            if value == 2:
                raise ValueError("native expression evaluation failure")
            return value

        native.create_function("cleanup_expression", 1, expression)
        sql = (
            "SELECT cleanup_expression(x) FROM (SELECT 1 AS x UNION ALL SELECT 2)"
            if fail_fetch
            else "SELECT 7"
        )
        try:
            with pytest.raises(sqlite3.OperationalError if fail_fetch else OSError) as raised:
                if route == "materialize":
                    db._SQLAccess.materialize(native, sql, ())
                else:
                    db._DatabaseOwner._scalar(native, sql)
            assert closes == ["actual-close-returned"]
            if fail_fetch:
                assert len(primaries) == 1 and calls == [1, 2]
                assert type(primaries[0]) is sqlite3.OperationalError
                assert primaries[0].sqlite_errorcode == sqlite3.SQLITE_ERROR
                assert primaries[0].args == ("user-defined function raised exception",)
                assert raised.value is primaries[0], "NATIVE_FETCH_PRIMARY_MUST_SURVIVE_CLOSE"
                assert getattr(raised.value, "__notes__", []) == (
                    ["secondary SQL cleanup error: OSError"] if fail_close else []
                )
            else:
                assert raised.value is secondary and primaries == [] and calls == []
            observations.append(
                {
                    "route": route,
                    "native_fetch_fault": fail_fetch,
                    "explicit_close_fault": fail_close,
                    "primary_preserved": not fail_fetch or raised.value is primaries[0],
                    "type": type(raised.value).__name__,
                    "args": raised.value.args,
                    "code": getattr(raised.value, "sqlite_errorcode", None),
                    "notes": getattr(raised.value, "__notes__", []),
                    "actual_calls": calls,
                    "close_events": closes,
                }
            )
        finally:
            native.close()

    for route in ("materialize", "scalar"):
        for fail_fetch, fail_close in ((True, False), (True, True), (False, True)):
            run(route, fail_fetch, fail_close)
    (tmp_path / "L14-fetch-cleanup-subtrace.json").write_text(
        json.dumps(observations, indent=2), encoding="utf8"
    )


def _owner_lifecycle_subtrace(tmp_path):
    """L18: no active loan/reader; close Library normally, then use the same Job."""
    library = Library(tmp_path / "independent-owner")
    jobs = JobStore(library.db_path)
    queue = library._sql_owner.coordinator
    original = jobs.create("STT", "fixed-owner-lifetime")
    assert queue._owner_count == 2 and queue.snapshot() == ()
    primary = None
    try:
        library.close()
        assert queue._owner_count == 1 and not queue._closing
        assert jobs.get(original.job_id) == original
        later = jobs.create("STT", "after-library-close")
        assert jobs.get(later.job_id) == later
        (tmp_path / "L18-independent-owner-subtrace.json").write_text(
            json.dumps(
                {
                    "Library_close_returned": True,
                    "same_Job_handle_used": True,
                    "remaining_owner_count": queue._owner_count,
                    "pending": queue.snapshot(),
                }
            ),
            encoding="utf8",
        )
    except BaseException as body_error:
        primary = body_error
        raise
    finally:
        errors = []
        for close in (jobs.close, library.close):
            try:
                close()
            except BaseException as secondary:
                errors.append(secondary)
        if errors:
            if primary is not None:
                for error in errors:
                    primary.add_note("secondary test cleanup: " + type(error).__name__)
            else:
                raise errors[0]


def _handled_outer_case(site, mode, tmp_path, monkeypatch):
    """Actual operations under a handled outer error; cleanup faults are explicit."""
    library = Library(tmp_path / (site + "-" + mode))
    library.create_session("session")
    queue = library._sql_owner.coordinator
    jobs = JobStore(library.db_path) if site == "job_finish" else None
    native = sqlite3.connect(library.db_path, isolation_level=None) if site == "bootstrap" else None
    writer = descriptor = None
    if site == "register_finish":
        library.transition("session", SessionState.RECORDING, 0)
        block = PCMBlock(
            "session", "mic", "epoch", 0, AudioFormat(48000, 1), 2, b"\x01\x00" * 2, 0, 0, 0
        )
        writer = ChunkWriter(library.root, block, chunk_id="actual-sealed")
        writer.append(block)
        descriptor = writer.seal()
    outer = ValueError("handled-outer-not-body")
    body_error = RuntimeError("explicit-own-body")
    secondary = (
        library_module._HealthDeferred("explicit-after-real-root-reacquire")
        if site == "root_reacquire"
        else OSError("explicit-after-real-cleanup")
    )
    events, escaped = [], None
    body_fault, cleanup_fault = mode == "body", mode != "success"
    real_finish = queue.finish
    real_release = db._ConnectionLoan.release
    real_acquire = library._acquire_sql_root
    real_guard = library._registration_commit_guard
    armed = [False]

    def finish(request):
        caller = sys._getframe(1).f_code.co_name
        result = real_finish(request)
        events.append(("finish", caller, request.state))
        target = (
            (site == "bootstrap" and caller == "_bootstrap_write")
            or (site == "job_finish" and caller == "_transaction_impl")
            or (site == "reservation_finish" and caller == "_sql_reservation_impl")
            or (site == "register_finish" and caller == "_register_chunk")
        )
        if target and cleanup_fault:
            raise secondary
        return result

    def release(loan, primary=None):
        result = real_release(loan, primary)
        if site == "reservation_yield" and loan.owner is library._sql_owner and loan.lane == "M":
            events.append(("loan-release", loan.closed, loan.owner._active))
            if cleanup_fault:
                raise secondary
        return result

    def acquire(state):
        result = real_acquire(state)
        if site == "root_reacquire" and armed[0]:
            events.append(("root-reacquire", library._sql_root_owned()))
            if cleanup_fault:
                raise secondary
        return result

    def guard(*args):
        result = real_guard(*args)
        if site == "register_finish" and body_fault:
            raise body_error
        return result

    def body():
        if body_fault:
            raise body_error

    def operation():
        if site == "bootstrap":
            with db._bootstrap_write(library.db_path, native):
                assert native.execute("SELECT 1").fetchone() == (1,)
                if body_fault:
                    native.execute("BEGIN IMMEDIATE").close()
                body()
        elif site == "job_finish":
            with jobs._transaction():
                assert tuple(jobs._db.execute("SELECT 1").fetchone()) == (1,)
                body()
        elif site in ("reservation_finish", "reservation_yield"):
            with library._sql_reservation("session", connection=site == "reservation_yield") as (
                request,
                loan,
            ):
                assert request.state == "GRANTED"
                if loan is not None:
                    assert tuple(loan.execute("SELECT 1").fetchone()) == (1,)
                body()
        elif site == "root_reacquire":
            with library._sql_bound_scope("health"), library._sql_root():
                armed[0] = True
                with library._without_root():
                    assert not library._sql_root_owned()
                    body()
        else:
            assert site == "register_finish"
            library.register_chunk(descriptor)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(queue, "finish", finish)
            patch.setattr(db._ConnectionLoan, "release", release)
            patch.setattr(library, "_acquire_sql_root", acquire)
            patch.setattr(library, "_registration_commit_guard", guard)
            try:
                raise outer
            except ValueError:
                try:
                    operation()
                except BaseException as actual:
                    escaped = actual
        expected = body_error if body_fault else secondary if cleanup_fault else None
        assert escaped is expected, "OWN_BODY_PRIMARY_OR_CLEANUP_ONLY_IDENTITY"
        assert getattr(outer, "__notes__", []) == [], "HANDLED_OUTER_MUST_NOT_RECEIVE_NOTES"
        assert getattr(body_error, "__notes__", []) == (
            ["secondary SQL cleanup error: " + type(secondary).__name__] if body_fault else []
        )
        assert queue.snapshot() == () and library._sql_owner._active == 0
        assert not library._sql_root_owned()
        if jobs is not None:
            assert jobs._sql_owner._active == 0 and jobs._db.in_transaction is False
        if site == "root_reacquire":
            assert events == [("root-reacquire", True)]
        if site == "reservation_yield":
            assert any(e[0] == "loan-release" and e[1] is True for e in events)
        if site == "register_finish":
            assert len(library.chunks("session")) == (0 if body_fault else 1)
            own_finish = [e for e in events if e[:2] == ("finish", "_register_chunk")]
            assert len(own_finish) == (1 if body_fault else 0)
        return {
            "site": site,
            "mode": mode,
            "outer_notes": getattr(outer, "__notes__", []),
            "same_actual_object": escaped is expected,
            "actual_type": type(escaped).__name__,
            "actual_args": escaped.args if escaped is not None else None,
            "notes": getattr(escaped, "__notes__", []),
            "events": events,
            "cleanup_fault_explicit": cleanup_fault,
            "pending": queue.snapshot(),
        }
    finally:
        if native is not None:
            native.close()
        if writer is not None:
            writer.abort()
        if jobs is not None:
            jobs.close()
        library.close()


def _handled_outer_subtraces(tmp_path, monkeypatch):
    rows = []
    for site in (
        "bootstrap",
        "job_finish",
        "reservation_finish",
        "reservation_yield",
        "root_reacquire",
    ):
        for mode in ("success", "body", "cleanup"):
            rows.append(_handled_outer_case(site, mode, tmp_path, monkeypatch))
    for mode in ("success", "body"):
        rows.append(_handled_outer_case("register_finish", mode, tmp_path, monkeypatch))
    assert len(rows) == 17
    (tmp_path / "L14-handled-outer-subtraces.json").write_text(
        json.dumps(
            {
                "feasible17": rows,
                "excluded": [
                    {
                        "site": "register_finish",
                        "mode": "cleanup",
                        "reason": "successful commit already terminalizes supplied request in inner reservation; no fake pending state",
                    }
                ],
            },
            indent=2,
        ),
        encoding="utf8",
    )


@pytest.mark.parametrize("case", range(1, 25), ids=L_IDS)
def test_library_db_lane(case, model, tmp_path, monkeypatch):
    path, owner, queue, clock, binding = model
    if case >= 21:
        if case == 21:
            _r8_reconciliation_subtraces(tmp_path, monkeypatch)
            _r8_registration_inputs(tmp_path)
            _r8_append_cuts(tmp_path, monkeypatch)
            _r8_gate_cuts(tmp_path)
            _r8_content_fence_inputs(tmp_path)
            _r8_capture_registration_inputs(tmp_path)
            _r8_session_fence_entries(tmp_path, monkeypatch)
            _r8_health_detail_inputs(tmp_path)
            _r8_health_conflicts(tmp_path)
            _r8_write_fence_cleanup(tmp_path, monkeypatch)
            _names_publication_subtrace(tmp_path, monkeypatch)
            _memory_job_subtrace(tmp_path)
            _append_index_subtrace(tmp_path, monkeypatch)
            _loose_capture_index_subtrace(tmp_path, monkeypatch)
            _capture_index_generation_subtrace(tmp_path, monkeypatch)
            _r10_observation_subtraces(tmp_path, monkeypatch)
            _r11_subtraces(tmp_path, monkeypatch)
            for mode in ("read", "stamp-once", "stamp-budget", "deleted", "tmp", "bad-row"):
                _r13_query_only_case(tmp_path, monkeypatch, mode)
            _r15_query_only_branches(tmp_path, monkeypatch)
            _r16_capture_scope_reads(tmp_path, monkeypatch)
            _r16_retry_once(tmp_path, monkeypatch)
            _r16_fence_free_differential(tmp_path, monkeypatch)
            _r16_page_intents(tmp_path)
            _r16_call_counts(tmp_path, monkeypatch)
            _r16_replaced_between_statements(tmp_path, monkeypatch)
            for subtrace in (
                _r16_p1_invalid_ids,
                _r16_p5_fence_cleared_between_cuts,
                _r16_p6a_fence_after_query,
                _r16_p7_page_fence_after_query,
                _r16_p8_version_after_r_open,
                _r16_p10_deletion_status_restored,
                _r16_m05_recover_session,
                _r16_m05_capture_scope_reads,
                _r16_m05_sql_capture_reads,
                _r17_r11_combined_states,
            ):
                subtrace(tmp_path, monkeypatch)
        store_case(case, tmp_path / "actual-stores", monkeypatch)
        if case == 22:
            _store_error_subtraces(tmp_path, monkeypatch)
        return
    if case in (1, 2, 3, 12, 14, 16):
        kind = "capture" if case == 3 else "management"
        lane = "L" if case == 1 else "W" if case == 3 else "M"
        with grant(queue, binding, kind=kind) as token, owner.borrow(lane, token) as loan:
            if case == 1:
                assert [
                    loan.execute("PRAGMA " + k).fetchone()[0]
                    for k in (
                        "journal_mode",
                        "synchronous",
                        "foreign_keys",
                        "busy_timeout",
                        "user_version",
                    )
                ] == ["wal", 2, 1, 0, 1]
                assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
            elif case == 14:
                original = RuntimeError("body")
                with pytest.raises(RuntimeError) as raised, loan.transaction():
                    loan.execute("UPDATE counter SET n=8")
                    raise original
                assert raised.value is original
                assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
            else:
                trace = []
                loan._check().set_trace_callback(trace.append)
                try:
                    with loan.transaction():
                        loan.execute("UPDATE counter SET n=8")
                        if case == 12:
                            with owner.borrow("M", token) as inner, inner.transaction():
                                assert inner is loan
                                assert inner.execute("SELECT n FROM counter").fetchone() == (8,)
                        if case == 16:

                            def foreign_rollback():
                                with pytest.raises(db._LaneError, match="SQL_LOAN_OWNER_INVALID"):
                                    loan._command("ROLLBACK")

                            joined(actor(foreign_rollback))
                            assert loan._check().in_transaction
                    assert trace.count("BEGIN IMMEDIATE") == 1
                    assert trace.count("COMMIT") == 1
                    assert loan.execute("SELECT n FROM counter").fetchone() == (8,)
                finally:
                    loan._check().set_trace_callback(None)
        assert scalar(owner) == (7 if case in (1, 14) else 8)
        if case == 1:
            _cursor_compat_subtrace(tmp_path, owner)
            _loan_boundary_subtraces(tmp_path, owner, queue, binding)
        if case == 14:
            _fetch_cleanup_subtrace(tmp_path)
            _handled_outer_subtraces(tmp_path, monkeypatch)
            _native_debt_subtraces(tmp_path, monkeypatch)
            _reader_cleanup_subtraces(tmp_path, monkeypatch)
            _durable_reader_cleanup_subtraces(tmp_path, monkeypatch)
            _r8_rollback_subtraces(tmp_path)
            _r8_bootstrap_cleanup(tmp_path)
    elif case == 4:
        originals = []
        with pytest.raises(sqlite3.OperationalError) as raised, owner.borrow("R") as loan:
            with loan.transaction():
                try:
                    loan.execute("UPDATE counter SET n=8")
                except sqlite3.OperationalError as actual:
                    originals.append(actual)
                    raise
        assert raised.value is originals[0] and raised.value.sqlite_errorcode == 8
        assert scalar(owner) == 7
    elif case in (5, 10, 18):
        token = request(queue, binding) if case == 18 else None
        owner.close()
        assert owner.state == "CLOSED"
        if token is not None:
            with pytest.raises(db._LaneError, match="COORDINATOR_CLOSED"):
                queue.try_acquire(token)
            queue.cancel(token)
        fresh = db._coordinator_for(path)
        assert fresh.nonce is not queue.nonce
        assert fresh.identity == queue.identity
        if case == 18:
            _owner_lifecycle_subtrace(tmp_path)
            _r8_write_fence_cleanup(tmp_path, monkeypatch)
            _r9_cleanup_subtraces(tmp_path, monkeypatch)
            _r9_bound_read_cuts(tmp_path, monkeypatch)
            _r9_health_cas_edges(tmp_path)
            _r9_registry_identity(tmp_path)
            _r9_health_rejection_edges(tmp_path)
    elif case == 6:
        token = request(queue, binding)
        queue.acquire(token)
        loan = owner.try_borrow("M", token)
        assert loan is not None
        closing = threading.Event()
        original = owner.mark_closing

        def mark():
            original()
            closing.set()

        monkeypatch.setattr(owner, "mark_closing", mark)
        close_actor = actor(owner.close)
        assert closing.wait(2)
        assert close_actor[0].is_alive() and owner.state == "CLOSING"
        loan.release()
        assert close_actor[0].is_alive(), "D request still owns the operation"
        queue.finish(token)
        joined(close_actor)
        assert owner.state == "CLOSED"
    elif case == 7:
        owner.mark_closing()
        with pytest.raises(db._LaneError, match="DATABASE_OWNER_CLOSED"):
            owner.try_borrow("R")
        assert owner._active == 0
    elif case == 8:
        original = RuntimeError("actual-close-return-fault")
        calls = []

        class Connection(sqlite3.Connection):
            def close(self):
                super().close()
                calls.append("actual-close")
                if len(calls) == 1:
                    raise original

        connection = sqlite3.connect(path, factory=Connection, check_same_thread=False)
        owner._slots["L"].connection = connection
        with pytest.raises(RuntimeError) as raised:
            owner.close()
        assert raised.value is original and owner.state == "CLOSING"
        assert calls == ["actual-close"]
        owner.close()
    elif case == 9:
        original = OSError("connect")

        def fail(_lane):
            raise original

        monkeypatch.setattr(owner, "_open", fail)
        with grant(queue, binding) as token:
            with pytest.raises(OSError) as raised:
                owner.try_borrow("M", token)
            assert raised.value is original
            assert token.held == [("D", queue)]
            assert owner._active == 0
        _constructor_configuration_subtraces(tmp_path, monkeypatch)
        _r8_constructor_post_audit_subtraces(tmp_path, monkeypatch)
    elif case == 11:
        entered = threading.Event()
        release = threading.Event()

        def first():
            with grant(queue, binding) as token, owner.borrow("M", token) as loan:
                with loan.transaction():
                    loan.execute("UPDATE counter SET n=n+1")
                    entered.set()
                    assert release.wait(3)

        first_actor = actor(first)
        assert entered.wait(2)
        second_entered = threading.Event()

        def second():
            token = request(queue, binding)
            assert not queue.try_acquire(token)
            second_entered.set()
            queue.acquire(token)
            try:
                with owner.borrow("M", token) as loan, loan.transaction():
                    loan.execute("UPDATE counter SET n=n+1")
            finally:
                queue.finish(token)

        second_actor = actor(second)
        assert second_entered.wait(2)
        release.set()
        joined(first_actor)
        joined(second_actor)
        assert scalar(owner) == 9
    elif case == 13:
        with pytest.raises(db._LaneError, match="CAPTURE_BINDING_INVALID"):
            queue.request("capture")
        for wrong in (
            (object(), binding[1], binding[2]),
            (binding[0], object(), binding[2]),
            (binding[0], binding[1], object()),
        ):
            with pytest.raises(db._LaneError, match="CAPTURE_BINDING_INVALID"):
                queue.capture_proof(*wrong)
        proof = queue.capture_proof(*binding)
        with pytest.raises(db._LaneError, match="CAPTURE_BINDING_INVALID"):
            queue.request("capture", proof=replace(proof))
        assert queue.snapshot() == () and scalar(owner) == 7
    elif case == 15:
        with grant(queue, binding) as token, owner.borrow("M", token) as loan:
            with loan.transaction():
                loan.execute("UPDATE counter SET n=8")
                assert joined(actor(lambda: scalar(owner))) == [7]
        assert scalar(owner) == 8
    elif case == 17:
        _coordination.check_write_allowed(path.parent, "s")
        with sqlite3.connect(path) as preparation:
            preparation.execute("INSERT INTO deleted_sessions VALUES('s',1)")
        preparation.close()
        from recoryn.domain import StateConflict

        with pytest.raises(StateConflict, match="Writer deletion generation has been revoked"):
            _coordination.check_write_allowed(path.parent, "s")
    elif case == 19:
        backup = path.with_suffix(".old")
        path.rename(backup)
        connection = sqlite3.connect(path)
        connection.close()
        with pytest.raises(db._LaneError, match="DATABASE_REPLACED"):
            owner.try_borrow("R")
        assert owner._active == 0
    elif case == 20:
        with sqlite3.connect(path) as preparation:
            preparation.execute("PRAGMA user_version=2")
        preparation.close()
        with pytest.raises(db._LaneError, match="DATABASE_VERSION_INVALID"):
            owner.try_borrow("R")
        assert owner._active == 0
    else:
        pytest.fail("unknown hand L row")


@pytest.mark.parametrize("case", range(1, 13), ids=A_IDS)
def test_library_db_arbiter(case, model):
    _path, owner, queue, clock, binding = model
    first = request(queue, binding)
    queue.acquire(first)
    late = request(
        queue, binding, kind="content" if case == 4 else "job" if case == 3 else "management"
    )
    proof = queue.capture_proof(*binding)
    capture = queue.request("capture", proof=proof, deadline=105)
    trace = ["M1"]
    if case == 2:
        queue.cancel(late)
        late = request(queue, binding)
    if case in (1, 2, 3, 4, 5, 6):
        extra = None
        if case in (5, 6):
            owner2, run2, cap2 = object(), object(), object()
            genuine = queue._capture_check
            queue._capture_check = lambda o, r, c: (
                genuine(o, r, c) or (o is owner2 and r is run2 and c is cap2)
            )
            extra = request(queue, (owner2, run2, cap2), kind="capture")
        queue.finish(first)
        assert not queue.try_acquire(late)
        queue.acquire(capture)
        trace.append("W0")
        queue.finish(capture)
        if extra is not None:
            follow = request(queue, binding, kind="capture") if case == 6 else None
            if follow is not None:
                assert not queue.try_acquire(follow)
            queue.acquire(extra)
            trace.append("W1")
            queue.finish(extra)
            if follow is not None:
                queue.acquire(follow)
                trace.append("W0next")
                queue.finish(follow)
        queue.acquire(late)
        trace.append("M2")
        queue.finish(late)
        assert trace == (
            {5: ["M1", "W0", "W1", "M2"], 6: ["M1", "W0", "W1", "W0next", "M2"]}.get(
                case, ["M1", "W0", "M2"]
            )
        )
        return
    queue.finish(first)
    if case == 7:
        h, k = db._RankGate(queue, "H"), db._RankGate(queue, "K")
        snapshots = []
        for failed in ("H", "K", "C"):
            queue.acquire(capture)
            before = (capture.ordinal, capture.created, capture.deadline)
            acquired = []
            failed_gate = h if failed == "H" else k if failed == "K" else None
            if failed_gate is not None:
                failed_gate._mutex.acquire()
            else:
                owner._slots["W"] = db._Slot()
                owner._slots["W"].mutex.acquire()
            try:
                for gate in (h, k):
                    if not gate.try_acquire(capture):
                        break
                    acquired.append(gate)
                else:
                    assert owner.try_borrow("W", capture) is None
                held = [rank for rank, _resource in capture.held]
                assert held == {"H": ["D"], "K": ["D", "H"], "C": ["D", "H", "K"]}[failed]
            finally:
                if failed_gate is not None:
                    failed_gate._mutex.release()
                else:
                    owner._slots["W"].mutex.release()
                for gate in reversed(acquired):
                    gate.release(capture)
                queue.yield_permit(capture)
            assert capture.held == []
            assert (capture.ordinal, capture.created, capture.deadline) == before
            assert not queue.try_acquire(late)
            snapshots.append(capture.state)
        assert snapshots == ["PENDING", "PENDING", "PENDING"]
        queue.acquire(capture)
        queue.finish(capture)
    elif case == 8:
        queue.cancel(capture)
        assert capture.state == "CANCELLED"
    elif case in (9, 10):
        if case == 10:
            for _ in range(3):
                with queue._condition:
                    queue._condition.notify_all()
                assert capture.created == 100 and capture.deadline == 105
        clock.now = 105
        with pytest.raises(db._PermitExpired, match="PERMIT_EXPIRED"):
            queue.try_acquire(capture)
        assert capture.state == "EXPIRED"
    elif case == 11:
        queue.acquire(capture)
        with owner.borrow("W", capture) as loan:
            with loan.transaction():
                loan.execute("UPDATE counter SET n=8")
            with pytest.raises(db._LaneError, match="TRANSACTION_REQUIRES_NEW_ADMISSION"):
                with loan.transaction():
                    pytest.fail("new transaction reused a grant")
        queue.finish(capture)
    elif case == 12:
        queue.acquire(capture)
        h, k = db._RankGate(queue, "H"), db._RankGate(queue, "K")
        assert h.try_acquire(capture) and k.try_acquire(capture, exclusive=True)
        with pytest.raises(db._LaneError, match="LOWER_LEASE_STILL_HELD"):
            queue.yield_permit(capture)
        k.release(capture)
        h.release(capture)
        queue.finish(capture)
        assert capture.held == [], "removal S may only start after all lower leases returned"
    else:
        pytest.fail("unknown hand A row")
    queue.acquire(late)
    queue.finish(late)
    assert queue.snapshot() == ()
    if case == 12:
        _r8_protocol_subtrace(model[0].parent, owner, queue, binding)
        _request_input_subtrace(tmp_path=model[0].parent, owner=owner, queue=queue, binding=binding)


def test_library_db_literal_audit():
    assert len(L_IDS) == len(set(L_IDS)) == 24
    assert L_IDS[0] == "G04-HU2-L01" and L_IDS[-1] == "G04-HU2-L24"
    assert len(A_IDS) == len(set(A_IDS)) == 12
    assert A_IDS[0] == "G04-HU2-A01" and A_IDS[-1] == "G04-HU2-A12"
    assert set(L_IDS).isdisjoint(A_IDS)
    assert sqlite3.SQLITE_READONLY == 8 and sqlite3.SQLITE_AUTH == 23
    assert sqlite3.SQLITE_BUSY == 5 and sqlite3.SQLITE_LOCKED == 6
    assert issubclass(db._PermitExpired, db._LaneError)
    assert not issubclass(db._PermitExpired, sqlite3.Error)
    assert db._DatabaseIdentity.__dataclass_params__.frozen


def _native_debt_case(mode, tmp_path, monkeypatch):
    """L14: explicit pre-effect faults, independent committed-R hand oracle."""
    connect = sqlite3.connect
    primary = OSError("explicit-before-native-M-commit")
    secondary = OSError("explicit-before-native-M-rollback")
    flags = {"commit": False, "rollback": False, "M": None}
    events = []

    class Connection(sqlite3.Connection):
        def execute(self, sql, parameters=(), /):
            if self is flags["M"]:
                events.append(["SQL", sql])
            return super().execute(sql, parameters)

        def commit(self):
            if self is flags["M"]:
                events.append(["COMMIT", "explicit_before_native" if flags["commit"] else "real"])
                if flags["commit"]:
                    raise primary
            return super().commit()

        def rollback(self):
            if self is flags["M"]:
                events.append(
                    ["ROLLBACK", "explicit_before_native" if flags["rollback"] else "real"]
                )
                if flags["rollback"]:
                    raise secondary
            return super().rollback()

    def factory(*args, **kwargs):
        kwargs["factory"] = Connection
        return connect(*args, **kwargs)

    with monkeypatch.context() as patch:
        patch.setattr(sqlite3, "connect", factory)
        library = Library(tmp_path / ("native-debt-" + mode))

    def committed(sid):
        connection = connect(library.db_path.as_uri() + "?mode=ro", uri=True, isolation_level=None)
        try:
            cursor = connection.execute(
                "SELECT state,state_version FROM sessions WHERE session_id=?", (sid,)
            )
            try:
                return cursor.fetchone()
            finally:
                cursor.close()
        finally:
            connection.close()

    row = {"mode": mode, "faults": "explicit pre-native COMMIT/rollback, not disk failures"}

    def save():
        row["events"] = events
        (tmp_path / ("L14-native-debt-" + mode + ".json")).write_text(
            json.dumps(row, indent=2), encoding="utf8"
        )

    try:
        library.create_session("old")
        assert committed("old") == ("CREATED", 0)
        owner = library._sql_owner
        slot = owner._slots["M"]
        flags["M"] = slot.connection
        if mode == "nested":
            trace = []
            flags["M"].set_trace_callback(trace.append)
            with library._transaction() as outer:
                loan = outer.loan
                token = loan.request
                assert loan.tx_depth == 1
                with library._transaction() as inner:
                    assert inner is outer and inner.loan is loan and loan.request is token
                    assert loan.tx_depth == 2
                    library.transition("old", SessionState.RECORDING, 0)
                    assert committed("old") == ("CREATED", 0)
                assert loan.tx_depth == 1
            flags["M"].set_trace_callback(None)
            assert committed("old") == ("RECORDING", 1)
            assert trace.count("BEGIN IMMEDIATE") == trace.count("COMMIT") == 1
            assert loan.tx_depth == 0 and loan.tx_request is None
            row.update(trace=trace, committed_old=committed("old"), explicit_depths=[1, 2, 1, 0])
        else:
            if mode in ("repair", "refuse"):
                flags.update(commit=True, rollback=True)
                with pytest.raises(OSError) as raised:
                    library.transition("old", SessionState.RECORDING, 0)
                assert raised.value is primary
                assert flags["M"].in_transaction and "old" in library._sql_fenced
                row.update(primary_same=True, primary_notes=list(getattr(primary, "__notes__", [])))
                flags["commit"] = False
                flags["rollback"] = mode == "refuse"
                stamp = library._sql_fenced.version("old")
                assert stamp > 0
                old = library.get_session("old")
                assert (old.state.value, old.state_version) == ("CREATED", 0)
                # R13HAND01(1): a query-only read keeps the logical fence stamp.
                assert library._sql_fenced.version("old") == stamp
                assert flags["M"].in_transaction
                # Record old-source absence without masking the committed-row oracle below.
                row.update(
                    debt_after_R=getattr(slot, "native_debt", "ABSENT_IN_PRIOR"),
                    M_transaction_after_R=True,
                    logical_fence_after_R=stamp,
                )
            else:
                library.transition("old", SessionState.RECORDING, 0)
                assert committed("old") == ("RECORDING", 1)
            marker = len(events)
            outcome = error = None
            try:
                outcome = library.create_session("later")
            except BaseException as actual:
                error = actual
            row.update(
                returned=outcome is not None,
                committed_later=committed("later"),
                error_type=type(error).__name__ if error else None,
                error_same=error is secondary,
                new_request_events=events[marker:],
            )
            save()
            if outcome is not None:
                assert committed("later") == ("CREATED", 0), (
                    "RETURNED_SESSION_MUST_HAVE_COMMITTED_ROW"
                )
            if mode == "refuse":
                assert outcome is None and error is secondary
                assert committed("later") is None and slot.native_debt and flags["M"].in_transaction
                assert not any(e[0] == "SQL" for e in events[marker:]), (
                    "CLEANUP_BEFORE_BUSINESS_SQL"
                )
                # Static default '{}' in sessions DDL: health is a read, not a cleanup ACK.
                health = library.capture_health("old")
                # R13HAND01(2): capture_health is a strict (non-query-only) entry.
                assert library._sql_fenced.version("old") == 0
                status = library.deletion_history_status()
                assert health == {} and slot.native_debt and flags["M"].in_transaction
                row.update(health=health, status=status, debt_while_observing=True)
                assert owner._active == 0 and owner._local.current is None
                assert owner.coordinator.snapshot() == ()
                flags["rollback"] = False
                library.create_session("after-clean")
                assert committed("after-clean") == ("CREATED", 0)
                row["committed_after_clean"] = committed("after-clean")
            else:
                assert error is None and outcome is not None
            assert not slot.native_debt and not flags["M"].in_transaction
            assert committed("old") == (("RECORDING", 1) if mode == "control" else ("CREATED", 0))
            if mode in ("repair", "refuse"):
                assert row["debt_after_R"] is True
                # R13HAND01(2): stamp 0 only after a strict write reconciles the fence.
                fence_before = library._sql_fenced.version("old")
                assert fence_before == (stamp if mode == "repair" else 0)
                library.transition("old", SessionState.RECORDING, 0)
                assert library._sql_fenced.version("old") == 0
                assert committed("old") == ("RECORDING", 1)
                row.update(
                    logical_fence_before_strict_write=fence_before,
                    logical_fence_after_strict_write=0,
                    committed_old_after_strict_write=committed("old"),
                )
        assert owner._active == 0 and owner._local.current is None
        assert owner.coordinator.snapshot() == ()
        row.update(cleanup_confirmed=True, native_debt=False, pending=[], active_loans=0)
        save()
        return row
    finally:
        flags.update(commit=False, rollback=False)
        library.close()


def _native_debt_subtraces(tmp_path, monkeypatch):
    rows = [
        _native_debt_case(mode, tmp_path, monkeypatch)
        for mode in ("repair", "refuse", "control", "nested")
    ]
    assert len(rows) == 4
    (tmp_path / "L14-native-debt-subtraces.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


def _memory_job_subtrace(tmp_path):
    from pathlib import Path

    from recoryn.domain import StateConflict

    observed = {}
    with JobStore(Path(":memory:")) as first, JobStore(Path(":memory:")) as second:
        assert first._connection is not second._connection
        assert first._sql_owner is second._sql_owner is None
        job = first.create("STT", "memory-hand", job_id="memory-job")
        with pytest.raises(KeyError):
            second.get(job.job_id)
        attempt = first.claim(job.job_id, "worker")
        supplied = []

        def publisher(connection):
            assert type(connection) is sqlite3.Connection and connection is first._connection
            supplied.append(connection)
            with pytest.raises(StateConflict, match="publication callbacks cannot reenter"):
                first.get(job.job_id)
            return "memory-result"

        result = first.complete_with(job.job_id, attempt.attempt_id, attempt.fence, publisher)
        assert result.state == JobState.SUCCEEDED and result.result_ref == "memory-result"
        assert len(supplied) == 1 and not first._connection.in_transaction
        observed.update(
            independent_memory_DBs=True,
            same_actual_callback_connection=True,
            result="SUCCEEDED",
            native_transaction_after_success=False,
        )
    assert first._closed and second._closed
    primary = RuntimeError("memory-own-body")
    denied = []
    with JobStore(Path(":memory:")) as third:

        def authorizer(action, arg1, _arg2, _database, _trigger):
            if action == sqlite3.SQLITE_TRANSACTION and arg1 == "ROLLBACK":
                denied.append(arg1)
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        third._connection.set_authorizer(authorizer)
        try:
            with pytest.raises(RuntimeError) as raised, third._transaction():
                raise primary
            assert raised.value is primary
            assert primary.__notes__ == ["secondary SQL cleanup error: DatabaseError"]
            assert denied == ["ROLLBACK"] and third._connection.in_transaction
            observed.update(
                primary_same=True,
                cleanup_notes=list(primary.__notes__),
                actual_native_authorizer_denied=denied[:],
                debt_before_cleanup=True,
            )
        finally:
            third._connection.set_authorizer(None)
            third._connection.rollback()
        assert not third._connection.in_transaction
        assert third.create("STT", "after-real-cleanup").state == JobState.QUEUED
    observed.update(
        third_closed=third._closed, authorizer_restored=True, actual_rollback_completed=True
    )
    (tmp_path / "L21-memory-subtrace.json").write_text(
        json.dumps(observed, indent=2), encoding="utf8"
    )


def _append_index_subtrace(tmp_path, monkeypatch):
    observations = []
    with Library(tmp_path / "append-index") as library:
        library.create_session("s")
        owner = library._sql_owner
        borrow = owner.borrow
        reads = []

        @contextmanager
        def borrowed(lane, *args, **kwargs):
            with borrow(lane, *args, **kwargs) as loan:
                if lane == "R":
                    assert not library._sql_root_owned()
                    reads.append(lane)
                yield loan

        with monkeypatch.context() as patch:
            patch.setattr(owner, "borrow", borrowed)
            assert library._append_check("s") is False and reads == []
            observations.append({"mode": "valid_index", "R": 0, "result": False})
            library._authority.invalidate()
            assert library._append_check("s") is False and reads == ["R"]
            assert not library._authority.valid(), "a fallback read is not an authority renewal"
            observations.append({"mode": "invalid_authority", "R": 1, "result": False})
            with sqlite3.connect(library.db_path) as peer:
                peer.execute(
                    "INSERT INTO deleted_sessions(session_id,generation,status) VALUES('s',1,'DELETE_PENDING')"
                )
            peer.close()
            assert library._append_check("s") is True and reads == ["R", "R"]
            observations.append({"mode": "real_DB_negative", "R": 1, "result": True})
            with sqlite3.connect(library.db_path) as peer:
                peer.execute("PRAGMA user_version=2")
            peer.close()
            with pytest.raises(ValueError, match="Cannot verify writer deletion intent"):
                library._append_check("s")
            observations.append(
                {"mode": "future_version", "result": "Cannot verify writer deletion intent"}
            )
        with sqlite3.connect(library.db_path) as peer:
            peer.execute("PRAGMA user_version=1")
        peer.close()
    (tmp_path / "L21-append-index-subtrace.json").write_text(
        json.dumps(observations, indent=2), encoding="utf8"
    )


def _names_publication_subtrace(tmp_path, monkeypatch):
    """Actual old names read, actual publication, then the old read's refusal."""
    read_done, published = threading.Event(), threading.Event()
    results, errors, waits = [], [], []
    with Library(tmp_path / "names-publication") as library:
        library.create_session("s")
        library.create_session("gone")
        assert library.get_session("s").state is SessionState.CREATED
        original = library._list_journal
        library._intent_settled = False
        library._journal_listing = None

        def names(stamp):
            value = original(stamp)
            if threading.current_thread().name == "names-old-reader":
                assert not library._sql_root_owned()
                read_done.set()
                assert published.wait(5), "diagnostic barrier timeout, not a kill oracle"
                waits.append("REAL_OLD_NAMES_RETURN")
            return value

        def reader():
            try:
                results.append(library.get_session("s"))
            except BaseException as error:
                errors.append(error)

        with monkeypatch.context() as patch:
            patch.setattr(library, "_list_journal", names)
            thread = threading.Thread(target=reader, name="names-old-reader")
            thread.start()
            try:
                assert read_done.wait(5), "reader did not reach the actual names read"
                library._stage_intent("gone", 1)
                library._project_intent_retry("gone", 1)
                receipt = library._authority.receipt
                epoch = library._authority.epoch
                stamp = library._authority_stamp
                version = library._history_version
                assert receipt is not None and library._authority.valid()
            finally:
                published.set()
                thread.join(5)
            assert not thread.is_alive(), "finite join timeout, not a target failure"
        assert waits == ["REAL_OLD_NAMES_RETURN"]
        assert results == [] and len(errors) == 1
        assert isinstance(errors[0], library_module.ValidationError)
        assert errors[0].args == ("DELETION_HISTORY_UNAVAILABLE",)
        observation = {
            "hand": "old read refused; new receipt and epoch preserved",
            "reader_error": [type(errors[0]).__name__, list(errors[0].args)],
            "published_epoch": epoch,
            "epoch_after_old_read": library._authority.epoch,
            "same_receipt": library._authority.receipt is receipt,
            "same_stamp": library._authority_stamp == stamp,
            "published_version": version,
            "version_after_old_read": library._history_version,
            "root_free_barrier": True,
        }
        path = tmp_path / "L21-names-publication-subtrace.json"
        path.write_text(json.dumps(observation, indent=2), encoding="utf8")
        assert library._authority.receipt is receipt, "old names failure cancelled new receipt"
        assert library._authority.epoch == epoch
        assert library._authority_stamp == stamp and library._authority.valid()
        assert library.get_session("s").state is SessionState.CREATED
        assert library.recover_session("gone")["state"] == "DELETE_PENDING"
        assert library._sql_owner.coordinator.snapshot() == ()


def _loose_capture_index_subtrace(tmp_path, monkeypatch):
    with Library(tmp_path / "loose-capture-index") as library:
        library.create_session("s")
        library.create_session("t")
        receipt, epoch = library._authority.receipt, library._authority.epoch
        assert not library._capture_index_stale and library._authority.valid()
        library._db.execute("INSERT INTO deleted_sessions VALUES('s',1,'DELETE_PENDING')")
        library._db.commit()
        assert library._capture_index_stale
        assert library._authority.receipt is receipt and library._authority.epoch == epoch
        assert library._authority.valid()
        owner = library._sql_owner
        borrow = owner.borrow
        reads = []

        @contextmanager
        def observed(lane, *args, **kwargs):
            with borrow(lane, *args, **kwargs) as loan:
                if lane == "R":
                    assert not library._sql_root_owned()
                    reads.append(lane)
                yield loan

        with monkeypatch.context() as patch:
            patch.setattr(owner, "borrow", observed)
            assert library._append_check("s") is True and reads == ["R"]
        assert library.recover_session("s")["state"] == "DELETE_PENDING"
        with sqlite3.connect(library.db_path) as peer:
            health_rows = [
                peer.execute(f"SELECT * FROM {table}").fetchall()
                for table in (
                    "capture_health_runs",
                    "capture_health_tracks",
                    "capture_health_events",
                )
            ]
        peer.close()
        assert health_rows == [[], [], []]
        library._stage_intent("s", 1)
        library._project_intent_retry("s", 1)
        assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
        assert not library._capture_index_stale
        reads.clear()
        with monkeypatch.context() as patch:
            patch.setattr(owner, "borrow", observed)
            assert library._append_check("t") is False and reads == []
        (tmp_path / "L21-loose-capture-index-subtrace.json").write_text(
            json.dumps(
                {
                    "raw_write_preserved_receipt_and_epoch": True,
                    "stale_capture_R_reads": 1,
                    "negative_result": "DELETE_PENDING",
                    "health_rows": health_rows,
                    "stable_real_audit_restored_index": True,
                    "normal_t_R_reads": len(reads),
                },
                indent=2,
            ),
            encoding="utf8",
        )


def _capture_index_generation_subtrace(tmp_path, monkeypatch):
    read_done, resume = threading.Event(), threading.Event()
    values, errors = [], []
    with Library(tmp_path / "capture-index-generation") as library:
        library.create_session("s")
        original = library._read_journal

        def journal():
            value = original()
            if threading.current_thread().name == "capture-cache-audit":
                assert not library._sql_root_owned()
                read_done.set()
                assert resume.wait(5), "audit barrier timeout is not the oracle"
            return value

        def audit():
            try:
                values.append(library.verify_deletion_history(fresh=True))
            except BaseException as error:
                errors.append(error)

        with monkeypatch.context() as patch:
            patch.setattr(library, "_read_journal", journal)
            thread = threading.Thread(target=audit, name="capture-cache-audit")
            thread.start()
            try:
                assert read_done.wait(5)
                library._db.execute(
                    "UPDATE sessions SET manifest_sync_pending=0 WHERE session_id='s'"
                )
                library._db.commit()
            finally:
                resume.set()
                thread.join(5)
        assert not thread.is_alive() and not errors
        assert values == [{"status": "READY", "code": ""}]
        assert library._authority.valid() and library._capture_index_stale
        assert library._append_check("s") is False
        assert library._capture_index_stale, "one R read cannot certify the full index"
        assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
        assert not library._capture_index_stale
        (tmp_path / "L21-capture-generation-subtrace.json").write_text(
            json.dumps(
                {
                    "management_audit_during_raw_write": values,
                    "capture_generation_changed": library._capture_index_version,
                    "stale_until_stable_audit": True,
                    "no_authority_forgery": True,
                },
                indent=2,
            ),
            encoding="utf8",
        )


def _cursor_compat_subtrace(tmp_path, owner):
    sql = "SELECT 7 UNION ALL SELECT 8 UNION ALL SELECT 9"
    access = db._SQLAccess(owner, lambda operation: operation())
    rows = access.execute(sql)
    assert owner._active == 0
    assert rows.fetchmany() == [(7,)]
    assert rows.fetchmany(5) == [(8,), (9,)]
    assert rows.fetchmany() == [] and rows.fetchone() is None
    rows = access.execute(sql)
    assert rows.fetchmany(2) == [(7,), (8,)]
    rows.close()
    assert rows.fetchall() == []
    with owner.borrow("R") as loan:
        cursor = loan.execute(sql)
        assert cursor.rowcount == -1
        assert cursor.fetchmany(2) == [(7,), (8,)]
        assert next(iter(cursor)) == (9,)
        with pytest.raises(StopIteration):
            next(cursor)
        cursor.close()
        cursor.close()
        with pytest.raises(db._LaneError, match="^CURSOR_CLOSED$"):
            cursor.fetchone()
    with pytest.raises(db._LaneError, match="^SQL_LOAN_OWNER_INVALID$"):
        cursor.fetchall()
    (tmp_path / "L01-cursor-subtrace.json").write_text(
        json.dumps({"hand_rows": [7, 8, 9], "actual_materialized_and_native_cursor": True}),
        encoding="utf8",
    )


def _constructor_configuration_subtraces(tmp_path, monkeypatch):
    observations = []
    for kind, mode in (
        ("library", "wal"),
        ("library", "version"),
        ("job", "wal"),
        ("job", "version"),
        ("content", "version"),
    ):
        root = tmp_path / f"constructor-{kind}-{mode}"
        root.mkdir()
        library = Library(root) if kind == "content" else None
        path = (
            library.db_path
            if library is not None
            else root / ("library.sqlite" if kind == "library" else "jobs.sqlite")
        )
        armed, changes, writable_configuration = [True], [], [False]
        original = db._DatabaseOwner._scalar
        original_configure = db._DatabaseOwner._configure

        def configure(
            self, connection, *, readonly, _original=original_configure, _w=writable_configuration
        ):
            _w[0] = not readonly
            try:
                return _original(self, connection, readonly=readonly)
            finally:
                _w[0] = False

        def scalar(
            connection,
            sql,
            _mode=mode,
            _armed=armed,
            _changes=changes,
            _original=original,
            _w=writable_configuration,
        ):
            target = "PRAGMA journal_mode" if _mode == "wal" else "PRAGMA user_version"
            if _armed[0] and _w[0] and sql == target:
                _armed[0] = False
                command = (
                    "PRAGMA journal_mode=DELETE" if _mode == "wal" else "PRAGMA user_version=2"
                )
                connection.execute(command).close()
                _changes.append(command)
            return _original(connection, sql)

        expected_type, expected_args = {
            ("library", "wal"): (library_module.ValidationError, "DELETION_HISTORY_UNAVAILABLE"),
            ("library", "version"): (library_module.ValidationError, "Unsupported library schema"),
            ("job", "wal"): (library_module.StateConflict, "DELETION_HISTORY_UNAVAILABLE"),
            ("job", "version"): (
                library_module.ValidationError,
                "unsupported library schema version",
            ),
            ("content", "version"): (
                library_module.ValidationError,
                "UNSUPPORTED_CONTENT_LIBRARY_SCHEMA",
            ),
        }[kind, mode]
        try:
            with monkeypatch.context() as patch:
                patch.setattr(db._DatabaseOwner, "_scalar", staticmethod(scalar))
                patch.setattr(db._DatabaseOwner, "_configure", configure)
                with pytest.raises(expected_type) as raised:
                    if kind == "library":
                        Library(root)
                    elif kind == "job":
                        JobStore(path)
                    else:
                        ContentStore(library)
            assert raised.value.args == (expected_args,)
            actual = raised.value.__cause__
            assert type(actual) is db._LaneError
            assert actual.args == (
                "DATABASE_NOT_WAL" if mode == "wal" else "DATABASE_VERSION_INVALID",
            )
            assert len(changes) == 1
            with sqlite3.connect(path) as preparation:
                preparation.execute("PRAGMA user_version=1")
            preparation.close()
            if kind == "library":
                with Library(root) as reopened:
                    assert reopened.create_session("after").state is SessionState.CREATED
            elif kind == "job":
                with JobStore(path) as reopened:
                    assert reopened.create("STT", "after").state is JobState.QUEUED
            else:
                with ContentStore(library):
                    assert library.create_session("after").state is SessionState.CREATED
            observations.append(
                {
                    "kind": kind,
                    "native_change": changes,
                    "actual_guard_args": actual.args,
                    "public_args": raised.value.args,
                    "reopened_control": True,
                }
            )
        finally:
            if library is not None:
                library.close()
    (tmp_path / "L09-constructor-subtraces.json").write_text(
        json.dumps(observations, indent=2), encoding="utf8"
    )


def _reader_cleanup_subtraces(tmp_path, monkeypatch):
    records = []
    original_connect = sqlite3.connect
    for body in (False, True):
        root = tmp_path / f"reader-cleanup-{body}"
        root.mkdir()
        path = root / "db.sqlite"
        with original_connect(path) as prepare:
            prepare.execute("PRAGMA journal_mode=WAL")
            prepare.execute("PRAGMA user_version=1")
            prepare.execute("CREATE TABLE counter(n INTEGER)")
            prepare.execute("INSERT INTO counter VALUES(7)")
        prepare.close()
        owner = db._DatabaseOwner(db._coordinator_for(path))
        state = {"armed": False, "cursor_closes": 0, "connection_closes": 0}
        faults = [OSError("cursor-one"), OSError("cursor-two"), OSError("reader-close")]
        primary = RuntimeError("R7 explicit own body")

        class Cursor(sqlite3.Cursor):
            def close(self, _state=state, _faults=faults):
                super().close()
                if _state["armed"]:
                    _state["cursor_closes"] += 1
                    raise _faults[_state["cursor_closes"] - 1]

        class Connection(sqlite3.Connection):
            def execute(self, sql, parameters=(), _cursor=Cursor):
                return self.cursor(factory=_cursor).execute(sql, parameters)

            def close(self, _state=state, _faults=faults):
                super().close()
                if _state["armed"]:
                    _state["connection_closes"] += 1
                    if _state["connection_closes"] <= 2:
                        raise _faults[2]

        def connect(*args, _connection=Connection, **kwargs):
            if kwargs.get("uri"):
                kwargs["factory"] = _connection
            return original_connect(*args, **kwargs)

        try:
            with monkeypatch.context() as patch:
                patch.setattr(db.sqlite3, "connect", connect)
                with pytest.raises(RuntimeError if body else OSError) as raised:
                    with owner.borrow("R") as loan:
                        control = loan.execute("SELECT n FROM counter")
                        assert control.fetchone() == (7,)
                        control.close()
                        loan.execute("SELECT n FROM counter")
                        loan.execute("SELECT n FROM counter")
                        state["armed"] = True
                        if body:
                            raise primary
                assert raised.value is (primary if body else faults[0])
                assert raised.value.__notes__ == ["secondary SQL cleanup error: OSError"] * (
                    3 if body else 2
                )
                assert state["cursor_closes"] == 2 and state["connection_closes"] == 1
                assert owner._active == 0 and len(owner.failed_readers) == 1
                with pytest.raises(OSError) as closed:
                    owner.close()
                assert closed.value is faults[2] and owner.state == "CLOSING"
                assert len(owner.failed_readers) == 1
                owner.close()
                assert owner.state == "CLOSED" and not owner.failed_readers
                assert state["connection_closes"] == 3
                records.append(
                    {
                        "body_primary": body,
                        "same_object": True,
                        "notes": raised.value.__notes__,
                        "actual_native_then_explicit_close_fault": state,
                        "final_state": owner.state,
                    }
                )
        finally:
            state["armed"] = False
            owner.close()
    (tmp_path / "L14-reader-cleanup-subtraces.json").write_text(
        json.dumps(records, indent=2), encoding="utf8"
    )


def _store_error_subtraces(tmp_path, monkeypatch):
    records = []
    with ExitStack() as stack:
        library = stack.enter_context(Library(tmp_path / "store-errors"))
        library.create_session("s")
        jobs = stack.enter_context(JobStore(library.db_path))
        content = stack.enter_context(ContentStore(library))
        job = jobs.create("STT", "row-factory")
        revision = content.create_transcript("s", [Segment("seg", 0, 1, "hand-text")])
        for kind, store, get in (
            ("job", jobs, lambda: jobs.get(job.job_id)),
            ("content", content, lambda: content.transcript(revision)),
        ):
            original = store._connection.row_factory
            primary = db._LaneError("R7 caller row-factory unknown")
            calls = []

            def row_factory(_cursor, _row, _primary=primary, _calls=calls):
                _calls.append("ACTUAL_NATIVE_FETCH_CALLBACK")
                raise _primary

            store._connection.row_factory = row_factory
            try:
                with pytest.raises(db._LaneError) as raised:
                    get()
                assert raised.value is primary and calls
            finally:
                store._connection.row_factory = original
            assert store._sql_owner._active == 0
            assert getattr(store._sql_local, "connection", None) is None
            assert get() is not None
            records.append({"mode": kind + "-row-factory", "same_unknown_caller_object": True})

        for kind, store, get, literal in (
            ("job", jobs, lambda: jobs.get(job.job_id), "JobStore is closed"),
            ("content", content, lambda: content.transcript(revision), "CONTENT_STORE_CLOSED"),
        ):
            entered, release = threading.Event(), threading.Event()
            borrow = store._sql_owner.borrow
            errors, values = [], []

            @contextmanager
            def pending(lane, *args, _borrow=borrow, _enter=entered, _release=release, **kwargs):
                _enter.set()
                assert _release.wait(5), "read/close barrier timeout is not the oracle"
                with _borrow(lane, *args, **kwargs) as loan:
                    yield loan

            def read(_get=get, _errors=errors, _values=values):
                try:
                    _values.append(_get())
                except BaseException as error:
                    _errors.append(error)

            with monkeypatch.context() as patch:
                patch.setattr(store._sql_owner, "borrow", pending)
                thread = threading.Thread(target=read)
                thread.start()
                try:
                    assert entered.wait(5)
                    store.close()
                finally:
                    release.set()
                    thread.join(5)
            assert not thread.is_alive() and values == [] and len(errors) == 1
            assert type(errors[0]) is library_module.StateConflict
            assert errors[0].args == (literal,) and store._sql_owner.state == "CLOSED"
            assert library.get_session("s").state is SessionState.CREATED
            records.append(
                {"mode": kind + "-real-close-before-read", "public_args": errors[0].args}
            )

    for memory in (False, True):
        path = Path(":memory:") if memory else tmp_path / "publisher-errors.sqlite"
        with JobStore(path) as jobs:
            jobs._connection.execute("CREATE TABLE r7_callback_values(n INTEGER)").close()
            job = jobs.create("STT", "publisher-unknown")
            attempt = jobs.claim(job.job_id, "worker")
            primary = db._LaneError("R7 caller publisher unknown")

            def publish(connection, _primary=primary):
                connection.execute("INSERT INTO r7_callback_values VALUES(7)").close()
                raise _primary

            with pytest.raises(db._LaneError) as raised:
                jobs.complete_with(job.job_id, attempt.attempt_id, attempt.fence, publish)
            assert raised.value is primary
            assert jobs.get(job.job_id).state is JobState.RUNNING
            assert (
                jobs._connection.execute("SELECT count(*) FROM r7_callback_values").fetchone()[0]
                == 0
            )
            assert not jobs._connection.in_transaction
            records.append(
                {
                    "mode": "memory-publisher" if memory else "file-publisher",
                    "same_unknown_caller_object": True,
                }
            )
            if not memory:
                actual = []

                def nested(connection, _jobs=jobs, _actual=actual):
                    connection.execute("INSERT INTO r7_callback_values VALUES(7)").close()
                    try:
                        with _jobs._sql_owner.borrow("M"):
                            pytest.fail("an L loan permitted a different nested M loan")
                    except db._LaneError as error:
                        _actual.append(error)
                        raise

                with pytest.raises(library_module.StateConflict) as refused:
                    jobs.complete_with(job.job_id, attempt.attempt_id, attempt.fence, nested)
                assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
                assert actual[0].args == ("NESTED_LOAN_MISMATCH",)
                assert refused.value.__cause__ is actual[0]
                assert jobs.get(job.job_id).state is JobState.RUNNING
                assert (
                    jobs._connection.execute("SELECT count(*) FROM r7_callback_values").fetchone()[
                        0
                    ]
                    == 0
                )
                assert jobs._sql_owner._active == 0
                assert jobs._sql_owner.coordinator.snapshot() == ()
                records.append({"mode": "file-native-nested-loan", "actual_args": actual[0].args})
    (tmp_path / "L22-store-error-subtraces.json").write_text(
        json.dumps(records, indent=2), encoding="utf8"
    )


def _request_input_subtrace(tmp_path, owner, queue, binding):
    with pytest.raises(db._LaneError, match="^REQUEST_CLASS_INVALID$"):
        queue.request("unsupported")
    proof = queue.capture_proof(*binding)
    with pytest.raises(db._LaneError, match="^CAPTURE_CLASS_MISMATCH$"):
        queue.request("management", proof=proof)
    first = queue.request("capture", proof=proof)
    with pytest.raises(db._LaneError, match="^LOWER_LEASE_STILL_HELD$"):
        queue.return_capture_proof(proof)
    extra = queue.capture_proof(*binding)
    with pytest.raises(db._LaneError, match="^CAPTURE_ALREADY_PENDING$"):
        queue.request("capture", proof=extra)
    queue.return_capture_proof(extra)
    with pytest.raises(db._LaneError, match="^CAPTURE_BINDING_INVALID$"):
        queue.return_capture_proof(extra)
    queue.cancel(first)
    assert queue.snapshot() == () and not queue._proofs
    queue.begin_close()
    with pytest.raises(db._LaneError, match="^COORDINATOR_CLOSED$"):
        owner.try_borrow("R")
    assert owner._active == 0
    with pytest.raises(db._LaneError, match="^COORDINATOR_CLOSED$"):
        db._DatabaseOwner(queue)
    with pytest.raises(db._LaneError, match="^COORDINATOR_CLOSED$"):
        queue.capture_proof(*binding)
    with pytest.raises(db._LaneError, match="^COORDINATOR_CLOSED$"):
        queue.request("management")
    owner.close()
    assert owner.state == "CLOSED" and queue._retired
    (tmp_path / "A12-input-guards-subtrace.json").write_text(
        json.dumps({"actual_issuer_proof": True, "pending": [], "proofs": 0, "owner": "CLOSED"}),
        encoding="utf8",
    )


def _loan_boundary_subtraces(tmp_path, owner, queue, binding):
    with pytest.raises(db._LaneError, match="^LANE_INVALID$"):
        owner.try_borrow("unknown")
    for lane in ("L", "M", "W"):
        with pytest.raises(db._LaneError, match="^WRITE_LANE_REQUIRES_PERMIT$"):
            owner.try_borrow(lane)
    readonly = db._SQLAccess(owner, lambda operation: operation())
    assert not readonly.in_transaction
    readonly.commit()
    readonly.rollback()
    with pytest.raises(db._LaneError, match="^WRITE_LANE_REQUIRES_PERMIT$"):
        readonly.executemany("UPDATE counter SET n=?", [(8,)])
    with grant(queue, binding) as token, owner.borrow("M", token) as loan:
        for lane, supplied in (("L", token), ("R", None), ("M", None)):
            with pytest.raises(db._LaneError, match="^NESTED_LOAN_MISMATCH$"):
                owner.try_borrow(lane, supplied)
        view = db._SQLAccess(owner, lambda operation: operation(), loan=loan)
        assert not view.in_transaction
        view.execute("BEGIN IMMEDIATE")
        assert view.in_transaction
        view.executemany("UPDATE counter SET n=?", [(8,), (9,)])
        assert view.execute("SELECT n FROM counter").fetchone() == (9,)
        view.rollback()
        assert not view.in_transaction
    assert scalar(owner) == 7 and owner._active == 0 and not queue.snapshot()
    (tmp_path / "L01-loan-guards-subtrace.json").write_text(
        json.dumps(
            {
                "committed_counter": 7,
                "actual_native_transaction": True,
                "active": owner._active,
                "pending": [],
            }
        ),
        encoding="utf8",
    )


def _durable_reader_cleanup_subtraces(tmp_path, monkeypatch):
    path = tmp_path / "durable-reader.sqlite"
    original = sqlite3.connect
    with original(path) as preparation:
        preparation.execute("CREATE TABLE hand(n INTEGER)")
        preparation.execute("INSERT INTO hand VALUES(7)")
    preparation.close()
    records = []
    for body in (False, True):
        for rollback_failure, close_failure in ((True, False), (False, True), (True, True)):
            rollback_error, close_error = (
                OSError("explicit rollback fault"),
                OSError("explicit close fault"),
            )
            primary, outer = RuntimeError("hand body"), ValueError("outer handled")
            events = []

            class Connection(sqlite3.Connection):
                def rollback(self, _fail=rollback_failure, _error=rollback_error, _events=events):
                    super().rollback()
                    _events.append("native-rollback-return")
                    if _fail:
                        raise _error

                def close(self, _fail=close_failure, _error=close_error, _events=events):
                    super().close()
                    _events.append("native-close-return")
                    if _fail:
                        raise _error

            def connect(*args, _factory=Connection, **kwargs):
                return original(*args, factory=_factory, **kwargs)

            with monkeypatch.context() as patch:
                patch.setattr(_coordination.sqlite3, "connect", connect)
                try:
                    raise outer
                except ValueError:
                    with pytest.raises(RuntimeError if body else OSError) as raised:
                        with _coordination._readonly_connection(path) as connection:
                            connection.execute("BEGIN").close()
                            cursor = connection.execute("SELECT n FROM hand")
                            assert cursor.fetchone() == (7,)
                            cursor.close()
                            if body:
                                raise primary from None
                expected = primary if body else rollback_error if rollback_failure else close_error
                assert raised.value is expected
                assert events == ["native-rollback-return", "native-close-return"]
                expected_notes = int(rollback_failure) + int(close_failure) - int(not body)
                assert len(getattr(raised.value, "__notes__", [])) == expected_notes
                assert not getattr(outer, "__notes__", [])
                records.append(
                    {
                        "body": body,
                        "rollback_fault": rollback_failure,
                        "close_fault": close_failure,
                        "identity": True,
                        "events": events,
                    }
                )
    (tmp_path / "L14-durable-reader-cleanup-subtraces.json").write_text(
        json.dumps(records, indent=2), encoding="utf8"
    )


def _library_boundary_subtraces(tmp_path, monkeypatch):
    with Library(tmp_path / "library-boundaries") as library:
        library.create_session("s")
        with library._sql_bound_scope("read"):
            bound = library._sql_bounds.current
            with library._sql_bound_scope("read"):
                assert library._sql_bounds.current is bound
        with library._mutex:
            with pytest.raises(library_module.StateConflict, match="^ROOT_SQL_REENTRY$"):
                with library._sql_bound_scope("health"):
                    pytest.fail("root-held bound admitted")
        with library._sql_section("s", purpose="r7-hand-read"):
            assert not library._db.in_transaction
            with pytest.raises(
                library_module.StateConflict, match="^SQL_WRITE_INSIDE_READ_CONTEXT$"
            ):
                with library._sql_section("s", write=True):
                    pytest.fail("read upgraded to write")
            with pytest.raises(
                library_module.ValidationError, match="^DELETION_HISTORY_UNAVAILABLE$"
            ) as refused:
                library._db.executemany("UPDATE sessions SET generation=?", [(99,)])
            assert type(refused.value.__cause__) is db._LaneError
            assert refused.value.__cause__.args == ("WRITE_LANE_REQUIRES_PERMIT",)
        actual = db._LaneError("caller-defined-unknown")
        original_open = library._sql_owner._open
        original_reuse = library._sql_owner._reuse_reader

        def row_factory(_cursor, _row):
            raise actual

        def opened(lane):
            connection = original_open(lane)
            if lane == "R":
                connection.row_factory = row_factory
            return connection

        def reused(connection):
            # R17: an idle reader is reconfigured, not reopened; inject at both.
            connection = original_reuse(connection)
            connection.row_factory = row_factory
            return connection

        with monkeypatch.context() as patch:
            patch.setattr(library._sql_owner, "_open", opened)
            patch.setattr(library._sql_owner, "_reuse_reader", reused)
            with pytest.raises(db._LaneError) as raised:
                library.get_session("s")
            assert raised.value is actual
        assert library.get_session("s").state_version == 0
        with sqlite3.connect(library.db_path) as preparation:
            preparation.execute("PRAGMA user_version=2")
        preparation.close()
        try:
            with pytest.raises(
                library_module.ValidationError, match="^Unsupported library schema$"
            ):
                library.check_local_catalog()
        finally:
            with sqlite3.connect(library.db_path) as restore:
                restore.execute("PRAGMA user_version=1")
            restore.close()
        assert library.get_session("s").state is SessionState.CREATED
        with sqlite3.connect(library.db_path) as independent:
            assert independent.execute(
                "SELECT state_version,generation FROM sessions WHERE session_id='s'"
            ).fetchone() == (0, 0)
        independent.close()
    (tmp_path / "L21-library-boundary-subtraces.json").write_text(
        json.dumps(
            {
                "hand_state": ["CREATED", 0, 0],
                "unknown_caller_identity": True,
                "native_future_version_refused": True,
                "read_to_write_refused": True,
            }
        ),
        encoding="utf8",
    )


def _r8_rollback_subtraces(tmp_path):
    records = []
    for mode in ("nested", "native-denied"):
        path = tmp_path / ("r8-rollback-" + mode + ".sqlite")
        with sqlite3.connect(path) as preparation:
            preparation.execute("PRAGMA journal_mode=WAL")
            preparation.execute("PRAGMA user_version=1")
            preparation.execute("CREATE TABLE counter(n INTEGER NOT NULL)")
            preparation.execute("INSERT INTO counter VALUES(7)")
        preparation.close()
        queue = db._coordinator_for(path)
        owner = db._DatabaseOwner(queue)
        binding = (object(), object(), object())
        primary = RuntimeError("r8 actual body")
        denied = []

        def authorizer(action, arg1, _arg2, _database, _trigger, _denied=denied):
            if action == sqlite3.SQLITE_TRANSACTION and arg1 == "ROLLBACK":
                _denied.append(arg1)
                return sqlite3.SQLITE_DENY
            return sqlite3.SQLITE_OK

        try:
            with grant(queue, binding) as token:
                if mode == "nested":
                    with pytest.raises(db._LaneError, match="^TRANSACTION_ABORTED$"):
                        with owner.borrow("M", token) as loan, loan.transaction():
                            with pytest.raises(RuntimeError) as nested:
                                with owner.borrow("M", token) as inner, inner.transaction():
                                    inner.execute("UPDATE counter SET n=8")
                                    raise primary
                            assert nested.value is primary and loan.rollback_only
                            assert loan.execute("SELECT n FROM counter").fetchone() == (8,)
                    assert not owner._slots["M"].connection.in_transaction
                else:
                    with pytest.raises(RuntimeError) as raised:
                        with owner.borrow("M", token) as loan, loan.transaction():
                            loan.execute("UPDATE counter SET n=8")
                            loan.set_authorizer(authorizer)
                            raise primary
                    assert raised.value is primary
                    assert denied == ["ROLLBACK", "ROLLBACK"]
                    assert primary.__notes__ == ["secondary SQL cleanup error: DatabaseError"] * 2
                    assert owner._slots["M"].native_debt
                    assert owner._slots["M"].connection.in_transaction
                    owner._slots["M"].connection.set_authorizer(None)
            with grant(queue, binding) as fresh, owner.borrow("M", fresh) as clean:
                assert not clean._check().in_transaction
                assert clean.execute("SELECT n FROM counter").fetchone() == (7,)
                assert not clean.slot.native_debt
            assert scalar(owner) == 7 and owner._active == 0 and queue.snapshot() == ()
            records.append(
                {
                    "mode": mode,
                    "counter_committed": 7,
                    "actual_native_DENY": denied,
                    "primary_identity": True,
                    "notes": getattr(primary, "__notes__", []),
                }
            )
        finally:
            connection = owner._slots.get("M")
            if connection is not None and connection.connection is not None:
                connection.connection.set_authorizer(None)
            owner.close()
    (tmp_path / "L14-R8-rollback-subtraces.json").write_text(json.dumps(records), encoding="utf8")


def _r8_protocol_subtrace(tmp_path, owner, queue, binding):
    errors = []

    def refused(literal, operation):
        with pytest.raises(db._LaneError, match="^" + literal + "$") as result:
            operation()
        assert result.value.args == (literal,)
        errors.append(literal)

    token = request(queue, binding)
    resource = object()
    refused("PERMIT_REQUIRED", lambda: queue.push(token, "H", resource))
    queue.acquire(token)
    refused("PERMIT_ALREADY_GRANTED", lambda: queue.try_acquire(token))
    refused("LOCK_RANK_INVALID", lambda: queue.push(token, "invalid", resource))
    refused("LEASE_RELEASE_ORDER", lambda: queue.pop(token, "H", resource))
    gate = db._RankGate(queue, "H")
    refused("RW_OWNER_INVALID", lambda: gate.release(token))
    assert gate.try_acquire(token)
    refused("RW_UPGRADE_OR_REENTRY", lambda: gate.try_acquire(token))
    assert not gate.try_acquire(token, exclusive=True)
    refused("LOWER_LEASE_STILL_HELD", lambda: queue.finish(token))
    refused("LOWER_LEASE_STILL_HELD", lambda: queue.yield_permit(token))
    gate.release(token)
    queue.finish(token)
    refused("REQUEST_NOT_PENDING", lambda: queue.try_acquire(token))
    with grant(queue, binding) as fresh, owner.borrow("M", fresh) as loan:
        refused("CLOSE_FROM_ACTIVE_OPERATION", owner.close)
        assert owner.state == "OPEN"

        def foreign_release():
            refused("SQL_LOAN_OWNER_INVALID", loan.release)

        joined(actor(foreign_release))
        with loan.transaction():
            cursor = loan.executemany("UPDATE counter SET n=?", [(7,), (7,)])
            assert cursor.rowcount == 2 and cursor.fetchall() == []
            cursor.close()
        assert fresh.committed
    refused("REQUEST_NOT_PENDING", lambda: queue.try_acquire(fresh))
    proof = queue.capture_proof(*binding)
    callback_request = queue.request("capture", proof=proof)
    actual_check = queue._proof_valid
    callback_error = RuntimeError("explicit-after-real-proof-validation")

    def checked(actual_proof):
        assert actual_check(actual_proof)
        raise callback_error

    queue._proof_valid = checked
    try:
        with pytest.raises(RuntimeError) as actual:
            queue.try_acquire(callback_request)
        assert actual.value is callback_error
        assert not queue.snapshot()
    finally:
        queue._proof_valid = actual_check
    with grant(queue, binding) as committed:
        with owner.borrow("M", committed) as loan, loan.transaction():
            assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
        refused("COMMITTED_REQUEST_CANNOT_REQUEUE", lambda: queue.yield_permit(committed))
    assert scalar(owner) == 7 and owner._active == 0 and not queue.snapshot()
    retiring = db._WriteCoordinator(queue.identity)
    held = retiring.request("management")
    retiring.acquire(held)
    retiring.request("management")
    retiring.request("management")
    closed, retired = threading.Event(), threading.Event()
    original_close = retiring.begin_close

    def closing():
        result = original_close()
        closed.set()
        return result

    retiring.begin_close = closing

    def retire():
        retiring.retire()
        retired.set()

    thread = actor(retire)
    try:
        assert closed.wait(5)
        assert not retired.is_set()
        assert len(retiring.snapshot()) == 1
    finally:
        retiring.finish(held)
    joined(thread)
    assert retired.is_set() and retiring._retired and not retiring.snapshot()
    (tmp_path / "A12-R8-protocol-subtrace.json").write_text(
        json.dumps({"errors": errors, "counter": 7, "pending": [], "active": 0}), encoding="utf8"
    )


def _r8_health_detail_inputs(tmp_path):
    from recoryn.domain.capture_health import GapFact

    cases = {
        "run-id": "UPDATE capture_health_runs SET capture_run_id='foreign'",
        "run-session": 'UPDATE capture_health_runs SET payload=replace(payload,\'"session_id":"s"\',\'"session_id":"foreign"\')',
        "track-id": "UPDATE capture_health_tracks SET track_id='foreign'",
        "event-id": "UPDATE capture_health_events SET event_id='foreign'",
        "event-ordinal": "UPDATE capture_health_events SET ordinal=2",
        "event-gap": "UPDATE capture_health_events SET gap_id='foreign'",
        "event-digest": "UPDATE capture_health_events SET digest='invalid'",
        "orphan-event": "DELETE FROM capture_health_tracks",
    }
    records = []
    for mode, sql in cases.items():
        with Library(tmp_path / ("r8-health-detail-" + mode)) as library:
            library.create_session("s")
            event = GapFact(
                session_id="s",
                capture_run_id="run",
                track_id="mic",
                epoch_id="epoch",
                event_id="event",
                gap_id="gap",
                ordinal=1,
                reason="QUEUE_DROP",
                source="APP_QUEUE",
                clock_ref="source",
                start=10,
                end=20,
                range_quality="EXACT_SOURCE",
                lost_frames=10,
                count_quality="EXACT",
                open=False,
            )
            snapshot = {
                "schema_version": 2,
                "session_id": "s",
                "capture_run_id": "run",
                "process_clock_id": "clock",
                "checkpoint_seq": 0,
                "observed_mono_ns": 1,
                "tracks": {
                    "mic": {
                        "epoch_id": "epoch",
                        "state": "OK",
                        "reason": "NONE",
                        "accepted_frames": 0,
                        "dropped_frames": 0,
                        "detail_complete": True,
                    }
                },
                "events": [event.to_dict()],
            }
            library.begin_capture_health("s", snapshot, expected_state_version=0)
            before = library.capture_health_details("s")
            assert [row["kind"] for row in before["rows"]] == ["run", "track", "event"]
            assert before["rows"][2]["value"]["lost_frames"] == 10
            with pytest.raises(library_module.StateConflict, match="^HEALTH_SNAPSHOT_CHANGED$"):
                library.capture_health_details("s", expected_health_version=99)
            for key in ("invalid", []):
                cursor = json.dumps(
                    {
                        "schema_version": 1,
                        "health_version": before["health_version"],
                        "phase": "event",
                        "key": key,
                    }
                )
                with pytest.raises(library_module.ValidationError, match="^HEALTH_UNREADABLE$"):
                    library.capture_health_details("s", cursor=cursor)
            connection = sqlite3.connect(library.db_path)
            try:
                assert connection.execute(sql).rowcount == 1
                connection.commit()
            finally:
                connection.close()
            with pytest.raises(
                library_module.ValidationError, match="^HEALTH_UNREADABLE$"
            ) as actual:
                library.capture_health_details("s")
            assert actual.value.args == ("HEALTH_UNREADABLE",)
            records.append(
                {
                    "mode": mode,
                    "actual_error": actual.value.args,
                    "sql": sql,
                    "connection_closed": True,
                }
            )
    with Library(tmp_path / "r8-health-empty-cursor") as library:
        library.create_session("s")
        cursor = json.dumps(
            {"schema_version": 1, "health_version": 0, "phase": "event", "key": None}
        )
        page = library.capture_health_details("s", cursor=cursor)
        assert page["rows"] == [] and page["next_cursor"] is None
    (tmp_path / "L21-R8-health-detail-inputs.json").write_text(json.dumps(records), encoding="utf8")


def _r8_health_conflicts(tmp_path):
    from recoryn.domain.capture_health import GapFact

    records = []
    for mode in ("epoch", "frame", "same-seq", "same-event", "same-phase", "orphan-close"):
        with Library(tmp_path / ("r8-health-conflict-" + mode)) as library:
            library.create_session("s")
            event = GapFact(
                session_id="s",
                capture_run_id="run",
                track_id="mic",
                epoch_id="epoch",
                event_id="event",
                gap_id="gap",
                ordinal=1,
                reason="QUEUE_DROP",
                source="APP_QUEUE",
                clock_ref="source",
                start=10,
                end=20,
                range_quality="EXACT_SOURCE",
                lost_frames=10,
                count_quality="EXACT",
                open=False,
            ).to_dict()
            original = {
                "schema_version": 2,
                "session_id": "s",
                "capture_run_id": "run",
                "process_clock_id": "clock",
                "checkpoint_seq": 0,
                "observed_mono_ns": 1,
                "tracks": {
                    "mic": {
                        "epoch_id": "epoch",
                        "state": "OK",
                        "reason": "NONE",
                        "accepted_frames": 1,
                        "dropped_frames": 0,
                        "detail_complete": True,
                    }
                },
                "events": [event],
            }
            assert library.begin_capture_health("s", original, expected_state_version=0) == 1
            assert library.checkpoint_capture_health("s", original, expected_health_version=1) == 1
            changed = json.loads(json.dumps(original))
            changed["checkpoint_seq"] = 1
            if mode == "epoch":
                changed["tracks"]["mic"]["epoch_id"] = "foreign"
            elif mode == "frame":
                changed["tracks"]["mic"]["accepted_frames"] = 0
            elif mode == "same-seq":
                changed["checkpoint_seq"] = 0
                changed["observed_mono_ns"] = 2
            elif mode == "same-event":
                changed["events"][0]["end"] = 21
            elif mode == "same-phase":
                changed["events"][0]["event_id"] = "foreign"
            else:
                changed["events"][0].update(kind="CLOSE", gap_id="orphan", event_id="close")
            expected_type = (
                library_module.ValidationError
                if mode in ("epoch", "same-event")
                else library_module.StateConflict
            )
            literal = "HEALTH_UNREADABLE" if mode == "same-event" else "HEALTH_EVENT_CONFLICT"
            with pytest.raises(expected_type, match="^" + literal + "$") as actual:
                library.checkpoint_capture_health("s", changed, expected_health_version=1)
            assert actual.value.args == (literal,)
            page = library.capture_health_details("s")
            assert page["health_version"] == 1
            assert page["rows"][2]["value"] == json.loads(json.dumps(event))
            records.append(
                {"mode": mode, "actual_error": actual.value.args, "preserved_version": 1}
            )
    (tmp_path / "L21-R8-health-conflicts.json").write_text(json.dumps(records), encoding="utf8")


def _r8_write_fence_cleanup(tmp_path, monkeypatch):
    root = tmp_path / "r8-native-write-fence"
    records = []
    with Library(root) as library:
        library.create_session("s")
        with _coordination.write_fence(library.root, "s"):
            with _coordination.write_fence(library.root, "s"):
                _coordination.check_write_allowed(library.root, "s")
            assert library._mutex._is_owned()
        assert not library._mutex._is_owned()
        actual_stamp = _coordination._journal_stamp
        for mode in ("cached", "fresh"):
            primary = OSError("explicit-after-real-journal-stamp-" + mode)
            calls = []

            def stamp(path, _mode=mode, _primary=primary, _calls=calls):
                result = actual_stamp(path)
                _calls.append(result)
                if len(_calls) == (1 if _mode == "cached" else 2):
                    raise _primary
                return result

            generation = _coordination.write_generation(library.root) if mode == "cached" else None
            with monkeypatch.context() as patch:
                patch.setattr(_coordination, "_journal_stamp", stamp)
                with pytest.raises(OSError) as actual:
                    with _coordination.write_fence(library.root, "s", generation=generation):
                        pytest.fail("faulted native stamp allowed write body")
            assert actual.value is primary and not library._mutex._is_owned()
            records.append(
                {
                    "mode": mode,
                    "actual_stamp_calls": len(calls),
                    "same_error": True,
                    "root_released": True,
                }
            )
    (tmp_path / "L21-R8-write-fence-cleanup.json").write_text(json.dumps(records), encoding="utf8")


def _r8_reconciliation_subtraces(tmp_path, monkeypatch):
    records = []
    original_commit = db._SQLAccess.commit
    cases = (
        ("bad-state", "ALIEN", 0, 0, None, 0, ValueError),
        ("bad-version", "CREATED", -1, 0, None, 0, ValueError),
        ("bad-generation", "CREATED", 0, -1, None, 0, ValueError),
        ("bad-json", "FINALIZED", 4, 5, "not-json", 1, library_module.ValidationError),
        ("not-list", "FINALIZED", 4, 5, "{}", 1, library_module.ValidationError),
        ("bad-descriptor", "FINALIZED", 4, 5, '["invalid"]', 1, library_module.ValidationError),
        ("event-absent", "FINALIZED", 4, 5, "[]", 0, library_module.ValidationError),
        ("event-duplicate", "FINALIZED", 4, 5, "[]", 2, library_module.ValidationError),
        ("valid-final", "FINALIZED", 4, 5, "[]", 1, None),
        ("epoch-cut", "CREATED", 0, 0, None, 0, library_module.ValidationError),
        ("future-config", "CREATED", 0, 0, None, 0, library_module.ValidationError),
        ("owner-closed", "CREATED", 0, 0, None, 0, ValueError),
    )
    for name, state, version, generation, chunks, events, error_type in cases:
        with Library(tmp_path / ("r8-reconcile-" + name)) as library:
            primary = OSError("explicit-after-real-create-commit")
            armed = [True]

            def commit(view, _armed=armed, _primary=primary):
                result = original_commit(view)
                if _armed[0]:
                    _armed[0] = False
                    raise _primary
                return result

            with monkeypatch.context() as patch:
                patch.setattr(db._SQLAccess, "commit", commit)
                with pytest.raises(OSError) as first:
                    library.create_session("s")
                assert first.value is primary
            stamp = library._sql_fenced.version("s")
            assert stamp > 0
            with sqlite3.connect(library.db_path) as preparation:
                preparation.execute(
                    "UPDATE sessions SET state=?,state_version=?,generation=?,finalized_chunks=? WHERE session_id='s'",
                    (state, version, generation, chunks),
                )
                for _ in range(events):
                    preparation.execute(
                        "INSERT INTO storage_events(session_id,kind,state_version) VALUES('s','FINALIZED',4)"
                    )
                if name == "future-config":
                    preparation.execute("PRAGMA user_version=2")
            preparation.close()
            if name == "owner-closed":
                library._sql_owner.close()
            if name == "epoch-cut":
                entered, proceed = threading.Event(), threading.Event()

                def opened(connection, _entered=entered, _proceed=proceed):
                    _entered.set()
                    assert _proceed.wait(5)
                    return connection

                def repair(_error_type=error_type):
                    with pytest.raises(_error_type) as denied:
                        library._reconcile_entry_target("s")
                    assert denied.value.args == ("DELETION_HISTORY_UNAVAILABLE",)

                with monkeypatch.context() as patch:
                    _r17_each_reader(patch, library._sql_owner, opened)
                    task = actor(repair)
                    try:
                        assert entered.wait(5)
                        library.invalidate_deletion_history()
                    finally:
                        proceed.set()
                    joined(task)
            elif error_type is None:
                library._reconcile_entry_target("s")
                assert library._sql_fenced.version("s") == 0
                current = library.get_session("s")
                assert current.state is SessionState.FINALIZED and current.state_version == 4
            else:
                with pytest.raises(error_type) as negative:
                    library._reconcile_entry_target("s")
                if name == "future-config":
                    assert negative.value.args == ("Unsupported library schema",)
                if name == "owner-closed":
                    assert negative.value.args == ("Library is closed",)
            after = library._sql_fenced.version("s")
            assert after == (0 if error_type is None else stamp)
            assert library._sql_owner._active == 0
            records.append(
                {
                    "case": name,
                    "stamp_before": stamp,
                    "stamp_after": after,
                    "error_type": None if error_type is None else error_type.__name__,
                    "actual_post_commit_primary": True,
                }
            )
    (tmp_path / "L21-R8-reconciliation-subtraces.json").write_text(
        json.dumps(records, indent=2), encoding="utf8"
    )


def _r9_cleanup_subtraces(tmp_path, monkeypatch):
    records = []
    for mode in ("admission", "body", "cleanup-only"):
        with Library(tmp_path / ("r9-cleanup-" + mode)) as library:
            library.create_session("s")
            primary = RuntimeError("explicit-body-" + mode)
            secondary = OSError("explicit-after-real-cleanup-" + mode)
            actual_open = library._sql_owner._open
            actual_release = db._RankGate.release
            actual_loan_release = db._ConnectionLoan.release
            events = []

            def opened(lane, _open=actual_open, _primary=primary):
                connection = _open(lane)
                connection.close()
                raise _primary

            def released(
                gate, token, _release=actual_release, _secondary=secondary, _events=events
            ):
                _release(gate, token)
                _events.append(gate.rank)
                raise _secondary

            def loan_released(
                loan, error=None, _release=actual_loan_release, _secondary=secondary, _events=events
            ):
                _release(loan, error)
                _events.append("C-returned")
                raise _secondary

            with monkeypatch.context() as patch:
                if mode == "admission":
                    assert "W" not in library._sql_owner._slots
                    patch.setattr(library._sql_owner, "_open", opened)
                    patch.setattr(db._RankGate, "release", released)
                else:
                    patch.setattr(db._ConnectionLoan, "release", loan_released)
                expected = secondary if mode == "cleanup-only" else primary
                with pytest.raises(type(expected)) as actual:
                    with library._sql_reservation(
                        "s", connection=True, lane="W" if mode == "admission" else "M"
                    ):
                        if mode == "body":
                            raise primary
                assert actual.value is expected
            if mode != "cleanup-only":
                assert primary.__notes__ == ["secondary SQL cleanup error: OSError"] * (
                    2 if mode == "admission" else 1
                )
            assert events == (["K", "H"] if mode == "admission" else ["C-returned"])
            assert library._sql_owner._active == 0 and not library._sql_owner.coordinator.snapshot()
            assert library.get_session("s").state is SessionState.CREATED
            records.append(
                {
                    "mode": mode,
                    "same_primary": actual.value is expected,
                    "cleanup_events": events,
                    "pending": [],
                }
            )
    for index, error in enumerate((db._LaneError(7), db._LaneError("caller", "second"))):
        with Library(tmp_path / ("r9-caller-lane-" + str(index))) as library:
            library.create_session("s")
            callbacks = []

            def opened(connection, _error=error, _callbacks=callbacks):
                def row_factory(cursor, row):
                    _callbacks.append(tuple(row))
                    raise _error

                connection.row_factory = row_factory
                return connection

            with monkeypatch.context() as patch:
                _r17_each_reader(patch, library._sql_owner, opened)
                with pytest.raises(db._LaneError) as actual:
                    library.get_session("s")
                assert actual.value is error
            assert callbacks and library._sql_owner._active == 0
            records.append(
                {
                    "mode": "malformed-caller-lane",
                    "args": error.args,
                    "same_object": True,
                    "actual_rows": callbacks,
                }
            )
    (tmp_path / "L18-R9-cleanup-subtraces.json").write_text(json.dumps(records), encoding="utf8")


def _r8_registration_inputs(tmp_path):
    from recoryn.storage.chunks import SealedChunk

    class Foreign:
        def __init__(self, state):
            self.state = state

        def capture_control_state(self):
            return self.state

    errors = []
    with Library(tmp_path / "r8-registration-inputs") as library:
        library.create_session("s")
        library.transition("s", SessionState.RECORDING, 0)
        block = PCMBlock("s", "mic", "e1", 0, AudioFormat(48000, 1), 480, b"\0" * 960, 1, 1)
        writer = ChunkWriter(library.root, block, chunk_id="r8-hand-chunk")
        writer.hold()
        try:
            writer.append(block)
            writer.seal()
            capability = writer.capability
            assert isinstance(capability, SealedChunk)
            sql = []
            library._db.set_trace_callback(sql.append)
            try:
                for owner in (
                    object(),
                    Foreign(("foreign", False, False)),
                    Foreign(("foreign", False, False, False)),
                ):
                    sql.clear()
                    previous = getattr(library._sql_capture, "value", None)
                    library._sql_capture.value = (
                        owner,
                        object(),
                        capability,
                        threading.get_ident(),
                    )
                    try:
                        with pytest.raises(library_module.StateConflict) as refused:
                            library.register_chunk(capability)
                        assert refused.value.args == ("SESSION_LIVE",)
                        assert sql == []
                    finally:
                        library._sql_capture.value = previous
                    errors.append(
                        {
                            "owner": type(owner).__name__,
                            "args": refused.value.args,
                            "SQL": sql[:],
                            "pending": library._sql_owner.coordinator.snapshot(),
                        }
                    )
            finally:
                library._db.set_trace_callback(None)
            with sqlite3.connect(library.db_path) as independent:
                assert independent.execute("SELECT COUNT(*) FROM chunks").fetchone() == (0,)
            independent.close()
            library.register_chunk(capability)
            with sqlite3.connect(library.db_path) as independent:
                assert independent.execute("SELECT COUNT(*) FROM chunks").fetchone() == (1,)
            independent.close()
        finally:
            writer.unhold()
            writer.abort()
    (tmp_path / "L21-R8-registration-inputs.json").write_text(
        json.dumps({"negative": errors, "same_capability_control_committed_chunks": 1}),
        encoding="utf8",
    )


def _r9_bound_read_cuts(tmp_path, monkeypatch):
    records = []
    for kind, error_type, literal in (
        ("health", library_module._HealthDeferred, "HEALTH_WRITE_DEFERRED"),
        ("read", library_module.RetryWriteObservation, "WRITE_OBSERVATION_CHANGED"),
        ("register", db._PermitExpired, "PERMIT_EXPIRED"),
    ):
        with Library(tmp_path / ("r9-bound-" + kind)) as library:
            library.create_session("s")
            held, release = threading.Event(), threading.Event()

            def holder(_library=library, _held=held, _release=release):
                with _library._mutex:
                    _held.set()
                    assert _release.wait(5)

            trace, tasks = [], []
            library._db.set_trace_callback(trace.append)
            try:
                with pytest.raises(error_type, match="^" + literal + "$") as actual:
                    with library._sql_bound_scope(kind, 0.0 if kind == "register" else None):
                        tasks.append(actor(holder))
                        assert held.wait(5)
                        try:
                            with pytest.raises(error_type, match="^" + literal + "$"):
                                with library._sql_root():
                                    pytest.fail("peer owns actual root")
                        finally:
                            release.set()
                            joined(tasks[0])
                assert actual.value.args == (literal,)
                assert trace == [] and library._sql_owner._active == 0
            finally:
                release.set()
                library._db.set_trace_callback(None)
            assert library.get_session("s").state is SessionState.CREATED
            records.append({"mode": kind, "actual_error": literal, "SQL": trace[:]})
    with Library(tmp_path / "r9-health-version-cut") as library:
        library.create_session("s")
        snapshot = {
            "schema_version": 2,
            "session_id": "s",
            "capture_run_id": "run",
            "process_clock_id": "clock",
            "checkpoint_seq": 0,
            "observed_mono_ns": 1,
            "tracks": {
                "mic": {
                    "epoch_id": "epoch",
                    "state": "OK",
                    "reason": "NONE",
                    "accepted_frames": 0,
                    "dropped_frames": 0,
                    "detail_complete": True,
                }
            },
            "events": [],
        }
        assert library.begin_capture_health("s", snapshot, expected_state_version=0) == 1
        actual_input = library._health_input
        first = [True]

        def input_cut(*args, **kwargs):
            actual = actual_input(*args, **kwargs)
            if first[0]:
                first[0] = False
                next_snapshot = {**snapshot, "checkpoint_seq": 1, "observed_mono_ns": 2}

                def checkpoint():
                    assert (
                        library.checkpoint_capture_health(
                            "s", next_snapshot, expected_health_version=1
                        )
                        == 2
                    )

                joined(actor(checkpoint))
            return actual

        with monkeypatch.context() as patch:
            patch.setattr(library, "_health_input", input_cut)
            with pytest.raises(library_module.StateConflict, match="^HEALTH_SNAPSHOT_CHANGED$"):
                library.capture_health_details("s")
        assert library.capture_health_details("s")["health_version"] == 2
        records.append(
            {"mode": "real-health-version-cut", "committed": 2, "error": "HEALTH_SNAPSHOT_CHANGED"}
        )
    library = Library(tmp_path / "r9-read-close-cut")
    library.create_session("s")
    actual_materialize = db._SQLAccess.materialize
    actual_closing = library._sql_owner.mark_closing
    marked, closers = threading.Event(), []
    once = [True]

    def closing():
        result = actual_closing()
        marked.set()
        return result

    def materialize(connection, sql, parameters):
        result = actual_materialize(connection, sql, parameters)
        if once[0] and sql == "SELECT state,state_version FROM sessions WHERE session_id=?":
            once[0] = False
            closers.append(actor(library.close))
            assert marked.wait(5)
            assert closers[0][0].is_alive()
        return result

    try:
        with monkeypatch.context() as patch:
            patch.setattr(library._sql_owner, "mark_closing", closing)
            patch.setattr(db._SQLAccess, "materialize", staticmethod(materialize))
            with pytest.raises(ValueError, match="^Library is closed$") as actual:
                library.get_session("s")
            assert actual.value.args == ("Library is closed",)
        joined(closers[0])
        assert library._connection is None and library._sql_owner._active == 0
        records.append(
            {
                "mode": "real-read-close-cut",
                "error": "Library is closed",
                "actual_close_completed": True,
            }
        )
    finally:
        if closers:
            joined(closers[0])
        library.close()
    (tmp_path / "L18-R9-bound-read-cuts.json").write_text(json.dumps(records), encoding="utf8")


def _r9_health_cas_edges(tmp_path):
    from recoryn.domain.capture_health import GapFact

    records = []
    for mode in (
        "epoch-consistent",
        "added-track",
        "event-valid-change",
        "duplicate-id",
        "duplicate-phase",
        "phase-existing",
        "orphan-close",
        "same-seq-new-event",
    ):
        with Library(tmp_path / ("r9-cas-" + mode)) as library:
            library.create_session("s")
            event = GapFact(
                session_id="s",
                capture_run_id="run",
                track_id="mic",
                epoch_id="epoch",
                event_id="event",
                gap_id="gap",
                ordinal=1,
                reason="QUEUE_DROP",
                source="APP_QUEUE",
                clock_ref="source",
                start=10,
                end=20,
                range_quality="EXACT_SOURCE",
                lost_frames=10,
                count_quality="EXACT",
                open=False,
            ).to_dict()
            original = {
                "schema_version": 2,
                "session_id": "s",
                "capture_run_id": "run",
                "process_clock_id": "clock",
                "checkpoint_seq": 0,
                "observed_mono_ns": 1,
                "tracks": {
                    "mic": {
                        "epoch_id": "epoch",
                        "state": "OK",
                        "reason": "NONE",
                        "accepted_frames": 1,
                        "dropped_frames": 0,
                        "detail_complete": True,
                    }
                },
                "events": [event],
            }
            assert library.begin_capture_health("s", original, expected_state_version=0) == 1
            changed = json.loads(json.dumps(original))
            changed["checkpoint_seq"] = 1
            if mode == "epoch-consistent":
                changed["tracks"]["mic"]["epoch_id"] = "foreign"
                changed["events"][0]["epoch_id"] = "foreign"
            elif mode == "added-track":
                changed["tracks"]["system"] = dict(changed["tracks"]["mic"])
            elif mode == "event-valid-change":
                changed["events"][0].update(end=21, lost_frames=11)
            elif mode == "duplicate-id":
                changed["events"].append({**changed["events"][0], "end": 21, "lost_frames": 11})
            elif mode == "duplicate-phase":
                changed["events"].append({**changed["events"][0], "event_id": "foreign"})
            elif mode == "phase-existing":
                changed["events"][0]["event_id"] = "foreign"
            elif mode == "orphan-close":
                changed["events"][0].update(kind="CLOSE", gap_id="orphan", event_id="close")
            else:
                changed["checkpoint_seq"] = 0
                changed["events"][0].update(gap_id="new-gap", event_id="new-event")
            with pytest.raises(
                library_module.StateConflict, match="^HEALTH_EVENT_CONFLICT$"
            ) as actual:
                library.checkpoint_capture_health("s", changed, expected_health_version=1)
            assert actual.value.args == ("HEALTH_EVENT_CONFLICT",)
            page = library.capture_health_details("s")
            assert page["health_version"] == 1
            assert page["rows"][2]["value"] == json.loads(json.dumps(event))
            records.append(
                {
                    "mode": mode,
                    "error_type": type(actual.value).__name__,
                    "actual_error": actual.value.args,
                    "preserved_version": 1,
                    "event_preserved": True,
                }
            )
    (tmp_path / "L18-R9-valid-CAS-subtraces.json").write_text(json.dumps(records), encoding="utf8")


def _r9_registry_identity(tmp_path):
    path = tmp_path / "r9-live-identity.sqlite"
    with sqlite3.connect(path) as preparation:
        preparation.execute("PRAGMA journal_mode=WAL").close()
        preparation.execute("PRAGMA user_version=1").close()
    preparation.close()

    def first_issuer(_owner, _run, _capability):
        return False

    queue = db._coordinator_for(path, capture_check=first_issuer)
    owner = db._DatabaseOwner(queue, authority_owner=True)
    replacement_clock = Clock()
    assert db._coordinator_for(path, capture_check=first_issuer, clock=replacement_clock) is queue
    assert queue._clock is replacement_clock
    try:
        with pytest.raises(db._LaneError, match="^CAPTURE_ISSUER_ALREADY_BOUND$"):
            db._coordinator_for(path, capture_check=lambda _owner, _run, _capability: False)
        saved = path.with_suffix(".saved")
        path.rename(saved)
        try:
            with sqlite3.connect(path) as replacement:
                replacement.execute("PRAGMA journal_mode=WAL").close()
                replacement.execute("PRAGMA user_version=1").close()
            replacement.close()
            with pytest.raises(db._LaneError, match="^DATABASE_REPLACED$"):
                db._coordinator_for(path)
        finally:
            path.unlink()
            saved.rename(path)
        token = queue.request("management")

        def foreign_request():
            with pytest.raises(db._LaneError, match="^REQUEST_OWNER_INVALID$"):
                queue.try_acquire(token)

        joined(actor(foreign_request))
        assert len(queue.snapshot()) == 1
        queue.cancel(token)
        assert db._coordinator_for(path, capture_check=first_issuer) is queue
        assert queue._clock is replacement_clock
        with grant(queue, ()) as permitted, owner.borrow("M", permitted) as loan:

            def foreign_frame():
                with pytest.raises(db._LaneError, match="^SQL_LOAN_OWNER_INVALID$"):
                    with loan.transaction_frame():
                        pytest.fail("foreign thread acquired a genuine frame")

            joined(actor(foreign_frame))
            with loan.transaction_frame() as outer:
                assert outer is True
        with pytest.raises(db._LaneError, match="^LOWER_LEASE_STILL_HELD$"):
            queue.retire()
        assert not queue._retired and owner.state == "OPEN"
    finally:
        owner.close()
    assert queue._retired and owner.state == "CLOSED"
    (tmp_path / "L18-R9-registry-identity.json").write_text(
        json.dumps(
            {
                "issuer_refused": True,
                "actual_file_replacement_refused": True,
                "original_file_restored": True,
                "actual_owner_close": True,
                "retired": True,
            }
        ),
        encoding="utf8",
    )


def _r9_health_rejection_edges(tmp_path):
    records = []
    for mode, literal in (
        ("marker", "HEALTH_VERSION_UNSUPPORTED"),
        ("empty", "HEALTH_UNREADABLE"),
        ("version", "HEALTH_UNREADABLE"),
    ):
        with Library(tmp_path / ("r9-health-guard-" + mode)) as library:
            library.create_session("s")
            if mode == "version":
                snapshot = {
                    "schema_version": 2,
                    "session_id": "s",
                    "capture_run_id": "run",
                    "process_clock_id": "clock",
                    "checkpoint_seq": 0,
                    "observed_mono_ns": 1,
                    "tracks": {
                        "mic": {
                            "epoch_id": "epoch",
                            "state": "OK",
                            "reason": "NONE",
                            "accepted_frames": 0,
                            "dropped_frames": 0,
                            "detail_complete": True,
                        }
                    },
                    "events": [],
                }
                assert library.begin_capture_health("s", snapshot, expected_state_version=0) == 1
            raw = {
                "marker": '{"health_schema_version":3,"health_version":0}',
                "empty": '{"health_schema_version":2,"health_version":0}',
                "version": '{"health_schema_version":2,"health_version":2}',
            }[mode]
            connection = sqlite3.connect(library.db_path)
            try:
                assert (
                    connection.execute(
                        "UPDATE sessions SET capture_health=? WHERE session_id='s'", (raw,)
                    ).rowcount
                    == 1
                )
                connection.commit()
            finally:
                connection.close()
            with pytest.raises(library_module.ValidationError, match="^" + literal + "$") as actual:
                library.capture_health_details("s")
            assert actual.value.args == (literal,)
            records.append({"mode": mode, "hand_raw": raw, "actual_error": literal})
    with Library(tmp_path / "r9-health-commit-negative") as library:
        library.create_session("s")
        library.delete_session("s")
        with pytest.raises(library_module.StateConflict, match="^DELETE_PENDING$"):
            library._health_commit_guard("s", capture=True)
        records.append({"mode": "real-deletion-before-health-commit", "error": "DELETE_PENDING"})
    with Library(tmp_path / "r9-health-authority-negative") as library:
        library.create_session("s")
        trace = []
        library._db.set_trace_callback(trace.append)
        try:
            with pytest.raises(library_module.StateConflict, match="^HEALTH_ACK_PENDING$"):
                library._checkpoint_control_health(
                    "s", {"capture_run_id": "run"}, expected_health_version=0, receipt=object()
                )
            assert trace == []
        finally:
            library._db.set_trace_callback(None)
        library.invalidate_deletion_history()
        with pytest.raises(library_module.StateConflict, match="^DELETION_HISTORY_UNAVAILABLE$"):
            library._health_commit_guard("s", capture=False)
        records.append(
            {
                "mode": "real-negative-authority",
                "error": "DELETION_HISTORY_UNAVAILABLE",
                "invalid_receipt_SQL0": True,
            }
        )
    (tmp_path / "L18-R9-health-rejection-edges.json").write_text(
        json.dumps(records), encoding="utf8"
    )


def _r8_constructor_post_audit_subtraces(tmp_path, monkeypatch):
    original = Library.verify_deletion_history
    records = []
    for index, error in enumerate(
        (RuntimeError("explicit-after-actual-audit"), db._LaneError("caller-unknown-post-audit"))
    ):
        root = tmp_path / f"r8-constructor-post-audit-{index}"
        audits = []

        def audit(library, *args, _error=error, _audits=audits, **kwargs):
            result = original(library, *args, **kwargs)
            _audits.append(result)
            raise _error

        with monkeypatch.context() as patch:
            patch.setattr(Library, "verify_deletion_history", audit)
            with pytest.raises(type(error)) as raised:
                Library(root)
            assert raised.value is error and audits == [{"status": "READY", "code": ""}]
        with Library(root) as control:
            assert control.create_session("s").state is SessionState.CREATED
        records.append(
            {
                "type": type(error).__name__,
                "same_object": True,
                "actual_audit": audits,
                "normal_reopen": True,
            }
        )
    (tmp_path / "L09-R8-post-audit-subtraces.json").write_text(json.dumps(records), encoding="utf8")


def _r8_bootstrap_cleanup(tmp_path):
    path = tmp_path / "r8-bootstrap.sqlite"
    with sqlite3.connect(path) as preparation:
        preparation.execute("PRAGMA journal_mode=WAL")
        preparation.execute("CREATE TABLE counter(n INTEGER)")
        preparation.execute("INSERT INTO counter VALUES(7)")
    preparation.close()
    close_error, primary = OSError("explicit-after-native-close"), RuntimeError("bootstrap-body")
    denied = []

    class Connection(sqlite3.Connection):
        def close(self):
            super().close()
            raise close_error

    connection = sqlite3.connect(path, factory=Connection, isolation_level=None)

    def authorizer(action, arg1, _arg2, _database, _trigger):
        if action == sqlite3.SQLITE_TRANSACTION and arg1 == "ROLLBACK":
            denied.append(arg1)
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    connection.set_authorizer(authorizer)
    with pytest.raises(RuntimeError) as raised:
        with db._bootstrap_write(path, connection):
            connection.execute("BEGIN IMMEDIATE").close()
            connection.execute("UPDATE counter SET n=8").close()
            raise primary
    assert raised.value is primary and denied == ["ROLLBACK"]
    assert primary.__notes__ == [
        "secondary SQL cleanup error: DatabaseError",
        "secondary SQL cleanup error: OSError",
    ]
    queue = db._coordinator_for(path)
    assert not queue.snapshot()
    with sqlite3.connect(path) as independent:
        assert independent.execute("SELECT n FROM counter").fetchone() == (7,)
    independent.close()
    queue.retire()
    (tmp_path / "L14-R8-bootstrap-cleanup.json").write_text(
        json.dumps(
            {"same_primary": True, "native_DENY": denied, "notes": primary.__notes__, "counter": 7}
        ),
        encoding="utf8",
    )


def _r8_append_cuts(tmp_path, monkeypatch):
    records = []
    with Library(tmp_path / "r8-append-inputs") as library:
        library.create_session("s")
        journal = library.root / "deletion-journal"
        moved = library.root / "r8-temporary-journal"
        journal.rename(moved)
        try:
            with library._mutex, pytest.raises(library_module.ValidationError) as refused:
                library._append_check("s")
            assert refused.value.args == ("Cannot verify writer deletion intent",)
        finally:
            moved.rename(journal)
        records.append({"mode": "missing-root-names", "args": refused.value.args})
        library._db.execute("INSERT INTO deleted_sessions VALUES('s',1,'INVALID')")
        with pytest.raises(library_module.ValidationError) as refused:
            library._append_check("s")
        assert refused.value.args == ("Cannot verify writer deletion intent",)
        records.append({"mode": "invalid-status", "args": refused.value.args})
        library._db.execute("DELETE FROM deleted_sessions WHERE session_id='s'")
    for mode in ("version", "closed"):
        library = Library(tmp_path / ("r8-append-cut-" + mode))
        library.create_session("s")
        # Actual loose write makes the R fallback mandatory, without new authority.
        library._db.execute("UPDATE sessions SET manifest_sync_pending=1 WHERE session_id='s'")
        entered, proceed = threading.Event(), threading.Event()
        original = library._sql_owner.borrow

        @contextmanager
        def borrow(lane, request=None, _original=original, _entered=entered, _proceed=proceed):
            with _original(lane, request) as loan:
                yield loan
            if lane == "R":
                _entered.set()
                assert _proceed.wait(5)

        def append(_mode=mode, _library=library):
            if _mode == "version":
                with pytest.raises(_coordination.RetryWriteObservation) as changed:
                    _library._append_check("s")
                assert changed.value.args == ("WRITE_OBSERVATION_CHANGED",)
                return "RETRY"
            assert _library._append_check("s") is None
            return "CLOSED_NONE"

        try:
            with monkeypatch.context() as patch:
                patch.setattr(library._sql_owner, "borrow", borrow)
                task = actor(append)
                try:
                    assert entered.wait(5)
                    if mode == "version":
                        library._db.execute(
                            "INSERT INTO deleted_sessions VALUES('other',1,'DELETE_PENDING')"
                        )
                    else:
                        library.close()
                finally:
                    proceed.set()
                values = joined(task)
            records.append({"mode": mode, "result": values, "actual_R_returned_before_cut": True})
        finally:
            library.close()
    (tmp_path / "L21-R8-append-cuts.json").write_text(json.dumps(records), encoding="utf8")


def _r8_gate_cuts(tmp_path):
    import time

    rows = []
    with Library(tmp_path / "r8-gate-cuts") as library:
        for mode in ("health", "expired", "timeout", "released"):
            entered, release, tried = threading.Event(), threading.Event(), threading.Event()
            original = library._sql_gates_lock

            class ObservedLock:
                def acquire(self, blocking=True, timeout=-1, _original=original, _tried=tried):
                    value = _original.acquire(blocking, timeout)
                    if not blocking and not value:
                        _tried.set()
                    return value

                def release(self, _original=original):
                    _original.release()

            observed = ObservedLock()
            library._sql_gates_lock = observed

            def holder(
                _observed=observed, _entered=entered, _release=release, _mode=mode, _tried=tried
            ):
                _observed.acquire()
                try:
                    _entered.set()
                    assert (_tried if _mode == "released" else _release).wait(5)
                finally:
                    _observed.release()

            task = actor(holder)
            try:
                assert entered.wait(5)
                kind = "health" if mode == "health" else "register"
                deadline = (
                    None
                    if kind == "health"
                    else time.monotonic()
                    + (-1 if mode == "expired" else 0.01 if mode == "timeout" else 2)
                )
                if mode == "released":
                    with library._sql_bound_scope(kind, deadline):
                        gate = library._sql_gate("s")
                    assert gate.rank == "K"
                else:
                    error = (
                        library_module._HealthDeferred if mode == "health" else db._PermitExpired
                    )
                    with pytest.raises(error):
                        with library._sql_bound_scope(kind, deadline):
                            library._sql_gate("s")
                rows.append(
                    {
                        "mode": mode,
                        "real_try_failed": tried.is_set(),
                        "normal_return": mode == "released",
                    }
                )
            finally:
                release.set()
                joined(task)
                library._sql_gates_lock = original
            assert library._sql_owner.coordinator.snapshot() == ()
    (tmp_path / "L21-R8-gate-cuts.json").write_text(json.dumps(rows), encoding="utf8")


def _r8_content_fence_inputs(tmp_path):
    records = []
    with Library(tmp_path / "r8-content-fence") as library:
        library.create_session("s")
        connection = sqlite3.connect(library.db_path, isolation_level=None)
        try:
            library._content_session_fence(connection, "s")
            with pytest.raises(KeyError) as absent:
                library._content_session_fence(connection, "missing")
            assert absent.value.args == ("missing",)
            connection.execute("PRAGMA user_version=2").close()
            with pytest.raises(library_module.ValidationError) as future:
                library._content_session_fence(connection, "s")
            assert future.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
            connection.execute("PRAGMA user_version=1").close()
            connection.execute("INSERT INTO deleted_sessions VALUES('s',1,'INVALID')").close()
            with pytest.raises(library_module.ValidationError) as invalid:
                library._content_session_fence(connection, "s")
            assert invalid.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
            records.extend(["valid", "missing", "future", "invalid-status"])
        finally:
            connection.close()
    (tmp_path / "L21-R8-content-fence.json").write_text(json.dumps(records), encoding="utf8")


def _r8_capture_registration_inputs(tmp_path):
    from recoryn.app.recording import RecordingService

    library = Library(tmp_path / "r8-capture-registration")
    service = RecordingService(library, {"mic": AudioFormat(48000, 1)}, session_id="s")
    try:
        service.start()
        registration = service._control_registration
        library._validate_capture_registration("s", service, registration)
        with pytest.raises(library_module.StateConflict, match="^SESSION_LIVE$"):
            library._validate_capture_registration("s", object(), registration)
        result = service.stop()
        assert result["state"] == "FINALIZED" and not service.worker_alive
        assert service.capture_control_state()[1:] == (True, True, True)
        library.close()
        with pytest.raises(ValueError, match="^Library is closed$"):
            library._validate_capture_registration("s", service, registration)
    finally:
        service.join_writer()
        library.close()
    (tmp_path / "L21-R8-capture-registration.json").write_text(
        json.dumps(
            {
                "real_registration_valid": True,
                "foreign_denied": True,
                "actual_ACK": [True, True, True],
                "closed_denied": True,
            }
        ),
        encoding="utf8",
    )


def _r8_session_fence_entries(tmp_path, monkeypatch):
    from recoryn.app.recording import RecordingService

    original_commit = db._SQLAccess.commit
    records = []

    def ghost(library, purpose, operation):
        primary = OSError("explicit-after-real-commit-" + purpose)
        armed = [True]

        def commit(view):
            result = original_commit(view)
            current = getattr(library._sql_current, "value", None)
            if armed[0] and current is not None and current.purpose == purpose:
                armed[0] = False
                raise primary
            return result

        with monkeypatch.context() as patch:
            patch.setattr(db._SQLAccess, "commit", commit)
            with pytest.raises(OSError) as raised:
                operation()
            assert raised.value is primary and not armed[0]
        stamp = library._sql_fenced.version("s")
        assert stamp > 0
        return stamp

    with Library(tmp_path / "r8-manifest-fence") as library:
        stamp = ghost(library, "create_session", lambda: library.create_session("s"))
        result = library.write_manifest("s")
        assert result["state"] == "CREATED" and result["state_version"] == 0
        assert library._sql_fenced.version("s") == 0
        records.append({"mode": "manifest", "stamp_before": stamp, "stamp_after": 0})
    with Library(tmp_path / "r8-bound-finalize-fence") as library:
        library.create_session("s")
        library.transition("s", SessionState.RECORDING, 0)
        library.transition("s", SessionState.INTERRUPTED, 1)
        stamp = ghost(
            library, "transition", lambda: library.transition("s", SessionState.FINALIZING, 2)
        )
        binding = library._authority.instance, library._authority.epoch
        result = library.finalize_session("s", history_binding=binding)
        assert result["state"] == "FINALIZED" and library.get_session("s").state_version == 4
        with sqlite3.connect(library.db_path) as independent:
            assert independent.execute(
                "SELECT generation FROM sessions WHERE session_id='s'"
            ).fetchone() == (4,)
        independent.close()
        assert library._sql_fenced.version("s") == 0
        records.append(
            {"mode": "binding", "stamp_before": stamp, "stamp_after": 0, "hand_v_g": [4, 4]}
        )
    library = Library(tmp_path / "r8-capture-fence")
    service = RecordingService(library, {"mic": AudioFormat(48000, 1)}, session_id="s")
    try:
        service.start()
        assert service.stop()["state"] == "FINALIZED"
        assert library.get_session("s").state_version == 3
        context = service._capture_control()
        for mode in ("control", "session"):
            stamp = ghost(
                library,
                "_finalize_session",
                lambda _context=context: library.finalize_session("s", capture_control=_context),
            )
            if mode == "control":
                with library._sql_section(None, purpose="r8-read-handoff"):
                    with library._without_root():
                        context = library.capture_control(
                            "s", service, service._control_registration
                        )
            else:
                with (
                    library._capture_scope("s", context),
                    library._session_operation("s", exclusive=False),
                ):
                    pass
            assert library._sql_fenced.version("s") == 0
            assert library.get_session("s").state_version == 3
            assert service.capture_control_state()[1:] == (True, True, True)
            records.append(
                {
                    "mode": mode,
                    "stamp_before": stamp,
                    "stamp_after": 0,
                    "hand_state": ["FINALIZED", 3],
                }
            )
    finally:
        service.join_writer()
        library.close()
    (tmp_path / "L21-R8-session-fence-entries.json").write_text(
        json.dumps(records), encoding="utf8"
    )


def _r10_observation_case(tmp_path, monkeypatch, cut, publication):
    """Real read -> peer publication -> original return; no replacement verdict."""
    import os
    import traceback

    read, resume = threading.Event(), threading.Event()
    events, errors = [], []
    path = tmp_path / ("r10-" + cut + "-" + publication)
    with Library(path) as library:
        library.create_session("s")
        library.create_session("other")
        first = PCMBlock("s", "mic", "e1", 0, AudioFormat(48000, 1), 4, b"12" * 4, 0, 0, 0)
        second = PCMBlock("s", "mic", "e1", 1, AudioFormat(48000, 1), 4, b"34" * 4, 1, 1, 4)
        writer = ChunkWriter(library.root, first)
        writer.append(first)
        library.invalidate_deletion_history()
        # A real directory stamp change makes the names cache stale.
        before_stamp = library._journal_stamp()
        os.utime(
            path / "deletion-journal", ns=(before_stamp[2] + 1000000, before_stamp[2] + 1000000)
        )
        assert library._journal_stamp() != before_stamp
        armed = [True]

        def state(event, error=None):
            events.append(
                {
                    "event": event,
                    "version": library._history_version,
                    "stamp": library._journal_stamp(),
                    "epoch": library._authority.epoch,
                    "receipt": id(library._authority.receipt),
                    "root": library._sql_root_owned(),
                    "error": [type(error).__name__, error.args] if error else None,
                    "cause": repr(error.__cause__) if error else None,
                    "traceback": traceback.format_exc() if error else None,
                }
            )

        def barrier():
            if armed[0] and threading.current_thread().name == "r10-capture":
                armed[0] = False
                assert not library._sql_root_owned()
                state("ACTUAL_READ_RETURN")
                read.set()
                assert resume.wait(5), "R10 diagnostic timeout is INVALID"
                state("PEER_PUBLISHED_RETURN")

        original_names = library._list_journal

        def names(stamp):
            result = original_names(stamp)
            if cut == "names":
                barrier()
            return result

        borrow = library._sql_owner.borrow

        @contextmanager
        def borrowed(lane, *args, **kwargs):
            with borrow(lane, *args, **kwargs) as loan:
                yield loan
            if lane == "R" and cut == "R":
                barrier()

        def append():
            try:
                writer.append(second)
                state("APPEND_OK")
            except BaseException as error:
                state("APPEND_ERROR", error)
                errors.append(error)

        try:
            with monkeypatch.context() as patch:
                patch.setattr(library, "_list_journal", names)
                patch.setattr(library._sql_owner, "borrow", borrowed)
                thread = threading.Thread(target=append, name="r10-capture")
                thread.start()
                try:
                    assert read.wait(5), "R10 read cut not reached: INVALID"
                    target = "s" if publication == "target" else "other"
                    library._stage_intent(target, 1)
                    library._project_intent_retry(target, 1)
                    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
                    state("ACTUAL_READY_PUBLICATION")
                finally:
                    resume.set()
                    thread.join(5)
                assert not thread.is_alive(), "R10 diagnostic join timeout is INVALID"
            if publication == "target":
                assert len(errors) == 1 and isinstance(errors[0], library_module.StateConflict)
                assert errors[0].args == ("Writer session has a deletion intent",)
            else:
                assert not errors, "TRANSIENT_OBSERVATION_MUST_NOT_STOP_CAPTURE"
                sealed = writer.seal_chunk()
                try:
                    assert sealed.descriptor.frame_count == 8
                    assert (
                        path / sealed.descriptor.relative_path / "audio.pcm"
                    ).read_bytes() == b"12" * 4 + b"34" * 4
                finally:
                    sealed.release()
        finally:
            writer.abort()
            (tmp_path / ("R10-" + cut + "-" + publication + ".json")).write_text(
                json.dumps(events, indent=2), encoding="utf8"
            )


def _r10_observation_subtraces(tmp_path, monkeypatch):
    _r10_unverifiable_subtrace(tmp_path)
    for cut in ("names", "R"):
        for publication in ("other", "target"):
            _r10_observation_case(tmp_path, monkeypatch, cut, publication)


def _r10_unverifiable_subtrace(tmp_path):
    import traceback

    rows = []
    with Library(tmp_path / "r10-unverifiable") as library:
        library.create_session("s")
        library.invalidate_deletion_history()
        journal = library.root / "deletion-journal"
        moved = library.root / "owned-journal-preserved"
        journal.rename(moved)
        try:
            with pytest.raises(library_module.ValidationError) as caught:
                library._append_check("s")
            assert caught.value.args == ("Cannot verify writer deletion intent",)
            rows.append(
                {
                    "input": "actual missing journal",
                    "first": repr(caught.value),
                    "context": repr(caught.value.__context__),
                    "trace": traceback.format_exception(caught.value),
                    "SQL_root": False,
                }
            )
        finally:
            moved.rename(journal)
        assert library._append_check("s") is False
        rows.append({"input": "same target after actual path restoration", "result": False})
    (tmp_path / "L21-R10-unverifiable.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


def _r11_register_case(tmp_path, monkeypatch, mode):
    import os
    import time
    import traceback

    observations, statements = [], []
    with Library(tmp_path / ("r11-register-" + mode)) as library:
        library.create_session("s")
        first = PCMBlock("s", "mic", "e1", 0, AudioFormat(48000, 1), 4, b"12" * 4, 0, 0, 0)
        writer = ChunkWriter(library.root, first)
        writer.append(first)
        sealed = writer.seal_chunk()
        clock = [time.monotonic()]
        directory = library.root / "deletion-journal"

        def bump():
            stamp = library._journal_stamp()
            os.utime(directory, ns=(stamp[2] + 1000000, stamp[2] + 1000000))
            assert stamp != library._journal_stamp()

        bump()
        original_names, original_guard = library._list_journal, library._registration_commit_guard
        actual_read = library._read_target_snapshot
        armed = [mode != "final"]
        counts = {"names": 0, "target": 0, "guard": 0}
        cuts = []
        actual_cut = library._writer_target

        def cut(sid):
            before = counts["names"]
            try:
                return actual_cut(sid)
            finally:
                used = counts["names"] - before
                cuts.append(used)
                assert used <= 3

        def names(stamp):
            value = original_names(stamp)
            if armed[0]:
                counts["names"] += 1
                bump()
                if mode == "deadline":
                    clock[0] += 6.0  # hand: original5s deadline has expired, not a native BUSY.
            return value

        def read(owner, sid):
            counts["target"] += 1
            parent = getattr(owner._local, "current", None)
            active = owner._active
            result = actual_read(owner, sid)
            assert owner._local.current is parent and owner._active == active
            if mode == "final":
                assert parent is not None and parent.in_transaction and parent.tx_depth == 1
            observations.append(
                {
                    "actual_target_result": result,
                    "parent_restored": True,
                    "active_after": active,
                    "same_tx": mode == "final",
                }
            )
            return result

        def guard(*args):
            counts["guard"] += 1
            armed[0] = True
            bump()
            return original_guard(*args)

        try:
            library._db.set_trace_callback(statements.append)
            with monkeypatch.context() as patch:
                patch.setattr(library, "_list_journal", names)
                patch.setattr(library, "_read_target_snapshot", read)
                patch.setattr(library, "_writer_target", cut)
                if mode == "deadline":
                    assert library._sql_owner.original_timeout_ms == 5000
                    patch.setattr(library_module, "_registration_clock", lambda: clock[0])
                if mode == "final":
                    patch.setattr(library, "_registration_commit_guard", guard)
                try:
                    library.register_chunk(sealed)
                except BaseException as error:
                    observations.append(
                        {
                            "error": type(error).__name__,
                            "args": error.args,
                            "trace": traceback.format_exception(error),
                            "code": getattr(error, "sqlite_errorcode", None),
                            "notes": getattr(error, "__notes__", []),
                        }
                    )
                    assert mode == "deadline"
                    assert type(error) is sqlite3.OperationalError
                    assert error.args == ("database is locked",) and error.sqlite_errorcode == 5
                    assert any("origin=permit" in note for note in error.__notes__)
                else:
                    assert mode != "deadline"
            library._db.set_trace_callback(None)
            with sqlite3.connect(library.db_path) as peer:
                rows = peer.execute("SELECT COUNT(*) FROM chunks WHERE session_id='s'").fetchone()
            peer.close()
            assert rows == ((0,) if mode == "deadline" else (1,))
            if mode == "final":
                assert counts["guard"] == 1 and counts["target"] >= 1
                assert sum(sql.lstrip().startswith("INSERT INTO chunks") for sql in statements) == 1
            elif mode == "churn":
                # BASE admission + final guard, each writer_intent has two read cuts.
                assert counts["target"] >= 1 and len(cuts) == 2 * 2
                assert counts["names"] <= 3 * (2 * 2)
            assert library._sql_owner.coordinator.snapshot() == ()
        finally:
            library._db.set_trace_callback(None)
            sealed.release()
            writer.abort()
            (tmp_path / ("L21-R11-register-" + mode + ".json")).write_text(
                json.dumps(
                    {
                        "counts": counts,
                        "per_read_cut_names": cuts,
                        "observations": observations,
                        "statements": statements,
                    },
                    indent=2,
                ),
                encoding="utf8",
            )


def _r11_capture_case(tmp_path, monkeypatch, mode):
    import os

    from recoryn.storage import chunks as chunk_module

    with Library(tmp_path / ("r11-capture-" + mode)) as library:
        library.create_session("s")
        first = PCMBlock("s", "mic", "e1", 0, AudioFormat(48000, 1), 4, b"12" * 4, 0, 0, 0)
        second = PCMBlock("s", "mic", "e1", 1, AudioFormat(48000, 1), 4, b"34" * 4, 1, 1, 4)
        writer = ChunkWriter(library.root, first)
        writer.append(first)
        library.invalidate_deletion_history()
        directory = library.root / "deletion-journal"

        def bump():
            stamp = library._journal_stamp()
            os.utime(directory, ns=(stamp[2] + 1000000, stamp[2] + 1000000))
            assert stamp != library._journal_stamp()

        bump()
        original_names, original_read, original_sync = (
            library._list_journal,
            library._read_target_snapshot,
            chunk_module.sync,
        )
        counts = {"names": 0, "target": 0, "sync": 0}

        def names(stamp):
            value = original_names(stamp)
            counts["names"] += 1
            bump()
            return value

        def read(owner, sid):
            counts["target"] += 1
            if mode == "target":
                library._stage_intent("s", 1)
                library._project_intent_retry("s", 1)
            if mode == "unverifiable":
                moved = library.root / "owned-journal-preserved"
                directory.rename(moved)
                try:
                    return original_read(owner, sid)
                finally:
                    moved.rename(directory)
            result = original_read(owner, sid)
            bump()  # The actual target read succeeds despite a new unrelated directory cut.
            return result

        def synced(stream):
            value = original_sync(stream)
            counts["sync"] += 1
            bump()  # Also churn between PCM and journal continuation cuts.
            if mode == "continuation" and counts["sync"] == 1:
                library._stage_intent("s", 1)
                library._project_intent_retry("s", 1)
            return value

        try:
            with monkeypatch.context() as patch:
                patch.setattr(library, "_list_journal", names)
                patch.setattr(library, "_read_target_snapshot", read)
                patch.setattr(chunk_module, "sync", synced)
                if mode in {"target", "continuation"}:
                    with pytest.raises(
                        library_module.StateConflict, match="Writer session has a deletion intent"
                    ):
                        writer.append(second)
                elif mode == "unverifiable":
                    with pytest.raises(
                        library_module.ValidationError, match="Cannot verify writer deletion intent"
                    ):
                        writer.append(second)
                else:
                    writer.append(second)
            assert 1 <= counts["names"] <= 3 and counts["target"] == 1
            if mode == "churn":
                assert counts["sync"] == 2
                sealed = writer.seal_chunk()
                try:
                    assert sealed.descriptor.frame_count == 8
                    assert (
                        library.root / sealed.descriptor.relative_path / "audio.pcm"
                    ).read_bytes() == b"12" * 4 + b"34" * 4
                finally:
                    sealed.release()
            else:
                assert writer._frames == 4
            assert library._sql_owner._active == 0
        finally:
            writer.abort()
            (tmp_path / ("L21-R11-capture-" + mode + ".json")).write_text(
                json.dumps(counts), encoding="utf8"
            )


def _r11_subtraces(tmp_path, monkeypatch):
    _r11_target_lifecycle_inputs(tmp_path, monkeypatch)
    _r11_target_negative_inputs(tmp_path, monkeypatch)
    _r11_readonly_parent_inputs(tmp_path)
    _r11_service_churn(tmp_path, monkeypatch)
    for mode in ("churn", "deadline", "final"):
        _r11_register_case(tmp_path, monkeypatch, mode)
    for mode in ("churn", "target", "continuation", "unverifiable"):
        _r11_capture_case(tmp_path, monkeypatch, mode)
    _r11_closed_library_churn(tmp_path, monkeypatch)


def _r11_service_churn(tmp_path, monkeypatch):
    import os

    from recoryn.app.recording import RecordingService

    done = threading.Event()
    counters = {"names": 0, "target": 0, "appended": 0}
    with Library(tmp_path / "r11-actual-service") as library:
        service = RecordingService(library, {"mic": AudioFormat(48000, 1)}, session_id="s")
        names, read, append = (
            library._list_journal,
            library._read_target_snapshot,
            ChunkWriter.append_batch,
        )

        def bump():
            stamp = library._journal_stamp()
            os.utime(library.root / "deletion-journal", ns=(stamp[2] + 1000000, stamp[2] + 1000000))
            assert library._journal_stamp() != stamp

        def listed(stamp):
            result = names(stamp)
            counters["names"] += 1
            bump()
            return result

        def observed(owner, sid):
            result = read(owner, sid)
            counters["target"] += 1
            bump()
            return result

        def appended(writer, blocks):
            for block in blocks:  # DEF-WRITER-THROUGHPUT: the consumer appends batches
                append(writer, (block,))
                if writer.session_id == "s":
                    counters["appended"] += 1
                    if block.sequence == 7:
                        done.set()

        try:
            service.start()
            library.invalidate_deletion_history()
            bump()
            with monkeypatch.context() as patch:
                patch.setattr(library, "_list_journal", listed)
                patch.setattr(library, "_read_target_snapshot", observed)
                patch.setattr(ChunkWriter, "append_batch", appended)
                for i in range(8):
                    block = PCMBlock(
                        "s",
                        "mic",
                        service.epochs["mic"],
                        i,
                        AudioFormat(48000, 1),
                        480,
                        b"12" * 480,
                        i * 10000000,
                        i * 10000000,
                        i * 480,
                    )
                    assert service.submit(block)
                assert done.wait(10), "R11 diagnostic consume timeout is INVALID"
                assert service._writer_error is None and counters["target"] >= 1
            assert library.verify_deletion_history(fresh=True)["status"] == "READY"
            response = service.stop(timeout=30)
            assert response["state"] == "FINALIZED"
            ack = service.capture_control_state()
            assert ack[1:] == (True, True, True) and service._writer_error is None
            stored = b"".join(
                (library.root / c.relative_path / "audio.pcm").read_bytes()
                for c in library.chunks("s")
            )
            assert stored == b"12" * (480 * 8)
            (tmp_path / "L21-R11-service-churn.json").write_text(
                json.dumps(
                    {
                        "counters": counters,
                        "actual_response": response,
                        "actual_ACK": ack,
                        "accepted_blocks": 8,
                        "stored_bytes": len(stored),
                        "hand_bytes": 7680,
                        "writer_error": None,
                        "source_stubs": 0,
                    },
                    indent=2,
                ),
                encoding="utf8",
            )
        finally:
            service.join_writer()


def _r11_target_negative_inputs(tmp_path, monkeypatch):
    cases = ("future", "generation", "status", "target", "other", "tmp", "read_error")
    rows = []
    for mode in cases:
        with Library(tmp_path / ("r11-target-input-" + mode)) as library:
            library.create_session("s")
            if mode in {"future", "generation", "status"}:
                with sqlite3.connect(library.db_path) as peer:
                    if mode == "future":
                        peer.execute("PRAGMA user_version=2")
                    else:
                        peer.execute("PRAGMA ignore_check_constraints=ON")
                        peer.execute(
                            "INSERT INTO deleted_sessions VALUES(?,?,?)",
                            (
                                "s",
                                0 if mode == "generation" else 1,
                                "BROKEN" if mode == "status" else "DELETE_PENDING",
                            ),
                        )
                peer.close()
            if mode in {"target", "other", "tmp"}:
                name = {"target": "s.json", "other": "other.json", "tmp": ".tmp-pending"}[mode]
                (library.root / "deletion-journal" / name).write_bytes(b"broken body")
            denied = []

            def opened(connection, mode=mode, denied=denied):
                if mode == "read_error":

                    def auth(action, first, *_):
                        if action == sqlite3.SQLITE_READ and first == "deleted_sessions":
                            denied.append(action)
                            return sqlite3.SQLITE_DENY
                        return sqlite3.SQLITE_OK

                    connection.set_authorizer(auth)
                return connection

            with monkeypatch.context() as patch:
                _r17_each_reader(patch, library._sql_owner, opened)
                if mode in {"future", "generation", "status", "read_error", "tmp"}:
                    with pytest.raises(library_module.ValidationError) as caught:
                        library._append_target_check("s")
                    expected = (
                        "Incomplete deletion intent"
                        if mode == "tmp"
                        else "Cannot verify writer deletion intent"
                    )
                    assert caught.value.args == (expected,)
                    if mode == "read_error":
                        assert denied and isinstance(caught.value.__cause__, sqlite3.DatabaseError)
                    rows.append(
                        {
                            "mode": mode,
                            "first": caught.value.args,
                            "cause": repr(caught.value.__cause__),
                        }
                    )
                else:
                    assert library._append_target_check("s") is (mode == "target")
                    rows.append({"mode": mode, "negative": mode == "target"})
            assert library._sql_owner._active == 0
    (tmp_path / "L21-R11-target-inputs.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


def _r11_readonly_parent_inputs(tmp_path):
    rows = []
    for fail in (False, True):
        with Library(tmp_path / ("r11-parent-" + str(fail))) as library:
            with sqlite3.connect(library.db_path) as peer:
                peer.execute("CREATE TABLE r11_witness(n INTEGER NOT NULL)")
                peer.execute("INSERT INTO r11_witness VALUES(7)")
            peer.close()
            owner = library._sql_owner
            with library._sql_section(write=True, purpose="r11-readonly-parent"):
                with library._transaction() as parent_view:
                    parent_view.execute("UPDATE r11_witness SET n=8")
                    parent = owner._local.current
                    actual = []
                    with library._without_root():
                        try:
                            with owner.readonly_snapshot() as child, child.transaction():
                                assert child.parent is parent and child is not parent
                                assert owner._active == 2 and parent.in_transaction
                                assert tuple(
                                    child.execute("SELECT n FROM r11_witness").fetchone()
                                ) == (7,)
                                if fail:
                                    try:
                                        child.execute("SELECT * FROM r11_missing_table")
                                    except sqlite3.OperationalError as error:
                                        actual.append(error)
                                        raise
                        except sqlite3.OperationalError as error:
                            assert fail and actual == [error] and error is actual[0]
                        else:
                            assert not fail
                        assert owner._local.current is parent and owner._active == 1
                        assert parent.in_transaction and parent.tx_depth == 1
                    assert tuple(parent_view.execute("SELECT n FROM r11_witness").fetchone()) == (
                        8,
                    )
            with sqlite3.connect(library.db_path) as peer:
                assert peer.execute("SELECT n FROM r11_witness").fetchone() == (8,)
            peer.close()
            assert owner._active == 0 and owner.coordinator.snapshot() == ()
            rows.append(
                {
                    "actual_native_read_error": fail,
                    "original_error_identity": bool(actual),
                    "child_committed_read": 7,
                    "parent_pending_then_committed": 8,
                    "parent_restored": True,
                }
            )
    (tmp_path / "L21-R11-readonly-parent.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


def _r11_closed_library_churn(tmp_path, monkeypatch):
    import os

    library = Library(tmp_path / "r11-closed-churn")
    library.create_session("s")
    first = PCMBlock("s", "mic", "e1", 0, AudioFormat(48000, 1), 4, b"12" * 4, 0, 0, 0)
    second = PCMBlock("s", "mic", "e1", 1, AudioFormat(48000, 1), 4, b"34" * 4, 1, 1, 4)
    writer = ChunkWriter(library.root, first)
    writer.append(first)
    library.close()
    actual = _coordination._journal_stamp
    calls = []

    def stamped(root):
        result = actual(root)
        calls.append(result)
        assert len(calls) <= 8, "directory observation bound exceeded"
        stamp = (root / "deletion-journal").stat().st_mtime_ns
        os.utime(root / "deletion-journal", ns=(stamp + 1000000, stamp + 1000000))
        return result

    try:
        with monkeypatch.context() as patch:
            patch.setattr(_coordination, "_journal_stamp", stamped)
            writer.append(second)
        assert 2 <= len(calls) <= 6
        sealed = writer.seal_chunk()
        try:
            assert sealed.descriptor.frame_count == 8
            assert (
                library.root / sealed.descriptor.relative_path / "audio.pcm"
            ).read_bytes() == b"12" * 4 + b"34" * 4
        finally:
            sealed.release()
        (tmp_path / "L21-R11-closed-churn.json").write_text(
            json.dumps(
                {
                    "actual_stamp_calls": len(calls),
                    "frame_count": 8,
                    "provider_closed": True,
                    "native_durable_target_read": True,
                }
            ),
            encoding="utf8",
        )
    finally:
        writer.abort()


def _r11_target_lifecycle_inputs(tmp_path, monkeypatch):
    rows = []
    # Real missing-history reopen, not a forged missing flag.
    root = tmp_path / "r11-missing-reopen"
    with Library(root) as library:
        library.create_session("s")
    (root / "deletion-journal").rename(root / "original-journal-preserved")
    with Library(root) as library:
        assert library._missing_deletion_history
        for call in (library._append_target_check, library._target_writer_intent):
            with pytest.raises(library_module.ValidationError) as caught:
                with library._mutex:
                    call("s")
            assert caught.value.args == ("Cannot verify writer deletion intent",)
        rows.append({"case": "real missing-history reopen", "refused": 2})
    # Captured verifier handles cannot authorize after their real owner closes.
    library = Library(tmp_path / "r11-closed-verifier")
    library.create_session("s")
    append_check, target_check = library._append_target_check, library._target_writer_intent
    library.close()
    assert append_check("s") is None
    with library._mutex:
        with pytest.raises(ValueError, match="^Library is closed$"):
            target_check("s")
    rows.append({"case": "actual closed captured verifier", "positive": 0})
    # Real close after a completed R snapshot, before using its result.
    library = Library(tmp_path / "r11-close-after-snapshot")
    library.create_session("s")
    actual = library._read_target_snapshot

    def closed_after(owner, sid):
        result = actual(owner, sid)
        library.close()
        return result

    try:
        with monkeypatch.context() as patch:
            patch.setattr(library, "_read_target_snapshot", closed_after)
            with library._mutex:
                with pytest.raises(ValueError, match="^Library is closed$"):
                    library._target_writer_intent("s")
        assert library._connection is None
        rows.append({"case": "actual R return then actual close", "positive": 0})
    finally:
        library.close()
    # Close after the callback's initial RAM cut but before the real R open.
    library = Library(tmp_path / "r11-close-before-R")
    library.create_session("s")
    actual = library._read_target_snapshot

    def closed_before(owner, sid):
        library.close()
        return actual(owner, sid)

    try:
        with monkeypatch.context() as patch:
            patch.setattr(library, "_read_target_snapshot", closed_before)
            assert library._append_target_check("s") is None
        rows.append(
            {"case": "actual callback cut then actual close", "legacy_durable_required": True}
        )
    finally:
        library.close()
    # A real peer changes user_version after R configuration, before BEGIN/read.
    with Library(tmp_path / "r11-version-after-config") as library:
        library.create_session("s")
        native_snapshot = library._sql_owner.readonly_snapshot

        @contextmanager
        def changed_version():
            with native_snapshot() as loan:
                with sqlite3.connect(library.db_path) as peer:
                    peer.execute("PRAGMA user_version=2")
                peer.close()
                yield loan

        with monkeypatch.context() as patch:
            patch.setattr(library._sql_owner, "readonly_snapshot", changed_version)
            with pytest.raises(
                library_module.ValidationError, match="^Cannot verify writer deletion intent$"
            ):
                library._append_target_check("s")
        with sqlite3.connect(library.db_path) as peer:
            peer.execute("PRAGMA user_version=1")
        peer.close()
        rows.append({"case": "actual version changed after R configured", "positive": 0})
    # A foreign expected physical identity is a binding-corruption input. The
    # native check remains real; this is not claimed as an OS replacement probe.
    with Library(tmp_path / "r11-foreign-identity") as library:
        library.create_session("s")
        identity = library._sql_owner.identity
        foreign = tmp_path / "r11-foreign.sqlite"
        connection = sqlite3.connect(foreign)
        connection.close()
        other = db._DatabaseIdentity.read(foreign)
        assert other.inode != identity.inode
        with monkeypatch.context() as patch:
            patch.setattr(library._sql_owner, "identity", replace(identity, inode=other.inode))
            with pytest.raises(
                library_module.ValidationError, match="^DELETION_HISTORY_UNAVAILABLE$"
            ):
                library._append_target_check("s")
        rows.append(
            {
                "case": "foreign expected identity; actual native stat mismatch",
                "positive": 0,
                "binding_corruption_injected": True,
            }
        )
    (tmp_path / "L21-R11-target-lifecycles.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


_HEALTH_TIMES = ("_next_resolve_attempt", "_next_defer_retry", "_last_checkpoint")


def _recorder_health_quiet(patch, recorder):
    """DEF-G15-R1 (I14 style): count the recorder's health opportunities from before start();
    the returned pause() sets their next times to infinity, waits for one in flight and
    returns (resume, state). A health thread (R1) or the consumer (BASE) runs them."""
    active = [0]
    real = recorder._checkpoint_health

    def counted(*, force=False):
        active[0] += 1
        try:
            return real(force=force)
        finally:
            active[0] -= 1

    patch.setattr(recorder, "_checkpoint_health", counted)

    def state():
        thread = getattr(recorder, "_health_thread", None)
        return {
            "in_flight": active[0],
            "health_thread_alive": None if thread is None else thread.is_alive(),
            "health_deferred": recorder._health_deferred,
            "write_deferred_runs": sorted(getattr(recorder, "_write_deferred_runs", ())),
            "times": {name: getattr(recorder, name, None) for name in _HEALTH_TIMES},
        }

    def pause():
        saved = {name: getattr(recorder, name, None) for name in _HEALTH_TIMES}
        for name in _HEALTH_TIMES:
            setattr(recorder, name, float("inf"))
        deadline = time.monotonic() + 15
        while active[0]:
            assert time.monotonic() < deadline, ("a recorder health operation in flight", state())
            time.sleep(0.005)

        def resume():
            for name, value in saved.items():
                setattr(recorder, name, value)

        return resume

    return pause, state


def _r13_query_only_case(tmp_path, monkeypatch, mode):
    """L21: real active fence; hand state and committed-only query values.

    DEF-G15-R1: the recorder's own health writes (its health thread, with G-P08b's B1) stay
    out of the observation window: they would move the fence, the stamp and the write lock."""
    from recoryn.app.recording import RecordingService
    from recoryn.domain import StateConflict

    folder = tmp_path / ("r13-" + mode)
    folder.mkdir()
    library = Library(folder / "library")
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1), "system": AudioFormat(48000, 1)}, session_id="rec"
    )
    held, release = threading.Event(), threading.Event()
    peers, commits, fences, facts = [], [], [], []
    actual_error = None
    quiet, health_state = _recorder_health_quiet(monkeypatch, recorder)
    resume_health = None
    try:
        recorder.start()
        resume_health = quiet()  # the whole observation window, until cleanup
        assert library.chunks("rec") == []
        assert recorder.capture_control_state()[1:] == (False, False, False)
        real_call, real_add = library._sql_call, library._sql_fenced.add

        def publish(sid):
            frame = sys._getframe(1)
            primary = frame.f_locals["error"]
            current = library._sql_current.value
            result = real_add(sid)
            fences.append(
                {
                    "primary_type": type(primary).__name__,
                    "primary_args": primary.args,
                    "purpose": current.purpose,
                    "COMMIT_returned": current.view.commit_returned,
                    "native_in_transaction": current.loan.slot.connection.in_transaction,
                    "stamp": library._sql_fenced.version(sid),
                }
            )
            release.set()
            return result

        def sql_call(operation):
            current = getattr(library._sql_current, "value", None)

            def observed():
                result = operation()
                if (
                    not commits
                    and current is not None
                    and current.purpose == "_health_authority"
                    and current.view.commit_returned
                ):
                    commits.append(True)
                    assert not library._sql_root_owned()

                    def peer():
                        with library._mutex:
                            held.set()
                            assert release.wait(5)

                    worker = threading.Thread(target=peer, name="r13-real-health-root")
                    peers.append(worker)
                    worker.start()
                    assert held.wait(5)
                return result

            return real_call(observed)

        with monkeypatch.context() as local:
            local.setattr(library, "_sql_call", sql_call)
            local.setattr(library._sql_fenced, "add", publish)
            with pytest.raises(library_module._HealthDeferred) as raised:
                recorder._health_call(library.defer_capture_health, "rec", recorder._capture_run_id)
            assert raised.value.args == ("HEALTH_WRITE_DEFERRED",)
        release.set()
        for worker in peers:
            worker.join(5)
            assert not worker.is_alive()
        assert commits == [True] and len(fences) == 1
        assert fences[0]["COMMIT_returned"] and not fences[0]["native_in_transaction"]
        stamp = library._sql_fenced.version("rec")
        assert stamp > 0
        if mode == "read":
            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
            try:
                native.execute("BEGIN IMMEDIATE").close()
                native.execute(
                    "UPDATE sessions SET state='PAUSED',state_version=2 WHERE session_id='rec'"
                ).close()
                assert native.execute(
                    "SELECT state,state_version FROM sessions WHERE session_id='rec'"
                ).fetchone() == ("PAUSED", 2)
                session = library.get_session("rec")
                assert (session.state, session.state_version) == (SessionState.RECORDING, 1)
                assert library.chunks("rec") == []
                page = library.sessions_page()
                assert [
                    (value.session_id, value.state, value.state_version)
                    for value in page["sessions"]
                ] == [("rec", SessionState.RECORDING, 1)]
                assert [
                    (value.session_id, value.state_version) for value in library.list_sessions()
                ] == [("rec", 1)]
                assert library._sql_fenced.version("rec") == stamp
                assert recorder.capture_control_state()[1:] == (False, False, False)
                for operation in (
                    lambda: library.create_session("rec"),
                    lambda: library.capture_control(
                        "rec", recorder, recorder._control_registration
                    ),
                ):
                    with pytest.raises(StateConflict) as refused:
                        operation()
                    assert refused.value.args == ("SESSION_OPERATION_IN_PROGRESS",)
                facts.append(
                    {
                        "committed_hand": ["RECORDING", 1],
                        "uncommitted_actual_peer": ["PAUSED", 2],
                        "all_read_values_committed": True,
                        "write_control_refused": 2,
                        "stamp_after_queries": library._sql_fenced.version("rec"),
                    }
                )
            finally:
                native.rollback()
                native.close()
        elif mode in ("stamp-once", "stamp-budget"):
            owner = library._sql_owner
            original_execute, original_returned = db._ConnectionLoan.execute, owner._returned
            original_wait = library_module._entry_wait
            clock, reads, waits, targets = [1000.0], [], [], []
            query = "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?"

            def execute(loan, sql, parameters=()):
                cursor = original_execute(loan, sql, parameters)
                if loan.owner is owner and sql == query and parameters == ("rec",):
                    assert loan.lane == "R" and not library._sql_root_owned()
                    reads.append("REAL_R")
                    targets.append(loan)
                return cursor

            def returned(loan):
                result = original_returned(loan)
                if targets and loan is targets[-1] and (len(reads) == 1 or mode == "stamp-budget"):
                    assert loan.closed and not library._sql_root_owned()
                    # Explicit negative-stamp injection, not a fake native COMMIT/ACK.
                    library._sql_fenced.add("rec")
                    if mode == "stamp-budget" and len(reads) == 2:
                        clock[0] = 1001.0
                return result

            def wait(delay):
                assert not library._sql_root_owned()
                waits.append(delay)
                if mode == "stamp-budget":
                    clock[0] += delay
                else:
                    original_wait(delay)

            with monkeypatch.context() as local:
                local.setattr(db._ConnectionLoan, "execute", execute)
                local.setattr(owner, "_returned", returned)
                local.setattr(library_module, "_entry_wait", wait)
                if mode == "stamp-budget":
                    local.setattr(library_module, "_entry_clock", lambda: clock[0])
                    with pytest.raises(StateConflict) as refused:
                        library.get_session("rec")
                    assert refused.value.args == ("SESSION_OPERATION_IN_PROGRESS",)
                else:
                    session = library.get_session("rec")
                    assert (session.state, session.state_version) == (SessionState.RECORDING, 1)
            assert reads == ["REAL_R", "REAL_R"] and len(waits) == 1
            assert library._sql_fenced.version("rec") > stamp
            facts.append(
                {
                    "R": reads,
                    "waits": waits,
                    "explicit_negative_stamp_injection": True,
                    "after_stamp": library._sql_fenced.version("rec"),
                    "budget_rejected": mode == "stamp-budget",
                }
            )
        elif mode in ("tmp", "bad-row"):
            from recoryn.domain import ValidationError

            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
            path = library.root / "deletion-journal/.tmp-r13-explicit-incomplete"
            try:
                if mode == "tmp":
                    path.write_bytes(b"explicit incomplete publication")
                else:
                    native.execute("PRAGMA ignore_check_constraints=ON").close()
                    native.execute(
                        "INSERT INTO deleted_sessions VALUES('rec',0,'DELETE_PENDING')"
                    ).close()
                for operation in (
                    lambda: library.get_session("rec"),
                    lambda: library.chunks("rec"),
                ):
                    with pytest.raises(ValidationError) as refused:
                        operation()
                    assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
                assert library._sql_fenced.version("rec") == stamp
                facts.append(
                    {
                        "explicit_verification_fault": mode,
                        "original_public_literal": "DELETION_HISTORY_UNAVAILABLE",
                        "stamp": stamp,
                    }
                )
            finally:
                if path.exists():
                    path.unlink()
                native.execute("DELETE FROM deleted_sessions WHERE session_id='rec'").close()
                native.close()
                assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        else:
            assert mode == "deleted"
            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=0)
            try:
                native.execute(
                    "INSERT INTO deleted_sessions VALUES('rec',1,'DELETE_PENDING')"
                ).close()
                for operation in (
                    lambda: library.get_session("rec"),
                    lambda: library.chunks("rec"),
                ):
                    with pytest.raises(StateConflict) as refused:
                        operation()
                    assert refused.value.args == ("Session has a deletion intent",)
                assert library.sessions_page()["sessions"] == []
                assert library._sql_fenced.version("rec") == stamp
                facts.append(
                    {
                        "actual_committed_SQL_negative": ["rec", 1, "DELETE_PENDING"],
                        "target_queries_refused": 2,
                        "page_excludes_target": True,
                        "stamp": stamp,
                    }
                )
            finally:
                native.execute("DELETE FROM deleted_sessions WHERE session_id='rec'").close()
                native.close()
        assert recorder._writer_error is None
    except BaseException as error:
        actual_error = error
        if isinstance(error, Exception):
            error.add_note(f"recorder health: {health_state()}")
        raise
    finally:
        release.set()
        for worker in peers:
            worker.join(5)
        if resume_health is not None:
            resume_health()
        try:
            response = recorder.stop(timeout=30)
            assert response["state"] == "FINALIZED"
            assert recorder.capture_control_state()[1:] == (True, True, True)
        finally:
            library.close()
            (folder / "query-only.json").write_text(
                json.dumps(
                    {
                        "mode": mode,
                        "actual_fence": fences,
                        "facts": facts,
                        "error": {"type": type(actual_error).__name__, "args": actual_error.args}
                        if actual_error
                        else None,
                        "ACK_after_cleanup": recorder.capture_control_state(),
                        "recorder_health_after_cleanup": health_state(),
                        "worker_alive_after_cleanup": recorder.worker_alive,
                        "proof_never_clears_fence": True,
                        "strict_control_after_actual_drain": True,
                    },
                    indent=2,
                ),
                encoding="utf8",
            )


def _r15_query_only_branches(tmp_path, monkeypatch):
    """L21: query-only refusal/fallback branches with explicit fence injection.

    Hand values: create_session gives CREATED/0; no chunks; the unfenced Library
    is the differential oracle for original validation errors.
    """
    from recoryn.domain import StateConflict, ValidationError

    folder = tmp_path / "r15-query-only-branches"
    folder.mkdir()
    rows = []
    hand = ("CREATED", 0)
    unavailable = ("DELETION_HISTORY_UNAVAILABLE",)
    busy = ("SESSION_OPERATION_IN_PROGRESS",)
    with Library(folder / "plain") as plain, Library(folder / "library") as library:
        for value in (plain, library):
            value.create_session("old")
            value.create_session("other")
        fences = library._sql_fenced

        def state(sid="old"):
            value = library.get_session(sid)
            return (value.state.value, value.state_version)

        def unfence(sid="old"):
            if sid in fences:
                assert fences.discard_when(sid, fences.version(sid))
            assert sid not in fences

        def outcome(call):
            try:
                return ("RETURN", call())
            except BaseException as error:  # differential oracle records the actual error
                return ("RAISE", type(error).__name__, error.args)

        # 1. Non-string id with a fence: the original public validation decides.
        fences.add("old")
        stamp = fences.version("old")
        for name in ("get_session", "chunks"):
            actual = outcome(lambda name=name: getattr(library, name)(123))
            assert actual[0] == "RAISE"
            assert actual == outcome(lambda name=name: getattr(plain, name)(123))
            rows.append({"case": "invalid-id-" + name, "actual": actual})
        assert fences.version("old") == stamp

        # 2. Fenced page with a stale expected catalog version keeps the public literal.
        catalog = library.sessions_page()["catalog_version"]
        with pytest.raises(StateConflict) as stale:
            library.sessions_page(expected_catalog_version=catalog + 1)
        assert stale.value.args == ("STALE_SESSION_VERSION",)
        assert fences.version("old") == stamp
        rows.append({"case": "stale-page", "args": stale.value.args})

        # 3. A fenced unknown id has no committed row: KeyError, fence kept.
        fences.add("ghost")
        for name in ("get_session", "chunks"):
            with pytest.raises(KeyError):
                getattr(library, name)("ghost")
        unfence("ghost")
        rows.append({"case": "ghost", "error": "KeyError"})

        # 4. Deadline reached after a stable after-cut: refuse, fence kept.
        clock, calls = [1000.0], []
        real_cut = library._query_only_cut

        def late_cut(targets, *, page, real_cut=real_cut, clock=clock, calls=calls):
            result = real_cut(targets, page=page)
            calls.append(targets)
            if len(calls) == 2:
                clock[0] = 1001.0
            return result

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", lambda clock=clock: clock[0])
            local.setattr(library, "_query_only_cut", late_cut)
            with pytest.raises(StateConflict) as late:
                library.get_session("old")
        assert late.value.args == busy and len(calls) == 2
        assert fences.version("old") == stamp
        rows.append({"case": "deadline-after-stable-cut", "args": late.value.args})

        # 5. The fence disappears between cuts: the proof yields to the original read.
        removed = []

        def clearing_cut(targets, *, page, real_cut=real_cut, removed=removed):
            result = real_cut(targets, page=page)
            if not removed:
                removed.append(fences.discard_when("old", fences.version("old")))
            return result

        with monkeypatch.context() as local:
            local.setattr(library, "_query_only_cut", clearing_cut)
            assert state() == hand
        assert removed == [True] and "old" not in fences
        rows.append({"case": "fence-cleared-between-cuts", "result": list(hand)})

        # 6. Fallbacks around the original get_session/chunks queries (fence absent first).
        expected = {"get_session": hand, "chunks": []}
        for name, query in (("get_session", "_get_session_query"), ("chunks", "_chunks_query")):
            real = getattr(library, query)

            def shown(value, name=name):
                if name == "get_session":
                    return (value.state.value, value.state_version)
                return [item.to_dict() for item in value]

            for mode in ("fence-after-query", "conflict-then-fence", "conflict", "other"):
                unfence()
                raised = StateConflict(busy[0] if mode != "other" else "R15-hand-other")

                def wrapped(sid, real=real, mode=mode, raised=raised):
                    if mode == "fence-after-query":
                        value = real(sid)
                        fences.add(sid)
                        return value
                    if mode == "conflict-then-fence":
                        fences.add(sid)
                    raise raised

                with monkeypatch.context() as local:
                    local.setattr(library, query, wrapped)
                    if mode in ("fence-after-query", "conflict-then-fence"):
                        assert shown(getattr(library, name)("old")) == expected[name]
                        assert fences.version("old") > 0
                    else:
                        with pytest.raises(StateConflict) as again:
                            getattr(library, name)("old")
                        assert again.value is raised and "old" not in fences
                rows.append({"case": name + "-" + mode, "fence_after": fences.version("old")})

        # 7. A fence published during the original page read: the page proof answers.
        unfence()
        baseline = library.sessions_page()
        real_require = library._require_history
        added = []

        def require(real_require=real_require, added=added):
            result = real_require()
            if not added:
                fences.add("old")
                added.append(True)
            return result

        with monkeypatch.context() as local:
            local.setattr(library, "_require_history", require)
            page = library.sessions_page()
        assert added == [True] and fences.version("old") > 0
        listed = [
            (value.session_id, value.state.value, value.state_version) for value in page["sessions"]
        ]
        assert listed == [("old", "CREATED", 0), ("other", "CREATED", 0)]
        assert page["catalog_version"] == baseline["catalog_version"] and page["next"] is None
        rows.append({"case": "page-fence-after-query", "sessions": listed})

        # 7b. Explicit missing-history flag: the proof refuses, fence kept.
        stamp = fences.version("old")
        with monkeypatch.context() as local:
            local.setattr(library, "_missing_deletion_history", True)
            with pytest.raises(ValidationError) as missing_history:
                library.get_session("old")
        assert missing_history.value.args == unavailable and fences.version("old") == stamp
        # R16 (U2P-R-09): like the fence-free read, the refusal invalidated the same
        # observation; an explicit fresh audit restores it before the next path.
        assert library.deletion_history_status()["status"] == "UNAVAILABLE"
        assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        rows.append({"case": "missing-history-flag", "args": missing_history.value.args})

        # 7c. Explicitly injected instance change between cuts: HISTORY_UNAVAILABLE.
        cuts = []

        def other_instance(targets, *, page, real_cut=real_cut, cuts=cuts):
            result = real_cut(targets, page=page)
            cuts.append(result)
            return replace(result, instance="R15-hand-other") if len(cuts) == 2 else result

        with monkeypatch.context() as local:
            local.setattr(library, "_query_only_cut", other_instance)
            with pytest.raises(ValidationError) as moved:
                library.get_session("old")
        assert moved.value.args == unavailable and len(cuts) == 2
        assert fences.version("old") == stamp
        assert library.deletion_history_status()["status"] == "UNAVAILABLE"  # R16 U2P-R-09
        assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        rows.append({"case": "instance-change-between-cuts", "args": moved.value.args})

        # 7d. The stamp changes at the after-cut and the 1 s budget is then spent.
        clock, changes = [1000.0], []

        def changing(targets, *, page, real_cut=real_cut, clock=clock, changes=changes):
            changes.append(targets)
            if len(changes) == 2:
                fences.add("old")  # explicit negative-stamp injection before the after-cut
                clock[0] = 1001.0
            return real_cut(targets, page=page)

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", lambda clock=clock: clock[0])
            local.setattr(library, "_query_only_cut", changing)
            with pytest.raises(StateConflict) as spent:
                library.get_session("old")
        assert spent.value.args == busy and len(changes) == 2
        assert fences.version("old") > stamp
        rows.append({"case": "changed-then-budget-spent", "args": spent.value.args})

        # 7e. Global best-effort repair stops at its deadline; the caller still answers.
        stamp = fences.version("old")
        ticks, attempts = [], []
        real_target = library._reconcile_entry_target

        def tick(ticks=ticks):
            ticks.append(True)
            return 1000.0 if len(ticks) == 1 else 1001.0

        def attempt(*args, real_target=real_target, attempts=attempts, **kwargs):
            attempts.append(args)
            return real_target(*args, **kwargs)

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", tick)
            local.setattr(library, "_reconcile_entry_target", attempt)
            assert library.pending_deletions() == []
        assert attempts == [] and len(ticks) >= 2 and fences.version("old") == stamp
        rows.append({"case": "global-best-effort-deadline", "repair_attempts": 0})

        # 8-10. Committed facts the proof refuses (actual on-disk values, restored after).
        # R16 (U2P-R-09/10): 8 and 10 expect the fence-free Library's actual outcome for
        # the same facts in the same order (differential oracle, no product literal).
        # Path 8 is the R lane's version check at open; the proof's own schema check
        # (its PRAGMA read) is reached by R16-D's injection at that read.
        stamp = fences.version("old")
        native = sqlite3.connect(library.db_path, isolation_level=None, timeout=5)
        reference = sqlite3.connect(plain.db_path, isolation_level=None, timeout=5)

        def projections():
            return [
                [
                    row[0]
                    for row in native.execute("SELECT session_id FROM " + table + " ORDER BY 1")
                ]
                for table in ("storage_visible_sessions", "storage_pending_deletions")
            ]

        before_projections = projections()
        try:
            for connection in (native, reference):
                connection.execute("PRAGMA user_version=2").close()
            schema = outcome(lambda: library.get_session("old"))
            expected_schema = outcome(lambda: plain.get_session("old"))
            for connection in (native, reference):
                connection.execute("PRAGMA user_version=1").close()
            assert schema[0] == "RAISE" and schema == expected_schema
            for value in (library, plain):  # both refusals invalidated the same observation
                assert value.verify_deletion_history(fresh=True)["status"] == "READY"
            rows.append({"case": "schema", "actual": schema, "fence_free": expected_schema})

            meta = native.execute("SELECT * FROM storage_catalog_meta WHERE singleton=1").fetchone()
            native.execute("DELETE FROM storage_catalog_meta WHERE singleton=1").close()
            missing = outcome(library.sessions_page)
            placeholders = ",".join("?" for _ in meta)
            native.execute(
                "INSERT INTO storage_catalog_meta VALUES (" + placeholders + ")", meta
            ).close()
            assert missing == ("RAISE", "ValidationError", unavailable)
            rows.append({"case": "catalog-meta-missing", "actual": missing})

            for connection in (native, reference):
                connection.execute(
                    "INSERT INTO deleted_sessions(session_id,generation,status) VALUES('old',1,'R15')"
                ).close()
            session_error = outcome(lambda: library.get_session("old"))
            expected_session = outcome(lambda: plain.get_session("old"))
            page_error = outcome(library.sessions_page)
            expected_page = outcome(plain.sessions_page)
            for connection in (native, reference):
                # Full restore: the INSERT trigger also hid 'old' and queued it pending.
                connection.execute("DELETE FROM deleted_sessions WHERE session_id='old'").close()
                connection.execute(
                    "DELETE FROM storage_pending_deletions WHERE session_id='old'"
                ).close()
                connection.execute(
                    "INSERT OR IGNORE INTO storage_visible_sessions VALUES('old')"
                ).close()
            assert session_error[0] == "RAISE" and session_error == expected_session
            assert page_error[0] == "RAISE" and page_error == expected_page
            assert projections() == before_projections
            for value in (library, plain):
                assert value.verify_deletion_history(fresh=True)["status"] == "READY"
            rows.append(
                {
                    "case": "deletion-status",
                    "session": session_error,
                    "page": page_error,
                    "fence_free": [expected_session, expected_page],
                    "projections_restored": before_projections,
                }
            )
        finally:
            native.close()
            reference.close()
        assert fences.version("old") == stamp
        assert state() == hand and state("other") == hand
        unfence()
        assert state() == hand
    (tmp_path / "L21-R15-query-only-branches.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


class _R16Drained:
    """A stopped capture controller: genuinely drained ACKs, not live (pB r7 shape)."""

    def capture_control_state(self):
        return ("run-r16", True, True, True)

    def is_live(self):
        return False


def _r16_recording(path):
    """Hand state: create + one RECORDING transition gives RECORDING/1 and no chunks."""
    library = Library(path)
    library.create_session("rec")
    library.transition("rec", SessionState.RECORDING, 0)
    controller = _R16Drained()
    registration = library.register_capture_controller("rec", controller)
    context = library.capture_control("rec", controller, registration)
    return library, controller, context


def _r16_capture_scope_reads(tmp_path, monkeypatch):
    """L21 R16-C01..C05 (U2P-R-07): a capture-scoped read keeps R11's single capture
    reconciliation; outside capture the query-only proof keeps the fence.

    Oracle: the R11 library reference (pB recheck-r7 capture-r11lib observations):
    RECORDING/1 or [] with stamp 0, and a capture-controlled recovery that succeeds
    (RECORDING -> INTERRUPTED, no warnings). Only explicit fences are injected.
    """
    folder = tmp_path / "r16-capture-scope"
    folder.mkdir()
    rows = []
    for case, op in (("R16-C01", "get_session"), ("R16-C02", "chunks")):
        library, controller, context = _r16_recording(folder / case)
        try:
            with library._capture_scope("rec", context):
                library._sql_fenced.add("rec")
                stamp = library._sql_fenced.version("rec")
                assert stamp > 0
                value = getattr(library, op)("rec")
                after = library._sql_fenced.version("rec")
            if op == "get_session":
                shown = [value.state.value, value.state_version]
                assert shown == ["RECORDING", 1]
            else:
                shown = [item.to_dict() for item in value]
                assert shown == []
            assert after == 0 and "rec" not in library._sql_fenced
            assert controller.capture_control_state() == ("run-r16", True, True, True)
            rows.append({"case": case, "op": op, "value": shown, "stamp": stamp, "after": after})
        finally:
            library.close()
    library, controller, context = _r16_recording(folder / "R16-C03")
    fired = []
    original = Library._require_inspection_safe

    def inject(self, session_id, original=original, fired=fired):
        original(self, session_id)
        if not fired:
            self._sql_fenced.add(session_id)  # explicit negative fact after the strict section
            fired.append(self._sql_fenced.version(session_id))

    try:
        with monkeypatch.context() as local:
            local.setattr(Library, "_require_inspection_safe", inject)
            result = library.recover_session("rec", capture_control=context)
        assert fired and fired[0] > 0
        assert result["previous_state"] == "RECORDING" and result["state"] == "INTERRUPTED"
        assert result["warnings"] == [] and "rec" not in library._sql_fenced
        rows.append({"case": "R16-C03", "fired": fired, "state": result["state"]})
    finally:
        library.close()
    for case, op in (("R16-C04", "get_session"), ("R16-C05", "chunks")):
        library, controller, context = _r16_recording(folder / case)
        try:
            library._sql_fenced.add("rec")
            stamp = library._sql_fenced.version("rec")
            value = getattr(library, op)("rec")
            if op == "get_session":
                shown = [value.state.value, value.state_version]
                assert shown == ["RECORDING", 1]
            else:
                shown = [item.to_dict() for item in value]
                assert shown == []
            assert library._sql_fenced.version("rec") == stamp  # proof never clears a fence
            rows.append({"case": case, "op": op, "value": shown, "stamp_kept": stamp})
        finally:
            library.close()
    (tmp_path / "L21-R16-capture-scope-reads.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


def _r16_retry_once(tmp_path, monkeypatch):
    """L21 R16-Q01..Q10 (U2P-R-08): one ordinary retry inside the call's own budget.

    Forced order (no sleep): fence published before the ordinary read; the read
    refuses; that exact stamp is cleared before the second proof. Hand values:
    create_session gives CREATED/0 and no chunks.
    """
    from recoryn.domain import StateConflict

    busy = ("SESSION_OPERATION_IN_PROGRESS",)
    folder = tmp_path / "r16-retry-once"
    folder.mkdir()
    rows = []
    hand = {"get_session": ["CREATED", 0], "chunks": []}

    def shown(name, value):
        if name == "get_session":
            return [value.state.value, value.state_version]
        return [item.to_dict() for item in value]

    with Library(folder / "library") as library:
        library.create_session("old")
        fences = library._sql_fenced
        clock = [1000.0]
        for index, (name, query) in enumerate(
            (("get_session", "_get_session_query"), ("chunks", "_chunks_query"))
        ):
            real = getattr(library, query)
            for offset, mode in enumerate(("cleared", "budget", "refenced", "kept")):
                case = f"R16-Q{1 + 2 * offset + index:02d}"
                calls = []
                clock[0] = 1000.0

                def ordered(sid, real=real, mode=mode, calls=calls):
                    calls.append(sid)
                    if len(calls) == 2:
                        if mode == "refenced":
                            fences.add(sid)  # a new fence before the single retry
                        return real(sid)
                    fences.add(sid)
                    stamp = fences.version(sid)
                    try:
                        return real(sid)
                    except StateConflict:
                        if mode != "kept":
                            assert fences.discard_when(sid, stamp)
                        if mode == "budget":
                            clock[0] = 1001.0  # the call's one-second budget is spent
                        raise

                with monkeypatch.context() as local:
                    local.setattr(library, query, ordered)
                    local.setattr(library_module, "_entry_clock", lambda clock=clock: clock[0])
                    if mode in ("cleared", "kept"):
                        value = shown(name, getattr(library, name)("old"))
                        assert value == hand[name]
                        outcome = ["RETURN", value]
                    else:
                        with pytest.raises(StateConflict) as refused:
                            getattr(library, name)("old")
                        assert refused.value.args == busy
                        outcome = ["RAISE", list(refused.value.args)]
                expected_calls = {"cleared": 2, "budget": 1, "refenced": 2, "kept": 1}[mode]
                assert len(calls) == expected_calls, (case, calls)
                if mode == "cleared":
                    assert "old" not in fences
                if mode in ("refenced", "kept"):
                    assert fences.version("old") > 0
                    assert fences.discard_when("old", fences.version("old"))
                assert "old" not in fences
                rows.append(
                    {
                        "case": case,
                        "op": name,
                        "mode": mode,
                        "calls": len(calls),
                        "outcome": outcome,
                    }
                )
    library, controller, context = _r16_recording(folder / "capture")
    try:
        for index, (name, query) in enumerate(
            (("get_session", "_get_session_query"), ("chunks", "_chunks_query"))
        ):
            calls = []

            def refusing(sid, calls=calls):
                calls.append(sid)
                raise StateConflict(busy[0])

            with library._capture_scope("rec", context):
                with monkeypatch.context() as local:
                    local.setattr(library, query, refusing)
                    with pytest.raises(StateConflict) as refused:
                        getattr(library, name)("rec")
            assert refused.value.args == busy and len(calls) == 1  # capture: no retry
            rows.append({"case": f"R16-Q{9 + index:02d}", "op": name, "calls": len(calls)})
    finally:
        library.close()
    (tmp_path / "L21-R16-retry-once.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


_R16_STATES = (
    "normal",
    "missing",
    "db_row_only",
    "journal_tmp",
    "corrupt_row",
    "user_version2",
    "public_deleted",
)


def _r16_apply_state(library, state):
    """Hand-chosen committed facts only; returns the queried id."""
    if state == "missing":
        return "ghost"
    native = sqlite3.connect(library.db_path, isolation_level=None, timeout=5)
    try:
        if state == "db_row_only":
            native.execute(
                "INSERT INTO deleted_sessions(session_id,generation,status) "
                "VALUES('old',1,'DELETE_PENDING')"
            ).close()
        elif state == "corrupt_row":
            native.execute(
                "INSERT INTO deleted_sessions(session_id,generation,status) VALUES('old',1,'R16BAD')"
            ).close()
        elif state == "user_version2":
            native.execute("PRAGMA user_version=2").close()
    finally:
        native.close()
    if state == "journal_tmp":
        (library.root / "deletion-journal" / ".tmp-r16-explicit").write_bytes(b"{}")
    elif state == "public_deleted":
        library.delete_session("old")
    return "old"


def _r16_outcome(call):
    try:
        value = call()
    except Exception as error:  # the fence-free Library is the oracle for the outcome
        return ["RAISE", type(error).__name__, [str(item) for item in error.args]]
    if isinstance(value, dict):
        return [
            "RETURN",
            [[s.session_id, s.state.value, s.state_version] for s in value["sessions"]],
            value["next"],
            value["catalog_version"],
        ]
    if isinstance(value, list):
        return ["RETURN", [getattr(item, "session_id", None) or item.to_dict() for item in value]]
    return ["RETURN", [value.session_id, value.state.value, value.state_version]]


def _r16_fence_free_differential(tmp_path, monkeypatch):
    """L21 R16-D (U2P-R-09): a fenced Library answers exactly like a fence-free one.

    7 committed states x 2 orders x 4 reads = 56 comparisons, plus the proof's own
    schema check reached by an explicit version change at its R read (2 comparisons).
    The oracle is the plain Library's actual outcome, never a product literal.
    """
    folder = tmp_path / "r16-fence-free"
    folder.mkdir()
    reads = {
        "get_session": lambda library, sid: library.get_session(sid),
        "chunks": lambda library, sid: library.chunks(sid),
        "sessions_page": lambda library, sid: library.sessions_page(),
        "list_sessions": lambda library, sid: library.list_sessions(),
    }
    orders = {
        "A": ("get_session", "chunks", "sessions_page", "list_sessions"),
        "B": ("sessions_page", "list_sessions", "get_session", "chunks"),
    }
    rows = []
    for state in _R16_STATES:
        for order, names in orders.items():
            libraries = []
            try:
                for role in ("plain", "fenced"):
                    library = Library(folder / f"{state}-{order}-{role}")
                    library.create_session("old")
                    library.transition("old", SessionState.RECORDING, 0)
                    libraries.append(library)
                plain, fenced = libraries
                target = _r16_apply_state(plain, state)
                assert _r16_apply_state(fenced, state) == target
                fenced._sql_fenced.add(target)
                stamp = fenced._sql_fenced.version(target)
                for name in names:
                    expected = _r16_outcome(
                        lambda name=name, plain=plain, target=target: reads[name](plain, target)
                    )
                    actual = _r16_outcome(
                        lambda name=name, fenced=fenced, target=target: reads[name](fenced, target)
                    )
                    assert actual == expected, (state, order, name, actual, expected)
                    assert fenced._sql_fenced.version(target) == stamp
                    rows.append({"state": state, "order": order, "read": name, "outcome": actual})
            finally:
                for library in libraries:
                    library.close()
    assert len(rows) == 56
    for name in ("get_session", "chunks"):
        libraries = []
        try:
            for role in ("plain", "fenced"):
                library = Library(folder / f"proof-schema-{name}-{role}")
                library.create_session("old")
                library.transition("old", SessionState.RECORDING, 0)
                libraries.append(library)
            plain, fenced = libraries
            _r16_apply_state(plain, "user_version2")
            expected = _r16_outcome(lambda name=name, plain=plain: reads[name](plain, "old"))
            fenced._sql_fenced.add("old")
            stamp = fenced._sql_fenced.version("old")
            owner, fired = fenced._sql_owner, []
            original = db._ConnectionLoan.execute

            def execute(
                loan, sql, parameters=(), owner=owner, fired=fired, fenced=fenced, original=original
            ):
                if (
                    not fired
                    and loan.owner is owner
                    and loan.lane == "R"
                    and sql == "PRAGMA user_version"
                    and not fenced._sql_root_owned()
                ):
                    # The R lane opened at version 1; the proof's own read now sees 2.
                    native = sqlite3.connect(fenced.db_path, isolation_level=None, timeout=5)
                    try:
                        native.execute("PRAGMA user_version=2").close()
                    finally:
                        native.close()
                    fired.append(sql)
                return original(loan, sql, parameters)

            with monkeypatch.context() as local:
                local.setattr(db._ConnectionLoan, "execute", execute)
                actual = _r16_outcome(lambda name=name, fenced=fenced: reads[name](fenced, "old"))
            assert fired == ["PRAGMA user_version"]
            assert actual == expected, (name, actual, expected)
            assert fenced._sql_fenced.version("old") == stamp
            rows.append({"state": "user_version2_at_proof_read", "read": name, "outcome": actual})
        finally:
            for library in libraries:
                library.close()
    assert len(rows) == 58
    (tmp_path / "L21-R16-fence-free-differential.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


def _r16_page_intents(tmp_path):
    """L21 R16-P01..P06 (U2P-PERF-01 P1): the per-page intent statement keeps the
    per-row filter: authority/reservation first, then this row's validated DB record,
    the first invalid record in page order raising. Visible rows that also carry a
    deletion record are explicit on-disk corruption (the trigger never leaves them).
    """
    from recoryn.domain import ValidationError

    folder = tmp_path / "r16-page-intents"
    folder.mkdir()
    rows = []
    cases = (
        ("R16-P01", {}, None, ["a1", "a2", "a3"]),
        ("R16-P02", {"a2": (1, "DELETE_PENDING")}, None, ["a1", "a3"]),
        ("R16-P03", {"a2": (1, "R16BAD")}, None, ("Unsupported deletion status",)),
        ("R16-P04", {"a1": (0, "DELETE_PENDING")}, None, ("Invalid integer",)),
        ("R16-P05", {"a2": (1, "R16BAD")}, "a2", ["a1", "a3"]),
        (
            "R16-P06",
            {"a1": (0, "DELETE_PENDING"), "a3": (1, "R16BAD")},
            None,
            ("Invalid integer",),
        ),
        (
            "R16-P06b",
            {"a1": (1, "R16BAD"), "a3": (0, "DELETE_PENDING")},
            None,
            ("Unsupported deletion status",),
        ),
    )
    for case, records, reserved, expected in cases:
        with Library(folder / case) as library:
            for sid in ("a1", "a2", "a3"):
                library.create_session(sid)
            native = sqlite3.connect(library.db_path, isolation_level=None, timeout=5)
            try:
                native.execute("PRAGMA ignore_check_constraints=ON").close()
                for sid, (generation, status) in records.items():
                    native.execute(
                        "INSERT INTO deleted_sessions(session_id,generation,status) VALUES(?,?,?)",
                        (sid, generation, status),
                    ).close()
                    # Explicit corruption: keep the row visible despite the trigger.
                    native.execute(
                        "INSERT OR IGNORE INTO storage_visible_sessions VALUES(?)", (sid,)
                    ).close()
            finally:
                native.close()
            if reserved is not None:
                library._reserved_intents[reserved] = 1  # explicit reservation fact
            try:
                if isinstance(expected, tuple):
                    with pytest.raises(ValidationError) as refused:
                        library.sessions_page()
                    assert refused.value.args == expected
                    actual = ["RAISE", list(refused.value.args)]
                else:
                    page = library.sessions_page()
                    actual = [value.session_id for value in page["sessions"]]
                    assert actual == expected
            finally:
                if reserved is not None:
                    library._reserved_intents.pop(reserved, None)
        rows.append(
            {
                "case": case,
                "records": {key: list(value) for key, value in records.items()},
                "reserved": reserved,
                "actual": actual,
            }
        )
    (tmp_path / "L21-R16-page-intents.json").write_text(json.dumps(rows, indent=2), encoding="utf8")


def _r16_call_counts(tmp_path, monkeypatch):
    """L21 R16-N01..N03 (U2P-PERF-01): identity checks and R borrows per list_sessions
    and per steady-state audit are bounded by pages, not rows (counts, not time).

    Sessions are added by committed SQL inserts (the catalog/visibility triggers run).
    Page size is sessions_page's default 128 and a full page always asks for the next
    one, so N reads N//128 + 1 pages: 1/127 read one page, 129/255 two, 257/383 three,
    each ending in a non-empty partial page. The oracle is invariance across N, not a
    product-derived number.
    """
    folder = tmp_path / "r16-call-counts"
    folder.mkdir()
    counts = {"identity": 0, "R": 0}
    original_check = db._DatabaseIdentity.check
    original_try = db._DatabaseOwner.try_borrow

    def check(identity, original_check=original_check):
        counts["identity"] += 1
        return original_check(identity)

    def try_borrow(owner, lane, *args, original_try=original_try, **kwargs):
        if lane == "R":
            counts["R"] += 1
        return original_try(owner, lane, *args, **kwargs)

    def counted(call):
        counts.update(identity=0, R=0)
        with monkeypatch.context() as local:
            local.setattr(db._DatabaseIdentity, "check", check)
            local.setattr(db._DatabaseOwner, "try_borrow", try_borrow)
            result = call()
        return result, dict(counts)

    def insert(library, names):
        native = sqlite3.connect(library.db_path, isolation_level=None, timeout=5)
        try:
            native.executemany(
                "INSERT INTO sessions(session_id,state,state_version) VALUES(?,'CREATED',0)",
                [(name,) for name in names],
            ).close()
        finally:
            native.close()

    path = folder / "library"
    measured = {}
    library = Library(path)
    try:
        library.create_session("s0000")
        present = 1
        for total in (1, 127, 129, 255, 257, 383):
            insert(library, [f"s{index:04d}" for index in range(present, total)])
            present = total
            library.close()
            library, opened = counted(lambda: Library(path))  # constructor audit included
            listed, list_counts = counted(library.list_sessions)
            audit, audit_counts = counted(library.verify_deletion_history)
            assert len(listed) == total and audit == {"status": "READY", "code": ""}
            measured[total] = {"open": opened, "list": list_counts, "audit": audit_counts}
        # A2: at the same catalog size, 3 deletion records (H) and 2 still-present media
        # folders (pending rows, P) are added by the public deletion path.
        for sid in ("s0001", "s0002", "s0003"):
            assert library.delete_session(sid)["state"] == "DELETED_LOCAL"
        insert(library, ["t0001", "t0002", "t0003"])
        for sid in ("s0001", "s0002"):
            (library.root / "sessions" / sid).mkdir(parents=True, exist_ok=True)
        assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        assert sorted(item["session_id"] for item in library.pending_deletions()) == [
            "s0001",
            "s0002",
        ]
        listed, list_counts = counted(library.list_sessions)
        audit, audit_counts = counted(library.verify_deletion_history)
        assert len(listed) == 383 and audit == {"status": "READY", "code": ""}
        measured["383-H3-P2"] = {"list": list_counts, "audit": audit_counts}
    finally:
        library.close()
    lists = {total: measured[total]["list"] for total in measured}
    audits = {total: measured[total]["audit"] for total in measured}
    opens = {total: measured[total]["open"] for total in measured if "open" in measured[total]}
    # N01: same page count, different row count -> same counts.
    assert lists[1] == lists[127] and lists[129] == lists[255] and lists[257] == lists[383]
    assert lists["383-H3-P2"] == lists[383]
    # N02: one more (full) page adds the same constant each time.
    for key in ("identity", "R"):
        step = lists[129][key] - lists[1][key]
        assert step > 0 and lists[257][key] - lists[129][key] == step
    # N03: the steady-state audit grows neither with rows nor with history/pending rows.
    assert len({json.dumps(value, sort_keys=True) for value in audits.values()}) == 1
    # N04: the constructor's audit (visibility rebuild) does not grow with rows.
    assert len({json.dumps(value, sort_keys=True) for value in opens.values()}) == 1
    (tmp_path / "L21-R16-call-counts.json").write_text(
        json.dumps({str(key): value for key, value in measured.items()}, indent=2),
        encoding="utf8",
    )


def _r16_replaced_between_statements(tmp_path, monkeypatch):
    """L21 R16-R01 (U2P-PERF-01, no weakening): a database identity mismatch that
    appears exactly between the statements P1/P2 now batch is still refused.

    (a) list_sessions: after the page rows, before the single per-page intent statement.
    (b) verify_deletion_history: after its first fetchall, before the next statement.
    Invariant (hand): neither answers a value or READY. A foreign expected identity is
    the existing binding-corruption input (r11-foreign-identity), not an OS replacement.
    """
    from recoryn.domain import ValidationError

    folder = tmp_path / "r16-replaced"
    folder.mkdir()
    rows = []
    foreign = folder / "foreign.sqlite"
    sqlite3.connect(foreign).close()
    with Library(folder / "library") as library:
        for sid in ("a1", "a2", "a3"):
            library.create_session(sid)
        owner = library._sql_owner
        identity = owner.identity
        other = db._DatabaseIdentity.read(foreign)
        assert other.inode != identity.inode
        foreign_identity = replace(identity, inode=other.inode)
        real_intents = library._db_intents
        swapped = []
        with monkeypatch.context() as local:

            def intents(candidates, real_intents=real_intents, swapped=swapped, local=local):
                if not swapped:
                    local.setattr(owner, "identity", foreign_identity)
                    swapped.append(list(candidates))
                return real_intents(candidates)

            local.setattr(library, "_db_intents", intents)
            with pytest.raises(ValidationError) as refused:
                library.list_sessions()
        assert swapped == [["a1", "a2", "a3"]] and owner.identity is identity
        assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
        rows.append({"case": "R16-R01a", "refused": list(refused.value.args)})
        assert library.verify_deletion_history(fresh=True)["status"] == "READY"

        real_fetchall = db._CursorLoan.fetchall
        fetched = []
        with monkeypatch.context() as local:

            def fetchall(cursor, real_fetchall=real_fetchall, fetched=fetched, local=local):
                result = real_fetchall(cursor)
                if not fetched and cursor.loan.owner is owner and cursor.loan.lane == "R":
                    fetched.append(len(result))
                    local.setattr(owner, "identity", foreign_identity)
                return result

            local.setattr(db._CursorLoan, "fetchall", fetchall)
            try:
                audit = library.verify_deletion_history()
            except (ValidationError, db._LaneError) as error:
                audit = {"raised": type(error).__name__, "args": list(error.args)}
        assert fetched and owner.identity is identity
        assert audit != {"status": "READY", "code": ""}, audit
        rows.append({"case": "R16-R01b", "audit": audit})
        assert library.verify_deletion_history(fresh=True)["status"] == "READY"
        assert [value.session_id for value in library.list_sessions()] == ["a1", "a2", "a3"]
    (tmp_path / "L21-R16-replaced-between-statements.json").write_text(
        json.dumps(rows, indent=2), encoding="utf8"
    )


# --- R16 U2P-R-10: discriminating subtraces (t10 draft by a pA sub-agent, run and
# verified by pA before folding in: work/t10-integrated.py.txt, runs/t10-draft-r1-lf).

_R16T_BUSY = ("SESSION_OPERATION_IN_PROGRESS",)
_R16T_UNAVAILABLE = ("DELETION_HISTORY_UNAVAILABLE",)
_R16T_INTENT = ("Session has a deletion intent",)
_R16T_UNSAFE = ("Unsafe identifier",)
_R16T_SCHEMA = ("Unsupported library schema",)
_R16T_STATUS = ("Unsupported deletion status",)
_R16T_HAND = ("CREATED", 0)

_R16T_TABLES = (
    "SELECT session_id,generation,status FROM deleted_sessions ORDER BY session_id",
    "SELECT session_id FROM storage_visible_sessions ORDER BY session_id",
    "SELECT session_id FROM storage_pending_deletions ORDER BY session_id",
)


# --------------------------------------------------------------------------- helpers


def _r16t_shown(value):
    if isinstance(value, dict) and "sessions" in value:
        return {
            "sessions": [(s.session_id, s.state.value, s.state_version) for s in value["sessions"]],
            "next": value["next"],
        }
    if isinstance(value, list):
        return [item.to_dict() for item in value]
    return (value.session_id, value.state.value, value.state_version)


def _r16t_outcome(call):
    try:
        value = call()
    except Exception as error:  # differential oracle records the actual public error
        return ("RAISE", type(error).__name__, error.args)
    return ("RETURN", _r16t_shown(value))


def _r16t_pair(folder):
    """Two Libraries with hand state: "old" and "other" are CREATED/0, no chunks."""
    plain, library = Library(folder / "plain"), Library(folder / "library")
    for value in (plain, library):
        value.create_session("old")
        value.create_session("other")
    return plain, library


def _r16t_native(library):
    return sqlite3.connect(library.db_path, isolation_level=None, timeout=5)


def _r16t_tables(native):
    return tuple(
        tuple(tuple(row) for row in native.execute(sql).fetchall()) for sql in _R16T_TABLES
    )


def _r16t_atomic(native, statements):
    native.execute("BEGIN IMMEDIATE").close()
    try:
        for sql, parameters in statements:
            native.execute(sql, parameters).close()
        native.execute("COMMIT").close()
    except BaseException:
        if native.in_transaction:
            native.execute("ROLLBACK").close()
        raise


def _r16t_commit_deletion(native, sid, *, status="DELETE_PENDING", keep_visible=False):
    """Actual committed deletion row (not a RAM fake).

    Trigger ``storage_visible_delete`` (library.py:366-370) hides ``sid`` and records it
    pending in the same transaction. ``keep_visible`` re-shows it: an explicit corruption
    (a visible row next to its deleted row) that the trigger never produces.
    """
    statements = [
        (
            "INSERT INTO deleted_sessions(session_id,generation,status) VALUES(?,1,?)",
            (sid, status),
        )
    ]
    if keep_visible:
        statements.append(("INSERT OR IGNORE INTO storage_visible_sessions VALUES(?)", (sid,)))
    _r16t_atomic(native, statements)


def _r16t_restore_deletion(native, sid, before):
    """Undo the row AND both trigger effects, then prove all three tables are as before."""
    _r16t_atomic(
        native,
        [
            ("DELETE FROM deleted_sessions WHERE session_id=?", (sid,)),
            ("DELETE FROM storage_pending_deletions WHERE session_id=?", (sid,)),
            ("INSERT OR IGNORE INTO storage_visible_sessions VALUES(?)", (sid,)),
        ],
    )
    assert _r16t_tables(native) == before


def _r16t_reaudit(value):
    # R09-a: a refused non-page proof (like _live) invalidates the same observation.
    assert value.verify_deletion_history(fresh=True)["status"] == "READY"


def _r16t_write(tmp_path, name, rows):
    (tmp_path / ("L21-R16-" + name + ".json")).write_text(
        json.dumps(rows, indent=2, default=str), encoding="utf8"
    )


# ------------------------------------------------------------------ path 1 (1916-1917)


class _R16TAlias(str):
    """A str subclass equal to a fenced key: not ``type(...) is str``."""


def _r16_p1_invalid_ids(tmp_path, monkeypatch):
    """Target: library.py:1916-1917 (proof type gate). Kills M-P1.

    123 (R15 input) is kept for continuity, but alone it cannot discriminate: with the
    gate removed, ``123 not in fences`` still returns None at 1920-1921. ``[]`` is
    unhashable: without the gate, ``_TargetFences.__contains__`` (6205-6207) raises
    TypeError before the original public validation (identifier, _safe.py:24-25).
    """
    folder = tmp_path / "r16-p1"
    folder.mkdir()
    rows = []
    plain, library = _r16t_pair(folder)
    try:
        fences = library._sql_fenced
        fences.add("old")
        stamp = fences.version("old")
        for name in ("get_session", "chunks"):
            for label, bad in (("int", 123), ("list", [])):
                actual = _r16t_outcome(lambda name=name, bad=bad: getattr(library, name)(bad))
                reference = _r16t_outcome(lambda name=name, bad=bad: getattr(plain, name)(bad))
                assert actual == reference == ("RAISE", "ValidationError", _R16T_UNSAFE), (
                    name,
                    label,
                    actual,
                    reference,
                )
                rows.append({"call": name, "input": label, "actual": actual})
        # Optional second discriminator (pins the exact-str rule, see analysis.md):
        # the fenced Library must refuse through the original path, not answer from the
        # proof; the unfenced plain Library answers the committed hand value.
        alias = _R16TAlias("old")
        actual = _r16t_outcome(lambda: library.get_session(alias))
        reference = _r16t_outcome(lambda: plain.get_session(alias))
        assert actual == ("RAISE", "StateConflict", _R16T_BUSY)
        assert reference == ("RETURN", ("old", *_R16T_HAND))
        rows.append({"call": "get_session", "input": "str-subclass", "actual": actual})
        assert fences.version("old") == stamp
    finally:
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p1-invalid-ids", rows)


# ------------------------------------------------------------------ path 5 (1931-1932)


def _r16_p5_fence_cleared_between_cuts(tmp_path, monkeypatch):
    """Target: library.py:1931-1932 (empty targets -> None). Kills M-P5.

    A committed deletion of "old" exists. The fence disappears after the first cut, so
    attempt 0 is ``changed``; attempt 1 has no target. Original: the proof yields and the
    ordinary read (``_live`` -> ``_writer_intent``, 1559-1577, 1192-1246) refuses the
    deletion. Mutant: an empty-target proof verifies no deletion (verify=()) and returns
    CREATED/0 for a deleted session.
    """
    folder = tmp_path / "r16-p5"
    folder.mkdir()
    plain, library = _r16t_pair(folder)
    native, plain_native = _r16t_native(library), _r16t_native(plain)
    try:
        fences = library._sql_fenced
        fences.add("old")
        before, plain_before = _r16t_tables(native), _r16t_tables(plain_native)
        _r16t_commit_deletion(native, "old")
        _r16t_commit_deletion(plain_native, "old")
        real_cut = library._query_only_cut
        removed, cuts = [], []

        def clearing_cut(targets, *, page, real_cut=real_cut):
            result = real_cut(targets, page=page)
            cuts.append(targets)
            if not removed:
                removed.append(fences.discard_when("old", fences.version("old")))
            return result

        try:
            with monkeypatch.context() as local:
                local.setattr(library, "_query_only_cut", clearing_cut)
                actual = _r16t_outcome(lambda: library.get_session("old"))
            reference = _r16t_outcome(lambda: plain.get_session("old"))
        finally:
            _r16t_restore_deletion(native, "old", before)
            _r16t_restore_deletion(plain_native, "old", plain_before)
        assert removed == [True] and "old" not in fences
        assert actual == reference == ("RAISE", "StateConflict", _R16T_INTENT)
        # Secondary (structural): one changed attempt, then no further cut.
        assert cuts == [("old",), ("old",)]
        assert _r16t_outcome(lambda: library.get_session("old")) == ("RETURN", ("old", *_R16T_HAND))
    finally:
        native.close()
        plain_native.close()
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p5-fence-cleared", {"actual": actual, "cuts": [list(c) for c in cuts]})


# -------------------------------------------- path 6a (2299-2302 / 2923-2924, base 9bd44ac7)


def _r16_p6a_fence_after_query(tmp_path, monkeypatch):
    """Targets: get_session and chunks post-query proof. Kills M-P6S and M-P6C.

    The original query reads the committed CREATED/0 with no fence; a deletion then
    commits and its uncertain publication leaves a fence. The post-query proof reads the
    committed deletion and refuses. With the post-proof removed, the stale original value
    is returned. (R15 #6a returned the same CREATED/0 from both sources.)
    """
    folder = tmp_path / "r16-p6a"
    folder.mkdir()
    rows = []
    plain, library = _r16t_pair(folder)
    native, plain_native = _r16t_native(library), _r16t_native(plain)
    try:
        fences = library._sql_fenced
        for name, query in (("get_session", "_get_session_query"), ("chunks", "_chunks_query")):
            assert "old" not in fences
            before, plain_before = _r16t_tables(native), _r16t_tables(plain_native)
            real = getattr(library, query)
            returned = []

            def wrapped(sid, real=real, returned=returned):
                value = real(sid)  # the original committed read: no fence, no deletion yet
                _r16t_commit_deletion(native, sid)  # an actual deletion commits after it ...
                fences.add(sid)  # ... and its uncertain publication leaves a fence
                returned.append(_r16t_shown(value))
                return value

            try:
                with monkeypatch.context() as local:
                    local.setattr(library, query, wrapped)
                    actual = _r16t_outcome(lambda name=name: getattr(library, name)("old"))
            finally:
                _r16t_restore_deletion(native, "old", before)
            _r16t_commit_deletion(plain_native, "old")
            try:
                reference = _r16t_outcome(lambda name=name: getattr(plain, name)("old"))
            finally:
                _r16t_restore_deletion(plain_native, "old", plain_before)
            stamp = fences.version("old")
            assert len(returned) == 1 and stamp > 0
            assert actual == reference == ("RAISE", "StateConflict", _R16T_INTENT)
            rows.append({"call": name, "stale_original": returned[0], "actual": actual})
            assert fences.discard_when("old", stamp)
        assert _r16t_outcome(lambda: library.get_session("old")) == ("RETURN", ("old", *_R16T_HAND))
    finally:
        native.close()
        plain_native.close()
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p6a-fence-after-query", rows)


# ------------------------------------------------- path 7 (2491-2503, base 9bd44ac7)


def _r16_p7_page_fence_after_query(tmp_path, monkeypatch):
    """Target: sessions_page post-page proof. Kills M-P7.

    The hook runs when the original "sessions_page" section exits, i.e. after the
    original answer is final (it is assigned inside the section). It is independent of
    the PERF P1 row filter and of internal ``_require_history`` call counts.
    """
    folder = tmp_path / "r16-p7"
    folder.mkdir()
    plain, library = _r16t_pair(folder)
    native, plain_native = _r16t_native(library), _r16t_native(plain)
    try:
        fences = library._sql_fenced
        assert not fences.snapshot()
        baseline = library.sessions_page()
        before, plain_before = _r16t_tables(native), _r16t_tables(plain_native)
        real_section = library._sql_section
        fired = []

        @contextmanager
        def section(*args, real_section=real_section, **kwargs):
            with real_section(*args, **kwargs):
                yield
            if kwargs.get("purpose") == "sessions_page" and not fired:
                _r16t_commit_deletion(native, "old")
                fences.add("old")
                fired.append(fences.version("old"))

        try:
            with monkeypatch.context() as local:
                local.setattr(library, "_sql_section", section)
                raw = library.sessions_page()
        finally:
            _r16t_restore_deletion(native, "old", before)
        page = ("RETURN", _r16t_shown(raw))
        _r16t_commit_deletion(plain_native, "old")
        try:
            reference = _r16t_outcome(plain.sessions_page)
        finally:
            _r16t_restore_deletion(plain_native, "old", plain_before)
        expected = ("RETURN", {"sessions": [("other", *_R16T_HAND)], "next": None})
        assert len(fired) == 1 and fences.version("old") == fired[0]
        assert page == reference == expected
        # Same catalog: deleted_sessions/visible triggers never touch storage_catalog_meta,
        # and a native write does not bump _history_version.
        assert raw["catalog_version"] == baseline["catalog_version"]
        assert fences.discard_when("old", fired[0])
        assert _r16t_outcome(library.sessions_page) == (
            "RETURN",
            {"sessions": [("old", *_R16T_HAND), ("other", *_R16T_HAND)], "next": None},
        )
    finally:
        native.close()
        plain_native.close()
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p7-page-fence-after-query", {"page": page, "fired": fired})


# --------------------------------------------- path 8 (1967-1968, base 9bd44ac7)


def _r16t_inside_proof():
    frame = sys._getframe(1)
    while frame is not None:
        if (
            frame.f_code.co_name == "_query_only_read"
            and frame.f_globals.get("__name__") == library_module.__name__
        ):
            return True
        frame = frame.f_back
    return False


def _r16_p8_version_after_r_open(tmp_path, monkeypatch):
    """Target: the proof's own PRAGMA user_version check. Kills M-P8.

    With the default ``validate_read_version=True`` (_library_db.py:743) a fresh R loan
    validates user_version at open (_configure, _library_db.py:782-801), so a static
    user_version=2 never reaches 1967-1968 (R15 #8, TA-02). Here the version is changed
    after the proof's R loan is open and before its BEGIN (_library_db.py:647-661), so the
    proof's own read (1966) sees 2. Expected literals come from the fence-free plain
    Library in the same committed state (static user_version=2) plus hand literals.
    """
    folder = tmp_path / "r16-p8"
    folder.mkdir()
    rows = []
    plain, library = _r16t_pair(folder)
    native, plain_native = _r16t_native(library), _r16t_native(plain)
    try:
        fences = library._sql_fenced
        fences.add("old")
        stamp = fences.version("old")
        owner = library._sql_owner
        real_snapshot = owner.readonly_snapshot
        calls = {
            "get_session": (lambda v: v.get_session("old"), _R16T_UNAVAILABLE),
            "chunks": (lambda v: v.chunks("old"), _R16T_UNAVAILABLE),
            "sessions_page": (lambda v: v.sessions_page(), _R16T_SCHEMA),
        }
        for name, (call, literal) in calls.items():
            bumped = []

            @contextmanager
            def snapshot(real_snapshot=real_snapshot, bumped=bumped):
                with real_snapshot() as loan:  # R open validated user_version == 1 here
                    if not bumped and _r16t_inside_proof():
                        native.execute("PRAGMA user_version=2").close()
                        bumped.append(True)
                    yield loan

            try:
                with monkeypatch.context() as local:
                    local.setattr(owner, "readonly_snapshot", snapshot)
                    actual = _r16t_outcome(lambda call=call: call(library))
            finally:
                native.execute("PRAGMA user_version=1").close()
            plain_native.execute("PRAGMA user_version=2").close()
            try:
                reference = _r16t_outcome(lambda call=call: call(plain))
            finally:
                plain_native.execute("PRAGMA user_version=1").close()
            assert bumped == [True], name
            assert actual == reference == ("RAISE", "ValidationError", literal), (
                name,
                actual,
                reference,
            )
            assert fences.version("old") == stamp
            rows.append({"call": name, "actual": actual, "plain": reference})
            if name != "sessions_page":
                _r16t_reaudit(library)
                _r16t_reaudit(plain)
    finally:
        native.close()
        plain_native.close()
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p8-version-after-r-open", rows)


# ------------------------------------- path 10 (status checks 2035-2038 / 2070-2072)


def _r16_p10_deletion_status_restored(tmp_path, monkeypatch):
    """Full restoration of deleted/visible/pending rows (TA-03), observed publicly.

    10a: trigger-hidden corrupt status row -> non-page proof and _live agree.
    10b: explicit corruption keeps "old" visible -> R09-b page row validation is reached.
    After each case the three tables equal the pre-injection snapshot, and finally the
    public page lists both sessions and pending_deletions() is empty.
    """
    folder = tmp_path / "r16-p10"
    folder.mkdir()
    rows = {}
    plain, library = _r16t_pair(folder)
    native, plain_native = _r16t_native(library), _r16t_native(plain)
    try:
        fences = library._sql_fenced
        fences.add("old")
        stamp = fences.version("old")
        for keep_visible, label in ((False, "10a"), (True, "10b")):
            results = {}
            sides = (("library", library, native), ("plain", plain, plain_native))
            for key, value, connection in sides:
                before = _r16t_tables(connection)
                _r16t_commit_deletion(connection, "old", status="R16", keep_visible=keep_visible)
                try:
                    if keep_visible:
                        results[key] = (_r16t_outcome(value.sessions_page),)
                    else:
                        results[key] = (
                            _r16t_outcome(lambda value=value: value.get_session("old")),
                            _r16t_outcome(lambda value=value: value.chunks("old")),
                        )
                finally:
                    _r16t_restore_deletion(connection, "old", before)
                if not keep_visible:
                    _r16t_reaudit(value)
            expected = (
                (("RAISE", "ValidationError", _R16T_STATUS),)
                if keep_visible
                else (("RAISE", "ValidationError", _R16T_UNAVAILABLE),) * 2
            )
            assert results["library"] == results["plain"] == expected, (label, results)
            rows[label] = results
        assert fences.version("old") == stamp
        assert fences.discard_when("old", stamp)
        listed = _r16t_outcome(library.sessions_page)
        assert listed == (
            "RETURN",
            {"sessions": [("old", *_R16T_HAND), ("other", *_R16T_HAND)], "next": None},
        )
        assert library.pending_deletions() == []
    finally:
        native.close()
        plain_native.close()
        plain.close()
        library.close()
    _r16t_write(tmp_path, "p10-deletion-status-restored", rows)


# --- R17 U2P-R-11: combined journal x database states (fix-r17 drafts/r11, pA sub-agent).
#
# J = journal-directory fact at query time, D = committed database fact.
# Grid J x D = 4 x 4 = 16. R16 already owns the single states J=none x D{none, corrupt,
# uv2} and J=tmp x D=none (case-space R09, r7 D / r8 E probes), so 12 states remain;
# x 4 public reads = 48 rows, each on its own fresh plain/fenced Library pair, plus 4
# fail-closed rows (race_tmp x D{none, uv2} x page/list) = 52.
# The five pB r8 E combined states are tmp_corrupt, tmp_uv2, corrupt_uv2, touch and
# touch_corrupt; the other seven complete the grid (gone = deletion-journal removed,
# i.e. the OSError branch of the same proof block).

_R17_J = ("none", "tmp", "touch", "gone")
_R17_D = ("none", "corrupt", "uv2", "corrupt_uv2")
_R17_R16_SINGLE = {("none", "none"), ("none", "corrupt"), ("none", "uv2"), ("tmp", "none")}
_R17_STATES = tuple((j, d) for j in _R17_J for d in _R17_D if (j, d) not in _R17_R16_SINGLE)
_R17_READS = {
    "get_session": lambda value: value.get_session("old"),
    "chunks": lambda value: value.chunks("old"),
    "sessions_page": lambda value: value.sessions_page(),
    "list_sessions": lambda value: value.list_sessions(),
}


def _r17_outcome(call):
    """``_r16t_outcome`` plus a list of Sessions (list_sessions), which it cannot draw."""
    try:
        value = call()
    except Exception as error:  # differential oracle records the actual public error
        return ("RAISE", type(error).__name__, error.args)
    if isinstance(value, list) and value and hasattr(value[0], "state_version"):
        return ("RETURN", [(s.session_id, s.state.value, s.state_version) for s in value])
    return ("RETURN", _r16t_shown(value))


def _r17_state_name(j, d):
    return "_".join(part for part in (j, d) if part != "none")


def _r17_hand(j, d, read):
    """Hand literals from the fence-free program order (not from product constants).

    page/list: ``_check_version`` (library.py:2444) precedes ``_require_history`` (2445),
    so any D with user_version 2 is "Unsupported library schema"; otherwise a changed,
    tmp-named or missing journal fails ``_require_history`` (HISTORY_UNAVAILABLE).
    get/chunks: ``_live`` -> ``_writer_intent`` maps every version, journal or row failure
    to HISTORY_UNAVAILABLE (1559-1577, 1192-1246); only a bare touch reads the hand value.
    """
    if read in ("sessions_page", "list_sessions"):
        return ("RAISE", "ValidationError", _R16T_SCHEMA if "uv2" in d else _R16T_UNAVAILABLE)
    if (j, d) == ("touch", "none"):
        return ("RETURN", ("old", *_R16T_HAND) if read == "get_session" else [])
    return ("RAISE", "ValidationError", _R16T_UNAVAILABLE)


def _r17_apply(value, native, j, d):
    journal = value.root / "deletion-journal"
    if "corrupt" in d:
        _r16t_commit_deletion(native, "old", status="R17")
    if "uv2" in d:
        native.execute("PRAGMA user_version=2").close()
    if j == "tmp":
        (journal / ".tmp-r17probe").write_bytes(b"{}")
    elif j == "touch":
        marker = journal / ".tmp-r17touch"
        marker.write_bytes(b"{}")
        marker.unlink()
    elif j == "gone":
        journal.rmdir()  # empty: no deletion was ever published in this fresh Library


def _r17_undo(value, native, j, d, before):
    journal = value.root / "deletion-journal"
    if "uv2" in d:
        native.execute("PRAGMA user_version=1").close()
    if j == "tmp":
        (journal / ".tmp-r17probe").unlink(missing_ok=True)
    elif j == "gone":
        journal.mkdir(exist_ok=True)
    if "corrupt" in d:
        _r16t_restore_deletion(native, "old", before)
    assert _r16t_tables(native) == before


def _r17_r11_combined_states(tmp_path, monkeypatch):
    """U2P-R-11: page/list/get/chunks equal the fence-free plain Library in every
    combined state, and the fenced stamp never changes (oracle: plain differential +
    hand literal). R16 failed the page/list rows of tmp_uv2 (pB r8 E) and, by the same
    proof order, tmp_corrupt_uv2, gone_uv2, gone_corrupt_uv2 and race_tmp_uv2."""
    rows, bad = [], []
    for j, d in _R17_STATES:
        for read, call in _R17_READS.items():
            case = f"R17-R11-{_r17_state_name(j, d)}-{read}"
            folder = tmp_path / "r17-r11" / case
            folder.mkdir(parents=True)
            plain, library = _r16t_pair(folder)
            native, plain_native = _r16t_native(library), _r16t_native(plain)
            sides = ((plain, plain_native), (library, native))
            befores = [_r16t_tables(connection) for _, connection in sides]
            try:
                fences = library._sql_fenced
                fences.add("old")
                stamp = fences.version("old")
                for value, connection in sides:
                    _r17_apply(value, connection, j, d)
                reference = _r17_outcome(lambda call=call, value=plain: call(value))
                actual = _r17_outcome(lambda call=call, value=library: call(value))
                after = fences.version("old")
            finally:
                try:
                    for (value, connection), before in zip(sides, befores, strict=True):
                        _r17_undo(value, connection, j, d, before)
                finally:
                    native.close()
                    plain_native.close()
                    plain.close()
                    library.close()
            hand = _r17_hand(j, d, read)
            row = {
                "case": case,
                "plain": reference,
                "fenced": actual,
                "hand": hand,
                "stamp": stamp,
                "after": after,
            }
            rows.append(row)
            if not (actual == reference == hand and after == stamp > 0):
                bad.append(row)
    # Fail-closed rows (deferred error stays load-bearing): a ".tmp-" name appears between
    # the root-held _require_history (which passes) and the proof's off-root listing, as a
    # concurrent publication would. BASE's negative hint refuses the page; the fence-free
    # page never lists names, so its value is evidence only and the oracle is the hand
    # literal. With user_version 2 the fence-free order (schema first) applies again.
    for d in ("none", "uv2"):
        for read in ("sessions_page", "list_sessions"):
            case = f"R17-R11-{_r17_state_name('race_tmp', d)}-{read}"
            folder = tmp_path / "r17-r11" / case
            folder.mkdir(parents=True)
            plain, library = _r16t_pair(folder)
            native, plain_native = _r16t_native(library), _r16t_native(plain)
            real_listing, listed = library._list_journal, []

            def listing(stamp, real_listing=real_listing, listed=listed):
                names, settled = real_listing(stamp)
                if sys._getframe(1).f_code.co_name == "_query_only_read":
                    listed.append(True)
                    names = names | {".tmp-r17race"}
                return names, settled

            try:
                fences = library._sql_fenced
                fences.add("old")
                stamp = fences.version("old")
                for connection in (native, plain_native):
                    if d == "uv2":
                        connection.execute("PRAGMA user_version=2").close()
                reference = _r17_outcome(lambda read=read, value=plain: _R17_READS[read](value))
                with monkeypatch.context() as local:
                    local.setattr(library, "_list_journal", listing)
                    actual = _r17_outcome(lambda read=read, value=library: _R17_READS[read](value))
                after = fences.version("old")
            finally:
                try:
                    for connection in (native, plain_native):
                        connection.execute("PRAGMA user_version=1").close()
                finally:
                    native.close()
                    plain_native.close()
                    plain.close()
                    library.close()
            hand = ("RAISE", "ValidationError", _R16T_SCHEMA if d == "uv2" else _R16T_UNAVAILABLE)
            row = {
                "case": case,
                "plain": reference,
                "fenced": actual,
                "hand": hand,
                "stamp": stamp,
                "after": after,
                "listed": len(listed),
            }
            rows.append(row)
            parity = actual == reference if d == "uv2" else True
            if not (parity and actual == hand and after == stamp > 0 and listed):
                bad.append(row)
    (tmp_path / "L21-R17-r11-combined-states.json").write_text(
        json.dumps(rows, indent=2, default=str), encoding="utf8"
    )
    assert len(rows) == len({row["case"] for row in rows}) == 52
    assert bad == [], bad


# --------------------------------------------------------------------------- M05


class _R16TDrained:
    """A stopped controller: genuinely drained ACK tuple, not live (pB r7 probe shape)."""

    def capture_control_state(self):
        return ("run-r16-m05", True, True, True)

    def is_live(self):
        return False


class _R16TPeer:
    """Holds one real lock in another thread until released (barrier; no sleep oracle)."""

    def __init__(self, lock, name):
        self.lock = lock
        self.held, self.release, self.done = threading.Event(), threading.Event(), threading.Event()
        self.thread = threading.Thread(target=self._run, name=name, daemon=True)

    def _run(self):
        with self.lock:
            self.held.set()
            self.release.wait(5)  # cleanup bound only, never a positive oracle
        self.done.set()

    def start(self):
        self.thread.start()
        assert self.held.wait(5)

    def stop(self):
        self.release.set()
        self.thread.join(5)
        assert not self.thread.is_alive()


def _r16t_controlled(path):
    library = Library(path)
    library.create_session("rec")
    library.transition("rec", SessionState.RECORDING, 0)
    controller = _R16TDrained()
    registration = library.register_capture_controller("rec", controller)
    context = library.capture_control("rec", controller, registration)
    return library, controller, registration, context


def _r16t_wait_hook(waits, peers):
    def wait(delay):
        waits.append((sys._getframe(1).f_code.co_name, delay))
        for peer in peers:  # only a retry reaches here; it then sees no contention
            peer.stop()

    return wait


def _r16t_session_lock(library, sid):
    with library._mutex:
        return library._session_locks.setdefault(sid, threading.RLock())


def _r16_m05_recover_session(tmp_path, monkeypatch):
    """M05-B: public recover_session(capture_control) through the real _sql_section.

    Injection at _session_operation's own section (library.py:2613), after its fence
    check (2603) and inside the capture scope: an explicit new fence plus a real root
    holder. _sql_section (5927-5947) computes retry_contention=False for the capture
    scope; the single attempt fails its try-root (1739) and refuses at once. Under M05 the
    attempt retries through _entry_wait (1785), the root becomes free and recovery
    succeeds. Independent of R07 (non-query-only section).
    """
    library, controller, registration, context = _r16t_controlled(tmp_path / "r16-m05-recover")
    peers, waits, flags, fired = [], [], [], []
    real_section = library._sql_section
    real_target = library._reconcile_entry_target

    @contextmanager
    def section(*args, real_section=real_section, **kwargs):
        if (
            not fired
            and kwargs.get("purpose") == "_session_operation"
            and getattr(library._capture_scopes, "current", None) is context
        ):
            library._sql_fenced.add("rec")  # explicit negative-stamp injection
            fired.append(library._sql_fenced.version("rec"))
            peer = _R16TPeer(library._mutex, "r16-m05-root")
            peers.append(peer)
            peer.start()
        with real_section(*args, **kwargs):
            yield

    def target(session_id, *, real_target=real_target, **kwargs):  # observation only
        flags.append(kwargs.get("retry_contention"))
        return real_target(session_id, **kwargs)

    try:
        with monkeypatch.context() as local:
            local.setattr(library, "_sql_section", section)
            local.setattr(library, "_reconcile_entry_target", target)
            local.setattr(library_module, "_entry_wait", _r16t_wait_hook(waits, peers))
            refused = _r16t_outcome(lambda: library.recover_session("rec", capture_control=context))
        for peer in peers:
            peer.stop()
        assert refused == ("RAISE", "StateConflict", _R16T_BUSY)
        assert waits == []  # one capture attempt, no contention retry
        assert len(fired) == 1 and library._sql_fenced.version("rec") == fired[0]
        session = library.get_session("rec")  # fence kept; committed value unchanged
        assert (session.state.value, session.state_version) == ("RECORDING", 1)
        # Positive control: the same call without contention keeps R11 behaviour.
        result = library.recover_session("rec", capture_control=context)
        assert result["previous_state"] == "RECORDING"
        assert library._sql_fenced.version("rec") == 0
    finally:
        for peer in peers:
            peer.release.set()
            peer.thread.join(5)
        library.close()
    _r16t_write(
        tmp_path,
        "m05-recover-session",
        {"refused": refused, "waits": waits, "retry_flags_observed": flags, "fence": fired},
    )


def _r16_m05_capture_scope_reads(tmp_path, monkeypatch):
    """M05-A: capture-scoped get_session/chunks (R07 path) with real S contention.

    Requires R07 (5930): the query-only section reconciles inside a capture scope with
    retry_contention=False. A peer holds the session lock; the single attempt fails its
    try-S (1840) and refuses. The positive control (no contention) must repair the fence
    and answer like R11, which also kills a revert of R07 (M-R07).
    """
    library, controller, registration, context = _r16t_controlled(tmp_path / "r16-m05-scope")
    rows, all_peers = [], []
    try:
        lock = _r16t_session_lock(library, "rec")
        expected = {"get_session": ("RETURN", ("rec", "RECORDING", 1)), "chunks": ("RETURN", [])}
        for name in ("get_session", "chunks"):
            peers, waits = [], []
            with library._capture_scope("rec", context):
                library._sql_fenced.add("rec")
                stamp = library._sql_fenced.version("rec")
                peer = _R16TPeer(lock, "r16-m05-S-" + name)
                peers.append(peer)
                all_peers.append(peer)
                peer.start()
                with monkeypatch.context() as local:
                    local.setattr(library_module, "_entry_wait", _r16t_wait_hook(waits, peers))
                    refused = _r16t_outcome(lambda name=name: getattr(library, name)("rec"))
                peer.stop()
                assert refused == ("RAISE", "StateConflict", _R16T_BUSY), (name, refused, waits)
                assert waits == [] and library._sql_fenced.version("rec") == stamp
                repaired = _r16t_outcome(lambda name=name: getattr(library, name)("rec"))
                assert repaired == expected[name]
                assert library._sql_fenced.version("rec") == 0
            rows.append({"call": name, "refused": refused, "waits": waits, "repaired": repaired})
    finally:
        for peer in all_peers:
            peer.release.set()
            peer.thread.join(5)
        library.close()
    _r16t_write(tmp_path, "m05-capture-scope-reads", rows)


def _r16_m05_sql_capture_reads(tmp_path, monkeypatch):
    """M05-C (optional): the sql_capture conjunct, via the private registration binding.

    ``_capture_registration`` (6085) only sets ``_sql_capture.value``; the reconcile then
    builds its context from the registered drained controller (1807-1826). Kills M05 and
    M05b (sql_capture conjunct dropped); M05-A/B cannot see M05b.
    """
    library, controller, registration, context = _r16t_controlled(tmp_path / "r16-m05-sqlcap")
    peers, waits = [], []
    try:
        lock = _r16t_session_lock(library, "rec")
        with library._capture_registration(controller, registration, object()):
            library._sql_fenced.add("rec")
            stamp = library._sql_fenced.version("rec")
            peer = _R16TPeer(lock, "r16-m05-S-sqlcap")
            peers.append(peer)
            peer.start()
            with monkeypatch.context() as local:
                local.setattr(library_module, "_entry_wait", _r16t_wait_hook(waits, peers))
                refused = _r16t_outcome(lambda: library.get_session("rec"))
            peer.stop()
            assert refused == ("RAISE", "StateConflict", _R16T_BUSY)
            assert waits == [] and library._sql_fenced.version("rec") == stamp
            repaired = _r16t_outcome(lambda: library.get_session("rec"))
            assert repaired == ("RETURN", ("rec", "RECORDING", 1))
            assert library._sql_fenced.version("rec") == 0
    finally:
        for peer in peers:
            peer.release.set()
            peer.thread.join(5)
        library.close()
    _r16t_write(tmp_path, "m05-sql-capture-reads", {"refused": refused, "waits": waits})


# --- R17 (U2P-R-12): idle R readers are reused, reconfigured and revalidated ----------
#
# Case space: fix-r17/case-space.md (RP-A..F, N). Hand oracles: a fresh R loan costs
# entry identity 1 + _open 2 (before/after connect); every loan-level statement or fetch
# adds one _check. A reused reader costs the entry check only, then the same _check per
# use. F01/N01 compare against the same owner with _READ_POOL_LIMIT = 0 (the R16 path).


def _r17_each_reader(patch, owner, prepare):
    """R17: an R loan's connection is opened (_open) or an idle reader is reused
    (_reuse_reader). An injection into "the R connection of a loan" covers both."""
    real_open, real_reuse = owner._open, owner._reuse_reader

    def opened(lane):
        connection = real_open(lane)
        return prepare(connection) if lane == "R" else connection

    def reused(connection):
        return prepare(real_reuse(connection))

    patch.setattr(owner, "_open", opened)
    patch.setattr(owner, "_reuse_reader", reused)


def _r17_db(folder):
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "db.sqlite"
    prepare = sqlite3.connect(path)
    try:
        prepare.execute("PRAGMA journal_mode=WAL").close()
        prepare.execute("PRAGMA user_version=1").close()
        prepare.execute("CREATE TABLE counter(n INTEGER)").close()
        prepare.execute("INSERT INTO counter VALUES(7)").close()
        prepare.commit()
    finally:
        prepare.close()
    return path


def _r17_owner(folder, **options):
    path = _r17_db(folder)
    return path, db._DatabaseOwner(db._coordinator_for(path), **options)


@contextmanager
def _r17_counting(monkeypatch, factory=None):
    counts = {"connect": 0, "identity": 0, "configure": 0}
    original_connect = sqlite3.connect
    original_check = db._DatabaseIdentity.check
    original_configure = db._DatabaseOwner._configure

    def connect(*args, **kwargs):
        counts["connect"] += 1
        if factory is not None and kwargs.get("uri"):
            kwargs["factory"] = factory
        return original_connect(*args, **kwargs)

    def check(identity):
        counts["identity"] += 1
        return original_check(identity)

    def configure(owner, connection, *, readonly):
        counts["configure"] += 1
        return original_configure(owner, connection, readonly=readonly)

    with monkeypatch.context() as local:
        local.setattr(db.sqlite3, "connect", connect)
        local.setattr(db._DatabaseIdentity, "check", check)
        local.setattr(db._DatabaseOwner, "_configure", configure)
        yield counts


def _r17_read(owner):
    with owner.borrow("R") as loan:
        assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
        return loan.slot.connection


def _r17_closed(connection):
    try:
        connection.execute("SELECT 1").close()
    except sqlite3.ProgrammingError:
        return True
    return False


def _r17_faulty(state):
    class Connection(sqlite3.Connection):
        def rollback(self):
            if state.get("rollback", 0):
                state["rollback"] -= 1
                raise OSError("R17 rollback fault")
            super().rollback()

        def close(self):
            super().close()
            if state.get("close", 0):
                state["close"] -= 1
                raise OSError("R17 close fault")

    return Connection


def _r17_a01(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "a01")
    try:
        loans, seen = [], []
        with _r17_counting(monkeypatch) as counts:
            for _ in range(3):
                before = dict(counts)
                seen.append(_r17_read(owner))
                loans.append({key: counts[key] - before[key] for key in counts})
        # fresh: entry 1 + _open 2 + execute 1 + fetchone 1; reused: entry 1 + 2.
        assert loans == [
            {"connect": 1, "identity": 5, "configure": 1},
            {"connect": 0, "identity": 3, "configure": 1},
            {"connect": 0, "identity": 3, "configure": 1},
        ]
        assert seen[0] is seen[1] is seen[2] and owner._idle_readers == [seen[0]]
    finally:
        owner.close()
    assert _r17_closed(seen[0])
    return {"loans": loans}


def _r17_a02(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "a02")
    try:
        with _r17_counting(monkeypatch) as counts:
            with owner.borrow("R") as parent:
                first = parent.slot.connection
                with owner.readonly_snapshot() as child:
                    second = child.slot.connection
                    assert child.execute("SELECT n FROM counter").fetchone() == (7,)
            assert second is not first and counts["connect"] == 2
            assert {id(c) for c in owner._idle_readers} == {id(first), id(second)}
            with owner.borrow("R") as parent, owner.readonly_snapshot() as child:
                pair = {id(parent.slot.connection), id(child.slot.connection)}
            assert pair == {id(first), id(second)} and counts["connect"] == 2
    finally:
        owner.close()
    return {"connects": 2}


def _r17_a03(tmp_path, monkeypatch):
    # Product shape: the legacy connection keeps the WAL open, so four first opens do
    # not race its initialization (busy_timeout 0), with or without the pool.
    path = _r17_db(tmp_path / "a03")
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
    held, errors = [], []
    barrier = threading.Barrier(4)

    def read():
        try:
            with owner.borrow("R") as loan:
                held.append(loan.slot.connection)
                barrier.wait(5)
                assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
                barrier.wait(5)
        except BaseException as error:  # reported below
            errors.append(error)

    try:
        workers = [threading.Thread(target=read) for _ in range(4)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(10)
        assert not errors and len({id(c) for c in held}) == 4
        idle = list(owner._idle_readers)
        assert len(idle) == 2  # _READ_POOL_LIMIT
        closed = [c for c in held if all(c is not kept for kept in idle)]
        assert len(closed) == 2 and all(_r17_closed(c) for c in closed)
        assert not any(_r17_closed(c) for c in idle)
    finally:
        owner.close()
    return {"held": 4, "idle": 2, "closed": 2}


def _r17_a04(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "a04")
    seen = []
    try:
        worker = threading.Thread(target=lambda: seen.append(_r17_read(owner)))
        worker.start()
        worker.join(10)
        assert len(seen) == 1
        assert _r17_read(owner) is seen[0]  # another thread's reader, reused here
    finally:
        owner.close()
    return {"reused_across_threads": True}


def _r17_b01(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "b01")
    try:
        _r17_read(owner)
        with pytest.raises(RuntimeError, match="^R17 body$"):
            with owner.borrow("R") as loan:
                used = loan.slot.connection
                assert loan.execute("SELECT n FROM counter").fetchone() == (7,)
                raise RuntimeError("R17 body")
        assert owner._idle_readers == [] and _r17_closed(used)
        assert owner._active == 0 and not owner.failed_readers
    finally:
        owner.close()
    return {"retained_after_body_error": False}


def _r17_b02(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "b02")
    fault = OSError("R17 cursor close fault")

    class Cursor:
        def __init__(self, real):
            self.real = real

        def close(self):
            self.real.close()
            raise fault

    try:
        _r17_read(owner)
        with pytest.raises(OSError) as raised:
            with owner.borrow("R") as loan:
                used = loan.slot.connection
                cursor = loan.execute("SELECT n FROM counter")
                cursor.cursor = Cursor(cursor.cursor)  # left open: release closes it
        assert raised.value is fault
        assert owner._idle_readers == [] and _r17_closed(used)
    finally:
        owner.close()
    return {"retained_after_cleanup_error": False}


def _r17_b03(tmp_path, monkeypatch):
    state = {}
    path, owner = _r17_owner(tmp_path / "b03")
    try:
        with _r17_counting(monkeypatch, factory=_r17_faulty(state)):
            with owner.borrow("R") as loan:
                loan.execute("BEGIN").close()
                assert loan.execute("SELECT n FROM counter").fetchall() == [(7,)]
                assert loan.in_transaction
                kept = loan.slot.connection
            assert owner._idle_readers == [kept] and not kept.in_transaction
            state["rollback"] = 1
            with pytest.raises(OSError, match="^R17 rollback fault$"):
                with owner.borrow("R") as loan:
                    assert loan.slot.connection is kept
                    loan.execute("BEGIN").close()
                    loan.execute("SELECT n FROM counter").fetchall()
            assert owner._idle_readers == [] and _r17_closed(kept)
    finally:
        owner.close()
    return {"clean_rollback_retained": True, "failed_rollback_retained": False}


def _r17_b04(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "b04")
    try:
        with owner.borrow("R") as loan:
            used = loan.slot.connection
            owner.mark_closing()
        assert owner._idle_readers == [] and _r17_closed(used)
    finally:
        owner.close()
    assert owner.state == "CLOSED"
    return {"retained_while_closing": False}


def _r17_c01(tmp_path, monkeypatch):
    """(a) a loan that ran a setting statement is not kept; (b) a setting changed behind
    the module (raw slot handle, no statement through the loan) is rewritten on reuse."""
    path, owner = _r17_owner(tmp_path / "c01")
    settings = ("PRAGMA busy_timeout=5000", "PRAGMA query_only=OFF", "PRAGMA foreign_keys=OFF")
    names = ("busy_timeout", "query_only", "foreign_keys")
    try:
        with owner.borrow("R") as loan:
            for sql in settings:
                loan.execute(sql).close()
            dropped = loan.slot.connection
        assert owner._idle_readers == [] and _r17_closed(dropped)
        with owner.borrow("R") as loan:
            for sql in settings:
                loan.slot.connection.execute(sql).close()  # not through the loan
            polluted = loan.slot.connection
        assert owner._idle_readers == [polluted]
        with owner.borrow("R") as loan:
            assert loan.slot.connection is polluted
            values = [loan.execute("PRAGMA " + name).fetchone()[0] for name in names]
        assert values == [0, 1, 1]
    finally:
        owner.close()
    return {"statement_loan_kept": False, "after_reuse": values}


def _r17_c02(tmp_path, monkeypatch):
    path = _r17_db(tmp_path / "c02")
    native = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    native.row_factory = sqlite3.Row
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=native)
    kinds = []
    try:
        with owner.borrow("R") as loan:
            kinds.append(type(loan.execute("SELECT n FROM counter").fetchone()).__name__)
            loan.slot.connection.row_factory = None  # changed through the raw handle
            kept = loan.slot.connection
        with owner.borrow("R") as loan:
            assert loan.slot.connection is kept
            kinds.append(type(loan.execute("SELECT n FROM counter").fetchone()).__name__)
        native.row_factory = None
        with owner.borrow("R") as loan:
            assert loan.slot.connection is kept
            kinds.append(type(loan.execute("SELECT n FROM counter").fetchone()).__name__)
    finally:
        owner.close()
    assert kinds == ["Row", "Row", "tuple"]
    return {"row_types": kinds}


def _r17_c03(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "c03")
    traced = []
    try:
        kept = _r17_read(owner)  # idle before any trace exists
        owner.trace_callback = traced.append
        assert _r17_read(owner) is kept
        owner.trace_callback = None
        assert _r17_read(owner) is kept
    finally:
        owner.close()
    assert traced == ["SELECT n FROM counter"]
    return {"traced": traced}


def _r17_c04(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "c04")

    def deny(action, first, second, database, source):
        return sqlite3.SQLITE_DENY if first == "counter" else sqlite3.SQLITE_OK

    try:
        with owner.borrow("R") as loan:
            loan.set_authorizer(deny)
            kept = loan.slot.connection
        assert owner._idle_readers == [kept]
        assert _r17_read(owner) is kept  # would raise "not authorized" if kept
    finally:
        owner.close()
    return {"authorizer_cleared": True}


def _r17_d01(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "d01")
    reference = None
    native = sqlite3.connect(path, isolation_level=None)
    try:
        kept = _r17_read(owner)
        native.execute("PRAGMA user_version=2").close()
        with pytest.raises(db._LaneError) as reused:
            owner.try_borrow("R")
        reference = db._DatabaseOwner(owner.coordinator)
        with pytest.raises(db._LaneError) as opened:
            reference.try_borrow("R")
        assert reused.value.args == opened.value.args == ("DATABASE_VERSION_INVALID",)
        assert owner._idle_readers == [] and _r17_closed(kept) and owner._active == 0
        native.execute("PRAGMA user_version=1").close()
        with _r17_counting(monkeypatch) as counts:
            assert _r17_read(owner) is not kept
        assert counts["connect"] == 1
    finally:
        native.close()
        owner.close()
        if reference is not None:
            reference.close()
    return {"literal": list(reused.value.args)}


def _r17_d02(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "d02")
    foreign = tmp_path / "d02-foreign.sqlite"
    sqlite3.connect(foreign).close()
    configured = []
    try:
        kept = _r17_read(owner)
        other = db._DatabaseIdentity.read(foreign)
        real_configure = owner._configure

        def configure(connection, *, readonly):
            configured.append(connection)
            return real_configure(connection, readonly=readonly)

        with monkeypatch.context() as local:
            local.setattr(owner, "identity", replace(owner.identity, inode=other.inode))
            local.setattr(owner, "_configure", configure)
            with pytest.raises(db._LaneError) as replaced:
                owner.try_borrow("R")
        assert replaced.value.args == ("DATABASE_REPLACED",)
        assert configured == [] and owner._idle_readers == [kept] and owner._active == 0
        assert _r17_read(owner) is kept
    finally:
        owner.close()
    return {"statements_before_refusal": 0}


def _r17_d03_setup(path):
    library = Library(path)
    for sid in ("old", "s2", "gone"):
        library.create_session(sid)
        library.transition(sid, SessionState.RECORDING, 0)
    library.delete_session("gone")
    assert library._sql_owner._idle_readers  # the reuse path is what is checked below
    return library


def _r17_d03(tmp_path, monkeypatch):
    """pB r8 G with a warm reader pool: every identity check is still load-bearing."""
    operations = {
        "list_plain": (False, lambda library: library.list_sessions()),
        "list_fenced": (True, lambda library: library.list_sessions()),
        "get_fenced": (True, lambda library: library.get_session("old")),
        "chunks_fenced": (True, lambda library: library.chunks("old")),
        "audit_plain": (False, lambda library: library.verify_deletion_history(fresh=True)),
    }
    real = db._DatabaseIdentity.check

    def failing(limit, counter):
        def check(identity):
            counter[0] += 1
            if limit is not None and counter[0] >= limit:
                raise db._LaneError("DATABASE_REPLACED")
            real(identity)

        return check

    def outcome(call):
        try:
            return ("value", call())
        except Exception as error:  # every failure is a refusal here
            return ("raise", type(error).__name__, error.args)

    totals = {}
    for name, (fenced, operation) in operations.items():
        counter = [0]
        library = _r17_d03_setup(tmp_path / f"d03-{name}-clean")
        try:
            if fenced:
                library._sql_fenced.add("old")
            with monkeypatch.context() as local:
                local.setattr(db._DatabaseIdentity, "check", failing(None, counter))
                clean = outcome(lambda op=operation, lib=library: op(lib))
        finally:
            library.close()
        assert clean[0] == "value", (name, clean)
        total = counter[0]
        assert total > 0
        for k in range(1, total + 1):
            counter = [0]
            library = _r17_d03_setup(tmp_path / f"d03-{name}-{k}")
            try:
                if fenced:
                    library._sql_fenced.add("old")
                with monkeypatch.context() as local:
                    local.setattr(db._DatabaseIdentity, "check", failing(k, counter))
                    result = outcome(lambda op=operation, lib=library: op(lib))
            finally:
                library.close()
            refused = result[0] == "raise" or (
                isinstance(result[1], dict) and result[1].get("status") == "UNAVAILABLE"
            )
            assert refused, (name, k, result)
        totals[name] = total
    return {"checks": totals}


def _r17_e01(tmp_path, monkeypatch):
    path, owner = _r17_owner(tmp_path / "e01")
    with owner.borrow("R") as parent, owner.readonly_snapshot() as child:
        pair = (parent.slot.connection, child.slot.connection)
    assert len(owner._idle_readers) == 2
    owner.close()
    assert owner.state == "CLOSED" and owner._idle_readers == []
    assert all(_r17_closed(connection) for connection in pair)
    return {"closed_idle": 2}


def _r17_e02(tmp_path, monkeypatch):
    state = {}
    path, owner = _r17_owner(tmp_path / "e02")
    with _r17_counting(monkeypatch, factory=_r17_faulty(state)):
        kept = _r17_read(owner)
    state["close"] = 1
    with pytest.raises(OSError, match="^R17 close fault$"):
        owner.close()
    assert owner.state == "CLOSING" and owner.failed_readers == [kept]
    owner.close()
    assert owner.state == "CLOSED" and owner.failed_readers == []
    return {"first_close": "OSError", "second_close": "CLOSED"}


def _r17_e03(tmp_path, monkeypatch):
    state = {}
    path, owner = _r17_owner(tmp_path / "e03")
    native = sqlite3.connect(path, isolation_level=None)
    try:
        with _r17_counting(monkeypatch, factory=_r17_faulty(state)):
            kept = _r17_read(owner)
        native.execute("PRAGMA user_version=2").close()
        state["close"] = 1
        with pytest.raises(db._LaneError) as failed:
            owner.try_borrow("R")
        assert failed.value.args == ("DATABASE_VERSION_INVALID",)
        assert failed.value.__notes__ == ["secondary SQL cleanup error: OSError"]
        assert owner._idle_readers == [] and owner.failed_readers == [kept]
        assert owner._active == 0
        native.execute("PRAGMA user_version=1").close()
    finally:
        native.close()
        owner.close()
    assert owner.state == "CLOSED" and owner.failed_readers == []
    return {"reuse_failure": "DATABASE_VERSION_INVALID", "debt": "failed_readers"}


def _r17_g05(tmp_path, monkeypatch, label, indexes, limit, counts=None):
    """Run G05 traces in-process against the hand model; return outcomes and raw rows."""
    from tests.property import test_pending_deletion_case_space as g05

    template = g05.build_template(tmp_path / f"{label}-template" / "library", finalized=False)
    baseline = g05.originals(template)
    results = {}
    with monkeypatch.context() as local:
        local.setattr(library_module, "remove_tree", g05.blocker(library_module.remove_tree))
        local.setattr(db._DatabaseOwner, "_READ_POOL_LIMIT", limit)
        for index in indexes:
            trace = g05.TRACE_IDS[index]
            root = g05.clone(template, tmp_path / label / trace / "library")
            g05.LOCKED.add(str(root))
            run = g05.Run(root, Library(root))
            outcomes, steps = [], []
            try:
                g05.check(run, baseline)
                for command in g05.TRACES[index]:
                    before = dict(counts) if counts is not None else None
                    expected = g05.step(run.model, command)
                    actual = g05.observe(run, command)
                    assert actual == expected, (trace, command, actual, expected)
                    g05.check(run, baseline)
                    outcomes.append(actual)
                    if counts is not None:
                        steps.append({key: counts[key] - before[key] for key in counts})
            finally:
                g05.unlock(root)
                path = run.library.db_path
                run.library.close()
            raw = sqlite3.connect(path)
            try:
                rows = [
                    [list(row) for row in raw.execute(sql).fetchall()]
                    for sql in (
                        "SELECT session_id,state,state_version,generation FROM sessions"
                        " ORDER BY session_id",
                        "SELECT session_id,generation,status FROM deleted_sessions"
                        " ORDER BY session_id",
                    )
                ]
            finally:
                raw.close()
            results[trace] = {"outcomes": outcomes, "rows": rows, "steps": steps}
    return results


def _r17_f01(tmp_path, monkeypatch):
    """Same commands with the pool (default limit) and without it (limit 0, the R16
    path): both agree with the hand model, and the committed rows are identical."""
    from tests.property import test_pending_deletion_case_space as g05

    depth2 = [i for i, seq in enumerate(g05.TRACES) if len(seq) == 2][::7]
    depth3 = [i for i, seq in enumerate(g05.TRACES) if len(seq) == 3][::49]
    indexes = depth2 + depth3
    pooled = _r17_g05(tmp_path, monkeypatch, "f01-pool", indexes, 2)
    fresh = _r17_g05(tmp_path, monkeypatch, "f01-fresh", indexes, 0)
    assert len(indexes) == 14 and pooled == fresh
    return {"traces": sorted(pooled), "equal": True}


def _r17_n01(tmp_path, monkeypatch):
    """Per trace step: R borrows, R opens, connects and identity checks.

    Hand structure, per step and independent of how many reads a step needs:
    every open costs exactly two identity checks inside _open (before/after connect);
    without the pool (limit 0, the R16 path) every R borrow opens; with the pool a
    step other than "reopen" (a new Library) opens no R connection (one reader at a
    time in this single-threaded trace, so the warm pool serves it). Totals are only
    compared by direction: the read count per step may differ between the two runs
    (deletion-history receipt refresh is time based), the per-step structure may not.
    """
    from tests.property import test_pending_deletion_case_space as g05

    traces = [
        g05.TRACES.index(("delete", "reopen", "unlock", "retry")),
        g05.TRACES.index(("recover", "finalize", "export", "delete")),
    ]
    measured = {}
    for limit in (2, 0):
        counts = {
            "connect": 0,
            "identity": 0,
            "identity_in_open": 0,
            "open": 0,
            "open_r": 0,
            "borrow_r": 0,
        }
        inside = threading.local()
        original_connect = sqlite3.connect
        original_check = db._DatabaseIdentity.check
        original_open = db._DatabaseOwner._open
        original_try = db._DatabaseOwner.try_borrow

        def connect(*args, counts=counts, original_connect=original_connect, **kwargs):
            counts["connect"] += 1
            return original_connect(*args, **kwargs)

        def check(identity, counts=counts, inside=inside, original_check=original_check):
            counts["identity"] += 1
            if getattr(inside, "open", False):
                counts["identity_in_open"] += 1
            return original_check(identity)

        def opened(owner, lane, counts=counts, inside=inside, original_open=original_open):
            counts["open"] += 1
            counts["open_r"] += lane == "R"
            inside.open = True
            try:
                return original_open(owner, lane)
            finally:
                inside.open = False

        def try_borrow(owner, lane, *args, counts=counts, original_try=original_try, **kwargs):
            counts["borrow_r"] += lane == "R"
            return original_try(owner, lane, *args, **kwargs)

        with monkeypatch.context() as local:
            local.setattr(db.sqlite3, "connect", connect)
            local.setattr(db._DatabaseIdentity, "check", check)
            local.setattr(db._DatabaseOwner, "_open", opened)
            local.setattr(db._DatabaseOwner, "try_borrow", try_borrow)
            measured[limit] = _r17_g05(tmp_path, monkeypatch, f"n01-{limit}", traces, limit, counts)
    rows = {}
    for trace in measured[2]:
        pooled, fresh = measured[2][trace], measured[0][trace]
        assert pooled["outcomes"] == fresh["outcomes"] and pooled["rows"] == fresh["rows"]
        commands = g05.TRACES[g05.TRACE_IDS.index(trace)]
        for command, on, off in zip(commands, pooled["steps"], fresh["steps"], strict=True):
            for step in (on, off):
                assert step["identity_in_open"] == 2 * step["open"], (trace, command, step)
            assert off["borrow_r"] > 0 and off["open_r"] == off["borrow_r"], (trace, off)
            if command != "reopen":
                assert on["borrow_r"] > 0 and on["open_r"] == 0, (trace, command, on)
        total = {
            name: {key: sum(step[key] for step in run["steps"]) for key in counts}
            for name, run in (("pool", pooled), ("fresh", fresh))
        }
        assert total["pool"]["connect"] < total["fresh"]["connect"]
        assert total["pool"]["identity"] < total["fresh"]["identity"]
        rows[trace] = {"total": total, "pool": pooled["steps"], "fresh": fresh["steps"]}
    return rows


def _r17_g01(tmp_path, monkeypatch):
    """A materialized R read is checked once by the borrow that serves it (reused
    reader: entry 1; fresh: entry 1 + _open 2). Hand counts, not product numbers."""
    path, owner = _r17_owner(tmp_path / "g01")
    view = db._SQLAccess(owner, lambda operation: operation())
    try:
        reads = []
        with _r17_counting(monkeypatch) as counts:
            for _ in range(3):
                before = dict(counts)
                assert view.execute("SELECT n FROM counter").fetchall() == [(7,)]
                reads.append({key: counts[key] - before[key] for key in counts})
        assert reads == [
            {"connect": 1, "identity": 3, "configure": 1},
            {"connect": 0, "identity": 1, "configure": 1},
            {"connect": 0, "identity": 1, "configure": 1},
        ]
    finally:
        owner.close()
    return {"reads": reads}


def _r17_g02(tmp_path, monkeypatch):
    """Only the R read view's own borrow-then-statement is covered: a loan borrowed by
    anyone else carries no cover, so its first use checks; a read nested in a used loan
    is covered by the checks its borrow just made (entry 1 + the outer loan's 1)."""
    path, owner = _r17_owner(tmp_path / "g02")
    view = db._SQLAccess(owner, lambda operation: operation())
    rows = {}
    try:
        _r17_read(owner)  # warm: the reads below reuse one reader
        with _r17_counting(monkeypatch) as counts:
            with owner.borrow("R") as outer:
                assert not outer.acquired_checked
                before = counts["identity"]
                assert outer.in_transaction is False  # a first use: checked
                rows["first_use"] = counts["identity"] - before
                before = counts["identity"]
                assert view.execute("SELECT n FROM counter").fetchall() == [(7,)]
                rows["nested_read"] = counts["identity"] - before
                assert not outer.acquired_checked  # the cover was consumed, not left
    finally:
        owner.close()
    assert rows == {"first_use": 1, "nested_read": 2}
    return rows


def _r17_h01(tmp_path, monkeypatch):
    """R17 identity check vs the R16 rule (re-read: check_path, resolve, stat, compare
    the whole identity), on a standalone file that can be replaced (no open owner)."""
    import _winapi
    import os

    def r16_rule(identity):
        if identity != db._DatabaseIdentity.read(identity.path):
            raise db._LaneError("DATABASE_REPLACED")

    def outcome(call):
        try:
            call()
        except Exception as error:  # compared by type and args
            return (type(error).__name__, error.args[:1])
        return ("PASS", ())

    def fresh(folder):
        folder.mkdir(parents=True)
        target = folder / "db" / "library.db"
        target.parent.mkdir()
        target.write_bytes(b"one")
        return target, db._DatabaseIdentity.read(target)

    states = {}
    target, identity = fresh(tmp_path / "h01-same")
    states["unchanged"] = identity
    target, identity = fresh(tmp_path / "h01-file")
    replacement = target.with_name("next.db")
    replacement.write_bytes(b"two")
    os.replace(replacement, target)
    states["file-replaced"] = identity
    target, identity = fresh(tmp_path / "h01-dir")
    os.rename(target.parent, target.parent.with_name("moved"))
    target.parent.mkdir()
    target.write_bytes(b"one")
    states["directory-replaced"] = identity
    target, identity = fresh(tmp_path / "h01-junction")
    moved = target.parent.with_name("moved")
    os.rename(target.parent, moved)
    _winapi.CreateJunction(str(moved), str(target.parent))  # same file through a link
    states["junction-to-same-file"] = identity
    target, identity = fresh(tmp_path / "h01-missing")
    target.unlink()
    states["missing"] = identity
    links = ("ValidationError", ("Links and reparse points are not supported",))
    r16_hand = {
        "unchanged": ("PASS", ()),
        "file-replaced": ("_LaneError", ("DATABASE_REPLACED",)),
        "directory-replaced": ("_LaneError", ("DATABASE_REPLACED",)),
        "junction-to-same-file": links,
        "missing": ("FileNotFoundError", ()),
    }
    # FIX-R19 (fix-r19/case-space.md 8.3): the per-use check is one lstat of the file, so
    # an ancestor redirected to this same file is no replacement there; it is refused
    # where a path is bound to a handle (read() at owner creation, _open: R19-ID03).
    hand = {**r16_hand, "junction-to-same-file": ("PASS", ())}
    rows = {}
    for name, identity in states.items():
        actual = outcome(identity.check)
        reference = outcome(lambda identity=identity: r16_rule(identity))
        if name == "missing":  # errno/winerror args differ by call; the type is the fact
            actual, reference = (actual[0], ()), (reference[0], ())
        assert actual == hand[name], (name, actual)
        assert reference == r16_hand[name], (name, reference)
        rows[name] = actual[0]
    bound = states["junction-to-same-file"]
    assert outcome(lambda: db._DatabaseIdentity.read(bound.path)) == links  # binding refuses
    rows["junction-to-same-file@read"] = links[0]
    return rows


def _r17_marker_db(folder):
    path = _r17_db(folder)
    native = sqlite3.connect(path, isolation_level=None)
    try:
        native.execute("CREATE TABLE marker(v INTEGER)").close()
        native.execute("INSERT INTO marker VALUES(1)").close()
        native.execute("INSERT INTO counter VALUES(8),(9)").close()
    finally:
        native.close()
    return path


def _r17_b05(tmp_path, monkeypatch):
    """SR17-02/03: a raw handle given out (ContentStore/JobStore shape: _raw(), a read
    transaction, a cursor still open at release) never makes its reader idle; the next
    loan reads the writer's newer commit and the given-out handle is closed (R16 parity)."""
    rows = {}
    for shape in ("transaction", "plain"):
        path = _r17_marker_db(tmp_path / f"b05-{shape}")
        owner = db._DatabaseOwner(db._coordinator_for(path))
        writer = sqlite3.connect(path, isolation_level=None)
        pinned = []
        try:
            with owner.borrow("R") as loan:
                raw = loan._raw()  # the ContentStore/JobStore read path
                if shape == "transaction":
                    with loan.transaction():
                        cursor = raw.execute("SELECT n FROM counter ORDER BY n")
                        assert cursor.fetchone() == (7,)
                        pinned.append(cursor)
                else:
                    cursor = raw.execute("SELECT n FROM counter ORDER BY n")
                    assert cursor.fetchone() == (7,)
                    pinned.append(cursor)
            assert owner._idle_readers == [] and _r17_closed(raw)
            writer.execute("UPDATE marker SET v=2").close()
            with owner.borrow("R") as loan:
                seen = loan.execute("SELECT v FROM marker").fetchone()[0]
            assert seen == 2
            rows[shape] = seen
        finally:
            pinned.clear()
            writer.close()
            owner.close()
    return rows


def _r17_b06(tmp_path, monkeypatch):
    """SR17-02/03 at the store boundary: ContentStore and JobStore reads hand their R
    connection to store code (raw), so those readers are never kept; a Library read
    through its own read view is kept. Hand facts on each owner's idle list."""
    library = Library(tmp_path / "b06")
    content, jobs = ContentStore(library), JobStore(library.db_path)
    try:
        library.create_session("c")
        job = jobs.create("STT", "r17-b06")
        assert content.list_revisions("c") == []
        assert jobs.get(job.job_id).kind == "STT"
        facts = {
            "content_idle": len(content._sql_owner._idle_readers),
            "jobs_idle": len(jobs._sql_owner._idle_readers),
        }
        assert library.get_session("c").state_version == 0
        facts["library_idle"] = len(library._sql_owner._idle_readers)
    finally:
        content.close()
        jobs.close()
        library.close()
    assert facts["content_idle"] == facts["jobs_idle"] == 0 and facts["library_idle"] >= 1
    return facts


def _r17_c05(tmp_path, monkeypatch):
    """SR17-04: statements that can leave connection state behind make the loan's reader
    unreusable, through a loan or through a read view; the next loan has defaults."""
    path, owner = _r17_owner(tmp_path / "c05")
    view = db._SQLAccess(owner, lambda operation: operation())
    try:
        with owner.borrow("R") as loan:
            loan.execute("PRAGMA reverse_unordered_selects=1").close()
            loan.execute("PRAGMA case_sensitive_like=1").close()
            loan.execute("ATTACH DATABASE ':memory:' AS aux").close()
            first = loan.slot.connection
        assert owner._idle_readers == [] and _r17_closed(first)
        view.execute("PRAGMA case_sensitive_like(1)")  # call form, sent to R as a read
        assert owner._idle_readers == []
        # U2P-R-15: EXPLAIN PRAGMA x=v sets x even on a read-only, query_only reader, so no
        # EXPLAIN loan is kept, whether run on a loan or through a read view.
        with owner.borrow("R") as loan:
            loan.execute("EXPLAIN PRAGMA case_sensitive_like=1").close()
            explained = loan.slot.connection
        assert owner._idle_readers == [] and _r17_closed(explained)
        view.execute("EXPLAIN PRAGMA reverse_unordered_selects=1")
        assert owner._idle_readers == []
        view.execute("EXPLAIN QUERY PLAN SELECT 1")
        assert owner._idle_readers == []
        view.execute("SELECT 1")  # positive control: a plain read is kept
        assert len(owner._idle_readers) == 1
        with owner.borrow("R") as loan:
            facts = {
                "reverse": loan.execute("PRAGMA reverse_unordered_selects").fetchone()[0],
                "like_a_A": loan.execute("SELECT 'a' LIKE 'A'").fetchone()[0],
                "databases": [row[1] for row in loan.execute("PRAGMA database_list")],
            }
        assert facts == {"reverse": 0, "like_a_A": 1, "databases": ["main"]}
    finally:
        owner.close()
    classified = {sql: db._plain_read(sql) for sql in _R18_PLAIN_READ}
    assert classified == _R18_PLAIN_READ
    facts["plain_read"] = classified
    return facts


# U2P-R-15 hand table (fix-r18/case-space.md 7.1): which statements may leave a reader idle.
_R18_PLAIN_READ = {
    "SELECT 1": True,
    "  with a AS (SELECT 1) SELECT * FROM a": True,
    "VALUES(1)": True,
    "BEGIN": True,
    "COMMIT": True,
    "ROLLBACK": True,
    "END": True,
    "PRAGMA user_version": True,
    "PRAGMA case_sensitive_like=1": False,
    "PRAGMA case_sensitive_like(1)": False,
    "EXPLAIN SELECT 1": False,
    "explain query plan SELECT 1": False,
    "EXPLAIN PRAGMA case_sensitive_like=1": False,
    "ATTACH DATABASE ':memory:' AS aux": False,
    "-- c\nSELECT 1": False,
}


def _r17_e04(tmp_path, monkeypatch):
    """SR17-01: with idle readers present, a normal close still checkpoints and removes
    the WAL (as without the pool): the main file alone holds every committed row."""
    import shutil

    path = _r17_db(tmp_path / "e04")
    legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
    owner = db._DatabaseOwner(db._coordinator_for(path), legacy=legacy)
    legacy.execute("INSERT INTO counter VALUES(8)").close()
    with owner.borrow("R"), owner.readonly_snapshot() as child:
        assert child.execute("SELECT count(*) FROM counter").fetchone() == (2,)
    assert len(owner._idle_readers) == 2
    owner.close()
    wal = path.with_name(path.name + "-wal")
    copy = tmp_path / "e04-main-only.sqlite"
    shutil.copyfile(path, copy)
    main_only = sqlite3.connect(copy)
    try:
        rows = main_only.execute("SELECT count(*) FROM counter").fetchone()[0]
    finally:
        main_only.close()
    library = Library(tmp_path / "e04-library")
    try:
        library.create_session("s1")
        library.create_session("s2")
        assert len(library.list_sessions()) == 2 and library._sql_owner._idle_readers
    finally:
        library.close()
    library_wal = library.db_path.with_name(library.db_path.name + "-wal")
    assert not wal.exists() and rows == 2 and not library_wal.exists()
    return {"owner_wal": False, "main_only_rows": rows, "library_wal": False}


def _r17_g03(tmp_path, monkeypatch):
    """SR17-05: a view bound to a loan (M, or an explicit R loan) runs caller code between
    borrow and its first statement, so that statement is checked: a replacement seen
    after the borrow is refused (the acquisition cover is only for the R read view)."""
    foreign = tmp_path / "g03-foreign.sqlite"
    sqlite3.connect(foreign).close()
    other = db._DatabaseIdentity.read(foreign)
    rows = {}
    for lane in ("M", "R"):
        path = _r17_db(tmp_path / f"g03-{lane}")
        queue = db._coordinator_for(path)
        legacy = sqlite3.connect(path, check_same_thread=False, isolation_level=None)
        owner = db._DatabaseOwner(queue, legacy=legacy)
        request = queue.request("management") if lane == "M" else None
        if request is not None:
            queue.acquire(request)
        try:
            with owner.borrow(lane, request) as loan:
                assert not loan.acquired_checked
                view = db._SQLAccess(owner, lambda operation: operation(), loan=loan)
                with monkeypatch.context() as local:
                    local.setattr(owner, "identity", replace(owner.identity, inode=other.inode))
                    with pytest.raises(db._LaneError) as refused:
                        view.execute("SELECT n FROM counter")
            rows[lane] = list(refused.value.args)
        finally:
            if request is not None:
                queue.finish(request)
            owner.close()
    assert rows == {"M": ["DATABASE_REPLACED"], "R": ["DATABASE_REPLACED"]}
    return rows


R17_RP_ROWS = {
    "A01": _r17_a01,
    "A02": _r17_a02,
    "A03": _r17_a03,
    "A04": _r17_a04,
    "B01": _r17_b01,
    "B02": _r17_b02,
    "B03": _r17_b03,
    "B04": _r17_b04,
    "B05": _r17_b05,
    "B06": _r17_b06,
    "C01": _r17_c01,
    "C02": _r17_c02,
    "C03": _r17_c03,
    "C04": _r17_c04,
    "C05": _r17_c05,
    "D01": _r17_d01,
    "D02": _r17_d02,
    "D03": _r17_d03,
    "E01": _r17_e01,
    "E02": _r17_e02,
    "E03": _r17_e03,
    "E04": _r17_e04,
    "F01": _r17_f01,
    "G01": _r17_g01,
    "G02": _r17_g02,
    "G03": _r17_g03,
    "H01": _r17_h01,
    "N01": _r17_n01,
}
R17_RP_IDS = tuple(f"G04-HU2-R17-RP-{key}" for key in R17_RP_ROWS)


@pytest.mark.parametrize("case", tuple(R17_RP_ROWS), ids=R17_RP_IDS)
def test_library_db_reader_reuse(case, tmp_path, monkeypatch):
    """U2P-R-12: idle R reader reuse (fix-r17/case-space.md RP rows)."""
    record = R17_RP_ROWS[case](tmp_path, monkeypatch)
    (tmp_path / f"R17-RP-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True), encoding="utf8"
    )


# --- FIX-R19: the 3.11 depth-4 cost (fix-r19/case-space.md section 8) -----------------------


def _r19_settled(library):
    """Age the journal directory's mtime past the settle window, then let one writer look
    publish a settled index, so the rows below measure the steady state (hand: 2.5 s)."""
    import os
    import time

    journal = library.root / "deletion-journal"
    old = time.time_ns() - 10_000_000_000
    os.utime(journal, ns=(old, old))
    library._writer_intent("s")
    library._writer_intent("s")
    return journal


@contextmanager
def _r19_walks(monkeypatch, target):
    """Counts whole-path walks (check_path) of one path, wherever they come from."""
    from recoryn.storage import _safe

    seen = []
    real = _safe.check_path

    def counting(path):
        if Path(path) == Path(target):
            seen.append(1)
        return real(path)

    with monkeypatch.context() as patch:
        patch.setattr(_safe, "check_path", counting)
        patch.setattr(library_module, "check_path", counting)
        patch.setattr(db, "check_path", counting)
        yield seen


def _r19_outcome(call):
    try:
        call()
    except Exception as error:  # compared by type and first argument
        return (type(error).__name__, error.args[:1])
    return ("PASS", ())


def _r19_id01(tmp_path, monkeypatch):
    """R19-ID01: a per-use identity check is one lstat of the database file itself."""
    import os

    path = _r17_db(tmp_path / "id01")
    identity = db._DatabaseIdentity.read(path)
    calls = {"lstat": [], "stat": []}
    real_lstat, real_stat = os.lstat, os.stat

    def lstat(target, *args, **kwargs):
        calls["lstat"].append(os.fspath(target))
        return real_lstat(target, *args, **kwargs)

    def stat(target, *args, **kwargs):
        calls["stat"].append(os.fspath(target))
        return real_stat(target, *args, **kwargs)

    with _r19_walks(monkeypatch, identity.path) as walks, monkeypatch.context() as patch:
        patch.setattr(os, "lstat", lstat)
        patch.setattr(os, "stat", stat)
        identity.check()
        observed = {"lstat": list(calls["lstat"]), "stat": list(calls["stat"]), "walks": len(walks)}
    assert observed == {"lstat": [str(identity.path)], "stat": [], "walks": 0}
    return observed


def _r19_id02(tmp_path, monkeypatch):
    """R19-ID02: the final component keeps check_path's rules (a hard link added later)."""
    import os

    from recoryn.storage._safe import check_path

    path = _r17_db(tmp_path / "id02")
    identity = db._DatabaseIdentity.read(path)
    os.link(path, path.with_name("second-name.sqlite"))
    expected = _r19_outcome(lambda: check_path(path))
    actual = _r19_outcome(identity.check)
    hand = ("ValidationError", ("Hard-linked files are not supported",))
    assert actual == expected == hand
    return {"check": actual[0], "check_path": expected[0]}


def _r19_id03(tmp_path, monkeypatch):
    """R19-ID03: binding keeps the whole-path walk. A test owner without legacy: (a) an
    ancestor junction to the same file is refused by _open (empty pool); (b) while a reader
    is open, the ancestor cannot be renamed at all (the pin behind U2P-R-17, measured)."""
    import _winapi
    import os

    folder = tmp_path / "id03" / "db"
    path, owner = _r17_owner(folder)
    try:
        with owner.borrow("R") as loan:
            assert loan.execute("SELECT n FROM counter").fetchall() == [(7,)]
        assert len(owner._idle_readers) == 1
        pinned = _r19_outcome(lambda: os.rename(folder, folder.with_name("moved-open")))
        with owner.borrow("R") as loan:  # the idle reader, its file unchanged
            assert loan.execute("SELECT n FROM counter").fetchall() == [(7,)]
    finally:
        owner.close()
    assert owner._idle_readers == []
    moved = folder.with_name("moved")
    os.rename(folder, moved)
    _winapi.CreateJunction(str(moved), str(folder))  # the same file through a link
    cold = db._DatabaseOwner(db._coordinator_for(moved / "db.sqlite"))
    cold.identity = replace(cold.identity, path=path)  # the identity bound before the swap

    def attempt():
        with cold.borrow("R") as loan:
            loan.execute("SELECT 1").close()

    try:
        refused = _r19_outcome(attempt)
    finally:
        cold.close()
    rows = {"pinned_rename": pinned[0], "cold_open": refused}
    assert rows == {
        "pinned_rename": "PermissionError",
        "cold_open": ("ValidationError", ("Links and reparse points are not supported",)),
    }
    return {"pinned_rename": pinned[0], "cold_open": refused[0]}


def _r19_e1(tmp_path, monkeypatch):
    """R19-E1: one listing walks the journal directory once by safe_path, plus once for
    its re-stamp when the stamp may have settled (R18: one more, a repeated check_path)."""
    import os
    import time

    counts = {}
    with Library(tmp_path / "e1") as library:
        journal = library.root / "deletion-journal"
        for state in ("recent", "settled"):
            if state == "settled":
                old = time.time_ns() - 10_000_000_000
                os.utime(journal, ns=(old, old))
            stamp = library._journal_stamp()
            with _r19_walks(monkeypatch, journal) as walks:
                library._list_journal(stamp)
                counts[state] = len(walks)
    assert counts == {"recent": 1, "settled": 2}
    return counts


def _r19_w1(tmp_path, monkeypatch):
    """R19-W1: one _writer_intent pair walks the journal path once (the second look
    re-stamps the same directory) and leaves no revisit mark behind."""
    with Library(tmp_path / "w1") as library:
        library.create_session("s")
        journal = _r19_settled(library)
        with _r19_walks(monkeypatch, journal) as walks:
            assert library._writer_intent("s") is False
            count = len(walks)
        assert getattr(library._writer_revisit, "on", False) is False
    assert count == 1
    return {"walks": count}


def _r19_w2(tmp_path, monkeypatch):
    """R19-W2: a publication started between the two looks is still seen by the second."""
    with Library(tmp_path / "w2") as library:
        library.create_session("s")
        journal = _r19_settled(library)
        real_target = library._writer_target
        looks = []
        residue = journal / ".tmp-r19-w2"

        def target(sid):
            looks.append(getattr(library._writer_revisit, "on", False))
            result = real_target(sid)
            if len(looks) == 1:
                residue.write_bytes(b"{")  # between the looks (the DB row read follows)
            return result

        try:
            with monkeypatch.context() as patch:
                patch.setattr(library, "_writer_target", target)
                outcome = _r19_outcome(lambda: library._writer_intent("s"))
        finally:
            residue.unlink()
    assert looks == [False, True]
    assert outcome == ("ValidationError", ("Incomplete deletion intent",))
    return {"looks": looks, "outcome": outcome[0]}


R19_ROWS = {
    "ID01": _r19_id01,
    "ID02": _r19_id02,
    "ID03": _r19_id03,
    "E1": _r19_e1,
    "W1": _r19_w1,
    "W2": _r19_w2,
}
R19_IDS = tuple(f"G04-HU2-R19-{key}" for key in R19_ROWS)


@pytest.mark.parametrize("case", tuple(R19_ROWS), ids=R19_IDS)
def test_library_db_path_check_cost(case, tmp_path, monkeypatch):
    """FIX-R19: the per-use path checks behind the 3.11 depth-4 time (case-space 8.3)."""
    record = R19_ROWS[case](tmp_path, monkeypatch)
    (tmp_path / f"R19-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True), encoding="utf8"
    )


# --- FIX-R20: management preflight reuse (decision-r20 2_P, fix-r20/case-space.md 9) --------


def _r20_library(tmp_path, *, settled=True):
    import os
    import time

    library = Library(tmp_path / "lib")
    library.create_session("s")
    journal = library.root / "deletion-journal"
    if settled:
        old = time.time_ns() - 10_000_000_000
        os.utime(journal, ns=(old, old))
        # A changed stamp invalidates the authority (_observe_history_stamp); verify the
        # history again, as a restarted Library would, before measuring.
        assert library.verify_deletion_history(fresh=True)["status"] != "UNAVAILABLE"
    return library, journal


def _r20_health(library, monkeypatch, *, during=None):
    """One non-capture management health read: (outcome, prefetches, body reads, lists)."""
    counts = {"prefetch": 0, "read": 0, "list": 0}
    real_prefetch, real_read = library._journal_prefetch, library._read_journal
    real_list, real_check = library._list_journal, library._check_version

    def prefetch(*args, **kwargs):
        counts["prefetch"] += 1
        return real_prefetch(*args, **kwargs)

    def read():
        counts["read"] += 1
        return real_read()

    def listing(stamp):
        counts["list"] += 1
        return real_list(stamp)

    def check_version():
        if during is not None:
            during()
        return real_check()

    result = {}
    with monkeypatch.context() as patch:
        patch.setattr(library, "_journal_prefetch", prefetch)
        patch.setattr(library, "_read_journal", read)
        patch.setattr(library, "_list_journal", listing)
        patch.setattr(library, "_check_version", check_version)
        outcome = _r19_outcome(lambda: result.setdefault("value", library._health_input("s")))
    return outcome, counts, result.get("value")


def _r20_case(tmp_path, monkeypatch, stale=None, *, settled=True, during=None):
    with _r20_library(tmp_path, settled=settled)[0] as library:
        first = _r20_health(library, monkeypatch)
        if stale is not None:
            stale(library)
        second = _r20_health(library, monkeypatch, during=during)
        return first, second


def _r20_fresh(first):
    assert first[0] == ("PASS", ()) and first[1] == {"prefetch": 1, "read": 1, "list": 2}


def _r20_p1(tmp_path, monkeypatch):
    """P1: the verified index is current: no preflight, no body read, same answer."""
    first, second = _r20_case(tmp_path, monkeypatch)
    _r20_fresh(first)
    assert second[0] == ("PASS", ()) and second[1] == {"prefetch": 0, "read": 0, "list": 0}
    assert second[2] == first[2]
    return {"first": first[1], "second": second[1]}


def _r20_full_again(first, second):
    _r20_fresh(first)
    assert second[0] == ("PASS", ()) and second[1] == {"prefetch": 1, "read": 1, "list": 2}
    return {"first": first[1], "second": second[1]}


def _r20_p2(tmp_path, monkeypatch):
    """P2: the journal directory's stamp changed (an entry change, a replaced or
    redirected directory all change (dev, ino, mtime)): the full preflight runs again;
    the changed stamp also invalidated the authority, so the answer is refused."""
    import os

    def bump(library):
        stamp = library._journal_stamp()
        os.utime(library.root / "deletion-journal", ns=(stamp[2] - 10**9, stamp[2] - 10**9))
        assert library._journal_stamp() != stamp

    first, second = _r20_case(tmp_path, monkeypatch, bump)
    _r20_fresh(first)
    assert second[0] == ("StateConflict", ("DELETION_HISTORY_UNAVAILABLE",))
    assert second[1] == {"prefetch": 1, "read": 1, "list": 2}
    return {"first": first[1], "second": second[1]}


def _r20_p3(tmp_path, monkeypatch):
    """P3: a new history generation: full preflight again."""

    def advance(library):
        with library._mutex:
            library._history_version += 1

    return _r20_full_again(*_r20_case(tmp_path, monkeypatch, advance))


def _r20_p4(tmp_path, monkeypatch):
    """P4: the first observation was not settled (fresh mtime): full preflight again."""
    first, second = _r20_case(tmp_path, monkeypatch, settled=False)
    assert first[0] == ("PASS", ()) and first[1]["prefetch"] == 1
    assert second[0] == ("PASS", ()) and second[1]["prefetch"] == 1 and second[1]["read"] == 1
    return {"first": first[1], "second": second[1]}


def _r20_p5(tmp_path, monkeypatch):
    """P5: another observation was published since (a real index refresh): full again."""

    def refresh(library):
        with library._mutex:
            library._refresh_intent_index()

    return _r20_full_again(*_r20_case(tmp_path, monkeypatch, refresh))


def _r20_p6(tmp_path, monkeypatch):
    """P6: the index object was replaced (same contents, another object): full again."""

    def replace_index(library):
        with library._mutex:
            library._intent_journal = dict(library._intent_journal)

    return _r20_full_again(*_r20_case(tmp_path, monkeypatch, replace_index))


def _r20_p7(tmp_path, monkeypatch):
    """P7: the index is replaced between the reuse decision and the authority decision
    (stamp and authority unchanged): the reused index fails closed, as a refused fresh
    observation does; the next call verifies in full."""
    holder = {}

    def replace_once():
        library = holder["library"]
        if not holder.get("done"):
            holder["done"] = True
            library._intent_journal = dict(library._intent_journal)

    with _r20_library(tmp_path)[0] as library:
        holder["library"] = library
        first = _r20_health(library, monkeypatch)
        second = _r20_health(library, monkeypatch, during=replace_once)
        third = _r20_health(library, monkeypatch)
    _r20_fresh(first)
    assert second[0] == ("StateConflict", ("DELETION_HISTORY_UNAVAILABLE",))
    assert second[1] == {"prefetch": 0, "read": 0, "list": 0}
    assert third[0] == ("PASS", ()) and third[1] == {"prefetch": 1, "read": 1, "list": 2}
    return {"second": second[0][0], "third": third[1]}


def _r20_p8(tmp_path, monkeypatch):
    """P8: the reused index disagrees with the authority for this session: fail closed,
    the same comparison a fresh observation gets."""

    def disagree(library):
        with library._mutex:
            library._intent_journal["s"] = 99  # same object: still the verified index

    first, second = _r20_case(tmp_path, monkeypatch, disagree)
    _r20_fresh(first)
    assert second[0] == ("StateConflict", ("DELETION_HISTORY_UNAVAILABLE",))
    assert second[1] == {"prefetch": 0, "read": 0, "list": 0}
    return {"second": second[0][0]}


def _r20_p9(tmp_path, monkeypatch):
    """P9 (U2P-R-20, FIX-R22): the fresh observation that becomes the memo lost its body
    read to a transient OSError (journal None, accepted): the next call must not reuse it
    but verify in full and recover."""
    with _r20_library(tmp_path)[0] as library:
        real_read = library._read_journal
        failed = []

        def read_once():
            if not failed:
                failed.append(1)
                raise OSError("transient journal read")
            return real_read()

        with monkeypatch.context() as patch:
            patch.setattr(library, "_read_journal", read_once)
            first = _r20_health(library, monkeypatch)
        second = _r20_health(library, monkeypatch)
    assert failed == [1]
    assert first[0] == ("StateConflict", ("DELETION_HISTORY_UNAVAILABLE",))
    assert first[1] == {"prefetch": 1, "read": 1, "list": 1}  # the 2nd listing is skipped
    assert second[0] == ("PASS", ()) and second[1] == {"prefetch": 1, "read": 1, "list": 2}
    return {"first": first[1], "second": second[1]}


def _r20_p10(tmp_path, monkeypatch):
    """P10 (U2P-R-20, FIX-R22): the reuse decision's own stamp stat fails once: no reuse
    and no unclassified OSError; the full preflight runs and answers."""
    import sys

    with _r20_library(tmp_path)[0] as library:
        first = _r20_health(library, monkeypatch)
        real_stamp = library._journal_stamp
        hits = []

        def stamp():
            if not hits and sys._getframe(1).f_code.co_name == "_verified_health_index":
                hits.append(1)
                raise OSError("transient stamp stat")
            return real_stamp()

        with monkeypatch.context() as patch:
            patch.setattr(library, "_journal_stamp", stamp)
            second = _r20_health(library, monkeypatch)
    _r20_fresh(first)
    assert hits == [1]
    assert second[0] == ("PASS", ()) and second[1] == {"prefetch": 1, "read": 1, "list": 2}
    return {"first": first[1], "second": second[1]}


R20_ROWS = {
    "P1": _r20_p1,
    "P2": _r20_p2,
    "P3": _r20_p3,
    "P4": _r20_p4,
    "P5": _r20_p5,
    "P6": _r20_p6,
    "P7": _r20_p7,
    "P8": _r20_p8,
    "P9": _r20_p9,
    "P10": _r20_p10,
}
R20_IDS = tuple(f"G04-HU2-R20-{key}" for key in R20_ROWS)


@pytest.mark.parametrize("case", tuple(R20_ROWS), ids=R20_IDS)
def test_management_preflight_reuse(case, tmp_path, monkeypatch):
    """FIX-R20: a verified current index is reused; a stale or replaced one is re-read."""
    record = R20_ROWS[case](tmp_path, monkeypatch)
    (tmp_path / f"R20-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True), encoding="utf8"
    )


# --- FIX-R23 (U2P-R-23): a committed registration is published, never reported failed ---
# Sealed case-space build/g04-f3-hold-u2-implementation/fix-r23/case-space.md section 3.
# JUMP models an exhausted 5 s budget; HOLDER takes the real root for a short RAM section.


def _u23_holder(library, hold, events):
    """Hold the real root mutex for ``hold`` seconds in another thread (ready on return)."""
    import time

    held = threading.Event()

    def run():
        library._mutex.acquire()
        try:
            events["held_at"] = time.monotonic()
            held.set()
            time.sleep(hold)
        finally:
            library._mutex.release()

    thread = threading.Thread(target=run, name="u23-holder", daemon=True)
    thread.start()
    assert held.wait(5), "the holder must own root before the registration continues"
    events["holder"] = thread


def _u23_rig(library, monkeypatch, *, point, hold):
    """POST: right after the native COMMIT returned (before root is taken back).
    PRE: at the registration's first catalog SELECT (before any COMMIT)."""
    import time

    real, jump, armed, events = time.monotonic, [0.0], [True], {}
    monkeypatch.setattr(library_module, "_registration_clock", lambda: real() + jump[0])

    def registering():
        bound = getattr(library._sql_bounds, "current", None)
        return bound is not None and bound.kind == "register"

    def fire():
        armed[0] = False
        jump[0] = 6.0
        _u23_holder(library, hold, events)

    if point == "post":
        coordinator = library._sql_owner.coordinator
        original = coordinator.committed

        def committed(request):
            original(request)
            if armed[0] and registering():
                fire()

        monkeypatch.setattr(coordinator, "committed", committed)
    else:

        def trace(statement):
            if (
                armed[0]
                and statement.startswith("SELECT descriptor FROM chunks WHERE chunk_id")
                and registering()
            ):
                fire()

        library._db.set_trace_callback(trace)
    return events


def _u23_rows(library, session_id):
    with sqlite3.connect(library.db_path) as peer:
        count = peer.execute(
            "SELECT COUNT(*) FROM chunks WHERE session_id=?", (session_id,)
        ).fetchone()[0]
    peer.close()
    return count


def _u23_sealed(library):
    library.create_session("u23")
    first = PCMBlock("u23", "mic", "e1", 0, AudioFormat(48000, 1), 4, b"12" * 4, 0, 0, 0)
    writer = ChunkWriter(library.root, first)
    writer.append(first)
    return writer, writer.seal_chunk()


def _u23_v4a(tmp_path, monkeypatch, caplog):
    with Library(tmp_path / "u23-v4a") as library:
        writer, sealed = _u23_sealed(library)
        try:
            events = _u23_rig(library, monkeypatch, point="post", hold=0.2)
            library.register_chunk(sealed)
            events["holder"].join(10)
            assert not events["holder"].is_alive()
            assert _u23_rows(library, "u23") == 1
            assert "u23" not in library._sql_fenced
            waits = list(library._publication_waits)
            assert [(w["kind"], w["outcome"], w["past_deadline"]) for w in waits] == [
                ("register", "acquired", True)
            ]
            assert 0 < waits[0]["seconds"] < 5
            return {"waits": waits}
        finally:
            sealed.release()
            writer.abort()


def _u23_s1(tmp_path, monkeypatch, caplog):
    with Library(tmp_path / "u23-s1") as library:
        writer, sealed = _u23_sealed(library)
        try:
            events = _u23_rig(library, monkeypatch, point="pre", hold=1.0)
            with pytest.raises(sqlite3.OperationalError) as caught:
                library.register_chunk(sealed)
            events["holder"].join(10)
            assert not events["holder"].is_alive()
            error = caught.value
            assert error.args == ("database is locked",) and error.sqlite_errorcode == 5
            assert any("origin=permit" in note for note in getattr(error, "__notes__", []))
            assert _u23_rows(library, "u23") == 0
            assert "u23" not in library._sql_fenced
            assert list(library._publication_waits) == []
            return {"notes": list(error.__notes__)}
        finally:
            library._db.set_trace_callback(None)
            sealed.release()
            writer.abort()


def _u23_l1(tmp_path, monkeypatch, caplog):
    import logging
    import time

    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_LIMIT", 0.3, raising=False)
    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_SLICE", 0.1, raising=False)
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    library = Library(tmp_path / "u23-l1")
    library.__enter__()
    writer, sealed = _u23_sealed(library)
    try:
        events = _u23_rig(library, monkeypatch, point="post", hold=1.5)
        with pytest.raises(StateConflict) as caught:
            library.register_chunk(sealed)
        returned_at = time.monotonic()
        assert caught.value.args == ("REGISTRATION_PUBLICATION_STALLED",)
        assert returned_at < events["held_at"] + 1.5, "the safety limit must end the wait"
        events["holder"].join(10)
        assert not events["holder"].is_alive()
        assert _u23_rows(library, "u23") == 1  # durable before the stall
        assert "u23" in library._sql_fenced
        assert list(library._publication_waits)[-1]["outcome"] == "stalled"
        lines = [r.getMessage() for r in caplog.records if r.name == "recoryn.storage.library"]
        stalled = [line for line in lines if "REGISTRATION_PUBLICATION_WAIT" in line]
        assert len(stalled) == 1 and "outcome=stalled" in stalled[0]
        assert "u23" not in stalled[0] and str(library.root) not in stalled[0]
        return {"message": stalled[0]}
    finally:
        sealed.release()
        writer.abort()
        library.__exit__(None, None, None)  # closes cleanly after the stall


U23_ROWS = {"V4a": _u23_v4a, "S1": _u23_s1, "L1": _u23_l1}
U23_IDS = tuple(f"G04-HU2-U23-{key}" for key in U23_ROWS)


@pytest.mark.parametrize("case", tuple(U23_ROWS), ids=U23_IDS)
def test_committed_registration_is_published(case, tmp_path, monkeypatch, caplog):
    """FIX-R23: after COMMIT returned, root is taken back without the registration deadline;
    an expired budget before COMMIT is SQLite BUSY origin=permit, never history failure."""
    record = U23_ROWS[case](tmp_path, monkeypatch, caplog)
    (tmp_path / f"U23-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf8"
    )


# --- FIX-R24 S3-a: a failed native COMMIT keeps the pre-COMMIT rule (commit_returned) ---
# Sealed case-space build/g04-f3-hold-u2-implementation/fix-r24/case-space.md section 3.


def _u24_a(tmp_path, monkeypatch, caplog):
    import time

    with Library(tmp_path / "u24-a") as library:
        writer, sealed = _u23_sealed(library)
        real, jump, armed, events = time.monotonic, [0.0], [True], {}
        monkeypatch.setattr(library_module, "_registration_clock", lambda: real() + jump[0])
        fault = sqlite3.OperationalError("disk I/O error")
        fault.sqlite_errorcode = 10
        fault.sqlite_errorname = "SQLITE_IOERR"
        original = db._ConnectionLoan._check

        class FailingCommit:
            """The registration's native COMMIT raises once; everything else is native."""

            def __init__(self, native):
                self.native = native

            def __getattr__(self, name):
                return getattr(self.native, name)

            def commit(self):
                if armed[0]:
                    armed[0] = False
                    jump[0] = 6.0  # the 5 s budget is exhausted ...
                    _u23_holder(library, 2.0, events)  # ... and root is contended
                    raise fault
                return self.native.commit()

        def check(loan):
            native = original(loan)
            bound = getattr(library._sql_bounds, "current", None)
            if bound is not None and bound.kind == "register" and loan.request is not None:
                return FailingCommit(native)
            return native

        monkeypatch.setattr(db._ConnectionLoan, "_check", check)
        try:
            with pytest.raises(sqlite3.OperationalError) as caught:
                library.register_chunk(sealed)
            returned_at = time.monotonic()
            assert caught.value is fault and caught.value.sqlite_errorcode == 10
            assert not armed[0], "the native COMMIT must have been attempted"
            assert returned_at < events["held_at"] + 1.0, (
                "no publication wait after a failed COMMIT"
            )
            assert list(library._publication_waits) == []
        finally:
            monkeypatch.setattr(db._ConnectionLoan, "_check", original)
            if "holder" in events:
                events["holder"].join(10)
                assert not events["holder"].is_alive()
            sealed.release()
            writer.abort()
        assert _u23_rows(library, "u23") == 0
        return {"returned_after_hold_start": returned_at - events["held_at"]}


@pytest.mark.parametrize("case", ("A",), ids=("G04-HU2-U24-A",))
def test_failed_commit_keeps_the_pre_commit_rule(case, tmp_path, monkeypatch, caplog):
    """FIX-R24 (S3-a): only a returned COMMIT takes root back without the deadline."""
    record = _u24_a(tmp_path, monkeypatch, caplog)
    (tmp_path / f"U24-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf8"
    )


# --- FIX-R24 U2-OBS-1: a zero-then-restore section gives a lane back its own busy_timeout --
# Sealed addendum build/g04-f3-hold-u2-implementation/fix-r24/case-space-addendum-obs1.md.


def _u24_lane_busy(library):
    return {
        name: slot.connection.execute("PRAGMA busy_timeout").fetchone()[0]
        for name, slot in library._sql_owner._slots.items()
        if slot.connection is not None
    }


def _u24_bt(tmp_path):
    root = tmp_path / "u24-bt"
    statements = []
    with Library(root) as library:
        library.create_session("a")
        library.create_session("b")
        before = _u24_lane_busy(library)
        assert before["M"] == 0 and before["L"] == 5000  # U2-D06
        library._db.set_trace_callback(statements.append)
        try:
            library.delete_session("a")  # _project_intent_retry
        finally:
            library._db.set_trace_callback(None)
        zeroed = sum(s.strip().upper() == "PRAGMA BUSY_TIMEOUT=0" for s in statements)
        assert zeroed >= 1
        after_delete = _u24_lane_busy(library)
        assert {name: after_delete[name] for name in before} == before
        assert after_delete.get("W", 0) == 0
    # Stale rebuildable projections: the next open's verification rewrites both of them.
    with sqlite3.connect(root / "library.sqlite") as peer:
        peer.execute("DELETE FROM storage_visible_sessions")
        peer.execute("INSERT INTO storage_pending_deletions VALUES('b')")
    peer.close()
    with Library(root) as library:
        after_open = _u24_lane_busy(library)
    with sqlite3.connect(root / "library.sqlite") as peer:
        visible = [
            row[0] for row in peer.execute("SELECT session_id FROM storage_visible_sessions")
        ]
        pending = [
            row[0] for row in peer.execute("SELECT session_id FROM storage_pending_deletions")
        ]
    peer.close()
    assert "b" in visible and "b" not in pending  # both projection sections ran
    assert after_open["M"] == 0 and after_open["L"] == 5000
    assert after_open.get("W", 0) == 0
    return {"before": before, "after_delete": after_delete, "after_open": after_open}


@pytest.mark.parametrize("case", ("BT",), ids=("G04-HU2-U24-BT",))
def test_lane_busy_timeout_is_restored(case, tmp_path):
    """FIX-R24 (U2-OBS-1): M and W lanes keep busy_timeout 0 after deletion projection."""
    record = _u24_bt(tmp_path)
    (tmp_path / f"U24-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf8"
    )
