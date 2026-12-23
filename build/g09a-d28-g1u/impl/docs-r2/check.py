"""Mechanical boundary check for the D28 append fragments (stdlib only).

Run: python -I -B check.py   (writes check.json next to this file)

Reads git blobs with read-only `git cat-file` / `git ls-tree`; never touches
the work tree except to read the CRLF working copy for the rule-4 contrast.
"""

import hashlib
import json
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
UNIT = HERE.parents[1]  # build/g09a-d28-g1u
REPO = HERE.parents[3]  # D:/project/Recoryn
BASE = "4d7b297"
PRIOR = "fb6c500"
CASES = "docs/testing/g09-migration-backup-cases.md"
GAP = "docs/implementation/v1-gap-plan.md"
AM0_SHA = "571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb"
SEAL_SHA = "dc052c3052a70b40ddce0a964d18efe37d53923088c2b7ac69c02b97ddf22607"
D27_PARENT, D27 = "0c3bcaf", "cf1e561"


def git(*args: str) -> bytes:
    return subprocess.run(
        ["git", "-C", str(REPO), *args], check=True, capture_output=True
    ).stdout


def blob_id(rev: str, path: str) -> str:
    out = git("ls-tree", rev, "--", path).decode().split()
    return out[2]


def blob(rev: str, path: str) -> bytes:
    return git("cat-file", "blob", f"{rev}:{path}")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def text_facts(b: bytes) -> dict:
    return {
        "bytes": len(b),
        "sha256": sha(b),
        "cr": b.count(b"\r"),
        "bom": b.startswith(b"\xef\xbb\xbf"),
        "ends_lf": b.endswith(b"\n"),
        "ends_double_lf": b.endswith(b"\n\n"),
    }


def main() -> None:
    checks: dict = {}
    ok = True

    def record(name: str, passed: bool, detail=None) -> None:
        nonlocal ok
        checks[name] = {"pass": bool(passed), "detail": detail}
        ok = ok and bool(passed)

    am0 = (UNIT / "r3" / "am0.md").read_bytes()
    seal_raw = (UNIT / "am0-seal.json").read_bytes()
    seal = json.loads(seal_raw)
    record("am0_sealed_sha256", sha(am0) == AM0_SHA, sha(am0))
    record("am0_bytes_7904", len(am0) == 7904 == seal["bytes"], len(am0))
    record("seal_record_sha256", sha(seal_raw) == SEAL_SHA, sha(seal_raw))
    record("seal_record_names_am0", seal["raw_sha256"] == AM0_SHA, seal["raw_sha256"])

    # Base blobs: identical between fb6c500 and 4d7b297.
    ids = {
        p: {PRIOR: blob_id(PRIOR, p), BASE: blob_id(BASE, p)} for p in (CASES, GAP)
    }
    record(
        "base_blob_same_fb6c500_4d7b297",
        all(v[PRIOR] == v[BASE] for v in ids.values()),
        ids,
    )

    # Separator precedent: D27 appended "\n## G09a D27" to an LF blob ending in one LF.
    prec = {}
    for p, title in ((CASES, b"\n## G09a D27"), (GAP, b"\n## G09a D27")):
        old, new = blob(D27_PARENT, p), blob(D27, p)
        prec[p] = new.startswith(old) and new[len(old):].startswith(title) and old.endswith(b"\n") and not old.endswith(b"\n\n")
    record("d27_separator_precedent", all(prec.values()), prec)

    frag_cases = (HERE / "g09-cases-d28.md").read_bytes()
    frag_gap = (HERE / "v1-gap-plan-d28.md").read_bytes()
    result_docs = {}
    for label, path, frag in (("cases", CASES, frag_cases), ("gap", GAP, frag_gap)):
        base = blob(BASE, path)
        doc = base + frag
        result_docs[label] = {
            "path": path,
            "base_blob": ids[path][BASE],
            "base": text_facts(base),
            "fragment": text_facts(frag),
            "assembled": text_facts(doc),
        }
        record(f"{label}_base_single_trailing_lf", base.endswith(b"\n") and not base.endswith(b"\n\n"))
        record(f"{label}_fragment_starts_separator", frag.startswith(b"\n## G09a D28: "))
        for kind in ("fragment", "assembled"):
            f = result_docs[label][kind]
            record(f"{label}_{kind}_cr0_bom0_endlf", f["cr"] == 0 and not f["bom"] and f["ends_lf"] and not f["ends_double_lf"], f)
        heads = [ln for ln in frag.split(b"\n") if ln.startswith(b"## ") or ln.startswith(b"# ")]
        record(f"{label}_fragment_one_h2_no_h1", len(heads) == 1 and heads[0].startswith(b"## G09a D28: "), [h.decode() for h in heads])
        text = frag.decode("utf-8")
        record(f"{label}_no_placeholder", "<!--" not in text and "TBD" not in text)
        record(f"{label}_base_has_no_d28", base.count(b"D28-AM0") == 0 and base.count(b"G1U_TYPED8") == 0 and base.count(b"## G09a D28") == 0)
        if label == "gap":
            record("gap_fragment_has_no_am0", am0 not in frag)

    # Boundary rules on the assembled cases LF blob.
    doc = blob(BASE, CASES) + frag_cases
    n = doc.count(am0)
    pos = doc.find(am0)
    end = pos + len(am0)
    record("rule1_am0_exactly_once", n == 1, n)
    record("rule2_preceded_by_lflf", pos >= 2 and doc[pos - 2:pos] == b"\n\n", repr(doc[max(pos - 2, 0):pos]))
    after = doc[end:end + 4]
    record("rule3_followed_by_lf_h3_or_eof", end == len(doc) or after == b"\n###", repr(after))
    wt = (REPO / CASES).read_bytes()
    record(
        "rule4_lf_blob_not_crlf_worktree",
        doc.count(b"\r") == 0,
        {"worktree_cr": wt.count(b"\r"), "worktree_lf_normalized_equals_base_blob": wt.replace(b"\r\n", b"\n") == blob(BASE, CASES)},
    )

    # AM0 is the first subsection: heading + one intro paragraph + blank line, then AM0.
    h_end = frag_cases.index(b"\n", 1) + 1
    between = frag_cases[h_end:frag_cases.find(am0)]
    record("am0_first_subsection", b"\n###" not in frag_cases[: frag_cases.find(am0)] and am0.startswith(b"### D28-AM0"))
    record("intro_single_paragraph", between.startswith(b"\n") and between.endswith(b"\n\n") and b"\n\n" not in between[1:-2] and len(between.strip()) > 0, len(between))
    tail = frag_cases[frag_cases.find(am0) + len(am0):]
    record("tail_subsections_start_lf_h3", tail.startswith(b"\n### "), [ln.decode() for ln in tail.split(b"\n") if ln.startswith(b"### ")])

    # Wording lint outside the sealed bytes (R2-03/R2-05; build paths allowed in evidence).
    outside = (frag_cases.replace(am0, b"") + frag_gap).decode("utf-8")
    record("no_C_colon_line_refs", re.search(r"C:\d", outside) is None)
    record("no_bare_T_or_GR_symbol", re.search(r"(?<![A-Za-z0-9_])(GR|T)(?![A-Za-z0-9_])", outside) is None)
    record("no_out_of_scope_counts", "N24/P0" not in outside and "173" not in outside)

    report = {"base": BASE, "pass": ok, "checks": checks, "documents": result_docs,
              "files": {p.name: {"bytes": p.stat().st_size, "sha256": sha(p.read_bytes())}
                        for p in sorted(HERE.glob("*")) if p.is_file() and p.name != "check.json"}}
    (HERE / "check.json").write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    print("PASS" if ok else "FAIL", sum(c["pass"] for c in checks.values()), "/", len(checks))
    for k, v in checks.items():
        if not v["pass"]:
            print("  FAIL", k, v["detail"])
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
