"""pytest plugin (review-root-r2): record which recoryn modules the test process actually imported."""

import hashlib
import json
import os
import sys


def _info(name):
    module = sys.modules.get(name)
    path = getattr(module, "__file__", None)
    if not path:
        return None
    with open(path, "rb") as handle:
        data = handle.read()
    return {
        "file": path,
        "sha256_lf": hashlib.sha256(data.replace(b"\r\n", b"\n")).hexdigest(),
        "has_crlf": b"\r\n" in data,
    }


def pytest_sessionfinish(session, exitstatus):
    out = os.environ.get("R2PROBE_OUT")
    if not out:
        return
    names = ("recoryn.ui.ai_bridge", "recoryn.ui.main", "recoryn.storage.library")
    tests = sorted(n for n in sys.modules if "test_g11b_live_tick_defense_ui" in n)
    record = {n: _info(n) for n in names}
    record["test_modules"] = {n: _info(n) for n in tests}
    with open(out, "w", encoding="utf-8") as handle:
        json.dump(record, handle, ensure_ascii=False, indent=1)
