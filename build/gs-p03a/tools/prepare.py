"""GS-P03a trees: git archive 8a11ecf (blob-verified) + candidate files.
usage: prepare.py <label> [--base-only] [--crlf] [--mutant ID] [--set new|related]
  --base-only: the two new test files only (no product, no document) -> BASE FAIL
  --set related: the modules that touch ui/content.py (regression), else the two new modules
prints the spec path
"""
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
UNIT = H.parent
repo = UNIT.parents[1]
BASE = "8a11ecf1c45e804c5082c29add30bee4d969d938"
SITE = str(repo / ".venv/Lib/site-packages")
sha = lambda b: hashlib.sha256(b).hexdigest()
TESTS = ["tests/unit/test_gsp03a_export_target.py", "tests/ui/test_gsp03a_transcript_export_ui.py"]
PRODUCT = ["src/recoryn/app/export_target.py", "src/recoryn/ui/content.py"]
DOC = ["docs/testing/gs-p03a-transcript-export-cases.md"]
RELATED = [
    "tests/unit/test_content.py",
    "tests/ui/test_content_ui.py",
    "tests/ui/test_content_deletion_slots_ui.py",
    "tests/ui/test_basis_a11y_ui.py",
    "tests/integration/test_ai_independent.py",
    "tests/integration/test_basis_publication.py",
    "tests/property/test_basis_a11y_case_space.py",
]
MUTANTS: dict[str, list[tuple[str, str, str]]] = {}  # filled from tools/mutants.py when present
if (H / "mutants.py").exists():
    sys.path.insert(0, str(H))
    from mutants import MUTANTS  # noqa: E402,F811


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def base_files():
    raw = git("-c", "core.autocrlf=false", "archive", "--format=tar", BASE)
    with tarfile.open(fileobj=io.BytesIO(raw)) as t:
        files = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    blobs = {}
    for line in git("ls-tree", "-r", BASE).decode().splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[name] = meta.split()[2]
    assert set(files) == set(blobs)
    for name, data in files.items():
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
    return files


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def collect(tree, modules):
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), QT_QPA_PLATFORM="offscreen",
               PYTHONDONTWRITEBYTECODE="1")
    out = subprocess.run(
        [sys.executable, "-I", "-B", "-c",
         "import sys; sys.path[:0] = [sys.argv[1], sys.argv[2]]; import pytest; "
         "sys.exit(pytest.main(['--collect-only', '-q', '-p', 'no:cacheprovider', *sys.argv[3:]]))",
         str(tree / "src"), str(tree), *modules],
        cwd=tree, env=env, capture_output=True, text=True, encoding="utf-8")
    nodes = [line for line in out.stdout.splitlines() if "::" in line]
    return out.returncode, nodes


def main(argv):
    label, crlf = argv[0], "--crlf" in argv
    base_only = "--base-only" in argv
    mutant = argv[argv.index("--mutant") + 1] if "--mutant" in argv else None
    chosen = argv[argv.index("--set") + 1] if "--set" in argv else "new"
    files = base_files()
    names = TESTS if base_only else TESTS + PRODUCT + DOC
    changes = {}
    for name in names:
        if name in DOC and not (UNIT / "candidate" / name).exists():
            continue  # the case document is written last; tests never read it
        data = (UNIT / "candidate" / name).read_bytes()
        assert bytes([13]) not in data, name
        changes[name] = data
    if mutant:
        for path, old, new in MUTANTS[mutant]:
            text = changes[path].decode()
            assert text.count(old) == 1, (mutant, path, text.count(old))
            changes[path] = text.replace(old, new).encode()
    data = {**files, **changes}
    ev = UNIT / "runs" / label
    tree = ev / "tree"
    tree.mkdir(parents=True)
    newline = {}
    for name, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and name.endswith(".py") else b
        if raw != b:
            newline[name] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[name] = raw
    modules = RELATED if chosen == "related" else TESTS
    code, nodes = collect(tree, modules)
    if code != 0:
        assert base_only, ("collection failed on a candidate tree", nodes[:5])
        nodes = []  # the runner records the collection errors; no exact-node check applies
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": modules,
            "required_nodes": nodes, "files": {n: sha(b) for n, b in data.items()},
            "timeout": 1800,
            "pytest_flags": ["--continue-on-collection-errors"] if base_only else []}
    save(ev / "spec.json", spec)
    save(ev / "overlay.json", {"base": BASE, "crlf": crlf, "base_only": base_only,
                               "mutant": mutant, "set": chosen, "nodes": len(nodes),
                               "changes_LF": {n: sha(b) for n, b in changes.items()}})
    save(ev / "newline-map.json", newline)
    print(ev / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1:])
