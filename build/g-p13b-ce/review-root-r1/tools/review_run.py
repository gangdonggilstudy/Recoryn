"""Root non-author review runner for G-P13b c-e / c-f (one test process per call).

python review_run.py --unit ce|cf --label NAME [--crlf] [--mutant ID] [--extra FILE] [--keep]

1. memory gate (free RAM >= 6 GB, commit free >= 2 GB) or stop;
2. ``git archive`` of the base commit (pyproject.toml, src, tests) with core.autocrlf
   false (LF) or true (CRLF, the CI checkout rule incl. ``-text`` paths), blob-verified
   against ``git ls-tree``;
3. the unit's candidate test file placed in tests/ui (CRLF in the CRLF tree);
4. optional exact-string mutant (count == 1) on the product file of the tree;
5. pytest on the candidate module only, cwd = tree, PYTHONPATH = tree/src + this tools
   dir, QT_QPA_PLATFORM=offscreen, TEMP/TMP and basetemp inside the review folder, the
   review guard plugin loaded (network/credential refusal, process record);
6. evidence (launch, blob check, mutant diff, junit, per-node outcome, guard record,
   repo status before/after) in evidence/<label>; the tree is deleted unless --keep.
"""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(r"D:\project\Recoryn")
BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
PY = REPO / ".venv" / "Scripts" / "python.exe"
TOOLS = Path(__file__).resolve().parent
CANDIDATE = {
    "ce": "tests/ui/test_g13b_real_modal_ui.py",
    "cf": "tests/ui/test_g13b_live_terms_ui.py",
}
NO_TEXT = {
    "tests/fixtures/g09_schema_v1.json",
    "tests/fixtures/g09_management_wire_literals_v1.json",
    "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
}


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict[str, float]:
    out = subprocess.run(
        [
            "powershell",
            "-NoProfile",
            "-Command",
            "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; "
            "$o.FreeVirtualMemory/1MB",
        ],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.split()
    return {"free_ram_gb": float(out[0]), "commit_free_gb": float(out[1])}


# ---- mutants (exact strings on BASE, count == 1) ------------------------------------
def _me2(text: str) -> str:
    start = "        accepted, _ = a11y.confirm(\n"
    end = "            fallback=self.confirm_preview,\n        )\n"
    assert text.count(start) == 1
    i = text.index(start)
    j = text.index(end, i) + len(end)
    lines = text[i:j].splitlines(keepends=True)
    assert len(lines) == 7 and lines[1].strip() == "self,", lines
    new = (
        "        answer = QMessageBox.question(\n"
        + "".join(lines[1:5])
        + "            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel,\n"
        + "            QMessageBox.StandardButton.Cancel,\n"
        + "        )\n"
        + "        accepted = answer != QMessageBox.StandardButton.No\n"
    )
    return text[:i] + new + text[j:]


def _insert_after(old: str, line: str):
    def apply(text: str) -> str:
        assert text.count(old) == 1, old
        head = old.split("\n", 1)[0] + "\n"
        return text.replace(old, head + line + old[len(head) :])

    return apply


def _replace(old: str, new: str):
    def apply(text: str) -> str:
        assert text.count(old) == 1, old
        return text.replace(old, new)

    return apply


MUTANTS = {
    "ME-2": ("src/recoryn/ui/models.py", _me2),
    "ME3": (
        "src/recoryn/ui/main.py",
        _insert_after(
            "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n"
            "        session_id = self.selected_session()\n",
            "        self.model_panel._confirm_token += 1\n",
        ),
    ),
    "ME4": (
        "src/recoryn/ui/models.py",
        _insert_after(
            "        self.confirm_button.setEnabled(False)\n"
            "        display = self.confirmations.display(snapshot)\n",
            "        self.attestationChanged.emit(None)\n",
        ),
    ),
    "MF-1": (
        "src/recoryn/ui/ai_bridge.py",
        _replace(
            "                key = local_result_key(digest, device)\n",
            "                key = local_result_key(digest + snapshot.terms_digest, device)\n",
        ),
    ),
    "MF-4": (
        "src/recoryn/app/ai.py",
        _replace(
            '            seen = set(old.get("checkpoint", {}).get("processed_chunk_ids", []))\n',
            "            seen = set()\n",
        ),
    ),
    "MF-5": (
        "src/recoryn/ui/ai_bridge.py",
        _replace(
            "                key = local_result_key(digest, device)\n",
            "                key = local_result_key(str(Path(model).absolute()), device)\n",
        ),
    ),
}


def repo_status() -> str:
    return subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain=v1", "--untracked-files=all"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit", choices=("ce", "cf"), required=True)
    parser.add_argument("--label", required=True)
    parser.add_argument("--crlf", action="store_true")
    parser.add_argument("--mutant", choices=sorted(MUTANTS))
    parser.add_argument("--extra", type=Path)
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--ci-warnings", action="store_true")
    parser.add_argument("--reverse", action="store_true")
    args = parser.parse_args()

    unit_dir = REPO / "build" / f"g-p13b-{args.unit}"
    review = unit_dir / "review-root-r1"
    evidence = review / "evidence" / args.label
    work = review / "work" / args.label
    if evidence.exists() or work.exists():
        raise SystemExit(f"label exists: {args.label}")
    evidence.mkdir(parents=True)
    record: dict = {"label": args.label, "unit": args.unit, "base": BASE, "crlf": args.crlf}
    record["started_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    gate = memory()
    record["memory_gate"] = gate
    if gate["free_ram_gb"] < 6 or gate["commit_free_gb"] < 2:
        record["stopped"] = "memory gate"
        (evidence / "record.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        print("STOP: memory gate", gate)
        return 3

    status_before = repo_status()
    candidate_src = unit_dir / "candidate" / CANDIDATE[args.unit]
    candidate_bytes = candidate_src.read_bytes()
    record["candidate_sha256_before"] = sha256(candidate_bytes)

    # 2. archive + blob verification
    tree = work / "tree"
    tree.mkdir(parents=True)
    paths = ["pyproject.toml", "src", "tests"]
    tar = subprocess.run(
        ["git", "-C", str(REPO), "-c", f"core.autocrlf={'true' if args.crlf else 'false'}",
         "archive", "--format=tar", BASE, *paths],
        capture_output=True,
        check=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
        archive.extractall(tree, filter="data")
    listing = subprocess.run(
        ["git", "-C", str(REPO), "ls-tree", "-r", BASE, "--", *paths],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.splitlines()
    expected = {}
    for line in listing:
        meta, name = line.split("\t", 1)
        expected[name] = meta.split()[2]
    exact = normalized = 0
    mismatch, crlf_files = [], 0
    for name, sha in expected.items():
        data = (tree / name).read_bytes()
        if b"\r\n" in data:
            crlf_files += 1
        if blob(data) == sha:
            exact += 1
        elif args.crlf and name not in NO_TEXT and blob(data.replace(b"\r\n", b"\n")) == sha:
            normalized += 1
        else:
            mismatch.append(name)
    on_disk = {
        p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file()
    }
    record["blob_check"] = {
        "files": len(expected),
        "exact": exact,
        "crlf_normalized": normalized,
        "mismatch": mismatch,
        "extra_on_disk": sorted(on_disk - set(expected)),
        "files_with_crlf": crlf_files,
    }
    assert not mismatch and on_disk == set(expected), record["blob_check"]

    # 3. candidate
    target = tree / CANDIDATE[args.unit]
    assert not target.exists()
    placed = candidate_bytes.replace(b"\r\n", b"\n")
    if args.crlf:
        placed = placed.replace(b"\n", b"\r\n")
    target.write_bytes(placed)
    record["candidate_placed_sha256"] = sha256(placed)
    record["candidate_lf_sha256"] = sha256(candidate_bytes.replace(b"\r\n", b"\n"))
    selection = [CANDIDATE[args.unit]]
    if args.extra is not None:
        extra_target = tree / "tests" / "ui" / args.extra.name
        assert not extra_target.exists()
        extra_bytes = args.extra.read_bytes()
        extra_target.write_bytes(extra_bytes)
        record["extra"] = {"name": args.extra.name, "sha256": sha256(extra_bytes)}
        selection.append("tests/ui/" + args.extra.name)

    # 4. mutant
    if args.mutant:
        relative, apply = MUTANTS[args.mutant]
        path = tree / relative
        before = path.read_text(encoding="utf-8")
        after = apply(before)
        assert after != before
        path.write_text(after, encoding="utf-8", newline="")
        import difflib

        diff = "".join(
            difflib.unified_diff(
                before.splitlines(keepends=True),
                after.splitlines(keepends=True),
                "a/" + relative,
                "b/" + relative,
                n=1,
            )
        )
        (evidence / "mutant.diff").write_text(diff, encoding="utf-8")
        record["mutant"] = {
            "id": args.mutant,
            "file": relative,
            "before_sha256": sha256(before.encode()),
            "after_sha256": sha256(after.encode()),
        }

    # 5. pytest
    temp = work / "temp"
    temp.mkdir()
    env = dict(os.environ)
    env.update(
        PYTHONPATH=os.pathsep.join([str(tree / "src"), str(TOOLS)]),
        QT_QPA_PLATFORM="offscreen",
        TEMP=str(temp),
        TMP=str(temp),
        PYTHONDONTWRITEBYTECODE="1",
        PIP_NO_INDEX="1",
        RCY_GUARD_OUT=str(evidence / "guard.json"),
    )
    env.pop("PYTEST_ADDOPTS", None)
    if args.reverse:
        collected = subprocess.run(
            [str(PY), "-m", "pytest", *selection, "--collect-only", "-q",
             "-p", "no:cacheprovider"],
            cwd=tree, env=env, capture_output=True, text=True, timeout=300,
        ).stdout.splitlines()
        nodes = [line for line in collected if "::" in line]
        record["collected_nodes"] = len(nodes)
        selection = list(reversed(nodes))
    flags = ["-W", "error::ResourceWarning"] if args.ci_warnings else []
    record["order"] = "reverse" if args.reverse else "file"
    command = [
        str(PY), "-m", "pytest", *selection, *flags,
        "-p", "rcy_review_guard", "-p", "no:cacheprovider",
        "--basetemp", str(work / "basetemp"),
        "--junitxml", str(evidence / "results.xml"),
        "-rA", "--tb=short", "-q",
    ]
    record["command"] = command
    record["env"] = {k: env[k] for k in ("PYTHONPATH", "QT_QPA_PLATFORM", "TEMP", "TMP")}
    started = time.monotonic()
    run = subprocess.run(
        command, cwd=tree, env=env, capture_output=True, timeout=600
    )
    record["wall_s"] = round(time.monotonic() - started, 2)
    record["returncode"] = run.returncode
    (evidence / "stdout.log").write_bytes(run.stdout)
    (evidence / "stderr.log").write_bytes(run.stderr)

    # 6. outcomes
    outcomes = {}
    root = ET.parse(evidence / "results.xml").getroot()
    for case in root.iter("testcase"):
        name = case.get("name")
        state, message = "passed", ""
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                state = tag
                message = (node.get("message") or "").splitlines()[0][:240] if node.get(
                    "message"
                ) else ""
                break
        outcomes[name] = {"state": state, "message": message, "time": case.get("time")}
    record["outcomes"] = outcomes
    record["counts"] = {
        s: sum(1 for o in outcomes.values() if o["state"] == s)
        for s in ("passed", "failure", "error", "skipped")
    }
    record["guard"] = json.loads((evidence / "guard.json").read_text(encoding="utf-8"))
    record["candidate_sha256_after"] = sha256(candidate_src.read_bytes())
    status_after = repo_status()
    record["repo_status_unchanged"] = status_before == status_after
    record["repo_status"] = status_after.splitlines()
    record["finished_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    (evidence / "record.json").write_text(
        json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    if not args.keep:
        shutil.rmtree(work)
        parent = work.parent
        if parent.exists() and not any(parent.iterdir()):
            parent.rmdir()
    print(json.dumps({k: record[k] for k in ("label", "returncode", "counts", "wall_s")}))
    for name, outcome in outcomes.items():
        print(f"{outcome['state']:8} {name}  {outcome['message']}")
    print("guard:", {k: record["guard"][k] for k in ("socket", "process",
          "credential_backend_calls", "vaults_built", "recoryn_file")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
