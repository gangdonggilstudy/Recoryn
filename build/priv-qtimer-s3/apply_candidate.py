"""PRIV-QTIMER-S3 candidate builder.

Reads the BASE files as LF bytes from ``git show cf1e561:<path>``, applies the two prototype
changes with exact-once string replacements (no ``patch``), writes LF files under
``build/priv-qtimer-s3/candidate/`` and checks that the regenerated unified diff equals the
prototype diff byte for byte.

Usage: python build/priv-qtimer-s3/apply_candidate.py
"""

from __future__ import annotations

import difflib
import hashlib
import subprocess
import sys
from pathlib import Path

BASE = "cf1e561"
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CANDIDATE = HERE / "candidate"

MAIN = "src/recoryn/ui/main.py"
TEST = "tests/ui/test_desktop_ui.py"
BASE_SHA256 = {
    MAIN: "194d6ae983b1e415665657ec619ec94ae2684aa6e10ea09e0192bd20877a6d64",
    TEST: "6315d1013bfbeceeea4132096f174a17d737b88bb8acda38c85c3d8a8932a24a",
}
PROTOTYPE_DIFF = {MAIN: "prototype-main.diff", TEST: "prototype-test.diff"}

MAIN_EDITS = [
    # operation(): success tail and failure must not touch a window destroyed meanwhile.
    (
        """            if done:
                done(result)
            self._update_controls()
            self._drain_power()

        def failure(code: str) -> None:
            self._tasks.discard(task)
            self.busy = False
            if self._capture_request is not None:
""",
        """            if done:
                done(result)
            if a11y.alive(self):  # deleteLater/GC can destroy the window while its task runs
                self._update_controls()
                self._drain_power()

        def failure(code: str) -> None:
            self._tasks.discard(task)
            self.busy = False
            if not a11y.alive(self):
                return  # destroyed while the task ran: no warning or control remains
            if self._capture_request is not None:
""",
    ),
    # closeEvent.closed(): guard the timer and close(); filter removal and _closing always.
    (
        """        def closed(result: Any) -> None:
            self.timer.stop()
            application = QApplication.instance()
            if application is not None:
                application.removeNativeEventFilter(self._power_filter)
            self._closing = True
            self.close()
""",
        """        def closed(result: Any) -> None:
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
""",
    ),
]

TEST_ANCHOR = """def test_meter_real_pcm_values(sample_type: str, payload: bytes, expected: int) -> None:
    block = PCMBlock("s", "mic", "e", 0, AudioFormat(48000, 1, sample_type), 1, payload, 0, 0)
    assert peak_percent(block) == expected
"""

TEST_APPENDED = """

# --- PRIV-QTIMER-S3: the close shutdown's queued completion vs. a destroyed window ----
# Hand-written oracle (not derived from main.py): case id -> (shutdown outcome, window at
# delivery, timer at close request, expected _closing, expected filter removals).
QT_S3_CASES = {
    "QT-S3-01": ("finished", "alive", "active", True, 1),
    "QT-S3-02": ("finished", "alive", "stopped", True, 1),
    "QT-S3-03": ("finished", "destroyed", "active", True, 1),
    "QT-S3-04": ("finished", "destroyed", "stopped", True, 1),
    "QT-S3-05": ("failed", "alive", "active", False, 0),
    "QT-S3-06": ("failed", "alive", "stopped", False, 0),
    "QT-S3-07": ("failed", "destroyed", "active", False, 0),
    "QT-S3-08": ("failed", "destroyed", "stopped", False, 0),
}


@pytest.mark.parametrize("case", sorted(QT_S3_CASES), ids=sorted(QT_S3_CASES))
def test_close_completion_never_touches_a_destroyed_window(
    application, monkeypatch, tmp_path: Path, case: str
) -> None:
    import sys

    import shiboken6
    from PySide6.QtCore import QEvent

    outcome, at_delivery, timer_state, closing, removals_expected = QT_S3_CASES[case]
    reported: list[BaseException] = []
    # PySide hands an exception raised in a queued Python slot to sys.excepthook.
    monkeypatch.setattr(sys, "excepthook", lambda kind, error, trace: reported.append(error))
    removed: list[object] = []
    real_remove = QApplication.removeNativeEventFilter

    def remove(app: QApplication, native_filter: object) -> None:
        removed.append(native_filter)
        real_remove(app, native_filter)

    monkeypatch.setattr(QApplication, "removeNativeEventFilter", remove)
    with Library(tmp_path / "library") as library:
        window = MainWindow(library)
        timer, power_filter = window.timer, window._power_filter
        if timer_state == "stopped":
            timer.stop()
        if outcome == "failed":
            real_close, failed_once = window.ledger.close, []

            def close_then_fail() -> None:
                real_close()  # every resource is closed; only the completion differs
                if not failed_once:
                    failed_once.append(True)
                    raise RuntimeError("fixture shutdown failure")

            monkeypatch.setattr(window.ledger, "close", close_then_fail)
        window.close()
        assert window._closing_requested and window.busy  # queued, not yet delivered
        if at_delivery == "destroyed":
            window.deleteLater()
            # What a nested loop (a modal's exec) does first: the window's destructor runs
            # before the queued completion; its control pool waits for the shutdown.
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            assert not shiboken6.isValid(window) and not shiboken6.isValid(timer)
        settle(window, application)
        assert reported == [], [repr(error) for error in reported]
        assert not window._tasks and window._closing is closing
        assert removed.count(power_filter) == removals_expected
        if at_delivery == "alive":
            assert shiboken6.isValid(window)
            assert timer.isActive() is (outcome == "failed" and timer_state == "active")
            if outcome == "failed":
                assert "OPERATION_FAILED_MEDIA_PRESERVED" in window.warning.text()
                window.close()  # the second request completes; the fixture fails once
                settle(window, application)
                assert window._closing and removed.count(power_filter) == 1
            window.deleteLater()
            QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
            application.processEvents()
            assert reported == [], [repr(error) for error in reported]
"""

TEST_EDITS = [(TEST_ANCHOR, TEST_ANCHOR + TEST_APPENDED)]


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def base_text(path: str) -> str:
    raw = subprocess.run(
        ["git", "show", f"{BASE}:{path}"], cwd=REPO, capture_output=True, check=True
    ).stdout
    assert b"\r" not in raw, f"{path}: BASE blob is not LF"
    assert sha256(raw) == BASE_SHA256[path], f"{path}: BASE sha256 {sha256(raw)}"
    return raw.decode("utf-8")


def apply(path: str, text: str, edits: list[tuple[str, str]]) -> str:
    for index, (old, new) in enumerate(edits, 1):
        count = text.count(old)
        assert count == 1, f"{path}: edit {index} anchor count {count} != 1"
        text = text.replace(old, new, 1)
    return text


def matches_prototype(path: str, before: str, after: str) -> bool:
    regenerated = "".join(
        difflib.unified_diff(
            before.splitlines(keepends=True),
            after.splitlines(keepends=True),
            fromfile=f"a/{path}",
            tofile=f"b/{path}",
            n=3,
        )
    )
    prototype = (HERE / PROTOTYPE_DIFF[path]).read_bytes()
    assert b"\r" not in prototype
    return regenerated.encode("utf-8") == prototype


def main() -> int:
    ok = True
    for path, edits in ((MAIN, MAIN_EDITS), (TEST, TEST_EDITS)):
        before = base_text(path)
        after = apply(path, before, edits)
        data = after.encode("utf-8")
        assert b"\r" not in data
        target = CANDIDATE / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)
        same = matches_prototype(path, before, after)
        ok = ok and same
        print(f"{path}: LF bytes={len(data)} sha256={sha256(data)} prototype_diff_equal={same}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
