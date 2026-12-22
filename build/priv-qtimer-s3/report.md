REVIEW_READY — PRIV-QTIMER-S3 / 종료 완료 callback이 파괴된 창에 접근하는 문제의 수정 후보 3파일. BASE cf1e561에서 신규 8행은 BASE 4 FAIL→후보 8 PASS이고, LF·CRLF 사본 모듈 검증은 PASS다. 비작성자 독립 검토를 기다린다

# PRIV-QTIMER-S3 후보 보고

- 작성자: **rcy-claude04**(root). 진단과 후보는 D07에 따라 root 하위 에이전트가 준비했다. root는 저장 전에 후보 3파일의 bytes·CR 0·sha256과 junit 11개의 합계, a11y stderr trace 수를 직접 대조했다. 이 보고는 작성자 쪽 증거이며 단독 최종 승인이 아니다.
- 기준 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. HEAD는 시작과 종료에 같다.
- 입력: `diagnosis.md`(a1d0a758…), `case-space-draft.md`(2f2c4a24…), `prototype-main.diff`, `prototype-test.diff`, `mutants.json`.
- 쓰기는 `build/priv-qtimer-s3/`의 candidate/, verify/, apply_candidate.py, 이 보고서뿐이다. repo src/tests/docs 수정, Git 쓰기, herdr, 네트워크, 실음성·모델·유료 호출은 모두 0이다. 보류 untracked 4파일은 건드리지 않았다.

## 1. 후보 파일 (LF, CR 0)

| repo 경로 | LF bytes | LF sha256 | BASE LF sha256 |
| --- | --- | --- | --- |
| `src/recoryn/ui/main.py` | 69012 | `47dc60f4bf0c06271aa2c9f80da95467715bf6220bfabba4027ed51a8643cb40` | `194d6ae983b1e415665657ec619ec94ae2684aa6e10ea09e0192bd20877a6d64`(68527 B) |
| `tests/ui/test_desktop_ui.py` | 8596 | `36d37b17ac42204ebd324af49a0295ca7e1a7d85120dda1db5621ea6a3133bd9` | `6315d1013bfbeceeea4132096f174a17d737b88bb8acda38c85c3d8a8932a24a`(4823 B) |
| `docs/testing/priv-qtimer-s3-cases.md`(신규) | 11191 | `31e7e60dead1f506169c76f0abd71b285b84e0777e425d2aad707414b14c4a9b` | — |

생성기 `apply_candidate.py`(138ef0ba…)는 `git show cf1e561:<path>`의 LF bytes를 읽는다. CR이 없음과 BASE sha256을 단언한 뒤 정확히 1회 치환만 적용한다(main.py 2건, 시험 1건 append, patch 미사용). 다시 만든 unified diff는 두 prototype diff와 byte 단위로 같다.

## 2. 변경 표

| 파일 | 위치(BASE) | 변경 | 이유 |
| --- | --- | --- | --- |
| main.py | operation.success 469~470 | `_update_controls()`·`_drain_power()`를 `if a11y.alive(self):` 안으로 옮김 | 파괴된 창의 위젯 접근 차단(M2) |
| main.py | operation.failure의 bookkeeping 뒤 | `if not a11y.alive(self): return` | 파괴된 QLabel의 `warning.setText` 차단(QT-S3-07/08) |
| main.py | closeEvent.closed 1482 | `a11y.alive(self.timer)`일 때만 `timer.stop()` | 관측된 "QTimer already deleted"의 직접 원인 |
| main.py | closed 끝 | `a11y.alive(self)`일 때만 `self.close()` | 파괴된 MainWindow 접근 차단(M6) |
| main.py | closed | `removeNativeEventFilter`·`_closing=True`는 무조건 실행 | 예외로 건너뛰던 앱 filter 제거를 보장하고 종료를 기록(M4가 검출) |
| test_desktop_ui.py | 파일 끝 | 손 oracle `QT_S3_CASES` 8행과 `test_close_completion_never_touches_a_destroyed_window[QT-S3-01..08]` | {finished, failed} × {살아 있는 창, 파괴된 창} × {timer active, stopped} 전수. 창 파괴는 `deleteLater` + `sendPostedEvents(DeferredDelete)`로 결정적으로 만들고 sleep은 쓰지 않음 |
| priv-qtimer-s3-cases.md | 신규 | 경우의 수 문서 | case-space.md 필수 항목, 분모 8, mutation, 미검증 |

제품 쪽 새 import는 0이다. 살아 있는 창에서는 조건이 모두 참이므로 동작이 같다. 대안 (a)~(d)는 diagnosis.md §3에 있다.

원인(diagnosis.md):
- `tests/ui/test_basis_a11y_ui.py`의 trace_bridge 시험은 `close()` 직후 `_closing`을 기다리지 않고 `deleteLater()`한다.
- 다음 시험의 실제 `QMessageBox.question` 중첩 루프가 지연 삭제를 queued `finished`보다 먼저 처리한다.
- 그 뒤 `success`→`closed`의 `self.timer.stop()`이 이미 삭제된 QTimer에 접근한다.
- 연결 대상이 receiver 없는 Python closure라서 창이 파괴돼도 queued 호출이 폐기되지 않는다.

## 3. 실행 결과

사본은 `verify/make_trees.py`가 `git archive cf1e561`로 만들었다.
- lf: 후보. `.py`가 모두 LF다.
- crlf: Windows CI처럼 `.py`가 모두 CRLF이고 bare LF는 0이다.
- base-lf·base-crlf: BASE main.py에 신규 시험만 넣었다.

실행 조건은 `pytest -q -s -p no:cacheprovider -W error::ResourceWarning`이다. `PYTHONPATH`는 사본 src, TEMP는 C: 아래이고, offscreen에서 동시에 최대 2개를 모듈 단위로 돌렸다. root가 junit에서 직접 다시 센 값이다.

| run | 모듈 | 수집 | fail+err | stderr C++ trace |
| --- | --- | ---: | ---: | ---: |
| lf-desktop / crlf-desktop | tests/ui/test_desktop_ui.py | 16 / 16 | 0 / 0 | 0 / 0 |
| lf-a11y / crlf-a11y | tests/ui/test_basis_a11y_ui.py | 1254 / 1254 | 0 / 0 | 0 / 0 |
| lf-secret / crlf-secret | tests/ui/test_secret_lifetime_ui.py | 131 / 131 | 0 / 0 | 0 / 0 |
| lf-independent / crlf-independent | tests/integration/test_desktop_independent.py | 29 / 29 | 0 / 0 | 0 / 0 |
| base-lf-desktop / base-crlf-desktop (red) | tests/ui/test_desktop_ui.py | 16 / 16 | 4 / 4 | 0 / 0 |
| base-lf-a11y (대조) | tests/ui/test_basis_a11y_ui.py | 1254 | 0 | **1** |

합계:
- 후보 8 run은 수집 2860, FAIL 0이다.
- BASE 3 run은 수집 1286, FAIL 8이다(예상).
- BASE의 신규 8행은 01·02·05·06이 PASS다. 03·04는 QTimer, 07·08은 QLabel "already deleted"로 목표 단언 `assert reported == []`에서 FAIL했다.
- a11y 대조에서 BASE stderr에는 진단과 같은 trace 1건이 있다(427 B). 후보 stderr는 0 B다. 검출기가 결함을 잡는다는 것을 먼저 확인한 뒤의 0이다.

증거는 `verify/runs/*.xml`, `*.stdout.log`, `*.stderr.log`, `verify/runs/results.json`, `verify/run_tests.out`이다.

## 4. 정적 검사

다음 세 검사는 모두 오류 0이다.
- ruff `check --no-cache`: 두 코드 파일 lf·crlf, All checks passed
- `format --no-cache --check`: 2 files already formatted ×2
- mypy: `python -m mypy src/recoryn scripts packaging`(lf, CI 범위), Success 100 source files

## 5. mutation(진단 단계, `mutants.json`)

후보와 같은 내용의 수정본에 결함을 하나씩 넣고 신규 8행을 돌렸다.

| mutant | 결함 | 실패 행 |
| --- | --- | --- |
| M1 | timer 비보호 | 03·04 |
| M2 | success 꼬리 비보호 | 03·04 |
| M3 | failure 비보호 | 07·08 |
| M4 | 파괴 시 closed 조기 return | 03·04 |
| M5 | timer 정지 누락 | 01 |
| M6 | `self.close()` 비보호 | 03·04 |

6/6 KILLED이고 모두 목표 단언에서 잡혔다. 일부 mutant이며 전체 mutation coverage가 아니다. 이번에는 재실행하지 않았다.

## 6. 범위와 충돌

- 3파일은 U2 정확 23(FIX-R16 포함 예정 범위) 밖이고, TEST-G16S-AUDIT-01의 2파일 밖이다. 보류 untracked 4파일과도 무관하다.
- 배정표 행은 U2가 그 파일을 갖고 있으므로 통합 때 오케스트레이터가 정한다. 공개는 U2 뒤가 원칙이다(next-wave 규칙).
- 신규 시험이 Library와 `ledger.close`를 쓰므로, U2가 먼저 들어가면 8행을 그 기준에서 다시 실행한다.
- PLANNED G16b와 GS-P01(R2-O1)도 ui/main.py를 바꾼다. 이 단위 뒤에 직렬로 들어간다.

## 7. 결정: a11y 시험 위생 보강은 제외하고 관측으로 기록

`test_basis_a11y_ui.py` ~1580(trace_bridge)의 finally는 `_closing`을 기다리지 않고 `deleteLater`하며, `with Library`를 shutdown 전에 빠져나간다. BASE에서 `close()` 직후 `deleteLater`하는 16곳 가운데 이곳만 그렇다. 이 단위의 목적은 제품 경계 결함이므로 보강은 넣지 않는다. 후보에서는 이 순서가 그대로여도 trace가 0이다. 별도 단위로 할지는 다음 배정에서 정한다(관측 PRIV-QTIMER-OBS-01).

## 8. 미검증

- 실행하지 않음: 전체 suite, 전체 coverage, 원격 CI, Python 3.11
- 재현하지 못함: 제품 `run()`의 자연 경로(shutdown 도중 창 파괴)
- 실행하지 않은 `recoryn.ui.main` import 모듈: ui 15개, integration 4개
- 대표 범위만 다룬 항목
  - 창 파괴 방식은 대표 1개만 다뤘다(X2).
  - 종료가 아닌 작업 도중의 파괴(X3)는 다루지 않았다.
- 잔여 누수: 실패 종료 뒤 창이 파괴되면 filter가 남는다. R3 기대값이다.
- mutation은 인용만 하고 이번에 재실행하지 않았다.
