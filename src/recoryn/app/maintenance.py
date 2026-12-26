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
from collections.abc import Callable
from contextlib import closing
from pathlib import Path

from recoryn import maintenance as _types
from recoryn.domain import ValidationError
from recoryn.maintenance import (
    CurrentDataInspection,
    DatasetLayout,
    Disposition,
    MaintenanceError,
    SchemaInspection,
    SchemaKind,
    SchemaReason,
)
from recoryn.storage.deletion_history import verify_history_files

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
