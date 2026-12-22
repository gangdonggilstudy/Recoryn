"""FIX-R15 step 3: 7d changes the stamp before the after-cut; 7e global best-effort deadline."""
import sys
from pathlib import Path

path = Path(sys.argv[1]) / "tests/unit/test_library_db_lanes.py"
text = path.read_bytes().decode("utf8")
old = '''        def changing(targets, *, page, real_cut=real_cut, clock=clock, changes=changes):
            result = real_cut(targets, page=page)
            changes.append(targets)
            if len(changes) == 2:
                fences.add("old")  # explicit negative-stamp injection
                clock[0] = 1001.0
            return result
'''
new = '''        def changing(targets, *, page, real_cut=real_cut, clock=clock, changes=changes):
            changes.append(targets)
            if len(changes) == 2:
                fences.add("old")  # explicit negative-stamp injection before the after-cut
                clock[0] = 1001.0
            return real_cut(targets, page=page)
'''
assert text.count(old) == 1
text = text.replace(old, new)
anchor = "        # 8-10. Committed facts the proof refuses (actual on-disk values, restored after).\n"
assert text.count(anchor) == 1
block = '''        # 7e. Global best-effort repair stops at its deadline; the caller still answers.
        stamp = fences.version("old")
        ticks, attempts = [], []
        real_target = library._reconcile_entry_target

        def tick(ticks=ticks):
            ticks.append(True)
            return 1000.0 if len(ticks) == 1 else 1001.0

        def attempt(*args, real_target=real_target, attempts=attempts, **kwargs):
            attempts.append(args)
            return real_target(*args, **kwargs)

        with monkeypatch.context() as local:
            local.setattr(library_module, "_entry_clock", tick)
            local.setattr(library, "_reconcile_entry_target", attempt)
            assert library.pending_deletions() == []
        assert attempts == [] and len(ticks) >= 2 and fences.version("old") == stamp
        rows.append({"case": "global-best-effort-deadline", "repair_attempts": 0})

'''
text = text.replace(anchor, block + anchor)
path.write_bytes(text.encode("utf8"))
print("ok")
