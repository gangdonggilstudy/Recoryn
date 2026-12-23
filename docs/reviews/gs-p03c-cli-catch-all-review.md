# GS-P03c CLI catch-all(계약 GS-P03 r4 단위 c) 검토

GS-P03 계약 r4의 단위 c다. `cli.py`의 기존 닫힌 처리(KeyboardInterrupt와 5종) 뒤에 `except Exception` 한 곳을 더한다. 그 밖의 예외는 traceback 대신 닫힌 JSON 한 줄(`INTERNAL_ERROR`, `Operation failed; media preserved`)과 종료 코드 1로 끝나고, 삭제·finalize·recover·`list --unfinished`에는 닫힌 code를 붙인다. 예외 형 이름, 메시지, 경로, session id, traceback은 stdout·stderr·로그 어디에도 나가지 않는다. `SystemExit`와 `GeneratorExit`는 그대로 통과한다. 행은 CE-TYPE 10(분모)과 보강 X-01~03이다.

이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: root(rcy-claude04)가 배정한 비작성자 하위 에이전트가 했다. ACCEPTABLE이고 S3 3건(stderr 빈 값 단언, 로그 누출 단언, MC-06 등가 문구)이었다. 판정 decisions-r1이 시험·문서로 고치게 했다.
- r2 재확인: 작성자 r2(cli.py는 r1과 같음)를 다른 비작성자 하위 에이전트가 main f1e08bf에서 다시 확인했다. RECHECK_PASS이고, 검토 변이 R-01·R-02와 MC-06이 이제 잡힌다.
- 작성자 rcy-claude-p9는 GS-P03 계약 r2~r4와 GS-P03b의 작성자이기도 하다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 원격 CI는 이 commit에서 다시 돈다.

- R1 원문: 원 파일 `build/gs-p03c/review-root-r1/report.md`, raw SHA256 `e5b5155f02dfffc6c8b65d5c239ac6788aa931dc62c905c75fdbed6465540b84`.
- r2 재확인 원문: 원 파일 `build/gs-p03c/r2-recheck-root/report.md`, raw SHA256 `7c3177472bff3a61adcca78ed2b0b0e14f94e64394dba17e08292ea7777b1b39`.
- 작성자 증거: `build/gs-p03c/report.md` `d5718a76b77c71c7b180b0a9ea91fb4f000d6c3082274bafb6aaeee6a90148ec`, `r2/report.md` `63c2e1b11f16395d9681f83bc57c8f7dfeb8e49c2acaa33dc3054f1d6df29efb`.
- 판정: `build/gs-p03c/decisions-r1.json` `a10a5c76d946a5edce95564f45dbff63aa96d22af9d984e7ccbe8d85b0493483`, `build/gs-p03-contract/decisions-r5.json` `ec2496a9fbef896ff5c1c9f8940166e08a05a8e54f819b7b9257dd4ebdd42921`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/cli.py `b3bc2a6a49591a0626e72c80cdff2df71c7d59591f9df1f8f65979d5288c6d23`
  - tests/e2e/test_gsp03c_cli_catch_all.py `5569052d4903935d49a06094edf5c2580f503e2a9845afc927e137ce546128d1`
  - docs/testing/gs-p03c-cli-catch-all-cases.md `35de211aba1303c09086e9528d428d7831e807a04411cac82ba4ffb590b02a7f`

## 검토 R1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `mutants/mutants.json` 9ccb53aa…, `probe-proc/r02.stderr` f1256f33…다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/gs-p03c/decisions-r1.json`이다.

# GS-P03c 비작성자 검토 r1 (root 배정, 검토자 세션은 작성자 rcy-claude-p9가 아님)

- **대상.** `build/gs-p03c/report.md` sha256 `d5718a76b77c71c7…`(REVIEW_READY). 후보 3파일:
  - `candidate/src/recoryn/cli.py` `b3bc2a6a49591a06…`
  - `candidate/tests/e2e/test_gsp03c_cli_catch_all.py` `105c00a59517be5d…`
  - `candidate/docs/testing/gs-p03c-cli-catch-all-cases.md` `b683265abd3179dd…`
  - diff `diffs/cli.py.diff` `24b4e252…`. 내용은 `:474` 바로 뒤에 11줄을 더한 것뿐이다.
- **계약.** `build/gs-p03-contract/r4/contract.md` `3702cc7c…` §6, `cases.md` `ffe6cc40…` c.1~c.4, `decisions-r5.json` `ec2496a9…`(`unit_c`: b 뒤, G-P09b 전).
- **봉인.** `case-space.md` `45f76fa1…`와 `work/case-space-seal.txt`가 같다. mtime 순서도 맞다(KST): 봉인 19:33:00 → 시험 19:33:58 → BASE 실행 19:34:01 → 제품 19:34:22.
- **쓰기 범위.** `build/gs-p03c/review-root-r1/` 안에만 썼다. 저장소 수정, git 쓰기, herdr, 네트워크, 하위 에이전트, Workflow는 모두 0이다. 트리와 TEMP는 실행 뒤 지웠다.

## 0. 기준 동일성(8a11ecf → 49f257c → 1366de2)

| 경로 | 8a11ecf | 49f257c | 1366de2 |
| --- | --- | --- | --- |
| `src/recoryn/cli.py` | `fa17836f` | 같다 | 같다 |
| `tests/e2e/test_gsp03b_cli_output.py` | `1b252852` | 같다 | 같다 |
| `tests/ui/test_gsp03b_output_ui.py` | `8ddb1cdb` | 같다 | 같다 |
| `tests/e2e/test_cli.py` | `1e1b45d1` | 같다 | 같다 |

- 표의 값은 git blob id다. 계약 c.2가 적은 `ddbb909`의 `cli.py`도 `fa17836f`다.
- 49f257c는 1366de2의 조상이다.
- `git diff --stat 8a11ecf 1366de2`에서 바뀐 src는 `models/_artifact_io.py`, `models/artifacts.py`, `ui/main.py`, `ui/models.py`뿐이다. 주입 지점이 있는 `storage/library.py`와 `app/recording.py`는 바뀌지 않았다.
- 1366de2에서 `cli.main`을 부르는 시험 모듈을 전수 조회했다. 작성자 범위(11 + 2)에 없는 모듈은 모두 `_export`만 import하므로 `main`의 변경과 무관하다(`test_pending_deletion_restart`, `test_track_health`, `property/test_pending_deletion_case_space`, `ui/test_track_health_ui`, `unit/test_media`). `packaging/recoryn_release.py`는 `return cli_main()`만 한다.

## 1. 확인 항목

### (1) 순서와 BaseException

- 순서는 `except KeyboardInterrupt` → 기존 5종 → `except Exception`이다. 기존 두 except 본문의 변경은 0이다.
- catch-all을 handler 사슬 맨 앞으로 옮긴 변이는 KILLED 43이다(MC-02, R-04 모두 GS-P03b CE 40 + RE-04·05·06).
  - R-04는 catch-all을 KeyboardInterrupt보다도 앞에 둔다. 그래도 `GSP03B-CE-KBI`는 PASS다.
  - 즉 KBI는 순서와 무관하게 `Exception`에 삼켜지지 않는다.
- `SystemExit`은 X-01이 고정한다(`is` 동일 객체, stdout `""`). 검토 probe P-5에서 `GeneratorExit`도 그대로 나갔다.
- `except BaseException` 변이(MC-03)는 X-01과 P-5가 죽인다.
- 5종의 하위형은 기존 handler가 먼저 잡는다. P-4 `NotImplementedError`(RuntimeError 하위)는 `error == "NotImplementedError"`였다.

### (2) 보안·종료 코드

- **stdout.** 10행 모두 손 dict와 정확히 같다(`==`). 예외 형 이름, 메시지, 경로, session id, traceback이 들어갈 자리가 없다.
- **stderr.** 후보에서 10행 모두 `""`다(P-1 10/10). 다른 형에서도 stdout dict가 같고 stderr가 `""`다(P-4: `wave.Error`, `AttributeError`, `ExceptionGroup`, `AssertionError`). `Library.__exit__`가 집합 밖 예외를 내도 한 줄만 나온다(P-6).
- **code 값은 닫혀 있다.**
  - catch-all 안의 `_error_code`는 항상 `STORAGE_ERROR`다. `KeyError`와 `StateConflict`(ValueError 하위)는 앞선 5종 handler가 먼저 잡기 때문이다.
  - `_deletion_error_code`의 값은 닫힌 4종, `INVALID_SESSION_ID`, `STORAGE_ERROR` 중 하나다. 새 code 값은 0이다.
- **종료 코드.** catch-all은 1이다. KBI 130, 성공 0, DEFERRED/미확정 2 경로는 그대로다(diff는 줄 추가만 한다). 프로세스 수준에서도 1이다. 예전에 잡히지 않은 예외도 1로 끝났다.
- **logging.** `git grep`으로 `src/recoryn` 전체에서 logging 사용이 0이다. 비밀이나 원문이 기록되지 않는다.

### (3) 행·분모·oracle

- 수집 ID 10개가 계약 `r4/work/case-ids.json`의 c 10개와 같다. 초과는 `GSP03C-X-01` 하나이고, skip은 0이다.
- argv와 주입 메서드가 cases b.1·c.1 표와 같다.
- 기대값은 c.2의 손 표다.
  - LISTU·FINALIZE·RECOVER·LISTD·RETRY는 `{error, code, message}`이고 `code`는 `STORAGE_ERROR`다.
  - 그 밖의 5개는 `{error, message}`다.
- **oracle 독립성.** `_error_code`·`_deletion_error_code`·`_REFUSAL_CODES`·`_DELETION_CODES`는 import하지 않는다. GS-P03b 모듈도 import하지 않는다(import는 `json`, `Path`, `Any`, `pytest`, `cli`, `Library`뿐이다).
- **공허 통과 방지.** 주입 호출 수 ≥ 1을 본다. EXPORT 행은 출력 폴더가 생기지 않았음을 본다.

### (4) 실행(1366de2 + 후보)

- **트리.** `git -c core.autocrlf=false archive`(LF)와 `core.autocrlf=true archive`(CRLF)로 만든 508파일이다. LF는 blob id로 대조했다. CRLF는 CRLF→LF 변환 뒤 LF와 같고, `.py` 252/252가 CRLF다.
- **실행 방식.** `python -I -B -m pytest -p no:cacheprovider -W error::ResourceWarning -o "pythonpath=src ."`를 실행할 때마다 1개씩 돌렸다.
- **메모리.** 매 실행 전 측정했고, 최저값은 RAM 11.22 GB, commit 8.08 GB였다.

| label | cli | 결과 |
| --- | --- | --- |
| `base-lf` | 1366de2 `67e538bb` | c 모듈 **10 FAIL** + X-01 PASS. 10건 모두 `TypeError: GSP03_CANARY…`가 `main` 밖으로 나갔다 |
| `cand-lf` | 후보 `b3bc2a6a` | **63/63**(c 11, b e2e 49, b ui 3), skip 0 |
| `cand-crlf` | 후보 CRLF `f22d4a63` | **63/63**, skip 0 |
| `probe-cand-lf` | 후보 | 검토 probe 22/22 |

- **정적 검사(1366de2 트리).** `ruff check`와 `ruff format --check`(2파일) PASS, `mypy`(cli.py + 신규 시험) 0 issue.
- **이월한 근거.** 작성자의 관련 11모듈 541/541(LF·CRLF)은 다시 돌리지 않았다. §0의 byte 동일성으로 이월한다. 1366de2에서 바뀐 `ui/main.py`를 쓰는 b ui 3행은 다시 돌려 PASS했다.

### (5) 변이

- **실행 집합.** c 11 + b e2e 49(판정 기준) + 검토 probe 22(참고)다.
- **해시.** 작성자 변이의 sha256이 `work/mutants/mutants.json`과 같다.

| ID | 출처 | 결함 | c+b 판정 | c+b 실패 행 | probe 실패 |
| --- | --- | --- | --- | --- | --- |
| MB-06 | 작성자 | payload에 `detail: str(error)` | KILLED | CE-TYPE 10 | P-2·P-4·P-6 |
| MB-11 | 작성자 | 삭제 계열 `code` 누락 | KILLED | LISTD, RETRY | P-2 2, P-4 1 |
| MC-02 | 작성자 | catch-all을 5종 앞에 | KILLED | b CE 40, RE-04·05·06 | P-4 NOTIMPL |
| MC-03 | 작성자 | `except BaseException` | KILLED | X-01 | P-5 |
| MC-06 | 작성자 | 두 code 함수 맞바꿈 | **SURVIVED** | 없음 | **P-2 4행** |
| R-01 | 검토 | catch-all이 stderr에 `type(error).__name__` 출력 | **SURVIVED** | 없음 | P-1 10 등 |
| R-02 | 검토 | catch-all이 `logging.getLogger(...).exception(...)` | **SURVIVED** | 없음 | P-3 |
| R-03 | 검토 | message에 `str(error)` 포함 | KILLED | CE-TYPE 10 | 다수 |
| R-04 | 검토 | catch-all을 handler 사슬 맨 앞(KBI 앞)에 | KILLED | b CE 40, RE-04·05·06(KBI는 PASS) | P-4 NOTIMPL |

**MC-06 판정: 조건부로 확인하고, 일반 등가는 반박한다.**
- **확인.** 계약 C-C2 관측 조건(S2-N1)대로 c의 `TypeError(canary)` 입력에서는 등가다. canary는 `_REFUSAL_CODES`, `_DELETION_CODES`, identifier 문구 어디에도 맞지 않는다. 그래서 두 함수 모두 `STORAGE_ERROR`다.
- **정적 확인.** 후보는 계약대로 삭제 계열에 `_deletion_error_code`, finalize·recover·`list --unfinished`에 `_error_code`를 쓴다. 조건식은 5종 handler와 글자까지 같다.
- **반박.** 첫 인자가 닫힌 code나 identifier 문구이면 결과가 갈린다. probe P-2 4행이 MC-06을 죽인다.
  - LISTD `TypeError("DELETION_HISTORY_UNAVAILABLE")`: 기대 `DELETION_HISTORY_UNAVAILABLE`, MC-06 `STORAGE_ERROR`
  - RETRY `TypeError("Unsafe identifier")`: 기대 `INVALID_SESSION_ID`
  - FINALIZE `TypeError("DELETION_HISTORY_UNAVAILABLE")`, LISTU `TypeError("Reserved identifier")`: 기대 `STORAGE_ERROR`, MC-06은 다른 code를 낸다
- **현재 제품에서의 도달성.** 그런 문자열을 던지는 지점은 모두 ValueError 하위다(`ValidationError`·`StateConflict`, `storage/library.py`·`deletion_history.py`·`_safe.py`). 그래서 catch-all에 도달하지 않고, 현재 관측되는 차이는 0이다.

## 2. 발견

| ID | 심각도 | 내용 | 권고 |
| --- | --- | --- | --- |
| S3-1 | S3 | CE-TYPE 행은 stderr에서 canary·`Traceback`·경로만 본다. R-01(stderr에 예외 형 이름만 출력)이 c+b를 모두 통과한다. 계약 C-C1 위반은 아니다. 후보는 10행 모두 stderr가 `""`다(P-1) | CE-TYPE 행에 `assert err == ""` 한 줄을 더한다(파일 집합 안이다). 같은 한계는 GS-P03b CE에도 있다 |
| S3-2 | S3 | pytest 로그 포착 때문에 logging 경로의 누출이 capsys에 보이지 않는다. R-02가 c+b를 통과한다. 실제 프로세스에서는 `logging.lastResort`가 stderr에 `unexpected CLI failure` + `Traceback` + canary 원문을 낸다(`probe-proc/r02.stderr`). 제품의 logging은 0이라 현재 누출은 없다 | CE-TYPE 행에 `caplog` 단언(`exc_info`나 canary를 가진 record 0, P-3 형태)을 더하거나, 하위 프로세스 행 1개를 둔다. 계약 cases §1의 capsys 정의를 보강할지는 root가 정한다 |
| S3-3 | S3 | 사례 문서 §5와 봉인본 §6의 MC-06 "등가"는 c 입력 영역에서만 맞다. 일반 입력에서는 비등가다(P-2) | 문구를 "c 입력(canary) 아래 등가. 첫 인자가 닫힌 code나 identifier 문구이면 관측되며, 현재 제품 raise 지점에서는 도달하지 않음"으로 좁힌다. 선택: P-2 형태의 보강 행 2개(LISTD 닫힌 code, FINALIZE identifier 문구)로 MC-06을 죽인다 |

## 3. 작성자 질문(I-1~I-5)에 대한 의견

- **I-1(X-01).** 유지를 권고한다. c+b에서 MC-03을 죽이는 유일한 행이다. 분모는 계약대로 10으로 두고 "분모 밖 보강"으로 표기하는 현행이 적절하다. 분모에 넣을지는 root가 정한다.
- **I-2(dict `==`).** 동의한다. 키 집합 행을 포함하는 더 강한 형태다.
- **I-3(MB-06 형태).** 동의한다. stderr의 canary·Traceback oracle은 MC-01이 따로 증명한다. R-03(message에 원문)도 KILLED다.
- **I-4(본문 중복).** 동의한다. 기존 5종 경로를 바꾸지 않고, 계약 문언 "한 곳"에 맞는다.
- **I-5(범위).** 동의한다.

## 4. 관찰(심각도 없음)

- **O-1.** catch-all 안에서 `_print`가 실패하면(예: 닫힌 pipe) 원 예외가 `__context__`로 기본 traceback에 실린다. 기존 5종 handler와 같은 성질이고 봉인본 §7의 범위 밖이다. 예전에는 같은 예외가 traceback으로 그대로 나왔으므로 회귀가 아니다.
- **O-2.** OBS-C-1을 정적으로 확인했다. `recover_session`·`finalize_unfinished`는 `dict[str, Any]`이고, `health_recovery`는 `_recover_capture_health() -> dict[str, Any]`다. 그래서 `:448-450`의 `.get` 사슬에서 AttributeError가 날 형이 없다. 실행하지는 않았다.
- **O-3.** catch-all은 `AssertionError`도 잡는다. 그러면 `cli.main` 안에서 던지는 시험 spy가 조용해질 수 있다.
  - 1366de2 전수 조회에서 이에 의존하는 행은 없었다. GS-P03b RE-04는 `touched` 목록을, network boundary는 `events` 목록을 `main` 밖에서 단언한다.
  - `pytest.fail`은 BaseException이라 잡히지 않는다.
  - 앞으로는 spy가 "기록 + main 밖 단언" 형태를 쓰도록 메모하기를 권고한다.
- **O-4.** 사례 문서·보고의 BASE `8a11ecf` 표기는 §0의 byte 동일성으로 여전히 유효하다. 공개할 때 root가 공개 HEAD를 함께 적으면 된다.

## 5. 미검증

- Python 3.11, 원격 CI, 공개 HEAD의 전체 회귀·coverage, 실장비, 실제 음성은 확인하지 않았다.
- 작성자의 관련 11모듈 541행은 다시 돌리지 않았다(§0의 이월 근거).
- MB-03·MB-10·MC-01·MC-04·MC-05는 다시 돌리지 않았다. MB-03의 bytes는 BASE `cli.py`와 같고, 이는 `base-lf`가 재현했다.

## 6. 산출(`build/gs-p03c/review-root-r1/`)

- `scripts/build_trees.py`, `scripts/run.py`, `scripts/make_mutants.py`
- `mutants/R-01~R-04.py`와 `mutants.json`
- `probes/test_gsp03c_review_probes.py`(P-1~P-6, 22 node, 저장소 밖)
- `probe-proc/`(R-02 실제 프로세스 확인: `r02_process.py`, `r02.stdout`, `r02.stderr`)
- `runs/<label>/`(junit·stdout·stderr·summary), `trees.json`

## r2 재확인 원문

RECHECK_PASS — OPEN S0 0 / S1 0 / S2 0 / S3 0 (관찰 4, 심각도 없음)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `trees.json` f30bb8e8…, `scripts/run.py` aed25b00…다. 판정, 표, 관찰은 반환 본문 그대로다.

# GS-P03c r2 root 재확인(비작성자, 검토자 세션은 작성자 rcy-claude-p9가 아님)

- **대상.** `build/gs-p03c/r2/report.md` sha256 `63c2e1b11f16395d…`(REVIEW_READY). r2 후보 3파일:
  - `r2/candidate/src/recoryn/cli.py` `b3bc2a6a49591a06…`(r1 `candidate/` 사본과 같은 bytes)
  - `r2/candidate/tests/e2e/test_gsp03c_cli_catch_all.py` `5569052d4903935d…`(168줄)
  - `r2/candidate/docs/testing/gs-p03c-cli-catch-all-cases.md` `35de211aba1303c0…`
- **입력.** R1 검토 `review-root-r1/report.md` `e5b5155f…`, root 판정 `decisions-r1.json`(S3-1·S3-2·S3-3, I-1, O-3).
- **기준.** main `f1e08bff5b3ab96e…`(HEAD). 시험 실행은 모두 이 tree에서 했다.
- **쓰기 범위.** `build/gs-p03c/r2-recheck-root/` 안에만 썼다. 저장소 수정, git 쓰기, herdr, 네트워크, 하위 에이전트, Workflow, 자동 메모리는 모두 0이다. tree와 TEMP(이 폴더 안 `tmp/`)는 실행 뒤 지웠다.

## 0. 기준 동일성(8a11ecf → f1e08bf)

| 경로 | 8a11ecf blob | f1e08bf blob |
| --- | --- | --- |
| `src/recoryn/cli.py` | `fa17836f` | 같다 |
| `tests/e2e/test_gsp03b_cli_output.py` | `1b252852` | 같다 |
| `tests/ui/test_gsp03b_output_ui.py` | `8ddb1cdb` | 같다 |
| `tests/e2e/test_cli.py` | `1e1b45d1` | 같다 |
| `src/recoryn/storage/library.py`(주입 지점) | `d8172a0f` | 같다 |
| `src/recoryn/app/recording.py`(SIMULATE 주입 지점) | `8e801316` | 같다 |

- 8a11ecf는 f1e08bf의 조상이다(사이 6 commit). `git diff --stat 8a11ecf f1e08bf -- src`에서 바뀐 src는 `models/_artifact_io.py`, `models/artifacts.py`, `ui/models.py`뿐이다.
- tree 안 sha256(LF `67e538bb…`/CRLF `cbb120b8…` 등)은 R1 `trees.json`의 값과 같다.
- 참고로 `1366de2`는 f1e08bf의 조상이 아니다(`task/gs-p01c-publish`에만 있다). 그래서 작성자의 `x1366` 교차 실행은 현재 main 위의 실행이 아니다. 아래 실행이 f1e08bf 위의 근거다.

## 1. 확인 항목

### (1) r1 → r2 diff 범위 — PASS

- **`cli.py`.** r2 후보와 r1 후보가 같은 bytes다(`b3bc2a6a…`). 후보 폴더에는 3파일만 있다.
- **시험 diff.** 모두 판정 항목 안에 있다.
  - S3-1: `assert err == ""`. CE 행은 `:99`, X 행은 `:164`에 있다.
  - S3-2: `import logging`, `no_leaked_record`(`:77-80`), `caplog` 인자, `caplog.at_level(logging.DEBUG)`.
  - S3-3: `FIRST_ARGUMENT` 표, X-02·X-03 시험 함수(`:132-168`).
  - O-3: module docstring에 "spy는 기록만, 단언은 `cli.main` 밖" 문장.
  - 기존 CE 행의 argv, 주입, 기대 dict, X-01은 바뀌지 않았다.
- **문서 diff.** 머리말의 r2 요약, 13 node 표기, 범위 밖 문구, §3 보강 행·X-02/03 이유, §4 stderr·log·O-3 메모, §5 r1/r2 변이 표·MC-06 정정·R-01/02 실패 행, §6 r2 게이트 행이다.
  - X-01 문구 "root가 정한다"가 "decisions-r1 I-1대로 분모 밖"으로 바뀌었다. 판정 I-1을 반영한 문구일 뿐이다.
  - 그 밖의 변경은 없다.
- **봉인.** r1 봉인본 `case-space.md`는 `45f76fa1…` 그대로다. r2 증분 `case-space-r2.md`(`86509276…`)는 20:12:09에 봉인했다. 그 뒤 시험이 20:12:31, BASE 실행이 20:13, 문서가 20:16 순서로 만들어졌다(KST mtime).

### (2) f1e08bf + r2 후보 실행 — PASS

- **tree.** f1e08bf에서 두 벌을 만들었다. 모두 505파일이다.
  - LF: `git -c core.autocrlf=false archive`. 모든 파일을 blob id로 대조했다.
  - CRLF: `core.autocrlf=true archive`. `.py` 251/251이 CRLF이고, CRLF→LF 변환 뒤 LF tree와 같다.
- **덧씌움.** 후보 시험과 문서는 CRLF tree에서 CRLF로 바꿔 덮었다. `cli.py`는 실행마다 바꿨다.
- **실행 방식.** 매번 `python -I -B -m pytest -q -p no:cacheprovider -W error::ResourceWarning -o "pythonpath=src ."`이다. `--basetemp`와 TEMP는 이 폴더 안에 두었다.
- **메모리.** 매 실행 직전에 측정했다. 최저값은 RAM 12.39 GB, commit 7.88 GB였다. 시험 프로세스는 한 번에 1개였다.

| label | cli sha256 | 대상 | 결과 |
| --- | --- | --- | --- |
| `base-lf` | `67e538bb`(f1e08bf) | c 모듈 13 | **12 FAIL + X-01 PASS**. CE-TYPE 10은 `TypeError: GSP03_CANARY…`가, X-02는 `TypeError: DELETION_HISTORY_UNAVAILABLE`가, X-03은 `TypeError: Unsafe identifier`가 `main` 밖으로 나갔다 |
| `cand-lf` | `b3bc2a6a` | c 13 + b e2e 49 + b ui 3 | **65/65**, skip 0 |
| `cand-crlf` | `f22d4a63`(CRLF) | 같음 | **65/65**, skip 0 |
| `xrev-crlf` | `f22d4a63` | X-03, X-02, X-01 단독·역순 | 3/3 |

- 수집한 c ID는 13개다. CE 10개는 계약 `r4/work/case-ids.json`의 c 10개와 순서까지 같다. 초과는 `GSP03C-X-01`~`03`이다.
- R-02 실패 record의 경로가 `…/r2-recheck-root/tree-lf/src/recoryn/cli.py`였다. 저장소 `src`가 아니라 tree의 `cli.py`를 import했다는 뜻이다.
- **정적 검사(LF tree, 후보 `cli.py`).** 시험 파일의 `ruff check`와 `ruff format --check`가 PASS했다. `mypy`(cli.py + 시험)는 0 issue다.

### (3) 변이 — 5개 모두 KILLED

- **실행 집합.** c 13 + GS-P03b e2e 49 = 62 node, LF다.
- **해시.** 각 파일의 sha256이 출처 `mutants.json`과 같다. 후보 대비 diff는 제목대로의 변경뿐이다.

| ID | 출처 | 결함 | 결과 | 실패 행과 지점 |
| --- | --- | --- | --- | --- |
| R-01 | 검토 | stderr에 `type(error).__name__` | **KILLED 12** | CE 10 `:99`(`'TypeError\n' == ''`), X-02·03 `:164` |
| R-02 | 검토 | `logging.getLogger("recoryn.cli").exception(...)` | **KILLED 12** | 12행 모두 `:80`(`LogRecord … "unexpected CLI failure"`) |
| MC-06 | 작성자 | 두 code 함수 맞바꿈 | **KILLED 2** | X-02 `:165`(`STORAGE_ERROR` ≠ `DELETION_HISTORY_UNAVAILABLE`), X-03 `:165`(`INVALID_SESSION_ID` ≠ `STORAGE_ERROR`) |
| MB-06 | 작성자 | payload에 `detail: str(error)` | **KILLED 12** | CE 10(`:102`·`:104`), X-02·03(`:165`) |
| MC-03 | 작성자 | `except BaseException` | **KILLED 1** | X-01 `:123`(`DID NOT RAISE SystemExit`) |

- 실패 지점은 사례 문서 §5와 r2 보고 §4의 서술(`:99`/`:164`, `:80`, `:165`)과 같다.

### (4) X-02·X-03 — PASS

- **분모 밖이다.** 사례 문서 §3은 CE-TYPE `Ω=F/E = 10/10`과 보강 3행을 따로 둔다. X ID는 계약 c ID 집합에 없다.
- **결정적이다.**
  - 시험에 시간, 난수, 스레드, 소켓, 환경 변수 사용이 없다(grep 0건).
  - 매 행이 새 `tmp_path`, 빈 Library, monkeypatch를 쓴다.
  - 설치된 pytest plugin은 `pytest-cov`, `hypothesis`뿐이다. 순서를 섞는 plugin은 없다.
  - 전체 모듈(LF·CRLF)과 역순 단독(CRLF) 실행에서 모두 PASS였다.
- **oracle이 제품 상수를 import하지 않는다.**
  - import는 `json`, `logging`, `Path`, `Any`, `pytest`, `recoryn.cli`, `recoryn.storage.Library`뿐이다.
  - `cli.` 참조는 `cli.main` 호출 3곳과 docstring 1곳뿐이다. `_error_code`, `_deletion_error_code`, `_REFUSAL_CODES`, `_DELETION_CODES` 참조는 0이다.
  - 기대 code는 손 literal(`"DELETION_HISTORY_UNAVAILABLE"`, `"STORAGE_ERROR"`)이다.
  - X-02의 기대값은 G05 사례 문서 `docs/testing/g05-pending-deletion-cases.md:135`·`:315`의 CLI 삭제 계열 닫힌 code 목록과 맞는다.

### (5) 문서 문구 — PASS

- **MC-06(사례 문서 §5, 증분 §3).** R1 권고 문구를 그대로 옮겼다. f1e08bf에서 정적으로 다시 확인했다.
  - "c 입력(canary)에서는 등가"는 맞다. canary는 두 함수 모두에서 `STORAGE_ERROR`가 된다.
  - "첫 인자가 닫힌 code나 identifier 문구이면 관측"도 맞다. MC-06이 X-02·X-03에서 죽는 것으로 실측했다(정밀도는 관찰 O-1).
  - "현재 제품 raise 지점에서는 도달하지 않음"도 맞다. f1e08bf `src`에서 닫힌 삭제 code 4종과 identifier 문구 2종을 첫 인자로 던지는 곳을 전수 조회했다. literal이든 `_HISTORY_UNAVAILABLE` 상수든 모두 `ValidationError`나 `StateConflict`이고, 둘 다 `ValueError` 하위다(`domain/__init__.py:25`·`:29`).
  - 5종 밖 사용자 정의 예외(`device_policy._Unavailable`, `resources._Refused`)는 다른 code(`PATH_*`, `LOCATION_UNAVAILABLE`, `LOCK_TIMEOUT`, `CPU_PROBE_UNKNOWN`)만 던진다.
- **O-3 메모(사례 문서 §4, 시험 docstring).**
  - "catch-all은 `AssertionError`도 잡는다"는 맞다. `AssertionError`는 `Exception` 하위이고 5종이 아니다.
  - "spy는 기록, 단언은 `cli.main` 밖"과 "주입 `calls`, GS-P03b RE-04 `touched`가 이 형태"도 맞다. RE-04는 `touched.append` 뒤 AssertionError를 내고, `:275`의 `assert touched == []`를 `main` 밖에서 한다.
  - "`pytest.fail`은 BaseException"도 맞다. `Failed.__mro__`는 `OutcomeException` → `BaseException`이다.

## 2. 발견

없다. S0~S3 모두 0이다.

## 3. 관찰(심각도 없음, 조치 선택)

- **O-1(MC-06 문구의 정밀도).** canary가 아닌 입력에서 실제로 결과가 갈리는 조건은 좁다. 첫 인자가 하나뿐이고, 그것이 **닫힌 삭제 code 4종** 또는 identifier 문구 2종일 때만이다. 거부 code 5종(`SESSION_LIVE` 등)을 첫 인자로 가진 5종 밖 예외는 두 함수 모두 `STORAGE_ERROR`가 된다. 사례 문서 §3의 X-02 설명은 "닫힌 삭제 code"라고 정확히 적었고, §5 문구는 R1 권고문 그대로다. 문서 전체로 보면 오해의 여지는 작다.
- **O-2(§6 표의 r1 행).** §6에는 r1 행(예: "신규 모듈(후보) 11/11", "관련 모듈 11개 541/541")이 표기 없이 r2 행과 섞여 있다. r2는 541행을 다시 돌리지 않았다(보고 §3). 공개할 때 r1 행에 "r1" 표기를 붙이면 읽기 쉽다.
- **O-3(교차 기준).** 사례 문서와 보고는 "`1366de2`(공개 대기 사슬 맨 위)"를 교차 기준으로 적는다. 현재 main `f1e08bf`는 그 commit을 포함하지 않는다. 공개할 때 root가 공개 HEAD를 적으면 된다. 이 재확인이 f1e08bf 위에서 65/65(LF·CRLF)를 확인했다.
- **O-4(GS-P03b CE의 같은 한계).** R1 S3-1 메모대로 GS-P03b CE 41행에는 `err == ""`·caplog 단언이 없다. 범위 밖이고, r2 보고 §5도 같은 내용을 적었다.

## 4. 미검증

- Python 3.11, 원격 CI, 공개 HEAD 전체 회귀·coverage, 실장비, 실제 음성은 확인하지 않았다.
- 관련 11모듈 541행과 나머지 작성자 변이(MB-03·MB-10·MB-11·MC-01·MC-02·MC-04·MC-05), R-03·R-04는 다시 돌리지 않았다. 제품 bytes가 r1과 같고 §0의 동일성이 있으며, 작성자 r2 기록이 있다.
- 정적 검사는 시험 파일 ruff와 2파일 mypy만 했다. CI 범위 전체 ruff·mypy는 작성자 기록(`r2/runs/static-lf`)에 의존한다.

## 5. 산출(`build/gs-p03c/r2-recheck-root/`)

- `scripts/build_trees.py`, `scripts/run.py`
- `trees.json`
- `runs/<label>/`(junit·stdout·stderr·summary): `base-lf`, `cand-lf`, `cand-crlf`, `m-R-01`, `m-R-02`, `m-MC-06`, `m-MB-06`, `m-MC-03`, `xrev-crlf`
