**REVIEW_READY — G-P13b c-e(실제 확인 모달, E 18). 신규 시험 1파일, 제품 변경 0. HEAD 8e4e533에서 LF·CRLF 19/19 PASS이고, 필수 변이 ME-1·ME-2·ME3·ME4는 검출 행 전부에서 FAIL해 KILLED다. G11b가 아직 main에 없으므로 공개 시점 HEAD에서 PASS·KILLED·span을 다시 확인해야 한다. 자기 최종 승인 아님.**

# G-P13b c-e 구현 보고(작성자 rcy-claude-pb)

- **배정:** root r62. 계약 작성자 p9, 구현 작성자 pB. 검토는 다른 세션이 한다.
- **기준:** main `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`(X1 공개됨). `git archive`를 blob 단위로 대조한 tree에 후보를 얹었다.
- **입력:**
  - 계약 r2 `build/g-p13b-contract/r2/contract.md` `ea769387…`, `cases.md` `79b38c94…`
  - 판정 decisions-r1 `3325bf91…`(R1-06, R1-11), decisions-r2 `afd89e5d…`
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 1. 산출

| 파일 | sha256(LF) | 내용 |
|---|---|---|
| `case-space.md` | `38de9b54…` | 입력 분할·분모 18·oracle·필수 변이와 검출 행(코드보다 먼저 씀) |
| `candidate/tests/ui/test_g13b_real_modal_ui.py` | `da8635af…`(319줄) | E 18행 + 분모 행 1 |
| `tools/prepare.py` | `d1de0ca9…` | base archive + 후보(+CRLF, +변이, 진단용 `--strip-common`) |
| `tools/runner.py` | `3ff9dffa…` | 검토 실행기(제품을 import하지 않는 부모, 정확 node, 파일 불변, 소켓 차단, 메모리 gate). TEMP만 바꿨다 |
| `runs/` | — | 실행 증거(spec, launch, phases, results.xml, audit). 사본 tree는 지웠다 |

**candidate 파일 집합은 시험 1개다.**
- 계약 §3.3의 c-e 파일에는 "사례 문서 절"도 있다. 그러나 공유 docs 쓰기는 이 배정 범위 밖이라 candidate에 넣지 않았다.
- `case-space.md` §1~§5가 그 절의 본문이다(`docs/testing/g13-manual-model-cases.md`의 새 절 `§G-P13b-c-e`, c-f 절보다 앞).
- 문서를 공개 commit에 넣을지, 따로 배정할지는 root가 정한다.

## 2. 구현 요지

- **Modals 함정 회피.** `QMessageBox.question`을 바꾸지 않는다.
  - 모듈 import 시점의 원본을 기록한다. 행마다 `QMessageBox.question is 원본`이고 Python 함수가 아님(PySide builtin)을 단언한다.
  - 응답기(`RealModal`)는 확인 키를 누르기 직전에 켜는 5 ms QTimer다. 제품의 실제 모달 event loop 안에서 `activeModalWidget()`이 `QMessageBox`가 되면 한 번만 답한다.
  - 답 입력: Yes는 Tab으로 Yes 도달을 단언한 뒤 Space, No는 기본 단추에서 Enter, Esc는 Escape다.
  - 실패해도 모달은 닫히므로 멈추지 않는다.
- **모달 열기.** 창을 보이고 모델 탭을 연 뒤 `confirm_button`에 Enter를 보낸다. `a11y.activate_button` 경로다.
- **모달 중 값.**
  - 세션 변경: 실제 `sessions.setCurrentRow(1)` → `_session_selected`
  - tick: 실제 `window._tick()` 1회. 예외는 행 실패다.
- **fixture.** module 범위 MainWindow 하나에 합성 세션 2개(`tests.e2e.test_ai_workflow.recording`)를 둔다. 행마다 새 `ConfirmationRegistry`를 쓰고 세션 0을 선택한 뒤 settle한다. 선택 읽기·이력 읽기가 끝날 때까지 기다린다.
- **가짜 CredentialVault(R1-11).** `security.CredentialVault`를 창 생성 전에 바꾼다. 읽기는 None이고 쓰기·삭제는 `pytest.fail`이다. 행마다 `privacy_panel.vault._backend`가 그 가짜임을 단언한다.
- **작업 spy.** `LocalSTTProcess`, `LocalDiarizationProcess`, `runner.submit`이 행마다 0이다.
- **oracle(손 literal).**
  - 모달: 제목, 단추 집합 {Yes, No}, 기본 단추·초기 초점이 No
  - 답별: 기록 유무, 확인 단추 상태, 상태 문구. Yes는 role별 상태 문구다. No·Esc는 `"확인하지 않았습니다(아니요/Esc)."`
  - 모달 전 상태 문구
  - privacy `_fact_epochs`·`_command_nonces` 앞뒤 동일
  - 두 세션의 Job 목록 앞뒤 동일
  - 선택 세션

## 3. 실행 결과(HEAD 8e4e533 + 후보, 시험 프로세스 한 번에 1개)

| 실행 | 결과 | wall |
|---|---|---|
| `head-lf-try1`(시운전) | 19 passed | 7.4 s |
| `head-lf` | **19 passed**(행 call 합 0.78 s, 최대 0.08 s, module setup 0.77 s) | 6.5 s |
| `head-crlf`(`.py` 전부 CRLF) | **19 passed** | 6.8 s |
| 결합 회귀 `g-p13b-cf/runs/combined-lf` | **1,618 passed**. 순서: `test_basis_a11y_ui` 1,254 → `test_manual_model_ui` 332 → 이 모듈 19 → `test_live_ui` 10 → c-f 3. Modals와 모듈 범위 fake가 먼저 돌아도 새지 않음을 확인했다 | 99 s |

- 정적 검사는 정확 tree 안에서 했다: `ruff check` 통과, `ruff format --check` 통과, compile 통과.
- mypy 범위(`src/recoryn`)에는 tests가 없어 해당 없다.
- 메모리 gate 기록: RAM 13.4 GB, 커밋 여유 9.0 GB

## 4. 필수 변이(HEAD 제품, 정확 문자열 치환 count == 1)

| ID | 주입 위치(8e4e533) | 실패 행 | 검출 행(case-space §5) | 판정 |
|---|---|---|---|---|
| ME-1 | `ui/models.py:731-737` → `QMessageBox.question(..., Yes\|No, Yes)`, `accepted = answer == Yes` | 18/18 | E-04~06, E-13~15 모두 FAIL | **KILLED** |
| ME-2 | 같은 span → `(..., Yes\|Cancel, Cancel)`, `accepted = answer != No` | 18/18 | E-04~09, E-13~18 모두 FAIL | **KILLED** |
| ME3 | `ui/main.py:794` `_session_selected` 첫 줄 앞에 `self.model_panel._confirm_token += 1` | 6(세션 변경 행 전부) | E-02, E-11 FAIL(`assert recorded`) | **KILLED** |
| ME4 | `ui/models.py:752` 뒤에 `self.attestationChanged.emit(None)` | 6(Yes 행 전부) | E-01~03, E-10~12 FAIL(`_fact_epochs["summary"]` +1) | **KILLED** |

- **span 재고정.** 계약의 ME3 `main.py:772`는 e76cf56 기준이다. 8e4e533에서는 `:794`다. models.py 두 span(`:731-737`, `:752`)은 계약과 같다.
- **ME-1·ME-2의 첫 실패 위치.** 둘 다 공통 단언에서 먼저 실패한다. ME-1은 기본 단추·초점 No 단언, ME-2는 단추 집합 단언이다.
- **효과만으로 검출되는지 진단했다.** 사례 r2 §c.2의 주장("공통 단언을 빼도 표의 행이 두 변이를 죽인다")을 확인하려고, 두 공통 단언을 뺀 진단 변형(`--strip-common`, 제출물 아님)을 돌렸다.

| 진단 | 결과 |
|---|---|
| `diag-nocommon-head` | 19 passed(변형 자체는 정상본에서 통과) |
| `diag-nocommon-ME-1` | 12 FAIL: No 6행은 `assert not recorded`(Enter가 기본 Yes를 누름), Yes 6행은 `"Tab did not reach Yes"`. Esc 6행은 통과(Escape는 No) |
| `diag-nocommon-ME-2` | 12 FAIL: No·Esc 12행 모두 `assert not recorded` |

  - 사례 표의 검출 행과 정확히 같다.
  - ME-1에서 Yes 행도 실패한다는 사례 문서의 "미실행 추정"은 실측으로 성립했다.
- **선택 변이 ME5·ME7은 돌리지 않았다.**

## 5. 미검증·남은 위험

- **공개 시점 HEAD 재확인(계약 §4, 판정 order).** G11b-LIVE-TICK-DEFENSE는 아직 main에 없다. 그것이 공개된 뒤에 다시 확인할 것:
  - HEAD에서 18행 PASS
  - ME-1~ME4 KILLED
  - span 재고정(특히 `main.py`의 `_session_selected`·`_tick`)
  - tick 행이 G11b의 `tick` 분할 뒤에도 예외 0인지
- **전체 suite·coverage·정확 tree CRLF 전체 회귀:** root 공개 게이트(HEAVY)에 남긴다. 이 단위는 신규 모듈 하나이고 기존 시험을 바꾸지 않는다.
- **offscreen 플랫폼에서만 실행했다.** 실제 화면·스크린리더 동작은 이 시험의 범위가 아니다.
- **Job 동일 단언의 강도.** 두 합성 세션에는 Job이 없다. 그래서 이 단언은 "새 Job 0"을 보는 것이다. dispatch·worker spy가 함께 0을 본다.

## 6. 쓰기 범위

- `build/g-p13b-ce/` 아래와 C: TEMP(`recoryn-pb-p13b`, 정리함)뿐이다.
- 공유 src·tests·docs, 배정표, Git, 자동 메모리에는 쓰지 않았다.
- 미추적 보류 4건은 건드리지 않았다(`git status`는 시종 4건이다).
