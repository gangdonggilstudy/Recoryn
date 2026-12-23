"""G-P13b-a mutants of the candidate (case-space section A a.5): 19 required + 2 optional.

Each mutant is exact-once text replacement(s) on candidate/src/recoryn/models/_artifact_io.py
(MLA-8: candidate/src/recoryn/ui/models.py). Writes work/mutants/<ID>.py and mutants.json.
MLA-18 (the query under the lock) is not generated: a failing hook would leave the module lock
held and stop the rest of the process; it stays a recorded optional mutant.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

UNIT = Path(__file__).resolve().parent.parent
IO = "src/recoryn/models/_artifact_io.py"
MODELS = "src/recoryn/ui/models.py"

SWEEP = "        if use.users == 0 and (replaced or not use.evidence.valid()):\n"
LISTING = "            _exact_listing(use.bundle.directory, set(use.bundle.names), io)\n"
LISTED = "            listed = True\n        except ArtifactError:\n"
THRESHOLD = "        if usage.free < _reserve_bytes(usage.total) - RELEASE_MARGIN:\n"
QUERY = "            usage = bundle._io.disk_usage(bundle.directory)\n"
CANDIDATES = "            if use.users == 0 and use.bundle.sealed\n"
TAKE = "            if use.users == 0 and _BUNDLES.get(record) is use:\n                del _BUNDLES[record]\n"
OSERR = (
    "        try:\n"
    "            usage = bundle._io.disk_usage(bundle.directory)\n"
    "        except OSError:\n"
    "            low.append((record, use))  # unknown free space: release (as DISK_UNKNOWN refuses)\n"
    "            continue\n"
)
RELEASE_START = '    Returns how many copies it closed."""\n    with _LOCK:\n'
INUSE = '            else:\n                raise ArtifactError("MODEL_CHECKSUM_MISMATCH", "BUNDLE_CHANGED")  # in use\n'

MUTANTS: list[tuple[str, bool, str, str, list[tuple[str, str]], list[str]]] = [
    ("MY8", True, IO, "_sweep: users == 0 removed", [(SWEEP, "        if replaced or not use.evidence.valid():\n")], ["A-01", "A-02"]),
    ("MY1", True, IO, "_sweep: users == 0 and replaced", [(SWEEP, "        if use.users == 0 and replaced:\n")], ["A-03"]),
    ("MLA-1", True, IO, "reuse: no listing check", [(LISTING, "            pass  # MLA-1\n")], ["A-05", "A-08", "A-09"]),
    ("MLA-2", True, IO, "reuse: retire even when the listing is the same", [(LISTED, "            listed = False\n        except ArtifactError:\n")], ["A-06"]),
    ("MLA-3", True, IO, "release: free <= threshold", [(THRESHOLD, THRESHOLD.replace(" < ", " <= "))], ["A-10", "A-12"]),
    ("MLA-4", True, IO, "release: closes nothing", [(RELEASE_START, RELEASE_START.replace("    with _LOCK:\n", "    return 0\n    with _LOCK:\n"))], ["A-11", "A-13", "A-20"]),
    ("MLA-5", True, IO, "release: closes copies in use too", [(CANDIDATES, "            if use.bundle.sealed\n"), (TAKE, "            if _BUNDLES.get(record) is use:\n                del _BUNDLES[record]\n")], ["A-14"]),
    ("MLA-6", True, IO, "release: keeps on a query OSError", [("            low.append((record, use))  # unknown free space: release (as DISK_UNKNOWN refuses)\n            continue\n", "            continue\n")], ["A-15", "A-21"]),
    ("MLA-7", True, IO, "release: no margin (free < reserve)", [(THRESHOLD, "        if usage.free < _reserve_bytes(usage.total):\n")], ["A-10", "A-12"]),
    ("MLA-8", True, MODELS, "refresh_cleanup does not call the release", [("        release_low_space()  # first, so its failed cleanups are counted below\n", "")], ["A-20"]),
    ("MLA-9", True, IO, "release: the query OSError escapes", [(OSERR, QUERY.replace("            ", "        ", 1))], ["A-15", "A-21"]),
    ("MLA-10", True, IO, "release: take-off without re-checking users and identity", [(TAKE + "                chosen.append(use.bundle)\n", "            _BUNDLES.pop(record, None)\n            chosen.append(use.bundle)\n")], ["A-17"]),
    ("MLA-11", True, IO, "reuse: an in-use mismatch shares the old copy", [(INUSE, "            else:\n                use.users += 1\n                return use.bundle\n")], ["A-07"]),
    ("MLA-12", True, IO, "reuse: an in-use mismatch copies anew", [(INUSE, "            else:\n                pass  # MLA-12\n")], ["A-07"]),
    ("MLA-13", True, IO, "release threshold from RESERVE_MINIMUM only", [(THRESHOLD, "        if usage.free < RESERVE_MINIMUM - RELEASE_MARGIN:\n")], ["A-13"]),
    ("MLA-14", True, IO, "release threshold from the fraction only", [(THRESHOLD, "        if usage.free < usage.total * RESERVE_FRACTION // 100 - RELEASE_MARGIN:\n")], ["A-11"]),
    ("MLA-15", True, IO, "release: one copy per call", [("        for record, use in low:\n", "        for record, use in low[:1]:\n")], ["A-16"]),
    ("MLA-16", True, IO, "release: queries the parent (TEMP) instead of the copy folder", [(QUERY, "            usage = bundle._io.disk_usage(bundle.directory.parent)\n")], ["A-11", "A-13"]),
    ("MLA-17", True, IO, "release: closes without taking the record off the table", [(TAKE, "            if use.users == 0 and _BUNDLES.get(record) is use:\n")], ["A-18"]),
    ("MLA-10b", False, IO, "release: take-off re-checks users but not identity (O-3)", [(TAKE, "            if use.users == 0:\n                _BUNDLES.pop(record, None)\n")], []),
    ("MLA-19", False, IO, "_sweep: same_place removed", [("        replaced = same_place and keep is not None and record != keep.record_id\n", "        replaced = keep is not None and record != keep.record_id\n")], ["A-04"]),
]


def main() -> None:
    out = UNIT / "work/mutants"
    out.mkdir(parents=True, exist_ok=True)
    manifest = []
    for mid, required, rel, definition, edits, rows in MUTANTS:
        text = (UNIT / "candidate" / rel).read_text(encoding="utf-8")
        for old, new in edits:
            assert text.count(old) == 1, (mid, old[:50], text.count(old))
            text = text.replace(old, new)
        data = text.encode("utf-8")
        compile(data, f"{mid}.py", "exec")
        (out / f"{mid}.py").write_bytes(data)
        manifest.append({"id": mid, "required": required, "file": rel, "definition": definition,
                         "rows": [f"G13B-{r}" for r in rows], "sha256": hashlib.sha256(data).hexdigest()})
    (out / "mutants.json").write_bytes((json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8"))
    print(len(manifest), sum(m["required"] for m in manifest))


if __name__ == "__main__":
    main()
