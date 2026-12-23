# GS-P01 경우의 수 r4 — 단위 a·b·c

상태: **초안 r4(DRAFT)**. [시험 경우의 수 설계](../../../docs/testing/case-space.md) 형식을 따른다. 행은 모두 **계획**이며 실행 집합 E=0이다. 각 단위 절은 그 단위의 `docs/testing/gs-p01{a,b,c}-*-cases.md`로 옮길 수 있게 나눴다(eval R7). 유일 case ID 열거와 분모 assert는 `work/case_ids_r4.py` → `work/case-ids-r4.json`이다. r4는 r3의 465개 ID를 모두 두고 `GSP01C-S1-STARTED-A2` 1개를 더했다(R3PB-01, 466개). 대조 결과는 report.md에 있다. 작성 rcy-claude-p9, 자기 최종 승인 0.

## 0. 합계

| 단위 | 가족별 분모 | 합계 |
| --- | --- | ---: |
| a GS-P01a | G2A 168, G2B 90, G2C 10, G2S 8 | **276** |
| b GS-P01b | T1 75, T2 21, L 13, C16P 8, C16W 3 | **120** |
| c GS-P01c | O1 35, LT 8, G05 12, S1 15 | **70** |
| 합계 | | **466** |

- **r1 대비**
  - r1 407행(a 238, b 133, c 36) → r2·r3 465행(+58) → r4 466행(+59)이다.
  - a(+38): E3 30, G2S 8.
  - b(−13): R1·R1c 20행, Q5 2행, Q6 2행을 빼고, R6-XO 1, Q4S 2, Q8 3, QG 2, Q1S 1, Q9 1, L13 1을 더했다.
  - c(+34): O1 +2(K1×F2), LT +8(새 가족), G05 +9(alert × 4결과로 다시 짜고 재시도 4 포함), S1 +15(새 가족. r4의 STARTED × A2 1 포함).
  - 이 세부 대조는 r2 `response.md` §3에 있다.
- **b에서 뺀 OBS-1 경로 행:** R1 15행, R1 다른 호출처 5행, Q5 2행, Q6 2행. 이 분모에 넣지 않는다. OBS1-FIX 대응은 R2 판정 RV-01 대응표(contract 단위 b b.0)를 따른다. r4에서 그 표를 OBS1-FIX r2 기준으로 다시 썼고, r2 기준으로 대응이 덮지 않는 부분은 R1c 다른 호출처 5곳 하나다.
- **대안:** G2A를 L=3 전수(길이가 정확히 3)로 하면 872행이고, 이때 단위 a 980, 전체 1170이다(r4 기준). 길이 2와 3을 모두 넣으면 168 + 872 = 1040행이고, 이때 단위 a 1148, 전체 1338이다.
- **독립 재계산.** r3 때 하위 에이전트가 작성자 스크립트 없이 문서 산식만으로 다시 셌고, 79항목이 모두 일치했다(`r3/recount.md`). 그 재계산은 r3 최종본보다 먼저 만든 판 기준이다. r3 최종본은 pB 재확인의 재계산(`r3-review-pb/recount-pb.md`, MATCH 74 / MISMATCH 0)이 다시 셌다. r4의 +1행은 report.md에서 대조한다.
- **단위 절을 `docs/testing` 문서로 옮길 때 함께 옮길 정의(재계산 A3):** 아래 정의는 이 cases.md 본문에 없고 다른 곳에만 있다. 이것 없이는 분모를 재현할 수 없다.
  - G2A 알파벳·제외 X1~X4: r1 `cases-draft.md` §3.1
  - T1의 예외 종류 X1~X7·D 집합: r1 §3.6
  - R6-XO의 D(=A), Q8의 3분할, G2S의 seed별 사건열: `work/case-ids-r4.json`·`work/case_ids_r4.py`
  - **case ID 형식(가족별 접두·꼬리)과 필수 변이의 정의·검출 행(R3PB-03):** 각 단위 절의 a.4·b.4·c.4에 넣었다. 단위 절을 옮길 때 x.4 절도 함께 옮긴다.

## 1. 공통 oracle 규약

- 기대 문구는 계약 표와 이 문서의 손 리터럴이다. `_render_scope`, `_REFUSALS`, `_DELETION_REASONS`, `capture_status`, `track_health_lines`, `Task.SAFE_CODES`를 import·호출해 기대를 만들지 않는다.
- 시간·frame은 정수 산술로 손계산한다. 소수 셋째 자리가 정확히 5인 값은 피한다.
- 관측 시점은 사건 직후(이벤트 루프 전)와 settle 뒤를 구분한다. tick은 `timer.stop()` 뒤 직접 `_tick()`으로 만들고, 실제 timer 행은 대표 1행만 둔다.
- slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
- 저장 진실은 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()`·`get_session`과 DB·journal·폴더 hash로 본다. 내부 호출 횟수 spy는 보조로만 쓴다.
- 경쟁 순서는 barrier·Event로 강제한다. 긴 sleep과 scheduler 우연은 쓰지 않는다.
- 삭제 이력 영수증 전제와 fixture 범위는 contract §2.1(RV-02)을 따른다. 요약하면 다음과 같다.
  - 창을 쓰는 b·c 행은 모두 행 동작 전에 READY를 단언한다.
  - 기본은 행마다 새 창 + 새 Library다.
  - 공유 창은 b의 D=N T1 주입 28행에서만 허용하며, 이때 행마다 공개된 `audit()` 구동을 쓴다.
  - 예외 행은 b의 Q1·Q2·Q3·Q7과 c의 LT-07·LT-08이다.
- 각 단위 모듈의 시간 예산은 60초 이하이고, 동시 시험 프로세스는 2개 이하다(eval R9, 메모리 규칙).

## 2. 변이 합계(실행 0)

| 단위 | 필수 | 권고 추가 후보(GD-22a) | 선택 |
| --- | --- | --- | --- |
| a | MG1, MG2, MG3, MG4, MG6, MG7 (6) | — | MG5, MG8, MG9(T·D nonce 교체 제거, C-G3b) |
| b | MC-1, MC-2, M3, M4, M5, M6, M7, M8, M10, M11, M15 (11) | M17~M24 (8) | M6b, MC-3, M12, M13, M14, M16 |
| c | R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8, **MG10, MG11** (11) | MO-12, MLT-1 (2) | MO-6, R05x, MLT-3(MO-9는 해당 없음, c.4) |
| 합계 | **28** | 10 | |
| OBS1-FIX 대응(별도 추적) | M1→X7, M2→X4·X5, M9→X1·X2 (3). OBS1-FIX r2 기준 보조 후보: M1에 X9~X11, M9에 X8(root 확인) | — | — |

- root 판정 GD-22의 필수 29는 r1 필수 24에 M4·M5·M6·M7·M9를 더한 것이다. OBS-1이 S1 별도 단위로 분리되면서 M1·M2·M9는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠졌다. root 판정 R2(RV-01)는 이 셋을 OBS1-FIX 변이 X7, X4·X5, X1·X2로 대응해 추적하기로 했다(대응표는 contract 단위 b b.0). 같은 판정(GD-22a)이 MG10·MG11을 필수로 올려 GS-P01 필수는 28이다. 29 + 2 = 28 + 3으로 맞는다.
- 변이는 소유 사본에서 한 번에 하나씩 적용한다. 정상·변이 명령, 소스 hash, 실패 node, case ID를 기록한다. 변이 묶음 실행은 무거운 실행이라 root 승인 1건씩만 한다.

## 단위 a — GS-P01a 동의 패널 status(G02B-01)

### a.3 경우의 수(목표 문서 `docs/testing/gs-p01a-consent-status-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| G2A 사건열 | kind{stt, summary} × fact 표{F1 SESSION(A) active만, F2 LIBRARY active만} × 시작{N0, A1} × L=2 사건열 21개(Σ={sA, sB, sN, P, T, R}, 제외 X1~X4) | **168 / 0** |
| G2B 오류 수명 | 오류{E1 CONSENT_REQUIRED(동기, N0), E2 SETTLEMENT_CONFIRMATION_REQUIRED(worker, A1), E3 VAULT_WRITE_FAILED(key 저장, A1)} × 순서{E·R·Cx·R, E·Cx·R} × 문맥 사건(stt 7 + summary 8) | **90 / 0** |
| G2C view 상태 | {lock 점유, unavailable, deleted+S, deleted+L, `.tmp-` journal} × kind 2 | **10 / 0** |
| G2S 고정 seed 상태열 | kind 2 × seed{101, 202, 303, 404}, 길이 8, 같은 제외 규칙, 시작과 fact 표는 seed로 고정 | **8 / 0** |
| 합계 | | **276 / 0** |

- **사건열 경계.** G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(eval GD-06 조건). 대안 L=3 전수(길이가 정확히 3)는 872행이고, 이를 G2A로 쓰면 단위 a는 980행, 전체는 1170행이다(r4 기준). 길이 2와 3을 모두 넣으면 1040행(단위 a 1148, 전체 1338)이다(`r3/recount.md`, `r3/factcheck-r2.md` P8·P9).
- **제외 X4와 현재 선택 재선택(재계산 A2).** X4(r1 `cases-draft.md:55`: 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX)는 문자 그대로 적용한다.
  - 그래서 첫 사건이 아닌 자리에서 현재 선택을 다시 고르는 전이가 남는다(N0의 `T.sN`, A1의 `T.sA` 등, G2A 8행·G2S seed 303의 2행).
  - 이 전이는 세대를 바꾸지 않는다(`privacy.py:1026-1039`, `changed`가 거짓이면 세대·캐시 불변, `_show_scope`만 다시 부름).
  - 추상 모델에서는 sel·pend·origin·err를 바꾸지 않고, status를 그 시점 캐시 사실로 다시 쓰는 전이로 둔다. T 뒤라면 캐시가 비어 있으므로(C-G4) CHECKING이다.
  - 현재 선택 재선택 전이만 제외하는 정의로 바꾸면 G2A는 160행, L=3 대안은 784행이 된다. P→origin까지 제외하면 152행·704행이다(pB 재계산). 문서 값은 168을 유지한다.
- **G2B 기대.**

| 문맥 사건 Cx | 기대 |
| --- | --- |
| 세대 변경(sA·sB·sN 변경) | 오류 지워짐 → CHECKING → 응답 뒤 FACT |
| T·D | 오류 지워짐, 응답 전 CHECKING. E·Cx·R 순서에서 T·D 뒤 도착하는 E2·E3 응답은 **버려진다(GD-23 A)**: 그 응답 뒤에도 status에 `SETTLEMENT_CONFIRMATION_REQUIRED`·`VAULT_WRITE_FAILED`가 없고 `_status_errors[kind]`가 비어 있으며, view 응답 뒤 새 문맥 FACT다. 해당 6행: E2·E3 × ECR × {stt-T, summary-T, summary-D} |
| 같은 선택 재선택, P→origin | 유지 |
| cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
| refresh | 기준선: `_action`이 지움(F1). 응답 뒤 FACT |

- **GD-23 A의 부수 결과(기록, 행 추가 없음).**
  - T·D 뒤에는 이전 문맥의 commit 결과 응답도 버려진다. 그래서 그 사이에 저장된 철회의 알림(`REVOCATION_PERSISTED` announce, `:1587-1603`)이 나오지 않는다. 저장된 사실은 다음 view 응답으로 보인다. 같은 일이 지금도 설정 변경(`_changed`)과 선택 세대 변경 때 일어나므로 새 위험은 아니다.
  - E3 key 저장은 provider·endpoint 단위라 T·D와 무관한 사실이다. A에서는 T·D 뒤 도착한 key 결과(`VAULT_WRITE_FAILED` 포함)가 status에 오르지 않는다. 이는 GD-03 조건(T·D 때 key 저장 오류도 지움)과 같은 방향이다. key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다 [미검증].
- **oracle.** r1 cases §3.1의 추상 모델(상태 sel·pend·origin·scope·fresh·err)과 손 단어표를 쓴다. `_render_scope`를 호출하거나 식을 복사하지 않는다. CHECKING은 "동의 정보 확인 중" 포함·"아직 완료되지 않았습니다" 미포함, ACTION_PENDING은 정확히 `:1732` 또는 `:1716` 문구다.
- **관측.** 사건 직후(이벤트 루프 전)와 settle 뒤를 관측한다. 응답 전 관측이 필요한 행은 `privacy_click`(클릭 전 settle)을 쓰지 않는다.
- **기존 시험 대응.** G02B-STATUS-00..19, G02-UI-FIX-20/21, G02B-CHECKING-00/01, G02B-GAP-00..39, `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T·GS05-G-9(r1 cases §5와 같음).
- **변이(필수 6):** MG1, MG2, MG3, MG4, MG6, MG7. 선택: MG5, MG8, **MG9(T·D 때 nonce 교체 제거 → G2B E2·E3 × ECR × T·D 6행이 검출)**. MG9는 C-G3b의 유일한 검출 변이지만 root 판정 GD-22a가 필수로 올린 것은 MG10·MG11뿐이므로 선택으로 둔다.
- **시험 파일.** 새 `tests/ui/test_gsp01a_consent_status_ui.py`에 `test_consent_scope_ui.py` helper를 import해 쓴다. 기존 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 하고, 실제 시간은 구현 때 잰다(eval R9). 동시 시험 프로세스는 2개 이하다.

### a.4 case ID 형식과 필수 변이 정의·검출 행(R3PB-03, r4)

아래 두 표는 하위 에이전트가 원 정의 문서에서 모은 것(`r4/research/mutant-defs.md` `2e428b72…`)이다. 내가 표본을 원 출처와 대조했고, "r4 고정"·"r4 주의" 표시는 내가 정한 것이다. 단위 절을 `docs/testing` 문서로 옮길 때 이 절도 함께 옮긴다. 행 번호(예: `:1546`)는 출처 문서의 인용이며 fb6c500 기준이다.

**case ID 형식.** 접두는 `GSP01{A,B,C}-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고·출처 |
| --- | --- | --- | ---: | --- | --- |
| G2A | `GSP01A-G2A-{kind}-{fact}-{start}-{e1}.{e2}` | kind {stt, summary}, fact {F1, F2}, start {N0, A1}, e1 {sA, sB, sN, P, T}, e2 {sA, sB, sN, P, T, R} | 168 | `GSP01A-G2A-stt-F1-N0-sA.sB`, `GSP01A-G2A-summary-F2-A1-T.R` | (kind, fact, start)마다 21개다. 알파벳 Σ와 제외 X1~X4는 `cases-draft.md:48-55`에 있다. X4는 문자 그대로 적용한다(`r3/cases.md:69-73`) |
| G2B | `GSP01A-G2B-{err}-{order}-{kind}-{cx}` | err {E1, E2, E3}, order {ERCR, ECR}, kind {stt, summary}. cx는 E1이면 {sA, sB, sN-same, P-origin, T, cfg, refresh}, E2·E3이면 {sB, sN, sA-same, P-origin, T, cfg, refresh}이고, summary는 D를 더한다 | 90 | `GSP01A-G2B-E1-ERCR-stt-sA`, `GSP01A-G2B-E3-ECR-summary-D` | 3 × 2 × (7 + 8) = 90 |
| G2C | `GSP01A-G2C-{view}-{kind}` | view {locked, unavailable, deletedS, deletedL, tmpjournal}, kind {stt, summary} | 10 | `GSP01A-G2C-locked-stt`, `GSP01A-G2C-tmpjournal-summary` | |
| G2S | `GSP01A-G2S-{kind}-{fact}-{start}-s{seed}-{e1}.….{e8}` | kind {stt, summary}, seed {101, 202, 303, 404}. fact와 start는 seed로 정해진다(seed < 300 → F1, 홀수 seed → N0). 사건열은 seed별로 고정이다 | 8 | 아래 목록 | 생성은 `random.Random(seed)`로 Σ에서 길이 8을 뽑고, G2A 제외 규칙을 통과할 때까지 다시 뽑는다(`case_ids_r3.py`). 같은 seed는 두 kind에서 같은 사건열이다 |

G2S 8개 전체 목록:

- `GSP01A-G2S-stt-F1-N0-s101-T.sB.T.sN.P.sA.R.T`
- `GSP01A-G2S-stt-F1-A1-s202-sB.P.R.T.R.T.sB.P`
- `GSP01A-G2S-stt-F2-N0-s303-sA.sB.R.sB.sA.T.T.sN`
- `GSP01A-G2S-stt-F2-A1-s404-T.sB.T.P.sA.T.sB.R`
- `GSP01A-G2S-summary-…`: 위 4개에서 kind만 `summary`로 바꾼 것

**필수 변이 정의·검출 행.**

| 변이 | 한 줄 정의(무엇을 어떻게 바꾸나) | 검출 행 원문 | r3 검출 ID(후보 행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MG1 | `select_session`에 새로 넣는 status 갱신(선택 세대 변경 시 CHECKING 쓰기)을 지운다. 그러면 status가 이전 문맥 사실로 남는다 | G2A(sX 직후) / Tier A의 sX 직후 | 첫 사건이 sX인 G2A `GSP01A-G2A-*-*-{N0,A1}-s{A,B,N}.*` 80행. X4 때문에 첫 sX는 늘 선택 변경이다. 대표 `GSP01A-G2A-stt-F1-A1-sB.R` | C-G1(`r3/contract.md:148`) | `cases-draft.md:233`, `research/g02b.md:323` |
| MG2 | `selection_pending`에 새로 넣는 status 갱신(PENDING 정확 문구 쓰기)을 지운다 | G2A(P 직후) | P를 포함한 G2A 64행. 대표 `GSP01A-G2A-stt-F1-A1-P.R` | C-G2(`r3/contract.md:149`) | `cases-draft.md:234`, `research/g02b.md:324` |
| MG3 | 선택 세대가 바뀔 때 `_status_errors[kind]`를 지우는 문장을 지운다 | G2B / Tier B의 sA·sB·sN(변경) | `GSP01A-G2B-*-*-*-{sA,sB,sN}` 24행(E1: sA·sB, E2·E3: sB·sN). 대표 `GSP01A-G2B-E1-ERCR-stt-sA`. **r4 주의:** E2·E3의 ECR 순서 8행(`GSP01A-G2B-{E2,E3}-ECR-*-{sB,sN}`)은 세대 변경 뒤 도착한 worker 응답이 `:1546-1550`에서 버려져 오류가 처음부터 서지 않으므로 판별하지 못할 수 있다 [추론]. 판별 행은 E1의 두 순서와 E2·E3의 ERCR 순서다 | C-G3(`r3/contract.md:150`) | `cases-draft.md:235`, `research/g02b.md:325` |
| MG4 | 범위·데이터 종류 콤보(T·D) 변경 때 하는 캐시 view 무효화(`_views.pop`)를 지운다 | G2A(T 직후 " / 만료 ") | T를 포함한 G2A 72행. 대표는 fresh ACTIVE에서 T가 오는 `GSP01A-G2A-stt-F1-A1-T.R`(T 직후 scope_info에 " / 만료 " 없음, status CHECKING) | C-G4(`r3/contract.md:152`) | `cases-draft.md:236`, `research/g02b.md:326` |
| MG6 | 새 status 쓰기(선택·pending·T 경로)가 오류 우선을 무시한다. `_status_errors`가 있어도 사실·범주 문구를 쓴다 | G2B 같은 문맥 행 + 기존 GS05 | `GSP01A-G2B-*-*-*-{sN-same,sA-same,P-origin}` 24행(기대는 "유지"). 대표 `GSP01A-G2B-E2-ERCR-stt-sA-same`. 회귀: `test_privacy_ui.py:237-239`, GS05-S/U/V/T | C-G3·C-G6(`r3/contract.md:150`·`:154`) | `cases-draft.md:237`, `research/g02b.md:328` |
| MG7 | T 처리에서 `_changed`를 호출한다. 그러면 `invalidate_kind`에 이어 다음 `read_view`의 `revoke_pending`이 grant를 철회한다 | G2A/G2B의 "T 뒤 grant 유지" | T를 포함한 G2A 72행 + G2B Cx=T 12행. 대표 `GSP01A-G2A-stt-F2-A1-T.R`(LIBRARY active가 응답 뒤에도 ACTIVE여야 함) | C-G5(`r3/contract.md:153`) | `cases-draft.md:238`, `research/g02b.md:329` |

선택: MG5(동일 재선택 P→origin에서도 오류를 지움, `research/g02b.md:327`), MG8, MG9(T·D nonce 교체 제거 → `GSP01A-G2B-{E2,E3}-ECR-{stt-T,summary-T,summary-D}` 6행, GD-22b 판정 대기).

## 단위 b — GS-P01b 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

### b.3 경우의 수(목표 문서 `docs/testing/gs-p01b-safe-reads-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| T1 단일 읽기 실패(주입) | R2 15 + R3 6 + R4 4 + R5 6 + R6 8 + **R6-XO 1** + R7 18 + R8 3 + R9 8 + R10 6. R1·R1c 20행은 b에서 뺌(b.0) | **75 / 0** |
| T2 상태열(실제 손상 이력) | Q1 3, Q2 3, Q3 2, Q4(비동기 B→C, FIFO) 2, **Q4S(동기 C=DIRECTORY_ONLY × 늦은 B 성공·실패) 2**, Q7 2, **Q8 명시 상세 경쟁 3**, **QG 닫기·파괴 guard 2**, **Q1S 같은 선택 실패 1**, **Q9 선택 읽기 대기 중 정지 1**. Q5·Q6은 b에서 뺌(b.0) | **21 / 0** |
| L 수락 시간 | L01~L12(r1) + **L13 새 녹음에 이전 캐시 미승계** | **13 / 0** |
| C16P | control_mode=PAUSED × (storage_failed, ack_pending, failure) ∈ {F, T}³ | **8 / 0** |
| C16W | 일시정지 완료 직후 / 다음 tick 뒤 / 재개 뒤 사라짐 | **3 / 0** |
| 합계 | | **120 / 0** |

- **L 기대(손 리터럴, 48 kHz, 정수 산술 frames×100/rate).**
  - L06(busy tick): `수락된 오디오 (저장 확정과 별개): mic 0.05초`. HEAD는 0.02다.
  - L11(chunks 실패 중 480 추가 수락): `… mic 0.06초`. HEAD는 0.05에서 멈춘다.
  - L12(녹음 세션 삭제 뒤): `수락된 오디오: 없음`
  - L13(stop 뒤 새 녹음, chunks 실패 주입, 480 수락): `… mic 0.01초`. key 비교를 없앤 변이(M17, 마지막 캐시를 key와 무관하게 씀)는 0.03+0.01로 0.04다. session_id만 뺀 변이는 epoch id가 새 uuid4라 동치다(제외).
  - 나머지 행은 r1 cases §3.8과 같다.
  - 소수 셋째 자리가 정확히 5인 값은 피한다.
- **Q4·Q4S 기대.**
  - Q4: A → B(보류) → C(비동기) → B 해제 뒤 C 결과 전에 관측한다. details는 C의 대기 문구이고 B 내용·B 실패 문구가 없다. 최종은 C다. 선택 읽기 task 사이의 실행 순서 기록 = 제출 순서다. 감사·inventory·pending task가 그 사이에 끼는 것은 정상 동작이라 기록에서 뺀다(contract §2.1 6항).
  - Q4S(eval F7): A → B(보류) → C(`DIRECTORY_ONLY` 동기 표시) → B 해제·적용(B 성공·B 실패 각 1행). details는 C의 DIRECTORY_ONLY 문구 그대로이고 패널은 비활성 그대로다. B 결과 적용은 0이다.
- **QG·Q1S·Q9 기대.**
  - QG(closing-requested, destroyed): 선택 읽기 보류 중 닫기 요청 또는 창 파괴 뒤 결과 도착. 결과 적용 0, excepthook 0, stderr의 "Internal C++ object already deleted" 0(M20).
  - Q1S: A 정상 표시 → **A의 세션 데이터 손상**(이력은 READY로 둬 목록 조회가 성공하게 함. 예: A의 chunk descriptor 손상. 실제 실패 형은 구현 때 확인. inventory가 A에 `inspection_error`를 붙이는 손상이면 동기 분기 `:758-763`로 가서 기대가 달라지므로, 그런 손상은 쓰지 않는다) → 새로고침(선택 불변). 대기 문구 없이 details가 안전 문구와 정확히 일치하고 "녹음 상태:"가 없다. 같은 선택 경로의 M3를 죽인다.
    - r2는 손상 방식을 정하지 않았다. 이력 `.tmp-` 손상으로 만들면 새로고침의 `list_sessions`가 실패해 목록이 비고 선택이 사라진다(fb6c500 `main.py:701-705`·`:731-734`). 그러면 `_session_selected`가 None에서 return하므로(`:756-757`) details가 바뀌지 않아 이 기대가 성립하지 않는다(RV-02 조사, 원문 확인). 그래서 세션 데이터 손상으로 정했다.
  - Q9: 녹음 중 D=A 선택 읽기를 보류한 채 정지를 클릭한다. 정지가 dispatch·완료되고 busy는 False다. 선택 읽기가 제어 pool을 막지 않는다(M23).
- **Q8 기대.**
  - 건강 상세 경쟁: 최종 details는 건강 결과 문구이고 "녹음 상태:"가 없다.
  - 복구·확정 경쟁: 최종 details는 복구·확정 결과 문구이고 v0 결과는 버린다.
- **제외와 사유.**
  - 비동기 결과 C → 비동기 결과 B: `_inventory_pool` max 1, 진행 1개 합치기, 같은 priority FIFO와 queued 전달 때문에 생기지 않는다. Qt FIFO는 구현 근거라 추론이며, Q4의 선택 읽기 사이 실행 순서 단언으로 근거를 남긴다.
  - `inspection_error` × Q4S: DIRECTORY_ONLY와 같은 동기 분기다.
  - X8 `Library is closed`: 닫기 뒤에만 생긴다(QG·QTIMER 경계).
  - R3·R4·R5 × D≠N: 녹음 상태와 독립이다.
  - L14(busy 중 재개 epoch 변경): GD-15a가 정해지면 추가한다.
  - key에서 session_id만 뺀 변이: epoch id가 시작·재개마다 새 uuid4(`recording.py:264`)라 key가 여전히 갈려 동치다.
  - G01BR-16(b): `test_recovery_ui.py:432`에 대응한다(GD-20).
- **이력 영수증 전제(RV-02, contract §2.1).** 창을 쓰는 112행은 모두 행 동작 전에 READY를 단언한다.
  - 기본은 행마다 새 창 + 새 Library다. 공유 창은 D=N T1 주입 28행(R2-N·R3·R4·R5·R6-N·R8)에서만 허용하고, 행마다 공개된 `audit()` 구동을 쓴다.
  - 예외 행은 Q1·Q2·Q3·Q7(10행)이다. 손상 전에는 READY를 단언한다.
  - 순서 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사와 settle을 끝내고 `_history_needs_refresh is False`를 단언한다. 순서 기록은 선택 읽기 task만 한다.
  - C16P 8행은 창이 없다.
- **OBS1-FIX r2 위 D=E 행 주의(R3PB-02의 부수, [추론], `r4/research/obs1-r2-map.md` §5).** OBS1-FIX r2는 메모리 ENDED에서도 GUI thread가 `get_session`을 1회 읽는다(r2 후보 `main.py:505-517`). 그리고 `_session_selected`는 선택 읽기보다 먼저 `_update_controls`를 부른다. 그래서 GS-P01b를 OBS1-FIX 공개 tree에서 다시 고정할 때 다음을 지킨다.
  1. **주입 한정:** T1 R2 주입은 worker 선택 읽기 호출 지점(또는 `_inventory_pool` thread)으로 한정한다. GUI thread의 `_recording_live` 읽기(G1)는 주입 대상에서 뺀다. 1회성 주입은 대상 호출 지점의 호출만 센다.
  2. **보조 확인:** contract §2.1 5항의 "주입 지점이 1회 이상 호출"은 주입 대상 호출 지점의 호출 수로 잰다.
  3. **E 컨트롤 기대 명시**
     - T1 D=E 주입 행: IDLE
     - Q1-E·Q2-E: LIVE_OR_UNKNOWN(OBS1-FIX r2 규칙, `gs-p01-obs1-fix/r2/case-space.md` 35행)
     - Q3-E: IDLE
  4. **C-R1 측정 정의:** "직접"은 바로 위 호출자 frame이 선택 slot이나 선택 worker 함수인 경우로 정의한다. `_recording_live` frame은 셈에서 뺀다.
  5. **Q9 barrier 위치:** 선택 worker 함수 안에 둔다. `Library.get_session` 전체에 두지 않는다.
- **oracle.**
  - slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
  - 문구는 손 리터럴로 단언한다. 실패 안전 문구는 정확 일치여야 대기 문구와 구별된다(M3).
  - 저장 진실은 hash와 시험이 직접 부른 조회로 본다.
  - 미터 기대는 fixture PCM 손계산값이다.
  - C-R1 호출 0은 Library spy의 thread·호출자 frame으로 잰다.
- **기존 시험과의 충돌(GD-27).** `tests/ui/test_track_health_ui.py:292-300`은 선택 직후 details를 캡처한다. 그래서 details를 비동기로 바꾸면 그 시험에 대기 조건이 필요하다. GS-P01b가 이 기존 파일에 최소 대기를 넣어도 되는지 root가 정한다.
- **변이(필수 11).** MC-1, MC-2, M3(실패 안전 문구 정확 일치 위치), M4(AP-1: 동기 load 실패 분기 초기화), M5(r4: C-R6 단일 상수에서 `sqlite3.Error` 제거 1 span, 검출은 R4·R6·R7·R8·R9의 X7 9행(b.4). worker 안에서는 동치), M6, M7, M8, M10, M11, M15다.
  - 권고 추가 필수 후보(GD-22a) 8개
    - M17: 캐시 key 비교 제거(마지막 캐시 previous를 key와 무관하게 사용) → L13(0.04)
    - M18: 녹음 소멸 때 초기화 생략 → L12
    - M19: busy·실패 때 previous=0 → L06·L11
    - M20: 닫기·파괴 guard 제거 → QG
    - M21: 명시 상세 우선 제거 → Q8
    - M22: 세대를 선택 변경 때만 증가 → Q8 복구·확정
    - M23: 선택 읽기를 제어 pool에 제출 → Q9
    - M24: 대기 문구 생략 → Q1·Q4 즉시 관측
  - 선택: M6b(ai_bridge.tick 순서 되돌림. R6-XO가 있으므로 의미 있음). r1의 선택 변이 MC-3(`pause_resume.done`에서 `_show_capture_status()` 제거 → C16W 완료 직후 행), M12(chunk rate 대신 첫 트랙 rate → L4 계열), M13(`:.2f`→`:.1f` → L 행), M14("(저장 확정과 별개)" 삭제 → L 행), M16(`_alert`를 `warning.setText`로 → 저장 alert 추적 상실)도 선택으로 유지한다. 정의는 r1 `research/warning.md:370`·`research/readmodel.md:327-331`이다. r2에서 사유 기록 없이 빠졌던 것을 되살렸다(재계산 A5).
- **시험 파일.** 새 `tests/ui/test_gsp01b_safe_reads_ui.py`에 둔다. 44.1 kHz 행을 위한 source는 새 모듈 안에 지역으로 둔다(eval R8). C16P는 같은 파일의 순수 함수 행이다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 OBS1-FIX 공개 tree에서 다시 고정한다.

### b.4 case ID 형식과 필수 변이 정의·검출 행(R3PB-03, r4)

아래 두 표는 하위 에이전트가 원 정의 문서에서 모은 것(`r4/research/mutant-defs.md` `2e428b72…`)이다. 내가 표본을 원 출처와 대조했고, "r4 고정"·"r4 주의" 표시는 내가 정한 것이다. 단위 절을 `docs/testing` 문서로 옮길 때 이 절도 함께 옮긴다. 행 번호(예: `:1546`)는 출처 문서의 인용이며 fb6c500 기준이다.

**case ID 형식.** 접두는 `GSP01{A,B,C}-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고 |
| --- | --- | --- | ---: | --- | --- |
| T1 | ① `GSP01B-T1-{read}-{exc}-{rec}` ② `GSP01B-T1-R10-{exc}-{cb}` ③ `GSP01B-T1-R6-XO-A` | ① read별 (exc, rec)는 R2 {X1,X2,X3,X6,X7}×{N,A,E}, R3 {X1,X2,X3,X4,X6,X7}×{N}, R4 {X1,X2,X5,X7}×{N}, R5 {X1,X2,X3,X4,X6,X7}×{N}, R6 {X1,X2,X5,X7}×{N,A}, R7 {X1,X2,X3,X4,X6,X7}×{A,P,E}, R8 {X1,X6,X7}×{N}, R9 {X1,X2,X6,X7}×{A,P}. ② exc {X1,X2,X3}, cb {recover, finalize} | 68 + 6 + 1 = 75 | `GSP01B-T1-R2-X1-N`, `GSP01B-T1-R10-X3-finalize` | X1~X7과 D 집합의 정의는 `cases-draft.md:139`에 있다. R1·R1c는 없다(OBS1-FIX) |
| T2 | `GSP01B-{row}-{tail}`. **ID에 `T2` 토큰이 없다** | row {Q1, Q2, Q3, Q4, Q4S, Q7, Q8, QG, Q1S, Q9}. 꼬리는 아래 목록과 같다 | 21 | `GSP01B-Q1-N`, `GSP01B-Q9-stop-while-selection-read-pending` | Q5·Q6은 없다(OBS1-FIX) |
| L | `GSP01B-L{nn}` | nn 01~13(두 자리) | 13 | `GSP01B-L01`, `GSP01B-L13` | |
| C16P | `GSP01B-C16P-sf{0,1}-ack{0,1}-fail{0,1}` | sf = storage_failed, ack = ack_pending, fail = failure | 8 | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16P-sf1-ack1-fail1` | |
| C16W | `GSP01B-C16W-{when}` | when {after-pause, next-tick, after-resume} | 3 | `GSP01B-C16W-after-pause`, `GSP01B-C16W-after-resume` | |

T2 21개 전체 목록(꼬리 형식):

- `GSP01B-Q1-{N,A,E}`, `GSP01B-Q2-{N,A,E}`, `GSP01B-Q3-{N,E}`
- `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`
- `GSP01B-Q7-{inventory,pending}`
- `GSP01B-Q8-{track-health-detail,review-details-recover,review-details-finalize}`
- `GSP01B-QG-{closing-requested,destroyed}`
- `GSP01B-Q1S-same-selection-failure`, `GSP01B-Q9-stop-while-selection-read-pending`

**필수 변이 정의·검출 행.**

행 번호는 fb6c500 기준이다. QTIMER `4d7b297` 공개 뒤 이동은 `r3/contract.md:21-30`에 있다.

| 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MC-1 | `status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P·C16W / r2 "C16P-S0A0F0, C16W-PAUSED·TICK" | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16W-after-pause`, `GSP01B-C16W-next-tick`(3) | C-16c(`r3/contract.md:228`) | `cases-draft.md:248`, `research/warning.md:368`, `r2/research/unit-b.md:444` |
| MC-2 | **(r4 고정)** `status.py`의 PAUSED 분기를 함수의 첫 분기(`storage_failed` 검사 앞)로 올린다. "STOPPING 뒤로 옮기기" 변형은 control_mode=PAUSED에서 STOPPING 분기가 맞지 않아 동치이므로 쓰지 않는다(fb6c500 `status.py:30-40` 분기 순서) | C16P 우선순위 8행 / r2 "PAUSED+플래그 행" | `GSP01B-C16P-*`(8). 플래그가 하나 이상 참인 7행이 판별한다 | C-16c | `cases-draft.md:249`, `research/warning.md:369`, `r2/research/unit-b.md:445` |
| M3 | **(r3 정의)** 비동기 선택 읽기의 **실패 적용** 분기에서 details에 안전 문구 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`를 쓰는 setPlainText를 지운다. 그러면 대기 문구나 이전 상세가 남는다. 안전 문구 **정확 일치** 단언이 있어야 대기 문구와 구별된다 | RO2T1 R2·Q1(r1). r2: T1-R2·R3·R5, Q1, Q1S | `GSP01B-T1-R{2,3,5}-*`(27), `GSP01B-Q1-{N,A,E}`(3), `GSP01B-Q1S-same-selection-failure`(1) = 31. 대표 `GSP01B-Q1S-same-selection-failure`(같은 선택에서는 이전 `녹음 상태:`가 남음) | C-R2(`r3/contract.md:220`) | `r3/cases.md:145`·`:140`·`:119`, `r2/research/unit-b.md:448`, `cases-draft.md:252`, `research/readmodel.md:318` |
| M4 | **(r3 정의, AP-1)** 선택 slot의 동기 `ai_bridge.selection`→`content.load` 호출 지점 guard의 **실패 분기**에서 AI 패널 초기화를 지운다. 초기화는 비활성, `panel.session_id=None`, 전사 표·요약·versions 비움이다. AP-2를 채택하면 이 위치의 변이는 동치이므로 위치를 "선택 변경 직후 초기화"로 옮긴다 | Q1, O-c(r1). r2 AP-1: R4·Q1 | `GSP01B-T1-R4-{X1,X2,X5,X7}-N`(4), `GSP01B-Q1-{N,A,E}`(3) = 7 | C-R2, GD-24 AP-1(`r3/contract.md:220`·`:284`) | `r3/cases.md:145`, `r2/research/unit-b.md:449`, `research/readmodel.md:319` |
| M5 | **(r4 고정, 1 span)** C-R6의 안전 실패 집합 모듈 상수에서 `sqlite3.Error`를 뺀다. 이 상수는 동기 guard 지점이 모두 같이 쓴다(r4 C-R6 보강): R4 호출 지점 guard, R6 `ai_bridge.tick` 격리, R7 `_tick` chunks, R8 `_render_sessions` `list_sessions`(C-R9), R9 `pause_resume` get_session. worker 안에서는 `Task.run`이 모든 Exception을 잡아 동치이므로 제외한다 | T1 X7 행(r1). r2: R1-X7, R7-X7, R8-X7, R9-X7. R1은 OBS1-FIX로 이관 | `GSP01B-T1-R7-X7-{A,P,E}`, `GSP01B-T1-R8-X7-N`, `GSP01B-T1-R9-X7-{A,P}` 6 + 같은 상수를 쓰는 `GSP01B-T1-R4-X7-N`, `GSP01B-T1-R6-X7-{N,A}` 3 = 9 | C-R6·C-R9(`r3/contract.md:223`·`:226`) | `r3/cases.md:145`, `r2/research/unit-b.md:450`, `research/readmodel.md:320` |
| M6 | `_tick`의 `ai_bridge.tick()` 호출을 감싼 격리(안전 집합 except)를 지운다. 예외가 slot 밖으로 나가 excepthook으로 검출된다 | R6, O-f | `GSP01B-T1-R6-{X1,X2,X5,X7}-{N,A}`(8). `GSP01B-T1-R6-XO-A`는 안전 집합 밖 예외라 이 변이와 무관하다 [추론] | C-R4(`r3/contract.md:221`) | `research/readmodel.md:321`, `r2/research/unit-b.md:451` |
| M7 | `_tick`의 `chunks`(fb6c500 `:1436`)가 실패하면 tick의 나머지(captured·미터·삭제 대기)를 return으로 건너뛴다 | R7, O-f. r2: + L11 | `GSP01B-T1-R7-*`(18), `GSP01B-L11`(1) = 19 | C-R4 | `research/readmodel.md:322`, `r2/research/unit-b.md:452` |
| M8 | 비동기 선택 읽기 결과를 적용할 때 세대(또는 선택) 비교를 지운다 | Q4(r1). r2: Q4(중간 관측), Q4S(최종 상태), E-RECOVER·E-FINALIZE | `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`, `GSP01B-Q8-review-details-{recover,finalize}` = 6 | C-R1(`r3/contract.md:215`) | `cases-draft.md:253`, `research/readmodel.md:323`, `r2/research/unit-b.md:453` |
| M10 | 읽기 실패를 빈 chunks·정상 상세로 바꿔 처리한다(worker가 실패 대신 ok DTO를 돌려주는 허용 처리) | RO2T1 R2/R3, O-g(r1). r2: T1-R2·R3·R5, O-b, O-g | `GSP01B-T1-R{2,3,5}-*`(27). O-b(정상 상세 `녹음 상태:` 없음)와 O-g(DB·journal·폴더 hash 불변)로 판정 | C-R2·C-R7(`r3/contract.md:220`·`:224`) | `cases-draft.md:254`, `research/readmodel.md:325`, `r2/research/unit-b.md:455` |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05(r1). r2: L05(0.02 대 0.05), L06, L11 | `GSP01B-L05`, `GSP01B-L06`, `GSP01B-L11` = 3 | C-L(`r3/contract.md:227`) | `cases-draft.md:255`, `research/readmodel.md:326`, `r2/research/unit-b.md:456` |
| M15 | fb6c500 `:1430`(QT `:1433`)의 저장 실패 indicator 문구를 다른 리터럴로 바꾼다(**r4 고정: 문구 교체**. 순서 교환 변형은 쓰지 않는다) | L08·L09 | `GSP01B-L08`, `GSP01B-L09` = 2. 기대 문구는 `cases-draft.md:182-183` | G01BR-12 | `cases-draft.md:256`, `research/readmodel.md:330`, `r2/research/unit-b.md:457` |

참고로 OBS1-FIX 대응 3은 GS-P01 필수 28(a 6·b 11·c 11)에 넣지 않는다. M1(`_update_controls` 읽기 guard 제거) → X7, M2(조회 실패 때 정지까지 비활성) → X4·X5, M9(operation 시작 예외 때 busy 복구 누락) → X1·X2다. 근거는 `r3/contract.md:181-183`과 `decisions-r2.json` RV-01이다. 내용은 OBS1-FIX r2에서 바뀌었다(R3PB-02).

- **C-R6 보강(r4, M5 단일 span의 전제):** 안전 실패 집합(KeyError, ValueError 계열, OSError, `sqlite3.Error`)은 모듈 상수 하나로 두고, 위의 동기 guard 지점이 모두 그 상수를 쓴다. 지점마다 except 목록을 따로 쓰면 M5가 여러 span이 되어 "단일 span" 규칙을 지킬 수 없다.

## 단위 c — GS-P01c 경고 slot과 결과 영역(R2-O1, G05R-07)

### c.3 경우의 수(목표 문서 `docs/testing/gs-p01c-warning-slot-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| O1 공통 실패 | K4×A4×F4 16 + K1×A4×{F1, F3, F4} 12 + **K1×{A0, A1}×F2 2(eval F5)** + K3×{A0, A1, A2}×F2 3 + K2×{A0, A1}×F2 2 | **35 / 0** |
| LT 수명 | LT-01 실패→다음 operation 진행 중, 02 실패→결과 없는 성공, 03 실패→결과 있는 성공, 04 실패→실패, 05 결과가 재주장 alert·tick 3회 뒤 유지, 06 동기 거부가 교체, 07 절전 연쇄(수명 안 판별 행), 08 범위 밖 경로가 결과 영역 불변 | **8 / 0** |
| G05 삭제 결과 | alert{A0, A1} × {완료, 대기·행 있음, 대기·행 없음, NOT_FOUND} 8 + 재시도 alert{A0, A1} × {완료, 실패} 4(GD-10a) | **12 / 0** |
| S1 작업 결과 | 경로{DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED} × alert{A0, A1} 14 + **STARTED × A2 1(R3PB-01)** | **15 / 0** |
| 합계 | | **70 / 0** |

- **동치류.**
  - A는 A0 없음, A1 표시 중·일회성(fixture), A2 표시 중·tick 재주장(실제 `DesktopRecorder` health), A3 stale이다.
  - F는 F1 임의 예외(canary), F2 SAFE code(`RecordingError("CAPTURE_ACK_PENDING")`), F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`, F4 `StateConflict("DELETE_HISTORY_CONFLICT")`다.
  - K는 K1 삭제, K2 종료, K3 캡처 제어, K4 기타다.
- **S1 STARTED 기대(GD-11a (b), I2 예외).** STARTED×A0과 STARTED×A1 모두 완료 직후 결과 영역과 warning이 정확히 `AI 실패는 원본 저장을 중단시키지 않습니다.`다. A1에서도 alert를 지키지 않는다. 이 행은 I2 예외를 고정하는 유일한 행이며, 다른 S1 경로의 A1 행(warning = alert)과 기대가 반대다. A1에서 `_alert_text`는 그대로 남지만 warning 문구가 달라져 `:1189` 조건이 거짓이 되므로, 이후 `_announce` 결과는 warning에도 쓰인다. 다음 `_tick()`에서 새 health 관측이 있으면 `_alert`가 다시 쓴다(C-O9).
  - **STARTED × A2(R3PB-01).** 이 행이 GD-11a의 근거 자체를 고정한다.
    - 입력: 이전 녹음의 실제 `DesktopRecorder` health가 tick마다 장치 alert를 다시 쓰는 상태(A2)에서 새 녹음을 시작한다.
    - 기대: 완료 직후와 `timer.stop()` 뒤 직접 부른 다음 `_tick()` 뒤 모두, 결과 영역과 warning이 정확히 시작 문구다. 이전 alert는 다시 쓰이지 않는다(0회).
    - 근거: 시작이 `_health`를 비워(`desktop.py:124-126`) 이전 녹음의 tick 재주장이 끝난다.
    - 이 행이 없으면 A0·A1(일회성 fixture alert)만으로는 "시작 성공은 alert 원천이 끝나는 시점"이 관측되지 않는다.
- **제외와 사유.**
  - S1·G05 × {A2, A3}(STARTED 제외): 결과 쓰기를 단일 helper로 강제하므로 O1 K4×{A2, A3}이 같은 함수를 덮는다. 구현이 경로별 인라인이면 이 제외는 무효다.
  - **STARTED는 이 제외에 들지 않는다(R3PB-01).** GD-11a (b)에 따라 helper를 거치지 않고 결과 영역과 warning에 직접 쓰기 때문이다.
    - STARTED × A2는 위의 1행으로 둔다.
    - STARTED × A3(stale alert)은 제외한다. 직접 쓰기는 alert 표시 여부(`:1189` 조건)를 보지 않으므로 A0과 같은 동치류다.
  - K2×A2: 구성이 무겁고 종료 뒤 tick이 return한다.
  - FINALIZED 3변형 중 대표 외, REFUSAL code 6종 중 대표 외: 표시 규칙이 변형·code와 독립이다.
  - 파괴된 창 × 결과 영역: QTIMER 회귀 QT-S3-03/04/07/08로 대응한다.
  - 선택 행(정확 일치 경계 교차형·args 2개, 자연 F3): 분모 밖 선택으로 둔다.
- **oracle.**
  - 문구는 계약 표의 손 리터럴이다. alert는 시험 리터럴로 만든다(`"장치 상태: " + "GSP01_X"`).
  - `_REFUSALS`·`_DELETION_REASONS`·`SAFE_CODES`를 import해 기대를 만들지 않는다. code 매핑은 c.1의 손 표를 쓴다.
  - 재조회는 시험이 직접 부른 저장 진실과 대조한다.
  - EXPORTED는 `base`의 유일한 자식 폴더로 `"오디오 내보내기 완료: " + str(child)`를 정확히 비교한다.
  - 관측은 완료 직후와 `timer.stop()` 뒤 직접 `_tick()`의 두 시점이다.
- **이력 영수증 전제(RV-02, contract §2.1).** GS-P01c는 70행 모두 행마다 새 창 + 새 Library를 쓰고, 행 동작 전에 READY를 단언한다. 창을 공유하지 않는다. LT-07·LT-08은 예외 행이다(절전 사건이 영수증을 무효화). 절전 전에는 READY를 단언하고, 그 뒤의 결과 영역·warning 기대는 그대로다. O1-K1의 F3 주입 행은 예외가 아니다.
- **기존 시험 대응(회귀).**
  - G05-FIX1-0006~0008, G05-FIX2-0000~0003(FIX2-0000은 G05-A0-NOTFOUND의 warning 문구와 같은 사실)
  - `test_desktop_ui.py:57-71`
  - `test_desktop_independent.py:500-531`·`:662-695`
  - `test_recovery_ui.py` G04-U2·U5·U7
  - QTIMER 공개 뒤 QT-S3-01~08
- **변이(필수 11):** R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8, **MG10**(`_announce`가 alert 중 결과 영역 쓰기 전에 return → G05-A1 검출, C-O6/GD-10), **MG11**(EXPORTED를 직접 setText로 되돌림 → S1-EXPORTED 검출, C-O5/GD-11). MG10·MG11은 root 판정 GD-22a(R2)로 필수가 됐다.
  - MO-5는 주입이 intent 기록 뒤여야 하고, 대기·세션 목록을 모두 저장 진실과 대조해야 검출된다.
  - 권고 추가 후보(root 판정 대기): MO-12(두 code 밖을 모두 일반 code로 → K1×F2와 `:691` 검출), MLT-1(success 비움 제거 → LT-02 검출).
  - 선택: MO-6, R05x, MLT-3(success 비움 guard 제거 → QT-S3-03/04 검출). MO-9는 해당 없음(c.4).
- **시험 파일.** 새 `tests/ui/test_gsp01c_warning_slot_ui.py`에 둔다. 기존 시험 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 QTIMER 공개 tree(+3/+7)에서 다시 고정한다.

### c.4 case ID 형식과 필수 변이 정의·검출 행(R3PB-03, r4)

아래 두 표는 하위 에이전트가 원 정의 문서에서 모은 것(`r4/research/mutant-defs.md` `2e428b72…`)이다. 내가 표본을 원 출처와 대조했고, "r4 고정"·"r4 주의" 표시는 내가 정한 것이다. 단위 절을 `docs/testing` 문서로 옮길 때 이 절도 함께 옮긴다. 행 번호(예: `:1546`)는 출처 문서의 인용이며 fb6c500 기준이다.

**case ID 형식.** 접두는 `GSP01{A,B,C}-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고 |
| --- | --- | --- | ---: | --- | --- |
| O1 | `GSP01C-O1-{K}-{A}-{F}` | K4×{A0..A3}×{F1..F4} 16, K1×{A0..A3}×{F1,F3,F4} 12, K1×{A0,A1}×F2 2, K3×{A0,A1,A2}×F2 3, K2×{A0,A1}×F2 2 | 35 | `GSP01C-O1-K4-A0-F1`, `GSP01C-O1-K2-A1-F2` | A·F·K 동치류는 `r3/cases.md:171-174`에 있다 |
| LT | `GSP01C-LT-{nn}-{slug}` | nn 01~08. slug는 번호마다 하나로 고정이다(아래) | 8 | `GSP01C-LT-01-fail-then-next-op-running`, `GSP01C-LT-08-out-of-scope-untouched` | 번호와 서술을 함께 쓴다(`r2/research/unit-c.md:314`) |
| G05 | ① `GSP01C-G05-{A}-{res}` ② `GSP01C-G05-{A}-RT-{rt}` | A {A0, A1}, res {DONE, PENDING-ROW, PENDING-NOROW, NOTFOUND}, rt {DONE, FAIL} | 8 + 4 = 12 | `GSP01C-G05-A0-DONE`, `GSP01C-G05-A1-RT-FAIL` | ②는 GD-10a 재시도 결과다 |
| S1 | `GSP01C-S1-{path}-{A}` | path {DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED}, A {A0, A1}, 그리고 `GSP01C-S1-STARTED-A2` 1(r4, R3PB-01) | 15 | `GSP01C-S1-DEVICES-A0`, `GSP01C-S1-STARTED-A2` | r3는 14 |

LT 8개 전체 목록:

- `GSP01C-LT-01-fail-then-next-op-running`
- `GSP01C-LT-02-fail-then-silent-success`
- `GSP01C-LT-03-fail-then-result-success`
- `GSP01C-LT-04-fail-then-fail`
- `GSP01C-LT-05-result-survives-ticks`
- `GSP01C-LT-06-sync-refusal-replaces`
- `GSP01C-LT-07-power-chain`
- `GSP01C-LT-08-out-of-scope-untouched`

분모 밖 재사용 회귀 행은 `G05-FIX2-0000`이다(JSON `reused_existing.c`).

**필수 변이 정의·검출 행.**

행 번호 "H"는 fb6c500, "Q"는 QTIMER `4d7b297`이다.

| 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| R05b | `_delete_result`의 대기·행 없음 분기(H `:1046`, Q `:1049`)에서 결과 호출 `_announce`를 `self.warning.setText(text)` 단독으로 바꾼다 | G05-A1-NOROW(r1). r2: A1-PENDING-NOROW(warning≠alert), A0-PENDING-NOROW(결과 영역 빔) | `GSP01C-G05-A1-PENDING-NOROW`, `GSP01C-G05-A0-PENDING-NOROW` = 2 | C-O6(`r3/contract.md:265`) | `cases-draft.md:239`, `research/warning.md:365`, `r2/research/unit-c.md:342` |
| R05d | NOT_FOUND 분기(H `:1052`, Q `:1055`)를 같은 방식으로 `setText` 단독으로 바꾼다 | G05-A1-NOTFOUND(r1). r2: A1·A0-NOTFOUND | `GSP01C-G05-A1-NOTFOUND`, `GSP01C-G05-A0-NOTFOUND` = 2 | C-O6 | `cases-draft.md:240`, `research/warning.md:366`, `r2/research/unit-c.md:343` |
| MO-1 | `operation()` `failure`의 결과 호출을 HEAD식 직접 `warning.setText`로 되돌린다 | O1 A1·A2 | **r4: 필수 검출 행은 `GSP01C-O1-{K2,K3,K4}-{A1,A2}-*` 11행이다.** 원문 범위는 O1 A1·A2 18행이지만, α-M(C-O4b)에서 K1 삭제 실패는 `failure`를 지나지 않아 K1의 7행은 판별하지 못한다 [추론]. 대표 `GSP01C-O1-K4-A1-F1` | C-O1·C-O2·C-O4b(`r3/contract.md:259`·`:260`·`:263`) | `cases-draft.md:241`, `research/warning.md:356`, `r2/research/unit-c.md:344` |
| MO-2 | 결과 영역 쓰기를 지운다. r3 C-O6이 단일 helper가 `_announce` 안에서 결과 영역을 먼저 쓴다고 정하므로 H1 위치(`_announce` 안)다 | O1 전 행(r1). r2: O1·G05·S1 전 행 | **r4:** `GSP01C-O1-*`(35) + `GSP01C-G05-{A0,A1}-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND}`(8) + STARTED를 뺀 `GSP01C-S1-*`(12) = 55. STARTED 3행은 GD-11a (b)에 따라 `_announce`를 거치지 않고 직접 쓰므로 이 변이로 검출되지 않는다 [추론]. G05 RT 4행은 GD-10a가 포함으로 정해지면 더한다(그때 59) | C-O1·C-O5·C-O6 | `cases-draft.md:242`, `research/warning.md:357`, `r2/research/unit-c.md:345` |
| MO-3 | `_announce` guard 조건을 뒤집는다(alert 표시 중일 때만 warning에 씀) | O1 A0(r1). r2: 모든 A0 행(warning 빔)과 A1 행(alert 덮임) | `GSP01C-O1-*-{A0,A1}-*` 20행. 같은 `_announce`를 쓰면 G05·S1의 A0·A1 행도 검출한다. 대표 `GSP01C-O1-K4-A0-F1` | C-O2 | `cases-draft.md:243`, `research/warning.md:358`, `r2/research/unit-c.md:346` |
| MO-4 | guard를 `_alert_text is not None` 검사만 남긴다("표시 중" 비교 `warning.text() == _alert_text` 제거). `_alert_text`가 지워지지 않으므로 alert가 영구화된다 | O1 A3 | `GSP01C-O1-K4-A3-{F1,F2,F3,F4}`(4) + `GSP01C-O1-K1-A3-{F1,F3,F4}`(3) = 7 | C-O2 | `cases-draft.md:244`, `research/warning.md:359`, `r2/research/unit-c.md:347` |
| MO-5 | **(r2 정의)** 삭제 실패 분기에서 `_adopt_pending`과 `refresh_sessions()`를 **둘 다** 지운다. 하나만 지우면 다른 하나가 목록을 맞춰 생존한다. 주입은 intent 기록 뒤여야 하고, 대기 목록과 세션 목록을 모두 저장 진실과 대조해야 검출된다 | O1 K1(r1). r2: K1×{A0..A3}×{F3,F4}, α-M이면 F1 포함 | `GSP01C-O1-K1-{A0,A1,A2,A3}-{F1,F3,F4}` = 12. F1은 α-M(GD-09a 권고)일 때만 포함한다 | C-O3(`r3/contract.md:261`) | `cases-draft.md:245`, `research/warning.md:360`, `r2/research/unit-c.md:348`, `r3/cases.md:196` |
| MO-7 | 삭제 이력 code의 정확 일치 매핑(DELETION_HISTORY_UNAVAILABLE·DELETE_HISTORY_CONFLICT 2개)을 지운다 | O1 K1×F3/F4 | `GSP01C-O1-K1-{A0,A1,A2,A3}-{F3,F4}` = 8 | C-O4(`r3/contract.md:262`) | `cases-draft.md:246`, `research/warning.md:362`, `r2/research/unit-c.md:349` |
| MO-8 | 매핑을 넓혀 임의 예외의 `args[0]` 문자열을 code로 통과시킨다 | O1 F1 canary(r1). r2: K1×F1 canary + 기존 `test_desktop_independent.py:456-469` | `GSP01C-O1-K1-{A0,A1,A2,A3}-F1` = 4 | C-O4(canary 노출 0) | `cases-draft.md:247`, `research/warning.md:363`, `r2/research/unit-c.md:350` |
| MG10 | `_announce`가 alert 표시 중이면 결과 영역 쓰기 **전에** return한다(결과 쓰기를 guard 뒤로 옮김) | G05-A1 검출(r3). r2: G05-A1-* 4행(결과 영역 빔). 같은 helper이면 S1-*-A1, O1 A1/A2도 | **r4: 필수 검출 행은 `GSP01C-G05-A1-{DONE,PENDING-ROW,PENDING-NOROW,NOTFOUND}` 4행이다.** `GSP01C-G05-A1-RT-{DONE,FAIL}` 2행은 GD-10a(판정 대기)가 포함으로 정해지면 더한다 | C-O6(`r3/contract.md:265`), GD-10 | `r3/cases.md:195`, `r2/cases.md:172`, `r2/research/unit-c.md:359` |
| MG11 | EXPORTED 결과 lambda(H `:997`, Q `:1000`)를 `self.warning.setText(...)` 직접 쓰기로 되돌린다 | S1-EXPORTED(r3). r2: S1-EXPORTED-A1(warning≠alert), S1-EXPORTED-A0(결과 영역 빔) | `GSP01C-S1-EXPORTED-A1`, `GSP01C-S1-EXPORTED-A0` = 2 | C-O5(`r3/contract.md:264`), GD-11 | `r3/cases.md:195`, `r2/research/unit-c.md:360` |

- **선택 목록 정리(r4):** MO-9는 R-B(`deletion_status` note) 전용 변이다. GD-08이 새 결과 영역을 채택했으므로 해당 없음(N/A)이다. 선택 목록에서 뺀다(`r2/research/unit-c.md:353`).
- **MLT-3 실행 조건(r4):** 검출 행이 GS-P01 ID 밖의 QTIMER 회귀 QT-S3-03/04다. 그래서 MLT-3을 돌릴 때는 `tests/ui/test_desktop_ui.py`를 함께 실행한다.
