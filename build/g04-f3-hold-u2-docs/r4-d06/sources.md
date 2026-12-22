# G04-F3-HOLD-U2-DOCS-R4 원 기록 대응표

작성 rcy-claude-p9(w5:p9, D06 Claude 세션). 출발점은 r3 초안 `build/g04-f3-hold-u2-docs/r3-d06/`(report `ba75c55c…`, sources `814bb64a…`)과 p8 검토 S41이다. r3 폴더와 final/은 고치지 않았다. BASE는 r7 지시에 따라 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`(TEST-G16S-AUDIT-01 공개, U2 파일 겹침0)이고, r3와 첫 r4 생성 때의 BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`와 U2 실행 증거는 그대로 둔다. 아래 hash는 이 초안 작성 시점(2026-12-22~23)에 직접 계산한 raw SHA256이다. S01~S38은 r3 표를 그대로 옮겼고, S22·S32만 현재 raw로 다시 pin했다. S39 이후는 r4에서 새로 쓴 원 기록이다. 수치·ID는 원 기록에서 옮겼고, 이 초안이 직접 관측한 값은 §4에 따로 적었다.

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
| S22 | `build/g04-f3-hold-u2-implementation/fix-r15/report.md` | `bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9` | FIX-R15 PENDING(root). **r4 re-pin(2026-12-22T14:44:20Z 정정판, AUD-R1-01 문구)**. r3 작성 시점 판 `63b7af5f…`는 `fa4c3e0`(S46). R16 뒤 다시 바뀔 수 있음 |
| S23 | `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact23-r1/qa.json` | `ab83a7c674d0b35e507a51c5a4d60175f03ebfdee9464cdf768cdbc3301f6833` | R15 정확23 QA tree `00665b74…` |
| S24 | `build/g04-f3-hold-u2-implementation/fix-r14/qa-exact23-r1/qa.json` | `b71365a6d6e44e00b4bb0b73aaed0b3777eb1b8b3bbf6ea46213f1f7b3219334` | R14 정확23 QA tree `958beea0…` |
| S25 | `build/g04-f3-hold-u2-implementation/fix-r11/history-summary.md` | `63e5fe2c827dad4a7d048146b4c24f2109b6a7d8010a51d9374d66855bf6f523` | R9-CONT/R10/R11 같은 bytes. 단계①~R9-CONT 이력 요약 |
| S26 | `build/g04-f3-hold-u2-product-review/report.md` | `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e` | r1 원문(final에 이미 결속) |
| S27 | `build/g04-f3-hold-u2-product-review/recheck-r2.md` | `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821` | r2(final 결속) |
| S28 | `build/g04-f3-hold-u2-product-review/recheck-r3.md` | `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a` | r3(final 결속) |
| S29 | `build/g04-f3-hold-u2-product-review/recheck-r4.md` | `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` | r4(final 결속) |
| S30 | `build/g04-f3-hold-u2-product-review/recheck-r5.md` | `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a` | r5 CHANGES_REQUESTED U2P-R-05 S2, 6 KILLED (r3 새 결속) |
| S31 | `build/g04-f3-hold-u2-product-review/recheck-r6.md` | `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9` | r6 CHANGES_REQUESTED U2P-R-06 S2, 4 KILLED/1 MASKED (r3 새 결속) |
| S32 | `build/test-g16s-audit-01/report.md` | `240390092b88fe8305d4d5ed1ae8b3bc21d8cb5724e95cd4d9b5e230235b515d` | 의존 단위 보고, 첫 줄 REVIEW_READY r2. **r4 re-pin(14:44:28Z 정정판)**. r3 작성 시점 판 `cfaf44a9…`는 `fa4c3e0`(S46) |
| S33 | `build/test-g16s-audit-01/qa-exact1-r1/qa.json` | `8a56a46010351f456fc97e807d22130726e45d2ded32acf16c210abc0233b4a0` | 정확1 QA 31239 passed·coverage7·wheel |
| S34 | `build/orchestrator-watchdog/fleet-events.log` 297·299·303·305·306·308·310·314·316·318·320·322·324·329·333·334·336행 | 작성 시점 `837fa3f3c83d…`(append-only라 변함) | root U2 VERDICT 시각·결정 |
| S35 | `D:/project/Maestryn/directives/D05-2026-12-08-claude-sessions-resume.md` · `D06-2026-12-22-all-claude-sessions.md` | `f0d1f979f602…` · `a288434870a3…` | D05 root 직접 작성, D06 전 세션 Claude |
| S36 | `build/d06-onboarding/assign-r1-sent.jsonl` p9 항목 | 파일 `7ccc9e3d1633…`, 메시지 sha `f81c9c902fb6…` | root 답변: 독립성은 세션 단위, 같은 pane·다른 세션 표기, D06 예외 기록 |
| S37 | `build/g04-f3-hold-u2-implementation/fix-r15/candidate/` 19파일 | `library.py` `c04e5ce0…`, `recording.py` `d2895f8b…` 등(§4) | 현재 후보 source |
| S38 | `build/g04-f3-hold-u2-docs/final/` `cases-u2.md`·`rows.txt`·`status-updates.json`·`candidate/g04-f3-hold-review.md` | `d5d812e3…`·`b82c467f…`·`10df82b8…`·`93ec8129…` | 생성기가 pin 검증 |
| S39 | `build/g04-f3-hold-u2-product-review/recheck-r7.md` | `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3` | r7 CHANGES_REQUESTED S2 2/S3 3, U2P-R-06 CLOSED, 4 KILLED/1 SURVIVED (r4 새 결속) |
| S40 | `build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json` | `75a575c62ad792d9539b236f4426d2a76e6c05114def30a1b4ee093ae21419b7` | R16-RECHECK-R7, 2026-12-22T14:44:49Z, FIX-R16 pA·r8 pB, 정확23 범위 |
| S41 | `build/g04-f3-hold-u2-docs-review/r3-d06-review-p8.md` | `b843c0121898eec8e2a29a20cc0b8d765db7494c4d023f740e6883c5e76c4702` | r3 p8 검토 CHANGES_REQUESTED S2 2/S3 11. D3R-10 pstats 재집계 |
| S42 | `build/test-g16s-audit-01/review-pa-r1/report.md` | `f681a052e0d8367adf084983532a259f5b694f1565d62efbeecd3b2f3ba1cec1` | 의존 단위 검토 R1 CHANGES_REQUESTED S3 3(AUD-R1-01~03) |
| S43 | `build/test-g16s-audit-01/review-pa-r2/report.md` | `959f2a676eeccca92446221a0da6f354b058f60a0e05884971facd0da2afa970` | 검토 R2 ACCEPTABLE, AUD-R1-01~03 CLOSED |
| S44 | `build/test-g16s-audit-01/publish/publish-spec-result.json` | `ebb53bec9524877529ffae0a4b209769aff823175c3fac3cded375eb106d51da` | 공개 후보 `fb6c500`(parent `cf1e561`, 3파일, `task/test-g16s-audit-01-publish-r2`, PUSHED_VERIFIED는 task 브랜치) |
| S45 | `build/test-g16s-audit-01/publish/docs-review-p8-r1.md` · `-r2.md` | `bb91a0745c0e…` · `3ab5a31a9ba9…` | 공개 문서 검토 R1 S3 2 → R2 ACCEPTABLE |
| S46 | `git show fa4c3e0:<path>` | R15 `63b7af5f…`, AUDIT `cfaf44a9…` | D08 백업판(작성 시점 원 기록) |
| S47 | `build/g04-f3-hold-u2-implementation/fix-r16/report.md` · `case-space.md` | `6e7e133bc0fd…`(2026-12-23 01:03 KST, 갱신 중) · `e8891ff1730d…` | FIX-R16 작성자 중간 보고 BLOCKED(수정 완료, 변이 묶음23 HEAVY 대기, 신규89 3회차 88/89 I10, 전체 suite·coverage 대기). 최종 결과는 `[R16 결과 대기]` |
| S48 | `build/orchestrator-watchdog/fleet-events.log` 293·336~346행 | 작성 시점 `c6b96716…`(346행, append-only) | 문서 2단계(293), 배정 r3(339), 정확25 QA RESOURCE 중단(342·344), AUDIT 검토 게이트 종결·공개 후보(343·345), r6 배정(346) |
| S49 | `build/d06-onboarding/assign-r3-sent.jsonl` · `assign-r6-p9-sent.jsonl` | `3f23788c9d1d…` · `1c30a6b73763…` | r3 배정(FIX-R16·r8), 이번 r4 배정 |
| S50 | `git rev-parse main origin/main` / `git show --stat fb6c500` | r7 재개 뒤 main = origin/main = `fb6c500` | AUDIT 3파일 공개, U2 BASE를 `fb6c500`으로 이동(U2 두 BASE 파일 blob이 `cf1e561`과 같음: assignments `18012d60…`, g04 cases `56cbabf4…`). 첫 r4 생성 때는 main = `cf1e561`이었다 |
| S51 | `build/orchestrator-watchdog/fleet-events.log` 347~351행 | r7 시점 351행 | GS-P01 판정(347), 재부팅 2차 감시기·재개(348·349), AUDIT PUSH cf1e561..fb6c500·CI 51096229121 success3(350, 17:38:59Z), r7 배정(351) |
| S52 | `build/d06-onboarding/assign-r7-sent.jsonl` | 작성 시점 hash는 report.md | r7 지시: r4 재개, AUDIT 공개 반영, AUDIT 행 초안, BASE fb6c500 |

## 2. r3 대비 변경과 근거

발견별 처리는 [response.md](response.md)에 있다. 아래는 문서별 변경 위치와 원 기록 대응이다. r3에서 이어받은 변경(final 대비 C1~C8, 새 행 등)의 근거는 r3 `sources.md` §2(`814bb64a…`)와 같으며 여기서는 반복하지 않는다.

### `docs/implementation/g04-management-commit-boundary.md`

| 절 | r4 변경 | 근거 |
| --- | --- | --- |
| 머리 문단 | 마지막 제출 R15·r7 판정·R16·r8 자리표시, 정확23 근거(결정 scope), 의존 단위 별도 공개, FIX-R16 작성자, r7·r8 세션, 문서 1·2단계 이력 | S39, S40, S44, S48(293), S50 |
| lane | AM3P-01에 단계(FIX-R6-AM3)와 "(pB r5 대조)" | S12, S30 |
| 등록 예산 profile 표 | 선택 기준 명시, FIX-R5 CRLF 신규89 2행 복원, FIX-R6-AM3·R7·R10 전체 6행 추가, R16 자리표시 | S12(`fix-r7/prior-submission/report.md`:67-68), S13(`:113-114`), S17(`:59-60`), final boundary |
| 연결 수명 | r5 대조 범위를 실제 표로 축소 | S30(`recheck-r5.md` 대조 표) |
| 오류 채널 | AM3-R04→R7-THREAD-01→U2-AM4 연결, R7-DEAD-01 결정/FIX-R8 적용 | `fix-r7/remaining-findings.md`:4·9, S14, S04, S03 |
| query-only proof | ACK01 조건화, r7의 06 CLOSED·07 S2·08·09, root R16 결정, 자리표시 | S05, S39, S40 |
| 논리 fence | 작성자 통과·S1 재확인 구분 문장 복원, "부채" 주장 제거 | final boundary, S05 |
| 시험·게이트 | 원 oracle과 관측 정정의 범위 구분, FIX-R5 수치 복원, AUD-R1 정정, 의존 단위 검토·공개 상태, 정확25 QA RESOURCE 중단, U2P-PERF-01 재작성(원 값·p8 재집계·r7·root), 변이 계보 r7·r8, r4 변이 세부와 FIX-R5 인수 hash 복원, U2P-R-10과 root 요구 | S22, S32, S39~S45, S48, final boundary |
| 표현 정리(무해) | "FIFO4 병렬 등록 네 개" → "FIFO 병렬 등록 여러 개"(r3부터, AM2로 F가 5가 돼 수치 표현을 피함) | S01 |

### `docs/testing/g04-unfinished-session-cases.md`(BASE+append)

BASE 133624B `52d2d4d5…`는 byte 그대로다. §19는 final `cases-u2.md`에 C1~C10을 적용하고(`work/cases-replacements-r4.json`), r3 추가분에 r4 치환 17건(`work/edits-cases-additions-r4.json`)과 새 절 "재확인 r7과 R16 결정"(`work/fragments/cases-r7-section.md`)을 더한 것이다.

| 치환/절 | r4 변경 | 근거 |
| --- | --- | --- |
| C1 | 범위·작성자·검토 세션에 R16·r8, 마지막 제출 R15 현재 raw와 백업판 | S22, S40, S46 |
| C6 | r7 행 채움, r8 자리표시 | S39 |
| C7 | "FIX-R6~R16" | S40 |
| C9(새) | 문서 1·2단계와 r3 검토를 이력형으로 | S48(293), S41 |
| C10(새) | 재시도0을 FIX-R3 당시 이력으로, R12 이후 경합 재시도 | S19, S48 |
| 추가분 | 손 기대 범위 구분, r5 두 관찰과 root 요약 분리, R15 re-pin, R15 주장과 r7 판정 분리, AUD-R1 정정·26의 성격·검토·공개 상태, U2P-PERF-01 재작성, r7 변이 행, r7·R16 절, 현재 상태 문단 | S22, S30, S32, S39~S45, S48 |

### `docs/reviews/g04-f3-hold-review.md`

새 머리말(`work/fragments/review-preface.md`) + 결속 줄 + r1~r7 원문 byte 그대로. r1~r4는 final 조립본 bytes와 같음을 생성기가 확인했다. r5·r6은 r3과 같고 r7이 새로 붙었다. recheck-r8 원문은 아직 없어 붙이지 않았다.

| 변경 | 근거 |
| --- | --- |
| 머리 문단과 세션 기록: FIX-R16 pA, r7·r8 pB 같은 pane 다른 세션 | S40, S49 |
| FIX-R5 항목: 결과 수치와 "자기 최종 승인0" 복원 | final review-preface |
| 결정 목록: R16-RECHECK-R7 추가, R7-DEAD-01 적용 주체, R12-ACK01·R13HAND01 조건 | S40, S04, S14, S05, S06 |
| 제출 목록: R15 re-pin과 백업판, R16 자리표시 | S22, S46 |
| 의존 단위 항목: 현재 raw, R1·R2, 공개 후보와 문서 검토, main 공개 대기 | S32, S42~S45, S50 |
| 정확25 QA 중단 항목(새) | S48(342·344) |
| 문서 검토 항목: final 1·2단계와 r3 검토 | S48(293), S41 |
| 판정 표: r5 행 귀속, r7 행, r8 자리표시 | S30, S39 |
| 인수 문단과 원문 SHA 목록 7개, 결속 줄 r7 | S26~S31, S39 |
| 제목 "제품 판정과 root 제품 후보 인수"(r3부터): FIX-R5 인수가 뒤에 다시 열려 "최종"을 뺐다 | S07 |

### `docs/collaboration/assignments.md`(BASE+15행+상태 칸3)

삽입 15행의 ID와 순서는 r3과 같다. 역변환하면 BASE와 같다(생성기 assert).

| 행 | r4 변경 | 근거 |
| --- | --- | --- |
| D05-D06-U2-ROLE-CHANGE | FIX-R16 pA·r7/r8 pB·문서 r3/r4, r3 배정 영수증 | S49 |
| G04-F3-HOLD-U2-ROOT-DECISIONS | R16-RECHECK-R7 추가, R7-DEAD-01 적용 FIX-R8, ACK01 capture·GS02 조건, R13HAND01 엄격 oracle 보존 | S40, S14, S05, S06 |
| G04-F3-HOLD-U2-QA-R1 | "FIX-R6~R16" | S40 |
| G04-F3-HOLD-U2-IMPLEMENTATION | 토큰 `FIX_R16_ASSIGNED`, R15 re-pin, R16 자리표시, 정확25 RESOURCE | S22, S40, S48 |
| G04-F3-HOLD-U2-PRODUCT-REVIEW | 토큰 `CHANGES_REQUESTED_R7_FIX_R16_PENDING`, r7 요약, r8 자리표시 | S39, S40 |
| U2P-PERF-01 | 토큰 `OPEN_S2_FIX_IN_R16`, 분류 주체, 원 값·p8 재집계, r7 측정·root 결정 | S22, S39, S40, S41 |
| G04-F3-HOLD-U2-PUBLISH | 토큰 `DOC_R4_DRAFT_R16_PENDING`, 문서 r3 검토, 정확25 RESOURCE, D08 백업 85a16d4, 의존 단위 상태, 선공개 근거를 fix-r15 보고로 귀속 | S22, S41, S44, S45, S48, S50 |
| 상태 칸 G04-F3-HOLD-U1-U2-PROGRESS | `U1_PARTIAL_INTAKEN_U2_R16_PENDING` | S39, S40 |
| 그 밖의 8행과 상태 칸 2개 | r3과 같음 | r3 sources §2 |

### r7 반영(재부팅 2차 뒤)

| 변경 | 근거 |
| --- | --- |
| BASE를 `fb6c500`으로 이동: 생성기 BASE 상수, boundary·머리말 머리 문단, 사례 치환 C11(기준 문장), PUBLISH 행 참조 칸. U2 실행 증거는 `cf1e561` 기준 그대로라고 밝힘 | S50, S51 |
| 의존 단위 "main 공개 대기" 6곳 → "main `fb6c500` 공개, CI 51096229121 success3" | S51(350), S44 |
| 배정표에 `TEST-G16S-AUDIT-01` 행 초안 추가(16번째 삽입 행, PUBLISH 뒤) | S32, S42~S45, S51 |
| 치환 기록 `work/r7-audit-base-edits.json`(18건) | — |

## 3. 자리표시

| 자리표시 | 위치 수(boundary/cases/review/assignments) | 채울 근거 |
| --- | --- | --- |
| `[R16 결과 대기]` | 7/5/3/6 | FIX-R16 작성자 보고(`build/g04-f3-hold-u2-implementation/fix-r16/` 결과), 정확 tree QA, 공개 SHA, 같은 SHA CI |
| `[r8 판정 대기]` | 4/7/3/5 | pB `build/g04-f3-hold-u2-product-review/recheck-r8.md`(예정)와 root 판정. 검토 문서에는 R8 verbatim 절을 생성기 `REVIEWS`에 더해 붙인다 |

옛 자리표시 `[r7 판정 대기]`·`[정확25 QA 결과 대기]`는 네 후보 모두 0건이다(생성기 RETIRED assert).

## 4. 이 초안이 직접 관측한 값

- `git show fa4c3e0:<path> | sha256sum`으로 D08 백업판 R15 `63b7af5f…`, AUDIT `cfaf44a9…`를 확인했다.
- `git rev-parse main` = `cf1e561`, `git log --all`에서 `fb6c500`·`0174143`·`85a16d4`·`fa4c3e0`·`7b692a7`을 확인했다(main 공개 대기).
- `fix-r15/report.md`:81의 cProfile 문구가 아직 정정되지 않았음(read 30,424회·16.3초)을 확인했다. p8 재집계 값은 S41에서 옮긴 것이며 내가 pstats를 다시 돌리지 않았다.
- `fix-r16/report.md`는 r4 첫 생성 뒤 나타났고 작성 기준 시각(01:03 KST) 판 `6e7e133b…`의 첫 줄은 BLOCKED다(사실 대조 F7). 최종 결과는 아직 없어 `[R16 결과 대기]`를 유지하고 중간 보고를 시각과 함께 적었다. `recheck-r8.md`는 없다.
- 같은 세션 하위 에이전트의 사실 대조 `factcheck.md`(MISMATCH 6/OVERSTATED 1/MATCH 54)를 원문으로 확인해 `work/factcheck-fixes-r4.json`(15건)과 생성기 C1·C9로 반영했다. 비작성자 검토가 아니다.
- `recheck-r7.md`에 CR 0, build Markdown 링크 0(공백 있는 대상 `D[db_row_only](fence 쪽이 값을 반환)` 1건은 CommonMark 링크가 아님)을 확인했다.
- 생성기 `work/make_r4.py`, 검사기 `work/check_r4.py`(표 열·링크·금지 패턴, BASE 545행 기존 열 불일치 1건은 pre-existing). 제품 시험·QA·변이 실행은 하지 않았다.
- r3에서 이어받은 관측(`audit-global-policy.json` 등)은 r3 sources §4와 같다.
