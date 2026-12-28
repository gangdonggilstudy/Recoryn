"""G09a maintenance value types and the pure schema verdicts the stores share (a-2a).

The norm (g09 assembled §3) fixes these names and values. Dependencies: this package imports
only `recoryn.schema`, `recoryn.domain` (a-2b1: the exact StateConflict type that
`control_reason` reads) and the standard library; stores and security call it (contract I-13
amended by a-2 decisions r4: store -> maintenance, security -> maintenance). No function here
writes, locks or grants admission: a schema fact is never an owner, ACK or permit.
"""

from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

from recoryn import schema as _schema
from recoryn.domain import StateConflict
from recoryn.schema import ComponentFact

__all__ = [
    "ComponentFact",
    "ControlReason",
    "Completion",
    "CurrentDataInspection",
    "DatasetLayout",
    "Disposition",
    "EffectKind",
    "control_reason",
    "MaintenanceError",
    "OperationKind",
    "Phase",
    "RolePath",
    "SchemaInspection",
    "SchemaKind",
    "SchemaReason",
]


class SchemaKind(StrEnum):
    EMPTY = "EMPTY"
    KNOWN_LEGACY = "KNOWN_LEGACY"
    CURRENT = "CURRENT"
    INVALID = "INVALID"
    UNSUPPORTED = "UNSUPPORTED"
    INDETERMINATE = "INDETERMINATE"


class SchemaReason(StrEnum):
    NONE = "NONE"
    MIGRATION_REQUIRED = "MIGRATION_REQUIRED"
    SCHEMA_COMPONENT_MISMATCH = "SCHEMA_COMPONENT_MISMATCH"
    UNSUPPORTED_SCHEMA = "UNSUPPORTED_SCHEMA"
    SCHEMA_INSPECTION_UNAVAILABLE = "SCHEMA_INSPECTION_UNAVAILABLE"


class OperationKind(StrEnum):
    APPLY = "APPLY"
    ROLLBACK = "ROLLBACK"


class Phase(StrEnum):
    PREPARING = "PREPARING"
    IMAGE_VERIFIED = "IMAGE_VERIFIED"
    APPLYING = "APPLYING"
    VERIFYING = "VERIFYING"
    VERIFIED = "VERIFIED"


class Disposition(StrEnum):
    RUNNING = "RUNNING"
    NEEDS_RESUME = "NEEDS_RESUME"
    QUARANTINED = "QUARANTINED"
    RECONCILIATION_REQUIRED = "RECONCILIATION_REQUIRED"


class Completion(StrEnum):
    INCOMPLETE = "INCOMPLETE"
    COMPLETED = "COMPLETED"
    ROLLED_BACK = "ROLLED_BACK"


class ControlReason(StrEnum):
    """The closed cause of StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE") (seal addendum r7
    R7-1). It rides on the same exception instance; args stay (code,), never message text."""

    HEADER_CORRUPT = "HEADER_CORRUPT"
    HEADER_UNREADABLE = "HEADER_UNREADABLE"
    NAMESPACE_UNAVAILABLE = "NAMESPACE_UNAVAILABLE"


_CONTROL_UNAVAILABLE = "MAINTENANCE_CONTROL_UNAVAILABLE"
_REASON_ATTRIBUTE = "control_reason"


def control_reason(error: BaseException) -> ControlReason | None:
    """The cause of an exact StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE"); None otherwise."""
    if type(error) is not StateConflict or error.args != (_CONTROL_UNAVAILABLE,):
        return None
    reason = getattr(error, _REASON_ATTRIBUTE, None)
    return reason if type(reason) is ControlReason else None


class EffectKind(StrEnum):
    """The effect an admission permit covers (canonical §3 :827, a-2b)."""

    BIRTH = "BIRTH"
    WORK_ACCEPT = "WORK_ACCEPT"
    NETWORK_O = "NETWORK_O"
    NETWORK_WRITE = "NETWORK_WRITE"


_ERROR_CODES = frozenset(
    {
        "MIGRATION_REQUIRED",
        "UNSUPPORTED_SCHEMA",
        "SCHEMA_COMPONENT_MISMATCH",
        "MAINTENANCE_BUSY",
        "DB_BUSY",
        "MAINTENANCE_RESUME_REQUIRED",
        "MIGRATION_ROLLBACK_UNSAFE",
    }
)


class MaintenanceError(RuntimeError):
    """A closed maintenance outcome: only code, phase and disposition are ever shown."""

    def __init__(
        self, code: str, *, phase: Phase | None = None, disposition: Disposition | None = None
    ) -> None:
        if code not in _ERROR_CODES:
            raise ValueError("UNKNOWN_MAINTENANCE_CODE")
        if phase is not None and type(phase) is not Phase:
            raise ValueError("INVALID_MAINTENANCE_PHASE")
        if disposition is not None and type(disposition) is not Disposition:
            raise ValueError("INVALID_MAINTENANCE_DISPOSITION")
        super().__init__(code)
        self.code = code
        self.phase = phase
        self.disposition = disposition


@dataclass(frozen=True, slots=True)
class SchemaInspection:
    kind: SchemaKind
    reason: SchemaReason
    physical_version: int | None
    profile_id: str | None
    components: tuple[ComponentFact, ...]


_ROLES = ("library", "jobs", "content", "consent", "consent1-legacy", "cost")


@dataclass(frozen=True, slots=True)
class RolePath:
    role: str
    path: Path

    def __post_init__(self) -> None:
        if type(self.role) is not str or self.role not in _ROLES:
            raise ValueError("INVALID_LAYOUT_ROLE")
        if not isinstance(self.path, Path):
            raise ValueError("INVALID_LAYOUT_PATH")


@dataclass(frozen=True, slots=True)
class DatasetLayout:
    primary: Path
    roles: tuple[RolePath, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.primary, Path):
            raise ValueError("INVALID_LAYOUT_PATH")
        if type(self.roles) is not tuple or not self.roles:
            raise ValueError("INVALID_LAYOUT_ROLES")
        if any(type(item) is not RolePath for item in self.roles):
            raise ValueError("INVALID_LAYOUT_ROLES")
        names = [item.role for item in self.roles]
        if len(names) != len(set(names)):
            raise ValueError("DUPLICATE_LAYOUT_ROLE")


@dataclass(frozen=True, slots=True)
class CurrentDataInspection:
    """C0 facts only (no authority, no ACK). `maintenance` stays None until a durable
    maintenance operation exists (a-3)."""

    schemas: tuple[tuple[str, SchemaInspection], ...]
    maintenance: None = None


# --- shared pure verdicts (no write, no lock, no admission) ------------------------------------

# The classifier's read budgets for a store gate or a current-only inspection (rows, text bytes).
_BUDGET_ROWS = 1_000_000
_BUDGET_TEXT_BYTES = 1_000_000
_FORMAT_ROLE = {
    # "security": a security connection with no store role (addendum r4 R4-1): physical 0/1 as
    # BASE, and never REGISTERED (it holds no store component), so physical 2 is refused.
    "security": "security",
    "library": "library",
    "jobs": "jobs",
    "content": "content",
    "consent": "security",
    "consent1-legacy": "security",
    "cost": "security",
}
# A registered profile is REGISTERED for a store only when it holds that store's own component
# (a-2 seal addendum r3 R3-1, decisions r7 R1-01 option A); otherwise the store refuses.
_ROLE_COMPONENT = {
    "library": "library.core",
    "jobs": "jobs.core",
    "content": "content.core",
    "consent": "security.consent",
    "cost": "security.cost",
}


def _budgets() -> tuple[_schema._InventoryReadBudget, ...]:
    return tuple(_schema._InventoryReadBudget(_BUDGET_ROWS, _BUDGET_TEXT_BYTES) for _ in range(5))


def _owned(component: str) -> frozenset[tuple[str, str]]:
    for name, _version, _fingerprint, owned in _schema._CP_COMPONENTS:
        if name == component:
            return frozenset((obj, kind) for obj, kind in owned)
    raise RuntimeError("missing component definition")  # pragma: no cover - fixed table


def physical_version(connection: sqlite3.Connection) -> int:
    value = connection.execute("PRAGMA user_version").fetchone()[0]
    if type(value) is not int:
        raise ValueError("INVALID_PHYSICAL_VERSION")
    return value


def classify(connection: sqlite3.Connection) -> _schema._SchemaInspectionFacts | None:
    """a-1's read-only classifier with the maintenance read budgets (None: no named profile)."""
    return _schema._inspect_schema_with_legacy_jobs(connection, *_budgets())


def registry_fact(connection: sqlite3.Connection, role: str) -> str:
    """REGISTERED when the file is exactly a named current profile holding the role's component.

    Only physical 2 is classified (a-2 addendum r1 AQ-6); 0/1 is ABSENT without classifying.
    """
    component = _ROLE_COMPONENT.get(role) if type(role) is str else None
    if component is None or physical_version(connection) != 2:
        return "ABSENT"
    facts = classify(connection)
    if facts is None or facts.kind != "CURRENT":
        return "ABSENT"
    return "REGISTERED" if any(fact.name == component for fact in facts.components) else "ABSENT"


def open_versions(connection: sqlite3.Connection, role: str) -> tuple[int, ...]:
    """The physical versions this role may open on this file (D-6 via a-1's table)."""
    format_role = _FORMAT_ROLE.get(role) if type(role) is str else None
    if format_role is None:
        raise ValueError("INVALID_FORMAT_INPUT")
    version = physical_version(connection)
    if version >= 3 or version < 0:
        return ()
    return _schema._format_open_versions(format_role, registry_fact(connection, role))


def partial_evidence(connection: sqlite3.Connection) -> str | None:
    """P1 or P2 when the file holds a broken GS11 projection set (a-2 design r2 §2.4.2).

    P1: some of the eight `storage.projection` objects exist, or all eight with a wrong shape.
    P2: the projection is exact but `capture.health` (five owned objects) is absent or partial.
    None: no projection object at all (an older legacy profile), or both sets are whole.
    """
    present = frozenset(
        (str(name), str(kind))
        for kind, name in connection.execute(
            "SELECT type, name FROM main.sqlite_master WHERE type IN ('table','index','trigger')"
        )
    )
    projection = _owned("storage.projection")
    found = projection & present
    if not found:
        return None
    if found != projection:
        return "P1"
    try:
        exact = _schema.component_shape_wire(
            connection, "storage.projection"
        ) == _schema.expected_shape_wire("storage.projection", 1)
    except ValueError:
        exact = False
    if not exact:
        return "P1"
    health = _owned("capture.health")
    if len(health & present) < len(health):
        return "P2"
    return None
