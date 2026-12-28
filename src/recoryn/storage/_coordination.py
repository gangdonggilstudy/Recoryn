"""Shared ordering for cooperating Library control and ChunkWriter threads."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import sys
import threading
import weakref
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from time import monotonic as _read_clock
from time import sleep as _read_wait
from typing import Any, TypeVar

from recoryn.domain import StateConflict, ValidationError
from recoryn.maintenance import _REASON_ATTRIBUTE, ControlReason, EffectKind

from ._library_db import _closing_cursor, _PermitExpired
from ._safe import check_path, safe_path

_guard = threading.Lock()
_roots: dict[Path, threading.RLock] = {}
# The open Library of this process answers "does this session have a deletion
# intent?" from its journal index (Library._writer_intent). Held weakly.
_intent_checks: dict[Path, weakref.WeakMethod[Callable[[str], bool | None]]] = {}
_intent_generations: dict[Path, weakref.WeakMethod[Callable[[], int | None]]] = {}
_intent_targets: dict[Path, weakref.WeakMethod[Callable[[str], bool | None]]] = {}
_target_cuts: dict[Path, weakref.WeakMethod[Callable[[str], object]]] = {}
_T = TypeVar("_T")
_local = threading.local()


class RetryWriteObservation(StateConflict):
    """Internal optimistic-read retry; never permission or a successful write."""


@contextmanager
def bounded_sealed_reads(deadline: float, clock: Callable[[], float]) -> Iterator[None]:
    previous = getattr(_local, "read_bound", None)
    _local.read_bound = deadline, clock
    try:
        yield
    finally:
        _local.read_bound = previous


def root_mutex(root: Path) -> threading.RLock:
    with _guard:
        return _roots.setdefault(root, threading.RLock())


def register_intent_check(
    root: Path,
    check: Callable[[str], bool | None],
    generation: Callable[[], int | None] | None = None,
    target: Callable[[str], bool | None] | None = None,
    target_cut: Callable[[str], object] | None = None,
) -> None:
    with _guard:
        _intent_checks[root] = weakref.WeakMethod(check)
        if generation is not None:
            _intent_generations[root] = weakref.WeakMethod(generation)
        else:
            _intent_generations.pop(root, None)
        if target is None:
            _intent_targets.pop(root, None)
        else:
            _intent_targets[root] = weakref.WeakMethod(target)
        if target_cut is None:
            _target_cuts.pop(root, None)
        else:
            _target_cuts[root] = weakref.WeakMethod(target_cut)


def unregister_intent_check(root: Path, check: Callable[[str], bool | None]) -> None:
    with _guard:
        reference = _intent_checks.get(root)
        if reference is not None and reference() == check:
            del _intent_checks[root]
            _intent_generations.pop(root, None)
            _intent_targets.pop(root, None)
            _target_cuts.pop(root, None)


# G09a a-2b1 C2-S (seal addendum r9 R9-1): a live Library's RAM view of its own exact,
# identity-pending deletion staging files, registered like the intent check (WeakMethod).
_staging_views: dict[Path, list[weakref.WeakMethod[Callable[[str], bool]]]] = {}


def register_staging_view(root: Path, view: Callable[[str], bool]) -> None:
    with _guard:
        views = [ref for ref in _staging_views.get(root, []) if ref() is not None]
        views.append(weakref.WeakMethod(view))
        _staging_views[root] = views


def unregister_staging_view(root: Path, view: Callable[[str], bool]) -> None:
    with _guard:
        views = [ref for ref in _staging_views.get(root, []) if ref() is not None and ref() != view]
        if views:
            _staging_views[root] = views
        else:
            _staging_views.pop(root, None)


def _staging_pending(root: Path, name: str) -> bool:
    """Whether a live Library of this process owns `name` as its exact, identity-pending
    staging file. The registry guard is never held while a view runs."""
    with _guard:
        views = [ref() for ref in _staging_views.get(root, [])]
    return any(view is not None and view(name) is True for view in views)


def write_generation(root: Path) -> tuple[object, int] | None:
    """Root held: identify the open Library and its in-process intent generation.

    This is only a continuation fence for the same append after its full check.
    Missing/closed/replaced owners fall back to a full durable authority check.
    """
    inherited = getattr(_local, "write", None)
    if inherited is not None and inherited.root == root and _target_mode(inherited.generation):
        return _target_generation(root, inherited.session_id)
    with _guard:
        reference = _intent_generations.get(root)
    generation = reference() if reference is not None else None
    value = generation() if generation is not None else None
    return (reference, value) if type(value) is int else None


def retry_sealed_read(operation: Callable[[], _T]) -> _T:
    """Retry only transient access/sharing errors of our just-written bundle.

    Callers hold no root/registry/capture lock. Integrity errors and other I/O
    errors propagate immediately; expiry preserves the original access exception.
    """
    bound = getattr(_local, "read_bound", None)
    deadline = _read_clock() + 1.0
    while True:
        try:
            return operation()
        except OSError as error:
            if not isinstance(error, PermissionError) and getattr(error, "winerror", None) not in (
                32,
                33,
            ):
                raise
            remaining = deadline - _read_clock()
            if bound is not None:
                remaining = min(remaining, bound[0] - bound[1]())
            if remaining <= 0:
                raise
        _read_wait(min(0.01, remaining))


def _provider(root: Path) -> Any:
    with _guard:
        return _intent_checks.get(root)


def _journal_stamp(root: Path) -> tuple[int, int, int] | None:
    journal = safe_path(root, "deletion-journal")
    if not journal.exists():
        return None
    check_path(journal)
    state = journal.stat()
    return state.st_dev, state.st_ino, state.st_mtime_ns


@contextmanager
def _readonly_connection(database: Path) -> Iterator[sqlite3.Connection]:
    connection = sqlite3.connect(
        database.as_uri() + "?mode=ro", uri=True, timeout=0, isolation_level=None
    )
    primary = None
    try:
        yield connection
    except BaseException as error:
        primary = error
        raise
    finally:
        errors = []
        try:
            if connection.in_transaction:
                connection.rollback()
        except BaseException as error:
            errors.append(error)
        try:
            connection.close()
        except BaseException as error:
            errors.append(error)
        if errors:
            if primary is None:
                primary = errors.pop(0)
                for secondary in errors:
                    primary.add_note(
                        "secondary readonly cleanup failure: " + type(secondary).__name__
                    )
                raise primary
            for secondary in errors:
                primary.add_note("secondary readonly cleanup failure: " + type(secondary).__name__)


def _durable_check(root: Path, session_id: str) -> None:
    """No root/gate/registry is held; use one actual readonly snapshot."""
    journal = safe_path(root, "deletion-journal")
    if journal.exists():
        check_path(journal)
        if any(path.name.startswith(".tmp-") for path in journal.iterdir()):
            raise ValidationError("Incomplete deletion intent")
        intent = safe_path(root, f"deletion-journal/{session_id}.json")
        if intent.exists():
            raise StateConflict("Writer session has a deletion intent")
    database = safe_path(root, "library.sqlite")
    if database.exists():
        try:
            with _readonly_connection(database) as connection:

                def one(sql: str, parameters: tuple[object, ...] = ()) -> Any:
                    with _closing_cursor(connection.execute(sql, parameters)) as cursor:
                        return cursor.fetchone()

                connection.execute("PRAGMA query_only=ON").close()
                connection.execute("PRAGMA foreign_keys=ON").close()
                connection.execute("BEGIN").close()
                version = one("PRAGMA user_version")
                if version is None or version[0] != 1:
                    raise ValidationError("Unsupported library schema")
                exists = one(
                    "SELECT 1 FROM sqlite_master WHERE type='table' AND name='deleted_sessions'"
                )
                if exists and one(
                    "SELECT generation FROM deleted_sessions WHERE session_id=?", (session_id,)
                ):
                    raise StateConflict("Writer deletion generation has been revoked")
        except sqlite3.Error as exc:
            raise ValidationError("Cannot verify writer deletion generation") from exc


@dataclass(frozen=True, repr=False)
class _TargetProvider:
    provider: object
    session_id: str
    entry: tuple[int, int, int] | None
    cut: object


def _target_mode(generation: tuple[object, int] | None) -> bool:
    return generation is not None and isinstance(generation[0], _TargetProvider)


def _target_generation(root: Path, session_id: str) -> tuple[object, int]:
    path = safe_path(root, f"deletion-journal/{session_id}.json")
    try:
        state = path.stat()
    except FileNotFoundError:
        entry = None
    else:
        entry = state.st_dev, state.st_ino, state.st_mtime_ns
    with _guard:
        reference = _target_cuts.get(root)
    callback = reference() if reference is not None else None
    cut = callback(session_id) if callback is not None else None
    return _TargetProvider(_provider(root), session_id, entry, cut), 0


def _target_verdict(root: Path, session_id: str) -> bool | None:
    with _guard:
        reference = _intent_targets.get(root)
    callback = reference() if reference is not None else None
    return callback(session_id) if callback is not None else None


@dataclass(frozen=True)
class _WriteObservation:
    root: Path
    session_id: str
    generation: tuple[object, int] | None
    provider: object
    journal: tuple[int, int, int] | None


@contextmanager
def write_fence(
    root: Path, session_id: str, *, generation: tuple[object, int] | None = None
) -> Iterator[None]:
    """Bound directory optimism to three attempts/10ms, then target authority.

    Root availability retains BASE's no-new-expiry admission semantics. Directory
    churn no longer determines a target proof or its continuation generation.
    """
    lock = root_mutex(root)
    inherited = getattr(_local, "write", None)
    if inherited is not None and inherited.root == root and inherited.session_id == session_id:
        yield
        return
    attempts, started = 0, _read_clock()
    target_only = _target_mode(generation)
    while True:
        bound = getattr(_local, "read_bound", None)
        if bound is not None and bound[1]() >= bound[0]:
            raise _PermitExpired("PERMIT_EXPIRED")
        if not lock.acquire(blocking=False):
            _read_wait(0.001)
            continue
        try:
            current = (
                _target_generation(root, session_id) if target_only else write_generation(root)
            )
            if generation is not None and current == generation:
                observation = _WriteObservation(
                    root,
                    session_id,
                    current,
                    _provider(root),
                    None if target_only else _journal_stamp(root),
                )
                break
            before = current
            reference = _provider(root)
            stamp = None if target_only else _journal_stamp(root)
        except BaseException:
            lock.release()
            raise
        lock.release()
        check = reference() if reference is not None else None
        try:
            verdict = (
                _target_verdict(root, session_id)
                if target_only
                else (check(session_id) if check is not None else None)
            )
            if verdict is True:
                raise StateConflict("Writer session has a deletion intent")
            if verdict is None:
                _durable_check(root, session_id)
        except RetryWriteObservation:
            attempts += 1
            if attempts >= 3 or _read_clock() - started >= 0.010:
                target_only = True
            _read_wait(0.001)
            continue
        if not lock.acquire(blocking=False):
            _read_wait(0.001)
            continue
        try:
            changed = (before, reference, stamp) != (
                _target_generation(root, session_id) if target_only else write_generation(root),
                _provider(root),
                None if target_only else _journal_stamp(root),
            )
        except BaseException:
            lock.release()
            raise
        if changed:
            lock.release()
            attempts += 1
            if attempts >= 3 or _read_clock() - started >= 0.010:
                target_only = True
            continue
        observation = _WriteObservation(root, session_id, before, reference, stamp)
        break
    previous = getattr(_local, "write", None)
    _local.write = observation
    try:
        yield
    except RetryWriteObservation as error:
        # The signal is private; a logical continuation revoked by its target
        # uses the existing public refusal, never a fake successful write.
        raise StateConflict("Writer deletion generation has been revoked") from error
    finally:
        _local.write = previous
        lock.release()


def check_write_allowed(root: Path, session_id: str) -> None:
    """Inside write_fence this is a RAM cut check, with no native SQL."""
    observation = getattr(_local, "write", None)
    if observation is not None and (observation.root, observation.session_id) == (root, session_id):
        if observation.generation != write_generation(root):
            raise RetryWriteObservation("WRITE_OBSERVATION_CHANGED")
        return
    with write_fence(root, session_id):
        pass


# --- G09a a-2b1 S0: the cooperative resource-use backend (canonical §6 :998-1004) ---------------
#
# Anchors live in one fixed per-user control namespace (%LOCALAPPDATA%\Recoryn\control\v1),
# outside every source/backup/TEMP/caller path. A key is the length-prefixed tuple
# (protocol-v1, volume-id, file-id, resource-kind); its anchor file is empty and only its bytes
# 0 (admission), 1 (resource use) and 2 (DIR namespace) are locked with LockFileEx. Every
# attempt is LOCKFILE_FAIL_IMMEDIATELY; waiting is a short retry inside one shared remaining
# budget. A process shares one handle per anchor and counts its own shared holders; the handle
# closes when the last holder leaves (the file stays: no GC in a-2b, seal addendum r6 R6-2).

ADMISSION_BYTE, USE_BYTE, NAMESPACE_BYTE = 0, 1, 2
_PROTOCOL = "v1"
_CONTROL_UNAVAILABLE = "MAINTENANCE_CONTROL_UNAVAILABLE"
_RESUME_REQUIRED = "MAINTENANCE_RESUME_REQUIRED"


def _control_refusal(reason: ControlReason) -> StateConflict:
    """The control refusal: args stay (code,) and the closed cause rides on the same instance
    (seal addendum r7 R7-1); the exception is never rebuilt on its way up."""
    error = StateConflict(_CONTROL_UNAVAILABLE)
    setattr(error, _REASON_ATTRIBUTE, reason)
    return error


_MAINTENANCE_BUSY = "MAINTENANCE_BUSY"
_RETRY_SLICE = 0.005
# Test seams for the shared remaining budget (fake clock): replaced together by tests.
_backend_clock: Callable[[], float] = _read_clock
_backend_wait: Callable[[float], None] = _read_wait


@dataclass(frozen=True, slots=True)
class _AnchorKey:
    """(protocol-v1, volume-id, file-id, resource-kind); ids only from one stat source."""

    volume_id: int
    file_id: int
    kind: str

    def encoded(self) -> bytes:
        fields = (_PROTOCOL, str(self.volume_id), str(self.file_id), self.kind)
        return b"".join(len(raw).to_bytes(4, "big") + raw for raw in (f.encode() for f in fields))

    def name(self) -> str:
        return hashlib.sha256(self.encoded()).hexdigest()


def _key_of_file(path: Path) -> _AnchorKey:
    """The key of an existing file, from the open handle's fstat (decisions a-2b r1 BQ-1)."""
    descriptor = os.open(path, os.O_RDONLY | getattr(os, "O_BINARY", 0))
    try:
        state = os.fstat(descriptor)
    finally:
        os.close(descriptor)
    return _AnchorKey(int(state.st_dev), int(state.st_ino), "DB")


def _key_of_directory(path: Path) -> _AnchorKey:
    """A directory cannot be opened with os.open on Windows; os.stat reads the same handle
    information (volume serial and file reference) through the same API family."""
    state = os.stat(path)
    return _AnchorKey(int(state.st_dev), int(state.st_ino), "DIR")


def _control_root() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    if not base:
        raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
    root = Path(base) / "Recoryn" / "control" / _PROTOCOL
    try:
        root.mkdir(parents=True, exist_ok=True)
        check_path(root)
        return root
    except (OSError, ValueError):
        raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE) from None


class _OSLocks:
    """kernel32 LockFileEx/UnlockFileEx, one byte, fail-immediately only (Windows only)."""

    _api: Any = None

    @classmethod
    def api(cls) -> Any:
        if cls._api is None:
            if sys.platform != "win32":
                raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
            import ctypes
            from ctypes import wintypes

            class Overlapped(ctypes.Structure):
                _fields_ = [
                    ("internal", ctypes.c_void_p),
                    ("internal_high", ctypes.c_void_p),
                    ("offset", wintypes.DWORD),
                    ("offset_high", wintypes.DWORD),
                    ("event", wintypes.HANDLE),
                ]

            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            lock = kernel32.LockFileEx
            lock.argtypes = [
                wintypes.HANDLE,
                wintypes.DWORD,
                wintypes.DWORD,
                wintypes.DWORD,
                wintypes.DWORD,
                ctypes.POINTER(Overlapped),
            ]
            lock.restype = wintypes.BOOL
            unlock = kernel32.UnlockFileEx
            unlock.argtypes = [
                wintypes.HANDLE,
                wintypes.DWORD,
                wintypes.DWORD,
                wintypes.DWORD,
                ctypes.POINTER(Overlapped),
            ]
            unlock.restype = wintypes.BOOL
            cls._api = (ctypes, Overlapped, lock, unlock)
        return cls._api

    @classmethod
    def try_lock(cls, handle: int, byte: int, exclusive: bool) -> bool:
        ctypes, overlapped, lock, _unlock = cls.api()
        flags = 0x1 | (0x2 if exclusive else 0)  # FAIL_IMMEDIATELY | EXCLUSIVE
        return bool(
            lock(handle, flags, 0, 1, 0, ctypes.byref(overlapped(None, None, byte, 0, None)))
        )

    @classmethod
    def unlock(cls, handle: int, byte: int) -> None:
        ctypes, overlapped, _lock, unlock = cls.api()
        if not unlock(handle, 0, 1, 0, ctypes.byref(overlapped(None, None, byte, 0, None))):
            raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)


class _Anchor:
    """One process-shared anchor handle; in-process shared counts and exclusive holders."""

    def __init__(self, path: Path) -> None:
        if sys.platform != "win32":  # the closed refusal comes before any msvcrt import (r10)
            raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
        import msvcrt

        self.path = path
        try:
            self.descriptor = os.open(
                path, os.O_RDWR | os.O_CREAT | getattr(os, "O_BINARY", 0), 0o600
            )
        except OSError:
            raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE) from None
        self.handle = int(msvcrt.get_osfhandle(self.descriptor))
        self.shared: dict[int, int] = {}
        self.exclusive: set[int] = set()
        self.users = 0

    def try_shared(self, byte: int) -> bool:
        if byte in self.exclusive:
            return False
        if self.shared.get(byte, 0) == 0 and not _OSLocks.try_lock(self.handle, byte, False):
            return False
        self.shared[byte] = self.shared.get(byte, 0) + 1
        return True

    def try_exclusive(self, byte: int) -> bool:
        if byte in self.exclusive or self.shared.get(byte, 0):
            return False
        if not _OSLocks.try_lock(self.handle, byte, True):
            return False
        self.exclusive.add(byte)
        return True

    def release(self, byte: int, exclusive: bool) -> None:
        if exclusive:
            self.exclusive.discard(byte)
            _OSLocks.unlock(self.handle, byte)
            return
        count = self.shared.get(byte, 0) - 1
        if count < 0:
            raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
        if count == 0:
            self.shared.pop(byte, None)
            _OSLocks.unlock(self.handle, byte)
        else:
            self.shared[byte] = count


_anchors_guard = threading.Lock()
_anchors: dict[Path, _Anchor] = {}


def _anchor_path(key: _AnchorKey) -> Path:
    return _control_root() / (key.name() + ".anchor")


def _header_path(key: _AnchorKey) -> Path:
    return _control_root() / (key.name() + ".header")


class _ByteLock:
    """One held byte of one anchor; release exactly once."""

    __slots__ = ("_anchor", "_byte", "_exclusive", "_released")

    def __init__(self, anchor: _Anchor, byte: int, exclusive: bool) -> None:
        self._anchor = anchor
        self._byte = byte
        self._exclusive = exclusive
        self._released = False

    @property
    def exclusive(self) -> bool:
        return self._exclusive

    def release(self) -> None:
        with _anchors_guard:
            if self._released:
                return
            self._released = True
            anchor = self._anchor
            try:
                anchor.release(self._byte, self._exclusive)
            finally:
                # An UnlockFileEx failure still drops this holder; closing the last handle
                # releases its OS locks (addendum r10 S3-6).
                anchor.users -= 1
                if anchor.users == 0 and not anchor.shared and not anchor.exclusive:
                    _anchors.pop(anchor.path, None)
                    os.close(anchor.descriptor)


def _try_byte(key: _AnchorKey, byte: int, *, exclusive: bool) -> _ByteLock | None:
    path = _anchor_path(key)
    with _anchors_guard:
        anchor = _anchors.get(path)
        if anchor is None:
            anchor = _Anchor(path)
            _anchors[path] = anchor
        taken = anchor.try_exclusive(byte) if exclusive else anchor.try_shared(byte)
        if not taken:
            if anchor.users == 0 and not anchor.shared and not anchor.exclusive:
                _anchors.pop(path, None)
                os.close(anchor.descriptor)
            return None
        anchor.users += 1
        return _ByteLock(anchor, byte, exclusive)


def _take_byte(key: _AnchorKey, byte: int, *, exclusive: bool, deadline: float) -> _ByteLock:
    """Retry fail-immediately inside the shared remaining budget; at the deadline itself no
    further attempt is made (canonical M29), so a release exactly at the deadline is too late."""
    first = True
    while True:
        if not first and _backend_clock() >= deadline:
            raise StateConflict(_MAINTENANCE_BUSY)
        first = False
        held = _try_byte(key, byte, exclusive=exclusive)
        if held is not None:
            return held
        _backend_wait(_RETRY_SLICE)


@dataclass(frozen=True, slots=True)
class _Header:
    original_key: str
    nonce: str
    generation: int
    state: str

    def integrity(self) -> str:
        core = json.dumps(
            [self.original_key, self.nonce, self.generation, self.state],
            separators=(",", ":"),
        )
        return hashlib.sha256(core.encode()).hexdigest()


def _read_header(key: _AnchorKey) -> _Header | None:
    """None when no header exists yet (OPEN/0). A damaged or unreadable header is a closed
    refusal and is never repaired here (seal addendum r6 R6-3, r7 R7-1)."""
    return _load_header(_header_path(key), key)


def _load_header(path: Path, key: _AnchorKey) -> _Header | None:
    try:
        raw = path.read_bytes()
    except FileNotFoundError:
        return None
    except OSError:
        raise _control_refusal(ControlReason.HEADER_UNREADABLE) from None
    try:
        value = json.loads(raw.decode("utf-8"))
        if type(value) is not dict or set(value) != {
            "original_key",
            "nonce",
            "generation",
            "state",
            "integrity",
        }:
            raise ValueError
        header = _Header(value["original_key"], value["nonce"], value["generation"], value["state"])
        if (
            type(header.original_key) is not str
            or type(header.nonce) is not str
            or type(header.generation) is not int
            or header.generation < 0
            or header.state not in ("OPEN", "CLOSED")
            or header.original_key != key.encoded().hex()
            or value["integrity"] != header.integrity()
        ):
            raise ValueError
    except (ValueError, UnicodeDecodeError):
        raise _control_refusal(ControlReason.HEADER_CORRUPT) from None
    return header


@dataclass(frozen=True, slots=True)
class _ControlView:
    state: str
    generation: int


def _peek_control(key: _AnchorKey) -> _ControlView:
    """C0: the durable control state of one key without creating anything (seal addendum r7
    R7-4): no mkdir, no anchor open, no lock and no temporary file. A live X holder is not
    visible here; the real admission (S or X) sees it. The view grants nothing."""
    if type(key) is not _AnchorKey:
        raise ValidationError(_AUTHORITY_INVALID)
    base = os.environ.get("LOCALAPPDATA")
    if not base or not Path(base).is_dir():
        raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE)
    path = Path(base) / "Recoryn" / "control" / _PROTOCOL / (key.name() + ".header")
    try:
        check_path(path)  # lstat only; missing components are skipped
    except (OSError, ValueError):
        raise _control_refusal(ControlReason.NAMESPACE_UNAVAILABLE) from None
    header = _load_header(path, key)
    if header is None:
        return _ControlView("OPEN", 0)
    return _ControlView(header.state, header.generation)


def _write_header(key: _AnchorKey, header: _Header, admission: _ByteLock) -> None:
    """Only under this key's admission X; temporary file + os.replace beside the header."""
    if not admission.exclusive:
        raise ValidationError(_AUTHORITY_INVALID)  # misuse, not a control state (r7 R7-1)
    path = _header_path(key)
    body = json.dumps(
        {
            "original_key": header.original_key,
            "nonce": header.nonce,
            "generation": header.generation,
            "state": header.state,
            "integrity": header.integrity(),
        },
        sort_keys=True,
    ).encode("utf-8")
    temporary = path.with_name(path.name + ".tmp-" + os.urandom(8).hex())
    try:
        with open(temporary, "xb") as handle:
            handle.write(body)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def _admission_state(key: _AnchorKey, *, deadline: float) -> None:
    """A normal (non-maintenance) admission for one key: a short admission S, then the header
    under it (seal addendum r6 R6-3). Raises the closed refusal; returns when OPEN."""
    admission = _take_byte(key, ADMISSION_BYTE, exclusive=False, deadline=deadline)
    try:
        header = _read_header(key)
    finally:
        admission.release()
    if header is not None and header.state == "CLOSED":
        raise StateConflict(_RESUME_REQUIRED)


# --- G09a a-2b1 S1-S3: the authority API (canonical §3 :852-858, §6 :1006) --------------------
#
# Every authority object is issued by this process's issuer and recognised only as that very
# object (a copy with the same fields grants nothing, canonical :879). A birth reservation is
# a RAM entry without permission; the use holds the resource-use byte S for the real lifetime;
# an effect permit holds the admission byte S only for its effect cut.


class ProducerKind(StrEnum):
    """CORE_A_V1's nine fixed ports (canonical §6 :994)."""

    LIBRARY_CONTROL = "LIBRARY_CONTROL"
    RECORDING_RUN = "RECORDING_RUN"
    CHUNK_WRITER = "CHUNK_WRITER"
    JOB_ATTEMPT = "JOB_ATTEMPT"
    CONTENT_ACCESS = "CONTENT_ACCESS"
    CONSENT_SCOPE = "CONSENT_SCOPE"
    GATEWAY_HANDOFF = "GATEWAY_HANDOFF"
    LEDGER_TAIL = "LEDGER_TAIL"
    MAINTENANCE_PHASE = "MAINTENANCE_PHASE"


_AUTHORITY_INVALID = "MAINTENANCE_AUTHORITY_INVALID"


class _Issuer:
    """The process-local issuer; replaced only to model a new root epoch in tests."""

    def __init__(self) -> None:
        self.nonce = os.urandom(16).hex()
        self.issued: weakref.WeakSet[object] = weakref.WeakSet()


_issuer = _Issuer()
_birth_guard = threading.Lock()
_pending_births: dict[tuple[object, ...], _BirthReservation] = {}
_cuts: dict[str, Callable[[], None]] = {}


def _cut(name: str) -> None:
    """A named cut outside every product lock; tests hold it with an Event (canonical 545)."""
    hook = _cuts.get(name)
    if hook is not None:
        hook()


def _issue(obj: _T) -> _T:
    _issuer.issued.add(obj)
    return obj


def _verify(obj: object, cls: type) -> None:
    """The instance guard: this issuer's own object of exactly this type, still current."""
    if (
        type(obj) is not cls
        or obj not in _issuer.issued
        or getattr(obj, "issuer", None) is not _issuer
    ):
        raise ValidationError(_AUTHORITY_INVALID)


@dataclass(frozen=True, slots=True)
class BirthCandidate:
    """The target a constructor will create or open: parent directory, name and role."""

    parent: Path
    name: str
    role: str


def _current_key(target: Path) -> _AnchorKey | None:
    """An existing file is a DB key, an existing directory a DIR key; missing is None."""
    if target.is_file():
        return _key_of_file(target)
    if target.is_dir():
        return _key_of_directory(target)
    return None


def _nearest_existing(directory: Path) -> tuple[Path, str]:
    """The nearest existing ancestor and the remaining relative name (canonical :1006)."""
    remainder: list[str] = []
    current = directory
    while not current.exists():
        remainder.append(current.name)
        if current.parent == current:  # no existing ancestor: BASE's mkdir error (r7 R7-8)
            raise FileNotFoundError(2, "No existing ancestor", str(directory))
        current = current.parent
    return current, "/".join(reversed(remainder))


@dataclass(eq=False, slots=True, weakref_slot=True)
class _BirthReservation:
    issuer: _Issuer
    nonce: str
    kind: ProducerKind
    candidate: BirthCandidate
    anchor: Path
    anchor_key: _AnchorKey
    target_key: _AnchorKey | None
    slot: tuple[_AnchorKey, str, str]
    parent: _BoundUse | None
    state: str = "RESERVED"
    # The registry entry, fixed when registered (binding a created file never moves it).
    pending: tuple[object, ...] | None = None


@dataclass(eq=False, slots=True, weakref_slot=True)
class _PreparedUse:
    issuer: _Issuer
    nonce: str
    reservation: _BirthReservation
    locks: list[_ByteLock]
    used: bool = False


@dataclass(eq=False, slots=True, weakref_slot=True)
class _BoundUse:
    issuer: _Issuer
    nonce: str
    reservation: _BirthReservation
    key: _AnchorKey
    locks: list[_ByteLock]
    closed: bool = False


@dataclass(eq=False, slots=True, weakref_slot=True)
class _EffectPermit:
    issuer: _Issuer
    nonce: str
    use: _BoundUse
    kind: EffectKind
    admission: _ByteLock
    finished: bool = False


@dataclass(frozen=True, slots=True)
class _ActualEffectReceipt:
    """What a store hands back after its real effect returned (created: a new file's path)."""

    permit_nonce: str
    created: Path | None = None


@dataclass(frozen=True, slots=True)
class _ActualCloseReceipt:
    """What a store hands back after its real close returned."""

    use_nonce: str


def _release_all(locks: list[_ByteLock]) -> None:
    """Release every lock even after one fails; the first failure is raised at the end."""
    first: BaseException | None = None
    for held in reversed(locks):
        try:
            held.release()
        except BaseException as error:
            if first is None:
                first = error
    locks.clear()
    if first is not None:
        raise first


def _forget_birth(reservation: _BirthReservation) -> None:
    with _birth_guard:
        entry = reservation.pending
        if entry is not None and _pending_births.get(entry) is reservation:
            del _pending_births[entry]


def _reserve_birth(
    kind: ProducerKind, candidate: BirthCandidate, *, parent: _BoundUse | None = None
) -> _BirthReservation:
    """A non-authorising birth reservation in RAM (no I/O, no lock, canonical :1006)."""
    if type(kind) is not ProducerKind or type(candidate) is not BirthCandidate:
        raise ValidationError(_AUTHORITY_INVALID)
    if parent is not None:
        _verify(parent, _BoundUse)
        if parent.closed:
            raise ValidationError(_AUTHORITY_INVALID)
    target = candidate.parent / candidate.name
    target_key: _AnchorKey | None
    if parent is not None:
        anchor, relative, target_key = target, "", parent.key
        anchor_key = parent.key
    else:
        anchor, relative = _nearest_existing(candidate.parent)
        anchor_key = _key_of_directory(anchor)
        relative = (relative + "/" if relative else "") + candidate.name
        target_key = _current_key(target)
    slot = (anchor_key, relative.casefold(), candidate.role)
    reservation = _BirthReservation(
        _issuer, os.urandom(16).hex(), kind, candidate, anchor, anchor_key, target_key, slot, parent
    )
    with _birth_guard:
        if _frozen_against(target_key, anchor_key):
            raise StateConflict(_MAINTENANCE_BUSY)
        # One pending birth only for a nonexistent target (canonical ID-04); an existing
        # target is shared with no per-object exclusion (CT r3_lifetime, addendum r10 R10-1).
        if parent is None and target_key is None and slot in _pending_births:
            raise StateConflict(_MAINTENANCE_BUSY)
        if parent is None:
            entry: tuple[object, ...] = slot if target_key is None else (*slot, reservation.nonce)
            reservation.pending = entry
            _pending_births[entry] = reservation
    _cut("birth.reserved")
    return _issue(reservation)


def _acquire_use(reservation: _BirthReservation, *, remaining: float) -> _PreparedUse:
    """Actual use outside metadata latches: DB use S, or for a missing DB the nearest existing
    directory's use S plus its namespace X (canonical :1006)."""
    _verify(reservation, _BirthReservation)
    if reservation.state != "RESERVED" or type(remaining) is not float or remaining <= 0:
        raise ValidationError(_AUTHORITY_INVALID)
    deadline = _backend_clock() + remaining
    locks: list[_ByteLock] = []
    try:
        if reservation.parent is not None:
            pass  # a child shares its parent's actual use; no new physical use
        elif reservation.target_key is not None:
            locks.append(
                _take_byte(reservation.target_key, USE_BYTE, exclusive=False, deadline=deadline)
            )
        else:
            locks.append(
                _take_byte(reservation.anchor_key, USE_BYTE, exclusive=False, deadline=deadline)
            )
            locks.append(
                _take_byte(
                    reservation.anchor_key, NAMESPACE_BYTE, exclusive=True, deadline=deadline
                )
            )
    except BaseException:
        _release_all(locks)
        _forget_birth(reservation)
        raise
    reservation.state = "USED"
    prepared = _issue(_PreparedUse(_issuer, os.urandom(16).hex(), reservation, locks))
    _cut("use.acquired")
    return prepared


def _revalidate_use(prepared: _PreparedUse) -> _BoundUse:
    """Recheck the sampled identity, parent and role after the use is held; a mismatch is
    BUSY with no effect and no silent rebind (ID-05)."""
    _verify(prepared, _PreparedUse)
    if prepared.used:
        raise ValidationError(_AUTHORITY_INVALID)  # a prepared use binds once (MAG-73)
    prepared.used = True
    reservation = prepared.reservation
    try:
        if reservation.parent is None:
            if _key_of_directory(reservation.anchor) != reservation.anchor_key:
                raise StateConflict(_MAINTENANCE_BUSY)
            target = reservation.candidate.parent / reservation.candidate.name
            if _current_key(target) != reservation.target_key:
                raise StateConflict(_MAINTENANCE_BUSY)
        elif reservation.parent.closed:
            raise ValidationError(_AUTHORITY_INVALID)
    except OSError:
        _release_all(prepared.locks)
        _forget_birth(reservation)
        raise StateConflict(_MAINTENANCE_BUSY) from None
    except BaseException:
        _release_all(prepared.locks)
        _forget_birth(reservation)
        raise
    key = reservation.target_key or reservation.anchor_key
    bound = _BoundUse(_issuer, os.urandom(16).hex(), reservation, key, list(prepared.locks))
    prepared.locks.clear()
    return _issue(bound)


def _admit_effect(use: _BoundUse, kind: EffectKind, *, remaining: float = 10.0) -> _EffectPermit:
    """The admission byte S for one effect cut, under which the header must be OPEN."""
    _verify(use, _BoundUse)
    if use.closed or type(kind) is not EffectKind:
        raise ValidationError(_AUTHORITY_INVALID)
    with _birth_guard:
        if _frozen_against(use.key, use.reservation.anchor_key):
            raise StateConflict(_MAINTENANCE_BUSY)
    deadline = _backend_clock() + remaining
    admission = _take_byte(use.key, ADMISSION_BYTE, exclusive=False, deadline=deadline)
    try:
        header = _read_header(use.key)
        if header is not None and header.state == "CLOSED":
            raise StateConflict(_RESUME_REQUIRED)
    except BaseException:
        admission.release()
        raise
    permit = _issue(_EffectPermit(_issuer, os.urandom(16).hex(), use, kind, admission))
    _cut("effect.before_first")
    return permit


def _validate_fast(permit: _EffectPermit, owner_nonce: str, kind: EffectKind) -> None:
    """RAM only: this permit, its owner's nonce, its kind, not finished."""
    _verify(permit, _EffectPermit)
    if permit.finished or permit.use.nonce != owner_nonce or permit.kind is not kind:
        raise ValidationError(_AUTHORITY_INVALID)


def _finish_effect(permit: _EffectPermit, completion: _ActualEffectReceipt) -> None:
    """Record the real return; a created DB binds its actual file key before the directory
    protections are released (no gap, canonical :1006), then the admission S is released."""
    _verify(permit, _EffectPermit)
    if (
        permit.finished
        or type(completion) is not _ActualEffectReceipt
        or completion.permit_nonce != permit.nonce
    ):
        raise ValidationError(_AUTHORITY_INVALID)
    use = permit.use
    reservation = use.reservation
    try:
        if (
            completion.created is not None
            and reservation.parent is None
            and reservation.target_key is None
        ):
            created = _key_of_file(completion.created)
            deadline = _backend_clock() + 10.0
            held = _take_byte(created, USE_BYTE, exclusive=False, deadline=deadline)
            _release_all(use.locks)
            use.locks.append(held)
            use.key = created
            reservation.target_key = created
    finally:
        permit.finished = True
        permit.admission.release()
        reservation.state = "DONE"
        _forget_birth(reservation)
    if permit.kind is EffectKind.BIRTH and not use.closed:
        _join(use)  # a participant once its birth completed (later effects do not re-join)


def _close_use(use: _BoundUse, receipt: _ActualCloseReceipt) -> None:
    """Only the real close return retires the use (no ACK from a close request alone)."""
    _verify(use, _BoundUse)
    if use.closed or type(receipt) is not _ActualCloseReceipt or receipt.use_nonce != use.nonce:
        raise ValidationError(_AUTHORITY_INVALID)
    use.closed = True
    _leave(use)
    _release_all(use.locks)


def _abort_birth(
    reservation: _BirthReservation | None, use: _BoundUse | None, permit: _EffectPermit | None
) -> None:
    """Unwind an accepted constructor that did not complete (its locks and pending slot)."""
    if permit is not None and not permit.finished:
        permit.finished = True
        permit.admission.release()
    if use is not None and not use.closed:
        use.closed = True
        _leave(use)
        _release_all(use.locks)
    if reservation is not None:
        reservation.state = "RELEASED"
        _forget_birth(reservation)


@dataclass(eq=False, slots=True)
class _BirthScope:
    """What a constructor holds while its birth effect runs."""

    reservation: _BirthReservation
    use: _BoundUse
    permit: _EffectPermit


@contextmanager
def _birth(
    kind: ProducerKind,
    path: Path,
    role: str,
    *,
    parent: _BoundUse | None = None,
    remaining: float = 10.0,
) -> Iterator[_BirthScope]:
    """A constructor's birth: reserve, acquire use, revalidate, admit BIRTH, then the body's
    first effects; finish on return (binding a created file), unwind on any exception."""
    reservation = _reserve_birth(kind, BirthCandidate(path.parent, path.name, role), parent=parent)
    use: _BoundUse | None = None
    permit: _EffectPermit | None = None
    try:
        prepared = _acquire_use(reservation, remaining=remaining)
        use = _revalidate_use(prepared)
        permit = _admit_effect(use, EffectKind.BIRTH, remaining=remaining)
        scope = _BirthScope(reservation, use, permit)
        yield scope
        created = (
            path if parent is None and reservation.target_key is None and path.is_file() else None
        )
        _finish_effect(permit, _ActualEffectReceipt(permit.nonce, created))
    except BaseException:
        _abort_birth(reservation, use, permit)
        raise


def _birth_open(
    kind: ProducerKind,
    path: Path,
    role: str,
    *,
    parent: _BoundUse | None = None,
    remaining: float = 10.0,
) -> _BirthScope:
    """Constructor form of `_birth`: open before the first resource effect."""
    reservation = _reserve_birth(kind, BirthCandidate(path.parent, path.name, role), parent=parent)
    use: _BoundUse | None = None
    permit: _EffectPermit | None = None
    try:
        prepared = _acquire_use(reservation, remaining=remaining)
        use = _revalidate_use(prepared)
        permit = _admit_effect(use, EffectKind.BIRTH, remaining=remaining)
    except BaseException:
        _abort_birth(reservation, use, permit)
        raise
    return _BirthScope(reservation, use, permit)


def _birth_finish(scope: _BirthScope) -> None:
    """After the real public exposure: bind a created file, end the BIRTH cut."""
    reservation = scope.reservation
    path = reservation.candidate.parent / reservation.candidate.name
    created = path if reservation.parent is None and reservation.target_key is None else None
    if created is not None and not path.is_file():
        created = None
    _finish_effect(scope.permit, _ActualEffectReceipt(scope.permit.nonce, created))


def _birth_close(scope: _BirthScope | None) -> None:
    """The store's real close: unwind an unfinished birth, or retire the finished use."""
    if scope is None:
        return
    if not scope.permit.finished:
        _abort_birth(scope.reservation, scope.use, scope.permit)
    elif not scope.use.closed:
        _close_use(scope.use, _ActualCloseReceipt(scope.use.nonce))


# --- the in-process C1 cut (filled by S4) ------------------------------------------------------

_frozen: dict[_AnchorKey, object] = {}


def _frozen_against(*keys: _AnchorKey | None) -> bool:
    """True when a committed C1 of this process closed admission for one of the keys."""
    return any(key is not None and key in _frozen for key in keys)


# --- G09a a-2b1 S11: participants, registry epochs and the completeness seal ----------------
#
# A participant is one open bound use (a born store or child). Each key's registry epoch moves
# whenever a participant joins or leaves. A seal is issued only when every requested key has a
# participant in this process (else UNKNOWN) and every participant's expected peer kinds are
# present (else PARTIAL); it binds the exact key set, their epochs and the entry domain
# (build/g-p09a/a2b/b1/design-s4-s11.md).

_participants: dict[_AnchorKey, set[_BoundUse]] = {}
_epochs: dict[_AnchorKey, int] = {}
_expectations: dict[_BoundUse, set[ProducerKind]] = {}


def _join(use: _BoundUse) -> None:
    with _birth_guard:
        members = _participants.setdefault(use.key, set())
        if use not in members:
            members.add(use)
            _epochs[use.key] = _epochs.get(use.key, 0) + 1


def _leave(use: _BoundUse) -> None:
    with _birth_guard:
        members = _participants.get(use.key)
        if members is not None and use in members:
            members.discard(use)
            if not members:
                del _participants[use.key]
            _epochs[use.key] = _epochs.get(use.key, 0) + 1
        _expectations.pop(use, None)


def _expect(use: _BoundUse, kind: ProducerKind) -> None:
    """This participant needs a peer of `kind` in the same key set before any seal."""
    _verify(use, _BoundUse)
    if use.closed or type(kind) is not ProducerKind:
        raise ValidationError(_AUTHORITY_INVALID)
    with _birth_guard:
        _expectations.setdefault(use, set()).add(kind)


def _ordered(keys: frozenset[_AnchorKey]) -> tuple[_AnchorKey, ...]:
    return tuple(sorted(keys, key=lambda key: key.encoded()))


def _epoch_cut(keys: frozenset[_AnchorKey]) -> tuple[tuple[_AnchorKey, int], ...]:
    return tuple((key, _epochs.get(key, 0)) for key in _ordered(keys))


@dataclass(eq=False, slots=True, weakref_slot=True)
class _CompletenessSeal:
    issuer: _Issuer
    nonce: str
    keys: frozenset[_AnchorKey]
    epochs: tuple[tuple[_AnchorKey, int], ...]
    domain: str


_DOMAINS = ("CORE", "OPERATING")


def _seal_completeness(keys: frozenset[_AnchorKey], *, domain: str) -> _CompletenessSeal:
    """UNKNOWN or PARTIAL registries issue nothing (MAINTENANCE_BUSY); no caller claim counts."""
    if (
        type(keys) is not frozenset
        or not keys
        or any(type(key) is not _AnchorKey for key in keys)
        or domain not in _DOMAINS
    ):
        raise ValidationError(_AUTHORITY_INVALID)
    with _birth_guard:
        if any(key.kind == "DB" and not _participants.get(key) for key in keys):
            raise StateConflict(_MAINTENANCE_BUSY)  # UNKNOWN: another process may own it
        members = [use for key in keys for use in _participants.get(key, ())]
        present = {use.reservation.kind for use in members}
        if any(not _expectations.get(use, set()) <= present for use in members):
            raise StateConflict(_MAINTENANCE_BUSY)  # PARTIAL: an expected producer is missing
        epochs = _epoch_cut(keys)
    return _issue(_CompletenessSeal(_issuer, os.urandom(16).hex(), keys, epochs, domain))


# --- G09a a-2b1 S4: C1 admission closure (canonical §6 :1008) ------------------------------


@dataclass(eq=False, slots=True, weakref_slot=True)
class _FreezePreparation:
    issuer: _Issuer
    nonce: str
    seal: _CompletenessSeal
    locks: list[_ByteLock]
    used: bool = False


@dataclass(eq=False, slots=True, weakref_slot=True)
class _RetiringOwner:
    issuer: _Issuer
    nonce: str
    seal: _CompletenessSeal
    locks: list[_ByteLock]
    accepted: dict[_AnchorKey, frozenset[_BoundUse]]
    t0: float
    generations: dict[_AnchorKey, int]
    header_pending: bool = False
    released: bool = False


def _pending_against(keys: frozenset[_AnchorKey]) -> bool:
    """Caller holds _birth_guard: a birth reservation or an unfinished birth targets a key."""
    for reservation in _pending_births.values():
        if reservation.target_key in keys or reservation.anchor_key in keys:
            return True
    return False


def _prepare_freeze(
    seal: _CompletenessSeal, *, request: frozenset[_AnchorKey], entry: str
) -> _FreezePreparation:
    """Try-only admission X on every requested key in canonical order; any failure releases
    them all and leaves every header as it was (FX-AB). No generation or header advance."""
    _verify(seal, _CompletenessSeal)
    if entry != "CORE" or seal.domain != entry or seal.keys != request:
        raise StateConflict(_MAINTENANCE_BUSY)  # REG-04 (other root/DB set), REG-07 (domain)
    with _birth_guard:
        if _epoch_cut(seal.keys) != seal.epochs:
            raise StateConflict(_MAINTENANCE_BUSY)  # REG-05: a participant changed
        if _pending_against(seal.keys):
            raise StateConflict(_MAINTENANCE_BUSY)  # CT-A: the birth reservation won the cut
    locks: list[_ByteLock] = []
    try:
        for key in _ordered(seal.keys):
            held = _try_byte(key, ADMISSION_BYTE, exclusive=True)
            if held is None:
                raise StateConflict(_MAINTENANCE_BUSY)
            locks.append(held)
            header = _read_header(key)
            if header is not None and header.state != "OPEN":
                raise StateConflict(_RESUME_REQUIRED)  # an unfinished operation (a-3)
    except BaseException:
        _release_all(locks)
        raise
    preparation = _issue(_FreezePreparation(_issuer, os.urandom(16).hex(), seal, locks))
    _cut("c1.prepared")
    return preparation


def _abort_freeze(preparation: _FreezePreparation) -> None:
    """Pre-C1 abort: every X released, headers OPEN/g, the preparation never reused."""
    _verify(preparation, _FreezePreparation)
    if preparation.used:
        raise ValidationError(_AUTHORITY_INVALID)
    preparation.used = True
    _release_all(preparation.locks)


def _commit_c1(
    preparation: _FreezePreparation,
    seal: _CompletenessSeal,
    *,
    after_cut: Callable[[], None] | None = None,
) -> _RetiringOwner:
    """The short registry cut binds t0, the accepted participants and the closed gate; the
    CLOSED/g+1 headers are published outside it. A header failure after the cut is a post-C1
    hold: X, the closed gate and the accepted set stay (FX-HP)."""
    _verify(preparation, _FreezePreparation)
    _verify(seal, _CompletenessSeal)
    if preparation.used or preparation.seal is not seal:
        raise ValidationError(_AUTHORITY_INVALID)
    preparation.used = True
    with _birth_guard:
        if _epoch_cut(seal.keys) != seal.epochs or _pending_against(seal.keys):
            stale = True
        else:
            stale = False
            owner = _RetiringOwner(
                _issuer,
                os.urandom(16).hex(),
                seal,
                list(preparation.locks),
                {key: frozenset(_participants.get(key, ())) for key in seal.keys},
                _backend_clock(),
                {},
            )
            for key in seal.keys:
                _frozen[key] = owner
    if after_cut is not None:
        after_cut()  # the caller's root/security latches end with the short registry cut
    if stale:
        _release_all(preparation.locks)
        raise StateConflict(_MAINTENANCE_BUSY)
    preparation.locks.clear()
    _issue(owner)
    _cut("c1.committed")
    try:
        for key, held in zip(_ordered(seal.keys), owner.locks, strict=True):
            header = _read_header(key)
            generation = (0 if header is None else header.generation) + 1
            _write_header(
                key, _Header(key.encoded().hex(), owner.nonce, generation, "CLOSED"), held
            )
            owner.generations[key] = generation
    except (StateConflict, OSError):
        owner.header_pending = True
        raise StateConflict(_RESUME_REQUIRED) from None
    return owner


def _release_c1(owner: _RetiringOwner) -> None:
    """End a C1 with no operation (a-2b1 has none; a-3 continues from the owner instead):
    OPEN/g+1 headers, the gate reopened, every X released."""
    _verify(owner, _RetiringOwner)
    if owner.released:
        raise ValidationError(_AUTHORITY_INVALID)
    for key, held in zip(_ordered(owner.seal.keys), owner.locks, strict=True):
        generation = owner.generations.get(key)
        if generation is not None:
            _write_header(
                key, _Header(key.encoded().hex(), owner.nonce, generation + 1, "OPEN"), held
            )
    with _birth_guard:
        for key in owner.seal.keys:
            if _frozen.get(key) is owner:
                del _frozen[key]
    owner.released = True
    _release_all(owner.locks)
