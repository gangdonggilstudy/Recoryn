
## §G-P13b-c-e (실제 확인 모달, 시험만, 기준 `8e4e533`)

상태: **시험 보강(시험만)**.
- **작성:** 구현 rcy-claude-pb(root 배정 r62), 계약 rcy-claude-p9
- **근거:** 계약 G-P13b r2 §3.3 C-c1과 cases c-e, 판정 `decisions-r1.json` R1-06·R1-11, `decisions-r3.json`(CE-R1-01)
- 위의 모든 절은 bytes 그대로 두고 이 절만 추가했다. 제품 변경은 0이다.
- 경우의 수는 코드보다 먼저 봉인했다(`build/g-p13b-ce/case-space.md`).

### 1. 공백과 행

- **공백(G13R-09 (e)).** C 가족은 실제 모달을 시험하지 않았다.
  - `QMessageBox.question`을 fake로 바꾼다(`tests/ui/test_manual_model_ui.py:131-137`).
  - 세 답이 모두 `Key_Return`이다(`:276`).
  - 세션 변경은 `processEvents()`뿐이다(`:272-273`).
  - 그래서 실제 기본 단추, Escape, 모달 중 세션 변경·tick이 확인 기록에 미치는 영향이 비어 있었다(OBS-13b-2).
- **신규 모듈.** `tests/ui/test_g13b_real_modal_ui.py`(18행 + 분모 행 1)
- **구동.**
  - `QMessageBox.question`을 바꾸지 않는다(`Modals` 생성 시점 포착 함정, `tests/ui/test_basis_a11y_ui.py:127`). import 시점의 원본을 기록하고, 행마다 그것이 원본 builtin인지 단언한다.
  - 확인 단추에 Enter를 보낸다(`a11y.activate_button` 경로). 그 직전에 켠 5 ms QTimer가 제품의 실제 모달 event loop 안에서 한 번 답한다.
  - 답: Yes는 Tab으로 Yes에 간 것을 단언한 뒤 Space, No는 기본 단추에서 Enter, Esc는 Escape다.
- **fixture.**
  - module 범위 MainWindow 하나에 합성 세션 2개를 둔다. 행마다 새 `ConfirmationRegistry`를 쓰고, 세션 0을 선택한 뒤 settle한다.
  - 가짜 CredentialVault를 쓴다(판정 R1-11): 읽기는 None, 쓰기·삭제는 `pytest.fail`. 행마다 창의 backend가 가짜인지 단언한다.
  - `LocalSTTProcess`, `LocalDiarizationProcess`, `runner.submit` spy를 둔다.

| 축 | 값 |
| --- | --- |
| role | Whisper(수동 폴더), 화자(사용자 pin manifest) |
| 답 | Yes, No, Esc |
| 모달 중 | 없음, MainWindow 세션 선택 변경(`sessions.setCurrentRow(1)`), `window._tick()` 1회 |

- **분모.** 2 × 3 × 3 = 18, 곱 전수다. ID `G13B-E-01`~`18`은 곱 순서(role, 답, 모달 중)를 따른다.
- **모든 행 공통 기대(손 literal).**
  - 모달 1회, 제목 "로컬 모델 사용 확인"
  - 단추 {Yes, No}, 기본 단추와 처음 초점이 No
  - privacy `_fact_epochs`·`_command_nonces`가 앞뒤로 같다
  - 두 세션의 Job 목록이 같고, 작업 spy는 0이다
  - 응답기 오류 0(tick 행은 tick 예외 0)
  - 선택 세션: 세션 변경 행은 세션 1, 그 밖은 세션 0
- **답별 기대.**

| 답 | 기록 | 확인 단추 | 상태 문구 |
| --- | --- | --- | --- |
| Yes | `registry.evidence(snapshot) is not None` | 꺼짐 | Whisper "상태: 사용자 확인됨(이 실행 동안) — 출처 인증 아님 · 새 요청부터 이 파일로 실행합니다", 화자 "상태: 확인됨(이 실행 동안) — 고정 manifest 일치, 게시자 인증 아님 · 새 요청부터 이 파일로 실행합니다" |
| No, Esc | 없음 | 켜짐 | "확인하지 않았습니다(아니요/Esc)." |

### 2. 결과(HEAD `8e4e533`)

| 게이트 | 결과 |
| --- | --- |
| 작성자 LF / CRLF | 19/19 / 19/19(각 약 2.5초) |
| 작성자 결합 회귀(한 세션: `test_basis_a11y_ui` → `test_manual_model_ui` → 이 모듈 → `test_live_ui` → c-f) | 1,618/1,618. Modals와 모듈 범위 fake가 새지 않는다 |
| 비작성자 독립 실행(LF, CRLF, `-W error::ResourceWarning`, CRLF 역순) | 4회 모두 19/19 |
| 정적(tree 안) | ruff check·format PASS |

| 변이 | 주입(`8e4e533`) | 실패 행 | 판정 |
| --- | --- | --- | --- |
| ME-1 | `ui/models.py:731-737` → `Yes\|No`, 기본 Yes, `== Yes` | 18/18(검출 행 E-04~06·E-13~15 포함) | KILLED(작성자) |
| ME-2 | 같은 span → `Yes\|Cancel`, 기본 Cancel, `!= No` | 18/18(검출 행 E-04~09·E-13~18 포함) | KILLED(작성자·검토) |
| ME3 | `ui/main.py:794` `_session_selected` 첫 줄 앞 `_confirm_token += 1` | 세션 변경 6행(검출 행 E-02·E-11 포함) | KILLED(작성자·검토) |
| ME4 | `ui/models.py:752` 뒤 `attestationChanged.emit(None)` | Yes 6행(privacy epoch 변화) | KILLED(작성자·검토) |

- **답의 효과만으로도 검출되는지.** ME-1·ME-2는 공통 단언(기본 단추·단추 집합)에서 먼저 실패한다. 그 두 단언을 뺀 진단 변형으로 다시 돌렸다.
  - ME-1: No 6행이 `assert not recorded`에서, Yes 6행이 Tab 도달 단언에서 실패한다.
  - ME-2: No·Esc 12행이 실패한다.
  - 둘 다 cases c.2 표와 같다.
- **span.** 계약의 ME3 `main.py:772`는 `e76cf56` 기준이다. `8e4e533`에서는 `:794`다.
- **공개 조건과 미검증.**
  - G11b 공개 뒤 HEAD에서 다시 확인한다: 18행 PASS, ME-1~ME4 KILLED, `_session_selected`·`_tick` span(판정 `decisions-r3.json` publish)
  - 선택 변이 ME5·ME7은 돌리지 않았다.
  - offscreen 플랫폼에서만 실행했다.
