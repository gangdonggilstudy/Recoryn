"""CI-TIMING-01: append section 18 to docs/testing/g15-seal-mutex-cases.md (HEAD e76cf56,
blob a7d299c7). Nothing before it changes."""
import hashlib
import pathlib
import subprocess

REPO = pathlib.Path("D:/project/Recoryn")
WORK = REPO / "build/ci-timing-01/work"
OUT = REPO / "build/ci-timing-01/candidate/docs/testing/g15-seal-mutex-cases.md"
base = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show",
                       "e76cf56:docs/testing/g15-seal-mutex-cases.md"],
                      capture_output=True, check=True).stdout
assert base.endswith(b"\n") and b"\r" not in base
section = (WORK / "section18_head.md").read_bytes() + (WORK / "section18_results.md").read_bytes()
assert b"\r" not in section and section.startswith(b"\n## 18. ")
text = base + section
assert text.startswith(base)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text)
print(len(text), hashlib.sha256(text).hexdigest(), "base", hashlib.sha256(base).hexdigest()[:16])
