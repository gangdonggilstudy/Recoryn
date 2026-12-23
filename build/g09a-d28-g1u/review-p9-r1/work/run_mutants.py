"""p9 non-author mutation run for G09a-D28-G1U (root-approved HEAVY, one job).

Tree: git archive 4d7b297 (core.autocrlf=false), every file checked against its git blob id,
then the 6 candidate files overlaid (sha256 pinned). One LF tree. Control run, then 10
single-span mutants of src/recoryn/schema.py, each on the three B1112 modules, sequential,
one pytest process at a time. Product modules are never imported by this script.
"""
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g09a-d28-g1u"
OUT = UNIT / "review-p9-r1/run"
TREE = OUT / "tree-lf"
TMP = Path("C:/Users/gangd/AppData/Local/Temp/recoryn-p9-g1u-mut")
BASE = "4d7b29756915d7a9b3be243be53d34a90f6e2546"
KST = timezone(timedelta(hours=9))
CAND = {
    "src/recoryn/schema.py": "da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb",
    "tests/fixtures/g09_inventory_native_memory_literals_v1.json": "0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34",
    "tests/unit/test_schema_catalog.py": "18068429863053b8227729b46f9c0a06cca34d7e39d857cfd2d6020f69dce32a",
    "tests/property/test_management_wire_case_space.py": "2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83",
    "docs/testing/g09-migration-backup-cases.md": "b75efcb90aabbf80dea9d67b8a0101523c5ae63182490b1d60ed6b9ce6e8f953",
    "docs/implementation/v1-gap-plan.md": "77811b38a48cfdc087088ac0e5df92a25a2ede603c541906d5c4fb8b03d053d4",
}
MODULES = [
    "tests/property/test_management_wire_case_space.py",
    "tests/unit/test_schema_catalog.py",
    "tests/unit/test_management_wire_api.py",
]
G1U_ONLY_TUPLE = (
    '    (\n'
    '        "LEGACY_SECURITY_G1U_TYPED_ONLY",\n'
    '        ("security.consent.legacy", "security.grants_legacy"),\n'
    '        (0, 1),\n'
    '    ),\n'
)
META9_TUPLE_OLD = (
    '        ("security.consent", "security.cost", "security.cost.legacy", "security.grants_legacy"),\n'
    '        (0, 1),\n'
)
META9_TUPLE_NEW = (
    '        ("security.consent", "security.cost", "security.cost.legacy", "security.grants_legacy"),\n'
    '        (1,),\n'
)
LAST_TUPLE_END = (
    '        ("security.consent", "security.cost", "security.cost.legacy", "security.grants_legacy"),\n'
    '        (0, 1),\n'
    '    ),\n'
    ')\n'
)
MUTANTS = [
    ("M1", "S1 토큰 `security_grants` 제거", ') | {"security_grants"}\n_COLLATIONS', ')\n_COLLATIONS'),
    ("M2", "COST2_META9 tuple의 physical (0, 1) -> (1,)", META9_TUPLE_OLD, META9_TUPLE_NEW),
    ("M3", "G1U_TYPED_ONLY tuple 삭제", G1U_ONLY_TUPLE, ""),
    ("M4", "CONS2 없는 G1U+V1(C05) tuple 추가",
     LAST_TUPLE_END,
     LAST_TUPLE_END[:-2]
     + '    (\n        "LEGACY_SECURITY_G1U_TYPED_COST1_NO_CONS2",\n'
       '        ("security.consent.legacy", "security.cost.legacy", "security.grants_legacy"),\n'
       '        (0, 1),\n    ),\n)\n'),
    ("M5", "_IDENTIFIERS에 H05~H07 표 이름 추가(일반 확장)",
     ') | {"security_grants"}\n_COLLATIONS',
     ') | {"security_grants", "hand_compositepk", "hand_ipk", "hand_textpk", "hand_wr_pu", "hand_wr_up"}\n_COLLATIONS'),
    ("M6", "_table이 무타입 열을 BLOB으로 허용",
     '        column_type = item.pop()[1]\n',
     '        column_type = item.pop()[1] if item else "BLOB"\n'),
    ("M7", "legacy 루프가 legacy component를 찾지 않음",
     "                for component in _CP_COMPONENTS + _LEGACY_COMPONENTS\n",
     "                for component in _CP_COMPONENTS\n"),
    ("M8", "legacy trio DDL에서 security_local_endpoints.model_digest 열 누락",
     'generation TEXT, model_digest TEXT, expires REAL NOT NULL DEFAULT 0);",\n    ),\n    "security.grants_legacy"',
     'generation TEXT, expires REAL NOT NULL DEFAULT 0);",\n    ),\n    "security.grants_legacy"'),
    ("M9", "혼합 profile에서 legacy component FP 비교 생략",
     "            if observed_fp != fixed_fp:\n                return _SchemaInspectionFacts(",
     "            if observed_fp != fixed_fp and not (\n"
     "                name in _LEGACY_COMPONENT_DDL\n"
     "                and any(c[0] not in _LEGACY_COMPONENT_DDL for c in components)\n"
     "            ):\n                return _SchemaInspectionFacts("),
    ("M10", "current 후보 판정이 security_grants를 무시",
     "    supplied = frozenset(logical_objects)\n",
     '    supplied = frozenset(pair for pair in logical_objects if pair[0] != "security_grants")\n'),
]


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def now() -> dict:
    t = datetime.now(timezone.utc)
    return {"utc": t.isoformat(timespec="seconds"), "kst": t.astimezone(KST).isoformat(timespec="seconds")}


def memory() -> dict:
    ps = ("$o=Get-CimInstance Win32_OperatingSystem; "
          "'{0:N1} {1:N1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)")
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": float(out[0]), "commit_free_gb": float(out[1])}


def blob_id(data: bytes) -> str:
    return hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()


def build_tree() -> dict:
    assert not TREE.exists(), "tree exists"
    ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True).stdout
    blobs = {}
    for line in ls.splitlines():
        meta, path = line.split("\t", 1)
        mode, kind, oid = meta.split()
        if kind == "blob":
            blobs[path] = oid
    tar_bytes = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
                               capture_output=True, check=True).stdout
    count = 0
    with tarfile.open(fileobj=io.BytesIO(tar_bytes)) as tar:
        for m in tar.getmembers():
            if not m.isfile():
                continue
            data = tar.extractfile(m).read()
            assert blob_id(data) == blobs[m.name], m.name
            p = TREE / m.name
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(data)
            count += 1
    assert count == len(blobs), (count, len(blobs))
    for rel, digest in CAND.items():
        data = (UNIT / "impl/candidate" / rel).read_bytes()
        assert sha(data) == digest, rel
        (TREE / rel).write_bytes(data)
    return {"files": count, "archive_sha256": sha(tar_bytes)}


def run(label: str) -> dict:
    junit = OUT / f"junit-{label}.xml"
    env = dict(os.environ, PYTHONPATH=str(TREE / "src"), TEMP=str(TMP), TMP=str(TMP), QT_QPA_PLATFORM="offscreen")
    env.pop("PYTEST_ADDOPTS", None)
    cmd = [str(REPO / ".venv/Scripts/python.exe"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
           "-W", "error::ResourceWarning", f"--junitxml={junit}", *MODULES]
    t0 = time.time()
    proc = subprocess.run(cmd, cwd=TREE, env=env, capture_output=True, timeout=3600)
    (OUT / f"stdout-{label}.log").write_bytes(proc.stdout)
    (OUT / f"stderr-{label}.log").write_bytes(proc.stderr)
    root = ET.parse(junit).getroot()
    suites = [root] if root.tag == "testsuite" else list(root)
    tests = sum(int(s.get("tests", 0)) for s in suites)
    failed = []
    for case in root.iter("testcase"):
        if case.find("failure") is not None or case.find("error") is not None:
            node = case.get("classname", "") + "::" + case.get("name", "")
            kind = "failure" if case.find("failure") is not None else "error"
            msg = (case.find(kind).get("message") or "")[:200]
            failed.append({"node": node, "kind": kind, "message": msg})
    skipped = sum(1 for c in root.iter("testcase") if c.find("skipped") is not None)
    return {"returncode": proc.returncode, "wall_s": round(time.time() - t0, 1), "tests": tests,
            "failed": len(failed), "skipped": skipped, "failed_nodes": failed,
            "tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:]}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    TMP.mkdir(parents=True, exist_ok=True)
    summary = {"start": now(), "memory_start": memory(), "base": BASE, "modules": MODULES}
    m = summary["memory_start"]
    assert m["ram_gb"] >= 6 and m["commit_free_gb"] >= 2, ("L34 hold", m)
    summary["tree"] = build_tree()
    schema_path = TREE / "src/recoryn/schema.py"
    original = schema_path.read_bytes()
    probe = subprocess.run([str(REPO / ".venv/Scripts/python.exe"), "-c", "import recoryn, sys; print(recoryn.__file__)"],
                           cwd=TREE, env=dict(os.environ, PYTHONPATH=str(TREE / "src")), capture_output=True, text=True)
    summary["import_origin"] = probe.stdout.strip()
    assert str(TREE).replace("/", "\\").lower() in summary["import_origin"].lower(), summary["import_origin"]
    summary["control"] = run("control")
    print("control", {k: v for k, v in summary["control"].items() if k != "failed_nodes"}, flush=True)
    assert summary["control"]["failed"] == 0 and summary["control"]["tests"] == 1112, "control not green"
    results = []
    text = original.decode("utf-8")
    for mid, desc, old, new in MUTANTS:
        assert text.count(old) == 1, (mid, text.count(old))
        mutated = text.replace(old, new, 1)
        schema_path.write_bytes(mutated.encode("utf-8"))
        mem = memory()
        r = run(mid)
        r.update(id=mid, description=desc, mutated_sha256=sha(mutated.encode("utf-8")), memory=mem,
                 verdict="KILLED" if r["failed"] > 0 else "SURVIVED")
        results.append(r)
        schema_path.write_bytes(original)
        assert sha(schema_path.read_bytes()) == CAND["src/recoryn/schema.py"]
        print(mid, r["verdict"], r["failed"], r["tests"], r["wall_s"], flush=True)
    summary["mutants"] = results
    summary["end"] = now()
    summary["memory_end"] = memory()
    (OUT / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    shutil.rmtree(TREE)
    shutil.rmtree(TMP, ignore_errors=True)
    print("done", summary["start"], summary["end"], flush=True)


if __name__ == "__main__":
    main()
