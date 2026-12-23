"""GS-P01a static gate on a candidate tree: ruff check, ruff format --check, mypy (src/recoryn scripts packaging).

usage: run_static.py <lf|crlf>. Tree = git archive 4d7b297 (blob-checked) + candidate privacy.py + candidate tests (new module, adopted test_secret_lifetime_ui edit).
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a/r2"
spec = importlib.util.spec_from_file_location("rt", UNIT / "work/run_tests.py")
rt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rt)


def main() -> None:
    eol = sys.argv[1]
    out = UNIT / "runs" / f"static-{eol}"
    out.mkdir(parents=True, exist_ok=True)
    tree = out / "tree"
    if tree.exists():
        shutil.rmtree(tree)
    info = rt.build(tree, "cand", eol, None)
    py = str(REPO / ".venv/Scripts/python.exe")
    files = ["src/recoryn/ui/privacy.py", "tests/ui/test_gsp01a_consent_status_ui.py", "tests/ui/test_secret_lifetime_ui.py"]
    env = dict(os.environ)
    env.pop("PYTEST_ADDOPTS", None)
    results = {"tree": info}
    for name, cmd in (
        ("ruff_check", [py, "-m", "ruff", "check", *files]),
        ("ruff_format", [py, "-m", "ruff", "format", "--check", *files]),
        ("mypy", [py, "-m", "mypy", "src/recoryn", "scripts", "packaging"]),
    ):
        proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
        (out / f"{name}.log").write_bytes(proc.stdout + proc.stderr)
        results[name] = {"returncode": proc.returncode,
                         "tail": (proc.stdout + proc.stderr).decode("utf8", "replace").strip().splitlines()[-1:]}
    (out / "summary.json").write_bytes((json.dumps(results, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    shutil.rmtree(tree)
    print(json.dumps({k: v for k, v in results.items() if k != "tree"}, ensure_ascii=False))


if __name__ == "__main__":
    main()
