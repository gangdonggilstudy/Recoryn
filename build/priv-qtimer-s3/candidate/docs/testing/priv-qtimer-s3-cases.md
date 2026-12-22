# PRIV-QTIMER-S3 종료 완료와 파괴된 창의 경우의 수

상태: **후보 r2 / 비작성자 문서 검토 r1(`build/priv-qtimer-s3/docs-review-p8-r1.md`, CHANGES_REQUESTED) 반영, 재검토 전**. r1 2026-12-22, r2 2026-12-23, 작성 rcy-claude04(root). 진단, 후보, r2 문서 수정은 D07에 따라 root 하위 에이전트가 준비했다. 기준 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 변경 파일은 `src/recoryn/ui/main.py`, `tests/ui/test_desktop_ui.py`, 이 문서다. 아래 수치는 `build/priv-qtimer-s3/`의 사본 실행 결과이며 전체 suite·coverage·CI 결과가 아니다. 따로 적지 않은 행 번호는 후보 파일(`main.py` LF 69012 B, 시험 LF 8596 B) 기준이다.

## 1. 요구사항과 위험

관측된 결함: 종료 요청의 shutdown이 창 소유 control pool에서 도는 동안 창이 `deleteLater`로 파괴되면, 뒤늦게 전달된 queued `finished`가 `operation.success`(BASE 468행) → `closeEvent.closed`(BASE 1482행)에서 이미 삭제된 `self.timer`를 호출한다. 결과는 `sys.excepthook`가 stderr에 남기는 `RuntimeError: libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.`다. 단언 실패가 아니어서 pytest 기본 capture에서는 숨겨지고 `-s`에서만 보인다.

자연 발생은 다음 3-node를 이 순서로 실행할 때 관측했다(최소 자연 재현, `diagnosis.md` §2).

```
tests/ui/test_basis_a11y_ui.py::test_trace_tab_between_links_survives_a_poll_and_names_are_present
tests/ui/test_basis_a11y_ui.py::test_trace_bridge_names_the_real_window_policy_control_only
tests/ui/test_basis_a11y_ui.py::test_trace_busy_selection_unchanged_list_and_selected_label
```

- 첫 node는 module 범위 fixture `env`를 먼저 만드는 전제다. 그래야 둘째와 셋째 사이에 최상위 `processEvents`가 돌지 않는다.
- 둘째 node는 `_closing`을 기다리지 않고 `deleteLater`한다. 셋째 node의 실제 `QMessageBox.question` 중첩 루프가 지연 삭제를 queued 완료보다 먼저 처리한다.
- 둘째·셋째 2-node만 실행하면 재현되지 않는다(`run1-two-nodes.log`, 2 passed). 셋째 node의 `env` 생성(setup)에서 도는 최상위 `processEvents`가 `finished`를 먼저 전달하기 때문이다.

요구사항:

- **R1.** 종료 shutdown의 완료(`finished`/`failed`)가 전달될 때 창 C++ 객체가 이미 파괴됐다면, 완료 callback은 파괴된 Qt 객체(QTimer·QWidget·MainWindow)를 호출하지 않는다. `sys.excepthook` 보고는 0이다.
- **R2.** 파괴 여부와 무관하게 완료 bookkeeping은 끝난다. `busy=False`이고 `_tasks`는 비어 있다.
- **R3.** 성공 종료는 창이 파괴됐더라도 앱 단위 native power filter를 정확히 1회 제거하고 `_closing=True`를 기록한다. 실패 종료는 filter를 제거하지 않고 `_closing=False`를 유지한다. BASE의 살아 있는 창 정책과 같다.
- **R4.** 살아 있는 창의 다음 관측값은 BASE와 같다(BASE에서도 01·02·05·06 PASS, §7).
  - 성공: timer 비활성, `_closing=True`, filter 1회 제거.
  - 실패: 경고에 안전 코드 표시, timer 상태 불변, 재 close 뒤 `_closing=True`·filter 1회.
  - 성공 뒤 `closed`의 `self.close()` 호출(창 닫힘)은 이 oracle가 관측하지 않으므로 R4의 시험 범위에 넣지 않는다(§6, §9).

위험 등급은 S3이다. 비단언 stderr, 앱 filter 누수(예외로 `removeNativeEventFilter`가 건너뛰어짐), 종료 경계의 조용한 예외가 대상이다. shutdown 자체는 끝까지 실행되며 녹음·원본 데이터 영향은 관측되지 않았다.

## 2. 인자, 동치류, 경계

| 인자 | 동치류 (대표) | 경계와 근거 |
| --- | --- | --- |
| D1 shutdown 결과 | `finished` / `failed` | Task가 내는 두 완료 신호의 전부다. 실패 대표는 shutdown의 마지막 단계 `self.ledger.close()`(1503행)를 실제로 실행한 뒤 1회만 `RuntimeError`를 내는 fixture다(시험 177~186행). 즉 자원 정리는 끝났고 완료 신호만 `failed`인 경우의 대표다. 중간 단계 실패로 뒤 자원이 남는 부분 실패는 같은 동치류라는 근거가 없어 X6으로 뺐다 |
| D2 완료 전달 시점의 창 | `alive` / `destroyed` | 경계는 DeferredDelete 처리(d)와 queued 완료 전달(c)의 선후다(§2.1). 대표는 `deleteLater` + `QApplication.sendPostedEvents(None, DeferredDelete)`(시험 190·193행)다. 자연 경로와의 대응은 두 범위에서만 실행으로 확인했다. bare 중첩 `QEventLoop`는 mechanism probe의 성공·timer stopped 1조합이고, 실제 `QMessageBox.question` 중첩 루프는 §1의 자연 재현(성공 완료)이다. 나머지 파괴 방식은 X2다 |
| D3 close 요청 시점의 timer | `active`(제품 기본, 209행 `start(250)`) / `stopped`(대부분 시험) | BASE에서 timer 정지는 `closed`의 첫 C++ 접근이다(BASE 1482행). 살아 있는 창에서는 기대 결과가 갈린다 |

### 2.1 경쟁 순서

사건 단위는 다음 넷이다.

- `a` close 요청: `closeEvent`가 `self.operation(shutdown, closed)`(1505행)로 shutdown을 창 소유 control pool에 넘긴다(`operation`의 `pool.start`, 487행).
- `w` worker thread에서 shutdown이 끝나고 완료 신호(`finished`/`failed`)를 queued로 게시한다.
- `d` GUI thread의 DeferredDelete 처리, 즉 `~MainWindow`다. 자식 control pool의 소멸자가 shutdown 완료를 기다린 뒤 QTimer와 위젯이 삭제된다(`diagnosis.md` §1 4번, §4).
- `c` GUI thread의 queued 완료 전달, 즉 `success`/`failure`와 그 뒤의 `closed`다.

happens-before는 a→w, a→d(시험은 close 뒤 `deleteLater`, 187·190행), w→c다. d와 c 사이에는 관계가 없다.

순서 축약: w가 d 시작 전에 끝나든 d의 pool 대기 중에 끝나든, d가 반환한 시점의 관측 상태(shutdown 완료, c 미전달)는 같다고 보고 w의 위치는 따로 세지 않는다. 근거는 두 실행의 BASE 결과가 같다는 점이다. probe는 d 전에 `window.pool.waitForDone(5000)`(`probe/test_zz_mechanism_probe.py` 38행)으로 w를 끝내고, 신규 시험은 w의 완료 시점을 통제하지 않는다. 두 경우 모두 BASE에서 QTimer `already deleted`가 났다. 그래서 순서 분모는 {d, c}의 linear extension 2! = 2이고 D2의 두 값과 1:1로 대응한다.

| 순서 | D2 | 강제 방법(시험 행) | 관측(시험 행) |
| --- | --- | --- | --- |
| d→c | destroyed | 190 `deleteLater`, 193 `sendPostedEvents(None, DeferredDelete)`, 194 `isValid` False 사전 단언, 그 뒤 195 `settle` | 196~198 |
| c→d | alive | 195 `settle`로 c를 전달한 뒤 207 `deleteLater`, 208 `sendPostedEvents`, 209 `processEvents` | 199~206, 파괴 뒤 210 `reported == []` |

이미 handoff된 shutdown은 두 순서 모두에서 끝까지 실행된다. 후보에서 8행 모두 197행 `not window._tasks`가 PASS이므로 c가 전달됐고, c는 w 뒤에만 온다. 실패 행은 fixture의 `real_close()`(181행) 뒤에 실패한다. d 실행 도중 c가 전달되는 순서는 구성하지 않았다(X5).

## 3. 제약, 제외, 분모

Ω = D1×D2×D3, |Ω| = 2·2·2 = **8**이다. 모든 조합을 구성할 수 있으므로 F = Ω, |F| = **8**이다. 제품이 거부해야 할 입력을 F에서 제거하지 않았다.

분모 밖 제외와 사유(모두 독립 검토 대상):

- **X1** 창은 살아 있고 timer만 삭제됨: 구성 불가가 아니라 제품 도달 경로가 없어서 범위에서 뺐다. 후보 `main.py`에서 `self.timer`는 207행 `QTimer(self)`로 창의 자식이 되고, 그 밖에는 208·209·1487·1488행에만 나온다(삭제 호출 없음). 시험 fixture로 timer만 삭제하는 구성은 가능할 것으로 보나 실행하지 않았다. 후보 `closed`의 `a11y.alive(self.timer)`(1487행)는 창과 따로 timer의 생존만 보므로 이 상태에서도 `timer.stop()`을 건너뛰는 분기다. 이는 코드 읽기이며 시험하지 않았다.
- **X2** 파괴 방식의 세분(`shiboken6.delete`, GC, 그 밖의 중첩 루프): D2 대표와 같은 상태(queued 완료보다 `~MainWindow`가 먼저 실행)로 수렴한다고 추정해 D2의 한 동치류로 묶는다. 실행으로 확인한 범위는 D2 칸의 두 경로(probe의 bare 중첩 `QEventLoop`, 자연 재현의 `QMessageBox.question`)뿐이고 둘 다 성공 완료다. `shiboken6.delete`·GC와 실패 완료의 자연 경로는 미검증이다.
- **X3** 종료가 아닌 다른 `operation` 도중의 창 파괴: closeEvent가 busy를 거절하므로 사용자 경로로 도달하지 않는다. 관측되지 않았고 범위 밖 잔여 위험이다.
- **X4** shutdown이 끝나지 않는 경우(무기한 대기): r1은 "기존 ACK 계약의 범위"로 뺐지만 근거 계약을 연결하지 못했다. 제외 근거로 쓰지 않고 §9 잔여 위험으로 옮겼다.
- **X5** d 실행 도중 c 전달: 구성하지 않았다. 관측한 파괴 실행(BASE red 03·04·07·08, probe 중첩 루프, 자연 재현)에서는 모두 d가 끝난 뒤 c가 전달됐다. 근거는 `already deleted` 예외와 probe log의 `window-destroyed` → `excepthook` 순서다.
- **X6** 부분 실패(shutdown 중간 단계가 실패해 뒤 자원이 닫히지 않음): D1 실패 대표와 같은 동치류라는 근거가 없다.
  - 살아 있는 창은 기존 node `tests/integration/test_desktop_independent.py::test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling`이 다룬다. `model_panel.shutdown`이 `StateConflict("MODEL_DOWNLOAD_ACK_PENDING")`을 내서 `ai_bridge.close`가 불리지 않고, 재 close(`finish_window`)로 마저 닫는다.
  - 후보 LF·CRLF 사본에서 이 node는 PASS다(`verify/runs/lf-independent.xml`·`crlf-independent.xml`, 각 29 PASS).
  - 파괴된 창의 부분 실패는 구성하지 않았다(§9).

## 4. 사례 표 (유일 ID, 손으로 쓴 기대값)

모든 행의 공통 기대는 excepthook 보고 0, `busy=False`, `_tasks` 비어 있음이다. 순서는 destroyed 행이 d→c, alive 행이 c→d다(§2.1).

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

- `operation.success`: `done(result)` 뒤의 `_update_controls()`·`_drain_power()`를 `a11y.alive(self)`일 때만 실행한다(469~471행).
- `operation.failure`: `_tasks`·`busy`만 정리한 뒤 창이 파괴됐으면 return한다(476~477행). `_capture_request` 해제, 경고, 컨트롤 갱신은 건너뛴다. 파괴된 창에는 경고와 컨트롤이 없다.
- `closeEvent.closed`: `timer.stop()`은 `a11y.alive(self.timer)`(1487행), `self.close()`는 `a11y.alive(self)`(1493행)일 때만 부른다. `removeNativeEventFilter`와 `_closing=True`는 항상 실행한다(1491·1492행).

살아 있는 창에서는 모든 조건이 참이라 순서와 효과가 같다.

추가 node는 `tests/ui/test_desktop_ui.py::test_close_completion_never_touches_a_destroyed_window[QT-S3-01]`~`[QT-S3-08]`, 8행이며 ui 표지를 단다. 계층은 유닛·매개변수화(8행 결정표)와 동시성(§2.1의 두 순서를 호출 순서로 강제)이다.

기존 시험 대응(`tests/integration/test_desktop_independent.py`의 행 번호는 BASE 사본 `verify/lf` 기준):

- **01 근방**(성공·살아 있음·timer active)
  - `tests/ui/test_desktop_ui.py::test_ui_has_no_implicit_device_start_and_keyboard_actions`
  - helper `finish_window`(325~327행, `close()` 뒤 `_closing and not busy` 대기)를 쓰는 `tests/integration/test_desktop_independent.py::test_control_task_is_nonblocking_and_delivers_completion_on_gui_thread`, `::test_normal_native_status_is_not_presented_as_capture_failure`
  - timer 정지와 filter 제거는 단언하지 않는다.
- **02 근방**(성공·살아 있음·timer stopped): 같은 파일에서 `window.timer.stop()` 뒤 `finish_window`를 쓰는 node다.
  - `::test_b21_recording_stop_is_independent_of_held_ai_preparation`
  - `::test_b21_meter_zeroes_when_last_track_snapshot_is_released`
  - `::test_b21_power_notice_serializes_capture_ack_and_requires_new_epoch`
  - `::test_b21_delete_keeps_pending_capture_handle_then_clears_stale_polling`
  - `::test_b21_delete_pending_reader_is_visible_as_pending_not_silent_disappearance`
  - 역시 timer 정지와 filter 제거는 단언하지 않는다.
- **05 근방**: `tests/integration/test_desktop_independent.py::test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling`(실패·살아 있음·timer active, `not _closing`). 이 node의 실패는 부분 실패다(X6).
- **03·04·07·08**: 기존 대응이 없다. 자연 발생은 a11y 모듈의 비단언 stderr뿐이었다.

살아 있는 창 4행은 기존 시험의 복제가 아니라 R4 회귀 oracle다. 과잉 보호(mutant M5)를 검출한다. 범위는 §1 R4와 같고 `self.close()` 호출은 들어 있지 않다.

## 6. 독립 oracle

- 기대값은 R1~R4와 BASE의 살아 있는 창 동작에서 손으로 썼다. `main.py`의 조건식을 import하거나 재계산하지 않는다.
- 예외는 `sys.excepthook` monkeypatch 기록으로 관측한다. PySide queued slot 예외가 가는 경로이며 pytest capture 모드와 무관하다.
- filter 제거는 `QApplication.removeNativeEventFilter` spy로 센다. spy는 실제 제거도 수행한다.
- 파괴는 `shiboken6.isValid(window)`·`isValid(timer)`가 False임을 사전 단언한다(194행). 이 단언이 실패하면 시험 구성 오류이며 제품 결과로 세지 않는다.
- 순서는 호출 순서로 강제한다(§2.1). 파괴 행은 `settle` 전에 `sendPostedEvents(None, DeferredDelete)`(193행)를 불러 d→c를 만든다. 살아 있는 행은 `settle`(195행) 뒤에 파괴해(207~209행) c→d를 만든다. 결과는 sleep 길이나 scheduler 선택에 의존하지 않는다. `settle`(26~32행)의 `time.sleep(0.001)`은 완료 전달을 기다리는 1 ms 폴링 간격이다.
- 관측 범위: 살아 있는 행은 창을 `show()`하지 않는다. 단언하는 것은 `isValid(window)`(200행), `timer.isActive()`(201행), 실패 경고(203행), 재 close 뒤 `_closing`·filter 1(206행)이다. 성공 뒤 `closed`의 `self.close()`(1494행) 호출은 관측하지 않으며, M1~M6에도 이 호출을 지운 mutant가 없다.
- seed는 없다(결정적 8행). 시험 code의 시간 상한은 `settle`의 5초 deadline(27행)이며 busy 폴링 구간에만 적용된다. 파괴 행의 `sendPostedEvents` 안에서 `~MainWindow`와 control pool 소멸자가 shutdown 완료를 기다리는 시간에는 시험 code의 상한이 없다(§9).
- 사본 실행의 외부 상한은 subprocess timeout뿐이다(`verify/run_tests.py` 1200초, `probe/mutants.py` 280초). `pyproject.toml` 47행 `faulthandler_timeout = 600`(사본 `verify/lf/pyproject.toml`)은 traceback 출력 설정이며 시험을 끝내지 않는다.

## 7. 실제 관측

진단 사본(`build/priv-qtimer-s3/tree`·`tree-red`·`tree-green`):

- EOL은 섞여 있다.
  - `main.py`는 세 사본 모두 CRLF다.
  - 시험 파일은 `tree`가 BASE 그대로 CRLF 133줄이다. `tree-red`·`tree-green`은 8729 B로, 앞 133줄 CRLF와 추가 77줄 bare LF가 섞여 있다.
  - LF로 맞춘 내용은 후보·BASE와 같다. 시험은 `36d37b17…`, `tree-green`의 `main.py`는 `47dc60f4…`, `tree-red`의 `main.py`는 BASE `194d6ae9…`다.
  - 순수 CRLF 판정은 아래 검증 사본 `verify/crlf`(시험 8806 B·CRLF 210줄, `main.py` 70528 B·CRLF 1516줄)로만 한다.
- BASE 제품 + 신규 시험: 03·04 FAIL(QTimer), 07·08 FAIL(QLabel), 01·02·05·06 PASS → **4/8 FAIL**. 모두 목표 단언 `reported == []`에서 실패했고 setup·import 오류는 0이다.
- 후보 제품 + 신규 시험: **8/8 PASS**.
- 자연 재현(§1의 3-node): BASE(`tree`) 5/5 재현, 수정본(`tree-green`) 0/5(`natural-repeat.log`). 둘째·셋째 2-node는 재현되지 않았다(`run1-two-nodes.log`).
- `tests/ui/test_basis_a11y_ui.py` 모듈 `-s`: BASE 1254 passed·traceback 1, 후보 1254 passed·traceback 0.

검증 사본(`verify/make_trees.py`가 `git archive cf1e561` + 후보로 만든 LF·CRLF 사본). 실행은 `verify/run_tests.py`의 `-q -s -p no:cacheprovider -W error::ResourceWarning`, offscreen, 동시 최대 2개다.

| 모듈 | BASE 제품 + 신규 시험 (LF / CRLF) | 후보 (LF / CRLF) |
| --- | --- | --- |
| `tests/ui/test_desktop_ui.py` | 16 수집, 12 PASS·4 FAIL / 같음. 03·04 QTimer, 07·08 QLabel, 모두 `reported == []`(196행) | 16 PASS / 16 PASS. 신규 8행 PASS |
| `tests/ui/test_basis_a11y_ui.py` (`-s`) | 1254 PASS, stderr의 `Internal C++ object` traceback 1 (LF만 실행) | 1254 PASS, traceback 0 / 같음 |
| `tests/ui/test_secret_lifetime_ui.py` | 미실행 | 131 PASS / 131 PASS, traceback 0 |
| `tests/integration/test_desktop_independent.py` | 미실행 | 29 PASS / 29 PASS, traceback 0 |

정적 검사: 두 코드 파일의 `ruff check`·`ruff format --check`는 LF·CRLF 사본 모두 PASS다. LF 사본의 `MYPYPATH=src python -m mypy src/recoryn scripts packaging`는 100 source files에서 오류 0이다.

## 8. mutation

진단 단계에 수정본에 명명한 결함을 하나씩 넣고 신규 8행만 실행했다. 원본 workspace와 인덱스는 바꾸지 않았다.

- 소스: 진단 사본 `tree-green/src/recoryn/ui/main.py`(CRLF 1516줄, 70528 B). LF로 바꾼 sha256은 후보와 같은 `47dc60f4bf0c06271aa2c9f80da95467715bf6220bfabba4027ed51a8643cb40`이다.
- harness: `build/priv-qtimer-s3/probe/mutants.py`(sha256 `ebd8a1a6f76f3f8f02a109289c4328c46dea8baaaa684be0056e32bf35305069`).
  - 치환 대상이 소스에 정확히 1회 있음을 단언한다.
  - 사본 `tree-mut`의 `main.py`만 바꿔 실행하고, 끝나면 수정본으로 되돌린다.
- 변이 실행 명령(cwd `tree-mut`, venv Python):

  ```
  python -m pytest -q -p no:cacheprovider --basetemp <TEMP>\mut-<mutant> --junitxml=<unit>/mutant-<mutant>.xml -k test_close_completion_never_touches_a_destroyed_window tests/ui/test_desktop_ui.py
  ```

- `<unit>`은 harness 인자 `build/priv-qtimer-s3`이고 `<TEMP>`는 아래 `TEMP`다.
- 환경: `QT_QPA_PLATFORM=offscreen`, `PYTHONPATH=tree-mut/src`, `TEMP`·`TMP`=`C:\Users\gangd\AppData\Local\Temp\priv-qtimer-s3`, subprocess timeout 280초다. `-s`와 `-W error::ResourceWarning`은 쓰지 않았다. 예외는 excepthook 기록으로 관측하므로 capture 모드와 무관하다(§6).
- 정상본 대조: 진단 단계의 수정본 실행 `green.log`·`green.xml`에서 같은 8행이 8 passed·8 deselected다. 이 실행의 정확한 명령 인자는 증거에 남아 있지 않다. 후보 단계의 정상본 실행은 `verify/run_tests.py` 명령으로 LF·CRLF 사본 16 PASS다(§7).
- 실행 횟수와 사본: harness가 mutant마다 1회 실행했고 후보 단계에서는 재실행하지 않았다. `tree-mut`은 harness가 만들지 않고 전제하는 사본이며 지금 증거 폴더에 없다. 그래서 `tree-mut`의 `main.py` 밖 내용은 다시 확인할 수 없다. 실패 위치 행 번호(196·197·201)는 후보 시험 파일의 해당 단언 행과 같다.
- 결과: `mutants.json`(sha256 `2397f4d4ad90dec77616a9608679afa05145226b3086297531d09b5217e0ab2c`)과 mutant별 junit `mutant-<mutant>.xml` 6개다. 모두 returncode 1, 수집 8, errors 0이다.

| mutant | 결함 | 실패 행(시험 단언 행) | 판정 |
| --- | --- | --- | --- |
| M1 `M1-closed-timer-unguarded` | `closed`의 `timer.stop()` 비보호 | 03·04, 196행(QTimer already deleted) | KILLED |
| M2 `M2-success-tail-unguarded` | `success` 꼬리 비보호 | 03·04, 196행(QPushButton already deleted) | KILLED |
| M3 `M3-failure-unguarded` | `failure`의 파괴 검사 제거 | 07·08, 196행(QLabel already deleted) | KILLED |
| M4 `M4-closed-early-return-when-destroyed` | 창 파괴 시 `closed` 조기 return | 03·04, 197행(`_closing` False) | KILLED |
| M5 `M5-closed-never-stops-timer` | `closed`가 timer를 정지하지 않음 | 01, 201행(`timer.isActive()`) | KILLED |
| M6 `M6-closed-close-unguarded` | `self.close()` 비보호 | 03·04, 196행(MainWindow already deleted) | KILLED |

6/6 KILLED이고 모두 목표 단언에서 잡혔다. SURVIVED·INVALID·EQUIVALENT는 0이다. 일부 mutant의 결과이며 전체 mutation coverage가 아니다. 살아 있는 창의 `self.close()` 호출을 지운 mutant는 이 집합에 없다(§6).

## 9. 미검증·한계

- 전체 suite, coverage, 원격 CI, Python 3.11은 실행하지 않았다(venv는 3.13).
- 제품 `run()`에서 shutdown 도중 창이 파괴되는 자연 경로는 확인하지 못했다. exec가 반환되면 이벤트가 전달되지 않으므로 노출은 주로 시험 harness 쪽이다.
- 살아 있는 창의 창 닫힘: 성공 뒤 `closed`의 `self.close()`(1494행) 호출은 신규 시험이 고정하지 않는다(§6). 시험 보강 여부는 시험 code 검토와 오케스트레이터 결정에 넘긴다.
- 파괴 방식과 자연 경로의 대응은 D2 칸의 두 범위만 실행으로 확인했다(X2). 종료가 아닌 operation 도중의 파괴(X3)와 d 도중 c 전달(X5)은 미검증이다.
- shutdown 미완료(X4): shutdown이 끝나지 않으면 파괴 행의 `sendPostedEvents` 안에서 control pool 소멸자가 계속 기다리고, 그동안 GUI thread가 돌아오지 않는다(코드 경로 추론, 미실행). 시험 code에는 이 대기의 상한이 없다(§6).
- 파괴된 창의 부분 실패(X6): 후보 `failure`는 bookkeeping 뒤 return한다(476~477행). 파괴된 창은 재 close를 받을 수 없으므로 남은 자원을 닫을 재시도 경로가 없을 수 있다(코드 읽기 추정, 미검증). BASE도 이 경우 `warning.setText`에서 예외가 났으므로(red 07·08) 재시도 경로가 없었다고 본다.
- 실패 종료 뒤 창이 파괴돼도 native filter를 유지하는 것은 R3의 의도된 정책이다(07·08이 제거 0을 고정한다). callback은 `_closing_requested`에서 즉시 return하고, 창 wrapper가 회수되면 Qt의 `~QAbstractNativeEventFilter`가 앱에서 자동 제거한다고 본다(Qt 문서 근거의 추정, 검토 probe `filter_ref_probe.json`에서 gc 뒤 filter·holder 회수 관측). 정책을 바꾸려면 07·08 기대를 다시 판정한다(검토 PQS3-R-01).
- mutation은 진단 단계의 1회 결과를 인용했고, 실행 사본 `tree-mut`은 남아 있지 않다(§8).
- **PRIV-QTIMER-OBS-01**: `tests/ui/test_basis_a11y_ui.py`의 trace_bridge 시험이 `_closing`을 기다리지 않는 점(다른 15곳과 다름)은 이 단위에서 고치지 않은 관측으로 남긴다. 이 수정 뒤에는 이 위생 문제를 드러내던 stderr traceback이 0이 되어 검출 신호가 사라지므로, 배정표 후속 항목으로 추적한다(검토 PQS3-R-02).
