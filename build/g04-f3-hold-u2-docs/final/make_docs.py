"""Assemble LF candidates from BASE; incomplete review never gets a placeholder."""
from pathlib import Path
import argparse
import hashlib
import json
import re
import subprocess

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"
HEADER = "| \ubc30\uc815 | \uc138\uc158 | \ud604\uc7ac \uc4f0\uae30 | \uad50\uc721 \ud6c4 \uccab \uc791\uc5c5 \uacc4\ud68d | \uc0c1\ud0dc |\n| --- | --- | --- | --- | --- |\n"
REVIEW1 = "build/g04-f3-hold-u2-product-review/report.md"
REVIEW1_SHA = "4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e"
RECHECK = "build/g04-f3-hold-u2-product-review/recheck-r4.md"
HISTORY = [
    ("R1", REVIEW1, REVIEW1_SHA),
    ("R2", "build/g04-f3-hold-u2-product-review/recheck-r2.md", "ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821"),
    ("R3", "build/g04-f3-hold-u2-product-review/recheck-r3.md", "8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a"),
]
DOCS = [
    "docs/implementation/g04-management-commit-boundary.md",
    "docs/testing/g04-unfinished-session-cases.md",
    "docs/reviews/g04-f3-hold-review.md",
    "docs/collaboration/assignments.md",
]


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(name, obj):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def blob(path):
    raw = subprocess.check_output(["git", "cat-file", "blob", BASE + ":" + path], cwd=REPO)
    assert b"\r" not in raw and raw.endswith(b"\n")
    return raw


def row(text, key):
    found = [line for line in text.splitlines(keepends=True) if line.startswith("| " + key + " |")]
    assert len(found) == 1, key
    return found[0]


def lf_fragment(name):
    data = (HERE / name).read_bytes()
    assert b"\r" not in data and data.endswith(b"\n"), name
    return data


def reject_build_links(raw):
    text = raw.decode("utf-8")
    text = re.sub(r"(?ms)^(```|~~~)[^\n]*\n.*?^\1[^\n]*(?:\n|$)", "", text)
    text = re.sub(r"(`+)(?:(?!\1).)*?\1", "", text, flags=re.S)
    targets = (re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)", text)
               + re.findall(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)", text))
    assert not any("build/" in target.replace("\\", "/") for target in targets), "report build links need an upstream format correction; preserve original"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--recheck", type=str)
    parser.add_argument("--recheck-sha", type=str)
    parser.add_argument("--recheck-verdict", choices=["RECHECKED_ACCEPTABLE"])
    args = parser.parse_args()
    assert bool(args.recheck) == bool(args.recheck_sha) == bool(args.recheck_verdict)
    assert args.recheck and args.recheck_sha == "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49"
    pins = json.loads((HERE / "inputs.json").read_bytes())
    assert pins["base"] == BASE
    for path, pin in pins["inputs"].items():
        data = (HERE / pin["snapshot"]).read_bytes()
        assert len(data) == pin["bytes"] and sha(data) == pin["raw_sha256"], path
    for path, pin in pins["runtime"].items():
        data = (REPO / pin["source"]).read_bytes()
        assert len(data) == pin["bytes"] and sha(data) == pin["raw_sha256"], path
    candidate = HERE / "candidate"
    candidate.mkdir(exist_ok=True)
    assert not (candidate / Path(DOCS[2]).name).exists(), "preserve prior complete assembly before another generation"
    proof = dict(base=BASE, required_documents=DOCS, documents={}, runtime=pins["runtime"], recheck=None, raw_review_count_required=4)
    for _, path, digest in HISTORY:
        raw = (HERE / pins["inputs"][path]["snapshot"]).read_bytes()
        assert sha(raw) == digest and b"\r" not in raw
        reject_build_links(raw)
    recheck = None
    if args.recheck:
        assert Path(args.recheck).as_posix() == RECHECK
        assert re.fullmatch(r"[0-9a-f]{64}", args.recheck_sha)
        raw = (REPO / args.recheck).read_bytes()
        assert sha(raw) == args.recheck_sha and b"\r" not in raw
        assert args.recheck_verdict in raw.decode("utf-8").splitlines()[0]
        reject_build_links(raw)
        recheck = dict(path=args.recheck, bytes=len(raw), raw_sha256=sha(raw), verdict=args.recheck_verdict)
        snapshot = HERE / "snapshots" / RECHECK
        assert not snapshot.exists() or snapshot.read_bytes() == raw
        snapshot.parent.mkdir(parents=True, exist_ok=True)
        snapshot.write_bytes(raw)
        proof["recheck"] = recheck
    # Final fragments already contain the verified R4 state; no stale-state addendum.
    path = DOCS[0]
    assert subprocess.check_output(["git", "ls-tree", "--name-only", BASE, "--", path], cwd=REPO) == b""
    data = lf_fragment("boundary-u2.md")
    (candidate / Path(path).name).write_bytes(data)
    proof["documents"][path] = dict(candidate=Path(path).name, fragment="boundary-u2.md", raw_sha256=sha(data), proof="new document", recheck_addendum=False)
    path = DOCS[1]
    base = blob(path)
    data = base + b"\n" + lf_fragment("cases-u2.md")
    (candidate / Path(path).name).write_bytes(data)
    proof["documents"][path] = dict(candidate=Path(path).name, fragment="cases-u2.md", base_bytes=len(base), base_raw_sha256=sha(base), raw_sha256=sha(data), proof="BASE+append only", recheck_addendum=False)
    path = DOCS[2]
    if recheck:
        assert subprocess.check_output(["git", "ls-tree", "--name-only", BASE, "--", path], cwd=REPO) == b""
        preface = lf_fragment("review-preface.md")
        binding = ("\n게시 재확인: `" + recheck["path"] + "` / raw SHA256 `" + recheck["raw_sha256"] + "` / 첫 상태 " + recheck["verdict"] + ".\n\n").encode()
        data = preface + binding
        originals = []
        for label, source, digest in HISTORY + [("R4", RECHECK, recheck["raw_sha256"])]:
            snapshot = (HERE / "snapshots" / RECHECK) if source == RECHECK else (HERE / pins["inputs"][source]["snapshot"])
            raw = snapshot.read_bytes()
            assert sha(raw) == digest and b"\r" not in raw
            reject_build_links(raw)
            data += ("\n\n## Product review " + label + " - verbatim\n\n").encode("ascii")
            originals.append(dict(label=label, source=source, bytes=len(raw), offset=len(data), raw_sha256=digest))
            data += raw
        (candidate / Path(path).name).write_bytes(data)
        proof["documents"][path] = dict(candidate=Path(path).name, raw_sha256=sha(data), proof="new preface+four raw review originals", originals=originals)
    path = DOCS[3]
    base = blob(path).decode("utf-8")
    assert base.count(HEADER) == 1
    rows = lf_fragment("rows.txt").decode("utf-8")
    ids = [line.split("|")[1].strip() for line in rows.splitlines()]
    assert len(ids) == len(set(ids)) == 11
    assert all(len(line.split("|")) == 7 for line in rows.splitlines())
    assert all("| " + key + " |" not in base for key in ids)
    updates = json.loads((HERE / "status-updates.json").read_bytes())
    assert set(updates) == {"G09a-D27-PUBLISH", "G04-F3-HOLD-U1-U2-PROGRESS", "G04-F3-HOLD"}
    assert "RECHECKED_ACCEPTABLE_OPEN0" in row(rows, "G04-F3-HOLD-U2-PRODUCT-REVIEW")
    assert "FINAL_PRODUCT_CANDIDATE_ROOT_INTAKEN" in row(rows, "G04-F3-HOLD-U2-IMPLEMENTATION")
    assert "DOC_REVIEW_EXACT_TREE_QA_PUBLISH_PENDING" in row(rows, "G04-F3-HOLD-U2-PUBLISH")
    transitions = {}
    result = base
    for key, status in updates.items():
        before = row(base, key)
        cells = before.rstrip("\n").split("|")
        assert len(cells) == 7 and "|" not in status and "\n" not in status
        cells[5] = " " + status + " "
        after = "|".join(cells) + "\n"
        result = result.replace(before, after, 1)
        transitions[key] = dict(before=before, after=after)
    result = result.replace(HEADER, HEADER + rows, 1)
    inverse = result.replace(HEADER + rows, HEADER, 1)
    for change in transitions.values():
        inverse = inverse.replace(change["after"], change["before"], 1)
    assert inverse == base
    assert len(result.splitlines()) == len(base.splitlines()) + 11
    assert "OPEN_S2" in row(result, "G04-F3-HOLD")
    data = result.encode("utf-8")
    (candidate / "assignments.md").write_bytes(data)
    proof["documents"][path] = dict(candidate="assignments.md", raw_sha256=sha(data), proof="BASE+11 rows+3 status cells", added_rows=11, added_row_ids=ids, inserted_rows=rows, replaced_rows=0, updated_status_cells=3, transitions=transitions, inverse_recovers_BASE=True)
    proof["status"] = "FOUR_DOCS_ASSEMBLED_PENDING_REVIEW_QA" if recheck else "WAITING_RECHECK_R4_RAW_THREE_DOCS_ONLY"
    if recheck and recheck["verdict"] == "CHANGES_REQUESTED":
        proof["status"] = "FOUR_DOCS_ASSEMBLED_PRODUCT_CHANGES_REQUESTED_NO_PUBLICATION"
    proof["exact_unit_files"] = sorted(list(pins["runtime"]) + DOCS)
    assert len(proof["exact_unit_files"]) == 19
    proof["product_intake"] = json.loads((HERE / "root-final-intake.json").read_bytes())
    assert proof["product_intake"]["product_candidate_accepted"] is True
    assert proof["product_intake"]["recheck_r4_raw_sha256"] == recheck["raw_sha256"]
    save("docs-proof.json", proof)
    print(proof["status"] + "; no review placeholder; candidate docs=" + str(len(proof["documents"])))


if __name__ == "__main__":
    main()
