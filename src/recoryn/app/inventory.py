"""GF-10: a read-only media inventory for a library whose database may be damaged.

`run_inventory` never creates or writes anything under the library root: no Library, no
SQLite connection to the source, no lock file creation, no manifest write, no staging
adoption, no registration and no consent restore (architecture 158 and 160). The database
is judged only by the a-2a C0 inspection, which reads a TEMP copy. The deletion history is
judged by the a-2a shared rule. Media is read straight from the tree, one JSON line per
session, so memory grows with the session names only.
"""

from __future__ import annotations

import os
import stat
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

from recoryn.app.maintenance import MaintenanceFacade
from recoryn.domain import ValidationError
from recoryn.maintenance import DatasetLayout, MaintenanceError, RolePath
from recoryn.storage import _safe
from recoryn.storage.chunks import ChunkDescriptor, verify_bundle
from recoryn.storage.deletion_history import read_format_one, staged_name

Emit = Callable[[dict[str, Any]], None]

# Notes are closed ASCII codes: a Korean line would not encode on a cp1252 stdout.
NOTE_NOT_RESTORED = "CONSENT_AND_HISTORY_NOT_RESTORED"
NOTE_DATABASE_READABLE = "DATABASE_READABLE_USE_LIST"
NOTE_HISTORY_UNCONFIRMED = "DELETION_HISTORY_UNCONFIRMED"
_READABLE_KINDS = frozenset({"CURRENT", "KNOWN_LEGACY"})

# STRUCTURE reads the journal tail: 4 KiB first, then once up to one maximal line plus
# the newline before it. A normal line is about 0.6 KiB, so the second read is rare.
_TAIL_FIRST = 4 * 1024
_TAIL_MAX = _safe.MAX_JSON_BYTES + 1
_MANIFEST_LIMIT = 8 * 1024 * 1024
_BUNDLE_FILES = ("audio.pcm", "blocks.jsonl", "descriptor.json")
_RECORD_KEYS = frozenset(
    {"schema_version", "metadata", "offset", "length", "payload_sha256", "record_sha256"}
)
_REPARSE_POINT = 0x400


class _Stop(Exception):
    """A closed admission outcome; only its code is ever shown."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def run_inventory(root: Path, *, verify: bool, emit: Emit) -> int:
    """Stream the inventory lines through emit; returns the exit code (0, 1 or 130)."""
    lock: int | None = None
    try:
        try:
            path = _admit_root(Path(root))
            lock = _take_lock(path)
            database = _database(path)
            history, requested = _history(path)
            names = _session_names(path)
        except _Stop as stop:
            emit({"error": stop.code})
            return 1
        except KeyboardInterrupt:
            emit(_end(0, "INTERRUPTED"))
            return 130
        except OSError:
            emit({"error": "INVENTORY_READ_FAILED"})
            return 1
        except Exception:
            emit({"error": "INTERNAL_ERROR"})
            return 1
        notes = [NOTE_NOT_RESTORED]
        if database["kind"] in _READABLE_KINDS:
            notes.append(NOTE_DATABASE_READABLE)
        if history != "VALID":
            notes.append(NOTE_HISTORY_UNCONFIRMED)
        count = 0
        try:
            emit(
                {
                    "inventory": 1,
                    "verification": "FULL" if verify else "STRUCTURE",
                    "database": database,
                    "deletion_history": history,
                    "consent": "NOT_RESTORED",
                    "notes": notes,
                }
            )
            for session_id in names:
                line = _session_line(path, session_id, verify, requested)
                if line is not None:
                    emit(line)
                    count += 1
            if lock is None and os.path.lexists(path / ".writer.lock"):
                # A writer opened the library while this unlocked run was reading.
                emit(_end(count, "LIBRARY_CHANGED"))
                return 1
        except KeyboardInterrupt:
            emit(_end(count, "INTERRUPTED"))
            return 130
        except OSError:
            emit(_end(count, "INVENTORY_READ_FAILED"))
            return 1
        except Exception:
            emit(_end(count, "INTERNAL_ERROR"))
            return 1
        emit({"sessions": count, "complete": True})
        return 0
    finally:
        if lock is not None:
            _release(lock)


def _end(count: int, code: str) -> dict[str, Any]:
    return {"sessions": count, "complete": False, "error": code}


def _unsafe(info: os.stat_result) -> bool:
    return stat.S_ISLNK(info.st_mode) or bool(
        getattr(info, "st_file_attributes", 0) & _REPARSE_POINT
    )


def _entry(path: Path) -> os.stat_result:
    """lstat one component and apply `check_path`'s rules to it.

    The walk checks each directory before it lists it (the root through `root_path`), so
    one component per entry gives the same guarantee as `check_path` without re-reading
    every ancestor for every entry.
    """
    info = os.lstat(path)
    if _unsafe(info):
        raise ValidationError("Links and reparse points are not supported")
    if stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
        raise ValidationError("Hard-linked files are not supported")
    if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
        raise ValidationError("Special files are not supported")
    return info


def _identifier(name: str) -> bool:
    try:
        _safe.identifier(name)
    except ValidationError:
        return False
    return True


# --- admission --------------------------------------------------------------------------------


def _admit_root(root: Path) -> Path:
    if str(root).startswith(("\\\\", "//")):
        raise _Stop("LIBRARY_ROOT_UNSAFE")
    try:
        path = _safe.root_path(root)
    except ValidationError:
        raise _Stop("LIBRARY_ROOT_UNSAFE") from None
    try:
        info = os.lstat(path)
    except (FileNotFoundError, NotADirectoryError):
        raise _Stop("LIBRARY_ROOT_MISSING") from None
    if not stat.S_ISDIR(info.st_mode):
        raise _Stop("LIBRARY_ROOT_MISSING")
    return path


def _take_lock(root: Path) -> int | None:
    """Lock an existing `.writer.lock` for the whole run; never create or write it."""
    path = root / ".writer.lock"
    try:
        _safe.check_path(path)
    except ValidationError:
        raise _Stop("LIBRARY_ROOT_UNSAFE") from None
    flags = os.O_RDWR | getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except FileNotFoundError:
        return None  # writers always create it; the end of the run checks it is still absent
    except OSError:
        raise _Stop("LIBRARY_BUSY") from None
    try:
        actual, named = os.fstat(fd), os.lstat(path)
        if (
            (actual.st_dev, actual.st_ino) != (named.st_dev, named.st_ino)
            or not stat.S_ISREG(actual.st_mode)
            or actual.st_nlink != 1
        ):
            raise _Stop("LIBRARY_ROOT_UNSAFE")
        os.lseek(fd, 0, os.SEEK_SET)
        try:
            _lock_byte(fd)
        except OSError:
            raise _Stop("LIBRARY_BUSY") from None
    except BaseException:
        os.close(fd)
        raise
    return fd


def _lock_byte(fd: int) -> None:
    if sys.platform == "win32":
        import msvcrt

        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    else:
        import fcntl

        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)


def _release(fd: int) -> None:
    try:
        if sys.platform == "win32":
            import msvcrt

            os.lseek(fd, 0, os.SEEK_SET)
            msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    except OSError:
        pass  # closing the descriptor releases the lock as well
    finally:
        os.close(fd)


def _database(root: Path) -> dict[str, str | None]:
    """The a-2a C0 fact for the library file only; security.sqlite is never read."""
    layout = DatasetLayout(root, (RolePath("library", root / "library.sqlite"),))
    try:
        inspection = MaintenanceFacade().inspect_current(layout)
    except MaintenanceError as error:
        return {"kind": None, "code": error.code}
    schema = inspection.schemas[0][1]
    return {"kind": schema.kind.value, "code": schema.reason.value}


def _history(root: Path) -> tuple[str, frozenset[str] | None]:
    """VALID (with the requested session ids), STAGED, QUARANTINED or MISSING."""
    with os.scandir(root) as entries:
        if any(staged_name(entry.name) is not None for entry in entries):
            return "STAGED", None
    try:
        os.lstat(root / "deletion-journal")
    except FileNotFoundError:
        return "MISSING", None
    try:
        journal = read_format_one(root)
    except ValueError:
        return "QUARANTINED", None
    return "VALID", frozenset(journal.records)


def _session_names(root: Path) -> list[str]:
    sessions = root / "sessions"
    try:
        info = _entry(sessions)
    except FileNotFoundError:
        return []
    except ValidationError:
        raise _Stop("LIBRARY_ROOT_UNSAFE") from None
    if not stat.S_ISDIR(info.st_mode):
        return []
    with os.scandir(sessions) as entries:
        names = [entry.name for entry in entries if _identifier(entry.name)]
    names.sort()
    return names


# --- one session ------------------------------------------------------------------------------


def _session_line(
    root: Path, session_id: str, verify: bool, requested: frozenset[str] | None
) -> dict[str, Any] | None:
    """One session's line, or None when the name is not a session folder."""
    base = root / "sessions" / session_id
    line: dict[str, Any] = {
        "session_id": session_id,
        "deletion_requested": None if requested is None else session_id in requested,
        "tracks": None,
        "staging_entries": None,
        "quarantine_entries": None,
        "manifest": None,
        "manifest_generation": None,
        "inspection_error": None,
    }
    try:
        if not stat.S_ISDIR(_entry(base).st_mode):
            return None
        tracks = _tracks(base / "tracks", verify)
        staging = _count(base / "staging", inspect=True)
        quarantine = _count(base / "quarantine", inspect=False)
        manifest, generation = _manifest(base / "manifest.json")
    except ValidationError:
        line["inspection_error"] = "INSPECTION_UNSAFE"
        return line
    except (FileNotFoundError, NotADirectoryError):
        line["inspection_error"] = "INSPECTION_UNAVAILABLE"
        return line
    line.update(
        tracks=tracks,
        staging_entries=staging,
        quarantine_entries=quarantine,
        manifest=manifest,
        manifest_generation=generation,
    )
    return line


def _directory(path: Path) -> bool:
    """Whether path is a safe directory to enter; absent is False, unsafe raises."""
    try:
        info = _entry(path)
    except FileNotFoundError:
        return False
    return stat.S_ISDIR(info.st_mode)


def _children(path: Path) -> list[Path]:
    """Identifier-named safe sub-directories, by name. Every entry is checked first."""
    found = []
    with os.scandir(path) as entries:
        listed = [Path(entry.path) for entry in entries]
    for child in listed:
        if stat.S_ISDIR(_entry(child).st_mode) and _identifier(child.name):
            found.append(child)
    found.sort(key=lambda item: item.name)
    return found


def _tracks(tracks: Path, verify: bool) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    if not _directory(tracks):
        return result
    for track in _children(tracks):
        epochs = ok = bad = frames = 0
        seconds = 0.0
        for epoch in _children(track):
            epochs += 1
            for bundle in _children(epoch):
                descriptor = _bundle(bundle, verify)
                if descriptor is None:
                    bad += 1
                else:
                    ok += 1
                    frames += descriptor.frame_count
                    seconds += descriptor.frame_count / descriptor.format.sample_rate
        result[track.name] = {
            "epochs": epochs,
            "bundles_ok": ok,
            "bundles_bad": bad,
            "frames": frames,
            "seconds": round(seconds, 6),
        }
    return result


def _count(path: Path, *, inspect: bool) -> int:
    """Entries directly below path. Their contents are never read or followed."""
    if not _directory(path):
        return 0
    with os.scandir(path) as entries:
        listed = [Path(entry.path) for entry in entries]
    if inspect:
        # Staging entries are checked like the library's own inventory does, never followed.
        for entry in listed:
            if stat.S_ISDIR(_entry(entry).st_mode):
                for name in _BUNDLE_FILES:
                    try:
                        _entry(entry / name)
                    except FileNotFoundError:
                        pass
    return len(listed)


def _manifest(path: Path) -> tuple[str, int | None]:
    """read_json + schema only: a damaged manifest stays where it is, byte for byte."""
    try:
        info = _entry(path)
    except FileNotFoundError:
        return "MISSING", None
    if not stat.S_ISREG(info.st_mode):
        return "INVALID", None
    try:
        value = _safe.read_json(path, limit=_MANIFEST_LIMIT)
        _safe.schema(value)
    except ValueError:
        return "INVALID", None
    generation = value.get("generation")
    return "VALID", generation if type(generation) is int and generation >= 0 else None


# --- one bundle -------------------------------------------------------------------------------


def _bundle(bundle: Path, verify: bool) -> ChunkDescriptor | None:
    """The descriptor of a bundle that passes the chosen level, or None (bundles_bad).

    An unsafe file raises (the session is not followed); a missing one is damage.
    """
    infos: dict[str, os.stat_result | None] = {}
    for name in _BUNDLE_FILES:
        try:
            infos[name] = _entry(bundle / name)
        except FileNotFoundError:
            infos[name] = None
    sizes = {}
    for name, info in infos.items():
        if info is None or not stat.S_ISREG(info.st_mode):
            return None
        sizes[name] = info.st_size
    try:
        if verify:
            return verify_bundle(bundle)
        return _structure(bundle, sizes["audio.pcm"])
    except FileNotFoundError:
        return None
    except (ValueError, KeyError, TypeError):
        return None


def _structure(bundle: Path, audio_size: int) -> ChunkDescriptor:
    """Sizes and the last journal record only; audio.pcm is never opened."""
    descriptor = ChunkDescriptor.from_dict(_safe.read_json(bundle / "descriptor.json"))
    # A copied descriptor cannot vouch for another bundle path (as in full verification).
    if tuple(bundle.parts[-6:]) != tuple(Path(descriptor.relative_path).parts):
        raise ValidationError("Bundle location does not match identity")
    if audio_size != descriptor.byte_count:
        raise ValidationError("Audio size does not match the descriptor")
    record = _safe.strict_json(_last_line(bundle / "blocks.jsonl"))
    if set(record) != _RECORD_KEYS:
        raise ValidationError("Invalid journal fields")
    _safe.schema(record)
    checksum = _safe.digest(record["record_sha256"])
    unhashed = {key: value for key, value in record.items() if key != "record_sha256"}
    if _safe.sha256(_safe.canonical(unhashed)) != checksum:
        raise ValidationError("Journal checksum mismatch")
    offset = _safe.integer(record["offset"])
    length = _safe.integer(record["length"], minimum=1)
    metadata = record["metadata"]
    if not isinstance(metadata, dict):
        raise ValidationError("Invalid block metadata")
    index = _safe.integer(metadata.get("fragment_index"))
    count = _safe.integer(metadata.get("fragment_count"), minimum=1)
    sequence = _safe.integer(metadata.get("sequence"))
    if (
        offset + length != descriptor.byte_count
        or sequence != descriptor.last_sequence
        or index + 1 != count
    ):
        raise ValidationError("Journal does not end at the descriptor's last block")
    return descriptor


def _last_line(path: Path) -> bytes:
    """The last complete journal line, reading at most 64 KiB + 1 from the end."""
    with _safe.open_file(path, "rb") as stream:
        size = os.fstat(stream.fileno()).st_size
        if size == 0:
            raise ValidationError("Empty journal")
        data = b""
        for window in (_TAIL_FIRST, _TAIL_MAX):
            want = min(size, window)
            if want > len(data):
                # Only the part not read yet, so the two reads never overlap.
                stream.seek(size - want)
                data = _read_exact(stream, want - len(data)) + data
            if not data.endswith(b"\n"):
                raise ValidationError("Torn journal tail")
            cut = data.rfind(b"\n", 0, len(data) - 1)
            if cut >= 0:
                return data[cut + 1 :]
            if want == size:
                return data
        raise ValidationError("Oversized journal tail")


def _read_exact(stream: Any, size: int) -> bytes:
    parts = []
    while size > 0:
        chunk = stream.read(size)
        if not chunk:
            raise ValidationError("Journal changed while reading")
        parts.append(chunk)
        size -= len(chunk)
    return b"".join(parts)
