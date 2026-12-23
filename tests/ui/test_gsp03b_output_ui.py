"""GS-P03b GUI rows: the desktop default root and a repeated audio export (tests only).

GS-P03 contract r4 unit b, rows GSP03B-CR-04/05 and GSP03B-RE-02. They live in tests/ui to get
the tests/ui/conftest.py isolation (policy store and LOCALAPPDATA on TEMP); USERPROFILE and
HOME are also patched so a failing spy can never create anything in the real home folder.
Expected values are hand literals; the folder relation reuses the e2e helpers.
"""

from __future__ import annotations

import time
import types
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication, QFileDialog

import recoryn.ui.main as main_module
from recoryn.app.desktop import DesktopRecorder
from recoryn.storage import Library
from recoryn.ui.main import MainWindow
from tests.e2e.test_gsp03b_cli_output import finalized, index, mapping, media
from tests.ui.test_recovery_ui import close, forbidden, select, settle

pytestmark = pytest.mark.ui


@pytest.fixture(scope="module")
def application() -> QApplication:
    return QApplication.instance() or QApplication([])


class Stop(Exception):
    """The Library spy stops run() before any window exists."""


@pytest.mark.parametrize(
    "case", ["GSP03B-CR-04", "GSP03B-CR-05"], ids=["GSP03B-CR-04", "GSP03B-CR-05"]
)
def test_gui_default_root_branches(
    case: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, application: QApplication
) -> None:
    home, lad = tmp_path / "home", tmp_path / "LAD"
    monkeypatch.setenv("USERPROFILE", str(home))  # Path.home() on Windows
    monkeypatch.setenv("HOME", str(home))
    if case == "GSP03B-CR-04":
        monkeypatch.setenv("LOCALAPPDATA", str(lad))
        expected = lad / "Recoryn"
    else:
        monkeypatch.delenv("LOCALAPPDATA", raising=False)  # the conftest value is removed here
        expected = home / "Recoryn"
    seen: list[tuple[Path, dict[str, Any]]] = []

    def spy(path: Any, **kwargs: Any) -> Any:
        seen.append((Path(path), kwargs))
        raise Stop

    monkeypatch.setattr(main_module, "Library", spy)
    with pytest.raises(Stop):
        main_module.run(None)
    assert seen == [(expected, {"defer_history": True})]
    assert not expected.exists() and not home.exists() and not lad.exists()


@pytest.fixture
def window(application: QApplication, tmp_path: Path) -> Iterator[tuple[MainWindow, str, Path]]:
    root = tmp_path / "library"
    session = finalized(root)
    with Library(root) as library:
        opened = MainWindow(library, recorder=DesktopRecorder(library, forbidden))
        opened.timer.stop()
        settle(opened, application)
        try:
            yield opened, session, root
        finally:
            close(opened, application)


@pytest.mark.parametrize("case", ["GSP03B-RE-02"], ids=["GSP03B-RE-02"])
def test_gui_export_twice_gives_the_same_result(
    case: str,
    window: tuple[MainWindow, str, Path],
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    application: QApplication,
) -> None:
    opened, session, root = window
    before = media(root)
    assert before  # the finalized session has its original media
    exports = tmp_path / "exports"
    exports.mkdir()
    monkeypatch.setattr(QFileDialog, "getExistingDirectory", lambda *args: str(exports))
    stamps = iter([1111, 2222])
    clock = types.SimpleNamespace(
        **{name: getattr(time, name) for name in dir(time) if not name.startswith("_")}
    )
    clock.time_ns = lambda: next(stamps)  # only main.py's folder stamp (ui/main.py:1018)
    monkeypatch.setattr(main_module, "time", clock)
    select(opened, session)
    for _ in range(2):
        opened.export_selected()
        settle(opened, application)
    first = exports / f"Recoryn-{session[:12]}-1111"
    second = exports / f"Recoryn-{session[:12]}-2222"
    assert sorted(path.name for path in exports.iterdir()) == sorted([first.name, second.name])
    assert mapping(first) and mapping(first) == mapping(second)
    assert index(first) == index(second)
    assert media(root) == before  # the originals are unchanged by two exports (C-B4)
