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
