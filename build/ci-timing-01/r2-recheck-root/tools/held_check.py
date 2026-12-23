"""Does long_holds() (diagnostic record) still list holds taken before held() cleared the
measurement?  held_check.py <tree> <test file>"""
import importlib.util
import pathlib
import sys
import threading
import time

tree, test_file = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
sys.path.insert(0, str(tree / "src"))
spec = importlib.util.spec_from_loader("seal_mutex_under_check", loader=None)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
exec(compile(test_file.read_text(encoding="utf-8"), str(test_file), "exec"), mod.__dict__)
m = mod.RootHoldMeter(threading.RLock())
with m:
    time.sleep(0.06)  # a setup hold before the judged action
judged = mod.held(m, lambda: None)  # the judged action takes no root hold
print(test_file.name, "| held() =", round(judged, 4), "| long_holds() after held():", m.long_holds())
