"""G11b-LIVE-TICK-DEFENSE: build the candidate ai_bridge.py from main ddbb909 with exact-once edits."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g11b-live-tick-defense"
REL = "src/recoryn/ui/ai_bridge.py"

EDITS: list[tuple[str, str]] = [
    ("import hashlib\nimport threading\n", "import hashlib\nimport sqlite3\nimport threading\n"),
    (
        "from recoryn.domain import AudioFormat, StateConflict\n",
        "from recoryn.domain import AudioFormat, StateConflict, ValidationError\n",
    ),
    (
        "class DesktopAI:\n",
        "# G11b (X-1 secondary defense): what the recording-time live path may be refused by.\n"
        "_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error)\n"
        "_LIVE_HOLD_TEXT = {\n"
        '    "DELETION_HISTORY_UNAVAILABLE": "삭제 이력 확인 불가 · 임시 전사 보류",\n'
        '    "LIVE_READ_REFUSED": "세션 상태 확인 불가 · 임시 전사 보류",\n'
        "}\n"
        "\n"
        "\n"
        "class DesktopAI:\n",
    ),
    (
        "        self._live_nonces: dict[str, str] = {}\n",
        "        self._live_nonces: dict[str, str] = {}\n"
        "        self._live_hold: tuple[str, str] | None = None  # (session, code) shown once\n",
    ),
    (
        "    def tick(self) -> None:\n        self._name_policy_control()\n",
        "    def tick(self) -> None:\n"
        "        # G11b: the live path runs even when a selected-session section fails; that\n"
        "        # failure still propagates (MainWindow isolates the whole AI tick, X1).\n"
        "        try:\n"
        "            self._selected_tick()\n"
        "        finally:\n"
        "            self._live_tick()\n"
        "\n"
        "    def _selected_tick(self) -> None:\n"
        "        self._name_policy_control()\n",
    ),
    (
        "                    )\n        self._live_tick()\n\n    def _with_resources(",
        "                    )\n\n    def _with_resources(",
    ),
    (
        "            or session in self._live_blocked\n"
        "        ):\n"
        "            return\n"
        "        from recoryn.domain import SessionState\n",
        "            or session in self._live_blocked\n"
        "        ):\n"
        "            return\n"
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
        "\n"
        "    def _live_step(self, session: str) -> None:\n"
        "        from recoryn.domain import SessionState\n",
    ),
]


def main() -> None:
    base = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"ddbb909:{REL}"],
        capture_output=True,
        check=True,
    ).stdout
    text = base.decode("utf-8")
    assert "\r" not in text
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:70], text.count(old))
        text = text.replace(old, new)
    out = UNIT / "candidate" / REL
    out.parent.mkdir(parents=True, exist_ok=True)
    data = text.encode("utf-8")
    out.write_bytes(data)
    print(hashlib.sha256(base).hexdigest()[:16], "->", len(data), hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
