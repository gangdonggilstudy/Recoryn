"""Private U2 SQL ownership primitives, not deletion-history authority.

All native SQL/connection waits belong outside root, registry and capture locks.
The Library integration supplies that assertion and the genuine capture validator.
No public exception adaptation (including register-only BUSY) lives here.
"""

from __future__ import annotations

import os
import sqlite3
import stat as _stat
import threading
import weakref
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass, field
from pathlib import Path
from time import monotonic
from typing import Any, Literal

from recoryn.domain import ValidationError

from ._safe import check_path

_Kind = Literal["management", "job", "content", "capture"]
_Lane = Literal["L", "M", "W", "R"]
_State = Literal["PENDING", "GRANTED", "COMPLETE", "CANCELLED", "EXPIRED"]
_CaptureCheck = Callable[[object, object, object], bool]


@contextmanager
def _closing_cursor(cursor: Any) -> Iterator[Any]:
    """Preserve the body primary; only a close-only failure changes the channel."""
    try:
        yield cursor
    except BaseException as primary:
        try:
            cursor.close()
        except BaseException as secondary:
            _notes(primary, [secondary])
        raise
    else:
        cursor.close()


class _LaneError(RuntimeError):
    """Private protocol failure; never a public BUSY or authority decision."""


class _PermitExpired(_LaneError):
    """A deadline expired without asserting that SQLite returned BUSY."""


def _known_failure(error: _LaneError) -> bool:
    """Finite internal protocol, not an oracle or a public exception adapter.

    Unknown/caller-defined exceptions must not silently become normal refusals.
    """
    if len(error.args) != 1 or type(error.args[0]) is not str:
        return False
    return error.args in {
        ("CAPTURE_ALREADY_PENDING",),
        ("CAPTURE_BINDING_INVALID",),
        ("CAPTURE_CLASS_MISMATCH",),
        ("CAPTURE_ISSUER_ALREADY_BOUND",),
        ("CLOSE_FROM_ACTIVE_OPERATION",),
        ("COMMITTED_REQUEST_CANNOT_REQUEUE",),
        ("CONNECTION_TRY_FAILED",),
        ("COORDINATOR_CLOSED",),
        ("CURSOR_CLOSED",),
        ("DATABASE_NOT_WAL",),
        ("DATABASE_OWNER_CLOSED",),
        ("DATABASE_REPLACED",),
        ("DATABASE_VERSION_INVALID",),
        ("LANE_INVALID",),
        ("LEASE_RELEASE_ORDER",),
        ("LOCK_RANK_INVALID",),
        ("LOWER_LEASE_STILL_HELD",),
        ("NESTED_LOAN_MISMATCH",),
        ("PERMIT_ALREADY_GRANTED",),
        ("PERMIT_EXPIRED",),
        ("PERMIT_REQUIRED",),
        ("REQUEST_CLASS_INVALID",),
        ("REQUEST_NOT_PENDING",),
        ("REQUEST_OWNER_INVALID",),
        ("RW_OWNER_INVALID",),
        ("RW_UPGRADE_OR_REENTRY",),
        ("SQL_CONNECTION_MISSING",),
        ("SQL_LOAN_OWNER_INVALID",),
        ("TRANSACTION_ABORTED",),
        ("TRANSACTION_OWNER_MISMATCH",),
        ("TRANSACTION_CLEANUP_PENDING",),
        ("TRANSACTION_REQUIRES_NEW_ADMISSION",),
        ("WRITE_LANE_REQUIRES_PERMIT",),
    }


# EXPLAIN is not here (U2P-R-15): `EXPLAIN PRAGMA x=v` still sets x on a read-only,
# query_only connection, so any EXPLAIN loan is closed like an R16 one-shot reader.
_PLAIN_READ_HEADS = ("SELECT", "WITH", "VALUES", "BEGIN", "COMMIT", "END", "ROLLBACK")


def _plain_read(sql: str) -> bool:
    """A statement that cannot leave connection-local state behind (U2P-R-12)."""
    head = sql.lstrip().upper()
    if head.startswith("PRAGMA"):
        return "=" not in head and "(" not in head
    return head.startswith(_PLAIN_READ_HEADS)


@dataclass(frozen=True, slots=True)
class _DatabaseIdentity:
    path: Path
    device: int
    inode: int

    @classmethod
    def read(cls, path: Path) -> _DatabaseIdentity:
        check_path(path)
        canonical = path.resolve(strict=True)
        stat = canonical.stat()
        return cls(canonical, stat.st_dev, stat.st_ino)

    def check(self) -> None:
        """Every use: one lstat of the database file itself (U2P-R-12, FIX-R19).

        A replaced file, or an ancestor replaced or redirected to another file, changes
        (device, inode). The ancestor walk of check_path stays where a path is bound to
        a handle: read() at owner creation and _open around each new connection. An
        ancestor redirected to this same file is therefore refused at binding only;
        every product owner holds its legacy connection open, so OPEN ancestors cannot
        be renamed or replaced on Windows. The final component keeps check_path's rules.
        """
        info = os.lstat(self.path)
        _final_component(info)
        if (info.st_dev, info.st_ino) != (self.device, self.inode):
            raise _LaneError("DATABASE_REPLACED")


def _final_component(info: os.stat_result) -> None:
    """check_path's rules for one existing component, from its lstat result."""
    if _stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
        raise ValidationError("Links and reparse points are not supported")
    if _stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
        raise ValidationError("Hard-linked files are not supported")
    if not (_stat.S_ISREG(info.st_mode) or _stat.S_ISDIR(info.st_mode)):
        raise ValidationError("Special files are not supported")


@dataclass(frozen=True, slots=True, repr=False, eq=False)
class _CaptureProof:
    issuer: object
    owner: object
    run: object
    capability: object
    thread: int


@dataclass(slots=True, weakref_slot=True, repr=False, eq=False)
class _Request:
    issuer: object
    ordinal: int
    kind: _Kind
    thread: int
    created: float
    deadline: float | None
    proof: _CaptureProof | None
    state: _State = "PENDING"
    held: list[tuple[str, object]] = field(default_factory=list)
    transaction_used: bool = False
    committed: bool = False


class _WriteCoordinator:
    """One atomic pending/grant queue for one physical DB and owner lifetime."""

    def __init__(
        self,
        identity: _DatabaseIdentity,
        *,
        capture_check: _CaptureCheck | None = None,
        outside: Callable[[], None] = lambda: None,
        clock: Callable[[], float] = monotonic,
    ) -> None:
        self.identity = identity
        self.nonce = object()
        self._capture_check = capture_check
        self._outside = outside
        self._clock = clock
        self._condition = threading.Condition(threading.Lock())
        self._next = 0
        self._requests: dict[int, _Request] = {}
        self._issued_requests: weakref.WeakSet[_Request] = weakref.WeakSet()
        self._proofs: dict[int, _CaptureProof] = {}
        self._active: _Request | None = None
        self._closing = False
        self._retired = False
        self._borrowers = 0
        self._owners: set[_DatabaseOwner] = set()
        self._owner_count = 0
        self._retire_mutex = threading.Lock()

    def capture_proof(self, owner: object, run: object, capability: object) -> _CaptureProof:
        self._outside()
        self.identity.check()
        check = self._capture_check
        # Authority code is never called while holding the queue mutex.
        if check is None or check(owner, run, capability) is not True:
            raise _LaneError("CAPTURE_BINDING_INVALID")
        proof = _CaptureProof(self.nonce, owner, run, capability, threading.get_ident())
        with self._condition:
            if self._closing:
                raise _LaneError("COORDINATOR_CLOSED")
            self._proofs[id(proof)] = proof
        return proof

    def return_capture_proof(self, proof: _CaptureProof) -> None:
        """Return this thread's unadmitted proof after request creation failed."""
        self._outside()
        with self._condition:
            if (
                type(proof) is not _CaptureProof
                or proof.issuer is not self.nonce
                or proof.thread != threading.get_ident()
                or self._proofs.get(id(proof)) is not proof
            ):
                raise _LaneError("CAPTURE_BINDING_INVALID")
            if any(request.proof is proof for request in self._requests.values()):
                raise _LaneError("LOWER_LEASE_STILL_HELD")
            del self._proofs[id(proof)]

    def _proof_valid(self, proof: _CaptureProof | None) -> bool:
        if type(proof) is not _CaptureProof:
            return False
        with self._condition:
            issued = self._proofs.get(id(proof)) is proof
        check = self._capture_check
        return (
            issued
            and proof.issuer is self.nonce
            and proof.thread == threading.get_ident()
            and check is not None
            and check(proof.owner, proof.run, proof.capability) is True
        )

    def request(
        self, kind: _Kind, *, deadline: float | None = None, proof: _CaptureProof | None = None
    ) -> _Request:
        self._outside()
        self.identity.check()
        if kind not in ("management", "job", "content", "capture"):
            raise _LaneError("REQUEST_CLASS_INVALID")
        if kind == "capture" and not self._proof_valid(proof):
            raise _LaneError("CAPTURE_BINDING_INVALID")
        if kind != "capture" and proof is not None:
            raise _LaneError("CAPTURE_CLASS_MISMATCH")
        now = self._clock()
        with self._condition:
            if self._closing:
                raise _LaneError("COORDINATOR_CLOSED")
            if proof is not None and any(
                r.proof is not None and r.proof.owner is proof.owner and r.proof.run is proof.run
                for r in self._requests.values()
            ):
                raise _LaneError("CAPTURE_ALREADY_PENDING")
            self._next += 1
            request = _Request(
                self.nonce, self._next, kind, threading.get_ident(), now, deadline, proof
            )
            self._requests[request.ordinal] = request
            self._issued_requests.add(request)
            self._condition.notify_all()
            return request

    def _check_locked(self, request: _Request, *, closing_ok: bool = False) -> None:
        if (
            type(request) is not _Request
            or request.issuer is not self.nonce
            or request.thread != threading.get_ident()
            or request not in self._issued_requests
        ):
            raise _LaneError("REQUEST_OWNER_INVALID")
        if self._closing and not closing_ok:
            raise _LaneError("COORDINATOR_CLOSED")
        if self._requests.get(request.ordinal) is not request:
            raise _LaneError("REQUEST_NOT_PENDING")

    def _check_capture(self, request: _Request) -> None:
        if request.kind != "capture":
            return
        try:
            valid = self._proof_valid(request.proof)
        except BaseException:
            self.cancel(request)
            raise
        if not valid:
            self.cancel(request)
            raise _LaneError("CAPTURE_BINDING_INVALID")

    def try_acquire(self, request: _Request) -> bool:
        self._outside()
        self.identity.check()
        with self._condition:
            self._check_locked(request)
            if request.state == "GRANTED":
                raise _LaneError("PERMIT_ALREADY_GRANTED")
        self._check_capture(request)
        now = self._clock()
        with self._condition:
            self._check_locked(request)
            if request.deadline is not None and now >= request.deadline:
                self._terminal_locked(request, "EXPIRED")
                raise _PermitExpired("PERMIT_EXPIRED")
            if request.state != "PENDING":
                raise _LaneError("REQUEST_NOT_PENDING")
            if self._active is not None:
                return False
            pending = [r for r in self._requests.values() if r.state == "PENDING"]
            capture = [r for r in pending if r.kind == "capture"]
            selected = min(capture or pending, key=lambda r: r.ordinal)
            if selected is not request:
                return False
            self._active = request
            request.state = "GRANTED"
            request.held.append(("D", self))
            return True

    def acquire(self, request: _Request, *, give_up: Callable[[], bool] | None = None) -> bool:
        """Wait for the grant; False only when ``give_up`` says so (still PENDING)."""
        while not self.try_acquire(request):
            if give_up is not None and give_up():
                return False
            self._outside()
            # No lower lease or root is held; notification does not change the deadline.
            with self._condition:
                self._condition.wait(0.01)
        return True

    def push(self, request: _Request, rank: str, resource: object) -> None:
        self._outside()
        with self._condition:
            self._check_locked(request)
            if self._active is not request or request.state != "GRANTED":
                raise _LaneError("PERMIT_REQUIRED")
            order = {"D": 0, "H": 1, "K": 2, "C": 3}
            if rank not in order or order[rank] <= order[request.held[-1][0]]:
                raise _LaneError("LOCK_RANK_INVALID")
            request.held.append((rank, resource))

    def pop(self, request: _Request, rank: str, resource: object) -> None:
        with self._condition:
            self._check_locked(request, closing_ok=True)
            if not request.held or request.held[-1] != (rank, resource):
                raise _LaneError("LEASE_RELEASE_ORDER")
            request.held.pop()

    def start_transaction(self, request: _Request) -> None:
        with self._condition:
            self._check_locked(request)
            if self._active is not request or request.transaction_used:
                raise _LaneError("TRANSACTION_REQUIRES_NEW_ADMISSION")
            request.transaction_used = True

    def committed(self, request: _Request) -> None:
        with self._condition:
            self._check_locked(request, closing_ok=True)
            request.committed = True

    def yield_permit(self, request: _Request) -> None:
        self._outside()
        with self._condition:
            self._check_locked(request, closing_ok=True)
            if self._active is not request or request.held != [("D", self)]:
                raise _LaneError("LOWER_LEASE_STILL_HELD")
            if request.committed:
                raise _LaneError("COMMITTED_REQUEST_CANNOT_REQUEUE")
            request.held.clear()
            self._active = None
            request.state = "PENDING"
            request.transaction_used = False
            self._condition.notify_all()

    def _terminal_locked(self, request: _Request, state: _State) -> None:
        if request.held and request.held != [("D", self)]:
            raise _LaneError("LOWER_LEASE_STILL_HELD")
        if self._active is request:
            self._active = None
        request.held.clear()
        request.state = state
        del self._requests[request.ordinal]
        if request.proof is not None:
            self._proofs.pop(id(request.proof), None)
        self._condition.notify_all()

    def finish(self, request: _Request) -> None:
        self._outside()
        with self._condition:
            self._check_locked(request, closing_ok=True)
            self._terminal_locked(request, "COMPLETE")

    def cancel(self, request: _Request) -> None:
        self._outside()
        with self._condition:
            if (
                type(request) is _Request
                and request in self._issued_requests
                and request.thread == threading.get_ident()
                and request.state == "CANCELLED"
            ):
                return
            self._check_locked(request, closing_ok=True)
            self._terminal_locked(request, "CANCELLED")

    def begin_close(self) -> None:
        self._outside()
        with self._condition:
            self._closing = True
            for request in tuple(self._requests.values()):
                if request.state == "PENDING":
                    self._terminal_locked(request, "CANCELLED")
            self._condition.notify_all()

    def loan_opened(self) -> None:
        with self._condition:
            if self._closing:
                raise _LaneError("COORDINATOR_CLOSED")
            self._borrowers += 1

    def loan_returned(self) -> None:
        with self._condition:
            self._borrowers -= 1
            self._condition.notify_all()

    def retire(self) -> None:
        """Retire only after the last independently owned connection pool closes."""
        self.begin_close()
        with self._retire_mutex:
            with self._condition:
                while self._active is not None or self._borrowers:
                    self._condition.wait()
                if self._owner_count:
                    raise _LaneError("LOWER_LEASE_STILL_HELD")
            with self._condition:
                self._retired = True
                self._proofs.clear()

    def owner_closed(self, owner: _DatabaseOwner) -> None:
        """A reference is returned once, only after that owner's actual close."""
        last = False
        with self._condition:
            if owner not in self._owners:
                return
            self._owners.remove(owner)
            self._owner_count -= 1
            if owner.authority_owner:
                self._capture_check = None
                self._outside = lambda: None
                self._proofs.clear()
            last = self._owner_count == 0
            if last:
                # Exclude new owners while final pending/drain retirement completes.
                self._closing = True
            self._condition.notify_all()
        if last:
            self.retire()

    def snapshot(self) -> tuple[tuple[int, str, str], ...]:
        with self._condition:
            return tuple((r.ordinal, r.kind, r.state) for r in self._requests.values())

    def observed(self) -> tuple[str, int]:
        """G09a a-2b1 S12 (seal addendum r8 R8-6): state and owner count, read only."""
        with self._condition:
            if self._retired:
                return "RETIRED", self._owner_count
            return ("CLOSING" if self._closing else "LIVE"), self._owner_count


_registry_lock = threading.Lock()
_coordinators: weakref.WeakValueDictionary[Path, _WriteCoordinator] = weakref.WeakValueDictionary()


def _coordinator_for(
    path: Path,
    *,
    capture_check: _CaptureCheck | None = None,
    outside: Callable[[], None] = lambda: None,
    clock: Callable[[], float] | None = None,
) -> _WriteCoordinator:
    """Sharing a physical permit grants no Library/deletion-history authority."""
    identity = _DatabaseIdentity.read(path)
    with _registry_lock:
        current = _coordinators.get(identity.path)
        if current is not None and not current._retired:
            if current.identity != identity:
                raise _LaneError("DATABASE_REPLACED")
            if capture_check is not None:
                with current._condition:
                    if (
                        current._capture_check is not None
                        and current._capture_check is not capture_check
                    ):
                        raise _LaneError("CAPTURE_ISSUER_ALREADY_BOUND")
                    current._capture_check = capture_check
                    current._outside = outside
                    if clock is not None:
                        current._clock = clock
            return current
        created = _WriteCoordinator(
            identity,
            capture_check=capture_check,
            outside=outside,
            clock=clock if clock is not None else monotonic,
        )
        _coordinators[identity.path] = created
        return created


@dataclass(frozen=True, slots=True)
class _CoordinatorObservation:
    """S12: ABSENT, LIVE, CLOSING or RETIRED; `quiescent` is retired or absent (for a-3)."""

    state: str
    owners: int

    @property
    def quiescent(self) -> bool:
        return self.state in ("ABSENT", "RETIRED")


def _observe(path: Path) -> _CoordinatorObservation:
    """G09a a-2b1 S12 (decisions D-2, seal addendum r8 R8-6): the coordinator of one database
    in this process, read only. It never creates, binds or changes a coordinator; a registered
    coordinator of another file identity (a replaced file) is ABSENT for this one."""
    try:
        identity = _DatabaseIdentity.read(path)
    except FileNotFoundError:
        return _CoordinatorObservation("ABSENT", 0)
    with _registry_lock:
        current = _coordinators.get(identity.path)
    if current is None or current.identity != identity:
        return _CoordinatorObservation("ABSENT", 0)
    state, owners = current.observed()
    return _CoordinatorObservation(state, owners)


class _RankGate:
    """Try-only H/K RW ownership. No upgrade and no blocking while D is held."""

    def __init__(self, coordinator: _WriteCoordinator, rank: Literal["H", "K"]) -> None:
        self.coordinator = coordinator
        self.rank = rank
        self._mutex = threading.Lock()
        self._readers: set[_Request] = set()
        self._writer: _Request | None = None

    def try_acquire(self, request: _Request, *, exclusive: bool = False) -> bool:
        if not self._mutex.acquire(blocking=False):
            return False
        try:
            if self._writer is not None or (exclusive and self._readers):
                return False
            if request in self._readers:
                raise _LaneError("RW_UPGRADE_OR_REENTRY")
            self.coordinator.push(request, self.rank, self)
            if exclusive:
                self._writer = request
            else:
                self._readers.add(request)
            return True
        finally:
            self._mutex.release()

    def release(self, request: _Request) -> None:
        with self._mutex:
            if self._writer is not request and request not in self._readers:
                raise _LaneError("RW_OWNER_INVALID")
            self.coordinator.pop(request, self.rank, self)
            if self._writer is request:
                self._writer = None
            else:
                self._readers.remove(request)


def _notes(primary: BaseException, secondary: list[BaseException]) -> None:
    for error in secondary:
        primary.add_note("secondary SQL cleanup error: " + type(error).__name__)


@dataclass
class _Slot:
    connection: sqlite3.Connection | None = None
    mutex: threading.Lock = field(default_factory=threading.Lock)
    native_debt: bool = False


class _CursorLoan:
    def __init__(self, loan: _ConnectionLoan, cursor: sqlite3.Cursor) -> None:
        self.loan = loan
        self.cursor = cursor
        self.closed = False

    def _check(self) -> None:
        self.loan._check()
        if self.closed:
            raise _LaneError("CURSOR_CLOSED")

    def fetchone(self) -> Any:
        self._check()
        return self.cursor.fetchone()

    def fetchall(self) -> list[Any]:
        self._check()
        return self.cursor.fetchall()

    def fetchmany(self, size: int = 1) -> list[Any]:
        self._check()
        return self.cursor.fetchmany(size)

    def __iter__(self) -> _CursorLoan:
        return self

    def __next__(self) -> Any:
        self._check()
        return next(self.cursor)

    @property
    def rowcount(self) -> int:
        self._check()
        return self.cursor.rowcount

    def close(self) -> None:
        if not self.closed:
            self.loan._check()
            self.cursor.close()
            self.closed = True


class _ConnectionLoan:
    def __init__(
        self, owner: _DatabaseOwner, lane: _Lane, request: _Request | None, slot: _Slot
    ) -> None:
        self.owner = owner
        self.lane = lane
        self.request = request
        self.slot = slot
        self.thread = threading.get_ident()
        self.depth = 1
        self.parent: _ConnectionLoan | None = None
        self.tx_depth = 0
        self.tx_request: _Request | None = None
        self.rollback_only = False
        self.closed = False
        self.cursors: list[_CursorLoan] = []
        # U2P-R-12: set only by _SQLAccess.execute's R read, right after its borrow whose
        # entry check just ran with no caller code since; the next _check consumes it.
        self.acquired_checked = False
        # U2P-R-12 (SR17-02..04): an R connection is kept idle only if every statement
        # this module ran on it was a plain read and its raw handle never left the
        # module (ContentStore/JobStore take it through _raw()).
        self.reusable = True

    def _raw(self) -> sqlite3.Connection:
        """The raw connection for a caller outside this module; never kept after it."""
        self.reusable = False
        return self._check()

    def _note(self, sql: str) -> None:
        if not _plain_read(sql):
            self.reusable = False

    def _check(self) -> sqlite3.Connection:
        self.owner.outside()
        if self.closed or self.thread != threading.get_ident():
            raise _LaneError("SQL_LOAN_OWNER_INVALID")
        if self.tx_depth and self.tx_request is not self.request:
            raise _LaneError("TRANSACTION_OWNER_MISMATCH")
        covered, self.acquired_checked = self.acquired_checked, False
        if not covered:
            self.owner.identity.check()
        connection = self.slot.connection
        if connection is None:
            raise _LaneError("SQL_CONNECTION_MISSING")
        return connection

    def execute(
        self, sql: str, parameters: Sequence[object] | dict[str, object] = ()
    ) -> _CursorLoan:
        self._note(sql)
        cursor = _CursorLoan(self, self._check().execute(sql, parameters))
        self.cursors.append(cursor)
        return cursor

    def executemany(self, sql: str, parameters: Iterable[Sequence[object]]) -> _CursorLoan:
        self._note(sql)
        cursor = _CursorLoan(self, self._check().executemany(sql, parameters))
        self.cursors.append(cursor)
        return cursor

    @property
    def in_transaction(self) -> bool:
        return self._check().in_transaction

    def set_authorizer(
        self, callback: Callable[[int, str | None, str | None, str | None, str | None], int] | None
    ) -> None:
        self._check().set_authorizer(callback)

    def set_trace_callback(self, callback: Callable[[str], object] | None) -> None:
        self._check().set_trace_callback(callback)

    def rollback(self) -> None:
        self._check().rollback()

    def _command(self, sql: str) -> None:
        cursor = self.execute(sql)
        cursor.close()

    @contextmanager
    def transaction_frame(self) -> Iterator[bool]:
        # Pure ownership bookkeeping: Library may enter this while holding root.
        # Native transaction state is not evidence of nested request ownership.
        if (
            self.closed
            or self.thread != threading.get_ident()
            or getattr(self.owner._local, "current", None) is not self
        ):
            raise _LaneError("SQL_LOAN_OWNER_INVALID")
        outer = self.tx_depth == 0
        if outer:
            self.tx_request = self.request
        elif self.tx_request is not self.request:
            raise _LaneError("TRANSACTION_OWNER_MISMATCH")
        self.tx_depth += 1
        try:
            yield outer
        finally:
            self.tx_depth -= 1
            if self.tx_depth == 0:
                self.tx_request = None

    @contextmanager
    def transaction(self) -> Iterator[_ConnectionLoan]:
        connection = self._check()
        with self.transaction_frame() as outer:
            if not outer:
                try:
                    yield self
                except BaseException:
                    self.rollback_only = True
                    raise
                return
            if self.request is not None:
                self.owner.coordinator.start_transaction(self.request)
            self.rollback_only = False
            try:
                self._command("BEGIN" if self.lane == "R" else "BEGIN IMMEDIATE")
                yield self
                if self.rollback_only:
                    raise _LaneError("TRANSACTION_ABORTED")
                connection.commit()
                if self.request is not None:
                    self.owner.coordinator.committed(self.request)
            except BaseException as primary:
                try:
                    if connection.in_transaction:
                        connection.rollback()
                except BaseException as secondary:
                    self.owner.cleanup_errors.append(secondary)
                    _notes(primary, [secondary])
                raise

    def release(self, primary: BaseException | None = None) -> None:
        self.owner.outside()
        # Replacement invalidates SQL, not the responsibility to close old handles.
        if self.closed or self.thread != threading.get_ident():
            raise _LaneError("SQL_LOAN_OWNER_INVALID")
        self.depth -= 1
        if self.depth:
            return
        errors: list[BaseException] = []
        for cursor in self.cursors:
            try:
                if not cursor.closed:
                    cursor.cursor.close()
                    cursor.closed = True
            except BaseException as error:
                errors.append(error)
        connection = self.slot.connection
        assert connection is not None
        # Retained native state is cleanup debt, never a nested transaction.
        # Logical target reconciliation cannot clear this connection-local debt.
        self.slot.native_debt = True
        try:
            if connection.in_transaction:
                connection.rollback()
            self.slot.native_debt = connection.in_transaction
            if self.slot.native_debt:
                raise _LaneError("TRANSACTION_CLEANUP_PENDING")
        except BaseException as error:
            errors.append(error)
        if self.lane == "R":
            # U2P-R-12: only a cleanly returned reader is kept; any body or cleanup
            # failure keeps the original close-and-debt path for this connection.
            retained = False
            if not errors and primary is None and self.reusable:
                try:
                    retained = self.owner._retain_reader(connection)
                except BaseException as error:
                    errors.append(error)
            if not retained:
                try:
                    connection.close()
                except BaseException as error:
                    errors.append(error)
                    self.owner.failed_readers.append(connection)
        if self.request is not None:
            self.owner.coordinator.pop(self.request, "C", self)
        self.closed = True
        self.slot.mutex.release()
        self.owner._returned(self)
        self.owner.cleanup_errors.extend(errors)
        if errors:
            if primary is not None:
                _notes(primary, errors)
            else:
                _notes(errors[0], errors[1:])
                raise errors[0]


class _DatabaseOwner:
    """Connection lifetimes underneath the existing Library OS owner lock.

    This object neither acquires nor releases that OS lock, nor issues history
    receipts. Stage-2 Library retirement must only follow successful close here.

    U2P-R-12: a cleanly returned R connection may stay idle (at most
    _READ_POOL_LIMIT) and be lent again. Loans, root release and close waiting
    are unchanged; a reused reader is reconfigured and revalidated on every loan.
    """

    _READ_POOL_LIMIT = 2

    def __init__(
        self,
        coordinator: _WriteCoordinator,
        *,
        legacy: sqlite3.Connection | None = None,
        expected_version: int | tuple[int, ...] = 1,
        original_timeout_ms: int = 5000,
        outside: Callable[[], None] = lambda: None,
        authority_owner: bool = False,
        preserve_native_timeout: bool = False,
        validate_read_version: bool = True,
    ) -> None:
        self.coordinator = coordinator
        self.identity = coordinator.identity
        self.expected_version = expected_version
        self.original_timeout_ms = original_timeout_ms
        self.outside = outside
        self.authority_owner = authority_owner
        self.validate_read_version = validate_read_version
        self.native_timeout_ms = original_timeout_ms if preserve_native_timeout else 0
        self._condition = threading.Condition(threading.Lock())
        self._close_mutex = threading.Lock()
        self._slots: dict[str, _Slot] = {"L": _Slot(legacy)}
        self._local = threading.local()
        self._active = 0
        self.state: Literal["OPEN", "CLOSING", "CLOSED"] = "OPEN"
        self.cleanup_errors: list[BaseException] = []
        self.failed_readers: list[sqlite3.Connection] = []
        # U2P-R-12: idle readonly connections, never loans; guarded by _condition.
        self._idle_readers: list[sqlite3.Connection] = []
        self.trace_callback: Callable[[str], object] | None = None
        if legacy is not None:
            self.outside()
            self.original_timeout_ms = self._scalar(legacy, "PRAGMA busy_timeout")
            if preserve_native_timeout:
                self.native_timeout_ms = self.original_timeout_ms
            self._configure(legacy, readonly=False)
            # Keep the caller-owned original connection's actual timeout. New
            # Library M/W and readonly lanes retain their bounded settings.
            legacy.execute(f"PRAGMA busy_timeout={self.original_timeout_ms}").close()
        with self.coordinator._condition:
            if self.coordinator._closing:
                raise _LaneError("COORDINATOR_CLOSED")
            self.coordinator._owners.add(self)
            self.coordinator._owner_count += 1

    @staticmethod
    def _scalar(connection: sqlite3.Connection, sql: str) -> Any:
        with _closing_cursor(connection.execute(sql)) as cursor:
            return cursor.fetchone()[0]

    def _configure(self, connection: sqlite3.Connection, *, readonly: bool) -> None:
        timeout = 0 if readonly else self.native_timeout_ms
        for sql in ("PRAGMA foreign_keys=ON", f"PRAGMA busy_timeout={timeout}"):
            connection.execute(sql).close()
        if readonly:
            connection.execute("PRAGMA query_only=ON").close()
        else:
            connection.execute("PRAGMA synchronous=FULL").close()
        if str(self._scalar(connection, "PRAGMA journal_mode")).lower() != "wal":
            raise _LaneError("DATABASE_NOT_WAL")
        if readonly and not self.validate_read_version:
            return
        version = self._scalar(connection, "PRAGMA user_version")
        versions = (
            (self.expected_version,)
            if isinstance(self.expected_version, int)
            else self.expected_version
        )
        if version not in versions:
            raise _LaneError("DATABASE_VERSION_INVALID")

    def _open(self, lane: _Lane) -> sqlite3.Connection:
        self.outside()
        # Binding a new handle by path: the whole path is walked before and after the
        # connect, then the cheap identity check compares the file itself (FIX-R19).
        check_path(self.identity.path)
        self.identity.check()
        readonly = lane == "R"
        connection = sqlite3.connect(
            self.identity.path.as_uri() + "?mode=ro" if readonly else self.identity.path,
            uri=readonly,
            timeout=0 if readonly else self.native_timeout_ms / 1000,
            check_same_thread=False,
            isolation_level=None,
        )
        try:
            self._configure(connection, readonly=readonly)
            check_path(self.identity.path)
            self.identity.check()
            legacy = self._slots["L"].connection
            if legacy is not None:
                connection.row_factory = legacy.row_factory
            if self.trace_callback is not None:
                connection.set_trace_callback(self.trace_callback)
            return connection
        except BaseException as primary:
            try:
                connection.close()
            except BaseException as secondary:
                self.cleanup_errors.append(secondary)
                _notes(primary, [secondary])
            raise

    def _idle_reader(self) -> sqlite3.Connection | None:
        with self._condition:
            if self.state != "OPEN" or not self._idle_readers:
                return None
            return self._idle_readers.pop()

    def _reuse_reader(self, connection: sqlite3.Connection) -> sqlite3.Connection:
        """The same settings and validation as _open, on the handle bound at its open.

        try_borrow has already checked identity before any statement here. The handle
        is never reopened by path, so _open's post-open identity check has nothing new
        to bind; every later statement is still preceded by the loan's own check.
        """
        self.outside()
        try:
            self._configure(connection, readonly=True)
            legacy = self._slots["L"].connection
            connection.row_factory = legacy.row_factory if legacy is not None else None
            connection.set_trace_callback(self.trace_callback)
            return connection
        except BaseException as primary:
            try:
                connection.close()
            except BaseException as secondary:
                self.failed_readers.append(connection)
                self.cleanup_errors.append(secondary)
                _notes(primary, [secondary])
            raise

    def _retain_reader(self, connection: sqlite3.Connection) -> bool:
        """Keep a clean, transaction-free reader idle; False means close it now."""
        if connection.in_transaction:
            return False
        connection.set_authorizer(None)
        connection.set_trace_callback(None)
        with self._condition:
            if self.state != "OPEN" or len(self._idle_readers) >= self._READ_POOL_LIMIT:
                return False
            self._idle_readers.append(connection)
            return True

    def try_borrow(
        self, lane: _Lane, request: _Request | None = None, *, _independent_read: bool = False
    ) -> _ConnectionLoan | None:
        self.outside()
        self.identity.check()
        if lane not in ("L", "M", "W", "R"):
            raise _LaneError("LANE_INVALID")
        current: _ConnectionLoan | None = getattr(self._local, "current", None)
        parent = None
        if current is not None:
            if _independent_read and lane == "R" and request is None:
                current._check()
                parent = current  # A real fresh readonly child; never a replacement writer view.
            else:
                if current.lane != lane or current.request is not request:
                    raise _LaneError("NESTED_LOAN_MISMATCH")
                current._check()
                current.depth += 1
                return current
        if lane != "R" and request is None:
            raise _LaneError("WRITE_LANE_REQUIRES_PERMIT")
        with self._condition:
            if self.state != "OPEN":
                raise _LaneError("DATABASE_OWNER_CLOSED")
            slot = _Slot() if lane == "R" else self._slots.setdefault(lane, _Slot())
            self._active += 1
        try:
            self.coordinator.loan_opened()
        except BaseException:
            with self._condition:
                self._active -= 1
                self._condition.notify_all()
            raise
        if not slot.mutex.acquire(blocking=False):
            self.coordinator.loan_returned()
            with self._condition:
                self._active -= 1
                self._condition.notify_all()
            return None
        loan = _ConnectionLoan(self, lane, request, slot)
        loan.parent = parent
        pushed = False
        try:
            if request is not None:
                self.coordinator.push(request, "C", loan)
                pushed = True
            if slot.connection is None:
                reader = self._idle_reader() if lane == "R" else None
                slot.connection = self._open(lane) if reader is None else self._reuse_reader(reader)
            if lane != "R":
                # No caller business SQL is exposed before prior debt is settled.
                # Always inspect actual native state, even if a previous flag was clear.
                slot.native_debt = True
                try:
                    if slot.connection.in_transaction:
                        slot.connection.rollback()
                    if slot.connection.in_transaction:
                        raise _LaneError("TRANSACTION_CLEANUP_PENDING")
                except BaseException as error:
                    self.cleanup_errors.append(error)
                    raise
                slot.native_debt = False
            self._local.current = loan
            return loan
        except BaseException:
            if pushed:
                assert request is not None
                self.coordinator.pop(request, "C", loan)
            slot.mutex.release()
            self.coordinator.loan_returned()
            with self._condition:
                self._active -= 1
                self._condition.notify_all()
            raise

    @contextmanager
    def borrow(self, lane: _Lane, request: _Request | None = None) -> Iterator[_ConnectionLoan]:
        loan = self.try_borrow(lane, request)
        if loan is None:
            raise _LaneError("CONNECTION_TRY_FAILED")
        primary: BaseException | None = None
        try:
            yield loan
        except BaseException as error:
            primary = error
            raise
        finally:
            loan.release(primary)

    @contextmanager
    def readonly_snapshot(self) -> Iterator[_ConnectionLoan]:
        """Fresh committed R even during a writer guard, with real owner lifetime.

        Ordinary borrow still rejects mismatched nested lanes. This child owns no
        D/C permit; its connection is readonly/timeout0 and closed before restoring
        the exact parent loan. Library.close waits for both actual loans.
        """
        loan = self.try_borrow("R", _independent_read=True)
        assert loan is not None  # A fresh R slot has no contending owner.
        primary: BaseException | None = None
        try:
            yield loan
        except BaseException as error:
            primary = error
            raise
        finally:
            loan.release(primary)

    def _returned(self, loan: _ConnectionLoan) -> None:
        assert self._local.current is loan
        self._local.current = loan.parent
        self.coordinator.loan_returned()
        with self._condition:
            self._active -= 1
            self._condition.notify_all()

    def mark_closing(self) -> None:
        self.outside()
        with self._condition:
            if self.state == "CLOSED":
                return
            self.state = "CLOSING"

    def close(self) -> None:
        self.outside()
        if getattr(self._local, "current", None) is not None:
            raise _LaneError("CLOSE_FROM_ACTIVE_OPERATION")
        self.mark_closing()
        self._close_native()
        self.coordinator.owner_closed(self)

    def _close_native(self) -> None:
        self.outside()
        with self._condition:
            if self.state != "CLOSED":
                self.state = "CLOSING"
        with self._close_mutex:
            with self._condition:
                while self._active:
                    self._condition.wait()
                if self.state == "CLOSED":
                    return
            errors: list[BaseException] = []
            # SR17-01: idle readonly readers close first, so the last read-write close
            # can still checkpoint and remove the WAL as it did without idle readers.
            with self._condition:
                idle, self._idle_readers = self._idle_readers, []
            unclosed: list[sqlite3.Connection] = []
            for connection in idle:
                try:
                    connection.close()
                except BaseException as error:
                    errors.append(error)
                    unclosed.append(connection)
            for slot in self._slots.values():
                with slot.mutex:
                    if slot.connection is not None:
                        try:
                            slot.connection.close()
                            slot.connection = None
                            slot.native_debt = False
                        except BaseException as error:
                            errors.append(error)
            for connection in tuple(self.failed_readers):
                try:
                    connection.close()
                    self.failed_readers.remove(connection)
                except BaseException as error:
                    errors.append(error)
            # Same debt as a failed reader close: retried by the next close().
            self.failed_readers.extend(unclosed)
            self.cleanup_errors.extend(errors)
            if errors:
                _notes(errors[0], errors[1:])
                raise errors[0]
            with self._condition:
                self.state = "CLOSED"
                self._condition.notify_all()


class _RowsCursor:
    """Materialized private facts; contains no connection or open cursor."""

    def __init__(self, rows: list[Any], rowcount: int = -1, lastrowid: int | None = None) -> None:
        self._rows = iter(rows)
        self.rowcount = rowcount
        self.lastrowid = lastrowid

    def fetchone(self) -> Any:
        return next(self._rows, None)

    def fetchall(self) -> list[Any]:
        return list(self._rows)

    def fetchmany(self, size: int = 1) -> list[Any]:
        values = []
        for _ in range(size):
            value = next(self._rows, None)
            if value is None:
                break
            values.append(value)
        return values

    def __iter__(self) -> Iterator[Any]:
        return self._rows

    def close(self) -> None:
        self._rows = iter(())


@contextmanager
def _bootstrap_write(path: Path, connection: sqlite3.Connection) -> Iterator[None]:
    """An unpublished constructor owns its native C, under the shared DB permit."""
    queue = _coordinator_for(path)
    request = queue.request("management")
    queue.acquire(request)
    cleanup_primary: BaseException | None = None
    try:
        try:
            yield
        except BaseException as primary:
            try:
                if connection.in_transaction:
                    connection.rollback()
            except BaseException as secondary:
                _notes(primary, [secondary])
            try:
                connection.close()
            except BaseException as secondary:
                _notes(primary, [secondary])
            raise
    except BaseException as body_error:
        cleanup_primary = body_error
        raise
    finally:
        try:
            if request.state in ("PENDING", "GRANTED"):
                queue.finish(request)
        except BaseException as secondary:
            if cleanup_primary is None:
                raise
            _notes(cleanup_primary, [secondary])


class _SQLAccess:
    """Execute a whole read and close its cursor before returning RAM facts.

    `run` owns the root release/reacquire fence. Write views already own D/H/K/C;
    read views borrow an independent R and close it before reacquiring root.
    This object is private and is never the public Job publisher connection.
    """

    def __init__(
        self,
        owner: _DatabaseOwner,
        run: Callable[[Callable[[], Any]], Any],
        *,
        loan: _ConnectionLoan | None = None,
        before_commit: Callable[[], object] = lambda: None,
    ) -> None:
        self.owner = owner
        self.run = run
        self.loan = loan
        self.before_commit = before_commit
        self.commit_attempted = False
        self.commit_returned = False

    @staticmethod
    def materialize(connection: sqlite3.Connection, sql: str, parameters: Any) -> _RowsCursor:
        with _closing_cursor(connection.execute(sql, parameters)) as cursor:
            rows = cursor.fetchall() if cursor.description is not None else []
            return _RowsCursor(rows, cursor.rowcount, cursor.lastrowid)

    def execute(self, sql: str, parameters: Any = ()) -> _RowsCursor:
        def operation() -> _RowsCursor:
            if self.loan is not None:
                if sql.strip().upper().startswith("BEGIN") and self.loan.request is not None:
                    self.owner.coordinator.start_transaction(self.loan.request)
                self.loan._note(sql)
                return self.materialize(self.loan._check(), sql, parameters)
            with self.owner.borrow("R") as loan:
                # One check per R read: borrow's own check just ran, then this statement.
                loan._note(sql)
                loan.acquired_checked = True
                return self.materialize(loan._check(), sql, parameters)

        result: _RowsCursor = self.run(operation)
        return result

    def executemany(self, sql: str, parameters: Iterable[Sequence[object]]) -> _RowsCursor:
        def operation() -> _RowsCursor:
            if self.loan is None:
                raise _LaneError("WRITE_LANE_REQUIRES_PERMIT")
            with _closing_cursor(self.loan._check().executemany(sql, parameters)) as cursor:
                return _RowsCursor([], cursor.rowcount, cursor.lastrowid)

        result: _RowsCursor = self.run(operation)
        return result

    @property
    def in_transaction(self) -> bool:
        loan = self.loan
        if loan is None:
            return False
        return bool(self.run(lambda: loan._check().in_transaction))

    def commit(self) -> None:
        if self.loan is None:
            return
        self.before_commit()
        self.commit_attempted = True

        def operation() -> None:
            assert self.loan is not None
            self.loan._check().commit()
            self.commit_returned = True
            if self.loan.request is not None:
                self.owner.coordinator.committed(self.loan.request)

        self.run(operation)

    def rollback(self) -> None:
        loan = self.loan
        if loan is not None:
            self.run(lambda: loan._check().rollback())
