"""X1-TICK-FIX r2 (pB review X1R-PB-01/02): test tail S9 pending-deletion sentinel, mutant XT11,
case document status/BASE/results. main.py is unchanged."""
import pathlib
import shutil

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")
R2 = ROOT / "r2"
(R2 / "work").mkdir(parents=True, exist_ok=True)
for name in ("test_tail.py", "make_test.py", "mutants_x1.py"):
    shutil.copyfile(ROOT / "work" / name, R2 / "work" / name)
shutil.copyfile(ROOT / "case-space.md", R2 / "case-space.md")


def edit(path: pathlib.Path, pairs: list[tuple[str, str]]) -> None:
    text = path.read_text(encoding="utf-8")
    for old, new in pairs:
        assert text.count(old) == 1, (path.name, old[:60], text.count(old))
        text = text.replace(old, new)
    path.write_bytes(text.encode("utf-8"))


edit(R2 / "work/test_tail.py", [
    ('''ALL_SECTIONS = {
    "S0 elapsed": True,
    "S2/S3/S5 indicator": True,
    "S2/S5/S6 warning(alert)": True,
    "S4 track_health": True,
    "S7 captured": True,
    "S8 meter": True,
}
''', '''ALL_SECTIONS = {
    "S0 elapsed": True,
    "S2/S3/S5 indicator": True,
    "S2/S5/S6 warning(alert)": True,
    "S4 track_health": True,
    "S7 captured": True,
    "S8 meter": True,
    "S9 pending deletions": True,
}
MARKS = {
    "indicator": "SENTINEL-INDICATOR",
    "warning": "SENTINEL-WARNING",
    "track_health": "SENTINEL-TRACK-HEALTH",
    "captured": "SENTINEL-CAPTURED",
    "deletion_status": "SENTINEL-PENDING",
}


def marked_tick(rig: Rig) -> dict[str, Any]:
    """One _tick with every section marked, the pending-deletion area (S9) included.

    An unconfirmed pending entry is shown for this tick only (that branch reads only the
    count). Every field is read right after _tick, before processEvents, so only _tick
    could have changed a marker (pB review X1R-PB-01 probe).
    """
    window = rig.window
    saved = (window._pending_deletions, window._pending_unconfirmed)
    window._pending_deletions = {"x1-ghost": {"session_id": "x1-ghost", "media_present": False}}
    window._pending_unconfirmed = True
    for field, mark in MARKS.items():
        getattr(window, field).setText(mark)
    window.meters["mic"].setValue(77)
    window.elapsed.setText("SENTINEL-ELAPSED")
    error: BaseException | None = None
    try:
        window._tick()
    except Exception as caught:  # noqa: BLE001 - the observation itself
        error = caught
    texts = {field: getattr(window, field).text() for field in MARKS}
    sections = {
        "S0 elapsed": window.elapsed.text() != "SENTINEL-ELAPSED",
        "S2/S3/S5 indicator": texts["indicator"] != MARKS["indicator"],
        "S2/S5/S6 warning(alert)": texts["warning"] != MARKS["warning"],
        "S4 track_health": texts["track_health"] != MARKS["track_health"],
        "S7 captured": texts["captured"] != MARKS["captured"],
        "S8 meter": window.meters["mic"].value() != 77,
        "S9 pending deletions": texts["deletion_status"] != MARKS["deletion_status"],
    }
    window._pending_deletions, window._pending_unconfirmed = saved
    rig.app.processEvents()
    return {
        "error": None if error is None else repr(error),
        "error_type": None if error is None else type(error).__name__,
        "sections": sections,
        **texts,
    }
'''),
])
text = (R2 / "work/test_tail.py").read_text(encoding="utf-8")
n = text.count("marked = rig.tick(sentinels=True)")
assert n == 4, n  # the four row families that take a section map
text = text.replace("marked = rig.tick(sentinels=True)", "marked = marked_tick(rig)")
(R2 / "work/test_tail.py").write_bytes(text.encode("utf-8"))

edit(R2 / "work/make_test.py", [
    ('ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")',
     'ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01-x1-tick-fix")  # r2 copy'),
    ('OUT = ROOT / "candidate/tests/ui/test_x1_tick_isolation_ui.py"',
     'OUT = ROOT / "r2/candidate/tests/ui/test_x1_tick_isolation_ui.py"'),
    ('tail = (ROOT / "work/test_tail.py").read_bytes().decode("utf-8")',
     'tail = (ROOT / "r2/work/test_tail.py").read_bytes().decode("utf-8")'),
])

edit(R2 / "work/mutants_x1.py", [
    ('''    elif ident == "XT10":  # partial order: the meter section moves after the AI tick (2 spans)
''', '''    elif ident == "XT11":  # partial order: the pending-deletion section moves after the AI tick
        one(PENDING, "")
        one(ISOLATED_TICK, ISOLATED_TICK + PENDING)
    elif ident == "XT10":  # partial order: the meter section moves after the AI tick (2 spans)
'''),
    ('''METERS = """''', '''PENDING = """        if self._pending_deletions:
            # Refresh only the dedicated area; recording/device alerts keep the warning slot.
            self._show_pending_deletions()
"""
METERS = """'''),
    ("usage: python mutants_x1.py <XT1..XT10|RESTORE> <tree>", "usage: python mutants_x1.py <XT1..XT11|RESTORE> <tree>"),
])
print("r2 work edited")
