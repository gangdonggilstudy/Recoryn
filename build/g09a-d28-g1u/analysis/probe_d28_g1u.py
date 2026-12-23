"""D28-G1U code-path probe (analysis only, single run).

Imports recoryn.schema from the read-only cf1e561 copy given by PYTHONPATH.
Creates SQLite files only under the scratch directory (argv[2]).
Writes JSON output only to argv[1]. Reads the golden fixture (argv[3]) read-only.
In-memory monkeypatch of schema._IDENTIFIERS is used for the "patched" mode and
restored afterwards; no source file is modified.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
import sys
import traceback
from pathlib import Path

OUT = Path(sys.argv[1])
SCRATCH = Path(sys.argv[2])
GOLDEN = Path(sys.argv[3])

import recoryn.schema as s  # noqa: E402

SCHEMA_FILE = Path(s.__file__).resolve()

# Literal historic DDL transcribed from `git show 30703fe:src/recoryn/security/consent.py`
# lines 66-84 (identical at 9d46b4a). Executed statement by statement.
HIST_CONSENT = [
    "CREATE TABLE IF NOT EXISTS security_execution(id INTEGER PRIMARY KEY, generation TEXT)",
    """CREATE TABLE IF NOT EXISTS security_grants(
                        provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT,
                        generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER,
                        PRIMARY KEY(provider,endpoint,data_type))""",
    """CREATE TABLE IF NOT EXISTS security_sessions(
                        session_id TEXT PRIMARY KEY, generation INTEGER, revoked INTEGER)""",
    """CREATE TABLE IF NOT EXISTS security_local_endpoints(
                        endpoint TEXT PRIMARY KEY, generation TEXT, model_digest TEXT)""",
    "ALTER TABLE security_local_endpoints ADD COLUMN expires REAL NOT NULL DEFAULT 0",
]
# `git show 30703fe:src/recoryn/security/ledger.py` lines 40-45.
HIST_COST1 = [
    "CREATE TABLE IF NOT EXISTS security_cost_meta(id INTEGER PRIMARY KEY, revision INTEGER)",
    "CREATE TABLE IF NOT EXISTS security_cost_accounts(provider TEXT PRIMARY KEY, amount_limit INTEGER)",
    """CREATE TABLE IF NOT EXISTS security_cost_requests(
                        reservation_id TEXT PRIMARY KEY, provider TEXT, request_id TEXT,
                        amount INTEGER, actual INTEGER, state TEXT,
                        UNIQUE(provider,request_id))""",
]
# tests/unit/test_consent_scope.py:82 (normative-like untyped 8 columns / first-3 PK).
UNTYPED_G1U = (
    "CREATE TABLE security_grants(provider,endpoint,data_type,grant_id,generation,epoch,"
    "expires,allowed,PRIMARY KEY(provider,endpoint,data_type))"
)
# Current trio as created by src/recoryn/security/consent.py:190-192 (+ALTER at 163-166).
CURRENT_TRIO = [
    "CREATE TABLE IF NOT EXISTS security_execution(id INTEGER PRIMARY KEY, generation TEXT)",
    "CREATE TABLE IF NOT EXISTS security_sessions(session_id TEXT PRIMARY KEY, generation INTEGER, revoked INTEGER)",
    "CREATE TABLE IF NOT EXISTS security_local_endpoints(endpoint TEXT PRIMARY KEY, generation TEXT, model_digest TEXT)",
    "ALTER TABLE security_local_endpoints ADD COLUMN expires REAL NOT NULL DEFAULT 0",
]
# CONS2 pair as created by src/recoryn/security/consent.py:193-205.
CONS2_PAIR = [
    "CREATE TABLE IF NOT EXISTS security_consent_meta(id INTEGER PRIMARY KEY CHECK(id=1), schema_version INTEGER NOT NULL, policy_version INTEGER NOT NULL)",
    """CREATE TABLE IF NOT EXISTS security_grants_v2(
                provider TEXT NOT NULL, endpoint TEXT NOT NULL, capability TEXT NOT NULL,
                data_type TEXT NOT NULL, scope_kind TEXT NOT NULL, scope_id TEXT NOT NULL,
                policy_version INTEGER NOT NULL CHECK(policy_version>0),
                grant_id TEXT NOT NULL UNIQUE, generation TEXT NOT NULL,
                epoch INTEGER NOT NULL CHECK(epoch>=0), issued_at REAL NOT NULL,
                expires REAL NOT NULL, allowed INTEGER NOT NULL CHECK(allowed IN (0,1)),
                revoked_at REAL,
                PRIMARY KEY(provider,endpoint,capability,data_type,scope_kind,scope_id,policy_version),
                CHECK((scope_kind='session' AND length(scope_id)>0) OR (scope_kind='library' AND scope_id=''))
            )""",
]

CASES = {
    "C04_typed_hist": HIST_CONSENT,
    "C05_typed_hist_cost1": HIST_CONSENT + HIST_COST1,
    "G1U_untyped_alone": [UNTYPED_G1U],
    "G1U_untyped_with_trio": [UNTYPED_G1U] + CURRENT_TRIO,
    "G1U_typed_plus_CONS2_upgrade_sim": HIST_CONSENT + CONS2_PAIR,
    "G1U_untyped_plus_trio_CONS2": [UNTYPED_G1U] + CURRENT_TRIO + CONS2_PAIR,
    "CONTROL_CONS2_LOCAL4": CURRENT_TRIO + CONS2_PAIR,
}


def raise_site(error: BaseException) -> list[list]:
    frames = traceback.extract_tb(error.__traceback__)
    return [
        [f.name, f.lineno, (f.line or "").strip()]
        for f in frames
        if Path(f.filename).resolve() == SCHEMA_FILE
    ]


def err(error: BaseException) -> dict:
    return {"type": type(error).__name__, "args": list(map(repr, error.args)), "site": raise_site(error)}


def budget() -> object:
    return s._InventoryReadBudget(1_000_000, 100_000_000)


def run_mode(path: Path) -> dict:
    out: dict = {}
    conn = sqlite3.connect(path, isolation_level=None)
    try:
        rows = conn.execute("SELECT type,name,tbl_name,sql FROM main.sqlite_schema").fetchall()
        known = frozenset(n for c in s._CP_COMPONENTS for n, _ in c[3]) | frozenset(
            ("sqlite_sequence", "sqlite_stat1", "sqlite_stat2", "sqlite_stat3", "sqlite_stat4")
        )
        consent_expected = {o["name"]: o for o in s._expected("security.consent")["objects"]}
        tables = {}
        for kind, name, owner, sql in rows:
            if kind != "table":
                continue
            entry: dict = {"in_known": name in known, "token_security_grants_known": "security_grants" in s._IDENTIFIERS}
            try:
                parsed = s._objects(sql)
                entry["objects_ok"] = True
                entry["columns"] = parsed[0]["columns"]
                entry["autoindexes"] = parsed[0]["autoindexes"]
                if name in consent_expected:
                    entry["equals_current_security_consent_object"] = parsed[0] == consent_expected[name]
            except BaseException as e:  # noqa: BLE001
                entry["objects_ok"] = False
                entry["objects_error"] = err(e)
            entry["inv_parse_table_is_none"] = s._inv_parse_table((kind, name, owner, sql), known) is None
            tables[name] = entry
        out["tables"] = tables
        try:
            proj = s._collect_supplied_inventory(conn, budget())
            out["collect_supplied_inventory"] = (
                None
                if proj is None
                else {
                    "logical": [list(x) for x in proj.logical_objects],
                    "candidate": None if proj.profile_candidate is None else proj.profile_candidate.profile_id,
                }
            )
        except BaseException as e:  # noqa: BLE001
            out["collect_supplied_inventory_error"] = err(e)
        try:
            res = s._inspect_schema_with_legacy_jobs(conn, budget(), budget(), budget(), budget(), budget())
            out["inspect_with_legacy"] = (
                None
                if res is None
                else {
                    "kind": res.kind,
                    "reason": res.reason,
                    "physical_version": res.physical_version,
                    "profile_id": res.profile_id,
                    "components": [list(c) for c in res.components],
                }
            )
        except BaseException as e:  # noqa: BLE001
            out["inspect_with_legacy_error"] = err(e)
    finally:
        conn.close()
    return out


def main() -> None:
    result: dict = {
        "python": sys.version,
        "sqlite_version": sqlite3.sqlite_version,
        "schema_file": str(SCHEMA_FILE),
        "schema_sha256": hashlib.sha256(SCHEMA_FILE.read_bytes()).hexdigest(),
        "identifiers_has_security_grants_baseline": "security_grants" in s._IDENTIFIERS,
        "cases": {},
    }
    SCRATCH.mkdir(parents=True, exist_ok=True)
    original_identifiers = s._IDENTIFIERS
    for label, statements in CASES.items():
        path = SCRATCH / (label + ".sqlite")
        for suffix in ("", "-journal", "-wal", "-shm"):
            p = Path(str(path) + suffix)
            if p.exists():
                p.unlink()
        conn = sqlite3.connect(path, isolation_level=None)
        try:
            for sql in statements:
                conn.execute(sql)
            conn.execute("PRAGMA user_version=0")
            schema_rows = conn.execute("SELECT type,name,tbl_name,sql FROM main.sqlite_schema").fetchall()
            xinfo = {
                r[1]: conn.execute(f'PRAGMA main.table_xinfo("{r[1]}")').fetchall()
                for r in schema_rows
                if r[0] == "table"
            }
        finally:
            conn.close()
        case: dict = {"sqlite_schema": [list(r) for r in schema_rows], "table_xinfo": xinfo}
        s._IDENTIFIERS = original_identifiers
        case["baseline"] = run_mode(path)
        s._IDENTIFIERS = original_identifiers | frozenset({"security_grants"})
        try:
            case["patched_identifiers_plus_security_grants"] = run_mode(path)
        finally:
            s._IDENTIFIERS = original_identifiers
        result["cases"][label] = case

    # Typed vs golden-untyped G1U wire (observation only; not an oracle).
    golden = json.loads(GOLDEN.read_bytes())
    g1u = golden["legacy_variants"]["G1U"]
    gwire = g1u["expected_wire_utf8"].encode("utf-8")
    model_wire = s._wire(g1u["model"])
    s._IDENTIFIERS = original_identifiers | frozenset({"security_grants"})
    try:
        typed_obj = s._objects(HIST_CONSENT[1])[0]
    finally:
        s._IDENTIFIERS = original_identifiers
    typed_model = {
        "format": "recoryn-shape-v1",
        "component": g1u["model"]["component"],
        "version": g1u["model"]["version"],
        "objects": [typed_obj],
    }
    typed_wire = s._wire(typed_model)
    result["golden_vs_typed"] = {
        "golden_component": g1u["model"]["component"],
        "golden_version": g1u["model"]["version"],
        "golden_fp": g1u["expected_fingerprint"],
        "golden_wire_sha_matches_fp": "recoryn-shape-v1:" + hashlib.sha256(gwire).hexdigest()
        == g1u["expected_fingerprint"],
        "golden_model_wire_equals_expected_wire": model_wire == gwire,
        "golden_byte_length": len(gwire),
        "golden_columns": g1u["model"]["objects"][0]["columns"],
        "typed_columns": typed_obj["columns"],
        "typed_fp_same_component_name": "recoryn-shape-v1:" + hashlib.sha256(typed_wire).hexdigest(),
        "typed_equals_golden_except_types": [
            [c[0]] + c[2:] for c in typed_obj["columns"]
        ]
        == [[c[0]] + c[2:] for c in g1u["model"]["objects"][0]["columns"]]
        and {k: v for k, v in typed_obj.items() if k != "columns"}
        == {k: v for k, v in g1u["model"]["objects"][0].items() if k != "columns"},
    }
    result["identifiers_restored"] = s._IDENTIFIERS is original_identifiers
    OUT.write_text(json.dumps(result, indent=1, ensure_ascii=False, default=repr), encoding="utf-8")
    for label, case in result["cases"].items():
        for mode in ("baseline", "patched_identifiers_plus_security_grants"):
            m = case[mode]
            inv = m.get("collect_supplied_inventory", m.get("collect_supplied_inventory_error"))
            ins = m.get("inspect_with_legacy", m.get("inspect_with_legacy_error"))
            bad = {
                n: t["objects_error"]["site"][-1] if not t["objects_ok"] else "ok"
                for n, t in m["tables"].items()
            }
            print(label, mode)
            print("  inventory:", json.dumps(inv)[:300])
            print("  inspect:  ", json.dumps(ins)[:300])
            print("  parse:    ", json.dumps(bad)[:600])
    print("golden_vs_typed:", json.dumps({k: v for k, v in result["golden_vs_typed"].items() if "columns" not in k}))
    print("identifiers_restored:", result["identifiers_restored"])


if __name__ == "__main__":
    main()
