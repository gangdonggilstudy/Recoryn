# G-P13b-a 경우의 수 r2 갱신분 — O-1 순서 행(GPA-PB-01)

상태: **봉인(시험 코드보다 먼저). 봉인 기록은 `work/case-space-r2-seal.txt`**. 작성 rcy-claude-p9(root 배정 r71). r1 경우의 수(`../case-space.md` `c1c77183…`)는 그대로 두고, 이 문서가 바뀌는 부분만 정한다. 자기 최종 승인 0.

- **근거.** pB 비작성자 검토 R1(`../review-pb-r1/report.md` `a0b775a8…`, ACCEPTABLE S3 1)의 GPA-PB-01이다. 판정 O-1(해제 → `cleanup_pending()` 집계)을 고정하는 행이 없었다. 그래서 순서를 뒤집은 변이 PB-O1이 두 모듈 1171행을 모두 통과했다. A-20의 사본은 깨끗이 지워지므로 집계가 해제 앞이든 뒤든 0이기 때문이다.
- **BASE.** main `8a11ecf`. `8e4e533` 이후 단위 a의 대상 중 `ui/ai_bridge.py`만 바뀌었다(G11b). `tick()` → `_selected_tick()`이 `refresh_cleanup`을 부르는 결선은 그대로다(`ai_bridge.py:1372-1377`). 제품 후보는 r1과 같다.

## 1. 분모 변화

| 부분 가족 | r1 | r2 | 축 |
| --- | ---: | ---: | --- |
| A-T tick 결선 | 2 | 3 | 낮은 free / OSError / **낮은 free + 정리 실패(남의 파일)** |
| A 합계 | 21(unit 19, ui 2) | **22(unit 19, ui 3)** | — |

A-T의 Ω는 "tick에서 해제 결과" 3값이다: 깨끗이 닫힘, 조회 OSError, 닫았지만 정리 대기. F = E = 3이다. 정리 대기 갈래만이 해제와 집계의 순서를 가른다. 깨끗이 닫히면 앞이든 뒤든 집계가 0이고, OSError도 닫기는 깨끗하다.

## 2. 새 행

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-A-22 | A-T: 남의 파일(`stray.tmp`)이 든 대기 사본, 낮은 free → `world.bridge.tick()` 1회 → stray 삭제 → `release_idle()` → tick 1회 | ui | 첫 tick 뒤 사본 `CLEANUP_PENDING`, stray bytes 그대로, **같은 tick의** `cleanup_status`가 "임시 모델 사본 정리 대기 1개 — 다음 정리 때 다시 시도합니다"(기존 `PENDING_TEXT` 손 literal). stray 삭제 뒤 `release_idle() == 0`, 다음 tick의 문구는 빈 문자열 | PB-O1 |

- 구동은 A-20의 `idle_copy_on`(같은 모듈)과 `world` fixture다. 검토 probe(`../review-pb-r1/tools/test_pb_o1_probe.py` `9462f59e…`)의 단계를 공식 행으로 옮긴다.
- 정리: `finally`에서 stray를 지운다. 행 끝은 `release_idle() == 0`이다(모듈 전역 `_PENDING`을 남기지 않음).

## 3. 변이

| ID | 정의(후보 `ui/models.py` `refresh_cleanup`) | 예상 검출 |
| --- | --- | --- |
| PB-O1 | `release_low_space()` 줄과 `count = cleanup_pending()` 줄의 순서를 바꾼다(검토자 정의, `../review-pb-r1/tools/prepare.py:58-63`) | **A-22에서만** FAIL(같은 tick 문구가 빈 문자열). 두 모듈의 다른 1171행은 통과 |

- 필수 변이 r1의 19개는 제품이 같으므로 다시 돌리지 않는다(r1 HEAVY `../runs/mutants-summary.json` 인용). 새 행은 UI 모듈만 바꾼다.

## 4. 게이트

- 두 모듈 전체(`tests/unit/test_manual_models.py`, `tests/ui/test_manual_model_ui.py`)를 BASE `8a11ecf` 위 후보 tree에서 LF·CRLF로 돌려 각 1172/1172를 낸다. 신규 ID는 G13B-A-01~22다.
- PB-O1에서 같은 두 모듈의 실패가 정확히 `G13B-A-22` 하나다.
- tree 안 ruff check·format(UI 모듈)과 `mypy src/recoryn scripts packaging`.
- 동시 시험 프로세스는 1개다. 실행 전 L34를 확인한다.
