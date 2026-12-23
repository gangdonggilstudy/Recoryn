"""p9 review R1 of G-P16b-1: derive a runner (BASE 8a11ecf + overlays) and write the sample mutants.

Overlay kinds: cand = the 5 candidate files; prod = candidate device_policy.py only (BASE tests,
for the 01b impact); tests = the 3 candidate tests + doc on the BASE product (for BASE FAIL).
Mutants are independent rewrites (exact-once edits) of the candidate device_policy.py.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REVIEW = HERE.parent
UNIT = REVIEW.parent
REPO = UNIT.parents[1]
SRC = "src/recoryn/app/device_policy.py"


def once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (old[:70], text.count(old))
    return text.replace(old, new)


def main() -> None:
    s = (REPO / "build/g-p13b-a/r2/work/run_tests.py").read_text(encoding="utf-8")
    s = once(s, '"""G-P13b-a r2 author runner (r1 runner, BASE 8a11ecf, r2 candidate): product + tests.',
             '"""p9 review runner for G-P16b-1 (BASE 8a11ecf + overlay kind cand|prod|tests).')
    s = once(s, 'UNIT = REPO / "build/g-p13b-a/r2"\n', 'UNIT = REPO / "build/g-p16b-1"\nOUT_ROOT = UNIT / "review-p9-r1"\n')
    s = once(s, 'TEST_RELS = (\n    "src/recoryn/models/_artifact_io.py",\n    "src/recoryn/ui/models.py",\n    "tests/unit/test_manual_models.py",\n    "tests/ui/test_manual_model_ui.py",\n)\n',
             'TEST_RELS = (\n    "src/recoryn/app/device_policy.py",\n    "tests/unit/test_device_policy.py",\n    "tests/integration/test_device_policy.py",\n    "tests/ui/test_device_policy_ui.py",\n)\n'
             'KINDS = {"cand": TEST_RELS, "prod": TEST_RELS[:1], "tests": TEST_RELS[1:]}\n')
    s = once(s, 'DOC_REL = "docs/testing/g13-manual-model-cases.md"\n', 'DOC_REL = "docs/testing/g16-device-policy-cases.md"\n')
    s = once(s, 'SRC_REL = "src/recoryn/models/_artifact_io.py"\n', 'SRC_REL = "src/recoryn/app/device_policy.py"\n')
    s = once(s, '    overlay = {rel: (UNIT / "candidate" / rel).read_bytes() for rel in TEST_RELS}\n',
             '    overlay = {rel: (UNIT / "candidate" / rel).read_bytes() for rel in KINDS[kind]}\n')
    s = once(s, '    if (UNIT / "candidate" / DOC_REL).exists():\n', '    if kind != "prod" and (UNIT / "candidate" / DOC_REL).exists():\n')
    s = once(s, '        assert rel in TEST_RELS[:2], rel\n', '        assert rel == SRC_REL, rel\n')
    s = once(s, '    out = UNIT / "runs" / label\n', '    out = OUT_ROOT / "runs" / label\n')
    s = once(s, 'f"rcy-p9-g13ba-r2-{label}"', 'f"rcy-p9-gp16b1-rv-{label}"')
    (HERE / "run.py").write_bytes(s.encode("utf-8"))

    cand = (UNIT / "candidate" / SRC).read_text(encoding="utf-8")
    mutants = [
        ("MP9-1", "R3-I1 removed: the first request keeps an unshown re-query adoption (rewrite of PM-49)",
         [("                if chain.requeried and not self._requery_shown:\n"
           "                    chain.revision = None  # adopted by a re-query the user has not seen\n",
           "                pass  # MP9-1\n")], "RR-41, RR-44"),
        ("MP9-2", "R3-02 removed: a non-browse explicit commit saves while LOADING (rewrite of PM-50)",
         [("        elif browse is None and self.state == LOADING:\n"
           "            return  # nothing observed yet and nothing browsed: Enter does not save\n", "")], "KC-18"),
        ("MP9-3", "R3-03 removed: reset only when the shown state is INVALID (rewrite of PM-51)",
         [("        return self.state == INVALID or (browse is not None and browse.shadow_state == INVALID)\n",
           "        return self.state == INVALID\n")], "KC-19, G16-N reset 12"),
        ("MP9-4", "own: a re-query answer that arrives while browsing is announced (R3-04 says announce=False)",
         [("                browse.shadow_policy = result.policy\n            browse.shadow_state = result.state\n            self._emit()\n            return\n",
           "                browse.shadow_policy = result.policy\n            browse.shadow_state = result.state\n            self._emit(announce=True)\n            return\n")], "RR-44 (announced)"),
        ("MP9-5", "own: an adopting re-query seen only in the browsing shadow counts as shown (N1 hole)",
         [("        if browse is not None:  # the file side only; the shown choice stays\n            if generation == browse.generation:\n",
           "        if browse is not None:  # the file side only; the shown choice stays\n            if adopted:\n                self._requery_shown = True\n            if generation == browse.generation:\n")], "RR-44"),
        ("MP9-6", "own: a reset keeps the unshown re-query adoption (R3-I1 skipped on the reset path only)",
         [("        self._browse = None  # the browsed choice replaces the damaged file\n        ticket, generation = self._begin_request()\n",
           "        self._browse = None  # the browsed choice replaces the damaged file\n        kept = self._chain.revision  # MP9-6\n        ticket, generation = self._begin_request()\n        self._chain.revision = kept\n")], "none expected (GP16B1-P9-01 gap)"),
    ]
    out = REVIEW / "mutants"
    out.mkdir(exist_ok=True)
    manifest = []
    for mid, title, edits, expect in mutants:
        text = cand
        for old, new in edits:
            text = once(text, old, new)
        data = text.encode("utf-8")
        compile(data, mid, "exec")
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "title": title, "expect": expect, "sha256": hashlib.sha256(data).hexdigest()})
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print("ok", [m["id"] for m in manifest])


if __name__ == "__main__":
    main()
