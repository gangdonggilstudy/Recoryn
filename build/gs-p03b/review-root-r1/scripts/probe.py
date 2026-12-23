"""Reviewer probe (not a test): facts behind the RE oracles at HEAD.

usage: probe.py <workdir>   (run with PYTHONPATH=<HEAD tree>/src; writes only under workdir)
Reports: library media file count after simulate, export folder listing, export.json top-level
keys, and stdout/stderr of the RE-03 and RE-06 refusals (stderr is what the RE rows don't read).
"""

from __future__ import annotations

import contextlib
import io
import json
import sys
from pathlib import Path

from recoryn import cli


def run(argv: list[str]) -> tuple[int, str, str]:
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = cli.main(argv)
    return code, out.getvalue(), err.getvalue()


def main() -> int:
    work = Path(sys.argv[1])
    work.mkdir(parents=True, exist_ok=False)
    root = work / "lib"
    code, out, err = run(["--root", str(root), "simulate", "--seconds", "0.02"])
    session = json.loads(out)["session_id"]
    media = sorted(p.relative_to(root).as_posix() for p in root.rglob("*")
                   if p.is_file() and p.name in {"audio.pcm", "blocks.jsonl"})
    target = work / "a"
    code1, out1, err1 = run(["--root", str(root), "export", session, "--output", str(target)])
    listing = sorted(p.relative_to(target).as_posix() for p in target.rglob("*") if p.is_file())
    index = json.loads((target / "export.json").read_text(encoding="utf-8"))
    code2, out2, err2 = run(["--root", str(root), "export", session, "--output", str(target)])
    empty = work / "empty"
    empty.mkdir()
    code3, out3, err3 = run(["--root", str(root), "export", session, "--output", str(empty)])
    report = {
        "simulate": [code, len(err)],
        "media_files": media,
        "export": [code1, len(err1)],
        "export_listing": listing,
        "export_json_type": type(index).__name__,
        "export_json_keys": sorted(index) if isinstance(index, dict) else None,
        "re03": [code2, out2.strip(), err2],
        "re06": [code3, out3.strip(), err3],
    }
    print(json.dumps(report, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
