"""An offline CLI for the P0.1 synthetic recording core."""

from __future__ import annotations

import argparse
import json
import math
import os
import sqlite3
import stat
import time
import wave
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from recoryn import __version__


def _default_root() -> Path:
    base = os.environ.get("LOCALAPPDATA")
    return Path(base) / "Recoryn" if base else Path.home() / ".local" / "share" / "recoryn"


def _duration(value: str) -> float:
    seconds = float(value)
    if not math.isfinite(seconds) or not 0 < seconds <= 86400:
        raise argparse.ArgumentTypeError("seconds must be finite and within (0, 86400]")
    return seconds


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="recoryn",
        description="P0.1 offline recording core. simulate generates audio; no devices are opened.",
    )
    parser.add_argument("--version", action="version", version=__version__)
    parser.add_argument(
        "--root", type=Path, default=_default_root(), help="local library directory"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("gui", help="open the optional desktop; recording requires user action")
    simulate = commands.add_parser("simulate", help="record two deterministic synthetic tracks")
    simulate.add_argument("--seconds", type=_duration, default=1.0)
    listing = commands.add_parser(
        "list",
        help="list stored sessions (stdout is incomplete on a non-zero exit code)",
        description=(
            "Print stored sessions as JSON, read one keyset page at a time. "
            "stdout is incomplete whenever the exit code is non-zero."
        ),
    )
    which = listing.add_mutually_exclusive_group()
    which.add_argument(
        "--unfinished", action="store_true", help="only sessions that are not finalized"
    )
    which.add_argument(
        "--delete-pending",
        action="store_true",
        help="hidden sessions whose deletion is not complete (read only)",
    )
    # GS-P11b: keyset pages streamed one JSON line each; the default output stays one list.
    # A page cursor is bound to this command's Library, so paging happens in one command.
    listing.add_argument(
        "--page-size",
        type=_page_size,
        help="print the stored sessions as one JSON line per page of N (1-128)",
    )
    # GF-10: judged before any Library exists; the library root is never created or written.
    inventory = commands.add_parser(
        "inventory",
        help="read-only media inventory for a damaged library (no repair, no restore)",
        description=(
            "Read-only: lists the media folders as JSON lines (one per session) without "
            "opening or repairing the database. Consent, edits, transcripts, summaries and job "
            "history are not restored. While it runs, the app and other commands cannot open "
            "this library. The default check reads file sizes and the last journal record only; "
            "--verify reads all audio and journal records (about 1.2-1.6x the audio size) and "
            "takes long. stdout is incomplete whenever the exit code is non-zero."
        ),
    )
    inventory.add_argument(
        "--verify",
        action="store_true",
        help="read every audio block and journal record (slow)",
    )
    for name in ("inspect", "recover", "export", "delete", "finalize"):
        command = commands.add_parser(name)
        command.add_argument("session_id")
        if name == "export":
            command.add_argument("--output", type=Path, required=True, help="new local directory")
        if name == "delete":
            command.add_argument(
                "--retry-only",
                action="store_true",
                help="only retry an existing deletion intent; never start a new deletion",
            )
            command.add_argument(
                "--expected-generation",
                type=_generation,
                help="deletion generation shown by 'list --delete-pending' (with --retry-only)",
            )
    return parser


def _generation(value: str) -> int:
    if not value.isascii() or not value.isdigit():
        raise argparse.ArgumentTypeError("generation must be a positive integer")
    number = int(value)
    if not 0 < number <= 2**63 - 1:
        raise argparse.ArgumentTypeError("generation must be a positive integer")
    return number


def _page_size(value: str) -> int:
    if not value.isascii() or not value.isdigit() or not 1 <= int(value) <= 128:
        raise argparse.ArgumentTypeError("page size must be an integer from 1 to 128")
    return int(value)


def _arguments(argv: Sequence[str] | None) -> argparse.Namespace:
    parser = _parser()
    args = parser.parse_args(argv)
    # Rejected before any Library or ConsentStore is opened.
    if args.command == "delete" and args.expected_generation is not None and not args.retry_only:
        parser.error("--expected-generation requires --retry-only")
    if (
        args.command == "list"
        and args.page_size is not None
        and (args.unfinished or args.delete_pending)
    ):
        parser.error("--page-size pages the stored sessions only")
    return args


def _paged(args: argparse.Namespace) -> bool:
    return args.command == "list" and args.page_size is not None


def _stream_pages(library: Any, size: int) -> None:
    """One line per keyset page; memory is one page, never the whole catalog."""
    cursor = None
    page_number = 0
    while True:
        page = library.sessions_page(cursor=cursor, limit=size)
        cursor = page["next"]
        _print(
            {
                "page": page_number,
                "sessions": [
                    {"session_id": item.session_id, "state": item.state.value}
                    for item in page["sessions"]
                ],
                "catalog_version": page["catalog_version"],
                "last": cursor is None,
            }
        )
        if cursor is None:
            return
        page_number += 1


def _stream_list(library: Any) -> None:
    """The default `list` line, written one keyset page at a time (gs11 §4.1, AD-10).

    The bytes are those of ``_print`` on the whole list (same separators, key order and
    order), but memory holds one page. Nothing is written before the first page is read,
    so a first-page failure prints only the closed error line, as before. A later failure
    ends the unclosed line (never a closing bracket, so a partial list is never valid
    JSON) and the closed error line follows.
    """
    cursor = None
    opened = False
    try:
        while True:
            page = library.sessions_page(cursor=cursor)
            items = ", ".join(
                json.dumps(
                    {"session_id": item.session_id, "state": item.state.value},
                    ensure_ascii=False,
                    sort_keys=True,
                    allow_nan=False,
                )
                for item in page["sessions"]
            )
            if items:
                print(("[" if not opened else ", ") + items, end="")
                opened = True
            cursor = page["next"]
            if cursor is None:
                break
    except BaseException:
        if opened:
            try:
                print()  # end the unclosed line; the closed error line follows
            except Exception:
                pass  # e.g. a closed stdout: the original error still decides the exit
        raise
    print("]" if opened else "[]")


def _page_error_code(error: BaseException) -> str:
    """Closed code set for a session page; never the exception text."""
    from recoryn.domain import StateConflict, ValidationError

    code = error.args[0] if len(error.args) == 1 else None
    if isinstance(error, StateConflict):
        return "STALE_SESSION_VERSION" if code == "STALE_SESSION_VERSION" else "STATE_CONFLICT"
    if isinstance(error, ValidationError):
        if code == "DELETION_HISTORY_UNAVAILABLE":
            return code
    return "STORAGE_ERROR"


def _print(value: object) -> None:
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False))


def _print_flushed(value: dict[str, Any]) -> None:
    """One streamed line; flushed so each session shows as progress."""
    print(json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False), flush=True)


_REFUSAL_CODES = frozenset(
    {
        "SESSION_LIVE",
        "DELETE_PENDING",
        "STALE_SESSION_VERSION",
        "INSPECTION_UNSAFE",
        "INSPECTION_UNAVAILABLE",
    }
)


def _error_code(error: BaseException) -> str:
    """Closed code set for finalize and list --unfinished; never the exception text."""
    from recoryn.domain import StateConflict

    if isinstance(error, KeyError):
        return "NOT_FOUND"
    if isinstance(error, StateConflict):
        code = error.args[0] if len(error.args) == 1 else None
        return code if code in _REFUSAL_CODES else "STATE_CONFLICT"
    return "STORAGE_ERROR"


_DELETION_CODES = frozenset(
    {
        "DELETION_HISTORY_UNAVAILABLE",
        "DELETE_HISTORY_CONFLICT",
        "STALE_DELETE_GENERATION",
        "DELETION_METADATA_PENDING",
    }
)


def _deletion_error_code(error: BaseException) -> str:
    """Closed code set for list --delete-pending and delete --retry-only."""
    code = error.args[0] if len(error.args) == 1 else None
    if isinstance(code, str) and code in _DELETION_CODES:
        return code
    if code in ("Unsafe identifier", "Reserved identifier"):
        return "INVALID_SESSION_ID"
    return "STORAGE_ERROR"


def _retry_deletion(library: Any, session_id: str, expected: int | None) -> dict[str, Any]:
    """Retry only an existing intent; NOT_PENDING changes neither media nor consent."""
    generation = library.deletion_generation(session_id)
    if generation is None:
        return {"session_id": session_id, "state": "NOT_PENDING", "deleted": False}
    from recoryn.security import ConsentStore

    with ConsentStore(library.root / "security.sqlite") as consents:
        consents.revoke_session(session_id)
    result: dict[str, Any] = library.retry_deletion(
        session_id, expected_generation=generation if expected is None else expected
    )
    return result


def _simulate(library: Any, seconds: float) -> dict[str, Any]:
    from recoryn.app import RecordingService
    from recoryn.capture import SyntheticSource
    from recoryn.domain import AudioFormat

    formats = {"mic": AudioFormat(44100, 1), "system": AudioFormat(48000, 2)}
    service = RecordingService(library, formats)
    try:
        service.start()
        sources = {
            track: iter(
                SyntheticSource(
                    service.session_id,
                    track,
                    service.epochs[track],
                    format,
                    max(1, int(seconds * format.sample_rate)),
                    block_frames=format.sample_rate // 100,
                )
            )
            for track, format in formats.items()
        }
        while sources:
            for track in list(sources):
                try:
                    service.submit(next(sources[track]))
                except StopIteration:
                    del sources[track]
            if sources:
                time.sleep(0.01)
        result = service.stop()
        return {"session_id": service.session_id, "input": "synthetic", **result}
    finally:
        # A timed-out writer still owns storage; do not release its Library lock.
        service.join_writer()


def _output_directory(path: Path, library_root: Path) -> Path:
    if str(path).startswith(("\\\\", "//")):
        raise ValueError("Network export paths are not supported")
    absolute = path.absolute()
    for ancestor in (absolute, *absolute.parents):
        try:
            metadata = ancestor.lstat()
        except FileNotFoundError:
            continue
        if stat.S_ISLNK(metadata.st_mode) or (
            getattr(metadata, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT
        ):
            raise ValueError("Linked export paths are not supported")
    resolved = absolute.resolve()
    if resolved.is_relative_to(library_root.resolve()):
        raise ValueError("Exports must be outside the source library")
    resolved.mkdir(parents=True, exist_ok=False)
    return resolved


def _export(library: Any, session_id: str, output: Path) -> dict[str, Any]:
    from recoryn.domain import SessionState
    from recoryn.storage import verify_bundle

    session = library.get_session(session_id)
    if session.state != SessionState.FINALIZED:
        raise ValueError("Only finalized sessions can be exported")
    # Finish a pending DB projection before declaring a complete project export.
    library.write_manifest(session_id)
    chunks = library.chunks(session_id)
    grouped: dict[tuple[str, str], list[Any]] = defaultdict(list)
    for chunk in chunks:
        verified = verify_bundle(library.root / chunk.relative_path)
        if verified.sha256 != chunk.sha256:
            raise ValueError("Source bundle does not match the catalog")
        if chunk.format.sample_type not in {"s16le", "s24le", "s32le", "f32le"}:
            raise ValueError("Unsupported export PCM format")
        grouped[(chunk.track_id, chunk.epoch_id)].append(chunk)
    destination = _output_directory(output, library.root)
    files: list[dict[str, Any]] = []
    for (track, epoch), group in sorted(grouped.items()):
        # Epochs remain separate: pause and device gaps are never silently compressed.
        format = group[0].format
        if any(item.format != format for item in group):
            raise ValueError("An epoch cannot mix PCM formats")
        if sum(item.byte_count for item in group) > 0xFFFFFFFF - 36:
            raise ValueError("WAV size limit exceeded; split export is required")
        files.extend(_export_contiguous_runs(library, destination, track, epoch, group))
    manifest = {
        "schema_version": 1,
        "session_id": session_id,
        "files": files,
        "capture_health": library.capture_health(session_id),
    }
    health = manifest["capture_health"]
    if health.get("health_schema_version") == 2:
        import hashlib

        version = health["health_version"]
        digest, count, cursor = hashlib.sha256(), 0, None
        with (destination / "capture-health.jsonl").open("xb") as details:
            while True:
                page = library.capture_health_details(
                    session_id, cursor=cursor, expected_health_version=version
                )
                for row in page["rows"]:
                    payload = (
                        json.dumps(row, ensure_ascii=True, sort_keys=True, allow_nan=False) + "\n"
                    ).encode()
                    details.write(payload)
                    digest.update(payload)
                    count += 1
                cursor = page["next_cursor"]
                if cursor is None:
                    break
            details.flush()
            os.fsync(details.fileno())
        if library.capture_health(session_id).get("health_version") != version:
            raise ValueError("HEALTH_SNAPSHOT_CHANGED")
        manifest["capture_health_details"] = {
            "file": "capture-health.jsonl",
            "sha256": digest.hexdigest(),
            "rows": count,
            "health_version": version,
        }
    else:
        manifest["capture_health_details"] = {
            "available": False,
            "reason": "LEGACY_HEALTH_DETAILS_UNAVAILABLE",
        }
    # The index is the completion marker; partial outputs without it are not complete.
    with (destination / "export.json").open("x", encoding="utf-8") as index_stream:
        json.dump(manifest, index_stream, ensure_ascii=False, sort_keys=True, allow_nan=False)
        index_stream.flush()
        os.fsync(index_stream.fileno())
    return {"session_id": session_id, "files": files, "complete": True}


def _export_contiguous_runs(
    library: Any, destination: Path, track: str, epoch: str, group: list[Any]
) -> list[dict[str, Any]]:
    """Split at source discontinuities; never compress a gap into continuous WAV."""
    from contextlib import ExitStack

    format = group[0].format
    files: list[dict[str, Any]] = []
    previous: dict[str, Any] | None = None
    entry: dict[str, Any] | None = None
    audio: wave.Wave_write | None = None
    with ExitStack() as stack:
        for chunk in group:
            bundle = library.root / chunk.relative_path
            with (
                (bundle / "blocks.jsonl").open("r", encoding="utf-8") as journal,
                (bundle / "audio.pcm").open("rb") as pcm,
            ):
                for line in journal:
                    record = json.loads(line)
                    metadata = record["metadata"]
                    reason: str | None = None
                    if previous is not None:
                        contiguous = (
                            metadata["sequence"] == previous["sequence"]
                            and metadata["fragment_index"] == previous["fragment_index"] + 1
                        ) or (
                            metadata["sequence"] == previous["sequence"] + 1
                            and metadata["fragment_index"] == 0
                            and previous["fragment_index"] + 1 == previous["fragment_count"]
                        )
                        if not contiguous:
                            reason = "SEQUENCE_GAP"
                        old_position = previous.get("device_frame_position")
                        position = metadata.get("device_frame_position")
                        if (
                            old_position is not None
                            and position is not None
                            and position != old_position + previous["frame_count"]
                        ):
                            reason = "DEVICE_POSITION_GAP"
                        if set(metadata.get("flags", [])) & {
                            "DATA_DISCONTINUITY",
                            "BACKEND_DISCONTINUITY",
                            "TIMESTAMP_ERROR",
                        }:
                            reason = "BACKEND_DISCONTINUITY"
                    if audio is None or reason is not None:
                        stack.close()
                        filename = f"{track}-{epoch}"
                        if files:
                            filename += f"-part{len(files) + 1:04d}"
                        filename += ".wav"
                        stream = stack.enter_context((destination / filename).open("xb"))
                        audio = stack.enter_context(wave.open(stream, "wb"))
                        audio.setnchannels(format.channels)
                        audio.setsampwidth(
                            2
                            if format.sample_type == "f32le"
                            else format.frame_bytes // format.channels
                        )
                        audio.setframerate(format.sample_rate)
                        entry = {
                            "file": filename,
                            "track_id": track,
                            "epoch_id": epoch,
                            "frame_count": 0,
                            "source_chunks": [],
                            "source_ranges": [],
                            "gap_before": reason,
                        }
                        files.append(entry)
                    assert entry is not None
                    pcm.seek(record["offset"])
                    payload = pcm.read(record["length"])
                    if len(payload) != record["length"]:
                        raise ValueError("Source media changed during export")
                    if format.sample_type == "f32le":
                        from recoryn.app.media import _int16

                        payload = _int16(payload, format)
                    audio.writeframesraw(payload)
                    entry["source_ranges"].append(
                        {
                            "chunk_id": chunk.chunk_id,
                            "sequence": metadata["sequence"],
                            "fragment_index": metadata["fragment_index"],
                            "source_chunk_frame_start": record["offset"] // format.frame_bytes,
                            "output_frame_start": entry["frame_count"],
                            "frame_count": metadata["frame_count"],
                            "capture_mono_ns": metadata["capture_mono_ns"],
                            "device_frame_position": metadata.get("device_frame_position"),
                        }
                    )
                    entry["frame_count"] += metadata["frame_count"]
                    if chunk.chunk_id not in entry["source_chunks"]:
                        entry["source_chunks"].append(chunk.chunk_id)
                    previous = metadata
    return files


def main(argv: Sequence[str] | None = None) -> int:
    args = _arguments(argv)
    if args.command == "gui":
        try:
            from recoryn.ui import launch

            return launch(str(args.root))
        except ImportError:
            _print({"error": "DESKTOP_DEPENDENCY_MISSING", "install": "recoryn[desktop]"})
            return 1
    if args.command == "inventory":
        # Outside the shared try below: inventory prints its own closed end line on an
        # interrupt and never the shared recovery_available line (nothing to recover).
        from recoryn.app.inventory import run_inventory

        try:
            return run_inventory(args.root, verify=args.verify, emit=_print_flushed)
        except OSError:
            return 1  # stdout itself failed; no further line can be shown
    # Help/version return before optional runtime modules or storage initialization.
    from recoryn.app.storage_root import storage_root_text
    from recoryn.storage import Library
    from recoryn.storage._safe import StorageRootRejected

    deletion = (args.command == "list" and args.delete_pending) or (
        args.command == "delete" and args.retry_only
    )
    try:
        with Library(args.root) as library:
            # Library's initial deep verification belongs to this command lane.
            # The local synthetic recorder keeps its independent capture fence.
            if args.command != "simulate":
                library.check_management_history()
            if args.command == "simulate":
                result: object = _simulate(library, args.seconds)
            elif args.command == "list" and args.unfinished:
                result = library.unfinished_sessions()
            elif args.command == "list" and args.delete_pending:
                result = library.pending_deletions()
            elif args.command == "delete" and args.retry_only:
                result = _retry_deletion(library, args.session_id, args.expected_generation)
            elif _paged(args):
                _stream_pages(library, args.page_size)
                return 0
            elif args.command == "list":
                _stream_list(library)
                return 0
            elif args.command == "finalize":
                result = library.finalize_unfinished(args.session_id)
            elif args.command == "inspect":
                session = library.get_session(args.session_id)
                result = {
                    "session_id": session.session_id,
                    "state": session.state.value,
                    "state_version": session.state_version,
                    "chunks": [item.to_dict() for item in library.chunks(session.session_id)],
                    "capture_health": library.capture_health(session.session_id),
                }
            elif args.command == "recover":
                result = library.recover_session(args.session_id)
            elif args.command == "delete":
                from recoryn.security import ConsentStore

                with ConsentStore(library.root / "security.sqlite") as consents:
                    consents.revoke_session(args.session_id)
                result = library.delete_session(args.session_id)
            else:
                result = _export(library, args.session_id, args.output)
        _print(result)
        if args.command in {"recover", "finalize"} and isinstance(result, dict):
            recovery = result.get("recovery", result)
            if recovery.get("health_recovery", {}).get("status") == "DEFERRED":
                return 2
        if args.command == "delete" and args.retry_only:
            # Only a confirmed local completion is success; pending/NOT_PENDING is 2.
            confirmed = (
                isinstance(result, dict)
                and result.get("deleted") is True
                and result.get("state") == "DELETED_LOCAL"
            )
            return 0 if confirmed else 2
        return 0
    except KeyboardInterrupt:
        _print({"error": "INTERRUPTED", "recovery_available": True})
        return 130
    except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError) as error:
        # Do not persist/print exception repr: SDKs and paths may contain private data.
        payload = {"error": type(error).__name__, "message": "Operation failed; media preserved"}
        if isinstance(error, StorageRootRejected):
            # GF-14: a refused library root names its closed reason and the fixed guidance;
            # the error name stays ValidationError for machine readers.
            payload = {
                "error": "ValidationError",
                "message": "Operation failed; media preserved",
                "code": error.reason,
                "hint": storage_root_text(error.reason),
            }
            if error.evidence is not None:  # O-2: a closed kind (K1..K4), never a path
                payload["evidence"] = error.evidence
        elif deletion:
            payload["code"] = _deletion_error_code(error)
        elif _paged(args):
            payload["code"] = _page_error_code(error)
        elif args.command in {"finalize", "recover"} or (
            args.command == "list" and args.unfinished
        ):
            payload["code"] = _error_code(error)
        _print(payload)
        return 1
    except Exception as error:
        # Any other kind: one closed line, never its name, text or a traceback.
        payload = {"error": "INTERNAL_ERROR", "message": "Operation failed; media preserved"}
        if deletion:
            payload["code"] = _deletion_error_code(error)
        elif _paged(args):
            payload["code"] = _page_error_code(error)
        elif args.command in {"finalize", "recover"} or (
            args.command == "list" and args.unfinished
        ):
            payload["code"] = _error_code(error)
        _print(payload)
        return 1
