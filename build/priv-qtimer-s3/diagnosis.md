REPRODUCED — 종료 shutdown이 control pool에서 도는 동안 창이 deleteLater로 파괴되면(다음 시험의 실제 QMessageBox 중첩 루프가 지연 삭제를 먼저 처리), 뒤늦게 도착한 queued `finished`가 `operation.success → closeEvent.closed`에서 이미 삭제된 `self.timer`를 호출한다.

# PRIV-QTIMER-S3 진단 (rcy-claude04 진단 하위 에이전트)

- 기준: HEAD `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 사본은 `git archive cf1e561 | tar -x`로 만든 `build/priv-qtimer-s3/tree/`이다. 이 환경은 `core.autocrlf=true`라서 사본이 CRLF로 풀렸고, 이는 Windows CI와 같은 조건이다.
- `src/recoryn/ui/main.py`의 HEAD LF blob SHA256은 `194d6ae983b1e415665657ec619ec94ae2684aa6e10ea09e0192bd20877a6d64`이다. 사본을 LF로 되돌린 값과 같다. 배정표 행의 468·1482행은 현재 HEAD에서도 그대로 맞는다. 468행은 `success`의 `done(result)`, 1482행은 `closed`의 `self.timer.stop()`이다.
- 실행 조건: venv Python 3.13, PySide6 6.12.0, pytest 9.2.0, `QT_QPA_PLATFORM=offscreen`(run2만 데스크톱 플랫폼), `TEMP`·`TMP`=`C:\Users\gangd\AppData\Local\Temp\priv-qtimer-s3`, `PYTHONPATH=<사본>\src`, pyproject `pythonpath=["src"]`. `import recoryn.ui.main`이 사본 경로를 가리키는 것을 확인했다. traceback 경로도 사본이다.
- 실행 범위: 한 번에 시험 프로세스 1개만 돌렸고 모듈·노드 단위로 한정했다. 전체 suite와 전체 coverage는 0회다. repo 파일 수정 0, Git 쓰기 0, 네트워크 0이다.

## 1. 원인 경로

1. **종료 요청** `MainWindow.closeEvent`(1460~1498): busy가 아니면 `_closing_requested=True`로 둔 뒤 `self.operation(shutdown, closed)`를 호출한다. shutdown은 `self.pool = QThreadPool(self)`, 즉 창의 자식인 control pool에서 실행된다.
2. **연결** `operation()`(454~484): `task.signals.finished.connect(success)`다. 받는 쪽이 receiver context 없는 Python closure이고, `TaskSignals`는 부모 없는 QObject다. 그래서 창이 파괴돼도 연결이 끊기지 않는다. worker가 emit한 queued 호출은 그대로 GUI thread에 전달된다.
3. **창 파괴** `tests/ui/test_basis_a11y_ui.py:1564` `test_trace_bridge_names_the_real_window_policy_control_only`의 finally 블록은 `window.close(); window.deleteLater(); app.processEvents()`다. `_closing`을 기다리지 않는다. tests/ 전체에서 `window.close()` 직후 `deleteLater`를 쓰는 16곳 중 나머지 15곳은 `_closing`을 기다린 뒤에 `deleteLater`한다. 예: test_blocked_reason_ui.py:211, test_live_ui.py:134, test_secret_lifetime_ui.py:831.
   - exec 밖(loop level 0)의 `processEvents`는 DeferredDelete를 처리하지 않는다. probe의 `after-top-level-processEvents valid=True`가 이를 보인다.
   - 그래서 이 시험이 끝날 때 창과 timer는 살아 있고, shutdown의 `finished`는 아직 전달되지 않았다.
4. **촉발** 다음 시험 `test_trace_busy_selection_unchanged_list_and_selected_label`(1585)에서 일어난다.
   - module 범위 `env`는 이미 생성돼 있어서, 그 사이에 최상위 `processEvents`가 한 번도 돌지 않는다.
   - `press(select_summary_button)`가 `Modals.question`을 거쳐 실제 `QMessageBox.question` exec를 연다. 이것이 중첩 루프(loop level 1)다.
   - 이 루프에서 앞서 level 0에 게시된 DeferredDelete가 허용된다. 게시 순서가 `finished`보다 앞이라 먼저 처리된다.
   - `~MainWindow`가 실행된다. 자식 `QThreadPool`의 소멸자가 shutdown 완료를 기다리고, 이어서 QTimer와 위젯이 삭제된다.
   - 그다음 queued `finished`가 전달된다. `success`가 `_tasks`·`busy`(Python 속성)를 정리한 뒤 `closed()`를 부르고, 첫 C++ 접근인 `self.timer.stop()`이 RuntimeError를 낸다.
5. **보고 경로** Qt slot의 예외는 `sys.excepthook`로 stderr에 출력된다. probe/hookcheck.py로 확인했다. 단언 실패가 아니며, pytest 기본 fd capture에서는 통과한 시험의 stderr가 숨겨진다. 작성자 실행은 `-s`였다(build/priv-flaky-02/child.py:70).
6. **부수 결함** 예외 때문에 `closed()`의 `removeNativeEventFilter(self._power_filter)`가 건너뛰어진다. 따라서 앱 단위 native filter가 남는다. callback은 `_closing_requested`에서 즉시 return하므로 동작 영향은 없고 누수만 생긴다.
   - `closed`만 고치면 `success`의 꼬리 `_update_controls()`가 삭제된 QPushButton을 건드린다(mutant M2).
   - 실패 완료(`failure`)는 삭제된 QLabel(`warning.setText`)을 건드린다(QT-S3-07/08 red).
7. **다른 비동기 완료** history·inventory·pending 완료(main.py 634·666·1090 부근)는 모두 `_closing_requested`를 먼저 확인한다. 정책 완료는 `a11y.alive(self.device_policy)`로 막는다(1320). 종료 작업 자신이 도는 control `operation` 완료만 이 보호가 없다.
8. **helper와 무관** settle_privacy helper와 무관하게, a11y 모듈의 시험 순서에만 의존한다. 그래서 PRIV-FLAKY-02의 HEAD helper에서도 났다.
   - 작성자 11모듈 log(`build/priv-flaky-02/modules.log`)에서 traceback 앞 점은 1356개다. 이는 nodes[1355]=trace_bridge와 nodes[1356]=trace_busy_selection 사이이며 본 분석과 일치한다.

## 2. 재현 증거 (모두 build/priv-qtimer-s3/)

| 실행 | node | 결과 |
| --- | --- | --- |
| run1-two-nodes.log | trace_bridge → trace_busy_selection | **재현 안 됨** 2 passed. 이 두 node만 돌리면 `env` 생성(setup)의 최상위 processEvents가 `finished`를 먼저 전달한다 |
| run2-three-nodes.log (데스크톱 플랫폼) | trace_tab_between_links(env 선생성) → trace_bridge → trace_busy_selection | 재현, 3 passed + stderr traceback |
| run3-three-nodes-offscreen.log | 같음, offscreen | 재현 |
| natural-repeat.log | 같은 3-node ×5 | HEAD 5/5 재현, 수정 사본 0/5 |
| a11y-tree.log / a11y-tree-green.log | `tests/ui/test_basis_a11y_ui.py` 모듈 전체 `-s` | HEAD 1254 passed·traceback 1(점 1204개 뒤, 즉 [1203] trace_bridge와 [1204] trace_busy_selection 사이) / 수정본 1254 passed·traceback 0 |
| probe-tree-red.log | probe/test_zz_mechanism_probe.py | 최상위 processEvents 대조는 오류 0. 중첩 QEventLoop는 `window-destroyed` 다음에 `excepthook: ...QTimer) already deleted.` |
| probe-tree-green.log | 같음, 수정본 | 중첩 루프에서도 오류 0, `closing=True`. 이 probe의 HEAD 결함 기대 단언 1건이 FAIL하는 것은 예상대로다 |

재현 노드(최소 자연 재현):

```
tests/ui/test_basis_a11y_ui.py::test_trace_tab_between_links_survives_a_poll_and_names_are_present
tests/ui/test_basis_a11y_ui.py::test_trace_bridge_names_the_real_window_policy_control_only
tests/ui/test_basis_a11y_ui.py::test_trace_busy_selection_unchanged_list_and_selected_label
```

정확한 stderr(run3):

```
Traceback (most recent call last):
  File "D:\project\Recoryn\build\priv-qtimer-s3\tree\src\recoryn\ui\main.py", line 468, in success
    done(result)
    ~~~~^^^^^^^^
  File "D:\project\Recoryn\build\priv-qtimer-s3\tree\src\recoryn\ui\main.py", line 1482, in closed
    self.timer.stop()
    ~~~~~~~~~~~~~~~^^
RuntimeError: libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.
```

## 3. 최소 수정 제안 (제품: src/recoryn/ui/main.py만)

전문은 `prototype-main.diff`(SHA256 `c931343c…`)에 있다. 기존 관용구 `a11y.alive`(shiboken6.isValid)를 쓰며 새 import는 없다.

- `success`: `done(result)` 뒤의 `_update_controls()`·`_drain_power()`를 `if a11y.alive(self):` 안으로 옮긴다.
- `failure`: bookkeeping 뒤에 `if not a11y.alive(self): return`을 둔다. 파괴된 창에는 경고와 컨트롤이 남아 있지 않다.
- `closed`:
  - `timer.stop()`은 `a11y.alive(self.timer)`일 때만 부른다.
  - `removeNativeEventFilter`와 `_closing=True`는 **항상** 실행한다.
  - `self.close()`는 `a11y.alive(self)`일 때만 부른다.

근거:

- 살아 있는 창에서는 모든 조건이 참이라 순서와 효과가 바이트 단위로 같다. QT-S3-01/02/05/06과 기존 모듈들이 PASS다.
- 파괴된 창에서는 C++ 접근을 하지 않는다. 그래도 앱 단위 filter는 제거하고 `_closing`을 기록한다.
- 같은 종료 경계의 실패 완료도 함께 막는다. 이는 사례 공간 행 07/08에 해당한다.

채택하지 않은 대안:

- (a) closeEvent에서 timer를 미리 정지: 종료 중 `_tick`의 동작이 바뀐다. 또 `self.close()`와 success 꼬리의 오류는 그대로 남는다.
- (b) 창 소유 QObject를 receiver context로 써서 Qt가 queued 호출을 폐기하게 함: filter 제거와 `_closing`까지 버려진다. 변경도 크다.
- (c) 시험만 수정(test_basis_a11y_ui.py:1580에 `_closing` 대기 추가): 자연 발생은 없어지지만 제품 경계 결함이 남는다. **선택적 위생 보강**으로 별도 결정할 수 있다. 이 시험은 shutdown이 끝나기 전에 `with Library`를 빠져나가는 점도 다른 15곳과 다르다.
- (d) 창이 파괴되면 모든 operation의 `done`을 생략: 범위가 넓어진다. 관측되지 않은 경로다.

## 4. 결정적 회귀 시험 (fail→pass 증명 완료)

`tests/ui/test_desktop_ui.py`에 `test_close_completion_never_touches_a_destroyed_window[QT-S3-01..08]`(8행)을 추가한다. 원문은 `probe/regression_overlay.py`, diff는 `prototype-test.diff`다.

- 파괴 조건은 `close()` 직후 `deleteLater()`와 `QApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)`로 만든다.
  - 이렇게 하면 queued 완료보다 소멸자가 먼저 돈다.
  - 소멸자는 control pool 소멸자가 shutdown을 기다리므로, sleep이나 경쟁 없이 순서가 결정적이다.
- 예외는 `sys.excepthook`를 monkeypatch해 수집한다. capture 모드와 무관하다.
- 실패 완료는 `ledger.close`가 실제로 닫은 뒤 1회만 RuntimeError를 내도록 만든다. 자원 누수가 없고 2회차 close는 정상 완료된다.

| 대상 | 결과 |
| --- | --- |
| red: HEAD 제품 + 시험 (red.log/red.xml) | **4 failed / 4 passed**. 03·04: `RuntimeError('libshiboken: Internal C++ object (PySide6.QtCore.QTimer) already deleted.')`, 07·08: `(PySide6.QtWidgets.QLabel) already deleted`. 01·02·05·06 PASS. 모두 `reported == []` 단언에서 실패했고 setup/import 오류는 0이다 |
| green: 수정 + 시험 (green.log/green.xml) | **8 passed** |
| 모듈 test_desktop_ui.py | red 4 failed/12 passed, green 16 passed (`-W error::ResourceWarning`) |
| 단일 mutant 6개 (mutants.json, probe/mutants.py) | 6/6 KILLED, 모두 목표 단언에서 잡힘. M1 timer 비보호 → 03/04 QTimer. M2 success 꼬리 비보호 → 03/04 QPushButton. M3 failure 비보호 → 07/08 QLabel. M4 파괴 시 closed 조기 return → 03/04 `_closing`. M5 timer 정지 누락 → 01 `isActive`. M6 `self.close()` 비보호 → 03/04 MainWindow |

수정본의 다른 확인(사본):

- test_basis_a11y_ui 1254 passed(traceback 0)
- tests/integration/test_desktop_independent.py 29 passed
- tests/ui/test_secret_lifetime_ui.py 131 passed(traceback 0)
- ruff check(tree-green의 두 파일) PASS
- ruff format --check(main.py, LF 시험 파일) PASS
- mypy strict는 `src/recoryn/ui/main.py` 단일 지정으로 PASS다. pyproject 설정 범위 전체는 미실행이다.

## 5. 충돌 확인

수정·시험이 건드리는 파일:

- `src/recoryn/ui/main.py`(제품)
- `tests/ui/test_desktop_ui.py`(회귀 8행)
- 문서 후보 `docs/testing/priv-qtimer-s3-cases.md`(신규, 위치는 오케스트레이터가 결정)
- 선택 (c)를 택할 때만 `tests/ui/test_basis_a11y_ui.py`

동결 집합과 대조한 결과:

- 동결 집합의 어느 파일과도 겹치지 않는다. 동결 집합은 recording.py, content/store.py, jobs/__init__.py, storage/*, test_device_policy_ui.py, g16-device-policy-cases.md, assignments.md와 spec-exact23-r15.json의 시험 12개(integration·unit·property, ui 0)다.
- 보류 untracked 4파일과도 무관하다.
- 배정표 행 갱신(assignments.md)은 동결 중이므로 오케스트레이터 통합 시점으로 미룬다.
- 참고: PLANNED 상태의 G16b도 ui/main.py를 대상으로 적고 있다. 정책 부분이라 hunk는 다르지만 순서는 조정해야 한다.

## 6. 미검증·한계

- 전체 suite, coverage, wheel, 원격 CI, Python 3.11은 미실행이다. Python 3.11은 venv가 3.13이라 돌리지 못했다.
- 제품 실행(`run()`)에서 shutdown 도중 창이 파괴되는 자연 경로는 확인하지 못했다. exec가 일찍 반환되면 이벤트가 전달되지 않으므로 노출은 주로 시험 harness 쪽이다.
- 실패 완료 후 창이 파괴되면 native filter는 남는다. 이는 HEAD에서 살아 있는 창이 실패했을 때와 같은 정책이고 무해(early return)하지만, 누수이므로 잔여로 적는다.
- `tree`·`tree-red`·`tree-green`은 증거 사본이다. `tree-red`와 `tree-green`에는 probe 시험 파일이 추가돼 있다.
