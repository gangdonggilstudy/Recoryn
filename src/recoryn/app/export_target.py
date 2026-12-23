"""Safe export of one user-chosen file (GS-P03a, G01BR-15).

The judgement reuses the storage path rules (``_safe.check_path``) and the model artifact
drive rule (``DRIVE_ALLOWED`` and its drive probe); it never writes. The worker writes the
bytes to a unique temporary file in the target folder through the existing ``_safe``
primitives, re-checks the store's authority and the target, then publishes with a rename
that fails when the name exists (Windows ``os.rename``): an existing user file is never
replaced. Every failure comes back as a closed ``ExportResult``; nothing here raises to the
caller, prints a path or keeps an exception's text.

This module imports neither PySide6 nor ``recoryn.ui`` (a CLI may import it without the
desktop extra); classifying store refusals for display is the panel's job.
"""

from __future__ import annotations

import os
import stat
import sys
import uuid
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

from recoryn.domain import ValidationError
from recoryn.models._artifact_io import DRIVE_ALLOWED, ArtifactIo
from recoryn.storage import _safe

EXPORT_TARGET_UNSAFE = "EXPORT_TARGET_UNSAFE"
EXPORT_TARGET_INSIDE_LIBRARY = "EXPORT_TARGET_INSIDE_LIBRARY"
EXPORT_TARGET_EXISTS = "EXPORT_TARGET_EXISTS"
EXPORT_TARGET_UNSUPPORTED_FORMAT = "EXPORT_TARGET_UNSUPPORTED_FORMAT"

# The worker's closed failure kinds (contract r4 section 4.3).
DONE = "DONE"
TARGET_REFUSED = "TARGET_REFUSED"
READ_REFUSED = "READ_REFUSED"
RECHECK_REFUSED = "RECHECK_REFUSED"
IO_FAILED = "IO_FAILED"
PUBLISH_EXISTS = "PUBLISH_EXISTS"
PLATFORM_UNSUPPORTED = "PLATFORM_UNSUPPORTED"

FILTERS = {
    "SRT (*.srt)": "srt",
    "VTT (*.vtt)": "vtt",
    "Text (*.txt)": "txt",
    "JSON (*.json)": "json",
}
DIALOG_FILTER = ";;".join(FILTERS)
FORMATS = frozenset(FILTERS.values())

# One device-name set, the union of the repository's three: storage/_safe.identifier
# (CON PRN AUX NUL COM0-9 LPT0-9), schema._mb_name (also CLOCK$ CONIN$ CONOUT$ and the
# superscript COM/LPT digits) and domain's identifier check (CON PRN AUX NUL COM1-9 LPT1-9).
RESERVED_NAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL", "CLOCK$", "CONIN$", "CONOUT$"}
    | {prefix + digit for prefix in ("COM", "LPT") for digit in "0123456789¹²³"}
)
TEMPORARY_PREFIX = ".recoryn-export-"


class ExportTargetError(Exception):
    """A refused target; ``code`` is one of the four EXPORT_TARGET_* codes."""

    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


@dataclass(frozen=True, slots=True)
class ExportTarget:
    path: Path
    format: str
    root_identity: tuple[int, int] | None = None  # kept for the publish-time recheck


@dataclass(frozen=True, slots=True)
class ExportResult:
    """``kind`` is a failure kind above. ``code`` is set for TARGET_REFUSED; ``error`` keeps
    the refusing exception object (never shown); ``leftover`` names a temporary file this
    export could not remove (a file name in the chosen folder, never a path)."""

    kind: str
    code: str | None = None
    error: BaseException | None = None
    leftover: str | None = None


class ExportIo:
    """The only operations the judgement and the worker perform. They delegate to the
    existing primitives (no new write primitive, contract I5); tests subclass to inject."""

    def drive_type(self, anchor: str) -> int:
        return ArtifactIo().drive_type(anchor)

    def check(self, path: Path) -> None:
        _safe.check_path(path)

    def lstat(self, path: Path) -> os.stat_result:
        return os.lstat(path)

    def listdir(self, path: Path) -> list[str]:
        return os.listdir(path)

    def open_new(self, path: Path) -> BinaryIO:
        return _safe.open_file(path, "xb")

    def write(self, stream: BinaryIO, data: bytes) -> None:
        _safe.write_all(stream, data)

    def sync(self, stream: BinaryIO) -> None:
        _safe.sync(stream)

    def rename(self, source: Path, target: Path) -> None:
        os.rename(source, target)  # Windows: fails when the target name exists

    def remove(self, path: Path) -> None:
        os.remove(path)


def default_name(session_id: str, revision_id: str) -> str:
    """The dialog's unique default name (GD-P03-13 A); SRT is the first filter."""
    return f"transcript-{session_id[:12]}-{revision_id[:8]}.srt"


def _final(filename: str, chosen_filter: str) -> tuple[str, str | None]:
    """The final name and its format (None: a format refusal at order 6)."""
    name = filename.replace("/", "\\").rsplit("\\", 1)[-1]
    head, dot, extension = name.rpartition(".")
    if dot and head:
        extension = extension.lower()
        return filename, extension if extension in FORMATS else None
    if dot:  # ".srt" alone, or a name ending in a dot: no usable extension
        return filename, None
    chosen = FILTERS.get(chosen_filter)
    return (filename + "." + chosen, chosen) if chosen else (filename, None)


def _reserved(name: str) -> bool:
    base = name.split(".", 1)[0].rstrip(" ").upper()
    return base in RESERVED_NAMES or name.endswith((".", " "))


def _root_identity(library_root: Path, io: ExportIo) -> tuple[int, int] | None:
    """The library folder's file identity, or None where the volume gives no file id."""
    try:
        info = io.lstat(Path(os.path.realpath(library_root)))
    except OSError:
        return None
    return (info.st_dev, info.st_ino) if info.st_ino else None


def _inside(
    path: Path, library_root: Path, io: ExportIo, root_identity: tuple[int, int] | None
) -> bool:
    """Inside the library by its expanded name or by an ancestor's file identity.

    Both sides are expanded with realpath (8.3 short names, case). Links were refused before
    (order 3) and network or device namespaces never get here (order 1), so expanding follows
    no link and opens nothing remote. The identity walk catches an alias that passes through
    the library folder or one of its ancestors, and a folder moved into the target's path.
    A DOS-device alias of a folder below the library is left to the realpath expansion
    (not run as a test)."""
    root = os.path.normcase(os.path.realpath(library_root))
    target = os.path.normcase(os.path.join(os.path.realpath(path.parent), path.name))
    try:
        if os.path.commonpath([root, target]) == root:
            return True
    except ValueError:  # another drive: only the identity walk can still tell
        pass
    if root_identity is None:
        return False
    for ancestor in (path.parent, *path.parent.parents):
        try:
            info = io.lstat(ancestor)
        except OSError:
            continue  # not there (yet): it cannot be the library folder
        if info.st_ino and (info.st_dev, info.st_ino) == root_identity:
            return True
    return False


def judge(
    filename: str, chosen_filter: str, library_root: Path, *, io: ExportIo | None = None
) -> ExportTarget:
    """The contract's C-A1 judgement; no write. Raises ExportTargetError."""
    io = io or ExportIo()
    text, format = _final(str(filename), str(chosen_filter))
    # 1. text: UNC and device namespaces, not a drive-letter absolute path, a stream suffix
    if text.startswith(("\\\\", "//")):
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    path = Path(text)
    if not path.is_absolute() or len(path.drive) != 2 or path.drive[1] != ":":
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    if ":" in text[2:]:
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    # 5'. device names, a trailing dot or space: text only, before any I/O (R-I1)
    if _reserved(path.name):
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    # 2. the drive type (the local mount table), then 3. links and reparse points
    if io.drive_type(path.anchor) not in DRIVE_ALLOWED:
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    try:
        io.check(path)
    except (ValidationError, OSError):
        raise ExportTargetError(EXPORT_TARGET_UNSAFE) from None
    # 4. never inside the library: by expanded name or by file identity (R1-01)
    root_identity = _root_identity(library_root, io)
    if _inside(path, library_root, io, root_identity):
        raise ExportTargetError(EXPORT_TARGET_INSIDE_LIBRARY)
    # 6. the format
    if format is None:
        raise ExportTargetError(EXPORT_TARGET_UNSUPPORTED_FORMAT)
    # 7. an existing folder to write in, and no entry of the same name (any case)
    try:
        parent = io.lstat(path.parent)
    except OSError:
        raise ExportTargetError(EXPORT_TARGET_UNSAFE) from None
    if not stat.S_ISDIR(parent.st_mode):
        raise ExportTargetError(EXPORT_TARGET_UNSAFE)
    try:
        names = io.listdir(path.parent)
    except OSError:
        raise ExportTargetError(EXPORT_TARGET_UNSAFE) from None
    wanted = path.name.casefold()
    if any(name.casefold() == wanted for name in names):
        raise ExportTargetError(EXPORT_TARGET_EXISTS)
    try:
        io.lstat(path)
    except FileNotFoundError:
        return ExportTarget(path, format, root_identity)
    except OSError:
        raise ExportTargetError(EXPORT_TARGET_UNSAFE) from None
    raise ExportTargetError(EXPORT_TARGET_EXISTS)


def _identity(info: os.stat_result) -> tuple[int, int]:
    return info.st_dev, info.st_ino


def _cleanup(io: ExportIo, temporary: Path, identity: tuple[int, int] | None) -> str | None:
    """Remove this export's own temporary file; return its name when it stays."""
    try:
        info = io.lstat(temporary)
    except FileNotFoundError:
        return None
    except OSError:
        return temporary.name
    if identity is None or _identity(info) != identity or not stat.S_ISREG(info.st_mode):
        return temporary.name  # not provably ours: never delete another file
    try:
        io.remove(temporary)
    except OSError:
        return temporary.name
    return None


def export_file(
    filename: str,
    chosen_filter: str,
    library_root: Path,
    *,
    read: Callable[[str], str],
    recheck: Callable[[], Any],
    io: ExportIo | None = None,
    platform: str = sys.platform,
) -> ExportResult:
    """The contract's C-A4 worker: judge, platform guard, read, temporary, write, sync,
    recheck, no-replace publish. ``read(format) -> str``; ``recheck() -> None`` raises to
    refuse. Never raises an Exception."""
    io = io or ExportIo()
    try:
        target = judge(filename, chosen_filter, library_root, io=io)  # 1
    except ExportTargetError as refused:
        return ExportResult(TARGET_REFUSED, code=refused.code)
    except Exception as error:  # noqa: BLE001 - a closed result, never a raise
        return ExportResult(IO_FAILED, error=error)
    if platform != "win32":  # 2: no other platform's rename is known not to replace
        return ExportResult(PLATFORM_UNSUPPORTED)
    try:
        data = read(target.format).encode("utf-8")  # 3
    except Exception as error:  # noqa: BLE001
        return ExportResult(READ_REFUSED, error=error)
    temporary = target.path.parent / (TEMPORARY_PREFIX + uuid.uuid4().hex + ".tmp")
    identity: tuple[int, int] | None = None
    written = _write(io, temporary, data)  # 4 to 6
    if isinstance(written, ExportResult):
        result = written  # not opened: an existing file there is never provably ours
    else:
        identity, failure = written
        result = failure or _publish(target, temporary, recheck, library_root, io)  # 7, 8
    if result.kind != DONE:
        leftover = _cleanup(io, temporary, identity)
        if leftover is not None:
            result = ExportResult(result.kind, result.code, result.error, leftover)
    return result


def _write(
    io: ExportIo, temporary: Path, data: bytes
) -> ExportResult | tuple[tuple[int, int], ExportResult | None]:
    """Open (O_EXCL, checked), write and sync the temporary file. Returns a failure when
    it could not be opened, else (its identity, None or the write failure)."""
    try:
        stream = io.open_new(temporary)  # 4
    except ValidationError as error:
        return ExportResult(TARGET_REFUSED, code=EXPORT_TARGET_UNSAFE, error=error)
    except Exception as error:  # noqa: BLE001
        return ExportResult(IO_FAILED, error=error)
    identity = (-1, -1)
    failure: ExportResult | None = None
    try:
        identity = _identity(os.fstat(stream.fileno()))
        io.write(stream, data)  # 5
        io.sync(stream)  # 6
    except Exception as error:  # noqa: BLE001
        failure = ExportResult(IO_FAILED, error=error)
    finally:
        try:
            stream.close()
        except Exception as error:  # noqa: BLE001
            failure = failure or ExportResult(IO_FAILED, error=error)
    return identity, failure


def _publish(
    target: ExportTarget,
    temporary: Path,
    recheck: Callable[[], Any],
    library_root: Path,
    io: ExportIo,
) -> ExportResult:
    try:
        recheck()  # 7: the store's authority right before the publish
    except Exception as error:  # noqa: BLE001
        return ExportResult(RECHECK_REFUSED, error=error)
    try:
        io.check(target.path)
        io.check(temporary)
        if _inside(target.path, library_root, io, target.root_identity):
            return ExportResult(TARGET_REFUSED, code=EXPORT_TARGET_INSIDE_LIBRARY)
    except ValidationError as error:
        return ExportResult(TARGET_REFUSED, code=EXPORT_TARGET_UNSAFE, error=error)
    except Exception as error:  # noqa: BLE001
        return ExportResult(IO_FAILED, error=error)
    try:
        io.rename(temporary, target.path)  # 8: the final authority on an existing name
    except FileExistsError:
        return ExportResult(PUBLISH_EXISTS)
    except Exception as error:  # noqa: BLE001
        return ExportResult(IO_FAILED, error=error)
    return ExportResult(DONE)


__all__ = [
    "DIALOG_FILTER",
    "DONE",
    "EXPORT_TARGET_EXISTS",
    "EXPORT_TARGET_INSIDE_LIBRARY",
    "EXPORT_TARGET_UNSAFE",
    "EXPORT_TARGET_UNSUPPORTED_FORMAT",
    "FILTERS",
    "IO_FAILED",
    "PLATFORM_UNSUPPORTED",
    "PUBLISH_EXISTS",
    "READ_REFUSED",
    "RECHECK_REFUSED",
    "TARGET_REFUSED",
    "ExportIo",
    "ExportResult",
    "ExportTarget",
    "ExportTargetError",
    "default_name",
    "export_file",
    "judge",
]
