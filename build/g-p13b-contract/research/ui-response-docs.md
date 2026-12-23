AUDIT — (e) OPEN / (f) OPEN / (g) OPEN / G13R1-04 OPEN

# G-P13b 재감사: G13R-09 (e)(f)(g) · G13R1-04

## 0. 기준과 방법

- 기준은 main HEAD `9b7ad0a8c85d7e6ddbd2a922e80c185bbe1af13c`이다. `git status --short`에는 이 감사와 무관한 미추적 문서 4개만 있다. 그래서 대상 파일의 작업 트리는 HEAD와 같다.
- G-P13 push(`3566862`) 뒤 대상 파일에 생긴 변경은 두 가지다. `ui/models.py`는 1줄(`self.preview.clear()`)이 바뀌었고, `tests/ui/test_manual_model_ui.py`는 X `world` fixture의 `prepare_execution` patch 위치가 바뀌었다. 확인 모달·C 가족·T27·T22·화자 응답·case 문서·검토 문서는 G-P13 때와 같다.
- 읽기만 했다(Read·Grep·sed). pytest·제품 코드·probe 실행, 네트워크, 모델은 0이다. 아래 "생존 변이 후보"는 코드를 읽고 추론한 것이며 실행으로 확인하지 않았다.
- 근거 문서: `docs/reviews/g13-manual-model-review.md:153-164`(G13R-09), `:239-299`(R3·R4), `:348-361`(G13R1-04·R7). 이관 근거는 `docs/testing/g13-manual-model-cases.md:666-681`(§FIX1 F6)이다.

---

## 1. G13R-09 (e) — 실제 모달 Esc와 모달 중 세션 변경

### 현재 사실

**제품: 확인 모달**
- `ModelPanel.confirm_model`(`src/recoryn/ui/models.py:726-757`)은 `a11y.confirm(self, "로컬 모델 사용 확인", …, fallback=self.confirm_preview)`를 부른다(`:731-737`). `still_current`는 넘기지 않는다.
  - 대비: `ai_bridge._confirm_retry`(`src/recoryn/ui/ai_bridge.py:1006-1017`)는 세션 동일성을 `still_current`로 넘긴다.
- `a11y.confirm`(`src/recoryn/ui/a11y.py:238-272`)은 정적 `QMessageBox.question(parent, title, text, Yes|No, No)`를 쓴다(`:259-268`). 판정은 `== Yes`이고, docstring은 "default and Escape are No"다(`:248`).
  - Yes|No 상자에서 Esc가 No가 되는 것은 Qt의 escape 버튼 탐지 동작이다. 이 감사에서 실행으로 확인하지 않았다.
- 버튼의 접근성 설명은 "확인 창의 기본값은 아니요입니다"이다(`models.py:191-196`). Return 키는 `a11y.activate_button`이 처리한다(`:199`).

**제품: 모달 중 변경 처리**
- 화면 세대: 모달 전에 `(snapshot, key, token)`을 잡는다(`models.py:728`). 모달 뒤 `token != self._confirm_token or self._confirm_snapshot is not snapshot`이면 기록하지 않는다(`:738-740`). 이때 문구는 "확인 화면이 바뀌어 기록하지 않았습니다"다.
  - `show_confirmation`은 token을 올리고 확인란을 끈다(`:704-724`, `:710`·`:712`).
- 실행·restore 세대: 모달 뒤 `self.confirmations`를 다시 읽는다(`:741`). `ConfirmationRegistry.confirm`은 `shown != key`이면 None을 돌려준다(`src/recoryn/models/artifacts.py:322-339`, `:335-336`).
- 세션: `ui/models.py`에 session·library 참조가 0건이다. 확인 key는 설계상 세션을 포함하지 않는다(case 문서 `:70`).
  - 따라서 "모달 중 세션 변경"의 제품 의미는 둘이다. 기록 결과가 바뀌지 않아야 하고, 전송 grant로 승격되지 않아야 한다(§7.1 C oracle, case 문서 `:126`).
- 실제 중첩 이벤트 루프에서 끼어들 수 있는 경로는 다음과 같다.
  - MainWindow `QTimer` 250 ms(`src/recoryn/ui/main.py:207-209`) → `_tick` → `ai_bridge.tick()`이 `request_attestation_check`와 `refresh_cleanup`을 부른다(`ai_bridge.py:1354-1360`).
  - 준비 완료 → `_show_preparation` → `show_confirmation(status.snapshot)`(`ai_bridge.py:528-531`).
- 같은 파일의 선례: `remove_gpu`는 모달 뒤에 상태를 다시 검사한다(`models.py:367-370`, 주석 "The dialog ran a nested event loop").

**시험: `tests/ui/test_manual_model_ui.py`의 C 가족 구동**
- `Env`(`:115-177`)는 단독 `ModelPanel`이다(`:123`). 세션·ConsentStore·Job이 없다.
- module 범위 fixture `env`(`:180-190`)가 모듈 전체의 `QMessageBox.question`을 fake로 바꾼다(`:131-137`).
  - fake는 `args[1]`(제목)만 기록하고, `during()`을 부른 뒤 `self.answer`를 돌려준다.
  - 기본 버튼(`args[4]`)과 Esc는 관찰하지 않는다.
- C 분모는 role2 × event4 × button3 × generation3 × session2 = 144다(`:217-225`).
- 버튼 축은 `keys = {"Yes": Key_Return, "No": Key_Return, "Esc": Key_Return}`이다(`:276`). 세 값 모두 `confirm_button`에 Return을 누른다. No와 Esc는 둘 다 answer No다(`:261-263`). **그래서 Esc 48행은 No 48행과 입력이 같다.**
- `during()`(`:265-273`)
  - new_run은 `panel.confirmations`를 교체한다(`:269`). 제품에서 새 실행은 새 ModelPanel이다.
  - restore는 `registry.new_generation()`을 직접 부른다(`:271`).
  - session change는 `env.app.processEvents()`뿐이다(`:272-273`). 세션 객체가 없으므로 **change 72행은 keep 72행과 동작이 같다.**
  - 실질적으로 구별되는 동작은 2 × 4 × 2 × 3 = **48/144**다.
- C 단언(`:279-300`)은 질문 제목, evidence 기록 여부, 이전 evidence 유효, 상태 문구다. grant·Job·native 0 단언은 없다.
- U 가족
  - Esc(`:390-402`)도 Return + answer No로 구동한다.
  - late(`:416-429`)는 fake 안의 `during`에서 `show_confirmation(other)`를 불러 token 경로를 본다(M14 KILLED 13, case 문서 `:603`).

### 판정

**OPEN.** G13 시험에는 실제 `Key_Escape`도, 실제 QMessageBox도, 실제 세션 변경도 0이다.
- 근거: `tests/ui/test_manual_model_ui.py:131-137`, `:276`, `:272-273`.

### 시험 seam(기존 helper·fixture)

**실제 모달 helper `Modals`** — `tests/ui/test_basis_a11y_ui.py:118-172`
- `__init__`이 `self.real = QMessageBox.question`을 저장한다(`:127`).
- patch된 `question`은 `QTimer.singleShot(0, self._respond)`를 건 뒤 실제 정적 함수를 부른다(`:140-143`).
- `_respond`(`:145-168`)의 동작은 다음과 같다.
  - `QApplication.activeModalWidget()`가 QMessageBox인지 확인한다.
  - `(defaultButton() is No, focusWidget() is No)`를 기록한다(`:153`).
  - 모달 안에서 `during()`을 실행한다(`:154-155`).
  - Yes는 Tab → Yes에 Space, No는 Return, Esc는 `Qt.Key.Key_Escape`로 누른다(`:156-163`).
  - 예외는 `errors`에 모았다가 `check()`가 다시 던진다(`:164-165`, `:170-172`).
  - `finally`에서 열려 있으면 `box.reject()`를 불러 hang을 막는다(`:166-168`).
- 세션을 가진 창: `Window.selected_session`(`:107-115`).
- F 가족 `test_f_modals_default_to_no_and_return_focus_only_when_safe`(`:687-`, F = 288행, `:613-624`)
  - `during`이 모달 중 세션을 바꾼다(`:719-730`: `panel.load("k")`, `env.root.session = "s2"`, `env.privacy.select_session(...)`).
  - 이어서 `env.modals.reset(exit_key, during)`(`:732`), `check()`, `defaults == [(True, True)]`(`:745-746`)로 확인한다.
- basis C 가족도 `env.modals.reset(confirm, lambda: race(...))`를 쓴다(`:979-988`).

**실제 MainWindow seam**
- `tests/ui/test_manual_model_ui.py:448-538`의 `Window`/`world`(X 가족)는 녹음 세션 1개, 실제 `PrivacyPanel`, `window.timer.stop()`(`:478`)를 갖는다.
- 세션 변경 행에는 둘째 세션이 필요하다. bridge tick을 끼우려면 `during`에서 `window._tick()`을 부른다.

**가벼운 대안(기본 버튼만 관찰)**
- fake가 `default` 인자를 기록하는 선례가 있다: `tests/ui/test_live_ui.py:247-254`(`seen[0][1] == QMessageBox.StandardButton.No`).

**helper 공유 선례**
- 다른 시험 모듈에서 helper를 import한 예: `tests/integration/test_cost_cap.py` ← `tests.ui.test_cost_cap_ui`, `tests/integration/test_ai_independent.py` ← `tests.ui.test_secret_lifetime_ui`.
- `Modals`는 모듈 지역 class다. `tests/ui/conftest.py`에는 device-policy 격리 fixture만 있다. pytest-qt(`qtbot`) 사용은 0이다.

**함정**
- `Modals.__init__`은 생성 시점의 `QMessageBox.question`을 실물로 저장한다.
- 같은 모듈에서 module 범위 `env`가 먼저 patch했다면(`test_manual_model_ui.py:137`) `self.real`은 fake가 되어 실제 모달이 열리지 않는다.
- 해결책 후보는 셋이다. 원본을 먼저 잡거나, 별도 모듈·fixture를 쓰거나, 그 행에서 env patch를 풀어야 한다.

### 생존 변이 후보(새 행이 죽여야 할 결함)

| ID | 변이 | 현재 생존 이유 |
| --- | --- | --- |
| ME1 | `confirm_model`이 `a11y.confirm` 대신 `QMessageBox.question(..., default=Yes)`를 직접 쓰거나, 기본 버튼을 Yes로 바꿈 | fake가 `args[2:]`를 보지 않는다. basis F는 `a11y.confirm` 공용 변이만 잡고 models 지역 변경은 못 잡는다 |
| ME2 | 버튼 집합을 `Yes|Cancel` 등으로 바꾸고 `!= No`를 승인으로 판정 → 실제 Esc가 Cancel이 되어 승인 | fake Esc는 No를 돌려준다 |
| ME3 | 모달 중 세션 변경 때 기존 확인을 폐기하거나 거부(세션을 key·검사에 넣는 역방향 변이) | change 행에서 실제 세션 변경이 일어나지 않는다 |
| ME4 | 확인 기록이 세션·전송 쪽에 부수효과를 냄(예: grant 호출, `attestationChanged` 방출, Job 생성) | C 픽스처에 ConsentStore·Job이 없고 grant 0 단언도 없다 |
| ME5 | 모달 뒤 초점 복원 제거·변경(`restore`·`fallback` 제거) | G13 행에는 모달 뒤 초점 단언이 없다(U Tab은 모달 전 초점만 본다) |
| ME6 | 실제 중첩 루프에서 bridge tick이 부른 `show_confirmation`과의 순서 결함 | fake `during`은 직접 호출이고 QTimer 경로를 타지 않는다. 다만 token 대조 제거형(M14)은 U late가 이미 잡는다 |

### 수정 파일 후보

- `tests/ui/test_manual_model_ui.py`: 실제 모달 행(또는 새 fixture). 행마다 Yes·No·Esc 실제 키를 누르고, 모달 중 세션 변경·`window._tick()`·`new_generation()`을 끼운다.
  - oracle은 defaults `(True, True)`, 기록 여부, 상태 문구, grant 0, Job·worker 0이다.
- 선택: `Modals` 공유화. `tests/ui/conftest.py` 또는 새 helper 모듈로 옮기면 `tests/ui/test_basis_a11y_ui.py`(G12 소유)도 바뀐다. 배정 범위는 계약 작성자가 정한다.
- `docs/testing/g13-manual-model-cases.md`: 새 절에 분모·oracle을 적는다. 기존 절은 append-only다(§4 참조).
- 제품 코드는 원칙상 불필요하다.
  - 계약이 원하면 `models.py:731-737`에 `still_current`(화면 token 동일)를 넣는 선택지가 있다.
  - 범위 밖 관찰: `delete_selected`(`models.py:639-658`)는 모달 전(`:641`)에만 `can_modify()`를 본다. `remove_gpu`(`:367-370`)와 달리 모달 뒤 재검사가 없다. `_run`(`:534-537`)은 task만 막는다. 모델 삭제(L 가족) 범위의 후보다.

---

## 2. G13R-09 (f) — T27 "처리한 청크 재전송 0·원격 key 불변"

### 현재 사실

**T27 시험**
- T27은 `tests/unit/test_manual_models.py:968-985`의 `test_t27_terms_refresh_keeps_the_result_key`(`@case("G13-T-27")`)다. 단언은 셋이다.
  - LICENSE를 바꾼 뒤 순수 함수 `local_result_key(before.artifact_digest, "cpu") == local_result_key(after.artifact_digest, "cpu")`(`:979-982`).
  - `== after.artifact_digest + ":cpu"`(`:983`).
  - `registry.evidence(after) is None and registry.evidence(before) is not None`(`:984`).
- 계약 T27(case 문서 `:326`)은 청크 재전송 0, 기존 checkpoint 유지, 새 확인 필요, 원격·요약 config_key 불변을 요구한다. 이 중 시험이 보는 것은 "새 확인 필요"(registry 수준)뿐이다.
- `local_result_key`(`src/recoryn/ui/ai_bridge.py:281-285`)는 `digest + ":" + device`다. 인자가 digest와 device뿐이라, 호출부(`:857`, `service.transcribe(..., config_key=key)` `:870-872`)에 terms를 섞는 변이를 T27은 원리상 못 잡는다.
  - 같은 순수 함수 대조가 I 가족에도 있다: `tests/integration/test_model_bundle.py:1021-1023`.
- M25("terms를 결과 config_key에 추가")는 KILLED 4였다. 그러나 검출 위치는 T27이 아니라 G16-S CT2 명시 계속 행 `tests/ui/test_device_policy_ui.py:445`다(case 문서 `:441`, `:614`).

**제품의 재전송 0 메커니즘** — `AIService.transcribe`(`src/recoryn/app/ai.py:327-`)
- `scope = {"config_key", "language", "origin_ns"}`(`:381`).
- 임시 전사는 `stream_scope == scope`이고 `stream_complete is True`인 가장 최근 draft를 base로 고른다(`:388-397`).
- `seen = processed_chunk_ids`(`:400`), `fresh = fixed_ids - seen`(`:401`)이다. `prepare_clips`는 fresh만 받는다(`:429-438`).
- checkpoint 기록(`:482-490`)에는 `stream_scope`·`resolved_origin_ns`·`processed_chunk_ids`가 들어간다.
- 결론: config_key가 바뀌면 base가 None이 되어 모든 청크를 재전송한다.

**live bridge**
- `_transcribe(provisional=True)`(`ai_bridge.py:744-909`)는 같은 청크 집합이면 건너뛴다(`_live_snapshots`, `:757-762`; 기록 `:895`, 제거 `:1032`).
- 확인이 없으면 `confirmation_status`(`:850-851`)를 돌려준다. 이어서 `operation.finished` → `failed("CONTINUE_PLAN_CHANGED")` → `_live_blocked.add`로 이어진다(`:407-421`, `:907`).
- 재개는 `retry_live()`(`:1027-1034`)뿐이다. 이 함수는 `_confirm_retry()` 모달을 거쳐 nonce·`_live_jobs`·`_live_snapshots`를 초기화한다.

**원격 key**
- `PrivacyBackend.prepare_execution`(`src/recoryn/ui/privacy.py:507-519`)은 원격이면 `snapshot.config_key`를 쓴다.
- `_execution_key`(`:117-129`)는 provider·model·endpoint·location·`local_attestation.artifact_sha256`(Ollama)·context·max tokens·kind·session으로 만든다. G13 필드는 없다.
- 공개 조회: `PrivacyPanel.config_key(kind, session_id=)`(`:1219-1226`).
- 요약 key는 `settings_key = _key([config_key, template])`(`app/ai.py:665`)이고, checkpoint의 `config_key`(`:635-643`, `:719-721`)도 있다.

### 판정

**OPEN.** T27은 순수 함수와 registry만 본다(`tests/unit/test_manual_models.py:968-985`). provider 호출 수나 checkpoint를 공개 경로로 보는 G13 행이 0이다.

### 시험 seam(공개 관측값)

1. **provider 호출 목록**
   - `tests/ui/test_live_ui.py:44-62`의 `Provider.calls`(offset_ms 목록).
   - `ui` fixture(`:109-137`): 실제 MainWindow·DesktopRecorder, `ai_bridge.LocalSTTProcess` → Provider monkeypatch, `window.timer.stop()`.
   - helper: `confirm_model`(`:64-72`), `emit`(`:140-157`), `wait_live`(`:160-171`).
   - 선례 단언: `provider.calls == [0, 2000]`(`:174-196`).
2. **draft checkpoint**
   - `window.ai_bridge.store.active_transcript(session)["coverage"]["checkpoint"]`의 `stream_scope["config_key"]`·`processed_chunk_ids`·`resolved_origin_ns`.
   - 선례: `tests/integration/test_ai_independent.py:545-643`(`test_live_vad_checkpoint_restores_absolute_origin_and_keeps_edit`, `:623`, `:637-639`).
3. **Job 기록**: `service.jobs.list_for_session(session)`(공개)와 `bridge._live_jobs`(비공개).
4. **원격 key**
   - `window.privacy_panel.config_key("stt", session_id=s)`를 확인·terms 갱신 앞뒤로 비교한다.
   - 전송 0의 fake-wire seam: `tests/integration/test_resource_policy.py:80-222`(`Wire.opens`, 실제 Gateway·PrivacyPanel·ConsentStore).

**새 행 골격(제안)**
1. `ui` fixture에서 emit(1) → live → `calls == [0]`.
2. 모델 폴더에 LICENSE를 추가한다. terms만 바뀌고 artifact digest는 같다. fixture 폴더에는 원래 LICENSE가 없다(`test_live_ui.py:118-121`).
3. emit(2) → tick → 확인이 필요해 `_live_blocked`가 되고 `calls`는 그대로 `[0]`이다.
4. 패널에서 새 snapshot을 확인한다. → `retry_live()`(question Yes) → `wait_live`.
5. 결과: `calls == [0, 2000]`, 두 draft의 `stream_scope.config_key`가 같음(`digest:cpu`), `processed_chunk_ids` 2개, `resolved_origin_ns` 유지, `privacy_panel.config_key` 불변.

**oracle 전제(중요)**
- "재전송 0"은 직전 live draft가 `stream_complete: True`(SUCCEEDED)일 때만 성립한다.
- REMOTE_OUTCOME_UNKNOWN 뒤 명시 재개는 `[0, 0, 2000]`으로 재전송하는 것이 현재 계약 동작이다(`tests/ui/test_live_ui.py:229-256`).

### 생존 변이 후보

| ID | 변이 | 현재 생존 이유 |
| --- | --- | --- |
| MF1 | live 호출부만(`if provisional:`) key에 terms·evidence id를 섞음 | T27은 순수 함수만 본다. M25를 잡은 G16-S는 비임시 명시 계속 경로다. 새 행에서는 `[0, 0, 2000]`이 되어 죽는다 |
| MF2 | 새 확인이나 `retry_live`의 nonce가 base 선택을 끊음(예: `scope`에 nonce·evidence 세대를 넣음) | 확인 갱신 뒤 재개를 보는 행이 없다 |
| MF3 | G13 모델 식별자를 원격 `_execution_key`·요약 `settings_key`에 넣음 | 모델 확인과 원격 key의 독립을 단언하는 행이 없다 |
| MF4 | 확인 갱신이 `_live_snapshots`·checkpoint를 지움 | 공개 경로 행이 없다 |

### 수정 파일 후보

- 시험: `tests/ui/test_live_ui.py`(`ui` fixture가 있음) 또는 `tests/ui/test_manual_model_ui.py`. 후자라면 `from tests.ui.test_live_ui import ui, emit, wait_live, confirm_model`로 가져와 쓴다.
  - 원격 key 행은 `tests/integration/test_resource_policy.py` 형태를 따를 수 있다.
- 문서: `docs/testing/g13-manual-model-cases.md` 새 절(T27 공개 경로 관측값).
- 제품 코드 변경은 예상하지 않는다.

---

## 3. G13R-09 (g) — 화자 응답의 bundle digest 결속(T22 대응)

### 현재 사실

**Whisper T22(있음)**
- child(adapter): `whisper_files(self._bundle)`가 bundle을 재hash하고 digest를 돌려준다(`src/recoryn/transcription/adapters.py:139-145`, 저장 `:172`). `facts()`가 `"artifact_digest": self._digest`를 싣는다(`:211-212`).
  - `whisper_files`(`src/recoryn/models/_artifact_io.py:882-923`)는 `_description_entries`로 digest를 재계산·대조하고(`:869-879`), `_exact_listing`을 거친 뒤 파일별 hash를 대조해 `(mapping, handles, digest)`를 돌려준다.
- 부모: `LocalSTTProcess.load`(`src/recoryn/app/inference.py:221-233`)가 `facts["artifact_digest"]`와 `model_evidence.snapshot.artifact_digest`를 비교한다(`:228-229`). 다르면 `close()` 후 `MODEL_CHECKSUM_MISMATCH`다(`:230-232`).
- 시험: `tests/unit/test_manual_models.py:832-849`(`_call`이 `"f"*64`를 돌려주도록 patch → 거부와 `closed == [True]`).

**화자(결속 없음)**
- 응답 계약은 `DiarizationResult`(`src/recoryn/diarization/contracts.py:104-140`)다. 필드는 `turns, complete, cancelled, error_code, audio_sha256, model_manifest_sha256, warnings`이고 digest 필드는 `sha256()`로 형식만 검사한다(`:132-134`).
  - **`providers/contracts.py`에는 화자 타입이 없다.** STT·요약 계약만 있다(`STTResult` `:245-256`). 동반 수정 대상은 `diarization/contracts.py`이며, F6(case 문서 `:674`)도 그렇게 적었다. 배정표(`docs/collaboration/assignments.md:534`)는 "contracts.py 동반"으로만 적었다.
- child: `backend.compute`(`src/recoryn/diarization/backend.py:97-206`)
  - `bundle_models(bundle)`(`:83-94`)가 `diarization_files`를 부른다.
  - 응답은 `model_manifest_sha256=config.manifest_sha256`이다(`:201-206`). 부모가 넘긴 config 값을 되돌린 것일 뿐 읽은 bytes에서 나온 값이 아니다.
  - `diarization_files`(`_artifact_io.py:926-938`)는 `_description_entries`가 계산한 digest를 **`_`로 버린다**(`:929`).
- 부모: `_decode`(`src/recoryn/diarization/process.py:64-98`)
  - 정확한 key 집합 7개를 요구한다(`:69-78`). 키가 하나 늘면 기존 decode 시험이 바뀐다.
  - `model_manifest_sha256 != manifest_hash`이면 `DIARIZATION_RESULT_INVALID`다(`:84`, `:98`). 호출부는 `self.config.manifest_sha256`을 넘긴다(`:224-231`). 결국 config를 config와 비교하는 동어반복이다.
- bridge: `ai_bridge.py:1112-1116`이 다시 `config.manifest_sha256`과 비교하고, checkpoint에 `manifest_sha256`을 기록한다(`:1121-1125`).
- 부모 쪽 사전 방어(있음)
  - `_seal`(`process.py:251-276`)이 엄격 재검증 snapshot과 evidence의 `(root_identity, artifact_digest, terms_digest)`를 대조한 뒤 `acquire`한다.
  - child 측 `diarization_files`는 이름 목록과 hash를 대조한다.
- bundle digest의 범위: `embedding.onnx`·`manifest.json`·`segmentation.onnx`(`src/recoryn/models/artifacts.py:48`, `_artifact_io.py:413-439`). manifest SHA보다 넓은 식별자다. license는 terms에 속한다.
- process 결선: `OwnedDiarization` → `LocalDiarizationProcess(self.config, model_evidence=self.evidence)`(`ai_bridge.py:275`). child 인자는 `self._bundle.description()`(`process.py:211`)이다.

### 판정

**OPEN.** 화자 응답에는 bundle digest 필드도, 부모의 evidence 대조도 없다.
- 근거: `diarization/backend.py:201-206`, `diarization/process.py:84`, `:224-231`, `models/_artifact_io.py:929`.

### 시험 seam

- Whisper T22 선례: `tests/unit/test_manual_models.py:832-849`.
- 화자 응답 decode 변이 표: `tests/integration/test_diarization_independent.py:390-437`(`test_parent_rejects_cross_input_or_malformed_byte_reply`, `process._decode(...)` 직접 호출, mutation 파라미터 `audio_hash`·`manifest_hash`…). 여기에 `artifact_digest` 변이를 추가할 수 있다.
- 화자 `_seal` seam: MX11 KILLED 위치 `tests/integration/test_model_bundle.py:381`.
- `diarization_files` 직접 호출(반환형을 바꾸면 영향받음): `tests/integration/test_model_bundle.py:582`, `tests/unit/test_manual_models.py:1237-1240`.
- `DiarizationResult`를 직접 만드는 fake. 새 필드 기본값이 `""`이면 생성자 호출은 유지된다. bridge가 대조를 시작하면 기대값이 바뀐다.
  - `tests/contract/test_diarization_contract.py:389`
  - `tests/integration/test_diarization_independent.py:326`, `:416`, `:510`
  - `tests/integration/test_ai_independent.py:748`
  - `tests/integration/test_selection_version_cas.py:711`
  - `tests/ui/test_live_ui.py:428`
  - `tests/unit/test_diarization.py:275`

### 생존 변이 후보

| ID | 변이 | 현재 상태 |
| --- | --- | --- |
| MG1 | 부모가 child에 다른 bundle의 description을 넘김(이전 evidence의 봉인 사본, 다른 확인) | child는 그 bundle을 성실히 검증·계산하고 응답은 config manifest SHA다 → 부모 수락. 현재 생존이 예상된다. 새 행의 1차 표적 |
| MG2 | 새 필드를 넣었지만 부모가 evidence가 아니라 config·description 값과 비교(동어반복 재현) | T22형 "f"*64 대체 응답 행이 있어야 죽는다 |
| MG3 | 불일치 때 거부만 하고 결과를 버리지 않음, 또는 child 정리 누락 | Whisper T22는 `close()`를 단언한다. 화자는 `finally: _reap()`(`process.py:244-249`)가 있으나 불일치 행의 정리 단언이 필요하다 |
| MG4(동치 주의) | child가 재hash 값 대신 description의 `artifact_digest`를 그대로 보고 | `_description_entries`(`_artifact_io.py:869-879`)가 entries로 digest를 재계산해 같아야 통과시키므로 정상 경로에서 동치다. 응답 결속이 막는 것은 부모→child 채널 혼동·교체이고, child의 hash 생략은 막지 못한다(Whisper T22도 같은 한계) |
| MG5 | child가 `config.manifest_sha256`과 bundle `manifest.json` entry SHA의 일치를 보지 않음(현재도 없음) | 부모가 config와 bundle을 엇갈려 넘겨도 child는 모른다. 교차 검사 추가 후보 |

### 수정 파일·필드 후보(제안만)

- `src/recoryn/diarization/contracts.py:104-140`: `DiarizationResult`에 `model_artifact_digest: str = ""`를 추가하고 `__post_init__` digest 검사 루프(`:132-134`)에 포함한다.
- `src/recoryn/models/_artifact_io.py:926-938`: `diarization_files`가 digest도 돌려준다(`whisper_files`처럼 tuple). 또는 별도 함수를 둔다. 호출부는 `backend.bundle_models`와 시험 2곳이다.
- `src/recoryn/diarization/backend.py:83-94`, `:115`, `:201-206`: 재hash digest를 결과에 싣는다. MG5 교차 검사를 넣는다면 여기다.
- `src/recoryn/diarization/process.py:64-98`, `:224-231`
  - `_decode`의 key 집합에 새 필드를 넣는다.
  - 기대 digest 인자는 `self.model_evidence.snapshot.artifact_digest`, 또는 같은 값인 `self._bundle.snapshot.artifact_digest`다.
  - 오류 코드는 계약 결정이다. 후보는 Whisper식 `MODEL_CHECKSUM_MISMATCH`, 화자 도메인 `DIARIZATION_MODEL_CHECKSUM`(`process.py:275`), decode 실패 `DIARIZATION_RESULT_INVALID`다.
- 선택: `src/recoryn/ui/ai_bridge.py:1112-1125`. bridge 2차 대조를 하거나 checkpoint에 `artifact_digest`를 기록한다. 기록하면 저장 형식이 바뀌므로 계약 결정이다.
- `process.py:35-61`의 `_worker`는 `asdict(result)`로 직렬화하므로 변경이 필요 없다.

---

## 4. G13R1-04 — vocabulary 동시 존재 거부와 외부 게이트 문구(문서만)

### 현재 사실(고칠 문장)

**`docs/testing/g13-manual-model-cases.md`**

`:506` — §FIX1 F1 "계약 §4.1 정정(G13R-01)" 문단. 고칠 원문 둘:
- "따라서 G13의 Whisper load 입력 집합은 **필수 `config.json`·`model.bin`·`tokenizer.json`, 선택 `preprocessor_config.json`(없으면 고정 `{}`)·`vocabulary.json`·`vocabulary.txt`(둘 중 하나만)**이다."
  - "따라서"가 SDK 근거(`utils.py:91-97`, `transcribe.py:674-696`)에서 "둘 중 하나만"을 끌어낸다.
  - 실측(검토 `:296-297`)은 다르다. 두 파일이 다 있으면 CT2는 json을 쓰고 txt를 무시한다.
- "실제 CTranslate2가 `files`의 `vocabulary.txt`를 읽는지는 실가중치 외부 게이트(NOT_RUN)다."
  - 합성 가중치 수준에서는 이미 실행됐다(검토 `:256-258`).

`:679` — §FIX1 F6 bullet. 고칠 원문:
- "추가로 실제 CTranslate2의 `vocabulary.txt` `files` 읽기, 수 GB 모델 재사용 사본의 실행 내내 TEMP 점유, 실장비 녹음+실시간 전사+대형 모델 동시 게이트가 있다."
- 외부 게이트는 "실가중치·실모델 파일 목록"으로 좁힌다.

`:483` — F1 표 G13R-01 행. 선택적 보강:
- "둘 다 있으면 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다."
- 구현 서술로는 맞다. "(SDK 동작이 아닌 G13 정책)" 표시를 붙일지는 계약 작성자가 정한다.

고치지 않는 행:
- `:466`(§구현 결과 §8 "실가중치를 읽는지")은 이미 실가중치로 한정돼 있다.
- `:58`(승인 원문 §4.1, vocabulary.json만 열거)은 승인 원문이다. 바이트를 고정하며, 승인 원문 해시는 검토 `:205-207`에 있다. `:506`이 이미 정정했다.

**문서 관례**
- 이 문서는 append-only다(`:351`, `:475`: "위의 … 그대로 두고 이 절만 추가했다. 이 절이 …와 다르면 이 절이 현재 상태다").
- `:483`·`:506`·`:679`를 제자리에서 고치면 관례가 깨진다. 새 절(예: §G-P13b)에서 해당 행을 인용해 정정하는 방식이 관례와 맞는다. 결정은 계약 작성자 몫이다.

**`docs/reviews/g13-manual-model-review.md`** — 고칠 대상이 아니다.
- 본문은 동결이다(`:197`: "위 본문은 바꾸지 않았다", LF SHA-256 `f6ff6938…66d9`).
- `:73`(G13R-01 권고 "둘이 함께 있으면 거부한다.")이 거부 정책의 출처가 검토자 자신의 권고였음을 보여 준다.
- `:187`(§6 "특히 model.bin reader와 `vocabulary.txt`")은 R3(`:256-258`)이 갱신했다.
- `:258`·`:296-298`·`:348-355`는 지적 자체이며 정확하다. `:361`(R7)은 정정 방향과 일치한다.
- 이 문서는 정정 결과를 다음 RECHECK 절에서 검토자가 CLOSED로 적는 곳이다.

**`docs/collaboration/assignments.md:534`**
- G-P13b 행이 G13R1-04 정정 방향을 이미 문구로 담고 있다. 오케스트레이터 소유다.

**제품 코드**
- 거부 지점: `src/recoryn/models/_artifact_io.py:321-322`(`if all(... WHISPER_VOCABULARIES) → ArtifactError("CAPABILITY_UNSUPPORTED", "VOCABULARY_AMBIGUOUS")`).
- 상수: `src/recoryn/models/artifacts.py:40-41`.
- 코드 주석도 걸린다. `src/recoryn/models/artifacts.py:37-39`가 "so both vocabulary forms are optional loader inputs; **a folder holding both is ambiguous and refused**."라고 쓴다.
  - "ambiguous"는 SDK가 모호하다는 뜻으로 읽힌다. 정정할지는 선택이다. 예: "the SDK uses vocabulary.json and ignores the txt; G13 refuses so an unused input never enters the confirmed digest".
- detail 코드 `VOCABULARY_AMBIGUOUS`는 바꾸지 않는 편이 맞다.
  - X-08이 단언한다(`tests/unit/test_manual_models.py:1070-1076`). UI도 원문을 표시한다(`ui/models.py:697-698`, "모델 파일을 확인할 수 없습니다: " + detail).
  - 이름을 바꾸면 동작 변경이 되어 "문서만" 범위를 벗어난다.
- 정책은 시험된다. F03 "두 vocabulary 동시 허용" KILLED(case 문서 `:627`).

### 판정

**OPEN.** `:506`·`:679`의 문장이 FIX1 그대로다. case 문서는 F7(`:683-702`)에서 끝나고, 그 뒤 정정 절이 없다. 커밋 `3566862` 이후 이 문서를 바꾼 커밋은 0이다.

### 시험 seam

- 해당 없음(문서 정정). 기존 X-08(`tests/unit/test_manual_models.py:1070-1076`)과 F03이 정책을 이미 고정한다.

### 생존 변이 후보

- 해당 없음(문서 정정). 계약이 대안(둘 다 있을 때 txt를 digest·사본·매핑에서 빼고 json만 사용, 검토 `:355`)을 택하면 그때 새 행과 변이가 필요하다. 이는 C00 결정 사항이다.

### 수정 파일 후보

- `docs/testing/g13-manual-model-cases.md`: 새 절에서 `:483`·`:506`·`:679`를 정정한다.
- 선택: `src/recoryn/models/artifacts.py:37-39` 주석.
- 검토 문서와 배정표는 작성자 수정 대상이 아니다.
