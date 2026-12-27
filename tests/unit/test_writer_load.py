"""DEF-WRITER-THROUGHPUT N1: the writer-load notice on a fixed clock (case-space 2.1, WL-01..11).

Every value below is hand-computed from the synthetic batch records, never read back from
the monitor: batch ms = frames / rate * 1000; the S2 utilization is
lambda * (F / k_blocks + v), where lambda is the window's blocks / 2 s, k_blocks is
WRITE_BATCH_MS * rate / 1000 / frames-per-block (10 here: 100 ms of 10 ms blocks), and F and
v are the exact intercept and slope the records were generated from. Times are multiples of
1/64 or 1/128 s, so window edges are exact in binary.
"""

from __future__ import annotations

from typing import Any

import pytest

from recoryn.app import recording
from recoryn.app.status import track_health_lines, writer_load_lines
from recoryn.storage import chunks

pytestmark = pytest.mark.unit

NOTICE = "저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다"
RATE = 48_000
BLOCK = 480  # 10 ms at 48 kHz


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


@pytest.fixture
def rig(monkeypatch: pytest.MonkeyPatch) -> tuple[recording._WriterLoad, Clock]:
    clock = Clock()
    monkeypatch.setattr(recording, "_backlog_clock", clock)
    monkeypatch.setattr(chunks, "WRITE_BATCH_MS", 100)
    return recording._WriterLoad(), clock


def level(load: recording._WriterLoad, clock: Clock, at: float, failed: bool = False) -> Any:
    clock.now = at
    return load.snapshot(failed)["level"]


def feed(
    load: recording._WriterLoad,
    clock: Clock,
    count: int,
    spacing: float,
    sizes: tuple[int, ...],
    fixed: float,
    per_block: float = 0.0001,
) -> None:
    """Records i = 0..count-1 end at i * spacing with n = sizes[i % len(sizes)] blocks."""
    for index in range(count):
        blocks = sizes[index % len(sizes)]
        clock.now = index * spacing
        load.end(blocks, blocks * BLOCK, RATE, fixed + per_block * blocks)


def test_wl01_mean_batch_reaches_half_k_max_and_the_window_is_two_seconds(rig: Any) -> None:
    load, clock = rig
    load.end(1, 499, 10_000, 0.001)  # 49.9 ms
    assert level(load, clock, 0.0) == 0
    assert load.snapshot(False)["batch_ms"] == 49.9
    load.reset()
    load.end(1, 500, 10_000, 0.001)  # 50.0 ms = WRITE_BATCH_MS / 2
    assert level(load, clock, 0.0) == 1
    load.reset()
    load.end(1, 400, 10_000, 0.001)  # 40 ms and 59.8 ms: the mean 49.9 (the max would be 59.8)
    load.end(1, 598, 10_000, 0.001)
    assert level(load, clock, 0.0) == 0
    load.reset()
    load.end(1, 600, 10_000, 0.001)  # 60 ms at t = 0
    clock.now = 2.0
    assert load.snapshot(False)["batches"] == 1 and load.snapshot(False)["batch_ms"] == 60.0
    clock.now = 2.0 + 1 / 1024
    assert load.snapshot(False)["batches"] == 0 and load.snapshot(False)["batch_ms"] is None


@pytest.mark.parametrize("fixed,expected", [(0.020, 0.42), (0.039, 0.8)], ids=["F20", "F39"])
def test_wl02_utilization_value_from_the_fit(rig: Any, fixed: float, expected: float) -> None:
    load, clock = rig
    feed(load, clock, 100, 1 / 128, (3, 5), fixed)  # 400 blocks: lambda = 200 / s
    clock.now = 1.0
    load.took(0.0)  # an event at t = 1.0: all 100 records are in the window
    assert load.utilization_state == "ok"
    assert load.utilization == pytest.approx(expected, abs=1e-9)  # 200 * (F / 10 + 0.0001)
    assert load.snapshot(False)["batch_ms"] == 40.0  # S1 off: 4 blocks of 10 ms on average


def test_wl02_utilization_must_hold_two_seconds(rig: Any) -> None:
    load, clock = rig
    # Spacing 1/64 s, n = 3, 5, 3, ...: after k records the window holds 4k (k even) or
    # 4k - 1 (k odd) blocks until t = 2 s. With F = 34 ms, U = blocks / 2 * 0.0035 first
    # reaches 0.8 at 459 blocks: k = 115, the record at 114/64 = 1.78125 s. Past 2 s the window
    # keeps 129 records (515 or 517 blocks, U = 0.90125 or 0.90475), so U stays above 0.8.
    feed(load, clock, 242, 1 / 64, (3, 5), 0.034)  # the last record at 241/64 = 3.765625 s
    assert level(load, clock, 3.78125 - 1 / 1024) == 0
    assert level(load, clock, 3.78125) == 1  # 1.78125 + 2.0, a pure read (no event)
    low, low_clock = recording._WriterLoad(), clock
    feed(low, low_clock, 257, 1 / 64, (3, 5), 0.028)  # U <= 258.5 * 0.0029 = 0.7497
    assert low.utilization is not None and low.utilization < 0.8
    assert level(low, low_clock, 4.0) == 0


def test_wl03_single_blocks_are_not_applicable(rig: Any) -> None:
    load, clock = rig
    feed(load, clock, 20, 1 / 64, (1,), 0.001)
    snapshot = load.snapshot(False)
    assert snapshot["utilization_state"] == "not_applicable"
    assert snapshot["utilization"] is None
    assert snapshot["level"] == 0


def test_wl04_a_failed_fit_is_unknown_and_s1_still_works(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    load, clock = rig

    def broken(samples: Any) -> Any:
        raise ArithmeticError("injected fit failure")

    monkeypatch.setattr(recording, "_fit_batches", broken)
    feed(load, clock, 20, 1 / 64, (3, 5), 0.002)
    snapshot = load.snapshot(False)
    assert (snapshot["utilization_state"], snapshot["utilization"]) == ("unknown", None)
    assert snapshot["level"] == 0  # S1 40 ms, nothing else on
    for _ in range(2):
        load.end(10, 10 * BLOCK, RATE, 0.003)  # 100 ms each: (20 * 40 + 200) / 22 = 45.5 ms
    assert load.snapshot(False)["level"] == 0
    for _ in range(4):
        load.end(10, 10 * BLOCK, RATE, 0.003)  # (20 * 40 + 600) / 26 = 53.8 ms
    snapshot = load.snapshot(False)
    assert snapshot["utilization_state"] == "unknown"
    assert snapshot["level"] == 1 and not load.broken


def test_wl05_queue_half_full_for_half_a_second(rig: Any) -> None:
    load, clock = rig
    load.took(0.5)
    assert level(load, clock, 0.5 - 1 / 128) == 0
    assert level(load, clock, 0.5) == 1
    low, low_clock = recording._WriterLoad(), clock
    low_clock.now = 0.0
    low.took(0.49)
    assert level(low, low_clock, 5.0) == 0


def test_wl06_one_batch_in_progress_for_a_second(rig: Any) -> None:
    load, clock = rig
    load.begin()
    assert level(load, clock, 1.0 - 1 / 128) == 0
    assert level(load, clock, 1.0) == 1
    assert load.snapshot(False)["in_batch_s"] == 1.0
    clock.now = 1.25
    load.end(1, BLOCK, RATE, 1.25)
    assert load.snapshot(False)["in_batch_s"] == 0.0


def test_wl07_level_zero_two_seconds_after_the_last_signal_ends(rig: Any) -> None:
    load, clock = rig
    load.begin()  # t = 0: nothing on yet (the calm would start here without the reset)
    clock.now = 1.25
    load.end(1, BLOCK, RATE, 1.25)  # S4 was on since t = 1.0 and ends at this event
    assert level(load, clock, 1.25 + 1.99) == 1
    assert level(load, clock, 3.25) == 0


def test_wl08_reads_never_change_the_state(rig: Any) -> None:
    load, clock = rig
    feed(load, clock, 50, 1 / 64, (3, 5), 0.020)
    load.took(0.6)
    before = (
        list(load.records),
        load.batch_since,
        load.queue_since,
        load.utilization_since,
        load.calm_since,
        load.latch,
    )
    times = [0.8, 1.4, 1.5, 3.0, 9.0]
    first = [level(load, clock, at) for at in times]
    for index in range(1000):
        level(load, clock, times[index % len(times)])
    assert [level(load, clock, at) for at in times] == first
    after = (
        list(load.records),
        load.batch_since,
        load.queue_since,
        load.utilization_since,
        load.calm_since,
        load.latch,
    )
    assert after == before


def test_wl09_a_failure_is_unknown_and_never_raises(
    rig: Any, monkeypatch: pytest.MonkeyPatch
) -> None:
    load, clock = rig
    load.end(10, 10 * BLOCK, RATE, 0.01)
    assert level(load, clock, 0.0) == 1
    assert level(load, clock, 0.0, failed=True) is None  # the storage already failed
    calls = []

    def broken(self: Any, now: float) -> bool:
        calls.append(now)
        raise RuntimeError("injected monitor failure")

    with monkeypatch.context() as patch:
        patch.setattr(recording._WriterLoad, "_raw", broken)
        load.begin()  # must not raise into the writer
        load.end(1, BLOCK, RATE, 0.001)
        load.took(0.9)
        assert calls and load.broken
        assert load.snapshot(False)["level"] is None
    load.reset()  # a new epoch starts a fresh monitor
    assert load.snapshot(False)["level"] == 0 and not load.broken


def test_wl10_the_notice_is_one_fixed_line_at_level_one() -> None:
    assert writer_load_lines({"writer_load": {"level": 1}}) == [NOTICE]
    for value in ({"level": 0}, {"level": None}, {}, None, "1", 1):
        assert writer_load_lines({"writer_load": value}) == []
    assert writer_load_lines({}) == []
    lines = track_health_lines(
        {"track_health": {}, "storage_backlog": None, "writer_load": {"level": 1}}
    )
    assert lines[-1] == NOTICE and lines.count(NOTICE) == 1
    assert NOTICE not in track_health_lines({"track_health": {}, "writer_load": {"level": 0}})


def test_wl11_the_r1_rate_would_alert_where_n1_stays_calm(rig: Any) -> None:
    load, clock = rig
    # 225 records, n = 1, 2, 2, 2, 2 (405 blocks, mean 1.8), t = 9 ms + 0.1 ms * n.
    feed(load, clock, 225, 1 / 128, (1, 2, 2, 2, 2), 0.009)
    blocks, seconds = 405, 225 * 0.009 + 0.0001 * 405
    rate_r1 = (blocks / 2.0) * (seconds / blocks)  # r1: lambda * mean cost per block
    assert rate_r1 == pytest.approx(1.03275, abs=1e-9) and rate_r1 >= 1.0
    snapshot = load.snapshot(False)
    assert snapshot["batch_ms"] == 18.0  # S1: 1.8 blocks of 10 ms
    assert load.utilization == pytest.approx(202.5 * (0.009 / 10 + 0.0001), abs=1e-9)
    assert snapshot["level"] == 0
