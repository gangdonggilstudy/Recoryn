"""FIX-R18 (pA author): the 3 mutants of fix-r18/case-space.md 7.1-7.2 (+ CONTROL is the run
without --mutant). Each span must occur exactly once in fix-r18/candidate.

usage: python -I make_r18_mutants.py   -> fix-r18/mutants/MR*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r18")
DB = "src/recoryn/storage/_library_db.py"

MUTANTS = {
    "MR15": {
        "file": DB,
        "old": '_PLAIN_READ_HEADS = ("SELECT", "WITH", "VALUES", "BEGIN", "COMMIT", "END", "ROLLBACK")',
        "new": '_PLAIN_READ_HEADS = ("SELECT", "WITH", "VALUES", "EXPLAIN", "BEGIN", "COMMIT", "END", "ROLLBACK")',
        "expect": "RP-C05 (EXPLAIN loan/view kept idle)",
    },
    "MR16a": {
        "file": DB,
        "old": "        self.reusable = False\n        return self._check()\n",
        "new": "        return self._check()\n",
        "expect": "lane-audit operational R close (a _raw() reader kept idle)",
    },
    "MR16b": {
        "file": DB,
        "old": "            for connection in idle:\n                try:\n                    connection.close()\n",
        "new": "            for connection in ():\n                try:\n                    connection.close()\n",
        "expect": "lane-audit close phase (idle readers left open); RP-E04",
    },
}


def main() -> None:
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    text = (STAGE / "candidate" / DB).read_text("utf8")
    for name, mutant in MUTANTS.items():
        assert text.count(mutant["old"]) == 1, name
        data = (json.dumps(mutant, indent=1, ensure_ascii=False) + "\n").encode("utf8")
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
