"""Reviewer mutants (pA) on the exact candidate schema.py (d2c4f078). Each span occurs once.

usage: python -I make_mutants.py   -> review-pa-r1/mutants/MV*.json
"""

import json
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
OUT = REPO / "build/test-codec-order-s3/review-pa-r1/mutants"
FILE = "src/recoryn/schema.py"
NL = "\n"
LINE = "        or (2 * (len(value) + sum(ord(c) > 0xFFFF for c in value)) > 510)" + NL
HEAD = "def _mb_name(value: Any) -> str:" + NL + "    value = _mb_text(value)" + NL

M = {
    "MV1": ("933 codec call restored (author MX-1)", LINE,
            "        or (len(value.encode(\"utf-16-le\")) > 510)" + NL),
    "MV2": ("supplementary-plane term removed (author MX-2)", LINE,
            "        or (2 * len(value) > 510)" + NL),
    "MV3": ("lazy import of a module not loaded yet", HEAD,
            HEAD + "    import colorsys  # noqa: F401" + NL),
    "MV4": ("import statement of an already loaded module (no I/O without a hook)", HEAD,
            HEAD + "    import json as _json  # noqa: F401" + NL),
    "MV5": ("a guarded I/O call (sqlite3.connect) in the name check", HEAD,
            HEAD + "    sqlite3.connect(\":memory:\").close()" + NL),
    "MV7": ("length limit relaxed to 512 bytes", LINE,
            "        or (2 * (len(value) + sum(ord(c) > 0xFFFF for c in value)) > 512)" + NL),
}


def main() -> None:
    text = subprocess.run(
        ["git", "-C", str(REPO), "show", "d2c4f078:" + FILE], check=True, capture_output=True
    ).stdout.decode("utf8")
    OUT.mkdir(parents=True, exist_ok=True)
    for mid, (desc, old, new) in M.items():
        assert text.count(old) == 1, mid
        (OUT / (mid + ".json")).write_bytes(
            (json.dumps({"id": mid, "desc": desc, "file": FILE, "old": old, "new": new},
                        ensure_ascii=False, indent=1) + NL).encode("utf8"))
    print(sorted(M))


if __name__ == "__main__":
    main()
