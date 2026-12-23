"""GS-P01c review R1 (pA, non-author): public stack dbff6b4 (git archive, raw blobs) + the
GS-P01c candidate overlay (build/gs-p01c/candidate), run pytest. Copied from the G-P12c runner.

usage: python -I run.py LABEL lf|crlf [--base-product] [--mutant M.json] [--static]
                        [--base ddbb909|6a69f8c] [--extra-overlay DIR]
                        [--timeout S] [--pytest-arg ARG ...] NODE [NODE ...]
  --base-product: overlay only the new test module (BASE content.py stays): BASE FAIL check.
  --mutant: {"file": rel, "old": text, "new": text}, applied exactly once to the tree copy.
  --base 6a69f8c --extra-overlay build/gs-p01-x1-tick-fix/candidate: the X1-TICK-FIX tree
  (p8 candidate on its base), to check the T rows against the reordered, guarded _tick.
  --static: ruff check / ruff format --check / mypy (src/recoryn scripts packaging) on the tree.
Writes only build/g-p12c/impl/runs/LABEL/ (must not exist); TEMP under C: is removed after.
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
STAGE = REPO / "build/gs-p01c/review-pa-r1"
CANDIDATE = REPO / "build/gs-p01c/candidate"
BASES = {
    "dbff6b4": ("dbff6b44263122ac81375e1c7e83154fba619f8d", 490),
    "ddbb909": ("ddbb909b317856a22ee072577b5ae7ff1dd95aa2", 473),
    "6a69f8c": ("6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549", 476),
}
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-gsp01c-r1")
TEST = "tests/ui/test_gsp01c_warning_slot_ui.py"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("eol", choices=("lf", "crlf"))
    ap.add_argument("nodes", nargs="*")
    ap.add_argument("--base-product", action="store_true")
    ap.add_argument("--mutant")
    ap.add_argument("--static", action="store_true")
    ap.add_argument("--timeout", type=int, default=900)
    ap.add_argument("--pytest-arg", action="append", default=[])
    ap.add_argument("--base", choices=sorted(BASES), default="dbff6b4")
    ap.add_argument("--extra-overlay")
    a = ap.parse_args()
    base, base_files = BASES[a.base]
    out = STAGE / "runs" / a.label
    assert not out.exists(), "new label required"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", base],
        check=True,
        capture_output=True,
    ).stdout
    tree: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for member in tar.getmembers():
            if member.isfile():
                tree[member.name] = tar.extractfile(member).read()  # type: ignore[union-attr]
    assert len(tree) == base_files, len(tree)
    extra: dict[str, bytes] = {}
    if a.extra_overlay:
        root_extra = Path(a.extra_overlay)
        for path in sorted(p for p in root_extra.rglob("*") if p.is_file()):
            data = path.read_bytes()
            assert b"\r" not in data, path
            extra[path.relative_to(root_extra).as_posix()] = data
    tree.update(extra)
    overlay: dict[str, bytes] = {}
    for path in sorted(p for p in CANDIDATE.rglob("*") if p.is_file()):
        rel = path.relative_to(CANDIDATE).as_posix()
        if a.base_product and rel != TEST:
            continue
        data = path.read_bytes()
        assert b"\r" not in data, rel
        overlay[rel] = data
    tree.update(overlay)
    mutant = None
    if a.mutant:
        mutant = json.loads(Path(a.mutant).read_text("utf8"))
        text = tree[mutant["file"]].decode("utf8")
        assert text.count(mutant["old"]) == 1, ("mutant span must occur exactly once", a.mutant)
        tree[mutant["file"]] = text.replace(mutant["old"], mutant["new"]).encode("utf8")
    root = out / "tree"
    root.mkdir(parents=True)
    for name, data in tree.items():
        target = root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        if a.eol == "crlf" and name.endswith(".py"):
            data = data.replace(b"\n", b"\r\n")
        target.write_bytes(data)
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
                [
                    PY,
                    "-m",
                    "mypy",
                    "--no-incremental",
                    "--cache-dir",
                    str(tmp / "mypy"),
                    "src/recoryn",
                    "scripts",
                    "packaging",
                ],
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
    if a.nodes:
        cmd = [
            PY,
            "-m",
            "pytest",
            "-q",
            "-p",
            "no:cacheprovider",
            "--basetemp",
            str(tmp / "bt"),
            "--junitxml=" + str(out / "junit.xml"),
            *a.pytest_arg,
            *a.nodes,
        ]
        t0 = time.time()
        proc = subprocess.run(cmd, cwd=root, env=env, capture_output=True, timeout=a.timeout)
        (out / "pytest.log").write_bytes(proc.stdout + b"\n--stderr--\n" + proc.stderr)
        results["pytest"] = {
            "exit": proc.returncode,
            "seconds": round(time.time() - t0, 2),
            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-3:],
        }
    shutil.rmtree(tmp, ignore_errors=True)
    results["temp_removed"] = not tmp.exists()
    summary = {
        "label": a.label,
        "eol": a.eol,
        "base": base,
        "extra_overlay_lf_sha256": {k: sha(v) for k, v in sorted(extra.items())},
        "archive_sha256": sha(raw),
        "base_product": a.base_product,
        "overlay_lf_sha256": {k: sha(v) for k, v in sorted(overlay.items())},
        "mutant": mutant,
        "nodes": a.nodes,
        "pytest_args": a.pytest_arg,
        "results": results,
        "wall_s": round(time.time() - started, 2),
        "runner_sha256": sha(Path(__file__).read_bytes()),
    }
    (out / "summary.json").write_text(
        json.dumps(summary, indent=1, ensure_ascii=False) + "\n", "utf8"
    )
    shutil.rmtree(root, ignore_errors=True)
    print(json.dumps({"label": a.label, "results": results}, ensure_ascii=False))


if __name__ == "__main__":
    main()
