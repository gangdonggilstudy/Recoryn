# GS-P03c CLI catch-all

상태: **구현, 작성자 게이트 통과**. 2026-12-23, 작성 rcy-claude-p9(w5:p9, root 배정 r77). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외). 분모 10행은 모두 실행했다(실행 집합 E = Ω = 10). 보강 행 3개(X-01~03)는 분모 밖이다.

- **r2(2026-12-23).** 비작성자 검토 R1(`build/gs-p03c/review-root-r1/`, ACCEPTABLE S3 3)과 root 판정 `build/gs-p03c/decisions-r1.json`에 따라 시험과 이 문서만 고쳤다. 제품 `cli.py`는 r1과 같다. 경우의 수 증분은 `build/gs-p03c/r2/case-space-r2.md`로 먼저 봉인했다.
  - S3-1: 모든 catch-all 행에 `err == ""`
  - S3-2: 모든 catch-all 행에 caplog 단언(`exc_info`나 canary를 가진 record 0)
  - S3-3: MC-06 문구를 좁히고, 첫 인자로 함수 선택을 관측하는 보강 행 X-02·X-03을 더함
  - O-3: 시험 설계 메모(§4)
- **GS-P11b(2026-12-25, `build/gs-p11b/` 판정 r3~r5).**
  - 기본 `list`가 keyset page를 하나씩 읽어 같은 bytes를 흘려 쓴다(gs11 §21, AD-10).
  - CE-LIST-TYPE의 주입 지점이 첫 `sessions_page`로 옮겼다(시험 1줄, AD-14). 기대는 그대로다.
  - C-C1에 예외 하나, §4 주입 표의 LIST 행, §2 뒤 지금 줄 번호를 고쳤다.
  - §7의 "결과 줄과 INTERNAL_ERROR 줄이 둘 다"는 기본 `list`에서 실제로 일어난다. 기본 `list`는 `_print(result)` 대신 page마다 쓴다. 둘째 page 이후 실패면 닫히지 않은 행 줄 + 오류 줄, 완전한 목록 뒤 닫기 실패면 닫힌 목록 줄 + 오류 줄이다(r5).
- **GF-14(2026-12-25, `build/gf-14/` 판정 r1, `docs/testing/gf14-sync-root-cases.md` §8).** 라이브러리 루트 거부가 모든 명령의 lane code보다 먼저다(아래 예외 문장). CE 행은 정상 루트라 기대가 그대로다. `cli.py`·`ui/main.py` 지금 줄 번호를 GF-14 줄 이동에 맞췄다.
- **GF-10(2026-12-27, `build/c3-gf/gf10/` 판정 r7).** 새 `inventory` 명령은 아래 GF-14 예외 문장의 설계된 예외이고, 공용 try 밖이라 이 catch-all도 거치지 않는다(그 문장 끝). CE-TYPE 행은 `inventory`를 쓰지 않아 기대가 그대로다. `cli.py` 지금 줄 번호를 GF-10 줄 이동(`:69` 뒤 +18, `:199` 뒤 +23, `:505` 뒤 +32)에 맞췄다.

- **계약.** GS-P03 계약 r4 단위 c(`build/gs-p03-contract/r4/`)이고, root 판정 `decisions-r5.json`이 받아들였다(`unit_c`: b 뒤, G-P09b 전). 경우의 수는 코드보다 먼저 봉인했다(`build/gs-p03c/case-space.md`).
- **BASE.** main `8a11ecf`다. `src/recoryn/cli.py`는 sha256 `67e538bb…`이고, 마지막 변경은 `494342a`다. GS-P03b(`7a849e2`)가 main에 있다.
- **선행.** G-P09b 착수 전에 공개한다(b → c → G-P09b, decisions-r3·r5). G-P09b의 15파일 집합은 바꾸지 않는다.
- **변경 파일.**
  - `src/recoryn/cli.py`: `main`의 기존 except 바로 뒤에 `except Exception` 한 곳(+11줄)
  - 신규 `tests/e2e/test_gsp03c_cli_catch_all.py`(13 node: 분모 10 + 보강 3)
  - 이 문서

## 1. 요구(계약 r4 C-C1~C-C3)

| ID | 요구 | 행 |
| --- | --- | --- |
| C-C1 | 잡히는 5종 밖의 `Exception`을 최상위에서 잡는다. stdout은 JSON 한 줄 `{"error": "INTERNAL_ERROR", "message": "Operation failed; media preserved"}`, 종료 1, stdout·stderr의 canary·`Traceback` 0. **예외(GS-P11b AD-10):** 기본 `list`가 첫 page 뒤에 실패하면 이미 쓴 행이 닫히지 않은 줄로 오류 줄 앞에 남는다. 완전한 목록을 쓴 뒤 `Library` 닫기가 실패하면 닫힌 유효 목록 줄 뒤에 오류 줄이 온다(종료 1, gs11 X-CLI-018). 종료 코드가 0이 아니면 stdout은 불완전하다. CE-LIST-TYPE은 첫 page에서 실패하므로 한 줄 그대로다 | CE-TYPE 10 |
| C-C2 | `code` 키는 기존 닫힌 함수로 계산한다. 삭제 계열 2종은 `_deletion_error_code`, finalize·recover·`list --unfinished`는 `_error_code`, 그 밖은 키 없음. 새 code 값 0 | CE-TYPE 10(세 payload 분기 모두 키 집합 행이 있음) |
| C-C3 | `gui` 분기 제외. `KeyboardInterrupt`·`SystemExit`는 그대로다. 기존 5종 출력은 바뀌지 않는다 | GS-P03b CE 41(회귀), 보강 X-01 |

**범위 밖.**
- `gui` 분기(GD-P03-10b A, OBS-P03-5).
- try 밖 예외: argparse `SystemExit`, `from recoryn.storage import Library`(`:402`).
- 첫 인자가 닫힌 code나 identifier 문구인 집합 밖 예외는 분모 밖이다(S2-N1). r2의 보강 행 X-02·X-03이 대표 2개를 관측한다(§3, §5 MC-06).

## 2. 행 번호

| 대상 | BASE `8a11ecf` | 후보 |
| --- | --- | --- |
| `_error_code` | `src/recoryn/cli.py:108-117` | 같다 |
| `_deletion_error_code` | `:130-137` | 같다 |
| `_retry_deletion` 첫 호출 `deletion_generation` | `:142` | 같다 |
| `_simulate` → `RecordingService` | `:161` → `src/recoryn/app/recording.py:112` | 같다 |
| `_export` 첫 호출 `get_session` | `:216` | 같다 |
| `deletion` 판정 | `:404-406` | 같다 |
| 공통 preflight `check_management_history` | `:412` | 같다 |
| 명령별 고유 호출 | `:416`·`:418`·`:420`·`:424`·`:427`·`:429`·`:438`·`:444` | 같다 |
| KeyboardInterrupt | `:461-463` | 같다 |
| 잡히는 5종 | `:464-474` | 같다 |
| **catch-all** | 없음 | **`:475-485`** |

**GS-P11b 뒤 위치(main `1872e6c` + GS-P11b, 2026-12-25).** 위 표는 `8a11ecf` 기준 기록이다. `cli.py`는 다음으로 옮겼다.

- **오류 code:** `_error_code` `:236-245`, `_deletion_error_code` `:258-265`
- **명령 준비:** `_retry_deletion` 첫 호출 `:270`, `_simulate` `:289`, `_export` 첫 호출 `:344`
- **본문 앞부분:** `from recoryn.storage import Library` `:540`(§1의 `:402`), `deletion` 판정 `:543-545`, preflight `:551`
- **명령별 고유 호출:**
  - `:555`·`:557`·`:559`·`:567`·`:569`·`:578`·`:584`
  - **LIST는 `:177`**(`_stream_list`의 첫 `sessions_page`). 옛 `:424`는 없어졌다(AD-14)
- **출력과 예외 처리:** `_print(result)` `:587`(§7의 `:447`), 그 뒤 `:588-600`, KeyboardInterrupt `:601-603`, 잡히는 5종 `:604-627`(GF-14 루트 거부 분기 포함), catch-all `:628-640`

## 3. 가족과 분모

| 가족 | 분할 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| CE-TYPE 집합 밖 예외 | `main` try 안 분기 10(명령 10) × `TypeError(canary)` 1 | e2e in-process | **10 / 10** |
| 보강(분모 밖) | X-01: 공통 preflight의 `SystemExit(canary)`. X-02: LISTD에 `TypeError("DELETION_HISTORY_UNAVAILABLE")`. X-03: FINALIZE에 `TypeError("Unsafe identifier")` | e2e | 3 |

- **ID.** `GSP03C-CE-<명령>-TYPE`이다. 명령은 `EXPORT`·`SIMULATE`·`INSPECT`·`LIST`·`LISTU`·`FINALIZE`·`RECOVER`·`DELETE`·`LISTD`·`RETRY`다. 보강 행은 `GSP03C-X-01`~`03`이다.
- 모든 node ID에 이 ID가 들어간다. 수집한 CE 10개는 계약 r4 `case-ids.json`의 c 10개와 같다.
- **X-01을 둔 이유.** 이 행이 없으면 `except BaseException` 변이(MC-03)가 CE 10행과 GS-P03b 52행을 모두 통과한다. root 판정(decisions-r1 I-1)대로 분모 밖에 둔다.
- **X-02·X-03을 둔 이유(r2, S3-3).** canary 입력에서는 두 닫힌 code 함수의 결과가 같다. 첫 인자가 닫힌 code나 identifier 문구일 때만 함수 선택이 관측된다. 기대는 손 literal이다.
  - X-02: 삭제 계열 규칙상 첫 인자가 닫힌 삭제 code이면 그대로 `code`가 된다 → `DELETION_HISTORY_UNAVAILABLE`
  - X-03: finalize 계열 규칙상 `TypeError`는 `KeyError`도 `StateConflict`도 아니다 → `STORAGE_ERROR`

## 4. 구동과 oracle

- **주입.** 행마다 새 빈 Library를 쓴다. 명령별 첫 고유 호출을 `Library` 클래스 메서드 monkeypatch로 바꿔 `TypeError(canary)`를 던진다. 호출 수 1 이상을 단언해 주입이 비지 않았음을 보인다.

  | 명령 | argv(`--root <tmp>/lib` 뒤) | 주입 메서드 | payload |
  | --- | --- | --- | --- |
  | EXPORT | `export s1 --output <tmp>/out` | `get_session` | 키 없음 |
  | SIMULATE | `simulate --seconds 0.05` | `create_session` | 키 없음 |
  | INSPECT | `inspect s1` | `get_session` | 키 없음 |
  | LIST | `list` | `sessions_page`(첫 page, GS-P11b AD-14. 그 전에는 `list_sessions`) | 키 없음 |
  | LISTU | `list --unfinished` | `unfinished_sessions` | `code: STORAGE_ERROR` |
  | FINALIZE | `finalize s1` | `finalize_unfinished` | `code: STORAGE_ERROR` |
  | RECOVER | `recover s1` | `recover_session` | `code: STORAGE_ERROR` |
  | DELETE | `delete s1` | `delete_session`(앞선 `revoke_session`은 실행됨) | 키 없음 |
  | LISTD | `list --delete-pending` | `pending_deletions` | `code: STORAGE_ERROR` |
  | RETRY | `delete s1 --retry-only` | `deletion_generation` | `code: STORAGE_ERROR` |

  - **예외(GF-14, `docs/testing/gf14-sync-root-cases.md` §8):** 라이브러리 루트가 거부되면(네트워크·없는 드라이브·동기화 폴더·링크) 모든 명령이 `Library` 생성 전에 끝난다. 출력은 `{"error": "ValidationError", "message": "Operation failed; media preserved", "code": "STORAGE_ROOT_*", "hint": <고정 문구>}`이고, 동기화 폴더면 닫힌 `evidence`(K1~K4 kind)가 더해진다. 이 `code`는 lane별 code 함수보다 먼저 정해진다. 종료 1이다. CE-TYPE 행은 정상 루트를 쓰므로 기대가 바뀌지 않는다. 단 `inventory`(GF-10, 판정 `build/c3-gf/gf10/decisions-r7.json`)는 설계된 예외다: 그 분기는 공용 try 밖이라 GF-14 거부도 이 catch-all도 거치지 않는다. 루트는 자기 입장(`_safe.root_path`)으로 보아 UNC·네트워크·없는 드라이브·링크는 `{"error": "LIBRARY_ROOT_UNSAFE"}`와 종료 1이고, 동기화 폴더는 읽는다. 예상하지 못한 예외는 자기 닫힌 줄 `INTERNAL_ERROR`(종료 1)로 끝난다(`docs/testing/gf10-inventory-cases.md`).

- **기대.**
  - 종료 1
  - stdout JSON 한 줄의 parse 결과가 손 dict와 **같다**. 키 집합과 값을 한 번에 본다.
  - `cli._error_code`·`_deletion_error_code`·닫힌 집합은 기대를 만드는 데 import하지 않는다.
- **누출 0.** `capsys`로 받은 stdout·stderr에 다음이 0이다.
  - canary `GSP03_CANARY C:\GSP03\secret tok-5f1e`와 `GSP03_CANARY`
  - `Traceback`
  - root·출력 경로(원문과 JSON escape)
- **stderr 빈 문자열(r2, S3-1).** 모든 catch-all 행(CE 10, X-02·03)에서 `err == ""`다. 예외 형 이름 한 단어도 쓰지 않는다.
- **log record 0(r2, S3-2).** 같은 행들은 `caplog`을 `logging.DEBUG`로 둔다. `exc_info`를 가졌거나 메시지에 `GSP03_CANARY`가 있는 record가 0이다. pytest 로그 포착 때문에 logging 경로의 누출은 capsys에 보이지 않는다. 실제 프로세스에서는 `logging.lastResort`가 stderr에 쓴다(검토 `probe-proc/`).
- **부수.** EXPORT는 출력 디렉터리가 생기지 않는다.
- **X-01.** `pytest.raises(SystemExit)`의 예외 객체가 주입한 객체와 같다(`is`). stdout은 `""`이고, stderr에 canary·root 경로가 없다.
- **독립성.** 이 모듈은 GS-P03b 시험 모듈을 import하지 않는다. helper는 모듈 안에 다시 썼다.
- **시험 설계 메모(r2, 검토 O-3).** catch-all은 `AssertionError`도 잡는다. 그래서 `cli.main` 안에서 던지는 시험 spy는 조용해질 수 있다. spy는 호출을 **기록**하고, 단언은 `cli.main` 밖에서 한다. 이 모듈의 주입(`calls` 목록)과 GS-P03b RE-04의 `touched`가 이 형태다. `pytest.fail`은 BaseException이라 catch-all에 잡히지 않는다.

## 5. 변이(후보 `cli.py` `b3bc2a6a…`)

실행 집합은 c 모듈과 GS-P03b e2e 49 node다. r1은 c 11 + 49 = 60 node, r2는 c 13 + 49 = 62 node다. 검토 변이 R-01~R-04는 `build/gs-p03c/review-root-r1/mutants/`의 파일 그대로다.

| ID | 구분 | 결함 | r1 | r2 | r2 실패 행 |
| --- | --- | --- | --- | --- | --- |
| MB-03 | 계약 필수 | catch-all 제거(결과 bytes = BASE `cli.py`) | KILLED 10 | KILLED 12 | CE-TYPE 10, X-02·03 |
| MB-06 | 계약 필수 | payload에 `detail: str(error)` | KILLED 10 | KILLED 12 | CE-TYPE 10, X-02·03 |
| MB-11 | 계약 필수 | 삭제 계열 `code` 누락 | KILLED 2 | KILLED 3 | LISTD, RETRY, X-02 |
| MB-10 | 계약 선택 | 집합 밖 예외 전부 `code` 없음 | KILLED 5 | KILLED 7 | LISTU, FINALIZE, RECOVER, LISTD, RETRY, X-02·03 |
| MC-01 | 작성자 | `traceback.print_exc()`로 stderr 출력(payload 그대로) | KILLED 10 | KILLED 12 | CE-TYPE 10, X-02·03 |
| MC-02 | 작성자 | catch-all을 5종 except 앞에 둠 | KILLED 43 | KILLED 43 | GS-P03b CE 40, RE-04·05·06 |
| MC-03 | 작성자 | `except BaseException` | KILLED 1 | KILLED 1 | X-01 |
| MC-04 | 작성자 | `error`가 예외 형 이름 | KILLED 10 | KILLED 12 | CE-TYPE 10, X-02·03 |
| MC-05 | 작성자 | 종료 코드 2 | KILLED 10 | KILLED 12 | CE-TYPE 10, X-02·03 |
| MC-06 | 작성자 | 두 code 함수를 서로 바꿈 | 생존 | **KILLED 2** | X-02, X-03(code 비교) |
| R-01 | 검토 | catch-all이 stderr에 예외 형 이름만 출력 | 생존 | **KILLED 12** | CE-TYPE 10(`err == ""`), X-02·03 |
| R-02 | 검토 | catch-all이 `logging.exception`으로 기록 | 생존 | **KILLED 12** | CE-TYPE 10, X-02·03(caplog 단언) |
| R-03 | 검토 | message에 `str(error)` | KILLED | KILLED 12 | CE-TYPE 10, X-02·03 |
| R-04 | 검토 | catch-all을 handler 사슬 맨 앞(KBI 앞)에 | KILLED | KILLED 43 | GS-P03b CE 40, RE-04·05·06(KBI는 PASS) |

- **MC-06(r2 정정, S3-3).** c 입력(canary)에서는 등가다. canary는 `_REFUSAL_CODES`·`_DELETION_CODES`·identifier 문구 어디에도 맞지 않아 두 함수 모두 `STORAGE_ERROR`다(`:108-117`, `:130-137`). 첫 인자가 닫힌 code나 identifier 문구이면 관측된다. 현재 제품의 raise 지점에서는 도달하지 않는다. 그런 문자열을 던지는 곳은 모두 ValueError 하위(`ValidationError`·`StateConflict`)라 5종 handler가 먼저 잡는다. r2에서는 X-02·X-03이 MC-06을 잡는다.
- **R-01·R-02(r2).** R-01은 `err == ""` 단언(`:99`, X 행은 `:164`)에서, R-02는 log record 단언(`:80`)에서 실패했다.
- **MC-02의 RE 3행.** 거부 분기(UNC·junction은 `ValueError`, 빈 디렉터리는 `FileExistsError`)도 `INTERNAL_ERROR`가 되어 함께 실패했다.

## 6. 작성자 게이트 결과

- **실행 tree.** `git archive 8a11ecf`의 496파일을 blob id로 대조한 사본이다. 여기에 후보 파일을 덮는다.
- **실행기.** `build/gs-p03c/work/run_tests.py`(GS-P03b 실행기에서 파생)다.
- **실행 방식.** 각 실행은 1회이고 자동 retry는 0이다. 동시 시험 프로세스는 1개다.
- **기록.** r1은 `build/gs-p03c/runs/<label>/`, r2는 `build/gs-p03c/r2/runs/<label>/`다(실행기 `build/gs-p03c/r2/work/run_tests.py`).

| 게이트 | LF | CRLF |
| --- | --- | --- |
| BASE FAIL(BASE `cli.py` + 신규 시험) | CE-TYPE 10 FAIL(모두 `TypeError: GSP03_CANARY…`가 `main` 밖으로 나감), X-01 PASS(`base-lf`) | — |
| r2 BASE FAIL(BASE `cli.py` + r2 시험) | CE-TYPE 10과 X-02·03 FAIL, X-01 PASS(`r2/runs/base-lf`) | — |
| r2 신규 모듈 + GS-P03b 2모듈 | 65/65(`r2/runs/cand-cb-lf`) | 65/65(`r2/runs/cand-cb-crlf`) |
| r2 같은 묶음, `1366de2`(공개 대기 사슬 맨 위)에서 교차 | 65/65(`r2/runs/x1366-cb-lf`) | — |
| 신규 모듈(후보) | 11/11(`cand-c-lf`) | 관련 모듈 실행에 포함 |
| 관련 모듈 11개(신규, GS-P03b 2, e2e CLI 5, integration 2, unit 1) | 541/541(339초, `cand-rel-lf`) | 541/541(345초, `cand-rel-crlf`) |
| GS-P03b 관련 추가 2모듈(`tests/integration/test_app_service.py`, `tests/ui/test_recovery_ui.py`) | 45/45(`cand-extra-lf`) | — |
| 정적(tree 안): ruff check·format(변경 2파일), mypy(설정 87파일) | PASS | PASS |
| r2 정적(tree 안 + CI 범위) | PASS(`r2/runs/static-lf`) | — |
| 정적(CI 범위): ruff check·format(`src tests scripts packaging`, 249파일), `mypy src/recoryn scripts packaging`(100파일) | PASS | PASS |

- 관련 모듈 11개: `tests/e2e/test_gsp03c_cli_catch_all.py`, `tests/e2e/test_gsp03b_cli_output.py`, `tests/ui/test_gsp03b_output_ui.py`, `tests/e2e/test_cli.py`, `test_cli_finalize.py`, `test_cli_pending_deletions.py`, `test_health_export.py`, `test_recording_control.py`, `tests/integration/test_network_boundary.py`, `test_unfinished_recovery.py`, `tests/unit/test_unfinished_sessions.py`
- **시간.** 신규 모듈은 약 1초다.

## 7. 미검증·한계

- 실제 SDK·OS가 내는 집합 밖 예외 문자열은 재현하지 않았다. canary로 대신했다.
- `_print(result)`(`:447`) 뒤 줄(`:448-460`)에서 예외가 나면 결과 줄과 INTERNAL_ERROR 줄이 둘 다 나올 수 있다. 현재 결과 형에서는 도달하지 않는다고 읽었다([추론]). 행으로 고정하지 않았다.
- Python 3.11, 원격 CI, 실장비는 돌리지 않았다.
- **교차 메모(계약 r4 §7).** G-P09b가 `cli._export`를 reader 수명에 연결하면 CE-EXPORT-TYPE의 `get_session` seam(`:216`)이 그 단위의 회귀다. G-P10이 `cli.py`를 나누면 이 10행의 주입 지점을 적응한다.
