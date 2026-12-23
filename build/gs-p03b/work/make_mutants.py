"""GS-P03b required mutants of HEAD src/recoryn/cli.py (case-space section 5): MB-01, 02, 04, 05, 07.

Writes work/mutants/<ID>.py and mutants.json (id, span, definition, detecting rows, sha256).
"""

from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/gs-p03b"
BASE = "e76cf5630f30049a5f2cb3e741fb73016c19607a"

LINK_CHECK = (
    "    for ancestor in (absolute, *absolute.parents):\n"
    "        try:\n"
    "            metadata = ancestor.lstat()\n"
    "        except FileNotFoundError:\n"
    "            continue\n"
    "        if stat.S_ISLNK(metadata.st_mode) or (\n"
    '            getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT\n'
    "        ):\n"
    '            raise ValueError("Linked export paths are not supported")\n'
)

MUTANTS = [
    ("MB-01", "cli.py:23", "빈 LOCALAPPDATA를 설정으로 취급", ["GSP03B-CR-03"],
     '    return Path(base) / "Recoryn" if base else Path.home() / ".local" / "share" / "recoryn"\n',
     '    return Path(base) / "Recoryn" if base is not None else Path.home() / ".local" / "share" / "recoryn"\n'),
    ("MB-02", "cli.py:466", "잡히는 예외 payload message에 str(error)", ["CE 40행"],
     '        payload = {"error": type(error).__name__, "message": "Operation failed; media preserved"}\n',
     '        payload = {"error": type(error).__name__, "message": str(error)}\n'),
    ("MB-04", "cli.py:208", "_output_directory의 exist_ok=True", ["GSP03B-RE-06"],
     "    resolved.mkdir(parents=True, exist_ok=False)\n",
     "    resolved.mkdir(parents=True, exist_ok=True)\n"),
    ("MB-05", "cli.py:193-194", "_output_directory의 UNC 문자열 검사 제거", ["GSP03B-RE-04"],
     '    if str(path).startswith(("\\\\\\\\", "//")):\n        raise ValueError("Network export paths are not supported")\n',
     ""),
    ("MB-07", "cli.py:196-204", "_output_directory의 조상 링크·재분석 검사 제거", ["GSP03B-RE-05"],
     LINK_CHECK, ""),
]


def main() -> None:
    base = subprocess.run(
        ["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:src/recoryn/cli.py"],
        capture_output=True,
        check=True,
    ).stdout
    text = base.decode("utf-8")
    out = UNIT / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for mid, span, definition, rows, old, new in MUTANTS:
        assert text.count(old) == 1, (mid, text.count(old))
        data = text.replace(old, new, 1).encode("utf-8")
        compile(data, f"{mid}.py", "exec")
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "span": span, "definition": definition, "rows": rows,
                         "sha256": hashlib.sha256(data).hexdigest()})
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(hashlib.sha256(base).hexdigest()[:16])
    for item in manifest:
        print(item["id"], item["span"], item["sha256"][:16])


if __name__ == "__main__":
    main()
