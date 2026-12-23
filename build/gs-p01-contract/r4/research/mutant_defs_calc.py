"""GS-P01 r4 research: case ID format per family and detection-row pattern counts.

Reads build/gs-p01-contract/r3/work/case-ids-r3.json only. No product import, no test run.
Usage: python -I mutant_defs_calc.py <case-ids-r3.json>
"""
import hashlib
import json
import re
import sys
from pathlib import Path

raw = Path(sys.argv[1]).read_bytes()
print("sha256", hashlib.sha256(raw).hexdigest())
data = json.loads(raw.decode("utf-8"))
ids = data["ids"]
every = [i for fam in ids.values() for v in fam.values() for i in v]
assert len(every) == len(set(every)) == data["total"] == 465

EV = r"(?:sA|sB|sN|P|T|R)"
FORMATS = {
    ("a", "G2A"): [r"^GSP01A-G2A-(?P<kind>stt|summary)-(?P<fact>F1|F2)-(?P<start>N0|A1)-(?P<e1>" + EV + r")\.(?P<e2>" + EV + r")$"],
    ("a", "G2B"): [r"^GSP01A-G2B-(?P<err>E1|E2|E3)-(?P<order>ERCR|ECR)-(?P<kind>stt|summary)-(?P<cx>sA|sB|sN|sN-same|sA-same|P-origin|T|cfg|refresh|D)$"],
    ("a", "G2C"): [r"^GSP01A-G2C-(?P<view>locked|unavailable|deletedS|deletedL|tmpjournal)-(?P<kind>stt|summary)$"],
    ("a", "G2S"): [r"^GSP01A-G2S-(?P<kind>stt|summary)-(?P<fact>F1|F2)-(?P<start>N0|A1)-s(?P<seed>101|202|303|404)-(?P<seq>" + EV + r"(?:\." + EV + r"){7})$"],
    ("b", "T1"): [
        r"^GSP01B-T1-(?P<read>R[2-9])-(?P<exc>X[1-7])-(?P<rec>[NAPE])$",
        r"^GSP01B-T1-(?P<read>R10)-(?P<exc>X[1-3])-(?P<cb>recover|finalize)$",
        r"^GSP01B-T1-(?P<read>R6)-(?P<exc>XO)-(?P<rec>A)$",
    ],
    ("b", "T2"): [
        r"^GSP01B-(?P<row>Q1|Q2|Q3)-(?P<rec>[NAE])$",
        r"^GSP01B-(?P<row>Q4)-resB-resC-(?P<late>late-ok|late-fail)$",
        r"^GSP01B-(?P<row>Q4S)-directory-only-(?P<late>late-ok|late-fail)$",
        r"^GSP01B-(?P<row>Q7)-(?P<coalesce>inventory|pending)$",
        r"^GSP01B-(?P<row>Q8)-(?P<detail>track-health-detail|review-details-recover|review-details-finalize)$",
        r"^GSP01B-(?P<row>QG)-(?P<guard>closing-requested|destroyed)$",
        r"^GSP01B-(?P<row>Q1S)-same-selection-failure$",
        r"^GSP01B-(?P<row>Q9)-stop-while-selection-read-pending$",
    ],
    ("b", "L"): [r"^GSP01B-L(?P<n>0[1-9]|1[0-3])$"],
    ("b", "C16P"): [r"^GSP01B-C16P-sf(?P<sf>[01])-ack(?P<ack>[01])-fail(?P<fail>[01])$"],
    ("b", "C16W"): [r"^GSP01B-C16W-(?P<when>after-pause|next-tick|after-resume)$"],
    ("c", "O1"): [r"^GSP01C-O1-(?P<K>K[1-4])-(?P<A>A[0-3])-(?P<F>F[1-4])$"],
    ("c", "LT"): [r"^GSP01C-LT-(?P<n>0[1-8])-(?P<slug>[a-z-]+)$"],
    ("c", "G05"): [
        r"^GSP01C-G05-(?P<A>A[01])-(?P<res>DONE|PENDING-ROW|PENDING-NOROW|NOTFOUND)$",
        r"^GSP01C-G05-(?P<A>A[01])-RT-(?P<rt>DONE|FAIL)$",
    ],
    ("c", "S1"): [r"^GSP01C-S1-(?P<path>DEVICES|STARTED|REFUSAL|REFUSAL-SYNC|RECOVERED|FINALIZED|EXPORTED)-(?P<A>A[01])$"],
}

print("\n# family formats")
for (unit, fam), pats in FORMATS.items():
    rows = ids[unit][fam]
    axes: dict[str, set] = {}
    per_pat = [0] * len(pats)
    for i in rows:
        hits = [k for k, p in enumerate(pats) if re.match(p, i)]
        assert len(hits) == 1, (fam, i, hits)
        per_pat[hits[0]] += 1
        for g, v in re.match(pats[hits[0]], i).groupdict().items():
            axes.setdefault(g, set()).add(v)
    print(f"{unit} {fam} n={len(rows)} per_pattern={per_pat} first={rows[0]} last={rows[-1]}")
    for g, vs in axes.items():
        print(f"   {g}: {sorted(vs) if len(vs) <= 12 else str(len(vs)) + ' values'}")
    if fam in ("G2S", "T2", "LT", "C16W"):
        for i in rows:
            print("   *", i)

# G2B context events per error (closed set check)
cx = {}
for i in ids["a"]["G2B"]:
    m = re.match(FORMATS[("a", "G2B")][0], i)
    cx.setdefault((m["err"], m["kind"]), []).append(m["cx"])
print("\n# G2B Cx per (err, kind), order ERCR shown")
for k, v in cx.items():
    print("  ", k, v[: len(v) // 2])

# Detection-row patterns cited in mutant-defs.md (regex over r3 IDs). Every pattern must match >= 1 ID.
DET = {
    # unit a mandatory
    "MG1": [r"^GSP01A-G2A-.*-(N0|A1)-s[ABN]\."],
    "MG2": [r"^GSP01A-G2A-.*-(N0|A1)-(P\.|.*\.P$)"],
    "MG3": [r"^GSP01A-G2B-E[123]-(ERCR|ECR)-(stt|summary)-(sA|sB|sN)$"],
    "MG4": [r"^GSP01A-G2A-.*-(N0|A1)-(T\.|.*\.T$)"],
    "MG6": [r"^GSP01A-G2B-.*-(sN-same|sA-same|P-origin)$"],
    "MG7": [r"^GSP01A-G2A-.*-(N0|A1)-(T\.|.*\.T$)", r"^GSP01A-G2B-.*-T$"],
    # unit a optional
    "MG5": [r"^GSP01A-G2B-.*-P-origin$"],
    "MG8": [r"^GSP01A-G2A-.*-(N0|A1)-s[ABN]\.", r"^GSP01A-G2C-(locked|tmpjournal)-"],
    "MG9": [r"^GSP01A-G2B-E[23]-ECR-(stt-T|summary-T|summary-D)$"],
    # unit b mandatory
    "MC-1": [r"^GSP01B-C16P-sf0-ack0-fail0$", r"^GSP01B-C16W-(after-pause|next-tick)$"],
    "MC-2": [r"^GSP01B-C16P-"],
    "M3": [r"^GSP01B-T1-R[235]-X", r"^GSP01B-Q1-", r"^GSP01B-Q1S-"],
    "M4": [r"^GSP01B-T1-R4-", r"^GSP01B-Q1-"],
    "M5": [r"^GSP01B-T1-R[789]-X7-"],
    "M6": [r"^GSP01B-T1-R6-X[0-9]-"],
    "M7": [r"^GSP01B-T1-R7-", r"^GSP01B-L11$"],
    "M8": [r"^GSP01B-Q4-", r"^GSP01B-Q4S-", r"^GSP01B-Q8-review-details-"],
    "M10": [r"^GSP01B-T1-R[235]-X"],
    "M11": [r"^GSP01B-L(05|06|11)$"],
    "M15": [r"^GSP01B-L(08|09)$"],
    # unit b optional / recommended
    "M6b": [r"^GSP01B-T1-R6-XO-A$"],
    "MC-3": [r"^GSP01B-C16W-after-pause$"],
    "M12": [r"^GSP01B-L04$"],
    "M13": [r"^GSP01B-L(03|04)$"],
    "M14": [r"^GSP01B-L(0[2-9]|1[01]|13)$"],
    "M16": [r"^GSP01B-L08$"],
    "M17": [r"^GSP01B-L13$"],
    "M18": [r"^GSP01B-L12$"],
    "M19": [r"^GSP01B-L(06|11)$"],
    "M20": [r"^GSP01B-QG-"],
    "M21": [r"^GSP01B-Q8-track-health-detail$"],
    "M22": [r"^GSP01B-Q8-review-details-(recover|finalize)$"],
    "M23": [r"^GSP01B-Q9-"],
    "M24": [r"^GSP01B-Q1-", r"^GSP01B-Q4-"],
    # unit c mandatory
    "R05b": [r"^GSP01C-G05-A[01]-PENDING-NOROW$"],
    "R05d": [r"^GSP01C-G05-A[01]-NOTFOUND$"],
    "MO-1(doc O1 A1/A2)": [r"^GSP01C-O1-K[1-4]-A[12]-"],
    "MO-1(K1 excluded)": [r"^GSP01C-O1-K[234]-A[12]-"],
    "MO-2": [r"^GSP01C-O1-", r"^GSP01C-G05-", r"^GSP01C-S1-"],
    "MO-3": [r"^GSP01C-O1-K[1-4]-A[01]-"],
    "MO-4": [r"^GSP01C-O1-K4-A3-", r"^GSP01C-O1-K1-A3-"],
    "MO-5": [r"^GSP01C-O1-K1-A[0-3]-F[134]$"],
    "MO-7": [r"^GSP01C-O1-K1-A[0-3]-F[34]$"],
    "MO-8": [r"^GSP01C-O1-K1-A[0-3]-F1$"],
    "MG10": [r"^GSP01C-G05-A1-"],
    "MG11": [r"^GSP01C-S1-EXPORTED-A[01]$"],
    # unit c optional / recommended
    "MO-6": [r"^GSP01C-O1-K2-"],
    "R05x": [r"^GSP01C-G05-A[01]-PENDING-NOROW$"],
    "MO-12": [r"^GSP01C-O1-K1-A[01]-F2$"],
    "MLT-1": [r"^GSP01C-LT-02-"],
}
print("\n# detection pattern counts (r3 IDs)")
for name, pats in DET.items():
    per = [sum(1 for i in every if re.search(p, i)) for p in pats]
    union = sum(1 for i in every if any(re.search(p, i) for p in pats))
    assert all(n >= 1 for n in per), (name, per)
    print(f"{name}: per_pattern={per} union={union}")
print("\nOK all detection patterns match >=1 r3 ID")
