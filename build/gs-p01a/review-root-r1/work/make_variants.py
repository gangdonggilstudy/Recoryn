"""Reviewer variants of tests/ui/test_secret_lifetime_ui.py for the :869 question (GPA-R1 review).

- baseline:        BASE file (original line 869) under another module name
- candline:        candidate file (adopted line 869) under another module name
- base_attempt1:   BASE file whose settle_privacy is the PRIVR-01 defective helper (70601593)
- cand_attempt1:   candidate file whose settle_privacy is the PRIVR-01 defective helper
- refresh:         candidate file; the :869 test re-requests the same scope (refresh) instead of a
                   scope change, so the stale cache the regression needs still exists (final helper)
- refresh_attempt1: refresh variant with the PRIVR-01 defective helper
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p01a"
OUT = UNIT / "review-root-r1/work/variants"
REL = "tests/ui/test_secret_lifetime_ui.py"


def helper_block(text: str) -> str:
    start = text.index("def settle_privacy(")
    end = text.index("\n\n\ndef prepare_privacy(")
    return text[start:end]


def once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, (old, text.count(old))
    return text.replace(old, new)


def main() -> None:
    base = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"ddbb909:{REL}"],
        capture_output=True,
        check=True,
    ).stdout.decode("utf-8")
    cand = (UNIT / "candidate" / REL).read_bytes().decode("utf-8")
    attempt1_src = (REPO / "build/priv-flaky-01/candidate-attempt1.py").read_bytes().decode("utf-8")
    assert hashlib.sha256(attempt1_src.encode()).hexdigest().startswith("70601593")
    attempt1 = helper_block(attempt1_src)
    assert helper_block(base) == helper_block(cand)

    old_drive = (
        '            panel.controls["stt"].scope.setCurrentIndex(0)\n'
        '            assert panel._desired_views["stt"] != previous_intent\n'
        '            assert "stt" not in panel._views  # GD-04 A (C-G4): a scope change drops the cached view\n'
    )
    new_drive = (
        '            panel._action("stt", "refresh")\n'
        '            assert panel._desired_views["stt"] == previous_intent\n'
        '            assert panel._views["stt"] is previous_view\n'
    )
    refresh = once(cand, old_drive, new_drive)
    variants = {
        "baseline": base,
        "candline": cand,
        "base_attempt1": once(base, helper_block(base), attempt1),
        "cand_attempt1": once(cand, helper_block(cand), attempt1),
        "refresh": refresh,
        "refresh_attempt1": once(refresh, helper_block(refresh), attempt1),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    record = {}
    for name, text in variants.items():
        path = OUT / f"test_rv869_{name}.py"
        data = text.encode("utf-8")
        assert b"\r\n" not in data
        path.write_bytes(data)
        record[name] = {"path": str(path), "sha256": hashlib.sha256(data).hexdigest()}
    (OUT / "variants.json").write_text(json.dumps(record, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(record, indent=1))


if __name__ == "__main__":
    main()
