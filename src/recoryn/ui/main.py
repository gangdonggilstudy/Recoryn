"""Local-first desktop. Device capture begins only on the user's Record action."""

from __future__ import annotations

import math
import os
import sqlite3
import sys
import time
from collections.abc import Callable, Mapping
from dataclasses import replace
from pathlib import Path
from typing import Any, NamedTuple

from PySide6.QtCore import QSignalBlocker, Qt, QThreadPool, QTimer, Signal
from PySide6.QtGui import QAction, QCloseEvent, QFocusEvent, QKeyEvent, QKeySequence, QWheelEvent
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSplitter,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from recoryn.app.desktop import DesktopRecorder, TrackSelection
from recoryn.app.device_policy import (
    CONFLICT,
    FUTURE_VERSION,
    INVALID,
    LABELS,
    SAVE_FAILED,
    UNAVAILABLE,
    DevicePolicyStore,
    PolicyController,
    PolicyView,
)
from recoryn.app.device_policy import label as policy_label
from recoryn.app.history import HistoryAuditCoordinator, HistoryAuditRequest
from recoryn.app.library_view import PAGE_LIMIT, PageRequest, SessionPageView
from recoryn.app.power import PowerCoordinator
from recoryn.app.recording import RecordingError
from recoryn.app.recovery import (
    directory_only_lines,
    finalize_lines,
    recovery_view,
    unfinished_notice,
)
from recoryn.app.status import (
    CLOSE_RESOLVED,
    PAUSE_RESOLVED,
    PAUSE_STOP_RESOLVED,
    RETRY_CODES,
    START_FAILURE_PAUSE_RESOLVED,
    START_FAILURE_STOP_RESOLVED,
    START_RETRY_ACK_RESOLVED,
    START_RETRY_RESOLVED,
    STOP_RESOLVED,
    failure_text,
)
from recoryn.domain import SessionState, StateConflict, ValidationError
from recoryn.maintenance import ControlReason, control_reason
from recoryn.storage import Library
from recoryn.storage._safe import StorageRootRejected
from recoryn.ui import a11y
from recoryn.ui.tasks import Task

# Refusals shown as their own message; the session and its media stay unchanged.
# The one safe read-failure set: StateConflict and ValidationError are ValueErrors.
_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = (KeyError, ValueError, OSError, sqlite3.Error)
_SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
# GS-P11b session page status (literal oracle in gs11-deletion-history-scale-cases.md §21.2).
PAGE_LOADING = "세션 목록 확인 중"
PAGE_HISTORY = "삭제 이력 확인 불가 — 검사/수선 필요"
PAGE_FAILED = "세션 목록을 확인하지 못했습니다"
PAGE_KEPT = " · 표시된 목록은 마지막 확인 결과(미확인)"
PAGE_NONE = " · 세션 목록 미확인"
PAGE_RETRY = " · ‘새로고침’으로 다시 확인하세요"
_SELECTION_PENDING = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"
# DEF-GS01-R9S: neither storage nor recorder memory says pause or resume; nothing starts.
_PAUSE_UNKNOWN = (
    "녹음 상태를 확인하지 못해 일시정지·재개를 하지 않았습니다 · 새로고침한 뒤 다시 시도하세요."
)


class WarningTag(NamedTuple):
    """UI-STATUS-WORDING W0: what the warning slot shows and the write number."""

    kind: str
    action: str | None
    code: str | None
    text: str
    seq: int


_PAUSE_ACTIONS = frozenset({"pause", "suspend"})
_W5_ACTIONS = frozenset({"resume", "stop", "start"})  # user actions that end the guidance


def _resolution(prior: str | None, now: str) -> str | None:
    """W3: the same control action retried (a paused failure may end by a stop)."""
    if prior in _PAUSE_ACTIONS and now in _PAUSE_ACTIONS:
        return PAUSE_RESOLVED
    if now == "stop" and prior == "stop":
        return STOP_RESOLVED
    if now == "stop" and prior in _PAUSE_ACTIONS:
        return PAUSE_STOP_RESOLVED
    return None


# UI-STALE-WARNING W8 (docs/testing/ui-stale-warning-cases.md §2.1): the success that settles a
# start failure. The media-preserved failure paused and released its sources before it was
# raised; the ack-pending one is resolved only behind the stop-acknowledgement fact gate.
_START_MEDIA_PRESERVED = "CAPTURE_START_FAILED_MEDIA_PRESERVED"
_START_ACK_PENDING = "CAPTURE_START_FAILED_ACK_PENDING"
_W8_MEDIA_PRESERVED = {"resume": START_RETRY_RESOLVED, "stop": START_FAILURE_STOP_RESOLVED}
_W8_ACK_PENDING = {
    "pause": START_FAILURE_PAUSE_RESOLVED,
    "suspend": START_FAILURE_PAUSE_RESOLVED,
    "resume": START_RETRY_ACK_RESOLVED,
    "stop": START_FAILURE_STOP_RESOLVED,
}


def _stale_resolution(
    start: WarningTag, action: str, w2_clean: bool, ack_settled: Callable[[], bool]
) -> str | None:
    """W8: the text that replaces a start failure after this success, or None (keep it).

    ``w2_clean`` is W2 (nothing was written since the operation began); ``ack_settled`` is
    read only for an ack-pending start failure whose action is in its table."""
    if not w2_clean or start.kind != "failure":
        return None
    if start.code == _START_MEDIA_PRESERVED:
        return _W8_MEDIA_PRESERVED.get(action)
    if start.code == _START_ACK_PENDING:
        text = _W8_ACK_PENDING.get(action)
        if text is not None and ack_settled():
            return text
    return None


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


_REFUSALS = {
    "INSPECTION_UNSAFE": "검사할 수 없음: 해당 세션 폴더의 링크·하드 링크를 제거한 뒤 새로고침하세요. 외부 경로는 열지 않았으며 복구·확정을 보류했습니다.",
    "INSPECTION_UNAVAILABLE": "검사할 수 없음: 해당 세션 폴더의 접근 권한과 저장 장치 연결을 확인한 뒤 새로고침하세요. 복구·확정을 보류했습니다.",
    "SESSION_LIVE": "녹음 중인 세션은 정지 후 복구하거나 확정할 수 있습니다.",
    "DELETE_PENDING": "삭제 요청이 있는 세션입니다. 확정하지 않았습니다.",
    "STALE_SESSION_VERSION": "세션 상태가 바뀌었습니다. 목록을 새로 고쳤으니 다시 확인하세요.",
    "NOT_FOUND": "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다.",
}
# Current reasons for a pending deletion and this run's retry results (closed codes).
_DELETION_REASONS = {
    "SESSION_LIVE": "녹음 중인 세션 · 정지 확인 대기",
    "ACTIVE_READER_OR_WRITER": "로컬 reader/writer 종료 확인 대기",
    "SESSION_OPERATION_IN_PROGRESS": "복구·확정 작업 종료 대기",
    "JOURNAL_REPAIR_REQUIRED": "삭제 기록 보강 필요",
    "CATALOG_CLEANUP_REQUIRED": "삭제 기록 확인/정리 대기",
    "RETRY_REQUIRED": "재시도 필요 · 이전 제거 실패 사유는 보존되지 않음",
    "MEDIA_REMOVAL_FAILED": "원본 파일 제거 실패",
    "DELETION_METADATA_PENDING": "삭제 기록 정리 대기",
    "STALE_DELETE_GENERATION": "목록이 바뀌었습니다 · 다시 확인한 뒤 선택하세요",
    "DELETE_HISTORY_CONFLICT": "삭제 이력 확인 필요",
    "DELETION_HISTORY_UNAVAILABLE": "삭제 이력 확인 불가",
    "NOT_PENDING": "삭제 대기 아님",
}


class PolicyComboBox(QComboBox):
    """AUTO is shown for GPU_WITH_CPU_FALLBACK_ALLOWED; the value API stays the enum.

    ``currentText()``/``setCurrentText()`` keep working with the three policy enums so
    existing callers read and set the same values; the displayed text is the alias.

    G-P16b-2 (C-W2) input classification: closed-combo navigation keys, typeahead and the
    wheel only browse; ``user_input`` is true exactly while such an event is processed (Qt
    emits their ``activated``/``currentIndexChanged`` inside it). Enter commits, Escape
    reverts, and a focus move by Tab, Backtab, mouse or shortcut confirms a user's browse
    (the window ignores a move to the enabled reset button: its press decides).
    """

    confirmed = Signal(bool)  # implicit: a focus move rather than Enter or a list choice
    reverted = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.user_input = False
        for policy, text in LABELS.items():
            self.addItem(text, policy)

    def keyPressEvent(self, event: QKeyEvent) -> None:  # noqa: N802 - Qt API
        key = event.key()
        if key in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not self.view().isVisible():
            event.accept()
            self.confirmed.emit(False)  # a closed combo's Enter never emits activated
            return
        if key == Qt.Key.Key_Escape and not self.view().isVisible():
            event.accept()
            self.reverted.emit()
            return
        self.user_input = True
        try:
            super().keyPressEvent(event)
        finally:
            self.user_input = False

    def wheelEvent(self, event: QWheelEvent) -> None:  # noqa: N802 - Qt API
        self.user_input = True
        try:
            super().wheelEvent(event)
        finally:
            self.user_input = False

    def focusOutEvent(self, event: QFocusEvent) -> None:  # noqa: N802 - Qt API
        super().focusOutEvent(event)
        if event.reason() in (
            Qt.FocusReason.TabFocusReason,
            Qt.FocusReason.BacktabFocusReason,
            Qt.FocusReason.MouseFocusReason,
            Qt.FocusReason.ShortcutFocusReason,
        ):
            self.confirmed.emit(True)  # popup, window switch and other reasons never do

    def currentText(self) -> str:  # noqa: N802 - Qt API
        data = self.currentData()
        return data if isinstance(data, str) else super().currentText()

    def setCurrentText(self, text: str) -> None:  # noqa: N802 - Qt API
        index = self.findData(text)
        if index < 0:
            index = self.findText(text)
        if index >= 0:
            self.setCurrentIndex(index)


def default_policy_store() -> DevicePolicyStore | None:
    """The store of a window built without one: none, so nothing is read or saved.

    Only the application entry point (``run`` via ``user_window``) wires the real
    per-user store; a window constructed elsewhere never touches the user's settings.
    """
    return None


def user_window(library: Library) -> MainWindow:
    """The application's window: the real per-user, per-PC policy store (G-P16)."""
    return MainWindow(library, policy_store=DevicePolicyStore.for_user())


class MainWindow(QMainWindow):
    def __init__(
        self,
        library: Library,
        *,
        recorder: DesktopRecorder | None = None,
        policy_store: DevicePolicyStore | None = None,
    ) -> None:
        """Without ``policy_store``, ``default_policy_store()`` decides (memory only)."""
        super().__init__()
        if policy_store is None:
            policy_store = default_policy_store()
        self.library = library
        self.pool = QThreadPool(self)
        self.pool.setMaxThreadCount(1)  # control operations are serialized
        self._tasks: set[Task] = set()
        self.busy = False
        self._capture_request: str | None = None
        self._warning_seq = 0  # UI-STATUS-WORDING W0
        self._w5_carry: str | None = None  # R4A-01: a user action across a drained suspend
        self._started_at: float | None = None
        self._closing = False
        self._closing_requested = False
        self.recorder = recorder or DesktopRecorder(library, self._source_factory)
        self.power = PowerCoordinator(self.recorder)
        self._pending_suspend = False
        # Screen cache of Library.pending_deletions(); storage remains authoritative.
        self._pending_deletions: dict[str, dict[str, Any]] = {}
        self._pending_attempts: dict[tuple[str, int], str] = {}
        self._pending_tasks: set[Task] = set()
        self._pending_generation = 0
        self._pending_requested: int | None = None
        self._pending_loading = False
        self._pending_unconfirmed = False
        self._completion_note = ""
        # Last recording/device alert written by _tick; it keeps the shared warning slot.
        self._alert_text: str | None = None
        self._inventory: dict[str, dict[str, Any]] = {}
        self._inventory_pool = QThreadPool(self)
        self._inventory_pool.setMaxThreadCount(1)
        self._inventory_tasks: set[Task] = set()
        self._inventory_generation = 0
        self._inventory_requested: int | None = None
        # True while the inventory part of a refresh (or a history check) runs; the shared
        # _inventory_loading also stays up while a session page read runs (GS-P11b).
        self._inventory_busy = False
        self._inventory_loading = False
        # GS-P11b: the session list is one keyset page read on the inventory pool; the GUI
        # thread never lists sessions itself and draws at most PAGE_LIMIT rows a callback.
        self.session_view = SessionPageView(library)
        self._page_tasks: set[Task] = set()
        self._history_needs_refresh = library.deletion_history_status()["status"] != "READY"
        self.history = HistoryAuditCoordinator(
            library, initially_verified=not self._history_needs_refresh
        )
        self._history_tasks: set[Task] = set()
        self._review_details: tuple[str, int, str] | None = None
        # GS-P01b C-R1: selection details are read on the reader pool, newest request wins.
        self._selection_generation = 0
        self._selection_session: str | None = None
        self._selection_shown: str | None = None  # last selection whose read applied
        self._selection_requested: tuple[int, str, int] | None = None
        self._selection_tasks: set[Task] = set()
        self._details_writes = 0  # details writes by any path but a selection result
        self._own_details_write = False
        self._captured_cache: tuple[tuple[Any, ...], dict[str, float]] | None = None
        # DEF-GS01-15a: the last numeric accepted time per track, with its session.
        self._captured_shown: tuple[str, dict[str, float]] | None = None
        # G-P16: its own serial worker; never the GUI or the recording control pool.
        self._policy_pool = QThreadPool(self)
        self._policy_pool.setMaxThreadCount(1)
        self._policy_tasks: set[Task] = set()
        self._policy_applying = False
        self._policy_announce = a11y.qt_announce
        self.policy = PolicyController(policy_store, self._policy_submit, self._show_policy)
        # G-P16b-2 (C-W1): a transiently unreadable setting is re-queried on this one
        # single-shot timer, re-armed after every notification; never from _tick.
        self.policy.enable_retry_poll()
        self._policy_retry = QTimer(self)
        self._policy_retry.setSingleShot(True)
        self._policy_retry.timeout.connect(self._policy_poll)
        self.setWindowTitle("Recoryn — 로컬 AI 음성 기록")
        self.resize(1180, 780)
        self._build()
        from recoryn.ui.ai_bridge import DesktopAI

        self.ai_bridge = DesktopAI(self)
        from recoryn.security import ConsentStore, CostLedger, CredentialVault
        from recoryn.ui.privacy import PrivacyPanel

        self.consents = ConsentStore(library.root / "security.sqlite")
        self.ledger = CostLedger.open_for_ui(library.root / "security.sqlite")
        self.privacy_panel = PrivacyPanel(self.consents, self.ledger, CredentialVault())
        self.ai_bridge.attach_privacy(self.privacy_panel)
        from recoryn.ui.models import ModelPanel

        self.model_panel = ModelPanel(
            library.root / "models",
            can_modify=self._models_idle,
            release_gpu=lambda: self.ai_bridge.release_gpu_runtime(),
        )
        self.model_panel.modelSelected.connect(self.local_model.setText)
        self.model_panel.attestationChanged.connect(self.privacy_panel.set_local_attestation)
        self.tabs.addTab(self.model_panel, "모델 관리")
        self.refresh_sessions()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._tick)
        self.timer.start(250)
        self.policy.start()  # restores asynchronously; recording never waits for it
        self._request_history()
        from recoryn.ui.power import WindowsPowerFilter

        self._power_filter = WindowsPowerFilter(
            lambda kind: QTimer.singleShot(0, lambda: self._power_event(kind))
        )
        application = QApplication.instance()
        if application is not None:
            application.installNativeEventFilter(self._power_filter)

    @staticmethod
    def _source_factory(device_id: str, loopback: bool) -> Any:
        from recoryn.capture.wasapi import WasapiSource

        return WasapiSource(device_id, loopback=loopback)

    def _build(self) -> None:
        container = QWidget()
        self.setCentralWidget(container)
        layout = QVBoxLayout(container)
        self.indicator = QLabel("대기 · 로컬 전용")
        self.indicator.setAccessibleName("녹음 및 저장 상태")
        self.history_status = QLabel("삭제 이력 확인 중")
        if not self._history_needs_refresh:
            self.history_status.setText(
                "삭제 이력 검증됨 · 검증 시작 후 30초 이내만 관리 작업 허용"
            )
        self.history_status.setAccessibleName("삭제 이력 검증 상태")
        layout.addWidget(self.history_status)
        self.indicator.setStyleSheet("font-size:22px;font-weight:600;padding:10px")
        layout.addWidget(self.indicator)
        device_bar = QHBoxLayout()
        self.microphone = QComboBox()
        self.system = QComboBox()
        for combo, label in ((self.microphone, "마이크"), (self.system, "시스템 출력")):
            combo.setAccessibleName(label + " 장치")
            combo.addItem("사용 안 함", None)
            device_bar.addWidget(QLabel(label))
            device_bar.addWidget(combo, 1)
        self.devices_button = QPushButton("장치 새로고침")
        self.devices_button.clicked.connect(self.refresh_devices)
        device_bar.addWidget(self.devices_button)
        layout.addLayout(device_bar)
        meters = QHBoxLayout()
        self.meters: dict[str, QProgressBar] = {}
        for track, label in (("mic", "마이크 음량"), ("system", "PC 소리 음량")):
            meters.addWidget(QLabel(label))
            meter = QProgressBar()
            meter.setRange(0, 100)
            meter.setValue(0)
            meter.setAccessibleName(label)
            meters.addWidget(meter)
            self.meters[track] = meter
        layout.addLayout(meters)
        controls = QHBoxLayout()
        self.record_button = QPushButton("● 녹음 시작 (Ctrl+R)")
        self.pause_button = QPushButton("일시정지 / 재개")
        self.stop_button = QPushButton("■ 정지 (Ctrl+.)")
        self.elapsed = QLabel("00:00:00")
        self.captured = QLabel("수락된 오디오: 없음")
        self.captured.setAccessibleName("트랙별 수락된 오디오 시간; 경과 시간과 다릅니다")
        self.record_button.clicked.connect(self.start_recording)
        self.pause_button.clicked.connect(self.pause_resume)
        self.stop_button.clicked.connect(self.stop_recording)
        for widget in (self.record_button, self.pause_button, self.stop_button, self.elapsed):
            controls.addWidget(widget)
        layout.addLayout(controls)
        layout.addWidget(self.captured)
        self.track_health = QLabel("트랙 건강: 관측 대기")
        self.track_health.setAccessibleName("트랙별 건강·확인된 큐 유실·미상 구간")
        self.track_health.setWordWrap(True)
        layout.addWidget(self.track_health)
        self._health_query_generation = 0
        self._health_selected_session: str | None = None
        self._health_detail_cursor: str | None = None
        self._health_detail_version: int | None = None
        self.warning = QLabel(
            "녹음 전 참여자 동의와 적용 규정을 확인하세요. 외부 전송은 기본 차단됩니다."
        )
        self.warning.setWordWrap(True)
        self.warning.setAccessibleName("경고 및 처리 결과")
        self._warning_tag = WarningTag("initial", None, None, self.warning.text(), 0)
        layout.addWidget(self.warning)
        # GS-P01c C-O1: the last completed operation's result; it never yields to alerts.
        self.operation_status = QLabel("")
        self.operation_status.setWordWrap(True)
        self.operation_status.setAccessibleName("작업 결과")
        layout.addWidget(self.operation_status)
        self.deletion_status = QLabel("")
        self.deletion_status.setWordWrap(True)
        self.deletion_status.setAccessibleName("삭제 진행·보류 이유와 원본 보존 상태")
        layout.addWidget(self.deletion_status)
        self.recovery_status = QLabel("")
        self.recovery_status.setWordWrap(True)
        self.recovery_status.setAccessibleName("미확정 세션 안내")
        layout.addWidget(self.recovery_status)
        splitter = QSplitter()
        layout.addWidget(splitter, 1)
        sidebar = QWidget()
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.addWidget(QLabel("기록"))
        self.sessions = QListWidget()
        self.sessions.setAccessibleName("녹음 세션 목록")
        self.sessions.currentItemChanged.connect(self._session_selected)
        sidebar_layout.addWidget(self.sessions)
        self.session_page_status = QLabel(PAGE_LOADING)
        self.session_page_status.setWordWrap(True)
        self.session_page_status.setAccessibleName("세션 목록 상태")
        sidebar_layout.addWidget(self.session_page_status)
        pages = QHBoxLayout()
        self.previous_page_button = QPushButton("이전 세션 목록")
        self.previous_page_button.setAccessibleName("이전 세션 목록")
        self.previous_page_button.clicked.connect(self.previous_session_page)
        self.next_page_button = QPushButton("다음 세션 목록")
        self.next_page_button.setAccessibleName("다음 세션 목록")
        self.next_page_button.clicked.connect(self.next_session_page)
        for button in (self.previous_page_button, self.next_page_button):
            button.setEnabled(False)
            pages.addWidget(button)
        sidebar_layout.addLayout(pages)
        self.finalize_button = QPushButton("세션 확정")
        self.finalize_button.setAccessibleName("선택한 미확정 세션을 확정")
        self.finalize_button.clicked.connect(self.finalize_selected)
        for text, callback in (
            ("새로고침", lambda: self.refresh_sessions(fresh_history=True)),
            ("복구 검토", self.recover_selected),
            ("트랙 건강 상세", self.show_track_health_details),
            ("건강 상세 다음 페이지", self.next_track_health_page),
            (None, None),
            ("오디오 내보내기", self.export_selected),
            ("세션 삭제", self.delete_selected),
        ):
            if text is None:
                sidebar_layout.addWidget(self.finalize_button)
                continue
            button = QPushButton(text)
            button.clicked.connect(callback)
            sidebar_layout.addWidget(button)
        sidebar_layout.addWidget(QLabel("삭제 대기"))
        self.pending_list = QListWidget()
        self.pending_list.setAccessibleName("삭제 대기 세션 목록")
        self.pending_list.currentItemChanged.connect(self._pending_selected)
        sidebar_layout.addWidget(self.pending_list)
        self.pending_detail = QLabel("")
        self.pending_detail.setWordWrap(True)
        self.pending_detail.setAccessibleName("선택한 삭제 대기 항목의 상세")
        sidebar_layout.addWidget(self.pending_detail)
        self.retry_delete_button = QPushButton("삭제 대기 재시도")
        self.retry_delete_button.setAccessibleName("선택한 삭제 대기 세션의 원본 제거 재시도")
        self.retry_delete_button.clicked.connect(self.retry_pending_deletions)
        sidebar_layout.addWidget(self.retry_delete_button)
        self.retry_all_button = QPushButton("모두 재시도")
        self.retry_all_button.setAccessibleName("모든 삭제 대기 세션의 원본 제거 재시도")
        self.retry_all_button.clicked.connect(self.retry_all_pending_deletions)
        sidebar_layout.addWidget(self.retry_all_button)
        splitter.addWidget(sidebar)
        self.tabs = QTabWidget()
        splitter.addWidget(self.tabs)
        splitter.setStretchFactor(1, 4)
        self.details = QPlainTextEdit()
        self.details.setReadOnly(True)
        self.details.setAccessibleName("세션 상태와 복구 정보")
        self.details.textChanged.connect(self._details_written)
        self.tabs.addTab(self.details, "녹음 정보")
        settings = QWidget()
        form = QFormLayout(settings)
        self.local_model = QLineEdit()
        self.local_model.setAccessibleName("로컬 Whisper 모델 폴더")
        form.addRow("로컬 Whisper 모델", self.local_model)
        choose = QPushButton("모델 폴더 선택")
        choose.clicked.connect(self._choose_model)
        form.addRow(choose)
        self.device_policy = PolicyComboBox()
        self.device_policy.currentIndexChanged.connect(self._policy_changed)
        self.device_policy.activated.connect(self._policy_activated)
        self.device_policy.confirmed.connect(self._policy_confirmed)
        self.device_policy.reverted.connect(self._policy_reverted)
        form.addRow("AI 실행 정책", self.device_policy)
        self.policy_status = QLabel("")
        self.policy_status.setWordWrap(True)
        a11y.name(
            self.policy_status,
            "AI 실행 정책 저장 상태",
            "현재 실행 정책과 다음 시작에 유지되는지를 따로 알립니다",
        )
        form.addRow(self.policy_status)
        self.policy_reset_button = QPushButton("설정 재설정")
        a11y.name(
            self.policy_reset_button,
            "AI 실행 정책 설정 재설정",
            "손상된 설정 파일을 현재 정책으로 교체합니다. 확인 창의 기본값은 아니요입니다",
        )
        self.policy_reset_button.setEnabled(False)
        self.policy_reset_button.clicked.connect(self.reset_policy)
        self._policy_reset_keys = a11y.activate_button(self.policy_reset_button)
        form.addRow(self.policy_reset_button)
        self.live_stt = QCheckBox("녹음 중 임시 전사 (모델 설정 후 적용)")
        self.live_stt.setChecked(False)
        form.addRow(self.live_stt)
        retry_live = QPushButton("임시 전사 새 작업으로 명시 재개")
        retry_live.clicked.connect(lambda: self.ai_bridge.retry_live())
        form.addRow(retry_live)
        self.diarization_manifest = QLineEdit()
        self.diarization_manifest.setAccessibleName("검증할 로컬 화자 분리 manifest 경로")
        form.addRow("선택 화자 분리 manifest", self.diarization_manifest)
        self.diarization_hash = QLineEdit()
        self.diarization_hash.setAccessibleName("신뢰한 화자 분리 manifest의 SHA256")
        form.addRow("manifest SHA256", self.diarization_hash)
        self.diarization_approval = QCheckBox(
            "선택 모델의 출처·라이선스를 확인하고 CPU 화자 분리에 동의합니다. "
            "익명 추정이며 사람 신원을 확인하지 않습니다."
        )
        form.addRow(self.diarization_approval)
        self.tabs.addTab(settings, "AI 및 개인정보 설정")
        for sequence, callback in (
            ("Ctrl+R", self._record_shortcut),
            ("Ctrl+.", self.stop_recording),
        ):
            action = QAction(self)
            action.setShortcut(QKeySequence(sequence))
            action.triggered.connect(callback)
            self.addAction(action)
        self.statusBar().showMessage(
            "데이터는 이 PC에 저장됩니다. 장치 백엔드는 실장비 검증 전입니다."
        )
        self._update_controls()

    def _record_shortcut(self) -> None:
        if isinstance(QApplication.focusWidget(), (QLineEdit, QPlainTextEdit)):
            return
        self.start_recording()

    def _power_event(self, kind: str) -> None:
        if self._closing_requested:
            return
        if kind in {"suspend", "resume"}:
            self.history.set_suspended(True)
            self.library.invalidate_deletion_history()
            self._history_needs_refresh = True
            self._inventory_generation += 1
            self.session_view.invalidate()  # no page read from before the notice applies
            self._show_page_status()
            self.history_status.setText("삭제 이력 확인 보류 · 절전 알림")
            if kind == "resume":
                self.history.set_suspended(False)
                self._request_history(force=True)
        if kind == "suspend":
            self._pending_suspend = True
            self.live_stt.setChecked(False)
            self._set_warning("절전 알림 · 캡처와 저장 종료 확인 중입니다.", "notice", "suspend")
        elif kind == "resume":
            self._set_warning(
                "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. "
                "중단 구간은 복원되지 않습니다.",
                "notice",
                "resume-guidance",
            )
        self._drain_power()

    def _drain_power(self) -> None:
        if not self._pending_suspend or self.busy or self._closing_requested:
            return
        self._pending_suspend = False

        def paused(value: Any) -> None:
            if value:
                self.indicator.setText("Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다")
            self.refresh_sessions()

        self.operation(self.power.suspend, paused, action="suspend")

    def operation(
        self,
        work: Callable[[], Any],
        done: Callable[[Any], None] | None = None,
        *,
        action: str = "library",
    ) -> None:
        """Run ``work`` off the GUI thread. ``action`` names the control it is (start, pause,
        resume, stop, suspend) or "library"; UI-STATUS-WORDING W1 keeps the warning tag seen
        when it starts and applies W3/W4a before ``done`` and W4b/W5 after the drain."""
        if self.busy:
            return
        self.busy = True
        try:
            task = Task(work)
        except BaseException:
            self.busy = False  # nothing was started, so no completion would clear it
            raise
        self._tasks.add(task)
        start = self._warning_tag

        def success(result: Any) -> None:
            self._tasks.discard(task)
            self.busy = False
            if a11y.alive(self):  # C-O7 LT-B: a completed operation starts from no result
                self.operation_status.setText("")
                self._supersede(start, action)
            if done:
                done(result)
            if a11y.alive(self):  # deleteLater/GC can destroy the window while its task runs
                self._update_controls()
                self._drain_power()
                self._after_drain(action, result)

        def failure(code: str) -> None:
            self._tasks.discard(task)
            self.busy = False
            self._w5_carry = None  # R5-01: a failed operation drops a carried user action
            if not a11y.alive(self):
                return  # destroyed while the task ran: no warning or control remains
            if self._capture_request is not None:
                self._capture_request = None
                self._show_capture_status()
            # C-O1/C-O2: the result area, and the warning unless an alert shows.
            self._announce(failure_text(code), "failure", action, code)
            self._update_controls()
            self._drain_power()

        try:
            task.signals.finished.connect(success)
            task.signals.failed.connect(failure)
            self.pool.start(task)
        except BaseException:
            self._tasks.discard(task)
            self.busy = False  # nothing was started, so no completion would clear it
            raise
        # Refresh controls only once the task runs: a refresh can never strand busy.
        self._update_controls()

    def _recording_live(self) -> bool | None:
        """Whether the recorder's session records or pauses; None when unknown.

        Recorder memory decides only while capture runs (STARTING, ACTIVE, PAUSED).
        Every other mode is read from storage: ENDED means the stop task finished, not
        that the session was finalized (a DEFERRED stop leaves it PAUSED). A failed
        read means unknown instead of an exception.
        """
        session_id = self.recorder.session_id
        if not session_id:
            return False
        mode = self.recorder.capture_progress().control_mode
        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
        try:
            state = self.library.get_session(session_id).state
        except _SAFE_READ_ERRORS:
            return None
        return state in {SessionState.RECORDING, SessionState.PAUSED}

    def _update_controls(self) -> None:
        live = self._recording_live()
        idle = live is False  # unknown keeps Stop/Pause usable and Start/devices closed
        self.record_button.setEnabled(not self.busy and idle)
        self.pause_button.setEnabled(not self.busy and not idle)
        self.stop_button.setEnabled(not self.busy and not idle)
        for combo in (self.microphone, self.system):
            combo.setEnabled(not self.busy and idle)
        self.devices_button.setEnabled(not self.busy and idle)
        retry = not self.busy and not self._pending_unconfirmed
        self.retry_delete_button.setEnabled(retry and self._selected_pending() is not None)
        self.retry_all_button.setEnabled(retry and bool(self._pending_deletions))
        self.finalize_button.setEnabled(self._finalize_allowed())

    def _finalize_allowed(self) -> bool:
        """Unfinished, not live, not busy; the current recorder session only if INTERRUPTED."""
        session_id = self.selected_session()
        if self.busy or self._inventory_loading or not session_id:
            return False
        entry = self._inventory.get(session_id)
        if entry is None or entry["live"] or entry.get("inspection_error"):
            return False
        if session_id == self.recorder.session_id:
            # A paused current recording is finished with the normal Stop control.
            return bool(entry["state"] == SessionState.INTERRUPTED.value)
        return True

    def refresh_devices(self) -> None:
        def enumerate_devices() -> Any:
            from recoryn.capture.devices import list_devices

            return list_devices()

        def show(items: Any) -> None:
            for combo in (self.microphone, self.system):
                combo.clear()
                combo.addItem("사용 안 함", None)
            for item in items:
                combo = self.microphone if item.flow == "capture" else self.system
                combo.addItem(item.name + (" (기본)" if item.default else ""), item.device_id)
            self._announce("장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.")

        self.operation(enumerate_devices, show)

    def start_recording(self) -> None:
        if self.busy or not self.record_button.isEnabled():
            return
        choices = [
            ("mic", self.microphone.currentData(), False),
            ("system", self.system.currentData(), True),
        ]
        if not any(device for _, device, _ in choices):
            self._set_warning(
                "장치를 새로고침한 뒤 녹음할 마이크 또는 시스템 출력을 선택하세요.",
                "notice",
                "start-hint",
            )
            return

        def start() -> str:
            from recoryn.capture.devices import probe_device

            selections = tuple(
                TrackSelection(track, device, loopback, probe_device(device, loopback=loopback))
                for track, device, loopback in choices
                if device
            )
            return self.recorder.start(selections)

        def started(session_id: str) -> None:
            self._capture_request = None
            self._started_at = time.monotonic()
            self._show_capture_status()
            # GD-11a (b), the I2 exception: a started recording ends the old alert source.
            self.operation_status.setText("AI 실패는 원본 저장을 중단시키지 않습니다.")
            self._set_warning("AI 실패는 원본 저장을 중단시키지 않습니다.", "started", "start")
            self.refresh_sessions()

        self._capture_request = "STARTING"
        self._show_capture_status()
        self.operation(start, started, action="start")

    def pause_resume(self) -> None:
        if self.busy or not self.recorder.session_id:
            return
        try:
            paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED
        except _SAFE_READ_ERRORS:
            # C-R5: recorder memory decides, as the control read model does (OBS1-FIX).
            mode = self.recorder.capture_progress().control_mode
            if mode not in {"PAUSED", "ACTIVE", "STARTING"}:
                self._announce(_PAUSE_UNKNOWN, "refusal", "pause")  # DEF-GS01-R9S: said
                return
            paused = mode == "PAUSED"

        def done(result: Any) -> None:
            self._capture_request = None
            self._show_capture_status()
            self.refresh_sessions()

        self._capture_request = "STARTING" if paused else "PAUSING"
        self._show_capture_status()
        self.operation(
            self.power.resume if paused else self.recorder.pause,
            done,
            action="resume" if paused else "pause",
        )

    def stop_recording(self) -> None:
        if not self.stop_button.isEnabled():
            return

        def done(result: Any) -> None:
            self._capture_request = None
            self.indicator.setText(
                "■ 원본 확정 · manifest 동기화 대기 · AI 처리는 별도"
                if result.get("manifest_sync_pending")
                else "■ 원본 저장 완료 · AI 처리는 별도"
            )
            self._started_at = None
            self.refresh_sessions()

        self._capture_request = "STOPPING"
        self._show_capture_status()
        self.operation(self.recorder.stop, done, action="stop")

    def refresh_sessions(self, *, fresh_history: bool = False) -> None:
        """Read the session page and inspect folders off the GUI thread; redraw from memory."""
        if self._closing_requested:
            return
        if fresh_history:
            self._history_needs_refresh = True
            self._inventory_busy = True
            # The authority is being replaced: a page read already running never applies.
            self.session_view.invalidate()
            self.library.invalidate_deletion_history()
            self._request_history(fresh=True)
            self._sync_loading()
            self._show_page_status()
            return
        self._inventory_generation += 1
        self._inventory_requested = self._inventory_generation
        self._inventory_busy = True
        self.recovery_status.setText("미확정 세션 확인 중")
        self._request_page("refresh")
        # No redraw from memory here: the shown rows are unchanged until a result applies,
        # and re-selecting a row that may just have been deleted would re-read it.
        self._update_controls()
        self._start_inventory()
        self._refresh_pending()

    def _sync_loading(self) -> None:
        self._inventory_loading = self._inventory_busy or self.session_view.loading

    def _page_anchor(self) -> str | None:
        """Keep the page that holds the selected (else the first shown) catalog row."""
        listed = [session.session_id for session in self.session_view.rows]
        selected = self.selected_session()
        if selected in listed:
            return selected
        return listed[0] if listed else None

    def _request_page(self, kind: str) -> None:
        view = self.session_view
        if kind == "next":
            request = view.next_page()
        elif kind == "previous":
            request = view.previous_page()
        else:
            request = view.refresh(self._page_anchor())
        if request is not None:
            self._start_page(request)
        self._sync_loading()
        self._show_page_status()

    def _start_page(self, request: PageRequest) -> None:
        view = self.session_view
        task = Task(lambda: view.execute(request))
        self._page_tasks.add(task)

        def complete(outcome: Any, *, failed: bool = False) -> None:
            self._page_tasks.discard(task)
            applied, following = view.completed(request, None if failed else outcome)
            if following is not None:
                self._start_page(following)  # only the newest coalesced request remains
            if self._closing_requested:
                return
            self._sync_loading()
            if applied:
                self._render_sessions(list(self._inventory.values()))
            else:
                self._show_page_status()

        task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(
            lambda code: complete(None, failed=True), Qt.ConnectionType.QueuedConnection
        )
        # The same serial reader pool as the inventory: closing waits for both.
        self._inventory_pool.start(task)

    def next_session_page(self) -> None:
        if not self._closing_requested:
            self._request_page("next")

    def previous_session_page(self) -> None:
        if not self._closing_requested:
            self._request_page("previous")

    def _show_page_status(self) -> None:
        view = self.session_view
        if view.loading or view.status == "LOADING":
            text = PAGE_LOADING
        elif view.status == "READY":
            text = f"세션 목록 {view.index + 1}쪽 · {len(view.rows)}개"
            if view.has_next:
                text += " · 다음 쪽 있음"
        else:
            tail = PAGE_KEPT if view.rows else PAGE_NONE
            if view.status == "HISTORY_UNAVAILABLE":
                text = PAGE_HISTORY + tail
            else:
                text = PAGE_FAILED + tail + PAGE_RETRY
        self.session_page_status.setText(text)
        idle = not view.loading and not self._closing_requested
        self.previous_page_button.setEnabled(idle and view.has_previous)
        self.next_page_button.setEnabled(idle and view.confirmed and view.has_next)

    def _request_history(self, *, fresh: bool = False, force: bool = False) -> None:
        request = self.history.request(fresh=fresh, force=force)
        if request is not None:
            self._start_history(request)

    def _start_history(self, request: HistoryAuditRequest) -> None:
        # Reuse the existing serial inventory executor, Task and actual ACK.
        # This controller owns no second pool, parser or session read model.
        self.history_status.setText("삭제 이력 확인 중")
        task = Task(lambda: self.history.execute(request))
        self._history_tasks.add(task)

        def complete(result: Any, *, failed: bool = False) -> None:
            self._history_tasks.discard(task)
            current = self.history.is_current(request)
            following = self.history.completed(request)
            if current and not self._closing_requested:
                ready = not failed and result.get("status") == "READY"
                self.history_status.setText(
                    "삭제 이력 검증됨 · 검증 시작 후 30초 이내만 관리 작업 허용"
                    if ready
                    else "삭제 이력 확인 불가 · ‘새로고침’으로 명시 재검사하세요"
                )
                if ready and self._history_needs_refresh:
                    self._history_needs_refresh = False
                    self.refresh_sessions()
                elif not ready:
                    self._inventory_busy = False
                    self.session_view.unavailable()  # rows stay, marked unconfirmed
                    self._sync_loading()
                    self._show_page_status()
            if following is not None:
                self._start_history(following)

        task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(
            lambda code: complete({}, failed=True), Qt.ConnectionType.QueuedConnection
        )
        self._inventory_pool.start(task)

    def _start_inventory(self) -> None:
        if self._inventory_tasks or self._inventory_requested is None or self._closing_requested:
            return
        generation = self._inventory_requested
        self._inventory_requested = None
        library = self.library
        task = Task(library.unfinished_inventory)
        self._inventory_tasks.add(task)

        def complete(result: Any, *, failed: bool = False) -> None:
            self._inventory_tasks.discard(task)
            if self._closing_requested:
                return
            if generation == self._inventory_generation:
                self._inventory_busy = False
                self._sync_loading()
                if failed:
                    self._inventory = {}
                    self.recovery_status.setText(
                        "미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요."
                    )
                    self._render_sessions([])
                else:
                    items, warnings = result
                    self._inventory = {item["session_id"]: item for item in items}
                    notice = unfinished_notice(
                        items, warnings["skipped_entries"], current=self.recorder.session_id
                    )
                    if items:
                        notice += " 조회 시점의 관찰이며, 복구·확정 시 다시 검사합니다."
                    self.recovery_status.setText(notice)
                    self._render_sessions(items)
            self._start_inventory()  # only the newest coalesced request remains

        task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(
            lambda code: complete(None, failed=True), Qt.ConnectionType.QueuedConnection
        )
        self._inventory_pool.start(task)

    def _render_sessions(self, items: list[dict[str, Any]]) -> None:
        current = self.selected_session()
        recording = self.recorder.session_id
        blocker = QSignalBlocker(self.sessions)
        self.sessions.clear()
        # GS-P11b: one page from memory (<= PAGE_LIMIT rows); never a Library list read here.
        # A failed page read keeps these rows, marked unconfirmed in the page status.
        view = self.session_view
        for session in view.rows:
            entry = self._inventory.get(session.session_id)
            unfinished = entry is not None and not entry["live"] and session.session_id != recording
            label = session.state.value + (" · 미확정" if unfinished else "")
            if entry is not None and entry.get("inspection_error"):
                label += " · 검사할 수 없음(" + str(entry["inspection_error"]) + ")"
            item = QListWidgetItem(f"{label}  {session.session_id[:12]}")
            item.setData(Qt.ItemDataRole.UserRole, session.session_id)
            self.sessions.addItem(item)
            if session.session_id == current:
                self.sessions.setCurrentItem(item)
        # An inventory read from before a recovery may still call a catalog row folder-only.
        catalog = {session.session_id for session in view.rows}
        folders = [
            entry
            for entry in items
            if entry["state"] == "DIRECTORY_ONLY" and entry["session_id"] not in catalog
        ]
        # Folder-only rows are no catalog page: the first page shows at most PAGE_LIMIT.
        for entry in folders[:PAGE_LIMIT] if view.index == 0 else ():
            label = (
                "검사할 수 없음(" + str(entry["inspection_error"]) + ")"
                if entry.get("inspection_error")
                else "폴더만 있음 · 복구 필요"
            )
            item = QListWidgetItem(f"{label}  {entry['session_id'][:12]}")
            item.setData(Qt.ItemDataRole.UserRole, entry["session_id"])
            self.sessions.addItem(item)
            if entry["session_id"] == current:
                self.sessions.setCurrentItem(item)
        blocker.unblock()
        if self.selected_session() != current:
            # The rebuild is one logical refresh, but a selection that disappeared
            # must still reach every listener, e.g. the privacy panel's None (G-P02 2.4).
            self.sessions.currentItemChanged.emit(self.sessions.currentItem(), None)
        else:
            self._session_selected()
        self._show_page_status()
        self._update_controls()

    def selected_session(self) -> str | None:
        item = self.sessions.currentItem()
        return str(item.data(Qt.ItemDataRole.UserRole)) if item else None

    def _session_selected(self, current: Any = None, previous: Any = None) -> None:
        session_id = self.selected_session()
        # Every call, a re-render of the same selection included, supersedes the
        # selection reads already requested (C-R1).
        self._selection_generation += 1
        generation = self._selection_generation
        changed = session_id != self._selection_session
        self._selection_session = session_id
        if session_id != self._health_selected_session:
            self._health_selected_session = session_id
            self._health_query_generation += 1
            self._health_detail_cursor = self._health_detail_version = None
        if (
            self._review_details is not None
            and session_id is not None
            and self._review_details[0] != session_id
        ):
            self._review_details = None
        self._update_controls()
        if session_id is None:
            if changed:
                # OBS-G12C-R2-3: a selection that disappeared (deleted, hidden by an intent or
                # lost with a failed list read) leaves no earlier session on screen.
                self._disable_panel(reset=True)
                self._selection_shown = None
                self._set_selection_details("")
            return
        entry = self._inventory.get(session_id)
        if entry is not None and entry.get("inspection_error"):
            self.ai_bridge.panel.setEnabled(False)
            self._selection_shown = None
            self._set_selection_details(
                f"세션: {session_id}\n" + _REFUSALS[str(entry["inspection_error"])]
            )
            return
        if (
            entry is not None
            and entry["state"] == "DIRECTORY_ONLY"
            # GS-P11b: a page row proves a catalog row; an older inventory read may lag.
            and all(session.session_id != session_id for session in self.session_view.rows)
        ):
            # No catalog row yet: show the inventory, never the AI panel for it.
            # Preserve previous edit input, but make every AI/edit control inert.
            self.ai_bridge.panel.setEnabled(False)
            self._selection_shown = None
            self._set_selection_details("\n".join(directory_only_lines(entry)))
            return
        try:
            # GD-24 AP-1: the AI panel loads here; only this call site is guarded.
            self.ai_bridge.selection(session_id)
        except _SAFE_READ_ERRORS:
            # Selection is an observation, never permission to resurrect a row
            # deleted between the catalog page and panel load.
            self._disable_panel(reset=session_id != self._selection_shown)
            self._set_selection_details(_SELECTION_SAFE)
            return
        self.ai_bridge.panel.setEnabled(True)
        if changed:
            self._set_selection_details(_SELECTION_PENDING)
        self._request_selection(generation, session_id)

    def _details_written(self) -> None:
        if not self._own_details_write:
            self._details_writes += 1

    def _set_selection_details(self, text: str) -> None:
        self._own_details_write = True
        try:
            self.details.setPlainText(text)
        finally:
            self._own_details_write = False

    def _disable_panel(self, *, reset: bool) -> None:
        panel = self.ai_bridge.panel
        panel.setEnabled(False)
        if reset:  # GD-25 P-b: a failed new selection shows no earlier session's content
            panel.session_id = None
            panel.show_transcript(None)
            panel._show_summary(None)
            panel.versions.clear()
            panel.summary_candidates.clear()
            panel.candidate_info.setText("")  # OBS-S3A-1: no earlier candidate state
            panel.select_summary_button.setEnabled(False)

    def _request_selection(self, generation: int, session_id: str) -> None:
        self._selection_requested = (generation, session_id, self._details_writes)
        self._start_selection()

    def _start_selection(self) -> None:
        """One selection read runs on the reader pool; only the newest request waits."""
        if self._selection_tasks or self._selection_requested is None or self._closing_requested:
            return
        generation, session_id, writes = self._selection_requested
        self._selection_requested = None
        task = Task(lambda: self._read_selection(session_id))
        self._selection_tasks.add(task)

        def complete(value: Any) -> None:
            self._selection_tasks.discard(task)
            if self._closing_requested or not a11y.alive(self):
                return  # closing or destroyed: a late selection result changes nothing
            self._apply_selection(generation, session_id, writes, value)
            self._start_selection()

        task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(lambda code: complete(None), Qt.ConnectionType.QueuedConnection)
        # The serial reader pool (closing waits for it), never the recording control pool.
        self._inventory_pool.start(task)

    def _read_selection(self, session_id: str) -> tuple[Any, Any, Any]:
        """Worker thread: the selected session's read-only facts."""
        session = self.library.get_session(session_id)
        chunks = self.library.chunks(session_id)
        return session, chunks, self.library.capture_health(session_id)

    def _apply_selection(self, generation: int, session_id: str, writes: int, value: Any) -> None:
        if generation != self._selection_generation or session_id != self.selected_session():
            return  # superseded by a newer selection read
        if writes != self._details_writes:
            return  # C-R1d: an explicit detail shown after this request keeps the slot
        if value is None:
            reset = session_id != self._selection_shown
            self._disable_panel(reset=reset)
            self._set_selection_details(_SELECTION_SAFE)  # a failed read leaves no stale detail
            return
        session, chunks, health = value
        self._selection_shown = session_id
        if self._review_details is not None and self._review_details[:2] == (
            session_id,
            session.state_version,
        ):
            self._set_selection_details(self._review_details[2])
            return
        self._review_details = None
        self._set_selection_details(
            f"세션: {session_id}\n녹음 상태: {session.state.value}\n확정 청크: {len(chunks)}\n"
            f"원본 트랙: {', '.join(sorted({item.track_id for item in chunks}))}\n"
            f"건강 정보: {health}\n\n"
            "원본 확정과 전사·요약 완료는 별개입니다. 실장비 호환성·무손실은 보장되지 않습니다."
        )

    def _pin_review(self, session_id: str, text: str) -> None:
        """Show an explicit review result; pin it to the state version only when readable."""
        try:
            version = self.library.get_session(session_id).state_version
        except _SAFE_READ_ERRORS:
            self._review_details = None  # C-R5: unpinned, the result itself is still shown
        else:
            self._review_details = (session_id, version, text)
        self.details.setPlainText(text)

    def _refusal(self, error: Exception) -> dict[str, str] | None:
        if isinstance(error, KeyError):
            return {"refused": "NOT_FOUND"}
        code = error.args[0] if isinstance(error, StateConflict) and error.args else None
        if code == "Live writer cannot be recovered":
            code = "SESSION_LIVE"
        return {"refused": code} if code in _REFUSALS else None

    def _show_refusal(self, code: str) -> None:
        self._announce(_REFUSALS[code], "refusal")
        self.refresh_sessions()

    def show_track_health_details(self, *, next_page: bool = False) -> None:
        session_id = self.selected_session()
        if session_id is None or self.busy:
            return
        self._health_query_generation += 1
        generation = self._health_query_generation
        cursor = self._health_detail_cursor if next_page else None
        version = self._health_detail_version if next_page else None
        self.details.setPlainText("건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다")

        def read() -> Any:
            summary = self.library.capture_health(session_id)
            return summary, self.library.capture_health_details(
                session_id, cursor=cursor, expected_health_version=version
            )

        def done(value: Any) -> None:
            if (
                self._closing_requested
                or generation != self._health_query_generation
                or session_id != self.selected_session()
            ):
                return
            import json

            from recoryn.app.status import track_health_lines

            summary, page = value
            self._health_detail_cursor = page["next_cursor"]
            self._health_detail_version = page["health_version"]
            lines = track_health_lines(summary)
            if page["legacy_only"]:
                lines.append("legacy 건강 기록 · 전체 장치 유실은 미상")
            lines.extend(
                json.dumps(row, ensure_ascii=False, sort_keys=True) for row in page["rows"]
            )
            lines.append(
                "다음 페이지 있음 · 미조회는 유실 0을 뜻하지 않습니다"
                if page["next_cursor"] is not None
                else "현재 snapshot 상세 마지막 페이지"
            )
            self.details.setPlainText("\n".join(lines))

        self.operation(read, done)

    def next_track_health_page(self) -> None:
        if self._health_detail_cursor is not None:
            self.show_track_health_details(next_page=True)

    def recover_selected(self) -> None:
        session_id = self.selected_session()
        if not session_id:
            return
        entry = self._inventory.get(session_id)
        if entry is not None and entry.get("inspection_error"):
            self._show_refusal(str(entry["inspection_error"]))
            return

        def recover() -> Any:
            try:
                result = self.library.recover_session(session_id)
            except (StateConflict, KeyError) as error:
                refused = self._refusal(error)
                if refused is None:
                    raise
                return refused
            if result.get("state") == "DELETE_PENDING":
                return result, [], {}
            return (
                result,
                self.library.chunks(session_id),
                self.library.capture_health(session_id),
            )

        def done(value: Any) -> None:
            if isinstance(value, dict):
                self._show_refusal(value["refused"])
                return
            result, chunks, health = value
            # Pin this explicit review to the state version; a later read-only
            # inventory result must not overwrite it with generic details.
            self.refresh_sessions()
            self._pin_review(session_id, "\n".join(recovery_view(result, chunks, health).lines()))
            self._announce(
                "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다."
            )

        self.operation(recover, done)

    def _finalize_dialog(self) -> QMessageBox:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle("세션 확정")
        box.setText(
            "확정하면 이 세션에 더 녹음할 수 없습니다. 검증되지 않은 끝부분과 중단 구간은 "
            "복원되지 않습니다. 확정할까요?"
        )
        yes = box.addButton("확정", QMessageBox.ButtonRole.YesRole)
        no = box.addButton("아니요", QMessageBox.ButtonRole.NoRole)
        yes.setAccessibleName("세션 확정 승인")
        no.setAccessibleName("세션 확정 취소")
        box.setDefaultButton(no)
        box.setEscapeButton(no)  # Esc never confirms.
        return box

    def _confirm_finalize(self) -> bool:
        box = self._finalize_dialog()
        box.exec()
        confirmed = box.clickedButton() is not None and box.clickedButton() is not (
            box.escapeButton()
        )
        self.sessions.setFocus()
        return confirmed

    def finalize_selected(self) -> None:
        session_id = self.selected_session()
        if not session_id or not self._finalize_allowed():
            return
        entry = self._inventory[session_id]
        if not self._confirm_finalize():
            return
        current = self.recorder.session_id == session_id
        expected = entry["state_version"]

        def finalize() -> Any:
            if current:
                # Acknowledge sources and the writer before sealing (as delete does).
                self.recorder.close()
                self.recorder.recording = None
            try:
                result = self.library.finalize_unfinished(session_id, expected_version=expected)
            except (StateConflict, KeyError) as error:
                refused = self._refusal(error)
                if refused is None:
                    raise
                return refused
            return (
                result,
                self.library.chunks(session_id),
                self.library.capture_health(session_id),
            )

        def done(value: Any) -> None:
            if isinstance(value, dict):
                self._show_refusal(value["refused"])
                return
            result, chunks, health = value
            self.refresh_sessions()
            self._pin_review(session_id, "\n".join(finalize_lines(result, chunks, health)))
            self._announce(
                "이미 확정됨 · 건강 판정 보류 · 기존 확정 상태를 유지합니다."
                if result.get("already_finalized") and result.get("finalized") is False
                else "건강 판정 보류 · 확정하지 않았습니다. 원본을 보존합니다."
                if result.get("finalized") is False
                else "세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. "
                "중단·누락 구간은 복원되지 않습니다."
            )

        self.operation(finalize, done)

    def export_selected(self) -> None:
        session_id = self.selected_session()
        if not session_id or self.busy:
            return
        base = QFileDialog.getExistingDirectory(self, "내보낼 상위 폴더 선택")
        if not base:
            return
        destination = Path(base) / ("Recoryn-" + session_id[:12] + "-" + str(time.time_ns()))

        def export() -> Any:
            from recoryn.cli import _export

            return _export(self.library, session_id, destination)

        self.operation(
            export, lambda value: self._announce("오디오 내보내기 완료: " + str(destination))
        )

    def delete_selected(self) -> None:
        session_id = self.selected_session()
        if not session_id or self.busy:
            return
        choice = QMessageBox.question(
            self,
            "세션 삭제",
            "원본과 기록을 삭제하면 근거 음성을 재생할 수 없습니다. 내보낸 사본은 남습니다. 삭제할까요?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if choice == QMessageBox.StandardButton.Yes:
            self.ai_bridge.stop_playback()
            start = self._pending_generation

            def delete() -> Any:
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

            self.operation(delete, lambda value: self._delete_result(value[0], value[1], start))

    def _delete_result(self, result: dict[str, Any], snapshot: tuple[str, Any], start: int) -> None:
        if "failed" in result:
            # C-O4b: the failure text in the result area (and the warning unless an alert
            # shows), then C-O3: re-query what the refused delete may have left behind.
            self._announce(failure_text(result["failed"]), "failure", "library", result["failed"])
            if self.recorder.recording is None:
                self._started_at = None
            if not self._closing_requested:
                self._adopt_pending(start, snapshot)
                self.refresh_sessions()
            self._update_controls()
            return
        session_id = result["session_id"]
        deleted = result.get("deleted") is True and result.get("state") == "DELETED_LOCAL"
        self._completion_note = (
            "로컬 원본·기록 삭제 완료 · 내보낸 사본은 남습니다." if deleted else ""
        )
        if deleted:
            self._announce("로컬 삭제를 완료했습니다.")
        # list_sessions() correctly hides deletion intents; the pending list comes
        # from the durable inventory observed after this call, not from this dict.
        self._adopt_pending(start, snapshot)
        row = self._pending_deletions.get(session_id)
        pending = not deleted and result.get("state") == "DELETE_PENDING"
        if pending and row is not None:
            self._pending_attempts[(session_id, row["generation"])] = str(result.get("reason", ""))
            self._render_pending()
            self._show_pending_deletions(announce=True)
        elif pending:
            reason = _DELETION_REASONS.get(str(result.get("reason", "")), "삭제 상태 확인 필요")
            self._announce(
                f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."
            )
        elif not deleted:
            # NOT_FOUND (e.g. a folder-only entry): no intent was recorded, so never
            # call it a pending deletion (section 2.1).
            self._announce(_REFUSALS["NOT_FOUND"], "refusal")
        if self.recorder.recording is None:
            self._started_at = None
        self.refresh_sessions()
        panel = self.ai_bridge.panel
        if panel.session_id == session_id and self.selected_session() != session_id:
            panel.session_id = None
            panel.show_transcript(None)
            panel._show_summary(None)

    def _observe_pending(self) -> tuple[str, Any]:
        """Worker thread: one read-only observation, or a closed error code."""
        try:
            return "ok", self.library.pending_deletions()
        except (ValueError, OSError, sqlite3.Error) as error:
            code = error.args[0] if len(error.args) == 1 else None
            if code not in ("DELETION_HISTORY_UNAVAILABLE", "DELETE_HISTORY_CONFLICT"):
                code = "DELETION_HISTORY_UNAVAILABLE"
            return "error", code

    def _refresh_pending(self) -> None:
        if self._closing_requested:
            return
        self._pending_generation += 1
        self._pending_requested = self._pending_generation
        self._pending_loading = True
        self._start_pending()

    def _start_pending(self) -> None:
        if self._pending_tasks or self._pending_requested is None or self._closing_requested:
            return
        generation = self._pending_requested
        self._pending_requested = None
        task = Task(self._observe_pending)
        self._pending_tasks.add(task)

        def complete(value: tuple[str, Any]) -> None:
            self._pending_tasks.discard(task)
            if self._closing_requested:
                return
            self._apply_pending(generation, value)
            self._start_pending()  # only the newest coalesced request remains

        task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(
            lambda code: complete(("error", "DELETION_HISTORY_UNAVAILABLE")),
            Qt.ConnectionType.QueuedConnection,
        )
        # Same reader pool as the unfinished inventory: closing waits for both.
        self._inventory_pool.start(task)

    def _adopt_pending(self, start: int, snapshot: tuple[str, Any]) -> None:
        """Apply an observation taken after an operation unless a newer one was requested."""
        if self._pending_generation != start:
            return
        self._pending_generation += 1
        self._pending_requested = None
        self._apply_pending(self._pending_generation, snapshot)

    def _apply_pending(self, generation: int, value: tuple[str, Any]) -> None:
        if generation != self._pending_generation:
            return  # an older observation never replaces a newer request
        self._pending_loading = False
        status, payload = value
        if status == "ok":
            self._pending_unconfirmed = False
            self._pending_deletions = {row["session_id"]: dict(row) for row in payload}
            self._pending_attempts = {
                key: code
                for key, code in self._pending_attempts.items()
                if self._pending_deletions.get(key[0], {}).get("generation") == key[1]
            }
        else:
            # Keep the last successful list as unconfirmed; never show it as 0건.
            self._pending_unconfirmed = True
        self._render_pending()

    def _pending_reason(self, row: dict[str, Any]) -> str:
        attempt = self._pending_attempts.get((row["session_id"], row["generation"]))
        code = attempt or str(row["reason"])
        return _DELETION_REASONS.get(code, "삭제 상태 확인 필요")

    def _pending_label(self, row: dict[str, Any]) -> str:
        label = f"{row['session_id'][:12]} · {self._pending_reason(row)}"
        label += " · 원본 폴더 남음" if row["media_present"] else " · 원본 폴더 없음"
        if row["repair_required"]:
            label += " · 기록 보강 필요"
        if self._pending_unconfirmed:
            label += " · 확인 전"
        return label

    def _render_pending(self) -> None:
        previous = self._selected_pending()
        blocker = QSignalBlocker(self.pending_list)
        self.pending_list.clear()
        for session_id, row in sorted(self._pending_deletions.items()):
            item = QListWidgetItem(self._pending_label(row))
            item.setData(Qt.ItemDataRole.UserRole, session_id)
            item.setToolTip("세션 ID: " + session_id)
            self.pending_list.addItem(item)
            if previous is not None and session_id == previous[0]:
                self.pending_list.setCurrentItem(item)
        if self.pending_list.currentItem() is None and self.pending_list.count():
            self.pending_list.setCurrentRow(0)
        blocker.unblock()
        self._pending_selected()
        self._show_pending_deletions()

    def _selected_pending(self) -> tuple[str, int] | None:
        item = self.pending_list.currentItem()
        if item is None:
            return None
        row = self._pending_deletions.get(str(item.data(Qt.ItemDataRole.UserRole)))
        return None if row is None else (row["session_id"], row["generation"])

    def _pending_selected(self, current: Any = None, previous: Any = None) -> None:
        selected = self._selected_pending()
        if selected is None:
            self.pending_detail.setText("")
        else:
            row = self._pending_deletions[selected[0]]
            attempt = self._pending_attempts.get(selected)
            self.pending_detail.setText(
                f"세션 ID: {row['session_id']}\n삭제 세대: {row['generation']}\n"
                f"현재 이유: {_DELETION_REASONS.get(str(row['reason']), '삭제 상태 확인 필요')}\n"
                "원본 폴더: "
                + ("남음(원본 전체 보존을 뜻하지 않음)" if row["media_present"] else "없음")
                + "\n기록 보강: "
                + ("필요" if row["repair_required"] else "불필요")
                + "\n이번 실행의 마지막 시도: "
                + (_DELETION_REASONS.get(attempt, "확인 필요") if attempt else "없음")
                + "\n삭제가 끝나기 전까지 정상 목록·복구·확정·전송에 다시 쓰이지 않습니다."
            )
        self._update_controls()

    def _announce(
        self,
        text: str,
        kind: str = "result",
        action: str | None = "library",
        code: str | None = None,
    ) -> None:
        """An operation result: always in the result area; the warning yields to alerts."""
        self.operation_status.setText(text)  # C-O6: written before the alert guard
        if self._alert_text is not None and self.warning.text() == self._alert_text:
            return  # G05R-01: never hide frame-loss/device warnings behind deletion news
        self._set_warning(text, kind, action, code)

    def _set_warning(
        self, text: str, kind: str, action: str | None = None, code: str | None = None
    ) -> None:
        """UI-STATUS-WORDING W0: every warning write carries its tag and a new number."""
        self._warning_seq += 1
        self._warning_tag = WarningTag(kind, action, code, text, self._warning_seq)
        self.warning.setText(text)

    def _ack_settled(self) -> bool:
        """W3 fact gate: the recorder no longer waits for a stop acknowledgement."""
        try:
            return self.recorder.capture_progress().ack_pending is False
        except Exception:  # noqa: BLE001 - an unreadable fact only withholds the resolution
            return False

    def _supersede(self, start: WarningTag, action: str) -> None:
        """W2-W4a before ``done``: only when nothing was written since the operation began.

        W3: a retry-code failure of the same control action is resolved by this success when
        the recorder confirms the stop acknowledgement. W4a: the suspend notice ends with the
        suspend operation and the pause-unknown refusal with a pause. W8 (UI-STALE-WARNING): a
        start failure is replaced by what the settling success assures (``_stale_resolution``)."""
        clean = self._warning_tag.seq == start.seq
        text = _stale_resolution(start, action, clean, self._ack_settled)
        if text is not None:
            self._set_warning(text, "result", action)
            return
        if not clean:
            return
        if start.kind == "failure" and start.code in RETRY_CODES:
            text = _resolution(start.action, action)
            if text is not None and self._ack_settled():
                self._set_warning(text, "result", action)
            return
        if (start.kind, start.action, action) in {
            ("notice", "suspend", "suspend"),
            ("refusal", "pause", "pause"),
        }:
            self._set_warning("", "cleared")

    def _after_drain(self, action: str, result: Any) -> None:
        """W4b/W5 once nothing runs (R3A-02): a close refusal is answered and the resume
        guidance ends after the user's resume, stop or start. When the drain started a
        suspend, the user's action waits for that operation's own turn (R4A-01)."""
        if self.busy:
            if action in _W5_ACTIONS:
                self._w5_carry = action
            return
        carried, self._w5_carry = self._w5_carry, None
        tag = self._warning_tag
        if (tag.kind, tag.action) == ("notice", "close"):
            self._set_warning(CLOSE_RESOLVED, "notice", "close-resolved")
        elif (tag.kind, tag.action) == ("notice", "resume-guidance") and (
            action in _W5_ACTIONS
            or (
                action == "suspend"
                and carried is not None
                and (carried in {"stop", "start"} or result is False)
            )
        ):
            self._set_warning("", "cleared")

    def _show_pending_deletions(self, *, announce: bool = False) -> None:
        """Pending deletions live in deletion_status; the warning slot only on announce."""
        parts = [self._completion_note] if self._completion_note else []
        count = len(self._pending_deletions)
        if self._pending_unconfirmed:
            parts.append(
                "삭제 이력 확인 불가 · "
                + ("마지막으로 확인한 목록을 확인 전 상태로 보여줍니다. " if count else "")
                + "삭제 대기 목록을 확인하지 못해 재시도를 막았습니다. "
                "‘새로고침’으로 다시 확인하세요."
            )
        elif count:
            rows = [self._pending_deletions[key] for key in sorted(self._pending_deletions)]
            selected = self._selected_pending()
            focus = self._pending_deletions[selected[0]] if selected else rows[0]
            head = (
                "원본 제거 보류"
                if any(row["media_present"] for row in rows)
                else "삭제 기록 확인/정리 대기"
            )
            pending = (
                f"삭제 대기 {count}건 · {head} · {self._pending_reason(focus)}. "
                "원본 제거나 기록 정리가 끝나지 않아 아직 삭제되지 않았습니다. "
                "종료 확인 후 ‘삭제 대기 재시도’를 선택하세요."
            )
            parts.append(pending)
            if announce:
                self._announce(pending, "notice")
        self.deletion_status.setText(" ".join(parts))

    def retry_pending_deletions(self) -> None:
        """Retry the selected pending deletion; all of them when none is selected."""
        selected = self._selected_pending()
        self._retry_pending([selected] if selected else self._pending_targets())

    def retry_all_pending_deletions(self) -> None:
        self._retry_pending(self._pending_targets())

    def _pending_targets(self) -> list[tuple[str, int]]:
        return [
            (session_id, self._pending_deletions[session_id]["generation"])
            for session_id in sorted(self._pending_deletions)
        ]

    def _retry_pending(self, targets: list[tuple[str, int]]) -> None:
        # The user already approved these deletions; no new confirmation dialog.
        if self.busy or self._pending_unconfirmed or not targets:
            return
        self.ai_bridge.stop_playback()
        start = self._pending_generation
        self._completion_note = ""

        def retry() -> tuple[list[dict[str, Any]], tuple[str, Any]]:
            outcomes = [self._retry_one(session, generation) for session, generation in targets]
            return outcomes, self._observe_pending()

        def done(value: tuple[list[dict[str, Any]], tuple[str, Any]]) -> None:
            self._retry_done(start, *value)

        self.operation(retry, done)

    def _retry_one(self, session_id: str, generation: int) -> dict[str, Any]:
        """Worker thread: revoke transfers, then retry exactly the shown (ID, generation)."""
        outcome: dict[str, Any] = {"session_id": session_id, "generation": generation}
        try:
            self.ai_bridge.before_delete(session_id)
            if self.recorder.session_id == session_id:
                self.recorder.close()
                self.recorder.recording = None
            outcome["result"] = self.library.retry_deletion(
                session_id, expected_generation=generation
            )
        except Exception as error:  # one item's failure never hides another's result
            code = error.args[0] if len(error.args) == 1 else None
            known = isinstance(code, str) and code in _DELETION_REASONS
            outcome["error"] = code if known else "OPERATION_FAILED"
        return outcome

    def _retry_done(
        self, start: int, outcomes: list[dict[str, Any]], snapshot: tuple[str, Any]
    ) -> None:
        completed = 0
        for outcome in outcomes:
            session_id, generation = outcome["session_id"], outcome["generation"]
            current = self._pending_deletions.get(session_id)
            if current is not None and current["generation"] != generation:
                continue  # a late result for an older generation never touches a newer row
            result = outcome.get("result") or {}
            if result.get("deleted") is True and result.get("state") == "DELETED_LOCAL":
                self._pending_deletions.pop(session_id, None)
                self._pending_attempts.pop((session_id, generation), None)
                completed += 1
            else:
                self._pending_attempts[(session_id, generation)] = str(
                    outcome.get("error") or result.get("reason") or result.get("state")
                )
        if completed:
            self._completion_note = (
                f"로컬 원본·기록 삭제 완료 {completed}건 · 내보낸 사본·외부 백업은 남습니다."
            )
            self._announce(self._completion_note)
        self._render_pending()
        self._adopt_pending(start, snapshot)
        if not completed:
            self._show_pending_deletions(announce=True)
        self.refresh_sessions()

    # --- G-P16 execution policy preference -------------------------------------------

    def _policy_submit(self, work: Callable[[], Any], done: Callable[[Any], None]) -> None:
        """Run one settings read/write on the settings worker; deliver on the GUI thread."""
        task = Task(work)
        self._policy_tasks.add(task)

        def finished(result: Any) -> None:
            self._policy_tasks.discard(task)
            done(result)

        def failed(code: str) -> None:
            self._policy_tasks.discard(task)
            done(None)  # the controller treats a missing answer as a failure

        task.signals.finished.connect(finished, Qt.ConnectionType.QueuedConnection)
        task.signals.failed.connect(failed, Qt.ConnectionType.QueuedConnection)
        self._policy_pool.start(task)

    def _show_policy(self, view: PolicyView, announce: bool) -> None:
        if self._closing_requested or not a11y.alive(self.device_policy):
            return
        index = self.device_policy.findData(view.current)
        if index >= 0 and index != self.device_policy.currentIndex():
            self._policy_applying = True  # a restored value is not a user selection
            try:
                self.device_policy.setCurrentIndex(index)
            finally:
                self._policy_applying = False
        if self.policy_status.text() != view.text:
            self.policy_status.setText(view.text)
        self.policy_reset_button.setEnabled(view.reset_allowed)
        if announce:
            urgent = view.state in (INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)
            self._policy_announce(
                self.policy_status, view.text, a11y.ASSERTIVE if urgent else a11y.POLITE
            )
        self._arm_policy_retry()

    def _arm_policy_retry(self) -> None:
        """C-W1: (re)arm the re-query timer for the controller's next due time, or stop."""
        due = self.policy.next_retry_at()
        if due is None:
            self._policy_retry.stop()
            return
        # The controller's own monotonic clock (injected in tests), never the wall clock.
        # Rounded up so the timer is never armed for earlier than the due time.
        delay = max(0.0, due - self.policy._clock())
        self._policy_retry.start(math.ceil(delay * 1000))

    def _policy_poll(self) -> None:
        # A coarse timer can expire a little before the due time; the controller then does
        # nothing (False) and the same rule re-arms the timer for the time still left.
        if not self._closing_requested and not self.policy.poll_retry():
            self._arm_policy_retry()

    def _policy_changed(self, index: int) -> None:
        """Any index change applies to new requests now and is browsed, never saved."""
        if self._policy_applying or not hasattr(self, "policy"):
            return
        policy = self.device_policy.itemData(index)
        if isinstance(policy, str):
            source = "user" if self.device_policy.user_input else "program"
            self.policy.browse(policy, source=source)

    def _policy_activated(self, index: int) -> None:
        """A choice from the open list commits; a closed key or wheel only browsed."""
        if self.device_policy.user_input:
            return
        if isinstance(self.device_policy.itemData(index), str):
            self.policy.commit()

    def _policy_confirmed(self, implicit: bool) -> None:
        button = self.policy_reset_button
        if implicit and button.isEnabled() and QApplication.focusWidget() is button:
            # Qt names the new focus widget before the combo's FocusOut: moving to the
            # reset button is the way to reset, so the button press decides, not the move.
            return
        self.policy.commit(implicit=implicit)

    def _policy_reverted(self) -> None:
        self.policy.revert()

    def reset_policy(self) -> None:
        """Replace a damaged setting only after an explicit Yes (default and Esc: No)."""
        if not self.policy_reset_button.isEnabled():
            return
        accepted, _ = a11y.confirm(
            self,
            "AI 실행 정책 설정 재설정",
            "손상된 설정 파일을 현재 정책 "
            + policy_label(self.policy.current)
            + "(으)로 교체합니다. 손상된 파일의 내용은 보존되지 않습니다. 교체할까요?",
            fallback=self.device_policy,
        )
        self.policy.reset(confirmed=accepted)

    def _choose_model(self) -> None:
        directory = QFileDialog.getExistingDirectory(self, "이미 설치한 로컬 모델 폴더")
        if directory:
            self.local_model.setText(directory)

    def _models_idle(self) -> bool:
        if self.ai_bridge.busy:
            return False
        service = self.ai_bridge.service
        if service is None:
            return True
        snapshot = service.runner.snapshot()
        return not snapshot["active"] and not snapshot["pending"]

    def _show_capture_status(self) -> None:
        from recoryn.app.status import capture_status

        facts = self.recorder.capture_progress()
        if self._capture_request == "STARTING" and facts.control_mode in {
            "IDLE",
            "ENDED",
            "PAUSED",
        }:
            facts = replace(
                facts,
                control_mode="STARTING",
                current_accepted_frames=0,
                all_sources_ready=False,
                accepting=False,
            )
        elif self._capture_request in {"PAUSING", "STOPPING"}:
            facts = replace(facts, control_mode="STOPPING", accepting=False)
        text = capture_status(facts)
        if (
            facts.control_mode == "PAUSED"
            and self.power.resume_required
            and not facts.ack_pending
            and not facts.storage_failed
            and not facts.failure
        ):
            text = "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"
        if self._capture_request == "PAUSING":
            text = "일시정지 요청 · " + text
        self.indicator.setText(text)

    def _tick(self) -> None:
        self._request_history()
        if self._closing_requested:
            return
        if self._started_at is not None:
            seconds = int(time.monotonic() - self._started_at)
            self.elapsed.setText(f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}")
        # GD-26: every recording, health, storage and device section runs before the AI
        # tick, so an AI or storage read failure can never hide them (X-1, C-R4).
        blocks, health = self.recorder.observations()
        if health:
            self._alert("장치 상태: " + str(health[-1].get("code", "CAPTURE_WARNING")))
        recording = self.recorder.recording
        if recording is not None:
            self._show_capture_status()
            capture_health = recording.health_snapshot()
            from recoryn.app.status import track_health_lines

            self.track_health.setText("\n".join(track_health_lines(capture_health)))
            if capture_health["storage_failed"]:
                self.indicator.setText("저장 오류 · 녹음 지속을 확인할 수 없습니다")
                self._alert("확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.")
            elif any(track["dropped_frames"] for track in capture_health["tracks"].values()):
                self._alert(
                    "오디오 저장 큐 포화로 유실된 프레임이 있습니다. 건강 정보에 누계를 보존합니다."
                )
            epochs = recording.epochs
            key = (recording.session_id, tuple(sorted(epochs.items())))
            previous: dict[str, float] | None = None
            unknown = False
            if not self.busy:
                try:
                    chunks = self.library.chunks(recording.session_id)
                except _SAFE_READ_ERRORS:
                    unknown = True  # isolated (X1): the sealed total is unknown this tick
                else:
                    previous = {
                        track: sum(
                            chunk.frame_count / chunk.format.sample_rate
                            for chunk in chunks
                            if chunk.track_id == track and chunk.epoch_id != epochs[track]
                        )
                        for track in recording.formats
                    }
                    self._captured_cache = (key, previous)
            if unknown:
                self.captured.setText("수락된 오디오 (저장 확정과 별개): 확인 불가")
            else:
                if previous is None:  # C-L: while busy the same capture keeps its sealed time
                    cached = self._captured_cache
                    if cached is not None and cached[0] == key:
                        previous = cached[1]
                    else:
                        # DEF-GS01-15a: a busy resume renews every epoch. The same session's
                        # last shown time is a floor (once per key) until the exact sum.
                        shown = self._captured_shown
                        same = shown is not None and shown[0] == recording.session_id
                        previous = dict(shown[1]) if shown is not None and same else {}
                        self._captured_cache = (key, previous)
                times = []
                values: dict[str, float] = {}
                for track, fmt in recording.formats.items():
                    frames = capture_health["tracks"].get(track, {}).get("accepted_frames", 0)
                    seconds = previous.get(track, 0) + frames / fmt.sample_rate
                    values[track] = seconds
                    times.append(f"{track} {seconds:.2f}초")
                self._captured_shown = (recording.session_id, values)
                self.captured.setText("수락된 오디오 (저장 확정과 별개): " + " · ".join(times))
        else:
            self._captured_cache = None
            self.captured.setText("수락된 오디오: 없음")
        for track, meter in self.meters.items():
            from recoryn.ui.meter import peak_percent

            meter.setValue(peak_percent(blocks[track]) if track in blocks else 0)
        if self._pending_deletions:
            # Refresh only the dedicated area; recording/device alerts keep the warning slot.
            self._show_pending_deletions()
        try:
            self.ai_bridge.tick()
        except _SAFE_READ_ERRORS:
            pass  # isolated: the AI status keeps its last text; recording facts are shown

    def _alert(self, text: str) -> None:
        self._alert_text = text
        self._set_warning(text, "alert")

    def closeEvent(self, event: QCloseEvent) -> None:
        if self._closing:
            event.accept()
            return
        event.ignore()
        if self.busy:
            self._set_warning("현재 작업의 확인을 기다린 뒤 닫아주세요.", "notice", "close")
            return

        # G-P16b-2 (C-W3): a user's unconfirmed browse is confirmed by closing; the
        # re-query timer stops for good; the started write completes during shutdown.
        self.policy.commit(implicit=True)
        self._policy_retry.stop()
        self._closing_requested = True
        self.history.close()
        self.session_view.close()  # a page read still running is never applied
        self.policy.close()  # a late load/save answer is ignored from now on
        self._inventory_generation += 1
        self._inventory_requested = None
        self._pending_generation += 1
        self._pending_requested = None
        self._selection_generation += 1
        self._selection_requested = None
        self.ai_bridge.stop_playback()
        central = self.centralWidget()
        if central is not None:
            central.setEnabled(False)

        def closed(result: Any) -> None:
            # The window, and the timer it owns, may be destroyed while its control pool
            # waits for this shutdown; the application-level filter is removed either way.
            if a11y.alive(self.timer):
                self.timer.stop()
            application = QApplication.instance()
            if application is not None:
                application.removeNativeEventFilter(self._power_filter)
            self._closing = True
            if a11y.alive(self):
                self.close()

        def shutdown() -> None:
            self.recorder.close()
            self._inventory_pool.waitForDone()  # worker ACK before Library can close
            self._policy_pool.waitForDone()  # a started settings write completes first
            self.model_panel.shutdown()
            self.ai_bridge.close()
            self.consents.close()
            self.ledger.close()

        self.operation(shutdown, closed)


def _default_root(environ: Mapping[str, str]) -> Path:
    """DEF-P03-1: an empty LOCALAPPDATA is no location (as the CLI and the policy store
    read it), so the GUI never opens its library below the current folder."""
    base = environ.get("LOCALAPPDATA")
    return (Path(base) if base else Path.home()) / "Recoryn"


# G09a a-2b1 (seal addendum r7 R7-2): a maintenance control refusal of the Library
# constructor ends the start before any window exists. Closed texts by (code, control_reason);
# the final wording is b and the repair entry is a-3.
_CONTROL_START_TEXT: dict[tuple[str, ControlReason | None], str] = {
    ("MAINTENANCE_CONTROL_UNAVAILABLE", ControlReason.HEADER_CORRUPT): (
        "유지보수 제어 상태가 손상되어 라이브러리를 열지 않았습니다 · "
        "녹음 원본은 바꾸지 않았습니다. 제어 상태를 수리해야 합니다."
    ),
    ("MAINTENANCE_CONTROL_UNAVAILABLE", ControlReason.HEADER_UNREADABLE): (
        "유지보수 제어 상태를 읽지 못해 라이브러리를 열지 않았습니다 · "
        "녹음 원본은 바꾸지 않았습니다. 제어 상태를 수리해야 합니다."
    ),
    ("MAINTENANCE_CONTROL_UNAVAILABLE", ControlReason.NAMESPACE_UNAVAILABLE): (
        "앱 데이터 위치(LOCALAPPDATA)를 쓸 수 없어 라이브러리를 열지 않았습니다 · "
        "녹음 원본은 바꾸지 않았습니다. 앱 데이터 위치를 확인하세요."
    ),
    ("MAINTENANCE_RESUME_REQUIRED", None): (
        "끝나지 않은 유지보수가 있어 라이브러리를 열지 않았습니다 · "
        "녹음 원본은 바꾸지 않았습니다. 유지보수를 재개해야 합니다."
    ),
    ("MAINTENANCE_BUSY", None): (
        "다른 유지보수가 진행 중이라 라이브러리를 열지 않았습니다 · "
        "녹음 원본은 바꾸지 않았습니다. 끝난 뒤 다시 실행하세요."
    ),
}


def _control_start_text(error: BaseException) -> str | None:
    """The closed start text of an exact maintenance StateConflict; None for anything else."""
    if type(error) is not StateConflict or len(error.args) != 1:
        return None
    code = error.args[0]
    if type(code) is not str:
        return None
    return _CONTROL_START_TEXT.get((code, control_reason(error)))


def _show_control_refusal(text: str) -> None:
    """A refused library start, said before any window exists."""
    QMessageBox.critical(None, "Recoryn", text)


def _show_root_rejection(text: str) -> None:
    """GF-14: a refused library root, said before any window exists."""
    QMessageBox.critical(None, "Recoryn", text)


def run(root: str | None = None) -> int:
    application = QApplication.instance() or QApplication(sys.argv[:1])
    data = Path(root) if root else _default_root(os.environ)
    try:
        library = Library(data, defer_history=True)
    except StorageRootRejected as error:
        from recoryn.app.storage_root import storage_root_text

        _show_root_rejection(storage_root_text(error.reason))
        return 1
    except StateConflict as error:
        text = _control_start_text(error)
        if text is None:
            raise
        _show_control_refusal(text)
        return 1
    with library:
        window = user_window(library)
        window.show()
        return application.exec()
