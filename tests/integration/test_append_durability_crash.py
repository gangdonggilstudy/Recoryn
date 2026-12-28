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

def checkpoint(via='stage'):
 global marked
 if marked:return
 marked=True
 assert offered.wait(10)
 rows=[]
 for info in infos.values():
  writer=info['writer'];location=writer.path if writer.path.exists() else writer.staging_path
  rows.append({k:v for k,v in info.items() if k!='writer'}|{'location':location.relative_to(root).as_posix()})
 # CI-TIMING-04b A-5: the recorder debt seen so far (debt_seen, below) rides on the value;
 # A-6: so do the resolution counts at the join and at a row's own deferral (resolved_at)
 value={'stage':stage,'pid':os.getpid(),'origin':recoryn.__file__,'accepted':accepted,
        'resolved_at':dict(resolved_at),
        'writers':rows,'worker_alive':service.worker_alive,'via':via,'debt':any(debt_seen)}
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

original_append=ChunkWriter.append_batch
def append_one(self,item):
 with freeze:infos[self.chunk_id]['sequence']=item.sequence
 result=original_append(self,(item,))
 if armed and item.sequence==1 and stage==8:
  service._checkpoint_health(force=True)
  with freeze:checkpoint()
 return result
def append(self,items):
 # DEF-WRITER-THROUGHPUT: the consumer appends batches; one block per write keeps the
 # one-record journal writes that write() below parses
 for item in items:append_one(self,item)
patch.setattr(ChunkWriter,'append_batch',append)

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
  with freeze:checkpoint('finish')
 return original_finish(*args,**kwargs)
library.finish_capture_health=finish

# CI-TIMING-04-FIX A-2: the recorder's own health debt, seen after every worker join (before a
# G-P08b B3 close clears it) and at every recover; plus which path closed it. In this actor
# these calls happen only inside stop().
def debt():
 return bool(service._health_deferred or service._deferred_health_runs or getattr(service,'_write_deferred_runs',()))
debt_seen=[];recover_calls=[];resolved_calls=[];resolved_at={}
original_join=service._join_workers
def join_workers(*args,**kwargs):
 value=original_join(*args,**kwargs)
 debt_seen.append(debt())
 # CI-TIMING-04b A-6: the resolutions this join has seen (B1 before it or while it drained)
 resolved_at['join']=len(resolved_calls)
 # CI-TIMING-04b: with a health debt at this join, finish_capture_health never comes (U2
 # skips it, G-P08b B3 closes without it); this join is the deferral path's stage-13 point.
 if armed and stage==13 and not marked and debt_seen[-1]:
  with freeze:checkpoint('deferral')
 return value
service._join_workers=join_workers
# CI-TIMING-04b A-7 (RR-CT04B-01): B1 calls in flight. One that passed _resolvable_run before a
# row marked its run unknown still resolves; a row's record and NS-06's deferral wait for none.
b1_inflight=[0];b1_lock=threading.Lock();original_b1=service._try_resolve_open
def try_resolve_open():
 with b1_lock:b1_inflight[0]+=1
 try:return original_b1()
 finally:
  with b1_lock:b1_inflight[0]-=1
service._try_resolve_open=try_resolve_open
def b1_settled():
 deadline=time.monotonic()+10
 while b1_inflight[0]:
  assert time.monotonic()<deadline,'G17: an in-flight B1 did not end'
  time.sleep(.005)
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
        'resolved_at':resolved_at,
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
# diagnostics come first, and both stay inside the per-test faulthandler timeout (1200 s, exit).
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
    _assert_crash_recovery(tmp_path, source, observed, tracks, stage, persistence)


def _assert_crash_recovery(tmp_path, source, observed, tracks, stage, persistence):
    """The C rows' recovery oracle on one checkpoint image (CI-TIMING-04b: DF rows too)."""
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
    "resolved_at",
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
# CI-TIMING-04b: the CHILD's deferral-path stage-13 trigger (removed in G17-NS-07).
DEFERRAL_TRIGGER = (
    " if armed and stage==13 and not marked and debt_seen[-1]:\n"
    "  with freeze:checkpoint('deferral')\n"
)
# A-2 G17-NS-06: a real write deferral that stop() itself closes. With the G-P08b product the
# stop path B3 (_resolve_closing) closes it (B1 is disabled first); without it, the U2 path
# sets the same direct flags as the CI path (_drain/worker) and stop() recovers it.
B3_PRODUCT = hasattr(RecordingService, "_resolve_closing")
WRITE_DEFERRAL = (
    "from recoryn.storage.library import _HealthDeferred\n"
    "while True:\n"
    " service._next_resolve_attempt=float('inf');b1_settled()\n"
    " if service._next_resolve_attempt==float('inf'):break\n"
    "service._defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))\n"
    if B3_PRODUCT
    else "service._health_deferred=service._defer_marker_pending=True\n"
)


def _child_with(anchor, before="", after=""):
    assert CHILD.count(anchor) == 1
    return CHILD.replace(anchor, before + anchor + after)


def _stage13(tmp_path, tracks, child):
    """CI-TIMING-04b A-5: one stage-13 attempt taken as HarnessNoSignal or as READY, each with
    its shared literal checks (the r2 _no_signal and _signal_via assertions, unchanged)."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    started = time.monotonic()
    try:
        source, value = _checkpoint_attempt(artifact, tracks, 13, child=child, work_guard=20.0)
    except HarnessNoSignal as caught:
        elapsed = time.monotonic() - started
        message = str(caught)
        assert message.startswith(
            "HARNESS_NO_SIGNAL: stage-13 stop() returned without the checkpoint"
        )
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
        return "no-signal", message, note
    assert time.monotonic() - started < 20.0
    assert (value["stage"], value["worker_alive"]) == (13, False)
    assert not (artifact / "no-checkpoint.json").exists()
    return "ready", source, value


def _no_signal(tmp_path, tracks, child):
    """One stage-13 attempt that must end as HarnessNoSignal; the shared literal checks."""
    kind, message, note = _stage13(tmp_path, tracks, child)
    assert kind == "no-signal", note  # READY: did not raise HarnessNoSignal
    return message, note


def _signal_via(tmp_path, tracks, child):
    """CI-TIMING-04b: one stage-13 attempt that must be READY; the shared literal checks."""
    kind, source, value = _stage13(tmp_path, tracks, child)
    assert kind == "ready", value
    return source, value


# CI-TIMING-04b A-5 (PB-CT04B-01): under load the recorder may defer by itself in any stage-13
# actor (46ce863 core3.11, G17-NS-03). The deferral path is accepted only with the debt seen.
VIA_DEBT = {("finish", False), ("deferral", True)}
# The reviewer's forced deferral (pB probe, the same bytes): every try-only health write fails.
FORCE_ANCHOR = (
    "service=RecordingService(library,{t:FORMAT for t in tracks},session_id='s',chunk_frames=4)\n"
)
FORCED_DEFERRAL = (
    "_forced_calls=[]\n"
    "def _always_deferred(*args,**kwargs):\n"
    " _forced_calls.append(1)\n"
    " raise OSError('probe: forced try-only health write deferral')\n"
    "service._write_health_checkpoint=_always_deferred\n"
)
# DEF-G15-R1: the health writes run on a health thread whose first attempt comes a period after
# start; the forced actor waits (bounded) for one refused attempt before its stage-13 stop.
# On BASE the consumer's first block has already made it, so nothing waits.
FORCED_WAIT = (
    "_forced_deadline=time.monotonic()+10\n"
    "while not _forced_calls and time.monotonic()<_forced_deadline:time.sleep(.01)\n"
)
SKIPPED_FINISH = "library.finish_capture_health=lambda *a,**k:k['expected_health_version']\n"


def _forced(child):
    assert child.count(FORCE_ANCHOR) == 1 and child.count(DEFER_ANCHOR) == 1
    child = child.replace(FORCE_ANCHOR, FORCE_ANCHOR + FORCED_DEFERRAL)
    return child.replace(DEFER_ANCHOR, FORCED_WAIT + DEFER_ANCHOR)


def _control_branch(value):
    """G17-NS-03's judgment (A-5): finish without a debt, or the deferral path with one."""
    pair = (value["via"], value["debt"])
    assert pair in VIA_DEBT, pair
    return pair[0]


def _skipped_finish_branch(outcome):
    """G17-NS-05's judgment (A-5): no signal and no debt, or the deferral path with a debt.
    A-6 (PB-CT04B-02): with no debt seen B3 has nothing to close, so every resolution was B1's
    before the join; the count is the one the join saw, and stop itself resolves nothing."""
    kind, first, second = outcome
    if kind == "ready":
        assert (second["via"], second["debt"]) == ("deferral", True), second
        return "deferral"
    message, note = first, second
    assert (note["health_deferred"], note["stop_recovered"]) == (False, 1)
    assert note["deferral_resolved"] == note["resolved_at"]["join"]
    assert NO_DEFERRAL in message
    assert DEFERRAL_OBSERVED not in message
    return "no-signal"


# CI-TIMING-04b A-6 (PB-CT04B-03): a row's own deferral stands alone. With no error it would join
# a pending resolvable (try-only write) deferral that B1 or B3 may then close, which changes the
# branch; an observation failure marks the run unknown, and neither closes that. The actor
# asserts the item right after the injection and, once no B1 is in flight (A-7: one that
# passed _resolvable_run before the mark still resolves), records the resolutions seen so far.
ROW_DEFERRAL = (
    "service._defer_health(OSError('G17 row deferral'))\n"
    "assert service._capture_run_id in service._observation_unknown_runs and debt()\n"
    "b1_settled()\n"
    "resolved_at['row']=len(resolved_calls)\n"
)


def _row_item_kept(resolved_at):
    """A-6: nothing was resolved after the row's own deferral, up to the join."""
    assert resolved_at["row"] == resolved_at["join"], resolved_at


def _row_deferral_diagnosed(message, note):
    """G17-NS-07/07c (A-6): the row's debt seen and recovered by stop, which resolved nothing (B3
    cannot close an unknown run); resolutions before the row's deferral are as observed."""
    assert (note["health_deferred"], note["stop_recovered"]) == (True, 1)
    _row_item_kept(note["resolved_at"])
    assert note["deferral_resolved"] == note["resolved_at"]["row"]
    assert DEFERRAL_OBSERVED in message
    assert NO_DEFERRAL not in message


@pytest.mark.parametrize("tracks", [2, 1], ids=["G17-NS-01", "G17-NS-02"])
def test_stage13_deferred_health_still_reaches_the_checkpoint(tmp_path, tracks):
    """G17-NS-01/02 (CI-TIMING-04b): the recorder's own deferral (probe B) before stop() now
    reaches the stage-13 checkpoint on the deferral path, at the worker join. A-6: that
    deferral is an unknown observation, so B1/B3 closing a spontaneous one cannot move it."""
    child = _child_with(DEFER_ANCHOR, before=ROW_DEFERRAL)
    _, value = _signal_via(tmp_path, tracks, child)
    assert value["via"] == "deferral"
    _row_item_kept(value["resolved_at"])


def test_g17_ns_07_without_the_deferral_trigger_is_still_diagnosed(tmp_path):
    """G17-NS-07 (CI-TIMING-04b): the CI-TIMING-04-FIX actor (no deferral trigger) with the
    same deferral still fails fast as HarnessNoSignal with the deferral observed."""
    assert CHILD.count(DEFERRAL_TRIGGER) == 1
    child = CHILD.replace(DEFERRAL_TRIGGER, "")
    child = child.replace(DEFER_ANCHOR, ROW_DEFERRAL + DEFER_ANCHOR, 1)
    _row_deferral_diagnosed(*_no_signal(tmp_path, 2, child))


def test_g17_ns_05_skipped_finish_without_deferral_is_not_a_deferral(tmp_path, request):
    """G17-NS-05 (A-2, reviewer mutant PB-P1 shape): finish never runs and nothing deferred.
    A-5: if the recorder defers by itself (CI load), the deferral path with the debt seen."""
    assert CHILD.count(FINISH_HOOK) == 1
    child = CHILD.replace(FINISH_HOOK, SKIPPED_FINISH)
    branch = _skipped_finish_branch(_stage13(tmp_path, 2, child))
    request.node.user_properties.append(("branch", branch))  # a record, not an oracle


def test_g17_ns_05b_a_forced_deferral_takes_the_deferral_branch(tmp_path):
    """G17-NS-05b (A-5): NS-05's actor with every try-only health write refused (the
    reviewer's probe shape); NS-05's own judgment takes the deferral branch."""
    child = _forced(CHILD.replace(FINISH_HOOK, SKIPPED_FINISH))
    assert _skipped_finish_branch(_stage13(tmp_path, 2, child)) == "deferral"


START_ANCHOR = "service.start()\n"


def _writer_exit(body):
    """A CHILD prefix: when armed, the writer thread runs ``body`` right before it exits, so
    the debt is born inside the stop's worker join (A-4, pA probe)."""
    lines = "".join("  " + line + "\n" for line in body.strip("\n").split("\n"))
    return (
        "_ns_consume=service._consume\n"
        "def _ns_consume_then_defer():\n"
        " _ns_consume()\n"
        " if armed:\n" + lines + "service._consume=_ns_consume_then_defer\n"
    )


@pytest.mark.parametrize(
    "tracks,body",
    [(2, "service._defer_health()"), (1, "service._defer_health()"), (2, WRITE_DEFERRAL)],
    ids=["G17-NS-08", "G17-NS-09", "G17-NS-10"],
)
def test_g17_ns_08_a_debt_born_inside_the_join_reaches_the_checkpoint(tmp_path, tracks, body):
    """G17-NS-08..10 (CI-TIMING-04b A-4, CT04B-PA-01): the writer itself defers while it
    drains (NS-10 is the CI shape, a refused try-only write); the debt is only visible after
    the join, so a trigger that looked before the join (MR-PRE) misses it."""
    child = _child_with(START_ANCHOR, before=_writer_exit(body))
    _, value = _signal_via(tmp_path, tracks, child)
    assert value["via"] == "deferral"


def test_g17_ns_06_write_deferral_reaches_the_checkpoint_before_stop_closes_it(tmp_path):
    """G17-NS-06 (CI-TIMING-04b): a real write deferral (G-P08b: before B3; U2: before the
    stop recover) reaches the stage-13 checkpoint on the deferral path."""
    child = _child_with(DEFER_ANCHOR, before=WRITE_DEFERRAL)
    _, value = _signal_via(tmp_path, 2, child)
    assert value["via"] == "deferral"


DF = list(product((1, 2), ("kill", "sync-prefix", "tear")))


@pytest.mark.parametrize("tracks,persistence", DF, ids=[f"G17-DF-{i:02}" for i in range(1, 7)])
def test_g17_df_the_deferral_image_recovers_like_stage_13(tmp_path, tracks, persistence):
    """G17-DF-01..06 (CI-TIMING-04b): the stage-13 image taken on the deferral path passes the
    same recovery oracle as the C rows (the shared _assert_crash_recovery). A-6: the row's
    deferral is an unknown observation (ROW_DEFERRAL)."""
    child = _child_with(DEFER_ANCHOR, before=ROW_DEFERRAL)
    source, value = _signal_via(tmp_path, tracks, child)
    assert value["via"] == "deferral"
    _row_item_kept(value["resolved_at"])
    _assert_crash_recovery(tmp_path, source, value, tracks, 13, persistence)


def test_g17_ns_03_control_still_reaches_the_checkpoint(tmp_path, request):
    """G17-NS-03: without an injected deferral the stage-13 checkpoint is ready as before.
    A-5: the recorder may still defer by itself under load (46ce863 core3.11); then only the
    deferral path with the debt seen is accepted."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    _, value = _checkpoint_attempt(artifact, 2, 13, work_guard=20.0)
    assert value["stage"] == 13 and value["worker_alive"] is False
    request.node.user_properties.append(("branch", _control_branch(value)))  # a record
    assert not (artifact / "no-checkpoint.json").exists()


def test_g17_ns_03b_a_forced_deferral_takes_the_deferral_branch(tmp_path):
    """G17-NS-03b (A-5): NS-03's actor with every try-only health write refused (the
    reviewer's probe shape, the CI 3.11 condition); NS-03's own judgment, deferral branch."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    _, value = _checkpoint_attempt(artifact, 2, 13, child=_forced(CHILD), work_guard=20.0)
    assert value["stage"] == 13 and value["worker_alive"] is False
    assert _control_branch(value) == "deferral"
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


# CI-TIMING-04b A-6 (PB-CT04B-03): a resolvable (try-only write) deferral already pending when
# the row injects its own, then the next B1 opportunity. Before arming: block 0 is registered and
# the lane is quiet, and B1 is held until the row's deferral is in, so the order is fixed.
ARM_ANCHOR = "armed=True\n"
MERGE = (
    "from recoryn.storage.library import _HealthDeferred\n"
    "service._next_resolve_attempt=float('inf')\n"
    "service._defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))\n"
    + ROW_DEFERRAL
    + "service._next_resolve_attempt=0.0\n"
    "service._try_resolve_open()\n"
)


@pytest.mark.parametrize("tracks", [2, 1], ids=["G17-NS-01c", "G17-NS-02c"])
def test_g17_ns_01c_a_pending_resolvable_deferral_does_not_absorb_the_row_debt(tmp_path, tracks):
    """G17-NS-01c/02c (A-6): NS-01/02 with a resolvable deferral pending before the row's own and
    a B1 opportunity after it; the row's debt stays, so the deferral path holds."""
    child = _child_with(ARM_ANCHOR, before=MERGE)
    _, value = _signal_via(tmp_path, tracks, child)
    assert value["via"] == "deferral"
    _row_item_kept(value["resolved_at"])


def test_g17_ns_07c_a_pending_resolvable_deferral_keeps_the_diagnosis(tmp_path):
    """G17-NS-07c (A-6): NS-07's actor (no deferral trigger) with the same pending deferral and
    B1 opportunity; stop still recovers the row's debt and resolves nothing."""
    assert CHILD.count(DEFERRAL_TRIGGER) == 1
    child = CHILD.replace(DEFERRAL_TRIGGER, "")
    assert child.count(ARM_ANCHOR) == 1
    child = child.replace(ARM_ANCHOR, MERGE + ARM_ANCHOR)
    _row_deferral_diagnosed(*_no_signal(tmp_path, 2, child))


def test_g17_df_01c_the_image_with_a_pending_resolvable_deferral_recovers(tmp_path):
    """G17-DF-01c (A-6): DF-01 (tracks 1, kill) with the same pending deferral and B1
    opportunity; the deferral image passes the shared recovery oracle."""
    child = _child_with(ARM_ANCHOR, before=MERGE)
    source, value = _signal_via(tmp_path, 1, child)
    assert value["via"] == "deferral"
    _row_item_kept(value["resolved_at"])
    _assert_crash_recovery(tmp_path, source, value, 1, 13, "kill")


# CI-TIMING-04b A-6 (PB-CT04B-02): right after start(), a resolvable deferral that the product's
# own B1 (the consumer's idle checkpoint) closes before block 0; the actor waits up to 3 s. Under
# load B1 may keep refusing and the debt then reaches the join, so the rows' judgments take
# either branch; a debt-free branch must show the resolution.
EARLY_RESOLUTION = (
    "from recoryn.storage.library import _HealthDeferred\n"
    "service._defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))\n"
    "_g17_wait=time.monotonic()+3\n"
    "while debt() and time.monotonic()<_g17_wait:time.sleep(.01)\n"
)


def _early(child):
    assert child.count(START_ANCHOR) == 1
    return child.replace(START_ANCHOR, START_ANCHOR + EARLY_RESOLUTION)


def test_g17_ns_03c_a_deferral_closed_before_the_join_takes_the_finish_branch(tmp_path, request):
    """G17-NS-03c (A-6): NS-03's actor whose own resolvable deferral B1 closes before block 0;
    NS-03's judgment, and on the finish branch the resolution the join saw."""
    artifact = tmp_path / "attempt"
    artifact.mkdir()
    _, value = _checkpoint_attempt(artifact, 2, 13, child=_early(CHILD), work_guard=20.0)
    assert value["stage"] == 13 and value["worker_alive"] is False
    branch = _control_branch(value)
    if branch == "finish":
        assert value["resolved_at"]["join"] >= 1, value["resolved_at"]
    request.node.user_properties.append(("branch", branch))  # a record, not an oracle
    assert not (artifact / "no-checkpoint.json").exists()


def test_g17_ns_05c_a_deferral_closed_before_the_join_keeps_the_count(tmp_path, request):
    """G17-NS-05c (A-6): NS-05's actor (finish skipped) whose own resolvable deferral B1 closes
    before block 0; NS-05's judgment, and on the no-signal branch the resolution the join saw."""
    child = _early(CHILD.replace(FINISH_HOOK, SKIPPED_FINISH))
    outcome = _stage13(tmp_path, 2, child)
    branch = _skipped_finish_branch(outcome)
    if branch == "no-signal":
        assert outcome[2]["resolved_at"]["join"] >= 1, outcome[2]["resolved_at"]
    request.node.user_properties.append(("branch", branch))  # a record, not an oracle
