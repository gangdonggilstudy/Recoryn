"""P2: isolate the mechanism without pytest. One variant per fresh interpreter.

usage: python -I -B p2_mechanism.py <tree> <variant> <out.json>
variants:
  plain            no PySide6, no warm-up
  pyside           import PySide6.QtCore first, no warm-up
  pyside_encode    PySide6 + "".encode("utf-16-le") warm-up before guard
  pyside_lookup    PySide6 + codecs.lookup("utf-16-le") warm-up before guard
  pyside_import    PySide6 + import encodings.utf_16_le (module only) before guard
  pyside_spell     PySide6 + warm-up with "utf-16-le", guarded call uses spelling "UTF_16_LE"
The guarded call is recoryn.schema._mb_name("a") with os.stat/os.lstat/os.listdir/os.scandir
and builtins.open/io.open replaced by recorders that raise like tests' _management_no_io.
An audit hook records open/os.listdir/import events during the guarded call only.
"""
import builtins
import io
import json
import os
import sys
from pathlib import Path

tree = Path(sys.argv[1]).resolve()
variant = sys.argv[2]
out = Path(sys.argv[3]).resolve()
sys.path.insert(0, str(tree / "src"))
KEY = "encodings.utf_16_le"
rec = {"variant": variant, "python": sys.version, "start_has_codec": KEY in sys.modules}

from recoryn import schema as s  # noqa: E402

rec["schema_file"] = s.__file__
rec["after_schema_has_codec"] = KEY in sys.modules
orig_import = builtins.__import__
if variant.startswith("pyside"):
    import PySide6.QtCore  # noqa: F401
rec["builtins_import_replaced"] = builtins.__import__ is not orig_import
rec["builtins_import"] = repr(builtins.__import__)
if variant in ("pyside_encode", "pyside_spell"):
    "".encode("utf-16-le")
elif variant == "pyside_lookup":
    import codecs
    codecs.lookup("utf-16-le")
elif variant == "pyside_import":
    import encodings.utf_16_le  # noqa: F401
rec["before_guard_has_codec"] = KEY in sys.modules

audit = {"on": False, "events": []}


def hook(event, args):
    if audit["on"] and event in ("open", "os.listdir", "os.scandir", "import"):
        audit["events"].append([event, [str(a)[:160] for a in args[:2]]])


sys.addaudithook(hook)
attempts = []


def denied(name, real):
    def stop(*a, **k):
        frames, f = [], sys._getframe(1)
        while f is not None and len(frames) < 14:
            frames.append(f"{f.f_code.co_filename}:{f.f_lineno}:{f.f_code.co_name}")
            f = f.f_back
        attempts.append({"name": name, "args": [str(x)[:160] for x in a], "frames": frames})
        raise AssertionError("MANAGEMENT_IO_ATTEMPT:" + name)
    return stop


targets = [(os, n) for n in ("stat", "lstat", "listdir", "scandir", "open")] + [(builtins, "open"), (io, "open")]
saved = [(o, n, getattr(o, n)) for o, n in targets]
spell = "UTF_16_LE" if variant == "pyside_spell" else None
for o, n, real in saved:
    setattr(o, n, denied(o.__name__ + "." + n, real))
audit["on"] = True
try:
    if spell:
        result = len("a".encode(spell))
    else:
        result = s._mb_name("a")
    error = None
except BaseException as exc:  # noqa: BLE001
    result, error = None, f"{type(exc).__name__}: {exc}"
finally:
    audit["on"] = False
    for o, n, real in saved:
        setattr(o, n, real)
rec.update(result=result, error=error, attempts=attempts[:2], attempt_count=len(attempts),
           audit_events=audit["events"][:12], audit_count=len(audit["events"]),
           after_guard_has_codec=KEY in sys.modules)
out.write_text(json.dumps(rec, indent=2) + "\n", encoding="utf8")
print(json.dumps({k: rec[k] for k in ("variant", "builtins_import_replaced", "before_guard_has_codec", "result",
                                      "error", "attempt_count", "audit_count", "after_guard_has_codec")}))
