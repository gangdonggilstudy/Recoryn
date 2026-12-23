"""G09a-D28-G1U test/doc static check (p9 review subagent B).

Standard library only. No product import, no pytest, no SQLite execution.
git is used read-only (cat-file / rev-parse). Literal dicts are parsed with
ast.literal_eval from the candidate test text (parsing only, no execution).
"""

import ast
import hashlib
import json
import re
import subprocess
import sys

ROOT = "D:/project/Recoryn"
UNIT = ROOT + "/build/g09a-d28-g1u"
IMPL = UNIT + "/impl"
CAND = IMPL + "/candidate"
RESULTS = []


def check(name, ok, detail=""):
    RESULTS.append((name, bool(ok), detail))
    print(("OK   " if ok else "FAIL ") + name + (" | " + str(detail) if detail else ""))


def git(*args):
    return subprocess.run(["git", "-C", ROOT, *args], capture_output=True, check=True).stdout


def blob(spec):
    return git("cat-file", "blob", spec)


def rev(spec):
    return git("rev-parse", spec).decode().strip()


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(path):
    with open(path, "rb") as f:
        return f.read()


def norm(x):
    return json.loads(json.dumps(x))


def literal_block(lines, start_prefix, stop_prefix):
    start = next(i for i, l in enumerate(lines) if l.startswith(start_prefix))
    stop = next(i for i in range(start + 1, len(lines)) if lines[i].startswith(stop_prefix))
    text = "\n".join(lines[start:stop])
    return start + 1, stop, ast.literal_eval(text.split("=", 1)[1].strip())


def apply_unified(base_lines, diff_text):
    out, pos = [], 0
    lines = diff_text.split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"^@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", lines[i])
        if not m:
            i += 1
            continue
        old_start = int(m.group(1)) - 1
        out.extend(base_lines[pos:old_start])
        pos = old_start
        i += 1
        removed = 0
        while i < len(lines) and not lines[i].startswith("@@"):
            l = lines[i]
            if l.startswith(" "):
                assert base_lines[pos] == l[1:], ("context", pos + 1)
                out.append(l[1:])
                pos += 1
            elif l.startswith("-"):
                assert base_lines[pos] == l[1:], ("removed", pos + 1)
                pos += 1
                removed += 1
            elif l.startswith("+"):
                out.append(l[1:])
            elif l == "":
                pass
            i += 1
    out.extend(base_lines[pos:])
    return out


# ---------------------------------------------------------------- 0. git facts
B4 = "4d7b297"
check("BASE full", rev(B4) == "4d7b29756915d7a9b3be243be53d34a90f6e2546", rev(B4))
check(
    "BASE tree 8fe22de2fdb1f48d370123bb6e7e66c8b2b1a08c",
    rev(B4 + "^{tree}") == "8fe22de2fdb1f48d370123bb6e7e66c8b2b1a08c",
)
six = [
    "src/recoryn/schema.py",
    "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
    "tests/unit/test_schema_catalog.py",
    "tests/property/test_management_wire_case_space.py",
    "docs/testing/g09-migration-backup-cases.md",
    "docs/implementation/v1-gap-plan.md",
    "tests/fixtures/g09_schema_v1.json",
]
for p in six:
    check("blob fb6c500==4d7b297 " + p, rev("fb6c500:" + p) == rev(B4 + ":" + p))
for p in six[4:6]:
    check("doc blob cf1e561==4d7b297 " + p, rev("cf1e561:" + p) == rev(B4 + ":" + p))

# ---------------------------------------------------------------- 1. test diff exactness
for rel, diffname, want_sha in [
    (
        "tests/unit/test_schema_catalog.py",
        "test_schema_catalog.py.diff",
        "18068429863053b8227729b46f9c0a06cca34d7e39d857cfd2d6020f69dce32a",
    ),
    (
        "tests/property/test_management_wire_case_space.py",
        "test_management_wire_case_space.py.diff",
        "2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83",
    ),
]:
    cand = read(CAND + "/" + rel)
    base = blob(B4 + ":" + rel)
    check("cand sha " + rel, sha(cand) == want_sha, sha(cand)[:16])
    check("cand CR/BOM 0 " + rel, b"\r" not in cand and not cand.startswith(b"\xef\xbb\xbf"))
    diff = read(IMPL + "/diffs-r4/" + diffname).decode("utf8")
    rebuilt = apply_unified(base.decode("utf8").split("\n"), diff)
    check("diff-r4 applied to BASE == candidate " + rel, "\n".join(rebuilt).encode("utf8") == cand)
    minus = [l for l in diff.split("\n") if l.startswith("-") and not l.startswith("---")]
    plus = [l for l in diff.split("\n") if l.startswith("+") and not l.startswith("+++")]
    print("     +%d/-%d" % (len(plus), len(minus)))

# ---------------------------------------------------------------- 2. hand literals
test_text = read(CAND + "/tests/unit/test_schema_catalog.py").decode("utf8")
L = test_text.split("\n")
d28_line, _, D28 = literal_block(L, "_D28_HAND = {", "_D28_HAND_SHA256 =")
am1_line, _, AM1 = literal_block(L, "_D28_AM1_LS016 = {", "def _d28_replay_c04")
d26_line, _, D26 = literal_block(L, "_D26_HAND = {", "_D26_HAND_SHA256 =")
d27_line, _, D27 = literal_block(L, "_D27_HAND = {", "_D27_HAND_SHA256 =")
print("     _D28_HAND line", d28_line, "AM1 line", am1_line, "D26", d26_line, "D27", d27_line)


def canon(x):
    return sha(json.dumps(x, ensure_ascii=True, sort_keys=True, separators=(",", ":")).encode("utf8"))


check("_D28_HAND canonical sha == 51ec8942", canon(D28) == "51ec8942edb20eea36cf6ef2b5e7861d12db30f055ef6bcb8a8a271146aa8c18")
check("_D26_HAND canonical sha == 3f08ee49 (preserved)", canon(D26) == "3f08ee497b284bc4c90a3a06e595985e24e83760fc3b74899b6a3e3f4fe219ac")
check("_D27_HAND canonical sha == 4d945efc", canon(D27) == "4d945efcfa0d6771bb9515ed588fc417c8fbcadc61ed070e9fd33f7fd3baa0d4")
check('_D26_HAND_SHA256 literal unchanged in text', '_D26_HAND_SHA256 = "3f08ee497b284bc4c90a3a06e595985e24e83760fc3b74899b6a3e3f4fe219ac"' in test_text)

oracle_raw = read(IMPL + "/hand-oracle.json")
check("hand-oracle sha 4ebe98de (precode seal)", sha(oracle_raw).startswith("4ebe98de"), sha(oracle_raw)[:16])
oracle = json.loads(oracle_raw)
check("_D28_HAND == hand-oracle.hand (all 25 keys)", norm(D28) == norm(oracle["hand"]))
if norm(D28) != norm(oracle["hand"]):
    for k in oracle["hand"]:
        if norm(D28.get(k)) != norm(oracle["hand"][k]):
            print("     differs:", k)
check("hand-oracle D26/D27 sha literal", oracle["D26_HAND_SHA256"].startswith("3f08ee49") and oracle["D27_HAND_SHA256"].startswith("4d945efc"))
check("_D28_HAND.AM1.LS016 == _D28_AM1_LS016", norm(D28["AM1"]["PRIVATE-LS016"]) == norm(AM1))

seal = json.loads(read(IMPL + "/precode-seal.json"))
for name, meta in seal.items():
    path = IMPL + "/" + name
    data = read(path)
    check("precode-seal " + name, len(data) == meta["bytes"] and sha(data) == meta["sha256"])
check("precode-seal.json sha d2bb5c1c", sha(read(IMPL + "/precode-seal.json")).startswith("d2bb5c1c"))
prep = read(IMPL + "/prepare-hand.py").decode("utf8")
imports = sorted(set(re.findall(r"^\s*(?:import|from)\s+([\w.]+)", prep, re.M)))
check("prepare-hand.py imports stdlib only (no recoryn/sqlite3)", not any(m.startswith(("recoryn", "sqlite3")) for m in imports), imports)

# ---------------------------------------------------------------- 3. hand wires (r2) / AM0 / golden
hw = json.loads(read(UNIT + "/r2/hand-wires.json"))
print("     hand-wires keys", list(hw))
am0 = read(UNIT + "/r3/am0.md")
check("am0.md 7904 B / 57151167", len(am0) == 7904 and sha(am0) == "571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb")
am0_wires = re.findall(r"```text\n(.*?)\n```", am0.decode("utf8"), re.S)
for key, entry in hw.items():
    if not isinstance(entry, dict) or "wire_utf8" not in entry:
        continue
    comp = entry["component"]
    w = entry["wire_utf8"]
    wb = w.encode("utf8")
    check("hand-wires %s len/fp self-consistent" % comp, len(wb) == entry["byte_length"] and entry["fingerprint"] == "recoryn-shape-v1:" + sha(wb))
    check("_D28_HAND.legacy_wires[%s] == r2 hand-wires" % comp, D28["legacy_wires"][comp] == w)
    check("am0.md text block contains %s wire" % comp, w in am0_wires)
    fp = next(c[2] for c in D28["components_legacy"] if c[0] == comp)
    check("components_legacy FP %s == hand-wires FP" % comp, fp == entry["fingerprint"])
check("hand-wires FPs 33ae4fbb / 3510b4e7", {c[2][17:25] for c in D28["components_legacy"]} == {"3510b4e7", "33ae4fbb"})

golden_raw = blob(B4 + ":tests/fixtures/g09_schema_v1.json")
check("golden sha 8b361190", sha(golden_raw).startswith("8b3611904a5db637"))
golden = json.loads(golden_raw)
g1u = json.loads(golden["legacy_variants"]["G1U"]["expected_wire_utf8"])
check("golden G1U wire reproduces with compact dump", json.dumps(g1u, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False) == golden["legacy_variants"]["G1U"]["expected_wire_utf8"])
types30703 = D28["gr_types_30703fe"]
for col in g1u["objects"][0]["columns"]:
    col[1] = types30703[col[0]]
g1u["component"] = "security.grants_legacy"
typed_wire = json.dumps(g1u, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
check("independent typed GR wire (from golden wire, not model) == hand", typed_wire == D28["legacy_wires"]["security.grants_legacy"])
cons = json.loads(golden["components"]["security.consent"]["expected_wire_utf8"])
cons["component"] = "security.consent.legacy"
cons["version"] = 1
cons["objects"] = [o for o in cons["objects"] if o["name"] in ("security_execution", "security_sessions", "security_local_endpoints")]
trio_wire = json.dumps(cons, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
check("independent trio wire (from golden consent wire) == hand", trio_wire == D28["legacy_wires"]["security.consent.legacy"])

# ---------------------------------------------------------------- 4. 30703fe SQL literal replay
check("rev 30703fe consent blob be085f2c", rev("30703fe:src/recoryn/security/consent.py") == "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc")
check("rev 30703fe ledger blob 5eb103cf", rev("30703fe:src/recoryn/security/ledger.py") == "5eb103cfa37b93e1045b2a557fff45866775bf8b")
consent = blob("be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc")
ledger = blob("5eb103cfa37b93e1045b2a557fff45866775bf8b")
check("30703fe blobs LF only", b"\r" not in consent and b"\r" not in ledger)
cl = consent.decode("utf8").split("\n")
ll = ledger.decode("utf8").split("\n")


def triple(lines, a, b):
    seg = "\n".join(lines[a - 1 : b])
    i = seg.index('"""') + 3
    j = seg.rindex('"""')
    assert '"""' not in seg[i:j]
    return seg[i:j], seg


c04, seg65 = triple(cl, 65, 77)
check("consent:65 starts executescript", cl[64].strip() == 'self._db.executescript("""' and cl[76].strip() == '""")')
check("C04_SCRIPT == consent.py@30703fe 65-77 executescript text (bytes)", D28["C04_SCRIPT"].encode("utf8") == c04.encode("utf8"), (len(c04), len(D28["C04_SCRIPT"])))
q78 = re.findall(r'"([^"]+)"', "\n".join(cl[77:85]))
print("     consent 78-85 quoted:", q78)
check("C04_COLUMNS_SQL == consent:80", D28["C04_COLUMNS_SQL"] in q78 and cl[79].strip() == 'for row in self._db.execute("PRAGMA table_info(security_local_endpoints)")')
check("C04 condition consent:82 'expires' not in columns", cl[81].strip() == 'if "expires" not in columns:')
check("C04_ALTER == consent:84", cl[83].strip() == '"' + D28["C04_ALTER"] + '"')
check("consent 86-89 is INSERT (omitted)", cl[85].strip() == "self._db.execute(" and cl[86].strip().startswith('"INSERT INTO security_execution'))
c05, _ = triple(ll, 38, 47)
check("ledger:38/47 executescript bounds", ll[37].strip() == 'self._db.executescript("""' and ll[46].strip() == '""")')
check("C05_LEDGER_SCRIPT == ledger.py@30703fe 38-47 (bytes, UNIQUE kept)", D28["C05_LEDGER_SCRIPT"].encode("utf8") == c05.encode("utf8") and "UNIQUE(provider,request_id)" in c05, (len(c05), len(D28["C05_LEDGER_SCRIPT"])))
check("source_refs", D28["source_refs"] == {"consent": ["30703fe", "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc", "65-77 executescript, 78-85 conditional ALTER; INSERT 86-89 omitted (data, not schema)"], "ledger": ["30703fe", "5eb103cfa37b93e1045b2a557fff45866775bf8b", "38-47 executescript"]})
m = re.search(r"CREATE TABLE IF NOT EXISTS security_grants\((.*?)PRIMARY KEY", c04, re.S)
cols = [c.strip().split() for c in m.group(1).replace("\n", " ").split(",") if c.strip()]
check("gr_types_30703fe == consent:68-71 column types", dict((c[0], c[1]) for c in cols) == types30703, cols)
comment_idx = next(i for i, l in enumerate(L) if l.startswith("def _d28_replay_c04"))
comment = "\n".join(L[comment_idx : comment_idx + 6])
check("INSERT omission written next to replay literal", "INSERT (lines 86-89)" in comment and "omitted" in comment and "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc" in comment, comment_idx + 1)

# ---------------------------------------------------------------- 5. rows / scope §8
rows = D28["rows24"]
scope8 = {
    1: ("PASS", 0, 0, "KNOWN_LEGACY"), 2: ("PASS", 0, 1, "KNOWN_LEGACY"),
    3: ("PASS", 1, 0, "KNOWN_LEGACY"), 4: ("PASS", 1, 1, "KNOWN_LEGACY"),
    5: ("PASS", 2, 0, "KNOWN_LEGACY"), 6: ("PASS", 2, 1, "KNOWN_LEGACY"),
    7: ("PASS", 3, 0, "KNOWN_LEGACY"), 8: ("PASS", 3, 1, "KNOWN_LEGACY"),
    9: ("VERSION", 0, 2, "INVALID"), 10: ("VERSION", 0, 3, "UNSUPPORTED"),
    11: ("SHAPE", 0, 0, "INVALID"), 12: ("SHAPE", 0, 0, "INVALID"), 13: ("SHAPE", 1, 0, "INVALID"),
    14: ("MATCH", None, 0, "NONE"), 15: ("MATCH", None, 0, "NONE"), 16: ("MATCH", None, 0, "NONE"),
    17: ("MATCH", None, 1, "NONE"), 18: ("MATCH", None, 0, "NONE"), 19: ("MATCH", None, 0, "NONE"),
    20: ("MATCH", None, 2, "NONE"),
    21: ("QUOTA", 3, 0, "KNOWN_LEGACY"), 22: ("QUOTA", 3, 0, "INDETERMINATE"),
    23: ("QUOTA", 3, 0, "KNOWN_LEGACY"), 24: ("QUOTA", 3, 0, "INDETERMINATE"),
}
bad = []
for r in rows:
    n = int(r[0][-3:])
    fam, prof, phys, exp = scope8[n]
    if (r[1], r[5], r[6]) != (fam, phys, exp) or (prof is not None and r[3] != prof):
        bad.append(r)
check("rows24 IDs GU001..024 in order", [r[0] for r in rows] == ["PRIVATE-GU%03d" % i for i in range(1, 25)])
check("rows24 family/profile/physical/expected match scope §8", not bad, bad)
from collections import Counter

check("family counts 8/2/3/7/4", Counter(r[1] for r in rows) == {"PASS": 8, "VERSION": 2, "SHAPE": 3, "MATCH": 7, "QUOTA": 4})
check("QUOTA first LIMIT only on -1 rows", [r[7] for r in rows[20:]] == ["NONE", "LIMIT", "NONE", "LIMIT"])
cfg = D28["configs24"]
trio = {"security_execution", "security_sessions", "security_local_endpoints"}
cons2 = trio | {"security_consent_meta", "security_grants_v2"}
v1 = {"security_cost_meta", "security_cost_accounts", "security_cost_requests"}
v2 = {"security_cost_meta_v2", "security_cost_accounts_v2", "security_cost_requests_v2", "security_cost_usage_events"}
gr = {"security_grants"}
lib = {"sessions", "chunks", "deleted_sessions", "storage_events"}
want_logical = {
    1: trio | gr, 2: trio | gr, 3: cons2 | gr, 4: cons2 | gr, 5: cons2 | v1 | gr, 6: cons2 | v1 | gr,
    7: cons2 | v1 | v2 | gr, 8: cons2 | v1 | v2 | gr, 9: trio | gr, 10: trio | gr, 11: trio | gr,
    12: trio | gr, 13: cons2 | gr, 14: trio | gr, 15: trio | gr | v1, 16: trio | gr | v1 | v2,
    17: lib | trio | gr, 18: gr, 19: (cons2 - {"security_consent_meta"}) | gr,
    20: cons2 | gr | {"recoryn_schema_components", "recoryn_maintenance"},
    21: cons2 | v1 | v2 | gr, 22: cons2 | v1 | v2 | gr, 23: cons2 | v1 | v2 | gr, 24: cons2 | v1 | v2 | gr,
}
lbad = [i for i in range(1, 25) if {o[0] for o in cfg["PRIVATE-GU%03d" % i]["logical"]} != want_logical[i] or any(o[1] != "table" for o in cfg["PRIVATE-GU%03d" % i]["logical"])]
check("configs24 logical object sets match scope §8 inputs", not lbad, lbad)
sc = {i: cfg["PRIVATE-GU%03d" % i]["shape_change"] for i in (11, 12, 13)}
check("GU011/013 allowed INTEGER->TEXT on security_grants; GU012 model_digest COLLATE NOCASE", sc[11] == sc[13] == ["security_grants", "allowed INTEGER", "allowed TEXT", "security.grants_legacy"] and sc[12] == ["security_local_endpoints", "model_digest TEXT", "model_digest TEXT COLLATE NOCASE", "security.consent.legacy"])
check("no other shape_change", all(cfg["PRIVATE-GU%03d" % i]["shape_change"] is None for i in range(1, 25) if i not in (11, 12, 13)))
check("labels by row", [r[4] for r in rows] == ["c04", "c04", "cons2-gr", "cons2-gr", "cost1-gr", "cost1-gr", "cost2-gr", "cost2-gr", "c04", "c04", "c04-shape-gr", "c04-shape-local", "cons2-gr-shape-gr", "c04-untyped", "c05", "t-gr-cost2", "library-c04", "gr-only", "cons2-no-meta-gr", "current-s-cons-gr", "quota-R", "quota-R-1", "quota-T", "quota-T-1"])
check("UNTYPED_GR_DDL has no column types", D28["UNTYPED_GR_DDL"] == "CREATE TABLE security_grants(provider, endpoint, data_type, grant_id, generation, epoch, expires, allowed, PRIMARY KEY(provider,endpoint,data_type))")

# prefix lens vs doc / prepare stdout
pref = D28["prefix24"]
lens = {k: [len(v[p]) for p in ("d22", "inventory2", "shape", "version")] for k, v in pref.items()}
stdout = json.loads(read(IMPL + "/prepare-hand.stdout.json"))
check("prefix lens == prepare-hand.stdout", lens == stdout["prefix_lens"])
doc_pref = {
    1: [16, 15, 21, 1], 3: [22, 21, 29, 1], 5: [31, 30, 44, 1], 7: [44, 43, 64, 1],
    9: [16, 15, 21, 1], 11: [16, 15, 21, 0], 12: [16, 15, 14, 0], 13: [22, 21, 29, 0],
    14: [16, 15, 0, 0], 15: [25, 24, 0, 0], 16: [38, 37, 0, 0], 17: [28, 27, 0, 0], 18: [8, 7, 0, 0],
    19: [20, 19, 0, 0], 20: [27, 26, 0, 0], 21: [44, 43, 64, 1], 22: [44, 43, 64, 0],
}
dbad = [i for i, v in doc_pref.items() if lens["PRIVATE-GU%03d" % i] != v]
check("doc table prefix numbers == hand prefix24", not dbad, dbad)
check("PASS 0/1 pairs share prefix", all(pref["PRIVATE-GU%03d" % i] == pref["PRIVATE-GU%03d" % (i + 1)] for i in (1, 3, 5, 7)))

# dto
dto = D28["dto24"]
check("dto24 keys = PASS 8 + GU021/023", sorted(dto) == ["PRIVATE-GU%03d" % i for i in (1, 2, 3, 4, 5, 6, 7, 8, 21, 23)])
prof4 = {p[0]: p for p in D28["profiles4"]}
fpmap = {c[0]: (c[1], c[2]) for c in D28["components"]}
dbad = []
for k, v in dto.items():
    r = next(x for x in rows if x[0] == k)
    p = D28["profiles4"][r[3]]
    comps = [(c["name"], c["version"], c["fingerprint"]) for c in v["components"]]
    if v["kind"] != "KNOWN_LEGACY" or v["reason"] != "MIGRATION_REQUIRED" or v["physical_version"] != r[5] or v["profile_id"] != p[0] or comps != [(n,) + fpmap[n] for n in p[1]] or v["pointer"] != {"kind": "ABSENT"}:
        dbad.append(k)
check("dto24 consistent with profiles4 + hand FPs + row physical", not dbad, dbad)
am0_text = am0.decode("utf8")
check("profiles4 ids/components/physical == AM0 4항", all(p[0] in am0_text for p in D28["profiles4"]) and all(p[2] == [0, 1] for p in D28["profiles4"]) and all(p[1] == sorted(p[1]) for p in D28["profiles4"]) and "G1U_TYPED8_FIRST3_PK" in am0_text)
check("profiles22 == D27 profiles18+profiles4", norm(D28["profiles22"]) == norm(D27["profiles18"] + D27["profiles4"]))
check("D28 components (catalog part) == D27/D26 hand components", all(norm(c) in norm(D27["components"]) for c in D28["components"] if c[0] not in ("security.consent.legacy", "security.grants_legacy")))
check("identifier_addition", D28["identifier_addition"] == ["security_grants"])

# quota
q = D28["quota"]
det = q["details"]
check("quota queries 64 / R 261 / T 30567", (q["queries"], q["R"], q["T"], q["R_minus1"], q["T_minus1"]) == (64, 261, 30567, 260, 30566) and len(det) == 64)
check("quota sum rows == R, sum header+cell == T", sum(d["rows_count"] for d in det) == 261 and sum(d["header_UTF8"] + d["cell_UTF8"] for d in det) == 30567)
run = [0, 0]
cum_ok = True
for d in det:
    run = [run[0] + d["rows_count"], run[1] + d["header_UTF8"] + d["cell_UTF8"]]
    cum_ok &= d["usage_after"] == run
check("quota usage_after cumulative", cum_ok)
check("quota details SQL == prefix24 GU021 shape", [d["SQL"] for d in det] == pref["PRIVATE-GU021"]["shape"])
check("last query schema_version 1 row 14 header", det[-1]["SQL"] == "PRAGMA main.schema_version" and det[-1]["rows_count"] == 1 and det[-1]["header_UTF8"] == 14 and det[-2]["usage_after"] == [260, 30553])
pc = q["per_component_reset_would_hide"]
check("per component sums 72/7873,100/8513,48/7294,41/6887", pc == {"security.consent": [72, 7873], "security.cost": [100, 8513], "security.cost.legacy": [48, 7294], "security.grants_legacy": [41, 6887]} and sum(v[0] for v in pc.values()) == 261 and sum(v[1] for v in pc.values()) == 30567 and all(v[0] < 261 and v[1] < 30567 for v in pc.values()))

# AM1
r26 = {r[0]: r for r in D26["rows26"]}
check("AM1 original_row == D26 rows26 LS016 (NONE kept)", AM1["original_row"] == r26["PRIVATE-LS016"] and AM1["original_row"][6] == "NONE")
check("AM1 original_config == D26 configs26 LS016", norm(AM1["original_config"]) == norm(D26["configs26"]["PRIVATE-LS016"]))
check("AM1 original_prefix == D26 prefix26 LS016", norm(AM1["original_prefix"]) == norm(D26["prefix26"]["PRIVATE-LS016"]))
check("AM1 prefix lens 16/15/0/0 -> 16/15/21/1", [len(AM1["original_prefix"][p]) for p in ("d22", "inventory2", "shape", "version")] == [16, 15, 0, 0] and [len(AM1["prefix"][p]) for p in ("d22", "inventory2", "shape", "version")] == [16, 15, 21, 1])
check("AM1 prefix d22/inventory2 unchanged", AM1["prefix"]["d22"] == AM1["original_prefix"]["d22"] and AM1["prefix"]["inventory2"] == AM1["original_prefix"]["inventory2"])
check("AM1 new shape/version prefix == GU001 shape/version", AM1["prefix"]["shape"] == pref["PRIVATE-GU001"]["shape"] and AM1["prefix"]["version"] == pref["PRIVATE-GU001"]["version"])
check("AM1 d22/inv2 == GU001 d22/inv2", AM1["prefix"]["d22"] == pref["PRIVATE-GU001"]["d22"] and AM1["prefix"]["inventory2"] == pref["PRIVATE-GU001"]["inventory2"])
check("AM1 dto == dto24 GU001", norm(AM1["dto"]) == norm(dto["PRIVATE-GU001"]))
ls017 = r26.get("PRIVATE-LS017")
check("LS017 row unchanged NONE", ls017 is not None and ls017[6] == "NONE", ls017)
print("     LS017 prefix lens", [len(D26["prefix26"]["PRIVATE-LS017"][p]) for p in ("d22", "inventory2", "shape", "version")])

# AM2 / other prefix audits unchanged
check("AM2 '[:22] == expected' occurs once", test_text.count("s._LEGACY_INSPECTION_PROFILES[:22] == expected and len(expected) == 22") == 1)
for k in ("[:7]", "[:15]", "[:18]"):
    print("     occurrences of _LEGACY_INSPECTION_PROFILES%s:" % k, test_text.count("_LEGACY_INSPECTION_PROFILES" + k))

# ---------------------------------------------------------------- 6. docs
for rel, want_sha in [
    ("docs/testing/g09-migration-backup-cases.md", "b75efcb90aabbf80dea9d67b8a0101523c5ae63182490b1d60ed6b9ce6e8f953"),
    ("docs/implementation/v1-gap-plan.md", "77811b38a48cfdc087088ac0e5df92a25a2ede603c541906d5c4fb8b03d053d4"),
]:
    doc = read(CAND + "/" + rel)
    base = blob(B4 + ":" + rel)
    check("doc sha " + rel, sha(doc) == want_sha, sha(doc)[:16])
    check("doc CR 0 / BOM 0 / single trailing LF " + rel, b"\r" not in doc and not doc.startswith(b"\xef\xbb\xbf") and doc.endswith(b"\n") and not doc.endswith(b"\n\n"))
    check("BASE blob is byte prefix (append-only) " + rel, doc.startswith(base) and base.endswith(b"\n") and b"\r" not in base, (len(base), len(doc)))
    tail = doc[len(base):]
    check("append starts with '\\n## G09a D28: ' " + rel, tail.startswith(b"\n## G09a D28: "))
    check("append has exactly one '## ' section " + rel, len(re.findall(rb"(?m)^## ", tail)) == 1)
    print("     appended lines", tail.count(b"\n"), "bytes", len(tail))
    if "g09-migration" in rel:
        n = doc.count(am0)
        i = doc.find(am0)
        end = i + len(am0)
        check("AM0 rule1: am0 bytes occur exactly once", n == 1, n)
        check("AM0 rule2: two bytes before == \\n\\n (and exactly one blank line)", doc[i - 2 : i] == b"\n\n" and doc[i - 3 : i] != b"\n\n\n")
        check("AM0 rule3: after == \\n### or EOF", doc[end : end + 4] == b"\n###" or end == len(doc), doc[end : end + 12])
        title = doc.rfind(b"\n## G09a D28: ", 0, i)
        check("AM0 first subsection (no ### between D28 title and AM0)", title >= len(base) - 1 and b"\n###" not in doc[title:i] and doc[i : i + 4] == b"### ")
        check("AM0 inside appended part", i >= len(base))
        check("D28-AM0 / G1U_TYPED8 absent from BASE", b"D28-AM0" not in base and b"G1U_TYPED8" not in base)

# ---------------------------------------------------------------- 7. cited hashes in docs
cites = {
    "am0-seal.json dc052c30": (UNIT + "/am0-seal.json", "dc052c30"),
    "decisions-r1.json 84ab7bbf": (UNIT + "/decisions-r1.json", "84ab7bbf"),
    "r2/scope.md e08938ee": (UNIT + "/r2/scope.md", "e08938ee"),
    "root-eval/eval.md 2d97cf08": (UNIT + "/root-eval/eval.md", "2d97cf08"),
    "root-eval/r2-review.md ece1b817": (UNIT + "/root-eval/r2-review.md", "ece1b817"),
    "r3/scope.md cf3acdb6": (UNIT + "/r3/scope.md", "cf3acdb6"),
    "root-eval/r3-am0-review.md 4a31536c": (UNIT + "/root-eval/r3-am0-review.md", "4a31536c"),
    "impl/plan.md a267b506": (IMPL + "/plan.md", "a267b506"),
    "impl/report.md 16d47cb2": (IMPL + "/report.md", "16d47cb2"),
}
for name, (path, prefix) in cites.items():
    h = sha(read(path))
    check("cited hash " + name, h.startswith(prefix), h[:16])
seal_doc = json.loads(read(UNIT + "/am0-seal.json"))
check("am0-seal at 2026-12-22T19:03:50Z / raw sha", seal_doc["at"] == "2026-12-22T19:03:50Z" and seal_doc["raw_sha256"] == sha(am0))
dec = json.loads(read(UNIT + "/decisions-r1.json"))
print("     decisions-r1 id/at:", dec.get("id"), dec.get("at"))
order = json.loads(read(ROOT + "/build/g09a-g1u-order-decision.json"))
check("G1U-ORDER-01 id/at", order["id"] == "G1U-ORDER-01" and order["at"] == "2026-12-22T15:30:09Z")
fb_consent = rev("fb6c500:src/recoryn/security/consent.py")
check("doc cites fb6c500 consent blob 6c4c7782", fb_consent == "6c4c77826693af6e63864180d8eae06f9d12918a", fb_consent)

# ---------------------------------------------------------------- 8. property nodes
prop = read(CAND + "/tests/property/test_management_wire_case_space.py").decode("utf8")
check("property selector range(1, 25) + audit", 'test_private_legacy_g1u[PRIVATE-GU" + str(i).zfill(3) + "]" for i in range(1, 25)' in prop and '{base + "test_private_legacy_g1u_literal_audit"}' in prop and "| _private_legacy_g1u_nodes()" in prop)

# ---------------------------------------------------------------- 9. author runs
def suite(path):
    t = read(path).decode("utf8", "replace")
    m = re.search(r'<testsuite [^>]*errors="(\d+)" failures="(\d+)" skipped="(\d+)" tests="(\d+)"', t)
    return tuple(int(x) for x in m.groups())


for run_name, n in [("new25-lf-r4", 25), ("new25-crlf-r4", 25), ("impact55-lf-r4", 55), ("impact2-lf-r4", 199)]:
    check("run " + run_name, suite(IMPL + "/runs/" + run_name + "/results.xml") == (0, 0, 0, n))
nodes = read(IMPL + "/heavy-request/nodes-b1112.txt").decode("utf8").split("\n")
nodes = [x for x in nodes if x.strip()]
check("collect B 1112 incl new 25", len(nodes) == 1112 and sum("::test_private_legacy_g1u" in x for x in nodes) == 25)
mut = json.loads(read(IMPL + "/mutation-results-r4.json"))
summary = {}
for k, v in mut.items():
    if isinstance(v, list):
        summary[k] = (len(v), all(e.get("assert") for e in v), sorted(e["node"].replace("test_private_legacy_g1u", "")[:20] for e in v))
for k, v in summary.items():
    print("     mutant", k, v[0], "all-assert" if v[1] else "NOT-ALL-ASSERT", v[2] if v[0] < 4 else "")
check("doc mutant counts M1 23+audit, M2 GU002+audit, M7 17, M9 GU013, M10 GU020",
      summary.get("M01", (0,))[0] == 24 and summary.get("M02", (0,))[0] == 2 and summary.get("M07", (0,))[0] == 17 and summary.get("M09", (0,))[0] == 1 and summary.get("M10", (0,))[0] == 1)

# ---------------------------------------------------------------- 10. doc claims on r3/r4 and coordinates (text only)
for rel in ("src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json", "tests/property/test_management_wire_case_space.py", "tests/unit/test_schema_catalog.py"):
    same = read(IMPL + "/history/candidate-r3/" + rel) == read(CAND + "/" + rel)
    print("     r3 == r4:", rel, same)
check("doc: r4 changed only the test file vs r3", all(read(IMPL + "/history/candidate-r3/" + r) == read(CAND + "/" + r) for r in ("src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json", "tests/property/test_management_wire_case_space.py")) and read(IMPL + "/history/candidate-r3/tests/unit/test_schema_catalog.py") != read(CAND + "/tests/unit/test_schema_catalog.py"))
bs = blob(B4 + ":src/recoryn/schema.py").decode("utf8").split("\n")
cs = read(CAND + "/src/recoryn/schema.py").decode("utf8").split("\n")
pre = [i + 1 for i in range(3390) if bs[i] != cs[i]]
check("doc: before line 3390 only line 90 differs", pre == [90], pre)
check("doc: version block BASE 3771-3787 == cand 3776-3792", bs[3770:3787] == cs[3775:3792])
fb = json.loads(blob(B4 + ":tests/fixtures/g09_inventory_native_memory_literals_v1.json"))
fc = json.loads(read(CAND + "/tests/fixtures/g09_inventory_native_memory_literals_v1.json"))


def leaves(x, p=""):
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, p + "/" + k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from leaves(v, p + "/" + str(i))
    else:
        yield p, x


lb, lc = dict(leaves(fb)), dict(leaves(fc))
changed = sorted(k for k in set(lb) | set(lc) if lb.get(k, object()) != lc.get(k, object()))
check("doc: fixture leaf changes == 4", len(changed) == 4 and set(lb) == set(lc), changed)

reg = D28["registry_F2_S_CONS"]
gc = golden["components"]
check("GU020 registry rows FP/version == golden (g09.management, security.consent)",
      [(r[0], r[1], r[2]) for r in reg] == [(n, gc[n]["model"]["version"], gc[n]["expected_fingerprint"]) for n in ("g09.management", "security.consent")] and all(r[3] == "F2_S_CONS" for r in reg))
check("9d46b4a consent/ledger blobs == 30703fe", rev("9d46b4a:src/recoryn/security/consent.py") == "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc" and rev("9d46b4a:src/recoryn/security/ledger.py") == "5eb103cfa37b93e1045b2a557fff45866775bf8b")
check("30703fe consent/ledger have no schema SQL outside replayed lines",
      [i + 1 for i, l in enumerate(cl) if re.search(r"CREATE|ALTER TABLE|DROP ", l)] == [67, 68, 72, 74, 84]
      and [i + 1 for i, l in enumerate(ll) if re.search(r"CREATE TABLE|CREATE INDEX|ALTER TABLE|DROP ", l)] == [40, 41, 42])

# doc claim "D26 26행과 D27 17행의 손 prefix를 모두 재현": count what prepare-hand.py:220-235 actually compares
d26_inv = [k for k, v in D26["prefix26"].items() if k != "PRIVATE-LS022" and v["inventory2"]]
d26_d22 = [k for k in d26_inv if k != "PRIVATE-LS021"]
d27_inv = [k for k, v in D27["prefix17"].items() if v["inventory2"]]
print("     D26 rows:", len(D26["prefix26"]), "inventory2 compared:", len(d26_inv), "d22 compared:", len(d26_d22), "skipped:", sorted(set(D26["prefix26"]) - set(d26_inv)))
print("     D27 rows:", len(D27["prefix17"]), "inventory2 compared:", len(d27_inv), "(d22/shape/version not compared)")
print("     D26 shape programs compared: security.consent, security.cost, security.cost.legacy")
check("doc claim 'all D26 26 / D27 17 hand prefixes reproduced' holds literally",
      len(d26_inv) == 26 and len(d26_d22) == 26 and len(d27_inv) == 17)

print()
print("TOTAL", len(RESULTS), "OK", sum(1 for r in RESULTS if r[1]), "FAIL", sum(1 for r in RESULTS if not r[1]))
sys.exit(0)
