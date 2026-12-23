"""GD-27: minimal wait in tests/ui/test_track_health_ui.py (BASE 6a69f8c), meaning unchanged."""
import hashlib
import pathlib

BASE = pathlib.Path("D:/project/Recoryn/build/gs-p01b/run/base-lf/tests/ui/test_track_health_ui.py")
OUT = pathlib.Path("D:/project/Recoryn/build/gs-p01b/candidate/tests/ui/test_track_health_ui.py")
text = BASE.read_bytes().decode("utf-8")
old = """            window.sessions.setCurrentItem(items["other"])
            selected_text = window.details.toPlainText()
"""
new = """            window.sessions.setCurrentItem(items["other"])
            # GS-P01b (GD-27): selection details are read asynchronously; wait for them.
            until = time.monotonic() + 5
            while "세션 상태 확인 중" in window.details.toPlainText() and time.monotonic() < until:
                application.processEvents()
                time.sleep(0.001)
            selected_text = window.details.toPlainText()
"""
assert text.count(old) == 1
text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
