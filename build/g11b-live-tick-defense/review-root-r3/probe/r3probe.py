"""R3 checker pytest plugin: record which recoryn files were actually imported.

Writes JSON to $R3_PROBE_OUT at session finish: path and LF sha256 of ai_bridge.py, main.py
and the G11b test module, plus the per-outcome counts.
"""
import hashlib
import json
import os
import sys
from pathlib import Path

_COUNTS: dict[str, int] = {}
_FAILED: list[str] = []


def _lf_sha(path: str | None) -> str | None:
    if not path:
        return None
    data = Path(path).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def pytest_runtest_logreport(report):  # noqa: D103
    if report.when == "call" or report.outcome != "passed":
        key = f"{report.when}:{report.outcome}"
        _COUNTS[key] = _COUNTS.get(key, 0) + 1
        if report.outcome == "failed":
            _FAILED.append(report.nodeid)


def pytest_sessionfinish(session, exitstatus):  # noqa: D103
    out = os.environ.get("R3_PROBE_OUT")
    if not out:
        return
    mods = {}
    for name in ("recoryn.ui.ai_bridge", "recoryn.ui.main", "recoryn"):
        mod = sys.modules.get(name)
        path = getattr(mod, "__file__", None) if mod else None
        mods[name] = {"file": path, "lf_sha256": _lf_sha(path) if name != "recoryn" else None}
    test_mods = [m for n, m in sys.modules.items() if n.endswith("test_g11b_live_tick_defense_ui")]
    test_path = getattr(test_mods[0], "__file__", None) if test_mods else None
    mods["test_module"] = {"file": test_path, "lf_sha256": _lf_sha(test_path)}
    payload = {"exitstatus": int(exitstatus), "counts": _COUNTS, "failed": _FAILED, "modules": mods}
    Path(out).write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
