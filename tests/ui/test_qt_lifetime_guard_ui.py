"""TEST-QT-LIFETIME-01 guard (addendum A-3.5): the root conftest's Qt cleanup, seen from the suite.

G-01: every test module whose code names a Qt class or that imports PySide6, shiboken6 or
recoryn.ui in any form (not inside a string; this module's own walk, not the conftest's) is a
Qt module for the conftest. G-02a leaves a cyclic QWidget and an undelivered deleteLater(); G-02b, the next test,
finds both gone, so a regression of the per-test delivery or collection fails here in CI.
"""

from __future__ import annotations

import ast
import gc
import os
import weakref
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
import shiboken6
from PySide6.QtCore import QObject
from PySide6.QtWidgets import QApplication, QWidget

pytestmark = pytest.mark.ui

QT_NAMES = {
    "QApplication",
    "QCoreApplication",
    "QGuiApplication",
    "QWidget",
    "QObject",
    "QTimer",
    "QThreadPool",
    "QEventLoop",
    "QDialog",
    "QMessageBox",
    "QFileDialog",
    "MainWindow",
    "ContentPanel",
    "PrivacyPanel",
    "ModelPanel",
}
TESTS = Path(__file__).resolve().parents[1]
LEFT: dict[str, Any] = {}


@pytest.fixture(scope="module")
def application() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


def harness(config: pytest.Config) -> Any:
    """The root conftest module (tests/conftest.py) as pytest loaded it."""
    for plugin in config.pluginmanager.get_plugins():
        path = getattr(plugin, "__file__", None)
        if path and Path(path).resolve() == TESTS / "conftest.py":
            return plugin
    raise AssertionError("tests/conftest.py is not loaded")


def names_qt(path: Path) -> bool:
    tree = ast.parse(path.read_bytes())
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and node.id in QT_NAMES:
            return True
        if isinstance(node, ast.Attribute) and node.attr in QT_NAMES:
            return True
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            if any(
                (alias.asname or alias.name).rsplit(".", 1)[-1] in QT_NAMES for alias in node.names
            ):
                return True
    return False


QT_PACKAGES = ("PySide6", "shiboken6", "recoryn.ui")
LOADERS = {"importorskip", "import_module", "__import__"}


def inside_qt(dotted: str) -> bool:
    return any(dotted == package or dotted.startswith(package + ".") for package in QT_PACKAGES)


def imports_qt(path: Path) -> bool:
    """PB-QTL-R2-01: an import of a Qt package or of recoryn.ui, in any form, anywhere."""
    for node in ast.walk(ast.parse(path.read_bytes())):
        if isinstance(node, ast.Import):
            dotted = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            dotted = [node.module] + [f"{node.module}.{alias.name}" for alias in node.names]
        elif isinstance(node, ast.Call) and node.args and isinstance(node.args[0], ast.Constant):
            func = node.func
            name = func.attr if isinstance(func, ast.Attribute) else getattr(func, "id", "")
            value = node.args[0].value
            dotted = [value] if name in LOADERS and isinstance(value, str) else []
        else:
            continue
        if any(inside_qt(name) for name in dotted):
            return True
    return False


def test_qtl_guard_01_every_module_that_names_qt_is_a_qt_module(
    request: pytest.FixtureRequest,
) -> None:
    conftest = harness(request.config)
    modules = sorted(TESTS.rglob("test_*.py"))
    assert Path(__file__).resolve() in modules
    missing = [
        path.relative_to(TESTS).as_posix()
        for path in modules
        if (names_qt(path) or imports_qt(path)) and not conftest._module_uses_qt(path)
    ]
    assert missing == []
    assert conftest._module_uses_qt(Path(__file__).resolve())


def test_qtl_guard_02a_leaves_a_cycle_and_a_deferred_delete(application: QApplication) -> None:
    holder: dict[str, Any] = {"widget": QWidget()}
    holder["self"] = holder  # only the cyclic collector frees this widget
    LEFT["cycle"] = weakref.ref(holder["widget"])
    gc.collect()  # holder survives into the oldest generation: no young collection frees it
    deferred = QObject()
    deferred.deleteLater()
    application.processEvents()  # a top-level processEvents() never delivers it
    LEFT["deferred"] = deferred
    assert shiboken6.isValid(deferred)


def test_qtl_guard_02b_the_harness_released_them_before_this_test(
    application: QApplication,
) -> None:
    if not LEFT:
        pytest.skip("runs after G-02a")
    cycle, deferred = LEFT.pop("cycle"), LEFT.pop("deferred")
    assert cycle() is None  # collected right after G-02a, on this thread
    assert not shiboken6.isValid(deferred)  # the deferred delete was delivered
    assert gc.get_freeze_count() > 0  # what lived before this module is frozen
