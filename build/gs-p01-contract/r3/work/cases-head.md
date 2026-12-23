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
