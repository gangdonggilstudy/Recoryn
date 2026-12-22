CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 2 / S3 11. 기계적 보존(BASE 접두, r1~r6 원문 byte, C1~C8 치환, 배정표 역변환·열 수)은 문제가 없다. 발견은 두 종류다. ① 초안 직후 나온 r7 판정, R16 결정, 원 기록 정정과 충돌하는 현재형 문장 중 자리표시로 덮이지 않은 것. ② 작성 시점부터 있던 전사·귀속 오기와 설명 없는 삭제.

# G04-F3-HOLD-U2-DOCS-R3-DRAFT 비작성자 문서 검토(p8, r3-d06)

## 0. 대상·독립성·시점

- **대상:** `build/g04-f3-hold-u2-docs/r3-d06/`. report `ba75c55c…`(직접 계산), 후보 4개.
  - `candidate/g04-management-commit-boundary.md` `b532bdd1…`
  - `candidate/g04-unfinished-session-cases.md` `a23eefb5…`
  - `candidate/g04-f3-hold-review.md` `30594283…`
  - `candidate/assignments.md` `727903b8…`
  - 이 판들만 검토했다.
- **배정:** root r3(`build/d06-onboarding/assign-r3-sent.jsonl`, fleet 339행 2026-12-22T14:45:36Z).
- **세션:**
  - 검토자는 rcy-claude-p8(w5:p8, Claude), 작성자는 rcy-claude-p9(w5:p9)다.
  - **같은 pane, 다른 세션.** final 단계의 문서 1·2단계 검토(`04362291…`, `e6daf44a…`)는 이전 w5:p8 Codex 세션이 했다. 이 검토 세션은 그 대화가 아니다.
  - 작성자와 검토자가 모두 Claude이므로 이 검토는 **D06 예외**다. 인간 전문가나 실장비 검증을 대체하지 않는다.
- **하위 에이전트:** D07에 따라 2개를 썼고, 이 세션의 일부다.
  - SA1: boundary, 검토 머리말 → `r3-d06-p8/sa1-findings.md`
  - SA2: 사례 §19, 배정표 행 → `r3-d06-p8/sa2-findings.md`
  - 두 에이전트 모두 작성자의 자체 대조(`factcheck/A.md`·`B.md`·`factcheck-fixes-*.json`)를 읽지 않았다.
  - 아래 발견의 핵심 근거는 이 세션이 원문으로 직접 다시 확인했다. 하위 에이전트 근거에만 기댄 부분은 §5에 따로 적었다.
- **시점(직접 확인, UTC):**
  - 14:15:15 pA `review-pa-r1`(AUDIT CHANGES_REQUESTED S3×3)
  - 14:27~14:28 r3 후보·report 작성
  - 14:30 `recheck-r7.md`(`92c082d4…`, CHANGES_REQUESTED S2 2/S3 3, U2P-R-06 CLOSED)
  - 14:44:20 / 14:44:28 S22·S32 원 기록 정정
  - 14:44:49 `decision-r16-recheck-r7.json`(`75a575c6…`)
  - 14:45:36 FIX-R16 배정(pA), r8(pB)
  - 이후 root의 정확25 QA는 메모리 부족으로 15:0xZ에 강제 중단됐다(root 공지).
- 각 발견에 **T**(작성 시점에 이미 틀렸거나 알 수 있었음) 또는 **N**(작성 뒤 생긴 사실)을 붙였다.
- 실행: 시험·QA는 0이다. pstats로 기존 `.prof` 파일 1개를 읽어 집계한 것이 전부다. Git은 읽기만 했다(`show`, `cat-file`, `ls-tree`).

## 1. 기계적 대조(직접 실행, 모두 이상 없음)

| 항목 | 결과 |
|---|---|
| BASE 원문 | `work/base/` 2개가 `git show cf1e561:` 원문과 같다(assignments `dc167e8b…`, cases `52d2d4d5…`). boundary와 review는 BASE에 없다 |
| 사례 문서 | 후보 = BASE 133624 B + `\n` + §19(접두 일치) |
| C1~C8 | final `cases-u2.md`(`d5d812e3…`)에 JSON 순서대로 적용한 결과가 §19와 byte 동일하다. 각 old는 정확히 1회 나온다. 그 밖의 변경은 0이다(SA2 실행, 결과 수용) |
| 검토 문서 | r1~r6 원문(`4a59a42e`·`ced07782`·`8122358f`·`e8a49128`·`5fbec379`·`381ee677`)이 각각 정확히 1회, byte 그대로 들어 있다. 원문 사이에는 `## Product review Rn - verbatim` 제목만 있다. 머리말 `review-preface.md`가 맨 앞에 있다 |
| 배정표 | BASE 대비 +18/−3줄이다. H03 표 머리 아래 15행이 삽입됐고, 기존 3행(BASE 46·48·69행)은 상태 칸 말고 모든 칸이 같다. 15행은 모두 6 pipe(5열)다. final `rows.txt` 대비 같은 행 8개, 새 행 4개, 바뀐 행 4개(IMPLEMENTATION, PRODUCT-REVIEW, PUBLISH, TEST-CODEC-ORDER-S3)다 |
| 형식 | 후보 4개 모두 CR 0, BOM 0, 끝 LF 있음 |
| 자리표시 수 | `[r7 판정 대기]` boundary 3 / cases 5 / review 3 / assignments 5. `[정확25 QA 결과 대기]` 1/1/0/2. report·sources §3과 같다 |
| sources §1 hash | S01~S33 중 31개 일치. S22·S32만 다르다(D3R-06) |

## 2. 발견

### S2

| ID | 시점 | 위치 | 내용과 근거(직접 확인) | 수정 제안 |
|---|---|---|---|---|
| **D3R-01** | T+N | boundary:88 "…capture 경로와 GS02 계약은 바꾸지 않았다." | R12-ACK01(`decision-r12-ack01.json`:11~12 "No … test expectation adaptation (GS02 contract stays)", "Capture paths unchanged.")은 **결정 조건**이다. 이것을 구현이 충족했다는 **과거형 사실**로 옮겼다(T, OVERSTATED). 작성 뒤 r7 U2P-R-07(S2 OPEN, `recheck-r7.md`:16·:46~58)은 R15가 capture scope 안의 get_session·chunks 재조정을 건너뛰어 R11의 성공이 거부로 바뀌었고 ACK01 조건과 어긋난다고 판정했다. root는 이를 수락하고 R16에서 고치기로 했다(`decision-r16-recheck-r7.json`:10)(N). 자리표시가 없어 그대로 공개하면 안전 관련 계약 준수를 거꾸로 적게 된다 | "capture 경로와 GS02 계약을 바꾸지 않는 것을 조건으로 했다"로 고친다. 구현 충족 여부는 `[FIX-R16·r8 판정 대기]` 같은 자리표시로 둔다 |
| **D3R-02** | N+T | assignments:47 U2P-PERF-01 상태 토큰 `OBSERVATION — … 정확성 결함 아님 … r7 의견 [r7 판정 대기]`, boundary:130, cases:1386 | r7은 U2P-PERF-01을 **S2 OPEN**으로 판정했다(`recheck-r7.md`:20, "사용자 관측 성능 회귀 … 8,000 세션에서 … `list_sessions` 실패"). root는 "ACCEPT as S2 to fix in U2 before publish"로 정했다(`decision-r16-recheck-r7.json`:14)(N). 자리표시가 "r7 의견" 한 곳에만 있어서, 채워도 토큰 `OBSERVATION`과 "정확성 결함으로 분류하지 않았다"는 그대로 남는다. 공개를 막는 S2가 원장에 관찰로 적히게 된다. 또 boundary:130 "정확성 결함으로 분류하지 않았다"에는 주어가 없다. 원문은 작성자 root의 분류다(`fix-r15/report.md`:83)(T) | 토큰 자리에도 자리표시를 둔다. 작성 시점 분류의 주체를 "작성자 root"로 밝힌다. "lane 진입마다"라는 기제 설명은 r7이 정정한 범위(`recheck-r7.md`:117·:120, SA1-03)에 맞춰 R16 때 다시 쓴다 |

### S3

| ID | 시점 | 위치 | 내용과 근거 | 수정 제안 |
|---|---|---|---|---|
| D3R-03 | N | boundary:3("현재 작성 후보 FIX-R15", "R14·R15가 root", "r7은 … pB"), 머리말:3·5·34, cases:1200·1409, assignments:45 `PENDING_R15`·:63 `…_U2_R15_PENDING` | FIX-R16(pA)과 r8(pB)이 정해졌다(`decision-r16-recheck-r7.json`:17, fleet 339). "현재 후보 = FIX-R15" 문장에 R16 자리표시가 없다. 머리말:34 "현재 후보 `fix-r15/candidate/` … 인수는 [r7 판정 대기]"는 자리표시만 채워서는 문장이 성립하지 않는다 | `[FIX-R16·r8 대기]` 자리표시를 넣거나 R16 반영 때 다시 쓴다는 표시를 둔다. 머리말:34는 다시 쓴다 |
| D3R-04 | N | boundary:134 변이 계보가 r6에서 끝남(r7 자리 없음), cases:1382 "R12/R13 query-only 분기 … 손 oracle … 엄격 제어·쓰기 기대를 약화하지 않았다" | r7은 변이 M01~M04 KILLED, M05 SURVIVED(SA1 근거 `recheck-r7.md`:165~173, 이 세션은 판정 줄만 확인)를 냈다. U2P-R-09(#8·#10 fence 쪽 literal 고정)와 U2P-R-10(M05 생존, 경로 1·5·6a·7·8 판별 불가)도 OPEN이다(`recheck-r7.md`:18~19, 직접 확인). 두 곳 모두 작성자 주장을 확정형으로 적었고 r7 자리표시가 없다 | 두 곳에 `[r7 판정 대기]`를 더하거나 r7 결과로 다시 쓴다 |
| D3R-05 | T+N | boundary:128과 cases:1384 "…30초 영수증이 만료되면 Job 전이가 HISTORY_UNAVAILABLE로 거부된다", cases:1384 "6초 BASE 원 시험은 26 FAIL", "비작성자 검토(…)는 별도다", "보고 첫 줄은 REVIEW_READY(작성자 게이트)다". 머리말:19도 같다 | pA `review-pa-r1/report.md`(14:15Z, **초안보다 먼저**, CHANGES_REQUESTED S3×3)의 두 지적: AUD-R1-01(:126) `JobStore.fail`은 거부되지 않음(acknowledgement=True, jobs/__init__.py:808), AUD-R1-02(c)(:127) 26은 속도에 따라 바뀌는 1회 수치이고 독립 재현은 53. 원 기록은 14:44Z에 "claim, block_pending, 명시 계속(fail 제외)"으로 정정됐다(`test-g16s-audit-01/report.md`:7, `fix-r15/report.md`:63). 지금 AUDIT 보고 첫 줄은 "REVIEW_READY r2"다 | "Job 전이 일부(claim·block_pending·명시 계속)"로 고친다. 26 옆에 "1회 수치(독립 재현 53)"를 적는다. 비작성자 검토 상태를 현재 기록(R1 CHANGES_REQUESTED → r2 재확인 대기)에 맞춘다 |
| D3R-06 | N | 머리말:18 R15 `63b7af5f…`, :19 AUDIT `cfaf44a9…`, cases:1200·1384, assignments:45. `sources.md` S22·S32 | 두 원 기록이 초안 뒤 바뀌었다(지금 `bc3228b2…`, `24039009…`, 직접 계산). 작성 시점 판은 D08 백업 commit `fa4c3e0`에 그대로 있다(`git show fa4c3e0:<path>`의 sha256이 `63b7af5f…`, `cfaf44a9…`, 직접 확인). 바뀐 내용은 AUD-R1 문구 정정(fail 제외, BASE 8 s "8.8 s" → junit 합 표기, g16 사례 문서 hash `22119b83…` → `c80c0f73…`)이다. 변경 diff는 `r3-d06-p8/diffs/src-change-*.diff`에 있다. r3는 "8.8 s"와 g16 문서 hash를 인용하지 않았다(grep 0). 작성자는 다시 pin해야 한다고 이미 밝혔다 | 공개 전에 다시 pin한다. 작성 시점 판의 보존 위치(`fa4c3e0`)를 sources에 적을 수 있다 |
| D3R-07 | T | final 대비 삭제(`sources.md` §2에 설명 없음) | boundary profile 표에서 FIX-R5 **CRLF 신규89 I09/I10** 두 행이 빠졌다(final 6행 → r3 4행, 직접 확인). §2는 "FIX-R5 행 이력 표시"라고만 적었다. final boundary:77의 독립성 단서 "작성자 통과는 pB의 최종 S1 재확인과 구분"이 r3에 없다(직접 확인). boundary에서 FIX-R5 89/2302/36/288, r4 변이 세부(M01→D08, P10 MASKED 보존), 문서 1단계 범위 문장이 빠졌다(grep: r3 boundary 0, final 1). 머리말:14에서 FIX-R5 결과 수치와 "자기 최종 승인0"이 빠졌다(SA1-13~16) | 원 이력 보존 원칙에 따라 되살리거나, §2에 삭제와 이유(사례 §19 등 다른 곳에 보존된 위치)를 적는다 |
| D3R-08 | T | boundary:54 "pB r5가 이 정정들을 독립 대조했다", boundary:72 "R7-DEAD-01은 … 삭제했다", cases:1357 r5 행 "첫 오류는 capture의 ValidationError(…)→SEALER_FAILED→INTERRUPTED/v2/g3·chunk0·stop 거부" | r5 대조 행은 `:memory:` 수명과 시계·Job lock만 다룬다. `busy_timeout`은 r5 전체에서 0건이다(직접 grep). R7-DEAD-01은 채택 결정(`decision-r7-dead-01.json`:11 "ADOPT deletion")이고 실제 삭제는 FIX-R8이 했다(`fix-r8/report.md`:3·:29). r5는 4385 실행(stop 거부, INTERRUPTED/v2/g3·chunk0, `recheck-r5.md`:5·:7)과 별도 8행 재현(첫 ValidationError→SEALER_FAILED, :9)을 **합치지 않았다**. 한 사슬로 묶은 것은 root 요약(fleet 314)이다 | 대조 범위를 r5가 실제로 본 항목으로 줄인다. 삭제 주체를 "결정 R7-DEAD-01, 적용 FIX-R8"로 쓴다. r5 행은 두 관찰로 나누거나 사슬을 root 요약으로 귀속한다 |
| D3R-09 | T | boundary:35~46 profile 표, "R12~R15 보고에는 profile 수치가 없다" | 문맥상 R6~R11 전체 실행이 표에 다 있는 것처럼 읽힌다. 그런데 FIX-R6-AM3, **FIX-R7**, FIX-R10 전체 행이 없다. FIX-R7 I09 E_max **1.966550**(`fix-r8/prior-submission/report.md`:113, 직접 확인)은 표의 최대 1.876930보다 크다. 다만 QA-R1 I10 2.063090은 :33에 따로 적혀 있다 | 선택 기준(예: REVIEW_READY 제출만)을 밝히거나 빠진 행을 더한다 |
| D3R-10 | T(원 기록 승계) | assignments:47, cases:1386, boundary:130 "`_DatabaseIdentity.read`(DATABASE_REPLACED 확인) 30,424회·누적16.3초" | `build/test-g16s-audit-01/prof/mod-u2-fix-crlf.prof`를 pstats로 직접 집계했다. `_library_db.py:101 read`는 30,424회·cum **16.00 s**이고, `:108 check`는 30,415회·cum **16.32 s**다(합계 34.89 s 일치). 원 보고 `fix-r15/report.md`:81부터 두 함수의 수치가 섞였고 r3가 그대로 옮겼다 | 원 기록 정정은 root 몫이고, r3는 정정값을 따른다. 어차피 R16의 PERF 수정으로 이 절은 다시 쓰이므로 그때 반영해도 된다 |
| D3R-11 | T | cases:1200 C1 문단 끝(final에서 그대로 둔 문장) "문서1단계는 p8 `04362291…` … 별도2단계 검토 대상이다", cases:1278 "…공유1초 monotonic 예산·재시도0이며…" | 2단계는 이미 끝났다(fleet 293, 2026-12-03T05:38Z "U2 docs phase2 p8 e6daf44a ACCEPTABLE OPEN0"). R12 이후에는 비capture try 경합을 재시도한다(1 ms·≤1000·1초, boundary는 이미 정정, `sources.md` §2). 두 문장은 치환 범위 밖이지만 지금 판에서는 현재형으로 틀리다 | 이력형으로 바꾸거나 현재 사실로 정정한다(치환 C9·C10 추가) |
| D3R-12 | T(작성자 공개) | assignments:46 PRODUCT-REVIEW 상태 칸 "[r7 판정 대기] — …" | H03 표 관례는 대문자 상태 토큰 + " — "다(예: 60행). 토큰 자리를 자리표시가 차지했다. 작성자 report §자리표시에서 이미 밝혔다. r7 결과(CHANGES_REQUESTED)가 지금 있으므로 바로 채울 수 있다 | 토큰을 확정하거나 임시 토큰(예: `CHANGES_REQUESTED_R7_FIX_R16_PENDING`)을 쓴다 |
| D3R-13 | T | `sources.md` 근거 표기 | ① §2 boundary lane 행에 AM3P-01의 출처 S30(`recheck-r5.md`:21)이 없다(SA1-19). ② §2 "손 기대 정정3건"과 boundary:126의 4범주 열거가 다르다(SA1-20). ③ assignments:48 "TEST-G16S-AUDIT-01은 선공개 가능(그 보고)"의 "그 보고"가 실제로는 `fix-r15/report.md`:86 문구다(SA2-10, 작성 시점 AUDIT 원판도 직접 확인하지 않음) | 근거 ID와 귀속을 고친다 |

## 3. 관찰(발견 수에 넣지 않음)

1. **`[정확25 QA 결과 대기]`의 근거가 바뀌었다.** sources §3과 report는 `fix-r15/qa-exact25-r1/qa.json`을 근거로 적었다. 그런데 그 QA는 메모리 부족으로 강제 중단됐고, root는 사용자 확인 전까지 다시 돌리지 않는다. 자리표시는 여전히 맞지만, 근거 경로는 "재실행 결과(경로 미정)"로 바꿔야 한다. 또 R16 이후 후보가 바뀌므로 정확25 tree 자체가 바뀔 가능성이 크다. D08 백업 `task/g04-f3-hold-u2 85a16d4`(fleet 338)는 반영되지 않았고, 작성자가 확인 사항 6으로 밝혔다.
2. **SA1-10**: boundary:118 "query-only proof도 fence와 **부채**를 정리하지 않는다"에서 부채 부분은 R12-ACK01(`decision-r12-ack01.json`:7, fence만 언급)에 직접 근거가 없다. 설계상 사실로 보이지만 출처를 다는 편이 낫다.
3. **SA1-21**: "정확 공개 범위 23파일"은 D08 백업이 정확25 tree라는 점과 함께 보면 공개 범위가 25로 바뀔 수 있다(낮은 확신).
4. **SA2-11**: cases:1351 "손 기대 정정은 root가 채택한 것뿐이다"는 원 시험 기대만 가리킨다면 맞다. 신규 관측 가정 정정(R7OBS01, R11P01 등, root 사전 위임)과 구분해 범위를 밝히기를 권한다.
5. **SA2 분류 외:** assignments:43 R13HAND01 서술이 엄격 경로 보존 조건(`decision-r13-hand01.json`:7~10)을 빠뜨렸다. assignments:84 G04-F3-HOLD "설계는 Codex 별도 배정"과 :99 RCY-D04-ROLES "ACTIVE"는 BASE 그대로인데 D06과 맞지 않는다. 범위 밖이며 root가 정한다.
6. **SA2-07:** cases:1386 "U2 이전 exact8 QA 11회 7.0~11.9초"는 범위는 맞다. 다만 11회 중 1회는 exact4다(`g04-f3-ci-fix-qa/exact4-r1`, 8.93 s). 표기를 정밀하게 할 수 있다.
7. **보완 제안(SA1):** boundary:70 "AM3-R04/R06 재검증"은 원문과 같다. 다만 R04 2건이 FIX-R7에서도 FAIL이었고 U2-AM4로 해소됐다는 연결이 없어 FIX-R7에서 끝난 것처럼 읽힌다.

## 4. 자리표시 판단

- `[r7 판정 대기]` 16곳은 모두 r7 결과가 들어갈 자리이고, 불필요한 곳은 없다. r7이 이미 나왔으므로 이제 채울 수 있다. 다만 r7과 R16 결정이 **자리표시 밖** 문장까지 바꾼다(D3R-01·02·04). 그래서 자리표시만 채우는 방식으로는 충분하지 않다.
- R16(FIX-R16·r8)을 위한 자리표시는 없다(D3R-03).
- `[정확25 QA 결과 대기]` 4곳은 위치는 적절하지만 근거 경로가 바뀌어야 한다(§3-1).

## 5. 직접 확인한 것과 하위 에이전트 근거에만 기댄 것

**직접 확인(이 세션):**
- §1 기계적 대조 전부
- boundary:3·33~47·54·72·88·118·128·130
- 머리말:14
- cases:1200·1278·1357·1384·1386
- assignments:45~48·60~63
- `decision-r12-ack01.json`:7·9~13
- `decision-r16-recheck-r7.json`:10~17
- `decision-r7-dead-01.json`:11
- `recheck-r7.md`:1·16~20·46~58
- `recheck-r5.md`:5~9·19~25(+ busy_timeout 0건)
- `fix-r8/report.md`:3·29, `fix-r8/prior-submission/report.md`:113~114
- `review-pa-r1/report.md`:126~127, `fix-r15/report.md`:81
- fleet 293·338·339
- pstats 재집계
- S01~S33 hash 재계산
- `fa4c3e0` 백업판 hash와 변경 diff
- final 대비 삭제 문구 grep

**하위 에이전트 근거만:**
- r7 변이 M01~M05 상세(`recheck-r7.md`:165~173)
- r7 :117·:120 기제 정정
- SA1-19·20, SA2-10·11의 원문 행
- C1~C8 치환 적용 재현
- junit 재계산(G16-S 29.93/29.92 s, 26/180/180/78)
- coverage 1741/1954·1761/1954 재계산
- fleet 시각 다수 행
- 긴 보고서는 판정 줄과 관련 절만 대조했다(하위 에이전트도 같음)

## 6. 산출물과 자기 점검

- 이 보고서는 `build/g04-f3-hold-u2-docs-review/r3-d06-review-p8.md`다.
- 증거는 `build/g04-f3-hold-u2-docs-review/r3-d06-p8/`에 있다.
  - `diffs/`: final 대비 boundary, §19, 머리말, 배정표 BASE·행 diff, 원 기록 변경 diff 2개
  - `sa1-findings.md`, `sa2-findings.md`(하위 에이전트 초안)
- r3 초안, final, 원 보고서, 공유 src/tests/docs, 배정표, Git, Claude 메모리는 수정하지 않았다. 시험 프로세스는 0이다. 하위 에이전트는 동시에 최대 2개였다.
- 이 판정은 최종 승인이 아니다. 발견의 채택과 종결은 root가 하고, 수정 뒤 재확인은 이 검토자가 한다.
