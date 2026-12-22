"""review-pa-r1 (w5:pA, non-author): build four private test trees from Git objects.

usage: python -I build_trees.py
Writes only under review-pa-r1/trees/ and review-pa-r1/trees.json.

BASE comes from `git archive cf1e561` (read-only; the repository's own worktree
conversion applies, core.autocrlf=true -> text files CRLF, like a Windows checkout).
Not root's base tar. Overlays are written CRLF too (text), after verifying their LF
SHA-256 against the assignment/spec values:
  base-orig  BASE as archived
  base-fix   BASE + candidate tests/ui/test_device_policy_ui.py (LF 910a06e0...)
  u2-orig    BASE + the 23 files of fix-r15/spec-exact23-r15.json (each LF hash checked)
  u2-fix     u2-orig + the candidate test file
"""

import hashlib
import io
import json
import subprocess
import tarfile
from pathlib import Path

REPO = Path("D:/project/Recoryn")
HERE = REPO / "build/test-g16s-audit-01/review-pa-r1"
TREES = HERE / "trees"
BASE = "cf1e561f8972f19c72f1417590fca8e69cdb6cde"
TEST = "tests/ui/test_device_policy_ui.py"
CAND = REPO / "build/test-g16s-audit-01/candidate" / TEST
CAND_LF = "910a06e04819f2072e05431ae4d2bb0fc9ae11d326a318875e7240bcf0b5ed28"
BASE_TEST_LF = "b30016cf76c60222128e46a851e85aac31736850f10c635e420b9377bbac76cc"
SPEC23 = REPO / "build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json"


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def lf(b: bytes) -> bytes:
    return b.replace(b"\r\n", b"\n")


def crlf(b: bytes) -> bytes:
    return lf(b).replace(b"\n", b"\r\n")


def main() -> None:
    assert not TREES.exists(), "trees already built; never overwrite"
    raw = subprocess.run(
        ["git", "-C", str(REPO), "archive", "--format=tar", BASE],
        check=True,
        capture_output=True,
    ).stdout
    base: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(raw)) as tar:
        for m in tar.getmembers():
            if m.isfile():
                base[m.name] = tar.extractfile(m).read()  # type: ignore[union-attr]
    crlf_files = sum(b"\r\n" in b for b in base.values())
    assert sha(lf(base[TEST])) == BASE_TEST_LF, "archived test file is not the BASE original"

    cand = CAND.read_bytes()
    assert b"\r" not in cand and sha(cand) == CAND_LF, "candidate test file hash"

    spec = json.loads(SPEC23.read_text("utf8"))
    assert spec["base"] == BASE and len(spec["files"]) == 23
    u2: dict[str, bytes] = {}
    for rel, meta in spec["files"].items():
        data = lf((REPO / meta["source"]).read_bytes())
        assert sha(data) == meta["lf_sha256"], rel
        u2[rel] = data

    variants = {
        "base-orig": {},
        "base-fix": {TEST: cand},
        "u2-orig": dict(u2),
        "u2-fix": {**u2, TEST: cand},
    }
    manifest = {
        "base_commit": BASE,
        "archive_sha256": sha(raw),
        "archive_files": len(base),
        "archive_files_with_crlf": crlf_files,
        "candidate_test_lf_sha256": CAND_LF,
        "trees": {},
    }
    for name, overlay in variants.items():
        root = TREES / name
        files = dict(base)
        for rel, data in overlay.items():
            files[rel] = crlf(data)
        for rel, data in files.items():
            path = root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        manifest["trees"][name] = {
            "files": len(files),
            "overlay_lf_sha256": {rel: sha(lf(d)) for rel, d in sorted(overlay.items())},
            "test_file_lf_sha256": sha(lf(files[TEST])),
        }
    (HERE / "trees.json").write_text(json.dumps(manifest, indent=1) + "\n", "utf8")
    print(json.dumps({k: v for k, v in manifest.items() if k != "trees"}))
    for name, t in manifest["trees"].items():
        print(name, t["files"], len(t["overlay_lf_sha256"]), t["test_file_lf_sha256"][:12])


if __name__ == "__main__":
    main()
