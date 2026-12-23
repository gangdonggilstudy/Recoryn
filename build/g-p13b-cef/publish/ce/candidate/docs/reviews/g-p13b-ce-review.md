# G-P13b-c-e 실제 확인 모달(G13R-09 (e)) 검토

G-P13b 계약 r2의 단위 c-e다. 제품 코드는 바꾸지 않고 시험만 둔다. 새 `tests/ui/test_g13b_real_modal_ui.py`는 18행 + 분모 행 1이다. Whisper와 화자 두 role에 대해 실제 확인 모달을 Yes·No·Esc로 답하고, 모달이 열린 동안 사건 없음·세션 변경·tick을 조합한다(2 × 3 × 3). `QMessageBox.question`을 바꾸지 않으며, 기본 단추와 초점, 확인 기록 여부, 상태 문구, privacy 상태 불변, 새 작업 0을 단언한다.

이 문서는 두 비작성자 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: root(rcy-claude04)가 배정한 비작성자 하위 에이전트가 기준 8e4e533에서 했다. ACCEPTABLE이고, S3 1건(사례 문서 절 없음)은 작성자 r2 문서 절로 닫혔다(판정 decisions-r3).
- HEAD 재확인: G11b 공개 뒤 main 8a11ecf에서, 다른 비작성자 하위 에이전트가 행·변이·보류 경로·안전을 다시 확인했다. RECHECK_PASS다.
- 재확인의 RC-01(S3)은 c-f 절의 줄 인용 4개가 8a11ecf에서 밀린 것이다. 판정 decisions-r4는 선택지 (b)다. 절은 `기준 8e4e533` 표기대로 검토된 bytes를 그대로 두고, 8a11ecf 줄 번호는 아래 재확인 원문 §8에 남긴다.
- 구현 작성자는 rcy-claude-pb이고 계약 작성자는 rcy-claude-p9다. 검토자는 둘 다 아니다. 모두 Claude이므로 D06 예외다. 인간 전문가, 실제 화면·스크린리더, 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g-p13b-ce/review-root-r1/report.md`, raw SHA256 `5eada4c6862f002b3f428443fc2ce1ba1cc20d8d73e9110e4326fcd20b88cfb4`.
- HEAD 재확인 원문: 원 파일 `build/g-p13b-cef-head-recheck/report.md`, raw SHA256 `8c34dad2ec891232c2aa9dadeb75219460f3eb3d45ad8fa8a1828f91a0b3137e`.
- 작성자 증거: `build/g-p13b-ce/report.md` `e441978e6e1212e53522335d51f19f77e2ffc3343e79d95e1fb92933acca35a4`, 문서 절 r2 `build/g-p13b-ce/r2/report.md` `225777bf51204b54c8b8fa15edc29ba2eafaacf8736c0adda111f70091da0955`.
- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `ea76938752548f8102fdede6b7fd5906da565c281fde6ee5020c5039827febff`, `decisions-r3.json` `c1d83b24919f7c1787039de27bdf2666c063c1018eb9c728245272325db56f7a`, `decisions-r4.json` `4f3a61bddcf8ccaaf8775229b06ea8b60423402f7162dd417020113f2a8ee171`.
- 사례 문서는 앞 단위 문서 뒤에 이 단위의 절만 덧붙였다(앞부분 bytes 동일).
- 공개 파일(이 commit, LF SHA256):
  - tests/ui/test_g13b_real_modal_ui.py `da8635af35386f05a09b50a70325bf29cb59ac0138026734fa58f56661a68487`
  - docs/testing/g13-manual-model-cases.md `ed9870671f897b90ae40e5f348cbf3dec705a4606d9791cea1448206431a0017`

## 검토 R1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아서, 반환 본문을 root가 저장했다. 대조한 증거는 `evidence/summary.json` 740c5092…다. 판정, 근거, 실행·변이 표는 반환 보고를 그대로 옮겼다.

# G-P13b c-e 비작성자 검토 r1(실제 확인 모달, E 18)

- **검토자:** root(rcy-claude04)를 대신한 비작성자 검토 세션이다. 구현 작성자 rcy-claude-pb와 계약 작성자 rcy-claude-p9 어느 쪽도 아니다. 같은 모델 사이의 검토이므로 인간 전문가나 실장비 검증을 대체하지 않는다.
- **기준:** main `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`
- **입력(sha256):**

  | 입력 | sha256 |
  | --- | --- |
  | 보고 | `e441978e6e1212e5…` |
  | `case-space.md` | `38de9b5408c8b6d7…` |
  | 후보 `tests/ui/test_g13b_real_modal_ui.py` | `da8635af35386f05…`(319줄) |
  | 계약 r2 contract | `ea769387…` |
  | 계약 r2 cases | `79b38c94…` |
  | decisions-r1 | `3325bf91…` |
  | decisions-r2 | `afd89e5d…` |

- **쓰기:** `review-root-r1/`(evidence·tools)에만 썼다. 저장소, Git, herdr, 네트워크, 자동 메모리에는 쓰지 않았다. `git status`는 매 실행 전후로 같았다.

## 1. 판정 요약

| 점검 | 결과 |
| --- | --- |
| (1) 행·ID·손 oracle | 계약 ID 18행과 순서·축이 같다. 기대는 손으로 쓴 literal이다 |
| (2) 독립 실행 | 8e4e533 archive + 후보에서 LF·CRLF 모두 **19/19 PASS**. CI 경고 규칙에서도, 역순으로 돌려도 PASS |
| (3) 변이 | ME-2·ME3·ME4를 직접 돌렸다. 모두 계약 검출 행 전부에서 **KILLED** |
| (4) 가짜 vault·안전 | Credential Manager 0, 소켓 0, 자식 프로세스 0. 만들어진 vault backend는 `FakeVault`뿐이다 |
| 남은 것 | S3 1건(사례 문서 절 없음) |

## 2. 행과 oracle 대조

- **E_ROWS.** `G13B-E-01`~`18`은 role{Whisper, 화자} × 답{Yes, No, Esc} × 모달 중{없음, 세션 변경, tick}의 직적이다. 사례 r2 표(`cases.md:177-196`)와 행마다 같다.
- **구동 방식.**
  - Yes는 Tab으로 Yes에 간 것을 단언한 뒤 Space를 누른다. No는 Enter, Esc는 Escape다.
  - 모달 중 사건은 실제 `sessions.setCurrentRow(1)`과 실제 `window._tick()`으로 만든다.
- **Modals 함정 회피.**
  - `QMessageBox.question`을 바꾸지 않는다.
  - 행마다 그것이 원본 builtin인지 단언한다.
- **손 oracle.** 시험이 단언하는 것은 다음과 같다.
  - 모달 제목
  - 단추 집합 {Yes, No}
  - 기본 단추와 초점이 No인지
  - 기록 유무, 확인 단추 상태
  - 상태 문구 literal
  - privacy `_fact_epochs`·`_command_nonces`가 바뀌지 않는지
  - Job 목록, 작업 spy 0, 선택 세션

  제품 상수는 import하지 않는다.

## 3. 독립 실행

- **tree.**
  - `git archive 8e4e533`으로 만든 235파일을 blob과 대조했다. LF tree는 autocrlf=false, CRLF tree는 autocrlf=true다(CRLF 232파일).
- **guard.**
  - import 출처를 기록한다.
  - 소켓, 실제 credential backend, 자식 프로세스 사용을 기록하거나 거부한다.
- **메모리.** 최저 RAM 9.6 GB, 커밋 여유 5.9 GB였다. 시험 프로세스는 한 번에 1개였다.

| label | tree | 조건 | 결과 |
| --- | --- | --- | --- |
| head-lf | LF | — | 19 passed |
| head-crlf | CRLF | — | 19 passed |
| head-lf-ci | LF | `-W error::ResourceWarning` | 19 passed |
| head-crlf-ci-reverse | CRLF | CI 경고 + 역순 | 19 passed |

ruff check와 format 모두 PASS다.

## 4. 변이

| ID | 주입(8e4e533) | 실패 행 | 판정 |
| --- | --- | --- | --- |
| ME-2 | `ui/models.py:731-737` → `Yes\|Cancel`, `!= No` | 18/18 | KILLED |
| ME3 | `ui/main.py:794` `_session_selected`에 `_confirm_token += 1` | E-02·05·08·11·14·17 | KILLED |
| ME4 | `ui/models.py:752` 뒤 `attestationChanged.emit(None)` | E-01~03, E-10~12 | KILLED |

- ME-2는 공통 단언(단추 집합)에서 먼저 실패한다.
- 답의 효과만으로도 죽는다는 점은 코드로 추론했고, 작성자 진단(12 FAIL)과 같다.
- ME-1은 돌리지 않고 작성자 결과를 인용했다.

## 5. 가짜 vault·안전

- `World`는 창을 만들기 전에 `CredentialVault(backend=FakeVault)`로 바꾼다. FakeVault는 읽으면 None을 돌려주고, 쓰기·삭제는 `pytest.fail`이다.
- 실측 결과 실제 backend 호출 0, 소켓 0, 자식 프로세스 0이다.
- 작업 spy(`LocalSTTProcess`, `LocalDiarizationProcess`, `runner.submit`)는 0이다.

## 6. 발견과 조건

- **CE-R1-01 (S3, root 결정).** 계약 §3.3이 요구한 사례 문서 절 `§G-P13b-c-e`가 후보에 없다. 그런데 시험 docstring은 이 절을 참조한다. 같은 push 단위에 넣거나, 문서 쓰기를 따로 배정한다.
- **공개 조건(발견 아님).** G11b 공개 뒤 HEAD에서 다시 확인한다.
  - 18행 PASS
  - ME-1~4 KILLED
  - `_session_selected` span
  - tick 행 예외 0

## 7. 관찰

- X1 뒤 `_tick`은 안전 집합 예외를 삼킨다. 그래서 tick 행의 "예외 0"은 그 밖의 예외만 본다.
- 합성 세션에는 Job이 없다. Job 동일 단언은 사실상 "새 Job 0"을 본다.

## 8. 증거

- `evidence/<label>/`: record.json, results.xml, stdout·stderr, guard.json, mutant.diff
- `evidence/summary.json`
- 도구: `tools/review_run.py` `e5fbcc8c…`, `tools/rcy_review_guard.py` `c2a4396f…`
- 미검증: 실제 화면·스크린리더, G11b 뒤 HEAD, 결합·전체 회귀

## HEAD 재확인 원문

RECHECK_PASS

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, 반환 본문을 root가 저장했다. 대조한 증거는 `evidence/summary.json` 0dc067c0…이다. 판정, 표, 발견은 반환 보고 그대로다. RC-01에 대한 root 판정은 `build/g-p13b-contract/decisions-r4.json`이다.

# G-P13b c-e·c-f HEAD 재확인(G11b 공개 뒤, 비작성자)

- **재확인자:** root(rcy-claude04)가 배정한 비작성자 재확인 세션이다. 구현 작성자 rcy-claude-pb, 계약 작성자 rcy-claude-p9, r1 검토 세션 어느 쪽도 아니다. 같은 모델 사이의 검토라서 인간 검증이나 실장비 검증을 대체하지 않는다.
- **기준:** main `8a11ecf1c45e804c5082c29add30bee4d969d938`(G11b 포함). 매 실행 기록의 `repo_head`가 이 값이다.
- **조건 출처:** c-e `review-root-r1/report.md` §6, c-f `review-root-r1/report.md` §7(공개 조건)
- **쓰기:** `build/g-p13b-cef-head-recheck/`(tools, evidence)에만 썼다. 저장소, Git, herdr, 네트워크, 자동 메모리에는 쓰지 않았다. `git status`는 17회 실행 모두 앞뒤가 같았다(기존 untracked 4건 그대로).
- **판정:** S0 0 / S1 0 / S2 0 / S3 1(문서 줄 번호 표류, 공개를 막지 않음)

## 1. 요약

| 점검 | 결과 |
| --- | --- |
| (1) 후보 bytes | c-e `da8635af35386f05a09b50a70325bf29cb59ac0138026734fa58f56661a68487`, c-f `b1da3145bad59a7fb7c7eae0f8106ec53b3c7d5a4f309829f4188fec7e7aa2eb`. r1 검토 기록(record.json)의 전체 sha와 같다. 17회 실행 앞뒤로도 바뀌지 않았다 |
| (2) 실행 | LF·CRLF, 단독·결합, `-W error::ResourceWarning`에서 c-e **19/19**, c-f **3/3**, 결합 **22/22** PASS |
| (3) 변이 | ME-2·ME3·ME4·MF-1·MF-4·MF-5 모두 **KILLED**. 추가로 돌린 ME-1도 KILLED다. MF-1·MF-5는 key 형식 단언을 뺀 진단 변형에서도 호출 효과만으로 KILLED다 |
| (4) 보류·재개 경로 | 보류와 재개 모두 `_live_tick` → `_live_step` → `_transcribe(provisional=True)` 경로로 지나간다. G11b의 `_live_hold`는 한 번도 잡히지 않았다. tick 행의 예외는 4단계 모두 0이다 |
| (5) 안전 | 만들어진 vault backend는 `FakeVault`뿐이다. 소켓 0, 자식 프로세스 0, 실제 Credential Manager 호출 0. `recoryn`은 매번 archive tree에서 import됐다 |
| (6) 문서 절 | ID·분모·손 literal이 시험과 같다. 다만 `기준 8e4e533` 줄 인용 일부가 HEAD에서 밀렸다(S3 RC-01) |

## 2. 기준 사이 변경

`8e4e533..8a11ecf`는 3커밋(dbff6b4, 7a849e2, 8a11ecf)이다. `src`에서 바뀐 파일은 다음 둘뿐이다.

- `ui/ai_bridge.py`(G11b)
- `ui/content.py`(dbff6b4, G-P12c)

배정문은 G11b가 `main.py`도 바꿨다고 적었지만, 실제로는 바뀌지 않았다. 아래 파일은 모두 blob이 같다.

- `ui/main.py` `905d58cc…`, `ui/models.py` `101464b3…`, `app/ai.py` `7bfb476f…`
- `content/store.py`, `models/artifacts.py`, `security/vault.py`, `pyproject.toml`
- `tests/ui/test_live_ui.py`, `tests/ui/test_manual_model_ui.py`, `tests/ui/test_basis_a11y_ui.py`, `tests/ui/conftest.py`, `tests/e2e/test_ai_workflow.py`, `tests/unit/test_manual_models.py`

G11b는 `DesktopAI.tick`을 `_selected_tick`(try)과 `_live_tick`(finally)으로 나눴다. 또 `_live_tick`이 `_live_step`의 `(ValueError, KeyError, OSError, sqlite3.Error)`를 잡아 보류 문구를 띄운다.

## 3. 실행(한 번에 시험 프로세스 1개, 실행마다 메모리 게이트)

- **tree.**
  - `git -c core.autocrlf=false|true archive 8a11ecf`(pyproject.toml, src, tests)로 만들고, 239파일을 `ls-tree` blob과 대조했다.
  - LF tree는 exact 239다. CRLF tree는 exact 3(`-text` fixture) + CRLF 정규화 236이며 불일치 0이다.
  - 실행마다 tree를 지웠다. 지금 `work/`는 남아 있지 않다.
- **실행기.** `.venv/Scripts/python.exe -I`를 쓴다. `-I`는 PYTHONPATH를 무시하므로, bootstrap이 tree/src, tree 루트, tools를 `sys.path`에 직접 넣는다. `QT_QPA_PLATFORM=offscreen`이고, TEMP와 basetemp는 이 폴더 안이다.
- **메모리.** 최저값은 RAM 9.7 GB, 커밋 여유 5.7 GB였다(기준 6 / 2 GB).

| label | tree | 대상(순서) | 조건 | 결과 |
| --- | --- | --- | --- | --- |
| ce-lf | LF | c-e | — | 19 passed |
| ce-crlf | CRLF | c-e | — | 19 passed |
| cf-lf | LF | c-f | — | 3 passed |
| cf-crlf | CRLF | c-f | — | 3 passed |
| both-lf-ci | LF | c-e → c-f | `-W error::ResourceWarning` | 22 passed |
| both-crlf-ci-cffirst | CRLF | c-f → c-e | `-W error::ResourceWarning` | 22 passed |
| both-lf-observe | LF | c-e → c-f | 관찰 plugin | 22 passed |

- 수집 수는 c-e 19(E 18행 + 분모 1), c-f 3(F-01·F-02 + 분모 1)이다.
- 두 모듈을 한 프로세스에서 어느 순서로 돌려도 PASS다. c-f의 function 범위 `QMessageBox.question` 교체가 c-e의 `REAL_QUESTION` 단언으로 새지 않는다.

## 4. 변이(8a11ecf LF tree, exact 문자열 count == 1로 다시 찾음)

| ID | 주입 위치(8a11ecf) | 8e4e533 대비 | 실패 행 | 판정 |
| --- | --- | --- | --- | --- |
| ME-2 | `ui/models.py:731-737` → `Yes\|Cancel`, 기본 Cancel, `!= No` | 같음 | 18/18(단추 집합 단언) | KILLED |
| ME3 | `ui/main.py:794` `_session_selected` def 다음(새 795행)에 `self.model_panel._confirm_token += 1` | 같음 | E-02·05·08·11·14·17 | KILLED |
| ME4 | `ui/models.py:752` 뒤(새 753행)에 `self.attestationChanged.emit(None)` | 같음 | E-01~03·E-10~12(privacy epoch `summary` +1) | KILLED |
| MF-1 | `ui/ai_bridge.py:868` → `local_result_key(digest + snapshot.terms_digest, device)` | **858 → 868** | F-01·F-02(key 형식) | KILLED |
| MF-4 | `app/ai.py:400` → `seen = set()` | 같음 | F-01 `[0, 0] != [0, 2000]` | KILLED |
| MF-5 | `ui/ai_bridge.py:868` → `local_result_key(str(Path(model).absolute()), device)` | **858 → 868** | F-01·F-02(key 형식) | KILLED |
| ME-1(추가) | `ui/models.py:731-737` → `Yes\|No`, 기본 Yes, `== Yes` | 같음 | 18/18(Yes 6행: Tab 도달, No·Esc 12행: `not recorded`) | KILLED |

- **효과만으로 검출되는지(진단 변형).** 작성자의 `diag/variant_nokeyform.py`와 같은 bytes(`3abb750a…`)를 후보에서 다시 만들었다. key 형식 단언 두 줄을 뺀 변형이다.
  - 변이 없음: 3/3 PASS
  - MF-1: F-01만 실패한다(`[0, 0, 2000] != [0, 2000]`).
  - MF-5: F-02만 실패한다(`[0, 2000] != [0, 0, 2000]`).
  - 8e4e533에서 작성자가 진단한 결과와 같다. 관찰 결과, 이 변이 실행에서도 G11b 보류는 0회였다.
- **868로 밀린 이유.** G11b가 `ai_bridge.py`에서 858 앞에 10행을 넣었다.
  - `import sqlite3` 1행
  - `_LIVE_READ_ERRORS`·`_LIVE_HOLD_TEXT` 블록 8행
  - `_live_hold` 필드 1행
- **그 밖의 새 위치(8a11ecf `ai_bridge.py`).**

  | 대상 | 행 |
  | --- | --- |
  | `local_result_key` | 282-286 |
  | `digest = snapshot.artifact_digest` | 844 |
  | provisional `failed` lambda | 917 |
  | `retry_live` | 1037 |
  | `tick` | 1364 |
  | `_selected_tick` | 1372 |
  | `_live_tick` | 1517 |
  | `_live_step` | 1545 |
  | `_live_step`의 provisional 호출 | 1579 |

## 5. 보류·재개 경로와 tick 예외(관찰 plugin, 행 단위)

관찰 plugin `tools/rcy_recheck_observer.py`는 감싸서 기록만 하고, 예외는 그대로 다시 던진다.

**c-f F-01·F-02**(both-lf-observe, diag-nokey-MF-1·MF-5에서도 같다):

| 항목 | 관찰 |
| --- | --- |
| provisional `_transcribe` | F-01 7/7, F-02 7/7이 `_live_step@ai_bridge.py:1579`에서 왔다. 모두 `_live_tick` 안이다. 다른 호출자는 없다 |
| 보류 | `_live_blocked.add`는 행마다 1회다. 호출자는 `<lambda>@ai_bridge.py:917`(provisional 작업의 `failed`)이고, 그 위는 `operation.finished@:427`이다. 상태 문구에 `MODEL_CONFIRMATION_REQUIRED · …`가 나왔다 |
| G11b 경로 | `_live_hold`는 계속 None이다. "임시 전사 보류" 문구 0, `_live_step` 예외 0 |
| 재개 | `retry_live@:1040`이 discard한다. 그 뒤 provisional 호출은 다시 `_live_step` ← `_live_tick`로 들어가 job을 등록하고, SUCCEEDED가 된다 |
| tick 예외 | `MainWindow._tick`, `DesktopAI.tick`, `_selected_tick`, `_live_tick`, `_live_step` 모두 0이다(F-01 43 tick, F-02 48 tick) |

**c-e tick 행 E-03·06·09·12·15·18:**

- 행마다 `window._tick()` 1회 → `DesktopAI.tick` 1회 → `_live_tick` 1회다. 녹음 세션이 없어서 `_live_step` 0회로 일찍 반환한다.
- 4단계 모두 예외 0이다. 그러므로 X1(`main.py:1600-1603`)이 삼킬 예외도 없었다. r1 관찰 X1의 "안전 집합 예외는 보이지 않는다"는 공백이 이번에는 실측으로 닫혔다.
- G11b의 try/finally 분할(`_selected_tick` 다음 `_live_tick`)이 실제로 실행됐다.

## 6. 안전

- 모든 실행에서 다음이 성립했다.
  - guard 소켓 시도 0, 프로세스 생성 감사 사건 0, `WindowsCredentialBackend` 호출 0
  - `vaults_built`는 `FakeVault`뿐이다(c-e 1개, c-f 창마다 1개).
- 실제 음성 캡처, 모델 다운로드, 유료 클라우드 호출, GPU 사용은 없다. 합성 bytes만 썼다.

## 7. 문서 절 대조(build/g-p13b-ce/r2, build/g-p13b-cf/r2)

- **sha와 조립.** r2 보고의 sha 접두와 같다.
  - c-e: `section-c-e.md` `a19ad63d…`(72줄), 조립본 `ed987067…`(831줄), diff `b6386046…`
  - c-f: `section-c-f.md` `b0a4710a…`(78줄), 조립본 `4c5fff66…`(909줄), diff `9aa00566…`
  - c-e 조립본은 c-e 절로 끝난다. c-f 조립본은 c-e 조립본 전체로 시작해 c-f 절로 끝난다. 모두 LF다.
- **c-e 절.**
  - `G13B-E-01`~`18`, 2 × 3 × 3 = 18, "18행 + 분모 행 1"이 있다. 축 순서(role, 답, 모달 중)가 `E_ROWS`와 같다.
  - 제목, Yes 상태 문구 2개, "확인하지 않았습니다(아니요/Esc)."가 시험 literal과 글자 단위로 같다.
- **c-f 절.**
  - 표의 ID가 `G13B-F-01`·`G13B-F-02`이고, "2행 + 분모 행 1"이 있다.
  - `[0, 2000]`, `[0, 0, 2000]`, `1_000_000_000`, `LICENSE`, `model.bin`, `stream_complete`가 시험과 같다.
  - 시나리오 3단계의 보류 설명(`_live_blocked`, `MODEL_CONFIRMATION_REQUIRED`, `calls == [0]`)은 §5 관찰과 맞는다.
- **docstring.** 두 시험 docstring이 가리키는 절 제목 `## §G-P13b-c-e`, `## §G-P13b-c-f`가 있다.

## 8. 발견과 관찰

- **RC-01 (S3, root 결정, 공개를 막지 않음).** 두 절은 `기준 8e4e533`으로 표기돼 있다. 그런데 c-f 절의 다음 인용이 8a11ecf에서는 밀렸다.

  | 인용(8e4e533) | 대상 | 8a11ecf |
  | --- | --- | --- |
  | `src/recoryn/ui/ai_bridge.py:281-285` | `local_result_key` | 282-286 |
  | `:834` | `digest = …` | 844 |
  | `ai_bridge.py:858`(§1 공백, §2 변이 표와 "span. 계약과 같다") | key 줄 | 868 |
  | `ui/content.py:310-314` | 활성 transcript 표시 | `:378`(읽기)·`:393-396`(따라가기·표시). dbff6b4가 바꿨다 |

  나머지 인용은 HEAD에서도 같은 위치다.
  - c-e: `ui/models.py:731-737`·`:752`, `ui/main.py:794`, `tests/ui/test_manual_model_ui.py:131-137`·`:272-273`·`:276`, `tests/ui/test_basis_a11y_ui.py:127`
  - c-f: `app/ai.py:365`·`:381`·`:388-400`·`:473-479`, `content/store.py:79-80`·`:542`, `tests/ui/test_live_ui.py:109-138`·`:256`, `tests/unit/test_manual_models.py:968-985`

  조치 선택지는 둘이다.
  - (a) 공개 조립 때 위 4개 인용을 8a11ecf 줄로 고치고, §2에 "8a11ecf 재확인: 18행·2행 PASS, 변이 KILLED" 한 줄을 더한다.
  - (b) `기준 8e4e533` 표기를 그대로 두고, 재확인 결과만 덧붙인다.

  ID·분모·literal은 그대로라서 시험과 문서가 어긋나지는 않는다.
- **관찰 O1.** c-e 절의 공통 기대에는 모달 전 사전 상태 문구(`BEFORE`: "상태: 조건 미확인 — …", "상태: 미확인 — …")가 없다. 시험의 전제 단언이고 결과 기대가 아니므로, 문서와 시험의 모순은 아니다.
- **관찰 O2.** c-e tick 행은 녹음이 없는 창이라서 `_live_step` 본문(G11b catch 대상)까지 가지 않는다. tick 행이 G11b 보류 경로를 시험하지는 않는다. 그 경로는 `tests/ui/test_g11b_live_tick_defense_ui.py`의 몫이다.

## 9. 증거와 도구(build/g-p13b-cef-head-recheck/)

- `evidence/<label>/`: record.json, results.xml, stdout·stderr.log, guard.json, 변이 실행의 mutant.diff, 관찰 실행의 observer.json. 17개 label이다.
  - 실행: ce-lf, ce-crlf, cf-lf, cf-crlf, both-lf-ci, both-crlf-ci-cffirst, both-lf-observe
  - 변이: mut-ME-1, mut-ME-2, mut-ME3, mut-ME4, mut-MF-1, mut-MF-4, mut-MF-5
  - 진단: diag-nokey-head, diag-nokey-MF-1, diag-nokey-MF-5
- `evidence/summary.json` `0dc067c0387119f4693f5cc63f800cb3a358e1a8bdd281510a88b9f337cb48ea`
- 도구:

  | 파일 | sha256 | 내용 |
  | --- | --- | --- |
  | `tools/recheck_run.py` | `ab5e4c86…` | r1 `review_run.py` `e5fbcc8c…`에서 파생했다. BASE 8a11ecf, 결합 실행, 전체 sha 고정, 변이 span 기록, ME-1, 진단 변형, `-I` bootstrap |
  | `tools/rcy_review_guard.py` | `c2a4396f…` | r1과 같은 bytes |
  | `tools/rcy_recheck_observer.py` | `21e9d60b…` | 관찰 plugin |
  | `tools/summarize.py` | `cd4de2e8…` | 요약 생성 |

- **미검증.**
  - 실제 화면과 스크린리더(offscreen만 썼다)
  - 전체 회귀와 다른 모듈을 포함한 결합(이 두 모듈의 결합만 돌렸다)
  - 선택 변이 ME5·ME7·MF-2·MF-3
  - 느린 runner에서 `ui` fixture `spin`의 5초 상한 여유
  - ruff(후보 bytes와 `pyproject.toml`이 r1 때와 같아서 다시 돌리지 않았다)
