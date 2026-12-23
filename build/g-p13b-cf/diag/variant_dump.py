"""G-P13b c-f (G13R-09 f): live transcription resumed after a renewed model confirmation,
on the public path (MainWindow, AI bridge, service), not the pure key function (T27).

F 2: only the model's terms change (a LICENSE file is added), so the resumed live job sends
only the new chunk ([0, 2000]); or the model bytes change, so the result scope changes and
both chunks are sent again ([0, 0, 2000], hand expectation). Hand-written from
docs/testing/g13-manual-model-cases.md section G-P13b-c-f. The window comes from the live UI
fixture (tests/ui/test_live_ui.py:109-138); this module's autouse fixture replaces the
CredentialVault before it (reads None, writes and deletes fail). Synthetic bytes only.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
from PySide6.QtWidgets import QMessageBox

from tests.ui import test_live_ui as live

pytestmark = pytest.mark.ui

ui = live.ui  # the live UI fixture, reused as is (real MainWindow, recorder, fake provider)

# Hand-written (ID, change) table (case-space section 1).
F_ROWS = [("G13B-F-01", "terms"), ("G13B-F-02", "bytes")]
F_CASES = [pytest.param(change, id=case_id) for case_id, change in F_ROWS]
CALLS = {"terms": [0, 2000], "bytes": [0, 0, 2000]}


class FakeVault:
    """The credential backend of every window here: nothing is read, written or deleted."""

    def read(self, key: str) -> bytes | None:
        return None

    def write(self, *args: Any) -> None:
        pytest.fail("no credential writes")

    def delete(self, *args: Any) -> None:
        pytest.fail("no credential deletion")


@pytest.fixture(autouse=True)
def fake_vault(monkeypatch: pytest.MonkeyPatch) -> FakeVault:
    """Autouse, so it is set up before ``ui`` creates the MainWindow (same scope)."""
    import recoryn.security as security
    from recoryn.security import CredentialVault

    backend = FakeVault()
    monkeypatch.setattr(
        security, "CredentialVault", lambda: CredentialVault(backend=backend, namespace="g13b-f")
    )
    return backend


def checkpoint(window: Any, session: str) -> dict[str, Any]:
    return window.ai_bridge.store.active_transcript(session)["coverage"]["checkpoint"]


@pytest.mark.parametrize("change", F_CASES)
def test_a_renewed_confirmation_resumes_live_transcription_on_the_public_path(
    ui: Any, fake_vault: FakeVault, monkeypatch: pytest.MonkeyPatch, change: str
) -> None:
    app, window, provider, session = ui
    assert window.privacy_panel.vault._backend is fake_vault  # no real Credential Manager
    bridge, privacy = window.ai_bridge, window.privacy_panel
    model = Path(window.local_model.text())
    before = window.model_panel.model_snapshot(model)
    live.emit(window, 1_000_000_000)
    window.live_stt.setChecked(True)
    live.wait_live(app, window, session)
    assert provider.calls == [0]
    first = checkpoint(window, session)
    assert first["stream_complete"] is True  # the premise of "no resend" (app/ai.py:388-397)
    assert first["stream_scope"]["config_key"] == before.artifact_digest + ":cpu"
    keys = [privacy.config_key(kind, session_id=session) for kind in ("stt", "summary")]

    if change == "terms":
        (model / "LICENSE").write_bytes(b"Synthetic license text")
    else:
        (model / "model.bin").write_bytes(b"synthetic-model.bin, other bytes")
    after = window.model_panel.model_snapshot(model)
    if change == "terms":
        assert after.artifact_digest == before.artifact_digest
        assert after.terms_digest != before.terms_digest
    else:
        assert after.artifact_digest != before.artifact_digest

    window.recorder.resume()
    live.emit(window, 3_000_000_000)
    live.spin(app, lambda: len(window.library.chunks(session)) == 2)
    held = bridge._live_jobs[session]
    # The next live request is held for the new confirmation: nothing is sent meanwhile.
    live.spin(app, lambda: (window._tick(), session in bridge._live_blocked)[1] and not bridge.busy)
    assert "MODEL_CONFIRMATION_REQUIRED" in bridge.panel.job_status.text()
    assert provider.calls == [0] and bridge._live_jobs[session] == held

    live.confirm_model(window, after)
    defaults: list[Any] = []

    def approve(parent: Any, title: str, body: str, buttons: Any, default: Any) -> Any:
        defaults.append(default)
        return QMessageBox.StandardButton.Yes

    monkeypatch.setattr(QMessageBox, "question", approve)
    bridge.retry_live()
    live.wait_live(app, window, session)
    assert defaults == [QMessageBox.StandardButton.No]  # the explicit re-run question
    assert bridge._live_jobs[session] != held
    assert provider.calls == CALLS[change]
    second = checkpoint(window, session)
    import json, os
    revisions = window.ai_bridge.store.content.list_revisions(session, "transcript") if hasattr(window.ai_bridge.store, "content") else None
    dump = {"change": change, "before": before.artifact_digest, "after": after.artifact_digest,
            "first": first["stream_scope"], "second": second["stream_scope"],
            "second_ids": second["processed_chunk_ids"],
            "active": window.ai_bridge.store.active_transcript(session).get("revision_id"),
            "store_type": type(window.ai_bridge.store).__name__}
    if revisions is not None:
        dump["revisions"] = [(r.get("revision_id"), r.get("kind"), r.get("coverage", {}).get("checkpoint", {}).get("stream_scope")) for r in revisions]
    Path(os.environ["TEMP"], "dump-" + change + ".json").write_text(json.dumps(dump, indent=1), "utf8")
    print("DUMP", json.dumps(dump))
    assert second["stream_complete"] is True
    if change == "terms":
        assert second["stream_scope"]["config_key"] == first["stream_scope"]["config_key"]
    else:
        assert second["stream_scope"]["config_key"] == after.artifact_digest + ":cpu"
        assert second["stream_scope"]["config_key"] != first["stream_scope"]["config_key"]
    chunks = {chunk.chunk_id for chunk in window.library.chunks(session)}
    assert len(chunks) == 2 and set(second["processed_chunk_ids"]) == chunks
    assert len(second["processed_chunk_ids"]) == 2
    assert second["resolved_origin_ns"] == 1_000_000_000
    assert [privacy.config_key(kind, session_id=session) for kind in ("stt", "summary")] == keys


def test_declared_f_denominator() -> None:
    assert [change for _, change in F_ROWS] == ["terms", "bytes"] and len(F_ROWS) == 2
    assert [case_id for case_id, _ in F_ROWS] == ["G13B-F-01", "G13B-F-02"]
