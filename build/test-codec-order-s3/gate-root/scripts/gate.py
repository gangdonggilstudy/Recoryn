"""Root HEAVY gate for TEST-CODEC-ORDER-S3 (exact tree e76cf56). One test process per invocation.

usage:
  python gate.py prepare            # build LF/CRLF trees from git archive and verify them
  python gate.py run <label>        # memory check, then exactly one test process
  python gate.py cleanup            # delete trees, tars and TEMP dirs
labels: b-lf b-crlf new-lf new-crlf r06-lf r06-lf-nodetect
"""
import hashlib
import json
import os
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/test-codec-order-s3"
G = UNIT / "gate-root"
COMMIT = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
BRANCH = "task/test-codec-order-s3-publish-r2"
VENV_PY = REPO / ".venv/Scripts/python.exe"
BASE_PY = Path("C:/Users/gangd/AppData/Local/Programs/Python/Python313/python.exe")
U2ENV = str(REPO / ".venv/Lib/site-packages")
SUMMARY = G / "summary.json"
B_MODULES = ["tests/property/test_management_wire_case_space.py", "tests/unit/test_schema_catalog.py",
             "tests/unit/test_management_wire_api.py"]
NEW_MODULE = ["tests/integration/test_management_codec_no_io.py"]
U2_MODULES = ["tests/integration/test_job_publication.py", "tests/integration/test_deletion_history_authority.py",
              "tests/integration/test_unfinished_recovery.py", "tests/integration/test_append_fencing.py",
              "tests/integration/test_pending_deletion_restart.py"]
CODEC_FILES = ["src/recoryn/schema.py", "tests/fixtures/g09_inventory_native_memory_literals_v1.json",
               "tests/unit/test_schema_catalog.py", "tests/integration/test_management_codec_no_io.py"]


def sha(b):
    return hashlib.sha256(b).hexdigest()


def git(*args, **kw):
    return subprocess.run(["git", "-C", str(REPO), *args], check=True, capture_output=True, **kw).stdout


def load_summary():
    return json.loads(SUMMARY.read_text("utf8")) if SUMMARY.exists() else {"commit": COMMIT, "runs": {}}


def save_summary(s):
    SUMMARY.write_text(json.dumps(s, indent=2, ensure_ascii=False) + "\n", "utf8")


def memory():
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "$o=Get-CimInstance Win32_OperatingSystem; $o.FreePhysicalMemory/1MB; $o.FreeVirtualMemory/1MB"],
                         check=True, capture_output=True, text=True).stdout.split()
    return round(float(out[0]), 2), round(float(out[1]), 2)


def git_blob_sha1(data):
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def prepare():
    s = load_summary()
    git("cat-file", "-e", COMMIT + "^{commit}")
    head = git("rev-parse", BRANCH).decode().strip()
    ver = {"commit_exists": True, "branch": BRANCH, "branch_rev": head, "branch_matches": head == COMMIT,
           "parent": git("rev-parse", COMMIT + "^").decode().strip()}
    manifest = json.loads((UNIT / "impl/candidate-manifest.json").read_text("utf8"))
    entries = []
    for line in git("ls-tree", "-r", "-z", "--full-tree", COMMIT).split(b"\0"):
        if line:
            meta, path = line.split(b"\t", 1)
            mode, typ, obj = meta.decode().split()
            entries.append((mode, typ, obj, path.decode("utf8")))
    assert all(t == "blob" for _, t, _, _ in entries), "non-blob entry"
    assert not any(m == "120000" for m, _, _, _ in entries), "symlink present"
    trees = {}
    for eol, flag in (("lf", "false"), ("crlf", "true")):
        tar_path = G / f"{eol}.tar"
        tree = G / f"tree-{eol}"
        assert not tree.exists(), tree
        with tar_path.open("xb") as fh:
            subprocess.run(["git", "-C", str(REPO), "-c", f"core.autocrlf={flag}", "archive", "--format=tar", COMMIT],
                           check=True, stdout=fh)
        files = {}
        with tarfile.open(tar_path) as tar:
            pax_comment = tar.pax_headers.get("comment")
            for m in tar.getmembers():
                if m.isfile():
                    data = tar.extractfile(m).read()
                    p = tree / m.name
                    p.parent.mkdir(parents=True, exist_ok=True)
                    p.write_bytes(data)
                    files[m.name] = data
                else:
                    assert m.isdir(), (m.name, m.type)
        trees[eol] = files
        ver[f"{eol}_tar_sha256"] = sha(tar_path.read_bytes())
        ver[f"{eol}_pax_comment"] = pax_comment
        ver[f"{eol}_pax_comment_matches"] = pax_comment == COMMIT
        ver[f"{eol}_file_count"] = len(files)
    lf, crlf = trees["lf"], trees["crlf"]
    paths = {p for _, _, _, p in entries}
    ver["ls_tree_count"] = len(entries)
    ver["lf_paths_equal_ls_tree"] = set(lf) == paths
    ver["crlf_paths_equal_ls_tree"] = set(crlf) == paths
    blob_mismatch = [p for _, _, o, p in entries if git_blob_sha1(lf[p]) != o]
    ver["lf_blob_sha1_mismatch"] = blob_mismatch
    converted, unchanged, bad = [], [], []
    for p in sorted(paths):
        a, b = lf[p], crlf[p]
        if a == b:
            unchanged.append(p)
        elif b.replace(b"\r\n", b"\n") == a and b"\r\n" not in a:
            converted.append(p)
        else:
            bad.append(p)
    ver["crlf_converted_count"] = len(converted)
    ver["crlf_unchanged_count"] = len(unchanged)
    ver["crlf_bad"] = bad
    ver["crlf_converted_by_ext"] = {}
    for p in converted:
        ext = Path(p).suffix or "<none>"
        ver["crlf_converted_by_ext"][ext] = ver["crlf_converted_by_ext"].get(ext, 0) + 1
    unchanged_text_like = [p for p in unchanged if Path(p).suffix in (".py", ".md", ".toml", ".txt", ".json", ".yml",
                                                                       ".yaml", ".cfg", ".ini") and b"\n" in lf[p]]
    ver["crlf_unchanged_text_like"] = unchanged_text_like
    codec = {}
    for p in CODEC_FILES:
        want = manifest[p]["lf_sha256"]
        codec[p] = {"manifest_lf_sha256": want, "lf_tree_sha256": sha(lf[p]), "lf_bytes": len(lf[p]),
                    "manifest_bytes": manifest[p]["bytes"],
                    "lf_match": sha(lf[p]) == want and len(lf[p]) == manifest[p]["bytes"],
                    "crlf_tree_has_crlf": b"\r\n" in crlf[p],
                    "crlf_tree_lf_normalized_match": sha(crlf[p].replace(b"\r\n", b"\n")) == want}
    ver["codec_files"] = codec
    ver["codec_all_lf_match"] = all(v["lf_match"] and v["crlf_tree_lf_normalized_match"] for v in codec.values())
    ok = (ver["branch_matches"] and ver["lf_pax_comment_matches"] and ver["crlf_pax_comment_matches"]
          and ver["lf_paths_equal_ls_tree"] and ver["crlf_paths_equal_ls_tree"] and not blob_mismatch and not bad
          and ver["codec_all_lf_match"])
    ver["ok"] = ok
    s["exact_tree"] = ver
    save_summary(s)
    print(json.dumps({k: v for k, v in ver.items() if k not in ("codec_files", "crlf_unchanged_text_like")}, indent=1))
    print(json.dumps(codec, indent=1))
    print("unchanged text-like:", unchanged_text_like[:40], len(unchanged_text_like))
    return 0 if ok else 1


def junit_counts(path):
    root = ET.parse(path).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.iter("testsuite"))
    c = {k: sum(int(x.get(k, 0)) for x in suites) for k in ("tests", "failures", "errors", "skipped")}
    bad = []
    for tc in root.iter("testcase"):
        for child in tc:
            if child.tag in ("failure", "error", "skipped"):
                bad.append({"node": f"{tc.get('classname')}::{tc.get('name')}", "kind": child.tag,
                            "message": (child.get("message") or "")[:300]})
    c["passed"] = c["tests"] - c["failures"] - c["errors"] - c["skipped"]
    c["non_pass"] = bad
    return c


def run(label):
    s = load_summary()
    assert s.get("exact_tree", {}).get("ok"), "prepare first"
    assert label not in s["runs"], f"{label} already recorded; no automatic retry"
    eol = "crlf" if "crlf" in label else "lf"
    tree = G / f"tree-{eol}"
    tmp = G / "tmp" / label
    tmp.mkdir(parents=True, exist_ok=False)
    junit = G / "junit" / f"{label}.xml"
    readings = []
    for attempt in range(11):
        ram, commit = memory()
        readings.append({"t": time.strftime("%H:%M:%S"), "free_ram_gb": ram, "commit_free_gb": commit})
        if ram >= 6.0 and commit >= 2.0:
            break
        print(json.dumps({"label": label, "memory_wait": readings[-1]}), flush=True)
        time.sleep(60)
    else:
        s["runs"][label] = {"status": "STOPPED_MEMORY", "memory": readings}
        save_summary(s)
        print("STOPPED_MEMORY", readings)
        return 2
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    common = ["-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning", f"--junitxml={junit}"]
    extra = {}
    if label.startswith("b-") or label.startswith("new-"):
        modules = B_MODULES if label.startswith("b-") else NEW_MODULE
        cmd = [str(VENV_PY), "-m", "pytest", *common, *modules]
        selection = modules
    else:
        nodes = (UNIT / "u2obs17-nodes.txt").read_text("utf8").split()
        assert len(nodes) == 36 and sha((UNIT / "u2obs17-nodes.txt").read_bytes()).startswith("d356956d")
        selection = U2_MODULES + nodes
        out_json = G / "runs" / f"{label}.json"
        env["CODEC_PROBE_U2ENV"] = U2ENV
        if label == "r06-lf":
            env["CODEC_PROBE_DETECT"] = "1"
        else:
            env.pop("CODEC_PROBE_DETECT", None)
        cmd = [str(BASE_PY), "-I", "-B", str(G / "scripts/run_node.py"), str(tree), str(out_json), "none", "0", "--",
               *common, f"--basetemp={tmp / 'basetemp'}", *selection]
        extra = {"run_node_sha256": sha((G / "scripts/run_node.py").read_bytes()),
                 "CODEC_PROBE_U2ENV": U2ENV, "CODEC_PROBE_DETECT": env.get("CODEC_PROBE_DETECT")}
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=3600)
    wall = round(time.time() - t0, 1)
    (G / "logs" / f"{label}.stdout.log").write_bytes(proc.stdout)
    (G / "logs" / f"{label}.stderr.log").write_bytes(proc.stderr)
    lines = proc.stdout.decode("utf8", "replace").strip().splitlines()
    rec = {"tree": f"tree-{eol}", "cmd": cmd, "cwd": str(tree), "selection_count": len(selection),
           "env": {k: env.get(k) for k in ("PYTHONPATH", "TEMP", "TMP", "QT_QPA_PLATFORM")}, **extra,
           "memory": readings, "returncode": proc.returncode, "wall_s": wall, "tail": lines[-3:],
           "junit": junit_counts(junit) if junit.exists() else None}
    s = load_summary()
    s["runs"][label] = rec
    save_summary(s)
    print(json.dumps({k: rec[k] for k in ("returncode", "wall_s", "tail", "memory")}, ensure_ascii=False))
    print(json.dumps(rec["junit"] and {k: v for k, v in rec["junit"].items() if k != "non_pass"}),
          len(rec["junit"]["non_pass"]) if rec["junit"] else None)
    return proc.returncode


def cleanup():
    import shutil
    removed = []
    for p in [G / "tree-lf", G / "tree-crlf", G / "tmp", G / "lf.tar", G / "crlf.tar"]:
        if p.is_dir():
            shutil.rmtree(p)
            removed.append(str(p))
        elif p.exists():
            p.unlink()
            removed.append(str(p))
    s = load_summary()
    s["cleanup"] = {"removed": removed, "remaining": sorted(str(x.relative_to(G)) for x in G.rglob("*") if x.is_file())}
    save_summary(s)
    print(json.dumps(s["cleanup"], indent=1))
    return 0


if __name__ == "__main__":
    cmd = sys.argv[1]
    sys.exit(prepare() if cmd == "prepare" else run(sys.argv[2]) if cmd == "run" else cleanup())
