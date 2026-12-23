"""Independent finite pytest runner (r8). Parent never imports product.

Adapted from recheck-r7-evidence/runner.py: identical audit logic. r8 changes only:
TEMP/TMP and basetemp under C:\\Users\\gangd\\AppData\\Local\\Temp\\recoryn-pb-r8\\<label>;
memory gate = start only with available RAM >= 8 GB and commit headroom >= 3 GB
(root notice 03:5x); optional spec "pytest_flags" and "env" for a diagnosis plugin.
"""
import hashlib
import importlib.machinery
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import time

H = Path(__file__).resolve().parent
TEMP_ROOT = Path(r"C:\Users\gangd\AppData\Local\Temp\recoryn-pb-gp12c-r2")


def digest(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def save(p, value):
    Path(p).write_bytes((json.dumps(value, ensure_ascii=True, indent=2) + "\n").encode())


def run(specpath):
    specpath = Path(specpath).resolve()
    s = json.loads(specpath.read_bytes())
    ev, tree = Path(s["evidence"]), Path(s["tree"])
    assert not (ev / "launch.json").exists(), "No automatic retry"
    import ctypes

    class _Mem(ctypes.Structure):
        _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong)] + [
            (n, ctypes.c_ulonglong) for n in ("tp", "ap", "tf", "af", "tv", "av", "ae")
        ]

    while True:
        m = _Mem()
        m.dwLength = ctypes.sizeof(_Mem)
        assert ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
        if m.ap / 2**30 >= 8.0 and m.af / 2**30 >= 3.0:
            break
        print(json.dumps({"label": ev.name, "memory_wait_gb": round(m.ap / 2**30, 2),
                          "commit_free_gb": round(m.af / 2**30, 2)}), flush=True)
        time.sleep(30)
    (ev / "memory-gate.json").write_text(json.dumps({"avail_phys_gb": round(m.ap / 2**30, 2),
                                                     "commit_free_gb": round(m.af / 2**30, 2)}), "utf8")
    assert not any(n == "recoryn" or n.startswith("recoryn.") for n in sys.modules)
    found = importlib.machinery.PathFinder.find_spec("recoryn", [str(tree / "src")])
    command = [sys._base_executable, "-I", "-B", "-W", "error::ResourceWarning", "-X", "utf8",
               str(Path(__file__).resolve()), "child", str(specpath)]
    temp = TEMP_ROOT / ev.name / "temp"
    temp.mkdir(parents=True)
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), PYTHONDONTWRITEBYTECODE="1",
               QT_QPA_PLATFORM="offscreen", TEMP=str(temp), TMP=str(temp), PIP_NO_INDEX="1")
    env.pop("PYTEST_ADDOPTS", None)
    env.update(s.get("env", {}))
    save(ev / "launch.json", {"argv": command, "parent_pid": os.getpid(), "parent_python": sys.executable,
         "physical_python": sys._base_executable, "physical_python_sha256": digest(sys._base_executable),
         "parent_product_imports": [], "parent_find_spec": found.origin, "runner_sha256": digest(__file__),
         "spec_sha256": digest(specpath), "cwd": str(tree),
         "environment": {k: env[k] for k in ("PYTHONPATH", "QT_QPA_PLATFORM", "TEMP", "TMP",
                                             "PYTHONDONTWRITEBYTECODE", "PIP_NO_INDEX",
                                             *s.get("env", {}))}})
    start = time.monotonic()
    with (ev / "stdout.log").open("xb") as out, (ev / "stderr.log").open("xb") as err:
        p = subprocess.Popen(command, cwd=tree, env=env, stdout=out, stderr=err)
        try:
            code = p.wait(timeout=s.get("timeout", 1800))
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
            save(ev / "process.json", {"classification": "INVALID_TIMEOUT", "wall": time.monotonic() - start})
            print(json.dumps({"label": ev.name, "exit": "TIMEOUT"}), flush=True)
            return -1
    save(ev / "process.json", {"exit": code, "wall": time.monotonic() - start})
    print(json.dumps({"label": ev.name, "exit": code, "wall": round(time.monotonic() - start, 3)}), flush=True)
    return code


def child(specpath):
    s = json.loads(Path(specpath).read_bytes())
    ev, tree = Path(s["evidence"]), Path(s["tree"])
    assert Path.cwd() == tree
    launch = json.loads((ev / "launch.json").read_bytes())
    assert os.getppid() == launch["parent_pid"], "Physical interpreter must be direct child"
    assert digest(__file__) == launch["runner_sha256"]
    sys.path[:0] = [str(tree / "src"), str(tree), s["site_packages"]]
    platform.uname()

    def offline(event, args):
        if event.startswith("socket."):
            raise RuntimeError("REVIEW_NETWORK_FORBIDDEN:" + event)

    sys.addaudithook(offline)
    import pytest

    records = []
    nodes = []
    config = {}
    errors = []

    class Audit:
        def pytest_sessionstart(self, session):
            config.update(rootpath=str(session.config.rootpath), inipath=str(session.config.inipath),
                          invocation=str(session.config.invocation_params.dir))
            assert Path(config["rootpath"]) == tree and Path(config["inipath"]) == tree / "pyproject.toml"
            save(ev / "config.json", config)

        def pytest_collectreport(self, report):
            if report.failed:
                errors.append({"node": report.nodeid, "error": str(report.longrepr)})

        def pytest_collection_finish(self, session):
            nodes.extend(x.nodeid for x in session.items)
            save(ev / "nodes.json", nodes)
            save(ev / "collection-errors.json", errors)
            if errors:
                return
            assert len(nodes) == len(set(nodes)) == len(s["required_nodes"])
            assert set(nodes) == set(s["required_nodes"]), "Exact frozen selection required"

        def pytest_runtest_logreport(self, report):
            r = {"node": report.nodeid, "phase": report.when, "outcome": report.outcome,
                 "duration": report.duration, "longrepr": str(report.longrepr) if report.failed else None}
            records.append(r)
            with (ev / "phases.jsonl").open("ab") as stream:
                stream.write((json.dumps(r) + "\n").encode())

    basetemp = TEMP_ROOT / ev.name / "basetemp"
    flags = ["-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning", "--basetemp=" + str(basetemp),
             "--junitxml=" + str(ev / "results.xml"), *s.get("pytest_flags", [])]
    save(ev / "child-origin.json", {"pid": os.getpid(), "ppid": os.getppid(), "python": sys.executable,
         "python_sha256": digest(sys.executable), "version": sys.version, "site_packages": s["site_packages"],
         "script_sha256": digest(__file__), "cwd": str(Path.cwd()), "PYTHONPATH": os.getenv("PYTHONPATH"),
         "TEMP": os.getenv("TEMP"), "flags": flags, "selection": s["selection"]})
    start = time.monotonic()
    code = pytest.main(flags + s["selection"], plugins=[Audit()])
    origins = {n: str(m.__file__) for n, m in sys.modules.items()
               if (n == "recoryn" or n.startswith("recoryn.")) and getattr(m, "__file__", None)}
    assert origins and all(Path(p).resolve().is_relative_to(tree / "src") for p in origins.values())
    after = {n: digest(tree / n) for n in s["files"]}
    assert after == s["files"], "Raw source/test/archive changed during execution"
    save(ev / "audit.json", {"exit": int(code), "child_wall": time.monotonic() - start, "config": config,
         "origins": origins, "files_unchanged": True, "file_count": len(after), "nodes": nodes,
         "errors": errors, "phases": records})
    return int(code)


if __name__ == "__main__":
    if sys.argv[1] == "child":
        sys.exit(child(sys.argv[2]))
    if sys.argv[1] == "pipeline":
        codes = [run(spec) for spec in json.loads(Path(sys.argv[2]).read_bytes())]
        print(json.dumps({"pipeline_codes": codes}), flush=True)
        sys.exit(0)
    sys.exit(run(sys.argv[1]))
