"""G11b r2: apply review R1 (G11B-R1-01..03) to the r1 test module copy in r2/candidate."""

from __future__ import annotations

import hashlib
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
TEST = R2 / "candidate/tests/ui/test_g11b_live_tick_defense_ui.py"
R1_SHA = "c020b4de"  # prefix of the r1 module (report section 6)

EDITS: list[tuple[str, str]] = [
    (
        "and runs independently of the selected-session sections of ``DesktopAI.tick``. Rows run on\n"
        "BASE ``main.py`` (no X1): the live path alone must raise nothing.\n",
        "and runs independently of the selected-session sections of ``DesktopAI.tick``. The RS rows\n"
        "hold with or without X1 (the MainWindow._tick isolation unit): the live path alone must\n"
        "raise nothing, whatever MainWindow does with its own reads (review G11B-R1-01).\n",
    ),
    ("(families LA, LN, LI, RS; 23 rows).", "(families LA, LN, LI, RS; 25 rows)."),
    # --- LN-05 (G11B-R1-03) ---------------------------------------------------------------
    (
        "    assert rig.holds() == expected\n    no_canary(rig)\n\n\n# --- LI:",
        "    assert rig.holds() == expected\n    no_canary(rig)\n\n\n"
        "@pytest.mark.parametrize(\"case\", [\"G11B-LN-05\"], ids=[\"G11B-LN-05\"])\n"
        "def test_live_hold_state_includes_the_recording_session(case: str, rig: Rig) -> None:\n"
        "    \"\"\"Session A held -> stop -> a new recording B held with the same code: told again.\"\"\"\n"
        "    rig.window.live_stt.setChecked(True)\n"
        "    refusal = Refusal(rig.monkeypatch, rig.library, \"get_session\", LIVE_CALLERS)\n"
        "    refusal.error = StateConflict(DHU)\n"
        "    first = rig.session\n"
        "    assert rig.live() is None\n"
        "    rig.settle()\n"
        "    assert rig.holds() == [HOLD_HISTORY]\n"
        "    rig.window.stop_recording()  # no live tick while stopped: the hold is not cleared\n"
        "    rig.settle()\n"
        "    rig.window.start_recording()\n"
        "    rig.settle()\n"
        "    second = rig.recorder.session_id\n"
        "    assert second and second != first\n"
        "    assert rig.live() is None\n"
        "    rig.settle()\n"
        "    assert refusal.raised == 2\n"
        "    assert rig.holds() == [HOLD_HISTORY, HOLD_HISTORY]  # (session, code) is the state\n"
        "    no_canary(rig)\n\n\n# --- LI:",
    ),
    # --- LI-04 (G11B-R1-02) ---------------------------------------------------------------
    (
        "    [\"G11B-LI-01\", \"G11B-LI-02\", \"G11B-LI-03\"],\n"
        "    ids=[\"G11B-LI-01\", \"G11B-LI-02\", \"G11B-LI-03\"],\n",
        "    [\"G11B-LI-01\", \"G11B-LI-02\", \"G11B-LI-03\", \"G11B-LI-04\"],\n"
        "    ids=[\"G11B-LI-01\", \"G11B-LI-02\", \"G11B-LI-03\", \"G11B-LI-04\"],\n",
    ),
    (
        "    attests: list[int] = []\n"
        "    model_panel = rig.window.model_panel\n"
        "    real_attest = model_panel.request_attestation_check\n"
        "\n"
        "    def attest(*args: Any, **kwargs: Any) -> Any:\n"
        "        attests.append(1)\n"
        "        return real_attest(*args, **kwargs)\n"
        "\n"
        "    rig.monkeypatch.setattr(model_panel, \"request_attestation_check\", attest)\n",
        "    order: list[str] = []  # \"selected\" = a selected-session section ran, \"live\" = _transcribe\n"
        "    model_panel = rig.window.model_panel\n"
        "    real_attest = model_panel.request_attestation_check\n"
        "    counted = bridge._transcribe  # the rig's counting wrapper\n"
        "\n"
        "    def attest(*args: Any, **kwargs: Any) -> Any:\n"
        "        order.append(\"selected\")\n"
        "        return real_attest(*args, **kwargs)\n"
        "\n"
        "    def transcribe(**kwargs: Any) -> None:\n"
        "        order.append(\"live\")\n"
        "        counted(**kwargs)\n"
        "\n"
        "    rig.monkeypatch.setattr(model_panel, \"request_attestation_check\", attest)\n"
        "    rig.monkeypatch.setattr(bridge, \"_transcribe\", transcribe)\n",
    ),
    (
        "        assert attests == []  # the selected sections stopped at the first one\n",
        "        assert \"selected\" not in order  # the selected sections stopped at the first one\n",
    ),
    (
        "    else:\n"
        "        refusal = Refusal(rig.monkeypatch, rig.library, \"get_session\", LIVE_CALLERS)\n"
        "        refusal.error = StateConflict(DHU)\n"
        "        bridge.tick()  # nothing escapes\n"
        "        assert attests == [1] and refusal.raised == 1\n",
        "    elif case == \"G11B-LI-04\":\n"
        "        bridge.tick()  # the normal path: the selected sections first, then the live path\n"
        "        assert order == [\"selected\", \"live\"]\n"
        "        assert rig.transcribe_calls == calls_before + 1\n"
        "        assert rig.holds() == []\n"
        "    else:\n"
        "        refusal = Refusal(rig.monkeypatch, rig.library, \"get_session\", LIVE_CALLERS)\n"
        "        refusal.error = StateConflict(DHU)\n"
        "        bridge.tick()  # nothing escapes\n"
        "        assert order == [\"selected\"] and refusal.raised == 1\n",
    ),
    # --- RS (G11B-R1-01) -------------------------------------------------------------------
    (
        "# --- RS: the X-1 reproduction rows from the ai_bridge side (BASE main.py, no X1) --------------\n",
        "# --- RS: the X-1 reproduction rows from the ai_bridge side (with or without X1) -------------\n",
    ),
    (
        "def test_reproduction_rows_without_x1(case: str, rig: Rig) -> None:\n",
        "def test_reproduction_rows_hold_with_or_without_x1(case: str, rig: Rig) -> None:\n",
    ),
    (
        "    for item in ticks:\n"
        "        assert (\"ai_bridge.py\", \"tick\") not in item[\"frames\"]\n"
        "        assert (\"ai_bridge.py\", \"_live_tick\") not in item[\"frames\"]\n"
        "    assert all((\"ai_bridge.py\", \"tick\") not in report for report in reports)\n",
        "    for item in ticks:  # never an ai_bridge frame, with or without X1\n"
        "        assert all(name != \"ai_bridge.py\" for name, _ in item[\"frames\"]), item[\"frames\"]\n"
        "    assert len(reports) <= 1\n"
        "    assert all(name != \"ai_bridge.py\" for report in reports for name, _ in report)\n",
    ),
    (
        "    if residue:\n"
        "        # Without X1 the next refused read is MainWindow's own chunks read (R-S-off shape).\n"
        "        for item in ticks:\n"
        "            assert type(item[\"error\"]) is ValidationError and item[\"error\"].args == (DHU,)\n"
        "            assert item[\"frames\"][0] == (\"main.py\", \"_tick\")\n"
        "            assert item[\"frames\"][1] == (\"library.py\", \"chunks\"), item[\"frames\"]\n"
        "        assert len(reports) == 1\n"
        "        assert rig.provider.calls == calls_before  # provisional transcription held\n",
        "    if residue:\n"
        "        # X1-independent: either nothing escapes (X1 isolates MainWindow's reads), or only\n"
        "        # MainWindow's own chunks read refuses (no X1, the R-S-off shape).\n"
        "        for item in ticks:\n"
        "            error = item[\"error\"]\n"
        "            if error is not None:\n"
        "                assert type(error) is ValidationError and error.args == (DHU,)\n"
        "                assert item[\"frames\"][0] == (\"main.py\", \"_tick\")\n"
        "                assert item[\"frames\"][1] == (\"library.py\", \"chunks\"), item[\"frames\"]\n"
        "        assert rig.provider.calls == calls_before  # provisional transcription held\n",
    ),
]


def main() -> None:
    data = TEST.read_bytes()
    assert hashlib.sha256(data).hexdigest().startswith(R1_SHA), "run once, on the r1 copy"
    text = data.decode("utf-8")
    for old, new in EDITS:
        assert text.count(old) == 1, (old[:80], text.count(old))
        text = text.replace(old, new)
    out = text.encode("utf-8")
    assert b"\r" not in out
    TEST.write_bytes(out)
    print(len(EDITS), hashlib.sha256(out).hexdigest())


if __name__ == "__main__":
    main()
