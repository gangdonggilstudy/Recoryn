"""r7 end check: pinned inputs/candidates unchanged since inputs.json; git status unchanged; seal evidence."""
import hashlib
import json
import subprocess
from pathlib import Path

R = Path(__file__).resolve().parent
repo = R.parents[2]
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
inputs = json.loads((R / "inputs.json").read_bytes())
os_cwd = repo
changed = {k: v["path"] for k, v in inputs["inputs"].items() if sha(repo / v["path"]) != v["sha256"]}
exact = {n: v["source"] for n, v in inputs["exact23"].items() if sha(repo / v["source"]) != v["actual_sha256"]}
status = subprocess.run(["git", "status", "--short"], cwd=repo, capture_output=True, text=True, check=True).stdout
head = subprocess.run(["git", "rev-parse", "HEAD"], cwd=repo, capture_output=True, text=True, check=True).stdout.strip()
expected_status = [
    "?? docs/reviews/g09a-readiness-cross-review.md",
    "?? docs/reviews/g09a-readiness-review.md",
    "?? docs/testing/g10-export-split-cases.md",
    "?? docs/testing/g14-retention-diagnostics-cases.md",
]
seal = {}
for p in sorted(R.rglob("*")):
    if not p.is_file():
        continue
    rel = p.relative_to(R).as_posix()
    if ("/tree/" in "/" + rel or rel.startswith(("static-ruff-cache/", "static-mypy-cache/", "perf/trees/"))
            or "__pycache__" in rel or rel in {"final-check.json", "seal.json"}):
        continue
    try:
        seal[rel] = sha(p)
    except OSError as error:
        seal[rel] = "UNREADABLE:" + type(error).__name__
result = {
    "inputs_changed": changed,
    "exact23_sources_changed": exact,
    "git_head": head,
    "git_status": status.splitlines(),
    "git_status_as_expected": status.splitlines() == expected_status,
    "report_sha256": sha(R.parent / "recheck-r7.md") if (R.parent / "recheck-r7.md").exists() else None,
    "sealed_files": len(seal),
}
(R / "seal.json").open("xb").write((json.dumps(seal, indent=2) + "\n").encode())
(R / "final-check.json").open("xb").write((json.dumps(result, indent=2) + "\n").encode())
print(json.dumps(result, indent=2))
assert not changed and not exact and result["git_status_as_expected"] and head == "cf1e561f8972f19c72f1417590fca8e69cdb6cde"
