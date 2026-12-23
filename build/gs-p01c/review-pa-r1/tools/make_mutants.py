"""GS-P01c review R1 (pA, non-author): my own spans for 5 of the 11 mandatory mutants, written
from the contract definitions (build/gs-p01-contract/r4/cases.md c.4), not from the author's
harness. Each span must occur exactly once in build/gs-p01c/candidate/src/recoryn/ui/main.py.

usage: python -I make_mutants.py -> review-pa-r1/mutants/*.json
"""

import hashlib
import json
from pathlib import Path

CANDIDATE = Path("D:/project/Recoryn/build/gs-p01c/candidate/src/recoryn/ui/main.py")
OUT = Path("D:/project/Recoryn/build/gs-p01c/review-pa-r1/mutants")
FILE = "src/recoryn/ui/main.py"

GUARD = (
    "        if self._alert_text is not None and self.warning.text() == self._alert_text:\n"
    "            return  # G05R-01: never hide frame-loss/device warnings behind deletion news\n"
)
WRITE = "        self.operation_status.setText(text)  # C-O6: written before the alert guard\n"

MUTANTS = {
    # c.4 MG10: _announce returns during an alert before writing the result area.
    "MG10": {"old": WRITE + GUARD, "new": GUARD + WRITE,
             "contract_rows": ["G05-A1-DONE", "G05-A1-PENDING-ROW", "G05-A1-PENDING-NOROW", "G05-A1-NOTFOUND"]},
    # c.4 MG11: the EXPORTED lambda writes the warning directly again.
    "MG11": {"old": 'export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))',
             "new": 'export, lambda value: self.warning.setText("오디오 내보내기 완료: " + str(destination))',
             "contract_rows": ["S1-EXPORTED-A1", "S1-EXPORTED-A0"]},
    # c.4 MO-4: the guard keeps only the `_alert_text is not None` test.
    "MO-4": {"old": "        if self._alert_text is not None and self.warning.text() == self._alert_text:\n",
             "new": "        if self._alert_text is not None:\n",
             "contract_rows": ["O1-K4-A3-F1", "O1-K4-A3-F2", "O1-K4-A3-F3", "O1-K4-A3-F4",
                               "O1-K1-A3-F1", "O1-K1-A3-F3", "O1-K1-A3-F4"]},
    # c.4 MO-7: drop the exact mapping of the two deletion-history codes.
    "MO-7": {"old": "    for kind, closed in _DELETION_CODES:\n",
             "new": "    for kind, closed in ():\n",
             "contract_rows": [f"O1-K1-{a}-{f}" for a in ("A0", "A1", "A2", "A3") for f in ("F3", "F4")]},
    # c.4 R05d: the NOT_FOUND branch writes the warning alone.
    "R05d": {"old": '            self._announce(_REFUSALS["NOT_FOUND"])\n',
             "new": '            self.warning.setText(_REFUSALS["NOT_FOUND"])\n',
             "contract_rows": ["G05-A1-NOTFOUND", "G05-A0-NOTFOUND"]},
}


def main() -> None:
    OUT.mkdir(exist_ok=True)
    text = CANDIDATE.read_text("utf8")
    for name, mutant in MUTANTS.items():
        assert text.count(mutant["old"]) == 1, name
        record = {"file": FILE, "old": mutant["old"], "new": mutant["new"],
                  "contract_rows": ["GSP01C-" + row for row in mutant["contract_rows"]]}
        data = (json.dumps(record, indent=1, ensure_ascii=False) + "\n").encode("utf8")
        (OUT / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
