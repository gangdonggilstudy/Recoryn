"""DEF-TPOST-OBS unit rows U1-U8 (docs/testing/g15-seal-mutex-cases.md §22.6.3).

A real Library whose root mutex is briefly a stateful fake: another holder releases it at
``free_at`` (None: never) and only the fake's timed acquire moves the fake clock, which
starts at 0.0. Every recorded value is therefore a hand literal (0.1, 0.25, 1.0).
Calls from any other thread go to the real mutex.
"""

from __future__ import annotations

import logging
import threading
from collections.abc import Iterator
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

import recoryn.storage.library as library_module
from recoryn.storage import Library

LOGGER = "recoryn.storage.library"
RECORD = {"kind": "health", "phase": "health_post_commit", "past_deadline": False}


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


class FakeRoot:
    """Root as seen by the test thread: free from ``free_at``, re-entrant for its owner."""

    def __init__(self, real: Any, clock: Clock) -> None:
        self.real = real
        self.clock = clock
        self.owner = threading.get_ident()
        self.free_at: float | None = 0.0
        self.depth = 0

    def _mine(self) -> bool:
        return threading.get_ident() == self.owner

    def _is_owned(self) -> bool:
        return self.depth > 0 if self._mine() else bool(self.real._is_owned())

    def acquire(self, blocking: bool = True, timeout: float = -1) -> bool:
        if not self._mine():
            return bool(self.real.acquire(blocking, timeout))
        if self.depth:
            self.depth += 1
            return True
        free = self.free_at is not None and self.clock.now >= self.free_at
        if free or not blocking:
            self.depth += int(free)
            return free
        assert timeout >= 0, "an unbounded wait would hang the row"
        if self.free_at is not None and self.free_at - self.clock.now <= timeout:
            self.clock.now = self.free_at
            self.depth += 1
            return True
        self.clock.now += timeout
        return False

    def release(self) -> None:
        if not self._mine():
            self.real.release()
            return
        assert self.depth > 0
        self.depth -= 1

    def __enter__(self) -> FakeRoot:
        self.acquire()
        return self

    def __exit__(self, *exc: Any) -> None:
        self.release()

    def hold_for(self, seconds: float) -> None:
        """Another thread takes root now and releases it ``seconds`` later."""
        self.free_at = self.clock.now + seconds


class Rig:
    def __init__(self, library: Library) -> None:
        self.library = library
        self.clock = Clock()
        self.root = FakeRoot(library._mutex, self.clock)
        self.view = SimpleNamespace(commit_returned=True)

    def bound(self, kind: str = "health") -> Any:
        state = library_module._SQLBound(kind, None, [])
        self.library._sql_bounds.current = state
        return state

    def section(self, view: Any) -> None:
        self.library._sql_current.value = SimpleNamespace(view=view)

    def acquire(self, state: Any) -> None:
        self.library._acquire_sql_root(state)

    def records(self, phase: str = "health_post_commit") -> list[dict[str, Any]]:
        return [w for w in list(self.library._publication_waits) if w["phase"] == phase]


@pytest.fixture
def rig(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Rig]:
    with Library(tmp_path / "library") as library:
        value = Rig(library)
        monkeypatch.setattr(library_module, "_publication_clock", value.clock)
        real = library._mutex
        library._mutex = value.root
        try:
            value.section(value.view)
            yield value
        finally:
            library._sql_bounds.current = None
            library._sql_current.value = None
            library._mutex = real


def warnings(caplog: pytest.LogCaptureFixture) -> list[str]:
    return [
        record.getMessage()
        for record in caplog.records
        if record.name == LOGGER and record.getMessage().startswith("HEALTH_POST_COMMIT_WAIT")
    ]


def test_u1_a_wait_under_the_threshold_is_not_recorded(
    rig: Rig, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    state = rig.bound()
    rig.root.hold_for(0.0999)
    rig.acquire(state)
    assert rig.records() == [] and warnings(caplog) == []
    assert state.post_commit_reacquires == 1 and rig.root.depth == 1


def test_u2_a_wait_of_exactly_the_threshold_is_recorded(
    rig: Rig, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    state = rig.bound()
    rig.root.hold_for(0.1)
    rig.acquire(state)
    assert rig.records() == [{**RECORD, "point": "commit", "seconds": 0.1, "outcome": "acquired"}]
    assert warnings(caplog) == []


def test_u3_a_stall_is_recorded_warns_once_and_defers(
    rig: Rig, caplog: pytest.LogCaptureFixture
) -> None:
    caplog.set_level(logging.WARNING, logger=LOGGER)
    state = rig.bound()
    rig.root.free_at = None
    with pytest.raises(library_module._HealthDeferred) as caught:
        rig.acquire(state)
    assert type(caught.value) is library_module._HealthDeferred
    assert rig.records() == [{**RECORD, "point": "commit", "seconds": 1.0, "outcome": "stalled"}]
    assert warnings(caplog) == [
        "HEALTH_POST_COMMIT_WAIT point=commit outcome=stalled seconds=1.000"
    ]
    assert state.failed and rig.root.depth == 0


def test_u4_the_second_reacquisition_after_a_commit_is_restore(rig: Rig) -> None:
    state = rig.bound()
    rig.acquire(state)  # uncontended: counted, not recorded
    rig.root.release()
    rig.root.hold_for(0.25)
    rig.acquire(state)
    assert rig.records() == [{**RECORD, "point": "restore", "seconds": 0.25, "outcome": "acquired"}]
    assert state.post_commit_reacquires == 2


def test_u5_every_bound_counts_from_zero(rig: Rig) -> None:
    """The same view object on purpose: only the bound scope is under test here."""
    first = rig.bound()
    rig.acquire(first)
    rig.root.release()
    second = rig.bound()
    rig.root.hold_for(0.25)
    rig.acquire(second)
    assert rig.records() == [{**RECORD, "point": "commit", "seconds": 0.25, "outcome": "acquired"}]
    assert (first.post_commit_reacquires, second.post_commit_reacquires) == (1, 1)


def test_u6_a_reentry_while_owning_root_is_not_counted(rig: Rig) -> None:
    state = rig.bound()
    rig.root.depth = 1  # this thread already owns root
    rig.acquire(state)  # re-entry
    rig.root.release()
    rig.root.release()
    rig.root.hold_for(0.25)
    rig.acquire(state)
    assert rig.records() == [{**RECORD, "point": "commit", "seconds": 0.25, "outcome": "acquired"}]
    assert state.post_commit_reacquires == 1


def test_u7_each_commit_restarts_the_count(rig: Rig) -> None:
    """RV3-A1 (b): one bound, two sections (two COMMITs): each first is "commit"."""
    state = rig.bound()
    rig.acquire(state)
    rig.root.release()
    rig.root.hold_for(0.25)
    rig.acquire(state)  # second after the first COMMIT
    rig.root.release()
    rig.section(SimpleNamespace(commit_returned=True))  # the next section's COMMIT returned
    rig.root.hold_for(0.25)
    rig.acquire(state)
    assert [(r["point"], r["seconds"]) for r in rig.records()] == [
        ("restore", 0.25),
        ("commit", 0.25),
    ]


def test_u8_other_bounds_are_neither_counted_nor_recorded(rig: Rig) -> None:
    state = rig.bound("register")
    rig.root.hold_for(0.25)
    rig.acquire(state)
    assert rig.records() == [] and state.post_commit_reacquires == 0
    assert [(r["kind"], r["point"], r["outcome"]) for r in rig.records("publication")] == [
        ("register", "root", "acquired")
    ]
