"""GS-P01-OBS1-FIX: exact single replacements on the LF BASE main.py (4d7b297)."""
import pathlib, sys

path = pathlib.Path(sys.argv[1])
text = path.read_text(encoding="utf-8")
EDITS = [
    (
        """        if self.busy:
            return
        self.busy = True
        self._update_controls()
        task = Task(action)
        self._tasks.add(task)
""",
        """        if self.busy:
            return
        self.busy = True
        try:
            task = Task(action)
        except BaseException:
            self.busy = False  # nothing was started, so no completion would clear it
            raise
        self._tasks.add(task)
""",
    ),
    (
        """        task.signals.finished.connect(success)
        task.signals.failed.connect(failure)
        self.pool.start(task)

    def _update_controls(self) -> None:
        active = False
        if self.recorder.session_id:
            active = self.library.get_session(self.recorder.session_id).state in {
                SessionState.RECORDING,
                SessionState.PAUSED,
            }
        self.record_button.setEnabled(not self.busy and not active)
        self.pause_button.setEnabled(not self.busy and active)
        self.stop_button.setEnabled(not self.busy and active)
        for combo in (self.microphone, self.system):
            combo.setEnabled(not self.busy and not active)
        self.devices_button.setEnabled(not self.busy and not active)
""",
        """        try:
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
        \"\"\"Whether the recorder's session records or pauses; None when unknown.

        Recorder memory decides first. Storage is read only for modes memory cannot
        settle, and a failed read means unknown instead of an exception.
        \"\"\"
        session_id = self.recorder.session_id
        if not session_id:
            return False
        mode = self.recorder.capture_progress().control_mode
        if mode in {"STARTING", "ACTIVE", "PAUSED"}:
            return True
        if mode == "ENDED":
            return False
        try:
            state = self.library.get_session(session_id).state
        except (KeyError, ValueError, OSError, sqlite3.Error):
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
""",
    ),
]
for old, new in EDITS:
    assert text.count(old) == 1, (old[:60], text.count(old))
    text = text.replace(old, new)
path.write_text(text, encoding="utf-8", newline="\n")
print("applied", len(EDITS))
