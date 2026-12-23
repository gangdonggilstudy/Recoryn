# GS-P01c BASE 코드 지도 (경고 slot과 결과 영역: R2-O1, G05R-07, GD-08~GD-12)

- 작성: rcy-claude-p8(w5:p8) 세션의 하위 에이전트. 정적 읽기만 했다. 시험·빌드·변이 실행 0, Git 쓰기 0, 쓰기는 이 파일 하나다.
- BASE: `build/gs-p01c/run/base-lf/`(2b8275a archive + X1-TICK-FIX 후보 + GS-P01b 후보). `src/recoryn/ui/main.py` sha256 `89feac975da6085f48f36eaa74f62762777ee135cdc2a41bc71df9c79b4715fd`(LF, 1664행)을 직접 확인했다.
- 대조용 사본: scratchpad에 `git show {fb6c500,4d7b297,2b8275a}:src/recoryn/ui/main.py`를 뽑았다. 2b8275a 사본은 apply_x1.py의 BASE hash 접두 `91d9ee8f`와 같다.
- 표기:
  - `B:`는 BASE main.py, `H:`는 fb6c500(계약 행 기준), `Q:`는 4d7b297, `O:`는 2b8275a(OBS1-FIX 공개)다. 접두 없는 `파일:행`은 BASE 사본 안의 경로다.
  - **[확인]**은 원문 행을 읽었다는 뜻이고, **[추론]**은 실행하지 않은 정적 추론이다.
- 바뀐 파일: BASE 사본에서 2b8275a와 내용이 다른 추적 파일은 `src/recoryn/ui/main.py`와 `tests/ui/test_track_health_ui.py`(GD-27)뿐이다. 새 파일은 `tests/ui/test_gsp01b_safe_reads_ui.py`, `tests/ui/test_x1_tick_isolation_ui.py`와 문서 2개다. `ui/tasks.py`, `app/desktop.py`, `ui/a11y.py`, `domain/__init__.py`, `app/recording.py`, `storage/library.py`는 fb6c500과 같다(CR 제거 후 `cmp`) [확인].

## 0. 요약

1. c.1 사실은 **전부 의미가 유지된다.** 행만 옮겨졌다. 의미가 바뀐 곳은 두 군데이고 둘 다 c 계약과 맞는다.
   - `_tick`: X1이 장치 alert를 `ai_bridge.tick()` **앞**으로 옮겼다(B:1542-1544, `ai_bridge.tick`은 B:1600-1603에서 guard 안에 있다). 재주장 수명(C-O9)은 그대로다.
   - RECOVERED·FINALIZED done: GS-P01b가 review pin을 `_pin_review`(B:922-930)로 뽑았다. warning 쓰기 문장과 그 순서(refresh → details → warning)는 같다.
2. BASE와 fb6c500의 행 차이는 일정하지 않다. GS-P01b(+5 상수, +9 상태, +1 connect), OBS1-FIX(operation +3/+27), b의 selection 블록(+68 등), X1/b의 `_tick` 변경이 겹친다. **계약의 H·Q 행은 아래 대응표로만 옮긴다.**
3. `_announce` 호출은 정확히 5곳이다(B:1156·1168·1174·1342·1415). 모두 삭제·재시도 결과다. `_alert_text` 대입은 B:167(초기화)과 B:1606(`_alert`)뿐이다.
4. 기존 시험의 warning 단언(grep 10개 파일 45건)과 deletion_status·private 호출 의존을 §3.1 표 40행으로 정리했다. 계약대로 구현하면 **조정이 필요한 곳은 0**으로 예상한다. 대신 지켜야 할 구현 조건이 5개 있다(§3.2).
5. 결과 영역 후보 위치는 `_build`의 warning(B:301-306) 바로 뒤, deletion_status(B:307) 앞이다. 이름은 `self.operation_status`, 접근성 이름은 `"작업 결과"`다. 창 위젯을 열거하는 시험은 없다(§4).

## 1. 행 대응표 [확인: 4개 트리 grep 대조]

| 대상 | H fb6c500 | Q 4d7b297 | O 2b8275a | **B BASE** |
| --- | --- | --- | --- | --- |
| `_alert_text` 초기화 | 162 | 162 | 162 | **167** |
| `_build` / warning 생성 / addWidget | 227 / 287 / 292 | 같음 | 같음 | **241 / 301-305 / 306** |
| `_power_event` / 전원 알림 쓰기 | 419 / 434·436 | 같음 | 같음 | **434 / 449·451-454** |
| `_drain_power` | 442 | 442 | 442 | **457-467** |
| `operation` 정의 | 454 | 454 | 454 | **469-512** |
| success / 꼬리 guard | 464-470 / 없음 | 464-471 / 469 | 467-474 / 472 | **482-489 / 487** |
| failure / alive guard / warning 쓰기 | 472-480 / 없음 / 478 | 473-483 / 476-477 / 481 | 476-486 / 479-480 / 484 | **491-501 / 494-495 / 499** |
| DEVICES 쓰기 | 530 | 533 | 559 | **574** |
| 즉시 안내(장치 미선택) | 542 | 545 | 571 | **586-588** |
| STARTED 쓰기 | 561 | 564 | 590 | **605** |
| `_show_refusal` 정의(쓰기) | 806(807) | 809(810) | 835(836) | **940(941)** |
| 동기 거부 `recover_selected` | 859-866 | 862-869 | — | **993-1000**(호출 999) |
| RECOVERED 쓰기 | 899 | 902 | 928 | **1027-1029** |
| FINALIZED 쓰기 | 971 | 974 | 1000 | **1093-1100** |
| EXPORTED lambda | 997 | 1000 | 1026 | **1118-1120**(쓰기 1119) |
| `delete_selected` / `operation(delete, …)` | 1000 / 1025 | 1003 / 1028 | — | **1122 / 1147** |
| `_delete_result` | 1027-1060 | 1030-1063 | 1056- | **1149-1182** |
| `_observe_pending` | 1062 | 1065 | — | **1184-1192** |
| `_start_pending` / `_adopt_pending` | 1080 / 1103 | 1083 / 1106 | 1109 / 1132 | **1202 / 1225** |
| `_announce` 정의 / guard | 1187 / 1189 | 1190 / 1192 | 1216 / 1218 | **1309 / 1311** |
| `_show_pending_deletions` 결합 / announce / deletion_status 쓰기 | 1195 / 1220 / 1221 | 1198 / 1223 / 1224 | — / 1249 / — | **1317 / 1342 / 1343** |
| `_retry_done` / `_announce(note)` / `announce=True` | 1271 / 1293 / 1297 | 1274 / 1296 / 1300 | 1300 / 1322 / — | **1393 / 1415 / 1419** |
| `_tick` / 장치 alert | 1411 / 1419-1421 | 1414 / 1422-1424 | 1440 / — | **1533 / 1542-1544** |
| `_alert` | 1456-1458 | 1459-1461 | 1485-1487 | **1605-1607** |
| `closeEvent` / busy 안내 | 1460 / 1466 | 1463 / 1469 | 1489 / 1495 | **1609 / 1615** |

## 2. c.1 사실의 BASE 재확인

### 2.1 `operation()`(B:469-512) — 판정 **MOVED**(성공·실패 꼬리 구조는 Q와 같음)

```text
B:472     if self.busy:
B:473         return
B:474     self.busy = True
B:475-479 try: task = Task(action) / except BaseException: self.busy = False; raise   # OBS1-FIX
B:480     self._tasks.add(task)
B:482     def success(result: Any) -> None:
B:483         self._tasks.discard(task)
B:484         self.busy = False
B:485         if done:
B:486             done(result)
B:487         if a11y.alive(self):  # deleteLater/GC can destroy the window while its task runs
B:488             self._update_controls()
B:489             self._drain_power()
B:491     def failure(code: str) -> None:
B:492         self._tasks.discard(task)
B:493         self.busy = False
B:494         if not a11y.alive(self):
B:495             return  # destroyed while the task ran: no warning or control remains
B:496         if self._capture_request is not None:
B:497             self._capture_request = None
B:498             self._show_capture_status()
B:499         self.warning.setText("작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요.")
B:500         self._update_controls()
B:501         self._drain_power()
B:503-510 try: connect(success); connect(failure); self.pool.start(task) / except: discard; busy=False; raise
B:512     self._update_controls()   # OBS1-FIX: 시작 뒤에만 갱신
```

- success의 alive guard(B:487)는 `done(result)`(B:485-486) **뒤의 두 줄만** 감싼다. done 자체에는 guard가 없다. 종료 `closed`는 파괴된 창에서도 filter를 제거하고 `_closing=True`를 해야 하기 때문이다(B:1632-1642). → **LT-B 비움은 B:484와 B:485 사이에 두 번째 guard를 두어야 한다.**
- failure는 bookkeeping(B:492-493) → guard return(B:494-495) → capture 요청 해제(B:496-498) → **warning 직접 쓰기(B:499)** → `_update_controls`(B:500) → `_drain_power`(B:501) 순서다. alert guard(B:1311)를 거치지 않는다. 문구는 정확히 `"작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요."`(`·`는 U+00B7)이다.
- 두 꼬리 모두 `_update_controls` 다음에 `_drain_power`가 온다. `_drain_power`(B:457-467)는 `_pending_suspend`이고 busy가 아니면 같은 callback 안에서 `self.operation(self.power.suspend, paused)`(B:467)를 시작한다(LT-A 위험의 근거).
- Q 대비 OBS1-FIX 차이: 시작부 `_update_controls()`가 Task 생성 전(H:460)에서 `pool.start` 뒤(B:512)로 옮겨졌다. Task 생성·연결 실패 때 busy가 남지 않는다(B:475-479·503-510). c와 겹치는 줄은 없다.
- `MainWindow.operation` 호출처는 12곳이다(B:467 절전, 576 장치, 610 시작, 631 일시정지·재개, 649 정지, 987 건강 상세, 1031 복구, 1102 확정, 1118 내보내기, 1147 삭제, 1374 재시도, 1653 종료). LT-B 비움은 이 12곳의 success에 모두 적용된다. `ai_bridge.operation`(`ui/ai_bridge.py:371-437`)은 자체 pool과 `job_status`를 쓰고 `MainWindow.operation`을 부르지 않는다 [확인].

### 2.2 `_alert`·`_alert_text`·`_announce` — 판정 **MOVED**

```text
B:166  # Last recording/device alert written by _tick; it keeps the shared warning slot.
B:167  self._alert_text: str | None = None
B:1605 def _alert(self, text: str) -> None:
B:1606     self._alert_text = text
B:1607     self.warning.setText(text)
B:1309 def _announce(self, text: str) -> None:
B:1310     """A deletion result for the shared warning slot; recording/device alerts win."""
B:1311     if self._alert_text is not None and self.warning.text() == self._alert_text:
B:1312         return  # G05R-01: never hide frame-loss/device warnings behind deletion news
B:1313     self.warning.setText(text)
```

- `_alert_text` 대입은 B:167과 B:1606뿐이다. 지우는 곳은 없다(main.py 전체 grep 3건: 167, 1311, 1606) [확인].
- `_announce` 호출은 5곳이다. B:1156(삭제 완료), B:1168(대기·행 없음), B:1174(NOT_FOUND), B:1342(`_show_pending_deletions(announce=True)` 안), B:1415(재시도 완료) [확인]. `_policy_announce`(B:195·1456)는 다른 함수다.
- `_alert` 호출은 `_tick` 안의 3곳이다. B:1544(장치), B:1554(저장 실패), B:1556-1558(큐 포화 유실).

### 2.3 작업 결과 경로 6곳(S1) — 판정 **MOVED**(RECOVERED·FINALIZED는 주변이 CHANGED, 쓰기 문장은 MATCH)

| 경로 | B 행(H→Q) | callback 구조(B) | warning 문구 리터럴(정확) |
| --- | --- | --- | --- |
| DEVICES | **574**(530→533) | `refresh_devices`(561) → `operation(enumerate_devices, show)`(576). `show`(567-574)가 콤보를 다시 채운 뒤 쓴다. worker는 `from recoryn.capture.devices import list_devices`(563) | `장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.` |
| STARTED | **605**(561→564) | `start_recording`(578) → `operation(start, started)`(610). `started`(601-606): `_capture_request=None`(602) → `_started_at`(603) → `_show_capture_status()`(604) → **warning(605)** → `refresh_sessions()`(606) | `AI 실패는 원본 저장을 중단시키지 않습니다.` |
| REFUSAL 비동기 | **941**(807→810) | `_show_refusal`(940-942): warning(941) → `refresh_sessions()`(942). 진입은 recover done(1019-1021, 호출 1020)과 finalize done(1087-1089, 호출 1088). worker가 `(StateConflict, KeyError)`를 `_refusal`(932-938)로 dict화한다(1005-1009·1075-1079) | `_REFUSALS[code]`(B:70-77) 6종. 대표 `SESSION_LIVE` = `녹음 중인 세션은 정지 후 복구하거나 확정할 수 있습니다.` |
| REFUSAL 동기 | **941**(같은 함수) | `recover_selected`(993-1000): `inspection_error`가 있으면 `_show_refusal(str(entry["inspection_error"]))`(999) 후 return. **busy 검사 없음**(994-996은 session_id만 본다) | `INSPECTION_UNSAFE` = `검사할 수 없음: 해당 세션 폴더의 링크·하드 링크를 제거한 뒤 새로고침하세요. 외부 경로는 열지 않았으며 복구·확정을 보류했습니다.` / `INSPECTION_UNAVAILABLE` = `검사할 수 없음: 해당 세션 폴더의 접근 권한과 저장 장치 연결을 확인한 뒤 새로고침하세요. 복구·확정을 보류했습니다.` |
| RECOVERED | **1027-1029**(899→902) | recover done(1018-1029): `refresh_sessions()`(1025) → `_pin_review(...)`(1026, GS-P01b) → **warning(1027)** | `복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다.` |
| FINALIZED | **1093-1100**(971→974) | finalize done(1086-1100): `refresh_sessions()`(1091) → `_pin_review(...)`(1092) → **warning(1093)** | ① `already_finalized`이고 `finalized is False`이면 `이미 확정됨 · 건강 판정 보류 · 기존 확정 상태를 유지합니다.` ② `finalized is False`이면 `건강 판정 보류 · 확정하지 않았습니다. 원본을 보존합니다.` ③ 그 밖은 `세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다.`(소스에서는 두 리터럴이 이어 붙는다: `"…요청할 수 있습니다. "` + `"중단·누락 구간은 복원되지 않습니다."`) |
| EXPORTED | **1119**(997→1000) | `export_selected`(1104-1120): `destination = Path(base) / ("Recoryn-" + session_id[:12] + "-" + str(time.time_ns()))`(1111, GUI thread) → `operation(export, lambda value: self.warning.setText(...))`(1118-1120) | `"오디오 내보내기 완료: " + str(destination)`. warning이 유일한 표시다 |

- 여섯 경로 모두 `self.warning.setText`를 직접 부른다. 그래서 B:1311 guard를 우회한다 [확인].
- `_pin_review`(B:922-930)는 `get_session(...).state_version` 읽기를 `_SAFE_READ_ERRORS`로 감싸고(924-929), 끝에 `self.details.setPlainText(text)`(930)를 **직접** 부른다. 그래서 GS-P01b의 details 쓰기 계수가 오른다(§2.8).
- 특수 문자: `·`는 U+00B7, `‘ ’`는 U+2018/U+2019다(B:1324·1338). 코드 포인트 덤프로 확인했다.

### 2.4 삭제 경로 — 판정 **MOVED**

```text
B:1122 def delete_selected(self) -> None:
B:1124     if not session_id or self.busy: return
B:1126-1132 QMessageBox.question(... No 기본)
B:1134     self.ai_bridge.stop_playback()
B:1135     start = self._pending_generation
B:1137     def delete() -> Any:                       # worker thread
B:1138         self.ai_bridge.before_delete(session_id)
B:1139         if self.recorder.session_id == session_id:
B:1142             self.recorder.close()
B:1143             self.recorder.recording = None
B:1144         result = self.library.delete_session(session_id)
B:1145         return result, self._observe_pending()
B:1147     self.operation(delete, lambda value: self._delete_result(value[0], value[1], start))
```

- 계약의 "`operation(delete, _delete_result)`"는 실제로 **lambda가 `(result, snapshot)`을 풀어 `start`와 함께 넘기는 형태**다(B:1147). 실패하면 Task 규칙(§2.6)을 거쳐 공통 failure(B:491-501)만 지난다. `_adopt_pending`·`refresh_sessions` 재조회는 0이다 [확인] → c.1 사실 MATCH.
- `recorder.close()`(`app/desktop.py:361-375`)는 먼저 `_close_sources()`(362)를 부른다. `_close_sources`(284-301)는 source stop 실패를 모아 `RecordingError("CAPTURE_ACK_PENDING")`(**296**)를 낸다. 그 뒤 `get_session`의 `StateConflict("Session has a deletion intent")`만 흡수하고(366-372), 녹음 중이면 `stop()`(374)을 부른다. 그래서 `WRITER_ACK_PENDING` 같은 다른 SAFE code도 날 수 있다 [확인].
- `_delete_result`(B:1149-1182)의 분기:

| 분기 | B 행 | 결과 호출 | 결과 문구(정확) |
| --- | --- | --- | --- |
| 공통 머리 | 1150-1154 | `_completion_note`: 완료면 `로컬 원본·기록 삭제 완료 · 내보낸 사본은 남습니다.`, 아니면 `""` | (deletion_status에만 나온다) |
| 완료(DONE) | 1155-1156 | `_announce` | `로컬 삭제를 완료했습니다.` |
| (공통) | 1159 | `_adopt_pending(start, snapshot)` → `_apply_pending` → `_render_pending` → `_show_pending_deletions()`(announce 없음) | — |
| 대기·행 있음 | 1162-1165 | `_pending_attempts[...]`, `_render_pending()`, `_show_pending_deletions(announce=True)` → B:1342 `_announce(pending)` | `삭제 대기 {count}건 · {head} · {reason}. 원본 제거나 기록 정리가 끝나지 않아 아직 삭제되지 않았습니다. 종료 확인 후 ‘삭제 대기 재시도’를 선택하세요.`(B:1335-1339, head는 `원본 제거 보류` 또는 `삭제 기록 확인/정리 대기`) |
| 대기·행 없음 | 1166-1170 | `_announce` | `f"삭제 대기 · {reason} · 아직 삭제되지 않았습니다. 목록을 다시 확인합니다."`(reason = `_DELETION_REASONS.get(code, "삭제 상태 확인 필요")`, 예 `원본 파일 제거 실패`) |
| NOT_FOUND(그 밖의 미완료) | 1171-1174 | `_announce(_REFUSALS["NOT_FOUND"])` | `세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다.` |
| 꼬리 | 1175-1182 | `recording is None`이면 `_started_at=None`(1175-1176), `refresh_sessions()`(1177), 패널 초기화(1178-1182: `panel.session_id == session_id`이고 선택이 바뀐 경우) | — |

- DONE의 `_announce`(B:1156)는 `_adopt_pending`(B:1159) **앞**이다. 대기·행 있음은 `_announce`(B:1342)가 `deletion_status.setText`(B:1343) **앞**이다.
- 대기·행 있음에서 snapshot이 error이면 `_pending_unconfirmed=True`가 된다(B:1248). 그러면 `_show_pending_deletions`의 `elif count`(B:1326)에 들어가지 않아 announce가 0이다. 이 경우 결과 문구는 어디에도 남지 않는다 [확인 + 추론]. 행 있음은 이전 목록에 행이 남아 있을 때만 생긴다. G05 8칸 밖의 경계다.
- `_observe_pending`(B:1184-1192)은 `(ValueError, OSError, sqlite3.Error)`만 잡는다. **KeyError는 잡지 않는다.** `args`가 1개이고 두 닫힌 code 중 하나면 그 code를, 아니면 `DELETION_HISTORY_UNAVAILABLE`을 `("error", code)`로 돌려준다 [확인].

### 2.5 재시도 경로 — 판정 **MOVED**

- `_retry_pending`(B:1359-1374): 진입 조건은 `busy`·`_pending_unconfirmed`·빈 목록이면 return이다(1361). `stop_playback`(1363) → `start`(1364) → **`_completion_note = ""`(1365)** → `operation(retry, done)`(1374).
- `_retry_one`(B:1376-1391)은 worker다. 항목마다 `Exception`을 잡고, `args[0]`이 `_DELETION_REASONS`에 있으면 그 code를, 아니면 `"OPERATION_FAILED"`를 `outcome["error"]`에 넣는다. 그래서 재시도 operation이 공통 failure로 가는 것은 `_observe_pending`의 KeyError 같은 드문 경우뿐이다 [추론].
- `_retry_done`(B:1393-1420):

```text
B:1411 if completed:
B:1412     self._completion_note = (
B:1413         f"로컬 원본·기록 삭제 완료 {completed}건 · 내보낸 사본·외부 백업은 남습니다."
B:1414     )
B:1415     self._announce(self._completion_note)
B:1416 self._render_pending()                     # → _show_pending_deletions() → deletion_status(1343)
B:1417 self._adopt_pending(start, snapshot)
B:1418 if not completed:
B:1419     self._show_pending_deletions(announce=True)   # → 1342 _announce(pending)
B:1420 self.refresh_sessions()
```

- 완료 문구는 `_announce`(B:1415)와 `deletion_status`(B:1317 결합 → B:1343 쓰기)에 함께 간다. 대기 문구도 `_announce`(B:1342)와 `deletion_status`(B:1343)에 함께 간다. alert 표시 중이면 warning에는 남지 않고 deletion_status에만 남는다 → c.1 사실 MATCH.
- RT-FAIL에서 `_pending_unconfirmed`이면 announce가 0이다(B:1319 분기). RT-DONE과 다른 항목 실패가 섞이면 완료 문구만 announce된다(B:1418) [확인].
- 재시도 결과 문구(정확):
  - RT-DONE: `로컬 원본·기록 삭제 완료 {n}건 · 내보낸 사본·외부 백업은 남습니다.`
  - RT-FAIL: 위 대기 1건 문구
  - deletion_status 확인 불가 문구(B:1320-1325): `"삭제 이력 확인 불가 · " + ("마지막으로 확인한 목록을 확인 전 상태로 보여줍니다. " if count else "") + "삭제 대기 목록을 확인하지 못해 재시도를 막았습니다. ‘새로고침’으로 다시 확인하세요."`

### 2.6 `ui/tasks.py`의 실패 code 규칙 — 판정 **MATCH**(행도 같음, fb6c500과 bytes 동일)

```text
tasks.py:69  def run(self) -> None:
tasks.py:70-71   try: result = self.operation()
tasks.py:72      except Exception as error:
tasks.py:74          code = getattr(error, "code", None)                                   # ①
tasks.py:75-78       if isinstance(error, (StateConflict, ValidationError, RecordingError))
                         and len(error.args) == 1:
tasks.py:79              candidate = error.args[0]
tasks.py:80-81           if isinstance(candidate, str) and candidate in self.SAFE_CODES:
                             code = candidate                                               # ② ①을 덮음
tasks.py:82-83       if not isinstance(code, str) or code not in self.SAFE_CODES:
                         code = "OPERATION_FAILED_MEDIA_PRESERVED"                          # ③
tasks.py:84          self.signals.failed.emit(code)
tasks.py:86      else: self.signals.finished.emit(result)
```

- `Task.SAFE_CODES`(tasks.py:20-61)는 `frozenset` 37개다(정규식 계수, 중복 0) [확인]:
  - 동의·예산·원격: CONSENT_REQUIRED, BUDGET_REQUIRED, BUDGET_EXCEEDED, CANCELLED, REMOTE_OUTCOME_UNKNOWN
  - 의존성·모델·자원: DEPENDENCY_MISSING, MODEL_MISSING, RESOURCE_EXHAUSTED, CAPABILITY_UNSUPPORTED, LOCAL_EXECUTION_UNVERIFIED
  - 장치: DEVICE_UNAVAILABLE, DEVICE_ACCESS_DENIED, FORMAT_CHANGED, STOP_TIMEOUT, DEVICE_STOP_FAILED, DEVICE_RELEASE_FAILED
  - ACK 대기: CAPTURE_ACK_PENDING, WRITER_ACK_PENDING, MODEL_DOWNLOAD_ACK_PENDING, INFERENCE_ACK_PENDING
  - 캡처 시작 실패: CAPTURE_START_FAILED_ACK_PENDING, CAPTURE_START_FAILED_MEDIA_PRESERVED
  - 모델 내려받기·선택: MODEL_DOWNLOAD_CANCELLED, MODEL_CHECKSUM_MISMATCH, LOCAL_MODEL_REQUIRED, AI_MODEL_CHANGE_REQUIRES_IDLE, RESOURCE_GPU_UNAVAILABLE, MODEL_DOWNLOAD_REQUIRES_APPROVAL
  - GPU 런타임: GPU_RUNTIME_UNAVAILABLE, GPU_RUNTIME_DAMAGED, GPU_RUNTIME_NOT_INSTALLED, GPU_RUNTIME_LATE, GPU_RUNTIME_UNSUPPORTED, GPU_RUNTIME_ARCHIVE_INVALID, GPU_RUNTIME_ALREADY_INSTALLED, GPU_RUNTIME_OPERATION_ACTIVE, GPU_RUNTIME_IN_USE
- `DELETION_HISTORY_UNAVAILABLE`과 `DELETE_HISTORY_CONFLICT`는 없다 → c.1 사실 MATCH.
- 형: `ValidationError(ValueError)`는 `domain/__init__.py:25`, `StateConflict(ValueError)`는 `:29`, `RecordingError(RuntimeError)`는 `app/recording.py:45`다. 세 형의 하위 클래스는 `src` 안에 없다(grep 0). 그래서 정확 일치 판정에서 `type(e) is X`와 `isinstance(e, X)`의 결과가 현재 코드로는 같다 [확인].
- `main.py:62`가 이미 `from recoryn.ui.tasks import Task`를 import한다. α-M worker가 같은 `Task.SAFE_CODES` 객체를 쓸 수 있다.

### 2.7 범위 밖 경로(C-O8) — 판정 **MOVED**(내용 같음)

| 계약 | B 행 | 문구 |
| --- | --- | --- |
| H:434 전원 suspend | **B:449** | `절전 알림 · 캡처와 저장 종료 확인 중입니다.` |
| H:436 전원 resume | **B:451-454** | `절전 복귀 · 자동 녹음 재개 없음. 종료 확인 후 재개를 직접 선택하세요. 중단 구간은 복원되지 않습니다.` |
| H:542 즉시 안내 | **B:586-588**(`start_recording`, 579-580 busy·버튼 검사 뒤) | `장치를 새로고침한 뒤 녹음할 마이크 또는 시스템 출력을 선택하세요.` |
| H:1466 즉시 안내 | **B:1615**(`closeEvent`, busy일 때) | `현재 작업의 확인을 기다린 뒤 닫아주세요.` |

- `_power_event`(B:434-455)
  - `_closing_requested`이면 return한다(435-436). suspend·resume 모두 이력 영수증을 무효화한다(437-445). resume은 `_request_history(force=True)`도 부른다.
  - 끝에서 `_drain_power()`(455)를 부른다.
  - **suspend만** `_pending_suspend=True`(447)를 세운다. 그러면 busy가 아닐 때 즉시 절전 operation이 시작되고, LT-B에서는 그 success가 결과 영역을 비운다. resume은 operation을 시작하지 않는다 [추론]. 그래서 LT-08을 resume으로 구성하면 "결과 영역 불변"이 깨끗하게 관측된다.

### 2.8 `_tick`의 장치 alert 재주장과 `_pending_*` 재조회 흐름 — 판정 **CHANGED**(X1의 순서 변경, 재주장 의미 같음)

```text
B:1534 self._request_history()
B:1535 if self._closing_requested: return
B:1537-1539 elapsed
B:1542 blocks, health = self.recorder.observations()
B:1543 if health:
B:1544     self._alert("장치 상태: " + str(health[-1].get("code", "CAPTURE_WARNING")))
B:1545-1589 recording 블록(1552-1554 저장 실패 alert, 1555-1558 유실 alert, captured C-L)
B:1590-1592 else: captured "수락된 오디오: 없음"
B:1593-1596 meters
B:1597-1599 if self._pending_deletions: self._show_pending_deletions()   # announce 없음
B:1600-1603 try: self.ai_bridge.tick() except _SAFE_READ_ERRORS: pass   # X1/GD-26: 마지막
```

- `DesktopRecorder.observations()`(`app/desktop.py:357-359`)는 `list(self._health)`를 그대로 돌려준다(pop하지 않음). `_health`는 `start()`의 `self._health.clear()`(**:126**, lock 124-127)에서만 비워진다. 쓰기는 `_on_health`(177-233)의 append(231-233)다 [확인]. 그래서 장치 alert는 다음 시작까지 tick마다 다시 쓰인다 → C-O9 사실 MATCH. H의 `ai_bridge.tick()`(H:1418)은 alert 앞이었으나 B에서는 마지막이고 guard 안이다.
- `_tick`은 `_announce`를 부르지 않는다. `_show_pending_deletions()`(B:1599)는 announce 없이 deletion_status만 다시 쓴다. → 결과 영역을 `_announce` 안에서 쓰면 tick이 결과 영역을 건드리는 경로가 없다.
- 재조회 흐름:
  - `refresh_sessions`(B:651-667): `_closing_requested`이면 return(653-654). `fresh_history`이면 감사만 요청하고 return(655-660). 아니면 inventory 세대 증가(661-663) → `_render_sessions`(665) → `_start_inventory`(666) → `_refresh_pending`(667).
  - `_render_sessions`(745-788)는 `list_sessions` 실패를 `_SAFE_READ_ERRORS`로 잡는다(750-756, GS-P01b C-R9). 선택이 사라지면 `currentItemChanged.emit`(785)을, 아니면 `_session_selected()`(787)를 부르고, `_update_controls`(788)로 끝난다.
  - `_refresh_pending`(1194-1200)은 `_pending_generation += 1`(1197)과 요청을 하고 `_start_pending`(1202-1223)으로 `_inventory_pool`에서 `_observe_pending`을 돌린다. 결과는 `_apply_pending`(1233-1249)이 세대가 같을 때만 적용한다(1234-1235).
  - `_adopt_pending(start, snapshot)`(1225-1231)은 `_pending_generation == start`일 때만 세대를 올리고 snapshot을 적용한다. 삭제·재시도 중에 `refresh_sessions()`가 있었으면 건너뛴다(대기·행 없음의 원인 ②).
  - `closeEvent`(1609-1653)는 `_closing_requested=True`(1618)와 pending·selection 세대 증가(1623-1626)를 한다. 그 뒤 `refresh_sessions`는 no-op이다.

### 2.9 GS-P01b의 details 쓰기 계수와 결과 영역 — 판정 **해당 없음(상호작용 0)**

- 계수 이름은 `self._details_writes`(B:187, int)다. 함께 쓰는 것은 플래그 `self._own_details_write`(B:188), slot `_details_written`(B:844-846)이다. slot은 `self.details.textChanged`에만 연결된다(B:366). `self.details`는 `QPlainTextEdit`(B:363-367)다.
- selection 결과 쓰기는 `_set_selection_details`(B:848-853)로 플래그를 세워 계수에서 뺀다.
- 그 밖의 details 쓰기는 계수를 올린다. 해당하는 곳은 `_pin_review`(B:930), 건강 상세(B:952·985)다.
- 선택 요청은 요청 시점 계수를 담는다(B:866). 결과 적용 때 계수가 다르면 버린다(B:899, C-R1d).
- 새 결과 영역은 별도 `QLabel`이다. `details.textChanged`에 연결하지 않으면 `_details_writes`에 영향이 없다. LT-B 비움이나 결과 쓰기가 details를 건드리지 않는 한 C-R1d·R10 의미는 그대로다 [확인 + 추론].

## 3. 기존 시험 영향(BASE 사본 기준, 계약대로 구현했을 때의 예상)

### 3.1 warning·결과 경로 단언 전수

grep `warning\.text\(\)|\.warning\b`는 10개 파일에서 45건이고, `deletion_status`·private 호출 검색을 더했다. 아래 "기대"는 시험 원문이다. A는 alert 상태다.

| 파일:줄 | 시험(케이스) | 기대 | 지나는 경로 | 예상 |
| --- | --- | --- | --- | --- |
| `tests/ui/test_desktop_ui.py:51` | `test_ui_has_no_implicit_device_start_and_keyboard_actions`(장치 미선택 시작) | `"선택" in warning` | 즉시 안내 B:586(범위 밖) | 무영향 |
| `tests/ui/test_desktop_ui.py:67-68` | `test_worker_exception_is_redacted_and_controls_recover` | `"secret" not in`, `"OPERATION_FAILED_MEDIA_PRESERVED" in warning` | K4 failure, A0(timer는 돌지만 health 없음) | 무영향(C-O2: A0이면 warning에도 씀) |
| `tests/ui/test_desktop_ui.py:203` | QT-S3-05/06(`QT_S3_CASES` 139-148) | `"OPERATION_FAILED_MEDIA_PRESERVED" in warning` | K2 종료 failure, `_closing_requested` 중 tick은 B:1535에서 return → A0 | 무영향 |
| `tests/ui/test_desktop_ui.py:196·210` | QT-S3-03/04/07/08 | excepthook 0(`reported == []`) | 파괴된 창 × success/failure | **조건부.** LT-B 비움이 alive guard 안이어야 한다(§5-1) |
| `tests/integration/test_desktop_independent.py:385` | `test_normal_native_status_is_not_presented_as_capture_failure` | `"CAPTURE_WARNING" not in warning`(시작 + tick 뒤) | STARTED 직접 쓰기 | 무영향 |
| `tests/integration/test_desktop_independent.py:531` | `test_ui_model_ack_failure_does_not_close_content_store_or_resume_polling` | `"ACK_PENDING" in warning` | K2 failure `StateConflict("MODEL_DOWNLOAD_ACK_PENDING")` → SAFE, A0 | 무영향 |
| `tests/integration/test_desktop_independent.py:691` | `test_b21_delete_keeps_pending_capture_handle_then_clears_stale_polling[True]` | `not _closing and "ACK_PENDING" in warning` | K1 삭제 F2: `ControlledSource.stop_pending` → `STOP_TIMEOUT` → `_close_sources` → `CAPTURE_ACK_PENDING`(desktop.py:296). timer.stop(), A0 | **조건부.** α-M이 Task 규칙을 그대로 써야 통과한다(MO-12가 깨는 지점). 692-701의 재삭제·`list_sessions()==[]`·`record_button` 활성도 유지돼야 한다 |
| `tests/integration/test_desktop_independent.py:849-855` | `test_b21_delete_pending_reader_is_visible_as_pending_not_silent_disappearance` | tick 3회 뒤 warning에 `"삭제"` + (`"대기"`/`"진행"`/`"DELETE_PENDING"`) | 대기·행 있음 → `_announce(pending)` A0, tick은 warning 불변 | 무영향 |
| `tests/integration/test_desktop_independent.py:865` | 같은 시험 | `"완료" in deletion_status` | 재시도 완료 | 무영향 |
| `tests/ui/test_capture_start_ui.py:554` | `test_real_window_waits_for_an_accepted_frame_after_start_and_resume` | `"녹음 중입니다" not in warning` | STARTED | 무영향 |
| `tests/ui/test_live_ui.py:334-335` | `test_delete_pending_keeps_visible_reason_and_retries_hidden_session_after_reader_ack` | `"삭제 대기" in warning`, `"원본 제거 보류" in deletion_status` | 대기·행 있음 A0 | 무영향 |
| `tests/ui/test_live_ui.py:345` | 같음 | `"삭제 완료" in deletion_status` | 재시도 완료 | 무영향 |
| `tests/ui/test_operation_busy_ui.py:291` | `seen()` 진단 | (단언 아님) | — | 무영향 |
| `tests/ui/test_recovery_ui.py:432` | G04-U1 | `warning == DEFAULT_WARNING`(창 생성 직후) | 초기 문구 B:301-303 | 무영향(warning 초기 문구를 바꾸지 말 것) |
| `tests/ui/test_recovery_ui.py:470` | G04-U2 | `"복구 결과를 확인하세요" in warning` | RECOVERED A0(timer.stop) | 무영향 |
| `tests/ui/test_recovery_ui.py:566` | G04-U5 | `"세션을 확정했습니다" in warning` | FINALIZED ③ | 무영향 |
| `tests/ui/test_recovery_ui.py:575` | G04-U5 | `warning.startswith("오디오 내보내기 완료")` | EXPORTED | 무영향 |
| `tests/ui/test_recovery_ui.py:613` | G04-U7 | `warning == "녹음 중인 세션은 정지 후 복구하거나 확정할 수 있습니다."` | REFUSAL 비동기 | 무영향 |
| `tests/ui/test_recovery_ui.py:742` | G04-FIX2-UI-0/1(win32 전용) | `"링크·하드 링크를 제거" in warning`(**settle 전**, 동기) | REFUSAL 동기 | **조건부.** 동기 경로가 같은 호출 안에서 warning을 써야 한다 |
| `tests/ui/test_track_health_ui.py:81` | `test_reviewer_presentation_and_late_diagnostics`(G08-FIX1-{20,21,22,28,29} 중 확정 분기) | `"이미 확정됨" in warning` | FINALIZED ① | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:721-726` | G05-FIX1-0006(실제 timer) | warning 집합이 `{DROP_WARNING}`뿐 | tick 재주장, pending 갱신 | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:727-728` | G05-FIX1-0006 | deletion_status에 `"삭제 대기 1건"`, `"원본 제거 보류"` | | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:740-741` | `device_alert` helper(일회성 A1) | `warning == "장치 상태: " + code` | `_tick` → `_alert` | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:764-765` | G05-FIX1-0007 | `warning == alert`, deletion_status에 대기 1건 | tick·새로고침 | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:785-788` | G05-FIX1-0008 | `warning == alert`(재시도 실패 뒤) | `_retry_done` → `_announce` guard | 무영향(결과 영역에는 대기 문구가 감. 단언 없음) |
| `tests/ui/test_pending_deletion_ui.py:814-819` | G05-FIX2-0000 | `warning == "세션을 찾을 수 없습니다. 목록을 새로 고쳤습니다."` | NOT_FOUND A0 | 무영향(cases c.4 재사용 회귀 행) |
| `tests/ui/test_pending_deletion_ui.py:837·843` | G05-FIX2-0001 | 시험이 warning을 직접 쓴 뒤 tick·새로고침에도 유지 | tick | 무영향(결과 영역 쓰기 0) |
| `tests/ui/test_pending_deletion_ui.py:880·883` | G05-FIX2-0002 | `warning == STORAGE_ALERT`(재시도 뒤) | 재시도 × 저장 alert | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:907-908` | G05-FIX2-0003 | `warning == alert`, deletion_status에 `"로컬 원본·기록 삭제 완료"` | DONE × A1 | 무영향 |
| `tests/ui/test_pending_deletion_ui.py:274·354·378·418·458·527·530` | G05 UI·U·FIX1 | deletion_status 부분 문구 | `_show_pending_deletions` | 무영향(deletion_status를 바꾸지 않는 한) |
| `tests/ui/test_gsp01b_safe_reads_ui.py:395` | `seen()` 진단 | — | — | 무영향 |
| `tests/ui/test_gsp01b_safe_reads_ui.py:751` | `sentinels()`(tick 출력 표지) | tick이 쓴 값 | tick | 무영향 |
| `tests/ui/test_gsp01b_safe_reads_ui.py:764` | `exposed()` canary | details·warning·recovery_status | — | 무영향. 결과 영역은 검사 대상이 아니므로 c 시험이 별도로 canary를 본다 |
| `tests/ui/test_gsp01b_safe_reads_ui.py:1010·1020` | GSP01B-T1-R9(pause_resume) | warning이 클릭 전과 같음(U3) | pause_resume success, done이 warning을 쓰지 않음 | 무영향(LT-B는 결과 영역만 비움) |
| `tests/ui/test_gsp01b_safe_reads_ui.py:1045-1075` | GSP01B-T1-R10-X{1,2,3}-{recover,finalize} | `window.warning.setText`를 **인스턴스 monkeypatch**로 가로챈다. warning 쓰기 순간의 details에 결과 문구가 있어야 하고, 최종 `warning == RECOVER_WARNING/FINALIZE_WARNING`이어야 한다 | RECOVERED·FINALIZED A0 | **조건부.** helper가 `self.warning.setText`(인스턴스 속성 조회)로 쓰고, `_pin_review` **뒤**에 불려야 한다(§5-4) |
| `tests/ui/test_gsp01b_safe_reads_ui.py:1148` | GSP01B-T2-Q2(tick) | `warning == DEVICE_ALERT` | tick | 무영향 |
| `tests/ui/test_gsp01b_safe_reads_ui.py:1524` | GSP01B-L08 | `warning == STORAGE_ALERT` | tick | 무영향 |
| `tests/ui/test_x1_tick_isolation_ui.py:223·251·286·296·304·434·466·535` | X1 행들 | tick 표지·alert 문구 | tick(시작은 193의 `start_recording`) | 무영향 |
| `tests/ui/test_secret_lifetime_ui.py:788` | row 14 | `library.delete_session`을 인스턴스 monkeypatch하고 결과를 관측 | 삭제 worker | **조건부.** worker가 계속 `self.library.delete_session(session_id)`(위치 인자 1개)를 불러야 한다 |
| `tests/ui/test_secret_lifetime_ui.py:804` | 재시도 row | `pool.submit(window._retry_one, sid, generation)` 직접 호출, `"result" in retried` | `_retry_one` | **조건부.** `_retry_one` 서명·반환 형태를 바꾸지 말 것 |

- "조정 필요"는 0건으로 예상한다. 계약 cases c.3의 "기존 시험 파일은 고치지 않는다"와 맞다 [추론, 미실행].
- 시험이 직접 부르는 main.py private 함수는 `_tick`, `_power_event`, `_update_controls`, `_retry_one`, `_read_selection`(b), `_confirm_finalize`(monkeypatch) 등이다. 반면 `_delete_result`·`_retry_done`·`_announce`·`_show_refusal`·`_adopt_pending`·`_observe_pending`·`_alert`를 직접 부르거나 monkeypatch하는 시험은 0이다(grep) [확인]. 그래서 이 함수들의 서명은 바꿀 수 있다.

### 3.2 구현이 지켜야 하는 조건(위 "조건부" 5개)

1. LT-B 비움은 `a11y.alive(self)` guard 안에 둔다. 없으면 QT-S3-03/04에서 삭제된 QLabel에 접근해 excepthook이 난다(MLT-3).
2. 삭제 α-M의 일반 code는 `Task.SAFE_CODES` ①~③ 규칙을 그대로 쓴다. 그래야 `:691`의 `CAPTURE_ACK_PENDING`이 남는다.
3. REFUSAL 동기 경로는 클릭 호출 안에서 warning을 쓴다(A0). G04-FIX2-UI가 settle 전에 단언한다.
4. RECOVERED·FINALIZED의 helper 호출은 `_pin_review` 뒤에 두고 `self.warning.setText`로 쓴다(R10의 인스턴스 monkeypatch가 가로챈다).
5. 삭제 worker의 `self.library.delete_session(session_id)` 호출 형태와 `_retry_one` 서명을 유지한다.

## 4. 결과 영역 위치·이름 제안

### 4.1 창 레이아웃(`_build` B:241-427, 중앙 `QVBoxLayout`) [확인]

| 순서 | 위젯 | 생성·추가 행 | 초기 텍스트 | 접근성 이름 |
| --- | --- | --- | --- | --- |
| 1 | `history_status` QLabel | 247-253 | `삭제 이력 확인 중` / 검증됨 문구 | `삭제 이력 검증 상태` |
| 2 | `indicator` QLabel | 245-246·254-255 | `대기 · 로컬 전용` | `녹음 및 저장 상태` |
| 3 | 장치 바(콤보·`devices_button`) | 256-267 | | `마이크 장치`, `시스템 출력 장치` |
| 4 | 미터 | 268-278 | | `마이크 음량`, `PC 소리 음량` |
| 5 | 제어 버튼·`elapsed` | 279-291 | | |
| 6 | `captured` QLabel | 284-285·292 | `수락된 오디오: 없음` | `트랙별 수락된 오디오 시간; 경과 시간과 다릅니다` |
| 7 | `track_health` QLabel | 293-296 | `트랙 건강: 관측 대기` | `트랙별 건강·확인된 큐 유실·미상 구간` |
| 8 | **`warning` QLabel** | **301-306** | `녹음 전 참여자 동의와 적용 규정을 확인하세요. 외부 전송은 기본 차단됩니다.` | **`경고 및 처리 결과`**(305) |
| 9 | `deletion_status` QLabel | 307-310 | `""` | `삭제 진행·보류 이유와 원본 보존 상태` |
| 10 | `recovery_status` QLabel | 311-314 | `""` | `미확정 세션 안내` |
| 11 | splitter(목록·탭) | 315-362 | | |

### 4.2 제안

- **위치:** B:306 `layout.addWidget(self.warning)` 바로 뒤, B:307 `deletion_status` 앞. warning과 붙어 있어 "경고 / 작업 결과 / 삭제 상태 / 미확정 안내" 순으로 읽힌다.
- **형태:** 기존 상태 label 관례(deletion_status·recovery_status)를 따른다.
  - `self.operation_status = QLabel("")`, `setWordWrap(True)`, `setAccessibleName("작업 결과")`, `layout.addWidget(...)`
  - 설명까지 둘 때는 policy_status처럼 `a11y.name(widget, name, description)`(B:382-386, `a11y.py:294-298`)을 쓴다. 예: `"마지막으로 끝난 작업의 결과. 녹음·장치 경고는 경고 영역에 따로 표시됩니다"`. 설명은 선택이고 시험 기대에 넣지 않는다.
- **초기값은 `""`**(C-O7 "없으면 빈 문자열"). warning의 초기 안내 문구와 접근성 이름은 바꾸지 않는다. `test_recovery_ui.py:432`가 초기 문구를 정확히 비교한다.
- **이름 충돌:** `operation_status`·`작업 결과`는 src·tests에서 grep 0건이다 [확인].
- **기존 시험의 위젯 열거 영향:** 0이다 [확인].
  - `MainWindow`의 QLabel이나 위젯 전체를 `findChildren`으로 순회하는 시험은 없다.
  - `test_basis_a11y_ui.py`는 ContentPanel·PrivacyPanel 위젯을 명시 목록으로 검사하고(1537-1559), MainWindow에서는 `device_policy` 이름만 본다(1564-1582).
  - `test_provider_facts_ui.py:155`의 `findChildren(QLabel)` 대상은 PrivacyPanel이다.
  - `test_pending_deletion_ui.py:462`는 `findChildren(QPushButton)`에서 "새로고침" 버튼을 찾는다. QLabel 추가와 무관하다.
  - scripts·packaging에도 위젯 열거가 없다.
- **접근성 이름 겹침:** warning의 `경고 및 처리 결과`(B:305)에는 "처리 결과"가 들어 있어 새 영역과 뜻이 겹친다. 계약 §6에서 "G-P12 접근성과 조율"로 남긴 관찰이다. 이번 단위에서는 바꾸지 않고 보고서에 관찰로 적기를 권한다. 바꾸더라도 깨지는 시험은 없다(tests grep 0). 다만 범위 밖이다.
- **동적 알림:** warning은 `a11y.qt_announce`로 알리지 않는다. 결과 영역에도 알림을 더하는 것은 계약에 없다(G-P12 범위).

## 5. 구현 주의점

1. **LT-B 비움 위치(C-O7).** 비움은 success의 B:484(`busy=False`)와 B:485(`if done:`) 사이에 둔다. 이때 기존 B:487 guard와 별개인 두 번째 `if a11y.alive(self):` 안에 넣는다.
   - B:487 안에 넣으면 done이 쓴 결과를 지운다.
   - `operation()` 시작(B:474 부근)에서 비우면 LT-A가 된다. failure·success 꼬리의 `_drain_power`(B:489·501 → B:467)가 방금 쓴 결과를 지운다.
   - 비움은 12개 호출처(§2.1) 모두에 적용된다. 종료(`closed`)의 alive 창, 정지·일시정지·건강 상세처럼 결과 문구가 없는 성공도 결과 영역을 `""`로 만든다(LT-02).
2. **failure 쓰기(C-O1·C-O2).** B:499 한 줄을 helper 호출로 바꾼다. 결과 영역에는 항상 쓰고, warning에는 `_announce` 규칙을 따른다. 위치는 guard(B:494-495)와 capture 해제(B:496-498) 뒤, `_update_controls`(B:500)·`_drain_power`(B:501) 앞을 그대로 둔다. 파괴된 창에서는 guard가 먼저 return한다(QT-S3-07/08).
3. **단일 helper(C-O5·C-O6, GD-10a).** 결과 영역 쓰기를 `_announce`(B:1309-1313) **안에서 guard보다 먼저** 하면 다음이 한 번에 결과 영역으로 간다.
   - 삭제 3분기(B:1156·1168·1174)
   - 대기 announce(B:1342)
   - 재시도 완료(B:1415)와 재시도 실패(B:1419 → B:1342)

   S1 다섯 경로는 B:574·941·1027·1093·1119의 직접 쓰기를 같은 helper로 바꾼다. 다만 변이 정의가 "`_announce` 안의 결과 쓰기"(MO-2)와 "guard 뒤로 이동"(MG10)이므로 결과 쓰기는 `_announce` 한 곳에만 둔다. 이름을 새로 지을지(H2 `_report`)는 cases c.4 변이 정의와 맞춰 정한다.
4. **RECOVERED·FINALIZED 순서.** B:1025(refresh) → B:1026·1092(`_pin_review`, details 직접 쓰기) → helper 순서를 유지한다(GS-P01b R10).
5. **STARTED(GD-11a (b), I2 예외).** B:605는 helper를 거치지 않는다. 결과 영역과 warning에 **직접** 쓴다. `_alert_text`는 지우지 않는다. 시작 성공 뒤 warning이 `_alert_text`와 달라지므로 이후 `_announce`는 warning에 쓴다. 다음 tick에서 alert는 `_health`가 비었으므로(desktop.py:126, worker에서 start 중 비움) 새 관측이 없는 한 다시 쓰이지 않는다.
   - STARTED × A2 구성 조건(정적 확인, [추론]):
     - 이전 녹음은 정지돼 저장 상태가 CREATED/RECORDING/PAUSED가 아니어야 한다. 그렇지 않으면 `start()`가 `RECORDING_ALREADY_ACTIVE`(desktop.py:110-115)를 낸다. DEFERRED 정지는 PAUSED로 남는다(B:518-519 주석).
     - `record_button`이 켜져 있어야 한다(B:579).
     - `_on_health`는 `recorder is self.recording`이고 generation이 None이면 append한다(221-233).
6. **REFUSAL 동기와 진행 중 operation.** `recover_selected`는 busy를 보지 않는다(B:993-1000). 그래서 진행 중 operation이 있을 때 동기 거부가 결과 영역을 바꾸면, 그 operation의 success가 LT-B로 결과 영역을 비운다. LT-06은 operation이 없는 상태에서 구성해야 판별이 깨끗하다 [추론].
7. **삭제 α-M(C-O4·C-O4b·C-O3).**
   - worker(B:1137-1145)는 `before_delete`·`recorder.close()`·`delete_session` 전체를 `except Exception`으로 감싼다(Task.run과 같은 범위).
   - 정확 일치 두 경우(형 + `args == (code,)`)만 닫힌 code로 바꾸고, 나머지는 `Task.SAFE_CODES` ①~③을 그대로 따른다.
   - 실패 뒤에도 `self._observe_pending()` snapshot을 돌려준다.
   - 주의 1: `_observe_pending`은 KeyError를 잡지 않는다(B:1188). except 안에서 snapshot을 뜨다가 KeyError가 나면 Task 공통 failure로 빠진다.
   - 주의 2: `recorder.close()`가 성공한 뒤 `delete_session`이 실패하면 `recorder.recording`은 이미 None이다(B:1143). 실패 분기에서도 `_started_at=None`(B:1175-1176 규칙)을 적용할지 정한다. 적용하지 않으면 경과 시간이 계속 오른다(B:1537-1539) [추론].
   - 주의 3: F3/F4가 intent 기록 뒤라면 선택 세션이 목록에서 사라진다. `_session_selected`의 None은 바로 return한다(B:813-814, OBS-8). 그래서 details·AI 패널에 이전 세션이 남을 수 있다. 성공 경로의 패널 초기화(B:1178-1182)를 실패 분기에도 둘지는 계약 밖의 선택이다.
   - 반환 형태는 B:1147 lambda와 함께 바꾼다. 이 형태를 직접 보는 시험은 0이다.
   - 성공 신호로 오므로 LT-B 비움 → 실패 문구 쓰기 순서가 자연스럽다.
   - 재조회는 `_adopt_pending(start, snapshot)` + `refresh_sessions()`(fresh_history 없이)다. 닫기 요청 중이면 `refresh_sessions`가 no-op이다(B:653-654). 삭제 중 닫기는 busy 때문에 일어나지 않는다(B:1614-1616).
   - MO-5 판별: 둘 중 하나만 지우면 다른 하나가 settle 뒤 목록을 맞춘다. `refresh_sessions`가 `_refresh_pending`(B:667)을 부르기 때문이다. 그래서 대기 목록과 세션 목록을 모두 저장 진실과 대조해야 한다.
8. **범위 밖 경로 불변(C-O8).** B:449·451·586·1615의 직접 `warning.setText`는 그대로 둔다. LT-08은 `_power_event("resume")`로 구성한다. suspend는 B:447·455로 절전 operation을 시작하고, 그 success가 결과 영역을 비운다.
9. **C-O9 불변.** `_tick`(B:1533-1603)과 `_alert`(B:1605-1607)는 바꾸지 않는다. 결과 영역은 tick에서 쓰지 않는다. `_show_pending_deletions`의 `announce=False` 경로(B:1280·1599)도 결과 영역을 건드리지 않게 둔다(MLT-4).
10. **시험 fixture.**
    - settle 조건은 GS-P01b의 `idle()`(`tests/ui/test_gsp01b_safe_reads_ui.py:373-383`)과 같게 둔다. 여기에는 `_selection_tasks`·`_selection_requested`가 들어 있다. b 이후 선택 읽기가 `_inventory_pool`에서 비동기로 돌기 때문이다. 영수증 단언은 `deletion_history_status() == {"status": "READY", "code": ""}`(같은 파일 798-799 `receipt`)다.
    - A1은 `test_pending_deletion_ui.py:731-741`의 일회성 `device_alert` 방식이다.
    - A3은 alert 뒤 `start_recording` 장치 미선택 즉시 안내(B:586)로 만든다.
    - 시험 module은 `ui.tasks`·`_REFUSALS`·`_DELETION_REASONS`를 import해 기대를 만들지 않는다(cases c.3 oracle).
11. **삭제 worker의 선례.** `ai_bridge.operation`의 `guarded`(`ui/ai_bridge.py:386-402`)는 worker에서 예외를 잡아 정상 결과로 돌려주는 선례다. 다만 `StateConflict("DELETION_HISTORY_UNAVAILABLE")`(교차형)를 닫힌 결과로 바꾸므로, 형 규칙은 c의 C-O4와 다르다. 형 규칙까지 복사하지 않는다.

## 6. 한계

- 전부 정적 읽기다. "무영향" 예상과 [추론] 표시는 실행으로 확인하지 않았다.
- BASE는 X1·GS-P01b **후보** 위에 있다. b가 검토에서 바뀌면 §1 대응표와 §2.8·§2.9·§3의 b 시험 행 번호를 다시 맞춰야 한다.
- `test_recovery_ui.py:742`(win32 NTFS 전용)는 이 환경에서 건너뛸 수 있다. 동기 REFUSAL의 비NTFS 대체 구성은 r2 조사 §1.2의 `Library._inspect_media_path` `OSError` 방식이다.
