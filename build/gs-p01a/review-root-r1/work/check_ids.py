"""Reviewer ID check: junit IDs (candidate run) vs contract r4 case-ids-r4.json unit a, plus an
independent re-enumeration from the contract a.3/a.4 text rules (not the author's script)."""
import hashlib, itertools, json, random, re
import xml.etree.ElementTree as ET
from pathlib import Path

RV = Path("D:/project/Recoryn/build/gs-p01a/review-root-r1")
contract = json.loads(Path("D:/project/Recoryn/build/gs-p01-contract/r4/work/case-ids-r4.json").read_text(encoding="utf-8"))
ca = contract["ids"]["a"]
c_flat = [i for fam in ca.values() for i in fam]
names = [c.get("name") for c in ET.parse(RV / "runs/cand-lf/junit.xml").getroot().iter("testcase")]
j_ids = [re.search(r"\[(.*)\]$", n).group(1) for n in names if "[" in n]

# independent enumeration from contract text: Sigma, X1..X4, axes, seeds
S = ["sA", "sB", "sN", "P", "T", "R"]
def ok(q, start):
    for i, e in enumerate(q):
        p = q[i - 1] if i else None
        if i == 0 and e == "R": return False
        if p == e and e in ("R", "P", "sA", "sB", "sN"): return False
        if i == 0 and e == "s" + start: return False
    return True
g2a = [f"GSP01A-G2A-{k}-{f}-{s}-{a}.{b}" for k in ("stt", "summary") for f in ("F1", "F2") for s, st in (("N0", "N"), ("A1", "A")) for a, b in itertools.product(S, S) if ok((a, b), st)]
cx = {"E1": ["sA", "sB", "sN-same", "P-origin", "T", "cfg", "refresh"], "E2": ["sB", "sN", "sA-same", "P-origin", "T", "cfg", "refresh"]}
cx["E3"] = cx["E2"]
g2b = [f"GSP01A-G2B-{e}-{o}-{k}-{c}" for e in ("E1", "E2", "E3") for o in ("ERCR", "ECR") for k in ("stt", "summary") for c in cx[e] + (["D"] if k == "summary" else [])]
g2c = [f"GSP01A-G2C-{v}-{k}" for v in ("locked", "unavailable", "deletedS", "deletedL", "tmpjournal") for k in ("stt", "summary")]
listed = ["s101-T.sB.T.sN.P.sA.R.T", "s202-sB.P.R.T.R.T.sB.P", "s303-sA.sB.R.sB.sA.T.T.sN", "s404-T.sB.T.P.sA.T.sB.R"]
g2s = []
for k in ("stt", "summary"):
    for seed in (101, 202, 303, 404):
        rng = random.Random(seed); start = "N" if seed % 2 else "A"
        while True:
            q = tuple(rng.choice(S) for _ in range(8))
            if ok(q, start): break
        g2s.append(f"GSP01A-G2S-{k}-{'F1' if seed < 300 else 'F2'}-{'N0' if start == 'N' else 'A1'}-s{seed}-{'.'.join(q)}")
mine = g2a + g2b + g2c + g2s
res = {
    "contract_counts": {k: len(v) for k, v in ca.items()},
    "junit_param_ids": len(j_ids),
    "junit_unique": len(set(j_ids)),
    "junit_eq_contract_set": set(j_ids) == set(c_flat),
    "mine_counts": {"G2A": len(g2a), "G2B": len(g2b), "G2C": len(g2c), "G2S": len(g2s)},
    "mine_eq_contract_set": set(mine) == set(c_flat),
    "mine_eq_contract_order": mine == c_flat,
    "g2s_match_listed": [x.split("-", 5)[-1] if False else x for x in g2s][:4],
    "g2s_listed_ok": all(any(x.endswith(l.split("-", 1)[1]) and f"-{l.split('-',1)[0]}-" in x for x in g2s) for l in listed),
    "pin_on_contract_order": hashlib.sha256("\n".join(c_flat).encode()).hexdigest(),
    "pin_on_mine_order": hashlib.sha256("\n".join(mine).encode()).hexdigest(),
    "id_format_each_matches_one": all(sum(bool(re.fullmatch(p, i)) for p in (
        r"GSP01A-G2A-(stt|summary)-F[12]-(N0|A1)-(sA|sB|sN|P|T)\.(sA|sB|sN|P|T|R)",
        r"GSP01A-G2B-E[123]-(ERCR|ECR)-(stt|summary)-(sA|sB|sN|sN-same|sA-same|P-origin|T|cfg|refresh|D)",
        r"GSP01A-G2C-(locked|unavailable|deletedS|deletedL|tmpjournal)-(stt|summary)",
        r"GSP01A-G2S-(stt|summary)-F[12]-(N0|A1)-s(101|202|303|404)(-|\.)?((sA|sB|sN|P|T|R)\.?){8}")) == 1 for i in c_flat),
}
(RV / "evidence/ids-check.json").write_text(json.dumps(res, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
