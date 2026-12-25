"""GS-P09b inheritance rows H-01..H-10, R-06 and C-03 (build/gs-p09b/case-space.md).

Expected values are hand literals and hand dicts (seal section 6). Stored body keys and
values come from ``content_revisions.body`` through a read-only sqlite3 connection, never
from ``transcript()``. Only two values are not hand literals: a clip key is compared with
the same body's ``coverage.source_ranges[].clip``, and the diarization label with the
approved snapshot object's ``artifact_digest`` (with a 12 lowercase hex format check).
No product serialiser builds an expectation.

Job paths run through ``AIService`` with hand provider doubles. The diarization path is
the one of ``test_selection_version_cas.py`` D1: a synthetic manifest approved in the run
registry, a ``LocalDiarizationProcess`` double and the real ``MainWindow`` offscreen.
Ordering uses barriers (each Job task's own outcome), never sleeps; the only bounded
event pumping is the Qt teardown D1 also uses. No device, model or network.
"""

from __future__ import annotations

import hashlib
import json
import os
import queue
import re
import sqlite3
import threading
import time
from collections.abc import Callable, Iterator, Sequence
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

from recoryn.app.ai import AIService
from recoryn.app.media import prepare_clips
from recoryn.app.recording import RecordingService
from recoryn.content import ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.jobs import JobState, JobStore
from recoryn.providers import ProviderCapabilities, STTResult, TranscriptSegment
from recoryn.storage import Library
from tests.resource_fakes import stt_request

pytestmark = pytest.mark.integration

IDENTITY = "0123456789abcdef" * 4  # hand 64 lowercase hex model_identity
LOCAL = stt_request(model_identity=IDENTITY)
LIVE = {
    "config_key": "live",
    "resource_request": LOCAL,
    "provisional": True,
    "origin_ns": 1_000_000_000,
}
LANGUAGE_FACTS = ("language", "confidence_availability", "language_detected")
# Hand key list of an edited body made from the auto/local STT original (seal 2.4).
EDITED_KEYS = {
    "schema_version",
    "revision_id",
    "session_id",
    "kind",
    "segments",
    "parent_revision_id",
    "complete",
    "coverage",
    "audio_revision_id",
    "language",
    "language_detected",
    "confidence_availability",
    "segment_sources",
    "edited_segment_id",
}


# --- stored bodies --------------------------------------------------------------------


def stored(library: Library, revision_id: str) -> dict[str, Any]:
    """The stored body column itself, read through a read-only connection."""
    uri = library.db_path.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as raw:
        row = raw.execute(
            "SELECT body FROM content_revisions WHERE revision_id=?", (revision_id,)
        ).fetchone()
    assert row is not None, revision_id
    value = json.loads(row[0])
    assert isinstance(value, dict)
    return value


def clips(body: dict[str, Any]) -> list[str]:
    return [item["clip"] for item in body["coverage"]["source_ranges"]]


def present(body: dict[str, Any], keys: Sequence[str]) -> dict[str, Any]:
    """Only the keys the body really has (an absent key never reads as None)."""
    return {key: body[key] for key in keys if key in body}


# --- recordings -----------------------------------------------------------------------


def record(library: Library) -> str:
    """One finalized 1 s mic chunk: one clip (the D1 recording)."""
    fmt = AudioFormat(48000, 1)
    service = RecordingService(library, {"mic": fmt})
    service.start()
    assert service.submit(
        PCMBlock(
            service.session_id,
            "mic",
            service.epochs["mic"],
            0,
            fmt,
            48000,
            b"\x00\x40" * 48000,
            1_000_000_000,
            1_000_000_000,
            device_frame_position=0,
        )
    )
    service.stop(timeout=60)
    return service.session_id


def record_two(library: Library) -> tuple[str, frozenset[str], frozenset[str]]:
    """Two mic epochs (a pause between them), then finalized.

    Returns the session, the first epoch's chunk IDs (the streaming base) and all IDs.
    """
    fmt = AudioFormat(8000, 1)
    recorder = RecordingService(library, {"mic": fmt})
    recorder.start()
    first: frozenset[str] = frozenset()
    for index, stamp in enumerate((1_000_000_000, 3_000_000_000)):
        if index:
            recorder.resume()
        assert recorder.submit(
            PCMBlock(
                recorder.session_id,
                "mic",
                recorder.epochs["mic"],
                0,
                fmt,
                8000,
                b"\0\x40" * 8000,
                stamp,
                stamp,
                device_frame_position=0,
            )
        )
        recorder.pause(timeout=60)
        if not index:
            first = frozenset(item.chunk_id for item in library.chunks(recorder.session_id))
    recorder.stop(timeout=60)
    every = frozenset(item.chunk_id for item in library.chunks(recorder.session_id))
    assert len(first) == 1 and len(every) == 2 and first < every
    return recorder.session_id, first, every


# --- Job path doubles and barriers ----------------------------------------------------


class LocalSTT:
    """A faster_whisper-shaped double: hand DTO values, one detected language per call."""

    def __init__(self, languages: Sequence[str | None], ids: Sequence[str] = ("s1", "s2")):
        self.languages = list(languages)
        self.ids = tuple(ids)
        self.calls = 0

    def capabilities(self) -> ProviderCapabilities:
        return ProviderCapabilities("faster_whisper", transcription=True)

    def transcribe(self, request: Any, context: Any = None) -> STTResult:
        language = self.languages[min(self.calls, len(self.languages) - 1)]
        self.calls += 1
        segments = tuple(
            TranscriptSegment(
                identifier,
                request.offset_ms + 500 * index,
                request.offset_ms + 500 * index + 400,
                f"sentence {index}",
                track_id=request.track_id,
            )
            for index, identifier in enumerate(self.ids)
        )
        return STTResult(
            "faster_whisper",
            "LOCALFOLDER-canary",  # a folder name; never a body value
            segments,
            True,
            processed_ms=1000,
            language=language,
        )


class Outcomes:
    """Barrier: the own outcome (return value or exception) of each submitted Job task."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, runner: Any) -> None:
        self.items: queue.Queue[object] = queue.Queue()
        original = runner.submit

        def submit(job_id: str, task: Callable[..., str], **options: Any) -> bool:
            def observed(attempt: Any, cancel: threading.Event) -> str:
                try:
                    value = task(attempt, cancel)
                except BaseException as error:
                    self.items.put(error)
                    raise
                self.items.put(value)
                return value

            return bool(original(job_id, observed, **options))

        monkeypatch.setattr(runner, "submit", submit)

    def next(self, pump: Callable[[], None] | None = None, seconds: float = 60.0) -> str:
        deadline = time.monotonic() + seconds
        while True:
            try:
                value = self.items.get(timeout=0.01 if pump is not None else seconds)
            except queue.Empty:
                if pump is None or time.monotonic() > deadline:
                    pytest.fail("the Job task did not end")
                pump()
                continue
            if isinstance(value, BaseException):
                raise AssertionError(f"the Job task raised {value!r}") from value
            assert isinstance(value, str)
            return value


@contextmanager
def ai_service(
    library: Library, content: ContentStore, monkeypatch: pytest.MonkeyPatch
) -> Iterator[tuple[AIService, Outcomes]]:
    service = AIService(library, content)
    try:
        yield service, Outcomes(monkeypatch, service.runner)
    finally:
        service.close()


def finished(service: AIService, outcomes: Outcomes, job_id: str) -> str:
    revision = outcomes.next()
    job = service.jobs.get(job_id)
    assert job.state is JobState.SUCCEEDED and job.result_ref == revision
    return revision


def stt_original(
    library: Library, content: ContentStore, monkeypatch: pytest.MonkeyPatch
) -> tuple[str, str, dict[str, Any]]:
    """Auto/local STT (detected ko) of one clip with segments s1 and s2."""
    session = record(library)
    with ai_service(library, content, monkeypatch) as (service, outcomes):
        job_id = service.transcribe(
            session, LocalSTT(["ko"]), config_key="stt", resource_request=LOCAL
        )
        revision = finished(service, outcomes, job_id)
    body = stored(library, revision)
    assert [item["segment_id"] for item in body["segments"]] == ["s1", "s2"]
    assert len(clips(body)) == 1
    return session, revision, body


def assert_stt_original(body: dict[str, Any]) -> None:
    """What the STT original carried (asserted after each row's own oracle, so a BASE
    failure is reported on the row itself)."""
    (clip,) = clips(body)
    assert present(body, ("producer", *LANGUAGE_FACTS, "segment_sources")) == {
        "producer": {"provider_id": "faster_whisper", "model_label": "0123456789ab"},
        "language": "auto",
        "confidence_availability": "none",
        "language_detected": "ko",
        "segment_sources": {"s1": [clip], "s2": [clip]},
    }


def without_fields(
    library: Library, content: ContentStore, jobs: JobStore, session: str, base: str
) -> str:
    """The same streaming base again, published by a streaming Job without any field."""
    source = stored(library, base)
    job = jobs.create("streaming_transcription", uuid4().hex)
    jobs.bind_session(job.job_id, session)
    attempt = jobs.claim(job.job_id, "gs09b-h09")
    return content.publish_transcript(
        jobs,
        attempt,
        session,
        [Segment(**item) for item in source["segments"]],
        complete=True,
        kind="draft",
        coverage=source["coverage"],
        expected_active=content.selection_state(session)["transcript_id"],
    )


def streamed(
    library: Library,
    content: ContentStore,
    monkeypatch: pytest.MonkeyPatch,
    first: str | None,
    second: str | None,
    *,
    bare_base: bool = False,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A streaming base of epoch 1, then a continuation that adds epoch 2."""
    session, base_ids, every = record_two(library)
    with ai_service(library, content, monkeypatch) as (service, outcomes):
        job_id = service.transcribe(
            session, LocalSTT([first], ids=("sentence",)), chunk_ids=base_ids, **LIVE
        )
        base = finished(service, outcomes, job_id)
        if bare_base:
            base = without_fields(library, content, service.jobs, session, base)
        job_id = service.transcribe(
            session, LocalSTT([second], ids=("sentence",)), chunk_ids=every, **LIVE
        )
        result = finished(service, outcomes, job_id)
    base_body, result_body = stored(library, base), stored(library, result)
    assert base_body["kind"] == result_body["kind"] == "draft"
    assert result_body["parent_revision_id"] == base  # the continuation used this base
    assert len(base_body["segments"]) == 1 and len(result_body["segments"]) == 2
    return base_body, result_body


# --- diarization (D1 path) ------------------------------------------------------------


class DiarizationRuntime:
    """LocalDiarizationProcess double: one anonymous turn for the exact input bytes."""

    def __init__(self, config: Any, model_evidence: Any = None) -> None:
        assert model_evidence is not None and model_evidence.valid()  # G-P13
        self.config = config

    def diarize(self, request: Any, context: Any) -> Any:
        from recoryn import diarization

        return diarization.DiarizationResult(
            (diarization.SpeakerTurn(0, 100, "speaker_independent_0"),),
            True,
            audio_sha256=hashlib.sha256(request.audio_path.read_bytes()).hexdigest(),
            model_manifest_sha256=self.config.manifest_sha256,
            warnings=("ANONYMOUS_ESTIMATE",),
        )

    def close(self) -> None:
        pass


@dataclass
class DigestDouble:
    """A snapshot double whose digest is not 64 lowercase hex (seal 2.3, R-06)."""

    artifact_digest: str


@dataclass
class Desk:
    qt: Any
    window: Any
    bridge: Any
    snapshot: Any
    outcomes: Outcomes


def pump(qt: Any, predicate: Callable[[], bool], seconds: float = 30.0) -> None:
    """Qt teardown only (as D1): deliver queued GUI callbacks until the state holds."""
    tick = threading.Event()
    deadline = time.monotonic() + seconds
    while not predicate():
        assert time.monotonic() < deadline, "the window did not settle"
        qt.processEvents()
        tick.wait(0.001)


def approve_manifest(window: Any, folder: Path) -> Any:
    """G-P13 approval fixture of D1; returns the approved snapshot object."""
    from recoryn.diarization import DiarizationConfig

    folder.mkdir(parents=True, exist_ok=True)
    models = {}
    for role in ("segmentation", "embedding"):
        data, license_bytes = b"synthetic-not-onnx-" + role.encode(), b"Synthetic license"
        (folder / f"{role}.onnx").write_bytes(data)
        (folder / f"LICENSE.{role}.txt").write_bytes(license_bytes)
        models[role] = {
            "file": f"{role}.onnx",
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "license_id": "test-only",
            "license_url": "https://publisher.invalid/license",
            "license_file": f"LICENSE.{role}.txt",
            "license_sha256": hashlib.sha256(license_bytes).hexdigest(),
        }
    manifest = folder / "manifest.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "runtime": "sherpa-onnx",
                "runtime_version": "2.0.1",
                "models": models,
            }
        ),
        encoding="utf-8",
    )
    digest = hashlib.sha256(manifest.read_bytes()).hexdigest()
    window.diarization_manifest.setText(str(manifest))
    window.diarization_hash.setText(digest)
    snapshot = window.ai_bridge._diarization_snapshot(DiarizationConfig(manifest, digest, True))
    registry = window.model_panel.confirmations
    evidence = registry.confirm(
        snapshot, shown=registry.key(snapshot), accepted=True, acknowledged=True
    )
    assert evidence is not None
    return snapshot


@contextmanager
def desktop(library: Library, monkeypatch: pytest.MonkeyPatch, folder: Path) -> Iterator[Desk]:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from recoryn import diarization
    from recoryn.ui.main import MainWindow

    qt = QApplication.instance() or QApplication([])
    monkeypatch.setattr(diarization, "LocalDiarizationProcess", DiarizationRuntime)
    window = MainWindow(library)
    window.timer.stop()
    bridge = window.ai_bridge
    try:
        snapshot = approve_manifest(window, folder)
        window.diarization_approval.setChecked(True)
        outcomes = Outcomes(monkeypatch, bridge._service().runner)
        yield Desk(qt, window, bridge, snapshot, outcomes)
    finally:
        pump(qt, lambda: not bridge.busy)
        window.close()
        pump(qt, lambda: window._closing)
        window.deleteLater()
        qt.processEvents()


def diarize(desk: Desk, session: str, source: str) -> str:
    """Diarize the displayed revision ``source`` through the bridge submit closure."""
    desk.bridge.panel.load(session)
    assert desk.bridge.panel.revision["revision_id"] == source
    desk.bridge.diarize()
    assert desk.bridge.busy, desk.bridge.panel.job_status.text()
    revision = desk.outcomes.next(pump=desk.qt.processEvents, seconds=30)
    job = desk.bridge.service.jobs.list_for_session(session)[-1]
    assert job.kind == "diarization"
    assert job.state is JobState.SUCCEEDED and job.result_ref == revision
    pump(desk.qt, lambda: not desk.bridge.busy)
    assert stored(desk.window.library, revision)["parent_revision_id"] == source
    return revision


def diarized_stt(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> tuple[dict[str, Any], dict[str, Any], Any]:
    """STT original (detected ko) and its diarization; the approved snapshot."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, body = stt_original(library, content, monkeypatch)
        with desktop(library, monkeypatch, tmp_path / "synthetic-model") as desk:
            revision = diarize(desk, session, original)
            snapshot = desk.snapshot
        return body, stored(library, revision), snapshot


# --- H: inheritance -------------------------------------------------------------------


def test_GS09B_H_01_edit_keeps_language_facts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-01: an edit of the auto/local STT body (detected ko) keeps language "auto",
    confidence "none" and language_detected "ko"."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, source = stt_original(library, content, monkeypatch)
        edited = content.edit_segment(
            session, original, "s2", "user text", expected_active=original
        )
        body = stored(library, edited)
    assert present(body, LANGUAGE_FACTS) == {
        "language": "auto",
        "confidence_availability": "none",
        "language_detected": "ko",
    }
    assert_stt_original(source)


def test_GS09B_H_02_edit_drops_only_the_edited_segment_source(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-02: (a) both segments have an entry: only the edited ID's entry goes;
    (b) only the edited segment has an entry: the field is absent, never {} (O-7)."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, body = stt_original(library, content, monkeypatch)
        edited = stored(
            library,
            content.edit_segment(session, original, "s2", "user", expected_active=original),
        )
        (clip,) = clips(edited)
        assert edited.get("segment_sources") == {"s1": [clip]}
        assert_stt_original(body)  # s2 had an entry before the edit

        # (b) A store-level publication of a transcription Job attempt (seal 2.1).
        lone = uuid4().hex
        library.create_session(lone)
        with JobStore(library.db_path) as jobs:
            job = jobs.create("transcription", uuid4().hex)
            jobs.bind_session(job.job_id, lone)
            attempt = jobs.claim(job.job_id, "gs09b-h02")
            source = content.publish_transcript(
                jobs,
                attempt,
                lone,
                [
                    Segment("s1", 0, 400, "one", track_id="mic"),
                    Segment("s2", 500, 900, "two", track_id="mic"),
                ],
                coverage={
                    "schema_version": 1,
                    "planned": ["clip-x"],
                    "completed": ["clip-x"],
                    "failed": [],
                    "missing": [],
                    "source_ranges": [{"clip": "clip-x", "track_id": "mic"}],
                },
                producer={"provider_id": "faster_whisper"},
                language="auto",
                confidence_availability="none",
                segment_sources={"s2": ["clip-x"]},
            )
        bare = stored(
            library, content.edit_segment(lone, source, "s2", "user", expected_active=source)
        )
        lone_source = stored(library, source)
    assert "segment_sources" not in bare
    assert present(bare, ("language", "confidence_availability", "edited_segment_id")) == {
        "language": "auto",
        "confidence_availability": "none",
        "edited_segment_id": "s2",
    }
    assert lone_source.get("segment_sources") == {"s2": ["clip-x"]}  # only s2 had one


def test_GS09B_H_03_edit_keeps_unedited_segment_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-03: on the (a) original, the unedited segment's entry equals the original's."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, body = stt_original(library, content, monkeypatch)
        edited = stored(
            library,
            content.edit_segment(session, original, "s1", "user", expected_active=original),
        )
    (clip,) = clips(body)
    assert edited.get("segment_sources") == {"s2": [clip]}
    assert edited["segment_sources"]["s2"] == body["segment_sources"]["s2"]
    assert_stt_original(body)


def test_GS09B_H_04_edit_writes_no_producer_but_keeps_language(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-04: an edit has no producer and still has language and confidence (O-6)."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, body = stt_original(library, content, monkeypatch)
        edited = stored(
            library,
            content.edit_segment(session, original, "s2", "user", expected_active=original),
        )
    assert "producer" not in edited
    assert present(edited, ("language", "confidence_availability")) == {
        "language": "auto",
        "confidence_availability": "none",
    }
    assert set(edited) == EDITED_KEYS
    assert_stt_original(body)  # the original had a faster_whisper producer


def test_GS09B_H_05_diarization_copies_language_facts(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-05: diarization of the STT body (detected ko) copies language, confidence
    and language_detected."""
    original, body, _ = diarized_stt(tmp_path, monkeypatch)
    assert present(body, LANGUAGE_FACTS) == {
        "language": "auto",
        "confidence_availability": "none",
        "language_detected": "ko",
    }
    assert_stt_original(original)


def test_GS09B_H_06_diarization_copies_segment_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-06: diarization keeps segment IDs; segment_sources is the original dict."""
    original, body, _ = diarized_stt(tmp_path, monkeypatch)
    (clip,) = clips(original)
    assert [item["segment_id"] for item in body["segments"]] == ["s1", "s2"]
    assert body.get("segment_sources") == {"s1": [clip], "s2": [clip]}
    assert body["segment_sources"] == original["segment_sources"]
    assert_stt_original(original)


def test_GS09B_H_07_diarization_of_an_edit_keeps_kind_and_edited_id(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-07: diarization of an edited body keeps kind "edited" and copies
    edited_segment_id."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, original, _ = stt_original(library, content, monkeypatch)
        edited = content.edit_segment(session, original, "s2", "user", expected_active=original)
        with desktop(library, monkeypatch, tmp_path / "synthetic-model") as desk:
            revision = diarize(desk, session, edited)
        source, body = stored(library, edited), stored(library, revision)
    assert present(body, ("kind", "edited_segment_id")) == {
        "kind": "edited",
        "edited_segment_id": "s2",
    }
    assert present(source, ("kind", "edited_segment_id")) == {
        "kind": "edited",
        "edited_segment_id": "s2",
    }


def test_GS09B_H_08_diarization_never_inherits_the_producer(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-08: from a faster_whisper original, the diarized producer is sherpa_onnx."""
    original, body, snapshot = diarized_stt(tmp_path, monkeypatch)
    assert body.get("producer", {}).get("provider_id") == "sherpa_onnx"
    assert body["producer"] == {
        "provider_id": "sherpa_onnx",
        "model_label": snapshot.artifact_digest[:12],
    }
    assert_stt_original(original)  # its producer was faster_whisper


def test_GS09B_H_09_streaming_continuation_keeps_base_sources(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-09: (a) a base with segment_sources: its entry stays, the new segment gets
    one; (b) a base published without the field: only the new segment has an entry."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        base, result = streamed(library, content, monkeypatch, None, None)
        bare_base, bare_result = streamed(library, content, monkeypatch, None, None, bare_base=True)
    (old_clip,) = clips(base)
    (old_id,) = [item["segment_id"] for item in base["segments"]]
    (new_clip,) = [clip for clip in clips(result) if clip != old_clip]
    (new_id,) = [item["segment_id"] for item in result["segments"] if item["segment_id"] != old_id]
    assert result.get("segment_sources") == {old_id: [old_clip], new_id: [new_clip]}
    assert base["segment_sources"] == {old_id: [old_clip]}  # the base's own entry

    (bare_old_clip,) = clips(bare_base)
    (bare_old_id,) = [item["segment_id"] for item in bare_base["segments"]]
    (bare_new_clip,) = [clip for clip in clips(bare_result) if clip != bare_old_clip]
    (bare_new_id,) = [
        item["segment_id"] for item in bare_result["segments"] if item["segment_id"] != bare_old_id
    ]
    assert bare_result.get("segment_sources") == {bare_new_id: [bare_new_clip]}
    assert "segment_sources" not in bare_base


def test_GS09B_H_10_streaming_continuation_counts_the_base_detection(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-H-10: auto/local continuation: (a) base ko + new en gives "mixed";
    (b) base ko + new None gives "ko"."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        mixed_base, mixed = streamed(library, content, monkeypatch, "ko", "en")
        kept_base, kept = streamed(library, content, monkeypatch, "ko", None)
    assert present(mixed, ("language", "language_detected")) == {
        "language": "auto",
        "language_detected": "mixed",
    }
    assert present(kept, ("language", "language_detected")) == {
        "language": "auto",
        "language_detected": "ko",
    }
    assert mixed_base["language_detected"] == kept_base["language_detected"] == "ko"


# --- R-06: diarization producer -------------------------------------------------------


def test_GS09B_R_06_diarization_producer_from_the_snapshot_digest(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-R-06: with the approved real snapshot, producer is sherpa_onnx plus the first
    12 hex of its digest; with a snapshot double whose digest is not 64 hex, only
    provider_id. Both publish."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session = record(library)
        clip = prepare_clips(library, session)[1][0]
        source = {
            "track_id": "mic",
            "offset_ms": 0,
            "duration_ms": clip.duration_ms,
            "path": clip.path.relative_to(library.root).as_posix(),
            "sha256": clip.sha256,
            "ranges": list(clip.source_ranges),
        }
        coverage = {
            "schema_version": 1,
            "planned": ["range"],
            "completed": ["range"],
            "failed": [],
            "missing": [],
            "source_ranges": [source],
        }
        line = [Segment("line", 0, clip.duration_ms, "text", track_id="mic")]
        parent = content.create_transcript(session, line, coverage=coverage)
        with desktop(library, monkeypatch, tmp_path / "synthetic-model") as desk:
            approved = diarize(desk, session, parent)
            real = desk.snapshot
            evidence = desk.window.model_panel.confirmations.evidence(real)
            assert evidence is not None
            double = DigestDouble("fixture-digest")
            with monkeypatch.context() as patch:
                patch.setattr(desk.bridge, "_diarization_snapshot", lambda config: double)
                patch.setattr(
                    desk.bridge,
                    "_model_evidence",
                    lambda snapshot: evidence if snapshot is double else None,
                )
                swapped = diarize(desk, session, approved)
        first, second = stored(library, approved), stored(library, swapped)
    digest = real.artifact_digest
    assert re.fullmatch(r"[0-9a-f]{64}", digest)
    assert first.get("producer") == {"provider_id": "sherpa_onnx", "model_label": digest[:12]}
    assert re.fullmatch(r"[0-9a-f]{12}", first["producer"]["model_label"])
    assert second.get("producer") == {"provider_id": "sherpa_onnx"}


# --- C-03: Segment(**) sites ----------------------------------------------------------


def test_GS09B_C_03_segment_rebuilds_accept_bodies_with_new_fields(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-C-03: no TypeError at the four Segment(**) sites (edit_segment, search,
    streaming continuation, diarization) on bodies that have segment_sources."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session, base_ids, every = record_two(library)
        with ai_service(library, content, monkeypatch) as (service, outcomes):
            job_id = service.transcribe(
                session, LocalSTT(["ko"], ids=("sentence",)), chunk_ids=base_ids, **LIVE
            )
            base = finished(service, outcomes, job_id)
            # Site 3: the streaming continuation rebuilds the base's segments (a raise in
            # the Job task is reported by the barrier with its exception).
            job_id = service.transcribe(
                session, LocalSTT(["ko"], ids=("sentence",)), chunk_ids=every, **LIVE
            )
            continued = finished(service, outcomes, job_id)
            job_id = service.transcribe(
                session,
                LocalSTT(["ko"], ids=("sentence",)),
                config_key="full",
                resource_request=LOCAL,
            )
            full = finished(service, outcomes, job_id)
        body = stored(library, full)
        assert body["complete"] is True
        assert content.selection_state(session)["transcript_id"] == full
        # Site 2: search rebuilds the active body's segments.
        found = content.search(session, "sentence")
        # Site 4: the diarization submit closure rebuilds the source's segments.
        with desktop(library, monkeypatch, tmp_path / "synthetic-model") as desk:
            diarize(desk, session, full)  # SUCCEEDED, parent == full (checked inside)
        # Site 1: edit_segment rebuilds the source's segments.
        first_id = body["segments"][0]["segment_id"]
        edited = content.edit_segment(
            session,
            full,
            first_id,
            "user",
            expected_active=content.selection_state(session)["transcript_id"],
        )
        base_body, edited_body = stored(library, base), stored(library, edited)
        continued_body = stored(library, continued)
    assert continued_body["parent_revision_id"] == base
    assert [item.segment_id for item in found] == [item["segment_id"] for item in body["segments"]]
    assert edited_body["parent_revision_id"] == full
    # Each rebuilt original had the new fields (sites 1, 2 and 4 read ``full``).
    assert "segment_sources" in base_body
    assert len(body.get("segment_sources", {})) == 2
