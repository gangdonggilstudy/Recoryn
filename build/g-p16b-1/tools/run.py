"""G-P16b-1 (pA author): BASE 8e4e533 (git archive) + candidate overlay, run pytest nodes.

usage: python -I run.py LABEL lf|crlf [--node NODE ...] [--nodes JSON] [--static]
           [--base-product] [--mutant JSON] [--pytest-arg ARG ...] [--timeout S]
  --base-product: keep the BASE device_policy.py (BASE FAIL measurement of the new rows).
  --mutant: {"file": rel, "old": text, "new": text} applied exactly once to the tree copy.
Writes only build/g-p16b-1/runs/LABEL/ (must not exist). TEMP under C: (removed after).
"""

import argparse
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE = REPO / "build/g-p16b-1"
BASE = ("8e4e533843b2192cd8ea23929fdb7eaf43b037a7", None)
PRODUCT = "src/recoryn/app/device_policy.py"
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-gp16b1-runs")


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def overlay(candidate_dir: Path) -> dict[str, bytes]:
    files: dict[str, bytes] = {}
    for path in sorted(p for p in candidate_dir.rglob("*") if p.is_file()):
        rel = path.relative_to(candidate_dir).as_posix()
        data = path.read_bytes()
        assert b"\r" not in data, rel
        files[rel] = data
    assert len(files) == 5, sorted(files)
    return files


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("eol", choices=("lf", "crlf"))
    ap.add_argument("--node", action="append", default=[])
    ap.add_argument("--nodes")
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--base-product", action="store_true")
    ap.add_argument("--mutant")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--keep-tree", action="store_true")
    ap.add_argument("--pytest-arg", action="append", default=[])
    ap.add_argument("--candidate", default=str(STAGE / "candidate"))
    a = ap.parse_args()
    out = STAGE / "runs" / a.label
    assert not out.exists(), "new label required"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE[0]],
        check=True,
        capture_output=True,
    ).stdout
    tree: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                tree[m.name] = tar.extractfile(m).read()  # type: ignore[union-attr]
    files = overlay(Path(a.candidate))
    applied = {k: v for k, v in files.items() if not (a.base_product and k == PRODUCT)}
    tree.update(applied)
    mutant = None
    if a.mutant:
        mutant = json.loads(Path(a.mutant).read_text("utf8"))
        text = tree[mutant["file"]].decode("utf8")
        for old, new in mutant["edits"]:
            assert text.count(old) == 1, ("mutant span must occur exactly once", a.mutant, old)
            text = text.replace(old, new)
        tree[mutant["file"]] = text.encode("utf8")
    root = out / "tree"
    root.mkdir(parents=True)
    for name, data in tree.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        if a.eol == "crlf" and name.endswith(".py"):
            data = data.replace(b"\n", b"\r\n")
        path.write_bytes(data)
    tmp = TMPROOT / a.label
    tmp.mkdir(parents=True, exist_ok=False)
    env = {k: v for k, v in os.environ.items() if not k.startswith(("PYTEST_", "PA_"))}
    env.update(
        PYTHONPATH=str(root / "src"),
        TEMP=str(tmp),
        TMP=str(tmp),
        PYTHONDONTWRITEBYTECODE="1",
        QT_QPA_PLATFORM="offscreen",
    )
    results: dict[str, object] = {}
    started = time.time()
    if a.static:
        for name, cmd in (
            ("ruff-check", [PY, "-m", "ruff", "check", "--no-cache", "."]),
            ("ruff-format", [PY, "-m", "ruff", "format", "--no-cache", "--check", "."]),
            (
                "mypy",
                [PY, "-m", "mypy", "--no-incremental", "--cache-dir", str(tmp / "mypy"),
                 "src/recoryn", "scripts", "packaging"],
            ),
        ):
            t0 = time.time()
            proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
            (out / (name + ".log")).write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
            results[name] = {
                "exit": proc.returncode,
                "seconds": round(time.time() - t0, 2),
                "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-2:],
            }
    nodes = list(a.node)
    if a.nodes:
        nodes += json.loads(Path(a.nodes).read_text("utf8"))
    if nodes:
        assert len(nodes) == len(set(nodes))
        cmd = [PY, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp", str(tmp / "bt"),
               "--junitxml=" + str(out / "junit.xml"), *a.pytest_arg, *nodes]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
        (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
        results["pytest"] = {
            "exit": proc.returncode,
            "seconds": round(time.time() - t0, 2),
            "nodes": nodes,
            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-3:],
        }
    shutil.rmtree(tmp, ignore_errors=True)
    results["temp_removed"] = not tmp.exists()
    summary = {
        "label": a.label,
        "eol": a.eol,
        "base": BASE[0],
        "archive_sha256": sha(raw),
        "base_product": a.base_product,
        "overlay_lf_sha256": {k: sha(v) for k, v in sorted(applied.items())},
        "mutant": mutant,
        "pytest_args": a.pytest_arg,
        "results": results,
        "wall_s": round(time.time() - started, 2),
        "runner_sha256": sha(Path(__file__).read_bytes()),
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8"
    )
    if not a.keep_tree:
        shutil.rmtree(root, ignore_errors=True)
    print(json.dumps({"label": a.label, "results": results}, ensure_ascii=False)[:3000])


if __name__ == "__main__":
    main()
