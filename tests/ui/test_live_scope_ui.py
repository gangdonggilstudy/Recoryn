"""DEF-G13B-LIVESEL (A): the version list scope hint and the one switch notice.

Rows U-01, U-02a, U-03 and U-04 of build/def-g13b-livesel/impl/case-space.md section 4.
A real library, content store and AIService (the service rows' rig) feed a real
ContentPanel; expected labels and notices are hand literals.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QApplication

from recoryn.ui.content import ContentPanel
from tests.integration.test_live_scope_follow import Provider, Rig, rig

NOTICE = " · 임시 전사 설정이 바뀌어 새 결과로 전환했습니다 · 이전 결과는 버전 목록에 보존합니다"


@pytest.fixture(scope="module")
def app() -> QApplication:
    existing = QApplication.instance()
    return existing if isinstance(existing, QApplication) else QApplication([])


def sync(fn: Callable[[], Any], done: Callable[[Any], None], failed: Any = None) -> bool:
    done(fn())
    return True


@contextmanager
def panel_for(r: Rig, app: QApplication) -> Iterator[ContentPanel]:
    panel = ContentPanel(r.store, sync)
    try:
        yield panel
    finally:
        panel.close()
        panel.deleteLater()
        app.processEvents()


def labels(panel: ContentPanel) -> list[str]:
    return [panel.versions.itemText(index) for index in range(panel.versions.count())]


def expected(r: Rig, hints: dict[str, str]) -> list[str]:
    """Hand label per transcript revision: kind, id, the scope's hint, the selection mark."""
    active = r.store.active_transcript(r.session)["revision_id"]
    values = []
    for item in r.store.list_revisions(r.session, "transcript"):
        scope = item["coverage"]["checkpoint"]["stream_scope"]["config_key"]
        label = f"draft · {item['revision_id'][:10]} · {hints[scope]}"
        values.append(label + (" · 선택됨" if item["revision_id"] == active else ""))
    return values


def test_u01_live_draft_labels_carry_the_scope_hint(tmp_path: Path, app: QApplication) -> None:
    with rig(tmp_path / "producer") as r, panel_for(r, app) as panel:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("whisper-a", provider_id="openai"))
        r.chunk()
        r.live(service, "B", Provider("whisper-b", provider_id="openai"))
        panel.load(r.session)
        assert labels(panel) == expected(r, {"A": "openai whisper-a", "B": "openai whisper-b"})
    with rig(tmp_path / "ordinal") as r, panel_for(r, app) as panel:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))  # provider_id "fixture": no producer (GS-P09b)
        r.chunk()
        r.live(service, "B", Provider("b"))
        panel.load(r.session)
        assert labels(panel) == expected(r, {"A": "설정 1", "B": "설정 2"})


def test_u02a_the_followed_switch_is_shown_once(tmp_path: Path, app: QApplication) -> None:
    with rig(tmp_path) as r, panel_for(r, app) as panel:
        service = r.service()
        r.chunk()
        r.live(service, "A", Provider("a"))
        panel.load(r.session)
        assert not panel.status.text().endswith(NOTICE)
        r.chunk()
        r.live(service, "B", Provider("b"))
        panel.load(r.session)
        b1 = r.head("B")["revision_id"]
        assert panel.revision["revision_id"] == b1
        assert panel.status.text().endswith(NOTICE)
        assert panel.status.text().count(NOTICE) == 1


def test_u03_a_same_scope_update_has_no_notice(tmp_path: Path, app: QApplication) -> None:
    with rig(tmp_path) as r, panel_for(r, app) as panel:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        panel.load(r.session)
        r.chunk()
        r.live(service, "A", a)
        panel.load(r.session)
        assert panel.revision["revision_id"] == r.head("A")["revision_id"]
        assert NOTICE not in panel.status.text()


def test_u04_viewing_an_older_version_is_kept_without_notice(
    tmp_path: Path, app: QApplication
) -> None:
    with rig(tmp_path) as r, panel_for(r, app) as panel:
        service, a = r.service(), Provider("a")
        r.chunk()
        r.live(service, "A", a)
        a1 = r.head("A")["revision_id"]
        r.chunk()
        r.live(service, "A", a)
        panel.load(r.session)
        panel.versions.setCurrentIndex(panel.versions.findData(a1))  # view only, no selection
        assert panel.revision["revision_id"] == a1
        r.chunk()
        r.live(service, "B", Provider("b"))
        panel.load(r.session)
        assert r.state()[0] == r.head("B")["revision_id"]  # the selection did follow
        assert panel.revision["revision_id"] == a1
        assert NOTICE not in panel.status.text()


def test_declared_ui_denominator() -> None:
    names = [name for name in globals() if name.startswith("test_u0")]
    assert len(names) == 4  # U-01, U-02a, U-03, U-04 (U-02b waits for the G12 kind decision)
