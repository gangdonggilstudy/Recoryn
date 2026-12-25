"""GS-P09b: optional body fields of new revisions, the store checks, compatibility and
job_progress (sealed case space build/gs-p09b/case-space.md, rows R (R-06 excluded), S,
C-01/C-02/C-04 and J).

Expected values are hand literals and hand tables (seal section 6). Nothing imports _encode,
_key, _execution_key, the store serialisers or summary_is_current to build an expectation.
Stored body keys are read from ``content_revisions.body`` through a read-only sqlite3
connection; clip unit keys are compared with the same body's
``coverage.source_ranges[].clip``. Old bodies are raw INSERTs encoded with hand-written
arguments and hashlib. Provider doubles are written here and emit hand DTO values; the
regression doubles of other files are untouched. Ordering uses threading.Event barriers.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import threading
import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

import recoryn.jobs as jobs_module
from recoryn.app.ai import AIService
from recoryn.app.recording import RecordingService
from recoryn.content import Claim, ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock, ValidationError
from recoryn.jobs import AttemptRecord, JobRecord, JobStore
from recoryn.models import ResourceRequest
from recoryn.providers import (
    ProgressEvent,
    SegmentSpan,
    STTResult,
    SummaryCheckpoint,
    SummaryClaim,
    SummaryResult,
    TranscriptSegment,
)
from recoryn.storage import Library

pytestmark = pytest.mark.integration

S = "s-gs09b"
LIMIT = 16 * 1024 * 1024  # hand: the stored-body bound (16 MiB)
IDENTITY = "0123456789abcdef" * 4  # hand literal local model_identity (64 lowercase hex)
LOCAL = ResourceRequest("stt", "LOCAL_CT2", "CPU_ONLY", model_identity=IDENTITY)
REMOTE = ResourceRequest("stt", "REMOTE", "CPU_ONLY")
SUMMARY_REMOTE = ResourceRequest("summary", "REMOTE", "CPU_ONLY")
SUMMARY_OLLAMA = ResourceRequest("summary", "OLLAMA", "GPU_WITH_CPU_FALLBACK_ALLOWED")

# Hand tables (seal sections 2.1 and 4).
TRANSCRIPT_KEYS = frozenset(
    {
        "schema_version",
        "revision_id",
        "session_id",
        "kind",
        "segments",
        "parent_revision_id",
        "complete",
        "coverage",
        "audio_revision_id",
    }
)
SUMMARY_KEYS = frozenset(
    {
        "schema_version",
        "revision_id",
        "session_id",
        "transcript_revision_id",
        "transcript_hash",
        "claims",
        "template",
        "complete",
        "coverage",
        "audio_revision_id",
    }
)
NEW_FIELDS = (
    "producer",
    "language",
    "language_detected",
    "confidence_availability",
    "segment_sources",
    "edited_segment_id",
)
SEGMENT_KEYS = frozenset(
    {
        "segment_id",
        "start_ms",
        "end_ms",
        "text",
        "speaker",
        "provenance",
        "track_id",
        "timing_quality",
    }
)
LOCAL_PRODUCER = {"provider_id": "faster_whisper", "model_label": "0123456789ab"}
# PI-3 hand list; the local root, DB path and tmp folder name are added per test.
SECRET_SHAPES = (
    "LOCALFOLDER-canary",
    "api_key",
    "sk-",
    "Bearer ",
    "http://",
    "https://",
    ":\\",
    "\\\\",
)
TERMINAL = frozenset({"SUCCEEDED", "FAILED", "CANCELLED", "BLOCKED"})


# --- recording, services and the read-only body oracle ------------------------------------


def _record(library: Library, clips: int) -> str:
    """A finalized session whose mic blocks are 1 s apart: one clip per block."""
    fmt = AudioFormat(48000, 1)
    recorder = RecordingService(library, {"mic": fmt}, chunk_frames=480)
    recorder.start()
    for index in range(clips):
        seq = index * 2
        assert recorder.submit(
            PCMBlock(
                recorder.session_id,
                "mic",
                recorder.epochs["mic"],
                seq,
                fmt,
                480,
                b"\x00\x40" * 480,
                1_000_000_000 + index * 1_000_000_000,
                1_100_000_000 + index * 1_000_000_000,
                device_frame_position=seq * 480,
                clock_quality="DEVICE_CORRELATED",
            )
        )
    recorder.stop(timeout=60)
    return recorder.session_id


def _record_speech(library: Library) -> str:
    """A finalized session with one voiced region (a live VAD clip)."""
    fmt = AudioFormat(1000, 1)
    recorder = RecordingService(library, {"mic": fmt}, chunk_frames=1000)
    recorder.start()
    speech = b"\0\0" * 400 + b"\0\x40" * 200 + b"\0\0" * 400
    assert recorder.submit(
        PCMBlock(
            recorder.session_id,
            "mic",
            recorder.epochs["mic"],
            0,
            fmt,
            1000,
            speech,
            1_000_000_000,
            1_000_000_000,
            device_frame_position=0,
        )
    )
    recorder.stop(timeout=60)
    return recorder.session_id


@contextmanager
def _ai(
    root: Path, clips: int = 2, *, speech: bool = False
) -> Iterator[tuple[Library, ContentStore, AIService, str]]:
    with Library(root / "library") as library, ContentStore(library) as content:
        if speech:
            session = _record_speech(library)
        elif clips:
            session = _record(library, clips)
        else:
            library.create_session(S)
            session = S
        service = AIService(library, content)
        try:
            yield library, content, service, session
        finally:
            service.close()


@dataclass
class _Store:
    library: Library
    content: ContentStore
    jobs: JobStore

    def attempt(self, kind: str = "transcription") -> AttemptRecord:
        job = self.jobs.create(kind, uuid4().hex)
        self.jobs.bind_session(job.job_id, S)
        return self.jobs.claim(job.job_id, "gs09b")


@contextmanager
def _store(root: Path) -> Iterator[_Store]:
    with Library(root / "library") as library:
        library.create_session(S)
        with ContentStore(library) as content, JobStore(library.db_path) as jobs:
            yield _Store(library, content, jobs)


def _read_only(library: Library) -> sqlite3.Connection:
    return sqlite3.connect(library.db_path.as_uri() + "?mode=ro", uri=True)


def _rows(library: Library, session_id: str) -> list[tuple[str, str, str]]:
    """(revision_id, revision_type, stored body text) in insertion order."""
    with closing(_read_only(library)) as db:
        return db.execute(
            "SELECT revision_id,revision_type,body FROM content_revisions "
            "WHERE session_id=? ORDER BY rowid",
            (session_id,),
        ).fetchall()


def _count(library: Library, session_id: str) -> int:
    with closing(_read_only(library)) as db:
        return db.execute(
            "SELECT COUNT(*) FROM content_revisions WHERE session_id=?", (session_id,)
        ).fetchone()[0]


def _bodies(library: Library, session_id: str) -> list[dict[str, Any]]:
    return [json.loads(text) for _, _, text in _rows(library, session_id)]


def _body(library: Library, revision_id: str | None) -> dict[str, Any]:
    with closing(_read_only(library)) as db:
        row = db.execute(
            "SELECT body FROM content_revisions WHERE revision_id=?", (revision_id,)
        ).fetchone()
    assert row is not None, revision_id
    return json.loads(row[0])


def _new(value: dict[str, Any]) -> dict[str, Any]:
    return {key: value[key] for key in NEW_FIELDS if key in value}


def _sources_by_offset(body: dict[str, Any]) -> dict[str, list[str]]:
    """Each segment -> [the clip of the same body's source range starting at its start]."""
    clips = {item["offset_ms"]: item["clip"] for item in body["coverage"]["source_ranges"]}
    return {item["segment_id"]: [clips[item["start_ms"]]] for item in body["segments"]}


def _strings(value: Any) -> Iterator[str]:
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for key, item in value.items():
            yield from _strings(key)
            yield from _strings(item)
    elif isinstance(value, (list, tuple)):
        for item in value:
            yield from _strings(item)


def _assert_no_secret(tmp_path: Path, library: Library, *values: Any) -> None:
    needles = (str(library.root), str(library.db_path), tmp_path.name, *SECRET_SHAPES)
    found = [(needle, text) for text in _strings(values) for needle in needles if needle in text]
    assert found == []


def _hand_encode(value: dict[str, Any]) -> str:
    """The stored-body encoding, arguments written by hand (seal section 2.5 step 2)."""
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def _settled(service: AIService, job_id: str) -> JobRecord:
    # A bounded wait for a terminal state; never an ordering device (barriers order).
    pause = threading.Event()
    deadline = time.monotonic() + 15
    while time.monotonic() < deadline:
        job = service.jobs.get(job_id)
        if job.state.value in TERMINAL:
            return job
        pause.wait(0.005)
    pytest.fail(f"job did not settle: {service.jobs.get(job_id).state}")


# --- hand-made provider doubles -----------------------------------------------------------


class _STT:
    """Call n returns script[n - 1] (the last entry repeats) as (provider_id, model, language).

    ``gate`` makes that call wait on a barrier; with ``progress`` it first emits a
    ProgressEvent through ExecutionContext.progress.
    """

    def __init__(
        self, *script: tuple[str, str, str | None], gate: int | None = None, progress: bool = False
    ) -> None:
        self.script = script
        self.calls = 0
        self.gate, self.progress = gate, progress
        self.entered, self.release = threading.Event(), threading.Event()

    def transcribe(self, request: Any, context: Any = None) -> STTResult:
        self.calls += 1
        number = self.calls
        provider_id, model, language = self.script[min(number, len(self.script)) - 1]
        if number == self.gate:
            if self.progress:
                context.progress(ProgressEvent("decode", 7, 10, "seconds"))
            self.entered.set()
            assert self.release.wait(10), "test barrier was not released"
        segment = TranscriptSegment(
            f"seg-{number}",
            request.offset_ms,
            request.offset_ms + 5,
            f"text {number}",
            track_id=request.track_id,
            timing_quality="clip",
        )
        return STTResult(provider_id, model, (segment,), True, language=language)


class _Summary:
    def __init__(self, provider_id: str, model: str) -> None:
        self.provider_id, self.model = provider_id, model

    def summarize(self, request: Any, context: Any = None) -> SummaryResult:
        spans = tuple(SegmentSpan(s.segment_id, 0, len(s.text)) for s in request.segments)
        return SummaryResult(
            self.provider_id,
            self.model,
            request.transcript_revision_id,
            (SummaryClaim("Unverified claim", (request.segments[0].segment_id,)),),
            spans,
            (),
            True,
            SummaryCheckpoint("a" * 64),
        )


def _transcribe(
    service: AIService,
    session: str,
    provider: _STT,
    *,
    request: ResourceRequest = LOCAL,
    language: str | None = None,
    nonce: str | None = None,
    provisional: bool = False,
) -> JobRecord:
    job_id = service.transcribe(
        session,
        provider,
        config_key="gs09b-stt",
        resource_request=request,
        language=language,
        provisional=provisional,
        request_nonce=nonce,
    )
    return _settled(service, job_id)


def _summarize(
    service: AIService, session: str, provider: _Summary, request: ResourceRequest
) -> JobRecord:
    job_id = service.summarize(
        session, provider, config_key="gs09b-summary", resource_request=request
    )
    return _settled(service, job_id)


def _final_stt(
    root: Path,
    *script: tuple[str, str, str | None],
    clips: int = 2,
    request: ResourceRequest = LOCAL,
    language: str | None = None,
) -> dict[str, Any]:
    """One STT job in a new library; the stored body of its final result."""
    with _ai(root, clips) as (library, _, service, session):
        job = _transcribe(service, session, _STT(*script), request=request, language=language)
        assert job.state.value == "SUCCEEDED"
        return _body(library, job.result_ref)


# --- R body fields (14 here; R-06 is in the inheritance file) -----------------------------


def test_GS09B_R_01_local_stt_fields_on_every_publication(tmp_path: Path) -> None:
    """GS09B-R-01: local STT, request auto, DTO model is a folder name: the final body has
    the hand 13 keys and the four fields; every partial checkpoint carries them too (SD-5)."""
    with _ai(tmp_path) as (library, _, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "LOCALFOLDER-canary", None)))
        assert job.state.value == "SUCCEEDED"
        bodies = _bodies(library, session)
        assert [(body["kind"], body["complete"]) for body in bodies] == [
            ("draft", False),
            ("draft", False),
            ("corrected", True),
        ]
        final = bodies[-1]
        assert final["revision_id"] == job.result_ref
        assert len(final["coverage"]["source_ranges"]) == 2
        expected_keys = TRANSCRIPT_KEYS | {
            "producer",
            "language",
            "confidence_availability",
            "segment_sources",
        }
        for body in bodies:  # (a) the final result, (b) each partial checkpoint
            assert set(body) == expected_keys, body["kind"]
            assert body["producer"] == LOCAL_PRODUCER
            assert body["language"] == "auto"
            assert body["confidence_availability"] == "none"
            assert body["segment_sources"] == _sources_by_offset(body)
            assert "language_detected" not in body
        assert [len(body["segment_sources"]) for body in bodies] == [1, 2, 2]
        _assert_no_secret(tmp_path, library, *[_new(body) for body in bodies])


def test_GS09B_R_02_remote_stt_model_label(tmp_path: Path) -> None:
    """GS09B-R-02: remote STT producer: (a) one model name -> model_label; (b) two clips
    report different models -> provider_id only (SD-2)."""
    a = _final_stt(tmp_path / "a", ("openai", "whisper-remote-1", None), request=REMOTE)
    assert a.get("producer") == {"provider_id": "openai", "model_label": "whisper-remote-1"}
    b = _final_stt(
        tmp_path / "b",
        ("openai", "whisper-remote-1", None),
        ("openai", "whisper-remote-2", None),
        request=REMOTE,
    )
    assert b.get("producer") == {"provider_id": "openai"}
    for body in (a, b):
        needles = (str(tmp_path), tmp_path.name, *SECRET_SHAPES)
        values = list(_strings(_new(body)))
        assert [(n, v) for v in values for n in needles if n in v] == []


def test_GS09B_R_03_ollama_summary_model_label(tmp_path: Path) -> None:
    """GS09B-R-03: an ollama summary keeps ':' and '/' in its model label."""
    with _ai(tmp_path, clips=0) as (library, content, service, session):
        content.create_transcript(
            session, [Segment("source-1", 0, 50, "Synthetic source", track_id="mic")]
        )
        job = _summarize(service, session, _Summary("ollama", "library/qwen2.5:7b"), SUMMARY_OLLAMA)
        assert job.state.value == "SUCCEEDED"
        body = _body(library, job.result_ref)
        assert body.get("producer") == {
            "provider_id": "ollama",
            "model_label": "library/qwen2.5:7b",
        }


def test_GS09B_R_04_summary_body_has_producer_only(tmp_path: Path) -> None:
    """GS09B-R-04: an anthropic summary body has its producer and no language, confidence
    or source field (SD-7); the stored key set is the hand summary list plus two."""
    with _ai(tmp_path, clips=0) as (library, content, service, session):
        content.create_transcript(
            session, [Segment("source-1", 0, 50, "Synthetic source", track_id="mic")]
        )
        job = _summarize(service, session, _Summary("anthropic", "claude-sum-1"), SUMMARY_REMOTE)
        assert job.state.value == "SUCCEEDED"
        body = _body(library, job.result_ref)
        assert body.get("producer") == {"provider_id": "anthropic", "model_label": "claude-sum-1"}
        assert [key for key in NEW_FIELDS if key != "producer" and key in body] == []
        assert set(body) == SUMMARY_KEYS | {"settings_key", "producer"}


def test_GS09B_R_05_local_folder_name_never_stored(tmp_path: Path) -> None:
    """GS09B-R-05: the local DTO model (a folder name) is in no stored body; the label is
    the first 12 characters of model_identity."""
    with _ai(tmp_path) as (library, _, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "LOCALFOLDER-canary", None)))
        assert job.state.value == "SUCCEEDED"
        rows = _rows(library, session)
        assert len(rows) == 3
        for _, _, text in rows:
            assert "LOCALFOLDER-canary" not in text
            assert json.loads(text).get("producer") == {
                "provider_id": "faster_whisper",
                "model_label": "0123456789ab",
            }
        _assert_no_secret(tmp_path, library, *[_new(json.loads(text)) for _, _, text in rows])


def test_GS09B_R_07_edit_records_edited_segment(tmp_path: Path) -> None:
    """GS09B-R-07: edit_segment(..., "s2", ...) writes edited_segment_id "s2"."""
    with _store(tmp_path) as w:
        source = w.content.create_transcript(
            S,
            [
                Segment("s1", 0, 10, "one", track_id="mic"),
                Segment("s2", 20, 30, "two", track_id="mic"),
            ],
        )
        edited = w.content.edit_segment(S, source, "s2", "changed", expected_active=source)
        body = _body(w.library, edited)
        assert body.get("edited_segment_id") == "s2"
        assert set(body) == TRANSCRIPT_KEYS | {"edited_segment_id"}


def test_GS09B_R_08_direct_creation_writes_no_new_field(tmp_path: Path) -> None:
    """GS09B-R-08: in one session the STT result has the new fields; create_transcript and
    create_summary bodies have none and their key sets are the hand lists (9 and 10)."""
    with _ai(tmp_path) as (library, content, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "m-local", None)))
        assert job.state.value == "SUCCEEDED"
        stt = _body(library, job.result_ref)
        assert {"producer", "language", "confidence_availability", "segment_sources"} <= set(stt)
        direct = content.create_transcript(
            session, [Segment("d1", 0, 10, "direct", track_id="mic")]
        )
        summary = content.create_summary(session, direct, [Claim("claim", ("d1",))])
        for revision, keys in ((direct, TRANSCRIPT_KEYS), (summary, SUMMARY_KEYS)):
            body = _body(library, revision)
            assert _new(body) == {}
            assert set(body) == keys


def test_GS09B_R_09_no_producer_publication_still_succeeds(tmp_path: Path) -> None:
    """GS09B-R-09: (a) DTO provider "fake" (b) "anthropic" for STT (c) a live continuation
    with no new DTO (d) two clips with different providers: no producer, published, with
    language and confidence; (a)(b)(d) keep segment_sources."""
    cases = {
        "a": [("fake", "fake-model", None)],
        "b": [("anthropic", "claude-x", None)],
        "d": [("faster_whisper", "m-local", None), ("openai", "whisper-remote-1", None)],
    }
    for name, script in cases.items():
        body = _final_stt(tmp_path / name, *script)
        assert "producer" not in body, name
        assert (body.get("language"), body.get("confidence_availability")) == ("auto", "none")
        assert body.get("segment_sources") == _sources_by_offset(body), name
    with _ai(tmp_path / "c", speech=True) as (library, _, service, session):
        provider = _STT(("faster_whisper", "m-local", None))
        first = _transcribe(service, session, provider, provisional=True)
        assert first.state.value == "SUCCEEDED" and provider.calls == 1
        again = _transcribe(service, session, provider, provisional=True, nonce="no-new-chunk")
        assert again.state.value == "SUCCEEDED" and again.job_id != first.job_id
        assert provider.calls == 1  # this run received no DTO
        body = _body(library, again.result_ref)
        assert body["parent_revision_id"] == first.result_ref
        assert "producer" not in body
        assert (body.get("language"), body.get("confidence_availability")) == ("auto", "none")
    # Addendum A-11: a non-str (even unhashable) DTO value omits the field, never the publish.
    body = _final_stt(tmp_path / "e", (["openai"], "whisper-remote-1", None))
    assert "producer" not in body
    assert (body.get("language"), body.get("confidence_availability")) == ("auto", "none")
    body = _final_stt(tmp_path / "f", ("openai", ["whisper-remote-1"], None))
    assert body.get("producer") == {"provider_id": "openai"}
    # Addendum A-14: one clip str, the other not: provider set empty / model label omitted.
    body = _final_stt(
        tmp_path / "g", ("openai", "whisper-remote-1", None), (["openai"], "whisper-remote-1", None)
    )
    assert "producer" not in body
    assert (body.get("language"), body.get("confidence_availability")) == ("auto", "none")
    body = _final_stt(
        tmp_path / "h", ("openai", "whisper-remote-1", None), ("openai", ["whisper-remote-1"], None)
    )
    assert body.get("producer") == {"provider_id": "openai"}


def test_GS09B_R_10_two_detected_languages_are_mixed(tmp_path: Path) -> None:
    """GS09B-R-10: auto, local, the two clips detect "ko" and "en" -> "mixed"."""
    body = _final_stt(
        tmp_path, ("faster_whisper", "m-local", "ko"), ("faster_whisper", "m-local", "en")
    )
    assert (body.get("language"), body.get("language_detected")) == ("auto", "mixed")


def test_GS09B_R_11_none_and_malformed_detections_are_not_counted(tmp_path: Path) -> None:
    """GS09B-R-11: auto, local: (a) "ko" + None -> "ko" (b) all None -> absent
    (c) "ko" + "k0!" -> "ko"; language "auto" in all three."""
    cases = {"a": ("ko", None, "ko"), "b": (None, None, None), "c": ("ko", "k0!", "ko")}
    for name, (first, second, expected) in cases.items():
        body = _final_stt(
            tmp_path / name, ("faster_whisper", "m-local", first), ("faster_whisper", "m", second)
        )
        assert body.get("language") == "auto", name
        if expected is None:
            assert "language_detected" not in body, name
        else:
            assert body.get("language_detected") == expected, name


def test_GS09B_R_12_requested_language_echo_is_not_detection(tmp_path: Path) -> None:
    """GS09B-R-12: request "ko": remote (openai echoes "ko") and local (faster_whisper
    reports "ko") both store language "ko" and no language_detected."""
    for name, request, provider_id in (
        ("remote", REMOTE, "openai"),
        ("local", LOCAL, "faster_whisper"),
    ):
        body = _final_stt(
            tmp_path / name, (provider_id, "m-1", "ko"), clips=1, request=request, language="ko"
        )
        assert body.get("language") == "ko", name
        assert "language_detected" not in body, name


def test_GS09B_R_13_single_detection_is_recorded(tmp_path: Path) -> None:
    """GS09B-R-13: auto, local, detected "ja" -> language_detected "ja"."""
    with _ai(tmp_path, clips=1) as (library, _, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "m-local", "ja")))
        assert job.state.value == "SUCCEEDED"
        body = _body(library, job.result_ref)
        assert (body.get("language"), body.get("language_detected")) == ("auto", "ja")
        _assert_no_secret(tmp_path, library, _new(body))


def test_GS09B_R_14_local_label_needs_lowercase_hex_identity(tmp_path: Path) -> None:
    """GS09B-R-14: local model_identity None / "model-UB" / 64 uppercase hex -> no
    model_label, provider_id faster_whisper kept (O-4)."""
    identities = {"none": None, "ub": "model-UB", "upper": "0123456789ABCDEF" * 4}
    for name, identity in identities.items():
        request = ResourceRequest("stt", "LOCAL_CT2", "CPU_ONLY", model_identity=identity)
        body = _final_stt(
            tmp_path / name, ("faster_whisper", "m-local", None), clips=1, request=request
        )
        assert body.get("producer") == {"provider_id": "faster_whisper"}, name


def test_GS09B_R_15_remote_auto_has_no_detection(tmp_path: Path) -> None:
    """GS09B-R-15: remote auto (DTO language None) -> language "auto", no detection."""
    body = _final_stt(tmp_path, ("openai", "whisper-remote-1", None), clips=1, request=REMOTE)
    assert body.get("language") == "auto"
    assert "language_detected" not in body


# --- S size and checks (5) ----------------------------------------------------------------


def test_GS09B_S_01_size_bound_is_not_met_by_dropping_sources(tmp_path: Path) -> None:
    """GS09B-S-01: under 16 MiB without segment_sources, over it with them: closed
    CONTENT_REVISION_TOO_LARGE, no revision, no publication without the field."""
    clip = "c" * 64
    coverage = {
        "schema_version": 1,
        "planned": ["u1"],
        "completed": ["u1"],
        "failed": [],
        "source_ranges": [{"clip": clip, "track_id": "mic", "offset_ms": 0}],
    }
    small = [(f"q{index:03}", index, "y") for index in range(400)]

    def segment_dicts(texts: list[str]) -> list[dict[str, Any]]:
        items = small + [(f"p{index:02}", 400 + index, text) for index, text in enumerate(texts)]
        return [
            {
                "segment_id": segment_id,
                "start_ms": start,
                "end_ms": start,
                "text": text,
                "speaker": None,
                "provenance": "audio",
                "track_id": "mic",
                "timing_quality": "model",
            }
            for segment_id, start, text in items
        ]

    # A hand mirror of the stored body sizes the padding 8 KiB under the bound; the control
    # publication below proves the premise on the real stored bytes.
    mirror = {
        "schema_version": 1,
        "revision_id": "0" * 32,
        "session_id": S,
        "kind": "corrected",
        "segments": segment_dicts([""] * 17),
        "parent_revision_id": None,
        "complete": True,
        "coverage": {**coverage, "missing": []},
        "audio_revision_id": None,
    }
    padding = LIMIT - 8192 - len(_hand_encode(mirror).encode("utf-8"))
    texts = ["x" * (padding // 17 + (padding % 17 if index == 0 else 0)) for index in range(17)]
    segments = [
        Segment(item["segment_id"], item["start_ms"], item["end_ms"], item["text"], track_id="mic")
        for item in segment_dicts(texts)
    ]
    sources = {item.segment_id: [clip] for item in segments}
    added = len(b',"segment_sources":') + len(_hand_encode(sources).encode("utf-8"))
    with _store(tmp_path) as w:
        assert _count(w.library, S) == 0
        with pytest.raises(ValidationError) as caught:
            w.content.publish_transcript(
                w.jobs, w.attempt(), S, segments, coverage=coverage, segment_sources=sources
            )
        assert caught.value.args == ("CONTENT_REVISION_TOO_LARGE",)
        assert _count(w.library, S) == 0  # nothing added, no publication without the field
        control = w.content.publish_transcript(w.jobs, w.attempt(), S, segments, coverage=coverage)
        rows = _rows(w.library, S)
        assert [row[0] for row in rows] == [control]
        stored = len(rows[0][2].encode("utf-8"))
        assert stored < LIMIT < stored + added


def test_GS09B_S_02_model_label_length_bound(tmp_path: Path) -> None:
    """GS09B-S-02: a remote DTO model of 128 characters is kept; 129 drops model_label
    only, provider_id kept, published."""
    kept = _final_stt(tmp_path / "128", ("openai", "w" * 128, None), clips=1, request=REMOTE)
    assert kept.get("producer") == {"provider_id": "openai", "model_label": "w" * 128}
    dropped = _final_stt(tmp_path / "129", ("openai", "w" * 129, None), clips=1, request=REMOTE)
    assert dropped.get("producer") == {"provider_id": "openai"}


def test_GS09B_S_03_model_label_outside_rule_drops_label_only(tmp_path: Path) -> None:
    """GS09B-S-03: (a) a space, Hangul or a backslash (b) "https://host/m", "/home/u/m"
    (SD-3), and (addendum A-9) "C:/Users/u/m", "C:models", "../secret/x", "sk-…",
    "AIza…", and (addendum A-13) "file:/home/u/m", "models/C:/Users/u": model_label absent,
    provider_id kept, published. "library/qwen2.5:7b" stays."""
    models = (
        "whisper remote",
        "위스퍼-원격",
        "whisper\\remote",
        "https://host/m",
        "/home/u/m",
        "C:/Users/u/m",
        "C:models",
        "../secret/x",
        "sk-test-0123456789",
        "AIzaSyFakeKey0123",
        "file:/home/u/m",  # A-13
        "models/C:/Users/u",  # A-13
    )
    with _ai(tmp_path, clips=1) as (library, _, service, session):
        for index, model in enumerate(models):
            job = _transcribe(
                service,
                session,
                _STT(("openai", model, None)),
                request=REMOTE,
                nonce=f"s03-{index}",
            )
            assert job.state.value == "SUCCEEDED", model
            assert _body(library, job.result_ref).get("producer") == {"provider_id": "openai"}
        kept = _transcribe(
            service,
            session,
            _STT(("openai", "library/qwen2.5:7b", None)),
            request=REMOTE,
            nonce="s03-kept",
        )
        assert _body(library, kept.result_ref).get("producer") == {
            "provider_id": "openai",
            "model_label": "library/qwen2.5:7b",
        }


def test_GS09B_S_04_one_field_outside_rule_drops_that_field_only(tmp_path: Path) -> None:
    """GS09B-S-04: store publication with one field outside its rule at a time: (a) language
    "ko_KR!" (b) detection "k" (c) confidence "high" (d) segment_sources with an unknown
    segment ID / a clip outside coverage / source ranges without clip (SD-4)."""
    segments = [
        Segment("a", 0, 10, "one", track_id="mic"),
        Segment("b", 20, 30, "two", track_id="mic"),
    ]
    with_clip = [{"clip": "u1", "track_id": "mic", "offset_ms": 0}]
    without_clip = [{"track_id": "mic", "offset_ms": 0}]
    good: dict[str, Any] = {
        "producer": {"provider_id": "faster_whisper", "model_label": "0123456789ab"},
        "language": "auto",
        "language_detected": "ko",
        "confidence_availability": "none",
        "segment_sources": {"a": ["u1"], "b": ["u1"]},
    }
    cases = (
        ("language", {"language": "ko_KR!"}, with_clip),
        ("language_detected", {"language_detected": "k"}, with_clip),
        ("confidence_availability", {"confidence_availability": "high"}, with_clip),
        ("segment_sources", {"segment_sources": {"a": ["u1"], "zz": ["u1"]}}, with_clip),
        ("segment_sources", {"segment_sources": {"a": ["u1"], "b": ["u9"]}}, with_clip),
        ("segment_sources", {}, without_clip),
    )
    with _store(tmp_path) as w:
        for field, override, ranges in cases:
            coverage = {
                "schema_version": 1,
                "planned": ["u1"],
                "completed": ["u1"],
                "failed": [],
                "source_ranges": ranges,
            }
            revision = w.content.publish_transcript(
                w.jobs, w.attempt(), S, segments, coverage=coverage, **{**good, **override}
            )
            expected = {key: value for key, value in good.items() if key != field}
            assert _new(_body(w.library, revision)) == expected, (field, override)
        assert _count(w.library, S) == len(cases)


def test_GS09B_S_05_job_path_rejects_malformed_language(tmp_path: Path) -> None:
    """GS09B-S-05: job path, request language "ko_KR!": LANGUAGE_UNSUPPORTED before any
    provider call, the attempt FAILED, no content revision in the session (R4-01)."""
    with _ai(tmp_path, clips=1) as (library, _, service, session):
        provider = _STT(("faster_whisper", "m-local", None))
        job = _transcribe(service, session, provider, language="ko_KR!")
        # The job-level state of the CAPABILITY group is the existing catalog's
        # (jobs/failures.py: BLOCK_REASONS); the attempt is FAILED.
        assert (job.state.value, job.error_code, job.blocked_reason) == (
            "BLOCKED",
            "LANGUAGE_UNSUPPORTED",
            "CAPABILITY",
        )
        with closing(_read_only(library)) as db:
            attempts = db.execute(
                "SELECT state,error_code FROM attempts WHERE job_id=?", (job.job_id,)
            ).fetchall()
        assert attempts == [("FAILED", "LANGUAGE_UNSUPPORTED")]
        assert provider.calls == 0
        assert _count(library, session) == 0


# --- C compatibility (C-01, C-02, C-04; C-03 is in the inheritance file) -----------------


def test_GS09B_C_01_old_bodies_read_unchanged(tmp_path: Path) -> None:
    """GS09B-C-01: old bodies (kind present / absent): transcript(), list_revisions() and the
    srt export are today's hand values and grow no new field."""
    segments = [
        {
            "segment_id": "a",
            "start_ms": 0,
            "end_ms": 10,
            "text": "one",
            "speaker": None,
            "provenance": "audio",
            "track_id": "mic",
            "timing_quality": "model",
        },
        {
            "segment_id": "b",
            "start_ms": 20,
            "end_ms": 1500,
            "text": "two",
            "speaker": None,
            "provenance": "audio",
            "track_id": "mic",
            "timing_quality": "model",
        },
    ]
    coverage = {
        "schema_version": 1,
        "planned": ["a", "b"],
        "completed": ["a", "b"],
        "failed": [],
        "missing": [],
    }
    with_kind = {
        "schema_version": 1,
        "revision_id": "old-with-kind",
        "session_id": S,
        "kind": "corrected",
        "segments": segments,
        "parent_revision_id": None,
        "complete": True,
        "coverage": coverage,
        "audio_revision_id": None,
    }
    without_kind = {key: value for key, value in with_kind.items() if key != "kind"}
    without_kind["revision_id"] = "old-without-kind"
    srt = "1\n00:00:00,000 --> 00:00:00,010\none\n\n2\n00:00:00,020 --> 00:00:01,500\ntwo\n"
    with _store(tmp_path) as w:
        hashes = {}
        with closing(sqlite3.connect(w.library.db_path)) as db:
            for body in (with_kind, without_kind):
                encoded = _hand_encode(body)
                hashes[body["revision_id"]] = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
                db.execute(
                    "INSERT INTO content_revisions VALUES(?,?,?,?,?)",
                    (body["revision_id"], S, "transcript", encoded, hashes[body["revision_id"]]),
                )
                db.execute(
                    "INSERT INTO content_events(session_id,revision_id,revision_type,selected) "
                    "VALUES(?,?,?,0)",
                    (S, body["revision_id"], "transcript"),
                )
            db.commit()
        expected = {
            "old-with-kind": {
                **with_kind,
                "revision_type": "transcript",
                "content_hash": hashes["old-with-kind"],
            },
            "old-without-kind": {
                **without_kind,
                "revision_type": "transcript",
                "kind": "transcript",
                "content_hash": hashes["old-without-kind"],
            },
        }
        for revision, value in expected.items():
            read = w.content.transcript(revision)
            assert read == value
            assert _new(read) == {}
            assert w.content.export_transcript(revision, "srt") == srt
        listed = w.content.list_revisions(S)
        assert listed == [
            {**expected["old-with-kind"], "selected": False},
            {**expected["old-without-kind"], "selected": False},
        ]
        assert [_new(item) for item in listed] == [{}, {}]


def test_GS09B_C_02_new_fields_read_back_as_stored(tmp_path: Path) -> None:
    """GS09B-C-02: a body with all six new fields (job publication) and its edit:
    transcript(), active_transcript() and list_revisions() return the fields as stored."""
    segments = [
        Segment("a", 0, 10, "one", track_id="mic"),
        Segment("b", 20, 30, "two", track_id="mic"),
    ]
    coverage = {
        "schema_version": 1,
        "planned": ["u1"],
        "completed": ["u1"],
        "failed": [],
        "source_ranges": [{"clip": "u1", "track_id": "mic", "offset_ms": 0}],
    }
    published = {
        "producer": {"provider_id": "faster_whisper", "model_label": "0123456789ab"},
        "language": "auto",
        "language_detected": "ko",
        "confidence_availability": "none",
        "segment_sources": {"a": ["u1"], "b": ["u1"]},
        "edited_segment_id": "a",
    }
    edit = {
        "language": "auto",
        "language_detected": "ko",
        "confidence_availability": "none",
        "segment_sources": {"a": ["u1"]},
        "edited_segment_id": "b",
    }
    with _store(tmp_path) as w:
        first = w.content.publish_transcript(
            w.jobs, w.attempt(), S, segments, coverage=coverage, **published
        )
        edited = w.content.edit_segment(S, first, "b", "changed", expected_active=first)
        assert _new(_body(w.library, first)) == published
        assert _new(_body(w.library, edited)) == edit
        assert _new(w.content.transcript(first)) == published
        assert _new(w.content.transcript(edited)) == edit
        active = w.content.active_transcript(S)
        assert active is not None and active["revision_id"] == edited
        assert _new(active) == edit
        listed = {item["revision_id"]: _new(item) for item in w.content.list_revisions(S)}
        assert listed == {first: published, edited: edit}


def test_GS09B_C_04_new_bodies_keep_schema_and_segment_keys(tmp_path: Path) -> None:
    """GS09B-C-04: new bodies (STT partials, final, edit): schema_version 1 and each
    segment dict has the hand 8 Segment keys."""
    with _ai(tmp_path) as (library, content, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "m-local", "ko")))
        assert job.state.value == "SUCCEEDED"
        final = content.transcript(job.result_ref)
        content.edit_segment(
            session,
            job.result_ref,
            final["segments"][0]["segment_id"],
            "changed",
            expected_active=job.result_ref,
        )
        bodies = _bodies(library, session)
        assert len(bodies) == 4
        for body in bodies:
            assert body["schema_version"] == 1
            assert body["segments"]
            assert [set(item) for item in body["segments"]] == [SEGMENT_KEYS] * len(
                body["segments"]
            )


# --- J job_progress (6) -------------------------------------------------------------------


def test_GS09B_J_01_running_job_reports_live_progress(tmp_path: Path) -> None:
    """GS09B-J-01: two clips; the double waits at the second clip after the first partial
    publication and progress event -> live 1/2 clips, revision_id None."""
    with _ai(tmp_path) as (library, _, service, session):
        provider = _STT(("faster_whisper", "m-local", None), gate=2)
        try:
            job_id = service.transcribe(
                session, provider, config_key="gs09b-stt", resource_request=LOCAL
            )
            assert provider.entered.wait(10)
            progress = service.job_progress(job_id)
        finally:
            provider.release.set()
        assert progress == {
            "job_id": job_id,
            "source": "live",
            "completed": 1,
            "total": 2,
            "unit": "clips",
            "revision_id": None,
        }
        assert _settled(service, job_id).state.value == "SUCCEEDED"
        _assert_no_secret(tmp_path, library, progress)


def test_GS09B_J_02_restart_reads_the_last_checkpoint(tmp_path: Path) -> None:
    """GS09B-J-02: two checkpoints and no final result (cancelled before the third clip);
    a new AIService reports the last checkpoint, not the first."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session = _record(library, 3)
        service = AIService(library, content)
        provider = _STT(("faster_whisper", "m-local", None), gate=3)
        try:
            try:
                job_id = service.transcribe(
                    session, provider, config_key="gs09b-stt", resource_request=LOCAL
                )
                assert provider.entered.wait(10)
                service.cancel_session(session)
            finally:
                provider.release.set()
            assert _settled(service, job_id).state.value == "CANCELLED"
        finally:
            service.close()
        bodies = _bodies(library, session)
        assert [
            (body["complete"], len(body["coverage"]["completed"]), len(body["coverage"]["planned"]))
            for body in bodies
        ] == [(False, 1, 3), (False, 2, 3)]
        fresh = AIService(library, content)
        try:
            assert fresh.progress() == {}
            progress = fresh.job_progress(job_id)
        finally:
            fresh.close()
        assert progress == {
            "job_id": job_id,
            "source": "checkpoint",
            "completed": 2,
            "total": 3,
            "unit": "clips",
            "revision_id": bodies[-1]["revision_id"],
        }
        _assert_no_secret(tmp_path, library, progress)


def test_GS09B_J_03_no_record_and_diarization_are_none(tmp_path: Path) -> None:
    """GS09B-J-03: (a) a job stopped before any publication (b) a SUCCEEDED diarization
    job (c) a QUEUED job holding a stale in-memory event (addendum A-10): source "none",
    the rest None (SD-6)."""
    with _ai(tmp_path / "a", clips=1) as (library, _, service, session):
        provider = _STT(("faster_whisper", "m-local", None), gate=1)
        try:
            job_id = service.transcribe(
                session, provider, config_key="gs09b-stt", resource_request=LOCAL
            )
            assert provider.entered.wait(10)
            service.cancel_session(session)
        finally:
            provider.release.set()
        assert _settled(service, job_id).state.value == "CANCELLED"
        assert _count(library, session) == 0
        stopped = service.job_progress(job_id)
        assert stopped == {
            "job_id": job_id,
            "source": "none",
            "completed": None,
            "total": None,
            "unit": None,
            "revision_id": None,
        }
        _assert_no_secret(tmp_path, library, stopped)
    with _ai(tmp_path / "b", clips=0) as (library, content, service, session):
        job = service.jobs.create("diarization", uuid4().hex)
        service.jobs.bind_session(job.job_id, session)
        attempt = service.jobs.claim(job.job_id, "gs09b")
        revision = content.publish_transcript(
            service.jobs,
            attempt,
            session,
            [Segment("a", 0, 10, "one", speaker="S1", track_id="mic")],
        )
        record = service.jobs.get(job.job_id)
        assert (record.state.value, record.result_ref) == ("SUCCEEDED", revision)
        diarized = service.job_progress(job.job_id)
        assert diarized == {
            "job_id": job.job_id,
            "source": "none",
            "completed": None,
            "total": None,
            "unit": None,
            "revision_id": None,
        }
        _assert_no_secret(tmp_path, library, diarized)
    with _ai(tmp_path / "c", clips=1) as (library, _, service, session):
        queued = service.jobs.create("transcription", uuid4().hex)
        service._observe(queued.job_id, ProgressEvent("clips", 1, 2, "clips"))  # stale
        assert service.jobs.get(queued.job_id).state.value == "QUEUED"
        assert service.job_progress(queued.job_id) == {
            "job_id": queued.job_id,
            "source": "none",
            "completed": None,
            "total": None,
            "unit": None,
            "revision_id": None,
        }


def test_GS09B_J_04_succeeded_jobs_report_their_final_record(tmp_path: Path) -> None:
    """GS09B-J-04: (a) a SUCCEEDED STT job whose last live event remains -> checkpoint of
    the final revision, clips, revision_id = result_ref (b) a SUCCEEDED summary -> spans."""
    with _ai(tmp_path / "a") as (library, _, service, session):
        job = _transcribe(service, session, _STT(("faster_whisper", "m-local", None)))
        assert job.state.value == "SUCCEEDED"
        assert service.progress()[job.job_id] == ProgressEvent("clips", 2, 2, "clips")
        stt = service.job_progress(job.job_id)
        assert stt == {
            "job_id": job.job_id,
            "source": "checkpoint",
            "completed": 2,
            "total": 2,
            "unit": "clips",
            "revision_id": job.result_ref,
        }
        _assert_no_secret(tmp_path, library, stt)
    with _ai(tmp_path / "b", clips=0) as (library, content, service, session):
        content.create_transcript(
            session,
            [
                Segment("t1", 0, 10, "one", track_id="mic"),
                Segment("t2", 20, 30, "two", track_id="mic"),
            ],
        )
        job = _summarize(service, session, _Summary("anthropic", "claude-sum-1"), SUMMARY_REMOTE)
        assert job.state.value == "SUCCEEDED"
        summary = service.job_progress(job.job_id)
        assert summary == {
            "job_id": job.job_id,
            "source": "checkpoint",
            "completed": 2,
            "total": 2,
            "unit": "spans",
            "revision_id": job.result_ref,
        }
        _assert_no_secret(tmp_path, library, summary)


def test_GS09B_J_05_provider_progress_is_not_mixed_with_storage(tmp_path: Path) -> None:
    """GS09B-J-05: running job; the provider reports ProgressEvent("decode", 7, 10,
    "seconds") while the stored checkpoint is 1/2 clips -> live 7/10 seconds."""
    with _ai(tmp_path) as (library, _, service, session):
        provider = _STT(("faster_whisper", "m-local", None), gate=2, progress=True)
        try:
            job_id = service.transcribe(
                session, provider, config_key="gs09b-stt", resource_request=LOCAL
            )
            assert provider.entered.wait(10)
            stored = _bodies(library, session)
            progress = service.job_progress(job_id)
        finally:
            provider.release.set()
        assert [
            (len(body["coverage"]["completed"]), len(body["coverage"]["planned"]))
            for body in stored
        ] == [(1, 2)]
        assert progress == {
            "job_id": job_id,
            "source": "live",
            "completed": 7,
            "total": 10,
            "unit": "seconds",
            "revision_id": None,
        }
        assert _settled(service, job_id).state.value == "SUCCEEDED"
        _assert_no_secret(tmp_path, library, progress)


def test_GS09B_J_06_job_read_failure_is_closed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """GS09B-J-06: no in-memory event; one jobs link query raises sqlite3.DatabaseError
    (not 'no such table') -> ValidationError("JOB_ORIGIN_UNAVAILABLE"), no "none" result."""
    with _ai(tmp_path, clips=0) as (library, content, service, session):
        job = service.jobs.create("transcription", uuid4().hex)
        service.jobs.bind_session(job.job_id, session)
        attempt = service.jobs.claim(job.job_id, "gs09b")
        partial = content.publish_transcript(
            service.jobs,
            attempt,
            session,
            [Segment("a", 0, 10, "one", track_id="mic")],
            complete=False,
            coverage={
                "schema_version": 1,
                "planned": ["u1", "u2"],
                "completed": ["u1"],
                "failed": [],
            },
        )
        assert service.jobs.get(job.job_id).state.value == "RUNNING"
        assert service.progress() == {}
        before = service.job_progress(job.job_id)
        assert before == {
            "job_id": job.job_id,
            "source": "checkpoint",
            "completed": 1,
            "total": 2,
            "unit": "clips",
            "revision_id": partial,
        }
        _assert_no_secret(tmp_path, library, before)
        real = jobs_module._origin_rows
        hits: list[str] = []

        def failing(connection: Any, sql: str, parameters: Any) -> Any:
            if "job_checkpoints" in sql or "attempts" in sql:
                hits.append(sql)
                raise sqlite3.DatabaseError("database disk image is malformed")
            return real(connection, sql, parameters)

        monkeypatch.setattr(jobs_module, "_origin_rows", failing)
        results: list[Any] = []
        with pytest.raises(ValidationError) as caught:
            results.append(service.job_progress(job.job_id))
        assert caught.value.args == ("JOB_ORIGIN_UNAVAILABLE",)
        assert results == [] and hits
