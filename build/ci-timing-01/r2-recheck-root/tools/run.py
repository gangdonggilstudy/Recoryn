"""Recheck runner: run.py <label> <tree> <pytest args...>
One test process; refuses when free RAM < 6 GB or free commit < 2 GB.
Runs python -I -B -X utf8 in <tree>, then prints which recoryn modules were imported."""
import json, os, pathlib, shutil, subprocess, sys, time

HERE = pathlib.Path(__file__).resolve().parents[1]
PY = "D:/project/Recoryn/.venv/Scripts/python.exe"
label, tree, args = sys.argv[1], (HERE / sys.argv[2]).resolve(), sys.argv[3:]
runs, tmp, bt = HERE / "runs", HERE / "tmp", HERE / f"bt-{label}"
runs.mkdir(exist_ok=True); tmp.mkdir(exist_ok=True)
mem = subprocess.run(["powershell", "-NoProfile", "-Command",
    "$o=Get-CimInstance Win32_OperatingSystem; '{0} {1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)"],
    capture_output=True, text=True, check=True).stdout.split()
ram, commit = float(mem[0].replace(",", ".")), float(mem[1].replace(",", "."))
log = runs / f"{label}.log"
head = f"ram_gb={ram:.2f} commit_gb={commit:.2f} label={label} tree={tree.name} start={time.strftime('%Y-%m-%dT%H:%M:%S')} args={args}\n"
if ram < 6 or commit < 2:
    log.write_text(head + "RESOURCE\n", encoding="utf-8"); print("RESOURCE", ram, commit); sys.exit(99)
boot = ("import sys, pytest\n"
        "rc = pytest.main(sys.argv[1:])\n"
        "for n in ('recoryn.storage.chunks', 'recoryn.storage.library', 'recoryn.app.recording'):\n"
        "    print('MODULE', n, getattr(sys.modules.get(n), '__file__', None))\n"
        "print('TESTMOD', [getattr(m, '__file__', None) for k, m in list(sys.modules.items()) if k.endswith('test_seal_mutex')])\n"
        "sys.exit(int(rc))\n")
env = dict(os.environ, TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
cmd = [PY, "-I", "-B", "-X", "utf8", "-c", boot, "-p", "no:cacheprovider", "-q", "-rfE", "-s",
       "-W", "error::ResourceWarning", "--basetemp", str(bt), "--junitxml", str(runs / f"{label}.xml"), *args]
started = time.time()
with log.open("w", encoding="utf-8") as out:
    out.write(head); out.flush()
    rc = subprocess.run(cmd, cwd=tree, env=env, stdout=out, stderr=subprocess.STDOUT).returncode
    out.write(f"exit={rc} wall={time.time() - started:.0f}s\n")
shutil.rmtree(bt, ignore_errors=True)
text = log.read_text(encoding="utf-8", errors="replace")
measures = []
for line in text.splitlines():  # failure tracebacks also show the print source line
    if "G15-LAT-MEASURE {" in line:
        try:
            measures.append(json.loads("{" + line.rsplit("G15-LAT-MEASURE {", 1)[1]))
        except ValueError:
            pass
with (runs / f"{label}-lat.jsonl").open("w", encoding="utf-8") as f:
    for m in measures:
        f.write(json.dumps(m) + "\n")
summary = [l for l in text.splitlines() if (" passed" in l or " failed" in l) and " in " in l]
print(summary[-1] if summary else "no summary", f"exit={rc}", f"lat_measures={len(measures)}")
for l in text.splitlines():
    if l.startswith(("MODULE", "TESTMOD")):
        print(l)
