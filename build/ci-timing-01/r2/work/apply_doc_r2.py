"""CI-TIMING-01 r2: docs/testing/g15-seal-mutex-cases.md = main 8e4e533 bytes + section 18 (r2).
The r1 candidate had the same base bytes plus the r1 section; nothing before section 18 changes."""
import hashlib
import pathlib
import subprocess

REPO = pathlib.Path("D:/project/Recoryn")
WORK = REPO / "build/ci-timing-01/r2/work"
OUT = REPO / "build/ci-timing-01/r2/candidate/docs/testing/g15-seal-mutex-cases.md"
base = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                       "8e4e533:docs/testing/g15-seal-mutex-cases.md"],
                      capture_output=True, check=True).stdout
r1 = (REPO / "build/ci-timing-01/candidate/docs/testing/g15-seal-mutex-cases.md").read_bytes()
assert r1.startswith(base), "r1 candidate is base + section 18"
section = (WORK / "section18_head_r2.md").read_bytes() + (WORK / "section18_results_r2.md").read_bytes()
assert b"\r" not in section and section.startswith(b"\n## 18. ")
text = base + section
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text)
print(len(text), hashlib.sha256(text).hexdigest())
