"""G09a a-2a fixtures: the D/I layouts L/S/P/C and the schema states (a-2 seal §3.2).

Legacy files are made by the stores' own constructors (the normal legacy path, BASE-equal);
every other state is a hand edit of those closed files: a registered current profile adds the
`g09.management` DDL (hand literal, the a-1 test's `_DDL`), the golden registry rows of
`tests/fixtures/g09_schema_v1.json` and a NORMAL maintenance row, then physical 2. No new a-2a
API is imported here, so the same builder also runs on the BASE tree (seal: BASE equality).
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from collections.abc import Callable
from pathlib import Path

from recoryn.security import ConsentStore, CostLedger
from recoryn.storage import Library

LAYOUTS = ("L", "S", "P", "C")
SCHEMAS = ("LEGACY", "CURRENT2", "FUTURE3", "PARTIAL", "CORRUPT")
GOLDEN_PATH = Path(__file__).parent / "fixtures" / "g09_schema_v1.json"
GOLDEN_SHA256 = "8b3611904a5db6371d2ebef831f7477a9cd8fa2c6b13ad55f0774417911dedbb"
INSTANCE = "0123456789abcdef0123456789abcdef"
MGMT_DDL = (
    "CREATE TABLE recoryn_schema_components(component TEXT PRIMARY KEY NOT NULL, "
    "version INTEGER NOT NULL CHECK(version>0), fingerprint TEXT NOT NULL, profile TEXT NOT NULL);\n"
    "CREATE TABLE recoryn_maintenance(singleton INTEGER PRIMARY KEY CHECK(singleton=1), "
    "library_instance_id TEXT NOT NULL, operation_id TEXT, epoch INTEGER NOT NULL CHECK(epoch>=0), "
    "commit_state TEXT NOT NULL CHECK(commit_state IN ('NORMAL','DB_COMMITTED')), input_digest TEXT, "
    "CHECK((commit_state='NORMAL' AND operation_id IS NULL AND epoch=0 AND input_digest IS NULL) OR "
    "(commit_state='DB_COMMITTED' AND operation_id IS NOT NULL AND epoch>0 AND input_digest IS NOT NULL)));"
)
# jobs.checkpoints (hand literal, the a-1 test's `_DDL`): made by the first partial publication.
JOB_CHECKPOINTS_DDL = (
    "CREATE TABLE IF NOT EXISTS job_checkpoints (job_id TEXT NOT NULL REFERENCES jobs(job_id), "
    "attempt_id TEXT NOT NULL, result_ref TEXT NOT NULL, UNIQUE(job_id,result_ref));"
)
# The named current profile each layout's files take at physical 2 (golden target_profiles).
CURRENT_PROFILES = {
    "L": {"library.sqlite": "F2_L"},
    "S": {"security.sqlite": "F2_S_CONS_COST2"},
    "P": {"library.sqlite": "F2_L", "security.sqlite": "F2_S_CONS_COST2"},
    "C": {"library.sqlite": "F2_L_CONS_COST2"},
}
# GS11 projection objects (seal PARTIAL: keep `storage_visible_sessions` only).
PROJECTION_DROPS = (
    "DROP TRIGGER storage_catalog_change",
    "DROP TRIGGER storage_catalog_delete",
    "DROP TRIGGER storage_catalog_insert",
    "DROP TRIGGER storage_visible_delete",
    "DROP TRIGGER storage_visible_insert",
    "DROP TABLE storage_pending_deletions",
    "DROP TABLE storage_catalog_meta",
)


def golden_profiles() -> dict[str, dict[str, object]]:
    data = GOLDEN_PATH.read_bytes()
    assert hashlib.sha256(data).hexdigest() == GOLDEN_SHA256
    profiles = json.loads(data.decode("utf-8"))["target_profiles"]
    assert isinstance(profiles, dict)
    return profiles


def db_files(root: Path, layout: str) -> dict[str, Path]:
    """The physical DB files of a layout, by role group (library, security)."""
    library, security = root / "library.sqlite", root / "security.sqlite"
    return {
        "L": {"library": library},
        "S": {"security": security},
        "P": {"library": library, "security": security},
        "C": {"library": library, "security": library},
    }[layout]


def role_paths(root: Path, layout: str) -> tuple[tuple[str, Path], ...]:
    files = db_files(root, layout)
    roles: list[tuple[str, Path]] = []
    if "library" in files:
        roles.append(("library", files["library"]))
    if layout != "L":
        roles += [("consent", files["security"]), ("cost", files["security"])]
    return tuple(roles)


def build_legacy(root: Path, layout: str) -> None:
    """The normal legacy file set, made by the stores and closed (no -wal/-shm left)."""
    files = db_files(root, layout)
    root.mkdir(parents=True, exist_ok=True)
    if "library" in files:
        Library(root).close()
    if "security" in files:
        ConsentStore(files["security"]).close()
        CostLedger(files["security"]).close()


def _edit(path: Path, statements: tuple[str, ...]) -> None:
    connection = sqlite3.connect(path)
    try:
        for statement in statements:
            connection.execute(statement)
        connection.commit()
    finally:
        connection.close()


def to_current2(root: Path, layout: str) -> None:
    golden = golden_profiles()
    for name, profile in CURRENT_PROFILES[layout].items():
        path = root / name
        connection = sqlite3.connect(path)
        try:
            connection.executescript(MGMT_DDL)
            rows = golden[profile]["expected_registry_rows"]
            assert isinstance(rows, list)
            for row in rows:
                connection.execute("INSERT INTO recoryn_schema_components VALUES (?,?,?,?)", row)
            connection.execute(
                "INSERT INTO recoryn_maintenance VALUES (1,?,NULL,0,'NORMAL',NULL)", (INSTANCE,)
            )
            connection.commit()
            connection.execute("PRAGMA user_version=2")
        finally:
            connection.close()


def to_future3(root: Path, layout: str) -> None:
    for path in set(db_files(root, layout).values()):
        _edit(path, ("PRAGMA user_version=3",))


def to_partial(root: Path, layout: str) -> None:
    files = db_files(root, layout)
    if layout == "S":
        _edit(files["security"], ("DROP TABLE security_cost_usage_events",))
    else:  # L, P (library file only; the security file stays a normal legacy), C
        _edit(files["library"], PROJECTION_DROPS)


def to_corrupt(root: Path, layout: str) -> None:
    """SQLite cannot read it (seal SD-A3, first kind): the 100-byte header is overwritten."""
    for path in set(db_files(root, layout).values()):
        data = bytearray(path.read_bytes())
        data[:100] = b"\xa5" * 100
        path.write_bytes(bytes(data))


TRANSFORMS: dict[str, Callable[[Path, str], None]] = {
    "LEGACY": lambda root, layout: None,
    "CURRENT2": to_current2,
    "FUTURE3": to_future3,
    "PARTIAL": to_partial,
    "CORRUPT": to_corrupt,
}


def make(root: Path, layout: str, schema: str) -> None:
    build_legacy(root, layout)
    TRANSFORMS[schema](root, layout)


def snapshot(root: Path) -> dict[str, tuple[int, str]]:
    """Every file under the root: size and sha256 (directories by name only)."""
    facts: dict[str, tuple[int, str]] = {}
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root).as_posix()
        if path.is_file():
            try:
                data = path.read_bytes()
            except PermissionError:  # held open by a live store (e.g. its -shm): size only
                facts[rel] = (path.stat().st_size, "UNREADABLE")
                continue
            facts[rel] = (len(data), hashlib.sha256(data).hexdigest())
        else:
            facts[rel + "/"] = (0, "")
    return facts


def outcome(call: Callable[[], object]) -> tuple[str, ...]:
    try:
        call()
    except Exception as error:  # noqa: BLE001 - the closed outcome is the oracle
        return (type(error).__name__, *(str(arg) for arg in error.args))
    return ("OPEN",)


Effect = tuple[tuple[str, ...], tuple[str, ...], tuple[str, ...]]
NO_EFFECT: Effect = ((), (), ())


def effect(before: dict[str, tuple[int, str]], after: dict[str, tuple[int, str]]) -> Effect:
    """(new, removed, changed) file names between two snapshots."""
    return (
        tuple(sorted(set(after) - set(before))),
        tuple(sorted(set(before) - set(after))),
        tuple(sorted(name for name in set(before) & set(after) if before[name] != after[name])),
    )


def effects(root: Path, call: Callable[[], object]) -> tuple[tuple[str, ...], Effect]:
    """One call's closed outcome and its own side-effect set under the root."""
    before = snapshot(root)
    result = outcome(call)
    return result, effect(before, snapshot(root))


def general_effects(root: Path, layout: str) -> dict[str, tuple[tuple[str, ...], Effect]]:
    """Each general constructor of the layout, opened and closed on its own, with its effects."""
    files = db_files(root, layout)
    result: dict[str, tuple[tuple[str, ...], Effect]] = {}
    if "library" in files:
        result["Library"] = effects(root, lambda: Library(root).close())
    if "security" in files:
        result["ConsentStore"] = effects(root, lambda: ConsentStore(files["security"]).close())
        result["CostLedger"] = effects(root, lambda: CostLedger(files["security"]).close())
    return result


def general(root: Path, layout: str) -> dict[str, tuple[str, ...]]:
    """Each general constructor of the layout, opened and closed on its own."""
    return {store: result for store, (result, _) in general_effects(root, layout).items()}


SchemaState = tuple[int, frozenset[tuple[str, ...]], tuple[tuple[object, ...], ...]]


def schema_state(path: Path) -> SchemaState:
    """user_version, the sqlite_master (type, name, tbl_name, sql) set and the registry rows
    (seal addendum r3 R3-7: what an opening store must not change on a registered file)."""
    # immutable: read the closed main file only, creating no -wal/-shm beside it.
    connection = sqlite3.connect(path.as_uri() + "?mode=ro&immutable=1", uri=True)
    try:
        version = int(connection.execute("PRAGMA user_version").fetchone()[0])
        master = frozenset(
            tuple(str(cell) for cell in row)
            for row in connection.execute("SELECT type, name, tbl_name, sql FROM sqlite_master")
        )
        registry: tuple[tuple[object, ...], ...] = ()
        if any(row[1] == "recoryn_schema_components" for row in master):
            registry = tuple(
                tuple(row)
                for row in connection.execute(
                    "SELECT * FROM recoryn_schema_components ORDER BY component"
                )
            )
        return version, master, registry
    finally:
        connection.close()


def register(path: Path, profile: str, *extra_ddl: str) -> None:
    """Make an existing store-built file the named physical-2 profile (golden registry rows)."""
    rows = golden_profiles()[profile]["expected_registry_rows"]
    assert isinstance(rows, list)
    connection = sqlite3.connect(path)
    try:
        for ddl in extra_ddl:
            connection.executescript(ddl)
        connection.executescript(MGMT_DDL)
        for row in rows:
            connection.execute("INSERT INTO recoryn_schema_components VALUES (?,?,?,?)", row)
        connection.execute(
            "INSERT INTO recoryn_maintenance VALUES (1,?,NULL,0,'NORMAL',NULL)", (INSTANCE,)
        )
        connection.commit()
        connection.execute("PRAGMA user_version=2")
    finally:
        connection.close()


# The hash-pinned G06 legacy v1 ledger source (tests/integration/test_cost_cap.py, not imported:
# that module imports UI tests). Addendum r4 R4-3 builds F2_S_COST1 with it.
LEGACY_V1_SHA256 = "890baaf75eae21e3307c66eb38144407735572b9f66ef187ab3dfaea24dd7935"


def legacy_v1_ledger() -> type:
    """The G06 legacy v1 CostLedger class, loaded from its pinned source text."""
    import ast
    import sys
    from types import ModuleType

    from recoryn.security import _core

    tree = ast.parse((Path(__file__).parent / "integration/test_cost_cap.py").read_text("utf-8"))
    (source,) = (
        node.value.value
        for node in tree.body
        if isinstance(node, ast.Assign)
        and any(isinstance(t, ast.Name) and t.id == "LEGACY_V1_SOURCE" for t in node.targets)
        and isinstance(node.value, ast.Constant)
    )
    assert isinstance(source, str)
    assert hashlib.sha256(source.encode()).hexdigest() == LEGACY_V1_SHA256
    package_name = "g09a_legacy_v1_fixture"
    package = ModuleType(package_name)
    package.__path__ = []
    sys.modules[package_name] = package
    sys.modules[package_name + "._core"] = _core
    module = ModuleType(package_name + ".ledger")
    module.__package__ = package_name
    sys.modules[module.__name__] = module
    exec(compile(source, "ledger-v1-234dd31.py", "exec"), module.__dict__)  # noqa: S102
    ledger = module.__dict__["CostLedger"]
    assert isinstance(ledger, type)
    return ledger


def make_profile(root: Path, profile: str) -> Path:
    """Build the store files of one named profile and register it (addenda r3·r4 RC rows):
    F2_L (Library), F2_LJ (+ JobStore), F2_LC (+ ContentStore), F2_S_CONS (ConsentStore only),
    F2_S_COST2 (CostLedger only), F2_S_COST1 (the G06 legacy v1 ledger only). Returns the DB
    path."""
    from recoryn.content import ContentStore
    from recoryn.jobs import JobStore

    root.mkdir(parents=True, exist_ok=True)
    extra: tuple[str, ...] = ()
    if profile.startswith("F2_L"):
        path = root / "library.sqlite"
        Library(root).close()
        if profile == "F2_LJ":
            JobStore(path).close()
            extra = (JOB_CHECKPOINTS_DDL,)
        elif profile == "F2_LC":
            with Library(root) as library:
                ContentStore(library).close()
    else:
        path = root / "security.sqlite"
        if profile == "F2_S_CONS":
            ConsentStore(path).close()
        elif profile == "F2_S_COST2":
            CostLedger(path).close()
        elif profile == "F2_S_COST1":
            with legacy_v1_ledger()(path):
                pass
        else:  # pragma: no cover - fixed table
            raise AssertionError(profile)
    register(path, profile, *extra)
    return path
