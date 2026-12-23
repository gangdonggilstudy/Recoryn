"""G-P13b c-e (G13R-09 e): the real local model confirmation modal, answered by keyboard.

E 18 = role {Whisper, diarization} x answer {Yes, No, Esc} x during the modal {nothing,
another session selected, one window tick}. ``QMessageBox.question`` is never replaced
(the ``Modals`` capture trap, tests/ui/test_basis_a11y_ui.py:127): a timer answers the
product's own dialog inside its event loop with Tab+Space (Yes), Enter on the default (No)
or Escape. Expectations are hand-written from docs/testing/g13-manual-model-cases.md
section G-P13b-c-e. A fake CredentialVault backs the window (reads None, writes and
deletes fail). Synthetic bytes only: no weights, network, GPU or credential store.
"""

from __future__ import annotations

import inspect
import itertools
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest
import shiboken6
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QMessageBox

from recoryn.models import artifacts as art
from tests.ui.test_manual_model_ui import FILES, diarization_of, manifest, write

pytestmark = pytest.mark.ui

# Captured at import, before any row runs: every row checks the product still calls this.
REAL_QUESTION = QMessageBox.question
YES, NO = QMessageBox.StandardButton.Yes, QMessageBox.StandardButton.No

# Hand-written (ID, role, answer, during) table in product order (case-space section 1).
E_ROWS = [
    ("G13B-E-01", "whisper", "Yes", "none"),
    ("G13B-E-02", "whisper", "Yes", "session"),
    ("G13B-E-03", "whisper", "Yes", "tick"),
    ("G13B-E-04", "whisper", "No", "none"),
    ("G13B-E-05", "whisper", "No", "session"),
    ("G13B-E-06", "whisper", "No", "tick"),
    ("G13B-E-07", "whisper", "Esc", "none"),
    ("G13B-E-08", "whisper", "Esc", "session"),
    ("G13B-E-09", "whisper", "Esc", "tick"),
    ("G13B-E-10", "diarization", "Yes", "none"),
    ("G13B-E-11", "diarization", "Yes", "session"),
    ("G13B-E-12", "diarization", "Yes", "tick"),
    ("G13B-E-13", "diarization", "No", "none"),
    ("G13B-E-14", "diarization", "No", "session"),
    ("G13B-E-15", "diarization", "No", "tick"),
    ("G13B-E-16", "diarization", "Esc", "none"),
    ("G13B-E-17", "diarization", "Esc", "session"),
    ("G13B-E-18", "diarization", "Esc", "tick"),
]
E_CASES = [pytest.param(*row[1:], id=row[0]) for row in E_ROWS]

TITLE = "로컬 모델 사용 확인"
BEFORE = {
    "whisper": "상태: 조건 미확인 — 사용 권한 확인은 사용자 책임",
    "diarization": "상태: 미확인 — 확인 전에는 실행하지 않습니다",
}
AFTER_YES = {
    "whisper": "상태: 사용자 확인됨(이 실행 동안) — 출처 인증 아님"
    " · 새 요청부터 이 파일로 실행합니다",
    "diarization": "상태: 확인됨(이 실행 동안) — 고정 manifest 일치, 게시자 인증 아님"
    " · 새 요청부터 이 파일로 실행합니다",
}
NOT_CONFIRMED = "확인하지 않았습니다(아니요/Esc)."


def spin(app: QApplication, condition: Callable[[], bool], timeout: float = 30) -> None:
    deadline = time.monotonic() + timeout
    while not condition() and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(0.001)
    app.processEvents()
    assert condition()


class FakeVault:
    """The credential backend of every window here: nothing is read, written or deleted."""

    def read(self, key: str) -> bytes | None:
        return None

    def write(self, *args: Any) -> None:
        pytest.fail("no credential writes")

    def delete(self, *args: Any) -> None:
        pytest.fail("no credential deletion")


class RealModal:
    """Answers the one real QMessageBox the product opens, from the keyboard.

    A 5 ms timer started before the confirm key runs inside the modal's own event loop.
    ``during`` runs while the dialog is open. The dialog is closed even when a step fails,
    so a failing row never hangs; failures are re-raised by the row.
    """

    def __init__(self, answer: str, during: Callable[[], None] | None) -> None:
        self.answer, self.during = answer, during
        self.seen: list[dict[str, Any]] = []
        self.errors: list[BaseException] = []
        self.deadline = 0.0
        self.timer = QTimer()
        self.timer.setInterval(5)
        self.timer.timeout.connect(self._poll)

    def arm(self) -> None:
        self.deadline = time.monotonic() + 10
        self.timer.start()

    def stop(self) -> None:
        self.timer.stop()

    def _poll(self) -> None:
        box = QApplication.activeModalWidget()
        if not isinstance(box, QMessageBox):
            if time.monotonic() > self.deadline:
                self.timer.stop()
                self.errors.append(AssertionError("no modal question opened"))
            return
        self.timer.stop()
        yes, no = box.button(YES), box.button(NO)
        try:
            self.seen.append(
                {
                    "title": box.windowTitle(),
                    "buttons": box.standardButtons(),
                    "default_is_no": no is not None and box.defaultButton() is no,
                    "focus_is_no": no is not None and box.focusWidget() is no,
                }
            )
            if self.during is not None:
                self.during()
            if self.answer == "Yes":
                QTest.keyClick(box.focusWidget(), Qt.Key.Key_Tab)
                assert yes is not None and box.focusWidget() is yes, "Tab did not reach Yes"
                QTest.keyClick(yes, Qt.Key.Key_Space)
            elif self.answer == "No":
                QTest.keyClick(box.focusWidget(), Qt.Key.Key_Return)
            else:
                QTest.keyClick(box.focusWidget(), Qt.Key.Key_Escape)
        except BaseException as error:  # noqa: BLE001 - re-raised by the row
            self.errors.append(error)
        finally:
            if shiboken6.isValid(box) and box.isVisible():
                box.reject()


class World:
    """One shown MainWindow with two synthetic sessions and spies on every work path."""

    def __init__(self, root: Path, mp: pytest.MonkeyPatch) -> None:
        import recoryn.diarization as diarization
        import recoryn.security as security
        import recoryn.ui.ai_bridge as bridge_module
        from recoryn.security import CredentialVault
        from recoryn.storage import Library
        from recoryn.ui.main import MainWindow
        from tests.e2e.test_ai_workflow import recording

        self.vault = FakeVault()
        mp.setattr(
            security,
            "CredentialVault",
            lambda: CredentialVault(backend=self.vault, namespace="g13b"),
        )
        self.app = QApplication.instance() or QApplication([])
        self._library = Library(root / "library")
        self.library = self._library.__enter__()
        created = {recording(self.library), recording(self.library)}
        self.window = window = MainWindow(self.library)
        window.timer.stop()
        window.refresh_sessions()
        spin(self.app, lambda: window.sessions.count() == 2)
        self.order = [
            str(window.sessions.item(row).data(Qt.ItemDataRole.UserRole)) for row in range(2)
        ]
        assert set(self.order) == created
        window.show()
        window.tabs.setCurrentWidget(window.model_panel)
        self.service = window.ai_bridge._service()
        self.work: list[str] = []
        mp.setattr(bridge_module, "LocalSTTProcess", lambda *a, **k: self.work.append("stt"))
        mp.setattr(
            diarization,
            "LocalDiarizationProcess",
            lambda *a, **k: self.work.append("diarization"),
        )
        mp.setattr(
            self.service.runner, "submit", lambda *a, **k: self.work.append("dispatch") or True
        )
        self.rows = 0

    def idle(self) -> bool:
        window = self.window
        return not (
            window.busy
            or window._history_tasks
            or window._selection_tasks
            or window._selection_requested is not None
        )

    def settle(self) -> None:
        spin(self.app, self.idle)

    def reset(self) -> None:
        """A fresh run registry and confirmation display; session 0 selected and read."""
        self.rows += 1
        panel = self.window.model_panel
        panel.confirmations = art.ConfirmationRegistry()
        panel._confirm_snapshot = panel._confirm_key = None
        panel.confirm_ack.setChecked(False)
        panel.confirm_button.setEnabled(False)
        self.window.sessions.setCurrentRow(0)
        self.settle()
        assert self.window.selected_session() == self.order[0]
        assert self.window.tabs.currentWidget() is panel

    def close(self) -> None:
        self.window.close()
        spin(self.app, lambda: self.window._closing)
        self.window.deleteLater()
        self.app.processEvents()
        self._library.__exit__(None, None, None)


@pytest.fixture(scope="module")
def world(tmp_path_factory: pytest.TempPathFactory) -> Iterator[World]:
    mp = pytest.MonkeyPatch()
    value: World | None = None
    try:
        value = World(tmp_path_factory.mktemp("g13b-e"), mp)
        yield value
    finally:
        if value is not None:
            value.close()
        mp.undo()


def snapshot_for(world: World, base: Path, role: str) -> Any:
    if role == "whisper":
        return world.window.model_panel.model_snapshot(write(base / "whisper", FILES))
    return diarization_of(manifest(base / "diarization"))  # the user's pin = its sha256


@pytest.mark.parametrize(("role", "answer", "during"), E_CASES)
def test_the_real_confirmation_modal_records_only_an_explicit_yes(
    world: World, tmp_path: Path, role: str, answer: str, during: str
) -> None:
    # The product's own dialog, not a fake left by another module or helper.
    assert QMessageBox.question is REAL_QUESTION
    assert not inspect.isfunction(QMessageBox.question)
    window, panel, app = world.window, world.window.model_panel, world.app
    privacy = window.privacy_panel
    assert privacy.vault._backend is world.vault  # no real Credential Manager access
    world.reset()
    snapshot = snapshot_for(world, tmp_path, role)
    assert snapshot is not None
    panel.show_confirmation(snapshot)
    assert panel.confirm_status.text() == BEFORE[role]
    assert panel.confirm_button.isEnabled()
    panel.confirm_ack.setChecked(True)  # the responsibility check, before the modal
    registry = panel.confirmations
    epochs, nonces = dict(privacy._fact_epochs), dict(privacy._command_nonces)
    jobs = {session: world.service.jobs.list_for_session(session) for session in world.order}
    world.work.clear()

    def act() -> None:
        if during == "session":
            window.sessions.setCurrentRow(1)  # the real selection handler runs
        else:
            window._tick()  # one real window tick (an exception is a row failure)

    modal = RealModal(answer, None if during == "none" else act)
    modal.arm()
    try:
        QTest.keyClick(panel.confirm_button, Qt.Key.Key_Return)
        app.processEvents()
    finally:
        modal.stop()
    if modal.errors:
        raise modal.errors[0]
    assert len(modal.seen) == 1
    shown = modal.seen[0]
    assert shown["title"] == TITLE
    assert shown["buttons"] == YES | NO
    assert shown["default_is_no"] and shown["focus_is_no"]  # the real default is No
    assert panel.confirmations is registry
    recorded = registry.evidence(snapshot) is not None
    if answer == "Yes":
        assert recorded
        assert not panel.confirm_button.isEnabled()
        assert panel.confirm_status.text() == AFTER_YES[role]
    else:
        assert not recorded
        assert panel.confirm_button.isEnabled()
        assert panel.confirm_status.text() == NOT_CONFIRMED
    world.settle()
    assert window.selected_session() == world.order[1 if during == "session" else 0]
    # Recording a confirmation has no transfer-side effect: privacy facts, Jobs, work.
    assert dict(privacy._fact_epochs) == epochs
    assert dict(privacy._command_nonces) == nonces
    assert {s: world.service.jobs.list_for_session(s) for s in world.order} == jobs
    assert world.work == []


def test_declared_e_denominator() -> None:
    product = list(
        itertools.product(
            ("whisper", "diarization"), ("Yes", "No", "Esc"), ("none", "session", "tick")
        )
    )
    assert [row[1:] for row in E_ROWS] == product and len(product) == 2 * 3 * 3 == 18
    assert [row[0] for row in E_ROWS] == [f"G13B-E-{i:02d}" for i in range(1, 19)]
