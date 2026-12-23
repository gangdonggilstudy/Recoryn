"""pB review r1 tree/spec builder for GS-P01-X1-TICK-FIX. usage: prepare.py GROUP

BASE = git archive 2b8275a (root-assigned; ui/main.py identical to the author's 6a69f8c),
verified blob by blob against `git ls-tree`. Candidate = BASE + the 3 candidate files.
CRLF runs convert only *.py. Probes live at the tree root.
"""
import hashlib
import io
import json
import os
import subprocess
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parent
U = R.parent
repo = U.parents[1]
BASE = "2b8275a46e92039b36b14e98f0fac2970866df61"
SITE = str(repo / ".venv/Lib/site-packages")
sha = lambda b: hashlib.sha256(b).hexdigest()

CAND = {
    "src/recoryn/ui/main.py": "03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc",
    "tests/ui/test_x1_tick_isolation_ui.py": "1fe436cdfeb4a3d41cbea5b3bee596ef658c744cd51d724121b82e39aa6d909c",
    "docs/testing/gs-p01-x1-tick-cases.md": "a033e791b6d21c82c611378b27697eb0e68fe8e5246da3bbfa5aee722d400ecf",
}
REPRO = repo / "build/x1-live-tick/test_x1_live_tick.py"
REPRO_SHA = "08fb115189b56dbe8b262fed337497f60efc104c63372fd5b840e38ef89bf583"


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


archive = subprocess.run(
    ["git", "-C", str(repo), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
    capture_output=True, check=True,
).stdout
with tarfile.open(fileobj=io.BytesIO(archive)) as t:
    base = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
listing = subprocess.run(["git", "-C", str(repo), "ls-tree", "-r", BASE], capture_output=True, check=True).stdout
blobs = {}
for line in listing.decode().splitlines():
    meta, name = line.split("\t", 1)
    mode, kind, oid = meta.split()
    if kind == "blob":
        blobs[name] = oid
assert set(base) == set(blobs), (len(base), len(blobs))
for name, data in base.items():
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
assert sha(base["src/recoryn/ui/main.py"]).startswith("91d9ee8f64dad571")

overlay = {}
for name, digest in CAND.items():
    data = (U / "candidate" / name).read_bytes()
    assert b"\r" not in data and sha(data) == digest, name
    overlay[name] = data

repro = REPRO.read_bytes()
assert sha(repro) == REPRO_SHA
cut = repro.index(b"\ndef dump(")
tail = (R / "probes/pb_tail.py").read_bytes()
assert b"\r" not in tail
PROBE = repro[:cut] + tail

AI_BLOCK = (
    "        try:\n"
    "            self.ai_bridge.tick()\n"
    "        except _SAFE_READ_ERRORS:\n"
    "            pass  # isolated: the AI status keeps its last text; recording facts are shown\n"
)
PENDING_BLOCK = (
    "        if self._pending_deletions:\n"
    "            # Refresh only the dedicated area; recording/device alerts keep the warning slot.\n"
    "            self._show_pending_deletions()\n"
)
OBS_LINE = "        blocks, health = self.recorder.observations()\n"
CHUNKS_TRY = (
    "            try:\n"
    "                chunks = [] if self.busy else self.library.chunks(recording.session_id)\n"
    "            except _SAFE_READ_ERRORS:\n"
    "                chunks = None  # isolated: the sealed total is unknown this tick\n"
)
CHUNKS_PLAIN = "            chunks = [] if self.busy else self.library.chunks(recording.session_id)\n"
MUTANTS = {
    # MR1 order revert: the isolated AI tick goes back before the recording sections
    "MR1": [(PENDING_BLOCK + AI_BLOCK, PENDING_BLOCK), (OBS_LINE, AI_BLOCK + OBS_LINE)],
    # MR2 AI tick isolation removed (order kept)
    "MR2": [(AI_BLOCK, "        self.ai_bridge.tick()\n")],
    # MR3 chunks isolation removed
    "MR3": [(CHUNKS_TRY, CHUNKS_PLAIN)],
    # MR4 pending-deletion section moved after the AI tick (C-R4 lists it before)
    "MR4": [(PENDING_BLOCK + AI_BLOCK, AI_BLOCK + PENDING_BLOCK)],
    # MR5 AI tick isolation widened to Exception (GD-26 rejected option)
    "MR5": [(AI_BLOCK, AI_BLOCK.replace("except _SAFE_READ_ERRORS:", "except Exception:"))],
}


def mutate(label):
    text = overlay["src/recoryn/ui/main.py"].decode()
    for old, new in MUTANTS[label]:
        assert text.count(old) == 1, (label, old)
        text = text.replace(old, new)
    return text.encode()


def make(label, selection, crlf=False, cand=True, changes=None, extras=None, timeout=1800, env=None):
    ev = R / label
    ev.mkdir()
    tree = ev / "tree"
    tree.mkdir()
    data = {**base, **(overlay if cand else {}), **(changes or {}), **(extras or {})}
    mapping = {}
    for n, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        if raw != b:
            assert b"\r" not in b, n
            mapping[n] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[n] = raw
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": selection,
            "required_nodes": selection, "files": {n: sha(b) for n, b in data.items()},
            "timeout": timeout, "env": {"PB_OUT": str(ev / "obs"), "X1_OUT": str(ev / "obs"),
                                        "X1_LABEL": label, **(env or {})}}
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    save(ev / "overlay.json", {"base": BASE, "candidate": cand,
                               "changes": {n: sha(b) for n, b in (changes or {}).items()},
                               "extras": {n: sha(b) for n, b in (extras or {}).items()}})
    return str(ev / "spec.json")


RP = "test_x1_live_tick.py::"
REPRO_NODES = [RP + f"test_x1_tick[{c}]" for c in ("C-D", "C-S", "R-D", "R-S", "R-S-off")] + [
    RP + "test_x1_stop[R-S]", RP + "test_x1_stop[C-S]", RP + "test_x1_real_timer"]
PB = "test_x1_review_pb.py::"
PB_NODES = (
    [PB + f"test_pb_flipped[{c}]" for c in ("R-S", "R-S-off", "R-D", "R-D-off", "C-S", "C-D")]
    + [PB + "test_pb_flipped_real_timer", PB + "test_pb_heal_after_residue_removed"]
    + [PB + f"test_pb_ai_tick_failure_with_pending[{k}]" for k in ("RuntimeError", "KeyError")]
    + [PB + f"test_pb_gp12c_k6[{k}]" for k in ("load-ok", "load-fails")]
)
AU = "tests/ui/test_x1_tick_isolation_ui.py::"
AU_NODES = (
    [AU + f"test_recording_facts_show_on_the_first_tick[X1-{c}]" for c in ("C-D", "C-S", "R-D", "R-D-off", "R-S", "R-S-off")]
    + [AU + "test_unisolated_ai_failure_still_follows_the_recording_facts"]
    + [AU + f"test_ai_tick_failure_is_isolated[{k}]" for k in ("KeyError", "OSError", "StateConflict", "sqlite3")]
    + [AU + f"test_chunks_failure_is_isolated[{k}]" for k in ("KeyError", "OSError", "StateConflict", "sqlite3")]
    + [AU + "test_real_timer_shows_the_storage_failure"]
)
assert len(AU_NODES) == 16

if __name__ == "__main__":
    group = sys.argv[1]
    pipeline = []
    if group == "repro":
        extras = {"test_x1_live_tick.py": repro}
        pipeline.append(make("repro-base-lf", REPRO_NODES, cand=False, extras=extras, timeout=1200))
        pipeline.append(make("repro-cand-lf", REPRO_NODES, extras=extras, timeout=1200))
    elif group == "pb":
        extras = {"test_x1_review_pb.py": PROBE}
        pipeline.append(make("pb-base-lf", PB_NODES, cand=False, extras=extras, timeout=1200))
        pipeline.append(make("pb-cand-lf", PB_NODES, extras=extras, timeout=1200))
        pipeline.append(make("pb-cand-crlf", PB_NODES, crlf=True, extras=extras, timeout=1200))
    elif group == "author":
        extras = {"test_x1_review_pb.py": PROBE}
        pipeline.append(make("both-cand-lf", [*AU_NODES, *PB_NODES], extras=extras, timeout=1500))
    elif group == "mut":
        extras = {"test_x1_review_pb.py": PROBE}
        for label in MUTANTS:
            pipeline.append(make(f"mut-{label}", [*AU_NODES, *PB_NODES], extras=extras, timeout=1500,
                                 changes={"src/recoryn/ui/main.py": mutate(label)}))
    else:
        raise SystemExit("unknown group")
    save(R / f"pipeline-{group}.json", pipeline)
    print(json.dumps({"group": group, "runs": len(pipeline)}))
