"""TEST-QT-LIFETIME-01: Qt objects a test leaves behind are destroyed on the GUI thread right after
that test, never later by the cyclic GC at another test's arbitrary point or on another thread.

Scope: a test whose module imports PySide6, shiboken6 or recoryn.ui (the only product package that
imports PySide6), found from the module's syntax tree: an import statement, `from recoryn import
ui`, or importorskip/import_module of such a name (an import inside a string is no import). After
such a test's teardown:

- posted deferred deletes are delivered (a top-level processEvents() never delivers them);
- at the module's last test, every closed MainWindow is deleted first: signal connections that
  hold the window's own closures keep a closed window, and its panel timers, alive otherwise;
- gc.collect() runs on this thread.

Everything alive when a Qt module starts is frozen out of the collector (gc.freeze), so each of
these collections scans only that module's objects (a full collection over the collected suite
costs about 0.2 s). The freeze lasts until the session ends: tests that run after the first Qt
module, Qt or not, run on a frozen heap (their gc.collect() leaves what lived when the last Qt
module started, gc.get_objects() does not list it, automatic collections come at other points).
Tests before the first Qt module are untouched. The session end unfreezes, collects and hands the
finalizer warnings of that collection to pytest before its summary (they carry no test). When
warnings are errors (-W error), the error that raises is kept here instead of leaving
pytest_sessionfinish (which would skip pytest's whole terminal summary): it is printed as its own
summary section and a passing session's exit status becomes TESTS_FAILED.

The cleanup runs outside pytest's own faulthandler timer (that wrapper is the innermost one), so it
arms the same timeout around itself.

TEST-QT-LIFETIME-02: at a Qt module's end, after the closed MainWindows, a hidden top-level widget
is deleted on the GUI thread when it has no parent, Python made it, it is not a MainWindow and it
is not protected: protected are the top-levels that existed when the module started and those a
session- or package-scoped fixture made during its own setup (they outlive the module). Before
that, no non-main thread may be running code of recoryn/ui or recoryn/security (a UI worker may
still hold such a widget): a busy module keeps its widgets. A candidate whose child thread pool is
still active is waited for, within the module end's budget, or kept. A widget made inside a module
and kept across modules in another way (a stash, a global) is deleted at that module's end.
"""

from __future__ import annotations

import ast
import faulthandler
import gc
import importlib.util
import os
import sys
import threading
import time
import traceback
import weakref
from collections.abc import Callable, Container, Generator, Iterable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

_QT_ROOTS = ("PySide6", "shiboken6", "recoryn.ui")
_IMPORT_CALLS = {"importorskip", "import_module", "__import__"}
_qt_modules: dict[Path, bool] = {}
_unfrozen: list[Path | None] = [None]  # the Qt module whose own objects the collections scan
_END_BUDGET_S = 10.0  # TQL-02: the busy wait and the pool waits of one module end, together
_BUSY_WAIT_S = 5.0
_BUSY_POLL_S = 0.05
_module_start_tops: list[Any] = [weakref.WeakSet()]  # top-levels alive when the module started
_fixture_owned_tops: weakref.WeakSet[Any] = weakref.WeakSet()  # made by session/package fixtures
_last_module_end: dict[str, Any] = {}  # what the last module end deleted and kept (for probes)


def _package_prefixes() -> tuple[tuple[str, str], ...]:
    """recoryn/ui and recoryn/security as normalized directory prefixes (no import of them)."""
    spec = importlib.util.find_spec("recoryn")
    roots = list(spec.submodule_search_locations or []) if spec is not None else []
    return tuple(
        (label, os.path.normcase(os.path.abspath(os.path.join(root, label))) + os.sep)
        for root in roots[:1]
        for label in ("ui", "security")
    )


_BUSY_PREFIXES = _package_prefixes()


def _qt_name(name: str) -> bool:
    return any(name == root or name.startswith(root + ".") for root in _QT_ROOTS)


def _imports_qt(tree: ast.AST) -> bool:
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            if any(_qt_name(alias.name) for alias in node.names):
                return True
        elif isinstance(node, ast.ImportFrom):
            if node.level == 0 and node.module is not None:
                if _qt_name(node.module):
                    return True
                if node.module == "recoryn" and any(alias.name == "ui" for alias in node.names):
                    return True
        elif isinstance(node, ast.Call) and node.args:
            func = node.func
            called = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", None)
            first = node.args[0]
            if (
                called in _IMPORT_CALLS
                and isinstance(first, ast.Constant)
                and isinstance(first.value, str)
                and _qt_name(first.value)
            ):
                return True
    return False


def _module_uses_qt(path: Path) -> bool:
    known = _qt_modules.get(path)
    if known is None:
        try:
            known = _imports_qt(ast.parse(path.read_bytes()))
        except (OSError, SyntaxError, ValueError):
            known = True  # unreadable: only costs time
        _qt_modules[path] = known
    return known


def _deliver_deferred_deletes() -> None:
    core = sys.modules.get("PySide6.QtCore")  # never imports Qt itself
    if core is not None and core.QCoreApplication.instance() is not None:
        core.QCoreApplication.sendPostedEvents(None, core.QEvent.Type.DeferredDelete)


def _delete_closed_windows() -> None:
    widgets, main = sys.modules.get("PySide6.QtWidgets"), sys.modules.get("recoryn.ui.main")
    if widgets is None or main is None:
        return
    application = widgets.QApplication.instance()
    if not isinstance(application, widgets.QApplication):
        return
    for widget in application.topLevelWidgets():
        if isinstance(widget, main.MainWindow) and getattr(widget, "_closing", False) is True:
            widget.deleteLater()


def _top_levels() -> list[Any]:
    widgets = sys.modules.get("PySide6.QtWidgets")  # never imports Qt itself
    if widgets is None:
        return []
    application = widgets.QApplication.instance()
    if not isinstance(application, widgets.QApplication):
        return []
    return list(application.topLevelWidgets())


def _top_level_set() -> weakref.WeakSet[Any]:
    return weakref.WeakSet(_top_levels())


def _busy_threads(prefixes: Iterable[tuple[str, str]]) -> list[tuple[str, str]]:
    """(name, label) of each non-main thread now running code under one of the path prefixes."""
    pairs = [(label, os.path.normcase(path)) for label, path in prefixes]
    main_ident = threading.main_thread().ident
    names = {thread.ident: thread.name for thread in threading.enumerate()}
    busy = []
    for ident, frame in sys._current_frames().items():
        node = frame if ident != main_ident else None
        while node is not None:
            filename = os.path.normcase(os.path.abspath(node.f_code.co_filename))
            label = next(
                (label for label, path in pairs if filename == path or filename.startswith(path)),
                None,
            )
            if label is not None:
                busy.append((names.get(ident, str(ident)), label))
                break
            node = node.f_back
    return sorted(busy)


def _delete_hidden_top_levels(
    protected: Iterable[Container[Any]],
    *,
    budget_s: float,
    busy: Callable[[], list[tuple[str, str]]],
    busy_wait_s: float,
) -> tuple[int, list[tuple[str, ...]]]:
    """Post deleteLater() for each unprotected hidden parentless Python top-level (not a MainWindow).

    Returns (deleted, kept): ("busy-ui", thread, label) when a UI worker was still running, then
    nothing is deleted; ("pool", widget) for a candidate whose child pool outlived the budget.
    """
    widgets, core = sys.modules.get("PySide6.QtWidgets"), sys.modules.get("PySide6.QtCore")
    shiboken = sys.modules.get("shiboken6")
    if widgets is None or core is None or shiboken is None:
        return 0, []
    application = widgets.QApplication.instance()
    if not isinstance(application, widgets.QApplication):
        return 0, []
    deadline = time.monotonic() + budget_s
    names = busy()
    wait_until = min(time.monotonic() + busy_wait_s, deadline)
    while names and time.monotonic() < wait_until:
        time.sleep(_BUSY_POLL_S)
        names = busy()
    if names:
        return 0, [("busy-ui", name, label) for name, label in names]
    main = sys.modules.get("recoryn.ui.main")
    window_type = getattr(main, "MainWindow", None)
    guards = list(protected)
    candidates = [
        widget
        for widget in application.topLevelWidgets()
        if not widget.isVisible()
        and widget.parent() is None
        and shiboken.createdByPython(widget)
        and not any(widget in guard for guard in guards)
        and not (window_type is not None and isinstance(widget, window_type))
    ]
    deleted, kept = 0, []
    for widget in candidates:
        pools = [pool for pool in widget.findChildren(core.QThreadPool) if pool.activeThreadCount()]
        for pool in pools:
            pool.waitForDone(max(0, int((deadline - time.monotonic()) * 1000)))
        if any(pool.activeThreadCount() for pool in pools):
            kept.append(("pool", widget.objectName() or type(widget).__name__))
            continue
        widget.deleteLater()
        deleted += 1
    return deleted, kept


class _FixtureOwner:
    """TQL-02: the top-levels a session/package fixture makes during its own setup outlive modules.

    A registered plugin object, not a conftest hook: pytest calls session-scoped fixture setup
    through the Session's hook proxy, which skips conftests that are not ancestors of the rootdir.
    """

    @pytest.hookimpl(hookwrapper=True)
    def pytest_fixture_setup(self, fixturedef: Any, request: Any) -> Generator[None, None, None]:
        if fixturedef.scope not in ("session", "package"):
            yield
            return
        before = _top_level_set()
        yield
        for widget in _top_levels():
            if widget not in before:
                _fixture_owned_tops.add(widget)


def pytest_configure(config: pytest.Config) -> None:
    config.pluginmanager.register(_FixtureOwner(), "test-qt-lifetime-02-fixture-owner")


@contextmanager
def _watched(config: pytest.Config) -> Iterator[None]:
    """The ini faulthandler_timeout around the cleanup, on pytest's own stderr copy."""
    try:
        timeout = float(config.getini("faulthandler_timeout") or 0)
    except (ValueError, TypeError):
        timeout = 0.0
    if timeout <= 0:
        yield
        return
    try:
        exit_on_timeout = bool(config.getini("faulthandler_exit_on_timeout"))
    except ValueError:
        exit_on_timeout = False
    target: object = sys.__stderr__
    try:
        from _pytest.faulthandler import fault_handler_stderr_fd_key

        target = config.stash.get(fault_handler_stderr_fd_key, target)
    except ImportError:
        pass
    faulthandler.dump_traceback_later(timeout, file=target, exit=exit_on_timeout)
    try:
        yield
    finally:
        faulthandler.cancel_dump_traceback_later()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_protocol(
    item: pytest.Item, nextitem: pytest.Item | None
) -> Generator[None, None, None]:
    qt = _module_uses_qt(item.path)
    if qt and _unfrozen[0] != item.path:
        with _watched(item.config):
            gc.collect()
            gc.freeze()  # what lived before this Qt module stays out of its collections
        _unfrozen[0] = item.path
        _module_start_tops[0] = _top_level_set()
    yield
    if not qt:
        return
    with _watched(item.config):
        _deliver_deferred_deletes()
        if nextitem is None or nextitem.path != item.path:  # the module's fixtures are torn down
            _delete_closed_windows()
            deleted, kept = _delete_hidden_top_levels(
                (_module_start_tops[0], _fixture_owned_tops),
                budget_s=_END_BUDGET_S,
                busy=lambda: _busy_threads(_BUSY_PREFIXES),
                busy_wait_s=_BUSY_WAIT_S,
            )
            _last_module_end.clear()
            _last_module_end.update(module=str(item.path), deleted=deleted, skipped=kept)
            _deliver_deferred_deletes()
            _unfrozen[0] = None
        gc.collect()


_session_errors: list[BaseException] = []  # raised by the session-end collection's warnings


def pytest_sessionfinish(session: pytest.Session, exitstatus: int) -> None:
    if not gc.get_freeze_count():
        return
    gc.unfreeze()
    _deliver_deferred_deletes()
    gc.collect()
    try:  # the finalizer warnings of this collection, before pytest's summary
        from _pytest.unraisableexception import collect_unraisable
    except ImportError:
        return
    try:
        collect_unraisable(session.config)
    except Exception as error:  # warnings are errors: keep pytest's summary (A-4.2)
        _session_errors.append(error)
        if session.exitstatus == pytest.ExitCode.OK:
            session.exitstatus = pytest.ExitCode.TESTS_FAILED


def pytest_terminal_summary(terminalreporter: Any, exitstatus: int, config: pytest.Config) -> None:
    if not _session_errors:
        return
    terminalreporter.section("TEST-QT-LIFETIME-01: session-end finalizer errors", red=True)
    for error in _session_errors:
        terminalreporter.write("".join(traceback.format_exception(error)))
    _session_errors.clear()


@pytest.hookimpl(trylast=True)
def pytest_unconfigure(config: pytest.Config) -> None:
    for error in _session_errors:  # no terminal summary ran (-p no:terminal)
        if sys.__stderr__ is not None:
            sys.__stderr__.write("".join(traceback.format_exception(error)))
    _session_errors.clear()


@pytest.fixture(scope="session", autouse=True)
def _control_namespace(tmp_path_factory: pytest.TempPathFactory) -> Iterator[Path]:
    """G09a a-2b1 (seal addendum r8 R8-2, decisions a-2b r3 R6-4): every test and its child
    processes see a per-session LOCALAPPDATA below basetemp, so no test writes the real
    %LOCALAPPDATA%\\Recoryn\\control namespace. A test's own monkeypatch works on top of it.
    """
    base = tmp_path_factory.mktemp("localappdata")
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("LOCALAPPDATA", str(base))
        yield base
