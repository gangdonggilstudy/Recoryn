"""G09a-D28-G1U pre-code hand oracle (author pB). Stdlib only: no product import, no SQLite.

Inputs: BASE fb6c500 git blobs (golden fixture, test-file literals _DDL/_D26_HAND/_D27_HAND,
schema.py line checks), r2/hand-wires.json (p8 hand wires, re-derived here), 30703fe blobs.
The SQL-program generator is first validated by reproducing every D26/D27 hand prefix.
"""
import ast
import hashlib
import json
import re
import subprocess
import tarfile
from collections import Counter
from pathlib import Path

H = Path(__file__).resolve().parent
R = H.parents[2]
sha = lambda b: hashlib.sha256(b).hexdigest()


def save(name, value):
    (H / name).write_bytes((json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode())


with tarfile.open(H / "base-fb6c500-blobs.tar") as t:
    raw = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
assert len(raw) == 470
GOLD_SHA = "8b3611904a5db6371d2ebef831f7477a9cd8fa2c6b13ad55f0774417911dedbb"
assert sha(raw["tests/fixtures/g09_schema_v1.json"]) == GOLD_SHA
golden = json.loads(raw["tests/fixtures/g09_schema_v1.json"])
gold = golden["components"]
unit = raw["tests/unit/test_schema_catalog.py"].decode()
assert "\r" not in unit
tree = ast.parse(unit)


def literal(name):
    for node in tree.body:
        target = node.targets[0] if isinstance(node, ast.Assign) else getattr(node, "target", None)
        if getattr(target, "id", None) == name:
            return ast.literal_eval(node.value)
    raise KeyError(name)


DDL = literal("_DDL")
D26 = literal("_D26_HAND")
D27 = literal("_D27_HAND")
D26_SHA = sha(json.dumps(D26, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf8"))
D27_SHA = sha(json.dumps(D27, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode())
assert D26_SHA == "3f08ee497b284bc4c90a3a06e595985e24e83760fc3b74899b6a3e3f4fe219ac"
assert D27_SHA == "4d945efcfa0d6771bb9515ed588fc417c8fbcadc61ed070e9fd33f7fd3baa0d4"

# --- 30703fe sources (git objects; read-only) --------------------------------------------
def blob(oid):
    data = subprocess.run(["git", "cat-file", "blob", oid], cwd=R, capture_output=True, check=True).stdout
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == oid
    return data.decode()


consent30 = blob("be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc").split("\n")
ledger30 = blob("5eb103cfa37b93e1045b2a557fff45866775bf8b").split("\n")
assert consent30[64].endswith('self._db.executescript("""') and consent30[76].strip() == '""")'
assert ledger30[37].endswith('self._db.executescript("""') and ledger30[46].strip() == '""")'
C04_SCRIPT = "\n" + "\n".join(consent30[65:76]) + "\n" + consent30[76][: consent30[76].index('"""')]
C05_LEDGER_SCRIPT = "\n" + "\n".join(ledger30[38:46]) + "\n" + ledger30[46][: ledger30[46].index('"""')]
assert consent30[79].strip() == 'for row in self._db.execute("PRAGMA table_info(security_local_endpoints)")'
assert consent30[83].strip() == '"ALTER TABLE security_local_endpoints ADD COLUMN expires REAL NOT NULL DEFAULT 0"'
C04_COLUMNS_SQL = "PRAGMA table_info(security_local_endpoints)"
C04_ALTER = "ALTER TABLE security_local_endpoints ADD COLUMN expires REAL NOT NULL DEFAULT 0"
assert "INSERT" in consent30[86] and "INSERT" not in C04_SCRIPT and "INSERT" not in C05_LEDGER_SCRIPT

# --- hand shape models and wires (golden models + 30703fe types) ----------------------------
def wire(component, version, objects):
    body = {"component": component, "format": "recoryn-shape-v1", "objects": objects, "version": version}
    text = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return text, "recoryn-shape-v1:" + sha(text.encode("utf8"))


g1u = golden["legacy_variants"]["G1U"]
w, fp = wire(g1u["model"]["component"], g1u["model"]["version"], g1u["model"]["objects"])
assert w == g1u["expected_wire_utf8"] and len(w.encode()) == 652 and fp.startswith("recoryn-shape-v1:7c59f858")
cons = gold["security.consent"]
w, fp = wire("security.consent", cons["model"]["version"], cons["model"]["objects"])
assert w == cons["expected_wire_utf8"] and fp == cons["expected_fingerprint"]
TYPES30 = {"provider": "TEXT", "endpoint": "TEXT", "data_type": "TEXT", "grant_id": "TEXT",
           "generation": "TEXT", "epoch": "INTEGER", "expires": "REAL", "allowed": "INTEGER"}
gr_obj = json.loads(json.dumps(g1u["model"]["objects"][0]))
assert gr_obj["name"] == "security_grants" and [c[0] for c in gr_obj["columns"]] == list(TYPES30)
assert all(c[1] == "" for c in gr_obj["columns"])
for c in gr_obj["columns"]:
    c[1] = TYPES30[c[0]]
GR_WIRE, GR_FP = wire("security.grants_legacy", 1, [gr_obj])
T_NAMES = ("security_execution", "security_local_endpoints", "security_sessions")
t_objs = [o for o in cons["model"]["objects"] if o["name"] in T_NAMES]
assert [o["name"] for o in t_objs] == list(T_NAMES)
T_WIRE, T_FP = wire("security.consent.legacy", 1, t_objs)
hw = json.loads((R / "build/g09a-d28-g1u/r2/hand-wires.json").read_bytes())
assert sha((R / "build/g09a-d28-g1u/r2/hand-wires.json").read_bytes()) == "3994a9de8c1ae9782053f32cb8cf21185b3142ec75275061042e57f412337544"
assert (len(GR_WIRE.encode()), GR_FP) == (690, "recoryn-shape-v1:33ae4fbba32d45ccd075176e5444e9729cdf1a84d4d6fdcba6e8bba218664bc8")
assert (len(T_WIRE.encode()), T_FP) == (1047, "recoryn-shape-v1:3510b4e79e42aca1c3c58cd517b3a0894bf0bb3eb2feff9cf6ad1dac114794f0")
assert GR_WIRE == hw["GR_typed"]["wire_utf8"] and T_WIRE == hw["T"]["wire_utf8"]
assert GR_FP == hw["GR_typed"]["fingerprint"] and T_FP == hw["T"]["fingerprint"]

COMPONENTS_CP = [list(c) for c in D26["components"]]  # security.consent v2, security.cost v2, security.cost.legacy v1
assert [c[0] for c in COMPONENTS_CP] == ["security.consent", "security.cost", "security.cost.legacy"]
for name, version, fpx, objs in COMPONENTS_CP:
    assert version == gold[name]["model"]["version"] and fpx == gold[name]["expected_fingerprint"]
    assert [list(o) for o in objs] == [[o["name"], o["kind"]] for o in gold[name]["model"]["objects"]]
COMPONENTS_LEGACY = [
    ["security.consent.legacy", 1, T_FP, [[n, "table"] for n in T_NAMES]],
    ["security.grants_legacy", 1, GR_FP, [["security_grants", "table"]]],
]
COMPONENTS = sorted(COMPONENTS_CP + COMPONENTS_LEGACY)
assert [c[0] for c in COMPONENTS] == ["security.consent", "security.consent.legacy", "security.cost",
                                       "security.cost.legacy", "security.grants_legacy"]
LEGACY_DDL = {
    "security.consent.legacy": "CREATE TABLE security_execution(id INTEGER PRIMARY KEY, generation TEXT);\nCREATE TABLE security_sessions(session_id TEXT PRIMARY KEY, generation INTEGER, revoked INTEGER);\nCREATE TABLE security_local_endpoints(endpoint TEXT PRIMARY KEY, generation TEXT, model_digest TEXT, expires REAL NOT NULL DEFAULT 0);",
    "security.grants_legacy": "CREATE TABLE security_grants(provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT, generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER, PRIMARY KEY(provider,endpoint,data_type));",
}
assert DDL["security.consent"].split(";\n")[0].replace("IF NOT EXISTS ", "") + ";" == LEGACY_DDL["security.consent.legacy"].split("\n")[0]

PROFILES22 = [list(p) for p in D27["profiles18"] + D27["profiles4"]]
PROFILES4 = [
    ["LEGACY_SECURITY_G1U_TYPED_ONLY", ["security.consent.legacy", "security.grants_legacy"], [0, 1]],
    ["LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4", ["security.consent", "security.grants_legacy"], [0, 1]],
    ["LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST1", ["security.consent", "security.cost.legacy", "security.grants_legacy"], [0, 1]],
    ["LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9", ["security.consent", "security.cost", "security.cost.legacy", "security.grants_legacy"], [0, 1]],
]
FAMILY_OF = dict(zip([p[0] for p in PROFILES4], ["G1U_ONLY", "G1U_CONS2", "G1U_CONS2_COST1", "G1U_CONS2_COST2"]))
policy = golden["policies"] if "policies" in golden else None

# --- metadata model (D26 rule) ----------------------------------------------------------------
HEAD = {"schema_version": ["schema_version"], "objects": ["type", "name", "tbl_name", "sql"],
        "xinfo": ["cid", "name", "type", "notnull", "dflt_value", "pk", "hidden"],
        "fk": ["id", "seq", "table", "from", "to", "on_update", "on_delete", "match"],
        "index_list": ["seq", "name", "unique", "origin", "partial"],
        "index_xinfo": ["seqno", "cid", "name", "desc", "coll", "key"]}
metadata = {k: [list(v[0]), [list(r) for r in v[1]]] for k, v in D26["metadata"].items()}


def add_table_metadata(obj):
    name = obj["name"]
    rows = []
    for i, col in enumerate(obj["columns"]):
        default = None if col[3] is None else "".join("'" + tok[1].replace("'", "''") + "'" if tok[0] == "s" else tok[1] for tok in col[3])
        rows.append([i, col[0], col[1], int(col[2]), default, col[4], col[5]])
    metadata[f'PRAGMA main.table_xinfo("{name}")'] = [HEAD["xinfo"], rows]
    metadata[f'PRAGMA main.foreign_key_list("{name}")'] = [HEAD["fk"], []]
    assert not obj["foreign_keys"]
    names = [f"sqlite_autoindex_{name}_{i}" for i in range(1, len(obj["autoindexes"]) + 1)]
    metadata[f'PRAGMA main.index_list("{name}")'] = [HEAD["index_list"], [[i, n, 1, obj["autoindexes"][int(n.rsplit("_", 1)[1]) - 1][0], 0] for i, n in enumerate(reversed(names))]]
    columns = [c[0] for c in obj["columns"]]
    for n, (origin, keys) in zip(names, obj["autoindexes"], strict=True):
        metadata[f'PRAGMA main.index_xinfo("{n}")'] = [HEAD["index_xinfo"], [[i, columns.index(k[0]), k[0], int(k[1] == "DESC"), k[2], 1] for i, k in enumerate(keys)] + [[len(keys), -1, None, 0, "BINARY", 0]]]
    return names


for obj in t_objs:  # identical to the D26 transcription of the same CONS2 tables
    before = {k: v for k, v in metadata.items() if obj["name"] in k}
    add_table_metadata(obj)
    assert {k: metadata[k] for k in before} == before
gr_index = add_table_metadata(gr_obj)
assert gr_index == ["sqlite_autoindex_security_grants_1"]

# Stored sqlite_schema text of the replayed security_grants: the C04 statement, IF NOT EXISTS removed
# (the D26 hand rule that matched its executed QUOTA rows).
stmts = [s.strip() for s in C04_SCRIPT.split(";")]
gr_stmt = next(s for s in stmts if s.startswith("CREATE TABLE IF NOT EXISTS security_grants("))
GR_STORED = gr_stmt.replace("CREATE TABLE IF NOT EXISTS ", "CREATE TABLE ", 1)
assert GR_STORED.startswith("CREATE TABLE security_grants(\n" + " " * 24 + "provider TEXT") and GR_STORED.endswith("PRIMARY KEY(provider,endpoint,data_type))")
schema_key = "SELECT type,name,tbl_name,sql FROM main.sqlite_schema"
quota_schema = [list(r) for r in metadata[schema_key][1]] + [["table", "security_grants", "security_grants", GR_STORED], ["index", "sqlite_autoindex_security_grants_1", "security_grants", None]]
quota_schema.sort(key=lambda r: r[1])

# --- SQL program generator (validated on D26/D27 before use) --------------------------------
objects_of = {c[0]: [tuple(o) for o in c[3]] for c in COMPONENTS}
for name in ("g09.management", "library.core", "jobs.core", "content.core", "content.summary_requests", "capture.health", "storage.projection"):
    objects_of.setdefault(name, [(o["name"], o["kind"]) for o in gold[name]["model"]["objects"]])
models = {o["name"]: o for n in gold for o in gold[n]["model"]["objects"]}
models.update({o["name"]: o for o in t_objs})
models["security_grants"] = gr_obj


def index_names(table):
    obj = models[table]
    auto = [f"sqlite_autoindex_{table}_{i}" for i in range(1, len(obj.get("autoindexes", [])) + 1)]
    explicit = [o["name"] for o in models.values() if o["kind"] == "index" and o.get("table") == table]
    return sorted(auto + explicit)


def inventory(logical, sequence=False, override=None):
    tables = sorted(n for n, k in logical if k == "table")
    if sequence:
        tables = sorted(tables + ["sqlite_sequence"])
    program = ["PRAGMA main.schema_version", schema_key, "PRAGMA main.table_list"]
    for table in tables:
        program += [f'PRAGMA main.table_xinfo("{table}")', f'PRAGMA main.index_list("{table}")']
        present = set(map(tuple, logical))
        names = [] if table == "sqlite_sequence" else (override or {}).get(table, [ix for ix in index_names(table) if ix.startswith("sqlite_autoindex_") or (ix, "index") in present])
        program += [f'PRAGMA main.index_xinfo("{ix}")' for ix in names]
    return program + ["PRAGMA main.schema_version"]


def shape_program(component):
    program = ["PRAGMA main.schema_version", schema_key]
    for name, kind in sorted(objects_of[component]):
        if kind != "table":
            continue
        program += [f'PRAGMA main.{op}("{name}")' for op in ("table_xinfo", "foreign_key_list", "index_list")]
        program += [f'PRAGMA main.index_xinfo("{ix}")' for ix in reversed([i for i in index_names(name) if i.startswith("sqlite_autoindex_")])]
    for name, kind in sorted(objects_of[component]):
        if kind == "index":
            raise AssertionError("no explicit index in D28 security components")
    return program + ["PRAGMA main.schema_version"]


for name in ("security.consent", "security.cost", "security.cost.legacy"):
    assert shape_program(name) == D26["shape"][name], name
LS017_OVERRIDE = {"security_cost_requests": ["sqlite_autoindex_security_cost_requests_1"]}
# Reproduce D26 inventory prefixes for every row whose logical set is listed (validates index naming).
for ident, cfg in D26["configs26"].items():
    p = D26["prefix26"][ident]
    logical = [tuple(o) for o in cfg["logical"]]
    if ident in ("PRIVATE-LS022",) or not p["inventory2"]:
        continue
    # LS017 (u-cost1) rebuilt security_cost_requests without UNIQUE: one autoindex only.
    override = LS017_OVERRIDE if ident == "PRIVATE-LS017" else None
    assert p["inventory2"] == inventory(logical, override=override), ident
    assert p["d22"][0] == "SELECT count(*) FROM main.sqlite_schema"
    if ident != "PRIVATE-LS021":
        assert p["d22"] == ["SELECT count(*) FROM main.sqlite_schema"] + inventory(logical, override=override), ident
for ident, cfg in D27["configs17"].items():
    p = D27["prefix17"][ident]
    if p["inventory2"]:
        assert p["inventory2"] == inventory([tuple(o) for o in cfg["logical"]], cfg["sequence"]), ident

# --- D28 rows -----------------------------------------------------------------------------------
T = [(n, "table") for n in T_NAMES]
GR = [("security_grants", "table")]
CONS2 = objects_of["security.consent"]
V1 = objects_of["security.cost.legacy"]
V2 = objects_of["security.cost"]
LIB = objects_of["library.core"]
G = objects_of["g09.management"]
ROWS = []


def row(i, family, profile, label, version, expected, first="NONE"):
    ROWS.append([f"PRIVATE-GU{i:03}", family, "N", profile, label, version, expected, first])


row(1, "PASS", 0, "c04", 0, "KNOWN_LEGACY")
row(2, "PASS", 0, "c04", 1, "KNOWN_LEGACY")
for i, profile, label in [(3, 1, "cons2-gr"), (5, 2, "cost1-gr"), (7, 3, "cost2-gr")]:
    row(i, "PASS", profile, label, 0, "KNOWN_LEGACY")
    row(i + 1, "PASS", profile, label, 1, "KNOWN_LEGACY")
row(9, "VERSION", 0, "c04", 2, "INVALID")
row(10, "VERSION", 0, "c04", 3, "UNSUPPORTED")
row(11, "SHAPE", 0, "c04-shape-gr", 0, "INVALID", "FP_MISMATCH")
row(12, "SHAPE", 0, "c04-shape-local", 0, "INVALID", "FP_MISMATCH")
row(13, "SHAPE", 1, "cons2-gr-shape-gr", 0, "INVALID", "FP_MISMATCH")
for i, label, version in [(14, "c04-untyped", 0), (15, "c05", 0), (16, "t-gr-cost2", 0), (17, "library-c04", 1),
                          (18, "gr-only", 0), (19, "cons2-no-meta-gr", 0), (20, "current-s-cons-gr", 2)]:
    row(i, "MATCH", 0, label, version, "NONE")
for i, label in [(21, "quota-R"), (22, "quota-R-1"), (23, "quota-T"), (24, "quota-T-1")]:
    row(i, "QUOTA", 3, label, 0, "INDETERMINATE" if label.endswith("-1") else "KNOWN_LEGACY", "LIMIT" if label.endswith("-1") else "NONE")
assert Counter(r[1] for r in ROWS) == {"PASS": 8, "VERSION": 2, "SHAPE": 3, "MATCH": 7, "QUOTA": 4}

LOGICAL = {
    "c04": T + GR, "c04-shape-gr": T + GR, "c04-shape-local": T + GR, "c04-untyped": T + GR,
    "cons2-gr": CONS2 + GR, "cons2-gr-shape-gr": CONS2 + GR, "cost1-gr": CONS2 + V1 + GR,
    "cost2-gr": CONS2 + V1 + V2 + GR, "c05": T + GR + V1, "t-gr-cost2": T + GR + V1 + V2,
    "library-c04": LIB + T + GR, "gr-only": GR,
    "cons2-no-meta-gr": [o for o in CONS2 if o[0] != "security_consent_meta"] + GR,
    "current-s-cons-gr": CONS2 + G + GR,
}
for label in ("quota-R", "quota-R-1", "quota-T", "quota-T-1"):
    LOGICAL[label] = LOGICAL["cost2-gr"]
SHAPE_CHANGE = {
    "c04-shape-gr": ["security_grants", "allowed INTEGER", "allowed TEXT", "security.grants_legacy"],
    "c04-shape-local": ["security_local_endpoints", "model_digest TEXT", "model_digest TEXT COLLATE NOCASE", "security.consent.legacy"],
    "cons2-gr-shape-gr": ["security_grants", "allowed INTEGER", "allowed TEXT", "security.grants_legacy"],
}
profile_objects = [frozenset(o for n in p[1] for o in objects_of[n]) for p in PROFILES4]
old_objects = []
for p in PROFILES22:
    comps = {c[0]: c for c in D27["components"] + D26["components"]}
    old_objects.append(frozenset(tuple(o) for n in p[1] for o in comps[n][3]))
assert len(set(profile_objects + old_objects)) == 26
configs, prefixes, dtos = {}, {}, {}
for ident, family, origin, profile, label, version, expected, first in ROWS:
    logical = sorted(set(LOGICAL[label]))
    assert len(logical) == len(LOGICAL[label])
    matched = [i for i, objs in enumerate(profile_objects) if objs == frozenset(logical)]
    old_match = [i for i, objs in enumerate(old_objects) if objs == frozenset(logical)]
    assert not old_match
    # GU014: the untyped table has the G1U_ONLY object names, but projection is None (untyped column).
    want = [0] if label == "c04-untyped" else ([] if family == "MATCH" else [profile])
    assert matched == want, (ident, matched)
    configs[ident] = {"logical": [list(o) for o in logical], "shape_change": SHAPE_CHANGE.get(label)}
    inv = inventory(logical)
    p = {"d22": ["SELECT count(*) FROM main.sqlite_schema"] + inv, "inventory2": inv, "shape": [], "version": []}
    if family != "MATCH":
        names = PROFILES4[profile][1]
        stop = names.index(SHAPE_CHANGE[label][3]) if family == "SHAPE" else len(names) - 1
        p["shape"] = sum((shape_program(n) for n in names[: stop + 1]), [])
        if family in ("PASS", "VERSION") or label in ("quota-R", "quota-T"):
            p["version"] = ["PRAGMA main.user_version"]
    prefixes[ident] = p
    if expected == "KNOWN_LEGACY":
        p4 = PROFILES4[profile]
        dtos[ident] = {"kind": "KNOWN_LEGACY", "reason": "MIGRATION_REQUIRED", "physical_version": version,
                       "profile_id": p4[0],
                       "components": [{"name": c[0], "version": c[1], "fingerprint": c[2]} for c in COMPONENTS if c[0] in p4[1]],
                       "pointer": {"kind": "ABSENT"}}

# --- QUOTA by hand: COST2_META9 shape over the D26 transcription + replayed security_grants -----
metadata[schema_key] = [HEAD["objects"], quota_schema]
program = sum((shape_program(n) for n in PROFILES4[3][1]), [])
usage, details = [0, 0], []
for ordinal, sql in enumerate(program, 1):
    header, rows = metadata[sql]
    hb = sum(len(x.encode("utf8")) for x in header)
    cb = sum(len(x.encode("utf8")) for r in rows for x in r if type(x) is str)
    usage[0] += len(rows)
    usage[1] += hb + cb
    details.append({"ordinal": ordinal, "SQL": sql, "rows_count": len(rows), "header_UTF8": hb, "cell_UTF8": cb, "usage_after": list(usage)})
QUOTA = {"R": usage[0], "T": usage[1], "R_minus1": usage[0] - 1, "T_minus1": usage[1] - 1, "queries": len(program), "details": details,
         "first_failure_minus1": len(program), "minus1_cut": "final schema_version: R-1 at its offered row, T-1 at its header before fetch",
         "per_component_reset_would_hide": {"max_single_component_R": None}}
per = {}
for name in PROFILES4[3][1]:
    u = [0, 0]
    for sql in shape_program(name):
        header, rows = metadata[sql]
        u[0] += len(rows)
        u[1] += sum(len(x.encode()) for x in header) + sum(len(x.encode()) for r in rows for x in r if type(x) is str)
    per[name] = u
QUOTA["per_component_reset_would_hide"] = per
assert all(u[0] < QUOTA["R"] - 1 and u[1] < QUOTA["T"] - 1 for u in per.values())
assert program[-1] == "PRAGMA main.schema_version" and details[-1]["rows_count"] == 1

# --- D28-AM1 (LS016) and D28-AM2 ----------------------------------------------------------------
ls016 = next(r for r in D26["rows26"] if r[0] == "PRIVATE-LS016")
assert ls016 == ["PRIVATE-LS016", "MATCH", "N", 0, "u-only", 0, "NONE", "NONE"]
assert sorted(map(tuple, D26["configs26"]["PRIVATE-LS016"]["logical"])) == sorted(T + GR)
am1_prefix = json.loads(json.dumps(D26["prefix26"]["PRIVATE-LS016"]))
assert am1_prefix["shape"] == [] and am1_prefix["version"] == []
assert am1_prefix["inventory2"] == inventory(sorted(T + GR))
am1_prefix["shape"] = shape_program("security.consent.legacy") + shape_program("security.grants_legacy")
am1_prefix["version"] = ["PRAGMA main.user_version"]
AM1 = {"PRIVATE-LS016": {"original_row": ls016, "original_config": D26["configs26"]["PRIVATE-LS016"],
                         "original_prefix": D26["prefix26"]["PRIVATE-LS016"], "prefix": am1_prefix,
                         "dto": {"kind": "KNOWN_LEGACY", "reason": "MIGRATION_REQUIRED", "physical_version": 0,
                                 "profile_id": "LEGACY_SECURITY_G1U_TYPED_ONLY",
                                 "components": [{"name": c[0], "version": c[1], "fingerprint": c[2]} for c in COMPONENTS_LEGACY],
                                 "pointer": {"kind": "ABSENT"}}}}
ls017 = next(r for r in D26["rows26"] if r[0] == "PRIVATE-LS017")
assert ls017[3:7] == [1, "u-cost1", 0, "NONE"]
ls017_logical = sorted(map(tuple, D26["configs26"]["PRIVATE-LS017"]["logical"]))
assert all(frozenset(ls017_logical) != o for o in profile_objects + old_objects)
assert D26["prefix26"]["PRIVATE-LS017"]["inventory2"] == inventory(ls017_logical, override=LS017_OVERRIDE)
assert D26["prefix26"]["PRIVATE-LS017"]["shape"] == D26["prefix26"]["PRIVATE-LS017"]["version"] == []

# --- registry hand rows for GU020 (valid current F2_S_CONS) ------------------------------------
REGISTRY_F2_S_CONS = [["g09.management", 1, gold["g09.management"]["expected_fingerprint"], "F2_S_CONS"],
                      ["security.consent", 2, gold["security.consent"]["expected_fingerprint"], "F2_S_CONS"]]
POINTER_NORMAL = [1, "a" * 32, None, 0, "NORMAL", None]
UNTYPED_GR_DDL = "CREATE TABLE security_grants(provider, endpoint, data_type, grant_id, generation, epoch, expires, allowed, PRIMARY KEY(provider,endpoint,data_type))"
assert [c[0] for c in g1u["model"]["objects"][0]["columns"]] == ["provider", "endpoint", "data_type", "grant_id", "generation", "epoch", "expires", "allowed"]

# --- schema.py coordinates (BASE) --------------------------------------------------------------
src = raw["src/recoryn/schema.py"].decode().split("\n")
assert src[82] == "_IDENTIFIERS = frozenset(" and src[89] == ")" and src[90].startswith("_COLLATIONS")
assert src[3115].startswith("    known = frozenset(name for component in _CP_COMPONENTS")
assert src[3745].startswith("        for _profile_id, names, _versions in _LEGACY_INSPECTION_PROFILES:")
assert src[3770].startswith("        physical = _inventory_stamp(")
assert src[3786] == '        return _SchemaInspectionFacts("INVALID", "SCHEMA_COMPONENT_MISMATCH", None, None, (), None)'
assert src[3804].startswith("_LEGACY_INSPECTION_PROFILES")

HAND = {
    "components": COMPONENTS, "components_legacy": COMPONENTS_LEGACY, "legacy_DDL": LEGACY_DDL,
    "legacy_wires": {"security.consent.legacy": T_WIRE, "security.grants_legacy": GR_WIRE},
    "profiles22": PROFILES22, "profiles4": PROFILES4,
    "profile_golden_family": FAMILY_OF,
    "C04_SCRIPT": C04_SCRIPT, "C04_COLUMNS_SQL": C04_COLUMNS_SQL, "C04_ALTER": C04_ALTER,
    "C05_LEDGER_SCRIPT": C05_LEDGER_SCRIPT, "UNTYPED_GR_DDL": UNTYPED_GR_DDL,
    "source_refs": {"consent": ["30703fe", "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc", "65-77 executescript, 78-85 conditional ALTER; INSERT 86-89 omitted (data, not schema)"],
                    "ledger": ["30703fe", "5eb103cfa37b93e1045b2a557fff45866775bf8b", "38-47 executescript"]},
    "registry_F2_S_CONS": REGISTRY_F2_S_CONS, "pointer_normal": POINTER_NORMAL,
    "rows24": ROWS, "configs24": configs, "prefix24": prefixes, "dto24": dtos,
    "shape": {n: shape_program(n) for n in ("security.consent", "security.consent.legacy", "security.cost", "security.cost.legacy", "security.grants_legacy")},
    "quota": QUOTA, "AM1": AM1,
    "identifier_addition": ["security_grants"],
    "gr_types_30703fe": TYPES30, "t_object_names": list(T_NAMES),
}
out = {"BASE": "fb6c500b7e314ba69c5c583af98741c73f3930ba", "base_tar_sha256": sha((H / "base-fb6c500-blobs.tar").read_bytes()),
       "golden_sha256": GOLD_SHA, "D26_HAND_SHA256": D26_SHA, "D27_HAND_SHA256": D27_SHA,
       "hand": HAND, "metadata_quota_db": metadata,
       "inputs": {"scope_r2": sha((R / "build/g09a-d28-g1u/r2/scope.md").read_bytes()),
                  "decisions_r1": sha((R / "build/g09a-d28-g1u/decisions-r1.json").read_bytes()),
                  "r2_review": sha((R / "build/g09a-d28-g1u/root-eval/r2-review.md").read_bytes()),
                  "hand_wires": sha((R / "build/g09a-d28-g1u/r2/hand-wires.json").read_bytes())}}
save("hand-oracle.json", out)
print(json.dumps({"rows": len(ROWS), "R": QUOTA["R"], "T": QUOTA["T"], "queries": QUOTA["queries"], "per_component": per,
                  "gr_stored_len": len(GR_STORED), "prefix_lens": {k: [len(v[p]) for p in ("d22", "inventory2", "shape", "version")] for k, v in prefixes.items()}}, indent=1))
