"""Assemble docs/testing/gs-p01b-safe-reads-cases.md = head + generated row table + tail.
Rows come from research/rows.json (120 IDs, sourced) with the author decisions of
section 2 overriding the undecided expectations (U1-U10)."""
import json, pathlib, hashlib
HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01b")
rows = json.loads((HERE / "research/rows.json").read_text(encoding="utf-8"))
assert len(rows) == 120 and len({r["id"] for r in rows}) == 120  # research/rows.json (r4)
# r2 (root r31): the C-R4 rows moved to the X1-TICK-FIX correspondence table (section 3.1).
MOVED = [r["id"] for r in rows if r["id"].startswith(("GSP01B-T1-R6-", "GSP01B-T1-R7-"))]
assert len(MOVED) == 27, len(MOVED)
rows = [r for r in rows if r["id"] not in MOVED]
assert len(rows) == 93
OV = {}
def ov(prefix, **kw):
    hit = [r for r in rows if r["id"].startswith(prefix)]
    assert hit, prefix
    for r in hit:
        OV.setdefault(r["id"], {}).update(kw)
ov("GSP01B-T1-R9-", expect=[
    "slot 밖 예외 0", "주입 지점(pause_resume의 GUI get_session) 호출 1",
    "메모리 판단으로 진행: D=A → 일시정지 완료(control_mode PAUSED), D=P → 재개 완료(control_mode ACTIVE)",
    "새 안내 문구 없음(U3)", "busy False", "컨트롤 LIVE_OR_UNKNOWN"])
ov("GSP01B-T1-R10-", expect=[
    "slot 밖 예외 0", "details = 복구(또는 확정) 결과 문구(결과 문구는 그대로 씀)",
    "warning = 기존 결과 문구", "_review_details is None(읽기 실패라 고정 안 함, U3)",
    "busy False, operation success의 나머지 수행"])
ov("GSP01B-T1-R4-", expect_add=["이 세대의 비동기 선택 읽기 제출 0(U1)"])
ov("GSP01B-Q1S-", setup="D=N. A 정상 표시 → 같은 선택을 다시 읽는 worker chunks에 X4 ValidationError 1회 주입(U9: r3의 '세션 데이터 손상'을 주입으로 바꿈, root 확인)",
   expect=["대기 문구 없이 details == SAFE", "\"녹음 상태:\" 없음", "AI 패널 비활성 + 내용 유지(GD-25 같은 선택)", "excepthook 0"])
ov("GSP01B-Q4S-", expect=["B 해제·적용 뒤 details == C 선택 직후 관측값(U5)", "AI 패널 비활성 유지", "B 결과 적용 0", "excepthook 0"])
ov("GSP01B-Q4-resB-resC-late-fail", setup="D=N. A·B·C 정상. B의 worker get_session에 X1 1회 주입(U8). 감사·settle 끝, _history_needs_refresh False")
ov("GSP01B-Q4S-directory-only-late-fail", setup="D=N. A·B 정상, C는 DIRECTORY_ONLY. B의 worker get_session에 X1 1회 주입(U8). 감사·settle 끝")
ov("GSP01B-Q7-", expect=["실제 잔여 중 요청 진행 + 새 요청 추가 → settle 뒤 로딩 고착 0, 합친 최신 요청 실행(U6)", "excepthook 0"])
ov("GSP01B-Q2-", expect_add=["_tick() 3회 동안 details == SAFE 유지(U7)"])
# r2: L11/L13 redefined on busy ticks (root GD-26 makes a failed chunks read 'unknown').
ov("GSP01B-L11", setup="L05·L06과 같은 준비(봉인 0.03 + 현재 epoch 0.02). busy 동안 480 frame 추가 수락",
   action="busy tick", mutants=["M11"],
   expect=["captured == `수락된 오디오 (저장 확정과 별개): mic 0.06초`(캐시 0.03 + 메모리 0.03)",
           "M19(busy 때 previous 0)면 0.03, M11이면 다른 값"])
ov("GSP01B-L13", setup="정지 뒤 새 녹음(새 key), 이전 녹음의 캐시가 남은 상태. busy 동안 480 수락",
   action="busy tick",
   expect=["captured == `수락된 오디오 (저장 확정과 별개): mic 0.01초`", "M17(key 비교 제거)이면 0.04"],
   base="PASS")
for prefix in ("GSP01B-T1-R2-", "GSP01B-T1-R3-", "GSP01B-T1-R5-", "GSP01B-T1-R4-", "GSP01B-Q1-", "GSP01B-Q2-"):
    for r in rows:
        if r["id"].startswith(prefix):
            o = OV.setdefault(r["id"], {})
            o["expect_add"] = list(o.get("expect_add", [])) + ["P-b 초기화 행이면 요약 후보 콤보 비움(r2)"]
def cell(x):
    if isinstance(x, list): x = "; ".join(str(i) for i in x)
    return str(x).replace("|", "\|").replace("\n", " ")
lines = ["## 5. 사례 표(93행, 유일 ID)", "",
 "열 설명: D 녹음 상태, 주입·준비, 조작, 손 기대, BASE 예상(FAIL-D 결함 판별 / FAIL-S BASE에 보류 지점이 없어 행 구성 불가 / PASS 회귀 방지 / COND 조건부), 필수 변이. 출처별 원문 행은 `research/rows.json`의 `expect_src`·`base_basis`다.", "",
 "| ID | D | 주입·준비 | 조작 | 손 기대 | BASE 예상 | 필수 변이 |", "|---|---|---|---|---|---|---|"]
base_count = {}
for r in rows:
    o = OV.get(r["id"], {})
    expect = o.get("expect", r["expect"])
    if "expect_add" in o: expect = list(expect) + o["expect_add"]
    setup = o.get("setup", r["setup"])
    base = o.get("base", r["base_expected"])
    base_count[base] = base_count.get(base, 0) + 1
    lines.append("| " + " | ".join(cell(v) for v in (r["id"], r["D"], setup, o.get("action", r["action"]), expect, base, ", ".join(o.get("mutants", r["mutants_required"])) or "—")) + " |")
lines += ["", "- **BASE 예상 집계:** " + ", ".join(f"{k} {v}" for k, v in sorted(base_count.items())) + ". 실행 결과는 §8에 적는다."]
head = (HERE / "work/case-space-head.md").read_text(encoding="utf-8").rstrip("\n")
tail = (HERE / "work/case-space-tail.md").read_text(encoding="utf-8")
out = head + "\n\n" + "\n".join(lines) + "\n\n" + tail
p = HERE / "case-space.md"; p.write_bytes(out.encode("utf-8"))
print(len(out.encode()), hashlib.sha256(out.encode()).hexdigest()[:16], base_count, "overrides", len(OV))
