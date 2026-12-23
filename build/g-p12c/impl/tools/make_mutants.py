"""G-P12c (pA author): the mandatory 11 mutants of case-space.md section 6, the 2 recommended
ones (MG-AN, MG-KM) and MG-Q4 (the C2 notice written before the empty transcript's prompt).
Each span must occur exactly once in candidate/src/recoryn/ui/content.py.

usage: python -I make_mutants.py   -> build/g-p12c/impl/mutants/MG-*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g-p12c/impl")
FILE = "src/recoryn/ui/content.py"

MUTANTS: dict[str, dict[str, str]] = {
    "MG-A": {
        "old": "                except _UNREADABLE_ERRORS as error:\n"
        "                    # The worker already committed",
        "new": "                except () as error:\n"
        "                    # The worker already committed",
        "expect": "A INTENT/HISTORY/GONE/REAL/U-MOVED",
    },
    "MG-B": {
        "old": "        except _UNREADABLE_ERRORS as error:\n"
        '            shown = self.revision["revision_id"] if self.revision else None\n',
        "new": "        except () as error:\n"
        '            shown = self.revision["revision_id"] if self.revision else None\n',
        "expect": "B INTENT/HISTORY/GONE",
    },
    "MG-C": {
        "old": "        except _UNREADABLE_ERRORS as error:\n            if not same_session:\n",
        "new": "        except () as error:\n            if not same_session:\n",
        "expect": "C1, C2, D2, T, C3, text table",
    },
    "MG-D": {
        "old": "            active = self.store.active_transcript(self.session_id)\n"
        "        except _UNREADABLE_ERRORS as error:\n",
        "new": "            active = self.store.active_transcript(self.session_id)\n"
        "        except () as error:\n",
        "expect": "D INTENT/HISTORY",
    },
    "MG-E": {
        "old": "            except _UNREADABLE_ERRORS as error:\n"
        '                self._unreadable(error, self.status, "편집은 저장됐습니다 · ")\n',
        "new": "            except () as error:\n"
        '                self._unreadable(error, self.status, "편집은 저장됐습니다 · ")\n',
        "expect": "E INTENT/HISTORY/GONE",
    },
    "MG-F": {
        "old": "                    )\n"
        "            finally:\n"
        "                focus.restore(self.summary_candidates)\n"
        "\n"
        "        def failed(code: str) -> None:\n",
        "new": "                    )\n"
        "                focus.restore(self.summary_candidates)\n"
        "            finally:\n"
        "                pass\n"
        "\n"
        "        def failed(code: str) -> None:\n",
        "expect": "A-OUTSIDE (restore 0)",
    },
    "MG-R": {
        "old": "        # failed read never leaves a new session id over the previous session's content.\n"
        "        try:\n",
        "new": "        # failed read never leaves a new session id over the previous session's content.\n"
        "        self.session_id = session_id\n"
        "        try:\n",
        "expect": "C2-OUTSIDE (OBS-3)",
    },
    "MG-V": {
        "old": "            self.versions.setCurrentIndex(self.versions.findData(shown) if shown else -1)\n",
        "new": "            pass\n",
        "expect": "B INTENT/HISTORY/GONE (combo index)",
    },
    "MG-SC": {
        "old": "_UNREADABLE_ERRORS = (KeyError, StateConflict, ValidationError)\n",
        "new": "_UNREADABLE_ERRORS = (KeyError, ValidationError)\n",
        "expect": "INTENT and GONE rows (StateConflict)",
    },
    "MG-VE": {
        "old": "_UNREADABLE_ERRORS = (KeyError, StateConflict, ValidationError)\n",
        "new": "_UNREADABLE_ERRORS = (KeyError, StateConflict)\n",
        "expect": "HISTORY rows (ValidationError DHU)",
    },
    "MG-KE": {
        "old": "_UNREADABLE_ERRORS = (KeyError, StateConflict, ValidationError)\n",
        "new": "_UNREADABLE_ERRORS = (StateConflict, ValidationError)\n",
        "expect": "B-GONE, C3-MISSING-T, text table KeyError",
    },
    "MG-AN": {
        "old": "        area.setText(text)\n",
        "new": "        area.setText(text)\n        return\n",
        "expect": "every fault row (announced once)",
    },
    "MG-KM": {
        "old": '    if isinstance(error, KeyError):\n        return "missing"\n',
        "new": '    if isinstance(error, KeyError):\n        return "deleted"\n',
        "expect": "B-GONE, C3-MISSING-T, text table KeyError (no false deletion notice)",
    },
    "MG-Q4": {
        "old": "            if not same_session:\n"
        "                self._show_unavailable(session_id)\n"
        "            self._unreadable(error, self.status)  # after show_transcript(None) (Q4 a)\n",
        "new": "            self._unreadable(error, self.status)\n"
        "            if not same_session:\n"
        "                self._show_unavailable(session_id)\n",
        "expect": "C2 INTENT/HISTORY/GONE, C3, text table (status must not end on the prompt)",
    },
}


def main() -> None:
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    text = (STAGE / "candidate" / FILE).read_text("utf8")
    for name, mutant in MUTANTS.items():
        assert text.count(mutant["old"]) == 1, name
        record = {"file": FILE, **mutant}
        data = (json.dumps(record, indent=1, ensure_ascii=False) + "\n").encode("utf8")
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
