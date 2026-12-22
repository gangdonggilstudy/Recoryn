# G04-F3-HOLD-U2-DOCS-R4 — p8 검토 발견별 대응표

대상 검토: `build/g04-f3-hold-u2-docs-review/r3-d06-review-p8.md` raw `b843c0121898eec8e2a29a20cc0b8d765db7494c4d023f740e6883c5e76c4702`(CHANGES_REQUESTED, S2 2 / S3 11, 관찰 7). 작성 rcy-claude-p9(w5:p9). 처리 상태는 작성자 주장이며, 종결은 검토자 재확인과 root 판정으로 정한다.

치환 기록:
- 사례 §19 추가분: `work/edits-cases-additions-r4.json`
- final §19 조각 치환 C1~C10: `work/cases-replacements-r4.json`
- 생성기 변경: `work/patch_make_r4.py`
- r3→r4 후보 diff: `work/diffs/r3-to-r4-*.diff`

boundary와 머리말은 조각을 직접 고쳤으므로 diff로 확인한다.

## 1. 발견별 처리

| ID | 심각도 | 처리 | r4 위치(후보) |
| --- | --- | --- | --- |
| D3R-01 | S2 | **FIXED.** "capture 경로와 GS02 계약은 바꾸지 않았다"를 "R12-ACK01은 … 바꾸지 않는 것을 조건으로 했다"로 고쳤다. 그 뒤에 r7의 U2P-R-06 CLOSED와 U2P-R-07(S2, capture scope 재조정 상실, R11 대비 성공→거부), root R16 결정(재조정 생략 조건 축소), 충족 여부 `[R16 결과 대기]`·`[r8 판정 대기]`를 적었다 | boundary "비capture 조회의 query-only proof" 절. 사례 §19 "재확인 r7과 R16 결정" 표 |
| D3R-02 | S2 | **FIXED.** U2P-PERF-01의 `OBSERVATION` 토큰을 `OPEN_S2_FIX_IN_R16`으로 바꿨다. 분류 주체를 "작성자 root"로 밝혔다. 원 기제 설명("lane 진입마다")을 r7의 정정(문장·fetch·커서 행마다, loan 없는 읽기의 문장별 R 연결)과 측정, root의 S2 수락·P2·P1·P3~P5 분리로 바꿨다. 구현은 `[R16 결과 대기]`, 재확인은 `[r8 판정 대기]` | 배정표 U2P-PERF-01 행. boundary "DDL·시험·남은 게이트" 절. 사례 §19 FIX-R14~R15 절과 r7 절 |
| D3R-03 | S3 | **FIXED.** "현재 후보 = FIX-R15"를 "마지막 작성자 제출 FIX-R15, r7 CHANGES_REQUESTED, FIX-R16(pA)·r8(pB) 진행"으로 고쳤다. 자리표시는 `[R16 결과 대기]`·`[r8 판정 대기]`다. 머리말의 인수 문단을 다시 썼다. 배정표 IMPLEMENTATION 토큰은 `FIX_R16_ASSIGNED`, U1-U2 상태는 `U1_PARTIAL_INTAKEN_U2_R16_PENDING`으로 바꿨다 | boundary 머리 문단, 머리말 3·5행과 인수 문단, 사례 C1·"현재 상태" 문단, 배정표 3행 |
| D3R-04 | S3 | **FIXED.** boundary 변이 계보에 r7 K4/SURVIVED1과 M05 설명을 넣었다. 사례 변이 표에 r7 M01~M05와 r8 자리를 넣었다. R15 주장 "엄격 제어·쓰기 기대를 약화하지 않았다"는 r7의 확인(엄격 oracle 약화 없음)과 U2P-R-10(판별력 공백)으로 나눠 적었다 | boundary 마지막 두 문단. 사례 "재확인 r5~r7의 변이"·FIX-R15 문단·C6 |
| D3R-05 | S3 | **FIXED.** 다음 네 가지를 고쳤다(AUD-R1-01·02와 같은 정정). 머리말에는 R1·R2 hash를 적었다 | boundary 시험 절, 사례 FIX-R14~R15 절, 머리말 의존 단위 항목 |
| | | - "Job 전이"를 "Job 전이 일부(claim, block_pending, 명시 계속), fail은 acknowledgement 경로라 거부되지 않음"으로 바꿨다 | |
| | | - 만료 조건을 "S 구간이 영수증 시작 후 30초를 넘는 실행"으로 바꿨다 | |
| | | - 26 FAIL에 "실행 속도에 따라 달라지는 1회 수치, pA 독립 재현은 53"을 붙였다 | |
| | | - 비작성자 검토 상태를 R1 CHANGES_REQUESTED → R2 ACCEPTABLE, 첫 줄 "REVIEW_READY r2"로 맞췄다 | |
| D3R-06 | S3 | **FIXED.** S22·S32를 현재 raw(`bc3228b2…`, `24039009…`)로 다시 pin하고, 작성 시점 판(`63b7af5f…`, `cfaf44a9…`)이 D08 백업 commit `fa4c3e0`에 있음을 적었다. 백업판 hash는 `git show fa4c3e0:<path> | sha256sum`으로 직접 확인했다. 공개 전 다시 pin해야 하는 사정은 그대로다(R15 보고가 R16 뒤 또 바뀔 수 있음) | sources.md §1, 머리말, 사례 C1·FIX-R15 문단, 배정표 IMPLEMENTATION 행 |
| D3R-07 | S3 | **FIXED(복원).** 다음을 되살렸다 | boundary profile 표·논리 fence 절·시험 절·마지막 문단·머리 문단, 머리말 FIX-R5 항목 |
| | | - boundary profile 표: FIX-R5 CRLF 신규89 I09/I10 두 행 | |
| | | - 논리 fence 절: "작성자 통과는 pB의 최종 S1 재확인과 구분" 문장 | |
| | | - 시험 절: FIX-R5 89/2302/36/288 | |
| | | - 마지막 문단: r4 변이 세부(정상 control4, harness INVALID1 비계수, M01→D08, P10 MASKED 보존)와 FIX-R5 인수 근거 hash | |
| | | - 머리 문단: 문서 1단계 범위 문장(2단계까지 이력형으로) | |
| | | - 머리말: FIX-R5 결과 수치와 "자기 최종 승인0" | |
| | | 의미상 무해한 표현 변경(결속 줄 라벨, 머리말 제목, "FIFO 병렬 등록 여러 개")은 sources §2에 이유를 적었다 | |
| D3R-08 | S3 | **FIXED.** 귀속 세 곳을 고쳤다 | boundary 연결 수명 절·오류 채널 절, 사례 r5 행, 머리말 r5 행 |
| | | - r5 대조 범위를 실제 표(`:memory:` 수명, 시계·Job lock)로 줄였다. busy_timeout·literal 복원은 작성자 보고에만 근거한다고 밝혔다 | |
| | | - R7-DEAD-01은 "채택 결정, 적용 FIX-R8"로 고쳤다 | |
| | | - r5 행은 4385 실행(stop 거부, INTERRUPTED/v2/g3·chunk0)과 별도 8행(첫 ValidationError→SEALER_FAILED)의 두 관찰로 나누고, 한 사슬로 묶은 것을 root 요약(fleet 15:29Z)으로 귀속했다 | |
| D3R-09 | S3 | **FIXED.** 표의 선택 기준을 밝혔다(FIX-R5 이력 6행 + AM2 이후 작성자 전체 CRLF suite 실행 전부). 빠졌던 FIX-R6-AM3·FIX-R7·FIX-R10 전체 행 6개를 원 보고 값으로 더했다. FIX-R7 I09 E_max 1.966550이 표의 최대다 | boundary 등록 deadline·예산 절 |
| D3R-10 | S3 | **FIXED(원 기록 정정 대기).** 원 보고의 "read 30,424회·누적16.3초"를 원 기록 값으로 남기고, p8 pstats 재집계(read 30,424회 16.00초, check 30,415회 16.32초)를 함께 적었다. 원 기록 정정은 root 몫이라고 밝혔다. `fix-r15/report.md`:81은 아직 정정되지 않았다(직접 확인) | boundary 시험 절, 사례 FIX-R14~R15 절, 배정표 U2P-PERF-01 행 |
| D3R-11 | S3 | **FIXED.** 치환 C9·C10을 더했다 | 사례 §19 C1 꼬리·FIX-R2~R5 절 |
| | | - C9: "문서1단계 … 별도2단계 검토 대상"을 이력형으로 바꿨다(1단계 `04362291…`, 2단계 `e6daf44a…` fleet 293, r3 검토 `b843c012…`, r4 검토는 별도) | |
| | | - C10: "…재시도0이며"를 "재시도는 FIX-R3 당시0이었고, FIX-R12부터 비capture try 경합만 1 ms·≤1000·1초 재시도"로 바꿨다 | |
| D3R-12 | S3 | **FIXED.** PRODUCT-REVIEW 상태 토큰을 `CHANGES_REQUESTED_R7_FIX_R16_PENDING`으로 확정하고, r8 자리표시는 참조 칸과 본문에만 두었다 | 배정표 PRODUCT-REVIEW 행 |
| D3R-13 | S3 | **FIXED.** 세 가지를 고쳤다 | sources.md §2, boundary 시험 절, 배정표 PUBLISH 행 |
| | | - ① sources §2 lane 행에 AM3P-01의 출처 S30(r5)과 S12를 넣었다. boundary 문장에도 "(pB r5 대조)"를 붙였다 | |
| | | - ② sources의 "손 기대 정정3건"을 boundary의 4범주(AM2 재유도, R8HAND01, R9HAND02+사전 승인, R13HAND01)와 맞췄다 | |
| | | - ③ "선공개 가능(그 보고)"을 "선공개 가능(fix-r15/report.md)"으로 고쳤다 | |

## 2. 관찰 처리

| 관찰 | 처리 |
| --- | --- |
| 1 `[정확25 QA 결과 대기]` 근거 | 자리표시를 없앴다. "정확25 QA는 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z), 재실행 0"이라는 사실과 "FIX-R16 후보의 정확 tree QA [R16 결과 대기]"로 바꿨다. D08 백업 `task/g04-f3-hold-u2 85a16d4`(R15 정확25 tree, main 아님)를 PUBLISH 행에 적었다 |
| 2 SA1-10 "부채" 근거 | "query-only proof도 fence와 부채를 정리하지 않는다"를 "query-only proof는 fence를 지우지 않는다(R12-ACK01 'WITHOUT clearing the fence')"로 바꿨다. 근거 없는 부채 주장은 뺐다 |
| 3 정확 23 vs 25 | root 결정 R16-RECHECK-R7의 scope "within the existing exact 23 files"를 근거로 23을 유지했다. TEST-G16S-AUDIT-01은 자체 공개 후보 `fb6c500`(3파일)을 가진 별도 단위라고 적었다 |
| 4 SA2-11 손 기대 범위 | "기존 시험의 손 기대(원 oracle) 변경은 root 채택분뿐"이라고 범위를 밝혔다. 신규 관측 가정 정정(R7OBS01, R11P01 등)은 root 사전 위임 아래의 작성자 정정이며 원 FAIL 보존이라고 구분했다(boundary·사례 모두) |
| 5 R13HAND01 엄격 경로 조건·BASE 행 | ROOT-DECISIONS 행에 R13HAND01의 엄격 진입 oracle 보존 조건과 R12-ACK01의 capture 경로·GS02 불변 조건을 넣었다. 다음 두 BASE 행은 이 단위의 변경 범위(삽입 행과 상태 칸 3개) 밖이라 고치지 않았다. root가 정할 사항으로 report에 남겼다 |
| | - G04-F3-HOLD 행(BASE 69행, r3 후보 84행)의 "설계는 Codex 별도 배정"(세션 칸) |
| | - RCY-D04-ROLES 행(BASE 84행, r3 후보 99행)의 "ACTIVE" |
| 6 SA2-07 exact8 11회 | "U2 이전 QA 11회(원 보고 표기 'exact8 QA 11회'. p8 검토에 따르면 그중 1회는 exact4)"로 고쳤다 |
| 7 AM3-R04 연결 | boundary 오류 채널 절에 연결을 적었다. R04 잔여 2건(START census)은 FIX-R7에서도 FAIL이었다(R7-THREAD-01). FIX-R8이 그 원인을 GS11-X-UI의 비동기 close로 찾았고, U2-AM4(R8SCOPE01)로 해소됐다 |

## 3. 배정이 요구한 새 사실의 반영

| 사실 | 반영 |
| --- | --- |
| pB recheck-r7 `92c082d4…` | boundary·사례·머리말·배정표 전부. 검토 문서에 R7 원문을 byte 그대로 결속했다(7번째 verbatim 절). 머리말 판정 표에 r7 행이 들어가고, r8 행은 자리표시다 |
| root 판정 `decision-r16-recheck-r7.json` `75a575c6…` | 사례 "재확인 r7과 R16 결정" 표(발견별 verdict), boundary의 U2P-R-07~09·PERF-01·R-10 문단, 배정표 ROOT-DECISIONS·IMPLEMENTATION·PRODUCT-REVIEW·U2P-PERF-01 행 |
| TEST-G16S-AUDIT-01 검토 R1·R2와 공개 후보 | 다음을 반영했다. 근거로 main=`cf1e561`을 확인했다(`git rev-parse main`) |
| | - R1 `f681a052…` CHANGES_REQUESTED S3 3 → R2 `959f2a67…` ACCEPTABLE |
| | - 공개 후보 `fb6c500`(parent `cf1e561`, 3파일, `task/test-g16s-audit-01-publish-r2`) |
| | - 문서 검토 p8 R1 `bb91a074…` → R2 `3ab5a31a…` ACCEPTABLE |
| | - "main 공개 대기" |
| FIX-R15 보고서 정정(AUD-R1-01 문구) | 현재 raw `bc3228b2…`의 63행 정정 문구("claim, block_pending, 명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 진행)")를 따랐다 |
| 자리표시 | `[R16 결과 대기]`(FIX-R16 구현·시험 결과, 정확 tree QA, 공개 SHA, CI)와 `[r8 판정 대기]`(recheck-r8)만 남겼다. 옛 자리표시 `[r7 판정 대기]`·`[정확25 QA 결과 대기]`는 0건이다(생성기 assert). r4 첫 생성 뒤 `fix-r16/report.md`가 나타났다(01:03 KST 판 `6e7e133b…`, 첫 줄 BLOCKED). 최종 결과가 아니어서 `[R16 결과 대기]`는 유지하고, 중간 보고를 작성 기준 시각과 함께 사실로 적었다(§4 F7). `recheck-r8.md`는 없다 |

## 4. 같은 세션 사실 대조 반영(비작성자 검토 아님)

하위 에이전트 1개가 r3 대비 바뀐 문장을 원 기록과 대조했다(`factcheck.md`, MISMATCH 6 / OVERSTATED 1 / MATCH 54). 7건 모두 원문으로 다시 확인한 뒤 `work/factcheck-fixes-r4.json`(15건)과 생성기 C1·C9로 반영했다.

| ID | 내용 | 반영 |
| --- | --- | --- |
| F1 | 관측 가정 정정 예시 "R11P01"은 작성자 구현 오류다(`fix-r11/implementation-history.md`:5). 신규 observer 정정은 R11OBS02다 | "신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)"으로 나눴다. 근거 없는 "root 사전 위임"은 뺐다 |
| F2 | R8HAND01·R9HAND02·R8/R9 사전 승인은 새 subtrace·행의 기대라 "기존 시험의 원 oracle" 범위와 맞지 않는다 | 기존 시험의 원 oracle 변경(AM2 F 의존 값, R13HAND01)과 새 subtrace·행의 첫 기대 정정(R8HAND01·R9HAND02·사전 승인)으로 나눴다 |
| F3 | 문서 1단계는 조립 전 후보3·행 조각·메시지만 봤고, 조립은 2단계가 봤다 | boundary·사례 C9·머리말의 표현을 단계별 범위로 고쳤다 |
| F4 | AUDIT 문서 검토 R1의 대상은 첫 후보 `0174143`이고, `fb6c500`은 R1 정정 뒤의 새 후보로 R2가 ACCEPTABLE이다 | 사례·머리말의 순서와 귀속을 고쳤다 |
| F5 | 15:01:39Z는 fleet 342의 진행 기록이고 RESOURCE 기록은 344(15:15:32Z)다 | 세 곳 모두 "15:01:39Z 진행 기록·15:15:32Z 자원 기록"으로 고쳤다 |
| F6 | R15 첫 줄은 PENDING이다 | IMPLEMENTATION 행을 "R6~R14 BLOCKED/REVIEW_READY·R15 PENDING 이력"으로 고쳤다 |
| F7 | `fix-r16/report.md`가 생겼다(중간 보고 BLOCKED) | 반영 방식은 root가 정할 일이다. 이 판은 작성 기준 시각(01:03 KST)을 밝히고 다음과 같이 적었다. 최종 결과 자리표시 `[R16 결과 대기]`는 유지했다 |
| | | - "재확인을 받은 마지막 작성자 제출은 FIX-R15" |
| | | - 중간 보고 BLOCKED의 요지(수정 완료, 변이 묶음23 HEAVY 대기, 신규89 3회차 88/89·I10 원인 미확정, 전체 suite·coverage 대기) |
| | | - 배정표 IMPLEMENTATION 토큰 `FIX_R16_AUTHOR_BLOCKED` |

## 5. r7 지시 반영(재부팅 2차 뒤 재개)

| 지시 | 반영 |
| --- | --- |
| r4 폴더에 남은 것부터 이어서 끝냄 | 재부팅 전 후보 4개·sources·response·factcheck와 작업 자료가 그대로 있음을 확인했다(`report.md`만 없었음). 그 위에 아래를 반영해 다시 생성했다 |
| TEST-G16S-AUDIT-01이 main `fb6c500`으로 공개(CI 51096229121 success3) | boundary·사례·머리말·배정표의 "main 공개 대기" 6곳을 공개 사실로 바꿨다(fleet 2026-12-22T17:38:59Z PUSH 행) |
| AUDIT 행 초안을 U2 문서 commit에 함께 넣음 | 배정표 삽입 행에 `TEST-G16S-AUDIT-01`(PUSHED_CI_SUCCESS)을 더했다(16행). 내용: 정확3파일, CI, 결함·수정 요지, 검토 R1→R2와 공개 문서 R1(0174143)→R2(fb6c500), 전사 출처 |
| U2 BASE를 `fb6c500`으로 이동(겹침0) | 생성기 BASE 상수를 바꿨다. U2가 바꾸는 두 BASE 파일의 blob이 `cf1e561`과 같음을 확인했다(assignments `18012d60…`, g04 cases `56cbabf4…`). 다음 문장을 고쳤다. 실행 증거는 `cf1e561` 기준이라고 밝혔다 |
| | - boundary·머리말 머리 문단 |
| | - 사례 C11(기준 문장) |
| | - PUBLISH 행 참조 칸 |

치환 기록은 `work/r7-audit-base-edits.json`(18건)이다.
