실행 tree는 `git archive e76cf56`의 480파일을 blob id로 대조한 사본이다. 여기에 신규 시험 2파일을 덮었다(482파일). 이 문서는 실행 tree에 넣지 않았다. 실행기는 `build/gs-p03b/work/run_tests.py`다. 각 실행은 1회이고 자동 retry는 0이다. 기록은 `build/gs-p03b/runs/<label>/`다. 1차 실행 기록은 `runs-v1/`이고 import 순서 수정 전 bytes다.

| 게이트 | LF | CRLF |
| --- | --- | --- |
| 신규 52행(e2e `47dadc87…` + ui `39393d70…`) | 52/52(5.7초, `g-new-lf`) | 52/52(5.2초, `g-new-crlf`) |
| 수집 ID | 계약 r4 `case-ids.json`의 b 52개와 같다. 초과·누락·skip 0 | — |
| 관련 기존 6모듈(`tests/e2e/test_cli.py`·`test_cli_finalize.py`·`test_cli_pending_deletions.py`·`test_health_export.py`, `tests/integration/test_app_service.py`, `tests/ui/test_recovery_ui.py`) | 110/110(23.7초) | 110/110(23.7초) |
| 정적(tree 안, 신규 2파일) | ruff check PASS, ruff format --check PASS | — |

**필수 변이**(HEAD `cli.py` `67e538bb…`, `build/gs-p03b/work/mutants/`, 각 신규 52행)

| ID | 결과 | 검출 행 |
| --- | --- | --- |
| MB-01 | KILLED 1 | CR-03 |
| MB-02 | KILLED 40 | CE 40행(canary·message) |
| MB-04 | KILLED 1 | RE-06(변이에서 export가 성공해 종료 0) |
| MB-05 | KILLED 1 | RE-04(spy가 UNC `lstat`을 막음, 무네트워크) |
| MB-07 | KILLED 1 | RE-05(변이에서 junction 대상 아래로 export 성공) |

- **ruff import 분류(작성 중 발견).** 후보 폴더 위치에서 돌린 ruff는 `tests.e2e…`를 third-party로 분류했다. 실제 tree 안에서는 first-party로 분류한다. 그래서 import 순서는 tree 안 ruff 기준으로 맞췄다. 최종 bytes는 tree 안에서 check·format 모두 PASS다.
- **시간.** 신규 두 모듈은 합쳐 약 5초다(60초 목표 안).
