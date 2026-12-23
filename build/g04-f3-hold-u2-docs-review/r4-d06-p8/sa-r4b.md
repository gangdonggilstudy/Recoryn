집계: 사실 63건 = MATCH 45 / STALE 15 / OVERSTATED 2 / UNSUPPORTED 1 / MISMATCH 0. 심각도 후보는 S2 4건(QTIMER의 STALE), 나머지 S3 14건. 기계 확인은 PASS다(삽입 5행과 상태 칸 1곳뿐, 열 수 일치). 현재 파일로 다시 계산한 hash 33개(메시지 sha 1개 포함)는 모두 일치한다. 이전 판 hash 2개(2894f7d2, 0e8b8803)는 기록으로만 뒷받침되며 다시 계산할 수 없다. 자리표시는 26개 9종이다. 기준 안 3종은 `[R16 결과 대기]` 6, `[r8 판정 대기]` 5, `[공개 대기]` 5다. 기준 밖 6종 10개는 `[검토 대기]` 5, `[CI 결과 대기]` 1, `[HEAVY 결과 대기]` 1, `[봉인 대기]` 1, `[구현 결과 대기]` 1, `[판정 대기]` 1이며, 모두 새 행(50~54줄)에 있다. 이미 사실이 나왔는데 남은 자리표시는 5개다(50줄 `[CI 결과 대기]`·`[공개 대기]`, 53줄 `[구현 결과 대기]`, 54줄 `[검토 대기]`·`[판정 대기]`).

# G04-F3-HOLD-U2-DOCS-R4B 비작성자 재확인 발견 초안(sa-r4b)

- 작성: rcy-claude-p8(w5:p8)의 하위 에이전트다. 발견 목록 초안일 뿐이고 최종 보고서는 p8이 쓴다. 자기 최종 승인은 하지 않는다. 같은 모델(Claude) 사이의 검토이므로 D06 예외다.
- 대상
  - `build/g04-f3-hold-u2-docs/r4b-d06/report.md`(`733d8a6a…`, 재계산 일치)
  - `candidate/assignments.md`(`07e6a2d8…`)
  - `rows-sources.md`(`7de7cd50…`)
  - `work/rows-r4b.txt`(`35851afc…`)
  - `work/make_r4b.py`(`a085c78e…`), `work/proof-r4b.json`(`12049bda…`)
  - 위 파일의 hash는 report §4와 모두 일치한다.
- 기준 입력: r4 후보 `r4-d06/candidate/assignments.md`(`620de366…`, 재계산 일치)
- 확인 시각: 2026-12-22T19:02:44Z(`date -u`)
  - 로컬 `main`과 `origin/main`은 둘 다 `4d7b29756915d7a9b3be243be53d34a90f6e2546`이다(`git rev-parse`, 원격 조회 없음).
  - fleet 기록은 364행까지 있다.
- r4b 작성 시각(mtime, KST): `rows-r4b.txt` 03:42:53, `candidate/assignments.md` 03:42:55, `report.md` 03:44:30. 아래 STALE은 모두 이 시각 **뒤에** 생긴 기록과 어긋나는 것이다. 작성 시점의 오류가 아니라 시간이 지나 낡은 것이다.
- 실행: 읽기와 집계용 `python -I` 스크립트, `sha256sum`, 읽기 전용 Git(`rev-parse`, `show`, `log`, `branch --contains`, `for-each-ref`)만 썼다. 시험·빌드 0, Git 쓰기 0, 네트워크 0, herdr 0.

## 1. 기계 확인

| 항목 | 결과 |
| --- | --- |
| r4 대비 줄 diff(difflib, `autojunk=False`) | 두 곳뿐이다. ① `insert` r4 49행 뒤 → r4b 50~54행(5행) ② `replace` r4 134행 → r4b 139행(1행). 줄 수는 728 → 733(+5) |
| 삽입 위치 | r4b 49행 `TEST-G16S-AUDIT-01` 바로 뒤. 행 ID는 PRIV-QTIMER-S3-PUBLISH, TEST-UI-RECEIPT-02, GS-P01-OBS1-FIX, G09a-D28-G1U, GS-P01 순서다 |
| `rows-r4b.txt`와의 일치 | r4b 50~54행과 바이트 단위로 같다 |
| 열 수 | 표 머리 37행 `\| 배정 \| 세션 \| 현재 쓰기 \| 교육 후 첫 작업 계획 \| 상태 \|`는 파이프 6개다. 새 5행과 139행도 각각 6개이고 `\|` 이스케이프는 0이다 |
| 139행 교체 범위 | 칸 1~4는 r4 134행과 같고 칸 5(상태)만 다르다. 옛 상태 문장은 새 문장 안에 "관측 원문:"으로 그대로 남아 있다 |
| CR·BOM | r4, r4b 모두 CR 0, BOM 0 |
| backtick 짝 | 50~54행 4·12·12·2·2개, 139행 0개(모두 짝수) |
| 상태 칸 형식 | 새 5행과 139행 모두 `^ [A-Z][A-Z0-9_]* — ` 관례에 맞다(PUBLISH_CANDIDATE_CI_PENDING, REVIEW_ACCEPTABLE_PUBLISH_PENDING, REVIEW_READY_HEAVY_PENDING, SCOPE_ADOPTED_AM0_SEAL_PENDING_IMPL_IN_PROGRESS, CONTRACT_R2_DRAFT_REVIEW_PENDING, FIX_PUBLISH_CANDIDATE). 첫 표(37~510행)에서 관례를 벗어난 9행(149·155의 하이픈 토큰, 413·446·457·468·480·485·488의 ` / ` 복합 토큰)은 r4부터 있던 것으로, 이번 diff와 관계없다 |
| 생성기 | `make_r4b.py`에는 입력 hash, 정확 1회 치환, 역변환 복원, 줄 수 +5 assert가 있다. `proof-r4b.json`의 기록 값은 위 재계산과 같다. 생성기는 다시 실행하지 않았다 |

## 2. 행별 대조

분류 기준
- **MATCH:** 원 기록과 같다.
- **STALE:** r4b 작성 뒤 바뀐 사실과 어긋나는 현재형이다.
- **OVERSTATED:** 원 기록보다 넓게 단정한다.
- **UNSUPPORTED:** 원 기록으로 확인할 수 없다.
- **MISMATCH:** 원 기록과 다르다.

"줄"은 r4b `candidate/assignments.md`의 줄 번호다. fleet는 `build/orchestrator-watchdog/fleet-events.log`의 행 번호이고, orch는 `build/orchestrator-current.json`이다.

### 2.1 PRIV-QTIMER-S3-PUBLISH(50줄)와 PRIV-QTIMER-S3 상태 칸(139줄)

| # | 사실 | 줄 | 원 기록 근거 | 분류 | 심각도 | 수정 제안 |
| --- | --- | --- | --- | --- | --- | --- |
| F01 | 작성 rcy-claude04, 진단·후보는 root 하위 에이전트(D07) | 50 | `build/priv-qtimer-s3/report.md` 3행 | MATCH | — | — |
| F02 | pB 비작성자 제품 검토 / p8 사례 문서·공개 문서 검토 / root 공개 | 50 | `review-pb-r1/report.md` 1·3행, `docs-review-p8-r1.md`·`-r2.md`, `publish/docs-review-p8-r1.md` | MATCH | — | — |
| F03 | 정확4 경로, 신규 2 | 50 | `git show --name-status 4d7b297`: A `docs/reviews/priv-qtimer-s3-review.md`, A `docs/testing/priv-qtimer-s3-cases.md`, M `src/recoryn/ui/main.py`, M `tests/ui/test_desktop_ui.py` | MATCH | — | — |
| F04 | hash 8개: 5d4050f6·a1d0a758·b7c85feb·97aec456·21847d6b·3671a916·f90d758d·e6a3079b | 50 | `sha256sum`으로 다시 계산, 8/8 일치 | MATCH | — | — |
| F05 | alive guard로 파괴된 창의 QTimer·위젯 접근을 막음 | 50 | report.md 24~27행(`a11y.alive`) | MATCH | — | — |
| F06 | BASE cf1e561에서 신규 8행 BASE 4 FAIL → 후보 8 PASS, LF·CRLF 사본 모듈 PASS | 50 | report.md 1행 | MATCH | — | — |
| F07 | pB R1 ACCEPTABLE S3 2(사례 문서 r3에 반영) | 50 | `review-pb-r1/report.md` 1행. fleet 352행. orch `units.PRIV-QTIMER-S3.case_doc_r3` | MATCH | — | — |
| F08 | p8 사례 R1 CHANGES_REQUESTED S3 11 → R2 ACCEPTABLE, p8 공개 문서 R1 ACCEPTABLE OPEN0 | 50 | 세 검토 파일의 1행 | MATCH | — | — |
| F09 | commit 4d7b297, parent fb6c500, tree 8fe22de2, 4파일, task/priv-qtimer-s3-publish PUSHED_VERIFIED | 50 | `publish/publish-spec-result.json`. `git show --format=%P/%T 4d7b297` | MATCH | — | — |
| F10 | "후보 CI 51125763911 `[CI 결과 대기]`" | 50 | fleet 363행(2026-12-22T18:55:17Z): "candidate CI 51125763911 success3". orch `units.PRIV-QTIMER-S3.publish` | **STALE** | S2 | "후보 CI 51125763911 success3" |
| F11 | "main 공개 SHA·같은 SHA CI `[공개 대기]`" | 50 | fleet 363행 "PRIV-QTIMER-S3 fb6c500..4d7b297 main … ls-remote verified". `git rev-parse main origin/main` = 4d7b297(둘 다) | **STALE** | S2 | "main fb6c500..4d7b297(ff, 2026-12-22T18:55:17Z), 같은 SHA 후보 CI 51125763911 success3" |
| F12 | 상태 토큰 PUBLISH_CANDIDATE_CI_PENDING | 50 | orch `units.PRIV-QTIMER-S3.state` = "PUSHED_MAIN" | **STALE** | S2 | 49행 TEST-G16S-AUDIT-01의 관례대로 `PUSHED_CI_SUCCESS — push fb6c500..4d7b297 …` |
| F13 | "GS-P01-OBS1-FIX의 BASE이며 공개 뒤 그 단위가 main으로 재기준"(미래형) | 50 | `build/gs-p01-obs1/severity-decision.json` unit. 공개는 이미 끝났다(F11) | **STALE** | S3 | "공개로 main = 4d7b297이 되어 OBS1-FIX BASE와 같아졌다" |
| F14 | 기존 행의 앞 4칸과 관측 원문은 그대로, 상태 칸만 교체 | 139 | difflib(§1) | MATCH | — | — |
| F15 | root 진단 a1d0a758, 원인(지연 삭제가 queued 종료 완료보다 먼저 처리됨) | 139 | `diagnosis.md` 3행(root 진단 하위 에이전트), report.md 35~36행 | MATCH | — | — |
| F16 | 토큰 FIX_PUBLISH_CANDIDATE, "공개 후보 4d7b297에서 공개를 기다린다. main 공개·같은 SHA CI 성공 전에는 CLOSED가 아니다" | 139 | F10·F11 근거. 이 문장이 스스로 정한 CLOSED 조건(main 공개, 같은 SHA CI 성공)이 이미 충족됐다 | **STALE** | S2 | 토큰을 CLOSED 계열로 바꾸고(예: `FIXED_PUSHED_MAIN`), "4d7b297로 main 공개(2026-12-22T18:55:17Z), 후보 CI 51125763911 success3"를 적는다 |

### 2.2 TEST-UI-RECEIPT-02(51줄)

| # | 사실 | 줄 | 원 기록 근거 | 분류 | 심각도 | 수정 제안 |
| --- | --- | --- | --- | --- | --- | --- |
| F17 | pB 작성 / root 하위 에이전트 비작성자 검토(D06 예외) / root 공개 | 51 | `build/test-ui-receipt-02/report.md` 3행. `review-root-r1/report.md` §0 | MATCH | — | — |
| F18 | 정확2: `tests/ui/test_resource_policy_ui.py`, `docs/testing/g11-resource-policy-cases.md` | 51 | report.md "후보(정확 2파일)" 표. 단위 후보 기준으로는 맞다. 공개 commit 기준과의 차이는 F27에 적었다 | MATCH | — | — |
| F19 | report 2894f7d2 → 정정 7b020449(`report-correction-r1.json`) | 51 | 현재 report.md raw `7b020449…`(재계산 일치). 2894f7d2는 correction json과 검토 §0에만 있고, 이전 판 파일이 없어 다시 계산할 수 없다 | MATCH | — | — |
| F20 | 검토 R1 58053b48, 후보 시험 89aca20b, 문서 5b5c0eec, BASE fb6c500 | 51 | 검토 파일과 `candidate/` 2파일을 다시 계산, 일치. report.md 9행 | MATCH | — | — |
| F21 | `Window.audit()`의 본문이 `SEnv.audit()`과 같다. 입력·ID·분모(Ua 144, Ub 48, 모듈 200 node)·oracle·제품 불변 | 51 | report.md "시험 변경 내용", 검토 §1 | MATCH | — | — |
| F22 | "수명 6 s 기제에서 원본 BASE·U2 각 5 FAIL(`DELETION_HISTORY_UNAVAILABLE`) → 수정 192 PASS" | 51 | report.md 기제 표 K1b: BASE 원본에 **40 ms/행 지연 모사**, **maxfail 5**, 수집 103. K3b: U2 원본, **maxfail 5**, 수집 80. "5 FAIL"은 maxfail 상한에서 멈춘 수이고, BASE 쪽 FAIL은 지연 모사 조건에서만 났다(지연 없는 1차 K1은 192 PASS, 같은 report "1차 실행" 절) | **OVERSTATED** | S3 | "BASE 원본(40 ms/행 지연 모사)·U2 원본은 maxfail 5에서 각 5 FAIL". p9 자신의 공개 문서 검토 `publish/docs-review-p9-r1.md` 1행 ②("BASE 기제 FAIL의 지연 조건이 빠졌다")와 같은 누락이다 |
| F23 | 정상 모듈 200 PASS(BASE·U2 × LF·CRLF), 호출 지점 변이 2/2 KILLED, U2는 R15 spec overlay | 51 | report.md N1~N4, V1b·V2b, 머리말 | MATCH | — | — |
| F24 | 검토 R1 ACCEPTABLE OPEN S3 1(RCP2-R-01, 실제 +15/−0·+6/−0) | 51 | `review-root-r1/report.md` 1·115행 | MATCH | — | — |
| F25 | RCP2-R-01 정정 재확인 `[검토 대기]` | 51 | 종결 기록이 아직 없다. `publish/docs-review-p9-r1.md` 114행 P9R-01도 "닫은 주체 없음"을 지적한다 | MATCH(사실) | S3(형식만) | 형식이 기준 밖이다(§3) |
| F26 | 상태 토큰 REVIEW_ACCEPTABLE_PUBLISH_PENDING(공개 후보 없음 전제) | 51 | `publish/publish-spec-result.json`(03:46:12 KST): cbd4d23, parent 4d7b297, tree 978b7fc4, 3파일, task/test-ui-receipt-02-publish PUSHED_VERIFIED. fleet 360행(18:46:30Z). orch `units.TEST-UI-RECEIPT-02.state` = "PUBLISH_CANDIDATE_CI". p9 PUBLISH-DOCS-R1 CHANGES_REQUESTED S3 2(`publish/docs-review-p9-r1.md`, 03:52:07 KST) | **STALE** | S3 | 공개 후보 cbd4d23(QTIMER 위, 3파일)과 문서 검토 R1 상태를 적거나, r4b 기준 시각을 명시한다 |
| F27 | "정확2"·"BASE fb6c500"과 실제 공개 commit의 불일치 | 51 | `git show --stat cbd4d23`: `docs/reviews/test-ui-receipt-02-review.md`(신규)를 더한 3파일, parent 4d7b297. 같은 표에서 QTIMER 행(50줄)은 공개 commit 기준으로 "정확4"(후보 3 + 검토 문서)를 적었다 | **STALE**(행 사이 기준 불일치) | S3 | 두 행의 파일 수 기준을 하나로 맞춘다(공개 commit 기준이면 "정확3, parent 4d7b297") |
| F28 | 공개 SHA·같은 SHA CI `[공개 대기]` | 51 | main = 4d7b297이며 cbd4d23은 아직 main이 아니다 | MATCH | — | — |

### 2.3 GS-P01-OBS1-FIX(52줄)

| # | 사실 | 줄 | 원 기록 근거 | 분류 | 심각도 | 수정 제안 |
| --- | --- | --- | --- | --- | --- | --- |
| F29 | w5:p8 작성 | 52 | `build/gs-p01-obs1-fix/report.md` 3행 | MATCH | — | — |
| F30 | 비작성자 검토 "pB 또는 pA(판정)", 검토 `[검토 대기]` | 52 | 판정 unit의 문구와는 맞다. 이후 fleet 362행과 orch `units.GS-P01-OBS1-FIX.review`에 "pA GS-P01-OBS1-FIX-REVIEW-R1 assigned 2026-12-22T18:53:57Z"가 있다. `review-pa-r1/`에는 probe/·repro/만 있고 report는 아직 없다 | **STALE**(검토자 확정) | S3 | "비작성자 검토 pA(R1 배정 2026-12-22T18:53:57Z)". `[검토 대기]`의 사실 자체는 아직 유효하다 |
| F31 | 정확3: main.py, `tests/ui/test_operation_busy_ui.py`(신규), `docs/testing/gs-p01-obs1-cases.md`(신규) | 52 | obs1-fix report §1 | MATCH | — | — |
| F32 | 재현 report 0e8b8803이 판정 입력 | 52 | severity-decision.json `input`. 이전 판 파일이 없어 다시 계산할 수 없다 | MATCH(기록 근거) | — | — |
| F33 | "현재 파일 34b3802c는 판정 뒤 사본 삭제 문구 추가" | 52 | hash `34b3802c…`는 재계산 일치. mtime 2026-12-23 03:38:43 KST(18:38:43Z)로 판정 18:00:53Z보다 뒤다. 117행에 "root 운영 공지(끝난 사본 tree 삭제)에 따라 나중에 삭제했다"가 있다. 그러나 0e8b8803 판이 남아 있지 않아 **바뀐 것이 이 문구뿐인지**는 확인할 수 없다. 이 변경을 적은 다른 기록도 찾지 못했다(`gs-p01-obs1*`, `gs-p01-contract/r2`, orch, `d06-onboarding`에서 0e8b8803 검색) | **UNSUPPORTED**(내용 부분) | S3 | "판정 뒤 03:38 KST 수정(117행 사본 삭제 문구 포함)"처럼 확인된 범위로 줄인다 |
| F34 | 판정 OBS1-SEVERITY-R1 da070656, report 48f9a320, 후보 main.py a738307c | 52 | 다시 계산해 일치(후보 `candidate/src/recoryn/ui/main.py` 포함) | MATCH | — | — |
| F35 | S1: `operation()`→`_update_controls()` 저장소 읽기 1회 실패로 busy가 영구 True(녹음 중 정지·창 닫기·절전 처리 막힘) | 52 | severity-decision `verdict` | MATCH | — | — |
| F36 | "주입 2행·실제 `.tmp-` 잔여 2행이 BASE·fb6c500·QTIMER 후보에서 10/10 재현" | 52 | `build/gs-p01-obs1/report.md` 1행과 판정 verdict의 문장을 옮긴 것이다. 그러나 같은 report 19~23행 표에서 REAL-IDLE·REAL-REC의 사본은 "fb6c500 / qtimer"뿐이다. BASE(이어받은 `tree/`, cf1e561)에서는 주입 2행만 실행했다. 10 = 주입 2×3 + 실제 2×2다 | **OVERSTATED**(원 기록의 과장을 그대로 옮김) | S3 | "주입 2행(BASE·fb6c500·QTIMER)과 실제 잔여 2행(fb6c500·QTIMER), 실행 10/10" |
| F37 | p8 제안 S2, root S1. GS-P01b에서 떼어 낸 우선 단위 | 52 | obs1 report 1행. verdict. `gs_p01_effect` | MATCH | — | — |
| F38 | "BASE는 QTIMER 공개 후보 4d7b297(QTIMER main 공개 뒤 재기준)" | 52 | F11. 이제 main이 4d7b297이다 | **STALE** | S3 | "BASE 4d7b297(= main, QTIMER 공개 뒤)" |
| F39 | 회귀 10행 BASE FAIL → 후보 PASS(LF·CRLF), 변이 8/8 KILLED, ruff·format·mypy PASS, 기존 25 모듈 LF·CRLF 각 3287 PASS, 녹음·저장 경로 불변 | 52 | obs1-fix report 1행, §2 ③, §3 | MATCH | — | — |
| F40 | `test_basis_a11y_ui`(1254) HEAVY `[HEAVY 결과 대기]` | 52 | fleet 362행: pA에 단일 heavy slot을 줬다. 결과 파일은 아직 없다 | MATCH(사실) | S3(형식만) | 형식이 기준 밖이다(§3) |
| F41 | 상태 REVIEW_READY_HEAVY_PENDING, 공개 `[공개 대기]` | 52 | orch `units.GS-P01-OBS1-FIX.state` "REVIEW_READY …" | MATCH | — | — |

### 2.4 G09a-D28-G1U(53줄)

| # | 사실 | 줄 | 원 기록 근거 | 분류 | 심각도 | 수정 제안 |
| --- | --- | --- | --- | --- | --- | --- |
| F42 | 역할: p8 범위 r1~r3·AM0 / root 하위 에이전트 평가·r2 재검토, root 판정·봉인 / pB 구현 / pA 제품 검토(변이 10) / root 공개 | 53 | `report.md` 3행, `root-eval/eval.md` 3행, `root-eval/r2-review.md` 3행, `r3/report.md`, r8c 원문 | MATCH | — | — |
| F43 | 정확7 예정(경로 7개), 배정표는 뒤 문서 commit | 53 | `r2/scope.md` §11(152~164행), r8c 원문 | MATCH | — | — |
| F44 | hash 9개: 68101134·2d97cf08·84ab7bbf·e08938ee·9eb5dc52·ece1b817·244c9118·57151167·a267b506 | 53 | 다시 계산, 9/9 일치 | MATCH | — | — |
| F45 | Q1~Q6 채택, AM0 append 전용(봉인·root 명시 채택, golden 미수정), T component 이름·version·FP 고정, D18 좌표 hard 제약(3390행 이전은 `_IDENTIFIERS` 줄 수 보존 편집만, S4 known 불변) | 53 | `decisions-r1.json` `conditions` | MATCH | — | — |
| F46 | 기능 24 + 감사 1 = 25, B 1112 | 53 | `decisions-r1.json` `case_space` | MATCH | — | — |
| F47 | r2 재검토 CHANGES_REQUESTED S2 1/S3 9(범위 본문 CLOSED, AM0 봉인 불가) → r3 AM0 단독 파일 DRAFT_READY | 53 | `r2-review.md` 1행, `r3/report.md` 1행 | MATCH | — | — |
| F48 | am0.md 재확인 `[검토 대기]`, root 봉인 `[봉인 대기]` | 53 | fleet 364행 "G1U AM0 non-author recheck by root subagent next". `root-eval/`에는 eval.md와 r2-review.md만 있다 | MATCH(사실) | S3(형식만) | 형식이 기준 밖이다(§3) |
| F49 | 판정의 pA 구현·pB 검토가 r8c 배정 40205029로 교대 | 53 | `build/d06-onboarding/assign-r8c-pB-sent.jsonl`의 `sha256` 필드는 `40205029…`이고, text를 다시 계산해도 같다. `decisions-r1.json` `roles` | MATCH | — | — |
| F50 | "구현은 pB가 r2 손 literal 기준으로 진행", 토큰 `…_IMPL_IN_PROGRESS`, `[구현 결과 대기]` | 53 | `assign-r10-sent.jsonl`의 pB 항목(2026-12-22T18:42:26Z): "G1U 구현을 안전한 체크포인트에서 멈추세요". `impl/checkpoint.md`(03:49:43 KST) 제목은 "root r10 지시로 일시 중단"이고 "REVIEW_READY를 선언하지 않았다". orch `units.G09a-D28-G1U.impl` "paused by pB at a checkpoint for r8". `impl/report.md` 없음 | **STALE** | S3 | 토큰을 `…_IMPL_PAUSED`로 바꾸고 "pB 구현은 r10으로 `impl/checkpoint.md`에서 일시 중단, U2 recheck-r8 뒤 재개"를 적는다 |
| F51 | 제품 검토 `[검토 대기]`, 세 모듈 B는 root가 시작하는 HEAVY, `[공개 대기]`, 후속 C05 None·proposal-r2:51 재기준 | 53 | `decisions-r1.json` `roles`·`follow_up` | MATCH | — | — |

### 2.5 GS-P01(54줄)

| # | 사실 | 줄 | 원 기록 근거 | 분류 | 심각도 | 수정 제안 |
| --- | --- | --- | --- | --- | --- | --- |
| F52 | p9 계약 r1·r2 / root 하위 에이전트 독립 평가·root 판정 | 54 | `build/gs-p01-contract/report.md`, `root-eval/eval.md` 4행 | MATCH | — | — |
| F53 | "비작성자 계약 검토는 root 배정 예정", `[검토 대기]` | 54 | `assign-r10-sent.jsonl` pA 항목 GS-P01-CONTRACT-R2-REVIEW(2026-12-22T18:42:26Z). `r2-review-pa/report.md` `5e045f20…`(03:48:20 KST) 1행 "ACCEPTABLE … OPEN S0 0 · S1 0 · S2 0 · S3 2". orch `units.GS-P01.contract_r2_review` | **STALE** | S3 | "비작성자 계약 검토 pA R1 ACCEPTABLE S3 2(`r2-review-pa/report.md` 5e045f20)" |
| F54 | 3단위 파일: a privacy.py, b·c main.py, 새 시험 3개·사례 문서 3개 | 54 | `r2/contract.md` 51~54행 | MATCH | — | — |
| F55 | hash 7개: d416c94c·2cf88689·71b7e3ac·512c4d51·f26a4137·597cc36d·ece0b701 | 54 | 다시 계산, 7/7 일치 | MATCH | — | — |
| F56 | 계획 P01 항목. GD 18건 채택, GD-10·11·21·22(필수 29) 변경, F1~F8은 구현 전 수정 | 54 | `decisions-r1.json`, `r2/contract.md` 14·51~54행 | MATCH | — | — |
| F57 | r2: OBS-1을 OBS1-FIX로 분리. b에서 R1·R1c 20행·Q5 2행·Q6 2행과 M1·M2·M9 제외 | 54 | `r2/report.md` §2, `contract.md` 35·111~113행. 행에는 C-R3 제외가 빠져 있지만 오류는 아니다 | MATCH | — | — |
| F58 | "귀속은 root 확인" | 54 | `decisions-r2.json`(GS-P01-DECISIONS-R2, 2026-12-22T18:50:02Z) RV-01이 OBS1-FIX 매핑(M1→X7, M2→X4/X5, M9→X1/X2, Q5/Q6→OB-01/02/05)을 받아들였다 | **STALE** | S3 | "귀속은 R2 판정 RV-01로 확정" |
| F59 | 분모 a 276/b 120/c 69 = 465, 새 root 결정 요청 11, 순서 PRIV-QTIMER-S3 → OBS1-FIX → b → c → G-P16b → P10, a 독립 | 54 | `r2/report.md` §1·§3, `contract.md` 37·55~58·100행 | MATCH | — | — |
| F60 | 필수 변이 26(+권고 12) | 54 | r2 기준으로는 MATCH다. 그러나 `decisions-r2.json` GD-22a가 MG10·MG11을 필수로 올렸고, RV-01은 "GS-P01 26 + MG10 + MG11 = 28"이다 | **STALE**(후속 판정) | S3 | r2 수치는 두고 "R2 판정으로 필수 28"을 덧붙인다 |
| F61 | 새 결정 `[판정 대기]` | 54 | `decisions-r2.json`(03:50:02 KST)이 11건 중 GD-23(A), GD-22a(MG10·MG11만), GD-11a를 정했고 RV-01·RV-02도 더했다. 나머지 8건(GD-08a·09a·10a·15a·24·25·26·27)은 결정 기록이 없다 | **STALE**(부분) | S3 | "R2 판정: GD-23·GD-22a·GD-11a 결정, 나머지 8건 판정 대기" |
| F62 | 구현 미배정, 공개는 U2 뒤 `[공개 대기]` | 54 | `decisions-r2.json` `next`("GS-P01a implementation by pA after r3"), `decisions-r1.json` `scope` | MATCH | — | — |
| F63 | 상태 토큰 CONTRACT_R2_DRAFT_REVIEW_PENDING | 54 | F53·F61. `r3/` 작업이 진행 중이다(폴더 mtime 03:59 KST, `response.md` 있음) | **STALE** | S3 | 예: `CONTRACT_R2_ACCEPTABLE_R3_PENDING` |

### 2.6 대상 후보 밖의 STALE 문장(참고, 집계 제외)

- `r4b-d06/rows-sources.md` 27행: "로컬 `main`과 `origin/main`은 `fb6c500`이다. QTIMER는 main에 들어가지 않았다."
- `r4b-d06/report.md` 62행: "`git rev-parse main origin/main`(둘 다 `fb6c500`)"
- 두 문장 모두 작성 시점(03:42~03:44 KST)에는 참이었다. 지금은 main이 4d7b297이다. 근거 문서라면 시각을 붙이면 된다.
- r4가 쓴 행(이번 diff 밖)에도 같은 종류가 있다.
  - 48줄 "의존 단위는 main fb6c500으로 먼저 공개됨"은 QTIMER 공개로 낡았다.
  - 45·47·48·69줄의 `[R16 결과 대기]`: R16은 REVIEW_READY(`build/g04-f3-hold-u2-implementation/fix-r16/report.md` `a886ca0a`, 03:40:42 KST)다. 다만 gate CI 51139185635는 진행 중이다(fleet 360행). 결과를 어떻게 볼지는 r4 재확인에서 정한다.

## 3. 자리표시

기준 형태는 `[R16 결과 대기]`, `[r8 판정 대기]`, `[공개 대기]` 세 가지다. 집계는 r4b 후보 전체에서 inline code를 빼고, 링크가 아닌 대괄호 토큰을 센 것이다.

| 자리표시 | 수 | 줄 | 기준 | 현재 사실 |
| --- | ---: | --- | --- | --- |
| `[R16 결과 대기]` | 6 | 45, 45, 47, 48, 48, 69 | 안 | r4에서 이어받았고 개수도 같다. R16 REVIEW_READY a886ca0a가 있고 gate CI는 진행 중이다(§2.6) |
| `[r8 판정 대기]` | 5 | 46, 46, 47, 48, 69 | 안 | r4에서 이어받았다. r8은 진행 중이다(`recheck-r8-evidence/`만 있고 `recheck-r8.md`는 없음). 유효하다 |
| `[공개 대기]` | 5 | 50, 51, 52, 53, 54 | 안 | **50줄은 이미 사실이 나왔다**(main 4d7b297, F11). 51~54줄은 유효하다 |
| `[검토 대기]` | 5 | 51, 52, 53, 53, 54 | **밖** | 51: 유효(F25). 52: 유효하지만 검토자 pA가 확정됐다(F30). 53 두 개: 유효(F48·F51). **54줄은 이미 사실이 나왔다**(pA ACCEPTABLE S3 2, F53) |
| `[CI 결과 대기]` | 1 | 50 | **밖** | **이미 사실이 나왔다**(success3, F10) |
| `[HEAVY 결과 대기]` | 1 | 52 | **밖** | 유효하다(pA에 heavy slot을 줬고 결과는 아직 없음, F40) |
| `[봉인 대기]` | 1 | 53 | **밖** | 유효하다(F48) |
| `[구현 결과 대기]` | 1 | 53 | **밖** | 결과는 없지만 앞 문장의 "진행"이 낡았다. 구현은 일시 중단 상태다(F50) |
| `[판정 대기]` | 1 | 54 | **밖** | **일부 사실이 나왔다**(R2 판정 3건, F61) |

- 합계는 26개다. 기준 안 16개(r4에서 이어받은 11개와 새 `[공개 대기]` 5개), 기준 밖 10개(6종)다. 기준 밖은 모두 새 행 50~54줄에 있다. r4 행에는 기준 밖 자리표시가 0이다.
- 자리표시가 아닌 대괄호 10종(`[PRIVATE-LJ001~042]` 111줄, `[PRIVATE-SF001~039]` 119, `[PRIVATE-CI001~057]` 127, `[PRIVATE-RG001~043]` 136, `[GS04-L-003]` 150, `[model]` 155, `[1,0]` 246, `[False]` 563, `[G04-F3-PERF-finalize-900]` 573, `[G05-PERF-retry-10800]` 574)은 r4 본문이다. 줄만 +5 밀렸다.
- **기준이 서로 다르다(root 확인 필요).**
  - r9 배정 원문(`assign-r9-p9-sent.jsonl` raw `d49428dc…`, text sha `890ed144…`)은 "아직 없는 SHA·CI·판정은 '[공개 대기]', '[검토 대기]' **같은** 자리표시로 둡니다"라고 했다. `[검토 대기]`를 예로 직접 들었고 다른 형태도 허용하는 문구다.
  - r4b report §1 표와 rows-sources §4도 7종을 모두 드러내 적었다.
  - 따라서 기준 밖 형태는 작성자의 숨은 위반이 아니라 r9 문구와 "3형태만"이라는 root 기준 사이의 충돌이다. 기준을 넓힐지, 3형태로 바꿀지(예: 사실이 나온 것은 사실로 채우고, 나머지는 root가 정한 형태로)는 root가 정할 일이다.
- 형태와 관계없이 사실로 바꿔야 할 자리표시는 5개다. 50줄 `[CI 결과 대기]`·`[공개 대기]`, 54줄 `[검토 대기]`·`[판정 대기]`(부분), 53줄 `[구현 결과 대기]`(앞 문장 "진행"을 "일시 중단"으로 고침).

## 4. 확인하지 못한 것

- CI 51125763911 success3와 R16 gate CI 51139185635는 로컬 기록(fleet·orch)으로만 대조했다. 원격 조회는 금지라서 GitHub에서 직접 확인하지 않았다. main ff push도 로컬 `origin/main` ref로만 확인했다.
- 이전 판 hash 2개(RECEIPT-02 report `2894f7d2`, OBS-1 재현 report `0e8b8803`)는 이전 판 파일이 없어 다시 계산하지 못했다. 이 hash를 적은 기록(correction json, 검토 §0, 판정 input)만 확인했다. 0e8b8803 → 34b3802c 사이에 바뀐 내용 전체는 알 수 없다(F33).
- `make_r4b.py`는 다시 실행하지 않았다. 출력 bytes·hash와 diff로 대신 확인했다.
- QTIMER 공개 commit 4d7b297의 blob이 `build/priv-qtimer-s3/` 후보와 바이트 단위로 같은지는 이번 범위가 아니어서 비교하지 않았다(검토는 p8 공개 문서 R1에 있다).
- 행 문장 가운데 원 기록에 있는 요약 표현("GS-P01b에서 떼어 낸 우선 단위", "계획 P01" 등)은 문구가 대응하는지만 봤다. 계획 문서 원문까지 거슬러 가지는 않았다.
- 시각은 2026-12-22T19:02:44Z 기준이다. 그 뒤의 fleet 기록(365행 이후)은 반영하지 않았다.
