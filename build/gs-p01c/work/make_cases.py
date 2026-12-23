"""Assemble docs/testing/gs-p01c-warning-slot-cases.md = head + generated row table + tail.
Rows come from research/rows.json (120 IDs, sourced) with the author decisions of
section 2 overriding the undecided expectations (U1-U10)."""
import json, pathlib, hashlib
HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01c")
rows = json.loads((HERE / "research/rows.json").read_text(encoding="utf-8"))
assert len(rows) == 70 and len({r["id"] for r in rows}) == 70
OV = {}
def cell(x):
    if isinstance(x, list): x = "; ".join(str(i) for i in x)
    return str(x).replace("|", "\|").replace("\n", " ")
lines = ["## 5. 사례 표(70행, 유일 ID)", "",
 "열 설명: 준비, 조작·주입, 관측 시점, 손 기대, BASE 예상(BASE에는 결과 영역 위젯이 없어 70행 모두 FAIL이 예상), 필수 변이. 출처별 원문 행은 `research/rows.json`의 `expect_src`·`base_basis`다.", "",
 "| ID | 준비 | 조작·주입 | 관측 | 손 기대 | BASE 예상 | 필수 변이 |", "|---|---|---|---|---|---|---|"]
base_count = {}
for r in rows:
    o = OV.get(r["id"], {})
    expect = o.get("expect", r["expect"])
    if "expect_add" in o: expect = list(expect) + o["expect_add"]
    setup = o.get("setup", r["setup"])
    base = o.get("base", r["base_expected"])
    base_count[base] = base_count.get(base, 0) + 1
    lines.append("| " + " | ".join(cell(v) for v in (r["id"], setup, str(r["action"]) + (" / 주입: " + str(r["injection"]) if r.get("injection") else ""), r.get("observe", ""), expect, str(base) + " — " + str(r.get("base_reason", ""))[:160], ", ".join(r["mutants_required"]) or "—")) + " |")
lines += ["", "- **BASE 예상 집계:** " + ", ".join(f"{k} {v}" for k, v in sorted(base_count.items())) + ". 실행 결과는 §8에 적는다."]
head = (HERE / "work/case-space-head.md").read_text(encoding="utf-8").rstrip("\n")
tail = (HERE / "work/case-space-tail.md").read_text(encoding="utf-8")
out = head + "\n\n" + "\n".join(lines) + "\n\n" + tail
p = HERE / "case-space.md"; p.write_bytes(out.encode("utf-8"))
print(len(out.encode()), hashlib.sha256(out.encode()).hexdigest()[:16], base_count, "overrides", len(OV))
