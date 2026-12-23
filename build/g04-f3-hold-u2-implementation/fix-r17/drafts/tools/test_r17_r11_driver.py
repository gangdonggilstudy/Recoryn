"""Development driver only (never part of a patch): runs the R17 U2P-R-11 subtrace alone,
without the other L21 subtraces. The gate evidence is the real L21 node."""

import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location(
    "r17_r11_lanes", Path(__file__).resolve().parent / "tests/unit/test_library_db_lanes.py"
)
assert _spec is not None and _spec.loader is not None
lanes = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(lanes)


def test_r17_r11_driver(tmp_path, monkeypatch):
    lanes._r17_r11_combined_states(tmp_path, monkeypatch)
