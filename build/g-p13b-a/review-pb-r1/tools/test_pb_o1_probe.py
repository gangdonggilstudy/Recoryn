"""Reviewer probe (not a delivered test): does one tick show the pending cleanup that its
own release caused (decision O-1: release before cleanup_pending)? An idle copy holding a
foreign file cannot be deleted, so its release leaves one CLEANUP_PENDING copy."""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.ui.test_manual_model_ui import PENDING_TEXT, Window, idle_copy_on, world  # noqa: F401

pytestmark = pytest.mark.ui


def test_pb_one_tick_counts_the_cleanup_its_release_left(world: Window, tmp_path: Path) -> None:
    from recoryn.models._artifact_io import release_idle

    space, bundle = idle_copy_on(tmp_path)
    stray = bundle.directory / "stray.tmp"
    stray.write_bytes(b"not ours")
    space.low_at = {bundle.directory}
    try:
        world.bridge.tick()
        assert bundle.state == "CLEANUP_PENDING" and stray.read_bytes() == b"not ours"
        assert world.window.model_panel.cleanup_status.text() == PENDING_TEXT
    finally:
        stray.unlink(missing_ok=True)
    assert release_idle() == 0
    world.bridge.tick()
    assert world.window.model_panel.cleanup_status.text() == ""
