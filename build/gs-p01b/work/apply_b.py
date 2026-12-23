"""GS-P01b: BASE 6a69f8c main.py -> candidate. Every replacement must match exactly once."""
import hashlib
import pathlib

BASE = pathlib.Path("D:/project/Recoryn/build/gs-p01b/run/base-lf/src/recoryn/ui/main.py")
OUT = pathlib.Path("D:/project/Recoryn/build/gs-p01b/candidate/src/recoryn/ui/main.py")
text = BASE.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("91d9ee8f"), "BASE hash"
E = []

E.append(("_REFUSALS = {\n", '''# C-R6: the one safe read-failure set every synchronous guard below shares.
_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = (KeyError, ValueError, OSError, sqlite3.Error)
_SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
_SELECTION_PENDING = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"

_REFUSALS = {
'''))

E.append(("        self._review_details: tuple[str, int, str] | None = None\n",
'''        self._review_details: tuple[str, int, str] | None = None
        # GS-P01b C-R1: selection details are read on the reader pool, newest request wins.
        self._selection_generation = 0
        self._selection_session: str | None = None
        self._selection_shown: str | None = None  # last selection whose read applied
        self._selection_requested: tuple[int, str, int] | None = None
        self._selection_tasks: set[Task] = set()
        self._details_writes = 0  # details writes by any path but a selection result
        self._own_details_write = False
        self._captured_cache: tuple[tuple[Any, ...], dict[str, float]] | None = None
'''))

E.append(('''        self.details.setAccessibleName("세션 상태와 복구 정보")\n''',
'''        self.details.setAccessibleName("세션 상태와 복구 정보")
        self.details.textChanged.connect(self._details_written)
'''))

E.append(('''        except (ValueError, OSError):
            sessions = []''', '''        except _SAFE_READ_ERRORS:
            sessions = []'''))

E.append(('''        paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED
''', '''        try:
            paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED
        except _SAFE_READ_ERRORS:
            # C-R5: recorder memory decides, as the control read model does (OBS1-FIX).
            mode = self.recorder.capture_progress().control_mode
            if mode not in {"PAUSED", "ACTIVE", "STARTING"}:
                return
            paused = mode == "PAUSED"
'''))

E.append(('''            text = "\\n".join(recovery_view(result, chunks, health).lines())
            self._review_details = (
                session_id,
                self.library.get_session(session_id).state_version,
                text,
            )
            self.details.setPlainText(text)
''', '''            self._pin_review(session_id, "\\n".join(recovery_view(result, chunks, health).lines()))
'''))

E.append(('''            text = "\\n".join(finalize_lines(result, chunks, health))
            self._review_details = (
                session_id,
                self.library.get_session(session_id).state_version,
                text,
            )
            self.details.setPlainText(text)
''', '''            self._pin_review(session_id, "\\n".join(finalize_lines(result, chunks, health)))
'''))

E.append(('''        self._pending_generation += 1
        self._pending_requested = None
        self.ai_bridge.stop_playback()''', '''        self._pending_generation += 1
        self._pending_requested = None
        self._selection_generation += 1
        self._selection_requested = None
        self.ai_bridge.stop_playback()'''))

NEW_SEL = '''    def _session_selected(self, current: Any = None, previous: Any = None) -> None:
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
            return
        entry = self._inventory.get(session_id)
        if entry is not None and entry.get("inspection_error"):
            self.ai_bridge.panel.setEnabled(False)
            self._selection_shown = None
            self._set_selection_details(
                f"세션: {session_id}\\n" + _REFUSALS[str(entry["inspection_error"])]
            )
            return
        if entry is not None and entry["state"] == "DIRECTORY_ONLY":
            # No catalog row yet: show the inventory, never the AI panel for it.
            # Preserve previous edit input, but make every AI/edit control inert.
            self.ai_bridge.panel.setEnabled(False)
            self._selection_shown = None
            self._set_selection_details("\\n".join(directory_only_lines(entry)))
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
            f"세션: {session_id}\\n녹음 상태: {session.state.value}\\n확정 청크: {len(chunks)}\\n"
            f"원본 트랙: {', '.join(sorted({item.track_id for item in chunks}))}\\n"
            f"건강 정보: {health}\\n\\n"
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

'''

NEW_TICK = '''    def _tick(self) -> None:
        self._request_history()
        if self._closing_requested:
            return
        if self._started_at is not None:
            seconds = int(time.monotonic() - self._started_at)
            self.elapsed.setText(f"{seconds // 3600:02}:{seconds // 60 % 60:02}:{seconds % 60:02}")
        # C-R4 (GD-26): recording, device and storage facts come first, so an AI or
        # storage read failure below never hides them.
        blocks, health = self.recorder.observations()
        if health:
            self._alert("장치 상태: " + str(health[-1].get("code", "CAPTURE_WARNING")))
        for track, meter in self.meters.items():
            from recoryn.ui.meter import peak_percent

            meter.setValue(peak_percent(blocks[track]) if track in blocks else 0)
        if self._pending_deletions:
            # Refresh only the dedicated area; recording/device alerts keep the warning slot.
            self._show_pending_deletions()
        recording = self.recorder.recording
        if recording is not None:
            self._show_capture_status()
            capture_health = recording.health_snapshot()
            from recoryn.app.status import track_health_lines

            self.track_health.setText("\\n".join(track_health_lines(capture_health)))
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
            if not self.busy:
                try:
                    chunks = self.library.chunks(recording.session_id)
                except _SAFE_READ_ERRORS:
                    chunks = None  # C-R4: isolated; the cached sealed time stays shown
                if chunks is not None:
                    previous = {
                        track: sum(
                            chunk.frame_count / chunk.format.sample_rate
                            for chunk in chunks
                            if chunk.track_id == track and chunk.epoch_id != epochs[track]
                        )
                        for track in recording.formats
                    }
                    self._captured_cache = (key, previous)
            if previous is None:  # C-L: busy or unreadable, the same capture keeps its cache
                cached = self._captured_cache
                previous = cached[1] if cached is not None and cached[0] == key else {}
            times = []
            for track, fmt in recording.formats.items():
                frames = capture_health["tracks"].get(track, {}).get("accepted_frames", 0)
                times.append(f"{track} {previous.get(track, 0) + frames / fmt.sample_rate:.2f}초")
            self.captured.setText("수락된 오디오 (저장 확정과 별개): " + " · ".join(times))
        else:
            self._captured_cache = None
            self.captured.setText("수락된 오디오: 없음")
        try:
            self.ai_bridge.tick()
        except _SAFE_READ_ERRORS:
            pass  # C-R4: isolated; the AI status keeps its last text until a later tick

'''


def swap(text: str, start: str, end: str, new: str, must: str) -> str:
    assert text.count(start) == 1 and text.count(end) == 1, (start, end)
    i, j = text.index(start), text.index(end)
    assert must in text[i:j], must
    return text[:i] + new + text[j:]


text = swap(
    text,
    "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n",
    "    def _refusal(self, error: Exception) -> dict[str, str] | None:\n",
    NEW_SEL,
    "self.library.capture_health(session_id)",
)
text = swap(
    text,
    "    def _tick(self) -> None:\n",
    "    def _alert(self, text: str) -> None:\n",
    NEW_TICK,
    "self.ai_bridge.tick()",
)
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
