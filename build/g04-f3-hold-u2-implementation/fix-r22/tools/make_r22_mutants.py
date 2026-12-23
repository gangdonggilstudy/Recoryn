"""FIX-R22 (pA author): M-P9 and M-P10 with pB's own spans (recheck-r11-evidence/prepare.py
67-73) and M-T1 (the T1 assertion deleted). Each span must occur exactly once.

usage: python -I make_r22_mutants.py   -> fix-r22/mutants/*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r22")
LIB = "src/recoryn/storage/library.py"
G17 = "tests/integration/test_append_durability_crash.py"

MUTANTS = {
    "M-P9": {
        "file": LIB,
        "old": "            or memo.journal is None\n            or self._intent_failure is not None\n",
        "new": "            or self._intent_failure is not None\n",
        "expect": "R20-P9",
    },
    "M-P10": {
        "file": LIB,
        "old": "        try:\n            if memo.stamp != self._journal_stamp():\n                return None\n"
        "        except (ValueError, OSError):\n            return None\n        return memo\n",
        "new": "        if memo.stamp != self._journal_stamp():\n            return None\n        return memo\n",
        "expect": "R20-P10",
    },
    "M-T1": {
        "file": G17,
        "old": '            assert info["records"] == [], T1_REFUSAL\n',
        "new": "",
        "expect": "G17-T1-NEG journal, pcm",
    },
}


def main() -> None:
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    for name, mutant in MUTANTS.items():
        text = (STAGE / "candidate" / mutant["file"]).read_text("utf8")
        assert text.count(mutant["old"]) == 1, name
        data = (json.dumps(mutant, indent=1, ensure_ascii=False) + "\n").encode("utf8")
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
