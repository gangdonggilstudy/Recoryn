"""Review-only reproduction of OBS-CF-1 (root non-author review, not a submission).

F-02 flow of the candidate (model bytes change -> re-confirmation -> retry_live), then one
more sealed chunk. Records which transcript stays active and whether later live drafts of
the new result scope are ever selected. HEAD product, synthetic bytes, fake vault.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QMessageBox

from tests.ui import test_live_ui as live

pytestmark = pytest.mark.ui
ui = live.ui


class FakeVault:
    def read(self, key: str) -> bytes | None:
        return None

    def write(self, *args: Any) -> None:
        pytest.fail("no credential writes")

    def delete(self, *args: Any) -> None:
        pytest.fail("no credential deletion")


@pytest.fixture(autouse=True)
def fake_vault(monkeypatch: pytest.MonkeyPatch) -> FakeVault:
    import recoryn.security as security
    from recoryn.security import CredentialVault

    backend = FakeVault()
    monkeypatch.setattr(
        security, "CredentialVault", lambda: CredentialVault(backend=backend, namespace="rcy-r")
    )
    return backend


def drafts(window: Any, session: str) -> list[dict[str, Any]]:
    return [
        r
        for r in window.ai_bridge.store.list_revisions(session, "transcript")
        if r["kind"] == "draft" and r["coverage"]["checkpoint"]["stream_complete"] is True
    ]


def test_obs_cf1_new_scope_live_drafts_stay_candidates(
    ui: Any, fake_vault: FakeVault, monkeypatch: pytest.MonkeyPatch
) -> None:
    app, window, provider, session = ui
    assert window.privacy_panel.vault._backend is fake_vault
    bridge, store = window.ai_bridge, window.ai_bridge.store
    model = Path(window.local_model.text())
    live.emit(window, 1_000_000_000)
    window.live_stt.setChecked(True)
    live.wait_live(app, window, session)
    first = drafts(window, session)[-1]
    assert first["selected"] and provider.calls == [0]

    (model / "model.bin").write_bytes(b"synthetic-model.bin, other bytes")
    after = window.model_panel.model_snapshot(model)
    window.recorder.resume()
    live.emit(window, 3_000_000_000)
    live.spin(app, lambda: len(window.library.chunks(session)) == 2)
    live.spin(app, lambda: (window._tick(), session in bridge._live_blocked)[1] and not bridge.busy)
    live.confirm_model(window, after)
    monkeypatch.setattr(QMessageBox, "question", lambda *a: QMessageBox.StandardButton.Yes)
    bridge.retry_live()
    live.wait_live(app, window, session)
    assert provider.calls == [0, 0, 2000]
    second = drafts(window, session)[-1]
    active = store.active_transcript(session)

    # One more sealed chunk under the new confirmation (same new scope).
    window.recorder.resume()
    live.emit(window, 5_000_000_000)
    old_job = bridge._live_jobs[session]
    live.spin(app, lambda: len(window.library.chunks(session)) == 3)
    live.spin(app, lambda: (window._tick(), bridge._live_jobs.get(session) != old_job)[1])
    live.wait_live(app, window, session)
    third = drafts(window, session)[-1]
    active_later = store.active_transcript(session)
    for _ in range(3):
        window._tick()
    panel_revision = getattr(getattr(bridge, "panel", None), "revision", None)
    record = {
        "calls": provider.calls,
        "first": [first["revision_id"], first["coverage"]["checkpoint"]["stream_scope"]],
        "second": [
            second["revision_id"],
            second["selected"],
            second.get("parent_revision_id"),
            second["coverage"]["checkpoint"]["processed_chunk_ids"],
        ],
        "third": [
            third["revision_id"],
            third["selected"],
            third.get("parent_revision_id"),
            len(third["coverage"]["checkpoint"]["processed_chunk_ids"]),
            third["coverage"]["checkpoint"]["stream_scope"]["config_key"]
            == second["coverage"]["checkpoint"]["stream_scope"]["config_key"],
        ],
        "active_after_resume": active["revision_id"] if active else None,
        "active_after_third_chunk": active_later["revision_id"] if active_later else None,
        "active_segments": len(active_later["segments"]) if active_later else None,
        "panel_revision": panel_revision["revision_id"] if panel_revision else None,
    }
    print("OBS-CF-1 " + json.dumps(record))
    # The observation, as asserted facts on HEAD:
    assert active["revision_id"] == first["revision_id"]
    assert not second["selected"]
    assert provider.calls == [0, 0, 2000, 4000]
    assert active_later["revision_id"] == first["revision_id"]
    assert not third["selected"]
