"""P5: dynamic inventory of lazy imports / codec searches inside guarded management calls.

usage: python -I -B p5_dynamic_lazy.py <tree> <plain|pyside> <warm:0|1> <out.json>
Decodes every caw/can/hand6 fixture row (and encodes every success) under a profiler that
records calls to encodings.search_function and to builtins __import__/__feature_import__,
plus audit events import/open and the sys.modules delta. Also probes the other codec
spellings used by schema.py ("utf-8", "utf8").
"""
import json
import sys
from pathlib import Path

tree = Path(sys.argv[1]).resolve()
mode, warm, out = sys.argv[2], sys.argv[3] == "1", Path(sys.argv[4]).resolve()
sys.path.insert(0, str(tree / "src"))
from recoryn import schema as s  # noqa: E402

if mode == "pyside":
    import PySide6.QtCore  # noqa: F401
if warm:
    "".encode("utf-16-le")
fixture = json.loads((tree / "tests/fixtures/g09_management_wire_literals_v1.json").read_text("utf8"))
cases = []
for row in fixture["caw"]:
    cases.append(("caw:" + row["id"], row["kind"], bytes.fromhex(row["raw_hex"])))
for row in fixture["can"]:
    cases.append(("can+:" + row["id"], row["kind"], row["positive_raw"].encode()))
    cases.append(("can-:" + row["id"], row["kind"], row["raw_utf8"].encode()))
for kind, row in fixture["hand6"].items():
    cases.append(("hand6:" + kind, kind, row["raw_utf8"].encode()))

events = {"search_function": [], "import_calls": [], "audit": []}
active = {"on": False}


def prof(frame, event, arg):
    if not active["on"]:
        return
    if event == "call" and frame.f_code.co_name == "search_function":
        events["search_function"].append(frame.f_locals.get("encoding"))
    elif event == "c_call" and getattr(arg, "__name__", "") in ("__import__", "__feature_import__"):
        events["import_calls"].append(arg.__name__)


def audit(event, args):
    if active["on"] and event in ("import", "open", "os.listdir", "os.scandir"):
        events["audit"].append([event, str(args[0])[:140]])


sys.addaudithook(audit)
before = set(sys.modules)
outcomes = {"returned": 0, "wire_error": 0, "other_error": []}
sys.setprofile(prof)
active["on"] = True
try:
    for label, kind, raw in cases:
        try:
            doc = s.decode_management(raw, kind=getattr(s.ManagementObjectKind, kind))
            s.encode_management(doc)
            outcomes["returned"] += 1
        except s.SchemaWireError:
            outcomes["wire_error"] += 1
        except BaseException as exc:  # noqa: BLE001
            outcomes["other_error"].append([label, type(exc).__name__, str(exc)[:80]])
    for spelling in ("utf-8", "utf8"):
        "x".encode(spelling)
        b"x".decode(spelling)
finally:
    active["on"] = False
    sys.setprofile(None)
new_modules = sorted(set(sys.modules) - before)
res = {"mode": mode, "warm": warm, "cases": len(cases), "outcomes": outcomes,
       "search_function_calls": events["search_function"], "import_calls": len(events["import_calls"]),
       "audit": events["audit"][:10], "audit_count": len(events["audit"]), "new_modules": new_modules}
out.write_text(json.dumps(res, indent=2) + "\n", encoding="utf8")
print(json.dumps({k: res[k] for k in ("mode", "warm", "cases", "search_function_calls", "import_calls",
                                      "audit_count", "new_modules")} | {"returned": outcomes["returned"],
       "wire_error": outcomes["wire_error"], "other_error": len(outcomes["other_error"])}))
