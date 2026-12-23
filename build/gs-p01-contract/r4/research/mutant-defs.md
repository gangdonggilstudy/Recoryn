MUTANT_DEFS: FOUND 51 / NOT_FOUND 0

(필수 28/28, 선택 13/13, 권고 10/10. 정의를 찾지 못한 변이는 0개다. 다만 선택 MO-9와 MLT-3는 정의는 있지만 r3 ID 안에 검출 행이 없다. §4 참고)

# GS-P01 r4 조사: 변이 정의·검출 행과 case ID 형식(R3PB-03 입력)

- 작성: rcy-claude-p9 세션의 정적 조사 하위 에이전트다. 쓴 파일은 이 파일과 `mutant_defs_calc.py` 둘이다. 시험·변이·제품 코드는 실행하지 않았다. Python은 JSON 읽기에만 썼다.
- 목적: pB 재확인 R3PB-03(`r3-review-pb/report.md:65-68`)이 빠졌다고 지적한 두 정의를 단위별 표로 모은다. 하나는 (1) 가족별 case ID 형식이고, 다른 하나는 (2) 필수 변이의 정의와 검출 행이다. 이 표를 `docs/testing/gs-p01{a,b,c}-*-cases.md`에 그대로 옮기면 oracle을 그 문서 안에서 닫을 수 있다.
- 정의 우선순위: r3 문서 > r2 문서 > r1 문서다. M3(정확 일치), M4(AP-1 위치), M5(동기 guard 한정)는 r3 `cases.md:145`의 정의를 쓴다. 그 근거는 r2 `research/unit-b.md:448-450`이다. MO-2·MO-5는 r2 `research/unit-c.md`가 다시 정의했으므로 r2 정의를 쓴다.
- 표기
  - "원문": 출처 문서의 검출 행 표기를 그대로 옮긴 것이다.
  - [대응]: r1·r2 행 이름을 r3 ID로 옮긴 것이다(§0 대응표).
  - [추론]: 내가 r3 계약 조항에서 끌어낸 것이다. 실행으로 확인하지 않았다.
- 행 수: `mutant_defs_calc.py`가 `case-ids-r3.json`의 465 ID에 정규식을 적용해 센 값이다. 인용한 패턴은 모두 1개 이상의 r3 ID와 맞았다(스크립트 assert).
- "후보 행"은 그 변이와 관련된 사건·축을 가진 행 전체를 뜻한다. 그 행이 모두 변이를 죽인다는 보장은 아니다. 판별을 확신할 수 있는 행은 "대표"로 따로 적었다.

입력(raw sha256 앞 16자리):

| 파일 | sha256 |
| --- | --- |
| `r3/cases.md` | `5ba43021fe8fad36` |
| `r3/contract.md` | `07015d90e3a51dac` |
| `r3/work/case-ids-r3.json` | `04c24b88b2d84f7f` |
| `r3/factcheck.md` | `65ae21abb0968316` |
| `r3-review-pb/report.md` | `6742f4d5dde11b7a` |
| `r2/cases.md` | `ece0b701cce99ef2` |
| `r2/response.md` | `c5d1ea7dd59315f8` |
| `r2/research/unit-b.md` | `f743531e2c8ae451` |
| `r2/research/unit-c.md` | `58335d3850a38f6f` |
| `cases-draft.md`(r1) | `9db1d73adb93c1b1` |
| `research/g02b.md` | `e709bdc6a64cdc47` |
| `research/readmodel.md` | `83c093c30e20fa40` |
| `research/warning.md` | `f53ba8b36034dec1` |
| `root-eval/eval.md` | `71b7e3acd6d3edac` |

경로는 모두 `build/gs-p01-contract/` 기준이다. 아래 표의 "출처" 열도 같은 기준의 `파일:행`이다.

## 0. r1·r2 행 이름 → r3 ID 대응

| 원 표기(출처) | r3 ID | 비고 |
| --- | --- | --- |
| g02b "Tier A·B·C"(`research/g02b.md:269`·`:289`·`:301`) | G2A·G2B·G2C | Tier A = 사건열, B = 오류 수명, C = view 상태 |
| r1 `GSP01-G2A-{kind}-{F}-{I}-{e1.e2}`(`cases-draft.md:57`) | `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}` | 접두만 `GSP01A-`로 바뀜 |
| r1 `GSP01-G2B-{E}-{O}-{kind}-{Cx}`(`cases-draft.md:86`) | `GSP01A-G2B-{err}-{order}-{kind}-{cx}` | O는 `ERCR`(E·R·Cx·R)·`ECR`(E·Cx·R)이다. 같은 선택 재선택은 `sN-same`·`sA-same`, P→origin은 `P-origin`으로 쓴다 |
| r1 `GSP01-RO2-T1-{R}-{X}-{D}`(`cases-draft.md:155`), r2 `GSP01B-T1-R{n}-X{n}-{D}`(`r2/research/unit-b.md:415`) | `GSP01B-T1-{read}-{exc}-{rec}` | R10은 r2 `R10-{RECOVER,FINALIZE}-X{n}` 순서에서 `GSP01B-T1-R10-{X}-{recover,finalize}` 순서로 바뀜 |
| r1 RO2T2 Q1~Q7(`cases-draft.md:157-167`), r2 `GSP01B-T2-Q{n}-…`(`r2/research/unit-b.md:418`) | `GSP01B-Q{n}-…` | **r3 ID에는 `T2`가 없다**(가족 이름만 T2) |
| r2 `GSP01B-T2-E-HEALTH`·`E-RECOVER`·`E-FINALIZE`(`r2/research/unit-b.md:137`·`:142`·`:143`) | `GSP01B-Q8-track-health-detail`·`-review-details-recover`·`-review-details-finalize` | r3 "Q8 명시 상세 경쟁 3" |
| r2 `G-CLOSING`·`G-DESTROYED`(`r2/research/unit-b.md:386`) | `GSP01B-QG-closing-requested`·`GSP01B-QG-destroyed` | |
| r2 `Q1S-N`·`Q9-A`(`r2/research/unit-b.md:387-388`) | `GSP01B-Q1S-same-selection-failure`·`GSP01B-Q9-stop-while-selection-read-pending` | |
| r2 `Q4S-{LATEOK,LATEFAIL}`, r1 Q4 | `GSP01B-Q4S-directory-only-{late-ok,late-fail}`, `GSP01B-Q4-resB-resC-{late-ok,late-fail}` | |
| readmodel L1~L12(`research/readmodel.md:190-201`), r1 L01~L12(`cases-draft.md:175-186`) | `GSP01B-L01`~`GSP01B-L12`(+ r2 새 행 `GSP01B-L13`) | 번호와 의미가 같다 |
| r2 `C16P-S{0,1}A{0,1}F{0,1}`, `C16W-{PAUSED,TICK,RESUMED}`(`r2/research/unit-b.md:420`). warning "(c) 순수 함수 행, 실제 창 행" | `GSP01B-C16P-sf{0,1}-ack{0,1}-fail{0,1}`, `GSP01B-C16W-{after-pause,next-tick,after-resume}` | S=storage_failed, A=ack_pending, F=failure |
| r1 `GSP01-O1-{K}-{A}-{F}`(`cases-draft.md:120`) | `GSP01C-O1-{K}-{A}-{F}` | |
| r1 `GSP01-G05-A1-NOTFOUND`·`-A1-NOROW`·`-A0-NOROW`(`cases-draft.md:96-98`). warning "G05R-07 신규 1·2·3"(`research/warning.md:322-324`) | 신규 1 → `GSP01C-G05-A1-NOTFOUND`, 신규 2 → `GSP01C-G05-A1-PENDING-NOROW`, 신규 3(대조) → `GSP01C-G05-A0-PENDING-NOROW` | r1 재사용 행 G05-FIX2-0000은 r3 `GSP01C-G05-A0-NOTFOUND`와 같은 사실이다(`r3/cases.md:190`) |

## 1. 필수 변이 28

규칙(`r3/cases.md:54`, `cases-draft.md:229`): 변이는 소유 사본에서 한 번에 하나씩 적용한다. import·수집 오류·timeout은 INVALID다. 기록 항목은 정상·변이 명령, 소스 hash, 실패 node, case ID다.

### 1.a 단위 a — GS-P01a(`src/recoryn/ui/privacy.py`) 필수 6

| 변이 | 한 줄 정의(무엇을 어떻게 바꾸나) | 검출 행 원문 | r3 검출 ID(후보 행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MG1 | `select_session`에 새로 넣는 status 갱신(선택 세대 변경 시 CHECKING 쓰기)을 지운다. 그러면 status가 이전 문맥 사실로 남는다 | G2A(sX 직후) / Tier A의 sX 직후 | 첫 사건이 sX인 G2A `GSP01A-G2A-*-*-{N0,A1}-s{A,B,N}.*` 80행. X4 때문에 첫 sX는 늘 선택 변경이다. 대표 `GSP01A-G2A-stt-F1-A1-sB.R` | C-G1(`r3/contract.md:148`) | `cases-draft.md:233`, `research/g02b.md:323` |
| MG2 | `selection_pending`에 새로 넣는 status 갱신(PENDING 정확 문구 쓰기)을 지운다 | G2A(P 직후) | P를 포함한 G2A 64행. 대표 `GSP01A-G2A-stt-F1-A1-P.R` | C-G2(`r3/contract.md:149`) | `cases-draft.md:234`, `research/g02b.md:324` |
| MG3 | 선택 세대가 바뀔 때 `_status_errors[kind]`를 지우는 문장을 지운다 | G2B / Tier B의 sA·sB·sN(변경) | `GSP01A-G2B-*-*-*-{sA,sB,sN}` 24행(E1: sA·sB, E2·E3: sB·sN). 대표 `GSP01A-G2B-E1-ERCR-stt-sA` | C-G3(`r3/contract.md:150`) | `cases-draft.md:235`, `research/g02b.md:325` |
| MG4 | 범위·데이터 종류 콤보(T·D) 변경 때 하는 캐시 view 무효화(`_views.pop`)를 지운다 | G2A(T 직후 " / 만료 ") | T를 포함한 G2A 72행. 대표는 fresh ACTIVE에서 T가 오는 `GSP01A-G2A-stt-F1-A1-T.R`(T 직후 scope_info에 " / 만료 " 없음, status CHECKING) | C-G4(`r3/contract.md:152`) | `cases-draft.md:236`, `research/g02b.md:326` |
| MG6 | 새 status 쓰기(선택·pending·T 경로)가 오류 우선을 무시한다. `_status_errors`가 있어도 사실·범주 문구를 쓴다 | G2B 같은 문맥 행 + 기존 GS05 | `GSP01A-G2B-*-*-*-{sN-same,sA-same,P-origin}` 24행(기대는 "유지"). 대표 `GSP01A-G2B-E2-ERCR-stt-sA-same`. 회귀: `test_privacy_ui.py:237-239`, GS05-S/U/V/T | C-G3·C-G6(`r3/contract.md:150`·`:154`) | `cases-draft.md:237`, `research/g02b.md:328` |
| MG7 | T 처리에서 `_changed`를 호출한다. 그러면 `invalidate_kind`에 이어 다음 `read_view`의 `revoke_pending`이 grant를 철회한다 | G2A/G2B의 "T 뒤 grant 유지" | T를 포함한 G2A 72행 + G2B Cx=T 12행. 대표 `GSP01A-G2A-stt-F2-A1-T.R`(LIBRARY active가 응답 뒤에도 ACTIVE여야 함) | C-G5(`r3/contract.md:153`) | `cases-draft.md:238`, `research/g02b.md:329` |

### 1.b 단위 b — GS-P01b(`src/recoryn/ui/main.py`, MC는 `status.py`) 필수 11

행 번호는 fb6c500 기준이다. QTIMER `4d7b297` 공개 뒤 이동은 `r3/contract.md:21-30`에 있다.

| 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MC-1 | `status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P·C16W / r2 "C16P-S0A0F0, C16W-PAUSED·TICK" | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16W-after-pause`, `GSP01B-C16W-next-tick`(3) | C-16c(`r3/contract.md:228`) | `cases-draft.md:248`, `research/warning.md:368`, `r2/research/unit-b.md:444` |
| MC-2 | `status.py`의 PAUSED 분기를 STOPPING 뒤로 옮기거나 ack_pending보다 앞으로 올린다(**두 변형 가운데 하나를 고정해야 단일 span이 된다**, §4) | C16P 우선순위 8행 / r2 "PAUSED+플래그 행" | `GSP01B-C16P-*`(8). 플래그가 하나 이상 참인 7행이 판별한다 | C-16c | `cases-draft.md:249`, `research/warning.md:369`, `r2/research/unit-b.md:445` |
| M3 | **(r3 정의)** 비동기 선택 읽기의 **실패 적용** 분기에서 details에 안전 문구 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`를 쓰는 setPlainText를 지운다. 그러면 대기 문구나 이전 상세가 남는다. 안전 문구 **정확 일치** 단언이 있어야 대기 문구와 구별된다 | RO2T1 R2·Q1(r1). r2: T1-R2·R3·R5, Q1, Q1S | `GSP01B-T1-R{2,3,5}-*`(27), `GSP01B-Q1-{N,A,E}`(3), `GSP01B-Q1S-same-selection-failure`(1) = 31. 대표 `GSP01B-Q1S-same-selection-failure`(같은 선택에서는 이전 `녹음 상태:`가 남음) | C-R2(`r3/contract.md:220`) | `r3/cases.md:145`·`:140`·`:119`, `r2/research/unit-b.md:448`, `cases-draft.md:252`, `research/readmodel.md:318` |
| M4 | **(r3 정의, AP-1)** 선택 slot의 동기 `ai_bridge.selection`→`content.load` 호출 지점 guard의 **실패 분기**에서 AI 패널 초기화를 지운다. 초기화는 비활성, `panel.session_id=None`, 전사 표·요약·versions 비움이다. AP-2를 채택하면 이 위치의 변이는 동치이므로 위치를 "선택 변경 직후 초기화"로 옮긴다 | Q1, O-c(r1). r2 AP-1: R4·Q1 | `GSP01B-T1-R4-{X1,X2,X5,X7}-N`(4), `GSP01B-Q1-{N,A,E}`(3) = 7 | C-R2, GD-24 AP-1(`r3/contract.md:220`·`:284`) | `r3/cases.md:145`, `r2/research/unit-b.md:449`, `research/readmodel.md:319` |
| M5 | **(r3 정의)** 동기 guard 지점의 except 목록에서 `sqlite3.Error`를 뺀다. 지점은 R7 `_tick` chunks, R8 `_render_sessions` `list_sessions`(C-R9), R9 `pause_resume` get_session이다. worker 안에서는 `Task.run`이 모든 Exception을 잡아 동치이므로 제외한다 | T1 X7 행(r1). r2: R1-X7, R7-X7, R8-X7, R9-X7. R1은 OBS1-FIX로 이관 | `GSP01B-T1-R7-X7-{A,P,E}`, `GSP01B-T1-R8-X7-N`, `GSP01B-T1-R9-X7-{A,P}` = 6 | C-R6·C-R9(`r3/contract.md:223`·`:226`) | `r3/cases.md:145`, `r2/research/unit-b.md:450`, `research/readmodel.md:320` |
| M6 | `_tick`의 `ai_bridge.tick()` 호출을 감싼 격리(안전 집합 except)를 지운다. 예외가 slot 밖으로 나가 excepthook으로 검출된다 | R6, O-f | `GSP01B-T1-R6-{X1,X2,X5,X7}-{N,A}`(8). `GSP01B-T1-R6-XO-A`는 안전 집합 밖 예외라 이 변이와 무관하다 [추론] | C-R4(`r3/contract.md:221`) | `research/readmodel.md:321`, `r2/research/unit-b.md:451` |
| M7 | `_tick`의 `chunks`(fb6c500 `:1436`)가 실패하면 tick의 나머지(captured·미터·삭제 대기)를 return으로 건너뛴다 | R7, O-f. r2: + L11 | `GSP01B-T1-R7-*`(18), `GSP01B-L11`(1) = 19 | C-R4 | `research/readmodel.md:322`, `r2/research/unit-b.md:452` |
| M8 | 비동기 선택 읽기 결과를 적용할 때 세대(또는 선택) 비교를 지운다 | Q4(r1). r2: Q4(중간 관측), Q4S(최종 상태), E-RECOVER·E-FINALIZE | `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`, `GSP01B-Q8-review-details-{recover,finalize}` = 6 | C-R1(`r3/contract.md:215`) | `cases-draft.md:253`, `research/readmodel.md:323`, `r2/research/unit-b.md:453` |
| M10 | 읽기 실패를 빈 chunks·정상 상세로 바꿔 처리한다(worker가 실패 대신 ok DTO를 돌려주는 허용 처리) | RO2T1 R2/R3, O-g(r1). r2: T1-R2·R3·R5, O-b, O-g | `GSP01B-T1-R{2,3,5}-*`(27). O-b(정상 상세 `녹음 상태:` 없음)와 O-g(DB·journal·폴더 hash 불변)로 판정 | C-R2·C-R7(`r3/contract.md:220`·`:224`) | `cases-draft.md:254`, `research/readmodel.md:325`, `r2/research/unit-b.md:455` |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05(r1). r2: L05(0.02 대 0.05), L06, L11 | `GSP01B-L05`, `GSP01B-L06`, `GSP01B-L11` = 3 | C-L(`r3/contract.md:227`) | `cases-draft.md:255`, `research/readmodel.md:326`, `r2/research/unit-b.md:456` |
| M15 | fb6c500 `:1430`(QT `:1433`)의 저장 실패 indicator 문구를 바꾸거나 두 문구의 순서를 바꾼다(**두 변형 가운데 하나를 고정**, §4) | L08·L09 | `GSP01B-L08`, `GSP01B-L09` = 2. 기대 문구는 `cases-draft.md:182-183` | G01BR-12 | `cases-draft.md:256`, `research/readmodel.md:330`, `r2/research/unit-b.md:457` |

참고로 OBS1-FIX 대응 3은 이 표의 28에 넣지 않는다. M1(`_update_controls` 읽기 guard 제거) → X7, M2(조회 실패 때 정지까지 비활성) → X4·X5, M9(operation 시작 예외 때 busy 복구 누락) → X1·X2다. 근거는 `r3/contract.md:181-183`과 `decisions-r2.json` RV-01이다. 내용은 OBS1-FIX r2에서 바뀌었다(R3PB-02).

### 1.c 단위 c — GS-P01c(`src/recoryn/ui/main.py`) 필수 11

행 번호 "H"는 fb6c500, "Q"는 QTIMER `4d7b297`이다.

| 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| R05b | `_delete_result`의 대기·행 없음 분기(H `:1046`, Q `:1049`)에서 결과 호출 `_announce`를 `self.warning.setText(text)` 단독으로 바꾼다 | G05-A1-NOROW(r1). r2: A1-PENDING-NOROW(warning≠alert), A0-PENDING-NOROW(결과 영역 빔) | `GSP01C-G05-A1-PENDING-NOROW`, `GSP01C-G05-A0-PENDING-NOROW` = 2 | C-O6(`r3/contract.md:265`) | `cases-draft.md:239`, `research/warning.md:365`, `r2/research/unit-c.md:342` |
| R05d | NOT_FOUND 분기(H `:1052`, Q `:1055`)를 같은 방식으로 `setText` 단독으로 바꾼다 | G05-A1-NOTFOUND(r1). r2: A1·A0-NOTFOUND | `GSP01C-G05-A1-NOTFOUND`, `GSP01C-G05-A0-NOTFOUND` = 2 | C-O6 | `cases-draft.md:240`, `research/warning.md:366`, `r2/research/unit-c.md:343` |
| MO-1 | `operation()` `failure`의 결과 호출을 HEAD식 직접 `warning.setText`로 되돌린다 | O1 A1·A2 | 원문 범위 `GSP01C-O1-*-{A1,A2}-*` 18행. α-M(C-O4b)에서 K1 삭제 실패는 `failure`를 지나지 않으므로 실제로 판별하는 행은 `GSP01C-O1-{K2,K3,K4}-{A1,A2}-*` 11행이다 [추론]. 대표 `GSP01C-O1-K4-A1-F1` | C-O1·C-O2·C-O4b(`r3/contract.md:259`·`:260`·`:263`) | `cases-draft.md:241`, `research/warning.md:356`, `r2/research/unit-c.md:344` |
| MO-2 | 결과 영역 쓰기를 지운다. r3 C-O6이 단일 helper가 `_announce` 안에서 결과 영역을 먼저 쓴다고 정하므로 H1 위치(`_announce` 안)다 | O1 전 행(r1). r2: O1·G05·S1 전 행 | `GSP01C-O1-*`(35) + `GSP01C-G05-*`(12) + `GSP01C-S1-*`(14) = 61 | C-O1·C-O5·C-O6 | `cases-draft.md:242`, `research/warning.md:357`, `r2/research/unit-c.md:345` |
| MO-3 | `_announce` guard 조건을 뒤집는다(alert 표시 중일 때만 warning에 씀) | O1 A0(r1). r2: 모든 A0 행(warning 빔)과 A1 행(alert 덮임) | `GSP01C-O1-*-{A0,A1}-*` 20행. 같은 `_announce`를 쓰면 G05·S1의 A0·A1 행도 검출한다. 대표 `GSP01C-O1-K4-A0-F1` | C-O2 | `cases-draft.md:243`, `research/warning.md:358`, `r2/research/unit-c.md:346` |
| MO-4 | guard를 `_alert_text is not None` 검사만 남긴다("표시 중" 비교 `warning.text() == _alert_text` 제거). `_alert_text`가 지워지지 않으므로 alert가 영구화된다 | O1 A3 | `GSP01C-O1-K4-A3-{F1,F2,F3,F4}`(4) + `GSP01C-O1-K1-A3-{F1,F3,F4}`(3) = 7 | C-O2 | `cases-draft.md:244`, `research/warning.md:359`, `r2/research/unit-c.md:347` |
| MO-5 | **(r2 정의)** 삭제 실패 분기에서 `_adopt_pending`과 `refresh_sessions()`를 **둘 다** 지운다. 하나만 지우면 다른 하나가 목록을 맞춰 생존한다. 주입은 intent 기록 뒤여야 하고, 대기 목록과 세션 목록을 모두 저장 진실과 대조해야 검출된다 | O1 K1(r1). r2: K1×{A0..A3}×{F3,F4}, α-M이면 F1 포함 | `GSP01C-O1-K1-{A0,A1,A2,A3}-{F1,F3,F4}` = 12. F1은 α-M(GD-09a 권고)일 때만 포함한다 | C-O3(`r3/contract.md:261`) | `cases-draft.md:245`, `research/warning.md:360`, `r2/research/unit-c.md:348`, `r3/cases.md:196` |
| MO-7 | 삭제 이력 code의 정확 일치 매핑(DELETION_HISTORY_UNAVAILABLE·DELETE_HISTORY_CONFLICT 2개)을 지운다 | O1 K1×F3/F4 | `GSP01C-O1-K1-{A0,A1,A2,A3}-{F3,F4}` = 8 | C-O4(`r3/contract.md:262`) | `cases-draft.md:246`, `research/warning.md:362`, `r2/research/unit-c.md:349` |
| MO-8 | 매핑을 넓혀 임의 예외의 `args[0]` 문자열을 code로 통과시킨다 | O1 F1 canary(r1). r2: K1×F1 canary + 기존 `test_desktop_independent.py:456-469` | `GSP01C-O1-K1-{A0,A1,A2,A3}-F1` = 4 | C-O4(canary 노출 0) | `cases-draft.md:247`, `research/warning.md:363`, `r2/research/unit-c.md:350` |
| MG10 | `_announce`가 alert 표시 중이면 결과 영역 쓰기 **전에** return한다(결과 쓰기를 guard 뒤로 옮김) | G05-A1 검출(r3). r2: G05-A1-* 4행(결과 영역 빔). 같은 helper이면 S1-*-A1, O1 A1/A2도 | `GSP01C-G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND}` 4. GD-10a(판정 대기)를 포함하면 `GSP01C-G05-A1-RT-{DONE,FAIL}` 2를 더해 6 | C-O6(`r3/contract.md:265`), GD-10 | `r3/cases.md:195`, `r2/cases.md:172`, `r2/research/unit-c.md:359` |
| MG11 | EXPORTED 결과 lambda(H `:997`, Q `:1000`)를 `self.warning.setText(...)` 직접 쓰기로 되돌린다 | S1-EXPORTED(r3). r2: S1-EXPORTED-A1(warning≠alert), S1-EXPORTED-A0(결과 영역 빔) | `GSP01C-S1-EXPORTED-A1`, `GSP01C-S1-EXPORTED-A0` = 2 | C-O5(`r3/contract.md:264`), GD-11 | `r3/cases.md:195`, `r2/research/unit-c.md:360` |

## 2. 선택 변이 13과 권고 변이 10

### 2.1 선택 13(필수 아님, `r3/cases.md:47-49`·`:90`·`:155`·`:198`)

| 단위 | 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수) | 출처 |
| --- | --- | --- | --- | --- | --- |
| a | MG5 | 같은 선택 재선택(P→origin)에서도 `_status_errors`를 지운다 | D3″=유지일 때 Tier B | `GSP01A-G2B-*-*-*-P-origin`(12) [대응] | `research/g02b.md:327`. r1은 선택 목록에 이름만 있다(`cases-draft.md:229`) |
| a | MG8 | CHECKING 문구에 "전송 불가"를 붙인다 | CHECKING 단어표(B07r 계열) | CHECKING을 기대하는 행. 예: 첫 사건이 sX인 G2A 80행, `GSP01A-G2C-{locked,tmpjournal}-*`(4) [대응] | `research/g02b.md:330`, C-G1·C-G6 |
| a | MG9 | T·D 때 하는 명령 nonce 교체(C-G3b, GD-23 A)를 지운다 | G2B E2·E3 × ECR × T·D 6행 | `GSP01A-G2B-{E2,E3}-ECR-stt-T`, `GSP01A-G2B-{E2,E3}-ECR-summary-{T,D}` = 6 | `r3/cases.md:90`·`:79`, `r3/contract.md:151`, `r3/factcheck.md:35` |
| b | M6b | `_tick` 순서를 HEAD로 되돌린다(`ai_bridge.tick()`을 녹음·alert·indicator·미터 갱신보다 먼저 부름) | R6-XO | `GSP01B-T1-R6-XO-A`(1) | `r3/cases.md:155`, `r2/research/unit-b.md:451`·`:472`, C-R4 |
| b | MC-3 | `main.py:575` `pause_resume.done`에서 `_show_capture_status()` 호출을 지운다 | 실제 창 "완료 직후" 행 | `GSP01B-C16W-after-pause`(1) | `research/warning.md:370`, `r3/cases.md:155` |
| b | M12 | captured 계산에서 chunk rate 대신 첫 트랙 rate를 쓴다 | L4 | `GSP01B-L04`(1) | `research/readmodel.md:327`, `r3/cases.md:155` |
| b | M13 | captured 서식 `:.2f`를 `:.1f`로 바꾼다 | L3·L4(r3 "L 행") | `GSP01B-L03`, `GSP01B-L04`(2) | `research/readmodel.md:328`, `r3/cases.md:155` |
| b | M14 | label의 "(저장 확정과 별개)"를 지운다 | L2~ | `GSP01B-L02`~`L11`, `GSP01B-L13`(11). L01·L12는 `수락된 오디오: 없음`이라 그 문구가 없다 [대응] | `research/readmodel.md:329`, `r3/cases.md:155` |
| b | M16 | `_alert`를 `warning.setText`로 바꾼다(저장 alert 추적 `_alert_text` 상실) | L8 + R2-O1 연계 | `GSP01B-L08`(1) | `research/readmodel.md:331`, `r3/cases.md:155` |
| c | MO-6 | 삭제 실패 재조회를 `fresh_history=True`로 바꾼다. **또는** close 실패에서도 재조회한다. 후자는 `refresh_sessions`가 `_closing_requested`에서 return하므로 동등 변이일 가능성이 크다 | K2 행(재조회 0) | `GSP01C-O1-K2-{A0,A1}-F2`(2) | `research/warning.md:361`, `r2/research/unit-c.md:352`, `root-eval/eval.md:36`(권장) |
| c | MO-9 | (R-B 선택 시) `_show_pending_deletions`가 `deletion_status` note를 지운다 | 실패 + 복원 대기 + tick 뒤 결과 유지 행 | **r3 ID 없음.** r2는 GD-08이 새 label을 채택했으므로 "해당 없음"이라고 했다 | `research/warning.md:364`, `r2/research/unit-c.md:353` |
| c | R05x | `_delete_result` H `:1046`(대기·행 없음)의 문구를 바꾸거나 호출을 지운다 | G05R-07 신규 3(대조) | `GSP01C-G05-A0-PENDING-NOROW` [대응]. 결과 영역까지 보면 `GSP01C-G05-A1-PENDING-NOROW`도 해당한다 [추론] | `research/warning.md:367`·`:324` |
| c | MLT-3 | success 결과 영역 비움의 `a11y.alive(self)` guard를 지운다 | QT-S3-03/04(excepthook) | **GS-P01 ID 밖.** 회귀 `tests/ui/test_desktop_ui.py` QT-S3-03/04를 함께 실행해야 검출된다 | `r3/cases.md:198`, `r2/research/unit-c.md:368`·`:197`·`:216` |

### 2.2 권고 10(GD-22a 판정 대기, `r3/cases.md:146-154`·`:197`, `r3/contract.md:288`)

| 단위 | 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수) | 출처 |
| --- | --- | --- | --- | --- | --- |
| b | M17 | captured 캐시 key 비교를 지운다(마지막 캐시 previous를 key와 무관하게 씀). 기대 0.01, 변이 0.04다. r2 조사 원안 "key에서 session_id 제거"는 동치라서 r2가 다시 정의했다 | L13 | `GSP01B-L13`(1) | `r3/cases.md:147`·`:111`, `r2/response.md:42`, `r2/research/unit-b.md:463` |
| b | M18 | 녹음 소멸(`recording is None`) 때 하는 초기화·캐시 폐기를 생략한다 | L12 | `GSP01B-L12`(1) | `r3/cases.md:148`, `r2/research/unit-b.md:464` |
| b | M19 | busy·읽기 실패 때 previous=0으로 둔다(HEAD 동작) | L06·L11 | `GSP01B-L06`, `GSP01B-L11`(2) | `r3/cases.md:149`, `r2/research/unit-b.md:465` |
| b | M20 | 선택 결과 적용의 `_closing_requested`·alive guard(C-R1c)를 지운다 | QG / r2 G-CLOSING·G-DESTROYED | `GSP01B-QG-closing-requested`, `GSP01B-QG-destroyed`(2) | `r3/cases.md:150`·`:118`, `r2/research/unit-b.md:466` |
| b | M21 | 명시 상세 우선(C-R1d)을 지운다. 선택 결과가 명시 상세 뒤에도 details를 쓴다 | Q8 / r2 E-HEALTH | `GSP01B-Q8-track-health-detail`(1) [대응] | `r3/cases.md:151`, `r2/research/unit-b.md:467`·`:137` |
| b | M22 | 선택 읽기 세대를 선택 변경 때만 올린다(같은 선택 재렌더에서는 올리지 않음) | Q8 복구·확정 / r2 E-RECOVER·E-FINALIZE | `GSP01B-Q8-review-details-{recover,finalize}`(2) | `r3/cases.md:152`, `r2/research/unit-b.md:468`·`:142-143` |
| b | M23 | 선택 읽기를 제어 pool(`self.pool`)에 제출한다 | Q9 | `GSP01B-Q9-stop-while-selection-read-pending`(1) | `r3/cases.md:153`·`:121`, `r2/research/unit-b.md:469` |
| b | M24 | 선택 변경 직후의 대기 문구(C-R1b)를 생략해 이전 상세를 유지한다 | Q1·Q4 즉시 관측(`세션: <이전 id>`) | `GSP01B-Q1-{N,A,E}`, `GSP01B-Q4-resB-resC-{late-ok,late-fail}`(5) | `r3/cases.md:154`, `r2/research/unit-b.md:470` |
| c | MO-12 | α-M의 정확 일치 밖 예외를 모두 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾼다(SAFE 규칙 상실) | K1×F2와 `:691` | `GSP01C-O1-K1-{A0,A1}-F2`(2) + 회귀 `test_desktop_independent.py:691` | `r3/cases.md:197`, `r2/research/unit-c.md:363` |
| c | MLT-1 | success의 결과 영역 비움(C-O7)을 지운다 | LT-02(이전 실패 잔류) | `GSP01C-LT-02-fail-then-silent-success`(1) | `r3/cases.md:197`, `r2/research/unit-c.md:366` |

## 3. case ID 형식(`r3/work/case-ids-r3.json`, 생성 `r3/work/case_ids_r3.py`)

공통 규칙은 다음과 같다.

- 접두는 `GSP01{A,B,C}-`(단위)이고 그 뒤에 가족 토큰이 온다.
- 행 번호는 ID에 넣지 않는다(`r2/research/unit-b.md:411`, `r2/research/unit-c.md:316`).
- 465개 모두 유일하다.
- 각 ID는 아래 형식 중 정확히 하나와 맞는다(스크립트 assert).
- `{a,b}`는 값 집합이다. `*`는 쓰지 않는다.

### 3.a 단위 a(276)

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고·출처 |
| --- | --- | --- | ---: | --- | --- |
| G2A | `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}` | kind {stt, summary}, fact {F1, F2}, start {N0, A1}, e1 {sA, sB, sN, P, T}, e2 {sA, sB, sN, P, T, R} | 168 | `GSP01A-G2A-stt-F1-N0-sA.sB`, `GSP01A-G2A-summary-F2-A1-T.R` | (kind, fact, start)마다 21개다. 알파벳 Σ와 제외 X1~X4는 `cases-draft.md:48-55`에 있다. X4는 문자 그대로 적용한다(`r3/cases.md:69-73`) |
| G2B | `GSP01A-G2B-{err}-{order}-{kind}-{cx}` | err {E1, E2, E3}, order {ERCR, ECR}, kind {stt, summary}. cx는 E1이면 {sA, sB, sN-same, P-origin, T, cfg, refresh}, E2·E3이면 {sB, sN, sA-same, P-origin, T, cfg, refresh}이고, summary는 D를 더한다 | 90 | `GSP01A-G2B-E1-ERCR-stt-sA`, `GSP01A-G2B-E3-ECR-summary-D` | 3 × 2 × (7 + 8) = 90 |
| G2C | `GSP01A-G2C-{view}-{kind}` | view {locked, unavailable, deletedS, deletedL, tmpjournal}, kind {stt, summary} | 10 | `GSP01A-G2C-locked-stt`, `GSP01A-G2C-tmpjournal-summary` | |
| G2S | `GSP01A-G2S-{kind}-{fact}-{start}-s{seed}-{e1}.….{e8}` | kind {stt, summary}, seed {101, 202, 303, 404}. fact와 start는 seed로 정해진다(seed < 300 → F1, 홀수 seed → N0). 사건열은 seed별로 고정이다 | 8 | 아래 목록 | 생성은 `random.Random(seed)`로 Σ에서 길이 8을 뽑고, G2A 제외 규칙을 통과할 때까지 다시 뽑는다(`case_ids_r3.py`). 같은 seed는 두 kind에서 같은 사건열이다 |

G2S 8개 전체 목록:

- `GSP01A-G2S-stt-F1-N0-s101-T.sB.T.sN.P.sA.R.T`
- `GSP01A-G2S-stt-F1-A1-s202-sB.P.R.T.R.T.sB.P`
- `GSP01A-G2S-stt-F2-N0-s303-sA.sB.R.sB.sA.T.T.sN`
- `GSP01A-G2S-stt-F2-A1-s404-T.sB.T.P.sA.T.sB.R`
- `GSP01A-G2S-summary-…`: 위 4개에서 kind만 `summary`로 바꾼 것

### 3.b 단위 b(120)

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고 |
| --- | --- | --- | ---: | --- | --- |
| T1 | ① `GSP01B-T1-{read}-{exc}-{rec}` ② `GSP01B-T1-R10-{exc}-{cb}` ③ `GSP01B-T1-R6-XO-A` | ① read별 (exc, rec)는 R2 {X1,X2,X3,X6,X7}×{N,A,E}, R3 {X1,X2,X3,X4,X6,X7}×{N}, R4 {X1,X2,X5,X7}×{N}, R5 {X1,X2,X3,X4,X6,X7}×{N}, R6 {X1,X2,X5,X7}×{N,A}, R7 {X1,X2,X3,X4,X6,X7}×{A,P,E}, R8 {X1,X6,X7}×{N}, R9 {X1,X2,X6,X7}×{A,P}. ② exc {X1,X2,X3}, cb {recover, finalize} | 68 + 6 + 1 = 75 | `GSP01B-T1-R2-X1-N`, `GSP01B-T1-R10-X3-finalize` | X1~X7과 D 집합의 정의는 `cases-draft.md:139`에 있다. R1·R1c는 없다(OBS1-FIX) |
| T2 | `GSP01B-{row}-{tail}`. **ID에 `T2` 토큰이 없다** | row {Q1, Q2, Q3, Q4, Q4S, Q7, Q8, QG, Q1S, Q9}. 꼬리는 아래 목록과 같다 | 21 | `GSP01B-Q1-N`, `GSP01B-Q9-stop-while-selection-read-pending` | Q5·Q6은 없다(OBS1-FIX) |
| L | `GSP01B-L{nn}` | nn 01~13(두 자리) | 13 | `GSP01B-L01`, `GSP01B-L13` | |
| C16P | `GSP01B-C16P-sf{0,1}-ack{0,1}-fail{0,1}` | sf = storage_failed, ack = ack_pending, fail = failure | 8 | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16P-sf1-ack1-fail1` | |
| C16W | `GSP01B-C16W-{when}` | when {after-pause, next-tick, after-resume} | 3 | `GSP01B-C16W-after-pause`, `GSP01B-C16W-after-resume` | |

T2 21개 전체 목록(꼬리 형식):

- `GSP01B-Q1-{N,A,E}`, `GSP01B-Q2-{N,A,E}`, `GSP01B-Q3-{N,E}`
- `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`
- `GSP01B-Q7-{inventory,pending}`
- `GSP01B-Q8-{track-health-detail,review-details-recover,review-details-finalize}`
- `GSP01B-QG-{closing-requested,destroyed}`
- `GSP01B-Q1S-same-selection-failure`, `GSP01B-Q9-stop-while-selection-read-pending`

### 3.c 단위 c(69)

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고 |
| --- | --- | --- | ---: | --- | --- |
| O1 | `GSP01C-O1-{K}-{A}-{F}` | K4×{A0..A3}×{F1..F4} 16, K1×{A0..A3}×{F1,F3,F4} 12, K1×{A0,A1}×F2 2, K3×{A0,A1,A2}×F2 3, K2×{A0,A1}×F2 2 | 35 | `GSP01C-O1-K4-A0-F1`, `GSP01C-O1-K2-A1-F2` | A·F·K 동치류는 `r3/cases.md:171-174`에 있다 |
| LT | `GSP01C-LT-{nn}-{slug}` | nn 01~08. slug는 번호마다 하나로 고정이다(아래) | 8 | `GSP01C-LT-01-fail-then-next-op-running`, `GSP01C-LT-08-out-of-scope-untouched` | 번호와 서술을 함께 쓴다(`r2/research/unit-c.md:314`) |
| G05 | ① `GSP01C-G05-{A}-{res}` ② `GSP01C-G05-{A}-RT-{rt}` | A {A0, A1}, res {DONE, PENDING-ROW, PENDING-NOROW, NOTFOUND}, rt {DONE, FAIL} | 8 + 4 = 12 | `GSP01C-G05-A0-DONE`, `GSP01C-G05-A1-RT-FAIL` | ②는 GD-10a 재시도 결과다 |
| S1 | `GSP01C-S1-{path}-{A}` | path {DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED}, A {A0, A1} | 14 | `GSP01C-S1-DEVICES-A0`, `GSP01C-S1-EXPORTED-A1` | R3PB-01을 반영하면 `GSP01C-S1-STARTED-A2`가 더해진다(그때 15, c 70) |

LT 8개 전체 목록:

- `GSP01C-LT-01-fail-then-next-op-running`
- `GSP01C-LT-02-fail-then-silent-success`
- `GSP01C-LT-03-fail-then-result-success`
- `GSP01C-LT-04-fail-then-fail`
- `GSP01C-LT-05-result-survives-ticks`
- `GSP01C-LT-06-sync-refusal-replaces`
- `GSP01C-LT-07-power-chain`
- `GSP01C-LT-08-out-of-scope-untouched`

분모 밖 재사용 회귀 행은 `G05-FIX2-0000`이다(JSON `reused_existing.c`).

## 4. 계약에 옮길 때 정할 것(관찰)

1. **단일 span이 아닌 정의 4개.** 아래 정의는 "A 또는 B"라서, 적용 전에 하나를 고정하고 그 변형을 기록해야 한다.
   - 필수: MC-2(STOPPING 뒤 / ack_pending 앞), M15(문구 교체 / 순서 교환)
   - 선택: MO-6(`fresh_history=True` / close 뒤 재조회), R05x(문구 변경 / 호출 제거)
   - MC-2는 "ack_pending 앞" 변형이면 `GSP01B-C16P-sf0-ack1-*`가 판별한다 [추론]. "STOPPING 뒤" 변형은 control_mode=PAUSED 8행에서 차이가 나는지 확인하지 않았다.
2. **M5의 span 수.** R7(`_tick`), R8(`_render_sessions`), R9(`pause_resume`)는 서로 다른 except 절이다.
   - 구현이 안전 집합 tuple 하나를 같이 쓰면 M5는 1 span이다. 그러면 같은 tuple을 쓰는 R4-X7·R6-X7(`GSP01B-T1-R4-X7-N`, `GSP01B-T1-R6-X7-{N,A}`)도 검출 행이 된다.
   - 지점별 except이면 M5는 3 span이다. 그 경우 지점 하나를 고르거나 M5a·M5b·M5c로 나눠야 한다.
   - r3 `cases.md:145`의 "R7·R8·R9의 X7로 한정"은 어느 쪽인지 정하지 않았다.
3. **MO-1 검출 행.** 원문은 "O1 A1·A2"(18행)다. 그런데 r3 C-O4b(`r3/contract.md:263`)는 K1 삭제 실패가 `failure`(C-O1 경로)를 타지 않는다고 정한다. 그러면 K1의 A1·A2 7행은 MO-1을 판별하지 못한다. 실제 검출 행은 K2·K3·K4 11행이다 [추론].
4. **MG3의 ECR 행.** `GSP01A-G2B-{E2,E3}-ECR-*-{sB,sN}` 8행은 판별하지 못할 수 있다 [추론].
   - 이유: 세대를 바꾼 뒤 도착한 worker 응답은 `:1546-1550` 검사에서 버려지므로 오류가 처음부터 서지 않는다.
   - 판별 행: E1의 두 순서, E2·E3의 ERCR
5. **MO-9.** r3는 MO-9를 선택에 두었다(`r3/cases.md:198`). 그러나 정의가 R-B(`deletion_status` note) 전용이다. r2 조사(`r2/research/unit-c.md:353`)는 GD-08이 새 label을 채택했으므로 "해당 없음"이라고 했다. r3 ID에도 검출 행이 없다. 선택 목록에서 빼거나 N/A로 표시해야 한다.
6. **MLT-3.** 검출 행이 GS-P01 ID 밖이다(QT-S3-03/04). 변이를 실행할 때 `tests/ui/test_desktop_ui.py`를 함께 돌려야 한다는 조건을 단위 c 문서에 적어야 한다.
7. **MG10의 RT 2행.** 재시도 결과를 같은 helper로 보내는 것은 GD-10a 권고이며 아직 판정 전이다. 따라서 필수 검출 행은 `GSP01C-G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND}` 4행으로 두고, RT 2행은 판정 뒤에 넣는 것이 안전하다.
8. **R3PB-03 반영 방법.** 이 문서의 §1을 각 단위 문서의 "변이" 절에 넣고, §3의 해당 단위 표와 목록(G2S 8, T2 21, LT 8, C16W 3)을 "case ID 형식" 절에 넣으면 pB가 짚은 두 누락(`r3-review-pb/report.md:66-68`)이 그 문서 안에서 닫힌다. r3 `cases.md:23-26`의 "함께 옮길 정의" 목록에는 다음 둘을 더하면 된다.
   - case ID 형식: 이 파일 §3
   - 필수 변이 정의·검출 행: 이 파일 §1

## 5. 확인 범위와 한계

- 읽은 것
  - r3: `cases.md` 전체, `contract.md` 1~288행
  - r1: `cases-draft.md` 전체
  - r1 조사: `g02b.md:269-345`, `readmodel.md:190-201`·`:300-345`, `warning.md:320-385`
  - r2: `research/unit-b.md:1-40`·`:130-145`·`:386-388`·`:410-480`, `research/unit-c.md:197`·`:216`·`:311-372`, `cases.md`·`response.md`(grep 범위)
  - 기타: `r3/factcheck.md:33-36`, `r3/research/rv02-receipt.md`(grep), `root-eval/eval.md:36`, `r3-review-pb/report.md:36-70`, `case_ids_r3.py`, `case-ids-r3.json`
- 제품 소스(`src/`)는 읽지 않았다. 행 번호(`:1046`, `:1430` 등)는 출처 문서의 인용을 그대로 옮겼다.
- [추론]으로 표시한 판별 여부(MO-1의 K1 제외, MG3 ECR, M6의 XO 무관, MC-2 변형, R05x A1)는 실행하지 않았다. 변이 실행은 0이다.
- 재현 명령: `D:/project/Recoryn/.venv/Scripts/python -I build/gs-p01-contract/r4/research/mutant_defs_calc.py build/gs-p01-contract/r3/work/case-ids-r3.json`. 출력의 첫 줄은 JSON sha256 `04c24b88…`이고 마지막 줄은 `OK all detection patterns match >=1 r3 ID`다.
