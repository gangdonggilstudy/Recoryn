"""G-P13b c-f trees: git archive of the base commit (blob-verified) + the candidate test file,
optionally CRLF (.py only) or one product mutant (exact string replacement, count == 1).
usage: prepare.py <label> [--crlf] [--mutant ID] ; prints the spec path
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

H = Path(__file__).resolve().parent
UNIT = H.parent
repo = UNIT.parents[1]
BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
SITE = str(repo / ".venv/Lib/site-packages")
TEST = "tests/ui/test_g13b_live_terms_ui.py"
NODE = TEST + "::test_a_renewed_confirmation_resumes_live_transcription_on_the_public_path[G13B-F-{:02d}]"
NODES = [NODE.format(i) for i in range(1, 3)] + [TEST + "::test_declared_f_denominator"]
sha = lambda b: hashlib.sha256(b).hexdigest()

KEY = "                key = local_result_key(digest, device)\n"
MUTANTS = {
    # MF-1: the public call site mixes the terms digest into the result key.
    "MF-1": ("src/recoryn/ui/ai_bridge.py", KEY,
             "                key = local_result_key(digest + snapshot.terms_digest, device)\n"),
    # MF-4: the resume drops the checkpoint's processed_chunk_ids (checkpoint half only).
    "MF-4": ("src/recoryn/app/ai.py",
             '            seen = set(old.get("checkpoint", {}).get("processed_chunk_ids", []))\n',
             "            seen = set()\n"),
    # MF-5: the result key is the model path instead of its artifact digest.
    "MF-5": ("src/recoryn/ui/ai_bridge.py", KEY,
             "                key = local_result_key(str(Path(model).absolute()), device)\n"),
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
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def main(argv):
    label = argv[0]
    crlf = "--crlf" in argv
    mutant = argv[argv.index("--mutant") + 1] if "--mutant" in argv else None
    files = base_files()
    assert TEST not in files
    source = Path(argv[argv.index("--candidate") + 1]) if "--candidate" in argv else UNIT / "candidate" / TEST
    candidate = source.read_bytes()  # --candidate: a diagnosis variant, never the delivered file
    assert bytes([13]) not in candidate
    changes = {TEST: candidate}
    if mutant:
        path, old, new = MUTANTS[mutant]
        text = files[path].decode()
        assert text.count(old) == 1, (mutant, text.count(old))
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
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": NODES,
            "required_nodes": NODES, "files": {n: sha(b) for n, b in data.items()}, "timeout": 900}
    save(ev / "spec.json", spec)
    save(ev / "overlay.json", {"base": BASE, "crlf": crlf, "mutant": mutant,
                               "changes_LF": {n: sha(b) for n, b in changes.items()}})
    save(ev / "newline-map.json", newline)
    print(ev / "spec.json")


if __name__ == "__main__":
    main(sys.argv[1:])
