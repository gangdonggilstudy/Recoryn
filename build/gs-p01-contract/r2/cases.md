# GS-P01 경우의 수 r2 — 단위 a·b·c

상태: **초안 r2(DRAFT)**. [시험 경우의 수 설계](../../../docs/testing/case-space.md) 형식을 따른다. 행은 모두 **계획**이며 실행 집합 E=0이다. 각 단위 절은 그 단위의 `docs/testing/gs-p01{a,b,c}-*-cases.md`로 옮길 수 있게 나눴다(eval R7). 유일 case ID 열거와 분모 assert는 `work/case_ids_r2.py` → `work/case-ids-r2.json`이다. 작성 rcy-claude-p9, 자기 최종 승인 0.

## 0. 합계

| 단위 | 가족별 분모 | 합계 |
| --- | --- | ---: |
| a GS-P01a | G2A 168, G2B 90, G2C 10, G2S 8 | **276** |
| b GS-P01b | T1 75, T2 21, L 13, C16P 8, C16W 3 | **120** |
| c GS-P01c | O1 35, LT 8, G05 12, S1 14 | **69** |
| 합계 | | **465** |

- **r1 대비**
  - r1 407행(a 238, b 133, c 36) → r2 465행(+58)이다.
  - a(+38): E3 30, G2S 8.
  - b(−13): R1·R1c 20행, Q5 2행, Q6 2행을 빼고, R6-XO 1, Q4S 2, Q8 3, QG 2, Q1S 1, Q9 1, L13 1을 더했다.
  - c(+33): O1 +2(K1×F2), LT +8(새 가족), G05 +9(alert × 4결과로 다시 짜고 재시도 4 포함), S1 +14(새 가족).
  - 이 세부 대조는 response.md §3에 있다.
- **b에서 뺀 OBS-1 경로 행:** R1 15행, R1 다른 호출처 5행, Q5 2행, Q6 2행. 이 분모에 넣지 않는다. GS-P01-OBS1-FIX의 회귀 행으로 쓸지는 그 단위 계약과 root가 정한다.
- **대안:** G2A를 L=3 전수로 하면 872행이다.

## 1. 공통 oracle 규약

- 기대 문구는 계약 표와 이 문서의 손 리터럴이다. `_render_scope`, `_REFUSALS`, `_DELETION_REASONS`, `capture_status`, `track_health_lines`, `Task.SAFE_CODES`를 import·호출해 기대를 만들지 않는다.
- 시간·frame은 정수 산술로 손계산한다. 소수 셋째 자리가 정확히 5인 값은 피한다.
- 관측 시점은 사건 직후(이벤트 루프 전)와 settle 뒤를 구분한다. tick은 `timer.stop()` 뒤 직접 `_tick()`으로 만들고, 실제 timer 행은 대표 1행만 둔다.
- slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
- 저장 진실은 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()`·`get_session`과 DB·journal·폴더 hash로 본다. 내부 호출 횟수 spy는 보조로만 쓴다.
- 경쟁 순서는 barrier·Event로 강제한다. 긴 sleep과 scheduler 우연은 쓰지 않는다.
- 삭제·관리 행은 행마다 새 창을 쓴다. 삭제 전 감사 응답과 `deletion_history_status()` READY를 단언한다(fb6c500 `SEnv.audit()` 방식, eval R5).
- 각 단위 모듈의 시간 예산은 60초 이하이고, 동시 시험 프로세스는 2개 이하다(eval R9, 메모리 규칙).

## 2. 변이 합계(실행 0)

| 단위 | 필수 | 권고 추가 후보(GD-22a) | 선택 |
| --- | --- | --- | --- |
| a | MG1, MG2, MG3, MG4, MG6, MG7 (6) | — | MG5, MG8, GD-23 A면 nonce 교체 제거 |
| b | MC-1, MC-2, M3, M4, M5, M6, M7, M8, M10, M11, M15 (11) | M17~M24 (8) | M6b |
| c | R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8 (9) | MG10, MG11, MO-12, MLT-1 (4) | MO-6, MO-9, R05x, MLT-3 |
| 합계 | **26** | 12 | |

- root 판정 GD-22의 필수 29는 r1 필수 24에 M4·M5·M6·M7·M9를 더한 것이다. OBS-1이 S1 별도 단위로 분리되면서 그 가운데 M1(`_update_controls` guard 제거), M2(조회 실패 시 정지까지 비활성), M9(operation 시작 busy 복구 누락)는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠졌으므로 GS-P01 필수에서 뺐다. 그래서 GS-P01 3단위의 필수는 26이다. 이 셋을 OBS1-FIX 필수로 넘길지는 root가 확인한다.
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

- **사건열 경계.** G2A는 L=2 전수다. L≥3은 전수가 아니며, G2S 8행(길이 8)이 같은 추상 모델로 보강하는 표본이다. 그 밖의 L≥3 사건열은 미검증이다(eval GD-06 조건). 대안 L=3 전수는 872행이다.
- **G2B 기대.**

| 문맥 사건 Cx | 기대 |
| --- | --- |
| 세대 변경(sA·sB·sN 변경) | 오류 지워짐 → CHECKING → 응답 뒤 FACT |
| T·D | 오류 지워짐, 응답 전 CHECKING. E·Cx·R 순서에서 T·D 뒤 도착하는 E2·E3 응답은 GD-23에 따름 |
| 같은 선택 재선택, P→origin | 유지 |
| cfg | 기준선: 지워짐 + "설정 변경 — 선택한 범위를 다시 허용하세요" |
| refresh | 기준선: `_action`이 지움(F1). 응답 뒤 FACT |

- **oracle.** r1 cases §3.1의 추상 모델(상태 sel·pend·origin·scope·fresh·err)과 손 단어표를 쓴다. `_render_scope`를 호출하거나 식을 복사하지 않는다. CHECKING은 "동의 정보 확인 중" 포함·"아직 완료되지 않았습니다" 미포함, ACTION_PENDING은 정확히 `:1732` 또는 `:1716` 문구다.
- **관측.** 사건 직후(이벤트 루프 전)와 settle 뒤를 관측한다. 응답 전 관측이 필요한 행은 `privacy_click`(클릭 전 settle)을 쓰지 않는다.
- **기존 시험 대응.** G02B-STATUS-00..19, G02-UI-FIX-20/21, G02B-CHECKING-00/01, G02B-GAP-00..39, `test_privacy_ui.py:237-239`·`:292`·`:307`·`:435`, GS05-S/U/V/T·GS05-G-9(r1 cases §5와 같음).
- **변이(필수 6):** MG1, MG2, MG3, MG4, MG6, MG7. 선택: MG5, MG8. GD-23이 A면 "T 뒤 nonce 교체 제거" 변이를 선택에 더한다.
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
  - Q4: A → B(보류) → C(비동기) → B 해제 뒤 C 결과 전에 관측한다. details는 C의 대기 문구이고 B 내용·B 실패 문구가 없다. 최종은 C다. 실행 순서 기록 = 제출 순서다.
  - Q4S(eval F7): A → B(보류) → C(`DIRECTORY_ONLY` 동기 표시) → B 해제·적용(B 성공·B 실패 각 1행). details는 C의 DIRECTORY_ONLY 문구 그대로이고 패널은 비활성 그대로다. B 결과 적용은 0이다.
- **QG·Q1S·Q9 기대.**
  - QG(closing-requested, destroyed): 선택 읽기 보류 중 닫기 요청 또는 창 파괴 뒤 결과 도착. 결과 적용 0, excepthook 0, stderr의 "Internal C++ object already deleted" 0(M20).
  - Q1S: A 정상 표시 → A 손상 → 새로고침(선택 불변). 대기 문구 없이 details가 안전 문구와 정확히 일치하고 "녹음 상태:"가 없다. 같은 선택 경로의 M3를 죽인다.
  - Q9: 녹음 중 D=A 선택 읽기를 보류한 채 정지를 클릭한다. 정지가 dispatch·완료되고 busy는 False다. 선택 읽기가 제어 pool을 막지 않는다(M23).
- **Q8 기대.**
  - 건강 상세 경쟁: 최종 details는 건강 결과 문구이고 "녹음 상태:"가 없다.
  - 복구·확정 경쟁: 최종 details는 복구·확정 결과 문구이고 v0 결과는 버린다.
- **제외와 사유.**
  - 비동기 결과 C → 비동기 결과 B: `_inventory_pool` max 1, 진행 1개 합치기, 같은 priority FIFO와 queued 전달 때문에 생기지 않는다. Qt FIFO는 구현 근거라 추론이며, Q4의 실행 순서 단언으로 근거를 남긴다.
  - `inspection_error` × Q4S: DIRECTORY_ONLY와 같은 동기 분기다.
  - X8 `Library is closed`: 닫기 뒤에만 생긴다(QG·QTIMER 경계).
  - R3·R4·R5 × D≠N: 녹음 상태와 독립이다.
  - L14(busy 중 재개 epoch 변경): GD-15a가 정해지면 추가한다.
  - key에서 session_id만 뺀 변이: epoch id가 시작·재개마다 새 uuid4(`recording.py:264`)라 key가 여전히 갈려 동치다.
  - G01BR-16(b): `test_recovery_ui.py:432`에 대응한다(GD-20).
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
  - 선택: M6b(ai_bridge.tick 순서 되돌림. R6-XO가 있으므로 의미 있음)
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
- **이력 영수증 전제(eval R5).** 삭제 행은 행마다 새 창을 쓴다. 삭제 전 `window._request_history()` 뒤 감사 응답을 기다리고 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다(fb6c500 `SEnv.audit()` 방식).
- **기존 시험 대응(회귀).**
  - G05-FIX1-0006~0008, G05-FIX2-0000~0003(FIX2-0000은 G05-A0-NOTFOUND의 warning 문구와 같은 사실)
  - `test_desktop_ui.py:57-71`
  - `test_desktop_independent.py:500-531`·`:662-695`
  - `test_recovery_ui.py` G04-U2·U5·U7
  - QTIMER 공개 뒤 QT-S3-01~08
- **변이(필수 9):** R05b, R05d, MO-1, MO-2, MO-3, MO-4, MO-5, MO-7, MO-8.
  - MO-5는 주입이 intent 기록 뒤여야 하고, 대기·세션 목록을 모두 저장 진실과 대조해야 검출된다.
  - 권고 추가 필수 후보(GD-22a): MG10(`_announce`가 alert 중 결과 영역 쓰기 전에 return → G05-A1 검출), MG11(EXPORTED를 직접 setText로 되돌림 → S1-EXPORTED 검출), MO-12(두 code 밖을 모두 일반 code로 → K1×F2와 `:691` 검출), MLT-1(success 비움 제거 → LT-02 검출).
  - 선택: MO-6, MO-9, R05x, MLT-3(success 비움 guard 제거 → QT-S3-03/04 검출).
- **시험 파일.** 새 `tests/ui/test_gsp01c_warning_slot_ui.py`에 둔다. 기존 시험 파일은 고치지 않는다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 QTIMER 공개 tree(+3/+7)에서 다시 고정한다.
