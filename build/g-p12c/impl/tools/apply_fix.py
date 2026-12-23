"""G-P12c (pA author): apply the boundary edits to candidate/src/recoryn/ui/content.py.

usage: python -I apply_fix.py   (BASE LF sha asserted; every span replaced exactly once)
"""

import hashlib
from pathlib import Path

HERE = Path("D:/project/Recoryn/build/g-p12c/impl")
TARGET = HERE / "candidate/src/recoryn/ui/content.py"
BASE_SHA = "29c9978dc0cd0b7f"

EDITS = [
    # 1. the read boundary: exception set and three factual texts (Q2, Q7 conditions)
    (
        '_AREA_STATUSES = ("uncertain", "unreviewed")\n',
        '_AREA_STATUSES = ("uncertain", "unreviewed")\n'
        "# G-P12c (G12R-11): a GUI-thread slot or completion callback meets a deleted session, an\n"
        "# unverifiable deletion history or a vanished row as a fact on its own area, never as an\n"
        "# exception leaving the slot. The set is this file's existing read boundary (Q2).\n"
        "_UNREADABLE_ERRORS = (KeyError, StateConflict, ValidationError)\n"
        "_UNREADABLE_TEXT = {\n"
        '    "deleted": "이 세션은 삭제됐거나 삭제가 진행 중이라 내용을 다시 표시하지 못했습니다.",\n'
        '    "history": "삭제 이력을 확인할 수 없어 내용을 다시 표시하지 못했습니다.",\n'
        '    "missing": "이 세션이나 버전을 찾을 수 없습니다 · 목록이 바뀌었을 수 있습니다. 새로고침하세요.",\n'
        '    "unreadable": "지금 이 내용을 읽을 수 없어 다시 표시하지 못했습니다.",\n'
        "}\n"
        "# The text follows the code, not the class: the history refusal is a StateConflict on some\n"
        "# Library paths and a ValidationError on others, and a damaged revision or a closed store\n"
        "# is neither a deletion nor a history fact (no false deletion notice).\n"
        '_DELETED_CODES = frozenset({"Session has a deletion intent", "CONTENT_SESSION_DELETED"})\n'
        '_MISSING_CODES = frozenset({"CONTENT_SESSION_MISSING"})\n'
        "\n"
        "\n"
        "def _unreadable_reason(error: BaseException) -> str:\n"
        "    if isinstance(error, KeyError):\n"
        '        return "missing"\n'
        "    code = error.args[0] if error.args else None\n"
        '    if code == "DELETION_HISTORY_UNAVAILABLE":\n'
        '        return "history"\n'
        "    if isinstance(error, StateConflict) and code in _DELETED_CODES:\n"
        '        return "deleted"\n'
        "    if isinstance(error, StateConflict) and code in _MISSING_CODES:\n"
        '        return "missing"\n'
        '    return "unreadable"\n'
        "\n"
        "\n",
    ),
    # 2. C: read before any state change (Q3); a failed switch shows the new id empty (Q4)
    (
        "    def load(self, session_id: str) -> None:\n"
        "        if self.session_id != session_id:\n"
        '            self.show_ai_status(AIStatus("AI 대기 · 녹음 조작과 독립적으로 실행합니다."))\n'
        "        same_session = self.session_id == session_id\n",
        '    def _unreadable(self, error: BaseException, area: QLabel, prefix: str = "") -> None:\n'
        '        """Show, and announce once, why a GUI-thread read could not refresh this view."""\n'
        "        reason = _unreadable_reason(error)\n"
        "        text = prefix + _UNREADABLE_TEXT[reason]\n"
        "        area.setText(text)\n"
        "        # The kind and the once-per-screen rule of _candidate_unavailable's notice (G-P12b;\n"
        "        # the a11y kind table is a shared contract): the same refusal on the same screen\n"
        "        # is announced once, a different fact or a new screen is announced again.\n"
        "        self.announcer.announce(\n"
        '            "content",\n'
        "            area,\n"
        '            "SELECTION_CONFLICT",\n'
        "            text,\n"
        '            version=("unreadable", text, self.session_id, self.view_generation),\n'
        "        )\n"
        "\n"
        "    def _enter_session(self) -> None:\n"
        '        self.show_ai_status(AIStatus("AI 대기 · 녹음 조작과 독립적으로 실행합니다."))\n'
        "        self.view_generation += 1\n"
        "        self._browsed_summary = None\n"
        "        self._summary_focus_held = False\n"
        "        self._selected_summary_id = None\n"
        "        self._rendered_summary = None\n"
        '        self.announcer.advance("content")\n'
        "\n"
        "    def _show_unavailable(self, session_id: str) -> None:\n"
        '        """The newly listed session could not be read: hold its id, show nothing (Q4)."""\n'
        "        self._enter_session()\n"
        "        self.session_id = session_id\n"
        "        self._expected_active = None\n"
        "        self._candidate_snapshot = None\n"
        "        self._active_moved = False\n"
        "        self._loading = True\n"
        "        self.versions.clear()\n"
        "        self.summary_candidates.clear()\n"
        "        self._loading = False\n"
        "        self.show_transcript(None)\n"
        "        self._show_candidate(None)\n"
        "\n"
        "    def load(self, session_id: str) -> None:\n"
        "        same_session = self.session_id == session_id\n",
    ),
    (
        "            self._note_active(kept=True)\n"
        "            return\n"
        "        if not same_session:\n"
        "            self.view_generation += 1\n"
        "            self._browsed_summary = None\n"
        "            self._summary_focus_held = False\n"
        "            self._selected_summary_id = None\n"
        "            self._rendered_summary = None\n"
        '            self.announcer.advance("content")\n'
        "        viewed = self.revision if same_session else None\n"
        '        following_active = viewed is None or viewed["revision_id"] == self._expected_active\n'
        "        self.session_id = session_id\n"
        "        active = self.store.active_transcript(session_id)\n"
        '        self._expected_active = active["revision_id"] if active else None\n'
        "        displayed = active if following_active else viewed\n"
        "        listed = self.store.list_revisions(session_id)  # one listing per load\n",
        "            self._note_active(kept=True)\n"
        "            return\n"
        "        # G-P12c (Q3): every store read finishes before any panel state changes, so a\n"
        "        # failed read never leaves a new session id over the previous session's content.\n"
        "        try:\n"
        "            active = self.store.active_transcript(session_id)\n"
        "            listed = self.store.list_revisions(session_id)  # one listing per load\n"
        "            state = (\n"
        "                self.store.selection_state(session_id)\n"
        '                if callable(getattr(self.store, "selection_state", None)) and not self._confirming\n'
        "                else None\n"
        "            )\n"
        "        except _UNREADABLE_ERRORS as error:\n"
        "            if not same_session:\n"
        "                self._show_unavailable(session_id)\n"
        "            self._unreadable(error, self.status)  # after show_transcript(None) (Q4 a)\n"
        "            return\n"
        "        if not same_session:\n"
        "            self._enter_session()\n"
        "        viewed = self.revision if same_session else None\n"
        '        following_active = viewed is None or viewed["revision_id"] == self._expected_active\n'
        "        self.session_id = session_id\n"
        '        self._expected_active = active["revision_id"] if active else None\n'
        "        displayed = active if following_active else viewed\n",
    ),
    (
        "        self._refresh_candidates(\n"
        '            [item for item in listed if item.get("revision_type") == "summary"]\n'
        "        )\n",
        "        self._refresh_candidates(\n"
        '            [item for item in listed if item.get("revision_type") == "summary"], state=state\n'
        "        )\n",
    ),
    (
        "    def _refresh_candidates(self, candidates: list[dict[str, Any]] | None = None) -> None:\n",
        "    def _refresh_candidates(\n"
        "        self,\n"
        "        candidates: list[dict[str, Any]] | None = None,\n"
        "        *,\n"
        "        state: dict[str, Any] | None = None,\n"
        "    ) -> None:\n",
    ),
    (
        "        state = self.store.selection_state(session_id)\n"
        '        self._selected_summary_id = state["summary_id"]\n',
        "        if state is None:\n"
        "            state = self.store.selection_state(session_id)\n"
        '        self._selected_summary_id = state["summary_id"]\n',
    ),
    # 3. A: the refresh is bounded; the focus always returns once (finally)
    (
        "        def done(selected: bool) -> None:\n"
        "            if self.session_id != session_id or self.view_generation != generation:\n"
        "                return  # an old session's callback changes nothing on the new screen\n"
        "            if not selected:\n"
        "                self.candidate_info.setText(\n"
        '                    "선택 충돌 — 다른 선택·전사·설정 변경이 있었습니다. 다시 조회한 뒤 선택하세요."\n'
        "                )\n"
        "                self.announcer.announce(\n"
        '                    "content",\n'
        "                    self.candidate_info,\n"
        '                    "SELECTION_CONFLICT",\n'
        '                    "요약 선택 충돌 · 다시 조회 후 선택",\n'
        '                    version=("conflict", target, snapshot),\n'
        "                )\n"
        "            self._browsed_summary = None\n"
        "            self._summary_focus_held = False\n"
        "            self._refresh_candidates()\n"
        "            focus.restore(self.summary_candidates)\n",
        "        def done(selected: bool) -> None:\n"
        "            if self.session_id != session_id or self.view_generation != generation:\n"
        "                return  # an old session's callback changes nothing on the new screen\n"
        "            try:\n"
        "                if not selected:\n"
        "                    self.candidate_info.setText(\n"
        '                        "선택 충돌 — 다른 선택·전사·설정 변경이 있었습니다. '
        '다시 조회한 뒤 선택하세요."\n'
        "                    )\n"
        "                    self.announcer.announce(\n"
        '                        "content",\n'
        "                        self.candidate_info,\n"
        '                        "SELECTION_CONFLICT",\n'
        '                        "요약 선택 충돌 · 다시 조회 후 선택",\n'
        '                        version=("conflict", target, snapshot),\n'
        "                    )\n"
        "                self._browsed_summary = None\n"
        "                self._summary_focus_held = False\n"
        "                try:\n"
        "                    self._refresh_candidates()\n"
        "                except _UNREADABLE_ERRORS as error:\n"
        "                    # The worker already committed (or refused) the selection itself.\n"
        "                    self._unreadable(\n"
        "                        error,\n"
        "                        self.candidate_info,\n"
        '                        "요약 선택은 저장됐습니다 · " if selected else "",\n'
        "                    )\n"
        "            finally:\n"
        "                focus.restore(self.summary_candidates)\n",
    ),
    # 4. B: a failed version read keeps the combo on the transcript still shown
    (
        "    def _version_changed(self, index: int) -> None:\n"
        "        if not self._loading and index >= 0:\n"
        "            self.show_transcript(self.store.transcript(self.versions.itemData(index)))\n",
        "    def _version_changed(self, index: int) -> None:\n"
        "        if self._loading or index < 0:\n"
        "            return\n"
        "        try:\n"
        "            revision = self.store.transcript(self.versions.itemData(index))\n"
        "        except _UNREADABLE_ERRORS as error:\n"
        '            shown = self.revision["revision_id"] if self.revision else None\n'
        "            self._loading = True\n"
        "            self.versions.setCurrentIndex(self.versions.findData(shown) if shown else -1)\n"
        "            self._loading = False\n"
        "            self._unreadable(error, self.status)\n"
        "            return\n"
        "        self.show_transcript(revision)\n",
    ),
    # 5. D: no selection operation starts without its expectation (D2 completion is load)
    (
        "        active = self.store.active_transcript(self.session_id)\n"
        '        expected = active["revision_id"] if active else None\n'
        '        session_id, revision_id = self.session_id, self.revision["revision_id"]\n',
        "        try:\n"
        "            active = self.store.active_transcript(self.session_id)\n"
        "        except _UNREADABLE_ERRORS as error:\n"
        "            self._unreadable(error, self.status)\n"
        "            return\n"
        '        expected = active["revision_id"] if active else None\n'
        '        session_id, revision_id = self.session_id, self.revision["revision_id"]\n',
    ),
    # 6. E: the edit is committed; its re-display reads first and is bounded
    (
        "            if self.session_id != session_id:\n"
        "                return\n"
        "            self.load(session_id)\n"
        "            # Even a CAS-losing edit is a preserved candidate, visible to its\n"
        "            # author rather than silently replaced by the newer active result.\n"
        "            self.show_transcript(self.store.transcript(value))\n"
        "            selected = self.store.active_transcript(session_id)\n",
        "            if self.session_id != session_id:\n"
        "                return\n"
        "            try:  # the session-level read first: a deleted session says so (not KeyError)\n"
        "                selected = self.store.active_transcript(session_id)\n"
        "                edited = self.store.transcript(value)\n"
        "            except _UNREADABLE_ERRORS as error:\n"
        '                self._unreadable(error, self.status, "편집은 저장됐습니다 · ")\n'
        "                return\n"
        "            self.load(session_id)\n"
        "            # Even a CAS-losing edit is a preserved candidate, visible to its\n"
        "            # author rather than silently replaced by the newer active result.\n"
        "            self.show_transcript(edited)\n",
    ),
]


def main() -> None:
    data = TARGET.read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(BASE_SHA), "BASE content.py expected"
    text = data.decode("utf8")
    for old, new in EDITS:
        assert text.count(old) == 1, old[:80]
        text = text.replace(old, new)
    assert "\r" not in text
    TARGET.write_bytes(text.encode("utf8"))
    print(hashlib.sha256(text.encode("utf8")).hexdigest(), text.count("\n"))


if __name__ == "__main__":
    main()
