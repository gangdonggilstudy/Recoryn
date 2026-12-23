집계 — MATCH 외 발견 13건: STALE_RISK 5 / MISMATCH 4 / OVERSTATED 2 / UNSUPPORTED 1 / 형식 1. 심각도 후보: S2 1 / S3 12. C1~C8 치환 8/8 일치, 의도하지 않은 변경 0. (SA2 하위 에이전트 초안. 최종 판정은 상위 p8이 다시 확인한다.)

# SA2 발견 초안 — U2 문서 r3 사례 §19·배정표 행 전사 대조

- 대상: `build/g04-f3-hold-u2-docs/r3-d06/candidate/g04-unfinished-session-cases.md` §19(줄 1197~1409), `candidate/assignments.md` 변경 행(줄 42~49, 63; 84는 final과 같음).
- 경로 약칭: **C** = `build/g04-f3-hold-u2-docs/r3-d06/candidate/g04-unfinished-session-cases.md`, **A** = `build/g04-f3-hold-u2-docs/r3-d06/candidate/assignments.md`, `impl/` = `build/g04-f3-hold-u2-implementation/`, `pr/` = `build/g04-f3-hold-u2-product-review/`, `scope/` = `build/g04-f3-hold-u2-scope/`, `fleet` = `build/orchestrator-watchdog/fleet-events.log`.
- 시점: 후보 4개 mtime 2026-12-22 23:27:28~29 KST(14:27Z). 그 뒤 생긴 원 기록: `pr/recheck-r7.md`(23:30 KST), `scope/decision-r16-recheck-r7.json`(at 14:44:49Z), fleet 339행(14:45:36Z, FIX-R16 배정·r7 수락), `impl/fix-r15/report.md` 갱신(23:44, 현재 `bc3228b2…`), `build/test-g16s-audit-01/report.md` 갱신(23:44, 현재 `24039009…`). 작성 시점보다 먼저 있던 것: `build/test-g16s-audit-01/review-pa-r1/report.md`(23:15:15 KST, CHANGES_REQUESTED S3×3).
- 작성자 사실 대조(`factcheck/A.md`·`B.md`·`work/factcheck-fixes-*.json`)는 읽지 않았다.

## 1. 발견 표

| ID | 위치(후보 파일:줄 · 인용) | 원 기록(파일:줄 · 인용) | 분류 | 심각도 후보 | 수정 제안 |
| --- | --- | --- | --- | --- | --- |
| SA2-01 | A:47 U2P-PERF-01 상태 칸 "OBSERVATION — … 정확성 결함 아님, 제품 수준 수용은 비작성자 검토·PM 판단, r7 의견 [r7 판정 대기]". 함께 C:1386 "U2P-PERF-01 관찰: … 정확성 결함으로 분류하지 않았다. … r7의 의견은 [r7 판정 대기]다" | `pr/recheck-r7.md:20` "U2P-PERF-01\|**S2**\|OPEN\|…사용자 관측 성능 회귀"; `scope/decision-r16-recheck-r7.json:14` "ACCEPT as S2 to fix in U2 before publish"; fleet 339행. 작성 시점 근거는 `impl/fix-r15/report.md:76~83`(작성자 관찰) | STALE_RISK | **S2** | 상태 토큰 자체가 확정형(OBSERVATION)이고 자리표시는 설명 끝 "r7 의견"에만 있다. r7을 채울 때 설명만 바꾸면 공개 전 수정 대상 S2가 "관찰"로 남는다. 토큰에도 자리표시를 두거나(예: `OBSERVATION_R7_PENDING`), "root/PM 판정 [r7 판정 대기]"를 함께 둔다. "정확성 결함 아님"은 작성 시점에는 작성자 root의 분류이므로 주체를 적는다. 근거 칸에 hash(`fix-r15/report.md` 작성 시점 `63b7af5f…`, 또는 prof 파일)를 넣는다(근거 누락) |
| SA2-02 | C:1200(C1) "현재 작성자 입력은 FIX-R15 `fix-r15/candidate/`19파일과 report `63b7af5f…`(작성 시점 raw)다", "구현은 단계①~④·FIX-R1~R13이 pA, FIX-R14·R15가 root". C:1409 "FIX-R15 작성자 보고는 PENDING이다" | `scope/decision-r16-recheck-r7.json:17` "author_of_fix": "rcy-claude-pa (w5:pA) for FIX-R16; non-author recheck r8 by rcy-claude-pb"; fleet 339행 "G04-F3-HOLD-U2-FIX-R16"; 현재 `impl/fix-r15/report.md` sha256 `bc3228b2…`(≠`63b7af5f…`) | STALE_RISK | S3 | r7 판정 뒤 FIX-R16(pA)과 r8이 이어지므로 "현재 작성자 입력"·작성자 목록·"PENDING" 단정에 자리표시가 없다. 현재형 문장에 `[r7 판정 대기]`(또는 "작성 시점")를 붙이고, 공개 전 S22 재pin을 명시한다 |
| SA2-03 | A:45 IMPLEMENTATION 상태 토큰 "PENDING_R15 — …", 세션 칸 "w5:pA 단계①~④·FIX-R1~R13 / rcy-claude04 FIX-R14·R15(D05)", 근거 칸 "…→R15 63b7af5f·fix-r15/candidate/19". A:63 U1-U2-PROGRESS 토큰 "U1_PARTIAL_INTAKEN_U2_R15_PENDING" | SA2-02와 같음(decision-r16:17, fleet 339행). `impl/fix-r15/report.md` 현재 hash `bc3228b2…` | STALE_RISK | S3 | FIX-R16이 들어오면 두 토큰과 세션·근거 칸이 바뀐다. r7 반영 때 함께 고칠 대상으로 자리표시나 "작성 시점" 표기를 두고, `63b7af5f`는 재pin 대상이라고 적는다(작성자 report.md 확인 사항 2와 같은 위험) |
| SA2-04 | A:46 PRODUCT-REVIEW 상태 칸 "[r7 판정 대기] — r4 RECHECKED_ACCEPTABLE OPEN0/…" | H03 표 관례: A:54~99의 상태 칸은 모두 대문자 토큰 + " — " 설명(예 A:60 "ACCEPTABLE_OPEN0_ROOT_INTAKEN — …") | 형식 | S3 | 토큰 자리를 자리표시가 차지한다. 임시 토큰을 두고 자리표시는 설명으로 옮긴다(예: `CHANGES_REQUESTED_R6_R7_PENDING — … r7 [r7 판정 대기]`). 작성자 report.md도 같은 점을 밝혔다 |
| SA2-05 | C:1357 r5 행 "첫 오류는 capture의 `ValidationError('Cannot verify writer deletion intent')`→SEALER_FAILED→INTERRUPTED/v2/g3·chunk0·stop 거부" | `pr/recheck-r5.md:5`(4385 실행의 실패는 stop의 STOP_REQUIRES_ACTIVE_SESSION, "원인이 같다고 단정하지 않는다"), `:7`(그 DB가 INTERRUPTED/v2/g3·chunk0), `:9`(별도 8행 한정 재현의 실패 행에서 `_fail` 첫 ValidationError→SEALER_FAILED, "관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다", "재현됨/원인 미확정"). 같은 사슬은 root 요약 fleet 314행에 있다 | OVERSTATED | S3 | r5가 일부러 나눈 두 실행의 관찰을 한 인과 사슬로 합쳐 r5 사실처럼 적었다. "4385 실행의 실패 DB는 INTERRUPTED/v2/g3·chunk0·stop 거부, 별도 8행 재현의 실패 행에서 첫 `_fail`은 ValidationError→SEALER_FAILED(r5는 원인 미확정으로 기록, 사슬 요약은 root fleet 314행)"로 나눈다 |
| SA2-06 | C:1386 "최대 항목은 U2에서 새로 생긴 `_library_db._DatabaseIdentity.read`(DATABASE_REPLACED 확인)로 30,424회·누적16.3초다". A:47 "최대 항목 30,424회·누적16.3초" | raw `build/test-g16s-audit-01/prof/mod-u2-fix-crlf.prof`(pstats 직접 집계): `_library_db.py:101 read` ncalls 30,424·cum **16.00초**, `_library_db.py:108 check`(DATABASE_REPLACED raise) ncalls 30,415·cum **16.33초**. 소스 정의는 `impl/fix-r15/candidate/src/recoryn/storage/_library_db.py` `_DatabaseIdentity.read`/`check`. 전사 출처 `impl/fix-r15/report.md:81`도 같은 혼합 | MISMATCH | S3 | 후보는 원 보고를 그대로 옮겼지만, 원 보고 자체가 read의 호출 수와 check의 누적 시간을 섞었다. "read 30,424회·누적16.0초(이를 부르는 check 30,415회·누적16.3초)"로 쓰거나 "fix-r15 보고 기준"으로 귀속한다. 총계 BASE 11.78초/U2 34.89초와 S 180 case(runtest 180회)는 raw와 일치한다 |
| SA2-07 | C:1386 "S 구간 누적 시간은 U2 이전 exact8 QA 11회에서 7.0~11.9초" | 직접 재계산(junit의 G16-S 180 case 시간 합): exact8 junit 10개(`build/g09a-*-qa/exact8-*/junit.xml`, 7.00~11.85초) + exact4 1개(`build/g04-f3-ci-fix-qa/exact4-r1/junit.xml`, 8.93초) = 11회. 전사 출처 `impl/fix-r15/report.md:77` | MISMATCH(추정) | S3 | 범위 7.0~11.9초는 맞다. 11회 중 1회가 exact4로 보인다. "U2 이전 전체 QA 11회(exact8 10·exact4 1)"로 고치거나 원 보고 표기라고 귀속한다. 깊이 6 밖의 다른 junit이 있을 가능성은 배제하지 못했다 |
| SA2-08 | C:1384 "S 구간이 30초를 넘기면 Job 전이가 HISTORY_UNAVAILABLE로 거부된다", "6초 BASE 원 시험은 26 FAIL … 8초 U2 원 시험은 78 FAIL", "비작성자 검토(pA TEST-G16S-AUDIT-01-REVIEW-R1, 2026-12-22 배정)는 별도다", "보고 첫 줄은 REVIEW_READY(작성자 게이트)다" | `build/test-g16s-audit-01/review-pa-r1/report.md:1`("CHANGES_REQUESTED … S3 3", 23:15:15 KST로 후보보다 먼저 존재), `:126` AUD-R1-01("`fail`은 거부되지 않는다", 같은 문구가 `fix-r15/report.md` 1항에도 있음), `:127` AUD-R1-02(c)("26 FAIL은 실행 속도에 따라 달라지는 1회 수치(독립 재현 53)"). 현재 `build/test-g16s-audit-01/report.md:1`은 "REVIEW_READY r2 — … pA 검토 R1(CHANGES_REQUESTED, S3 3건…)", `:7`과 `impl/fix-r15/report.md:63`은 "claim, block_pending, 명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 진행한다…)"로 정정됨 | STALE_RISK(원 기록 갱신) | S3 | "Job 전이"를 "claim·block_pending·명시 계속(fail 제외)"으로 좁힌다. 26/78 FAIL은 "1회 실행 수치, 속도 의존"이라고 적는다(raw junit 재계산 26·78은 일치). 비작성자 검토 R1의 판정(CHANGES_REQUESTED S3×3, 문구만)과 보고 r2를 반영하거나 "작성 시점"을 명시한다 |
| SA2-09 | C:1382 "기존 L21 노드 안 `_r15_query_only_branches`가 R12/R13 query-only 분기(오류·경합·page 경로)를 손 oracle로 덮는다 … 엄격 제어·쓰기 기대를 약화하지 않았다" | 작성 시점 근거는 작성자 보고 `impl/fix-r15/report.md:17~38`. 이후 `pr/recheck-r7.md:18` U2P-R-09 S3("R15 손 oracle #8·#10은 fence 쪽 literal을 기대값으로 고정"), `:19` U2P-R-10 S3("M05 생존, R15 부분 경로 1·5·6a·7·8은 분기를 판별하지 못함, #10 복원 불완전") | STALE_RISK | S3 | 작성자 자기 주장을 확정형으로 적었고 r7 자리표시가 없다. "작성자 보고 기준"으로 귀속하고 `[r7 판정 대기]`를 붙인다 |
| SA2-10 | A:48 PUBLISH "TEST-G16S-AUDIT-01은 선공개 가능(그 보고), 순서 결정 root" | 그 문구는 `impl/fix-r15/report.md:86` "이 단위는 BASE 위에서 검증하고 먼저 공개할 수 있다"에 있다. 현재 `build/test-g16s-audit-01/report.md`(r2)와 `review-pa-r1/r2`에는 "먼저 공개/선공개" 문구가 없다 | UNSUPPORTED(출처 귀속) | S3 | "(그 보고)"가 TEST-G16S-AUDIT-01 보고로 읽힌다. "(fix-r15 보고 UI 분류 5항)"으로 바꾼다. 작성 시점 원판 `cfaf44a9…`는 사본을 찾지 못해 그 원판에 문구가 있었는지는 추정이다 |
| SA2-11 | C:1351 "손 기대 정정은 root가 채택한 것뿐이다." | `impl/fix-r9/report.md:46` "순수 신규 관측 가정 정정은 이전 root 위임에 따라 원 실패·diff·정적 근거를 파일에 남기고 진행했다"; 예 `impl/fix-r8/prior-submission/report.md:48`(R7OBS01: 신규 프로그램 가정을 버리고 READY 확인), `impl/fix-r11/report.md:54`(R11P01·R11OBS02); 사전 승인 fleet 310행 | OVERSTATED(경계 모호) | S3 | 원 시험의 손 기대(R8HAND01·R9HAND02·R13HAND01)만 뜻한다면 MATCH다. 그러나 작성자 새 subtrace의 관측 가정 정정은 개별 채택 없이 root의 사전 위임 아래 이뤄졌다. 범위를 "기존 손 기대의 정정은 root 채택분뿐이며, 작성자 새 subtrace의 관측 가정 정정은 root 사전 위임 아래 원 FAIL을 보존하고 진행"으로 좁힌다 |
| SA2-12 | C:1200 C1 문단 끝(final 원문 유지, 치환 범위 밖) "문서1단계는 p8 `04362291…` ACCEPTABLE OPEN0이지만 이후 제품·계약 delta와 원문 조립은 별도2단계 검토 대상이다." | fleet 293행(2026-12-03T05:38Z) "U2 docs phase2 p8 e6daf44a ACCEPTABLE OPEN0" | MISMATCH(시점, 범위 밖) | S3 | final 문서의 2단계 검토는 이미 끝났다. 현재형 "검토 대상이다"가 r3 시점에는 맞지 않는다. 같은 문단을 C1로 고치면서 남긴 문장이다. "final은 p8 1단계 `04362291…`·2단계 `e6daf44a…` ACCEPTABLE OPEN0, 이 r3 판은 p8 r3 검토 대상"으로 갱신한다 |
| SA2-13 | C:1278(final 원문 유지, FIX-R2~R5 절) "공통 target 재조정은 root/S try-only·R timeout0·공유1초 monotonic 예산·재시도0이며 초과/미확정이면 원 거부와 stamp를 유지한다 … R이 committed tuple로 논리 fence를 풀어도 …" | `impl/fix-r12/report.md:17`(비capture root/S try 실패를 1ms 간격·추가≤1000·원1초 안에서 재시도), `scope/decision-r12-ack01.json:7`(query-only 읽기는 fence를 지우지 않음). boundary 문서는 같은 사실을 고쳤다(`r3-d06/sources.md` §2 "FIX-R3 재시도0 → R12 …") | MISMATCH(현재형, 범위 밖) | S3 | 절 제목상 R2~R5 이력이지만 문장이 일반 현재형이라 현재 후보 계약으로 읽힌다. "FIX-R5 당시"를 붙이거나 R12·R12-ACK01 변경을 가리키는 한 문장을 더한다. C:1276의 "best_effort5지점(sessions_page1…)"도 R13 뒤 4지점이다(boundary 문서는 "FIX-R4 당시 분류"로 표기). 다만 이 문장은 VERDICT 근거 서술이라 이력으로 읽힌다 |

### 형식·표현 참고(분류 수에 넣지 않음)

- A:43 ROOT-DECISIONS "R13HAND01 읽기 쪽 기대 귀결": `scope/decision-r13-hand01.json:7~10`은 (2) stamp0은 엄격 경로 뒤에만, (3) "옛 snapshot은 새 fence를 지우지 못한다"는 엄격 경로 oracle 보존, (4) 경합 subtrace의 query/strict 분리, 그리고 limits "No weakening of strict control/write rules"를 함께 정한다. "읽기 쪽"만 쓰면 엄격 쪽 안전 조건이 빠진다. "(엄격 경로 stamp0·옛 snapshot oracle 보존)"을 덧붙이기를 권한다.
- A:84 G04-F3-HOLD 세션 칸 "설계는 Codex 별도 배정"(BASE·final 그대로)과 A:99 RCY-D04-ROLES "ACTIVE"(BASE): D06(`D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md` 상태 "D04와 D05를 대체")과 어긋난다. TEST-CODEC-ORDER-S3만 D06에 맞춰 고쳤으므로 일관성 판단은 root 몫이다(변경 범위 밖).
- A:48 PUBLISH: fleet 338행(14:18:49Z, 후보보다 먼저) D08 백업 `task/g04-f3-hold-u2 85a16d4 (exact25 tree, CI running)`이 반영되지 않았다. 작성자 report.md 확인 사항 6에서 스스로 밝혔다.
- A:47 U2P-PERF-01 행의 근거 칸에 hash가 없다(SA2-01에 포함).

## 2. C1~C8 치환 확인

방법: `r3-d06/work/cases-replacements-r3.json`의 old를 final `build/g04-f3-hold-u2-docs/final/cases-u2.md`(sha256 `d5d812e3…`, S38 pin 일치)에서 세고, JSON 순서(C1,C2,C3,C8,C4,C5,C6,C7)대로 정확 1회 치환한 결과를 후보 §19(BASE 133624 B + `\n` 뒤)와 바이트 비교했다. BASE 접두 `52d2d4d5…`는 `git show cf1e561:docs/testing/g04-unfinished-session-cases.md`와 같다.

| 치환 | final의 old 횟수 | 후보 §19의 new 횟수 | 후보 줄 | 결과 |
| --- | ---: | ---: | --- | --- |
| C1 머리 문단 | 1 | 1 | C:1200 | 일치(사실은 SA2-02·SA2-12 참고) |
| C2 AM2 FIFO | 1 | 1 | C:1204 | 일치. old는 new의 접두라 §19에 old 문자열도 1회 남는 것이 정상 |
| C3 AM3/AM4 파일 수 | 1 | 1 | C:1219 | 일치 |
| C8 codec 후속 담당 | 1 | 1 | C:1250 | 일치 |
| C4 R5 제목 | 1 | 1 | C:1282 | 일치 |
| C5 "현재 R5" 삭제 | 1 | 1 | C:1291 | 일치 |
| C6 r5·r6·r7 행 | 1 | 1 | C:1313~1315 | 일치. old 행이 new의 접두라 old도 1회 남음(정상) |
| C7 r4 종결 문단 + 새 절 | 1 | 1 | C:1336~1409 | 일치. `work/fragments/cases-r3-additions.md` 전문이 §19에 포함 |

- 치환 적용본 == 후보 §19: **True**. diff `cases-sec19-final-vs-r3.diff`의 hunk 9개는 모두 C1~C8에 대응하고, 다른 변경은 0이다.

## 3. MATCH로 확인한 범위(요약)

- **root 개정·결정(S01~S06, hash 직접 계산 일치):** AM2 4→5·07:14Z, AM3 외부 3파일·seal_phases 불변·정상 append 연결0·22파일·07:28Z, AM4 R8SCOPE01/R8HAND01/R8DIAG01·23파일·13:09Z, R7-DEAD-01 10:20Z, R12-ACK01 query-only 조건, R13HAND01 ①~④·12:01Z(fleet 324행은 12:02Z). C:1204, 1219, 1343~1347, 1351, 1364과 A:43.
- **QA-R1(S07·S08):** 31,328 = 24,834/6,150/344/skip0, coverage jobs/storage/content FAIL, I10 5≤4, 1회 실행, p9. C:1342와 A:44.
- **FIX-R6~R13 보고(S10~S20, hash 일치):** R6 R6-CAP01 변경0, R6-CONT의 9 FAIL·AM2 적용 항목, R6-AM3 31200/126·AM3P-01, R7 31323/3·storage 92.66/85.20·127 PASS·R7-FULL-01/THREAD/COV(fleet 306행이 "GS02 writer error"로 부름), R8 prefix 3,737·GS11-X-UI thread, R9 UI4 PASS·R9HAND02, R9-CONT 31326/skip2·95.6460/90.1001·OPEN-UNREPRODUCED, R10 20/20·REG01·R10OBS01, R11 3회/10ms·4cut·child loan·45호출점·95.6897/90.1940·GS02 20행 3회, R12 1ms·≤1000·1초·before-contention 4 FAIL, R13 subtrace6·GS02 24 PASS·84/5(L14·P10·P13·P14·D08). C:1342~1362.
- **fleet 시각:** 07:14Z(297), 07:28Z(299), 09:51Z(303), 10:20Z(305), 13:09Z(308), 13:47Z와 사전 승인 조건(310), 15:29Z와 root 판정 내용(314), 16:40Z(316), 20:07Z와 try-only 명확화(320), 2026-12-08T06:32Z D05·R14 인수(326·328·329), 13:52Z RESUME(333), 334→336 정정 13:56:49Z(배정 영수증 `build/d06-onboarding/assign-r1-sent.jsonl` 13:56:48.45~49.46Z와도 맞음).
- **FIX-R14(S21·S24):** 제품 src 변경0·시험3, 기대 변경표 7행의 조항 대응(diff `impl/fix-r14/delta-test_commit_publish_races.py.diff`로 P10 case10·P13 hunk 확인), 중간 실패3, 89/89·GS02 24, tree `958beea0…`, 31311/17, storage branch 1741/1954(coverage.json 직접 재계산 일치). C:1368~1380.
- **FIX-R15(S23):** +260/−0, 부분 경로 목록, L21 3회·89/89, tree `00665b74…`, 31323/5, storage 95.71/90.12 = 1761/1954(재계산 일치), all 93.95/87.61, wheel. C:1382.
- **UI 분류 수치:** 첫 실패 S 누적 R14 29.931초(S-156)·R15 29.924초(S-176), S 합 R14 32.44초·R15 30.21초, U2 R1~R11 20.58~22.72초(QA-R1·R6-AM3·R7·R9-CONT·R10·R11 q/q2 junit 7개 재계산), 기제 시험 26/180/180/78(runs/*/junit 재계산), BASE·U2 cProfile 총계 11.78/34.89초. TEST-G16S-AUDIT-01 정확1 QA tree `2239303c…`·31239 passed·coverage7·wheel(qa.json `8a56a460…` 일치)·분모 S180/263. C:1384~1386.
- **재확인 r5·r6(S30·S31):** C6 두 행의 실행 수치·6 KILLED·4 KILLED/1 MASKED, 변이 11행의 이름·첫 실패·분류(r5 M01~M06, r6 M01~M05), control6/target6·control5, r6 행의 `chunks('rec')` StateConflict와 7/8, "05는 r6 OPEN 집계 밖"(r6:1·5). C:1313~1314, 1357(SA2-05 부분 제외), 1360, 1390~1405, 1409.
- **배정표 셀:** A:42 D05/D06(directive hash `f0d1f979…`·`a2884348…` 일치, D06 예외·세션 단위 독립성 = assign-r1-sent p9 항목 ①②), A:44 QA-R1, A:45 근거 칸 hash 사슬(R5 `f706ed4e`→R9-CONT `071a881b`→R11 `10a74d7c`→R13 `e2594b7b`→R14 `f5351779`→R15 `63b7af5f`, 후보 19파일), A:46 r1~r6 hash 접두(`4a59a42e`·`ced07782`·`8122358f`·`e8a49128`·`5fbec379`·`381ee677` 직접 계산 일치)와 r5/r6 요약, A:48 정확23·의존 단위 2파일, A:49 D06 문구, A:63 U2 이력 요약. r1~r6가 "D04 당시 Codex 세션"인 점은 fleet 44행(D04 04:55Z)과 259행(r1 배정 2026-12-03T00:07Z)으로 확인.
- **자리표시 위치:** `[r7 판정 대기]`는 C에 5개(1315×2, 1386, 1403, 1409), A에 5개(46×2, 47, 48, 63). `[정확25 QA 결과 대기]`는 C에 1개(1409), A에 2개(45, 48). 정확25 QA는 아직 진행 중이다(`impl/fix-r15/qa-exact25-r1/qa.json`에 정적3 단계만 있음). 따라서 그 자리표시는 적절하다. 빠진 곳은 SA2-01·02·03·09에 적었다.

## 4. 확인하지 못한 것

- `impl/fix-r15/report.md` 작성 시점 원판 `63b7af5f…`와 `build/test-g16s-audit-01/report.md` 원판 `cfaf44a9…`의 사본을 찾지 못했다. 두 파일 모두 23:44 KST에 갱신됐다. SA2-08·SA2-10의 "작성 시점 문구"는 현재판과 pA R1 검토의 인용으로 추정했다. `build/` 전체 hash 검색은 시간 초과로 끝내지 못했다.
- "U2 이전 exact8 QA 11회"(SA2-07)는 `build/` 깊이 6까지의 junit만 셌다.
- 원 보고 표 전체(R6-CONT·R6-AM3·R7·R11 등의 세부 표, R6 focused 실행 수치)는 판정 줄·요약·인용된 행만 대조했다. cProfile의 `nt._getfinalpathname` 60,928회·sqlite 호출 수처럼 §19가 옮기지 않은 수치는 보지 않았다.
- `exact19`·FIX-R5 시기 문장 등 final에서 그대로 둔 §19 문장의 사실은 다시 대조하지 않았다. SA2-12·SA2-13은 눈에 띈 현재형 충돌만 적은 것이다.
- 배정표의 열 수·CR·BASE 접두 보존은 상위 세션 기계 확인을 따랐고 다시 세지 않았다. boundary·검토 문서·검토 머리말은 범위 밖이다.
- 시험·QA·Git 쓰기 실행 0. 읽기 전용 `git show`와 sha256·junit·coverage·pstats 집계만 했다.
