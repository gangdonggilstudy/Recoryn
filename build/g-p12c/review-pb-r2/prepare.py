"""pB G-P12c review r2 tree/spec builder. usage: prepare.py all

Publish-order stack = git archive e76cf56 (blob-verified) + X1 r2 (3) + GS-P01b r3c
(main.py, 2 tests from r3, case doc from r3c) + G-P12c r2 (3), pinned LF overlays.
CRLF converts only *.py.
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
COMMIT = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
CONTENT, TEST, DOC = ("src/recoryn/ui/content.py", "tests/ui/test_content_deletion_slots_ui.py",
                      "docs/testing/g12-basis-a11y-cases.md")
LAYERS = {
    "x1": [(B / "gs-p01-x1-tick-fix/r2/candidate", "src/recoryn/ui/main.py", "03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc"),
           (B / "gs-p01-x1-tick-fix/r2/candidate", "tests/ui/test_x1_tick_isolation_ui.py", "1871ed6f0ced86e0a79243045ec0ca8dc1fefdd6ed2eadf8b4879b1779de3630"),
           (B / "gs-p01-x1-tick-fix/r2/candidate", "docs/testing/gs-p01-x1-tick-cases.md", "0273bf2586334f3cdc4d6392e4eb787237a7e2e4bf7caa52fb46a163a834bbbc")],
    "gsp01b": [(B / "gs-p01b/r3/candidate", "src/recoryn/ui/main.py", "89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd"),
               (B / "gs-p01b/r3/candidate", "tests/ui/test_gsp01b_safe_reads_ui.py", "cc50dae26de734351c33184eb6a79f91cc73effe4614c51110c323707bd9a18d"),
               (B / "gs-p01b/r3/candidate", "tests/ui/test_track_health_ui.py", "7517453b116102441bf05603a888791534d09b8089bb48b31967da461836c228"),
               (B / "gs-p01b/r3c/candidate", "docs/testing/gs-p01b-safe-reads-cases.md", "b5c14216128de48f6fb97d43d7590f2b8c179aab90d55a04e5d52075f3c57f53")],
    "r2": [(B / "g-p12c/r2/candidate", CONTENT, "3cd3ef3e8126e0a81b186e69b0bbe62a1da30a61ed6c0be4482c80d9c7c90422"),
           (B / "g-p12c/r2/candidate", TEST, "e8dc2ad470f082f98d2d71cd85991af19c9941add39ecd783e54f3db15724ddf"),
           (B / "g-p12c/r2/candidate", DOC, "e10062a0052fadfddaa6ed0d313e258baae9d788ef219038a756f0b1784d351a")],
    "r1content": [(B / "g-p12c/impl/candidate", CONTENT, "c57183bb0aa30d87e4f82d7745defee3a1d88322c5e34acf7269112dbcbb78bd")],
}
NODES = json.loads((R / "nodes.json").read_text("utf8"))


def save(p, v):
    with Path(p).open("xb") as f:
        f.write((json.dumps(v, indent=2, ensure_ascii=False) + "\n").encode())


def git(*args):
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, check=True).stdout


with tarfile.open(fileobj=io.BytesIO(git("-c", "core.autocrlf=false", "archive", "--format=tar", COMMIT))) as t:
    BASE = {m.name: t.extractfile(m).read() for m in t.getmembers() if m.isfile()}
blobs = {}
for line in git("ls-tree", "-r", COMMIT).decode().splitlines():
    meta, name = line.split("\t", 1)
    if meta.split()[1] == "blob":
        blobs[name] = meta.split()[2]
assert set(BASE) == set(blobs)
for name, data in BASE.items():
    assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[name], name


def layer(key, only=None):
    out = {}
    for root, name, digest in LAYERS[key]:
        if only is not None and name not in only:
            continue
        data = (root / name).read_bytes()
        assert b"\r" not in data and sha(data) == digest, name
        out[name] = data
    return out


X1, GSP, R2 = layer("x1"), layer("gsp01b"), layer("r2")
STACK = [X1, GSP]  # GS-P01b main.py supersedes X1's (publish order)
C2 = R2[CONTENT].decode()
BRANCH = ("            else _NO_SESSION_TEXT\n            if self.session_id is None\n")
MUTANTS = {
    # MQ-1: the C2 unavailable state drops the listed id instead of holding it
    "MQ-1": [("        self._enter_session()\n        self.session_id = session_id\n        self._expected_active = None\n",
              "        self._enter_session()\n        self.session_id = None\n        self._expected_active = None\n")],
    # MQ-2: the no-session wording only while the panel is disabled (the AP-1 reset)
    "MQ-2": [(BRANCH, "            else _NO_SESSION_TEXT\n            if self.session_id is None and not self.isEnabled()\n")],
    # MQ-3: the empty-transcript advice is never shown (live session without a revision too)
    "MQ-3": [(BRANCH, "            else _NO_SESSION_TEXT\n            if True\n")],
}


def mutate(label):
    text = C2
    for old, new in MUTANTS[label]:
        assert text.count(old) == 1, (label, old)
        text = text.replace(old, new)
    return text.encode()


def make(label, selection, layers, *, crlf=False, env=None, timeout=1800, flags=None):
    ev = R / label
    ev.mkdir()
    tree = ev / "tree"
    tree.mkdir()
    data = dict(BASE)
    applied = {}
    for item in layers:
        for name, blob in item.items():
            data[name] = blob
            applied[name] = sha(blob)
    mapping = {}
    for n, b in list(data.items()):
        raw = b.replace(b"\n", b"\r\n") if crlf and n.endswith(".py") else b
        if raw != b:
            mapping[n] = {"LF": sha(b), "raw": sha(raw)}
        p = tree / n
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(raw)
        data[n] = raw
    spec = {"tree": str(tree), "evidence": str(ev), "site_packages": SITE, "selection": selection,
            "required_nodes": selection, "files": {n: sha(b) for n, b in data.items()}, "timeout": timeout}
    if flags:
        spec["pytest_flags"] = flags
    if env:
        spec["env"] = {k: v.replace("{ev}", str(ev)) for k, v in env.items()}
    save(ev / "spec.json", spec)
    save(ev / "newline-map.json", mapping)
    save(ev / "overlay.json", {"base": COMMIT, "applied_lf_sha256": applied})
    return str(ev / "spec.json")


G, X, S = NODES["gp12c"], NODES["x1"], NODES["gsp01b"]
TEST_ONLY = {TEST: R2[TEST]}
if __name__ == "__main__":
    assert sys.argv[1] == "all"
    tail = (R / "probes/combined_soft_tail.py").read_bytes()
    assert bytes([13]) not in tail
    variant = {"tests/ui/test_pb_gp12c_combined_variant.py": R2[TEST] + tail}
    soft = ["tests/ui/test_pb_gp12c_combined_variant.py::test_pb_combined_soft"]
    if len(sys.argv) > 2 and sys.argv[2] == "r2b":
        R2B = {}
        for root, name, digest in [(B / "g-p12c/r2b/candidate", TEST, "4845e885e12f5d27ee6870d08307ccd49e6e881754b86b7d2f760775921c20e6"),
                                   (B / "g-p12c/r2b/candidate", DOC, "ef66b9339888ed573a5b5b5793e9e3a321ad392ddbfa9dcfe7061efd7634f90c")]:
            data = (root / name).read_bytes()
            assert bytes([13]) not in data and sha(data) == digest, name
            R2B[name] = data
        R2BL = {**R2, **R2B}
        order = {"order_probe.py": (R / "probes/order_probe.py").read_bytes()}
        tick = [x for x in G if "test_g12c_tick_row[" in x]
        p = [make("b-stack-all-lf", G + X + S, STACK + [R2BL]),
             make("b-stack-all-crlf", G + X + S, STACK + [R2BL], crlf=True),
             make("b-stack-base-lf", G, STACK + [{TEST: R2B[TEST]}]),
             make("b-order-r2", tick, STACK + [R2, order], flags=["-p", "order_probe"]),
             make("b-order-r2b", tick, STACK + [R2BL, order], flags=["-p", "order_probe"])]
        for n in range(1, 11):
            p.append(make(f"b-tick-lf-{n}", tick, STACK + [R2BL]))
        save(R / "pipeline-r2b.json", p)
        print(json.dumps({"runs": len(p)}))
        sys.exit(0)
    p = [
        make("stack-all-lf", G + X + S, STACK + [R2]),
        make("stack-all-crlf", G + X + S, STACK + [R2], crlf=True),
        make("stack-gp12c-lf-2", G, STACK + [R2]),
        make("stack-base-lf", G, STACK + [TEST_ONLY]),
        make("stack-r1content-lf", G, STACK + [R2, layer("r1content")]),
    ]
    for label in MUTANTS:
        p.append(make(f"mut-{label}", G, STACK + [R2, {CONTENT: mutate(label)}]))
    for n in (3, 4, 5):
        p.append(make(f"stack-gp12c-lf-{n}", G, STACK + [R2]))
    plugin = {"delay_selection.py": (R / "probes/delay_selection.py").read_bytes()}
    tick = [x for x in G if "test_g12c_tick_row[" in x]
    for d in ("0", "0.8"):
        p.append(make(f"tick-delay-{d.replace('.', '')}", tick, STACK + [R2, plugin], flags=["-p", "delay_selection"],
                      env={"PB_SELECTION_DELAY": d}))
    for n in (1, 2, 3):
        p.append(make(f"soft-stack-{n}", soft, STACK + [R2, variant], env={"PB_OUT": "{ev}/obs"}))
    save(R / "pipeline-all.json", p)
    print(json.dumps({"runs": len(p)}))
