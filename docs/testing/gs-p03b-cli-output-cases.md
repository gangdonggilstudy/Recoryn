# GS-P03b CLI·오디오 export 출력 회귀(시험만)

상태: **구현(시험만), 작성자 게이트 통과**. 2026-12-23, 작성 rcy-claude-p9(w5:p9, root 배정 r46). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외). 52행은 모두 실행했다(실행 집합 E = Ω = 52).

- **r2(2026-12-23).** 비작성자 검토 r1(`build/gs-p03b/review-root-r1/`, ACCEPTABLE S3 5)과 root 판정 `decisions-r1.json`에 따라 시험의 oracle을 보강했다. 행 수·ID·제품은 그대로다.
- **GS-P11b(2026-12-25, `build/gs-p11b/` 판정 r3~r5).** 기본 `list`가 keyset page를 하나씩 읽어 같은 bytes를 흘려 쓴다(gs11 §21, AD-10). 그래서 CE-LIST 행의 주입 지점이 `list_sessions`에서 첫 `sessions_page`로 옮겼다(시험 1줄, AD-14). 기대는 그대로다. C-B2·C-B3에 예외를 적고(r5: 닫기 실패, Ctrl+C), §2 뒤에 지금 줄 번호를 더했다.
- **GF-14(2026-12-25, `build/gf-14/` 판정 r1, `docs/testing/gf14-sync-root-cases.md` §8).** 라이브러리 루트 거부가 모든 명령의 lane code보다 먼저다(아래 예외 문장). CE 행은 정상 루트라 기대가 그대로다. `cli.py`·`ui/main.py` 지금 줄 번호를 GF-14 줄 이동에 맞췄다.
- **GF-10(2026-12-27, `build/c3-gf/gf10/` 판정 r7).** 새 `inventory` 명령은 아래 GF-14 예외 문장의 설계된 예외다(그 문장 끝). CE 행은 `inventory`를 쓰지 않아 기대가 그대로다. `cli.py` 지금 줄 번호를 GF-10 줄 이동(`:69` 뒤 +18, `:199` 뒤 +23, `:505` 뒤 +32)에 맞췄다.

- **계약.** GS-P03 계약 r4 단위 b(`build/gs-p03-contract/r4/`)이고, root 판정 `decisions-r5.json`이 받아들였다. 경우의 수는 코드보다 먼저 봉인했다(`build/gs-p03b/case-space.md`).
- **BASE.** main `e76cf56`이다. 이 단위가 읽는 제품·fixture 파일은 `9b7ad0a`와 bytes가 같다. `cli.py`는 `ddbb909`와도 같다.
- **제품 변경은 0이다.** 모든 행은 HEAD 동작을 고정한다(`push-units.md:45`).
- **선행.** G-P09b 착수 전에 공개한다(b → c → G-P09b, decisions-r3·r5).
- **변경 파일:** 신규 `tests/e2e/test_gsp03b_cli_output.py`(49행), 신규 `tests/ui/test_gsp03b_output_ui.py`(3행), 이 문서.

## 1. 요구(계약 r4 C-B1~C-B5)

| ID | 요구 | 행 |
| --- | --- | --- |
| C-B1 | 기본 root 현행 고정. CLI는 설정·없음·빈 문자열, GUI는 설정·없음 | CR-01~05 |
| C-B2 | 잡히는 예외 5종 × 명령 8의 출력: JSON 한 줄, 손 표의 키·`error`·`code`, 종료 1, stdout·stderr canary·traceback·root 경로 0. **예외(GS-P11b AD-10):** 기본 `list`가 첫 page 뒤에 실패하면 이미 쓴 행이 닫히지 않은 줄로 오류 줄 앞에 남는다. 완전한 목록을 쓴 뒤 `Library` 닫기가 실패하면 닫힌 유효 목록 줄 뒤에 오류 줄이 온다(종료 1, gs11 X-CLI-018). 종료 코드가 0이 아니면 stdout은 불완전하다. CE-LIST는 첫 page에서 실패하므로 한 줄 그대로이고, 둘째 page 실패는 gs11 X-CLI-015가 본다 | CE 40행 |
| C-B3 | KeyboardInterrupt: `{"error": "INTERRUPTED", "recovery_available": true}`, 종료 130. **예외(GS-P11b AD-10):** 기본 `list`가 첫 page 뒤에 Ctrl+C를 받으면 이미 쓴 행이 닫히지 않은 줄로 INTERRUPTED 줄 앞에 남는다(종료 130, gs11 X-CLI-017). CE-KBI는 목록 전 preflight에서 멈추므로 한 줄 그대로다 | CE-KBI |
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

**GS-P11b 뒤 위치(main `1872e6c` + GS-P11b, 2026-12-25).** 위 표는 `e76cf56` 기준 기록이다. GS-P11b가 `cli.py`·`ui/main.py`를 바꿔 다음으로 옮겼다.

- `cli.py`:
  - 그대로: `_default_root` `:21-23`, parser default `:40`
  - 옮김: UNC 검사 `:321`, 링크 거부 `:332`, `mkdir` `:336`, `_export` 첫 호출 `:344`, `check_management_history` `:551`, KBI `:601`, payload `:606`
- 명령별 주입 지점(위 표의 행):
  - LISTU `:555`, FINALIZE `:567`, RECOVER `:578`, DELETE `:584`
  - **LIST는 `:177`**(`_stream_list`의 첫 `sessions_page`)다. 옛 `:424`의 `list_sessions` 호출은 없어졌다(AD-14)
- `ui/main.py`: `export_selected` `:1388`, `time_ns` `:1395`, `_export` 호출 `:1400`, `run` `:2076`, `Library(…defer_history=True)` `:2080`(GF-14 공개 때 root가 공개 부모 `c049ba0f` 위 병합본 `ui/main.py`로 다시 맞춤, 후보 r2 줄은 `:1331`·`:1338`·`:1343`·`:1959`·`:1963`)
  - 위 표의 `:1011`~`:1539`는 `1872e6c`에서도 이미 맞지 않았다. 그때는 `:1203`·`:1210`·`:1215`·`:1825`·`:1828`이었다
- 이 단위가 바꾸지 않은 `app/recording.py`·`tests/ui/conftest.py` 참조는 다시 보지 않았다.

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
  - **예외(GF-14, `docs/testing/gf14-sync-root-cases.md` §8):** 라이브러리 루트가 거부되면(네트워크·없는 드라이브·동기화 폴더·링크) 모든 명령이 `Library` 생성 전에 끝난다. 출력은 `{"error": "ValidationError", "message": "Operation failed; media preserved", "code": "STORAGE_ROOT_*", "hint": <고정 문구>}`이고, 동기화 폴더면 닫힌 `evidence`(K1~K4 kind)가 더해진다. 이 `code`는 lane별 code 함수보다 먼저 정해진다. 종료 1이다. CE 행은 정상 루트를 쓰므로 기대가 바뀌지 않는다. 단 `inventory`(GF-10, 판정 `build/c3-gf/gf10/decisions-r7.json`)는 설계된 예외다: `Library`를 만들지 않고 공용 try보다 먼저 자기 입장(`_safe.root_path`)으로 루트를 보므로 UNC·네트워크·없는 드라이브·링크는 `{"error": "LIBRARY_ROOT_UNSAFE"}`와 종료 1로 끝나고, 동기화 폴더는 거부하지 않고 읽는다(읽기 전용, `docs/testing/gf10-inventory-cases.md`).
  - `cli._error_code`·`_deletion_error_code`와 closed 집합은 기대를 만드는 데 import하지 않는다.
  - **CE-DELETE의 원본 미디어.** 5행 모두 `media(root) == {}`를 단언한다. 이 단언은 의도적으로 공허하다. 행마다 새 빈 Library를 쓰고, 주입이 `delete_session` 호출 자체에서 예외를 던지기 때문이다. 오류 출력 계약(C-B2)은 미디어가 있는지와 무관하다. 미디어가 있을 때의 삭제 보존은 기존 삭제 시험의 범위다.
- **CR.** `cli._default_root()`와 `cli._parser().parse_args(["list"]).root`를 손 경로와 비교한다. "없음·빈 값"은 `USERPROFILE`·`HOME`을 tmp로 바꾼다. GUI는 `recoryn.ui.main.Library`를 spy로 바꿔 경로와 `defer_history=True`를 받고, sentinel 예외로 창 생성 전에 멈춘다. 기대 경로와 홈 아래 생성은 0이다.
- **RE.** 행마다 in-process `cli.main([... "simulate", "--seconds", "0.02"])`로 확정 세션을 만든다.
  - 출력은 `run()`이 stdout과 stderr를 함께 받아(`(code, out, err)`) `out + err` 전체를 점검한다. 점검 경로에는 root와 사용자 지정 경로가 모두 들어간다. RE-01은 각 대상, RE-03은 대상, RE-04는 UNC 문자열, RE-05는 junction 대상·`link`·`link/out`, RE-06은 빈 폴더다.
  - 원본 미디어(`audio.pcm`·`blocks.jsonl` hash)는 RE-01·RE-02에서 실행 전후가 같고, 전 값이 비지 않았음을 먼저 단언한다.
  - 사상은 "`export.json`을 뺀 모든 파일의 (상대 경로 → sha256)"이고, `export.json`은 parse로 비교한다(HEAD에서 뺄 비결정 키 0).
  - RE-02는 `main.py`의 `time` 모듈 이름만 대리 객체로 바꿔 `time_ns`를 두 손 값(1111, 2222)으로 준다(`main.py`의 `time_ns` 사용처는 `:1018` 하나).
  - RE-04는 `Path.lstat`·`os.lstat`·`os.stat`·`os.mkdir` spy가 UNC 인자를 즉시 막는다(`Path.mkdir`는 `os.mkdir`을 거친다). 정상본에서 spy 호출은 0이다(`touched == []`, stat·생성 0).
  - RE-05의 junction 대상은 라이브러리 밖 tmp 폴더이고, 행 끝에 junction만 지운다.
- **출력 canary.** `GSP03_CANARY C:\GSP03\secret tok-5f1e`, `Traceback`, root·대상·사용자 지정 경로(원문과 JSON escape)가 stdout·stderr에 0이다.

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

- **실행 tree.** `git archive e76cf56`의 482파일을 blob id로 대조한 사본이다. 여기에 신규 시험 2파일을 덮으면 484파일이다. r2 실행은 이 문서도 덮었으므로 485파일이다.
- **실행기.** `build/gs-p03b/r2/work/run_tests.py`다. archive 수와 tree 수를 따로 기록한다(`archive_files`·`tree_files`).
- **실행 방식.** 각 실행은 1회이고 자동 retry는 0이다.
- **기록.** r2는 `build/gs-p03b/r2/runs/<label>/`, r1은 `build/gs-p03b/runs/`다. r1 1차 기록(import 순서 수정 전)은 `runs-v1/`이다.

| 게이트(r2 최종 bytes) | LF | CRLF |
| --- | --- | --- |
| 신규 52행(e2e `db8cfbf1…` + ui `6f6c3d4e…`) | 52/52(7.0초, `g-new-lf`) | 52/52(6.6초, `g-new-crlf`) |
| 수집 ID | 계약 r4 `case-ids.json`의 b 52개와 같다. 초과·누락·skip 0 | 같다 |
| 관련 기존 6모듈(`tests/e2e/test_cli.py`·`test_cli_finalize.py`·`test_cli_pending_deletions.py`·`test_health_export.py`, `tests/integration/test_app_service.py`, `tests/ui/test_recovery_ui.py`) | 110/110(29.4초) | r1에서 110/110(r2는 신규 모듈만 바뀜) |
| 정적(tree 안, 신규 2파일) | ruff check PASS, ruff format --check PASS | — |

**필수 변이**(HEAD `cli.py` `67e538bb…`, `build/gs-p03b/work/mutants/`, 각 신규 52행, r2 최종 bytes)

| ID | 결과 | 검출 행 |
| --- | --- | --- |
| MB-01 | KILLED 1 | CR-03 |
| MB-02 | KILLED 40 | CE 40행(canary·message) |
| MB-04 | KILLED 1 | RE-06(변이에서 export가 성공해 종료 0) |
| MB-05 | KILLED 1 | RE-04(spy가 UNC 경로 접근을 막음, 무네트워크) |
| MB-07 | KILLED 1 | RE-05(변이에서 junction 대상 아래로 export 성공) |

- **ruff import 분류(r1 작성 중 발견).** 후보 폴더 위치에서 돌린 ruff는 `tests.e2e…`를 third-party로 분류한다. 실제 tree 안에서는 first-party로 분류한다. 그래서 import 순서는 tree 안 ruff 기준이다. UI 모듈은 e2e 모듈이 tree에 있을 때만 통과하므로, 두 시험 파일은 한 commit으로 공개한다(판정 `publish`).
- **시간.** 신규 두 모듈은 합쳐 약 7초다(60초 목표 안).

## 7. 미검증·한계

- 실제 GUI 클릭, Windows 실장비 audio device, Python 3.11, 원격 CI는 돌리지 않았다.
- RE는 합성 녹음(simulate 0.02초)만 쓴다. 4 GiB 분할과 v2 index는 G-P10 범위다.
- G-P10·G-P09b가 `_output_directory`·`cli._export`를 바꾸면 RE·CE-EXPORT seam의 적응이 필요하다(계약 r4 §7 교차 메모).
- **G-P10 교차 메모(검토 R1-02 참고).** UNC 행 spy는 지금 `Path.lstat`·`os.lstat`·`os.stat`·`os.mkdir`을 막는다. `Path.resolve()`는 `nt._getfinalpathname`을 거치므로 이 spy에 걸리지 않는다. HEAD는 UNC 문자열 검사가 먼저라 영향이 없다. G-P10이 경로 처리 순서를 바꾸면 spy에 resolve 경로도 넣는다.
