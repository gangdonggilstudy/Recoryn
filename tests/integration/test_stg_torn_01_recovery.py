"""STG-TORN-01: a torn staging descriptor never discards the journal the recording synced.

Sealed case-space build/stg-torn-01/case-space.md (28 rows), addenda r1/r2 and the follow-up
build/stg-torn-01-fu/case-space-addendum-fu.md (40 rows: whole-detail literals and the A1
equivalence rows E). Expected contents are written by
hand from the block table (4 frames and 8 bytes per block, payload bytes([seq, 0]) * 4);
sha256 comes from hashlib over the payload bytes. The recovery id is never computed with the
product's _recovery_id: only its form, its difference from the original id and its stability
are asserted. The catalog is counted with raw SELECTs.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

import recoryn
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import _safe as safe_module
from recoryn.storage import library as library_module
from recoryn.storage._safe import canonical
from recoryn.storage.chunks import ChunkDescriptor

FMT = AudioFormat(48000, 1, "s16le")


def block(seq: int, session: str = "s1") -> PCMBlock:
    return PCMBlock(session, "mic", "e1", seq, FMT, 4, bytes([seq, 0]) * 4, 1000 + seq, 2000 + seq)


def expected(seqs: tuple[int, ...] = (1, 2, 3)) -> dict:
    """The hand table for the recovered chunk's content fields."""
    payload = b"".join(bytes([seq, 0]) * 4 for seq in seqs)
    return {
        "session_id": "s1",
        "track_id": "mic",
        "epoch_id": "e1",
        "format": {
            "schema_version": 1,
            "sample_rate": 48000,
            "channels": 1,
            "sample_type": "s16le",
        },
        "frame_count": 4 * len(seqs),
        "byte_count": 8 * len(seqs),
        "first_sequence": seqs[0],
        "last_sequence": seqs[-1],
        "block_count": len(seqs),
        "sha256": hashlib.sha256(payload).hexdigest(),
    }


KEYS = tuple(expected())


def unfinished(library: Library) -> None:
    """Session s1, INTERRUPTED, with one registered chunk c0 (block 0)."""
    library.create_session("s1")
    library.transition("s1", SessionState.RECORDING, 0)
    first = block(0)
    writer = ChunkWriter(library.root, first, "c0")
    writer.append(first)
    library.register_chunk(writer.seal())
    library.transition("s1", SessionState.INTERRUPTED, 1)


def staging(
    library: Library, seqs: tuple[int, ...] = (1, 2, 3), *, session: str = "s1", chunk: str = "c1"
) -> tuple[Path, ChunkWriter]:
    """A real writer's synced staging (PCM and journal), left as a crash leaves it."""
    writer = ChunkWriter(library.root, block(seqs[0], session), chunk)
    for seq in seqs:
        writer.append(block(seq, session))
    writer._sync()
    path = writer.staging_path
    writer.abort()
    assert sorted(item.name for item in path.iterdir()) == ["audio.pcm", "blocks.jsonl"]
    return path, writer


def intended(writer: ChunkWriter) -> bytes:
    """The v1 descriptor bytes the writer would have written (input construction only)."""
    want = expected()
    descriptor = ChunkDescriptor(
        want["session_id"],
        want["track_id"],
        want["epoch_id"],
        writer.chunk_id,
        FMT,
        want["frame_count"],
        want["byte_count"],
        writer.relative_path,
        want["sha256"],
        want["first_sequence"],
        want["last_sequence"],
        want["block_count"],
    )
    return canonical(descriptor.to_dict()) + b"\n"


def fingerprint(path: Path) -> dict[str, tuple[str, int]]:
    return {
        item.name: (hashlib.sha256(item.read_bytes()).hexdigest(), item.stat().st_mtime_ns)
        for item in sorted(path.iterdir())
    }


def catalog_rows(library: Library, session: str = "s1") -> int:
    with sqlite3.connect(library.db_path) as db:
        count = db.execute("SELECT COUNT(*) FROM chunks WHERE session_id=?", (session,)).fetchone()[
            0
        ]
    db.close()
    return count


def recovered(library: Library) -> list[dict]:
    return [d.to_dict() for d in library.chunks("s1") if d.chunk_id != "c0"]


def staging_detail(
    path: Path, status: str, chunk_id: str | None = None, frames: int = 0, tail: int = 0
) -> dict:
    """FU-2: the whole staging detail, by hand (six keys; SB-6: no new key)."""
    return {
        "kind": "staging",
        "source": path.name,
        "status": status,
        "chunk_id": chunk_id,
        "frames": frames,
        "tail_bytes": tail,
    }


def staging_details(result: dict) -> list[tuple[str, str]]:
    return [(d["kind"], d["status"]) for d in result["details"] if d["kind"] == "staging"]


def assert_recovered(
    result: dict,
    library: Library,
    before: dict,
    path: Path,
    seqs: tuple[int, ...] = (1, 2, 3),
    status: str = "RECOVERED",
    warnings: tuple[str, ...] = (),
    tail: int = 0,
) -> dict:
    # Addendum r2 (PB-STG-01, SB-6): a torn descriptor adds no warning or detail field; the
    # result is the descriptor-less one. Hand literals, never derived from the product.
    assert result["warnings"] == list(warnings)
    assert staging_details(result) == [("staging", status)]
    detail = [d for d in result["details"] if d["kind"] == "staging"][0]
    rows = recovered(library)
    assert len(rows) == 1 and catalog_rows(library) == 2
    got = rows[0]
    assert {key: got[key] for key in KEYS} == expected(seqs)
    assert re.fullmatch(r"recovered-[0-9a-f]{40}", got["chunk_id"])
    # FU-2 (STG O-1): the detail is exactly the descriptor-less one, key set included.
    assert detail == staging_detail(path, status, got["chunk_id"], 4 * len(seqs), tail)
    assert fingerprint(path) == before  # the staging original is read only
    return got


def assert_refused(result: dict, library: Library, before: dict, path: Path) -> None:
    assert result["warnings"] == ["INVALID_STAGING"]  # FU-3: exact, not a count
    assert staging_details(result) == [("staging", "INVALID")]
    assert [d for d in result["details"] if d["kind"] == "staging"] == [
        staging_detail(path, "INVALID")
    ]
    assert recovered(library) == [] and catalog_rows(library) == 1
    assert fingerprint(path) == before


def descriptor_bytes(case: str, writer: ChunkWriter) -> bytes | None:
    good = intended(writer)
    if case == "T2":
        return good[: len(good) // 2]
    if case == "P1":
        return good
    if case in ("P2", "P6"):
        value = json.loads(good)
        if case == "P2":
            value.update(frame_count=999, sha256="0" * 64)  # a lying v1 descriptor
        else:
            value["extra"] = 1
        return canonical(value) + b"\n"
    return DESCRIPTORS[case]


DESCRIPTORS: dict[str, bytes | None] = {
    "T1": b"",
    "T2": b"",  # computed: the first half of the intended bytes
    "T3": b"\x00" * 64,
    "T4": b"\xff\xfe{}",
    "T5": b'{"schema_version":1,"schema_version":1}',
    "T6": b"[]",
    "T7": b"{" + b" " * (64 * 1024 - 1) + b"}",  # MAX_JSON_BYTES + 1
    "P1": b"",  # computed: the intended v1 bytes
    "P2": b"",  # computed: v1 whose values differ from the journal
    "P3": b'{"schema_version":2}',
    "P4": b"{}",
    "P5a": b'{"schema_version":"1"}',
    "P5b": b'{"schema_version":true}',
    "P5c": b'{"schema_version":false}',
    "P6": b"",  # computed: v1 with an extra key
    "P7": b'{"schema_version":0}',
    "P8": b'{"schema_version":-1}',
    "A1": None,
}
REFUSED = {"P3"}  # an integer schema_version above the highest supported one


@pytest.mark.parametrize("case", list(DESCRIPTORS), ids=[f"STG-TORN-{c}" for c in DESCRIPTORS])
def test_staging_descriptor_verdict(tmp_path: Path, case: str) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, writer = staging(library)
        content = descriptor_bytes(case, writer)
        if content is not None:
            (path / "descriptor.json").write_bytes(content)
        before = fingerprint(path)
        result = library.recover_session("s1")
        if case in REFUSED:
            assert result["recovered"] == 0
            assert_refused(result, library, before, path)
        else:
            assert result["recovered"] == 1
            assert_recovered(result, library, before, path)


@pytest.mark.parametrize("case", ["I1", "I3"], ids=["STG-TORN-I1", "STG-TORN-I3"])
def test_descriptor_open_failure_stays_refused(tmp_path: Path, monkeypatch, case: str) -> None:
    """I1: a read OSError; I3 (addendum r1, SB-1): open_file's safety refusal (a change between
    the check and the open). Neither is a parse failure, so neither becomes a salvage."""
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, writer = staging(library)
        target = path / "descriptor.json"
        target.write_bytes(intended(writer))
        before = fingerprint(path)

        def failing(original):  # type: ignore[no-untyped-def]
            def open_file(file: Path, mode: str):  # type: ignore[no-untyped-def]
                same = os.path.normcase(os.fspath(file)) == os.path.normcase(os.fspath(target))
                if same and mode == "rb":
                    if case == "I1":
                        raise PermissionError(13, "descriptor locked", os.fspath(file))
                    raise ValidationError("File changed during open")
                return original(file, mode)

            return open_file

        monkeypatch.setattr(safe_module, "open_file", failing(safe_module.open_file))
        monkeypatch.setattr(library_module, "open_file", failing(library_module.open_file))
        result = library.recover_session("s1")
        monkeypatch.undo()
        assert result["recovered"] == 0
        assert_refused(result, library, before, path)


@pytest.mark.parametrize("case", ["I2"], ids=["STG-TORN-I2"])
def test_hard_linked_descriptor_refuses_the_whole_recovery(tmp_path: Path, case: str) -> None:
    """Addendum r1: the session inspection (check_path of every staging file) refuses a
    hard-linked descriptor before any staging verdict; unchanged by STG-TORN-01."""
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, writer = staging(library)
        outside = tmp_path / "outside-descriptor.json"
        outside.write_bytes(intended(writer))
        os.link(outside, path / "descriptor.json")
        assert (path / "descriptor.json").stat().st_nlink == 2
        before = fingerprint(path)
        with pytest.raises(StateConflict) as caught:
            library.recover_session("s1")
        assert caught.value.args == ("INSPECTION_UNSAFE",)
        assert recovered(library) == [] and catalog_rows(library) == 1
        assert fingerprint(path) == before


@pytest.mark.parametrize("case", ["F1"], ids=["STG-TORN-F1"])
def test_finalize_keeps_the_torn_chunk(tmp_path: Path, case: str) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, _ = staging(library)
        (path / "descriptor.json").write_bytes(b"")
        result = library.finalize_unfinished("s1")
        assert result["state"] == "FINALIZED" and result["chunk_count"] == 2
        # FU-3 (STG O-2): exact warnings and the whole staging detail of the recovery.
        assert result["recovery"]["warnings"] == []
        assert catalog_rows(library) == 2
        got = recovered(library)[0]
        assert {key: got[key] for key in KEYS} == expected()
        assert [d for d in result["recovery"]["details"] if d["kind"] == "staging"] == [
            staging_detail(path, "RECOVERED", got["chunk_id"], 12)
        ]


@pytest.mark.parametrize("case", ["F2"], ids=["STG-TORN-F2"])
def test_repeated_recovery_is_idempotent(tmp_path: Path, case: str) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, _ = staging(library)
        (path / "descriptor.json").write_bytes(b"")
        before = fingerprint(path)
        first = assert_recovered(library.recover_session("s1"), library, before, path)
        second = library.recover_session("s1")
        assert staging_details(second) == [("staging", "ALREADY_RECOVERED")]
        assert second["recovered"] == 0 and second["warnings"] == []
        assert catalog_rows(library) == 2
        assert recovered(library)[0]["chunk_id"] == first["chunk_id"]
        assert fingerprint(path) == before


@pytest.mark.parametrize("case", ["Z1"], ids=["STG-TORN-Z1"])
def test_finalized_session_classifies_the_torn_staging(tmp_path: Path, case: str) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        finalized = library.finalize_unfinished("s1")
        assert finalized["state"] == "FINALIZED" and finalized["chunk_count"] == 1
        path, _ = staging(library)
        (path / "descriptor.json").write_bytes(b"")
        before = fingerprint(path)
        result = library.recover_session("s1")
        # FU-3 (STG O-2): exact warnings and the whole classification detail.
        assert result["warnings"] == ["FINALIZED_STAGING"]
        assert staging_details(result) == [("staging", "CANDIDATE_NOT_ADOPTED")]
        assert [d for d in result["details"] if d["kind"] == "staging"] == [
            staging_detail(path, "CANDIDATE_NOT_ADOPTED", None, 12)
        ]
        assert catalog_rows(library) == 1 and fingerprint(path) == before


@pytest.mark.parametrize("case", ["J1"], ids=["STG-TORN-J1"])
def test_torn_descriptor_with_a_truncated_journal_adopts_the_prefix(
    tmp_path: Path, case: str
) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        path, _ = staging(library)
        journal = path / "blocks.jsonl"
        journal.write_bytes(journal.read_bytes()[:-5])  # the last record is cut
        (path / "descriptor.json").write_bytes(b"")
        before = fingerprint(path)
        result = library.recover_session("s1")
        assert "STAGING_TAIL_NOT_ADOPTED" in result["warnings"]
        assert_recovered(
            result,
            library,
            before,
            path,
            seqs=(1, 2),
            status="TAIL_NOT_ADOPTED",
            warnings=("STAGING_TAIL_NOT_ADOPTED",),
            tail=8,
        )
        detail = [d for d in result["details"] if d["kind"] == "staging"][0]
        assert (detail["frames"], detail["tail_bytes"]) == (8, 8)


@pytest.mark.parametrize("case", ["J2", "J3"], ids=["STG-TORN-J2", "STG-TORN-J3"])
def test_journal_refusals_stay_refusals(tmp_path: Path, case: str) -> None:
    with Library(tmp_path / "lib") as library:
        unfinished(library)
        if case == "J2":  # the first record belongs to another session
            library.create_session("s2")
            other, _ = staging(library, session="s2", chunk="c9")
            path = library.root / "sessions" / "s1" / "staging" / other.name
            path.parent.mkdir(parents=True, exist_ok=True)
            os.replace(other, path)
        else:  # no verified record at all (scan_prefix: "No verified prefix")
            path, _ = staging(library)
            journal = path / "blocks.jsonl"
            journal.write_bytes(b"\x00" * len(journal.read_bytes()))
        (path / "descriptor.json").write_bytes(b"")
        before = fingerprint(path)
        result = library.recover_session("s1")
        assert result["recovered"] == 0
        assert_refused(result, library, before, path)


E_CASES = ["T1", "T2", "T3", "T4", "T5", "T6", "T7", "P1", "P2", "F1", "Z1"]


@pytest.mark.parametrize("case", E_CASES, ids=[f"STG-TORN-E-{c}" for c in E_CASES])
def test_a_torn_descriptor_result_equals_the_descriptorless_one(tmp_path: Path, case: str) -> None:
    """FU-2/FU-3 (STG O-1): the same input in two sibling libraries, one with the torn (or
    parsed) descriptor and one without any (A1). SB-6: the results are equal, whole. The
    recovery id depends on the staging name and journal only, so it is equal too."""
    outcomes = {}
    for side in ("torn", "absent"):
        with Library(tmp_path / side) as library:
            unfinished(library)
            if case == "Z1":
                assert library.finalize_unfinished("s1")["state"] == "FINALIZED"
            path, writer = staging(library)
            if side == "torn":
                content = b"" if case in ("F1", "Z1") else descriptor_bytes(case, writer)
                assert content is not None
                (path / "descriptor.json").write_bytes(content)
            before = fingerprint(path)
            if case == "F1":
                result = library.finalize_unfinished("s1")
            else:
                result = library.recover_session("s1")
            catalog = [item.to_dict() for item in library.chunks("s1")]
            outcomes[side] = (result, catalog, fingerprint(path) == before)
    torn, absent = outcomes["torn"], outcomes["absent"]
    assert torn[2] and absent[2]  # each staging original is read only
    assert torn[0] == absent[0]
    assert torn[1] == absent[1]


CHILD = r"""
import os
import sys
from pathlib import Path

import recoryn
from recoryn.domain import AudioFormat, PCMBlock, SessionState
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import chunks

root, mode, intended, package = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4])
assert Path(recoryn.__file__).resolve().parent == package, recoryn.__file__
FMT = AudioFormat(48000, 1, "s16le")


def block(seq):
    return PCMBlock("s1", "mic", "e1", seq, FMT, 4, bytes([seq, 0]) * 4, 1000 + seq, 2000 + seq)


library = Library(root)
library.create_session("s1")
library.transition("s1", SessionState.RECORDING, 0)
first = ChunkWriter(library.root, block(0), "c0")
first.append(block(0))
library.register_chunk(first.seal())
writer = ChunkWriter(library.root, block(1), "c1")
for seq in (1, 2, 3):
    writer.append(block(seq))
original = chunks.write_all


def crash(stream, data):
    # open_file uses os.fdopen (stream.name is an fd): only a descriptor has both keys.
    if b'"relative_path"' in data and b'"sha256"' in data:
        intended.write_bytes(data)
        if mode == "half":
            original(stream, data[: len(data) // 2])
            stream.flush()
            os.fsync(stream.fileno())
        os._exit(17)
    return original(stream, data)


chunks.write_all = crash
writer.seal()
os._exit(0)
"""


@pytest.mark.parametrize("mode", ["empty", "half"], ids=["STG-TORN-K1", "STG-TORN-K2"])
def test_a_real_crash_inside_prepare_is_recovered(tmp_path: Path, mode: str) -> None:
    root, want_path = tmp_path / "lib", tmp_path / "intended.json"
    package = str(Path(recoryn.__file__).resolve().parent)
    proc = subprocess.run(
        [sys.executable, "-c", CHILD, str(root), mode, str(want_path), package],
        env=dict(os.environ),
        timeout=120,
    )
    assert proc.returncode == 17, "the child must die inside the descriptor write"
    want = json.loads(want_path.read_bytes())
    with Library(root) as library:
        (path,) = sorted((root / "sessions" / "s1" / "staging").iterdir())
        size = (path / "descriptor.json").stat().st_size
        assert size == (0 if mode == "empty" else len(want_path.read_bytes()) // 2)
        before = fingerprint(path)
        result = library.recover_session("s1")
        assert result["recovered"] == 1
        got = assert_recovered(result, library, before, path)
        assert {key: got[key] for key in KEYS} == {key: want[key] for key in KEYS}
        assert want["chunk_id"] == "c1" != got["chunk_id"]
