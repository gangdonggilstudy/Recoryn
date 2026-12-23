"""One-off exact edits that turn the copied r3 generator into the r4 generator."""
from pathlib import Path

p = Path(__file__).resolve().parent / "make_r4.py"
t = p.read_text(encoding="utf-8")
pairs = [
    ('    ("R6", "build/g04-f3-hold-u2-product-review/recheck-r6.md", "381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9"),\n]',
     '    ("R6", "build/g04-f3-hold-u2-product-review/recheck-r6.md", "381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9"),\n'
     '    ("R7", "build/g04-f3-hold-u2-product-review/recheck-r7.md", "92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3"),\n]'),
    ('PLACEHOLDERS = ["[r7 판정 대기]", "[정확25 QA 결과 대기]"]',
     'PLACEHOLDERS = ["[R16 결과 대기]", "[r8 판정 대기]"]\nRETIRED = ["[r7 판정 대기]", "[정확25 QA 결과 대기]"]'),
    ('    for name in ["boundary-u2.md", "cases-r3-additions.md", "review-preface.md", "rows-r3-new.txt", "status-u1u2-r3.txt"]:',
     '    for name in ["boundary-u2.md", "cases-r3-additions.md", "cases-r7-section.md", "review-preface.md", "rows-r4-new.txt", "status-u1u2-r4.txt"]:'),
    ('첫 상태 CHANGES_REQUESTED. recheck-r7: [r7 판정 대기].\\n\\n',
     '첫 상태 CHANGES_REQUESTED. recheck-r8: [r8 판정 대기].\\n\\n'),
    ('proof="new preface+six raw review originals; R7 pending"',
     'proof="new preface+seven raw review originals; R8 pending"'),
    ('    new_rows = lf(FRAG / "rows-r3-new.txt").decode("utf-8").splitlines(keepends=True)',
     '    new_rows = lf(FRAG / "rows-r4-new.txt").decode("utf-8").splitlines(keepends=True)'),
    ('    updates["G04-F3-HOLD-U1-U2-PROGRESS"] = lf(FRAG / "status-u1u2-r3.txt").decode("utf-8").rstrip("\\n")',
     '    updates["G04-F3-HOLD-U1-U2-PROGRESS"] = lf(FRAG / "status-u1u2-r4.txt").decode("utf-8").rstrip("\\n")'),
    ('        proof["placeholders"][p] = {ph: text.count(ph) for ph in PLACEHOLDERS}',
     '        proof["placeholders"][p] = {ph: text.count(ph) for ph in PLACEHOLDERS}\n'
     '        assert all(old not in text for old in RETIRED), (p, "retired placeholder left")'),
    ('    (OUT / "work" / "docs-proof-r3.json")', '    (OUT / "work" / "docs-proof-r4.json")'),
    ('    (OUT / "work" / "cases-replacements-r3.json")', '    (OUT / "work" / "cases-replacements-r4.json")'),
    ('"""Assemble r3 LF candidates', '"""Assemble r4 LF candidates'),
]
for old, new in pairs:
    assert t.count(old) == 1, (t.count(old), old[:70])
    t = t.replace(old, new, 1)
p.write_bytes(t.encode("utf-8"))
print("patched", len(pairs))
