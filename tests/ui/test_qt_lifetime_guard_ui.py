"""TEST-QT-LIFETIME-01 guard (addendum A-3.5): the root conftest's Qt cleanup, seen from the suite.

G-01: every test module whose code names a Qt class or that imports PySide6, shiboken6 or
recoryn.ui in any form (not inside a string; this module's own walk, not the conftest's) is a
Qt module for the conftest. G-02a leaves a cyclic QWidget and an undelivered deleteLater(); G-02b, the next test,
finds both gone, so a regression of the per-test delivery or collection fails here in CI.

TEST-QT-LIFETIME-02 rows (test_qtl2_guard_*): the module-end deletion of hidden top-levels, called
directly with hand-made widgets (rule, busy wait, prefixes), its wiring in the conftest, and the
fixture-ownership plugin seen through a real session-scoped fixture of this module.
"""

from __future__ import annotations

import ast
import gc
import os
import threading
import time
import weakref
from collections.abc import Iterator
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
import shiboken6
from PySide6.QtCore import QCoreApplication, QEvent, QObject, QRunnable, QThreadPool
from PySide6.QtWidgets import QApplication, QDialog, QWidget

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


def deliver() -> None:
    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)


class _Blocked(QRunnable):
    def __init__(self, gate: threading.Event) -> None:
        super().__init__()
        self.gate = gate

    def run(self) -> None:
        self.gate.wait(10)


def _guard_busy(gate: threading.Event) -> None:
    gate.wait(10)  # a thread whose stack shows this file while it waits


def _settle(window: Any, application: QApplication) -> None:
    deadline = time.monotonic() + 5
    while getattr(window, "busy", False) and time.monotonic() < deadline:
        application.processEvents()
        time.sleep(0.001)
    application.processEvents()


def test_qtl2_guard_02_rule(
    application: QApplication, request: pytest.FixtureRequest, tmp_path: Path
) -> None:
    from recoryn.storage import Library
    from recoryn.ui.main import MainWindow

    conftest = harness(request.config)
    made: dict[str, QWidget] = {"d": QWidget()}  # (d) exists before the protected snapshot
    start = weakref.WeakSet(application.topLevelWidgets())
    gate = threading.Event()
    release = threading.Timer(1.0, gate.set)  # bounds a mutant that deletes (f) and waits its pool
    with Library(tmp_path / "library") as library:
        window = MainWindow(library)  # (h): hidden and open
        extras = weakref.WeakSet(
            widget
            for widget in application.topLevelWidgets()
            if widget not in start and widget is not window
        )  # whatever the window made on its own stays out of this row
        made["h"] = window
        made["a"] = QWidget()
        made["b"] = QWidget()
        made["b"].show()
        made["c"] = QDialog(made["b"])
        made["e"] = QWidget()
        QThreadPool(made["e"])  # an idle child pool
        made["f"] = QWidget()
        made["f"].setObjectName("qtl2-f")
        blocked = QThreadPool(made["f"])
        blocked.start(_Blocked(gate))
        made["g"] = QWidget()
        owned = weakref.WeakSet([made["g"]])
        release.start()
        try:
            result = conftest._delete_hidden_top_levels(
                (start, owned, extras), budget_s=0.05, busy=lambda: [], busy_wait_s=0.0
            )
            deliver()
            valid = {label: shiboken6.isValid(widget) for label, widget in sorted(made.items())}
            assert result == (2, [("pool", "qtl2-f")])
            assert valid == {
                "a": False,
                "b": True,
                "c": True,
                "d": True,
                "e": False,
                "f": True,
                "g": True,
                "h": True,
            }
        finally:
            gate.set()
            release.cancel()  # r2 N-3: no 1 s wait when nothing deleted (f)
            release.join(5)
            if shiboken6.isValid(blocked):
                assert blocked.waitForDone(5000)
            if shiboken6.isValid(window):  # r2 N-2: a deleted (h) must not hide the diff
                window.close()
                _settle(window, application)
    for label in ("b", "d", "f", "g"):
        if shiboken6.isValid(made[label]):
            made[label].deleteLater()
    deliver()


def test_qtl2_guard_02c_a_cxx_made_top_level_is_kept(
    application: QApplication, request: pytest.FixtureRequest
) -> None:
    """r2 N-1: Qt's own parentless tooltip label, hidden, is never a candidate (rule 3)."""
    from PySide6.QtCore import QPoint
    from PySide6.QtWidgets import QToolTip

    conftest = harness(request.config)
    # r3 N-R2-1: earlier rows' pending events (e.g. a deleted MainWindow's callbacks) are drained
    # first; the new label installs an application-wide event filter and could be closed by them.
    QToolTip.hideText()
    application.processEvents()
    deliver()
    QToolTip.showText(QPoint(10, 10), "qtl2-02c")
    application.processEvents()
    tips = [w for w in application.topLevelWidgets() if w.metaObject().className() == "QTipLabel"]
    assert len(tips) == 1 and tips[0].parent() is None
    assert not shiboken6.createdByPython(tips[0])
    tip = tips[0]
    tip.hide()
    others = weakref.WeakSet(w for w in application.topLevelWidgets() if w is not tip)
    try:
        result = conftest._delete_hidden_top_levels(
            (others,), budget_s=0.05, busy=lambda: [], busy_wait_s=0.0
        )
        deliver()
        assert result == (0, [])
        assert shiboken6.isValid(tip)
    finally:
        QToolTip.hideText()
        application.processEvents()
        deliver()
        if shiboken6.isValid(tip):  # r3 S3-R2-1: the row's own label does not outlive the row
            tip.deleteLater()
        deliver()
    left = [w for w in application.topLevelWidgets() if w.metaObject().className() == "QTipLabel"]
    assert left == []


def _busy_row(
    application: QApplication, request: pytest.FixtureRequest, *, wait_s: float, clears: bool
) -> tuple[tuple[int, list[tuple[str, ...]]], bool]:
    conftest = harness(request.config)
    gate = threading.Event()
    worker = threading.Thread(target=_guard_busy, args=(gate,), name="qtl2-guard-busy")
    worker.start()
    release = threading.Timer(0.1, gate.set) if clears else None
    target = QWidget()
    start = weakref.WeakSet(w for w in application.topLevelWidgets() if w is not target)
    prefixes = (("guard", os.path.normcase(os.path.abspath(__file__))),)
    try:
        if release is not None:
            release.start()
        result = conftest._delete_hidden_top_levels(
            (start,),
            budget_s=5.0,
            busy=lambda: conftest._busy_threads(prefixes),
            busy_wait_s=wait_s,
        )
        deliver()
        return result, shiboken6.isValid(target)
    finally:
        gate.set()
        worker.join(5)
        if release is not None:
            release.join(5)
        if shiboken6.isValid(target):
            target.deleteLater()
            deliver()


def test_qtl2_guard_03a_busy_stays(
    application: QApplication, request: pytest.FixtureRequest
) -> None:
    result, valid = _busy_row(application, request, wait_s=0.2, clears=False)
    assert result == (0, [("busy-ui", "qtl2-guard-busy", "guard")])
    assert valid


def test_qtl2_guard_03b_busy_clears(
    application: QApplication, request: pytest.FixtureRequest
) -> None:
    result, valid = _busy_row(application, request, wait_s=2.0, clears=True)
    assert result == (1, [])
    assert not valid


def test_qtl2_guard_03c_prefixes(request: pytest.FixtureRequest) -> None:
    import recoryn

    package = os.path.dirname(os.path.abspath(recoryn.__file__))
    assert harness(request.config)._BUSY_PREFIXES == tuple(
        (label, os.path.normcase(os.path.join(package, label)) + os.sep)
        for label in ("ui", "security")
    )


def test_qtl2_guard_03d_real_prefixes_see_ui_and_security_code(
    request: pytest.FixtureRequest,
) -> None:
    """r2 S3-2: the conftest's own prefixes, against code named inside recoryn/ui and
    recoryn/security (compile() names only; no file is written) and, as a control, recoryn/app."""
    import recoryn

    conftest = harness(request.config)
    package = os.path.dirname(os.path.abspath(recoryn.__file__))
    gate = threading.Event()
    threads = []
    for folder in ("ui", "security", "app"):
        filename = os.path.join(package, folder, f"qtl2_synthetic_{folder}.py")
        namespace: dict[str, Any] = {}
        exec(compile("def blocked(gate):\n    gate.wait(10)\n", filename, "exec"), namespace)
        threads.append(
            threading.Thread(target=namespace["blocked"], args=(gate,), name=f"qtl2-{folder}-busy")
        )
    try:
        for thread in threads:
            thread.start()
        deadline = time.monotonic() + 5
        seen: list[tuple[str, str]] = []
        while time.monotonic() < deadline:
            seen = [
                entry
                for entry in conftest._busy_threads(conftest._BUSY_PREFIXES)
                if entry[0].startswith("qtl2-")
            ]
            if len(seen) == 2:
                break
            time.sleep(0.01)
        assert seen == [("qtl2-security-busy", "security"), ("qtl2-ui-busy", "ui")]
    finally:
        gate.set()
        for thread in threads:
            thread.join(5)


def test_qtl2_guard_03e_end_budgets(request: pytest.FixtureRequest) -> None:
    """r3 N-R2-2: the module-end budgets, as hand literals (04 pins only their names)."""
    conftest = harness(request.config)
    assert (conftest._END_BUDGET_S, conftest._BUSY_WAIT_S) == (10.0, 5.0)


def _calls(nodes: list[ast.stmt]) -> list[str]:
    return [
        ast.unparse(node.func)
        for statement in nodes
        for node in ast.walk(statement)
        if isinstance(node, ast.Call)
    ]


def test_qtl2_guard_04_wiring(request: pytest.FixtureRequest) -> None:
    tree = ast.parse(Path(harness(request.config).__file__).read_bytes())
    functions = {n.name: n for n in tree.body if isinstance(n, ast.FunctionDef)}
    classes = {n.name: n for n in tree.body if isinstance(n, ast.ClassDef)}
    protocol = functions["pytest_runtest_protocol"]
    branches = [n for n in ast.walk(protocol) if isinstance(n, ast.If)]
    freeze = next(n for n in branches if "_unfrozen" in ast.unparse(n.test))
    assert any(
        isinstance(n, ast.Assign) and ast.unparse(n.targets[0]) == "_module_start_tops[0]"
        for n in freeze.body
    )
    end = next(n for n in branches if "nextitem" in ast.unparse(n.test))
    steps = {"_delete_closed_windows", "_delete_hidden_top_levels", "_deliver_deferred_deletes"}
    order = [name for name in _calls(end.body) if name in steps]
    assert order == [
        "_delete_closed_windows",
        "_delete_hidden_top_levels",
        "_deliver_deferred_deletes",
    ]
    call = next(
        n
        for n in ast.walk(end)
        if isinstance(n, ast.Call) and ast.unparse(n.func) == "_delete_hidden_top_levels"
    )
    assert ast.unparse(call.args[0]) == "(_module_start_tops[0], _fixture_owned_tops)"
    # r2 S3-1: the keywords too, so a wiring that silences rule G or the budget fails here
    assert {keyword.arg: ast.unparse(keyword.value) for keyword in call.keywords} == {
        "budget_s": "_END_BUDGET_S",
        "busy": "lambda: _busy_threads(_BUSY_PREFIXES)",
        "busy_wait_s": "_BUSY_WAIT_S",
    }
    block = next(n for n in ast.walk(protocol) if isinstance(n, ast.With) and end in n.body)
    assert ast.unparse(block.body[block.body.index(end) + 1]) == "gc.collect()"
    configure = functions["pytest_configure"]
    assert "config.pluginmanager.register" in _calls(configure.body)
    assert "_FixtureOwner()" in ast.unparse(configure)
    owner = [n for n in classes["_FixtureOwner"].body if isinstance(n, ast.FunctionDef)]
    assert [n.name for n in owner] == ["pytest_fixture_setup"]
    assert "_fixture_owned_tops.add" in _calls(owner[0].body)


@pytest.fixture(scope="session")
def qtl2_session_widget() -> Iterator[QWidget]:
    existing = QApplication.instance()
    app = existing if isinstance(existing, QApplication) else QApplication([])
    widget = QWidget()
    widget.setObjectName("qtl2-session")
    yield widget
    if shiboken6.isValid(widget):
        widget.deleteLater()
        deliver()
    del app


def test_qtl2_guard_05a_fixture_owned(
    request: pytest.FixtureRequest, qtl2_session_widget: QWidget
) -> None:
    assert qtl2_session_widget in harness(request.config)._fixture_owned_tops


def test_qtl2_guard_05b_owned_is_protected(
    application: QApplication, request: pytest.FixtureRequest, qtl2_session_widget: QWidget
) -> None:
    conftest = harness(request.config)
    others = weakref.WeakSet(
        w for w in application.topLevelWidgets() if w is not qtl2_session_widget
    )
    result = conftest._delete_hidden_top_levels(
        (others, conftest._fixture_owned_tops), budget_s=0.05, busy=lambda: [], busy_wait_s=0.0
    )
    deliver()
    assert result == (0, [])
    assert shiboken6.isValid(qtl2_session_widget)
