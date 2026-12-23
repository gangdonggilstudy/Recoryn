"""G-P12c r2: r1 test module -> r2 (decisions-r3 GP12C-PB-01 rows, PB-02 comments)."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SRC = ROOT / "impl/candidate/tests/ui/test_content_deletion_slots_ui.py"
OUT = ROOT / "r2/candidate/tests/ui/test_content_deletion_slots_ui.py"
TAIL = ROOT / "r2/work/test_tail_r2.py"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("2dc8eaace1cedc7d"), "r1 test"
start = text.index('@pytest.mark.parametrize("row", COMBINED_ROWS)\ndef test_g12c_combined_row(')
text = text[:start] + TAIL.read_text(encoding="utf-8")
E = [
    ('section "G-P12c" -- 32 rows, a family of its\n',
     'section "G-P12c" -- 38 rows, a family of its\n'),
    ('''    # P9 (decisions-r2): the selection read refuses (BASE guard; GS-P01b AP-1) and then the
    # tick's ContentPanel load refuses too (C2): the state when both apply.
    "combined": ["G12C-C2-INTENT-AP1-T"],
}
''', '''    # P9 (decisions-r2), re-fixed on the publish-order stack (decisions-r3): the selection
    # loads t (C2) and GS-P01b's selection read of t refuses (AP-1 reset); one row per order.
    "combined": ["G12C-C2-INTENT-AP1-T", "G12C-C2-INTENT-T-AP1"],
    # decisions-r3 N1/N2: the panel with no session (each main.py reset path) and the
    # live session without a revision (control).
    "no_session": ["G12C-N-GUARD-T", "G12C-N-DELETE-T", "G12C-N-PANEL", "G12C-N-EMPTY-T"],
}
'''),
    ('''    "completion": 1,
    "combined": 1,
}
''', '''    "completion": 1,
    "combined": 2,
    "no_session": 4,
}
'''),
    ('''COMBINED_ROWS = FAMILIES["combined"]
PANEL_ROWS = [row for row in ROWS if row not in TICK_ROWS + COMBINED_ROWS]
ROW_ID = re.compile(
    r"^G12C-(A|B|C1|C2|C3|D|D2|E)-(NONE|INTENT|HISTORY|GONE|MISSING|OUTSIDE)"
    r"(-(REAL|U-MOVED|T|AP1-T))?$"
)

# Hand tokens per exception class (Q7): StateConflict / ValidationError(DHU) / KeyError.
''', '''COMBINED_ROWS = FAMILIES["combined"]
NO_SESSION_ROWS = FAMILIES["no_session"]
PANEL_ROWS = [row for row in ROWS if row not in TICK_ROWS + COMBINED_ROWS + NO_SESSION_ROWS]
ROW_ID = re.compile(
    r"^G12C-(A|B|C1|C2|C3|D|D2|E|N)"
    r"-(NONE|INTENT|HISTORY|GONE|MISSING|OUTSIDE|GUARD|DELETE|PANEL|EMPTY)"
    r"(-(REAL|U-MOVED|T-AP1|AP1-T|T))?$"
)

# Hand tokens per refusal code (P7): the deletion intent / DHU (both classes) / a vanished row.
'''),
    ('''GENERIC = ("지금 이 내용을 읽을 수 없어",)  # neither a deletion nor a history fact (P7)
''', '''GENERIC = ("지금 이 내용을 읽을 수 없어",)  # neither a deletion nor a history fact (P7)
# decisions-r3 (hand literals): the panel without a session, the live empty prompt, the
# GS-P01b C-R2 details text and the finished deletion's warning.
NEUTRAL = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."
RUN_PROMPT = "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
SELECTION_SAFE = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요."
DELETE_DONE = "로컬 삭제를 완료했습니다."
'''),
    ('''    assert len(ROWS) == 33 and len(set(ROWS)) == 33  # 32 (decisions-r1) + 1 combined (r2 P9)
''', '''    # 32 (decisions-r1) + 1 combined (r2 P9) + 1 combined order + 4 no-session (decisions-r3)
    assert len(ROWS) == 38 and len(set(ROWS)) == 38
'''),
    ('''    assert set(PANEL_ROWS) | set(TICK_ROWS) | set(COMBINED_ROWS) == set(ROWS)
    assert len(PANEL_ROWS) + len(TICK_ROWS) + len(COMBINED_ROWS) == len(ROWS)  # disjoint
''', '''    groups = (PANEL_ROWS, TICK_ROWS, COMBINED_ROWS, NO_SESSION_ROWS)
    assert set().union(*map(set, groups)) == set(ROWS)
    assert sum(map(len, groups)) == len(ROWS)  # disjoint
'''),
    ('''    assert (len(PANEL_ROWS), len(TICK_ROWS), len(COMBINED_ROWS)) == (29, 3, 1)
''', '''    assert tuple(map(len, groups)) == (29, 3, 2, 4)
'''),
    ("# --- text table (outside the 32 rows): the text follows the refusal code, not the class ------\n",
     "# --- text table (outside the 38 rows): the text follows the refusal code, not the class ------\n"),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:60], n)
    text = text.replace(old, new)
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
