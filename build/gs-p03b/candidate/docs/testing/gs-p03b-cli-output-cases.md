# GS-P03b CLI·오디오 export 출력 회귀(시험만)

상태: **구현(시험만), 작성자 게이트 통과**. 2026-12-23, 작성 rcy-claude-p9(w5:p9, root 배정 r46). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외). 52행은 모두 실행했다(실행 집합 E = Ω = 52).

- **계약.** GS-P03 계약 r4 단위 b(`build/gs-p03-contract/r4/`)이고, root 판정 `decisions-r5.json`이 받아들였다. 경우의 수는 코드보다 먼저 봉인했다(`build/gs-p03b/case-space.md`).
- **BASE.** main `e76cf56`이다. 이 단위가 읽는 제품·fixture 파일은 `9b7ad0a`와 bytes가 같다. `cli.py`는 `ddbb909`와도 같다.
- **제품 변경은 0이다.** 모든 행은 HEAD 동작을 고정한다(`push-units.md:45`).
- **선행.** G-P09b 착수 전에 공개한다(b → c → G-P09b, decisions-r3·r5).
- **변경 파일:** 신규 `tests/e2e/test_gsp03b_cli_output.py`(49행), 신규 `tests/ui/test_gsp03b_output_ui.py`(3행), 이 문서.

## 1. 요구(계약 r4 C-B1~C-B5)

| ID | 요구 | 행 |
| --- | --- | --- |
| C-B1 | 기본 root 현행 고정. CLI는 설정·없음·빈 문자열, GUI는 설정·없음 | CR-01~05 |
| C-B2 | 잡히는 예외 5종 × 명령 8의 출력: JSON 한 줄, 손 표의 키·`error`·`code`, 종료 1, stdout·stderr canary·traceback·root 경로 0 | CE 40행 |
| C-B3 | KeyboardInterrupt: `{"error": "INTERRUPTED", "recovery_available": true}`, 종료 130 | CE-KBI |
| C-B4 | 오디오 반복 export: `export.json`을 뺀 사상이 같고 `export.json` parse가 같으며 원본 미디어가 불변 | RE-01, RE-02 |
| C-B5 | 거부 분기: 같은 대상, UNC(무네트워크 spy), junction 조상, 미리 있는 빈 디렉터리 | RE-03~06 |

**범위 밖.**
- GUI 빈 `LOCALAPPDATA`의 cwd 상대 root(DEF-P03-1): 결함을 현행 고정하지 않는다. owner는 root이고, GS-P03b 뒤 별도 단위다.
- 집합 밖 예외(catch-all): GS-P03c에 둔다.
- 4 GiB 분할: G-P10에 둔다.

## 2. 행 번호(HEAD `e76cf56`)

| 대상 | 위치 |
| --- | --- |
| `_default_root` | `src/recoryn/cli.py:21-23` |
| parser default | `:40` |
| UNC 검사 | `:193` |
| 링크 거부 | `:204` |
| `mkdir(exist_ok=False)` | `:208` |
| `_export` 첫 호출 `get_session` | `:216` |
| `check_management_history` | `:412` |
| 명령별 주입 지점 | `:416`·`:424`·`:427`·`:438`·`:444` |
| KBI | `:461` |
| payload | `:466` |
| `export_selected` | `src/recoryn/ui/main.py:1011`(계약 r4 표기 `:985`에서 +26) |
| `time_ns` | `:1018` |
| `_export` 호출 | `:1023` |
| `run` | `:1534` |
| `Library(…defer_history=True)` | `:1539` |
| `create_session` | `src/recoryn/app/recording.py:112` |
| UI 격리 | `tests/ui/conftest.py:18-35` |

## 3. 가족과 분모

| 가족 | 분할 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| CR 기본 root | CLI 3 + GUI 2 | e2e 3, ui 2 | 5 / 5 |
| CE 잡히는 예외 | 명령 8 × 예외 5 + KBI 1 | e2e | 41 / 41 |
| RE 오디오 반복·거부 | RE-01~06 | e2e 5, ui 1 | 6 / 6 |
| 합계 | | e2e 49 / ui 3 | **52 / 52** |

ID는 `GSP03B-CR-01`~`05`, `GSP03B-CE-<명령>-<예외>`(명령 `EXPORT`·`SIMULATE`·`INSPECT`·`LIST`·`LISTU`·`FINALIZE`·`RECOVER`·`DELETE`, 예외 `VALUE`·`RUNTIME`·`OS`·`SQLITE`·`KEY`), `GSP03B-CE-KBI`, `GSP03B-RE-01`~`06`이다. 모든 node ID에 이 ID가 들어간다. 수집한 52개가 계약 `case-ids.json`의 b 52개와 같다(§6).

## 4. 구동과 oracle

- **CE.** 행마다 새 빈 Library를 쓴다. 명령별 고유 호출(위 표)을 `Library` 클래스 메서드로 바꿔 canary 예외를 던진다. 호출 수 1 이상을 단언해 주입이 비지 않았음을 보인다.
  - `error`의 손 표는 다음과 같다(`sqlite3.Error.__name__`은 `"Error"`).

    | 예외 | `error` |
    | --- | --- |
    | VALUE | `"ValueError"` |
    | RUNTIME | `"RuntimeError"` |
    | OS | `"OSError"` |
    | SQLITE | `"Error"` |
    | KEY | `"KeyError"` |

  - LISTU·FINALIZE·RECOVER만 `code`를 가진다. KEY면 `NOT_FOUND`, 그 밖은 `STORAGE_ERROR`다.
  - `cli._error_code`·`_deletion_error_code`와 closed 집합은 기대를 만드는 데 import하지 않는다.
- **CR.** `cli._default_root()`와 `cli._parser().parse_args(["list"]).root`를 손 경로와 비교한다. "없음·빈 값"은 `USERPROFILE`·`HOME`을 tmp로 바꾼다. GUI는 `recoryn.ui.main.Library`를 spy로 바꿔 경로와 `defer_history=True`를 받고, sentinel 예외로 창 생성 전에 멈춘다. 기대 경로와 홈 아래 생성은 0이다.
- **RE.** 행마다 in-process `cli.main([... "simulate", "--seconds", "0.02"])`로 확정 세션을 만든다.
  - 사상은 "`export.json`을 뺀 모든 파일의 (상대 경로 → sha256)"이고, `export.json`은 parse로 비교한다(HEAD에서 뺄 비결정 키 0).
  - RE-02는 `main.py`의 `time` 모듈 이름만 대리 객체로 바꿔 `time_ns`를 두 손 값(1111, 2222)으로 준다(`main.py`의 `time_ns` 사용처는 `:1018` 하나).
  - RE-04는 `Path.lstat`·`os.lstat`·`os.stat` spy가 UNC 인자를 즉시 막는다. 정상본에서 spy 호출은 0이다.
  - RE-05의 junction 대상은 라이브러리 밖 tmp 폴더이고, 행 끝에 junction만 지운다.
- **출력 canary.** `GSP03_CANARY C:\GSP03\secret tok-5f1e`, `Traceback`, root·대상 절대 경로(원문과 JSON escape)가 stdout·stderr에 0이다.

## 5. 필수 변이(HEAD `cli.py`)

| ID | span | 결함 | 검출 행 |
| --- | --- | --- | --- |
| MB-01 | `cli.py:23` | 빈 `LOCALAPPDATA`를 설정으로 취급 | CR-03 |
| MB-02 | `cli.py:466` | payload `message`에 `str(error)` | CE 40행 |
| MB-04 | `cli.py:208` | `exist_ok=True` | RE-06 |
| MB-05 | `cli.py:193-194` | UNC 문자열 검사 제거 | RE-04 |
| MB-07 | `cli.py:196-204` | 조상 링크·재분석 검사 제거 | RE-05 |

선택(실행하지 않음): MB-08, MB-09(계약 r4 cases b.5).

## 6. 작성자 게이트 결과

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

## 7. 미검증·한계

- 실제 GUI 클릭, Windows 실장비 audio device, Python 3.11, 원격 CI는 돌리지 않았다.
- RE는 합성 녹음(simulate 0.02초)만 쓴다. 4 GiB 분할과 v2 index는 G-P10 범위다.
- G-P10·G-P09b가 `_output_directory`·`cli._export`를 바꾸면 RE·CE-EXPORT seam의 적응이 필요하다(계약 r4 §7 교차 메모).
