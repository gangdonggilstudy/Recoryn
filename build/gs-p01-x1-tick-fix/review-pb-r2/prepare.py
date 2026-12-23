"""pB review r2 tree/spec builder for X1-TICK-FIX r2. usage: prepare.py GROUP (all)

Bases are `git archive` (blob-verified): 2b8275a (the author's BASE) and e76cf56 (current main).
Overlay = the r2 candidate's 3 LF files pinned below. CRLF runs convert only *.py.
Mutants MR1..MR5 are the reviewer r1 definitions (review-pb-r1/prepare.py), applied to the
unchanged main.py.
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parent
U = R.parent
repo = U.parents[1]
SITE = str(repo / ".venv/Lib/site-packages")
sha = lambda b: hashlib.sha256(b).hexdigest()
COMMITS = {"2b8275a": "2b8275a46e92039b36b14e98f0fac2970866df61",
           "e76cf56": "e76cf5630f30049a5f2cb3e741fb73016c19607a"}
MAIN, TEST, DOC = ("src/recoryn/ui/main.py", "tests/ui/test_x1_tick_isolation_ui.py",
                   "docs/testing/gs-p01-x1-tick-cases.md")
PINS = {MAIN: "03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc",
        TEST: "1871ed6f0ced86e0a79243045ec0ca8dc1fefdd6ed2eadf8b4879b1779de3630",
        DOC: "0273bf2586334f3cdc4d6392e4eb787237a7e2e4bf7caa52fb46a163a834bbbc"}


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


def base(key):
    commit = COMMITS[key]
    with tarfile.open(fileobj=io.BytesIO(git("-c", "core.autocrlf=false", "archive", "--format=tar", commit))) as t:
        files = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
    blobs = {}
    for line in git("ls-tree", "-r", commit).decode().splitlines():
        meta, name = line.split("\t", 1)
        if meta.split()[1] == "blob":
            blobs[name] = meta.split()[2]
    assert set(files) == set(blobs)
    for name, data in files.items():
        assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
    return files


BASES = {k: base(k) for k in COMMITS}
assert sha(BASES["2b8275a"][MAIN]).startswith("91d9ee8f") and sha(BASES["e76cf56"][MAIN]).startswith("91d9ee8f")
OVER = {}
for name, digest in PINS.items():
    data = (U / "r2/candidate" / name).read_bytes()
    assert b"\r" not in data and sha(data) == digest, name
    OVER[name] = data

AI_BLOCK = ("        try:\n            self.ai_bridge.tick()\n        except _SAFE_READ_ERRORS:\n"
            "            pass  # isolated: the AI status keeps its last text; recording facts are shown\n")
PENDING_BLOCK = ("        if self._pending_deletions:\n"
                 "            # Refresh only the dedicated area; recording/device alerts keep the warning slot.\n"
                 "            self._show_pending_deletions()\n")
OBS_LINE = "        blocks, health = self.recorder.observations()\n"
CHUNKS_TRY = ("            try:\n"
              "                chunks = [] if self.busy else self.library.chunks(recording.session_id)\n"
              "            except _SAFE_READ_ERRORS:\n"
              "                chunks = None  # isolated: the sealed total is unknown this tick\n")
CHUNKS_PLAIN = "            chunks = [] if self.busy else self.library.chunks(recording.session_id)\n"
MUTANTS = {
    "MR1": [(PENDING_BLOCK + AI_BLOCK, PENDING_BLOCK), (OBS_LINE, AI_BLOCK + OBS_LINE)],
    "MR2": [(AI_BLOCK, "        self.ai_bridge.tick()\n")],
    "MR3": [(CHUNKS_TRY, CHUNKS_PLAIN)],
    "MR4": [(PENDING_BLOCK + AI_BLOCK, AI_BLOCK + PENDING_BLOCK)],
    "MR5": [(AI_BLOCK, AI_BLOCK.replace("except _SAFE_READ_ERRORS:", "except Exception:"))],
}


def mutate(label):
    text = OVER[MAIN].decode()
    for old, new in MUTANTS[label]:
        assert text.count(old) == 1, (label, old)
        text = text.replace(old, new)
    return text.encode()


def make(label, base_key, layer, *, crlf=False, timeout=1500):
    ev = R / label
    ev.mkdir()
    tree = ev / "tree"
    tree.mkdir()
    data = {**BASES[base_key], **layer}
    mapping = {}
    for n, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        if raw != b:
            mapping[n] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[n] = raw
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": NODES,
            "required_nodes": NODES, "files": {n: sha(b) for n, b in data.items()}, "timeout": timeout}
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    save(ev / "overlay.json", {"base": COMMITS[base_key], "applied_lf_sha256": {n: sha(b) for n, b in layer.items()}})
    return str(ev / "spec.json")


A = TEST + "::"
NODES = ([A + f"test_recording_facts_show_on_the_first_tick[X1-{c}]" for c in ("C-D", "C-S", "R-D", "R-D-off", "R-S", "R-S-off")]
         + [A + "test_unisolated_ai_failure_still_follows_the_recording_facts"]
         + [A + f"test_ai_tick_failure_is_isolated[{k}]" for k in ("KeyError", "OSError", "StateConflict", "sqlite3")]
         + [A + f"test_chunks_failure_is_isolated[{k}]" for k in ("KeyError", "OSError", "StateConflict", "sqlite3")]
         + [A + "test_real_timer_shows_the_storage_failure"])
assert len(NODES) == 16

if __name__ == "__main__":
    assert sys.argv[1] == "all"
    p = [make("base-2b8275a-lf", "2b8275a", {TEST: OVER[TEST]}),
         make("cand-2b8275a-lf", "2b8275a", OVER),
         make("cand-2b8275a-crlf", "2b8275a", OVER, crlf=True),
         make("cand-e76cf56-lf", "e76cf56", OVER),
         make("cand-e76cf56-crlf", "e76cf56", OVER, crlf=True)]
    for label in MUTANTS:
        p.append(make(f"mut-{label}", "2b8275a", {**OVER, MAIN: mutate(label)}))
    save(R / "pipeline-all.json", p)
    print(json.dumps({"runs": len(p)}))
