FACTCHECK_B: MISMATCH 3 / NOT_FOUND 0 / OVERSTATED 1 / MATCH 77

대상: `work/fragments/cases-r3-additions.md`, `work/cases-replacements-r3.json`(C1~C8 new), `work/fragments/rows-r3-new.txt`, `work/fragments/status-u1u2-r3.txt`. 대조 기준은 sources.md §1의 원 기록(S01~S38)과 지정 원 기록 위치다. 대조자는 하위 에이전트이며 읽기와 hash·junit·coverage 집계 계산만 했다. 시험 실행, 제품 import, 공유 파일 쓰기는 하지 않았다. 이 파일 밖에는 아무것도 쓰지 않았다.

사전 확인: C7 new에서 머리 문단 뒤 부분은 `cases-r3-additions.md`와 byte가 같다(9296자). C1~C8의 old 문자열은 모두 final `cases-u2.md`에 정확히 1회씩 나온다. 그래서 아래 cases-r3-additions.md 행 번호의 판정은 C7 new에도 그대로 적용된다.

## 1. 문제 항목

| # | 조각 파일 | 문장 일부 | 판정 | 원 기록 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| B-01 | `rows-r3-new.txt`:1 (D05-D06-U2-ROLE-CHANGE, 4번째 셀) | `2026-12-22T13:52Z RESUME·14:05Z 배정` | MISMATCH | `build/d06-onboarding/assign-r1-sent.jsonl` 4개 항목의 `at`은 `2026-12-22T13:56:48.45Z`~`13:56:49.46Z`다(p9 항목 `13:56:49.463929Z`). fleet-events.log 334행에는 `14:05Z`라고 적혀 있지만, 336행 `RCY CORRECTION`이 "time labels on the two previous lines were estimates: ASSIGN actually sent 13:56:49Z"로 정정했다. 이 행은 자기가 인용한 assign-r1-sent.jsonl과도 어긋난다. sources.md의 작성 시점 hash `837fa3f3c83d…`는 로그 앞 335행의 hash와 같다. 따라서 336행 정정은 초안 작성 뒤에 붙었다. | `…13:52Z RESUME·13:56Z 배정(fleet 334행 14:05Z 표기는 336행에서 추정치로 정정)`으로 고친다. 또는 시각을 assign-r1-sent.jsonl의 `at`만 인용한다. |
| B-02 | `cases-r3-additions.md`:7 (= C7 new, FIX-R6-CONT 행) | `` `test_seal_phases.py`는 적응하지 않고 제품이 정상 append 연결0을 복원(07:28Z) `` | MISMATCH(귀속·시각) | 07:28Z는 root가 U2-AM3를 결정한 시각이다(`amendment-am3.json` `"at": "2026-12-03T07:28Z"`, decision의 test_seal_phases 항목 "Product must restore 0 SQLite connections…"; fleet 299행). FIX-R6-CONT 보고 `d384bcf5`는 BLOCKED이고 연결0을 복원하지 않았다. 해당 보고 1행과 14행은 "native connect1… 판단 필요"라고 적었다. 실제 복원은 FIX-R6-AM3 `1989d81d` 13행("append당 SQLite 연결 0을 복원")에 있고, fleet 303행 09:51Z 판정에서 확인된다. | `…제품이 정상 append 연결0을 복원하도록 판정(07:28Z), 복원은 FIX-R6-AM3`처럼 판정과 실행을 나눈다. |
| B-03 | `cases-r3-additions.md`:6 (= C7 new, FIX-R6 R6-CAP01 → U2-AM2 행) | `I09/I10 손 profile을 F5·free=5−qsize로, I11 warm 대기 조건을 식에서 다시 유도` | MISMATCH(귀속, 경미) | FIX-R6 보고 `76c7bfca` 1행은 "제품·시험·gate 변경과 새 실행0"이고, 92행은 R6 실행 전부 NOT_RUN이라고 적었다. 재유도는 AM2 조건(`amendment-am2.json` conditions[1] "Re-derive any hand values that depend on F (free = F - qsize, I11 4 s limit accounting)")에 따라 FIX-R6-CONT `d384bcf5` 34행("I09/I10 손 profile은 F5, free=5−qsize로 바꾸고 I11 warm 대기 조건도 qsize5에서 free0으로 손 유도")이 수행했다. | `AM2 조건에 따라 FIX-R6-CONT에서 I09/I10 손 profile을…다시 유도`처럼 행위 주체를 FIX-R6-CONT로 명시한다. |
| B-04 | `rows-r3-new.txt`:1 (D05-D06-U2-ROLE-CHANGE, 상태 셀 RECORDED) | `D06으로 p8/p9/pA/pB가 새 Claude 세션, r7 pB·문서 r3 초안 p9·문서 검토 p8` | OVERSTATED(경미) | r7 pB와 문서 r3 초안 p9는 실제로 배정됐다(fleet 334행, assign-r1-sent.jsonl). p8의 실제 배정은 D06-WATCHDOG-CHECK-R1(fleet 334행)과 D06-WATCHDOG-CHECK-R2·GS-P01-REAUDIT·G09a-LEGACY-REMAINDER-SURVEY(fleet 337행)다. 문서 r3 검토는 예정 역할로만 기록돼 있다(`d06-onboarding/sent.jsonl` "예정 역할: 문서 검토", `orchestrator-current.json`:247 next "review p9 U2 docs r3 draft", `next-wave-survey.md`:301). | `…문서 검토 p8(예정)`으로 쓴다. 같은 내용의 C1 "검토 p8"과 PUBLISH 행 "→p8 문서 검토→"는 순서·역할 서술이라 그대로 둬도 된다. |

## 2. MATCH 항목 요약

| # | 주장 | 근거 파일:행 |
| --- | --- | --- |
| 1 | QA-R1 `2878875155f5…`, p9(이전 Codex 세션, D04 시기) | `g04-f3-hold-u2-qa/report-r1.md`:3; hash 재계산 일치; fleet 294~295 |
| 2 | QA-R1 31,328 = 24,834 PASS/6,150 FAIL/344 ERROR/skip0 | report-r1.md:62,70; fleet 295 |
| 3 | QA-R1 coverage jobs/storage/content FAIL | report-r1.md:150~157 |
| 4 | I10 `PERFORMANCE_FIFO_INSUFFICIENT` 필요5≤4 실패, 지정 명령 1회·수정/재실행0 | report-r1.md:5,89,111 |
| 5 | FIX-R6 `76c7bfca…`: R6-CAP01, F 부족을 clamp하지 않고 지시된 지점에서 정지 | fix-r6-cont/prior-submission/report.md:1,9~11 |
| 6 | root AM2 `SEAL_CAPACITY` 4→5, 2026-12-03T07:14Z, 식/Δ1.5/r 무clamp 불변 | amendment-am2.json at·decision; fleet 297 |
| 7 | FIX-R6-CONT `d384bcf5…`: memory 단일 연결·monotonic 결속·Job lock 아래 검사·RAM health/literal·timeout 복원 | fix-r6-am3/prior-submission/report.md:22~27 |
| 8 | 외부 시험 4파일 9 FAIL(1+4+3+1) 중 3파일 관측 적응 채택(AM3), seal_phases 적응 안 함 | 같은 보고:11~14; amendment-am3.json decision |
| 9 | FIX-R6-AM3 `1989d81d…`: 정확22, AM3P-01 D 예약 누락 수정, 31328=31200/126/0/skip2 | fix-r7/prior-submission/report.md:1,7,10,27 |
| 10 | root AM3-R01~R06 원인별 판정 09:51Z | fleet 303 |
| 11 | FIX-R7 `8af243c4…`: 원126+L21 한정 127 PASS, 31323 PASS/3 FAIL/skip2, storage 92.66/85.20 FAIL | fix-r8/prior-submission/report.md:1,38, 뒷부분 storage 줄 |
| 12 | R7-FULL-01·R7-THREAD-01·R7-COV-01 OPEN, R7-DEAD-01 채택 10:20Z | 같은 보고 표 R7-FULL-01~DEAD-01; decision-r7-dead-01.json at; fleet 305~306 |
| 13 | FIX-R8 `8c68a040…`: dead code 삭제 적용, prefix 3,737 PASS, GS02 writer primary 미재현, GS11-X-UI 비동기 close의 thread | fix-r8/report.md:3,9,19,29; fleet 308 |
| 14 | AM4 13:09Z: R8SCOPE01 close ACK 관측(23파일)·R8HAND01·R8DIAG01 | amendment-am4.json; fleet 308 |
| 15 | FIX-R9 `b53792a0…`: AM4 적용, UI close ACK 보강4 PASS, 정적3·wheel PASS, R9HAND02 원 FAIL 보존·root 채택 13:47Z | fix-r9/report.md:3,7~9,23; fleet 310 |
| 16 | FIX-R9-CONT `071a881b…` REVIEW_READY, 31328=31326/0/0/skip2, coverage7 PASS(storage 95.6460/90.1001), GS02 OPEN-UNREPRODUCED | fix-r9-cont/report.md:1,13,31,59 |
| 17 | R8HAND01 = CAS 앞 BASE domain `ValidationError('HEALTH_EVENT_CONFLICT')` | amendment-am4.json R8HAND01; fix-r8/report.md:10 |
| 18 | R9HAND02 = BASE `capture_health.py:133~136` `HEALTH_UNREADABLE`, 21−10=11≠lost10, 별도 유효8행 CAS StateConflict(pB r5 대조), 추가 정정0 | fix-r9/report.md:7; recheck-r5.md:29; fix-r9-cont/report.md:3; fleet 310 |
| 19 | 외부 4파일의 BASE test 함수·decorator·ID 동일, 관측 지점만 바뀜(pB r5) | recheck-r5.md:27 |
| 20 | r5 `5fbec379…` U2P-R-05 S2: 영향13모듈 CRLF 4385 중 1 FAIL, 한정8 7/1, `Cannot verify writer deletion intent`→SEALER_FAILED→INTERRUPTED/v2/g3·chunk0·stop 거부 | recheck-r5.md:1,5~9,38~39, 모듈표 13행 |
| 21 | root 15:29Z 판정(일시 불확실은 녹음 중단 금지, 실제 target intent는 거부) | fleet 314 |
| 22 | FIX-R10 `5f4f1093…`: RetryWriteObservation, GS02 20 PASS, 89 LF/CRLF, 31326/skip2·coverage PASS, register-names-cut-r2 1 FAIL(REG01), R10OBS01 1ns 제외 | fix-r10/report.md:1,11,13,21~27,31,43~55 |
| 23 | FIX-R11 `10a74d7c…`: REG01(16:40Z 판정), permit code5, capture 3회/10ms, register 4cut×3회/10ms, child loan, 호출점45 | fix-r11/report.md:7,9,11,15,21; fleet 316 |
| 24 | FIX-R11: R11P01·R11OBS02 원 FAIL 보존, 31326/skip2, storage 95.6897/90.1940, GS02 20행 3회 PASS, REVIEW_READY | fix-r11/report.md:1,42~48,54,64,71 |
| 25 | r6 `381ee677…`: 05 원인 정정 확인(GS02 24회 `_fail`0), 셋째 사본 7/8, tick `chunks('rec')` `StateConflict('SESSION_OPERATION_IN_PROGRESS')` | recheck-r6.md:5~9,35~37 |
| 26 | root 20:07Z: GS02 계약 유지, try-only 경합은 '미확정' 아님 | fleet 320 |
| 27 | FIX-R12 `0c25954c…`: active post-COMMIT fence+drain ACK 원인 반례, 1ms·추가≤1000·원1초 재시도, before-contention 4 FAIL 보존, R12-ACK01 필요로 BLOCKED | fix-r12/report.md:1,7,17,21 |
| 28 | FIX-R13 `e2594b7b…`: L21 named subtrace6, pB GS02 raw `7f23da58…` 3사본×8 24 PASS, 89 LF/CRLF 각 84/5(L14·P10·P13·P14·D08) | fix-r13/report.md:13,17~24,49; `7f23da58…`=recheck-r6-evidence/execution-pins.json `original_GS02_actual_CRLF_sha256` |
| 29 | R13HAND01 2026-12-06T12:01Z(root) | decision-r13-hand01.json at (fleet 324는 12:02Z 기록) |
| 30 | R12-ACK01: 별도 readonly R committed snapshot, drain ACK 불요, fence 유지, 제어·쓰기·admission·fence 해제는 엄격 규칙 유지 | decision-r12-ack01.json verdict·conditions |
| 31 | R13HAND01 ①~④ 귀결, 입력·ID·분모·다른 손 값·GS02 불변 | decision-r13-hand01.json verdict·limits |
| 32 | pA가 Codex 한도로 FIX-R14 미착수 → root D05 직접 작성(fleet 2026-12-08T06:32Z), 자기 최종 승인0, 비작성자 검토 r7 | fleet 326,328~329,334; fix-r14/report.md:3; fix-r15/report.md:3 |
| 33 | FIX-R14 `f53517790657…`: 제품 src 변경0, 시험 3파일 기대만 | fix-r14/report.md:7~13 |
| 34 | R14 기대 변경표 7행(L14, P10/13/14, P10 negative 4분리, case10·P13, `_r12_entry_wait_case`, D08 공개·전역, `_load_publish_hand` 45639/`1a12f783…`→48690/`7ab6a6c4…`)과 조항 번호 | fix-r14/report.md:21~31; 45639/1a12f783=fix-r12/report.md:48 |
| 35 | R14 중간 실패3(five-lf-r1 수집 ERROR1, five-lf-r2 D08 1, d08-lf-r3 1) 새 label 재실행, 89 LF/CRLF, GS02 24 PASS | fix-r14/report.md:39~47 |
| 36 | R14 정확23 QA tree `958beea0…`, 31311/17, storage branch 89.10%(1741/1954) FAIL, wheel PASS, BLOCKED | fix-r14/report.md:1,49~54; qa.json tree·pytest tail; coverage.json 직접 집계 1741/1954=89.0993% |
| 37 | FIX-R15 `63b7af5f…`(현재 raw 그대로), `test_library_db_lanes.py` 하나 +260/−0 | fix-r15/report.md:7,11; hash 재계산 |
| 38 | `_r15_query_only_branches`, plain(차등)/fence library 비교, 다룬 경로 목록(#1~10, 7b·7c 대응) | fix-r15/report.md:17~36 |
| 39 | 새 ID·분모(86+3) 변화0, 엄격 기대 약화0, L21 LF 3회·89 LF/CRLF PASS | fix-r15/report.md:17,38,44~46 |
| 40 | R15 QA tree `00665b74…`, 정적3, 31323/5, storage 95.71/90.12=1761/1954, all 93.95/87.61, offline wheel | fix-r15/report.md:52~56; qa.json; coverage-budgets.stdout.log; coverage.json 직접 집계 1761/1954=90.1228% |
| 41 | R14 17·R15 5 FAIL 같은 원인, senv 타이머 정지, 5초 감사·30초 영수증, HISTORY_UNAVAILABLE | fix-r15/report.md:59~63; test-g16s-audit-01/report.md:7 |
| 42 | 첫 실패 S 누적 R14 29.93초·R15 29.92초 | fix-r15/report.md:64; 독립 junit 집계 R14 S-156 29.93, R15 S-176 29.92 |
| 43 | 수명 단축 6초 BASE 원 26 FAIL, BASE 수정 180, U2 수정 180, 8초 U2 원 78 FAIL | fix-r15/report.md:69~73; test-g16s-audit-01/report.md:28~32 |
| 44 | BASE부터 있던 fixture 결함, U2 정확성 회귀 아님, 약 2.5배 | fix-r15/report.md:61 |
| 45 | TEST-G16S-AUDIT-01 `cfaf44a9…`: `_request_history()`, 응답 전달 대기 뒤 READY 단언, S180·파일 263 node 불변 | test-g16s-audit-01/report.md:18~19 |
| 46 | 정확1 QA tree `2239303c…`, 31239 passed, coverage7 PASS, wheel PASS | test-g16s-audit-01/qa-exact1-r1/qa.json; report.md:41~48 |
| 47 | U2P-PERF-01 S 누적 7.0~11.9 / 20.6~22.7 / 32.4·30.2초(부하 섞임) | fix-r15/report.md:77~79. 독립 junit 집계는 exact8 10회+exact4 1회 7.00~11.85, U2 QA-R1~R11 7회 20.58~22.72, R14/R15 32.44/30.21 |
| 48 | cProfile S180 BASE 11.8/U2 34.9초, `_DatabaseIdentity.read` 30,424회·누적16.3초, 정확성 결함 아님 | fix-r15/report.md:80~83 |
| 49 | r5 M01~M06 이름·첫 실패·KILLED | recheck-r5.md:62~69 |
| 50 | r6 M01~M05 이름·첫 실패·판정(M02 hang/timeout으로 세지 않음, M04 MASKED) | recheck-r6.md:65~71 |
| 51 | r5 control6/target6 call FAIL 6 KILLED, r6 control5 4 KILLED/1 MASKED, M04 독립 보호에 가림 보존, 변이 성공이 GS02 실패를 덮지 않음 | recheck-r5.md:60,71; recheck-r6.md:11,63,73 |
| 52 | 현재 상태: R15 PENDING, U2P-R-01~04 CLOSED, 05는 r6 OPEN 집계 밖(r6 OPEN S2 1=06) | fix-r15/report.md:1; recheck-r6.md:1,5 |
| 53 | C1 정확23=runtime7+시험12+문서4, 의존 TEST-G16S-AUDIT-01 시험1·사례 문서1, 정확25 QA 별도 | fix-r15/report.md:1,3; test-g16s-audit-01/report.md:11~14 |
| 54 | C1 구현 ①~④·R1~R13 pA, R14·R15 root(D05) | fix-r12/report.md:3; fix-r13/report.md:3; fix-r14/report.md:3; fix-r15/report.md:3; fleet 322,324,329 |
| 55 | C1 pB r1~r6 D04 Codex(r1 2026-12-03, D04는 2026-12-02 시행), r7 D06 Claude; p9 final 이전 Codex·r3 D06 Claude; 공개 root | fleet 44,259~320,290~291,334; D06 지시문:14,19 |
| 56 | C1 같은 모델 검토는 D06 예외, 인간 전문가·실장비 대체 안 함 | D06 지시문:21; assign-r1-sent.jsonl p9 항목 ② |
| 57 | C1 `fix-r15/candidate/` 19파일, report 전체 hash `63b7af5f…`, FIX-R5 15파일·`f706ed4e…` 이력 입력 | candidate 파일 수 19 직접 확인; S22·S09 hash 재계산 |
| 58 | C2 seal FIFO만 AM2로 4→5 | amendment-am2.json decision |
| 59 | C3 19→AM3(외부 시험3)·AM4(외부 시험1 close ACK)→23파일, seal_phases 적응0·제품 연결0 복원 | amendment-am3.json scope; amendment-am4.json R8SCOPE01; fix-r7/prior-submission/report.md:13 |
| 60 | C8 후속 작업자(D06 전 세션 Claude) | D06 지시문:19 |
| 61 | C4·C5 R5를 이력 표현으로 바꿈(수치 변경 없음) | fix-r6-cont/prior-submission/report.md:92(R5 결과는 역사) |
| 62 | C6 r5 행: 손6+native-debt2 8 PASS, 89 LF/CRLF, 4385 중 4384/1, GS02 8 중 7/1, 변이6 KILLED, 원01~04 CLOSED·새05 S2, 전체·coverage·wheel 미실행 | recheck-r5.md:1,3,35~39,60,113(미실시) |
| 63 | C6 r6 행: 손12+native-debt2 14 PASS, GS02 24회 중 23/1, 89 LF/CRLF, 영향14모듈 3068 PASS, 4K/1M, 05 정정 확인·새06 S2, 전체·coverage·wheel 미실행 | recheck-r6.md:1,5,34~40,63,96 |
| 64 | C7 머리 문단: r4 `e8a49128…` 전체 hash, root 후보15 인수, QA-R1 실패 뒤 R6~R15 | S29 hash 재계산; fleet 295~296 |
| 65 | D05-D06 행(B-01·B-04 부분 제외): D05/D06 경로, 06:32Z R14 root 인수, 13:52Z RESUME, R14/R15/TEST-G16S root 직접 작성·자기 승인0, 세션 단위 독립성·같은 pane 다른 세션 표기, D06 예외·대체0 | fleet 328,329,333; D05 지시문:17; D06 지시문:14,21; test-g16s-audit-01/report.md:3; assign-r1-sent.jsonl p9 항목 ①② |
| 66 | ROOT-DECISIONS 행: hash 접두 6개(bc49535c·61f38e0b·ecf079c4·e6564d48·460dd1b7·986ef0c0), 내용, fleet 판정 AM3-R01~R06/R9HAND02/REG01/try-only, 분모 86+3 불변 | S01~S06 재계산; 각 json; fleet 303,310,316,320 |
| 67 | QA-R1 행: report `28788751`·I10 profile `f0529196`, 수치, 1회 실행, R6~R15 출발점 | S07·S08 재계산; report-r1.md |
| 68 | IMPLEMENTATION 행: 작성자 구분, hash 사슬 f706ed4e→071a881b→10a74d7c→e2594b7b→f5351779→63b7af5f, candidate/19, PENDING_R15, R15 QA 수치, R6~R14 BLOCKED/REVIEW_READY 이력 | S09·S16·S18·S20~S22 재계산; 각 보고 1행 |
| 69 | PRODUCT-REVIEW 행: r1~r6 hash 사슬, r5/r6 판정·변이 수, r7 범위(R12/R13 query-only·R14/R15 적응·U2P-PERF-01) | S26~S31 재계산; fix-r15/report.md:94; assign-r1-sent.jsonl pB 항목 |
| 70 | U2P-PERF-01 행: 비작성자 검토·root(PM) 판단, 수치 | fix-r15/report.md:76~83 |
| 71 | PUBLISH 행: 정확23, 의존 단위(시험1+사례 문서1), TEST-G16S 선공개 가능, OPEN_S2 유지 | fix-r15/report.md:86; test-g16s-audit-01/report.md:9~14 |
| 72 | 행 형식: 7행 모두 셀5·파이프6, 코드 span 안 파이프0, CR0 | 기계 점검 |
| 73 | 상태 칸 U1-U2-PROGRESS: R5 인수(r4)→QA-R1 FAIL→R6~R15, AM2~AM4·결정 3건, r5/r6 새 S2, 정확23/86+3, R14·R15 root | 위 근거 종합; 파이프0·한 줄 |
| 74 | `[r7 판정 대기]`는 아직 없는 r7 판정 자리에만 쓰임 | `recheck-r7.md` 없음(`recheck-r7-evidence/`만 생성 중) |
| 75 | `[정확25 QA 결과 대기]`는 미완료 QA 자리에만 쓰임 | `fix-r15/qa-exact25-r1/qa.json`에 정적3 단계만 있고 pytest·coverage·wheel 결과 없음 |
| 76 | 자리표시 개수: cases r7 5/q25 1, assignments r7 5/q25 2 | sources.md §3과 일치(additions 3+C6 2, rows 4+status 1) |
| 77 | sources.md §1 hash: S01~S33·S35·S36 파일 raw SHA256 재계산 전부 일치(S20 = 현재 `implementation/report.md`도 같음) | 직접 계산 |

## 3. 참고(조각 밖이거나 판정에 넣지 않은 관찰)

- sources.md S32 비고는 "첫 줄 PENDING 미갱신"이라고 적었다. 그러나 hash `cfaf44a9…`인 `test-g16s-audit-01/report.md`의 첫 줄은 `**REVIEW_READY — TEST-G16S-AUDIT-01 / 작성자 게이트 통과…`다. fleet 333행 "TEST-G16S-AUDIT-01 author gate PASS"도 이와 같다. 조각 4개는 이 단위의 상태 토큰을 쓰지 않아 판정에는 넣지 않았다. sources.md 비고는 정정이 필요하다.
- sources.md S34의 작성 시점 hash `837fa3f3c83d…`는 fleet 로그 앞 335행의 hash와 같다. 현재 로그는 337행이며 hash는 `483012d8…`다. 336행이 B-01의 정정 근거다.
- pB r7 배정 메시지(assign-r1-sent.jsonl 1번째 항목)에는 "이 네 보고서(fix-r12·r13·r14·r15)의 작성자는 root입니다"라고 적혀 있다. fix-r12/r13 보고 3행과 fleet 322·324행은 작성자를 pA로 적는다. 조각은 보고서를 따라 R1~R13을 pA로 적었으므로 맞다. 이 불일치는 root가 r7 검토자에게 정정할지 판단할 사항이다.
- U2P-PERF-01의 "U2 이전 exact8 QA 11회"는 원 보고 문구와 같다(MATCH). 독립 집계에서 junit이 있는 exact8 QA는 10회였다(D26 exact8-r1 폴더는 비어 있음). G04-F3-CI-FIX exact4-r1(8.93초)을 더하면 11회가 되고, 범위 7.00~11.85초는 그대로다. 표기를 정밀하게 하려면 "U2 이전 정확 tree QA 11회"가 낫다.
- PRODUCT-REVIEW 행 상태 셀의 첫 토큰이 자리표시 `[r7 판정 대기]`다. 다른 행처럼 대문자 토큰이 아니므로 r7 반영 때 반드시 토큰으로 바꿔야 한다. 현재 사실은 "r6 CHANGES_REQUESTED, r7 진행 중"이다.
- U2P-PERF-01의 수용 판단 주체는 원 보고 83행 기준으로 "비작성자 검토와 PM"이다. cases 49행은 `[r7 판정 대기]`만 적었다. 행 표는 "비작성자 검토·root 판단"으로 둘 다 적었다. 틀린 것은 아니나 cases에도 root 판단을 덧붙이면 일관된다.

## 4. 확인하지 못한 범위

- `boundary-u2.md`와 `review-preface.md`는 이 대조 범위 밖이라 보지 않았다.
- S37 후보 파일별 hash와 §4의 AST 집계(best_effort 4·none 11 등)는 다시 계산하지 않았다. 후보 파일이 19개인지만 확인했다.
- final 조각(`cases-u2.md` 1~136행)에서 C1~C8이 바꾸지 않은 문장은 새 문장이 아니므로 다시 대조하지 않았다.
- 원 보고 안의 수치(예: profile 값, 수명 단축 기제 시험 결과, cProfile 수치)는 보고 원문과의 일치만 확인했다. raw 증거까지 내려가 다시 계산한 것은 R14/R15 storage branch 분자·분모와 G16-S 구간 누적 시간(junit 19개)뿐이다. cProfile·수명 단축 기제·GS02 반복의 원 실행 자료는 다시 집계하지 않았다.
- r5·r6 변이의 원 실행 증거(recheck-r5/r6-evidence)는 열지 않았다. 판정은 재확인 보고 원문 기준이다.
- 정확25 QA는 진행 중이고 recheck-r7은 아직 없다. 자리표시가 가리키는 결과는 이 대조 시점(2026-12-22 23:2x KST)에 존재하지 않았다.
