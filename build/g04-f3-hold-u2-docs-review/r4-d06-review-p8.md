CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 0 / S3 8. r3 검토 발견 13건(S2 2·S3 11)과 관찰 7건은 r4에서 모두 CLOSED다. 기계적 보존(BASE 접두, r1~r7 원문 byte, 배정표 변경 범위·열 수, 형식)도 이상 없다. 남은 8건 중 6건은 작성 뒤 생긴 사실(FIX-R16 REVIEW_READY, QTIMER main 공개, RECEIPT-02·OBS1-FIX·G1U·GS-P01 진행)과 어긋나는 현재형 문장, 기준 밖 자리표시, 근거 문서 불일치다. 2건은 원 기록의 조건을 빠뜨린 전사다. 모두 공개 전 갱신 단계에서 고칠 수 있다.

# G04-F3-HOLD-U2-DOCS-R4/R4B 비작성자 재확인(p8)

## 0. 대상·독립성·시점

- **배정:** root r13 G04-F3-HOLD-U2-DOCS-R4-RECHECK-P8(`build/d06-onboarding/assign-r13-p8-sent.jsonl`, fleet 2026-12-22T18:55:17Z).
- **대상(hash 직접 계산):**
  - r4 `build/g04-f3-hold-u2-docs/r4-d06/`: report `449b0c53…`, 후보는 다음 4개다. 그 밖에 response `c22bfda8…`, sources `566786bb…`가 있다.
    - boundary `c046e3dc…`
    - cases `cc239355…`
    - review `cadefe20…`
    - assignments `620de366…`
  - r4b `build/g04-f3-hold-u2-docs/r4b-d06/`: report `733d8a6a…`, assignments `07e6a2d8…`, rows-sources `7de7cd50…`
- **이전 검토:** `r3-d06-review-p8.md`(raw `b843c012…`, CHANGES_REQUESTED S2 2 / S3 11, 관찰 7)
- **세션:**
  - 검토자는 rcy-claude-p8(w5:p8, Claude), 작성자는 rcy-claude-p9(w5:p9)다.
  - 작성자와 검토자가 모두 Claude이므로 이 검토는 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.
- **하위 에이전트(D07, 이 세션의 일부, 동시 2개):**
  - SA1: r4 발견 종결과 새 사실 대조 → `r4-d06-p8/sa-r4.md`(`e5323a58…`)
  - SA2: r4b 행 전사와 자리표시 대조 → `r4-d06-p8/sa-r4b.md`(`6d8d9b64…`)
  - 시작 전 메모리: RAM 12.8 GB, 커밋 여유 5.3 GB
  - 두 에이전트 모두 작성자의 `factcheck.md`를 근거로 쓰지 않았다.
  - 아래 판정과 발견의 핵심 근거는 이 세션이 원문으로 직접 다시 확인했다. 하위 에이전트 근거에만 기댄 부분은 §5에 따로 적었다.
- **시점(UTC):**
  - r4 후보는 17:40Z(02:40 KST), r4b는 18:42~18:44Z에 작성됐다.
  - 작성 뒤 기록은 다음과 같다.
    - fleet 359(18:42:2xZ): FIX-R16 REVIEW_READY. 작성자 게이트의 전체 suite·coverage·wheel은 정확 tree `2e38575`(parent fb6c500)의 원격 CI로 넘어갔다
    - fleet 360(18:46:30Z): RECEIPT-02 공개 후보 `cbd4d23`, R16 gate CI 51139185635 실행 중
    - fleet 361(18:50:02Z): GS-P01-DECISIONS-R2
    - fleet 362: pA가 OBS1-FIX 비작성자 검토와 HEAVY 1건(a11y 1254)을 맡음
    - fleet 363(18:55:17Z): PRIV-QTIMER-S3 `fb6c500..4d7b297` main, CI 51125763911 success3
  - 검토 기준 시각은 fleet 364(18:55:17Z)까지이고, 로컬 `main`·`origin/main`은 `4d7b297`이다.
- 각 발견에 **T**(작성 시점에 이미 틀렸거나 알 수 있었음) 또는 **N**(작성 뒤 생긴 사실)을 붙였다.

## 1. 기계적 대조(직접 실행, 모두 이상 없음)

| 항목 | 결과 |
|---|---|
| BASE 원문 | U2가 바꾸는 BASE 두 파일의 blob은 `cf1e561`·`fb6c500`·`4d7b297`에서 모두 같다(assignments `dc167e8b…` 368494 B, cases `52d2d4d5…` 133624 B). boundary와 review는 세 commit 어디에도 없다 |
| 사례 문서 | 후보 = fb6c500 BASE 133624 B + `\n## 1…`(접두 일치) |
| 검토 문서 | r1~r7 원문(`4a59a42e`·`ced07782`·`8122358f`·`e8a49128`·`5fbec379`·`381ee677`·`92c082d4`)이 각각 정확히 1회 byte 그대로 들어 있다. 원문 사이에는 `\n\n## Product review Rn - verbatim\n\n`만 있고 R7 뒤는 EOF다. 머리말은 11437 B다 |
| 배정표 r4 | BASE 대비 16행(39~54) 삽입과 3행(BASE 46·48·69 → r4 62·64·85)의 상태 칸만 바뀌었다(칸 단위 대조) |
| 배정표 r4b | r4 대비 5행 삽입(50~54)과 r4 134 → r4b 139행 1곳만 바뀌었다. SA2가 확인한 사항은 다음과 같다. 이 세션은 diff 위치만 직접 확인했다 |
| | - 새 행과 139행은 6 pipe(5열)다 |
| | - `rows-r4b.txt`와 byte가 같다 |
| | - 상태 칸 6개가 대문자 토큰 + ` — ` 관례를 따른다 |
| 형식 | 후보 5개 모두 CR 0, BOM 0, 끝 LF 있음 |
| 자리표시 수(r4) | `[R16 결과 대기]` boundary 7 / cases 5 / review 3 / assignments 6, `[r8 판정 대기]` 4/7/3/5. report 표와 같다. 옛 형태(`[r7 판정 대기]`·`[정확25 QA 결과 대기]`)는 0이다 |

## 2. r3 발견과 관찰의 종결 판정

| ID | 판정 | 근거(r4 후보, 직접 확인한 것은 ◎) |
|---|---|---|
| D3R-01 S2 | **CLOSED** | ◎ boundary:96이 R12-ACK01을 결정 조건으로 적는다. boundary:98·cases:1418의 r7 U2P-R-07과 R16 결정 서술은 `recheck-r7.md`:48~60, `decision-r16-recheck-r7.json`:10과 맞다. 충족 여부는 `[R16 결과 대기]`·`[r8 판정 대기]`로 남아 있다. 표현 문제 1건은 D4R-08로 따로 적었다 |
| D3R-02 S2 | **CLOSED** | ◎ assignments:47 토큰은 `OPEN_S2_FIX_IN_R16`이고 분류 주체를 "작성자 root"로 밝혔다. boundary:142~147의 기제 서술은 r7 :117~:128과 결정 :14~:15에 맞는다(SA1, 판정 줄은 ◎) |
| D3R-03 | **CLOSED** | "현재 후보 = FIX-R15"를 "마지막 작성자 제출 FIX-R15 + R16 진행"으로 고쳤다. 그 뒤 R16 상태가 다시 바뀐 것은 D4R-01이다 |
| D3R-04 | **CLOSED** | boundary 변이 계보와 cases 변이 표에 r7 M01~M05가 있다. "엄격 oracle 약화 없음"과 U2P-R-10을 나눠 적었다(SA1) |
| D3R-05 | **CLOSED** | ◎ boundary와 cases가 "Job 전이 일부(claim, block_pending, 명시 계속)…fail은 acknowledgement 경로라 거부되지 않는다"로 고쳐졌다. cases:1385는 "26 FAIL(실행 속도에 따라 달라지는 1회 수치, pA 독립 재현은 53)"이다. boundary:140과 cases는 "R1 CHANGES_REQUESTED(S3 3) → R2 ACCEPTABLE"이다 |
| D3R-06 | **CLOSED** | S22·S32를 현재 raw로 다시 pin했고 작성 시점 판의 보존 위치 `fa4c3e0`을 적었다(response, sources). 공개 전 다시 pin하는 일은 남아 있다 |
| D3R-07 | **CLOSED** | ◎ boundary profile 표에 FIX-R5 CRLF 신규89 I09/I10 두 행이 돌아왔다. "작성자 통과는 pB의 최종 S1 재확인과 구분한다" 문장, FIX-R5 89/2302/36/288, P10 MASKED도 있다. SA1은 final과 문장 단위로 대조해 설명 없이 빠진 문장이 0임을 확인했다 |
| D3R-08 | **CLOSED** | r5 대조 범위를 줄였고, R7-DEAD-01을 "채택 결정, 적용 FIX-R8"로, r5 행을 두 관찰로 나눴다(SA1) |
| D3R-09 | **CLOSED** | ◎ 새 6행을 원 보고와 직접 대조했고 모두 일치한다. 선택 기준 문장도 있다 |
| | | - FIX-R6-AM3 = `fix-r7/prior-submission/report.md`:67~68 (0.649891/1.872087, 0.630686/1.894846) |
| | | - FIX-R7 = `fix-r8/prior-submission/report.md`:113~114 (0.553086/**1.966550**, 0.657738/1.868327) |
| | | - FIX-R10 = `fix-r10/report.md`:59~60 (0.664116/1.861654, 0.646595/1.874828) |
| D3R-10 | **CLOSED(원 기록 정정은 root)** | ◎ boundary·cases 모두 원 값과 재집계(read 30,424회 16.00초, check 30,415회 16.32초)를 함께 적었다. SA1이 pstats로 다시 집계해 15.999/16.325초를 얻었다. `fix-r15/report.md`:81은 아직 정정되지 않았다 |
| D3R-11 | **CLOSED** | ◎ C9(cases:1200, 1단계 `04362291…`·2단계 `e6daf44a…`를 이력형으로)와 C10(cases:1278, "재시도는 FIX-R3 당시0이었고, FIX-R12부터…")이 들어갔다. cases:1266 FIX-R3 이력 행의 "재시도0"은 이력이라 문제로 보지 않는다 |
| D3R-12 | **CLOSED** | ◎ assignments:46 토큰은 `CHANGES_REQUESTED_R7_FIX_R16_PENDING`이다 |
| D3R-13 | **CLOSED** | ①·② sources에 반영됐다. ③의 "선공개 가능" 문구는 AUDIT 공개로 후보에서 사라졌다. response의 설명과 맞지 않는 점은 D4R-07로 따로 적었다 |
| 관찰 1~4, 6, 7 | **CLOSED** | 정확25 RESOURCE 사실화, "부채" 삭제, 23 유지 근거, 손 기대 범위 구분, exact8 11회 표기, R04→AM4 연결(SA1, 정확25·exact8 문장은 ◎) |
| 관찰 5 | **CLOSED(root 이관)** | ROOT-DECISIONS 행에 R13HAND01·R12-ACK01 조건이 들어갔다. BASE 두 행(G04-F3-HOLD "Codex 별도 배정", RCY-D04-ROLES "ACTIVE")은 범위 밖으로 r4 report §4-3에 올렸다 |

## 3. 새 발견(모두 S3)

| ID | 시점 | 위치 | 내용과 근거 | 수정 제안 |
|---|---|---|---|---|
| **D4R-01** | N | assignments:45(r4·r4b) 토큰 `FIX_R16_AUTHOR_BLOCKED`와 본문, boundary:3, cases:1200 괄호, cases:1435, review:26 | ◎ 다섯 곳 모두 FIX-R16을 "작성 기준 01:03 KST 중간 보고 `6e7e133b…` BLOCKED"로 적었고, 자리표시 밖에 있다. 지금 `fix-r16/report.md`는 `a886ca0a…`(03:40 KST)이고 첫 줄은 REVIEW_READY다(신규89 LF·CRLF 89/89, 변이 묶음 23/23 KILLED). 작성자 게이트의 전체 suite·coverage·wheel은 정확 tree `2e38575`의 원격 CI 51139185635로 넘어가 실행 중이다(fleet 359·360). 또 assignments:48의 D08 백업은 `85a16d4`만 적었는데, 그 뒤 `1622f9c`(R16 WIP, fleet 354 17:56:45Z)가 생겼다(SA1). 시각을 밝힌 이력 문장이라 거짓은 아니다. 그러나 `[R16 결과 대기]`만 채우면 BLOCKED 토큰과 문장이 현재 상태로 남는다 | 토큰과 다섯 문장을 R16 결과를 채울 때 함께 다시 쓴다. 지금 고친다면 "REVIEW_READY `a886ca0a…`, 정확 tree `2e38575` gate CI [R16 결과 대기]"로 바꾼다 |
| **D4R-02** | N | boundary:3, cases:1200, review:3, assignments:48(BASE)·49("로컬 origin/main=fb6c500 확인") | ◎ main과 origin/main은 이제 `4d7b297`이다(fleet 363). U2 BASE 두 파일의 blob은 4d7b297에서도 같아(§1) 문서 내용에는 영향이 없다. QTIMER 4파일은 U2 23파일과 겹치지 않는다(SA1). 다만 "main fb6c500 위"라는 기준 문장과 assignments:49의 확인 시점 문장은 공개 때 실제 parent와 맞지 않게 된다. R16 tree `2e38575`의 parent도 fb6c500이다 | 공개 직전 실제 parent로 다시 pin한다. assignments:49는 확인 시각을 적거나 공개 사실로 바꾼다 |
| **D4R-03** | N | r4b assignments:50 PRIV-QTIMER-S3-PUBLISH, :139 PRIV-QTIMER-S3 | ◎ QTIMER는 18:55:17Z에 main `4d7b297`로 공개됐고 후보 CI 51125763911은 success3이다(fleet 363, 로컬 `main`·`origin/main`). 그런데 행은 아직 공개 전 상태로 적혀 있다. 위치는 다음과 같다 | 49행 AUDIT 선례처럼 `PUSHED_CI_SUCCESS`, push 범위와 CI로 채운다. 139행의 CLOSED 처리는 root가 정한다 |
| | | | - 50행 토큰 `PUBLISH_CANDIDATE_CI_PENDING` | |
| | | | - 50행 "후보 CI 51125763911 [CI 결과 대기]" | |
| | | | - 50행 "main 공개 SHA·같은 SHA CI [공개 대기]" | |
| | | | - 50행 "공개 뒤 그 단위가 main으로 재기준"(미래형) | |
| | | | - 139행 "main 공개·같은 SHA CI 성공 전에는 CLOSED가 아니다"(조건이 이미 충족됨) | |
| **D4R-04** | N | r4b assignments:51~54 | 다른 단위의 상태가 작성 뒤 바뀌었다. 아래 a~d다 | 행 생성 직전에 원 기록을 다시 읽어 a~d를 반영한다 |
| | | :51 RECEIPT-02 | **a.** ◎ 공개 후보 `cbd4d23`이 있다(`publish/publish-spec-result.json`: parent `4d7b297`, tree `978b7fc4`, 3파일, PUSHED_VERIFIED). p9 공개 문서 R1은 CHANGES_REQUESTED S3 2다(`publish/docs-review-p9-r1.md` 첫 줄). 그래서 토큰 `REVIEW_ACCEPTABLE_PUBLISH_PENDING`은 낡았다. 또 "정확2·BASE fb6c500"은 작성자 후보 기준이고, 50행 QTIMER는 공개 commit 기준(정확4, 검토 문서 포함)이라 두 행의 기준이 다르다 | |
| | | :52 OBS1-FIX | **b.** ◎ "비작성자 검토 pB 또는 pA(판정)"이지만 pA로 정해졌고 HEAVY 1건(a11y 1254)도 pA 몫이다(fleet 362) | |
| | | :53 G1U | **c.** ◎ "구현은 pB가 … 진행", 토큰 `…_IMPL_IN_PROGRESS`라고 적었다. 그러나 root r10이 멈추게 했다(`impl/checkpoint.md` "root r10 지시로 일시 중단", fleet 359 "G1U paused") | |
| | | :54 GS-P01 | **d.** ◎ "비작성자 계약 검토는 root 배정 예정 [검토 대기]"이지만 pA 검토가 끝났다(`r2-review-pa/report.md` `5e045f20…` ACCEPTABLE S3 2). `decisions-r2.json`이 GD-11a·GD-22a·GD-23·RV-01·RV-02를 정했다. 필수 변이는 "GS-P01 26 + MG10 + MG11 = 28"이 됐다. 그래서 토큰 `CONTRACT_R2_DRAFT_REVIEW_PENDING`, "필수 변이 26", "귀속은 root 확인", `[판정 대기]`는 일부 또는 전부 낡았다 | |
| **D4R-05** | T | r4b assignments:50~54 | ◎ root 기준인 세 형태(`[R16 결과 대기]`·`[r8 판정 대기]`·`[공개 대기]`) 밖의 자리표시가 6종 10개 있다. 위치는 다음과 같다. r4 행에는 기준 밖 자리표시가 0이다. 다만 r9 배정 원문(`assign-r9-p9-sent.jsonl` `d49428dc…`)이 "'[공개 대기]', '[검토 대기]' **같은** 자리표시로 둡니다"라고 적었다. 따라서 작성자의 숨은 위반이 아니라 배정 문구와 이번 기준 사이의 충돌이다. r4b report §1도 이를 모두 드러내 적었다 | root가 기준을 정한다. 기준을 유지하면 D4R-03·04로 사실이 나온 것은 채우고, 남는 것은 세 형태 중 하나로 바꾸거나 형태 목록을 늘리는 결정을 기록한다 |
| | | | - `[검토 대기]` 5개: 51, 52, 53×2, 54 | |
| | | | - `[CI 결과 대기]` 1개: 50 | |
| | | | - `[HEAVY 결과 대기]` 1개: 52 | |
| | | | - `[봉인 대기]` 1개: 53 | |
| | | | - `[구현 결과 대기]` 1개: 53 | |
| | | | - `[판정 대기]` 1개: 54 | |
| **D4R-06** | T | r4b assignments:51, :52 | 원 기록의 조건이 빠진 전사(OVERSTATED)가 두 곳 있다 | a는 "BASE 40 ms/행 지연 모사·maxfail 5 기준 각 5 FAIL"로 적는다. b는 "주입 2행 × 3사본 + 실제 2행 × 2사본(fb6c500·QTIMER) = 10/10"으로 적는다. 원 보고 첫 줄 정정 여부는 root가 정한다(작성자 p8은 정정할 수 있다) |
| | | | **a.** ◎ "수명 6 s 기제에서 원본 BASE·U2 각 5 FAIL"이라고 적었다. 그러나 원 보고 `test-ui-receipt-02/report.md`:49·:51은 다음과 같다. p9 자신의 공개 문서 검토 P9R-01과 같은 종류다 | |
| | | | - BASE 수치는 BASE에 40 ms/행 지연을 모사하고 maxfail 5로 돌린 K1b다 | |
| | | | - U2 수치는 maxfail 5로 돌린 K3b다 | |
| | | | - 둘 다 "5"는 maxfail 상한에서 멈춘 수다 | |
| | | | **b.** ◎ "주입 2행·실제 `.tmp-` 2행이 BASE·fb6c500·QTIMER 후보에서 10/10"이라고 적었다. 원 보고 `gs-p01-obs1/report.md` 실행 표(19~23행)를 보면 다음과 같다 | |
| | | | - REAL-IDLE·REAL-REC는 fb6c500·qtimer에서만 실행했다 | |
| | | | - 10 = 주입 2 × 3사본 + 실제 2 × 2사본이다 | |
| | | | - 행 문장은 원 보고 첫 줄을 충실히 옮긴 것이다. **과장의 원천은 원 보고 첫 줄이고, 그 보고의 작성자는 이 검토자(p8)다** | |
| **D4R-07** | T | r4 `sources.md`:110·112·119, `response.md`:19·48, sources S35 | 근거 문서가 최종 후보와 맞지 않는다. 후보 본문에는 영향이 없다 | 근거 문서를 최종 후보에 맞추고, 공개 전 재생성 때 S35를 다시 pin한다 |
| | | | - ◎ sources는 "삽입 15행"이라고 적었지만 실제는 16행(39~54)이다 | |
| | | | - ◎ sources:119와 response:19는 토큰을 `FIX_R16_ASSIGNED`로 적었지만 후보에는 0건이고, 후보는 `FIX_R16_AUTHOR_BLOCKED`다 | |
| | | | - ◎ response:48은 "선공개 가능(fix-r15/report.md)"으로 고쳤다고 적었지만 그 문구는 후보에 없다 | |
| | | | - S35 D06 hash `a2884348…`는 현재 `46119f22…`이고, 파일은 r4 최종 생성 5분 전인 02:35:47 KST에 갱신됐다(SA1) | |
| **D4R-08** | T | boundary:98 "stop 경로는 예외를 DEFERRED로 처리해 원본 손실은 관측하지 못했다" | ◎ `recheck-r7.md`:58은 두 문장을 따로 말한다. "그래서 원본 손실은 **없고**, fail-closed 거부와 복구 지연으로 나타난다"와 "전제 조건이 좁아서 **자연 발생 재현은** 관측하지 못했다"이다. 후보는 이 둘을 섞었다. 주장이 더 약해진 쪽이라 위험은 낮다 | "원본 손실은 없고 fail-closed 거부·복구 지연으로 나타나며, 자연 발생 재현은 관측하지 못했다"로 고친다 |

## 4. 관찰(발견 수에 넣지 않음)

1. **상태 토큰과 자리표시(SA1-A).** assignments 상태 토큰 5개(:45·:46·:47·:48·:64)에는 자리표시가 없다. R16·r8 결과가 나오면 자리표시만이 아니라 토큰도 다시 써야 한다. 생성기에 토큰 갱신 단계를 두기를 권한다.
2. **review:26 `[R16 결과 대기](작성 기준 …)`.** 괄호가 바로 붙어 링크 문법처럼 보인다. 대상에 공백이 있어 CommonMark 링크는 아니지만, 채울 때 사이에 공백을 두는 편이 안전하다.
3. **R12/R13 작성자 표기.** review:5는 pA로 적었고, 원 보고 기준으로 맞다. 같은 문서에 결속한 r7 원문은 "R12~R15 작성자 root"다. r4 report §4-2에서 이미 root에 올렸다.
4. **G1U 행 "T component".** :53의 "T component 이름·version·FP 고정"은 root 판정 `decisions-r1.json` 원문("Q3: fix the T component name, version and FP")을 옮긴 것이다. 다만 배정표에는 T의 정의가 없다. 봉인 대기 중인 AM0 r3는 이 component를 `security.consent.legacy`로 이름 지었다(AM0 작성자도 p8이다). 봉인 뒤 "T component(`security.consent.legacy`)"처럼 이름을 붙이기를 권한다.
5. **OBS-1 report hash 변화(SA2 F33).** r4b는 "현재 파일 34b3802c는 판정 뒤 사본 삭제 문구 추가"라고 적었다. SA2는 0e8b8803 판이 없어 바뀐 범위를 확인할 수 없다고 보았다(UNSUPPORTED). 그 파일의 작성자인 이 세션의 기록으로는, 판정 뒤 고친 것은 사본 tree 삭제 문장 1곳(root 커밋 메모리 공지에 따른 것)뿐이다. 다만 이것은 작성자 자기 진술이며 독립 검증은 아니다.

## 5. 직접 확인한 것과 하위 에이전트 근거에만 기댄 것

- **직접 확인(◎ 표시와 §1 전부):**
  - BASE blob 3개 commit 대조, 사례 문서 접두, 검토 문서 r1~r7 결속, 배정표 칸 단위 diff, 형식, 자리표시 수
  - D3R-01·02·05·07·09·10·11·12의 해당 문장
  - D4R-01~08의 근거 문장과 원 기록
  - fleet 354~364행, `git rev-parse main origin/main`
- **하위 에이전트 근거에만 기댄 것:**
  - D3R-04·06·08과 관찰의 세부 문장 위치
  - D3R-07의 문장 단위 전수 대조
  - D3R-10 pstats 재집계(이 세션은 r3에서 같은 값을 직접 집계했다)
  - r4b 행 사실 63건 중 MATCH 45건의 개별 대조와 hash 33개 재계산
  - D4R-02의 "QTIMER 4파일과 U2 23파일 겹침 0"
  - D4R-07의 S35 hash
- **확인하지 못한 것:**
  - 원격 CI 결과는 원격 조회 없이 fleet과 로컬 ref로만 확인했다.
  - r4 C1~C11 치환 재적용과 r4b 생성기 재실행은 하지 않았다. diff와 출력 hash로 대신했다.
  - 이전 판 hash(`2894f7d2`, `0e8b8803`, `6e7e133b`)의 파일은 다시 계산하지 않았다.
  - r7 perf 원시 JSON은 다시 계산하지 않았다.

## 6. 정리와 권고

- r3에서 요구한 정정은 모두 들어갔다. r4 후보 본문의 전사 정확성도 r3보다 크게 나아졌다(SA1: 새 사실 대조 MATCH 29, MISMATCH 3, STALE 3, 그중 MISMATCH 2건은 근거 문서).
- 남은 8건 중 D4R-01~04는 작성 뒤 사실이다. U2 문서 commit은 어차피 R16 결과·r8·공개 SHA를 채운 뒤에 나가므로, 그 재생성 때 한 번에 갱신하면 된다. 그 재생성의 수락 조건으로 다음을 권한다.
  - 토큰과 자리표시 밖 현재형 문장 재작성(D4R-01·03·04)
  - 실제 parent로 BASE 재pin(D4R-02)
  - 자리표시 기준 확정(D4R-05)
- D4R-06·08은 지금 고칠 수 있는 전사 정정이다.
- D4R-06b는 이 검토자가 쓴 원 보고에서 나왔다. root가 원하면 p8이 OBS-1 report 첫 줄 정정을 맡을 수 있다(배정 필요).
- 자기 최종 승인은 하지 않는다. 종결은 root 판정으로 정한다.

## 7. 산출물과 규칙

- **산출:** 이 파일과 하위 에이전트 초안 2개(`r4-d06-p8/sa-r4.md`, `sa-r4b.md`)다.
- **실행:** 시험·빌드·QA 실행은 0이다. python `-I` 읽기 스크립트와 sha256 계산만 했다.
- **Git:** 읽기만 했다(`show`, `cat-file`, `rev-parse`, `log`). `git status --short`는 시작 때와 같다(다른 세션의 미추적 4건).
- **규칙 관련 보고:** SA1은 작업 초반에 BASE 두 파일을 이 세션의 scratchpad에 잠시 복사해 hash만 계산하고 지웠다. 지정한 한 파일 밖의 쓰기라 지시 위반이며, `sa-r4.md` §7에 적혀 있다. 저장소, Git, 메모리, herdr에는 쓴 것이 없다.
- **쓰지 않은 것:** 공유 src/tests/docs, 배정표, 후보 원본, Claude 자동 메모리.
- **외부 호출:** 실음성·모델·외부 네트워크 호출은 0이다.
