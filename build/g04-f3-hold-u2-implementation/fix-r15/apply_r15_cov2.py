"""FIX-R15 step 2: three more explicit-injection subtraces inside the same L21 helper."""
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "tests/unit/test_library_db_lanes.py"
text = path.read_bytes().decode("utf8")
anchor = "        # 8-10. Committed facts the proof refuses (actual on-disk values, restored after).\n"
assert text.count(anchor) == 1
block = '''        # 7b. Explicit missing-history flag: the proof refuses, fence kept.
        stamp = fences.version("old")
        with monkeypatch.context() as local:
            local.setattr(library, "_missing_deletion_history", True)
            with pytest.raises(ValidationError) as missing_history:
                library.get_session("old")
        assert missing_history.value.args == unavailable and fences.version("old") == stamp
        rows.append({"case": "missing-history-flag", "args": missing_history.value.args})

        # 7c. Explicitly injected instance change between cuts: HISTORY_UNAVAILABLE.
        cuts = []

        def other_instance(targets, *, page, real_cut=real_cut, cuts=cuts):
            result = real_cut(targets, page=page)
            cuts.append(result)
            return replace(result, instance="R15-hand-other") if len(cuts) == 2 else result

        with monkeypatch.context() as local:
            local.setattr(library, "_query_only_cut", other_instance)
            with pytest.raises(ValidationError) as moved:
                library.get_session("old")
        assert moved.value.args == unavailable and len(cuts) == 2
        assert fences.version("old") == stamp
        rows.append({"case": "instance-change-between-cuts", "args": moved.value.args})

        # 7d. The stamp changes at the after-cut and the 1 s budget is then spent.
        clock, changes = [1000.0], []

        def changing(targets, *, page, real_cut=real_cut, clock=clock, changes=changes):
            result = real_cut(targets, page=page)
            changes.append(targets)
            if len(changes) == 2:
                fences.add("old")  # explicit negative-stamp injection
                clock[0] = 1001.0
            return result

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", lambda clock=clock: clock[0])
            local.setattr(library, "_query_only_cut", changing)
            with pytest.raises(StateConflict) as spent:
                library.get_session("old")
        assert spent.value.args == busy and len(changes) == 2
        assert fences.version("old") > stamp
        rows.append({"case": "changed-then-budget-spent", "args": spent.value.args})

'''
text = text.replace(anchor, block + anchor)
path.write_bytes(text.encode("utf8"))
print("ok")
