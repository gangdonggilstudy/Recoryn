"""G16 integration rows: W (writes 108), R (named orders 72), F (kept files 32), N (canaries 36).
G-P16b-1 rows: RR (re-query 47), UO (unobserved saves 15), PF (location places 17),
RT (replace retry 8), KC (browse/commit/revert 19), supplementary X-B1 and X-B3.

Real TEMP files, real cooperating stores, a deterministic manual worker for the
controller (barrier-like control of run and delivery order) and fault writers. Expected
bytes and states are written by hand from docs/testing/g16-device-policy-cases.md
sections 2, 5 and 11. The user's real settings, Credential Manager, SQLite, models and
the network are never used. No device.
"""

from __future__ import annotations

import hashlib
import itertools
import logging
import os
import sqlite3
import subprocess
import sys
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from recoryn.app.device_policy import (
    DevicePolicyStore,
    PolicyController,
    PolicyIo,
    PolicyReadResult,
)
from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat, PCMBlock
from recoryn.storage import Library

pytestmark = pytest.mark.integration

CPU, GPU, FALLBACK = "CPU_ONLY", "GPU_ONLY", "GPU_WITH_CPU_FALLBACK_ALLOWED"
POLICIES = (CPU, GPU, FALLBACK)  # hand-written, not imported from the product


def v1(policy: str) -> bytes:
    return b'{"schema_version":1,"execution_policy":"' + policy.encode() + b'"}'


def settings_path(tmp_path: Path) -> Path:
    return tmp_path / "LocalAppData" / "Recoryn" / "preferences" / "device-policy.json"


def leftovers(path: Path) -> list[str]:
    """Anything in the settings folder other than the setting and its lock."""
    if not path.parent.exists():
        return []
    return sorted(
        p.name for p in path.parent.iterdir() if p.name not in (path.name, "device-policy.lock")
    )


class Clock:
    """A fake monotonic clock: every reading advances, so a deadline passes at once."""

    def __init__(self) -> None:
        self.now = 0.0
        self.sleeps = 0

    def monotonic(self) -> float:
        self.now += 0.75
        return self.now

    def sleep(self, seconds: float) -> None:
        self.sleeps += 1


class FaultIo(PolicyIo):
    def __init__(self, fault: str = "success") -> None:
        self.fault = fault
        self.hooks: dict[str, int] = {"open_new": 0, "write": 0, "fsync": 0, "replace": 0}

    def open_new(self, path: Path) -> Any:
        self.hooks["open_new"] += 1
        if self.fault == "temp_denied":
            raise PermissionError("G16 TEMP open denied")
        return super().open_new(path)

    def write(self, stream: Any, data: bytes) -> None:
        self.hooks["write"] += 1
        if self.fault == "short_write":
            stream.write(data[: len(data) // 2])
            raise OSError("Short write")
        super().write(stream, data)

    def fsync(self, stream: Any) -> None:
        self.hooks["fsync"] += 1
        if self.fault == "fsync":
            raise OSError("G16 fsync failure")
        super().fsync(stream)

    def replace(self, source: Path, target: Path) -> None:
        self.hooks["replace"] += 1
        if self.fault == "replace":
            raise PermissionError("G16 sharing violation")
        super().replace(source, target)

    def try_lock(self, path: Path, *, create: bool) -> Any:
        if self.fault == "lock_timeout" and create:
            return None  # a writer's lock is always held by another cooperating store
        return super().try_lock(path, create=create)


# --- W: existing 3 x new 3 x result 6 x same run/restart 2 = 108 --------------------

RESULTS = ("success", "temp_denied", "short_write", "fsync", "replace", "lock_timeout")
W_ROWS = list(itertools.product(POLICIES, POLICIES, RESULTS, ("same", "restart")))
W_CASES = [pytest.param(*row, id=f"G16-W-{i:03d}") for i, row in enumerate(W_ROWS, 1)]


@pytest.mark.parametrize(("old", "new", "result", "mode"), W_CASES)
def test_only_complete_old_or_new_settings_exist(
    tmp_path: Path, old: str, new: str, result: str, mode: str
) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(old))
    clock, io = Clock(), FaultIo(result)
    store = DevicePolicyStore(path, io=io, monotonic=clock.monotonic, sleep=clock.sleep)
    observed = store.load()
    assert (observed.state, observed.policy) == ("RESTORED", old)
    written = store.save(new, observed_revision=observed.revision)
    if result == "lock_timeout":
        expected_state, reason, on_disk = "FAILED", "LOCK_TIMEOUT", old
    elif old == new:
        expected_state, reason, on_disk = "SAVED", "", old  # idempotent: no write is reached
    elif result == "success":
        expected_state, reason, on_disk = "SAVED", "", new
    else:
        expected_state, reason, on_disk = "FAILED", "WRITE_FAILED", old
    assert (written.state, written.reason) == (expected_state, reason)
    assert path.read_bytes() == v1(on_disk)  # a whole old or whole new file, nothing else
    assert leftovers(path) == []  # no TEMP file is left behind
    if old == new or result == "lock_timeout":
        assert io.hooks == {"open_new": 0, "write": 0, "fsync": 0, "replace": 0}
    reader = store if mode == "same" else DevicePolicyStore(path)  # restart: a new instance
    assert reader.load().policy == on_disk


# --- R: named orders 8 x old 3 x new 3 = 72 -----------------------------------------

ORDERS = (
    "load_select_save",
    "select_load_save",
    "select_save_late_load",
    "save1_then_save2",
    "select_select_late_save1",
    "delivered_2_then_1",
    "closed_while_saving",
    "other_process_changed",
)
R_ROWS = list(itertools.product(ORDERS, POLICIES, POLICIES))
R_CASES = [pytest.param(*row, id=f"G16-R-{i:02d}") for i, row in enumerate(R_ROWS, 1)]


SETTINGS_THREAD = "g16-settings-worker"


class Manual:
    """The settings worker, step by step: run (in a worker thread) and deliver separately."""

    def __init__(self) -> None:
        self.jobs: list[dict[str, Any]] = []
        self.gui = threading.get_ident()
        self.worker_threads: list[int] = []

    def submit(self, work: Callable[[], Any], done: Callable[[Any], None]) -> None:
        self.jobs.append({"work": work, "done": done})

    def run(self, index: int) -> None:
        job = self.jobs[index]

        def target() -> None:
            self.worker_threads.append(threading.get_ident())
            job["result"] = job["work"]()

        thread = threading.Thread(target=target, name=SETTINGS_THREAD)
        thread.start()
        thread.join(10)
        assert "result" in job

    def deliver(self, index: int) -> None:
        self.jobs[index]["done"](self.jobs[index]["result"])

    def run_all(self) -> None:
        for index, job in enumerate(self.jobs):
            if "result" not in job:
                self.run(index)


class Views:
    def __init__(self) -> None:
        self.views: list[Any] = []
        self.announced: list[Any] = []

    def __call__(self, view: Any, announce: bool) -> None:
        self.views.append(view)
        if announce:
            self.announced.append(view)


class CountingStore(DevicePolicyStore):
    def __init__(self, path: Path) -> None:
        super().__init__(path)
        self.thread_ids: list[int] = []

    def load(self) -> Any:
        self.thread_ids.append(threading.get_ident())
        return super().load()

    def save(self, policy: str, *, observed_revision: str | None) -> Any:
        self.thread_ids.append(threading.get_ident())
        return super().save(policy, observed_revision=observed_revision)


def other_policy(*excluded: str) -> str:
    return next(policy for policy in POLICIES if policy not in excluded)


@pytest.mark.parametrize(("order", "old", "new"), R_CASES)
def test_late_answers_never_replace_newer_choices(
    tmp_path: Path, order: str, old: str, new: str
) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(old))
    identity = (os.stat(path).st_ino, os.stat(path).st_mtime_ns)
    store, worker, views = CountingStore(path), Manual(), Views()
    controller = PolicyController(store, worker.submit, views)
    controller.start()
    assert controller.view().state == "LOADING"
    final, state, on_disk = new, "SAVED", new  # the common expectation, by hand
    if order == "load_select_save":
        worker.run(0), worker.deliver(0)
        assert (controller.current, controller.state) == (old, "RESTORED")
        controller.select(new, user=True)
        worker.run(1), worker.deliver(1)
    elif order == "select_load_save":
        controller.select(new, user=True)
        worker.run_all()
        worker.deliver(0)  # the old load answer arrives first and is ignored
        assert controller.state == "SAVING" and controller.current == new
        worker.deliver(1)
    elif order == "select_save_late_load":
        controller.select(new, user=True)
        worker.run_all()
        worker.deliver(1)
        worker.deliver(0)  # an even later old load answer
    elif order == "save1_then_save2":
        worker.run(0), worker.deliver(0)
        controller.select(new, user=True)
        worker.run(1), worker.deliver(1)
        controller.select(old, user=True)
        worker.run(2), worker.deliver(2)
        final, on_disk = old, old
    elif order == "select_select_late_save1":
        worker.run(0), worker.deliver(0)
        controller.select(new, user=True)
        controller.select(old, user=True)
        worker.run_all()
        before = len(views.views)
        worker.deliver(1)  # the first save's answer is older than the second selection
        assert len(views.views) == before and controller.state == "SAVING"
        worker.deliver(2)
        final, on_disk = old, old
    elif order == "delivered_2_then_1":
        worker.run(0), worker.deliver(0)
        controller.select(new, user=True)
        worker.run(1)
        controller.select(old, user=True)
        worker.run(2)
        worker.deliver(2)
        worker.deliver(1)
        final, on_disk = old, old
    elif order == "closed_while_saving":
        worker.run(0), worker.deliver(0)
        controller.select(new, user=True)
        worker.run(1)  # the started write completes on the worker
        controller.close()
        before = len(views.views)
        worker.deliver(1)
        assert len(views.views) == before  # a closed window ignores the late answer
        state = "CLOSED"
    else:
        worker.run(0), worker.deliver(0)
        third = other_policy(old)
        other = DevicePolicyStore(path)  # another app, which read the file before saving
        outside = other.save(third, observed_revision=other.load().revision)
        assert outside.state == "SAVED"
        controller.select(new, user=True)
        worker.run(1), worker.deliver(1)
        state, on_disk = "CONFLICT", third
        assert controller.view().file_policy == third
        controller.select(new, user=True)  # the user saw the conflict and chooses again
        worker.run(2), worker.deliver(2)
        assert controller.state == "SAVED" and path.read_bytes() == v1(new)
        state, on_disk = "SAVED", new
    assert controller.current == final
    assert controller.state == state
    assert path.read_bytes() == v1(on_disk)
    assert all(thread != worker.gui for thread in store.thread_ids)  # never the GUI thread
    assert len(views.announced) == len({(v.state, v.current) for v in views.announced})
    if old == new and order != "other_process_changed":  # every save was of the same bytes
        assert (os.stat(path).st_ino, os.stat(path).st_mtime_ns) == identity  # zero writes


def test_a_program_selection_before_the_load_answer_is_kept_and_not_saved(
    tmp_path: Path,
) -> None:
    """G16-X-02 (compatibility): existing callers set the control right after the window
    is built. That programmatic choice applies to new requests at once, a later restore
    never replaces it, and it is never saved (only a user activation is). G-P16b (R2-I1):
    it is a program BROWSING choice, so the late load updates the file side only."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(GPU))
    store, worker, views = CountingStore(path), Manual(), Views()
    controller = PolicyController(store, worker.submit, views)
    controller.start()
    controller.select(FALLBACK, user=False)
    worker.run(0), worker.deliver(0)
    assert (controller.current, controller.state) == (FALLBACK, "BROWSING")
    assert controller.view().file_policy == GPU
    assert controller.view().text == (
        "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다"
    )
    assert len(worker.jobs) == 1 and path.read_bytes() == v1(GPU)  # no save was queued


CHILD = """
import pathlib, sys
import recoryn
from recoryn.app.device_policy import PolicyIo
print(recoryn.__file__, flush=True)
lock = PolicyIo().try_lock(pathlib.Path(sys.argv[1]), create=True)
print("HELD" if lock is not None else "BUSY", flush=True)
sys.stdin.readline()
lock.release()
print("RELEASED", flush=True)
"""


def test_a_lock_held_by_another_process_fails_closed_then_frees(tmp_path: Path) -> None:
    """G16-X-04: a cooperating process holds the settings lock (a real OS lock in an
    owned child that imports this copy's code): a write waits at most its bound and
    reports LOCK_TIMEOUT with the file untouched; a read reports UNAVAILABLE."""
    import os
    import subprocess
    import sys

    import recoryn

    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(CPU))
    source = Path(recoryn.__file__).resolve().parents[1]
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", CHILD, str(path.with_name("device-policy.lock"))],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        text=True,
        env={**os.environ, "PYTHONPATH": str(source), "PYTHONDONTWRITEBYTECODE": "1"},
    )
    try:
        assert child.stdout is not None and child.stdin is not None
        origin = Path(child.stdout.readline().strip()).resolve()
        assert origin.is_relative_to(source)  # the child runs this copy, not another tree
        assert child.stdout.readline().strip() == "HELD"
        store = DevicePolicyStore(path, lock_timeout=0.2)
        written = store.save(GPU, observed_revision=None)
        assert (written.state, written.reason) == ("FAILED", "LOCK_TIMEOUT")
        read = store.load()
        assert (read.state, read.reason, read.policy) == ("UNAVAILABLE", "LOCK_TIMEOUT", CPU)
        assert path.read_bytes() == v1(CPU) and leftovers(path) == []
        child.stdin.write("\n")
        child.stdin.flush()
        assert child.stdout.readline().strip() == "RELEASED"
        assert child.wait(30) == 0
        # Nothing lasting (G-P16b: a save names the observation it compares against).
        assert store.save(GPU, observed_revision=store.load().revision).state == "SAVED"
        assert path.read_bytes() == v1(GPU)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(30)
        for stream in (child.stdin, child.stdout):
            if stream is not None:
                stream.close()


def test_two_stores_saving_at_once_never_both_win(tmp_path: Path) -> None:
    """G16-X-05: two cooperating stores observed the same file and save together: one
    complete file is published and the other writer sees CONFLICT (no lost update)."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(CPU))
    stores = (DevicePolicyStore(path), DevicePolicyStore(path))
    observed = [store.load().revision for store in stores]
    assert observed[0] == observed[1]
    barrier, results = threading.Barrier(2), [None, None]

    def save(index: int, policy: str) -> None:
        barrier.wait(10)
        results[index] = stores[index].save(policy, observed_revision=observed[index])

    threads = [threading.Thread(target=save, args=pair) for pair in ((0, GPU), (1, FALLBACK))]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join(30)
    states = sorted(result.state for result in results if result is not None)
    assert states == ["CONFLICT", "SAVED"]
    winner = next(result for result in results if result is not None and result.state == "SAVED")
    assert path.read_bytes() == v1(winner.policy) and leftovers(path) == []


def test_a_missing_user_location_is_shown_and_never_replaced(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """G16-X-06 (section 2.1): without LOCALAPPDATA the policy is CPU_ONLY with "check
    the location"; nothing falls back to the working directory or anywhere else."""
    monkeypatch.chdir(tmp_path)
    for environ in ({}, {"LOCALAPPDATA": ""}):
        store = DevicePolicyStore.for_user(environ)
        read = store.load()
        assert (read.state, read.policy, read.reason) == (
            "UNAVAILABLE",
            CPU,
            "LOCATION_UNAVAILABLE",
        )
        written = store.save(GPU, observed_revision=None)
        assert (written.state, written.reason) == ("FAILED", "LOCATION_UNAVAILABLE")
        worker, views = Manual(), Views()
        controller = PolicyController(store, worker.submit, views)
        controller.start()
        worker.run(0), worker.deliver(0)
        assert (controller.state, controller.current) == ("UNAVAILABLE", CPU)
        assert views.views[-1].text == (
            "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함"
            ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)"
        )
    assert list(tmp_path.iterdir()) == []  # no cwd fallback


def test_non_finite_and_float_headers_are_damaged_not_future(tmp_path: Path) -> None:
    """G16-X-07 (section 2.1): NaN/Infinity are syntax errors; a float version is never
    v1 nor a future version (only an exact int above 1 is preserved as future)."""
    cases = {
        b'{"schema_version":NaN,"execution_policy":"CPU_ONLY"}': ("INVALID", "SYNTAX"),
        b'{"schema_version":1,"execution_policy":"CPU_ONLY","x":-Infinity}': (
            "INVALID",
            "SYNTAX",
        ),
        b'{"schema_version":1.0,"execution_policy":"GPU_ONLY"}': ("INVALID", "VERSION_UNSUPPORTED"),
        b'{"schema_version":2.0,"execution_policy":"GPU_ONLY"}': ("INVALID", "VERSION_UNSUPPORTED"),
        b'{"schema_version":1,"execution_policy":1.5}': ("INVALID", "POLICY_UNSUPPORTED"),
    }
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    for content, (state, reason) in cases.items():
        path.write_bytes(content)
        read = DevicePolicyStore(path).load()
        assert (read.state, read.policy, read.reason) == (state, CPU, reason), content
        assert path.read_bytes() == content


def test_a_reset_after_the_file_was_fixed_elsewhere_is_a_conflict(tmp_path: Path) -> None:
    """G16-X-08 (section 2.3): the worker re-checks the target. A damaged file another app
    has fixed in the meantime is never replaced by a confirmed reset; an unconfirmed reset
    does no I/O at all."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(b"{")
    io = FaultIo()
    unconfirmed = DevicePolicyStore(path, io=io).reset_invalid(
        CPU, observed_revision=None, confirmed=False
    )
    assert (unconfirmed.state, unconfirmed.reason) == ("REFUSED", "NOT_CONFIRMED")
    assert io.hooks == {"open_new": 0, "write": 0, "fsync": 0, "replace": 0}
    worker, views = Manual(), Views()
    controller = PolicyController(DevicePolicyStore(path), worker.submit, views)
    controller.start()
    worker.run(0), worker.deliver(0)
    assert controller.state == "INVALID"
    path.write_bytes(v1(GPU))  # another app repaired the file
    controller.reset(confirmed=True)
    worker.run(1), worker.deliver(1)
    assert controller.state == "CONFLICT" and controller.view().file_policy == GPU
    assert path.read_bytes() == v1(GPU) and leftovers(path) == []


class TempLeft(FaultIo):
    def remove(self, path: Path) -> None:
        self.removed = path
        raise PermissionError("G16 TEMP still open elsewhere")


def test_a_temp_file_that_cannot_be_removed_is_reported_and_kept(tmp_path: Path) -> None:
    """G16-X-09 (section 2.3): a failed write whose TEMP cleanup also fails reports
    WRITE_FAILED_TEMP_LEFT; the original setting is whole and only the TEMP file of
    this write remains (nothing else is deleted); the next save starts fresh."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(CPU))
    io = TempLeft("fsync")
    leaky = DevicePolicyStore(path, io=io)
    written = leaky.save(GPU, observed_revision=leaky.load().revision)
    assert (written.state, written.reason) == ("FAILED", "WRITE_FAILED_TEMP_LEFT")
    assert path.read_bytes() == v1(CPU)
    left = leftovers(path)
    assert (
        len(left) == 1 and left[0].startswith(".device-policy.json.") and left[0].endswith(".tmp")
    )
    assert io.removed == path.parent / left[0]  # only that TEMP file was ever removed
    fresh = DevicePolicyStore(path)
    assert fresh.save(GPU, observed_revision=fresh.load().revision).state == "SAVED"
    assert path.read_bytes() == v1(GPU)


def test_saves_queued_before_a_conflict_was_seen_never_overwrite(tmp_path: Path) -> None:
    """G16-X-10 (section 2.3): two choices queued behind one stale observation: the
    first meets the other app's change (CONFLICT); the second is reported as the same
    conflict without writing. A choice made after the conflict was shown saves."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(CPU))
    worker, views = Manual(), Views()
    controller = PolicyController(CountingStore(path), worker.submit, views)
    controller.start()
    worker.run(0), worker.deliver(0)
    other = DevicePolicyStore(path)  # another app, which read the file before saving
    assert other.save(FALLBACK, observed_revision=other.load().revision).state == "SAVED"
    identity = os.stat(path).st_ino, os.stat(path).st_mtime_ns
    controller.select(GPU, user=True)
    controller.select(CPU, user=True)
    worker.run(1), worker.run(2)
    assert worker.jobs[1]["result"].state == worker.jobs[2]["result"].state == "CONFLICT"
    assert (os.stat(path).st_ino, os.stat(path).st_mtime_ns) == identity  # no write
    worker.deliver(1), worker.deliver(2)
    assert controller.state == "CONFLICT" and controller.view().file_policy == FALLBACK
    controller.select(GPU, user=True)
    worker.run(3), worker.deliver(3)
    assert controller.state == "SAVED" and path.read_bytes() == v1(GPU)


def test_a_missing_worker_answer_fails_safe(tmp_path: Path) -> None:
    """G16-X-11: a settings task that failed delivers no result; the load shows
    UNAVAILABLE with CPU_ONLY and the save shows "not saved", never success."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(GPU))
    views = Views()
    controller = PolicyController(DevicePolicyStore(path), lambda work, done: done(None), views)
    controller.start()
    assert (controller.state, controller.current) == ("UNAVAILABLE", CPU)
    controller.select(FALLBACK, user=True)
    assert (controller.state, controller.current) == ("SAVE_FAILED", FALLBACK)
    assert path.read_bytes() == v1(GPU)
    assert [v.state for v in views.announced] == ["UNAVAILABLE", "SAVE_FAILED"]


# --- F: kept settings 8 x action 4 = 32 ---------------------------------------------

F_STATES = {
    "future_basic": (b'{"schema_version":2}', "FUTURE_VERSION"),
    "future_extra": (
        b'{"schema_version":3,"execution_policy":"GPU_ONLY","origin":"newer-app"}',
        "FUTURE_VERSION",
    ),
    "future_type": (b'{"schema_version":2,"execution_policy":{"device":[0.5]}}', "FUTURE_VERSION"),
    "broken": (b'{"schema_version":1,"execution_policy":', "INVALID"),
    "type_error": (b'{"schema_version":1,"execution_policy":1}', "INVALID"),
    "utf8": (b'{"schema_version":1,"execution_policy":"\xc3\x28"}', "INVALID"),
    "uninspectable": (v1(GPU), "UNAVAILABLE"),
    "normal": (v1(GPU), "RESTORED"),
}
F_ACTIONS = ("load", "select_save", "reset_confirmed", "reset_cancelled")
F_ROWS = list(itertools.product(tuple(F_STATES), F_ACTIONS))
F_CASES = [pytest.param(*row, id=f"G16-F-{i:02d}") for i, row in enumerate(F_ROWS, 1)]


@pytest.mark.parametrize(("name", "action"), F_CASES)
def test_future_and_damaged_settings_are_kept_until_an_explicit_reset(
    tmp_path: Path, name: str, action: str
) -> None:
    content, loaded = F_STATES[name]
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(content)
    if name == "uninspectable":
        (path.parent / "other-name.json").hardlink_to(path)  # the file cannot be trusted
    worker, views = Manual(), Views()
    controller = PolicyController(DevicePolicyStore(path), worker.submit, views)
    controller.start()
    worker.run(0), worker.deliver(0)
    assert controller.state == loaded
    assert controller.current == (GPU if loaded == "RESTORED" else CPU)
    writes_expected = None
    if action == "select_save":
        controller.select(FALLBACK, user=True)
        worker.run(1), worker.deliver(1)
        expected = {
            "FUTURE_VERSION": "FUTURE_VERSION",
            "INVALID": "INVALID",
            "UNAVAILABLE": "SAVE_FAILED",
            "RESTORED": "SAVED",
        }[loaded]
        assert controller.state == expected and controller.current == FALLBACK
        writes_expected = v1(FALLBACK) if loaded == "RESTORED" else content
    elif action == "reset_confirmed":
        assert controller.view().reset_allowed is (loaded == "INVALID")
        controller.reset(confirmed=True)
        if loaded == "INVALID":
            worker.run(1), worker.deliver(1)
            assert controller.state == "SAVED"
            writes_expected = v1(CPU)  # the current choice replaces only a damaged file
        else:
            assert len(worker.jobs) == 1  # nothing submitted for a kept or valid file
            writes_expected = content
        if loaded == "FUTURE_VERSION":  # even a direct store call never overwrites it
            direct = DevicePolicyStore(path).reset_invalid(
                CPU, observed_revision=None, confirmed=True
            )
            assert (direct.state, direct.reason) == ("REFUSED", "FUTURE_VERSION")
    elif action == "reset_cancelled":
        for _answer in ("No", "Escape"):  # both answers decline; neither writes
            controller.reset(confirmed=False)
        assert len(worker.jobs) == 1
        writes_expected = content
    else:
        writes_expected = content
    assert path.read_bytes() == writes_expected
    assert leftovers(path) == (["other-name.json"] if name == "uninspectable" else [])


# --- N: policy 3 x load/change/reset 3 x canary 4 = 36 ------------------------------

CANARIES = {
    "key": "sk-g16-key-CANARY",
    "credential": "cred-ref-g16-CANARY",
    "grant": "grant-g16-CANARY",
    "body": "body-g16-CANARY",
}
N_ROWS = list(itertools.product(POLICIES, ("load", "change", "reset"), tuple(CANARIES)))
N_CASES = [pytest.param(*row, id=f"G16-N-{i:02d}") for i, row in enumerate(N_ROWS, 1)]
FMT = AudioFormat(48000, 1)


class Leaky(PolicyIo):
    """A writer whose OS error carries the canary; blocks until released if asked."""

    def __init__(self, canary: str, *, fail: bool, gate: threading.Event | None) -> None:
        self.canary, self.fail, self.gate = canary, fail, gate
        self.entered = threading.Event()

    def open_new(self, path: Path) -> Any:
        self.entered.set()
        if self.gate is not None:
            assert self.gate.wait(10)
        if self.fail:
            raise PermissionError("denied " + self.canary)
        return super().open_new(path)


def record_once(root: Path) -> int:
    """A real recording start/submit/stop while the settings worker is blocked."""
    with Library(root) as library:
        service = RecordingService(library, {"mic": FMT}, session_id="n-rec", chunk_frames=480)
        service.start()
        try:
            block = PCMBlock(
                "n-rec",
                "mic",
                service.epochs["mic"],
                0,
                FMT,
                480,
                b"\0\x01" * 480,
                1,
                1,
                device_frame_position=0,
            )
            assert service.submit(block)
            service.stop(timeout=30)
        finally:
            service.join_writer()
        return sum(chunk.frame_count for chunk in library.chunks("n-rec"))


@pytest.mark.parametrize(("policy", "action", "kind"), N_CASES)
def test_only_the_policy_is_stored_and_recording_never_waits(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    caplog: pytest.LogCaptureFixture,
    policy: str,
    action: str,
    kind: str,
) -> None:
    canary = CANARIES[kind]
    caplog.set_level(logging.DEBUG)
    import recoryn.security as security

    def guarded(original: Any) -> Any:
        """Refuse the call on the settings worker only; recording keeps its own SQLite."""

        def call(*args: Any, **kwargs: Any) -> Any:
            if threading.current_thread().name == SETTINGS_THREAD:
                touched.append(getattr(original, "__name__", "?"))
                raise AssertionError("the policy setting touched a vault or SQLite")
            return original(*args, **kwargs)

        return call

    touched: list[str] = []
    monkeypatch.setattr(security, "CredentialVault", guarded(security.CredentialVault))
    monkeypatch.setattr(sqlite3, "connect", guarded(sqlite3.connect))
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    other = other_policy(policy)
    if action == "load":
        path.write_bytes(v1(policy)[:-1] + b',"extra":"' + canary.encode() + b'"}')
    elif action == "change":
        path.write_bytes(v1(other))
    else:
        path.write_bytes(b'{"schema_version":1,"execution_policy":"' + canary.encode() + b'"')
    gate = threading.Event()
    io = Leaky(canary, fail=action == "change", gate=gate if action != "load" else None)
    worker, views = Manual(), Views()
    controller = PolicyController(DevicePolicyStore(path, io=io), worker.submit, views)
    controller.start()
    worker.run(0), worker.deliver(0)
    assert controller.state == ("INVALID" if action != "change" else "RESTORED")
    frames = 0
    if action == "change":
        controller.select(policy, user=True)
    elif action == "reset":
        controller.select(policy, user=False)  # the current choice; never saved by itself
        controller.reset(confirmed=True)
    if action != "load":
        blocked = threading.Thread(target=lambda: worker.run(1))
        blocked.start()
        assert io.entered.wait(10)
        frames = record_once(tmp_path / "library")  # completes while the setting is blocked
        gate.set()
        blocked.join(10)
        worker.deliver(1)
    if action == "change":
        assert (controller.state, controller.current) == ("SAVE_FAILED", policy)
        assert path.read_bytes() == v1(other)  # the failed write left the old file whole
        io.fail = False
        controller.select(policy, user=True)
        worker.run(2), worker.deliver(2)
    if action != "load":
        assert frames == 480
        assert controller.state == "SAVED" and path.read_bytes() == v1(policy)  # two keys only
    texts = " ".join(v.text for v in views.views) + " " + caplog.text
    assert canary not in texts  # neither a label, a reason nor a log line carries it
    refused = DevicePolicyStore(path).save("AUTO", observed_revision=None)
    assert (refused.state, refused.reason) == ("REFUSED", "POLICY_UNSUPPORTED")
    controller.select("AUTO", user=True)  # never a fourth stored policy
    assert controller.current in POLICIES
    assert len(worker.jobs) == {"load": 1, "change": 3, "reset": 2}[action]
    assert touched == [] and worker.worker_threads  # load, save and reset all guarded


def test_declared_integration_denominators_are_complete_and_unique() -> None:
    groups = {"W": (W_CASES, 108, 3), "R": (R_CASES, 72, 2), "F": (F_CASES, 32, 2)}
    groups["N"] = (N_CASES, 36, 2)
    for name, (cases, size, width) in groups.items():
        assert len(cases) == size
        assert [c.id for c in cases] == [f"G16-{name}-{i:0{width}d}" for i in range(1, size + 1)]


# === G-P16b-1 (docs/testing/g16-device-policy-cases.md section 11) =================
# RR (re-query 47), UO (unobserved saves 15), PF (location places 17), RT (replace 8),
# KC (browse/commit/revert 19), X-B1/X-B3 (supplementary). Every expectation is a hand
# literal; the product status text, label or parser is never used to build one.


def rev(content: bytes) -> str:
    """The hand revision of whole bytes: sha256 hex + ":" + size (not the product's)."""
    return hashlib.sha256(content).hexdigest() + ":" + str(len(content))


R = PolicyReadResult  # inputs scripted by hand; never an expected value
URGENT = {"INVALID", "FUTURE_VERSION", "UNAVAILABLE", "SAVE_FAILED", "CONFLICT"}
NOTE = ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)"
SHOWN = {CPU: "CPU_ONLY", GPU: "GPU_ONLY", FALLBACK: "AUTO — GPU 우선, CPU 사용 허용"}
INVALID_BYTES, FUTURE_BYTES = b"{", b'{"schema_version":2}'


def said(policy: str, tail: str) -> str:
    """A whole status sentence by hand: the run label, the tail and the AUTO-free note."""
    return "현재 실행: " + SHOWN[policy] + " · " + tail + ("" if policy == FALLBACK else NOTE)


def t_user(p: str) -> str:
    return said(p, "선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다")


def t_program(p: str) -> str:
    return said(p, "선택 중 · 저장 안 됨, Enter를 누르면 저장합니다")


def t_unobserved(p: str, file: str) -> str:
    tail = f"저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: {SHOWN[file]}). 다시 선택하면 저장합니다"
    return said(p, tail)


T_UNAVAILABLE = said(CPU, "설정 위치 확인 필요 · 저장된 설정을 읽지 못함")
T_RETRYING = said(CPU, "설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다")


class Tick:
    """now = n x 0.01, n = sleeps so far (multiplied); only 0.01 s sleeps are allowed."""

    def __init__(self) -> None:
        self.n = 0

    def monotonic(self) -> float:
        return self.n * 0.01

    def sleep(self, seconds: float) -> None:
        assert seconds == 0.01
        self.n += 1


class Now:
    """The controller's clock: a value each row sets by hand (t0 = 100.0)."""

    def __init__(self, t: float = 100.0) -> None:
        self.t = t

    def __call__(self) -> float:
        return self.t


class ScriptedStore(DevicePolicyStore):
    """Real store; ``load`` first answers scripted results (None = a real load)."""

    def __init__(self, path: Path, script: Any = (), **options: Any) -> None:
        super().__init__(path, **options)
        self.script: list[Any] = list(script)
        self.calls: list[str] = []

    def load(self) -> Any:
        self.calls.append("load")
        if self.script:
            item = self.script.pop(0)
            if item is not None:
                return item
        return super().load()

    def save(self, policy: str, *, observed_revision: str | None) -> Any:
        self.calls.append("save")
        return super().save(policy, observed_revision=observed_revision)

    def reset_invalid(self, policy: str, *, observed_revision: str | None, confirmed: bool) -> Any:
        self.calls.append("reset")
        return super().reset_invalid(
            policy, observed_revision=observed_revision, confirmed=confirmed
        )


class SpyLock:
    """The chain lock with a record of which thread took it (R3-I2 marker count)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self.owners: list[int] = []

    def __enter__(self) -> SpyLock:
        self._lock.acquire()
        self.owners.append(threading.get_ident())
        return self

    def __exit__(self, *exc: object) -> None:
        self._lock.release()


class Rig:
    """A controller over a real TEMP file, a manual FIFO worker and a hand clock."""

    def __init__(
        self,
        tmp_path: Path,
        content: bytes | None,
        script: Any = (),
        *,
        poll: bool = True,
        io: PolicyIo | None = None,
    ) -> None:
        self.path = settings_path(tmp_path)
        self.path.parent.mkdir(parents=True)
        if content is not None:
            self.path.write_bytes(content)
        self.store = ScriptedStore(self.path, script, io=io)
        self.clock, self.worker, self.views = Now(), Manual(), Views()
        # The clock only matters to a poller; rows without one keep the G16 constructor.
        clock = {"monotonic": self.clock} if poll else {}
        self.c = PolicyController(self.store, self.worker.submit, self.views, **clock)
        self.spy = SpyLock()
        self.c._chain.lock = self.spy  # type: ignore[assignment]  # test seam (section 11.3.5)
        if poll:
            self.c.enable_retry_poll()
        self.c.start()

    def step(self, index: int) -> None:
        self.worker.run(index)
        self.worker.deliver(index)

    def announced(self) -> list[str]:
        return [view.state for view in self.views.announced]

    def marker_takes(self, request: Callable[[], None]) -> int:
        """GUI-thread acquisitions of the chain lock during one request call."""
        gui = threading.get_ident()
        before = self.spy.owners.count(gui)
        request()
        return self.spy.owners.count(gui) - before


# --- RR: re-query of a transiently unreadable setting (C-R2) ------------------------

RR_REASONS = ("LOCK_TIMEOUT", "READ_BUSY")
RR_RESULTS = ("DEFAULT", "RESTORED", "INVALID", "FUTURE", "TRANSIENT", "PERMANENT")
RR_PICKS = ("none", "browse")
RR1_ROWS = list(itertools.product(RR_REASONS, RR_RESULTS, RR_PICKS))
RR_CODES = (
    "PATH_NOT_LOCAL",
    "PATH_NOT_ABSOLUTE",
    "PATH_UNSAFE",
    "LOCATION_UNAVAILABLE",
    "IO_ERROR",
)
RR2_ROWS = list(itertools.product(RR_CODES, RR_PICKS))
RR_NAMED = (
    "request_cancels",
    "fifo_marker",
    "third_succeeds",
    "three_failures",
    "closed_before_run",
    "real_store_read_busy",
    "adopted_unshown",
    "closed_then_due",
    "no_poller",
    "shadow_then_commit",
    "two_requests",
    "reset_after_shadow_adoption",
    "select_after_shadow_revert",
)
RR1_CASES = [pytest.param(*row, id=f"G16B-RR-{i:02d}") for i, row in enumerate(RR1_ROWS, 1)]
RR2_CASES = [pytest.param(*row, id=f"G16B-RR-{i:02d}") for i, row in enumerate(RR2_ROWS, 25)]
RR_NAMED_CASES = [pytest.param(n, id=f"G16B-RR-{i:02d}") for i, n in enumerate(RR_NAMED, 35)]


def requery_answer(kind: str, reason: str) -> Any:
    return {
        "DEFAULT": R("DEFAULT", CPU, "ABSENT"),
        "RESTORED": R("RESTORED", GPU, rev(v1(GPU))),
        "INVALID": R("INVALID", CPU, rev(INVALID_BYTES), "SYNTAX"),
        "FUTURE": R("FUTURE_VERSION", CPU, rev(FUTURE_BYTES), "FUTURE_VERSION"),
        "TRANSIENT": R("UNAVAILABLE", CPU, None, reason),
        "PERMANENT": R("UNAVAILABLE", CPU, None, "PATH_UNSAFE"),
    }[kind]


# (result, pick) -> (shown state, current, new announcements, next re-query, text,
#                    reset allowed, read_state, file_policy), by hand (section 11.5.2).
RR1_EXPECT: dict[tuple[str, str], tuple[Any, ...]] = {
    ("DEFAULT", "none"): (
        "DEFAULT",
        CPU,
        [],
        None,
        said(CPU, "저장된 설정 없음 · 기본값"),
        False,
        "DEFAULT",
        None,
    ),
    ("RESTORED", "none"): (
        "RESTORED",
        GPU,
        ["RESTORED"],
        None,
        said(GPU, "저장된 설정 복원됨"),
        False,
        "RESTORED",
        GPU,
    ),
    ("INVALID", "none"): (
        "INVALID",
        CPU,
        ["INVALID"],
        None,
        said(
            CPU,
            "설정 파일 손상 · 저장 안 됨, 다음 시작에 유지되지 않을 수 있음. "
            "‘설정 재설정’으로 교체할 수 있습니다",
        ),
        True,
        "INVALID",
        None,
    ),
    ("FUTURE", "none"): (
        "FUTURE_VERSION",
        CPU,
        ["FUTURE_VERSION"],
        None,
        said(CPU, "다른(새) 버전의 설정을 보존 · 이 버전에서는 저장하지 않음"),
        False,
        "FUTURE_VERSION",
        None,
    ),
    ("TRANSIENT", "none"): ("UNAVAILABLE", CPU, [], 120.0, T_RETRYING, False, "UNAVAILABLE", None),
    ("PERMANENT", "none"): (
        "UNAVAILABLE",
        CPU,
        [],
        None,
        T_UNAVAILABLE,
        False,
        "UNAVAILABLE",
        None,
    ),
    ("DEFAULT", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        None,
        t_user(FALLBACK),
        False,
        "DEFAULT",
        None,
    ),
    ("RESTORED", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        None,
        t_user(FALLBACK),
        False,
        "RESTORED",
        GPU,
    ),
    ("INVALID", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        None,
        said(FALLBACK, "선택 중 · 저장 안 됨 · 설정 파일 손상"),
        True,
        "INVALID",
        None,
    ),
    ("FUTURE", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        None,
        said(FALLBACK, "선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존"),
        False,
        "FUTURE_VERSION",
        None,
    ),
    ("TRANSIENT", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        120.0,
        t_user(FALLBACK),
        False,
        "UNAVAILABLE",
        None,
    ),
    ("PERMANENT", "browse"): (
        "BROWSING",
        FALLBACK,
        [],
        None,
        t_user(FALLBACK),
        False,
        "UNAVAILABLE",
        None,
    ),
}


def transient_start(rig: Rig) -> None:
    """The start load answered a transient code at t0 = 100.0 (a poller is attached)."""
    rig.step(0)
    assert (rig.c.state, rig.c.current, rig.c.next_retry_at()) == ("UNAVAILABLE", CPU, 105.0)
    assert rig.c.view().text == T_RETRYING and rig.announced() == ["UNAVAILABLE"]


@pytest.mark.parametrize(("reason", "kind", "pick"), RR1_CASES)
def test_a_transient_start_is_requeried_without_saving(
    tmp_path: Path, reason: str, kind: str, pick: str
) -> None:
    script = [R("UNAVAILABLE", CPU, None, reason), requery_answer(kind, reason)]
    rig = Rig(tmp_path, None, script)
    transient_start(rig)
    if pick == "browse":
        rig.c.browse(FALLBACK, source="user")
    rig.clock.t = 105.0
    assert rig.c.poll_retry() is True
    rig.step(1)
    state, current, new, due, text, reset, read_state, file_policy = RR1_EXPECT[(kind, pick)]
    view = rig.c.view()
    assert (view.state, view.current, rig.c.next_retry_at()) == (state, current, due)
    assert rig.announced() == ["UNAVAILABLE", *new]
    assert view.text == text and view.reset_allowed is reset
    assert (rig.c.read_state, view.file_policy) == (read_state, file_policy)
    assert rig.store.calls == ["load", "load"] and len(rig.worker.jobs) == 2  # never a save


@pytest.mark.parametrize(("code", "pick"), RR2_CASES)
def test_a_permanent_start_code_is_never_requeried(tmp_path: Path, code: str, pick: str) -> None:
    rig = Rig(tmp_path, None, [R("UNAVAILABLE", CPU, None, code)])
    rig.step(0)
    if pick == "browse":
        rig.c.browse(FALLBACK, source="user")
    assert rig.c.next_retry_at() is None
    rig.clock.t = 1100.0
    assert rig.c.poll_retry() is False
    assert rig.store.calls == ["load"] and len(rig.worker.jobs) == 1
    assert rig.c.view().text == (T_UNAVAILABLE if pick == "none" else t_user(FALLBACK))


class DeniedRead(PolicyIo):
    def __init__(self) -> None:
        self.reads = 0

    def read(self, path: Path, limit: int) -> Any:
        self.reads += 1
        raise PermissionError("G16B sharing violation")


@pytest.mark.parametrize("name", RR_NAMED_CASES)
def test_requery_orders_with_requests_and_closing(tmp_path: Path, name: str) -> None:
    lock_timeout = R("UNAVAILABLE", CPU, None, "LOCK_TIMEOUT")
    read_busy = R("UNAVAILABLE", CPU, None, "READ_BUSY")
    if name == "request_cancels":
        rig = Rig(tmp_path, None, [lock_timeout])
        transient_start(rig)
        rig.clock.t = 103.0
        rig.c.select(FALLBACK, user=True)
        assert rig.c.next_retry_at() is None
        rig.step(1)
        rig.clock.t = 200.0
        assert rig.c.poll_retry() is False
        assert rig.store.calls == ["load", "save"] and rig.c.state == "SAVED"
    elif name in ("fifo_marker", "adopted_unshown", "shadow_then_commit", "two_requests"):
        rig = Rig(tmp_path, v1(GPU), [lock_timeout])
        transient_start(rig)
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is True
        if name == "fifo_marker":  # RR-36: the request comes before the re-query runs
            assert rig.marker_takes(lambda: rig.c.select(FALLBACK, user=True)) == 1
            rig.worker.run(1)
            assert rig.c._chain.revision is None  # nothing adopted after the marker
            rig.worker.run(2)
            views = len(rig.views.views)
            rig.worker.deliver(1)
            assert len(rig.views.views) == views  # an older answer: ignored
            rig.worker.deliver(2)
        elif name == "adopted_unshown":  # RR-41: adopted, not shown, then a request
            rig.worker.run(1)
            assert rig.c._chain.revision == rev(v1(GPU))
            rig.c.select(FALLBACK, user=True)
            rig.worker.deliver(1)
            rig.step(2)
        elif name == "shadow_then_commit":  # RR-44 (N1): shown only in the shadow
            rig.c.browse(FALLBACK, source="user")
            rig.step(1)
            assert (rig.c.state, rig.c.view().file_policy) == ("BROWSING", GPU)
            assert rig.announced() == ["UNAVAILABLE"]
            rig.c.commit()
            rig.step(2)
        else:  # RR-45: two requests take the marker lock once
            takes = rig.marker_takes(lambda: rig.c.select(FALLBACK, user=True))
            takes += rig.marker_takes(lambda: rig.c.select(CPU, user=True))
            assert takes == 1
            for index in (1, 2, 3):
                rig.worker.run(index)
            second, third = rig.worker.jobs[2]["result"], rig.worker.jobs[3]["result"]
            assert (second.state, second.reason) == ("CONFLICT", "UNOBSERVED")
            assert (third.state, third.reason) == ("CONFLICT", "UNOBSERVED")
            for index in (1, 2, 3):
                rig.worker.deliver(index)
        result = rig.worker.jobs[-1]["result"]
        assert (result.state, result.reason) == ("CONFLICT", "UNOBSERVED")
        expected = (CPU, GPU) if name == "two_requests" else (FALLBACK, GPU)
        assert rig.c.state == "CONFLICT" and rig.c.view().text == t_unobserved(*expected)
        assert rig.announced() == ["UNAVAILABLE", "CONFLICT"]
        assert rig.path.read_bytes() == v1(GPU) and rig.store.calls.count("save") == 1
    elif name in ("third_succeeds", "three_failures"):
        last = R("RESTORED", GPU, rev(v1(GPU))) if name == "third_succeeds" else read_busy
        rig = Rig(tmp_path, None, [read_busy, read_busy, read_busy, last])
        rig.step(0)
        for index, due in enumerate((105.0, 120.0, 165.0), 1):
            assert rig.c.next_retry_at() == due
            rig.clock.t = due
            assert rig.c.poll_retry() is True
            rig.step(index)
        if name == "third_succeeds":
            assert (rig.c.state, rig.c.current) == ("RESTORED", GPU)
            assert rig.announced() == ["UNAVAILABLE", "RESTORED"]
        else:
            assert rig.c.next_retry_at() is None
            rig.clock.t = 1000.0
            assert rig.c.poll_retry() is False
            assert rig.c.view().text == T_UNAVAILABLE and rig.store.calls == ["load"] * 4
    elif name == "closed_before_run":
        rig = Rig(tmp_path, None, [lock_timeout])
        transient_start(rig)
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is True
        rig.c.close()
        views = len(rig.views.views)
        rig.step(1)
        assert rig.store.calls == ["load"] and len(rig.views.views) == views
        assert rig.announced() == ["UNAVAILABLE"]
    elif name == "real_store_read_busy":
        path = settings_path(tmp_path)
        path.parent.mkdir(parents=True)
        path.write_bytes(v1(GPU))
        tick, worker, views, clock = Tick(), Manual(), Views(), Now()
        store = DevicePolicyStore(path, io=DeniedRead(), monotonic=tick.monotonic, sleep=tick.sleep)
        controller = PolicyController(store, worker.submit, views, monotonic=clock)
        controller.enable_retry_poll()
        controller.start()
        worker.run(0), worker.deliver(0)
        first = worker.jobs[0]["result"]
        assert (first.state, first.reason, tick.n) == ("UNAVAILABLE", "READ_BUSY", 200)
        assert controller.next_retry_at() == 105.0
    elif name == "closed_then_due":
        rig = Rig(tmp_path, None, [lock_timeout])
        transient_start(rig)
        rig.c.close()
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is False and len(rig.worker.jobs) == 1
    elif name == "reset_after_shadow_adoption":
        # RR-46 (r2, decisions-r5 (a)): R3-I1 before R3-03. A damaged file adopted by a
        # re-query only in the browsing shadow is shown first; the second reset saves.
        rig = Rig(tmp_path, INVALID_BYTES, [lock_timeout])
        transient_start(rig)
        rig.c.browse(GPU, source="user")
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is True
        rig.step(1)
        view = rig.c.view()
        assert (view.state, view.reset_allowed) == ("BROWSING", True)
        assert rig.announced() == ["UNAVAILABLE"]
        rig.c.reset(confirmed=True)
        rig.step(2)
        first = rig.worker.jobs[2]["result"]
        assert (first.state, first.reason) == ("CONFLICT", "UNOBSERVED")
        view = rig.c.view()
        assert (view.state, view.current, view.reset_allowed) == ("INVALID", GPU, True)
        assert rig.path.read_bytes() == INVALID_BYTES  # nothing written
        assert rig.announced() == ["UNAVAILABLE", "INVALID"]
        assert view.text == said(
            GPU,
            "설정 파일 손상 · 저장 안 됨, 다음 시작에 유지되지 않을 수 있음. "
            "‘설정 재설정’으로 교체할 수 있습니다",
        )
        rig.c.reset(confirmed=True)
        rig.step(3)
        second = rig.worker.jobs[3]["result"]
        assert second.state == "SAVED"
        assert (rig.c.state, rig.c.current) == ("SAVED", GPU)
        assert rig.path.read_bytes() == v1(GPU)
        assert rig.store.calls == ["load", "load", "reset", "reset"]
    elif name == "select_after_shadow_revert":
        # RR-47 (r3, decisions-r6 (a)): I-1. A re-query RESTORED adopted only in the
        # browsing shadow and then shown by revert is not a shown re-query: the first
        # request is unobserved (file kept), the second saves.
        rig = Rig(tmp_path, v1(GPU), [lock_timeout])
        transient_start(rig)
        rig.c.browse(FALLBACK, source="user")
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is True
        rig.step(1)
        assert (rig.c.state, rig.c.view().file_policy) == ("BROWSING", GPU)
        assert rig.announced() == ["UNAVAILABLE"]
        rig.c.revert()
        assert (rig.c.state, rig.c.current) == ("RESTORED", GPU)
        assert rig.announced() == ["UNAVAILABLE", "RESTORED"]
        rig.c.select(CPU, user=True)
        rig.step(2)
        first = rig.worker.jobs[2]["result"]
        assert (first.state, first.reason) == ("CONFLICT", "UNOBSERVED")
        assert (rig.c.state, rig.c.current) == ("CONFLICT", CPU)
        assert rig.c.view().text == t_unobserved(CPU, GPU)
        assert rig.announced() == ["UNAVAILABLE", "RESTORED", "CONFLICT"]
        assert rig.path.read_bytes() == v1(GPU)  # nothing written
        rig.c.select(CPU, user=True)
        rig.step(3)
        assert rig.worker.jobs[3]["result"].state == "SAVED"
        assert rig.c.state == "SAVED" and rig.path.read_bytes() == v1(CPU)
        assert rig.store.calls == ["load", "load", "save", "save"]
    else:  # no_poller (RR-43)
        rig = Rig(tmp_path, None, [lock_timeout], poll=False)
        rig.step(0)
        assert rig.c.next_retry_at() is None and rig.c.poll_retry() is False
        assert rig.c.view().text == T_UNAVAILABLE
        rig.clock.t = 10100.0
        assert rig.c.poll_retry() is False and len(rig.worker.jobs) == 1


# --- UO: a save without an observation never overwrites (C-R3) ----------------------

UO_FILES = ("absent", "same", "different", "invalid", "future", "not_local")
UO_ROWS = list(itertools.product(UO_FILES, ("save", "reset")))
UO_CASES = [pytest.param(*row, id=f"G16B-UO-{i:02d}") for i, row in enumerate(UO_ROWS, 1)]
UO_CHAIN_CASES = [
    pytest.param(name, id=f"G16B-UO-{i:02d}")
    for i, name in enumerate(("reselect", "queued", "refused_adopted"), 13)
]
UO_CONTENT = {
    "absent": None,
    "same": v1(CPU),
    "different": v1(GPU),
    "invalid": INVALID_BYTES,
    "future": FUTURE_BYTES,
    "not_local": v1(GPU),
}
# (file, op) -> (state, reason, current state, current policy), by hand (section 11.5.3).
UO_EXPECT = {
    ("absent", "save"): ("SAVED", "", None, None),
    ("absent", "reset"): ("CONFLICT", "NOT_INVALID", "DEFAULT", CPU),
    ("same", "save"): ("CONFLICT", "UNOBSERVED", "RESTORED", CPU),
    ("same", "reset"): ("CONFLICT", "NOT_INVALID", "RESTORED", CPU),
    ("different", "save"): ("CONFLICT", "UNOBSERVED", "RESTORED", GPU),
    ("different", "reset"): ("CONFLICT", "NOT_INVALID", "RESTORED", GPU),
    ("invalid", "save"): ("REFUSED", "RESET_REQUIRED", "INVALID", CPU),
    ("invalid", "reset"): ("CONFLICT", "UNOBSERVED", "INVALID", CPU),
    ("future", "save"): ("REFUSED", "FUTURE_VERSION", "FUTURE_VERSION", CPU),
    ("future", "reset"): ("REFUSED", "FUTURE_VERSION", "FUTURE_VERSION", CPU),
    ("not_local", "save"): ("FAILED", "PATH_NOT_LOCAL", None, None),
    ("not_local", "reset"): ("FAILED", "PATH_NOT_LOCAL", None, None),
}


class CountingIo(PolicyIo):
    """Real OS steps, counted; optional fake drive type, replace and fsync faults."""

    def __init__(self, *, drive: int = 3, replace_fault: Any = None, fsync_fails: int = 0) -> None:
        self.drive, self.replace_fault, self.fsync_fails = drive, replace_fault, fsync_fails
        self.counts = dict.fromkeys(
            ("read", "lstat", "open_new", "replace", "remove", "makedirs", "fsync"), 0
        )
        self.snapshots: list[bytes | None] = []

    def drive_type(self, anchor: str) -> int:
        return self.drive

    def read(self, path: Path, limit: int) -> Any:
        self.counts["read"] += 1
        return super().read(path, limit)

    def lstat(self, path: Path) -> Any:
        self.counts["lstat"] += 1
        return super().lstat(path)

    def open_new(self, path: Path) -> Any:
        self.counts["open_new"] += 1
        return super().open_new(path)

    def fsync(self, stream: Any) -> None:
        self.counts["fsync"] += 1
        if self.counts["fsync"] <= self.fsync_fails:
            raise OSError("G16B fsync failure")
        super().fsync(stream)

    def replace(self, source: Path, target: Path) -> None:
        self.counts["replace"] += 1
        self.snapshots.append(target.read_bytes() if target.exists() else None)
        fault = self.replace_fault
        if fault is not None:
            limit, error = fault
            if limit == "perm" or self.counts["replace"] <= limit:
                raise error("G16B replace refusal")
        super().replace(source, target)

    def remove(self, path: Path) -> None:
        self.counts["remove"] += 1
        super().remove(path)

    def makedirs(self, path: Path) -> None:
        self.counts["makedirs"] += 1
        super().makedirs(path)

    def writes(self) -> int:
        return sum(self.counts[k] for k in ("open_new", "replace", "remove", "makedirs"))


@pytest.mark.parametrize(("file", "op"), UO_CASES)
def test_an_unobserved_save_never_overwrites_an_existing_setting(
    tmp_path: Path, file: str, op: str
) -> None:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    content = UO_CONTENT[file]
    if content is not None:
        path.write_bytes(content)
    io = CountingIo(drive=4 if file == "not_local" else 3)
    store = DevicePolicyStore(path, io=io)
    if op == "save":
        result = store.save(CPU, observed_revision=None)
    else:
        result = store.reset_invalid(CPU, observed_revision=None, confirmed=True)
    state, reason, current_state, current_policy = UO_EXPECT[(file, op)]
    assert (result.state, result.reason) == (state, reason)
    current = result.current
    observed = (current.state, current.policy) if current is not None else (None, None)
    assert observed == (current_state, current_policy)
    if (file, op) == ("absent", "save"):
        assert path.read_bytes() == v1(CPU)
    else:
        assert (path.read_bytes() if path.exists() else None) == content
        assert io.writes() == 0
    assert leftovers(path) == []


@pytest.mark.parametrize("name", UO_CHAIN_CASES)
def test_an_unobserved_conflict_is_shown_before_any_save(tmp_path: Path, name: str) -> None:
    content = INVALID_BYTES if name == "refused_adopted" else v1(GPU)
    rig = Rig(tmp_path, content, [R("UNAVAILABLE", CPU, None, "LOCK_TIMEOUT")], poll=False)
    rig.step(0)
    if name == "reselect":
        rig.c.select(CPU, user=True)
        rig.step(1)
        assert (rig.c.state, rig.c.view().file_policy) == ("CONFLICT", GPU)
        assert rig.c.view().text == t_unobserved(CPU, GPU)
        assert rig.announced() == ["UNAVAILABLE", "CONFLICT"] and rig.path.read_bytes() == v1(GPU)
        rig.c.select(CPU, user=True)
        rig.step(2)
        assert rig.c.state == "SAVED" and rig.path.read_bytes() == v1(CPU)
    elif name == "queued":
        rig.c.select(CPU, user=True)
        rig.c.select(FALLBACK, user=True)
        rig.worker.run(1), rig.worker.run(2)
        first, second = rig.worker.jobs[1]["result"], rig.worker.jobs[2]["result"]
        assert (first.state, first.reason) == ("CONFLICT", "UNOBSERVED")
        assert (second.state, second.reason) == ("CONFLICT", "UNOBSERVED")
        rig.worker.deliver(1), rig.worker.deliver(2)
        assert rig.c.state == "CONFLICT" and rig.c.view().text == t_unobserved(FALLBACK, GPU)
        assert rig.store.calls.count("save") == 1 and rig.path.read_bytes() == v1(GPU)
    else:
        rig.c.select(GPU, user=True)
        rig.step(1)
        refused = rig.worker.jobs[1]["result"]
        assert (refused.state, refused.reason) == ("REFUSED", "RESET_REQUIRED")
        assert rig.c.state == "INVALID" and rig.c.view().reset_allowed is True
        rig.c.reset(confirmed=True)
        rig.step(2)
        assert rig.c.state == "SAVED" and rig.store.calls == ["load", "save", "reset"]
        assert "CONFLICT" not in rig.announced() and rig.path.read_bytes() == v1(GPU)


# --- PF: a non-regular entry on the location is PATH_UNSAFE (C-R4) -------------------

PF_PLACES = ("localappdata", "recoryn", "preferences", "setting_dir", "lock_dir")
PF_ROWS = list(itertools.product(PF_PLACES, ("load", "save", "reset")))
PF_CASES = [pytest.param(*row, id=f"G16B-PF-{i:02d}") for i, row in enumerate(PF_ROWS, 1)]


def snapshot(root: Path) -> list[tuple[str, str, bytes | None]]:
    """Every entry under root with its kind and bytes (nothing followed)."""
    found = []
    for folder, dirs, names in os.walk(root):
        for name in sorted(dirs):
            found.append((os.path.relpath(os.path.join(folder, name), root), "dir", None))
        for name in sorted(names):
            full = os.path.join(folder, name)
            found.append((os.path.relpath(full, root), "file", Path(full).read_bytes()))
    return sorted(found)


def place(root: Path, where: str) -> Path:
    """Put the wrong kind of entry at one place; returns the setting path."""
    appdata = root / "LocalAppData"
    setting = appdata / "Recoryn" / "preferences" / "device-policy.json"
    if where == "localappdata":
        appdata.write_bytes(b"g16b")
    elif where == "recoryn":
        appdata.mkdir()
        (appdata / "Recoryn").write_bytes(b"g16b")
    elif where == "preferences":
        (appdata / "Recoryn").mkdir(parents=True)
        (appdata / "Recoryn" / "preferences").write_bytes(b"g16b")
    elif where == "setting_dir":
        setting.mkdir(parents=True)
    else:
        setting.parent.mkdir(parents=True)
        setting.write_bytes(v1(GPU))
        setting.with_name("device-policy.lock").mkdir()
    return setting


@pytest.mark.parametrize(("where", "op"), PF_CASES)
def test_a_wrong_kind_of_entry_on_the_location_is_unsafe(
    tmp_path: Path, where: str, op: str
) -> None:
    root = tmp_path / "pf"
    root.mkdir()
    setting = place(root, where)
    before = snapshot(root)
    store = DevicePolicyStore(setting)
    if op == "load":
        worker, views = Manual(), Views()
        controller = PolicyController(store, worker.submit, views)
        controller.start()
        worker.run(0), worker.deliver(0)
        read = worker.jobs[0]["result"]
        assert (read.state, read.reason, read.policy) == ("UNAVAILABLE", "PATH_UNSAFE", CPU)
        assert controller.state == "UNAVAILABLE"
        assert [v.state for v in views.announced] == ["UNAVAILABLE"]
    else:
        if op == "save":
            result = store.save(GPU, observed_revision=None)
        else:
            result = store.reset_invalid(CPU, observed_revision=None, confirmed=True)
        assert (result.state, result.reason) == ("FAILED", "PATH_UNSAFE")
    assert snapshot(root) == before  # nothing created, changed or removed


PF_NAMED_CASES = [
    pytest.param("all_absent", id="G16B-PF-16"),
    pytest.param("not_local", id="G16B-PF-17"),
]


@pytest.mark.parametrize("name", PF_NAMED_CASES)
def test_absent_places_read_once_and_a_remote_location_is_never_inspected(
    tmp_path: Path, name: str
) -> None:
    setting = settings_path(tmp_path)
    tick = Tick()
    io = CountingIo(drive=4 if name == "not_local" else 3)
    store = DevicePolicyStore(setting, io=io, monotonic=tick.monotonic, sleep=tick.sleep)
    read = store.load()
    if name == "not_local":
        assert (read.state, read.reason) == ("UNAVAILABLE", "PATH_NOT_LOCAL")
        assert io.counts["lstat"] == 0
        return
    assert (read.state, read.revision, io.counts["read"], tick.n) == ("DEFAULT", "ABSENT", 1, 0)
    assert store.save(GPU, observed_revision="ABSENT").state == "SAVED"
    assert setting.read_bytes() == v1(GPU)


# --- RT: a transiently refused replace (C-R5, tests only) ---------------------------

RT_ROWS = list(itertools.product(("once", "199", "over"), ("absent", "restored")))
RT_CASES = [pytest.param(*row, id=f"G16B-RT-{i:02d}") for i, row in enumerate(RT_ROWS, 1)]
RT_FAULTS: dict[str, Any] = {"once": 1, "199": 199, "over": "perm"}
# fault -> (state, reason, replace calls, sleeps), by hand (section 11.5.5).
RT_EXPECT = {
    "once": ("SAVED", "", 2, 1),
    "199": ("SAVED", "", 200, 199),
    "over": ("FAILED", "WRITE_FAILED", 201, 200),
}


def rt_store(tmp_path: Path, io: CountingIo, existing: str) -> tuple[Any, Path, Tick, str]:
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    if existing == "restored":
        path.write_bytes(v1(CPU))
    tick = Tick()
    store = DevicePolicyStore(path, io=io, monotonic=tick.monotonic, sleep=tick.sleep)
    return store, path, tick, rev(v1(CPU)) if existing == "restored" else "ABSENT"


@pytest.mark.parametrize(("fault", "existing"), RT_CASES)
def test_a_refused_replace_is_retried_within_the_call(
    tmp_path: Path, fault: str, existing: str
) -> None:
    io = CountingIo(replace_fault=(RT_FAULTS[fault], PermissionError))
    store, path, tick, observed = rt_store(tmp_path, io, existing)
    original = path.read_bytes() if path.exists() else None
    result = store.save(GPU, observed_revision=observed)
    state, reason, replaces, sleeps = RT_EXPECT[fault]
    assert (result.state, result.reason, io.counts["replace"], tick.n) == (
        state,
        reason,
        replaces,
        sleeps,
    )
    if state == "SAVED":
        assert path.read_bytes() == v1(GPU)
    else:
        assert (path.read_bytes() if path.exists() else None) == original
        assert set(io.snapshots) == {original}  # the target was whole at every attempt
    assert leftovers(path) == []


RT_NAMED_CASES = [
    pytest.param("fresh_after", id="G16B-RT-07"),
    pytest.param("other", id="G16B-RT-08"),
]


@pytest.mark.parametrize("name", RT_NAMED_CASES)
def test_a_failed_replace_leaves_nothing_lasting(tmp_path: Path, name: str) -> None:
    error = PermissionError if name == "fresh_after" else OSError
    limit = "perm" if name == "fresh_after" else 1
    io = CountingIo(replace_fault=(limit, error))
    store, path, tick, observed = rt_store(tmp_path, io, "restored")
    result = store.save(GPU, observed_revision=observed)
    assert (result.state, result.reason) == ("FAILED", "WRITE_FAILED")
    if name == "other":
        assert (io.counts["replace"], tick.n) == (1, 0) and path.read_bytes() == v1(CPU)
    else:
        io.replace_fault, io.counts["replace"] = None, 0
        assert store.save(GPU, observed_revision=observed).state == "SAVED"
        assert io.counts["replace"] == 1 and path.read_bytes() == v1(GPU)
    assert leftovers(path) == []


# --- KC: browse, commit and revert (C-R6, C-R7) -------------------------------------

KC_NAMES = (
    "load_commit",
    "load_revert",
    "saved_commit",
    "saved_revert",
    "conflict_commit",
    "conflict_revert",
    "failed_commit",
    "failed_revert",
    "revert_only",
    "commit_only",
    "revert_then_load",
    "revert_then_saved",
    "revert_then_requery",
    "no_store",
    "implicit_unbrowsed",
    "implicit_program",
    "revert_unbrowsed",
    "loading_enter",
    "browsing_reset",
)
KC_CASES = [pytest.param(n, id=f"G16B-KC-{i:02d}") for i, n in enumerate(KC_NAMES, 1)]


def browsing_quiet(rig: Rig, said_before: list[str]) -> None:
    """While browsing, the display stays BROWSING and nothing is announced."""
    assert rig.c.state == "BROWSING" and rig.announced() == said_before


@pytest.mark.parametrize("name", KC_CASES)
def test_a_browsed_choice_is_saved_only_when_committed(tmp_path: Path, name: str) -> None:
    if name in ("load_commit", "load_revert"):
        rig = Rig(tmp_path, v1(FALLBACK), poll=False)
        rig.c.browse(GPU)
        browsing_quiet(rig, [])
        rig.step(0)
        browsing_quiet(rig, [])
        assert (rig.c.current, rig.c.view().file_policy) == (GPU, FALLBACK)
        if name == "load_commit":
            rig.c.commit()
            assert rig.c.state == "SAVING"
            rig.step(1)
            assert (rig.c.state, rig.c.current) == ("SAVED", GPU)
            assert rig.announced() == ["SAVED"] and rig.path.read_bytes() == v1(GPU)
        else:
            rig.c.revert()
            assert (rig.c.state, rig.c.current) == ("RESTORED", FALLBACK)
            assert rig.announced() == ["RESTORED"] and len(rig.worker.jobs) == 1
            assert rig.path.read_bytes() == v1(FALLBACK)
    elif name in ("saved_commit", "saved_revert"):
        rig = Rig(tmp_path, v1(CPU), poll=False)
        rig.step(0)
        rig.c.select(GPU, user=True)
        rig.c.browse(FALLBACK)
        rig.step(1)
        browsing_quiet(rig, ["RESTORED"])
        assert rig.c.view().file_policy == GPU
        if name == "saved_commit":
            rig.c.commit()
            rig.step(2)
            assert (rig.c.state, rig.c.current) == ("SAVED", FALLBACK)
            assert rig.announced() == ["RESTORED", "SAVED"]
            assert rig.store.calls.count("save") == 2 and rig.path.read_bytes() == v1(FALLBACK)
        else:
            rig.c.revert()
            assert (rig.c.state, rig.c.current) == ("SAVED", GPU)
            assert rig.announced() == ["RESTORED"] and rig.path.read_bytes() == v1(GPU)
    elif name in ("conflict_commit", "conflict_revert"):
        rig = Rig(tmp_path, v1(CPU), poll=False)
        rig.step(0)
        rig.c.select(GPU, user=True)
        other = DevicePolicyStore(rig.path).save(FALLBACK, observed_revision=rev(v1(CPU)))
        assert other.state == "SAVED"
        rig.c.browse(CPU)
        rig.step(1)
        browsing_quiet(rig, ["RESTORED"])
        assert rig.c.view().file_policy == FALLBACK
        if name == "conflict_commit":
            rig.c.commit()
            rig.worker.run(2)
            queued = rig.worker.jobs[2]["result"]
            assert (queued.state, queued.reason) == ("CONFLICT", "REVISION")
            assert rig.store.calls.count("save") == 1
            rig.worker.deliver(2)
            assert rig.c.state == "CONFLICT" and rig.announced() == ["RESTORED", "CONFLICT"]
            assert rig.c._chain.revision == rev(v1(FALLBACK))  # adopted when shown
            assert rig.path.read_bytes() == v1(FALLBACK)
        else:
            rig.c.revert()
            assert (rig.c.state, rig.c.current) == ("CONFLICT", GPU)
            assert rig.announced() == ["RESTORED", "CONFLICT"]
            assert rig.c._chain.revision == rev(v1(FALLBACK))
            rig.c.commit()
            rig.step(2)
            assert rig.c.state == "SAVED" and rig.path.read_bytes() == v1(GPU)
    elif name in ("failed_commit", "failed_revert"):
        rig = Rig(tmp_path, v1(CPU), poll=False, io=CountingIo(fsync_fails=1))
        rig.step(0)
        rig.c.select(GPU, user=True)
        rig.c.browse(FALLBACK)
        rig.step(1)
        browsing_quiet(rig, ["RESTORED"])
        if name == "failed_commit":
            rig.c.commit()
            rig.step(2)
            assert rig.c.state == "SAVED" and rig.store.calls.count("save") == 2
            assert rig.path.read_bytes() == v1(FALLBACK)
        else:
            rig.c.revert()
            assert (rig.c.state, rig.c.current) == ("SAVE_FAILED", GPU)
            assert rig.announced() == ["RESTORED", "SAVE_FAILED"]
            assert rig.path.read_bytes() == v1(CPU)
    elif name == "revert_only":
        rig = Rig(tmp_path, v1(CPU), poll=False)
        rig.step(0)
        generation = rig.c._generation
        rig.c.browse(GPU)
        rig.c.revert()
        assert (rig.c.state, rig.c.current, rig.c._generation) == ("RESTORED", CPU, generation)
        assert rig.announced() == ["RESTORED"] and len(rig.worker.jobs) == 1
    elif name == "commit_only":
        rig = Rig(tmp_path, v1(CPU), poll=False)
        rig.step(0)
        identity = os.stat(rig.path).st_ino, os.stat(rig.path).st_mtime_ns
        rig.c.commit()
        rig.step(1)
        assert rig.c.state == "SAVED" and rig.announced() == ["RESTORED", "SAVED"]
        assert len(rig.worker.jobs) == 2 and rig.path.read_bytes() == v1(CPU)
        assert (os.stat(rig.path).st_ino, os.stat(rig.path).st_mtime_ns) == identity
    elif name == "revert_then_load":
        rig = Rig(tmp_path, v1(FALLBACK), poll=False)
        rig.c.browse(GPU)
        rig.c.revert()
        assert (rig.c.state, rig.c.current, rig.announced()) == ("LOADING", CPU, [])
        rig.step(0)
        assert (rig.c.state, rig.c.current) == ("RESTORED", FALLBACK)
        assert rig.announced() == ["RESTORED"]
    elif name == "revert_then_saved":
        rig = Rig(tmp_path, v1(GPU), poll=False)
        rig.step(0)
        rig.c.select(FALLBACK, user=True)
        rig.c.browse(CPU)
        rig.c.revert()
        assert (rig.c.state, rig.c.current, rig.announced()) == ("SAVING", FALLBACK, ["RESTORED"])
        rig.step(1)
        assert (rig.c.state, rig.c.current) == ("SAVED", FALLBACK)
        assert rig.announced() == ["RESTORED", "SAVED"] and rig.path.read_bytes() == v1(FALLBACK)
    elif name == "revert_then_requery":
        rig = Rig(tmp_path, v1(FALLBACK), [R("UNAVAILABLE", CPU, None, "LOCK_TIMEOUT")])
        transient_start(rig)
        rig.clock.t = 105.0
        assert rig.c.poll_retry() is True
        rig.c.browse(GPU)
        rig.c.revert()
        rig.step(1)
        assert (rig.c.state, rig.c.current) == ("RESTORED", FALLBACK)
        assert rig.announced() == ["UNAVAILABLE", "RESTORED"]
    elif name == "no_store":
        worker, views = Manual(), Views()
        controller = PolicyController(None, worker.submit, views)
        controller.start()
        controller.browse(GPU)
        controller.commit()
        controller.revert()
        controller.browse(FALLBACK)
        controller.commit(implicit=True)
        assert {v.state for v in views.views} == {"NO_STORE"} and controller.current == FALLBACK
        assert worker.jobs == []
        assert controller.view().text == (
            "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 이 창은 설정을 저장하지 않음"
        )
    elif name == "implicit_unbrowsed":
        rig = Rig(tmp_path, v1(GPU), poll=False)
        rig.step(0)
        views = len(rig.views.views)
        rig.c.commit(implicit=True)
        assert (len(rig.worker.jobs), rig.c.state, len(rig.views.views)) == (1, "RESTORED", views)
        assert rig.announced() == ["RESTORED"]
    elif name == "implicit_program":
        rig = Rig(tmp_path, v1(CPU), poll=False)
        rig.step(0)
        rig.c.browse(GPU, source="program")
        rig.c.commit(implicit=True)
        assert (len(rig.worker.jobs), rig.c.state) == (1, "BROWSING")
        assert rig.c.view().text == t_program(GPU)
        rig.c.commit()
        rig.step(1)
        assert rig.c.state == "SAVED" and rig.path.read_bytes() == v1(GPU)
    elif name == "revert_unbrowsed":
        rig = Rig(tmp_path, v1(GPU), poll=False)
        rig.step(0)
        generation, views = rig.c._generation, len(rig.views.views)
        rig.c.revert()
        assert (rig.c.state, rig.c.current, rig.c._generation) == ("RESTORED", GPU, generation)
        assert len(rig.views.views) == views and rig.announced() == ["RESTORED"]
    elif name == "loading_enter":
        rig = Rig(tmp_path, v1(GPU), poll=False)
        views = len(rig.views.views)
        rig.c.commit()
        assert (len(rig.worker.jobs), rig.c.state, len(rig.views.views)) == (1, "LOADING", views)
        rig.step(0)
        assert (rig.c.state, rig.c.current) == ("RESTORED", GPU)
        assert rig.announced() == ["RESTORED"] and rig.path.read_bytes() == v1(GPU)
    else:  # browsing_reset (R3-03)
        rig = Rig(tmp_path, INVALID_BYTES, poll=False)
        rig.step(0)
        assert rig.c.state == "INVALID" and rig.c.view().reset_allowed is True
        rig.c.browse(GPU)
        view = rig.c.view()
        assert (view.state, view.reset_allowed) == ("BROWSING", True)
        assert view.text == said(GPU, "선택 중 · 저장 안 됨 · 설정 파일 손상")
        rig.c.reset(confirmed=True)
        assert rig.c.state == "SAVING"
        rig.step(1)
        assert (rig.c.state, rig.c.current) == ("SAVED", GPU)
        assert rig.store.calls.count("reset") == 1 and rig.path.read_bytes() == v1(GPU)


# --- X-B: supplementary rows (outside the denominator) ------------------------------

HOLDER = """
import ctypes, sys, time
from ctypes import wintypes
kernel = ctypes.windll.kernel32
kernel.CreateFileW.restype = wintypes.HANDLE
kernel.CreateFileW.argtypes = [
    wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
    wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE,
]
handle = kernel.CreateFileW(sys.argv[1], 0x80000000, 0, None, 3, 0x80, None)
assert handle not in (None, ctypes.c_void_p(-1).value), ctypes.GetLastError()
print("HELD", flush=True)
time.sleep(float(sys.argv[2]))
kernel.CloseHandle(handle)
print("RELEASED", flush=True)
"""


def hold(path: Path, seconds: float) -> Any:
    """A child process that opens the setting without sharing for ``seconds``."""
    child = subprocess.Popen(
        [sys.executable, "-I", "-c", HOLDER, str(path), str(seconds)],
        stdout=subprocess.PIPE,
        text=True,
    )
    assert child.stdout is not None and child.stdout.readline().strip() == "HELD"
    return child


@pytest.mark.skipif(sys.platform != "win32", reason="a sharing violation needs Windows")
def test_a_setting_held_by_another_process_is_read_after_it_is_released(
    tmp_path: Path,
) -> None:
    """G16B-X-B1 (real time, about 8 s): a 1.0 s hold is outlasted by the read retry; a
    3.0 s hold ends the load as READ_BUSY and the 5 s re-query restores the setting."""
    path = settings_path(tmp_path)
    path.parent.mkdir(parents=True)
    path.write_bytes(v1(GPU))
    slept: list[float] = []

    def sleep(seconds: float) -> None:
        slept.append(seconds)
        time.sleep(seconds)

    child = hold(path, 1.0)
    try:
        read = DevicePolicyStore(path, sleep=sleep).load()
        assert (read.state, read.policy) == ("RESTORED", GPU) and slept
    finally:
        assert child.wait(30) == 0
        assert child.stdout is not None
        child.stdout.close()
    worker, views = Manual(), Views()
    controller = PolicyController(DevicePolicyStore(path), worker.submit, views)
    controller.enable_retry_poll()
    child = hold(path, 3.0)
    try:
        controller.start()
        worker.run(0), worker.deliver(0)
        delivered = time.monotonic()
        first = worker.jobs[0]["result"]
        assert (first.state, first.reason) == ("UNAVAILABLE", "READ_BUSY")
        due = controller.next_retry_at()
        assert due is not None and delivered - 0.5 < due - 5.0 <= delivered
        time.sleep(max(0.0, due - time.monotonic()) + 0.05)
        assert controller.poll_retry() is True
        worker.run(1), worker.deliver(1)
        assert (controller.state, controller.current) == ("RESTORED", GPU)
    finally:
        assert child.wait(30) == 0
        assert child.stdout is not None
        child.stdout.close()


def test_a_choice_made_while_the_setting_was_unreadable_shows_the_other_writer_first(
    tmp_path: Path,
) -> None:
    """G16B-X-B3 (01b counterexample B): unreadable at start, another writer saves AUTO,
    the user picks CPU_ONLY: a CONFLICT that keeps the AUTO bytes; picking again saves."""
    rig = Rig(tmp_path, None, [R("UNAVAILABLE", CPU, None, "LOCK_TIMEOUT")], poll=False)
    rig.step(0)
    other = DevicePolicyStore(rig.path).save(FALLBACK, observed_revision="ABSENT")
    assert other.state == "SAVED"
    rig.c.select(CPU, user=True)
    rig.step(1)
    result = rig.worker.jobs[1]["result"]
    assert (result.state, result.reason) == ("CONFLICT", "UNOBSERVED")
    assert rig.c.state == "CONFLICT" and rig.path.read_bytes() == v1(FALLBACK)
    rig.c.select(CPU, user=True)
    rig.step(2)
    assert rig.c.state == "SAVED" and rig.path.read_bytes() == v1(CPU)


def test_declared_g16b_integration_denominators_are_complete_and_unique() -> None:
    """Census (section 11.3.1): ids and axis order of every G-P16b-1 family, by hand."""
    rr = RR1_CASES + RR2_CASES + RR_NAMED_CASES
    assert RR1_ROWS == [(r, k, p) for r in RR_REASONS for k in RR_RESULTS for p in RR_PICKS]
    assert RR2_ROWS == [(c, p) for c in RR_CODES for p in RR_PICKS]
    assert len(RR1_ROWS) == 24 and len(RR2_ROWS) == 10 and len(RR_NAMED) == 13
    assert [c.id for c in rr] == [f"G16B-RR-{i:02d}" for i in range(1, 48)]
    assert [c.id for c in UO_CASES + UO_CHAIN_CASES] == [f"G16B-UO-{i:02d}" for i in range(1, 16)]
    assert UO_ROWS == [(f, o) for f in UO_FILES for o in ("save", "reset")]
    pf = PF_CASES + PF_NAMED_CASES
    assert [c.id for c in pf] == [f"G16B-PF-{i:02d}" for i in range(1, 18)]
    assert PF_ROWS == [(w, o) for w in PF_PLACES for o in ("load", "save", "reset")]
    assert [c.id for c in RT_CASES + RT_NAMED_CASES] == [f"G16B-RT-{i:02d}" for i in range(1, 9)]
    assert [c.id for c in KC_CASES] == [f"G16B-KC-{i:02d}" for i in range(1, 20)]
    assert set(RR1_EXPECT) == {(k, p) for k in RR_RESULTS for p in RR_PICKS}
    assert set(UO_EXPECT) == set(UO_ROWS) and len(KC_NAMES) == len(set(KC_NAMES)) == 19
