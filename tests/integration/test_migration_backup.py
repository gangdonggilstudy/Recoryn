"""G09a a-2a rows (seal build/g-p09a/a2/seal/case-space.md c813ee1a, addenda r1 3a066566,
r2 5b792f32 and r3 build/g-p09a/a2a/r2/seal-addendum-r3.md).

a-2a owns 186 rows: D OPEN 160, I OPEN 15, NW-01C..06C, C2-A01/A02/A06, ID-02/03, plus the
supplements PT-01..04, CP-01..05, NC-01, U2-01..03, U2-10, and addendum r3's RC-01..06 (a
registered file opens a store only when it holds that store's component), MAG-SEC-U, MAG-12/13
direct calls, MAG-20, MAG-69 and the C0 copy cleanup (outside the denominator). Every
expectation is a hand literal of the seal tables: the current-only entry (`inspect_current`)
and the general constructors. Cells whose oracle is "the same as BASE" carry the BASE values
measured once (build/g-p09a/a2a/work/cells-base.json); CURRENT2 and L/P/C x PARTIAL change by
design (seal §3.2). Seal addendum r2 (decisions r5, AQ-8): a shared L+CONS2+COST2 legacy file
has no named profile, so its current-only fact is INDETERMINATE (SD-A7).
"""

from __future__ import annotations

import hashlib
import itertools
import sqlite3
import threading
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.maintenance import MaintenanceFacade
from recoryn.domain import ValidationError
from recoryn.maintenance import DatasetLayout, RolePath
from tests import g09a_layouts as g

pytestmark = pytest.mark.integration

KL = ("KNOWN_LEGACY", "MIGRATION_REQUIRED")
CUR = ("CURRENT", "NONE")
UNS = ("UNSUPPORTED", "UNSUPPORTED_SCHEMA")
INV = ("INVALID", "SCHEMA_COMPONENT_MISMATCH")
IND = ("INDETERMINATE", "SCHEMA_INSPECTION_UNAVAILABLE")
OPEN = ("OPEN",)
LIB_REFUSED = ("ValidationError", "Unsupported library schema")
SEC_REFUSED = ("SecurityError", "UNSUPPORTED_SCHEMA")
CORRUPT_LIB = ("DatabaseError", "file is not a database")
CORRUPT_SEC = ("SecurityError", "SECURITY_STATE_UNAVAILABLE")
JOB_REFUSED = ("ValidationError", "unsupported library schema version")
CONTENT_REFUSED = ("ValidationError", "UNSUPPORTED_CONTENT_LIBRARY_SCHEMA")
# A refused general constructor changes nothing (addendum r3 R1-09; BASE measured every refusal
# cell empty, review r1 logs/side-basetree.json d98855cb). One BASE exception (addendum r1
# R1-4): CostLedger on S x PARTIAL detects the rollback after its connection opened WAL, so only
# that file's -wal/-shm may differ; the main file keeps its bytes.
WAL_ONLY = frozenset({"security.sqlite-wal", "security.sqlite-shm"})

# --- D OPEN 160 (norm 1103: layout x schema x action x requested_hook, right-fastest) ------

D_AXES = (
    ("L", "S", "P", "C"),
    ("LEGACY", "CURRENT2", "FUTURE3", "PARTIAL", "CORRUPT"),
    ("OPEN", "MIGRATE", "RESUME", "BACKUP", "RESTORE", "IMPORT"),
    (
        "BEFORE_PREFLIGHT",
        "AFTER_PREFLIGHT",
        "AFTER_DB_BACKUP",
        "DURING_DB_WRITE",
        "AFTER_DB_COMMIT",
        "AFTER_PAIRED_WITNESS_STAGED",
        "BEFORE_COMPLETE_MARKER",
        "AFTER_COMPLETE_MARKER",
    ),
)
D_ROWS = [
    (f"G09-D-{ordinal:04d}", layout, schema, hook)
    for ordinal, (layout, schema, action, hook) in enumerate(itertools.product(*D_AXES), 1)
    if action == "OPEN"
]

# (layout, schema) -> current-only (role -> (kind, reason[, profile])) (seal §3.2, AQ-8).
D_CURRENT: dict[tuple[str, str], dict[str, tuple[str, ...]]] = {
    ("L", "LEGACY"): {"library": KL},
    ("S", "LEGACY"): {"consent": KL, "cost": KL},
    ("P", "LEGACY"): {"library": KL, "consent": KL, "cost": KL},
    ("C", "LEGACY"): {"library": IND, "consent": IND, "cost": IND},  # addendum r2 R2-1 (AQ-8)
    ("L", "CURRENT2"): {"library": (*CUR, "F2_L")},
    ("S", "CURRENT2"): {"consent": (*CUR, "F2_S_CONS_COST2"), "cost": (*CUR, "F2_S_CONS_COST2")},
    ("P", "CURRENT2"): {
        "library": (*CUR, "F2_L"),
        "consent": (*CUR, "F2_S_CONS_COST2"),
        "cost": (*CUR, "F2_S_CONS_COST2"),
    },
    ("C", "CURRENT2"): {
        "library": (*CUR, "F2_L_CONS_COST2"),
        "consent": (*CUR, "F2_L_CONS_COST2"),
        "cost": (*CUR, "F2_L_CONS_COST2"),
    },
    ("L", "FUTURE3"): {"library": UNS},
    ("S", "FUTURE3"): {"consent": UNS, "cost": UNS},
    ("P", "FUTURE3"): {"library": UNS, "consent": UNS, "cost": UNS},
    ("C", "FUTURE3"): {"library": UNS, "consent": UNS, "cost": UNS},
    ("L", "PARTIAL"): {"library": INV},
    ("S", "PARTIAL"): {"consent": IND, "cost": IND},  # SD-A7
    ("P", "PARTIAL"): {"library": INV, "consent": KL, "cost": KL},
    ("C", "PARTIAL"): {"library": INV, "consent": INV, "cost": INV},
    ("L", "CORRUPT"): {"library": IND},
    ("S", "CORRUPT"): {"consent": IND, "cost": IND},
    ("P", "CORRUPT"): {"library": IND, "consent": IND, "cost": IND},
    ("C", "CORRUPT"): {"library": IND, "consent": IND, "cost": IND},
}
# (layout, schema) -> general constructors (seal §3.2; BASE-equal cells as measured on BASE).
D_GENERAL: dict[tuple[str, str], dict[str, tuple[str, ...]]] = {
    ("L", "LEGACY"): {"Library": OPEN},
    ("S", "LEGACY"): {"ConsentStore": OPEN, "CostLedger": OPEN},
    ("P", "LEGACY"): {"Library": OPEN, "ConsentStore": OPEN, "CostLedger": OPEN},
    ("C", "LEGACY"): {"Library": OPEN, "ConsentStore": OPEN, "CostLedger": OPEN},
    ("L", "CURRENT2"): {"Library": OPEN},
    ("S", "CURRENT2"): {"ConsentStore": OPEN, "CostLedger": OPEN},
    ("P", "CURRENT2"): {"Library": OPEN, "ConsentStore": OPEN, "CostLedger": OPEN},
    ("C", "CURRENT2"): {"Library": OPEN, "ConsentStore": OPEN, "CostLedger": OPEN},
    ("L", "FUTURE3"): {"Library": LIB_REFUSED},
    ("S", "FUTURE3"): {"ConsentStore": SEC_REFUSED, "CostLedger": SEC_REFUSED},
    ("P", "FUTURE3"): {
        "Library": LIB_REFUSED,
        "ConsentStore": SEC_REFUSED,
        "CostLedger": SEC_REFUSED,
    },
    ("C", "FUTURE3"): {
        "Library": LIB_REFUSED,
        "ConsentStore": SEC_REFUSED,
        "CostLedger": SEC_REFUSED,
    },
    ("L", "PARTIAL"): {"Library": LIB_REFUSED},
    ("S", "PARTIAL"): {
        "ConsentStore": OPEN,
        "CostLedger": ("SecurityError", "LEDGER_ROLLBACK_DETECTED"),
    },  # addendum r1 R1-4
    ("P", "PARTIAL"): {"Library": LIB_REFUSED, "ConsentStore": OPEN, "CostLedger": OPEN},
    ("C", "PARTIAL"): {
        "Library": LIB_REFUSED,
        "ConsentStore": SEC_REFUSED,
        "CostLedger": SEC_REFUSED,
    },
    ("L", "CORRUPT"): {"Library": CORRUPT_LIB},
    ("S", "CORRUPT"): {"ConsentStore": CORRUPT_SEC, "CostLedger": CORRUPT_SEC},
    ("P", "CORRUPT"): {
        "Library": CORRUPT_LIB,
        "ConsentStore": CORRUPT_SEC,
        "CostLedger": CORRUPT_SEC,
    },
    ("C", "CORRUPT"): {
        "Library": CORRUPT_LIB,
        "ConsentStore": CORRUPT_SEC,
        "CostLedger": CORRUPT_SEC,
    },
}


def layout_of(root: Path, layout: str) -> DatasetLayout:
    return DatasetLayout(
        root, tuple(RolePath(role, path) for role, path in g.role_paths(root, layout))
    )


def current_facts(root: Path, layout: str) -> dict[str, tuple[str, ...]]:
    result = MaintenanceFacade().inspect_current(layout_of(root, layout))
    facts: dict[str, tuple[str, ...]] = {}
    for role, inspection in result.schemas:
        fact: tuple[str, ...] = (inspection.kind.value, inspection.reason.value)
        if inspection.kind.value == "CURRENT":
            assert inspection.profile_id is not None
            fact = (*fact, inspection.profile_id)
        facts[role] = fact
    return facts


def physical(path: Path) -> int:
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        return int(connection.execute("PRAGMA user_version").fetchone()[0])
    finally:
        connection.close()


def registry(path: Path) -> list[tuple[object, ...]]:
    connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        rows = connection.execute("SELECT * FROM recoryn_schema_components ORDER BY component")
        maintenance = connection.execute("SELECT * FROM recoryn_maintenance")
        return [tuple(row) for row in rows] + [tuple(row) for row in maintenance]
    finally:
        connection.close()


@pytest.mark.parametrize(("row", "layout", "schema", "hook"), D_ROWS, ids=[r[0] for r in D_ROWS])
def test_schema_policy_case(tmp_path: Path, row: str, layout: str, schema: str, hook: str) -> None:
    """D OPEN: OPEN has no write step, so no requested hook is reached (norm 189); the cell
    (layout, schema) alone decides both entries, the same literal for all eight hooks."""
    root = tmp_path / "root"
    g.make(root, layout, schema)
    files = sorted({path.name for path in g.db_files(root, layout).values()})
    before = g.snapshot(root)

    assert current_facts(root, layout) == D_CURRENT[(layout, schema)]
    assert g.snapshot(root) == before  # C0: no new file, no byte change, any hook

    states = {name: g.schema_state(root / name) for name in files} if schema == "CURRENT2" else {}
    results = g.general_effects(root, layout)
    assert {store: result for store, (result, _) in results.items()} == D_GENERAL[(layout, schema)]
    for store, (result, effect) in results.items():
        if result == OPEN:
            continue
        if (layout, schema, store) == ("S", "PARTIAL", "CostLedger"):
            new, removed, changed = effect
            assert set(new) | set(removed) | set(changed) <= WAL_ONLY, effect
        else:
            assert effect == g.NO_EFFECT, (store, effect)  # a refusal changes nothing
    after = g.snapshot(root)
    refused = {
        name
        for store, result in D_GENERAL[(layout, schema)].items()
        if result != OPEN
        for name in [
            ("library.sqlite" if store == "Library" else g.db_files(root, layout)["security"].name)
        ]
    }
    opened = {
        name
        for store, result in D_GENERAL[(layout, schema)].items()
        if result == OPEN
        for name in [
            ("library.sqlite" if store == "Library" else g.db_files(root, layout)["security"].name)
        ]
    }
    for name in refused - opened:
        assert after[name] == before[name]  # a refused file keeps its bytes (CREATE 0, M02)
    if schema == "CURRENT2":
        golden = g.golden_profiles()
        for name in files:  # no management write: physical 2 and the registry stay
            profile = g.CURRENT_PROFILES[layout][name]
            rows = [tuple(row) for row in golden[profile]["expected_registry_rows"]]  # type: ignore[union-attr]
            assert physical(root / name) == 2
            assert registry(root / name) == [*rows, (1, g.INSTANCE, None, 0, "NORMAL", None)]
            assert g.schema_state(root / name) == states[name]  # schema unchanged (R3-7)
    if schema == "LEGACY":  # no implicit physical-2 activation
        assert all(physical(root / name) in (0, 1) for name in files)


# --- static audit: the collected a-2a ids are exactly the sealed ones ----------------------

SEALED_ID_SHA256 = {  # sha256 of the sorted canonical ids (seal rows-311-r1, a-2a)
    "D": "6b6eb3112c8ad225",
    "I": "fc68cd1f61389a5b",
    "NW": "11844f37ba194716",
    "C2-A": "e52c89010a9541af",
    "ID": "74bfd02e2df1d40d",
}


AUDIT_FUNCTIONS = {
    "D": "test_schema_policy_case",
    "I": "test_projection_source_matrix",
    "NW": "test_constructor_free_source_cut",
    "C2-A": "test_legacy_activation_contract",
    "ID": "test_constructor_physical_binding",
}


@pytest.fixture(scope="module")
def collected_ids() -> dict[str, list[str]]:
    """The row ids pytest actually collects from this module (a separate --collect-only run)."""
    import re
    import subprocess
    import sys

    module = Path(__file__).resolve()
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "pytest",
            "--collect-only",
            "-q",
            "-p",
            "no:cacheprovider",
            str(module),
        ],
        cwd=module.parents[2],
        capture_output=True,
        text=True,
        timeout=600,
        check=False,
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    found: dict[str, list[str]] = {}
    for line in proc.stdout.splitlines():
        match = re.fullmatch(r".*::(test_\w+)\[(.+)\]", line.strip())
        if match:
            found.setdefault(match.group(1), []).append(match.group(2))
    return found


def test_a2a_row_ids_match_the_seal(collected_ids: dict[str, list[str]]) -> None:
    ids = sorted(collected_ids[AUDIT_FUNCTIONS["D"]])
    assert len(ids) == len(set(ids)) == 160
    assert hashlib.sha256("\n".join(ids).encode()).hexdigest()[:16] == SEALED_ID_SHA256["D"]


# --- shared builders for the named rows ----------------------------------------------------


def add_session(root: Path) -> str:
    """One synthetic session in the library at `root` (the stores' own path)."""
    from recoryn import cli
    from recoryn.storage import Library

    with Library(root) as library:
        return str(cli._simulate(library, 0.2)["session_id"])


def drop(path: Path, *statements: str) -> None:
    connection = sqlite3.connect(path)
    try:
        for statement in statements:
            connection.execute(statement)
        connection.commit()
    finally:
        connection.close()


HEALTH_DROPS = (
    "DROP INDEX capture_health_event_order",
    "DROP INDEX capture_health_gap_phase",
    "DROP TABLE capture_health_events",
    "DROP TABLE capture_health_runs",
    "DROP TABLE capture_health_tracks",
)
ALL_PROJECTION_DROPS = (*g.PROJECTION_DROPS, "DROP TABLE storage_visible_sessions")


def corrupt_journal(root: Path, session_id: str) -> Path:
    """I5: rewrite the canonical journal entry in place (same length, directory stamp kept)."""
    entry = root / "deletion-journal" / f"{session_id}.json"
    data = bytearray(entry.read_bytes())
    data[0:1] = b"["
    with open(entry, "r+b") as handle:
        handle.write(data)
    return entry


# --- I OPEN 15 (norm 1114: projection_state x action x layout(L,P,C), right-fastest) -------

I_STATES = (
    "ABSENT",
    "VALID",
    "WRONG_EMPTY",
    "OLD_ROOT_EPOCH_CACHE_CALLBACK",
    "NORMAL_STAMP_CORRUPT_JOURNAL",
)
I_ROWS = [
    (f"G09-I-{1 + 15 * p + layout_index:03d}", state, layout)
    for p, state in enumerate(I_STATES)
    for layout_index, layout in enumerate(("L", "P", "C"))
]
# current-only per (state, layout): library-role fact; C is the shared legacy file (addendum r2).
I_CURRENT = {
    ("ABSENT", "L"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G0"),
    ("ABSENT", "P"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G0"),
    ("ABSENT", "C"): IND,
    ("VALID", "L"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G3"),
    ("VALID", "P"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G3"),
    ("VALID", "C"): IND,
    ("WRONG_EMPTY", "L"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G3"),
    ("WRONG_EMPTY", "P"): ("KNOWN_LEGACY", "MIGRATION_REQUIRED", "LEGACY_LIBRARY_H3G3"),
    ("WRONG_EMPTY", "C"): IND,
    ("OLD_ROOT_EPOCH_CACHE_CALLBACK", "L"): (
        "KNOWN_LEGACY",
        "MIGRATION_REQUIRED",
        "LEGACY_LIBRARY_H3G3",
    ),
    ("OLD_ROOT_EPOCH_CACHE_CALLBACK", "P"): (
        "KNOWN_LEGACY",
        "MIGRATION_REQUIRED",
        "LEGACY_LIBRARY_H3G3",
    ),
    ("OLD_ROOT_EPOCH_CACHE_CALLBACK", "C"): IND,
}


def library_fact(root: Path, layout: str) -> tuple[str, ...]:
    result = MaintenanceFacade().inspect_current(layout_of(root, layout))
    inspection = dict(result.schemas)["library"]
    fact: tuple[str, ...] = (inspection.kind.value, inspection.reason.value)
    if inspection.profile_id is not None:
        fact = (*fact, inspection.profile_id)
    return fact


def visible(root: Path) -> list[str]:
    connection = sqlite3.connect((root / "library.sqlite").as_uri() + "?mode=ro", uri=True)
    try:
        return [
            row[0] for row in connection.execute("SELECT session_id FROM storage_visible_sessions")
        ]
    finally:
        connection.close()


@pytest.mark.parametrize(("row", "state", "layout"), I_ROWS, ids=[r[0] for r in I_ROWS])
def test_projection_source_matrix(tmp_path: Path, row: str, state: str, layout: str) -> None:
    from recoryn.maintenance import Disposition, MaintenanceError
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, layout)
    session = add_session(root)
    library_db = root / "library.sqlite"
    if state == "ABSENT":
        drop(library_db, *ALL_PROJECTION_DROPS)
    elif state == "WRONG_EMPTY":
        drop(library_db, "DELETE FROM storage_visible_sessions")
    elif state == "NORMAL_STAMP_CORRUPT_JOURNAL":
        with Library(root) as library:
            library.delete_session(session)
        entry = corrupt_journal(root, session)
    old: Library | None = None
    if state == "OLD_ROOT_EPOCH_CACHE_CALLBACK":
        # The old epoch of this same root (addendum r3 R1-04): opened, registered its callback
        # and stamp, closed; the object stays referenced while the new epoch opens here.
        old = Library(root)
        old.close()
    try:
        before = g.snapshot(root)
        if state == "NORMAL_STAMP_CORRUPT_JOURNAL":
            with pytest.raises(MaintenanceError) as caught:  # SD-A10
                MaintenanceFacade().inspect_current(layout_of(root, layout))
            assert (caught.value.code, caught.value.phase, caught.value.disposition) == (
                "MAINTENANCE_RESUME_REQUIRED",
                None,
                Disposition.QUARANTINED,
            )
        else:
            assert library_fact(root, layout) == I_CURRENT[(state, layout)]
        assert g.snapshot(root) == before  # current-only: no write, no new file

        if state == "NORMAL_STAMP_CORRUPT_JOURNAL":
            journal = entry.read_bytes()
            for defer in (False, True):  # decisions r3 S4: both constructors
                with Library(root, defer_history=defer) as library:
                    assert library.verify_deletion_history(fresh=True) == {
                        "status": "UNAVAILABLE",
                        "code": "DELETION_HISTORY_UNAVAILABLE",
                    }
                    with pytest.raises(ValidationError) as refused:
                        library.check_management_history()
                    assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
            assert entry.read_bytes() == journal  # no normalization, no empty journal
            return
        with Library(root) as library:
            if state == "OLD_ROOT_EPOCH_CACHE_CALLBACK":
                # No callback/stamp of the open old root is reused: its own authority and a
                # fresh full verification of its own journal.
                from recoryn.storage import _coordination

                assert old is not None
                assert library._authority is not old._authority
                bound = [ref() for ref in _coordination._intent_checks.values()]
                owners = [getattr(method, "__self__", None) for method in bound]
                assert any(owner is library for owner in owners)  # the new epoch's callback
                assert all(owner is not old for owner in owners)  # none of the old epoch's
                assert library.verify_deletion_history(fresh=True) != {
                    "status": "UNAVAILABLE",
                    "code": "DELETION_HISTORY_UNAVAILABLE",
                }
        if state in ("ABSENT", "WRONG_EMPTY", "VALID", "OLD_ROOT_EPOCH_CACHE_CALLBACK"):
            assert visible(root) == [session]  # GS11 rebuilt by the general open (BASE)
    finally:
        del old  # the old epoch was closed before the new one opened


# --- NW-01C..06C (norm 507-512, AM-4 on 05C) -------------------------------------------------


def wal_cut(source: Path, target: Path, *statements: str) -> None:
    """A stopped cut whose last commit sits only in the WAL: copy main+WAL, never the SHM."""
    import shutil

    shutil.copytree(source, target, ignore=shutil.ignore_patterns("*-shm", "*-wal"))
    holder = sqlite3.connect(source / "library.sqlite")
    try:
        holder.execute("PRAGMA wal_autocheckpoint=0")
        for statement in statements:
            holder.execute(statement)
        holder.commit()
        shutil.copyfile(source / "library.sqlite", target / "library.sqlite")
        shutil.copyfile(source / "library.sqlite-wal", target / "library.sqlite-wal")
    finally:
        holder.close()


def _nw_01c(tmp_path: Path) -> None:
    """G09a-X-NW-01C: no source root: nothing to inspect, nothing created."""
    root = tmp_path / "absent"
    result = MaintenanceFacade().inspect_current(layout_of(root, "P"))
    assert {role: (i.kind.value, i.reason.value) for role, i in result.schemas} == {
        "library": IND,
        "consent": IND,
        "cost": IND,
    }
    assert sorted(p.name for p in tmp_path.iterdir()) == []


def _nw_wal(tmp_path: Path, row: str) -> None:
    """02C: a future version only in the WAL is read (UNSUPPORTED, never main-only).
    03C: a stopped current-2 cut with its commit in the WAL reads as exact CURRENT."""
    source, root = tmp_path / "source", tmp_path / "root"
    g.build_legacy(source, "L")
    if row == "G09a-X-NW-02C":
        wal_cut(source, root, "PRAGMA user_version=3")
        expected: tuple[str, ...] = UNS
    else:
        golden = g.golden_profiles()["F2_L"]["expected_registry_rows"]
        assert isinstance(golden, list)
        statements = [
            *g.MGMT_DDL.split(";\n"),
            *(
                "INSERT INTO recoryn_schema_components VALUES ('{}',{},'{}','{}')".format(*r)
                for r in golden
            ),
            f"INSERT INTO recoryn_maintenance VALUES (1,'{g.INSTANCE}',NULL,0,'NORMAL',NULL)",
            "PRAGMA user_version=2",
        ]
        wal_cut(source, root, *statements)
        expected = (*CUR, "F2_L")
    assert (root / "library.sqlite-wal").exists() and not (root / "library.sqlite-shm").exists()
    before = g.snapshot(root)
    assert library_fact(root, "L") == expected
    assert g.snapshot(root) == before  # no SHM, lock, checkpoint or byte change


def _nw_04c(tmp_path: Path) -> None:
    """G09a-X-NW-04C: a live writer holds a WAL transaction: BUSY, the writer untouched."""
    from recoryn.maintenance import MaintenanceError

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    writer = sqlite3.connect(root / "library.sqlite", isolation_level=None)
    try:
        writer.execute("BEGIN IMMEDIATE")
        writer.execute("INSERT OR IGNORE INTO storage_catalog_meta VALUES(1,0)")
        names = sorted(p.name for p in root.iterdir())
        main = (root / "library.sqlite").read_bytes()
        with pytest.raises(MaintenanceError) as caught:
            MaintenanceFacade().inspect_current(layout_of(root, "L"))
        assert (caught.value.code, caught.value.phase, caught.value.disposition) == (
            "MAINTENANCE_BUSY",
            None,
            None,
        )
        assert sorted(p.name for p in root.iterdir()) == names  # the live -shm is never read
        assert (root / "library.sqlite").read_bytes() == main
        writer.execute("COMMIT")  # the writer was neither killed nor rolled back
    finally:
        writer.close()


def _nw_05c(tmp_path: Path) -> None:
    """G09a-X-NW-05C + AM-4: a normal legacy set without lock files: MIGRATION_REQUIRED facts,
    no lock file created, no "not in use" verdict, no exclusivity claim."""
    root = tmp_path / "root"
    g.build_legacy(root, "P")
    for name in (".writer.lock", "security.sqlite.security-lock"):
        (root / name).unlink()
    before = g.snapshot(root)
    result = MaintenanceFacade().inspect_current(layout_of(root, "P"))
    assert {role: (i.kind.value, i.reason.value) for role, i in result.schemas} == {
        "library": KL,
        "consent": KL,
        "cost": KL,
    }
    assert g.snapshot(root) == before  # AM-4 (1): no .writer.lock / .security-lock created
    assert result.maintenance is None  # AM-4 (2): no "not in use" verdict
    assert type(result).__dataclass_fields__.keys() == {"schemas", "maintenance"}
    words = repr(result).upper()
    assert not any(w in words for w in ("EXCLUSIVE", "LOCKED", "ADMITTED", "PERMIT"))  # AM-4 (3)


def _nw_06c(tmp_path: Path) -> None:
    """G09a-X-NW-06C: an actor replaces main during the TEMP copy: no snapshot is adopted, the
    actor's file is kept as it is, nothing is restored or created."""
    root, other = tmp_path / "root", tmp_path / "other"
    g.build_legacy(root, "L")
    g.build_legacy(other, "L")
    replacement = (other / "library.sqlite").read_bytes()

    def swap() -> None:
        (root / "library.sqlite").unlink()
        (root / "library.sqlite").write_bytes(replacement)

    names = sorted(p.name for p in root.iterdir())
    result = MaintenanceFacade(_after_copy=swap).inspect_current(layout_of(root, "L"))
    assert {role: (i.kind.value, i.reason.value) for role, i in result.schemas} == {"library": IND}
    assert (root / "library.sqlite").read_bytes() == replacement
    assert sorted(p.name for p in root.iterdir()) == names


NW_ROWS = [f"G09a-X-NW-0{n}C" for n in range(1, 7)]


@pytest.mark.parametrize("row", NW_ROWS)
def test_constructor_free_source_cut(tmp_path: Path, row: str) -> None:
    if row == "G09a-X-NW-01C":
        _nw_01c(tmp_path)
    elif row in ("G09a-X-NW-02C", "G09a-X-NW-03C"):
        _nw_wal(tmp_path, row)
    elif row == "G09a-X-NW-04C":
        _nw_04c(tmp_path)
    elif row == "G09a-X-NW-05C":
        _nw_05c(tmp_path)
    else:
        _nw_06c(tmp_path)


# --- C2-A01/A02/A06 (norm 1124, 1125, 1129) ------------------------------------------------


@pytest.mark.parametrize("row", ["G09a-C2-A01", "G09a-C2-A02", "G09a-C2-A06"])
def test_legacy_activation_contract(tmp_path: Path, row: str) -> None:
    from recoryn.content import ContentStore
    from recoryn.jobs import JobStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    if row == "G09a-C2-A01":  # a general call on a normal legacy 1: kept, no implicit 2
        g.build_legacy(root, "L")
        session = add_session(root)
        with Library(root) as library:
            assert [s.session_id for s in library.list_sessions()] == [session]
        assert physical(root / "library.sqlite") == 1
    elif row == "G09a-C2-A02":  # a general empty store: the per-store 0/1 contract, no registry
        with Library(root) as library:
            ContentStore(library).close()
        JobStore(root / "library.sqlite").close()
        assert physical(root / "library.sqlite") == 1
        jobs_only = tmp_path / "jobs.sqlite"
        JobStore(jobs_only).close()
        assert physical(jobs_only) == 0
        for path in (root / "library.sqlite", jobs_only):
            connection = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
            try:
                names = {r[0] for r in connection.execute("SELECT name FROM sqlite_master")}
            finally:
                connection.close()
            assert not names & {"recoryn_schema_components", "recoryn_maintenance"}
    else:  # current-only on legacy: MIGRATION_REQUIRED, no store created
        g.build_legacy(root, "L")
        before = g.snapshot(root)
        assert library_fact(root, "L") == (*KL, "LEGACY_LIBRARY_H3G3")
        assert g.snapshot(root) == before


# --- ID-02/03 (norm 1204, 1205; decisions r6) ----------------------------------------------


@pytest.mark.parametrize(
    ("row", "literal"),
    [
        ("G09a-X-ID-01", None),
        ("G09a-X-ID-02", {"st_mode": 0o100644, "st_nlink": 2, "st_file_attributes": 0}),
        ("G09a-X-ID-03", {"st_mode": 0o100644, "st_nlink": 1, "st_file_attributes": 1024}),
        ("G09a-X-ID-04", None),
        ("G09a-X-ID-05", None),
    ],
    ids=["G09a-X-ID-01", "G09a-X-ID-02", "G09a-X-ID-03", "G09a-X-ID-04", "G09a-X-ID-05"],
)
def test_constructor_physical_binding(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: str, literal: dict[str, int] | None
) -> None:
    if literal is None:  # the a-2b1 rows (canonical :1203, :1206, :1207)
        _physical_binding_b1(tmp_path, monkeypatch, row)
        return
    import types

    import recoryn.jobs as jobs_module
    from recoryn.jobs import JobStore
    from recoryn.security import SecurityError

    target = tmp_path / "library.sqlite"
    seen: list[Path] = []

    def adapter(path: Path) -> object:  # independent read-only stat literal for the target
        seen.append(path)
        if path == target:
            return types.SimpleNamespace(**literal)
        return Path.lstat(path)

    monkeypatch.setattr(jobs_module, "_path_lstat", adapter)
    before = sorted(p.name for p in tmp_path.iterdir())
    with pytest.raises(SecurityError) as caught:
        JobStore(target)
    assert caught.value.args == ("UNSAFE_PATH",)
    assert target in seen
    assert sorted(p.name for p in tmp_path.iterdir()) == before  # first effect 0


# --- supplements outside the denominator (design r2 §2.4.5, r1 §3) --------------------------


def test_pt01_partial_projection_refuses_every_store_of_the_file(tmp_path: Path) -> None:
    from recoryn.content import ContentStore
    from recoryn.jobs import JobStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.make(root, "L", "PARTIAL")
    before = g.snapshot(root)
    assert library_fact(root, "L") == INV
    assert g.outcome(lambda: Library(root).close()) == LIB_REFUSED
    assert g.outcome(lambda: JobStore(root / "library.sqlite").close()) == (
        "ValidationError",
        "unsupported library schema version",
    )
    assert g.snapshot(root)["library.sqlite"] == before["library.sqlite"]
    # Content takes an open Library: the file turns partial under it, then Content refuses.
    fine = tmp_path / "fine"
    g.build_legacy(fine, "L")
    with Library(fine) as library:
        drop(fine / "library.sqlite", *g.PROJECTION_DROPS)
        assert g.outcome(lambda: ContentStore(library).close()) == (
            "ValidationError",
            "UNSUPPORTED_CONTENT_LIBRARY_SCHEMA",
        )


@pytest.mark.parametrize("row", ["PT-02", "PT-03", "PT-04"])
def test_pt_broken_projection_or_health(tmp_path: Path, row: str) -> None:
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    db = root / "library.sqlite"
    if row == "PT-02":  # all eight objects, CHECK(singleton=1) gone
        drop(
            db,
            "DROP TABLE storage_catalog_meta",
            "CREATE TABLE storage_catalog_meta (singleton INTEGER PRIMARY KEY, version INTEGER NOT NULL)",
            "INSERT INTO storage_catalog_meta VALUES(1,0)",
        )
    elif row == "PT-03":  # projection exact, health absent (a-1 H22)
        drop(db, *HEALTH_DROPS)
    else:  # projection exact, health partial
        drop(db, "DROP TABLE capture_health_tracks")
    before = g.snapshot(root)
    assert library_fact(root, "L") == INV
    assert g.snapshot(root) == before
    assert g.outcome(lambda: Library(root).close()) == LIB_REFUSED
    assert g.snapshot(root)["library.sqlite"] == before["library.sqlite"]  # CREATE 0


def test_cp01_named_core_only_legacy_opens_as_base(tmp_path: Path) -> None:
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    drop(root / "library.sqlite", *ALL_PROJECTION_DROPS, *HEALTH_DROPS)
    before = g.snapshot(root)
    assert library_fact(root, "L") == (*KL, "LEGACY_LIBRARY_H0G0")
    assert g.snapshot(root) == before
    assert g.outcome(lambda: Library(root).close()) == OPEN
    assert physical(root / "library.sqlite") == 1


def test_cp02_content_only_file_opens_as_base(tmp_path: Path) -> None:
    from recoryn.content import ContentStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    with Library(root) as library:
        ContentStore(library).close()
    connection = sqlite3.connect(root / "library.sqlite")
    try:
        names = [
            r[0]
            for r in connection.execute(
                "SELECT name FROM sqlite_master WHERE type IN ('table','trigger','index') "
                "AND name NOT LIKE 'sqlite_%' AND name NOT LIKE 'content_%'"
            )
        ]
        for name in names:
            kind = connection.execute(
                "SELECT type FROM sqlite_master WHERE name=?", (name,)
            ).fetchone()
            if kind is not None:
                connection.execute(f"DROP {kind[0].upper()} IF EXISTS {name}")
        connection.commit()
    finally:
        connection.close()
    before = g.snapshot(root)
    assert library_fact(root, "L") == IND  # SD-A7 (a-1 H06: no named profile)
    assert g.snapshot(root) == before
    with Library(root) as library:
        ContentStore(library).close()


G1U_UNTYPED_DDL = (  # a-1 D28 hand literal (UNTYPED8_FIRST3_PK, norm 1229)
    "CREATE TABLE security_grants(provider, endpoint, data_type, grant_id, generation, epoch, "
    "expires, allowed, PRIMARY KEY(provider,endpoint,data_type))"
)


def test_cp03_shared_g1u_only_opens_as_base_and_is_not_current(
    tmp_path: Path, request: pytest.FixtureRequest
) -> None:
    """CP-03 (C, L_G1U_ONLY): the general constructors open as BASE does (measured once); the
    current-only fact writes nothing, admits nothing and is not CURRENT. Its kind is recorded
    only (a-1 SD-3 stays open)."""
    from recoryn.security import ConsentStore, CostLedger
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    drop(root / "library.sqlite", G1U_UNTYPED_DDL)
    before = g.snapshot(root)
    result = MaintenanceFacade().inspect_current(layout_of(root, "C"))
    assert g.snapshot(root) == before
    kinds = {role: i.kind.value for role, i in result.schemas}
    assert "CURRENT" not in kinds.values()
    request.node.user_properties.append(("cp03_kinds", repr(sorted(kinds.items()))))
    db = root / "library.sqlite"
    assert g.outcome(lambda: Library(root).close()) == OPEN
    assert g.outcome(lambda: ConsentStore(db).close()) == OPEN
    assert g.outcome(lambda: CostLedger(db).close()) == OPEN


def test_cp04_partial_security_cost_is_base(tmp_path: Path) -> None:
    root = tmp_path / "root"
    g.make(root, "S", "PARTIAL")
    assert current_facts(root, "S") == {"consent": IND, "cost": IND}
    assert g.general(root, "S") == D_GENERAL[("S", "PARTIAL")]


def test_cp05_wrong_content_trigger_is_invalid_and_opens_as_base(tmp_path: Path) -> None:
    from recoryn.content import ContentStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    with Library(root) as library:
        ContentStore(library).close()
    connection = sqlite3.connect(root / "library.sqlite")
    try:
        name, sql = connection.execute(
            "SELECT name, sql FROM sqlite_master WHERE type='trigger' AND sql LIKE "
            "'%BEFORE UPDATE ON content_revisions%'"
        ).fetchone()
        assert sql.count("BEFORE UPDATE ON content_revisions") == 1
        connection.execute(f"DROP TRIGGER {name}")
        connection.execute(
            sql.replace("BEFORE UPDATE ON content_revisions", "AFTER UPDATE ON content_revisions")
        )
        connection.commit()
    finally:
        connection.close()
    before = g.snapshot(root)
    assert library_fact(root, "L") == INV
    assert g.snapshot(root) == before
    with Library(root) as library:
        ContentStore(library).close()


def test_nc01_registered_two_without_a_projection_table_is_refused(tmp_path: Path) -> None:
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.make(root, "L", "CURRENT2")
    drop(root / "library.sqlite", "DROP TABLE storage_pending_deletions")
    before = g.snapshot(root)
    assert library_fact(root, "L") == INV
    assert g.snapshot(root) == before
    assert g.outcome(lambda: Library(root).close()) == LIB_REFUSED
    assert g.snapshot(root)["library.sqlite"] == before["library.sqlite"]


U2_PROFILE = {"U2-01 Library": "F2_L", "U2-02 JobStore": "F2_LJ", "U2-03 ContentStore": "F2_LC"}
OPEN_LIBRARY_INDEX = frozenset({"library.sqlite-shm"})


def assert_refusal_effect(store: str, effect: g.Effect) -> None:
    """A refused store writes nothing. A ContentStore is built on an open Library whose own
    read refreshes that Library's WAL index (-shm); the main file and -wal stay as they were."""
    if store.endswith("ContentStore"):
        new, removed, changed = effect
        assert (new, removed) == ((), ()) and set(changed) <= OPEN_LIBRARY_INDEX, effect
    else:
        assert effect == g.NO_EFFECT, effect


@pytest.mark.parametrize("store", ["U2-01 Library", "U2-02 JobStore", "U2-03 ContentStore"])
@pytest.mark.parametrize("state", ["legacy1", "registered2", "unregistered2"])
def test_u2_format_call_sites(tmp_path: Path, store: str, state: str) -> None:
    """U2-01..03 (addendum r3 R3-1): the registered positive is the store's own profile
    (F2_L, F2_LJ, F2_LC); a refusal changes nothing; an opening keeps the schema."""
    from recoryn.content import ContentStore
    from recoryn.jobs import JobStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    if state == "legacy1":
        g.make(root, "L", "LEGACY")
        db = root / "library.sqlite"
    else:
        db = g.make_profile(root, U2_PROFILE[store])
    before = g.schema_state(db)
    if store.endswith("ContentStore"):
        with Library(root) as library:
            if state == "unregistered2":
                drop(db, "DELETE FROM recoryn_schema_components")
                before = g.schema_state(db)
            result, effect = g.effects(root, lambda: ContentStore(library).close())
        refused: tuple[str, ...] = CONTENT_REFUSED
    else:
        if state == "unregistered2":
            drop(db, "DELETE FROM recoryn_schema_components")
            before = g.schema_state(db)
        if store.endswith("Library"):
            result, effect = g.effects(root, lambda: Library(root).close())
            refused = LIB_REFUSED
        else:
            result, effect = g.effects(root, lambda: JobStore(db).close())
            refused = JOB_REFUSED
    assert result == (refused if state == "unregistered2" else OPEN)
    if state == "unregistered2":
        assert_refusal_effect(store, effect)
    if state == "registered2":
        assert g.schema_state(db) == before  # no management write (R3-7)
    assert physical(db) == (1 if state == "legacy1" else 2)


def test_u2_10_jobs_library_schema_holds_on_physical_two(tmp_path: Path) -> None:
    from recoryn.domain import StateConflict
    from recoryn.jobs import JobStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    session = add_session(root)
    jobs = JobStore(root / "library.sqlite")
    try:
        job = jobs.create("transcribe", "input-1")
        jobs.bind_session(job.job_id, session)
    finally:
        jobs.close()
    with Library(root) as library:
        library.delete_session(session)
    golden = g.golden_profiles()["F2_LJ"]["expected_registry_rows"]
    assert isinstance(golden, list)
    connection = sqlite3.connect(root / "library.sqlite")
    try:
        connection.executescript(g.JOB_CHECKPOINTS_DDL)
        connection.executescript(g.MGMT_DDL)
        for r in golden:
            connection.execute("INSERT INTO recoryn_schema_components VALUES (?,?,?,?)", r)
        connection.execute(
            "INSERT INTO recoryn_maintenance VALUES (1,?,NULL,0,'NORMAL',NULL)", (g.INSTANCE,)
        )
        connection.commit()
        connection.execute("PRAGMA user_version=2")
    finally:
        connection.close()
    with Library(root):
        jobs = JobStore(root / "library.sqlite")
        try:
            with pytest.raises(StateConflict) as caught, jobs._session_transaction(job.job_id):
                pass
        finally:
            jobs.close()
    assert caught.value.args == ("JOB_SESSION_DELETED",)


ROW_ID = {  # the sealed row id at the start of each collected parameter id
    "D": r"G09-D-\d{4}",
    "I": r"G09-I-\d{3}",
    "NW": r"G09a-X-NW-0\dC",
    "C2-A": r"G09a-C2-A\d\d",
    "ID": r"G09a-X-ID-\d\d",
}


def test_a2a_named_row_ids_match_the_seal(collected_ids: dict[str, list[str]]) -> None:
    import re

    total = 0
    for family, function in AUDIT_FUNCTIONS.items():
        ids = []
        for parameter in collected_ids[function]:
            if parameter in A2B1_ROWS.get(function, ()):
                continue  # a-2b1 rows of the same function are audited by their own seal
            match = re.match(ROW_ID[family], parameter)
            assert match is not None, (family, parameter)
            ids.append(match.group(0))
        ids.sort()
        assert len(ids) == len(set(ids)), family
        digest = hashlib.sha256("\n".join(ids).encode()).hexdigest()[:16]
        assert digest == SEALED_ID_SHA256[family], family
        total += len(ids)
    assert total == 186


# a-2b1 rows (seal addendum r6 R6-2 BQ-3): their own literal id sets in this module.
A2B1_ROWS: dict[str, frozenset[str]] = {
    "test_constructor_physical_binding": frozenset(
        {"G09a-X-ID-01", "G09a-X-ID-04", "G09a-X-ID-05"}
    ),
}


def test_a2b1_row_ids_match_the_seal(collected_ids: dict[str, list[str]]) -> None:
    ids = set(collected_ids["test_constructor_physical_binding"])
    assert A2B1_ROWS["test_constructor_physical_binding"] <= ids
    busy = collected_ids["test_busy_budget_case"]
    assert len(busy) == len(set(busy)) == 33
    expected = (
        [f"G09-B-{n:03d}" for n in range(1, 7)]
        + [f"G09-B-{n:03d}" for n in range(37, 46)]
        + [f"G09-B-{n:03d}" for n in range(91, 100)]
        + [f"G09-B-{n:03d}" for n in range(145, 154)]
    )
    assert sorted(busy) == expected


def test_mag_library_read_sites_accept_a_registered_two(tmp_path: Path) -> None:
    """MAG-10..15, the sites a-2a can reach: on a registered physical 2 each format read accepts 2
    (:600 verify_deletion_history, :982 _check_version, :6692 the content session fence). The
    :2046 query-only read runs only for a fenced session: MAG-14Q below (addendum r5). :1420 and
    :1539 are MAG-12/13 (direct calls, addendum r3)."""
    from recoryn.content import ContentStore
    from recoryn.storage import Library

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    session = add_session(root)
    with Library(root) as library:
        ContentStore(library).close()
    golden = g.golden_profiles()["F2_LC"]["expected_registry_rows"]
    assert isinstance(golden, list)
    connection = sqlite3.connect(root / "library.sqlite")
    try:
        connection.executescript(g.MGMT_DDL)
        for r in golden:
            connection.execute("INSERT INTO recoryn_schema_components VALUES (?,?,?,?)", r)
        connection.execute(
            "INSERT INTO recoryn_maintenance VALUES (1,?,NULL,0,'NORMAL',NULL)", (g.INSTANCE,)
        )
        connection.commit()
        connection.execute("PRAGMA user_version=2")
    finally:
        connection.close()
    with Library(root) as library:
        assert library.verify_deletion_history(fresh=True)["status"] != "UNAVAILABLE"
        library.check_management_history()
        assert library.get_session(session).session_id == session
        store = ContentStore(library)
        try:
            store.request_summary_settings(session, "settings-1")
        finally:
            store.close()
    assert physical(root / "library.sqlite") == 2


# --- addendum r3: registered role coverage, security and read-site pairs, C0 history --------

RC_ROWS = {
    "RC-01": ("F2_S_CONS", "ConsentStore", OPEN),
    "RC-02": ("F2_S_CONS", "CostLedger", SEC_REFUSED),
    "RC-03": ("F2_S_COST2", "ConsentStore", SEC_REFUSED),
    "RC-04": ("F2_S_COST2", "CostLedger", OPEN),
    "RC-05": ("F2_L", "JobStore", JOB_REFUSED),
    "RC-06": ("F2_L", "ContentStore", CONTENT_REFUSED),
    "RC-07": ("F2_S_COST1", "CostLedger", SEC_REFUSED),  # addendum r4 R4-3: legacy cost only
}
RC_ROLE = {"ConsentStore": "consent", "CostLedger": "cost", "JobStore": "library"}


@pytest.mark.parametrize("row", list(RC_ROWS))
def test_rc_registered_role_coverage(tmp_path: Path, row: str) -> None:
    """RC-01..06 (addendum r3 R3-1, decisions r7 R1-01 option A): a registered physical 2
    opens a store only when the profile holds that store's component; otherwise the store
    refuses with BASE's type and changes nothing (RC-02: no cost table CREATE)."""
    from recoryn.content import ContentStore
    from recoryn.jobs import JobStore
    from recoryn.security import ConsentStore, CostLedger
    from recoryn.storage import Library

    profile, store, expected = RC_ROWS[row]
    root = tmp_path / "root"
    db = g.make_profile(root, profile)
    role = RC_ROLE.get(store, "library")
    (inspection,) = (
        fact
        for _, fact in MaintenanceFacade()
        .inspect_current(DatasetLayout(root, (RolePath(role, db),)))
        .schemas
    )
    assert (inspection.kind.value, inspection.profile_id) == ("CURRENT", profile)  # the fixture
    before = g.schema_state(db)
    if store == "ContentStore":
        with Library(root) as library:
            result, effect = g.effects(root, lambda: ContentStore(library).close())
    else:
        opener = {"ConsentStore": ConsentStore, "CostLedger": CostLedger, "JobStore": JobStore}
        result, effect = g.effects(root, lambda: opener[store](db).close())
    assert result == expected
    if expected != OPEN:
        assert_refusal_effect(store, effect)
    assert g.schema_state(db) == before


@pytest.mark.parametrize("store", ["MAG-04 ConsentStore", "MAG-05 CostLedger"])
def test_mag_sec_u_security_refuses_an_unregistered_two(tmp_path: Path, store: str) -> None:
    """MAG-04/05/19 negatives (addendum r3 R3-3): S x CURRENT2 with the registry rows removed;
    each security store refuses with UNSUPPORTED_SCHEMA and changes nothing. The positive pair is
    D S x CURRENT2."""
    from recoryn.security import ConsentStore, CostLedger

    root = tmp_path / "root"
    g.make(root, "S", "CURRENT2")
    db = root / "security.sqlite"
    drop(db, "DELETE FROM recoryn_schema_components")
    opener = ConsentStore if store.endswith("ConsentStore") else CostLedger
    result, effect = g.effects(root, lambda: opener(db).close())
    assert (result, effect) == (SEC_REFUSED, g.NO_EFFECT)


@pytest.mark.parametrize("state", ["legacy1", "registered2"])
def test_mag_12_13_target_and_append_reads(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    """MAG-12 (`_read_target_snapshot`) and MAG-13 (`_append_check`) by direct call (addendum r3
    R3-3): each accepts the open file's own physical version (1 legacy, 2 registered). Negative:
    the open Library's accepted set no longer holds the file's version, so the owner lane still
    passes and only these site checks refuse (a file set to 3 is refused earlier by the lane's
    DATABASE_VERSION_INVALID, so it would not isolate them)."""
    from recoryn.storage import Library

    root = tmp_path / "root"
    if state == "legacy1":
        g.build_legacy(root, "L")
    else:
        g.make_profile(root, "F2_L")
    db = root / "library.sqlite"
    with Library(root) as library:
        owner = library._sql_owner
        assert owner is not None
        monkeypatch.setattr(library, "_index_current", lambda: False)  # take the SQL read
        assert library._read_target_snapshot(owner, "s-absent") is False
        assert library._append_check("s-absent") is False
        accepted = library._format_versions
        library._format_versions = (2,) if state == "legacy1" else (1,)
        try:
            with pytest.raises(ValidationError) as target:
                library._read_target_snapshot(owner, "s-absent")
            assert target.value.args == ("Cannot verify writer deletion intent",)
            with pytest.raises(ValidationError) as append:  # the site's refusal, surfaced
                library._append_check("s-absent")  # by its caller's closed wrapper
            assert append.value.args == ("Cannot verify writer deletion intent",)
        finally:
            library._format_versions = accepted
    assert physical(db) == (1 if state == "legacy1" else 2)


def test_mag_20_scope_view_on_a_registered_two(tmp_path: Path) -> None:
    """MAG-20 (addendum r3 R3-3, seal §5.2): the read-only scope view works on a registered
    physical 2 and says {"state": "unavailable"} once the file is no longer registered."""
    from recoryn.security import ConsentStore

    root = tmp_path / "root"
    g.make(root, "S", "CURRENT2")
    db = root / "security.sqlite"
    store = ConsentStore(db)
    try:
        view = store.scope_view(None, None, None, capability="stt", scope=None, session_id=None)
        assert view != {"state": "unavailable"}
        drop(db, "DELETE FROM recoryn_schema_components")
        view = store.scope_view(None, None, None, capability="stt", scope=None, session_id=None)
        assert view == {"state": "unavailable"}
    finally:
        store.close()


def test_mag_69_unreadable_history_is_indeterminate(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """MAG-69 (addendum r3 R1-05): a deletion history that cannot be read now (OSError) is no
    verdict: the library role is INDETERMINATE, nothing raises; damage stays QUARANTINED (I
    NORMAL_STAMP_CORRUPT_JOURNAL)."""
    import recoryn.app.maintenance as facade

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    assert (root / "deletion-journal").is_dir()

    def unreadable(path: Path) -> None:
        raise PermissionError("denied")

    monkeypatch.setattr(facade, "verify_history_files", unreadable)
    before = g.snapshot(root)
    assert current_facts(root, "L") == {"library": IND}
    assert g.snapshot(root) == before


def test_c0_diagnostic_copies_are_removed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Addendum r3 R1-05: every private TEMP diagnostic copy is gone after each call (readable,
    unreadable and registered files)."""
    import tempfile

    made: list[Path] = []
    real = tempfile.mkdtemp

    def spy(*args: object, **kwargs: object) -> str:
        path = real(*args, **kwargs)  # type: ignore[call-overload]
        made.append(Path(path))
        return str(path)

    monkeypatch.setattr(tempfile, "mkdtemp", spy)
    for schema in ("LEGACY", "CORRUPT", "CURRENT2"):
        root = tmp_path / schema
        g.make(root, "P", schema)
        current_facts(root, "P")
    assert len(made) == 6  # two files per layout P, three calls
    assert not [path for path in made if path.exists()]


@pytest.mark.parametrize("row", ["RL-01", "RL-02"])
def test_rl_roleless_security_connect(tmp_path: Path, row: str) -> None:
    """RL-01/02 (addendum r4 R4-1): a security connection with no store role (as the hash-pinned
    G06 legacy ledger source opens it) keeps BASE on physical 0/1 and never treats a physical 2
    as registered: RL-01 refuses a registered F2_S_CONS_COST2 and changes nothing; RL-02 opens a
    legacy S file as BASE does."""
    from recoryn.security import _core

    root = tmp_path / "root"
    g.make(root, "S", "CURRENT2" if row == "RL-01" else "LEGACY")
    db = root / "security.sqlite"
    version = g.schema_state(db)[0]  # immutable read: no -wal/-shm left before the call
    result, effect = g.effects(root, lambda: _core.connect(db).close())
    if row == "RL-01":
        assert (result, effect) == (SEC_REFUSED, g.NO_EFFECT)
        assert version == physical(db) == 2
    else:
        assert result == OPEN
        assert version == physical(db) and version in (0, 1)  # legacy stays legacy (BASE)


@pytest.mark.parametrize("state", ["legacy1", "registered2"])
def test_mag_14q_query_only_read_site(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, state: str
) -> None:
    """MAG-14Q (addendum r5 R5-1): the query-only read checks the schema version only for a
    fenced session. Fenced here, it accepts the open file's own physical version (1 legacy, 2
    registered F2_L) and gives a proof. Negative: only that site's read-only snapshot reports a
    physical version 3 (every other check sees the real file; changing the Library's accepted set
    instead trips the history path first), so that site alone refuses; for a session read its
    "Unsupported library schema" surfaces through the caller's closed wrapper as
    DELETION_HISTORY_UNAVAILABLE (as MAG-13's does)."""
    from contextlib import contextmanager

    from recoryn.storage import Library

    class Rows:
        def __init__(self, row: tuple[int]) -> None:
            self.row = row

        def fetchone(self) -> tuple[int]:
            return self.row

    class VersionThree:
        def __init__(self, loan: object) -> None:
            self.loan = loan

        def __getattr__(self, name: str) -> object:
            return getattr(self.loan, name)

        def execute(self, sql: str, *args: object) -> object:
            if sql == "PRAGMA user_version":
                return Rows((3,))
            return self.loan.execute(sql, *args)  # type: ignore[attr-defined]

    root = tmp_path / "root"
    g.build_legacy(root, "L")
    session = add_session(root)
    db = root / "library.sqlite"
    if state == "registered2":
        g.register(db, "F2_L")
    with Library(root) as library:
        library._sql_fenced.add(session)
        proof = library._query_only_read(session, "session")
        assert proof is not None and proof.session is not None
        assert proof.session.session_id == session
        assert library.get_session(session).session_id == session
        owner = library._sql_owner
        assert owner is not None
        real = owner.readonly_snapshot

        @contextmanager
        def skewed():  # type: ignore[no-untyped-def]
            with real() as loan:
                yield VersionThree(loan)

        monkeypatch.setattr(owner, "readonly_snapshot", skewed)
        with pytest.raises(ValidationError) as refused:
            library._query_only_read(session, "session")
        assert refused.value.args == ("DELETION_HISTORY_UNAVAILABLE",)
        monkeypatch.undo()
    assert physical(db) == (1 if state == "legacy1" else 2)


# --- G09a a-2b1 rows: ID-01/04/05 and B 33 (seal addendum r6 R6-6, r8 R8-5) ---------------

BUSY = ("MAINTENANCE_BUSY",)


def _b1_control(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    base = tmp_path / "localappdata"
    base.mkdir()
    monkeypatch.setenv("LOCALAPPDATA", str(base))


class _Hold:
    """Hold one constructor thread at a named cut, outside every product lock."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch, cut: str, thread: str) -> None:
        from recoryn.storage import _coordination as c

        self.reached, self.go, self.thread = threading.Event(), threading.Event(), thread
        monkeypatch.setitem(c._cuts, cut, self.hook)

    def hook(self) -> None:
        if threading.current_thread().name == self.thread and not self.reached.is_set():
            self.reached.set()
            assert self.go.wait(30)


def _run(name: str, call: Any) -> tuple[threading.Thread, dict[str, Any]]:
    box: dict[str, Any] = {}

    def target() -> None:
        try:
            box["value"] = call()
        except BaseException as error:  # noqa: BLE001 - the outcome is the oracle
            box["error"] = error

    worker = threading.Thread(target=target, name=name)
    worker.start()
    return worker, box


def _core(root: Path, layout: str) -> Any:
    from recoryn.app import maintenance as entry

    return entry._assemble_core(layout_of(root, layout), factory=entry._core_factory())


def _physical_binding_b1(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: str) -> None:
    from recoryn.app import maintenance as entry
    from recoryn.domain import StateConflict
    from recoryn.jobs import JobStore
    from recoryn.maintenance import MaintenanceError
    from recoryn.storage import Library
    from recoryn.storage import _coordination as c

    _b1_control(tmp_path, monkeypatch)
    if row == "G09a-X-ID-01":
        # The case alias names the same physical file; the closed physical gate (not a
        # forged or missing owner) refuses with no connect or first effect; without C1 the
        # same alias joins the same physical group.
        root = tmp_path / "root"
        g.build_legacy(root, "L")
        db = root / "library.sqlite"
        alias = Path(str(db).upper())
        assert str(alias) != str(db) and c._key_of_file(alias) == c._key_of_file(db)
        library = Library(root)
        try:
            owner = entry._close_admission(_core(root, "L"))
            before = g.snapshot(root)
            with pytest.raises(StateConflict) as refused:
                JobStore(alias)
            assert refused.value.args == BUSY
            assert g.snapshot(root) == before
            c._release_c1(owner)
            joined = JobStore(alias)
            try:
                assert joined._resource is not None
                assert joined._resource.use.key == c._key_of_file(db)
            finally:
                joined.close()
        finally:
            library.close()
        return
    if row == "G09a-X-ID-04":
        # Two trusted JobStore births of one missing file: N2 is refused while N1 is pending
        # (no create or SQL for N2), C1 cannot image meanwhile, N1 binds the real created file
        # and a later N2 joins that physical group.
        folder = tmp_path / "jobs"
        folder.mkdir()
        target = folder / "jobs.sqlite"
        hold = _Hold(monkeypatch, "effect.before_first", "id04-n1")
        worker, box = _run("id04-n1", lambda: JobStore(target))
        assert hold.reached.wait(30)
        assert not target.exists()
        with pytest.raises(StateConflict) as second:
            JobStore(target)
        assert second.value.args == BUSY
        assert not target.exists()  # create 0 and SQL 0 for N2
        facade = entry._assemble_core(
            DatasetLayout(folder, (RolePath("jobs", target),)), factory=entry._core_factory()
        )
        with pytest.raises(MaintenanceError) as image:
            entry._close_admission(facade)
        assert (image.value.code, image.value.phase, image.value.disposition) == (
            "MAINTENANCE_BUSY",
            None,
            None,
        )
        hold.go.set()
        worker.join(30)
        assert "error" not in box, box.get("error")
        first = box["value"]
        try:
            assert first._resource.use.key == c._key_of_file(target)  # no path-only rebind
            later = JobStore(target)
            try:
                assert later._resource.use.key == first._resource.use.key
            finally:
                later.close()
        finally:
            first.close()
        return
    # G09a-X-ID-05: the parent is replaced in the unpinned interval after the reservation.
    parent = tmp_path / "p"
    parent.mkdir()
    (parent / "keep.txt").write_bytes(b"P17")
    hold = _Hold(monkeypatch, "birth.reserved", "id05")
    worker, box = _run("id05", lambda: JobStore(parent / "jobs.sqlite"))
    assert hold.reached.wait(30)
    parent.rename(tmp_path / "p17")
    parent.mkdir()  # P18 at the same path, made by the test actor
    hold.go.set()
    worker.join(30)
    assert type(box.get("error")) is StateConflict and box["error"].args == BUSY
    assert sorted(p.name for p in parent.iterdir()) == []  # no create/SQL/lock under P18
    assert (tmp_path / "p17" / "keep.txt").read_bytes() == b"P17"  # the actor's data kept
    assert not (tmp_path / "p17" / "jobs.sqlite").exists()  # not silently rebound to P17
    fresh = JobStore(parent / "jobs.sqlite")  # an unchanged-parent fresh birth succeeds
    fresh.close()


B_ROWS = [
    ("G09-B-001", "L", "ROOT", "BEFORE_DEADLINE"),
    ("G09-B-002", "L", "ROOT", "AT_DEADLINE"),
    ("G09-B-003", "L", "ROOT", "NOT_RELEASED"),
    ("G09-B-004", "L", "SQLITE", "BEFORE_DEADLINE"),
    ("G09-B-005", "L", "SQLITE", "AT_DEADLINE"),
    ("G09-B-006", "L", "SQLITE", "NOT_RELEASED"),
    ("G09-B-037", "S", "ROOT", "BEFORE_DEADLINE"),
    ("G09-B-038", "S", "ROOT", "AT_DEADLINE"),
    ("G09-B-039", "S", "ROOT", "NOT_RELEASED"),
    ("G09-B-040", "S", "SECURITY_COORDINATOR", "BEFORE_DEADLINE"),
    ("G09-B-041", "S", "SECURITY_COORDINATOR", "AT_DEADLINE"),
    ("G09-B-042", "S", "SECURITY_COORDINATOR", "NOT_RELEASED"),
    ("G09-B-043", "S", "SQLITE", "BEFORE_DEADLINE"),
    ("G09-B-044", "S", "SQLITE", "AT_DEADLINE"),
    ("G09-B-045", "S", "SQLITE", "NOT_RELEASED"),
    ("G09-B-091", "P", "ROOT", "BEFORE_DEADLINE"),
    ("G09-B-092", "P", "ROOT", "AT_DEADLINE"),
    ("G09-B-093", "P", "ROOT", "NOT_RELEASED"),
    ("G09-B-094", "P", "SECURITY_COORDINATOR", "BEFORE_DEADLINE"),
    ("G09-B-095", "P", "SECURITY_COORDINATOR", "AT_DEADLINE"),
    ("G09-B-096", "P", "SECURITY_COORDINATOR", "NOT_RELEASED"),
    ("G09-B-097", "P", "SQLITE", "BEFORE_DEADLINE"),
    ("G09-B-098", "P", "SQLITE", "AT_DEADLINE"),
    ("G09-B-099", "P", "SQLITE", "NOT_RELEASED"),
    ("G09-B-145", "C", "ROOT", "BEFORE_DEADLINE"),
    ("G09-B-146", "C", "ROOT", "AT_DEADLINE"),
    ("G09-B-147", "C", "ROOT", "NOT_RELEASED"),
    ("G09-B-148", "C", "SECURITY_COORDINATOR", "BEFORE_DEADLINE"),
    ("G09-B-149", "C", "SECURITY_COORDINATOR", "AT_DEADLINE"),
    ("G09-B-150", "C", "SECURITY_COORDINATOR", "NOT_RELEASED"),
    ("G09-B-151", "C", "SQLITE", "BEFORE_DEADLINE"),
    ("G09-B-152", "C", "SQLITE", "AT_DEADLINE"),
    ("G09-B-153", "C", "SQLITE", "NOT_RELEASED"),
]
# Hand literals: the shared budget is 10 s from 1000.0; BEFORE releases at 5 s, AT exactly at
# the deadline (no attempt is made at the deadline itself, canonical M29).
_RELEASE_AT = {"BEFORE_DEADLINE": 1005.0, "AT_DEADLINE": 1010.0, "NOT_RELEASED": None}


class _Budget:
    """A fake clock in exact binary steps; the peer is released when it reaches release_at."""

    def __init__(self, release_at: float | None) -> None:
        self.now = 1000.0
        self.release_at = release_at
        self.release: Any = None

    def clock(self) -> float:
        return self.now

    def wait(self, seconds: float) -> None:
        self.now += seconds
        if self.release is not None and self.release_at is not None and self.now >= self.release_at:
            release, self.release = self.release, None
            release()


def _peer_thread(enter: Any) -> Any:
    """A test-owned peer thread holding a boundary until release() (an Event, no sleep)."""
    held, go = threading.Event(), threading.Event()

    def body() -> None:
        with enter():
            held.set()
            assert go.wait(60)

    worker = threading.Thread(target=body, name="b-peer")
    worker.start()
    assert held.wait(30)

    def release() -> None:
        go.set()
        worker.join(30)

    return release


def _durable(root: Path) -> dict[str, tuple[int, str]]:
    """The source snapshot without SQLite's volatile shared-memory index (-shm)."""
    return {name: fact for name, fact in g.snapshot(root).items() if not name.endswith("-shm")}


def _participants(root: Path, layout: str) -> list[Any]:
    from recoryn.security import ConsentStore, CostLedger
    from recoryn.storage import Library

    files = g.db_files(root, layout)
    opened: list[Any] = []
    if "library" in files:
        opened.append(Library(root))
    if "security" in files:
        opened += [ConsentStore(files["security"]), CostLedger(files["security"])]
    return opened


@pytest.mark.parametrize(
    ("row", "layout", "boundary", "release"), B_ROWS, ids=[r[0] for r in B_ROWS]
)
def test_busy_budget_case(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    row: str,
    layout: str,
    boundary: str,
    release: str,
) -> None:
    """B (rows-spec §3.1, action OPEN = the a-2b1 C1 entry): one call inside one 10 s budget.
    BEFORE succeeds; AT and NOT_RELEASED are MAINTENANCE_BUSY (DB_BUSY at the SQLite boundary)
    with no phase or disposition, no header, unchanged source, and a fresh birth right after."""
    import contextlib

    from recoryn.app import maintenance as entry
    from recoryn.jobs import JobStore
    from recoryn.maintenance import MaintenanceError
    from recoryn.security import ConsentStore
    from recoryn.security import _core as security_core
    from recoryn.storage import _coordination as c
    from recoryn.storage._safe import root_path

    _b1_control(tmp_path, monkeypatch)
    root = tmp_path / "root"
    g.build_legacy(root, layout)
    files = g.db_files(root, layout)
    participants = _participants(root, layout)
    budget = _Budget(_RELEASE_AT[release])
    monkeypatch.setattr(c, "_backend_clock", budget.clock)
    monkeypatch.setattr(c, "_backend_wait", budget.wait)
    monkeypatch.setattr(entry, "_TRY_SLICE", 0.25)
    keys = frozenset(
        {c._key_of_file(path) for path in set(files.values())} | {c._key_of_directory(root)}
    )
    before = _durable(root)  # before any peer holds a lock file open
    release_peer: Any
    if boundary == "ROOT":
        release_peer = _peer_thread(lambda: c.root_mutex(root_path(root)))
    elif boundary == "SECURITY_COORDINATOR":
        release_peer = _peer_thread(lambda: security_core.Coordinator(files["security"]).hold())
    else:
        target = files["security"] if layout == "S" else files["library"]
        writer = sqlite3.connect(target, timeout=0, isolation_level=None)
        writer.execute("BEGIN IMMEDIATE")

        def release_peer() -> None:
            writer.execute("ROLLBACK")
            writer.close()

    budget.release = release_peer
    try:
        if release == "BEFORE_DEADLINE":
            owner = entry._close_admission(_core(root, layout))
            assert {c._read_header(key).state for key in keys} == {"CLOSED"}  # type: ignore[union-attr]
            assert budget.now < 1010.0
            c._release_c1(owner)
        else:
            with pytest.raises(MaintenanceError) as refused:
                entry._close_admission(_core(root, layout))
            code = "DB_BUSY" if boundary == "SQLITE" else "MAINTENANCE_BUSY"
            assert (refused.value.code, refused.value.phase, refused.value.disposition) == (
                code,
                None,
                None,
            )
            assert budget.now == 1010.0  # the budget is not renewed; no retry after it
            assert all(c._read_header(key) is None for key in keys)  # no header, no C1
            assert not c._frozen and not c._pending_births
    finally:
        if budget.release is not None:
            budget.release()
        assert _durable(root) == before
        try:
            # Registration does not wait: a fresh birth on the same keys is admitted at once.
            if "library" in files:
                JobStore(files["library"]).close()
            else:
                ConsentStore(files["security"]).close()
        finally:
            for store in reversed(participants):
                with contextlib.suppress(Exception):
                    store.close()
