"""pB G-P12c review r1 tree/spec builder. usage: prepare.py GROUP

Trees are `git archive` of a commit (verified blob by blob against `git ls-tree`) plus exact
LF overlays whose sha256 is pinned here. CRLF runs convert only *.py.
  base     ddbb909 + G-P12c test only (BASE content.py)
  cand     ddbb909 + G-P12c 3 files (LF x3 for determinism, CRLF x1)
  main     9b7ad0a (current main) + G-P12c 3 files
  x1       9b7ad0a + X1-TICK-FIX 3 files + G-P12c 3 files  (and x1-base: G-P12c test only)
  stack    9b7ad0a + X1 test/docs + GS-P01b r3 4 files (main.py supersedes X1's) + G-P12c 3
           (and stack-base: G-P12c test only)
  mut      ddbb909 + G-P12c 3 files with one reviewer mutant in content.py
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parent
repo = R.parents[2]
B = repo / "build"
SITE = str(repo / ".venv/Lib/site-packages")
sha = lambda b: hashlib.sha256(b).hexdigest()
COMMITS = {"ddbb909": "ddbb909b317856a22ee072577b5ae7ff1dd95aa2", "9b7ad0a": "9b7ad0a8c85d7e6ddbd2a922e80c185bbe1af13c"}
CONTENT, TEST, DOC = ("src/recoryn/ui/content.py", "tests/ui/test_content_deletion_slots_ui.py",
                      "docs/testing/g12-basis-a11y-cases.md")
OVER = {
    "gp12c": (B / "g-p12c/impl/candidate", {
        CONTENT: "c57183bb0aa30d87e4f82d7745defee3a1d88322c5e34acf7269112dbcbb78bd",
        TEST: "2dc8eaace1cedc7d54a96f1cc1ab7ca7a9e93a5e54fdd89e98d659d292cb494c",
        DOC: "2504bd5d6eb2582a14c3729b77f50a378f12cbfc684c63a3ce1e645a90086765"}),
    "x1": (B / "gs-p01-x1-tick-fix/candidate", {
        "src/recoryn/ui/main.py": "03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc",
        "tests/ui/test_x1_tick_isolation_ui.py": "1fe436cdfeb4a3d41cbea5b3bee596ef658c744cd51d724121b82e39aa6d909c",
        "docs/testing/gs-p01-x1-tick-cases.md": "a033e791b6d21c82c611378b27697eb0e68fe8e5246da3bbfa5aee722d400ecf"}),
    "gsp01b": (B / "gs-p01b/r3/candidate", {
        "src/recoryn/ui/main.py": "89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd",
        "tests/ui/test_gsp01b_safe_reads_ui.py": "cc50dae26de734351c33184eb6a79f91cc73effe4614c51110c323707bd9a18d",
        "tests/ui/test_track_health_ui.py": "7517453b116102441bf05603a888791534d09b8089bb48b31967da461836c228",
        "docs/testing/gs-p01b-safe-reads-cases.md": "07117f9cbeec60b93e6c5e0588e94f8f0fc144fba14e928149be6cf99c0df91c"}),
}
NODES = json.loads((R / "nodes.json").read_text("utf8"))


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


_BASES = {}


def base(key):
    if key not in _BASES:
        commit = COMMITS[key]
        archive = git("-c", "core.autocrlf=false", "archive", "--format=tar", commit)
        with tarfile.open(fileobj=io.BytesIO(archive)) as t:
            files = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
        blobs = {}
        for line in git("ls-tree", "-r", commit).decode().splitlines():
            meta, name = line.split("\t", 1)
            mode, kind, oid = meta.split()
            if kind == "blob":
                blobs[name] = oid
        assert set(files) == set(blobs)
        for name, data in files.items():
            assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name
        _BASES[key] = files
    return _BASES[key]


def overlay(key, only=None):
    root, pins = OVER[key]
    out = {}
    for name, digest in pins.items():
        if only is not None and name not in only:
            continue
        data = (root / name).read_bytes()
        assert b"\r" not in data and sha(data) == digest, name
        out[name] = data
    return out


C = overlay("gp12c")[CONTENT].decode()
FIN = ("            finally:\n                focus.restore(self.summary_candidates)\n")
MUTANTS = {
    # PM-1: the history wording only for the ValidationError class (the StateConflict DHU
    # paths would then get the generic wording)
    "PM-1": [('    if code == "DELETION_HISTORY_UNAVAILABLE":\n',
              '    if isinstance(error, ValidationError) and code == "DELETION_HISTORY_UNAVAILABLE":\n')],
    # PM-2: B restores the combo to no selection instead of the shown revision
    "PM-2": [("            self.versions.setCurrentIndex(self.versions.findData(shown) if shown else -1)\n",
              "            self.versions.setCurrentIndex(-1)\n")],
    # PM-3: the once-per-screen version forgets the screen generation
    "PM-3": [('            version=("unreadable", text, self.session_id, self.view_generation),\n',
              '            version=("unreadable", text, self.session_id),\n')],
    # PM-4: E drops the commit-fact prefix
    "PM-4": [('                self._unreadable(error, self.status, "편집은 저장됐습니다 · ")\n',
              "                self._unreadable(error, self.status)\n")],
    # PM-5: the unavailable state keeps the previous session's version list
    "PM-5": [("        self._loading = True\n        self.versions.clear()\n        self.summary_candidates.clear()\n        self._loading = False\n        self.show_transcript(None)\n",
              "        self._loading = True\n        self.summary_candidates.clear()\n        self._loading = False\n        self.show_transcript(None)\n")],
}


def mutate(label):
    text = C
    for old, new in MUTANTS[label]:
        assert text.count(old) == 1, (label, old)
        text = text.replace(old, new)
    return text.encode()


def make(label, selection, base_key, layers, *, crlf=False, changes=None, timeout=1800, env=None):
    ev = R / label
    ev.mkdir()
    tree = ev / "tree"
    tree.mkdir()
    data = dict(base(base_key))
    applied = {}
    for layer in layers:
        for name, blob in layer.items():
            data[name] = blob
            applied[name] = sha(blob)
    for name, blob in (changes or {}).items():
        data[name] = blob
        applied[name] = sha(blob)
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
            "timeout": timeout}
    if env:
        spec["env"] = {k: v.replace("{ev}", str(ev)) for k, v in env.items()}
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    save(ev / "overlay.json", {"base": COMMITS[base_key], "applied_lf_sha256": applied})
    return str(ev / "spec.json")


G, X, S = NODES["gp12c"], NODES["x1"], NODES["gsp01b"]
TEST_ONLY = overlay("gp12c", only={TEST})
FULL = overlay("gp12c")
X1_ALL = overlay("x1")
X1_NO_MAIN = overlay("x1", only={"tests/ui/test_x1_tick_isolation_ui.py", "docs/testing/gs-p01-x1-tick-cases.md"})
GSP = overlay("gsp01b")

if __name__ == "__main__":
    group = sys.argv[1]
    p = []
    if group == "base":
        p.append(make("base-lf", G, "ddbb909", [TEST_ONLY]))
    elif group == "cand":
        for i in (1, 2, 3):
            p.append(make(f"cand-lf-{i}", G, "ddbb909", [FULL]))
        p.append(make("cand-crlf-1", G, "ddbb909", [FULL], crlf=True))
    elif group == "combo":
        p.append(make("main-lf", G, "9b7ad0a", [FULL]))
        p.append(make("x1-lf", G + X, "9b7ad0a", [X1_ALL, FULL]))
        p.append(make("x1-base-lf", G + X, "9b7ad0a", [X1_ALL, TEST_ONLY]))
        p.append(make("stack-lf", G + X + S, "9b7ad0a", [X1_NO_MAIN, GSP, FULL]))
        p.append(make("stack-base-lf", G + X + S, "9b7ad0a", [X1_NO_MAIN, GSP, TEST_ONLY]))
    elif group == "mut":
        for label in MUTANTS:
            p.append(make(f"mut-{label}", G, "ddbb909", [FULL], changes={CONTENT: mutate(label)}))
    elif group == "soft":
        tail = (R / "probes/combined_soft_tail.py").read_bytes()
        assert bytes([13]) not in tail
        variant = {"tests/ui/test_pb_gp12c_combined_variant.py": FULL[TEST] + tail}
        node = ["tests/ui/test_pb_gp12c_combined_variant.py::test_pb_combined_soft"]
        env = {"PB_OUT": "{ev}/obs"}
        p.append(make("soft-ddbb909-lf", node, "ddbb909", [FULL, variant], env=env))
        p.append(make("soft-x1-lf", node, "9b7ad0a", [X1_ALL, FULL, variant], env=env))
        p.append(make("soft-stack-lf", node, "9b7ad0a", [X1_NO_MAIN, GSP, FULL, variant], env=env))
    elif group == "soft2":
        tail = (R / "probes/combined_soft_tail.py").read_bytes()
        variant = {"tests/ui/test_pb_gp12c_combined_variant.py": FULL[TEST] + tail}
        node = ["tests/ui/test_pb_gp12c_combined_variant.py::test_pb_combined_soft"]
        p.append(make("soft-stack-base-lf", node, "9b7ad0a", [X1_NO_MAIN, GSP, TEST_ONLY, variant], env={"PB_OUT": "{ev}/obs"}))
    else:
        raise SystemExit("unknown group")
    save(R / f"pipeline-{group}.json", p)
    print(json.dumps({"group": group, "runs": len(p)}))
