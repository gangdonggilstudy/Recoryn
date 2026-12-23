"""GS-P03b root recheck r2: reviewer mutants and output-leak probes of HEAD src/recoryn/cli.py.

Mutants (product defect classes, at most 3):
- MB-05m: the UNC refusal stays, but a create attempt (Path.mkdir -> os.mkdir) on the network
  path comes first and its OSError is swallowed. The r1 spy set (Path.lstat, os.lstat, os.stat)
  never sees it; the r2 os.mkdir guard does.
- MB-04: exist_ok=True (same edit as contract r4 b.5 and review r1).
- MB-07: the ancestor link/reparse condition forced false (lstat walk kept), as review r1.
Probes (not product mutants; output-check sensitivity only):
- P-PATH: _output_directory prints the user-given output path to stderr.
- P-ROOT: _output_directory prints the library root to stderr.
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/gs-p03b/review-root-r2/variants"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"

REFUSE = '        raise ValueError("Network export paths are not supported")\n'
HEADER = "def _output_directory(path: Path, library_root: Path) -> Path:\n"

EDITS = {
    "MB-05m": [
        (
            REFUSE,
            "        try:\n"
            "            path.mkdir()  # MB-05m: a create attempt reaches the network path first\n"
            "        except OSError:\n"
            "            pass\n" + REFUSE,
        ),
    ],
    "MB-04": [
        (
            "    resolved.mkdir(parents=True, exist_ok=False)\n",
            "    resolved.mkdir(parents=True, exist_ok=True)\n",
        ),
    ],
    "MB-07": [
        (
            "        if stat.S_ISLNK(metadata.st_mode) or (\n",
            "        if False and (stat.S_ISLNK(metadata.st_mode) or (\n",
        ),
        (
            '            getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT\n'
            "        ):\n",
            '            getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT\n'
            "        )):\n",
        ),
    ],
    "P-PATH": [
        (HEADER, HEADER + '    print(str(path), file=__import__("sys").stderr)  # probe\n'),
    ],
    "P-ROOT": [
        (HEADER, HEADER + '    print(str(library_root), file=__import__("sys").stderr)  # probe\n'),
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
    manifest = {"head_cli_sha256": hashlib.sha256(head).hexdigest(), "variants": []}
    for vid, edits in EDITS.items():
        data = text
        for old, new in edits:
            assert data.count(old) == 1, (vid, old, data.count(old))
            data = data.replace(old, new, 1)
        raw = data.encode("utf-8")
        compile(raw, f"{vid}.py", "exec")
        (OUT / f"{vid}.py").write_bytes(raw)
        manifest["variants"].append({"id": vid, "sha256": hashlib.sha256(raw).hexdigest()})
    (OUT / "variants.json").write_text(json.dumps(manifest, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(manifest, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
