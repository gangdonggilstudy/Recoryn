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
"""

from __future__ import annotations

import ast
import faulthandler
import gc
import sys
import traceback
from collections.abc import Generator, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest

_QT_ROOTS = ("PySide6", "shiboken6", "recoryn.ui")
_IMPORT_CALLS = {"importorskip", "import_module", "__import__"}
_qt_modules: dict[Path, bool] = {}
_unfrozen: list[Path | None] = [None]  # the Qt module whose own objects the collections scan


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
    yield
    if not qt:
        return
    with _watched(item.config):
        _deliver_deferred_deletes()
        if nextitem is None or nextitem.path != item.path:  # the module's fixtures are torn down
            _delete_closed_windows()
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
