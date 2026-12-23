"""G09a-D28-G1U code review (p9 subagent): text/byte comparison and arithmetic only.

No product import, no SQLite, no test execution. Git is read with `git cat-file blob` only.
"""

import ast
import difflib
import hashlib
import json
import re
import subprocess
import sys

REPO = "D:/project/Recoryn"
UNIT = REPO + "/build/g09a-d28-g1u"
CAND_SCHEMA = UNIT + "/impl/candidate/src/recoryn/schema.py"
CAND_FIX = UNIT + "/impl/candidate/tests/fixtures/g09_inventory_native_memory_literals_v1.json"
SCHEMA = "src/recoryn/schema.py"
FIX = "tests/fixtures/g09_inventory_native_memory_literals_v1.json"
GOLDEN = "tests/fixtures/g09_schema_v1.json"

results = []


def check(cid, ok, detail):
    results.append((cid, bool(ok), detail))


def blob(rev, path):
    return subprocess.run(
        ["git", "-C", REPO, "cat-file", "blob", f"{rev}:{path}"], capture_output=True, check=True
    ).stdout


def sha(data):
    return hashlib.sha256(data).hexdigest()


def read(path):
    with open(path, "rb") as handle:
        return handle.read()


# ---------------------------------------------------------------- 1. inputs and hashes
base = blob("4d7b297", SCHEMA)
base_fb = blob("fb6c500", SCHEMA)
cand = read(CAND_SCHEMA)
check("BASE-01", base == base_fb, f"4d7b297 == fb6c500 schema.py bytes: {base == base_fb}")
check("BASE-02", sha(base).startswith("ceaab4a3"), f"BASE schema sha256 {sha(base)} len {len(base)}")
check(
    "CAND-01",
    sha(cand) == "da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb"
    and len(cand) == 148299,
    f"cand sha256 {sha(cand)} bytes {len(cand)}",
)
check(
    "CAND-02",
    cand.count(b"\r") == 0 and not cand.startswith(b"\xef\xbb\xbf") and cand.endswith(b"\n")
    and not cand.endswith(b"\n\n"),
    f"CR {cand.count(b'\r')} BOM {cand.startswith(b'\xef\xbb\xbf')} endLF {cand.endswith(b'\n')}",
)
bl = base.split(b"\n")[:-1]
cl = cand.split(b"\n")[:-1]
check("LINES-01", (len(bl), len(cl)) == (3921, 3988), f"wc-style lines base {len(bl)} cand {len(cl)}")

# ---------------------------------------------------------------- 2. line diff
sm = difflib.SequenceMatcher(a=bl, b=cl, autojunk=False)
ops = [op for op in sm.get_opcodes() if op[0] != "equal"]
check("DIFF-01", True, "non-equal opcodes (1-based a/b ranges): " + "; ".join(
    f"{t} a{i1 + 1}-{i2} b{j1 + 1}-{j2}" for t, i1, i2, j1, j2 in ops))
plus = sum(j2 - j1 for t, i1, i2, j1, j2 in ops)
minus = sum(i2 - i1 for t, i1, i2, j1, j2 in ops)
check("DIFF-02", (plus, minus) == (70, 3), f"+{plus} -{minus}")
before_3390 = [op for op in ops if op[1] < 3390 or op[3] < 3390]
check(
    "D18-01",
    len(before_3390) == 1 and before_3390[0][1:] == (89, 90, 89, 90),
    f"ops touching <=3390: {before_3390}",
)
same_prefix = all(bl[i] == cl[i] for i in range(3390) if i != 89)
check("D18-02", same_prefix, f"lines 1..3390 except 90 byte-identical: {same_prefix}")
check("D18-03", True, f"line 90 base={bl[89]!r} cand={cl[89]!r}")

fix_base = blob("4d7b297", FIX)
fix_cand = read(CAND_FIX)
jb = json.loads(fix_base)
jc = json.loads(fix_cand)
loc = jc["literals"]["source_binding"]["locations_for_future_rebinding_only"]
check("D18-04", loc == jb["literals"]["source_binding"]["locations_for_future_rebinding_only"],
      f"locations unchanged in fixture: {loc}")
for key in ("project", "read_rows", "stamp", "collector"):
    a, b = loc[key]
    seg_b = b"\n".join(bl[a - 1 : b])
    seg_c = b"\n".join(cl[a - 1 : b])
    check(f"D18-{key}", seg_b == seg_c,
          f"{key} {a}-{b}: identical={seg_b == seg_c} sha256 {sha(seg_c)[:16]} first={cl[a - 1][:60]!r} last={cl[b - 1][:60]!r}")


def int_line_refs(node, path=""):
    out = []
    if isinstance(node, dict):
        for k, v in node.items():
            p = f"{path}/{k}"
            if isinstance(v, int) and not isinstance(v, bool) and "line" in k.lower():
                out.append((p, v))
            out.extend(int_line_refs(v, p))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            out.extend(int_line_refs(v, f"{path}/{i}"))
    return out


refs = int_line_refs(jc)
bad = [(p, v) for p, v in refs if not (1 <= v <= 3390 and bl[v - 1] == cl[v - 1])]
check("D18-05", not bad and refs,
      f"{len(refs)} '*line*' int leaves in fixture, all <=3390 and byte-identical lines; bad={bad[:5]}; "
      f"distinct={sorted({v for _, v in refs})}")
for name in ("inner_text_raise", "slot_raise"):
    v = loc[name]
    check(f"D18-{name}", bl[v - 1] == cl[v - 1], f"{name} {v}: {cl[v - 1].strip()!r}")

# ---------------------------------------------------------------- 3. version block (S7)
vb = bl[3770:3787]
vc = cl[3775:3792]
check("S7-01", vb == vc, f"BASE 3771-3787 == cand 3776-3792: {vb == vc}; first={vc[0].strip()!r}; last={vc[-1].strip()!r}")
# legacy function whole-body comparison except the two allowed hunks
fn_b = [i for i, l in enumerate(bl) if l.startswith(b"def _inspect_schema_with_legacy_jobs(")][0]
fn_c = [i for i, l in enumerate(cl) if l.startswith(b"def _inspect_schema_with_legacy_jobs(")][0]
end_b = [i for i in range(fn_b + 1, len(bl)) if bl[i].startswith(b"_LEGACY_INSPECTION_PROFILES")][0]
end_c = [i for i in range(fn_c + 1, len(cl)) if cl[i].startswith(b"_LEGACY_INSPECTION_PROFILES")][0]
fsm = difflib.SequenceMatcher(a=bl[fn_b:end_b], b=cl[fn_c:end_c], autojunk=False)
fops = [(t, fn_b + i1 + 1, fn_b + i2, fn_c + j1 + 1, fn_c + j2) for t, i1, i2, j1, j2 in fsm.get_opcodes() if t != "equal"]
check("S7-02", True, f"legacy function base {fn_b + 1}-{end_b} cand {fn_c + 1}-{end_c}; changes {fops}")

# ---------------------------------------------------------------- 4. author's diff faithful
def apply_unified(src_lines, diff_text):
    out = []
    pos = 0
    lines = diff_text.split("\n")
    i = 0
    while i < len(lines):
        m = re.match(r"@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@", lines[i])
        if not m:
            i += 1
            continue
        start = int(m.group(1)) - 1
        out.extend(src_lines[pos:start])
        pos = start
        i += 1
        while i < len(lines) and not lines[i].startswith("@@"):
            ln = lines[i]
            if ln.startswith(" "):
                assert src_lines[pos] == ln[1:], (pos, ln)
                out.append(ln[1:])
                pos += 1
            elif ln.startswith("-"):
                assert src_lines[pos] == ln[1:], (pos, ln)
                pos += 1
            elif ln.startswith("+"):
                out.append(ln[1:])
            elif ln == "":
                if i == len(lines) - 1:
                    break
                out.append("")  # blank context written without leading space
                pos += 1
            i += 1
    out.extend(src_lines[pos:])
    return out


diff_schema = read(UNIT + "/impl/diffs-r4/schema.py.diff").decode("utf-8")
try:
    patched = apply_unified([l.decode("utf-8") for l in bl], diff_schema)
    ok = patched == [l.decode("utf-8") for l in cl]
    check("DIFF-03", ok, f"BASE + diffs-r4/schema.py.diff == candidate: {ok}")
except AssertionError as error:
    check("DIFF-03", False, f"patch apply failed {error}")
diff_fix = read(UNIT + "/impl/diffs-r4/g09_inventory_native_memory_literals_v1.json.diff").decode("utf-8")
fbl = fix_base.split(b"\n")[:-1]
fcl = fix_cand.split(b"\n")[:-1]
try:
    patched = apply_unified([l.decode("utf-8") for l in fbl], diff_fix)
    ok = patched == [l.decode("utf-8") for l in fcl]
    check("DIFF-04", ok, f"BASE fixture + diff == candidate fixture: {ok}")
except AssertionError as error:
    check("DIFF-04", False, f"patch apply failed {error}")
summary = json.loads(read(UNIT + "/impl/diffs-r4/summary.json"))
check("DIFF-05",
      summary[SCHEMA]["diff_sha256"] == sha(diff_schema.encode()) and summary[FIX]["diff_sha256"] == sha(diff_fix.encode()),
      f"diff file sha256 schema {sha(diff_schema.encode())[:16]} fixture {sha(diff_fix.encode())[:16]} vs summary")

# added lines content scan (authority / migration / write)
added = []
for t, i1, i2, j1, j2 in ops:
    added.extend((j + 1, cl[j].decode()) for j in range(j1, j2))
pat = re.compile(r"migrat|owner|\back\b|RolePath|DatasetLayout|transfer|INSERT|UPDATE|DELETE|DROP|ALTER|execute|commit|old_grant|role", re.I)
hits = [(n, s.strip()) for n, s in added if pat.search(s)]
check("AUTH-01", not hits, f"added lines {len(added)}; authority/write keyword hits {hits}")
removed = []
for t, i1, i2, j1, j2 in ops:
    removed.extend((i + 1, bl[i].decode()) for i in range(i1, i2))
check("DIFF-06", True, "removed lines: " + " | ".join(f"{n}:{s.strip()}" for n, s in removed))
exc = [(n, s.strip()) for n, s in added + removed if re.search(r"\b(try|except|raise|finally)\b", s)]
check("EXC-01", not exc, f"try/except/raise/finally in changed lines: {exc}")

# ---------------------------------------------------------------- 5. AST literal extraction
def literals(source):
    tree = ast.parse(source)
    found = {}
    for node in tree.body:
        target = value = None
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            target, value = node.targets[0].id, node.value
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            target, value = node.target.id, node.value
        if target is None or value is None:
            continue
        found.setdefault(target, []).append((node.lineno, value))
    return found


lb = literals(base.decode("utf-8"))
lc = literals(cand.decode("utf-8"))
for name in ("_CATALOG", "_CP_COMPONENTS", "_CP_PROFILES", "_KEYWORDS", "_COLLATIONS", "_TOKEN", "_LEGACY_JOBS_PROFILES"):
    b_nodes = [ast.dump(v) for _, v in lb.get(name, [])]
    c_nodes = [ast.dump(v) for _, v in lc.get(name, [])]
    check(f"S2-{name}", b_nodes == c_nodes and len(c_nodes) == 1, f"{name} AST identical base/cand: {b_nodes == c_nodes} (defs {len(c_nodes)})")
for name in ("_LEGACY_COMPONENTS", "_LEGACY_COMPONENT_DDL", "_legacy_expected"):
    check(f"S2-new-{name}", name not in lb, f"{name} absent in BASE: {name not in lb}; cand defs at {[n for n, _ in lc.get(name, [])]}")
src_c = cand.decode("utf-8")
def_line = {m.group(1): src_c[: m.start()].count("\n") + 1 for m in re.finditer(r"^(?:def )?(_LEGACY_COMPONENTS|_LEGACY_COMPONENT_DDL|_legacy_expected)\b", src_c, re.M)}
check("S2-pos", all(v > 3390 for v in def_line.values()) and len(def_line) == 3, f"definition lines {def_line}")

catalog = ast.literal_eval(lc["_CATALOG"][0][1])
cp = ast.literal_eval(lc["_CP_COMPONENTS"][0][1])
kw_call = lc["_KEYWORDS"][0][1]
keywords = set(kw_call.args[0].func.value.value.split())
legacy_c = ast.literal_eval(lc["_LEGACY_COMPONENTS"][0][1])
legacy_ddl = ast.literal_eval(lc["_LEGACY_COMPONENT_DDL"][0][1])
prof_b = ast.literal_eval(lb["_LEGACY_INSPECTION_PROFILES"][0][1])
prof_c = ast.literal_eval(lc["_LEGACY_INSPECTION_PROFILES"][0][1])

# _IDENTIFIERS (S1): replicate the generator expression textually
ident = {w.lower() for _, ddl in catalog.values() for w in re.findall("[A-Za-z_][A-Za-z0-9_]*", ddl) if w.upper() not in keywords}
check("S1-01", "security_grants" not in ident, f"'security_grants' in catalog-derived identifiers: {'security_grants' in ident}; |ident|={len(ident)}")
ident_b_node = [ast.dump(v) for _, v in lb["_IDENTIFIERS"]]
ident_c_node = lc["_IDENTIFIERS"][0][1]
ok = (
    isinstance(ident_c_node, ast.BinOp)
    and isinstance(ident_c_node.op, ast.BitOr)
    and ast.dump(ident_c_node.left) == ident_b_node[0]
    and isinstance(ident_c_node.right, ast.Set)
    and [ast.literal_eval(e) for e in ident_c_node.right.elts] == ["security_grants"]
)
check("S1-02", ok, f"cand _IDENTIFIERS = BASE expr | {{'security_grants'}} exactly: {ok}")
collations = {"BINARY", "NOCASE", "RTRIM"}
for comp, (ver, ddl) in legacy_ddl.items():
    words = re.findall("[A-Za-z_][A-Za-z0-9_]*", ddl)
    unknown = sorted({w for w in words if w.upper() not in keywords and w.upper() not in collations and w.lower() not in ident | {"security_grants"}})
    check(f"S1-tok-{comp}", not unknown, f"{comp} DDL words outside keywords+identifiers+token: {unknown}")

# ---------------------------------------------------------------- 6. profiles (S5, S6)
check("S6-01", (len(prof_b), len(prof_c)) == (22, 26) and prof_c[:22] == prof_b, f"profiles base {len(prof_b)} cand {len(prof_c)}; first 22 identical {prof_c[:22] == prof_b}")
am0_prof = [
    ("LEGACY_SECURITY_G1U_TYPED_ONLY", ("security.consent.legacy", "security.grants_legacy"), (0, 1)),
    ("LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4", ("security.consent", "security.grants_legacy"), (0, 1)),
    ("LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST1", ("security.consent", "security.cost.legacy", "security.grants_legacy"), (0, 1)),
    ("LEGACY_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9", ("security.consent", "security.cost", "security.cost.legacy", "security.grants_legacy"), (0, 1)),
]
check("S6-02", list(prof_c[22:]) == am0_prof, f"new 4 == AM0 4 table (ids, components, physical): {list(prof_c[22:]) == am0_prof}")
check("S6-03", all(p[2] == (0, 1) for p in prof_c[22:]) and all(type(v) is int for p in prof_c[22:] for v in p[2]),
      f"new physical tuples {[p[2] for p in prof_c[22:]]}")
check("S6-04", all(list(p[1]) == sorted(p[1]) for p in prof_c), "every profile component tuple is name-sorted")
ids = [p[0] for p in prof_c]
check("S6-05", len(set(ids)) == len(ids), f"profile ids unique {len(set(ids))}/{len(ids)}")
pool = tuple(cp) + tuple(legacy_c)
pool_names = [c[0] for c in pool]
check("S5-01", len(set(pool_names)) == len(pool_names) and not set(c[0] for c in legacy_c) & set(c[0] for c in cp),
      f"_CP_COMPONENTS ({len(cp)}) + _LEGACY_COMPONENTS ({len(legacy_c)}) names unique; overlap={set(c[0] for c in legacy_c) & set(c[0] for c in cp)}")
order_ok = True
missing = []
sets = []
dup_inside = []
for pid, names, _ in prof_c:
    comps = tuple(c for c in pool if c[0] in names)
    if [c[0] for c in comps] != sorted(names):
        order_ok = False
    if len(comps) != len(names):
        missing.append(pid)
    objs = tuple(sorted(o for c in comps for o in c[3]))
    if len({n for n, _ in objs}) != len(objs):
        dup_inside.append(pid)
    sets.append(objs)
check("S5-02", order_ok and not missing, f"concat-filter order == name order for all 26: {order_ok}; unresolved components {missing}")
check("S6-06", len(set(sets)) == 26 and not dup_inside, f"distinct object sets {len(set(sets))}/26; duplicate names inside a profile {dup_inside}")
# BASE-filter equivalence for first 22 (legacy pool never selected by old profiles)
old_same = all(tuple(c for c in pool if c[0] in n) == tuple(c for c in cp if c[0] in n) for _, n, _ in prof_c[:22])
check("S5-03", old_same, f"old 22 profiles select identical components under new pool: {old_same}")
c04 = sets[22]
check("S6-07", c04 == tuple(sorted([("security_execution", "table"), ("security_grants", "table"), ("security_local_endpoints", "table"), ("security_sessions", "table")])),
      f"TYPED_ONLY objects {c04}")
# C05-like (trio+GR+V1, no CONS2) and GR alone and trio+GR+V1+V2 must not equal any profile set
cost_legacy = [c for c in cp if c[0] == "security.cost.legacy"][0][3]
cost2 = [c for c in cp if c[0] == "security.cost"][0][3]
probe = {
    "C05 trio+GR+V1": tuple(sorted(c04 + tuple(cost_legacy))),
    "GU016 trio+GR+V1+V2": tuple(sorted(c04 + tuple(cost_legacy) + tuple(cost2))),
    "GU018 GR only": (("security_grants", "table"),),
}
check("S6-08", all(v not in sets for v in probe.values()), f"non-profile shapes absent from 26 sets: { {k: v in sets for k, v in probe.items()} }")

# ---------------------------------------------------------------- 7. legacy components vs AM0
am0 = read(UNIT + "/r3/am0.md")
check("AM0-00", sha(am0) == "571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb", f"am0.md sha256 {sha(am0)[:16]} bytes {len(am0)}")
blocks = re.findall(rb"```text\n(.*?)\n```", am0, re.S)
gr_wire, trio_wire = blocks[0], blocks[1]
for label, wire, n, fp in (("GR", gr_wire, 690, "33ae4fbba32d45ccd075176e5444e9729cdf1a84d4d6fdcba6e8bba218664bc8"),
                            ("trio", trio_wire, 1047, "3510b4e79e42aca1c3c58cd517b3a0894bf0bb3eb2feff9cf6ad1dac114794f0")):
    check(f"AM0-{label}", len(wire) == n and sha(wire) == fp, f"AM0 {label} wire {len(wire)} B sha256 {sha(wire)[:16]}")
by_name = {c[0]: c for c in legacy_c}
for wire in (gr_wire, trio_wire):
    model = json.loads(wire)
    comp = by_name[model["component"]]
    objs = tuple(sorted((o["name"], o["kind"]) for o in model["objects"]))
    ok = comp[1] == model["version"] and comp[2] == "recoryn-shape-v1:" + sha(wire) and comp[3] == objs and legacy_ddl[comp[0]][0] == model["version"]
    check(f"LC-{comp[0]}", ok, f"name/version/FP/objects/DDL-version vs AM0: {ok} ({comp[1]}, {comp[2][-12:]}, {comp[3]})")


# Minimal hand DDL->model for this restricted subset (independent of product parser)
def mini_model(ddl):
    out = []
    for stmt in [s.strip() for s in ddl.split(";") if s.strip()]:
        m = re.fullmatch(r"CREATE TABLE (\w+)\((.*)\)", stmt, re.S)
        assert m, stmt
        name, body = m.group(1), m.group(2)
        parts = [p.strip() for p in re.split(r",(?![^()]*\))", body)]
        cols, pk = [], None
        for p in parts:
            tp = re.fullmatch(r"PRIMARY KEY\(([\w,]+)\)", p)
            if tp:
                pk = tp.group(1).split(",")
                continue
            words = p.split()
            col = [words[0], words[1], False, None, 0, 0, "BINARY"]
            rest = " ".join(words[2:])
            if "PRIMARY KEY" in rest:
                pk = [words[0]]
            if "NOT NULL" in rest:
                col[2] = True
            d = re.search(r"DEFAULT (\d+)", rest)
            if d:
                col[3] = [["n", d.group(1)]]
            leftover = re.sub(r"PRIMARY KEY|NOT NULL|DEFAULT \d+", "", rest).strip()
            assert not leftover, (p, leftover)
            cols.append(col)
        autoindexes = []
        if pk:
            for i, k in enumerate(pk, 1):
                [c for c in cols if c[0] == k][0][4] = i
            alias = len(pk) == 1 and [c for c in cols if c[0] == pk[0]][0][1] == "INTEGER"
            if not alias:
                autoindexes.append(["pk", [[k, "ASC", "BINARY"] for k in pk]])
        out.append({"autoincrement": False, "autoindexes": autoindexes, "checks": [], "columns": cols,
                    "foreign_keys": [], "kind": "table", "name": name, "rowid": True, "strict": False})
    return sorted(out, key=lambda o: (o["name"], o["kind"]))


def hand_wire(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode("utf-8")


for comp, wire in (("security.grants_legacy", gr_wire), ("security.consent.legacy", trio_wire)):
    ver, ddl = legacy_ddl[comp]
    w = hand_wire({"component": comp, "format": "recoryn-shape-v1", "objects": mini_model(ddl), "version": ver})
    check(f"DDL-{comp}", w == wire, f"mini DDL->model wire == AM0 wire: {w == wire} ({len(w)} B, {sha(w)[:16]})")

gr_cols = "provider TEXT, endpoint TEXT, data_type TEXT, grant_id TEXT, generation TEXT, epoch INTEGER, expires REAL, allowed INTEGER, PRIMARY KEY(provider,endpoint,data_type)"
check("DDL-GR-text", ("(" + gr_cols + ");") in legacy_ddl["security.grants_legacy"][1] and gr_cols.encode() in am0,
      "GR DDL column text == AM0 item 1 literal")
cons = catalog["security.consent"][1].split(";\n")
trio_from_catalog = ";\n".join(s.replace("CREATE TABLE IF NOT EXISTS ", "CREATE TABLE ") for s in cons[:3]) + ";"
check("DDL-trio-catalog", trio_from_catalog == legacy_ddl["security.consent.legacy"][1],
      f"legacy trio DDL == catalog security.consent first 3 statements minus IF NOT EXISTS: {trio_from_catalog == legacy_ddl['security.consent.legacy'][1]}")

golden = json.loads(blob("4d7b297", GOLDEN))
g1u = golden["legacy_variants"]["G1U"]["model"]
types = ["TEXT", "TEXT", "TEXT", "TEXT", "TEXT", "INTEGER", "REAL", "INTEGER"]
g = json.loads(json.dumps(g1u))
for col, t in zip(g["objects"][0]["columns"], types, strict=True):
    col[1] = t
check("GOLD-GR", hand_wire(g) == gr_wire, f"golden G1U model with 8 types replaced == AM0 GR wire: {hand_wire(g) == gr_wire}")
gc = golden["components"]["security.consent"]
gmodel = gc.get("model") or json.loads(gc["expected_wire_utf8"])
trio_objs = [o for o in gmodel["objects"] if o["name"] in ("security_execution", "security_sessions", "security_local_endpoints")]
tw = hand_wire({"component": "security.consent.legacy", "format": "recoryn-shape-v1", "objects": trio_objs, "version": 1})
check("GOLD-trio", tw == trio_wire, f"golden security.consent trio objects wrapped == AM0 trio wire: {tw == trio_wire}")

# ---------------------------------------------------------------- 8. fixture metadata
check("FIX-01", sha(fix_base).startswith("de7490be") and sha(fix_cand) == "0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34" and len(fix_cand) == 183259,
      f"fixture base sha {sha(fix_base)[:16]} cand sha {sha(fix_cand)[:16]} bytes {len(fix_cand)}")
check("FIX-02", fix_cand.count(b"\r") == 0 and not fix_cand.startswith(b"\xef\xbb\xbf"), f"fixture CR {fix_cand.count(b'\r')}")


def leaves(node, path=""):
    if isinstance(node, dict):
        out = {}
        for k, v in node.items():
            out.update(leaves(v, f"{path}/{k}"))
        out[path + "#keys"] = tuple(node.keys())
        return out
    if isinstance(node, list):
        out = {path + "#len": len(node)}
        for i, v in enumerate(node):
            out.update(leaves(v, f"{path}/{i}"))
        return out
    return {path: node}


lfb, lfc = leaves(jb), leaves(jc)
changed = sorted(k for k in set(lfb) | set(lfc) if lfb.get(k, object()) != lfc.get(k, object()))
check("FIX-03", changed == [
    "/literals/source_binding/current_source_SHA256",
    "/source_metadata/rebinding/current_source_sha256",
    "/source_metadata/rebinding/prior_fixture_sha256",
    "/source_metadata/rebinding/prior_source_sha256",
], f"changed JSON leaves {changed}")
fl_ops = [op for op in difflib.SequenceMatcher(a=fbl, b=fcl, autojunk=False).get_opcodes() if op[0] != "equal"]
check("FIX-04", sum(i2 - i1 for _, i1, i2, _, _ in fl_ops) == 4 and len(fbl) == len(fcl) == 4936, f"fixture line ops {[(t, i1 + 1, i2) for t, i1, i2, _, _ in fl_ops]} lines {len(fbl)}/{len(fcl)}")
rb, rc = jb["source_metadata"]["rebinding"], jc["source_metadata"]["rebinding"]
vals = {
    "cand current_source_SHA256": (jc["literals"]["source_binding"]["current_source_SHA256"], sha(cand)),
    "cand rebinding.current_source_sha256": (rc["current_source_sha256"], sha(cand)),
    "cand rebinding.prior_source_sha256": (rc["prior_source_sha256"], sha(base)),
    "cand rebinding.prior_fixture_sha256": (rc["prior_fixture_sha256"], sha(fix_base)),
}
check("FIX-05", all(a == b for a, b in vals.values()), "; ".join(f"{k}: {a[:12]} vs computed {b[:12]} {a == b}" for k, (a, b) in vals.items()))
# precedent: BASE fixture's own prior values follow the same convention (prior = previous fixture/source blobs)
prev_fix = blob("0c3bcaf", FIX)
prev_src = blob("0c3bcaf", SCHEMA)
cf_src = blob("cf1e561", SCHEMA)
prec = {
    "base prior_fixture == sha(0c3bcaf fixture)": rb["prior_fixture_sha256"] == sha(prev_fix),
    "base prior_source == sha(0c3bcaf schema)": rb["prior_source_sha256"] == sha(prev_src),
    "base current_source == sha(cf1e561 schema)": rb["current_source_sha256"] == sha(cf_src),
    "base literals current == base rebinding current": jb["literals"]["source_binding"]["current_source_SHA256"] == rb["current_source_sha256"],
}
check("FIX-06", all(prec.values()), f"precedent convention {prec}")
coords = rc.get("coordinates", [])
check("FIX-07", coords == rb.get("coordinates", []), f"rebinding.coordinates unchanged ({len(coords)} entries): {[{k: v for k, v in c.items() if k != 'pointer'} for c in coords][:8]}")
other_hash_leaves = [k for k in lfc if re.search(r"sha256|SHA256", k) and not k.endswith("#keys")]
check("FIX-08", True, f"sha-named leaves in fixture ({len(other_hash_leaves)}): {other_hash_leaves[:12]}")

# ---------------------------------------------------------------- 9. 30703fe constructor text (observed C04 source)
src30 = blob("30703fe", "src/recoryn/security/consent.py").decode("utf-8")
src30_lines = src30.split("\n")
script = "\n".join(src30_lines[64:77])  # lines 65..77
alter = "\n".join(src30_lines[77:85])  # lines 78..85


def norm(text):
    return re.sub(r"\s+", " ", text).replace("( ", "(").replace(" )", ")").strip()


stmts = {}
for m in re.finditer(r"CREATE TABLE IF NOT EXISTS (\w+)\((.*?)\);", script, re.S):
    stmts[m.group(1)] = norm(m.group(2))
check("SRC30-00", sha(src30.encode("utf-8")) and subprocess.run(
    ["git", "-C", REPO, "rev-parse", "30703fe:src/recoryn/security/consent.py"], capture_output=True, text=True
).stdout.strip() == "be085f2c7b2900c0adc3991b81d51b3a1b3e2ffc", "30703fe consent.py blob id == be085f2c (AM0 item 1)")
cand_gr = re.search(r"security_grants\((.*)\);", legacy_ddl["security.grants_legacy"][1]).group(1)
check("SRC30-GR", stmts.get("security_grants") == norm(cand_gr), f"30703fe:65-77 security_grants columns == candidate GR DDL: {stmts.get('security_grants') == norm(cand_gr)}")
cand_trio = {m.group(1): norm(m.group(2)) for m in re.finditer(r"CREATE TABLE (\w+)\((.*?)\);", legacy_ddl["security.consent.legacy"][1])}
alter_col = re.search(r"ADD COLUMN (expires REAL NOT NULL DEFAULT 0)", alter)
expected_trio = {
    "security_execution": stmts.get("security_execution"),
    "security_sessions": stmts.get("security_sessions"),
    "security_local_endpoints": (stmts.get("security_local_endpoints") or "") + ", " + (alter_col.group(1) if alter_col else "?"),
}
check("SRC30-trio", expected_trio == cand_trio and "if \"expires\" not in columns" in alter,
      f"30703fe trio (+ conditional ALTER 78-85) == candidate trio DDL: {expected_trio == cand_trio}")

# ---------------------------------------------------------------- report
fails = [r for r in results if not r[1]]
for cid, ok, detail in results:
    print(("PASS " if ok else "FAIL ") + cid + " | " + detail)
print(f"TOTAL {len(results)} PASS {len(results) - len(fails)} FAIL {len(fails)}")
sys.exit(1 if fails else 0)
