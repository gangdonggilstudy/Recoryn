"""G09a maintenance facade, a-2a part: the explicit current-only inspection (C0).

`inspect_current` never writes the source: no root, DB, lock, `-wal`/`-shm` or journal is
created, opened for write or checkpointed (norm NW12, AM-4). A file set is copied to a
private TEMP diagnostic directory and read there; the copy's facts are read-only C0 facts,
never a receipt, permit, owner or admission. plan/apply/resume/rollback are a-3,
`current_data` is a-2b.
"""

from __future__ import annotations

import os
import shutil
import sqlite3
import tempfile
import weakref
from collections.abc import Callable
from contextlib import closing
from dataclasses import dataclass
from functools import partial
from pathlib import Path

from recoryn import maintenance as _types
from recoryn.domain import StateConflict, ValidationError
from recoryn.maintenance import (
    CurrentDataInspection,
    DatasetLayout,
    Disposition,
    MaintenanceError,
    SchemaInspection,
    SchemaKind,
    SchemaReason,
)
from recoryn.security import _core as _security_core
from recoryn.storage import _coordination as _coord
from recoryn.storage._safe import root_path
from recoryn.storage.deletion_history import staged_name, verify_history_files

_UNAVAILABLE = SchemaInspection(
    SchemaKind.INDETERMINATE, SchemaReason.SCHEMA_INSPECTION_UNAVAILABLE, None, None, ()
)
_Identity = tuple[int, int, int, int] | None


def _identity(path: Path) -> _Identity:
    try:
        state = os.stat(path)
    except FileNotFoundError:
        return None
    return (state.st_dev, state.st_ino, state.st_size, state.st_mtime_ns)


class MaintenanceFacade:
    """The explicit maintenance entry (a-2a: `inspect_current` only)."""

    def __init__(self, *, _after_copy: Callable[[], None] | None = None) -> None:
        # Test seam (NW-06C): runs after the diagnostic copy, before the identity recheck.
        self._after_copy = _after_copy
        # a-2b1: bound only by `_assemble_core` (the CORE entry); None otherwise.
        self._layout: DatasetLayout | None = None
        self._domain: str | None = None

    def inspect_current(self, layout: DatasetLayout) -> CurrentDataInspection:
        if type(layout) is not DatasetLayout:
            raise ValueError("INVALID_LAYOUT")
        seen: dict[str, SchemaInspection] = {}
        schemas: list[tuple[str, SchemaInspection]] = []
        for item in layout.roles:
            key = os.path.normcase(os.path.abspath(item.path))
            if key not in seen:
                seen[key] = self._inspect_file(item.path)
            fact = seen[key]
            if item.role == "library" and not self._history_readable(item.path.parent):
                fact = _UNAVAILABLE
            schemas.append((item.role, fact))
        return CurrentDataInspection(tuple(schemas))

    def current_data(self, layout: DatasetLayout) -> CurrentDataLease:
        """An actual admission and use of every role of a CURRENT layout (canonical :845-849,
        seal addendum r8 R8-7): an opaque handle, not a diagnostic DTO. A legacy or EMPTY role
        is MIGRATION_REQUIRED and is never promoted."""
        inspection = self.inspect_current(layout)
        for _, fact in inspection.schemas:
            if fact.kind is not SchemaKind.CURRENT:
                raise MaintenanceError(_LEASE_REFUSAL[fact.kind])
        scopes: list[_coord._BirthScope] = []
        try:
            for item in layout.roles:
                scope = _coord._birth_open(_LEASE_PORT[item.role], item.path, item.role)
                scopes.append(scope)
                _coord._birth_finish(scope)
        except BaseException as error:
            for scope in reversed(scopes):
                _coord._birth_close(scope)
            if type(error) is StateConflict:
                raise _closed(error) from None
            raise
        return _issue_lease(tuple(scopes))

    @staticmethod
    def _history_readable(root: Path) -> bool:
        """A damaged deletion history is QUARANTINED (norm 147, SD-A10); one that cannot be
        read now (OSError) is no verdict: the library role is INDETERMINATE (SD-A3, addendum r3)."""
        if not (root / "deletion-journal").is_dir():
            return True  # no journal to judge here; the schema fact stands
        try:
            verify_history_files(root)
        except OSError:
            return False
        except (ValidationError, ValueError):
            raise MaintenanceError(
                "MAINTENANCE_RESUME_REQUIRED", disposition=Disposition.QUARANTINED
            ) from None
        return True

    def _inspect_file(self, path: Path) -> SchemaInspection:
        if not path.is_file():
            return _UNAVAILABLE  # NW-01C: nothing to inspect; nothing is created
        wal = path.with_name(path.name + "-wal")
        if path.with_name(path.name + "-shm").exists():
            # NW-04C: a live or unowned WAL cut; never open, lock or checkpoint it.
            raise MaintenanceError("MAINTENANCE_BUSY")
        before = (_identity(path), _identity(wal))
        work = Path(tempfile.mkdtemp(prefix="recoryn-c0-"))
        try:
            copy = work / "inspect.sqlite"
            try:
                shutil.copyfile(path, copy)
                if before[1] is not None:
                    shutil.copyfile(wal, work / "inspect.sqlite-wal")
            except OSError:
                return _UNAVAILABLE
            if self._after_copy is not None:
                self._after_copy()
            if (_identity(path), _identity(wal)) != before:
                return _UNAVAILABLE  # NW-06C: no consistent snapshot; the copy is not adopted
            try:
                with closing(sqlite3.connect(copy)) as connection:
                    facts = _types.classify(connection)
                    evidence = _types.partial_evidence(connection)
                    physical = _types.physical_version(connection)
            except sqlite3.DatabaseError:
                # SD-A3: a file SQLite cannot read. The classifier turns its own closed
                # inventory failures into INDETERMINATE itself; anything else is a bug and raises.
                return _UNAVAILABLE
        finally:
            shutil.rmtree(work, ignore_errors=True)
        if evidence is not None:
            return SchemaInspection(
                SchemaKind.INVALID, SchemaReason.SCHEMA_COMPONENT_MISMATCH, physical, None, ()
            )
        if physical >= 3:
            # A future physical version is itself the fact (norm §8 "future"), named or not;
            # the general constructors refuse it the same way (D-6).
            return SchemaInspection(
                SchemaKind.UNSUPPORTED, SchemaReason.UNSUPPORTED_SCHEMA, physical, None, ()
            )
        if facts is None:
            # SD-A7: the classifier names no profile; say so, grant nothing.
            return SchemaInspection(
                SchemaKind.INDETERMINATE,
                SchemaReason.SCHEMA_INSPECTION_UNAVAILABLE,
                physical,
                None,
                (),
            )
        return SchemaInspection(
            SchemaKind(facts.kind),
            SchemaReason(facts.reason),
            facts.physical_version,
            facts.profile_id,
            tuple(facts.components),
        )


# --- G09a a-2b1: the core/operating entries and the minimal C1 trigger (contract §3) ---------
#
# The trusted core entry issues a factory receipt; `_assemble_core` binds a facade to a layout
# for the CORE domain. `_assemble_operating` always refuses in a (no operating receipt exists,
# decisions a-2b r1 BQ-6). `_close_admission` makes one C1 attempt inside one shared remaining
# budget: the OS preparation first, then a read-only SQLite fact read, then the Library root and
# security coordinator latches, which end with the short registry cut; the headers are
# published after it (canonical :1012). BUSY carries no phase or disposition and is never
# retried automatically (seal §3.1).

_SECURITY_ROLES = frozenset({"consent", "consent1-legacy", "cost"})
_TRY_SLICE = 0.005


@dataclass(eq=False, slots=True, weakref_slot=True)
class _CoreFactoryReceipt:
    nonce: str


@dataclass(eq=False, slots=True, weakref_slot=True)
class _OperatingFactoryReceipt:
    nonce: str


_core_receipts: weakref.WeakSet[_CoreFactoryReceipt] = weakref.WeakSet()


def _core_factory() -> _CoreFactoryReceipt:
    """The trusted core entry's receipt (CORE_A_V1). Operating receipts are b scope."""
    receipt = _CoreFactoryReceipt(os.urandom(16).hex())
    _core_receipts.add(receipt)
    return receipt


def _assemble_core(layout: DatasetLayout, *, factory: _CoreFactoryReceipt) -> MaintenanceFacade:
    if type(layout) is not DatasetLayout:
        raise ValueError("INVALID_LAYOUT")
    if type(factory) is not _CoreFactoryReceipt or factory not in _core_receipts:
        raise MaintenanceError("MAINTENANCE_BUSY")  # factory None/forged: no CORE seal
    facade = MaintenanceFacade()
    facade._layout = layout
    facade._domain = "CORE"
    return facade


def _assemble_operating(
    layout: DatasetLayout, *, factory: _OperatingFactoryReceipt | None
) -> MaintenanceFacade:
    """No operating factory receipt exists in a; a genuine CORE seal is never promoted."""
    raise MaintenanceError("MAINTENANCE_BUSY")


def _closed(error: StateConflict) -> Exception:
    """BUSY and RESUME become the facade codes. A control refusal has no facade code yet
    (canonical :825, a-3 Q-AM): the store StateConflict passes unchanged with its
    control_reason (seal addendum r7 R7-8), as does any other conflict."""
    if error.args == ("MAINTENANCE_BUSY",):
        return MaintenanceError("MAINTENANCE_BUSY")
    if error.args == ("MAINTENANCE_RESUME_REQUIRED",):
        return MaintenanceError("MAINTENANCE_RESUME_REQUIRED")
    return error


def _try_until(attempt: Callable[[], bool], deadline: float, code: str) -> None:
    """Fail-immediately attempts until the deadline; none at the deadline itself (M29)."""
    first = True
    while True:
        if not first and _coord._backend_clock() >= deadline:
            raise MaintenanceError(code)
        first = False
        if attempt():
            return
        _coord._backend_wait(_TRY_SLICE)


def _writer_absent(path: Path) -> bool:
    """The SQLITE boundary (seal addendum r8 R8-5): no other connection holds the write lock.
    A read cannot see a RESERVED or WAL writer, so this asks for the write lock with no wait
    and gives it back at once: no write statement, no checkpoint, no file creation (mode=rw).
    It runs before the C1 closure and outside the root hold (I-10a, I-10b)."""
    try:
        with closing(
            sqlite3.connect(path.as_uri() + "?mode=rw", uri=True, timeout=0, isolation_level=None)
        ) as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("ROLLBACK")
    except sqlite3.OperationalError as error:
        if "locked" in str(error) or "busy" in str(error):
            return False
        raise
    return True


def _protocol_guard(layout: DatasetLayout) -> None:
    """C2-S (seal addendum r9 R9-1, decisions a-2b r4): before any seal, a C0 look at the
    library root's names only. A provisional deletion protocol file that no live Library of
    this process owns as its exact identity-pending staging is an incomplete history
    (RESUME_REQUIRED, QUARANTINED, as a-2a SD-A10); only such pending files is BUSY. Nothing
    is created, locked, read, repaired, moved or deleted."""
    roots = {root_path(item.path.parent) for item in layout.roles if item.role == "library"}
    for root in sorted(roots, key=str):
        try:
            names = [path.name for path in root.iterdir()]
        except OSError:
            raise MaintenanceError("MAINTENANCE_BUSY") from None  # no verdict now
        staged = [name for name in names if staged_name(name) is not None]
        if any(not _coord._staging_pending(root, name) for name in staged):
            raise MaintenanceError(
                "MAINTENANCE_RESUME_REQUIRED", disposition=Disposition.QUARANTINED
            )
        if staged:
            raise MaintenanceError("MAINTENANCE_BUSY")  # the owner's identity ACK is pending


def _close_admission(
    facade: MaintenanceFacade,
    *,
    seal: _coord._CompletenessSeal | None = None,
    claimed_complete: object = None,
    remaining: float = 10.0,
) -> _coord._RetiringOwner:
    """The minimal C1 trigger: one attempt (contract §3)."""
    layout, domain = facade._layout, facade._domain
    if layout is None or domain is None:
        raise MaintenanceError("MAINTENANCE_BUSY")
    _protocol_guard(layout)
    del claimed_complete  # a caller's completeness claim never promotes a registry (REG-02)
    deadline = _coord._backend_clock() + remaining
    files = sorted({item.path for item in layout.roles if item.path.is_file()}, key=str)
    try:
        keys = frozenset(
            {_coord._key_of_file(path) for path in files}
            | {
                _coord._key_of_directory(item.path.parent)
                for item in layout.roles
                if item.path.parent.is_dir()
            }
        )
        sealed = _coord._seal_completeness(keys, domain=domain) if seal is None else seal
        preparation = _coord._prepare_freeze(sealed, request=keys, entry=domain)
    except StateConflict as error:
        raise _closed(error) from None
    latches: list[Callable[[], None]] = []

    def release() -> None:
        while latches:
            latches.pop()()

    try:
        for path in files:
            _try_until(partial(_writer_absent, path), deadline, "DB_BUSY")
        # One dataset root mutex, the Library's own key, for every layout (r8 R8-5). The
        # security coordinators are built outside the root (their path checks are I/O), and
        # the root and every security lock are taken try-only together: one failure releases
        # all and the whole set is tried again, so nothing waits while the root is held
        # (addenda r16 R16-5, r17 R17-1; I-10b, U2-11, U2-12).
        mutex = _coord.root_mutex(root_path(layout.primary))
        security = sorted(
            {item.path for item in layout.roles if item.role in _SECURITY_ROLES}, key=str
        )
        security_locks = [_security_core.Coordinator(path).lock for path in security]

        def take_cut_latches() -> bool:
            if not mutex.acquire(blocking=False):
                return False
            taken: list[Callable[[], None]] = [mutex.release]
            for lock in security_locks:
                if not lock.acquire(blocking=False):
                    while taken:
                        taken.pop()()
                    return False
                taken.append(lock.release)
            latches.extend(taken)
            return True

        _try_until(take_cut_latches, deadline, "MAINTENANCE_BUSY")
        return _coord._commit_c1(preparation, sealed, after_cut=release)
    except StateConflict as error:
        release()
        if not preparation.used:
            _coord._abort_freeze(preparation)
        raise _closed(error) from None
    except BaseException:
        release()
        if not preparation.used:
            _coord._abort_freeze(preparation)
        raise


# --- G09a a-2b1 S13: the current_data lease (seal addendum r8 R8-7) ---------------------------

_LEASE_REFUSAL = {
    SchemaKind.EMPTY: "MIGRATION_REQUIRED",
    SchemaKind.KNOWN_LEGACY: "MIGRATION_REQUIRED",
    SchemaKind.INVALID: "SCHEMA_COMPONENT_MISMATCH",
    SchemaKind.UNSUPPORTED: "UNSUPPORTED_SCHEMA",
    SchemaKind.INDETERMINATE: "MAINTENANCE_BUSY",
}
_LEASE_PORT = {
    "library": _coord.ProducerKind.LIBRARY_CONTROL,
    "jobs": _coord.ProducerKind.JOB_ATTEMPT,
    "content": _coord.ProducerKind.CONTENT_ACCESS,
    "consent": _coord.ProducerKind.CONSENT_SCOPE,
    "consent1-legacy": _coord.ProducerKind.CONSENT_SCOPE,
    "cost": _coord.ProducerKind.LEDGER_TAIL,
}


class CurrentDataLease:
    """An opaque current-data use (canonical :846). Its close is the real close of every role
    use, once; a copy or a second close grants and changes nothing. Returning from close is no
    child ACK (completion publication is a-2b2)."""

    __slots__ = ("__weakref__", "_scopes", "_closed")

    def __init__(self, scopes: tuple[_coord._BirthScope, ...]) -> None:
        self._scopes = scopes
        self._closed = False

    def close(self) -> None:
        if self not in _leases or self._closed:
            raise ValidationError("MAINTENANCE_AUTHORITY_INVALID")
        self._closed = True
        for scope in reversed(self._scopes):
            _coord._birth_close(scope)


_leases: weakref.WeakSet[CurrentDataLease] = weakref.WeakSet()


def _issue_lease(scopes: tuple[_coord._BirthScope, ...]) -> CurrentDataLease:
    lease = CurrentDataLease(scopes)
    _leases.add(lease)
    return lease
