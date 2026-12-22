# PRIV-QTIMER-S3 경우의 수 설계 초안

상태: 초안이며 구현 전에 작성했다. 반영 위치는 오케스트레이터가 정한다. 후보는 신규 `docs/testing/priv-qtimer-s3-cases.md`다. 아래 "실제 관측"은 build/priv-qtimer-s3 사본의 prototype 실행 결과이고, 제품 저장소의 실행 결과가 아니다.

## 1. 요구사항과 위험

- **R1.** 종료 shutdown의 완료(`finished`/`failed`)가 queued로 도착했을 때 창 C++ 객체가 이미 파괴됐다면(deleteLater·GC), 완료 callback은 파괴된 Qt 객체(QTimer·QWidget·MainWindow)를 호출하지 않는다. 즉 `sys.excepthook` 보고는 0이다.
- **R2.** 파괴 여부와 무관하게 완료 bookkeeping은 끝나야 한다. `busy=False`, `_tasks`가 비어 있어야 한다.
- **R3.** 성공 종료는 창이 파괴됐더라도 앱 단위 native power filter를 정확히 1회 제거하고 `_closing=True`를 기록한다. 실패 종료는 filter를 제거하지 않고 `_closing=False`를 유지한다. 이는 HEAD의 살아 있는 창 정책과 같다.
- **R4.** 살아 있는 창의 기존 동작은 바뀌지 않는다.
  - 성공: timer 정지, 창 닫힘(재 close 수락).
  - 실패: 경고에 안전 코드 표시, timer 상태 불변, 재시도 close 가능.

위험 등급은 S3이다. 비단언 stderr, 앱 filter 누수, 종료 경계의 조용한 예외가 대상이다. 녹음·원본 데이터 영향은 관측되지 않았다. 이 경우 shutdown 자체는 끝까지 실행된다.

## 2. 인자, 동치류, 경계

| 인자 | 동치류 (대표) | 경계와 근거 |
| --- | --- | --- |
| D1 shutdown 결과 | `finished`(정상 반환) / `failed`(예외 → `Task.failed`) | Task가 내는 두 신호의 전부다. 실패 대표는 모든 자원을 닫은 뒤 1회 예외를 내는 fixture다 |
| D2 완료 전달 시점의 창 | `alive`(닫힘 처리 전, 살아 있음) / `destroyed`(소멸자가 queued 완료보다 먼저 실행) | 경계는 "DeferredDelete 처리와 queued 완료 전달의 선후"다. 대표는 `deleteLater` + `sendPostedEvents(None, DeferredDelete)`다. 자연 경로(중첩 QMessageBox 루프)와 같은 동치류임을 mechanism probe로 확인했다 |
| D3 close 요청 시점의 timer | `active`(제품 기본) / `stopped`(대부분 시험이 `timer.stop()`) | timer 정지는 `closed`의 첫 C++ 접근이다. 살아 있는 창에서는 기대 결과가 갈린다 |

## 3. 제약과 제외

- Ω = D1×D2×D3, |Ω| = 2·2·2 = **8**이다. 모든 조합을 구성할 수 있으므로 F = Ω, |F| = **8**이다. 제품이 거부해야 할 입력을 제거한 것은 없다.
- 분모 밖이며 사유를 남기는 제외:
  - **X1** "창은 살아 있는데 timer만 삭제됨": timer는 창의 자식이고 제품에는 timer 단독 삭제 경로가 없다. 구성 불가다.
  - **X2** 파괴 방식의 세분(`deleteLater`+중첩 루프 / `sendPostedEvents` / `shiboken6.delete` / GC): 모두 queued 완료보다 `~MainWindow`가 먼저 실행된다는 같은 관측 상태로 수렴하므로 D2의 한 동치류로 묶는다. 근거는 probe다. 대표 외의 방식은 미검증이다.
  - **X3** 종료가 아닌 다른 `operation`이 도는 중의 창 파괴: closeEvent가 busy를 거절하므로 사용자 경로로는 도달하지 않는다. 관측되지 않았고 범위 밖이다(잔여 위험).
  - **X4** shutdown이 완료 전에 무기한 대기하는 경우: pool 소멸자가 GUI를 막는다. 기존 ACK 계약의 범위다.

## 4. 사례 표 (유일 ID, 손으로 쓴 기대값)

| ID | D1 | D2 | D3 | excepthook | busy·_tasks | `_closing` | filter 제거 수 | 살아 있는 창 추가 기대 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| QT-S3-01 | finished | alive | active | 0 | False·비어 있음 | True | 1 | timer 비활성 |
| QT-S3-02 | finished | alive | stopped | 0 | False·비어 있음 | True | 1 | timer 비활성 |
| QT-S3-03 | finished | destroyed | active | 0 | False·비어 있음 | True | 1 | — |
| QT-S3-04 | finished | destroyed | stopped | 0 | False·비어 있음 | True | 1 | — |
| QT-S3-05 | failed | alive | active | 0 | False·비어 있음 | False | 0 | timer 활성 유지, 경고에 `OPERATION_FAILED_MEDIA_PRESERVED`, 재 close 후 `_closing` True·filter 1 |
| QT-S3-06 | failed | alive | stopped | 0 | False·비어 있음 | False | 0 | timer 비활성 유지, 경고 코드, 재 close 후 True·1 |
| QT-S3-07 | failed | destroyed | active | 0 | False·비어 있음 | False | 0 | — |
| QT-S3-08 | failed | destroyed | stopped | 0 | False·비어 있음 | False | 0 | — |

분모 대조: 시험의 dict key 8개는 표의 ID 8개와 일치한다. 누락·중복은 0이다. 생성기는 쓰지 않았고 표를 직접 열거했다.

## 5. 기존 시험 대응

- **01 근방**: `tests/ui/test_desktop_ui.py::test_ui_has_no_implicit_device_start_and_keyboard_actions`(성공·살아 있음·timer active)와 `tests/integration/test_desktop_independent.py:326`(`_closing and not busy`). timer 정지와 filter 제거는 단언하지 않는다.
- **05 근방**: `tests/integration/test_desktop_independent.py::test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling`(실패·살아 있음, `not _closing`, ACK_PENDING 경고).
- **03/04/07/08**: 기존 대응이 없다. 자연 발생은 `tests/ui/test_basis_a11y_ui.py`의 trace_bridge → trace_busy_selection 순서에서만 비단언 stderr로 나타났다.
- 그래서 8행 전부를 신규 node `tests/ui/test_desktop_ui.py::test_close_completion_never_touches_a_destroyed_window[QT-S3-01..08]`로 둔다. 살아 있는 창 4행은 R4 회귀 oracle(M5 같은 과잉 보호를 검출)이다. 기존 시험을 복제한 것이 아니다.

## 6. 독립 oracle

- 기대값은 R1~R4와 HEAD의 살아 있는 창 동작에서 손으로 썼다. main.py의 조건식을 import하거나 재계산하지 않았다.
- 예외 관측은 `sys.excepthook` 기록으로 한다. PySide queued slot 예외가 가는 경로이며 pytest capture 모드와 무관하다.
- filter 관측은 `QApplication.removeNativeEventFilter` spy로 한다. spy가 실제 제거도 수행한다.
- 파괴 관측은 `shiboken6.isValid(window/timer)`가 False인 것을 사전 단언하는 것이다. 이 사전 단언이 실패하면 시험 구성 오류이고, 제품 결과로 세지 않는다.
- 순서 강제는 sleep 없이 결정적이다. control pool 소멸자가 shutdown 완료를 기다리기 때문에, `sendPostedEvents(DeferredDelete)`가 반환하면 완료가 queued 상태로만 남는다.

## 7. 실제 관측 (prototype 사본, 수치는 실행 결과)

- HEAD 제품: 03·04 FAIL(QTimer), 07·08 FAIL(QLabel), 01·02·05·06 PASS → 4/8 FAIL. 모두 목표 단언 `reported == []`에서 실패했다.
- 수정 제품: 8/8 PASS. 모듈 test_desktop_ui.py는 16 passed다.
- 단일 mutant 6개는 6/6 KILLED다. 모두 목표 단언에서 잡혔고 SURVIVED·INVALID는 0이다.
  - M1 closed의 timer 비보호 → 03/04
  - M2 success 꼬리 비보호 → 03/04
  - M3 failure 비보호 → 07/08
  - M4 파괴 시 closed 조기 return → 03/04 `_closing`
  - M5 timer 정지 누락 → 01
  - M6 `self.close()` 비보호 → 03/04
- 이 결과는 일부 mutant에 대한 것이며 전체 mutation coverage가 아니다.
- seed·bound는 없다(결정적 8행). 시간 상한은 `settle`의 5초다.

## 8. 한계

- 파괴 방식은 대표 1개만 정식 행으로 둔다(X2). 중첩 루프 경로는 probe로만 확인했다.
- 종료가 아닌 operation 도중의 파괴(X3)는 미검증이다.
- 실패 종료 뒤 창이 파괴되는 경우 native filter가 남는다. R3의 정책상 기대값이지만 잔여 누수다.
- 제품 `run()`의 자연 경로와 Python 3.11은 미검증이다.
