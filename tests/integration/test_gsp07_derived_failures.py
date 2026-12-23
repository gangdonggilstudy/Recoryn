"""GS-P07 derived Artifacts with a real Library: P, K, D, C, SP and FP rows.

Sealed case space: build/gs-p07/case-space.md (b202810a), section 3. Real Library, real Job
binding (bind_session + claim) for the leased rows, a real child process for the crash rows,
synthetic PCM only. Expectations are hand literals; file-system facts are measured here.
C rows use only APIs that exist before GS-P07 (their BASE expectation is PASS).
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import re
import subprocess
import sys
import threading
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from types import ModuleType, SimpleNamespace
from typing import Any

import pytest

from recoryn.domain import StateConflict
from recoryn.jobs import AttemptRecord, JobStore
from recoryn.storage import Library
from tests.unit.test_media import record

WAIT = 10  # barrier bound, seconds (case space section 7)
PRODUCER = {"max_seconds": 30, "speech_only": False, "snapshot_sha256": "a" * 64}
FINAL_AUDIO = re.compile(r"audio-[0-9a-f]{32}")
FINAL_SPEAKER = re.compile(r"speaker-[0-9a-f]{32}")


def _derived() -> ModuleType:
    return importlib.import_module("recoryn.storage.derived")


def _media(library: Library, session: str) -> tuple[dict[str, str], list[Any]]:
    chunks = library.chunks(session)
    digests = {
        chunk.relative_path: hashlib.sha256(
            (library.root / chunk.relative_path / "audio.pcm").read_bytes()
        ).hexdigest()
        for chunk in chunks
    }
    return digests, [chunk.to_dict() for chunk in chunks]


def _source_bytes(library: Library, before: Any) -> dict[str, str]:
    """Chunk bytes by the paths captured before (usable after a deletion intent)."""
    return {
        rel: hashlib.sha256((library.root / rel / "audio.pcm").read_bytes()).hexdigest()
        for rel in before[0]
    }


def _entries(library: Library, session: str) -> set[str]:
    derived = library.root / "sessions" / session / "derived"
    return {item.name for item in derived.iterdir()} if derived.is_dir() else set()


def _clean_failure(library: Library, session: str, before: Any, kept: set[str]) -> None:
    """P common: no temp, no new final name, active set released, source bytes unchanged."""
    assert _entries(library, session) == kept
    assert _derived().active_ids(library.root) == frozenset()
    assert _media(library, session) == before


@contextmanager
def _lease(library: Library, session: str) -> Iterator[tuple[JobStore, AttemptRecord]]:
    """A real session Job lease: created, bound to the session and claimed (RUNNING)."""
    with JobStore(library.db_path) as jobs:
        job = jobs.create("gs07-derived", uuid.uuid4().hex)
        jobs.bind_session(job.job_id, session)
        yield jobs, jobs.claim(job.job_id, "gs07-owner")


def _end(jobs: JobStore, attempt: AttemptRecord) -> None:
    jobs.fail(attempt.job_id, attempt.attempt_id, attempt.fence, "GS07_FIXTURE_DONE")


def _bridge(library: Library) -> Any:
    return SimpleNamespace(window=SimpleNamespace(library=library))


def _desktop_ai() -> Any:
    from recoryn.ui.ai_bridge import DesktopAI

    return DesktopAI


# ------------------------------------------------------------------------------ P (6) ----
def test_GS07_P_01_after_temp_mkdir_before_marker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from recoryn.app.media import prepare_clips

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        real = d._write_new

        def refuse(path: Path, data: bytes) -> None:
            if path.name == "artifact.json":
                assert path.parent.is_dir() and list(path.parent.iterdir()) == []
                raise OSError("marker write refused (fixture)")
            real(path, data)

        monkeypatch.setattr(d, "_write_new", refuse)
        with pytest.raises(OSError, match="marker write refused"):
            prepare_clips(library, session)
        _clean_failure(library, session, before, set())


def test_GS07_P_02_after_one_clip(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import recoryn.app.media as media

    with Library(tmp_path / "library") as library:
        session = record(library, gaps=True)  # gaps split it into 3 clips
        before = _media(library, session)
        real = media.open_file
        writes: list[Path] = []

        def second_write_fails(path: Path, mode: str) -> Any:
            if mode == "xb" and path.name.startswith("clip-"):
                writes.append(path)
                if len(writes) == 2:
                    raise OSError("disk full (fixture)")
            return real(path, mode)

        monkeypatch.setattr(media, "open_file", second_write_fails)
        with pytest.raises(OSError, match="disk full"):
            media.prepare_clips(library, session)
        assert writes[0].name == "clip-000000.wav"
        _clean_failure(library, session, before, set())


def test_GS07_P_03_during_verification(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from recoryn.app.media import prepare_clips
    from recoryn.domain import ValidationError

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        real = d._verify_files

        def changed_after_write(folder: Path, names: Any, expected: Any) -> Any:
            clip = folder / "clip-000000.wav"
            clip.write_bytes(clip.read_bytes()[:-2] + b"\x00\x01")  # changed after its digest
            return real(folder, names, expected)

        monkeypatch.setattr(d, "_verify_files", changed_after_write)
        with pytest.raises(ValidationError) as caught:
            prepare_clips(library, session)
        assert str(caught.value) == "DERIVED_VERIFY_MISMATCH"
        _clean_failure(library, session, before, set())


def test_GS07_P_04_after_clips_json_before_rename(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from recoryn.app.media import prepare_clips

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        seen: list[bool] = []

        def refuse(path: Path, data: bytes) -> None:
            seen.append((path.parent / "clips.json").is_file())
            raise OSError("marker replace refused (fixture)")

        monkeypatch.setattr(d, "_replace", refuse)
        with pytest.raises(OSError, match="marker replace refused"):
            prepare_clips(library, session)
        assert seen == [True]
        _clean_failure(library, session, before, set())

        # Cleanup failure injected: the original error still wins (MG-8), the set is released,
        # and the left temp folder is the next leased production's sweep work.
        def locked(path: Path) -> None:
            raise PermissionError("cleanup locked (fixture)")

        monkeypatch.setattr(d, "_remove_tree", locked)
        with pytest.raises(OSError, match="marker replace refused"):
            prepare_clips(library, session)
        left = _entries(library, session)
        assert len(left) == 1 and next(iter(left)).startswith(".staging-audio-")
        assert d.active_ids(library.root) == frozenset()
        monkeypatch.undo()
        with _lease(library, session) as (jobs, attempt):
            _, clips = prepare_clips(library, session, lease=attempt)
            _end(jobs, attempt)
        assert _entries(library, session) == {clips[0].path.parent.name}
        assert _media(library, session) == before


def test_GS07_P_05_rename_target_exists(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from recoryn.app.media import prepare_clips

    d = _derived()
    fixed = "f" * 32
    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        derived.mkdir()
        taken = derived / f"audio-{fixed}"
        taken.mkdir()
        (taken / "clip-000000.wav").write_bytes(b"older Artifact")
        monkeypatch.setattr(d, "_new_hex", lambda: fixed)
        with pytest.raises(StateConflict) as caught:
            prepare_clips(library, session)
        assert str(caught.value) == "ARTIFACT_EXISTS"
        _clean_failure(library, session, before, {f"audio-{fixed}"})
        assert [item.name for item in taken.iterdir()] == ["clip-000000.wav"]
        assert (taken / "clip-000000.wav").read_bytes() == b"older Artifact"


def test_GS07_P_06_speaker_audio_write_fails(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import recoryn.audio
    from recoryn.app.media import prepare_clips

    desktop = _desktop_ai()
    with Library(tmp_path / "library") as library:
        session = record(library)
        _, clips = prepare_clips(library, session)
        kept = _entries(library, session)
        before = _media(library, session)

        def refuse(*args: Any, **kwargs: Any) -> bytes:
            raise OSError("speaker write failed (fixture)")

        monkeypatch.setattr(recoryn.audio, "encode_pcm", refuse)
        with pytest.raises(OSError, match="speaker write failed"):
            desktop._diarization_audio(_bridge(library), session, clips[0].path, threading.Event())
        _clean_failure(library, session, before, kept)


# ------------------------------------------------------------------------------ K (2) ----
SRC = Path(__file__).resolve().parents[2] / "src"  # the tree under test
CHILD = r"""
import json, sys, threading
from pathlib import Path
import recoryn
from recoryn.app.media import prepare_clips
from recoryn.storage import Library, derived

root, session, point = Path(sys.argv[1]), sys.argv[2], sys.argv[3]

def stop():
    print("READY " + json.dumps([recoryn.__file__, derived.__file__]), flush=True)
    threading.Event().wait()

if point == "mkdir":
    real = derived._mkdir_temp
    def hook(path):
        real(path)
        stop()
    derived._mkdir_temp = hook
else:
    def hook(source, target):
        stop()
    derived._rename_dir = hook
with Library(root) as library:
    prepare_clips(library, session)
"""


def _crash(root: Path, session: str, point: str) -> None:
    """Kill a real child after it reached the point (bounded wait on its READY line)."""
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", CHILD, str(root), session, point],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env={**os.environ, "PYTHONPATH": str(SRC), "PYTHONNOUSERSITE": "1"},
    )
    line: list[bytes] = []
    reader = threading.Thread(target=lambda: line.append(child.stdout.readline()))
    reader.start()
    reader.join(60)
    child.kill()  # only the child this fixture started
    child.wait(WAIT)
    reader.join(WAIT)
    errors = child.stderr.read()
    child.stdout.close()
    child.stderr.close()
    assert len(line) == 1 and line[0].startswith(b"READY "), errors[-2000:]
    imported = json.loads(line[0][len(b"READY ") :])
    assert [Path(item).resolve().is_relative_to(SRC) for item in imported] == [True, True]


@pytest.mark.parametrize(
    "row,point,marker",
    [("K-01", "mkdir", "none"), ("K-02", "rename", "PUBLISHED")],
    ids=["GS07-K-01", "GS07-K-02"],
)
def test_GS07_K_crash_then_leased_production(
    tmp_path: Path, row: str, point: str, marker: str
) -> None:
    from recoryn.app.media import prepare_clips

    root = tmp_path / "library"
    with Library(root) as library:
        session = record(library)
        before = _media(library, session)
    _crash(root, session, point)
    with Library(root) as library:
        listing = _derived().list_artifacts(library.root, session)
        assert [(item["state"], item["marker"], item["active"]) for item in listing] == [
            ("STAGING", marker, False)
        ]
        assert listing[0]["name"].startswith(".staging-audio-")
        assert _media(library, session) == before
        with _lease(library, session) as (jobs, attempt):
            _, clips = prepare_clips(library, session, lease=attempt)
            _end(jobs, attempt)
        assert _entries(library, session) == {clips[0].path.parent.name}
        assert FINAL_AUDIO.fullmatch(clips[0].path.parent.name)
        assert _media(library, session) == before


# ------------------------------------------------------------------------------ D (6) ----
def test_GS07_D_01_intent_before_production(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        with _lease(library, session) as (jobs, attempt):
            pending = library.delete_session(session)
            assert (pending["state"], pending["reason"]) == (
                "DELETE_PENDING",
                "ACTIVE_READER_OR_WRITER",
            )
            with pytest.raises(StateConflict) as caught:
                prepare_clips(library, session, lease=attempt)
            assert str(caught.value) == "Session has a deletion intent"
            assert _entries(library, session) == set()
            assert _derived().active_ids(library.root) == frozenset()
            _end(jobs, attempt)
        assert (library.root / "sessions" / session).is_dir()
        digests = {
            rel: hashlib.sha256((library.root / rel / "audio.pcm").read_bytes()).hexdigest()
            for rel in before[0]
        }
        assert digests == before[0]


def test_GS07_D_02_intent_during_leased_production(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from recoryn.app.media import prepare_clips

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        before = _media(library, session)
        results: list[dict[str, Any]] = []
        real = d._replace

        def delete_first(path: Path, data: bytes) -> None:
            results.append(library.delete_session(session))  # step 5, outside root_mutex
            real(path, data)

        monkeypatch.setattr(d, "_replace", delete_first)
        with _lease(library, session) as (jobs, attempt):
            with pytest.raises(StateConflict) as caught:
                prepare_clips(library, session, lease=attempt)
            assert str(caught.value) == "Session has a deletion intent"
            assert [(r["state"], r["reason"]) for r in results] == [
                ("DELETE_PENDING", "ACTIVE_READER_OR_WRITER")
            ]
            assert _entries(library, session) == set()  # temp removed, no final name
            assert d.active_ids(library.root) == frozenset()
            assert _source_bytes(library, before) == before[0]
            _end(jobs, attempt)
        monkeypatch.undo()
        assert library.delete_session(session)["state"] == "DELETED_LOCAL"
        assert not (library.root / "sessions" / session).exists()


def test_GS07_D_03_lease_defers_tree_removal(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    with Library(tmp_path / "library") as library:
        session = record(library)
        _, clips = prepare_clips(library, session)
        before = _media(library, session)
        clip = clips[0].path.read_bytes()
        with _lease(library, session) as (jobs, attempt):
            pending = library.delete_session(session)
            assert (pending["state"], pending["reason"]) == (
                "DELETE_PENDING",
                "ACTIVE_READER_OR_WRITER",
            )
            assert clips[0].path.read_bytes() == clip
            digests = {
                rel: hashlib.sha256((library.root / rel / "audio.pcm").read_bytes()).hexdigest()
                for rel in before[0]
            }
            assert digests == before[0]
            _end(jobs, attempt)
        assert library.delete_session(session)["state"] == "DELETED_LOCAL"
        assert not (library.root / "sessions" / session).exists()


def test_GS07_D_04a_tree_removed_mid_production_is_not_resurrected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from recoryn.app.media import prepare_clips

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        deleted: list[dict[str, Any]] = []
        real = d._verify_files

        def delete_after_step_4(*args: Any) -> Any:
            files = real(*args)
            deleted.append(library.delete_session(session))  # intent, tree removal, seal
            return files

        monkeypatch.setattr(d, "_verify_files", delete_after_step_4)
        with pytest.raises(OSError):
            prepare_clips(library, session)  # no lease: a direct call
        assert [item["state"] for item in deleted] == ["DELETED_LOCAL"]
        assert not (library.root / "sessions" / session).exists()
        assert d.active_ids(library.root) == frozenset()


def test_GS07_D_04b_live_session_without_tree(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    with Library(tmp_path / "library") as library:
        session = "gs07-empty"
        library.create_session(session)
        tree = library.root / "sessions" / session
        assert not tree.exists()
        with pytest.raises(StateConflict) as caught:
            prepare_clips(library, session)
        assert str(caught.value) == "SESSION_TREE_MISSING"
        assert not tree.exists()
        assert _derived().active_ids(library.root) == frozenset()


def test_GS07_D_05_deletion_is_not_failed_by_a_sweep(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A: a leased sweep races delete_session. B: an unleased call never sweeps a tree whose
    removal the deletion owns (no lease blocks that removal)."""
    import recoryn.storage.library as library_module
    from recoryn.app.media import prepare_clips

    d = _derived()
    with Library(tmp_path / "library") as library:
        first, second = record(library), record(library)
        orphan_a = library.root / "sessions" / first / "derived" / f".staging-audio-{'a' * 32}"
        orphan_b = library.root / "sessions" / second / "derived" / f".staging-audio-{'b' * 32}"
        orphan_a.mkdir(parents=True)
        orphan_b.mkdir(parents=True)
        media_a, media_b = _media(library, first), _media(library, second)

        # A: leased production paused inside its sweep, right before the first removal.
        sweeping, go = threading.Event(), threading.Event()
        real_remove = d._remove_tree

        def paused(path: Path) -> None:
            sweeping.set()
            assert go.wait(WAIT)
            real_remove(path)

        monkeypatch.setattr(d, "_remove_tree", paused)
        outcome: list[BaseException | None] = []
        with _lease(library, first) as (jobs, attempt):

            def leased() -> None:
                try:
                    prepare_clips(library, first, lease=attempt)
                    outcome.append(None)
                except BaseException as exc:  # recorded for the assertion below
                    outcome.append(exc)

            worker = threading.Thread(target=leased)
            worker.start()
            try:
                assert sweeping.wait(WAIT)
                pending = library.delete_session(first)  # must not raise
            finally:
                go.set()
                worker.join(WAIT)
            assert (pending["state"], pending["reason"]) == (
                "DELETE_PENDING",
                "ACTIVE_READER_OR_WRITER",
            )
            assert isinstance(outcome[0], StateConflict)
            assert str(outcome[0]) == "Session has a deletion intent"
            assert _entries(library, first) == set()
            assert _source_bytes(library, media_a) == media_a[0]
            _end(jobs, attempt)
        monkeypatch.setattr(d, "_remove_tree", real_remove)
        assert library.delete_session(first)["state"] == "DELETED_LOCAL"
        assert not (library.root / "sessions" / first).exists()

        # B: the deletion's own tree removal; an unleased call arrives at that moment.
        real_tree = library_module.remove_tree
        observed: list[tuple[str, bool]] = []

        def removal(path: Path) -> None:
            if path.name == second:
                try:  # the module entry an unleased producer reaches (no lease)
                    d.begin(library, second, "audio", producer=PRODUCER).abort()
                    observed.append(("produced", orphan_b.exists()))
                except StateConflict as exc:
                    observed.append((str(exc), orphan_b.exists()))
                observed.append(("bytes", _source_bytes(library, media_b) == media_b[0]))
            real_tree(path)

        monkeypatch.setattr(library_module, "remove_tree", removal)
        result = library.delete_session(second)
        assert observed == [("Session has a deletion intent", True), ("bytes", True)]
        assert result["state"] == "DELETED_LOCAL"
        assert not (library.root / "sessions" / second).exists()


# --------------------------------------------- LP (r2, P07-R1-01: the product passes the lease) ----
def test_GS07_LP_01_transcription_sweeps_under_its_job_lease(tmp_path: Path) -> None:
    """A real AIService.transcribe job removes an abandoned temp folder of its session."""
    from tests.integration.test_ai_independent import _finished, _Provider, _service
    from tests.resource_fakes import STT

    with _service(tmp_path) as (library, content, service, session):
        before = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        derived.mkdir()
        orphan = derived / f".staging-audio-{'c' * 32}"
        orphan.mkdir()
        (orphan / "clip-000000.wav").write_bytes(b"left by a crash")
        job = service.transcribe(session, _Provider(), config_key="gs07-lp", resource_request=STT)
        assert _finished(service, job).state.value == "SUCCEEDED"
        assert not orphan.exists()
        names = _entries(library, session)
        assert len(names) == 1 and FINAL_AUDIO.fullmatch(next(iter(names)))
        assert _media(library, session) == before


def _lease_calls(module: Any, cls: str, method: str, inner: str, callee: str) -> list[Any]:
    """Each call of callee inside the nested function inner of cls.method, as
    (name passed as lease=, inner's first parameter, call sits under `with ...owned_worker(...)`)."""
    import ast
    import inspect

    tree = ast.parse(Path(inspect.getfile(module)).read_text(encoding="utf-8"))
    klass = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls)
    outer = next(n for n in klass.body if isinstance(n, ast.FunctionDef) and n.name == method)
    found: list[Any] = []

    def visit(node: Any, first: str | None, owned: bool) -> None:
        if isinstance(node, ast.FunctionDef) and node is not outer:
            first = node.args.args[0].arg if node.name == inner and node.args.args else None
        if isinstance(node, ast.With) and any(
            isinstance(item.context_expr, ast.Call)
            and isinstance(item.context_expr.func, ast.Attribute)
            and item.context_expr.func.attr == "owned_worker"
            for item in node.items
        ):
            owned = True
        if isinstance(node, ast.Call) and first is not None:
            name = getattr(node.func, "attr", getattr(node.func, "id", None))
            if name == callee:
                lease = next((k.value for k in node.keywords if k.arg == "lease"), None)
                found.append((getattr(lease, "id", None), first, owned))
        for child in ast.iter_child_nodes(node):
            visit(child, first, owned)

    visit(outer, None, False)
    return found


def test_GS07_LP_02_both_call_sites_pass_the_job_lease() -> None:
    """Structural pin: each product call site passes its Job attempt as lease=. The diarization
    task is driven end to end only by the UI suite (Qt window, confirmed model); see addendum."""
    import recoryn.app.ai as ai
    import recoryn.ui.ai_bridge as bridge

    # Transcription: run(attempt, ...) passes lease=attempt; task calls run under owned_worker.
    assert _lease_calls(ai, "AIService", "transcribe", "run", "prepare_clips") == [
        ("attempt", "attempt", False)
    ]
    assert _lease_calls(ai, "AIService", "transcribe", "task", "run") == [(None, "attempt", True)]
    # Diarization: task(attempt, cancel) passes lease=attempt inside owned_worker.
    assert _lease_calls(bridge, "DesktopAI", "diarize", "task", "_diarization_audio") == [
        ("attempt", "attempt", True)
    ]


# ------------------------------------------------------------------------------ C (4) ----
def test_GS07_C_01_checkpoint_sources_path_and_sha256(tmp_path: Path) -> None:
    from tests.integration.test_ai_independent import _finished, _Provider, _service
    from tests.resource_fakes import STT

    with _service(tmp_path) as (library, content, service, session):
        job = service.transcribe(session, _Provider(), config_key="gs07", resource_request=STT)
        assert _finished(service, job).state.value == "SUCCEEDED"
        source = content.active_transcript(session)["coverage"]["source_ranges"][0]
        assert re.fullmatch(
            rf"sessions/{session}/derived/audio-[0-9a-f]{{32}}/clip-000000\.wav", source["path"]
        )
        data = (library.root / source["path"]).read_bytes()
        assert source["sha256"] == hashlib.sha256(data).hexdigest()


def _playback_target(library: Library, session: str) -> dict[str, Any]:
    from recoryn.app.media import prepare_clips

    _, clips = prepare_clips(library, session)
    clip = clips[0]
    return {
        "path": clip.path.relative_to(library.root).as_posix(),
        "sha256": clip.sha256,
        "ranges": list(clip.source_ranges),
        "track_id": clip.track_id,
    }


def test_GS07_C_02_playback_verification(tmp_path: Path) -> None:
    desktop = _desktop_ai()
    with Library(tmp_path / "library") as library:
        session = record(library)
        target = _playback_target(library, session)
        path = desktop._checked_playback_path(_bridge(library), session, target)
        assert path == library.root / target["path"]
        with pytest.raises(StateConflict):
            desktop._checked_playback_path(
                _bridge(library), session, {**target, "sha256": "0" * 64}
            )


def test_GS07_C_03_clips_json_format(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    with Library(tmp_path / "library") as library:
        session = record(library)
        snapshot, clips = prepare_clips(library, session)
        data = (clips[0].path.parent / "clips.json").read_bytes()
    value = json.loads(data)
    expected = (
        json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()
        + b"\n"
    )
    assert data == expected
    assert set(value) == {"schema_version", "snapshot_sha256", "clock_origin_ns", "clips"}
    assert (value["schema_version"], value["snapshot_sha256"]) == (1, snapshot)
    assert value["clock_origin_ns"] == 1_000_000_000
    assert [clip["path"] for clip in value["clips"]] == ["clip-000000.wav"]
    assert set(value["clips"][0]) == {
        "path",
        "track_id",
        "epoch_id",
        "offset_ms",
        "duration_ms",
        "timing_quality",
        "source_ranges",
        "sha256",
    }
    assert value["clips"][0]["sha256"] == clips[0].sha256


def test_GS07_C_04_legacy_folder_playback(tmp_path: Path) -> None:
    desktop = _desktop_ai()
    with Library(tmp_path / "library") as library:
        session = record(library)
        target = _playback_target(library, session)
        legacy = library.root / "sessions" / session / "derived" / f"audio-{'0' * 32}"
        legacy.mkdir()
        wav = (library.root / target["path"]).read_bytes()
        (legacy / "clip-000000.wav").write_bytes(wav)
        (legacy / "clips.json").write_bytes(b'{"schema_version":1}\n')  # no artifact.json
        old = {**target, "path": f"sessions/{session}/derived/audio-{'0' * 32}/clip-000000.wav"}
        path = desktop._checked_playback_path(_bridge(library), session, old)
        assert path == legacy / "clip-000000.wav"


# ----------------------------------------------------------------------------- SP (2) ----
def test_GS07_SP_01_marker_lists_audio_wav(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    desktop = _desktop_ai()
    with Library(tmp_path / "library") as library:
        session = record(library)
        _, clips = prepare_clips(library, session)
        path = desktop._diarization_audio(
            _bridge(library), session, clips[0].path, threading.Event()
        )
        data = path.read_bytes()
        marker = json.loads((path.parent / "artifact.json").read_bytes())
    assert marker["files"] == [
        {"name": "audio.wav", "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
    ]
    assert (marker["kind"], marker["state"], marker["artifact_id"]) == (
        "speaker",
        "PUBLISHED",
        path.parent.name,
    )
    assert len(data) == 44 + 1440 // 3 * 2  # 48 kHz -> 16 kHz mono s16 WAV, hand count


def test_GS07_SP_02_audio_path_is_the_published_final_path(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    desktop = _desktop_ai()
    with Library(tmp_path / "library") as library:
        session = record(library)
        _, clips = prepare_clips(library, session)
        with _lease(library, session) as (jobs, attempt):
            path = desktop._diarization_audio(
                _bridge(library), session, clips[0].path, threading.Event(), lease=attempt
            )
            _end(jobs, attempt)
        relative = path.relative_to(library.root).as_posix()
        assert re.fullmatch(
            rf"sessions/{session}/derived/speaker-[0-9a-f]{{32}}/audio\.wav", relative
        )
        states = {
            item["name"]: item["state"] for item in _derived().list_artifacts(library.root, session)
        }
        assert states[path.parent.name] == "PUBLISHED"
        assert not any(name.startswith(".staging-") for name in states)


# ----------------------------------------------------------------------------- FP (1) ----
def _outside(root: Path, session: str) -> dict[str, tuple[int, int]]:
    skip = root / "sessions" / session
    result = {}
    for folder, dirs, files in os.walk(root):
        if Path(folder) == skip.parent:
            dirs[:] = [name for name in dirs if name != session]
        for name in files:
            path = Path(folder) / name
            if name.endswith(("-wal", "-shm")):
                continue  # SQLite side files of reads
            info = path.stat()
            result[path.relative_to(root).as_posix()] = (info.st_size, info.st_mtime_ns)
    return result


def test_GS07_FP_01_first_production_creates_derived(tmp_path: Path) -> None:
    from recoryn.app.media import prepare_clips

    with Library(tmp_path / "library") as library:
        session = record(library)
        tree = library.root / "sessions" / session
        assert tree.is_dir() and not (tree / "derived").exists()
        outside = _outside(library.root, session)
        _, clips = prepare_clips(library, session)
        assert _outside(library.root, session) == outside
        listing = _derived().list_artifacts(library.root, session)
        assert [(item["state"], item["kind"]) for item in listing] == [("PUBLISHED", "audio")]
        assert listing[0]["name"] == clips[0].path.parent.name
        assert FINAL_AUDIO.fullmatch(clips[0].path.parent.name)
