"""GS-P07 derived Artifact catalog: L, M, S, R and G rows of the sealed case space.

Sealed case space: build/gs-p07/case-space.md (b202810a), section 3. Expectations are hand
literals and hand tables; the module's grammar constants and codec are never used to build an
expectation. File-system truth (existence, bytes, sha256, st_mtime_ns) is measured here.
The module is imported inside each row, so a BASE without it fails every row.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import os
import threading
from pathlib import Path
from types import ModuleType
from typing import Any

import pytest

from recoryn.domain import ValidationError
from recoryn.storage import Library
from recoryn.storage._coordination import root_mutex
from tests.unit.test_media import record

SID = "gs07-session"
HEX_A = "0123456789abcdef0123456789abcdef"
HEX_B = "fedcba9876543210fedcba9876543210"
HEX_C = "00112233445566778899aabbccddeeff"
UTC0 = "2026-12-24T00:00:00Z"
UTC1 = "2026-12-24T00:00:01Z"
PRODUCER = {"max_seconds": 30, "speech_only": False, "snapshot_sha256": "a" * 64}
LEASE = object()  # the module treats a lease as an opaque token held by the caller
WAIT = 10  # barrier bound, seconds (case space section 7)


def _derived() -> ModuleType:
    return importlib.import_module("recoryn.storage.derived")


def _dump(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def _marker(
    artifact: str,
    state: str,
    files: list[dict[str, Any]],
    *,
    session: str = SID,
    schema: int = 1,
) -> bytes:
    kind = artifact.split("-", 1)[0]
    producer = (
        PRODUCER
        if kind == "audio"
        else {"channels": 1, "sample_rate": 16000, "source_sha256": "b" * 64}
    )
    return (
        _dump(
            {
                "artifact_id": artifact,
                "created_utc": UTC0,
                "files": files,
                "kind": kind,
                "producer": producer,
                "published_utc": UTC1 if state == "PUBLISHED" else None,
                "schema_version": schema,
                "session_id": session,
                "state": state,
            }
        )
        + b"\n"
    )


def _entry(data: bytes, name: str) -> dict[str, Any]:
    return {"name": name, "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def _folder(derived: Path, name: str, files: dict[str, bytes]) -> Path:
    path = derived / name
    path.mkdir(parents=True)
    for file_name, data in files.items():
        (path / file_name).write_bytes(data)
    return path


def _published(derived: Path, artifact: str, data: dict[str, bytes]) -> Path:
    files = [_entry(value, key) for key, value in sorted(data.items())]
    return _folder(
        derived, artifact, {**data, "artifact.json": _marker(artifact, "PUBLISHED", files)}
    )


def _tree(root: Path) -> dict[str, tuple[int, int]]:
    result = {}
    for folder, dirs, files in os.walk(root):
        for name in dirs + files:
            path = Path(folder) / name
            info = path.lstat()
            result[path.relative_to(root).as_posix()] = (info.st_size, info.st_mtime_ns)
    return result


def _view(entry: dict[str, Any]) -> dict[str, Any]:
    keys = ("kind", "state", "marker", "active", "legacy_complete")
    return {key: entry[key] for key in keys}


def _listing(root: Path, session: str = SID) -> dict[str, dict[str, Any]]:
    return {item["name"]: _view(item) for item in _derived().list_artifacts(root, session)}


def _bare_root(tmp_path: Path) -> tuple[Path, Path]:
    root = tmp_path / "library"
    derived = root / "sessions" / SID / "derived"
    derived.mkdir(parents=True)
    return root, derived


def _junction(target: Path, link: Path) -> None:
    import _winapi

    _winapi.CreateJunction(str(target), str(link))


# ------------------------------------------------------------------------------ L (9) ----
def test_GS07_L_01_active_staging(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        try:
            name = production.path.name
            assert name.startswith(".staging-audio-") and len(name) == len(".staging-audio-") + 32
            assert _listing(library.root, session) == {
                name: {
                    "kind": "audio",
                    "state": "STAGING",
                    "marker": "STAGING",
                    "active": True,
                    "legacy_complete": None,
                }
            }
        finally:
            production.abort()
        assert not production.path.exists()


L_HAND = {
    "L-02": {
        "kind": "audio",
        "state": "STAGING",
        "marker": "STAGING",
        "active": False,
        "legacy_complete": None,
    },
    "L-03": {
        "kind": "audio",
        "state": "PUBLISHED",
        "marker": "PUBLISHED",
        "active": None,
        "legacy_complete": None,
    },
    "L-04": {
        "kind": "audio",
        "state": "LEGACY",
        "marker": None,
        "active": None,
        "legacy_complete": True,
    },
    "L-05": {
        "kind": "audio",
        "state": "LEGACY",
        "marker": None,
        "active": None,
        "legacy_complete": False,
    },
    "L-06": {
        "kind": "speaker",
        "state": "LEGACY",
        "marker": None,
        "active": None,
        "legacy_complete": None,
    },
    "L-07": {
        "kind": None,
        "state": "UNKNOWN",
        "marker": None,
        "active": None,
        "legacy_complete": None,
    },
    "L-08": {
        "kind": "audio",
        "state": "STAGING",
        "marker": "none",
        "active": False,
        "legacy_complete": None,
    },
    "L-09": {
        "kind": "speaker",
        "state": "STAGING",
        "marker": "damaged",
        "active": False,
        "legacy_complete": None,
    },
}
L_UNKNOWN_FINAL = {
    "kind": "audio",
    "state": "UNKNOWN",
    "marker": None,
    "active": None,
    "legacy_complete": None,
}


def _l_world(derived: Path, row: str) -> dict[str, dict[str, Any]]:
    """Build the row's folders; returns the hand classification of every entry."""
    wav = b"RIFF-fixture"
    if row == "L-02":
        _folder(
            derived,
            f".staging-audio-{HEX_A}",
            {"artifact.json": _marker(f"audio-{HEX_A}", "STAGING", [])},
        )
        return {f".staging-audio-{HEX_A}": L_HAND[row]}
    if row == "L-03":
        _published(derived, f"audio-{HEX_A}", {"clip-000000.wav": wav, "clips.json": b"{}\n"})
        return {f"audio-{HEX_A}": L_HAND[row]}
    if row == "L-04":
        _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": wav, "clips.json": b"{}\n"})
        return {f"audio-{HEX_A}": L_HAND[row]}
    if row == "L-05":
        _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": wav})
        return {f"audio-{HEX_A}": L_HAND[row]}
    if row == "L-06":
        _folder(derived, f"speaker-{HEX_A}", {"audio.wav": wav})
        return {f"speaker-{HEX_A}": L_HAND[row]}
    if row == "L-07":
        outside = derived.parent.parent.parent / "outside"
        outside.mkdir()
        (outside / "keep.bin").write_bytes(b"outside")
        _folder(derived, "audio-NOTHEX", {"a.wav": wav})
        _folder(derived, "audio-" + HEX_A[:31], {"a.wav": wav})
        _folder(derived, "notes", {"a.wav": wav})
        _junction(outside, derived / f".staging-audio-{HEX_B}")
        _junction(outside, derived / f"audio-{HEX_C}")
        _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": wav, "artifact.json": b"{"})
        # A well-formed PUBLISHED marker whose artifact_id names another folder (M-04 kind).
        foreign = _marker(f"speaker-{HEX_B}", "PUBLISHED", [_entry(wav, "audio.wav")])
        _folder(derived, f"speaker-{HEX_A}", {"audio.wav": wav, "artifact.json": foreign})
        return {
            "audio-NOTHEX": L_HAND[row],
            "audio-" + HEX_A[:31]: L_HAND[row],
            "notes": L_HAND[row],
            f".staging-audio-{HEX_B}": L_HAND[row],
            f"audio-{HEX_C}": L_HAND[row],
            f"audio-{HEX_A}": L_UNKNOWN_FINAL,
            f"speaker-{HEX_A}": {**L_UNKNOWN_FINAL, "kind": "speaker"},
        }
    if row == "L-08":
        _folder(derived, f".staging-audio-{HEX_A}", {"clip-000000.wav": wav})
        return {f".staging-audio-{HEX_A}": L_HAND[row]}
    assert row == "L-09"
    _folder(derived, f".staging-speaker-{HEX_A}", {"artifact.json": b'{"schema_version":1,'})
    return {f".staging-speaker-{HEX_A}": L_HAND[row]}


# Rows whose temp folder a leased sweep removes (hand table); all others survive it.
L_SWEPT = {
    "L-02": {f".staging-audio-{HEX_A}"},
    "L-08": {f".staging-audio-{HEX_A}"},
    "L-09": {f".staging-speaker-{HEX_A}"},
}


@pytest.mark.parametrize(
    "row",
    ["L-02", "L-03", "L-04", "L-05", "L-06", "L-07", "L-08", "L-09"],
    ids=lambda row: f"GS07-{row}",
)
def test_GS07_L_classification_is_read_only(tmp_path: Path, row: str) -> None:
    root, derived = _bare_root(tmp_path)
    expected = _l_world(derived, row)
    before = _tree(root)
    assert _listing(root) == expected
    assert _tree(root) == before  # listing writes nothing (bytes, mtime)
    swept = _derived().sweep(root, SID)  # the leased sweep primitive itself
    assert set(swept.removed) == L_SWEPT.get(row, set()) and swept.failed == ()
    survivors = {name for name in expected if name not in L_SWEPT.get(row, set())}
    assert {item.name for item in derived.iterdir()} == survivors
    if row == "L-07":
        assert (root / "outside" / "keep.bin").read_bytes() == b"outside"


def test_GS07_L_02_leftover_of_a_real_production(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """L-02 from a real producer: its cleanup failed, so a STAGING temp is left, not active."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"

        def locked(path: Path) -> None:
            raise PermissionError("cleanup locked (fixture)")

        monkeypatch.setattr(d, "_remove_tree", locked)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        production.abort()
        monkeypatch.undo()
        left = production.path.name
        assert left.startswith(".staging-audio-") and len(left) == len(".staging-audio-") + 32
        assert _listing(library.root, session) == {left: L_HAND["L-02"]}
        swept = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert _staging_names(derived) == {swept.path.name}
        swept.abort()


# ------------------------------------------------------------------------------ M (7) ----
M_FILES = [{"bytes": 3, "name": "clip-000000.wav", "sha256": "c" * 64}]
M_VALUE = {
    "schema_version": 1,
    "artifact_id": f"audio-{HEX_A}",
    "kind": "audio",
    "session_id": SID,
    "state": "PUBLISHED",
    "created_utc": UTC0,
    "published_utc": UTC1,
    "producer": PRODUCER,
    "files": M_FILES,
}
M_BYTES = (
    b'{"artifact_id":"audio-0123456789abcdef0123456789abcdef","created_utc":"2026-12-24T00:00:00Z",'
    b'"files":[{"bytes":3,"name":"clip-000000.wav","sha256":"' + b"c" * 64 + b'"}],'
    b'"kind":"audio","producer":{"max_seconds":30,"snapshot_sha256":"' + b"a" * 64 + b'",'
    b'"speech_only":false},"published_utc":"2026-12-24T00:00:01Z","schema_version":1,'
    b'"session_id":"gs07-session","state":"PUBLISHED"}\n'
)


def test_GS07_M_01_round_trip() -> None:
    d = _derived()
    assert d.encode_marker(M_VALUE) == M_BYTES
    assert d.decode_marker(M_BYTES, folder=f"audio-{HEX_A}") == M_VALUE
    assert d.decode_marker(M_BYTES, folder=f".staging-audio-{HEX_A}") == M_VALUE


def _code(call: Any) -> str:
    with pytest.raises(ValidationError) as caught:
        call()
    return str(caught.value)


def test_GS07_M_02_damaged_json(tmp_path: Path) -> None:
    d = _derived()
    for data in (b'{"schema_version":1,', b"", b"[1]", M_BYTES.replace(b'"PUBLISHED"}', b'"X"}')):
        assert _code(lambda data=data: d.decode_marker(data)) == "ARTIFACT_MARKER_INVALID"
    root, derived = _bare_root(tmp_path)
    _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": b"abc", "artifact.json": b"{]"})
    assert _listing(root)[f"audio-{HEX_A}"]["state"] == "UNKNOWN"


def test_GS07_M_03_future_schema(tmp_path: Path) -> None:
    d = _derived()
    future = M_BYTES.replace(b'"schema_version":1', b'"schema_version":2')
    assert _code(lambda: d.decode_marker(future)) == "ARTIFACT_MARKER_VERSION"
    as_bool = M_BYTES.replace(b'"schema_version":1', b'"schema_version":true')
    assert _code(lambda: d.decode_marker(as_bool)) == "ARTIFACT_MARKER_INVALID"
    root, derived = _bare_root(tmp_path)
    data = b"abc"
    files = [_entry(data, "clip-000000.wav")]
    marker = _marker(f"audio-{HEX_A}", "PUBLISHED", files, schema=2)
    _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": data, "artifact.json": marker})
    assert _listing(root)[f"audio-{HEX_A}"]["state"] == "UNKNOWN"


def test_GS07_M_04_artifact_id_mismatch(tmp_path: Path) -> None:
    d = _derived()
    code = _code(lambda: d.decode_marker(M_BYTES, folder=f"audio-{HEX_B}"))
    assert code == "ARTIFACT_MARKER_ID_MISMATCH"
    assert _code(lambda: d.decode_marker(M_BYTES, folder=f".staging-speaker-{HEX_A}")) == (
        "ARTIFACT_MARKER_ID_MISMATCH"
    )
    root, derived = _bare_root(tmp_path)
    data = b"abc"
    other = _marker(f"audio-{HEX_B}", "PUBLISHED", [_entry(data, "clip-000000.wav")])
    _folder(derived, f"audio-{HEX_A}", {"clip-000000.wav": data, "artifact.json": other})
    staged = _marker(f"audio-{HEX_B}", "STAGING", [])
    _folder(derived, f".staging-audio-{HEX_C}", {"artifact.json": staged})
    listing = _listing(root)
    assert listing[f"audio-{HEX_A}"]["state"] == "UNKNOWN"
    assert (
        listing[f".staging-audio-{HEX_C}"]["state"],
        listing[f".staging-audio-{HEX_C}"]["marker"],
    ) == ("STAGING", "damaged")


M_UNSAFE = [
    ("files", [{"bytes": 1, "name": "../escape.wav", "sha256": "c" * 64}]),
    ("files", [{"bytes": 1, "name": "C:\\Users\\x\\clip.wav", "sha256": "c" * 64}]),
    ("files", [{"bytes": 1, "name": "sub/clip.wav", "sha256": "c" * 64}]),
    ("producer", {**PRODUCER, "api_key": "sk-secret-value"}),
    ("producer", {**PRODUCER, "snapshot_sha256": "D:\\library\\sessions\\x"}),
    ("session_id", "../other-session"),
]


@pytest.mark.parametrize("field,value", M_UNSAFE)
def test_GS07_M_05_paths_and_secrets_refused(field: str, value: Any) -> None:
    d = _derived()
    bad = {**M_VALUE, field: value}
    assert _code(lambda: d.encode_marker(bad)) == "ARTIFACT_MARKER_UNSAFE"
    assert _code(lambda: d.decode_marker(_dump(bad))) == "ARTIFACT_MARKER_UNSAFE"


def test_GS07_M_06_failed_replace_keeps_previous_marker(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        marker = production.path / "artifact.json"
        before = marker.read_bytes()
        real_replace = os.replace

        def refuse(source: Any, target: Any) -> None:
            if Path(target).name == "artifact.json":
                raise OSError("replace refused (fixture)")
            real_replace(source, target)

        monkeypatch.setattr(os, "replace", refuse)
        monkeypatch.setattr(d, "_remove_tree", lambda path: None)  # keep the folder to inspect
        with pytest.raises(OSError):
            production.publish()
        monkeypatch.undo()
        assert marker.read_bytes() == before
        assert json.loads(before)["state"] == "STAGING"
        names = sorted(item.name for item in production.path.iterdir())
        assert names == ["artifact.json", "clip-000000.wav"]  # no .tmp- residue
        assert not (production.path.parent / f"audio-{production.path.name[-32:]}").exists()
        assert d.active_ids(library.root) == frozenset()


def test_GS07_M_07_stray_temp_is_ignored_and_counted(tmp_path: Path) -> None:
    root, derived = _bare_root(tmp_path)
    folder = _published(derived, f"audio-{HEX_A}", {"clip-000000.wav": b"abc"})
    (folder / f".tmp-{HEX_B}").write_bytes(b"half-written marker")
    staged = _folder(
        derived,
        f".staging-audio-{HEX_C}",
        {"artifact.json": _marker(f"audio-{HEX_C}", "STAGING", [])},
    )
    (staged / f".tmp-{HEX_A}").write_bytes(b"x")
    entries = {item["name"]: item for item in _derived().list_artifacts(root, SID)}
    published, staging = entries[f"audio-{HEX_A}"], entries[f".staging-audio-{HEX_C}"]
    assert (published["state"], published["stray_temp"]) == ("PUBLISHED", 1)
    assert (staging["state"], staging["marker"], staging["stray_temp"]) == ("STAGING", "STAGING", 1)


# ----------------------------------------------------------------- S (6 + r2 S-07, S-08) ----
def _media(library: Library, session: str) -> tuple[dict[str, str], list[Any]]:
    """Sealed section 5: source chunk bytes and the library.chunks result."""
    chunks = library.chunks(session)
    digests = {
        chunk.relative_path: hashlib.sha256(
            (library.root / chunk.relative_path / "audio.pcm").read_bytes()
        ).hexdigest()
        for chunk in chunks
    }
    return digests, [chunk.to_dict() for chunk in chunks]


def _orphans(derived: Path) -> set[str]:
    derived.mkdir(exist_ok=True)
    _folder(derived, f".staging-audio-{HEX_A}", {})  # marker none
    _folder(
        derived,
        f".staging-audio-{HEX_B}",
        {"artifact.json": _marker(f"audio-{HEX_B}", "STAGING", [])},
    )
    _folder(derived, f".staging-speaker-{HEX_C}", {"artifact.json": b"{"})  # damaged
    wav = b"abc"
    published = _marker(f"audio-{'9' * 32}", "PUBLISHED", [_entry(wav, "clip-000000.wav")])
    _folder(
        derived, f".staging-audio-{'9' * 32}", {"clip-000000.wav": wav, "artifact.json": published}
    )  # crashed before rename
    return {
        f".staging-audio-{HEX_A}",
        f".staging-audio-{HEX_B}",
        f".staging-speaker-{HEX_C}",
        f".staging-audio-{'9' * 32}",
    }


def _staging_names(derived: Path) -> set[str]:
    return {item.name for item in derived.iterdir() if item.name.startswith(".staging-")}


def test_GS07_S_01_leased_sweep_removes_orphans(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        media = _media(library, session)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert _staging_names(derived) == {production.path.name}
        assert set(production.sweep.removed) == orphans and production.sweep.failed == ()
        production.abort()
        assert _staging_names(derived) == set()
        assert _media(library, session) == media


def test_GS07_S_02_other_active_producer_is_kept(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        media = _media(library, session)
        speaker = d.begin(
            library,
            session,
            "speaker",
            producer={"channels": 1, "sample_rate": 16000, "source_sha256": "b" * 64},
        )
        audio = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert _staging_names(derived) == {speaker.path.name, audio.path.name}
        (speaker.path / "audio.wav").write_bytes(b"speaker")
        (audio.path / "clip-000000.wav").write_bytes(b"audio")
        first, second = speaker.publish(), audio.publish()
        assert {first.path.name, second.path.name} == {item.name for item in derived.iterdir()}
        assert {item["state"] for item in d.list_artifacts(library.root, session)} == {"PUBLISHED"}
        assert _media(library, session) == media


def test_GS07_S_03_published_legacy_unknown_are_kept(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        derived.mkdir()
        _published(derived, f"audio-{HEX_A}", {"clip-000000.wav": b"abc"})
        _folder(derived, f"audio-{HEX_B}", {"clip-000000.wav": b"abc", "clips.json": b"{}\n"})
        _folder(derived, f"audio-{HEX_C}", {"clip-000000.wav": b"abc"})
        _folder(derived, f"speaker-{HEX_A}", {"audio.wav": b"abc"})
        _folder(derived, f"audio-{HEX_A[:31]}", {"x.wav": b"abc"})
        _folder(derived, f"speaker-{HEX_C}", {"audio.wav": b"abc", "artifact.json": b"{"})
        kept = {item.name for item in derived.iterdir()}
        before = _tree(derived)
        media = _media(library, session)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        production.abort()
        assert _tree(derived) == before
        assert {item.name for item in derived.iterdir()} == kept
        assert _media(library, session) == media


def test_GS07_S_04_already_gone_counts_as_success(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        media = _media(library, session)
        real = d._remove_tree
        vanished: list[str] = []

        def gone_under_us(path: Path) -> None:
            if path.name in orphans and not vanished:
                real(path)  # another remover got there first
                vanished.append(path.name)
                raise FileNotFoundError(str(path))
            real(path)

        monkeypatch.setattr(d, "_remove_tree", gone_under_us)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        result = production.publish()
        assert len(vanished) == 1
        assert {item.name for item in derived.iterdir()} == {result.path.name}
        assert _media(library, session) == media


def test_GS07_S_05_no_sweep_without_lease(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        media = _media(library, session)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        assert _staging_names(derived) == orphans | {production.path.name}
        assert (production.sweep.removed, production.sweep.failed) == ((), ())
        production.abort()
        assert _staging_names(derived) == orphans
        assert _media(library, session) == media


def test_GS07_S_06_registration_precedes_the_temp_mkdir(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Y pauses right after the temp mkdir primitive, still inside root_mutex; X sweeps."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        media = _media(library, session)
        reached, go = threading.Event(), threading.Event()
        real = d._mkdir_temp

        def barrier(path: Path) -> None:
            real(path)
            reached.set()
            assert go.wait(WAIT)

        monkeypatch.setattr(d, "_mkdir_temp", barrier)
        outcome: dict[str, Any] = {}

        def producer_y() -> None:
            try:
                production = d.begin(library, session, "audio", producer=PRODUCER)
                (production.path / "clip-000000.wav").write_bytes(b"abc")
                outcome["y"] = production.publish()
            except BaseException as exc:  # recorded for the assertion below
                outcome["y"] = exc

        def sweeper_x() -> None:
            outcome["x"] = d.sweep(library.root, session)

        y = threading.Thread(target=producer_y)
        y.start()
        try:
            assert reached.wait(WAIT)
            x = threading.Thread(target=sweeper_x)
            x.start()
            x.join(WAIT)
            sweep_blocked = x.is_alive()  # it must not wait for root_mutex (GI-2)
        finally:
            go.set()
            y.join(WAIT)
        assert not sweep_blocked
        assert (outcome["x"].removed, outcome["x"].failed) == ((), ())
        assert isinstance(outcome["y"], d.PublishResult), outcome["y"]
        assert [item["state"] for item in d.list_artifacts(library.root, session)] == ["PUBLISHED"]
        assert _staging_names(derived) == set()
        assert _media(library, session) == media


def test_GS07_S_07_a_temp_name_file_is_not_swept(tmp_path: Path) -> None:
    """r2 (P07-R1-02 a): a file with a temp name stays UNKNOWN; leased production succeeds."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        media = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        derived.mkdir()
        stray = derived / f".staging-audio-{HEX_A}"
        stray.write_bytes(b"not a folder")
        assert _listing(library.root, session)[stray.name]["state"] == "UNKNOWN"
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert (production.sweep.removed, production.sweep.failed) == ((), ())
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        result = production.publish()
        assert stray.read_bytes() == b"not a folder"
        assert {item.name for item in derived.iterdir()} == {stray.name, result.path.name}
        assert _listing(library.root, session)[stray.name]["state"] == "UNKNOWN"
        assert _media(library, session) == media


def test_GS07_S_08_a_locked_orphan_is_left_to_the_next_sweep(tmp_path: Path) -> None:
    """r2 (P07-R1-02 b): an open handle keeps one orphan (Windows refuses to delete an open
    file); the leased production still succeeds and the next leased sweep removes it."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        media = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        locked = derived / f".staging-audio-{HEX_A}"
        (locked / "held.bin").write_bytes(b"held")
        handle = open(locked / "held.bin", "rb")  # a real lock, not a seam
        try:
            first = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
            assert first.sweep.failed == ((locked.name, "PermissionError"),)
            assert set(first.sweep.removed) == orphans - {locked.name}
            (first.path / "clip-000000.wav").write_bytes(b"abc")
            published = first.publish()
            assert locked.is_dir()
        finally:
            handle.close()
        second = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert (second.sweep.removed, second.sweep.failed) == ((locked.name,), ())
        second.abort()
        assert {item.name for item in derived.iterdir()} == {published.path.name}
        assert _media(library, session) == media


def test_GS07_S_09_an_entry_check_error_is_recorded_for_that_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FU (p8 R2 O-1): a link check that raises for one orphan is recorded under its name;
    the other orphans are still removed and the leased production goes on."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        media = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        refused = f".staging-audio-{HEX_B}"
        real = d._is_link

        def unreadable(path: Path) -> bool:
            if path.name == refused:
                raise PermissionError("attributes refused (fixture)")
            return real(path)

        monkeypatch.setattr(d, "_is_link", unreadable)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert production.sweep.failed == ((refused, "PermissionError"),)
        assert set(production.sweep.removed) == orphans - {refused}
        assert _staging_names(derived) == {refused, production.path.name}
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        assert production.publish().path.is_dir()
        monkeypatch.setattr(d, "_is_link", real)  # the cause is gone: the next sweep takes it
        second = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert (second.sweep.removed, second.sweep.failed) == ((refused,), ())
        second.abort()
        assert _media(library, session) == media


def test_GS07_S_09b_an_is_dir_error_is_recorded_for_that_entry(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """FU r2 (pB PB-FU-01): the directory check (`path.is_dir()`) raising for one orphan is
    recorded under its name; the other orphans are still removed and the production goes on."""
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        media = _media(library, session)
        derived = library.root / "sessions" / session / "derived"
        orphans = _orphans(derived)
        refused = f".staging-audio-{HEX_B}"
        real = Path.is_dir
        asked: list[str] = []

        def unreadable(self: Path, *args: Any, **kwargs: Any) -> bool:
            if self.name == refused:
                asked.append(self.name)
                raise PermissionError("attributes refused (fixture)")
            return real(self, *args, **kwargs)

        monkeypatch.setattr(Path, "is_dir", unreadable)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert asked == [refused]  # the injection reached the sweep's directory check
        assert production.sweep.failed == ((refused, "PermissionError"),)
        assert set(production.sweep.removed) == orphans - {refused}
        assert _staging_names(derived) == {refused, production.path.name}
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        assert production.publish().path.is_dir()
        monkeypatch.setattr(Path, "is_dir", real)  # the cause is gone: the next sweep takes it
        second = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert (second.sweep.removed, second.sweep.failed) == ((refused,), ())
        second.abort()
        assert _media(library, session) == media


# ------------------------------------------------------------------------------ R (1) ----
ALLOWED_IN_MUTEX = {"get_session", "mkdir_one", "mkdir_temp", "register", "rename"}


def test_GS07_R_01_root_mutex_section_allowlist(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _derived()
    held = threading.local()
    events: list[tuple[str, bool]] = []

    def note(name: str) -> None:
        events.append((name, getattr(held, "depth", 0) > 0))

    class Spy:
        def __init__(self, root: Path) -> None:
            self.lock = root_mutex(root)

        def __enter__(self) -> None:
            self.lock.acquire()
            held.depth = getattr(held, "depth", 0) + 1

        def __exit__(self, *args: object) -> None:
            held.depth -= 1
            self.lock.release()

    def spy(name: str, real: Any) -> Any:
        def call(*args: Any, **kwargs: Any) -> Any:
            note(name)
            return real(*args, **kwargs)

        return call

    monkeypatch.setattr(d, "root_mutex", Spy)
    for name, attr in (
        ("mkdir_one", "_mkdir_one"),
        ("mkdir_temp", "_mkdir_temp"),
        ("register", "_register"),
        ("release", "_release"),
        ("remove_tree", "_remove_tree"),
        ("sleep", "_sleep"),
        ("write_new", "_write_new"),
        ("replace", "_replace"),
        ("digest", "_file_digest"),
    ):
        monkeypatch.setattr(d, attr, spy(name, getattr(d, attr)))
    monkeypatch.setattr(os, "fsync", spy("fsync", os.fsync))
    real_rename = d._rename_dir
    refusals = [PermissionError("transient lock (fixture)")]

    def rename(source: Path, target: Path) -> None:
        note("rename")
        if refusals:
            raise refusals.pop()
        real_rename(source, target)

    monkeypatch.setattr(d, "_rename_dir", rename)
    with Library(tmp_path / "library") as library:
        session = record(library)
        real_get = library.get_session
        monkeypatch.setattr(library, "get_session", spy("get_session", real_get))
        d.set_publish_callback(library.root, lambda *args: note("callback"))
        try:
            derived = library.root / "sessions" / session / "derived"
            _orphans(derived)
            production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
            (production.path / "clip-000000.wav").write_bytes(b"abc")
            production.publish(extras={"clips.json": {"schema_version": 1}})
            failing = d.begin(library, session, "audio", producer=PRODUCER)
            failing.abort()
        finally:
            d.set_publish_callback(library.root, None)
    inside = {name for name, is_held in events if is_held}
    outside = {name for name, is_held in events if not is_held}
    assert inside <= ALLOWED_IN_MUTEX, sorted(inside - ALLOWED_IN_MUTEX)
    assert {"get_session", "mkdir_temp", "register", "rename"} <= inside
    assert {
        "fsync",
        "remove_tree",
        "sleep",
        "callback",
        "write_new",
        "replace",
        "digest",
        "release",
    } <= outside


# ------------------------------------------------------------------------------ G (1) ----
def test_GS07_G_01_publish_callback_outside_root_mutex(tmp_path: Path) -> None:
    d = _derived()
    calls: list[tuple[Any, ...]] = []
    free: list[bool] = []
    trees: list[dict[str, tuple[int, int]]] = []
    with Library(tmp_path / "library") as library:
        session = record(library)

        def callback(*args: Any) -> None:
            calls.append(args)

            def probe() -> None:
                lock = root_mutex(library.root)
                acquired = lock.acquire(blocking=False)
                free.append(acquired)
                if acquired:
                    lock.release()

            other = threading.Thread(target=probe)
            other.start()
            other.join(WAIT)
            trees.append(_tree(library.root))
            raise RuntimeError("callback failed (fixture) C:\\secret\\path")

        d.set_publish_callback(library.root, callback)
        try:
            production = d.begin(library, session, "audio", producer=PRODUCER)
            (production.path / "clip-000000.wav").write_bytes(b"abc")
            result = production.publish()
        finally:
            d.set_publish_callback(library.root, None)
        after = _tree(library.root)
        marker = json.loads((result.path / "artifact.json").read_bytes())
    assert len(calls) == 1 and free == [True]
    assert calls[0] == (session, result.artifact_id, marker["published_utc"])
    assert result.callback_error == "PUBLISH_CALLBACK_FAILED"
    assert marker["state"] == "PUBLISHED" and result.path.name == result.artifact_id
    assert trees == [after]  # the failure wrote nothing


# --------------------------------------------- X (addendum A-9, outside the sealed 45) ----
def _without(key: str) -> dict[str, Any]:
    return {k: v for k, v in M_VALUE.items() if k != key}


def _file(**changes: Any) -> dict[str, Any]:
    return {**M_VALUE, "files": [{**M_FILES[0], **changes}]}


X_MARKERS = [
    ("missing key", _without("producer"), "ARTIFACT_MARKER_INVALID"),
    ("extra key", {**M_VALUE, "path": "x"}, "ARTIFACT_MARKER_INVALID"),
    ("schema as text", {**M_VALUE, "schema_version": "1"}, "ARTIFACT_MARKER_INVALID"),
    ("id not text", {**M_VALUE, "artifact_id": 5}, "ARTIFACT_MARKER_INVALID"),
    ("id grammar", {**M_VALUE, "artifact_id": "audio-XYZ"}, "ARTIFACT_MARKER_INVALID"),
    ("kind differs", {**M_VALUE, "kind": "speaker"}, "ARTIFACT_MARKER_INVALID"),
    ("kind unknown", {**M_VALUE, "kind": "video"}, "ARTIFACT_MARKER_INVALID"),
    ("state unknown", {**M_VALUE, "state": "DONE"}, "ARTIFACT_MARKER_INVALID"),
    ("created", {**M_VALUE, "created_utc": "yesterday"}, "ARTIFACT_MARKER_INVALID"),
    ("staging published", {**M_VALUE, "state": "STAGING"}, "ARTIFACT_MARKER_INVALID"),
    ("published none", {**M_VALUE, "published_utc": None}, "ARTIFACT_MARKER_INVALID"),
    ("files not list", {**M_VALUE, "files": {}}, "ARTIFACT_MARKER_INVALID"),
    ("published no files", {**M_VALUE, "files": []}, "ARTIFACT_MARKER_INVALID"),
    ("file keys", {**M_VALUE, "files": [{"name": "a.wav"}]}, "ARTIFACT_MARKER_INVALID"),
    ("bytes negative", _file(bytes=-1), "ARTIFACT_MARKER_INVALID"),
    ("bytes text", _file(bytes="3"), "ARTIFACT_MARKER_INVALID"),
    ("sha grammar", _file(sha256="XYZ"), "ARTIFACT_MARKER_INVALID"),
    ("duplicate", {**M_VALUE, "files": M_FILES * 2}, "ARTIFACT_MARKER_INVALID"),
    ("marker listed", _file(name="artifact.json"), "ARTIFACT_MARKER_UNSAFE"),
    (
        "producer type",
        {**M_VALUE, "producer": {**PRODUCER, "speech_only": "no"}},
        "ARTIFACT_MARKER_UNSAFE",
    ),
    (
        "producer bool",
        {**M_VALUE, "producer": {**PRODUCER, "max_seconds": True}},
        "ARTIFACT_MARKER_UNSAFE",
    ),
]


@pytest.mark.parametrize(
    "value,code", [row[1:] for row in X_MARKERS], ids=[f"GS07-X-01-{row[0]}" for row in X_MARKERS]
)
def test_GS07_X_01_marker_refusals(value: dict[str, Any], code: str) -> None:
    assert _code(lambda: _derived().encode_marker(value)) == code


def test_GS07_X_02_publish_once(tmp_path: Path) -> None:
    from recoryn.domain import StateConflict

    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        result = production.publish()
        with pytest.raises(StateConflict) as caught:
            production.publish()
        assert str(caught.value) == "ARTIFACT_PRODUCTION_CLOSED"
        production.abort()  # no-op after a publish
        assert result.path.is_dir()


@pytest.mark.parametrize("case", ["unsafe name", "over limit"], ids=["GS07-X-03-a", "GS07-X-03-b"])
def test_GS07_X_03_extras_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, case: str
) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        derived = library.root / "sessions" / session / "derived"
        production = d.begin(library, session, "audio", producer=PRODUCER)
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        if case == "unsafe name":
            extras, code = {"../clips.json": {}}, "ARTIFACT_MARKER_UNSAFE"
        else:
            monkeypatch.setattr(d, "EXTRA_LIMIT", 8)
            extras, code = {"clips.json": {"k": "123456789"}}, "Projection size limit exceeded"
        assert _code(lambda: production.publish(extras=extras)) == code
        assert list(derived.iterdir()) == []
        assert d.active_ids(library.root) == frozenset()


def test_GS07_X_04_rename_retries_are_bounded(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    d = _derived()
    waits: list[float] = []
    attempts: list[Path] = []

    def locked(source: Path, target: Path) -> None:
        attempts.append(target)
        raise PermissionError("locked (fixture)")

    monkeypatch.setattr(d, "_rename_dir", locked)
    monkeypatch.setattr(d, "_sleep", waits.append)
    with Library(tmp_path / "library") as library:
        session = record(library)
        production = d.begin(library, session, "audio", producer=PRODUCER)
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        with pytest.raises(PermissionError):
            production.publish()
        assert (len(attempts), waits) == (3, [0.05, 0.05])
        assert list((library.root / "sessions" / session / "derived").iterdir()) == []


def test_GS07_X_05_own_cleanup_with_damaged_or_foreign_marker(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        damaged = d.begin(library, session, "audio", producer=PRODUCER)
        (damaged.path / "artifact.json").write_bytes(b'{"schema_version":1,')  # a torn write
        damaged.abort()
        assert not damaged.path.exists()
        foreign = d.begin(library, session, "audio", producer=PRODUCER)
        (foreign.path / "artifact.json").unlink()
        (foreign.path / "artifact.json").write_bytes(
            _marker(f"audio-{HEX_A}", "STAGING", [], session=session)
        )
        foreign.abort()
        assert foreign.path.is_dir()  # a valid marker naming another Artifact is not removed
        assert d.active_ids(library.root) == frozenset()


def test_GS07_X_06_verification_refusals(tmp_path: Path) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        missing = d.begin(library, session, "audio", producer=PRODUCER)
        code = _code(lambda: missing.publish(expected={"clip-000000.wav": "c" * 64}))
        assert code == "DERIVED_VERIFY_MISMATCH"
        odd = d.begin(library, session, "audio", producer=PRODUCER)
        (odd.path / "bad name.wav").write_bytes(b"abc")
        assert _code(lambda: odd.publish()) == "ARTIFACT_MARKER_UNSAFE"
        assert list((library.root / "sessions" / session / "derived").iterdir()) == []


def test_GS07_X_07_begin_refusals_release(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    d = _derived()
    with Library(tmp_path / "library") as library:
        session = record(library)
        assert _code(lambda: d.begin(library, session, "video", producer=PRODUCER)) == (
            "ARTIFACT_KIND"
        )
        assert _code(lambda: d.begin(library, session, "audio", producer={})) == (
            "ARTIFACT_MARKER_UNSAFE"
        )

        def refuse(path: Path) -> None:
            raise OSError("mkdir refused (fixture)")

        monkeypatch.setattr(d, "_mkdir_temp", refuse)
        with pytest.raises(OSError, match="mkdir refused"):
            d.begin(library, session, "audio", producer=PRODUCER)
        assert d.active_ids(library.root) == frozenset()


def test_GS07_X_08_sweep_leaves_a_temp_folder_with_a_link_inside(tmp_path: Path) -> None:
    root, derived = _bare_root(tmp_path)
    outside = root / "outside"
    outside.mkdir()
    (outside / "keep.bin").write_bytes(b"outside")
    folder = _folder(derived, f".staging-audio-{HEX_A}", {})
    _junction(outside, folder / "link")
    swept = _derived().sweep(root, SID)
    assert (swept.removed, swept.failed) == ((), ((folder.name, "ValidationError"),))
    assert folder.is_dir()
    assert (outside / "keep.bin").read_bytes() == b"outside"


def test_GS07_X_09_classification_edges(tmp_path: Path) -> None:
    d = _derived()
    swept = d.sweep(tmp_path, SID)
    assert d.list_artifacts(tmp_path, SID) == [] and (swept.removed, swept.failed) == ((), ())
    root, derived = _bare_root(tmp_path)
    nested = _published(derived, f"audio-{HEX_A}", {"clip-000000.wav": b"abc"})
    (nested / "sub").mkdir()
    changed = _published(derived, f"audio-{HEX_B}", {"clip-000000.wav": b"abc"})
    (changed / "clip-000000.wav").write_bytes(b"abd")
    (derived / "file.bin").write_bytes(b"x")
    states = {name: view["state"] for name, view in _listing(root).items()}
    assert states == {
        f"audio-{HEX_A}": "UNKNOWN",
        f"audio-{HEX_B}": "UNKNOWN",
        "file.bin": "UNKNOWN",
    }


def test_GS07_X_10_remove_artifact(tmp_path: Path) -> None:
    from recoryn.domain import StateConflict

    d = _derived()
    root, derived = _bare_root(tmp_path)
    published = _published(derived, f"audio-{HEX_A}", {"clip-000000.wav": b"abc"})
    _folder(derived, f"audio-{HEX_B}", {"clip-000000.wav": b"abc"})
    _folder(derived, f".staging-audio-{HEX_C}", {})
    for artifact in (f"audio-{HEX_B}", f".staging-audio-{HEX_C}", "x", f"audio-{HEX_C}"):
        with pytest.raises(StateConflict) as caught:
            d.remove_artifact(root, SID, artifact)
        assert str(caught.value) == "ARTIFACT_NOT_REMOVABLE"
    d.remove_artifact(root, SID, f"audio-{HEX_A}")
    assert not published.exists()
    assert {item.name for item in derived.iterdir()} == {
        f"audio-{HEX_B}",
        f".staging-audio-{HEX_C}",
    }


def test_GS07_X_11_a_failed_sweep_listing_does_not_fail_production(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """r2 (A-13): when the sweep cannot even list, begin records it and the production goes on."""
    d = _derived()

    def unreadable(root: Path, session: str) -> Any:
        raise PermissionError("listing refused (fixture)")

    monkeypatch.setattr(d, "sweep", unreadable)
    with Library(tmp_path / "library") as library:
        session = record(library)
        production = d.begin(library, session, "audio", producer=PRODUCER, lease=LEASE)
        assert (production.sweep.removed, production.sweep.failed) == (
            (),
            (("", "PermissionError"),),
        )
        (production.path / "clip-000000.wav").write_bytes(b"abc")
        assert production.publish().path.is_dir()
