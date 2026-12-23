RESEARCH_WARNING: DONE

# GS-P01 공유 경고 슬롯(`MainWindow.warning`) 조사 — R2-O1 · G05R-07 · G01BR-16(c)

- 기준: HEAD `cf1e561`. 작업 트리의 src/tests는 HEAD와 같다. 미추적 파일 4건은 무관하다.
- 방법: 정적 읽기만 했다. 시험·변이 실행 0, Git 쓰기 0이다. 쓰기는 이 파일 하나다.
- 이 조사가 쓴 근거 표기:
  - **[확인]** 이 세션이 소스나 시험 행을 직접 읽었다.
  - **[추론]** 정적 추론이며 실행하지 않았다.
  - **[인용]** 재감사(`build/gs-p01-reaudit/`)나 검토 문서의 실행 결과를 옮겼다.
  - **[build]** 저장소 정본이 아닌 build 증거다.
- 줄 번호는 모두 `src/recoryn/ui/main.py`(HEAD) 기준이다. 다른 파일은 경로를 적었다.

---

## 0. 핵심 결론(요약)

1. 경고 슬롯 쓰기는 **main.py 한 파일 안에만** 있다(`src/` 전체 grep). 쓰기 방식은 세 가지다.
   - `_alert`(1456-1458): alert를 설정한다. 호출은 `_tick`의 3곳이다.
   - `_announce`(1187-1191): alert를 존중한다. 호출은 5곳이다.
   - 직접 `warning.setText`: 11곳이다. 초기 문구 1곳은 따로 친다. 이 11곳은 **모두 alert를 무시한다**. [확인]
2. **새 관찰(정적):** 실제 `DesktopRecorder.observations()`는 `_health`를 비우지 않는다(`app/desktop.py:357-359`). `_health`는 `start()`에서만 지워진다(`:124-126`).
   - 그래서 제품에서 장치 alert는 첫 경고 사건부터 다음 녹음 시작까지 **매 tick(250 ms) 다시 쓰인다.** 정지와 삭제 뒤에도 그렇다.
   - 재감사와 G05 시험의 "일회성 장치 alert"는 시험 fixture `device_alert`(`tests/ui/test_pending_deletion_ui.py:731-741`)가 사건을 한 번만 내는 모델이다.
   - 따라서 R2-O1의 실제 영향은 두 가지로 갈린다.
     - 일회성 alert: alert가 영구히 사라진다.
     - 재주장 alert: alert는 ≤1 tick 동안 가려진다. 그다음 **작업 실패 문구가 사라져 결과를 볼 수 없다.**
   - 계약은 두 경우와 "다음 tick 뒤" 관측을 모두 다뤄야 한다. [확인 + 추론(미실행)]
3. 공통 실패 처리 `operation.failure`(472-480)의 478행은 alert를 덮어쓴다. 고치는 방법은 세 가지가 겹친다.
   - alert guard
   - 결과 별도 영역
   - 삭제 실패 뒤 재조회

   삭제 **성공** 경로는 `_adopt_pending`과 `refresh_sessions`(→`_refresh_pending`)로 재조회한다. **실패** 경로는 둘 다 하지 않는다. [확인]
4. PRIV-QTIMER-S3 후보(`build/priv-qtimer-s3/candidate`, 배정표상 미배정)는 같은 `failure` 본문을 고친다.
   - `failure` 첫머리에 `if not a11y.alive(self): return`을 넣는다.
   - `success` 꼬리와 `closed`도 함께 고친다.

   그래서 R2-O1과 글자 단위로 충돌한다. **PRIV-QTIMER-S3 → GS-P01 직렬**이 필요하다. [build 확인]
5. G05R-07의 두 분기는 현재 제품에서 정상이다. 변이가 살아남은 이유는 이렇다.
   - NOT_FOUND 행(FIX2-0000)에는 alert가 없다. 그래서 `_announce`와 `setText`가 같은 결과를 낸다.
   - 대기·행 없음 분기는 **alert가 없을 때의 문구조차 단언하는 시험이 0건이다.** [확인]
6. G01BR-16(c)의 상태를 정리하면 다음과 같다.
   - 문구 "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"(`app/status.py:37-38`)는 indicator에 나온다.
   - 나오는 경로는 사용자 일시정지 완료와 부분 시작 실패 뒤 PAUSED, 그리고 그 뒤의 tick이다.
   - 이 문구를 단언하는 시험은 0건이다.
   - `test_recovery_ui.py:468`은 복구 검토 details(`app/recovery.py:171`)의 다른 문구다.
   - (b)는 `test_recovery_ui.py:432`가 시작 화면의 정확한 문구를 단언하므로 충족이다. [확인]

---

## 1. `warning`에 쓰는 모든 경로

### 1.1 쓰기 경로 표 [확인]

- "alert 존중": `_alert_text`가 지금 표시 중이면 쓰지 않는지(1189 guard)를 뜻한다.
- "지속성": 다음 tick에 그 문구를 다시 쓰는지를 뜻한다.
- "결과 별도 영역": 같은 결과가 경고 슬롯 밖에도 표시되는지를 뜻한다.

| ID | 행 | 사건(함수) | 문구 | alert 존중 | 지속성 | 결과 별도 영역 | 기존 시험 단언 |
|---|---|---|---|---|---|---|---|
| W0 | 287-289 | 창 생성 초기값(`_build`) | "녹음 전 참여자 동의와 적용 규정을 확인하세요. 외부 전송은 기본 차단됩니다." | 해당 없음 | 처음 덮이면 다시 나오지 않음 | 없음 | `test_recovery_ui.py:34,432` 정확 비교 |
| W1 | 434 | `_power_event("suspend")` | "절전 알림 · 캡처와 저장 종료 확인 중입니다." | **무시** | 일회성 | `history_status`(427)는 다른 내용이다 | 없음 |
| W2 | 436-439 | `_power_event("resume")` | "절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. 중단 구간은 복원되지 않습니다." | **무시** | 일회성 | 없음 | 없음(`test_capture_start_ui.py:436-437`은 indicator만 본다) |
| W3 | 478 | `operation.failure`, 모든 제어 작업 실패 | "작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요." | **무시**(R2-O1) | 일회성 | 캡처 요청 중이면 indicator만 갱신(475-477) | `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531,691`(모두 alert 없음, 부분 문자열) |
| W4 | 530 | `refresh_devices.show` 성공 | "장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요." | **무시** | 일회성 | 콤보 재구성 | 없음 |
| W5 | 542-544 | `start_recording` 동기 전제 실패(장치 미선택) | "장치를 새로고침한 뒤 녹음할 마이크 또는 시스템 출력을 선택하세요." | **무시** | 일회성 | 없음 | `test_desktop_ui.py:51` "선택" 포함 |
| W6 | 561 | `start_recording.started` 성공 | "AI 실패는 원본 저장을 중단시키지 않습니다." | **무시** | 일회성 | indicator | `test_capture_start_ui.py:554`(부정 단언만) |
| W7 | 807 | `_show_refusal`(복구·확정 거부, 검사 오류 동기 경로 865) | `_REFUSALS[code]` | **무시** | 일회성. 직후 `refresh_sessions`(808) | 없음 | `test_recovery_ui.py:613` 정확 비교, `:742` 부분 |
| W8 | 899-901 | `recover_selected.done` | "복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다." | **무시** | 일회성 | `details`(898) | `test_recovery_ui.py:470` 부분 |
| W9 | 971-978 | `finalize_selected.done` | 3가지 변형(이미 확정됨/판정 보류/확정함) | **무시** | 일회성 | `details`(970) | `test_recovery_ui.py:566`, `test_track_health_ui.py:81` 부분 |
| W10 | 997 | `export_selected` 성공 | "오디오 내보내기 완료: {destination}" | **무시** | 일회성 | 없음 | `test_recovery_ui.py:575` startswith. FIX2-0001은 이 문구를 "다른 안내"로 쓴다 |
| W11 | 1466 | `closeEvent` 중 busy | "현재 작업의 확인을 기다린 뒤 닫아주세요." | **무시** | 일회성 | 없음 | 없음 |
| N1 | 1034 | `_delete_result` 완료 | "로컬 삭제를 완료했습니다." | 존중(`_announce`) | 일회성 | `deletion_status`에 `_completion_note`(1030-1032 → 1195) | FIX2-0003(alert 유지) |
| N2 | 1046-1048 | `_delete_result` 대기 + 목록 행 없음 | "삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다." | 존중 | 일회성 | **이 결과 자체는 없다.** snapshot이 error면 `deletion_status`에 "삭제 이력 확인 불가 · …"(1197-1203)만 나온다 | **0건**(문구 grep 0) |
| N3 | 1052 | `_delete_result` NOT_FOUND | `_REFUSALS["NOT_FOUND"]` "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다." | 존중 | 일회성 | **없다**(목록 갱신만) | FIX2-0000(`:814`, alert 없음, 정확 비교) |
| N4 | 1220 | `_show_pending_deletions(announce=True)`(대기 + 행 있음 1043, 재시도 미완료 1297) | "삭제 대기 N건 · …" | 존중 | 일회성. tick은 `announce=False`(1454) | `deletion_status`(1221) | FIX1-0008, FIX2-0002(alert 유지), `test_live_ui.py:334`·`test_desktop_independent.py:849`(alert 없음) |
| N5 | 1293 | `_retry_done` 완료 | "로컬 원본·기록 삭제 완료 {n}건 · …" | 존중 | 일회성 | `deletion_status` | G05-UI 행(`deletion_status` "삭제 완료 1건", `:320`) |
| AL1 | 1419-1421 | `_tick` 장치 건강 사건 | "장치 상태: {code}" | alert 설정 | **매 tick 재주장**(§1.2) | 없음 | `device_alert`(`:740`), FIX1-0007, `test_desktop_independent.py:385`(부정) |
| AL2 | 1429-1431 | `_tick` storage_failed(녹음 객체 있음) | "확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요." | alert 설정 | 녹음 객체가 남아 있는 동안 매 tick | indicator "저장 오류 · …"(1430) | FIX2-0002(`:880,883`) |
| AL3 | 1432-1435 | `_tick` dropped_frames>0(녹음 객체 있음) | "오디오 저장 큐 포화로 유실된 프레임이 있습니다. 건강 정보에 누계를 보존합니다." | alert 설정 | 같음 | track_health(1428) | FIX1-0006(`:697-728`, 실제 timer) |

- `_announce`의 guard 의미(1189) [확인]: `_alert_text is not None and warning.text() == _alert_text`일 때만 쓰지 않는다.
  - 직접 쓰기(W*)가 alert를 한 번 덮으면 guard가 풀린다.
  - 그 뒤 `_announce`는 다음 tick이 alert를 다시 쓸 때까지 자유롭게 쓴다.
  - `_alert_text`는 지워지는 곳이 없다(grep).
- G05 계약 문서의 규칙 [확인]:
  - `docs/testing/g05-pending-deletion-cases.md:454`: 사용자 삭제·재시도 결과만 `warning`에 알린다. alert 중에는 덮지 않고 `deletion_status`에 표시한다.
  - 같은 문서 `:495`: 그동안의 삭제 결과는 `deletion_status`와 목록 항목으로만 보인다.
  - 같은 문서 `:503`: NOT_FOUND도 alert를 덮지 않는다.

### 1.2 alert의 지속성: 시험 모델과 제품 모델의 차이 [확인 + 추론]

| 항목 | 근거 | 결과 |
|---|---|---|
| 장치 alert의 원천 | `_tick` 1419: `blocks, health = self.recorder.observations()`. `if health:`이면 매 tick `_alert(...)`를 부른다 | 원천 목록이 비지 않으면 매 tick 다시 쓴다 |
| `DesktopRecorder.observations` | `app/desktop.py:357-359`의 `return dict(self._meters), list(self._health)`. 복사본을 돌려주며 **소거하지 않는다** | — |
| `_health` 추가와 소거 | 추가: `_on_health` 230-233(경고 사건만, 256개로 제한). 소거: `start()` 124-126 **한 곳뿐**. pause, resume(`_begin_run` 72-79), stop, close는 지우지 않는다 | 첫 경고 사건부터 다음 녹음 시작까지 남는다. 정지·삭제 뒤에도 남는다 |
| 시험 fixture `device_alert` | `test_pending_deletion_ui.py:731-741`. 사건 1개를 pop한 뒤 원래 `observations`에 위임한다. 쓰는 녹음기는 `DesktopRecorder(library, forbidden)`이라 `_health`가 비어 있다 | **일회성** 모델이다. 그 뒤 tick은 경고 슬롯에 쓰지 않는다 |
| storage와 drop alert | 1422 `recording = self.recorder.recording`이 None이 아닐 때만 쓴다. 삭제가 현재 세션이면 1021에서 None으로 만든다 | 녹음 객체가 있는 동안 매 tick 다시 쓴다 |
| 같은 tick의 우선순위 | 1421(장치) 다음에 1431과 1433(저장·유실)을 쓴다 | 둘 다 있으면 나중에 쓴 저장·유실이 `_alert_text`가 된다 |
| 종료 요청 뒤 | 1412-1414: `_closing_requested`이면 `_request_history()` 뒤에 return한다 | 종료 요청 뒤에는 alert를 다시 쓰지 않는다. close가 실패해도 마찬가지다(`_closing_requested`는 True로 남는다) |
| 시험 timer | 대부분의 UI 시험은 `window.timer.stop()`(예: `Windows.open` `:105`)을 부르고 `_tick()`을 직접 부른다 | 다시 쓰는 시점은 시험이 정한다 |

**결론(추론, 미실행):** 제품에서 장치 이상이 한 번 나면 다음 녹음 시작까지 경고 슬롯은 장치 alert가 차지한다. 그동안 W3~W11의 결과 문구는 최대 1 tick(≤250 ms) 동안만 보인다.

- W8·W9는 `details`에, 삭제 결과는 `deletion_status`에 남는다.
- **W3(실패), W4, W6, W7, W10, W1, W2, W5, W11은 슬롯 밖에 남는 곳이 없다.**
- R2-O1의 제품 영향은 "alert 가림"보다 "실패 결과를 볼 수 없음"이 크다.
- 확인 방법 제안: 실제 `DesktopRecorder._on_health(track, {"event": "error", "code": "X"})`를 주입한다. `recording`이 None이어도 추가된다(186-189, 220-233의 조건이 None과 None으로 일치). 그다음 `_tick()`을 2회 불러 재주장을 관측한다.

---

## 2. `operation()` 호출 지점과 실패 code

### 2.1 호출 지점 [확인]

`ui/ai_bridge.py:371`의 `operation`은 별개의 함수다. 이 함수는 실패를 `panel.job_status`에 쓴다(429). `ui/content.py`는 주입받은 `operation`을 쓴다(92). 아래 표는 `MainWindow.operation`만 다룬다.

| # | 호출 행 | 사용자 사건 | action(worker) | done(성공) | done이 쓰는 표시 | 실패 때 특이점 |
|---|---|---|---|---|---|---|
| C1 | 452 | 절전 알림 뒤 `_drain_power` | `power.suspend` | `paused` 447-450 | indicator "Ⅱ 절전 일시정지 · …"(449), `refresh_sessions` | `_capture_request`가 None이라 W3만 쓴다. `resume_required`는 이미 True다(`app/power.py:27`) |
| C2 | 532 | 장치 새로고침 | `list_devices` | `show` 523-530 | 콤보, W4 | W3 |
| C3 | 566 | 녹음 시작 | `probe_device` + `recorder.start` | `started` 557-562 | indicator, W6, `refresh_sessions` | 475-477에서 `_capture_request`를 해제하고 indicator를 갱신한다. 부분 시작 실패면 PAUSED가 되어 (c) 문구가 나온다(§5) |
| C4 | 580 | 일시정지/재개 | `power.resume` / `recorder.pause` | `done` 573-576 | indicator, `refresh_sessions` | 같음(PAUSING/STARTING 해제) |
| C5 | 598 | 정지 | `recorder.stop` | `done` 586-594 | indicator 588-592 | 같음(STOPPING) |
| C6 | 853 | 트랙 건강 상세 | `capture_health` + details | `done` 826-851 | details | **실패해도 details가 "건강 이력 확인 중 · …"(818)로 남는다**(관찰) |
| C7 | 903 | 복구 검토 | `recover_session`. `StateConflict`·`KeyError`는 `_refusal`(798-804)이 dict로 바꿔 **성공 경로**로 보낸다 | `done` 884-901 | W7 또는 details + W8 | 그 밖의 예외만 W3로 간다 |
| C8 | 980 | 세션 확정 | (현재 세션이면 `recorder.close`) + `finalize_unfinished` | `done` 958-978 | W7 또는 W9 + details | 같음 |
| C9 | 996 | 오디오 내보내기 | `cli._export` | lambda W10 | W10 | W3 |
| C10 | 1025 | 세션 삭제 | `before_delete`, (현재 세션이면 `recorder.close`), `delete_session`, 이어서 `_observe_pending()` | `_delete_result` 1027-1060 | N1~N4, `_adopt_pending`, `refresh_sessions` | **W3만 쓴다.** `_adopt_pending`과 `refresh_sessions` 및 `_refresh_pending` 호출이 0회다 |
| C11 | 1252 | 대기 재시도(선택/모두) | `_retry_one`×n(1265에서 항목별로 모든 Exception을 잡는다) + `_observe_pending` | `_retry_done` 1271-1298 | N4, N5, `refresh_sessions` | Task 실패는 사실상 `_observe_pending`이 잡지 않는 예외(ValueError·OSError·sqlite3.Error 밖)일 때뿐이다 [추론] |
| C12 | 1498 | 창 닫기 | `shutdown` 1489-1496 | `closed` 1481-1487 | — | W3를 쓴다. `_closing_requested=True`가 남아 tick이 alert를 다시 쓰지 않고, `refresh_sessions`도 아무것도 하지 않는다(602). central은 비활성이다(1479) |

### 2.2 실패 code 결정 규칙(`ui/tasks.py:68-84`) [확인]

1. 먼저 `code = getattr(error, "code", None)`로 둔다.
2. `isinstance(error, (StateConflict, ValidationError, RecordingError)) and len(error.args) == 1`이고 `args[0] in SAFE_CODES`이면 `code = args[0]`이다.
3. 그 결과 code가 문자열이 아니거나 `SAFE_CODES`에 없으면 `"OPERATION_FAILED_MEDIA_PRESERVED"`다.

| 예외(발생 위치) | 형 | SAFE_CODES | 현재 UI code |
|---|---|---|---|
| `DELETION_HISTORY_UNAVAILABLE`(`storage/deletion_history.py:41,92,…,352`, `library.py:3371,3379`) | `ValidationError` | **없음** | OPERATION_FAILED_MEDIA_PRESERVED |
| `DELETE_HISTORY_CONFLICT`(`library.py:3397,3416,3689,3830,3845`) | `StateConflict` | **없음** | 같음 |
| `CAPTURE_ACK_PENDING`, `WRITER_ACK_PENDING`, `MODEL_DOWNLOAD_ACK_PENDING` 등 | `RecordingError` / `StateConflict` | 있음(`tasks.py:38-41`) | 그대로 |
| 임의 예외(비밀 문자열 포함) | 기타 | — | 일반 코드(`test_desktop_ui.py:57-70`, `test_desktop_independent.py:457-469`가 고정) |

- `delete_session` docstring은 "Storage exceptions propagate as before"라고 적는다(`library.py:3333`). 의도(intent)를 기록한 뒤 예외가 날 수 있다는 뜻이다. 그러면 실패 뒤 대기 목록이 오래된 상태로 남는다. 재조회가 필요한 근거다. [확인 + 추론]
- `Task` 사용처는 `ui/main.py:62`, `ui/ai_bridge.py:404,1205`, `ui/models.py:436,539`다. SAFE_CODES를 바꾸면 세 곳에 모두 영향이 간다. 이를 고정하는 시험은 `test_gpu_runtime.py:903-922`와 `test_desktop_independent.py:457-469`다. [확인]
- 같은 코드를 이미 닫힌 코드로 매핑하는 선례가 있다. [확인]
  - `_observe_pending` 1062-1070: 두 코드 밖은 `DELETION_HISTORY_UNAVAILABLE`로 닫는다.
  - `_retry_one` 1265-1268: `_DELETION_REASONS`의 키만 남기고 나머지는 `OPERATION_FAILED`로 둔다.
  - `_DELETION_REASONS`(84-85)는 두 코드의 한국어 문구를 이미 갖고 있다.
- 관찰(범위 밖): `ai_bridge.operation.guarded`(386-394)는 `StateConflict("DELETION_HISTORY_UNAVAILABLE")`만 매핑한다. 저장 계층은 같은 코드를 `ValidationError`로 낸다. 불일치 가능성이 있고 G-P12c 경계다. [확인 + 추론]

### 2.3 삭제: 성공 경로와 실패 경로의 재조회 차이 [확인]

| 단계 | 성공(`_delete_result`) | 실패(`failure`) |
|---|---|---|
| worker 안 관측 | `_observe_pending()` 결과를 반환한다(1023) | 예외 때문에 관측하지 않는다 |
| 대기 목록 반영 | `_adopt_pending(start, snapshot)`(1037). 세대가 같을 때만 적용한다(1103-1109) | 없음 |
| 전체 재조회 | `refresh_sessions()`(1055)가 inventory, `_refresh_pending`(616), 선택 갱신을 한다 | 없음 |
| 결과 문구 | `_announce`(alert 존중) + `deletion_status` | W3 직접 쓰기(alert 무시) |
| 재시도 버튼 | 재조회가 error면 `_pending_unconfirmed=True`라서 비활성이다(499-501) | 이전 상태를 유지한다 |
| 재감사 관측 | — | `refresh_sessions` 0회, `_refresh_pending` 0회 [인용 R1] |

---

## 3. PRIV-QTIMER-S3와 R2-O1의 관계

| 항목 | 내용 | 근거 |
|---|---|---|
| 배정표 상태 | `OPEN_S3_OBSERVATION`, "미배정 후속 관측"이다. 내용: ui/main.py 468행에서 1482행으로 이어지는 종료 callback이 삭제된 QTimer에 접근해 RuntimeError를 stderr에 남긴다 | `assignments.md:118` [확인] |
| 출처 | PRIV-FLAKY-02 작성자 log의 `success468 → closed1482 → timer.stop()`이다. 단언 실패가 아닌 stderr다 | `docs/reviews/priv-flaky-02-review.md:15,54-60` [확인] |
| 원인(진단) | shutdown이 창 자식 pool에서 도는 동안 `deleteLater`로 창이 파괴된다. 그 뒤 queued `finished`가 `success → closed`에서 삭제된 `self.timer`를 호출한다. 실패 완료도 삭제된 `warning`(QLabel)을 건드린다(QT-S3-07/08). receiver context 없는 closure 연결이라 연결이 끊기지 않는다 | `build/priv-qtimer-s3/diagnosis.md:1,10-29` [build] |
| 후보 수정 | `src/recoryn/ui/main.py`만 고친다. 다음 diff는 이 세션이 확인했다. ① `success`는 `done(result)` 뒤의 `_update_controls`와 `_drain_power`를 `if a11y.alive(self):` 안에 둔다. ② **`failure`는 bookkeeping 직후 `if not a11y.alive(self): return`을 둔다.** ③ `closed`는 `a11y.alive(self.timer)`일 때만 `timer.stop()`을 부르고, filter 제거와 `_closing=True`는 항상 하며, `self.close()`는 alive일 때만 부른다 | `git diff --no-index`로 HEAD와 `build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py` 비교(+11/−4) [build 확인] |
| 후보 시험 | `tests/ui/test_desktop_ui.py::test_close_completion_never_touches_a_destroyed_window[QT-S3-01..08]`, 변이 M1~M6. **QT-S3-05/06(실패·창 살아 있음)은 "경고에 `OPERATION_FAILED_MEDIA_PRESERVED`"를 기대한다** | `build/priv-qtimer-s3/case-space-draft.md:36-45` [build] |
| R2-O1과 같은 함수를 고치는 이유 | R2-O1의 대상은 `failure`의 478행과 그 앞뒤다. PRIV-QTIMER는 같은 `failure`의 473-475 사이에 조기 return을 넣는다. 두 변경이 같은 hunk에 들어간다. 또 R2-O1이 새로 넣는 결과 영역 쓰기, 재조회, 상태 갱신은 모두 Qt 접근이다. 그래서 **PRIV-QTIMER의 alive guard 뒤에 있어야 한다** | [확인 + 추론] |
| 의존 방향 | PRIV-QTIMER-S3를 먼저 한다. 그러면 R2-O1 계약이 guard를 전제로 실패 표시를 다시 정할 수 있다. 반대 순서면 PRIV-QTIMER의 M3("failure 비보호") 변이와 QT-S3-05~08 oracle을 새 failure 본문에 맞춰 다시 만들어야 한다 | 재감사 `report.md:50`, `agent-draft.md:60,94`와 같은 결론 |
| R2-O1이 지켜야 할 PRIV-QTIMER 기대 | (i) 창이 파괴되면 결과 영역에 쓰거나 재조회하지 않는다. excepthook은 0이다. (ii) 창이 살아 있고 alert가 없는 close 실패에서는 경고에 code가 보인다(QT-S3-05/06). (iii) close 실패 뒤에는 `_closing_requested`가 True라서 재조회를 하지 않는다(`refresh_sessions` 602). 결과 영역 쓰기는 계약이 정한다 | [추론] |
| 범위 밖 관찰 | close의 shutdown(1490)은 `recorder.close()`를 부른다. 이 함수는 `StateConflict("Session has a deletion intent")`만 처리한다(`app/desktop.py:363-371`). 이력이 손상되면 `ValidationError`가 C12 실패로 간다 | [확인(행) + 추론(경로)] |

---

## 4. 기존 시험 대응

### 4.1 경고 슬롯과 alert 우선 관련 시험 [확인]

| 시험(파일:행) | param ID | 조건 | 단언 | 덮는 경로 |
|---|---|---|---|---|
| `test_pending_deletion_ui.py:697` `test_restored_pending_never_hides_the_frame_loss_warning` | G05-FIX1-0006 | 실제 timer, 유실 alert(AL3) + 복원된 대기 | 1.5초 동안 `set(seen) == {DROP_WARNING}`(`:726`) | AL3 재주장, tick이 `announce=False`인 것 |
| `:745` `test_device_warning_survives_ticks_and_pending_refresh` | G05-FIX1-0007 | 일회성 장치 alert + tick 3회 + 새로고침 | `warning == alert`(`:764`) | AL1 vs N4(tick) |
| `:769` `test_a_retry_result_does_not_replace_an_active_device_warning` | G05-FIX1-0008 | 장치 alert + 재시도 실패(잠금) | `warning == alert`(`:785`), label "원본 파일 제거 실패" | N4(announce) |
| `:797` `test_deleting_a_folder_only_entry_never_reports_a_pending_deletion` | G05-FIX2-0000 | **alert 없음**, NOT_FOUND | `warning == "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다."`(`:814`) | N3(alert 없음) |
| `:823` `test_an_alert_free_tick_never_rewrites_another_notice` | G05-FIX2-0001 | alert 없음, 다른 안내(W10 문구 리터럴) | tick과 새로고침 뒤에도 그 안내가 남는다(`:843`) | tick이 slot에 쓰지 않음 |
| `:848` `test_a_retry_result_does_not_replace_the_storage_failure_alert` | G05-FIX2-0002 | storage alert(AL2, 녹음 객체) + 재시도 실패 | `warning == STORAGE_ALERT`(`:880,883`) | AL2 vs N4 |
| `:890` `test_a_first_delete_completion_does_not_replace_an_active_alert` | G05-FIX2-0003 | 장치 alert + 첫 삭제 완료 | `warning == alert`(`:907`), `deletion_status` 완료 | N1 |
| `tests/ui/test_desktop_ui.py:57` `test_worker_exception_is_redacted_and_controls_recover` | — | alert 없음, `operation(fail)` RuntimeError | "secret" 없음, "OPERATION_FAILED_MEDIA_PRESERVED" 포함 | W3(alert 없음) |
| `tests/integration/test_desktop_independent.py:500` `test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling` | — | close의 shutdown 실패 | "ACK_PENDING" 포함(`:531`) | W3(C12) |
| `:662` `test_b21_delete_keeps_pending_capture_handle_then_clears_stale_polling` | `[True]` | 삭제 중 `recorder.close` ACK 실패 | "ACK_PENDING" 포함(`:691`) | W3(C10) |
| `test_capture_start_ui.py:384` `test_control_failure_and_suspend_indicators_survive_real_window_ticks` | pause/stop 행 | `WRITER_ACK_PENDING`으로 W3 경로를 지난다 | indicator만 본다(`:455`). warning은 단언하지 않는다 | C4·C5 실패 |

- **R2-O1 공백:** 위 시험 중 alert가 있는 상태에서 `operation.failure`를 지나는 행은 0이다. 삭제 실패 뒤 재조회를 단언하는 행도 0이다. [확인]
- **G05R-07 공백:** 아래 두 경우를 단언하는 행이 0이다. [확인]
  - NOT_FOUND + alert
  - 대기·행 없음 분기. alert가 있든 없든 단언이 없다. `"아직 삭제되지 않았습니다"`와 `"목록을 다시 확인합니다"`의 tests grep 결과는 0건이다.
- 기존 시험이 깨질 수 있는 지점(R2-O1 변경 시): 아래 시험은 **alert가 없을 때 실패 문구가 `warning`에 있음**을 전제한다.
  - `test_desktop_ui.py:68`
  - `test_desktop_independent.py:531,691`
  - PRIV-QTIMER 후보 QT-S3-05/06

### 4.2 R05b·R05d가 기존 모듈에서 살아남은 이유

| 변이 | 내용 | 생존 이유 |
|---|---|---|
| R05d | `_delete_result`의 NOT_FOUND `_announce` → `warning.setText`(1052) | 유일한 NOT_FOUND 행 FIX2-0000은 alert가 없다. 그래서 `_alert_text is None`이고 1189 guard가 거짓이다. 이때 `_announce`와 `setText`는 **관측상 같다**(등가 상황). [확인: 시험 코드와 guard 식] |
| R05b | 대기·행 없음 `_announce` → `setText`(1046-1048) | 문구 단언이 0건이다. delete로 DELETE_PENDING에 이르는 기존 행은 모두 목록 행이 있다(`pend_in_window` `:167-171`이 `SID in _pending_deletions`를 단언한다). alert와 함께 대기를 만드는 FIX1-0008과 FIX2-0002는 delete가 아니라 **재시도**다. 그래서 분기에 도달하지 않거나, 도달해도 alert가 없다. [확인(시험 구성) + 추론(분기 도달 여부는 coverage 미측정)] |
| 재감사 실행 | 두 변이를 함께 넣었을 때 기존 모듈은 72/72 PASS(생존), probe 2행은 2 FAIL(검출), HEAD probe 2행은 PASS였다 | [인용] `build/gs-p01-reaudit/evidence/run-mut-g05r07-module.log`(꼬리 "72 passed in 25.46s" 확인), `report.md:18-20` |
| 미실행 | 단독 변이 R05b와 R05d를 각각 돌린 적은 없다 | [인용] `report.md:89` |

---

## 5. G01BR-16(c) — "Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다"

| 항목 | 내용 | 근거 |
|---|---|---|
| 생성 | `capture_status(facts)`. 우선순위는 storage_failed > ack_pending > failure > START_FAILED > **PAUSED** > STOPPING > IDLE/ENDED > REC/시작 중이다. PAUSED이고 앞의 세 플래그가 모두 거짓일 때만 이 문구다 | `app/status.py:28-38` [확인] |
| control_mode=PAUSED가 되는 곳 | ① 사용자 일시정지 `DesktopRecorder.pause` 성공(`app/desktop.py:325-327`). ② **부분 시작 실패 뒤 정리 성공**(`:266-277`). 이 경우 `CAPTURE_START_FAILED_MEDIA_PRESERVED`가 raise되어 C3 실패로 간다. ③ 절전 `power.suspend` → `recorder.pause(reason="SUSPEND")`(`app/power.py:27-28`). 다만 `resume_required=True`라서 표시는 덮인다 | [확인] |
| indicator에 쓰는 곳 | `_show_capture_status`(1380-1409). 호출은 `_tick` 1424(녹음 객체가 있을 때), `pause_resume.done` 575, `failure` 477, 요청 직전 565·579·597, `started` 560이다 | [확인] |
| 덮어쓰는 조건 | `_capture_request=="STARTING"`이면 STARTING으로 바꿔 "시작 중 …"이 된다(1384-1395). PAUSING이나 STOPPING이면 STOPPING이 되어 "정지 중 · 종료 확인 대기"이고, PAUSING에는 "일시정지 요청 · " 접두가 붙는다(1396-1408). `power.resume_required`이고 ack, storage, failure가 모두 없으면 "Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다"(1399-1406)다. `_tick`은 storage_failed면 1430에서 "저장 오류 · 녹음 지속을 확인할 수 없습니다"로 덮는다. `_drain_power.paused`는 449에서 직접 쓴다 | [확인] |
| 언제 보이는가 | 사용자 일시정지 완료 직후(575)와 그 뒤 매 tick에 보인다. 부분 시작 실패 뒤 failure 477과 tick에도 보인다(이때 경고 슬롯은 W3). 절전 일시정지 중에는 보이지 않는다 | [추론(경로 조합)] |
| 기존 단언 | **0건이다.** `tests/` 전체에서 "일시정지" 단언은 셋뿐이다. `test_capture_start_ui.py:344`는 ACK 대기에서 "일시정지"가 **없음**을, `:436`은 "절전 일시정지"를, `test_track_health_ui.py:153`은 다른 문구를 본다. `test_capture_start_ui.py:43-53`(G07-V, 288행, 그중 PAUSED 48행)은 `"REC" in`만 본다. 실제 창 `test_real_window_waits_for_an_accepted_frame_after_start_and_resume`의 `:564-566`(일시정지 → settle)은 `"REC" not in`만 본다 | [확인] |
| (b) | 제품 W0(287-289). `test_recovery_ui.py:34`의 `DEFAULT_WARNING` 정확 문자열과 `:432` `assert window.warning.text() == DEFAULT_WARNING`이 시작 화면을 단언한다. 이 시험은 `test_u1_startup_detects_unfinished_sessions_without_changing_them`(`:413`)에 있다. 재감사 R4는 1 PASS다 | [확인 + 인용] |
| `test_recovery_ui.py:468`과의 관계 | `:468`은 복구 검토 `details`의 마지막 줄 "중단·누락 구간은 복원되지 않습니다."를 본다. 출처는 `app/recovery.py:171`이다. 위젯(details vs indicator), 문구, 사건(복구 검토 vs 일시정지)이 모두 달라 (c)의 근거가 아니다 | [확인] |
| 인접 문구 | W2(436-439)의 "… 중단 구간은 복원되지 않습니다."(절전 복귀)와 W9(976-977)에도 같은 뜻의 문구가 있다. W2는 단언이 0건이다 | [확인] |

---

## 6. 계약 초안을 위한 제안

### 6.1 (a) R2-O1 공통 실패 표시 규칙의 선택지

**D1. alert 활성 시 작업 결과를 어디에 둘 것인가**

| 안 | 내용 | 장점 | 단점과 위험 |
|---|---|---|---|
| R-A | 새 전용 QLabel(예: `operation_status`, 접근성 이름 "작업 결과")을 둔다. 실패와 작업 결과를 늘 여기에 쓴다 | 의미가 분리된다. 기존 `warning == alert` 정확 비교 시험(FIX1-0006~0008, FIX2-0002/0003)이 바뀌지 않는다. 제품의 재주장 alert 아래에서도 결과가 남는다 | 새 위젯과 레이아웃이 생긴다(main.py 범위 안). G-P12 접근성(동적 알림)과 조율해야 한다. 새 속성 이름이 계약이 된다 |
| R-B | `deletion_status`를 재사용한다(`_completion_note` 같은 note) | 위젯 추가가 없다. G05 규칙("그때도 `deletion_status`에 표시")과 같은 모양이다 | 접근성 이름이 "삭제 진행·보류 이유와 원본 보존 상태"라 삭제 밖 결과에 맞지 않는다. `_show_pending_deletions`(1221)가 tick마다 다시 쓰므로 note 수명 규칙이 필요하다 |
| R-C | `statusBar().showMessage` | 위젯 추가가 없다. central 밖이라 close 실패 중 비활성화(1479)의 영향을 받지 않는다 | 기존 정적 안내(409-411)를 대체하는 것이 의미 변경이다. 접근성 이름이 없다 |
| R-D | 결과 영역 없이 `_announce`만 쓴다 | 가장 작다 | 결정 ② "결과 별도 표시"를 충족하지 못한다. alert 중에는 실패가 어디에도 보이지 않는다. 비권장 |
| R-E | 경고 슬롯 합성(alert + " · 작업 실패 …") | 위젯 추가가 없다 | 기존 정확 비교 시험이 다수 깨진다. 재주장 tick이 다시 덮는다. 비권장 |

**D2. alert가 없을 때의 실패 문구**

| 안 | 내용 | 비고 |
|---|---|---|
| O1 | alert가 없으면 지금처럼 `warning`에 쓴다(`_announce` 의미). alert가 있을 때만 결과 영역에 쓴다 | 기존 시험(`test_desktop_ui.py:68`, `test_desktop_independent.py:531,691`)과 QT-S3-05/06이 바뀌지 않는다 |
| O2 | `_announce(실패)`를 하고 결과 영역에는 **늘** 기록한다 | 결과 위치가 하나로 정해진다. 재주장 alert의 다음 tick 뒤에도 결과가 남는다. 권장 후보 |
| O3 | 결과 영역에만 쓴다(`warning`에서 제거) | 위 기존 시험 3곳과 QT-S3-05/06을 고쳐야 한다. 비권장 |

**D3. 삭제 실패 뒤 재조회 범위와 구현 방식**

| 안 | 내용 | 비고 |
|---|---|---|
| Q1 | 실패 뒤 `refresh_sessions()`를 부른다. 성공 경로와 같다(inventory와 pending, `_closing_requested`면 아무것도 하지 않는다) | 성공 경로와 대칭이다. `fresh_history=True`는 쓰지 않는다(이력 무효화 비용) |
| Q2 | `_refresh_pending()`만 부른다 | 세션 목록은 그대로 남는다. intent가 기록된 경우 목록이 오래된 상태가 된다 |
| Q3 | 모든 operation 실패 뒤 재조회한다 | 범위가 넓다. close 실패(C12)는 자동으로 아무것도 하지 않지만 의도를 명시해야 한다 |
| 방식 α | delete worker(1015-1023)가 예외를 잡아 `(닫힌 code, _observe_pending())`를 반환하고, `_delete_result`가 처리한다(`_refusal` 선례 798-804, 868-875) | **`operation()` 본문을 바꾸지 않는다.** PRIV-QTIMER와의 충돌을 줄인다. 작업 뒤 관측과 세대 `start`(1013)를 그대로 쓴다. code 매핑을 main.py 안에서 닫으므로 tasks.py가 필요 없다(D4-b) |
| 방식 β | `operation(..., failed=callback)` 인자를 추가한다(`ai_bridge.operation` 371-379 선례) | operation 서명이 바뀐다. PRIV-QTIMER 직렬이 필수다. 공통 실패(W3) 수정과 한곳에 모인다 |

- 참고: 재조회가 `DELETION_HISTORY_UNAVAILABLE`를 다시 만나면 `_pending_unconfirmed=True`가 된다.
  - `deletion_status`에 "삭제 이력 확인 불가 · …"(1197-1203)가 나온다.
  - 재시도 버튼이 비활성이 된다(499-501).
  - 즉 재조회 자체가 원인을 별도 영역에 표시한다. [추론]

**D4. 삭제 이력 code 노출**

| 안 | 내용 | 영향 |
|---|---|---|
| D4-a | `tasks.py` SAFE_CODES에 `DELETION_HISTORY_UNAVAILABLE`과 `DELETE_HISTORY_CONFLICT`를 추가한다 | main, ai_bridge, models의 모든 Task 표시에 영향이 간다. `tasks.py`는 P01 파일 목록(계획 58행) 밖이라 범위 승인이 필요하다 |
| D4-b | main.py delete 경로에서 닫힌 code로 매핑한다(`_observe_pending` 1066-1069 방식) | tasks.py는 바뀌지 않는다. 범위는 삭제 경로뿐이다 |
| D4-c | 일반 code를 유지하고 재조회로 원인을 표시한다(D3 참고) | code는 일반 code로 남지만 `deletion_status`가 원인을 보인다 |

**D5. 직접 `setText` 경로를 공통 규칙에 넣을 범위**

| 안 | 포함 | 비고 |
|---|---|---|
| S0 | W3만 | 결정 ②의 문언("공통 실패 처리")에 맞는 최소안이다 |
| S1 | W3 + 작업 결과 W4·W6·W7·W8·W9·W10 | 제품의 재주장 alert 아래에서 이미 ≤1 tick만 보이는 결과다(§1.2). `_announce` + 결과 영역으로 통일한다. W6은 새 녹음 시작이라 `_health`가 지워지므로 이전 alert가 무의미해진다. 덮어도 되는지 따로 정한다 |
| S2 | S1 + 전원 W1·W2 | 전원 알림을 alert(`_alert`)로 승격할지, 결과로 둘지 정해야 한다. W2는 (c)와 인접한 안내다 |
| S3 | S2 + W5·W11(사용자 즉시 피드백) | 사용자가 방금 누른 버튼에 대한 피드백이다. alert 아래에서 보이지 않으면 사용성이 손상된다 |

- **D6. alert 수명:** §1.2의 "장치 alert가 다음 start까지 매 tick 재주장"을 계약에 사실로 적을지 정한다. 이 동작을 바꾸는 것(예: 사건 소거)은 GS-P01 범위 밖으로 둘지도 정한다.
- **D7. G05R-07 oracle 강도:** 두 안이 있다.
  - "alert 유지"만 본다. 현 제품이 PASS이므로 시험만 추가한다. 계획의 "제품 수정 없음"과 맞는다.
  - "alert 중 결과 별도 표시"까지 본다. N2·N3 결과는 alert 중 어디에도 나오지 않으므로 제품 변경이 필요하다. g05 문서 `:495`는 "목록 항목으로만"을 이미 수용했다.

### 6.2 (b) 입력 차원과 분모 산식 후보

**R2-O1**

| 차원 | 동치류 | 근거 |
|---|---|---|
| A: 완료 전달 시점의 alert 상태 | A0 없음 / A1 표시 중·일회성(fixture `device_alert`) / A2 표시 중·tick 재주장(실 `DesktopRecorder._on_health` 주입, 또는 storage_failed 녹음 객체) / A3 stale(`_alert_text`는 있지만 다른 안내가 덮어 표시 중이 아님) | 1189 guard는 "표시 중"을 판정한다. A1과 A2는 다음 tick 뒤 기대값이 다르다 |
| F: 실패 class | F1 임의 예외(비밀 canary) / F2 SAFE code(예: `RecordingError("CAPTURE_ACK_PENDING")`) / F3 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` / F4 `StateConflict("DELETE_HISTORY_CONFLICT")` | `tasks.py:74-83`은 예외 형과 SAFE_CODES로 분기한다 |
| K: 작업 class | K1 삭제(재조회 요구) / K2 종료 shutdown(tick 억제, 재조회 억제, alive guard) / K3 캡처 제어(stop/pause, `_capture_request` 해제, indicator) / K4 기타(export 또는 직접 `operation(fail)`) | §2.1의 특이점 |
| T: 관측 시점 | 완료 직후 / 다음 `_tick()` 뒤 | 행 안의 단언 2개로 두고 분모에는 넣지 않는다 |

- 전 조합: |Ω| = |A|·|F|·|K| = 4·4·4 = **64**다.
- 축소 후보는 **33**이다. 근거: 표시 규칙은 K와 독립이다. K별 고유 효과만 K 행에서 확인한다.
  - K4 × A × F = 16
  - K1 × A × {F1, F3, F4} = 12
  - K3 × {A0, A1, A2} × {F2} = 3
  - K2 × {A0, A1} × {F2} = 2
- K2×A2는 가능하지만 shutdown이 녹음 객체를 정지해 구성이 무겁다. K2에서는 T(다음 tick)에 재주장이 없다는 것을 기대값으로 둔다.
- D5에서 S1 이상을 고르면 경로 행을 더한다: |P| × {A0, A1, A2}. 예: S1이면 6 × 3 = 18.

**G05R-07**

| 행 | A | 분기 | 기존 대응 |
|---|---|---|---|
| 신규 1 | A1 | NOT_FOUND(폴더만 있는 항목) | 없음(재감사 probe `:384-402` 초안) |
| 신규 2 | A1 | 대기 + 행 없음(`_observe_pending`→error) | 없음(probe `:405-432` 초안) |
| 신규 3(대조) | A0 | 대기 + 행 없음 | **없음.** 이 문구 자체가 단언 0건이다 |
| 재사용 | A0 | NOT_FOUND | FIX2-0000 |
| 선택 | A2 | 위 두 분기 | 없음 |

- 분모: 2 × 2(A0/A1 × 분기) = 4. 신규 3, 재사용 1이다. A2를 넣으면 6이다.

**G01BR-16(c)**

| 묶음 | 행 | 분모 |
|---|---|---|
| 순수 함수 | `control_mode=PAUSED` × (storage_failed, ack_pending, failure) ∈ {F, T}³. 기대값은 손으로 쓴 우선순위 표다. 모두 F인 1행만 (c) 문구다 | 8 |
| 실제 창 | 사용자 일시정지 완료 직후 / 다음 tick 뒤 / 재개 뒤 (c) 문구 사라짐 | 3 |
| 선택 | 부분 시작 실패 → PAUSED indicator(R2-O1 K3와 공유) / 절전 일시정지(override 문구, (c) 아님) / 절전 복귀 W2 정확 문구 | 1~3 |

- (b)는 기존 `test_recovery_ui.py:432`에 매핑만 하고 행을 새로 만들지 않는다.

### 6.3 (c) 구현 식을 복사하지 않는 독립 oracle

| 대상 | oracle |
|---|---|
| 문구 | 계약 표의 손 리터럴을 쓴다. alert는 시험 자신의 코드 리터럴로 만든다(`"장치 상태: " + "GSP01_X"`). `_REFUSALS`, `_DELETION_REASONS`, `capture_status`, `track_health_lines`를 import하거나 호출해 기대값을 만들지 않는다 |
| code 매핑 | 손 표를 쓴다(예외 형·args → 화면 code). `Task.SAFE_CODES`를 읽지 않는다 |
| alert "표시 중" | 시험이 직접 한 행동 기록(마지막으로 만든 alert와 그 뒤 덮은 안내 유무)으로 판정한다. `_alert_text`를 읽지 않는다 |
| 재조회 | 저장소 진실과 대조한다. settle 뒤 시험이 `window.library.pending_deletions()`를 **직접** 부른 결과(또는 그 ValidationError)와 `pending_list` label, `deletion_status`, 재시도 버튼 활성을 비교한다. intent가 기록된 뒤 실패하는 주입이면 UI 목록에 그 행이 있어야 한다. `_refresh_pending` 호출 횟수 spy는 보조로만 쓴다(구현 결합) |
| 시점 | `timer.stop()` 뒤 `_tick()`을 직접 불러 결정적으로 관측한다. A2 대표 1행은 실제 timer(FIX1-0006 방식)로 할 수 있다 |
| 종료 경계 | `sys.excepthook` 기록이 0이어야 한다(PRIV-QTIMER 방식). 창 파괴 행은 PRIV-QTIMER 계약을 재사용한다 |
| 비밀 | F1에서 canary 문자열이 모든 표시 위젯(warning, 결과 영역, deletion_status, statusBar)에 없어야 한다 |

### 6.4 (d) 변이 후보

| ID | 대상 | 변이 | 죽여야 할 행 |
|---|---|---|---|
| MO-1 | `failure` | 새 guard를 지우고 직접 `warning.setText`로 되돌린다(HEAD) | A1/A2 × 아무 F, 완료 직후 `warning == alert` |
| MO-2 | `failure` | 결과 영역 쓰기를 지운다 | A1 행의 "결과 영역에 실패 문구"(그리고 O2면 A0 행) |
| MO-3 | guard | 조건을 반전한다(alert 표시 중일 때만 warning에 쓴다) | A0 행 |
| MO-4 | guard | `_alert_text is not None`만 검사한다("표시 중" 비교 제거) | A3(stale) 행 |
| MO-5 | 삭제 실패 | 재조회를 지운다 | K1×F3/F1 재조회 행(저장소 진실 대조) |
| MO-6 | 삭제 실패 | 재조회를 `fresh_history=True`로 바꾸거나 close 실패에서도 재조회한다 | K2 행(재조회 0) |
| MO-7 | code | 삭제 이력 code 매핑을 지운다(D4-a면 SAFE_CODES 항목 제거, D4-b면 매핑 제거) | K1×F3/F4 code 행 |
| MO-8 | code | 매핑을 넓혀 임의 예외 문자열을 통과시킨다 | F1 canary 행(기존 `test_desktop_independent.py:469`와 함께) |
| MO-9 | 결과 영역 | (R-B 선택 시) `_show_pending_deletions`가 note를 지운다 | 실패 + 복원 대기 + tick 뒤 결과 유지 행 |
| R05b | `_delete_result` 1046 | `_announce` → `setText` 단독 | G05R-07 신규 2 |
| R05d | `_delete_result` 1052 | `_announce` → `setText` 단독 | G05R-07 신규 1 |
| R05x | 1046 | 문구를 바꾸거나 호출을 지운다 | G05R-07 신규 3(대조) |
| MC-1 | `status.py:38` | 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | (c) 순수 함수 행, 실제 창 행 |
| MC-2 | `status.py` | PAUSED 분기를 STOPPING 뒤로 옮기거나 ack_pending보다 앞으로 올린다 | (c) 우선순위 8행 |
| MC-3 | `main.py:575` | `pause_resume.done`에서 `_show_capture_status()`를 지운다 | 실제 창 "완료 직후" 행 |

---

## 7. root 결정이 필요한 점(선택지)

1. **D1 결과 영역:** R-A(새 전용 label, 권장 후보) / R-B(`deletion_status` note) / R-C(statusBar).
2. **D2 alert 없을 때:** O1(alert 중에만 결과 영역) / O2(warning은 `_announce`, 결과 영역은 늘 기록, 권장 후보) / O3(warning에서 제거, 기존 시험 3곳과 QT-S3-05/06 변경).
3. **D3 재조회:** 범위 Q1(`refresh_sessions`, 권장 후보) / Q2 / Q3. 방식 α(delete worker가 반환, `operation()` 미변경) / β(`failed=` 인자).
4. **D4 code:** a(tasks.py SAFE_CODES, 범위 승인 필요) / b(main.py 삭제 경로 매핑) / c(일반 code + 재조회 표시).
5. **D5 직접 setText 범위:** S0 / S1 / S2(전원 알림을 alert로 승격할지 포함) / S3.
6. **D6 alert 수명:** 장치 alert가 다음 start까지 매 tick 재주장한다는 점(§1.2)을 계약 사실로 적고 범위 밖으로 둘지, 사건 소거 등 수명 규칙을 GS-P01에서 정할지.
7. **D7 G05R-07 강도:** alert 유지만(시험만) / 결과 별도 표시까지(제품 변경).
8. **(b) 처리:** G01BR-16(b)를 `test_recovery_ui.py:432` 매핑으로 닫을지. (c)에 W2(절전 복귀 warning)를 넣을지.
9. **직렬:** PRIV-QTIMER-S3(배정표 118 "미배정", build 후보 있음)를 먼저 배정하고 공개한 뒤 GS-P01 R2-O1을 시작할지. 방식 α를 고르면 delete 경로는 `operation()` 본문과 독립이다. 그래도 W3 guard는 같은 `failure` hunk라 직렬이 필요하다.

---

## 8. 직접 확인한 것, 추론, 한계

- **직접 확인한 소스:**
  - `ui/main.py`: 1-140, 140-599, 599-1098, 1098-1510(전체 정독)
  - `ui/tasks.py` 전체
  - `app/desktop.py`: 72-141, 177-300, 314-375
  - `app/status.py`: 1-56
  - `app/power.py`: 17-35
  - `ui/ai_bridge.py`: 365-433
  - `domain/__init__.py`: 25-30
  - `storage/library.py`: 3328-3380
  - 삭제 이력 code의 raise 위치(grep)
- **직접 확인한 시험:**
  - `test_pending_deletion_ui.py`: 1-340, 537-917
  - `test_desktop_ui.py`: 30-70
  - `test_desktop_independent.py`: 370-395, 455-535, 640-700, 835-860
  - `test_capture_start_ui.py`: 1-60, 330-350, 400-468, 540-580
  - `test_recovery_ui.py`: 28-38, 405-475, 566·575·613·742
  - `test_track_health_ui.py`: 75-83
  - `test_gpu_runtime.py`: 900-922
- **직접 확인한 문서:**
  - `assignments.md`: 118, 127-128, 543
  - `s3-bundle-plan.md`: 1-12, 20-40, 50-91
  - `g05-pending-deletion-review.md`: 385-415
  - `g05-pending-deletion-cases.md`: 454, 495, 503-513
  - `g01-gap-ai-security-ui-review.md`: 72-76
  - `priv-flaky-02-review.md`: 15, 50-64
- **직접 확인한 build 자료:**
  - 재감사 `report.md`, `agent-draft.md`, probe·변이 plugin 원문, 모듈 변이 로그 꼬리, probe JSON 키
  - `build/priv-qtimer-s3/diagnosis.md`, `case-space-draft.md`
  - 후보 main.py와 HEAD의 diff
- **추론(미실행):**
  - §1.2 제품 장치 alert의 매 tick 재주장과 그 결과(결과 문구가 ≤1 tick만 보임)
  - R05b 분기 도달 여부(coverage 미측정)
  - D3의 재조회 효과
  - 부분 시작 실패 뒤 (c) 문구 노출
  - close 실패의 `ValidationError` 경로
- **한계:**
  - 시험, 변이, probe를 하나도 실행하지 않았다.
  - probe JSON의 한국어 값은 콘솔 인코딩 때문에 깨져 보였다. 키와 길이, 재감사 보고 본문으로만 대조했다.
  - PRIV-QTIMER-S3 후보는 배정표에 등록되지 않은 build 증거다. 그 실행 결과(8행, 6/6 KILLED)는 인용일 뿐이며 이 조사가 재현하지 않았다.
