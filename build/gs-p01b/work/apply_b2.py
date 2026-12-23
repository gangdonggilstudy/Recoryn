"""GS-P01b r2: BASE (2b8275a + X1-TICK-FIX candidate) main.py -> candidate.

Reuses the r1 selection block (work/apply_b.py NEW_SEL, read from that file) and adds the
GS-P01b-only _tick parts on top of X1 (C-L busy cache, no recording -> none). Every
replacement must match exactly once.
"""
import hashlib
import pathlib

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01b")
BASE = HERE / "run/base2-lf/src/recoryn/ui/main.py"
OUT = HERE / "candidate/src/recoryn/ui/main.py"
text = BASE.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("03105b52"), "BASE (X1 candidate)"

r1 = (HERE / "work/apply_b.py").read_text(encoding="utf-8")
ns: dict = {}
start, end = r1.index("NEW_SEL = '''"), r1.index("NEW_TICK = '''")
exec(r1[start:end], ns)  # defines NEW_SEL only (a string literal)
NEW_SEL: str = ns["NEW_SEL"]
RESET = "            panel.versions.clear()\n"
assert NEW_SEL.count(RESET) == 1
NEW_SEL = NEW_SEL.replace(RESET, RESET + "            panel.summary_candidates.clear()\n")

E = []
CONST = (
    "_SAFE_READ_ERRORS: tuple[type[BaseException], ...] = "
    "(KeyError, ValueError, OSError, sqlite3.Error)\n"
)
E.append((CONST, CONST + '_SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. '
          '새로고침하세요."\n_SELECTION_PENDING = "세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다"\n'))

E.append(("        self._review_details: tuple[str, int, str] | None = None\n",
"""        self._review_details: tuple[str, int, str] | None = None
        # GS-P01b C-R1: selection details are read on the reader pool, newest request wins.
        self._selection_generation = 0
        self._selection_session: str | None = None
        self._selection_shown: str | None = None  # last selection whose read applied
        self._selection_requested: tuple[int, str, int] | None = None
        self._selection_tasks: set[Task] = set()
        self._details_writes = 0  # details writes by any path but a selection result
        self._own_details_write = False
        self._captured_cache: tuple[tuple[Any, ...], dict[str, float]] | None = None
"""))

E.append(("""        self.details.setAccessibleName("세션 상태와 복구 정보")\n""",
"""        self.details.setAccessibleName("세션 상태와 복구 정보")
        self.details.textChanged.connect(self._details_written)
"""))

E.append(("""        except (ValueError, OSError):
            sessions = []""", """        except _SAFE_READ_ERRORS:
            sessions = []"""))

E.append(("""        paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED
""", """        try:
            paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED
        except _SAFE_READ_ERRORS:
            # C-R5: recorder memory decides, as the control read model does (OBS1-FIX).
            mode = self.recorder.capture_progress().control_mode
            if mode not in {"PAUSED", "ACTIVE", "STARTING"}:
                return
            paused = mode == "PAUSED"
"""))

E.append(("""            text = "\\n".join(recovery_view(result, chunks, health).lines())
            self._review_details = (
                session_id,
                self.library.get_session(session_id).state_version,
                text,
            )
            self.details.setPlainText(text)
""", """            self._pin_review(session_id, "\\n".join(recovery_view(result, chunks, health).lines()))
"""))

E.append(("""            text = "\\n".join(finalize_lines(result, chunks, health))
            self._review_details = (
                session_id,
                self.library.get_session(session_id).state_version,
                text,
            )
            self.details.setPlainText(text)
""", """            self._pin_review(session_id, "\\n".join(finalize_lines(result, chunks, health)))
"""))

E.append(("""        self._pending_generation += 1
        self._pending_requested = None
        self.ai_bridge.stop_playback()""", """        self._pending_generation += 1
        self._pending_requested = None
        self._selection_generation += 1
        self._selection_requested = None
        self.ai_bridge.stop_playback()"""))

# C-L on top of X1: busy reuses the same capture's sealed time; no recording -> none.
E.append(("""            try:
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
""", """            epochs = recording.epochs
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
                    previous = cached[1] if cached is not None and cached[0] == key else {}
                times = []
                for track, fmt in recording.formats.items():
                    frames = capture_health["tracks"].get(track, {}).get("accepted_frames", 0)
                    seconds = previous.get(track, 0) + frames / fmt.sample_rate
                    times.append(f"{track} {seconds:.2f}초")
                self.captured.setText("수락된 오디오 (저장 확정과 별개): " + " · ".join(times))
        else:
            self._captured_cache = None
            self.captured.setText("수락된 오디오: 없음")
        for track, meter in self.meters.items():
"""))

SEL_START = "    def _session_selected(self, current: Any = None, previous: Any = None) -> None:\n"
SEL_END = "    def _refusal(self, error: Exception) -> dict[str, str] | None:\n"
assert text.count(SEL_START) == 1 and text.count(SEL_END) == 1
i, j = text.index(SEL_START), text.index(SEL_END)
assert "self.library.capture_health(session_id)" in text[i:j]
text = text[:i] + NEW_SEL + text[j:]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
