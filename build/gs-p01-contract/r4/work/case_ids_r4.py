"""GS-P01 r2 case IDs per unit (a/b/c) with declared denominators. Arithmetic only, no product import."""
import itertools
import json
import random
import sys
from pathlib import Path

ids: dict[str, dict[str, list[str]]] = {"a": {}, "b": {}, "c": {}}

# ---------------- unit a: GS-P01a consent panel status (privacy.py) ----------------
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


ids["a"]["G2A"] = [f"GSP01A-G2A-{k}-{f}-{i}-{'.'.join(q)}" for k in ("stt", "summary") for f in ("F1", "F2")
                   for i, s in (("N0", "N"), ("A1", "A")) for q in seqs(2, s)]
CX = {
    "E1": ["sA", "sB", "sN-same", "P-origin", "T", "cfg", "refresh"],   # start N0, CONSENT_REQUIRED (sync)
    "E2": ["sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"],   # start A1, SETTLEMENT_CONFIRMATION_REQUIRED (worker)
    "E3": ["sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"],   # start A1, VAULT_WRITE_FAILED (key save, native lane)
}
ids["a"]["G2B"] = [f"GSP01A-G2B-{e}-{o}-{k}-{c}" for e in ("E1", "E2", "E3") for o in ("ERCR", "ECR")
                   for k in ("stt", "summary") for c in CX[e] + (["D"] if k == "summary" else [])]
ids["a"]["G2C"] = [f"GSP01A-G2C-{s}-{k}" for s in ("locked", "unavailable", "deletedS", "deletedL", "tmpjournal")
                   for k in ("stt", "summary")]
# GD-06 condition: fixed-seed longer sequences (L=8) checked by the same abstract model.
g2s = []
for k in ("stt", "summary"):
    for seed in (101, 202, 303, 404):
        rng = random.Random(seed)
        start = "N" if seed % 2 else "A"
        fact = "F1" if seed < 300 else "F2"
        while True:
            q = tuple(rng.choice(SIGMA) for _ in range(8))
            if valid(q, start):
                break
        g2s.append(f"GSP01A-G2S-{k}-{fact}-{'N0' if start == 'N' else 'A1'}-s{seed}-{'.'.join(q)}")
ids["a"]["G2S"] = g2s
alt_G2A_L3 = 2 * 2 * sum(len(seqs(3, s)) for s in ("N", "A"))

# ---------------- unit b: GS-P01b safe reads ----------------
T1 = {
    # R1 (_update_controls) and R1c rows moved to GS-P01-OBS1-FIX (OBS1-SEVERITY-R1, S1)
    "R2": (["X1", "X2", "X3", "X6", "X7"], ["N", "A", "E"]),
    "R3": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R4": (["X1", "X2", "X5", "X7"], ["N"]),
    "R5": (["X1", "X2", "X3", "X4", "X6", "X7"], ["N"]),
    "R6": (["X1", "X2", "X5", "X7"], ["N", "A"]),
    "R7": (["X1", "X2", "X3", "X4", "X6", "X7"], ["A", "P", "E"]),
    "R8": (["X1", "X6", "X7"], ["N"]),
    "R9": (["X1", "X2", "X6", "X7"], ["A", "P"]),
}
t1 = [f"GSP01B-T1-{r}-{x}-{d}" for r, (xs, ds) in T1.items() for x in xs for d in ds]
t1 += [f"GSP01B-T1-R10-{x}-{cb}" for x in ("X1", "X2", "X3") for cb in ("recover", "finalize")]
t1 += ["GSP01B-T1-R6-XO-A"]  # out-of-safe-set exception from ai_bridge.tick: alerts/indicator already updated (tick order)
ids["b"]["T1"] = t1
ids["b"]["T2"] = (
    [f"GSP01B-Q1-{d}" for d in ("N", "A", "E")]
    + [f"GSP01B-Q2-{d}" for d in ("N", "A", "E")]
    + [f"GSP01B-Q3-{d}" for d in ("N", "E")]
    + [f"GSP01B-Q4-resB-resC-{v}" for v in ("late-ok", "late-fail")]
    + [f"GSP01B-Q4S-directory-only-{v}" for v in ("late-ok", "late-fail")]  # eval F7: sync-rendered C, then late async B; inspection_error is the same sync branch
    + [f"GSP01B-Q7-{q}" for q in ("inventory", "pending")]
    + [f"GSP01B-Q8-{x}" for x in ("track-health-detail", "review-details-recover", "review-details-finalize")]
    + [f"GSP01B-QG-{g}" for g in ("closing-requested", "destroyed")]
    + ["GSP01B-Q1S-same-selection-failure", "GSP01B-Q9-stop-while-selection-read-pending"]
)
ids["b"]["L"] = [f"GSP01B-L{n:02d}" for n in range(1, 14)]
ids["b"]["C16P"] = [f"GSP01B-C16P-sf{int(s)}-ack{int(a)}-fail{int(x)}" for s, a, x in itertools.product((False, True), repeat=3)]
ids["b"]["C16W"] = ["GSP01B-C16W-after-pause", "GSP01B-C16W-next-tick", "GSP01B-C16W-after-resume"]

# ---------------- unit c: GS-P01c warning slot ----------------
A = ["A0", "A1", "A2", "A3"]
F = ["F1", "F2", "F3", "F4"]
o1 = [f"GSP01C-O1-K4-{a}-{f}" for a in A for f in F]
o1 += [f"GSP01C-O1-K1-{a}-{f}" for a in A for f in ("F1", "F3", "F4")]
o1 += [f"GSP01C-O1-K1-{a}-F2" for a in ("A0", "A1")]          # eval F5
o1 += [f"GSP01C-O1-K3-{a}-F2" for a in ("A0", "A1", "A2")]
o1 += [f"GSP01C-O1-K2-{a}-F2" for a in ("A0", "A1")]
ids["c"]["O1"] = o1
ids["c"]["LT"] = ["GSP01C-LT-01-fail-then-next-op-running", "GSP01C-LT-02-fail-then-silent-success", "GSP01C-LT-03-fail-then-result-success",
                   "GSP01C-LT-04-fail-then-fail", "GSP01C-LT-05-result-survives-ticks", "GSP01C-LT-06-sync-refusal-replaces",
                   "GSP01C-LT-07-power-chain", "GSP01C-LT-08-out-of-scope-untouched"]
ids["c"]["G05"] = [f"GSP01C-G05-{a}-{r}" for a in ("A0", "A1") for r in ("DONE", "PENDING-ROW", "PENDING-NOROW", "NOTFOUND")]
ids["c"]["G05"] += [f"GSP01C-G05-{a}-RT-{r}" for a in ("A0", "A1") for r in ("DONE", "FAIL")]  # GD-10a retry results
ids["c"]["S1"] = [f"GSP01C-S1-{p}-{a}" for p in ("DEVICES", "STARTED", "REFUSAL", "REFUSAL-SYNC", "RECOVERED", "FINALIZED", "EXPORTED")
                  for a in ("A0", "A1")] + ["GSP01C-S1-STARTED-A2"]  # R3PB-01: STARTED is a direct write (GD-11a b), outside the single helper

declared = {
    "a": {"G2A": 168, "G2B": 90, "G2C": 10, "G2S": 8},
    "b": {"T1": 75, "T2": 21, "L": 13, "C16P": 8, "C16W": 3},
    "c": {"O1": 35, "LT": 8, "G05": 12, "S1": 15},
}
counts = {u: {k: len(v) for k, v in fam.items()} for u, fam in ids.items()}
assert counts == declared, (counts, declared)
flat = [i for fam in ids.values() for v in fam.values() for i in v]
assert len(flat) == len(set(flat)), "duplicate case id"
totals = {u: sum(c.values()) for u, c in counts.items()}
out = dict(counts=counts, totals=totals, total=sum(totals.values()),
           reused_existing={"c": ["G05-FIX2-0000 (A0 x NOT_FOUND warning text, regression)"]},
           alternatives=dict(G2A_L3_X1_X4=alt_G2A_L3), ids=ids)
Path(sys.argv[1]).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
print(json.dumps({k: out[k] for k in ("counts", "totals", "total", "alternatives")}, ensure_ascii=False))
