"""G17 strict crash cuts and media I/O failures; all inputs are synthetic PCM."""

from __future__ import annotations

import errno
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from itertools import product
from pathlib import Path

import pytest

from recoryn.app.recording import RecordingError, RecordingService
from recoryn.storage import Library, chunks
from recoryn.storage.chunks import has_active_writer
from tests.unit.test_append_durability import FORMAT, Harness, IOTrace, TrackedLock, block

pytestmark = pytest.mark.integration

# The actor exercises the actual RecordingService, queue, writer, sealer and Library.
# A shared checkpoint image avoids paying for three identical child starts; each
# persistence row below runs recovery on its own faulted copy, independently.
CHILD = r"""
import faulthandler,json,os,sys,threading,time
from pathlib import Path
# FIX-R23 (B): a stalled actor leaves its stacks in actor.log before the parent's guard.
faulthandler.enable(file=sys.stderr)
faulthandler.dump_traceback_later(55,exit=False,file=sys.stderr)
root=Path(sys.argv[1]);stage=int(sys.argv[2]);tracks=("mic","system")[:int(sys.argv[3])]
tree=Path(sys.argv[4]);sys.path[:0]=[str(tree/'src'),str(tree)]
import recoryn
assert Path(recoryn.__file__).resolve().is_relative_to(tree/'src')
from recoryn.app.recording import RecordingService
from recoryn.capture.queue import BoundedCaptureQueue
from recoryn.storage import Library,ChunkWriter,chunks
from tests.unit.test_append_durability import FORMAT,block,IOTrace
import pytest,queue
(root.parent/'started.json').write_text(json.dumps({'pid':os.getpid()}),encoding='utf-8')
patch=pytest.MonkeyPatch();freeze=threading.RLock();offered=threading.Event()
armed=False;marked=False;infos={};accepted=[]
library=Library(root);io=IOTrace(library.root,patch,library=library)
service=RecordingService(library,{t:FORMAT for t in tracks},session_id='s',chunk_frames=4)

def checkpoint():
 global marked
 if marked:return
 marked=True
 assert offered.wait(10)
 rows=[]
 for info in infos.values():
  writer=info['writer'];location=writer.path if writer.path.exists() else writer.staging_path
  rows.append({k:v for k,v in info.items() if k!='writer'}|{'location':location.relative_to(root).as_posix()})
 value={'stage':stage,'pid':os.getpid(),'origin':recoryn.__file__,'accepted':accepted,
        'writers':rows,'worker_alive':service.worker_alive}
 target=root.parent/'ready.json';temporary=target.with_suffix('.tmp');deadline=time.monotonic()+5
 while True:
  try:
   temporary.write_text(json.dumps(value),encoding='utf-8');os.replace(temporary,target);break
  except PermissionError:
   if time.monotonic()>=deadline:raise
   time.sleep(.005)
 faulthandler.cancel_dump_traceback_later()
 threading.Event().wait()

original_init=ChunkWriter.__init__
def init(self,*args,**kwargs):
 original_init(self,*args,**kwargs)
 with freeze:
  infos[self.chunk_id]={'writer':self,'track':self.track_id,'sequence':None,'records':[],
   'pcm_sync':0,'journal_sync':0,'descriptor_sync':False,'cataloged':False}
patch.setattr(ChunkWriter,'__init__',init)

original_append=ChunkWriter.append
def append(self,item):
 with freeze:infos[self.chunk_id]['sequence']=item.sequence
 result=original_append(self,item)
 if armed and item.sequence==1 and stage==8:
  service._checkpoint_health(force=True)
  with freeze:checkpoint()
 return result
patch.setattr(ChunkWriter,'append',append)

def info_for(path):
 for info in infos.values():
  if path.parent in (info['writer'].staging_path,info['writer'].path):return info
 raise AssertionError(path)

def write(path,stream,data):
 with freeze:
  info=info_for(path);target=armed and info['sequence']==1
  if target and (stage==2 and path.name=='audio.pcm' or stage==5 and path.name=='blocks.jsonl'):
   stream.write(data[:max(1,len(data)//2)]);checkpoint()
  io.original_write(stream,data)
  if path.name=='blocks.jsonl':
   record=json.loads(data)
   info['records'].append([record['metadata']['sequence'],os.fstat(stream.fileno()).st_size,
                           record['offset']+record['length']])
io.write_hook=write

def sync(stream):
 path=io.paths[id(stream)]
 assert not io.mutex.owned and not io.registry.owned and not io.coordination.owned
 with freeze:
  info=info_for(path);target=armed and info['sequence']==1;name=path.name
  if target and (stage==3 and name=='audio.pcm' or stage==6 and name=='blocks.jsonl'
                 or stage==10 and name=='descriptor.json'):checkpoint()
  io.original_sync(stream)
  if name=='audio.pcm':info['pcm_sync']=os.fstat(stream.fileno()).st_size
  elif name=='blocks.jsonl':info['journal_sync']=os.fstat(stream.fileno()).st_size
  else:info['descriptor_sync']=True
  if target and (stage==4 and name=='audio.pcm' or stage==7 and name=='blocks.jsonl'):checkpoint()
patch.setattr(chunks,'sync',sync)

def open_cut(path):
 # G17-C-STAGE14: IOTrace calls this with root held, before the 'xb' open. Only the
 # journal creation of the armed sequence-1 writer cuts: its audio.pcm exists (0 B).
 if path.name!='blocks.jsonl':return
 with freeze:
  info=info_for(path)
  if armed and info['sequence']==1:checkpoint()
if stage==14:io.open_hook=open_cut

original_publish=ChunkWriter._publish
def publish(self):
 with freeze:
  result=original_publish(self)
  if armed and infos[self.chunk_id]['sequence']==1 and stage==11:checkpoint()
  return result
patch.setattr(ChunkWriter,'_publish',publish)

original_register=library.register_chunk
def register(value):
 result=original_register(value)
 descriptor=getattr(value,'descriptor',value)
 with freeze:
  infos[descriptor.chunk_id]['cataloged']=True
  if armed and descriptor.first_sequence==1 and stage==12:checkpoint()
 return result
library.register_chunk=register

original_get=BoundedCaptureQueue.get
def get(self,*args,**kwargs):
 value=original_get(self,*args,**kwargs)
 if armed and value.sequence==1 and stage==1:
  with freeze:checkpoint()
 return value
patch.setattr(BoundedCaptureQueue,'get',get)

original_seal_get=queue.Queue.get
def seal_get(self,*args,**kwargs):
 value=original_seal_get(self,*args,**kwargs)
 if isinstance(value,ChunkWriter) and armed and infos[value.chunk_id]['sequence']==1 and stage==9:
  with freeze:checkpoint()
 return value
patch.setattr(queue.Queue,'get',seal_get)

original_finish=library.finish_capture_health
def finish(*args,**kwargs):
 if armed and stage==13:
  with freeze:checkpoint()
 return original_finish(*args,**kwargs)
library.finish_capture_health=finish

# CI-TIMING-04-FIX A-2: the recorder's own health debt, seen after every worker join (before a
# G-P08b B3 close clears it) and at every recover; plus which path closed it. In this actor
# these calls happen only inside stop().
def debt():
 return bool(service._health_deferred or service._deferred_health_runs or getattr(service,'_write_deferred_runs',()))
debt_seen=[];recover_calls=[];resolved_calls=[]
original_join=service._join_workers
def join_workers(*args,**kwargs):
 value=original_join(*args,**kwargs)
 debt_seen.append(debt())
 return value
service._join_workers=join_workers
original_recover=library.recover_session
def recover(*args,**kwargs):
 recover_calls.append(1)
 debt_seen.append(debt())
 return original_recover(*args,**kwargs)
library.recover_session=recover
original_resolve=getattr(library,'resolve_capture_health_deferral',None)
if original_resolve is not None:
 def resolve(*args,**kwargs):
  value=original_resolve(*args,**kwargs)
  resolved_calls.append(1)
  return value
 library.resolve_capture_health_deferral=resolve

service.start()
for track in tracks:
 item=block(0,track=track,epoch=service.epochs[track]);assert service.submit(item)
 accepted.append([track,0])
deadline=time.monotonic()+10
while len(library.chunks('s'))!=len(tracks):
 assert time.monotonic()<deadline and not service.health_snapshot()['storage_failed']
 time.sleep(.002)
armed=True
for track in tracks:
 item=block(1,track=track,epoch=service.epochs[track]);assert service.submit(item)
 accepted.append([track,1])
offered.set()
if stage==13:
 result=service.stop(timeout=30)
 if not marked:
  # CI-TIMING-04-FIX: the checkpoint blocks inside stop() (finish_capture_health hook), so a
  # returned stop() never reached it (e.g. a deferred try-only health write). Fail now.
  note={'phase':'after-stop','stage':stage,'stop_result':result,'health_deferred':any(debt_seen),
        'stop_recovered':len(recover_calls),'deferral_resolved':len(resolved_calls),
        'worker_alive':service.worker_alive,'threads':[t.name for t in threading.enumerate()],
        'storage_failed':service.health_snapshot()['storage_failed']}
  target=root.parent/'no-checkpoint.json';temporary=target.with_suffix('.tmp')
  temporary.write_text(json.dumps(note,default=str),encoding='utf-8');os.replace(temporary,target)
  sys.stderr.write('G17-HARNESS-NO-SIGNAL '+json.dumps(note,default=str)+'\n');sys.stderr.flush()
  faulthandler.cancel_dump_traceback_later()
  os._exit(3)
while True:
 assert not service.health_snapshot()['storage_failed']
 time.sleep(.01)
"""


@pytest.fixture(scope="module")
def checkpoints(tmp_path_factory):
    return tmp_path_factory.mktemp("g17-checkpoints"), {}


def checkpoint_image(checkpoints, tracks, stage):
    directory, cache = checkpoints
    key = (tracks, stage)
    if key in cache:
        return cache[key]
    # FIX-R23 (B): every attempt owns a fresh directory and removes it when it fails, so
    # a later row of the same key judges its own attempt (never a FileExistsError).
    artifact = Path(tempfile.mkdtemp(dir=directory, prefix=f"tracks{tracks}-C{stage:02}-"))
    try:
        cache[key] = _checkpoint_attempt(artifact, tracks, stage)
    except BaseException:
        shutil.rmtree(artifact, ignore_errors=True)
        raise
    return cache[key]


# Liveness guards, not oracles (decision-r23 B): local stage-13 actors are ready in
# 0.5-0.7 s (max 2.4 s over 25 runs); CI 3.11 ran about 2x slower with coverage tracing
# of subprocesses. Start (interpreter + imports) and work (open, record, checkpoint) are
# bounded separately; work exceeds the actor's own service.stop(timeout=30) so its
# diagnostics come first, and both stay inside faulthandler_timeout=600.
START_GUARD, WORK_GUARD = 120.0, 60.0


class HarnessNoSignal(AssertionError):
    """CI-TIMING-04-FIX: the stage-13 actor's stop() returned without the checkpoint."""


def _checkpoint_attempt(artifact, tracks, stage, *, child=CHILD, work_guard=WORK_GUARD):
    root, script = artifact / "library", artifact / "actor.py"
    script.write_text(child, encoding="utf-8")
    tree = Path(__file__).resolve().parents[2]
    # Windows venv python.exe is a launcher; own the actual interpreter handle.
    interpreter = getattr(sys, "_base_executable", sys.executable)
    site = Path(sys.prefix) / (
        "Lib/site-packages"
        if os.name == "nt"
        else f"lib/python{sys.version_info.major}.{sys.version_info.minor}/site-packages"
    )
    command = [interpreter, str(script), str(root), str(stage), str(tracks), str(tree)]
    with (artifact / "actor.log").open("wb") as log:
        process = subprocess.Popen(
            command,
            cwd=tree,
            env={
                **os.environ,
                "PYTHONPATH": os.pathsep.join((str(tree / "src"), str(site))),
                "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONUNBUFFERED": "1",
                "QT_QPA_PLATFORM": "offscreen",
            },
            stdout=log,
            stderr=subprocess.STDOUT,
        )
        try:
            started = time.monotonic()
            phase, deadline = "start", started + START_GUARD
            ready = artifact / "ready.json"
            while True:
                try:
                    value = json.loads(ready.read_bytes())
                    break
                except (FileNotFoundError, PermissionError):
                    if phase == "start" and (artifact / "started.json").exists():
                        phase, deadline = "work", time.monotonic() + work_guard
                    if time.monotonic() >= deadline or process.poll() is not None:
                        text = (artifact / "actor.log").read_text(errors="replace")
                        note = artifact / "no-checkpoint.json"
                        if note.exists():
                            # The attempt directory is removed on failure: carry the note.
                            body = note.read_text(encoding="utf-8")
                            cause = (
                                "[recorder health deferral observed]"
                                if json.loads(body).get("health_deferred")
                                else "[NO recorder health deferral: finish_capture_health was "
                                "skipped on a non-deferred stop; check the product path]"
                            )
                            raise HarnessNoSignal(
                                "HARNESS_NO_SIGNAL: stage-13 stop() returned without the "
                                f"checkpoint {cause} (exit {process.poll()}, "
                                f"{round(time.monotonic() - started, 1)} s): {body}"
                                + "\n"
                                + text[-2000:]
                            ) from None
                        raise AssertionError(
                            (
                                command,
                                phase,
                                round(time.monotonic() - started, 1),
                                process.poll(),
                                text[-4000:],
                            )
                        ) from None
                    time.sleep(0.005)
            assert value["pid"] == process.pid
            assert Path(value["origin"]).resolve().is_relative_to(tree / "src")
            assert value["stage"] == stage
            if stage == 13:
                assert value["worker_alive"] is False
        finally:
            if process.poll() is None:
                process.kill()  # only the child handle this fixture owns
            process.wait(timeout=15)
    return root, value


C = list(product((1, 2), range(1, 14), ("kill", "sync-prefix", "tear")))
# G17-C-STAGE14 (decision-r21 T2): the deterministic kill between this writer's audio.pcm
# and blocks.jsonl creation, appended as G17-C-079..084 (no existing ID renumbered).
C14 = list(product((1, 2), (14,), ("kill", "sync-prefix", "tear")))


T1_REFUSAL = "T1: a writer with journaled records lost audio.pcm or blocks.jsonl"


def crash_expectations(root, observed, tracks, persistence):
    """Per-writer oracle on one faulted copy: (expected sequences per track, optional)."""
    expected = {t: [] for t in ("mic", "system")[:tracks]}
    optional = set()
    for info in observed["writers"]:
        path = root / info["location"]
        if not path.exists():
            continue
        pcm, journal, descriptor = (
            path / "audio.pcm",
            path / "blocks.jsonl",
            path / "descriptor.json",
        )
        if not (pcm.exists() and journal.exists()):
            # The kill can land between this writer's audio.pcm and blocks.jsonl creation:
            # its _open runs without the checkpoint's freeze, after the snapshot. Nothing
            # of it was journaled at the snapshot, so it keeps no sequence (FIX-R21).
            assert info["records"] == [], T1_REFUSAL
            continue
        pcm_limit, journal_limit = pcm.stat().st_size, journal.stat().st_size
        if persistence != "kill":
            for file, limit in ((pcm, info["pcm_sync"]), (journal, info["journal_sync"])):
                size = file.stat().st_size
                surviving = min(size, limit + int(persistence == "tear" and size > limit))
                with file.open("r+b") as stream:
                    stream.truncate(surviving)
            pcm_limit, journal_limit = pcm.stat().st_size, journal.stat().st_size
            if descriptor.exists() and not info["descriptor_sync"]:
                if persistence == "sync-prefix":
                    descriptor.unlink()
                else:
                    descriptor.write_bytes(b'{"schema_version":')
                    optional.add(info["track"])
        for sequence, journal_end, pcm_end in info["records"]:
            if journal_end <= journal_limit and pcm_end <= pcm_limit:
                expected[info["track"]].append(sequence)
    return expected, optional


def assert_stage14_landing(root, observed):
    """G17-C-079..084: the cut landed between audio.pcm and blocks.jsonl of one writer.

    The single consumer thread stops at the cut, so the other track's sequence-1 writer is
    never created; exactly one sequence-1 writer exists, with an empty audio.pcm only."""
    targets = [info for info in observed["writers"] if info["sequence"] == 1]
    assert len(targets) == 1, targets
    target = targets[0]
    location = root / target["location"]
    assert (location / "audio.pcm").stat().st_size == 0
    assert not (location / "blocks.jsonl").exists()
    assert (target["records"], target["pcm_sync"], target["journal_sync"]) == ([], 0, 0)
    assert target["descriptor_sync"] is False and target["cataloged"] is False


@pytest.mark.parametrize(
    "tracks,stage,persistence", C + C14, ids=[f"G17-C-{i:03}" for i in range(1, 85)]
)
def test_strict_crash_prefix_recovery_and_no_original_overwrite(
    tmp_path, checkpoints, tracks, stage, persistence
):
    source, observed = checkpoint_image(checkpoints, tracks, stage)
    root = tmp_path / "copy"
    shutil.copytree(source, root)
    if stage == 14:
        assert_stage14_landing(root, observed)
    expected, optional = crash_expectations(root, observed, tracks, persistence)
    for values in expected.values():
        values.sort()
        assert values in ([0], [0, 1])
    originals = {
        p.relative_to(root): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and p.name in {"audio.pcm", "blocks.jsonl", "descriptor.json"}
    }
    with Library(root) as library:
        result = library.recover_session("s")
        recovered = library.chunks("s")
        if stage == 14:  # the empty staging is quarantined and reported, never adopted
            assert result["quarantined"] == 1
            assert result["warnings"].count("INVALID_STAGING") == 1
            counts = {t: sum(c.track_id == t for c in recovered) for t in expected}
            assert counts == {t: 1 for t in expected}
        for track, sequences in expected.items():
            saved = sorted(
                (c for c in recovered if c.track_id == track), key=lambda c: c.first_sequence
            )
            actual = b"".join((root / c.relative_path / "audio.pcm").read_bytes() for c in saved)
            wanted = b"".join(block(i, track=track).payload for i in sequences)
            allowed = {wanted, block(0, track=track).payload} if track in optional else {wanted}
            assert actual in allowed
            assert sum(c.frame_count for c in saved) * 2 == len(actual)
        assert all((root / p).read_bytes() == data for p, data in originals.items())
        first = [(c.chunk_id, c.sha256, c.frame_count) for c in recovered]
        again = library.recover_session("s")
        if stage == 14:
            assert again["quarantined"] == 1
            assert again["warnings"].count("INVALID_STAGING") == 1
        assert [(c.chunk_id, c.sha256, c.frame_count) for c in library.chunks("s")] == first
        assert all((root / p).read_bytes() == data for p, data in originals.items())
        health = library.capture_health("s")
        assert health["health_schema_version"] == 2 and health["has_unknown"] is True


@pytest.mark.parametrize("lost", ["blocks.jsonl", "audio.pcm"], ids=["journal", "pcm"])
def test_t1_refuses_a_recorded_writer_without_its_files(tmp_path, checkpoints, lost):
    """G17-T1-NEG (U2P-R-21, FIX-R22): the T1 tolerance covers only a writer that had
    journaled nothing at the snapshot; a recorded writer missing a file is a real loss."""
    source, observed = checkpoint_image(checkpoints, 2, 10)
    root = tmp_path / "copy"
    shutil.copytree(source, root)
    recorded = next(
        info
        for info in observed["writers"]
        if info["records"]
        and (root / info["location"] / "audio.pcm").exists()
        and (root / info["location"] / "blocks.jsonl").exists()
    )
    (root / recorded["location"] / lost).unlink()
    with pytest.raises(AssertionError, match=T1_REFUSAL):
        crash_expectations(root, observed, 2, "kill")


WRITE_FAULTS = list(
    product(("audio.pcm", "blocks.jsonl", "descriptor.json"), ("short", "zero", "full", "badfd"))
)
SYNC_FAULTS = list(
    product(("audio.pcm", "blocks.jsonl", "descriptor.json"), ("eio", "badfd", "pending"))
)
FAULTS = [
    (count, "write", name, fault, n + (0 if count == 1 else 26))
    for count in (1, 2)
    for n, (name, fault) in enumerate(WRITE_FAULTS, 1)
] + [
    (count, "sync", name, fault, n + 12 + (0 if count == 1 else 26))
    for count in (1, 2)
    for n, (name, fault) in enumerate(SYNC_FAULTS, 1)
]


class RawFault:
    """Unbuffered write fault adapter: the real write_all still performs its loop."""

    def __init__(self, stream, fault):
        self.stream, self.fault, self.calls = stream, fault, 0

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.stream.close()

    def write(self, data):
        self.calls += 1
        if self.fault == "short":
            return self.stream.write(data[:2])
        if self.fault == "zero":
            return 0
        if self.fault == "full" and self.calls == 1:
            return self.stream.write(data[:2])
        raise OSError(
            errno.ENOSPC if self.fault == "full" else errno.EBADF, "synthetic media failure"
        )


def pending_sync_case(root, monkeypatch, tracks, name):
    with Library(root) as library:
        service = RecordingService(
            library, {t: FORMAT for t in ("mic", "system")[:tracks]}, session_id="s", chunk_frames=4
        )
        trace = IOTrace(library.root, monkeypatch, library=library)
        gate = TrackedLock(service._gate)
        monkeypatch.setattr(service, "_gate", gate)
        entered, release = threading.Event(), threading.Event()

        def pending(phase, path, stream):
            assert not gate.owned
            if phase == "before" and path.name == name:
                entered.set()
                assert release.wait(10)

        trace.sync_hook = pending
        try:
            service.start()
            for track in service.formats:
                assert service.submit(block(track=track, epoch=service.epochs[track]))
            assert entered.wait(5)
            with pytest.raises(RecordingError, match="WRITER_ACK_PENDING"):
                service.stop(timeout=0.01)
            assert service.worker_alive and has_active_writer(library.root, "s")
            assert (
                library._db.execute(
                    "SELECT status FROM capture_health_runs WHERE session_id='s'"
                ).fetchone()[0]
                == "OPEN"
            )
            release.set()
            assert service.stop(timeout=30)["frame_count"] == tracks * 4
            for track in service.formats:
                assert (
                    b"".join(
                        (root / c.relative_path / "audio.pcm").read_bytes()
                        for c in library.chunks("s")
                        if c.track_id == track
                    )
                    == block(track=track).payload
                )
            assert not service.worker_alive and not has_active_writer(library.root, "s")
        finally:
            release.set()
            service.join_writer()


@pytest.mark.parametrize(
    "count,operation,name,fault,number",
    FAULTS,
    ids=[f"G17-F-{row[-1]:03}" for row in FAULTS],
)
def test_strict_media_faults_keep_prefix_and_never_ack_pending_handles(
    tmp_path, monkeypatch, count, operation, name, fault, number
):
    if fault == "pending":
        pending_sync_case(tmp_path, monkeypatch, count, name)
        return
    h = Harness(tmp_path, monkeypatch)
    writers, adapters = [], []
    try:
        for track in ("mic", "system")[:count]:
            writer = h.writer(track=track)
            writer.append(block(track=track))
            writers.append(writer)
        original_open = chunks.open_file

        def open_fault(path, mode):
            stream = original_open(path, mode)
            if operation == "write" and path.name == "descriptor.json" and mode == "xb":
                stream = RawFault(stream, fault)
                adapters.append(stream)
                h.io.paths[id(stream)] = path
            return stream

        monkeypatch.setattr(chunks, "open_file", open_fault)
        if operation == "write" and name != "descriptor.json":
            for writer in writers:
                field = "_pcm" if name == "audio.pcm" else "_journal"
                original = getattr(writer, field)
                proxy = RawFault(original, fault)
                h.io.paths[id(proxy)] = h.io.paths[id(original)]
                setattr(writer, field, proxy)
                adapters.append(proxy)
        elif operation == "sync":

            def sync_fault(phase, path, stream):
                if phase == "before" and path.name == name:
                    raise OSError(
                        errno.EIO if fault == "eio" else errno.EBADF, "synthetic sync failure"
                    )

            h.io.sync_hook = sync_fault
        for writer in writers:
            prior = (writer.staging_path / "blocks.jsonl").read_bytes()
            action = (
                writer.seal
                if name == "descriptor.json"
                else lambda writer=writer: writer.append(block(1, track=writer.track_id))
            )
            if fault == "short":
                action()
            else:
                with pytest.raises(OSError) as failure:
                    action()
                wanted_errno = (
                    errno.ENOSPC
                    if fault == "full"
                    else errno.EIO
                    if fault == "eio"
                    else errno.EBADF
                )
                if fault != "zero":
                    assert failure.value.errno == wanted_errno
                assert writer._failed and writer._pcm is None and writer._journal is None
                assert not writer.path.exists()
                assert writer._frames == 4
            path = writer.path if writer.path.exists() else writer.staging_path
            pcm = (path / "audio.pcm").read_bytes()
            expected = block(track=writer.track_id).payload
            if name != "descriptor.json":
                if name == "audio.pcm" and operation == "write" and fault in {"zero", "badfd"}:
                    pass
                elif name == "audio.pcm" and operation == "write" and fault == "full":
                    expected += block(1, track=writer.track_id).payload[:2]
                else:
                    expected += block(1, track=writer.track_id).payload
            assert pcm == expected
            journal = (path / "blocks.jsonl").read_bytes()
            assert journal.startswith(prior)
            if name == "blocks.jsonl" and operation == "write" and fault == "full":
                assert len(journal) == len(prior) + 2
            elif name != "descriptor.json" and (
                fault == "short" or name == "blocks.jsonl" and operation == "sync"
            ):
                assert [
                    json.loads(line)["metadata"]["sequence"] for line in journal.splitlines()
                ] == [0, 1]
            else:
                assert journal == prior
        if fault == "short":
            assert all(adapter.calls > 1 for adapter in adapters)
        assert not has_active_writer(h.root, "s") or fault == "short" and name != "descriptor.json"
    finally:
        h.io.sync_hook = None
        h.close()


# CI-TIMING-04-FIX (U2 R26 analysis B, decision R43 U2P-R-31 follow-up): a stage-13 actor
# whose stop() returns without the checkpoint reports and exits at once; the harness names it.
NO_SIGNAL_KEYS = {
    "phase",
    "stage",
    "stop_result",
    "health_deferred",
    "stop_recovered",
    "deferral_resolved",
    "worker_alive",
    "threads",
    "storage_failed",
}
DEFER_ANCHOR = "if stage==13:\n result=service.stop(timeout=30)\n"
EXIT_ANCHOR = (
    "(root.parent/'started.json').write_text(json.dumps({'pid':os.getpid()}),encoding='utf-8')\n"
)
FINISH_HOOK = "library.finish_capture_health=finish\n"
DEFERRAL_OBSERVED = "[recorder health deferral observed]"
NO_DEFERRAL = "[NO recorder health deferral: finish_capture_health was skipped"
# A-2 G17-NS-06: a real write deferral that stop() itself closes. With the G-P08b product the
# stop path B3 (_resolve_closing) closes it (B1 is disabled first); without it, the U2 path
# sets the same direct flags as the CI path (_drain/worker) and stop() recovers it.
B3_PRODUCT = hasattr(RecordingService, "_resolve_closing")
WRITE_DEFERRAL = (
    "from recoryn.storage.library import _HealthDeferred\n"
    "service._next_resolve_attempt=float('inf')\n"
    "service._defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))\n"
    if B3_PRODUCT
    else "service._health_deferred=service._defer_marker_pending=True\n"
)


def _child_with(anchor, before="", after=""):
    assert CHILD.count(anchor) == 1
    return CHILD.replace(anchor, before + anchor + after)


def _no_signal(tmp_path, tracks, child):
    """One stage-13 attempt that must end as HarnessNoSignal; the shared literal checks."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    started = time.monotonic()
    with pytest.raises(HarnessNoSignal) as caught:
        _checkpoint_attempt(artifact, tracks, 13, child=child, work_guard=20.0)
    elapsed = time.monotonic() - started
    message = str(caught.value)
    assert message.startswith("HARNESS_NO_SIGNAL: stage-13 stop() returned without the checkpoint")
    assert "(exit 3, " in message
    note = json.loads((artifact / "no-checkpoint.json").read_text(encoding="utf-8"))
    assert set(note) == NO_SIGNAL_KEYS
    assert (
        note["phase"],
        note["stage"],
        note["worker_alive"],
        note["threads"],
        note["storage_failed"],
    ) == ("after-stop", 13, False, ["MainThread"], False)
    assert note["stop_result"]["state"] == "FINALIZED"
    assert note["stop_result"]["chunk_count"] == 2 * tracks
    assert elapsed < 20.0
    assert not (artifact / "ready.json").exists()
    return message, note


@pytest.mark.parametrize("tracks", [2, 1], ids=["G17-NS-01", "G17-NS-02"])
def test_stage13_stop_without_checkpoint_is_harness_no_signal(tmp_path, tracks):
    """G17-NS-01/02: the recorder's own deferral path (probe B) runs once before stop()."""
    child = _child_with(DEFER_ANCHOR, before="service._defer_health()\n")
    message, note = _no_signal(tmp_path, tracks, child)
    assert (note["health_deferred"], note["stop_recovered"], note["deferral_resolved"]) == (
        True,
        1,
        0,
    )
    assert DEFERRAL_OBSERVED in message
    assert NO_DEFERRAL not in message


def test_g17_ns_05_skipped_finish_without_deferral_is_not_a_deferral(tmp_path):
    """G17-NS-05 (A-2, reviewer mutant PB-P1 shape): finish never runs and nothing deferred."""
    assert CHILD.count(FINISH_HOOK) == 1
    child = CHILD.replace(
        FINISH_HOOK, "library.finish_capture_health=lambda *a,**k:k['expected_health_version']\n"
    )
    message, note = _no_signal(tmp_path, 2, child)
    assert (note["health_deferred"], note["stop_recovered"], note["deferral_resolved"]) == (
        False,
        1,
        0,
    )
    assert NO_DEFERRAL in message
    assert DEFERRAL_OBSERVED not in message


def test_g17_ns_06_write_deferral_closed_inside_stop_is_a_deferral(tmp_path):
    """G17-NS-06 (A-2): a real write deferral closed by stop() (G-P08b B3, else U2 recover)."""
    child = _child_with(DEFER_ANCHOR, before=WRITE_DEFERRAL)
    message, note = _no_signal(tmp_path, 2, child)
    closed_by = (0, 1) if B3_PRODUCT else (1, 0)
    assert (note["health_deferred"], (note["stop_recovered"], note["deferral_resolved"])) == (
        True,
        closed_by,
    )
    assert DEFERRAL_OBSERVED in message
    assert NO_DEFERRAL not in message


def test_g17_ns_03_control_still_reaches_the_checkpoint(tmp_path):
    """G17-NS-03: without the deferral the stage-13 checkpoint is ready as before."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    _, value = _checkpoint_attempt(artifact, 2, 13, work_guard=20.0)
    assert value["stage"] == 13 and value["worker_alive"] is False
    assert not (artifact / "no-checkpoint.json").exists()


def test_g17_ns_04_other_actor_failure_keeps_the_generic_report(tmp_path):
    """G17-NS-04: any other non-zero exit is not classified as a missing harness signal."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    child = _child_with(EXIT_ANCHOR, after="raise SystemExit(2)\n")
    with pytest.raises(AssertionError) as caught:
        _checkpoint_attempt(artifact, 1, 13, child=child, work_guard=20.0)
    assert not isinstance(caught.value, HarnessNoSignal)
    command, phase, seconds, poll, text = caught.value.args[0]
    assert (phase, poll) == ("work", 2)
    assert "HARNESS_NO_SIGNAL" not in str(caught.value)
    assert not (artifact / "no-checkpoint.json").exists()
