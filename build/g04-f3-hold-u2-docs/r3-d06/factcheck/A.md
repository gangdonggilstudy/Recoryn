FACTCHECK_A: MISMATCH 4 / NOT_FOUND 0 / OVERSTATED 3 / MATCH 61

# G04-F3-HOLD-U2-DOCS-R3 사실 대조 A — boundary-u2.md · review-preface.md

대조 시점 2026-12-22 23:2x KST. 대상은 `work/fragments/boundary-u2.md`(134행)과 `work/fragments/review-preface.md`(36행)이다. final(`final/candidate/g04-management-commit-boundary.md`, `final/review-preface.md`)과 diff를 떠서 새로 쓰거나 바뀐 줄을 중심으로 봤다. boundary는 3·9·19·25~28·31·33~35·39~46·54·60~72·80~82·84~97·101·108·118·120·126~134행, preface는 3~5·14·16~20·30~32·34·36행이다. sources.md §1 S01~S33의 raw SHA256은 직접 다시 계산했다. 모두 일치하며 조각에 쓰인 hash 접두도 해당 파일을 가리킨다. 시험·QA·변이는 실행하지 않았다.

## 1. 문제 항목

| # | 조각:행 | 문장 일부 | 판정 | 원 기록 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| 1 | boundary-u2.md:3 | "U2의 현재 제품 후보 FIX-R15(`fix-r15/candidate/` runtime7+시험12)를 설명한다" | OVERSTATED(경미) | root가 제품 후보로 인수한 것은 FIX-R5뿐이다(`final/root-final-intake.json`: product_candidate_accepted, candidate_root `fix-r5/candidate/`). R15는 `fix-r15/report.md:1`에서 PENDING이고 :90에서 "REVIEW_READY가 아니다"라고 쓴다. 같은 조각 L3 뒤쪽과 review-preface.md:34는 "현재 후보의 제품 판정과 root 인수는 [r7 판정 대기]"로 구분해 쓴다. | "U2의 현재 작성 후보 FIX-R15(작성자 상태 PENDING, root 제품 후보 인수 전)"처럼 '제품 후보'를 root 인수 용어와 분리한다. |
| 2 | boundary-u2.md:54 | "FIX-R6은 정확19 QA-R1의 대량 실패를 분류한 뒤 BASE 의미를 복원했다." | MISMATCH(경미, 귀속) | FIX-R6(`fix-r6-cont/prior-submission/report.md` 76c7bfca)는 :1에서 "제품·시험·gate 변경과 새 실행0", :92에서 "후보 source7·시험8은 R5 bytes에서 변경0"이라고 쓴다. :memory:·시계·Job lock·busy_timeout·RAM debt 복원은 FIX-R6-CONT(`fix-r6-am3/prior-submission/report.md` d384bcf5, :20~28)가 했다. `fix-r11/history-summary.md:23`은 둘을 "FIX-R6" 한 행으로 묶는다. | "FIX-R6이 실패를 분류하고(R6-CAP01) FIX-R6-CONT가 BASE 의미를 복원했다." |
| 3 | boundary-u2.md:126 | "손 기대 정정은 root가 채택한 R8HAND01·R9HAND02·R13HAND01뿐이다." | OVERSTATED | (a) U2-AM2가 F에 의존하는 손 값의 재유도를 채택했다(`amendment-am2.json:7` "I09/I10 hand profile F=5", :15 "Re-derive any hand values that depend on F"). 적용 기록은 `fix-r6-am3/prior-submission/report.md:34` "I09/I10 손 profile은 F5, free=5−qsize… I11 warm 대기 조건도 qsize5에서 free0으로 손 유도"다. (b) root는 FIX-R9 판정에서 pA의 새 R8/R9 coverage subtrace의 first-error 정정을 사전 승인했다(`fleet-events.log:310` "pre-approve first-error corrections…"). (c) R6 이전에도 계약 결정①(P10/P13/P14)과 FIX3-OBS01 D08 INTERRUPTED/v2 같은 손 기대 정정이 있다(`history-summary.md:20`). 문장에는 기간 한정도 없다. | 기간을 명시하고 열거한다. 예: "FIX-R6~R15에서 root가 채택한 손 값·기대 정정은 U2-AM2의 F5 손 profile(free=5−qsize·I11 warm 조건), R8HAND01, R9HAND02, FIX-R9의 first-error 사전 승인분, R13HAND01이다." 또는 '뿐이다'를 뺀다. |
| 4 | boundary-u2.md:128 | "5 FAIL(…G16-S-176..180)은 BASE부터 있던 `senv` fixture의 감사 영수증 만료 결함으로 분류됐다." | OVERSTATED(경미, 주체·상태 누락) | 분류한 주체는 작성자 root다(`fix-r15/report.md:3` 작성 rcy-claude04, :61 "결론: …잠복 결함이다"). 의존 단위는 `test-g16s-audit-01/report.md:1`에서 "비작성자 검토 대기"이고, pA TEST-G16S-AUDIT-01-REVIEW-R1은 배정만 됐다(`fleet-events.log:334`, `d06-onboarding/assign-r1-sent.jsonl` #1, 결과 없음). 기제 시험(BASE 6s 26 FAIL, `test-g16s-audit-01/report.md:28`)이라는 근거 자체는 있다. | "작성자(root)가 기제 시험을 근거로 …결함으로 분류했고, 비작성자 검토(pA)는 진행 중이다." |
| 5 | boundary-u2.md:130 | "모듈 단독 cProfile(S 180 case)…" / "정확성 결함으로 분류하지 않았다. …제품 수준에서 받아들일지는 [r7 판정 대기]다." | MISMATCH(경미) | 원문은 `fix-r15/report.md:80` "(S 180 case, 수정 시험)"이다. :83은 "정확성 문제는 아니다. 다만 …비작성자 검토와 PM이 판단할 항목이다"라고 쓴다. r7 배정문(`assign-r1-sent.jsonl` #0 할 일 (4))은 pB에게 "판단 근거를 냅니다. 제품 수정안은 제안만"을 요구한다. 수용 결정은 r7 혼자가 아니라 r7 근거에 PM/root 판단이 더해져야 한다. 분류 주체(root 작성자)도 빠져 있다. | "(S 180 case, 수정 시험)", "작성자(root)는 정확성 결함으로 보지 않았다", "수용 여부는 [r7 판정 대기] 뒤 PM/root가 판단한다." |
| 6 | review-preface.md:5 | "작성자 root(rcy-claude04)와 다른 세션이지만" | MISMATCH | r7의 검토 대상은 R12/R13 제품 변경과 R14/R15 시험 적응이다(`assign-r1-sent.jsonl` #0 할 일 (1)~(3)). R12·R13 작성자는 pA다(`fix-r12/report.md:3` "작성자 w5:pA", `fix-r13/report.md:3` "작성 pA"). root는 R14/R15만 썼다(`fix-r14/report.md:3`, `fix-r15/report.md:3`). 같은 조각 :3과 boundary:3도 "FIX-R1~R13 pA"라고 써서 내부적으로 어긋난다. 참고로 root 배정문 #0의 "이 네 보고서의 작성자는 root입니다"도 원 보고와 다르므로 root에 알릴 필요가 있다. | "검토 대상 작성자(FIX-R12/R13은 pA의 D04 Codex 세션, FIX-R14/R15는 root rcy-claude04)와 다른 세션이지만" |
| 7 | review-preface.md:19 | "…BASE 잠복 fixture 결함으로 분류하고 시험1파일만 고친다." | MISMATCH(경미) | `test-g16s-audit-01/report.md:9~14`는 변경을 "정확 code 1 + 문서 1"로 적는다. `tests/ui/test_device_policy_ui.py` +14/−0과 `docs/testing/g16-device-policy-cases.md` +1(§10.4)이다. `fix-r15/qa-exact25-r1/qa.json` changed 목록에도 g16 문서가 들어 있다. boundary-u2.md:3은 "(시험1·사례 문서1)"로 맞게 썼다. | "시험1파일과 사례 문서1(§10.4 한 항목)만 고친다." |

## 2. MATCH 항목 요약

### boundary-u2.md

| # | 주장 | 근거 파일:행 |
| --- | --- | --- |
| B1 | L3 BASE cf1e561…, 정확 23 = runtime7+시험12+문서4 | `fix-r15/report.md:3`; git HEAD cf1e561 |
| B2 | L3 시험12 = FIX-R5 8 + AM3 관측 적응3 + AM4 관측 적응1 | `amendment-am3.json:13`; `amendment-am4.json` R8SCOPE01 |
| B3 | L3 의존 단위(시험1·사례 문서1), 정확25 QA는 별도 | `test-g16s-audit-01/report.md:9~14,51`; `fix-r15/report.md:93` |
| B4 | L3 작성: 단계①~④·FIX-R1~R13 pA, FIX-R14·R15 root(D05 직접) | `fix-r12/report.md:3`; `fix-r13/report.md:3`; `fix-r14/report.md:3`; `fix-r15/report.md:3`; `fleet-events.log:329` |
| B5 | L3 r1~r6 D04 당시 Codex 세션, r7은 D06에 따라 작성자 아닌 Claude 세션 pB, 같은 모델 검토는 D06 예외로 인간 전문가·실장비 검증을 대체하지 않음 | `D06-2026-12-22-all-claude-sessions.md:4,14,21`; `assign-r1-sent.jsonl` #0 답변 ①②; `fleet-events.log:44,333,334` |
| B6 | L3 p9 final은 이전 Codex 세션, 이 판은 D06 새 Claude 세션, 검토 p8 | `assign-r1-sent.jsonl` #3; `fleet-events.log:266,292`(p8 문서 검토 역할) |
| B7 | L3 FIX-R5 인수 뒤 QA-R1 실패로 R6~R15가 이어졌고 r5·r6은 새 S2로 CHANGES_REQUESTED. [r7 판정 대기]는 정당(`recheck-r7.md` 없음) | `root-final-intake.json`; `report-r1.md:1`; `recheck-r5.md:1,5`; `recheck-r6.md:1,7` |
| B8 | L9 seal FIFO만 AM2로 SEAL_CAPACITY 4→5, 그 밖의 queue 확대 없음 | `amendment-am2.json:7,14`; `fix-r15/candidate/src/recoryn/app/recording.py:39` (=5) |
| B9 | L19 AM3 61f38e0b…: 유효·현재·fence 없는 index의 정상 append 연결0, G15 계약, seal_phases byte 불변, R fallback 조건 | `amendment-am3.json:11`; `fix-r7/prior-submission/report.md:13` |
| B10 | L19 AM3P-01: `_stage_intent` 예약/게시 D 소유 구별, 게시 전 D 예약 누락 | `fix-r7/prior-submission/report.md:10`; `recheck-r5.md:21`; `history-summary.md:24` |
| B11 | L25 FIX-R10이 RetryWriteObservation으로 구분했으나 공개 register_chunk의 결정적 반례 REG01(S2)이 남음 | `fix-r10/report.md:1,3,31`; `fleet-events.log:316` |
| B12 | L25 R11: 원 단일 deadline 안 재관측, COMMIT guard는 body 재실행 없이 read cut만 재관측, 만료 OperationalError/code5/origin=permit | `fix-r11/report.md:7`; `recheck-r6.md:21` |
| B13 | L25 capture 3회/10ms(fence 소유), register 4 cut·cut당 ≤3회/10ms·≤12 names/40ms·target R ≤4·원 deadline, 추가 optimistic budget이며 hard realtime 아님 | `fix-r11/report.md:11,15`; `recheck-r6.md:26` |
| B14 | L25 호출점45, `retry-call-audit.md`(7ee1e771…)에 파일:행·caller·callee·처리 | `fix-r11/report.md:21`; `recheck-r6.md:28,81`; sha256 직접 계산 |
| B15 | L27 child loan·부모 복원·close 대기·proof 범위·새 권위 없음·`.tmp-*` names-only hint 1회·directory 크기 의존 | `fix-r11/report.md:9,11,17`; `recheck-r6.md:20,22,23` |
| B16 | L33 AM2 bc49535c…·2026-12-03T07:14Z, 계기 r=0.542920·E_max=2.063090·F_required=5>4, I10 json f0529196…, R6-CAP01 76c7bfca… | `amendment-am2.json:4,6`; `I10-profile-before-gate.json` samples[1].r=0.5429196; `fix-r6-cont/prior-submission/report.md:52`; `fleet-events.log:297` |
| B17 | L33 식·Δ1.5·r 무clamp·gate 유지 | `amendment-am2.json:7`; `fix-r6-am3/prior-submission/report.md:36` |
| B18 | L33 증분: 서비스당 ChunkWriter 참조1, payload ≤16MiB, handle ≤2, RSS·OS handle peak 미측정 | `fix-r6-am3/prior-submission/report.md:45`; `fix-r6-cont/prior-submission/report.md:88`; `recheck-r5.md:24` |
| B19 | L33 F5는 E_max ≤3.0초까지 식 만족 | `amendment-am2.json:10` (조건 b2/λ1은 `fix-r6-am3/prior-submission/report.md:36`) |
| B20 | L33 seal 경로 최적화 0 | `fix-r6-am3/prior-submission/report.md:34`; `history-summary.md:23` |
| B21 | L35 FIX-R12~R15 보고에 profile 수치 없음 | grep: `fix-r13/report.md:51`(수치 없는 PASS), `fix-r15/report.md:80`(cProfile만) |
| B22 | 표 FIX-R5 4행(0.667342/1.834164, 0.663448/1.852305, 0.657366/1.853351, 0.666506/1.843713, F 2·4/4) | `fix-r6/prior-submission/report.md:77,78,81,82` |
| B23 | 표 FIX-R9-CONT 전체 CRLF I09 0.645093/1.874986 2/5, I10 0.645997/1.876930 4/5 | `fix-r9-cont/report.md:48,49`; `fleet-events.log:312` (E_max≤1.877) |
| B24 | 표 FIX-R11 전체 CRLF I09 0.670789/1.853743 2/5, I10 0.655788/1.868891 4/5 | `fix-r11/report.md:78,79`; `fix-r11/full-result-audit-r2.json` profiles/9·10(전체 q2 실행) |
| B25 | L54 :memory: native 연결1·physical coordinator 없음, `_ensure_open`이 lock 아래, 재조정·등록 시계 결속, busy_timeout은 legacy L, RAM health·literal 복원, pB r5 대조 | `fix-r6-am3/prior-submission/report.md:22~27`; `recheck-r5.md:19,20,23`; `library.py:20,21` |
| B26 | L60 pB r6이 src의 ambient sys.exc_info/sys.exception 0 확인 | `recheck-r6.md:28` |
| B27 | L64 R6-AM3 정확22 CRLF 31328 중 31200 PASS/126 FAIL/2 skip, root 09:51Z 판정, FIX-R7 적용 | `fix-r7/prior-submission/report.md:1,7,27`; `fleet-events.log:303,304` |
| B28 | L66~70 AM3-R01·R02·R03·R05·R04/R06 내용 | `fix-r8/prior-submission/report.md:17~35`; `fix-r7/prior-submission/report.md` 진단 표; `fleet-events.log:303` |
| B29 | L72 R7-DEAD-01 ecf079c4…: `_set_index`·`_indexed_journal`·prefetched=None arm 삭제, 공개 API·fixture·시험·분모·exclude 변경 없음, coverage 분모 감소와 새 도달을 따로 기록 | `decision-r7-dead-01.json:11,14`; `recheck-r5.md:25`; `history-summary.md:26` |
| B30 | L72 R8P-01 dict guard 최소 추가 | `fix-r8/report.md:30`; `history-summary.md:27` |
| B31 | L80 FIX-R3 재시도0, root r6 판정 2026-12-03T20:07Z, R12부터 비capture 진입 root/S try 실패만 ≤1ms 간격·추가 최대1000회·원 1초, 실제 R 오류 등은 재시도 안 함, capture 원 단회 | `history-summary.md:21`; `fleet-events.log:320`; `fix-r12/report.md:17`; `library.py:1733~1755`(range(1001), min(0.001, remaining)) |
| B32 | L82 결정①의 읽기 쪽 귀결은 R13HAND01이 다시 정함 | `decision-r13-hand01.json:7` |
| B33 | L86 U2P-R-06: 3사본×8 = 24회 중 1회, tick `chunks('rec')` StateConflict('SESSION_OPERATION_IN_PROGRESS') | `recheck-r6.md:7,9` |
| B34 | L86 R12 반례: health COMMIT 뒤 peer root 경합 fence stamp1, ACK False×3으로 R 전 거부, R facts version1·RECORDING/v1/g2·삭제 행 없음, pB 자연 발생 건과 소급 동일시 안 함 | `fix-r12/report.md:7,9,11`; `decision-r12-ack01.json:6` |
| B35 | L88 R12-ACK01 460dd1b7… 조항(query-only, ACK 불요, fence 유지, R snapshot 반환, 1초 재시도, 엄격 규칙, capture·GS02 불변) | `decision-r12-ack01.json:7~12`; `fleet-events.log:322` |
| B36 | L90 R13이 get_session/chunks/sessions_page/list_sessions에 결속, proof는 write/control·nested SQL·capture·등록에 들어가지 않음, L14·P10·P13·P14·D08 충돌, R13HAND01 986ef0c0… | `fix-r13/report.md:7,9,17~24`; `decision-r13-hand01.json:6`; `fleet-events.log:324` |
| B37 | L92~95 R13HAND01 ①~④ | `decision-r13-hand01.json:7` |
| B38 | L97 R14: 제품 src 변경0, 입력·ID·분모·엄격 기대 유지 | `fix-r14/report.md:7,33` |
| B39 | L101 FIX-R4 당시 9함수·16지점(best_effort5+none11) | `work/audit-global-policy.json` fix-r5; fix-r5 후보 `library.py` |
| B40 | L108 R14 D08 `query_page_repair_attempts == [0]`, R15 best_effort 4(pending_deletions2·_inventory1·_transaction1), none 11 | `fix-r14/report.md:30`; R15 `library.py` AST: 961/4508/4769/4813 best_effort, none 11지점 |
| B41 | L118 query-only proof는 fence·native 부채를 정리하지 않음, R11 child는 부모 tx·tx_depth·부채 유지 | `decision-r12-ack01.json:7`; `fix-r13/report.md:9`; R15 `library.py:1883` docstring "never clears a fence or grants a write"·:1932 `readonly_snapshot()`(R lane만, native_debt는 `_library_db.py` M/W/L loan 경로에서만 변경); `recheck-r6.md:22` |
| B42 | L120 pB r5·r6도 native-debt 반례2를 byte 그대로 재실행해 PASS | `recheck-r5.md:3`; `recheck-r6.md:5,34` |
| B43 | L126 기능86+감사3, FIX-R6~R15 formal ID·분모 불변, 시험 12 파일명, 외부 적응은 관측 지점만 | `fix-r11/report.md:3`; `fix-r12/report.md:3`; `fix-r13/report.md:3`; `fix-r14/report.md:33`; `fix-r15/report.md:17`; `amendment-am3.json:15`; `amendment-am4.json` R8SCOPE01 |
| B44 | L128 R15 정확23 tree 00665b74…, 정적3 PASS, 31323 PASS/5 FAIL, coverage7 PASS(storage 95.71%·90.12%=1761/1954), wheel PASS | `fix-r15/qa-exact23-r1/qa.json` steps·tree; `qa-exact23-r1/coverage-budgets.stdout.log`; `fix-r15/report.md:52~56` |
| B45 | L128 기제(창 타이머 정지, 5초 감사 중단, 30초 영수증 만료, HISTORY_UNAVAILABLE), 정책·Job 동작·입력·ID·분모 불변, 정확25 = 23+2 | `fix-r15/report.md:54,63,85,93`; `test-g16s-audit-01/report.md:7,19`; `qa-exact25-r1/qa.json` changed 25 |
| B46 | L128 [정확25 QA 결과 대기]는 정당 | `fix-r15/qa-exact25-r1/qa.json`에 ruff·format·mypy만 있고 pytest 없음(clone 23:14 KST 갱신 중); `test-g16s-audit-01/report.md:51` "진행 중" |
| B47 | L130 BASE 11.8초/U2 34.9초, `_DatabaseIdentity.read`(DATABASE_REPLACED 확인) 30,424회·누적 16.3초 | `fix-r15/report.md:80,81` |
| B48 | L134 계보: r4 e8a49128…, r5 5fbec379…(원01~04 CLOSED, R6~R9·AM2~AM4·R7-DEAD-01 대조, 05 S2 GS02 재현), r6 381ee677…(05 원인 정정 확인, REG01 상한·child·permit 확인, 06 S2), r5 K6, r6 K4/MASKED1, M04 MASKED 사유. S01~S33 hash 전부 일치 | `recheck-r5.md:1,3,5,61`; `recheck-r6.md:1,5,7,21~23,63,70`; `fleet-events.log:314,320`; sha256 직접 계산 |

### review-preface.md

| # | 주장 | 근거 파일:행 |
| --- | --- | --- |
| P1 | L3 23파일, 구현 ①~④·R1~R13 pA·R14/R15 root(D05), 역할, r1~r6 서로 다른 후보 hash | `fix-r15/report.md:3`; `recheck-r5.md:3`(입력 071a881b); `recheck-r6.md:3`(입력 10a74d7c) |
| P2 | L5 r1~r6 D04 당시 pB Codex 세션, r7 D06(2026-12-22) 같은 pane 다른 세션 Claude pB, 같은 모델 검토는 D06 예외로 인간 전문가·실장비 대체 아님, 초안 작성자 p9도 같은 pane 다른 세션 | `assign-r1-sent.jsonl` #0·#3 답변 ①②; `D06-…md:14,21`; `fleet-events.log:44,334` |
| P3 | L14 FIX-R5 `fix-r6/prior-submission/report.md` f706ed4e…, seal 04a27072…, `root-final-intake.json` | sha256 직접 계산; `final/root-final-intake.json` |
| P4 | L16 QA-R1 28788751…(p9): 31,328 = 24,834/6,150/344, coverage3 FAIL, I10 FAIL | `g04-f3-hold-u2-qa/report-r1.md:3,62,70,111`; `fix-r6-cont/prior-submission/report.md:15,48`; `fleet-events.log:294,295` |
| P5 | L17 root 개정·결정 6개 hash와 요지, fleet 시각 09:51Z·13:47Z·16:40Z·20:07Z | sha256 직접 계산; 각 JSON; `fleet-events.log:303,310,316,320` |
| P6 | L18 R6~R15 hash 13개, R9-CONT·R11 REVIEW_READY, R14·R15 root, R15 PENDING | sha256 직접 계산; `fleet-events.log:312,318`; `fix-r14/report.md:3`; `fix-r15/report.md:1,3` |
| P7 | L19 TEST-G16S-AUDIT-01 cfaf44a9…(root 작성, raw), R14/R15 UI G16-S 실패를 BASE 잠복 fixture로 분류, 정확1 QA 8a56a460… 31239 passed, 비작성자 검토 pA 별도 배정 | sha256; `test-g16s-audit-01/report.md:3,46`; `qa-exact1-r1/qa.json` pytest tail "31239 passed"; `assign-r1-sent.jsonl` #1; `fleet-events.log:334` |
| P8 | L20 문서1단계 04362291… ACCEPTABLE OPEN0은 당시 후보3건·행·메시지 한정 | `g04-f3-hold-u2-docs-review/report.md` sha256 04362291…; `fleet-events.log:269` |
| P9 | 표 r5 행(CHANGES_REQUESTED, 01~04 CLOSED, R6~R9·AM2/AM3/AM4·R7-DEAD-01 대조, 05 S2 writer 첫 오류→SEALER_FAILED→INTERRUPTED·chunk0·stop 거부, 6 KILLED) | `recheck-r5.md:1,3,5,7,9,61` |
| P10 | 표 r6 행(05 원인 정정 확인, REG01 상한/child/permit, 06 S2 1/24, 4 KILLED/1 MASKED) | `recheck-r6.md:1,5,7,21~23,63` |
| P11 | 표 r7 행·L34 [r7 판정 대기] 정당 | `g04-f3-hold-u2-product-review/recheck-r7.md` 없음(evidence 폴더만 진행 중) |
| P12 | L34 root가 r4·FIX-R5 report/seal로 후보15 인수, 그 뒤 QA-R1 실패로 R6~R15, r5·r6 S2 | `root-final-intake.json`; `report-r1.md:1`; `recheck-r5.md:1`; `recheck-r6.md:1` |
| P13 | L36 여섯 원문의 full SHA256 | sha256 직접 계산(4a59a42e…/ced07782…/8122358f…/e8a49128…/5fbec379…/381ee677…) |

## 3. 참고(집계 제외)

- sources.md S32 비고의 "첫 줄 PENDING 미갱신"은 실제 첫 줄과 맞지 않는다. 실제 첫 줄은 `**REVIEW_READY — TEST-G16S-AUDIT-01 / 작성자 게이트 통과…비작성자 검토 대기…**`이고 hash cfaf44a9…는 그대로다. 조각 문장(preface:19 "작성 시점 raw")에는 영향이 없지만 sources.md 정정이 필요하다.
- boundary:134의 NOT RUN 목록에서 final에 있던 "full/coverage7/wheel"이 빠졌다. 그런데 R15 정확23 QA는 문서4가 final(fix-r5 기준)인 tree에서 돌았고, r3 문서를 포함한 정확 공개 tree의 전체 QA(정확25 포함)는 아직 끝나지 않았다. L3의 "정확 tree QA는 별도 게이트"가 이를 보완하지만, 이 줄에도 명시하기를 권한다.
- sources.md S05·S06의 시각(20:29Z·12:01Z)은 JSON `at` 값이고 fleet 기록은 20:30Z·12:02Z다. 조각에는 이 시각이 없어 영향은 없다.
- B19: AM2의 "E_max≤3.0"은 b2/λ1(I10) 조건에서 성립한다. 문장이 AM2와 같으므로 MATCH로 판정했고, 조건을 함께 적는 것은 선택 사항이다.
- B41의 "부채를 정리하지 않는다"를 직접 적은 기록 문장은 없다. R15 source 구조(R snapshot lane만 사용, docstring)와 R14 L14 native-debt oracle이 읽기 뒤에도 유지된다는 점으로 확인했다.

## 4. 확인하지 못한 범위

- final에서 바뀌지 않고 옮겨진 문장(diff hunk 밖)은 이미 검토된 이력으로 보고 다시 대조하지 않았다.
- D04 지시문 원문은 열지 않았다. r1~r6이 Codex 세션이라는 점은 `fleet-events.log:44`(D04 2026-12-02T04:55Z)와 D06 배경 서술로만 확인했다.
- MAX_PCM_BLOCK_BYTES=16MiB는 보고서와 r5 기재로만 확인했다. 상수 정의 파일은 후보 19 밖이라 직접 보지 않았다.
- storage branch 1761/1954 분수와 cProfile 수치(11.8/34.9/30,424/16.3)는 R15 보고서 기재로 확인했다. coverage.json이나 profile 원 파일로 다시 집계하지 않았다.
- `retry-call-audit.md` 45행의 내용, R12/R13 증거 JSON, 진행 중인 `recheck-r7-evidence/`는 열지 않았다. 45행은 hash와 r6의 AST 일치 기술로만 확인했다.
- 자리표시가 정당한지는 이 대조 시점(정확25 QA는 정적3만 기록, recheck-r7.md 없음)을 기준으로 판단했다. 이후 결과가 도착하면 다시 확인해야 한다.
- `fleet-events.log`는 append-only라 현재 hash(483012d8…)가 sources 기재값(837fa3f3…)과 다르다. 297~334행의 내용만 확인했다.
- 시험·QA·변이 실행, 네트워크 호출, 다른 파일 쓰기는 하지 않았다.
