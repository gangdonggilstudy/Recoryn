

# ---- pB review variant (not a product test): the combined row's facts recorded, not asserted
import json as _pb_json  # noqa: E402
import os as _pb_os  # noqa: E402


def test_pb_combined_soft(rig_factory: Callable[..., Rig]) -> None:
    """Same steps as G12C-C2-INTENT-AP1-T; every fact is recorded so the publish-order stack
    shows which of them hold when the selection trigger behaves differently."""
    rig = rig_factory("o", "t")
    rig.select("o")
    rig.tick()
    panel = rig.panel
    facts: dict[str, object] = {"start_o": panel.session_id == "o" and "o-SUM" in panel.claims.toPlainText()}
    rig.reader_job("t")
    facts["delete_pending"] = rig.library.delete_session("t")["state"]
    warning = rig.window.warning.text()
    errors, announced, mark = len(rig.slot_errors), len(rig.said.seen), len(rig.events)
    rig.select("t")
    after_select = list(rig.events[mark:])
    facts["select_events"] = after_select
    facts["select_loaded"] = any(e.startswith("load:") for e in after_select)
    facts["select_slot_errors"] = len(rig.slot_errors) - errors
    facts["select_panel_enabled"] = panel.isEnabled()
    facts["select_session_id"] = panel.session_id
    facts["select_status"] = panel.status.text()
    events = rig.tick()
    facts["tick_events"] = events
    facts["slot_errors_total"] = len(rig.slot_errors) - errors
    facts["session_id"] = panel.session_id
    facts["revision_none"] = panel.revision is None
    facts["table_rows"] = panel.table.rowCount()
    facts["versions"] = panel.versions.count()
    facts["summaries"] = panel.summary_candidates.count()
    facts["o_sum_shown"] = "o-SUM" in panel.claims.toPlainText()
    facts["panel_enabled"] = panel.isEnabled()
    facts["warning_same"] = rig.window.warning.text() == warning
    facts["status"] = panel.status.text()
    facts["run_prompt"] = RUN_TRANSCRIPTION in panel.status.text()
    facts["deleted_token"] = all(token in panel.status.text() for token in DELETED)
    facts["unreadable_announcements"] = list(rig.said.unreadable(announced))
    out = _pb_os.environ.get("PB_OUT")
    if out:
        _pb_os.makedirs(out, exist_ok=True)
        with open(_pb_os.path.join(out, "combined-soft.json"), "w", encoding="utf-8") as handle:
            _pb_json.dump(facts, handle, ensure_ascii=False, indent=2, default=str)
    # the order-independent part of the original row (P9) and slot errors only
    assert facts["slot_errors_total"] == 0
    assert facts["session_id"] in (None, "t")
    assert facts["revision_none"] and facts["table_rows"] == 0
    assert facts["versions"] == 0 and facts["summaries"] == 0
    assert not facts["o_sum_shown"] and not facts["panel_enabled"] and facts["warning_same"]
