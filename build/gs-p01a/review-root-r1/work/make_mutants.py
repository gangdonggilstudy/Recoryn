"""Reviewer mutants RM-1..RM-7 of the candidate privacy.py (exact-once single-span edits).

Written independently from the author's make_mutants.py (not read before writing these spans).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/gs-p01a")
SRC = UNIT / "candidate/src/recoryn/ui/privacy.py"
OUT = UNIT / "review-root-r1/work/mutants"

TAIL = "        self._controls(kind).status.setText(self._show_scope(kind))\n"
MUTANTS = {
    # C-G4 / GD-04 A: the scope/data-kind handler keeps the cached view (cache not invalidated).
    "RM-1-cache-kept": (
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
        "        self._status_errors.pop(kind, None)\n" + TAIL,
    ),
    # C-G3b / GD-23 A: the scope/data-kind handler keeps the command nonce (stale reply applies).
    "RM-2-nonce-kept": (
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
    ),
    # C-G3: a selection generation change keeps the previous context's errors.
    "RM-3-select-errors-kept": (
        "            self._views.clear()\n"
        "            # G02B-01: an error belongs to the context it was raised in (C-G3).\n"
        "            self._status_errors.clear()\n",
        "            self._views.clear()\n",
    ),
    # C-G2: selection_pending leaves the status as it was.
    "RM-4-pending-status-missing": (
        "            control.scope_info.setText(\"선택 갱신 중 — 전송 불가\")\n"
        "            control.status.setText(_PENDING_STATUS)\n",
        "            control.scope_info.setText(\"선택 갱신 중 — 전송 불가\")\n",
    ),
    # C-G5: the scope/data-kind handler also invalidates the kind (plan + pending grant revocation).
    "RM-5-invalidate-kind": (
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self.backend.invalidate_kind(kind)\n"
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
    ),
    # C-G3 (T/D part): the scope/data-kind handler keeps the kind's error.
    "RM-6-scope-errors-kept": (
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self._status_errors.pop(kind, None)\n        self._views.pop(kind, None)\n" + TAIL,
        "        self._command_nonces[kind] = uuid.uuid4().hex\n"
        "        self._views.pop(kind, None)\n" + TAIL,
    ),
    # C-G2 second sentence: returning to the origin after pending does not re-render the status.
    "RM-7-origin-not-rerendered": (
        "            if changed or was_pending:\n",
        "            if changed:\n",
    ),
}


def main() -> None:
    text = SRC.read_bytes().decode("utf-8")
    assert b"\r\n" not in SRC.read_bytes()
    OUT.mkdir(parents=True, exist_ok=True)
    record = {"source": str(SRC), "source_sha256": hashlib.sha256(text.encode()).hexdigest(), "mutants": {}}
    for name, (old, new) in MUTANTS.items():
        assert text.count(old) == 1, (name, text.count(old))
        mutated = text.replace(old, new)
        path = OUT / f"{name}.py"
        path.write_bytes(mutated.encode("utf-8"))
        record["mutants"][name] = {
            "path": str(path),
            "sha256": hashlib.sha256(mutated.encode("utf-8")).hexdigest(),
            "removed_lines": old.count("\n") - new.count("\n"),
        }
    (OUT / "mutants.json").write_text(json.dumps(record, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
