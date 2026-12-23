"""G-P13b-a r2: derive the r2 runner/static gate from r1 and build mutant PB-O1 (exact-once)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
R1 = R2.parent


def once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, old[:70]
    return text.replace(old, new)


def main() -> None:
    s = (R1 / "work/run_tests.py").read_text(encoding="utf-8")
    s = once(s, '"""G-P13b-a author runner (from the c-i runner): product + tests, five candidate files.',
             '"""G-P13b-a r2 author runner (r1 runner, BASE 8a11ecf, r2 candidate): product + tests.')
    s = once(s, "- Tree: git archive 8e4e533 (core.autocrlf=false)", "- Tree: git archive 8a11ecf (core.autocrlf=false)")
    s = once(s, "Candidate build/g-p13b-a/candidate/, results build/g-p13b-a/runs/<label>/.",
             "Candidate build/g-p13b-a/r2/candidate/, results build/g-p13b-a/r2/runs/<label>/.")
    s = once(s, 'UNIT = REPO / "build/g-p13b-a"\n', 'UNIT = REPO / "build/g-p13b-a/r2"\n')
    s = once(s, 'BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"\n', 'BASE = "8a11ecf1c45e804c5082c29add30bee4d969d938"\n')
    s = once(s, 'f"rcy-p9-g13ba-{label}"', 'f"rcy-p9-g13ba-r2-{label}"')
    (R2 / "work/run_tests.py").write_bytes(s.encode("utf-8"))
    t = (R1 / "work/run_static.py").read_text(encoding="utf-8")
    t = once(t, 'UNIT = REPO / "build/g-p13b-a"\n', 'UNIT = REPO / "build/g-p13b-a/r2"\n')
    t = once(t, "Tree = git archive 8e4e533 (blob-checked) + the candidate files.",
             "Tree = git archive 8a11ecf (blob-checked) + the r2 candidate files.")
    (R2 / "work/run_static.py").write_bytes(t.encode("utf-8"))

    rel = "src/recoryn/ui/models.py"
    models = (R2 / "candidate" / rel).read_text(encoding="utf-8")
    assert (R2 / "candidate" / rel).read_bytes() == (R1 / "candidate" / rel).read_bytes()  # product unchanged in r2
    old = ("        release_low_space()  # first, so its failed cleanups are counted below\n"
           "        count = cleanup_pending()\n")
    new = ("        count = cleanup_pending()\n"
           "        release_low_space()  # first, so its failed cleanups are counted below\n")
    data = once(models, old, new).encode("utf-8")
    compile(data, "PB-O1.py", "exec")
    out = R2 / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    (out / "PB-O1.py").write_bytes(data)
    (out / "mutants.json").write_bytes((json.dumps([{
        "id": "PB-O1", "file": rel, "definition": "refresh_cleanup counts pending cleanups before releasing (reviewer pB, review-pb-r1/tools/prepare.py:58-63)",
        "rows": ["G13B-A-22"], "sha256": hashlib.sha256(data).hexdigest()}], ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print("ok", hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
