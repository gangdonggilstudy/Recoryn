"""GF-10: the read-only media inventory (`recoryn --root R inventory [--verify]`).

Rows follow the sealed case space `docs/testing/gf10-inventory-cases.md` (45 rows) and its
implementation notes 1-2. Expected lines are hand literals; the database fact is also
compared with the a-2a `inspect_current` result of the same root. Every row asserts W:
the file set, bytes, sizes and mtimes under the root are unchanged (atime excluded).
No device, model or network.
"""

from __future__ import annotations

import builtins
import hashlib
import io
import json
import os
import re
import shutil
import socket
import sqlite3
import stat
import subprocess
import sys
import threading
import tracemalloc
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

import recoryn.app.inventory as inventory
from recoryn.app.maintenance import MaintenanceFacade
from recoryn.cli import main
from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict
from recoryn.jobs import JobStore
from recoryn.maintenance import DatasetLayout, MaintenanceError, RolePath
from recoryn.storage import ChunkWriter, Library, _safe
from tests import g09a_layouts as g09a

pytestmark = pytest.mark.integration

SRC = Path(__file__).resolve().parents[2] / "src"
MONO = AudioFormat(48000, 1)
STEREO = AudioFormat(48000, 2)
FRAMES = 480  # 10 ms at 48 kHz
# Hand literals (never imported from the product).
NOT_RESTORED = "CONSENT_AND_HISTORY_NOT_RESTORED"
READABLE = "DATABASE_READABLE_USE_LIST"
UNCONFIRMED = "DELETION_HISTORY_UNCONFIRMED"
UNAVAILABLE_DB = {"kind": "INDETERMINATE", "code": "SCHEMA_INSPECTION_UNAVAILABLE"}
RESUME_DB = {"kind": None, "code": "MAINTENANCE_RESUME_REQUIRED"}
STAGE_NAME = ".deletion-stage-0123456789abcdef0123456789abcdef.json"
ATOMIC_NAME = ".deletion-atomic-fedcba9876543210fedcba9876543210.json"
ROOT_MTIME = "<root mtime>"  # snapshot key of the root directory's own mtime (addendum 3)


# --- inputs -----------------------------------------------------------------------------------


def block(sid: str, track: str, seq: int, fmt: AudioFormat = MONO) -> PCMBlock:
    payload = bytes((seq * 7 + i) % 251 for i in range(FRAMES * fmt.frame_bytes))
    stamp = 1_000_000 + seq * 10_000_000
    return PCMBlock(
        sid,
        track,
        "e1",
        seq,
        fmt,
        FRAMES,
        payload,
        stamp,
        stamp,
        device_frame_position=seq * FRAMES,
    )


def sealed(
    root: Path,
    sid: str,
    track: str,
    chunk: str,
    sequences: tuple[int, ...],
    fmt: AudioFormat = MONO,
) -> Any:
    writer = ChunkWriter(root, block(sid, track, sequences[0], fmt), chunk_id=chunk)
    for seq in sequences:
        writer.append(block(sid, track, seq, fmt))
    return writer.seal()


def canon(value: object) -> bytes:
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hand_bundle(root: Path, sid: str, chunk: str, count: int, *, pad_last: int = 0) -> Path:
    """A bundle written by the test (mono 48 kHz, 480-frame blocks), as ChunkWriter lays out.

    pad_last adds a metadata field to the last record only: STRUCTURE reads it as a long
    valid line, full verification rejects it as non-canonical metadata.
    """
    path = root / "sessions" / sid / "tracks" / "mic" / "e1" / chunk
    path.mkdir(parents=True)
    audio = bytearray()
    lines = []
    for seq in range(count):
        item = block(sid, "mic", seq)
        metadata = item.to_metadata()
        if pad_last and seq == count - 1:
            metadata = {**metadata, "pad": "x" * pad_last}
        record: dict[str, Any] = {
            "schema_version": 1,
            "metadata": metadata,
            "offset": len(audio),
            "length": len(item.payload),
            "payload_sha256": sha(item.payload),
        }
        record["record_sha256"] = sha(canon(record))
        lines.append(canon(record) + b"\n")
        audio += item.payload
    (path / "audio.pcm").write_bytes(bytes(audio))
    (path / "blocks.jsonl").write_bytes(b"".join(lines))
    descriptor = {
        "schema_version": 1,
        "session_id": sid,
        "track_id": "mic",
        "epoch_id": "e1",
        "chunk_id": chunk,
        "format": MONO.to_dict(),
        "frame_count": FRAMES * count,
        "byte_count": len(audio),
        "relative_path": f"sessions/{sid}/tracks/mic/e1/{chunk}",
        "sha256": sha(bytes(audio)),
        "first_sequence": 0,
        "last_sequence": count - 1,
        "block_count": count,
    }
    (path / "descriptor.json").write_bytes(canon(descriptor))
    return path


@pytest.fixture(scope="module")
def templates(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Path]:
    """plain: sa (finalized, mic 2 bundles + system 1), sb and sc (interrupted, mic 1 each).
    pending: plain with an unfinished deletion of sb (DELETE_REQUESTED in the journal)."""
    base = tmp_path_factory.mktemp("gf10-templates")
    plain = base / "plain"
    with Library(plain) as library:
        for sid in ("sa", "sb", "sc"):
            library.create_session(sid)
            library.transition(sid, SessionState.RECORDING, 0)
        library.register_chunk(sealed(plain, "sa", "mic", "sam1", (0, 1, 2)))
        library.register_chunk(sealed(plain, "sa", "mic", "sam2", (3, 4)))
        library.register_chunk(sealed(plain, "sa", "system", "sas1", (0,), STEREO))
        library.register_chunk(sealed(plain, "sb", "mic", "sbm1", (0, 1, 2)))
        library.register_chunk(sealed(plain, "sc", "mic", "scm1", (0, 1, 2)))
        library.transition("sa", SessionState.FINALIZING, 1)
        library.finalize_session("sa")
        for sid in ("sb", "sc"):
            library.transition(sid, SessionState.INTERRUPTED, 1)
    pending = base / "pending"
    shutil.copytree(plain, pending)
    with Library(pending) as library:
        with JobStore(library.db_path) as jobs:
            jobs.create("gf10-unbound", "legacy-input")  # unbound work keeps the media
        assert library.delete_session("sb")["reason"] == "ACTIVE_READER_OR_WRITER"
    for root in (plain, pending):
        names = {path.name for path in root.iterdir()}
        assert not {"library.sqlite-wal", "library.sqlite-shm"} & names
    return {"plain": plain, "pending": pending}


def clone(templates: dict[str, Path], name: str, target: Path) -> Path:
    shutil.copytree(templates[name], target)
    return target


def put_database(root: Path, kind: str, work: Path) -> None:
    db = root / "library.sqlite"
    if kind == "library":
        return
    if kind == "missing":
        db.unlink()
    elif kind == "garbage":
        db.write_bytes(b"recoryn gf10: not a database\n" * 64)
    elif kind == "truncated":
        data = db.read_bytes()
        db.write_bytes(data[: len(data) // 3])
    else:
        source = work / f"db-{kind}"
        g09a.build_legacy(source, "L")
        {"current2": g09a.to_current2, "partial": g09a.to_partial, "future3": g09a.to_future3}[
            kind
        ](source, "L")
        shutil.copyfile(source / "library.sqlite", db)


# --- oracles ----------------------------------------------------------------------------------


def snapshot(root: Path) -> Any:
    """Names, sizes, mtimes and bytes under root; reparse points are recorded, never followed."""
    if not os.path.lexists(root):
        return "ABSENT"
    info = os.lstat(root)
    if not stat.S_ISDIR(info.st_mode):
        return ("FILE", info.st_size, info.st_mtime_ns, sha(root.read_bytes()))
    # Addendum 3 I-11: the root's own mtime moves when an entry is created and removed again
    # directly below it (an SQLite -wal/-shm/-journal), which the entries alone cannot show.
    found: dict[str, Any] = {ROOT_MTIME: info.st_mtime_ns}

    def walk(path: Path, prefix: str) -> None:
        with os.scandir(path) as listing:
            entries = sorted(listing, key=lambda item: item.name)
        for entry in entries:
            # os.lstat, not DirEntry.stat(): on Windows the listing's copy of a directory's
            # mtime is NTFS duplicated index data, refreshed lazily, so it can lag the record.
            state = os.lstat(entry.path)
            name = prefix + entry.name
            reparse = stat.S_ISLNK(state.st_mode) or getattr(state, "st_file_attributes", 0) & 0x400
            if stat.S_ISDIR(state.st_mode) and not reparse:
                found[name + "/"] = state.st_mtime_ns
                walk(Path(entry.path), name + "/")
            elif stat.S_ISREG(state.st_mode) and not reparse:
                found[name] = (state.st_size, state.st_mtime_ns, sha(Path(entry.path).read_bytes()))
            else:
                found[name + "@"] = state.st_mtime_ns

    walk(root, "")
    return found


def under(root: Path, path: str) -> bool:
    """Whether path (as the spy saw it) is the root or lies below it."""
    folder = os.path.normcase(os.path.abspath(root))
    target = os.path.normcase(os.path.abspath(path))
    return target == folder or target.startswith(folder + os.sep)


def c0(root: Path) -> dict[str, str | None]:
    """The a-2a inspection of the same root (reuse check; a-2a tests own its independence)."""
    layout = DatasetLayout(root, (RolePath("library", root / "library.sqlite"),))
    try:
        fact = MaintenanceFacade().inspect_current(layout).schemas[0][1]
    except MaintenanceError as error:
        return {"kind": None, "code": error.code}
    return {"kind": fact.kind.value, "code": fact.reason.value}


def run(
    capsys: pytest.CaptureFixture[str],
    root: Path,
    *extra: str,
    w: bool = True,
    spy: list[tuple[str, str]] | None = None,
) -> tuple[int, list[Any]]:
    """main() in process; spy (if given) records only the command, never the snapshots."""
    before = snapshot(root) if w else None
    capsys.readouterr()
    if spy is None:
        code = main(["--root", str(root), "inventory", *extra])
    else:
        with spied() as seen:
            code = main(["--root", str(root), "inventory", *extra])
        spy.extend(seen)
    out = capsys.readouterr().out
    if w:
        assert snapshot(root) == before  # W
    return code, [json.loads(text) for text in out.splitlines()]


def first(
    database: dict[str, str | None],
    history: str,
    notes: list[str],
    verification: str = "STRUCTURE",
) -> dict[str, Any]:
    return {
        "inventory": 1,
        "verification": verification,
        "database": database,
        "deletion_history": history,
        "consent": "NOT_RESTORED",
        "notes": notes,
    }


def track(ok: int, frames: int, seconds: float, *, bad: int = 0) -> dict[str, Any]:
    return {"epochs": 1, "bundles_ok": ok, "bundles_bad": bad, "frames": frames, "seconds": seconds}


def line(sid: str, tracks: Any, **fields: Any) -> dict[str, Any]:
    value = {
        "session_id": sid,
        "deletion_requested": False,
        "tracks": tracks,
        "staging_entries": 0,
        "quarantine_entries": 0,
        "manifest": "MISSING",
        "manifest_generation": None,
        "inspection_error": None,
    }
    value.update(fields)
    return value


def plain_lines(root: Path, requested: Any = False) -> list[dict[str, Any]]:
    """Hand lines of the plain template: 480-frame blocks at 48 kHz (10 ms each)."""
    manifest = json.loads((root / "sessions" / "sa" / "manifest.json").read_bytes())
    flag = (
        (lambda sid: requested)
        if not isinstance(requested, set)
        else (lambda sid: sid in requested)
    )
    return [
        line(
            "sa",
            {"mic": track(2, 2400, 0.05), "system": track(1, 480, 0.01)},
            deletion_requested=flag("sa"),
            manifest="VALID",
            manifest_generation=manifest["generation"],
        ),
        line("sb", {"mic": track(1, 1440, 0.03)}, deletion_requested=flag("sb")),
        line("sc", {"mic": track(1, 1440, 0.03)}, deletion_requested=flag("sc")),
    ]


def done(count: int) -> dict[str, Any]:
    return {"sessions": count, "complete": True}


@contextmanager
def spied() -> Iterator[list[tuple[str, str]]]:
    """Every os.open / open / sqlite3.connect / os.scandir path while active."""
    seen: list[tuple[str, str]] = []
    real_os_open, real_io_open = os.open, io.open
    real_connect, real_scandir = sqlite3.connect, os.scandir

    def os_open(path: Any, *args: Any, **kwargs: Any) -> int:
        seen.append(("os.open", os.fspath(path)))
        return real_os_open(path, *args, **kwargs)

    def io_open(file: Any, *args: Any, **kwargs: Any) -> Any:
        if isinstance(file, (str, bytes, os.PathLike)):
            seen.append(("open", os.fsdecode(os.fspath(file))))
        return real_io_open(file, *args, **kwargs)

    def connect(database: Any, *args: Any, **kwargs: Any) -> Any:
        seen.append(("connect", os.fsdecode(os.fspath(database))))
        return real_connect(database, *args, **kwargs)

    def scandir(path: Any = ".", *args: Any) -> Any:
        seen.append(("scandir", os.fsdecode(os.fspath(path))))
        return real_scandir(path, *args)

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(os, "open", os_open)
        patch.setattr(io, "open", io_open)
        patch.setattr(builtins, "open", io_open)
        patch.setattr(sqlite3, "connect", connect)
        patch.setattr(os, "scandir", scandir)
        yield seen


class Counting:
    """A read-counting stand-in for the stream `_safe.open_file` returns."""

    def __init__(self, stream: Any, tally: list[int]) -> None:
        self._stream, self._tally = stream, tally

    def _count(self, data: Any) -> Any:
        self._tally[0] += len(data or b"")
        return data

    def read(self, size: int = -1) -> Any:
        return self._count(self._stream.read(size))

    def readall(self) -> Any:
        return self._count(self._stream.readall())

    def readline(self, size: int = -1) -> Any:
        return self._count(self._stream.readline(size))

    def readinto(self, buffer: Any) -> Any:
        count = self._stream.readinto(buffer)
        self._tally[0] += count or 0
        return count

    def __iter__(self) -> Iterator[bytes]:
        while chunk := self.readline():
            yield chunk

    def __getattr__(self, name: str) -> Any:
        return getattr(self._stream, name)

    def __enter__(self) -> Counting:
        return self

    def __exit__(self, *exc: object) -> None:
        self._stream.close()


def journal_reads(monkeypatch: pytest.MonkeyPatch) -> dict[str, list[list[int]]]:
    """Bytes read per blocks.jsonl open through `_safe.open_file`, keyed by bundle name."""
    reads: dict[str, list[list[int]]] = {}
    real = _safe.open_file

    def counting(path: Path, mode: str) -> Any:
        stream = real(path, mode)
        if path.name != "blocks.jsonl":
            return stream
        tally = [0]
        reads.setdefault(path.parent.name, []).append(tally)
        return Counting(stream, tally)

    monkeypatch.setattr(_safe, "open_file", counting)
    return reads


def total(reads: dict[str, list[list[int]]], bundle: str) -> list[int]:
    return [tally[0] for tally in reads.get(bundle, [])]


def wrap_sessions(monkeypatch: pytest.MonkeyPatch, after: Callable[[str], None]) -> None:
    real = inventory._session_line

    def wrapped(*args: Any) -> Any:
        result = real(*args)
        after(args[1])
        return result

    monkeypatch.setattr(inventory, "_session_line", wrapped)


def junction(target: Path, link: Path) -> None:
    if sys.platform == "win32":
        import _winapi

        _winapi.CreateJunction(str(target), str(link))
    else:
        os.symlink(target, link, target_is_directory=True)


# --- A: database state ------------------------------------------------------------------------

A_CASES = [
    ("library", {"kind": "KNOWN_LEGACY", "code": "MIGRATION_REQUIRED"}, [NOT_RESTORED, READABLE]),
    ("current2", {"kind": "CURRENT", "code": "NONE"}, [NOT_RESTORED, READABLE]),
    ("missing", UNAVAILABLE_DB, [NOT_RESTORED]),
    ("garbage", UNAVAILABLE_DB, [NOT_RESTORED]),
    ("truncated", UNAVAILABLE_DB, [NOT_RESTORED]),
    ("partial", {"kind": "INVALID", "code": "SCHEMA_COMPONENT_MISMATCH"}, [NOT_RESTORED]),
    ("future3", {"kind": "UNSUPPORTED", "code": "UNSUPPORTED_SCHEMA"}, [NOT_RESTORED]),
]
A_IDS = ["GF10-A1", "GF10-A1b", "GF10-A2", "GF10-A3", "GF10-A4", "GF10-A5", "GF10-A6"]


@pytest.mark.parametrize(("kind", "database", "notes"), A_CASES, ids=A_IDS)
def test_a_database_fact_is_the_c0_inspection_and_lines_match_the_hand_tree(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    kind: str,
    database: dict[str, str | None],
    notes: list[str],
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    (root / ".writer.lock").unlink()  # D: no lock file
    put_database(root, kind, tmp_path)
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, root, spy=seen)
    assert code == 0
    assert lines == [first(database, "VALID", notes), *plain_lines(root), done(3)]
    # Addendum 3 I-12: SQLite never opens a path under the root. The a-2a C0 copy in TEMP is
    # the positive control (the spy does see connect) whenever the DB file exists.
    connects = [path for name, path in seen if name == "connect"]
    assert [path for path in connects if under(root, path)] == []
    if kind == "missing":
        assert connects == []
    else:
        assert [path for path in connects if not under(root, path)] != []
    assert c0(root) == database


# --- B: deletion history ----------------------------------------------------------------------


def _staged(root: Path) -> None:
    (root / STAGE_NAME).write_bytes(b"{}")


def _quarantined(root: Path) -> None:
    (root / "deletion-journal" / "sb.json").write_bytes(b"{")


def _missing(root: Path) -> None:
    shutil.rmtree(root / "deletion-journal")


B_CASES = [
    ("pending", None, "VALID", UNAVAILABLE_DB, {"sb"}, [NOT_RESTORED]),
    ("plain", None, "VALID", UNAVAILABLE_DB, False, [NOT_RESTORED]),
    ("plain", _staged, "STAGED", RESUME_DB, None, [NOT_RESTORED, UNCONFIRMED]),
    ("plain", _quarantined, "QUARANTINED", RESUME_DB, None, [NOT_RESTORED, UNCONFIRMED]),
    ("plain", _missing, "MISSING", UNAVAILABLE_DB, None, [NOT_RESTORED, UNCONFIRMED]),
]


@pytest.mark.parametrize(
    ("template", "change", "history", "database", "requested", "notes"),
    B_CASES,
    ids=["GF10-B1", "GF10-B2", "GF10-B3", "GF10-B4", "GF10-B5"],
)
def test_b_deletion_requested_follows_a_valid_history_only(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    template: str,
    change: Callable[[Path], None] | None,
    history: str,
    database: dict[str, str | None],
    requested: Any,
    notes: list[str],
) -> None:
    root = clone(templates, template, tmp_path / "lib")
    put_database(root, "garbage", tmp_path)
    if change is not None:
        change(root)
    code, lines = run(capsys, root)
    assert code == 0
    assert lines == [first(database, history, notes), *plain_lines(root, requested), done(3)]
    assert c0(root) == database


# --- C: media tree ----------------------------------------------------------------------------


def test_c1_empty_root(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tmp_path / "lib"
    root.mkdir()
    code, lines = run(capsys, root)
    assert code == 0
    assert lines == [first(UNAVAILABLE_DB, "MISSING", [NOT_RESTORED, UNCONFIRMED]), done(0)]
    assert list(root.iterdir()) == []


def test_c2_normal_bundles_at_both_levels(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    database = {"kind": "KNOWN_LEGACY", "code": "MIGRATION_REQUIRED"}
    for extra, level in (((), "STRUCTURE"), (("--verify",), "FULL")):
        code, lines = run(capsys, root, *extra)
        assert code == 0
        assert lines == [
            first(database, "VALID", [NOT_RESTORED, READABLE], level),
            *plain_lines(root),
            done(3),
        ]


def test_c3_structure_failure_is_bad_at_both_levels(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    audio = root / "sessions/sb/tracks/mic/e1/sbm1/audio.pcm"
    audio.write_bytes(audio.read_bytes()[:-960])  # one block short: size != byte_count
    expected = plain_lines(root)
    expected[1]["tracks"] = {"mic": track(0, 0, 0.0, bad=1)}
    for extra in ((), ("--verify",)):
        code, lines = run(capsys, root, *extra)
        assert code == 0
        assert lines[1:] == [*expected, done(3)]


def test_c4_staging_only_session(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    staging = root / "sessions" / "sd" / "staging"
    (staging / "sdm9").mkdir(parents=True)
    (staging / "sdm9" / "audio.pcm").write_bytes(b"\0" * 960)
    (staging / "sdm9" / "blocks.jsonl").write_bytes(b'{"torn"')
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[1:] == [*plain_lines(root), line("sd", {}, staging_entries=1), done(4)]


def test_c5_damaged_manifest_stays_in_place(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    manifest = root / "sessions" / "sa" / "manifest.json"
    manifest.write_bytes(b'{"schema_version": 1, "broken')
    code, lines = run(capsys, root)  # W: same place, same bytes, no quarantine/ made
    assert code == 0
    assert lines[1]["manifest"] == "INVALID"
    assert lines[1]["manifest_generation"] is None
    assert lines[1]["quarantine_entries"] == 0
    assert manifest.read_bytes() == b'{"schema_version": 1, "broken'
    assert not (root / "sessions" / "sa" / "quarantine").exists()


def test_c6_unsafe_path_is_not_followed(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    outside = tmp_path / "outside-mic"
    mic = root / "sessions" / "sb" / "tracks" / "mic"
    shutil.move(mic, outside)
    junction(outside, mic)
    outside_before = snapshot(outside)
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, root, spy=seen)
    assert code == 0
    assert lines[2] == line(
        "sb",
        None,
        staging_entries=None,
        quarantine_entries=None,
        manifest=None,
        inspection_error="INSPECTION_UNSAFE",
    )
    assert lines[1] == plain_lines_for(root, "sa")
    marker = os.path.normcase(str(outside))
    link = os.path.normcase(str(mic))
    followed = [path for _, path in seen if os.path.normcase(path).startswith((marker, link))]
    assert followed == []
    assert snapshot(outside) == outside_before


def plain_lines_for(root: Path, sid: str) -> dict[str, Any]:
    return {item["session_id"]: item for item in plain_lines(root)}[sid]


def _work_files(root: Path) -> None:
    sa = root / "sessions" / "sa"
    for folder in ("recovery-work", "derived"):
        (sa / folder / "inner").mkdir(parents=True)
        (sa / folder / "inner" / "x.bin").write_bytes(b"work")
    (root / "sessions" / "README.txt").write_bytes(b"not a session")
    (root / "sessions" / "not a session").mkdir()
    (sa / "tracks" / "mic" / "notes.txt").write_bytes(b"unknown")
    (sa / "tracks" / "mic" / "e1" / "tmp.bin").write_bytes(b"unknown")
    (sa / "tracks" / "mic" / ".hidden-epoch").mkdir()
    (root / "unknown.dat").write_bytes(b"unknown")


def test_c7_work_folders_and_unknown_files_are_not_counted(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    _work_files(root)
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[1:] == [*plain_lines(root), done(3)]
    # The root's stage/atomic files are the a-2a staged rule: the first line says STAGED
    # (impl note 1, I-3); the session counts stay the same.
    (root / STAGE_NAME).write_bytes(b"{}")
    (root / ATOMIC_NAME).write_bytes(b"{}")
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[0]["deletion_history"] == "STAGED"
    assert lines[1:] == [*plain_lines(root, None), done(3)]


@pytest.fixture(scope="module")
def large_trees(tmp_path_factory: pytest.TempPathFactory) -> dict[int, Path]:
    base = tmp_path_factory.mktemp("gf10-large")
    trees = {}
    for count in (300, 3000):
        root = base / f"s{count}"
        for index in range(count):
            for name in ("mic", "system"):
                (root / "sessions" / f"session-{index:05d}" / "tracks" / name / "e1").mkdir(
                    parents=True
                )
        trees[count] = root
    return trees


def test_c8_large_s_streams_with_memory_for_names_only(large_trees: dict[int, Path]) -> None:
    def peak(root: Path) -> tuple[int, int, int]:
        lines = [0]

        def emit(value: dict[str, Any]) -> None:
            lines[0] += 1  # a sink that keeps nothing

        tracemalloc.start()
        try:
            tracemalloc.reset_peak()
            code = inventory.run_inventory(root, verify=False, emit=emit)
            return code, lines[0], tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()

    inventory.run_inventory(large_trees[300], verify=False, emit=lambda value: None)  # warm-up
    before = snapshot(large_trees[3000])
    small, large = peak(large_trees[300]), peak(large_trees[3000])
    assert snapshot(large_trees[3000]) == before  # W
    assert (small[0], small[1]) == (0, 302)
    assert (large[0], large[1]) == (0, 3002)
    # Names only: about 60 B per session. Holding the session lines costs about 940 B each.
    assert large[2] - small[2] <= 2700 * 512


# --- S3-1: branch and root --------------------------------------------------------------------


def test_s1_missing_root_is_not_created(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tmp_path / "absent" / "lib"
    code, lines = run(capsys, root)
    assert (code, lines) == (1, [{"error": "LIBRARY_ROOT_MISSING"}])
    assert not (tmp_path / "absent").exists()


def test_s2_root_that_is_a_file(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    root = tmp_path / "lib"
    root.write_bytes(b"a file, not a library")
    code, lines = run(capsys, root)
    assert (code, lines) == (1, [{"error": "LIBRARY_ROOT_MISSING"}])
    assert root.read_bytes() == b"a file, not a library"


def test_s4_unc_and_junction_roots_are_unsafe(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """Addendum 3 I-13 S4: (a) a UNC root is refused from the string alone (no file system
    access, so W does not apply); (b) a junction root is refused, never followed."""
    unc = r"\\server\share\lib"
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, Path(unc), w=False, spy=seen)
    assert (code, lines) == (1, [{"error": "LIBRARY_ROOT_UNSAFE"}])
    assert [path for _, path in seen if "server" in path.casefold()] == []
    target = clone(templates, "plain", tmp_path / "real")
    link = tmp_path / "lib"
    junction(target, link)
    before = snapshot(target)
    seen.clear()
    code, lines = run(capsys, link, w=False, spy=seen)
    assert (code, lines) == (1, [{"error": "LIBRARY_ROOT_UNSAFE"}])
    assert snapshot(target) == before  # W on the junction's target
    state = os.lstat(link)
    assert stat.S_ISLNK(state.st_mode) or getattr(state, "st_file_attributes", 0) & 0x400
    followed = [path for kind, path in seen if kind != "connect" and under(link, path)]
    followed += [path for kind, path in seen if under(target, path)]
    assert followed == []


def test_s3_damaged_database_never_constructs_a_library(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    put_database(root, "garbage", tmp_path)
    calls = []
    real = Library.__init__

    def counted(self: Library, *args: Any, **kwargs: Any) -> None:
        calls.append(args)
        real(self, *args, **kwargs)

    monkeypatch.setattr(Library, "__init__", counted)
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[-1] == done(3)
    assert calls == []


# --- S3-2: verification level and lock --------------------------------------------------------


def _forge(root: Path) -> None:
    audio = root / "sessions/sc/tracks/mic/e1/scm1/audio.pcm"
    data = bytearray(audio.read_bytes())
    data[500] ^= 0xFF  # same size, different content
    audio.write_bytes(bytes(data))


def test_v1_content_forgery_passes_structure(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    _forge(root)
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[0]["verification"] == "STRUCTURE"
    assert lines[3] == plain_lines_for(root, "sc")  # counted ok: the known limit


def test_v2_content_forgery_fails_full(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    _forge(root)
    code, lines = run(capsys, root, "--verify")
    assert code == 0
    assert lines[0]["verification"] == "FULL"
    assert lines[3]["tracks"] == {"mic": track(0, 0, 0.0, bad=1)}


def test_v3_structure_never_opens_audio(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    seen: list[tuple[str, str]] = []
    code, _ = run(capsys, root, spy=seen)
    assert code == 0
    assert [
        path for kind, path in seen if kind != "scandir" and Path(path).name == "audio.pcm"
    ] == []
    seen.clear()
    code, _ = run(capsys, root, "--verify", spy=seen)  # the spy does see a full verification
    assert code == 0
    assert len([path for kind, path in seen if Path(path).name == "audio.pcm"]) >= 5


def test_v4_structure_reads_at_most_4_kib_of_a_1000_block_journal(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "lib"
    hand_bundle(root, "sv", "svm1", 1000)
    expected = line("sv", {"mic": track(1, 480_000, 10.0)}, deletion_requested=None)
    reads = journal_reads(monkeypatch)
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, root, spy=seen)
    assert code == 0
    assert lines[1] == expected
    read = total(reads, "svm1")
    assert len(read) == 1 and 0 < read[0] <= 4096
    # The only journal open is the counted `_safe.open_file` one (no other route).
    assert [kind for kind, path in seen if Path(path).name == "blocks.jsonl"] == ["os.open"]
    monkeypatch.undo()
    code, lines = run(capsys, root, "--verify")  # the hand bundle is a valid bundle
    assert (code, lines[1]) == (0, expected)


def test_v5_tail_widens_once_for_a_long_last_line(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "lib"
    hand_bundle(root, "sw1", "sw1m1", 5, pad_last=10 * 1024)  # last line about 10.6 KiB
    hand_bundle(root, "sw2", "sw2m1", 5, pad_last=70 * 1024)  # last line over 64 KiB
    reads = journal_reads(monkeypatch)
    code, lines = run(capsys, root)
    assert code == 0
    assert lines[1] == line("sw1", {"mic": track(1, 2400, 0.05)}, deletion_requested=None)
    assert lines[2] == line("sw2", {"mic": track(0, 0, 0.0, bad=1)}, deletion_requested=None)
    long_line, over = total(reads, "sw1m1"), total(reads, "sw2m1")
    assert len(long_line) == 1 and 4096 < long_line[0] <= 64 * 1024 + 1
    assert len(over) == 1 and over[0] <= 64 * 1024 + 1


def test_v6_missing_middle_line_is_the_known_structure_limit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = tmp_path / "lib"
    path = hand_bundle(root, "sm", "smm1", 5)
    journal = path / "blocks.jsonl"
    lines = journal.read_bytes().splitlines(keepends=True)
    journal.write_bytes(b"".join(lines[:2] + lines[3:]))
    code, out = run(capsys, root)
    assert (code, out[1]["tracks"]) == (0, {"mic": track(1, 2400, 0.05)})
    code, out = run(capsys, root, "--verify")
    assert (code, out[1]["tracks"]) == (0, {"mic": track(0, 0, 0.0, bad=1)})


def _torn(journal: Path) -> None:
    journal.write_bytes(journal.read_bytes()[:-1])


def _offset(journal: Path) -> None:
    lines = journal.read_bytes().splitlines(keepends=True)
    record = json.loads(lines[-1])
    record["offset"] += 1
    del record["record_sha256"]
    record["record_sha256"] = sha(canon(record))
    journal.write_bytes(b"".join(lines[:-1]) + canon(record) + b"\n")


@pytest.mark.parametrize("damage", [_torn, _offset], ids=["GF10-V7-torn", "GF10-V7-offset"])
def test_v7_bad_last_record_is_bad_at_both_levels(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], damage: Callable[[Path], None]
) -> None:
    root = tmp_path / "lib"
    damage(hand_bundle(root, "st", "stm1", 5) / "blocks.jsonl")
    for extra in ((), ("--verify",)):
        code, out = run(capsys, root, *extra)
        assert (code, out[1]["tracks"]) == (0, {"mic": track(0, 0, 0.0, bad=1)})


def test_v8_lock_is_held_for_the_whole_run(
    templates: dict[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    held, release = threading.Event(), threading.Event()

    def after(session_id: str) -> None:
        if session_id == "sa":
            held.set()
            assert release.wait(60)

    wrap_sessions(monkeypatch, after)
    lines: list[Any] = []
    result: dict[str, int] = {}
    before = snapshot(root)
    worker = threading.Thread(
        target=lambda: result.setdefault(
            "code", inventory.run_inventory(root, verify=False, emit=lines.append)
        )
    )
    worker.start()
    try:
        assert held.wait(60)
        with pytest.raises(StateConflict, match="^Library already locked or lock unavailable$"):
            Library(root)
    finally:
        release.set()
        worker.join(60)
    assert result == {"code": 0} and lines[-1] == done(3)
    assert snapshot(root) == before  # W (the refused open wrote nothing either)
    Library(root).close()  # released at the end of the run


def test_v9_lock_file_created_during_an_unlocked_run(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    (root / ".writer.lock").unlink()

    def after(session_id: str) -> None:
        if session_id == "sa":
            (root / ".writer.lock").write_bytes(b"\0")  # a writer opened the library

    wrap_sessions(monkeypatch, after)
    before = snapshot(root)
    code, lines = run(capsys, root, w=False)
    after_run = snapshot(root)
    del after_run[".writer.lock"]
    # The writer's lock file also moves the root's own mtime (addendum 3 I-11): not compared.
    del after_run[ROOT_MTIME], before[ROOT_MTIME]
    assert after_run == before  # W apart from the writer's lock file
    assert code == 1
    assert lines[1:] == [
        *plain_lines(root),
        {"sessions": 3, "complete": False, "error": "LIBRARY_CHANGED"},
    ]


# --- quarantine, D lock, R, N -----------------------------------------------------------------


def test_q1_quarantine_entries_are_counted_not_read(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    quarantine = root / "sessions" / "sb" / "quarantine"
    (quarantine / "olddir").mkdir(parents=True)
    (quarantine / "olddir" / "inner.bin").write_bytes(b"x")
    (quarantine / "manifest-0123.json").write_bytes(b"{bad")
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, root, spy=seen)
    assert code == 0
    assert lines[2] == {**plain_lines_for(root, "sb"), "quarantine_entries": 2}
    inside = os.path.normcase(str(quarantine)) + os.sep
    assert [item for item in seen if os.path.normcase(item[1]).startswith(inside)] == []
    assert ("scandir", str(quarantine)) in seen


HOLDER = (
    "import sys\n"
    "from recoryn.storage import Library\n"
    "with Library(sys.argv[1]):\n"
    "    print('ready', flush=True)\n"
    "    sys.stdin.read()\n"
)


def names_below(root: Path) -> set[str]:
    return {
        os.path.relpath(os.path.join(folder, name), root)
        for folder, dirs, files in os.walk(root)
        for name in dirs + files
    }


def test_d1_lock_held_by_another_process(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    env = {**os.environ, "PYTHONPATH": str(SRC), "PYTHONDONTWRITEBYTECODE": "1"}
    holder = subprocess.Popen(
        [sys.executable, "-c", HOLDER, str(root)],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env=env,
    )
    try:
        assert holder.stdout is not None and holder.stdout.readline().strip() == "ready"
        # The holder's byte lock refuses reads (Windows), so W here is names + lock stat.
        lock = os.lstat(root / ".writer.lock")
        names = names_below(root)
        code, lines = run(capsys, root, w=False)
        assert (code, lines) == (1, [{"error": "LIBRARY_BUSY"}])
        after = os.lstat(root / ".writer.lock")
        assert names_below(root) == names
        assert (after.st_size, after.st_mtime_ns) == (lock.st_size, lock.st_mtime_ns)
    finally:
        assert holder.stdin is not None
        holder.stdin.close()
        holder.wait(60)
        assert holder.stdout is not None
        holder.stdout.close()


def test_d2_no_lock_file_is_never_created(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    (root / ".writer.lock").unlink()
    code, lines = run(capsys, root)
    assert (code, lines[-1]) == (0, done(3))
    assert not os.path.lexists(root / ".writer.lock")


def test_d3_empty_lock_file_stays_empty(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    (root / ".writer.lock").write_bytes(b"")
    code, lines = run(capsys, root)
    assert (code, lines[-1]) == (0, done(3))
    assert (root / ".writer.lock").read_bytes() == b""


def test_r1_consent_is_not_restored_and_security_db_is_never_read(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    (root / "security.sqlite").write_bytes(b"gf10 canary: never read")
    seen: list[tuple[str, str]] = []
    code, lines = run(capsys, root, spy=seen)
    assert code == 0
    assert lines[0]["consent"] == "NOT_RESTORED"
    assert [item for item in seen if Path(item[1]).name.startswith("security.sqlite")] == []


def test_r2_notes_are_the_closed_codes(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cases = (
        ("library", None, [NOT_RESTORED, READABLE]),
        ("garbage", None, [NOT_RESTORED]),
        ("garbage", _missing, [NOT_RESTORED, UNCONFIRMED]),
        ("library", _missing, [NOT_RESTORED, READABLE, UNCONFIRMED]),
    )
    for index, (kind, change, notes) in enumerate(cases):
        root = clone(templates, "plain", tmp_path / f"lib{index}")
        put_database(root, kind, tmp_path / f"work{index}")
        if change is not None:
            change(root)
        code, lines = run(capsys, root)
        assert (code, lines[0]["notes"]) == (0, notes)
        assert all(note.isascii() for note in lines[0]["notes"])


def _private_words() -> list[str]:
    words = [socket.gethostname()]
    words += [os.environ.get(name, "") for name in ("COMPUTERNAME", "USERNAME", "USERDOMAIN")]
    return [word.casefold() for word in words if len(word) >= 4]


def test_n1_output_has_no_path_or_device_name(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    texts = []
    for extra in ((), ("--verify",)):
        before = snapshot(root)
        capsys.readouterr()
        assert main(["--root", str(root), "inventory", *extra]) == 0
        texts.append(capsys.readouterr().out)
        assert snapshot(root) == before
    assert main(["--root", str(tmp_path / "absent"), "inventory"]) == 1
    texts.append(capsys.readouterr().out)
    text = "\n".join(texts)
    folded = text.casefold()
    assert str(tmp_path).casefold() not in folded
    assert re.search(r"[A-Za-z]:[\\/]", text) is None and "\\\\" not in text
    assert [word for word in _private_words() if word in folded] == []


def test_n2_canary_file_names_never_appear(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    canary = "CANARY.gf10"
    (root / "sessions" / "sa" / "tracks" / "mic" / (canary + ".txt")).write_bytes(b"x")
    (root / "sessions" / "sa" / "staging" / canary).mkdir(parents=True)
    (root / "sessions" / "sb" / "quarantine").mkdir()
    (root / "sessions" / "sb" / "quarantine" / (canary + ".json")).write_bytes(b"x")
    (root / "sessions" / canary).mkdir()
    (root / (canary + ".txt")).write_bytes(b"x")
    capsys.readouterr()
    before = snapshot(root)
    assert main(["--root", str(root), "inventory"]) == 0
    text = capsys.readouterr().out
    assert snapshot(root) == before
    assert "canary" not in text.casefold()
    assert '"staging_entries": 1' in text and '"quarantine_entries": 1' in text


# --- E: failure and interrupt mid-run ---------------------------------------------------------


def _third(monkeypatch: pytest.MonkeyPatch, error: BaseException) -> None:
    real = inventory._session_line
    calls: list[str] = []

    def wrapped(*args: Any) -> Any:
        calls.append(args[1])
        if len(calls) == 3:
            raise error
        return real(*args)

    monkeypatch.setattr(inventory, "_session_line", wrapped)


def test_e1_read_failure_on_the_third_session(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    _third(monkeypatch, PermissionError("denied"))
    code, lines = run(capsys, root)
    assert code == 1
    assert lines[1:] == [
        *plain_lines(root)[:2],
        {"sessions": 2, "complete": False, "error": "INVENTORY_READ_FAILED"},
    ]


def test_e2_interrupt_on_the_third_session(
    templates: dict[str, Path],
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    root = clone(templates, "plain", tmp_path / "lib")
    _third(monkeypatch, KeyboardInterrupt())
    code, lines = run(capsys, root)
    assert code == 130
    assert lines[1:] == [
        *plain_lines(root)[:2],
        {"sessions": 2, "complete": False, "error": "INTERRUPTED"},
    ]
    assert not any("recovery_available" in item for item in lines)


def test_e3_interrupt_while_writing_the_first_line(
    templates: dict[str, Path], tmp_path: Path
) -> None:
    """Addendum 3 I-13 E3: an interrupt in the first line's emit ends with sessions 0, 130."""
    root = clone(templates, "plain", tmp_path / "lib")
    written: list[dict[str, Any]] = []
    calls = [0]

    def emit(value: dict[str, Any]) -> None:
        calls[0] += 1
        if calls[0] == 1:
            raise KeyboardInterrupt
        written.append(value)

    before = snapshot(root)
    code = inventory.run_inventory(root, verify=False, emit=emit)
    assert snapshot(root) == before  # W
    assert code == 130
    assert written == [{"sessions": 0, "complete": False, "error": "INTERRUPTED"}]
    assert not any("recovery_available" in item for item in written)


# --- X: against the normal commands -----------------------------------------------------------


def _main_json(capsys: pytest.CaptureFixture[str], root: Path, *args: str) -> Any:
    capsys.readouterr()
    assert main(["--root", str(root), *args]) == 0
    return json.loads(capsys.readouterr().out)


def test_x1_session_ids_match_list_minus_deletion_requests(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "pending", tmp_path / "lib")
    code, lines = run(capsys, root)
    assert code == 0
    sessions = {item["session_id"] for item in lines[1:-1]}
    requested = {item["session_id"] for item in lines[1:-1] if item["deletion_requested"]}
    assert (sessions, requested) == ({"sa", "sb", "sc"}, {"sb"})
    listed = {item["session_id"] for item in _main_json(capsys, root, "list")}
    assert sessions - requested == listed == {"sa", "sc"}


def test_x2_requested_sessions_are_pending_in_the_normal_command(
    templates: dict[str, Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    root = clone(templates, "pending", tmp_path / "lib")
    code, lines = run(capsys, root)
    assert code == 0
    requested = {item["session_id"] for item in lines[1:-1] if item["deletion_requested"]}
    pending = {item["session_id"] for item in _main_json(capsys, root, "list", "--delete-pending")}
    assert requested == pending == {"sb"}
