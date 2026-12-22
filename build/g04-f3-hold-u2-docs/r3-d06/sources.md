# G04-F3-HOLD-U2-DOCS-R3-DRAFT 원 기록 대응표

작성 rcy-claude-p9(w5:p9, D06 새 Claude 세션; final 초안은 같은 pane의 이전 Codex 세션). BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 출발점은 `build/g04-f3-hold-u2-docs/final/`(manifest `dd5d860f…`, docs-proof `c5ebeeb1…`)이며 final/과 원 후보는 고치지 않았다. 아래 hash는 이 초안 작성 시점(2026-12-22)에 직접 계산한 raw SHA256이다. 수치·ID는 아래 원 기록에서 옮겼고, 이 초안이 직접 관측한 값은 §4에 따로 적었다.

## 1. 원 기록 목록

| ID | 경로 | raw SHA256 | 비고 |
| --- | --- | --- | --- |
| S01 | `build/g04-f3-hold-u2-scope/amendment-am2.json` | `bc49535cecc22c84ca1ee49112f44c2113c19c69880387e0b54ed15326adcb44` | U2-AM2 SEAL_CAPACITY 4→5, 2026-12-03T07:14Z |
| S02 | `build/g04-f3-hold-u2-scope/amendment-am3.json` | `61f38e0b2cf706ee33b5ccd934ae32f98bc90d095ae25e12b598cfb9cf9e8886` | U2-AM3 외부 시험3 관측 적응, seal_phases 불변, 07:28Z |
| S03 | `build/g04-f3-hold-u2-scope/amendment-am4.json` | `e6564d4825226cdd4d8455940ce44bc9b7c7b7512565c75cc16fd971f5b7316d` | U2-AM4 R8SCOPE01/R8HAND01/R8DIAG01, 13:09Z |
| S04 | `build/g04-f3-hold-u2-scope/decision-r7-dead-01.json` | `ecf079c4eb05ff6179413fcf1beab4709a3c90d9d1abba99f267370fd4cf1b4a` | R7-DEAD-01, 10:20Z |
| S05 | `build/g04-f3-hold-u2-scope/decision-r12-ack01.json` | `460dd1b7db85148a1fe3abe1ca0ddcb62efddaaa30c19210531f9735717d1835` | R12-ACK01, 20:29Z |
| S06 | `build/g04-f3-hold-u2-scope/decision-r13-hand01.json` | `986ef0c0234eb0650faf9ba260449be479ed89a18c2829dd39e2476d72e15490` | R13HAND01, 2026-12-06T12:01Z |
| S07 | `build/g04-f3-hold-u2-qa/report-r1.md` | `2878875155f57a3b5b91ae84f8046973e29055aec19aa06d61735be704f16f28` | 정확19 QA-R1 FAIL(이전 p9 Codex 세션). `fix-r6/qa-report-r1.md`와 같은 bytes |
| S08 | `build/g04-f3-hold-u2-qa/I10-profile-before-gate.json` | `f05291969b2fc88b23fa6768bf12e0c173ac114a341979f38337355eb40dab05` | AM2 계기 I10 profile |
| S09 | `build/g04-f3-hold-u2-implementation/fix-r6/prior-submission/report.md` | `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080` | FIX-R5 REVIEW_READY(같은 폴더 seal `04a2707276a9…`) |
| S10 | `build/g04-f3-hold-u2-implementation/fix-r6-cont/prior-submission/report.md` | `76c7bfca419cc40d7473292b131ca4abe0946e4f354863486c4ac1030dd61ddc` | FIX-R6 R6-CAP01 BLOCKED |
| S11 | `build/g04-f3-hold-u2-implementation/fix-r6-am3/prior-submission/report.md` | `d384bcf5f30228a84af00581fadf94c0a2a89d2c2fca65d749b21245ef0982c4` | FIX-R6-CONT R6-OBS-SCOPE01 BLOCKED, R6 제품 정정·F5 비용 |
| S12 | `build/g04-f3-hold-u2-implementation/fix-r7/prior-submission/report.md` | `1989d81d8c1b587457dc1e5ca802e481fd75199842dd47521c3c0355b0c648cf` | FIX-R6-AM3 BLOCKED, 31200/126 |
| S13 | `build/g04-f3-hold-u2-implementation/fix-r8/prior-submission/report.md` | `8af243c4ae4cbd5b43d0a2f69e398e8987f8646e25d2b51bb0c07fbf992d6fb8` | FIX-R7 BLOCKED, AM3-R01~R06 적용, 31323/3 |
| S14 | `build/g04-f3-hold-u2-implementation/fix-r8/report.md` | `8c68a0406bbbc170367a83a34ab6947c6b6afaaa9b14d756a71c0914806313fd` | FIX-R8 BLOCKED, prefix3737, R8P-01 |
| S15 | `build/g04-f3-hold-u2-implementation/fix-r9/report.md` | `b53792a032f283cd6426b5394e2cb6a7f86e93cf6873fcb380d960b85a3dde3e` | FIX-R9 BLOCKED, R9HAND02 |
| S16 | `build/g04-f3-hold-u2-implementation/fix-r9-cont/report.md` | `071a881b14f9e87b8db52917f5245f2a3eacf3407f68c47132e93e8a17e49a36` | FIX-R9-CONT REVIEW_READY, 전체·coverage·profile |
| S17 | `build/g04-f3-hold-u2-implementation/fix-r10/report.md` | `5f4f1093b7776111c4ff496c8e47fe784500cde96f7ef44a618bc965b98753cb` | FIX-R10 BLOCKED REG01, 같은 폴더 `decision-REG01.md` `65130c5f…` |
| S18 | `build/g04-f3-hold-u2-implementation/fix-r11/report.md` | `10a74d7c362483cd76650d286bf2870600103a196f5e87674af7db59513e001e` | FIX-R11 REVIEW_READY, REG01 정정·상한·profile. `retry-call-audit.md` `7ee1e771…`, `plan-clarifications.md` `a646458b…` |
| S19 | `build/g04-f3-hold-u2-implementation/fix-r12/report.md` | `0c25954cc6fcfb7dc2fb81baf0b666665d0300bf67b9e2757ff754911cc9782a` | FIX-R12 BLOCKED, 원인·경합 재시도 |
| S20 | `build/g04-f3-hold-u2-implementation/fix-r13/report.md` | `e2594b7bf8bac05bba380b80b1b0b481346246705228185e998c71fd086e4d0a` | FIX-R13 BLOCKED, query-only 구현·84/5. 현재 `implementation/report.md`도 같은 bytes |
| S21 | `build/g04-f3-hold-u2-implementation/fix-r14/report.md` | `f53517790657b261dea20762581467d25f2ba730775bceb01dedc14db55b4964` | FIX-R14 BLOCKED(root, D05), 기대 변경표·QA 31311/17 |
| S22 | `build/g04-f3-hold-u2-implementation/fix-r15/report.md` | `63b7af5f790bd4d47ab071e394af584601c4d9e541bb474d393cb83b8a911e3a` | FIX-R15 PENDING(root). **작성 시점 raw이며 root가 갱신하면 바뀐다** |
| S23 | `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact23-r1/qa.json` | `ab83a7c674d0b35e507a51c5a4d60175f03ebfdee9464cdf768cdbc3301f6833` | R15 정확23 QA tree `00665b74…` |
| S24 | `build/g04-f3-hold-u2-implementation/fix-r14/qa-exact23-r1/qa.json` | `b71365a6d6e44e00b4bb0b73aaed0b3777eb1b8b3bbf6ea46213f1f7b3219334` | R14 정확23 QA tree `958beea0…` |
| S25 | `build/g04-f3-hold-u2-implementation/fix-r11/history-summary.md` | `63e5fe2c827dad4a7d048146b4c24f2109b6a7d8010a51d9374d66855bf6f523` | R9-CONT/R10/R11 같은 bytes. 단계①~R9-CONT 이력 요약 |
| S26 | `build/g04-f3-hold-u2-product-review/report.md` | `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e` | r1 원문(final에 이미 결속) |
| S27 | `build/g04-f3-hold-u2-product-review/recheck-r2.md` | `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821` | r2(final 결속) |
| S28 | `build/g04-f3-hold-u2-product-review/recheck-r3.md` | `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a` | r3(final 결속) |
| S29 | `build/g04-f3-hold-u2-product-review/recheck-r4.md` | `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` | r4(final 결속) |
| S30 | `build/g04-f3-hold-u2-product-review/recheck-r5.md` | `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a` | r5 CHANGES_REQUESTED U2P-R-05 S2, 6 KILLED (r3 새 결속) |
| S31 | `build/g04-f3-hold-u2-product-review/recheck-r6.md` | `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9` | r6 CHANGES_REQUESTED U2P-R-06 S2, 4 KILLED/1 MASKED (r3 새 결속) |
| S32 | `build/test-g16s-audit-01/report.md` | `cfaf44a9558731189a84cd66e2c7295a130394c177dd7838eac60efd4f6831f6` | 의존 단위 보고, 작성 시점 raw(첫 줄 REVIEW_READY, 작성자 게이트 통과) |
| S33 | `build/test-g16s-audit-01/qa-exact1-r1/qa.json` | `8a56a46010351f456fc97e807d22130726e45d2ded32acf16c210abc0233b4a0` | 정확1 QA 31239 passed·coverage7·wheel |
| S34 | `build/orchestrator-watchdog/fleet-events.log` 297·299·303·305·306·308·310·314·316·318·320·322·324·329·333·334·336행 | 작성 시점 `837fa3f3c83d…`(append-only라 변함) | root U2 VERDICT 시각·결정 |
| S35 | `D:/project/Maestryn/directives/D05-2026-12-08-claude-sessions-resume.md` · `D06-2026-12-22-all-claude-sessions.md` | `f0d1f979f602…` · `a288434870a3…` | D05 root 직접 작성, D06 전 세션 Claude |
| S36 | `build/d06-onboarding/assign-r1-sent.jsonl` p9 항목 | 파일 `7ccc9e3d1633…`, 메시지 sha `f81c9c902fb6…` | root 답변: 독립성은 세션 단위, 같은 pane·다른 세션 표기, D06 예외 기록 |
| S37 | `build/g04-f3-hold-u2-implementation/fix-r15/candidate/` 19파일 | `library.py` `c04e5ce0…`, `recording.py` `d2895f8b…` 등(§4) | 현재 후보 source |
| S38 | `build/g04-f3-hold-u2-docs/final/` `cases-u2.md`·`rows.txt`·`status-updates.json`·`candidate/g04-f3-hold-review.md` | `d5d812e3…`·`b82c467f…`·`10df82b8…`·`93ec8129…` | 생성기가 pin 검증 |

## 2. 문서별 변경과 근거

### `docs/implementation/g04-management-commit-boundary.md`(BASE에 없는 새 문서)

final 16754B `6091912a…` → r3 조각 `work/fragments/boundary-u2.md`. final 대비 줄 변경은 report.md 산출 표 참조.

| 절 | 변경 | 근거 |
| --- | --- | --- |
| 머리 문단 | 현재 후보 FIX-R15·정확23(시험12)·의존 TEST-G16S-AUDIT-01·작성자(pA R1~R13, root R14/R15 D05)·검토 세션(r1~r6 Codex, r7 D06 Claude, D06 예외 문구)·QA-R1 뒤 R6~R15·r5/r6 S2·현재 판정 [r7 판정 대기] | S22, S07, S30, S31, S35, S36 |
| 문제와 유지 계약 | "queue/FIFO 확대 안 함" → seal FIFO만 AM2로 4→5, 그 밖은 안 함 | S01 |
| lane·grant·rank | AM3 정상 append 연결0·R fallback 조건, AM3P-01 D 예약 누락 수정 문단 추가 | S02, S12, fleet 303행(S34) |
| 등록 deadline·예산 | REG01(R10 반례→R11 정정·상한 수치·호출점45), target child loan·hint 문단, AM2 계기·비용·E_max≤3.0, profile 표에 R9-CONT·R11 전체 행 추가·FIX-R5 행 이력 표시, R12~R15 수치 없음 명시 | S17, S18, S01, S08, S10, S11, S16, S09 |
| 연결 수명·cleanup | FIX-R6(변경0 분류)·FIX-R6-CONT(BASE 의미 복원) 문단 추가, r6의 ambient 호출0 확인 | S11, S25, S30, S31 |
| 오류 채널·관측 cut 정정(새 절) | R6-AM3 결과, AM3-R01~R06, R7-DEAD-01, R8P-01 | S12, S13, S04, S14, S34(303행) |
| commit 불명·재조정 | FIX-R3 재시도0 → R12 비capture try 경합 재시도(1ms·≤1000·1초), r6 root 명확화 | S19, S34(320행), S31 |
| 비capture 조회의 query-only proof(새 하위 절) | U2P-R-06·R12 원인·R12-ACK01·R13 구현·R13HAND01 ①~④·R14 적용 | S31, S19, S05, S20, S06, S21 |
| 전역 진입 | 표는 FIX-R4 당시 분류로 유지, R13 이후 sessions_page query-only(R14 D08 관측)·R15 best_effort 4지점 문장 추가 | S21, §4 AST |
| 논리 fence와 native 부채 | query-only proof가 부채를 정리하지 않음, R11 child의 부모 부채 유지, r5·r6 반례2 재실행 PASS | S05, S31, S30 |
| DDL·시험·남은 게이트 | 시험12·분모 불변·손 기대 정정3건, R15 QA 수치, UI 5 FAIL 분류와 TEST-G16S-AUDIT-01, [정확25 QA 결과 대기], U2P-PERF-01과 [r7 판정 대기], 독립 판정 계보에 r5·r6·r7, 변이 r4~r6 | S22, S23, S32, S33, S30, S31 |

### `docs/testing/g04-unfinished-session-cases.md`(BASE+append)

BASE 133624B `52d2d4d5…`는 byte 그대로 두고 `\n`+§19 조각을 붙였다. 조각은 final `cases-u2.md`에 아래 정확 1회 치환을 적용한 결과이며 치환 원문/결과는 `work/cases-replacements-r3.json`에 있다.

| 치환 | 내용 | 근거 |
| --- | --- | --- |
| C1 | 머리 문단: 정확19→23, 의존 단위, 작성자·검토 세션·D06 예외, 현재 입력 R15 report, R5는 이력 입력 | S22, S35, S36 |
| C2 | 계약 문단에 AM2 FIFO 4→5 | S01 |
| C3 | U2-AM1 문단에 AM3/AM4로 23파일, seal_phases 불변 | S02, S03 |
| C8 | U2OBS17 후속 "후속 Codex 배정" → "후속 작업자 배정(D06 전 세션 Claude)" | S35 |
| C4 | "FIX-R5 최종 작성자 실행" → "FIX-R5 당시 작성자 실행" | S16 이후 후보 교체 |
| C5 | "현재 R5의 LF 회귀2338" → "R5의 LF 회귀2338" | 같음 |
| C6 | 독립 재확인 계보 표에 r5·r6·r7 행 | S30, S31 |
| C7 | r4 종결 문단의 현재 상태 문장을 이력 문장으로 바꾸고 새 절4개 추가(`work/fragments/cases-r3-additions.md`) | 아래 |

새 절4개: "QA-R1과 FIX-R6~R9-CONT"(S07, S10~S16, S01~S04, S34), "FIX-R10~R13"(S30, S17, S18, S31, S19, S20, S05, S06), "FIX-R14~R15"(S21, S24, S22, S23, S32, S33, S34 329행), "재확인 r5·r6의 변이와 r7"(S30, S31), "현재 상태와 남은 게이트"(S22, S31).

### `docs/reviews/g04-f3-hold-review.md`(BASE에 없는 새 문서)

새 머리말 `work/fragments/review-preface.md` + 결속 줄 + r1~r6 원문 byte 그대로. r1~r4 원문은 final 조립본에 있는 bytes와 같음을 생성기가 확인했다. r5·r6이 새로 붙었다. recheck-r7 원문은 아직 없어 붙이지 않았고 머리말 표·인수 문단·결속 줄에 [r7 판정 대기]를 두었다.

| 변경 | 근거 |
| --- | --- |
| 머리 문단: 23파일, 작성자 구분 | S22, S35 |
| 검토 세션 기록 문단(새): r1~r6 Codex, r7 같은 pane 다른 세션 Claude, D06 예외, 인간 전문가·실장비 대체0, 초안 작성자도 같은 pane 다른 세션 | S35, S36 |
| 선행 근거: FIX-R5 경로를 보존 사본으로 정정(원 경로의 현재 내용은 R13), QA-R1·root 개정/결정·R6~R15 제출·TEST-G16S-AUDIT-01·문서 단계 항목 추가 | S09, S07, S01~S06, S10~S22, S32, S33 |
| 판정 표에 r5·r6·r7 행, 인수 문단을 현재 상태로 갱신 | S30, S31 |
| 원문 SHA 목록 4→6, 결속 줄을 r6·CHANGES_REQUESTED로 | S26~S31 |

### `docs/collaboration/assignments.md`(BASE+15행+상태 칸3)

BASE 368494B `dc167e8b…`. H03 표 머리 바로 아래에 15행을 넣고 기존 3행의 상태 칸만 바꿨다. 역변환하면 BASE와 같다(생성기 assert).

| 행 | final 대비 | 근거 |
| --- | --- | --- |
| G09a-D27-CI, G09a-D27-QA, G09a-D27-DOCS-R1 | final 그대로 | S38 |
| D05-D06-U2-ROLE-CHANGE | 새 행 | S35, S34(329·333·334행), S36 |
| G04-F3-HOLD-U2-ROOT-DECISIONS | 새 행 | S01~S06, S34 |
| G04-F3-HOLD-U2-QA-R1 | 새 행 | S07, S08 |
| G04-F3-HOLD-U2-IMPLEMENTATION | 교체: R5 인수 → PENDING_R15, 작성자 R14/R15 root, R15 QA, [정확25 QA 결과 대기] | S09, S16, S18, S20, S21, S22, S23 |
| G04-F3-HOLD-U2-PRODUCT-REVIEW | 교체: r5·r6 추가, 상태 [r7 판정 대기], 세션 구분 | S29~S31, S35 |
| U2P-PERF-01 | 새 행(관찰) | S22, S32 |
| G04-F3-HOLD-U2-PUBLISH | 교체: 정확23·의존 단위·문서 r3 경로·[r7 판정 대기]/[정확25 QA 결과 대기] | S22, S32 |
| TEST-CODEC-ORDER-S3 | "후속 Codex 미배정" → "후속 작업자 미배정(D06 전 세션 Claude)" 한 곳만 | S35 |
| G09a-PUBLIC-INSPECTOR-SCOPE, -U0, -U0-REVIEW, UD-INSPECTOR-01 | final 그대로 | S38 |
| 상태 칸 G09a-D27-PUBLISH, G04-F3-HOLD | final 그대로 | S38 |
| 상태 칸 G04-F3-HOLD-U1-U2-PROGRESS | 교체: R15 PENDING·r5/r6·[r7 판정 대기] | S07, S29~S31, S01~S06 |

## 3. 자리표시

| 자리표시 | 위치 수(boundary/cases/review/assignments) | 채울 근거 |
| --- | --- | --- |
| `[r7 판정 대기]` | 3/5/3/5 | pB recheck-r7 원문(`build/g04-f3-hold-u2-product-review/recheck-r7.md` 예정)과 root 판정 |
| `[정확25 QA 결과 대기]` | 1/1/0/2 | `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1/qa.json`과 root 판정 |

## 4. 이 초안이 직접 관측한 값

- `work/audit_global_policy.py` → `work/audit-global-policy.json`: R5 후보 library.py(`96568f54…`)는 best_effort 5·none 11, R15 후보(`c04e5ce0…`)는 best_effort 4·none 11. R15에서 빠진 함수는 sessions_page. `SEAL_CAPACITY`는 R5 4, R15 5. 읽기 전용 AST/정규식 집계이며 제품 실행이 아니다.
- R5→R15 후보 파일별 hash 비교: runtime 변경 5(recording, jobs, _coordination, _library_db, library), 불변 2(content/store, chunks). 시험 변경 4(commit_publish_races, management_commit_isolation, unfinished_recovery, library_db_lanes)+새 4(blocked_reason_flow, deletion_history_authority, track_health, publication_case_space), 불변 4.
- R12~R15 보고에 profile 수치(E_max 등)가 없음을 검색으로 확인했다.
- 사실 대조(같은 세션의 하위 에이전트 2개, 비작성자 검토 아님): `factcheck/A.md`(boundary·검토 머리말), `factcheck/B.md`(사례 조각·치환·배정표 행). 지적은 원문을 직접 확인한 뒤 `work/factcheck-fixes-A.json`·`work/factcheck-fixes-B.json`의 정확 1회 치환으로 반영했다.
- 생성기 `work/make_r3.py`, 정적 검사 `work/check_r3.py`(표 열·링크·금지 패턴, BASE 545행의 기존 열 불일치 1건은 pre-existing으로 분류). 제품 시험·QA·변이 실행은 하지 않았다.
