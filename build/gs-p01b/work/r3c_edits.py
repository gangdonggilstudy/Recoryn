"""GS-P01b r3c (root, review-root-r2 GPB-R2-01): case-document-only edits on r3 07117f9c.
Tests and product bytes are unchanged."""
import hashlib
import pathlib

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01b")
src = (HERE / "r3/case-space.md").read_bytes().decode("utf-8")
assert hashlib.sha256(src.encode()).hexdigest().startswith("07117f9cbeec60b9"), "r3 case document"
OLD_R4 = (
    "details 기대 미정: r1 C-R2는 SAFE(contract-draft.md:109)이나 AP-1에서는 worker 읽기가 "
    "성공할 수 있음(rows.md §6 U1);"
)
NEW_R4 = (
    "details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 "
    "않는다. B의 worker 선택 읽기 0도 단언);"
)
E = [
    # (a) section 7: the Q1S line is stale since r3 (GPB-R1-04).
    ("- Q1S는 주입으로 바꿨다(§2). 실제 세션 데이터 손상 형은 확인하지 않았다.\n",
     "- Q1S는 r3에서 실제 손상 형(FINALIZED 세션의 `chunks.descriptor` = `{`)으로 바꿨다(§2).\n", 1),
    # (b) section 3: X5's injection point for R4 is the call site since r3b.
    ('  - X5 Content 전용 오류(R4·R6 주입 지점의 `ContentStore` 읽기에서 `ValidationError("CONTENT_REVISION_INTEGRITY")`)\n',
     '  - X5 Content 전용 오류 `ValidationError("CONTENT_REVISION_INTEGRITY")`. R4는 호출 지점'
     "(`ai_bridge.selection` wrapper, r3b)에서 낸다. R6은 X1 대응 행(`ai_bridge.tick`)이다\n", 1),
    # (optional) section 5: the four R4 rows' open details expectation, settled by U1.
    (OLD_R4, NEW_R4, 4),
]
text = src
for old, new, count in E:
    assert text.count(old) == count, (old[:50], text.count(old))
    text = text.replace(old, new)
out = text.encode("utf-8")
R3C = HERE / "r3c"
(R3C / "candidate/docs/testing").mkdir(parents=True, exist_ok=True)
(R3C / "case-space.md").write_bytes(out)
(R3C / "candidate/docs/testing/gs-p01b-safe-reads-cases.md").write_bytes(out)
print(len(out), hashlib.sha256(out).hexdigest())
