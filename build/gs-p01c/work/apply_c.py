"""GS-P01c: BASE (2b8275a + X1 + GS-P01b candidates) main.py -> candidate.
Every replacement must match exactly once."""
import hashlib
import pathlib

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01c")
BASE = HERE / "run/base-lf/src/recoryn/ui/main.py"
OUT = HERE / "candidate/src/recoryn/ui/main.py"
text = BASE.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("89feac97"), "BASE (b candidate)"

FAIL = '"작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요."'
E = [
    ("from recoryn.app.power import PowerCoordinator\n",
     "from recoryn.app.power import PowerCoordinator\nfrom recoryn.app.recording import RecordingError\n"),
    ("from recoryn.domain import SessionState, StateConflict\n",
     "from recoryn.domain import SessionState, StateConflict, ValidationError\n"),
    ('_SELECTION_PENDING = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"\n',
     '''_SELECTION_PENDING = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"
# GD-09a alpha-M: the two closed deletion-history codes, matched by exact type and args.
_DELETION_CODES: tuple[tuple[type[Exception], str], ...] = (
    (ValidationError, "DELETION_HISTORY_UNAVAILABLE"),
    (StateConflict, "DELETE_HISTORY_CONFLICT"),
)


def _deletion_failure_code(error: Exception) -> str:
    """A refused deletion's closed code: the two exact matches, else Task.run's rule."""
    for kind, closed in _DELETION_CODES:
        if type(error) is kind and error.args == (closed,):
            return closed
    code = getattr(error, "code", None)
    if isinstance(error, (StateConflict, ValidationError, RecordingError)) and len(error.args) == 1:
        candidate = error.args[0]
        if isinstance(candidate, str) and candidate in Task.SAFE_CODES:
            code = candidate
    if not isinstance(code, str) or code not in Task.SAFE_CODES:
        code = "OPERATION_FAILED_MEDIA_PRESERVED"
    return code

'''),
    ("        layout.addWidget(self.warning)\n",
     '''        layout.addWidget(self.warning)
        # GS-P01c C-O1: the last completed operation's result; it never yields to alerts.
        self.operation_status = QLabel("")
        self.operation_status.setWordWrap(True)
        self.operation_status.setAccessibleName("작업 결과")
        layout.addWidget(self.operation_status)
'''),
    ("""            self.busy = False
            if done:
                done(result)
            if a11y.alive(self):  # deleteLater/GC can destroy the window while its task runs
""", """            self.busy = False
            if a11y.alive(self):  # C-O7 LT-B: a completed operation starts from no result
                self.operation_status.setText("")
            if done:
                done(result)
            if a11y.alive(self):  # deleteLater/GC can destroy the window while its task runs
"""),
    (f"            self.warning.setText({FAIL})\n",
     "            # C-O1/C-O2: the result area, and the warning unless an alert shows.\n"
     f"            self._announce({FAIL})\n"),
    ('            self.warning.setText("장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.")\n',
     '            self._announce("장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.")\n'),
    ('            self.warning.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")\n',
     '''            # GD-11a (b), the I2 exception: a started recording ends the old alert source.
            self.operation_status.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")
            self.warning.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")
'''),
    ("        self.warning.setText(_REFUSALS[code])\n        self.refresh_sessions()\n",
     "        self._announce(_REFUSALS[code])\n        self.refresh_sessions()\n"),
    ('''            self.warning.setText(
                "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다."
            )
''', '''            self._announce(
                "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다."
            )
'''),
    ('''            self.warning.setText(
                "이미 확정됨 · 건강 판정 보류 · 기존 확정 상태를 유지합니다."
''', '''            self._announce(
                "이미 확정됨 · 건강 판정 보류 · 기존 확정 상태를 유지합니다."
'''),
    ('''            export, lambda value: self.warning.setText("오디오 내보내기 완료: " + str(destination))
''', '''            export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))
'''),
    ('''            def delete() -> Any:
                self.ai_bridge.before_delete(session_id)
                if self.recorder.session_id == session_id:
                    # Release acknowledged capture/writer ownership before
                    # deleting the session metadata used by later UI polling.
                    self.recorder.close()
                    self.recorder.recording = None
                result = self.library.delete_session(session_id)
                return result, self._observe_pending()
''', '''            def delete() -> Any:
                try:
                    self.ai_bridge.before_delete(session_id)
                    if self.recorder.session_id == session_id:
                        # Release acknowledged capture/writer ownership before
                        # deleting the session metadata used by later UI polling.
                        self.recorder.close()
                        self.recorder.recording = None
                    result = self.library.delete_session(session_id)
                except Exception as error:  # noqa: BLE001 - GD-09a alpha-M: a result, re-queried
                    return {"failed": _deletion_failure_code(error)}, self._observe_pending()
                return result, self._observe_pending()
'''),
    ('''    def _delete_result(self, result: dict[str, Any], snapshot: tuple[str, Any], start: int) -> None:
        session_id = result["session_id"]
''', '''    def _delete_result(self, result: dict[str, Any], snapshot: tuple[str, Any], start: int) -> None:
        if "failed" in result:
            # C-O4b: the failure text in the result area (and the warning unless an alert
            # shows), then C-O3: re-query what the refused delete may have left behind.
            self._announce(
                "작업 실패: " + result["failed"] + " · 보존된 원본과 복구 정보를 확인하세요."
            )
            if self.recorder.recording is None:
                self._started_at = None
            if not self._closing_requested:
                self._adopt_pending(start, snapshot)
                self.refresh_sessions()
            self._update_controls()
            return
        session_id = result["session_id"]
'''),
    ('''        """A deletion result for the shared warning slot; recording/device alerts win."""
        if self._alert_text is not None and self.warning.text() == self._alert_text:
''', '''        """An operation result: always in the result area; the warning yields to alerts."""
        self.operation_status.setText(text)  # C-O6: written before the alert guard
        if self._alert_text is not None and self.warning.text() == self._alert_text:
'''),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
