"""HEAD recheck runner for G-P13b c-e / c-f after G11b (one test process per call).

Derived from build/g-p13b-ce/review-root-r1/tools/review_run.py (e5fbcc8c...): same memory
gate, archive + blob verification, guard plugin and evidence layout; changed: BASE is the
published HEAD 8a11ecf, both candidates may run in one process (--unit both, --order),
candidates are pinned to the full reviewed sha256, the mutant record carries the 1-based
line span on BASE, ME-1 is added, and the optional observer plugin (--observe).

python recheck_run.py --unit ce|cf|both --label NAME [--order ce,cf|cf,ce] [--crlf]
       [--mutant ID] [--ci-warnings] [--observe] [--keep]
"""

from __future__ import annotations

import argparse
import difflib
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
BASE = "8a11ecf1c45e804c5082c29add30bee4d969d938"
PY = REPO / ".venv" / "Scripts" / "python.exe"
TOOLS = Path(__file__).resolve().parent
RECHECK = TOOLS.parent
CANDIDATE = {
    "ce": (
        REPO / "build" / "g-p13b-ce" / "candidate",
        "tests/ui/test_g13b_real_modal_ui.py",
        "da8635af35386f05a09b50a70325bf29cb59ac0138026734fa58f56661a68487",
    ),
    "cf": (
        REPO / "build" / "g-p13b-cf" / "candidate",
        "tests/ui/test_g13b_live_terms_ui.py",
        "b1da3145bad59a7fb7c7eae0f8106ec53b3c7d5a4f309829f4188fec7e7aa2eb",
    ),
}
NOKEYFORM = (
    '    assert first["stream_scope"]["config_key"] == before.artifact_digest + ":cpu"\n',
    '        assert second["stream_scope"]["config_key"] == after.artifact_digest + ":cpu"\n',
)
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


# ---- mutants (exact strings, count == 1, re-located on BASE) -------------------------
CONFIRM_START = "        accepted, _ = a11y.confirm(\n"
CONFIRM_END = "            fallback=self.confirm_preview,\n        )\n"


def _question(buttons: str, default: str, rule: str):
    def apply(text: str) -> str:
        assert text.count(CONFIRM_START) == 1
        i = text.index(CONFIRM_START)
        j = text.index(CONFIRM_END, i) + len(CONFIRM_END)
        lines = text[i:j].splitlines(keepends=True)
        assert len(lines) == 7 and lines[1].strip() == "self,", lines
        new = (
            "        answer = QMessageBox.question(\n"
            + "".join(lines[1:5])
            + f"            {buttons},\n"
            + f"            {default},\n"
            + "        )\n"
            + f"        accepted = {rule}\n"
        )
        return text[:i] + new + text[j:]

    return apply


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


Y, N, C = ("QMessageBox.StandardButton." + n for n in ("Yes", "No", "Cancel"))
MUTANTS = {
    "ME-1": ("ce", "src/recoryn/ui/models.py", _question(f"{Y} | {N}", Y, f"answer == {Y}")),
    "ME-2": ("ce", "src/recoryn/ui/models.py", _question(f"{Y} | {C}", C, f"answer != {N}")),
    "ME3": (
        "ce",
        "src/recoryn/ui/main.py",
        _insert_after(
            "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n"
            "        session_id = self.selected_session()\n",
            "        self.model_panel._confirm_token += 1\n",
        ),
    ),
    "ME4": (
        "ce",
        "src/recoryn/ui/models.py",
        _insert_after(
            "        self.confirm_button.setEnabled(False)\n"
            "        display = self.confirmations.display(snapshot)\n",
            "        self.attestationChanged.emit(None)\n",
        ),
    ),
    "MF-1": (
        "cf",
        "src/recoryn/ui/ai_bridge.py",
        _replace(
            "                key = local_result_key(digest, device)\n",
            "                key = local_result_key(digest + snapshot.terms_digest, device)\n",
        ),
    ),
    "MF-4": (
        "cf",
        "src/recoryn/app/ai.py",
        _replace(
            '            seen = set(old.get("checkpoint", {}).get("processed_chunk_ids", []))\n',
            "            seen = set()\n",
        ),
    ),
    "MF-5": (
        "cf",
        "src/recoryn/ui/ai_bridge.py",
        _replace(
            "                key = local_result_key(digest, device)\n",
            "                key = local_result_key(str(Path(model).absolute()), device)\n",
        ),
    ),
}


def changed_span(before: str, after: str) -> list[dict[str, int]]:
    a, b = before.splitlines(), after.splitlines()
    spans = []
    for tag, i1, i2, j1, j2 in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if tag != "equal":
            spans.append(
                {"tag": tag, "base_from": i1 + 1, "base_to": i2, "new_from": j1 + 1, "new_to": j2}
            )
    return spans


def repo_status() -> str:
    return subprocess.run(
        ["git", "-C", str(REPO), "status", "--porcelain=v1", "--untracked-files=all"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--unit", choices=("ce", "cf", "both"), required=True)
    parser.add_argument("--order", default="ce,cf")
    parser.add_argument("--label", required=True)
    parser.add_argument("--crlf", action="store_true")
    parser.add_argument("--mutant", choices=sorted(MUTANTS))
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--ci-warnings", action="store_true")
    parser.add_argument("--observe", action="store_true")
    parser.add_argument("--cf-variant", choices=("nokeyform",))
    args = parser.parse_args()

    units = args.order.split(",") if args.unit == "both" else [args.unit]
    assert sorted(set(units)) == sorted(units) and set(units) <= {"ce", "cf"}
    evidence = RECHECK / "evidence" / args.label
    work = RECHECK / "work" / args.label
    if evidence.exists() or work.exists():
        raise SystemExit(f"label exists: {args.label}")
    evidence.mkdir(parents=True)
    record: dict = {"label": args.label, "units": units, "base": BASE, "crlf": args.crlf}
    record["started_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())

    gate = memory()
    record["memory_gate"] = gate
    if gate["free_ram_gb"] < 6 or gate["commit_free_gb"] < 2:
        record["stopped"] = "memory gate"
        (evidence / "record.json").write_text(json.dumps(record, indent=2), encoding="utf-8")
        print("STOP: memory gate", gate)
        return 3

    head = subprocess.run(
        ["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True
    ).stdout.strip()
    record["repo_head"] = head
    status_before = repo_status()
    candidates = {}
    for unit in units:
        folder, relative, pinned = CANDIDATE[unit]
        data = (folder / relative).read_bytes()
        assert sha256(data) == pinned, (unit, sha256(data))
        if unit == "cf" and args.cf_variant == "nokeyform":
            # Diagnosis only (as build/g-p13b-cf/diag/make_nokeyform.py): drop the two
            # key-form assertions so only the provider-call oracle can detect MF-1/MF-5.
            text = data.decode("utf-8").replace("\r\n", "\n")
            for line in NOKEYFORM:
                assert text.count(line) == 1, line
                text = text.replace(line, "")
            data = text.encode("utf-8")
            record["cf_variant"] = {"name": "nokeyform", "sha256": sha256(data)}
        candidates[unit] = data
    record["candidate_sha256"] = {u: sha256(d) for u, d in candidates.items()}  # placed source

    # archive + blob verification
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
    on_disk = {p.relative_to(tree).as_posix() for p in tree.rglob("*") if p.is_file()}
    record["blob_check"] = {
        "files": len(expected),
        "exact": exact,
        "crlf_normalized": normalized,
        "mismatch": mismatch,
        "extra_on_disk": sorted(on_disk - set(expected)),
        "files_with_crlf": crlf_files,
    }
    assert not mismatch and on_disk == set(expected), record["blob_check"]

    # candidates
    selection = []
    record["candidate_placed_sha256"] = {}
    for unit in units:
        relative = CANDIDATE[unit][1]
        target = tree / relative
        assert not target.exists()
        placed = candidates[unit].replace(b"\r\n", b"\n")
        if args.crlf:
            placed = placed.replace(b"\n", b"\r\n")
        target.write_bytes(placed)
        record["candidate_placed_sha256"][unit] = sha256(placed)
        selection.append(relative)

    # mutant (LF tree only: exact LF strings)
    if args.mutant:
        assert not args.crlf
        unit, relative, apply = MUTANTS[args.mutant]
        assert unit in units
        path = tree / relative
        before = path.read_text(encoding="utf-8")
        after = apply(before)
        assert after != before
        path.write_text(after, encoding="utf-8", newline="")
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
            "span_on_base": changed_span(before, after),
            "before_sha256": sha256(before.encode()),
            "after_sha256": sha256(after.encode()),
        }

    # pytest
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
        RCY_OBS_OUT=str(evidence / "observer.json"),
    )
    env.pop("PYTEST_ADDOPTS", None)
    flags = ["-W", "error::ResourceWarning"] if args.ci_warnings else []
    plugins = ["-p", "rcy_review_guard"]
    if args.observe:
        plugins += ["-p", "rcy_recheck_observer"]
    # -I ignores PYTHONPATH and does not prepend the cwd, so the bootstrap puts the archive
    # tree (src, root for the ``tests`` namespace) and the tools dir on sys.path itself.
    boot = (
        "import sys; t, k = sys.argv[1], sys.argv[2]; "
        "sys.path[:0] = [t + '/src', k, t]; sys.dont_write_bytecode = True; "
        "import pytest; sys.exit(pytest.main(sys.argv[3:]))"
    )
    command = [
        str(PY), "-I", "-c", boot, tree.as_posix(), TOOLS.as_posix(), *selection, *flags,
        *plugins, "-p", "no:cacheprovider",
        "--basetemp", str(work / "basetemp"),
        "--junitxml", str(evidence / "results.xml"),
        "-rA", "--tb=short", "-q",
    ]
    record["command"] = command
    record["env"] = {k: env[k] for k in ("PYTHONPATH", "QT_QPA_PLATFORM", "TEMP", "TMP")}
    started = time.monotonic()
    run = subprocess.run(command, cwd=tree, env=env, capture_output=True, timeout=600)
    record["wall_s"] = round(time.monotonic() - started, 2)
    record["returncode"] = run.returncode
    (evidence / "stdout.log").write_bytes(run.stdout)
    (evidence / "stderr.log").write_bytes(run.stderr)

    outcomes = {}
    root = ET.parse(evidence / "results.xml").getroot()
    for case in root.iter("testcase"):
        name = case.get("classname", "").rsplit(".", 1)[-1] + "::" + case.get("name")
        state, message = "passed", ""
        for tag in ("failure", "error", "skipped"):
            node = case.find(tag)
            if node is not None:
                state = tag
                raw = node.get("message") or ""
                message = raw.splitlines()[0][:240] if raw else ""
                break
        outcomes[name] = {"state": state, "message": message, "time": case.get("time")}
    record["outcomes"] = outcomes
    record["counts"] = {
        s: sum(1 for o in outcomes.values() if o["state"] == s)
        for s in ("passed", "failure", "error", "skipped")
    }
    record["guard"] = json.loads((evidence / "guard.json").read_text(encoding="utf-8"))
    record["candidate_sha256_after"] = {
        u: sha256((CANDIDATE[u][0] / CANDIDATE[u][1]).read_bytes()) for u in units
    }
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
    print("memory_gate:", gate, "blob:", {k: record["blob_check"][k] for k in
          ("files", "exact", "crlf_normalized", "files_with_crlf")})
    if args.mutant:
        print("mutant span:", record["mutant"]["span_on_base"])
    for name, outcome in outcomes.items():
        print(f"{outcome['state']:8} {name}  {outcome['message']}")
    print("guard:", {k: record["guard"][k] for k in ("socket", "process",
          "credential_backend_calls", "vaults_built", "recoryn_file")})
    return 0


if __name__ == "__main__":
    sys.exit(main())
