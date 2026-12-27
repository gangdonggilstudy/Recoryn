"""G17 strict write/delete histories and real recording-control acknowledgements."""

from __future__ import annotations

import json
import logging
import re
import sqlite3
import threading
import time
from contextlib import contextmanager
from itertools import product

import pytest

from recoryn.app import desktop as desktop_module
from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.power import PowerCoordinator
from recoryn.app.recording import RecordingError, RecordingService
from recoryn.capture.queue import BoundedCaptureQueue
from recoryn.content import ContentStore, Segment
from recoryn.domain import StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import library as library_module
from recoryn.storage.chunks import has_active_writer, is_issued
from tests.unit.test_append_durability import FORMAT, IOTrace, TrackedLock, block, start_action

pytestmark = pytest.mark.integration
AUTHORITIES = ("db", "journal", "both", "tombstone", "unknown")
ROLES = ("payload", "journal", "descriptor", "recovery")
D = list(product(ROLES, AUTHORITIES, ("before", "written", "synced")))


def authority(library, kind):
    """Fault-input fixture: a real DB/journal cut, not a copy of the verdict."""
    with library._mutex:
        library._history_version += 1  # publish the injected control-side authority cut
        if kind == "unknown":
            (library.root / "deletion-journal").rename(library.root / "hidden-history")
        else:
            if kind in {"db", "both", "tombstone"}:
                library._db.execute(
                    "INSERT INTO deleted_sessions VALUES('s',1,?)",
                    ("DELETED_LOCAL" if kind == "tombstone" else "DELETE_PENDING",),
                )
                library._db.commit()
            if kind in {"journal", "both"}:
                library._publish_intent("s", 1)


@pytest.mark.parametrize("role,kind,point", D, ids=[f"G17-D-{i:03}" for i in range(1, 61)])
def test_no_media_write_starts_after_each_blocking_authority(
    tmp_path, monkeypatch, role, kind, point
):
    with Library(tmp_path) as library:
        library.create_session("s")
        trace = IOTrace(library.root, monkeypatch, library=library)
        writer = ChunkWriter(library.root, block(), "original")
        writer.append(block())
        if role == "recovery":
            writer.append(block(1))
            writer.abort()
        original_bytes = {path.name: path.read_bytes() for path in writer.staging_path.iterdir()}
        trace.events.clear()
        entered = []

        def publish():
            if not entered:
                authority(library, kind)
                trace.events.append(("D", kind))
                entered.append(1)

        # DEF-WRITER-THROUGHPUT: _append became _prepare_block + _write_batch; the hook moved to
        # _write_batch (after validation, still inside the operation lock and before fence 1)
        original_append = ChunkWriter._write_batch
        original_sync = ChunkWriter._sync
        original_publish = ChunkWriter._publish

        def append(self, *batch):
            target = role == "payload" or (
                role == "recovery" and "recovery-work" in self.staging_path.parts
            )
            if target and point == "before":
                publish()
            return original_append(self, *batch)

        def synced(self):
            result = original_sync(self)
            if role == "descriptor" and point == "before":
                publish()
            return result

        def publishing(self):
            trace.events.append(("publish", self.session_id))
            return original_publish(self)

        def sync_hook(phase, path, stream):
            name = (
                "descriptor.json"
                if role == "descriptor"
                else ("blocks.jsonl" if role == "journal" else "audio.pcm")
            )
            target = role != "recovery" or "recovery-work" in path.parts
            if (
                target
                and path.name == name
                and phase == ("before" if point == "written" else "after")
                and point != "before"
            ):
                publish()
            if (
                role == "journal"
                and point == "before"
                and phase == "after"
                and path.name == "audio.pcm"
            ):
                publish()

        monkeypatch.setattr(ChunkWriter, "_write_batch", append)
        monkeypatch.setattr(ChunkWriter, "_sync", synced)
        monkeypatch.setattr(ChunkWriter, "_publish", publishing)
        trace.sync_hook = sync_hook
        try:

            def operation():
                if role == "recovery":
                    return library.recover_session("s")
                if role == "descriptor":
                    return writer.seal_chunk()
                return writer.append(block(1))

            try:
                result = operation()
            except (StateConflict, ValidationError):
                result = None
            assert entered == [1]
            after = trace.events[trace.events.index(("D", kind)) + 1 :]
            assert not [x for x in after if x[0] in {"create", "write", "publish"}], after
            assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
            assert not writer.path.exists()
            if role == "recovery":
                assert {
                    p.name: p.read_bytes() for p in writer.staging_path.iterdir()
                } == original_bytes
                assert result is None or result.get("recovered", 0) == 0
            else:
                assert result is None
        finally:
            trace.sync_hook = None
            writer.abort()


HB = list(product(range(6), (1, 2), ("journal", "db", "tombstone")))


@pytest.mark.parametrize("cut,tracks,kind", HB, ids=[f"G17-HB-{i:03}" for i in range(1, 37)])
def test_strict_payload_sync_journal_sync_completion_chain(
    tmp_path, monkeypatch, cut, tracks, kind
):
    with Library(tmp_path) as library:
        library.create_session("s")
        trace = IOTrace(library.root, monkeypatch, library=library)
        writers = [ChunkWriter(library.root, block(track=t)) for t in ("mic", "system")[:tracks]]
        for writer in writers:
            writer.append(block(track=writer.track_id))
        trace.events.clear()
        deleted = []

        def delete():
            if not deleted:
                authority(library, kind)
                trace.events.append(("D", kind))
                deleted.append(1)

        def hook(phase, path, stream):
            point = {
                ("before", "audio.pcm"): 1,
                ("after", "audio.pcm"): 2,
                ("before", "blocks.jsonl"): 3,
                ("after", "blocks.jsonl"): 4,
            }.get((phase, path.name))
            if cut == point:
                delete()

        trace.sync_hook = hook
        accepted = []
        try:
            if cut == 0:
                delete()
            for writer in writers:
                try:
                    writer.append(block(1, track=writer.track_id))
                except StateConflict:
                    accepted.append(False)
                else:
                    accepted.append(True)
            if cut == 5:
                delete()
            assert accepted == ([True] * tracks if cut == 5 else [False] * tracks)
            assert not [
                e
                for e in trace.events[trace.events.index(("D", kind)) + 1 :]
                if e[0] in {"create", "write"}
            ]
            for ordinal, writer in enumerate(writers):
                records = [
                    json.loads(line)
                    for line in (writer.staging_path / "blocks.jsonl").read_bytes().splitlines()
                ]
                expected_records = 2 if cut == 5 or (ordinal == 0 and cut >= 3) else 1
                assert [r["metadata"]["sequence"] for r in records] == list(range(expected_records))
                raw = (writer.staging_path / "audio.pcm").read_bytes()
                expected = block(track=writer.track_id).payload
                if cut == 5 or (ordinal == 0 and cut > 0):
                    expected += block(1, track=writer.track_id).payload
                assert raw == expected
                with pytest.raises(StateConflict):
                    writer.seal()
        finally:
            trace.sync_hook = None
            for writer in writers:
                writer.abort()


L = list(
    product(
        (1, 2),
        ("pause", "stop", "partial_start", "restart", "suspend", "delete", "sealer_error"),
        ("none", "dirty", "sync", "fifo"),
    )
)


def await_condition(predicate, deadline=15):
    # DEF-CI-FLAKE-R17 (the FU-F4 rule): a wait budget, not a latency bound under test; a
    # passing run returns as soon as the predicate holds.
    end = time.monotonic() + deadline
    while not predicate():
        assert time.monotonic() < end, "controlled lifecycle checkpoint missing"
        time.sleep(0.001)


@pytest.mark.parametrize("count,event,pending", L, ids=[f"G17-L-{i:03}" for i in range(1, 57)])
def test_control_events_keep_real_storage_ack_and_source_lifetimes(
    tmp_path, monkeypatch, count, event, pending
):
    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        ready, release, joining, failed = (threading.Event() for _ in range(4))
        sources, expected, context = [], {}, {"armed": False, "prepared": False}
        original_get = BoundedCaptureQueue.get

        def get(queue, *args, **kwargs):
            value = original_get(queue, *args, **kwargs)
            if context["armed"] and pending == "dirty" and value.sequence > 0:
                ready.set()
                assert release.wait(10)
            return value

        monkeypatch.setattr(BoundedCaptureQueue, "get", get)

        def sync(phase, path, stream):
            service = context.get("service")
            if service is not None:
                assert not service._gate.owned
            target = "audio.pcm" if pending == "sync" else "descriptor.json"
            if (
                context["armed"]
                and pending in {"sync", "fifo"}
                and phase == "before"
                and path.name == target
            ):
                ready.set()
                assert release.wait(10)

        trace.sync_hook = sync

        def service_factory(*args, **kwargs):
            service = RecordingService(*args, **kwargs, chunk_frames=4)
            context["service"] = service
            monkeypatch.setattr(service, "_gate", TrackedLock(service._gate))
            original_join = service._join_workers

            def join(timeout):
                assert not trace.mutex.owned and not service._gate.owned
                assert not trace.registry.owned
                joining.set()
                return original_join(timeout)

            monkeypatch.setattr(service, "_join_workers", join)
            return service

        monkeypatch.setattr(desktop_module, "RecordingService", service_factory)

        def prepare():
            if context["prepared"]:
                return
            context["prepared"] = True
            context["armed"] = pending != "none"
            if pending != "none":
                for source in sources:
                    if source.running:
                        source.emit(1)
                if pending == "fifo" and count == 1:
                    sources[0].emit(2)
                assert ready.wait(5)
                if pending == "fifo":
                    await_condition(lambda: context["service"]._seals.qsize() >= 1)

        class Source:
            running = False

            def __init__(self, device, loopback):
                self.device = device
                sources.append(self)

            def start(self, session, track, epoch, submit, health):
                self.session, self.track, self.epoch, self.submit = session, track, epoch, submit
                self.running = True
                self.emit(0)
                await_condition(
                    lambda: any(
                        c.track_id == track and c.epoch_id == epoch for c in library.chunks(session)
                    )
                )
                if event == "partial_start" and len(sources) == count:
                    prepare()
                    raise RecordingError("SYNTHETIC_START_FAILED")
                return FORMAT

            def emit(self, index):
                value = block(index, track=self.track, session=self.session, epoch=self.epoch)
                assert self.submit(value)
                expected.setdefault((self.track, self.epoch), []).append(value.payload)

            def stop(self, timeout=5):
                self.running = False
                if event == "partial_start":
                    release.set()  # real startup cleanup must drain the accepted blocks

        desktop = DesktopRecorder(library, Source)
        power = PowerCoordinator(desktop)
        choices = tuple(
            TrackSelection(track, track, track == "system", FORMAT)
            for track in ("mic", "system")[:count]
        )
        actor = None
        try:
            if event == "partial_start":
                with pytest.raises(RecordingError, match="CAPTURE_START_FAILED_MEDIA_PRESERVED"):
                    desktop.start(choices)
                service = desktop.recording
                assert library.get_session(service.session_id).state.value == "PAUSED"
                assert not service.worker_alive and not any(s.running for s in sources)
            else:
                desktop.start(choices)
                service = desktop.recording
                original_epochs = service.epochs
                prepare()
                joining.clear()
                if event == "delete":
                    state = library.delete_session(service.session_id)
                    assert state["state"] == "DELETE_PENDING"
                    cut = len(trace.events)
                    desktop._close_sources()
                    release.set()
                    service.join_writer()
                    assert not [e for e in trace.events[cut:] if e[0] in {"create", "write"}]
                    generation = library.deletion_generation(service.session_id)
                    assert (
                        library.retry_deletion(service.session_id, expected_generation=generation)[
                            "state"
                        ]
                        == "DELETED_LOCAL"
                    )
                    refused = library.recover_session(service.session_id)
                    assert refused["state"] == "DELETE_PENDING"
                    assert refused["adopted"] == 0 and refused["recovered"] == 0
                    assert not (library.root / "sessions" / service.session_id).exists()
                    return
                if event == "sealer_error":
                    original_register = library.register_chunk

                    def register(value):
                        descriptor = getattr(value, "descriptor", value)
                        if descriptor.first_sequence > 0:
                            failed.set()
                            raise OSError("synthetic catalog registration failure")
                        return original_register(value)

                    monkeypatch.setattr(library, "register_chunk", register)
                    if pending == "none":
                        for source in sources:
                            source.emit(1)
                    release.set()
                    assert failed.wait(5)
                    desktop._close_sources()
                    service.join_writer()
                    assert service.health_snapshot()["storage_failed"]
                    assert not service.worker_alive and not has_active_writer(
                        library.root, service.session_id
                    )
                    for (track, epoch), payloads in expected.items():
                        saved = [
                            c
                            for c in library.chunks(service.session_id)
                            if c.track_id == track and c.epoch_id == epoch
                        ]
                        raw = b"".join(
                            (library.root / c.relative_path / "audio.pcm").read_bytes()
                            for c in saved
                        )
                        assert b"".join(payloads).startswith(raw) and len(raw) >= len(payloads[0])
                    return

                def restart():
                    desktop.pause()
                    desktop.resume()

                action = {
                    "pause": desktop.pause,
                    "stop": desktop.stop,
                    "restart": restart,
                    "suspend": power.suspend,
                }[event]
                actor = start_action(action)
                assert joining.wait(5)
                if pending != "none":
                    assert service.worker_alive and service.is_live() and not actor[1].is_set()
                    assert service.epochs == original_epochs
                    with library._mutex:
                        assert not trace.registry.owned
                    assert (
                        library._db.execute(
                            "SELECT status FROM capture_health_runs WHERE session_id=? ORDER BY rowid DESC",
                            (service.session_id,),
                        ).fetchone()[0]
                        == "OPEN"
                    )
                release.set()
                actor[0].join(10)
                assert not actor[0].is_alive() and actor[3] == []
                if event == "restart":
                    assert service.epochs != original_epochs
                    assert (
                        sources[0].submit(
                            block(
                                99,
                                track=sources[0].track,
                                session=service.session_id,
                                epoch=original_epochs[sources[0].track],
                            )
                        )
                        is False
                    )
                    desktop.stop()
                elif event == "stop":
                    assert library.get_session(service.session_id).state.value == "FINALIZED"
                else:
                    assert library.get_session(service.session_id).state.value == "PAUSED"
                    if event == "suspend":
                        assert power.resume_required
            assert not service.worker_alive
            assert not has_active_writer(library.root, service.session_id)
            for (track, epoch), payloads in expected.items():
                saved = sorted(
                    (
                        c
                        for c in library.chunks(service.session_id)
                        if c.track_id == track and c.epoch_id == epoch
                    ),
                    key=lambda c: c.first_sequence,
                )
                assert b"".join(
                    (library.root / c.relative_path / "audio.pcm").read_bytes() for c in saved
                ) == b"".join(payloads)
        finally:
            release.set()
            context["armed"] = False
            if actor is not None:
                actor[0].join(10)
                assert not actor[0].is_alive()
            desktop._close_sources()
            if desktop.recording is not None:
                desktop.recording.join_writer()


@contextmanager
def sqlite_writer_lock(library):
    connection = sqlite3.connect(library.db_path, timeout=1, isolation_level=None)
    try:
        connection.execute("BEGIN EXCLUSIVE")
        yield connection
    finally:
        connection.rollback()
        connection.close()


def registration_trace(library, prefix):
    """Only for serialized readers; remove after all actors' real termination ACK.

    While installed, concurrent test reads of library._db must own library._mutex.
    Prefer the off-root registration retry hook when observing a BUSY attempt.
    """
    entered, begins = threading.Event(), []

    def trace(sql):
        if sql == "BEGIN IMMEDIATE" and threading.current_thread().name.startswith(prefix):
            begins.append(time.perf_counter())
            entered.set()

    library._db.set_trace_callback(trace)
    return entered, begins


@pytest.mark.parametrize("count", (1, 2), ids=["G17-R-01", "G17-R-02"])
def test_external_sqlite_lock_does_not_own_the_capture_root(tmp_path, monkeypatch, count, request):
    """G08's native 1.5 + EXCLUSIVE 3 + 2 second probe, one/two fake tracks.

    QUEUE_DROP from the consumer's own PER_BLOCK disk latency is a measurement;
    the hard oracles are no root-held SQLite busy wait and accepted-byte conservation.
    """
    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        service = RecordingService(
            library, {t: FORMAT for t in ("mic", "system")[:count]}, session_id="s"
        )
        service._gate = TrackedLock(service._gate)
        accepted = {t: [] for t in service.formats}
        rejected = {t: 0 for t in service.formats}
        stop, errors, threads = threading.Event(), [], []
        service.start()
        _, registration_begins = registration_trace(library, "recoryn-sealer")

        def source(track):
            try:
                index, next_at = 0, time.perf_counter()
                while not stop.is_set():
                    value = block(index, track=track, epoch=service.epochs[track], frames=480)
                    if service.submit(value):
                        accepted[track].append(value.payload)
                    else:
                        rejected[track] += 1
                    index += 1
                    next_at += 0.01
                    stop.wait(max(0, next_at - time.perf_counter()))
            except BaseException as error:
                errors.append(error)

        try:
            for track in service.formats:
                thread = threading.Thread(target=source, args=(track,), name=f"g17-src-{track}")
                threads.append(thread)
                thread.start()
            time.sleep(1.5)
            with sqlite_writer_lock(library):
                started = time.perf_counter()
                time.sleep(3)
            released = time.perf_counter()
            time.sleep(2)
            live = service.health_snapshot()
            assert live["accepting"] and not live["storage_failed"]
            stop.set()
            for thread in threads:
                thread.join(10)
                assert not thread.is_alive()
            assert not errors
            result = service.stop(timeout=30)
            assert result["state"] == "FINALIZED"
            descriptors = library.chunks("s")
            for track in service.formats:
                saved = b"".join(
                    (library.root / d.relative_path / "audio.pcm").read_bytes()
                    for d in descriptors
                    if d.track_id == track
                )
                assert saved == b"".join(accepted[track])
            assert result["frame_count"] == sum(map(len, accepted.values())) * 480
            observed = service.health_snapshot()
            assert (
                sum(v["dropped_frames"] for v in observed["tracks"].values())
                == sum(rejected.values()) * 480
            )
            persisted = library.capture_health("s")
            health = persisted["epochs"][-1]["tracks"]
            persisted_drops = sum(v["dropped_frames"] for v in health.values())
            # G-P08b (G17R-03, G17R-05): the lock's write deferral (errorcode 5) is now
            # resolved, so the persisted counts are exact per track. G-P08b r4: each refused
            # block is one pending gap event, and the recorder keeps at most 256 of them
            # (both tracks together) until a health write succeeds. Past that it drops the
            # detail, sets its RAM detail_complete False and keeps counting. So a window
            # without a successful health write (the lock's deferral, a stalled consumer)
            # that refuses more than 256 blocks is a legitimate unknown; no other unknown is.
            # The other unknown branches are the deterministic H rows'
            # (tests/integration/test_health_deferral_resolution.py); known_loss_frames is
            # not asserted (its 256-range cap).
            # Independent oracle: the stored QUEUE_DROP events against the refusals counted
            # here (no actor is left, so the read needs no root).
            stored_drops = sum(
                json.loads(payload)["reason"] == "QUEUE_DROP"
                for (payload,) in library._db.execute(
                    "SELECT payload FROM capture_health_events WHERE session_id=?", ("s",)
                )
            )
            refused = sum(rejected.values())
            detail_lost = stored_drops < refused
            diagnosis = {
                "rejected": rejected,
                "stored_drop_events": stored_drops,
                "ram_detail_complete": {
                    t: v["detail_complete"] for t, v in service._track_health.items()
                },
                "observation_unknown": sorted(service._observation_unknown_runs),
                "has_unknown": persisted["has_unknown"],
                "detail_complete": persisted.get("detail_complete"),
            }
            assert stored_drops <= refused, diagnosis
            assert persisted["has_unknown"] is detail_lost, diagnosis
            # The recorder flags exactly that loss, and only its 256 cap can cause it.
            assert all(diagnosis["ram_detail_complete"].values()) is not detail_lost, diagnosis
            if detail_lost:
                assert refused > 256 and persisted["detail_complete"] is False, diagnosis
            assert not service._observation_unknown_runs, diagnosis
            assert not {"health_status", "deferred_run_id", "deferred_prior"} & set(persisted)
            for track in service.formats:
                assert persisted["tracks"][track]["dropped_frames"] == rejected[track] * 480
            assert persisted_drops == sum(rejected.values()) * 480
            assert observed["health_status"] == "OBSERVED"
            overlap = [
                end - begin
                for name, begin, end in trace.mutex.intervals
                if name.startswith("recoryn-sealer") and begin < released and end > started
            ]
            attempts_in_lock = sum(started <= stamp <= released for stamp in registration_begins)
            if attempts_in_lock:
                assert overlap and max(overlap) < 0.5
            # Native PER_BLOCK can be too slow to fill a default chunk before
            # this finite observation window. Do not turn no observation into proof.
            metrics = {
                "registration_observation": "OBSERVED" if attempts_in_lock else "NOT_OBSERVED",
                "registration_attempts_during_lock": attempts_in_lock,
                "tracks": count,
                "lock_seconds": released - started,
                "accepted": {k: len(v) for k, v in accepted.items()},
                "rejected": rejected,
                "sealer_root_during_lock_ms": max(overlap) * 1000 if overlap else None,
                "root_max_ms": max(s for _, s in trace.mutex.holds) * 1000,
                "writer_root_max_ms": max(
                    (s for n, s in trace.mutex.holds if n.startswith("recoryn-writer")), default=0
                )
                * 1000,
                "live_health": live["health_status"],
                "persisted_dropped_frames": persisted_drops,
                "observed_dropped_frames": sum(
                    v["dropped_frames"] for v in observed["tracks"].values()
                ),
                "persisted_has_unknown": persisted.get("has_unknown"),
                "stored_drop_events": stored_drops,
                "detail_lost": detail_lost,
                "stored_frames": result["frame_count"],
            }
            request.node.user_properties.append(
                ("g17_sqlite_metrics", json.dumps(metrics, sort_keys=True))
            )
        finally:
            stop.set()
            for thread in threads:
                thread.join(10)
            service.join_writer()
            library._db.set_trace_callback(None)


@pytest.mark.parametrize("count", (1, 2), ids=["G17-R-03", "G17-R-04"])
def test_registration_busy_keeps_live_capabilities_and_withholds_pause_ack(
    tmp_path, monkeypatch, count
):
    with Library(tmp_path) as library:
        IOTrace(library.root, monkeypatch, library=library)
        service = RecordingService(
            library, {t: FORMAT for t in ("mic", "system")[:count]}, session_id="s", chunk_frames=4
        )
        service._gate = TrackedLock(service._gate)
        service.start()
        entered = threading.Event()
        retry_wait = library_module._registration_wait

        def waiting(seconds):
            if threading.current_thread().name.startswith("recoryn-sealer"):
                entered.set()  # BUSY observed and root released, not just SQL entry
            retry_wait(seconds)

        monkeypatch.setattr(library_module, "_registration_wait", waiting)
        try:
            with sqlite_writer_lock(library):
                for track in service.formats:
                    assert service.submit(block(track=track, epoch=service.epochs[track]))
                assert entered.wait(5)
                with pytest.raises(RecordingError, match="WRITER_ACK_PENDING"):
                    service.pause(timeout=0.01)
                assert service.worker_alive and has_active_writer(library.root, "s")
                with library._mutex:
                    assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
                    assert (
                        library._db.execute("SELECT status FROM capture_health_runs").fetchone()[0]
                        == "OPEN"
                    )
                assert not service.storage_failed
            service.pause(timeout=30)
            assert library.get_session("s").state.value == "PAUSED"
            assert len(library.chunks("s")) == count
            assert not service.worker_alive and not has_active_writer(library.root, "s")
            assert (
                library._db.execute("SELECT status FROM capture_health_runs").fetchone()[0]
                == "CLOSED"
            )
        finally:
            with service._gate:
                service._accepting = False
                if service._queue is not None:
                    service._queue.close()
            deadline = time.monotonic() + 30
            for worker in (service._thread, service._sealer):
                if worker is not None:
                    worker.join(max(0, deadline - time.monotonic()))
                    assert not worker.is_alive(), (
                        "capture worker exceeded the finite cleanup deadline"
                    )
            service.join_writer()


def raw_capabilities(library, count):
    library.create_session("s")
    writers, caps = [], []
    for track in ("mic", "system")[:count]:
        writer = ChunkWriter(library.root, block(track=track))
        writer.append(block(track=track))
        writers.append(writer)
        caps.append(writer.seal_chunk())
    return writers, caps


def close_raw(writers, caps):
    for cap in caps:
        cap.release()
    for writer in writers:
        writer.abort()


@pytest.mark.parametrize("count", (1, 2), ids=["G17-R-05", "G17-R-06"])
def test_registration_rechecks_a_new_journal_intent_after_busy(tmp_path, monkeypatch, count):
    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        writers, caps = raw_capabilities(library, count)
        entered, _ = registration_trace(library, "g17-register")
        actor = None
        try:
            with sqlite_writer_lock(library):

                def register():
                    errors = []
                    for cap in caps:
                        try:
                            library.register_chunk(cap)
                        except StateConflict as error:
                            errors.append(str(error))
                    return errors

                actor = start_action(register, "g17-register")
                assert entered.wait(5)
                with trace.mutex:
                    library._publish_intent("s", 1)  # durable journal-only authority, DB busy
                actor[0].join(1)
                assert not actor[0].is_alive() and actor[3] == []
                assert actor[2] == [["Session has a deletion intent"] * count]
                assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
                assert all(is_issued(cap) for cap in caps)
            assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
            close_raw(writers, caps)
            assert library.delete_session("s")["deleted"]
            assert library.recover_session("s")["state"] == "DELETE_PENDING"
            assert not (library.root / "sessions/s").exists()
        finally:
            if actor is not None:
                actor[0].join(10)
            close_raw(writers, caps)
            library._db.set_trace_callback(None)


def test_released_capability_is_not_reused_on_registration_retry(tmp_path, monkeypatch):
    """G17-R-07: a fast-path fact captured before waiting is not lifetime authority."""
    with Library(tmp_path) as library:
        IOTrace(library.root, monkeypatch, library=library)
        writers, caps = raw_capabilities(library, 1)
        entered, _ = registration_trace(library, "g17-register")
        actor = None
        try:
            with sqlite_writer_lock(library):
                actor = start_action(lambda: library.register_chunk(caps[0]), "g17-register")
                assert entered.wait(5)
                caps[0].release()
                actor[0].join(1)
                assert not actor[0].is_alive()
                assert len(actor[3]) == 1 and isinstance(actor[3][0], StateConflict)
                assert str(actor[3][0]) == "Sealed chunk released before registration"
                assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
        finally:
            if actor is not None:
                actor[0].join(10)
            close_raw(writers, caps)
            library._db.set_trace_callback(None)


def test_registration_honors_its_original_busy_deadline(tmp_path, monkeypatch):
    """G17-R-08: a parent assertion judges bounded completion; cleanup releases the lock."""
    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        writers, caps = raw_capabilities(library, 1)
        library._sql_owner.original_timeout_ms = 60
        entered, attempts = registration_trace(library, "g17-register")
        actor = None
        try:
            with sqlite_writer_lock(library):
                actor = start_action(lambda: library.register_chunk(caps[0]), "g17-register")
                assert entered.wait(5)
                actor[0].join(1)
                assert not actor[0].is_alive(), "registration exceeded its 60ms busy budget"
                assert len(actor[3]) == 1 and isinstance(actor[3][0], sqlite3.OperationalError)
                assert actor[3][0].sqlite_errorcode & 0xFF == sqlite3.SQLITE_BUSY
                assert len(attempts) >= 2
                assert is_issued(caps[0]) and has_active_writer(library.root, "s")
                assert library._sql_owner.original_timeout_ms == 60
                assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
                assert max(s for n, s in trace.mutex.holds if n == "g17-register") < 0.5
        finally:
            if actor is not None:
                actor[0].join(10)
            close_raw(writers, caps)
            library._db.set_trace_callback(None)
            library._sql_owner.original_timeout_ms = 5000


def test_registration_does_not_retry_readonly_failures(tmp_path, monkeypatch):
    """G17-R-09: SQLITE_READONLY is not transient merely because it is OperationalError."""
    with Library(tmp_path) as library:
        IOTrace(library.root, monkeypatch, library=library)
        writers, caps = raw_capabilities(library, 1)
        with library._sql_reservation("s", connection=True, lane="W") as (_request, loan):
            loan.execute("PRAGMA query_only=ON").close()
        actor = start_action(lambda: library.register_chunk(caps[0]), "g17-register")
        try:
            actor[0].join(1)
            assert not actor[0].is_alive(), "non-busy SQLite error was retried"
            assert len(actor[3]) == 1 and isinstance(actor[3][0], sqlite3.OperationalError)
            assert actor[3][0].sqlite_errorcode == sqlite3.SQLITE_READONLY
            assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
            assert library._sql_owner.original_timeout_ms == 5000
            assert is_issued(caps[0])
        finally:
            with library._sql_reservation("s", connection=True, lane="W") as (_request, loan):
                loan.execute("PRAGMA query_only=OFF").close()
            actor[0].join(10)
            close_raw(writers, caps)


@pytest.mark.parametrize(
    "code",
    (sqlite3.SQLITE_LOCKED, sqlite3.SQLITE_BUSY_RECOVERY, sqlite3.SQLITE_BUSY_SNAPSHOT),
    ids=["G17-R-10", "G17-R-11", "G17-R-12"],
)
def test_busy_error_families_retry_without_any_shared_lock(tmp_path, monkeypatch, code):
    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        writers, caps = raw_capabilities(library, 1)
        transaction, calls, sleeps = library._transaction, [], []
        timeouts = []
        sleep = time.sleep

        @contextmanager
        def temporary():
            timeouts.append(library._db.execute("PRAGMA busy_timeout").fetchone()[0])
            calls.append(1)
            if len(calls) == 1:
                error = sqlite3.OperationalError("injected transient registration fault")
                error.sqlite_errorcode = code
                raise error
            with transaction() as connection:
                yield connection

        def pause(seconds):
            assert (
                not trace.mutex.owned and not trace.registry.owned and not trace.coordination.owned
            )
            sleeps.append(seconds)
            sleep(seconds)

        monkeypatch.setattr(library, "_transaction", temporary)
        monkeypatch.setattr(library_module, "_registration_wait", pause)
        try:
            library.register_chunk(caps[0])
            assert len(calls) == 2 and len(sleeps) == 1 and 0 < sleeps[0] <= 0.01
            assert timeouts == [0, 0]
            assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 1
            assert library._sql_owner.original_timeout_ms == 5000
            assert is_issued(caps[0])
        finally:
            close_raw(writers, caps)


@pytest.mark.parametrize("count", (1, 2), ids=["G17-R-13", "G17-R-14"])
def test_sqlite_busy_preserves_fifo_registration_and_final_ack(tmp_path, monkeypatch, count):
    with Library(tmp_path) as library:
        IOTrace(library.root, monkeypatch, library=library)
        service = RecordingService(
            library, {t: FORMAT for t in ("mic", "system")[:count]}, session_id="s", chunk_frames=4
        )
        service.start()
        entered, _ = registration_trace(library, "recoryn-sealer")
        original, completed, expected = library.register_chunk, [], []

        def registered(candidate):
            original(candidate)
            assert is_issued(candidate)  # caller has not received registration ACK yet
            d = candidate.descriptor
            completed.append((d.track_id, d.first_sequence))

        monkeypatch.setattr(library, "register_chunk", registered)
        try:
            with sqlite_writer_lock(library):
                for index in range(3):
                    for track in service.formats:
                        assert service.submit(
                            block(index, track=track, epoch=service.epochs[track])
                        )
                        expected.append((track, index))
                assert entered.wait(5)
                with pytest.raises(RecordingError, match="WRITER_ACK_PENDING"):
                    service.stop(timeout=0.01)
                assert completed == [] and has_active_writer(library.root, "s")
            result = service.stop(timeout=30)
            assert result["state"] == "FINALIZED" and result["frame_count"] == 3 * count * 4
            assert completed == expected
            descriptors = library.chunks("s")
            assert len(descriptors) == 3 * count
            # An explicit idempotent repeat does not duplicate or reorder catalog rows.
            original(descriptors[0])
            assert library.chunks("s") == descriptors
            assert not has_active_writer(library.root, "s") and not service.worker_alive
            for track in service.formats:
                assert b"".join(
                    (library.root / d.relative_path / "audio.pcm").read_bytes()
                    for d in descriptors
                    if d.track_id == track
                ) == b"".join(block(i, track=track).payload for i in range(3))
        finally:
            service.join_writer()
            library._db.set_trace_callback(None)


@pytest.mark.parametrize(
    "stage,name",
    (
        ("readback", "blocks.jsonl"),
        ("readback", "audio.pcm"),
        ("readback", "descriptor.json"),
        ("identity", "descriptor.json"),
        ("identity", "audio.pcm"),
    ),
    ids=[
        "G17-F1-IO-journal",
        "G17-F1-IO-payload",
        "G17-F1-IO-descriptor",
        "G17-F1-IO-identity",
        "G17-F1-IO-size",
    ],
)
def test_transient_sealed_reads_keep_recording_and_every_accepted_byte(
    tmp_path, monkeypatch, stage, name
):
    from recoryn.storage import _coordination as coordination
    from recoryn.storage import _safe, chunks

    with Library(tmp_path) as library:
        trace = IOTrace(library.root, monkeypatch, library=library)
        target = (
            library_module
            if stage == "identity"
            else (_safe if name == "descriptor.json" else chunks)
        )
        original, calls, waits = target.open_file, [], []
        wait = coordination._read_wait

        def sharing_once(path, mode):
            if (
                mode == "rb"
                and path.name == name
                and threading.current_thread().name.startswith("recoryn-sealer")
                and not calls
            ):
                calls.append(str(path))
                raise PermissionError("first just-written open denied")
            return original(path, mode)

        def pause(seconds):
            assert (
                not trace.mutex.owned and not trace.registry.owned and not trace.coordination.owned
            )
            waits.append(seconds)
            wait(seconds)

        monkeypatch.setattr(target, "open_file", sharing_once)
        monkeypatch.setattr(coordination, "_read_wait", pause)
        service = RecordingService(library, {"mic": FORMAT}, session_id="s", chunk_frames=12)
        service.start()
        submitted = [block(i, epoch=service.epochs["mic"]) for i in range(12)]
        try:
            for value in submitted[:6]:
                assert service.submit(value)
            await_condition(lambda: bool(calls) or service.storage_failed)
            await_condition(lambda: bool(library.chunks("s")) or service.storage_failed)
            live = service.health_snapshot()
            assert live["accepting"] and not live["storage_failed"]
            assert service._writer_error is None
            for value in submitted[6:]:
                assert service.submit(value)
            result = service.stop(timeout=30)
            assert len(calls) == 1 and waits
            assert result["state"] == "FINALIZED" and result["frame_count"] == 48
            assert service._writer_error is None and not service.health_snapshot()["storage_failed"]
            descriptors = library.chunks("s")
            assert sum(d.frame_count for d in descriptors) == 48
            assert b"".join(
                (library.root / d.relative_path / "audio.pcm").read_bytes() for d in descriptors
            ) == b"".join(value.payload for value in submitted)
            assert not service.worker_alive and not has_active_writer(library.root, "s")
        finally:
            service.join_writer()


@pytest.mark.parametrize(
    "stage", ("readback", "identity"), ids=["G17-F1-EXPIRE-readback", "G17-F1-EXPIRE-identity"]
)
def test_persistent_read_denial_keeps_exact_unregistered_prefix_for_recovery(
    tmp_path, monkeypatch, stage
):
    from recoryn.storage import _coordination as coordination
    from recoryn.storage import chunks

    with Library(tmp_path) as library:
        library.create_session("s")
        trace = IOTrace(library.root, monkeypatch, library=library)
        writer = ChunkWriter(library.root, block(), "preserved")
        writer.append(block())
        target = chunks if stage == "readback" else library_module
        original, clock, calls = target.open_file, [0.0], []
        expected = "blocks.jsonl" if stage == "readback" else "descriptor.json"
        error = PermissionError("persistent sharing denial")

        def deny(path, mode):
            if path.name == expected and mode == "rb":
                calls.append(1)
                raise error
            return original(path, mode)

        def wait(seconds):
            assert (
                not trace.mutex.owned and not trace.registry.owned and not trace.coordination.owned
            )
            clock[0] += 0.5

        monkeypatch.setattr(coordination, "_read_clock", lambda: clock[0])
        monkeypatch.setattr(coordination, "_read_wait", wait)
        cap = None
        try:
            if stage == "identity":
                cap = writer.seal_chunk()
            monkeypatch.setattr(target, "open_file", deny)
            with pytest.raises(PermissionError) as caught:
                library.register_chunk(cap) if cap is not None else writer.seal_chunk()
            assert caught.value is error and len(calls) == 3
            assert library._db.execute("SELECT count(*) FROM chunks").fetchone()[0] == 0
            path = writer.path if stage == "identity" else writer.staging_path
            assert (path / "audio.pcm").read_bytes() == block().payload
            assert len((path / "blocks.jsonl").read_bytes().splitlines()) == 1
        finally:
            monkeypatch.setattr(target, "open_file", original)
            if cap is not None:
                cap.release()
            writer.abort()
        recovered = library.recover_session("s")
        assert (recovered["recovered"], recovered["adopted"]) == (
            (1, 0) if stage == "readback" else (0, 1)
        )
        descriptors = library.chunks("s")
        assert sum(d.frame_count for d in descriptors) == 4
        assert (
            b"".join(
                (library.root / d.relative_path / "audio.pcm").read_bytes() for d in descriptors
            )
            == block().payload
        )


# --- FIX-R23 (U2P-R-23): recording and recovery keep a committed registration ---------
# Sealed case-space build/g04-f3-hold-u2-implementation/fix-r23/case-space.md section 3.


def u23_rig(library, monkeypatch, *, point, hold):
    """JUMP (exhausted 5 s budget) plus a real root HOLDER at the named point:
    post = right after the native COMMIT returned, pre = at the first catalog SELECT."""
    real, jump, armed, events = time.monotonic, [0.0], [True], {}
    monkeypatch.setattr(library_module, "_registration_clock", lambda: real() + jump[0])

    def registering():
        bound = getattr(library._sql_bounds, "current", None)
        return bound is not None and bound.kind == "register"

    def fire():
        armed[0] = False
        jump[0] = 6.0
        held = threading.Event()

        def run():
            library._mutex.acquire()
            try:
                held.set()
                time.sleep(hold)
            finally:
                library._mutex.release()

        events["holder"] = threading.Thread(target=run, name="u23-holder", daemon=True)
        events["holder"].start()
        assert held.wait(5), "the holder must own root before the registration continues"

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


def u23_catalog_rows(library, session_id):
    with sqlite3.connect(library.db_path) as peer:
        count = peer.execute(
            "SELECT COUNT(*) FROM chunks WHERE session_id=?", (session_id,)
        ).fetchone()[0]
    peer.close()
    return count


def u23_unregistered_bundle(library):
    """A published bundle the catalog does not know yet (recovery adopts it)."""
    library.create_session("s")
    writer = ChunkWriter(library.root, block())
    writer.append(block())
    capability = writer.seal_chunk()
    capability.release()
    writer.abort()
    return writer.path


@pytest.mark.parametrize(
    "case", ("V4b", "R1", "R2"), ids=[f"G04-HU2-U23-{c}" for c in ("V4b", "R1", "R2")]
)
def test_committed_registration_survives_a_late_root_section(tmp_path, monkeypatch, case):
    """FIX-R23: a budget exhausted while root is briefly held after COMMIT never stops the
    recording or quarantines a bundle; before COMMIT recovery reports SQLite BUSY."""
    with Library(tmp_path) as library:
        events: dict = {}
        try:
            if case == "V4b":
                service = RecordingService(
                    library, {t: FORMAT for t in ("mic", "system")}, session_id="s", chunk_frames=4
                )
                service.start()
                events = u23_rig(library, monkeypatch, point="post", hold=0.2)
                try:
                    for index in range(3):
                        for track in service.formats:
                            assert service.submit(
                                block(index, track=track, epoch=service.epochs[track])
                            )
                    result = service.stop(timeout=30)
                    assert result["state"] == "FINALIZED" and result["frame_count"] == 24
                    assert len(library.chunks("s")) == 6 and not service.worker_alive
                finally:
                    service.join_writer()
                # FIX-R24: the ring also keeps capture admission waits; compare publication.
                # FIX-R25 (U2P-R-27): another registration may also wait for root after its
                # COMMIT (CI timing); only the injected one is past its deadline.
                waits = [w for w in library._publication_waits if w["phase"] == "publication"]
                late = [w for w in waits if w["past_deadline"]]
                assert [(w["kind"], w["outcome"]) for w in late] == [("register", "acquired")]
                assert {(w["kind"], w["outcome"]) for w in waits if not w["past_deadline"]} <= {
                    ("register", "acquired")
                }
                assert not [w for w in library._publication_waits if w["outcome"] == "stalled"]
            elif case == "R1":
                u23_unregistered_bundle(library)
                events = u23_rig(library, monkeypatch, point="post", hold=0.2)
                result = library.recover_session("s")
                assert (result["adopted"], result["quarantined"]) == (1, 0)
                assert "INVALID_BUNDLE" not in result["warnings"]
                assert [d["status"] for d in result["details"]].count("ADOPTED") == 1
                assert u23_catalog_rows(library, "s") == 1
                waits = list(library._publication_waits)
                assert [(w["outcome"], w["past_deadline"]) for w in waits] == [("acquired", True)]
            else:
                bundle = u23_unregistered_bundle(library)
                events = u23_rig(library, monkeypatch, point="pre", hold=1.0)
                with pytest.raises(sqlite3.OperationalError) as caught:
                    library.recover_session("s")
                assert caught.value.args == ("database is locked",)
                assert caught.value.sqlite_errorcode == 5
                assert any("origin=permit" in n for n in getattr(caught.value, "__notes__", []))
                events["holder"].join(10)
                assert u23_catalog_rows(library, "s") == 0 and bundle.is_dir()
                library._db.set_trace_callback(None)
                again = library.recover_session("s")  # nothing was condemned
                assert (again["adopted"], again["quarantined"]) == (1, 0)
        finally:
            library._db.set_trace_callback(None)
            if "holder" in events:
                events["holder"].join(10)
                assert not events["holder"].is_alive()


# --- FIX-R24 (U2P-R-24): a capture registration waits without the registration budget --
# Sealed case-space build/g04-f3-hold-u2-implementation/fix-r24/case-space.md section 3.


def u24_recording(library):
    service = RecordingService(
        library, {t: FORMAT for t in ("mic", "system")}, session_id="s", chunk_frames=4
    )
    service.start()
    return service


def u24_submit(service, index):
    for track in service.formats:
        assert service.submit(block(index, track=track, epoch=service.epochs[track]))


def u24_waits(library, point=None, outcome=None):
    return [
        w
        for w in library._publication_waits
        if w.get("phase") == "admission"
        and (point is None or w["point"] == point)
        and (outcome is None or w["outcome"] == outcome)
    ]


def u24_capture_registering(library):
    bound = getattr(library._sql_bounds, "current", None)
    return (
        bound is not None
        and bound.kind == "register"
        and getattr(library._sql_capture, "value", None) is not None
    )


def u24_slow_commit(library, stall, target, pin=None):
    """probe_precommit: the first COMMIT of the thread named mgmt sleeps ``stall`` s (fsync
    stall model) on another session; nothing of the product is replaced. U2-FOLLOWUP-S3: with
    ``pin`` (an Event) that COMMIT first waits for it, so the stall starts at that event."""
    armed, began, result = [True], threading.Event(), {}
    content = None
    if target == "content":
        library.create_session("other")
        content = ContentStore(library)

    def trace(statement):
        if (
            armed[0]
            and threading.current_thread().name == "mgmt"
            and statement.strip().upper() == "COMMIT"
        ):
            armed[0] = False
            began.set()
            if pin is not None:
                pin.wait(10)  # the stall starts when the pinned event happens
            time.sleep(stall)

    library._db.set_trace_callback(trace)
    native = getattr(content, "_db", None)
    if isinstance(native, sqlite3.Connection):
        native.set_trace_callback(trace)  # as the probe: the store's own connection

    def mgmt():
        try:
            if content is not None:
                content.create_transcript("other", [Segment("s1", 0, 1, "probe")])
            else:
                library.create_session("other")
            result["mgmt"] = "ok"
        except BaseException as error:  # noqa: BLE001 - reported by the row
            result["mgmt"] = repr(error)

    worker = threading.Thread(target=mgmt, name="mgmt", daemon=True)
    worker.start()
    assert began.wait(10), "the slow management COMMIT must start"
    return worker, result, content


def u24_jump_rig(library, monkeypatch, *, at, lock=None, hold=0.3):
    """JUMP the registration clock past its 5 s budget at the first capture registration,
    optionally with a real holder of root or of the gate dict lock."""
    real, jump, armed, events = time.monotonic, [0.0], [True], {}
    monkeypatch.setattr(library_module, "_registration_clock", lambda: real() + jump[0])

    def fire():
        armed[0] = False
        jump[0] = 6.0
        events["in_transaction"] = library._db.in_transaction  # U2-FOLLOWUP-S3: U24-SR premise
        if lock is None:
            return
        target = library._mutex if lock == "root" else library._sql_gates_lock
        held = threading.Event()

        def run():
            target.acquire()
            try:
                held.set()
                time.sleep(hold)
            finally:
                target.release()

        events["holder"] = threading.Thread(target=run, name="u24-holder", daemon=True)
        events["holder"].start()
        assert held.wait(5), "the holder must own its lock before the registration goes on"

    if at == "select":

        def trace(statement):
            if (
                armed[0]
                and statement.startswith("SELECT descriptor FROM chunks WHERE chunk_id")
                and u24_capture_registering(library)
            ):
                fire()

        library._db.set_trace_callback(trace)
    else:
        coordinator = library._sql_owner.coordinator
        original = coordinator.request

        def request(*args, **kwargs):
            result = original(*args, **kwargs)
            if armed[0] and result.kind == "capture":
                fire()
            return result

        monkeypatch.setattr(coordinator, "request", request)
    return events


def u24_causes(error):
    seen, out = set(), []
    while error is not None and id(error) not in seen:
        seen.add(id(error))
        out.append(error)
        error = error.__cause__ or error.__context__
    return out


def u24_precommit(library, caplog, target):
    """U24-M/C: a 5.5 s COMMIT of an unrelated D holder while the recording registers.
    U2-FOLLOWUP-S3 (DEF-U2-U24MC-SENSITIVITY): the stall starts when the capture registration
    requests D, so its D wait passes the old 5 s budget on any host (a slow writer or sealer no
    longer shortens it)."""
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    service = u24_recording(library)
    coordinator = library._sql_owner.coordinator
    requested = threading.Event()
    original_request = coordinator.request

    def request(*args, **kwargs):
        result = original_request(*args, **kwargs)
        if result.kind == "capture":  # only a registration with a capture proof
            requested.set()
        return result

    worker = content = None
    try:
        u24_submit(service, 0)
        await_condition(lambda: len(library.chunks("s")) >= 2, deadline=10)
        coordinator.request = request  # block 1's registrations come after this
        worker, result, content = u24_slow_commit(library, 5.5, target, pin=requested)
        time.sleep(0.1)
        u24_submit(service, 1)
        worker.join(30)
        assert result["mgmt"] == "ok"
        assert requested.is_set()  # the stall was pinned to the capture's D request
        library._db.set_trace_callback(None)
        u24_submit(service, 2)
        stop = service.stop(timeout=30)
        assert stop["state"] == "FINALIZED" and stop["frame_count"] == 24
    finally:
        vars(coordinator).pop("request", None)
        library._db.set_trace_callback(None)
        if worker is not None:
            worker.join(30)
        if content is not None:
            content.close()
        service.join_writer()
    ids = [descriptor.chunk_id for descriptor in library.chunks("s")]
    assert len(ids) == 6 and len(set(ids)) == 6
    waits = u24_waits(library, "D", "acquired")
    # decision-r27 S3-2: the wait itself passed the old 5 s budget (implies the former >= 4.0)
    longest = max((w["seconds"] for w in waits), default=0.0)
    assert longest >= 5.0, list(library._publication_waits)
    assert not [w for w in library._publication_waits if w["outcome"] == "stalled"]
    lines = [r.getMessage() for r in caplog.records if r.name == "recoryn.storage.library"]
    assert any("REGISTRATION_ADMISSION_WAIT point=D outcome=acquired" in m for m in lines)
    return {"waits": waits}


def u24_jump(library, monkeypatch, *, at, lock=None):
    """U24-O/R/G: the 5 s budget is exhausted (JUMP) at a named capture wait point."""
    service = u24_recording(library)
    events = u24_jump_rig(library, monkeypatch, at=at, lock=lock)
    try:
        for index in range(3):
            u24_submit(service, index)
        stop = service.stop(timeout=30)
        assert stop["state"] == "FINALIZED" and stop["frame_count"] == 24
        assert len(library.chunks("s")) == 6 and not service.storage_failed
    finally:
        library._db.set_trace_callback(None)
        service.join_writer()
        if "holder" in events:
            events["holder"].join(10)
            assert not events["holder"].is_alive()
    assert not [w for w in library._publication_waits if w["outcome"] == "stalled"]
    if lock is not None:
        assert u24_waits(library, lock, "acquired"), list(library._publication_waits)
    return {"waits": list(library._publication_waits)}


def u24_limit(library, monkeypatch, caplog):
    """U24-L: beyond the admission limit the recording stops with the closed code."""
    monkeypatch.setattr(library_module, "_ADMISSION_LIMIT", 0.3, raising=False)
    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_SLICE", 0.1)
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    service = u24_recording(library)
    worker = None
    try:
        u24_submit(service, 0)
        await_condition(lambda: len(library.chunks("s")) >= 2, deadline=10)
        worker, result, _ = u24_slow_commit(library, 1.5, "library")
        time.sleep(0.1)
        u24_submit(service, 1)
        await_condition(lambda: service.storage_failed, deadline=10)
        worker.join(30)
        assert result["mgmt"] == "ok"
        library._db.set_trace_callback(None)
        causes = u24_causes(service._writer_error)
        assert any(
            isinstance(c, StateConflict) and c.args == ("REGISTRATION_ADMISSION_STALLED",)
            for c in causes
        ), causes
        assert not any(isinstance(c, sqlite3.OperationalError) for c in causes), causes
        try:
            service.stop(timeout=30)
        except RecordingError:
            pass  # the storage failure is the row's subject, not the stop result
    finally:
        library._db.set_trace_callback(None)
        if worker is not None:
            worker.join(30)
        service.join_writer()
    queue = library._sql_owner.coordinator
    with queue._condition:
        assert queue._requests == {} and queue._proofs == {} and queue._active is None
    # DEF-TPOST-OBS (§22.6.4, decision 4): health post-commit records are not this row's.
    waits = [w for w in list(library._publication_waits) if w["phase"] != "health_post_commit"]
    last = waits[-1]
    assert (last["phase"], last["point"], last["outcome"]) == ("admission", "D", "stalled")
    lines = [r.getMessage() for r in caplog.records if r.name == "recoryn.storage.library"]
    stalled = [line for line in lines if "REGISTRATION_ADMISSION_WAIT" in line]
    assert len(stalled) == 1
    assert re.fullmatch(
        r"REGISTRATION_ADMISSION_WAIT point=D outcome=stalled seconds=\d+\.\d{3}", stalled[0]
    )
    assert u23_catalog_rows(library, "s") == 2  # the stalled chunk was never committed
    recovered = library.recover_session("s")
    assert recovered["quarantined"] == 0
    assert not [w for w in recovered["warnings"] if w.startswith("INVALID_")]
    adopted = recovered["adopted"] + recovered["recovered"]
    assert adopted >= 1
    assert u23_catalog_rows(library, "s") == 2 + adopted
    return {"message": stalled[0], "recovered": adopted}


def u24_recovery_stall(library, monkeypatch):
    """U24-B (S3-b): a publication stall inside recovery keeps its closed code."""
    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_LIMIT", 0.3)
    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_SLICE", 0.1)
    bundle = u23_unregistered_bundle(library)
    events = u23_rig(library, monkeypatch, point="post", hold=1.5)
    try:
        with pytest.raises(StateConflict) as caught:
            library.recover_session("s")
        assert caught.value.args == ("REGISTRATION_PUBLICATION_STALLED",)
    finally:
        events["holder"].join(10)
        assert not events["holder"].is_alive()
    assert u23_catalog_rows(library, "s") == 1 and bundle.is_dir()
    again = library.recover_session("s")
    assert again["quarantined"] == 0 and "INVALID_BUNDLE" not in again["warnings"]
    assert u23_catalog_rows(library, "s") == 1
    return {"again": again["warnings"]}


U24_CASES = ("M", "C", "O", "R", "G", "L", "B")


@pytest.mark.parametrize("case", U24_CASES, ids=[f"G04-HU2-U24-{c}" for c in U24_CASES])
def test_capture_admission_waits(tmp_path, monkeypatch, caplog, case):
    """FIX-R24: an unrelated D holder, root or gate lock held past the 5 s registration
    budget never stops a recording; beyond the admission limit the code is closed."""
    with Library(tmp_path) as library:
        if case in ("M", "C"):
            record = u24_precommit(library, caplog, "library" if case == "M" else "content")
        elif case == "O":
            record = u24_jump(library, monkeypatch, at="select")
        elif case == "R":
            record = u24_jump(library, monkeypatch, at="select", lock="root")
        elif case == "G":
            record = u24_jump(library, monkeypatch, at="request", lock="gate")
        elif case == "L":
            record = u24_limit(library, monkeypatch, caplog)
        else:
            record = u24_recovery_stall(library, monkeypatch)
    (tmp_path / f"U24-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf8"
    )


# --- U2-FOLLOWUP-S3 (DEF-U2-PR12-ROWS, decision-r27 S3-3): the two pre-COMMIT stall points --
# Reviewer probes PR-1/PR-2 (build/g04-f3-hold-u2-implementation/fix-r24/review-root-r1/tools/
# test_review_r24_probe.py) as rows; sealed case-space build/u2-followup-s3/case-space.md 2.
U24_STALL_CASES = {"SR": ("select", "root"), "SG": ("request", "gate")}
STALLED = "REGISTRATION_ADMISSION_STALLED"


def u24_stall(library, monkeypatch, caplog, *, at, lock):
    """U24-SR/SG: a capture admission stall in the registration transaction (root re-acquired
    after the first catalog SELECT) or at the gate dict lock keeps the closed code, commits
    nothing (no fence, no chunk row), leaves the coordinator empty, and recovery takes both."""
    monkeypatch.setattr(library_module, "_ADMISSION_LIMIT", 0.4)
    monkeypatch.setattr(library_module, "_PUBLICATION_ROOT_SLICE", 0.1)
    caplog.set_level(logging.WARNING, logger="recoryn.storage.library")
    service = u24_recording(library)
    events = u24_jump_rig(library, monkeypatch, at=at, lock=lock, hold=1.5)
    try:
        u24_submit(service, 0)
        await_condition(lambda: service.storage_failed, deadline=10)
        if at == "select":
            assert events["in_transaction"] is True  # the stall is inside the transaction
        causes = u24_causes(service._writer_error)
        assert any(isinstance(c, StateConflict) and c.args == (STALLED,) for c in causes), causes
        assert not any(isinstance(c, sqlite3.OperationalError) for c in causes), causes
        assert "s" not in library._sql_fenced  # no COMMIT was attempted
        events["holder"].join(10)
        assert not events["holder"].is_alive()
        library._db.set_trace_callback(None)
        try:
            service.stop(timeout=30)
        except RecordingError:
            pass  # the storage failure is the row's subject, not the stop result
    finally:
        library._db.set_trace_callback(None)
        service.join_writer()
    queue = library._sql_owner.coordinator
    with queue._condition:
        assert queue._requests == {} and queue._proofs == {} and queue._active is None
    # DEF-TPOST-OBS (§22.6.4, decision 4): health post-commit records are not this row's.
    waits = [w for w in list(library._publication_waits) if w["phase"] != "health_post_commit"]
    last = waits[-1]
    assert (last["phase"], last["point"], last["outcome"]) == ("admission", lock, "stalled")
    lines = [r.getMessage() for r in caplog.records if r.name == "recoryn.storage.library"]
    stalled = [line for line in lines if "REGISTRATION_ADMISSION_WAIT" in line]
    assert len(stalled) == 1
    assert re.fullmatch(
        rf"REGISTRATION_ADMISSION_WAIT point={lock} outcome=stalled seconds=\d+\.\d{{3}}",
        stalled[0],
    )
    assert u23_catalog_rows(library, "s") == 0
    recovered = library.recover_session("s")
    # two tracks, block 0: the stalled registration's published bundle is adopted and the
    # chunk the failed sealer aborted is recovered from its staging
    assert (recovered["adopted"], recovered["recovered"], recovered["quarantined"]) == (1, 1, 0)
    assert not [w for w in recovered["warnings"] if w.startswith("INVALID_")]
    return {"message": stalled[0], "last": last}


@pytest.mark.parametrize(
    "case", tuple(U24_STALL_CASES), ids=[f"G04-HU2-U24-{c}" for c in U24_STALL_CASES]
)
def test_capture_admission_stall_points(tmp_path, monkeypatch, caplog, case):
    """U2-FOLLOWUP-S3: the pre-COMMIT stalls U24 left without rows (decision-r27 S3-3)."""
    at, lock = U24_STALL_CASES[case]
    with Library(tmp_path) as library:
        record = u24_stall(library, monkeypatch, caplog, at=at, lock=lock)
    (tmp_path / f"U24-{case}.json").write_text(
        json.dumps(record, indent=2, sort_keys=True, default=str), encoding="utf8"
    )
