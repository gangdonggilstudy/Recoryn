"""GS-P09b Q rows: the JSON export allowlist projection and the four-step re-encode.

Sealed case space build/gs-p09b/case-space.md section 4 (Q-01..Q-10), sections 2.5, 5, 6.
Expected values are hand literals: the 11 export keys, the six new key names, the canary
strings, the srt/vtt/txt bytes and the GS-P03a TF dict (copied by hand, not imported). Old
bodies and the Q-09 body are raw INSERTs encoded with hand-written arguments and hashed
with hashlib. Nothing imports _encode, _key or the store's serialisation for an expectation.

Q-01..Q-04 and Q-08 are absence observations (seal section 5): their revisions come from
paths that exist on BASE (AIService, edit_segment, the MainWindow diarization closure), so
the new fields exist only on the candidate and the rows pass on BASE; their sensitivity is
the MQ-1..MQ-3 mutants. Real SQLite and temporary files; no device, model or network.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import time
from collections.abc import Callable, Iterator
from contextlib import closing, contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.ai import AIService
from recoryn.app.recording import RecordingService
from recoryn.content import ContentStore, Segment
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.jobs import JobRecord
from recoryn.models import ResourceRequest
from recoryn.providers import STTResult, TranscriptSegment
from recoryn.storage import Library

pytestmark = pytest.mark.integration

# Oracle (1): the exported top-level key set, written by hand (seal section 2.5).
EXPORT_KEYS = {
    "audio_revision_id",
    "complete",
    "content_hash",
    "coverage",
    "kind",
    "parent_revision_id",
    "revision_id",
    "revision_type",
    "schema_version",
    "segments",
    "session_id",
}
# Oracle (2): the six new body key names; checked at the top level only.
NEW_KEYS = (
    "producer",
    "language",
    "language_detected",
    "confidence_availability",
    "segment_sources",
    "edited_segment_id",
)
LOCAL_CANARY = "LOCALFOLDER-canary"
REMOTE_CANARY = "canary-remote-model-7"  # oracle (3), with the "openai" literal
MODEL_IDENTITY = "0123456789abcdef" * 4
LOCAL = ResourceRequest("stt", "LOCAL_CT2", "CPU_ONLY", model_identity=MODEL_IDENTITY)
REMOTE = ResourceRequest("stt", "REMOTE", "CPU_ONLY")
TWO = (
    ("a", 0, 1234, 'A & B <c> "q"'),
    ("b", 3_599_999, 3_600_001, "둘째\r\n\r\n끝"),
)
TERMINAL = {"SUCCEEDED", "FAILED", "CANCELLED", "BLOCKED"}


class _HandSTT:
    """Hand DTO provider (seal section 6): provider_id, model and language are hand values."""

    def __init__(
        self,
        provider_id: str,
        model: str,
        language: str | None = None,
        segments: tuple[tuple[str, int, int, str], ...] = TWO,
    ) -> None:
        self.provider_id, self.model, self.language = provider_id, model, language
        self.segments = segments

    def transcribe(self, request: Any, context: Any = None) -> STTResult:
        return STTResult(
            self.provider_id,
            self.model,
            tuple(
                TranscriptSegment(sid, start, end, text, track_id=request.track_id)
                for sid, start, end, text in self.segments
            ),
            True,
            language=self.language,
        )


def _record(library: Library) -> str:
    """One finalized mic session (1 s at 8 kHz, a device-correlated clock)."""
    fmt = AudioFormat(8000, 1)
    recording = RecordingService(library, {"mic": fmt}, chunk_frames=8000)
    recording.start()
    assert recording.submit(
        PCMBlock(
            recording.session_id,
            "mic",
            recording.epochs["mic"],
            0,
            fmt,
            8000,
            b"\0\x40" * 8000,
            1_000_000_000,
            2_000_000_000,
            device_frame_position=0,
            clock_quality="DEVICE_CORRELATED",
        )
    )
    recording.stop(timeout=60)
    return recording.session_id


def _finished(service: AIService, job_id: str) -> JobRecord:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        job = service.jobs.get(job_id)
        if job.state.value in TERMINAL:
            return job
        time.sleep(0.005)
    pytest.fail(f"AI completion timeout: {service.jobs.get(job_id).state}")


@dataclass
class _Run:
    library: Library
    content: ContentStore
    service: AIService
    session: str
    revision: str


@contextmanager
def _transcribed(
    tmp_path: Path, provider: _HandSTT, request: ResourceRequest = LOCAL
) -> Iterator[_Run]:
    """A real STT publication through AIService with a hand DTO provider."""
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        session = _record(library)
        service = AIService(library, content)
        try:
            job = service.transcribe(
                session, provider, config_key="gs09b-q", resource_request=request
            )
            done = _finished(service, job)
            assert done.state.value == "SUCCEEDED" and done.result_ref is not None
            yield _Run(library, content, service, session, done.result_ref)
        finally:
            service.close()


def _exported(content: ContentStore, revision_id: str) -> tuple[bytes, dict[str, Any]]:
    text = content.export_transcript(revision_id, "json")
    return text.encode("utf-8"), json.loads(text)


def _assert_projection(value: dict[str, Any]) -> None:
    assert set(value) == EXPORT_KEYS  # oracle (1)
    assert [key for key in NEW_KEYS if key in value] == []  # oracle (2), top level only


def _assert_no_canary(raw: bytes) -> None:
    assert REMOTE_CANARY.encode("utf-8") not in raw  # oracle (3)
    assert b"openai" not in raw.lower()


def _stored_body(library: Library, revision_id: str) -> str:
    """The stored body column, read on a read-only connection."""
    uri = library.db_path.as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        return db.execute(
            "SELECT body FROM content_revisions WHERE revision_id=?", (revision_id,)
        ).fetchone()[0]


def _hand_encode(value: dict[str, Any]) -> str:
    """Section 2.5 step 2 (O-2): the encode arguments are written here by hand."""
    return json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )


def _raw_insert(library: Library, body: dict[str, Any]) -> str:
    """A hand body as a stored transcript row; returns its hashlib sha256."""
    encoded = _hand_encode(body)
    digest = hashlib.sha256(encoded.encode("utf-8")).hexdigest()
    with closing(sqlite3.connect(library.db_path)) as db:
        db.execute(
            "INSERT INTO content_revisions VALUES(?,?,?,?,?)",
            (body["revision_id"], body["session_id"], "transcript", encoded, digest),
        )
        db.execute(
            "INSERT INTO content_events(session_id,revision_id,revision_type,selected) "
            "VALUES(?,?,?,0)",
            (body["session_id"], body["revision_id"], "transcript"),
        )
        db.commit()
    return digest


def _reencode(text: str) -> tuple[str, str]:
    """Section 2.5 steps 1-3: (recomputed sha256, exported content_hash)."""
    value = json.loads(text)
    content_hash = value.pop("content_hash")  # step 1
    value.pop("revision_type")
    encoded = json.dumps(  # step 2, arguments by hand
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest(), content_hash  # step 3


HAND_SEGMENT = {
    "segment_id": "a",
    "start_ms": 0,
    "end_ms": 10,
    "text": "하나",
    "speaker": None,
    "provenance": "audio",
    "track_id": None,
    "timing_quality": "model",
}
# The same segment as canonical JSON text, written by hand (sorted keys, no spaces).
SEGMENT_TEXT = (
    '{"end_ms":10,"provenance":"audio","segment_id":"a","speaker":null,"start_ms":0,'
    '"text":"하나","timing_quality":"model","track_id":null}'
)
COVERAGE_TEXT = '{"completed":["a"],"failed":[],"missing":[],"planned":["a"],"schema_version":1}'


def _old_body(session: str, revision_id: str) -> dict[str, Any]:
    """An old stored body: the nine stored keys, kind present, no new field."""
    return {
        "schema_version": 1,
        "revision_id": revision_id,
        "session_id": session,
        "kind": "corrected",
        "segments": [dict(HAND_SEGMENT)],
        "parent_revision_id": None,
        "complete": True,
        "coverage": {
            "schema_version": 1,
            "planned": ["clip-1"],
            "completed": ["clip-1"],
            "failed": [],
            "missing": [],
            "source_ranges": [{"clip": "clip-1", "track_id": "mic", "offset_ms": 0}],
        },
        "audio_revision_id": None,
    }


def _q09_body(session: str, revision_id: str) -> dict[str, Any]:
    """Q-09: the nine stored keys + the six new fields + an unknown key, kind present."""
    body = _old_body(session, revision_id)
    body.update(
        {
            "producer": {"provider_id": "openai", "model_label": REMOTE_CANARY},
            "language": "auto",
            "language_detected": "ko",
            "confidence_availability": "none",
            "segment_sources": {"a": ["clip-1"]},
            "edited_segment_id": "a",
            "zz_unknown": {"note": "future"},
        }
    )
    return body


def test_GS09B_Q_01_stt_publication(tmp_path: Path) -> None:
    """GS09B-Q-01: a real STT publication exports only the 11 keys, no new key name."""
    provider = _HandSTT("faster_whisper", LOCAL_CANARY, "ko")
    with _transcribed(tmp_path, provider) as run:
        revision = run.content.transcript(run.revision)
        assert (revision["kind"], revision["complete"]) == ("corrected", True)
        _, value = _exported(run.content, run.revision)
        _assert_projection(value)
        assert value["revision_id"] == run.revision


def test_GS09B_Q_02_edit_revision(tmp_path: Path) -> None:
    """GS09B-Q-02: an edit of a two-segment STT revision (one segment left with its
    source, O-7) exports only the 11 keys, no new key name."""
    provider = _HandSTT("faster_whisper", LOCAL_CANARY, "ko")
    with _transcribed(tmp_path, provider) as run:
        source = run.content.transcript(run.revision)
        assert [item["segment_id"] for item in source["segments"]] == ["a", "b"]
        edited = run.content.edit_segment(
            run.session, run.revision, "a", "사용자 편집", expected_active=run.revision
        )
        assert run.content.transcript(edited)["kind"] == "edited"
        _, value = _exported(run.content, edited)
        _assert_projection(value)
        assert value["revision_id"] == edited


def test_GS09B_Q_03_diarization_revision(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """GS09B-Q-03: a diarization revision published by the MainWindow closure (the
    test_selection_version_cas D1 path) from an STT source exports only the 11 keys."""
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication

    from recoryn import diarization
    from recoryn.ui.main import MainWindow
    from tests.integration.test_selection_version_cas import _approved_manifest

    qt = QApplication.instance() or QApplication([])

    class Runtime:
        def __init__(self, config: Any, model_evidence: Any = None) -> None:
            assert model_evidence is not None and model_evidence.valid()  # G-P13
            self.config = config

        def diarize(self, request: Any, context: Any) -> Any:
            return diarization.DiarizationResult(
                (diarization.SpeakerTurn(0, 100, "speaker_independent_0"),),
                True,
                audio_sha256=hashlib.sha256(request.audio_path.read_bytes()).hexdigest(),
                model_manifest_sha256=self.config.manifest_sha256,
                warnings=("ANONYMOUS_ESTIMATE",),
            )

        def close(self) -> None:
            pass

    monkeypatch.setattr(diarization, "LocalDiarizationProcess", Runtime)

    def spin(predicate: Callable[[], bool]) -> None:
        deadline = time.monotonic() + 10
        while not predicate() and time.monotonic() < deadline:
            qt.processEvents()
            time.sleep(0.001)
        assert predicate()

    with Library(tmp_path / "library") as library, ContentStore(library) as store:
        session = _record(library)
        service = AIService(library, store)
        try:
            stt = service.transcribe(
                session,
                _HandSTT("faster_whisper", LOCAL_CANARY, "ko"),
                config_key="gs09b-q03",
                resource_request=LOCAL,
            )
            source = _finished(service, stt)
            assert source.state.value == "SUCCEEDED" and source.result_ref is not None
        finally:
            service.close()
        window = MainWindow(library)
        window.timer.stop()
        bridge = window.ai_bridge

        def diarization_jobs() -> list[JobRecord]:
            if bridge.service is None:
                return []
            listed = bridge.service.jobs.list_for_session(session)
            return [job for job in listed if job.kind == "diarization"]

        try:
            bridge.panel.load(session)
            assert bridge.panel.revision["revision_id"] == source.result_ref
            _approved_manifest(window, tmp_path / "synthetic-model")
            window.diarization_approval.setChecked(True)
            bridge.diarize()
            spin(lambda: not bridge.busy)
            assert diarization_jobs(), bridge.panel.job_status.text()
            spin(lambda: diarization_jobs()[-1].state.value in TERMINAL)
            job = diarization_jobs()[-1]
            assert job.state.value == "SUCCEEDED" and job.result_ref is not None
            revision = store.transcript(job.result_ref)
            assert revision["parent_revision_id"] == source.result_ref
            assert revision["coverage"]["checkpoint"]["diarization"]["complete"] is True
            _, value = _exported(store, job.result_ref)
            _assert_projection(value)
            assert value["revision_id"] == job.result_ref
        finally:
            spin(lambda: not bridge.busy)
            window.close()
            spin(lambda: window._closing)
            window.deleteLater()
            qt.processEvents()


def test_GS09B_Q_04_streaming_revision(tmp_path: Path) -> None:
    """GS09B-Q-04: a realtime transcription draft exports only the 11 keys; the nested
    coverage.checkpoint.stream_scope.language stays as it is."""
    fmt = AudioFormat(8000, 1)
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        recorder = RecordingService(library, {"mic": fmt})
        recorder.start()
        session = recorder.session_id
        service = AIService(library, content)
        try:
            assert recorder.submit(
                PCMBlock(
                    session,
                    "mic",
                    recorder.epochs["mic"],
                    0,
                    fmt,
                    8000,
                    b"\0\x40" * 8000,
                    1_000_000_000,
                    1_000_000_000,
                    device_frame_position=0,
                )
            )
            recorder.pause(timeout=60)
            job = service.transcribe(
                session,
                _HandSTT("faster_whisper", LOCAL_CANARY, "ko", (("live", 0, 500, "실시간"),)),
                config_key="gs09b-q04",
                language="ko",
                provisional=True,
                origin_ns=1_000_000_000,
                resource_request=LOCAL,
            )
            done = _finished(service, job)
            assert done.state.value == "SUCCEEDED" and done.result_ref is not None
            assert content.transcript(done.result_ref)["kind"] == "draft"
            _, value = _exported(content, done.result_ref)
            _assert_projection(value)
            assert value["coverage"]["checkpoint"]["stream_scope"] == {
                "config_key": "gs09b-q04",
                "language": "ko",
                "origin_ns": 1_000_000_000,
            }
            stored = json.loads(_stored_body(library, done.result_ref))
            assert value["coverage"] == stored["coverage"]
        finally:
            recorder.join_writer()
            service.close()


def test_GS09B_Q_05_direct_and_old_bodies_unchanged(tmp_path: Path) -> None:
    """GS09B-Q-05: the json of a create_transcript revision and of old bodies (keys
    missing, kind present; and the kind default of a body without kind) equals today's
    output, byte for byte, as hand literals."""
    session = "q05"
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        library.create_session(session)
        direct = content.create_transcript(session, [Segment("a", 0, 10, "하나")])
        stored = (
            '{"audio_revision_id":null,"complete":true,"coverage":' + COVERAGE_TEXT + ","
            '"kind":"corrected","parent_revision_id":null,"revision_id":"' + direct + '",'
            '"schema_version":1,"segments":[' + SEGMENT_TEXT + '],"session_id":"q05"}'
        )
        assert _stored_body(library, direct) == stored
        digest = hashlib.sha256(stored.encode("utf-8")).hexdigest()
        assert content.export_transcript(direct, "json").encode("utf-8") == (
            '{"audio_revision_id":null,"complete":true,"content_hash":"' + digest + '",'
            '"coverage":' + COVERAGE_TEXT + ',"kind":"corrected","parent_revision_id":null,'
            '"revision_id":"' + direct + '","revision_type":"transcript","schema_version":1,'
            '"segments":[' + SEGMENT_TEXT + '],"session_id":"q05"}'
        ).encode("utf-8")

        partial = {
            "schema_version": 1,
            "revision_id": "q05-old-kind",
            "session_id": session,
            "kind": "corrected",
            "segments": [dict(HAND_SEGMENT)],
        }
        digest = _raw_insert(library, partial)
        assert content.export_transcript("q05-old-kind", "json").encode("utf-8") == (
            '{"content_hash":"' + digest + '","kind":"corrected","revision_id":"q05-old-kind",'
            '"revision_type":"transcript","schema_version":1,"segments":[' + SEGMENT_TEXT + "],"
            '"session_id":"q05"}'
        ).encode("utf-8")

        kindless = {
            "schema_version": 1,
            "revision_id": "q05-old-no-kind",
            "session_id": session,
            "segments": [dict(HAND_SEGMENT)],
        }
        digest = _raw_insert(library, kindless)
        assert content.export_transcript("q05-old-no-kind", "json").encode("utf-8") == (
            '{"content_hash":"' + digest + '","kind":"transcript",'
            '"revision_id":"q05-old-no-kind","revision_type":"transcript","schema_version":1,'
            '"segments":[' + SEGMENT_TEXT + '],"session_id":"q05"}'
        ).encode("utf-8")


def test_GS09B_Q_06_text_formats_unchanged(tmp_path: Path) -> None:
    """GS09B-Q-06: srt, vtt and txt of an STT revision (new fields on the candidate)
    equal hand literals byte for byte."""
    provider = _HandSTT("faster_whisper", LOCAL_CANARY, "ko")
    with _transcribed(tmp_path, provider) as run:
        export = run.content.export_transcript
        assert (
            export(run.revision, "srt").encode("utf-8")
            == (
                '1\n00:00:00,000 --> 00:00:01,234\nA & B <c> "q"\n\n'
                "2\n00:59:59,999 --> 01:00:00,001\n둘째\n끝\n"
            ).encode()
        )
        assert (
            export(run.revision, "vtt").encode("utf-8")
            == (
                "WEBVTT\n\n1\n00:00:00.000 --> 00:00:01.234\nA &amp; B &lt;c&gt; &quot;q&quot;\n\n"
                "2\n00:59:59.999 --> 01:00:00.001\n둘째\n끝\n"
            ).encode()
        )
        assert (
            export(run.revision, "txt").encode("utf-8")
            == ('A & B <c> "q"\n둘째\r\n\r\n끝').encode()
        )


def test_GS09B_Q_07_gsp03a_tf_json_regression(tmp_path: Path) -> None:
    """GS09B-Q-07: the GS-P03a TF json fixture still exports the GS-P03a hand dict (a hand
    copy of tests/ui/test_gsp03a_transcript_export_ui.py json_expected, store level)."""
    session = "gsp03a"
    segments = [
        Segment("s", 0, 1, "한글"),
        Segment("hour", 3_599_999, 3_600_001, "&<tag>\r\n\r\n끝"),
    ]
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        library.create_session(session)
        revision = content.create_transcript(session, segments)
        raw = content.export_transcript(revision, "json").encode("utf-8")
        assert not raw.startswith(b"\xef\xbb\xbf") and not raw.endswith(b"\n")
        loaded = json.loads(raw.decode("utf-8"))
        again = json.dumps(loaded, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
        assert raw == again.encode("utf-8")
        content_hash = loaded.pop("content_hash")
        assert re.fullmatch(r"[0-9a-f]{64}", content_hash)
        assert loaded == {
            "schema_version": 1,
            "revision_id": revision,
            "session_id": session,
            "kind": "corrected",
            "segments": [
                {
                    "segment_id": "s",
                    "start_ms": 0,
                    "end_ms": 1,
                    "text": "한글",
                    "speaker": None,
                    "provenance": "audio",
                    "track_id": None,
                    "timing_quality": "model",
                },
                {
                    "segment_id": "hour",
                    "start_ms": 3599999,
                    "end_ms": 3600001,
                    "text": "&<tag>\r\n\r\n끝",
                    "speaker": None,
                    "provenance": "audio",
                    "track_id": None,
                    "timing_quality": "model",
                },
            ],
            "parent_revision_id": None,
            "complete": True,
            "coverage": {
                "schema_version": 1,
                "planned": ["s", "hour"],
                "completed": ["s", "hour"],
                "failed": [],
                "missing": [],
            },
            "audio_revision_id": None,
            "revision_type": "transcript",
        }


def test_GS09B_Q_08_remote_canary_absent(tmp_path: Path) -> None:
    """GS09B-Q-08: an STT publication whose remote double reports openai and the canary
    model name leaves neither string in any exported format."""
    provider = _HandSTT("openai", REMOTE_CANARY)
    with _transcribed(tmp_path, provider, REMOTE) as run:
        raw, _ = _exported(run.content, run.revision)
        _assert_no_canary(raw)
        for format in ("srt", "vtt", "txt"):
            _assert_no_canary(run.content.export_transcript(run.revision, format).encode("utf-8"))


def test_GS09B_Q_09_hand_body_allowlist(tmp_path: Path) -> None:
    """GS09B-Q-09: a hand body (nine stored keys, the six new fields, zz_unknown, canonical
    encode, kind present, raw INSERT) exports exactly the 11 keys."""
    session = "q09"
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        library.create_session(session)
        _raw_insert(library, _q09_body(session, "q09-new-fields"))
        raw, value = _exported(content, "q09-new-fields")
        _assert_projection(value)
        _assert_no_canary(raw)


def test_GS09B_Q_10_reencode_matches_only_old_bodies(tmp_path: Path) -> None:
    """GS09B-Q-10: the section 2.5 re-encode differs from content_hash for the Q-09 body,
    matches for an old canonical body with kind, and (record) differs for a body without
    kind, as it does today."""
    session = "q10"
    with Library(tmp_path / "library") as library, ContentStore(library) as content:
        library.create_session(session)
        new = _raw_insert(library, _q09_body(session, "q10-new-fields"))
        old = _raw_insert(library, _old_body(session, "q10-old"))
        kindless_body = _old_body(session, "q10-old-no-kind")
        del kindless_body["kind"]
        kindless = _raw_insert(library, kindless_body)

        recomputed, content_hash = _reencode(content.export_transcript("q10-new-fields", "json"))
        assert content_hash == new  # the stored-body identifier
        assert recomputed != content_hash  # step 4: the projection drops stored keys

        recomputed, content_hash = _reencode(content.export_transcript("q10-old", "json"))
        assert content_hash == old
        assert recomputed == content_hash

        recomputed, content_hash = _reencode(content.export_transcript("q10-old-no-kind", "json"))
        assert content_hash == kindless
        assert recomputed != content_hash  # the kind default is added on load (today too)
