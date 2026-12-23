"""FIX-R22 (pA author): BASE ddbb909 (git archive, LF-normalized) + exact 24 overlay, run nodes.

usage: python -I run_nodes.py LABEL lf|crlf NODES_JSON|- [--extra FILE ...] [--timeout S]
           [--mutant PATCH_JSON] [--static]
  NODES_JSON: JSON list of node ids ("-" with --static runs only ruff/format/mypy).
  --extra: copy a reviewer probe file raw into the tree root (e.g. recheck-r7 probes).
  --mutant: {"file": rel, "old": text, "new": text} applied exactly once to the tree copy.
Overlay: the 20 code files of fix-r22/candidate + the 4 documents of fix-r15 spec (same
sources as R15/R16). Writes only fix-r20/runs/LABEL/ (must not exist). TEMP under C:.
"""

import argparse
import hashlib
import io
import json
import os
import subprocess
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g04-f3-hold-u2-implementation/fix-r22"
SPEC15 = REPO / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json"
BASES = {
    "ddbb909": ("ddbb909b317856a22ee072577b5ae7ff1dd95aa2", 473),
    "4d7b297": ("4d7b29756915d7a9b3be243be53d34a90f6e2546", 472),
    "fb6c500": ("fb6c500b7e314ba69c5c583af98741c73f3930ba", 470),
    "cf1e561": ("cf1e561f8972f19c72f1417590fca8e69cdb6cde", 469),
}
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-r22-runs")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def lf(b: bytes) -> bytes:
    return b.replace(b"\r\n", b"\n")


def overlay(candidate_dir: Path) -> dict[str, bytes]:
    spec = json.loads(SPEC15.read_text("utf8"))
    files: dict[str, bytes] = {}
    for rel, meta in spec["files"].items():
        candidate = candidate_dir / rel
        if candidate.exists():
            data = candidate.read_bytes()
            assert b"\r" not in data, rel
        else:
            data = lf((REPO / meta["source"]).read_bytes())
            assert sha(data) == meta["lf_sha256"], rel  # documents: unchanged R15 originals
        files[rel] = data
    # FIX-R20: the 24th file (decision-r20 3_split) is a code file of the candidate only.
    for path in sorted(p for p in candidate_dir.rglob("*") if p.is_file()):
        rel = path.relative_to(candidate_dir).as_posix()
        if rel not in files:
            data = path.read_bytes()
            assert b"\r" not in data, rel
            files[rel] = data
    assert len(files) in (23, 24, 25), len(files)
    return files


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("eol", choices=("lf", "crlf"))
    ap.add_argument("nodes")
    ap.add_argument("--extra", action="append", default=[])
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--mutant")
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--keep-tree", action="store_true")
    ap.add_argument("--base", choices=sorted(BASES), default="ddbb909")
    ap.add_argument("--pytest-arg", action="append", default=[], help="extra pytest argument")
    ap.add_argument("--env", action="append", default=[], help="KEY=VALUE for the pytest process")
    ap.add_argument("--candidate", default=str(STAGE / "candidate"),
                    help="code overlay folder (default fix-r22/candidate; A/B: fix-r19/candidate)")
    a = ap.parse_args()
    base, expected_files = BASES[a.base]
    out = STAGE / "runs" / a.label
    assert not out.exists(), "new label required"
    # Raw committed blobs (no worktree EOL conversion; `-text` files keep exact bytes).
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", base],
        check=True,
        capture_output=True,
    ).stdout
    tree: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                tree[m.name] = tar.extractfile(m).read()  # type: ignore[union-attr]
    assert len(tree) == expected_files, len(tree)
    files = overlay(Path(a.candidate))
    tree.update(files)
    mutant = None
    if a.mutant:
        mutant = json.loads(Path(a.mutant).read_text("utf8"))
        text = tree[mutant["file"]].decode("utf8")
        assert text.count(mutant["old"]) == 1, ("mutant span must occur exactly once", a.mutant)
        tree[mutant["file"]] = text.replace(mutant["old"], mutant["new"]).encode("utf8")
    root = out / "tree"
    root.mkdir(parents=True)
    for name, data in tree.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if a.eol == "crlf" and name.endswith(".py"):
            data = data.replace(b"\n", b"\r\n")
        path.write_bytes(data)
    for extra in a.extra:
        (root / Path(extra).name).write_bytes(Path(extra).read_bytes())
    tmp = TMPROOT / a.label
    tmp.mkdir(parents=True, exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "PA_"))}
    env.update(PYTHONPATH=str(root / "src"), TEMP=str(tmp), TMP=str(tmp), PYTHONDONTWRITEBYTECODE="1")
    for item in a.env:
        key, _, value = item.partition("=")
        env[key] = value
    results = {}
    started = time.time()
    if a.static:
        for name, cmd in (
            ("ruff-check", [PY, "-m", "ruff", "check", "--no-cache", "."]),
            ("ruff-format", [PY, "-m", "ruff", "format", "--no-cache", "--check", "."]),
            ("mypy", [PY, "-m", "mypy", "--no-incremental", "--cache-dir", str(tmp / "mypy"),
                      "src/recoryn", "scripts", "packaging"]),
        ):
            t0 = time.time()
            proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
            (out / (name + ".log")).write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
            results[name] = {"exit": proc.returncode, "seconds": round(time.time() - t0, 2),
                             "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-2:]}
    if a.nodes != "-":
        nodes = json.loads(Path(a.nodes).read_text("utf8"))
        assert len(nodes) == len(set(nodes))
        cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp", str(tmp / "bt"),
               "--junitxml=" + str(out / "junit.xml"), *a.pytest_arg, *nodes]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
        (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
        results["pytest"] = {"exit": proc.returncode, "seconds": round(time.time() - t0, 2),
                             "nodes": len(nodes),
                             "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-3:]}
    # Memory/disk notice (root 2026-12-22): drop this run's pytest-temp, keep evidence.
    import shutil

    kept = 0
    for path in (tmp / "bt").rglob("*.json") if (tmp / "bt").exists() else ():
        target = out / "evidence" / path.relative_to(tmp / "bt")
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
        kept += 1
    results["evidence_json_kept"] = kept
    shutil.rmtree(tmp, ignore_errors=True)
    results["temp_removed"] = not tmp.exists()
    summary = {
        "label": a.label, "eol": a.eol, "base": base, "archive_sha256": sha(raw),
        "overlay_lf_sha256": {k: sha(v) for k, v in sorted(files.items())},
        "candidate": a.candidate, "mutant": mutant, "extra": a.extra, "pytest_args": a.pytest_arg,
        "env": a.env, "results": results,
        "wall_s": round(time.time() - started, 2),
        "runner_sha256": sha(Path(__file__).read_bytes()),
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8")
    if not a.keep_tree:
        shutil.rmtree(root, ignore_errors=True)  # reproducible from base + overlay hashes
    print(json.dumps({"label": a.label, "results": results}, ensure_ascii=False))


if __name__ == "__main__":
    main()
