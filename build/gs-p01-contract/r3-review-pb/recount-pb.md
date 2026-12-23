RECOUNT MATCH 74 / MISMATCH 0 / UNDETERMINED 5

# GS-P01 계약 r3 분모·유일 ID·변이 산술 재계산(pB 하위 에이전트)

## 0. 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | GS-P01-CONTRACT-R3-RECHECK의 일부. rcy-claude-pb 세션의 하위 에이전트다. 계약 작성자(p9)가 아니고 r2 검토자(pA)도 아니다. 자기 결과를 최종 승인하지 않는다 |
| 대상(raw sha256 확인) | `r3/contract.md` 07015d90…, `r3/cases.md` 5ba43021…, `r3/work/case-ids-r3.json` 04c24b88…, `decisions-r1.json` 512c4d51…, `decisions-r2.json` cc12dc1f…, `r2-review-pa/report.md` 5e045f20…. 6개 모두 지시 값과 같다 |
| 계산 | `recount-pb-calc.py`(sha256 44a240b6…), `python -I -B -X utf8`, 표준 라이브러리만 쓴다. 문서 숫자는 손으로 옮긴 literal이고 출처 행을 주석으로 달았다 |
| 금지 준수 | 작성자 스크립트(`r3/work/case_ids_r3.py`, `r3/recount_calc.py`)는 열지도 실행하지도 않았다. JSON은 문서 산식으로 집합을 만든 뒤 대조 단계(§3)에서만 읽었다. 작성자 `r3/recount.md`는 계산을 모두 마친 뒤 비교용으로만 읽었다(§8). Git·pytest·ruff·mypy·제품 import는 0이다 |
| r3에 없는 정의의 출처 | r1 `cases-draft.md` §3.1(G2A 알파벳·X1~X4)·§3.2(G2B Cx)·§3.6(T1 X×D)·§3.7(T2)·§3.8(L)·§7(r1 변이). r1 조사 `research/readmodel.md` §6.5·`warning.md` §6.4·`g02b.md`. `root-eval/eval.md:36`·`:52`. RV-02 행 분류는 계약 §2.1이 출처로 든 `r3/research/rv02-receipt.md` §3.1~3.3이다(작성자 세션 하위 에이전트의 조사라서 보조 근거로만 썼다) |
| 조립 원본 | `unit-a/b/c.md`는 제목 수준(`###`↔`####`)만 다르고 본문은 같다. unit-a 1~26 = contract 131~156, unit-a 28~62 = cases 58~92. unit-b 1~69 = contract 160~228, unit-b 71~132 = cases 96~157. unit-c 1~37 = contract 232~268, unit-c 39~78 = cases 161~200. 그래서 아래 인용은 contract·cases 행으로 적는다 |
| 철자 대응(문서 표기 → 대조 키) | E·R·Cx·R→ERCR, E·Cx·R→ECR, sN(같음)→sN-same, P→origin→P-origin, lock 점유→locked, deleted+S/L→deletedS/L, `.tmp-` journal→tmpjournal, 완료→DONE, 대기·행 있음/없음→PENDING-ROW/NOROW, NOT_FOUND→NOTFOUND, 재시도 완료/실패→RT-DONE/RT-FAIL, 복구/확정→recover/finalize |

## 1. 단위별·가족별 분모

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| A1 | cases:62, r1 cases-draft:51-56 | Σ={sA,sB,sN,P,T,R}, 길이 2 전수 36에서 X1(첫 R)·X2(RR)·X3(PP)·X4(같은 sX 연속, 첫 사건 = 시작 선택) 제외 → 시작별 N0 21, A1 21 | MATCH |
| A2 | cases:62 | 2 kind × 2 fact × 2 시작 × 21 = 168 | MATCH |
| A3 | cases:63, r1 :83 | Cx: N0 {sA, sB, sN(같음), P→origin, T, cfg, refresh} 7, A1 {sB, sN, sA(같음), P→origin, T, cfg, refresh} 7, summary는 +D → 7 + 8 | MATCH |
| A4 | cases:63 | 오류 3(E1→N0, E2·E3→A1) × 순서 2 × 15 = 90 | MATCH |
| A5 | cases:79, contract:54·:151 | GD-23 행 {E2,E3} × ECR × {stt-T, summary-T, summary-D} = 6, 6개 모두 G2B 집합 안 | MATCH |
| A6 | cases:64 | 5 × 2 = 10 | MATCH |
| A7 | cases:65 | 2 kind × seed{101,202,303,404} = 8 | MATCH |
| A8 | cases:9·:66 | 168 + 90 + 10 + 8 = 276 | MATCH |
| A9 | cases:15-16, r1 :30-32 | r1 a = 168 + 60(E1·E2) + 10 = 238. 276 − 238 = +38 = E3 30(1×2×15) + G2S 8 | MATCH |
| C1 | cases:100 vs r1 :126-136 | R2 5×3=15, R3 6×1=6, R4 4×1=4, R5 6×1=6, R6 4×2=8, R7 6×3=18, R8 3×1=3, R9 4×2=8, R10 3×2=6 | MATCH |
| C2 | cases:100 | 위 합 74 + R6-XO 1 = 75 | MATCH |
| C3 | r1 :37·:137, cases:17·:20 | r1 T1 = R1 15 + R1c 5 + 74 = 94. 94 − 15 − 5 + 1 = 75 | MATCH |
| C4 | cases:101 | Q1 3 + Q2 3 + Q3 2 + Q4 2 + Q4S 2 + Q7 2 + Q8 3 + QG 2 + Q1S 1 + Q9 1 = 21 | MATCH |
| C5 | r1 :38·:161-167, cases:17 | r1 Q1~Q7 = 16. 16 − Q5 2 − Q6 2 + 9 = 21 | MATCH |
| C6 | cases:102-104 | L01~L12 + L13 = 13, {F,T}³ = 8, C16W 3 | MATCH |
| C7 | cases:10·:105 | 75 + 21 + 13 + 8 + 3 = 120 | MATCH |
| C8 | cases:15·:17 | r1 b = 94 + 16 + 12 + 8 + 3 = 133. 120 − 133 = −13 = −(15+5+2+2) + (1+2+3+2+1+1+1) = −24 + 11 | MATCH |
| D1 | cases:165 | K4×A4×F4 16 + K1×A4×{F1,F3,F4} 12 + K1×{A0,A1}×F2 2 + K3×{A0,A1,A2}×F2 3 + K2×{A0,A1}×F2 2 = 35(튜플 집합 크기로 셈, 겹침 0) | MATCH |
| D2 | cases:166-168 | LT-01~08 = 8, G05 2×4 + 2×2 = 12, S1 7×2 = 14 | MATCH |
| D3 | cases:11·:169 | 35 + 8 + 12 + 14 = 69 | MATCH |
| D4 | cases:15·:18, r1 :33-34 | r1 c = O1 33 + G05 신규 3 = 36(재사용 1은 분모 밖). +33 = O1 +2, LT +8, G05 +9(12−3), S1 +14 | MATCH |
| D5 | cases:12·:15, pA report:56·:59 | 276 + 120 + 69 = 465. r1 238 + 133 + 36 = 407. +58 | MATCH |
| D6 | pA report:53-55 vs cases:9-11 | r2 가족 수치(a 168/90/10/8, b 75/21/13/8/3, c 35/8/12/14)와 r3 가족 수치가 같다 | MATCH |

r3에서 분모가 바뀌지 않았다는 주장(cases:3·:15)도 확인했다. r2 `cases.md`와 r3 `cases.md`의 가족 표 행은 글자까지 같고, 다른 행은 변이 합계 행(26·12 → 28·10)뿐이다. `r2/work/case-ids-r2.json`과 `r3/work/case-ids-r3.json`은 바이트가 같다(sha256 모두 04c24b88…). 아래 E14로 셌다.

## 2. 대안 수치

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| A10 | cases:70 | 추상 모델(r1 :60-66)로 pend=0에서 현재 선택을 다시 고르는 L=2 사건열: N0 `T.sN`, A1 `T.sA` 각 1개 | MATCH |
| A11 | cases:70 | 2 kind × 2 fact × (1 + 1) = 8행 | MATCH |
| A12 | cases:73 | 재선택 포함 사건열 제외 시 시작별 L=2 20, L=3 98 → G2A 160, L=3 784 | MATCH |
| A13 | cases:21·:68 | 시작별 L=3 109(N0·A1 같음) × 8 = 872 | MATCH |
| A14 | cases:21·:68 | 단위 a 276 − 168 + 872 = 980, 전체 465 − 168 + 872 = 1169 | MATCH |
| A15 | cases:21·:68 | 길이 2+3: 168 + 872 = 1040, 단위 a 276 + 872 = 1148, 전체 465 + 872 = 1337 | MATCH |
| A16 | r1 :42 | r1 대안 G02B 합계 872 + 60 + 10 = 942(참고: L=4는 시작별 566, r1 :56과 같음) | MATCH |

## 3. 유일 ID

| ID | 문서 근거 | 내 계산식·대조 | 결과 |
| --- | --- | --- | --- |
| E1 | cases:9-12 산식 | 문서 산식에서 만든 가족 한정 키(`가족|꼬리`) 465개, 서로 다름 465 | MATCH |
| E2 | cases:3 | JSON `ids` 전체 465개, 중복 0 | MATCH |
| E3 | cases:9-11 | JSON 가족별 길이 13개 = 문서 가족 수 13개 | MATCH |
| E4 | cases:9-12 | JSON `totals` 276/120/69, `total` 465 | MATCH |
| E5 | (문서 규칙 없음) | JSON 465개 모두 단위 접두 `GSP01A-`·`GSP01B-`·`GSP01C-`를 단위와 맞게 쓴다 | MATCH |
| E6 | 문서 산식 vs JSON | 접두를 뗀 꼬리 문자열 집합이 9개 가족(G2A 168, G2B 90, G2C 10, T1 75, L 13, C16P 8, O1 35, G05 12, S1 14)에서 정확히 같다 | MATCH |
| E7 | cases:166·:104 | LT 꼬리의 번호 집합 = LT-01~08, C16W 3개 | MATCH |
| E8 | cases:101 | T2 묶음별 개수(Q1 3, Q2 3, Q3 2, Q4 2, Q4S 2, Q7 2, Q8 3, QG 2, Q1S 1, Q9 1) = JSON | MATCH |
| E9 | r1 :161-167, cases:116 | Q1·Q2 D{N,A,E}, Q3 D{N,E}, Q4·Q4S {ok, fail}, Q7 {inventory, pending} = JSON | MATCH |
| E10 | cases:65 | JSON G2S: seed 4개 × kind 2 = 8, 모두 길이 8, 모두 X1~X4를 지킴, seed마다 (fact, 시작)이 하나로 고정 | MATCH |
| E11 | cases:70 | JSON G2S 사건열에 추상 모델을 적용하면 재선택 행은 seed 303의 stt·summary 2행뿐(`sB.R.sB`) | MATCH |
| E12 | cases:20 | JSON에 R1·R1c·Q5·Q6 ID 0 | MATCH |
| E13 | cases:190, pA report:58 | `G05-FIX2-0000`은 `ids`에 없고 `reused_existing.c`에만 있다. r3 G05 12행의 A0×NOT_FOUND는 새 행 `GSP01C-G05-A0-NOTFOUND`이고, FIX2-0000은 같은 warning 사실의 기존 회귀로 분모 밖이다. cases:189-194의 다른 회귀(G05-FIX1-0006~0008, G05-FIX2-0001~0003, QT-S3-01~08, G04-U2·U5·U7)도 JSON 465개와 겹치지 않는다(E5의 접두로 보아 이름공간이 다름) | MATCH |
| E14 | cases:3·:15 | r2 JSON과 r3 JSON의 바이트가 같다 | MATCH |
| U1 | cases:3·:23-26, r1 :57·:86·:120·:155 | r3 문서에는 ID 규칙이 없다. 문서화된 규칙은 r1 형식(`GSP01-G2A-…`, `GSP01-G2B-…`, `GSP01-O1-…`, `GSP01-RO2-T1-…`)뿐이다. JSON은 `GSP01A/B/C-` 접두를 쓰고, T2는 `GSP01B-Q1-N`처럼 `RO2-T2` 토큰이 없다. G2C·T2·LT·C16P·C16W·G05·S1 꼬리 형식은 JSON에만 있다. 그래서 "문서에 적힌 ID 규칙으로 465가 유일한가"는 r3 문서만으로 판정할 수 없다. 문서 산식의 분할 라벨로 만든 키로는 유일하다(E1) | UNDETERMINED |
| U2 | cases:26 | G2S seed별 사건열, Q8의 3분할 이름, T2·LT·C16W 꼬리 이름은 문서가 스스로 "JSON·작성자 스크립트에만 있다"고 적었다. 이 4가족은 구조(개수·축·제외 규칙)만 대조했고 집합 동일성은 문서에서 유도할 수 없다 | UNDETERMINED |

## 4. 변이 산술

### 4.1 합계와 추적

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| F1 | r1 :229·:233-256, root-eval:52 | r1 필수 표 24(MG 6 + R05 2 + MO 7 + MC 2 + M 7), 선택 15(MG5·MG8, MO-6·MO-9, R05x, MC-3, M4~M7, M9, M12·M13·M14·M16), 합 39 | MATCH |
| F2 | decisions-r1 GD-22, cases:53 | 24 ∪ {M4, M5, M6, M7, M9} = 29 | MATCH |
| F3 | pA report:60, contract:53 | 29 − {M1, M2, M9} = 26, 단위별 a 6, b 11, c 9 | MATCH |
| F4 | cases:47-50, decisions-r2 GD-22a | r3 필수 집합 = 26 ∪ {MG10, MG11}(집합 동등) | MATCH |
| F5 | cases:47-50, contract:53·:55 | a 6 + b 11 + c 11 = 28, 중복 0 | MATCH |
| F6 | cases:48 | b 11 = MC 2(MC-1·MC-2) + M 9(M3·M4·M5·M6·M7·M8·M10·M11·M15) | MATCH |
| F7 | cases:49·:195 | c 11 = R05 2 + MO 7(MO-1~5, MO-7, MO-8) + MG10 + MG11 | MATCH |
| F8 | cases:53 | 29 + 2 = 31 = 28 + 3 | MATCH |
| F9 | r2/cases:39-41, cases:48-50, contract:53·:288 | r2 GD-22a 후보 12(b M17~M24 8 + c MG10·MG11·MO-12·MLT-1 4) − {MG10, MG11} = 10(b 8, c MO-12·MLT-1 2), 집합으로도 같음 | MATCH |
| F10 | contract:288, pA report:60 | 모두 채택 시 28 + 10 = 38 = 26 + 12 | MATCH |
| F11 | cases:47-51 | 필수 28·권고 10·선택 13(a MG5·MG8·MG9, b M6b·MC-3·M12·M13·M14·M16, c MO-6·MO-9·R05x·MLT-3)·OBS1-FIX 대응 3은 서로소. 이름 전체 54 = r1 39 + 새 15(MG9, M6b, MLT-3, MG10, MG11, M17~M24, MO-12, MLT-1) | MATCH |
| F12 | r1 :229 vs cases:47-51 | r1 선택 15의 r3 행방: MG5·MG8→a 선택, MO-6·MO-9·R05x→c 선택, MC-3·M12·M13·M14·M16→b 선택, M4~M7→b 필수, M9→OBS1-FIX 대응. 유실 0 | MATCH |
| F13 | cases:48·:155, unit-b:130 | 복원 5개(MC-3·M12·M13·M14·M16)는 모두 b 선택에만 있고 필수·권고 목록에 없다. contract에는 언급이 없어 충돌도 없다. 정의 인용 r1 `research/warning.md:370`(MC-3)·`readmodel.md:327-331`(M12~M16, 330은 M15)이 실제 행과 맞다 | MATCH |

### 4.2 검출 행과 분모

검출 행을 문서가 이름 붙인 41개 변이에 대해, 그 행이 문서 산식의 465 집합 안에 있는지 셌다(F14). 나머지 13개는 아래 U4·U5와 OBS1-FIX 대응 3이다(F14b).

| 변이 | 검출 행(문서 근거) | 분모 안 행 |
| --- | --- | --- |
| **MG10**(필수) | G05-A1(cases:195), C-O6 기대는 alert 중 NOT_FOUND·대기(행 없음) 결과(contract:265) | G05 A1 6행 존재. 기대가 명시된 `G05-A1-NOTFOUND`, `G05-A1-PENDING-NOROW` 포함 |
| **MG11**(필수) | S1-EXPORTED(cases:195) | `S1-EXPORTED-A0`, `S1-EXPORTED-A1` |
| MG1·MG2·MG4·MG7 | r1 :233·:234·:236·:238 G2A(sX·P·T 직후), MG7은 G2B도 | G2A·G2B 안 해당 행 존재 |
| MG3·MG6 | r1 :235·:237 G2B(MG6은 같은 문맥 행) | G2B, `-same`·`-P-origin` 행 존재 |
| R05b·R05d | r1 :239·:240 | `G05-A1-PENDING-NOROW`, `G05-A1-NOTFOUND` |
| MO-1~MO-5, MO-7, MO-8 | r1 :241-247(O1 A1·A2 / 전 행 / A0 / A3 / K1 / K1×F3·F4 / F1) | O1 안 각 부분집합 존재 |
| MC-1·MC-2 | r1 :248·:249 | C16P 8, C16W 3 |
| M3 | r1 :252 R2·Q1, cases:119 Q1S | T1-R2 15, Q1, Q1S |
| M5 | cases:145 R7·R8·R9의 X7 | R7-X7×{A,P,E}, R8-X7-N, R9-X7×{A,P} 6행 |
| M8·M10·M11·M15 | r1 :253-256 Q4 / R2·R3 / L05 / L08·L09 | 존재 |
| M17~M24(권고) | cases:147-154 L13 / L12 / L06·L11 / QG / Q8 / Q8 복구·확정 / Q9 / Q1·Q4 | 존재 |
| MO-12·MLT-1(권고) | cases:197 K1×F2 / LT-02 | `O1-K1-A0-F2`·`-A1-F2`, LT-02 |
| MG9(선택) | cases:90 G2B E2·E3×ECR×T·D 6행 | A5의 6행 |
| M6b·MC-3·M12·M13·M14(선택) | cases:155 R6-XO / C16W 완료 직후 / L04 / L 행 / L 행 | 존재 |

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| F14 | 위 표의 각 근거 | 41개 변이의 검출 행 집합이 모두 비어 있지 않고 465 집합의 부분집합이다 | MATCH |
| F14b | cases:47-51 | DET 41 + 행 미기재 필수 3(U4) + 행 미기재 선택 7(U5) + OBS1-FIX 대응 3 = 54, 대칭차 0 | MATCH |
| F15a | r1 :233-256, r1 `readmodel.md`:319-324 | 판정 29 전부에 r1 검출 가족이 있다(M4 Q1, M5 R7·R8·R9 X7, M6 R6, M7 R7, M9 Q6은 r1 조사에만 있음) | MATCH |
| F15 | cases:53, contract:173-176 | 검출 가족이 모두 r3 b에서 빠진 가족({R1, R1c, Q5, Q6})에 속하는 필수 변이를 계산하면 {M1, M2, M9}뿐이다. 그래서 OBS1-FIX 대응 3(contract:181-183)이 산술로 닫힌다 | MATCH |
| U4 | cases:145, r1 `readmodel.md`:319·:321·:322 | 필수 M4·M6·M7은 r3 문서에 의미만 있고 검출 행이 없다. r1 cases §7에도 없다(r1에서는 선택이었음). r1 조사는 M4→Q1·O-c, M6→R6·O-f, M7→R7·O-f라고 적었고, 그 가족은 r3 분모에 있다. 다만 M4의 r3 의미는 "AP-1 동기 load 실패 분기 초기화"라서, r1의 Q1이 지금도 맞는 검출 행인지(R4가 더 직접적인지)는 문서로 정할 수 없다 | UNDETERMINED |
| U5 | cases:47-49·:155·:198 | 선택 M16(r1 조사 :331 "L8 + R2-O1 연계"), MO-6(r1 warning.md:361 K2), MO-9(:364), R05x, MG5(g02b.md:327), MG8(:330)은 r3 문서에 검출 행이 없다. MLT-3의 검출 행 QT-S3-03/04는 분모 밖 QTIMER 기존 회귀다. 모두 선택이라 필수 산술에는 영향이 없다 | UNDETERMINED |

## 5. RV-02 분류 집계

행 단위 분류는 계약 §2.1(contract:78-95)의 문장과 계약이 출처로 든 조사 표(`rv02-receipt.md`:110-134 b, :145-163 c)를 손으로 옮겼다. 계약의 r3 변경은 하나 반영했다. 조사에서 "설계 확인"이던 Q1S를 r3가 C(직접 요구)로 바꾼 것이다(contract:95).

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| G1 | contract:92 | b 120행 분류: 창 없음 = C16P 8. 예외 E = Q1 3 + Q2 3 + Q3 2 + Q7 2 = 10. 직접 C = R8 3 + R10 6 + Q4S 2 + Q8 3 + L12 1 + Q1S 1 = 16. 나머지 P 86. 창 112 = 120 − 8, 영수증 필요 102 = C 16 + P 86 = 112 − 10 | MATCH |
| G2 | contract:93 | c 69행: 창 없음 0, E = LT-07·LT-08 2, C = O1-K1 14 + LT-06 1 + G05 12 + S1 10 = 37, P 30. 창 69, 영수증 필요 67 = 69 − 2 | MATCH |
| G3 | contract:92 | 직접 16 구성의 각 수가 가족 산식(R8 3×1, R10 3×2, Q4S 2, Q8 3, L12 1, Q1S 1)과 같다 | MATCH |
| G4 | contract:93 | O1-K1 = 12 + 2 = 14, LT-06 1, G05 전 12, S1 C = REFUSAL·REFUSAL-SYNC·RECOVERED·FINALIZED·EXPORTED × {A0, A1} = 10(DEVICES·STARTED는 P) | MATCH |
| G5 | contract:81, cases:40·:135·:188 | 예외 행 b Q1·Q2·Q3·Q7 = 3+3+2+2 = 10, c LT-07·LT-08 = 2 | MATCH |
| G6 | contract:80, cases:39·:134 | T1에서 D=N인 행을 세면 28 = R2-N 5 + R3 6 + R4 4 + R5 6 + R6-N 4 + R8 3. R10(D "—")과 R6-XO(D=A)는 들지 않는다 | MATCH |
| G7 | contract:99 | 최소 37 − 2(EXPORTED×2가 schema 2 아닐 때 P) = 35, 최대 37 + 1(LT-03 성공 경로가 RECOVERED·FINALIZED·EXPORTED이면 C) = 38. 근거는 조사 :150·:163 | MATCH |
| G8 | contract:100 | 예외 10 + Q4 늦은 실패 1 + Q4S 늦은 실패 1(r1 :164 {늦은 정상, 늦은 실패}, cases:116 B 성공·실패) = 12, 영수증 필요 112 − 12 = 100 | MATCH |
| G9 | contract:92·:95 vs 조사:174 | 조사 §3.3 b 영수증 필요 101·C 15·설계 확인 1(Q1S) → Q1S를 C로 옮기면 102·16 | MATCH |
| U3 | contract:93 | 계약·cases는 "S1 10"의 개수만 적고, 어느 경로 5개가 직접 요구인지 적지 않았다. G4는 조사 :157-163의 C 표시로만 재현된다. r3 문서만으로는 S1 10의 구성을 판정할 수 없다 | UNDETERMINED |

## 6. 부가 산술(요청 밖, 같은 문서의 수치)

| ID | 문서 근거 | 내 계산식 | 결과 |
| --- | --- | --- | --- |
| H1 | cases:108-111, r1 :179-186 | frames×100÷rate(센티초): L05 봉인 1440 + 현재 960 → L06 3+2 = 0.05, HEAD(previous 0) 0.02, L11 3 + (960+480)→3 = 0.06, L13 480 → 0.01, M17 3 + 1 = 0.04 | MATCH |
| H2 | cases:113 | 1440/48000, 960/48000, 480/48000, 882/44100이 모두 0.01초의 정수배라 셋째 자리 5가 없다 | MATCH |
| H3 | contract:19-30 | hunk(−469,2 +469,3 / −474,0 +476,2 / −1482 +1485,4 / −1487 +1493,2) 누적 이동: 471~474 +1, 475~1481 +3, 1483~1486 +6, 1488~ +7 | MATCH |
| H4 | contract:66·:238-249 | 1457→1460, 1189→1192, 478→481, 530→533, 561→564, 807→810, 899→902, 971→974, 997→1000 | MATCH |

## 7. 관찰(집계에 넣지 않음)

1. **"세대 불변 전이를 모두 제외"의 문구(cases:73).** 문서 값 160·784는 "pend=0에서 현재 선택을 다시 고르는 전이"만 뺀 값이다(A12). 그런데 r1 추상 모델(cases-draft:63)에서는 P→origin(pend=1, X=origin)도 세대를 바꾸지 않는다. 이것까지 빼면 G2A 152, L=3 704다. 산술은 맞지만, 문구를 "현재 선택 재선택 전이를 모두 제외하면"으로 좁히면 오독이 없어진다.
2. **RV-02 범위 기술에서 빠진 결과(contract:97-100).**
   - b 예외를 12로 만들면 Q4S 늦은 실패가 C에서 E로 옮겨 가므로 b 직접 요구가 15가 된다. 계약은 이 값을 적지 않았다.
   - 참고로 조사는 다른 가능성도 적었다. Q7을 주입으로 구현하면 b 예외가 8이 되고(:124), LT-08에서 `:542`·`:1466` 부분만 떼면 c 예외가 1이 된다(:154). 다만 계약은 §2.1 4항에서 Q7·LT-08을 예외로 고정했으므로 열린 선택이 아니다.
3. **M1 검출 행의 r1 출처 차이.** r1 cases §7(cases-draft:250)은 M1의 검출 행을 "R1, Q6"으로 적었다. r1 조사(`readmodel.md:316`)는 "T1 R1, Q1(E)"로 적었다. r3 cases:53의 "M1·M2·M9는 검출 행이 모두 b에서 빠졌다"는 cases §7을 따른 것이다. 조사 쪽을 따르면 Q1-E(`GSP01B-Q1-E`)가 b에 남아 있다. RV-01 대응은 root가 수락했으므로 산술에는 영향이 없다. OBS1-FIX tree에서 b의 Q1-E가 M1도 죽이는지는 미확인이다.
4. **ID 규칙의 이전 목록 누락(U1 관련).** cases:23-26의 "함께 옮길 정의(A3)"에 ID 형식이 없다. `docs/testing` 문서로 옮길 때 가족별 ID 형식(단위 접두 `GSP01A/B/C-`, T2·LT·C16W·G05·S1 꼬리)을 함께 적어야 문서만으로 ID를 재현할 수 있다.
5. **재계산 인용.** contract:95와 cases:22는 작성자 세션 하위 에이전트의 `r3/recount.md`("79항목 모두 일치")를 독립 재계산으로 인용한다. 그 파일 1행과 같다. 이 문서는 그것과 별개의 재계산이다.

## 8. 작성자 `r3/recount.md`와의 차이(계산을 모두 끝낸 뒤 비교)

- **결론 수치는 같다.** 분모(가족·단위·합계), r1 대비 증감, 대안(872·980·1169·1040·1148·1337, 재선택 제외 160·784), 필수 28·권고 10·OBS1-FIX 3·판정 29·38, RV-02 합계(112·102·16·10·8 / 69·67·37·2)와 범위(35~38, 최대 12)가 모두 같다.
- **항목 수 차이.** recount.md는 79항목이 MATCH이고 UNDETERMINED가 없다. 이 문서는 74 MATCH와 5 UNDETERMINED다. 나눔 단위가 다르다. recount.md가 §5 A3·A4에서 "모호한 정의"로 적은 것을 나는 U1~U3로 셌다.
- **recount.md가 최종 r3보다 먼저다.** 파일 시각은 08:45이고 r3 cases.md·contract.md는 08:52다.
  - recount.md:127의 "선택 변이 a 3, b 1(M6b), c 4, 모두 8"은 최종 cases:48과 다르다. 최종본은 복원 5개를 포함해 b 6, 합 13이다. 필수·권고 산술에는 영향이 없다.
  - recount.md A1(response 교차 참조), A5(선택 5개 유실), A6(980·1169 미기재)은 최종본에 반영됐다(cases:19, :155, :21·:68).
  - A2(재선택 공백)는 cases:69-73에, A3(정의 자립성)은 cases:23-26에, A4(구현 선택 범위)는 contract:97-100에 반영됐다.
- **recount.md가 확인하지 못했다고 적은 것.** recount.md:181은 JSON의 r2 바이트 동일과 r2 cases 본문을 확인하지 않았다고 적었다. 나는 둘 다 확인했다. sha256이 같고, 가족 표 행이 같으며, 차이는 변이 합계 행뿐이다(E14, §1 끝).
- **ID 대조 범위.** recount.md는 G2A·T1·O1만 튜플로 대조하고 나머지 가족은 수만 맞췄다(:180). 나는 9개 가족의 꼬리 문자열 집합을 정확히 대조하고(E6), 4개 가족은 구조로 대조했다(E7~E11).
- **recount.md에 없고 여기만 있는 것.**
  - 검출 행의 분모 존재와 54개 완결성(F14·F14b), 검출 가족이 빠진 필수 변이 계산(F15)
  - r1 선택 15의 행방(F12), 이름 전체 54(F11)
  - L 손계산(H1·H2), QTIMER 행 이동(H3·H4)
  - §7의 관찰 1~4
- **recount.md에만 있는 것.**
  - X5 대안(19/92/444, 736): r3 문서의 주장이 아니어서 다시 세지 않았다.
  - "G2B T·D 행 전체 18": 3 × 2 × 3 = 18로 같다.

## 9. 확인하지 못한 것

- 시험·변이 실행은 0이다. 이름 붙은 검출 행이 실제로 그 변이를 죽이는지는 확인하지 않았다.
- RV-02의 C·P·E 표시가 제품 코드에서 사실인지(영수증 요구 메서드 호출 여부)는 확인하지 않았다. 조사 표와 계약 문장을 그대로 썼다.
- G2S의 seed→사건열 생성 절차는 문서에 없어 재현하지 못했다. JSON 사건열이 규칙을 지키는지만 확인했다(E10·E11).
- OBS1-FIX 쪽 X1·X2·X4·X5·X7의 검출 근거(`gs-p01-obs1-fix/case-space.md`)는 읽지 않았다. M1·M2·M9 대응은 contract:179-185와 decisions-r2 RV-01의 문자열 대조만 했다.
- `root-eval/eval.md`, `r3/factcheck*.md`, `r3/response.md`, `r3/report.md`는 정독하지 않았다. 변이 정의와 복원 5개 언급만 grep으로 확인했다.
- QTIMER 행은 hunk 산술만 확인했고 소스 행 내용은 보지 않았다.
