"""GS-P01c r2 (decisions-r1 GSC-R1-01/02): test module 2b8c4ef3 -> r2. Product unchanged."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/gs-p01c")
SRC = ROOT / "candidate/tests/ui/test_gsp01c_warning_slot_ui.py"
OUT = ROOT / "r2/candidate/tests/ui/test_gsp01c_warning_slot_ui.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("2b8c4ef389e09f66"), "r1 test"
E = [
    # Hand literals (GSC-R1-01/02).
    ('READY = {"status": "READY", "code": ""}\n',
     'READY = {"status": "READY", "code": ""}\n'
     '# GSC-R1-02: the receipt a power event leaves until the history is audited again.\n'
     'HISTORY_HELD = {"status": "UNAVAILABLE", "code": "DELETION_HISTORY_UNAVAILABLE"}\n'
     'HISTORY_SUSPENDED = "삭제 이력 확인 보류 · 절전 알림"\n'),
    # GSC-R1-01: deletion_status is part of the K1 facts (C-O3).
    ('''        "retry all": window.retry_all_button.isEnabled(),
        "retry selected": window.retry_delete_button.isEnabled(),
        "pending row selected": window.pending_list.currentItem() is not None,
    }
''', '''        "retry all": window.retry_all_button.isEnabled(),
        "retry selected": window.retry_delete_button.isEnabled(),
        "pending row selected": window.pending_list.currentItem() is not None,
        "deletion_status": window.deletion_status.text(),
    }
'''),
    ('''        expect.equal(f"{when} storage pending", facts["storage pending"], [SID])
''', '''        expect.equal(f"{when} storage pending", facts["storage pending"], [SID])
        # U20 (GSC-R1-01): the pending area names the stored count and asks for a retry; the
        # rest of its wording (G05 RETRY_REQUIRED) is not pinned here.
        status = facts["deletion_status"]
        count = f"삭제 대기 {len(facts['storage pending'])}건"
        expect.true(f"{when} deletion_status names the stored count", count in status, status)
        expect.true(f"{when} deletion_status asks for a retry", "재시도 필요" in status, status)
'''),
    # GSC-R1-02: LT-07 after the suspend, the receipt is held until the next audit.
    ('''    expect.equal("0 warning after the suspend notice", window.warning.text(), SUSPEND)
    expect.true("0 held still running", window.busy is True)
''', '''    expect.equal("0 warning after the suspend notice", window.warning.text(), SUSPEND)
    expect.true("0 held still running", window.busy is True)
    expect.equal("0 receipt after the suspend", rig.library.deletion_history_status(), HISTORY_HELD)
    expect.equal("0 history status", window.history_status.text(), HISTORY_SUSPENDED)
'''),
    ('''    window._tick()
    look(expect, window, "3 after tick", "", text)
    expect.equal("excepthook", reported, [])
    expect.done()
''', '''    window._tick()
    look(expect, window, "3 after tick", "", text)
    expect.equal("3 receipt still held", rig.library.deletion_history_status(), HISTORY_HELD)
    expect.equal("3 history status", window.history_status.text(), HISTORY_SUSPENDED)
    expect.equal("excepthook", reported, [])
    expect.done()
'''),
    # GSC-R1-02: LT-08 the resume audits again (main.py _power_event: _request_history(force)).
    ('''    window._power_event("resume")
    look(expect, window, "1 resume notice", text, RESUME)
    settle(application, window)
    window._tick()
''', '''    window._power_event("resume")
    look(expect, window, "1 resume notice", text, RESUME)
    settle(application, window)
    expect.equal("2 receipt after the resume audit", rig.library.deletion_history_status(), READY)
    window._tick()
'''),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:70], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
