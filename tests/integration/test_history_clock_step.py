"""DEF-HISTORY-CLOCK-STEP (docs/testing/history-clock-step-cases.md: sealed, addendum r1).

After the last deletion-history receipt the wall clock may move against the monotonic clock.
The management refresh point renews such a clock-inconsistent receipt once only when both
elapsed values are non-negative and they differ by at most MANAGEMENT_CLOCK_SKEW_RENEW_NS
(1 s, decisions r1 (b)); a larger skew or a regression keeps the closed failure (GS11a). The
step model is the triage's: the history clock sources move once, at the entry of the management
health recovery, and stay moved. Steps sit outside every clock-resolution tolerance (3.11:
about 31 ms, 3.13: about 2 ms); the resolution itself is an explicit axis (HCS-06).
"""

from __future__ import annotations

import hashlib
import json
import threading
import types
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from recoryn.domain import AudioFormat, PCMBlock, SessionState, StateConflict, ValidationError
from recoryn.storage import ChunkWriter, Library
from recoryn.storage import deletion_history as history_module
from recoryn.storage.deletion_history import HistoryClockSample

pytestmark = pytest.mark.integration

FMT = AudioFormat(48000, 1)
CHUNKS = 3
MS = 1_000_000
DEFERRED_HISTORY = {
    "status": "DEFERRED",
    "code": "DELETION_HISTORY_UNAVAILABLE",
    "has_unknown": True,
}


class Clock:
    """Offsets added to the history clock sources; changed once at the step point."""

    def __init__(self, monkeypatch: pytest.MonkeyPatch) -> None:
        self.utc_offset = 0
        self.mono_offset = 0
        self.real_utc, self.real_mono = history_module._utc_ns, history_module._monotonic_ns
        monkeypatch.setattr(history_module, "_utc_ns", lambda: self.real_utc() + self.utc_offset)
        monkeypatch.setattr(
            history_module, "_monotonic_ns", lambda: self.real_mono() + self.mono_offset
        )

    def wall_step(self, step_ns: int) -> Callable[[Library], None]:
        """A wall-clock step: Δwall = Δmono + step (skew exactly the step, at any age)."""

        def step(library: Library) -> None:
            self.utc_offset = step_ns

        return step

    def elapsed(self, mono_ns: int, wall_ns: int) -> Callable[[Library], None]:
        """Set both elapsed values since the receipt exactly (independent of the run's age)."""

        def step(library: Library) -> None:
            started = library._authority.receipt.started
            self.mono_offset = started.monotonic_ns + mono_ns - self.real_mono()
            self.utc_offset = started.utc_ns + wall_ns - self.real_utc()

        return step


class PairClock:
    """A deterministic history clock pair, injected as Library(history_clock=...) like the other
    history tests (DEF-HISTORY-CLOCK-STEP-FU1). Each reading moves the monotonic value by 1 us;
    wall = monotonic + a fixed epoch offset + the step; span 0; the row's precision. The
    runner's real clock resolution never reaches these samples."""

    def __init__(self, precision_ns: int) -> None:
        self.lock = threading.Lock()
        self.mono = 1_000 * 1_000_000_000
        self.offset = 1_766_000_000 * 1_000_000_000
        self.step = 0
        self.precision_ns = precision_ns

    def __call__(self) -> HistoryClockSample:
        with self.lock:
            self.mono += 1_000
            wall = self.mono + self.offset + self.step
            return HistoryClockSample(self.mono, wall, 0, self.precision_ns)

    def wall_step(self, step_ns: int) -> Callable[[Library], None]:
        """A wall-clock step at the step point: Δwall = Δmono + step."""

        def step(library: Library) -> None:
            with self.lock:
                self.step = step_ns

        return step


def interrupted_library(root: Path, history_clock: PairClock | None = None) -> Library:
    """One INTERRUPTED session with three sealed chunks and a READY receipt (G04 setup)."""
    library = Library(root, history_clock=history_clock)
    library.create_session("old")
    library.transition("old", SessionState.RECORDING, 0)
    rows = []
    for index in range(CHUNKS):
        stamp = 1_000_000 + index * 2_000_000_000
        sample = PCMBlock(
            "old",
            "mic",
            "e1",
            index,
            FMT,
            9_600,
            b"\x10\0" * 9_600,
            stamp,
            stamp,
            device_frame_position=index * 9_600,
        )
        writer = ChunkWriter(root, sample)
        writer.append(sample)
        descriptor = writer.seal()
        rows.append(
            (descriptor.chunk_id, "old", descriptor.relative_path, json.dumps(descriptor.to_dict()))
        )
    with library._mutex, library._transaction() as connection:
        connection.executemany("INSERT INTO chunks VALUES(?,?,?,?)", rows)
    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
    library.transition("old", SessionState.INTERRUPTED, 1)
    return library


def step_at_health_recovery(
    monkeypatch: pytest.MonkeyPatch, library: Library, step: Callable[[Library], None]
) -> None:
    original = library._renewed_capture_health

    def stepped(session_id: str) -> dict[str, Any]:
        step(library)
        return original(session_id)

    monkeypatch.setattr(library, "_renewed_capture_health", stepped)


def count_renewals(monkeypatch: pytest.MonkeyPatch, library: Library) -> list[int]:
    calls: list[int] = []
    original = library.verify_deletion_history

    def counted(*args: Any, **kwargs: Any) -> dict[str, Any]:
        calls.append(1)
        return original(*args, **kwargs)

    monkeypatch.setattr(library, "verify_deletion_history", counted)
    return calls


def chunk_files(root: Path) -> dict[str, str]:
    return {
        path.relative_to(root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted((root / "sessions").glob("*/tracks/**/*"))
        if path.is_file()
    }


def finalized(result: dict[str, Any]) -> tuple[object, object]:
    return (result.get("state"), result.get("chunk_count"))


@pytest.fixture
def library(tmp_path: Path) -> Iterator[Library]:
    library = interrupted_library(tmp_path / "library")
    try:
        yield library
    finally:
        library.close()


# --- renewed: a small skew (both elapsed values non-negative, |skew| <= 1 s) ----------------

RENEWED = {
    "HCS-01a": ("finalize", "wall", 100 * MS),  # wall +100 ms
    "HCS-01b": ("recover", "wall", 100 * MS),
    "HCS-01c": ("finalize", "elapsed", (5_000 * MS, 4_900 * MS)),  # wall stepped back, Δwall >= 0
    "HCS-07a": ("finalize", "wall", 900 * MS),  # boundary inside
}


@pytest.mark.parametrize("row", list(RENEWED), ids=list(RENEWED))
def test_hcs01_a_small_skew_is_renewed_and_completes(
    library: Library, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    action, kind, value = RENEWED[row]
    clock = Clock(monkeypatch)
    step = clock.wall_step(value) if kind == "wall" else clock.elapsed(*value)
    step_at_health_recovery(monkeypatch, library, step)
    renewals = count_renewals(monkeypatch, library)
    if action == "finalize":
        result = library.finalize_unfinished("old")
        assert finalized(result) == ("FINALIZED", CHUNKS), result.get("health_recovery")
    else:
        result = library.recover_session("old")
        assert result["health_recovery"]["status"] != "DEFERRED", result["health_recovery"]
    assert len(renewals) == 1


# --- kept closed: a larger skew or a regression (GS11a, AUTH-09/10 unchanged) ---------------

CLOSED = {
    "HCS-07b": ("wall", 1_500 * MS),  # boundary outside: skew 1.5 s
    "HCS-07c": ("elapsed", (200 * MS, -100 * MS)),  # wall regression, skew 0.3 s
}


@pytest.mark.parametrize("row", list(CLOSED), ids=list(CLOSED))
def test_hcs07_a_large_skew_or_regression_stays_deferred(
    library: Library, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    kind, value = CLOSED[row]
    clock = Clock(monkeypatch)
    step = clock.wall_step(value) if kind == "wall" else clock.elapsed(*value)
    step_at_health_recovery(monkeypatch, library, step)
    renewals = count_renewals(monkeypatch, library)
    before = chunk_files(library.root)
    result = library.finalize_unfinished("old")
    assert result.get("finalized") is False
    assert result.get("health_recovery") == DEFERRED_HISTORY
    assert renewals == []
    assert chunk_files(library.root) == before


# --- not renewed: a consistent young receipt (the +1 ms control) -------------------------------


@pytest.mark.parametrize(("row", "offset"), [("HCS-02", 1 * MS), ("HCS-02b", 0)])
def test_hcs02_a_consistent_young_receipt_is_not_renewed(
    library: Library, monkeypatch: pytest.MonkeyPatch, row: str, offset: int
) -> None:
    clock = Clock(monkeypatch)
    step_at_health_recovery(monkeypatch, library, clock.wall_step(offset))
    renewals = count_renewals(monkeypatch, library)
    result = library.finalize_unfinished("old")
    assert finalized(result) == ("FINALIZED", CHUNKS)
    assert renewals == []


def test_hcs03_a_failed_renewal_still_defers(
    library: Library, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The receipt is READY, then a journal entry is damaged in place: the renewal that the
    small step forces is not READY, so management defers exactly as before (nothing lost)."""
    root = library.root
    library.create_session("gone")
    assert library.delete_session("gone")["state"] == "DELETED_LOCAL"
    assert library.verify_deletion_history(fresh=True)["status"] == "READY"
    entry = root / "deletion-journal" / "gone.json"
    data = bytearray(entry.read_bytes())
    data[0:1] = b"["
    with open(entry, "r+b") as handle:
        handle.write(data)
    before = chunk_files(root)
    clock = Clock(monkeypatch)
    step_at_health_recovery(monkeypatch, library, clock.wall_step(100 * MS))
    renewals = count_renewals(monkeypatch, library)
    result = library.finalize_unfinished("old")
    assert result.get("finalized") is False
    assert result.get("health_recovery") == DEFERRED_HISTORY
    assert "chunk_count" not in result
    assert len(renewals) == 1
    assert chunk_files(root) == before


def test_hcs05_an_old_consistent_receipt_is_still_renewed(
    library: Library, monkeypatch: pytest.MonkeyPatch
) -> None:
    clock = Clock(monkeypatch)
    step_at_health_recovery(monkeypatch, library, clock.elapsed(16_000 * MS, 16_000 * MS))
    renewals = count_renewals(monkeypatch, library)
    result = library.finalize_unfinished("old")
    assert finalized(result) == ("FINALIZED", CHUNKS)
    assert len(renewals) == 1


# --- the clock-resolution axis (addendum r1, steps widened by r2, injected clock by FU1) -----

# (resolution s, precision ns, step ns, renewals): the tolerance is span + precision of both
# samples; the pair has span 0, so 2 x precision = 31.25 ms (3.11) or 2 ms (3.13, 1 ms floor).
RESOLUTION = {
    "HCS-06a": (0.015625, 15_625_000, 10 * MS, 0),  # 3.11 model: +10 ms inside 31.25 ms
    "HCS-06b": (0.015625, 15_625_000, 100 * MS, 1),  # 3.11 model: +100 ms is renewed
    "HCS-06c": (1e-7, 1_000_000, 10 * MS, 1),  # 3.13 model (1 ms floor): +10 ms is renewed
}


@pytest.mark.parametrize("row", list(RESOLUTION), ids=list(RESOLUTION))
def test_hcs06_the_tolerance_follows_the_clock_resolution(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    resolution, precision, step_ns, expected = RESOLUTION[row]
    monkeypatch.setattr(
        history_module, "_clock_info", lambda name: types.SimpleNamespace(resolution=resolution)
    )
    # The product maps the resolution to the precision (it reads _clock_info only).
    assert HistoryClockSample.now().precision_ns == precision
    pair = PairClock(precision)
    library = interrupted_library(tmp_path / "library", history_clock=pair)
    try:
        step_at_health_recovery(monkeypatch, library, pair.wall_step(step_ns))
        renewals = count_renewals(monkeypatch, library)
        result = library.finalize_unfinished("old")
        assert finalized(result) == ("FINALIZED", CHUNKS)
        assert len(renewals) == expected
    finally:
        library.close()


def test_hcs06g_a_fine_real_clock_renews_a_ten_ms_step(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """HCS-06g, the real-clock guard: only where the clocks the product reads are fine (3.13
    on Windows). A coarse runner (3.11, 15.625 ms) is the injected HCS-06a/b model instead."""
    resolutions = {
        name: history_module._clock_info(name).resolution for name in ("time", "monotonic")
    }
    if max(resolutions.values()) > 1e-3:
        pytest.skip(f"real clock resolution is coarse: {resolutions}")
    library = interrupted_library(tmp_path / "library")
    try:
        clock = Clock(monkeypatch)
        step_at_health_recovery(monkeypatch, library, clock.wall_step(10 * MS))
        renewals = count_renewals(monkeypatch, library)
        result = library.finalize_unfinished("old")
        assert finalized(result) == ("FINALIZED", CHUNKS)
        assert len(renewals) == 1
    finally:
        library.close()


MAPPING = {
    "HCS-04a": (ValidationError("DELETION_HISTORY_UNAVAILABLE"), "DELETION_HISTORY_UNAVAILABLE"),
    "HCS-04b": (ValidationError("HEALTH_UNREADABLE"), "HEALTH_UNREADABLE"),
    "HCS-04c": (ValidationError("UNEXPECTED"), "HEALTH_UNREADABLE"),
    "HCS-04d": (StateConflict("DELETION_HISTORY_UNAVAILABLE"), "DELETION_HISTORY_UNAVAILABLE"),
}


@pytest.mark.parametrize("row", list(MAPPING), ids=list(MAPPING))
def test_hcs04_health_recovery_names_a_history_refusal(
    library: Library, monkeypatch: pytest.MonkeyPatch, row: str
) -> None:
    error, code = MAPPING[row]

    def refused(session_id: str) -> Any:
        raise error

    monkeypatch.setattr(library, "_health_input", refused)
    assert library._recover_capture_health("old") == {
        "status": "DEFERRED",
        "code": code,
        "has_unknown": True,
    }
