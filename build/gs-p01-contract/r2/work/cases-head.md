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
