"""Reviewer static check on a candidate LF tree (ruff check, ruff format --check, mypy)."""
import json, os, shutil, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import rv_run

label = "static-cand-lf"
tree = rv_run.RV / "trees" / label
out = rv_run.RV / "runs" / label
out.mkdir(parents=True, exist_ok=True)
if tree.exists():
    shutil.rmtree(tree)
info = rv_run.build(tree, "lf", "cand", {"tests/ui/test_secret_lifetime_ui.py": rv_run.UNIT / "candidate/tests/ui/test_secret_lifetime_ui.py"})
py = str(rv_run.PY)
files = ["src/recoryn/ui/privacy.py", "tests/ui/test_gsp01a_consent_status_ui.py", "tests/ui/test_secret_lifetime_ui.py"]
env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1", MYPY_CACHE_DIR=str(rv_run.RV / "tmp" / "mypy-cache"), RUFF_CACHE_DIR=str(rv_run.RV / "tmp" / "ruff-cache"))
results = {"tree": info, "memory": rv_run.memory()}
for name, cmd in {
    "ruff_check": [py, "-m", "ruff", "check", *files],
    "ruff_format": [py, "-m", "ruff", "format", "--check", *files],
    "mypy": [py, "-m", "mypy", "src/recoryn", "scripts", "packaging"],
}.items():
    t0 = time.time()
    p = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
    results[name] = {"rc": p.returncode, "wall_s": round(time.time() - t0, 1), "out": (p.stdout + p.stderr).strip().splitlines()[-3:]}
(out / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
shutil.rmtree(tree, ignore_errors=True)
shutil.rmtree(rv_run.RV / "tmp" / "mypy-cache", ignore_errors=True)
shutil.rmtree(rv_run.RV / "tmp" / "ruff-cache", ignore_errors=True)
print(json.dumps({k: v for k, v in results.items() if k != "tree"}, ensure_ascii=False, indent=1))
