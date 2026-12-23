"""Run one pytest selection in this fresh interpreter and record codec state.

usage: python -I -B run_node.py <tree> <out.json> <prewarm> <trace:0|1> -- <pytest args...>
prewarm: none | encode | import | lookup
"""
import json
import os
import sys
import traceback
from pathlib import Path

tree = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2]).resolve()
prewarm = sys.argv[3]
trace = sys.argv[4] == "1"
assert sys.argv[5] == "--"
args = sys.argv[6:]
assert Path.cwd() == tree, (Path.cwd(), tree)
sys.path.insert(0, str(tree / "src"))
U2ENV = os.environ.get("CODEC_PROBE_U2ENV")
if U2ENV:
    # Mirror stage-4-r2 regression2338-r1/run.py child(): base python, explicit venv site-packages,
    # platform.uname() warm-up and socket audit hook.
    import platform
    sys.path[:0] = [str(tree / "src"), str(tree), U2ENV]
    platform.uname()

    def _guard(event, args):
        if event.startswith("socket."):
            raise RuntimeError("NETWORK_FORBIDDEN:" + event)

    sys.addaudithook(_guard)

KEY = "encodings.utf_16_le"
record = {"u2env": U2ENV, "sys_path": list(sys.path), "argv": sys.argv, "python": sys.executable, "version": sys.version, "pid": os.getpid(),
          "prewarm": prewarm, "startup_has_codec": KEY in sys.modules}
for step in prewarm.split("+"):
    if step == "pyside":
        # Stand-in for an earlier test that imported PySide6 (e.g. history_application fixture).
        import PySide6.QtCore  # noqa: F401
    elif step == "encode":
        "".encode("utf-16-le")
    elif step == "import":
        import encodings.utf_16_le  # noqa: F401
    elif step == "lookup":
        import codecs
        codecs.lookup("utf-16-le")
    else:
        assert step == "none", step
record["builtins_import"] = repr(__import__("builtins").__import__)
record["after_prewarm_has_codec"] = KEY in sys.modules

import pytest  # noqa: E402

stops = []

def profiler(frame, event, arg):
    if event == "call" and frame.f_code.co_name == "stop" and "tests" in frame.f_code.co_filename:
        stops.append({"name": frame.f_locals.get("name"),
                      "stack": traceback.format_stack(frame.f_back)[-25:]})

class Plugin:
    def __init__(self):
        self.calls = []
        self.reports = []

    def pytest_sessionstart(self, session):
        record["rootpath"] = str(session.config.rootpath)
        record["inipath"] = str(session.config.inipath)

    def pytest_collection_finish(self, session):
        record["collected"] = len(session.items)
        record["after_collection_has_codec"] = KEY in sys.modules

    def pytest_runtest_call(self, item):
        self.calls.append({"node": item.nodeid, "codec_before_call": KEY in sys.modules})
        if trace:
            sys.setprofile(profiler)

    def pytest_runtest_teardown(self, item):
        sys.setprofile(None)
        if self.calls and self.calls[-1]["node"] == item.nodeid:
            self.calls[-1]["codec_after_call"] = KEY in sys.modules

    def pytest_runtest_logreport(self, report):
        if report.when == "call" or report.outcome != "passed":
            self.reports.append({"node": report.nodeid, "when": report.when,
                                 "outcome": report.outcome,
                                 "longrepr_tail": str(report.longrepr)[-1500:] if report.failed else None})

DETECT = os.environ.get("CODEC_PROBE_DETECT") == "1"
detections = []
_last_state = {}


def _import_state():
    import encodings
    enc_dir = encodings.__path__[0]
    return {
        "meta_path": [repr(f) for f in sys.meta_path],
        "path_hooks": [repr(h) for h in sys.path_hooks],
        "encodings_finder": repr(sys.path_importer_cache.get(enc_dir, "<missing>")),
        "profile": repr(sys.getprofile()),
        "trace": repr(sys.gettrace()),
        "os_stat": repr(os.stat),
        "builtins_import": repr(__import__("builtins").__import__),
        "pyside_loaded": sorted(n for n in sys.modules if n.split(".")[0] in ("PySide6", "shiboken6", "shibokensupport"))[:5],
    }


def _detect(nodeid):
    """Find (not import) a not-yet-loaded stdlib codec module while os.stat records callers."""
    import importlib.util
    real = os.stat
    seen = []

    def recording(*a, **k):
        # No linecache/traceback here: they call os.stat themselves (recursion in r05).
        frames, f = [], sys._getframe(1)
        while f is not None and len(frames) < 25:
            frames.append(f"{f.f_code.co_filename}:{f.f_lineno}:{f.f_code.co_name}")
            f = f.f_back
        seen.append({"args": [str(x) for x in a], "frames": frames})
        return real(*a, **k)

    probe = "encodings.utf_16_be"
    assert probe not in sys.modules
    os.stat = recording
    try:
        importlib.util.find_spec(probe)
    finally:
        os.stat = real
    state = _import_state()
    changed = {k: v for k, v in state.items() if _last_state.get(k) != v}
    _last_state.update(state)
    if seen or changed:
        detections.append({"after": nodeid, "os_stat_calls": len(seen), "first_stack": seen[:1],
                           "changed": changed})


class DetectPlugin:
    def pytest_collection_finish(self, session):
        if DETECT:
            _detect("<after collection>")

    def pytest_runtest_logreport(self, report):
        if DETECT and report.when == "teardown":
            _detect(report.nodeid)


plugin = Plugin()
code = pytest.main(args, plugins=[plugin, DetectPlugin()])
record["returncode"] = int(code)
record["calls"] = plugin.calls
record["reports"] = plugin.reports
record["outcomes"] = {}
for r in plugin.reports:
    record["outcomes"][r["outcome"]] = record["outcomes"].get(r["outcome"], 0) + 1
record["detections"] = detections
record["stops"] = stops[:3]
record["stop_count"] = len(stops)
record["recoryn_origins"] = sorted({str(m.__file__) for n, m in list(sys.modules.items())
                                   if (n == "recoryn" or n.startswith("recoryn.")) and getattr(m, "__file__", None)})
record["origins_in_tree"] = all(Path(p).resolve().is_relative_to(tree) for p in record["recoryn_origins"])
record["end_has_codec"] = KEY in sys.modules
out.write_text(json.dumps(record, indent=2) + "\n", encoding="utf8")
print(json.dumps({"detections": len(detections), "detections_with_stat": sum(1 for d in detections if d["os_stat_calls"])} | {k: record[k] for k in ("returncode", "outcomes", "startup_has_codec", "after_prewarm_has_codec",
                                         "after_collection_has_codec", "end_has_codec", "stop_count",
                                         "origins_in_tree")}))
sys.exit(code)
