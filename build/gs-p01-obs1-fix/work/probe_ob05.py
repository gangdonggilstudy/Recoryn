"""Diagnostic only (not a test): OB-05 flow, records what the post-heal close does."""
import json, os, sys, time
sys.path.insert(0, os.environ["PYTHONPATH"])
sys.path.insert(0, os.path.join(os.path.dirname(os.environ["PYTHONPATH"]), "tests", "ui"))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import types, tempfile, pathlib
from PySide6.QtWidgets import QApplication
import recoryn.ui.main as main_module
from recoryn.app.device_policy import DevicePolicyStore
from recoryn.app.desktop import DesktopRecorder
from recoryn.domain import AudioFormat
from recoryn.storage import Library
from recoryn.ui.main import MainWindow
FMT = AudioFormat(48000, 1)
devices = types.ModuleType("recoryn.capture.devices"); devices.probe_device = lambda d, loopback=False: FMT
sys.modules["recoryn.capture.devices"] = devices
base = pathlib.Path(tempfile.mkdtemp(prefix="ob05-"))
main_module.default_policy_store = lambda: DevicePolicyStore(base / "pol" / "device-policy.json")
os.environ["LOCALAPPDATA"] = str(base / "LocalAppData")
from test_operation_busy_ui import Source, wait  # same fixture helpers (tests/ui on path)
app = QApplication.instance() or QApplication([])
out = []
for trial in range(5):
    root = base / f"lib{trial}"; library = Library(root); source = Source()
    window = MainWindow(library, recorder=DesktopRecorder(library, lambda d, l: source))
    window.timer.stop(); window.show()
    window.microphone.addItem("fake mic", "fake-id"); window.microphone.setCurrentIndex(window.microphone.count() - 1)
    wait(app, lambda: not (window.busy or window._inventory_loading)); window.start_recording(); wait(app, lambda: not window.busy)
    residue = root / "deletion-journal" / ".tmp-obs1-fix"; residue.write_bytes(b"{")
    window.stop_button.click(); wait(app, lambda: not window.busy)
    after_stop = {"warning": window.warning.text(), "mode": window.recorder.capture_progress().control_mode,
                  "storage_failed": window.recorder.capture_progress().storage_failed}
    residue.unlink()
    window.close(); t0 = time.monotonic(); ok = wait(app, lambda: window._closing, timeout=15)
    out.append({"trial": trial, "after_stop": after_stop, "closed": ok, "close_s": round(time.monotonic() - t0, 2),
                "busy": window.busy, "warning": window.warning.text(), "closing_requested": window._closing_requested,
                "storage_failed": window.recorder.capture_progress().storage_failed})
    if not window._closing:
        window.busy = False; window._closing = True; window.close()
    if window.recorder.recording is not None:
        try: window.recorder.recording.join_writer()
        except Exception as e: out[-1]["join"] = repr(e)
    library.close()
print(json.dumps(out, ensure_ascii=False, indent=1))
