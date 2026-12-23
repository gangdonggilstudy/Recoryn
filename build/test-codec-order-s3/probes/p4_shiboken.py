"""P4: identify the PySide6/shiboken6 import hook and its exception handling (read-only)."""
import builtins
import dis
import io
import json
import sys

before = builtins.__import__
import PySide6  # noqa: E402
import PySide6.QtCore  # noqa: E402,F401
after = builtins.__import__
mods = sorted(n for n in sys.modules if n.startswith("shibokensupport"))
info = {"pyside": PySide6.__version__, "replaced": before is not after, "hook": repr(after),
        "hook_module": getattr(after, "__module__", None),
        "hook_file": getattr(getattr(after, "__code__", None), "co_filename", None),
        "shibokensupport_modules": mods}
feat = sys.modules.get("shibokensupport.feature")
if feat is not None:
    fn = getattr(feat, "_mod_uses_pyside", None)
    info["has__mod_uses_pyside"] = fn is not None
    if fn is not None:
        buf = io.StringIO()
        dis.dis(fn, file=buf)
        text = buf.getvalue()
        info["mod_uses_pyside_names"] = list(fn.__code__.co_names)
        info["mod_uses_pyside_dis_except_lines"] = [l.strip() for l in text.splitlines()
                                                    if "LOAD_GLOBAL" in l and ("Error" in l or "Exception" in l)]
    loader = getattr(feat, "__loader__", None)
    try:
        src = loader.get_source("shibokensupport.feature") if loader else None
    except Exception as e:  # noqa: BLE001
        src = None
        info["source_error"] = repr(e)
    if src:
        lines = src.splitlines()
        start = next((i for i, l in enumerate(lines) if "def _mod_uses_pyside" in l), None)
        imp = next((i for i, l in enumerate(lines) if "def feature_imported" in l), None)
        info["source__mod_uses_pyside"] = lines[start:start + 30] if start is not None else None
        info["source_feature_imported"] = lines[imp:imp + 25] if imp is not None else None
open(sys.argv[1], "w", encoding="utf8").write(json.dumps(info, indent=2) + "\n")
print(json.dumps({k: info.get(k) for k in ("pyside", "replaced", "hook", "hook_file", "has__mod_uses_pyside",
                                           "mod_uses_pyside_dis_except_lines")}))
