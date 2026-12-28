"""SQLite-authoritative catalog, manifest projection and conservative recovery."""

from __future__ import annotations

import json
import logging
import os
import sqlite3
import sys
import threading
import time
import uuid
import weakref
from collections import deque
from collections.abc import Callable, Iterator
from collections.abc import Set as AbstractSet
from contextlib import ExitStack, contextmanager, nullcontext
from dataclasses import dataclass
from hashlib import sha256 as _history_digest
from pathlib import Path
from time import monotonic as _entry_clock
from time import monotonic as _publication_clock
from time import monotonic as _registration_clock
from time import sleep as _entry_wait
from time import sleep as _registration_wait
from types import TracebackType
from typing import Any, BinaryIO, Literal, NoReturn, Protocol

from recoryn import maintenance as _maintenance
from recoryn.domain import (
    PCMBlock,
    Session,
    SessionState,
    StateConflict,
    ValidationError,
    transition_session,
)
from recoryn.domain.capture_health import (
    CaptureReceipt,
    GapFact,
    observed_interval,
    stable_id,
    track_loss,
    validate_snapshot,
)
from recoryn.domain.capture_health import (
    encoded as health_encoded,
)

from . import _library_db as _sql
from . import _safe as _safe_io
from ._coordination import (
    ProducerKind,
    RetryWriteObservation,
    _birth_close,
    _birth_finish,
    _birth_open,
    _BirthScope,
    bounded_sealed_reads,
    register_intent_check,
    register_staging_view,
    retry_sealed_read,
    root_mutex,
    unregister_intent_check,
    unregister_staging_view,
)
from ._safe import (
    MAX_JSON_BYTES,
    SCHEMA_VERSION,
    active_store_root,
    atomic_json,
    canonical,
    check_path,
    identifier,
    integer,
    mkdir,
    open_file,
    read_json,
    remove_tree,
    safe_path,
    schema,
    sha256,
    strict_json,
)
from .chunks import (
    ChunkDescriptor,
    ChunkWriter,
    JournalPrefix,
    SealedChunk,
    has_active_writer,
    issued_descriptor,
    scan_prefix,
    verify_bundle,
)
from .deletion_history import (
    LIFETIME_NS,
    DeletionHistoryIndex,
    HistoryClockSample,
    HistoryEntry,
    read_format_one,
    staged_name,
)


def _bounded_health_projection(value: dict[str, Any]) -> dict[str, Any]:
    """A byte-bounded compatibility view; canonical rows keep the full facts."""
    result: dict[str, Any] = json.loads(health_encoded(value))
    if len(canonical(result)) <= 60 * 1024:
        return result
    result["detail_complete"] = False
    for key in ("backend_events", "epochs"):
        entries = result.get(key, [])
        while entries and len(canonical(result)) > 60 * 1024:
            removed = max(1, len(entries) // 2)
            del entries[:removed]
            result[key + "_omitted"] = result.get(key + "_omitted", 0) + removed
    for track in result.get("tracks", {}).values():
        for key in ("events", "gaps", "loss_ranges"):
            entries = track.get(key, [])
            while entries and len(canonical(result)) > 60 * 1024:
                removed = max(1, len(entries) // 2)
                del entries[:removed]
                track[key + "_omitted"] = track.get(key + "_omitted", 0) + removed
                track["detail_complete"] = False
                if key == "gaps":
                    track["gap_detail_truncated"] = True
    if len(canonical(result)) > 60 * 1024:
        keep = {
            "health_schema_version",
            "health_version",
            "capture_run_id",
            "checkpoint_seq",
            "run_status",
            "has_unknown",
            "detail_complete",
            "tracks",
            "health_status",
            "health_error",
            "legacy_archive_run_id",
            "deferred_run_id",
            "deferred_prior",
        }
        result = {key: val for key, val in result.items() if key in keep}
        for track in result.get("tracks", {}).values():
            for key in ("events", "gaps", "loss_ranges"):
                track.pop(key, None)
            track["detail_complete"] = False
    # Even unusual legacy metadata cannot make a compatibility view unbounded.
    while len(canonical(result)) > 60 * 1024 and result.get("tracks"):
        result["tracks"].pop(next(iter(result["tracks"])))
        result["tracks_omitted"] = result.get("tracks_omitted", 0) + 1
    return result


_Listing = tuple[tuple[int, int, int], frozenset[str], bool, bool]
_UNFINISHED = frozenset(
    {
        SessionState.CREATED,
        SessionState.RECORDING,
        SessionState.PAUSED,
        SessionState.FINALIZING,
        SessionState.INTERRUPTED,
    }
)
_DELETION_STATUSES = frozenset({"DELETE_PENDING", "DELETED_LOCAL"})
_HISTORY_UNAVAILABLE = "DELETION_HISTORY_UNAVAILABLE"
# DEF-FINALIZE-RECEIPT (decisions-r1..r3, sealed case-space section 1.1): management
# work renews a receipt with less than this left at its refresh points. The receipt-
# dependent windows after a refresh point measured at most 1.67 s here; 15 s is half the
# lifetime and covers data growth and slower runners (a refresh costs one journal check).
MANAGEMENT_RENEW_MARGIN_NS = 15_000_000_000
# DEF-HISTORY-CLOCK-STEP (decisions r1 (b)): the ordinary time-sync range. A receipt whose two
# elapsed values are non-negative and differ by at most this is renewed at the management refresh
# point; a larger skew or a regression keeps the closed failure (GS11a, amended by addendum).
MANAGEMENT_CLOCK_SKEW_RENEW_NS = 1_000_000_000
# FIX-R23 (U2P-R-23, F2): once a registration COMMIT has returned, publication waits for
# root on its own clock in slices up to this safety limit; never the registration
# deadline (the chunk is already durable). Beyond it: REGISTRATION_PUBLICATION_STALLED.
_PUBLICATION_ROOT_LIMIT = 60.0
_PUBLICATION_ROOT_SLICE = 0.5
# DEF-G15-R1: the recorder's health thread waits briefly for root (W: per acquisition,
# and a cumulative budget per bound); every health bound waits for root after its
# COMMIT returned (T_post, decision D-9 (i)) so a short root holder never leaves a
# sticky session fence. Beyond either limit the bound defers (_HealthDeferred).
_HEALTH_ROOT_WAIT = 0.05
_HEALTH_ROOT_BUDGET = 0.15
_HEALTH_POST_COMMIT_LIMIT = 1.0
_HEALTH_POST_COMMIT_SLICE = 0.5
# DEF-TPOST-OBS: a post-COMMIT root wait at least this long, or a stall, is kept in
# _publication_waits (phase health_post_commit); a stall also warns once.
_HEALTH_POST_RECORD_SECONDS = 0.1
_PUBLICATION_WARN_SECONDS = 5.0
# FIX-R24 (U2P-R-24): a sealer's capture registration waits for D, root and the gate
# dict lock before its COMMIT without the registration deadline, up to this limit from
# its entry on the same clock (same slice and warning threshold as F2). Beyond it:
# REGISTRATION_ADMISSION_STALLED. Waits shorter than the record threshold are routine
# contention and are not kept in the ring.
_ADMISSION_LIMIT = 60.0
_ADMISSION_RECORD_SECONDS = 0.1
_log = logging.getLogger(__name__)
# A directory mtime ticks coarsely (0.5-1 ms measured on NTFS here, 2 s on FAT), so
# two changes in one tick share a stamp. A listing settles the stamp only when it was
# observed longer than this after that mtime; every later change lands in a later tick.
_STAMP_SETTLE_NS = 2_500_000_000


@dataclass(frozen=True)
class _JournalObservation:
    version: int
    epoch: int
    stamp: tuple[int, int, int] | None
    started_ns: int
    journal: dict[str, int] | None
    names: frozenset[str]
    settled: bool
    content_failure: bool = False


class LiveOwner(Protocol):
    """An in-process owner, such as a recording service, that may still write a session."""

    def is_live(self) -> bool: ...


@dataclass(frozen=True)
class CaptureControlContext:
    """Issued to one registered capture controller after real source/worker ACKs.

    This is an in-process capability, not a caller's statement about global
    deletion history, and not an OS liveness proof for arbitrary processes.
    """

    root: Path
    instance: str
    session_id: str
    owner: weakref.ref[LiveOwner]
    registration: object
    run_id: str
    thread_id: int
    issuer: object


def _detail(
    kind: str,
    source: str | None,
    status: str,
    chunk_id: str | None = None,
    frames: int = 0,
    tail_bytes: int = 0,
) -> dict[str, Any]:
    return {
        "kind": kind,
        "source": source,
        "status": status,
        "chunk_id": chunk_id,
        "frames": frames,
        "tail_bytes": tail_bytes,
    }


def _display_name(name: str) -> str | None:
    try:
        return identifier(name)
    except ValueError:
        return None


class Library:
    """One writer per library, with an internal lock for cooperating threads.

    Methods serialize SQLite transactions and filesystem projection. WAL/FULL,
    file fsync and atomic rename do not promise physical power-loss durability.
    """

    # Bind JobStore's database identity to its existing owner, never a second
    # Library connection/OS lock or a copied journal/coordination implementation.
    _job_authorities: weakref.WeakValueDictionary[Path, Library] = weakref.WeakValueDictionary()
    _job_scope = threading.local()

    def __init__(
        self,
        root: Path,
        *,
        history_clock: Callable[[], HistoryClockSample] | None = None,
        defer_history: bool = False,
    ) -> None:
        self.root = active_store_root(root)  # GF-14: before any directory or lock
        self._mutex = root_mutex(self.root)
        # G09a a-2b1: this constructor's birth (reservation, actual use, BIRTH admission);
        # retired only by the real close (seal addendum r6, canonical §6 :1006).
        self._resource: _BirthScope | None = None
        self._lock_file: BinaryIO | None = None
        self._connection: sqlite3.Connection | None = None
        self._sql_owner: _sql._DatabaseOwner | None = None
        self._sql_current = threading.local()
        self._sql_capture = threading.local()
        self._sql_bounds = threading.local()
        self._sql_gates_lock = threading.Lock()
        self._sql_gates: dict[str, _sql._RankGate] = {}
        self._sql_closing = False
        self._sql_fenced = _TargetFences()
        # FIX-R23 diagnostics: (kind, seconds, acquired/stalled, past registration deadline)
        # of every post-COMMIT root wait; RAM only, no path, session id or secret.
        self._publication_waits: deque[dict[str, Any]] = deque(maxlen=32)
        self._authority = DeletionHistoryIndex(
            self.root, clock=history_clock or HistoryClockSample.now
        )
        self._history_reader = threading.local()
        self._authority_leases = threading.local()
        self._capture_scopes = threading.local()
        self._writer_revisit = threading.local()  # FIX-R19: _writer_intent's 2nd look
        self._capture_issuer = object()
        self._capture_owners: dict[int, tuple[object, weakref.ref[LiveOwner], str]] = {}
        self._authority_stamp: tuple[int, int, int] | None = None
        self._authority_seen_stamp: tuple[int, int, int] | None = None
        self._visibility_ready = False
        self._intent_publication_locks: dict[str, Any] = {}
        self._reserved_intents: dict[str, int] = {}
        # Exact process-local ownership, never a PID/name-only exemption. The
        # optional identity is filled only after this actor opens its file xb.
        self._staged_files: dict[Path, tuple[str, str, object, tuple[int, int] | None]] = {}
        self._staged_lifetimes: set[object] = set()
        self._stage_epoch = 0
        self._history_conflict: str | None = None
        self._live_owners: dict[str, dict[int, weakref.ref[LiveOwner]]] = {}
        self._session_locks: dict[str, Any] = {}
        self._claims: dict[str, int] = {}
        self._exclusive_claims: set[str] = set()
        # Bumped under root_mutex before this Library writes a deletion journal,
        # so a journal read outside the mutex can be validated cheaply.
        self._history_version = 0
        # FIX-R20: the management preflight's last accepted observation (reused only
        # while _verified_health_index() still finds it current).
        self._health_verified: _JournalObservation | None = None
        # Loose SQL can change DB facts without publishing the capture index.
        # This uncertainty never revokes or renews management's history receipt.
        self._capture_index_version = 0
        self._capture_index_stale = True
        self._observation_epoch = 0
        self._published_observation = 0
        self._intent_failure: _JournalObservation | None = None
        # Validated journal (session -> generation) and the journal directory stamp
        # it was read at. Updated in the same root_mutex section that publishes an
        # intent; any other change to the directory forces a full re-validation.
        # G09a a-2a: the physical version this open accepts on reads ((1,) for a legacy file
        # after bootstrap, (2,) for a registered current file); set by the constructor gate.
        self._format_versions: tuple[int, ...] = (1,)
        self._intent_journal: dict[str, int] | None = None
        self._intent_stamp: tuple[int, int, int] | None = None
        self._intent_names: set[str] | frozenset[str] = set()  # entry names the index implies
        self._intent_settled = False  # a settled listing at _intent_stamp matched them
        # Capture-path listing (stamp, names, unfinished, settled) while the index is
        # not current. It never opens an entry.
        self._journal_listing: _Listing | None = None
        # Session-wide observation debt survives run changes even if marker I/O fails.
        # G-P08b: each fact names its run (None: unknown run); the lock is a leaf (I6):
        # held only for O(1) dict/set work, never across SQL, another lock or a wait.
        self._deferred_health_facts: dict[str, set[str | None]] = {}
        self._deferred_health_lock = threading.Lock()
        # The birth comes before the first resource effect (mkdir, lock, connect).
        self._resource = _birth_open(
            ProducerKind.LIBRARY_CONTROL, self.root / "library.sqlite", "library"
        )
        try:
            mkdir(self.root)
            self.db_path = safe_path(self.root, "library.sqlite")
            for suffix in ("-wal", "-shm", "-journal"):
                safe_path(self.root, "library.sqlite" + suffix)
        except BaseException:
            self._retire_resource()
            raise
        try:
            self._acquire_lock()
            connection = sqlite3.connect(self.db_path, timeout=5, check_same_thread=False)
            self._connection = connection
            connection.row_factory = sqlite3.Row
            # G09a a-2a (D-4): the format verdict and the broken-GS11 evidence (P1/P2) come
            # before any bootstrap write, so a refused file keeps its bytes (CREATE 0, M02).
            physical = _maintenance.physical_version(connection)
            if (
                physical not in _maintenance.open_versions(connection, "library")
                or _maintenance.partial_evidence(connection) is not None
            ):
                raise ValidationError("Unsupported library schema")
            self._format_versions = (2,) if physical == 2 else (1,)
            with _sql._bootstrap_write(self.db_path, connection):
                if _maintenance.physical_version(connection) != physical:
                    raise ValidationError("Unsupported library schema")
                existing = connection.execute(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='sessions'"
                ).fetchone()
                journal = safe_path(self.root, "deletion-journal")
                self._missing_deletion_history = bool(existing and not journal.exists())
                connection.execute("PRAGMA journal_mode=WAL")
                connection.execute("PRAGMA synchronous=FULL")
                connection.execute("PRAGMA foreign_keys=ON")
                # A registered current file (physical 2) gets no management write at all.
                connection.executescript(
                    ""
                    if physical == 2
                    else """
                BEGIN IMMEDIATE;
                CREATE TABLE IF NOT EXISTS sessions (
                    session_id TEXT PRIMARY KEY, state TEXT NOT NULL, state_version INTEGER NOT NULL,
                    generation INTEGER NOT NULL DEFAULT 0,
                    manifest_sync_pending INTEGER NOT NULL DEFAULT 1,
                    finalized_chunks TEXT, capture_health TEXT NOT NULL DEFAULT '{}'
                );
                CREATE TABLE IF NOT EXISTS chunks (
                    chunk_id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                    relative_path TEXT UNIQUE NOT NULL, descriptor TEXT NOT NULL,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id)
                );
                CREATE TABLE IF NOT EXISTS storage_events (
                    event_id INTEGER PRIMARY KEY, session_id TEXT NOT NULL,
                    kind TEXT NOT NULL, state_version INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS deleted_sessions (
                    session_id TEXT PRIMARY KEY, generation INTEGER NOT NULL,
                    status TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS storage_visible_sessions (
                    session_id TEXT PRIMARY KEY,
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS storage_pending_deletions (
                    session_id TEXT PRIMARY KEY
                );
                CREATE TABLE IF NOT EXISTS storage_catalog_meta (
                    singleton INTEGER PRIMARY KEY CHECK(singleton=1), version INTEGER NOT NULL
                );
                INSERT OR IGNORE INTO storage_catalog_meta VALUES(1,0);
                CREATE TRIGGER IF NOT EXISTS storage_catalog_insert AFTER INSERT ON sessions
                BEGIN
                    UPDATE storage_catalog_meta SET version=version+1 WHERE singleton=1;
                END;
                CREATE TRIGGER IF NOT EXISTS storage_catalog_change
                AFTER UPDATE OF state,state_version,generation ON sessions
                WHEN OLD.state!=NEW.state OR OLD.state_version!=NEW.state_version OR OLD.generation!=NEW.generation
                BEGIN
                    UPDATE storage_catalog_meta SET version=version+1 WHERE singleton=1;
                END;
                CREATE TRIGGER IF NOT EXISTS storage_catalog_delete AFTER DELETE ON sessions
                BEGIN
                    UPDATE storage_catalog_meta SET version=version+1 WHERE singleton=1;
                END;
                CREATE TRIGGER IF NOT EXISTS storage_visible_insert AFTER INSERT ON sessions
                WHEN NOT EXISTS(SELECT 1 FROM deleted_sessions WHERE session_id=NEW.session_id)
                BEGIN
                    INSERT OR IGNORE INTO storage_visible_sessions VALUES(NEW.session_id);
                END;
                CREATE TRIGGER IF NOT EXISTS storage_visible_delete AFTER INSERT ON deleted_sessions
                BEGIN
                    DELETE FROM storage_visible_sessions WHERE session_id=NEW.session_id;
                    INSERT OR IGNORE INTO storage_pending_deletions VALUES(NEW.session_id);
                END;
                CREATE TABLE IF NOT EXISTS capture_health_runs (
                    session_id TEXT NOT NULL, capture_run_id TEXT NOT NULL,
                    schema_version INTEGER NOT NULL, health_version INTEGER NOT NULL,
                    checkpoint_seq INTEGER NOT NULL, status TEXT NOT NULL, payload TEXT NOT NULL,
                    PRIMARY KEY(session_id,capture_run_id),
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS capture_health_tracks (
                    session_id TEXT NOT NULL, capture_run_id TEXT NOT NULL,
                    track_id TEXT NOT NULL, epoch_id TEXT NOT NULL, payload TEXT NOT NULL,
                    PRIMARY KEY(session_id,capture_run_id,track_id,epoch_id),
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
                    FOREIGN KEY(session_id,capture_run_id) REFERENCES capture_health_runs(session_id,capture_run_id) ON DELETE CASCADE
                );
                CREATE TABLE IF NOT EXISTS capture_health_events (
                    session_id TEXT NOT NULL, event_id TEXT NOT NULL,
                    capture_run_id TEXT NOT NULL, ordinal INTEGER NOT NULL, payload TEXT NOT NULL,
                    gap_id TEXT NOT NULL DEFAULT '', kind TEXT NOT NULL DEFAULT '', digest TEXT NOT NULL DEFAULT '',
                    PRIMARY KEY(session_id,event_id),
                    FOREIGN KEY(session_id) REFERENCES sessions(session_id) ON DELETE CASCADE,
                    FOREIGN KEY(session_id,capture_run_id) REFERENCES capture_health_runs(session_id,capture_run_id) ON DELETE CASCADE
                );
                CREATE INDEX IF NOT EXISTS capture_health_event_order ON capture_health_events(session_id,capture_run_id,ordinal,event_id);
                CREATE UNIQUE INDEX IF NOT EXISTS capture_health_gap_phase ON capture_health_events(session_id,gap_id,kind);
                PRAGMA user_version=1;
                COMMIT;
            """
                )
                if not self._missing_deletion_history:
                    mkdir(journal)
                coordinator = _sql._coordinator_for(self.db_path)
                self._sql_h = _sql._RankGate(coordinator, "H")
                self._sql_owner = _sql._DatabaseOwner(
                    coordinator,
                    legacy=connection,
                    outside=self._sql_outside,
                    authority_owner=True,
                    expected_version=self._format_versions,
                )
                # Bind an issuer only after its native owner is registered, so a
                # failed constructor cannot strand an issuer on another store's coordinator.
                _sql._coordinator_for(
                    self.db_path,
                    capture_check=self._sql_capture_valid,
                    outside=self._sql_outside,
                    clock=lambda: _registration_clock(),
                )
        except BaseException as primary:
            try:
                self.close()
            except BaseException as secondary:
                primary.add_note("secondary constructor close: " + type(secondary).__name__)
            if isinstance(primary, _sql._LaneError):
                self._raise_sql_failure(primary, initializing=True)
            raise
        try:
            if not defer_history:
                self.verify_deletion_history(fresh=True)
        except BaseException as primary:
            try:
                self.close()
            except BaseException as secondary:
                primary.add_note("secondary constructor close: " + type(secondary).__name__)
            if isinstance(primary, _sql._LaneError):
                self._raise_sql_failure(primary, initializing=True)
            raise
        register_intent_check(
            self.root,
            self._append_check,
            self._append_generation,
            self._append_target_check,
            self._append_target_generation,
        )
        register_staging_view(self.root, self._staging_pending_ack)  # G09a C2-S (r9 R9-1)
        with self._mutex:
            self._job_authorities[self.db_path] = self
        try:
            assert self._resource is not None
            _birth_finish(self._resource)
        except BaseException:
            self.close()
            raise

    def _retire_resource(self) -> None:
        scope, self._resource = self._resource, None
        _birth_close(scope)

    def verify_deletion_history(
        self, *, fresh: bool = False, can_publish: Callable[[], bool] | None = None
    ) -> dict[str, str]:
        try:
            return self._verify_deletion_history_impl(fresh=fresh, can_publish=can_publish)
        except _sql._LaneError as error:
            if not _sql._known_failure(error):
                raise
            with self._mutex:
                self._authority.invalidate()
            return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
        except ValueError:
            if self._connection is None or self._sql_closing:
                return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
            raise

    @property
    def deletion_history_instance(self) -> str:
        return self._authority.instance

    def deletion_history_status(self) -> dict[str, str]:
        with self._sql_section(
            None,
            write=False,
            exclusive=False,
            epoch_write=False,
            global_reconciliation="none",
            purpose="deletion_history_status",
            before_commit=None,
        ):
            ready = self._connection is not None and self._authority.valid()
        return {
            "status": "READY" if ready else "UNAVAILABLE",
            "code": "" if ready else _HISTORY_UNAVAILABLE,
        }

    def invalidate_deletion_history(self) -> None:
        with self._sql_section(
            None,
            write=False,
            exclusive=False,
            epoch_write=True,
            global_reconciliation="none",
            purpose="invalidate_deletion_history",
            before_commit=None,
        ):
            self._authority.invalidate()

    def _verify_deletion_history_impl(
        self, *, fresh: bool = False, can_publish: Callable[[], bool] | None = None
    ) -> dict[str, str]:
        """Full, read-only audit on the worker/control lane; no shared DB I/O off root.

        The dedicated read connection has its own snapshot and is always closed.
        Publication is O(1), and retired maps are released after leaving root.
        Capture's directory-name fence is separate from permission for management.
        can_publish is a pure observation gate: no locks, I/O or waiting under root.
        """
        if getattr(self._mutex, "_is_owned", lambda: False)():
            raise StateConflict(_HISTORY_UNAVAILABLE)
        try:
            with self._sql_section(
                None,
                write=True,
                exclusive=False,
                epoch_write=True,
                global_reconciliation="none",
                purpose="verify_deletion_history",
                before_commit=None,
            ):
                if self._connection is None:
                    return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
                if can_publish is not None and can_publish() is not True:
                    return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
                if self._authority.needs_fresh and not fresh:
                    return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
                self._observe_history_stamp(self._journal_stamp())
                scan = self._authority.begin_scan(fresh=fresh)
                version = self._history_version
                capture_version = self._capture_index_version
        except (ValueError, OSError, OverflowError):
            with self._sql_section(
                None,
                write=True,
                exclusive=False,
                epoch_write=True,
                global_reconciliation="none",
                purpose="verify_deletion_history",
                before_commit=None,
            ):
                self._authority.invalidate()
            return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
        stamp = None
        names: frozenset[str] = frozenset()
        started = time.time_ns()
        retired: tuple[object, ...] = ()
        capture_retired: tuple[object, ...] = ()
        unfinished = False
        try:
            if self._missing_deletion_history:
                raise ValidationError(_HISTORY_UNAVAILABLE)
            self._inspect_staged_intents()
            stamp = self._journal_stamp()
            started = time.time_ns()  # G15R-05: before any listing or body read
            names, _ = self._list_journal(stamp)
            unfinished = any(name.startswith(".tmp-") for name in names)
            mutable_names = set(names)
            self._history_reader.value = None
            generations = self._read_journal()
            parsed = self._history_reader.value
            if parsed is None or names != parsed.names:
                raise OSError("Deletion history observation changed")
            records = dict(parsed.records)
            with self._audit_reader() as connection:
                connection.execute("BEGIN")
                if connection.execute("PRAGMA user_version").fetchone()[0] not in (
                    self._format_versions
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                # U2P-PERF-01 P2: one fetch per statement in the same R transaction;
                # identity is still checked on every execute/fetch, not once per row.
                for sid, generation, status in connection.execute(
                    "SELECT session_id,generation,status FROM deleted_sessions"
                ).fetchall():
                    identifier(sid)
                    integer(generation, minimum=1)
                    entry = HistoryEntry(db_generation=generation, db_status=status)
                    previous = records.get(sid)
                    records[sid] = (
                        HistoryEntry(
                            previous.journal_generation,
                            previous.journal_digest,
                            generation,
                            status,
                        )
                        if previous is not None
                        else entry
                    )
                session_rows = connection.execute(
                    "SELECT session_id,generation FROM sessions"
                ).fetchall()
                for sid, generation in session_rows:
                    identifier(sid)
                    integer(generation)
                    if sid in records and generation > records[sid].generation:
                        with self._mutex:
                            if self._authority.current_scan(scan):
                                self._history_conflict = sid
                        raise ValidationError(_HISTORY_UNAVAILABLE)
                visible_ids = (
                    [
                        row[0]
                        for row in connection.execute(
                            "SELECT session_id FROM storage_visible_sessions"
                        ).fetchall()
                    ]
                    if not self._visibility_ready
                    else []
                )
                previous_pending = [
                    row[0]
                    for row in connection.execute(
                        "SELECT session_id FROM storage_pending_deletions"
                    ).fetchall()
                ]
                connection.rollback()
            with self._sql_section(
                None,
                write=True,
                exclusive=False,
                epoch_write=True,
                global_reconciliation="none",
                purpose="verify_deletion_history",
                before_commit=None,
            ):
                cut = self._authority.cut()
            prepared = self._authority.prepare(scan, records, cut)
            sessions_directory = safe_path(self.root, "sessions")
            media_names = (
                {entry.name for entry in sessions_directory.iterdir()}
                if sessions_directory.is_dir()
                else set()
            )
            catalog_ids = {sid for sid, _ in session_rows}
            pending_ids = {
                sid
                for sid, entry in prepared.base.items()
                if not (
                    entry.db_status == "DELETED_LOCAL"
                    and entry.db_generation == entry.journal_generation
                    and sid not in catalog_ids
                    and sid not in media_names
                    and not self._media_present(sid)
                )
            }
            pending_changes = sorted(pending_ids ^ set(previous_pending))
            for start in range(0, len(pending_changes), 128):
                with self._sql_section(
                    None,
                    write=True,
                    exclusive=False,
                    epoch_write=True,
                    global_reconciliation="none",
                    purpose="verify_deletion_history",
                    before_commit=None,
                ):
                    if not self._authority.current_scan(scan):
                        raise OSError("Deletion history observation changed")
                    connection = self._db
                    timeout = connection.execute("PRAGMA busy_timeout").fetchone()[0]
                    connection.execute("PRAGMA busy_timeout=0")
                    try:
                        with self._transaction():
                            for sid in pending_changes[start : start + 128]:
                                if self._authority.known(sid) not in {None, prepared.base.get(sid)}:
                                    continue  # a newer trusted actor owns this exact key
                                if sid in pending_ids:
                                    connection.execute(
                                        "INSERT OR IGNORE INTO storage_pending_deletions VALUES(?)",
                                        (sid,),
                                    )
                                else:
                                    connection.execute(
                                        "DELETE FROM storage_pending_deletions WHERE session_id=?",
                                        (sid,),
                                    )
                    finally:
                        # U2-OBS-1: the lane's own value (M/W 0), never a fixed 5000.
                        connection.execute(f"PRAGMA busy_timeout={timeout}")
            if not self._visibility_ready:
                # Rebuildable projection only. Never adopt it as deletion authority.
                # Prepare O(S+H) outside root and commit at most 128 exact keys at once.
                wanted_visible = {sid for sid, _ in session_rows if sid not in prepared.base}
                identities = sorted(wanted_visible ^ set(visible_ids))
                for start in range(0, len(identities), 128):
                    with self._sql_section(
                        None,
                        write=True,
                        exclusive=False,
                        epoch_write=True,
                        global_reconciliation="none",
                        purpose="verify_deletion_history",
                        before_commit=None,
                    ):
                        if not self._authority.current_scan(scan):
                            raise OSError("Deletion history observation changed")
                        connection = self._db
                        timeout = connection.execute("PRAGMA busy_timeout").fetchone()[0]
                        connection.execute("PRAGMA busy_timeout=0")
                        try:
                            with self._transaction():
                                for sid in identities[start : start + 128]:
                                    hidden = (
                                        sid in prepared.base
                                        or self._authority.known(sid) is not None
                                    )
                                    connection.execute(
                                        "DELETE FROM storage_visible_sessions WHERE session_id=?",
                                        (sid,),
                                    )
                                    if not hidden:
                                        connection.execute(
                                            "INSERT OR IGNORE INTO storage_visible_sessions "
                                            "SELECT session_id FROM sessions WHERE session_id=? "
                                            "AND NOT EXISTS(SELECT 1 FROM deleted_sessions WHERE session_id=?)",
                                            (sid, sid),
                                        )
                        finally:
                            # U2-OBS-1: the lane's own value (M/W 0), never a fixed 5000.
                            connection.execute(f"PRAGMA busy_timeout={timeout}")
            stage_stamp, stage_epoch = self._inspect_staged_intents()
            with self._sql_section(
                None,
                write=True,
                exclusive=False,
                epoch_write=True,
                global_reconciliation="none",
                purpose="verify_deletion_history",
                before_commit=None,
            ):
                if can_publish is not None and can_publish() is not True:
                    return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
                if stage_epoch != self._stage_epoch or stage_stamp != self._stage_root_stamp():
                    raise OSError("Deletion staging observation changed")
                current_stamp = self._journal_stamp()
                if stamp != current_stamp and version == self._history_version:
                    raise OSError("Deletion history observation changed")
                # Only a stable cut may prime the old capture-name index. No H-copy
                # or name enumeration happens here; all containers were built above.
                if (
                    self._authority.current_scan(scan)
                    and version == self._history_version
                    and stamp == current_stamp
                ):
                    capture_retired += (
                        self._intent_journal,
                        self._intent_names,
                        self._intent_failure,
                    )
                    self._observation_epoch += 1
                    self._published_observation = self._observation_epoch
                    self._intent_failure = None
                    self._intent_journal = generations
                    self._intent_names = mutable_names
                    self._intent_stamp = stamp
                    self._intent_settled = started - stamp[2] > _STAMP_SETTLE_NS
                    if capture_version == self._capture_index_version:
                        self._capture_index_stale = False
                retired = self._authority.publish(prepared)
                if self._authority.published == scan.observation:
                    self._visibility_ready = True
                    self._history_conflict = None
                if (
                    self._authority.receipt is not None
                    and self._authority.receipt.observation == scan.observation
                    and version == self._history_version
                ):
                    self._authority_stamp = current_stamp
                ready = self._connection is not None and self._authority.valid()
            return {
                "status": "READY" if ready else "UNAVAILABLE",
                "code": "" if ready else _HISTORY_UNAVAILABLE,
            }
        except (ValueError, OSError, sqlite3.Error, MemoryError) as error:
            retryable_sql = isinstance(error, sqlite3.Error) and (
                getattr(error, "sqlite_errorcode", -1) & 0xFF
            ) in {
                sqlite3.SQLITE_BUSY,
                sqlite3.SQLITE_LOCKED,
                sqlite3.SQLITE_IOERR,
                sqlite3.SQLITE_CANTOPEN,
                sqlite3.SQLITE_INTERRUPT,
            }
            with self._sql_section(
                None,
                write=True,
                exclusive=False,
                epoch_write=True,
                global_reconciliation="none",
                purpose="verify_deletion_history",
                before_commit=None,
            ):
                self._authority.failed(
                    scan, io_error=isinstance(error, (OSError, MemoryError)) or retryable_sql
                )
                try:
                    stable = (
                        stamp is not None
                        and stamp == self._journal_stamp()
                        and version == self._history_version
                    )
                except (ValueError, OSError):
                    stable = False
                if stable:
                    assert stamp is not None
                    # A body failure is not permission to open other bodies on the
                    # capture path. Preserve the independently observed names only.
                    capture_retired += (self._journal_listing,)
                    self._journal_listing = (
                        stamp,
                        names,
                        unfinished,
                        started - stamp[2] > _STAMP_SETTLE_NS,
                    )
            return {"status": "UNAVAILABLE", "code": _HISTORY_UNAVAILABLE}
        finally:
            self._history_reader.value = None
            # Keep references out of the root section through this point.
            del retired
            del capture_retired

    @staticmethod
    @contextmanager
    def job_authority(db_path: Path, session_id: str) -> Iterator[str]:
        identifier(session_id)
        owner = Library._job_authorities.get(db_path.absolute())
        if owner is None or owner._sql_closing:
            yield "HISTORY_UNAVAILABLE"
            return
        with owner._sql_reservation(session_id, kind="job") as (request, _loan):
            state = "HISTORY_UNAVAILABLE"
            for _ in range(3):
                with owner._mutex:
                    version = owner._history_version
                try:
                    stamp = owner._journal_stamp()
                    with owner._sql_section(session_id, purpose="job_authority"):
                        if owner._connection is not None and not owner._missing_deletion_history:
                            owner._check_version()
                            if version != owner._history_version:
                                continue
                            owner._observe_history_stamp(stamp)
                            if stamp == owner._authority_stamp and owner._authority.valid():
                                state = owner._job_authority_state(session_id)
                except (ValueError, OSError, sqlite3.Error):
                    state = "HISTORY_UNAVAILABLE"
                break
            previous = getattr(owner._authority_leases, "current", None)
            owner._authority_leases.current = (session_id, state, request)
            previous_scope = getattr(Library._job_scope, "current", None)
            Library._job_scope.current = (db_path.absolute(), session_id, owner, request)
            try:
                # D/H/K reservation, not root, spans the actual Job transaction.
                yield state
            finally:
                Library._job_scope.current = previous_scope
                owner._authority_leases.current = previous

    @staticmethod
    def assert_job_authority_current(db_path: Path, session_id: str) -> None:
        scope = getattr(Library._job_scope, "current", None)
        owner = (
            scope[2]
            if scope is not None and scope[:2] == (db_path.absolute(), session_id)
            else Library._job_authorities.get(db_path.absolute())
        )
        if owner is None:
            raise StateConflict(_HISTORY_UNAVAILABLE)
        with owner._mutex:
            lease = getattr(owner._authority_leases, "current", None)
            if (
                owner._connection is None
                or owner._sql_closing
                or lease is None
                or lease[:2] != (session_id, "VALID")
                or not owner._authority.valid()
            ):
                raise StateConflict(_HISTORY_UNAVAILABLE)

    def _job_authority_state(self, session_id: str) -> str:
        """Root mutex held through the caller's existing short Job transaction."""
        if session_id in self._reserved_intents:
            return "HISTORY_UNAVAILABLE"
        known = self._authority.known(session_id)
        published = known.journal_generation if known is not None else None
        row = self._db.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        session = self._db.execute(
            "SELECT generation FROM sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        if row is not None:
            integer(row[0], minimum=1)
            if row[1] not in _DELETION_STATUSES:
                raise ValidationError(_HISTORY_UNAVAILABLE)
        if session is not None:
            integer(session[0])
        generation = max(row[0] if row else 0, known.generation if known else 0)
        if session is not None and generation and session[0] > generation:
            raise ValidationError(_HISTORY_UNAVAILABLE)
        if (row is not None and row[1] == "DELETED_LOCAL") or (
            known is not None and known.db_status == "DELETED_LOCAL"
        ):
            return "TOMBSTONE"
        has_db = row is not None or known is not None and known.db_generation is not None
        if has_db and published is not None:
            return "BOTH"
        if has_db:
            return "DB_ONLY"
        if published is not None:
            return "JOURNAL_ONLY"
        if session is not None and session_id in self._sql_fenced:
            return "HISTORY_UNAVAILABLE"
        return "VALID" if session is not None else "MISSING"

    def _acquire_lock(self) -> None:
        path = safe_path(self.root, ".writer.lock")
        flags = os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
        fd = os.open(path, flags, 0o600)
        stream = os.fdopen(fd, "r+b", buffering=0)
        try:
            check_path(path)
            if os.fstat(fd).st_size == 0:
                stream.write(b"\0")
            stream.seek(0)
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BaseException:
            stream.close()
            raise StateConflict("Library already locked or lock unavailable") from None
        self._lock_file = stream

    @property
    def _db(self) -> Any:
        if self._connection is None or self._sql_closing:
            raise ValueError("Library is closed")
        check_path(self.db_path)
        if self._sql_owner is not None:
            current = getattr(self._sql_current, "value", None)
            return current.view if current is not None else _LooseSQLAccess(self)
        return self._connection

    def _check_version(self) -> None:
        version = self._db.execute("PRAGMA user_version").fetchone()[0]
        # Legacy keeps BASE's (0, 1); a registered current file accepts only 2 (MAG-11).
        if version not in ((0, 1) if self._format_versions == (1,) else self._format_versions):
            raise ValidationError("Unsupported library schema")

    @contextmanager
    def _transaction_depth(self, connection: Any) -> Iterator[bool]:
        if isinstance(connection, _sql._SQLAccess):
            assert connection.loan is not None
            with connection.loan.transaction_frame() as outer:
                yield outer
            return
        # Bootstrap/legacy access has no loan; retain explicit thread-local ownership.
        previous = getattr(self._sql_current, "legacy_transaction", None)
        if previous is not None and previous[0] is not connection:
            raise _sql._LaneError("TRANSACTION_OWNER_MISMATCH")
        self._sql_current.legacy_transaction = (
            connection,
            1 if previous is None else previous[1] + 1,
        )
        try:
            yield previous is None
        finally:
            self._sql_current.legacy_transaction = previous

    @contextmanager
    def _transaction(self) -> Iterator[Any]:
        if self._sql_owner is not None and getattr(self._sql_current, "value", None) is None:
            with self._sql_section(
                write=True, global_reconciliation="best_effort", purpose="compat_transaction"
            ):
                with self._transaction() as connection:
                    yield connection
            return
        self._check_version()
        connection = self._db
        with self._transaction_depth(connection) as outer:
            if outer:
                connection.execute("BEGIN IMMEDIATE")
            try:
                yield connection
                if outer:
                    connection.commit()
            except BaseException as primary:
                if outer:
                    try:
                        if isinstance(connection, _sql._SQLAccess):
                            # Cleanup remains real native work even after a bounded
                            # root reacquisition failed. Never replace the primary
                            # with an attempt to run another guarded public operation.
                            assert connection.loan is not None
                            with self._without_root():
                                native = connection.loan._check()
                                if native.in_transaction:
                                    native.rollback()
                                    if not connection.commit_returned:
                                        connection.commit_attempted = False
                        elif connection.in_transaction:
                            connection.rollback()
                    except BaseException as secondary:
                        primary.add_note("secondary rollback failure: " + type(secondary).__name__)
                raise

    def _read_journal(self) -> dict[str, int]:
        """One validated journal level: session ID -> generation. Never repairs."""
        parsed = read_format_one(self.root, reader=read_json)
        self._history_reader.value = parsed
        return {sid: entry.generation for sid, entry in parsed.records.items()}

    def _journal_prefetch(self, *, fresh: bool = False) -> _JournalObservation:
        """Successful reads stay fresh; only content failures may be memoized."""
        with self._mutex:
            started = time.time_ns()
            try:
                failed = self._intent_failure if not fresh else None
                if failed is not None and failed.settled and self._failure_current():
                    return failed
            except (ValueError, OSError):
                failed = None
        if failed is not None and not failed.settled and failed.stamp is not None:
            try:
                # Job preflight is outside root: do not borrow _live's names-only
                # mutex exception. Recheck the candidate identity after listing.
                listed, _ = self._list_journal(failed.stamp)
                with self._mutex:
                    if failed is self._intent_failure and self._failure_current(names=listed):
                        return failed
            except (ValueError, OSError):
                pass
        with self._mutex:
            self._observation_epoch += 1
            epoch, version = self._observation_epoch, self._history_version
        stamp = None
        journal = None
        names: frozenset[str] = frozenset()
        content_failure = False
        try:
            stamp = self._journal_stamp()
            started = time.time_ns()  # before any entry enumeration or body I/O
            names, _ = self._list_journal(stamp)
            try:
                journal = self._read_journal()
            except ValueError:
                content_failure = True
            listed, _ = self._list_journal(stamp)
            if listed != names or (
                journal is not None and listed != frozenset(f"{sid}.json" for sid in journal)
            ):
                journal, names, content_failure = None, frozenset(), False
        except (ValueError, OSError):
            # An unavailable listing/read proves nothing about persistent content.
            journal, names, content_failure = None, frozenset(), False
        return _JournalObservation(
            version,
            epoch,
            stamp,
            started,
            journal,
            names,
            stamp is not None and started - stamp[2] > _STAMP_SETTLE_NS,
            content_failure,
        )

    def _failure_current(self, *, names: frozenset[str] | None = None) -> bool:
        """Root held: reuse content failures, never a transient filesystem refusal."""
        failed = self._intent_failure
        if not (
            failed is not None
            and failed.content_failure
            and failed.version == self._history_version
            and failed.epoch == self._published_observation
            and failed.stamp is not None
            and failed.stamp == self._journal_stamp()
            and time.time_ns() >= failed.started_ns >= failed.stamp[2]
        ):
            return False
        if failed.settled:
            return True
        # Before settling, names must still match, including changes in one tick.
        if names is None:
            names, _ = self._list_journal(failed.stamp)
        return names == failed.names

    def _newer_observation_current(self, observed: _JournalObservation) -> bool:
        """Root held: another completed read of this same snapshot won publication."""
        return bool(
            self._connection is not None
            and not self._missing_deletion_history
            and observed.version == self._history_version
            and observed.epoch < self._published_observation <= self._observation_epoch
            and observed.stamp is not None
            and observed.stamp == self._intent_stamp == self._journal_stamp()
        )

    def _accept_observation(self, observed: _JournalObservation) -> bool:
        """Publish only the latest-started observation of the same authority snapshot."""
        if (
            self._connection is None
            or self._missing_deletion_history
            or observed.version != self._history_version
            or observed.epoch < self._published_observation
            or observed.epoch > self._observation_epoch
            or observed.stamp is None
            or observed.stamp != self._journal_stamp()
        ):
            return False
        self._published_observation = observed.epoch
        self._intent_failure = observed if observed.content_failure else None
        self._intent_journal = observed.journal
        self._intent_stamp = observed.stamp
        self._intent_names = observed.names
        self._intent_settled = observed.settled and observed.journal is not None
        return True

    def _journal_stamp(self) -> tuple[int, int, int]:
        status = os.stat(safe_path(self.root, "deletion-journal"))
        return (status.st_dev, status.st_ino, status.st_mtime_ns)

    def _journal_restamp(self) -> tuple[int, int, int]:
        """The same journal directory's stamp again, for _writer_intent's second look.

        The first look of the pair walked this path (safe_path) moments before. A
        replaced or redirected directory changes (device, inode, mtime), which sends the
        second look down the listing path, and that path walks it again (FIX-R19).
        """
        status = os.stat(self.root / "deletion-journal")
        return (status.st_dev, status.st_ino, status.st_mtime_ns)

    def _list_journal(self, stamp: tuple[int, int, int]) -> tuple[frozenset[str], bool]:
        """Names only. Off-root callers must recheck stamp/version before using them."""
        observed = time.time_ns()
        journal = safe_path(self.root, "deletion-journal")  # safe_path ends with check_path
        with os.scandir(journal) as entries:
            names = frozenset(entry.name for entry in entries)
        settled = observed - stamp[2] > _STAMP_SETTLE_NS and self._journal_stamp() == stamp
        return names, settled

    def _index_current(self) -> bool:
        """Root mutex held: the validated index still describes the journal's entries.

        One stat once the stamp has settled; until then one listing of entry names, so
        a second change in the same mtime tick is still seen. In-place rewrites of an
        entry change neither; the management paths validate contents in full.
        """
        if self._intent_journal is None:
            return False
        stamp = self._journal_stamp()
        if stamp != self._intent_stamp:
            return False
        if self._intent_settled:
            return True
        names, settled = self._list_journal(stamp)
        if names != self._intent_names:
            return False
        self._intent_settled = settled
        return True

    def _refresh_intent_index(self) -> dict[str, int]:
        """Root mutex held: fully re-validate the journal (at open or after an outside change)."""
        self._intent_journal = None
        if self._missing_deletion_history:
            raise ValidationError(_HISTORY_UNAVAILABLE)
        observed = self._journal_prefetch(fresh=True)
        if not self._accept_observation(observed) or observed.journal is None:
            raise ValidationError(_HISTORY_UNAVAILABLE)
        return observed.journal

    def _db_intent(self, session_id: str) -> bool:
        """Root mutex held: this session's DB deletion record only, validated."""
        row = self._db.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        if row is None:
            return False
        integer(row[0], minimum=1)
        if row[1] not in _DELETION_STATUSES:
            raise ValidationError("Unsupported deletion status")
        return True

    def _db_intents(self, session_ids: list[str]) -> frozenset[str]:
        """Root mutex held: `_db_intent` for a page in one statement (U2P-PERF-01 P1).

        Same validation as `_db_intent`, applied in the caller's page order so the
        first invalid record raises exactly where the per-row check raised.
        """
        if not session_ids:
            return frozenset()
        found = {
            row[0]: (row[1], row[2])
            for row in self._db.execute(
                "SELECT session_id,generation,status FROM deleted_sessions WHERE session_id IN ("
                + ",".join("?" for _ in session_ids)
                + ")",
                tuple(session_ids),
            ).fetchall()
        }
        intents = set()
        for session_id in session_ids:
            record = found.get(session_id)
            if record is None:
                continue
            integer(record[0], minimum=1)
            if record[1] not in _DELETION_STATUSES:
                raise ValidationError("Unsupported deletion status")
            intents.add(session_id)
        return frozenset(intents)

    def _writer_intent(self, session_id: str) -> bool:
        """Deletion intent of this one session for the capture path (G05R-04).

        Used by catalog registration of a sealed chunk and, through _coordination, by
        every append and seal. It looks only at entry names and this session's DB row
        and never opens a journal file, so an I/O error on another session's intent
        cannot stop a recording. If the answer for this session cannot be established,
        the write is refused with a ValidationError (I1).
        """
        identifier(session_id)
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="_writer_intent",
            before_commit=None,
        ):
            connection = self._db  # a closed Library reports itself
            try:
                if self._missing_deletion_history:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                self._check_version()
                if (
                    session_id in self._reserved_intents
                    or self._authority.known(session_id) is not None
                ):
                    return True
                intent = self._writer_target(session_id)
                row = connection.execute(
                    "SELECT generation,status FROM deleted_sessions WHERE session_id=?",
                    (session_id,),
                ).fetchone()
                if row is not None:
                    integer(row[0], minimum=1)
                    if row[1] not in _DELETION_STATUSES:
                        raise ValidationError(_HISTORY_UNAVAILABLE)
                # The second look of this pair: the first one walked the journal path
                # moments ago, so this one re-stamps the same directory (FIX-R19).
                self._writer_revisit.on = True
                try:
                    intent = self._writer_target(session_id)
                finally:
                    self._writer_revisit.on = False
            except ValidationError as exc:
                if exc.args == ("Incomplete deletion intent",):
                    raise
                raise ValidationError("Cannot verify writer deletion intent") from None
            except RetryWriteObservation:
                bound = getattr(self._sql_bounds, "current", None)
                if bound is not None and bound.kind == "read":
                    raise  # Only the private capture fence consumes a root-contention signal.
                raise ValidationError("Cannot verify writer deletion intent") from None
            except _HealthDeferred:
                if self._health_bound():
                    raise  # G-P08b r4: a health bound's contention stays resolvable
                raise ValidationError("Cannot verify writer deletion intent") from None
            except (ValueError, OSError, sqlite3.Error):
                raise ValidationError("Cannot verify writer deletion intent") from None
            return (
                session_id in self._reserved_intents
                or self._authority.known(session_id) is not None
                or intent
                or row is not None
            )

    def _writer_names(self) -> AbstractSet[str]:
        """Publish off-root names only after checking the same version and stamp."""
        revisit = getattr(self._writer_revisit, "on", False)
        stamp = self._journal_restamp() if revisit else self._journal_stamp()
        if (
            self._intent_journal is not None
            and stamp == self._intent_stamp
            and self._intent_settled
        ):
            return self._intent_names
        cached = self._journal_listing
        if cached is not None and cached[0] == stamp and cached[3]:
            _, names, unfinished, _ = cached
        else:
            version = self._history_version
            with self._without_root():
                names, settled = self._list_journal(stamp)
            if any(name.startswith(".tmp-") for name in names):
                raise ValidationError("Incomplete deletion intent")
            if version != self._history_version or stamp != self._journal_stamp():
                # Discard this one stale names read. The capture fence re-observes
                # outside root; do not turn a concurrent READY/delete publication
                # into a permanent capture failure or accept the old names.
                raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED")
            unfinished = any(name.startswith(".tmp-") for name in names)
            self._journal_listing = (stamp, names, unfinished, settled)
            if stamp == self._intent_stamp and names == self._intent_names:
                self._intent_settled = settled and self._intent_journal is not None
        if unfinished:
            # An unfinished publication may be this session's intent (as before G15).
            raise ValidationError("Incomplete deletion intent")
        return names

    def _writer_observation_deadline(self) -> None:
        bound = getattr(self._sql_bounds, "current", None)
        if bound is not None and bound.kind == "register" and not bound.capture:
            assert bound.deadline is not None
            if _registration_clock() >= bound.deadline:
                with self._without_root():
                    raise self._defer_sql_bound()

    def _writer_target(self, session_id: str) -> bool:
        """At most three names observations/10ms, then target-only authority.

        Native calls are not forcibly interrupted. Register additionally retains
        its original single deadline, including the final same-transaction guard.
        """
        started = _entry_clock()
        bound = getattr(self._sql_bounds, "current", None)
        attempts = 1 if bound is not None and bound.kind == "read" else 3
        for attempt in range(attempts):
            self._writer_observation_deadline()
            try:
                result = session_id + ".json" in self._writer_names()
            except RetryWriteObservation:
                bound = getattr(self._sql_bounds, "current", None)
                if bound is None or bound.kind not in {"read", "register"}:
                    # Management/health retain their original public refusal;
                    # they do not inherit capture's forward-progress policy.
                    raise ValidationError("Cannot verify writer deletion intent") from None
                if bound.failed or bound.kind == "read":
                    raise  # The capture fence owns the shared three-attempt/10ms budget.
                if attempt == 2 or _entry_clock() - started >= 0.010:
                    break
            else:
                self._writer_observation_deadline()
                return result
        self._writer_observation_deadline()
        return self._target_writer_intent(session_id)

    def _target_writer_intent(self, session_id: str) -> bool:
        """Independent readonly committed target, never a new receipt or cache.

        A single names-only negative hint preserves BASE's unidentified temporary
        publication refusal. Its stability/full contents do not grant authority.
        No journal body of another session is opened.
        """
        identifier(session_id)
        if self._missing_deletion_history:
            raise ValidationError("Cannot verify writer deletion intent")
        owner = self._sql_owner
        if owner is None or self._sql_closing:
            raise ValueError("Library is closed")
        with self._without_root():
            negative = self._read_target_snapshot(owner, session_id)
        if self._connection is None or self._sql_closing or owner is not self._sql_owner:
            raise ValueError("Library is closed")
        self._writer_observation_deadline()
        return (
            session_id in self._reserved_intents
            or self._authority.known(session_id) is not None
            or negative
        )

    def _read_target_snapshot(self, owner: _sql._DatabaseOwner, session_id: str) -> bool:
        """One real committed target snapshot, no root and no positive receipt."""
        self._sql_outside()
        owner.identity.check()
        directory = safe_path(self.root, "deletion-journal")
        check_path(directory)
        with os.scandir(directory) as entries:
            if any(entry.name.startswith(".tmp-") for entry in entries):
                raise ValidationError("Incomplete deletion intent")
        target = safe_path(self.root, f"deletion-journal/{session_id}.json")
        target_exists = target.exists()
        with owner.readonly_snapshot() as loan, loan.transaction():
            version = loan.execute("PRAGMA user_version").fetchone()
            deleted = loan.execute(
                "SELECT generation,status FROM deleted_sessions WHERE session_id=?",
                (session_id,),
            ).fetchone()
        owner.identity.check()
        if version is None or version[0] not in self._format_versions:
            raise ValidationError("Cannot verify writer deletion intent")
        if deleted is not None:
            integer(deleted[0], minimum=1)
            if deleted[1] not in _DELETION_STATUSES:
                raise ValidationError("Cannot verify writer deletion intent")
        target_exists = target_exists or target.exists()
        return target_exists or deleted is not None

    def _append_target_generation(self, session_id: str) -> object:
        """Root-held target negative cut; no SQL, receipt minting or global epoch."""
        return (
            self._sql_owner,
            self._sql_closing,
            self._reserved_intents.get(session_id, 0),
            self._authority.known(session_id),
        )

    def _append_target_check(self, session_id: str) -> bool | None:
        """A single target R snapshot; write_fence rechecks its target cut."""
        if not self._mutex.acquire(blocking=False):
            raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED")
        try:
            if self._connection is None or self._sql_closing:
                return None
            owner = self._sql_owner
            assert owner is not None
            if self._missing_deletion_history:
                raise ValidationError("Cannot verify writer deletion intent")
            if (
                session_id in self._reserved_intents
                or self._authority.known(session_id) is not None
            ):
                return True
        finally:
            self._mutex.release()
        try:
            return self._read_target_snapshot(owner, session_id)
        except ValidationError as error:
            if error.args == ("Incomplete deletion intent",):
                raise
            raise ValidationError("Cannot verify writer deletion intent") from error
        except _sql._LaneError as error:
            if self._connection is None or self._sql_closing:
                return None
            if error.args == ("DATABASE_VERSION_INVALID",):
                raise ValidationError("Cannot verify writer deletion intent") from error
            self._raise_sql_failure(error)
        except (OSError, sqlite3.Error) as error:
            raise ValidationError("Cannot verify writer deletion intent") from error

    def _append_generation(self) -> int | None:
        """Root held: cheap continuation fence, never an initial write admission."""
        return self._history_version if self._connection is not None else None

    def _append_check(self, session_id: str) -> bool | None:
        """_coordination callback; None once closed, so the writer checks durably."""
        # A caller may already own root at a rejected continuation. Return a
        # known negative before attempting any new bound or native SQL.
        try:
            if self._sql_root_owned() and (
                session_id in self._reserved_intents
                or self._authority.known(session_id) is not None
                or self._writer_target(session_id)
            ):
                return True
        except OSError:
            raise ValidationError("Cannot verify writer deletion intent") from None
        with self._sql_bound_scope("read"):
            candidate_owner = self._sql_owner
            if candidate_owner is not None:
                try:
                    # Physical identity is still verified, without a connection
                    # and outside root, even on the authorized index hot path.
                    self._sql_outside()
                    candidate_owner.identity.check()
                except _sql._LaneError as error:
                    if self._sql_closing or self._connection is None:
                        return None
                    self._raise_sql_failure(error)
                except (ValueError, OSError):
                    raise ValidationError("Cannot verify writer deletion intent") from None
            with self._sql_root():
                if self._connection is None or self._sql_closing:
                    return None
                owner = self._sql_owner
                assert owner is not None
                # A known negative is final without root-held SQL, including
                # legacy callers that already own root during continuation.
                if (
                    session_id in self._reserved_intents
                    or self._authority.known(session_id) is not None
                ):
                    return True
                try:
                    index_current = (
                        not self._missing_deletion_history
                        and not self._capture_index_stale
                        and session_id not in self._sql_fenced
                        and self._authority.valid()
                        and self._visibility_ready
                        and self._index_current()
                    )
                except (ValueError, OSError):
                    raise ValidationError("Cannot verify writer deletion intent") from None
                if index_current:
                    # AM3 normal capture admission: the current, authorized
                    # deletion index answers without a new SQLite connection.
                    return session_id + ".json" in self._intent_names
                generation = self._history_version
                missing = self._missing_deletion_history
            try:
                with owner.borrow("R") as loan, loan.transaction():
                    version = loan.execute("PRAGMA user_version").fetchone()[0]
                    deleted = loan.execute(
                        "SELECT generation,status FROM deleted_sessions WHERE session_id=?",
                        (session_id,),
                    ).fetchone()
                if missing or version not in self._format_versions:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                if deleted is not None:
                    integer(deleted[0], minimum=1)
                    if deleted[1] not in _DELETION_STATUSES:
                        raise ValidationError(_HISTORY_UNAVAILABLE)
            except _sql._LaneError as error:
                if self._sql_closing or self._connection is None:
                    return None
                if error.args == ("DATABASE_VERSION_INVALID",):
                    raise ValidationError("Cannot verify writer deletion intent") from None
                self._raise_sql_failure(error)
            except (ValueError, OSError, sqlite3.Error):
                raise ValidationError("Cannot verify writer deletion intent") from None
            with self._sql_root():
                if self._connection is None or self._sql_closing or owner is not self._sql_owner:
                    return None
                if generation != self._history_version:
                    raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED")
                try:
                    return (
                        session_id in self._reserved_intents
                        or self._authority.known(session_id) is not None
                        or self._writer_target(session_id)
                        or deleted is not None
                    )
                except ValidationError as error:
                    if error.args == ("Incomplete deletion intent",):
                        raise
                    raise ValidationError("Cannot verify writer deletion intent") from None
                except (OSError, sqlite3.Error):
                    raise ValidationError("Cannot verify writer deletion intent") from None

    def _deletion_history(
        self, prefetched: _JournalObservation
    ) -> tuple[dict[str, tuple[int, str]], dict[str, int]]:
        """Root mutex held: validated DB rows and journal. Corruption is never absence.

        The caller supplies an off-root journal observation. A stale supplied
        observation is refreshed; this compatibility hook never issues authority.
        """
        connection = self._db
        try:
            if self._missing_deletion_history:
                raise ValidationError(_HISTORY_UNAVAILABLE)
            if self._accept_observation(prefetched):
                journal = prefetched.journal
                if journal is None:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
            elif self._newer_observation_current(prefetched):
                # This call already read in full off-root; a newer validated
                # observation won publication. Never re-read O(N) under root
                # merely because another worker completed the same snapshot.
                journal = self._intent_journal
                if journal is None:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
            else:
                journal = self._refresh_intent_index()
            rows: dict[str, tuple[int, str]] = {}
            for sid, generation, status in connection.execute(
                "SELECT session_id,generation,status FROM deleted_sessions"
            ):
                identifier(sid)
                integer(generation, minimum=1)
                if status not in _DELETION_STATUSES:
                    raise ValidationError("Unsupported deletion status")
                rows[sid] = (generation, status)
        except (ValueError, OSError, sqlite3.Error):
            raise ValidationError(_HISTORY_UNAVAILABLE) from None
        return rows, journal

    def _deletion_intents(
        self, prefetched: _JournalObservation | None = None
    ) -> DeletionHistoryIndex:
        """Exact pinned membership, never a copied H-set or implicit full audit."""
        context = getattr(self._capture_scopes, "current", None)
        if context is not None:
            self._validate_capture_control(context.session_id, context)
        else:
            self._require_history()
        return self._authority

    def _live(self, session_id: str) -> None:
        """Root mutex held: refuse a session with a deletion intent, in O(1).

        Uses the stamp-checked journal index and this session's DB record only, so
        frequent calls (get_session, chunks, create_session) no longer read every
        journal file under the mutex. History that cannot be validated fails closed.
        """
        identifier(session_id)
        if session_id in self._sql_fenced:
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
        self._db  # noqa: B018 - a closed Library reports itself, not a history error
        cut = self._history_observation_cut()
        try:
            intent = self._writer_intent(session_id)
        except (ValueError, OSError, sqlite3.Error):
            self._invalidate_same_history_observation(cut)
            raise ValidationError(_HISTORY_UNAVAILABLE) from None
        if intent:
            raise StateConflict("Session has a deletion intent")

    def _history_observation_cut(self) -> tuple[int, int, tuple[int, int, int] | None, object]:
        """Root held: no clock sample, I/O, or authority renewal."""
        return (
            self._history_version,
            self._authority.epoch,
            self._authority_stamp,
            self._authority.receipt,
        )

    def _invalidate_same_history_observation(
        self, cut: tuple[int, int, tuple[int, int, int] | None, object]
    ) -> None:
        version, epoch, stamp, receipt = cut
        if (
            version == self._history_version
            and epoch == self._authority.epoch
            and stamp == self._authority_stamp
            and receipt is self._authority.receipt
        ):
            self._authority.invalidate()

    def register_live_owner(self, session_id: str, owner: LiveOwner) -> None:
        """Remember all owners weakly by identity, including unhashable owners."""
        identifier(session_id)
        if not callable(getattr(owner, "is_live", None)):
            raise ValidationError("Live owner must provide is_live")
        with self._mutex:
            self._live_owners.setdefault(session_id, {})[id(owner)] = weakref.ref(owner)

    def register_capture_controller(self, session_id: str, owner: LiveOwner) -> object:
        """Control registration is distinct from merely observing a live owner."""
        identifier(session_id)
        if not callable(getattr(owner, "capture_control_state", None)):
            raise StateConflict("SESSION_LIVE")
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="register_capture_controller",
            before_commit=None,
        ):
            self.get_session(session_id)
            self.register_live_owner(session_id, owner)
            registration = object()
            self._capture_owners[id(owner)] = (registration, weakref.ref(owner), session_id)
            return registration

    @staticmethod
    def _capture_ack_state(owner: LiveOwner) -> str:
        # Registered implementations must answer by observation only, without
        # taking a capture gate, waiting, doing I/O or calling a source.
        inspect = getattr(owner, "capture_control_state", None)
        state = inspect() if callable(inspect) else None
        if (
            type(state) is not tuple
            or len(state) != 4
            or type(state[0]) is not str
            or any(type(ack) is not bool or ack is not True for ack in state[1:])
        ):
            raise StateConflict("SESSION_LIVE")
        return state[0]

    def capture_control(
        self, session_id: str, owner: LiveOwner, registration: object
    ) -> CaptureControlContext:
        """Issue only for this controller, library instance, run and ACK state."""
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="capture_control",
            before_commit=None,
        ):
            known = self._capture_owners.get(id(owner))
            if (
                known is None
                or known[0] is not registration
                or known[1]() is not owner
                or known[2] != session_id
            ):
                raise StateConflict("SESSION_LIVE")
            needs_reconcile = session_id in self._sql_fenced
            if not needs_reconcile:
                self.get_session(session_id)
            run = self._capture_ack_state(owner)
            if self._is_live(session_id):
                raise StateConflict("SESSION_LIVE")
            context = CaptureControlContext(
                self.root,
                self._authority.instance,
                session_id,
                weakref.ref(owner),
                registration,
                run,
                threading.get_ident(),
                self._capture_issuer,
            )
            if not needs_reconcile:
                return context
            control_owner = self._sql_owner
            control_binding = self._authority.instance, self._authority.epoch
        # The real capture has drained. S/R waits hold no root or lower lease.
        self._sql_outside()
        self._reconcile_capture_target(
            session_id,
            context,
            control_owner=control_owner,
            control_binding=control_binding,
        )
        with self._sql_section(session_id, purpose="capture_control"):
            self.get_session(session_id)
            self._validate_capture_control(session_id, context)
            return context

    def _validate_capture_registration(
        self, session_id: str, owner: LiveOwner, registration: object
    ) -> None:
        """RAM binding for quiescing one's own capture; grants no SQL admission."""
        with self._sql_root():
            if self._connection is None or self._sql_closing:
                raise ValueError("Library is closed")
            known = self._capture_owners.get(id(owner))
            if (
                known is None
                or known[0] is not registration
                or known[1]() is not owner
                or known[2] != session_id
                or self._live_owners.get(session_id, {}).get(id(owner), lambda: None)() is not owner
            ):
                raise StateConflict("SESSION_LIVE")

    def _reconcile_capture_target(
        self,
        session_id: str,
        context: CaptureControlContext,
        *,
        control_owner: _sql._DatabaseOwner | None = None,
        control_binding: tuple[str, int] | None = None,
    ) -> None:
        """One entry boundary: actual ACK, S, separate committed R and same stamp."""
        self._reconcile_entry_target(
            session_id,
            context=context,
            control_owner=control_owner,
            control_binding=control_binding,
        )

    @contextmanager
    def _reconciliation_root(
        self, deadline: float | None, *, _contention: list[bool] | None = None
    ) -> Iterator[None]:
        if deadline is None:
            with self._sql_root():
                yield
            return
        self._sql_outside()
        if _entry_clock() >= deadline:
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
        if not self._mutex.acquire(blocking=False):
            if _contention is not None:
                _contention[0] = True
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
        try:
            yield
        finally:
            self._mutex.release()

    def _reconcile_entry_target(
        self,
        session_id: str,
        *,
        context: CaptureControlContext | None = None,
        control_owner: _sql._DatabaseOwner | None = None,
        control_binding: tuple[str, int] | None = None,
        deadline: float | None = None,
        retry_contention: bool = False,
    ) -> None:
        """Public entry retries only failed try root/S; actual uncertainty is unchanged."""
        if session_id not in self._sql_fenced:
            return
        if deadline is None:
            deadline = _entry_clock() + 1.0
        for attempt in range(1001 if retry_contention else 1):
            contention = [False]
            try:
                return self._reconcile_entry_attempt(
                    session_id,
                    context=context,
                    control_owner=control_owner,
                    control_binding=control_binding,
                    deadline=deadline,
                    _contention=contention,
                )
            except StateConflict as error:
                remaining = deadline - _entry_clock()
                if (
                    not retry_contention
                    or not contention[0]
                    or error.args != ("SESSION_OPERATION_IN_PROGRESS",)
                    or remaining <= 0
                    or attempt == 1000
                ):
                    raise
                self._sql_outside()
                _entry_wait(min(0.001, remaining))

    def _reconcile_entry_attempt(
        self,
        session_id: str,
        *,
        context: CaptureControlContext | None = None,
        control_owner: _sql._DatabaseOwner | None = None,
        control_binding: tuple[str, int] | None = None,
        deadline: float | None = None,
        _contention: list[bool] | None = None,
    ) -> None:
        """One outside-root attempt; only committed, authorized same-stamp facts repair a fence."""
        if session_id not in self._sql_fenced:
            return
        self._sql_outside()
        if deadline is None:
            deadline = _entry_clock() + 1.0
        with self._reconciliation_root(deadline, _contention=_contention):
            if self._connection is None or self._sql_closing:
                raise ValueError("Library is closed")
            if context is None:
                context = getattr(self._capture_scopes, "current", None)
            if context is None:
                # Observe registered controllers, never synthesize source/worker ACK.
                for registration, reference, target in self._capture_owners.values():
                    owner = reference()
                    if target == session_id and owner is not None:
                        try:
                            run = self._capture_ack_state(owner)
                        except StateConflict:
                            raise StateConflict("SESSION_OPERATION_IN_PROGRESS") from None
                        context = CaptureControlContext(
                            self.root,
                            self._authority.instance,
                            session_id,
                            weakref.ref(owner),
                            registration,
                            run,
                            threading.get_ident(),
                            self._capture_issuer,
                        )
            if context is not None:
                self._validate_capture_binding(session_id, context)
            else:
                self._require_history()
                if self._is_live(session_id):
                    raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
            database = self._sql_owner if control_owner is None else control_owner
            binding = (
                (self._authority.instance, self._authority.epoch)
                if control_binding is None
                else control_binding
            )
            lock = self._session_locks.setdefault(session_id, threading.RLock())
        if not lock.acquire(blocking=False):
            if _contention is not None:
                _contention[0] = True
            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
        try:
            self._reconcile_sql_target(
                session_id,
                control=context,
                control_owner=database,
                control_binding=binding,
                deadline=deadline,
                _contention=_contention,
            )
        finally:
            lock.release()

    def _query_only_eligible(self) -> bool:
        """No proof may enter a write/control/capture loan or a root-held caller."""
        owner = self._sql_owner
        return (
            not self._sql_root_owned()
            and getattr(self._sql_current, "value", None) is None
            and getattr(self._sql_bounds, "current", None) is None
            and getattr(self._capture_scopes, "current", None) is None
            and getattr(self._sql_capture, "value", None) is None
            and (owner is None or getattr(owner._local, "current", None) is None)
        )

    def _query_only_cut(self, targets: tuple[str, ...], *, page: bool) -> _QueryOnlyCut:
        """Root held: actual owner/run identities, not a drained ACK or a receipt."""
        if self._connection is None or self._sql_closing:
            raise ValueError("Library is closed")
        owner = self._sql_owner
        if owner is None or self._missing_deletion_history:
            raise ValidationError(_HISTORY_UNAVAILABLE)
        if page:
            self._require_history()
        controllers: list[tuple[object, object, str]] = []
        for registration, reference, target in self._capture_owners.values():
            controller = reference()
            if target not in targets or controller is None:
                continue
            observe = getattr(controller, "capture_control_state", None)
            state = observe() if callable(observe) else None
            if (
                type(state) is not tuple
                or len(state) != 4
                or type(state[0]) is not str
                or any(type(ack) is not bool for ack in state[1:])
                or self._live_owners.get(target, {}).get(id(controller), lambda: None)()
                is not controller
            ):
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
            # False ACKs remain false. Only actual registration/owner/run bind this read.
            controllers.append((registration, controller, state[0]))
        return _QueryOnlyCut(
            owner,
            self._authority.instance,
            self._authority.epoch,
            self._history_version,
            tuple((sid, self._sql_fenced.version(sid)) for sid in targets),
            tuple(controllers),
        )

    def _query_only_read(
        self,
        session_id: str | None,
        kind: Literal["session", "chunks", "page"],
        *,
        position: dict[str, Any] | None = None,
        limit: int = 128,
        expected_catalog_version: int | None = None,
    ) -> _QueryOnlyResult | None:
        """One-second committed R proof; never clears a fence or grants a write."""
        if not self._query_only_eligible():
            return None
        if kind != "page" and type(session_id) is not str:
            return None  # Original public validation still determines invalid-input errors.
        if kind == "page":
            if not self._sql_fenced.snapshot():
                return None
        elif session_id is None or session_id not in self._sql_fenced:
            return None
        deadline = _entry_clock() + 1.0
        for attempt in range(1001):
            targets: tuple[str, ...]
            if kind == "page":
                targets = tuple(sorted(self._sql_fenced.snapshot()))
            else:
                assert session_id is not None
                targets = (session_id,) if session_id in self._sql_fenced else ()
            if not targets:
                return None
            contention = [False]
            changed = False
            history_cut: tuple[int, int, tuple[int, int, int] | None, object] | None = None
            try:
                history_error: ValidationError | None = None
                with self._reconciliation_root(deadline, _contention=contention):
                    history_cut = self._history_observation_cut()
                    before = self._query_only_cut(targets, page=False)
                    if kind == "page":
                        # The fence-free page checks the schema version before history.
                        try:
                            self._require_history()
                        except ValidationError as error:
                            history_error = error
                    if (
                        any(
                            sid in self._reserved_intents or self._authority.known(sid) is not None
                            for sid in targets
                        )
                        and kind != "page"
                    ):
                        raise StateConflict("Session has a deletion intent")
                journal_error: ValidationError | None = None
                present: set[str] = set()
                try:
                    # Keep BASE's unidentifiable incomplete-publication negative hint.
                    names, _settled = self._list_journal(self._journal_stamp())
                    if any(name.startswith(".tmp-") for name in names):
                        raise ValidationError("Incomplete deletion intent")
                    paths = {
                        sid: safe_path(self.root, f"deletion-journal/{sid}.json") for sid in targets
                    }
                    present = {sid for sid, path in paths.items() if path.exists()}
                except (OSError, ValueError):
                    if kind != "page":
                        raise ValidationError(_HISTORY_UNAVAILABLE) from None
                    # U2P-R-11: like `history_error`, an unusable journal is reported only
                    # after the schema version, the fence-free page's first check.
                    journal_error = ValidationError(_HISTORY_UNAVAILABLE)
                page_rows: list[tuple[str, str, int]] = []
                row: tuple[Any, ...] | None = None
                descriptors: tuple[str, ...] = ()
                deleted: set[str] = set()
                page_deletions: dict[str, tuple[Any, Any]] = {}
                catalog = None
                with before.owner.readonly_snapshot() as loan, loan.transaction():
                    version = loan.execute("PRAGMA user_version").fetchone()
                    if version is None or version[0] not in self._format_versions:
                        raise ValidationError("Unsupported library schema")
                    if history_error is not None:
                        raise history_error
                    if journal_error is not None:
                        raise journal_error
                    if kind == "page":
                        meta = loan.execute(
                            "SELECT version FROM storage_catalog_meta WHERE singleton=1"
                        ).fetchone()
                        if meta is None:
                            raise ValidationError(_HISTORY_UNAVAILABLE)
                        catalog = integer(meta[0]) + before.history_version
                        if (
                            (
                                position is not None
                                and (
                                    position["instance"] != before.instance
                                    or position["version"] != catalog
                                )
                            )
                            or expected_catalog_version is not None
                            and expected_catalog_version != catalog
                        ):
                            raise StateConflict("STALE_SESSION_VERSION")
                        page_rows = [
                            tuple(value)
                            for value in loan.execute(
                                "SELECT s.session_id,s.state,s.state_version FROM storage_visible_sessions v "
                                "JOIN sessions s ON s.session_id=v.session_id "
                                "WHERE v.session_id>? ORDER BY v.session_id LIMIT ?",
                                (position["after"] if position else "", limit),
                            ).fetchall()
                        ]
                        # U2P-R-09: like the fence-free page, only this page's rows are
                        # checked; a hidden fenced target is not part of the answer.
                        verify = tuple(value[0] for value in page_rows)
                        if verify:
                            # U2P-PERF-01 P1: one statement per page, validated below
                            # in page order under the stable after-cut.
                            page_deletions = {
                                value[0]: (value[1], value[2])
                                for value in loan.execute(
                                    "SELECT session_id,generation,status FROM deleted_sessions "
                                    "WHERE session_id IN (" + ",".join("?" for _ in verify) + ")",
                                    verify,
                                ).fetchall()
                            }
                    else:
                        assert session_id is not None
                        value = loan.execute(
                            "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?",
                            (session_id,),
                        ).fetchone()
                        row = tuple(value) if value is not None else None
                        if kind == "chunks":
                            descriptors = tuple(
                                value[0]
                                for value in loan.execute(
                                    "SELECT descriptor FROM chunks WHERE session_id=? ORDER BY rowid",
                                    (session_id,),
                                ).fetchall()
                            )
                        verify = targets
                        for sid in verify:
                            value = loan.execute(
                                "SELECT generation,status FROM deleted_sessions WHERE session_id=?",
                                (sid,),
                            ).fetchone()
                            if value is not None:
                                try:
                                    integer(value[0], minimum=1)
                                    if value[1] not in _DELETION_STATUSES:
                                        raise ValidationError("Unsupported deletion status")
                                except ValueError:
                                    raise ValidationError(_HISTORY_UNAVAILABLE) from None
                                deleted.add(sid)
                before.owner.identity.check()
                try:
                    present.update(
                        sid
                        for sid in verify
                        if safe_path(self.root, f"deletion-journal/{sid}.json").exists()
                    )
                except (OSError, ValueError):
                    raise ValidationError(_HISTORY_UNAVAILABLE) from None
                with self._reconciliation_root(deadline, _contention=contention):
                    following_targets = (
                        tuple(sorted(self._sql_fenced.snapshot())) if kind == "page" else targets
                    )
                    after = self._query_only_cut(following_targets, page=kind == "page")
                    if before.owner is not after.owner or before.instance != after.instance:
                        raise ValidationError(_HISTORY_UNAVAILABLE)
                    changed = before != after
                    if not changed:
                        if kind == "page":
                            # The fence-free page's filter order: authority, reservation,
                            # then this row's validated DB record (first invalid row raises).
                            for sid in verify:
                                if (
                                    self._authority.known(sid) is not None
                                    or sid in self._reserved_intents
                                ):
                                    continue
                                found = page_deletions.get(sid)
                                if found is not None:
                                    integer(found[0], minimum=1)
                                    if found[1] not in _DELETION_STATUSES:
                                        raise ValidationError("Unsupported deletion status")
                                    deleted.add(sid)
                        negative = (
                            present
                            | deleted
                            | {
                                sid
                                for sid in verify
                                if sid in self._reserved_intents
                                or self._authority.known(sid) is not None
                            }
                        )
                        if kind != "page" and session_id in negative:
                            raise StateConflict("Session has a deletion intent")
                        if _entry_clock() >= deadline:
                            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
                        if kind == "page":
                            sessions = tuple(
                                Session(sid, SessionState(state), ver)
                                for sid, state, ver in page_rows
                                if sid not in negative
                            )
                            cursor = (
                                canonical(
                                    {
                                        "schema_version": 1,
                                        "instance": before.instance,
                                        "version": catalog,
                                        "after": page_rows[-1][0],
                                    }
                                ).decode("utf8")
                                if len(page_rows) == limit
                                else None
                            )
                            return _QueryOnlyResult(
                                sessions=sessions, next_cursor=cursor, catalog_version=catalog
                            )
                        if row is None:
                            raise KeyError(session_id)
                        assert session_id is not None
                        return _QueryOnlyResult(
                            session=Session(session_id, SessionState(row[0]), row[1]),
                            descriptors=descriptors,
                        )
            except _sql._LaneError as error:
                if kind == "page":
                    self._raise_sql_failure(error)
                try:
                    self._raise_sql_failure(error)
                except ValidationError:
                    self._query_only_unavailable(history_cut)
            except StateConflict:
                if not contention[0]:
                    raise
            except ValidationError:
                if kind == "page":
                    raise
                self._query_only_unavailable(history_cut)
            remaining = deadline - _entry_clock()
            if attempt == 1000 or remaining <= 0:
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
            assert contention[0] or changed
            self._sql_outside()
            _entry_wait(min(0.001, remaining))
        raise AssertionError("finite query-only loop")

    def _query_only_unavailable(
        self, cut: tuple[int, int, tuple[int, int, int] | None, object] | None
    ) -> NoReturn:
        """U2P-R-09: the fence-free read's answer to unverifiable deletion facts.

        `_live` invalidates the same observation and reports HISTORY_UNAVAILABLE;
        a proof for the same committed state does exactly the same, never more.
        """
        if cut is not None:
            with self._sql_root():
                self._invalidate_same_history_observation(cut)
        raise ValidationError(_HISTORY_UNAVAILABLE) from None

    def _query_only_retry(self, session_id: object, deadline: float) -> bool:
        """U2P-R-08: the fence vanished between the refusal and the second proof.

        Only where a proof could apply (never in capture/root/loan scope), only
        once, and only inside the public call's own one-second budget.
        """
        return (
            type(session_id) is str
            and self._query_only_eligible()
            and session_id not in self._sql_fenced
            and _entry_clock() < deadline
        )

    def _reconcile_global_targets(self, deadline: float) -> None:
        """Optional repair never substitutes RAM facts for the caller's original SQL reads."""
        self._sql_outside()
        for target in self._sql_fenced.snapshot():
            if _entry_clock() >= deadline:
                return
            try:
                self._reconcile_entry_target(target, deadline=deadline)
            except Exception:
                # A different target cannot veto a global observation. The fence
                # and native cleanup debt remain; the caller still performs its
                # own committed SQL/journal validation and original error channel.
                # BaseException is deliberately not treated as optional failure.
                continue

    def _validate_capture_control(self, session_id: str, context: CaptureControlContext) -> None:
        """Root held; revalidate every use, never infer permission from an owner."""
        self._validate_capture_binding(session_id, context)
        self._live(session_id)

    def _validate_capture_binding(self, session_id: str, context: CaptureControlContext) -> None:
        """Binding-only precondition for committed-snapshot reconciliation, not admission."""
        if (
            type(context) is not CaptureControlContext
            or context.issuer is not self._capture_issuer
            or context.root != self.root
            or context.instance != self._authority.instance
            or context.session_id != session_id
            or context.thread_id != threading.get_ident()
            or self._connection is None
        ):
            raise StateConflict("SESSION_LIVE")
        owner = context.owner()
        known = self._capture_owners.get(id(owner))
        if (
            owner is None
            or known is None
            or known[0] is not context.registration
            or known[1]() is not owner
            or known[2] != session_id
            or self._live_owners.get(session_id, {}).get(id(owner), lambda: None)() is not owner
            or self._capture_ack_state(owner) != context.run_id
            or self._is_live(session_id)
        ):
            raise StateConflict("SESSION_LIVE")

    @contextmanager
    def _capture_scope(
        self, session_id: str, context: CaptureControlContext | None
    ) -> Iterator[None]:
        if context is not None:
            self._reconcile_capture_target(session_id, context)
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="_capture_scope",
            before_commit=None,
        ):
            if context is not None:
                self._validate_capture_control(session_id, context)
            previous = getattr(self._capture_scopes, "current", None)
            self._capture_scopes.current = context
        try:
            yield
        finally:
            self._capture_scopes.current = previous

    def _require_management_or_capture(self, session_id: str) -> bool:
        context = getattr(self._capture_scopes, "current", None)
        if context is not None:
            self._validate_capture_control(session_id, context)
            return True
        self._require_history()
        return False

    def _is_live(self, session_id: str) -> bool:
        # Called under the root mutex; owners must answer without taking their own locks.
        if has_active_writer(self.root, session_id):
            return True
        owners = self._live_owners.get(session_id, {})
        live = False
        for identity, reference in tuple(owners.items()):
            owner = reference()
            if owner is None:
                owners.pop(identity, None)
            elif owner.is_live():
                live = True
        if not owners:
            self._live_owners.pop(session_id, None)
        return live

    def create_session(self, session_id: str) -> Session:
        with self._sql_section(
            session_id,
            write=True,
            exclusive=False,
            epoch_write=False,
            purpose="create_session",
            before_commit=None,
        ):
            self._check_claim(session_id)
            self._live(session_id)
            with self._transaction() as connection:
                try:
                    connection.execute(
                        "INSERT INTO sessions(session_id,state,state_version) VALUES(?,?,0)",
                        (session_id, SessionState.CREATED.value),
                    )
                except sqlite3.IntegrityError as exc:
                    raise StateConflict("Session already exists") from exc
                self._event(connection, session_id, "CREATED", 0)
            return self.get_session(session_id)

    def get_session(self, session_id: str) -> Session:
        deadline = _entry_clock() + 1.0
        proof = self._query_only_read(session_id, "session")
        if proof is not None:
            assert proof.session is not None
            return proof.session
        value: Session | None = None
        try:
            value = self._get_session_query(session_id)
        except StateConflict as error:
            if error.args != ("SESSION_OPERATION_IN_PROGRESS",):
                raise
            proof = self._query_only_read(session_id, "session")
            if proof is not None:
                assert proof.session is not None
                return proof.session
            if not self._query_only_retry(session_id, deadline):
                raise
        if value is None:
            # U2P-R-08: one ordinary retry; its own outcome is the answer.
            value = self._get_session_query(session_id)
        proof = self._query_only_read(session_id, "session")
        if proof is not None:
            assert proof.session is not None
            return proof.session
        return value

    def _get_session_query(self, session_id: str) -> Session:
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            query_only=True,
            purpose="get_session",
            before_commit=None,
        ):
            self._live(session_id)
            row = self._db.execute(
                "SELECT state,state_version FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()
            if row is None:
                raise KeyError(session_id)
            return Session(session_id, SessionState(row[0]), row[1])

    def check_local_catalog(self) -> None:
        """Construction/cleanup check, not permission for management or publication."""
        with self._sql_section(
            None,
            write=False,
            exclusive=False,
            epoch_write=False,
            global_reconciliation="none",
            purpose="check_local_catalog",
            before_commit=None,
        ):
            self._check_version()

    def check_management_history(self) -> None:
        """Control-lane preflight, with no implicit deep scan or permission fallback."""
        try:
            with self._sql_section(
                None,
                write=False,
                exclusive=False,
                epoch_write=False,
                global_reconciliation="none",
                purpose="check_management_history",
                before_commit=self._require_history,
            ):
                self._check_version()
                self._require_history()
        except (ValueError, OSError, sqlite3.Error):
            raise ValidationError(_HISTORY_UNAVAILABLE) from None

    def authority_view(self, session_id: str) -> dict[str, Any]:
        """Exact public observation; callers must acquire a lease for an actual Job."""
        with self.job_authority(self.db_path, session_id) as state:
            if self._connection is None or self._job_authorities.get(self.db_path) is not self:
                raise ValidationError(_HISTORY_UNAVAILABLE)
            entry = self._authority.known(session_id)
            return {
                "session_id": session_id,
                "authority": state,
                "generation": entry.generation if entry else None,
            }

    def _observe_history_stamp(self, stamp: tuple[int, int, int]) -> None:
        """Root held: one invalidation per observed change, never per denied peek.

        A caller observing no permission must not cancel an in-flight initial or
        repair audit. This hint creates no receipt and never extends its lifetime.
        """
        previous = self._authority_seen_stamp
        self._authority_seen_stamp = stamp
        if previous is not None and previous != stamp:
            self._authority.invalidate()

    def _require_history(self) -> None:
        """Root held: positive authority is short-lived; negative floors are not."""
        try:
            stamp = self._journal_stamp()
        except (ValueError, OSError):
            self._authority.invalidate()
            raise ValidationError(_HISTORY_UNAVAILABLE) from None
        self._observe_history_stamp(stamp)
        if (
            stamp != self._authority_stamp
            or not self._authority.valid()
            or not self._visibility_ready
        ):
            raise ValidationError(_HISTORY_UNAVAILABLE)

    def sessions_page(
        self,
        *,
        cursor: str | None = None,
        limit: int = 128,
        expected_catalog_version: int | None = None,
    ) -> dict[str, Any]:
        """Exact keyset page. No OFFSET, H-row filtering or journal I/O."""
        if type(limit) is not int or not 1 <= limit <= 128:
            raise ValidationError("Invalid session page limit")
        position = None
        if cursor is not None:
            if type(cursor) is not str:
                raise ValidationError("Invalid session page cursor")
            position = strict_json(cursor.encode("utf-8"), limit=1024)
            if set(position) != {"schema_version", "instance", "version", "after"}:
                raise ValidationError("Invalid session page cursor")
            schema(position)
            integer(position["version"])
            identifier(position["after"])
        if expected_catalog_version is not None:
            integer(expected_catalog_version)
        proof = self._query_only_read(
            None,
            "page",
            position=position,
            limit=limit,
            expected_catalog_version=expected_catalog_version,
        )
        if proof is not None:
            return {
                "sessions": list(proof.sessions),
                "next": proof.next_cursor,
                "catalog_version": proof.catalog_version,
            }
        with self._sql_section(
            None,
            write=False,
            exclusive=False,
            epoch_write=False,
            query_only=True,
            purpose="sessions_page",
            before_commit=self._require_history,
        ):
            self._check_version()
            self._require_history()
            row = self._db.execute(
                "SELECT version FROM storage_catalog_meta WHERE singleton=1"
            ).fetchone()
            if row is None:
                raise ValidationError(_HISTORY_UNAVAILABLE)
            version = integer(row[0]) + self._history_version
            if (
                (
                    position is not None
                    and (
                        position["instance"] != self._authority.instance
                        or position["version"] != version
                    )
                )
                or expected_catalog_version is not None
                and expected_catalog_version != version
            ):
                raise StateConflict("STALE_SESSION_VERSION")
            after = position["after"] if position else ""
            rows = self._db.execute(
                "SELECT s.session_id,s.state,s.state_version FROM storage_visible_sessions v "
                "JOIN sessions s ON s.session_id=v.session_id "
                "WHERE v.session_id>? ORDER BY v.session_id LIMIT ?",
                (after, limit),
            ).fetchall()
            candidates = [
                row[0]
                for row in rows
                if self._authority.known(row[0]) is None and row[0] not in self._reserved_intents
            ]
            intents = self._db_intents(candidates)
            listed = frozenset(candidates)
            result = [
                Session(row[0], SessionState(row[1]), row[2])
                for row in rows
                if row[0] in listed
                and self._authority.known(row[0]) is None
                and row[0] not in self._reserved_intents
                and row[0] not in intents
            ]
            self._require_history()
            following = (
                canonical(
                    {
                        "schema_version": 1,
                        "instance": self._authority.instance,
                        "version": version,
                        "after": rows[-1][0],
                    }
                ).decode("utf-8")
                if len(rows) == limit
                else None
            )
            answer = {"sessions": result, "next": following, "catalog_version": version}
        proof = self._query_only_read(
            None,
            "page",
            position=position,
            limit=limit,
            expected_catalog_version=expected_catalog_version,
        )
        if proof is not None:
            return {
                "sessions": list(proof.sessions),
                "next": proof.next_cursor,
                "catalog_version": proof.catalog_version,
            }
        return answer

    def list_sessions(self) -> list[Session]:
        """Compatibility O(S) list. History size H never enters this hot path."""
        result: list[Session] = []
        cursor = None
        while True:
            page = self.sessions_page(cursor=cursor)
            result.extend(page["sessions"])
            cursor = page["next"]
            if cursor is None:
                return result

    @staticmethod
    def _event(connection: sqlite3.Connection, session_id: str, kind: str, version: int) -> None:
        connection.execute(
            "INSERT INTO storage_events(session_id,kind,state_version) VALUES(?,?,?)",
            (session_id, kind, version),
        )

    def _check_claim(self, session_id: str) -> None:
        with self._sql_root():
            owner = self._claims.get(session_id)
            if (
                owner is not None
                and owner != threading.get_ident()
                and session_id in self._exclusive_claims
            ):
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")

    def _admit_session(
        self,
        session_id: str,
        operation: str,
        expected_version: int | None,
        prefetched: _JournalObservation | None = None,
    ) -> bool:
        """Root mutex held: decide every refusal before publishing any claim."""
        if expected_version is not None:
            integer(expected_version)
        self._require_management_or_capture(session_id)
        if self._writer_intent(session_id):
            if operation == "recover":
                return False  # Preserve recover's read-only DELETE_PENDING result.
            raise StateConflict("DELETE_PENDING")
        if self._is_live(session_id):
            if operation == "seal":
                raise StateConflict("Writer has not drained")
            if operation == "recover" and has_active_writer(self.root, session_id):
                raise StateConflict("Live writer cannot be recovered")
            raise StateConflict("SESSION_LIVE")
        row = self._db.execute(
            "SELECT state,state_version FROM sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        version = row[1] if row else None
        if (
            expected_version is not None
            and expected_version != version
            and (row is None or row[0] != SessionState.FINALIZED.value)
        ):
            raise StateConflict("STALE_SESSION_VERSION")
        if row is None:
            if operation == "seal":
                raise KeyError(session_id)
            try:
                directory = safe_path(self.root, f"sessions/{session_id}")
                if not directory.is_dir():
                    raise KeyError(session_id)
            except ValidationError:
                raise StateConflict("INSPECTION_UNSAFE") from None
            except OSError:
                raise StateConflict("INSPECTION_UNAVAILABLE") from None
        elif operation == "seal" and row[0] != SessionState.FINALIZED.value:
            # A legacy direct seal call must also reject an illegal state
            # before a claim can interfere with any cooperating caller.
            transition_session(
                Session(session_id, SessionState(row[0]), row[1]),
                SessionState.FINALIZED,
                row[1],
            )
        return True

    @contextmanager
    def _session_operation(
        self,
        session_id: str,
        *,
        exclusive: bool = True,
        admission: str | None = None,
        expected_version: int | None = None,
        history_binding: tuple[str, int] | None = None,
    ) -> Iterator[None]:
        """Serialize one session without holding the capture writer's root mutex."""
        identifier(session_id)
        with self._mutex:
            lock = self._session_locks.setdefault(session_id, threading.RLock())
        # Waiting is deliberately outside root_mutex. Nested recovery/manifest
        # operations on the same thread retain the original claim.
        with lock:
            if session_id in self._sql_fenced:
                context = getattr(self._capture_scopes, "current", None)
                if context is not None:
                    self._reconcile_capture_target(session_id, context)
                else:
                    with self._mutex:
                        if history_binding is not None:
                            self._require_finalization_binding(history_binding)
                        self._require_management_or_capture(session_id)
                    self._reconcile_entry_target(session_id)
            with self._sql_section(
                session_id,
                write=False,
                exclusive=False,
                epoch_write=False,
                purpose="_session_operation",
                before_commit=None,
            ):
                if history_binding is not None and history_binding != (
                    self._authority.instance,
                    self._authority.epoch,
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                nested = session_id in self._claims
                admitted = admission is None or self._admit_session(
                    session_id, admission, expected_version
                )
                self._check_claim(session_id)
                if admitted:
                    self._claims[session_id] = threading.get_ident()
                if admitted and not nested and exclusive:
                    self._exclusive_claims.add(session_id)
            try:
                yield
            except (_PublicationStalled, _AdmissionStalled):
                # S3-b: a closed stall code reaches the caller; it is not a deletion
                # conflict, and root may still be held by the very holder it waited for.
                raise
            except StateConflict:
                with self._sql_section(
                    session_id,
                    write=False,
                    exclusive=False,
                    epoch_write=False,
                    purpose="_session_operation",
                    before_commit=None,
                ):
                    deleted = self._writer_intent(session_id)
                if deleted:
                    raise StateConflict("DELETE_PENDING") from None
                raise
            finally:
                if admitted and not nested:
                    with self._mutex:
                        self._claims.pop(session_id, None)
                        self._exclusive_claims.discard(session_id)

    def _manifest_current(self, manifest: dict[str, Any]) -> None:
        """Called under root mutex immediately before publishing a snapshot."""
        sid = manifest["session_id"]
        self._check_claim(sid)
        self._live(sid)
        row = self._db.execute(
            "SELECT generation,state_version FROM sessions WHERE session_id=?", (sid,)
        ).fetchone()
        if row is None or (row[0], row[1]) != (manifest["generation"], manifest["state_version"]):
            raise StateConflict("STALE_SESSION_VERSION")

    def transition(self, session_id: str, target: SessionState, expected_version: int) -> Session:
        with self._sql_section(
            session_id,
            write=True,
            exclusive=False,
            epoch_write=False,
            purpose="transition",
            before_commit=None,
        ):
            self._check_claim(session_id)
            if target == SessionState.FINALIZED:
                raise StateConflict("Use finalize_session to seal the original list")
            with self._transaction() as connection:
                current = self.get_session(session_id)
                changed = transition_session(current, target, expected_version)
                connection.execute(
                    """UPDATE sessions SET state=?,state_version=?,generation=generation+1,
                                      manifest_sync_pending=1 WHERE session_id=?""",
                    (changed.state.value, changed.state_version, session_id),
                )
                self._event(connection, session_id, changed.state.value, changed.state_version)
            return changed

    def register_chunk(self, descriptor: ChunkDescriptor | SealedChunk) -> None:
        """Catalog a sealed bundle; all hashing runs outside the root mutex.

        A SealedChunk issued by this process's sealer for this root was verified on
        disk exactly once while sealing; it gets a cheap identity check (descriptor
        bytes and PCM size) and a deletion test of its own session only, so another
        session's journal cannot stop a recording. Everything else (recovery
        adoption, external callers, a released or copied capability) is fully
        verified and uses the management deletion check, as before. SQLite busy
        is retried within the connection's original timeout, never under root.
        """
        owner = self._sql_owner
        assert owner is not None
        budget = owner.original_timeout_ms / 1000
        deadline = _registration_clock() + budget
        # FIX-R24 (U2P-R-24): a capture registration keeps this deadline only as the
        # reference of its diagnostics; its in-process waits use the admission limit and
        # its native BUSY/LOCKED retries get the budget from the first one (r26 (ii)).
        capture = getattr(self._sql_capture, "value", None) is not None
        try:
            with (
                self._sql_bound_scope("register", deadline, capture=capture),
                nullcontext() if capture else bounded_sealed_reads(deadline, _registration_clock),
            ):
                self._register_chunk(descriptor, deadline, budget if capture else None)
        except _sql._PermitExpired:
            error = sqlite3.OperationalError("database is locked")
            error.sqlite_errorcode = sqlite3.SQLITE_BUSY
            error.sqlite_errorname = "SQLITE_BUSY"
            error.add_note("recoryn registration origin=permit; no native BUSY observed")
            raise error from None

    def _register_chunk(
        self,
        descriptor: ChunkDescriptor | SealedChunk,
        deadline: float,
        capture_budget: float | None = None,
    ) -> None:
        """Catalog a sealed bundle; all hashing runs outside the root mutex.

        A SealedChunk issued by this process's sealer for this root was verified on
        disk exactly once while sealing; it gets a cheap identity check (descriptor
        bytes and PCM size) and a deletion test of its own session only, so another
        session's journal cannot stop a recording. Everything else (recovery
        adoption, external callers, a released or copied capability) is fully
        verified and uses the management deletion check, as before. SQLite busy
        is retried within the connection's original timeout, never under root.
        """
        candidate = descriptor
        sealed = issued_descriptor(candidate, self.root)
        if sealed is not None:
            descriptor = sealed
            self._check_sealed_identity(safe_path(self.root, descriptor.relative_path), sealed)
        else:
            if isinstance(descriptor, SealedChunk):
                descriptor = descriptor.descriptor
            path = safe_path(self.root, descriptor.relative_path)
            if verify_bundle(path) != descriptor:
                raise ValidationError("Catalog descriptor differs from verified bundle")
        session_id = descriptor.session_id

        def attempt() -> None:
            # Root held, busy_timeout=0. A retry never inherits old authority.
            if sealed is not None and issued_descriptor(candidate, self.root) != sealed:
                raise StateConflict("Sealed chunk released before registration")
            # Admission must never create an exclusive claim over a live
            # recorder. Even if that invariant is broken, preserve its writer.
            if not self._is_live(session_id):
                self._check_claim(session_id)
            if sealed is not None:
                if self._writer_intent(session_id):
                    raise StateConflict("Session has a deletion intent")
            else:
                self._live(session_id)
            with self._transaction() as connection:
                existing = connection.execute(
                    "SELECT descriptor FROM chunks WHERE chunk_id=?", (descriptor.chunk_id,)
                ).fetchone()
                encoded = canonical(descriptor.to_dict()).decode("utf-8")
                if existing:
                    if existing[0] != encoded:
                        raise StateConflict("Conflicting chunk identity")
                    return
                row = connection.execute(
                    "SELECT state FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()
                if row is None:
                    raise KeyError(session_id)
                if row[0] == SessionState.FINALIZED.value:
                    raise StateConflict("Finalized original list is immutable")
                # Only rows of the same track and epoch can overlap. SQLite evaluates
                # this in C instead of decoding every catalog row of the session.
                overlap = connection.execute(
                    "SELECT 1 FROM chunks WHERE session_id=? "
                    "AND json_extract(descriptor,'$.track_id')=? "
                    "AND json_extract(descriptor,'$.epoch_id')=? "
                    "AND json_extract(descriptor,'$.first_sequence')<=? "
                    "AND ?<=json_extract(descriptor,'$.last_sequence') LIMIT 1",
                    (
                        session_id,
                        descriptor.track_id,
                        descriptor.epoch_id,
                        descriptor.last_sequence,
                        descriptor.first_sequence,
                    ),
                ).fetchone()
                if overlap is not None:
                    raise StateConflict("Overlapping source sequence ranges")
                connection.execute(
                    "INSERT INTO chunks VALUES(?,?,?,?)",
                    (descriptor.chunk_id, descriptor.session_id, descriptor.relative_path, encoded),
                )
                connection.execute(
                    "UPDATE sessions SET generation=generation+1,manifest_sync_pending=1 "
                    "WHERE session_id=?",
                    (descriptor.session_id,),
                )

        owner = self._sql_owner
        assert owner is not None
        if self._connection is None or self._sql_closing:
            raise ValueError("Library is closed")
        queue = owner.coordinator
        binding = getattr(self._sql_capture, "value", None)
        proof = None
        if binding is not None:
            inspect = getattr(binding[0], "capture_control_state", None)
            state = inspect() if callable(inspect) else None
            if type(state) is not tuple or len(state) != 4:
                raise StateConflict("SESSION_LIVE")
            try:
                proof = queue.capture_proof(binding[0], state[0], candidate)
            except _sql._LaneError as error:
                if not _sql._known_failure(error):
                    raise
                if self._sql_closing:
                    raise ValueError("Library is closed") from None
                if isinstance(error, _sql._PermitExpired):
                    raise
                if sealed is not None and issued_descriptor(candidate, self.root) is None:
                    raise StateConflict("Sealed chunk released before registration") from None
                raise StateConflict("SESSION_LIVE") from error
        try:
            request = queue.request(
                "capture" if proof is not None else "management",
                proof=proof,
                deadline=None if capture_budget is not None else deadline,
            )
        except BaseException as error:
            if proof is not None:
                try:
                    queue.return_capture_proof(proof)
                except BaseException as secondary:
                    _sql._notes(error, [secondary])
            if not isinstance(error, _sql._LaneError) or not _sql._known_failure(error):
                raise
            if self._sql_closing:
                raise ValueError("Library is closed") from None
            if isinstance(error, _sql._PermitExpired):
                raise
            raise StateConflict("SESSION_LIVE") from error
        last_native: sqlite3.OperationalError | None = None
        native_deadline = None if capture_budget is not None else deadline
        primary: BaseException | None = None
        try:
            while True:
                try:
                    with self._sql_section(
                        session_id,
                        write=True,
                        purpose="register_chunk",
                        supplied=request,
                        before_commit=lambda: self._registration_commit_guard(
                            candidate, sealed, session_id
                        ),
                    ):
                        attempt()
                    return
                except _sql._PermitExpired:
                    if last_native is not None:
                        raise last_native from None
                    permit_error = sqlite3.OperationalError("database is locked")
                    permit_error.sqlite_errorcode = sqlite3.SQLITE_BUSY
                    permit_error.sqlite_errorname = "SQLITE_BUSY"
                    permit_error.add_note(
                        "recoryn registration origin=permit; no native BUSY observed"
                    )
                    raise permit_error from None
                except sqlite3.OperationalError as error:
                    code = getattr(error, "sqlite_errorcode", None)
                    if type(code) is not int or code & 255 not in (5, 6):
                        raise
                    last_native = error
                    if native_deadline is None:
                        assert capture_budget is not None
                        native_deadline = _registration_clock() + capture_budget
                    remaining = native_deadline - _registration_clock()
                    if remaining <= 0:
                        raise
                _registration_wait(min(0.01, remaining))
        except BaseException as body_error:
            primary = body_error
            raise
        finally:
            try:
                if request.state in ("PENDING", "GRANTED"):
                    queue.finish(request)
            except BaseException as error:
                if primary is not None:
                    _sql._notes(primary, [error])
                elif isinstance(error, _sql._LaneError):
                    self._raise_sql_failure(error)
                else:
                    raise

    @staticmethod
    def _check_sealed_identity(path: Path, descriptor: ChunkDescriptor) -> None:
        """The bundle a sealer just published is still that bundle (no re-hash)."""

        def read_identity() -> None:
            expected = canonical(descriptor.to_dict()) + b"\n"
            with open_file(path / "descriptor.json", "rb") as stream:
                if stream.read(len(expected) + 1) != expected:
                    raise ValidationError("Sealed chunk changed before registration")
            with open_file(path / "audio.pcm", "rb") as stream:
                if os.fstat(stream.fileno()).st_size != descriptor.byte_count:
                    raise ValidationError("Sealed chunk changed before registration")

        retry_sealed_read(read_identity)

    def chunks(self, session_id: str) -> list[ChunkDescriptor]:
        deadline = _entry_clock() + 1.0
        proof = self._query_only_read(session_id, "chunks")
        if proof is not None:
            return self._decode_chunks(list(proof.descriptors))
        value: list[ChunkDescriptor] | None = None
        try:
            value = self._chunks_query(session_id)
        except StateConflict as error:
            if error.args != ("SESSION_OPERATION_IN_PROGRESS",):
                raise
            proof = self._query_only_read(session_id, "chunks")
            if proof is not None:
                return self._decode_chunks(list(proof.descriptors))
            if not self._query_only_retry(session_id, deadline):
                raise
        if value is None:
            # U2P-R-08: one ordinary retry; its own outcome is the answer.
            value = self._chunks_query(session_id)
        proof = self._query_only_read(session_id, "chunks")
        return self._decode_chunks(list(proof.descriptors)) if proof is not None else value

    def _chunks_query(self, session_id: str) -> list[ChunkDescriptor]:
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            query_only=True,
            purpose="chunks",
            before_commit=None,
        ):
            self.get_session(session_id)
            rows = self._chunk_rows(session_id)
        return self._decode_chunks(rows)

    def _chunk_rows(self, session_id: str) -> list[str]:
        # Caller holds root_mutex only while copying SQLite rows.
        return [
            row[0]
            for row in self._db.execute(
                "SELECT descriptor FROM chunks WHERE session_id=? ORDER BY rowid", (session_id,)
            )
        ]

    @staticmethod
    def _decode_chunks(rows: list[str]) -> list[ChunkDescriptor]:
        descriptors = [ChunkDescriptor.from_dict(strict_json(row.encode("utf-8"))) for row in rows]
        epochs: dict[tuple[str, str], int] = {}
        for descriptor in descriptors:
            key = (descriptor.track_id, descriptor.epoch_id)
            epochs.setdefault(key, len(epochs))
        return sorted(
            descriptors,
            key=lambda d: (
                d.track_id,
                epochs[(d.track_id, d.epoch_id)],
                d.first_sequence,
                d.chunk_id,
            ),
        )

    def record_capture_health(self, session_id: str, health: dict[str, Any]) -> None:
        encoded = canonical(
            _bounded_health_projection(health)
            if health.get("health_schema_version") == 2
            else health
        )
        strict_json(encoded)
        with self._sql_section(
            session_id,
            write=True,
            exclusive=False,
            epoch_write=False,
            purpose="record_capture_health",
            before_commit=None,
        ):
            self._check_claim(session_id)
            self.get_session(session_id)
            current = self._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()[0]
            if '"health_schema_version":2' in current.replace(" ", ""):
                # Backend metadata is additive; legacy writers cannot erase v2 authority.
                existing = strict_json(current.encode())
                for key in (
                    "health_schema_version",
                    "health_version",
                    "epochs",
                    "tracks",
                    "has_unknown",
                    "detail_complete",
                    "capture_run_id",
                    "checkpoint_seq",
                    "run_status",
                ):
                    if key in existing and health.get(key) != existing[key]:
                        raise StateConflict("HEALTH_EVENT_CONFLICT")
            # Metadata size is bounded; callers must only supply the health DTO,
            # never audio, secrets or free-form provider exception bodies.
            with self._transaction() as connection:
                connection.execute(
                    "UPDATE sessions SET capture_health=?,generation=generation+1,"
                    "manifest_sync_pending=1 WHERE session_id=?",
                    (encoded.decode("utf-8"), session_id),
                )

    @contextmanager
    def _health_transaction(self) -> Iterator[sqlite3.Connection]:
        """Authority holds root_mutex: ancillary metadata never waits on SQLite busy."""
        connection = self._db
        timeout = connection.execute("PRAGMA busy_timeout").fetchone()[0]
        connection.execute("PRAGMA busy_timeout=0")
        try:
            with self._transaction() as transaction:
                yield transaction
        finally:
            connection.execute(f"PRAGMA busy_timeout={timeout}")

    def defer_capture_health(
        self, session_id: str, run_id: str, *, expected_health_version: int | None = None
    ) -> None:
        """Best-effort conservative marker; no CLOSED or fabricated observations.

        G-P08b: with ``expected_health_version`` a marker started before a resolution (which
        raises the version) is refused; the marker itself never raises the version. The
        run's first persisted contamination records ``deferred_prior`` once.
        """
        old = self.capture_health(session_id, for_capture=True)
        if expected_health_version is not None:
            integer(expected_health_version)
            if old.get("health_version", 0) != expected_health_version:
                raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
        previous = canonical(old).decode()
        self._record_deferred_prior(old, old, run_id)
        old.update(
            health_status="DEFERRED",
            health_error="HEALTH_RECOVERY_PENDING",
            has_unknown=True,
            detail_complete=False,
            deferred_run_id=run_id,
        )
        for track in old.get("tracks", {}).values():
            track.update(detail_complete=False, media_loss_unknown=True, count_complete=False)
            track.update(track_loss(track))
        body = canonical(_bounded_health_projection(old)).decode()
        with self._health_authority(session_id, capture=True) as authority:
            if authority != "VALID":
                raise StateConflict("DELETE_PENDING")
            current = self._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()[0]
            if current != previous:
                raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
            with self._health_transaction() as connection:
                connection.execute(
                    "UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?",
                    (body, session_id),
                )

    def note_capture_health_deferred(self, session_id: str, run_id: str | None = None) -> None:
        """Nonpersistent conservative read-model fact, independent of marker storage."""
        # Negative-only RAM publication: one leaf-locked set operation, no SQL, root or
        # external callback. The health try-only path must retain this fact even
        # when root is occupied; it never grants authority or a positive ACK.
        # G-P08b: the fact names its run; None (run unknown) is never resolvable.
        with self._deferred_health_lock:
            self._deferred_health_facts.setdefault(session_id, set()).add(run_id)

    def _deferred_pending(self, session_id: str) -> bool:
        with self._deferred_health_lock:
            return bool(self._deferred_health_facts.get(session_id))

    def _deferred_facts(self, session_id: str) -> set[str | None]:
        """A copy of the session's RAM facts (diagnostics and tests)."""
        with self._deferred_health_lock:
            return set(self._deferred_health_facts.get(session_id, ()))

    @staticmethod
    def _record_deferred_prior(target: dict[str, Any], old: dict[str, Any], run_id: str) -> None:
        """Record the run's prior has_unknown once, at its first persisted contamination."""
        prior = old.get("deferred_prior")
        if isinstance(prior, dict) and prior.get("run_id") == run_id:
            return  # never overwritten by the same run's later marker or view write
        target["deferred_prior"] = {
            "run_id": run_id,
            # Another run's prior still present is debt: conservative True.
            "has_unknown": bool(old.get("has_unknown", False)) or prior is not None,
        }

    @staticmethod
    def _deferred_health_view(health: dict[str, Any]) -> dict[str, Any]:
        health.update(
            health_status="DEFERRED",
            health_error="HEALTH_RECOVERY_PENDING",
            has_unknown=True,
            detail_complete=False,
        )
        for track in health.get("tracks", {}).values():
            track.update(detail_complete=False, media_loss_unknown=True, count_complete=False)
            track.update(track_loss(track))
        return health

    def capture_health_pending(self, session_id: str) -> bool:
        """Stop admission checks canonical OPEN runs, not only the last run's projection."""
        health = self.capture_health(session_id)
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="capture_health_pending",
            before_commit=None,
        ):
            return health.get("health_status") == "DEFERRED" or bool(
                self._db.execute(
                    "SELECT 1 FROM capture_health_runs WHERE session_id=? AND status='OPEN' LIMIT 1",
                    (session_id,),
                ).fetchone()
            )

    def capture_health(self, session_id: str, *, for_capture: bool = False) -> dict[str, Any]:
        if for_capture:
            return self._health_input(session_id, capture=True)[0]
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="capture_health",
            before_commit=None,
        ):
            session = self.get_session(session_id)
            row = self._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()
            raw = row[0]
            deferred = self._deferred_pending(session_id)
            open_runs = {
                r[0]
                for r in self._db.execute(
                    "SELECT capture_run_id FROM capture_health_runs WHERE session_id=? AND status='OPEN'",
                    (session_id,),
                )
            }
        health = strict_json(raw.encode("utf-8"))
        if (
            deferred
            or open_runs - {health.get("capture_run_id")}
            or (open_runs and session.state != SessionState.RECORDING)
        ):
            return self._deferred_health_view(health)
        return health

    @contextmanager
    def _health_authority(self, session_id: str, *, capture: bool = False) -> Iterator[str]:
        if not capture:
            with self._sql_section(session_id, purpose="_health_authority_probe"):
                context = getattr(self._capture_scopes, "current", None)
                if context is not None:
                    self._validate_capture_control(session_id, context)
                    capture = True
        observed = None
        verified = None
        if (
            not capture
            and getattr(self._sql_bounds, "current", None) is None
            and getattr(self._sql_current, "value", None) is None
        ):
            # Management validates actual journal content before taking D/C.
            # The capture/try-only path never performs this unbounded preflight.
            # FIX-R20 (decision-r20 2_P): an index this preflight verified is reused
            # while it is still the current one of the same generation (BASE's body
            # verification frequency); a stale or replaced index is fully re-read.
            with self._mutex:
                verified = self._verified_health_index()
            if verified is None:
                with self._without_root():
                    observed = self._journal_prefetch(fresh=True)
        with self._sql_section(
            session_id,
            write=True,
            purpose="_health_authority",
            before_commit=lambda: self._health_commit_guard(session_id, capture),
        ):
            self._check_version()
            if capture:
                try:
                    if self._missing_deletion_history:
                        state = "HISTORY_UNAVAILABLE"
                    elif self._writer_intent(session_id):
                        state = "DELETED"
                    elif self._db.execute(
                        "SELECT 1 FROM sessions WHERE session_id=?", (session_id,)
                    ).fetchone():
                        state = "VALID"
                    else:
                        state = "MISSING"
                except _HealthDeferred:
                    if self._health_bound():
                        raise  # G-P08b r4: contention, not missing history
                    state = "HISTORY_UNAVAILABLE"
                except (ValueError, OSError, sqlite3.Error):
                    state = "HISTORY_UNAVAILABLE"
            else:
                try:
                    stamp = self._journal_stamp()
                    self._observe_history_stamp(stamp)
                    known = self._authority.known(session_id)
                    expected = known.journal_generation if known is not None else None
                    if verified is not None:
                        # The reused index must still be current at decision time.
                        observation_valid = (
                            self._verified_health_index() is verified
                            and verified.journal is not None
                            and verified.journal.get(session_id) == expected
                        )
                    elif observed is None:
                        observation_valid = True
                    else:
                        observation_valid = self._accept_observation(observed)
                        if observation_valid:
                            self._health_verified = observed
                        observation_valid = (
                            observation_valid
                            and observed.journal is not None
                            and observed.journal.get(session_id) == expected
                        )
                    state = (
                        self._job_authority_state(session_id)
                        if observation_valid
                        and stamp == self._authority_stamp
                        and self._authority.valid()
                        and not self._missing_deletion_history
                        else "HISTORY_UNAVAILABLE"
                    )
                except (ValueError, OSError, sqlite3.Error):
                    state = "HISTORY_UNAVAILABLE"
            # Reservation and C remain; no root-held yield into a transaction.
            with self._without_root():
                yield state

    def _verified_health_index(self) -> _JournalObservation | None:
        """Root held: the management preflight's last accepted observation, only while a
        fresh preflight now could re-read nothing but the same verified index.

        Same generation (_history_version), no observation published since (epoch), the
        same index object, a settled stamp still current, and no memoized content
        failure. Any journal entry change, replaced or redirected directory, new
        generation, other publication or failure makes it stale: None, so the full
        preflight runs (FIX-R20, decision-r20 2_P). In-place body rewrites that change
        no stamp stay outside, as in BASE's index (_index_current).
        """
        memo = self._health_verified
        if (
            memo is None
            or self._connection is None
            or self._missing_deletion_history
            or not memo.settled
            or memo.content_failure
            or memo.journal is None
            or self._intent_failure is not None
            or memo.version != self._history_version
            or memo.epoch != self._published_observation
            or memo.journal is not self._intent_journal
            or memo.stamp is None
            or memo.stamp != self._intent_stamp
        ):
            return None
        try:
            if memo.stamp != self._journal_stamp():
                return None
        except (ValueError, OSError):
            return None
        return memo

    def _health_commit_guard(self, session_id: str, capture: bool) -> None:
        with self._sql_root():
            self._check_claim(session_id)
            if capture:
                if self._writer_intent(session_id):
                    raise StateConflict("DELETE_PENDING")
            elif not self._authority.valid():
                raise StateConflict(_HISTORY_UNAVAILABLE)

    def _health_input(
        self, session_id: str, *, capture: bool = False
    ) -> tuple[dict[str, Any], int]:
        # Prepare deletion authority off root; parse JSON after releasing its lease.
        with self._health_authority(session_id, capture=capture) as authority:
            if authority != "VALID":
                raise StateConflict(
                    "DELETE_PENDING" if authority != "HISTORY_UNAVAILABLE" else _HISTORY_UNAVAILABLE
                )
            raw = self._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()[0]
        health = strict_json(raw.encode())
        version = health.get("health_version", 0)
        integer(version)
        marker = health.get("health_schema_version")
        if marker is not None and (type(marker) is not int or marker != 2):
            raise ValidationError("HEALTH_VERSION_UNSUPPORTED")
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="_health_input",
            before_commit=None,
        ):
            row = self._db.execute(
                "SELECT COUNT(*),MAX(health_version),MIN(schema_version),MAX(schema_version) FROM capture_health_runs WHERE session_id=?",
                (session_id,),
            ).fetchone()
        if row[0]:
            if row[2] != 2 or row[3] != 2:
                raise ValidationError("HEALTH_VERSION_UNSUPPORTED")
            if marker != 2 or row[1] != version:
                raise ValidationError("HEALTH_UNREADABLE")
        elif marker == 2:
            raise ValidationError("HEALTH_UNREADABLE")
        return health, version

    def begin_capture_health(
        self, session_id: str, snapshot: dict[str, Any], *, expected_state_version: int
    ) -> int:
        return self._store_health(
            session_id,
            snapshot,
            expected_health_version=self._health_input(session_id, capture=True)[1],
            begin_version=expected_state_version,
            capture=True,
        )

    def checkpoint_capture_health(
        self, session_id: str, snapshot: dict[str, Any], *, expected_health_version: int
    ) -> int:
        return self._store_health(
            session_id, snapshot, expected_health_version=expected_health_version, capture=True
        )

    def finish_capture_health(
        self,
        session_id: str,
        snapshot: dict[str, Any],
        *,
        expected_health_version: int,
        receipt: CaptureReceipt,
    ) -> int:
        if not isinstance(receipt, CaptureReceipt) or not receipt.complete(
            snapshot.get("capture_run_id", "")
        ):
            raise StateConflict("HEALTH_ACK_PENDING")
        return self._store_health(
            session_id,
            snapshot,
            expected_health_version=expected_health_version,
            status="CLOSED",
            capture=True,
        )

    def resolve_capture_health_deferral(
        self,
        session_id: str,
        snapshot: dict[str, Any],
        *,
        expected_health_version: int,
        run_id: str,
        receipt: CaptureReceipt | None = None,
    ) -> int:
        """G-P08b: persist a write-deferred run's complete RAM facts and drop its debt.

        Without ``receipt`` the run stays OPEN (consumer opportunity); with a complete
        receipt the same write closes it (pause/stop opportunity). The run's own marker
        keys and RAM fact go in the same write authority section; any failure after the
        RAM fact is taken restores it.
        """
        if not isinstance(run_id, str) or not run_id or snapshot.get("capture_run_id") != run_id:
            raise ValidationError("HEALTH_EVENT_CONFLICT")
        status = "OPEN"
        if receipt is not None:
            if not isinstance(receipt, CaptureReceipt) or not receipt.complete(run_id):
                raise StateConflict("HEALTH_ACK_PENDING")
            status = "CLOSED"
        return self._store_health(
            session_id,
            snapshot,
            expected_health_version=expected_health_version,
            status=status,
            capture=True,
            resolve_run=run_id,
        )

    def _checkpoint_control_health(
        self,
        session_id: str,
        snapshot: dict[str, Any],
        *,
        expected_health_version: int,
        receipt: CaptureReceipt,
    ) -> int:
        """Persist known RAM facts after real drain; unresolved runs stay OPEN."""
        if not isinstance(receipt, CaptureReceipt) or not receipt.complete(
            snapshot.get("capture_run_id", "")
        ):
            raise StateConflict("HEALTH_ACK_PENDING")
        return self._store_health(
            session_id,
            snapshot,
            expected_health_version=expected_health_version,
            capture=True,
            control_receipt=receipt,
        )

    def _store_health(
        self,
        session_id: str,
        snapshot: dict[str, Any],
        *,
        expected_health_version: int,
        begin_version: int | None = None,
        status: str = "OPEN",
        capture: bool = False,
        control_receipt: CaptureReceipt | None = None,
        resolve_run: str | None = None,
    ) -> int:
        # Validation, encoding and projection happen outside the writer's root mutex.
        snapshot = json.loads(health_encoded(snapshot))
        validate_snapshot(snapshot)
        if snapshot["session_id"] != session_id:
            raise ValidationError("HEALTH_EVENT_CONFLICT")
        integer(expected_health_version)
        old, version = self._health_input(session_id, capture=capture)
        if version != expected_health_version:
            raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
        if any(not e.get("capture_run_id") for e in old.get("epochs", [])) and not old.get(
            "legacy_archive_run_id"
        ):
            snapshot["legacy_projection"] = old
        run_id, seq = snapshot["capture_run_id"], snapshot["checkpoint_seq"]
        closing: list[dict[str, Any]] = []
        if snapshot.get("gate_open_mono_ns") is not None:
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="_store_health",
                before_commit=None,
            ):
                prior_events = self._db.execute(
                    "SELECT payload FROM capture_health_events WHERE session_id=? AND capture_run_id=(SELECT capture_run_id FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? ORDER BY rowid DESC LIMIT 1) ORDER BY ordinal DESC LIMIT 256",
                    (session_id, session_id, run_id),
                ).fetchall()
            prior_facts = [json.loads(row[0]) for row in prior_events]
            closed_ids = {e["gap_id"] for e in prior_facts if e["kind"] == "CLOSE"}
            next_ordinal = max((e["ordinal"] for e in prior_facts), default=0) + 1
            for event in prior_facts:
                if (
                    event["reason"] in {"PAUSE", "SUSPEND"}
                    and event["kind"] == "OPEN"
                    and event["gap_id"] not in closed_ids
                ):
                    event.update(
                        event_id=stable_id(event["gap_id"], "close"),
                        kind="CLOSE",
                        open=False,
                        ordinal=next_ordinal,
                    )
                    next_ordinal += 1
                    event["start"], event["end"] = observed_interval(
                        event["start"],
                        snapshot["gate_open_mono_ns"],
                        event["clock_ref"],
                        snapshot["process_clock_id"],
                    )
                    if event["end"] is None:
                        event["range_quality"] = "UNKNOWN"
                    GapFact.from_dict(event)
                    closing.append(event)
        with self._sql_section(
            session_id,
            write=True,
            exclusive=False,
            epoch_write=False,
            purpose="_store_health",
            before_commit=None,
        ):
            previous = self._db.execute(
                "SELECT checkpoint_seq,status,payload FROM capture_health_runs WHERE session_id=? AND capture_run_id=?",
                (session_id, run_id),
            ).fetchone()
            event_rows = {
                event["event_id"]: self._db.execute(
                    "SELECT payload,digest FROM capture_health_events WHERE session_id=? AND event_id=?",
                    (session_id, event["event_id"]),
                ).fetchone()
                for event in snapshot["events"] + closing
            }
            # G-P08b: the run's own persisted unknown events (also those a view write
            # stored during the deferral) count toward the resolved has_unknown.
            persisted_unknown = resolve_run is not None and bool(
                self._db.execute(
                    "SELECT 1 FROM capture_health_events WHERE session_id=? AND capture_run_id=? "
                    "AND json_extract(payload,'$.source')!='CONTROL' "
                    "AND json_extract(payload,'$.lost_frames') IS NULL LIMIT 1",
                    (session_id, run_id),
                ).fetchone()
            )
        payload = health_encoded({k: v for k, v in snapshot.items() if k != "events"})
        if previous is not None:
            prior = json.loads(previous[2])
            if "legacy_projection" in prior:
                snapshot["legacy_projection"] = prior["legacy_projection"]
                payload = health_encoded({k: v for k, v in snapshot.items() if k != "events"})
            if seq < previous[0] or (
                previous[1] != "OPEN"
                and not (previous[1] == status and seq == previous[0] and payload == previous[2])
            ):
                raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
            for track, value in snapshot["tracks"].items():
                before = prior["tracks"].get(track)
                if before is None or value["epoch_id"] != before["epoch_id"]:
                    raise StateConflict("HEALTH_EVENT_CONFLICT")
                if any(
                    value.get(k, 0) < before.get(k, 0)
                    for k in ("accepted_frames", "dropped_frames", "device_lost_frames")
                ):
                    raise StateConflict("HEALTH_EVENT_CONFLICT")
            if seq == previous[0] and payload != previous[2]:
                raise StateConflict("HEALTH_EVENT_CONFLICT")
        elif (
            begin_version is None
            and status != "RECOVERED_UNCLEAN"
            and not (
                status == "OPEN"
                and isinstance(control_receipt, CaptureReceipt)
                and control_receipt.complete(snapshot["capture_run_id"])
            )
        ):
            raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
        events = [(e, health_encoded(e)) for e in snapshot["events"] + closing]
        event_digests = {event["event_id"]: sha256(body.encode()) for event, body in events}
        staged_ids: dict[str, str] = {}
        staged_phases: dict[tuple[str, str], str] = {}
        for event, body in events:
            phase_key = event["gap_id"], event["kind"]
            if (event["event_id"] in staged_ids and staged_ids[event["event_id"]] != body) or (
                phase_key in staged_phases and staged_phases[phase_key] != event["event_id"]
            ):
                raise StateConflict("HEALTH_EVENT_CONFLICT")
            staged_ids[event["event_id"]] = body
            staged_phases[phase_key] = event["event_id"]
            row = event_rows[event["event_id"]]
            if row is not None and (row[0] != body or row[1] != event_digests[event["event_id"]]):
                raise StateConflict("HEALTH_EVENT_CONFLICT")
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="_store_health",
                before_commit=None,
            ):
                phase = self._db.execute(
                    "SELECT event_id FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind=?",
                    (session_id, event["gap_id"], event["kind"]),
                ).fetchone()
                opening = (
                    self._db.execute(
                        "SELECT payload FROM capture_health_events WHERE session_id=? AND gap_id=? AND kind='OPEN'",
                        (session_id, event["gap_id"]),
                    ).fetchone()
                    if event["kind"] == "CLOSE"
                    else None
                )
            if phase is not None and phase[0] != event["event_id"]:
                raise StateConflict("HEALTH_EVENT_CONFLICT")
            if event["kind"] == "CLOSE":
                before = (
                    json.loads(opening[0])
                    if opening is not None
                    else next(
                        (
                            e
                            for e, _ in events
                            if e["gap_id"] == event["gap_id"] and e["kind"] == "OPEN"
                        ),
                        None,
                    )
                )
                if before is None or any(
                    event[k] != before[k]
                    for k in (
                        "session_id",
                        "capture_run_id",
                        "track_id",
                        "epoch_id",
                        "reason",
                        "source",
                        "clock_ref",
                        "lost_frames",
                        "count_quality",
                    )
                ):
                    raise StateConflict("HEALTH_EVENT_CONFLICT")
        if (
            resolve_run is None
            and previous is not None
            and seq == previous[0]
            and status == previous[1]
        ):
            if any(event_rows[event["event_id"]] is None for event, _ in events):
                raise StateConflict("HEALTH_EVENT_CONFLICT")
            return version
        tracks = {
            k: {**v, **track_loss(v), "count_complete": status == "CLOSED"}
            for k, v in snapshot["tracks"].items()
        }
        epoch = {"capture_run_id": run_id, "tracks": tracks, "queue": snapshot.get("queue")}
        if snapshot["process_clock_id"] == "legacy":
            tracks = {**old.get("tracks", {}), **tracks}
        legacy_epochs = [e for e in old.get("epochs", []) if not e.get("capture_run_id")]
        epochs = [
            e
            for e in old.get("epochs", [])
            if e.get("capture_run_id") and e.get("capture_run_id") != run_id
        ]
        epochs.append(epoch)
        projection = json.loads(
            health_encoded(
                {
                    **old,
                    "health_schema_version": 2,
                    "health_version": version + 1,
                    "capture_run_id": run_id,
                    "checkpoint_seq": seq,
                    "run_status": status,
                    "epochs": legacy_epochs + epochs[-8:],
                    "tracks": tracks,
                    "has_unknown": old.get("has_unknown", False)
                    or any(e["source"] != "CONTROL" and e["lost_frames"] is None for e, _ in events)
                    or any(not v["detail_complete"] for v in tracks.values()),
                    "detail_complete": len(epochs) <= 8
                    and all(v["detail_complete"] for v in tracks.values()),
                    **(
                        {"legacy_archive_run_id": run_id}
                        if "legacy_projection" in snapshot and not old.get("legacy_archive_run_id")
                        else {}
                    ),
                }
            )
        )
        # Keep the compatibility projection bounded; canonical events never get evicted.
        for item in projection["epochs"]:
            if not item.get("capture_run_id"):
                continue  # Do not reinterpret, truncate or decorate legacy records.
            for value in item["tracks"].values():
                if len(value.get("gaps", [])) > 16:
                    value["gaps"] = value["gaps"][-16:]
                    value["gap_detail_truncated"] = True
                    value["detail_complete"] = projection["detail_complete"] = False
                if len(value.get("loss_ranges", [])) > 16:
                    value["loss_ranges"] = value["loss_ranges"][-16:]
                    value["detail_complete"] = projection["detail_complete"] = False
        for value in projection["tracks"].values():
            for key in ("gaps", "loss_ranges"):
                if len(value.get(key, [])) > 16:
                    value[key] = value[key][-16:]
                    if key == "gaps":
                        value["gap_detail_truncated"] = True
                    value["detail_complete"] = projection["detail_complete"] = False
        for track, value in projection["tracks"].items():
            prior_events = (
                old.get("tracks", {}).get(track, {}).get("events", [])
                if previous is not None
                else []
            )
            recent = {e["event_id"]: e for e in prior_events}
            recent.update(
                {
                    e["event_id"]: e
                    for e, _ in events
                    if e["track_id"] == track and e["capture_run_id"] == run_id
                }
            )
            value["events"] = list(recent.values())[-16:]
            omitted = (
                old.get("tracks", {}).get(track, {}).get("events_omitted", 0)
                if previous is not None
                else 0
            )
            value["events_omitted"] = omitted + max(0, len(recent) - 16)
            if value["events_omitted"]:
                projection["detail_complete"] = value["detail_complete"] = False
        with self._sql_section(
            session_id,
            write=True,
            exclusive=False,
            epoch_write=False,
            purpose="_store_health",
            before_commit=None,
        ):
            other_open = bool(
                self._db.execute(
                    "SELECT 1 FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? AND status='OPEN' LIMIT 1",
                    (session_id, run_id),
                ).fetchone()
            )
        facts = self._deferred_facts(session_id)
        if resolve_run is not None:
            # Contract section 4.1 steps 3-4: only this run's keys can be present
            # (precondition (a), checked again in the write section); no view.
            prior = old.get("deferred_prior")
            if isinstance(prior, dict) and prior.get("run_id") == run_id:
                prior_unknown = bool(prior.get("has_unknown", True))
            elif old.get("deferred_run_id") == run_id:
                prior_unknown = True  # a marker without a prior (older bytes): conservative
            else:
                prior_unknown = bool(old.get("has_unknown", False))
            projection["has_unknown"] = (
                prior_unknown
                or persisted_unknown
                or any(e["source"] != "CONTROL" and e["lost_frames"] is None for e, _ in events)
                or any(not v["detail_complete"] for v in tracks.values())
            )
            for key in ("health_status", "health_error", "deferred_run_id", "deferred_prior"):
                projection.pop(key, None)
        elif facts or other_open:
            self._deferred_health_view(projection)
            if run_id in facts:
                # Section 4.2 (ii): this run's own RAM fact makes the view; record its prior.
                self._record_deferred_prior(projection, old, run_id)
        projection_body = canonical(_bounded_health_projection(projection))
        strict_json(projection_body)
        previous_body = canonical(old).decode()
        track_rows = [
            (
                track,
                value["epoch_id"],
                health_encoded(
                    {"session_id": session_id, "capture_run_id": run_id, "track_id": track, **value}
                ),
            )
            for track, value in snapshot["tracks"].items()
        ]
        taken = False
        try:
            with self._health_authority(session_id, capture=capture) as authority:
                if authority != "VALID":
                    raise StateConflict(
                        "DELETE_PENDING"
                        if authority != "HISTORY_UNAVAILABLE"
                        else _HISTORY_UNAVAILABLE
                    )
                self._check_claim(session_id)
                current = self._db.execute(
                    "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()[0]
                if current != previous_body:
                    raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
                if resolve_run is not None:
                    taken = self._take_deferral(session_id, run_id, old)
                self._write_health(
                    session_id,
                    run_id,
                    version,
                    seq,
                    status,
                    payload,
                    track_rows,
                    events,
                    event_digests,
                    projection_body,
                    begin_version,
                )
        except BaseException:
            if taken:
                # Contract section 4.1 step 6: every failure after the take, including a
                # _HealthDeferred after the COMMIT returned, restores the RAM fact.
                with self._deferred_health_lock:
                    self._deferred_health_facts.setdefault(session_id, set()).add(run_id)
            raise
        return version + 1

    def _take_deferral(self, session_id: str, run_id: str, old: dict[str, Any]) -> bool:
        """Preconditions (a)-(c) inside the write section; (c) and the take in one leaf hold."""
        if old.get("deferred_run_id") not in (None, run_id):
            raise StateConflict("HEALTH_RECOVERY_PENDING")
        if self._db.execute(
            "SELECT 1 FROM capture_health_runs WHERE session_id=? AND capture_run_id!=? AND status='OPEN' LIMIT 1",
            (session_id, run_id),
        ).fetchone():
            raise StateConflict("HEALTH_RECOVERY_PENDING")
        with self._deferred_health_lock:
            facts = self._deferred_health_facts.get(session_id, set())
            allowed = facts <= {run_id}
            taken = allowed and run_id in facts
            if taken:
                facts.discard(run_id)
        if not allowed:
            raise StateConflict("HEALTH_RECOVERY_PENDING")
        return taken

    def _write_health(
        self,
        session_id: str,
        run_id: str,
        version: int,
        seq: int,
        status: str,
        payload: Any,
        track_rows: list[tuple[str, str, Any]],
        events: list[tuple[dict[str, Any], Any]],
        event_digests: dict[str, Any],
        projection_body: bytes,
        begin_version: int | None,
    ) -> None:
        with self._health_transaction() as connection:
            if begin_version is not None:
                state_row = connection.execute(
                    "SELECT state,state_version FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()
                session = Session(session_id, SessionState(state_row[0]), state_row[1])
                changed = transition_session(session, SessionState.RECORDING, begin_version)
                connection.execute(
                    "UPDATE sessions SET state=?,state_version=? WHERE session_id=?",
                    (changed.state.value, changed.state_version, session_id),
                )
                self._event(connection, session_id, changed.state.value, changed.state_version)
            connection.execute(
                "INSERT INTO capture_health_runs VALUES(?,?,2,?,?,?,?) ON CONFLICT(session_id,capture_run_id) DO UPDATE SET health_version=excluded.health_version,checkpoint_seq=excluded.checkpoint_seq,status=excluded.status,payload=excluded.payload",
                (session_id, run_id, version + 1, seq, status, payload),
            )
            for track, epoch_id, body in track_rows:
                connection.execute(
                    "INSERT INTO capture_health_tracks VALUES(?,?,?,?,?) ON CONFLICT(session_id,capture_run_id,track_id,epoch_id) DO UPDATE SET payload=excluded.payload",
                    (session_id, run_id, track, epoch_id, body),
                )
            for event, body in events:
                connection.execute(
                    "INSERT OR IGNORE INTO capture_health_events VALUES(?,?,?,?,?,?,?,?)",
                    (
                        session_id,
                        event["event_id"],
                        event["capture_run_id"],
                        event["ordinal"],
                        body,
                        event["gap_id"],
                        event["kind"],
                        event_digests[event["event_id"]],
                    ),
                )
            connection.execute(
                "UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?",
                (projection_body.decode(), session_id),
            )

    def _resolve_capture_health_deferred(self, session_id: str) -> None:
        """Clear pending observation only after every run has a final health status."""
        old, _ = self._health_input(session_id)
        previous = canonical(old).decode()
        pending = self._deferred_pending(session_id)
        keys = ("health_status", "health_error", "deferred_run_id", "deferred_prior")
        if not pending and not any(key in old for key in keys):
            return
        resolved = dict(old)
        for key in keys:
            resolved.pop(key, None)
        if pending:
            resolved["has_unknown"] = True
        body = canonical(
            _bounded_health_projection(resolved)
            if resolved.get("health_schema_version") == 2
            else resolved
        ).decode()
        with self._health_authority(session_id) as authority:
            if authority != "VALID":
                raise StateConflict("DELETE_PENDING")
            if self._db.execute(
                "SELECT 1 FROM capture_health_runs WHERE session_id=? AND status='OPEN' LIMIT 1",
                (session_id,),
            ).fetchone():
                raise StateConflict("HEALTH_RECOVERY_PENDING")
            current = self._db.execute(
                "SELECT capture_health FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()[0]
            if current != previous:
                raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
            if body != previous:
                with self._health_transaction() as connection:
                    connection.execute(
                        "UPDATE sessions SET capture_health=?,generation=generation+1,manifest_sync_pending=1 WHERE session_id=?",
                        (body, session_id),
                    )
            with self._deferred_health_lock:
                self._deferred_health_facts.pop(session_id, None)

    def _renewed_capture_health(self, session_id: str) -> dict[str, Any]:
        """DEF-FINALIZE-RECEIPT: renew a short receipt, then recover the capture health.

        The media verification before this point needs no receipt; the health recovery
        does. The returned binding is not needed: the health writes check the receipt
        again at decision and commit time. The three stalls are StateConflicts, so they are
        re-raised before the StateConflict branch (like _recover_session's own re-raise);
        they and what no branch catches (another ValueError, TypeError, KeyError, an
        unknown _LaneError) propagate as an unexpected verifier failure, unlike
        _recover_capture_health's health-parsing failures.
        """
        try:
            self._refresh_finalization_history()  # None under a capture scope
        except (_PublicationStalled, _AdmissionStalled, _HealthDeferred):
            raise  # never a DEFERRED verdict (sealed section 1.4, DFR-R1-01)
        except ValidationError:
            code = _HISTORY_UNAVAILABLE
        except StateConflict as error:
            code = str(error)
            if code not in {"DELETE_PENDING", _HISTORY_UNAVAILABLE, "HEALTH_RECOVERY_PENDING"}:
                code = "HEALTH_RECOVERY_PENDING"
        except (OSError, sqlite3.Error):
            code = "HEALTH_RECOVERY_PENDING"
        else:
            return self._recover_capture_health(session_id)
        return {"status": "DEFERRED", "code": code, "has_unknown": True}

    def _recover_capture_health(self, session_id: str) -> dict[str, Any]:
        """Called under the existing session claim, after deletion/live admission."""
        try:
            _, observed_version = self._health_input(session_id)
            cursor = None
            while True:
                page = self.capture_health_details(
                    session_id, cursor=cursor, expected_health_version=observed_version
                )
                cursor = page["next_cursor"]
                if cursor is None:
                    break
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="_recover_capture_health",
                before_commit=None,
            ):
                rows = self._db.execute(
                    "SELECT schema_version,status,payload FROM capture_health_runs WHERE session_id=? ORDER BY capture_run_id",
                    (session_id,),
                ).fetchall()
            # Validate the entire run set before making any repair.
            snapshots = []
            for row in rows:
                if type(row[0]) is not int or row[0] != 2:
                    raise ValidationError("HEALTH_VERSION_UNSUPPORTED")
                snapshot = strict_json(row[2].encode(), limit=8 * 1024 * 1024)
                validate_snapshot({**snapshot, "events": []})
                if row[1] not in {"OPEN", "CLOSED", "RECOVERED_UNCLEAN"}:
                    raise ValidationError("HEALTH_UNREADABLE")
                snapshots.append((row[1], snapshot))
            legacy = self.capture_health(session_id)
            sources = [legacy] + [
                s["legacy_projection"] for _, s in snapshots if "legacy_projection" in s
            ]
            known: dict[tuple[str, str], int | None] = {}
            for source in sources:
                for entry in source.get("epochs", []):
                    if entry.get("capture_run_id"):
                        continue
                    for track, value in entry.get("tracks", {}).items():
                        epoch = value.get("epoch_id")
                        if not isinstance(epoch, str):
                            continue
                        count = value.get("dropped_frames")
                        count = count if type(count) is int and count >= 0 else None
                        key = track, epoch
                        if key in known and known[key] != count:
                            count = None
                        known[key] = count
            represented = {
                (track, value["epoch_id"])
                for _, item in snapshots
                for track, value in item["tracks"].items()
            }
            if not rows or legacy.get("deferred_run_id"):
                for chunk in self.chunks(session_id):
                    key = chunk.track_id, chunk.epoch_id
                    if key not in represented:
                        known.setdefault(key, None)
            session = self.get_session(session_id)
            unclean = session.state in {
                SessionState.RECORDING,
                SessionState.INTERRUPTED,
                SessionState.FINALIZING,
            }
            unclean = unclean and not any(s["process_clock_id"] != "legacy" for _, s in snapshots)
            unclean = unclean or bool(legacy.get("deferred_run_id")) and not rows
            unknown = [key for key, count in known.items() if unclean or count is None]
            if unclean and not known and not rows:
                unknown = [("session", "unidentified")]
            completed = {
                (track, value["epoch_id"])
                for _, s in snapshots
                if s["process_clock_id"] == "legacy"
                for track, value in s["tracks"].items()
            }
            for track, epoch in unknown:
                if (track, epoch) in completed:
                    continue
                rid = stable_id(stable_id(session_id, "legacy"), track, epoch)
                snapshots.append(
                    (
                        "OPEN",
                        {
                            "schema_version": 2,
                            "session_id": session_id,
                            "capture_run_id": rid,
                            "process_clock_id": "legacy",
                            "checkpoint_seq": 0,
                            "observed_mono_ns": 0,
                            "tracks": {
                                track: {
                                    "epoch_id": epoch,
                                    "state": "STOPPED",
                                    "reason": "UNCLEAN",
                                    "accepted_frames": 0,
                                    "dropped_frames": known.get((track, epoch)) or 0,
                                    "legacy_prefix_known": known.get((track, epoch)) is not None,
                                    "detail_complete": False,
                                }
                            },
                            "events": [],
                        },
                    )
                )
            if not rows and not unknown:
                self._resolve_capture_health_deferred(session_id)
                return {
                    "status": "LEGACY",
                    "code": None,
                    "has_unknown": bool(self.capture_health(session_id).get("has_unknown")),
                }
            repaired = False
            for status, snapshot in snapshots:
                if status != "OPEN":
                    continue
                snapshot["events"] = []
                for track, value in snapshot["tracks"].items():
                    identity = stable_id(
                        session_id,
                        snapshot["capture_run_id"],
                        track,
                        value["epoch_id"],
                        snapshot["checkpoint_seq"],
                        "UNKNOWN_TAIL",
                    )
                    snapshot["events"].append(
                        GapFact(
                            session_id,
                            snapshot["capture_run_id"],
                            track,
                            value["epoch_id"],
                            identity,
                            identity,
                            snapshot.get("event_ordinal", snapshot["checkpoint_seq"]) + 1,
                            "UNKNOWN_TAIL",
                            "RECOVERY",
                            snapshot["process_clock_id"],
                            kind="UNKNOWN_TAIL",
                            detail_complete=False,
                            observation_bounds=(snapshot["observed_mono_ns"], None),
                        ).to_dict()
                    )
                    value.update(
                        state="STOPPED",
                        reason="UNCLEAN",
                        detail_complete=False,
                        media_loss_unknown=True,
                    )
                snapshot["checkpoint_seq"] += 1
                self._store_health(
                    session_id,
                    snapshot,
                    expected_health_version=self._health_input(session_id)[1],
                    status="RECOVERED_UNCLEAN",
                )
                repaired = True
            self._resolve_capture_health_deferred(session_id)
            return {
                "status": "RECOVERED_UNCLEAN"
                if repaired or any(s == "RECOVERED_UNCLEAN" for s, _ in snapshots)
                else "CLOSED",
                "code": None,
                "has_unknown": bool(self.capture_health(session_id).get("has_unknown")),
            }
        except StateConflict as error:
            code = str(error)
            if code not in {
                "DELETE_PENDING",
                "DELETION_HISTORY_UNAVAILABLE",
                "HEALTH_RECOVERY_PENDING",
            }:
                code = "HEALTH_RECOVERY_PENDING"
            return {"status": "DEFERRED", "code": code, "has_unknown": True}
        except (ValueError, TypeError, KeyError, OSError, sqlite3.Error) as error:
            code = (
                str(error)
                if str(error)
                in {"HEALTH_VERSION_UNSUPPORTED", "HEALTH_UNREADABLE", _HISTORY_UNAVAILABLE}
                else "HEALTH_RECOVERY_PENDING"
                if isinstance(error, (OSError, sqlite3.Error))
                else "HEALTH_UNREADABLE"
            )
            return {"status": "DEFERRED", "code": code, "has_unknown": True}

    def capture_health_details(
        self,
        session_id: str,
        *,
        cursor: str | None = None,
        limit: int = 128,
        expected_health_version: int | None = None,
    ) -> dict[str, Any]:
        """Indexed, bounded keyset pages; no full-history sort under root_mutex."""
        integer(limit, minimum=1)
        if limit > 256:
            raise ValidationError("HEALTH_PAGE_LIMIT")
        if expected_health_version is not None:
            integer(expected_health_version)
        summary, version = self._health_input(session_id)
        if expected_health_version is not None and expected_health_version != version:
            raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
        phases = ("run", "track", "event")
        phase, key = "run", None
        if cursor is not None:
            if not isinstance(cursor, str):
                raise ValidationError("HEALTH_UNREADABLE")
            try:
                token = strict_json(cursor.encode(), limit=1024)
            except ValueError:
                raise ValidationError("HEALTH_UNREADABLE") from None
            if (
                set(token) != {"schema_version", "health_version", "phase", "key"}
                or type(token["schema_version"]) is not int
                or token["schema_version"] != 1
            ):
                raise ValidationError("HEALTH_UNREADABLE")
            integer(token["health_version"])
            if token["health_version"] != version:
                raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
            phase, key = token["phase"], token["key"]
            if not isinstance(phase, str) or phase not in phases:
                raise ValidationError("HEALTH_UNREADABLE")
            if key is not None:
                if not isinstance(key, list) or len(key) != (1 if phase == "run" else 3):
                    raise ValidationError("HEALTH_UNREADABLE")
                for n, item in enumerate(key):
                    if phase == "event" and n == 1:
                        integer(item)
                    else:
                        identifier(item)
        page_rows: list[tuple[str, tuple[Any, ...], str, tuple[Any, ...]]] = []
        next_position: tuple[str, list[Any] | None] | None = None
        for current_phase in phases[phases.index(phase) :]:
            lower = key if current_phase == phase and key is not None else None
            remaining = limit - len(page_rows)
            with self._sql_section(
                session_id,
                write=False,
                exclusive=False,
                epoch_write=False,
                purpose="capture_health_details",
                before_commit=None,
            ):
                if current_phase == "run":
                    fetched = self._db.execute(
                        "SELECT capture_run_id,payload,status,health_version,schema_version FROM capture_health_runs WHERE session_id=? AND capture_run_id>? ORDER BY capture_run_id LIMIT ?",
                        (session_id, lower[0] if lower else "", remaining + 1),
                    ).fetchall()
                    prepared = [(current_phase, (r[0],), r[1], tuple(r[2:])) for r in fetched]
                elif current_phase == "track":
                    fetched = self._db.execute(
                        "SELECT capture_run_id,track_id,epoch_id,payload FROM capture_health_tracks WHERE session_id=? AND (capture_run_id,track_id,epoch_id)>(?,?,?) ORDER BY capture_run_id,track_id,epoch_id LIMIT ?",
                        (session_id, *(lower or ("", "", "")), remaining + 1),
                    ).fetchall()
                    prepared = [(current_phase, tuple(r[:3]), r[3], ()) for r in fetched]
                else:
                    fetched = self._db.execute(
                        "SELECT capture_run_id,ordinal,event_id,payload,gap_id,kind,digest FROM capture_health_events WHERE session_id=? AND (capture_run_id,ordinal,event_id)>(?,?,?) ORDER BY capture_run_id,ordinal,event_id LIMIT ?",
                        (session_id, *(lower or ("", -1, "")), remaining + 1),
                    ).fetchall()
                    prepared = [(current_phase, tuple(r[:3]), r[3], tuple(r[4:])) for r in fetched]
            page_rows.extend(prepared[:remaining])
            if len(prepared) > remaining:
                next_position = current_phase, list(prepared[remaining - 1][1])
                break
            if len(page_rows) == limit:
                n = phases.index(current_phase) + 1
                next_position = (phases[n], None) if n < len(phases) else None
                break
        items = []
        for kind, identity, raw, metadata in page_rows:
            try:
                value = strict_json(
                    raw.encode(), limit=4096 if kind == "event" else 8 * 1024 * 1024
                )
                if kind == "event":
                    event = GapFact.from_dict(value)
                    if (
                        event.session_id != session_id
                        or identity != (event.capture_run_id, event.ordinal, event.event_id)
                        or metadata != (event.gap_id, event.kind, sha256(raw.encode()))
                    ):
                        raise ValidationError("HEALTH_UNREADABLE")
                    with self._sql_section(
                        session_id,
                        write=False,
                        exclusive=False,
                        epoch_write=False,
                        purpose="capture_health_details",
                        before_commit=None,
                    ):
                        parent = self._db.execute(
                            "SELECT 1 FROM capture_health_tracks WHERE session_id=? AND capture_run_id=? AND track_id=? AND epoch_id=?",
                            (session_id, event.capture_run_id, event.track_id, event.epoch_id),
                        ).fetchone()
                    if parent is None:
                        raise ValidationError("HEALTH_UNREADABLE")
                elif kind == "run":
                    validate_snapshot({**value, "events": []})
                    if (
                        metadata[0] not in {"OPEN", "CLOSED", "RECOVERED_UNCLEAN"}
                        or metadata[2] != 2
                        or value["session_id"] != session_id
                        or identity != (value["capture_run_id"],)
                    ):
                        raise ValidationError("HEALTH_UNREADABLE")
                else:
                    if value["session_id"] != session_id or identity != (
                        value["capture_run_id"],
                        value["track_id"],
                        value["epoch_id"],
                    ):
                        raise ValidationError("HEALTH_UNREADABLE")
                    validate_snapshot(
                        {
                            "schema_version": 2,
                            "session_id": value["session_id"],
                            "capture_run_id": value["capture_run_id"],
                            "process_clock_id": "validation",
                            "checkpoint_seq": 0,
                            "observed_mono_ns": 0,
                            "tracks": {
                                value["track_id"]: {
                                    k: v
                                    for k, v in value.items()
                                    if k not in {"session_id", "capture_run_id", "track_id"}
                                }
                            },
                            "events": [],
                        }
                    )
            except (ValueError, TypeError, KeyError):
                raise ValidationError("HEALTH_UNREADABLE") from None
            item = {"kind": kind, "value": value}
            if kind == "run":
                item.update(
                    status=metadata[0], health_version=metadata[1], schema_version=metadata[2]
                )
            items.append(item)
        if self._health_input(session_id)[1] != version:
            raise StateConflict("HEALTH_SNAPSHOT_CHANGED")
        next_cursor = (
            None
            if next_position is None
            else health_encoded(
                {
                    "schema_version": 1,
                    "health_version": version,
                    "phase": next_position[0],
                    "key": next_position[1],
                }
            )
        )
        return {
            "health_version": version,
            "rows": items,
            "next_cursor": next_cursor,
            "legacy_only": summary.get("health_schema_version") != 2,
        }

    def _manifest(self, session_id: str) -> dict[str, Any]:
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="_manifest",
            before_commit=None,
        ):
            session = self.get_session(session_id)
            rows = self._chunk_rows(session_id)
            row = self._db.execute(
                "SELECT generation FROM sessions WHERE session_id=?", (session_id,)
            ).fetchone()
            health = self.capture_health(session_id)
            generation = row[0]
        descriptors = self._decode_chunks(rows)
        for descriptor in descriptors:
            if verify_bundle(safe_path(self.root, descriptor.relative_path)) != descriptor:
                raise ValidationError("Catalog media changed")
        return {
            "schema_version": 1,
            "session_id": session_id,
            "state": session.state.value,
            "state_version": session.state_version,
            "generation": generation,
            "chunks": [descriptor.to_dict() for descriptor in descriptors],
            "chunk_count": len(descriptors),
            "frame_count": sum(descriptor.frame_count for descriptor in descriptors),
            "capture_health": health,
        }

    def write_manifest(self, session_id: str) -> dict[str, Any]:
        # A live writer may advance the catalog during projection. Keep deletion
        # from removing files, but never reject capture's chunk admission; the
        # generation comparison detects a stale projection instead.
        with self._session_operation(session_id, exclusive=False):
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="write_manifest",
                before_commit=None,
            ):
                self._check_version()
            manifest = self._manifest(session_id)
            path = safe_path(self.root, f"sessions/{session_id}/manifest.json")
            if path.exists():
                try:
                    existing_manifest = read_json(path, limit=8 * 1024 * 1024)
                except ValidationError:
                    quarantine = safe_path(self.root, f"sessions/{session_id}/quarantine")
                    mkdir(quarantine)
                    path.rename(quarantine / ("manifest-" + uuid.uuid4().hex + ".json"))
                else:
                    schema(existing_manifest)
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="write_manifest",
                before_commit=None,
            ):
                self._manifest_current(manifest)
            atomic_json(path, manifest)
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="write_manifest",
                before_commit=None,
            ):
                self._manifest_current(manifest)
                with self._transaction() as connection:
                    connection.execute(
                        "UPDATE sessions SET manifest_sync_pending=0 "
                        "WHERE session_id=? AND generation=?",
                        (session_id, manifest["generation"]),
                    )
            return manifest

    def finalize_session(
        self,
        session_id: str,
        *,
        capture_control: CaptureControlContext | None = None,
        history_binding: tuple[str, int] | None = None,
    ) -> dict[str, Any]:
        if history_binding is not None:
            self._require_finalization_binding(history_binding)
        with self._capture_scope(session_id, capture_control):
            if history_binding is None:
                return self._finalize_session(session_id)
            return self._finalize_session(session_id, history_binding=history_binding)

    def _require_finalization_binding(self, history_binding: tuple[str, int]) -> None:
        """A binding restricts seal entry; it never grants management or capture rights."""
        with self._mutex:
            if history_binding != (self._authority.instance, self._authority.epoch):
                raise ValidationError(_HISTORY_UNAVAILABLE)

    def _refresh_finalization_history(self) -> tuple[str, int] | None:
        """Revalidate a coherent receipt that expired or has less than the renewal margin
        left before continuing management work (DEF-FINALIZE-RECEIPT: every refresh point,
        so a window after it that is shorter than the margin never starts with a receipt
        shorter than itself)."""
        if getattr(self._capture_scopes, "current", None) is not None:
            return None
        with self._mutex:
            state = self._authority
            receipt = state.receipt
            if receipt is None or state.needs_fresh or receipt.instance != state.instance:
                return None
            try:
                now = state.clock()
            except (ValueError, OSError, OverflowError):
                return None
            elapsed = max(
                now.monotonic_ns - receipt.started.monotonic_ns + now.span_ns,
                now.utc_ns - receipt.started.utc_ns,
            )
            # Use the existing clock continuity comparison, only to classify the sample.
            # A newly published ordinary receipt still has its normal lifetime.
            renew = LIFETIME_NS - elapsed < MANAGEMENT_RENEW_MARGIN_NS
            if now.within(receipt.started, elapsed + 1):
                if not renew:
                    return None
            else:
                # DEF-HISTORY-CLOCK-STEP: only a small skew (both elapsed values non-negative,
                # |mono - wall| within the time-sync range) is renewed here, once.
                mono = now.monotonic_ns - receipt.started.monotonic_ns
                wall = now.utc_ns - receipt.started.utc_ns
                if mono < 0 or wall < 0 or abs(mono - wall) > MANAGEMENT_CLOCK_SKEW_RENEW_NS:
                    return None
            observed = state.instance, state.epoch

        def can_publish() -> bool:
            current = self._authority
            return (current.instance, current.epoch) == observed and not current.needs_fresh

        if self.verify_deletion_history(can_publish=can_publish)["status"] != "READY":
            raise ValidationError(_HISTORY_UNAVAILABLE)
        return observed

    def _finalize_session(
        self, session_id: str, *, history_binding: tuple[str, int] | None = None
    ) -> dict[str, Any]:
        if history_binding is not None:
            self._require_finalization_binding(history_binding)
        operation = (
            self._session_operation(session_id, admission="seal")
            if history_binding is None
            else self._session_operation(
                session_id, admission="seal", history_binding=history_binding
            )
        )
        with operation:
            with self._mutex:
                if self._is_live(session_id):
                    raise StateConflict("Writer has not drained")
            _, health_version = self._health_input(session_id)
            cursor = None
            while True:
                page = self.capture_health_details(
                    session_id, cursor=cursor, expected_health_version=health_version
                )
                cursor = page["next_cursor"]
                if cursor is None:
                    break
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_finalize_session",
                before_commit=None,
            ):
                if self._db.execute(
                    "SELECT 1 FROM capture_health_runs WHERE session_id=? AND status='OPEN' LIMIT 1",
                    (session_id,),
                ).fetchone():
                    raise StateConflict("HEALTH_RECOVERY_PENDING")
            manifest = self._manifest(session_id)
            encoded = canonical(manifest["chunks"]).decode("utf-8")
            observed = self._refresh_finalization_history()
            expected_commit = (manifest["generation"], manifest["state_version"])
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_finalize_session",
                before_commit=lambda: self._metadata_commit_guard(
                    session_id, history_binding, observed, expected_commit
                ),
            ):
                if history_binding is not None and history_binding != (
                    self._authority.instance,
                    self._authority.epoch,
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                if observed is not None and observed != (
                    self._authority.instance,
                    self._authority.epoch,
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                self._require_management_or_capture(session_id)
                self._manifest_current(manifest)
                if self._is_live(session_id):
                    raise StateConflict("SESSION_LIVE")
                with self._transaction() as connection:
                    session = self.get_session(session_id)
                    if session.state != SessionState.FINALIZED:
                        changed = transition_session(
                            session, SessionState.FINALIZED, session.state_version
                        )
                        expected_commit = (manifest["generation"] + 1, changed.state_version)
                        connection.execute(
                            "UPDATE sessions SET state=?,state_version=?,finalized_chunks=?,"
                            "generation=generation+1,manifest_sync_pending=1 WHERE session_id=?",
                            (changed.state.value, changed.state_version, encoded, session_id),
                        )
                        self._event(connection, session_id, "FINALIZED", changed.state_version)
            pending = False
            try:
                self.write_manifest(session_id)
            except (OSError, ValueError, sqlite3.Error):
                pending = True
            return {
                "state": SessionState.FINALIZED.value,
                "manifest_sync_pending": pending,
                "chunk_count": manifest["chunk_count"],
                "frame_count": manifest["frame_count"],
            }

    def _bundle_paths(self, session_id: str) -> Iterator[Path]:
        tracks = safe_path(self.root, f"sessions/{session_id}/tracks")
        if not tracks.exists():
            return
        for track in tracks.iterdir():
            check_path(track)
            identifier(track.name)
            if not track.is_dir():
                raise ValidationError("Invalid track directory")
            for epoch in track.iterdir():
                check_path(epoch)
                identifier(epoch.name)
                if not epoch.is_dir():
                    raise ValidationError("Invalid epoch directory")
                for bundle in epoch.iterdir():
                    check_path(bundle)
                    identifier(bundle.name)
                    yield bundle

    @staticmethod
    def _recovery_id(source: str, prefix: JournalPrefix) -> str:
        # Source ID plus verified content/metadata produces an idempotent new ID.
        return (
            "recovered-"
            + sha256(
                canonical({"source": source, "records": prefix.blocks, "sha256": prefix.sha256})
            )[:40]
        )

    def _staging_prefix(self, session_id: str, staging: Path) -> tuple[JournalPrefix, int]:
        """Read only: the verified prefix and the PCM bytes after it that are not adopted."""
        descriptor_path = staging / "descriptor.json"
        check_path(descriptor_path)
        if descriptor_path.exists():
            # STG-TORN-01: the staging descriptor carries no authority; the synced journal
            # does. A crash inside ChunkWriter._prepare leaves it empty or torn. The path
            # check, open_file's safety refusals and read errors stay refusals; only bytes
            # that do not parse (or are no object) are treated as no descriptor. Of a
            # parsed one, only an integer schema_version above the highest supported one
            # refuses (GS-P08 decisions-r4); 0 or below, bool and non-integers are malformed.
            with open_file(descriptor_path, "rb") as stream:
                raw = stream.read(MAX_JSON_BYTES + 1)
            try:
                version = strict_json(raw).get("schema_version")
            except ValidationError:
                version = None
            if type(version) is int and version > SCHEMA_VERSION:
                raise ValidationError("Unsupported schema version")
        prefix = scan_prefix(staging)
        if prefix.blocks[0]["metadata"]["session_id"] != session_id:
            raise ValidationError("Staging session identity mismatch")
        with open_file(staging / "audio.pcm", "rb") as stream:
            size = os.fstat(stream.fileno()).st_size
        return prefix, max(0, size - prefix.byte_count)

    def _salvage(self, session_id: str, staging: Path) -> tuple[ChunkDescriptor, bool, int]:
        prefix, tail = self._staging_prefix(session_id, staging)
        first = prefix.blocks[0]["metadata"]
        recovery_id = self._recovery_id(staging.name, prefix)
        target = safe_path(
            self.root,
            f"sessions/{session_id}/tracks/{first['track_id']}/{first['epoch_id']}/{recovery_id}",
        )
        if target.exists():
            existing = verify_bundle(target)
            if (existing.sha256, existing.byte_count) != (prefix.sha256, prefix.byte_count):
                raise ValidationError("Recovery identity conflict")
            return existing, prefix.complete, tail
        with open_file(staging / "audio.pcm", "rb") as source:
            initial = PCMBlock.from_metadata(first, source.read(prefix.blocks[0]["length"]))
            writer = ChunkWriter(self.root, initial, recovery_id)
            # A killed salvage attempt must not block retries or become a new
            # independent original staging source. Keep work outside that scan.
            writer.staging_path = safe_path(
                self.root, f"sessions/{session_id}/recovery-work/{uuid.uuid4().hex}"
            )
            try:
                # The claim prevents removal, but not a new deletion intent.
                # Use the common writer guard at every actual write/publish;
                # fsync/hash work still runs outside the capture root mutex.
                with self._sql_section(
                    session_id,
                    write=False,
                    exclusive=False,
                    epoch_write=False,
                    purpose="_salvage",
                    before_commit=None,
                ):
                    self._live(session_id)
                writer.append(initial)
                for record in prefix.blocks[1:]:
                    with self._sql_section(
                        session_id,
                        write=False,
                        exclusive=False,
                        epoch_write=False,
                        purpose="_salvage",
                        before_commit=None,
                    ):
                        self._live(session_id)
                    writer.append(
                        PCMBlock.from_metadata(record["metadata"], source.read(record["length"]))
                    )
                with self._sql_section(
                    session_id,
                    write=False,
                    exclusive=False,
                    epoch_write=False,
                    purpose="_salvage",
                    before_commit=None,
                ):
                    self._live(session_id)
                return writer.seal(), prefix.complete, tail
            finally:
                writer.abort()

    def _finalized_staging(
        self, session_id: str, staging: Path, known: dict[str, ChunkDescriptor]
    ) -> dict[str, Any]:
        """Classify staging kept after sealing without writing anything."""
        try:
            prefix, tail = self._staging_prefix(session_id, staging)
        except (ValueError, OSError):
            return _detail("staging", staging.name, "INVALID")
        recovery_id = self._recovery_id(staging.name, prefix)
        if recovery_id in known:
            status = "ALREADY_RECOVERED" if prefix.complete else "TAIL_NOT_ADOPTED"
            return _detail("staging", staging.name, status, recovery_id, prefix.frame_count, tail)
        return _detail(
            "staging", staging.name, "CANDIDATE_NOT_ADOPTED", None, prefix.frame_count, tail
        )

    def recover_session(
        self, session_id: str, *, capture_control: CaptureControlContext | None = None
    ) -> dict[str, Any]:
        with self._capture_scope(session_id, capture_control):
            return self._recover_session(session_id)

    def _recover_session(self, session_id: str) -> dict[str, Any]:
        with self._session_operation(session_id, admission="recover"):
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_recover_session",
                before_commit=lambda: self._require_management_or_capture(session_id),
            ):
                identifier(session_id)
                self._require_management_or_capture(session_id)
                if self._writer_intent(session_id):
                    return {
                        "session_id": session_id,
                        "adopted": 0,
                        "recovered": 0,
                        "quarantined": 0,
                        "warnings": ["DELETION_INTENT"],
                        "state": "DELETE_PENDING",
                        "previous_state": "DELETE_PENDING",
                        "details": [],
                        "verified_chunk_ids": [],
                    }
                if has_active_writer(self.root, session_id):
                    raise StateConflict("Live writer cannot be recovered")
                if self._is_live(session_id):
                    # An accepting recorder may be between chunk writers (G04-CE1).
                    raise StateConflict("SESSION_LIVE")
            self._require_inspection_safe(session_id)
            try:
                session = self.get_session(session_id)
                previous = session.state.value
            except KeyError:
                session_root = safe_path(self.root, f"sessions/{session_id}")
                if not session_root.is_dir():
                    raise
                session = self.create_session(session_id)
                previous = "DIRECTORY_ONLY"
            details: list[dict[str, Any]] = []
            result: dict[str, Any] = {
                "session_id": session_id,
                "adopted": 0,
                "recovered": 0,
                "quarantined": 0,
                "warnings": [],
                "state": session.state.value,
                "previous_state": previous,
                "details": details,
            }
            known = {descriptor.chunk_id: descriptor for descriptor in self.chunks(session_id)}
            discovered: set[str] = set()
            verified: set[str] = set()
            for path in self._bundle_paths(session_id):
                try:
                    descriptor = verify_bundle(path)
                    if descriptor.chunk_id in known:
                        if descriptor != known[descriptor.chunk_id]:
                            raise ValidationError("Catalog mismatch")
                        discovered.add(descriptor.chunk_id)
                        verified.add(descriptor.chunk_id)
                        continue
                    if session.state == SessionState.FINALIZED:
                        result["quarantined"] += 1
                        result["warnings"].append("FINALIZED_ORPHAN")
                        details.append(
                            _detail(
                                "bundle",
                                path.name,
                                "CANDIDATE_NOT_ADOPTED",
                                descriptor.chunk_id,
                                descriptor.frame_count,
                            )
                        )
                        continue
                    self.register_chunk(descriptor)
                    known[descriptor.chunk_id] = descriptor
                    discovered.add(descriptor.chunk_id)
                    verified.add(descriptor.chunk_id)
                    result["adopted"] += 1
                    details.append(
                        _detail(
                            "bundle",
                            path.name,
                            "ADOPTED",
                            descriptor.chunk_id,
                            descriptor.frame_count,
                        )
                    )
                except (_PublicationStalled, _AdmissionStalled):
                    raise  # S3-b: a closed stall code, never an invalid bundle
                except (ValueError, OSError):
                    result["quarantined"] += 1
                    result["warnings"].append("INVALID_BUNDLE")
                    details.append(_detail("bundle", path.name, "INVALID"))
            for chunk_id in set(known) - discovered:
                result["warnings"].append("MISSING_OR_INVALID_CATALOG_MEDIA:" + chunk_id)
            staging_root = safe_path(self.root, f"sessions/{session_id}/staging")
            if staging_root.exists():
                for path in sorted(staging_root.iterdir(), key=lambda item: item.name):
                    try:
                        check_path(path)
                        identifier(path.name)
                        if session.state == SessionState.FINALIZED:
                            result["quarantined"] += 1
                            result["warnings"].append("FINALIZED_STAGING")
                            details.append(self._finalized_staging(session_id, path, known))
                            continue
                        recovered, complete_prefix, tail = self._salvage(session_id, path)
                        if not complete_prefix:
                            result["warnings"].append("STAGING_TAIL_NOT_ADOPTED")
                        new = recovered.chunk_id not in known
                        if new:
                            self.register_chunk(recovered)
                            known[recovered.chunk_id] = recovered
                            result["recovered"] += 1
                        elif recovered != known[recovered.chunk_id]:
                            raise ValidationError("Catalog mismatch")
                        verified.add(recovered.chunk_id)
                        status = (
                            "TAIL_NOT_ADOPTED"
                            if not complete_prefix
                            else "RECOVERED"
                            if new
                            else "ALREADY_RECOVERED"
                        )
                        details.append(
                            _detail(
                                "staging",
                                path.name,
                                status,
                                recovered.chunk_id,
                                recovered.frame_count,
                                tail,
                            )
                        )
                    except (_PublicationStalled, _AdmissionStalled):
                        raise  # S3-b: a closed stall code, never an invalid staging
                    except (ValueError, OSError):
                        result["quarantined"] += 1
                        result["warnings"].append("INVALID_STAGING")
                        details.append(_detail("staging", _display_name(path.name), "INVALID"))
            if session.state in (SessionState.RECORDING, SessionState.FINALIZING):
                session = self.transition(
                    session_id, SessionState.INTERRUPTED, session.state_version
                )
            result["state"] = session.state.value
            result["verified_chunk_ids"] = sorted(verified)
            result["health_recovery"] = self._renewed_capture_health(session_id)
            try:
                self.write_manifest(session_id)
            except (OSError, ValueError, sqlite3.Error):
                result["warnings"].append("MANIFEST_SYNC_PENDING")
                with self._sql_section(
                    session_id,
                    write=True,
                    exclusive=True,
                    epoch_write=False,
                    purpose="_recover_session",
                    before_commit=None,
                ):
                    self._live(session_id)
                    with self._transaction() as connection:
                        connection.execute(
                            "UPDATE sessions SET manifest_sync_pending=1 WHERE session_id=?",
                            (session_id,),
                        )
            return result

    def _inventory_item(
        self, session_id: str, state: str, version: int | None, catalog: set[str]
    ) -> dict[str, Any]:
        staging_entries = uncatalogued = 0
        inspection_error = None
        # Counts only: nothing is verified, adopted or written here.
        try:
            base = safe_path(self.root, f"sessions/{session_id}")
            staging = safe_path(base, "staging")
            if staging.is_dir():
                for entry in staging.iterdir():
                    self._inspect_media_path(entry)
                    staging_entries += 1
            tracks = safe_path(base, "tracks")
            if tracks.is_dir():
                for track in tracks.iterdir():
                    check_path(track)
                    if not track.is_dir():
                        continue
                    for epoch in track.iterdir():
                        check_path(epoch)
                        if not epoch.is_dir():
                            continue
                        for bundle in epoch.iterdir():
                            self._inspect_media_path(bundle)
                            uncatalogued += int(bundle.name not in catalog)
        except ValidationError:
            inspection_error = "INSPECTION_UNSAFE"
        except OSError:
            inspection_error = "INSPECTION_UNAVAILABLE"
        return {
            "session_id": session_id,
            "state": state,
            "state_version": version,
            "live": False,
            "catalog_chunks": len(catalog),
            "staging_entries": staging_entries if inspection_error is None else None,
            "uncatalogued_bundles": uncatalogued if inspection_error is None else None,
            "inspection_error": inspection_error,
        }

    @staticmethod
    def _inspect_media_path(path: Path) -> None:
        check_path(path)
        if path.is_dir():
            for name in ("audio.pcm", "blocks.jsonl", "descriptor.json"):
                check_path(path / name)

    def _require_inspection_safe(self, session_id: str) -> None:
        entry = self._inventory_item(session_id, "", None, set())
        if entry["inspection_error"] is not None:
            raise StateConflict(entry["inspection_error"])

    def _inventory(self) -> tuple[list[dict[str, Any]], int]:
        with self._sql_section(
            None,
            write=False,
            exclusive=False,
            epoch_write=False,
            global_reconciliation="best_effort",
            purpose="_inventory",
            before_commit=None,
        ):
            deleted = self._deletion_intents()
            rows = self._db.execute(
                "SELECT session_id,state,state_version FROM sessions ORDER BY session_id"
            ).fetchall()
            snapshots: list[tuple[str, str, int, set[str], bool]] = []
            for session_id, state, version in rows:
                if (
                    session_id in deleted
                    or self._db_intent(session_id)
                    or SessionState(state) not in _UNFINISHED
                ):
                    continue
                catalog = {
                    row[0]
                    for row in self._db.execute(
                        "SELECT chunk_id FROM chunks WHERE session_id=?", (session_id,)
                    )
                }
                snapshots.append((session_id, state, version, catalog, self._is_live(session_id)))
        items = []
        for sid, state, version, catalog, live in snapshots:
            item = self._inventory_item(sid, state, version, catalog)
            item["live"] = live
            items.append(item)
        skipped = 0
        known = {row[0] for row in rows}
        sessions = safe_path(self.root, "sessions")
        if sessions.is_dir():
            for path in sorted(sessions.iterdir(), key=lambda item: item.name):
                if path.name in known or path.name in deleted:
                    continue
                try:
                    check_path(path)
                    identifier(path.name)
                    if not path.is_dir():
                        raise ValidationError("Not a session directory")
                except (ValueError, OSError):
                    skipped += 1
                    continue
                items.append(self._inventory_item(path.name, "DIRECTORY_ONLY", None, set()))
        return items, skipped

    def unfinished_inventory(self) -> tuple[list[dict[str, Any]], dict[str, int]]:
        """One read-only observation, not an admission token for later actions."""
        items, skipped = self._inventory()
        return items, {"skipped_entries": skipped}

    def unfinished_sessions(self) -> list[dict[str, Any]]:
        """Read-only inventory of sessions a user may need to finalize.

        FINALIZED sessions and deletion intents (DELETE_PENDING, tombstones) are excluded;
        listing pending deletions belongs to a later unit. A session directory without a
        catalog row is reported as DIRECTORY_ONLY and no row is created for it.
        """
        return self._inventory()[0]

    def inventory_warnings(self) -> dict[str, int]:
        """Entries under sessions/ that cannot be a session directory and were not listed."""
        return {"skipped_entries": self._inventory()[1]}

    def finalize_unfinished(
        self, session_id: str, *, expected_version: int | None = None
    ) -> dict[str, Any]:
        """Recover, then seal an unfinished session; idempotent for FINALIZED.

        Refusals change nothing: DELETE_PENDING (deletion intent), SESSION_LIVE (an
        in-process writer or owner), KeyError (no row and no directory) and
        STALE_SESSION_VERSION (expected_version differs before recovery).
        """
        with self._session_operation(
            session_id, admission="finalize", expected_version=expected_version
        ):
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="finalize_unfinished",
                before_commit=lambda: self._require_management_or_capture(session_id),
            ):
                identifier(session_id)
                if expected_version is not None:
                    integer(expected_version)
                self._require_management_or_capture(session_id)
                if self._writer_intent(session_id):
                    raise StateConflict("DELETE_PENDING")
                if self._is_live(session_id):
                    raise StateConflict("SESSION_LIVE")
            self._require_inspection_safe(session_id)
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="finalize_unfinished",
                before_commit=None,
            ):
                row = self._db.execute(
                    "SELECT state,state_version FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()
            if row is None:
                if not safe_path(self.root, f"sessions/{session_id}").is_dir():
                    raise KeyError(session_id)
                previous_state, previous_version = "DIRECTORY_ONLY", None
            else:
                previous_state, previous_version = row[0], row[1]
            if previous_state == SessionState.FINALIZED.value:
                recovery = self.recover_session(session_id)
                with self._sql_section(
                    session_id,
                    write=True,
                    exclusive=False,
                    epoch_write=False,
                    purpose="finalize_unfinished",
                    before_commit=None,
                ):
                    self._live(session_id)
                    sealed_row = self._db.execute(
                        "SELECT finalized_chunks,manifest_sync_pending FROM sessions "
                        "WHERE session_id=?",
                        (session_id,),
                    ).fetchone()
                # Report the sealed list itself; a missing file is a recovery warning.
                sealed_list = json.loads(sealed_row[0] or "[]")
                return {
                    "session_id": session_id,
                    "state": SessionState.FINALIZED.value,
                    "already_finalized": True,
                    "finalized": recovery.get("health_recovery", {}).get("status") != "DEFERRED",
                    "previous_state": previous_state,
                    "recovery": recovery,
                    "chunk_count": len(sealed_list),
                    "frame_count": sum(int(item["frame_count"]) for item in sealed_list),
                    "manifest_sync_pending": bool(sealed_row[1]),
                }
            if expected_version is not None and expected_version != previous_version:
                raise StateConflict("STALE_SESSION_VERSION")
            recovery = self.recover_session(session_id)
            if recovery.get("health_recovery", {}).get("status") == "DEFERRED":
                return {
                    "session_id": session_id,
                    "state": self.get_session(session_id).state.value,
                    "finalized": False,
                    "health_recovery": recovery["health_recovery"],
                    "recovery": recovery,
                    "previous_state": previous_state,
                }
            observed = self._refresh_finalization_history()
            with self._sql_section(
                session_id,
                write=True,
                exclusive=False,
                epoch_write=False,
                purpose="finalize_unfinished",
                before_commit=None,
            ):
                if observed is not None and observed != (
                    self._authority.instance,
                    self._authority.epoch,
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                session = self.get_session(session_id)
                if session.state != SessionState.FINALIZING:
                    self.transition(session_id, SessionState.FINALIZING, session.state_version)
            if observed is None:
                sealed = self.finalize_session(session_id)
            else:
                sealed = self.finalize_session(session_id, history_binding=observed)
            return {
                "session_id": session_id,
                "state": SessionState.FINALIZED.value,
                "already_finalized": False,
                "previous_state": previous_state,
                "recovery": recovery,
                "chunk_count": sealed["chunk_count"],
                "frame_count": sealed["frame_count"],
                "manifest_sync_pending": sealed["manifest_sync_pending"],
            }

    def delete_session(self, session_id: str) -> dict[str, Any]:
        """Record a durable intent first, then remove media when no owner remains.

        Returns DELETED_LOCAL, DELETE_PENDING (with reason) or NOT_FOUND. An
        existing intent keeps its generation; a completed tombstone is never
        demoted. Storage exceptions propagate as before.
        """
        return self._progress_deletion(
            session_id, expected_generation=None, create=True, strict=False
        )

    def retry_deletion(self, session_id: str, *, expected_generation: int) -> dict[str, Any]:
        """Retry an existing intent only; never turn an unknown ID into a new deletion.

        NOT_PENDING when no intent exists. StateConflict STALE_DELETE_GENERATION
        (expected_generation differs) or DELETE_HISTORY_CONFLICT, and
        ValidationError DELETION_HISTORY_UNAVAILABLE / DELETION_METADATA_PENDING,
        change no media and report no completion.
        """
        identifier(session_id)
        integer(expected_generation, minimum=1)
        return self._progress_deletion(
            session_id, expected_generation=expected_generation, create=False, strict=True
        )

    def deletion_generation(self, session_id: str) -> int | None:
        """Read only: the current deletion-intent generation (pending or completed)."""
        identifier(session_id)
        with self._sql_section(
            session_id,
            write=False,
            exclusive=False,
            epoch_write=False,
            purpose="deletion_generation",
            before_commit=self._require_history,
        ):
            self._require_history()
            current, published = self._deletion_record(session_id)
            return max(current[0] if current else 0, published or 0) or None

    def _deletion_record(self, session_id: str) -> tuple[tuple[int, str] | None, int | None]:
        """One exact DB key and pinned journal floor; root mutex held."""
        known = self._authority.known(session_id)
        row = self._db.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        current = (row[0], row[1]) if row is not None else None
        if current is not None:
            integer(current[0], minimum=1)
            if current[1] not in _DELETION_STATUSES:
                raise ValidationError(_HISTORY_UNAVAILABLE)
        if known is not None and known.db_generation is not None:
            if (
                current is None
                or current[0] < known.db_generation
                or (known.db_status == "DELETED_LOCAL" and current[1] != "DELETED_LOCAL")
            ):
                self._authority.invalidate()
                raise ValidationError(_HISTORY_UNAVAILABLE)
        return current, known.journal_generation if known is not None else None

    def pending_deletions(self) -> list[dict[str, Any]]:
        """Read-only inventory of durable deletion intents requiring completion or repair.

        DB rows, journal and catalog generations are one observation under root_mutex;
        in-process owner/reader flags are read in short bounded batches and folder
        presence outside the mutex. Nothing is repaired, removed or ACKed. History
        corruption raises ValidationError and a newer catalog generation raises
        StateConflict DELETE_HISTORY_CONFLICT; neither becomes an empty list.
        """
        observed: list[dict[str, Any]] = []
        after = ""
        while True:
            with self._sql_section(
                None,
                write=False,
                exclusive=False,
                epoch_write=False,
                global_reconciliation="best_effort",
                purpose="pending_deletions",
                before_commit=self._require_history,
            ):
                self._check_version()
                if self._history_conflict:
                    raise StateConflict("DELETE_HISTORY_CONFLICT")
                self._require_history()
                identities = [
                    row[0]
                    for row in self._db.execute(
                        "SELECT session_id FROM storage_pending_deletions "
                        "WHERE session_id>? ORDER BY session_id LIMIT 128",
                        (after,),
                    )
                ]
                for session_id in identities:
                    current, published = self._deletion_record(session_id)
                    row = self._db.execute(
                        "SELECT generation FROM sessions WHERE session_id=?", (session_id,)
                    ).fetchone()
                    generation = max(current[0] if current else 0, published or 0)
                    if generation == 0:
                        raise ValidationError(_HISTORY_UNAVAILABLE)
                    if row is not None and row[0] > generation:
                        raise StateConflict("DELETE_HISTORY_CONFLICT")
                    observed.append(
                        {
                            "session_id": session_id,
                            "generation": generation,
                            "current": current,
                            "published": published,
                            "session_generation": row[0] if row else None,
                        }
                    )
            if len(identities) < 128:
                break
            after = identities[-1]
        for start in range(0, len(observed), 64):
            with self._sql_section(
                None,
                write=False,
                exclusive=False,
                epoch_write=False,
                global_reconciliation="best_effort",
                purpose="pending_deletions",
                before_commit=None,
            ):
                connection = self._db
                for entry in observed[start : start + 64]:
                    session_id = entry["session_id"]
                    entry["live"] = self._is_live(session_id)
                    entry["active"] = has_active_writer(self.root, session_id) or self._active_jobs(
                        session_id, connection
                    )
                    entry["claimed"] = session_id in self._claims
        items = []
        for entry in observed:
            session_id, generation = entry["session_id"], entry["generation"]
            current, published = entry["current"], entry["published"]
            media = self._media_present(session_id)
            session_present = entry["session_generation"] is not None
            if (
                current == (generation, "DELETED_LOCAL")
                and published == generation
                and not session_present
                and not media
            ):
                continue  # a completed tombstone is history, not pending work
            journal_repair = published != generation
            repair = (
                journal_repair
                or current is None
                or current[0] != generation
                or (session_present and entry["session_generation"] != generation)
            )
            if entry["live"]:
                reason = "SESSION_LIVE"
            elif entry["active"]:
                reason = "ACTIVE_READER_OR_WRITER"
            elif entry["claimed"]:
                reason = "SESSION_OPERATION_IN_PROGRESS"
            elif journal_repair:
                reason = "JOURNAL_REPAIR_REQUIRED"
            elif not media:
                reason = "CATALOG_CLEANUP_REQUIRED"
            else:
                reason = "RETRY_REQUIRED"  # an earlier removal error is not persisted
            sources = tuple(
                name for name, value in (("db", current), ("journal", published)) if value
            )
            items.append(
                {
                    "session_id": session_id,
                    "generation": generation,
                    "state": "DELETE_PENDING",
                    "deleted": False,
                    "db_status": current[1] if current else None,
                    "intent_sources": sources,
                    "session_present": session_present,
                    "media_present": media,
                    "live": entry["live"],
                    "active_reader_or_writer": entry["active"],
                    "reason": reason,
                    "repair_required": repair,
                }
            )
        return items

    def _media_present(self, session_id: str) -> bool:
        """Folder presence only. An uninspectable path is never reported as absent."""
        try:
            return safe_path(self.root, f"sessions/{session_id}").exists()
        except (ValueError, OSError):
            return True

    def _deletion_blocker(self, session_id: str, *, claimed: bool = False) -> str | None:
        """Root mutex held. Never stops a source or fabricates a reader ACK.

        claimed=True means the caller holds this session's claim itself.
        """
        if self._is_live(session_id):
            return "SESSION_LIVE"
        if self._active_jobs(session_id):
            return "ACTIVE_READER_OR_WRITER"
        if not claimed and session_id in self._claims:
            return "SESSION_OPERATION_IN_PROGRESS"
        return None

    @staticmethod
    def _intent_value(session_id: str, generation: int) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "session_id": session_id,
            "generation": generation,
            "state": "DELETE_REQUESTED",
        }

    def _stage_root_stamp(self) -> tuple[int, int, int]:
        status = os.stat(self.root)
        return status.st_dev, status.st_ino, status.st_mtime_ns

    def _staging_pending_ack(self, name: str) -> bool:
        """G09a a-2b1 C2-S S10 (seal addendum r9 R9-1): RAM only, no lock and no I/O. The
        same condition as the "ownership pending" case of _inspect_staged_intents: this
        instance registered the exact nonce, its lifetime is live and no identity is recorded.
        """
        match = staged_name(name)
        if match is None or match.group(1) is None:
            return False
        registered = self._staged_files.get(self.root / name)
        return (
            registered is not None
            and registered[0] == self._authority.instance
            and registered[1] == match.group(1)
            and registered[2] in self._staged_lifetimes
            and registered[3] is None
        )

    def _inspect_staged_intents(self) -> tuple[tuple[int, int, int], int]:
        """Control lane only: preserve/quarantine incomplete protocol files in place.

        A verified provisional body can add a negative self fence, never positive
        authority. No cleanup, adoption or journal enumeration happens here.
        """
        with self._mutex:
            active, epoch = dict(self._staged_files), self._stage_epoch
            lifetimes = frozenset(self._staged_lifetimes)
        stamp = self._stage_root_stamp()
        incomplete = False
        for path in self.root.iterdir():
            match = staged_name(path.name)  # the shared canonical/staged rule (G09a a-2a)
            if match is None:
                continue
            registered = active.get(path)
            if (
                registered is not None
                and registered[0] == self._authority.instance
                and registered[1] == match.group(1)
                and registered[2] in lifetimes
            ):
                if registered[3] is None:
                    raise OSError("Deletion staging ownership pending")
                check_path(path)
                state = path.stat()
                if (state.st_dev, state.st_ino) == registered[3]:
                    continue
            incomplete = True
            try:
                value = read_json(path)
                schema(value)
                sid = identifier(value.get("session_id"))
                generation = integer(value.get("generation"), minimum=1)
                if value.get("state") != "DELETE_REQUESTED":
                    continue
            except (ValueError, OSError):
                continue  # unknown target; do not invent an identity or remove bytes
            with self._mutex:
                if generation > self._reserved_intents.get(sid, 0):
                    self._reserved_intents[sid] = generation
                    self._history_version += 1
        if incomplete:
            raise ValidationError("Incomplete deletion history")
        if stamp != self._stage_root_stamp():
            raise OSError("Deletion staging observation changed")
        with self._mutex:
            if epoch != self._stage_epoch:
                raise OSError("Deletion staging ownership changed")
        return stamp, epoch

    def _prepare_intent(self, staged: Path, temporary: Path, value: dict[str, Any]) -> None:
        """Owned atomic write with a known nonce; fsync and cleanup stay off root."""
        opened = False
        identity: tuple[int, int] | None = None
        try:
            with open_file(temporary, "xb") as stream:
                opened = True
                state = os.fstat(stream.fileno())
                identity = state.st_dev, state.st_ino
                with self._mutex:
                    registration = self._staged_files[temporary]
                    self._staged_files[temporary] = (
                        *registration[:3],
                        (state.st_dev, state.st_ino),
                    )
                    self._stage_epoch += 1
                _safe_io.write_all(stream, canonical(value) + b"\n")
                _safe_io.sync(stream)
            check_path(staged)
            if staged.exists():
                raise FileExistsError("Deletion stage already exists")
            os.replace(temporary, staged)
            with self._mutex:
                self._staged_files[staged] = self._staged_files[temporary]
                del self._staged_files[temporary]
                self._stage_epoch += 1
        finally:
            # This call still owns the exact xb file and registration. A killed
            # actor does not execute this; later inspectors never clean its orphan.
            if opened and temporary.exists():
                check_path(temporary)
                state = temporary.stat()
                if identity == (state.st_dev, state.st_ino):
                    temporary.unlink()

    def _publish_intent(
        self, session_id: str, generation: int, *, prepared_path: Path | None = None
    ) -> None:
        """Root held: publish one exact key, never copy the full authority map.

        Public deletion stages and fsyncs first, outside root. The optional direct
        form remains the low-level format-1 fault-injection seam used by existing
        storage tests; public deletion never performs that form under root.
        """
        self._history_version += 1
        try:
            stamp = self._journal_stamp()
        except (ValueError, OSError):
            stamp = None
        current = (
            stamp is not None and self._intent_stamp == stamp and self._intent_journal is not None
        )
        if stamp is None:
            self._authority.invalidate()
        else:
            self._observe_history_stamp(stamp)
        self._intent_failure = None
        self._observation_epoch += 1
        self._published_observation = self._observation_epoch
        intent = self._intent_value(session_id, generation)
        target = safe_path(self.root, f"deletion-journal/{session_id}.json")
        try:
            if prepared_path is None:
                atomic_json(target, intent)
            else:
                check_path(prepared_path)
                check_path(target)
                os.replace(prepared_path, target)
        except BaseException:
            self._intent_stamp = None
            self._authority.invalidate()
            raise
        self._authority.trusted_delta(
            session_id, HistoryEntry(generation, _history_digest(canonical(intent)).hexdigest())
        )
        self._authority_stamp = self._journal_stamp()
        self._authority_seen_stamp = self._authority_stamp
        if current and self._intent_journal is not None:
            self._intent_journal[session_id] = generation
            if not isinstance(self._intent_names, set):
                # Legacy test observations use frozen names; normal audits already
                # build this mutable capture-only name map outside root.
                self._intent_names = set(self._intent_names)
            self._intent_names.add(session_id + ".json")
            self._intent_stamp = self._authority_stamp
            self._intent_settled = False
        else:
            self._intent_stamp = None
        self._reserved_intents.pop(session_id, None)

    def _stage_intent(self, session_id: str, generation: int) -> None:
        """Caller owns this ID's publication lock; reserve before all media I/O."""
        nonce, token = uuid.uuid4().hex, object()
        staged = safe_path(self.root, ".deletion-stage-" + nonce + ".json")
        temporary = safe_path(self.root, ".deletion-atomic-" + nonce + ".json")
        with self._sql_section(
            session_id, write=True, exclusive=True, purpose="_stage_intent_reserve"
        ):
            self._history_version += 1
            self._reserved_intents[session_id] = generation
            registration = (self._authority.instance, nonce, token, None)
            self._staged_files[staged] = self._staged_files[temporary] = registration
            self._staged_lifetimes.add(token)
            self._stage_epoch += 1
        try:
            self._prepare_intent(staged, temporary, self._intent_value(session_id, generation))
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_stage_intent",
                before_commit=None,
            ):
                row = self._db.execute(
                    "SELECT generation FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()
                if row is not None and row[0] > generation:
                    raise StateConflict("DELETE_HISTORY_CONFLICT")
                self._publish_intent(session_id, generation, prepared_path=staged)
        finally:
            try:
                with self._mutex:
                    owned = self._staged_files.get(staged)
                if owned is not None and owned[2] is token and owned[3] is not None:
                    if staged.exists():
                        check_path(staged)
                        state = staged.stat()
                        if (state.st_dev, state.st_ino) == owned[3]:
                            staged.unlink()
            finally:
                with self._mutex:
                    for path in (staged, temporary):
                        owned = self._staged_files.get(path)
                        if owned is not None and owned[2] is token:
                            del self._staged_files[path]
                    self._staged_lifetimes.discard(token)
                    self._stage_epoch += 1

    def _deletion_complete(self, session_id: str, generation: int) -> bool:
        """Root mutex held: tombstone at generation, no catalog row and no folder."""
        current = self._db.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        if current is None or (current[0], current[1]) != (generation, "DELETED_LOCAL"):
            return False
        if self._db.execute("SELECT 1 FROM sessions WHERE session_id=?", (session_id,)).fetchone():
            return False
        return not self._media_present(session_id)

    def _journal_generation(self, session_id: str) -> int | None:
        path = safe_path(self.root, f"deletion-journal/{session_id}.json")
        if not path.exists():
            return None
        value = read_json(path)
        schema(value)
        if value.get("session_id") != session_id or value.get("state") != "DELETE_REQUESTED":
            raise ValidationError("Invalid deletion intent")
        return integer(value.get("generation"), minimum=1)

    @staticmethod
    def _pending_result(
        session_id: str, reason: str, generation: int, strict: bool
    ) -> dict[str, Any]:
        result: dict[str, Any] = {
            "session_id": session_id,
            "state": "DELETE_PENDING",
            "deleted": False,
            "reason": reason,
        }
        if strict:
            result["generation"] = generation
        return result

    @staticmethod
    def _completed_result(
        session_id: str, generation: int, already: bool, strict: bool
    ) -> dict[str, Any]:
        result: dict[str, Any] = {
            "session_id": session_id,
            "state": "DELETED_LOCAL",
            "deleted": True,
        }
        if strict:
            result.update(already_deleted=already, generation=generation)
        return result

    @staticmethod
    def _metadata_write(strict: bool, call: Callable[[], None]) -> None:
        """retry_deletion reports a failed record write as a closed, non-sensitive code."""
        try:
            call()
        except (OSError, sqlite3.Error):
            if not strict:
                raise  # delete_session keeps its historical storage exceptions
            raise ValidationError("DELETION_METADATA_PENDING") from None

    def _project_intent(self, session_id: str, generation: int) -> None:
        """Root mutex held: DB intent and catalog fence at g; a tombstone stays DELETED_LOCAL."""
        with self._transaction() as connection:
            connection.execute(
                "INSERT INTO deleted_sessions VALUES(?,?,'DELETE_PENDING') "
                "ON CONFLICT(session_id) DO UPDATE SET generation=excluded.generation",
                (session_id, generation),
            )
            connection.execute(
                "UPDATE sessions SET generation=? WHERE session_id=?", (generation, session_id)
            )
        state = self._db.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        assert state is not None
        self._authority.trusted_delta(
            session_id, HistoryEntry(db_generation=state[0], db_status=state[1])
        )

    def _project_intent_retry(self, session_id: str, generation: int) -> None:
        deadline = _registration_clock() + 5.0
        while True:
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_project_intent_retry",
                before_commit=None,
            ):
                connection = self._db
                timeout = connection.execute("PRAGMA busy_timeout").fetchone()[0]
                connection.execute("PRAGMA busy_timeout=0")
                try:
                    self._project_intent(session_id, generation)
                    return
                except sqlite3.OperationalError as error:
                    code = getattr(error, "sqlite_errorcode", None)
                    if (
                        type(code) is not int
                        or code & 0xFF not in (sqlite3.SQLITE_BUSY, sqlite3.SQLITE_LOCKED)
                        or _registration_clock() >= deadline
                    ):
                        raise
                finally:
                    # U2-OBS-1: the lane's own value (M/W 0), never a fixed 5000.
                    connection.execute(f"PRAGMA busy_timeout={timeout}")
            _registration_wait(0.01)

    def _progress_deletion(
        self,
        session_id: str,
        *,
        expected_generation: int | None,
        create: bool,
        strict: bool,
    ) -> dict[str, Any]:
        """Shared deletion progression for delete_session and retry_deletion.

        Root mutex is held only for history checks, intent records and the final
        catalog commit. Folder removal runs under the session claim alone, so
        another session's capture writer is never blocked by it.
        """
        identifier(session_id)
        with self._mutex:
            publication = self._intent_publication_locks.setdefault(session_id, threading.RLock())
        # Never wait for another intent writer or fsync while holding root.
        with publication:
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_progress_deletion",
                before_commit=self._require_history,
            ):
                self._check_version()
                if self._history_conflict == session_id:
                    raise StateConflict("DELETE_HISTORY_CONFLICT")
                self._require_history()
                current, published = self._deletion_record(session_id)
                row = self._db.execute(
                    "SELECT generation FROM sessions WHERE session_id=?", (session_id,)
                ).fetchone()
                if current is None and published is None:
                    if not create:
                        return {"session_id": session_id, "state": "NOT_PENDING", "deleted": False}
                    if row is None:
                        return {"session_id": session_id, "state": "NOT_FOUND", "deleted": False}
                    generation = integer(row[0] + 1, minimum=1)
                else:
                    generation = max(current[0] if current else 0, published or 0)
                    if row is not None and row[0] > generation:
                        raise StateConflict("DELETE_HISTORY_CONFLICT")
                    if expected_generation is not None and expected_generation != generation:
                        raise StateConflict("STALE_DELETE_GENERATION")
                    if (
                        current == (generation, "DELETED_LOCAL")
                        and published == generation
                        and row is None
                        and not self._media_present(session_id)
                    ):
                        return self._completed_result(session_id, generation, True, strict)
                needs_journal = published != generation
                needs_db = (
                    current is None
                    or current[0] != generation
                    or row is not None
                    and row[0] != generation
                )
            if needs_journal:
                self._metadata_write(strict, lambda: self._stage_intent(session_id, generation))
            if needs_db:
                self._metadata_write(
                    strict, lambda: self._project_intent_retry(session_id, generation)
                )
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_progress_deletion",
                before_commit=None,
            ):
                blocker = self._deletion_blocker(session_id)
                if blocker is not None:
                    return self._pending_result(session_id, blocker, generation, strict)
        stale = False
        with self._session_operation(session_id):
            with self._sql_section(
                session_id,
                write=True,
                exclusive=True,
                epoch_write=False,
                purpose="_progress_deletion",
                before_commit=None,
            ):
                # Recheck under the claim: another actor may have finished meanwhile.
                current = self._db.execute(
                    "SELECT generation FROM deleted_sessions WHERE session_id=?", (session_id,)
                ).fetchone()
                stale = current is None or current[0] != generation
                if not stale:
                    if self._deletion_complete(session_id, generation):
                        return self._completed_result(session_id, generation, True, strict)
                    blocker = self._deletion_blocker(session_id, claimed=True)
                    if blocker is not None:
                        return self._pending_result(session_id, blocker, generation, strict)
            if not stale:
                return self._remove_and_seal(session_id, generation, strict)
        # Raised after the claim so it is not reported as a plain DELETE_PENDING.
        raise StateConflict("STALE_DELETE_GENERATION")

    def _remove_and_seal(self, session_id: str, generation: int, strict: bool) -> dict[str, Any]:
        """Session claim held, root mutex not held: remove media, then commit the tombstone."""
        try:
            directory = safe_path(self.root, f"sessions/{session_id}")
            if directory.exists():
                remove_tree(directory)
        except (OSError, ValueError):
            # Partial removal stays partial; nothing is restored or reported complete.
            return self._pending_result(session_id, "MEDIA_REMOVAL_FAILED", generation, strict)
        try:
            published = self._journal_generation(session_id)
        except (ValueError, OSError):
            if strict:
                raise ValidationError(_HISTORY_UNAVAILABLE) from None
            raise
        with self._sql_section(
            session_id,
            write=True,
            exclusive=True,
            epoch_write=False,
            purpose="_remove_and_seal",
            before_commit=None,
        ):
            if published != generation:
                # Completion requires a valid minimal journal at g.
                return self._pending_result(
                    session_id, "JOURNAL_REPAIR_REQUIRED", generation, strict
                )
            if self._media_present(session_id):
                return self._pending_result(session_id, "RETRY_REQUIRED", generation, strict)

            def cleanup() -> None:
                with self._transaction() as connection:
                    connection.execute("DELETE FROM chunks WHERE session_id=?", (session_id,))
                    connection.execute(
                        "DELETE FROM storage_events WHERE session_id=?", (session_id,)
                    )
                    connection.execute("DELETE FROM sessions WHERE session_id=?", (session_id,))
                    connection.execute(
                        "UPDATE deleted_sessions SET status='DELETED_LOCAL',generation=? "
                        "WHERE session_id=?",
                        (generation, session_id),
                    )
                    connection.execute(
                        "DELETE FROM storage_pending_deletions WHERE session_id=?", (session_id,)
                    )

            self._metadata_write(strict, cleanup)
            self._authority.trusted_delta(
                session_id, HistoryEntry(db_generation=generation, db_status="DELETED_LOCAL")
            )
        return self._completed_result(session_id, generation, False, strict)

    def _active_jobs(
        self, session_id: str | None = None, connection: sqlite3.Connection | None = None
    ) -> bool:
        db = self._db if connection is None else connection  # caller holds root_mutex
        exists = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='jobs'"
        ).fetchone()
        if not exists:
            return False
        bindings = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='job_sessions'"
        ).fetchone()
        if bindings and session_id is not None:
            readers = db.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='job_local_readers'"
            ).fetchone()
            if readers:
                scope = "(job_sessions.session_id IS NULL OR job_sessions.session_id=?)"
                if (
                    db.execute(
                        "SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) "
                        "JOIN job_local_readers USING(job_id) WHERE job_local_readers.active=1 "
                        "AND " + scope + " LIMIT 1",
                        (session_id,),
                    ).fetchone()
                    is not None
                ):
                    return True
                return (
                    db.execute(
                        "SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) "
                        "LEFT JOIN job_local_readers USING(job_id) "
                        "WHERE jobs.state NOT IN ('SUCCEEDED','FAILED','CANCELLED') "
                        "AND " + scope + " AND (jobs.state!='BLOCKED' "
                        "OR job_sessions.session_id IS NULL OR job_local_readers.active IS NULL "
                        "OR job_local_readers.active!=0) LIMIT 1",
                        (session_id,),
                    ).fetchone()
                    is not None
                )
            # Unbound legacy work still fails closed. A known independent session
            # cannot keep this session's deletion pending forever.
            return (
                db.execute(
                    "SELECT 1 FROM jobs LEFT JOIN job_sessions USING(job_id) "
                    "WHERE jobs.state NOT IN ('SUCCEEDED','FAILED','CANCELLED') "
                    "AND (job_sessions.session_id IS NULL OR job_sessions.session_id=?) LIMIT 1",
                    (session_id,),
                ).fetchone()
                is not None
            )
        # Legacy stores cannot identify the source media of an active job.
        return (
            db.execute(
                "SELECT 1 FROM jobs WHERE state NOT IN ('SUCCEEDED','FAILED','CANCELLED') LIMIT 1"
            ).fetchone()
            is not None
        )

    def close(self) -> None:
        try:
            self._close_impl()
        except _sql._LaneError as error:
            self._raise_sql_failure(error)

    def _close_impl(self) -> None:
        with self._mutex:
            idle = self._connection is None and self._lock_file is None
            if not idle:
                if self._sql_owner is not None:
                    with self._sql_owner.coordinator._condition:
                        active = self._sql_owner.coordinator._active
                        if active is not None and active.thread == threading.get_ident():
                            raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
                self._sql_closing = True
        if idle:
            self._retire_resource()
            return
        owner = self._sql_owner
        # Native drain/close must finish successfully before authority or OS retirement.
        if owner is not None:
            owner.close()
        elif self._connection is not None:
            self._connection.close()
        unregister_intent_check(self.root, self._append_check)
        unregister_staging_view(self.root, self._staging_pending_ack)
        with self._mutex:
            retired = (self._intent_failure, self._intent_journal, self._journal_listing)
            self._authority.close()
            self._intent_failure = None
            self._intent_journal = None
            self._observation_epoch += 1
            self._published_observation = self._observation_epoch
            if self._job_authorities.get(self.db_path) is self:
                del self._job_authorities[self.db_path]
            self._connection = None
            stream = self._lock_file
        if stream is not None:
            stream.seek(0)
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(stream.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl

                fcntl.flock(stream.fileno(), fcntl.LOCK_UN)
            stream.close()
            with self._mutex:
                self._lock_file = None
        del retired
        self._retire_resource()

    def __enter__(self) -> Library:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        traceback: TracebackType | None,
    ) -> None:
        self.close()

    def _raise_sql_failure(self, error: _sql._LaneError, *, initializing: bool = False) -> NoReturn:
        if not _sql._known_failure(error):
            raise error
        if initializing:
            if error.args == ("DATABASE_VERSION_INVALID",):
                raise ValidationError("Unsupported library schema") from error
            raise ValidationError(_HISTORY_UNAVAILABLE) from error
        if (
            self._connection is None
            or self._sql_closing
            or error.args
            in {
                ("COORDINATOR_CLOSED",),
                ("DATABASE_OWNER_CLOSED",),
            }
        ):
            raise ValueError("Library is closed") from error
        if error.args == ("DATABASE_VERSION_INVALID",):
            raise ValidationError("Unsupported library schema") from error
        if error.args in {("DATABASE_REPLACED",), ("DATABASE_NOT_WAL",)}:
            raise ValidationError(_HISTORY_UNAVAILABLE) from error
        raise StateConflict("SESSION_OPERATION_IN_PROGRESS") from error

    def _sql_root_owned(self) -> bool:
        inspect = getattr(self._mutex, "_is_owned", None)
        return (
            bool(inspect()) if inspect is not None else bool(getattr(self._mutex, "owned", False))
        )

    def _sql_outside(self) -> None:
        if self._sql_root_owned():
            raise StateConflict("ROOT_SQL_REENTRY")

    def _health_bound(self) -> bool:
        """G-P08b r4: this thread's SQL bound is a health bound (its refusal is resolvable)."""
        bound: _SQLBound | None = getattr(self._sql_bounds, "current", None)
        return bound is not None and bound.kind == "health"

    def _defer_sql_bound(self) -> BaseException:
        state: _SQLBound | None = getattr(self._sql_bounds, "current", None)
        assert state is not None and not self._sql_root_owned()
        state.failed = True
        for token in state.frames:
            token[0] = False
        if state.kind == "register":
            return _sql._PermitExpired("PERMIT_EXPIRED")
        if state.kind == "read":
            return RetryWriteObservation("WRITE_OBSERVATION_CHANGED")
        return _HealthDeferred("HEALTH_WRITE_DEFERRED")

    @contextmanager
    def _sql_bound_scope(
        self,
        kind: str,
        deadline: float | None = None,
        *,
        capture: bool = False,
        root_wait: float = 0.0,
        root_budget: float = 0.0,
    ) -> Iterator[None]:
        previous = getattr(self._sql_bounds, "current", None)
        if previous is not None:
            yield
            return
        if self._sql_root_owned() or getattr(self._sql_current, "value", None) is not None:
            raise StateConflict("ROOT_SQL_REENTRY")
        state = _SQLBound(
            kind,
            deadline,
            [],
            capture=capture,
            admitted=_publication_clock(),
            root_wait=root_wait,
            root_budget=root_budget,
        )
        self._sql_bounds.current = state
        try:
            if kind == "health":
                # Reject an already busy RAM guard before opening a native lane;
                # every later guard is still independently try-only.
                with self._sql_root():
                    pass
            yield
            if state.failed:
                raise self._defer_sql_bound()
        finally:
            self._sql_bounds.current = previous
            assert not state.frames

    def _sql_commit_returned(self) -> bool:
        current = getattr(self._sql_current, "value", None)
        view = getattr(current, "view", None) if current is not None else None
        return bool(getattr(view, "commit_returned", False))

    def _acquire_publication_root(self, state: _SQLBound) -> None:
        """F2: the registration COMMIT returned; wait for root without its deadline.

        Bounded by a separate safety limit (lock-order audit: no root holder waits on
        what this sealer holds). Beyond it the call fails with a closed code and the
        section keeps its commit fence; it is never reported as an expired budget.
        """
        started = _publication_clock()
        while True:
            if self._mutex.acquire(timeout=_PUBLICATION_ROOT_SLICE):
                outcome = "acquired"
                break
            if _publication_clock() - started >= _PUBLICATION_ROOT_LIMIT:
                outcome = "stalled"
                break
        waited = _publication_clock() - started
        past = state.deadline is not None and _registration_clock() >= state.deadline
        self._publication_waits.append(
            {
                "kind": state.kind,
                "phase": "publication",
                "point": "root",
                "seconds": waited,
                "outcome": outcome,
                "past_deadline": past,
            }
        )
        if outcome == "stalled" or waited >= _PUBLICATION_WARN_SECONDS:
            _log.warning("REGISTRATION_PUBLICATION_WAIT outcome=%s seconds=%.3f", outcome, waited)
        if outcome == "stalled":
            state.failed = True
            for token in state.frames:
                token[0] = False
            raise _PublicationStalled("REGISTRATION_PUBLICATION_STALLED")

    @staticmethod
    def _admission_over(state: _SQLBound) -> bool:
        return _publication_clock() - state.admitted >= _ADMISSION_LIMIT

    def _admission_record(self, state: _SQLBound, point: str, started: float, outcome: str) -> None:
        """FIX-R24: ring/warning of one capture admission wait; a stall fails the bound."""
        waited = _publication_clock() - started
        if outcome == "stalled" or waited >= _ADMISSION_RECORD_SECONDS:
            past = state.deadline is not None and _registration_clock() >= state.deadline
            self._publication_waits.append(
                {
                    "kind": state.kind,
                    "phase": "admission",
                    "point": point,
                    "seconds": waited,
                    "outcome": outcome,
                    "past_deadline": past,
                }
            )
        if outcome == "stalled" or waited >= _PUBLICATION_WARN_SECONDS:
            _log.warning(
                "REGISTRATION_ADMISSION_WAIT point=%s outcome=%s seconds=%.3f",
                point,
                outcome,
                waited,
            )
        if outcome == "stalled":
            state.failed = True
            for token in state.frames:
                token[0] = False
            raise _AdmissionStalled("REGISTRATION_ADMISSION_STALLED")

    def _admission_wait(self, state: _SQLBound, point: str, take: Callable[..., bool]) -> None:
        """FIX-R24 (U2P-R-24): a capture registration waits for root or the gate dict
        lock before its COMMIT without the registration deadline (lock-order audit r24:
        no holder waits on what this sealer holds), in slices up to the admission limit.
        """
        started = _publication_clock()
        while True:
            left = _ADMISSION_LIMIT - (_publication_clock() - state.admitted)
            if left <= 0:
                outcome = "stalled"
                break
            if take(timeout=min(_PUBLICATION_ROOT_SLICE, left)):
                outcome = "acquired"
                break
        self._admission_record(state, point, started, outcome)

    def _admission_permit(
        self,
        state: _SQLBound,
        queue: _sql._WriteCoordinator,
        request: _sql._Request,
        since: float | None,
    ) -> float | None:
        """FIX-R24: capture D permit without expiry, bounded by the admission limit.

        Returns when this reservation's contention started (None: granted at once).
        """
        if queue.try_acquire(request):
            return since
        if since is None:
            since = _publication_clock()
        if not queue.acquire(request, give_up=lambda: self._admission_over(state)):
            self._admission_record(state, "D", since, "stalled")
        return since

    def _post_commit_point(self, state: _SQLBound) -> str | None:
        """DEF-TPOST-OBS: the order of this root acquisition after the current section's
        COMMIT returned ("commit" first, "restore" later; None otherwise).

        Counted before the non-blocking try, so an uncontended one counts too; a re-entry
        while this thread owns root is not a reacquisition. The count restarts with each
        section view (RV3-A1 (b)), so the first one after every COMMIT is "commit"."""
        if state.kind != "health" or self._sql_root_owned():
            return None
        current = getattr(self._sql_current, "value", None)
        view = getattr(current, "view", None) if current is not None else None
        if not getattr(view, "commit_returned", False):
            return None
        if view is not state.post_commit_view:
            state.post_commit_view = view
            state.post_commit_reacquires = 0
        state.post_commit_reacquires += 1
        return "commit" if state.post_commit_reacquires == 1 else "restore"

    def _acquire_post_commit_root(self, state: _SQLBound, point: str) -> None:
        """D-9 (i): after a health COMMIT returned, wait for root up to T_post in slices.

        Same shape as F2 (no root holder waits on what this bound holds: D, lanes). The
        COMMIT is durable; beyond T_post the bound defers and the section's commit fence
        stays (the only residual, I5 (a)). DEF-TPOST-OBS: a wait of at least
        _HEALTH_POST_RECORD_SECONDS or a stall is kept in the RAM ring (no id or path), and
        a stall warns once, inside the bound as F2 does."""
        started = _publication_clock()
        while True:
            left = _HEALTH_POST_COMMIT_LIMIT - (_publication_clock() - started)
            if left <= 0:
                outcome = "stalled"
                break
            if self._mutex.acquire(timeout=min(_HEALTH_POST_COMMIT_SLICE, left)):
                outcome = "acquired"
                break
        waited = _publication_clock() - started
        if outcome == "stalled" or waited >= _HEALTH_POST_RECORD_SECONDS:
            past = state.deadline is not None and _registration_clock() >= state.deadline
            self._publication_waits.append(
                {
                    "kind": state.kind,
                    "phase": "health_post_commit",
                    "point": point,
                    "seconds": waited,
                    "outcome": outcome,
                    "past_deadline": past,
                }
            )
        if outcome == "stalled":
            _log.warning(
                "HEALTH_POST_COMMIT_WAIT point=%s outcome=%s seconds=%.3f", point, outcome, waited
            )
            raise self._defer_sql_bound()

    def _acquire_sql_root(self, state: _SQLBound) -> None:
        if state.failed:
            raise self._defer_sql_bound()
        point = self._post_commit_point(state)
        if self._mutex.acquire(blocking=False):
            return
        # A failed non-blocking try means this thread does not own root (RLock), so this
        # is exactly the earlier "health bound and its COMMIT returned" condition.
        if point is not None:
            self._acquire_post_commit_root(state, point)
            return
        if state.kind == "health" and state.root_wait > 0:
            # W: a short wait per acquisition within the bound's cumulative budget.
            wait = min(state.root_wait, state.root_budget - state.root_waited)
            if wait > 0:
                started = _publication_clock()
                acquired = self._mutex.acquire(timeout=wait)
                state.root_waited += _publication_clock() - started
                if acquired:
                    return
            raise self._defer_sql_bound()
        if state.kind == "register" and self._sql_commit_returned():
            self._acquire_publication_root(state)
            return
        if state.kind == "register" and state.capture:
            self._admission_wait(state, "root", self._mutex.acquire)
            return
        if state.kind == "register":
            assert state.deadline is not None
            remaining = state.deadline - _registration_clock()
            if remaining > 0 and self._mutex.acquire(timeout=remaining):
                return
        raise self._defer_sql_bound()

    @contextmanager
    def _sql_root(self) -> Iterator[None]:
        state: _SQLBound | None = getattr(self._sql_bounds, "current", None)
        if state is None:
            with self._mutex:
                yield
            return
        self._acquire_sql_root(state)
        token = [True]
        state.frames.append(token)
        try:
            yield
        finally:
            assert state.frames.pop() is token
            if token[0]:
                self._mutex.release()

    @contextmanager
    def _without_root(self) -> Iterator[None]:
        state: _SQLBound | None = getattr(self._sql_bounds, "current", None)
        depth = 0
        while self._sql_root_owned():
            self._mutex.release()
            depth += 1
        primary: BaseException | None = None
        try:
            yield
        except BaseException as body_error:
            primary = body_error
            raise
        finally:
            if state is None:
                for _ in range(depth):
                    self._mutex.acquire()
            elif not state.failed and depth:
                try:
                    self._acquire_sql_root(state)
                    for _ in range(depth - 1):
                        assert self._mutex.acquire(blocking=False)
                except (
                    _HealthDeferred,
                    RetryWriteObservation,
                    _sql._PermitExpired,
                    _PublicationStalled,
                    _AdmissionStalled,
                ) as secondary:
                    if primary is None:
                        raise
                    _sql._notes(primary, [secondary])

    def _sql_call(self, operation: Callable[[], Any]) -> Any:
        bound = getattr(self._sql_bounds, "current", None)
        if bound is not None and bound.failed:
            raise self._defer_sql_bound()
        owned = self._sql_root_owned()
        before = self._authority.instance, self._authority.epoch
        publication_before = self._history_version, self._stage_epoch
        current = getattr(self._sql_current, "value", None)
        try:
            with self._without_root():
                result = operation()
        except _sql._LaneError as error:
            if not _sql._known_failure(error):
                raise
            if self._sql_closing:
                raise ValueError("Library is closed") from None
            if (
                isinstance(error, _sql._PermitExpired)
                and bound is not None
                and bound.kind == "register"
            ):
                # F1: an expired registration budget is the register boundary's to map
                # (SQLite BUSY, origin=permit), never a deletion-history failure.
                raise
            if error.args == ("DATABASE_VERSION_INVALID",):
                raise ValidationError("Unsupported library schema") from None
            raise ValidationError(_HISTORY_UNAVAILABLE) from error
        if self._sql_closing:
            raise ValueError("Library is closed")
        if owned and current is not None:
            changed = before != (self._authority.instance, self._authority.epoch)
            publication_changed = publication_before != (self._history_version, self._stage_epoch)
            if (current.guard_history and changed) or (
                current.purpose == "verify_deletion_history" and (changed or publication_changed)
            ):
                raise ValidationError(_HISTORY_UNAVAILABLE)
        return result

    def _sql_gate(self, session_id: str) -> _sql._RankGate:
        owner = self._sql_owner
        assert owner is not None
        state = getattr(self._sql_bounds, "current", None)
        if state is not None:
            if not self._sql_gates_lock.acquire(blocking=False):
                if state.kind == "register" and state.capture:
                    self._admission_wait(state, "gate", self._sql_gates_lock.acquire)
                else:
                    if state.kind != "register" or state.deadline is None:
                        raise self._defer_sql_bound()
                    remaining = state.deadline - _registration_clock()
                    if remaining <= 0 or not self._sql_gates_lock.acquire(timeout=remaining):
                        raise self._defer_sql_bound()
        else:
            self._sql_gates_lock.acquire()
        try:
            return self._sql_gates.setdefault(session_id, _sql._RankGate(owner.coordinator, "K"))
        finally:
            self._sql_gates_lock.release()

    @contextmanager
    def _sql_reservation(
        self,
        session_id: str | None,
        *,
        exclusive: bool = False,
        epoch_write: bool = False,
        supplied: _sql._Request | None = None,
        kind: _sql._Kind = "management",
        connection: bool = False,
        lane: _sql._Lane = "M",
    ) -> Iterator[tuple[_sql._Request, _sql._ConnectionLoan | None]]:
        try:
            with self._sql_reservation_impl(
                session_id,
                exclusive=exclusive,
                epoch_write=epoch_write,
                supplied=supplied,
                kind=kind,
                connection=connection,
                lane=lane,
            ) as value:
                yield value
        except _sql._PermitExpired as error:
            if supplied is not None and (
                supplied.deadline is not None or supplied.proof is not None
            ):
                raise  # Only register_chunk supplies these; its adapter owns BUSY.
            self._raise_sql_failure(error)
        except _sql._LaneError as error:
            self._raise_sql_failure(error)

    @contextmanager
    def _sql_reservation_impl(
        self,
        session_id: str | None,
        *,
        exclusive: bool = False,
        epoch_write: bool = False,
        supplied: _sql._Request | None = None,
        kind: _sql._Kind = "management",
        connection: bool = False,
        lane: _sql._Lane = "M",
    ) -> Iterator[tuple[_sql._Request, _sql._ConnectionLoan | None]]:
        self._sql_outside()
        owner = self._sql_owner
        if owner is None or self._sql_closing:
            raise ValueError("Library is closed")
        queue = owner.coordinator
        h, k = self._sql_h, self._sql_gate(session_id) if session_id is not None else None
        request = supplied if supplied is not None else queue.request(kind)
        bound = getattr(self._sql_bounds, "current", None)
        health_try = bound is not None and bound.kind == "health"
        admission = (
            bound if bound is not None and bound.kind == "register" and bound.capture else None
        )
        contended: float | None = None
        primary: BaseException | None = None
        try:
            try:
                while True:
                    if health_try:
                        if not queue.try_acquire(request):
                            raise self._defer_sql_bound()
                    elif admission is not None:
                        contended = self._admission_permit(admission, queue, request, contended)
                    else:
                        queue.acquire(request)
                    acquired: list[_sql._RankGate] = []
                    loan = None
                    try:
                        ready = h.try_acquire(request, exclusive=epoch_write)
                        if ready:
                            acquired.append(h)
                            ready = k is None or k.try_acquire(request, exclusive=exclusive)
                            if ready and k is not None:
                                acquired.append(k)
                        if ready and connection:
                            loan = owner.try_borrow(lane, request)
                            ready = loan is not None
                    except BaseException as admission_error:
                        # Connection-open/configuration failure precedes yield, but
                        # must return acquired lower leases and keep the real error.
                        for gate in reversed(acquired):
                            try:
                                gate.release(request)
                            except BaseException as secondary:
                                _sql._notes(admission_error, [secondary])
                        raise
                    if ready:
                        if admission is not None and contended is not None:
                            self._admission_record(admission, "D", contended, "acquired")
                            contended = None
                        yield_primary: BaseException | None = None
                        try:
                            yield request, loan
                        except BaseException as body_error:
                            yield_primary = body_error
                            raise
                        finally:
                            errors: list[BaseException] = []
                            if loan is not None:
                                try:
                                    loan.release(yield_primary)
                                except BaseException as secondary:
                                    errors.append(secondary)
                            for gate in reversed(acquired):
                                try:
                                    gate.release(request)
                                except BaseException as secondary:
                                    errors.append(secondary)
                            if errors:
                                if yield_primary is not None:
                                    _sql._notes(yield_primary, errors)
                                else:
                                    _sql._notes(errors[0], errors[1:])
                                    raise errors[0]
                        break
                    for gate in reversed(acquired):
                        gate.release(request)
                    if health_try:
                        raise self._defer_sql_bound()
                    queue.yield_permit(request)
                    if admission is not None:
                        if contended is None:
                            contended = _publication_clock()
                        if self._admission_over(admission):
                            self._admission_record(admission, "D", contended, "stalled")
                    _registration_wait(0.001)
            except _sql._PermitExpired:
                raise
            except _sql._LaneError as error:
                if not _sql._known_failure(error):
                    raise
                if self._sql_closing:
                    raise ValueError("Library is closed") from None
                if request.proof is not None:
                    if issued_descriptor(request.proof.capability, self.root) is None:
                        raise StateConflict("Sealed chunk released before registration") from None
                    raise StateConflict("SESSION_LIVE") from error
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS") from error
        except BaseException as body_error:
            primary = body_error
            raise
        finally:
            try:
                if supplied is None or request.committed:
                    if request.state in ("PENDING", "GRANTED"):
                        queue.finish(request)
                elif request.state == "GRANTED":
                    queue.yield_permit(request)
            except BaseException as secondary:
                if primary is None:
                    raise
                _sql._notes(primary, [secondary])

    @contextmanager
    def _sql_section(
        self,
        session_id: str | None = None,
        *,
        write: bool = False,
        exclusive: bool = False,
        epoch_write: bool = False,
        purpose: str = "read",
        before_commit: Callable[[], object] | None = None,
        supplied: _sql._Request | None = None,
        global_reconciliation: Literal["none", "best_effort"] = "none",
        query_only: bool = False,
    ) -> Iterator[None]:
        current = getattr(self._sql_current, "value", None)
        capture_scope = getattr(self._capture_scopes, "current", None)
        sql_capture = getattr(self._sql_capture, "value", None)
        if (
            # U2P-R-07: only a query-only read outside capture skips entry repair;
            # a capture-scoped read keeps the original single capture reconciliation.
            (not query_only or capture_scope is not None or sql_capture is not None)
            and current is None
            and getattr(self._sql_bounds, "current", None) is None
            and not self._sql_root_owned()
            and (
                self._sql_owner is None or getattr(self._sql_owner._local, "current", None) is None
            )
        ):
            # Public reads and management share the capture repair boundary.
            # A nested/try-only operation retains the original refusal instead of
            # starting R I/O while holding root, D or a transaction loan.
            deadline = _entry_clock() + 1.0
            if session_id is not None:
                self._reconcile_entry_target(
                    session_id,
                    deadline=deadline,
                    retry_contention=capture_scope is None and sql_capture is None,
                )
            elif global_reconciliation == "best_effort":
                self._reconcile_global_targets(deadline)
        if self._sql_owner is None:
            with self._sql_root():
                yield
            return
        if current is not None:
            if write and current.loan is None:
                raise StateConflict("SQL_WRITE_INSIDE_READ_CONTEXT")
            with self._sql_root():
                yield
            return
        owner = self._sql_owner
        loan = None
        with ExitStack() as stack:
            with self._without_root():
                if write or epoch_write:
                    _request, loan = stack.enter_context(
                        self._sql_reservation(
                            session_id,
                            exclusive=exclusive,
                            epoch_write=epoch_write,
                            supplied=supplied,
                            connection=True,
                            lane="W"
                            if purpose == "register_chunk"
                            or ("health" in purpose and "recover" not in purpose)
                            else "M",
                        )
                    )
            state = _SQLSectionState(session_id, purpose, loan)
            state.guard_history = purpose in {
                "_session_operation",
                "sessions_page",
                "_finalize_session",
                "_recover_session",
                "job_authority",
            }
            state.view = _sql._SQLAccess(
                owner,
                self._sql_call,
                loan=loan,
                before_commit=before_commit if before_commit is not None else lambda: None,
            )
            self._sql_current.value = state
            primary: BaseException | None = None
            try:
                with self._sql_root():
                    yield
            except BaseException as error:
                primary = error
                if session_id is not None and state.view.commit_attempted:
                    # Negative facts need no root admission. A failed reacquisition
                    # must not lose uncertainty, block cleanup, or grant authority.
                    self._sql_fenced.add(session_id)
                raise
            finally:
                self._sql_current.value = None
                # Propagate the real primary through cleanup, outside every root depth.
                if loan is not None:
                    with self._without_root():
                        stack.__exit__(
                            type(primary) if primary is not None else None,
                            primary,
                            primary.__traceback__ if primary is not None else None,
                        )

    def _metadata_commit_guard(
        self,
        session_id: str,
        binding: tuple[str, int] | None,
        observed: tuple[str, int] | None,
        expected_commit: tuple[int, int],
    ) -> None:
        for expected in (binding, observed):
            if expected is not None and expected != (
                self._authority.instance,
                self._authority.epoch,
            ):
                raise ValidationError(_HISTORY_UNAVAILABLE)
        self._require_management_or_capture(session_id)
        self._check_claim(session_id)
        self._live(session_id)
        row = self._db.execute(
            "SELECT generation,state_version FROM sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        if row is None or (row[0], row[1]) != expected_commit:
            raise StateConflict("STALE_SESSION_VERSION")
        # Native reads above run outside root. Recheck authority on return before
        # permitting COMMIT; the transaction's own transition grants no authority.
        for expected in (binding, observed):
            if expected is not None and expected != (
                self._authority.instance,
                self._authority.epoch,
            ):
                raise ValidationError(_HISTORY_UNAVAILABLE)
        self._require_management_or_capture(session_id)
        if self._is_live(session_id):
            raise StateConflict("SESSION_LIVE")

    def _sql_capture_valid(self, owner: object, run: object, capability: object) -> bool:
        binding = getattr(self._sql_capture, "value", None)
        if (
            binding is None
            or binding[0] is not owner
            or binding[2] is not capability
            or binding[3] != threading.get_ident()
            or getattr(owner, "_sealer", None) is not threading.current_thread()
        ):
            return False
        with self._sql_root():
            if self._sql_closing or self._connection is None:
                return False
            registered = self._capture_owners.get(id(owner))
            if (
                registered is None
                or registered[0] is not binding[1]
                or registered[1]() is not owner
            ):
                return False
            inspect = getattr(owner, "capture_control_state", None)
            state = inspect() if callable(inspect) else None
            if type(state) is not tuple or len(state) != 4 or state[0] != run:
                return False
            descriptor = issued_descriptor(capability, self.root)
            # This validator runs under root; the recorder's public epochs
            # property takes its gate. The registered sealer owns this run and
            # reads its stable raw epoch mapping without reversing that order.
            epochs = getattr(owner, "_epochs", {})
            return (
                descriptor is not None
                and descriptor.session_id == registered[2]
                and epochs.get(descriptor.track_id) == descriptor.epoch_id
                and self._live_owners.get(registered[2], {}).get(id(owner), lambda: None)() is owner
            )

    @contextmanager
    def _capture_registration(
        self, owner: object, registration: object, capability: SealedChunk
    ) -> Iterator[None]:
        """Stage-3 sealer caller binds its real run; this is not stopped-control authority."""
        previous = getattr(self._sql_capture, "value", None)
        self._sql_capture.value = (owner, registration, capability, threading.get_ident())
        try:
            yield
        finally:
            self._sql_capture.value = previous

    @staticmethod
    def _job_sql_request(db_path: Path, session_id: str) -> _sql._Request | None:
        scope = getattr(Library._job_scope, "current", None)
        if scope is not None and scope[:2] == (db_path.absolute(), session_id):
            request: _sql._Request = scope[3]
            return request
        owner = Library._job_authorities.get(db_path.absolute())
        lease = getattr(owner._authority_leases, "current", None) if owner is not None else None
        return lease[2] if lease is not None and lease[0] == session_id else None

    def _registration_commit_guard(
        self,
        candidate: ChunkDescriptor | SealedChunk,
        sealed: ChunkDescriptor | None,
        session_id: str,
    ) -> None:
        if sealed is not None and issued_descriptor(candidate, self.root) != sealed:
            raise StateConflict("Sealed chunk released before registration")
        if sealed is not None:
            if self._writer_intent(session_id):
                raise StateConflict("Session has a deletion intent")
        else:
            self._live(session_id)

    def _content_session_fence(self, connection: sqlite3.Connection, session_id: str) -> None:
        # Exactly the supplied transaction's facts; no second Library SQL connection.
        version = connection.execute("PRAGMA user_version").fetchone()[0]
        deleted = connection.execute(
            "SELECT generation,status FROM deleted_sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        session = connection.execute(
            "SELECT state,state_version FROM sessions WHERE session_id=?", (session_id,)
        ).fetchone()
        with self._mutex:
            if self._connection is None or self._sql_closing:
                raise ValueError("Library is closed")
            cut = self._history_observation_cut()
            try:
                if version not in self._format_versions or self._missing_deletion_history:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                if deleted is not None:
                    integer(deleted[0], minimum=1)
                    if deleted[1] not in _DELETION_STATUSES:
                        raise ValidationError(_HISTORY_UNAVAILABLE)
                intent = (
                    session_id in self._reserved_intents
                    or self._authority.known(session_id) is not None
                    or self._writer_target(session_id)
                    or deleted is not None
                )
            except (ValueError, OSError, sqlite3.Error):
                self._invalidate_same_history_observation(cut)
                raise ValidationError(_HISTORY_UNAVAILABLE) from None
            if intent:
                raise StateConflict("Session has a deletion intent")
            if session is None:
                raise KeyError(session_id)
            if session_id in self._sql_fenced:
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")

    @contextmanager
    def _audit_reader(self) -> Iterator[_sql._ConnectionLoan]:
        owner = self._sql_owner
        assert owner is not None
        try:
            with owner.borrow("R") as loan:
                yield loan
        except _sql._LaneError as error:
            if not _sql._known_failure(error):
                raise
            if error.args == ("DATABASE_VERSION_INVALID",):
                raise ValidationError(_HISTORY_UNAVAILABLE) from error
            raise

    def _reconcile_sql_target(
        self,
        session_id: str,
        *,
        control: CaptureControlContext | None = None,
        control_owner: _sql._DatabaseOwner | None = None,
        control_binding: tuple[str, int] | None = None,
        deadline: float | None = None,
        _contention: list[bool] | None = None,
    ) -> None:
        # A new explicit S operation or genuinely drained controller may reconcile;
        # neither turns the failed native operation into success.
        def check_authority() -> None:
            if control_owner is not None and (
                control_owner is not self._sql_owner
                or control_binding != (self._authority.instance, self._authority.epoch)
            ):
                raise ValidationError(_HISTORY_UNAVAILABLE)
            if control is None:
                self._require_management_or_capture(session_id)
            else:
                if control_owner is not self._sql_owner or control_binding != (
                    self._authority.instance,
                    self._authority.epoch,
                ):
                    raise ValidationError(_HISTORY_UNAVAILABLE)
                self._validate_capture_binding(session_id, control)

        with self._reconciliation_root(deadline, _contention=_contention):
            check_authority()
            owner = self._sql_owner
            if owner is None or self._connection is None or self._sql_closing:
                raise ValueError("Library is closed")
            observed = self._authority.instance, self._authority.epoch
            fence_stamp = self._sql_fenced.version(session_id)
            if (
                session_id in self._reserved_intents
                or self._authority.known(session_id) is not None
            ):
                return
        try:
            # A failed M COMMIT/rollback may have left that connection in a transaction.
            # A fresh R transaction observes only committed rows, with one snapshot for
            # the tuple and its terminal event. No D or root is held during this I/O.
            with owner.borrow("R") as loan, loan.transaction():
                deleted = loan.execute(
                    "SELECT generation,status FROM deleted_sessions WHERE session_id=?",
                    (session_id,),
                ).fetchone()
                row = loan.execute(
                    "SELECT state,state_version,generation,finalized_chunks FROM sessions WHERE session_id=?",
                    (session_id,),
                ).fetchone()
                events = None
                if row is not None and row[0] == SessionState.FINALIZED.value:
                    events = loan.execute(
                        "SELECT COUNT(*) FROM storage_events WHERE session_id=? AND kind='FINALIZED' AND state_version=?",
                        (session_id, row[1]),
                    ).fetchone()[0]
            owner.identity.check()
        except _sql._LaneError as error:
            self._raise_sql_failure(error)
        if control is not None and row is None:
            raise KeyError(session_id)
        if row is not None:
            state = SessionState(row[0])
            integer(row[1])
            integer(row[2])
            if state == SessionState.FINALIZED:
                try:
                    chunks = json.loads(row[3])
                    if not isinstance(chunks, list):
                        raise ValueError("immutable list")
                    for value in chunks:
                        if not isinstance(value, dict):
                            raise ValueError("immutable list descriptor")
                        ChunkDescriptor.from_dict(value)
                except (ValueError, TypeError, KeyError):
                    raise ValidationError(_HISTORY_UNAVAILABLE) from None
                if events != 1:
                    raise ValidationError(_HISTORY_UNAVAILABLE)
        with self._reconciliation_root(deadline, _contention=_contention):
            if self._connection is None or self._sql_closing:
                raise ValueError("Library is closed")
            if owner is not self._sql_owner or observed != (
                self._authority.instance,
                self._authority.epoch,
            ):
                raise ValidationError(_HISTORY_UNAVAILABLE)
            check_authority()
            if (
                session_id in self._reserved_intents
                or self._authority.known(session_id) is not None
                or deleted is not None
            ):
                return
            if deadline is not None and _entry_clock() >= deadline:
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")
            if not self._sql_fenced.discard_when(session_id, fence_stamp):
                raise StateConflict("SESSION_OPERATION_IN_PROGRESS")


@dataclass(frozen=True, slots=True, repr=False)
class _QueryOnlyCut:
    owner: _sql._DatabaseOwner
    instance: str
    epoch: int
    history_version: int
    stamps: tuple[tuple[str, int], ...]
    controllers: tuple[tuple[object, object, str], ...]


@dataclass(frozen=True, slots=True, repr=False)
class _QueryOnlyResult:
    session: Session | None = None
    descriptors: tuple[str, ...] = ()
    sessions: tuple[Session, ...] = ()
    next_cursor: str | None = None
    catalog_version: int | None = None


@dataclass
class _SQLSectionState:
    session_id: str | None
    purpose: str
    loan: _sql._ConnectionLoan | None
    guard_history: bool = False
    view: Any = None


class _HealthDeferred(StateConflict):
    """Private try-only signal, consumed by the recorder's conservative debt path."""


class _PublicationStalled(StateConflict):
    """A committed registration could not take root back within its safety limit."""


class _AdmissionStalled(StateConflict):
    """A capture registration could not be admitted before COMMIT within its limit."""


@dataclass
class _SQLBound:
    kind: str
    deadline: float | None
    frames: list[list[bool]]
    failed: bool = False
    capture: bool = False  # FIX-R24: a sealer's capture registration
    admitted: float = 0.0  # its entry on the admission clock
    root_wait: float = 0.0  # DEF-G15-R1 W: per root acquisition (health thread only)
    root_budget: float = 0.0  # its cumulative budget for this bound
    root_waited: float = 0.0
    # DEF-TPOST-OBS: root reacquisitions after the current section's COMMIT returned,
    # restarted for each section view (RV3-A1 (b)).
    post_commit_reacquires: int = 0
    post_commit_view: Any = None


class _TargetFences:
    """Only negative publication uses this short RAM lock; never SQL or root."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._values: dict[str, int] = {}
        self._serial = 0

    def __contains__(self, key: object) -> bool:
        with self._lock:
            return key in self._values

    def add(self, key: str) -> None:
        with self._lock:
            self._serial += 1
            self._values[key] = self._serial

    def version(self, key: str) -> int:
        with self._lock:
            return self._values.get(key, 0)

    def snapshot(self) -> tuple[str, ...]:
        with self._lock:
            return tuple(self._values)

    def discard_when(self, key: str, version: int) -> bool:
        with self._lock:
            if self._values.get(key, 0) != version:
                return False
            self._values.pop(key, None)
            return True


class _LooseSQLAccess:
    """Private compatibility reads materialize in R; never hand a cursor to root."""

    def __init__(self, library: Library) -> None:
        self.library = library

    def execute(self, sql: str, parameters: Any = ()) -> _sql._RowsCursor:
        head = sql.lstrip().upper()
        if head.startswith("PRAGMA BUSY_TIMEOUT"):
            # Connection-local diagnostics/settings belong to the original
            # native Library connection, not an ephemeral timeout=0 R handle.
            with self._native(lane="L") as connection:
                return _sql._SQLAccess.materialize(connection, sql, parameters)
        readonly = head.startswith(("SELECT", "EXPLAIN", "WITH")) or (
            head.startswith("PRAGMA") and "=" not in head
        )
        with self.library._sql_section(write=not readonly, purpose="compat"):
            if not readonly:
                self.library._capture_index_version += 1
                self.library._capture_index_stale = True
            result: _sql._RowsCursor = self.library._db.execute(sql, parameters)
            if not readonly and ("DELETED_SESSIONS" in head or "USER_VERSION" in head):
                # Management keeps its BASE journal/stamp authority; its own
                # transaction reads committed DB facts, including negatives.
                self.library._history_version += 1
            return result

    def executemany(self, sql: str, parameters: Any) -> _sql._RowsCursor:
        with self.library._sql_section(write=True, purpose="compat"):
            self.library._capture_index_version += 1
            self.library._capture_index_stale = True
            result: _sql._RowsCursor = self.library._db.executemany(sql, parameters)
            if "DELETED_SESSIONS" in sql.upper() or "USER_VERSION" in sql.upper():
                self.library._history_version += 1
            return result

    @contextmanager
    def _native(self, *, lane: _sql._Lane = "M") -> Iterator[sqlite3.Connection]:
        library = self.library
        with library._without_root():
            with library._sql_reservation(None, connection=True, lane=lane) as (_request, loan):
                assert loan is not None
                yield loan._check()

    @property
    def in_transaction(self) -> bool:
        owner = self.library._sql_owner
        if owner is None:
            raise ValueError("Library is closed")

        def read() -> bool:
            with owner.borrow("R") as loan:
                return loan.in_transaction

        return bool(self.library._sql_call(read))

    def commit(self) -> None:
        with self._native() as connection:
            connection.commit()

    def set_authorizer(self, callback: Any) -> None:
        with self._native() as connection:
            connection.set_authorizer(callback)

    def set_trace_callback(self, callback: Any) -> None:
        library = self.library
        owner = library._sql_owner
        if owner is None:
            raise ValueError("Library is closed")
        # Serialized installation/removal, as required by the existing observers.
        # Each real production lane delegates to SQLite, without replacing slots.
        with library._without_root():
            with library._sql_reservation(None) as (request, _unused):
                lanes: tuple[_sql._Lane, ...] = ("L", "M", "W")
                for lane in lanes:
                    with owner.borrow(lane, request) as loan:
                        loan.set_trace_callback(callback)
                owner.trace_callback = callback
