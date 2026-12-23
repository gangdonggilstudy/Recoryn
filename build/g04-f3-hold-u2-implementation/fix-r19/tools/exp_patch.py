"""FIX-R19 (pA): experiment only (TEMP tree, never a candidate): patch a copied tree's
_DatabaseIdentity.check to one final-component lstat, to bound the gain before designing.

usage: python -I exp_patch.py TREE VARIANT   (VARIANT: lstat1)
"""

import sys
from pathlib import Path

tree, variant = Path(sys.argv[1]), sys.argv[2]
EDITS = {
    "lstat1": (
        "src/recoryn/storage/_library_db.py",
        "        check_path(self.path)\n"
        "        stat = self.path.stat()\n"
        "        if (stat.st_dev, stat.st_ino) != (self.device, self.inode):\n"
        '            raise _LaneError("DATABASE_REPLACED")\n',
        "        import os as _os\n"
        "        stat = _os.lstat(self.path)\n"
        "        if (stat.st_dev, stat.st_ino) != (self.device, self.inode):\n"
        '            raise _LaneError("DATABASE_REPLACED")\n',
    ),
    "jp0": (
        "src/recoryn/storage/library.py",
        "            with self._without_root():\n"
        "                observed = self._journal_prefetch(fresh=True)\n",
        "            observed = None\n",
    ),
    "cfg0": (
        "src/recoryn/storage/_library_db.py",
        "            self._configure(connection, readonly=True)\n"
        "            legacy = self._slots[\"L\"].connection\n"
        "            connection.row_factory = legacy.row_factory if legacy is not None else None\n",
        "            legacy = self._slots[\"L\"].connection\n"
        "            connection.row_factory = legacy.row_factory if legacy is not None else None\n",
    ),
}
rel, old, new = EDITS[variant]
target = tree / rel
text = target.read_text("utf8")
assert text.count(old) == 1, variant
target.write_text(text.replace(old, new), "utf8", newline="\n")
print("patched", variant)
