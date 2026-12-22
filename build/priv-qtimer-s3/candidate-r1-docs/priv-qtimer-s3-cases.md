# PRIV-QTIMER-S3 종료 완료와 파괴된 창의 경우의 수

상태: **후보 / 비작성자 독립 검토 전**. 2026-12-22, 작성 rcy-claude04(root). 진단과 후보는 D07에 따라 root 하위 에이전트가 준비했다. 기준 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 변경 파일은 `src/recoryn/ui/main.py`, `tests/ui/test_desktop_ui.py`, 이 문서다. 아래 수치는 `build/priv-qtimer-s3/`의 사본 실행 결과이며 전체 suite·coverage·CI 결과가 아니다.

## 1. 요구사항과 위험

관측된 결함: 종료 요청의 shutdown이 창 소유 control pool에서 도는 동안 창이 `deleteLater`로 파괴되면, 뒤늦게 전달된 queued `finished`가 `operation.success`(BASE 468행) → `closeEvent.closed`(BASE 1482행)에서 이미 삭제된 `self.timer`를 호출한다. 결과는 `sys.excepthook`가 stderr에 남기는 `RuntimeError: libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.`다. 단언 실패가 아니어서 pytest 기본 capture에서는 숨겨지고 `-s`에서만 보인다. 자연 발생은 `tests/ui/test_basis_a11y_ui.py`의 `test_trace_bridge_names_the_real_window_policy_control_only` → `test_trace_busy_selection_unchanged_list_and_selected_label` 순서에서만 관측했다. 앞 시험이 `_closing`을 기다리지 않고 `deleteLater`하고, 뒤 시험의 실제 `QMessageBox` 중첩 루프가 지연 삭제를 먼저 처리한다.

- **R1.** 종료 shutdown의 완료(`finished`/`failed`)가 전달될 때 창 C++ 객체가 이미 파괴됐다면, 완료 callback은 파괴된 Qt 객체(QTimer·QWidget·MainWindow)를 호출하지 않는다. `sys.excepthook` 보고는 0이다.
- **R2.** 파괴 여부와 무관하게 완료 bookkeeping은 끝난다. `busy=False`이고 `_tasks`는 비어 있다.
- **R3.** 성공 종료는 창이 파괴됐더라도 앱 단위 native power filter를 정확히 1회 제거하고 `_closing=True`를 기록한다. 실패 종료는 filter를 제거하지 않고 `_closing=False`를 유지한다. BASE의 살아 있는 창 정책과 같다.
- **R4.** 살아 있는 창의 동작은 바뀌지 않는다. 성공이면 timer 정지와 창 닫힘이다. 실패면 경고에 안전 코드 표시, timer 상태 불변, 재 close 가능이다.

위험 등급은 S3이다. 비단언 stderr, 앱 filter 누수(예외로 `removeNativeEventFilter`가 건너뛰어짐), 종료 경계의 조용한 예외가 대상이다. shutdown 자체는 끝까지 실행되며 녹음·원본 데이터 영향은 관측되지 않았다.

## 2. 인자, 동치류, 경계

| 인자 | 동치류 (대표) | 경계와 근거 |
| --- | --- | --- |
| D1 shutdown 결과 | `finished` / `failed` | Task가 내는 두 완료 신호의 전부다. 실패 대표는 모든 자원을 닫은 뒤 1회만 예외를 내는 fixture다 |
| D2 완료 전달 시점의 창 | `alive` / `destroyed` | 경계는 DeferredDelete 처리와 queued 완료 전달의 선후다. 대표는 `deleteLater` + `QApplication.sendPostedEvents(None, DeferredDelete)`다. 자연 경로(중첩 QMessageBox 루프)와 같은 동치류임을 mechanism probe로 확인했다 |
| D3 close 요청 시점의 timer | `active`(제품 기본) / `stopped`(대부분 시험) | timer 정지는 `closed`의 첫 C++ 접근이다. 살아 있는 창에서는 기대 결과가 갈린다 |

## 3. 제약, 제외, 분모

Ω = D1×D2×D3, |Ω| = 2·2·2 = **8**이다. 모든 조합을 구성할 수 있으므로 F = Ω, |F| = **8**이다. 제품이 거부해야 할 입력을 F에서 제거하지 않았다.

분모 밖 제외와 사유:

- **X1** 창은 살아 있고 timer만 삭제됨: timer는 창의 자식이고 제품에 timer 단독 삭제 경로가 없다. 구성 불가다.
- **X2** 파괴 방식의 세분(`deleteLater`+중첩 루프, `sendPostedEvents`, `shiboken6.delete`, GC): 모두 queued 완료보다 `~MainWindow`가 먼저 실행되는 같은 관측 상태로 수렴하므로 D2의 한 동치류로 묶는다. 대표 외 방식은 probe 외에 미검증이다.
- **X3** 종료가 아닌 다른 `operation` 도중의 창 파괴: closeEvent가 busy를 거절하므로 사용자 경로로 도달하지 않는다. 관측되지 않았고 범위 밖 잔여 위험이다.
- **X4** shutdown이 완료 전에 무기한 대기: pool 소멸자가 GUI를 막는다. 기존 ACK 계약의 범위다.

## 4. 사례 표 (유일 ID, 손으로 쓴 기대값)

모든 행의 공통 기대는 excepthook 보고 0, `busy=False`, `_tasks` 비어 있음이다.

| ID | D1 | D2 | D3 | `_closing` | filter 제거 수 | 살아 있는 창 추가 기대 |
| --- | --- | --- | --- | --- | --- | --- |
| QT-S3-01 | finished | alive | active | True | 1 | timer 비활성 |
| QT-S3-02 | finished | alive | stopped | True | 1 | timer 비활성 |
| QT-S3-03 | finished | destroyed | active | True | 1 | — |
| QT-S3-04 | finished | destroyed | stopped | True | 1 | — |
| QT-S3-05 | failed | alive | active | False | 0 | timer 활성 유지, 경고에 `OPERATION_FAILED_MEDIA_PRESERVED`, 재 close 뒤 `_closing` True·filter 1 |
| QT-S3-06 | failed | alive | stopped | False | 0 | timer 비활성 유지, 경고 코드, 재 close 뒤 True·1 |
| QT-S3-07 | failed | destroyed | active | False | 0 | — |
| QT-S3-08 | failed | destroyed | stopped | False | 0 | — |

분모 대조: 시험의 `QT_S3_CASES` key 8개와 표의 ID 8개가 일치한다. 누락·중복·구성 불가는 0이다. 생성기 없이 표를 직접 열거했다.

## 5. 제품 변경과 추가 시험

제품 변경(`src/recoryn/ui/main.py`, 기존 관용구 `a11y.alive` 사용, 새 import 없음):

- `operation.success`: `done(result)` 뒤의 `_update_controls()`·`_drain_power()`를 `a11y.alive(self)`일 때만 실행한다.
- `operation.failure`: bookkeeping 뒤 창이 파괴됐으면 return한다. 파괴된 창에는 경고와 컨트롤이 없다.
- `closeEvent.closed`: `timer.stop()`은 `a11y.alive(self.timer)`, `self.close()`는 `a11y.alive(self)`일 때만 부른다. `removeNativeEventFilter`와 `_closing=True`는 항상 실행한다.

살아 있는 창에서는 모든 조건이 참이라 순서와 효과가 같다.

추가 node(유닛·매개변수화, ui 표지): `tests/ui/test_desktop_ui.py::test_close_completion_never_touches_a_destroyed_window[QT-S3-01]`~`[QT-S3-08]`, 8행.

기존 시험 대응:

- **01 근방**: `tests/ui/test_desktop_ui.py::test_ui_has_no_implicit_device_start_and_keyboard_actions`(성공·살아 있음·timer active)와 `tests/integration/test_desktop_independent.py`의 `finish_window`(`_closing and not busy` 대기). timer 정지와 filter 제거는 단언하지 않는다.
- **05 근방**: `tests/integration/test_desktop_independent.py::test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling`(실패·살아 있음, `not _closing`).
- **03·04·07·08**: 기존 대응이 없다. 자연 발생은 a11y 모듈의 비단언 stderr뿐이었다.

살아 있는 창 4행은 기존 시험의 복제가 아니라 R4 회귀 oracle다. 과잉 보호(mutant M5)를 검출한다.

## 6. 독립 oracle

- 기대값은 R1~R4와 BASE의 살아 있는 창 동작에서 손으로 썼다. `main.py`의 조건식을 import하거나 재계산하지 않는다.
- 예외는 `sys.excepthook` monkeypatch 기록으로 관측한다. PySide queued slot 예외가 가는 경로이며 pytest capture 모드와 무관하다.
- filter 제거는 `QApplication.removeNativeEventFilter` spy로 센다. spy는 실제 제거도 수행한다.
- 파괴는 `shiboken6.isValid(window)`·`isValid(timer)`가 False임을 사전 단언한다. 이 단언이 실패하면 시험 구성 오류이며 제품 결과로 세지 않는다.
- 순서는 sleep 없이 결정적이다. control pool 소멸자가 shutdown 완료를 기다리므로 `sendPostedEvents(DeferredDelete)`가 반환하면 완료는 queued 상태로만 남는다.
- seed는 없다(결정적 8행). 시간 상한은 `settle`의 5초다.

## 7. 실제 관측

진단 사본(`build/priv-qtimer-s3/tree*`, CRLF):

- BASE 제품 + 신규 시험: 03·04 FAIL(QTimer), 07·08 FAIL(QLabel), 01·02·05·06 PASS → **4/8 FAIL**. 모두 목표 단언 `reported == []`에서 실패했고 setup·import 오류는 0이다.
- 후보 제품 + 신규 시험: **8/8 PASS**.
- 자연 재현 3-node(trace_tab_between_links → trace_bridge → trace_busy_selection): BASE 5/5 재현, 후보 0/5.
- `tests/ui/test_basis_a11y_ui.py` 모듈 `-s`: BASE 1254 passed·traceback 1, 후보 1254 passed·traceback 0.

검증 사본(`git archive cf1e561` + 후보, LF·CRLF 각각, `-s -W error::ResourceWarning`):

| 모듈 | BASE 제품 + 신규 시험 (LF / CRLF) | 후보 (LF / CRLF) |
| --- | --- | --- |
| `tests/ui/test_desktop_ui.py` | 16 수집, 12 PASS·4 FAIL / 같음. 03·04 QTimer, 07·08 QLabel, 모두 `reported == []`(196행) | 16 PASS / 16 PASS. 신규 8행 PASS |
| `tests/ui/test_basis_a11y_ui.py` (`-s`) | 1254 PASS, stderr의 `Internal C++ object` traceback 1 (LF만 실행) | 1254 PASS, traceback 0 / 같음 |
| `tests/ui/test_secret_lifetime_ui.py` | 미실행 | 131 PASS / 131 PASS, traceback 0 |
| `tests/integration/test_desktop_independent.py` | 미실행 | 29 PASS / 29 PASS, traceback 0 |

정적 검사: 두 코드 파일의 `ruff check`·`ruff format --check`는 LF·CRLF 사본 모두 PASS다. LF 사본의 `MYPYPATH=src python -m mypy src/recoryn scripts packaging`는 100 source files에서 오류 0이다.

## 8. mutation

수정본 `main.py`(LF sha256 `47dc60f4…`와 같은 내용)에 명명한 결함을 하나씩 넣고 신규 8행만 실행했다. 원본 workspace는 바꾸지 않았다.

| mutant | 결함 | 실패 행 | 판정 |
| --- | --- | --- | --- |
| M1 | `closed`의 `timer.stop()` 비보호 | 03·04 (QTimer already deleted) | KILLED |
| M2 | `success` 꼬리 비보호 | 03·04 (QPushButton already deleted) | KILLED |
| M3 | `failure` 비보호 | 07·08 (QLabel already deleted) | KILLED |
| M4 | 창 파괴 시 `closed` 조기 return | 03·04 (`_closing` False) | KILLED |
| M5 | `closed`가 timer를 정지하지 않음 | 01 (`timer.isActive()`) | KILLED |
| M6 | `self.close()` 비보호 | 03·04 (MainWindow already deleted) | KILLED |

6/6 KILLED이고 모두 목표 단언에서 잡혔다. SURVIVED·INVALID·EQUIVALENT는 0이다. 일부 mutant의 결과이며 전체 mutation coverage가 아니다.

## 9. 미검증·한계

- 전체 suite, coverage, 원격 CI, Python 3.11은 실행하지 않았다(venv는 3.13).
- 제품 `run()`에서 shutdown 도중 창이 파괴되는 자연 경로는 확인하지 못했다. exec가 반환되면 이벤트가 전달되지 않으므로 노출은 주로 시험 harness 쪽이다.
- 파괴 방식은 대표 1개만 정식 행이다(X2). 중첩 루프 경로는 probe로만 확인했다. 종료가 아닌 operation 도중의 파괴(X3)는 미검증이다.
- 실패 종료 뒤 창이 파괴되면 native filter가 남는다. R3 정책상 기대값이며 callback은 `_closing_requested`에서 즉시 return하지만 잔여 누수다.
- `tests/ui/test_basis_a11y_ui.py`의 trace_bridge 시험이 `_closing`을 기다리지 않는 점(다른 15곳과 다름)은 이 단위에서 고치지 않은 관측으로 남긴다.
