"""attempt1b: the PRIVR-01 defective predicate (cache present + sent == desired, global CHECKING
exception) with the final helper's order of driving the explicit retry before the first wait.
Reviewer variant for GPA-R1 (:869 discriminating power). Writes variants/test_rv869_*_attempt1b.py."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

V = Path("D:/project/Recoryn/build/gs-p01a/review-root-r1/work/variants")
RETRY = (
    "    if not panel._closed and any(\n"
    "        view.scope.get(\"state\") == \"checking\" for view in panel._views.values()\n"
    "    ):\n"
    "        panel._retry_scope_views()\n"
)
FIRST = "\n    spin_privacy(settled, timeout)\n"
record = {}
for name in ("base_attempt1", "cand_attempt1", "refresh_attempt1"):
    text = (V / f"test_rv869_{name}.py").read_bytes().decode("utf-8")
    start = text.index("def settle_privacy(")
    end = text.index("\n\n\ndef prepare_privacy(")
    block = text[start:end]
    assert block.count(FIRST) == 1
    new_block = block.replace(FIRST, "\n" + RETRY + "    spin_privacy(settled, timeout)\n")
    out = text[:start] + new_block + text[end:]
    path = V / f"test_rv869_{name}b.py"
    path.write_bytes(out.encode("utf-8"))
    record[name + "b"] = {"path": str(path), "sha256": hashlib.sha256(out.encode()).hexdigest()}
(V / "variants-b.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
print(json.dumps(record, indent=1))
