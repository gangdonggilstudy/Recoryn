"""FIX-R20 (pA author): the mutants of fix-r20/case-space.md 9.2 (MR20-P1..P8) and 9.3
(MR20-S1, S2). CONTROL is the run without --mutant. Each span occurs exactly once.

usage: python -I make_r20_mutants.py   -> fix-r20/mutants/MR20-*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r20")
LIB = "src/recoryn/storage/library.py"
G05 = "tests/property/test_pending_deletion_case_space.py"

MUTANTS = {
    "MR20-P1": {
        "file": LIB,
        "old": "        memo = self._health_verified\n        if (\n            memo is None\n",
        "new": "        memo = self._health_verified\n        if memo is not None:\n"
        "            return memo\n        if (\n            memo is None\n",
        "expect": "P2-P6 (always reused)",
    },
    "MR20-P2": {
        "file": LIB,
        "old": "            or memo.version != self._history_version\n",
        "new": "",
        "expect": "P3",
    },
    "MR20-P3": {
        "file": LIB,
        "old": "            or not memo.settled\n",
        "new": "",
        "expect": "P4",
    },
    "MR20-P4": {
        "file": LIB,
        "old": "            or memo.epoch != self._published_observation\n",
        "new": "",
        "expect": "P5",
    },
    "MR20-P5": {
        "file": LIB,
        "old": "            or memo.journal is not self._intent_journal\n",
        "new": "",
        "expect": "P6",
    },
    "MR20-P6": {
        "file": LIB,
        "old": "                            self._verified_health_index() is verified\n"
        "                            and verified.journal is not None\n",
        "new": "                            verified.journal is not None\n",
        "expect": "P7",
    },
    "MR20-P7": {
        "file": LIB,
        "old": "                            and verified.journal.get(session_id) == expected\n",
        "new": "",
        "expect": "P8",
    },
    "MR20-P8": {
        "file": LIB,
        "old": "                            self._health_verified = observed\n",
        "new": "                            pass\n",
        "expect": "P1 (nothing is ever reused)",
    },
    "MR20-S1": {
        "file": G05,
        "old": "    return indexes if shard is None else indexes[shard::DEPTH4_SHARDS]\n",
        "new": "    return indexes if shard is None else indexes[shard::3]\n",
        "expect": "partition census (overlap)",
    },
    "MR20-S2": {
        "file": G05,
        "old": "    return indexes if shard is None else indexes[shard::DEPTH4_SHARDS]\n",
        "new": "    return indexes if shard is None else indexes[shard::5]\n",
        "expect": "partition census (a trace left out)",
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
