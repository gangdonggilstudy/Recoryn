"""Read-only evidence/document validation; no product imports or test runs."""
from pathlib import Path
import ast
from collections import Counter
import json
import posixpath
import re
import subprocess
import runpy
from urllib.parse import unquote
import xml.etree.ElementTree as ET

_builder = runpy.run_path(str(Path(__file__).with_name("make_docs.py")))
BASE, DOCS, HEADER, HERE, REPO, REVIEW1, REVIEW1_SHA, RECHECK, blob, row, save, sha = (
    _builder[name] for name in (
        "BASE", "DOCS", "HEADER", "HERE", "REPO", "REVIEW1", "REVIEW1_SHA", "RECHECK",
        "blob", "row", "save", "sha",
    )
)


def links(text):
    text = re.sub(r"(?ms)^(```|~~~)[^\n]*\n.*?^\1[^\n]*(?:\n|$)", "", text)
    text = re.sub(r"(`+)(?:(?!\1).)*?\1", "", text, flags=re.S)
    return (re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)", text)
            + re.findall(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)", text))


def check_links(candidates, runtime):
    paths = set(subprocess.check_output(["git", "ls-tree", "-r", "--name-only", BASE], cwd=REPO).decode().splitlines())
    paths |= set(candidates) | set(runtime)
    checked = []
    for path, data in candidates.items():
        for raw in links(data.decode("utf-8")):
            target = raw.strip()
            target = target[1:target.index(">")] if target.startswith("<") else target.split()[0]
            if re.match(r"^(?:https?|mailto):", target) or target.startswith("#"):
                continue
            assert not re.match(r"^[a-zA-Z][\w+.-]*:", target), (path, target)
            target = unquote(target.split("#", 1)[0].split("?", 1)[0]).replace("\\", "/")
            if not target:
                continue
            resolved = posixpath.normpath(posixpath.join(posixpath.dirname(path), target))
            assert not resolved.startswith("../") and not target.startswith("/"), (path, target)
            assert not resolved.startswith("build/"), ("build evidence must be inline code", path, target)
            assert resolved in paths or any(p.startswith(resolved.rstrip("/") + "/") for p in paths), (path, target, resolved)
            checked.append([path, target, resolved])
    return checked


def xml_counts(path):
    keys = set()
    bad = set()
    counts = dict(tests=0, failure=0, error=0, skipped=0)
    for _, element in ET.iterparse(path, events=("end",)):
        if element.tag != "testcase":
            continue
        key = (element.get("classname"), element.get("name"))
        assert key not in keys, (path, key)
        keys.add(key)
        counts["tests"] += 1
        for kind in ["failure", "error", "skipped"]:
            count = len(element.findall(kind))
            counts[kind] += count
            if count:
                bad.add(key)
        element.clear()
    return counts, keys, bad


def ddl_literals(raw):
    return Counter(node.value for node in ast.walk(ast.parse(raw.decode("utf-8")))
                   if isinstance(node, ast.Constant) and isinstance(node.value, str)
                   and re.search(r"\bCREATE\s+(?:UNIQUE\s+)?(?:TABLE|INDEX|TRIGGER|VIEW)\b", node.value, re.I))


def main():
    inputs = json.loads((HERE / "inputs.json").read_bytes())
    proof = json.loads((HERE / "docs-proof.json").read_bytes())
    assert proof["base"] == inputs["base"] == BASE
    for path, pin in inputs["inputs"].items():
        raw = (HERE / pin["snapshot"]).read_bytes()
        assert len(raw) == pin["bytes"] and sha(raw) == pin["raw_sha256"], path
    assert len(proof["exact_unit_files"]) == len(set(proof["exact_unit_files"])) == 19
    assert len(inputs["runtime"]) == 15
    candidates = {}
    for path, info in proof["documents"].items():
        raw = (HERE / "candidate" / info["candidate"]).read_bytes()
        assert sha(raw) == info["raw_sha256"] and b"\r" not in raw and raw.endswith(b"\n")
        if path == DOCS[1]:
            assert raw == blob(path) + b"\n" + (HERE / info["fragment"]).read_bytes()
        elif path == DOCS[0]:
            assert raw == (HERE / info["fragment"]).read_bytes()
        elif path == DOCS[2]:
            assert len(info["originals"]) == 4
            assert [p["label"] for p in info["originals"]] == ["R1", "R2", "R3", "R4"]
            for original in info["originals"]:
                source = (HERE / "snapshots" / RECHECK) if original["source"] == RECHECK else (HERE / inputs["inputs"][original["source"]]["snapshot"])
                data = source.read_bytes()
                assert len(data) == original["bytes"] and sha(data) == original["raw_sha256"]
                assert raw[original["offset"]:original["offset"] + original["bytes"]] == data
        else:
            text = raw.decode("utf-8")
            inverse = text.replace(HEADER + info["inserted_rows"], HEADER, 1)
            for key, change in info["transitions"].items():
                before = change["before"].rstrip("\n").split("|")
                after = change["after"].rstrip("\n").split("|")
                assert [i for i, (a, b) in enumerate(zip(before, after)) if a != b] == [5], key
                inverse = inverse.replace(change["after"], change["before"], 1)
            assert inverse.encode() == blob(path)
            assert info["added_rows"] == 11 and info["updated_status_cells"] == 3 and info["replaced_rows"] == 0
            assert "OPEN_S2" in row(text, "G04-F3-HOLD")
            assert "PENDING_USER_P1_HOLD" in row(text, "UD-INSPECTOR-01")
        candidates[path] = raw
    assert len(candidates) == (4 if proof["recheck"] else 3)
    if not proof["recheck"]:
        assert not (HERE / "candidate" / Path(DOCS[2]).name).exists()
    preserved = json.loads((HERE / "phase1-preserved.json").read_bytes())
    for path, digest in preserved.items():
        assert sha((HERE.parent / path).read_bytes()) == digest, path
    r2_preserved = json.loads((HERE / "r2-preserved.json").read_bytes())
    for path, digest in r2_preserved.items():
        assert sha((HERE.parent / "r2" / path).read_bytes()) == digest, path
    # Eight unrelated ledger rows remain byte-identical to the accepted phase-1 fragment.
    old_rows = (HERE.parent / "rows.txt").read_text(encoding="utf-8")
    new_rows = (HERE / "rows.txt").read_text(encoding="utf-8")
    for line in old_rows.splitlines(keepends=True):
        key = line.split("|")[1].strip()
        if key not in {"G04-F3-HOLD-U2-IMPLEMENTATION", "G04-F3-HOLD-U2-PRODUCT-REVIEW", "G04-F3-HOLD-U2-PUBLISH"}:
            assert row(new_rows, key) == line, key
    link_checks = check_links(candidates, inputs["runtime"])
    ddl = {}
    for path, info in inputs["runtime"].items():
        raw = (REPO / info["source"]).read_bytes()
        assert sha(raw) == info["raw_sha256"] and b"\r" not in raw
        if not path.startswith("src/"):
            continue
        current = ddl_literals(raw)
        if path.endswith("/_library_db.py"):
            assert not current
        else:
            assert current == ddl_literals(blob(path)), path
        ddl[path] = dict(literal_strings=sum(current.values()), source_raw_sha256=sha(raw))
    writer = REPO / "build/g04-f3-hold-u2-implementation/fix-r5"
    xmls = {}
    node_sets = {}
    failures = []
    for name in ["lf-new89-r1", "crlf-new89-r1", "crlf-regression2338-r1", "crlf-integration4-repeat1"]:
        xml = writer / name / "results.xml"
        counts, nodes, bad = xml_counts(xml)
        expected = 89 if "new89" in name else (2338 if "2338" in name else 288)
        assert counts == dict(tests=expected, failure=36 if expected == 2338 else 0, error=0, skipped=0), name
        node_sets[name] = nodes
        if expected == 2338:
            failures.append(bad)
        xmls[name] = dict(counts=counts, raw_sha256=sha(xml.read_bytes()))
    assert node_sets["lf-new89-r1"] == node_sets["crlf-new89-r1"]
    assert len(failures) == 1 and len(failures[0]) == 36
    assert len(node_sets["lf-new89-r1"] & node_sets["crlf-regression2338-r1"]) == 56
    assert len(node_sets["lf-new89-r1"] | node_sets["crlf-regression2338-r1"]) == 2371
    final = json.loads((HERE / inputs["inputs"]["build/g04-f3-hold-u2-implementation/final.json"]["snapshot"]).read_bytes())
    assert final["unit"] == "G04-F3-HOLD-U2-FIX-R5" and final["candidate_root"] == "fix-r5/candidate"
    for name, info in xmls.items():
        assert info["raw_sha256"] == final["actual_runs"][name]["XML"]["raw_sha256"]
    assert final["actual_runs"]["crlf-regression2338-r1"]["different_BASE_sites"] == []
    policies = json.loads((HERE / inputs["inputs"]["build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json"]["snapshot"]).read_bytes())
    assert len(policies["sites"]) == 16 and len({p["method"] for p in policies["sites"]}) == 9
    assert Counter(p["policy"] for p in policies["sites"]) == {"none": 11, "best_effort": 5}
    review_audit = json.loads((HERE / inputs["inputs"]["build/g04-f3-hold-u2-product-review/recheck-r4-evidence/result-audit.json"]["snapshot"]).read_bytes())
    for name in ["lf89", "crlf89"]:
        item = review_audit["runs"][name]
        assert (item["collected"], item["PASS"], item["FAIL"], item["ERROR"], item["SKIP"]) == (89, 89, 0, 0, 0)
    initial = review_audit["runs"]["independent10"]
    assert (initial["PASS"], initial["FAIL"], initial["HARNESS_INVALID"], initial["product_failures"]) == (9, 1, 1, 0)
    assert review_audit["runs"]["frame-harness-fix"]["PASS"] == 1
    for name in ["M01", "M02", "M03", "M04"]:
        item = review_audit["runs"][name]
        assert (item["collected"], item["PASS"], item["FAIL"], item["ERROR"], item["SKIP"]) == (2, 1, 1, 0, 0)
    assert review_audit["original_probe_byte_equal"] is True
    message = (HERE / "message.txt").read_bytes()
    assert message.startswith(b"fix: ") and b"\r" not in message and message.endswith(b"\n")
    assert max(map(len, message.decode("ascii").splitlines())) <= 72
    assert not re.search(rb"co-authored|signed-off|generated with|claude\.com", message, re.I)
    trailers = subprocess.check_output(["git", "interpret-trailers", "--parse"], input=message, cwd=REPO)
    assert trailers == b""
    for name in ["boundary-u2.md", "cases-u2.md", "review-preface.md", "rows.txt", "status-updates.json"]:
        assert not re.search("[\u3040-\u30ff\u4e00-\u9fff]", (HERE / name).read_text(encoding="utf-8")), name
    files19 = {}
    for path, info in inputs["runtime"].items():
        files19[path] = dict(source=info["source"], bytes=info["bytes"], raw_sha256=info["raw_sha256"], lf_sha256=info["raw_sha256"], role="runtime" if path.startswith("src/") else "test")
    for path, data in candidates.items():
        source = HERE / "candidate" / proof["documents"][path]["candidate"]
        files19[path] = dict(source=source.relative_to(REPO).as_posix(), bytes=len(data), raw_sha256=sha(data), lf_sha256=sha(data), role="document")
    assert len(files19) == len(candidates) + 15 == 19
    assert Counter(x["role"] for x in files19.values()) == {"runtime": 7, "test": 8, "document": 4}
    assert proof["recheck"]["verdict"] == "RECHECKED_ACCEPTABLE"
    assert proof["recheck"]["raw_sha256"] == "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49"
    save("validation.json", dict(status="STATIC_DOCUMENT_CHECK_PASS", assembly_status=proof["status"], assembled_documents=len(candidates), missing_documents=[], phase1_outputs_preserved=len(preserved), r2_files_preserved=len(r2_preserved), unrelated_ledger_fragment_rows_unchanged=8, explicit_policy_functions=9, explicit_policy_sites=16, raw_review_originals=4, R4_mutants_killed=4, R4_initial_harness_invalid=1, R4_corrected_frame_pass=1, links_checked=len(link_checks), broken_links=0, link_checks=link_checks, ddl_byte_literal_comparison=ddl, recorded_author_xml=xmls, selection_overlap=56, unique_union=2371, message_max_width=max(map(len, message.decode().splitlines())), trailer_parse_bytes=len(trailers), products_imported=False, tests_rerun=False, QA_executed=False))
    save("manifest.json", dict(base=BASE, status=proof["status"], exact_unit_files=proof["exact_unit_files"], files19=files19, runtime=inputs["runtime"], documents=proof["documents"], required_documents=DOCS, recheck=proof["recheck"], product_intake=proof["product_intake"], validation="validation.json", author="p9", reviewer="p8", final_authority="root", HOLD="OPEN_S2", inspector="UD-INSPECTOR-01 PENDING_USER / P1 HOLD", final_publish_approval=False))
    # Snapshot source evidence is listed in inputs.json; this list covers authored outputs.
    files = sorted(p for p in HERE.rglob("*") if p.is_file() and "snapshots" not in p.relative_to(HERE).parts and p.name != "sha256.txt")
    (HERE / "sha256.txt").write_text("".join(sha(p.read_bytes()) + "  " + p.relative_to(HERE).as_posix() + "\n" for p in files), encoding="utf-8", newline="\n")
    print("PASS: docs=" + str(len(candidates)) + "; +11 rows / status3; recorded new89 PASS / regression36 FAIL retained; links=" + str(len(link_checks)) + "; trailer0; no product execution")


if __name__ == "__main__":
    main()
