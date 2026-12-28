"""TEST-RESIDUAL-GUARD: the session-end check for non-daemon threads and the running watchdog of
tests/conftest.py (class _ResidualGuard), driven through child pytest runs in a temporary project
that carries this repository's conftest bytes.

Rows: docs/testing/test-residual-guard-cases.md (build/test-residual-guard/impl/case-space.md and its
addenda). Each child gets small ini values; faulthandler_exit_on_timeout comes from this
repository's pyproject.toml as it is. Verdicts are exit codes, the closed guard lines, the stack
dump's function names, wall-clock bounds and the last summary line.
"""

from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
import textwrap
import threading
import time
import tomllib
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

pytestmark = pytest.mark.integration

ROOT = Path(__file__).resolve().parents[2]
CONFTEST = Path(__file__).resolve().parents[1] / "conftest.py"
SRC = ROOT / "src"
HEADER = re.compile(
    r"^TEST-RESIDUAL-GUARD: (\d+) non-daemon thread\(s\) still alive ([0-9.]+) s after the"
    r" session \(pytest exit (\d+)\); exit (\d+)$"
)
NOTICE = re.compile(
    r"^TEST-RESIDUAL-GUARD: (\d+) thread\(s\) ended ([0-9.]+) s after the session: (.+)$"
)
THREAD = re.compile(r"^TEST-RESIDUAL-GUARD:   (\S+) ident=(\d+) first seen after (.+)$")
DIAG = re.compile(r"^TEST-RESIDUAL-GUARD: (\S+) running ([0-9.]+) s \(diagnostic, no exit\)$")
WATCHDOG = re.compile(
    r"^TEST-RESIDUAL-GUARD: watchdog: (.+) ([0-9.]+) s without progress after (.+); exit 8$"
)
# Addendum 1: the session-end rows keep the watchdog out of their verdicts (diag 30, backstop
# 60, phase 60); the running rows use the sealed small values.
A_INI: dict[str, Any] = {
    "residual_guard_grace_s": 3,
    "residual_guard_interrupted_grace_s": 1,
    "residual_guard_notice_s": 0.5,
    "residual_guard_diag_s": 30,
    "residual_guard_test_backstop_s": 60,
    "residual_guard_phase_s": 60,
    "residual_guard_final_s": 3,
    "faulthandler_timeout": 30,
}
B_INI: dict[str, Any] = {
    **A_INI,
    "residual_guard_diag_s": 1,
    "residual_guard_test_backstop_s": 4,
    "residual_guard_phase_s": 2,
    "faulthandler_timeout": 3,
}
HOLD = """
import threading


def hold_forever():
    threading.Event().wait()
"""


def repository_exit_on_timeout() -> Any:
    """faulthandler_exit_on_timeout exactly as this tree's pyproject.toml sets it (or absent)."""
    options = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    return options["tool"]["pytest"]["ini_options"].get("faulthandler_exit_on_timeout")


@dataclass
class Child:
    code: int | None  # None: still running at the row's bound and killed
    out: str
    err: str
    wall: float

    def lines(self, pattern: re.Pattern[str]) -> list[re.Match[str]]:
        return [m for m in (pattern.match(line) for line in self.err.splitlines()) if m]

    @property
    def guard_lines(self) -> list[str]:
        return [line for line in self.err.splitlines() if line.startswith("TEST-RESIDUAL-GUARD:")]

    @property
    def last_out(self) -> str:
        lines = [line for line in self.out.splitlines() if line.strip()]
        return lines[-1] if lines else ""


def child(
    tmp_path: Path,
    body: str,
    *,
    ini: dict[str, Any],
    args: tuple[str, ...] = (),
    plugin: str | None = None,
    bound: float = 30.0,
) -> Child:
    project = tmp_path / "project"
    project.mkdir()
    raw = CONFTEST.read_bytes()
    (project / "conftest.py").write_bytes(raw)
    copied = (project / "conftest.py").read_bytes()
    assert hashlib.sha256(copied).hexdigest() == hashlib.sha256(raw).hexdigest()
    lines = ["[pytest]", *(f"{key} = {value}" for key, value in ini.items())]
    exit_on_timeout = repository_exit_on_timeout()
    if exit_on_timeout is not None:
        lines.append(f"faulthandler_exit_on_timeout = {'true' if exit_on_timeout else 'false'}")
    (project / "pytest.ini").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (project / "test_case.py").write_text(textwrap.dedent(body), encoding="utf-8")
    command = [sys.executable, "-X", "utf8", "-m", "pytest", "-c", "pytest.ini", "-q"]
    command += ["-p", "no:cacheprovider"]
    if plugin is not None:
        (project / "stallplug.py").write_text(textwrap.dedent(plugin), encoding="utf-8")
        command += ["-p", "stallplug"]
    command += [*args, "test_case.py"]
    env = dict(os.environ)
    env.pop("PYTEST_ADDOPTS", None)
    env.update(
        PYTHONPATH=os.pathsep.join([str(SRC), str(project)]),
        QT_QPA_PLATFORM="offscreen",
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONNOUSERSITE="1",
        RESIDUAL_GUARD_CONFTEST=str(CONFTEST),
        RESIDUAL_GUARD_EXIT_ON_TIMEOUT=str(exit_on_timeout),
    )
    started = time.monotonic()
    try:
        done = subprocess.run(command, cwd=project, env=env, capture_output=True, timeout=bound)
        code, out, err = done.returncode, done.stdout, done.stderr
    except subprocess.TimeoutExpired as expired:
        code, out, err = None, expired.stdout or b"", expired.stderr or b""
    wall = time.monotonic() - started
    return Child(code, out.decode("utf-8", "replace"), err.decode("utf-8", "replace"), wall)


def one_header(run: Child) -> re.Match[str]:
    headers = run.lines(HEADER)
    assert len(headers) == 1, run.err
    return headers[0]


def seen(run: Child) -> dict[str, str]:
    return {match.group(1): match.group(3) for match in run.lines(THREAD)}


# --- S: structure (in-process) --------------------------------------------------------------


def test_rg_s01_the_stdlib_private_names_exist() -> None:
    import concurrent.futures.process as pool_process
    import concurrent.futures.thread as pool_thread

    assert callable(threading._register_atexit)  # type: ignore[attr-defined]
    assert hasattr(pool_thread, "_threads_queues") and hasattr(pool_thread, "_shutdown")
    assert hasattr(pool_thread, "_global_shutdown_lock")
    assert hasattr(pool_process, "_global_shutdown") and hasattr(pool_process, "_threads_wakeups")


def test_rg_s02_defaults_and_the_repository_faulthandler_lines(
    request: pytest.FixtureRequest,
) -> None:
    config = request.config
    defaults = {
        "residual_guard_grace_s": 120.0,
        "residual_guard_interrupted_grace_s": 10.0,
        "residual_guard_notice_s": 1.0,
        "residual_guard_diag_s": 600.0,
        "residual_guard_test_backstop_s": 1260.0,
        "residual_guard_phase_s": 1200.0,
        "residual_guard_final_s": 300.0,
    }
    assert {name: float(config.getini(name)) for name in defaults} == defaults
    assert float(config.getini("faulthandler_timeout")) == 1200.0
    assert config.getini("faulthandler_exit_on_timeout") is True


def test_rg_s03_the_watchdog_is_one_daemon_thread() -> None:
    watchdogs = [t for t in threading.enumerate() if t.name == "pytest-residual-guard-watchdog"]
    assert len(watchdogs) == 1
    assert watchdogs[0].daemon is True and watchdogs[0].is_alive()


def test_rg_s04_registered_by_name_and_pdb_pauses_the_watchdog(
    request: pytest.FixtureRequest,
) -> None:
    guard = request.config.pluginmanager.get_plugin("test-residual-guard")
    assert guard is not None and type(guard).__name__ == "_ResidualGuard"
    before = guard.beat_at
    guard.pytest_enter_pdb()
    try:
        assert guard.paused is True
    finally:
        guard.pytest_leave_pdb()
    assert guard.paused is False and guard.beat_at > before


# --- A: the session end ---------------------------------------------------------------------


def test_rg_a01_no_residual_no_line(tmp_path: Path) -> None:
    run = child(tmp_path, "def test_x():\n    pass\n", ini=A_INI)
    assert run.code == 0 and run.guard_lines == [] and run.wall < 5.0, run.err


@pytest.mark.parametrize(
    ("seconds", "noticed"), [(1.5, True), (0.2, False)], ids=["RG-A02", "RG-A03"]
)
def test_rg_a02_a03_a_thread_that_ends_in_the_grace(
    tmp_path: Path, seconds: float, noticed: bool
) -> None:
    body = f"""
    import threading, time
    def test_x():
        threading.Thread(target=time.sleep, args=({seconds},), name="ends-late").start()
    """
    run = child(tmp_path, body, ini=A_INI)
    assert run.code == 0 and run.lines(HEADER) == [], run.err
    if noticed:
        notices = run.lines(NOTICE)
        assert len(run.guard_lines) == 1 and len(notices) == 1, run.err
        assert notices[0].group(1) == "1"
        assert notices[0].group(3) == "ends-late (first seen after test_case.py::test_x)"
    else:
        assert run.guard_lines == [], run.err


@pytest.mark.parametrize("name", ["fixture-stuck", "recoryn-stuck"], ids=["RG-A04", "RG-A05"])
def test_rg_a04_a05_a_thread_that_never_ends_fails_the_run(tmp_path: Path, name: str) -> None:
    body = (
        HOLD
        + f"""
def test_x():
    threading.Thread(target=hold_forever, name="{name}").start()
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    header = one_header(run)
    assert header.group(1) == "1" and header.group(3) == "0" and header.group(4) == "7"
    assert seen(run) == {name: "test_case.py::test_x"}
    assert "hold_forever" in run.err  # the dump names where it stopped
    assert 3.0 <= run.wall < 13.0
    assert "1 passed" in run.last_out  # the summary reached the output before the exit


def test_rg_a04c_a_line_written_after_the_session_reaches_the_output(tmp_path: Path) -> None:
    """RG-A04c (addendum 3, decisions r4): a leftover thread writes one stdout line after
    pytest's own final flush, released by a threading atexit callback that runs before the
    guard's (callbacks run in reverse order). Only the guard's flush before os._exit carries
    it out (G5)."""
    body = """
import sys
import threading
go = threading.Event()
def late():
    go.wait()
    sys.stdout.write("LATE-MARKER\\n")
    threading.Event().wait()
def test_x():
    threading._register_atexit(go.set)
    threading.Thread(target=late, name="late-writer").start()
"""
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    header = one_header(run)
    assert header.group(1) == "1" and header.group(3) == "0" and header.group(4) == "7"
    assert seen(run) == {"late-writer": "test_case.py::test_x"}
    assert run.last_out == "LATE-MARKER", run.out


def test_rg_a06_a_daemon_thread_is_not_a_residual(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_x():
    threading.Thread(target=hold_forever, name="daemon-stuck", daemon=True).start()
"""
    )
    run = child(tmp_path, body, ini=A_INI)
    assert run.code == 0 and run.guard_lines == [], run.err


def test_rg_a07_an_idle_thread_pool_is_woken(tmp_path: Path) -> None:
    body = """
from concurrent.futures import ThreadPoolExecutor
KEEP = []
def test_x():
    pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="idle-pool")
    assert pool.submit(abs, -1).result() == 1
    KEEP.append(pool)
"""
    run = child(tmp_path, body, ini=A_INI)
    assert run.code == 0 and run.guard_lines == [], run.err


def test_rg_a08_a_busy_thread_pool_worker_fails_the_run(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
from concurrent.futures import ThreadPoolExecutor
KEEP = []
def test_x():
    pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="busy-pool")
    pool.submit(hold_forever)
    KEEP.append(pool)
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    assert one_header(run).group(4) == "7"
    assert list(seen(run)) == ["busy-pool_0"] and "hold_forever" in run.err


def test_rg_a09_an_idle_process_pool_is_woken(tmp_path: Path) -> None:
    body = """
from concurrent.futures import ProcessPoolExecutor
KEEP = []
def test_x():
    pool = ProcessPoolExecutor(max_workers=1)
    assert pool.submit(abs, -1).result(timeout=60) == 1
    KEEP.append(pool)
"""
    # Addendum 2: a process pool's own shutdown joins its worker process (about 0.5 s here),
    # so this row's notice threshold is 5 s; the verdict is no failure and no line.
    ini = {**A_INI, "residual_guard_notice_s": 5}
    run = child(tmp_path, body, ini=ini, bound=60.0)
    assert run.code == 0 and run.guard_lines == [], run.err


@pytest.mark.parametrize(("delay", "code"), [(1.5, 0), (100, 7)], ids=["RG-A10", "RG-A11"])
def test_rg_a10_a11_a_timer(tmp_path: Path, delay: float, code: int) -> None:
    body = f"""
import threading
def test_x():
    threading.Timer({delay}, lambda: None).start()
"""
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == code, run.err
    if code == 0:
        assert len(run.lines(NOTICE)) == 1 and run.lines(HEADER) == [], run.err
    else:
        assert one_header(run).group(4) == "7"


def test_rg_a12_a_thread_started_after_the_session(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_x(request):
    start = threading.Thread(target=hold_forever, name="after-session").start
    request.config.add_cleanup(start)
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    assert seen(run) == {"after-session": "the session"}


STUCK_KINDS = {
    "thread": HOLD + "\nthreading.Thread(target=hold_forever, name='kind-stuck').start()\n",
    "pool": HOLD
    + "\nfrom concurrent.futures import ThreadPoolExecutor\n"
    + "POOL = ThreadPoolExecutor(max_workers=1, thread_name_prefix='kind-pool')\n"
    + "POOL.submit(hold_forever)\n",
    "timer": "\nimport threading\nthreading.Timer(100, lambda: None).start()\n",
}


def stuck_body(kind: str, status: int) -> str:
    start = STUCK_KINDS[kind]
    if status == 5:
        return start  # no test at all: collected 0
    indented = textwrap.indent(textwrap.dedent(start), "    ")
    tail = {1: "\ndef test_fail():\n    assert False\n", 2: "\n    raise KeyboardInterrupt\n"}
    body = "def test_x():\n" + indented
    return body + tail.get(status, "")


@pytest.mark.parametrize(
    ("kind", "status"),
    [
        pytest.param(kind, status, id=f"RG-A{index:02}")
        for index, (status, kind) in enumerate(
            [(s, k) for s in (1, 2, 5) for k in ("thread", "pool", "timer")], 13
        )
    ],
)
def test_rg_a13_a21_the_pytest_status_is_kept(tmp_path: Path, kind: str, status: int) -> None:
    run = child(tmp_path, stuck_body(kind, status), ini=A_INI, bound=15.0)
    assert run.code == status, run.err
    header = one_header(run)
    assert header.group(3) == str(status) and header.group(4) == str(status)
    if status == 2:  # the interrupted grace (1 s), not the full one (3 s)
        assert float(header.group(2)) < 2.5


@pytest.mark.parametrize("stuck", [False, True], ids=["RG-A22", "RG-A23"])
def test_rg_a22_a23_coverage_json_is_written_first(tmp_path: Path, stuck: bool) -> None:
    body = HOLD + "\ndef test_x():\n"
    body += (
        "    threading.Thread(target=hold_forever, name='cov-stuck').start()\n"
        if stuck
        else "    pass\n"
    )
    run = child(
        tmp_path, body, ini=A_INI, args=("--cov=.", "--cov-report=json:cov.json"), bound=30.0
    )
    assert run.code == (7 if stuck else 0), run.err
    report = json.loads((tmp_path / "project" / "cov.json").read_text(encoding="utf-8"))
    assert "files" in report and "totals" in report


def test_rg_a24_opted_out_a_residual_still_hangs(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_x():
    threading.Thread(target=hold_forever, name="opted-out").start()
"""
    )
    run = child(tmp_path, body, ini=A_INI, args=("-p", "no:test-residual-guard"), bound=8.0)
    assert run.code is None and run.guard_lines == [], run.err


def test_rg_a25_the_thread_is_named_after_the_test_that_left_it(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_a():
    pass
def test_b():
    threading.Thread(target=hold_forever, name="second-stuck").start()
def test_c():
    pass
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7 and seen(run) == {"second-stuck": "test_case.py::test_b"}, run.err


def test_rg_a26_each_thread_keeps_its_own_test(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_a():
    threading.Thread(target=hold_forever, name="first-stuck").start()
def test_b():
    pass
def test_c():
    threading.Thread(target=hold_forever, name="third-stuck").start()
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    assert seen(run) == {
        "first-stuck": "test_case.py::test_a",
        "third-stuck": "test_case.py::test_c",
    }


def test_rg_a27_a_second_interrupt_reports_at_once(tmp_path: Path) -> None:
    body = """
import _thread, threading, time
def interrupt_then_hold():
    time.sleep(1.0)
    _thread.interrupt_main()
    threading.Event().wait()
def test_x(request):
    start = threading.Thread(target=interrupt_then_hold, name="interrupter").start
    request.config.add_cleanup(start)
"""
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7, run.err
    assert float(one_header(run).group(2)) < 2.5  # before the grace of 3 s ran out


def test_rg_a28_the_rest_of_the_shutdown_is_bounded(tmp_path: Path) -> None:
    body = """
import atexit, threading
def test_x():
    atexit.register(lambda: threading.Event().wait())
"""
    run = child(tmp_path, body, ini=A_INI, bound=20.0)
    assert run.code == 1 and "Timeout (0:00:03)!" in run.err, run.err
    assert run.wall < 10.0 and run.lines(HEADER) == []


def test_rg_a29_a_late_pool_import_runs_after_the_guard(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
def test_x():
    from concurrent.futures import ThreadPoolExecutor
    pool = ThreadPoolExecutor(max_workers=1, thread_name_prefix="late-import")
    pool.submit(hold_forever)
    globals()["POOL"] = pool
"""
    )
    run = child(tmp_path, body, ini=A_INI, bound=15.0)
    assert run.code == 7 and list(seen(run)) == ["late-import_0"], run.err


@pytest.mark.parametrize("stop", [False, True], ids=["RG-A30", "RG-A31"])
def test_rg_a30_a31_a_recording_left_running(tmp_path: Path, stop: bool) -> None:
    body = f"""
from recoryn.app.recording import RecordingService
from recoryn.domain import AudioFormat
from recoryn.storage import Library
KEEP = []
def test_x(tmp_path):
    library = Library(tmp_path / "library")
    service = RecordingService(library, {{"mic": AudioFormat(48000, 1)}}, session_id="rec")
    service.start()
    KEEP.append((library, service))
    if {stop}:
        service.stop(timeout=60)
        library.close()
"""
    run = child(tmp_path, body, ini=A_INI, bound=30.0)
    if stop:
        assert run.code == 0 and run.guard_lines == [], run.err
    else:
        assert run.code == 7, run.err
        assert set(seen(run)) == {
            "recoryn-writer-rec",
            "recoryn-sealer-rec",
            "recoryn-health-rec",
        }


# --- B: running stalls --------------------------------------------------------------------------


@pytest.mark.parametrize(
    ("body", "where"),
    [
        pytest.param(
            HOLD + "\nimport pytest\n@pytest.fixture\ndef stuck():\n    hold_forever()\n"
            "def test_x(stuck):\n    pass\n",
            "stuck",
            id="RG-B01",
        ),
        pytest.param(HOLD + "\ndef test_x():\n    hold_forever()\n", "test_x", id="RG-B02"),
        pytest.param(
            HOLD + "\nimport pytest\n@pytest.fixture(scope='module')\ndef stuck():\n"
            "    hold_forever()\ndef test_x(stuck):\n    pass\n",
            "stuck",
            id="RG-B04",
        ),
    ],
)
def test_rg_b01_b02_b04_pytest_faulthandler_ends_a_test_stall(
    tmp_path: Path, body: str, where: str
) -> None:
    run = child(tmp_path, body, ini=B_INI, bound=20.0)
    assert run.code == 1 and "Timeout (0:00:03)!" in run.err, run.err
    assert where in run.err and len(run.lines(DIAG)) == 1


def test_rg_b03_a_teardown_stall_after_a_failure_meets_the_backstop(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
import pytest
@pytest.fixture
def stuck_after():
    yield
    hold_forever()
def test_x(stuck_after):
    assert False
"""
    )
    run = child(tmp_path, body, ini=B_INI, bound=20.0)
    assert run.code == 8, run.err
    (match,) = run.lines(WATCHDOG)
    assert match.group(1) == "test test_case.py::test_x" and float(match.group(2)) >= 4.0
    assert run.wall >= 4.0 and "stuck_after" in run.err


@pytest.mark.parametrize(
    ("body", "plugin", "phase"),
    [
        pytest.param(HOLD + "\nhold_forever()\n", None, "collect", id="RG-B05"),
        pytest.param(
            "def test_x():\n    pass\n",
            HOLD + "\ndef pytest_sessionfinish(session):\n    hold_forever()\n",
            "sessionfinish",
            id="RG-B06",
        ),
        pytest.param(
            "def test_x():\n    pass\n",
            HOLD + "\ndef pytest_terminal_summary(terminalreporter):\n    hold_forever()\n",
            "terminal summary",
            id="RG-B07",
        ),
    ],
)
def test_rg_b05_b07_the_watchdog_ends_a_stall_outside_tests(
    tmp_path: Path, body: str, plugin: str | None, phase: str
) -> None:
    run = child(tmp_path, body, ini=B_INI, plugin=plugin, bound=20.0)
    assert run.code == 8, run.err
    (match,) = run.lines(WATCHDOG)
    assert match.group(1) == phase and float(match.group(2)) >= 2.0
    assert "hold_forever" in run.err


def test_rg_b08_a_stall_in_the_qt_cleanup_is_ended(tmp_path: Path) -> None:
    body = """
import threading
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QApplication
KEEP = []
def test_x():
    app = QApplication.instance() or QApplication([])
    holder = QObject()
    holder.destroyed.connect(lambda *args: threading.Event().wait())
    holder.deleteLater()
    KEEP.append((app, holder))
"""
    # post-1 P-2: phase 10 s, so the TQL cleanup's own watched timeout (3 s) ends it first.
    ini = {**B_INI, "residual_guard_phase_s": 10}
    run = child(tmp_path, body, ini=ini, bound=20.0)
    assert run.code == 1 and "Timeout (0:00:03)!" in run.err, run.err
    assert "_deliver_deferred_deletes" in run.err


GIL_HOLD = 'import re\n\ndef spin():\n    re.match(r"(a+)+$", "a" * 64 + "b")\n'


def test_rg_b09_a_gil_holding_call_is_ended_by_the_c_timer(tmp_path: Path) -> None:
    run = child(tmp_path, GIL_HOLD + "\ndef test_x():\n    spin()\n", ini=B_INI, bound=20.0)
    assert run.code == 1 and "Timeout (0:00:03)!" in run.err, run.err


def test_rg_b10_known_limit_a_gil_holding_teardown_after_a_failure(tmp_path: Path) -> None:
    body = (
        GIL_HOLD
        + """
import pytest
@pytest.fixture
def spin_after():
    yield
    spin()
def test_x(spin_after):
    assert False
"""
    )
    run = child(tmp_path, body, ini=B_INI, bound=12.0)
    assert run.code is None  # nothing can run: the C timer was cancelled, the GIL is held


@pytest.mark.parametrize(
    ("seconds", "code", "diagnostics"),
    [(0.5, 0, 0), (2.0, 0, 1), (None, 1, 1)],
    ids=["RG-B11", "RG-B12", "RG-B13"],
)
def test_rg_b11_b13_a_long_call(
    tmp_path: Path, seconds: float | None, code: int, diagnostics: int
) -> None:
    call = "hold_forever()" if seconds is None else f"time.sleep({seconds})"
    body = HOLD + f"\nimport time\ndef test_x():\n    {call}\n"
    run = child(tmp_path, body, ini=B_INI, bound=20.0)
    assert run.code == code, run.err
    assert len(run.lines(DIAG)) == diagnostics
    assert all(match.group(1) == "test_case.py::test_x" for match in run.lines(DIAG))


def test_rg_b14_one_diagnostic_per_test(tmp_path: Path) -> None:
    ini = {**B_INI, "faulthandler_timeout": 8, "residual_guard_test_backstop_s": 10}
    run = child(tmp_path, "import time\ndef test_x():\n    time.sleep(4)\n", ini=ini, bound=20.0)
    assert run.code == 0 and len(run.lines(DIAG)) == 1, run.err


def test_rg_b15_a_long_session_of_short_tests_never_fires(tmp_path: Path) -> None:
    body = "import time, pytest\n@pytest.mark.parametrize('n', range(40))\n"
    body += "def test_x(n):\n    time.sleep(0.15)\n"
    run = child(tmp_path, body, ini=B_INI, bound=30.0)
    assert run.code == 0 and run.guard_lines == [], run.err
    assert run.wall >= 6.0


def test_rg_b16_the_backstop_counts_from_the_stalled_tests_start(tmp_path: Path) -> None:
    body = (
        HOLD
        + """
import time
def test_a():
    time.sleep(2)
def test_b():
    hold_forever()
"""
    )
    run = child(tmp_path, body, ini=B_INI, args=("-p", "no:faulthandler"), bound=20.0)
    assert run.code == 8, run.err
    (match,) = run.lines(WATCHDOG)
    assert match.group(1) == "test test_case.py::test_b"
    assert run.wall >= 6.0


def test_rg_b17_a_grandchild_pytest_has_its_own_guard(tmp_path: Path) -> None:
    body = """
import os, shutil, subprocess, sys
from pathlib import Path
def test_x(tmp_path):
    project = tmp_path / "grand"
    project.mkdir()
    shutil.copyfile(os.environ["RESIDUAL_GUARD_CONFTEST"], project / "conftest.py")
    lines = ["[pytest]", "residual_guard_grace_s = 2", "residual_guard_diag_s = 30",
             "residual_guard_test_backstop_s = 60", "residual_guard_phase_s = 60"]
    (project / "pytest.ini").write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    (project / "test_g.py").write_text(
        "import threading\\n"
        "def test_g():\\n"
        "    threading.Thread(target=threading.Event().wait, name='grand-stuck').start()\\n",
        encoding="utf-8",
    )
    done = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", "pytest", "-c", "pytest.ini", "-q",
         "-p", "no:cacheprovider", "test_g.py"],
        cwd=project, capture_output=True, timeout=30,
    )
    assert done.returncode == 7, done.stderr
    assert b"grand-stuck" in done.stderr
"""
    run = child(tmp_path, body, ini=A_INI, bound=60.0)
    assert run.code == 0 and run.guard_lines == [], run.err + run.out


def test_rg_b18_a_normal_qt_module_is_quiet(tmp_path: Path) -> None:
    body = """
from PySide6.QtWidgets import QApplication, QWidget
def test_x():
    app = QApplication.instance() or QApplication([])
    widget = QWidget()
    widget.show()
    widget.close()
    widget.deleteLater()
    assert app is not None
"""
    run = child(tmp_path, body, ini=B_INI, bound=30.0)
    assert run.code == 0 and run.guard_lines == [], run.err
