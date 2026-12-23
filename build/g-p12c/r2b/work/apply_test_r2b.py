"""G-P12c r2b (decisions-r4): r2 test module -> r2b. Test only; the product is unchanged."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SRC = ROOT / "r2/candidate/tests/ui/test_content_deletion_slots_ui.py"
OUT = ROOT / "r2b/candidate/tests/ui/test_content_deletion_slots_ui.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("e8dc2ad470f082f9"), "r2 test"
OLD = '''        rig.select("s")
        rig.tick()
        session = "s"
'''
NEW = '''        rig.select("s")
        rig.tick()
        # r2b (decisions-r4): GS-P01b's selection read of s finishes before the fault, so the
        # tick's load stays a same-session load (C1) whatever the reader pool's timing.
        assert pump(rig.app, lambda: selection_idle(rig.window))
        session = "s"
'''
assert text.count(OLD) == 1, text.count(OLD)
text = text.replace(OLD, NEW)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
