"""FIX-R21 (pA): force the CI image deterministically on one tree, then verify it.

Analysis copy of the G17 child (stage 10, 2 tracks) with two extra hooks:
- chunks._next (called before any root/fence) waits, for the system track's sequence-1
  block only, until the checkpoint is marked: the ordering U2 shows (its _open after it);
- open_file of that writer's blocks.jsonl, once marked, holds: the fixture's kill lands
  after audio.pcm exists and before blocks.jsonl does (the CI state).
Then verify_image.py runs the test body (strict and tolerant) for kill, sync-prefix, tear.

usage: python -I force_partial.py LABEL base|r19|r20
"""

import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from race_probe import PROBE, TREES, child_text  # noqa: E402,F401

REPO = Path("D:/project/Recoryn")
STAGE_DIR = REPO / "build/g04-f3-hold-u2-implementation/fix-r21"
PY = str(REPO / ".venv/Scripts/python.exe")
TMPROOT = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-pa-r21-force")
FORCE = (
    "_orig_next=chunks._next\n"
    "def _next_hook(previous,block):\n"
    " if block.track_id=='system' and block.sequence==1:\n"
    "  deadline=_pt.monotonic()+20\n"
    "  while not marked and _pt.monotonic()<deadline:_pt.sleep(.001)\n"
    "  _ev('waited-for-checkpoint',marked=marked)\n"
    " return _orig_next(previous,block)\n"
    "patch.setattr(chunks,'_next',_next_hook)\n"
    "_probe_open_file=chunks.open_file\n"
    "def _held_open_file(path,mode):\n"
    " if marked and path.name=='blocks.jsonl':\n"
    "  for info in list(infos.values()):\n"
    "   if info['track']=='system' and info['sequence']==1 and path.parent==info['writer'].staging_path:\n"
    "    _ev('hold-before-journal');_pt.sleep(60)\n"
    " return _probe_open_file(path,mode)\n"
    "patch.setattr(chunks,'open_file',_held_open_file)\n"
)


def main() -> None:
    label, kind = sys.argv[1], sys.argv[2]
    out = STAGE_DIR / "force" / label
    assert not out.exists()
    out.mkdir(parents=True)
    commit, _ = TREES[kind]
    work = TMPROOT / label
    tree = work / "tree"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", commit],
        check=True, capture_output=True,
    ).stdout
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        tar.extractall(tree, filter="data")
    text = child_text(tree)
    anchor = "patch.setattr(chunks,'open_file',_open_file)\n"
    assert text.count(anchor) == 1
    text = text.replace(anchor, anchor + FORCE, 1)
    artifact = work / "image"
    artifact.mkdir()
    root, script = artifact / "library", artifact / "actor.py"
    script.write_text(text, encoding="utf-8")
    interpreter = getattr(sys, "_base_executable", sys.executable)
    site = Path(sys.prefix) / "Lib/site-packages"
    env = {**os.environ, "PYTHONPATH": os.pathsep.join((str(tree / "src"), str(site))),
           "PYTHONDONTWRITEBYTECODE": "1", "QT_QPA_PLATFORM": "offscreen",
           "TEMP": str(artifact), "TMP": str(artifact)}
    command = [interpreter, str(script), str(root), "10", "2", str(tree)]
    with (artifact / "actor.log").open("wb") as log:
        process = subprocess.Popen(command, cwd=tree, env=env, stdout=log, stderr=subprocess.STDOUT)
        try:
            deadline = time.monotonic() + 30
            while True:
                try:
                    json.loads((artifact / "ready.json").read_bytes())
                    break
                except (FileNotFoundError, PermissionError):
                    assert time.monotonic() < deadline and process.poll() is None
                    time.sleep(0.005)
            # The fixture kills at once; wait for the forced hold so the state is exact.
            hold_deadline = time.monotonic() + 20
            while time.monotonic() < hold_deadline:
                events = (artifact / "events.jsonl").read_text("utf-8") if (artifact / "events.jsonl").exists() else ""
                if "hold-before-journal" in events:
                    break
                time.sleep(0.005)
        finally:
            if process.poll() is None:
                process.kill()
            process.wait(timeout=15)
    events = [json.loads(line) for line in (artifact / "events.jsonl").read_text("utf-8").splitlines() if line.strip().endswith("}")]
    observed = json.loads((artifact / "ready.json").read_text("utf-8"))
    state = []
    for info in observed["writers"]:
        path = root / info["location"]
        state.append({"track": info["track"], "sequence": info["sequence"], "exists": path.exists(),
                      "pcm": (path / "audio.pcm").exists(), "journal": (path / "blocks.jsonl").exists(),
                      "records": len(info["records"])})
    results = {}
    for mode in ("strict", "tolerant", "negative"):
        for persistence in ("kill", "sync-prefix", "tear"):
            target = out / f"verify-{mode}-{persistence}.json"
            subprocess.run([PY, "-I", str(STAGE_DIR / "tools/verify_image.py"), str(tree), str(artifact),
                            persistence, mode, str(target)], check=False, capture_output=True, timeout=300)
            results[f"{mode}/{persistence}"] = json.loads(target.read_text("utf-8")) if target.exists() else {"outcome": "NO_RESULT"}
    summary = {
        "label": label, "tree": kind, "commit": commit,
        "forced_events": [e["ev"] for e in events if e["ev"] in ("checkpoint", "waited-for-checkpoint", "hold-before-journal")],
        "image_writers": state,
        "verify": {k: v["outcome"] for k, v in results.items()},
    }
    (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", "utf-8")
    (out / "verify.json").write_text(json.dumps(results, indent=1) + "\n", "utf-8")
    shutil.rmtree(work, ignore_errors=True)
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
