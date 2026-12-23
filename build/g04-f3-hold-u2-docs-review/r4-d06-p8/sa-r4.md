집계: D3R 13건 CLOSED 13 / PARTIAL 0 / OPEN 0, 관찰 7건 CLOSED 7 / PARTIAL 0 / OPEN 0. 새 사실 대조 MATCH 29 / MISMATCH 3 / OVERSTATED 0 / UNSUPPORTED 0 / STALE 3(RA-01~06). 자리표시 형태 2종뿐: `[R16 결과 대기]` 7/5/3/6, `[r8 판정 대기]` 4/7/3/5(boundary/cases §19/review 머리말/assignments). 그 밖의 대기형 대괄호 0.

# G04-F3-HOLD-U2-DOCS-R4 재확인 하위 에이전트 초안(sa-r4)

- 작성: p8 세션의 하위 에이전트(D07). 발견 목록 초안이며 최종 보고는 상위 세션(rcy-claude-p8)이 쓴다.
- 대상: `build/g04-f3-hold-u2-docs/r4-d06/` report `449b0c53…`(직접 계산). 후보 raw: boundary `c046e3dc…`, cases `cc239355…`, review `cadefe20…`, assignments `620de366…`(report 표와 같음).
- 확인 시각: 2026-12-23 04시대 KST. fleet는 364행(`089bf721…`), main = origin/main = `4d7b297`.
- 작성자의 `factcheck.md`는 읽지 않았다. response.md는 주장 목록으로만 쓰고 판정은 후보 원문과 원 기록으로 했다.

## 1. D3R-01~13 판정

| ID | 판정 | 후보 근거(파일:줄) | 원 기록 근거 | 남은 문제 |
| --- | --- | --- | --- | --- |
| D3R-01 | CLOSED | boundary:96 "R12-ACK01은 capture 경로와 GS02 계약을 바꾸지 않는 것을 조건으로 했다(결정 conditions …)". boundary:98 r7 U2P-R-07 서술과 root R16 결정, "구현 충족은 [R16 결과 대기], 재확인은 [r8 판정 대기]". review:22, assignments:43도 "조건"으로 적음 | `decision-r12-ack01.json`:11~12(conditions 배열, "GS02 contract stays", "Capture paths unchanged"). `recheck-r7.md`:16·:48~60. `decision-r16-recheck-r7.json`:10 | boundary:98의 "원본 손실은 관측하지 못했다"는 r7 원문과 조금 다르다(RA-03) |
| D3R-02 | CLOSED | assignments:47 토큰 `OPEN_S2_FIX_IN_R16`. boundary:142 "작성자 root는 FIX-R15 보고에서 … 관찰로 분류". boundary:142~147 기제(문장·fetch·커서 행, 문장별 R 연결), r7 측정 3건, root P2·P1·호출 수 단언·N probe·P3~P5 별도. cases:1387·:1422 같은 내용 | `recheck-r7.md`:20·:113~:131(기제 :117~:120, 측정 :126~:128). `decision-r16-recheck-r7.json`:14·:15. `fix-r15/report.md`:76("관찰 항목 U2P-PERF-01") | 없음 |
| D3R-03 | CLOSED | boundary:3 "재확인을 받은 마지막 작성자 제출은 FIX-R15 … FIX-R16(pA)과 재확인 r8(pB)". review:3·:5·:48 재작성. cases:1200·:1435. assignments:45 토큰 변경, :64 `U1_PARTIAL_INTAKEN_U2_R16_PENDING` | `decision-r16-recheck-r7.json`:17. fleet 339 | 고친 문장에 넣은 FIX-R16 중간 보고 요지가 작성 뒤 바뀌었다(RA-01, 새 발견) |
| D3R-04 | CLOSED | boundary:151 "r7 K4/SURVIVED1", M05 설명. boundary:153 U2P-R-10과 root 요구. cases:1383 "r7은 R14·R15 시험 적응이 엄격 oracle을 약화하지 않았음을 확인 … 다만 … U2P-R-10". cases:1404~1409 r7 M01~M05와 r8 행 | `recheck-r7.md`:98·:101~:107·:165~:175. `decision-r16-recheck-r7.json`:13 | 없음 |
| D3R-05 | CLOSED | boundary:140 "S 구간이 영수증 시작 후 30초를 넘는 실행에서는 Job 전이 일부(claim, block_pending, 명시 계속) … fail은 acknowledgement 경로라 거부되지 않는다". cases:1385 "26 FAIL(실행 속도에 따라 달라지는 1회 수치, pA 독립 재현은 53)", "pA R1 CHANGES_REQUESTED … → R2 ACCEPTABLE", "보고 첫 줄은 'REVIEW_READY r2'". review:30 | `review-pa-r1/report.md`:126~:128. `review-pa-r2/report.md`:1. `test-g16s-audit-01/report.md`:1(현재 `24039009…`). `fix-r15/report.md`:63 정정 문구 | 없음. 후보 4개에 "Job 전이가" 무조건형 0건(grep) |
| D3R-06 | CLOSED | sources S22 `bc3228b2…`, S32 `24039009…`, S46 `fa4c3e0`. cases:1200·:1383·:1385, review:26·:27, assignments:45 | 직접 계산: 현재 두 파일 hash 일치. `git show fa4c3e0:<path>`가 `63b7af5f…`·`cfaf44a9…` | R16 뒤 다시 pin할 일은 남음(작성자도 밝힘) |
| D3R-07 | CLOSED | boundary:41~42 CRLF 신규89 두 행. :130 "작성자 통과는 pB의 최종 S1 재확인과 구분". :138 FIX-R5 89/2302/36/288. :151 r4 변이 세부(control4, INVALID1, M01→D08, P10 MASKED)와 인수 hash. :3 문서 1·2단계 범위. review:14 FIX-R5 수치와 "자기 최종 승인0" | `final/boundary-u2.md`:29~36·:77 등, `final/review-preface.md`:12. final 문장 단위 대조에서 r4에 없는 문장은 모두 같은 뜻으로 재작성됐다. "FIX-R5 신규 source에도 ambient 호출0"만 r6 확인 문장으로 바뀌었고, 이 교체는 r3 `sources.md`:60에 이유가 있다 | 없음 |
| D3R-08 | CLOSED | boundary:62 "pB r5는 이 가운데 `:memory:` 수명과 시계·Job lock을 독립 대조 … busy_timeout과 RAM health·오류 literal 복원은 … 작성자 보고에만 근거". :80 "채택한 root 결정이고, 실제 삭제는 FIX-R8". cases:1358 (a)/(b) 분리와 root 요약 귀속. review:43 | `recheck-r5.md`:19~21·:25(대조 표), :38(4385), :5~:9. fleet 314(15:29Z 요약). `decision-r7-dead-01.json` | 없음 |
| D3R-09 | CLOSED | boundary:35 선택 기준, :39~54 표 16행 | 새 6행을 원 보고와 대조해 모두 일치: FIX-R6-AM3 `fix-r7/prior-submission/report.md`:67~68(0.6498912/1.872087, 0.6306862/1.8948456→1.894846). FIX-R7 `fix-r8/prior-submission/report.md`:113~114(0.5530862/1.9665502, 0.6577383/1.8683272). FIX-R10 `fix-r10/report.md`:59~60. R9-CONT :48~49, R11 :78~79도 일치. 선택 기준 검증: FIX-R6-CONT 표(`fix-r6-am3/prior-submission/report.md`:38~43)는 신규89만, FIX-R8 :76·FIX-R9 :104는 전체 미실행, R12~R15 보고 profile 수치 0건 | 없음. FIX-R7 I09 1.966550이 표 최대임도 맞음 |
| D3R-10 | CLOSED | boundary:142, cases:1387, assignments:47 모두 원 값(read 30,424·16.3초)과 재집계(read 16.00초, check 30,415회 16.32초)를 함께 적음 | pstats 직접 재집계: `_library_db.py:101 read` 30424회 cum 15.999, `:108 check` 30415회 cum 16.325, total 34.894. `fix-r15/report.md`:81은 아직 정정 전 | 원 기록 정정은 root 몫(작성자 report 확인 사항 2) |
| D3R-11 | CLOSED | cases:1200 끝 C9(1·2단계 이력형, r3 검토, r4 별도). cases:1278 C10(재시도는 FIX-R3 당시0, FIX-R12부터 경합 재시도) | fleet 293. `fix-r12/report.md` | cases:1266 표 행 "FIX2-CONT-01 → FIX-R3 … 1초 예산/재시도0"은 남았지만 FIX-R3 이력 행이라 수용 가능 |
| D3R-12 | CLOSED | assignments:46 토큰 `CHANGES_REQUESTED_R7_FIX_R16_PENDING`, r8 자리표시는 참조·본문에만 | — | 토큰 자체에는 자리표시가 없어 r8 뒤 다시 써야 함(관찰 A) |
| D3R-13 | CLOSED | ① sources §2 lane 행 "S12, S30", boundary:19 "(pB r5 대조)". ② sources에 "정정3건" 0건, boundary:138 두 종류 구분. ③ 해당 문구 자체가 공개 사실("의존 단위는 main fb6c500으로 먼저 공개됨")로 바뀌어 사라짐(assignments:48) | `recheck-r5.md`:21 | response.md:48은 "선공개 가능(fix-r15/report.md)"으로 고쳤다고 적었지만 후보에 그 문구가 없다(RA-04) |

## 2. 관찰 1~7 판정

| 관찰 | 판정 | 근거 | 비고 |
| --- | --- | --- | --- |
| 1 정확25 자리표시 근거 | CLOSED | 자리표시 0건. boundary:140, cases:1435, review:32, assignments:45·48이 RESOURCE 중단 사실과 `[R16 결과 대기]`로 바뀜. D08 85a16d4는 assignments:48 | 뒤에 새 백업 1622f9c가 생김(RA-06) |
| 2 "부채" 근거 | CLOSED | boundary:130 "query-only proof는 fence를 지우지 않는다(R12-ACK01 "WITHOUT clearing the fence")" | `decision-r12-ack01.json`:7 원문과 일치 |
| 3 정확 23 vs 25 | CLOSED | boundary:3 결정 scope 인용 | `decision-r16-recheck-r7.json`:18 |
| 4 손 기대 범위 | CLOSED | boundary:138, cases:1352 | R7OBS01(`fix-r7/hand-subtraces-fix1.md`:1 "신규 시험 프로그램 가정 정정"), R11OBS02(`fix-r11/plan-clarifications.md`:15), R11P01(`fix-r11/report.md`:54 "작성자 구현 오류")와 일치 |
| 5 R13HAND01 조건·BASE 두 행 | CLOSED | assignments:43 ROOT-DECISIONS에 ACK01 조건과 R13HAND01 엄격 진입 oracle 보존 | `decision-r13-hand01.json`:7~10. BASE 두 행(:85 세션 칸, RCY-D04-ROLES)은 관찰이 말한 대로 root 결정 사항으로 남김 |
| 6 exact8 11회 | CLOSED | cases:1387 "U2 이전 QA 11회(원 보고 표기 'exact8 QA 11회'. p8 검토에 따르면 그중 1회는 exact4)" | `fix-r15/report.md`:77 원 표기와 일치 |
| 7 R04→AM4 연결 | CLOSED | boundary:78 | `fix-r7/remaining-findings.md`:4·:9, `fix-r8/report.md`:9, `amendment-am4.json` R8SCOPE01 |

## 3. 새 사실 전사 대조

### MATCH로 확인한 항목(29)

1. r7 판정 요약 S2 2/S3 3·06 CLOSED: boundary:3, review:45, cases:1315, assignments:46. `recheck-r7.md`:1·:13~:20
2. U2P-R-07 기제와 R11 대비 probe(boundary:98, cases:1418). r7:48~:56
3. U2P-R-08·09 서술과 root 결정(boundary:100, cases:1419~1420). r7:17~18·:64·:70~:75, 결정 :11~:12
4. U2P-R-10 내용과 root 요구(boundary:153, cases:1421). r7:101~:107, 결정 :13(TA-04 포함)
5. PERF-01 기제·측정 3건(boundary:142~145, cases:1422, assignments:47). r7:117~:128
6. R16 결정 verdict별 표 6행(cases:1415~1422). 결정 :10~:15 전부
7. root PERF 결정(boundary:147). 결정 :14·:15
8. r7 변이 M01~M05와 집계 제외(cases:1404~1408·:1411, boundary:151). r7:165~:175
9. r7 실행 목록(cases:1424~1431). r7:152~:163·:179. capture R15 0/3·R11lib 3/3, race 0/2
10. AUDIT 검토 R1 `f681a052…` S3 3·R2 `959f2a67…` ACCEPTABLE(review:30, assignments:49). 각 파일 첫 줄·:126~:128
11. 공개 문서 검토 R1 `bb91a074…`(0174143 대상, S3 2)·R2 `3ab5a31a…`(fb6c500 ACCEPTABLE)(review:31, cases:1385). `publish/docs-review-p8-r1.md`:1·:8, `-r2.md`:1·:5
12. main 공개 cf1e561..fb6c500와 CI 51096229121 success3(boundary:3·:140, cases:1200·:1385, review:31). fleet 350(17:38:59Z). "같은 SHA"는 fleet 345(task 브랜치 후보 fb6c500 CI)와 350으로 뒷받침
13. AUDIT 3파일 목록(assignments:49). `git show --stat fb6c500`
14. 공개 명세 결과(parent cf1e561, 3파일, task/test-g16s-audit-01-publish-r2). `publish/publish-spec-result.json`
15. FIX-R15 AUD-R1-01 정정 문구(boundary:140, cases:1385). `fix-r15/report.md`:63
16. 26의 성격과 53(cases:1385). `review-pa-r1/report.md`:127
17. FIX-R16 중간 보고 요지(boundary:3, cases:1435, review:26, assignments:45). 작성 당시 판 `6e7e133b…`는 D08 백업 `f623e3a`에 있고 첫 줄(BLOCKED, 막힘 3가지, 88/89 I10, 변이 23 HEAVY, 전체 suite·coverage root QA 대기)과 일치. 지금은 STALE(RA-01)
18. 정확25 QA RESOURCE 중단(boundary:140, cases:1435, review:32). fleet 342(15:01:39Z PROGRESS, "killed by memory-pressure reaper", "not restarted")·344(15:15:32Z RESOURCE, "static PASS, pytest in progress"). 재실행 기록 없음(fleet 345~364)
19. BASE 이동 근거: U2 두 BASE 파일 blob이 cf1e561·fb6c500·4d7b297에서 모두 같음(assignments `18012d60`, cases `56cbabf4`). cases 후보 앞 133624 B가 fb6c500 blob과 같고 그 뒤 `\n##`
20. profile 새 6행(D3R-09)
21. pstats 재집계(D3R-10)
22. r5 두 관찰과 root 요약 분리(D3R-08)
23. R7-DEAD-01 결정·FIX-R8 적용(D3R-08)
24. AM3-R04→R7-THREAD-01→AM4(관찰 7)
25. R12·R13 작성자 pA(boundary:3, review:5, cases:1200). `fix-r12/report.md`:3 "작성자 w5:pA", `fix-r13/report.md`:3 "작성 pA"
26. 문서 1·2단계 범위(boundary:3, review:33, cases:1200). `report.md`(04362291) 첫 문단 "생성된 후보3·행 조각·메시지의 1단계 판정", `recheck-p2.md`(e6daf44a) "최종 문서 delta와 pB 원문 조립", fleet 293
27. 관측 가정 정정과 구현 오류 구분(관찰 4)
28. D05-D06 행의 fleet 시각(assignments:42). fleet 329(06:32Z)·333·334(14:05Z)·336(정정 13:56:49Z)·339(14:45:36Z)
29. sources hash 재계산: S01~S33, S36, S39~S45 모두 일치. S48 fleet 앞 346행 접두 hash `c6b96716`과 일치. S46 백업판 일치. review 문서 r1~r7 원문이 각각 정확히 1회, r7이 문서 끝까지 byte 그대로(제목 7개)

### 발견

| ID | 위치 | 원 기록 | 분류 | 심각도 후보 | 내용과 수정 제안 |
| --- | --- | --- | --- | --- | --- |
| RA-01 | assignments:45 토큰 `FIX_R16_AUTHOR_BLOCKED`와 본문. boundary:3, cases:1200 괄호, cases:1435, review:26의 중간 보고 요지 | 현재 `fix-r16/report.md` raw `a886ca0a…`(03:40 KST) 첫 줄 "REVIEW_READY — … 작성자 게이트 충족(최종 후보, BASE fb6c500) … 승인 변이 묶음 23/23 KILLED(CONTROL 5/5) … 남은 것: root의 전체 CRLF suite·coverage 7종·wheel". fleet 359(18:42:26Z) "U2 FIX-R16 REVIEW_READY (mutation 23/23 KILLED); author-gate full suite/coverage/wheel moved to remote CI on exact tree 2e38575 (parent fb6c500)", fleet 360 "R16 gate CI 51139185635 running". case-space도 `e8891ff1…`→`00f11870…` | STALE(N, r4 작성 17:40Z 뒤) | S3. 자리표시만 채우는 방식이면 S2 후보 | 날짜를 붙인 서술이지만 토큰은 현재 상태로 읽힌다. 다섯 곳 모두 자리표시 밖이라 `[R16 결과 대기]`를 채워도 "BLOCKED·88/89·원인 미확정"이 남는다. R16 결과를 반영할 때 이 문장들과 토큰을 다시 쓰고 S47을 다시 pin한다 |
| RA-02 | boundary:3 "이 문서는 main `fb6c500…` 위", cases:1200 "공개 기준은 main `fb6c500…`다", review:3 "이 단위는 main `fb6c500…` 위", assignments:48 "BASE fb6c500", assignments:49 "로컬 origin/main=fb6c500 확인" | `git rev-parse main origin/main` = `4d7b297`. fleet 363(18:55:17Z) "PRIV-QTIMER-S3 fb6c500..4d7b297 main; 4 files". 4d7b297은 `ui/main.py`·`tests/ui/test_desktop_ui.py`·문서 2개만 바꿔 U2 23파일과 겹침 0(spec-exact23-r15 목록 대조), 두 BASE 파일 blob도 같음 | STALE(N) | S3 | "main"을 현재 main으로 읽게 된다. U2 BASE를 "fb6c500(FIX-R16 정확 tree 2e38575의 parent)"처럼 commit으로만 적거나, root의 BASE 결정(4d7b297로 이동 여부)에 맞춰 다시 쓴다. 이동하면 "U2 실행 증거는 cf1e561 기준"과 같은 방식으로 R16 증거의 BASE도 밝힌다 |
| RA-03 | boundary:98 "stop 경로는 예외를 DEFERRED로 처리해 원본 손실은 관측하지 못했다" | `recheck-r7.md`:58 "RecordingService stop 경로는 … DEFERRED로 처리한다. 그래서 원본 손실은 없고, fail-closed 거부와 복구 지연으로 나타난다. 전제 조건 …이 좁아서 자연 발생 재현은 관측하지 못했다" | MISMATCH(T) | S3(낮음) | r7은 코드 경로로 "손실 없음"을 판단했고, "관측하지 못함"은 자연 발생 재현에 대한 말이다. 두 문장을 섞었다. "원본 손실은 없고 fail-closed 거부와 복구 지연으로 나타나며, 자연 발생 재현은 관측하지 못했다"로 고친다 |
| RA-04 | sources.md:119 IMPLEMENTATION "토큰 `FIX_R16_ASSIGNED`", response.md:19 D3R-03 같은 토큰, sources.md:110·:112 "BASE+15행", "삽입 15행", response.md:48 D3R-13 ③ "'선공개 가능(fix-r15/report.md)'으로 고쳤다" | 후보 assignments:45 토큰은 `FIX_R16_AUTHOR_BLOCKED`, 삽입은 16행(BASE 38행 뒤 39~54행, AUDIT 행 포함), "선공개" 문구는 후보 U2 행에 0건(assignments:48은 공개 사실로 바뀜) | MISMATCH(T, 근거 문서) | S3 | 후보가 아니라 대응표·근거 문서의 정합성 문제다. 마지막 생성(r7 반영) 뒤 sources §2와 response §1을 갱신하지 않았다. 최종 토큰·16행·③의 실제 처리(문구 삭제)로 고친다. report.md에는 `FIX_R16_AUTHOR_BLOCKED`와 16행이 맞게 적혀 있다 |
| RA-05 | sources.md S35 D06 `a288434870a3…` | 현재 `D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md` raw `46119f22f74b…`, mtime 2026-12-23 02:35:47 KST(r4 최종 생성 02:40 KST보다 앞섬). 바뀐 내용은 "2차 재부팅 복구" 진행 기록 1행 추가로 보이며 후보 서술에는 영향이 없다 | MISMATCH(T, 근거 문서) | S3(낮음) | sources 머리의 "작성 시점에 직접 계산한 raw SHA256"과 어긋난다. S35를 다시 pin하거나 "r3 표 값, 이후 D06 진행 기록 추가로 변경"이라고 적는다 |
| RA-06 | assignments:48 "D08 백업 task/g04-f3-hold-u2 85a16d4(R15 정확25 tree, main 아님)" | fleet 354(17:56:45Z) "D08 periodic backup r3: task/g04-f3-hold-u2 1622f9c (R16 WIP)" | STALE(N) | S3(낮음) | 같은 브랜치 최신 백업이 바뀌었다. R16 반영 때 최신 백업 commit으로 갱신하거나 "85a16d4 = R15 정확25 tree 시점"처럼 시점을 붙인다 |

## 4. 자리표시

- 후보 4개에서 대기형 대괄호는 `[R16 결과 대기]`(7/5/3/6)와 `[r8 판정 대기]`(4/7/3/5) 두 형태뿐이다. report·sources §3의 수와 같다. 옛 `[r7 판정 대기]`·`[정확25 QA 결과 대기]`는 0건이다.
- 그 밖의 대괄호는 코드·ID다(boundary `[0]`·`[1]`, cases `[CHUNK]`·`D[db_row_only]` 등, assignments BASE 행의 `[PRIVATE-…]` 등).
- `recheck-r8.md`는 아직 없다(`recheck-r8-evidence/`만 있음). 따라서 `[r8 판정 대기]`는 여전히 맞다.
- **관찰 A(자리표시 없는 상태 토큰):** assignments의 토큰 5개(`FIX_R16_AUTHOR_BLOCKED`:45, `CHANGES_REQUESTED_R7_FIX_R16_PENDING`:46, `OPEN_S2_FIX_IN_R16`:47, `DOC_R4_DRAFT_R16_PENDING`:48, `U1_PARTIAL_INTAKEN_U2_R16_PENDING`:64)는 R16·r8 결과가 나오면 바뀌어야 하지만 자리표시가 없다. 이 중 :45는 이미 STALE이다(RA-01). 채우는 절차에 "토큰 재작성"을 명시하기를 권한다.
- **관찰 B(자리표시 밖 현재형):** FIX-R16 중간 보고 요지 다섯 곳(RA-01), "main fb6c500" 다섯 곳(RA-02), boundary:153 "문서 r4를 포함한 정확 공개 tree"(다음 판에서 판 번호가 바뀜)는 자리표시 채우기만으로 고쳐지지 않는다.
- **관찰 C(표기):** review:26의 `[R16 결과 대기](작성 기준 시각(2026-12-23 01:03 KST)의 …)`는 대괄호 바로 뒤에 괄호가 붙어 링크 문법 모양이다. 대상에 공백이 있어 CommonMark 링크는 아니지만(작성자 check_r4도 r7 원문의 같은 경우를 따로 셈), 채운 뒤 표현을 바꾸거나 사이에 공백을 두는 편이 안전하다.

## 5. 그 밖의 관찰(발견 수에 넣지 않음)

- review:5·boundary:3은 R12/R13 작성자를 pA로 적었다. 원 보고 기준으로 맞다. 그런데 같은 문서에 결속한 r7 원문 3행(review:621)은 "R12~R15 작성자(root rcy-claude04)"라고 적는다. 작성자 report 확인 사항 2와 같은 지점이며, 머리말 주석을 둘지는 root가 정한다.
- AUDIT 보고 첫 줄은 지금도 "REVIEW_READY r2 … 재확인 대기"다. 후보(cases:1385, review:27)가 이를 그대로 인용한 것은 원문과 맞다. 다만 R2 ACCEPTABLE·공개 뒤에도 보고 첫 줄이 갱신되지 않은 점은 원 기록 쪽 사정이다.
- DOCS-R4B(fleet 358, QTIMER·RECEIPT-02 등 배정표 행)가 같은 `assignments.md`를 따로 바꾼다. r4와 r4b를 합칠 때 BASE와 삽입 위치를 함께 맞춰야 한다(이 초안의 범위 밖).

## 6. 확인하지 못한 것

- C1~C11 치환 JSON 재적용, 배정표 역변환 재실행은 하지 않았다. BASE 대비 diff로 16행 삽입(39~54행)과 상태 칸 3개(62·64·85행)만 확인했다.
- cases §19는 r3→r4 단어 diff 구간과 지적 대상 문단만 읽었다. 변경 없는 나머지 §19는 다시 대조하지 않았다.
- r7의 perf 원시 JSON, 변이 산출물, probe 로그는 다시 계산하지 않았다. r7 본문 수치와 후보 문장만 대조했다.
- 현재 `fix-r16/report.md`는 첫 줄과 §0~§2 앞부분만 읽었다. 갱신 중일 수 있다.
- 원격 push·CI(51096229121, 51139185635 등)는 fleet 기록과 로컬 ref로만 확인했다. 네트워크 조회는 0이다.
- D06 지시문의 이전 판(`a2884348…`)은 보존본을 찾지 않았다. 변경 내용은 현재 판의 마지막 진행 기록 행으로 추정했다.
- 작성자 `factcheck.md`는 열지 않았다.

## 7. 실행과 쓰기

- 실행: sha256sum, `git show/log/diff --no-index/rev-parse`(읽기), python `-I` 짧은 집계(hash, pstats 읽기, 자리표시 집계, 문장 대조). 시험·빌드·QA·변이는 0이다.
- 쓰기: 이 파일 하나. 다만 작업 초반에 BASE 두 파일을 scratchpad(`C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\b3f2e477-f602-4413-b005-00849a9b3b36\scratchpad\base-assign.md`, `base-cases.md`)에 잠시 복사했다가 hash만 계산하고 바로 지웠다. 저장소 안의 다른 파일, Git, 배정표, Claude 메모리, herdr는 건드리지 않았다.
