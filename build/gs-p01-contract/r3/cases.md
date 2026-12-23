# GS-P01 경우의 수 r3 — 단위 a·b·c

상태: **초안 r3(DRAFT)**. [시험 경우의 수 설계](../../../docs/testing/case-space.md) 형식을 따른다. 행은 모두 **계획**이며 실행 집합 E=0이다. 각 단위 절은 그 단위의 `docs/testing/gs-p01{a,b,c}-*-cases.md`로 옮길 수 있게 나눴다(eval R7). 유일 case ID 열거와 분모 assert는 `work/case_ids_r3.py` → `work/case-ids-r3.json`이다. r3는 행 수와 ID를 바꾸지 않았다(r2와 같은 465개, 열거 결과 대조는 report.md). 작성 rcy-claude-p9, 자기 최종 승인 0.

## 0. 합계

| 단위 | 가족별 분모 | 합계 |
| --- | --- | ---: |
| a GS-P01a | G2A 168, G2B 90, G2C 10, G2S 8 | **276** |
| b GS-P01b | T1 75, T2 21, L 13, C16P 8, C16W 3 | **120** |
| c GS-P01c | O1 35, LT 8, G05 12, S1 14 | **69** |
| 합계 | | **465** |

- **r1 대비**
  - r1 407행(a 238, b 133, c 36) → r2 465행(+58)이다. r3는 r2와 같은 465행이다.
  - a(+38): E3 30, G2S 8.
  - b(−13): R1·R1c 20행, Q5 2행, Q6 2행을 빼고, R6-XO 1, Q4S 2, Q8 3, QG 2, Q1S 1, Q9 1, L13 1을 더했다.
  - c(+33): O1 +2(K1×F2), LT +8(새 가족), G05 +9(alert × 4결과로 다시 짜고 재시도 4 포함), S1 +14(새 가족).
  - 이 세부 대조는 r2 `response.md` §3에 있다.
- **b에서 뺀 OBS-1 경로 행:** R1 15행, R1 다른 호출처 5행, Q5 2행, Q6 2행. 이 분모에 넣지 않는다. OBS1-FIX 대응은 R2 판정 RV-01 대응표(contract 단위 b b.0)를 따르고, 대응이 덮지 않는 3부분도 그 표에 기록했다.
- **대안:** G2A를 L=3 전수(길이가 정확히 3)로 하면 872행이고, 이때 단위 a 980, 전체 1169다. 길이 2와 3을 모두 넣으면 168 + 872 = 1040행이고, 이때 단위 a 1148, 전체 1337이다.
- **독립 재계산.** 하위 에이전트가 작성자 스크립트 없이 문서 산식만으로 다시 셌고, 79항목이 모두 일치했다(`r3/recount.md`).
- **단위 절을 `docs/testing` 문서로 옮길 때 함께 옮길 정의(재계산 A3):** 아래 정의는 이 cases.md 본문에 없고 다른 곳에만 있다. 이것 없이는 분모를 재현할 수 없다.
  - G2A 알파벳·제외 X1~X4: r1 `cases-draft.md` §3.1
  - T1의 예외 종류 X1~X7·D 집합: r1 §3.6
  - R6-XO의 D(=A), Q8의 3분할, G2S의 seed별 사건열: `work/case-ids-r3.json`·`work/case_ids_r3.py`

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
| c | R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8, **MG10, MG11** (11) | MO-12, MLT-1 (2) | MO-6, MO-9, R05x, MLT-3 |
| 합계 | **28** | 10 | |
| OBS1-FIX 대응(별도 추적) | M1→X7, M2→X4·X5, M9→X1·X2 (3) | — | — |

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

- **사건열 경계.** G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(eval GD-06 조건). 대안 L=3 전수(길이가 정확히 3)는 872행이고, 이를 G2A로 쓰면 단위 a는 980행, 전체는 1169행이다. 길이 2와 3을 모두 넣으면 1040행(단위 a 1148, 전체 1337)이다(`r3/recount.md`, `r3/factcheck-r2.md` P8·P9).
- **제외 X4와 현재 선택 재선택(재계산 A2).** X4(r1 `cases-draft.md:55`: 같은 sX의 연속, 또는 첫 사건이 시작 선택과 같은 sX)는 문자 그대로 적용한다.
  - 그래서 첫 사건이 아닌 자리에서 현재 선택을 다시 고르는 전이가 남는다(N0의 `T.sN`, A1의 `T.sA` 등, G2A 8행·G2S seed 303의 2행).
  - 이 전이는 세대를 바꾸지 않는다(`privacy.py:1026-1039`, `changed`가 거짓이면 세대·캐시 불변, `_show_scope`만 다시 부름).
  - 추상 모델에서는 sel·pend·origin·err를 바꾸지 않고, status를 그 시점 캐시 사실로 다시 쓰는 전이로 둔다. T 뒤라면 캐시가 비어 있으므로(C-G4) CHECKING이다.
  - 세대 불변 전이를 모두 제외하는 정의로 바꾸면 G2A는 160행, L=3 대안은 784행이 된다. r3는 문서 값 168을 유지한다.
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
- **oracle.**
  - slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
  - 문구는 손 리터럴로 단언한다. 실패 안전 문구는 정확 일치여야 대기 문구와 구별된다(M3).
  - 저장 진실은 hash와 시험이 직접 부른 조회로 본다.
  - 미터 기대는 fixture PCM 손계산값이다.
  - C-R1 호출 0은 Library spy의 thread·호출자 frame으로 잰다.
- **기존 시험과의 충돌(GD-27).** `tests/ui/test_track_health_ui.py:292-300`은 선택 직후 details를 캡처한다. 그래서 details를 비동기로 바꾸면 그 시험에 대기 조건이 필요하다. GS-P01b가 이 기존 파일에 최소 대기를 넣어도 되는지 root가 정한다.
- **변이(필수 11).** MC-1, MC-2, M3(실패 안전 문구 정확 일치 위치), M4(AP-1: 동기 load 실패 분기 초기화), M5(동기 guard 지점 R7·R8·R9의 X7로 한정. worker 안에서는 동치), M6, M7, M8, M10, M11, M15다.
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

## 단위 c — GS-P01c 경고 slot과 결과 영역(R2-O1, G05R-07)

### c.3 경우의 수(목표 문서 `docs/testing/gs-p01c-warning-slot-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| O1 공통 실패 | K4×A4×F4 16 + K1×A4×{F1, F3, F4} 12 + **K1×{A0, A1}×F2 2(eval F5)** + K3×{A0, A1, A2}×F2 3 + K2×{A0, A1}×F2 2 | **35 / 0** |
| LT 수명 | LT-01 실패→다음 operation 진행 중, 02 실패→결과 없는 성공, 03 실패→결과 있는 성공, 04 실패→실패, 05 결과가 재주장 alert·tick 3회 뒤 유지, 06 동기 거부가 교체, 07 절전 연쇄(수명 안 판별 행), 08 범위 밖 경로가 결과 영역 불변 | **8 / 0** |
| G05 삭제 결과 | alert{A0, A1} × {완료, 대기·행 있음, 대기·행 없음, NOT_FOUND} 8 + 재시도 alert{A0, A1} × {완료, 실패} 4(GD-10a) | **12 / 0** |
| S1 작업 결과 | 경로{DEVICES, STARTED, REFUSAL, REFUSAL-SYNC, RECOVERED, FINALIZED, EXPORTED} × alert{A0, A1} | **14 / 0** |
| 합계 | | **69 / 0** |

- **동치류.**
  - A는 A0 없음, A1 표시 중·일회성(fixture), A2 표시 중·tick 재주장(실제 `DesktopRecorder` health), A3 stale이다.
  - F는 F1 임의 예외(canary), F2 SAFE code(`RecordingError("CAPTURE_ACK_PENDING")`), F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`, F4 `StateConflict("DELETE_HISTORY_CONFLICT")`다.
  - K는 K1 삭제, K2 종료, K3 캡처 제어, K4 기타다.
- **S1 STARTED 기대(GD-11a (b), I2 예외).** STARTED×A0과 STARTED×A1 모두 완료 직후 결과 영역과 warning이 정확히 `AI 실패는 원본 저장을 중단시키지 않습니다.`다. A1에서도 alert를 지키지 않는다. 이 행은 I2 예외를 고정하는 유일한 행이며, 다른 S1 경로의 A1 행(warning = alert)과 기대가 반대다. A1에서 `_alert_text`는 그대로 남지만 warning 문구가 달라져 `:1189` 조건이 거짓이 되므로, 이후 `_announce` 결과는 warning에도 쓰인다. 다음 `_tick()`에서 새 health 관측이 있으면 `_alert`가 다시 쓴다(C-O9).
- **제외와 사유.**
  - S1·G05 × {A2, A3}: 결과 쓰기를 단일 helper로 강제하므로 O1 K4×{A2, A3}이 같은 함수를 덮는다. 구현이 경로별 인라인이면 이 제외는 무효다.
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
- **이력 영수증 전제(RV-02, contract §2.1).** GS-P01c는 69행 모두 행마다 새 창 + 새 Library를 쓰고, 행 동작 전에 READY를 단언한다. 창을 공유하지 않는다. LT-07·LT-08은 예외 행이다(절전 사건이 영수증을 무효화). 절전 전에는 READY를 단언하고, 그 뒤의 결과 영역·warning 기대는 그대로다. O1-K1의 F3 주입 행은 예외가 아니다.
- **기존 시험 대응(회귀).**
  - G05-FIX1-0006~0008, G05-FIX2-0000~0003(FIX2-0000은 G05-A0-NOTFOUND의 warning 문구와 같은 사실)
  - `test_desktop_ui.py:57-71`
  - `test_desktop_independent.py:500-531`·`:662-695`
  - `test_recovery_ui.py` G04-U2·U5·U7
  - QTIMER 공개 뒤 QT-S3-01~08
- **변이(필수 11):** R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8, **MG10**(`_announce`가 alert 중 결과 영역 쓰기 전에 return → G05-A1 검출, C-O6/GD-10), **MG11**(EXPORTED를 직접 setText로 되돌림 → S1-EXPORTED 검출, C-O5/GD-11). MG10·MG11은 root 판정 GD-22a(R2)로 필수가 됐다.
  - MO-5는 주입이 intent 기록 뒤여야 하고, 대기·세션 목록을 모두 저장 진실과 대조해야 검출된다.
  - 권고 추가 후보(root 판정 대기): MO-12(두 code 밖을 모두 일반 code로 → K1×F2와 `:691` 검출), MLT-1(success 비움 제거 → LT-02 검출).
  - 선택: MO-6, MO-9, R05x, MLT-3(success 비움 guard 제거 → QT-S3-03/04 검출).
- **시험 파일.** 새 `tests/ui/test_gsp01c_warning_slot_ui.py`에 둔다. 기존 시험 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 QTIMER 공개 tree(+3/+7)에서 다시 고정한다.
