"""U2 actual capture/native isolation; hand assertions precede observation."""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import math
import sqlite3
import sys
import threading
import time
from collections import Counter
from contextlib import contextmanager
from pathlib import Path

import pytest

from recoryn.app.recording import RecordingError, RecordingService
from recoryn.content import ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.jobs import JobStore
from recoryn.storage import Library
from recoryn.storage import _coordination as coordination
from recoryn.storage import _library_db as lanes
from recoryn.storage import chunks as chunks_module
from recoryn.storage import library as library_module
from recoryn.storage.chunks import issued_descriptor
from tests.stall_diagnostics import stall_note

pytestmark = pytest.mark.integration
PCM = b"\x11\x00" * 480
_PUBLISH_HAND_SOURCE = {}


def _load_publish_hand():
    path = Path(__file__).resolve().with_name("test_commit_publish_races.py")
    raw = path.read_bytes()
    literal = raw.replace(b"\r\n", b"\n")
    # The pinned original LF blob is 48690 bytes with no CR. Accept EOL only.
    assert b"\r" not in literal and len(literal) == 48690
    assert hashlib.sha256(literal).hexdigest() == (
        "7ab6a6c4373b9379caae370b2315698ddef4b7def9b1341379379c6dedce713d"
    )
    _PUBLISH_HAND_SOURCE.update(
        path=str(path),
        raw_sha256=hashlib.sha256(raw).hexdigest(),
        lf_sha256=hashlib.sha256(literal).hexdigest(),
        raw_bytes=len(raw),
        crlf=raw.count(b"\r\n"),
    )
    name = "tests.integration.test_commit_publish_races"
    existing = sys.modules.get(name)
    if existing is not None:
        assert Path(existing.__file__).resolve() == path
        return existing
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        if sys.modules.get(name) is module:
            del sys.modules[name]
        raise
    return module


publish = _load_publish_hand()


# DEF-CI-FLAKE-R18 (decision-ci-flake-r18, FU-F4 rule): a wait is a budget, not a bound under
# test. A wait for an event the sealer raises gets SEALER_WAIT (a CI runner stalled the sealer
# past 15 s, r18); a timed-out wait reports the live workers' frames and registration waits.
SEALER_WAIT = 60.0


def wait(event, label, budget=15):
    assert event.wait(budget), label + stall_note()


def submit_packet(recorder, sequence, track="mic"):
    return recorder.submit(
        PCMBlock(
            recorder.session_id,
            track,
            recorder.epochs[track],
            sequence,
            AudioFormat(48000, 1),
            480,
            PCM,
            1000000 + sequence * 10000000,
            1000000 + sequence * 10000000,
            device_frame_position=sequence * 480,
        )
    )


class SyntheticSource:
    """Owned finite producer threads; ACK follows actual join, no audio device."""

    def __init__(self, recorder):
        self.recorder = recorder
        self.threads = []
        self.stopped = False

    def feed(self, sequences, tracks=("mic",)):
        assert not self.stopped
        result = []

        def produce():
            for sequence in sequences:
                for track in tracks:
                    result.append((track, sequence, submit_packet(self.recorder, sequence, track)))

        actor = _actor(produce)
        self.threads.append(actor)
        _join(actor)
        return result

    def stop(self):
        for actor in self.threads:
            _join(actor)
        self.stopped = True

    def acknowledge(self):
        self.stop()
        assert all(not actor[0].is_alive() for actor in self.threads)
        self.recorder.sources_released()


def _d08_order(library, recorder, order):
    """R17 (U2P-R-14): pin the order of a real capture fence and the workers' marking.

    The only fence publisher is ``Library._sql_section``'s except branch (a section on
    "capture" that raised after its COMMIT was attempted). Before the D08 public
    subtraces the only such sections are the health writer's health writes
    (``_checkpoint_health`` -> ``_health_call`` under the try-only
    ``_sql_bound_scope("health")``; the health writer, ``health_writer`` below, is the
    writer thread's ``_consume`` on BASE and the health thread on DEF-G15-R1): when
    another thread owns root as the native COMMIT returns, the root reacquisition is
    refused, ``_HealthDeferred`` propagates and the fence is published. A fence that
    precedes ``_mark_interrupted`` makes its strict
    transition wait for a drained ACK that the still-running workers cannot give, and
    the refusal is swallowed (recording.py:294-299, 785-791, 824-829). Both orders are
    legitimate schedules, so each is forced and has its own hand expectation:

    - "mark-first": from the chunk handoff the health writer starts no periodic
      checkpoint until the sealer marked (it is parked, then its throttle counts as not
      elapsed). On BASE the health writer is the consumer, so no health write is in
      flight at the handoff; on R1 a health-thread write already in flight may still
      finish. No fence exists when the sealer marks: INTERRUPTED/2, and the first
      public fence has stamp 0 -> 1.
      DEF-G15-R1 seq-top r3 (S2-1): on BASE the parked health writer is the consumer;
      on R1 it is the health thread, so the consumer is free and may mark on its own
      failure path while the sealer marks. A marking from any thread but the sealer
      waits for the sealer's marking (the mirror of the fence-first wait below), so the
      sealer's transition is the first. The order is pinned by that event.
    - "fence-first": once the sealer waits at its proof cut, the health writer's next
      periodic health COMMIT is held after it returned until the test owns root (the production
      race at the test's root acquisition, forced): the product publishes the fence
      before any marking, every marking is refused: committed RECORDING/1.
      CI-TIMING-05-FIX (PB-R1P-03 (a); design from p8's DEF-G15-R1 work
      build/def-g15-r1/work/edit_isolation.py): the sealer's admission stall may still come
      first (its 1.0 s limit counts from before the proof cut, and the test waits for the
      periodic COMMIT before it takes root), so a marking from any thread but the health
      writer waits for the fence event. The order is pinned by that event, not by a time
      margin.
    """
    events = {
        "quiet": threading.Event(),
        "release": threading.Event(),
        "marked": threading.Event(),
        "armed": threading.Event(),
        "committed": threading.Event(),
        "taken": threading.Event(),
        "fenced": threading.Event(),
    }
    # DEF-G15-R1: the recorder's health writes run on its health thread when it has one.
    health_writer = "health" if hasattr(recorder, "_health_thread") else "writer"
    log = {
        "order": order,
        "fences": [],
        "marks": [],
        "parked_health_commit": None,
        "health_writer": health_writer,
    }
    order_patch = pytest.MonkeyPatch()

    def who():
        current = threading.current_thread()
        if current is recorder._thread:
            return "writer"
        if current is getattr(recorder, "_health_thread", None):
            return "health"
        return "sealer" if current is recorder._sealer else "other"

    real_add, real_mark = library._sql_fenced.add, recorder._mark_interrupted

    def add(sid):
        result = real_add(sid)
        current = getattr(library._sql_current, "value", None)
        log["fences"].append(
            {
                "sid": sid,
                "stamp": library._sql_fenced.version(sid),
                "thread": who(),
                "purpose": current.purpose if current is not None else None,
                "marks_before": len(log["marks"]),
            }
        )
        if sid == "capture":
            # CI-TIMING-05-FIX: set only once the fence row is logged, so a marking that
            # waited for it is never logged before that row (marks_before stays exact).
            events["fenced"].set()
        return result

    def mark():
        waited = None
        if order == "fence-first" and who() != health_writer:
            # CI-TIMING-05-FIX (PB-R1P-03 (a)): no marking but the health writer's own
            # enters before the health writer's section published the first capture
            # fence (DEF-G15-R1: the health writer is the health thread, so the consumer
            # waits too).
            waited = not events["fenced"].is_set()
            wait(events["fenced"], "the health writer's section published the capture fence")
        elif order == "mark-first" and who() != "sealer":
            # DEF-G15-R1 seq-top r3 (S2-1): no marking but the sealer's own enters before
            # the sealer's marking ended (on R1 the consumer is not parked and its own
            # failure path would otherwise race the sealer's transition).
            waited = not events["marked"].is_set()
            wait(events["marked"], "the sealer marked first under mark-first", SEALER_WAIT)
        row = {"thread": who(), "fence_at_entry": library._sql_fenced.version("capture")}
        if waited is not None:
            key = "waited_for_fence" if order == "fence-first" else "waited_for_sealer_mark"
            row[key] = waited  # a record, not an oracle
        try:
            real_mark()
            row["outcome"] = "returned"
        except BaseException as error:
            row["outcome"] = [type(error).__name__, list(error.args)]
            raise
        finally:
            log["marks"].append(row)
            if row["thread"] == "sealer":
                events["marked"].set()

    order_patch.setattr(library._sql_fenced, "add", add)
    order_patch.setattr(recorder, "_mark_interrupted", mark)
    if order == "mark-first":
        real_checkpoint, real_hand_off = recorder._checkpoint_health, recorder._hand_off

        def hand_off(seals, writer):
            # Writer thread. On BASE it is the health writer, so no health call is in
            # flight here; on R1 a health-thread write may still be in flight (seq-top r4).
            events["quiet"].set()
            return real_hand_off(seals, writer)

        def checkpoint(*args, **kwargs):
            if events["quiet"].is_set() and who() == health_writer:
                # The health writer's periodic checkpoint has not run before the sealer
                # marked; afterwards its one-second throttle counts as not yet elapsed.
                wait(events["release"], "sealer marked before the next health write")
                return None
            return real_checkpoint(*args, **kwargs)

        order_patch.setattr(recorder, "_hand_off", hand_off)
        order_patch.setattr(recorder, "_checkpoint_health", checkpoint)
    else:
        assert order == "fence-first"
        real_call = library._sql_call

        def call(operation):
            current = getattr(library._sql_current, "value", None)

            def observed():
                result = operation()
                if (
                    events["armed"].is_set()
                    and not events["committed"].is_set()
                    and who() == health_writer
                    and current is not None
                    and current.purpose == "_health_authority"
                    and current.view.commit_returned
                ):
                    log["parked_health_commit"] = {"returned": True, "at": time.monotonic()}
                    events["committed"].set()
                    wait(events["taken"], "test owns actual root after the writer's COMMIT")
                return result

            return real_call(observed)

        order_patch.setattr(library, "_sql_call", call)
    return events, log, order_patch


def proof_deadline_subtrace(tmp_path, patch, cut, order=None):
    """Real owner/run/capability, with another thread holding actual root."""
    if cut == 2:
        # FIX-R24: no 5 s budget any more; the admission limit keeps D08's failure path.
        patch.setattr(library_module, "_ADMISSION_LIMIT", 1.0, raising=False)
    library = Library(tmp_path / (f"proof-{cut}" + (f"-{order}" if order else "")))
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="capture", source_managed=True
    )
    source = SyntheticSource(recorder)
    # G-P08b r3 (PB-P08b-01): installed before start() and before _d08_order, whose
    # mark-first park then stays outside the count.
    quiet = _health_quiet(patch, recorder)
    recorder.start()
    queue = library._sql_owner.coordinator
    original_check = queue._capture_check
    original_register = library.register_chunk
    original_native = lanes._ConnectionLoan._check
    entered, root_held, outcome = threading.Event(), threading.Event(), threading.Event()
    checks, errors, capabilities, native_calls = [], [], [], []
    observations = {}
    forced, order_log, order_patch = (
        _d08_order(library, recorder, order) if order else (None, None, None)
    )

    def checked(*args):
        checks.append(threading.get_ident())
        if len(checks) == cut:
            entered.set()
            wait(root_held, "actual root holder must enter before original validator")
        return original_check(*args)

    def native(loan):
        result = original_native(loan)
        if loan.owner is library._sql_owner and loan.request is not None:
            if loan.request.kind == "capture":
                native_calls.append((loan.lane, time.monotonic()))
        return result

    def register(capability):
        capabilities.append(capability)
        observations["entry"] = time.monotonic()
        try:
            result = original_register(capability)
            observations["done"] = time.monotonic()
            outcome.set()
            return result
        except BaseException as error:
            errors.append(error)
            observations["exit"] = time.monotonic()
            observations["issued_at_failure"] = (
                issued_descriptor(capability, library.root) is not None
            )
            outcome.set()
            raise

    patch.setattr(queue, "_capture_check", checked)
    patch.setattr(lanes._ConnectionLoan, "_check", native)
    patch.setattr(library, "register_chunk", register)
    try:
        assert all(ok for _, _, ok in source.feed(range(200)))
        wait(entered, "real sealer must reach the named proof validator cut", SEALER_WAIT)
        if order == "fence-first":
            # Armed only now: the sealer waits at its proof cut, as the test takes root.
            forced["armed"].set()
            wait(forced["committed"], "writer's periodic health COMMIT returned")
        with library._mutex:
            if order == "fence-first":
                forced["taken"].set()
            root_held.set()
            if cut == 1:
                # FIX-R24: the capture registration waits for root without its budget.
                time.sleep(1.0)
                assert not outcome.is_set() and errors == []
                assert native_calls == []
            else:
                wait(
                    outcome, "the admission limit must end the wait while root is held", SEALER_WAIT
                )
                assert len(errors) == 1
                error = errors[0]
                assert isinstance(error, StateConflict)
                assert error.args == ("REGISTRATION_ADMISSION_STALLED",)
                assert native_calls == []
                assert observations["issued_at_failure"]
                assert observations["exit"] - observations["entry"] >= 0.95
                # No concurrent recorder health operation may enter the window below.
                resume_health = quiet()
                pending = _coordinator_requests(library)
                assert pending == {}, pending
                with queue._condition:
                    assert queue._requests == {}
                    assert queue._proofs == {}
                    assert queue._active is None
                resume_health()
                assert recorder._sealer.is_alive()
        if cut == 1:
            wait(outcome, "the registration completes once root is released", SEALER_WAIT)
            assert errors == [] and "done" in observations
            assert [
                w
                for w in library._publication_waits
                if (w["phase"], w["point"], w["outcome"]) == ("admission", "root", "acquired")
            ]
        if order == "mark-first":
            wait(
                forced["marked"],
                "sealer _mark_interrupted returned under the forced order",
                SEALER_WAIT,
            )
            forced["release"].set()
        source.acknowledge()
        recorder.join_writer()
        if order is not None:
            order_patch.undo()  # public subtraces observe the product's own add/mark
            _d08_order_facts(tmp_path, order, order_log)
        assert not recorder.worker_alive
        assert recorder.storage_failed == (cut == 2)
        assert len(capabilities) == 1
        assert issued_descriptor(capabilities[0], library.root) is None
        bundles = list((library.root / "sessions/capture/tracks/mic").glob("*/*"))
        assert len(bundles) == 1
        assert (bundles[0] / "audio.pcm").read_bytes() == PCM * 200
        records = [
            json.loads(line) for line in (bundles[0] / "blocks.jsonl").read_bytes().splitlines()
        ]
        assert [record["metadata"]["sequence"] for record in records] == list(range(200))
        if cut == 2:
            _public_fence_subtraces(tmp_path, patch, library, recorder, order)
            if order == "mark-first":
                _global_fence_subtraces(tmp_path, patch, library, recorder)
        if cut == 2:
            assert library.chunks("capture") == []
        else:
            assert [d.frame_count for d in library.chunks("capture")] == [96000]
        observations.update(
            cut=cut,
            SQL_calls=len(native_calls),
            pending=0,
            proofs=0,
            source_ack=recorder.capture_control_state()[1],
            worker_ack=not recorder.worker_alive,
            finalized_ack=False,
        )
        suffix = f"-{order}" if order else ""
        (tmp_path / f"proof-{cut}{suffix}-observation.json").write_text(
            json.dumps(observations, indent=2) + "\n", encoding="utf8"
        )
    finally:
        root_held.set()
        if forced is not None:
            forced["release"].set()  # a failed run must not keep the writer parked
            forced["taken"].set()
        source.stop()
        recorder.join_writer()
        if order_patch is not None:
            order_patch.undo()
        library.close()


def _d08_order_facts(tmp_path, order, log):
    """The forced order actually happened (hand facts, not timing)."""
    save(tmp_path, f"D08-order-{order}", log)
    sealer = [row for row in log["marks"] if row["thread"] == "sealer"]
    assert sealer, log  # the sealer's own failure path marks the session
    capture = [row for row in log["fences"] if row["sid"] == "capture"]
    if order == "mark-first":
        assert capture == [], log
        # seq-top r3 (S2-1): a marking by any other thread waited for this one
        # (waited_for_sealer_mark records whether it had to).
        assert sealer[0] == {"thread": "sealer", "fence_at_entry": 0, "outcome": "returned"}
    else:
        # The health writer's parked health section published the first fence, before any
        # mark; every marking then saw a fence and none of them committed. CI-TIMING-05-FIX:
        # a marking by any other thread waited for that fence (waited_for_fence records
        # whether it had to).
        assert log["parked_health_commit"] is not None, log
        first = capture[0] if capture else {}
        assert first.get("thread") == log["health_writer"], log
        assert first["purpose"] == "_health_authority" and first["marks_before"] == 0, log
        assert all(row["fence_at_entry"] > 0 for row in log["marks"]), log
        assert all(row["outcome"] != "returned" for row in log["marks"]), log


def _real_health_fence(patch, library, recorder):
    with patch.context() as local:
        real_call, real_add = library._sql_call, library._sql_fenced.add
        held, release = threading.Event(), threading.Event()
        actors, commits, fences = [], [], []

        def publish(sid, real_add=real_add, fences=fences, release=release):
            # The caller's own except target is the actual body primary.
            frame = sys._getframe(1)
            assert frame.f_code.co_name == "_sql_section"
            primary = frame.f_locals["error"]
            current = library._sql_current.value
            before = library._sql_fenced.version(sid)
            result = real_add(sid)
            fences.append(
                {
                    "primary_type": type(primary).__name__,
                    "primary_args": primary.args,
                    "purpose": current.purpose,
                    "stamp_before": before,
                    "stamp_after": library._sql_fenced.version(sid),
                    "commit_returned": current.view.commit_returned,
                    "in_transaction": current.loan.slot.connection.in_transaction,
                    "ACK": recorder.capture_control_state(),
                }
            )
            release.set()
            return result

        def call(
            operation,
            commits=commits,
            held=held,
            release=release,
            actors=actors,
            real_call=real_call,
        ):
            current = getattr(library._sql_current, "value", None)

            def observed():
                result = operation()
                if (
                    not commits
                    and current is not None
                    and current.purpose == "_health_authority"
                    and current.view.commit_returned
                ):
                    assert not library._sql_root_owned()
                    commits.append({"returned": True, "at": time.monotonic()})

                    def peer():
                        with library._mutex:
                            held.set()
                            assert release.wait(10), "health fence must release peer root"

                    actor = _actor(peer)
                    actors.append(actor)
                    wait(held, "peer owns actual root after native COMMIT return")
                return result

            return real_call(observed)

        local.setattr(library, "_sql_call", call)
        local.setattr(library._sql_fenced, "add", publish)
        health_error = None
        try:
            try:
                recorder._health_call(
                    library.defer_capture_health, "capture", recorder._capture_run_id
                )
            except library_module._HealthDeferred as error:
                health_error = error
        finally:
            release.set()
            for actor in actors:
                _join(actor)
        assert type(health_error) is library_module._HealthDeferred
        assert health_error.args == ("HEALTH_WRITE_DEFERRED",)
        assert len(commits) == len(fences) == 1
        fence = fences[0]
        assert fence["primary_type"] == "_HealthDeferred"
        assert fence["primary_args"] == ("HEALTH_WRITE_DEFERRED",)
        assert fence["purpose"] == "_health_authority"
        assert fence["commit_returned"] and not fence["in_transaction"]
        assert fence["stamp_after"] > fence["stamp_before"]
        assert fence["ACK"] == (recorder._capture_run_id, True, True, True)
    return commits, fence


def _public_fence_subtraces(tmp_path, patch, library, recorder, order):
    """D08: actual health COMMIT, peer root contention, actual joined ACK, public entries.

    R17 (U2P-R-14): ``order`` is the forced order of _d08_order; its row decides the hand
    value of the committed session and whether a fence already existed.
    """
    observations = []
    path = tmp_path / f"D08-public-fence-subtraces-{order}.json"
    for entry in ("chunks", "get_session", "create_session", "list_sessions"):
        commits, fence = _real_health_fence(patch, library, recorder)
        if entry == "chunks":
            owner = library._sql_owner
            borrow = owner.borrow
            fallback = []

            @contextmanager
            def borrowed(lane, *args, _borrow=borrow, _fallback=fallback, **kwargs):
                with _borrow(lane, *args, **kwargs) as loan:
                    if lane == "R":
                        assert not library._sql_root_owned()
                        _fallback.append(lane)
                    yield loan

            before_append = library._sql_fenced.version("capture")
            with patch.context() as observe:
                observe.setattr(owner, "borrow", borrowed)
                assert library._append_check("capture") is False
            assert fallback == ["R"]
            assert before_append == library._sql_fenced.version("capture") > 0
            save(
                tmp_path,
                f"D08-append-fence-fallback-{order}",
                {
                    "real_fence": fence,
                    "R": fallback,
                    "result": False,
                    "stamp_unchanged": before_append,
                },
            )
        result, error = None, None
        try:
            if entry == "chunks":
                result = library.chunks("capture")
            elif entry == "get_session":
                value = library.get_session("capture")
                result = [value.state.value, value.state_version]
            elif entry == "create_session":
                library.create_session("capture")
            else:
                result = [value.session_id for value in library.list_sessions()]
        except BaseException as actual:
            error = {"type": type(actual).__name__, "args": actual.args}
        observations.append(
            {
                "entry": entry,
                "commit": commits,
                "fence": fence,
                "result": result,
                "error": error,
                "stamp_before_entry": fence["stamp_after"],
                "stamp_after_entry": library._sql_fenced.version("capture"),
                "ACK_after_entry": recorder.capture_control_state(),
            }
        )
        path.write_text(json.dumps(observations, indent=2) + "\n", encoding="utf8")
    assert [row["error"] for row in observations] == [
        None,
        None,
        {"type": "StateConflict", "args": ("Session already exists",)},
        None,
    ]
    assert observations[0]["result"] == []
    # Hand values per forced order (_d08_order): the sealer marked the session, or its
    # marking was refused under the writer's earlier fence and RECORDING/1 stays committed.
    expected = {"mark-first": ["INTERRUPTED", 2], "fence-first": ["RECORDING", 1]}
    assert observations[1]["result"] == expected[order]
    earlier = observations[0]["fence"]["stamp_before"]
    assert earlier == 0 if order == "mark-first" else earlier > 0
    assert observations[3]["result"] == ["capture"]
    # R13HAND01(1,2): query-only reads keep the stamp; the strict write clears it.
    for row in observations:
        if row["entry"] == "create_session":
            assert row["stamp_after_entry"] == 0
        else:
            assert row["stamp_after_entry"] == row["stamp_before_entry"] > 0
    assert all(
        row["ACK_after_entry"] == (recorder._capture_run_id, True, True, True)
        for row in observations
    )


def _global_fence_subtraces(tmp_path, patch, library, recorder):
    """D08: authority is global; unresolved targets never replace committed list values."""
    observations = []
    output = tmp_path / "D08-global-fence-subtraces.json"
    for mode in ("invalidated", "io", "lists"):
        commits, fence = _real_health_fence(patch, library, recorder)
        with library._mutex:
            session_lock = library._session_locks.setdefault("capture", threading.RLock())
        entered, release = threading.Event(), threading.Event()
        writer_rows, attempts, sql_reads = [], [], []
        query_page_attempts = []
        original_reconcile = library._reconcile_entry_target
        original_materialize = lanes._SQLAccess.materialize
        original_loan_execute = lanes._ConnectionLoan.execute

        def peer(
            mode=mode,
            entered=entered,
            release=release,
            writer_rows=writer_rows,
            session_lock=session_lock,
        ):
            with session_lock:
                connection = None
                try:
                    if mode == "lists":
                        connection = sqlite3.connect(
                            library.db_path, timeout=0, isolation_level=None
                        )
                        assert connection.execute("PRAGMA journal_mode").fetchone()[0] == "wal"
                        connection.execute("BEGIN IMMEDIATE")
                        connection.execute(
                            "UPDATE sessions SET state='FINALIZING',state_version=5000 WHERE session_id='capture'"
                        )
                        writer_rows.append(
                            connection.execute(
                                "SELECT state,state_version FROM sessions WHERE session_id='capture'"
                            ).fetchone()
                        )
                    entered.set()
                    assert release.wait(10), "main must finish its global observation"
                finally:
                    if connection is not None:
                        try:
                            connection.rollback()
                        finally:
                            connection.close()

        def reconcile(sid, original_reconcile=original_reconcile, attempts=attempts, **kwargs):
            try:
                return original_reconcile(sid, **kwargs)
            except Exception as actual:
                attempts.append(
                    {"session": sid, "type": type(actual).__name__, "args": actual.args}
                )
                raise

        def read(
            connection,
            sql,
            parameters,
            original_materialize=original_materialize,
            sql_reads=sql_reads,
        ):
            loan = getattr(library._sql_owner._local, "current", None)
            assert loan is not None and loan.owner is library._sql_owner
            assert loan.slot.connection is connection and loan.lane == "R" and loan.request is None
            assert not library._sql_root_owned()
            result = original_materialize(connection, sql, parameters)
            sql_reads.append(sql)
            return result

        def loan_read(
            loan,
            sql,
            parameters=(),
            original_loan_execute=original_loan_execute,
            sql_reads=sql_reads,
        ):
            result = original_loan_execute(loan, sql, parameters)
            if loan.owner is library._sql_owner and loan.lane == "R":
                # R13HAND01(1): the query-only page proof reads R through the loan.
                assert loan.request is None and not library._sql_root_owned()
                sql_reads.append(sql)
            return result

        result, failure = {}, None
        other = _actor(peer)
        try:
            wait(entered, "other thread holds the actual target S")
            with patch.context() as local:
                local.setattr(library, "_reconcile_entry_target", reconcile)
                if mode == "io":

                    def unreadable():
                        raise PermissionError("explicit-global-audit-canary")

                    local.setattr(library, "_read_journal", unreadable)
                if mode == "lists":
                    local.setattr(lanes._SQLAccess, "materialize", staticmethod(read))
                    local.setattr(lanes._ConnectionLoan, "execute", loan_read)
                try:
                    if mode == "invalidated":
                        library.invalidate_deletion_history()
                        result["status"] = library.deletion_history_status()
                        library.check_local_catalog()
                        try:
                            library.check_management_history()
                        except ValidationError as actual:
                            result["management_error"] = actual.args
                    elif mode == "io":
                        result["verify"] = library.verify_deletion_history(fresh=True)
                        result["status"] = library.deletion_history_status()
                    else:
                        page = library.sessions_page()
                        query_page_attempts.append(len(attempts))
                        result["sessions"] = [
                            (s.session_id, s.state.value, s.state_version) for s in page["sessions"]
                        ]
                        result["pending"] = library.pending_deletions()
                        items, warnings = library.unfinished_inventory()
                        result["inventory"] = [
                            (s["session_id"], s["state"], s["state_version"], s["catalog_chunks"])
                            for s in items
                        ]
                        result["inventory_warnings"] = warnings
                except BaseException as actual:
                    failure = {"type": type(actual).__name__, "args": actual.args}
        finally:
            release.set()
            _join(other)
        row = {
            "mode": mode,
            "actual_fence": fence,
            "actual_COMMIT": commits,
            "result": result,
            "error": failure,
            "repair_attempts": attempts,
            "query_page_repair_attempts": query_page_attempts,
            "stamp_after_global_entry": library._sql_fenced.version("capture"),
            "writer_uncommitted_rows": writer_rows,
            "actual_R_SQL": sql_reads,
            "actual_ACK": recorder.capture_control_state(),
        }
        observations.append(row)
        output.write_text(json.dumps(observations, indent=2) + "\n", encoding="utf8")
        # Restore real authority outside the S barrier for the next independent cut.
        assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
    assert [row["error"] for row in observations] == [None, None, None]
    assert observations[0]["result"] == {
        "status": {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"},
        "management_error": ("DELETION_HISTORY_UNAVAILABLE",),
    }
    assert observations[1]["result"] == {
        "verify": {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"},
        "status": {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"},
    }
    assert observations[0]["repair_attempts"] == observations[1]["repair_attempts"] == []
    listed = observations[2]
    assert listed["result"] == {
        "sessions": [("capture", "INTERRUPTED", 2)],
        "pending": [],
        "inventory": [("capture", "INTERRUPTED", 2, 0)],
        "inventory_warnings": {"skipped_entries": 0},
    }
    assert listed["writer_uncommitted_rows"] == [("FINALIZING", 5000)]
    # R13HAND01(1): sessions_page is query-only and makes no strict repair attempt;
    # pending_deletions and unfinished_inventory still attempt and refuse.
    assert listed["query_page_repair_attempts"] == [0]
    assert len(listed["repair_attempts"]) >= 2
    assert all(
        row["type"] == "StateConflict" and row["args"] == ("SESSION_OPERATION_IN_PROGRESS",)
        for row in listed["repair_attempts"]
    )
    assert any(
        sql.startswith("SELECT s.session_id,s.state,s.state_version")
        for sql in listed["actual_R_SQL"]
    )
    assert any(
        sql.startswith("SELECT session_id,state,state_version") for sql in listed["actual_R_SQL"]
    )
    assert all(
        row["stamp_after_global_entry"] == row["actual_fence"]["stamp_after"] > 0
        for row in observations
    )
    assert all(
        row["actual_ACK"] == (recorder._capture_run_id, True, True, True) for row in observations
    )


def save(tmp_path, name, value):
    (tmp_path / (name + ".json")).write_text(json.dumps(value, indent=2) + "\n", encoding="utf8")


@contextmanager
def manager_held(library):
    with library._sql_section("blocker", write=True, purpose="isolation-held-manager"):
        with library._without_root():
            yield


class RegistrationNative:
    """Observe actual calls; D06 is explicitly injected, never called native."""

    def __init__(self, native, state):
        self.native, self.state = native, state

    def __getattr__(self, name):
        return getattr(self.native, name)

    def execute(self, sql, parameters=()):
        statement = " ".join(sql.upper().split())
        self.state["sql"].append(statement)
        if statement == "BEGIN IMMEDIATE" and self.state["case"] == 6:
            self.state["injected"].append(self.state["fault"])
            raise self.state["fault"]
        try:
            result = self.native.execute(sql, parameters)
        except sqlite3.OperationalError as error:
            self.state["native_errors"].append(error)
            self.state.setdefault("first_busy", time.monotonic())
            self.state["busy"].set()
            raise
        if statement == "BEGIN IMMEDIATE" and self.state["case"] == 7:
            self.state["injected"].append(self.state["fault"])
            raise self.state["fault"]
        return result


def registration_case(tmp_path, patch, case, *, timeout_ms=5000):
    root = tmp_path / f"deadline-{case}-{timeout_ms}"
    # D12 alone changes the original connection policy, before the actual owner
    # reads it. This is not a fake clock or a mutation of the borrowed timeout.
    with patch.context() as setup:
        native_connect = sqlite3.connect

        def connect(database, *args, **kwargs):
            connection = native_connect(database, *args, **kwargs)
            if str(database) == str(root / "library.sqlite") and not kwargs.get("uri"):
                connection.execute(f"PRAGMA busy_timeout={timeout_ms}").close()
            return connection

        setup.setattr(sqlite3, "connect", connect)
        library = Library(root)
    library.create_session("blocker")
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="capture", source_managed=True
    )
    source = SyntheticSource(recorder)
    quiet = _health_quiet(patch, recorder)  # G-P08b r3 (PB-P08b-01)
    recorder.start()
    owner, queue = library._sql_owner, library._sql_owner.coordinator
    assert owner.original_timeout_ms == timeout_ms
    entered, done, pending, busy = (threading.Event() for _ in range(4))
    requests, errors, capabilities = [], [], []
    state = {"case": case, "sql": [], "native_errors": [], "injected": [], "busy": busy}
    # FIX-R24: D12 at 1000 ms proves the native budget of the original connection.
    native_peer = case in (3, 4, 5, 8, 11) or (case == 12 and timeout_ms == 1000)
    if case in (6, 7):
        fault = sqlite3.OperationalError(
            "database table is locked" if case == 6 else "disk I/O error"
        )
        fault.sqlite_errorcode = 262 if case == 6 else 10
        fault.sqlite_errorname = "SQLITE_LOCKED_SHAREDCACHE" if case == 6 else "SQLITE_IOERR"
        state["fault"] = fault
    original_request, original_register = queue.request, library.register_chunk
    original_native, original_wait = lanes._ConnectionLoan._check, library_module._registration_wait
    stamps, lease_cuts = {}, []
    signals, resumes = [threading.Event() for _ in range(4)], [threading.Event() for _ in range(4)]
    retry_index = [0]

    def request(*args, **kwargs):
        result = original_request(*args, **kwargs)
        if result.kind == "capture":
            requests.append(result)
            stamps["enqueue"] = time.monotonic()
            pending.set()
        return result

    def register(capability):
        capabilities.append(capability)
        stamps["entry"] = time.monotonic()
        entered.set()
        try:
            result = original_register(capability)
            stamps["success"] = time.monotonic()
            return result
        except BaseException as error:
            errors.append(error)
            stamps["failure"] = time.monotonic()
            raise
        finally:
            done.set()

    def native(loan):
        result = original_native(loan)
        if loan.owner is owner and loan.request is not None and loan.request.kind == "capture":
            return RegistrationNative(result, state)
        return result

    def retry(delay):
        if case == 11 and threading.current_thread() is recorder._sealer and state["native_errors"]:
            index = retry_index[0]
            if index < 4:
                retry_index[0] += 1
                actual = requests[0]
                lease_cuts.append(
                    {
                        "held": [name for name, _ in actual.held],
                        "ordinal": actual.ordinal,
                        "created": actual.created,
                        "deadline": actual.deadline,
                        "state": actual.state,
                    }
                )
                signals[index].set()
                wait(resumes[index], "next actual lower-lease cut")
        return original_wait(delay)

    patch.setattr(queue, "request", request)
    patch.setattr(lanes._ConnectionLoan, "_check", native)
    patch.setattr(library, "register_chunk", register)
    patch.setattr(library_module, "_registration_wait", retry)
    peer, close_actor = None, None
    held_raw = []
    try:
        if native_peer:
            peer = sqlite3.connect(
                library.db_path, timeout=5, check_same_thread=False, isolation_level=None
            )
            assert peer.execute("PRAGMA journal_mode").fetchone()[0].lower() == "wal"
            peer.execute("PRAGMA foreign_keys=ON").close()
            peer.execute("PRAGMA synchronous=FULL").close()
            peer.execute("BEGIN IMMEDIATE").close()
            peer.execute(
                "UPDATE sessions SET manifest_sync_pending=manifest_sync_pending WHERE session_id='blocker'"
            ).close()

        def feed():
            assert all(ok for _, _, ok in source.feed(range(200)))
            wait(pending, "one genuine capture request", SEALER_WAIT)

        if case in (1, 2, 8, 9, 10):
            with manager_held(library):
                feed()
                if case in (1, 10):
                    # FIX-R24: a capture request has no permit expiry; it waits while the
                    # original M stays active past the 5 s budget (D01 JUMP, D10 real 1 s).
                    if case == 1:
                        real = time.monotonic
                        patch.setattr(library_module, "_registration_clock", lambda: real() + 6.0)
                    time.sleep(0.3 if case == 1 else 1.0)
                    assert not done.is_set()
                    assert state["sql"] == []
                    assert requests[0].state == "PENDING"
                elif case in (2, 8):
                    # D delay; FIX-R24 (r26 (ii)): it is not part of the native budget.
                    time.sleep(0.1 if case == 2 else 1.0)
                    assert not done.is_set()
                else:
                    close_actor = _actor(library.close)
                    wait(
                        done,
                        "queued register must observe closing before permit expiry",
                        SEALER_WAIT,
                    )
                    assert type(errors[0]) is ValueError
                    assert errors[0].args == ("Library is closed",)
                    assert state["sql"] == []
        else:
            feed()
        if native_peer:
            wait(busy, "actual production BEGIN must return native BUSY", SEALER_WAIT)
            assert {error.sqlite_errorcode & 255 for error in state["native_errors"]} == {5}
            assert not any(error.sqlite_errorcode & 255 == 6 for error in state["native_errors"])
            if case in (3, 5):
                peer.rollback()
            elif case == 11:
                resources = [
                    library._sql_h._mutex,
                    library._sql_gate("capture")._mutex,
                    owner._slots["W"].mutex,
                ]
                for index in range(4):
                    wait(signals[index], "native BUSY then H/K/C retry", SEALER_WAIT)
                    assert lease_cuts[-1]["held"] == []
                    assert lease_cuts[-1]["state"] == "PENDING"
                    if held_raw:
                        held_raw.pop().release()
                    if index < 3:
                        assert resources[index].acquire(blocking=False)
                        held_raw.append(resources[index])
                    if index == 0:
                        peer.rollback()
                    resumes[index].set()
        wait(done, "actual registration outcome", SEALER_WAIT)
        if case in (4, 6, 8) or (case == 12 and native_peer):
            assert len(errors) == 1
            assert type(errors[0]) is sqlite3.OperationalError
            if case in (4, 8, 12):
                assert errors[0] is state["native_errors"][-1]
                # FIX-R24 (r26 (ii)): the native budget starts at the first native BUSY.
                budget = timeout_ms / 1000
                spent = stamps["failure"] - state["first_busy"]
                assert spent >= budget - 0.1
                if case == 8:
                    assert stamps["failure"] - stamps["entry"] >= 1.0 + budget - 0.2
                if case == 12:
                    assert spent < 4.0
            elif case == 6:
                assert errors[0] is state["fault"]
                assert errors[0].args == ("database table is locked",)
                assert errors[0].sqlite_errorcode == 262
                assert state["native_errors"] == []
        elif case == 7:
            assert errors == [state["fault"]] and errors[0] is state["fault"]
            assert state["sql"].count("BEGIN IMMEDIATE") == 1
        elif case != 9:
            assert errors == []
        assert len(requests) == 1
        request0 = requests[0]
        assert request0.deadline is None  # FIX-R24: a capture request never expires
        if case in (1, 10):
            waits = [
                w
                for w in library._publication_waits
                if (w["phase"], w["point"], w["outcome"]) == ("admission", "D", "acquired")
            ]
            assert waits and waits[0]["seconds"] >= (0.25 if case == 1 else 0.9)
        if case == 11:
            assert len(lease_cuts) == 4
            assert all(
                cut["ordinal"] == request0.ordinal
                and cut["created"] == request0.created
                and cut["deadline"] == request0.deadline
                for cut in lease_cuts
            )
        if peer is not None:
            peer.rollback()
        if close_actor is not None:
            _join(close_actor)
        source.acknowledge()
        recorder.join_writer()
        resume_health = quiet()
        pending = _coordinator_requests(library)
        assert pending == {}, pending
        with queue._condition:
            assert queue._requests == {} and queue._proofs == {} and queue._active is None
        resume_health()
        assert request0.held == []
        if not errors:
            assert recorder._writer_error is None
            descriptor = library.chunks("capture")[0]
            assert (
                descriptor.frame_count,
                descriptor.byte_count,
                descriptor.first_sequence,
                descriptor.last_sequence,
                descriptor.block_count,
            ) == (96000, 192000, 0, 199, 200)
            assert (root / descriptor.relative_path / "audio.pcm").read_bytes() == PCM * 200
        else:
            assert recorder.storage_failed
        if case != 9:
            connection = owner._slots["W"].connection
            if connection is not None:
                assert connection.execute("PRAGMA busy_timeout").fetchone()[0] == 0
                assert not connection.in_transaction
        save(
            tmp_path,
            f"deadline-{case}-{timeout_ms}",
            {
                "case": case,
                "original_timeout_ms": timeout_ms,
                "stamps": stamps,
                "request": {
                    "ordinal": request0.ordinal,
                    "created": request0.created,
                    "deadline": request0.deadline,
                    "terminal": request0.state,
                },
                "sql": state["sql"],
                "native_codes": [error.sqlite_errorcode for error in state["native_errors"]],
                "injected_codes": [error.sqlite_errorcode for error in state["injected"]],
                "native_LOCKED": 0,
                "sqlite_version": sqlite3.sqlite_version,
                "private_cache": True,
                "peer_begin": "BEGIN IMMEDIATE",
                "lease_cuts": lease_cuts,
                "pending": 0,
                "proofs": 0,
                "worker_ack": not recorder.worker_alive,
                "finalized_ack": False,
            },
        )
    finally:
        for event in resumes:
            event.set()
        for lock in held_raw:
            lock.release()
        if peer is not None:
            peer.rollback()
            peer.close()
        if close_actor is not None:
            _join(close_actor)
        source.stop()
        recorder.join_writer()
        library.close()


def _actor(operation):
    result, errors = [], []

    def run():
        try:
            result.append(operation())
        except BaseException as error:
            errors.append(error)

    thread = threading.Thread(target=run)
    thread.start()
    return thread, result, errors


def _join(actor):
    thread, result, errors = actor
    thread.join(15)
    assert not thread.is_alive(), "cleanup bound is not a positive oracle"
    assert errors == [], errors
    return result


def watch_append(patch, recorder):
    original_append, original_sync = chunks_module.ChunkWriter.append_batch, chunks_module.sync
    local = threading.local()
    completed, writers, syncs = [], [], []
    appended = threading.Event()

    def sync(stream):
        result = original_sync(stream)
        writer = getattr(local, "writer", None)
        if writer is not None:
            syncs.append(
                "payload"
                if stream is writer._pcm
                else "journal"
                if stream is writer._journal
                else "other"
            )
        return result

    def append_one(writer, block):
        if writer.session_id != recorder.session_id:
            return original_append(writer, (block,))
        local.writer = writer
        try:
            result = original_append(writer, (block,))
            completed.append((block.track_id, block.sequence, time.monotonic()))
            writers.append(writer)
            appended.set()
            return result
        finally:
            local.writer = None

    def append(writer, blocks):
        # DEF-WRITER-THROUGHPUT: the consumer appends batches; observe one block per write
        for block in blocks:
            append_one(writer, block)

    patch.setattr(chunks_module, "sync", sync)
    patch.setattr(chunks_module.ChunkWriter, "append_batch", append)
    return appended, completed, writers, syncs


class CommitCut:
    """Call native SQLite unchanged; barrier only at a named real cut."""

    def __init__(self, native, state):
        self.native, self.state = native, state
        self.target = False
        self.pending_clear = False

    def __getattr__(self, name):
        return getattr(self.native, name)

    def execute(self, sql, parameters=()):
        self.state["library"]._sql_outside()
        statement = " ".join(sql.upper().split())
        if statement == "BEGIN IMMEDIATE":
            section = self.state["library"]._sql_current.value
            self.target = section.purpose == self.state["purpose"]
            self.pending_clear = False
        result = self.native.execute(sql, parameters)
        if self.target:
            self.state["sql"].append(statement)
            if statement == "BEGIN IMMEDIATE":
                self.state["cut"]("begin")
            if statement.startswith("UPDATE SESSIONS SET STATE=?") and parameters[0] == "FINALIZED":
                self.state["cut"]("update")
            if statement.startswith("UPDATE SESSIONS SET MANIFEST_SYNC_PENDING=0"):
                self.pending_clear = True
        return result

    def commit(self):
        self.state["library"]._sql_outside()
        if self.target and (self.state["purpose"] == "_finalize_session" or self.pending_clear):
            self.state["cut"]("commit-entry")
        result = self.native.commit()
        if self.target:
            self.state["commits"] += 1
        return result


def real_commit_cut(patch, library, purpose, cut):
    state = {"library": library, "purpose": purpose, "cut": cut, "commits": 0, "sql": []}
    original = lanes._ConnectionLoan._check
    proxies = {}

    def check(loan):
        result = original(loan)
        if loan.owner is library._sql_owner and loan.lane == "M":
            return proxies.setdefault(result, CommitCut(result, state))
        return result

    patch.setattr(lanes._ConnectionLoan, "_check", check)
    return state


def isolation_cut(tmp_path, patch, case):
    library = Library(tmp_path / f"isolation-{case}")
    originals = publish.prepare(library)
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="live", source_managed=True
    )
    source = SyntheticSource(recorder)
    recorder.start()
    appended, completed, writers, syncs = watch_append(patch, recorder)
    entered, release = threading.Event(), threading.Event()
    barrier_cut = "begin" if case in (1, 2) else "update" if case in (3, 4) else "commit-entry"
    hold = case in (2, 4, 6, 7, 8)
    events = []
    if not hold:
        release.set()

    def cut(name):
        if name == barrier_cut and not entered.is_set():
            events.append((name, time.monotonic()))
            entered.set()
            wait(release, "actual management barrier release")

    state = real_commit_cut(
        patch, library, "_finalize_session" if case < 7 else "write_manifest", cut
    )
    actor = None
    try:

        def direct_finish():
            # The input stays OLD v2/g3. Perform the real required transition
            # inside the FIN actor; this program deliberately excludes recovery.
            library.transition("old", SessionState.FINALIZING, 2)
            return library.finalize_session("old")

        operation = (
            direct_finish
            if case < 7
            else (
                (lambda: library.recover_session("old"))
                if case == 7
                else (lambda: library.write_manifest("old"))
            )
        )
        actor = _actor(operation)
        wait(entered, "actual named native management cut")
        assert source.feed([0]) == [("mic", 0, True)]
        wait(appended, "actual PCM and both syncs must finish without management release")
        assert syncs == ["payload", "journal"]
        assert [(track, seq) for track, seq, _ in completed] == [("mic", 0)]
        assert (writers[0].staging_path / "audio.pcm").read_bytes() == PCM
        journal = (writers[0].staging_path / "blocks.jsonl").read_bytes().splitlines()
        assert len(journal) == 1 and json.loads(journal[0])["metadata"]["sequence"] == 0
        if hold:
            assert not release.is_set()
            assert actor[0].is_alive()
            row, _ = publish.rows(library)
            assert row[:3] == (
                ("FINALIZING", 3, 4) if case < 7 else ("INTERRUPTED", 2, 4 if case == 7 else 3)
            )
        events.append(("PCM_END", completed[0][2]))
        events.append(("RELEASE", time.monotonic()))
        release.set()
        result = _join(actor)
        if case < 7:
            publish.assert_new(library, pending=0)
        else:
            assert publish.rows(library) == (
                ("INTERRUPTED", 2, 4 if case == 7 else 3, None, 0),
                publish.EVENTS_OLD,
            )
            if case == 7:
                assert result[0]["health_recovery"]["status"] == "RECOVERED_UNCLEAN"
                health = library.capture_health("old")
                assert health["run_status"] == "RECOVERED_UNCLEAN"
                assert health["health_version"] == 1 and health["has_unknown"] is True
        assert publish.media(library.root) == originals
        source.acknowledge()
        ack = recorder.stop(timeout=60)
        assert ack["state"] == "FINALIZED" and ack["frame_count"] == 480
        assert not recorder.worker_alive
        assert recorder._writer_error is None
        save(
            tmp_path,
            f"isolation-{case}",
            {
                "case": case,
                "held": hold,
                "events": events,
                "commits": state["commits"],
                "sql": state["sql"],
                "append_syncs": syncs[:2],
                "PCM_frames_before_release": 480,
                "actual_worker_ack": True,
                "health_recovery": result[0].get("health_recovery") if case == 7 else None,
            },
        )
    finally:
        release.set()
        if actor is not None:
            _join(actor)
        source.stop()
        recorder.join_writer()
        library.close()


def until(predicate, label, timeout=15):
    deadline = time.monotonic() + timeout
    while not predicate():
        assert time.monotonic() < deadline, label
        time.sleep(0.001)


def profile_case(tmp_path, patch, case):
    library = Library(tmp_path / f"profile-{case}")
    publish.prepare(library)
    library.create_session("content")
    jobs, content = JobStore(library.db_path), ContentStore(library)
    tracks = ("mic",) if case == 9 else ("mic", "system")
    recorders = [
        RecordingService(
            library, {"mic": AudioFormat(48000, 1)}, session_id="w0", source_managed=True
        ),
        RecordingService(
            library,
            {track: AudioFormat(48000, 1) for track in tracks},
            session_id="w1",
            source_managed=True,
        ),
    ]
    sources = [SyntheticSource(recorder) for recorder in recorders]
    watches = []
    accepted = [[], []]
    for recorder in recorders:
        recorder.start()
        watches.append(watch_append(patch, recorder))
    queue = library._sql_owner.coordinator
    events, active, pending_model, overtakes, entries, completions = [], {}, set(), [], {}, []
    armed, injection = [False], {}
    entered = threading.Event()
    # R16 (I10): the sampled PCM must lie inside the M1 hold by forced order, not by a
    # race between the sealers' real fsync time and a fixed one-second sleep.
    sampled = threading.Event()
    original_request, original_acquire, original_terminal = (
        queue.request,
        queue.try_acquire,
        queue._terminal_locked,
    )
    original_register = library.register_chunk
    in_register = {}
    warm_entered, warm_release = threading.Event(), threading.Event()
    original_seal = chunks_module.ChunkWriter.seal
    sealed = {}

    def seal(writer):
        started = time.monotonic()
        result = original_seal(writer)
        if writer.session_id in {"w0", "w1"}:
            capability = writer.capability
            assert capability is not None
            sealed[id(capability)] = (capability, started, time.monotonic())
        return result

    def request(*args, **kwargs):
        result = original_request(*args, **kwargs)
        if armed[0]:
            now = time.monotonic()
            events.append(("enqueue", result.ordinal, result.kind, now))
            if result.kind == "capture":
                assert result.proof.owner in recorders
                pending_model.add(result.ordinal)
                entry = in_register[threading.get_ident()]
                # FIX-R24: a capture request never expires (asserted on the test thread);
                # the original 5 s budget from register entry stays the performance bound.
                entry.update(
                    ordinal=result.ordinal,
                    enqueue=now,
                    deadline=entry["register_entry"] + 5.0,
                    request_deadline=result.deadline,
                )
                entries[result.ordinal] = entry
        return result

    def acquire(request):
        result = original_acquire(request)
        if result and armed[0]:
            now = time.monotonic()
            if request.kind != "capture" and pending_model:
                overtakes.append((request.ordinal, sorted(pending_model)))
            events.append(("grant", request.ordinal, request.kind, now))
            active[request.ordinal] = [request.kind, now, None]
        return result

    def terminal(request, state):
        was_active = queue._active is request
        result = original_terminal(request, state)
        if armed[0]:
            now = time.monotonic()
            events.append(
                ("return" if was_active else "terminal", request.ordinal, request.kind, now)
            )
            if was_active:
                if request.ordinal in active:
                    active[request.ordinal][2] = now
                if request.ordinal == injection.get("ordinal"):
                    injection["D_return"] = now
            pending_model.discard(request.ordinal)
        return result

    def register(capability):
        if case == 11 and capability.descriptor.session_id == "w1" and not warm_entered.is_set():
            # Establish the declared warm FIFO before timing M1. This barrier
            # precedes the real Library API/deadline; it changes no product clock.
            warm_entered.set()
            assert warm_release.wait(60), "warm setup holder must be explicitly released"
        seal_capability, seal_entry, seal_return = sealed[id(capability)]
        assert seal_capability is capability
        entry = {
            "sid": capability.descriptor.session_id,
            "entry": seal_entry,
            "seal_return": seal_return,
            "register_entry": time.monotonic(),
            "capability_id": id(capability),
        }
        in_register[threading.get_ident()] = entry
        try:
            result = original_register(capability)
            entry["done"] = time.monotonic()
            completions.append(entry)
            return result
        finally:
            in_register.pop(threading.get_ident(), None)

    patch.setattr(queue, "request", request)
    patch.setattr(queue, "try_acquire", acquire)
    patch.setattr(queue, "_terminal_locked", terminal)
    patch.setattr(library, "register_chunk", register)
    patch.setattr(chunks_module.ChunkWriter, "seal", seal)

    def cut(name):
        if name == "commit-entry" and not entered.is_set():
            current = library._sql_current.value.loan.request
            injection.update(
                ordinal=current.ordinal,
                D_grant_before_injection=True,
                D_grant=active[current.ordinal][1],
                requested_hold=4.0 if case == 11 else 1.0,
                inject_start=time.monotonic(),
            )
            injection["D_created"] = current.created
            entered.set()
            time.sleep(injection["requested_hold"])  # the requested hold stays a lower bound
            # R17 (U2P-R-13): from here on M1 only waits for the test's own in-hold sample.
            injection["requested_end"] = time.monotonic()
            if case != 11:
                # ... and the hold also lasts until the in-hold sample is taken. The
                # bound only ends a broken run; it is never a positive oracle.
                injection["sample_inside_hold"] = sampled.wait(60)
            injection["inject_end"] = time.monotonic()

    state = real_commit_cut(patch, library, "_finalize_session", cut)
    actors = []
    sample_free = []
    try:
        for index, source in enumerate(sources):
            selected_tracks = ("mic",) if index == 0 else tracks
            for first in range(0, 199, 20):
                end = min(first + 20, 199)
                rows = source.feed(range(first, end), selected_tracks)
                assert all(ok for _, _, ok in rows)
                accepted[index].extend(rows)
                expected_warm = end * len(selected_tracks)
                until(
                    lambda i=index, n=expected_warm: len(watches[i][1]) == n,
                    "warm actual PER_BLOCK appends before the next setup batch",
                )
        next_sequence = 200
        if case == 11:
            accepted[1].extend(sources[1].feed([199], tracks))
            wait(warm_entered, "real held sealer reaches pre-API warm barrier", SEALER_WAIT)
            capacity = recorders[1].seal_capacity  # DEF-G15-R3: C, not a literal 5
            while recorders[1]._seals.qsize() < capacity:
                rows = sources[1].feed(range(next_sequence, next_sequence + 10), tracks)
                assert all(ok for _, _, ok in rows)
                accepted[1].extend(rows)
                next_sequence += 10
                expected_warm = next_sequence * len(tracks)
                until(
                    lambda n=expected_warm: (
                        len(watches[1][1]) == n or recorders[1]._seals.qsize() == capacity
                    ),
                    "actual warm append/FIFO cut before the four-second input",
                    timeout=60,
                )
            sample_free.append(
                {
                    "at": "warm-before-M1",
                    "free": capacity - recorders[1]._seals.qsize(),
                    "queue": recorders[1]._queue.snapshot(),
                }
            )
            assert sample_free[-1]["free"] == 0
        # DEF-G15-R3 r5 (addendum r9 F5): the warm setup (C chunks in case 11) can outlast,
        # on a slow runner, the deletion-history authority audited when the Library opened;
        # M1's admission needs it current, so renew it as a management caller does.
        assert library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}
        armed[0] = True
        actors.append(_actor(lambda: library.finalize_unfinished("old")))
        wait(entered, "actual M1 native commit hold")
        actors.append(_actor(lambda: library.create_session("m2")))
        actors.append(_actor(lambda: library.create_session("m3")))
        if case == 11:
            warm_release.set()
        for index, source in enumerate(sources):
            if case == 11 and index == 1:
                continue  # This same endpoint was supplied during warm setup.
            selected_tracks = ("mic",) if index == 0 else tracks
            accepted[index].extend(source.feed([199], selected_tracks))
        until(
            lambda: {entry["sid"] for entry in entries.values()} == {"w0", "w1"},
            "two actual sealer requests under M1",
        )
        first_two = sorted(entries)
        assert len(first_two) == 2
        assert all(
            entries[ordinal]["enqueue"] >= injection["inject_start"] for ordinal in first_two
        )
        actors.append(_actor(lambda: jobs.create("STT", "hand-profile")))
        actors.append(
            _actor(lambda: content.create_transcript("content", [Segment("s1", 0, 1, "literal")]))
        )
        if case == 11:
            sample_free.append(
                {
                    "at": "warm-pressure",
                    "free": capacity - recorders[1]._seals.qsize(),
                    "queue": recorders[1]._queue.snapshot(),
                }
            )
            assert sample_free[-1]["free"] == 0
            pressure = sources[1].feed(range(next_sequence, next_sequence + 400), tracks)
            assert len(pressure) == 800
            accepted[1].extend(pressure)
        else:
            for index, source in enumerate(sources):
                selected_tracks = ("mic",) if index == 0 else tracks
                accepted[index].extend(source.feed([200], selected_tracks))
                until(
                    lambda i=index: any(seq == 200 for _, seq, _ in watches[i][1]),
                    "actual PCM while capture registration is pending",
                )
                sample_free.append(
                    {
                        "sid": recorders[index].session_id,
                        "free": recorders[index].seal_capacity - recorders[index]._seals.qsize(),
                        "queue": recorders[index]._queue.snapshot(),
                    }
                )
            assert "inject_end" not in injection
            # Structural, not timed: both capture registrations are still queued
            # behind the held M1 (neither was granted) when PCM was sampled.
            assert not any(ordinal in active for ordinal in first_two)
            injection["sampled_registrations_pending"] = list(first_two)
            sampled.set()
        for actor in actors:
            _join(actor)
        expected_full = 2 if case == 9 else 3
        if case != 11:
            until(
                lambda: len(completions) == expected_full,
                "every initial full chunk really registered",
            )
        armed[0] = False
        # Production M1 includes the legacy health UPDATE before its two state
        # transitions. This literal follows the BASE program, not observed data.
        old_row, old_events = publish.rows(library)
        assert old_row[:3] == ("FINALIZED", 4, 6)
        assert json.loads(old_row[3]) == [publish.CHUNK]
        assert old_events == publish.EVENTS_NEW
        old_health = library.capture_health("old")
        assert old_health["run_status"] == "RECOVERED_UNCLEAN" and old_health["health_version"] == 1
        assert overtakes == []
        assert injection["D_return"] >= injection["inject_end"]
        if case != 11:
            assert injection["sample_inside_hold"] is True
        # Evidence only (no wall-clock assertion): the requested hold is a sleep lower bound.
        injection["hold_seconds"] = injection["inject_end"] - injection["inject_start"]
        injection["test_extension_seconds"] = injection["inject_end"] - injection["requested_end"]
        assert all(entries[q]["enqueue"] < injection["D_return"] for q in first_two)
        samples = []
        for ordinal, entry in sorted(entries.items()):
            if "done" not in entry:
                continue
            own = active[ordinal]
            assert own[0] == "capture" and own[2] is not None
            ahead = [
                segment
                for key, segment in active.items()
                if key != ordinal
                and segment[0] == "capture"
                and segment[2] is not None
                and segment[2] > entry["enqueue"]
                and segment[1] < own[1]
            ]
            leading_M = [
                segment
                for segment in active.values()
                if segment[0] != "capture"
                and segment[2] is not None
                and segment[1] <= entry["enqueue"] < segment[2]
            ]
            assert len(leading_M) <= 1
            delta_raw = leading_M[0][2] - entry["enqueue"] if leading_M else 0.0
            # R17 (U2P-R-13): the hold the test itself adds after the requested hold,
            # [requested_end, inject_end], is measured on its own. Only its part after
            # this request's enqueue is removed from the delta judged below; the requested
            # hold, M1's own commit/return and the handoff stay in it. The event partition
            # (residual) keeps the raw wait, so the extension never moves into r.
            extension = 0.0
            if leading_M and leading_M[0] is active.get(injection["ordinal"]):
                extension = max(
                    0.0,
                    injection["inject_end"] - max(injection["requested_end"], entry["enqueue"]),
                )
            assert 0.0 <= extension <= delta_raw
            delta = delta_raw - extension
            gamma = sum(segment[2] - max(segment[1], entry["enqueue"]) for segment in ahead)
            own_service = own[2] - own[1]
            elapsed = entry["done"] - entry["entry"]
            residual = elapsed - delta_raw - gamma - own_service
            assert residual >= 0, "measured event partition, never clamp"
            samples.append(
                {
                    **entry,
                    "delta": delta,
                    "delta_raw": delta_raw,
                    "test_hold_extension": extension,
                    "gamma": gamma,
                    "s_own": own_service,
                    "E": elapsed,
                    "r": residual,
                    "seal_seconds": entry["seal_return"] - entry["entry"],
                    "pre_API_seconds": entry["register_entry"] - entry["entry"],
                }
            )
        measured = {
            "case": case,
            "injection": injection,
            "events": events,
            "samples": samples,
            "overtakes": overtakes,
            "sampled_free": sample_free,
            "sealers": 2,
            "n_ahead_budget": 1,
            "requested_packet_profile": "480frames/48k/mono/10ms, chunk96000,FIFO5,queue256",
            "accepted": accepted,
            "original_busy_budget": 5.0,
            "E_scope": "actual same-capability seal start through registration return",
        }
        if case != 11:
            assert len(samples) == expected_full
            s_cap = max(sample["s_own"] for sample in samples)
            s_own = s_cap
            residual = max(sample["r"] for sample in samples)
            gamma_bound = s_cap
            independent_delta_ok = all(sample["delta"] <= 1.5 for sample in samples)
            E_max = 1.5 + gamma_bound + s_own + residual
            b, rate = (1, 0.5) if case == 9 else (2, 1.0)
            required = b + math.ceil(rate * E_max)
            measured.update(
                s_cap=s_cap,
                s_own=s_own,
                r=residual,
                gamma_bound=gamma_bound,
                independent_delta_ok=independent_delta_ok,
                E_max=E_max,
                b=b,
                arrival_rate=rate,
                F_required=required,
                F=5,
                FIFO_ok=required <= 5,
                registered_in_original_deadline=all(s["done"] <= s["deadline"] for s in samples),
            )
            save(tmp_path, f"profile-{case}-before-gate", measured)
            assert all(sample["request_deadline"] is None for sample in samples)
            assert independent_delta_ok, "PERFORMANCE_DELTA_EXCEEDS_1_5; no r reassignment"
            assert required <= 5, "PERFORMANCE_FIFO_INSUFFICIENT"
            assert all(sample["done"] <= sample["deadline"] for sample in samples)
        else:
            measured.update(
                limit_only=True,
                no_loss_guarantee=False,
                negative_ack_while_M_held=True,
                actual_register_failures=[
                    type(recorder._writer_error).__name__ if recorder._writer_error else None
                    for recorder in recorders
                ],
            )
        outcomes = []
        for index, (recorder, source) in enumerate(zip(recorders, sources, strict=True)):
            source.acknowledge()
            recorder.join_writer()
            if recorder.storage_failed:
                assert case == 11
                with pytest.raises(
                    RecordingError, match="STOP_REQUIRES_ACTIVE_SESSION|STORAGE_FAILED"
                ):
                    recorder.stop(timeout=60)
                outcomes.append({"finalized": False, "storage_failed": True})
            else:
                result = recorder.stop(timeout=60)
                assert result["state"] == "FINALIZED"
                chunks = library.chunks(recorder.session_id)
                rows = []
                for chunk in chunks:
                    directory = library.root / chunk.relative_path
                    assert (directory / "audio.pcm").read_bytes() == PCM * chunk.block_count
                    rows.extend(
                        (chunk.track_id, json.loads(line)["metadata"]["sequence"])
                        for line in (directory / "blocks.jsonl").read_bytes().splitlines()
                    )
                assert sorted(rows) == sorted(
                    (track, seq) for track, seq, ok in accepted[index] if ok
                )
                outcomes.append(
                    {
                        "finalized": True,
                        "stored": rows,
                        "accepted": sum(ok for _, _, ok in accepted[index]),
                        "rejected": sum(not ok for _, _, ok in accepted[index]),
                        "actual_worker_ack": not recorder.worker_alive,
                    }
                )
        measured["outcomes"] = outcomes
        save(tmp_path, f"profile-{case}", measured)
        assert state["commits"] >= 1
    finally:
        warm_release.set()
        sampled.set()  # a failed run must not keep the injected M1 hold open
        for source in sources:
            source.stop()
        # DEF-G15-R3 r5 (addendum r9 F6): every actor is joined and every recorder's workers
        # are stopped before an actor failure is raised; a failed row leaves no worker behind.
        failures = []
        for actor in actors:
            try:
                _join(actor)
            except AssertionError as error:
                failures.append(error)
        for recorder in recorders:
            recorder.join_writer()
        content.close()
        jobs.close()
        library.close()
        if failures:
            raise failures[0]


def acknowledgement_case(tmp_path, patch, case):
    library = Library(tmp_path / f"ack-{case}")
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="live", source_managed=True
    )
    source = SyntheticSource(recorder)
    recorder.start()
    entered, release, registered = threading.Event(), threading.Event(), threading.Event()
    capabilities, events = [], []
    original = library.register_chunk

    def register(capability):
        capabilities.append(capability)
        events.append(("REG_ENTRY", time.monotonic()))
        entered.set()
        wait(release, "real sealer registration hold")
        result = original(capability)
        events.append(("REG_DONE", time.monotonic()))
        registered.set()
        return result

    patch.setattr(library, "register_chunk", register)
    actor = None
    try:
        assert source.feed([0]) == [("mic", 0, True)]
        source.acknowledge()
        events.append(("SOURCE_STOP_RETURN", time.monotonic()))
        actor = _actor(
            lambda: recorder.pause(timeout=5) if case == 12 else recorder.stop(timeout=0.05)
        )
        wait(entered, "actual consumer drain hands the partial writer to sealer", SEALER_WAIT)
        assert not registered.is_set()
        assert issued_descriptor(capabilities[0], library.root) is not None
        assert library.chunks("live") == []
        state = recorder.capture_control_state()
        assert state[1:] == (True, True, False)
        if case == 12:
            assert actor[0].is_alive() and actor[1] == []
        else:
            actor[0].join(5)
            assert not actor[0].is_alive()
            assert actor[1] == [] and len(actor[2]) == 1
            assert type(actor[2][0]) is RecordingError
            assert actor[2][0].args == ("WRITER_ACK_PENDING",)
            assert recorder.worker_alive
            assert library._lock_file is not None
        events.append(("ACK_PENDING", time.monotonic()))
        release.set()
        if case == 12:
            _join(actor)
            assert library.get_session("live").state.value == "PAUSED"
        else:
            recorder.join_writer()
        assert registered.is_set()
        assert issued_descriptor(capabilities[0], library.root) is None
        result = recorder.stop(timeout=60)
        assert result["state"] == "FINALIZED" and result["frame_count"] == 480
        assert recorder.capture_control_state()[1:] == (True, True, True)
        assert not recorder.worker_alive
        events.append(("FINAL_ACK", time.monotonic()))
        save(
            tmp_path,
            f"ack-{case}",
            {
                "events": events,
                "actual_producer_threads": len(source.threads),
                "source_stopped": source.stopped,
                "actual_final_ack": True,
            },
        )
    finally:
        release.set()
        source.stop()
        if actor is not None:
            actor[0].join(15)
            assert not actor[0].is_alive()
        recorder.join_writer()
        library.close()


def _health_quiet(patch, recorder):
    """G-P08b r2 (P08bI-01): count the recorder's health opportunities from the start, so
    the coordinator-empty oracle can pause them and wait for one already in flight."""
    active = [0]
    real = recorder._checkpoint_health

    def counted(*, force=False):
        active[0] += 1
        try:
            return real(force=force)
        finally:
            active[0] -= 1

    patch.setattr(recorder, "_checkpoint_health", counted)

    def pause():
        saved = tuple(
            getattr(recorder, name, None)
            for name in ("_next_resolve_attempt", "_next_defer_retry", "_last_checkpoint")
        )
        for name in ("_next_resolve_attempt", "_next_defer_retry", "_last_checkpoint"):
            setattr(recorder, name, float("inf"))
        until(lambda: active[0] == 0, "an in-flight recorder health operation ended")

        def resume():
            for name, value in zip(
                ("_next_resolve_attempt", "_next_defer_retry", "_last_checkpoint"),
                saved,
                strict=True,
            ):
                setattr(recorder, name, value)

        return resume

    return pause


def _coordinator_requests(library):
    """Snapshot (ordinal, kind, state, thread) of every pending coordinator request."""
    names = {thread.ident: thread.name for thread in threading.enumerate()}
    coordinator = library._sql_owner.coordinator
    with coordinator._condition:
        return {
            key: (request.ordinal, request.kind, request.state, names.get(request.thread))
            for key, request in coordinator._requests.items()
        }


def health_case(tmp_path, patch):
    library = Library(tmp_path / "health")
    library.create_session("blocker")
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="live", source_managed=True
    )
    source = SyntheticSource(recorder)
    quiet = _health_quiet(patch, recorder)
    recorder.start()
    watch = watch_append(patch, recorder)
    events = []
    try:
        with manager_held(library):
            recorder._last_checkpoint = time.monotonic() - 2
            assert source.feed([0]) == [("mic", 0, True)]
            wait(watch[0], "actual PCM must finish while opportunistic D is unavailable")
            until(lambda: recorder._health_deferred, "RAM debt follows real try-only refusal")
            connection = sqlite3.connect(library.db_path.as_uri() + "?mode=ro", uri=True, timeout=0)
            try:
                raw = json.loads(
                    connection.execute(
                        "SELECT capture_health FROM sessions WHERE session_id='live'"
                    ).fetchone()[0]
                )
                assert raw.get("deferred_run_id") is None
                assert (
                    connection.execute(
                        "SELECT status FROM capture_health_runs WHERE session_id='live'"
                    ).fetchone()[0]
                    == "OPEN"
                )
            finally:
                connection.close()
            assert recorder._pending_health_markers == {recorder._capture_run_id}
            events.append("RAM_DEFERRED_NOT_DURABLE")
            assert source.feed([1]) == [("mic", 1, True)]
            until(lambda: len(watch[1]) == 2, "PCM continues after ancillary refusal")
            assert not recorder.storage_failed
        # Each lower try boundary uses the actual resource mutex; no SQL/result
        # is stubbed. The locks are deterministic finite contention seams.
        resources = [
            library._sql_h._mutex,
            library._sql_gate("live")._mutex,
            library._sql_owner._slots["W"].mutex,
        ]
        # No concurrent recorder health operation may enter the oracle's window below.
        resume_health = quiet()
        for label, lock in zip(("H", "K", "C"), resources, strict=True):
            with lock:
                before = time.monotonic()
                with pytest.raises(StateConflict, match="HEALTH_WRITE_DEFERRED"):
                    recorder._health_call(library.capture_health, "live", for_capture=True)
                events.append({"try": label, "elapsed": time.monotonic() - before})
            pending = _coordinator_requests(library)
            assert pending == {}, pending
        # Initial ROOT cut is in a different thread; this is not RLock reentry.
        with library._mutex:
            actor = _actor(
                lambda: recorder._health_call(library.capture_health, "live", for_capture=True)
            )
            actor[0].join(2)
            assert not actor[0].is_alive()
            assert len(actor[2]) == 1 and isinstance(actor[2][0], StateConflict)
            assert actor[2][0].args == ("HEALTH_WRITE_DEFERRED",)
        events.append("ROOT_TRY_RETURNED_WITHOUT_WAIT")
        resume_health()
        source.acknowledge()
        result = recorder.stop(timeout=60)
        assert result["state"] == "FINALIZED"
        assert result["frame_count"] == 960
        assert recorder.capture_control_state()[1:] == (True, True, True)
        assert recorder._pending_health_markers == set()
        assert not library.capture_health_pending("live")
        save(
            tmp_path,
            "health",
            {
                "events": events,
                "worker_ack": True,
                "actual_frames": 960,
                "RAM_is_not_durable": True,
            },
        )
    finally:
        source.stop()
        recorder.join_writer()
        library.close()


@pytest.mark.parametrize("case", range(1, 15), ids=[f"G04-HU2-I{i:02d}" for i in range(1, 15)])
def test_management_isolation(case, tmp_path, monkeypatch):
    if case <= 8:
        isolation_cut(tmp_path, monkeypatch, case)
    elif case <= 11:
        profile_case(tmp_path, monkeypatch, case)
    elif case <= 13:
        acknowledgement_case(tmp_path, monkeypatch, case)
    else:
        health_case(tmp_path, monkeypatch)


@pytest.mark.parametrize("case", range(1, 13), ids=[f"G04-HU2-D{i:02d}" for i in range(1, 13)])
def test_management_deadline(case, tmp_path, monkeypatch):
    if case in (1, 8):
        # R17 (U2P-R-14): D08 runs each forced order of fence vs. marking as its own row.
        for order in (None,) if case == 1 else ("mark-first", "fence-first"):
            with monkeypatch.context() as subpatch:
                proof_deadline_subtrace(tmp_path, subpatch, 1 if case == 1 else 2, order=order)
    with monkeypatch.context() as patch:
        registration_case(tmp_path, patch, case)
    if case == 12:
        with monkeypatch.context() as patch:
            registration_case(tmp_path, patch, case, timeout_ms=1000)


class OwnedLock:
    """Transparent ownership observation on the actual existing mutex."""

    def __init__(self, native):
        self.native, self.owner = native, None

    def acquire(self, *args, **kwargs):
        result = self.native.acquire(*args, **kwargs)
        if result:
            self.owner = threading.get_ident()
        return result

    def release(self):
        self.owner = None
        return self.native.release()

    def __enter__(self):
        self.acquire()
        return self

    def __exit__(self, *_args):
        self.release()

    def _is_owned(self):
        return self.owner == threading.get_ident()


def test_management_lane_map_audit(tmp_path, monkeypatch):
    # This is the approved historical map, not a newly counted product oracle.
    references = json.loads(_F03_HAND_RAW)
    assert hashlib.sha256(_F03_HAND_RAW.encode("ascii")).hexdigest() == _F03_HAND_SHA
    assert len(references) == 318
    assert len({(row["file"], row["line"], row["call"]) for row in references}) == 307
    source_root = Path(library_module.__file__).resolve().parents[2]
    for filename in {row["file"] for row in references}:
        source = source_root / filename.removeprefix("src/")
        names = {
            node.name
            for node in ast.walk(ast.parse(source.read_text("utf8")))
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
        }
        for row in references:
            if row["file"] == filename:
                assert row["function"].split(".")[-1] in names
    armed, library_ref, gate_ref = [False], [], []
    counts, rejections = Counter(), []
    globals_lock = OwnedLock(coordination._guard)
    writers_lock = OwnedLock(chunks_module._writers_lock)
    monkeypatch.setattr(coordination, "_guard", globals_lock)
    monkeypatch.setattr(chunks_module, "_writers_lock", writers_lock)

    def outside(operation):
        if not armed[0]:
            return
        library = library_ref[0]
        locks = [
            ("ROOT", library._sql_root_owned()),
            ("G", globals_lock._is_owned()),
            ("W", writers_lock._is_owned()),
            ("gate", gate_ref[0]._is_owned()),
        ]
        for label, owned in locks:
            if owned:
                rejections.append(label)
                raise AssertionError("NATIVE_SQL_UNDER_" + label)
        counts[operation] += 1

    class Cursor(sqlite3.Cursor):
        def execute(self, sql, parameters=()):
            outside("execute")
            return super().execute(sql, parameters)

        def executescript(self, script):
            outside("executescript")
            return super().executescript(script)

        def fetchone(self):
            outside("fetchone")
            return super().fetchone()

        def fetchall(self):
            outside("fetchall")
            return super().fetchall()

        def fetchmany(self, size=None):
            outside("fetchmany")
            return super().fetchmany() if size is None else super().fetchmany(size)

        def __next__(self):
            outside("next")
            return super().__next__()

        def close(self):
            outside("cursor.close")
            return super().close()

    class Connection(sqlite3.Connection):
        def cursor(self, factory=Cursor):
            outside("cursor")
            return super().cursor(factory)

        def execute(self, sql, parameters=()):
            cursor = self.cursor()
            try:
                return cursor.execute(sql, parameters)
            except BaseException:
                cursor.close()
                raise

        def executescript(self, script):
            cursor = self.cursor()
            try:
                return cursor.executescript(script)
            except BaseException:
                cursor.close()
                raise

        def commit(self):
            outside("commit")
            return super().commit()

        def rollback(self):
            outside("rollback")
            return super().rollback()

        def close(self):
            outside("connection.close")
            return super().close()

    native_connect = sqlite3.connect

    def connect(*args, **kwargs):
        assert "factory" not in kwargs
        return native_connect(*args, factory=Connection, **kwargs)

    monkeypatch.setattr(sqlite3, "connect", connect)
    library = Library(tmp_path / "audit")
    jobs, content = JobStore(library.db_path), ContentStore(library)
    recorder = RecordingService(
        library, {"mic": AudioFormat(48000, 1)}, session_id="capture", source_managed=True
    )
    source = SyntheticSource(recorder)
    gate = OwnedLock(recorder._gate)
    recorder._gate = gate
    library_ref.append(library)
    gate_ref.append(gate)
    recorder.start()
    connection = sqlite3.connect(library.db_path.as_uri() + "?mode=ro", uri=True)
    try:
        armed[0] = True
        for label, lock in [
            ("ROOT", library._mutex),
            ("G", globals_lock),
            ("W", writers_lock),
            ("gate", gate),
        ]:
            with lock, pytest.raises(AssertionError, match="NATIVE_SQL_UNDER_" + label):
                connection.execute("SELECT 1")
        assert rejections == ["ROOT", "G", "W", "gate"]
        rejections.clear()
        assert connection.execute("SELECT 1").fetchone()[0] == 1
        library.create_session("content")
        assert jobs.create("STT", "hand-audit").kind == "STT"
        content.create_transcript("content", [Segment("s1", 0, 1, "literal")])
        assert all(ok for _, _, ok in source.feed(range(200)))
        source.acknowledge()
        # CI-TIMING-06: 200 blocks through the audited sqlite factory can take a slow runner
        # longer than stop()'s default 5 s to drain; a real stall still fails at 60 s.
        result = recorder.stop(timeout=60.0)
        assert result["state"] == "FINALIZED" and result["frame_count"] == 96000
        assert rejections == []
        assert counts["execute"] > 0 and counts["fetchone"] > 0
        assert counts["commit"] > 0
        # U2P-R-16: product R closes, each phase on its own (the probe is counted apart).
        # A store read transaction exposes its R through _raw(), so it is never kept idle
        # and closes now, during operation, outside ROOT/G/W/gate.
        operating = counts["connection.close"]
        assert len(content.list_revisions("content")) == 1  # the transcript created above
        operational_closes = counts["connection.close"] - operating
        assert operational_closes > 0 and rejections == []
        # A Library read view keeps its plain reader idle until the store closes.
        assert library.get_session("content").session_id == "content"
        idle = list(library._sql_owner._idle_readers)
        assert idle
        save(
            tmp_path,
            "lane-audit",
            {
                "historical_multiset": 318,
                "historical_unique": 307,
                "dynamic_outside_positive": dict(counts),
                "operational_r_closes": operational_closes,
                "idle_readers_before_close": len(idle),
                "negative_controls": ["ROOT", "G", "W", "gate"],
                "new_formal_nodes": 0,
            },
        )
    finally:
        source.stop()
        recorder.join_writer()
        before_probe = counts["connection.close"]
        connection.close()  # the test's own probe: audited (armed), counted apart
        probe_closes = counts["connection.close"] - before_probe
        closing = counts["connection.close"]
        content.close()
        jobs.close()
        library.close()
        store_closes = counts["connection.close"] - closing
    # R17 (U2P-R-12): idle R readers stay open until their store closes; those closes
    # (still audited: armed) ran outside ROOT/G/W/gate, and they did run (U2P-R-16).
    assert rejections == [] and probe_closes == 1
    assert store_closes >= len(idle) and all(_closed_connection(item) for item in idle)


def _closed_connection(connection):
    try:
        connection.execute("SELECT 1")
    except sqlite3.ProgrammingError:
        return True
    return False


# Approved plan-r4 historical source map, not product-generated expected data.
_F03_HAND_RAW = '[{"ordinal":1,"file":"src/recoryn/storage/chunks.py","function":"ChunkWriter._prepare","line":647,"call":"stream.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":2,"file":"src/recoryn/storage/chunks.py","function":"ChunkWriter._close_files","line":695,"call":"stream.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":3,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":284,"call":"sqlite3.connect(self.db_path, timeout=5, check_same_thread=False)","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":4,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":288,"call":"connection.execute(\\n                \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'sessions\'\\"\\n            ).fetchone()","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":5,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":288,"call":"connection.execute(\\n                \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'sessions\'\\"\\n            )","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":6,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":293,"call":"connection.execute(\\"PRAGMA journal_mode=WAL\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":7,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":294,"call":"connection.execute(\\"PRAGMA synchronous=FULL\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":8,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":295,"call":"connection.execute(\\"PRAGMA foreign_keys=ON\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":9,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":296,"call":"connection.executescript(\\"\\"\\"\\n                BEGIN IMMEDIATE;\\n                CREATE TABLE IF NOT EXISTS sessions (\\n                    session_id TEXT PRIMARY KEY, state TEXT NOT NULL, state_version INTEGER NOT NULL,\\n                    ge","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":10,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":382,"call":"self.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":11,"file":"src/recoryn/storage/library.py","function":"Library.__init__","line":388,"call":"self.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":12,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":461,"call":"connection.execute(\\"BEGIN\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":13,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":462,"call":"connection.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":14,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":462,"call":"connection.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":15,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":464,"call":"connection.execute(\\n                    \\"SELECT session_id,generation,status FROM deleted_sessions\\"\\n                )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":16,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":482,"call":"connection.execute(\\"SELECT session_id,generation FROM sessions\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":17,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":495,"call":"connection.execute(\\n                            \\"SELECT session_id FROM storage_visible_sessions\\"\\n                        )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":18,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":504,"call":"connection.execute(\\n                        \\"SELECT session_id FROM storage_pending_deletions\\"\\n                    )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":19,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":508,"call":"connection.rollback()","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":20,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":536,"call":"connection.execute(\\"PRAGMA busy_timeout=0\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":21,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":543,"call":"connection.execute(\\n                                        \\"INSERT OR IGNORE INTO storage_pending_deletions VALUES(?)\\",\\n                                        (sid,),\\n                                    )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":22,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":548,"call":"connection.execute(\\n                                        \\"DELETE FROM storage_pending_deletions WHERE session_id=?\\",\\n                                        (sid,),\\n                                    )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":23,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":553,"call":"connection.execute(\\"PRAGMA busy_timeout=5000\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":24,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":564,"call":"connection.execute(\\"PRAGMA busy_timeout=0\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":25,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":572,"call":"connection.execute(\\n                                        \\"DELETE FROM storage_visible_sessions WHERE session_id=?\\",\\n                                        (sid,),\\n                                    )","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":26,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":577,"call":"connection.execute(\\n                                            \\"INSERT OR IGNORE INTO storage_visible_sessions \\"\\n                                            \\"SELECT session_id FROM sessions WHERE session_id=? \\"\\n                            ","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":27,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":584,"call":"connection.execute(\\"PRAGMA busy_timeout=5000\\")","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":28,"file":"src/recoryn/storage/library.py","function":"Library._job_authority_state","line":737,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":29,"file":"src/recoryn/storage/library.py","function":"Library._job_authority_state","line":737,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":30,"file":"src/recoryn/storage/library.py","function":"Library._job_authority_state","line":740,"call":"self._db.execute(\\n            \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":31,"file":"src/recoryn/storage/library.py","function":"Library._job_authority_state","line":740,"call":"self._db.execute(\\n            \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":32,"file":"src/recoryn/storage/library.py","function":"Library._acquire_lock","line":784,"call":"stream.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":33,"file":"src/recoryn/storage/library.py","function":"Library._check_version","line":796,"call":"self._db.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":34,"file":"src/recoryn/storage/library.py","function":"Library._check_version","line":796,"call":"self._db.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":35,"file":"src/recoryn/storage/library.py","function":"Library._transaction","line":804,"call":"connection.execute(\\"BEGIN IMMEDIATE\\")","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":36,"file":"src/recoryn/storage/library.py","function":"Library._transaction","line":807,"call":"connection.commit()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":37,"file":"src/recoryn/storage/library.py","function":"Library._transaction","line":809,"call":"connection.rollback()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":38,"file":"src/recoryn/storage/library.py","function":"Library._db_intent","line":995,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":39,"file":"src/recoryn/storage/library.py","function":"Library._db_intent","line":995,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":40,"file":"src/recoryn/storage/library.py","function":"Library._writer_intent","line":1027,"call":"connection.execute(\\n                    \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\",\\n                    (session_id,),\\n                ).fetchone()","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":41,"file":"src/recoryn/storage/library.py","function":"Library._writer_intent","line":1027,"call":"connection.execute(\\n                    \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\",\\n                    (session_id,),\\n                )","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":42,"file":"src/recoryn/storage/library.py","function":"Library._deletion_history","line":1101,"call":"connection.execute(\\n                \\"SELECT session_id,generation,status FROM deleted_sessions\\"\\n            )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":43,"file":"src/recoryn/storage/library.py","function":"Library.create_session","line":1275,"call":"connection.execute(\\n                        \\"INSERT INTO sessions(session_id,state,state_version) VALUES(?,?,0)\\",\\n                        (session_id, SessionState.CREATED.value),\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":44,"file":"src/recoryn/storage/library.py","function":"Library.get_session","line":1287,"call":"self._db.execute(\\n                \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":45,"file":"src/recoryn/storage/library.py","function":"Library.get_session","line":1287,"call":"self._db.execute(\\n                \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":46,"file":"src/recoryn/storage/library.py","function":"Library.sessions_page","line":1371,"call":"self._db.execute(\\n                \\"SELECT version FROM storage_catalog_meta WHERE singleton=1\\"\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":47,"file":"src/recoryn/storage/library.py","function":"Library.sessions_page","line":1371,"call":"self._db.execute(\\n                \\"SELECT version FROM storage_catalog_meta WHERE singleton=1\\"\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":48,"file":"src/recoryn/storage/library.py","function":"Library.sessions_page","line":1390,"call":"self._db.execute(\\n                \\"SELECT s.session_id,s.state,s.state_version FROM storage_visible_sessions v \\"\\n                \\"JOIN sessions s ON s.session_id=v.session_id \\"\\n                \\"WHERE v.session_id>? ORDER BY v.session_id LIM","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":49,"file":"src/recoryn/storage/library.py","function":"Library.sessions_page","line":1390,"call":"self._db.execute(\\n                \\"SELECT s.session_id,s.state,s.state_version FROM storage_visible_sessions v \\"\\n                \\"JOIN sessions s ON s.session_id=v.session_id \\"\\n                \\"WHERE v.session_id>? ORDER BY v.session_id LIM","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":50,"file":"src/recoryn/storage/library.py","function":"Library._event","line":1431,"call":"connection.execute(\\n            \\"INSERT INTO storage_events(session_id,kind,state_version) VALUES(?,?,?)\\",\\n            (session_id, kind, version),\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":51,"file":"src/recoryn/storage/library.py","function":"Library._admit_session","line":1466,"call":"self._db.execute(\\n            \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":52,"file":"src/recoryn/storage/library.py","function":"Library._admit_session","line":1466,"call":"self._db.execute(\\n            \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":53,"file":"src/recoryn/storage/library.py","function":"Library._manifest_current","line":1548,"call":"self._db.execute(\\n            \\"SELECT generation,state_version FROM sessions WHERE session_id=?\\", (sid,)\\n        ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":54,"file":"src/recoryn/storage/library.py","function":"Library._manifest_current","line":1548,"call":"self._db.execute(\\n            \\"SELECT generation,state_version FROM sessions WHERE session_id=?\\", (sid,)\\n        )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":55,"file":"src/recoryn/storage/library.py","function":"Library.transition","line":1562,"call":"connection.execute(\\n                    \\"\\"\\"UPDATE sessions SET state=?,state_version=?,generation=generation+1,\\n                                      manifest_sync_pending=1 WHERE session_id=?\\"\\"\\",\\n                    (changed.state.value, c","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":56,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1608,"call":"connection.execute(\\n                    \\"SELECT descriptor FROM chunks WHERE chunk_id=?\\", (descriptor.chunk_id,)\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":57,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1608,"call":"connection.execute(\\n                    \\"SELECT descriptor FROM chunks WHERE chunk_id=?\\", (descriptor.chunk_id,)\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":58,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1616,"call":"connection.execute(\\n                    \\"SELECT state FROM sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":59,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1616,"call":"connection.execute(\\n                    \\"SELECT state FROM sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":60,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1625,"call":"connection.execute(\\n                    \\"SELECT 1 FROM chunks WHERE session_id=? \\"\\n                    \\"AND json_extract(descriptor,\'$.track_id\')=? \\"\\n                    \\"AND json_extract(descriptor,\'$.epoch_id\')=? \\"\\n                    \\"AN","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":61,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1625,"call":"connection.execute(\\n                    \\"SELECT 1 FROM chunks WHERE session_id=? \\"\\n                    \\"AND json_extract(descriptor,\'$.track_id\')=? \\"\\n                    \\"AND json_extract(descriptor,\'$.epoch_id\')=? \\"\\n                    \\"AN","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":62,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1641,"call":"connection.execute(\\n                    \\"INSERT INTO chunks VALUES(?,?,?,?)\\",\\n                    (descriptor.chunk_id, descriptor.session_id, descriptor.relative_path, encoded),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":63,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk.attempt","line":1645,"call":"connection.execute(\\n                    \\"UPDATE sessions SET generation=generation+1,manifest_sync_pending=1 \\"\\n                    \\"WHERE session_id=?\\",\\n                    (descriptor.session_id,),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":64,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1652,"call":"self._db.execute(\\"PRAGMA busy_timeout\\").fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":65,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1652,"call":"self._db.execute(\\"PRAGMA busy_timeout\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":66,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1659,"call":"connection.execute(\\"PRAGMA busy_timeout\\").fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":67,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1659,"call":"connection.execute(\\"PRAGMA busy_timeout\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":68,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1660,"call":"connection.execute(\\"PRAGMA busy_timeout=0\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":69,"file":"src/recoryn/storage/library.py","function":"Library.register_chunk","line":1664,"call":"connection.execute(f\\"PRAGMA busy_timeout={previous_timeout}\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":70,"file":"src/recoryn/storage/library.py","function":"Library._chunk_rows","line":1704,"call":"self._db.execute(\\n                \\"SELECT descriptor FROM chunks WHERE session_id=? ORDER BY rowid\\", (session_id,)\\n            )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":71,"file":"src/recoryn/storage/library.py","function":"Library.record_capture_health","line":1736,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":72,"file":"src/recoryn/storage/library.py","function":"Library.record_capture_health","line":1736,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":73,"file":"src/recoryn/storage/library.py","function":"Library.record_capture_health","line":1758,"call":"connection.execute(\\n                    \\"UPDATE sessions SET capture_health=?,generation=generation+1,\\"\\n                    \\"manifest_sync_pending=1 WHERE session_id=?\\",\\n                    (encoded.decode(\\"utf-8\\"), session_id),\\n           ","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":74,"file":"src/recoryn/storage/library.py","function":"Library._health_transaction","line":1768,"call":"connection.execute(\\"PRAGMA busy_timeout\\").fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":75,"file":"src/recoryn/storage/library.py","function":"Library._health_transaction","line":1768,"call":"connection.execute(\\"PRAGMA busy_timeout\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":76,"file":"src/recoryn/storage/library.py","function":"Library._health_transaction","line":1769,"call":"connection.execute(\\"PRAGMA busy_timeout=0\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":77,"file":"src/recoryn/storage/library.py","function":"Library._health_transaction","line":1774,"call":"connection.execute(f\\"PRAGMA busy_timeout={timeout}\\")","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":78,"file":"src/recoryn/storage/library.py","function":"Library.defer_capture_health","line":1794,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":79,"file":"src/recoryn/storage/library.py","function":"Library.defer_capture_health","line":1794,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":80,"file":"src/recoryn/storage/library.py","function":"Library.defer_capture_health","line":1800,"call":"connection.execute(\\n                    \\"UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?\\",\\n                    (body, session_id),\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":81,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_pending","line":1828,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id,),\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":82,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_pending","line":1828,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id,),\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":83,"file":"src/recoryn/storage/library.py","function":"Library.capture_health","line":1839,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":84,"file":"src/recoryn/storage/library.py","function":"Library.capture_health","line":1839,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":85,"file":"src/recoryn/storage/library.py","function":"Library.capture_health","line":1846,"call":"self._db.execute(\\n                    \\"SELECT capture_run_id FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\'\\",\\n                    (session_id,),\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":86,"file":"src/recoryn/storage/library.py","function":"Library._health_authority","line":1914,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":87,"file":"src/recoryn/storage/library.py","function":"Library._health_authority","line":1914,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":88,"file":"src/recoryn/storage/library.py","function":"Library._health_input","line":1933,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":89,"file":"src/recoryn/storage/library.py","function":"Library._health_input","line":1933,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":90,"file":"src/recoryn/storage/library.py","function":"Library._health_input","line":1943,"call":"self._db.execute(\\n                \\"SELECT COUNT(*),MAX(health_version),MIN(schema_version),MAX(schema_version) FROM capture_health_runs WHERE session_id=?\\",\\n                (session_id,),\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":91,"file":"src/recoryn/storage/library.py","function":"Library._health_input","line":1943,"call":"self._db.execute(\\n                \\"SELECT COUNT(*),MAX(health_version),MIN(schema_version),MAX(schema_version) FROM capture_health_runs WHERE session_id=?\\",\\n                (session_id,),\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":92,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2021,"call":"self._db.execute(\\n                    \\"SELECT payload FROM capture_health_events WHERE session_id=? AND capture_run_id=(SELECT capture_run_id FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? ORDER BY rowid DESC LIMIT 1) ORD","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":93,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2021,"call":"self._db.execute(\\n                    \\"SELECT payload FROM capture_health_events WHERE session_id=? AND capture_run_id=(SELECT capture_run_id FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? ORDER BY rowid DESC LIMIT 1) ORD","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":94,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2052,"call":"self._db.execute(\\n                \\"SELECT checkpoint_seq,status,payload FROM capture_health_runs WHERE session_id=? AND capture_run_id=?\\",\\n                (session_id, run_id),\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":95,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2052,"call":"self._db.execute(\\n                \\"SELECT checkpoint_seq,status,payload FROM capture_health_runs WHERE session_id=? AND capture_run_id=?\\",\\n                (session_id, run_id),\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":96,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2057,"call":"self._db.execute(\\n                    \\"SELECT payload,digest FROM capture_health_events WHERE session_id=? AND event_id=?\\",\\n                    (session_id, event[\\"event_id\\"]),\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":97,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2057,"call":"self._db.execute(\\n                    \\"SELECT payload,digest FROM capture_health_events WHERE session_id=? AND event_id=?\\",\\n                    (session_id, event[\\"event_id\\"]),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":98,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2103,"call":"self._db.execute(\\n                    \\"SELECT event_id FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind=?\\",\\n                    (session_id, event[\\"gap_id\\"], event[\\"kind\\"]),\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":99,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2103,"call":"self._db.execute(\\n                    \\"SELECT event_id FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind=?\\",\\n                    (session_id, event[\\"gap_id\\"], event[\\"kind\\"]),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":100,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2108,"call":"self._db.execute(\\n                        \\"SELECT payload FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind=\'OPEN\'\\",\\n                        (session_id, event[\\"gap_id\\"]),\\n                    ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":101,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2108,"call":"self._db.execute(\\n                        \\"SELECT payload FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind=\'OPEN\'\\",\\n                        (session_id, event[\\"gap_id\\"]),\\n                    )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":102,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2231,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id, run_id),\\n                ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":103,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2231,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id, run_id),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":104,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2257,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":105,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2257,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":106,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2264,"call":"connection.execute(\\n                        \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n                    ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":107,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2264,"call":"connection.execute(\\n                        \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":108,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2269,"call":"connection.execute(\\n                        \\"UPDATE sessions SET state=?,state_version=? WHERE session_id=?\\",\\n                        (changed.state.value, changed.state_version, session_id),\\n                    )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":109,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2274,"call":"connection.execute(\\n                    \\"INSERT INTO capture_health_runs VALUES(?,?,2,?,?,?,?) ON CONFLICT(session_id,capture_run_id) DO UPDATE SET health_version=excluded.health_version,checkpoint_seq=excluded.checkpoint_seq,status=exclude","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":110,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2279,"call":"connection.execute(\\n                        \\"INSERT INTO capture_health_tracks VALUES(?,?,?,?,?) ON CONFLICT(session_id,capture_run_id,track_id,epoch_id) DO UPDATE SET payload=excluded.payload\\",\\n                        (session_id, run_id, ","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":111,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2284,"call":"connection.execute(\\n                        \\"INSERT OR IGNORE INTO capture_health_events VALUES(?,?,?,?,?,?,?,?)\\",\\n                        (\\n                            session_id,\\n                            event[\\"event_id\\"],\\n            ","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":112,"file":"src/recoryn/storage/library.py","function":"Library._store_health","line":2297,"call":"connection.execute(\\n                    \\"UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?\\",\\n                    (projection_body.decode(), session_id),\\n                )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":113,"file":"src/recoryn/storage/library.py","function":"Library._resolve_capture_health_deferred","line":2326,"call":"self._db.execute(\\n                \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                (session_id,),\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":114,"file":"src/recoryn/storage/library.py","function":"Library._resolve_capture_health_deferred","line":2326,"call":"self._db.execute(\\n                \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                (session_id,),\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":115,"file":"src/recoryn/storage/library.py","function":"Library._resolve_capture_health_deferred","line":2331,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":116,"file":"src/recoryn/storage/library.py","function":"Library._resolve_capture_health_deferred","line":2331,"call":"self._db.execute(\\n                \\"SELECT capture_health FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":117,"file":"src/recoryn/storage/library.py","function":"Library._resolve_capture_health_deferred","line":2338,"call":"connection.execute(\\n                        \\"UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?\\",\\n                        (body, session_id),\\n                    )","proposed_lane_rank":"W for genuine capture/health context; M/L for explicit management context; helper inherits existing loan","receiver_and_guard_rule":"register original deadline; health complete try-only; no root-held SQL or lease wait; health authority is not generic management permission"},{"ordinal":118,"file":"src/recoryn/storage/library.py","function":"Library._recover_capture_health","line":2357,"call":"self._db.execute(\\n                    \\"SELECT schema_version,status,payload FROM capture_health_runs WHERE session_id=? ORDER BY capture_run_id\\",\\n                    (session_id,),\\n                ).fetchall()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":119,"file":"src/recoryn/storage/library.py","function":"Library._recover_capture_health","line":2357,"call":"self._db.execute(\\n                    \\"SELECT schema_version,status,payload FROM capture_health_runs WHERE session_id=? ORDER BY capture_run_id\\",\\n                    (session_id,),\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":120,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2578,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,payload,status,health_version,schema_version FROM capture_health_runs WHERE session_id=? AND capture_run_id>? ORDER BY capture_run_id LIMIT ?\\",\\n                        (sessio","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":121,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2578,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,payload,status,health_version,schema_version FROM capture_health_runs WHERE session_id=? AND capture_run_id>? ORDER BY capture_run_id LIMIT ?\\",\\n                        (sessio","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":122,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2584,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,track_id,epoch_id,payload FROM capture_health_tracks WHERE session_id=? AND (capture_run_id,track_id,epoch_id)>(?,?,?) ORDER BY capture_run_id,track_id,epoch_id LIMIT ?\\",\\n    ","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":123,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2584,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,track_id,epoch_id,payload FROM capture_health_tracks WHERE session_id=? AND (capture_run_id,track_id,epoch_id)>(?,?,?) ORDER BY capture_run_id,track_id,epoch_id LIMIT ?\\",\\n    ","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":124,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2590,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,ordinal,event_id,payload,gap_id,kind,digest FROM capture_health_events WHERE session_id=? AND (capture_run_id,ordinal,event_id)>(?,?,?) ORDER BY capture_run_id,ordinal,event_i","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":125,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2590,"call":"self._db.execute(\\n                        \\"SELECT capture_run_id,ordinal,event_id,payload,gap_id,kind,digest FROM capture_health_events WHERE session_id=? AND (capture_run_id,ordinal,event_id)>(?,?,?) ORDER BY capture_run_id,ordinal,event_i","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":126,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2618,"call":"self._db.execute(\\n                            \\"SELECT 1 FROM capture_health_tracks WHERE session_id=? AND capture_run_id=? AND track_id=? AND epoch_id=?\\",\\n                            (session_id, event.capture_run_id, event.track_id, event.","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":127,"file":"src/recoryn/storage/library.py","function":"Library.capture_health_details","line":2618,"call":"self._db.execute(\\n                            \\"SELECT 1 FROM capture_health_tracks WHERE session_id=? AND capture_run_id=? AND track_id=? AND epoch_id=?\\",\\n                            (session_id, event.capture_run_id, event.track_id, event.","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":128,"file":"src/recoryn/storage/library.py","function":"Library._manifest","line":2691,"call":"self._db.execute(\\n                \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":129,"file":"src/recoryn/storage/library.py","function":"Library._manifest","line":2691,"call":"self._db.execute(\\n                \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"explicit caller L/M/W or supplied Job/Content loan; readonly writer check must use R, not hidden default L","receiver_and_guard_rule":"same thread/token nested reuse; typed root snapshots must not invoke SQL helpers; no implicit context routing"},{"ordinal":130,"file":"src/recoryn/storage/library.py","function":"Library.write_manifest","line":2736,"call":"connection.execute(\\n                        \\"UPDATE sessions SET manifest_sync_pending=0 \\"\\n                        \\"WHERE session_id=? AND generation=?\\",\\n                        (session_id, manifest[\\"generation\\"]),\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":131,"file":"src/recoryn/storage/library.py","function":"Library._finalize_session","line":2820,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id,),\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":132,"file":"src/recoryn/storage/library.py","function":"Library._finalize_session","line":2820,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM capture_health_runs WHERE session_id=? AND status=\'OPEN\' LIMIT 1\\",\\n                    (session_id,),\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":133,"file":"src/recoryn/storage/library.py","function":"Library._finalize_session","line":2849,"call":"connection.execute(\\n                            \\"UPDATE sessions SET state=?,state_version=?,finalized_chunks=?,\\"\\n                            \\"generation=generation+1,manifest_sync_pending=1 WHERE session_id=?\\",\\n                            ","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":134,"file":"src/recoryn/storage/library.py","function":"Library._recover_session","line":3116,"call":"connection.execute(\\n                            \\"UPDATE sessions SET manifest_sync_pending=1 WHERE session_id=?\\",\\n                            (session_id,),\\n                        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":135,"file":"src/recoryn/storage/library.py","function":"Library._inventory","line":3178,"call":"self._db.execute(\\n                \\"SELECT session_id,state,state_version FROM sessions ORDER BY session_id\\"\\n            ).fetchall()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":136,"file":"src/recoryn/storage/library.py","function":"Library._inventory","line":3178,"call":"self._db.execute(\\n                \\"SELECT session_id,state,state_version FROM sessions ORDER BY session_id\\"\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":137,"file":"src/recoryn/storage/library.py","function":"Library._inventory","line":3191,"call":"self._db.execute(\\n                        \\"SELECT chunk_id FROM chunks WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":138,"file":"src/recoryn/storage/library.py","function":"Library.finalize_unfinished","line":3260,"call":"self._db.execute(\\n                    \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":139,"file":"src/recoryn/storage/library.py","function":"Library.finalize_unfinished","line":3260,"call":"self._db.execute(\\n                    \\"SELECT state,state_version FROM sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":140,"file":"src/recoryn/storage/library.py","function":"Library.finalize_unfinished","line":3273,"call":"self._db.execute(\\n                        \\"SELECT finalized_chunks,manifest_sync_pending FROM sessions \\"\\n                        \\"WHERE session_id=?\\",\\n                        (session_id,),\\n                    ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":141,"file":"src/recoryn/storage/library.py","function":"Library.finalize_unfinished","line":3273,"call":"self._db.execute(\\n                        \\"SELECT finalized_chunks,manifest_sync_pending FROM sessions \\"\\n                        \\"WHERE session_id=?\\",\\n                        (session_id,),\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":142,"file":"src/recoryn/storage/library.py","function":"Library._deletion_record","line":3364,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":143,"file":"src/recoryn/storage/library.py","function":"Library._deletion_record","line":3364,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":144,"file":"src/recoryn/storage/library.py","function":"Library.pending_deletions","line":3401,"call":"self._db.execute(\\n                        \\"SELECT session_id FROM storage_pending_deletions \\"\\n                        \\"WHERE session_id>? ORDER BY session_id LIMIT 128\\",\\n                        (after,),\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":145,"file":"src/recoryn/storage/library.py","function":"Library.pending_deletions","line":3409,"call":"self._db.execute(\\n                        \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                    ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":146,"file":"src/recoryn/storage/library.py","function":"Library.pending_deletions","line":3409,"call":"self._db.execute(\\n                        \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":147,"file":"src/recoryn/storage/library.py","function":"Library._stage_intent","line":3685,"call":"self._db.execute(\\n                    \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":148,"file":"src/recoryn/storage/library.py","function":"Library._stage_intent","line":3685,"call":"self._db.execute(\\n                    \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":149,"file":"src/recoryn/storage/library.py","function":"Library._deletion_complete","line":3712,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":150,"file":"src/recoryn/storage/library.py","function":"Library._deletion_complete","line":3712,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":151,"file":"src/recoryn/storage/library.py","function":"Library._deletion_complete","line":3717,"call":"self._db.execute(\\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,)).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":152,"file":"src/recoryn/storage/library.py","function":"Library._deletion_complete","line":3717,"call":"self._db.execute(\\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,))","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":153,"file":"src/recoryn/storage/library.py","function":"Library._project_intent","line":3771,"call":"connection.execute(\\n                \\"INSERT INTO deleted_sessions VALUES(?,?,\'DELETE_PENDING\') \\"\\n                \\"ON CONFLICT(session_id) DO UPDATE SET generation=excluded.generation\\",\\n                (session_id, generation),\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":154,"file":"src/recoryn/storage/library.py","function":"Library._project_intent","line":3776,"call":"connection.execute(\\n                \\"UPDATE sessions SET generation=? WHERE session_id=?\\", (generation, session_id)\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":155,"file":"src/recoryn/storage/library.py","function":"Library._project_intent","line":3779,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":156,"file":"src/recoryn/storage/library.py","function":"Library._project_intent","line":3779,"call":"self._db.execute(\\n            \\"SELECT generation,status FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":157,"file":"src/recoryn/storage/library.py","function":"Library._project_intent_retry","line":3792,"call":"connection.execute(\\"PRAGMA busy_timeout=0\\")","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":158,"file":"src/recoryn/storage/library.py","function":"Library._project_intent_retry","line":3805,"call":"connection.execute(\\"PRAGMA busy_timeout=5000\\")","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":159,"file":"src/recoryn/storage/library.py","function":"Library._progress_deletion","line":3833,"call":"self._db.execute(\\n                    \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":160,"file":"src/recoryn/storage/library.py","function":"Library._progress_deletion","line":3833,"call":"self._db.execute(\\n                    \\"SELECT generation FROM sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":161,"file":"src/recoryn/storage/library.py","function":"Library._progress_deletion","line":3876,"call":"self._db.execute(\\n                    \\"SELECT generation FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n                ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":162,"file":"src/recoryn/storage/library.py","function":"Library._progress_deletion","line":3876,"call":"self._db.execute(\\n                    \\"SELECT generation FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n                )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":163,"file":"src/recoryn/storage/library.py","function":"Library._remove_and_seal.cleanup","line":3917,"call":"connection.execute(\\"DELETE FROM chunks WHERE session_id=?\\", (session_id,))","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":164,"file":"src/recoryn/storage/library.py","function":"Library._remove_and_seal.cleanup","line":3918,"call":"connection.execute(\\n                        \\"DELETE FROM storage_events WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":165,"file":"src/recoryn/storage/library.py","function":"Library._remove_and_seal.cleanup","line":3921,"call":"connection.execute(\\"DELETE FROM sessions WHERE session_id=?\\", (session_id,))","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":166,"file":"src/recoryn/storage/library.py","function":"Library._remove_and_seal.cleanup","line":3922,"call":"connection.execute(\\n                        \\"UPDATE deleted_sessions SET status=\'DELETED_LOCAL\',generation=? \\"\\n                        \\"WHERE session_id=?\\",\\n                        (generation, session_id),\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":167,"file":"src/recoryn/storage/library.py","function":"Library._remove_and_seal.cleanup","line":3927,"call":"connection.execute(\\n                        \\"DELETE FROM storage_pending_deletions WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":168,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3941,"call":"db.execute(\\n            \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'jobs\'\\"\\n        ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":169,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3941,"call":"db.execute(\\n            \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'jobs\'\\"\\n        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":170,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3946,"call":"db.execute(\\n            \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'job_sessions\'\\"\\n        ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":171,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3946,"call":"db.execute(\\n            \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'job_sessions\'\\"\\n        )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":172,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3950,"call":"db.execute(\\n                \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'job_local_readers\'\\"\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":173,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3950,"call":"db.execute(\\n                \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'job_local_readers\'\\"\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":174,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3956,"call":"db.execute(\\n                        \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                        \\"JOIN job_local_readers USING(job_id) WHERE job_local_readers.active=1 \\"\\n                        \\"AND \\" + scope + \\" LIMIT","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":175,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3956,"call":"db.execute(\\n                        \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                        \\"JOIN job_local_readers USING(job_id) WHERE job_local_readers.active=1 \\"\\n                        \\"AND \\" + scope + \\" LIMIT","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":176,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3966,"call":"db.execute(\\n                        \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                        \\"LEFT JOIN job_local_readers USING(job_id) \\"\\n                        \\"WHERE jobs.state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANC","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":177,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3966,"call":"db.execute(\\n                        \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                        \\"LEFT JOIN job_local_readers USING(job_id) \\"\\n                        \\"WHERE jobs.state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANC","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":178,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3980,"call":"db.execute(\\n                    \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                    \\"WHERE jobs.state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANCELLED\') \\"\\n                    \\"AND (job_sessions.session_id IS NULL OR job_se","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":179,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3980,"call":"db.execute(\\n                    \\"SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) \\"\\n                    \\"WHERE jobs.state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANCELLED\') \\"\\n                    \\"AND (job_sessions.session_id IS NULL OR job_se","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":180,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3990,"call":"db.execute(\\n                \\"SELECT 1 FROM jobs WHERE state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANCELLED\') LIMIT 1\\"\\n            ).fetchone()","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":181,"file":"src/recoryn/storage/library.py","function":"Library._active_jobs","line":3990,"call":"db.execute(\\n                \\"SELECT 1 FROM jobs WHERE state NOT IN (\'SUCCEEDED\',\'FAILED\',\'CANCELLED\') LIMIT 1\\"\\n            )","proposed_lane_rank":"M management/read snapshot except explicit genuine capture W context; D admission before H/K/C for writes","receiver_and_guard_rule":"finalize/recover/deletion/manifest/health preserve caller context; S before D, deletion phase returns C/K/H/D before removal S; publish guard under root only"},{"ordinal":182,"file":"src/recoryn/storage/library.py","function":"Library.close","line":4001,"call":"self._authority.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":183,"file":"src/recoryn/storage/library.py","function":"Library.close","line":4010,"call":"self._connection.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":184,"file":"src/recoryn/storage/library.py","function":"Library.close","line":4026,"call":"stream.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":185,"file":"src/recoryn/storage/library.py","function":"Library.__exit__","line":4038,"call":"self.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":186,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":128,"call":"connection.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":187,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":128,"call":"connection.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":188,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":130,"call":"connection.execute(\\n                    \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'deleted_sessions\'\\"\\n                ).fetchone()","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":189,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":130,"call":"connection.execute(\\n                    \\"SELECT 1 FROM sqlite_master WHERE type=\'table\' AND name=\'deleted_sessions\'\\"\\n                )","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":190,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":135,"call":"connection.execute(\\n                        \\"SELECT generation FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n                    ).fetchone()","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":191,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":135,"call":"connection.execute(\\n                        \\"SELECT generation FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n                    )","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"},{"ordinal":192,"file":"src/recoryn/storage/_safe.py","function":"open_file","line":169,"call":"os.close(fd)","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":193,"file":"src/recoryn/app/recording.py","function":"RecordingService._begin_epoch","line":314,"call":"self._queue.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":194,"file":"src/recoryn/app/recording.py","function":"RecordingService._begin_epoch","line":329,"call":"self._queue.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":195,"file":"src/recoryn/app/recording.py","function":"RecordingService._consume","line":722,"call":"pending.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":196,"file":"src/recoryn/app/recording.py","function":"RecordingService._drain","line":786,"call":"self._queue.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":197,"file":"src/recoryn/app/recording.py","function":"RecordingService.join_writer","line":926,"call":"self._queue.close()","proposed_lane_rank":"NON_DB media/OS handle or worker lifecycle; no connection lane","receiver_and_guard_rule":"actual receiver must remain media/worker; preserve sync/ACK; wait outside root. Unexpected DB receiver requires scope report."},{"ordinal":198,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":104,"call":"sqlite3.connect(\\n            db_path, timeout=5.0, isolation_level=None, check_same_thread=False\\n        )","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":199,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":109,"call":"self._db.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":200,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":109,"call":"self._db.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":201,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":112,"call":"self._db.execute(\\"PRAGMA foreign_keys=ON\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":202,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":113,"call":"self._db.execute(\\"PRAGMA journal_mode=WAL\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":203,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":114,"call":"self._db.execute(\\"PRAGMA synchronous=FULL\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":204,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":115,"call":"self._db.executescript(\\"\\"\\"\\n                BEGIN IMMEDIATE;\\n                CREATE TABLE IF NOT EXISTS jobs (\\n                    job_id TEXT PRIMARY KEY, kind TEXT NOT NULL, input_key TEXT NOT NULL,\\n                    state TEXT NOT NULL,","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":205,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__init__","line":164,"call":"self._db.close()","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":206,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.__exit__","line":173,"call":"self.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":207,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.close","line":186,"call":"self._db.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":208,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._transaction","line":193,"call":"self._db.execute(\\"BEGIN IMMEDIATE\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":209,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._transaction","line":196,"call":"self._db.execute(\\"COMMIT\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":210,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._transaction","line":198,"call":"self._db.execute(\\"ROLLBACK\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":211,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction","line":207,"call":"self._db.execute(\\n                \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":212,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction","line":207,"call":"self._db.execute(\\n                \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":213,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction","line":211,"call":"self._db.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":214,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction","line":211,"call":"self._db.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":215,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction.transaction","line":216,"call":"self._db.execute(\\n                    \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n                ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":216,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_transaction.transaction","line":216,"call":"self._db.execute(\\n                    \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n                )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":217,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._get","line":247,"call":"self._db.execute(\\"SELECT * FROM jobs WHERE job_id=?\\", (job_id,)).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":218,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._get","line":247,"call":"self._db.execute(\\"SELECT * FROM jobs WHERE job_id=?\\", (job_id,))","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":219,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._event","line":274,"call":"self._db.execute(\\n            \\"INSERT INTO events(job_id, attempt_id, state, fence, state_version) VALUES(?,?,?,?,?)\\",\\n            (job_id, job.attempt_id, job.state.value, job.fence, job.state_version),\\n        )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":220,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":287,"call":"self._db.execute(\\n                    \\"SELECT job_id FROM job_create_receipts WHERE request_job_id=?\\", (job_id,)\\n                ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":221,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":287,"call":"self._db.execute(\\n                    \\"SELECT job_id FROM job_create_receipts WHERE request_job_id=?\\", (job_id,)\\n                )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":222,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":295,"call":"self._db.execute(\\n                \\"SELECT job_id FROM jobs WHERE kind=? AND input_key=? AND state NOT IN (\'FAILED\',\'CANCELLED\')\\",\\n                (kind, input_key),\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":223,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":295,"call":"self._db.execute(\\n                \\"SELECT job_id FROM jobs WHERE kind=? AND input_key=? AND state NOT IN (\'FAILED\',\'CANCELLED\')\\",\\n                (kind, input_key),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":224,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":302,"call":"self._db.execute(\\n                        \\"INSERT INTO job_create_receipts(request_job_id,job_id) VALUES(?,?)\\",\\n                        (job_id, job.job_id),\\n                    )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":225,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":308,"call":"self._db.execute(\\n                \\"INSERT INTO jobs(job_id,kind,input_key,state) VALUES(?,?,?,?)\\",\\n                (new_id, kind, input_key, JobState.QUEUED.value),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":226,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.create","line":312,"call":"self._db.execute(\\n                \\"INSERT INTO job_create_receipts(request_job_id,job_id) VALUES(?,?)\\",\\n                (new_id, new_id),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":227,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.claim","line":324,"call":"self._db.execute(\\n                \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job_id,)\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":228,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.claim","line":324,"call":"self._db.execute(\\n                \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":229,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.claim","line":342,"call":"self._db.execute(\\n                \\"INSERT INTO attempts(attempt_id,job_id,attempt_no,state,fence,owner) VALUES(?,?,?,?,?,?)\\",\\n                (\\n                    attempt.attempt_id,\\n                    job_id,\\n                    attempt.","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":230,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.claim","line":353,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=\'RUNNING\', fence=?, attempt_count=?, attempt_id=?, owner=?, \\"\\n                \\"error_code=NULL, blocked_reason=NULL, state_version=state_version+1 WHERE job_id=?\\",\\n                (at","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":231,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.claim","line":358,"call":"self._db.execute(\\n                \\"INSERT INTO job_local_readers VALUES(?,?,?,0) ON CONFLICT(job_id) DO UPDATE SET \\"\\n                \\"attempt_id=excluded.attempt_id,fence=excluded.fence,active=0\\",\\n                (job_id, attempt.attempt_id","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":232,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_identity","line":375,"call":"self._db.execute(\\n            \\"SELECT r.active FROM job_local_readers r JOIN attempts a \\"\\n            \\"ON a.attempt_id=r.attempt_id WHERE r.job_id=? AND r.attempt_id=? AND r.fence=? \\"\\n            \\"AND a.job_id=r.job_id AND a.fence=r.fence A","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":233,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_identity","line":375,"call":"self._db.execute(\\n            \\"SELECT r.active FROM job_local_readers r JOIN attempts a \\"\\n            \\"ON a.attempt_id=r.attempt_id WHERE r.job_id=? AND r.attempt_id=? AND r.fence=? \\"\\n            \\"AND a.job_id=r.job_id AND a.fence=r.fence A","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":234,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.reader_started","line":395,"call":"self._db.execute(\\n                \\"UPDATE job_local_readers SET active=1 WHERE job_id=?\\", (attempt.job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":235,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.reader_finished","line":408,"call":"self._db.execute(\\n                \\"UPDATE job_local_readers SET active=0 WHERE job_id=?\\", (attempt.job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":236,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.local_reader_active","line":418,"call":"self._db.execute(\\n                \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job_id,)\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":237,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.local_reader_active","line":418,"call":"self._db.execute(\\n                \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":238,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.mark_remote_intent","line":435,"call":"self._db.execute(\\n                \\"INSERT OR IGNORE INTO job_remote_intents VALUES(?,?,?,?)\\",\\n                (attempt.attempt_id, reservation_id, attempt.job_id, attempt.fence),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":239,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.cancel","line":459,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=?, cancel_requested=1, fence=fence+1, \\"\\n                \\"state_version=state_version+1 WHERE job_id=?\\",\\n                (state.value, job_id),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":240,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.block_pending","line":486,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=\'BLOCKED\',blocked_reason=?,error_code=?,owner=NULL,\\"\\n                \\"fence=fence+1,state_version=state_version+1 WHERE job_id=?\\",\\n                (reason, error_code, job_id),\\n      ","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":241,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_inactive","line":499,"call":"self._db.execute(\\n            \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job.job_id,)\\n        ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":242,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_inactive","line":499,"call":"self._db.execute(\\n            \\"SELECT active FROM job_local_readers WHERE job_id=?\\", (job.job_id,)\\n        )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":243,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_inactive","line":507,"call":"self._db.execute(\\n                \\"SELECT state FROM attempts WHERE attempt_id=? AND job_id=?\\",\\n                (job.attempt_id, job.job_id),\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":244,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._reader_inactive","line":507,"call":"self._db.execute(\\n                \\"SELECT state FROM attempts WHERE attempt_id=? AND job_id=?\\",\\n                (job.attempt_id, job.job_id),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":245,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.resume","line":539,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=\'QUEUED\',blocked_reason=NULL,error_code=NULL,owner=NULL, \\"\\n                \\"fence=fence+1,state_version=state_version+1 WHERE job_id=?\\",\\n                (job_id,),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":246,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.bind_session","line":567,"call":"self._db.execute(\\n                \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":247,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.bind_session","line":567,"call":"self._db.execute(\\n                \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":248,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.bind_session","line":574,"call":"self._db.execute(\\"INSERT INTO job_sessions VALUES(?,?)\\", (job_id, session_id))","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":249,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.list_for_session","line":581,"call":"self._db.execute(\\n                \\"SELECT j.job_id FROM jobs j JOIN job_sessions s \\"\\n                \\"ON j.job_id=s.job_id WHERE s.session_id=? ORDER BY j.rowid\\",\\n                (session_id,),\\n            ).fetchall()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":250,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.list_for_session","line":581,"call":"self._db.execute(\\n                \\"SELECT j.job_id FROM jobs j JOIN job_sessions s \\"\\n                \\"ON j.job_id=s.job_id WHERE s.session_id=? ORDER BY j.rowid\\",\\n                (session_id,),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":251,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":589,"call":"self._db.execute(\\n            \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n        ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":252,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":589,"call":"self._db.execute(\\n            \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (job_id,)\\n        )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":253,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":595,"call":"self._db.execute(\\"SELECT name FROM sqlite_master WHERE type=\'table\'\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":254,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":599,"call":"self._db.execute(\\n                \\"SELECT 1 FROM deleted_sessions WHERE session_id=?\\", (row[0],)\\n            ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":255,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":599,"call":"self._db.execute(\\n                \\"SELECT 1 FROM deleted_sessions WHERE session_id=?\\", (row[0],)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":256,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":607,"call":"self._db.execute(\\"SELECT 1 FROM sessions WHERE session_id=?\\", (row[0],)).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":257,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._session_live","line":607,"call":"self._db.execute(\\"SELECT 1 FROM sessions WHERE session_id=?\\", (row[0],))","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":258,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._finish","line":640,"call":"self._db.execute(\\n            \\"UPDATE attempts SET state=\'SUCCEEDED\', result_ref=? WHERE attempt_id=?\\",\\n            (result_ref, attempt_id),\\n        )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":259,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._finish","line":644,"call":"self._db.execute(\\n            \\"UPDATE jobs SET state=\'SUCCEEDED\', result_ref=?, owner=NULL, \\"\\n            \\"state_version=state_version+1 WHERE job_id=?\\",\\n            (result_ref, job_id),\\n        )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":260,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._publish_with","line":754,"call":"self._db.execute(\\n                \\"CREATE TABLE IF NOT EXISTS job_checkpoints (\\"\\n                \\"job_id TEXT NOT NULL REFERENCES jobs(job_id), attempt_id TEXT NOT NULL, \\"\\n                \\"result_ref TEXT NOT NULL, UNIQUE(job_id,result_ref)","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":261,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._publish_with","line":759,"call":"self._db.execute(\\n                \\"INSERT OR IGNORE INTO job_checkpoints VALUES(?,?,?)\\",\\n                (job_id, attempt_id, result_ref),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":262,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._publish_with","line":763,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state_version=state_version+1 WHERE job_id=?\\", (job_id,)\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":263,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._ack_cancelled","line":778,"call":"self._db.execute(\\n                \\"UPDATE attempts SET state=? WHERE attempt_id=? AND state=\'RUNNING\'\\",\\n                (\\"CANCELLED\\" if outcome_known else \\"UNKNOWN\\", attempt.attempt_id),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":264,"file":"src/recoryn/jobs/__init__.py","function":"JobStore._ack_cancelled","line":782,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=?, blocked_reason=?, owner=NULL, \\"\\n                \\"state_version=state_version+1 WHERE job_id=?\\",\\n                (\\n                    \\"CANCELLED\\" if outcome_known else \\"BLOCKED\\",\\n ","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":265,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.fail","line":825,"call":"self._db.execute(\\n                \\"UPDATE attempts SET state=?, error_code=? WHERE attempt_id=?\\",\\n                (attempt_state.value, error_code, attempt_id),\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":266,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.fail","line":829,"call":"self._db.execute(\\n                \\"UPDATE jobs SET state=?, error_code=?, blocked_reason=?, owner=NULL, \\"\\n                \\"fence=fence+1, state_version=state_version+1 WHERE job_id=?\\",\\n                (state.value, error_code, reason, job_i","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":267,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":849,"call":"self._db.execute(\\"UPDATE job_local_readers SET active=0 WHERE active=1\\")","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":268,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":850,"call":"self._db.execute(\\n                    \\"INSERT OR IGNORE INTO job_local_readers \\"\\n                    \\"SELECT j.job_id,a.attempt_id,a.fence,0 FROM jobs j \\"\\n                    \\"JOIN attempts a ON a.attempt_id=j.attempt_id AND a.job_id=j.job_","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":269,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":856,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM job_local_readers WHERE active=1 LIMIT 1\\"\\n                ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":270,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":856,"call":"self._db.execute(\\n                    \\"SELECT 1 FROM job_local_readers WHERE active=1 LIMIT 1\\"\\n                )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":271,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":862,"call":"self._db.execute(\\n                \\"SELECT job_id FROM jobs WHERE state IN (\'RUNNING\',\'CANCEL_REQUESTED\') ORDER BY job_id\\"\\n            ).fetchall()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":272,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":862,"call":"self._db.execute(\\n                \\"SELECT job_id FROM jobs WHERE state IN (\'RUNNING\',\'CANCEL_REQUESTED\') ORDER BY job_id\\"\\n            )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":273,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":868,"call":"self._db.execute(\\n                        \\"SELECT 1 FROM job_remote_intents WHERE job_id=? AND attempt_id=? LIMIT 1\\",\\n                        (job.job_id, job.attempt_id),\\n                    ).fetchone()","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":274,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":868,"call":"self._db.execute(\\n                        \\"SELECT 1 FROM job_remote_intents WHERE job_id=? AND attempt_id=? LIMIT 1\\",\\n                        (job.job_id, job.attempt_id),\\n                    )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":275,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":890,"call":"self._db.execute(\\n                    \\"UPDATE attempts SET state=? WHERE attempt_id=? AND state=\'RUNNING\'\\",\\n                    (attempt_state.value, job.attempt_id),\\n                )","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":276,"file":"src/recoryn/jobs/__init__.py","function":"JobStore.recover_abandoned","line":894,"call":"self._db.execute(\\n                    \\"UPDATE jobs SET state=?, blocked_reason=?, owner=NULL, fence=fence+1, \\"\\n                    \\"state_version=state_version+1 WHERE job_id=?\\",\\n                    (state.value, reason, job.job_id),\\n      ","proposed_lane_rank":"Job D -> H/K -> C -> root guard; actual Job write/read context; nested publisher reuses supplied C","receiver_and_guard_rule":"standalone physical DB has its own D/C but no Library authority; supplied callbacks cannot reacquire Library SQL; authorizer finally preserved"},{"ordinal":277,"file":"src/recoryn/content/store.py","function":"ContentStore.__init__","line":286,"call":"sqlite3.connect(\\n                library.db_path, timeout=5, isolation_level=None, check_same_thread=False\\n            )","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":278,"file":"src/recoryn/content/store.py","function":"ContentStore.__init__","line":292,"call":"self._db.execute(\\"PRAGMA foreign_keys=ON\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":279,"file":"src/recoryn/content/store.py","function":"ContentStore.__init__","line":293,"call":"self._db.execute(\\"PRAGMA synchronous=FULL\\")","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":280,"file":"src/recoryn/content/store.py","function":"ContentStore.__init__","line":294,"call":"self._db.executescript(\\"\\"\\"\\n                    BEGIN IMMEDIATE;\\n                    CREATE TABLE IF NOT EXISTS content_revisions (\\n                        revision_id TEXT PRIMARY KEY,\\n                        session_id TEXT NOT NULL REFERE","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":281,"file":"src/recoryn/content/store.py","function":"ContentStore.__init__","line":325,"call":"self._db.close()","proposed_lane_rank":"L bootstrap owner initialization; D-before-write; PRAGMA/schema unchanged","receiver_and_guard_rule":"one owner, before borrowers, no second Library; native connection setup outside root"},{"ordinal":282,"file":"src/recoryn/content/store.py","function":"ContentStore._check_version","line":331,"call":"connection.execute(\\"PRAGMA user_version\\").fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":283,"file":"src/recoryn/content/store.py","function":"ContentStore._check_version","line":331,"call":"connection.execute(\\"PRAGMA user_version\\")","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":284,"file":"src/recoryn/content/store.py","function":"ContentStore.close","line":341,"call":"self._db.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":285,"file":"src/recoryn/content/store.py","function":"ContentStore.__exit__","line":349,"call":"self.close()","proposed_lane_rank":"OWNER_CLOSE: CLOSING under root, native close/drain outside root, then retire/OS owner release","receiver_and_guard_rule":"no close ACK or OS lock release before all live loans terminal"},{"ordinal":286,"file":"src/recoryn/content/store.py","function":"ContentStore._transaction","line":356,"call":"self._db.execute(\\"BEGIN IMMEDIATE\\")","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":287,"file":"src/recoryn/content/store.py","function":"ContentStore._transaction","line":359,"call":"self._db.execute(\\"COMMIT\\")","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":288,"file":"src/recoryn/content/store.py","function":"ContentStore._transaction","line":361,"call":"self._db.execute(\\"ROLLBACK\\")","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":289,"file":"src/recoryn/content/store.py","function":"ContentStore._live","line":372,"call":"connection.execute(\\n            \\"SELECT 1 FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":290,"file":"src/recoryn/content/store.py","function":"ContentStore._live","line":372,"call":"connection.execute(\\n            \\"SELECT 1 FROM deleted_sessions WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":291,"file":"src/recoryn/content/store.py","function":"ContentStore._live","line":377,"call":"connection.execute(\\n                \\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,)\\n            ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":292,"file":"src/recoryn/content/store.py","function":"ContentStore._live","line":377,"call":"connection.execute(\\n                \\"SELECT 1 FROM sessions WHERE session_id=?\\", (session_id,)\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":293,"file":"src/recoryn/content/store.py","function":"ContentStore._selection","line":388,"call":"connection.execute(\\n            \\"SELECT transcript_id,summary_id FROM content_selections WHERE session_id=?\\",\\n            (session_id,),\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":294,"file":"src/recoryn/content/store.py","function":"ContentStore._selection","line":388,"call":"connection.execute(\\n            \\"SELECT transcript_id,summary_id FROM content_selections WHERE session_id=?\\",\\n            (session_id,),\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":295,"file":"src/recoryn/content/store.py","function":"ContentStore._selection_versions","line":396,"call":"connection.execute(\\n            \\"SELECT transcript_version,summary_version FROM content_selections WHERE session_id=?\\",\\n            (session_id,),\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":296,"file":"src/recoryn/content/store.py","function":"ContentStore._selection_versions","line":396,"call":"connection.execute(\\n            \\"SELECT transcript_version,summary_version FROM content_selections WHERE session_id=?\\",\\n            (session_id,),\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":297,"file":"src/recoryn/content/store.py","function":"ContentStore._requested_settings","line":404,"call":"connection.execute(\\n            \\"SELECT settings_key FROM content_summary_requests WHERE session_id=?\\", (session_id,)\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":298,"file":"src/recoryn/content/store.py","function":"ContentStore._requested_settings","line":404,"call":"connection.execute(\\n            \\"SELECT settings_key FROM content_summary_requests WHERE session_id=?\\", (session_id,)\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":299,"file":"src/recoryn/content/store.py","function":"ContentStore.request_summary_settings","line":430,"call":"connection.execute(\\n                \\"INSERT INTO content_summary_requests(session_id,settings_key) VALUES(?,?) \\"\\n                \\"ON CONFLICT(session_id) DO UPDATE SET settings_key=excluded.settings_key,\\"\\n                \\"request_count=requ","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":300,"file":"src/recoryn/content/store.py","function":"ContentStore._load","line":446,"call":"connection.execute(\\n            \\"SELECT * FROM content_revisions WHERE revision_id=?\\", (revision_id,)\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":301,"file":"src/recoryn/content/store.py","function":"ContentStore._load","line":446,"call":"connection.execute(\\n            \\"SELECT * FROM content_revisions WHERE revision_id=?\\", (revision_id,)\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":302,"file":"src/recoryn/content/store.py","function":"ContentStore._save","line":485,"call":"connection.execute(\\n            \\"INSERT INTO content_revisions VALUES(?,?,?,?,?)\\",\\n            (\\n                body[\\"revision_id\\"],\\n                body[\\"session_id\\"],\\n                revision_type,\\n                encoded,\\n              ","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":303,"file":"src/recoryn/content/store.py","function":"ContentStore._save","line":495,"call":"connection.execute(\\n            \\"INSERT INTO content_events(session_id,revision_id,revision_type,selected) VALUES(?,?,?,?)\\",\\n            (body[\\"session_id\\"], body[\\"revision_id\\"], revision_type, int(selected)),\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":304,"file":"src/recoryn/content/store.py","function":"ContentStore._create_transcript","line":559,"call":"connection.execute(\\n            \\"INSERT OR IGNORE INTO content_selections(session_id) VALUES(?)\\", (session_id,)\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":305,"file":"src/recoryn/content/store.py","function":"ContentStore._create_transcript","line":563,"call":"connection.execute(\\n                \\"UPDATE content_selections SET transcript_id=?,transcript_version=transcript_version+1 \\"\\n                \\"WHERE session_id=?\\",\\n                (revision_id, session_id),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":306,"file":"src/recoryn/content/store.py","function":"ContentStore._create_summary","line":744,"call":"connection.execute(\\n                \\"UPDATE content_selections SET summary_id=?,summary_version=summary_version+1 WHERE session_id=?\\",\\n                (revision_id, session_id),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":307,"file":"src/recoryn/content/store.py","function":"ContentStore._publication_preflight","line":757,"call":"jobs._db.execute(\\"PRAGMA database_list\\").fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":308,"file":"src/recoryn/content/store.py","function":"ContentStore._publication_preflight","line":757,"call":"jobs._db.execute(\\"PRAGMA database_list\\")","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":309,"file":"src/recoryn/content/store.py","function":"ContentStore._publication_session","line":766,"call":"connection.execute(\\n            \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (attempt.job_id,)\\n        ).fetchone()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":310,"file":"src/recoryn/content/store.py","function":"ContentStore._publication_session","line":766,"call":"connection.execute(\\n            \\"SELECT session_id FROM job_sessions WHERE job_id=?\\", (attempt.job_id,)\\n        )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":311,"file":"src/recoryn/content/store.py","function":"ContentStore.list_revisions","line":899,"call":"self._db.execute(\\n                \\"SELECT revision_id,revision_type FROM content_revisions \\"\\n                \\"WHERE session_id=? ORDER BY rowid\\",\\n                (session_id,),\\n            ).fetchall()","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":312,"file":"src/recoryn/content/store.py","function":"ContentStore.list_revisions","line":899,"call":"self._db.execute(\\n                \\"SELECT revision_id,revision_type FROM content_revisions \\"\\n                \\"WHERE session_id=? ORDER BY rowid\\",\\n                (session_id,),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":313,"file":"src/recoryn/content/store.py","function":"ContentStore._select","line":928,"call":"connection.execute(\\n                f\\"UPDATE content_selections SET {column}=?,{version}={version}+1 \\"\\n                \\"WHERE session_id=?\\",\\n                (revision_id, session_id),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":314,"file":"src/recoryn/content/store.py","function":"ContentStore._select","line":933,"call":"connection.execute(\\n                \\"INSERT INTO content_events(session_id,revision_id,revision_type,selected) \\"\\n                \\"VALUES(?,?,?,1)\\",\\n                (session_id, revision_id, \\"select_\\" + revision_type),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":315,"file":"src/recoryn/content/store.py","function":"ContentStore.select_summary_candidate","line":1048,"call":"connection.execute(\\n                \\"UPDATE content_selections SET summary_id=?,summary_version=summary_version+1 \\"\\n                \\"WHERE session_id=?\\",\\n                (revision_id, session_id),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":316,"file":"src/recoryn/content/store.py","function":"ContentStore.select_summary_candidate","line":1053,"call":"connection.execute(\\n                \\"INSERT INTO content_events(session_id,revision_id,revision_type,selected) \\"\\n                \\"VALUES(?,?,?,1)\\",\\n                (session_id, revision_id, \\"select_summary\\"),\\n            )","proposed_lane_rank":"Content D -> H/K -> C -> root guard; supplied Job publisher reuses identical C","receiver_and_guard_rule":"typed session facts/guard must remove recursive Library SQL; standalone Content TX owns C; CAS/authorizer errors unchanged"},{"ordinal":317,"file":"src/recoryn/storage/library.py","function":"Library.verify_deletion_history","line":460,"call":"sqlite3.connect(uri, uri=True, timeout=0)","proposed_lane_rank":"R full-audit snapshot; L/M guarded projection repair uses separate D/H/K/C after read snapshot closes","receiver_and_guard_rule":"line460-508 actual read connection R; line536+ projection mutations separate write loan; full audit outside root"},{"ordinal":318,"file":"src/recoryn/storage/_coordination.py","function":"check_write_allowed","line":126,"call":"sqlite3.connect(database.as_uri() + \\"?mode=ro\\", uri=True, timeout=0)","proposed_lane_rank":"bounded readonly R: open/read/cursor/close completed before root fence","receiver_and_guard_rule":"O -> R(C closed) -> root/registry; no borrowed L/M/W or D wait"}]'
_F03_HAND_SHA = "fb8ac7975185f5a27924bbfa640e7cec8f18c2a730b1714d1c619b404c768d0e"
