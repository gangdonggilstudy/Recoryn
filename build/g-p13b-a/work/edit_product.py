"""G-P13b-a product edits on the HEAD copies in candidate/ (exact-once, input hashes checked)."""

from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path

REPO = Path("D:/project/Recoryn")
CAND = REPO / "build/g-p13b-a/candidate"
BASE = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
IO = "src/recoryn/models/_artifact_io.py"
MODELS = "src/recoryn/ui/models.py"

IO_EDITS = [
    (
        "RESERVE_FRACTION = 10  # percent of the target volume\n",
        "RESERVE_FRACTION = 10  # percent of the target volume\n"
        "# An idle sealed copy is released when its volume falls this far below the reserve\n"
        "# (G-P13b-a hysteresis: a copy never frees itself right after it was made).\n"
        "RELEASE_MARGIN = 256 * 1024 * 1024\n",
    ),
    (
        '''def _reserve(target: Path, needed: int, io: ArtifactIo) -> None:
    """The copy needs the model size plus max(1 GiB, 10% of the volume) free (G13R-03)."""
    try:
        usage = io.disk_usage(target)
    except OSError:
        raise ArtifactError("RESOURCE_EXHAUSTED", "DISK_UNKNOWN") from None
    reserve = max(RESERVE_MINIMUM, usage.total * RESERVE_FRACTION // 100)
    if usage.free < needed + reserve:
        raise ArtifactError("RESOURCE_EXHAUSTED", "DISK_RESERVE")
''',
        '''def _reserve_bytes(total: int) -> int:
    """The recording reserve of a volume: max(1 GiB, 10% of it) (G13R-03, one formula)."""
    return max(RESERVE_MINIMUM, total * RESERVE_FRACTION // 100)


def _reserve(target: Path, needed: int, io: ArtifactIo) -> None:
    """The copy needs the model size plus max(1 GiB, 10% of the volume) free (G13R-03)."""
    try:
        usage = io.disk_usage(target)
    except OSError:
        raise ArtifactError("RESOURCE_EXHAUSTED", "DISK_UNKNOWN") from None
    if usage.free < needed + _reserve_bytes(usage.total):
        raise ArtifactError("RESOURCE_EXHAUSTED", "DISK_RESERVE")
''',
    ),
    (
        """    Every Job re-checks the original source first. The same confirmation then reuses
    its already sealed copy (guards held) instead of copying the model again; another
    confirmation of the same folder retires the idle older copy. A Job hands the copy
    back with ``release`` only after its child's exit ACK; nothing else ever closes a
    copy in use.
    \"\"\"""",
        """    Every Job re-checks the original source first. The same confirmation then reuses
    its already sealed copy (guards held) instead of copying the model again, but only
    while the copy still holds exactly its own names (G13R1-02); an idle copy that does
    not is retired and copied anew, one in use refuses this Job. Another confirmation of
    the same folder retires the idle older copy. A Job hands the copy back with
    ``release`` only after its child's exit ACK; nothing else ever closes a copy in use.
    \"\"\"""",
    ),
    (
        """            raise
        with _LOCK:
            if use.bundle.sealed and _BUNDLES.get(evidence.record_id) is use:
                use.users += 1
                return use.bundle
    bundle = freeze(evidence, data=data, parent=parent, io=io, cancel=cancel)
""",
        """            raise
        try:
            _exact_listing(use.bundle.directory, set(use.bundle.names), io)
            listed = True
        except ArtifactError:
            listed = False  # a foreign or missing name, or an unreadable listing
        retired = None
        with _LOCK:  # one section decides and takes the record off the table (R2-01)
            same = _BUNDLES.get(evidence.record_id) is use
            if listed:
                if use.bundle.sealed and same:
                    use.users += 1
                    return use.bundle
            elif use.users == 0 and same:
                del _BUNDLES[evidence.record_id]  # idle: retire it, copy anew below
                retired = use.bundle
            else:
                raise ArtifactError("MODEL_CHECKSUM_MISMATCH", "BUNDLE_CHANGED")  # in use
        if retired is not None:
            _close_now(retired)  # unlocked; a foreign name keeps it pending, never deleted
    bundle = freeze(evidence, data=data, parent=parent, io=io, cancel=cancel)
""",
    ),
    (
        '''def release_idle() -> int:''',
        '''def release_low_space() -> int:
    """Close every idle sealed copy whose volume falls below the recording reserve by more
    than RELEASE_MARGIN, or whose free space cannot be read (G13R1-01). Every volume is
    queried (unlocked) before any copy is closed, so all low copies go in one pass; a copy
    a Job took meanwhile is kept. Called on the UI tick; it never raises for disk queries.
    Returns how many copies it closed."""
    with _LOCK:
        idle = [
            (record, use)
            for record, use in _BUNDLES.items()
            if use.users == 0 and use.bundle.sealed
        ]
    low = []
    for record, use in idle:
        bundle = use.bundle
        try:
            usage = bundle._io.disk_usage(bundle.directory)
        except OSError:
            low.append((record, use))  # unknown free space: release (as DISK_UNKNOWN refuses)
            continue
        if usage.free < _reserve_bytes(usage.total) - RELEASE_MARGIN:
            low.append((record, use))
    chosen = []
    with _LOCK:
        for record, use in low:
            if use.users == 0 and _BUNDLES.get(record) is use:
                del _BUNDLES[record]
                chosen.append(use.bundle)
    for bundle in chosen:
        _close_now(bundle)
    return len(chosen)


def release_idle() -> int:''',
    ),
    ('''    "release",
    "release_idle",
''', '''    "release",
    "release_idle",
    "release_low_space",
'''),
]

MODELS_EDITS = [
    (
        '''    def refresh_cleanup(self) -> None:
        """Show copies whose cleanup failed ("임시 모델 사본 정리 대기"), G13R-07."""
        from recoryn.models._artifact_io import cleanup_pending

        count = cleanup_pending()''',
        '''    def refresh_cleanup(self) -> None:
        """Release idle copies on a short volume (G13R1-01), then show copies whose
        cleanup failed ("임시 모델 사본 정리 대기"), G13R-07."""
        from recoryn.models._artifact_io import cleanup_pending, release_low_space

        release_low_space()  # first, so its failed cleanups are counted below
        count = cleanup_pending()''',
    ),
]


def apply(rel: str, edits: list[tuple[str, str]]) -> str:
    head = subprocess.run(["git", "-C", str(REPO), "-c", "core.autocrlf=false", "show", f"{BASE}:{rel}"],
                          capture_output=True, check=True).stdout
    path = CAND / rel
    assert path.read_bytes() == head, f"{rel}: candidate must start as the HEAD bytes"
    text = head.decode("utf-8")
    for old, new in edits:
        assert text.count(old) == 1, (rel, old[:60], text.count(old))
        text = text.replace(old, new)
    data = text.encode("utf-8")
    compile(data, rel, "exec")
    path.write_bytes(data)
    return hashlib.sha256(data).hexdigest()


if __name__ == "__main__":
    print(IO, apply(IO, IO_EDITS)[:16])
    print(MODELS, apply(MODELS, MODELS_EDITS)[:16])
