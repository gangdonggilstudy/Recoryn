# G-P13b c-e 경우의 수 — 실제 확인 모달(E 18)

- **상태:** 구현 작성자 rcy-claude-pb의 초안이다. 시험 코드보다 먼저 썼다. 자기 최종 승인은 하지 않는다.
- **근거:**
  - 계약 r2: `build/g-p13b-contract/r2/contract.md` `ea769387…` §3.3 C-c1
  - 사례 r2: `cases.md` `79b38c94…` §c-e·§c.2
  - 판정: decisions-r1 `3325bf91…`(R1-06·R1-11), decisions-r2 `afd89e5d…`(R2-02)
- **기준:** main `8e4e533`(X1 공개됨). G11b는 아직 main에 없다. 공개 시점 HEAD에서 18행 PASS와 변이 KILLED를 다시 확인한다.
- **대상 파일:** 신규 `tests/ui/test_g13b_real_modal_ui.py` 하나. 제품 변경은 0이다.
- **배치 제안:** 이 문서의 §1~§5는 `docs/testing/g13-manual-model-cases.md`에 새 절 `§G-P13b-c-e`로 붙인다. 사례 문서 절은 c-e, c-f 순으로 직렬로 쓴다(계약 §4). 공유 docs 쓰기는 이 배정 범위 밖이므로, 이 단위의 candidate에는 시험 파일만 둔다.

## 1. 입력 분할과 분모

| 축 | 값 | 동치류 근거 |
|---|---|---|
| role | Whisper(수동 폴더, `ModelPanel.model_snapshot`), 화자(사용자 pin manifest, `diarization_snapshot`) | 두 lane의 snapshot 종류가 다르고 표시 상태도 다르다(Whisper 수동은 `MANUAL_USER_CONFIRMED`, 화자 pin은 `MANAGED_PIN_MATCH`) |
| 답 | Yes(Tab으로 Yes에 간 뒤 Space), No(기본 버튼에서 Enter), Esc | 실제 `QMessageBox`의 세 입력 경로다. 기존 C 가족은 fake라 세 답이 모두 `Key_Return`이었다(검토 G13R-09 (e)) |
| 모달 중 | 없음, MainWindow 세션 선택 변경, `window._tick()` 1회 | 판정 R1-06. 세션 변경은 실제 `sessions.setCurrentRow`로 `_session_selected`를 부른다. tick은 실제 `MainWindow._tick`이다 |

- **분모:** 2 × 3 × 3 = **18**, 곱 전수다. ID는 `G13B-E-01`~`18`이고, 곱 순서(role, 답, 모달 중)대로 붙인다.
- 사례 r2 표의 행 순서와 같다. 행 목록은 손으로 쓴 (ID, tuple) 표로 두고, 시험이 곱 순서와 같은지 단언한다.

## 2. 구동(Modals 함정 회피)

- `QMessageBox.question`을 **바꾸지 않는다.**
  - `Modals`(`tests/ui/test_basis_a11y_ui.py:118-172`)는 생성 시점의 `QMessageBox.question`을 잡는다(`:127`). 다른 fake가 걸린 상태에서 만들면 fake를 실제로 착각한다.
  - 이 모듈은 import 시점의 원본을 기록한다. 행마다 시작할 때 `QMessageBox.question is 원본`이고 Python 함수가 아님(builtin)을 단언한다.
- **응답기:** 행이 확인 버튼을 누르기 직전에 5 ms 간격 QTimer를 켠다.
  - 실제 모달의 중첩 event loop 안에서 `QApplication.activeModalWidget()`이 `QMessageBox`가 되면 한 번만 답한다.
  - 10 s 안에 모달이 없으면 오류로 남기고 멈춘다. 어떤 실패에서도 모달은 닫는다(`reject`).
- **키:**
  - Yes: 초점 위젯에서 Tab을 눌러 Yes에 도달했는지 단언하고 Space를 누른다.
  - No: 초점 위젯에서 Enter를 누른다.
  - Esc: 초점 위젯에서 Escape를 누른다.
- **모달 열기:** 창을 보이고 모델 탭을 연 뒤 `QTest.keyClick(confirm_button, Key_Return)`을 쓴다. 제품의 `a11y.activate_button` 경로다.

## 3. fixture

- **module 범위 창 하나**(`MainWindow(library)`)를 쓴다. 합성 세션 2개는 `tests.e2e.test_ai_workflow.recording`으로 만든다. 행마다 아래를 새로 만든다.
  - 새 `ConfirmationRegistry`
  - 확인 표시 초기화
  - 세션 0 선택과 settle
  - 행 tmp 폴더의 새 모델
- **가짜 CredentialVault(R1-11).**
  - `security.CredentialVault`를 MainWindow 생성 전에 바꾼다. 가짜 backend는 읽기에 None을 돌려주고, 쓰기·삭제는 `pytest.fail`이다.
  - 행마다 `window.privacy_panel.vault._backend`가 그 가짜임을 단언한다.
- **작업 spy:** `ai_bridge.LocalSTTProcess`, `diarization.LocalDiarizationProcess`, `service.runner.submit`을 기록 spy로 바꾼다. 선례는 `tests/ui/test_manual_model_ui.py:487-495`다.
- **모델:**
  - Whisper: 합성 `config.json`·`model.bin`·`tokenizer.json`
  - 화자: 합성 manifest(`schema_version` 1, 두 role, 라이선스 파일, 실제 sha256), digest pin = manifest bytes의 sha256
  - 실제 가중치·다운로드·네트워크는 0이다.

## 4. oracle(손 literal과 직접 관측)

**모든 행 공통.**

| 항목 | 기대 |
|---|---|
| 모달 수 | 1, 제목 `"로컬 모델 사용 확인"` |
| 단추 | Yes·No 두 개(`box.standardButtons()`) |
| 기본 단추·초점 | 기본 단추가 No이고, 열릴 때 초점도 No에 있다 |
| privacy | `_fact_epochs`·`_command_nonces` dict가 모달 앞뒤로 같다(`ui/privacy.py:1186-1194`의 `_changed`가 불리지 않음) |
| Job | 두 세션의 Job 목록이 앞뒤로 같다 |
| 작업 spy | 0(전송·적재·dispatch 없음) |
| vault | backend가 가짜이고 쓰기·삭제 0이다(가짜가 fail) |
| 응답기 오류 | 0(tick 행에서는 tick 예외 0을 포함한다) |
| 세션 변경 행 | 모달 뒤 `selected_session()` = 세션 1(앞은 세션 0) |
| 그 밖의 행 | 세션 0 그대로 |

**답별 기대.**

| 답 | 기록 | 확인 단추 | 상태 문구(손 literal) |
|---|---|---|---|
| Yes | `registry.evidence(snapshot) is not None` | 꺼짐 | Whisper: `"상태: 사용자 확인됨(이 실행 동안) — 출처 인증 아님 · 새 요청부터 이 파일로 실행합니다"`. 화자: `"상태: 확인됨(이 실행 동안) — 고정 manifest 일치, 게시자 인증 아님 · 새 요청부터 이 파일로 실행합니다"` |
| No, Esc | None | 켜짐 | `"확인하지 않았습니다(아니요/Esc)."` |

- 기대는 제품의 `_STATE_TEXT`·`confirmation_text`를 import해 만들지 않는다.
- 모달 전 상태 문구도 손 literal로 단언한다.
  - Whisper(라이선스 파일 없음): `"상태: 조건 미확인 — 사용 권한 확인은 사용자 책임"`
  - 화자: `"상태: 미확인 — 확인 전에는 실행하지 않습니다"`

## 5. 필수 변이(대상은 HEAD 제품, span은 `8e4e533`에서 다시 고정)

| ID | 주입(정확 문자열 치환, count == 1) | 검출 행(답의 효과) | 공통 단언으로도 실패 |
|---|---|---|---|
| ME-1 | `ui/models.py:731-737`의 `a11y.confirm(...)`를 `QMessageBox.question(self, 제목, 본문, Yes \| No, Yes)`로 바꾸고, `accepted = answer == Yes` | No 6행(E-04~06, E-13~15) | 18행(기본 단추 No) |
| ME-2 | 같은 span을 `QMessageBox.question(self, 제목, 본문, Yes \| Cancel, Cancel)`으로 바꾸고, `accepted = answer != No` | No 6행과 Esc 6행(E-04~09, E-13~18) | 18행(단추 집합, 기본 단추) |
| ME3 | `ui/main.py:794` `_session_selected` 본문 첫 줄 앞에 `self.model_panel._confirm_token += 1` | E-02, E-11(Yes와 세션 변경) | — |
| ME4 | `ui/models.py:752` `self.confirm_button.setEnabled(False)` 뒤에 `self.attestationChanged.emit(None)` | Yes 6행(E-01~03, E-10~12, privacy epoch 변화) | — |

- 계약의 ME3 span `main.py:772`는 `e76cf56` 기준이다. HEAD `8e4e533`에서는 `:794`다(GS-P01b·X1 공개로 옮겨졌다).
- **판정:** 각 변이는 표의 검출 행 **각각에서** FAIL이어야 KILLED다. "공통 단언으로도 실패" 열은 관측 기록이고 KILLED 조건이 아니다.
- **선택 변이(실행 안 함):** ME5(모달 뒤 초점 복원 제거), ME7(`refresh_cleanup`이 `_confirm_token`을 올림 → E-03·E-12)

## 6. 실행 계획

- HEAD tree(`git archive 8e4e533` + candidate 1파일)에서 18행 + 분모 행 1을 LF 1회, CRLF 1회 실행한다.
- 변이 4개는 각각 HEAD tree + candidate + 변이로 실행한다(18행 + 분모 행). 시험 프로세스는 한 번에 1개다.
- 정적 검사: `ruff check`, `ruff format --check`(이 파일), `py_compile`
- 이 단위는 tests/ui 신규 모듈 하나라 기존 시험에 영향이 없다. 전체 회귀·coverage는 root의 공개 게이트(HEAVY)다.
