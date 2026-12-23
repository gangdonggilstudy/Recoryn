#!/usr/bin/env python3
"""GS-P01 contract r3 recount (GS-P01-CONTRACT-R3-RECHECK, rcy-claude-pb subagent).

Standard library only. Run:  python -I -B recount-pb-calc.py
- Every document number below is a hand-transcribed literal with its file:line.
- Author scripts (r3/work/case_ids_r3.py, r3/recount_calc.py) are not run or read.
- r3/work/case-ids-r3.json is read only in section E, to compare with the
  document-derived sets built in sections A-D.
- Paths are relative to build/gs-p01-contract (this file's parent's parent).
"""
import hashlib
import json
import os
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RESULTS = []


def check(cid, desc, ref, doc, got, status=None):
    if status is None:
        status = "MATCH" if doc == got else "MISMATCH"
    RESULTS.append((cid, status, desc, ref, doc, got))


def sha(rel):
    with open(os.path.join(ROOT, rel), "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


# ---------------------------------------------------------------- 0 inputs
EXPECTED_SHA = {
    "r3/contract.md": "07015d90",
    "r3/cases.md": "5ba43021",
    "r3/work/case-ids-r3.json": "04c24b88",
    "decisions-r1.json": "512c4d51",
    "decisions-r2.json": "cc12dc1f",
    "r2-review-pa/report.md": "5e045f20",
}
print("== 0 inputs")
for rel, pre in EXPECTED_SHA.items():
    h = sha(rel)
    print(f"  {rel}: {h[:16]}... expected {pre} -> {'OK' if h.startswith(pre) else 'DIFF'}")
R2_JSON_SAME = sha("r2/work/case-ids-r2.json") == sha("r3/work/case-ids-r3.json")
print("  r2 json == r3 json (bytes):", R2_JSON_SAME)

# ------------------------------------------------- A unit a (G2A/G2B/G2C/G2S)
# r1 cases-draft.md:48 alphabet, :50 starts, :51-55 exclusions X1~X4
ALPHA = ["sA", "sB", "sN", "P", "T", "R"]
START_SEL = {"N0": "N", "A1": "A"}
KINDS = ["stt", "summary"]           # r3 cases.md:62
FACTS = ["F1", "F2"]                 # r3 cases.md:62


def excluded(seq, start):
    sel = START_SEL[start]
    if seq[0] == "R":                          # X1 first event R
        return True
    if seq[0] == "s" + sel:                    # X4 first event = start selection
        return True
    for a, b in zip(seq, seq[1:]):
        if a == b and a == "R":                # X2 RR
            return True
        if a == b and a == "P":                # X3 PP
            return True
        if a == b and a.startswith("s"):       # X4 same sX consecutive
            return True
    return False


def seqs(length, start):
    return [s for s in product(ALPHA, repeat=length) if not excluded(s, start)]


def gen_invariant(seq, start):
    """r1 cases-draft.md:60-66 abstract model, only sel/pend/origin.
    returns list of generation-invariant selection kinds in seq."""
    sel, pend, origin = START_SEL[start], False, None
    out = []
    for e in seq:
        if e.startswith("s"):
            x = e[1]
            if pend:
                if x == origin:
                    out.append("P->origin")
                sel, pend = x, False
            else:
                if x == sel:
                    out.append("reselect")
                sel = x
        elif e == "P":
            if not pend:
                origin = sel
            sel, pend = "N", True
    return out


print("== A unit a")
n2 = {s: len(seqs(2, s)) for s in START_SEL}
n3 = {s: len(seqs(3, s)) for s in START_SEL}
n4 = {s: len(seqs(4, s)) for s in START_SEL}
print("  per start L2", n2, "L3", n3, "L4", n4)
check("A1", "G2A L=2 사건열 수(시작별)", "r3 cases.md:62, r1 cases-draft.md:56", (21, 21), (n2["N0"], n2["A1"]))
G2A = {f"G2A-{k}-{f}-{i}-{'.'.join(q)}" for k in KINDS for f in FACTS for i in START_SEL for q in seqs(2, i)}
check("A2", "G2A = kind2 x fact2 x start2 x 21", "r3 cases.md:62", 168, len(G2A))

# G2B: r3 cases.md:63 + r1 cases-draft.md:81-84
CX = {"N0": ["sA", "sB", "sN-same", "P-origin", "T", "cfg", "refresh"],
      "A1": ["sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"]}
ERR_START = {"E1": "N0", "E2": "A1", "E3": "A1"}
ORDERS = ["ERCR", "ECR"]          # E·R·Cx·R, E·Cx·R


def cx_for(err, kind):
    base = CX[ERR_START[err]]
    return base + (["D"] if kind == "summary" else [])


G2B = {f"G2B-{e}-{o}-{k}-{c}" for e in ERR_START for o in ORDERS for k in KINDS for c in cx_for(e, k)}
check("A3", "G2B 문맥 사건 stt 7 + summary 8", "r3 cases.md:63", (7, 8), (len(cx_for("E1", "stt")), len(cx_for("E1", "summary"))))
check("A4", "G2B = 3 x 2 x 15", "r3 cases.md:63", 90, len(G2B))
GD23 = {f"G2B-{e}-ECR-{k}-{c}" for e in ("E2", "E3") for (k, c) in (("stt", "T"), ("summary", "T"), ("summary", "D"))}
check("A5", "GD-23 6행(E2·E3 x ECR x {stt-T, summary-T, summary-D})가 G2B 안에 있음", "r3 cases.md:79, contract.md:54,:151", 6, len(GD23 & G2B))
G2C_STATES = ["locked", "unavailable", "deletedS", "deletedL", "tmpjournal"]   # r3 cases.md:64
G2C = {f"G2C-{s}-{k}" for s in G2C_STATES for k in KINDS}
check("A6", "G2C = 5 x 2", "r3 cases.md:64", 10, len(G2C))
G2S_N = len(KINDS) * len([101, 202, 303, 404])         # r3 cases.md:65
check("A7", "G2S = kind2 x seed4", "r3 cases.md:65", 8, G2S_N)
A_TOTAL = len(G2A) + len(G2B) + len(G2C) + G2S_N
check("A8", "단위 a 합계", "r3 cases.md:9,:66", 276, A_TOTAL)
R1_A = 168 + 2 * 2 * 15 + 10                     # r1 cases-draft.md:30-32 (G2B E1,E2 only)
check("A9", "r1 a 238 -> r3 a 276 = +38 (E3 30 + G2S 8)", "r3 cases.md:15-16", (238, 38, 30, 8),
      (R1_A, A_TOTAL - R1_A, 2 * 15, G2S_N))

# re-select (generation-invariant) rows -- r3 cases.md:69-73
resel2 = {i: [q for q in seqs(2, i) if "reselect" in gen_invariant(q, i)] for i in START_SEL}
check("A10", "L=2 현재 선택 재선택 사건열 = N0 T.sN, A1 T.sA", "r3 cases.md:70",
      {"N0": [("T", "sN")], "A1": [("T", "sA")]}, resel2)
check("A11", "G2A 안 재선택 행 수", "r3 cases.md:70", 8, len(KINDS) * len(FACTS) * sum(len(v) for v in resel2.values()))
g2a_noresel = sum(len([q for q in seqs(2, i) if "reselect" not in gen_invariant(q, i)]) for i in START_SEL) * 4
l3_noresel = sum(len([q for q in seqs(3, i) if "reselect" not in gen_invariant(q, i)]) for i in START_SEL) * 4
check("A12", "재선택 제외 정의 시 G2A / L=3", "r3 cases.md:73", (160, 784), (g2a_noresel, l3_noresel))
# wording note: if P->origin (also generation-invariant in r1 model :63) were excluded too
g2a_noinv = sum(len([q for q in seqs(2, i) if not gen_invariant(q, i)]) for i in START_SEL) * 4
l3_noinv = sum(len([q for q in seqs(3, i) if not gen_invariant(q, i)]) for i in START_SEL) * 4
print("  note: excluding reselect AND P->origin gives G2A", g2a_noinv, "L3", l3_noinv)

# alternatives -- r3 cases.md:21,:68 ; contract none
L3 = 8 * n3["N0"] if n3["N0"] == n3["A1"] else None
check("A13", "L=3 전수 G2A", "r3 cases.md:21,:68", 872, L3)
check("A14", "L=3 대안: 단위 a / 전체", "r3 cases.md:21,:68", (980, 1169), (A_TOTAL - 168 + L3, 465 - 168 + L3))
check("A15", "길이 2+3: G2A / 단위 a / 전체", "r3 cases.md:21,:68", (1040, 1148, 1337),
      (168 + L3, A_TOTAL + L3, 465 + L3))
check("A16", "r1 대안: L=3이면 G02B 합계 942", "r1 cases-draft.md:42", 942, L3 + 60 + 10)

# ------------------------------------------------------------- C unit b
print("== C unit b")
X = {i: f"X{i}" for i in range(1, 8)}
# r1 cases-draft.md:126-136 (R, X set, D set); R1/R1c removed in r3 (cases.md:100)
T1_TABLE = {
    "R1": ([1, 2, 3, 6, 7], ["A", "P", "E"]),
    "R2": ([1, 2, 3, 6, 7], ["N", "A", "E"]),
    "R3": ([1, 2, 3, 4, 6, 7], ["N"]),
    "R4": ([1, 2, 5, 7], ["N"]),
    "R5": ([1, 2, 3, 4, 6, 7], ["N"]),
    "R6": ([1, 2, 5, 7], ["N", "A"]),
    "R7": ([1, 2, 3, 4, 6, 7], ["A", "P", "E"]),
    "R8": ([1, 6, 7], ["N"]),
    "R9": ([1, 2, 6, 7], ["A", "P"]),
    "R10": ([1, 2, 3], ["recover", "finalize"]),
}
R1C = 5  # r1 cases-draft.md:127 (5 call sites x X1 x A)
fam_n = {r: len(xs) * len(ds) for r, (xs, ds) in T1_TABLE.items()}
DOC_T1 = {"R2": 15, "R3": 6, "R4": 4, "R5": 6, "R6": 8, "R7": 18, "R8": 3, "R9": 8, "R10": 6}  # r3 cases.md:100
check("C1", "T1 가족별(R2..R10) = |X| x |D|", "r3 cases.md:100 vs r1 cases-draft.md:126-136",
      DOC_T1, {r: fam_n[r] for r in DOC_T1})
T1 = {f"T1-{r}-{X[x]}-{d}" for r, (xs, ds) in T1_TABLE.items() if r != "R1" for x in xs for d in ds}
T1.add("T1-R6-XO-A")      # r3 cases.md:100 (+1), D=A per cases.md:26
check("C2", "T1 = 75", "r3 cases.md:100", 75, len(T1))
R1_T1 = sum(fam_n.values()) + R1C
check("C3", "r1 T1 94 -> 75 (-R1 15 -R1c 5 +R6-XO 1)", "r1 cases-draft.md:37,:137; r3 cases.md:17,:20", (94, 75),
      (R1_T1, R1_T1 - fam_n["R1"] - R1C + 1))
# T2: r1 cases-draft.md:161-167 + r3 cases.md:101,:116-121
T2_PARTS = {"Q1": ["N", "A", "E"], "Q2": ["N", "A", "E"], "Q3": ["N", "E"], "Q4": ["late-ok", "late-fail"],
            "Q4S": ["late-ok", "late-fail"], "Q7": ["inventory", "pending"], "Q8": ["health", "recover", "finalize"],
            "QG": ["closing-requested", "destroyed"], "Q1S": ["one"], "Q9": ["one"]}
T2 = {f"{q}-{v}" for q, vs in T2_PARTS.items() for v in vs}
check("C4", "T2 = 21", "r3 cases.md:101", 21, len(T2))
R1_T2 = 3 + 3 + 2 + 2 + 2 + 2 + 2           # r1 Q1..Q7
check("C5", "r1 T2 16 -> 21 (-Q5 2 -Q6 2 +Q4S 2 +Q8 3 +QG 2 +Q1S 1 +Q9 1)", "r1 cases-draft.md:38; r3 cases.md:17", (16, 21),
      (R1_T2, R1_T2 - 4 + 2 + 3 + 2 + 1 + 1))
L_ROWS = {f"L{i:02d}" for i in range(1, 14)}     # L01..L12 + L13
C16P = {f"C16P-sf{a}-ack{b}-fail{c}" for a, b, c in product((0, 1), repeat=3)}
C16W = {"C16W-after-pause", "C16W-next-tick", "C16W-after-resume"}
check("C6", "L 13, C16P 8, C16W 3", "r3 cases.md:102-104", (13, 8, 3), (len(L_ROWS), len(C16P), len(C16W)))
B_TOTAL = len(T1) + len(T2) + len(L_ROWS) + len(C16P) + len(C16W)
check("C7", "단위 b 합계", "r3 cases.md:10,:105", 120, B_TOTAL)
R1_B = R1_T1 + R1_T2 + 12 + 8 + 3
check("C8", "r1 b 133 -> 120 = -13 (-24 +11)", "r3 cases.md:15,:17", (133, -13, -24, 11),
      (R1_B, B_TOTAL - R1_B, -(fam_n["R1"] + R1C + 2 + 2), 1 + 2 + 3 + 2 + 1 + 1 + 1))

# ------------------------------------------------------------- D unit c
print("== D unit c")
A4 = ["A0", "A1", "A2", "A3"]
O1 = set()
O1 |= {f"O1-K4-{a}-{f}" for a in A4 for f in ("F1", "F2", "F3", "F4")}          # 16
O1 |= {f"O1-K1-{a}-{f}" for a in A4 for f in ("F1", "F3", "F4")}                # 12
O1 |= {f"O1-K1-{a}-F2" for a in ("A0", "A1")}                                    # 2
O1 |= {f"O1-K3-{a}-F2" for a in ("A0", "A1", "A2")}                              # 3
O1 |= {f"O1-K2-{a}-F2" for a in ("A0", "A1")}                                    # 2
check("D1", "O1 = 16+12+2+3+2", "r3 cases.md:165", 35, len(O1))
LT = {f"LT-{i:02d}" for i in range(1, 9)}                                        # cases.md:166
G05 = {f"G05-{a}-{r}" for a in ("A0", "A1") for r in ("DONE", "PENDING-ROW", "PENDING-NOROW", "NOTFOUND")}
G05 |= {f"G05-{a}-RT-{r}" for a in ("A0", "A1") for r in ("DONE", "FAIL")}
S1_PATHS = ["DEVICES", "STARTED", "REFUSAL", "REFUSAL-SYNC", "RECOVERED", "FINALIZED", "EXPORTED"]
S1 = {f"S1-{p}-{a}" for p in S1_PATHS for a in ("A0", "A1")}
check("D2", "LT 8, G05 8+4, S1 7x2", "r3 cases.md:166-168", (8, 12, 14), (len(LT), len(G05), len(S1)))
C_TOTAL = len(O1) + len(LT) + len(G05) + len(S1)
check("D3", "단위 c 합계", "r3 cases.md:11,:169", 69, C_TOTAL)
R1_C = 33 + 3      # r1 cases-draft.md:33-34 (G05 3 new + reuse 1 outside, O1 33)
check("D4", "r1 c 36 -> 69 = +33 (O1 +2, LT +8, G05 +9, S1 +14)", "r3 cases.md:15,:18", (36, 33, 2, 8, 9, 14),
      (R1_C, C_TOTAL - R1_C, len(O1) - 33, len(LT), len(G05) - 3, len(S1)))
TOTAL = A_TOTAL + B_TOTAL + C_TOTAL
check("D5", "전체 465, r1 407, +58", "r3 cases.md:12,:15; pA report.md:56,:59", (465, 407, 58),
      (TOTAL, R1_A + R1_B + R1_C, TOTAL - (R1_A + R1_B + R1_C)))
check("D6", "r2(pA §3) 가족 수치와 r3 동일", "pA report.md:53-55 vs r3 cases.md:9-11",
      {"a": (168, 90, 10, 8), "b": (75, 21, 13, 8, 3), "c": (35, 8, 12, 14)},
      {"a": (len(G2A), len(G2B), len(G2C), G2S_N), "b": (len(T1), len(T2), len(L_ROWS), len(C16P), len(C16W)),
       "c": (len(O1), len(LT), len(G05), len(S1))})

# --------------------------------------------- E IDs vs case-ids-r3.json
print("== E ids")
DOC_FAMS = {("a", "G2A"): G2A, ("a", "G2B"): G2B, ("a", "G2C"): G2C, ("b", "T1"): T1, ("b", "L"): L_ROWS,
            ("b", "C16P"): C16P, ("b", "C16W"): C16W, ("c", "O1"): O1, ("c", "LT"): LT, ("c", "G05"): G05, ("c", "S1"): S1}
doc_keys = [f"{fam}|{i}" for (u, fam), s in DOC_FAMS.items() for i in s]
doc_keys += [f"G2S|{k}-{s}" for k in KINDS for s in (101, 202, 303, 404)] + [f"T2|{i}" for i in T2]
check("E1", "문서 산식 기반 키 465개 유일", "r3 cases.md:9-12 산식", (465, 465), (len(doc_keys), len(set(doc_keys))))

with open(os.path.join(ROOT, "r3/work/case-ids-r3.json"), encoding="utf-8") as f:
    J = json.load(f)
PREFIX = {"a": "GSP01A-", "b": "GSP01B-", "c": "GSP01C-"}
all_ids = [i for u in J["ids"] for fam in J["ids"][u] for i in J["ids"][u][fam]]
check("E2", "JSON ID 465개, 중복 0", "cases.md:3 (r2와 같은 465개)", (465, 0), (len(all_ids), len(all_ids) - len(set(all_ids))))
check("E3", "JSON 가족별 개수 = 문서", "r3 cases.md:9-11",
      {"G2A": 168, "G2B": 90, "G2C": 10, "G2S": 8, "T1": 75, "T2": 21, "L": 13, "C16P": 8, "C16W": 3,
       "O1": 35, "LT": 8, "G05": 12, "S1": 14},
      {fam: len(J["ids"][u][fam]) for u in J["ids"] for fam in J["ids"][u]})
check("E4", "JSON counts/totals 필드 = 문서", "r3 cases.md:9-12", (276, 120, 69, 465),
      (J["totals"]["a"], J["totals"]["b"], J["totals"]["c"], J["total"]))
bad_prefix = [i for u in J["ids"] for fam in J["ids"][u] for i in J["ids"][u][fam] if not i.startswith(PREFIX[u])]
check("E5", "JSON 단위 접두 일관(GSP01A/B/C-)", "문서 규칙 없음(r1 cases-draft.md:57 등은 GSP01-)", 0, len(bad_prefix))


def tails(u, fam):
    return {i[len(PREFIX[u]):] for i in J["ids"][u][fam]}


exact = {}
for (u, fam), s in DOC_FAMS.items():
    if fam in ("LT", "C16W"):
        continue
    exact[fam] = (tails(u, fam) == s)
check("E6", "정확 집합 일치(G2A,G2B,G2C,T1,L,C16P,O1,G05,S1)", "문서 산식 vs JSON",
      {k: True for k in exact}, exact)
# structural comparisons where documents give only counts/labels
lt_struct = {i[:5] for i in tails("c", "LT")}
c16w_struct = tails("b", "C16W")
check("E7", "LT 번호 01..08, C16W 3시점", "r3 cases.md:166,:104", (LT, 3), (lt_struct, len(c16w_struct)))
t2j = tails("b", "T2")
t2_groups = {}
for i in t2j:
    g = i.split("-")[0]
    t2_groups[g] = t2_groups.get(g, 0) + 1
check("E8", "T2 묶음별 개수", "r3 cases.md:101",
      {q: len(v) for q, v in T2_PARTS.items()}, t2_groups)
t2_detail = {
    "Q1": {i.split("-")[1] for i in t2j if i.startswith("Q1-")},
    "Q2": {i.split("-")[1] for i in t2j if i.startswith("Q2-")},
    "Q3": {i.split("-")[1] for i in t2j if i.startswith("Q3-")},
    "Q4": {i.rsplit("-", 1)[1] for i in t2j if i.startswith("Q4-")},
    "Q4S": {i.rsplit("-", 1)[1] for i in t2j if i.startswith("Q4S-")},
    "Q7": {i.split("-", 1)[1] for i in t2j if i.startswith("Q7-")},
}
check("E9", "T2 세부 축(Q1·Q2 D{N,A,E}, Q3 D{N,E}, Q4·Q4S {ok,fail}, Q7)", "r1 cases-draft.md:161-167, r3 cases.md:116",
      {"Q1": {"N", "A", "E"}, "Q2": {"N", "A", "E"}, "Q3": {"N", "E"}, "Q4": {"ok", "fail"}, "Q4S": {"ok", "fail"},
       "Q7": {"inventory", "pending"}}, t2_detail)
# G2S (sequences are defined only in JSON/script, cases.md:26) -- check doc constraints
g2s = []
for i in tails("a", "G2S"):
    _, k, fct, st, seed, sq = i.split("-", 5)
    g2s.append((k, fct, st, seed, tuple(sq.split("."))))
seed_cfg = {}
for k, fct, st, seed, sq in g2s:
    seed_cfg.setdefault(seed, set()).add((fct, st, sq))
ok_len = all(len(sq) == 8 for *_, sq in g2s)
ok_excl = all(not excluded(sq, st) for _, _, st, _, sq in g2s)
one_cfg = all(len(v) == 1 for v in seed_cfg.values())
check("E10", "G2S: seed 4 x kind 2, 길이 8, 같은 제외 규칙, seed별 시작·fact 고정", "r3 cases.md:65",
      (4, 8, True, True, True), (len(seed_cfg), len(g2s), ok_len, ok_excl, one_cfg))
g2s_resel = sorted({(seed, k) for k, _, st, seed, sq in g2s if "reselect" in gen_invariant(sq, st)})
check("E11", "G2S 재선택 행 = seed 303의 2행", "r3 cases.md:70", [("s303", "stt"), ("s303", "summary")], g2s_resel)
removed = [i for i in all_ids if any(t in i for t in ("-R1-", "-R1c", "-Q5", "-Q6"))]
check("E12", "분모에서 뺀 R1·R1c·Q5·Q6 ID 0", "r3 cases.md:20", 0, len(removed))
check("E13", "G05-FIX2-0000은 분모 밖(재사용 목록에만)", "r3 cases.md:190; pA report.md:58",
      (False, True), ("G05-FIX2-0000" in all_ids, any("G05-FIX2-0000" in x for x in J["reused_existing"].get("c", []))))
check("E14", "r3 JSON = r2 JSON(바이트), 분모·ID 불변 주장", "r3 cases.md:3,:15", True, R2_JSON_SAME)

# --------------------------------------------------------------- F mutants
print("== F mutants")
R1_REQ = {"a": ["MG1", "MG2", "MG3", "MG4", "MG6", "MG7"], "c": ["R05b", "R05d", "MO-1", "MO-2", "MO-3", "MO-4", "MO-5", "MO-7", "MO-8"],
          "b": ["MC-1", "MC-2", "M1", "M2", "M3", "M8", "M10", "M11", "M15"]}       # r1 cases-draft.md:233-256
R1_OPT = ["MG5", "MG8", "MO-6", "MO-9", "R05x", "MC-3", "M4", "M5", "M6", "M7", "M9", "M12", "M13", "M14", "M16"]  # :229
GD22_ADD = ["M4", "M5", "M6", "M7", "M9"]          # decisions-r1.json GD-22
OBS = ["M1", "M2", "M9"]                           # decisions-r2.json RV-01
GD22A = ["MG10", "MG11"]                           # decisions-r2.json GD-22a
# r3 cases.md:47-51
R3_REQ = {"a": ["MG1", "MG2", "MG3", "MG4", "MG6", "MG7"],
          "b": ["MC-1", "MC-2", "M3", "M4", "M5", "M6", "M7", "M8", "M10", "M11", "M15"],
          "c": ["R05b", "R05d", "MO-1", "MO-2", "MO-3", "MO-4", "MO-5", "MO-7", "MO-8", "MG10", "MG11"]}
R3_REC = {"b": [f"M{i}" for i in range(17, 25)], "c": ["MO-12", "MLT-1"]}
R3_OPT = {"a": ["MG5", "MG8", "MG9"], "b": ["M6b", "MC-3", "M12", "M13", "M14", "M16"], "c": ["MO-6", "MO-9", "R05x", "MLT-3"]}
R2_REC = {"b": [f"M{i}" for i in range(17, 25)], "c": ["MG10", "MG11", "MO-12", "MLT-1"]}   # r2/cases.md:39-40

r1req = [m for v in R1_REQ.values() for m in v]
check("F1", "r1 필수 24, 선택 15, 전체 39", "r1 cases-draft.md:229; root-eval/eval.md:52", (24, 15, 39),
      (len(r1req), len(R1_OPT), len(set(r1req) | set(R1_OPT))))
set29 = set(r1req) | set(GD22_ADD)
check("F2", "판정 필수 29 = 24 + M4·M5·M6·M7·M9", "decisions-r1.json GD-22; cases.md:53", 29, len(set29))
set26 = set29 - set(OBS)
per26 = {u: len([m for m in set26 if m in R3_REQ[u]]) for u in R3_REQ}
check("F3", "29 - M1·M2·M9 = 26 (a 6, b 11, c 9)", "pA report.md:60; contract.md:53", (26, {"a": 6, "b": 11, "c": 9}),
      (len(set26), per26))
r3req = [m for v in R3_REQ.values() for m in v]
check("F4", "r3 필수 집합 = 26 ∪ {MG10, MG11}", "r3 cases.md:47-50; decisions-r2.json GD-22a", True,
      set(r3req) == set26 | set(GD22A))
check("F5", "r3 필수 a 6 + b 11 + c 11 = 28", "r3 cases.md:47-50; contract.md:53", (6, 11, 11, 28),
      (len(R3_REQ["a"]), len(R3_REQ["b"]), len(R3_REQ["c"]), len(set(r3req))))
check("F6", "b 11 = MC 2 + M 9", "작업 지시·pA report.md:60", (2, 9),
      (len([m for m in R3_REQ["b"] if m.startswith("MC")]), len([m for m in R3_REQ["b"] if not m.startswith("MC")])))
check("F7", "c 11 = R05 2 + MO 7 + MG10 + MG11", "r3 cases.md:49,:195", (2, 7, 2),
      (len([m for m in R3_REQ["c"] if m.startswith("R05")]), len([m for m in R3_REQ["c"] if m.startswith("MO")]),
       len([m for m in R3_REQ["c"] if m.startswith("MG")])))
check("F8", "29 + 2 = 28 + 3", "r3 cases.md:53", True, len(set29) + 2 == len(set(r3req)) + len(OBS))
r2rec = [m for v in R2_REC.values() for m in v]
r3rec = [m for v in R3_REC.values() for m in v]
check("F9", "GD-22a 후보 12(r2) - MG10·MG11 = 남은 권고 10(b 8, c 2)", "r2/cases.md:39-41; r3 cases.md:48-50; contract.md:53,:288",
      (12, 10, 8, 2, True), (len(r2rec), len(r3rec), len(R3_REC["b"]), len(R3_REC["c"]), set(r3rec) == set(r2rec) - set(GD22A)))
check("F10", "모두 채택 시 38 (28+10 = 26+12)", "contract.md:288; pA report.md:60", (38, 38),
      (len(set(r3req)) + len(r3rec), len(set26) + len(r2rec)))
r3opt = [m for v in R3_OPT.values() for m in v]
cats = [set(r3req), set(r3rec), set(r3opt), set(OBS)]
disjoint = all(not (cats[i] & cats[j]) for i in range(4) for j in range(i + 1, 4))
check("F11", "필수·권고·선택·OBS1 대응 서로소, 이름 전체 54 = r1 39 + 새 15", "r3 cases.md:47-51",
      (True, 54), (disjoint, len(set().union(*cats))))
r1opt_where = {m: ("req" if m in r3req else "opt" if m in r3opt else "obs" if m in OBS else "lost") for m in R1_OPT}
check("F12", "r1 선택 15의 r3 행방(필수·선택·OBS1 대응, 유실 0)", "r1 cases-draft.md:229 vs r3 cases.md:47-51",
      0, list(r1opt_where.values()).count("lost"))
RESTORED = ["MC-3", "M12", "M13", "M14", "M16"]
check("F13", "복원 5개 = r3 b 선택, 필수·권고 아님", "r3 cases.md:48,:155; unit-b.md:130", ("opt",) * 5,
      tuple("opt" if m in R3_OPT["b"] and m not in r3req and m not in r3rec else "?" for m in RESTORED))

# detection rows named in documents -> must exist in the doc-derived denominator
DET = {
    # mutant: (doc ref, rows that must exist)
    "MG9": ("cases.md:90", GD23),
    "MG10": ("cases.md:195 (G05-A1), contract.md:265 (NOT_FOUND·대기 행 없음)", {"G05-A1-NOTFOUND", "G05-A1-PENDING-NOROW"}),
    "MG11": ("cases.md:195 (S1-EXPORTED)", {"S1-EXPORTED-A0", "S1-EXPORTED-A1"}),
    "R05b": ("r1 cases-draft.md:239 G05-A1-NOROW", {"G05-A1-PENDING-NOROW"}),
    "R05d": ("r1 cases-draft.md:240 G05-A1-NOTFOUND", {"G05-A1-NOTFOUND"}),
    "MO-1": ("r1 :241 O1 A1·A2", {i for i in O1 if "-A1-" in i or "-A2-" in i}),
    "MO-3": ("r1 :243 O1 A0", {i for i in O1 if "-A0-" in i}),
    "MO-4": ("r1 :244 O1 A3", {i for i in O1 if "-A3-" in i}),
    "MO-5": ("r1 :245 O1 K1", {i for i in O1 if "-K1-" in i}),
    "MO-7": ("r1 :246 O1 K1xF3/F4", {i for i in O1 if "-K1-" in i and i[-2:] in ("F3", "F4")}),
    "MO-8": ("r1 :247 O1 F1", {i for i in O1 if i.endswith("F1")}),
    "MO-12": ("cases.md:197 K1xF2", {"O1-K1-A0-F2", "O1-K1-A1-F2"}),
    "MLT-1": ("cases.md:197 LT-02", {"LT-02"}),
    "M3": ("r1 :252 R2·Q1, cases.md:119 Q1S", {i for i in T1 if i.startswith("T1-R2-")} | {"Q1-N", "Q1S-one"}),
    "M5": ("cases.md:145 R7·R8·R9의 X7", {"T1-R7-X7-A", "T1-R7-X7-P", "T1-R7-X7-E", "T1-R8-X7-N", "T1-R9-X7-A", "T1-R9-X7-P"}),
    "M8": ("r1 :253 Q4", {"Q4-late-ok", "Q4-late-fail"}),
    "M10": ("r1 :254 R2/R3", {i for i in T1 if i.startswith(("T1-R2-", "T1-R3-"))}),
    "M11": ("r1 :255 L05", {"L05"}),
    "M15": ("r1 :256 L08·L09", {"L08", "L09"}),
    "MC-1": ("r1 :248 C16P·C16W", C16P | C16W),
    "MC-2": ("r1 :249 C16P", C16P),
    "M17": ("cases.md:147 L13", {"L13"}),
    "M18": ("cases.md:148 L12", {"L12"}),
    "M19": ("cases.md:149 L06·L11", {"L06", "L11"}),
    "M20": ("cases.md:150 QG", {"QG-closing-requested", "QG-destroyed"}),
    "M21": ("cases.md:151 Q8", {"Q8-health", "Q8-recover", "Q8-finalize"}),
    "M22": ("cases.md:152 Q8 복구·확정", {"Q8-recover", "Q8-finalize"}),
    "M23": ("cases.md:153 Q9", {"Q9-one"}),
    "M24": ("cases.md:154 Q1·Q4", {"Q1-N", "Q4-late-ok"}),
    "M6b": ("cases.md:155 R6-XO", {"T1-R6-XO-A"}),
    "MC-3": ("cases.md:155 C16W 완료 직후", {"C16W-after-pause"}),
    "M12": ("cases.md:155 L4 계열", {"L04"}),
    "M13": ("cases.md:155 L 행", set(L_ROWS)),
    "M14": ("cases.md:155 L 행", set(L_ROWS)),
    "MG1": ("r1 :233 G2A sX 직후", set(G2A)),
    "MG2": ("r1 :234 G2A P 직후", {i for i in G2A if ".P" in i or "-P." in i}),
    "MG3": ("r1 :235 G2B", set(G2B)),
    "MG4": ("r1 :236 G2A T 직후", {i for i in G2A if ".T" in i or "-T." in i}),
    "MG6": ("r1 :237 G2B 같은 문맥 행", {i for i in G2B if i.endswith(("-same", "-P-origin"))}),
    "MG7": ("r1 :238 G2A/G2B T 뒤", {i for i in G2A | G2B if i.endswith("-T") or ".T" in i}),
    "MO-2": ("r1 :242 O1 전 행", set(O1)),
}
ALLROWS = G2A | G2B | G2C | T1 | T2 | L_ROWS | C16P | C16W | O1 | LT | G05 | S1
missing = {m: sorted(rows - ALLROWS) for m, (ref, rows) in DET.items() if rows - ALLROWS or not rows}
check("F14", f"문서가 이름 붙인 검출 행이 분모 안에 존재({len(DET)} 변이)", "각 DET ref", {}, missing)
NO_ROW_REQ = {"M4", "M6", "M7"}                                     # -> U4
NO_ROW_OPT = {"M16", "MO-6", "MO-9", "R05x", "MG5", "MG8", "MLT-3"}  # -> U5
ALL_NAMES = set(r3req) | set(r3rec) | set(r3opt) | set(OBS)
check("F14b", "검출 행 대조 완결성: DET 41 + 행 미기재 필수 3 + 선택 7 + OBS1 3 = 54", "r3 cases.md:47-51",
      (41, 54, set()), (len(DET), len(set(DET) | NO_ROW_REQ | NO_ROW_OPT | set(OBS)),
                        ALL_NAMES ^ (set(DET) | NO_ROW_REQ | NO_ROW_OPT | set(OBS))))
# required (judgement 29) mutants whose r1 detection families were all removed from b
# families: r1 cases-draft.md:233-256; M4..M7, M9 from r1 research/readmodel.md:319-324
R1_DET_FAM = {"MG1": ["G2A"], "MG2": ["G2A"], "MG3": ["G2B"], "MG4": ["G2A"], "MG6": ["G2B"], "MG7": ["G2A", "G2B"],
              "R05b": ["G05"], "R05d": ["G05"], "MO-1": ["O1"], "MO-2": ["O1"], "MO-3": ["O1"], "MO-4": ["O1"],
              "MO-5": ["O1"], "MO-7": ["O1"], "MO-8": ["O1"], "MC-1": ["C16P", "C16W"], "MC-2": ["C16P"],
              "M1": ["R1", "Q6"], "M2": ["R1", "Q5"], "M3": ["R2", "Q1"], "M8": ["Q4"], "M10": ["R2", "R3"],
              "M11": ["L05"], "M15": ["L08", "L09"], "M4": ["Q1"], "M5": ["R7", "R8", "R9"], "M6": ["R6"],
              "M7": ["R7"], "M9": ["Q6"]}
REMOVED_FAM = {"R1", "R1c", "Q5", "Q6"}          # r3 cases.md:20
check("F15a", "판정 29 전부에 r1 검출 가족이 있음", "r1 cases-draft.md:233-256, readmodel.md:319-324",
      set29, set(R1_DET_FAM))
gone = sorted(m for m, fams in R1_DET_FAM.items() if set(fams) <= REMOVED_FAM)
check("F15", "검출 가족이 모두 빠진 필수 변이 = M1·M2·M9 → OBS1-FIX 대응 3", "cases.md:53; contract.md:176",
      ["M1", "M2", "M9"], gone)
# note: r1 research readmodel.md:316 lists M1 -> "T1 R1, Q1(E)"; Q1-E stays in r3 b
alt_m1 = {"R1", "Q1"} <= REMOVED_FAM
print("  note: with readmodel.md:316 (M1 -> R1, Q1(E)) M1 detection fully removed?", alt_m1)

# --------------------------------------------------------------- G RV-02
print("== G RV-02")


def cls_b(fam, row):
    # contract.md:78-95 + research/rv02-receipt.md:110-134 (literal classes)
    if fam == "C16P":
        return "none"
    if fam == "T1":
        return "C" if row.startswith(("T1-R8-", "T1-R10-")) else "P"
    if fam == "T2":
        g = row.split("-")[0]
        if g in ("Q1", "Q2", "Q3", "Q7"):
            return "E"
        if g in ("Q4S", "Q8", "Q1S"):
            return "C"
        return "P"                                  # Q4, QG, Q9
    if fam == "L":
        return "C" if row == "L12" else "P"
    return "P"                                      # C16W


def cls_c(fam, row):
    # contract.md:81,:93 + research/rv02-receipt.md:145-163
    if fam == "O1":
        return "C" if "-K1-" in row else "P"
    if fam == "LT":
        return {"LT-06": "C", "LT-07": "E", "LT-08": "E"}.get(row, "P")
    if fam == "G05":
        return "C"
    if fam == "S1":
        return "P" if row.startswith(("S1-DEVICES", "S1-STARTED")) else "C"
    raise ValueError(fam)


def tally(rows):
    w = sum(1 for c in rows if c != "none")
    return (w, sum(1 for c in rows if c in ("C", "P")), sum(1 for c in rows if c == "C"),
            sum(1 for c in rows if c == "E"), sum(1 for c in rows if c == "none"))


b_rows = [cls_b("T1", r) for r in T1] + [cls_b("T2", r) for r in T2] + [cls_b("L", r) for r in L_ROWS] + \
         [cls_b("C16P", r) for r in C16P] + [cls_b("C16W", r) for r in C16W]
c_rows = [cls_c("O1", r) for r in O1] + [cls_c("LT", r) for r in LT] + [cls_c("G05", r) for r in G05] + \
         [cls_c("S1", r) for r in S1]
check("G1", "b (창, 영수증 필요, 직접, 예외, 창 없음)", "contract.md:92", (112, 102, 16, 10, 8), tally(b_rows))
check("G2", "c (창, 영수증 필요, 직접, 예외, 창 없음)", "contract.md:93", (69, 67, 37, 2, 0), tally(c_rows))
check("G3", "b 직접 16 구성", "contract.md:92", {"R8": 3, "R10": 6, "Q4S": 2, "Q8": 3, "L12": 1, "Q1S": 1},
      {"R8": fam_n["R8"], "R10": fam_n["R10"], "Q4S": 2, "Q8": 3, "L12": 1, "Q1S": 1})
check("G4", "c 직접 37 구성(O1-K1 14, LT-06 1, G05 12, S1 10)", "contract.md:93",
      (14, 1, 12, 10), (len({i for i in O1 if "-K1-" in i}), 1, len(G05),
                        sum(1 for r in S1 if cls_c("S1", r) == "C")))
check("G5", "예외 행 b Q1·Q2·Q3·Q7 10, c LT-07·LT-08 2", "contract.md:81", (10, 2),
      (sum(len(T2_PARTS[q]) for q in ("Q1", "Q2", "Q3", "Q7")), 2))
dn = sorted(r for r in T1 if r.endswith("-N"))
dn_fam = {}
for r in dn:
    f = r.split("-")[1]
    dn_fam[f] = dn_fam.get(f, 0) + 1
check("G6", "공유 창 허용 D=N T1 28행(R2-N 5, R3 6, R4 4, R5 6, R6-N 4, R8 3)", "contract.md:80; cases.md:39,:134",
      (28, {"R2": 5, "R3": 6, "R4": 4, "R5": 6, "R6": 4, "R8": 3}), (len(dn), dn_fam))
# ranges -- contract.md:99-100
c_min = 37 - 2          # EXPORTED x {A0,A1} not direct when health schema != 2
c_max = 37 + 1          # LT-03 direct when its success path is RECOVERED/FINALIZED/EXPORTED
check("G7", "c 직접 범위 35~38", "contract.md:99", (35, 38), (c_min, c_max))
b_fail_rows = [f"{q}-late-fail" for q in ("Q4", "Q4S") if "late-fail" in T2_PARTS[q]]   # r1 :164, cases.md:116
b_exc = tally(b_rows)[3]
b_exc_max = b_exc + len(b_fail_rows)
check("G8", "b 예외 최대 12(Q4·Q4S 실패 행 2), 그때 영수증 필요 100", "contract.md:100", (12, 100),
      (b_exc_max, tally(b_rows)[0] - b_exc_max))
b_direct_at_max = tally(b_rows)[2] - sum(1 for r in b_fail_rows if cls_b("T2", r) == "C")
print("  note: at b exceptions", b_exc_max, "b direct becomes", b_direct_at_max, "(Q4S late-fail leaves C); not stated in contract")
print("  note: research rv02-receipt.md:124 (Q7 as injection -> C) gives b exceptions", b_exc - 2,
      "; :154 (LT-08 split -> P) gives c exceptions 1 -- contract states neither")
check("G9", "조사 §3.3(b 101/15, Q1S 설계 확인) -> r3(Q1S를 C로) 102/16", "research/rv02-receipt.md:174 vs contract.md:92,:95",
      (102, 16), (101 + 1, 15 + 1))

# ------------------------------------------------------- H supplementary
print("== H supplementary")
cs = lambda frames, rate: frames * 100 // rate      # centiseconds, exact here
check("H1", "L 손계산: L06 0.05, HEAD 0.02, L11 0.06, L13 0.01, M17 0.04", "cases.md:108-111, r1 cases-draft.md:179-186",
      (5, 2, 6, 1, 4), (cs(1440, 48000) + cs(960, 48000), cs(960, 48000), cs(1440, 48000) + cs(960 + 480, 48000),
                        cs(480, 48000), cs(1440, 48000) + cs(480, 48000)))
exact_centi = all((f * 100) % r == 0 for f, r in ((1440, 48000), (960, 48000), (480, 48000), (882, 44100)))
check("H2", "사용 frame 값이 0.01초 배수(셋째 자리 5 없음)", "cases.md:113", True, exact_centi)
HUNKS = [(469, 2, 469, 3), (474, 0, 476, 2), (1482, 1, 1485, 4), (1487, 1, 1493, 2)]   # contract.md:19


def shift(old):
    off = 0
    for os_, ol, ns, nl in HUNKS:
        end = os_ + ol - 1 if ol else os_
        if old > end:
            off += nl - ol
    return old + off


check("H3", "QTIMER 행 이동 표(471~474 +1, 475~1481 +3, 1483~1486 +6, 1488~ +7)", "contract.md:21-30",
      (1, 3, 6, 7), (shift(471) - 471, shift(475) - 475, shift(1483) - 1483, shift(1488) - 1488))
PAIRS = {1457: 1460, 1189: 1192, 530: 533, 561: 564, 807: 810, 899: 902, 971: 974, 997: 1000, 478: 481}
check("H4", "인용 행 HEAD→Q 대응 9쌍", "contract.md:66,:238-249", PAIRS, {k: shift(k) for k in PAIRS})

# ------------------------------------------- U not decidable from documents
U = "UNDETERMINED"
check("U1", "r3 문서의 ID 규칙(문서에 규칙 없음; r1 형식 GSP01-, JSON은 GSP01A/B/C-)", "r3 cases.md:3,:23-26; r1 cases-draft.md:57,:86,:120,:155",
      "rule in r3 docs", None, U)
check("U2", "G2S 사건열·Q8 3분할·T2/LT/C16W ID 꼬리의 문서 정의(JSON에만 있음)", "r3 cases.md:26",
      "defined in docs", None, U)
check("U3", "c 직접 요구 S1 10행이 어느 경로인지(계약에는 개수만)", "contract.md:93 vs research/rv02-receipt.md:157-163",
      "path list in r3 docs", None, U)
check("U4", "필수 M4·M6·M7의 검출 행(r3 문서에 없음, r1 조사 Q1·R6·R7)", "cases.md:145; r1 research/readmodel.md:319-322",
      "rows named in r3", None, U)
check("U5", "선택 M16·MO-6·MO-9·R05x·MG5·MG8 검출 행 r3에 없음, MLT-3은 분모 밖 QT-S3-03/04", "cases.md:47-49,:155,:198",
      "rows named in r3", None, U)

# --------------------------------------------------------------- report
print()
for cid, st, desc, ref, doc, got in RESULTS:
    flag = "" if st == "MATCH" else "  <<<"
    print(f"{cid:4} {st:9} {desc} [{ref}]{flag}")
    if st != "MATCH":
        print(f"      doc={doc!r}\n      got={got!r}")
n = {s: sum(1 for r in RESULTS if r[1] == s) for s in ("MATCH", "MISMATCH", "UNDETERMINED")}
print(f"\nCALC MATCH {n['MATCH']} / MISMATCH {n['MISMATCH']} / UNDETERMINED {n['UNDETERMINED']}")
