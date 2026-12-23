"""FIX-R19 (pA author): the 7 mutants of fix-r19/case-space.md 8.4 (CONTROL = no --mutant).
Each span must occur exactly once in fix-r19/candidate.

usage: python -I make_r19_mutants.py   -> fix-r19/mutants/MR19-*.json
"""

import hashlib
import json
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g04-f3-hold-u2-implementation/fix-r19")
DB = "src/recoryn/storage/_library_db.py"
LIB = "src/recoryn/storage/library.py"

OPEN_OLD = (
    "        check_path(self.identity.path)\n"
    "        self.identity.check()\n"
    '        readonly = lane == "R"\n'
    "        connection = sqlite3.connect(\n"
    '            self.identity.path.as_uri() + "?mode=ro" if readonly else self.identity.path,\n'
    "            uri=readonly,\n"
    "            timeout=0 if readonly else self.native_timeout_ms / 1000,\n"
    "            check_same_thread=False,\n"
    "            isolation_level=None,\n"
    "        )\n"
    "        try:\n"
    "            self._configure(connection, readonly=readonly)\n"
    "            check_path(self.identity.path)\n"
    "            self.identity.check()\n"
)
OPEN_NEW = OPEN_OLD.replace("        check_path(self.identity.path)\n", "", 1).replace(
    "            check_path(self.identity.path)\n", "", 1
)

MUTANTS = {
    "MR19-A1": {
        "file": DB,
        "old": "        info = os.lstat(self.path)\n        _final_component(info)\n",
        "new": "        check_path(self.path)\n        info = os.lstat(self.path)\n"
        "        _final_component(info)\n",
        "expect": "R19-ID01 (a whole-path walk per use)",
    },
    "MR19-A2": {
        "file": DB,
        "old": "        info = os.lstat(self.path)\n        _final_component(info)\n",
        "new": "        info = os.lstat(self.path)\n",
        "expect": "R19-ID02 (hard link accepted)",
    },
    "MR19-A3": {
        "file": DB,
        "old": "        if (info.st_dev, info.st_ino) != (self.device, self.inode):\n",
        "new": "        if False:\n",
        "expect": "RP-H01 file/directory replaced; replacement rows",
    },
    "MR19-A4": {
        "file": DB,
        "old": OPEN_OLD,
        "new": OPEN_NEW,
        "expect": "R19-ID03 cold open through an ancestor junction",
    },
    "MR19-E1": {
        "file": LIB,
        "old": '        journal = safe_path(self.root, "deletion-journal")  # safe_path ends with check_path\n',
        "new": '        journal = safe_path(self.root, "deletion-journal")  # safe_path ends with check_path\n'
        "        check_path(journal)\n",
        "expect": "R19-E1 (one more walk per listing)",
    },
    "MR19-W1": {
        "file": LIB,
        "old": "                finally:\n                    self._writer_revisit.on = False\n",
        "new": "                finally:\n                    pass\n",
        "expect": "R19-W1 (the next pair's first look re-stamps too)",
    },
    "MR19-W2": {
        "file": LIB,
        "old": '        status = os.stat(self.root / "deletion-journal")\n'
        "        return (status.st_dev, status.st_ino, status.st_mtime_ns)\n",
        "new": "        return self._intent_stamp  # type: ignore[return-value]\n",
        "expect": "R19-W2 (a change between the looks is not seen)",
    },
}


def main() -> None:
    out = STAGE / "mutants"
    out.mkdir(exist_ok=True)
    texts = {rel: (STAGE / "candidate" / rel).read_text("utf8") for rel in (DB, LIB)}
    for name, mutant in MUTANTS.items():
        assert texts[mutant["file"]].count(mutant["old"]) == 1, name
        assert mutant["old"] != mutant["new"], name
        data = (json.dumps(mutant, indent=1, ensure_ascii=False) + "\n").encode("utf8")
        (out / f"{name}.json").write_bytes(data)
        print(name, hashlib.sha256(data).hexdigest()[:16])


if __name__ == "__main__":
    main()
