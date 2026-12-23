"""Independent recount of G02B event-sequence denominators (arithmetic only)."""
import itertools, json
SIGMA = ["sA", "sB", "sN", "P", "T", "R"]
def sel_of(e): return {"sA": "A", "sB": "B", "sN": "N"}.get(e)
def valid(seq, start, x5):
    sel, pend = start, False
    prev = None
    for i, e in enumerate(seq):
        if i == 0 and e == "R": return False                      # X1
        if prev == "R" and e == "R": return False                 # X2
        if prev == "P" and e == "P": return False                 # X3
        if sel_of(e):
            if prev == e: return False                            # X4a consecutive same sX
            if i == 0 and sel_of(e) == start: return False        # X4b start selection re-selected first
        if x5 and prev == "P" and not sel_of(e): return False     # X5
        prev = e
    return True
out = {}
for L in (2, 3, 4):
    row = {}
    for x5 in (False, True):
        per = {s: sum(valid(q, s, x5) for q in itertools.product(SIGMA, repeat=L)) for s in ("N", "A")}
        row["X1-X5" if x5 else "X1-X4"] = per
    out[L] = row
print(json.dumps(out))
