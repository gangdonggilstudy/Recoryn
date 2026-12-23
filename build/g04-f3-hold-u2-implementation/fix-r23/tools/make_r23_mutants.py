"""FIX-R23 (pA author): the five mandatory mutants of the sealed case-space section 4, as
single exact spans of the candidate library.py (run_nodes.py --mutant format).

usage: python -I make_r23_mutants.py   -> fix-r23/mutants/*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r23")
LIB = "src/recoryn/storage/library.py"
I8, I12, I16 = " " * 8, " " * 12, " " * 16

MUTANTS = {
    "MF1-1": (
        "_sql_call converts a register _PermitExpired again (F1 removed)",
        I12 + "if (\n" + I16 + "isinstance(error, _sql._PermitExpired)\n"
        + I16 + "and bound is not None\n" + I16 + 'and bound.kind == "register"\n'
        + I12 + "):\n"
        + I16 + "# F1: an expired registration budget is the register boundary's to map\n"
        + I16 + "# (SQLite BUSY, origin=permit), never a deletion-history failure.\n"
        + I16 + "raise\n",
        "",
        "U23-S1, U23-R2",
    ),
    "MF2-1": (
        "after COMMIT the registration deadline is used again (F2 branch removed)",
        I8 + 'if state.kind == "register" and self._sql_commit_returned():\n'
        + I12 + "self._acquire_publication_root(state)\n" + I12 + "return\n",
        "",
        "U23-V4a, U23-V4b, U23-R1",
    ),
    "MF2-2": (
        "no safety limit after COMMIT",
        I12 + "if _publication_clock() - started >= _PUBLICATION_ROOT_LIMIT:\n",
        I12 + "if False:  # MF2-2\n",
        "U23-L1",
    ),
    "MF2-3": (
        "the publication wait also applies before COMMIT",
        I8 + 'if state.kind == "register" and self._sql_commit_returned():\n',
        I8 + 'if state.kind == "register":  # MF2-3\n',
        "U23-S1",
    ),
    "MF2-4": (
        "the publication wait is not recorded",
        I8 + "self._publication_waits.append(\n"
        + I12 + '{"kind": state.kind, "seconds": waited, "outcome": outcome, "past_deadline": past}\n'
        + I8 + ")\n",
        I8 + "pass  # MF2-4\n",
        "U23-V4a, U23-L1",
    ),
}


def main() -> None:
    text = (STAGE / "candidate" / LIB).read_text("utf8")
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    for name, (title, old, new, expect) in MUTANTS.items():
        assert text.count(old) == 1, name
        compile(text.replace(old, new), LIB, "exec")
        data = json.dumps(
            {"id": name, "title": title, "file": LIB, "old": old, "new": new, "expect": expect},
            ensure_ascii=False,
            indent=1,
        ).encode("utf8") + b"\n"
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16], title)


if __name__ == "__main__":
    main()
