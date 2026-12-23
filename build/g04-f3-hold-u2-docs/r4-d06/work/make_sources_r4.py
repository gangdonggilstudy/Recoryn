"""Build r4 sources.md: reuse the r3 §1 table rows verbatim except re-pinned S22/S32, append S39+."""
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
r3 = (OUT.parent / "r3-d06" / "sources.md").read_text(encoding="utf-8")
start = r3.index("| S01 |")
end = r3.index("\n\n## 2.")
rows = r3[start:end].split("\n")
assert rows[0].startswith("| S01 |") and rows[-1].startswith("| S38 |"), (rows[0][:10], rows[-1][:10])
old22 = [r for r in rows if r.startswith("| S22 |")]
old32 = [r for r in rows if r.startswith("| S32 |")]
assert len(old22) == len(old32) == 1
new22 = ("| S22 | `build/g04-f3-hold-u2-implementation/fix-r15/report.md` | "
         "`bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9` | "
         "FIX-R15 PENDING(root). **r4 re-pin(2026-12-22T14:44:20Z 정정판, AUD-R1-01 문구)**. r3 작성 시점 판 `63b7af5f…`는 `fa4c3e0`(S46). R16 뒤 다시 바뀔 수 있음 |")
new32 = ("| S32 | `build/test-g16s-audit-01/report.md` | "
         "`240390092b88fe8305d4d5ed1ae8b3bc21d8cb5724e95cd4d9b5e230235b515d` | "
         "의존 단위 보고, 첫 줄 REVIEW_READY r2. **r4 re-pin(14:44:28Z 정정판)**. r3 작성 시점 판 `cfaf44a9…`는 `fa4c3e0`(S46) |")
rows = [new22 if r.startswith("| S22 |") else new32 if r.startswith("| S32 |") else r for r in rows]
tail = (HERE / "sources_r4_tail.md").read_text(encoding="utf-8").rstrip("\n").split("\n")
head = (HERE / "sources_r4_head.md").read_text(encoding="utf-8")
body = (HERE / "sources_r4_body.md").read_text(encoding="utf-8")
table_head = "| ID | 경로 | raw SHA256 | 비고 |\n| --- | --- | --- | --- |\n"
text = head + table_head + "\n".join(rows + tail) + "\n\n" + body
(OUT / "sources.md").write_bytes(text.encode("utf-8"))
print("rows", len(rows) + len(tail), "S22/S32 re-pinned")
