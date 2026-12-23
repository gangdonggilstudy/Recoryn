"""Reviewer mutants of HEAD src/recoryn/cli.py, written independently of the author's script.

MB-04: exist_ok=True; MB-05: UNC string check made a no-op; MB-07: ancestor link/reparse
condition forced false (the lstat walk itself stays). Byte-different from the author's files on
purpose (MB-05 and MB-07), same defect class as contract r4 cases b.5.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/gs-p03b/review-root-r1/mutants"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"

EDITS = {
    "MB-04": [
        ("    resolved.mkdir(parents=True, exist_ok=False)\n",
         "    resolved.mkdir(parents=True, exist_ok=True)\n"),
    ],
    "MB-05": [
        ('    if str(path).startswith(("\\\\\\\\", "//")):\n',
         '    if False and str(path).startswith(("\\\\\\\\", "//")):\n'),
    ],
    "MB-07": [
        ("        if stat.S_ISLNK(metadata.st_mode) or (\n",
         "        if False and (stat.S_ISLNK(metadata.st_mode) or (\n"),
        ("            getattr(metadata, \"st_file_attributes\", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT\n"
         "        ):\n",
         "            getattr(metadata, \"st_file_attributes\", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT\n"
         "        )):\n"),
    ],
}


def main() -> int:
    head = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:src/recoryn/cli.py"],
        capture_output=True,
        check=True,
    ).stdout
    text = head.decode("utf-8")
    OUT.mkdir(parents=True, exist_ok=True)
    manifest = {"head_cli_sha256": hashlib.sha256(head).hexdigest(), "mutants": []}
    for mid, edits in EDITS.items():
        data = text
        for old, new in edits:
            assert data.count(old) == 1, (mid, old, data.count(old))
            data = data.replace(old, new, 1)
        raw = data.encode("utf-8")
        compile(raw, f"{mid}.py", "exec")
        (OUT / f"{mid}.py").write_bytes(raw)
        manifest["mutants"].append({"id": mid, "sha256": hashlib.sha256(raw).hexdigest()})
    (OUT / "mutants.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
