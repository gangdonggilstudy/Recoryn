FACTCHECK_R4: MISMATCH 6 / NOT_FOUND 0 / OVERSTATED 1 / MATCH 54

# U2 문서 r4 후보 사실 대조(r3 대비 변경 문장 한정)

- 대상: `build/g04-f3-hold-u2-docs/r4-d06/candidate/` 4파일(시각 2026-12-23 00:50:21 +0900 = 2026-12-22T15:50:21Z). 변경 범위는 `work/diffs/r3-to-r4-*.diff` 4개다. r3·r4 후보를 직접 `diff`해 보니 hunk 위치가 제공 diff와 같았다(배정표 2, 검토 10, 경계 15, 사례 13). 그러므로 r1~r6 원문 결속 구간은 바뀌지 않았다.
- 방법: 정적 읽기, grep, sha256, `git show/log/branch/rev-parse` 읽기만 했다. 시험·QA 실행 0, Git 쓰기 0, 네트워크 0이다. 쓴 파일은 이 파일 하나다(임시 비교 사본 2개는 세션 scratchpad에만 있다).
- 행 번호는 r4 후보 파일 기준이다. 약칭은 다음과 같다. A=`assignments.md`, B=`g04-management-commit-boundary.md`, C=`g04-unfinished-session-cases.md`, R=`g04-f3-hold-review.md`, fleet=`build/orchestrator-watchdog/fleet-events.log`.

## 1. 문제 항목

| # | 후보 파일:행 | 문장 일부 | 판정 | 원문 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| F1 | B:138, C:1352 | "신규 시험의 관측 가정 정정(R7OBS01, **R11P01** 등)은 원 oracle 변경이 아니며 root 사전 위임 아래 작성자가 정정" | MISMATCH(귀속) | `fix-r11/implementation-history.md`:5 "R11P01: … 새 helper가 관리 조회까지 재시도해 기존 오류 채널을 바꾼 **작성자 구현 오류**다 … 좁혔다. 기존 시험/손 기대를 변경하지 않는다". `fix-r11/report.md`:54도 같다. 신규 observer의 범위 오류는 같은 줄의 **R11OBS02**다. 이 예시는 p8 r3 검토 SA2-11(`r3-d06-review-p8.md`:77)의 권고 문구를 그대로 옮긴 것이다. R7OBS01은 맞다(`fix-r8/prior-submission/report.md`:48). 사전 위임 근거도 맞다(fleet 243 "bounded delegation for further new-test observation/call assumption errors") | 예시를 "R7OBS01, R11OBS02 등"으로 바꾼다. R11P01은 제품 helper 정정이며 기존 기대를 유지했다는 것은 C:1360 FIX-R11 행에 이미 있다 |
| F2 | B:138, C:1352 | "**기존 시험의 손 기대(원 oracle)** 가운데 … root가 채택한 변경은 … R8HAND01, R9HAND02와 R8/R9 **새** coverage subtrace의 첫 오류 정정 사전 승인 …" | MISMATCH(경미, 범위 문구) | R8HAND01은 "the **new** `_r8_health_conflicts` subtrace's first expected error"다(`amendment-am4.json`:9). 이 subtrace는 U2 신규 파일 `test_library_db_lanes.py`에 있다. R9HAND02는 "the **new** same-event row"이고, 사전 승인은 "pA's **new** R8/R9 coverage subtraces"에 대한 것이다(fleet 310). 같은 문장 안에서 '기존 시험(원 oracle)'이라는 범위와 '새 subtrace' 항목이 충돌한다. R7OBS01도 같은 신규 파일(L21)의 정정이어서, 기존/신규로는 두 범주가 갈리지 않는다 | 범위를 "손 기대(oracle 값) 변경은 root가 채택한 것뿐이다(신규89 기존 기대와 새 subtrace 기대 포함)"로 쓴다. 관측 가정 정정은 "oracle 값이 아닌 관측 지점·가정의 정정"으로 나눈다 |
| F3 | B:3, C:1200 (R:33은 단서가 있어 경미) | "**final 조립에 대한** 문서 1단계(`04362291…`)와 2단계(`e6daf44a…`) ACCEPTABLE OPEN0" | OVERSTATED | 1단계 `g04-f3-hold-u2-docs-review/report.md`:3: "생성된 후보3·행 조각·메시지의 1단계 판정이다. **아직 조립되지 않은** 공식 제품 review와 pB 재확인 결과는 이번 판정에 포함하지 않는다"(파일 시각 2026-12-03 01:34Z). 조립 초안은 fleet 291(05:30Z)에 나왔다. 2단계 `recheck-p2.md`:3: "p9의 최종 문서 delta와 pB 원문 조립을 검토 … 1단계 보고 `04362291…`는 당시 초안의 검토 이력으로만 재사용"(fleet 293, 05:38Z ACCEPTABLE OPEN0은 맞다) | "final 판의 문서 검토는 1단계(`04362291…`, 조립 전 후보3·행 조각·메시지)와 2단계(`e6daf44a…`, final delta·원문 조립, fleet 2026-12-03T05:38Z) 모두 ACCEPTABLE OPEN0이었다"로 쓴다 |
| F4 | C:1385, R:31 | "공개 후보 `fb6c500` …은 문서 검토 p8 R1 S3 2 → R2 ACCEPTABLE 뒤 task 브랜치에 있으며" | MISMATCH(경미, 귀속·순서) | p8 R1의 대상은 이전 후보 `01741433…`다(`publish/docs-review-p8-r1.md`:8·:30, fleet 343). `fb6c500`은 R1 S3 2를 정정한 새 후보다(fleet 345, 15:30:18Z). R2가 `fb6c500`을 대상으로 ACCEPTABLE을 냈다(`docs-review-p8-r2.md`:1·:5 "`fb6c500`은 `0174143` 대비 검토 문서 2줄만 다르고"). push(`publish-spec-result.json` PUSHED_VERIFIED, 파일 15:29:32Z)가 R2(파일 15:30:45Z)보다 먼저다. B:140과 A:48은 R2만 적어서 정확하다 | "p8 R1(대상 `0174143`, S3 2) 정정 뒤 새 공개 후보 `fb6c500`(parent `cf1e561`, 3파일)이 task 브랜치에 올라갔고, p8 R2가 이를 ACCEPTABLE로 판정했다. main 공개 대기다" |
| F5 | B:140, C:1435, R:32 | "강제 중단됐고(**RESOURCE, fleet 2026-12-22T15:01:39Z**)" | MISMATCH(경미, 표기) | fleet 342의 15:01:39Z 행은 `RCY PROGRESS`다("exact25 QA killed by memory-pressure reaper … not restarted pending user OK"). `RCY RESOURCE` 행은 fleet 344, 15:15:32Z다("killed … ~2026-12-22T15:0xZ; not restarted"). 내용(정적 PASS 뒤 pytest 중 강제 중단, 재실행 0)은 맞다. `qa-exact25-r1/`에는 정적 로그만 있고 r2 폴더는 없다 | "(fleet 342행 15:01:39Z 중단 기록, 344행 RESOURCE 15:15:32Z)"로 쓰거나, 15:01:39Z만 남기고 'RESOURCE' 표기를 뺀다 |
| F6 | A:45 | "**R6~R15** BLOCKED/REVIEW_READY 이력·원 FAIL 보존" | MISMATCH(경미) | `fix-r15/report.md`:1의 첫 줄은 **PENDING**이다. R12~R14는 BLOCKED다(`fix-r12`·`fix-r13`·`fix-r14/report.md`:1). r3는 "R6~R14"였다 | "R6~R14 BLOCKED/REVIEW_READY·R15 PENDING 이력"으로 쓴다 |
| F7 | A:45 상태 `FIX_R16_ASSIGNED`, B:3·C:1200·C:1435 "마지막 작성자 제출은 FIX-R15" | `[R16 결과 대기]` 전제 | MISMATCH(시점) | `build/g04-f3-hold-u2-implementation/fix-r16/report.md`가 **있다**. sha256 `be9f89f3…`, 파일 시각 2026-12-23 00:47:51 +0900(15:47:51Z)으로 후보 생성보다 약 2.5분 앞선다. 첫 줄은 "**BLOCKED** — … 제품·시험 수정 완료, 작성자 게이트의 가벼운 항목은 PASS. 막힌 항목: … 변이 묶음(23개, L21 노드)이 HEAVY라 root 승인·실행 대기. 전체 CRLF suite·coverage 7종도 root QA 알림 대기"다. §3에는 new89 LF 89 PASS, CRLF r1 88/1(I10 시간 의존) → r2 89 PASS 같은 중간 결과가 있다. fleet은 346행(15:41:04Z)에서 끝나 이 보고의 root 처리 기록이 없다. `recheck-r8.md`는 없다(→ `[r8 판정 대기]`는 적절). 최종 결과(REVIEW_READY, 변이 KILLED, 정확 tree QA)는 아직 없으므로, 자리표시가 확정 결과를 덮은 것은 아니다 | root가 정한다. (a) 작성 기준 시각을 "fleet 346행(15:41:04Z) 기준"으로 명시하고 현 자리표시를 유지한다. 또는 (b) "FIX-R16 작성자 중간 보고 BLOCKED(`be9f89f3…`, HEAVY 변이·전체 suite 대기, root 미처리)"를 넣고, A:45 상태 토큰을 `FIX_R16_BLOCKED_HEAVY_PENDING` 같은 값으로, "마지막 작성자 제출"을 R16으로 고친다 |

## 2. MATCH 요약

| # | 후보 위치 | 대조 내용 | 근거 |
| --- | --- | --- | --- |
| 1 | R:617–803 | r7 원문 결속. 619행부터 끝까지의 bytes가 원문과 같다(cmp IDENTICAL, sha256 `92c082d4…`, 끝 개행 포함) | `recheck-r7.md` |
| 2 | R:50–57 | 일곱 원문 raw SHA256 전체 값(r1 `4a59a42e…` ~ r7 `92c082d4…`) | 직접 sha256 |
| 3 | R:59 | 마지막 결속: r7 경로, hash, 첫 상태 CHANGES_REQUESTED | `recheck-r7.md`:1 |
| 4 | R:45, A:46, A:63, B:3, B:151, C:1315 | r7 = CHANGES_REQUESTED S2 2/S3 3, 06 CLOSED, 07·PERF-01 S2, 08~10 S3, 4 KILLED/1 SURVIVED(M05) | `recheck-r7.md`:1, :13–20, :167–173 |
| 5 | B:98, C 표(U2P-R-06) | 06 CLOSED: 원 GS02 3사본×8행 24 PASS, `_fail`0·`writer_error=None`, 경쟁 부재 증명 아님 | r7:79–87 |
| 6 | B:98, C 표(07), R:45 | 07: `_sql_section(query_only)` 재조정 생략과 `_query_only_eligible` capture 차단이 겹쳐 거부됨. R11 library 성공(`recover_session(capture_control=…)` 포함). stop의 DEFERRED. ACK01 "Capture paths unchanged"와 어긋남. 후보의 "원본 손실은 관측하지 못했다"는 r7의 "원본 손실은 없고"보다 보수적이라 허용 | r7:16, :46–60 |
| 7 | B:100, C 표(08) | 08: 두 번째 proof None → 원 거부 재던짐, R11 대비 회귀 아님. root: 같은 1초 예산 안 일반 읽기 1회 더, 결정적 순서 시험 | r7:17, :62–64; decision-r16:11 |
| 8 | B:100, C 표(09) | 09: `user_version=2`·손상 deletion status 2곳 literal 차이, #8·#10이 fence 쪽 literal 고정. root: fence 없는 literal로 정규화, 차등 비교 | r7:18, :66–75; decision-r16:12 |
| 9 | B:153, C 표(10) | 10: M05 생존, 경로 1(코드 확인)·5·6a·7(정적 추정), 경로 8 미도달(1934–1935), 경로 10 복원 불완전, TA-04. root 요구 4항과 TA-04 정정 | r7:19, :101–107; decision-r16:13 |
| 10 | B:142–145, C 표(PERF), A:47 | r7 PERF: 확인이 문장·fetch·커서 행마다 돎, loan 없는 읽기는 문장마다 R 연결. `list_sessions` 1,000: 0.217→2.93초, 감사 20,000: 0.12→8.9~9.2초, 8,000에서 생성자 직후 `DELETION_HISTORY_UNAVAILABLE` 실패, 부하라 비율로 봄 | r7:111–128 |
| 11 | B:147, C 표(PERF), A:47 | root: S2 수락·공개 전 수정, DATABASE_REPLACED 탐지 약화 금지, P2(fetchall 1회)·P1(페이지당 한 문장), 호출 수 단언과 N 확장 probe(1,000·8,000), P3·P4·P5는 독립 안전 검토가 붙는 별도 단위, S1 임계 미정 | decision-r16:14–15 |
| 12 | B:142, C:1387, A:47 | p8 재집계: `read`(`_library_db.py:101`) 30,424회·cum 16.00초, `check`(`:108`) 30,415회·cum 16.32초. 원 기록 정정은 root 몫 | `r3-d06-review-p8.md`:67(D3R-10) |
| 13 | B:142, C:1387, A:47 | 원 보고: cProfile BASE 11.8/U2 34.9초, `read` 30,424회·16.3초, 작성자 root가 정확성 문제가 아닌 관찰로 분류 | `fix-r15/report.md`:3, :76–83 |
| 14 | C:1385 | 작성자 "약 2.5배" 대 r7 S 모듈 "약 3.2배" | fix-r15:61; r7:130 |
| 15 | C:1387 | "exact8 QA 11회" 중 1회는 exact4 | fix-r15:77; p8 r3 검토:79(SA2-07) |
| 16 | C:1424–1431, C:1315 | r7 실행: 신규89 LF/CRLF 각 89 PASS, GS02 24 PASS, capture R15 0/3·R11 library 3/3, race 0/2, 정적3 PASS, harness 무효 5건 보존·r7b 재실행, 1회·retry 0, 전체/coverage/wheel 미실행(정확25 QA 진행 중, r7 원문은 "완료 알림 전") | r7:79–87, :150–163, :179 |
| 17 | C:1404–1411 | r7 변이 M01~M05의 결과와 잡은 단언(작성자 L14·L21·P10·P13/P14·D08, r7 D·C·S·Q1·Q2), control L01 PASS, D[corrupt_row]·D[user_version2] 집계 제외 | r7:165–175 |
| 18 | B:151, C:1383 | M05가 작성자 capture-default subtrace에서 `_reconcile_entry_target` 직접 호출로 분기를 지나지 않음. r7이 R14·R15 적응의 엄격 oracle 약화 없음을 확인 | r7:98, :103 |
| 19 | B:3, A:43, R:22 | 결정 scope "within the existing exact 23 files", FIX-R16 pA·r8 pB, root(PM) 결정, r7 발견 07~10·PERF-01 모두 수락 | decision-r16:4, :10–14, :17–18 |
| 20 | B:96, B:130, A:43, R:21 | R12-ACK01 조건 "Capture paths unchanged."·"(GS02 contract stays)", 판정 "WITHOUT clearing the fence" | `decision-r12-ack01.json`:7, :11–12 |
| 21 | A:43, R:22 | R13HAND01 (3) 엄격 진입에서 "옛 snapshot이 새 fence를 지우지 못함" oracle 보존 | `decision-r13-hand01.json`:6 |
| 22 | B:80, A:43, R:20 | R7-DEAD-01은 채택 결정, 실제 삭제는 FIX-R8 적용 | `decision-r7-dead-01.json`:11; fleet 305·308; `fix-r8/report.md`:3 |
| 23 | B:19 | AM3P-01은 FIX-R6-AM3 단계, pB r5 대조 | fleet 303; `recheck-r5.md`:21 |
| 24 | B:62 | r5 대조 표는 `:memory:` 수명과 시계·Job lock만 다룸. busy_timeout·RAM debt·삭제 거부 literal은 R6-CONT 작성자 보고에만 있음. `fix-r6-am3/prior-submission/report.md`가 실제로 R6-CONT(`d384bcf5…`)임 | `recheck-r5.md`:19–20; 해당 보고 :3, :26–27 |
| 25 | B:78 | AM3-R04/R06 → FIX-R7에서 R06 통과·R04 START 2건 FAIL(R7-THREAD-01) → FIX-R8이 GS11-X-UI 비동기 close 기원 발견 → U2-AM4 R8SCOPE01 close ACK 적응 → 해소(R9-CONT 전체 0 FAIL) | `fix-r7/remaining-findings.md`:4, :9; `amendment-am4.json`:6, :8; fleet 308, 312 |
| 26 | C:1358, R:43 | r5 두 관찰 분리: (a) 4385 중 1 FAIL, `STOP_REQUIRES_ACTIVE_SESSION`, INTERRUPTED/v2/g3·catalog chunk0, (b) 8행 7/1, 첫 ValidationError → SEALER_FAILED. r5는 합치지 않았고, 한 사슬 요약은 root(fleet 314, 15:29Z) | `recheck-r5.md`:5, :7, :9; fleet 314 |
| 27 | B:43–44 | FIX-R5 CRLF 신규89 I09 0.667534/1.838566 2/4, I10 0.663662/1.847930 4/4 | `fix-r6/prior-submission/report.md`:79–80 |
| 28 | B:45–46 | FIX-R6-AM3 전체 I09 0.649891/1.872087 2/5, I10 0.630686/1.894846 4/5(원 1.8948456, 반올림) | `fix-r7/prior-submission/report.md`:67–68 |
| 29 | B:47–48 | FIX-R7 전체 I09 0.553086/1.966550 2/5, I10 0.657738/1.868327 4/5 | `fix-r8/prior-submission/report.md`:113–114 |
| 30 | B:51–52 | FIX-R10 I09 0.664116/1.861654 2/5, I10 0.646595/1.874828 4/5(전체 31328 실행 절) | `fix-r10/report.md`:42, :59–60 |
| 31 | B:35 | 선택 기준: FIX-R5 6행 = final과 같음. R8·R9 전체 미실행. R6-CONT는 신규89 행만 있음. R12~R15 보고 E_max 0건. QA-R1 2.063090초는 AM2 문단에 있음 | `final/candidate/…boundary.md`:31–36; `fix-r8/report.md`:76; `fix-r9-cont/prior-submission/report.md`:104; `fix-r6-am3/prior-submission/report.md`:40–43; grep |
| 32 | B:138, R:14 | FIX-R5 실행: 신규 LF/CRLF 각 89 PASS, CRLF 회귀 2338 중 2302 PASS/36 FAIL, 민감4모듈 CRLF 1회 288 PASS | `fix-r6/prior-submission/report.md`:59–62 |
| 33 | B:151 | r4: control4·4 KILLED, harness INVALID1을 변이 INVALID로 세지 않음, M01→D08 독립 확인, r3 P10 MASKED 보존 | `recheck-r4.md`:13, :30, :34, :39 |
| 34 | C:1278 | 재시도: FIX-R3 당시 0. FIX-R12부터 비capture root/S try 실패만 1 ms·추가 1000·원 1초. FIX-R10~R13 절이 실재함(C:1354) | `fix-r12/report.md`:17; B:88 |
| 35 | B:138, C:1352 | 신규 관측 정정에 대한 root 사전 위임, R7OBS01 정의(F1의 R11P01 제외) | fleet 243; `fix-r8/prior-submission/report.md`:48 |
| 36 | R:26, C:1200, C:1383, A:45 | R15 보고 현재 `bc3228b2…`, 작성 시점판 `63b7af5f…`는 `fa4c3e0`에 있음, 두 판의 차이는 AUD-R1-01 문구 정정 한 줄 | sha256; `git show fa4c3e0:…`; diff(63행) |
| 37 | R:27, C:1385 | AUDIT 보고 현재 `24039009…`, 작성 시점판 `cfaf44a9…`는 `fa4c3e0`에 있음, 첫 줄 "REVIEW_READY r2" | sha256; git show; `test-g16s-audit-01/report.md`:1 |
| 38 | B:140, C:1385, R:30 | pA R1 `f681a052…` CHANGES_REQUESTED S3 3(AUD-R1-01 fail, -02 조건·1회 수치, -03 8 s) → R2 `959f2a67…` ACCEPTABLE 모두 CLOSED | review-pa-r1:1, :126–128; review-pa-r2:1 |
| 39 | C:1385 | 6초 BASE 원 26 FAIL은 1회 수치, pA 재현 53 | review-pa-r1:60, :80, :127 |
| 40 | B:140, C:1385 | 거부 전이는 claim·block_pending·명시 계속이고, fail은 acknowledgement라 거부 안 됨. 정정이 원 기록(R15 보고)에 반영됨 | review-pa-r1:126; `fix-r15/report.md`:63 |
| 41 | R:29 | 정확1 QA `qa.json` `8a56a460…`, 31239 passed, tree `2239303c…` | sha256; qa.json |
| 42 | R:31, B:140, A:48 | p8 R1 `bb91a074…` S3 2, R2 `3ab5a31a…` ACCEPTABLE. `fb6c500`은 parent `cf1e561`, 3파일(시험·g16 사례·검토 문서), 브랜치 `task/test-g16s-audit-01-publish-r2` | sha256; `git show --stat fb6c500`; `git branch --contains` |
| 43 | B:3, B:140, C:1200, C:1385, A:48 | "main 공개 대기": local `main`과 `origin/main`이 모두 `cf1e561` | `git rev-parse main origin/main` |
| 44 | A:48 | D08 백업 `task/g04-f3-hold-u2` `85a16d4`는 R15 정확25 tree(`9380c0fa…`, qa-exact25 tree와 같음)이고 main이 아님 | fleet 338; `git rev-parse 85a16d4^{tree}`; `qa-exact25-r1/qa.json` |
| 45 | B:140, C:1435, R:32, A:45, A:48 | 정확25 QA는 정적 단계 뒤 강제 중단, 재실행 0(F5의 시각 표기와 별개) | fleet 342, 344; `qa-exact25-r1/` 내용 |
| 46 | R:33, C:1200, A:48 | r3 p8 검토 `b843c012…` CHANGES_REQUESTED S2 2/S3 11 | sha256; 검토:1 |
| 47 | B:3, C:1200, R:33 | 2단계 `e6daf44a…`(`recheck-p2.md`) ACCEPTABLE OPEN0, fleet 2026-12-03T05:38Z(1단계 범위 문제는 F3) | sha256; fleet 293 |
| 48 | C:1200 | `fix-r15/candidate/` 19파일 | `find … -type f` |
| 49 | A:48 | TEST-G16S-AUDIT-01 선공개 가능의 출처는 `fix-r15/report.md` | fix-r15:86 |
| 50 | A:42 | r3 배정 14:45:36Z, `assign-r3-sent.jsonl`(14:45:35.34~14:45:36.46Z 4건) | fleet 339; jsonl |
| 51 | 4파일 전체 | `recheck-r8.md` 없음 → `[r8 판정 대기]` 19곳 적절. 낡은 `[r7 판정 대기]`·`[정확25 QA 결과 대기]` 0건. `[R16 결과 대기]` 21곳은 모두 R16 산출(구현, 시험, QA, SHA, CI, profile) 자리 | grep; product-review 폴더 목록 |
| 52 | B:3, C:1200, R:14 | FIX-R5 report `f706ed4e…`, seal `04a27072…`, 후보 15파일 인수 이력 | sha256(`fix-r6/prior-submission/report.md`, `seal.json`) |
| 53 | R:26 | R15 상태 PENDING | `fix-r15/report.md`:1 |
| 54 | A:43, R:16–21 | AM2 `bc49535c…`, AM3 `61f38e0b…`, AM4 `e6564d48…`, R7-DEAD-01 `ecf079c4…`, R12-ACK01 `460dd1b7…`, R13HAND01 `986ef0c0…`, R16 `75a575c6…` 접두와 가리키는 파일 | 직접 sha256 |

## 3. 참고(집계 밖)

- r7 원문 3행은 "R12~R15 작성자(root rcy-claude04)"라고 적었다. fleet 322·324는 FIX-R12·R13 작성자를 pA로 기록한다. 후보 R:5의 "R12/R13 pA, R14/R15 root"는 fleet과 맞다. r7 원문은 byte 결속 대상이므로 고치지 않는다. 필요하면 root가 머리말에 주석을 단다.
- F7의 FIX-R16 보고는 작성 중일 수 있다(`runs/` 시각 00:49:48 +0900가 보고 시각보다 늦다). 반영 여부는 root가 그 보고를 처리한 뒤 정하는 편이 안전하다.

## 4. 확인하지 못한 범위

- r1~r6 원문 구간: hunk 위치로 변경이 없음만 확인했다. 원문 hash와 다시 byte 비교하지는 않았다.
- r3에서 바뀌지 않은 문장: 범위 밖이라 대조하지 않았다(예: A:44 QA-R1 수치, C:1360 FIX-R11 행).
- p8 D3R-10의 pstats 재집계: `.prof`를 직접 다시 집계하지 않았다(실행 금지). 수치는 p8 검토 문서와만 대조했다.
- r7 측정값(0.217/2.93/8.9~9.2 등): r7 원문과만 대조했다. `recheck-r7-evidence/perf/` 원시 JSON은 열지 않았다.
- 원격 상태: `fb6c500`의 원격 push와 CI는 로컬 `publish-spec-result.json`(PUSHED_VERIFIED)으로만 확인했다(네트워크 금지). 로컬 원격 추적 ref는 `origin/main`만 있다.
- `fix-r16/report.md`: 첫 줄, §0~§3 표 머리, §4~§6 제목만 읽었다. 수치 전체는 대조하지 않았다.
