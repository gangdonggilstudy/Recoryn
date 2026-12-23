"""Reviewer mutants (3) of the candidate ai_bridge.py; each edit must match exactly once."""

import hashlib
import json
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/g11b-live-tick-defense")
SRC = UNIT / "candidate/src/recoryn/ui/ai_bridge.py"
OUT = UNIT / "review-root-r1/mutants"

MUTANTS = {
    # R1-M1: the live path runs BEFORE the selected-session sections (order of the normal
    # path changes; a selected-section exception still propagates after live ran).
    "R1-M1-order": [
        (
            "        try:\n            self._selected_tick()\n        finally:\n            self._live_tick()\n",
            "        self._live_tick()\n        self._selected_tick()\n",
        )
    ],
    # R1-M2: the once-per-state key drops the session (state = code only).
    "R1-M2-code-only-key": [
        (
            "            if self._live_hold != (session, code):\n",
            "            if self._live_hold is None or self._live_hold[1] != code:\n",
        )
    ],
    # R1-M3: the safe set also swallows TypeError (a programming error).
    "R1-M3-typeerror": [
        (
            "_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error)\n",
            "_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error, TypeError)\n",
        )
    ],
}


def main() -> None:
    text = SRC.read_text(encoding="utf-8")
    assert hashlib.sha256(text.encode()).hexdigest().startswith("1327f9e2")
    index = {}
    for name, edits in MUTANTS.items():
        body = text
        for old, new in edits:
            assert body.count(old) == 1, (name, old)
            body = body.replace(old, new)
        path = OUT / f"{name}.py"
        path.write_bytes(body.encode("utf-8"))
        compile(body, str(path), "exec")
        index[name] = {"sha256": hashlib.sha256(body.encode()).hexdigest(), "edits": edits}
    (OUT / "mutants.json").write_text(json.dumps(index, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({k: v["sha256"][:12] for k, v in index.items()}))


if __name__ == "__main__":
    main()
