"""Make a unified diff (git apply -p1) of draft files against the R17 starting point.

usage: python -I mkpatch.py OUT.patch WORKDIR REL [REL ...]
  base = fix-r16/candidate/REL (byte-identical to fix-r17/candidate at FIX-R17 start)
  new  = WORKDIR/REL (the sub-agent's scratch copy; LF only)
"""

import difflib
import hashlib
import json
import sys
from pathlib import Path

FROZEN = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r16/candidate")


def main() -> None:
    out, work, rels = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:]
    chunks, meta = [], {}
    for rel in rels:
        old = (FROZEN / rel).read_bytes()
        new = (work / rel).read_bytes()
        assert b"\r" not in old and b"\r" not in new, rel
        diff = difflib.unified_diff(
            old.decode("utf8").splitlines(keepends=True),
            new.decode("utf8").splitlines(keepends=True),
            fromfile="a/" + rel,
            tofile="b/" + rel,
            n=3,
        )
        text = "".join(diff)
        assert text, ("no change", rel)
        chunks.append(f"diff --git a/{rel} b/{rel}\n" + text)
        meta[rel] = {
            "base_lf_sha256": hashlib.sha256(old).hexdigest(),
            "draft_lf_sha256": hashlib.sha256(new).hexdigest(),
        }
    data = "".join(chunks).encode("utf8")
    out.write_bytes(data)
    meta["patch_sha256"] = hashlib.sha256(data).hexdigest()
    out.with_suffix(".patch.json").write_text(json.dumps(meta, indent=1) + "\n", encoding="utf8")
    print(json.dumps(meta, indent=1))


if __name__ == "__main__":
    main()
