# G04-F3-HOLD-U2-DOCS-R4B — 추가 행의 원 기록 대조

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: root r9(`build/d06-onboarding/assign-r9-p9-sent.jsonl` raw `d49428dc…`, fleet 358행 2026-12-22T18:38:50Z)
- 기준 후보: r4 `build/g04-f3-hold-u2-docs/r4-d06/candidate/assignments.md`(378943 B, `620de366…`). r4 폴더는 읽기만 했다.
- 결과: `candidate/assignments.md`. r4 후보에서 `TEST-G16S-AUDIT-01` 행 바로 뒤에 5행을 넣고, 기존 `PRIV-QTIMER-S3` 행의 상태 칸 1개를 바꿨다. 생성기는 `work/make_r4b.py`, 증명은 `work/proof-r4b.json`이다.
- hash 표기: 앞 8자리, raw sha256이다. 모두 이 세션이 2026-12-23 KST 03:4x에 `sha256sum`으로 직접 계산했다.

## 1. 행별 근거

### 1.1 PRIV-QTIMER-S3-PUBLISH(새 행)와 PRIV-QTIMER-S3(상태 칸)

| 행의 주장 | 원 기록 |
| --- | --- |
| 작성 root, 진단·후보는 root 하위 에이전트(D07) | `build/priv-qtimer-s3/report.md` `5d4050f6`(첫 줄 REVIEW_READY, "작성자: rcy-claude04(root). 진단과 후보는 D07에 따라 root 하위 에이전트가 준비") |
| 원인 진단 | `diagnosis.md` `a1d0a758`(report가 같은 hash로 인용). 원인 요약은 report §2 끝 문단: 지연 삭제가 queued `finished`보다 먼저 처리된다 |
| BASE cf1e561에서 신규 8행 BASE 4 FAIL→후보 8 PASS, LF·CRLF 사본 모듈 PASS | report 첫 줄 |
| 검토 pB R1 ACCEPTABLE S3 2 | `review-pb-r1/report.md` `b7c85feb`(첫 줄 "ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 2"). "사례 문서 r3에 반영"은 fleet 352행("pB ACCEPTABLE S3 2 fixed in doc r3") |
| p8 사례 문서 R1 CHANGES_REQUESTED S3 11→R2 ACCEPTABLE | `docs-review-p8-r1.md` `97aec456`, `docs-review-p8-r2.md` `21847d6b`(각 첫 줄) |
| p8 공개 문서 R1 ACCEPTABLE OPEN0 | `publish/docs-review-p8-r1.md` `3671a916`(첫 줄 "ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0") |
| 공개 후보 4d7b297, parent fb6c500, tree 8fe22de2, 4파일, 브랜치, PUSHED_VERIFIED | `publish/publish-spec-result.json` `f90d758d`. 4파일 목록은 `git show --stat 4d7b297`(읽기)로 확인했다: docs/reviews/priv-qtimer-s3-review.md, docs/testing/priv-qtimer-s3-cases.md, src/recoryn/ui/main.py, tests/ui/test_desktop_ui.py |
| commit 메시지 | `publish/message.txt` `e6a3079b` |
| 후보 CI 51125763911 진행 중 | fleet 354행(17:56:45Z "QTIMER candidate CI 51125763911 running"), 355행(18:01:13Z "waiting CI 51125763911"). 결과는 기록에 없어 `[CI 결과 대기]`로 두었다 |
| GS-P01-OBS1-FIX의 BASE | `build/gs-p01-obs1/severity-decision.json` unit 항목("base = PRIV-QTIMER-S3 publish commit 4d7b297 … re-based on main after QTIMER is published") |
| 기존 행 상태 칸 | r4 후보 134행 `PRIV-QTIMER-S3`의 상태 `OPEN_S3_OBSERVATION`을 `FIX_PUBLISH_CANDIDATE`로 바꿨다. 관측 원문은 그대로 두고 그 뒤에 진단과 공개 후보를 덧붙였다. 이 갱신이 필요 없으면 `make_r4b.py`의 상태 칸 단계만 빼면 된다 |

로컬 `main`과 `origin/main`은 `fb6c500`이다(`git rev-parse`, 읽기). QTIMER는 main에 들어가지 않았다.

### 1.2 TEST-UI-RECEIPT-02(새 행)

| 행의 주장 | 원 기록 |
| --- | --- |
| 작성 pB, REVIEW_READY, 정확 2파일, 후보 hash | `build/test-ui-receipt-02/report.md` 첫 줄과 "후보(정확 2파일)" 표. 시험 `89aca20b…`, 문서 `5b5c0eec…` |
| 고친 내용(`Window.audit()`, `SEnv.audit()`과 같은 본문), 입력·ID·분모(Ua 144, Ub 48, 모듈 200 node)·oracle·제품 불변 | report "시험 변경 내용" 절 |
| 수명 6 s 기제: 원본 BASE·U2 각 5 FAIL → 수정 192 PASS, 호출 지점 변이 2/2 KILLED | report "실행 결과" 표 K1b·K2b·K3b·K4, V1b·V2b |
| 정상 모듈 200 PASS(BASE·U2 × LF·CRLF) | report 첫 줄 |
| U2는 R15 spec overlay | report 머리("R16이 BLOCKED라 R15 spec … overlay") |
| root 비작성자 검토 R1 ACCEPTABLE OPEN S3 1(RCP2-R-01) | `review-root-r1/report.md` `58053b48`(첫 줄, §4 표). 검토자는 root 하위 에이전트다(§0) |
| 정정 report 2894f7d2 → 7b020449 | `report-correction-r1.json`(before `2894f7d2…`, after `7b020449…`, 후보 2파일 불변). 현재 `report.md` raw는 `7b020449`이다 |
| 재확인·공개 | 기록이 없어 `[검토 대기]`, `[공개 대기]`로 두었다 |

### 1.3 GS-P01-OBS1-FIX(새 행)

| 행의 주장 | 원 기록 |
| --- | --- |
| S1 판정, 단위, 작성 p8, 검토 pB 또는 pA, BASE 4d7b297 | `build/gs-p01-obs1/severity-decision.json` `da070656`(OBS1-SEVERITY-R1, 2026-12-22T18:00:53Z) |
| 재현 10/10(주입 2행·실제 `.tmp-` 2행, BASE·fb6c500·QTIMER 후보), p8 제안 S2 | 판정 입력 `report.md 0e8b8803`과 verdict 문장. 현재 `report.md`의 raw는 `34b3802c`다(§2 차이 1) |
| 작성자 보고: 정확 3파일, 회귀 10행, 변이 8/8, 정적 PASS, 25 모듈 각 3287 PASS, HEAVY 요청 | `build/gs-p01-obs1-fix/report.md` `48f9a320`(첫 줄 REVIEW_READY, §1 후보 표, §3 게이트 표). 후보 main.py `a738307c…` |
| 녹음·저장 경로 불변 | 같은 report §2 원칙 ③ |

### 1.4 G09a-D28-G1U(새 행)

| 행의 주장 | 원 기록 |
| --- | --- |
| 초안 r1(p8) | `build/g09a-d28-g1u/report.md` `68101134`(DRAFT_READY, 결정 6건 요청) |
| 독립 평가 | `root-eval/eval.md` `2d97cf08`(AGREE 6 / DISAGREE 0 / factual issues 6, "root가 지정한 독립 평가 에이전트") |
| 판정 내용(Q1~Q6 채택, AM0 조건, T component, D18 좌표, 25행·B 1112, 7파일, HEAVY, 후속 C05·proposal-r2:51) | `decisions-r1.json` `84ab7bbf`(G09a-D28-DECISIONS-R1, 17:54:09Z) |
| 범위 r2 | `r2/scope.md` `e08938ee`, `r2/report.md` `9eb5dc52` |
| r2 재검토 CHANGES_REQUESTED S2 1/S3 9, 범위 본문 CLOSED, AM0 봉인 불가 | `root-eval/r2-review.md` `ece1b817`(첫 줄). 검토자는 root가 지정한 비작성자 에이전트다 |
| r3 AM0 단독 파일 DRAFT_READY | `r3/report.md` `244c9118`, `r3/am0.md` `57151167`(report가 같은 hash로 인용) |
| 구현 pB 진행, 7파일, r2 손 literal 기준, AM0 literal 변경 시 재정렬 | r8c 배정 `assign-r8c-pB-sent.jsonl` 메시지 sha `40205029`(fleet 356행), `impl/plan.md` `a267b506`. `impl/`에 report.md가 아직 없다 |
| 역할 교대 | 판정 `roles`는 "pA implementation, pB product review with 10 mutants"였고, r8c 배정은 pB 작성·pA 제품 검토(변이 10)다. 행에는 나중 기록(r8c)을 따르고 교대 사실을 적었다 |

### 1.5 GS-P01(새 행)

| 행의 주장 | 원 기록 |
| --- | --- |
| 초안 r1(p9) | `build/gs-p01-contract/report.md` `d416c94c`, `contract-draft.md` `2cf88689` |
| 평가 | `root-eval/eval.md` `71b7e3ac`(AGREE 18 / DISAGREE 4 / factual issues 8, root가 띄운 평가 하위 에이전트) |
| 판정(GD 18건 채택, GD-10·11·21·22 변경, F1~F8 구현 전 수정) | `decisions-r1.json` `512c4d51`(GS-P01-DECISIONS-R1, 15:58:05Z) |
| r2 내용(OBS-1 분리, 분모 465, 필수 26 + 권고 12, 결정 요청 11, 순서, 파일 이름) | `r2/report.md` `f26a4137`, `r2/contract.md` `597cc36d`, `r2/cases.md` `ece0b701` |
| 비작성자 계약 검토를 root가 따로 배정 | r9 배정 원문 |

## 2. root 배정 문구와 원 기록이 다른 곳(원 기록을 따름)

1. **GS-P01-OBS1-FIX 진행 상태가 다르다.**
   - 배정 문구는 "작성 p8 진행 중"이다.
   - `build/gs-p01-obs1-fix/report.md`(`48f9a320`, 2026-12-23 03:38:43 KST)의 첫 줄은 REVIEW_READY다.
   - 행은 REVIEW_READY_HEAVY_PENDING으로 적었다.
2. **OBS-1 재현 report의 hash가 판정 뒤 바뀌었다.**
   - 판정 입력은 `0e8b8803`이다.
   - 현재 `build/gs-p01-obs1/report.md`는 `34b3802c`다(03:38:43 KST에 수정). 117행에 root 운영 공지에 따른 사본 tree 삭제 문구가 들어가 있다.
   - 행은 판정 입력 hash를 쓰고 현재 hash를 함께 적었다.
   - 내 GS-P01 계약 r2도 `0e8b8803`을 인용한다. 판정 입력으로서는 맞지만 현재 파일과는 다르다.
3. **G1U 범위 판은 r2만이 아니다.**
   - 배정 문구는 "범위 r2"다.
   - r3(AM0 단독 파일, DRAFT_READY)가 이미 있다.
   - 행에는 r2와 r3를 모두 적었다.
4. **G1U 역할 배치가 판정과 배정에서 다르다.** 판정의 역할(pA 구현·pB 검토)이 r8c 배정으로 바뀌었다(§1.4).

나머지 배정 문구(QTIMER 공개 후보·검토 판, RECEIPT-02 상태·검토, GS-P01 판정·계약 판)는 원 기록과 일치한다.

## 3. 범위 밖 관찰(행에 넣지 않음)

- GS-P01 r1 계약과 평가는 재감사 `build/gs-p01-reaudit/report.md`를 `414ae1d9`로 인용한다. 현재 이 파일의 raw는 `294974ee`다. GS-P01 행에는 재감사 hash를 넣지 않았다.
- 배정표 첫 표(37행~)는 r4와 r4b 모두 열 불일치가 0이다. 그 뒤 다른 표의 열 수 차이는 BASE부터 있던 것이고, 이번 변경과 관계없다.

## 4. 자리표시

| 자리표시 | 새 행 수 | 뜻 |
| --- | ---: | --- |
| `[공개 대기]` | 5 | main 공개 SHA·같은 SHA CI |
| `[검토 대기]` | 5 | RECEIPT-02 정정 재확인, OBS1-FIX 비작성자 검토, G1U am0 재확인·제품 검토, GS-P01 계약 검토 |
| `[CI 결과 대기]` | 1 | QTIMER 후보 CI 51125763911 |
| `[HEAVY 결과 대기]` | 1 | OBS1-FIX `test_basis_a11y_ui` |
| `[봉인 대기]` | 1 | G1U AM0 root 봉인 |
| `[구현 결과 대기]` | 1 | G1U pB 구현 |
| `[판정 대기]` | 1 | GS-P01 새 결정 11건 |

r4의 `[R16 결과 대기]`·`[r8 판정 대기]`는 r4 후보 그대로다(개수 불변, `proof-r4b.json`).
