"""Bounded JSON and conservative local path handling (no power-loss guarantee)."""

from __future__ import annotations

import hashlib
import json
import ntpath
import os
import re
import stat
import sys
import uuid
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO, cast

from recoryn.domain import MAX_PCM_BLOCK_BYTES, ValidationError

SCHEMA_VERSION = 1
MAX_JSON_BYTES = 64 * 1024
MAX_BLOCK_BYTES = MAX_PCM_BLOCK_BYTES
MAX_CHUNK_BYTES = 1024 * 1024 * 1024
MAX_RECORDS = 100_000


def identifier(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,127}", value):
        raise ValidationError("Unsafe identifier")
    if value.upper() in {
        "CON",
        "PRN",
        "AUX",
        "NUL",
        *(f"COM{i}" for i in range(10)),
        *(f"LPT{i}" for i in range(10)),
    }:
        raise ValidationError("Reserved identifier")
    return value


def integer(value: object, *, minimum: int = 0) -> int:
    if type(value) is not int or not minimum <= value <= 2**63 - 1:
        raise ValidationError("Invalid integer")
    return value


def digest(value: object) -> str:
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{64}", value):
        raise ValidationError("Invalid SHA256")
    return value


def canonical(value: object) -> bytes:
    try:
        return json.dumps(
            value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False
        ).encode("utf-8")
    except (ValueError, TypeError, RecursionError, UnicodeError) as exc:
        raise ValidationError("Invalid JSON value") from exc


def _pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValidationError("Duplicate JSON key")
        result[key] = value
    return result


def _invalid_number(value: str) -> None:
    raise ValidationError("Non-integer JSON number")


def strict_json(data: bytes, *, limit: int = MAX_JSON_BYTES) -> dict[str, Any]:
    if len(data) > limit:
        raise ValidationError("JSON size limit exceeded")
    try:
        value = json.loads(
            data.decode("utf-8"),
            object_pairs_hook=_pairs,
            parse_constant=_invalid_number,
            parse_float=_invalid_number,
        )
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValidationError("Invalid JSON") from exc
    if not isinstance(value, dict):
        raise ValidationError("JSON object required")
    return value


def schema(value: dict[str, Any]) -> None:
    if type(value.get("schema_version")) is not int or value["schema_version"] != SCHEMA_VERSION:
        raise ValidationError("Unsupported schema version")


def _drive_type(anchor: str) -> int:
    """GetDriveTypeW of a drive root, read from ctypes at each call (3 = fixed off Windows)."""
    if sys.platform != "win32":
        return 3
    import ctypes
    from ctypes import wintypes

    # This queries the local mount table, not the remote server.
    # https://learn.microsoft.com/windows/win32/api/fileapi/nf-fileapi-getdrivetypew
    drive_type = ctypes.windll.kernel32.GetDriveTypeW
    drive_type.argtypes = [wintypes.LPCWSTR]
    drive_type.restype = wintypes.UINT
    return int(drive_type(anchor))


def root_path(root: Path) -> Path:
    if str(root).startswith(("\\\\", "//")):
        raise ValidationError("UNC and device namespace roots are not supported")
    path = Path(os.path.abspath(root))
    if sys.platform == "win32" and _drive_type(path.anchor) in (0, 1, 4):
        raise ValidationError("Unknown or network drive roots are not supported")
    check_path(path)
    return path


def check_path(path: Path) -> None:
    """Reject links/reparse points in every existing component, including ancestors.

    This is a cooperating-process boundary, not an OS sandbox against an attacker
    with the same user's permissions racing directory replacement.
    """
    absolute = Path(os.path.abspath(path))
    for component in [*reversed(absolute.parents), absolute]:
        try:
            info = component.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(info.st_mode) or getattr(info, "st_file_attributes", 0) & 0x400:
            raise ValidationError("Links and reparse points are not supported")
        if stat.S_ISREG(info.st_mode) and info.st_nlink != 1:
            raise ValidationError("Hard-linked files are not supported")
        if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
            raise ValidationError("Special files are not supported")


# --- GF-14: the active store root is never a network or sync folder -----------------------
# architecture-v1:124: SQLite WAL stores stay on local disks; network and sync folders are not
# active store locations before a support test. Only positive evidence refuses a root, and the
# check runs before the Library creates any directory, lock or database.

STORAGE_ROOT_NETWORK = "STORAGE_ROOT_NETWORK"
STORAGE_ROOT_DRIVE_UNAVAILABLE = "STORAGE_ROOT_DRIVE_UNAVAILABLE"
STORAGE_ROOT_SYNC_FOLDER = "STORAGE_ROOT_SYNC_FOLDER"
STORAGE_ROOT_LINK = "STORAGE_ROOT_LINK"
# OFFLINE, RECALL_ON_OPEN, PINNED, UNPINNED, RECALL_ON_DATA_ACCESS (cloud placeholders/HSM);
# never REPARSE_POINT (0x400), which check_path refuses as a link.
_PLACEHOLDER_ATTRIBUTES = 0x1000 | 0x40000 | 0x80000 | 0x100000 | 0x400000
_ONEDRIVE_ENV = ("OneDrive", "OneDriveConsumer", "OneDriveCommercial")
_ONEDRIVE_ACCOUNTS = 32
_DROPBOX_INFO_LIMIT = 64 * 1024
_NOT_UNDER_SYNC_ROOT = 0x80070186  # HRESULT_FROM_WIN32(ERROR_CLOUD_FILE_NOT_UNDER_SYNC_ROOT)
_REPARSE_POINT = 0x400


class StorageRootRejected(ValidationError):
    """A refused active store root with a closed reason; args keep the fixed English text."""

    def __init__(self, reason: str, message: str, *, evidence: str | None = None) -> None:
        super().__init__(message)
        self.reason = reason
        self.evidence = evidence


@dataclass(frozen=True)
class SyncProbe:
    """Read-only facts the sync-folder check needs (tests inject a fake)."""

    env: Callable[[str], str | None]
    registry_folders: Callable[[], Sequence[str]]
    read_file: Callable[[str, int], bytes | None]
    exists: Callable[[str], bool]
    sync_root: Callable[[str], str]  # "UNDER" | "NOT_UNDER" | "ERROR" | "UNAVAILABLE"
    attributes: Callable[[str], int | None]
    final_path: Callable[[str], str | None]


def _parts(path: str) -> tuple[str, ...]:
    normal = ntpath.normcase(ntpath.normpath(path))
    return tuple(part for part in normal.split("\\") if part)


def _within(root: tuple[str, ...], folder: tuple[str, ...]) -> bool:
    """The root is the folder or below it, compared by whole path components."""
    return bool(folder) and root[: len(folder)] == folder


def _local_setting(path: str) -> bool:
    """A settings path that may be queried: rooted on a drive letter that is not remote (S3-4 b).

    UNC and device paths, drive-relative and relative paths and an empty value are never
    queried, so reading the settings never reaches a network share.
    """
    normal = path.replace("/", "\\")
    if len(normal) < 3 or not normal[0].isascii() or not normal[0].isalpha():
        return False
    if normal[1:3] != ":\\":
        return False
    return _drive_type(normal[:3]) != 4


def _reparse_component(path: str, probe: SyncProbe) -> bool:
    """Whether an existing component of `path` is a reparse point (S3-4 c).

    Looked at from the drive root down with lstat attributes; the walk stops at the first
    missing component and at the first reparse point, so it never follows a link.
    """
    drive, rest = ntpath.splitdrive(ntpath.normpath(path))
    component = drive + "\\"
    for part in ["", *(item for item in rest.split("\\") if item)]:
        if part:
            component = ntpath.join(component, part)
        attributes = probe.attributes(component)
        if attributes is None:
            return False
        if attributes & _REPARSE_POINT:
            return True
    return False


def _settings_match(root: tuple[str, ...], folder: str, probe: SyncProbe) -> bool:
    """The root is the settings folder or below it (S3-3).

    The folder is resolved to its final path (8.3 names, SUBST drives) only when the plain
    comparison fails and none of its components is a link, so no link is followed.
    """
    if _within(root, _parts(folder)):
        return True
    if _reparse_component(folder, probe):
        return False
    final = probe.final_path(folder)
    return final is not None and _within(root, _parts(final))


def sync_evidence(path: str, probe: SyncProbe) -> str | None:
    """The first positive sync-folder evidence for `path` (K1..K4), or None.

    The caller has refused a root with a reparse component (`active_store_root`).
    """
    current = ntpath.normpath(path)
    rest: list[str] = []
    while not probe.exists(current):
        parent = ntpath.dirname(current)
        if parent == current:
            break
        rest.insert(0, ntpath.basename(current))
        current = parent
    anchor = current
    resolved = probe.final_path(anchor) or anchor
    root = _parts(ntpath.join(resolved, *rest))
    # K1: Windows answers whether the path lies under a registered Cloud Files sync root.
    if probe.sync_root(anchor) == "UNDER":
        return "CLOUD_FILES_SYNC_ROOT"
    # K2: a cloud placeholder attribute on the nearest existing component or one of its parents.
    component = anchor
    while True:
        attributes = probe.attributes(component)
        if attributes is not None and attributes & _PLACEHOLDER_ATTRIBUTES:
            return "CLOUD_PLACEHOLDER_ATTRIBUTE"
        parent = ntpath.dirname(component)
        if parent == component:
            break
        component = parent
    # K3: a configured OneDrive folder, only while the OneDrive client is installed. Only a
    # folder the root lies in is asked whether it exists (S3-4 a).
    folders = [value for name in _ONEDRIVE_ENV if (value := probe.env(name))]
    folders += list(probe.registry_folders())[:_ONEDRIVE_ACCOUNTS]
    clients = [
        client
        for base, tail in (
            (probe.env("LOCALAPPDATA"), ("Microsoft", "OneDrive", "OneDrive.exe")),
            (probe.env("ProgramFiles"), ("Microsoft OneDrive", "OneDrive.exe")),
        )
        if base and _local_setting(client := ntpath.join(base, *tail))
    ]
    matched = [f for f in folders if _local_setting(f) and _settings_match(root, f, probe)]
    if matched:
        if any(probe.exists(client) for client in clients) and any(
            probe.exists(folder) for folder in matched
        ):
            return "ONEDRIVE_FOLDER"
    # K4: a Dropbox folder named by its documented info.json, only with its .dropbox marker.
    for base in (probe.env("APPDATA"), probe.env("LOCALAPPDATA")):
        if not base:
            continue
        location = ntpath.join(base, "Dropbox", "info.json")
        if not _local_setting(location):
            continue
        data = probe.read_file(location, _DROPBOX_INFO_LIMIT)
        if data is None or len(data) > _DROPBOX_INFO_LIMIT:
            continue
        try:
            info = json.loads(data.decode("utf-8"), parse_constant=_not_json)
        except (UnicodeDecodeError, ValueError, RecursionError):
            continue
        if not isinstance(info, dict):
            continue
        for key in ("personal", "business"):
            entry = info.get(key)
            named = entry.get("path") if isinstance(entry, dict) else None
            if (
                isinstance(named, str)
                and _local_setting(named)
                and _settings_match(root, named, probe)
                and probe.exists(named)
                and probe.exists(ntpath.join(named, ".dropbox"))
            ):
                return "DROPBOX_FOLDER"
    return None


def _not_json(token: str) -> None:
    raise ValueError(f"Non-standard JSON constant {token}")


def active_store_root(root: Path, *, probe: SyncProbe | None = None) -> Path:
    """The Library root: root_path's refusals with closed reasons, plus sync folders (GF-14)."""
    if str(root).startswith(("\\\\", "//")):
        raise StorageRootRejected(
            STORAGE_ROOT_NETWORK, "UNC and device namespace roots are not supported"
        )
    path = Path(os.path.abspath(root))
    if sys.platform == "win32":
        kind = _drive_type(path.anchor)
        if kind in (0, 1, 4):
            raise StorageRootRejected(
                STORAGE_ROOT_NETWORK if kind == 4 else STORAGE_ROOT_DRIVE_UNAVAILABLE,
                "Unknown or network drive roots are not supported",
            )
        source = probe if probe is not None else _default_probe()
        if _reparse_component(str(path), source):
            # S3-4 (c): a link in the root goes straight to the step-4 refusal; detection
            # never follows it (a link may lead to a network share).
            raise StorageRootRejected(
                STORAGE_ROOT_LINK, "Links and reparse points are not supported"
            )
        evidence = sync_evidence(str(path), source)
        if evidence is not None:
            raise StorageRootRejected(
                STORAGE_ROOT_SYNC_FOLDER, "Sync folder roots are not supported", evidence=evidence
            )
    try:
        check_path(path)
    except ValidationError as error:
        raise StorageRootRejected(STORAGE_ROOT_LINK, str(error)) from None
    return path


def _env(name: str) -> str | None:
    return os.environ.get(name)


def _onedrive_registry_folders() -> list[str]:
    if sys.platform != "win32":
        return []
    import winreg

    folders: list[str] = []
    try:
        accounts = winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\OneDrive\Accounts")
    except OSError:
        return []
    with accounts:
        for index in range(_ONEDRIVE_ACCOUNTS + 1):  # one past the cap; the check keeps 32
            try:
                name = winreg.EnumKey(accounts, index)
                with winreg.OpenKey(accounts, name) as account:
                    value, kind = winreg.QueryValueEx(account, "UserFolder")
            except OSError:
                continue
            if kind == winreg.REG_SZ and isinstance(value, str) and value:
                folders.append(value)
    return folders


def _read_limited(path: str, limit: int) -> bytes | None:
    try:
        with open(path, "rb") as handle:
            data = handle.read(limit + 1)
    except OSError:
        return None
    return None if len(data) > limit else data


def _attributes(path: str) -> int | None:
    try:
        return int(getattr(os.lstat(path), "st_file_attributes", 0))
    except OSError:
        return None


def _cloud_sync_root(path: str) -> str:
    if sys.platform != "win32":
        return "UNAVAILABLE"
    import ctypes
    from ctypes import wintypes

    # https://learn.microsoft.com/windows/win32/api/cfapi/nf-cfapi-cfgetsyncrootinfobypath
    try:
        function = ctypes.WinDLL("cldapi.dll").CfGetSyncRootInfoByPath
    except (OSError, AttributeError):
        return "UNAVAILABLE"
    function.argtypes = [
        wintypes.LPCWSTR,
        ctypes.c_int,
        ctypes.c_void_p,
        wintypes.DWORD,
        ctypes.POINTER(wintypes.DWORD),
    ]
    function.restype = ctypes.c_long
    info = ctypes.create_string_buffer(8)  # CF_SYNC_ROOT_BASIC_INFO: one LARGE_INTEGER
    returned = wintypes.DWORD(0)
    result = function(path, 0, info, 8, ctypes.byref(returned)) & 0xFFFFFFFF
    if result == 0:
        return "UNDER"
    if result == _NOT_UNDER_SYNC_ROOT:
        return "NOT_UNDER"
    return "ERROR"


def _final_path(path: str) -> str | None:
    if sys.platform != "win32":
        return None
    import ctypes
    from ctypes import wintypes

    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel32.CreateFileW
    create.argtypes = [
        wintypes.LPCWSTR,
        wintypes.DWORD,
        wintypes.DWORD,
        ctypes.c_void_p,
        wintypes.DWORD,
        wintypes.DWORD,
        wintypes.HANDLE,
    ]
    create.restype = wintypes.HANDLE
    # FILE_READ_ATTRIBUTES, share read/write/delete, OPEN_EXISTING, FILE_FLAG_BACKUP_SEMANTICS
    handle = create(path, 0x80, 0x7, None, 3, 0x02000000, None)
    if handle is None or handle == ctypes.c_void_p(-1).value:
        return None
    try:
        final = kernel32.GetFinalPathNameByHandleW
        final.argtypes = [wintypes.HANDLE, wintypes.LPWSTR, wintypes.DWORD, wintypes.DWORD]
        final.restype = wintypes.DWORD
        buffer = ctypes.create_unicode_buffer(32768)
        length = final(handle, buffer, 32768, 0)
        text = buffer.value if 0 < length < 32768 else None
    finally:
        close = kernel32.CloseHandle
        close.argtypes = [wintypes.HANDLE]
        close(handle)
    if text is None:
        return None
    if text.startswith("\\\\?\\UNC\\"):
        return "\\\\" + text[8:]
    if text.startswith("\\\\?\\"):
        return text[4:]
    return text


def _default_probe() -> SyncProbe:
    return SyncProbe(
        env=_env,
        registry_folders=_onedrive_registry_folders,
        read_file=_read_limited,
        exists=os.path.exists,
        sync_root=_cloud_sync_root,
        attributes=_attributes,
        final_path=_final_path,
    )


def safe_path(root: Path, *parts: str) -> Path:
    candidate = root
    for part in parts:
        relative = Path(part)
        if relative.is_absolute() or relative.drive or ".." in relative.parts or "\\" in part:
            raise ValidationError("Unsafe relative path")
        if ":" in part:
            raise ValidationError("Alternate streams are not supported")
        candidate /= relative
    if not candidate.is_relative_to(root):
        raise ValidationError("Path escaped root")
    check_path(candidate)
    return candidate


def mkdir(path: Path) -> None:
    check_path(path)
    path.mkdir(parents=True, exist_ok=True)
    check_path(path)


def open_file(path: Path, mode: str) -> BinaryIO:
    check_path(path)
    flags = os.O_RDONLY if mode == "rb" else os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_BINARY", 0) | getattr(os, "O_NOFOLLOW", 0)
    fd = os.open(path, flags, 0o600)
    try:
        check_path(path)
        actual, named = os.fstat(fd), path.lstat()
        if (actual.st_dev, actual.st_ino) != (named.st_dev, named.st_ino):
            raise ValidationError("File changed during open")
        if not stat.S_ISREG(actual.st_mode) or actual.st_nlink != 1:
            raise ValidationError("Unsafe file")
        return cast(BinaryIO, os.fdopen(fd, mode, buffering=0))
    except BaseException:
        os.close(fd)
        raise


def read_json(path: Path, *, limit: int = MAX_JSON_BYTES) -> dict[str, Any]:
    with open_file(path, "rb") as stream:
        return strict_json(stream.read(limit + 1), limit=limit)


def write_all(stream: BinaryIO, data: bytes) -> None:
    view = memoryview(data)
    while view:
        written = stream.write(view)
        if written is None or written <= 0:
            raise OSError("Short write")
        view = view[written:]


def sync(stream: BinaryIO) -> None:
    stream.flush()
    os.fsync(stream.fileno())


def atomic_json(path: Path, value: object) -> None:
    encoded = canonical(value) + b"\n"
    if len(encoded) > 8 * 1024 * 1024:
        raise ValidationError("Projection size limit exceeded")
    check_path(path)
    if path.exists():
        schema(read_json(path, limit=8 * 1024 * 1024))
    mkdir(path.parent)
    temporary = path.parent / (".tmp-" + uuid.uuid4().hex)
    try:
        with open_file(temporary, "xb") as stream:
            write_all(stream, encoded)
            sync(stream)
        check_path(path)
        check_path(temporary)
        os.replace(temporary, path)
        # Directory fsync is not portable to Windows. File fsync and SQLite FULL
        # do not constitute a guarantee about controller caches or power loss.
    finally:
        if temporary.exists():
            check_path(temporary)
            temporary.unlink()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def remove_tree(path: Path) -> None:
    check_path(path)
    if not path.exists():
        return
    for child in path.iterdir():
        check_path(child)
        if child.is_dir():
            remove_tree(child)
        else:
            child.unlink()
    check_path(path)
    path.rmdir()
