"""GS-P01a case IDs (276) — unit a block copied verbatim from contract r4 work/case_ids_r4.py.

Arithmetic only, no product import. Asserts equality with the contract r4 enumeration.
"""
import itertools
import json
import random
import sys
from pathlib import Path

ids: dict[str, dict[str, list[str]]] = {"a": {}}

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


DECLARED = {"G2A": 168, "G2B": 90, "G2C": 10, "G2S": 8}
assert {k: len(v) for k, v in ids["a"].items()} == DECLARED
flat = [i for v in ids["a"].values() for i in v]
assert len(flat) == len(set(flat)) == 276
contract = json.loads(Path("D:/project/Recoryn/build/gs-p01-contract/r4/work/case-ids-r4.json").read_text(encoding="utf-8"))["ids"]["a"]
assert contract == ids["a"], "differs from contract r4"
out = Path(sys.argv[1])
out.write_bytes((json.dumps({"counts": DECLARED, "total": 276, "ids": ids["a"]}, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
print(json.dumps({"counts": DECLARED, "total": 276}))
