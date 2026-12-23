"""GS-P01 r3 cases.md 분모 독립 재계산(산술·조합 열거만, 제품 import 없음).

근거: r3/cases.md, r3/contract.md §2.1, r1 cases-draft.md §3.1·§3.2·§3.6·§3.7,
r3/research/rv02-receipt.md §3.1·§3.2(행 분류 근거). 작성자 열거 스크립트는 쓰지 않는다.
"""
from itertools import product
import json
import sys

OUT = {}


def put(key, value):
    OUT[key] = value


# ---------------------------------------------------------------- 단위 a
SIGMA = ["sA", "sB", "sN", "P", "T", "R"]
START_SEL = {"N0": "sN", "A1": "sA"}


def g2a_valid(seq, start):
    """r1 §3.1 X1~X4를 문자 그대로 적용한다."""
    if seq[0] == "R":  # X1 첫 사건 R
        return False
    if seq[0] == START_SEL[start]:  # X4 후반: 첫 사건이 시작 선택과 같은 sX
        return False
    for a, b in zip(seq, seq[1:]):
        if a == b == "R":  # X2
            return False
        if a == b == "P":  # X3
            return False
        if a == b and a.startswith("s"):  # X4 전반: 같은 sX 연속
            return False
    return True


def g2a_seqs(length, start):
    return [s for s in product(SIGMA, repeat=length) if g2a_valid(s, start)]


g2a = {}
for L in (2, 3, 4):
    per = {I: g2a_seqs(L, I) for I in START_SEL}
    g2a[L] = {I: len(v) for I, v in per.items()}
    if L == 2:
        put("G2A_L2_sequences", {I: [".".join(s) for s in v] for I, v in per.items()})
put("G2A_per_start", g2a)
put("G2A_L2_total_36", 6 ** 2)


def g2a_valid_x5(seq, start):
    """r1 조사 g02b.md:278 X5(선택): P 뒤에 sX가 아닌 사건 제외."""
    if not g2a_valid(seq, start):
        return False
    return all(not (a == "P" and not b.startswith("s")) for a, b in zip(seq, seq[1:]))


put("G2A_X5_per_start", {L: len([s for s in product(SIGMA, repeat=L) if g2a_valid_x5(s, "N0")])
                         for L in (2, 3, 4)})


def g2a_sem_trace(seq, start):
    """r1 §3.1 추상 모델의 sel·pend·origin만 추적한다.
    반환: 현재 선택을 pend=0에서 다시 고르는 sX(표에 행이 없는 전이)가 있는지."""
    sel = "A" if start == "A1" else "N"
    pend, origin = False, None
    gap = False
    for e in seq:
        if e.startswith("s"):
            x = e[1]
            if not pend and x == sel:
                gap = True  # 'sX, X ≠ (pend ? origin : sel)'도 'X = origin(pend=1)'도 아님
            sel, pend = x, False
        elif e == "P":
            if not pend:
                origin = sel
            sel, pend = "N", True
    return gap


sens = {}
for L in (2, 3):
    sens[L] = {I: len([s for s in g2a_seqs(L, I) if not g2a_sem_trace(s, I)]) for I in START_SEL}
    sens[f"{L}_gap_seqs"] = {I: [".".join(s) for s in g2a_seqs(L, I) if g2a_sem_trace(s, I)]
                             for I in START_SEL} if L == 2 else None
put("G2A_if_X4_semantic", sens)

KINDS = ["stt", "summary"]
FACTS = ["F1", "F2"]
G2A_rows = [
    (k, f, I, s)
    for k in KINDS
    for f in FACTS
    for I in START_SEL
    for s in g2a_seqs(2, I)
]
assert len(set(G2A_rows)) == len(G2A_rows)
put("G2A", len(G2A_rows))
G2A_L3_rows = [
    (k, f, I, s) for k in KINDS for f in FACTS for I in START_SEL for s in g2a_seqs(3, I)
]
put("G2A_L3_alt", len(G2A_L3_rows))
put("G2A_L2_or_L3_alt_if_cumulative", len(G2A_rows) + len(G2A_L3_rows))

# G2B: r3 a.3 + r1 §3.2 문맥 사건 정의
ERR_START = {"E1": "N0", "E2": "A1", "E3": "A1"}
CTX = {
    "N0": ["sA", "sB", "sN(same)", "P->origin", "T", "cfg", "refresh"],
    "A1": ["sB", "sN", "sA(same)", "P->origin", "T", "cfg", "refresh"],
}
ORDERS = ["ERCR", "ECR"]
G2B_rows = []
for e, start in ERR_START.items():
    for o in ORDERS:
        for k in KINDS:
            ctx = CTX[start] + (["D"] if k == "summary" else [])
            for c in ctx:
                G2B_rows.append((e, o, k, c))
assert len(set(G2B_rows)) == len(G2B_rows)
put("G2B", len(G2B_rows))
put("G2B_ctx_stt_summary", (len(CTX["N0"]), len(CTX["N0"]) + 1))
gd23 = [r for r in G2B_rows if r[0] in ("E2", "E3") and r[1] == "ECR" and r[3] in ("T", "D")]
put("G2B_GD23_rows", len(gd23))
put("G2B_TD_rows_all", len([r for r in G2B_rows if r[3] in ("T", "D")]))
put("G2B_r1_E1E2_only", len([r for r in G2B_rows if r[0] != "E3"]))

G2C_rows = list(product(["lock", "unavailable", "deleted+S", "deleted+L", ".tmp-journal"], KINDS))
put("G2C", len(G2C_rows))
G2S_rows = list(product(KINDS, [101, 202, 303, 404]))
put("G2S", len(G2S_rows))
A_TOTAL = len(G2A_rows) + len(G2B_rows) + len(G2C_rows) + len(G2S_rows)
put("a_total", A_TOTAL)

# ---------------------------------------------------------------- 단위 b
# r1 §3.6 표(예외 X × 녹음 상태 D). R1·R1c는 r3에서 b 밖.
T1_DEF = {
    "R2": (["X1", "X2", "X3", "X6", "X7"], ["N", "A", "E"]),
    "R3": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R4": (["X1", "X2", "X5", "X7"], ["N"]),
    "R5": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R6": (["X1", "X2", "X5", "X7"], ["N", "A"]),
    "R7": (["X1", "X2", "X3", "X4", "X6", "X7"], ["A", "P", "E"]),
    "R8": (["X1", "X6", "X7"], ["N"]),
    "R9": (["X1", "X2", "X6", "X7"], ["A", "P"]),
}
T1_rows = []
for r, (xs, ds) in T1_DEF.items():
    for x, d in product(xs, ds):
        T1_rows.append((r, x, d))
for x, op in product(["X1", "X2", "X3"], ["recover", "finalize"]):
    T1_rows.append(("R10", x, op))  # D 열은 '—'
T1_rows.append(("R6-XO", "XO", "?"))  # D는 r3 문서에 명시 없음
assert len(set(T1_rows)) == len(T1_rows)
t1_by = {}
for r in T1_rows:
    t1_by[r[0]] = t1_by.get(r[0], 0) + 1
put("T1_by_sub", t1_by)
put("T1", len(T1_rows))
R1_r1 = 5 * 3  # X1,X2,X3,X6,X7 × A,P,E
R1c_r1 = 5  # :460 :469 :479 :737 :1185 × X1 × A
put("RO2T1_r1", len(T1_rows) - 1 + R1_r1 + R1c_r1)

T2_DEF = {
    "Q1": ["N", "A", "E"],
    "Q2": ["N", "A", "E"],
    "Q3": ["N", "E"],
    "Q4": ["late-ok", "late-fail"],
    "Q4S": ["B-ok", "B-fail"],
    "Q7": ["inventory", "pending"],
    "Q8": ["health", "recover", "finalize"],  # 분할은 rv02-receipt §3.1(cases.md에는 3만 있음)
    "QG": ["closing-requested", "destroyed"],
    "Q1S": ["same-selection"],
    "Q9": ["A"],
}
T2_rows = [(q, v) for q, vs in T2_DEF.items() for v in vs]
assert len(set(T2_rows)) == len(T2_rows)
put("T2_by_sub", {q: len(v) for q, v in T2_DEF.items()})
put("T2", len(T2_rows))
put("RO2T2_r1", len(T2_rows) - 2 - 3 - 2 - 1 - 1 + 2 + 2)  # −Q4S−Q8−QG−Q1S−Q9 + Q5 + Q6

L_rows = [f"L{i:02d}" for i in range(1, 14)]
put("L", len(L_rows))
C16P_rows = list(product([False, True], repeat=3))
put("C16P", len(C16P_rows))
C16W_rows = ["after-pause", "after-tick", "after-resume"]
put("C16W", len(C16W_rows))
B_TOTAL = len(T1_rows) + len(T2_rows) + len(L_rows) + len(C16P_rows) + len(C16W_rows)
put("b_total", B_TOTAL)

# RV-02 §2.1 분류(contract §2.1 문장 + rv02-receipt §3.1의 C 표시)
b_rows = (
    [("T1",) + r for r in T1_rows]
    + [("T2",) + r for r in T2_rows]
    + [("L", r) for r in L_rows]
    + [("C16P", r) for r in C16P_rows]
    + [("C16W", r) for r in C16W_rows]
)
B_EXC = {"Q1", "Q2", "Q3", "Q7"}


def b_window(row):
    return row[0] != "C16P"


def b_exception(row):
    return row[0] == "T2" and row[1] in B_EXC


def b_direct(row):
    if row[0] == "T1":
        return row[1] in ("R8", "R10")
    if row[0] == "T2":
        return row[1] in ("Q4S", "Q8", "Q1S")
    if row[0] == "L":
        return row[1] == "L12"
    return False


def b_shared_ok(row):
    # D=N T1 주입 행. R10('—'·복구·확정)과 R6-XO(D 미명시)는 넣지 않는다.
    return row[0] == "T1" and row[3] == "N"


bw = [r for r in b_rows if b_window(r)]
put("RV02_b", {
    "window": len(bw),
    "receipt_needed_excl_exc": len([r for r in bw if not b_exception(r)]),
    "direct": len([r for r in bw if b_direct(r) and not b_exception(r)]),
    "exceptions": len([r for r in bw if b_exception(r)]),
    "no_window": len(b_rows) - len(bw),
    "shared_DN": len([r for r in b_rows if b_shared_ok(r)]),
    "shared_DN_by_sub": {s: len([r for r in b_rows if b_shared_ok(r) and r[1] == s])
                         for s in ("R2", "R3", "R4", "R5", "R6", "R8")},
})

# ---------------------------------------------------------------- 단위 c
A4 = ["A0", "A1", "A2", "A3"]
F4 = ["F1", "F2", "F3", "F4"]
O1_rows = (
    [("K4", a, f) for a, f in product(A4, F4)]
    + [("K1", a, f) for a, f in product(A4, ["F1", "F3", "F4"])]
    + [("K1", a, "F2") for a in ["A0", "A1"]]
    + [("K3", a, "F2") for a in ["A0", "A1", "A2"]]
    + [("K2", a, "F2") for a in ["A0", "A1"]]
)
assert len(set(O1_rows)) == len(O1_rows)
put("O1", len(O1_rows))
put("O1_parts", [16, 12, 2, 3, 2])
put("O1_r1", len(O1_rows) - 2)
put("O1_full_alt", 4 * 4 * 4)
LT_rows = [f"LT-{i:02d}" for i in range(1, 9)]
put("LT", len(LT_rows))
G05_rows = (
    [("del", a, o) for a, o in product(["A0", "A1"], ["DONE", "PENDING-ROW", "PENDING-NOROW", "NOT_FOUND"])]
    + [("retry", a, o) for a, o in product(["A0", "A1"], ["RT-DONE", "RT-FAIL"])]
)
put("G05", len(G05_rows))
S1_PATHS = ["DEVICES", "STARTED", "REFUSAL", "REFUSAL-SYNC", "RECOVERED", "FINALIZED", "EXPORTED"]
S1_rows = list(product(S1_PATHS, ["A0", "A1"]))
put("S1", len(S1_rows))
C_TOTAL = len(O1_rows) + len(LT_rows) + len(G05_rows) + len(S1_rows)
put("c_total", C_TOTAL)

c_rows = (
    [("O1",) + r for r in O1_rows]
    + [("LT", r) for r in LT_rows]
    + [("G05",) + r for r in G05_rows]
    + [("S1",) + r for r in S1_rows]
)
C_EXC = {"LT-07", "LT-08"}
S1_DIRECT = {"REFUSAL", "REFUSAL-SYNC", "RECOVERED", "FINALIZED", "EXPORTED"}  # rv02 §3.2 C 표시


def c_exception(row):
    return row[0] == "LT" and row[1] in C_EXC


def c_direct(row):
    if row[0] == "O1":
        return row[1] == "K1"
    if row[0] == "LT":
        return row[1] == "LT-06"
    if row[0] == "G05":
        return True
    if row[0] == "S1":
        return row[1] in S1_DIRECT
    return False


put("RV02_c", {
    "window": len(c_rows),
    "receipt_needed_excl_exc": len([r for r in c_rows if not c_exception(r)]),
    "direct": len([r for r in c_rows if c_direct(r) and not c_exception(r)]),
    "direct_parts": {
        "O1-K1": len([r for r in c_rows if r[0] == "O1" and r[1] == "K1"]),
        "LT-06": 1,
        "G05": len(G05_rows),
        "S1": len([r for r in c_rows if r[0] == "S1" and r[1] in S1_DIRECT]),
    },
    "exceptions": len([r for r in c_rows if c_exception(r)]),
})

# ---------------------------------------------------------------- 합계·증감
put("total_r3", A_TOTAL + B_TOTAL + C_TOTAL)
r1_a = len(G2A_rows) + OUT["G2B_r1_E1E2_only"] + len(G2C_rows)
r1_b = OUT["RO2T1_r1"] + OUT["RO2T2_r1"] + 12 + 8 + 3
r1_c = OUT["O1_r1"] + 3  # G05 신규 3(+재사용 1은 분모 밖)
put("r1", {"a": r1_a, "b": r1_b, "c": r1_c, "total": r1_a + r1_b + r1_c})
put("delta", {
    "a": A_TOTAL - r1_a, "b": B_TOTAL - r1_b, "c": C_TOTAL - r1_c,
    "total": A_TOTAL + B_TOTAL + C_TOTAL - (r1_a + r1_b + r1_c),
    "a_explained": 30 + 8,
    "b_explained": -(15 + 5 + 2 + 2) + (1 + 2 + 3 + 2 + 1 + 1 + 1),
    "c_explained": 2 + 8 + (12 - 3) + 14,
})

# ---------------------------------------------------------------- 변이
REQ = {
    "a": ["MG1", "MG2", "MG3", "MG4", "MG6", "MG7"],
    "b": ["MC-1", "MC-2", "M3", "M4", "M5", "M6", "M7", "M8", "M10", "M11", "M15"],
    "c": ["R05b", "R05d", "MO-1", "MO-2", "MO-3", "MO-4", "MO-5", "MO-7", "MO-8", "MG10", "MG11"],
}
REC = {"b": [f"M{i}" for i in range(17, 25)], "c": ["MO-12", "MLT-1"]}
OPT = {"a": ["MG5", "MG8", "MG9"], "b": ["M6b"], "c": ["MO-6", "MO-9", "R05x", "MLT-3"]}
OBS1 = ["M1", "M2", "M9"]
R1_REQ = (["MG1", "MG2", "MG3", "MG4", "MG6", "MG7", "R05b", "R05d",
           "MO-1", "MO-2", "MO-3", "MO-4", "MO-5", "MO-7", "MO-8",
           "MC-1", "MC-2", "M1", "M2", "M3", "M8", "M10", "M11", "M15"])
R1_OPT = ["MG5", "MG8", "MO-6", "MO-9", "R05x", "MC-3", "M4", "M5", "M6", "M7",
          "M9", "M12", "M13", "M14", "M16"]
GD22 = R1_REQ + ["M4", "M5", "M6", "M7", "M9"]
gs_req = sum(REQ.values(), [])
assert len(set(gs_req)) == len(gs_req)
put("mut", {
    "required": {u: len(v) for u, v in REQ.items()} | {"total": len(gs_req)},
    "recommended": {u: len(v) for u, v in REC.items()} | {"total": sum(len(v) for v in REC.values())},
    "optional": {u: len(v) for u, v in OPT.items()} | {"total": sum(len(v) for v in OPT.values())},
    "obs1": len(OBS1),
    "r1_required": len(R1_REQ),
    "r1_optional": len(R1_OPT),
    "r1_all": len(R1_REQ) + len(R1_OPT),
    "gd22": len(set(GD22)),
    "gd22_minus_obs1_plus_mg10_11": len((set(GD22) - set(OBS1)) | {"MG10", "MG11"}),
    "gd22_set_eq_gs_req_plus_obs1": set(GD22) | {"MG10", "MG11"} == set(gs_req) | set(OBS1),
    "lhs_29_plus_2": len(set(GD22)) + 2,
    "rhs_28_plus_3": len(gs_req) + len(OBS1),
    "r1_optional_absent_in_r3": sorted(set(R1_OPT) - set(gs_req) - set(OPT["a"] + OPT["b"] + OPT["c"]) - set(OBS1)),
    "all_if_recommended_adopted": len(gs_req) + sum(len(v) for v in REC.values()),
})

if "--compare" not in sys.argv:
    json.dump(OUT, sys.stdout, ensure_ascii=False, indent=1, default=str)
    print()
    sys.exit(0)

# ---------------------------------------------------------------- 마지막 대조(작성자 결과는 여기서만 읽음)
with open("work/case-ids-r3.json", encoding="utf-8") as fh:
    J = json.load(fh)
mine_counts = {
    "a": {"G2A": OUT["G2A"], "G2B": OUT["G2B"], "G2C": OUT["G2C"], "G2S": OUT["G2S"]},
    "b": {"T1": OUT["T1"], "T2": OUT["T2"], "L": OUT["L"], "C16P": OUT["C16P"], "C16W": OUT["C16W"]},
    "c": {"O1": OUT["O1"], "LT": OUT["LT"], "G05": OUT["G05"], "S1": OUT["S1"]},
}
cmp = {"counts_equal": J["counts"] == mine_counts,
       "totals_equal": J["totals"] == {"a": A_TOTAL, "b": B_TOTAL, "c": C_TOTAL},
       "total_equal": J["total"] == OUT["total_r3"],
       "alternatives": J["alternatives"], "reused_existing": J["reused_existing"]}
all_ids = [i for u in J["ids"].values() for fam in u.values() for i in fam]
cmp["ids_total"] = len(all_ids)
cmp["ids_unique"] = len(set(all_ids))
cmp["ids_len_eq_counts"] = all(len(J["ids"][u][f]) == J["counts"][u][f] for u in J["ids"] for f in J["ids"][u])

# G2A 사건열 집합 대조
pre = "GSP01A-G2A-"
j_g2a = {tuple(i[len(pre):].split("-", 3)) for i in J["ids"]["a"]["G2A"]}
m_g2a = {(k, f, I, ".".join(s)) for (k, f, I, s) in G2A_rows}
cmp["G2A_set_equal"] = j_g2a == m_g2a

# G2S seed 사건열이 X1~X4를 지키는지, 의미 공백(같은 선택 재선택)이 있는지
g2s = {}
for i in J["ids"]["a"]["G2S"]:
    _, _, kind, f, I, seed, seq = i.split("-", 6)
    s = tuple(seq.split("."))
    g2s[f"{kind}-{f}-{I}-{seed}"] = {"len": len(s), "X1_X4_valid": g2a_valid(s, I),
                                     "X5_valid": g2a_valid_x5(s, I), "same_sel_gap": g2a_sem_trace(s, I)}
cmp["G2S"] = g2s

# T1 하위 가족·D 대조
t1j = {}
for i in J["ids"]["b"]["T1"]:
    body = i[len("GSP01B-T1-"):]
    sub = "R6-XO" if body.startswith("R6-XO") else body.split("-")[0]
    t1j[sub] = t1j.get(sub, 0) + 1
cmp["T1_by_sub_equal"] = t1j == OUT["T1_by_sub"]
cmp["T1_R6XO_id"] = [i for i in J["ids"]["b"]["T1"] if "XO" in i]
j_t1 = set()
for i in J["ids"]["b"]["T1"]:
    body = i[len("GSP01B-T1-"):]
    if body.startswith("R6-XO"):
        continue
    r, x, d = body.split("-")
    j_t1.add((r, x, d))
cmp["T1_tuple_set_equal_excl_XO"] = j_t1 == {r for r in T1_rows if r[0] != "R6-XO"}
cmp["T1_DN_by_ids"] = len([t for t in j_t1 if t[2] == "N"])
t2j = {}
for i in J["ids"]["b"]["T2"]:
    q = i.split("-")[1]
    t2j[q] = t2j.get(q, 0) + 1
cmp["T2_by_sub_equal"] = t2j == OUT["T2_by_sub"]
cmp["O1_set_equal"] = {tuple(i.split("-")[2:]) for i in J["ids"]["c"]["O1"]} == set(O1_rows)
json.dump(cmp, sys.stdout, ensure_ascii=False, indent=1, default=str)
print()
