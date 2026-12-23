"""GS-P01a r2: PRIVR-01 helper-defect variants of the r2 candidate tests/ui/test_secret_lifetime_ui.py.

- attempt1:  settle_privacy replaced by the PRIVR-01 defective helper
             (build/priv-flaky-01/candidate-attempt1.py, sha256 70601593...)
- attempt1b: attempt1 plus the final helper's explicit retry before the first wait
             (same derivation as review-root-r1/work/make_variants_b.py)

Writes r2/work/helper-variants/test_secret_lifetime_ui.<name>.py and helper-variants.json.
The file keeps its module path when overlaid (run_tests.py --edit), so node IDs are unchanged.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
R2 = REPO / "build/gs-p01a/r2"
OUT = R2 / "work/helper-variants"
RETRY = (
    "    if not panel._closed and any(\n"
    '        view.scope.get("state") == "checking" for view in panel._views.values()\n'
    "    ):\n"
    "        panel._retry_scope_views()\n"
)
FIRST = "\n    spin_privacy(settled, timeout)\n"


def helper_block(text: str) -> str:
    start = text.index("def settle_privacy(")
    end = text.index("\n\n\ndef prepare_privacy(")
    return text[start:end]


def once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (old[:60], text.count(old))
    return text.replace(old, new)


def main() -> None:
    cand = (R2 / "candidate/tests/ui/test_secret_lifetime_ui.py").read_bytes().decode("utf-8")
    source = (REPO / "build/priv-flaky-01/candidate-attempt1.py").read_bytes()
    assert hashlib.sha256(source).hexdigest().startswith("70601593")
    attempt1_helper = helper_block(source.decode("utf-8"))
    assert attempt1_helper.count(FIRST) == 1
    attempt1b_helper = attempt1_helper.replace(FIRST, "\n" + RETRY + "    spin_privacy(settled, timeout)\n")
    variants = {
        "attempt1": once(cand, helper_block(cand), attempt1_helper),
        "attempt1b": once(cand, helper_block(cand), attempt1b_helper),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"source_sha256": hashlib.sha256(cand.encode("utf-8")).hexdigest()}
    for name, text in variants.items():
        data = text.encode("utf-8")
        assert b"\r" not in data
        path = OUT / f"test_secret_lifetime_ui.{name}.py"
        path.write_bytes(data)
        record[name] = {"path": str(path.relative_to(R2)), "sha256": hashlib.sha256(data).hexdigest()}
    (OUT / "helper-variants.json").write_bytes((json.dumps(record, indent=1) + "\n").encode("utf-8"))
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
