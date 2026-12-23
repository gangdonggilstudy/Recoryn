"""GS-P01-X1-TICK-FIX: BASE 6a69f8c main.py -> candidate (exact replacements, each once)."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")
BASE = ROOT / "run/base-lf/src/recoryn/ui/main.py"
OUT = ROOT / "candidate/src/recoryn/ui/main.py"
text = BASE.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("91d9ee8f"), "BASE hash"

CONST_OLD = "_REFUSALS = {\n"
CONST_NEW = '''# The one safe read-failure set: StateConflict and ValidationError are ValueErrors.
_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = (KeyError, ValueError, OSError, sqlite3.Error)

_REFUSALS = {
'''

TICK_START = "    def _tick(self) -> None:\n"
TICK_END = "    def _alert(self, text: str) -> None:\n"
NEW_TICK = '''    def _tick(self) -> None:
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

            self.track_health.setText("\\n".join(track_health_lines(capture_health)))
            if capture_health["storage_failed"]:
                self.indicator.setText("저장 오류 · 녹음 지속을 확인할 수 없습니다")
                self._alert("확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.")
            elif any(track["dropped_frames"] for track in capture_health["tracks"].values()):
                self._alert(
                    "오디오 저장 큐 포화로 유실된 프레임이 있습니다. 건강 정보에 누계를 보존합니다."
                )
            try:
                chunks = [] if self.busy else self.library.chunks(recording.session_id)
            except _SAFE_READ_ERRORS:
                chunks = None  # isolated: the sealed total is unknown this tick
            if chunks is None:
                self.captured.setText("수락된 오디오 (저장 확정과 별개): 확인 불가")
            else:
                times = []
                epochs = recording.epochs
                for track, fmt in recording.formats.items():
                    previous = sum(
                        chunk.frame_count / chunk.format.sample_rate
                        for chunk in chunks
                        if chunk.track_id == track and chunk.epoch_id != epochs[track]
                    )
                    frames = capture_health["tracks"].get(track, {}).get("accepted_frames", 0)
                    times.append(f"{track} {previous + frames / fmt.sample_rate:.2f}초")
                self.captured.setText("수락된 오디오 (저장 확정과 별개): " + " · ".join(times))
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

'''

assert text.count(CONST_OLD) == 1
text = text.replace(CONST_OLD, CONST_NEW)
assert text.count(TICK_START) == 1 and text.count(TICK_END) == 1
i, j = text.index(TICK_START), text.index(TICK_END)
old_tick = text[i:j]
assert "self.ai_bridge.tick()\n        blocks, health" in old_tick
text = text[:i] + NEW_TICK + text[j:]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
