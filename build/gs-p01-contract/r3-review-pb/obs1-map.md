MAP CONSISTENT 15 / DRIFT 4 / UNDETERMINED 2

# GS-P01 계약 r3 RV-01 대응표 ↔ GS-P01-OBS1-FIX r1·r2 문서 대조

- **재확인:** GS-P01-CONTRACT-R3-RECHECK의 일부다. rcy-claude-pb 세션의 하위 에이전트가 작성했다. 계약 작성자(p9), r2 검토자(pA), OBS1-FIX 작성자(p8)는 아니다.
- **방법:** 문서와 후보 파일을 정적으로 대조했다.
  - 시험, pytest, ruff, mypy, 제품 import는 하나도 실행하지 않았다.
  - git은 읽기만 했다: `log`, `rev-parse`, 그리고 diff 비교용 `show 4d7b297:src/recoryn/ui/main.py`.
  - 이 파일 밖에는 아무것도 쓰지 않았다.
- **판 표기:**
  - OBS1-FIX **r1**: `gs-p01-obs1-fix/case-space.md`와 `candidate/`(보존판)
  - OBS1-FIX **r2**: `gs-p01-obs1-fix/r2/`. p8이 작성 중이다. report.md가 없고, 회귀 실행이 진행 중이며, 비작성자 재검토 전이다.
  - 경로는 모두 `D:/project/Recoryn/build/` 기준이다.
- **승인 아님:** 이 결과는 자기 최종 승인이 아니다. 종결은 pB 본 세션의 통합과 root 판정이 정한다.

## 요약

- r3가 인용한 r1 근거(hash, 행 범위, 시험 단언 행)는 현재 r1 파일과 모두 맞다.
- 변이 대응 3개(M1→X7, M2→X4·X5, M9→X1·X2)는 r1과 r2 모두 같은 ID, 같은 치환 문자열로 있다. Q6→OB-01·OB-02도 그대로다.
- **DRIFT 4:**
  - (A5) 인용 행 범위와 시험 단언 행이 r2에서 모두 옮겨졌다.
  - (B4) Q5 대응이 다르다. r3는 OB-01과 OB-05(A만)이고, r2 자체 대응표는 OB-05a·OB-05b·OB-09다. r2에는 OB-01이 없고, OB-05라는 단일 ID도 없다.
  - (C1) 덮지 않는다고 기록한 ① Q5-P를 r2 OB-09가 덮는다.
  - (C2) 덮지 않는다고 기록한 ② R1 예외 종류 축을 r2 RM-02a~e·RM-03a~e와 X9~X11이 덮는다.
- **DRIFT의 성격:** r3는 197행에 재고정 조건을 적었다. 그래서 위 DRIFT는 r3의 오류가 아니라 r2 공개 뒤 반영할 목록이다. 다만 197행 문구는 "인용 행"을 다시 고정한다고만 한다. 대응 내용(Q5)과 미대응 기록 ①②를 고치는 것까지 들어가는지는 문구만으로 분명하지 않다(D1 권고).

## A. r3가 인용한 OBS1-FIX 근거(질문 1)

| # | GS-P01 쪽 근거 | OBS1-FIX 쪽 근거(판, sha256) | 판정 | 설명 |
|---|---|---|---|---|
| A1 | r3 `contract.md:15·168·177·197`, r3 `response.md:19`(`case-space.md` `72ce1eb3…`) | r1 `gs-p01-obs1-fix/case-space.md` `72ce1eb3…`. `candidate/docs/testing/gs-p01-obs1-cases.md`와 같은 bytes | CONSISTENT | 현재 파일의 hash가 인용과 같다. r1 보고 §1(13행)과 §5(63행)도 두 파일이 같은 bytes라고 적었다. |
| A2 | `contract.md:177`(58~67·96~103·140~147)<br>`:181~185`(146 / 143·144 / 140·141 / 58·62 / 58·59)<br>`:189`(16·60행, X3) | r1 `case-space.md` `72ce1eb3…`:<br>- `:58~67`: OB-01~RM-03의 10행<br>- `:96~103`: X1~X8<br>- `:140~147`: X1~X8 결과<br>- `:146`: X7이 OB-04(:305)·OB-05(:322)·RM-03(:425)에서 KILLED<br>- `:143·:144`: X4·X5가 OB-05(:322)·RM-03(:432)에서 KILLED<br>- `:140·:141`: X1·X2가 OB-06(:354)에서 KILLED<br>- `:58` OB-01 "(Q6-STOP)", `:59` OB-02 "(Q6-CLOSE)", `:62` OB-05<br>- PAUSED는 `:16·:60·:98`에만 나온다 | CONSISTENT | 행 범위와 행별 내용이 모두 맞다. pA r2 검토 §5(`r2-review-pa/report.md:83`)는 `:58-64`를 인용했고, r3는 RM 행까지 넣어 58~67로 넓혔다. 모순은 아니다. |
| A3 | `contract.md:11·12·15·124~126·193~195` | - `decisions-r2.json` `cc12dc1f…`: RV-01 문구<br>- `r2-review-pa/report.md` `5e045f20…`: `:83` RV-01<br>- OBS1-FIX `report.md` `48f9a320…`: §2 25행의 예외 4종 서술<br>- `review-pa-r1/report.md` `8b2d7229…`: `:1` S2 2/S3 3, `:50·:147` SURVIVED 3, `:57~61` §1(3) 표, `:168~170` RV1-05 권고 | CONSISTENT | hash 4개가 현재 파일과 같다. r3가 옮겨 적은 판정·검토 문구도 원문과 같다. |
| A4 | `contract.md:196`(:305·:322·:425·:432·:354·:326)<br>`:198`(`:600`) | r1 시험 `candidate/tests/ui/test_operation_busy_ui.py` `e7283087…`:<br>- `:305` OB-04 닫기 실패 단언<br>- `:322` OB-05 LIVE_OR_UNKNOWN<br>- `:326` OB-05 치유 뒤 닫기 대기<br>- `:354` OB-06 busy False<br>- `:425` RM 직접 예외 0<br>- `:432` RM 컨트롤<br>r1 후보 `main.py` `a738307c…`: `:600` `pause_resume`의 직접 `get_session` | CONSISTENT | 단언 행이 인용과 같다. `:600`은 r2 후보 `main.py`(`91d9ee8f…`)에서도 같은 행이다. r1→r2 차이는 docstring +2행과 ENDED 단락 −2행뿐이라 600행 근처에서 순이동이 0이다. |
| A5 | `contract.md:177·181~185·189·196`의 모든 행 번호 | r2 문서 `r2/candidate/docs/testing/gs-p01-obs1-cases.md` `438d02d5…`:<br>- 사례 표 `:108~122`(23행)<br>- 변이 표 `:165~176`(X1~X12)<br>- 결과 `:211~219`<br>- Q5·Q6 대응 `:92~94`<br>r2 시험 `9fef4fc3…`:<br>- OB-04 `:372·:374`<br>- OB-05a·b 공용 `:412`<br>- OB-05a 닫기 `:425~427`, OB-05b `:441~447`<br>- OB-06 `:475`, OB-09 `:545`<br>- RM `:620·:621·:622`<br>r2 `runs/mutation-summary.json` `149a7f6c…` | **DRIFT** | 최신판은 r2다(문서 09:10:20 KST, 시험 08:59:24 KST에 수정). r3 인용 행은 r2에서 모두 다른 자리에 있다.<br>- X7 결과: r1 146행 → r2 216행<br>- X4·X5: 143·144행 → 214행<br>- X1·X2: 140·141행 → 212행<br>- r1의 "BASE 관측 열이 Q6을 명시"(58·59행)는 r2 표에서 사라졌다. r2 열은 "BASE / r1 예상"이고, `:108·:109`에는 "BASE FAIL, r1 PASS"만 있다. Q6을 명시한 곳은 r2 §3 `:94`로 옮겨졌다.<br>- r3 196행의 "결정적 :322 / 비결정 :326" 구분은 r2가 분기를 강제하므로(§5 `:137~141`) 더 이상 맞지 않는다.<br>r3 197행이 이 재고정을 예고했으므로 예정된 drift다. |

## B. 대응별 대조(질문 2)

**GS-P01 정의 원문**

- **M1:**
  - r1 `cases-draft.md:250`: "`_update_controls` guard 제거 | RO2T1 R1, Q6"
  - `research/readmodel.md:316`: "guard를 없애 예외를 다시 전파"
  - r1 `contract-draft.md:110` C-R3: 조회 실패를 모두 잡아 `capture_progress()`로 대체한다.
  - R1 X 축(`cases-draft.md:126·139`): X1 DHU, X2 StateConflict, X3 KeyError, X6 OSError, X7 sqlite3.Error × A·P·E
- **M2:** `cases-draft.md:251` "조회 실패 시 정지까지 비활성 | RO2T1 R1(A·P), Q5", `readmodel.md:317`(C-C)
- **M9:**
  - `readmodel.md:324`: "operation 시작 예외 때 busy 복구 누락 | Q6"
  - r1 `cases-draft.md:229`: 선택 변이
  - r2 `research/unit-b.md:402~405·:454`: Q6 주입을 `_update_controls` 자체에 넣자는 조사안이다. r2 계약에는 들어가지 않았다.
- **Q5:** `cases-draft.md:165` "실패 상태에서 정지 클릭 → dispatch·busy 해제·닫기 가능, D ∈ {A, P}"
- **Q6:** `cases-draft.md:166` "operation 시작 시 1회 일시 실패 → busy 고착 0 → 다음 조작 정상 {stop, close}. 수정 전 기준본에서 먼저 실행"
- **r2 계약:** `r2/contract.md:111~114`와 `r2/cases.md:20·43`이 위 행과 변이를 b에서 뺐고, 귀속은 root 확인으로 남겼다.

| # | GS-P01 쪽 | OBS1-FIX r1 | OBS1-FIX r2 | 판정 | 설명 |
|---|---|---|---|---|---|
| B1 | M1 → X7. `contract.md:181`, `cases.md:51` | - `case-space.md:102` X7 "read model이 ValueError 계열(DHU)을 잡지 않음", 목표 RM-03·OB-05<br>- `:146` KILLED: OB-04(:305)·OB-05(:322)·RM-03(:425)<br>- `work/mutants.py` `f4a324b3…`: except 튜플에서 `ValueError`만 뺀다 | - 문서 `:171` X7 "ValueError 계열을 잡지 않음", 목표 RM-02a·b·RM-03a·b·OB-04·05·09<br>- `:216` 결과<br>- `r2/work/mutants.py` `29fd3792…`: X7 치환 문자열이 r1과 같다<br>- mutation-summary X7: OB-04:372, OB-05a·05b:412, OB-09:545, RM-02a·b·RM-03a·b:620<br>- `r2/response.md:39` "M1 → X7" | CONSISTENT | ID, 치환 지점, 의미가 r1과 r2에서 같다. 목표 span은 `_recording_live`의 except 튜플(r2 `main.py:515`)이고, C-R3 guard의 하위 지점이다.<br>M1(guard 전체 제거)은 X7보다 넓다. r2에서는 X7과 X9(KeyError)·X10(OSError)·X11(sqlite3.Error)을 합쳐야 M1의 R1 예외 축 전체에 대응한다(r2 `:173~175`). 대응 수 "3"은 그대로다. GD-22 추적에 X9~X11을 더할지는 root가 정한다(관찰 O4).<br>검출 행은 r2에서 늘었다.<br>- OB-05가 OB-05a·05b로 나뉘었다.<br>- OB-09와 RM-02a·b가 더해졌다.<br>- OB-04의 검출 단언이 :305 "조용한 닫기 실패"에서 :372 "닫기 직접 예외"로 바뀌었다. r2가 ENDED에서 저장소를 읽게 됐기 때문이다. |
| B2 | M2 → X4·X5. `contract.md:182`, `cases.md:51` | - `:99` X4 "정지를 확실히 활성일 때만 켬"<br>- `:100` X5 "알 수 없음을 비활성으로 취급"<br>- `:143·:144`: OB-05(:322)·RM-03(:432) | - 문서 `:168·:169`: 정의가 같다<br>- `:214` 결과<br>- 치환 문자열이 r1과 같다<br>- mutation-summary X4·X5: OB-05a·05b:412, OB-09:545, RM-02a~e·RM-03a~e:622<br>- `response.md:39` "M2 → X4·X5" | CONSISTENT | GS-P01 M2(조회 실패 때 정지 비활성)와 X4는 같은 결함이다. X5는 여기에 시작·장치를 여는 fail-closed 위반을 더한다.<br>M2의 원래 검출 축은 "R1(A·P), Q5"다. r1에는 P 쪽 검출이 없었다. r2에서는 OB-09(PAUSED→STOPPING)가 X4·X5를 잡으므로 P 쪽도 생겼다. |
| B3 | M9 → X1·X2. `contract.md:183`, `cases.md:51` | - `:96` X1: Task 생성 실패 except에서 busy 복구 제거<br>- `:97` X2: 연결·시작 실패 except에서 복구 제거<br>- `:140·:141`: OB-06(:354) | - 문서 `:165·:166`: 정의가 같다<br>- `:212` 결과<br>- 치환 문자열이 r1과 같다<br>- mutation-summary X1·X2: OB-06:475<br>- `response.md:39` "M9 → X1·X2" | CONSISTENT | "operation 시작 예외 때 busy 복구 누락"과 X1·X2(시작 전 예외의 busy 복구 제거)는 같은 뜻이다.<br>다만 GS-P01이 M9 검출에 쓰려던 Q6 경로(시작부 `_update_controls` 예외)는 수정본에서 복구 코드가 아니라 호출 순서로 막힌다. 그 경로에 맞는 변이는 X8(갱신을 Task 생성 앞으로 되돌림, OB-07이 검출)이다(관찰 O3). |
| B4 | Q5 → OB-01 STOP-TRANSIENT, OB-05 STOP-RESIDUE-HEAL(D=A만). `contract.md:184`, 근거 58·62행.<br>root 판정 `decisions-r2.json`: "Q5/Q6->OB-01/OB-02/OB-05" | - `case-space.md:58` OB-01: transient, ACTIVE<br>- `:62` OB-05: persistent, ACTIVE→STOPPING, 치유 뒤 닫기<br>- P에서 시작하는 행이 없다 | - 문서 `:92~93`: "Q5 D ∈ {A, P} → OB-05a·OB-05b(A의 두 writer 분기)와 OB-09(P)"<br>- `:112·:113` OB-05a·05b, `:117` OB-09<br>- `response.md:39`: 같은 대응<br>- OB-05 단일 ID는 r2 OB_ROWS(시험 `:555~564`)에 없다 | **DRIFT** | 세 군데가 다르다.<br>① r3와 root 판정이 쓰는 ID `OB-05`가 r2에 없다. 05a·05b로 나뉘었다.<br>② r2는 Q5에 OB-09(P)를 더했다.<br>③ r2는 OB-01을 Q5가 아니라 Q6에만 둔다.<br>뜻으로 보면 r2 쪽이 더 정확하다. Q5의 "실패 상태"는 지속되는 읽기 실패인데, OB-01은 일회성 주입이다. r1 `:58`의 BASE 열도 OB-01을 "Q6-STOP"이라 적었다.<br>root 판정 문구는 Q5와 Q6을 합쳐 적었다. 그래서 어느 분할이 판정의 의도인지는 정할 수 없다(U2).<br>덧붙여(경미) GS-P01 Q5의 "닫기 가능"은 OBS1-FIX에서 잔여를 지운(치유) 뒤에만 성립한다. 잔여가 남아 있는 동안 닫기가 실패하는 것은 OBS1-FIX 범위 밖 관측이다(r1 `:24`, r2 `:53`). r1과 r2의 조건이 같은데, r3는 이 조건을 적지 않았다. |
| B5 | Q6 → OB-01(Q6-STOP), OB-02(Q6-CLOSE). `contract.md:185` | - `:58·:59`: BASE 관측 열에 "(Q6-STOP)"·"(Q6-CLOSE)"<br>- `:77`: 주입 발화는 단언하지 않는다 | - 문서 `:94`: "Q6 {stop, close} → OB-01·OB-02"<br>- `:108·:109`: 입력(transient)과 기대(정지·닫기 완료, DB FINALIZED, OB-01은 컨트롤 IDLE)가 같다<br>- `:133`: 발화 비단언을 유지한다<br>- `response.md:39` "Q6 → OB-01·02" | CONSISTENT | ID, 입력, 기대가 r1과 r2에서 같다. GS-P01 Q6(일회성 시작부 실패 → 고착 0 → stop·close 정상)과도 맞는다.<br>바뀐 것은 r3가 가리키는 근거 위치("58·59행 BASE 관측 열")뿐이고, r2에서는 §3 `:94`다(A5에 포함).<br>후보에서 주입이 실제로 발화하는지는 r1과 r2 모두 단언하지 않는다. 그래서 변이 검출은 B1~B3의 결정적 행이 맡는다. r3 196행의 평가와 같다. |

## C. 검토 R1 지적과 "대응이 덮지 않는 부분"(질문 3)

| # | GS-P01 쪽 | OBS1-FIX 근거 | 판정 | 설명 |
|---|---|---|---|---|
| C1 | ① Q5-P. `contract.md:189` "PAUSED에서 시작하는 정지 행이 없다", `:195`(RV1-05) | - r1 `case-space.md:58~67`: P에서 시작하는 행 없음<br>- `review-pa-r1:61·:166~170`<br>- r2 문서 `:20`: RV1-05 → OB-09·RM-05<br>- r2 `:117` OB-09 PAUSE-RESIDUE-STOP-HEAL, `:122` RM-05, `:176` X12<br>- `response.md:37~39` | **DRIFT** | r2는 세 가지를 더했다.<br>- PAUSED에서 시작하는 정지 행 OB-09<br>- RM-05(메모리 PAUSED, 읽기 0)<br>- 변이 X12<br>r3의 "덮지 않음" 기록 ①은 r2 기준으로 더 이상 참이 아니다. r2가 공개되면 "해소"로 바꿔야 한다. |
| C2 | ② R1 예외 종류 축. `contract.md:190` "OBS1-FIX 주입은 DHU만 … 행으로 고정돼 있지 않다", `:194`(RV1-03, SURVIVED 3) | - r1 `case-space.md:77·:102`: DHU만<br>- `review-pa-r1:50·:145~152`<br>- r2 문서 `:18`<br>- r2 `:69`: X 축 X1·X2·X3·X6·X7. GS-P01 R1 X 축과 같은 이름이다<br>- r2 `:84~91`: R1 15행의 접힘. A→RM-01, P→RM-05, E→RM-02a~e. 그리고 STOPPING→RM-03a~e<br>- r2 `:119·:120·:125`, `:173~175`(X9~X11)<br>- 시험 `:42~47` READ_FAILURES<br>- mutation-summary X9·X10·X11: RM-02c·d·e / RM-03c·d·e:620<br>- `response.md:29~31` | **DRIFT** | r2는 GS-P01 R1의 예외 5종을 그대로 펼쳤다. RV1-03에서 SURVIVED였던 변이 3개는 X9~X11로 다시 정의돼 KILLED가 됐다. A·P는 읽기 0이라 X 축이 접힌다는 근거도 적었다.<br>r3 기록 ②는 r2 기준으로 해소된다.<br>GS-P01 R1의 X4(다른 ValidationError)와 X5(Content 오류)는 원래 R1 축에 없었다. r2 §6 `:150`의 제외 근거도 이와 같다. |
| C3 | ③ R1c 다른 호출처 5곳. `contract.md:191` "OB-07은 `operation()` 안 갱신만 다룬다".<br>정의는 `cases-draft.md:127·:141`(`:460`·`:469`·`:479`·`:737`·`:1185`, X1 × A) | - r1 `case-space.md:64` OB-07<br>- r2 문서·response·checkpoint를 grep한 결과 R1c와 "호출처" 언급이 0이다<br>- r2 `:115` OB-07 정의는 r1과 같다 | CONSISTENT | r2에서 바뀌지 않았다. 그래서 r3 기록 ③은 r2 기준으로도 맞다.<br>참고로 R1c 5행은 모두 D=A다. r2의 접힘 논리(A는 메모리로 판단하므로 읽기 0 → RM-01)는 호출처와 무관하게 적용된다. 하지만 r2는 이를 R1c에 대해 명시하지 않았다. 덮였다고 볼지는 OBS1-FIX 재검토나 root가 정한다. |
| C4 | RV1-01(ENDED 규칙)이 RV-01 대응에 주는 영향. `contract.md:197` | - `review-pa-r1:75~106`<br>- r2 문서 `:16·:29~36`: ENDED도 저장소를 읽는다<br>- `:161·:170`: X6 재정의(r1 형태로 되돌림)<br>- `:167`: X3 정의 변경<br>- `:116` OB-08, `:119` RM-02 기대 반전, `:121` RM-04<br>- r2 `main.py:511`: ENDED 단락 삭제 | CONSISTENT | 대응표의 변이(X1·X2·X4·X5·X7)는 치환 문자열이 같아서 영향이 없다. 바뀐 X3·X6은 대응표 밖이다.<br>다만 X6은 r1과 r2에서 뜻이 정반대다. r1 X6을 인용하는 문서가 생기면 판을 밝혀야 한다.<br>이 변경의 영향은 두 곳에 나타난다. B1의 검출 행(RM-02a·b 추가, OB-04 단언 변경)과 관찰 O2(GS-P01b D=E)다. |
| C5 | RV1-04(문서 정정)의 영향 | `review-pa-r1:154~164`, r2 문서 `:19·:40~47·:135` | CONSISTENT | 문서 서술만 고쳤다. RV-01 대응의 ID와 의미에는 영향이 없다. RV1-02(OB-05 분할)의 영향은 B4와 A5에서 이미 셌으므로 따로 세지 않는다. |

## D. 재고정 조건, 선행 관계, 파일 겹침(질문 4)

| # | GS-P01 쪽 | OBS1-FIX·저장소 근거 | 판정 | 설명 |
|---|---|---|---|---|
| D1 | 재고정 조건:<br>- `contract.md:197` "위 표의 인용 행은 OBS1-FIX r1 case-space.md(72ce1eb3…) 기준이므로, GS-P01b 구현 때 OBS1-FIX 공개판으로 다시 고정한다"<br>- `:114` "각 main.py 단위는 앞 단위 공개 tree에서 행을 다시 고정"<br>- `cases.md:157`, `response.md:79` | r2는 아직 공개되지 않았다(report.md 없음, `checkpoint.md:20~21`의 회귀 진행 중) | CONSISTENT | 조건이 명시돼 있다. 시점도 맞다(b는 OBS1-FIX 공개 뒤 착수, `contract.md:127`).<br>**권고:** 197행은 "인용 행"을 다시 고정한다고만 적었다. 그런데 B4·C1·C2는 행 번호가 아니라 대응 내용(Q5 대응 ID)과 미대응 기록 ①②가 바뀌는 drift다. 재고정 범위에 "대응표 내용과 '대응이 덮지 않는 부분' 기록"을 명시하면 빠뜨릴 위험이 줄어든다. 197행 앞 문장("OB-05가 분기별 행으로 나뉘는 등 사례·변이 행이 바뀔 수 있다")이 그 가능성을 예고하기는 한다. |
| D2 | 선행 순서 QTIMER → OBS1-FIX → b → c. `contract.md:52·109~111·121~127·162·234` | - `git rev-parse HEAD origin/main` = `4d7b29756915…`(QTIMER 공개)<br>- r2 문서 `:9`: BASE = 4d7b297<br>- r2는 아직 공개되지 않았다 | CONSISTENT | r2도 같은 BASE 위에 있고, 순서를 바꾸는 서술이 없다. "b는 OBS1-FIX 공개 뒤"라는 조건이 그대로 성립한다. |
| D3 | main.py 직렬과 파일 겹침:<br>- `contract.md:109`: OBS1-FIX 제품 범위 `operation()`·`_update_controls()`<br>- `:110·:111`: b·c도 main.py를 바꾸고, 시험·문서는 단위별 새 파일 | - `diff <(git show 4d7b297:src/recoryn/ui/main.py) r2/candidate/.../main.py`: 바뀐 곳은 `operation()`(460~464, 488~497), 새 `_recording_live()`(499~517), `_update_controls()`(520~527)뿐이다<br>- r1→r2 차이는 docstring과 ENDED 2행이다<br>- r2 시험·문서 파일명(`tests/ui/test_operation_busy_ui.py`, `docs/testing/gs-p01-obs1-cases.md`)은 b·c의 새 파일명과 겹치지 않는다 | CONSISTENT | 제품 파일 겹침은 main.py 하나이고, 직렬이 필요하다는 결론은 r2에서도 같다.<br>r2의 `operation()` 변경은 그 뒤 행을 옮긴다(+3행, 이어서 누적 +30행). 그래서 c가 인용한 `Q:469~481`·`:472~480`도 옮겨진다. 이는 r3 `:114`의 "앞 단위 공개 tree에서 재고정" 규칙으로 처리된다.<br>r3 `:109`의 제품 범위 표기에는 새 helper `_recording_live()`가 빠졌다. 그러나 r1 때도 같았고 "그 단위 계약이 정함"이라 적었으므로 문제로 세지 않는다. |
| D4 | GS-P01b 전제. `contract.md:199` "`_update_controls`가 예외를 내지 않는다", `:216` C-R1a G1 "OBS1-FIX가 안전화" | r2 `main.py:499~517`(읽기 실패 4종을 None으로 바꿈), `:520~527`; r2 문서 `:29~36` | CONSISTENT | r2에서도 전제가 성립한다. ENDED에서 읽기를 되살렸지만, 그 읽기도 같은 except 안에 있다. 다만 관찰 O2를 참고한다. |

## UNDETERMINED

| # | 내용 | 근거 | 이유 |
|---|---|---|---|
| U1 | OBS1-FIX 공개판의 최종 행·ID·대응표 | - `r2/checkpoint.md:20~21`: 회귀 진행 중, report.md 미작성<br>- r2 문서 `:3`: "r2 비작성자 재검토 전"<br>- `r2/runs` 디렉터리가 09:17 KST에 갱신됨 | r2는 아직 작성 중이고 비작성자 재검토를 받지 않았다. 지금 본 r2 ID(OB-05a·05b·09, RM-02a~e 등)가 공개판까지 유지될지는 문서만으로 정할 수 없다. 이 결과의 DRIFT 판정은 09:15~09:19 KST에 읽은 r2 hash를 기준으로 한다. |
| U2 | root 판정 RV-01에서 Q5와 Q6을 어떻게 나누려 했는지 | - `decisions-r2.json`: "Q5/Q6->OB-01/OB-02/OB-05"(합친 문구)<br>- pA r2 검토 `:83`: "OB-01 STOP·OB-02 CLOSE·OB-05 STOP-RESIDUE(Q5·Q6 의미)" | r3는 OB-01을 Q5와 Q6 양쪽에 두었고, OBS1-FIX r2는 Q6에만 둔다. 판정 문구로는 어느 분할이 의도인지 알 수 없다. r2 공개 뒤 root가 정해야 한다. |

## 관찰(집계 밖)

- **O1 ID 이름 충돌.**
  - r2 문서는 예외 종류에 GS-P01 R1의 X 이름(X1·X2·X3·X6·X7, `:69·:125`)을 쓰고, 변이에도 X1~X12(`:165~176`)를 쓴다.
  - 그래서 r2 안에서 "X7"은 두 가지를 뜻한다. 하나는 sqlite3.Error 종류(RM-02e·03e, 그 종류를 겨냥한 변이는 X11)이고, 다른 하나는 ValueError를 빼는 변이다.
  - r3 대응표의 "M1→X7"은 설명이 붙어 있어서 변이 X7로 읽힌다. 그래도 재고정 때는 "변이 X7"처럼 구분해 적기를 권고한다.
  - r3 `:198`의 "X1·X2·X6·X7 × A·P"는 GS-P01의 예외 종류다.
- **O2 GS-P01b의 D=E 행.**
  - r2는 ENDED에서 GUI thread `get_session`을 다시 읽는다. BASE와는 같고 r1과는 다르다.
  - GS-P01b T1에는 D=E에서 `library.get_session`에 실패를 넣는 행이 있다(r1 §3.6의 R2 × E 등). r2 공개 tree에서는 이 주입이 `_update_controls`의 읽기도 함께 실패시킬 수 있다. 그러면 컨트롤이 알 수 없음 상태(정지·일시정지 활성)가 된다.
  - r3 b는 E의 컨트롤 기대를 적지 않았으므로 모순은 아니다.
  - b 행을 재고정할 때 주입 범위와 컨트롤 기대를 확인해야 한다. 정적 추론이며 실행하지 않았다.
- **O3 M9와 X8.**
  - GS-P01 M9의 원래 검출 경로는 Q6(시작부 `_update_controls` 예외)이다. OBS1-FIX에서 이 경로에 맞는 변이는 X8이고, OB-07이 검출한다.
  - 판정은 X1·X2만 M9에 대응시켰다. 두 변이 모두 r1과 r2에 있으므로 drift는 아니다.
  - GD-22 추적에 X8을 더할지는 root가 정한다.
- **O4 M1의 완전한 대응.**
  - r2에서는 X7과 X9~X11을 합쳐야 C-R3 guard의 예외 축 전체에 대응한다.
  - "OBS1-FIX 대응 3"이라는 수는 판정대로 둘 수 있다. 추적표에 X9~X11을 보조로 적을지는 root가 정할 수 있다.

## 읽은 파일(경로는 `D:/project/Recoryn/build/` 기준, 시각은 KST)

| 파일 | 판 | sha256 | 읽은 범위 | hash 기록 시각 |
|---|---|---|---|---|
| `gs-p01-contract/r3/contract.md` | GS-P01 r3 | `07015d90e3a51dac013792cd86e1649a3bf92ff1bc827575e9c50f8cdaa25904` | 100~209 전문, 그 밖은 grep | 09:14:13, 09:19:21 재확인 |
| `gs-p01-contract/r3/cases.md` | GS-P01 r3 | `5ba43021fe8fad3601163ec50f167c36fb84cca692ab2e44f54a666f5f0f3eb6` | grep(§0·§2·b.3) | 09:14:13, 09:19:21 |
| `gs-p01-contract/r3/response.md` | GS-P01 r3 | `2d605fe36221dc641bee247cc0c2ceec945a9fbd0c13e8d812f1e187e944130c` | 전문 | 09:14:13, 09:19:21 |
| `gs-p01-contract/decisions-r2.json` | root R2 | `cc12dc1f3413cf7eed19c9ce7ced09388c4a95f4ff4f8437b03fd3c1e4841658` | 전문 | 09:14:13 |
| `gs-p01-contract/decisions-r1.json` | root R1 | `512c4d517271464c5779d41affe0a8f98720160a129d6afc9e25f7a9a9c13495` | grep | 09:14:13 |
| `gs-p01-contract/r2-review-pa/report.md` | pA r2 검토 | `5e045f20056128791e3c61188ff7bb13fecc749ae7cebc593dab227a366895d8` | §1 일부, §5~§7 | 09:14:13 |
| `gs-p01-contract/contract-draft.md` | GS-P01 r1 | `2cf88689a077529185d681efcdac999817945059af7471864c52e9d916b5c665` | grep(C-R3, GD-14·19, OBS-1) | 09:14~09:15 |
| `gs-p01-contract/cases-draft.md` | GS-P01 r1 | `9db1d73adb93c1b127dae8d6ffce89aab2fce6cd4230722ce586142eaf95cc5a` | 105~259 | 09:14~09:15 |
| `gs-p01-contract/r2/contract.md` | GS-P01 r2 | `597cc36de6de5e63d2080a7a87bdfead07ba8daf961ce7ba4c8f4a3aa79e7813` | grep | 09:14~09:15 |
| `gs-p01-contract/r2/cases.md` | GS-P01 r2 | `ece0b701cce99ef2fe414b253e6ce4731bc2d82a0be7ce1d219bdaec1aa0971f` | grep | 09:14~09:15 |
| `gs-p01-contract/r2/response.md` | GS-P01 r2 | `c5d1ea7dd59315f837865260a01f8ece34265ef4346cf1ad069c58af07df1c93` | grep | 09:14~09:15 |
| `gs-p01-contract/research/readmodel.md` | GS-P01 r1 조사 | `83c093c30e20fa40cd1bd2092928f64715a3eb954cc5e811db3718069e93f5a7` | grep(M1·M2·M9·Q5·Q6) | 09:21:35 |
| `gs-p01-contract/r2/research/unit-b.md` | GS-P01 r2 조사 | `f743531e2c8ae451baf743daa458309a7c7cedeb75543088e48323dffdf9518b` | grep(§7.3, 변이 표) | 09:21:35 |
| `gs-p01-contract/root-eval/eval.md` | root eval | `71b7e3acd6d3edace4c2746e84c148a94e82976278699348fbb13ac2def82c30` | grep | 09:21:35 |
| `gs-p01-obs1-fix/case-space.md` | OBS1-FIX r1 | `72ce1eb301bc3c6ae19a25f1ffe1faa3594f58d19b876509a17ea8215cc10770` | 전문 | 09:14:13, 09:19:21 |
| `gs-p01-obs1-fix/candidate/docs/testing/gs-p01-obs1-cases.md` | OBS1-FIX r1 | `72ce1eb3…`(위와 같음) | hash만 | 09:14 |
| `gs-p01-obs1-fix/report.md` | OBS1-FIX r1 보고 | `48f9a320718bdf9026eb1012de7669a85590c84adff658fdfd9660d8317f1a22` | 전문 | 09:14:13 |
| `gs-p01-obs1-fix/review-pa-r1/report.md` | OBS1-FIX 검토 R1 | `8b2d72298d3d8e06ae5ec9e9f3240ff812bb27a96cefee35caa2b1878230bb9c` | 전문 | 09:14:13 |
| `gs-p01-obs1-fix/candidate/tests/ui/test_operation_busy_ui.py` | OBS1-FIX r1 | `e7283087a7405ddcaf39a4aced5f26f3bef6e653d716b15e79d31d42743a0681` | 280~432 | 09:14, 09:19:21 |
| `gs-p01-obs1-fix/candidate/src/recoryn/ui/main.py` | OBS1-FIX r1 | `a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368` | diff, 596~611 | 09:14, 09:19:21 |
| `gs-p01-obs1-fix/work/mutants.py` | OBS1-FIX r1 | `f4a324b319fd11d8edc4aeb4cd05ca03c98d70ff1a835f514ff7b3e4a309110d` | 전문 | 09:16, 09:19:21 |
| `gs-p01-obs1-fix/r2/response.md` | OBS1-FIX r2(작성 중, mtime 09:11:00) | `c0aed7bceee7700b817cb1429d45a241ed4017ad636beda1f7cc9191909aaebb` | 전문 | 09:15:18, 09:19:21 |
| `gs-p01-obs1-fix/r2/checkpoint.md` | OBS1-FIX r2(작성 중, mtime 09:10:31) | `291028b1be5e6f3916eb77ed02724b340a795af09ad22ad1eaaea97d758e7c3d` | 전문 | 09:15:18, 09:19:21 |
| `gs-p01-obs1-fix/r2/candidate/docs/testing/gs-p01-obs1-cases.md` | OBS1-FIX r2(mtime 09:10:20) | `438d02d5382b2d880c737eb5e4e833c6d63f194d4ce49f7fbbe4afb752dea3ae` | 전문 | 09:15:18, 09:19:21 |
| `gs-p01-obs1-fix/r2/candidate/tests/ui/test_operation_busy_ui.py` | OBS1-FIX r2(mtime 08:59:24) | `9fef4fc36779a89cab680f21ac957aa3b36dcd8d2515f9a6ba6091d0c8191d0f` | 1~12, 360~450, 534~622 일부 | 09:15:50, 09:19:21 |
| `gs-p01-obs1-fix/r2/candidate/src/recoryn/ui/main.py` | OBS1-FIX r2(mtime 08:41:25) | `91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549` | BASE·r1과 diff, 499~527, 596~611 | 09:15:18, 09:19:21 |
| `gs-p01-obs1-fix/r2/work/mutants.py` | OBS1-FIX r2 | `29fd3792cbfccd21a88a38b0c89a7ad363110812d3f89c70c3edbd58e2d773c6` | 전문 | 09:16:03, 09:19:21 |
| `gs-p01-obs1-fix/r2/runs/mutation-summary.json` | OBS1-FIX r2 | `149a7f6c7078f9efd2b91659215637aefa9a0dea92d02b7c055a18d74ccd0ac1` | 전문 | 09:16, 09:19:21 |
| `git show 4d7b297:src/recoryn/ui/main.py` | BASE(main) | `47dc60f4bf0c06271aa2c9f80da95467715bf6220bfabba4027ed51a8643cb40` | r1·r2 후보와 diff | 09:17 |

r2 파일 7개의 hash는 처음 읽은 때(09:15~09:16)와 09:19:21 재확인 때가 같았다. 대조하는 동안 r2 문서는 바뀌지 않았다. `r2/report.md`는 09:19:21 기준으로 없다.

## 확인하지 못한 것

- 시험, 변이, probe는 하나도 실행하지 않았다. r2 mutation-summary와 시험 단언 행은 파일을 읽어 대조만 했다. 실제 KILLED 여부와 OB-01·OB-02 주입의 발화는 확인하지 않았다.
- r2 `report.md`는 아직 없다. r2 회귀(`reg-lf`·`reg-crlf`)와 r2 비작성자 재검토도 끝나지 않았다. 그래서 공개판은 정할 수 없다(U1).
- 다음 원자료는 읽지 않았다.
  - `r2/probe-ob05/`·`r2/probe-deferred/` 산출물
  - r1 `runs/`
  - `review-pa-r1/`의 probe·repro·extra-mutants
- GS-P01b D=E 행과의 상호작용(O2)은 정적 추론이다.
- r1 `cases-draft.md`의 호출처 행 번호(`:460` 등, fb6c500 기준)는 소스 원문과 다시 대조하지 않았다.
- r3 contract는 RV-01, 선행 관계, 파일 표에 관련된 부분만 읽었다. 단위 a·c 본문은 대조하지 않았다.
