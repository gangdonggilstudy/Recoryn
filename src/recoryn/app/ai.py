"""Bounded AI orchestration with immutable partial results and atomic completion."""

from __future__ import annotations

import hashlib
import json
import re
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import asdict, replace
from types import TracebackType
from typing import Any, Literal, Protocol
from uuid import uuid4

from recoryn.app.media import prepare_clips
from recoryn.content import Claim, ContentStore, Segment
from recoryn.domain import SessionState, StateConflict, ValidationError
from recoryn.jobs import AttemptRecord, JobRecord, JobState, JobStore
from recoryn.models import ResourceRequest, ResourceScheduler, plan_static
from recoryn.models.resource_catalog import PROVIDER_BACKENDS
from recoryn.models.resources import NO_SOURCE, ResourceSource, check_facts
from recoryn.providers import (
    ChunkSummary,
    ExecutionContext,
    ProgressEvent,
    ProviderError,
    SegmentSpan,
    STTProvider,
    STTRequest,
    SummaryCheckpoint,
    SummaryClaim,
    SummaryProvider,
    SummaryRequest,
    TranscriptSegment,
)
from recoryn.security.cost import CostRequest
from recoryn.storage import Library
from recoryn.storage._safe import safe_path
from recoryn.storage.chunks import scan_prefix, verify_bundle

# GS-P09b: job_progress units and the facts written into new transcript bodies.
_PROGRESS_UNITS = {
    "transcription": "clips",
    "streaming_transcription": "clips",
    "summarization": "spans",
}
_LIVE = frozenset({JobState.RUNNING, JobState.CANCEL_REQUESTED})  # A-10
_HEX64 = re.compile(r"[0-9a-f]{64}")
_DETECTED = re.compile(r"[A-Za-z-]{2,32}")


def _key(parts: object) -> str:
    return hashlib.sha256(
        json.dumps(parts, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def _coverage(
    planned: list[str], completed: list[str], failed: list[str] | None = None
) -> dict[str, Any]:
    failures = failed or []
    return {
        "schema_version": 1,
        "planned": planned,
        "completed": completed,
        "failed": failures,
        "missing": [item for item in planned if item not in completed and item not in failures],
    }


class _OutcomeGuard:
    """A later local fence error cannot erase an observed unknown remote outcome."""

    def __init__(self) -> None:
        self.known = True

    def __enter__(self) -> _OutcomeGuard:
        return self

    def __exit__(
        self,
        kind: type[BaseException] | None,
        error: BaseException | None,
        trace: TracebackType | None,
    ) -> Literal[False]:
        if error is not None and isinstance(error, Exception) and not self.known:
            raise ProviderError("REMOTE_OUTCOME_UNKNOWN", outcome_known=False) from None
        return False


class OwnedFactory(Protocol):
    """An owned backend's worker factory: the service opens one worker per attempt
    inside the lease, from the lease's plan (contract G11 section 5.1)."""

    def capabilities(self) -> Any: ...

    def open(self, plan: Any) -> Any: ...


def provider_identity(provider: object) -> str | None:
    """The registered identity a provider declares (pure capabilities, no I/O)."""
    describe = getattr(provider, "capabilities", None)
    if not callable(describe):
        return None
    value = describe()
    identity = (
        value.get("provider_id") if isinstance(value, dict) else getattr(value, "provider_id", None)
    )
    return identity if isinstance(identity, str) else None


class AIService:
    def __init__(
        self,
        library: Library,
        content: ContentStore,
        *,
        capacity: int = 8,
        resources: ResourceScheduler | None = None,
    ) -> None:
        from recoryn.jobs.runner import BoundedRunner

        self.library, self.content = library, content
        self.jobs = JobStore(library.db_path)
        self.jobs.recover_abandoned(coordinator_exclusive=True)
        self.runner = BoundedRunner(self.jobs, capacity=capacity, workers=1, owner="desktop-ai")
        # The owned-heavy lease and its observation; the default observes nothing, so a
        # needed GPU/RAM observation is UNAVAILABLE (refusing GPU_ONLY, never guessing).
        self.scheduler = resources if resources is not None else ResourceScheduler()
        self.runner.held = self.scheduler.held
        self._progress_lock = threading.Lock()
        self._progress: dict[str, ProgressEvent] = {}
        self._session_jobs: dict[str, set[str]] = {}
        self._admission_lock = threading.RLock()
        self._admitted: set[str] = set()
        # The resource intent each admitted attempt runs with (G-P11a). A merged
        # duplicate never overwrites it; an explicit continue replaces it.
        self._resource_requests: dict[str, ResourceRequest] = {}
        # DEF-G13B-LIVESEL (B2): per session, the transcript this service's own live job
        # selected and the selection version right after it. RAM only: a new service (an
        # app restart) has no record and so never follows (the conservative old rule).
        self._live_lock = threading.Lock()
        self._live_owned: dict[str, tuple[str, int]] = {}
        self._closed = False
        self.runner.on_admission_refused = self._admission_refused
        self.runner.start()

    def _admission_refused(self, job_id: str) -> None:
        # No attempt/read/send was admitted. A later explicit request must build
        # fresh bindings and pass the canonical authority again, using the same
        # durable QUEUED intent rather than being merged with an absent worker.
        with self._admission_lock:
            self._admitted.discard(job_id)

    def _admit(
        self,
        session_id: str,
        kind: str,
        input_key: str,
        *,
        expected_job_id: str | None = None,
        expected_job_version: int | None = None,
    ) -> tuple[JobRecord, bool, bool]:
        with self._admission_lock:
            if self._closed:
                raise StateConflict("AI_SERVICE_CLOSED")
            if expected_job_id is not None:
                job = self.jobs.get(expected_job_id)
                if (
                    expected_job_version is None
                    or job.kind != kind
                    or job.input_key != input_key
                    or job.job_id
                    not in {item.job_id for item in self.jobs.list_for_session(session_id)}
                ):
                    raise StateConflict("CONTINUE_PLAN_CHANGED")
                job = self.jobs.resume(job.job_id, expected_version=expected_job_version)
                self._admitted.discard(job.job_id)
                created = False
            else:
                if expected_job_version is not None:
                    raise StateConflict("CONTINUE_PLAN_CHANGED")
                requested = uuid4().hex
                job = self.jobs.create(kind, input_key, job_id=requested)
                created = job.job_id == requested
            self.jobs.bind_session(job.job_id, session_id)
            group = self._session_jobs.get(session_id)
            if group is None:
                group = set()
                self._session_jobs[session_id] = group
            group.add(job.job_id)
            runnable = job.state.value in {"QUEUED", "BACKOFF"}
            if not runnable or job.job_id in self._admitted:
                return job, False, created
            self._admitted.add(job.job_id)
            return job, True, created

    @staticmethod
    def _admit_resources(request: object, kind: str, provider: object = None) -> ResourceRequest:
        """Static admission before any Job, read or send (contract G11 section 3.2).

        The request is required: a direct caller cannot bypass the device policy the
        UI checks. A refusal raises before the Job exists, so it is a preparation block
        (G-P07 'not admitted'), never a fabricated attempt. A provider whose registered
        identity names another backend is refused (G11R-01): an Ollama or local adapter
        labelled REMOTE cannot skip the policy or the owned lease. An identity the
        registry does not know (an in-process test double) is taken at its label.
        """
        if type(request) is not ResourceRequest or request.kind != kind:
            raise ValidationError("INVALID_RESOURCE_REQUEST")
        plan_static(request)
        if provider is not None:
            backend = PROVIDER_BACKENDS.get(provider_identity(provider) or "")
            if backend is not None and backend != request.backend:
                raise ValidationError("INVALID_RESOURCE_REQUEST")
        return request

    @contextmanager
    def owned_worker(
        self,
        request: ResourceRequest,
        provider: Any,
        attempt: AttemptRecord,
        cancel: threading.Event,
        session_id: str,
    ) -> Iterator[Callable[[], Any]]:
        """The worker a task may use: the provider itself for a server/remote backend,
        or, for an owned backend, a worker created after the lease grant (lazily, on
        first use), checked against the plan's device facts and reaped before release.
        """
        plan = plan_static(request)  # dispatch re-check of the captured backend policy
        if not plan.owned:
            yield lambda: provider
            return
        source = getattr(provider, "resource_source", NO_SOURCE)
        device = getattr(provider, "semantic_device", None)

        def acknowledged() -> None:
            # The held worker exited: finish the Job local reader the runner retained.
            self.jobs.reader_finished(attempt)

        with self.scheduler.lease(
            request,
            cancel=cancel,
            job_id=attempt.job_id,
            attempt_id=attempt.attempt_id,
            session_id=session_id,
            source=source if isinstance(source, ResourceSource) else NO_SOURCE,
            device=device if device in ("cpu", "cuda") else None,
            on_ack=acknowledged,
        ) as lease:
            opened: list[Any] = []

            def use() -> Any:
                if not opened:
                    opener = getattr(provider, "open", None)
                    worker = lease.open(opener) if callable(opener) else lease.attach(provider)
                    assert lease.plan is not None
                    check_facts(lease.plan, worker, ExecutionContext(cancel=cancel))
                    opened.append(worker)
                return opened[0]

            yield use

    def _capture(self, job_id: str, request: ResourceRequest) -> None:
        with self._admission_lock:
            self._resource_requests[job_id] = request

    def admit_diarization(self, request: object, provider: object = None) -> ResourceRequest:
        """The diarization bridge creates its own Job; it passes the same static
        admission first (contract G11 section 6) and captures the request afterwards."""
        return self._admit_resources(request, "diarization", provider)

    def capture_diarization(self, job_id: str, request: ResourceRequest) -> None:
        if self.jobs.get(job_id).kind != "diarization":
            raise ValidationError("INVALID_RESOURCE_REQUEST")
        self._capture(job_id, self._admit_resources(request, "diarization"))

    def resource_view(self, job_id: str) -> dict[str, Any] | None:
        """The newest lease read model of this Job (plan, state, ACK), if any."""
        views = [view for view in self.scheduler.leases() if view["job_id"] == job_id]
        return views[-1] if views else None

    def resource_request(self, job_id: str) -> ResourceRequest | None:
        """The resource intent captured when this service last admitted the Job."""
        with self._admission_lock:
            return self._resource_requests.get(job_id)

    def _submit(
        self,
        job: JobRecord,
        task: Callable[[AttemptRecord, threading.Event], str],
        *,
        created: bool,
        priority: int = 0,
    ) -> None:
        try:
            accepted = self.runner.submit(job.job_id, task, priority=priority)
        except Exception:
            with self._admission_lock:
                self._admitted.discard(job.job_id)
            raise
        if not accepted:
            with self._admission_lock:
                self._admitted.discard(job.job_id)
            if created:
                self.jobs.cancel(job.job_id)
            # Only our newly created, refused request can be cancelled. A
            # deduplicated existing Job retains its durable intent and fence.
            raise StateConflict("AI_QUEUE_FULL_OR_JOB_NOT_READY")

    def _observe(self, job_id: str, event: ProgressEvent) -> None:
        with self._progress_lock:
            self._progress[job_id] = event

    def progress(self) -> dict[str, ProgressEvent]:
        with self._progress_lock:
            return dict(self._progress)

    def job_progress(self, job_id: str) -> dict[str, Any]:
        """GS-P09b: progress with its source, first match wins.

        ``live``: this service's in-memory event of a RUNNING or CANCEL_REQUESTED Job.
        ``checkpoint``: the stored coverage of a transcription or summarization Job
        (its final result when SUCCEEDED, else its last checkpoint). ``none``: no
        record (diarization included). A Job read failure is the closed
        ``JOB_ORIGIN_UNAVAILABLE``; it is never reported as ``none``.
        """
        job = self.jobs.get(job_id)
        with self._progress_lock:
            event = self._progress.get(job_id)
        if event is not None and job.state in _LIVE:
            return {
                "job_id": job_id,
                "source": "live",
                "completed": event.completed,
                "total": event.total,
                "unit": event.unit,
                "revision_id": None,
            }
        unit = _PROGRESS_UNITS.get(job.kind)
        record = (
            None
            if unit is None
            else self.content.job_record(job_id, final=job.state == JobState.SUCCEEDED)
        )
        coverage = record.get("coverage") if record is not None else None
        if record is None or not isinstance(coverage, dict):
            return {
                "job_id": job_id,
                "source": "none",
                "completed": None,
                "total": None,
                "unit": None,
                "revision_id": None,
            }
        return {
            "job_id": job_id,
            "source": "checkpoint",
            "completed": len(coverage.get("completed", [])) + len(coverage.get("failed", [])),
            "total": len(coverage.get("planned", [])),
            "unit": unit,
            "revision_id": record["revision_id"],
        }

    def _execution_context(
        self, attempt: AttemptRecord, cancel: threading.Event, supplied: ExecutionContext
    ) -> ExecutionContext:
        original = supplied.reservation_factory

        def reserve(request: CostRequest) -> str | None:
            if original is None:
                return None
            reservation_id = original(request)
            if reservation_id is not None:
                # This commits before the provider can call Gateway. A crash
                # anywhere after this point cannot blindly resend the attempt.
                self.jobs.mark_remote_intent(attempt, reservation_id)
            return reservation_id

        return ExecutionContext(
            cancel=cancel,
            headers=supplied.headers,
            reservation_factory=reserve if original is not None else None,
            progress=lambda event: self._observe(attempt.job_id, event),
        )

    def _follows_live(
        self, session_id: str, selected: dict[str, Any], version: int, scope: dict[str, Any]
    ) -> bool:
        """B2: the selection is this service's own live result of another scope, untouched.

        ``version`` is the selection version this job captured at admission: it equals the
        recorded one only if no selection changed between that live result and this job.
        """
        checkpoint = selected.get("coverage", {}).get("checkpoint", {})
        with self._live_lock:
            owned = self._live_owned.get(session_id)
        return (
            owned == (selected["revision_id"], version)
            and selected.get("kind") == "draft"
            and "stream_scope" in checkpoint
            and checkpoint["stream_scope"] != scope
        )

    def _note_live_selection(self, session_id: str, revision_id: str, version: int) -> None:
        """Record a live result that its own publish selected (version + 1, nothing since)."""
        try:
            state = self.content.selection_state(session_id)
        except Exception:
            # Advisory only: the result is published either way; an unreadable state just
            # leaves no record, so a later scope keeps the old rule (a candidate).
            return
        if state["transcript_id"] == revision_id and state["transcript_version"] == version + 1:
            with self._live_lock:
                self._live_owned[session_id] = (revision_id, version + 1)

    def transcribe(
        self,
        session_id: str,
        provider: STTProvider | OwnedFactory,
        *,
        config_key: str,
        resource_request: ResourceRequest,
        language: str | None = None,
        provisional: bool = False,
        context_factory: Callable[[threading.Event], ExecutionContext] | None = None,
        chunk_ids: frozenset[str] | None = None,
        origin_ns: int | None = None,
        request_nonce: str | None = None,
        expected_job_id: str | None = None,
        expected_job_version: int | None = None,
    ) -> str:
        resources = self._admit_resources(resource_request, "stt", provider)
        state = self.library.get_session(session_id).state
        if not provisional and state != SessionState.FINALIZED:
            raise StateConflict("TRANSCRIPTION_REQUIRES_FINALIZED_AUDIO")
        # Snapshot only descriptors here. Expensive checks/VAD/WAV conversion run
        # inside the bounded runner's durable local-reader lease, not UI/control.
        chunks = self.library.chunks(session_id)
        if chunk_ids is not None:
            chunks = [chunk for chunk in chunks if chunk.chunk_id in chunk_ids]
        if not chunks:
            raise StateConflict("TRANSCRIPTION_AUDIO_EMPTY")
        fixed_ids = frozenset(chunk.chunk_id for chunk in chunks)
        snapshot = _key([chunk.to_dict() for chunk in chunks])
        # Capture the selected ID and its version in one read; a later move away and
        # back to the same ID changes the version and keeps this result a candidate.
        selection = self.content.selection_state(session_id)
        expected_version = selection["transcript_version"]
        active = (
            self.content.transcript(selection["transcript_id"])
            if selection["transcript_id"]
            else None
        )
        expected = active["revision_id"] if active else None
        if active and active["kind"] == "edited":
            # Automatic results remain selectable candidates, never replace edits.
            expected = uuid4().hex
        job, admitted, created = self._admit(
            session_id,
            "streaming_transcription" if provisional else "transcription",
            _key(
                [session_id, snapshot, origin_ns, config_key, language, provisional, request_nonce]
            ),
            expected_job_id=expected_job_id,
            expected_job_version=expected_job_version,
        )
        if not admitted:
            return job.job_id
        self._capture(job.job_id, resources)
        scope = {"config_key": config_key, "language": language, "origin_ns": origin_ns}

        def task(attempt: AttemptRecord, cancel: threading.Event) -> str:
            with self.owned_worker(resources, provider, attempt, cancel, session_id) as use:
                return run(attempt, cancel, use)

        def run(attempt: AttemptRecord, cancel: threading.Event, use: Callable[[], Any]) -> str:
            base: dict[str, Any] | None = None
            if provisional:
                for candidate in reversed(self.content.list_revisions(session_id, "transcript")):
                    checkpoint = candidate.get("coverage", {}).get("checkpoint", {})
                    if (
                        candidate["kind"] == "draft"
                        and checkpoint.get("stream_scope") == scope
                        and checkpoint.get("stream_complete") is True
                    ):
                        base = candidate
                        break
            old = base["coverage"] if base else _coverage([], [])
            seen = set(old.get("checkpoint", {}).get("processed_chunk_ids", []))
            fresh = fixed_ids - seen if provisional else fixed_ids
            if cancel.is_set():
                raise ProviderError("CANCELLED")
            effective_origin = origin_ns
            checkpoint = old.get("checkpoint", {})
            if provisional and origin_ns is None:
                if "resolved_origin_ns" in checkpoint:
                    effective_origin = checkpoint["resolved_origin_ns"]
                else:
                    # Resolve once under this task's durable reader lease. The
                    # control/UI lane never reads original bundles to plan AI.
                    stamps = []
                    for chunk in chunks:
                        if cancel.is_set():
                            raise ProviderError("CANCELLED")
                        bundle = safe_path(self.library.root, chunk.relative_path)
                        if verify_bundle(bundle) != chunk:
                            raise ProviderError("RESULT_INVALID")
                        for record in scan_prefix(bundle, strict=True).blocks:
                            meta = record["metadata"]
                            if (
                                meta["capture_mono_ns"] is not None
                                and meta["clock_quality"] in {"DEVICE_CORRELATED", "SYNTHETIC"}
                                and "TIMESTAMP_ERROR" not in meta["flags"]
                            ):
                                stamps.append(meta["capture_mono_ns"])
                    effective_origin = min(stamps) if stamps else None
            _, clips = (
                prepare_clips(
                    self.library,
                    session_id,
                    chunk_ids=frozenset(fresh),
                    origin_ns=effective_origin,
                    speech_only=provisional,
                    lease=attempt,  # held: the sweep runs only under this Job lease
                )
                if fresh
                else (snapshot, ())
            )
            if cancel.is_set():
                raise ProviderError("CANCELLED")
            segments = [Segment(**item) for item in base["segments"]] if base else []
            # GS-P09b: the result DTOs this run received, and each added segment's clip.
            results: list[Any] = []
            base_sources = base.get("segment_sources") if base else None
            segment_sources: dict[str, list[str]] = (
                {key: list(value) for key, value in base_sources.items()}
                if isinstance(base_sources, dict)
                else {}
            )
            completed = list(old["completed"])
            failed = list(old["failed"])
            planned = list(old["planned"])
            sources = list(old.get("source_ranges", []))
            units = [_key([clip.track_id, clip.epoch_id, clip.source_ranges]) for clip in clips]
            planned.extend(unit for unit in units if unit not in planned)
            # Silence is an explicitly processed sealed unit, not an STT request.
            if fresh and not clips:
                silence = ["silence-" + chunk for chunk in sorted(fresh)]
                planned.extend(silence)
                completed.extend(silence)
            sources.extend(
                {
                    "clip": unit,
                    "track_id": clip.track_id,
                    "offset_ms": clip.offset_ms,
                    "duration_ms": clip.duration_ms,
                    "path": clip.path.relative_to(self.library.root).as_posix(),
                    "sha256": clip.sha256,
                    "ranges": list(clip.source_ranges),
                }
                for unit, clip in zip(units, clips, strict=True)
            )
            all_ids = seen | fixed_ids if provisional else fixed_ids
            audio_snapshot = _key(
                [
                    item.to_dict()
                    for item in self.library.chunks(session_id)
                    if item.chunk_id in all_ids
                ]
            )
            expected_active = expected
            selected = self.content.active_transcript(session_id)
            if provisional and selected:
                if base and selected["revision_id"] == base["revision_id"]:
                    expected_active = base["revision_id"]
                elif self._follows_live(session_id, selected, expected_version, scope):
                    # B2: the head of an earlier scope chain that this service's live job
                    # selected itself, unchanged since; edits and user choices never match.
                    expected_active = selected["revision_id"]
                else:
                    expected_active = uuid4().hex

            def coverage(complete: bool) -> dict[str, Any]:
                value = _coverage(planned, completed, failed)
                value["source_ranges"] = sources
                if provisional:
                    value["checkpoint"] = {
                        "stream_scope": scope,
                        "resolved_origin_ns": effective_origin,
                        "stream_complete": complete,
                        "processed_chunk_ids": sorted(all_ids if complete else seen),
                    }
                return value

            def fields() -> dict[str, Any]:
                # The store checks every value again; outside its rule it omits the field.
                # A-11: a non-str DTO value omits the field instead of failing the publish.
                providers = (
                    {item.provider_id for item in results}
                    if all(isinstance(item.provider_id, str) for item in results)
                    else set()
                )
                producer: dict[str, str] | None = None
                if len(providers) == 1:
                    producer = {"provider_id": next(iter(providers))}
                    if producer["provider_id"] == "faster_whisper":
                        identity = resources.model_identity  # never the folder name
                        if isinstance(identity, str) and _HEX64.fullmatch(identity):
                            producer["model_label"] = identity[:12]
                    else:
                        models = {item.model for item in results if isinstance(item.model, str)}
                        if len(models) == 1 and all(
                            isinstance(item.model, str) for item in results
                        ):
                            producer["model_label"] = next(iter(models))
                detected: str | None = None
                if language is None:  # a requested language comes back as an echo
                    seen_languages = {
                        item.language
                        for item in results
                        if isinstance(item.language, str) and _DETECTED.fullmatch(item.language)
                    }
                    inherited = base.get("language_detected") if base else None
                    if isinstance(inherited, str):
                        seen_languages.add(inherited)
                    if len(seen_languages) == 1:
                        detected = next(iter(seen_languages))
                    elif seen_languages:
                        detected = "mixed"
                return {
                    "producer": producer,
                    "language": "auto" if language is None else language,
                    "language_detected": detected,
                    "confidence_availability": "none",
                    "segment_sources": dict(segment_sources) or None,
                }

            with _OutcomeGuard() as observed:
                for unit, clip in zip(units, clips, strict=True):
                    if cancel.is_set():
                        raise ProviderError("CANCELLED")
                    if clip.offset_ms is None:
                        failed.append(unit)
                        continue
                    supplied = (
                        context_factory(cancel)
                        if context_factory
                        else ExecutionContext(cancel=cancel)
                    )
                    result = use().transcribe(
                        STTRequest(
                            clip.path,
                            language=language,
                            offset_ms=clip.offset_ms,
                            track_id=clip.track_id,
                            audio_revision_id=audio_snapshot,
                        ),
                        self._execution_context(attempt, cancel, supplied),
                    )
                    results.append(result)
                    observed.known = observed.known and result.outcome_known
                    if cancel.is_set() or result.complete and not observed.known:
                        raise ProviderError(
                            "CANCELLED" if observed.known else "REMOTE_OUTCOME_UNKNOWN",
                            outcome_known=observed.known,
                        )
                    ids = {segment.segment_id for segment in segments}
                    for item in result.segments:
                        identifier = item.segment_id
                        if provisional or identifier in ids:
                            identifier = _key([unit, identifier])
                        if identifier in ids:
                            continue
                        segments.append(
                            Segment(
                                identifier,
                                item.start_ms,
                                item.end_ms,
                                item.text,
                                item.speaker,
                                item.provenance,
                                track_id=clip.track_id,
                                timing_quality=item.timing_quality,
                            )
                        )
                        ids.add(identifier)
                        segment_sources[identifier] = [unit]
                    segments.sort(key=lambda item: (item.start_ms, item.end_ms, item.segment_id))
                    (completed if result.complete else failed).append(unit)
                    partial = self.content.publish_transcript(
                        self.jobs,
                        attempt,
                        session_id,
                        segments,
                        complete=False,
                        kind="draft",
                        expected_active=expected_active,
                        audio_revision_id=audio_snapshot,
                        parent_revision_id=base["revision_id"] if base else None,
                        coverage=coverage(False),
                        expected_transcript_version=expected_version,
                        **fields(),
                    )
                    selected = self.content.active_transcript(session_id)
                    if selected and selected["revision_id"] == partial:
                        expected_active = partial
                    self._observe(
                        job.job_id,
                        ProgressEvent("clips", len(completed) + len(failed), len(planned), "clips"),
                    )
                    if not result.complete:
                        raise ProviderError(
                            result.error_code or "TRANSCRIPTION_PARTIAL",
                            outcome_known=result.outcome_known,
                        )
                if failed:
                    self.content.publish_transcript(
                        self.jobs,
                        attempt,
                        session_id,
                        segments,
                        complete=False,
                        kind="draft",
                        expected_active=expected_active,
                        audio_revision_id=audio_snapshot,
                        coverage=coverage(False),
                        expected_transcript_version=expected_version,
                        **fields(),
                    )
                    raise ProviderError("CAPTURE_CLOCK_UNVERIFIED")
                revision = self.content.publish_transcript(
                    self.jobs,
                    attempt,
                    session_id,
                    segments,
                    complete=True,
                    kind="draft" if provisional else "corrected",
                    expected_active=expected_active,
                    audio_revision_id=audio_snapshot,
                    parent_revision_id=base["revision_id"] if base else None,
                    coverage=coverage(True),
                    expected_transcript_version=expected_version,
                    **fields(),
                )
                if provisional:
                    self._note_live_selection(session_id, revision, expected_version)
                return revision

        self._submit(job, task, created=created, priority=resources.priority)
        return job.job_id

    def summarize(
        self,
        session_id: str,
        provider: SummaryProvider,
        *,
        config_key: str,
        resource_request: ResourceRequest,
        template: str = "meeting",
        context_factory: Callable[[threading.Event], ExecutionContext] | None = None,
        request_nonce: str | None = None,
        expected_job_id: str | None = None,
        expected_job_version: int | None = None,
    ) -> str:
        resources = self._admit_resources(resource_request, "summary", provider)
        transcript = self.content.active_transcript(session_id)
        if not transcript or not transcript["complete"]:
            raise StateConflict("SUMMARY_REQUIRES_COMPLETE_TRANSCRIPT")
        revision_id = transcript["revision_id"]
        request = SummaryRequest(
            revision_id,
            tuple(
                TranscriptSegment(
                    **{
                        **{
                            key: value
                            for key, value in item.items()
                            if key in TranscriptSegment.__dataclass_fields__
                        },
                        "track_id": item.get("track_id") or "audio",
                    }
                )
                for item in transcript["segments"]
            ),
            template=template,
        )
        for candidate in reversed(self.content.list_revisions(session_id, "summary")):
            checkpoint = candidate.get("coverage", {}).get("checkpoint")
            if (
                not candidate["complete"]
                and candidate["transcript_revision_id"] == revision_id
                and candidate["template"] == template
                and isinstance(checkpoint, dict)
                and checkpoint.get("config_key") == config_key
            ):
                value = checkpoint["value"]
                restored = SummaryCheckpoint(
                    value["plan_digest"],
                    tuple(
                        ChunkSummary(
                            item["chunk_id"],
                            tuple(
                                SummaryClaim(
                                    claim["text"],
                                    tuple(claim["segment_ids"]),
                                    claim["status"],
                                    claim["basis"],
                                )
                                for claim in item["claims"]
                            ),
                            tuple(SegmentSpan(**span) for span in item["coverage"]),
                        )
                        for item in value["completed"]
                    ),
                )
                request = replace(request, checkpoint=restored)
                break
        settings_key = _key([config_key, template])
        job, admitted, created = self._admit(
            session_id,
            "summarization",
            _key([session_id, revision_id, config_key, template, request_nonce]),
            expected_job_id=expected_job_id,
            expected_job_version=expected_job_version,
        )
        if not admitted:
            # A request merged into an existing job is still the user's latest
            # request. That job is not ours, so a failure here leaves it running.
            self.content.request_summary_settings(session_id, settings_key)
            return job.job_id
        try:
            # A request refused before admission records nothing. Record before
            # capturing, so an older job finishing in between stays a candidate.
            self.content.request_summary_settings(session_id, settings_key)
            selection = self.content.selection_state(session_id)
        except Exception:
            with self._admission_lock:
                self._admitted.discard(job.job_id)
            if created:
                self.jobs.cancel(job.job_id)
            raise
        self._capture(job.job_id, resources)
        expected_summary = selection["summary_id"]

        def task(attempt: AttemptRecord, cancel: threading.Event) -> str:
            plan_static(resources)  # dispatch re-check of the captured backend policy
            with _OutcomeGuard() as observed:
                supplied = (
                    context_factory(cancel) if context_factory else ExecutionContext(cancel=cancel)
                )
                execution = self._execution_context(attempt, cancel, supplied)
                result = provider.summarize(request, execution)
                observed.known = observed.known and result.outcome_known
                if cancel.is_set() or result.complete and not observed.known:
                    raise ProviderError(
                        "CANCELLED" if observed.known else "REMOTE_OUTCOME_UNKNOWN",
                        outcome_known=observed.known,
                    )
                # G-P12: keep the adapter's basis as a reference; the store still
                # recomputes the canonical basis from the fixed source.
                claims = [
                    Claim(item.text, item.segment_ids, item.status, item.basis)
                    for item in result.claims
                ]

                def unit(item: Any) -> str:
                    return f"{item.segment_id}:{item.start_char}:{item.end_char}"

                completed = [unit(item) for item in result.coverage]
                missing = [unit(item) for item in result.missing]
                coverage = _coverage(completed + missing, completed)
                coverage["checkpoint"] = {
                    "config_key": config_key,
                    "value": asdict(result.checkpoint),
                }
                revision = self.content.publish_summary(
                    self.jobs,
                    attempt,
                    session_id,
                    revision_id,
                    claims,
                    complete=result.complete,
                    template=template,
                    expected_transcript=revision_id,
                    expected_summary=expected_summary,
                    coverage=coverage,
                    expected_transcript_version=selection["transcript_version"],
                    expected_summary_version=selection["summary_version"],
                    settings_key=settings_key,
                    producer={"provider_id": result.provider_id, "model_label": result.model},
                )
                if not result.complete:
                    raise ProviderError(
                        result.error_code or "SUMMARY_PARTIAL",
                        outcome_known=result.outcome_known,
                    )
                return revision

        self._submit(job, task, created=created, priority=resources.priority)
        return job.job_id

    def cancel_session(self, session_id: str) -> None:
        for job in self.jobs.list_for_session(session_id):
            self.runner.cancel(job.job_id)

    def snapshot(self) -> dict[str, Any]:
        with self._admission_lock:
            identifiers = tuple(job_id for ids in self._session_jobs.values() for job_id in ids)
        return {
            "runner": self.runner.snapshot(),
            "progress": {key: asdict(value) for key, value in self.progress().items()},
            "jobs": [asdict(self.jobs.get(job_id)) for job_id in identifiers],
        }

    def close(self) -> None:
        with self._admission_lock:
            self._closed = True
        self.runner.stop(timeout=5)
        self.jobs.close()
