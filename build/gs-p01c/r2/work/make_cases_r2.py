"""GS-P01c r2 case document (decisions-r1 GSC-R1-01..06). Same assembly as work/make_cases.py
(head + generated row table + tail), from r2 copies of head/tail and row overrides.
Section 8 gets the r2 results only from work/results_r2.md (written after the runs)."""
import hashlib
import json
import pathlib

HERE = pathlib.Path("D:/project/Recoryn/build/gs-p01c")
R2 = HERE / "r2"
rows = json.loads((HERE / "research/rows.json").read_text(encoding="utf-8"))
assert len(rows) == 70 and len({r["id"] for r in rows}) == 70
results = (R2 / "work/results_r2.md").read_text(encoding="utf-8")  # must exist: real runs only


def edit(text: str, pairs: list[tuple[str, str]], name: str) -> str:
    for old, new in pairs:
        assert text.count(old) == 1, (name, old[:60], text.count(old))
        text = text.replace(old, new)
    return text


STACK = ("공개 사슬 main `8e4e533`(X1·GS-P01b 공개) → G-P12c `dbff6b4` → GS-P03b `7a849e2` → "
         "G11b `8a11ecf` → G-P13b d `7da7e67` → c-i `1ee58fa` → c-e `49f257c` → c-f `5350283` → "
         "a `22b0eb5`")
head = (HERE / "work/case-space-head.md").read_text(encoding="utf-8")
head = edit(head, [
    ("- **상태:** 작성자 경우의 수(코드보다 먼저). 비작성자 검토 전이다.\n",
     "- **상태:** 작성자 경우의 수 r2. r1은 코드보다 먼저 썼다(`6ec9780b…`). r2는 pA 비작성자 검토 R1"
     "(`build/gs-p01c/review-pa-r1/report.md` `665c7eda…`, ACCEPTABLE S3 6)과 판정 `decisions-r1.json`"
     "(`574c1c4c…`)을 반영했다. 시험·문서만 바뀌었고 main.py는 r1과 같다.\n"),
    ("- **BASE:** `2b8275a`(OBS1 r2 공개 후보) archive 위에 X1-TICK-FIX 후보 3파일과 GS-P01b 후보 4파일을 얹은 tree다. main.py는 `89feac97…`이고 행 번호는 이 기준이다. 대응은 `build/gs-p01c/research/code-map.md`에 있다. GS-P01b가 검토에서 바뀌면 다시 맞춘다.\n",
     f"- **BASE(r2, GSC-R1-03):** {STACK}. GS-P01c의 BASE main.py는 GS-P01b의 `89feac97…`이며, 이 사슬의 8e4e533부터 22b0eb5까지 bytes가 같다. 그래서 행 번호(`build/gs-p01c/research/code-map.md`)는 그대로 유효하다. r1은 2b8275a + X1 후보 + GS-P01b 후보 tree에서 썼다.\n"),
    ("| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 다시 쓰임)은 바꾸지 않는다. 시험은 완료 직후와 다음 `_tick()` 뒤를 모두 관측한다 | 없음 |",
     "| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 다시 쓰임)은 바꾸지 않는다. 시험은 settle 뒤 첫 관측과 다음 `_tick()` 뒤를 모두 본다 | 없음 |"),
    ("## 2. 작성자 결정(원 문서 미정 U1~U22, `research/rows.md` §6)\n",
     "## 2. 작성자 결정(원 문서 미정 U1~U23, `research/rows.md` §6)\n"),
    ("| U16 STARTED 판별 |",
     "| U15 단일 helper 전제 | 성립한다. 결과 경로(operation 실패, DEVICES, REFUSAL, RECOVERED, FINALIZED, EXPORTED, 삭제·재시도 결과)는 모두 `_announce` 하나를 지난다. STARTED만 GD-11a (b)의 I2 예외로 직접 쓴다. pA 검토 R1 §1도 같은 결론이다. 그래서 S1·G05 × {A2, A3}의 제외(§3.1)가 유효하다 |\n"
     "| U16 STARTED 판별 |"),
    ("| U20 K1 재조회 뒤 deletion_status |",
     "| U19 STARTED-A1 tick 뒤 | 일회성 fixture alert라 tick 뒤에도 결과 영역과 warning이 STARTED다. 시험이 두 관측 모두 단언한다(원 문서의 [추론]을 확정) |\n"
     "| U20 K1 재조회 뒤 deletion_status |"),
    ("| U22 실제 timer |",
     "| U21 직접 요구 범위 | c의 직접 요구는 **36**이다(§3.2). EXPORTED는 health schema 2 없이 구성되므로 직접 요구가 아니고(−2), LT-03은 재삭제 DONE이라 직접 요구다(+1) |\n"
     "| U22 실제 timer |"),
    ("## 3. 인자와 분모\n",
     "| U23 LT-01 release 뒤 | release 뒤 held 성공이 끝나면 LT-B 비움으로 결과 영역이 `\"\"`가 된다. 시험이 단언한다(원 문서의 [추론]을 확정) |\n\n"
     "## 3. 인자와 분모\n"),
    ("  - 예외 행은 LT-07·LT-08이다. 절전 사건 전에는 READY를 단언한다.\n",
     "  - 예외 행은 LT-07·LT-08이다. 절전 사건 전에는 READY를 단언한다. 사건 뒤(GSC-R1-02)는 다음과 같다.\n"
     "    - LT-07: suspend 뒤 영수증이 `{\"status\": \"UNAVAILABLE\", \"code\": \"DELETION_HISTORY_UNAVAILABLE\"}`이고 `history_status`가 `삭제 이력 확인 보류 · 절전 알림`이다. tick 뒤에도 같다(HISTORY_UNAVAILABLE 계열).\n"
     "    - LT-08: resume은 이력을 다시 감사한다(main.py `_power_event`의 `_request_history(force=True)`). settle 뒤 영수증은 READY다.\n"),
    ("## 4. 공통 oracle\n",
     "### 3.1 계약에서 옮긴 정의(`r4/cases.md`, GSC-R1-05)\n\n"
     "- **O1 분모 산식**(`r4/cases.md:254`): K4×A4×F4 16 + K1×A4×{F1, F3, F4} 12 + K1×{A0, A1}×F2 2(eval F5) + K3×{A0, A1, A2}×F2 3 + K2×{A0, A1}×F2 2 = **35**.\n"
     "- **case ID 형식**(`r4/cases.md:305-310`). 접두는 `GSP01C-`이고 행 번호는 ID에 넣지 않는다.\n\n"
     "  | 가족 | 형식 | 축 값 | 개수 |\n  | --- | --- | --- | ---: |\n"
     "  | O1 | `GSP01C-O1-{K}-{A}-{F}` | K4×{A0..A3}×{F1..F4} 16, K1×{A0..A3}×{F1,F3,F4} 12, K1×{A0,A1}×F2 2, K3×{A0,A1,A2}×F2 3, K2×{A0,A1}×F2 2 | 35 |\n"
     "  | LT | `GSP01C-LT-{nn}-{slug}` | nn 01~08, slug는 번호마다 하나 | 8 |\n"
     "  | G05 | ① `GSP01C-G05-{A}-{res}` ② `GSP01C-G05-{A}-RT-{rt}` | A {A0, A1}, res {DONE, PENDING-ROW, PENDING-NOROW, NOTFOUND}, rt {DONE, FAIL} | 8 + 4 = 12 |\n"
     "  | S1 | `GSP01C-S1-{path}-{A}` | path {DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED} × A {A0, A1}, 그리고 `GSP01C-S1-STARTED-A2` | 15 |\n\n"
     "- **제외와 사유**(`r4/cases.md:270-278`):\n"
     "  - S1·G05 × {A2, A3}(STARTED 제외): 결과 쓰기가 단일 helper(`_announce`)이므로 O1 K4×{A2, A3}이 같은 함수를 덮는다. 구현이 경로별 인라인이면 이 제외는 무효다(U15에서 성립 확인).\n"
     "  - STARTED는 이 제외에 들지 않는다(R3PB-01). GD-11a (b)대로 helper를 거치지 않고 직접 쓰기 때문이다. STARTED × A2는 1행으로 두고, STARTED × A3(stale alert)은 A0과 같은 동치류라 제외한다.\n"
     "  - K2×A2: 구성이 무겁고 종료 뒤 tick이 return한다.\n"
     "  - FINALIZED 3변형 중 대표 외, REFUSAL code 6종 중 대표 외: 표시 규칙이 변형·code와 독립이다.\n"
     "  - 파괴된 창 × 결과 영역: QTIMER 회귀 QT-S3-03/04/07/08로 대응한다.\n"
     "  - 선택 행(정확 일치 경계 교차형·args 2개, 자연 F3): 분모 밖 선택이다.\n"
     "- **기존 시험 대응(회귀)**(`r4/cases.md:286-291`):\n"
     "  - G05-FIX1-0006~0008, G05-FIX2-0000~0003(FIX2-0000은 G05-A0-NOTFOUND의 warning 문구와 같은 사실)\n"
     "  - `test_desktop_ui.py:57-71`\n"
     "  - `test_desktop_independent.py:500-531`·`:662-695`\n"
     "  - `test_recovery_ui.py` G04-U2·U5·U7\n"
     "  - QT-S3-01~08\n\n"
     "### 3.2 영수증 집계(계약 §2.1 재고정, GSC-R1-04)\n\n"
     "| 단위 | 창 사용 | 영수증 필요(예외 제외) | 그중 행 동작이 직접 요구 | 예외 | 창 없음 |\n| --- | ---: | ---: | ---: | ---: | ---: |\n"
     "| c | 70 | 68 | **36**(O1-K1 14, LT-03 1, LT-06 1, G05 12, S1 8 = REFUSAL·REFUSAL-SYNC·RECOVERED·FINALIZED × A0·A1) | 2(LT-07·LT-08) | 0 |\n\n"
     "- 계약 표(37)에서 바뀐 것은 둘이다. EXPORTED 2행은 health schema 2 없이 구성되므로 직접 요구에서 빠진다(−2). LT-03은 재삭제 DONE이라 직접 요구에 든다(+1). 범위 35~38 안이다(U21).\n\n"
     "## 4. 공통 oracle\n"),
    ("- **관측 시점:** 완료 직후(이벤트 루프 전)와 다음 `_tick()` 뒤를 모두 본다(C-O9).\n",
     "- **관측 시점(GSC-R1-06):** settle 뒤 첫 관측과, `timer.stop()` 뒤 시험이 직접 부른 다음 `_tick()` 뒤를 모두 본다(C-O9). 동기 거부 행은 거부 직후를 본다. 실제 timer 행(U22)은 창의 실패 slot 바로 뒤와 실제 tick 뒤를 본다.\n"),
], "head")

tail = (HERE / "work/case-space-tail.md").read_text(encoding="utf-8")
tail = edit(tail, [
    ("## 8. 실행 결과(작성자 실행, `build/gs-p01c/runs/`)\n",
     "## 8. 실행 결과\n\n" + results.rstrip("\n") + "\n\n### r1(2b8275a + X1·GS-P01b 후보 tree, `build/gs-p01c/runs/`)\n"),
    ("- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 작성자가 실행하지 않았다. root에 요청한다. 결과 영역이 새 QLabel(접근성 이름 `작업 결과`)이라 a11y 기준 시험의 대상이다.",
     "- **HEAVY(r1 당시):** `tests/ui/test_basis_a11y_ui.py`(1254)는 r1 작성 때 실행하지 않았다. 그 뒤 root 승인으로 G-P12c r2b 위 tree에서 LF·CRLF 각 1254/1254 통과했다(§8 r2 결과의 재적층 줄)."),
], "tail")

OBS_STD = "① 완료 직후(settle 뒤 첫 관측)"
REAL_TIMER = ("① 창의 실패 slot 바로 뒤(task `failed` 신호에 더 연결한 관측 slot, 실제 250 ms timer, U22) "
              "② 실제 tick이 `captured` sentinel을 다시 쓴 뒤")
K1_OLD = ("deletion_status == PEND_ROW([추론] 재조회 뒤 `_show_pending_deletions`; attempt 미기록이면 "
          "row reason MEDIA_REMOVAL_FAILED, U20)")
K1_NEW = ("deletion_status에 `삭제 대기 {저장 대기 수}건`(= 1건)과 `재시도 필요`가 있다. 문구 전체는 단언하지 "
          "않는다(U20, GSC-R1-01). 실측 문구 계열은 G05의 RETRY_REQUIRED 사유(`… · 원본 제거 보류 · 재시도 필요 · "
          "이전 제거 실패 사유는 보존되지 않음. …`)다. 실패 경로는 이번 시도의 사유를 `_pending_attempts`에 "
          "남기지 않는다(G05 설계)")
OV: dict[str, dict] = {}
for r in rows:
    if K1_OLD in r["expect"]:
        OV.setdefault(r["id"], {})["expect"] = [K1_NEW if e == K1_OLD else e for e in r["expect"]]
assert len(OV) == 12, len(OV)
OV["GSP01C-LT-07-power-chain"] = {"expect_add": [
    "사건 뒤(GSC-R1-02): suspend 직후와 tick 뒤 영수증 == `{\"status\": \"UNAVAILABLE\", \"code\": "
    "\"DELETION_HISTORY_UNAVAILABLE\"}`, `history_status` == `삭제 이력 확인 보류 · 절전 알림`"]}
OV["GSP01C-LT-08-out-of-scope-untouched"] = {"expect_add": [
    "사건 뒤(GSC-R1-02): resume 뒤 settle(재감사) 뒤 영수증 == READY"]}
for rid, old, new in [
    ("GSP01C-LT-01-fail-then-next-op-running",
     "[추론] release 뒤 held 성공 완료 시 LT-B 비움으로 결과 영역 \"\"",
     "release 뒤 held 성공 완료 시 LT-B 비움으로 결과 영역 \"\"(U23, 시험 단언)"),
    ("GSP01C-S1-STARTED-A1",
     "[추론] `_alert_text`는 남지만 warning ≠ alert라 이후 `_announce`는 warning에 쓴다(r4/cases.md:264); "
     "일회성 fixture라 tick 뒤에도 STARTED",
     "`_alert_text`는 남지만 warning ≠ alert라 이후 `_announce`는 warning에 쓴다(r4/cases.md:264); "
     "일회성 fixture라 tick 뒤에도 STARTED(U19, 시험이 두 관측 모두 단언)"),
]:
    row = next(r for r in rows if r["id"] == rid)
    assert old in row["expect"], rid
    OV.setdefault(rid, {})["expect"] = [new if e == old else e for e in row["expect"]]


def cell(x):
    if isinstance(x, list):
        x = "; ".join(str(i) for i in x)
    return str(x).replace("|", "\\|").replace("\n", " ")


def observe(r: dict) -> str:
    text = r.get("observe", "")
    if r["id"] == "GSP01C-O1-K4-A2-F2":
        return REAL_TIMER
    text = text.replace(OBS_STD, "① settle 뒤 첫 관측")
    return text.replace("완료 직후(settle 뒤 첫 관측)", "완료 뒤, settle 뒤 첫 관측")


lines = ["## 5. 사례 표(70행, 유일 ID)", "",
         "열 설명: 준비, 조작·주입, 관측 시점, 손 기대, BASE 예상(BASE에는 결과 영역 위젯이 없어 70행 모두 FAIL이 예상), 필수 변이. 출처별 원문 행은 `research/rows.json`의 `expect_src`·`base_basis`다. r2 덮어쓰기(K1 12행, LT-01·07·08, STARTED-A1, 관측 문구)는 `r2/work/make_cases_r2.py`에 있다.", "",
         "| ID | 준비 | 조작·주입 | 관측 | 손 기대 | BASE 예상 | 필수 변이 |", "|---|---|---|---|---|---|---|"]
base_count: dict[str, int] = {}
for r in rows:
    o = OV.get(r["id"], {})
    expect = o.get("expect", r["expect"])
    if "expect_add" in o:
        expect = list(expect) + o["expect_add"]
    # GSC-R1-06: one name for the first observation everywhere.
    expect = [e.replace("(완료 직후 그대로,", "(settle 뒤 첫 관측에서 그대로,") for e in expect]
    base = r["base_expected"]
    base_count[base] = base_count.get(base, 0) + 1
    action = str(r["action"]) + (" / 주입: " + str(r["injection"]) if r.get("injection") else "")
    lines.append("| " + " | ".join(cell(v) for v in (
        r["id"], r["setup"], action, observe(r), expect,
        str(base) + " — " + str(r.get("base_reason", ""))[:160],
        ", ".join(r["mutants_required"]) or "—")) + " |")
lines += ["", "- **BASE 예상 집계:** " + ", ".join(f"{k} {v}" for k, v in sorted(base_count.items())) + ". 실행 결과는 §8에 적는다."]
out = head.rstrip("\n") + "\n\n" + "\n".join(lines) + "\n\n" + tail
assert "완료 직후" not in out, out.count("완료 직후")
data = out.encode("utf-8")
(R2 / "case-space.md").write_bytes(data)
(R2 / "candidate/docs/testing").mkdir(parents=True, exist_ok=True)
(R2 / "candidate/docs/testing/gs-p01c-warning-slot-cases.md").write_bytes(data)
print(len(data), hashlib.sha256(data).hexdigest(), base_count, "overrides", len(OV))
