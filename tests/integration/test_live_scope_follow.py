"""DEF-G13B-LIVESEL (B2): a live result replaces only the selection its own live job made.

Rows of build/def-g13b-livesel/impl/case-space.md section 4 with addenda A-1/A-2 (R-04).
No device, model or network: a fake STT provider; a scope is a ``config_key`` string.
Every row also checks that sealed original PCM is unchanged and no revision disappears.
"""

from __future__ import annotations

import hashlib
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager, suppress
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from uuid import uuid4

import pytest

from recoryn.app.ai import AIService
from recoryn.app.recording import RecordingService
from recoryn.content import ContentStore
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.providers import STTResult, TranscriptSegment
from recoryn.storage import Library
from tests.integration.test_ai_independent import _finished
from tests.resource_fakes import STT

pytestmark = pytest.mark.integration

FMT = AudioFormat(1000, 1)
SPEECH = b"\0\x40" * 1000  # one sealed one-second chunk


class Provider:
    """Fake STT: one segment per clip; an optional barrier or a failed (incomplete) result."""

    def __init__(
        self, model: str, *, gated: bool = False, fail: bool = False, provider_id: str = "fixture"
    ) -> None:
        self.model, self.fail, self.provider_id = model, fail, provider_id
        self.calls: list[int] = []
        self.entered, self.release = threading.Event(), threading.Event()
        if not gated:
            self.release.set()

    def transcribe(self, request, context=None):
        self.calls.append(request.offset_ms)
        self.entered.set()
        assert self.release.wait(5), "test barrier was not released"
        if self.fail:
            return STTResult(self.provider_id, self.model, (), False, error_code="PROVIDER_DOWN")
        segment = TranscriptSegment(
            f"{self.model}-{len(self.calls)}",
            request.offset_ms,
            request.offset_ms + 50,
            self.model,
            track_id=request.track_id,
            timing_quality="clip",
        )
        return STTResult(self.provider_id, self.model, (segment,), True)


def settled(service: AIService, job_id: str) -> str:
    """The job's end state once its worker task has fully returned.

    A job reads SUCCEEDED at its publish, before the task's tail (the live ownership record)
    runs on the single worker; a row that acts as the user waits for that tail first.
    """
    state = _finished(service, job_id).state.value
    deadline = time.monotonic() + 5
    while job_id in service.runner.snapshot()["active"]:
        assert time.monotonic() < deadline, "worker task did not return"
        time.sleep(0.002)
    return state


@dataclass
class Rig:
    library: Library
    store: ContentStore
    recorder: RecordingService
    session: str
    services: list[AIService] = field(default_factory=list)
    stamp: int = 1_000_000_000
    started: bool = False
    originals: dict[str, str] = field(default_factory=dict)
    count: int = 0

    def chunk(self) -> None:
        if self.started:
            self.recorder.resume()
        self.started = True
        block = PCMBlock(
            self.session,
            "mic",
            self.recorder.epochs["mic"],
            0,
            FMT,
            1000,
            SPEECH,
            self.stamp,
            self.stamp,
            device_frame_position=0,
        )
        assert self.recorder.submit(block)
        self.recorder.pause(timeout=60)  # seals the chunk
        self.stamp += 2_000_000_000
        if not self.originals:
            self.originals = self.pcm()

    def service(self) -> AIService:
        service = AIService(self.library, self.store)
        self.services.append(service)
        return service

    def live(self, service: AIService, scope: str, provider: Provider, *, wait: bool = True) -> str:
        job = service.transcribe(
            self.session,
            provider,
            config_key=scope,
            provisional=True,
            resource_request=STT,
            request_nonce=uuid4().hex,
        )
        if wait:
            assert settled(service, job) == "SUCCEEDED"
        return job

    def state(self) -> tuple[str | None, int]:
        value = self.store.selection_state(self.session)
        return value["transcript_id"], value["transcript_version"]

    def select(self, revision_id: str) -> None:
        current = self.store.active_transcript(self.session)
        expected = current["revision_id"] if current else None
        assert self.store.select_transcript(self.session, revision_id, expected_active=expected)

    def head(self, scope: str) -> dict[str, Any]:
        """The newest complete live draft of one scope."""
        for item in reversed(self.store.list_revisions(self.session, "transcript")):
            checkpoint = item.get("coverage", {}).get("checkpoint", {})
            if (
                item["kind"] == "draft"
                and checkpoint.get("stream_scope", {}).get("config_key") == scope
                and checkpoint.get("stream_complete") is True
            ):
                return item
        raise AssertionError(f"no complete {scope} draft")

    def pcm(self) -> dict[str, str]:
        root = self.library.root / "sessions" / self.session / "tracks"
        return {
            path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(root.rglob("audio.pcm"))
        }

    def invariants(self) -> None:
        now = self.pcm()
        assert {key: now.get(key) for key in self.originals} == self.originals
        count = len(self.store.list_revisions(self.session, "transcript"))
        assert count >= self.count
        self.count = count


@contextmanager
def rig(tmp_path: Path) -> Iterator[Rig]:
    with Library(tmp_path / "library") as library, ContentStore(library) as store:
        recorder = RecordingService(library, {"mic": FMT}, chunk_frames=1000)
        recorder.start()
        value = Rig(library, store, recorder, recorder.session_id)
        try:
            yield value
            value.invariants()
        finally:
            for service in value.services:
                service.close()
            # A failed row still ends the capture, so its library closes (no hang).
            with suppress(Exception):
                recorder.stop(timeout=60)


def test_l00_a_new_service_keeps_the_old_rule(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        first = r.service()
        r.chunk()
        r.live(first, "A", Provider("a"))
        a1 = r.head("A")["revision_id"]
        assert r.state() == (a1, 1)
        first.close()
        r.services.remove(first)
        second = r.service()
        r.chunk()
        r.live(second, "B", Provider("b"))
        assert r.head("B")["revision_id"] != a1
        assert r.state() == (a1, 1)


def test_l01_own_live_selection_follows_the_new_scope(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a, b = r.service(), Provider("a"), Provider("b")
        r.chunk()
        r.live(service, "A", a)
        r.chunk()
        r.live(service, "B", b)
        b1 = r.head("B")
        assert r.state() == (b1["revision_id"], 2)
        assert (len(a.calls), len(b.calls)) == (1, 2)  # the new scope starts from scratch


def test_l02_the_followed_chain_continues(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, b = r.service(), Provider("b")
        r.chunk()
        r.live(service, "A", Provider("a"))
        r.chunk()
        r.live(service, "B", b)
        b1 = r.head("B")["revision_id"]
        r.chunk()
        r.live(service, "B", b)
        b2 = r.head("B")
        assert b2["parent_revision_id"] == b1
        assert r.state() == (b2["revision_id"], 3)
        assert len(b.calls) == 3


def test_l03_each_scope_change_follows(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, c = r.service(), Provider("c")
        r.chunk()
        r.live(service, "A", Provider("a"))
        r.chunk()
        r.live(service, "B", Provider("b"))
        assert r.state() == (r.head("B")["revision_id"], 2)
        r.chunk()
        r.live(service, "C", c)
        assert r.state() == (r.head("C")["revision_id"], 3)
        assert len(c.calls) == 3


def test_l04_back_to_an_earlier_scope_resumes_its_chain(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "B", Provider("b"))
        r.chunk()
        r.live(service, "A", a)
        a2 = r.head("A")
        assert a2["parent_revision_id"] == a1
        assert r.state() == (a2["revision_id"], 3)
        assert len(a.calls) == 3  # 1 + the two chunks sealed while B ran


def test_s01_a_user_selected_older_draft_is_kept(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "A", a)
        r.select(a1)
        assert r.state() == (a1, 3)
        r.chunk()
        r.live(service, "B", Provider("b"))
        assert r.state() == (a1, 3)


def test_s02_an_edit_is_never_replaced(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))
        a1 = r.head("A")
        edited = r.store.edit_segment(
            r.session,
            a1["revision_id"],
            a1["segments"][0]["segment_id"],
            "user edit",
            expected_active=a1["revision_id"],
        )
        r.select(edited)
        r.chunk()
        r.live(service, "B", Provider("b"))
        assert r.state() == (edited, 2)


def test_s03_reselecting_the_old_result_is_respected(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, b = r.service(), Provider("b")
        r.chunk()
        r.live(service, "A", Provider("a"))
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "B", b)
        r.select(a1)
        assert r.state() == (a1, 3)
        r.chunk()
        r.live(service, "B", b)
        assert r.state() == (a1, 3)
        assert len(b.calls) == 3


def test_s04_away_and_back_is_a_user_choice(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "A", a)
        a2 = r.head("A")["revision_id"]
        r.select(a1)
        r.select(a2)
        assert r.state() == (a2, 4)
        r.chunk()
        r.live(service, "B", Provider("b"))
        assert r.state() == (a2, 4)


def test_s05_a_user_selected_candidate_chain_continues(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        first = r.service()
        r.chunk()
        r.live(first, "A", Provider("a"))
        a1 = r.head("A")["revision_id"]
        first.close()
        r.services.remove(first)
        second, b = r.service(), Provider("b")
        r.chunk()
        r.live(second, "B", b)
        b1 = r.head("B")["revision_id"]
        assert r.state() == (a1, 1)
        r.select(b1)
        r.chunk()
        r.live(second, "B", b)
        b2 = r.head("B")
        assert b2["parent_revision_id"] == b1
        assert r.state() == (b2["revision_id"], 3)


def test_s06_a_user_selected_live_candidate_is_not_replaced(tmp_path: Path) -> None:
    """A-5 (pB PB-S06): a live candidate the user picks later is a user choice, not ownership."""
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "A", a)
        r.select(a1)  # back to an older draft: B below is not owned, so a candidate
        assert r.state() == (a1, 3)
        r.chunk()
        r.live(service, "B", Provider("b"))
        b1 = r.head("B")["revision_id"]
        assert r.state() == (a1, 3)
        r.select(b1)  # the user picks the candidate; the version is the B job's v + 1
        assert r.state() == (b1, 4)
        r.chunk()
        r.live(service, "C", Provider("c"))
        assert r.head("C")["revision_id"] != b1
        assert r.state() == (b1, 4)


def test_s07_after_a_restart_a_user_selected_candidate_is_not_replaced(tmp_path: Path) -> None:
    """A-5 (pB PB-S06b): the S-05 shape followed by a scope change."""
    with rig(tmp_path) as r:
        first = r.service()
        r.chunk()
        r.live(first, "A", Provider("a"))
        a1 = r.head("A")["revision_id"]
        first.close()
        r.services.remove(first)
        second = r.service()
        r.chunk()
        r.live(second, "B", Provider("b"))
        b1 = r.head("B")["revision_id"]
        assert r.state() == (a1, 1)
        r.select(b1)
        assert r.state() == (b1, 2)
        r.chunk()
        r.live(second, "C", Provider("c"))
        assert r.state() == (b1, 2)


def test_r01_a_selection_during_the_job_wins(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "A", a)
        r.chunk()
        b = Provider("b", gated=True)
        job = r.live(service, "B", b, wait=False)
        assert b.entered.wait(5)
        r.select(a1)
        b.release.set()
        assert settled(service, job) == "SUCCEEDED"
        assert r.state() == (a1, 3)
        r.chunk()
        r.live(service, "B", b)
        assert r.state() == (a1, 3)


def test_r02_an_edit_during_the_job_wins(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))
        a1 = r.head("A")
        r.chunk()
        b = Provider("b", gated=True)
        job = r.live(service, "B", b, wait=False)
        assert b.entered.wait(5)
        edited = r.store.edit_segment(
            r.session,
            a1["revision_id"],
            a1["segments"][0]["segment_id"],
            "user edit",
            expected_active=a1["revision_id"],
        )
        r.select(edited)
        b.release.set()
        assert settled(service, job) == "SUCCEEDED"
        assert r.state() == (edited, 2)


def test_r03_a_failed_job_keeps_the_selection_and_a_retry_follows(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))
        a1 = r.head("A")["revision_id"]
        r.chunk()
        job = r.live(service, "B", Provider("b", fail=True), wait=False)
        assert settled(service, job) == "FAILED"
        assert r.state() == (a1, 1)
        r.chunk()  # recording continues after an AI failure
        r.live(service, "B", Provider("b"))
        assert r.state() == (r.head("B")["revision_id"], 2)


def test_r04_a_move_between_publish_and_record_is_not_ownership(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        original = r.store.publish_transcript

        def publish(*args, **kwargs):
            revision = original(*args, **kwargs)
            if kwargs.get("complete") is True:
                r.select(a1)  # away and back before the service reads the selection
                r.select(revision)
            return revision

        r.store.publish_transcript = publish  # type: ignore[method-assign]
        r.chunk()
        r.live(service, "A", a)
        del r.store.publish_transcript
        a2 = r.head("A")["revision_id"]
        assert r.state() == (a2, 4)
        r.chunk()
        r.live(service, "B", Provider("b"))
        assert r.state() == (a2, 4)


def test_p01_ownership_is_per_session(tmp_path: Path) -> None:
    with Library(tmp_path / "library") as library, ContentStore(library) as store:
        service = AIService(library, store)
        try:
            rigs: list[Rig] = []
            for stamp in (1_000_000_000, 9_000_000_000):
                recorder = RecordingService(library, {"mic": FMT}, chunk_frames=1000)
                recorder.start()
                one = Rig(library, store, recorder, recorder.session_id, stamp=stamp)
                one.chunk()
                one.live(service, "A", Provider("a"))
                rigs.append(one)
                if len(rigs) == 1:
                    recorder.stop(timeout=60)
            x, y = rigs
            ax1, ay1 = x.head("A")["revision_id"], y.head("A")["revision_id"]
            x.live(service, "B", Provider("b"))
            assert x.state() == (x.head("B")["revision_id"], 2)
            assert y.state() == (ay1, 1)
            y.chunk()
            y.live(service, "B", Provider("b"))
            assert y.state() == (y.head("B")["revision_id"], 2)
            assert ax1 != ay1
            x.invariants()
            y.invariants()
        finally:
            service.close()
            for one in rigs:
                with suppress(Exception):
                    one.recorder.stop(timeout=60)


def test_f01_the_final_transcription_after_stop_is_unchanged(tmp_path: Path) -> None:
    with rig(tmp_path) as r:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))
        r.chunk()
        r.live(service, "B", Provider("b"))
        r.recorder.stop(timeout=60)
        job = service.transcribe(
            r.session, Provider("final"), config_key="final", resource_request=STT
        )
        assert settled(service, job) == "SUCCEEDED"
        active = r.store.active_transcript(r.session)
        assert active["kind"] == "corrected"
        assert r.state() == (active["revision_id"], 3)


def test_declared_service_denominator() -> None:
    names = [name for name in globals() if name.startswith("test_") and name[5] in "lsrpf"]
    assert len(names) == 18  # L 5, S 7, R 4, P 1, F 1 (A-1 added R-04, A-5 added S-06/S-07)
