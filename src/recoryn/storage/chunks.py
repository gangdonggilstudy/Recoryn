"""Immutable PCM bundles with canonical checksummed JSONL recovery prefixes."""

from __future__ import annotations

import hashlib
import os
import threading
import uuid
import weakref
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any, BinaryIO

from recoryn.domain import AudioFormat, PCMBlock, ValidationError

from ._coordination import (
    ProducerKind,
    _birth_close,
    _birth_finish,
    _birth_open,
    _BirthScope,
    check_write_allowed,
    retry_sealed_read,
    write_fence,
    write_generation,
)
from ._safe import (
    MAX_BLOCK_BYTES,
    MAX_CHUNK_BYTES,
    MAX_JSON_BYTES,
    MAX_RECORDS,
    canonical,
    check_path,
    digest,
    identifier,
    integer,
    mkdir,
    open_file,
    read_json,
    root_path,
    safe_path,
    schema,
    sha256,
    strict_json,
    sync,
    write_all,
)

_writers: weakref.WeakSet[ChunkWriter] = weakref.WeakSet()
_writers_lock = threading.Lock()

# DEF-WRITER-THROUGHPUT W1 (decisions-r4): the most audio, per track, one batched write may
# carry (k_max). The consumer reads it at each take, so tests may patch it (0 = one packet).
# On a power loss the audio written but not yet fsynced is at most this much per track.
WRITE_BATCH_MS = 100


def has_active_writer(root: Path, session_id: str) -> bool:
    """An open writer, or one sealing until its catalog registration is released."""
    with _writers_lock:
        return any(
            w.root == root
            and w.session_id == session_id
            and (w._pcm is not None or w._sealing or w._seal_in_progress)
            for w in _writers
        )


@dataclass(frozen=True)
class ChunkDescriptor:
    session_id: str
    track_id: str
    epoch_id: str
    chunk_id: str
    format: AudioFormat
    frame_count: int
    byte_count: int
    relative_path: str
    sha256: str
    first_sequence: int
    last_sequence: int
    block_count: int

    def __post_init__(self) -> None:
        if not isinstance(self.format, AudioFormat):
            raise ValidationError("Descriptor format must be AudioFormat")
        for value in (self.session_id, self.track_id, self.epoch_id, self.chunk_id):
            identifier(value)
        integer(self.frame_count, minimum=1)
        integer(self.byte_count, minimum=1)
        integer(self.first_sequence)
        integer(self.last_sequence)
        integer(self.block_count, minimum=1)
        digest(self.sha256)
        expected = (
            f"sessions/{self.session_id}/tracks/{self.track_id}/{self.epoch_id}/{self.chunk_id}"
        )
        if self.relative_path != expected or self.last_sequence < self.first_sequence:
            raise ValidationError("Invalid descriptor identity/range")
        if self.byte_count != self.frame_count * self.format.frame_bytes:
            raise ValidationError("Descriptor frame size mismatch")
        if self.byte_count > MAX_CHUNK_BYTES or self.block_count > MAX_RECORDS:
            raise ValidationError("Descriptor size limit exceeded")

    def to_dict(self) -> dict[str, Any]:
        return {
            "schema_version": 1,
            "session_id": self.session_id,
            "track_id": self.track_id,
            "epoch_id": self.epoch_id,
            "chunk_id": self.chunk_id,
            "format": self.format.to_dict(),
            "frame_count": self.frame_count,
            "byte_count": self.byte_count,
            "relative_path": self.relative_path,
            "sha256": self.sha256,
            "first_sequence": self.first_sequence,
            "last_sequence": self.last_sequence,
            "block_count": self.block_count,
        }

    @classmethod
    def from_dict(cls, value: dict[str, Any]) -> ChunkDescriptor:
        schema(value)
        expected = {
            "schema_version",
            "session_id",
            "track_id",
            "epoch_id",
            "chunk_id",
            "format",
            "frame_count",
            "byte_count",
            "relative_path",
            "sha256",
            "first_sequence",
            "last_sequence",
            "block_count",
        }
        if set(value) != expected or not isinstance(value["format"], dict):
            raise ValidationError("Invalid descriptor fields")
        if not isinstance(value["relative_path"], str):
            raise ValidationError("Invalid descriptor path")
        return cls(
            identifier(value["session_id"]),
            identifier(value["track_id"]),
            identifier(value["epoch_id"]),
            identifier(value["chunk_id"]),
            AudioFormat.from_dict(value["format"]),
            integer(value["frame_count"], minimum=1),
            integer(value["byte_count"], minimum=1),
            value["relative_path"],
            digest(value["sha256"]),
            integer(value["first_sequence"]),
            integer(value["last_sequence"]),
            integer(value["block_count"], minimum=1),
        )


def _next(previous: PCMBlock | None, block: PCMBlock) -> None:
    if previous is None:
        if block.fragment_index != 0:
            raise ValidationError("Prefix must start at first fragment")
        return
    if (block.session_id, block.track_id, block.epoch_id, block.format) != (
        previous.session_id,
        previous.track_id,
        previous.epoch_id,
        previous.format,
    ):
        raise ValidationError("Mixed journal identity or format")
    if block.sequence == previous.sequence:
        if (
            block.fragment_count != previous.fragment_count
            or block.fragment_index != previous.fragment_index + 1
        ):
            raise ValidationError("Duplicate or discontinuous fragment")
    elif (
        block.sequence < previous.sequence
        or block.fragment_index != 0
        or previous.fragment_index + 1 != previous.fragment_count
    ):
        raise ValidationError("Invalid block sequence/fragment boundary")


@dataclass(frozen=True)
class JournalPrefix:
    blocks: tuple[dict[str, Any], ...]
    byte_count: int
    frame_count: int
    sha256: str
    complete: bool
    first_sequence: int
    last_sequence: int


def scan_prefix(path: Path, *, strict: bool = False) -> JournalPrefix:
    check_path(path)
    records: list[dict[str, Any]] = []
    byte_count = frame_count = 0
    previous: PCMBlock | None = None
    content_hash = hashlib.sha256()
    complete = True
    packet_count = packet_bytes = packet_frames = 0
    packet_hash = content_hash.copy()
    with (
        open_file(path / "audio.pcm", "rb") as pcm,
        open_file(path / "blocks.jsonl", "rb") as journal,
    ):
        while True:
            line = journal.readline(MAX_JSON_BYTES + 1)
            if not line:
                break
            try:
                if not line.endswith(b"\n") or len(records) >= MAX_RECORDS:
                    raise ValidationError("Torn or oversized journal")
                record = strict_json(line)
                if set(record) != {
                    "schema_version",
                    "metadata",
                    "offset",
                    "length",
                    "payload_sha256",
                    "record_sha256",
                }:
                    raise ValidationError("Invalid journal fields")
                schema(record)
                checksum = digest(record["record_sha256"])
                unhashed = {key: value for key, value in record.items() if key != "record_sha256"}
                if sha256(canonical(unhashed)) != checksum:
                    raise ValidationError("Journal checksum mismatch")
                offset, length = integer(record["offset"]), integer(record["length"], minimum=1)
                if (
                    offset != byte_count
                    or length > MAX_BLOCK_BYTES
                    or offset + length > MAX_CHUNK_BYTES
                ):
                    raise ValidationError("Invalid PCM range")
                payload = pcm.read(length)
                if len(payload) != length or sha256(payload) != digest(record["payload_sha256"]):
                    raise ValidationError("PCM checksum/length mismatch")
                if not isinstance(record["metadata"], dict):
                    raise ValidationError("Invalid block metadata")
                block = PCMBlock.from_metadata(record["metadata"], payload)
                if record["metadata"] != block.to_metadata():
                    raise ValidationError("Noncanonical block metadata")
                _next(previous, block)
                previous = block
                content_hash.update(payload)
                byte_count += length
                frame_count += block.frame_count
                records.append(record)
                if block.fragment_index + 1 == block.fragment_count:
                    packet_count, packet_bytes, packet_frames = (
                        len(records),
                        byte_count,
                        frame_count,
                    )
                    packet_hash = content_hash.copy()
            except (ValueError, KeyError, TypeError) as exc:
                if strict:
                    raise ValidationError("Invalid journal record") from exc
                complete = False
                break
        if os.fstat(pcm.fileno()).st_size != byte_count:
            complete = False
        if strict and not complete:
            raise ValidationError("Unjournaled PCM tail")
    if previous is not None and previous.fragment_index + 1 != previous.fragment_count:
        if strict:
            raise ValidationError("Incomplete final packet fragments")
        complete = False
        records = records[:packet_count]
        byte_count, frame_count, content_hash = packet_bytes, packet_frames, packet_hash
    if not records:
        raise ValidationError("No verified prefix")
    return JournalPrefix(
        tuple(records),
        byte_count,
        frame_count,
        content_hash.hexdigest(),
        complete,
        records[0]["metadata"]["sequence"],
        records[-1]["metadata"]["sequence"],
    )


def verify_bundle(path: Path) -> ChunkDescriptor:
    path = root_path(path)
    return _verified(path, path)


def _verified(path: Path, location: Path) -> ChunkDescriptor:
    """Full journal verification of the bundle at path as if it lived at location."""
    descriptor = ChunkDescriptor.from_dict(read_json(path / "descriptor.json"))
    prefix = scan_prefix(path, strict=True)
    if (
        prefix.byte_count,
        prefix.frame_count,
        prefix.sha256,
        len(prefix.blocks),
        prefix.first_sequence,
        prefix.last_sequence,
    ) != (
        descriptor.byte_count,
        descriptor.frame_count,
        descriptor.sha256,
        descriptor.block_count,
        descriptor.first_sequence,
        descriptor.last_sequence,
    ):
        raise ValidationError("Descriptor does not match journal")
    first = prefix.blocks[0]["metadata"]
    if (first["session_id"], first["track_id"], first["epoch_id"], first["format"]) != (
        descriptor.session_id,
        descriptor.track_id,
        descriptor.epoch_id,
        descriptor.format.to_dict(),
    ):
        raise ValidationError("Descriptor identity mismatch")
    # A copied descriptor cannot redirect registration to another bundle path.
    if tuple(location.parts[-6:]) != tuple(Path(descriptor.relative_path).parts):
        raise ValidationError("Bundle location does not match identity")
    return descriptor


# Capabilities issued by a sealing ChunkWriter of this process. A SealedChunk is
# accepted only if it is this exact registered object, so neither a descriptor nor
# a copied object can stand in for a chunk this process verified and published.
_issued: weakref.WeakSet[SealedChunk] = weakref.WeakSet()


class SealedChunk:
    """A chunk this process verified once and published; its writer stays active.

    The writer counts as active (deletion waits) until release(), so a caller can
    register the chunk in the catalog before a delete may remove it. The descriptor
    is read-only and bound to the writer that issued it (G15R-01): a capability whose
    descriptor no longer is that writer's sealed descriptor is no longer issued.
    """

    __slots__ = ("__weakref__", "_writer", "_descriptor")

    def __init__(self, writer: ChunkWriter, descriptor: ChunkDescriptor) -> None:
        self._writer = writer
        self._descriptor = descriptor

    @property
    def descriptor(self) -> ChunkDescriptor:
        return self._descriptor

    def release(self) -> None:
        self._writer._release(self)


def _bound(candidate: object) -> bool:
    """Caller holds _writers_lock: a live capability still bound to its own bundle."""
    return (
        type(candidate) is SealedChunk
        and candidate in _issued
        and candidate._writer._capability is candidate
        and candidate._descriptor is candidate._writer._sealed
    )


def is_issued(candidate: object) -> bool:
    """True only for a live capability returned by ChunkWriter.seal_chunk here."""
    with _writers_lock:
        return _bound(candidate)


def issued_descriptor(candidate: object, root: Path) -> ChunkDescriptor | None:
    """The sealed descriptor of a live capability issued here for root; None otherwise.

    It is the descriptor the writer verified and published, never a value a caller
    put on the capability, so skipping re-verification covers that one bundle only.
    """
    with _writers_lock:
        if type(candidate) is SealedChunk and _bound(candidate) and candidate._writer.root == root:
            return candidate._writer._sealed
    return None


class ChunkWriter:
    def __init__(self, root: Path, first_block: PCMBlock, chunk_id: str | None = None) -> None:
        self.root = root_path(root)
        self.session_id = identifier(first_block.session_id)
        self.track_id = identifier(first_block.track_id)
        self.epoch_id = identifier(first_block.epoch_id)
        self.chunk_id = identifier(chunk_id if chunk_id is not None else uuid.uuid4().hex)
        self.format = first_block.format
        self.relative_path = (
            f"sessions/{self.session_id}/tracks/{self.track_id}/{self.epoch_id}/{self.chunk_id}"
        )
        self.staging_path = safe_path(
            self.root, f"sessions/{self.session_id}/staging/{self.chunk_id}"
        )
        self.path = safe_path(self.root, self.relative_path)
        self._pcm: BinaryIO | None = None
        self._journal: BinaryIO | None = None
        self._previous: PCMBlock | None = None
        self._frames = self._bytes = self._count = 0
        self._first_sequence = first_block.sequence
        self._hash = hashlib.sha256()
        self._closed = False
        self._files_closed = False  # set only after _close_files' close calls returned
        self._failed = False
        # Serialize this writer across sync/close; never wait for it under root.
        self._operation_lock = threading.RLock()
        self._closing = False
        # SEALING: from seal start until release() after registration, or failure.
        self._sealing = False
        self._seal_in_progress = False
        self._held = False
        self._capability: SealedChunk | None = None
        self._sealed: ChunkDescriptor | None = None  # what the capability vouches for
        # G09a a-2b1: after BASE's own argument checks (their codes come first) and before the
        # first file effect, the writer's birth holds the library root's directory use until
        # the sealed chunk is released or the writer is aborted.
        self._resource: _BirthScope | None = _birth_open(
            ProducerKind.CHUNK_WRITER, self.root, "chunk_writer"
        )
        try:
            _birth_finish(self._resource)
        except BaseException:
            self._retire_resource()
            raise

    def _retire_resource(self) -> None:
        # One winner takes the scope (abort and unhold may both get here); the close runs unlocked.
        with _writers_lock:
            scope, self._resource = self._resource, None
        _birth_close(scope)

    def _open(self) -> None:
        self._check_media_write()
        if self.path.exists() or self.staging_path.exists():
            raise FileExistsError("Chunk identity already exists")
        mkdir(self.staging_path.parent)
        self.staging_path.mkdir()
        try:
            self._pcm = open_file(self.staging_path / "audio.pcm", "xb")
            self._journal = open_file(self.staging_path / "blocks.jsonl", "xb")
        finally:
            # Even a partially opened pair stays active until out-of-root cleanup.
            with _writers_lock:
                if self._pcm is not None or self._journal is not None:
                    _writers.add(self)

    def append(self, block: PCMBlock) -> None:
        self.append_batch((block,))

    def append_batch(self, blocks: Sequence[PCMBlock]) -> None:
        """DEF-WRITER-THROUGHPUT W1: the consumer's one write entry. Each block is validated
        and gets the same record as a single append; the batch is written with one fence,
        payload write and fsync, then one fence, journal write and fsync. A block that fails
        validation ends the batch: the blocks before it are written, then its error is raised
        (the result of appending them one by one)."""
        with self._operation_lock:
            batch = tuple(blocks)
            if not batch:
                return
            if self._closed or self._failed or self._closing:
                with write_fence(self.root, self.session_id):
                    check_write_allowed(self.root, self.session_id)
                raise ValueError("Writer is closed or failed")
            prepared: list[tuple[PCMBlock, bytes]] = []
            digest = self._hash.copy()
            previous, offset, count = self._previous, self._bytes, self._count
            failure: BaseException | None = None
            for block in batch:
                try:
                    encoded = self._prepare_block(block, previous, offset, count)
                except BaseException as error:
                    failure = error
                    break
                prepared.append((block, encoded))
                digest.update(block.payload)
                previous, offset, count = block, offset + len(block.payload), count + 1
            if prepared:
                self._write_batch(prepared, digest)
            if failure is not None:
                raise failure

    def _check_media_write(self) -> None:
        """Root held: every actual media write, including private recovery paths."""
        check_write_allowed(self.root, self.session_id)
        if self._closing:
            raise ValueError("Writer is closing")

    def _check_media_continuation(self, generation: tuple[object, int] | None) -> None:
        """Root held: same append, with no new intent published since admission."""
        if generation is None or write_generation(self.root) != generation:
            self._check_media_write()
        elif self._closing:
            raise ValueError("Writer is closing")

    def _prepare_block(
        self, block: PCMBlock, previous: PCMBlock | None, offset: int, count: int
    ) -> bytes:
        """One block's checks and journal record, as for a single append (no I/O)."""
        if (block.session_id, block.track_id, block.epoch_id, block.format) != (
            self.session_id,
            self.track_id,
            self.epoch_id,
            self.format,
        ):
            raise ValidationError("Writer identity mismatch")
        _next(previous, block)
        if (
            not 0 < len(block.payload) <= MAX_BLOCK_BYTES
            or offset + len(block.payload) > MAX_CHUNK_BYTES
            or count >= MAX_RECORDS
        ):
            raise ValidationError("Chunk size limit exceeded")
        record = {
            "schema_version": 1,
            "metadata": block.to_metadata(),
            "offset": offset,
            "length": len(block.payload),
            "payload_sha256": sha256(block.payload),
        }
        record["record_sha256"] = sha256(canonical(record))
        encoded = canonical(record) + b"\n"
        if len(encoded) > MAX_JSON_BYTES:
            raise ValidationError("Journal size limit exceeded")
        return encoded

    def _write_batch(self, prepared: list[tuple[PCMBlock, bytes]], digest: Any) -> None:
        """Payload write -> payload fsync -> journal write -> journal fsync, once per batch."""
        started = False
        try:
            with write_fence(self.root, self.session_id):
                self._check_media_write()
                generation = write_generation(self.root)
                started = True
                if self._pcm is None:
                    self._open()
                assert self._pcm is not None and self._journal is not None
                write_all(self._pcm, b"".join(block.payload for block, _ in prepared))
            # open_file supplies unbuffered FileIO: sync adds no new logical bytes.
            sync(self._pcm)
            with write_fence(self.root, self.session_id, generation=generation):
                self._check_media_continuation(generation)
                write_all(self._journal, b"".join(encoded for _, encoded in prepared))
            sync(self._journal)
            with write_fence(self.root, self.session_id, generation=generation):
                self._check_media_continuation(generation)
                self._hash = digest
                if self._count == 0:
                    self._first_sequence = prepared[0][0].sequence
                self._frames += sum(block.frame_count for block, _ in prepared)
                self._bytes += sum(len(block.payload) for block, _ in prepared)
                self._count += len(prepared)
                self._previous = prepared[-1][0]
        except BaseException:
            # An admission refusal before any I/O leaves the already confirmed
            # prefix usable after an explicit authority repair. Once I/O starts,
            # only recovery may adopt its possibly incomplete tail.
            if started:
                self._failed = True
                self._cleanup_failure()
            raise

    def _sync_streams(self) -> None:
        """Operation lock held, root/registry/gate released; payload always first."""
        assert self._pcm is not None and self._journal is not None
        sync(self._pcm)
        sync(self._journal)

    def _sync(self) -> None:
        """Confirm the strict writer's current cut before sealing or a checkpoint."""
        with self._operation_lock:
            if self._closing or self._failed:
                raise ValueError("Writer is closing or failed")
            if self._sealed is not None:
                return  # the immutable published cut was already confirmed
            if self._closed:
                raise ValueError("Writer is closed")
            if self._pcm is None:
                return
            try:
                with write_fence(self.root, self.session_id):
                    self._check_media_write()
                self._sync_streams()
                with write_fence(self.root, self.session_id):
                    self._check_media_write()
            except BaseException:
                self._failed = True
                self._cleanup_failure()
                raise

    def seal(self) -> ChunkDescriptor:
        """Seal and publish.

        The writer is inactive again when this returns, unless the owner called
        hold() first: then it stays active, with its capability, until unhold().
        """
        with self._operation_lock:
            sealed = self.seal_chunk()
            if not self._held:
                sealed.release()
            return sealed.descriptor

    def hold(self) -> None:
        """Keep this writer active across seal() until unhold() (catalog handoff)."""
        with _writers_lock:
            self._held = True

    def unhold(self) -> None:
        with _writers_lock:
            self._held = False
            sealed = self._capability
            if sealed is None and self._closed and not self._seal_in_progress:
                self._sealing = False
            # _closed is set before the streams are closed; a close still running keeps the use,
            # and its operation retires it once done (abort sees held False, a seal releases).
            retire = sealed is None and self._files_closed and not self._seal_in_progress
        if sealed is not None:
            sealed.release()
        elif retire:
            # An abort or a failed seal while held deferred the retire to here; without it the
            # library root's use would outlive the writer until the process ends.
            self._retire_resource()

    @property
    def capability(self) -> SealedChunk | None:
        """The live SealedChunk of a held, sealed writer; None otherwise."""
        with _writers_lock:
            return self._capability

    def seal_chunk(self) -> SealedChunk:
        """Verify outside the root mutex, then publish in a short critical section.

        Root guards the SEALING transition, descriptor bytes, mkdir and rename.
        All fsync/verification runs outside it with the operation lock held, so
        abort cannot close a syncing handle and deletion still sees an active writer.
        """
        with self._operation_lock:
            with write_fence(self.root, self.session_id):
                self._check_media_write()
                self._check_sealable()
                with _writers_lock:
                    self._sealing = True
                    self._seal_in_progress = True
            try:
                descriptor = self._prepare()
                with write_fence(self.root, self.session_id):
                    # A deletion while syncing/verifying wins before publication.
                    self._check_media_write()
                    self._publish()
                    sealed = SealedChunk(self, descriptor)
                    with _writers_lock:
                        self._sealed = descriptor
                        self._capability = sealed
                        _issued.add(sealed)
                return sealed
            except BaseException:
                self._failed = True
                self._cleanup_failure()
                raise
            finally:
                with _writers_lock:
                    self._seal_in_progress = False
                    if self._capability is None and not self._held:
                        self._sealing = False

    def _release(self, sealed: SealedChunk) -> None:
        with _writers_lock:
            released = self._capability is sealed
            if released:
                self._capability = None
                _issued.discard(sealed)
                self._sealing = False
        if released:
            self._retire_resource()

    def _cleanup_failure(self) -> None:
        """Keep the original storage/fence error primary even if cleanup also fails."""
        try:
            self._abort()
        except OSError:
            pass

    def _check_sealable(self) -> None:
        if self._closed or self._failed or self._previous is None:
            raise ValueError("Cannot seal empty, closed or failed writer")
        if self._previous.fragment_index + 1 != self._previous.fragment_count:
            raise ValidationError("Cannot seal incomplete packet fragments")

    def _prepare(self) -> ChunkDescriptor:
        """Sync/verify outside root; guard descriptor creation and logical bytes."""
        assert self._previous is not None
        descriptor = ChunkDescriptor(
            self.session_id,
            self.track_id,
            self.epoch_id,
            self.chunk_id,
            self.format,
            self._frames,
            self._bytes,
            self.relative_path,
            self._hash.hexdigest(),
            self._first_sequence,
            self._previous.sequence,
            self._count,
        )
        assert self._pcm is not None and self._journal is not None
        self._sync()
        encoded = canonical(descriptor.to_dict()) + b"\n"
        with write_fence(self.root, self.session_id):
            self._check_media_write()
            stream = open_file(self.staging_path / "descriptor.json", "xb")
            try:
                write_all(stream, encoded)
            except BaseException:
                stream.close()
                raise
        with stream:
            sync(stream)
        self._close_files()  # SEALING still marks the writer active until registration
        # The one disk read-back of this chunk: journal, payload hashes, descriptor
        # and the final location. A rename cannot change these bytes afterwards.
        if retry_sealed_read(lambda: _verified(self.staging_path, self.path)) != descriptor:
            raise ValidationError("Sealed chunk differs from its writer")
        return descriptor

    def _publish(self) -> None:
        mkdir(self.path.parent)
        check_path(self.path)
        if self.path.exists():
            raise FileExistsError("Final bundle already exists")
        # A unique nonempty directory cannot be replaced by this rename.
        self.staging_path.rename(self.path)

    def _seal(self) -> ChunkDescriptor:
        """Compatibility for private callers; a claim never bypasses write fencing."""
        return self.seal()

    def abort(self) -> None:
        # Reject new work before waiting, without holding root or registry while waiting.
        with _writers_lock:
            self._closing = True
        with self._operation_lock:
            self._abort()
        with _writers_lock:
            held = self._held
        if not held:
            self._retire_resource()

    def _abort(self) -> None:
        self._closing = True
        try:
            self._close_files()
        finally:
            with _writers_lock:
                if not self._held:
                    if self._capability is not None:
                        _issued.discard(self._capability)
                        self._capability = None
                    self._sealing = False

    def _close_files(self) -> None:
        self._closed = True
        error: OSError | None = None
        try:
            for stream in (self._pcm, self._journal):
                if stream is not None:
                    try:
                        stream.close()
                    except OSError as exc:
                        error = exc
            self._pcm = self._journal = None
        finally:
            with _writers_lock:  # the close calls returned: only now may unhold retire the use
                self._files_closed = True
        if error is not None:
            raise error
