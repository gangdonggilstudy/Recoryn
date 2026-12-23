"""FIX-R21 (pA): the G17-C test body (tests/integration/test_append_durability_crash.py,
BASE ddbb909 lines 241-301), applied to one saved image, on one tree.

mode strict  : the test's own oracle (stat of both files of every recorded writer folder)
mode tolerant: the same, except a recorded folder missing audio.pcm or blocks.jsonl
               contributes no sequences and gets no truncation (a crash between creations)
usage: python -I verify_image.py TREE IMAGE_DIR PERSISTENCE MODE OUT_JSON
"""

import json
import shutil
import sys
import tempfile
import traceback
from pathlib import Path

tree, image, persistence, mode, out = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
sys.path[:0] = [str(tree / "src"), str(tree)]

from recoryn.storage import Library  # noqa: E402
from tests.unit.test_append_durability import block  # noqa: E402


def body(root: Path, observed: dict) -> dict:
    if mode == "negative":
        # A real loss: a writer that HAD journaled records loses its blocks.jsonl. The
        # tolerant oracle must refuse to treat it as a crash between creations.
        lost = next(w for w in observed["writers"] if w["records"] and (root / w["location"]).exists())
        (root / lost["location"] / "blocks.jsonl").unlink()
    expected = {t: [] for t in ("mic", "system")[: len({w["track"] for w in observed["writers"]})]}
    optional = set()
    skipped = []
    for info in observed["writers"]:
        path = root / info["location"]
        if not path.exists():
            continue
        pcm, journal, descriptor = (
            path / "audio.pcm",
            path / "blocks.jsonl",
            path / "descriptor.json",
        )
        if mode in ("tolerant", "negative") and not (pcm.exists() and journal.exists()):
            skipped.append({"location": info["location"], "pcm": pcm.exists(),
                            "journal": journal.exists(), "records": len(info["records"])})
            assert info["records"] == []  # nothing of it was journaled at the checkpoint
            continue
        pcm_limit, journal_limit = pcm.stat().st_size, journal.stat().st_size
        if persistence != "kill":
            for file, limit in ((pcm, info["pcm_sync"]), (journal, info["journal_sync"])):
                size = file.stat().st_size
                surviving = min(size, limit + int(persistence == "tear" and size > limit))
                with file.open("r+b") as stream:
                    stream.truncate(surviving)
            pcm_limit, journal_limit = pcm.stat().st_size, journal.stat().st_size
            if descriptor.exists() and not info["descriptor_sync"]:
                if persistence == "sync-prefix":
                    descriptor.unlink()
                else:
                    descriptor.write_bytes(b'{"schema_version":')
                    optional.add(info["track"])
        for sequence, journal_end, pcm_end in info["records"]:
            if journal_end <= journal_limit and pcm_end <= pcm_limit:
                expected[info["track"]].append(sequence)
    for values in expected.values():
        values.sort()
        assert values in ([0], [0, 1])
    originals = {
        p.relative_to(root): p.read_bytes()
        for p in root.rglob("*")
        if p.is_file() and p.name in {"audio.pcm", "blocks.jsonl", "descriptor.json"}
    }
    with Library(root) as library:
        library.recover_session("s")
        recovered = library.chunks("s")
        for track, sequences in expected.items():
            saved = sorted((c for c in recovered if c.track_id == track), key=lambda c: c.first_sequence)
            actual = b"".join((root / c.relative_path / "audio.pcm").read_bytes() for c in saved)
            wanted = b"".join(block(i, track=track).payload for i in sequences)
            allowed = {wanted, block(0, track=track).payload} if track in optional else {wanted}
            assert actual in allowed
            assert sum(c.frame_count for c in saved) * 2 == len(actual)
        assert all((root / p).read_bytes() == data for p, data in originals.items())
        first = [(c.chunk_id, c.sha256, c.frame_count) for c in recovered]
        library.recover_session("s")
        assert [(c.chunk_id, c.sha256, c.frame_count) for c in library.chunks("s")] == first
        assert all((root / p).read_bytes() == data for p, data in originals.items())
        health = library.capture_health("s")
        assert health["health_schema_version"] == 2 and health["has_unknown"] is True
    return {"expected": expected, "skipped": skipped, "recovered": len(first)}


observed = json.loads((image / "ready.json").read_text("utf-8"))
work = Path(tempfile.mkdtemp(prefix="r21-verify-"))
try:
    root = work / "copy"
    shutil.copytree(image / "library", root)
    try:
        result = {"outcome": "PASS", **body(root, observed)}
    except BaseException as error:  # noqa: BLE001 - the outcome is the observation
        result = {"outcome": type(error).__name__, "message": str(error)[:300],
                  "where": traceback.format_exc().strip().splitlines()[-3:]}
finally:
    shutil.rmtree(work, ignore_errors=True)
out.write_text(json.dumps(result, indent=1) + "\n", "utf-8")
print(json.dumps({"mode": mode, "persistence": persistence, "outcome": result["outcome"]}))
