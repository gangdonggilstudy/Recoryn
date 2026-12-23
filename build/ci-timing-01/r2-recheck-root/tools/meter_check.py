"""Direct RootHoldMeter checks (no pytest): meter_check.py <tree> <test file> [MFIN]
1 null SQLite without SQLiteCallMeter, number with it
2 release in finally: a recording error must not keep the root mutex (MFIN mutates this)
3 thread_time semantics: sleep / GIL contention inside a hold are not CPU; busy work is."""
import importlib.util
import pathlib
import sqlite3
import sys
import threading
import time

tree, test_file = pathlib.Path(sys.argv[1]).resolve(), pathlib.Path(sys.argv[2]).resolve()
mutant = len(sys.argv) > 3 and sys.argv[3] == "MFIN"
sys.path.insert(0, str(tree / "src"))
source = test_file.read_text(encoding="utf-8")
if mutant:
    old = ("        finally:\n"
           "            self.lock.release()  # never keep the root mutex because recording failed\n")
    new = ("        except BaseException:\n"
           "            raise\n"
           "        self.lock.release()  # MFIN: release outside finally\n")
    assert source.count(old) == 1
    source = source.replace(old, new, 1)
spec = importlib.util.spec_from_loader("seal_mutex_under_check", loader=None)
mod = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = mod
exec(compile(source, str(test_file), "exec"), mod.__dict__)
import recoryn.storage.chunks as _c
print("recoryn from", _c.__file__, "| mutant" if mutant else "| candidate")


def in_thread(name, fn):
    out = {}
    def run():
        try:
            out["value"] = fn()
        except BaseException as error:
            out["error"] = type(error).__name__
    t = threading.Thread(target=run, name=name)
    t.start(); t.join(10)
    return out


# 1 null / number
m = mod.RootHoldMeter(threading.RLock())
def plain():
    with m:
        time.sleep(0.06)
in_thread("recoryn-sealer-1", plain)
print("1a no SQLiteCallMeter long_holds:", m.long_holds())
m2 = mod.RootHoldMeter(threading.RLock())
conn = mod.SQLiteCallMeter(sqlite3.connect(":memory:", check_same_thread=False), m2)
def metered():
    with m2:
        conn.execute("SELECT 1").fetchall()
        time.sleep(0.06)
in_thread("recoryn-sealer-1", metered)
print("1b with SQLiteCallMeter long_holds:", m2.long_holds())
ok1 = m.long_holds()[0][2] is None and isinstance(m2.long_holds()[0][2], float)

# 2 release after a recording error
m3 = mod.RootHoldMeter(threading.RLock())
m3.details = None  # the record path raises (AttributeError on append)
def failing():
    with m3:
        pass
r = in_thread("recoryn-sealer-1", failing)
got = in_thread("other", lambda: m3.lock.acquire(timeout=1.0))
print("2 recording error:", r.get("error"), "| another thread can acquire:", got.get("value"))
ok2 = r.get("error") == "AttributeError" and got.get("value") is True

# 3 thread_time semantics
m4 = mod.RootHoldMeter(threading.RLock())
def sleeper():
    with m4:
        time.sleep(0.6)
in_thread("recoryn-sealer-sleep", sleeper)
stop = threading.Event()
def burn():
    x = 0
    while not stop.is_set():
        x += 1
burners = [threading.Thread(target=burn, name=f"burn-{i}") for i in range(4)]
for b in burners: b.start()
def contended():
    with m4:
        end = time.perf_counter() + 0.6
        while time.perf_counter() < end:
            time.sleep(0.001)  # light work under heavy GIL contention
in_thread("recoryn-sealer-contended", contended)
stop.set()
for b in burners: b.join()
def busy():
    with m4:
        end = time.perf_counter() + 0.6
        while time.perf_counter() < end:
            pass
in_thread("recoryn-sealer-busy", busy)
for prefix in ("recoryn-sealer-sleep", "recoryn-sealer-contended", "recoryn-sealer-busy"):
    d = m4.longest_detail(prefix)
    print(f"3 {prefix}: wall={d['seconds']:.4f} cpu={d['cpu_seconds']:.4f}")
HOLD = mod.HOLD_LIMIT_SECONDS
ok3 = (
    m4.longest_cpu("recoryn-sealer-sleep") < 0.05
    and m4.longest_cpu("recoryn-sealer-contended") < HOLD
    and m4.longest_cpu("recoryn-sealer-busy") >= HOLD
)
print("timer info thread_time:", time.get_clock_info("thread_time"))
print("RESULT", "PASS" if ok1 and ok2 and ok3 else "FAIL", {"null": ok1, "finally": ok2, "thread_time": ok3})
