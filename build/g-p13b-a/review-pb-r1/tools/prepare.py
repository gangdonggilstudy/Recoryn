"""G-P13b-a review trees: git archive 8e4e533 (blob-verified) + the author's 5 candidate files,
optionally CRLF (.py only) and one mutant (reviewer-defined exact replacement, count == 1).
Selection: the two modules in full (collected node list).
usage: prepare.py <label> [--crlf] [--mutant ID] ; prints the spec path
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
REVIEW = H.parent
UNIT = REVIEW.parent
repo = UNIT.parents[1]
BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
SITE = str(repo / ".venv/Lib/site-packages")
sha = lambda b: hashlib.sha256(b).hexdigest()
AIO = "src/recoryn/models/_artifact_io.py"
UIM = "src/recoryn/ui/models.py"
CANDIDATE = {
    AIO: "332b1d308c4a1b26a8c2a9feab06226f17cbcc415362314fde70a6f1f43f533c",
    UIM: "5687c8946cd7ae942bbe7a40851b2ed69562b4aaee87a2771cb128387cf9b3d6",
    "tests/unit/test_manual_models.py": "d5ead0c6b3ec837cfb150da0a60d9de8086f0103aa1caa4492c7576ee7440fca",
    "tests/ui/test_manual_model_ui.py": "5004b0ee92242b970056c9851e2906960a9609caefae6692607e9962d02df0ac",
    "docs/testing/g13-manual-model-cases.md": "2b70010403e653268d3961ad0adbe623f9e4ae11a7a005aab6a77b888d4e6755",
}
MODULES = ["tests/unit/test_manual_models.py", "tests/ui/test_manual_model_ui.py"]

TAKE_OFF = (
    "        for record, use in low:\n"
    "            if use.users == 0 and _BUNDLES.get(record) is use:\n"
    "                del _BUNDLES[record]\n"
    "                chosen.append(use.bundle)\n"
)
MUTANTS = {
    # MLA-10 (reviewer's own text): step 4 takes every low copy off without re-checking
    "MLA-10": (AIO, TAKE_OFF,
               "        for record, use in low:\n"
               "            _BUNDLES.pop(record, None)\n"
               "            chosen.append(use.bundle)\n"),
    # MLA-17: closes the copy but never takes it off the table
    "MLA-17": (AIO, TAKE_OFF,
               "        for record, use in low:\n"
               "            if use.users == 0 and _BUNDLES.get(record) is use:\n"
               "                chosen.append(use.bundle)\n"),
    # MLA-15: one copy per call (the rest stay)
    "MLA-15": (AIO, "    chosen = []\n    with _LOCK:\n        for record, use in low:\n",
               "    chosen = []\n    with _LOCK:\n        for record, use in low[:1]:\n"),
    # MLA-13: the release threshold copies the floor instead of the shared reserve formula
    "MLA-13": (AIO, "        if usage.free < _reserve_bytes(usage.total) - RELEASE_MARGIN:\n",
               "        if usage.free < RESERVE_MINIMUM - RELEASE_MARGIN:\n"),
    # PB-L1: a changed listing retires the copy even while a Job uses it (I1 violation)
    "PB-L1": (AIO, "            elif use.users == 0 and same:\n", "            elif same:\n"),
    # PB-O1: refresh_cleanup counts pending cleanups before releasing (decision O-1 order)
    "PB-O1": (UIM,
              "        release_low_space()  # first, so its failed cleanups are counted below\n"
              "        count = cleanup_pending()\n",
              "        count = cleanup_pending()\n"
              "        release_low_space()  # first, so its failed cleanups are counted below\n"),
}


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
        f.write((json.dumps(v, indent=2) + "\n").encode())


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
    assert out.returncode == 0 and nodes, out.stdout[-2000:] + out.stderr[-2000:]
    return nodes


def main(argv):
    global BASE
    label, crlf = argv[0], "--crlf" in argv
    mutant = argv[argv.index("--mutant") + 1] if "--mutant" in argv else None
    if "--base" in argv:  # another stack base (e.g. G11b 8a11ecf), full commit id
        BASE = argv[argv.index("--base") + 1]
        assert len(BASE) == 40
    files = base_files()
    changes = {}
    for name, digest in CANDIDATE.items():
        data = (UNIT / "candidate" / name).read_bytes()
        assert sha(data) == digest and bytes([13]) not in data, name
        changes[name] = data
    modules = list(MODULES)
    if "--probe" in argv:  # reviewer probe module, never a delivered test
        probe = (H / "test_pb_o1_probe.py").read_bytes()
        assert bytes([13]) not in probe
        changes["tests/ui/test_pb_o1_probe.py"] = probe
        modules = ["tests/ui/test_pb_o1_probe.py"]
    if mutant:
        path, old, new = MUTANTS[mutant]
        text = changes[path].decode()
        assert text.count(old) == 1, (mutant, text.count(old))
        changes[path] = text.replace(old, new).encode()
    data = {**files, **changes}
    ev = REVIEW / "runs" / label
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
    nodes = collect(tree, modules)
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": modules,
            "required_nodes": nodes, "files": {n: sha(b) for n, b in data.items()}, "timeout": 900}
    save(ev / "spec.json", spec)
    save(ev / "overlay.json", {"base": BASE, "crlf": crlf, "mutant": mutant, "nodes": len(nodes),
                               "changes_LF": {n: sha(b) for n, b in changes.items()}})
    save(ev / "newline-map.json", newline)
    print(ev / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1:])
