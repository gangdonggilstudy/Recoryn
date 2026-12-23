"""G11b-LIVE-TICK-DEFENSE r2 mutants (same ai_bridge.py as r1, plus reviewer R1-M1/R1-M2): single-span edits of the candidate ai_bridge.py (case-space section 5).

Writes work/mutants/<ID>.py and mutants.json (id, required, definition, sha256).
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

UNIT = Path("D:/project/Recoryn/build/g11b-live-tick-defense/r2")
CAND = UNIT / "candidate/src/recoryn/ui/ai_bridge.py"
CAND_SHA = "1327f9e2d96bfa3b7770cb55c46d7afd86a70abdaf10f1295f5bac835727c279"

DEFENSE = (
    "        try:\n"
    "            self._live_step(session)\n"
    "        except _LIVE_READ_ERRORS as error:\n"
    "            # G11b: hold this tick's provisional transcription and retry next tick;\n"
    "            # a refused read never leaves the tick (it would hide recording status).\n"
    "            code = (\n"
    '                "DELETION_HISTORY_UNAVAILABLE"\n'
    "                if isinstance(error, (ValidationError, StateConflict))\n"
    '                and error.args == ("DELETION_HISTORY_UNAVAILABLE",)\n'
    '                else "LIVE_READ_REFUSED"\n'
    "            )\n"
    "            if self._live_hold != (session, code):\n"
    "                self._live_hold = (session, code)\n"
    "                self.panel.job_status.setText(_LIVE_HOLD_TEXT[code])\n"
    "            return\n"
    "        self._live_hold = None\n"
)
ONCE = (
    "            if self._live_hold != (session, code):\n"
    "                self._live_hold = (session, code)\n"
    "                self.panel.job_status.setText(_LIVE_HOLD_TEXT[code])\n"
)
TICK = "        try:\n            self._selected_tick()\n        finally:\n            self._live_tick()\n"
SET = "self.panel.job_status.setText(_LIVE_HOLD_TEXT[code])"

MUTANTS = [
    ("ML-01", True, "_live_tick 방어 제거", DEFENSE,
     "        self._live_step(session)\n        self._live_hold = None\n"),
    ("ML-02", True, "잡는 예외를 ValidationError만으로 좁힘",
     "        except _LIVE_READ_ERRORS as error:\n", "        except ValidationError as error:\n"),
    ("ML-03", True, "잡는 예외를 Exception으로 넓힘",
     "_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error)\n",
     "_LIVE_READ_ERRORS = (Exception,)\n"),
    ("ML-04", True, "안내를 tick마다 씀", ONCE,
     "            self._live_hold = (session, code)\n"
     "            self.panel.job_status.setText(_LIVE_HOLD_TEXT[code])\n"),
    ("ML-05", True, "성공 tick에 상태를 지우지 않음",
     "            return\n        self._live_hold = None\n", "            return\n"),
    ("ML-06", True, "보류 대신 _live_blocked에 넣음(영구 차단)",
     "            return\n        self._live_hold = None\n",
     "            self._live_blocked.add(session)\n            return\n        self._live_hold = None\n"),
    ("ML-07", True, "tick의 finally 제거(앞 구간 예외 때 live 건너뜀)", TICK,
     "        self._selected_tick()\n        self._live_tick()\n"),
    ("ML-08", True, "앞 구간 예외까지 삼킴(try/except)", TICK,
     "        try:\n            self._selected_tick()\n        except Exception:\n"
     "            pass\n        self._live_tick()\n"),
    ("ML-09", False, "모든 거부를 H 문구로", SET,
     'self.panel.job_status.setText(_LIVE_HOLD_TEXT["DELETION_HISTORY_UNAVAILABLE"])'),
    ("ML-10", False, "안내에 str(error) 포함", SET,
     'self.panel.job_status.setText(_LIVE_HOLD_TEXT[code] + " · " + str(error))'),
]

REVIEWER = [
    ("ML-11", "R1-M1-order.py", "검토 R1-M1: tick에서 live를 먼저, 선택 구간을 나중에"),
    ("ML-12", "R1-M2-code-only-key.py", "검토 R1-M2: 보류 상태 key를 code만으로"),
]


def main() -> None:
    base = CAND.read_bytes()
    assert hashlib.sha256(base).hexdigest() == CAND_SHA
    text = base.decode("utf-8")
    out = UNIT / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for mid, required, definition, old, new in MUTANTS:
        assert text.count(old) == 1, (mid, text.count(old))
        data = text.replace(old, new, 1).encode("utf-8")
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "required": required, "definition": definition,
                         "sha256": hashlib.sha256(data).hexdigest()})
    for mid, src, definition in REVIEWER:
        data = (UNIT.parent / "review-root-r1/mutants" / src).read_bytes()
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "required": True, "definition": definition, "sha256": hashlib.sha256(data).hexdigest()})
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    for item in manifest:
        print(item["id"], item["required"], item["sha256"][:16])


if __name__ == "__main__":
    main()
