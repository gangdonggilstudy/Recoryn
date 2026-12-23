"""Enumerate GS-P01 draft case IDs per family and check the declared denominators.

Arithmetic only (no product import, no test run). Recommended options of the draft:
G02B L=2 X1-X4 + error lifetime + view states, R2-O1 reduced 33, R2-O2 O2 (T1+T2),
G05R-07 3 new + 1 reused, G01BR-16(c) 8 pure + 3 window, G01BR-12 L1-L12.
"""
import itertools
import json
import sys
from pathlib import Path

ids: dict[str, list[str]] = {}

# --- G02B-A: event sequences (Tier A) -------------------------------------------------
SIGMA = ["sA", "sB", "sN", "P", "T", "R"]


def sel_of(e):
    return {"sA": "A", "sB": "B", "sN": "N"}.get(e)


def valid(seq, start):
    prev = None
    for i, e in enumerate(seq):
        if i == 0 and e == "R":
            return False  # X1
        if prev == "R" and e == "R":
            return False  # X2
        if prev == "P" and e == "P":
            return False  # X3
        if sel_of(e):
            if prev == e:
                return False  # X4 consecutive same selection
            if i == 0 and sel_of(e) == start:
                return False  # X4 start selection re-selected first
        prev = e
    return True


def seqs(L, start):
    return [q for q in itertools.product(SIGMA, repeat=L) if valid(q, start)]


ids["G2A"] = [
    f"GSP01-G2A-{k}-{f}-{i}-{'.'.join(q)}"
    for k in ("stt", "summary")
    for f in ("F1", "F2")
    for i, start in (("N0", "N"), ("A1", "A"))
    for q in seqs(2, start)
]
alt_L3 = 2 * 2 * sum(len(seqs(3, s)) for s in ("N", "A"))

# --- G02B-B: error lifetime (Tier B) ------------------------------------------------------
CX = {
    "E1": ["sA", "sB", "sN-same", "P-origin", "T", "cfg", "refresh"],  # start N0
    "E2": ["sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"],  # start A1
}
ids["G2B"] = [
    f"GSP01-G2B-{e}-{o}-{k}-{c}"
    for e in ("E1", "E2")
    for o in ("ERCR", "ECR")
    for k in ("stt", "summary")
    for c in CX[e] + (["D"] if k == "summary" else [])
]

# --- G02B-C: view state categories (Tier C) -----------------------------------------------
ids["G2C"] = [
    f"GSP01-G2C-{s}-{k}"
    for s in ("locked", "unavailable", "deletedS", "deletedL", "tmpjournal")
    for k in ("stt", "summary")
]

# --- G05R-07 --------------------------------------------------------------------------------
ids["G05"] = ["GSP01-G05-A1-NOTFOUND", "GSP01-G05-A1-NOROW", "GSP01-G05-A0-NOROW"]
reused = {"G05": ["G05-FIX2-0000 (A0 x NOT_FOUND)"]}

# --- R2-O1 reduced 33 -------------------------------------------------------------------------
A = ["A0", "A1", "A2", "A3"]
F = ["F1", "F2", "F3", "F4"]
o1 = [f"GSP01-O1-K4-{a}-{f}" for a in A for f in F]
o1 += [f"GSP01-O1-K1-{a}-{f}" for a in A for f in ("F1", "F3", "F4")]
o1 += [f"GSP01-O1-K3-{a}-F2" for a in ("A0", "A1", "A2")]
o1 += [f"GSP01-O1-K2-{a}-F2" for a in ("A0", "A1")]
ids["O1"] = o1
alt_O1_full = len(A) * len(F) * 4

# --- G01BR-16(c) ------------------------------------------------------------------------------
ids["C16P"] = [
    f"GSP01-C16P-sf{int(s)}-ack{int(a)}-fail{int(x)}"
    for s, a, x in itertools.product((False, True), repeat=3)
]
ids["C16W"] = ["GSP01-C16W-after-pause", "GSP01-C16W-next-tick", "GSP01-C16W-after-resume"]

# --- R2-O2 T1 single read failure isolation -----------------------------------------------
T1 = {
    "R1": (["X1", "X2", "X3", "X6", "X7"], ["A", "P", "E"]),
    "R2": (["X1", "X2", "X3", "X6", "X7"], ["N", "A", "E"]),
    "R3": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R4": (["X1", "X2", "X5", "X7"], ["N"]),
    "R5": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R6": (["X1", "X2", "X5", "X7"], ["N", "A"]),
    "R7": (["X1", "X2", "X3", "X4", "X6", "X7"], ["A", "P", "E"]),
    "R8": (["X1", "X6", "X7"], ["N"]),
    "R9": (["X1", "X2", "X6", "X7"], ["A", "P"]),
}
t1 = [f"GSP01-RO2-T1-{r}-{x}-{d}" for r, (xs, ds) in T1.items() for x in xs for d in ds]
t1 += [f"GSP01-RO2-T1-R1c-X1-{site}" for site in ("op460", "ok469", "fail479", "render737", "pending1185")]
t1 += [f"GSP01-RO2-T1-R10-{x}-{cb}" for x in ("X1", "X2", "X3") for cb in ("recover", "finalize")]
ids["RO2T1"] = t1
ids["RO2T2"] = (
    [f"GSP01-RO2-Q1-{d}" for d in ("N", "A", "E")]
    + [f"GSP01-RO2-Q2-{d}" for d in ("N", "A", "E")]
    + [f"GSP01-RO2-Q3-{d}" for d in ("N", "E")]
    + [f"GSP01-RO2-Q4-{v}" for v in ("late-ok", "late-fail")]
    + [f"GSP01-RO2-Q5-{d}" for d in ("A", "P")]
    + [f"GSP01-RO2-Q6-{a}" for a in ("stop", "close")]
    + [f"GSP01-RO2-Q7-{q}" for q in ("inventory", "pending")]
)

# --- G01BR-12 -----------------------------------------------------------------------------------
ids["L12"] = [f"GSP01-L12-L{n:02d}" for n in range(1, 13)]

declared = {"G2A": 168, "G2B": 60, "G2C": 10, "G05": 3, "O1": 33, "C16P": 8, "C16W": 3,
            "RO2T1": 94, "RO2T2": 16, "L12": 12}
counts = {k: len(v) for k, v in ids.items()}
flat = [i for v in ids.values() for i in v]
assert counts == declared, (counts, declared)
assert len(flat) == len(set(flat)), "duplicate case id"
out = dict(
    counts=counts,
    total_new=len(flat),
    reused_existing=reused,
    alternatives=dict(G2A_L3_X1_X4=alt_L3, O1_full=alt_O1_full,
                      G02B_alt_total=alt_L3 + 60 + 10, RO2_O1_variant=94 + 14),
    ids=ids,
)
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({k: out[k] for k in ("counts", "total_new", "alternatives")}))
