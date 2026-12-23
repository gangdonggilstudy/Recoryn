"""Derived audio Artifacts: temp-name production, one-rename publish, owned cleanup (GS-P07).

An Artifact is one folder ``sessions/<sid>/derived/<kind>-<32 hex>``. It is produced under the
temp name ``.staging-<kind>-<hex>`` and published by a single rename once its files are written,
re-read and recorded in ``artifact.json``. Rules (contract GS-P07 r3):

- Inside ``root_mutex`` only: the deletion-intent check, the ``sessions/<sid>`` stat, the one-level
  ``derived/`` and temp ``mkdir``, the active-set registration (memory) and the rename. No fsync,
  removal, callback or retry wait happens there (GI-2).
- ``sessions/<sid>`` is never created, and writes outside the mutex never create parents, so a
  removed session tree is not resurrected (GI-3).
- Cleanup removes only the producer's own temp folder, or, in a sweep that runs before a new
  production under the caller's Job lease, temp-name folders outside the active set (GI-4).
- The active set is registered before the temp ``mkdir`` in the same mutex section and released
  after the rename or the producer's own cleanup; a sweep re-checks it right before each removal
  (GI-7). It is process-wide per Library root and guarded by its own lock; the lock order is
  ``root_mutex`` -> active lock only.
- The catalog lives in the folder (``artifact.json``); there is no database table. A staging
  marker is never authoritative: the name decides the class (section 2.4).
"""

from __future__ import annotations

import hashlib
import os
import re
import threading
import time
import uuid
from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path
from typing import Any, Protocol

from recoryn.domain import StateConflict, ValidationError
from recoryn.storage._coordination import root_mutex
from recoryn.storage._safe import (
    canonical,
    check_path,
    identifier,
    open_file,
    remove_tree,
    safe_path,
    strict_json,
    sync,
    write_all,
)

SCHEMA_VERSION = 1
KINDS = ("audio", "speaker")
MARKER = "artifact.json"
STATES = ("STAGING", "PUBLISHED")
RENAME_ATTEMPTS = 3
RENAME_BACKOFF_SECONDS = 0.05
EXTRA_LIMIT = 8 * 1024 * 1024  # the atomic_json projection limit clips.json had before
CALLBACK_FAILED = "PUBLISH_CALLBACK_FAILED"

_FINAL = re.compile(r"(audio|speaker)-([0-9a-f]{32})")
_TEMP = re.compile(r"\.staging-(audio|speaker)-([0-9a-f]{32})")
_STRAY = re.compile(r"\.tmp-[0-9a-f]{32}")
_FILE = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}")
_UTC = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
_HEX64 = re.compile(r"[0-9a-f]{64}")
_KEYS = frozenset(
    {
        "schema_version",
        "artifact_id",
        "kind",
        "session_id",
        "state",
        "created_utc",
        "published_utc",
        "producer",
        "files",
    }
)
# Producer fields per kind: closed keys and types, so no free text (path, secret) can enter.
_PRODUCER: dict[str, dict[str, str]] = {
    "audio": {"max_seconds": "int", "speech_only": "bool", "snapshot_sha256": "hex"},
    "speaker": {"source_sha256": "hex", "sample_rate": "int", "channels": "int"},
}

PublishCallback = Callable[[str, str, str], None]


class _LibraryLike(Protocol):
    root: Path

    def get_session(self, session_id: str) -> Any: ...


_ACTIVE_LOCK = threading.Lock()
_ACTIVE: dict[str, set[str]] = {}
_CALLBACKS: dict[str, PublishCallback] = {}


def _key(root: Path) -> str:
    return os.path.normcase(os.path.abspath(root))


def _register(root: Path, hexid: str) -> None:
    with _ACTIVE_LOCK:
        _ACTIVE.setdefault(_key(root), set()).add(hexid)


def _release(root: Path, hexid: str) -> None:
    with _ACTIVE_LOCK:
        active = _ACTIVE.get(_key(root))
        if active is not None:
            active.discard(hexid)
            if not active:
                del _ACTIVE[_key(root)]


def _is_active(root: Path, hexid: str) -> bool:
    with _ACTIVE_LOCK:
        return hexid in _ACTIVE.get(_key(root), ())


def active_ids(root: Path) -> frozenset[str]:
    """The hex ids of productions in progress for this root (process-wide)."""
    with _ACTIVE_LOCK:
        return frozenset(_ACTIVE.get(_key(root), ()))


def set_publish_callback(root: Path, callback: PublishCallback | None) -> None:
    """The optional publication hook (G-P14), called after the rename outside root_mutex."""
    with _ACTIVE_LOCK:
        if callback is None:
            _CALLBACKS.pop(_key(root), None)
        else:
            _CALLBACKS[_key(root)] = callback


def _callback(root: Path) -> PublishCallback | None:
    with _ACTIVE_LOCK:
        return _CALLBACKS.get(_key(root))


# Seams kept as module functions so the order rules are observable and testable.
def _new_hex() -> str:
    return uuid.uuid4().hex


def _utc_now() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def _mkdir_one(path: Path) -> None:
    """Create exactly one directory level; the parent must already exist."""
    check_path(path)
    os.mkdir(path)
    check_path(path)


def _mkdir_temp(path: Path) -> None:
    _mkdir_one(path)


def _rename_dir(source: Path, target: Path) -> None:
    os.rename(source, target)


def _remove_tree(path: Path) -> None:
    remove_tree(path)


def _sleep(seconds: float) -> None:
    time.sleep(seconds)


def _file_digest(path: Path) -> tuple[int, str]:
    digest = hashlib.sha256()
    size = 0
    with open_file(path, "rb") as stream:
        while part := stream.read(256 * 1024):
            size += len(part)
            digest.update(part)
    return size, digest.hexdigest()


def _write_new(path: Path, data: bytes) -> None:
    """Create a new file in an existing folder and fsync it; never creates a parent."""
    with open_file(path, "xb") as stream:
        write_all(stream, data)
        sync(stream)


def _replace(path: Path, data: bytes) -> None:
    """Atomically replace a file in an existing folder; never creates a parent."""
    temporary = path.parent / (".tmp-" + uuid.uuid4().hex)
    try:
        _write_new(temporary, data)
        check_path(path)
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            check_path(temporary)
            temporary.unlink()


# ------------------------------------------------------------------- marker ----
def _producer(kind: str, value: object) -> None:
    if not isinstance(value, dict) or set(value) != set(_PRODUCER[kind]):
        raise ValidationError("ARTIFACT_MARKER_UNSAFE")
    for name, expected in _PRODUCER[kind].items():
        item = value[name]
        if expected == "int":
            ok = type(item) is int and 0 <= item <= 10**9
        elif expected == "bool":
            ok = type(item) is bool
        else:
            ok = isinstance(item, str) and _HEX64.fullmatch(item) is not None
        if not ok:
            raise ValidationError("ARTIFACT_MARKER_UNSAFE")


def _files(value: object, *, required: bool) -> None:
    if not isinstance(value, list) or (required and not value):
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    names: set[str] = set()
    for entry in value:
        if not isinstance(entry, dict) or set(entry) != {"name", "bytes", "sha256"}:
            raise ValidationError("ARTIFACT_MARKER_INVALID")
        name, size, sha = entry["name"], entry["bytes"], entry["sha256"]
        if not isinstance(name, str) or _FILE.fullmatch(name) is None or name == MARKER:
            raise ValidationError("ARTIFACT_MARKER_UNSAFE")
        if type(size) is not int or size < 0 or not isinstance(sha, str):
            raise ValidationError("ARTIFACT_MARKER_INVALID")
        if _HEX64.fullmatch(sha) is None or name in names:
            raise ValidationError("ARTIFACT_MARKER_INVALID")
        names.add(name)


def validate_marker(value: Mapping[str, Any]) -> None:
    """Raise ValidationError(closed code) unless value is a well-formed marker."""
    if set(value) != _KEYS:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    version = value["schema_version"]
    if type(version) is not int:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    if version != SCHEMA_VERSION:
        raise ValidationError("ARTIFACT_MARKER_VERSION")
    artifact, kind, state = value["artifact_id"], value["kind"], value["state"]
    if not isinstance(artifact, str) or not isinstance(kind, str):
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    matched = _FINAL.fullmatch(artifact)
    if matched is None or kind not in KINDS or matched.group(1) != kind:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    try:
        identifier(value["session_id"])
    except ValidationError:
        raise ValidationError("ARTIFACT_MARKER_UNSAFE") from None
    if state not in STATES:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    created, published = value["created_utc"], value["published_utc"]
    if not isinstance(created, str) or _UTC.fullmatch(created) is None:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    if state == "STAGING" and published is not None:
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    if state == "PUBLISHED" and (not isinstance(published, str) or not _UTC.fullmatch(published)):
        raise ValidationError("ARTIFACT_MARKER_INVALID")
    _producer(kind, value["producer"])
    _files(value["files"], required=state == "PUBLISHED")


def encode_marker(value: Mapping[str, Any]) -> bytes:
    validate_marker(value)
    return canonical(dict(value)) + b"\n"


def decode_marker(data: bytes, *, folder: str | None = None) -> dict[str, Any]:
    """Parse and validate a marker; folder (final or temp name) must name the same Artifact."""
    try:
        value = strict_json(data)
    except ValidationError:
        raise ValidationError("ARTIFACT_MARKER_INVALID") from None
    validate_marker(value)
    if folder is not None and value["artifact_id"] != final_name(folder):
        raise ValidationError("ARTIFACT_MARKER_ID_MISMATCH")
    return value


def final_name(folder: str) -> str | None:
    """The final Artifact name a folder name stands for (None outside the grammar)."""
    if _FINAL.fullmatch(folder):
        return folder
    matched = _TEMP.fullmatch(folder)
    return f"{matched.group(1)}-{matched.group(2)}" if matched else None


# --------------------------------------------------------------- production ----
@dataclass(frozen=True)
class PublishResult:
    artifact_id: str
    path: Path
    published_utc: str
    files: tuple[dict[str, Any], ...]
    callback_error: str | None = None


@dataclass(frozen=True)
class SweepResult:
    """Temp folders a sweep removed, and those it left with the error class name.

    A left folder is the next sweep's work; a sweep never fails the production after it.
    """

    removed: tuple[str, ...] = ()
    failed: tuple[tuple[str, str], ...] = ()


@dataclass
class Production:
    """One Artifact being produced under its temp name (contract section 2.2 steps 2-7)."""

    library: _LibraryLike
    session_id: str
    kind: str
    hexid: str
    path: Path
    producer: dict[str, Any]
    created_utc: str
    sweep: SweepResult = field(default_factory=SweepResult)
    _closed: bool = field(default=False, init=False)

    @property
    def artifact_id(self) -> str:
        return f"{self.kind}-{self.hexid}"

    @property
    def final_path(self) -> Path:
        return self.path.parent / self.artifact_id

    def _marker(self, state: str, published: str | None, files: list[dict[str, Any]]) -> bytes:
        return encode_marker(
            {
                "schema_version": SCHEMA_VERSION,
                "artifact_id": self.artifact_id,
                "kind": self.kind,
                "session_id": self.session_id,
                "state": state,
                "created_utc": self.created_utc,
                "published_utc": published,
                "producer": self.producer,
                "files": files,
            }
        )

    def _data_names(self) -> list[str]:
        return sorted(
            item.name
            for item in self.path.iterdir()
            if item.name != MARKER and not _STRAY.fullmatch(item.name)
        )

    def publish(
        self,
        *,
        extras: Mapping[str, object] | None = None,
        expected: Mapping[str, str] | None = None,
    ) -> PublishResult:
        """Steps 4-7: verify, write extras and the PUBLISHED marker, rename once, release."""
        if self._closed:
            raise StateConflict("ARTIFACT_PRODUCTION_CLOSED")
        try:
            files = _verify_files(self.path, self._data_names(), expected or {})
            for name, value in (extras or {}).items():
                if _FILE.fullmatch(name) is None or name == MARKER:
                    raise ValidationError("ARTIFACT_MARKER_UNSAFE")
                data = canonical(value) + b"\n"
                if len(data) > EXTRA_LIMIT:
                    raise ValidationError("Projection size limit exceeded")
                _write_new(safe_path(self.path, name), data)
                files.append(
                    {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                )
            files.sort(key=lambda entry: str(entry["name"]))
            published = _utc_now()
            _replace(safe_path(self.path, MARKER), self._marker("PUBLISHED", published, files))
            self._rename()
        except BaseException:
            self.abort()
            raise
        self._closed = True
        _release(self.library.root, self.hexid)
        callback_error = None
        callback = _callback(self.library.root)
        if callback is not None:
            try:
                callback(self.session_id, self.artifact_id, published)
            except Exception:
                callback_error = CALLBACK_FAILED
        return PublishResult(
            self.artifact_id, self.final_path, published, tuple(files), callback_error
        )

    def _rename(self) -> None:
        last: OSError | None = None
        for attempt in range(RENAME_ATTEMPTS):
            if attempt:
                _sleep(RENAME_BACKOFF_SECONDS)  # outside root_mutex
            with root_mutex(self.library.root):
                self.library.get_session(self.session_id)  # deletion intent, again
                check_path(self.final_path)
                if self.final_path.exists():
                    raise StateConflict("ARTIFACT_EXISTS")
                try:
                    _rename_dir(self.path, self.final_path)
                    return
                except PermissionError as exc:  # a transient Windows lock: retry outside
                    last = exc
        assert last is not None
        raise last

    def abort(self) -> None:
        """Remove this producer's own temp folder (outside root_mutex) and release it."""
        if self._closed:
            return
        self._closed = True
        try:
            if _owned(self.path, self.artifact_id):
                _remove_tree(self.path)
        except Exception:
            pass  # the original error wins; a left folder is a later sweep's work
        finally:
            _release(self.library.root, self.hexid)


def _owned(path: Path, artifact_id: str) -> bool:
    """A valid marker must name this Artifact; else the producer's own path suffices.

    A marker the producer could not finish writing reads as damaged; the folder is still the
    producer's own registered temp path, so it is removed.
    """
    check_path(path)
    if not path.exists():
        return False
    marker = path / MARKER
    if not marker.exists():
        return True
    try:
        value = strict_json(_read_marker(marker))
    except ValidationError:
        return True
    return bool(value.get("artifact_id") == artifact_id)


def _read_marker(path: Path) -> bytes:
    with open_file(path, "rb") as stream:
        return stream.read(64 * 1024 + 1)


def _verify_files(
    folder: Path, names: Iterable[str], expected: Mapping[str, str]
) -> list[dict[str, Any]]:
    """Step 4: re-read every data file and fix its bytes and sha256."""
    files: list[dict[str, Any]] = []
    names = list(names)
    if not set(expected) <= set(names):
        raise ValidationError("DERIVED_VERIFY_MISMATCH")
    for name in names:
        if _FILE.fullmatch(name) is None:
            raise ValidationError("ARTIFACT_MARKER_UNSAFE")
        size, sha = _file_digest(safe_path(folder, name))
        if name in expected and expected[name] != sha:
            raise ValidationError("DERIVED_VERIFY_MISMATCH")
        files.append({"name": name, "bytes": size, "sha256": sha})
    return files


def begin(
    library: _LibraryLike,
    session_id: str,
    kind: str,
    *,
    producer: Mapping[str, Any],
    lease: object | None = None,
) -> Production:
    """Steps 1-2. lease: a token the caller passes only while it holds the session Job lease."""
    identifier(session_id)
    if kind not in KINDS:
        raise ValidationError("ARTIFACT_KIND")
    _producer(kind, dict(producer))
    swept = SweepResult()
    if lease is not None:
        try:
            swept = sweep(library.root, session_id)
        except (OSError, ValidationError) as error:  # the listing itself; step 1 re-checks
            swept = SweepResult(failed=(("", type(error).__name__),))
    hexid = _new_hex()
    session_dir = safe_path(library.root, "sessions", session_id)
    derived = safe_path(session_dir, "derived")
    temp = safe_path(derived, f".staging-{kind}-{hexid}")
    registered = False
    try:
        with root_mutex(library.root):
            library.get_session(session_id)  # deletion intent
            if not session_dir.is_dir():
                raise StateConflict("SESSION_TREE_MISSING")  # never create sessions/<sid>
            if not derived.is_dir():
                _mkdir_one(derived)
            _register(library.root, hexid)  # before the temp mkdir (GI-7)
            registered = True
            _mkdir_temp(temp)
    except BaseException:
        if registered:
            _release(library.root, hexid)  # outside root_mutex
        raise
    production = Production(
        library, session_id, kind, hexid, temp, dict(producer), _utc_now(), swept
    )
    try:
        _write_new(safe_path(temp, MARKER), production._marker("STAGING", None, []))
    except BaseException:
        production.abort()
        raise
    return production


# ---------------------------------------------------------------- catalog ----
def _derived_dir(root: Path, session_id: str) -> Path:
    identifier(session_id)
    return safe_path(root, "sessions", session_id, "derived")


def _is_link(path: Path) -> bool:
    try:
        check_path(path)
    except ValidationError:
        return True
    return False


def sweep(root: Path, session_id: str) -> SweepResult:
    """Remove this session's temp-name folders outside the active set (never under root_mutex).

    Call it only under the session Job lease, right before a new production. Only temp-name
    directories are targets: files and other entries stay UNKNOWN, links and reparse points
    are skipped. An entry already gone counts as removed. A removal that fails (a lock, a link
    inside) is recorded with its error class name and left to the next sweep.
    """
    derived = _derived_dir(root, session_id)
    if not derived.is_dir():
        return SweepResult()
    removed: list[str] = []
    failed: list[tuple[str, str]] = []
    for name in sorted(item.name for item in derived.iterdir()):
        matched = _TEMP.fullmatch(name)
        if matched is None:
            continue
        path = derived / name
        try:  # every per-entry check and the removal: one entry's error never stops the rest
            if not path.is_dir():
                continue  # a temp-name file is not a temp folder: it stays UNKNOWN
            if _is_link(path) or _is_active(root, matched.group(2)):
                continue  # re-checked right before the removal (GI-7)
            _remove_tree(path)
        except FileNotFoundError:
            pass  # already gone: removed
        except (OSError, ValidationError) as error:
            failed.append((name, type(error).__name__))  # left for the next sweep
            continue
        removed.append(name)
    return SweepResult(tuple(removed), tuple(failed))


def _folder_files(path: Path) -> tuple[dict[str, tuple[int, str]], int, int, bool]:
    """Data files name -> (bytes, sha256), stray temp count, total bytes, unsafe entry seen."""
    data: dict[str, tuple[int, str]] = {}
    strays = total = 0
    unsafe = False
    for item in sorted(path.iterdir(), key=lambda entry: entry.name):
        if _is_link(item) or not item.is_file():
            unsafe = True
            continue
        size = item.stat().st_size
        total += size
        if item.name == MARKER:
            continue
        if _STRAY.fullmatch(item.name):
            strays += 1
            continue
        data[item.name] = _file_digest(item)
    return data, strays, total, unsafe


def _classify(root: Path, path: Path) -> dict[str, Any]:
    name = path.name
    entry: dict[str, Any] = {
        "name": name,
        "artifact_id": final_name(name),
        "kind": None,
        "state": "UNKNOWN",
        "marker": None,
        "active": None,
        "legacy_complete": None,
        "created_utc": None,
        "published_utc": None,
        "bytes": 0,
        "stray_temp": 0,
    }
    if _is_link(path) or not path.is_dir():
        return entry
    final, temp = _FINAL.fullmatch(name), _TEMP.fullmatch(name)
    if final is None and temp is None:
        return entry
    files, strays, total, unsafe = _folder_files(path)
    entry.update(bytes=total, stray_temp=strays)
    marker: dict[str, Any] | None = None
    damaged = False
    if (path / MARKER).exists():
        try:
            marker = decode_marker(_read_marker(path / MARKER), folder=name)
        except ValidationError:
            damaged = True
    if temp is not None:
        entry.update(kind=temp.group(1), state="STAGING", active=_is_active(root, temp.group(2)))
        entry["marker"] = "damaged" if damaged else marker["state"] if marker else "none"
        if marker is not None:
            entry["created_utc"] = marker["created_utc"]
        return entry
    assert final is not None
    entry["kind"] = final.group(1)
    if unsafe:
        return entry  # a link, folder or special file inside a final name
    if marker is None and not damaged:
        entry["state"] = "LEGACY"
        if final.group(1) == "audio":
            entry["legacy_complete"] = "clips.json" in files
        return entry
    if marker is None or marker["state"] != "PUBLISHED":
        return entry  # final name + damaged/future/STAGING marker
    listed = {item["name"]: (item["bytes"], item["sha256"]) for item in marker["files"]}
    if listed != files:
        return entry  # final name + files mismatch
    entry.update(
        state="PUBLISHED",
        marker="PUBLISHED",
        created_utc=marker["created_utc"],
        published_utc=marker["published_utc"],
    )
    return entry


def list_artifacts(root: Path, session_id: str) -> list[dict[str, Any]]:
    """Read-only classification of every entry of the session's derived folder."""
    derived = _derived_dir(root, session_id)
    if not derived.is_dir():
        return []
    return [_classify(root, item) for item in sorted(derived.iterdir(), key=lambda p: p.name)]


def remove_artifact(root: Path, session_id: str, artifact_id: str) -> None:
    """Remove one PUBLISHED Artifact after identity checks, outside root_mutex (G-P14 primitive)."""
    if _FINAL.fullmatch(artifact_id) is None:
        raise StateConflict("ARTIFACT_NOT_REMOVABLE")
    path = safe_path(_derived_dir(root, session_id), artifact_id)
    if _classify(root, path)["state"] != "PUBLISHED":
        raise StateConflict("ARTIFACT_NOT_REMOVABLE")
    _remove_tree(path)
