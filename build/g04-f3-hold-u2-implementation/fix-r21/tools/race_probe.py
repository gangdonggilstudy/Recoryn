"""FIX-R21 (pA): reproduce the G17 checkpoint fixture (stage S, T tracks) N times on one tree
with timing probes in an analysis copy of the child script only, then inspect each image.

The child is the test module's own CHILD text, read from the tree, plus three inserted
probes (open_file start/end per file, the checkpoint instant). The parent mirrors the
fixture: poll ready.json every 5 ms, then kill, then read the image. No repo file changes.

usage: python -I race_probe.py LABEL base|r19|r20 [--stage 10] [--tracks 2] [--runs 20]
"""

import argparse
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

REPO = Path("D:/project/Recoryn")
STAGE_DIR = REPO / "build/g04-f3-hold-u2-implementation/fix-r21"
PY = REPO / ".venv/Scripts/python.exe"
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-r21-probe")
TREES = {
    "base": ("ddbb909b317856a22ee072577b5ae7ff1dd95aa2", None),
    "r19": ("f94c67fc459ca9d3fb58183d58ec7b8ee38a2aed", None),
    "r20": ("101b1eac2dc728cc610d1351cd2fc5ca081b681d", None),
}
MODULE = "tests/integration/test_append_durability_crash.py"

PROBE = (
    "import time as _pt\n"
    "_events=open(root.parent/'events.jsonl','a',buffering=1,encoding='utf-8')\n"
    "def _ev(kind,**kw):\n"
    " _events.write(json.dumps({'t':_pt.perf_counter_ns(),'ev':kind,'th':threading.current_thread().name,**kw})+'\\n')\n"
    "_orig_open_file=chunks.open_file\n"
    "def _open_file(path,mode):\n"
    " _ev('open-start',name=path.name,dir=path.parent.name)\n"
    " value=_orig_open_file(path,mode)\n"
    " _ev('open-end',name=path.name,dir=path.parent.name)\n"
    " return value\n"
    "patch.setattr(chunks,'open_file',_open_file)\n"
)


def child_text(tree: Path) -> str:
    source = (tree / MODULE).read_text("utf8")
    start = source.index('CHILD = r"""') + len('CHILD = r"""')
    end = source.index('"""', start)
    text = source[start:end]
    anchor = "armed=False;marked=False;infos={};accepted=[]\n"
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + PROBE, 1)
    mark = " marked=True\n"
    assert text.count(mark) == 1
    return text.replace(mark, mark + " _ev('checkpoint')\n", 1)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("label")
    ap.add_argument("tree", choices=sorted(TREES))
    ap.add_argument("--stage", type=int, default=10)
    ap.add_argument("--tracks", type=int, default=2)
    ap.add_argument("--runs", type=int, default=20)
    a = ap.parse_args()
    out = STAGE_DIR / "probe" / a.label
    assert not out.exists()
    out.mkdir(parents=True)
    commit, _ = TREES[a.tree]
    work = TMPROOT / a.label
    tree = work / "tree"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", commit],
        check=True, capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(tree, filter="data")
    script_text = child_text(tree)
    interpreter = getattr(sys, "_base_executable", sys.executable)
    site = Path(sys.prefix) / "Lib/site-packages"
    rows = []
    for run in range(a.runs):
        artifact = work / f"run-{run:03d}"
        artifact.mkdir()
        root, script = artifact / "library", artifact / "actor.py"
        script.write_text(script_text, encoding="utf-8")
        command = [interpreter, str(script), str(root), str(a.stage), str(a.tracks), str(tree)]
        env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(tree / "src"), str(site))),
               "PYTHONDONTWRITEBYTECODE": "1", "QT_QPA_PLATFORM": "offscreen",
               "TEMP": str(artifact), "TMP": str(artifact)}
        with (artifact / "actor.log").open("wb") as log:
            process = subprocess.Popen(command, cwd=tree, env=env, stdout=log, stderr=subprocess.STDOUT)
            value = None
            try:
                deadline = time.monotonic() + 30
                ready = artifact / "ready.json"
                while True:
                    try:
                        value = json.loads(ready.read_bytes())
                        break
                    except (FileNotFoundError, PermissionError):
                        if time.monotonic() >= deadline or process.poll() is not None:
                            break
                        time.sleep(0.005)
            finally:
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=15)
        events = []
        if (artifact / "events.jsonl").exists():
            for line in (artifact / "events.jsonl").read_text("utf-8").splitlines():
                try:
                    events.append(json.loads(line))
                except ValueError:
                    pass  # a line cut by the kill
        writers = []
        for info in (value or {}).get("writers", []):
            path = root / info["location"]
            writers.append({
                "track": info["track"], "sequence": info["sequence"],
                "location": info["location"].split("/")[-2] + "/" + info["location"].split("/")[-1][:8],
                "exists": path.exists(),
                "pcm": (path / "audio.pcm").exists(), "journal": (path / "blocks.jsonl").exists(),
                "descriptor": (path / "descriptor.json").exists(), "records": len(info["records"]),
            })
        checkpoint = next((e["t"] for e in events if e["ev"] == "checkpoint"), None)
        after = [
            {"ev": e["ev"], "name": e["name"], "dir": e["dir"][:8], "th": e["th"],
             "ms_after_checkpoint": round((e["t"] - checkpoint) / 1e6, 3)}
            for e in events
            if checkpoint is not None and e["ev"].startswith("open") and e["t"] >= checkpoint
        ]
        last_open = [e for e in events if e["ev"].startswith("open")][-1:] if events else []
        rows.append({
            "run": run, "ready": value is not None,
            "partial": [w for w in writers if w["exists"] and not (w["pcm"] and w["journal"])],
            "writers": writers, "opens_after_checkpoint": after,
            "last_open": last_open,
        })
        shutil.rmtree(artifact, ignore_errors=True)
    shutil.rmtree(work, ignore_errors=True)
    summary = {
        "label": a.label, "tree": a.tree, "commit": commit, "stage": a.stage, "tracks": a.tracks,
        "runs": a.runs, "ready": sum(r["ready"] for r in rows),
        "partial_images": sum(bool(r["partial"]) for r in rows),
        "images_with_opens_after_checkpoint": sum(bool(r["opens_after_checkpoint"]) for r in rows),
        "python": sys.version.split()[0],
    }
    (out / "rows.json").write_text(json.dumps(rows, indent=1) + "\n", "utf8")
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", "utf8")
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
