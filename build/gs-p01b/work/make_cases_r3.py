"""GS-P01b r3 case document: r2 generator (make_cases.py) logic + r3 head/tail, the Q10 row,
Q1S real damage, and the mutant column split into contract notation / measured."""
import hashlib
import json
import pathlib
import re

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01b")
R3 = HERE / "r3"
src = (HERE / "work/make_cases.py").read_text(encoding="utf-8")
# Reuse the r2 row selection and overrides (everything before the table is built).
prefix = src[: src.index("def cell(x):")]
ns: dict = {}
exec(prefix, ns)
rows, OV, ov = ns["rows"], ns["OV"], ns["ov"]
assert len(rows) == 93
ov("GSP01B-Q1S-", setup=(
    "D=E 변형. 실제 녹음·정지로 FINALIZED가 된 세션 A를 정상 표시 → SQLite에서 A의 `chunks.descriptor` 행을 "
    "`{`로 손상(r3, GPB-R1-04; `chunks`가 `ValidationError('Invalid JSON')`, inventory 표시 0, "
    "영수증 READY 유지)"))
Q10 = {
    "id": "GSP01B-Q10-superseded-same-selection-failure", "family": "T2", "D": "N",
    "setup": "D=N, 세션 A 정상 표시·감사 settle 뒤(`_history_needs_refresh is False`). A의 첫 worker 선택 읽기를 Hold로 보류하고, 그 읽기의 `chunks`(호출자 `_read_selection`, 세션 A, worker)에 X4를 1회 주입한다",
    "action": "같은 선택 재렌더 `_session_selected()` 1회(읽기 1, 보류) → 다시 1회(읽기 2, 최신, 읽기 1 뒤에 대기) → 보류 해제(읽기 1 실패, 읽기 2 성공) → settle",
    "expect": ["최종 details가 `세션: A\\n녹음 상태: CREATED\\n`로 시작", "AI 패널 활성, panel.session_id == A, A 내용 유지",
               "details 기록에 SAFE 0, WAIT 0(밀려난 실패는 적용되지 않음)", "A 읽기 순서 [A, A], 주입 지점 도달 1회 이상",
               "C-R1 GUI 직접 선택 읽기 0", "excepthook 0"],
    "base_expected": "FAIL-S", "mutants_required": ["M22"],
}
rows.append(Q10)
R4_OLD = re.compile(r"B의 content\.load 경로\(store _live → get_session 등\)에 (X\d) 1회 주입")
R4_NEW = (r"main.py 호출 지점 `window.ai_bridge.selection`을 감싸 호출자 `_session_selected`·세션 B일 때 "
          r"원 함수 호출 전에 \1 1회(r3b, `build/g-p12c/decisions-r2.json` P8: content.load 내부와 무관)")
measured: dict[str, set[str]] = {}
r2_runs = json.loads((HERE / "runs/mutation2-summary.json").read_text(encoding="utf-8"))
r3_runs = json.loads((HERE / "r3/work/measured-r3.json").read_text(encoding="utf-8"))
for mutant, info in {**r2_runs, **r3_runs}.items():  # an r3 run replaces that mutant's r2 run
    for cid in info["failed"]:
        measured.setdefault(cid, set()).add(mutant)
r3_mutants = set(r3_runs)


def cell(x):
    if isinstance(x, list):
        x = "; ".join(str(i) for i in x)
    return str(x).replace("|", "\\|").replace("\n", " ")


ORDER = ["MC-1", "MC-2", "M3", "M4", "M5", "M8", "M10", "M11", "M15",
         "M17", "M18", "M19", "M20", "M21", "M22", "M23", "M24"]
lines = ["## 5. 사례 표(94행, 유일 ID)", "",
         "열 설명: D 녹음 상태, 주입·준비, 조작, 손 기대, BASE 예상, 변이(계약 표기 / 실측). 계약 표기는 r4 b.4의 검출 행 표이고, 실측은 그 행을 실패시킨 변이다. 필수 9와 M22는 r3 재실행(`r3/work/measured-r3.json`), 선택 M17~M21·M23·M24는 r2 실행(`runs/mutation2-summary.json`) 값이다. 출처별 원문 행은 `research/rows.json`의 `expect_src`·`base_basis`다.", "",
         "| ID | D | 주입·준비 | 조작 | 손 기대 | BASE 예상 | 변이: 계약 표기 / 실측 |", "|---|---|---|---|---|---|---|"]
base_count: dict[str, int] = {}
for r in rows:
    o = OV.get(r["id"], {})
    expect = o.get("expect", r["expect"])
    if "expect_add" in o:
        expect = list(expect) + o["expect_add"]
    base = o.get("base", r["base_expected"])
    base_count[base] = base_count.get(base, 0) + 1
    contract = ", ".join(o.get("mutants", r["mutants_required"])) or "—"
    setup = o.get("setup", r["setup"])
    if r["id"].startswith("GSP01B-T1-R4-"):
        setup, n = R4_OLD.subn(R4_NEW, setup)
        assert n == 1, (r["id"], setup)
    d = "E(변형: 선택 대상 = 끝난 녹음 세션 자신, r3)" if r["id"] == "GSP01B-Q1S-same-selection-failure" else r["D"]
    seen = [m for m in ORDER if m in measured.get(r["id"], set())]
    lines.append("| " + " | ".join(cell(v) for v in (
        r["id"], d, setup, o.get("action", r["action"]), expect, base,
        f"{contract} / {', '.join(seen) or '—'}")) + " |")
lines += ["", "- **BASE 예상 집계:** " + ", ".join(f"{k} {v}" for k, v in sorted(base_count.items())) + "."]
head = (R3 / "work/case-space-head.md").read_text(encoding="utf-8").rstrip("\n")
tail = (R3 / "work/case-space-tail.md").read_text(encoding="utf-8")
out = head + "\n\n" + "\n".join(lines) + "\n\n" + tail
(R3 / "case-space.md").write_bytes(out.encode("utf-8"))
print(len(out.encode()), hashlib.sha256(out.encode()).hexdigest()[:16], base_count, len(rows), "r3 measured:", sorted(r3_mutants))
