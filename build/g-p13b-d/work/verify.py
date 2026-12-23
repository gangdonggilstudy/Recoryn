"""G-P13b-d verifier (case-space section 2-4): comment-only src change and append-only doc fix.

usage: verify.py [--tree]   (--tree also builds the exact tree and runs V-06 ruff and V-07 pytest)
Standard library only for V-01..V-05 and D-01..D-04; negative controls N-1..N-4 must FAIL.
Writes build/g-p13b-d/runs/verify/summary.json.
"""

from __future__ import annotations

import ast
import hashlib
import io
import json
import marshal
import os
import re
import shutil
import subprocess
import sys
import tarfile
import time
import tokenize
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g-p13b-d"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"
SRC = "src/recoryn/models/artifacts.py"
DOC = "docs/testing/g13-manual-model-cases.md"
REVIEW = "docs/reviews/g13-manual-model-review.md"
MANUAL = "tests/unit/test_manual_models.py"
IO = "src/recoryn/models/_artifact_io.py"
GS04 = "docs/testing/gs04-provider-facts-cases.md"

# D-02 hand table: citation token in the new section -> (file, {line: required substring}).
CITES: dict[str, tuple[str, dict[int, str]]] = {
    ":351": (DOC, {351: "이 절만 추가했다"}),
    ":475": (DOC, {475: "이 절만 추가했"}),
    ":506": (DOC, {506: "둘 중 하나만"}),
    ":483": (DOC, {483: "둘 다 있으면 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다"}),
    ":679": (DOC, {679: "실제 CTranslate2의 `vocabulary.txt` `files` 읽기"}),
    "faster_whisper/utils.py:91-97": (DOC, {506: "faster_whisper/utils.py:91-97"}),
    "transcribe.py:674-696": (DOC, {506: "transcribe.py:674-696"}),
    f"{REVIEW}:295-297": (REVIEW, {295: "probe_ct2_vocab", 296: "`vocabulary.txt`는 무시한다", 297: "json만 깨뜨리면"}),
    ":298": (REVIEW, {298: "더 엄격한 G13 정책"}),
    ":256-258": (REVIEW, {256: "무작위 가중치 합성 Whisper", 257: "`vocabulary.txt`만 있으면", 258: "실가중치는 여전히 외부 게이트다"}),
    f"{IO}:322": (IO, {322: '"VOCABULARY_AMBIGUOUS"'}),
    f"{MANUAL}:1070-1076": (MANUAL, {1070: '@x("G13-X-08")', 1076: "VOCABULARY_AMBIGUOUS"}),
    f"{SRC}:37-39": (SRC, {37: "G13R-01", 39: "ambiguous and refused"}),
    f"{GS04}:36": (GS04, {36: "artifacts.py"}),
}
# The doc's own repeated phrases checked against :506 as well (the two sentences being corrected).
EXTRA_506 = "실제 CTranslate2가 `files`의 `vocabulary.txt`를 읽는지는 실가중치 외부 게이트(NOT_RUN)다"
SECTIONS = ["## 3. ", "## 4. ", "### 4.2 ", "## 6. ", "## 7. ", "### 7.1 "]  # cited by tests


def show(path: str) -> bytes:
    return subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:{path}"],
                          capture_output=True, check=True).stdout


def tokens(src: bytes) -> list[tuple]:
    skip = {tokenize.COMMENT, tokenize.NL}
    return [(t.type, t.string, t.start, t.end) for t in tokenize.tokenize(io.BytesIO(src).readline) if t.type not in skip]


def v_checks(head: bytes, cand: bytes) -> dict[str, bool]:
    a, b = head.decode("utf-8").split("\n"), cand.decode("utf-8").split("\n")
    changed = [i + 1 for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y] if len(a) == len(b) else None
    return {
        "V-01": head.count(b"\n") == cand.count(b"\n"),
        "V-02": changed is not None and set(changed) <= {37, 38, 39}
        and all(a[i - 1].lstrip().startswith("#") and b[i - 1].lstrip().startswith("#") for i in changed),
        "V-03": ast.dump(ast.parse(head), include_attributes=True) == ast.dump(ast.parse(cand), include_attributes=True),
        "V-04": marshal.dumps(compile(head, "artifacts.py", "exec")) == marshal.dumps(compile(cand, "artifacts.py", "exec")),
        "V-05": tokens(head) == tokens(cand),
    }


def d_checks(head_doc: bytes, cand_doc: bytes, heads: dict[str, list[str]]) -> dict[str, bool]:
    suffix = cand_doc[len(head_doc):] if cand_doc.startswith(head_doc) else b""
    section = suffix.decode("utf-8")
    found = set(re.findall(r"`([^`\s]*:\d+(?:-\d+)?)`", section))
    cites_ok = bool(found) and found <= set(CITES)
    for token in found & set(CITES):
        path, lines = CITES[token]
        cites_ok &= all(text in heads[path][n - 1] for n, text in lines.items())
    cites_ok &= EXTRA_506 in heads[DOC][505]
    head_lines = head_doc.decode("utf-8").split("\n")
    cand_lines = cand_doc.decode("utf-8").split("\n")
    sections_ok = all(
        [i for i, line in enumerate(head_lines) if line.startswith(s)]
        == [i for i, line in enumerate(cand_lines) if line.startswith(s)] != []
        for s in SECTIONS
    )
    return {
        "D-01": cand_doc.startswith(head_doc) and suffix.startswith("\n## §G-P13b-d".encode()),
        "D-02": cites_ok,
        "D-03": sections_ok,
        "D-04": "VOCABULARY_AMBIGUOUS" in "\n".join(heads[IO]) and "VOCABULARY_AMBIGUOUS" in "\n".join(heads[MANUAL]),
    }


def build_tree(tree: Path, overlay: dict[str, bytes]) -> int:
    ls = subprocess.run(["git", "-C", str(REPO), "ls-tree", "-r", BASE], capture_output=True, text=True, check=True).stdout
    blobs = {line.split("\t", 1)[1]: line.split()[2] for line in ls.splitlines() if line.split()[1] == "blob"}
    tar = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "archive", "--format=tar", BASE],
                         capture_output=True, check=True).stdout
    count = 0
    with tarfile.open(fileobj=io.BytesIO(tar)) as archive:
        for member in archive.getmembers():
            if not member.isfile():
                continue
            data = archive.extractfile(member).read()
            assert hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest() == blobs[member.name], member.name
            path = tree / member.name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(overlay.get(member.name, data))
            count += 1
    return count


def memory() -> dict:
    ps = ("$o=Get-CimInstance Win32_OperatingSystem; "
          "'{0:N1} {1:N1}' -f ($o.FreePhysicalMemory/1MB),($o.FreeVirtualMemory/1MB)")
    out = subprocess.run(["powershell.exe", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.split()
    return {"ram_gb": float(out[0]), "commit_free_gb": float(out[1])}


def main() -> int:
    head_src, head_doc = show(SRC), show(DOC)
    cand_src = (UNIT / "candidate" / SRC).read_bytes()
    cand_doc = (UNIT / "candidate" / DOC).read_bytes()
    heads = {p: show(p).decode("utf-8").split("\n") for p in (DOC, REVIEW, IO, MANUAL, SRC, GS04)}
    result: dict = {"base": BASE, "candidate": {SRC: hashlib.sha256(cand_src).hexdigest(), DOC: hashlib.sha256(cand_doc).hexdigest()}}
    result["V"] = v_checks(head_src, cand_src)
    result["D"] = d_checks(head_doc, cand_doc, heads)

    # Negative controls: each must make the named checks FAIL.
    order = b'WHISPER_VOCABULARIES = ("vocabulary.json", "vocabulary.txt")'
    assert cand_src.count(order) == 1
    n1 = cand_src.replace(order, b'WHISPER_VOCABULARIES = ("vocabulary.txt", "vocabulary.json")')
    n2 = cand_src.replace(b"# G13 refuses both", b"# extra line\n# G13 refuses both", 1)
    lines = cand_doc.split(b"\n")
    lines[505] = lines[505].replace("둘 중 하나만".encode(), "둘 중 하나".encode(), 1)
    n3 = b"\n".join(lines)
    n4 = cand_doc[:len(head_doc)] + cand_doc[len(head_doc):].replace(b"`:506`", b"`:507`", 1)
    negatives = {
        "N-1": ({k for k, ok in v_checks(head_src, n1).items() if not ok}, {"V-02", "V-03", "V-04", "V-05"}),
        "N-2": ({k for k, ok in v_checks(head_src, n2).items() if not ok}, {"V-01", "V-03", "V-04"}),
        "N-3": ({k for k, ok in d_checks(head_doc, n3, heads).items() if not ok}, {"D-01"}),
        "N-4": ({k for k, ok in d_checks(head_doc, n4, heads).items() if not ok}, {"D-02"}),
    }
    result["N"] = {k: {"failed": sorted(got), "must_fail": sorted(need), "ok": need <= got} for k, (got, need) in negatives.items()}

    if "--tree" in sys.argv:
        out = UNIT / "runs" / "verify"
        tree = out / "tree"
        if tree.exists():
            shutil.rmtree(tree)
        mem = memory()
        assert mem["ram_gb"] >= 6 and mem["commit_free_gb"] >= 2, ("L34 hold", mem)
        files = build_tree(tree, {SRC: cand_src, DOC: cand_doc})
        py = str(REPO / ".venv/Scripts/python.exe")
        env = dict(os.environ)
        env.pop("PYTEST_ADDOPTS", None)
        ruff = {}
        for name, cmd in (("ruff_check", [py, "-m", "ruff", "check", SRC]), ("ruff_format", [py, "-m", "ruff", "format", "--check", SRC])):
            proc = subprocess.run(cmd, cwd=tree, env=env, capture_output=True, timeout=600)
            ruff[name] = proc.returncode == 0
        tmp = Path("C:/Users/gangd/AppData/Local/Temp/rcy-p9-g13bd-verify")
        tmp.mkdir(parents=True, exist_ok=True)
        env.update(PYTHONPATH=str(tree / "src") + os.pathsep + str(tree), TEMP=str(tmp), TMP=str(tmp), QT_QPA_PLATFORM="offscreen")
        t0 = time.time()
        proc = subprocess.run([py, "-m", "pytest", "-q", "-p", "no:cacheprovider", "-W", "error::ResourceWarning",
                               f"--basetemp={tmp / 'bt'}", f"--junitxml={out / 'junit.xml'}", MANUAL],
                              cwd=tree, env=env, capture_output=True, timeout=1800)
        (out / "stdout.log").write_bytes(proc.stdout)
        result["V"]["V-06"] = ruff["ruff_check"] and ruff["ruff_format"]
        result["V"]["V-07"] = proc.returncode == 0
        result["tree"] = {"archive_files": files, "memory": mem, "pytest_tail": proc.stdout.decode("utf8", "replace").strip().splitlines()[-1:],
                          "pytest_wall_s": round(time.time() - t0, 1), "ruff": ruff}
        shutil.rmtree(tree)
        shutil.rmtree(tmp, ignore_errors=True)
    out = UNIT / "runs" / "verify"
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_bytes((json.dumps(result, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    ok = all(result["V"].values()) and all(result["D"].values()) and all(n["ok"] for n in result["N"].values())
    print(json.dumps({"V": result["V"], "D": result["D"], "N": {k: v["ok"] for k, v in result["N"].items()}, "ok": ok}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
