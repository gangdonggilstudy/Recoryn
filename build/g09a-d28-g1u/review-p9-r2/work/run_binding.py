"""p9 R2: P9G-04 binding mutant, run on the r5 test (expect only the new audit assertion to fail)
and on the r4 test (expect no failure: the drift was undetected before r5).

Mutant (single span, test file only): add one extra top-level key to `_D28_AM1_LS016`.
Tree: git archive 4d7b297 (blob-checked) + schema/fixture/property (r4 == r5 bytes) + the
mutated test module. Light run: the 25 G1U nodes + LS016 row only, one pytest process each.
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import tarfile
import time
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g09a-d28-g1u"
OUT = UNIT / "review-p9-r2/run"
BASE = "4d7b29756915d7a9b3be243be53d34a90f6e2546"
TEST = "tests/unit/test_schema_catalog.py"
FIXED = {
    "src/recoryn/schema.py": "da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb",
    "tests/fixtures/g09_inventory_native_memory_literals_v1.json": "0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34",
    "tests/property/test_management_wire_case_space.py": "2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83",
}
VERSIONS = {
    "r5": (UNIT / "impl/r5/candidate" / TEST, "d2604d087159f75e96bc9b181b4691a392fd26c3fc133c1c4df01d8b41f4b9d3"),
    "r4": (UNIT / "impl/candidate" / TEST, "18068429863053b8227729b46f9c0a06cca34d7e39d857cfd2d6020f69dce32a"),
}
OLD = "_D28_AM1_LS016 = {\n"
NEW = '_D28_AM1_LS016 = {\n    "p9_binding_probe": 1,\n'
NODES = ["-k", "test_private_legacy_g1u or PRIVATE-LS016"]


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def memory() -> dict:
    ps = ("$o=Get-CimInstance Win32_OperatingSystem; "
          "'{0:N1} {1:N1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)")
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": float(out[0]), "commit_free_gb": float(out[1])}


def build(tree: Path, test_bytes: bytes) -> None:
    ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True).stdout
    blobs = {line.split("\t", 1)[1]: line.split()[2] for line in ls.splitlines() if line.split()[1] == "blob"}
    tar_bytes = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
                               capture_output=True, check=True).stdout
    overlay = {rel: (UNIT / "impl/r5/candidate" / rel).read_bytes() for rel in FIXED}
    for rel, digest in FIXED.items():
        assert hashlib.sha256(overlay[rel]).hexdigest() == digest, rel
    overlay[TEST] = test_bytes
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                data = tar.extractfile(m).read()
                assert blob_id(data) == blobs[m.name], m.name
                p = tree / m.name
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(overlay.get(m.name, data))


def run(label: str, test_bytes: bytes) -> dict:
    out = OUT / label
    out.mkdir(parents=True, exist_ok=True)
    tree = out / "tree"
    mem = memory()
    assert mem["ram_gb"] >= 6 and mem["commit_free_gb"] >= 2, ("L34 hold", mem)
    build(tree, test_bytes)
    tmp = Path("C:/Users/gangd/AppData/Local/Temp") / f"rcy-p9-g1u-r2-{label}"
    tmp.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONPATH=str(tree / "src"), TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    junit = out / "junit.xml"
    cmd = [str(REPO / ".venv/Scripts/python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
           "-W", "error::ResourceWarning", f"--junitxml={junit}", TEST, *NODES]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=1800)
    (out / "stdout.log").write_bytes(proc.stdout)
    root = ET.parse(junit).getroot()
    cases = list(root.iter("testcase"))
    failed = []
    for case in cases:
        bad = case.find("failure") if case.find("failure") is not None else case.find("error")
        if bad is not None:
            failed.append({"node": case.get("name"), "message": (bad.get("message") or "")[:300],
                           "line": next((ln for ln in (bad.text or "").splitlines() if "test_schema_catalog.py:" in ln), "")})
    shutil.rmtree(tree)
    shutil.rmtree(tmp, ignore_errors=True)
    return {"label": label, "memory": mem, "tests": len(cases), "failed": failed, "wall_s": round(time.time() - t0, 1),
            "test_sha256": hashlib.sha256(test_bytes).hexdigest()}


def main() -> None:
    results = {"start_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    for version, (path, digest) in VERSIONS.items():
        data = path.read_bytes()
        assert hashlib.sha256(data).hexdigest() == digest, version
        text = data.decode("utf-8")
        assert text.count(OLD) == 1, version
        results[f"{version}-control"] = run(f"{version}-control", data)
        results[f"{version}-binding"] = run(f"{version}-binding", text.replace(OLD, NEW, 1).encode("utf-8"))
    results["end_utc"] = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.json").write_bytes((json.dumps(results, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    for key, value in results.items():
        if isinstance(value, dict):
            print(key, value["tests"], len(value["failed"]), [f["node"] for f in value["failed"]], [f["line"] for f in value["failed"]])


if __name__ == "__main__":
    main()
