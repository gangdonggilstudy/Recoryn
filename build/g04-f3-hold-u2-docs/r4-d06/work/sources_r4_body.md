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
