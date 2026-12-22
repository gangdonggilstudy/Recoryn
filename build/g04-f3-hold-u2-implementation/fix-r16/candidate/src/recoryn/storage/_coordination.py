"""Shared ordering for cooperating Library control and ChunkWriter threads."""

from __future__ import annotations

import sqlite3
import threading
import weakref
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from time import monotonic as _read_clock
from time import sleep as _read_wait
from typing import Any, TypeVar

from recoryn.domain import StateConflict, ValidationError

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
