# GS-P03b 경우의 수(코드 전 봉인본) — CLI·오디오 export 회귀, 시험만

상태: **코드 전 봉인본**. 작성 rcy-claude-p9(w5:p9, root 배정 r46). 자기 최종 승인은 0이다. 행은 모두 계획이고 실행 집합 E는 0이다.

## 0. 기준

- **계약.** GS-P03 계약 r4 단위 b(`build/gs-p03-contract/r4/contract.md` §5 C-B1~C-B5, `cases.md` b.1~b.5, 52행)와 root 판정 `decisions-r5.json`("contract r4 is the accepted basis", "unit_b may start now")이다.
- **BASE.** main `e76cf56`이다. 단위 b가 읽는 파일 `src/recoryn/cli.py`·`src/recoryn/ui/main.py`·`src/recoryn/storage/library.py`·`src/recoryn/app/recording.py`·`tests/ui/conftest.py`는 `9b7ad0a`와 bytes가 같다(`git diff --quiet`). `cli.py`는 `ddbb909`와도 같다.
- **행 번호(HEAD 재고정, 계약 C:22 요구).**

  | 대상 | 위치 |
  | --- | --- |
  | `_default_root` | `cli.py:21-23` |
  | parser default | `cli.py:40` |
  | `_output_directory` UNC 검사 | `cli.py:193` |
  | 링크 거부 | `cli.py:204` |
  | `mkdir(exist_ok=False)` | `cli.py:208` |
  | `_export` 첫 호출 `get_session` | `cli.py:216` |
  | `check_management_history` | `cli.py:412` |
  | `unfinished_sessions` | `cli.py:416` |
  | `list_sessions` | `cli.py:424` |
  | `finalize_unfinished` | `cli.py:427` |
  | `recover_session` | `cli.py:438` |
  | `delete_session` | `cli.py:444` |
  | KBI | `cli.py:461` |
  | payload | `cli.py:466` |
  | `export_selected` | `ui/main.py:1011`(`ddbb909`의 `:985`에서 +26) |
  | `time_ns` 폴더 이름 | `ui/main.py:1018` |
  | `_export` 호출 | `ui/main.py:1023` |
  | `run` | `ui/main.py:1534` |
  | `Library(data, defer_history=True)` | `ui/main.py:1539` |
  | `create_session` | `app/recording.py:112` |
  | UI 격리 | `tests/ui/conftest.py:18-35` |

- **제품 변경 0.** 공개 때 52행 모두 HEAD에서 PASS여야 한다(`push-units.md:45`).
- **선행.** G-P09b 착수 전에 공개한다(계약 §5.1, decisions-r3·r5). 공개 시점 확인은 root가 한다.

## 1. 파일(계약 §5.1)

| 파일 | 행 |
| --- | --- |
| 신규 `tests/e2e/test_gsp03b_cli_output.py` | CR CLI 3, CE 41, RE CLI 5 = 49 |
| 신규 `tests/ui/test_gsp03b_output_ui.py` | CR GUI 2, RE-02 1 = 3. `tests/ui/conftest.py` 격리를 받고, `USERPROFILE`·`HOME`도 tmp로 patch한다 |
| 신규 `docs/testing/gs-p03b-cli-output-cases.md` | 이 경우의 수와 게이트 결과 |

## 2. 가족과 분모(계약 r4 cases b.1 그대로)

| 가족 | 분할 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| CR 기본 root | CLI {설정, 없음, 빈 문자열} 3 + GUI {설정, 없음} 2 | e2e 3, ui 2 | 5 / 0 |
| CE 잡히는 예외 | 명령 8 × 예외 5 + KBI 1 | e2e | 41 / 0 |
| RE 오디오 반복·거부 | CLI 두 대상, GUI 두 번, 같은 대상, UNC, junction 조상, 빈 기존 디렉터리 | e2e 5, ui 1 | 6 / 0 |
| 합계 | | | **52 / 0** |

**ID.**
- `GSP03B-CR-01`~`05`
- `GSP03B-CE-<명령>-<예외>`. 명령은 `EXPORT`·`SIMULATE`·`INSPECT`·`LIST`·`LISTU`·`FINALIZE`·`RECOVER`·`DELETE`이고, 예외는 `VALUE`·`RUNTIME`·`OS`·`SQLITE`·`KEY`다.
- `GSP03B-CE-KBI`
- `GSP03B-RE-01`~`06`

**CE 주입 지점**(클래스 메서드 monkeypatch, 행마다 새 빈 Library, session id `"s1"`).

| 명령 | argv(`--root <tmp>/lib` 뒤) | 주입 지점 |
| --- | --- | --- |
| EXPORT | `export s1 --output <tmp>/out` | `Library.get_session`(`cli.py:216`) |
| SIMULATE | `simulate --seconds 0.05` | `Library.create_session`(`recording.py:112`) |
| INSPECT | `inspect s1` | `Library.get_session` |
| LIST | `list` | `Library.list_sessions` |
| LISTU | `list --unfinished` | `Library.unfinished_sessions` |
| FINALIZE | `finalize s1` | `Library.finalize_unfinished` |
| RECOVER | `recover s1` | `Library.recover_session` |
| DELETE | `delete s1` | `Library.delete_session` |
| KBI | `list` | `Library.check_management_history`에 `KeyboardInterrupt(canary)` |

## 3. 기대(손 oracle, 계약 r4 cases b.2)

- **CR.**
  - CR-01: `LOCALAPPDATA=<tmp>\LAD` → `cli._default_root() == <tmp>\LAD\Recoryn`, parser 기본값도 같다.
  - CR-02: `LOCALAPPDATA` 없음, `USERPROFILE`=`HOME`=`<tmp>\home` → `<tmp>\home\.local\share\recoryn`.
  - CR-03: `LOCALAPPDATA=""` → CR-02와 같다.
  - CR-04: GUI, `LOCALAPPDATA=<tmp>\LAD` → `Library` spy가 `<tmp>\LAD\Recoryn`과 `defer_history=True`를 받는다.
  - CR-05: GUI, `LOCALAPPDATA` 없음(conftest 값을 지움) + 홈 patch → `<tmp>\home\Recoryn`.
  - 모든 행에서 기대 경로·홈 아래 생성은 0이다. GUI는 spy의 sentinel 예외로 창 생성 전에 멈춘다.
- **CE(40).**
  - 공통: 종료 1, stdout JSON 한 줄, `message == "Operation failed; media preserved"`
  - `error`: VALUE→`"ValueError"`, RUNTIME→`"RuntimeError"`, OS→`"OSError"`, SQLITE→`"Error"`, KEY→`"KeyError"`
  - 키 집합:
    - LISTU·FINALIZE·RECOVER는 `{"error","code","message"}`이고, `code`는 KEY면 `"NOT_FOUND"`, 그 밖은 `"STORAGE_ERROR"`다.
    - 그 밖은 `{"error","message"}`다.
  - stdout·stderr에 canary·`Traceback`·root 절대 경로(원문과 JSON escape)가 0이다. 주입 지점 호출은 1회 이상이다.
  - EXPORT: `<tmp>/out` 생성 0
  - DELETE: 원본 미디어 불변
- **CE-KBI.** stdout `{"error": "INTERRUPTED", "recovery_available": true}`, 종료 130, canary 0이다.
- **RE.** 행마다 in-process `cli.main(["--root", <lib>, "simulate", "--seconds", "0.02"])`로 확정 세션 1개를 만든다.
  - **사상**은 "`export.json`을 뺀 모든 파일의 (상대 경로 → sha256)"이다. `export.json`은 parse 결과로 비교하고, 뺄 비결정 키는 HEAD에서 0이다.
  - RE-01: 두 새 대상의 사상과 `export.json` parse가 같다. 원본 미디어(`audio.pcm`·`blocks.jsonl`) bytes가 불변이다.
  - RE-02(ui): `getExistingDirectory` → `<tmp>/exports`. `main.py`의 `time.time_ns`만 두 손 값으로 주입한다(모듈 `time` 대리 객체). 폴더 `Recoryn-<sid12>-<t1>`·`-<t2>`가 생기고 두 사상과 parse가 같다. 표시 문구는 단언하지 않는다.
  - RE-03: 같은 대상 재export는 종료 1이다. 첫 결과 사상 불변, 출력에 root·대상 경로·`Traceback` 0이다.
  - RE-04: `--output \\srv\share\out`이면 종료 1, `error == "ValueError"`다. `Path.lstat`·`os.lstat`·`os.stat` spy(UNC 인자면 즉시 AssertionError) 호출 0, 생성 0이다.
  - RE-05: junction(`_winapi.CreateJunction`) 조상 아래 `out`이다. **junction 대상은 라이브러리 밖 tmp 폴더**다. 종료 1, `error == "ValueError"`, 대상 아래 생성 0이다.
  - RE-06: 미리 만든 빈 `<tmp>/empty`면 종료 1, `error == "FileExistsError"`이고 디렉터리는 비어 있다.

## 4. oracle 규약

- 기대는 손 literal과 손 표다. `cli._error_code`·`_deletion_error_code`·`_REFUSAL_CODES`·`_DELETION_CODES`를 import해 기대를 만들지 않는다(시험 대상인 `_default_root`·`_parser`·`main`·`run`·`export_selected`는 부른다).
- canary는 `GSP03_CANARY C:\GSP03\secret tok-5f1e`다.
- junction은 권한 없이 만든다. symlink는 쓰지 않는다.
- 무네트워크: UNC 행은 spy로 I/O 0을 단언한다.

## 5. 필수 변이(HEAD `cli.py`, 실행 대상)

| ID | span | 결함 | 검출 행 |
| --- | --- | --- | --- |
| MB-01 | `cli.py:23` | 빈 `LOCALAPPDATA`를 설정으로 취급(`if base` → `if base is not None`) | CR-03 |
| MB-02 | `cli.py:466` | payload `message`에 `str(error)` | CE 40행 |
| MB-04 | `cli.py:208` | `exist_ok=True` | RE-06 |
| MB-05 | `cli.py:193-194` | UNC 문자열 검사 제거 | RE-04(spy가 무네트워크로 죽임) |
| MB-07 | `cli.py:196-204` | 조상 링크·재분석 검사 제거 | RE-05 |

선택(실행하지 않음): MB-08(finalize 계열 `code` 키 제거 → CE-LISTU·FINALIZE·RECOVER 15행), MB-09(KBI payload 변경 → CE-KBI).

## 6. 게이트

- 신규 52행: HEAD LF·CRLF 모두 PASS(시험만)
- 필수 변이 5개 각 KILLED(검출 행 실행)
- 정적: ruff check·format --check(신규 2파일)
- 관련 기존 모듈 회귀: `tests/e2e/test_cli.py`·`test_cli_finalize.py`·`test_cli_pending_deletions.py`·`test_health_export.py`, `tests/integration/test_app_service.py`, `tests/ui/test_recovery_ui.py`
- 모듈마다 60초 이하가 목표다. 동시 시험 프로세스는 2개 이하다.
