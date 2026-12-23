FACTCHECK_R4: MISMATCH 1 / NOT_FOUND 1 / OVERSTATED 3 / INCONSISTENT 8 / MATCH 21

# GS-P01 계약 r4 사실 대조

- 대조자: rcy-claude-p9 세션의 하위 에이전트다. 문서 사실만 대조했고 비작성자 검토를 대신하지 않는다.
- 대상(raw sha256):
  - `r4/contract.md` `2162becd…`
  - `r4/cases.md` `c52187c7…`
  - `r4/response.md` `2946470e…`
- 입력 hash 확인(모두 일치):
  - pB `r3-review-pb/report.md` `6742f4d5…`
  - OBS1-FIX r2: `response.md` `c0aed7bc…`, `case-space.md` `438d02d5…`(후보 `docs/testing/gs-p01-obs1-cases.md`와 같은 bytes), `runs/mutation-summary.json` `149a7f6c…`, 후보 `main.py` `91d9ee8f…`
  - 조사: `obs1-r2-map.md` `7e478447…`, `mutant-defs.md` `2e428b72…`
- 방법:
  - Read·Grep과 `git show`로 원문을 읽었다.
  - `python -I -c`로 JSON·텍스트를 대조했다. 제품 import·시험 실행·파일 쓰기는 0이다. 이 파일만 썼다.
  - 조립 확인: `assemble_r4.py`의 조립 논리를 메모리 안에서만 재현했다(파일 쓰기 없음). r3 조각에 `edits-r4.json` 35항목을 적용한 결과를 r4 조각과 비교했다.

## 1. 문제 항목

| # | 위치 | 문장 일부 | 판정 | 근거 | 제안 |
| --- | --- | --- | --- | --- | --- |
| P1 | cases.md:334(c.4 MO-2 행) | "`GSP01C-O1-*`(35) + `GSP01C-G05-*`(12) + `GSP01C-S1-*`(14) = 61" | **MISMATCH** | ① `case-ids-r4.json`에서 `GSP01C-S1-*`는 15개이고 합은 62다(c.4:310 "S1 15"와 어긋남).<br>② 이 MO-2는 H1 위치(`_announce` 안)의 변이다. 그런데 STARTED는 GD-11a (b)에 따라 helper를 거치지 않고 직접 쓴다(contract.md:301, cases.md:272). 그래서 `S1-STARTED-{A0,A1,A2}` 3행은 이 변이로 검출되지 않는다 [추론].<br>③ G05 12에는 RT 4행이 무조건 들어 있다. MG10(cases.md:340)은 RT 행을 GD-10a 판정 뒤로 미뤘다.<br>값은 `mutant-defs.md:100`(r3 기준)을 그대로 옮긴 것이다 | 검출 행을 `O1-*` 35 + `G05-A{0,1}-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND}` 8 + STARTED를 뺀 S1 12 = 55로 고친다. 이때 RT 4행은 GD-10a "포함"일 때만 더하고, STARTED 3행이 빠지는 이유(직접 쓰기)를 적는다. 아니면 "r3 값"이라고 밝힌다 |
| P2 | cases.md:50(§2 변이 합계 c 선택) | "MO-6, MO-9, R05x, MLT-3" | **INCONSISTENT** | c.3:295는 "MO-9는 해당 없음(c.4)"이고, c.4:343은 "선택 목록에서 뺀다", response.md:37은 "선택에서 뺐다"다. `edits-r4.json`에 §2 표 수정 항목이 없다 | §2 c 선택을 "MO-6, R05x, MLT-3"으로 고치고 "MO-9 해당 없음"을 덧붙인다 |
| P3 | cases.md:189(b.3 변이) | "M5(동기 guard 지점 R7·R8·R9의 X7로 한정. worker 안에서는 동치)" | **INCONSISTENT** | b.4:236은 R4·R6·R7·R8·R9, 9행이다(JSON 패턴 9개 일치). contract C-R6(:260)은 "모듈 상수 하나"이고, response.md:31은 "R4·R6·R7·R8·R9의 X7 9행"이다. b.3 문장은 r3 정의(6행) 그대로다 | b.3을 "M5(C-R6 모듈 상수에서 `sqlite3.Error` 제거, 동기 guard R4·R6·R7·R8·R9의 X7 9행, b.4)"로 맞춘다 |
| P4 | cases.md:20(§0) | "OBS1-FIX 대응은 … 대응표(contract 단위 b b.0)를 따르고, 대응이 덮지 않는 3부분도 그 표에 기록했다" | **INCONSISTENT** | contract.md:57과 :213-217은 r2 기준으로 R1c 1부분만 남는다고 하고 나머지 둘은 해소됐다고 한다. response.md:21도 같다 | "덮지 않는 부분(r2 기준 R1c 1곳, r3의 나머지 2곳은 해소)"으로 고친다 |
| P5 | contract.md:210(R1c 행 판정) | "`:766`·`:1214`를 지나는 행은 없다" | **OVERSTATED** | r2 후보에서 정지 성공 done(:615-623)은 `refresh_sessions`(:623)를 부르고, 이것이 `_render_sessions`(:643)를 거쳐 `_update_controls()`(:766)에 이른다. 그래서 정지가 성공하는 OB-01·OB-08(case-space.md:108·116)과, 녹음을 시작하는 행의 `started`→`refresh_sessions`가 :766을 지난다. 조사 문서 자신도 같은 흐름을 적었다(`obs1-r2-map.md:207`). 맞는 말은 "그 호출처에서 읽기 실패를 주입·단언하는 행이 없다"이다 | "`:766`·`:1214`에서 읽기 실패를 주입하거나 단언하는 행은 없다(정지 성공 흐름은 :766을 지나지만 그때 읽기는 성공한다)"로 좁힌다 |
| P6 | contract.md:230(판 표기) | "대응표의 변이 X1·X2·X4·X5·X7은 치환 문자열이 r1과 같다" | **OVERSTATED**(경미) | X1·X2·X4·X5는 old/new 문자열이 r1과 같다. X7은 다르다. r1 `work/mutants.py`의 X7은 except 줄과 `return None` 2줄이고, r2 `r2/work/mutants.py`의 X7은 `EXCEPT` 상수, 곧 except 1줄이다. 바뀌는 효과(`ValueError` 제거)는 같다 | "X1·X2·X4·X5는 치환 문자열이, X7은 치환 효과(except에서 ValueError 제거)가 r1과 같다" |
| P7 | `work/edits-r4.json` #27(unit-c.md), #32(unit-b.md) | `"new": "MO-9 N/A"`, `"new": "visible note"` | **INCONSISTENT**(기록) | 두 항목의 new는 실제 문장이 아니라 자리표시다. 최종 문장은 cases.md:295("선택: MO-6, R05x, MLT-3(…). MO-9는 해당 없음(c.4).")와 contract.md:181("- *근거(R3PB-02(r4): …)*")이다. 나머지 33항목은 r3 조각에 적용하면 r4 조각과 bytes가 같다. 이 2개 hunk만 재현되지 않는다 | 두 항목의 new를 최종 문장으로 바꿔 "r3에서 바뀐 문장" 기록이 닫히게 한다 |
| P8 | cases.md:3, cases.md:22, contract.md:17, response.md:53 | "대조 결과는 report.md에 있다", "r4의 +1행은 report.md에서 대조한다", "report.md '직접 확인한 것'", "r4 report에 다시 적었다" | **NOT_FOUND** | `build/gs-p01-contract/r4/`에 `report.md`가 없다(contract.md·cases.md·response.md·checkpoint.md·research·work만 있음) | report 작성 전이라면 작성 뒤 해소된다. 아니면 참조를 r3 report 또는 실제 위치로 고친다 |
| P9 | contract.md:98(§2.1) | "독립 재계산(`r3/recount.md`)이 이 집계를 다시 셌고 모두 일치했다" | **OVERSTATED**(경미) | 표(:96)는 r4 값(c 70/68)이다. r3 recount와 pB recount는 c 69/67을 셌다(pB report:25). r4의 +1은 :104 서술로만 설명된다 | "r3 값(c 69/67) 기준으로 일치했다. r4의 +1(STARTED×A2)은 104행"으로 범위를 밝힌다 |
| P10 | contract.md:309·:311(§5 제목·도입) | "root 결정 요청(r2에서 새로 생긴 것)", "나머지(GD-08a·09a·10a·15a·24~27, GD-22a의 남은 10개)는 판정 대기다" | **INCONSISTENT**(경미) | 같은 표에 r4에서 새로 생긴 GD-22b(:325)가 있다. cases a.4:127은 GD-22b를 "판정 대기"로 적었다. 그런데 도입부의 대기 목록과 제목에는 GD-22b가 없다 | 도입부 대기 목록에 GD-22b(r4)를 더하고, 제목을 "r2·r4에서 새로 생긴 것"으로 고친다 |
| P11 | cases.md:175·:178(b.3 D=E 주의 2·3) | "C3:85의 …", "(OBS1-FIX r2 규칙, CS2:35)" | **INCONSISTENT**(경미, 추적성) | C3·CS2는 조사 문서 `obs1-r2-map.md`의 약어다(:22 C3 = `r3/contract.md`). cases.md에는 정의가 없다. 내용은 맞다. r3 contract:85는 "주입 지점이 1회 이상 호출…"(r4 contract:88)이고, r2 case-space:35는 알 수 없음 → 정지·일시정지 열림이다(LIVE_OR_UNKNOWN 정의는 :103) | "contract §2.1 5항", "`gs-p01-obs1-fix/r2/case-space.md` 35·103행"으로 풀어 쓴다 |
| P12 | contract.md:127-131(§3 선행 상태), :9-17(입력) | "r2(RV1-01~05 처리)가 배정 r15로 p8에게 갔다" | **INCONSISTENT**(경미) | b.0(:184)은 OBS1-FIX r2를 REVIEW_READY(`r2/report.md` 첫 줄)로 인용한다. 그런데 §3은 r2 배정 단계에서 멈췄다. 입력 목록에도 r2의 `case-space.md`·`response.md`·`mutation-summary.json`이 없다(b.0에만 있음) | §3에 "r2 REVIEW_READY, 비작성자 재검토 전"을 더하고, 입력 목록에 r2 근거 3개를 넣는다 |
| P13 | cases.md:244(b.4 끝) | "OBS1-FIX 대응 3은 이 표의 28에 넣지 않는다" | **INCONSISTENT**(경미, 문구) | b.4 표에는 b 필수 11개만 있다. 28은 a·b·c 합이다(§2:51) | "필수 28(이 표는 b 11)에 넣지 않는다" |

관찰(판정 수 밖):
- b.4:236 M5 정의는 동기 guard 지점을 R4·R6·R7·R8·R9로 열거했다. 하지만 C-R5(contract.md:259)의 복구·확정 done(`:895`·`:967`, T1 R10)도 같은 상수를 쓰는 동기 guard다. R10에는 X7 행이 없어서(`cases-draft.md:136`) 검출 9행은 그대로다. 열거가 빠짐없다고 읽히지 않도록 "R10은 X7 행이 없어 검출 밖"을 덧붙일 만하다.
- contract.md:233은 D=E에 대해 "다음 셋을 b.3에 적는다"고 했는데, b.3:173-181에는 5개가 있다. 셋(주입 한정, E 컨트롤 기대, C-R1 '직접')이 모두 들어 있으므로 모순은 아니다.
- MC-2 원 정의(`research/warning.md:369`)는 "STOPPING 뒤로 옮기거나 ack_pending보다 앞으로 올린다"이다. r4 고정은 "맨 앞(storage_failed 앞)"으로, 원 정의의 두 번째 변형 중 가장 앞 위치를 고른 것이다. 7행 판별은 이 위치에서만 성립한다(ack_pending 바로 앞이면 sf0 계열 3행). r4가 고른 위치를 원 정의와 대비해 한 줄 적으면 혼동이 줄어든다.

## 2. MATCH 요약

| # | 항목 | 근거 |
| --- | --- | --- |
| A1 | 분모 c 70(O1 35, LT 8, G05 12, S1 15), b 120, a 276, 전체 466 | `case-ids-r4.json` counts·totals·ids(466개, 중복 0). r3 465개를 모두 포함하고, 추가는 `GSP01C-S1-STARTED-A2` 1개, 제거는 0이다. `case_ids_r4.py`와 r3의 차이는 112·117행 2곳뿐이다 |
| A2 | r1 대비 +59(a +38, b −13, c +34), r1 407(a 238, b 133, c 36). c 세부 O1 +2·LT +8·G05 +9·S1 +15 | `cases-draft.md:29-40`(G2B 60, G05 3, O1 33, RO2T1 94, RO2T2 16, L 12) |
| A3 | 대안 L=3 872 → a 980·전체 1170, 길이 2+3 1040 → a 1148·전체 1338 | cases.md:21·:69, response.md:58, JSON alternatives 872 |
| A4 | RV-02 c 창 70 / 필요 68 / 직접 37 / 예외 2 / 창 없음 0. STARTED×A2는 전제(P) 행이다 | contract.md:96·:104, response.md:14. `r3/research/rv02-receipt.md:158`(S1 STARTED "P", started 재조회), pB report:25(r3 c 69/67/37) |
| A5 | 옛 값 69·465·67·1169·1337 잔존 없음 | 남은 465·+58은 r3 경과를 밝힌 문장뿐이다(cases.md:3·:15). contract.md:188의 "69·125행"은 r2 문서 행 인용이다. r4 c 값은 P1(MO-2 61)만 예외다 |
| A6 | STARTED 근거 코드(fb6c500) | `main.py:561` 직접 `warning.setText`, `:162`·`:1457`에서만 `_alert_text` 대입, `:1189` `_announce` guard, `:1419-1421` tick의 `_alert`, `desktop.py:124-126`(`_health.clear()`는 126). QTIMER +3(564·1192·1460)은 머리말 표와 같다 |
| A7 | c.3 STARTED×A2 기대·근거와 제외 사유 | c.3:265-274. STARTED는 helper 제외의 대상이 아니고, A3은 직접 쓰기라 A0과 같은 동치류다. 위 코드 사실과 모순되지 않는다(실행 미확인) |
| A8 | b.0 대응표 7행 전체의 행 번호·ID·판정 | r2 case-space 108~122, 165~176, 204~205, 211~218, 53, 87~94, 133. `mutation-summary.json`과도 맞는다. X7: OB-04 372, OB-05a·b 412, OB-09 545, RM-02a·b·03a·b 620. X9~X11: RM c~e 620. X4·X5: 412·545, RM 622. X1·X2: OB-06 475. X8: OB-07 493. OB-01·OB-02를 실패시키는 변이 0 |
| A9 | R1 15행 접힘 표(RM-01·RM-05·RM-02a~e, RM-03a~e, 진입 118행) | r2 case-space 87~91·118 |
| A10 | Q5·Q6 분할 근거 | r2 response:39. pA `review-pa-r1/report.md:61`(§1 (3)은 53행부터). r1 case-space:58-59의 "(Q6-STOP)"·"(Q6-CLOSE)". decisions-r2 원문 "Q5/Q6->OB-01/OB-02/OB-05". r3 contract:184(OB-01 ∈ Q5) |
| A11 | "덮지 않는 부분은 R1c만"(contract §1·b.0), 보조 변이 SURVIVED → KILLED | contract.md:57·:213-217, r2 response:30·:8-39, r2 case-space:18·:218 |
| A12 | 변이 이름 판: X3(r2 167, r1 98 "ENDED 포함"), X6(r2 170·161, r1 101), 이름 겹침(69·125·163~176) | r1 `gs-p01-obs1-fix/case-space.md` `72ce1eb3…` 98·101행 |
| A13 | R1c 호출처 대응(fb6c500 460·469·479·737·1185 ↔ r2 497·473·485·766·1214), r2 511~512 메모리 단락, `pause_resume` r2 :600 | `git show fb6c500` grep, r2 후보 grep. r1 후보도 :600이다(pA report:174) |
| A14 | b.3 D=E 주의 5개와 r2 코드 | `_recording_live` 499~517(ENDED는 호출 thread에서 1회 읽기, 실패 → None), `_update_controls` 521~527(None → 정지·일시정지 열림), `_session_selected` :784가 :801 `get_session`보다 먼저다. 내용은 [추론]으로 표시돼 있다 |
| A15 | case ID 형식 표(a.4·b.4·c.4) | 정규식 대조: 466/466이 정확히 한 형식과 맞는다. T1·O1·G05·S1·G2B·G2C의 축 값 집합은 JSON 집합과 같다. G2A는 (kind, fact, start)마다 21이다. G2S 8, T2 21, LT 8 전체 목록이 JSON과 같다. 예시 24개가 모두 존재한다. S1은 15, "r3는 14"다. G2S 생성 규칙은 `case_ids_r4.py:51-63`과 같다 |
| A16 | 필수 28 정의·검출 행 표 전체(28행)의 출처 행 | `cases-draft.md:233-256`, `research/g02b.md:323-329`, `research/warning.md:356-369`, `research/readmodel.md:318-330`, `r2/research/unit-b.md:444-457`, `r2/research/unit-c.md:342-360`, `r3/cases.md:69-73·:119·:140·:145·:171-174·:195-196`, `r2/cases.md:172`, r3 contract 인용행(148~154, 215~228, 259~265, 284, 21~30) 모두 해당 내용이다. 각 패턴은 JSON과 1개 이상 맞는다. 개수도 같다(MG1 80, MG2 64, MG3 24, MG4 72, MG6 24, MG7 72+12, MG9 6, MC-1 3, MC-2 8(판별 7), M3 31, M4 7, M5 9, M6 8, M7 19, M8 6, M10 27, M11 3, M15 2, R05b 2, R05d 2, MO-1 11(원 18, K1 7), MO-3 20, MO-4 7, MO-5 12, MO-7 8, MO-8 4, MG10 4(+RT 2), MG11 2). MO-2만 예외(P1) |
| A17 | 변이 대상 코드 행 | `app/status.py:38`(PAUSED 문구, 경로는 `src/recoryn/app/status.py`), 분기 순서 29~40, fb6c500 `main.py:1046`(R05b), `:1052`(R05d), `:997`(MG11), `:1430`(M15) |
| A18 | r4 고정 결정의 내부 일관성 | MC-2 맨 앞(b.4·response:29), M15 문구 교체(b.4·response:30), M5 단일 상수(contract C-R6 :260, b.4:236·:246, response:31, 9행), MO-1 11행(c.4·response:33), MG10 4행(c.4·response:35·`mutant-defs.md:228`), MO-9 해당 없음(c.3·c.4·`r2/research/unit-c.md:353`). 예외는 P2·P3 |
| A19 | 필수 28·권고 10·OBS1 대응 3의 수 | contract §1 :53·:55, §5 :325-326, cases §2 :48-54, a.3:91, b.3:189-199, c.3:292-295, a.4·b.4·c.4 표의 행 이름이 서로 같다. "29 + 2 = 28 + 3", 권고 전부 채택 시 38 |
| A20 | 조립 누락 없음 | 최종 contract.md·cases.md는 work 조각을 `assemble_r4.py` 논리로 조립한 결과와 bytes가 같다. edits 35항목의 new·append 텍스트는 #27·#32 자리표시(P7)를 빼고 모두 최종본에 있다. old 잔존 4건(#3·#22·#23·#31)은 old가 new의 접두라서 정상이다 |
| A21 | MLT-3 실행 조건 | QT-S3-03/04는 4d7b297 `tests/ui/test_desktop_ui.py:142-143`에 있다 |

## 3. 확인하지 못한 범위

- 실행 의존 서술은 실행하지 않았다(시험·변이 실행 0). 해당하는 것은 다음과 같다.
  - STARTED×A2 실제 동작, MG3 ECR 8행 비판별, MO-1의 K1 제외, MC-2 7행 판별
  - M6의 XO 무관, D=E 컨트롤 기대, Q9 barrier, P1의 STARTED 비검출 추론
- RV-02 행별 분류는 S1 STARTED 행만 조사 문서로 대조했다. b 112/102/16과 c의 나머지 분류는 다시 세지 않았다.
- G2A 21개 사건열은 JSON 개수(삼중마다 21)와 패턴만 맞췄고, 제외 규칙 X1~X4로 손 열거하지 않았다.
- r1 조사 문서는 인용 행만 읽었다. 정의의 의미(예: 계약 조항과의 대응)는 행 내용이 대응하는지만 봤다.
- `docs/testing/case-space.md` 형식 준수, 계약 조항 자체의 타당성, OBS1-FIX r2 자체의 정확성은 대조 범위 밖이다.
- r4 `report.md`가 없어 그 안의 대조 결과는 볼 수 없었다(P8).
