"""SQLite content rows are immutable; selection CAS failure preserves candidates."""

from __future__ import annotations

import hashlib
import html
import json
import re
import sqlite3
import threading
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from dataclasses import asdict, dataclass, replace
from pathlib import Path
from typing import Any, NoReturn
from uuid import uuid4

from recoryn import jobs as _jobs
from recoryn import maintenance as _maintenance
from recoryn.domain import StateConflict, ValidationError
from recoryn.jobs import AttemptRecord, ContentOrigin, JobStore, content_origins
from recoryn.storage import Library
from recoryn.storage import _coordination as _coord
from recoryn.storage import _library_db as _sql

from .models import Claim, Segment, identifier, text_value

_MAX_ITEMS = 100_000
_MAX_REVISION_BYTES = 16 * 1024 * 1024


def _encode(value: dict[str, Any]) -> str:
    encoded = json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    if len(encoded.encode("utf-8")) > _MAX_REVISION_BYTES:
        raise ValidationError("CONTENT_REVISION_TOO_LARGE")
    return encoded


def _expected(value: str | None) -> None:
    if value is not None:
        identifier(value)


def _expected_version(value: int | None) -> None:
    """A selection version captured from selection_state(); None keeps ID-only CAS."""
    if value is not None and (type(value) is not int or not 0 <= value < 2**63):
        raise ValidationError("INVALID_SELECTION_VERSION")


def _settings_key(value: str | None) -> None:
    if value is not None:
        text_value(value, maximum=256, empty=False)


# GS-P09b: optional body fields of new revisions ("content body v1 optional fields").
# A value outside its rule omits only that field; publication still succeeds.
_PRODUCERS = {
    "transcription": frozenset({"faster_whisper", "openai", "gemini"}),
    "streaming_transcription": frozenset({"faster_whisper", "openai", "gemini"}),
    "diarization": frozenset({"sherpa_onnx"}),
    "summarization": frozenset({"ollama", "openai", "anthropic", "gemini"}),
}
_MODEL_LABEL = re.compile(r"[A-Za-z0-9._:/-]{1,128}")
_SECRET_PREFIXES = ("sk-", "AIza")  # GS-P09b A-9: known key shapes never stored
_LANGUAGE = re.compile(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})?")  # the STTRequest rule
_DETECTED = re.compile(r"[A-Za-z-]{2,32}")
_EXPORT_KEYS = (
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
)


def _producer(value: object, job_kind: str) -> dict[str, str] | None:
    """The producer of a Job publication, or None when its provider is outside the
    literal set of that Job kind. A model label outside its rule omits only the label:
    an endpoint (``://``, ``:/``), an absolute or drive path (``/…``, ``C:…``), a ``..`` segment
    or a known secret prefix (A-9)."""
    if not isinstance(value, dict):
        return None
    provider = value.get("provider_id")
    if not isinstance(provider, str) or provider not in _PRODUCERS.get(job_kind, frozenset()):
        return None
    result = {"provider_id": provider}
    label = value.get("model_label")
    if (
        isinstance(label, str)
        and _MODEL_LABEL.fullmatch(label)
        and "://" not in label
        and ":/" not in label  # A-13: file:/… and …/C:/… shapes
        and not label.startswith("/")
        and not re.match(r"[A-Za-z]:", label)
        and ".." not in label.split("/")
        and not label.startswith(_SECRET_PREFIXES)
    ):
        result["model_label"] = label
    return result


def _body_fields(
    fields: dict[str, object], segment_ids: Sequence[str], coverage: dict[str, Any]
) -> dict[str, Any]:
    """The optional transcript fields that pass their rule against the same body."""
    result: dict[str, Any] = {}
    ids = set(segment_ids)
    language = fields.get("language")
    if isinstance(language, str) and (language == "auto" or _LANGUAGE.fullmatch(language)):
        result["language"] = language
    detected = fields.get("language_detected")
    if isinstance(detected, str) and _DETECTED.fullmatch(detected):
        result["language_detected"] = detected
    if fields.get("confidence_availability") == "none":
        result["confidence_availability"] = "none"
    ranges = coverage.get("source_ranges", [])
    clips = {
        item["clip"]
        for item in (ranges if isinstance(ranges, list) else [])
        if isinstance(item, dict) and isinstance(item.get("clip"), str)
    }
    sources = fields.get("segment_sources")
    if (
        isinstance(sources, dict)
        and sources
        and all(
            isinstance(key, str)
            and key in ids
            and isinstance(value, (list, tuple))
            and value
            and all(isinstance(clip, str) and clip in clips for clip in value)
            and len(set(value)) == len(value)
            for key, value in sources.items()
        )
    ):
        result["segment_sources"] = {key: list(value) for key, value in sources.items()}
    edited = fields.get("edited_segment_id")
    if isinstance(edited, str) and edited in ids:
        result["edited_segment_id"] = edited
    return result


def _coverage(value: dict[str, Any] | None, units: list[str]) -> tuple[dict[str, Any], bool]:
    if value is None:
        value = {
            "schema_version": 1,
            "planned": units,
            "completed": units,
            "failed": [],
            "missing": [],
        }
    if not isinstance(value, dict) or set(value) - {
        "schema_version",
        "planned",
        "completed",
        "failed",
        "missing",
        "source_ranges",
        "checkpoint",
    }:
        raise ValidationError("INVALID_CONTENT_COVERAGE")
    if type(value.get("schema_version")) is not int or value["schema_version"] != 1:
        raise ValidationError("INVALID_CONTENT_COVERAGE_SCHEMA")
    groups: dict[str, list[str]] = {}
    for key in ("planned", "completed", "failed"):
        group = value.get(key)
        if not isinstance(group, (list, tuple)) or len(group) > _MAX_ITEMS:
            raise ValidationError("INVALID_CONTENT_COVERAGE_UNITS")
        groups[key] = [text_value(unit, maximum=256, empty=False) for unit in group]
        if len(set(groups[key])) != len(group):
            raise ValidationError("DUPLICATE_CONTENT_COVERAGE_UNIT")
    planned, done, failed = (set(groups[key]) for key in ("planned", "completed", "failed"))
    if done & failed or not (done | failed) <= planned:
        raise ValidationError("INVALID_CONTENT_COVERAGE_PARTITION")
    groups["missing"] = [unit for unit in groups["planned"] if unit not in done | failed]
    if "missing" in value:
        missing = value["missing"]
        if (
            not isinstance(missing, (list, tuple))
            or any(not isinstance(unit, str) for unit in missing)
            or len(set(missing)) != len(missing)
            or set(missing) != set(groups["missing"])
        ):
            raise ValidationError("INVALID_CONTENT_MISSING_COVERAGE")
    result: dict[str, Any] = {"schema_version": 1, **groups}
    if "source_ranges" in value:
        ranges = value["source_ranges"]
        if not isinstance(ranges, (list, tuple)) or any(
            not isinstance(item, dict) for item in ranges
        ):
            raise ValidationError("INVALID_CONTENT_SOURCE_RANGES")
        try:
            result["source_ranges"] = json.loads(json.dumps(ranges, allow_nan=False))
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValidationError("INVALID_CONTENT_SOURCE_RANGES") from exc
    if "checkpoint" in value:
        if not isinstance(value["checkpoint"], dict):
            raise ValidationError("INVALID_CONTENT_CHECKPOINT")
        try:
            result["checkpoint"] = json.loads(json.dumps(value["checkpoint"], allow_nan=False))
        except (TypeError, ValueError, RecursionError) as exc:
            raise ValidationError("INVALID_CONTENT_CHECKPOINT") from exc
    return result, done == planned and not failed


BASES = ("transcript", "user_assertion", "unresolved", "model_inference")


def canonical_basis(provenances: set[str] | frozenset[str], has_refs: bool) -> str:
    """The stored basis from the referenced provenance set (G12 section 3.1 table).

    unresolved outranks user_assertion, which outranks transcript; no reference at all
    is model_inference. This classifies where references come from, not whether the
    claim's meaning is supported.
    """
    if "unresolved" in provenances:
        return "unresolved"
    if "user_assertion" in provenances:
        return "user_assertion"
    return "transcript" if has_refs else "model_inference"


@dataclass(frozen=True, slots=True)
class SummarySelectionExpectation:
    """The selection snapshot a candidate list was presented with (all fields required).

    An observed empty ID or settings key is None; versions are non-negative ints. The
    selection transaction compares every field, so an ABA return or a settings change
    while a confirmation was open is refused instead of silently re-based.
    """

    session_id: str
    transcript_id: str | None
    transcript_version: int
    summary_id: str | None
    summary_version: int
    summary_settings_key: str | None

    def __post_init__(self) -> None:
        try:
            identifier(self.session_id)
            for value in (self.transcript_id, self.summary_id):
                if value is not None:
                    identifier(value)
            if self.summary_settings_key is not None:
                text_value(self.summary_settings_key, maximum=256, empty=False)
        except ValidationError:
            raise ValidationError("INVALID_SUMMARY_SELECTION_EXPECTATION") from None
        for version in (self.transcript_version, self.summary_version):
            if type(version) is not int or not 0 <= version < 2**63:
                raise ValidationError("INVALID_SUMMARY_SELECTION_EXPECTATION")

    @classmethod
    def from_state(cls, state: dict[str, Any]) -> SummarySelectionExpectation:
        return cls(
            state["session_id"],
            state["transcript_id"],
            state["transcript_version"],
            state["summary_id"],
            state["summary_version"],
            state["summary_settings_key"],
        )


CLAIM_STATUSES = (
    "uncertain",
    "unreviewed",
    "unsupported",
    "disputed",
    "user_assertion",
    "model_inference",
)
# Why a claim's evidence cannot be shown (G12 section 3.2 / FIX1 G12R-01, G12R-05).
CLAIM_RECORD_INVALID = "CONTENT_CLAIM_RECORD_INVALID"


def _claim_view(
    index: int, claim: object, segments: dict[str, Any], source_ok: bool
) -> dict[str, Any]:
    """One read-only evidence view; a malformed or contradictory record is a problem."""
    record = claim if isinstance(claim, dict) else {}
    text = record.get("text")
    raw_refs = record.get("segment_ids")
    stored, provider, status = (
        record.get("basis"),
        record.get("provider_basis"),
        record.get("status"),
    )
    valid = (
        isinstance(claim, dict)
        and isinstance(text, str)
        and isinstance(raw_refs, list)
        and all(isinstance(ref, str) for ref in raw_refs)
        and len(set(raw_refs)) == len(raw_refs)
        and status in CLAIM_STATUSES
        and (stored is None or stored in BASES)
        and (provider is None or provider in ("transcript", "user_assertion", "model_inference"))
    )
    if not valid:
        return {
            "index": index,
            "text": text if isinstance(text, str) else "",
            "status": status if status in CLAIM_STATUSES else None,
            "basis": None,
            "computed_basis": None,
            "basis_recorded": False,
            "provider_basis": None,
            "refs": [],
            "problem": CLAIM_RECORD_INVALID,
        }
    assert isinstance(raw_refs, list)
    refs = []
    for segment_id in raw_refs:
        segment = segments.get(segment_id)
        refs.append(
            {
                "segment_id": segment_id,
                "found": segment is not None,
                "provenance": None if segment is None else segment["provenance"],
                "timing_quality": None if segment is None else segment.get("timing_quality"),
                "start_ms": None if segment is None else segment["start_ms"],
                "track_id": None if segment is None else segment.get("track_id"),
            }
        )
    computed = (
        canonical_basis({item["provenance"] for item in refs if item["found"]}, bool(refs))
        if source_ok and all(item["found"] for item in refs)
        else None
    )
    problem = None
    if not source_ok or computed is None:
        problem = "CONTENT_CLAIM_SOURCE_UNAVAILABLE"
    elif stored is not None and stored != computed:
        problem = "CONTENT_CLAIM_BASIS_MISMATCH"
    return {
        "index": index,
        "text": text,
        "status": status,
        "basis": stored,
        "computed_basis": computed,
        "basis_recorded": stored is not None,
        "provider_basis": provider,
        "refs": refs,
        "problem": problem,
    }


def summary_is_current(summary: dict[str, Any], expected: SummarySelectionExpectation) -> bool:
    """Current only when built from the expected transcript with the same recorded key.

    Two missing keys (legacy) are not a verified current setting.
    """
    key = summary.get("settings_key")
    return (
        summary.get("transcript_revision_id") == expected.transcript_id
        and key is not None
        and expected.summary_settings_key is not None
        and key == expected.summary_settings_key
    )


def summary_freshness(
    summary: dict[str, Any],
    active_transcript_id: str | None,
    requested_settings_key: str | None,
) -> tuple[str, str | None]:
    """GS-P09a: (freshness, reason) of a summary; the transcript axis comes first.

    OUTDATED/TRANSCRIPT when there is no active transcript or the summary was built from
    another one; then CURRENT when both settings keys exist and agree, OUTDATED/SETTINGS
    when both exist and differ, and UNVERIFIED/KEY_MISSING when either is missing.
    """
    if (
        active_transcript_id is None
        or summary.get("transcript_revision_id") != active_transcript_id
    ):
        return "OUTDATED", "TRANSCRIPT"
    key = summary.get("settings_key")
    if key is not None and requested_settings_key is not None:
        return ("CURRENT", None) if key == requested_settings_key else ("OUTDATED", "SETTINGS")
    return "UNVERIFIED", "KEY_MISSING"


def _origin(
    jobs_present: bool, link: ContentOrigin | str | None, body: dict[str, Any]
) -> tuple[str, str | None, str | None]:
    """GS-P09a publisher classification (contract r4 §2.2, first matching rule wins)."""
    if not jobs_present:
        return "unknown", None, None
    if isinstance(link, ContentOrigin):
        return link.kind, link.job_id, link.attempt_id  # a Job link precedes the kind
    if link is not None:
        return "unknown", None, None  # a dangling link or an unknown jobs.kind
    if "edited_segment_id" in body:
        return "user", None, None
    if body.get("kind") == "edited":
        return "user_or_direct", None, None
    return "direct", None, None


class ContentStore:
    """Content connection shares Library's root ordering and deletion boundary.

    Only content-owned tables are added. Library owns user_version and sessions.
    Returned JSON dictionaries are fresh copies, never mutable stored objects.
    """

    def __init__(self, library: Library) -> None:
        if not isinstance(library, Library):
            raise ValidationError("CONTENT_LIBRARY_REQUIRED")
        self.library = library
        self._mutex = threading.RLock()
        self._sql_local = threading.local()
        self._sql_owner: _sql._DatabaseOwner | None = None
        self._closed = False
        self._format_versions: tuple[int, ...] = (1,)
        # G09a a-2b1: the birth comes before the first resource effect (connect).
        self._resource: _coord._BirthScope | None = _coord._birth_open(
            _coord.ProducerKind.CONTENT_ACCESS, library.db_path, "content"
        )
        try:
            library.check_local_catalog()  # Construction is not management/publication permission.
            self._connection = sqlite3.connect(
                library.db_path, timeout=5, isolation_level=None, check_same_thread=False
            )
        except BaseException:
            self._retire_resource()
            raise
        self._db.row_factory = sqlite3.Row
        try:
            # G09a a-2a (D-4): format verdict and broken-GS11 evidence before any bootstrap.
            physical = _maintenance.physical_version(self._db)
            if (
                physical not in _maintenance.open_versions(self._db, "content")
                or _maintenance.partial_evidence(self._db) is not None
            ):
                raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA")
            self._format_versions = (physical,)
            with _sql._bootstrap_write(library.db_path, self._connection):
                self._check_version(self._db)
                self._db.execute("PRAGMA foreign_keys=ON")
                self._db.execute("PRAGMA synchronous=FULL")
                # A registered current file (physical 2) gets no management write at all.
                self._db.executescript(
                    ""
                    if physical == 2
                    else """
                    BEGIN IMMEDIATE;
                    CREATE TABLE IF NOT EXISTS content_revisions (
                        revision_id TEXT PRIMARY KEY,
                        session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
                        revision_type TEXT NOT NULL, body TEXT NOT NULL, sha256 TEXT NOT NULL
                    );
                    CREATE INDEX IF NOT EXISTS content_session ON content_revisions(session_id);
                    CREATE TABLE IF NOT EXISTS content_selections (
                        session_id TEXT PRIMARY KEY REFERENCES sessions(session_id) ON DELETE CASCADE,
                        transcript_id TEXT, summary_id TEXT,
                        transcript_version INTEGER NOT NULL DEFAULT 0,
                        summary_version INTEGER NOT NULL DEFAULT 0
                    );
                    CREATE TABLE IF NOT EXISTS content_events (
                        event_id INTEGER PRIMARY KEY,
                        session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
                        revision_id TEXT NOT NULL, revision_type TEXT NOT NULL,
                        selected INTEGER NOT NULL
                    );
                    CREATE TRIGGER IF NOT EXISTS content_revision_immutable
                    BEFORE UPDATE ON content_revisions
                    BEGIN SELECT RAISE(ABORT, 'IMMUTABLE_CONTENT_REVISION'); END;
                    CREATE TABLE IF NOT EXISTS content_summary_requests (
                        session_id TEXT PRIMARY KEY REFERENCES sessions(session_id) ON DELETE CASCADE,
                        settings_key TEXT NOT NULL,
                        request_count INTEGER NOT NULL DEFAULT 1
                    );
                    COMMIT;
                """
                )
                coordinator = _sql._coordinator_for(library.db_path)
                self._sql_owner = _sql._DatabaseOwner(
                    coordinator,
                    legacy=self._connection,
                    expected_version=self._format_versions,
                    outside=lambda: coordinator._outside(),
                    preserve_native_timeout=True,
                )
        except BaseException as primary:
            try:
                self._db.close()
            except BaseException as secondary:
                primary.add_note("secondary constructor close: " + type(secondary).__name__)
            self._closed = True
            self._retire_resource()
            if isinstance(primary, _sql._LaneError):
                self._raise_sql_failure(primary, initializing=True)
            raise
        try:
            assert self._resource is not None
            _coord._birth_finish(self._resource)
        except BaseException:
            self.close()
            raise

    def _retire_resource(self) -> None:
        scope, self._resource = self._resource, None
        _coord._birth_close(scope)

    def _check_version(self, connection: sqlite3.Connection) -> None:
        # Legacy stays BASE's 1; a registered current file accepts only 2 (MAG-18).
        if connection.execute("PRAGMA user_version").fetchone()[0] not in self._format_versions:
            raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA")

    def _raise_sql_failure(self, error: _sql._LaneError, *, initializing: bool = False) -> NoReturn:
        if not _sql._known_failure(error):
            raise error
        if initializing:
            raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA") from error
        if self._closed or (self._sql_owner is not None and self._sql_owner.state != "OPEN"):
            raise StateConflict("CONTENT_STORE_CLOSED") from error
        if error.args == ("DATABASE_VERSION_INVALID",):
            raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA") from error
        raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA") from error

    def _ensure_open(self) -> None:
        if self._closed or (self._sql_owner is not None and self._sql_owner.state != "OPEN"):
            raise StateConflict("CONTENT_STORE_CLOSED")

    def close(self) -> None:
        try:
            self._close_impl()
        except _sql._LaneError as error:
            self._raise_sql_failure(error)

    def _close_impl(self) -> None:
        with self._mutex:
            if self._closed:
                return
            if self._sql_owner is not None:
                self._sql_owner.mark_closing()
        if self._sql_owner is not None:
            self._sql_owner.close()
        else:
            self._connection.close()
        with self._mutex:
            self._closed = True
        self._retire_resource()

    def __enter__(self) -> ContentStore:
        self._ensure_open()
        return self

    def __exit__(self, *args: object) -> None:
        self.close()

    @contextmanager
    def _transaction(self, session_id: str) -> Iterator[sqlite3.Connection]:
        try:
            with self._transaction_impl(session_id) as value:
                yield value
        except _sql._LaneError as error:
            self._raise_sql_failure(error)

    @contextmanager
    def _transaction_impl(self, session_id: str) -> Iterator[sqlite3.Connection]:
        self._ensure_open()
        owner = self._sql_owner
        assert owner is not None
        with self.library._sql_reservation(session_id, kind="content") as (request, _unused):
            with owner.borrow("L", request) as loan, self._mutex:
                self._ensure_open()
                self._sql_local.connection = loan._check()
                try:
                    with loan.transaction():
                        yield self._db
                        self.library._content_session_fence(self._db, session_id)
                finally:
                    self._sql_local.connection = None

    def _live(self, connection: sqlite3.Connection, session_id: str) -> None:
        identifier(session_id)
        self._ensure_open()
        self._check_version(connection)
        # Atomic Job callbacks use only the supplied SQL connection. Their caller
        # performs the filesystem/journal preflight under root_mutex first.
        if connection is getattr(self._sql_local, "connection", None):
            self.library._content_session_fence(connection, session_id)
        if connection.execute(
            "SELECT 1 FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone():
            raise StateConflict("CONTENT_SESSION_DELETED")
        if (
            connection.execute(
                "SELECT 1 FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()
            is None
        ):
            raise StateConflict("CONTENT_SESSION_MISSING")

    @staticmethod
    def _selection(
        connection: sqlite3.Connection, session_id: str
    ) -> tuple[str | None, str | None]:
        row = connection.execute(
            "SELECT transcript_id,summary_id FROM content_selections WHERE session_id=?",
            (session_id,),
        ).fetchone()
        return (row[0], row[1]) if row is not None else (None, None)

    @staticmethod
    def _selection_versions(connection: sqlite3.Connection, session_id: str) -> tuple[int, int]:
        row = connection.execute(
            "SELECT transcript_version,summary_version FROM content_selections WHERE session_id=?",
            (session_id,),
        ).fetchone()
        return (row[0], row[1]) if row is not None else (0, 0)

    @staticmethod
    def _requested_settings(connection: sqlite3.Connection, session_id: str) -> str | None:
        row = connection.execute(
            "SELECT settings_key FROM content_summary_requests WHERE session_id=?", (session_id,)
        ).fetchone()
        return row[0] if row is not None else None

    def selection_state(self, session_id: str) -> dict[str, Any]:
        """One consistent read of both selections, their versions and requested settings."""
        with self._connection_read():
            self._live(self._db, session_id)
            transcript_id, summary_id = self._selection(self._db, session_id)
            transcript_version, summary_version = self._selection_versions(self._db, session_id)
            return {
                "session_id": session_id,
                "transcript_id": transcript_id,
                "transcript_version": transcript_version,
                "summary_id": summary_id,
                "summary_version": summary_version,
                "summary_settings_key": self._requested_settings(self._db, session_id),
            }

    def request_summary_settings(self, session_id: str, settings_key: str) -> None:
        """Record the latest admitted summary settings; selection versions stay unchanged."""
        # Required here; only publish_summary's optional key keeps None as ID-only CAS.
        text_value(settings_key, maximum=256, empty=False)
        with self._transaction(session_id) as connection:
            self._live(connection, session_id)
            connection.execute(
                "INSERT INTO content_summary_requests(session_id,settings_key) VALUES(?,?) "
                "ON CONFLICT(session_id) DO UPDATE SET settings_key=excluded.settings_key,"
                "request_count=request_count+1",
                (session_id, settings_key),
            )

    def _load(
        self,
        connection: sqlite3.Connection,
        revision_id: str,
        revision_type: str,
        *,
        checked_session: str | None = None,
    ) -> dict[str, Any]:
        identifier(revision_id)
        row = connection.execute(
            "SELECT * FROM content_revisions WHERE revision_id=?", (revision_id,)
        ).fetchone()
        if row is None:
            raise KeyError(revision_id)
        if checked_session is None or row["session_id"] != checked_session:
            # A caller that already checked this session under the same held mutex
            # (list_revisions) skips only that repeated filesystem/journal check.
            self._live(connection, row["session_id"])
        if row["revision_type"] != revision_type:
            raise ValidationError("CONTENT_REVISION_TYPE_MISMATCH")
        body = row["body"]
        if (
            not isinstance(body, str)
            or hashlib.sha256(body.encode("utf-8")).hexdigest() != row["sha256"]
        ):
            raise ValidationError("CONTENT_REVISION_INTEGRITY")
        try:
            value = json.loads(body)
        except (ValueError, RecursionError) as exc:
            raise ValidationError("CONTENT_REVISION_SCHEMA") from exc
        if (
            not isinstance(value, dict)
            or type(value.get("schema_version")) is not int
            or value["schema_version"] != 1
            or value.get("revision_id") != revision_id
            or value.get("session_id") != row["session_id"]
        ):
            raise ValidationError("CONTENT_REVISION_SCHEMA")
        value["revision_type"] = row["revision_type"]
        value.setdefault("kind", row["revision_type"])
        value["content_hash"] = row["sha256"]
        return value

    @staticmethod
    def _save(
        connection: sqlite3.Connection, body: dict[str, Any], revision_type: str, selected: bool
    ) -> None:
        encoded = _encode(body)
        connection.execute(
            "INSERT INTO content_revisions VALUES(?,?,?,?,?)",
            (
                body["revision_id"],
                body["session_id"],
                revision_type,
                encoded,
                hashlib.sha256(encoded.encode("utf-8")).hexdigest(),
            ),
        )
        connection.execute(
            "INSERT INTO content_events(session_id,revision_id,revision_type,selected) VALUES(?,?,?,?)",
            (body["session_id"], body["revision_id"], revision_type, int(selected)),
        )

    @staticmethod
    def _segments(segments: Sequence[Segment]) -> tuple[Segment, ...]:
        if not isinstance(segments, Sequence) or isinstance(segments, (str, bytes)):
            raise ValidationError("INVALID_TRANSCRIPT_SEGMENTS")
        result = tuple(segments)
        if len(result) > _MAX_ITEMS or any(not isinstance(item, Segment) for item in result):
            raise ValidationError("INVALID_TRANSCRIPT_SEGMENTS")
        if len({s.segment_id for s in result}) != len(result):
            raise ValidationError("DUPLICATE_SEGMENT_ID")
        last_times: dict[str | None, int] = {}
        for item in result:
            if item.timing_quality == "unverified":
                continue
            if item.start_ms < last_times.get(item.track_id, 0):
                raise ValidationError("UNORDERED_TRANSCRIPT_SEGMENTS")
            last_times[item.track_id] = item.start_ms
        return result

    def _create_transcript(
        self,
        connection: sqlite3.Connection,
        session_id: str,
        segments: tuple[Segment, ...],
        kind: str,
        parent_revision_id: str | None,
        expected_active: str | None,
        select: bool = True,
        audio_revision_id: str | None = None,
        coverage: dict[str, Any] | None = None,
        partial: bool = False,
        allow_draft_selection: bool = False,
        expected_version: int | None = None,
        fields: dict[str, object] | None = None,
        producer: dict[str, str] | None = None,
    ) -> str:
        self._live(connection, session_id)
        if parent_revision_id is not None:
            parent = self._load(connection, parent_revision_id, "transcript")
            if parent["session_id"] != session_id:
                raise ValidationError("CONTENT_PARENT_SESSION_MISMATCH")
        normalized, covered = _coverage(coverage, [item.segment_id for item in segments])
        complete = kind != "draft" and covered and not partial
        active, _ = self._selection(connection, session_id)
        version, _ = self._selection_versions(connection, session_id)
        selected = select and (complete or allow_draft_selection) and active == expected_active
        if expected_version is not None and version != expected_version:
            # A selection that moved away and back keeps its ID but not its version.
            selected = False
        revision_id = uuid4().hex
        body = {
            "schema_version": 1,
            "revision_id": revision_id,
            "session_id": session_id,
            "kind": "draft" if kind == "corrected" and not complete else kind,
            "segments": [asdict(item) for item in segments],
            "parent_revision_id": parent_revision_id,
            "complete": complete,
            "coverage": normalized,
            "audio_revision_id": audio_revision_id,
        }
        if fields:
            body.update(_body_fields(fields, [item.segment_id for item in segments], normalized))
        if producer is not None:
            body["producer"] = producer
        self._save(connection, body, "transcript", selected)
        connection.execute(
            "INSERT OR IGNORE INTO content_selections(session_id) VALUES(?)", (session_id,)
        )
        if selected:
            connection.execute(
                "UPDATE content_selections SET transcript_id=?,transcript_version=transcript_version+1 "
                "WHERE session_id=?",
                (revision_id, session_id),
            )
        return revision_id

    @staticmethod
    def _transcript_arguments(
        kind: str, parent_revision_id: str | None, expected_active: str | None
    ) -> None:
        if kind not in ("draft", "corrected", "edited"):
            raise ValidationError("INVALID_TRANSCRIPT_KIND")
        _expected(parent_revision_id)
        _expected(expected_active)

    def create_transcript(
        self,
        session_id: str,
        segments: Sequence[Segment],
        *,
        kind: str = "corrected",
        parent_revision_id: str | None = None,
        expected_active: str | None = None,
        audio_revision_id: str | None = None,
        coverage: dict[str, Any] | None = None,
    ) -> str:
        values = self._segments(segments)
        self._transcript_arguments(kind, parent_revision_id, expected_active)
        _expected(audio_revision_id)
        with self._transaction(session_id) as connection:
            return self._create_transcript(
                connection,
                session_id,
                values,
                kind,
                parent_revision_id,
                expected_active,
                audio_revision_id=audio_revision_id,
                coverage=coverage,
            )

    def transcript(self, revision_id: str) -> dict[str, Any]:
        with self._connection_read():
            self._ensure_open()
            return self._load(self._db, revision_id, "transcript")

    def active_transcript(self, session_id: str) -> dict[str, Any] | None:
        with self._connection_read():
            self._live(self._db, session_id)
            revision_id, _ = self._selection(self._db, session_id)
            return None if revision_id is None else self._load(self._db, revision_id, "transcript")

    def edit_segment(
        self,
        session_id: str,
        revision_id: str,
        segment_id: str,
        text: str,
        *,
        expected_active: str | None,
    ) -> str:
        text_value(text)
        identifier(segment_id)
        _expected(expected_active)
        with self._transaction(session_id) as connection:
            source = self._load(connection, revision_id, "transcript")
            if source["session_id"] != session_id:
                raise ValidationError("CONTENT_PARENT_SESSION_MISMATCH")
            segments = [Segment(**item) for item in source["segments"]]
            if not any(item.segment_id == segment_id for item in segments):
                raise KeyError(segment_id)
            edited = tuple(
                replace(item, text=text, provenance="user_assertion", timing_quality="unverified")
                if item.segment_id == segment_id
                else item
                for item in segments
            )
            # GS-P09b: an edit keeps the language facts, drops the edited segment's audio
            # source (the field goes when nothing is left) and writes no producer.
            inherited: dict[str, object] = {
                key: source[key]
                for key in ("language", "language_detected", "confidence_availability")
                if key in source
            }
            sources = source.get("segment_sources")
            if isinstance(sources, dict):
                inherited["segment_sources"] = {
                    key: value for key, value in sources.items() if key != segment_id
                }
            inherited["edited_segment_id"] = segment_id
            return self._create_transcript(
                connection,
                session_id,
                edited,
                "edited",
                revision_id,
                expected_active,
                audio_revision_id=source.get("audio_revision_id"),
                coverage=source.get("coverage"),
                partial=not source["complete"],
                fields=inherited,
            )

    def search(self, session_id: str, query: str) -> list[Segment]:
        text_value(query, maximum=4096)
        active = self.active_transcript(session_id)
        if active is None or not query:
            return []
        return [
            Segment(**item)
            for item in active["segments"]
            if query.casefold() in item["text"].casefold()
        ]

    @staticmethod
    def _claims(claims: Sequence[Claim]) -> tuple[Claim, ...]:
        if not isinstance(claims, Sequence) or isinstance(claims, (str, bytes)):
            raise ValidationError("INVALID_SUMMARY_CLAIMS")
        result = tuple(claims)
        if len(result) > _MAX_ITEMS or any(not isinstance(item, Claim) for item in result):
            raise ValidationError("INVALID_SUMMARY_CLAIMS")
        return result

    def _create_summary(
        self,
        connection: sqlite3.Connection,
        session_id: str,
        transcript_revision_id: str,
        claims: tuple[Claim, ...],
        template: str,
        expected_transcript: str | None,
        expected_summary: str | None,
        select: bool = True,
        coverage: dict[str, Any] | None = None,
        partial: bool = False,
        expected_transcript_version: int | None = None,
        expected_summary_version: int | None = None,
        settings_key: str | None = None,
        producer: dict[str, str] | None = None,
    ) -> str:
        self._live(connection, session_id)
        source = self._load(connection, transcript_revision_id, "transcript")
        if source["session_id"] != session_id:
            raise ValidationError("CONTENT_PARENT_SESSION_MISMATCH")
        source_segments = {s["segment_id"]: s for s in source["segments"]}
        encoded_claims = []
        for claim in claims:
            if any(ref not in source_segments for ref in claim.segment_ids):
                raise ValidationError("UNKNOWN_CLAIM_SEGMENT")
            provenance = {source_segments[ref]["provenance"] for ref in claim.segment_ids}
            encoded: dict[str, Any] = {
                "text": claim.text,
                "segment_ids": list(claim.segment_ids),
                "status": claim.status,
                "basis": canonical_basis(provenance, bool(claim.segment_ids)),
            }
            if claim.provider_basis is not None:
                # Optional v1 envelope field: the adapter's reference value only.
                encoded["provider_basis"] = claim.provider_basis
            encoded_claims.append(encoded)
        active_transcript, active_summary = self._selection(connection, session_id)
        transcript_version, summary_version = self._selection_versions(connection, session_id)
        requested = self._requested_settings(connection, session_id)
        normalized, covered = _coverage(coverage, list(source_segments))
        complete = source["complete"] and covered and not partial
        selected = (
            select
            and complete
            and active_transcript == expected_transcript == transcript_revision_id
            and active_summary == expected_summary
            and (
                expected_transcript_version is None
                or transcript_version == expected_transcript_version
            )
            and (expected_summary_version is None or summary_version == expected_summary_version)
            # An older settings request cannot replace the result of the latest one.
            and (settings_key is None or requested is None or requested == settings_key)
        )
        revision_id = uuid4().hex
        body = {
            "schema_version": 1,
            "revision_id": revision_id,
            "session_id": session_id,
            "transcript_revision_id": transcript_revision_id,
            "transcript_hash": source["content_hash"],
            "claims": encoded_claims,
            "template": template,
            "complete": complete,
            "coverage": normalized,
            "audio_revision_id": source.get("audio_revision_id"),
        }
        if settings_key is not None:
            body["settings_key"] = settings_key
        if producer is not None:
            body["producer"] = producer
        self._save(connection, body, "summary", selected)
        if selected:
            connection.execute(
                "UPDATE content_selections SET summary_id=?,summary_version=summary_version+1 WHERE session_id=?",
                (revision_id, session_id),
            )
        return revision_id

    def _publication_preflight(
        self, jobs: JobStore, attempt: AttemptRecord, session_id: str
    ) -> None:
        if not isinstance(jobs, JobStore) or not isinstance(attempt, AttemptRecord):
            raise ValidationError("INVALID_CONTENT_JOB_CONTEXT")
        with self._connection_read():
            self._live(self._db, session_id)
        with jobs._connection_read():
            jobs._ensure_open()
            path = jobs._db.execute("PRAGMA database_list").fetchone()[2]
            if Path(path) != self.library.db_path:
                raise ValidationError("CONTENT_JOB_DATABASE_MISMATCH")
            self._publication_session(jobs._db, attempt, session_id)

    @staticmethod
    def _publication_session(
        connection: sqlite3.Connection, attempt: AttemptRecord, session_id: str
    ) -> None:
        binding = connection.execute(
            "SELECT session_id FROM job_sessions WHERE job_id=?", (attempt.job_id,)
        ).fetchone()
        if binding is not None and binding[0] != session_id:
            raise StateConflict("CONTENT_JOB_SESSION_MISMATCH")

    def publish_transcript(
        self,
        jobs: JobStore,
        attempt: AttemptRecord,
        session_id: str,
        segments: Sequence[Segment],
        *,
        complete: bool = True,
        kind: str = "corrected",
        parent_revision_id: str | None = None,
        expected_active: str | None = None,
        audio_revision_id: str | None = None,
        coverage: dict[str, Any] | None = None,
        expected_transcript_version: int | None = None,
        producer: dict[str, str] | None = None,
        language: str | None = None,
        language_detected: str | None = None,
        confidence_availability: str | None = None,
        segment_sources: dict[str, Sequence[str]] | None = None,
        edited_segment_id: str | None = None,
    ) -> str:
        """Atomic fenced result, or an inactive draft checkpoint when incomplete.

        expected_transcript_version, captured with selection_state() when the work
        was planned, keeps a late result a candidate after the selection moved,
        including a move away and back to the same revision ID.

        GS-P09b: the optional body fields are checked here; a value outside its rule
        (a provider outside the Job kind's literal set included) omits that field only.
        """
        values = self._segments(segments)
        self._transcript_arguments(kind, parent_revision_id, expected_active)
        _expected(audio_revision_id)
        _expected_version(expected_transcript_version)
        normalized, covered = _coverage(coverage, [item.segment_id for item in values])
        if type(complete) is not bool or (complete and not covered):
            raise ValidationError("INVALID_CONTENT_COMPLETENESS")
        if not isinstance(jobs, JobStore):
            raise ValidationError("INVALID_CONTENT_JOB_CONTEXT")
        self._publication_preflight(jobs, attempt, session_id)
        job_kind = jobs.get(attempt.job_id).kind
        streaming = job_kind == "streaming_transcription"
        made = _producer(producer, job_kind)
        fields: dict[str, object] = {
            "language": language,
            "language_detected": language_detected,
            "confidence_availability": confidence_availability,
            "segment_sources": segment_sources,
            "edited_segment_id": edited_segment_id,
        }
        if complete and kind == "draft" and not streaming:
            raise ValidationError("PARTIAL_TRANSCRIPT_REQUIRES_CHECKPOINT")

        def publisher(connection: sqlite3.Connection) -> str:
            self._publication_session(connection, attempt, session_id)
            return self._create_transcript(
                connection,
                session_id,
                values,
                kind if complete else "draft",
                parent_revision_id,
                expected_active,
                select=complete,
                audio_revision_id=audio_revision_id,
                coverage=normalized,
                partial=not complete,
                allow_draft_selection=streaming and complete,
                expected_version=expected_transcript_version,
                fields=fields,
                producer=made,
            )

        _, revision_id = jobs._publish_with(
            attempt.job_id, attempt.attempt_id, attempt.fence, publisher, complete=complete
        )
        return revision_id

    def publish_summary(
        self,
        jobs: JobStore,
        attempt: AttemptRecord,
        session_id: str,
        transcript_revision_id: str,
        claims: Sequence[Claim],
        *,
        complete: bool = True,
        template: str = "meeting",
        expected_transcript: str | None = None,
        expected_summary: str | None = None,
        coverage: dict[str, Any] | None = None,
        expected_transcript_version: int | None = None,
        expected_summary_version: int | None = None,
        settings_key: str | None = None,
        producer: dict[str, str] | None = None,
    ) -> str:
        """Selected only if IDs, both captured selection versions and settings still match.

        A mismatch stores the result as a candidate of its original input.
        """
        values = self._claims(claims)
        text_value(template, maximum=128, empty=False)
        _expected(expected_transcript)
        _expected(expected_summary)
        _expected_version(expected_transcript_version)
        _expected_version(expected_summary_version)
        _settings_key(settings_key)
        if type(complete) is not bool or not isinstance(jobs, JobStore):
            raise ValidationError("INVALID_CONTENT_JOB_CONTEXT")
        self._publication_preflight(jobs, attempt, session_id)
        made = _producer(producer, jobs.get(attempt.job_id).kind)  # GS-P09b: producer only

        def publisher(connection: sqlite3.Connection) -> str:
            self._publication_session(connection, attempt, session_id)
            source = self._load(connection, transcript_revision_id, "transcript")
            normalized, covered = _coverage(
                coverage, [item["segment_id"] for item in source["segments"]]
            )
            if complete and (not source["complete"] or not covered):
                raise ValidationError("INCOMPLETE_SUMMARY_INPUT")
            return self._create_summary(
                connection,
                session_id,
                transcript_revision_id,
                values,
                template,
                expected_transcript,
                expected_summary,
                select=complete,
                coverage=normalized,
                partial=not complete,
                expected_transcript_version=expected_transcript_version,
                expected_summary_version=expected_summary_version,
                settings_key=settings_key,
                producer=made,
            )

        _, revision_id = jobs._publish_with(
            attempt.job_id, attempt.attempt_id, attempt.fence, publisher, complete=complete
        )
        return revision_id

    def list_revisions(self, session_id: str, kind: str | None = None) -> list[dict[str, Any]]:
        if kind not in (None, "transcript", "summary", "draft", "corrected", "edited"):
            raise ValidationError("INVALID_CONTENT_REVISION_FILTER")
        with self._connection_read():
            self._live(self._db, session_id)
            active_transcript, active_summary = self._selection(self._db, session_id)
            requested = self._requested_settings(self._db, session_id)
            values = []
            for row in self._db.execute(
                "SELECT revision_id,revision_type FROM content_revisions "
                "WHERE session_id=? ORDER BY rowid",
                (session_id,),
            ).fetchall():
                value = self._load(self._db, row[0], row[1], checked_session=session_id)
                if kind is not None and kind not in (row[1], value.get("kind")):
                    continue
                value["selected"] = value["revision_id"] in (active_transcript, active_summary)
                if row[1] == "summary":
                    value["stale"] = value["transcript_revision_id"] != active_transcript
                    value["freshness"], value["freshness_reason"] = summary_freshness(
                        value, active_transcript, requested
                    )
                values.append(value)
            return values

    def content_pointers(self, session_id: str) -> dict[str, Any]:
        """GS-P09a: active and machine-latest pointers, computed from rows (DDL 0).

        The machine latest is the last complete corrected transcript a ``transcription``
        Job published as its final result; the partial is the last checkpoint of such a
        Job and is shown only after that latest. Streaming, diarization, edits, direct
        creation and unknown origins never count. Without a jobs table the machine
        values are None and ``origin_known`` is false. A Job read failure is the closed
        ``JOB_ORIGIN_UNAVAILABLE`` (never a guessed None).
        """
        with self._connection_read():
            self._live(self._db, session_id)
            active_transcript, active_summary = self._selection(self._db, session_id)
            rows = self._db.execute(
                "SELECT revision_id,revision_type FROM content_revisions "
                "WHERE session_id=? ORDER BY rowid",
                (session_id,),
            ).fetchall()
            present, links = content_origins(self._db, [row[0] for row in rows])
            loaded: dict[str, dict[str, Any]] = {}

            def body(revision_id: str, revision_type: str) -> dict[str, Any]:
                if revision_id not in loaded:
                    loaded[revision_id] = self._load(
                        self._db, revision_id, revision_type, checked_session=session_id
                    )
                return loaded[revision_id]

            latest: tuple[int, str] | None = None
            partial: tuple[int, str] | None = None
            if present:
                for index, (revision_id, revision_type) in enumerate(rows):
                    link = links.get(revision_id)
                    if (
                        revision_type != "transcript"
                        or not isinstance(link, ContentOrigin)
                        or link.kind != "transcription"
                    ):
                        continue
                    value = body(revision_id, revision_type)
                    if link.link == "attempts":
                        if value.get("complete") is True and value.get("kind") == "corrected":
                            latest = (index, revision_id)
                    else:
                        partial = (index, revision_id)
                if partial is not None and latest is not None and partial[0] < latest[0]:
                    partial = None

            def view(revision_id: str | None, revision_type: str) -> dict[str, Any] | None:
                if revision_id is None:
                    return None
                value = body(revision_id, revision_type)
                link = links.get(revision_id)
                coverage = value.get("coverage")
                planned = coverage.get("planned", []) if isinstance(coverage, dict) else []
                return {
                    "revision_id": revision_id,
                    "job_id": link.job_id if isinstance(link, ContentOrigin) else None,
                    "audio_revision_id": value.get("audio_revision_id"),
                    "planned": list(planned) if isinstance(planned, list) else [],
                }

            return {
                "session_id": session_id,
                "origin_known": present,
                "active_transcript": view(active_transcript, "transcript"),
                "active_summary": view(active_summary, "summary"),
                "machine_latest_transcript": view(latest[1] if latest else None, "transcript"),
                "machine_latest_partial": view(partial[1] if partial else None, "transcript"),
            }

    def event_log(self, session_id: str) -> list[dict[str, Any]]:
        """GS-P09a: content events in order with the publisher classification.

        A selection is actor ``user``, cause ``selection``. A publication carries the
        origin (Job kind, ``user``, ``user_or_direct``, ``direct`` or ``unknown``) with
        its job and attempt IDs. A Job read failure is the closed JOB_ORIGIN_UNAVAILABLE.
        """
        with self._connection_read():
            self._live(self._db, session_id)
            events = self._db.execute(
                "SELECT revision_id,revision_type FROM content_events "
                "WHERE session_id=? ORDER BY event_id",
                (session_id,),
            ).fetchall()
            present, links = content_origins(self._db, [row[0] for row in events])
            loaded: dict[str, dict[str, Any]] = {}
            values = []
            for revision_id, event_type in events:
                selected = event_type.startswith("select_")
                revision_type = event_type.removeprefix("select_")
                if selected:
                    origin, job_id, attempt_id = None, None, None
                else:
                    if revision_id not in loaded:
                        loaded[revision_id] = self._load(
                            self._db, revision_id, revision_type, checked_session=session_id
                        )
                    origin, job_id, attempt_id = _origin(
                        present, links.get(revision_id), loaded[revision_id]
                    )
                values.append(
                    {
                        "revision_id": revision_id,
                        "revision_type": revision_type,
                        "cause": "selection" if selected else "publication",
                        "actor": "user" if selected else None,
                        "origin": origin,
                        "job_id": job_id,
                        "attempt_id": attempt_id,
                    }
                )
            return values

    def _select(
        self, session_id: str, revision_id: str, expected_active: str | None, revision_type: str
    ) -> bool:
        _expected(expected_active)
        with self._transaction(session_id) as connection:
            source = self._load(connection, revision_id, revision_type)
            self._live(connection, session_id)
            if source["session_id"] != session_id:
                raise ValidationError("CONTENT_SELECTION_SESSION_MISMATCH")
            active_transcript, active_summary = self._selection(connection, session_id)
            active = active_transcript if revision_type == "transcript" else active_summary
            if active != expected_active:
                return False
            column = "transcript_id" if revision_type == "transcript" else "summary_id"
            version = "transcript_version" if revision_type == "transcript" else "summary_version"
            connection.execute(
                f"UPDATE content_selections SET {column}=?,{version}={version}+1 "
                "WHERE session_id=?",
                (revision_id, session_id),
            )
            connection.execute(
                "INSERT INTO content_events(session_id,revision_id,revision_type,selected) "
                "VALUES(?,?,?,1)",
                (session_id, revision_id, "select_" + revision_type),
            )
            return True

    def select_transcript(
        self, session_id: str, revision_id: str, *, expected_active: str | None
    ) -> bool:
        return self._select(session_id, revision_id, expected_active, "transcript")

    def select_summary(
        self, session_id: str, revision_id: str, *, expected_active: str | None
    ) -> bool:
        return self._select(session_id, revision_id, expected_active, "summary")

    def create_summary(
        self,
        session_id: str,
        transcript_revision_id: str,
        claims: Sequence[Claim],
        *,
        template: str = "meeting",
        expected_transcript: str | None = None,
        expected_summary: str | None = None,
        coverage: dict[str, Any] | None = None,
    ) -> str:
        text_value(template, maximum=128, empty=False)
        _expected(expected_transcript)
        _expected(expected_summary)
        values = self._claims(claims)
        with self._transaction(session_id) as connection:
            return self._create_summary(
                connection,
                session_id,
                transcript_revision_id,
                values,
                template,
                expected_transcript,
                expected_summary,
                coverage=coverage,
            )

    def claim_evidence(self, revision_id: str) -> list[dict[str, Any]]:
        """Read-only evidence view of a summary against its fixed source revision.

        Recomputes each claim's canonical basis from the original transcript revision
        and compares it with the stored value; nothing is rewritten. A mismatch, an
        invalid stored value or an unreadable source is "evidence unverifiable"
        (``CONTENT_CLAIM_BASIS_MISMATCH`` / ``source_ok=False``) and never seekable.
        """
        with self._connection_read():
            self._ensure_open()
            summary = self._load(self._db, revision_id, "summary")
            try:
                source = self._load(self._db, summary["transcript_revision_id"], "transcript")
                segments = {item["segment_id"]: item for item in source["segments"]}
                source_ok = source["content_hash"] == summary.get("transcript_hash")
            except (KeyError, ValidationError, StateConflict):
                segments, source_ok = {}, False
            claims = summary.get("claims", [])
            if not isinstance(claims, list):
                raise ValidationError("CONTENT_REVISION_SCHEMA")
            views = []
            for index, claim in enumerate(claims):
                views.append(_claim_view(index, claim, segments, source_ok))
            return views

    def select_summary_candidate(
        self,
        session_id: str,
        revision_id: str,
        *,
        expected: SummarySelectionExpectation,
        allow_outdated: bool = False,
    ) -> bool:
        """Select a summary only if the presented snapshot still holds exactly.

        Every snapshot field (both IDs, both versions, the requested settings key, None
        included) is compared inside the transaction; a mismatch returns False with no
        write. A partial candidate is refused; an earlier-transcript/settings or
        unverifiable candidate needs ``allow_outdated`` after an explicit confirmation.
        """
        if type(expected) is not SummarySelectionExpectation or type(allow_outdated) is not bool:
            raise ValidationError("INVALID_SUMMARY_SELECTION_EXPECTATION")
        identifier(revision_id)
        if expected.session_id != session_id:
            raise ValidationError("CONTENT_SELECTION_SESSION_MISMATCH")
        with self._transaction(session_id) as connection:
            target = self._load(connection, revision_id, "summary")
            self._live(connection, session_id)
            if target["session_id"] != session_id:
                raise ValidationError("CONTENT_SELECTION_SESSION_MISMATCH")
            if not target.get("complete"):
                raise StateConflict("CONTENT_SUMMARY_NOT_COMPLETE")
            transcript_id, summary_id = self._selection(connection, session_id)
            transcript_version, summary_version = self._selection_versions(connection, session_id)
            observed = (
                transcript_id,
                transcript_version,
                summary_id,
                summary_version,
                self._requested_settings(connection, session_id),
            )
            if observed != (
                expected.transcript_id,
                expected.transcript_version,
                expected.summary_id,
                expected.summary_version,
                expected.summary_settings_key,
            ):
                return False
            if not summary_is_current(target, expected) and not allow_outdated:
                raise StateConflict("CONTENT_SUMMARY_OUTDATED_CONFIRMATION_REQUIRED")
            connection.execute(
                "UPDATE content_selections SET summary_id=?,summary_version=summary_version+1 "
                "WHERE session_id=?",
                (revision_id, session_id),
            )
            connection.execute(
                "INSERT INTO content_events(session_id,revision_id,revision_type,selected) "
                "VALUES(?,?,?,1)",
                (session_id, revision_id, "select_summary"),
            )
            return True

    def summary(self, revision_id: str) -> dict[str, Any]:
        with self._connection_read():
            self._ensure_open()
            value = self._load(self._db, revision_id, "summary")
            active, _ = self._selection(self._db, value["session_id"])
            value["stale"] = value["transcript_revision_id"] != active
            value["freshness"], value["freshness_reason"] = summary_freshness(
                value, active, self._requested_settings(self._db, value["session_id"])
            )
            return value

    def active_summary(self, session_id: str) -> dict[str, Any] | None:
        with self._connection_read():
            self._live(self._db, session_id)
            _, revision_id = self._selection(self._db, session_id)
            return None if revision_id is None else self.summary(revision_id)

    def export_transcript(self, revision_id: str, format: str) -> str:
        value = self.transcript(revision_id)
        if format == "json":
            # GS-P09b: an allowlist projection of the transcript() result; producer,
            # sources, language facts and unknown keys never leave in a user file.
            return _encode({key: value[key] for key in _EXPORT_KEYS if key in value})
        if format == "txt":
            return "\n".join(item["text"] for item in value["segments"])
        if format not in ("srt", "vtt"):
            raise ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")
        cues = []
        for number, item in enumerate(value["segments"], 1):
            start = _timestamp(item["start_ms"], format)
            end = _timestamp(item["end_ms"], format)
            text = item["text"].replace("\r\n", "\n").replace("\r", "\n")
            text = "\n".join(line for line in text.split("\n") if line.strip())
            if format == "vtt":
                text = html.escape(text)
            cues.append(f"{number}\n{start} --> {end}\n{text}\n")
        return ("WEBVTT\n\n" if format == "vtt" else "") + "\n".join(cues)

    def job_record(self, job_id: str, *, final: bool) -> dict[str, Any] | None:
        """GS-P09b: the stored record of a content Job for ``job_progress`` (DDL 0).

        ``final`` reads the ``attempts`` link (a SUCCEEDED Job's result); otherwise the
        last ``job_checkpoints`` link in insertion order. Read-only on the open read
        connection with no JobStore lock. A missing table is no record; any other
        SQLite failure is the closed ``JOB_ORIGIN_UNAVAILABLE``.
        """
        identifier(job_id)
        link = "attempts" if final else "job_checkpoints"
        with self._connection_read():
            self._ensure_open()
            try:
                rows = _jobs._origin_rows(
                    self._db,
                    f"SELECT l.result_ref,r.revision_type FROM {link} l "
                    "JOIN content_revisions r ON r.revision_id=l.result_ref "
                    "WHERE l.job_id=? ORDER BY l.rowid DESC LIMIT 1",
                    (job_id,),
                )
            except sqlite3.Error as error:
                if "no such table" in str(error):
                    return None
                raise ValidationError("JOB_ORIGIN_UNAVAILABLE") from error
            if not rows:
                return None
            revision_id, revision_type = rows[0]
            value = self._load(self._db, revision_id, revision_type)
            return {
                "revision_id": revision_id,
                "revision_type": revision_type,
                "coverage": value.get("coverage"),
            }

    @property
    def _db(self) -> sqlite3.Connection:
        return getattr(self._sql_local, "connection", None) or self._connection

    @contextmanager
    def _connection_read(self) -> Iterator[None]:
        self._ensure_open()
        if getattr(self._sql_local, "connection", None) is not None or self._sql_owner is None:
            with self._mutex:
                yield
            return
        try:
            with self._sql_owner.borrow("R") as loan, loan.transaction():
                self._sql_local.connection = loan._raw()
                try:
                    with self._mutex:
                        self._ensure_open()
                        yield
                finally:
                    self._sql_local.connection = None
        except _sql._LaneError as error:
            if not _sql._known_failure(error):
                raise
            if self._sql_owner.state != "OPEN":
                raise StateConflict("CONTENT_STORE_CLOSED") from None
            raise ValidationError("UNSUPPORTED_CONTENT_LIBRARY_SCHEMA") from error


def _timestamp(value: int, format: str) -> str:
    seconds, milliseconds = divmod(value, 1000)
    minutes, seconds = divmod(seconds, 60)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{seconds:02}{',' if format == 'srt' else '.'}{milliseconds:03}"
