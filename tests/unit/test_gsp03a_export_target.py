"""GS-P03a unit rows (G01BR-15): TP 30 path refusals, TL 2 allowed targets, TA 12 atomicity.

Hand table: docs/testing/gs-p03a-transcript-export-cases.md (case space sealed before code).
``judge`` and ``export_file`` of ``recoryn.app.export_target`` are called directly; faults go
through ``ExportIo`` subclasses. Expected codes, failure kinds and bytes are hand literals:
no code constant, device-name set, filter table or drive set is imported from the product.
Filesystem truth (listings, bytes, mtime) is measured by the test itself.
"""

from __future__ import annotations

import builtins
import errno
import os
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from recoryn.app import export_target as et
from recoryn.domain import ValidationError

SRT = "1\n00:00:00,000 --> 00:00:00,001\n한글\n\n2\n00:59:59,999 --> 01:00:00,001\n&<tag>\n끝\n"
CANARY = "GSP03_CANARY C:\\GSP03\\secret tok-5f1e"
SRT_FILTER = "SRT (*.srt)"
UNSAFE, INSIDE, EXISTS = (
    "EXPORT_TARGET_UNSAFE",
    "EXPORT_TARGET_INSIDE_LIBRARY",
    "EXPORT_TARGET_EXISTS",
)

TP_IDS = [f"GSP03A-TP-{i:02d}" for i in range(1, 31)]
TL_IDS = ["GSP03A-TL-01", "GSP03A-TL-02"]
TA_IDS = [f"GSP03A-TA-{i:02d}" for i in range(1, 13)]


def listing(folder: Path) -> set[str]:
    return set(os.listdir(folder))


class Spy:
    """Counts filesystem reads and writes; a UNC-like argument fails at once (I7)."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.reads: list[str] = []
        self.writes: list[str] = []
        self.armed = False
        for name in ("lstat", "stat"):
            self._wrap(monkeypatch, os, name, self.reads)
        for name in ("open", "mkdir", "rename", "replace"):
            self._wrap(monkeypatch, os, name, self.writes)
        self._wrap(monkeypatch, builtins, "open", self.writes)

    def _wrap(self, mp: pytest.MonkeyPatch, owner: Any, name: str, sink: list[str]) -> None:
        real = getattr(owner, name)
        spy = self

        def call(*args: Any, **kwargs: Any) -> Any:
            if spy.armed:
                text = str(args[0]) if args else ""
                if text.startswith(("\\\\", "//")):
                    raise AssertionError(f"network-shaped path reached {name}")
                sink.append(f"{name}:{text}")
            return real(*args, **kwargs)

        mp.setattr(owner, name, call)


class ProbeIo(et.ExportIo):
    def __init__(self, drive: int = 3) -> None:
        self.drive = drive
        self.probes: list[str] = []

    def drive_type(self, anchor: str) -> int:
        if anchor.startswith(("\\\\", "//")):
            raise AssertionError("network-shaped anchor reached the drive probe")
        self.probes.append(anchor)
        return self.drive


@pytest.fixture
def place(tmp_path: Path) -> Iterator[dict[str, Path]]:
    out = tmp_path / "out"
    out.mkdir()
    library = tmp_path / "library"
    (library / "sessions").mkdir(parents=True)
    (library / "library.db").write_bytes(b"not touched")
    real = tmp_path / "elsewhere"
    real.mkdir()
    links: list[Path] = []
    yield {"out": out, "library": library, "real": real, "links": links}  # type: ignore[misc]
    for link in links:  # a junction or directory symlink is removed without its target
        if os.path.lexists(link):
            os.rmdir(link)


def junction(source: Path, link: Path) -> None:
    if sys.platform != "win32":
        pytest.skip("UNVERIFIED: junctions need Windows")
    import _winapi

    _winapi.CreateJunction(str(source), str(link))


def tp_case(row: str, place: dict[str, Any]) -> tuple[str, int, str]:
    """(filename, injected drive type, expected code) by hand, per row."""
    out, library, real = place["out"], place["library"], place["real"]
    target = str(out / "t.srt")
    if row == "GSP03A-TP-01":
        return "t.srt", 3, UNSAFE
    if row == "GSP03A-TP-02":
        return "\\\\srv\\share\\t.srt", 3, UNSAFE
    if row == "GSP03A-TP-03":
        return "//srv/share/t.srt", 3, UNSAFE
    if row == "GSP03A-TP-04":
        return "\\\\?\\" + target, 3, UNSAFE
    if row == "GSP03A-TP-05":
        return "\\\\.\\" + target, 3, UNSAFE
    if row == "GSP03A-TP-06":
        return target + ":s", 3, UNSAFE
    if row == "GSP03A-TP-07":
        return str(out / "CON.srt"), 3, UNSAFE
    if row == "GSP03A-TP-08":
        return target + ".", 3, UNSAFE
    if row == "GSP03A-TP-09":
        return target + " ", 3, UNSAFE
    if row == "GSP03A-TP-10":
        return target, 4, UNSAFE
    if row == "GSP03A-TP-11":
        link = out / "sym"
        try:
            os.symlink(real, link, target_is_directory=True)
        except OSError:  # no privilege: the OS's own directory symlink, judged only (R1-04)
            default = Path(os.environ.get("SystemDrive", "C:") + os.sep) / "Users" / "All Users"
            if not (os.path.islink(default) and (default / "Microsoft").is_dir()):
                pytest.skip("UNVERIFIED: no symlink privilege and no OS default symlink")
            return str(default / "Microsoft" / f"gsp03a-{os.getpid()}-tp11.srt"), 3, UNSAFE
        place["links"].append(link)
        return str(link / "t.srt"), 3, UNSAFE
    if row == "GSP03A-TP-12":
        link = out / "junc"
        junction(real, link)
        place["links"].append(link)
        return str(link / "t.srt"), 3, UNSAFE
    if row == "GSP03A-TP-13":
        link = out / "t.srt"
        junction(real, link)
        place["links"].append(link)
        return target, 3, UNSAFE
    if row == "GSP03A-TP-14":
        return str(library / "t.srt"), 3, INSIDE
    if row == "GSP03A-TP-15":
        return str(library).swapcase() + "\\t.srt", 3, INSIDE
    if row == "GSP03A-TP-16":
        (out / "t.srt").write_bytes(b"user file")
        return target, 3, EXISTS
    if row == "GSP03A-TP-17":
        (out / "T.SRT").write_bytes(b"user file")
        return target, 3, EXISTS
    if row == "GSP03A-TP-18":
        (out / "t.srt").mkdir()
        return target, 3, EXISTS
    if row == "GSP03A-TP-19":
        return str(out / "missing" / "t.srt"), 3, UNSAFE
    if row == "GSP03A-TP-20":
        (out / "file.txt").write_bytes(b"a file, not a folder")
        return str(out / "file.txt" / "t.srt"), 3, UNSAFE
    if row == "GSP03A-TP-21":  # an 8.3 alias of a folder inside the library (R1-01)
        long = place["out"].parent / "Recoryn Library Long Name"
        (long / "sessions").mkdir(parents=True)
        alias = short_name(long / "sessions")
        if os.path.normcase(alias) == os.path.normcase(str(long / "sessions")):
            pytest.skip("UNVERIFIED: this volume makes no 8.3 alias")
        place["judge_library"] = long
        return os.path.join(alias, "t.srt"), 3, INSIDE
    return str(out / DEVICE_NAMES[row]), 3, UNSAFE  # TP-22..30: the device-name table


DEVICE_NAMES = {  # hand list (R1-02 MS-03): the three sources' union, by case and shape
    "GSP03A-TP-22": "CLOCK$.srt",
    "GSP03A-TP-23": "CONIN$.srt",
    "GSP03A-TP-24": "CONOUT$.srt",
    "GSP03A-TP-25": "COM\u00b9.srt",
    "GSP03A-TP-26": "LPT\u00b3.srt",
    "GSP03A-TP-27": "COM0.srt",
    "GSP03A-TP-28": "nul.txt",
    "GSP03A-TP-29": "NUL .srt",
    "GSP03A-TP-30": "COM1",  # no extension: the SRT filter makes it COM1.srt
}
NO_IO = {"GSP03A-TP-02", "GSP03A-TP-03", "GSP03A-TP-04", "GSP03A-TP-05"}
NAME_ONLY = {"GSP03A-TP-07", "GSP03A-TP-08", "GSP03A-TP-09", *DEVICE_NAMES}


def short_name(path: Path) -> str:
    import ctypes

    buffer = ctypes.create_unicode_buffer(32768)
    assert ctypes.windll.kernel32.GetShortPathNameW(str(path), buffer, 32768)
    return buffer.value


class NoIdentityIo(et.ExportIo):
    """A volume that reports no file id (st_ino 0): only the lexical check can decide."""

    def lstat(self, path: Path) -> Any:
        info = super().lstat(path)
        return type("NoId", (), {"st_mode": info.st_mode, "st_dev": info.st_dev, "st_ino": 0})()


def snapshot(folder: Path) -> dict[str, tuple[bytes, int] | None]:
    """Bytes and mtime of every regular file directly in ``folder`` (None: not a file)."""
    found: dict[str, tuple[bytes, int] | None] = {}
    for name in os.listdir(folder):
        path = folder / name
        found[name] = (
            (path.read_bytes(), path.stat().st_mtime_ns)
            if path.is_file() and not path.is_symlink()
            else None
        )
    return found


@pytest.mark.parametrize("row", TP_IDS, ids=TP_IDS)
def test_gsp03a_path_refusals(
    row: str, place: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    filename, drive, expected = tp_case(row, place)
    out, library = place["out"], place.get("judge_library", place["library"])
    before = {"out": snapshot(out), "library": snapshot(library)}
    io = ProbeIo(drive)
    spy = Spy(monkeypatch)
    spy.armed = True
    try:
        with pytest.raises(et.ExportTargetError) as refused:
            et.judge(filename, SRT_FILTER, library, io=io)
    finally:
        spy.armed = False
    assert refused.value.code == expected
    assert spy.writes == []  # judging never writes
    if row in NO_IO:
        assert spy.reads == [] and io.probes == []  # order 1 refuses before any I/O (I7)
    if row in NAME_ONLY:
        assert spy.reads == [] and io.probes == []  # name checks before any I/O (R-I1)
    if row == "GSP03A-TP-21":  # without file ids the expanded lexical check still refuses
        spy.armed = True
        try:
            with pytest.raises(et.ExportTargetError) as again:
                et.judge(filename, SRT_FILTER, library, io=NoIdentityIo())
        finally:
            spy.armed = False
        assert again.value.code == INSIDE and spy.writes == []
    assert {"out": snapshot(out), "library": snapshot(library)} == before


@pytest.mark.parametrize("row", TL_IDS, ids=TL_IDS)
def test_gsp03a_allowed_targets(row: str, place: dict[str, Any]) -> None:
    out, library = place["out"], place["library"]
    io = ProbeIo(2 if row == "GSP03A-TL-01" else 3)
    result = et.export_file(
        str(out / "t.srt"),
        SRT_FILTER,
        library,
        read=lambda format: SRT if format == "srt" else pytest.fail(format),
        recheck=lambda: None,
        io=io,
    )
    assert (result.kind, result.code, result.leftover) == ("DONE", None, None)
    assert listing(out) == {"t.srt"} and (out / "t.srt").read_bytes() == SRT.encode("utf-8")
    assert io.probes  # the drive type was asked (removable 2 is allowed)


class FaultIo(et.ExportIo):
    """Real operations with one injected fault; records what ran."""

    def __init__(self, fault: str, out: Path) -> None:
        self.fault, self.out = fault, out
        self.ran: list[str] = []
        self.temporary: Path | None = None

    def open_new(self, path: Path) -> Any:
        self.ran.append("open")
        self.temporary = Path(path)
        if self.fault == "open":
            raise OSError(errno.EACCES, CANARY)
        stream = super().open_new(path)
        return ZeroWrites(stream) if self.fault == "short" else stream

    def write(self, stream: Any, data: bytes) -> None:
        self.ran.append("write")
        if self.fault in ("enospc", "cleanup"):
            stream.write(data[: len(data) // 2])  # a partial temporary, then the disk is full
            raise OSError(errno.ENOSPC, CANARY)
        super().write(stream, data)

    def sync(self, stream: Any) -> None:
        self.ran.append("sync")
        if self.fault == "fsync":
            raise OSError(errno.EIO, CANARY)
        super().sync(stream)

    def rename(self, source: Path, target: Path) -> None:
        self.ran.append("rename")
        if self.fault == "rename":
            raise OSError(errno.EIO, CANARY)
        if self.fault == "foreign":  # another file now holds the temporary's name (MS-01)
            Path(source).unlink()
            Path(source).write_bytes(b"someone else's file")
            raise OSError(errno.EIO, CANARY)
        super().rename(source, target)

    def remove(self, path: Path) -> None:
        self.ran.append("remove")
        if self.fault == "cleanup":
            raise OSError(errno.EACCES, CANARY)
        super().remove(path)


class ZeroWrites:
    """A stream whose write makes no progress (the short-write guard must stop it)."""

    def __init__(self, stream: Any) -> None:
        self.stream = stream

    def write(self, data: Any) -> int:
        return 0

    def __getattr__(self, name: str) -> Any:
        return getattr(self.stream, name)

    def __enter__(self) -> Any:
        return self

    def __exit__(self, *exc: Any) -> None:
        self.stream.close()


TA_FAULTS = {
    "GSP03A-TA-01": ("read", "READ_REFUSED"),
    "GSP03A-TA-02": ("open", "IO_FAILED"),
    "GSP03A-TA-03": ("enospc", "IO_FAILED"),
    "GSP03A-TA-04": ("fsync", "IO_FAILED"),
    "GSP03A-TA-05": ("race", "PUBLISH_EXISTS"),
    "GSP03A-TA-06": ("rename", "IO_FAILED"),
    "GSP03A-TA-07": ("cleanup", "IO_FAILED"),
    "GSP03A-TA-08": ("short", "IO_FAILED"),
    "GSP03A-TA-09": ("platform", "PLATFORM_UNSUPPORTED"),
    "GSP03A-TA-10": ("swap", "TARGET_REFUSED"),
    "GSP03A-TA-11": ("foreign", "IO_FAILED"),
    "GSP03A-TA-12": ("hardlink", "TARGET_REFUSED"),
}


def import_without_desktop() -> list[str]:
    """A fresh isolated interpreter with PySide6 blocked: export_target still imports and
    loads no recoryn.ui module (decisions-r5 S3-R4-2). Returns the ui modules seen."""
    src = str(Path(et.__file__).resolve().parents[2])
    code = (
        "import sys; sys.path.insert(0, sys.argv[1]); sys.modules['PySide6'] = None\n"
        "import recoryn.app.export_target\n"
        "print('|'.join(sorted(m for m in sys.modules if m.startswith('recoryn.ui'))))\n"
    )
    done = subprocess.run(
        [sys.executable, "-I", "-c", code, src], capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr[-2000:]
    return [name for name in done.stdout.strip().split("|") if name]


@pytest.mark.parametrize("row", TA_IDS, ids=TA_IDS)
def test_gsp03a_atomicity_faults(row: str, place: dict[str, Any]) -> None:
    out, library = place["out"], place["library"]
    fault, kind = TA_FAULTS[row]
    io = FaultIo(fault, out)
    reads: list[str] = []
    injected = ValidationError("CONTENT_INTEGRITY_" + CANARY)

    def read(format: str) -> str:
        reads.append(format)
        if fault == "read":
            raise injected
        return SRT

    def recheck() -> None:
        if fault == "race":
            (out / "t.srt").write_bytes(b"raced by another program")
        elif fault == "swap":  # the library folder arrives at the target's folder path
            out.rename(out.parent / "out-old")
            library.rename(out)
        elif fault == "hardlink":  # a second name for the temporary (MS-02)
            (temporary,) = out.glob(".recoryn-export-*.tmp")
            os.link(temporary, out / "alias.bin")

    result = et.export_file(
        str(out / "t.srt"),
        SRT_FILTER,
        library,
        read=read,
        recheck=recheck,
        io=io,
        platform="linux" if fault == "platform" else "win32",
    )
    assert result.kind == kind
    for text in (result.kind, result.code, result.leftover):
        assert text is None or CANARY not in text
    if fault == "read":
        assert result.error is injected  # the very object, classified by content.py
        assert import_without_desktop() == []
    if fault == "race":
        assert listing(out) == {"t.srt"}
        assert (out / "t.srt").read_bytes() == b"raced by another program"
        return
    if fault == "swap":  # step 7' uses the identity judgment of step 1 (R1-01)
        assert result.code == INSIDE and "t.srt" not in listing(out)
        old = out.parent / "out-old"
        assert [name for name in listing(old) if name.startswith(".recoryn-export-")]
        for name in listing(old):  # the temporary moved away with its folder
            (old / name).unlink()
        return
    if fault == "foreign":  # never removes a file that is no longer its temporary
        assert io.temporary is not None and result.leftover == io.temporary.name
        assert io.temporary.read_bytes() == b"someone else's file"
        assert listing(out) == {result.leftover}
        io.temporary.unlink()
        return
    if fault == "hardlink":  # step 7' check_path refuses the linked temporary
        assert result.code == UNSAFE and result.leftover is None
        assert listing(out) == {"alias.bin"}  # its own temporary removed, the alias kept
        (out / "alias.bin").unlink()
        return
    assert not (out / "t.srt").exists()  # nothing at the final name
    if fault == "cleanup":
        assert result.leftover is not None and io.temporary is not None
        assert result.leftover == io.temporary.name and listing(out) == {result.leftover}
        io.temporary.unlink()  # the row's own cleanup
        return
    assert result.leftover is None and listing(out) == set()  # its temporary is gone
    if fault == "platform":
        assert reads == [] and io.ran == []  # stopped at step 2: no read, temporary or rename


def test_gsp03a_unit_census() -> None:
    assert len(TP_IDS) == 30 and len(TL_IDS) == 2 and len(TA_IDS) == 12
    assert list(DEVICE_NAMES) == TP_IDS[21:]
    assert list(TA_FAULTS) == TA_IDS
