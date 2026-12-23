"""Reviewer analysis of run summaries: family counts, BASE-FAIL vs candidate PASS, mutant kills, audit."""
import collections, json, re
import xml.etree.ElementTree as ET
from pathlib import Path

RV = Path("D:/project/Recoryn/build/gs-p01a/review-root-r1")
RUNS = RV / "runs"


def cases(label, n=None):
    p = RUNS / label / ("junit.xml" if n is None else f"junit-{n}.xml")
    out = {}
    for c in ET.parse(p).getroot().iter("testcase"):
        o = "passed"
        msg = ""
        for ch in c:
            if ch.tag in ("failure", "error"):
                o, msg = ch.tag, (ch.get("message") or "")[:160]
            elif ch.tag == "skipped":
                o = "skipped"
        out[c.get("classname").split(".")[-1] + "::" + c.get("name")] = (o, msg)
    return out


def fam(name):
    m = re.search(r"\[GSP01A-(G2[ABCS])-", name)
    return m.group(1) if m else ("IDS" if "case_ids" in name else "other")


report = {}
for label in ("base-lf", "base-crlf", "cand-lf", "cand-crlf"):
    cs = cases(label)
    s = json.loads((RUNS / label / "summary.json").read_text(encoding="utf-8"))
    report[label] = {
        "n": len(cs),
        "outcomes": dict(collections.Counter(o for o, _ in cs.values())),
        "fail_by_family": dict(collections.Counter(fam(k) for k, (o, _) in cs.items() if o != "passed")),
        "pass_by_family": dict(collections.Counter(fam(k) for k, (o, _) in cs.items() if o == "passed")),
        "audit": s["runs"][0]["audit"],
        "py_with_crlf": s["tree"]["py_with_crlf"],
        "sha256": s["tree"]["sha256"],
        "wall_s": s["runs"][0]["wall_s"],
    }
bl, bc, cl, cc = (cases(x) for x in ("base-lf", "base-crlf", "cand-lf", "cand-crlf"))
report["base_fail_set_equal_lf_crlf"] = {k for k, v in bl.items() if v[0] != "passed"} == {k for k, v in bc.items() if v[0] != "passed"}
report["base_fail_all_pass_in_cand"] = all(cl[k][0] == "passed" and cc[k][0] == "passed" for k, v in bl.items() if v[0] != "passed")
gd23 = [k for k in bl if re.search(r"G2B-E[23]-ECR-(stt-T|summary-T|summary-D)\]", k)]
report["gd23_rows"] = {k: (bl[k][0], cl[k][0]) for k in gd23}
# base PASS rows of G2B classified by cx
bpass = [k for k, v in bl.items() if v[0] == "passed" and fam(k) == "G2B"]
report["base_pass_g2b_by_cx"] = dict(collections.Counter(re.search(r"-(?:stt|summary)-([\w-]+)\]", k).group(1) + ("/ECR" if "-ECR-" in k else "/ERCR") for k in bpass))

muts = {}
for d in sorted(RUNS.glob("mut-RM-*")):
    if not (d / "junit.xml").exists():
        continue
    cs = cases(d.name)
    failed = {k: v for k, v in cs.items() if v[0] != "passed"}
    msgs = collections.Counter(re.sub(r"\s+", " ", v[1])[:70] for v in failed.values())
    muts[d.name] = {
        "n": len(cs),
        "failed": len(failed),
        "by_family": dict(collections.Counter(fam(k) for k in failed)),
        "by_test": dict(collections.Counter(k.split("::")[1].split("[")[0] for k in failed)),
        "top_messages": msgs.most_common(4),
        "ids": sorted(failed)[:80],
    }
report["mutants"] = muts
rep = {}
for label in ("rep10-cand", "rep10-RM-2"):
    s = json.loads((RUNS / label / "summary.json").read_text(encoding="utf-8"))
    rep[label] = [{"n": r["n"], "outcomes": r["outcomes"], "failed": r["failed"]} for r in s["runs"]]
    per = [cases(label, r["n"]) for r in s["runs"]]
    rep[label + "_stable"] = all(p == per[0] or {k: v[0] for k, v in p.items()} == {k: v[0] for k, v in per[0].items()} for p in per)
report["repeat"] = rep
(RV / "evidence" / "analysis.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in report.items() if k not in ("mutants", "repeat")}, ensure_ascii=False, indent=1))
for k, v in muts.items():
    print(k, v["failed"], v["by_family"], v["by_test"], v["top_messages"][:2])
print({k: v for k, v in rep.items() if k.endswith("_stable")})
