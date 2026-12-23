PASS — GS-P01b(r3)+X1-TICK-FIX 정확 트리에서 test_basis_a11y_ui.py LF 1254 passed, CRLF 1254 passed, 'Internal C++ object' 0/0, 신규 모듈 LF 94+16=110 passed. 실패·오류·skip 0.

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 `summary.json` f4aefd46…다.

# GS-P01b root HEAVY 게이트 보고

- **실행자:** root(rcy-claude04)가 위임한 하위 에이전트다. 작성자 rcy-claude-p8이 아니다.
- **시각(UTC):** 2026-12-23T04:54:30Z ~ 04:57:29Z. 시험 프로세스는 한 번에 하나씩 순차 실행했다.
- **쓰기 범위:** build/gs-p01b/heavy-root/에만 썼다. 저장소 편집, git 쓰기, herdr, 네트워크는 0이다. git status --short는 시작과 종료 때 같았다.

## 실행 표

| label | tree | 결과(junit) | 'Internal C++ object' | wall s | 직전 RAM free GB / commit free GB |
|---|---|---|---|---|---|
| a11y-lf | LF | 1254 passed, failures 0, errors 0, skipped 0 (pytest 54.00s) | 0 | 55.1 | 9.694 / 7.213 |
| a11y-crlf | CRLF | 1254 passed, failures 0, errors 0, skipped 0 (pytest 50.99s) | 0 | 52.1 | 9.650 / 7.666 |
| new-lf | LF | 110 passed = test_gsp01b_safe_reads_ui 94 + test_x1_tick_isolation_ui 16 (pytest 56.53s) | 0 | 58.4 | 9.056 / 7.319 |

- **메모리 게이트:** 세 번 모두 GO였다.
- **로그 확인:**
  - "Exception ignored", "RuntimeError", "already deleted"는 0건이다.
  - Qt 경고, Traceback, warnings summary도 0건이다.
  - junit의 중복 ID는 0건이다.
- **import 출처:** 각 실행 직전에 `recoryn.ui.main.__file__`이 해당 트리의 파일임을 확인했다.

## 정확 트리 검증

- **기준 커밋:** 2b8275a46e92039b36b14e98f0fac2970866df61
  - LF 트리는 `git -c core.autocrlf=false archive`로 만들었다. tar sha256은 5bf20632…다.
  - CRLF 트리는 `git -c core.autocrlf=true archive`로 만들었다. tar sha256은 2b795f07…다.
- **overlay 순서:** X1 후보를 먼저 얹고 r3 후보를 얹었다. 그래서 r3 main.py가 X1 main.py(03105b52…)를 대체한다.
- **파일 수:** 각 트리 480개다(ls-tree 476 + 신규 4).
- **sha256:** 아래 표의 LF 원본 값은 CRLF 트리를 LF로 정규화한 값과도 같다.

| 파일 | LF 원본 | CRLF 원시 |
|---|---|---|
| src/recoryn/ui/main.py | 89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd | e16e082d56167e03… |
| tests/ui/test_gsp01b_safe_reads_ui.py | cc50dae26de73435… | e451025ec46782e4… |
| tests/ui/test_track_health_ui.py | 7517453b11610244… | 7c74c31fe05ddf8c… |
| tests/ui/test_x1_tick_isolation_ui.py | 1fe436cdfeb4a3d4… | 9656cdcd531e2455… |
| docs/testing/gs-p01b-safe-reads-cases.md | 07117f9cbeec60b9… | afb71c8a03b36880… |
| docs/testing/gs-p01-x1-tick-cases.md | a033e791b6d21c82… | 8c3e92019cec0c32… |

- **실행 환경:** .venv Python 3.13.1, PYTHONPATH=<tree>\src, TEMP는 heavy-root 안, QT_QPA_PLATFORM=offscreen, pytest 옵션 `-q -s -p no:cacheprovider --junitxml`이다.

## 한계

- 지정된 세 실행만 했다.
- 전체 스위트, 커버리지, mypy·ruff, mutation, clone 기반 CRLF QA는 하지 않았다.
- CRLF 트리는 clone checkout이 아니라 autocrlf archive에 overlay를 얹은 것이다.
- 신규 모듈은 LF에서 1회만 실행했다.
- offscreen Qt 자동 시험이므로 실장비 UI 검증을 대신하지 않는다.
