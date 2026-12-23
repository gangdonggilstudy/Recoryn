# GS-P01b BASE 코드 지도(정적 조사)

- 작성: rcy-claude-p8 세션의 하위 에이전트. 정적 읽기만 했다(시험·빌드·probe 실행 0). 결론은 상위 세션이 직접 확인한다.
- BASE: `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(OBS1-FIX 공개 후보, parent `ddbb909`). 사본 `build/gs-p01b/run/base-lf/`. `src/recoryn/ui/main.py` 1542줄, sha256 `91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549`(`git show 6a69f8c:…`과 사본 일치 확인).
- 계약: `build/gs-p01-contract/r4/contract.md`(행 번호는 fb6c500 기준), `r4/cases.md` b.3·b.4.
- 아래 행 번호는 따로 적지 않으면 **BASE main.py**다.

## 0. 검증 방법과 범위

- `git diff --stat fb6c500 6a69f8c -- src/`: 바뀐 src는 `src/recoryn/ui/main.py` 하나(+53/−20). `app/status.py`, `ui/content.py`, `ui/ai_bridge.py`, `ui/tasks.py`, `app/desktop.py`, `storage/library.py`는 fb6c500과 같다. 그래서 계약의 이 파일들 행 번호는 그대로 맞다.
- 시험 파일 중 fb6c500→BASE에서 바뀐 것은 `tests/ui/test_desktop_ui.py`(134행 뒤 QT-S3 추가), `tests/ui/test_resource_policy_ui.py`(131행 뒤·230·572 추가), `tests/ui/test_operation_busy_ui.py`(새 파일)뿐이다. 계약이 인용한 `test_track_health_ui.py`, `test_recovery_ui.py`, `test_blocked_reason_ui.py`, `test_pending_deletion_ui.py`, `test_device_policy_ui.py`의 행은 그대로다.
- main.py 행 대응은 `git diff -U0 fb6c500 6a69f8c`의 hunk로 함수를 만들고, fb6c500의 모든 비변경 행이 대응 BASE 행과 글자 그대로 같은지 스크립트로 비교했다(불일치 0).

## 1. 행 대응표

### 1.1 구간 대응(fb6c500 → BASE)

hunk: `-460,2 +460,5` / `-469,2 +472,3` / `-474,0 +479,2` / `-482,3 +488,30` / `-487,9 +520,5` / `-497,2 +526,2` / `-1482 +1511,4` / `-1487 +1519,2`.

| fb6c500 | BASE | 비고 |
| --- | --- | --- |
| 1~459 | 같음 | |
| 460~461 | 바뀜(460~464) | `operation()` 시작부. OBS1-FIX가 Task 생성 예외 복구를 넣음 |
| 462~468 | +3 | |
| 469~470 | 바뀜(472~474) | success의 alive guard(QTIMER) |
| 471~474 | +4 | |
| (474 뒤 삽입) | 479~480 | failure의 alive guard(QTIMER) |
| 475~481 | +6 | |
| 482~484 | 바뀜(488~517) | 연결·시작 예외 복구, `_recording_live` 신설(OBS1-FIX) |
| 485~486 | +33 | |
| 487~495 | 바뀜(520~524) | `_update_controls` 본문(OBS1-FIX) |
| 496 | +29 | |
| 497~498 | 바뀜(526~527) | |
| 499~1481 | **+29** | 선택 slot·건강 상세·복구·확정·삭제·`_tick` 대부분 |
| 1482 | 바뀜(1511~1514) | QTIMER `closed()` |
| 1483~1486 | +32 | |
| 1487 | 바뀜(1519~1520) | QTIMER |
| 1488~ | **+33** | `shutdown()` 등 |

QTIMER main(`4d7b297`, 계약의 "Q") → BASE: 1~459 같음, Q 460~461 바뀜, Q 462~484 **+3**, Q 485~487 바뀜(488~517), Q 488~489 +30, Q 490~498 바뀜(520~524), Q 499 +26, Q 500~501 바뀜, Q 502~ **+26**. (`ddbb909`→BASE의 main.py hunk도 같은 4개다.)

### 1.2 계약·사례 문서가 인용한 행(fb6c500 → BASE)

| 인용(fb6c500) | 뜻 | BASE | 판정 |
| --- | --- | --- | --- |
| `:162` | `_alert_text` 초기화 | 162 | MATCH |
| `:164-165` | `_inventory_pool`·max 1 | 164-165 | MATCH |
| `:412` | `_build` 끝 `_update_controls()` | 412 | MATCH |
| `:460` | operation 시작 `_update_controls()` | 없어짐. 이제 `operation()` 끝 497(task 시작 뒤) | CHANGED(OBS1-FIX) |
| `:469` | success `_update_controls()` | 473(alive guard 안) | CHANGED(QTIMER) |
| `:479` | failure `_update_controls()` | 485 | MOVED |
| `:489` | `_update_controls`의 `get_session` | `_recording_live` 514(guard 515) | CHANGED(OBS1-FIX) |
| `:571` | `pause_resume` `get_session` | 600(def 597) | MOVED |
| `:614` | `refresh_sessions`의 `_render_sessions(...)` | 643 | MOVED |
| `:700` / `:701-705` | `list_sessions` / except·실패 문구 | 729 / 730-734 | MOVED |
| `:731-734` | 선택 사라짐 → `currentItemChanged.emit` | 760-763 | MOVED |
| `:737` | `_render_sessions` 끝 `_update_controls()` | 766 | MOVED |
| `:755` | 선택 slot의 `_update_controls()` | 784 | MOVED |
| `:756-757` | `session_id is None` → return | 785-786 | MOVED |
| `:758-763` | `inspection_error` 분기 | 787-793(return 793 = fb `:764`) | MOVED |
| `:765-770` | `DIRECTORY_ONLY` 분기 | 794-799 | MOVED |
| `:771-782` | try ~ except ~ return | 800-811 | MOVED |
| `:772` / `:773` | 선택 `get_session` / `chunks` | 801 / 802 | MOVED |
| `:776-777` | I5 근거 주석 | 805-806 | MOVED |
| `:779-781` | 안전 문구 setPlainText | 808-810 | MOVED |
| `:794` | `capture_health`(try 밖) | 823 | MOVED |
| `:818` | 건강 상세 대기 문구 | 847 | MOVED |
| `:895` / `:967` | 복구·확정 done의 `get_session(...).state_version` | 924 / 996 | MOVED |
| `:1056-1060`(Q `:1059-1063`) | `_delete_result`의 패널 비우기 | **1085-1089** | MOVED(배정 지시의 "1059~1063"은 Q 행 번호다) |
| `:1066` | `_observe_pending` except(`sqlite3.Error` 포함) | 1095 | MOVED |
| `:1185` | `_pending_selected` 끝 `_update_controls()` | 1214 | MOVED |
| `:1418` | `_tick`의 `ai_bridge.tick()` | 1447 | MOVED |
| `:1419-1421` | observations·장치 alert | 1448-1450 | MOVED |
| `:1422-1447` | 녹음 블록 | 1451-1476 | MOVED |
| `:1424` | `_show_capture_status()` | 1453 | MOVED |
| `:1430` | 저장 실패 indicator 문구(M15) | 1459 | MOVED |
| `:1436` | `_tick` `chunks` | 1465 | MOVED |
| `:1447` | captured setText | 1476 | MOVED |
| `:1457` | `_alert`의 `_alert_text` 대입 | 1486 | MOVED |
| `:1491` | shutdown `_inventory_pool.waitForDone()` | 1524 | MOVED |
| `content.py:311` / `ai_bridge.py:1388-1390` | 선대입 | 같음 | MATCH |
| `desktop.py:88` / `:124-126` | epoch 표현 / `_health.clear()` | 같음 | MATCH |
| `recording.py:264` | epoch uuid4 | 같음 | MATCH |
| `status.py:30-40`(MC-2), `:38`(MC-1) | `capture_status` 분기 | 같음 | MATCH |
| `test_track_health_ui.py:292-300` | GD-27 | 같음 | MATCH |
| `test_recovery_ui.py:432`·`:675-703` | G01BR-16(b)·GD-24 | 같음 | MATCH |
| `test_blocked_reason_ui.py:782-799` | GD-24 | 같음 | MATCH |
| `test_device_policy_ui.py:264-275` | `audit()` 선례 | 같음 | MATCH |
| `test_pending_deletion_ui.py:437-468` | `.tmp-` 손상 선례(G05-UI-0057) | 같음 | MATCH |

## 2. 항목별 BASE 코드 지도

### 2.1 선택 slot `_session_selected`(772-825)

연결: `self.sessions.currentItemChanged.connect(self._session_selected)`(308). 직접 호출: `_render_sessions` 765(같은 선택 재렌더). 선택이 바뀐 재렌더는 763의 `emit`으로 들어온다. 생성자 206의 `refresh_sessions()`에서도 지나가지만 그때 선택은 None이다.

| 행 | 동작 | 비고 |
| --- | --- | --- |
| 773 | `session_id = self.selected_session()` | `selected_session` 768-770 |
| 774-777 | id가 `_health_selected_session`과 다르면 갱신하고 `_health_query_generation += 1`, 건강 cursor·version을 None | **같은 id 재호출은 건강 세대를 올리지 않는다**(시험 `test_track_health_ui.py:290-291`이 단언) |
| 778-783 | `_review_details`가 있고 다른 세션이 선택됐으면(None 제외) `_review_details = None` | |
| 784 | `self._update_controls()` | G1. D=E면 `_recording_live` 514가 GUI thread에서 `get_session`(OBS1-FIX가 guard) |
| 785-786 | `session_id is None`이면 return | details·AI 패널은 그대로 남는다(OBS-8) |
| 787-793 | `entry = self._inventory.get(session_id)`; `inspection_error`면 패널 비활성(789) → details `세션: {id}\n` + `_REFUSALS[code]`(790-792) → return | 동기. 저장소 읽기 0 |
| 794-799 | `DIRECTORY_ONLY`면 패널 비활성(797) → details `directory_only_lines(entry)`(798) → return | 동기. 패널 내용은 유지(P-a 선례) |
| 800-811 | `try: get_session(801); chunks(802); self.ai_bridge.selection(session_id)(803)` / `except (KeyError, ValueError, OSError):` 패널 비활성(807) + 안전 문구(808-810) → return | **`sqlite3.Error`는 잡지 않는다.** `ai_bridge.selection`도 같은 try 안이다 |
| 812 | `self.ai_bridge.panel.setEnabled(True)` | 동기 |
| 813-818 | `_review_details[:2] == (session_id, session.state_version)`이면 review 문구를 details에 쓰고 return | review 일치 판정은 지금 읽은 `state_version` 기준 |
| 819 | `_review_details = None` | |
| 820-825 | 일반 상세(아래) | `capture_health`(823)는 **try 밖**이다 |

일반 상세 문구(별도 구성 함수 없음, slot 안 f-string):

```python
self.details.setPlainText(
    f"세션: {session_id}\n녹음 상태: {session.state.value}\n확정 청크: {len(chunks)}\n"
    f"원본 트랙: {', '.join(sorted({item.track_id for item in chunks}))}\n"
    f"건강 정보: {self.library.capture_health(session_id)}\n\n"
    "원본 확정과 전사·요약 완료는 별개입니다. 실장비 호환성·무손실은 보장되지 않습니다."
)
```

- `건강 정보:`에는 `capture_health` dict의 repr이 그대로 들어간다.
- 다른 details 구성 함수: `directory_only_lines`·`recovery_view(...).lines()`·`finalize_lines`(`app/recovery.py`, import 53-58), `track_health_lines`(`app/status.py:59`).
- 예외 전파 경로: slot이 시그널로 불리면 Qt가 `sys.excepthook`으로 보낸다. 765 경로로 불리면 `_render_sessions` → `refresh_sessions`(643) → 호출자(done callback 450·591·605·623·920·992·1084·1327, history complete 672, `_show_refusal` 837, 생성자 206)까지 올라간다. inventory complete(714) 안에서 나면 715 `self._start_inventory()`를 건너뛰어 합치기가 멈춘다(Q7).
- Library 읽기 메서드(`storage/library.py`): `get_session` 1284-1292(`_live` 1124-1139 → 이력 검증 실패 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` 1137, 삭제 intent `StateConflict("Session has a deletion intent")` 1139, 행 없음 `KeyError` 1291, 닫힘 `ValueError("Library is closed")` 791), `chunks` 1694-1698(안에서 `get_session` 1696), `capture_health` 1834-1858(안에서 `get_session` 1838). `ValidationError`·`StateConflict`는 `ValueError` 하위다(`domain/__init__.py:25`·`:29`).

### 2.2 `_inventory_pool` 사용처·Task 형태·세대 관례·shutdown

| 행 | 내용 |
| --- | --- |
| 141-142 | 제어 pool `self.pool = QThreadPool(self)`, max 1. `operation()`이 쓴다(491). C-R1은 이것을 쓰지 않는다 |
| 164-165 | `self._inventory_pool = QThreadPool(self)`; `setMaxThreadCount(1)` |
| 166-169 | `_inventory_tasks: set[Task]`, `_inventory_generation = 0`, `_inventory_requested: int \| None`, `_inventory_loading` |
| 174 | `_history_tasks: set[Task]` |
| 652-682 | `_start_history`: `Task(lambda: self.history.execute(request))`, finished·failed를 `QueuedConnection`으로 `complete`에 연결, **`_inventory_pool.start(task)`(682)**. 주석 653-654 "Reuse the existing serial inventory executor" |
| 684-721 | `_start_inventory`: 합치기 표준형(아래). `Task(library.unfinished_inventory)`, **`_inventory_pool.start(task)`(721)** |
| 1101-1107 | `_refresh_pending`: `_pending_generation += 1`, `_pending_requested = …`, `_pending_loading = True`, `_start_pending()` |
| 1109-1130 | `_start_pending`: 같은 합치기 형태, `Task(self._observe_pending)`, **`_inventory_pool.start(task)`(1130)**. 주석 1129 "Same reader pool as the unfinished inventory: closing waits for both." |
| 1522-1529 | `shutdown()`(제어 pool worker에서 실행): `recorder.close()` → **`self._inventory_pool.waitForDone()`(1524)** → `_policy_pool.waitForDone()`(1525) → 모델·AI·consents·ledger 닫기 |

합치기 표준형(`_start_inventory` 684-721):

```python
def _start_inventory(self) -> None:
    if self._inventory_tasks or self._inventory_requested is None or self._closing_requested:
        return
    generation = self._inventory_requested
    self._inventory_requested = None
    task = Task(library.unfinished_inventory)
    self._inventory_tasks.add(task)

    def complete(result: Any, *, failed: bool = False) -> None:
        self._inventory_tasks.discard(task)
        if self._closing_requested:
            return
        if generation == self._inventory_generation:
            ...  # 적용
        self._start_inventory()  # only the newest coalesced request remains

    task.signals.finished.connect(complete, Qt.ConnectionType.QueuedConnection)
    task.signals.failed.connect(lambda code: complete(None, failed=True), Qt.ConnectionType.QueuedConnection)
    self._inventory_pool.start(task)
```

- 요청 쪽: `refresh_sessions` 639-640(`_inventory_generation += 1`, `_inventory_requested = _inventory_generation`), 644 `_start_inventory()`.
- 세대 올림 지점: `_inventory_generation` 426(절전), 639(새로고침), 1501(닫기). `_pending_generation` 1104·1136·1503. 닫기는 `_inventory_requested = None`(1502)·`_pending_requested = None`(1504)로 남은 요청도 지운다.
- 늦은 결과 버리기: inventory 697 `generation == self._inventory_generation`, pending `_apply_pending` 1141, 건강 상세 856-861.
- `Task`(`ui/tasks.py:19-86`): `QRunnable` + `TaskSignals(QObject)`의 `finished(object)`·`failed(str)`. `run`은 **모든 `Exception`**을 잡아 code로 바꾼다(70-84). code는 `StateConflict`·`ValidationError`·`RecordingError`이고 args 1개 str이며 `SAFE_CODES` 안일 때만 남고, 아니면 `OPERATION_FAILED_MEDIA_PRESERVED`다. Task 참조는 set(`_inventory_tasks` 등)에 두어 수명을 지킨다.
- 파괴된 창 guard 선례: `operation()` success 472 `if a11y.alive(self):`, failure 479-480 `if not a11y.alive(self): return`, `closed()` 1513·1519. `a11y.alive`는 `ui/a11y.py:41-43`(`shiboken6.isValid`). inventory·pending complete는 `_closing_requested`만 보고 alive는 보지 않는다.
- 순서: `refresh_sessions`는 `_render_sessions`(643, 여기서 `_session_selected` 765)를 `_start_inventory`(644)·`_refresh_pending`(645)보다 먼저 부른다. 그래서 같은 새로고침의 선택 읽기는 inventory·pending task보다 앞에 줄 선다(같은 priority FIFO는 Qt 구현 근거라 미검증).

### 2.3 건강 상세 요청 경로(839-886)

| 행 | 동작 |
| --- | --- |
| 840-842 | 선택 없음 또는 `self.busy`면 return |
| 843-844 | `_health_query_generation += 1`; `generation = …` |
| 845-846 | 다음 페이지면 cursor·version 유지 |
| 847 | `self.details.setPlainText("건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다")` |
| 849-853 | worker `read()`: `capture_health(session_id)` + `capture_health_details(...)` |
| 855-861 | done 세대 검증: `if self._closing_requested or generation != self._health_query_generation or session_id != self.selected_session(): return` |
| 862-880 | `track_health_lines(summary)` + legacy·rows JSON·다음 페이지 문구 → details |
| 882 | **`self.operation(read, done)`** — 제어 pool(`self.pool`)에서 돈다. busy가 선다 |
| 884-886 | `next_track_health_page` |

- 건강 상세와 선택 읽기는 다른 pool이다. 그래서 둘 사이의 결과 도착 순서는 FIFO로 정해지지 않는다. C-R1d(명시 상세 우선)는 세대로 구현해야 한다.
- 건강 상세 요청은 `_session_selected`를 부르지 않는다. 선택 읽기 세대를 바꾸려면 이 함수에서 따로 해야 한다(M21 대상 위치).
- 건강 읽기 실패는 `operation` failure(476-486)로 warning에만 쓴다. details는 847 문구로 남는다(현 동작, 범위 밖).

### 2.4 복구·확정 done(913-930, 987-1007)

| 행 | 복구 | 확정 |
| --- | --- | --- |
| 동기 거부 | 892-895 `inspection_error` → `_show_refusal`(835-837: warning + `refresh_sessions`) | 961 `_finalize_allowed()`, 964 `_confirm_finalize()` |
| worker | 897-911: `recover_session`, 거부 매핑(900-904), DELETE_PENDING이면 `(result, [], {})`(905-906), 아니면 worker에서 `chunks`·`capture_health`(909-910) | 969-985: 현재 녹음이면 `recorder.close()`·`recording=None`(970-973), `finalize_unfinished`(975), 거부 매핑(976-980), worker에서 `chunks`·`capture_health`(983-984) |
| done | 914-916 거부 dict → `_show_refusal` | 988-990 같음 |
| | **920 `self.refresh_sessions()`** | **992** |
| | 921 `text = recovery_view(...)` | 993 `finalize_lines(...)` |
| | **922-926 `_review_details = (session_id, self.library.get_session(session_id).state_version, text)`** — GUI 읽기 **924** | **994-998**, GUI 읽기 **996** |
| | 927 details = text | 999 |
| | 928-930 warning(RECOVERED) | 1000-1007 warning(FINALIZED 3변형) |
| 제출 | 932 `self.operation(recover, done)` | 1009 |

- done은 `operation` success(467-474)에서 `busy = False` 뒤, alive guard **앞**(470-471)에서 불린다. 924·996이 실패하면 예외가 success 밖으로 나가 472-474(`_update_controls`·`_drain_power`)를 건너뛴다(C-R5·R10).
- `refresh_sessions()`가 `_review_details` 대입보다 **먼저** 불린다. 그 안의 `_render_sessions` → `_session_selected`(같은 선택)는 아직 이전 `_review_details`를 본다. 비동기화 뒤에는 이 재렌더가 낸 선택 읽기 결과가 적용될 때 `_review_details`가 이미 서 있다(C-R1d의 "적용 시점 판정").

### 2.5 `_tick`(1440-1483)

| 행 | 순서 | 실패 시 현재 동작 |
| --- | --- | --- |
| 1441 | `self._request_history()` | |
| 1442-1443 | `_closing_requested`면 return | |
| 1444-1446 | 경과 시간(`elapsed`) | |
| **1447** | `self.ai_bridge.tick()` | 실패하면 아래 전부를 건너뜀 |
| 1448 | `blocks, health = self.recorder.observations()`(메모리, `desktop.py:357-359`) | |
| 1449-1450 | 장치 alert `_alert("장치 상태: " + code)` | |
| 1451-1452 | `recording = self.recorder.recording`; None이면 녹음 블록 전체 생략(captured 갱신 없음) | |
| 1453 | `self._show_capture_status()` | |
| 1454 | `capture_health = recording.health_snapshot()`(메모리) | |
| 1455-1457 | `track_health` 라벨 | |
| 1458-1460 | `storage_failed`면 indicator **1459** `저장 오류 · 녹음 지속을 확인할 수 없습니다`(M15) + `_alert` 1460 | |
| 1461-1464 | dropped frame alert | |
| **1465** | `chunks = [] if self.busy else self.library.chunks(recording.session_id)` | 실패하면 captured·미터·삭제 대기 건너뜀 |
| 1466-1476 | captured 계산(아래) | |
| 1477-1480 | 미터 `peak_percent(blocks[track])` | |
| 1481-1483 | `_pending_deletions`가 있으면 `_show_pending_deletions()` | |

captured 계산 전체(1465-1476):

```python
chunks = [] if self.busy else self.library.chunks(recording.session_id)
times = []
epochs = recording.epochs
for track, fmt in recording.formats.items():
    previous = sum(
        chunk.frame_count / chunk.format.sample_rate
        for chunk in chunks
        if chunk.track_id == track and chunk.epoch_id != epochs[track]
    )
    frames = capture_health["tracks"].get(track, {}).get("accepted_frames", 0)
    times.append(f"{track} {previous + frames / fmt.sample_rate:.2f}초")
self.captured.setText("수락된 오디오 (저장 확정과 별개): " + " · ".join(times))
```

- previous는 **현재 epoch가 아닌** 봉인 chunk의 frame/rate(float) 합이다(1472, M11의 `!=`). 현재 epoch는 메모리 `accepted_frames`(1474)다.
- 초기 문구 `수락된 오디오: 없음`과 접근성 이름은 `_build` 270-271이다. 녹음이 없어지면 마지막 값이 남는다(1452).
- `recording.epochs`는 `app/recording.py:154`(property), 새 epoch id는 `recording.py:264` uuid4다. capture 사실의 epoch 표현은 `desktop.py:88` `tuple(sorted(recorder.epochs.items()))`다.
- `ai_bridge.tick`(`ai_bridge.py:1354-`)은 창의 warning·indicator·captured·meters·deletion_status·track_health를 쓰지 않는다(`window\.(warning|indicator|captured|meters|deletion_status|_alert|track_health)` grep 0). 1388-1391에서 key가 바뀌고 창·bridge가 busy가 아니면 `panel.load(selected)`를 다시 부른다. `panel.setEnabled`는 ai_bridge에 없다(활성화는 main.py만 함).
- `_alert`는 1485-1487이다.

### 2.6 `pause_resume`(597-609)

```python
def pause_resume(self) -> None:
    if self.busy or not self.recorder.session_id:                      # 598
        return
    paused = self.library.get_session(self.recorder.session_id).state == SessionState.PAUSED  # 600: GUI 읽기, guard 없음
    def done(result): self._capture_request = None; self._show_capture_status(); self.refresh_sessions()  # 602-605
    self._capture_request = "STARTING" if paused else "PAUSING"        # 607
    self._show_capture_status()                                        # 608
    self.operation(self.power.resume if paused else self.recorder.pause, done)  # 609
```

- 600 실패는 operation 전이라 busy는 남지 않지만 slot 밖으로 나가고 일시정지·재개가 실행되지 않는다(r1 조사 `research/readmodel.md:45`).
- 대체 사실원으로 쓸 수 있는 메모리: `recorder.capture_progress().control_mode`(`desktop.py:81-103`). `_recording_live`도 STARTING·ACTIVE·PAUSED는 메모리로 판정한다(510-512). R9 실패 때의 정확한 기대는 사례 행 문서에서 확인한다.
- `pause_resume.done`의 `_show_capture_status()`(604)는 선택 변이 MC-3 위치다.

### 2.7 `_render_sessions`(723-766)

| 행 | 내용 |
| --- | --- |
| 724-727 | `current`, `recording`, `QSignalBlocker(self.sessions)`, `clear()` |
| 728-734 | `try: sessions = self.library.list_sessions()` / **`except (ValueError, OSError):`(730)** → `sessions = []` + recovery_status `미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요.`(732-734, U+2018/U+2019) |
| 735-745 | catalog 행, 같은 id면 `setCurrentItem`(744-745) |
| 746-758 | inventory의 DIRECTORY_ONLY 행 추가, 같은 id면 `setCurrentItem`(757-758) |
| 759 | `blocker.unblock()` |
| 760-765 | 선택이 바뀌었으면 `currentItemChanged.emit(currentItem, None)`(763), 아니면 `self._session_selected()`(765) |
| 766 | `self._update_controls()` |

- C-R9 대상은 730이다. `KeyError`는 `list_sessions`에서 나지 않으므로 C-R6 상수를 써도 동작 차이는 `sqlite3.Error` 추가뿐이다.
- 복구 done 직후처럼 catalog 행과 낡은 inventory의 DIRECTORY_ONLY 행이 같은 id면, 뒤에 추가된 DIRECTORY_ONLY 항목이 current가 된다(757-758). 그때 `_session_selected`는 DIRECTORY_ONLY 동기 분기로 간다(정적 추론, U6 흐름).

### 2.8 `capture_status`(`app/status.py:28-56`)와 C-16c

| 행 | 분기(이 순서) | 반환 |
| --- | --- | --- |
| 29-30 | `storage_failed` | `저장 오류 · 확정된 원본 보존 · 종료 확인 필요` |
| 31-32 | `ack_pending` | `종료 확인 대기 · 일부 원본 보존` |
| 33-34 | `failure` | `장치 오류 · 일부 원본 보존 · 상태 확인 필요` |
| 35-36 | `START_FAILED` | `시작 실패 · 기존 원본 보존 · 시작 조건을 확인하세요` |
| **37-38** | `PAUSED` | **`Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`** |
| 39-40 | `STOPPING` | `정지 중 · 종료 확인 대기` |
| 41-44 | `IDLE`·`ENDED` | 대기·원본 확정 문구 |
| 45-56 | ACTIVE·시작 중 | |

- C-16c 문구는 BASE에 이미 있다(38). 우선순위 storage_failed > ack_pending > failure > PAUSED도 이미 맞다.
- MC-1: 38의 ` · 중단 구간은 복원되지 않습니다` 삭제. MC-2: 37-38을 29 앞으로 올림.
- 창 쪽 표시 `_show_capture_status`(1409-1438): `_capture_request == "STARTING"`이면 STARTING으로 바꿈(1413-1424), `PAUSING`·`STOPPING`이면 STOPPING으로 바꿈(1425-1426), PAUSED + `power.resume_required` + 플래그 없음이면 `Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다`(1428-1435), `PAUSING`이면 `일시정지 요청 · ` 접두(1436-1437). C16W 행은 `power.resume_required`가 False여야 C-16c 문구가 보인다.

### 2.9 AI 패널: `ai_bridge.selection` → `content.load`와 초기화 선례

- `ai_bridge.selection`(`ai_bridge.py:468-474`): `_selected_ai_session`이 바뀌면 blocked·preparation 대상 초기화(469-471) → `privacy.select_session(session_id)`(472-473, `privacy.py:1026-1039`, 저장소 직접 읽기 없음) → `self.panel.load(session_id)`(474).
- `content.load`(`content.py:288-341`): 다른 세션이면 `view_generation += 1` 등(302-308) → **311 `self.session_id = session_id`(읽기 전)** → 312 `store.active_transcript` → 315 `store.list_revisions` → 319-331 `versions.clear()`·채우기(`_loading` True 동안) → 338 `show_transcript` → 339 `_refresh_candidates`(355 `store.selection_state`). 읽기 실패 시 `session_id`만 새 id이고 표·versions·요약은 이전 것이다.
- 초기화 선례 `_delete_result`(1085-1089):

```python
panel = self.ai_bridge.panel
if panel.session_id == session_id and self.selected_session() != session_id:
    panel.session_id = None
    panel.show_transcript(None)
    panel._show_summary(None)
```

  - `versions` 콤보는 비우지 않는다. GD-25 P-b는 versions도 비워야 한다. `panel.versions.clear()`가 내는 `currentIndexChanged(-1)`은 `_version_changed`(`content.py:674-676`)가 `index >= 0` 검사로 무시하므로 저장소 읽기를 만들지 않는다.
  - `show_transcript(None)`(`content.py:622-`)은 `_unsaved_edit=False`, 표 0행, `diarization_ranges.clear()`를 한다.
  - `_show_summary(None)`(`content.py:782-796`)은 key `(view_generation, None)`이 이미 렌더된 것과 같으면 아무것도 하지 않는다(784-786).
- 패널 비활성 지점: 789(inspection_error), 797(DIRECTORY_ONLY), 807(실패). 활성: 812(성공). ai_bridge는 패널 활성을 바꾸지 않는다.
- ai_bridge가 details를 쓰는 곳: `ai_bridge.py:647-655`(blocked action `deletion_history` → details 탭 전환 + 안내문 **`appendPlainText`**). C-R1d의 "명시 상세" 목록에는 없다(§4 영향 참고).

### 2.10 `_recording_live` / `_update_controls`(499-531, OBS1-FIX 공개판)

- `_recording_live`(499-517): `recorder.session_id` 없음 → False(507-509). 메모리 `capture_progress().control_mode`가 STARTING·ACTIVE·PAUSED → True(510-512). 그 밖(ENDED·STOPPING·IDLE 등)은 `library.get_session(session_id).state`를 GUI thread에서 읽음(514). `except (KeyError, ValueError, OSError, sqlite3.Error): return None`(515-516). RECORDING·PAUSED면 True(517).
- `_update_controls`(519-531): `live = _recording_live()`, `idle = live is False`. 녹음·장치 콤보·장치 새로고침은 `not busy and idle`(fail-closed), 일시정지·정지는 `not busy and not idle`(fail-open, 알 수 없음이면 열림). 재시도 버튼은 `_pending_unconfirmed`·선택 대기 항목(528-530). 확정 버튼은 `_finalize_allowed()`(531, 533-544: busy·`_inventory_loading`·inventory·live·inspection_error로만 판정, 저장소 읽기 없음).
- `operation()`(454-497): `busy=True`(459) → Task 생성 예외면 busy 복구 후 재전파(460-464) → success(467-474: `done` 뒤 alive guard 안에서 `_update_controls`·`_drain_power`) / failure(476-486: alive 아니면 return, warning 484) → 연결·시작 예외 복구(488-495) → **task 시작 뒤** `_update_controls()`(497).
- 호출처: 412, 473, 485, 497, 766, 784, 1214.

### 2.11 닫기(`closeEvent` 1489-1531)

- 1494-1496: `busy`면 warning `현재 작업의 확인을 기다린 뒤 닫아주세요.`로 거절. 선택 읽기는 busy를 세우지 않으므로 닫기를 막지 않는다.
- 1498 `_closing_requested = True` → 1499 history.close → 1500 policy.close → 1501-1504 inventory·pending 세대 올림·requested None → 1505 stop_playback → 1506-1508 central 비활성 → 1531 `operation(shutdown, closed)`.
- `refresh_sessions`(631-632)·`_start_inventory`(685)·`_start_pending`(1110)·`_power_event`(420)는 `_closing_requested`면 아무것도 하지 않는다.
- 창 소유 pool(`QThreadPool(self)`)은 창이 파괴될 때 소멸자가 실행 중 runnable을 기다린다(Qt 문서 근거, 미실행). 선택 읽기를 barrier로 잡은 채 창을 파괴하면 GUI thread가 그 자리에서 기다린다.

### 2.12 C-R1a GUI thread 읽기(G1~G8) → BASE 위치

| G | 위치 | 비고 |
| --- | --- | --- |
| G1 | `_recording_live` 514(`_update_controls` 520 경유) | OBS1-FIX guard 515 |
| G2 | slot 803 `ai_bridge.selection` → `content.py:312`·`:315`·`:355` → store `_live` → `library.get_session` | 간접 |
| G3 | `_render_sessions` 729 `list_sessions` | C-R9(730) |
| G4 | `pause_resume` 600 | C-R5 |
| G5 | 복구·확정 done 924·996(그리고 920·992 `refresh_sessions` → G3) | C-R5 |
| G6 | `_tick` 1465 `chunks` | C-R4·C-L |
| G7 | `_tick` 1447 `ai_bridge.tick()` | C-R4 |
| G8 | 생성자 170 `deletion_history_status()`, 206 `refresh_sessions()` → G3 | |

선택 slot이 **직접** 부르는 Library 읽기(C-R1이 0으로 만들 대상)는 801 `get_session`, 802 `chunks`, 823 `capture_health` 세 곳이다.

## 3. 계약 b.1 "현재 사실" 판정

| # | 계약 문장(요지) | BASE 근거 | 판정 |
| --- | --- | --- | --- |
| 1 | 494342a의 try(`:771-782`)는 `except (KeyError, ValueError, OSError)`로 slot 일부만 감싼다. `:794` `capture_health`는 try 뒤, raw `sqlite3.Error`는 안 잡힘. `_observe_pending` `:1066`은 잡음 | try 800-811, except 804, `capture_health` 823, `_observe_pending` except 1095 `(ValueError, OSError, sqlite3.Error)` | **MOVED**(+29). 내용 같음. try 안에 `ai_bridge.selection`(803)도 있다 |
| 2 | `inspection_error`(`:758-763`)·`DIRECTORY_ONLY`(`:765-770`)면 details를 동기로 그리고 패널을 끈 뒤 return | 787-793(return 793), 794-799 | **MOVED**. 실제 순서는 패널 비활성(789·797) → details(790·798)다. 의미는 같다. 계약 범위 `:758-763`은 return 행(fb `:764`)을 빼고 적었다 |
| 3 | `_tick`은 `ai_bridge.tick()`(`:1418`)을 장치 alert(`:1419-1421`)·녹음 블록(`:1422-1447`)·미터·삭제 대기보다 먼저 부른다. `:1418` 실패는 나머지 전부 건너뜀, `:1436` `chunks` 실패는 captured·미터·삭제 대기 건너뜀 | 1447, 1448-1450, 1451-1476, 1465, 미터 1477-1480, 삭제 대기 1481-1483 | **MOVED**(+29). `_request_history`(1441)·elapsed(1444-1446)는 `ai_bridge.tick` 앞이라 그 실패와 무관하다 |
| 4 | `_inventory_pool`은 QThreadPool, max 1(`:164-165`). shutdown이 `waitForDone()`(`:1491`) | 164-165, 1524 | 164-165 **MATCH**, waitForDone **MOVED**(1524, +33). `waitForDone`은 제어 pool worker의 `shutdown()` 안에서 돈다 |
| 5 | 건강 상세는 요청 때 `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다`(`:818`)를 쓰고 세대로 늦은 결과를 버림 | 847, 세대 검증 856-861(닫기 요청·세대·선택 id 세 조건) | **MOVED**(+29). 보충: 건강 상세는 `operation()`(882)으로 **제어 pool**에서 돈다 |
| 6 | `content.load`는 읽기 전 `self.session_id`를 바꿈(`content.py:311`). `ai_bridge.tick`은 load 전 `_last_snapshot` 대입(`ai_bridge.py:1388-1390`) | `content.py:311`(읽기 312·315), `ai_bridge.py:1388-1391`(대입 1390, load 1391) | **MATCH**(두 파일 fb6c500 이후 변경 없음) |
| 7 | captured: previous는 봉인 chunk frame/rate 합, busy면 `chunks = []`(`:1436`)라 0. 녹음 객체 없으면 갱신 안 함. epoch 표현 `desktop.py:88` | 1465, 1469-1473, 1451-1452, `desktop.py:88` | **MOVED**(+29). 보충: previous 합은 현재 epoch가 아닌 chunk만 센다(1472) |

## 4. 기존 시험 영향(선택 상세 비동기화)

분류: **S** = 선택 직후 동기 details에 직접 기댐 / **I** = details를 읽지만 명시 상세·동기 분기·적용 순서에 간접으로 기댐 / **P** = 패널·privacy·컨트롤만 봄(AP-1이면 동기 유지) / **N** = 무관.

| 파일:줄 | 패턴 | 분류 | 비동기화 뒤 |
| --- | --- | --- | --- |
| `tests/ui/test_track_health_ui.py:285-300`(GD-27) | 285 `setCurrentItem(s)` → 286 건강 상세 → 288 `"확인 중" in details` → 290 같은 id `_session_selected()` 뒤 건강 세대 불변 단언 → **292 `setCurrentItem(other)` 직후 293 `selected_text = details`** → 건강 해제·busy 대기 → 300 `details == selected_text` | **S** | 293은 C-R1b 대기 문구를 잡는다. busy 대기 루프 안에서 `other` 선택 결과가 적용되면 300이 실패한다. 적용 시점에 따라 결과가 달라진다(시간 의존). 292 뒤에 선택 읽기 적용 대기(최소)를 넣으면 기대 의미(늦은 건강 결과 무시)는 그대로다. 288은 두 대기 문구 모두 "확인 중"을 포함하므로 영향 없음. 290-291은 선택 읽기 세대를 건강 세대와 따로 두면 그대로 통과 |
| `tests/ui/test_recovery_ui.py:459-470`(U2), `:559-566`(U5), `:650-657`(MEDIA 2행) | 선택 → 복구·확정 → `settle`(busy·`_inventory_loading`만 기다림) → details | **I** | details는 done의 review 문구(927·999)다. 선택 직후 동기 details에는 기대지 않는다. 대신 C-R1d(복구 전 선택 결과가 늦게 와도 review를 덮지 않음, review 일치를 적용 시점에 판정)와 C-R1b(같은 선택 재렌더는 details 불변)에 기댄다. 둘 중 하나가 빠지면 일반 상세로 바뀔 수 있다(M22와 같은 꼴) |
| `tests/ui/test_recovery_ui.py:588-591`(U6) | DIRECTORY_ONLY 선택 직후 details | S(동기 분기) | DIRECTORY_ONLY 분기가 동기로 남으면 영향 없음. 597은 복구 review 문구(I) |
| `tests/ui/test_recovery_ui.py:736-740`(Windows 전용) | inspection_error 선택 직후 details | S(동기 분기) | inspection_error 분기가 동기로 남으면 영향 없음 |
| `tests/ui/test_recovery_ui.py:675-703`(GD-24) | 675 `select(a)` 직후 681 표 내용, 692 orphan 직후 694-699 패널 비활성·내용 유지, **700 `select(b)` 직후 701-703 `panel.isEnabled()`·`panel.session_id == "b"`·표** | **P** | AP-1이면 `ai_bridge.selection`과 성공 시 `panel.setEnabled(True)`를 slot에서 동기로 해야 통과한다. 활성화를 비동기 결과로 미루면 701이 실패한다. `edited=False`면 675~703 사이 processEvents가 없어 늦은 결과가 끼지 않는다 |
| `tests/ui/test_recovery_ui.py:513-514`(U3), `:567-568` | 선택 직후 `finalize_button` | P | `_update_controls`(784)가 inventory로 판정. 영향 없음 |
| `tests/ui/test_recovery_ui.py:432`(U1, G01BR-16(b)) | warning 기본값 | N | 선택 없음 |
| `tests/ui/test_blocked_reason_ui.py:782-799`(GD-24) | 782 `setCurrentRow(0)` → AI 작업·`_spin` → 795-797 `blocked_open` 활성·클릭 → 798-799 details 탭·`"삭제 journal" in details` | P + **I(타이밍)** | 패널 활성은 AP-1 동기라 그대로. 799는 `ai_bridge.py:653-654`의 `appendPlainText` 결과다. 선택 결과가 클릭 **뒤**에 적용되면 `setPlainText`가 안내문을 지운다. 787·791의 `_spin` 동안 결과가 적용될 가능성이 매우 높지만 순서 보장은 없다. 이 append는 C-R1d 명시 상세 목록 밖이다. 파일은 GS-P01b 소유가 아니다 |
| `tests/ui/test_blocked_reason_ui.py:106`, `:307` | `setCurrentRow(0)` 뒤 privacy·AI 서비스 | P | 영향 없음 |
| `tests/ui/test_pending_deletion_ui.py:132-138`(`select_session`), 사용 168·548·810·903 | 선택 뒤 삭제, 550 `privacy_panel._selected_session == SID` | P | privacy 선택은 AP-1 동기라 그대로. details 단언 없음. 삭제가 진행 중인 선택 읽기와 겹치면 worker가 `StateConflict`·`KeyError`로 실패 결과를 낸다. 선택이 사라진 뒤 도착하므로 버려져야 한다(§5-1) |
| `tests/ui/test_desktop_ui.py` 전체 | `settle`은 busy만 기다림. 선택 없음. 106 `_tick` 뒤 미터, 108·111 `pause_resume`, QT-S3 닫기·파괴 | N | 선택 읽기 task가 생기지 않는다. `_tick` 순서를 바꿔도 미터 값은 같다(ai_bridge.tick은 미터를 쓰지 않음). `pause_resume` 성공 경로는 guard와 무관 |
| `tests/ui/test_operation_busy_ui.py:308-317`(`select_current`, OB-08 524) | 선택 뒤 컨트롤·확정 버튼 | P | details 단언 없음. `ReadFailure`는 GUI thread 읽기만 세고 실패시킨다(149-157). worker 선택 읽기는 그대로 통과. RM 행은 `_update_controls`만 직접 부른다 |
| `tests/ui/test_consent_scope_ui.py:497-520`(`linked_selection`) 등 | 가짜 `SimpleNamespace` 창의 "selection → details" 순서 모델 | N | 실제 MainWindow가 아니다. AP-1 순서(동기 selection 먼저, details 나중)와 모순 없음 |
| `test_device_policy_ui.py:170`, `test_gpu_runtime_ui.py:192`, `test_live_ui.py:127`, `test_manual_model_ui.py:481`, `test_resource_policy_ui.py:94`, `test_secret_lifetime_ui.py:780` | `setCurrentRow(0)` 뒤 AI·privacy·삭제 | P | AP-1이면 영향 없음. details 단언 없음 |
| `tests/integration/test_desktop_independent.py:680`·`:839`, `tests/integration/test_resource_policy.py:108` | 선택 뒤 삭제·AI, warning 단언 | P | 선택 결과는 warning을 쓰지 않는다. 영향 없음 |
| `_tick` 호출 시험(`test_capture_start_ui.py:435`·`:455`, `test_live_ui.py:162-332`, `test_pending_deletion_ui.py:739-879`, `test_track_health_ui.py:228`, `test_desktop_ui.py:106`) | tick 뒤 indicator·warning·track_health·미터·live 작업 | N(정적) | ai_bridge.tick이 그 라벨들을 쓰지 않으므로 순서 변경은 관측값을 바꾸지 않는다. live 작업은 같은 tick 안에서 여전히 실행된다 |
| `captured.text()` | — | — | 기존 시험의 단언 0건(grep). C-L은 새 L 행만 덮는다 |

전체 tests/ui에서 `details.toPlainText()`를 읽는 곳은 `test_blocked_reason_ui.py:799`, `test_recovery_ui.py:462·564·565·589·597·653·739·740`, `test_track_health_ui.py:288·293·300`뿐이다. tests/integration·e2e에는 없다.

## 5. 구현 시 주의점

1. **세대 위치.** 선택 읽기 세대(새 카운터)는 `_session_selected` 맨 앞에서, None return(785-786)과 inspection_error·DIRECTORY_ONLY 분기(787-799)보다 **먼저** 올린다. 그래야 Q4S(동기 분기 뒤 늦은 B 적용 0, M8)와 삭제로 선택이 사라진 뒤의 늦은 실패 결과가 버려진다. `_health_query_generation`과는 따로 둔다(`test_track_health_ui.py:290-291`).
2. **"선택이 바뀐 경우" 판정.** 774의 `session_id != self._health_selected_session` 비교를 갱신 전에 값으로 잡아 쓰면 된다. 이 값이 참일 때만 C-R1b 대기 문구를 쓴다. 같은 선택 재렌더(765·920·992의 `refresh_sessions` 경유)는 details를 바꾸지 않는다.
3. **합치기·수명.** `_start_inventory`(684-721)·`_start_pending`(1109-1130) 형태를 따른다: task set, requested 값, `QueuedConnection`, complete에서 discard → 닫기·alive 검사 → 세대 일치 시 적용 → 다음 시작. `closeEvent` 1501-1504 옆에 선택 세대 올림과 requested None을 더한다(C-R1c). complete에는 `a11y.alive(self)` 검사를 넣는다(inventory complete에는 없음, QG-destroyed·M20).
4. **worker 함수.** 선택 읽기는 이름 있는 메서드로 둔다. Q9 barrier를 그 안에 넣고, C-R1 측정("바로 위 호출자 frame")이 그 메서드를 가리키게 하기 위해서다. `chunks`·`capture_health`는 안에서 `get_session`을 부르므로 spy가 보는 바로 위 frame은 Library 메서드다. `Task.run`은 모든 `Exception`을 failed로 보내므로(`tasks.py:70-84`) worker 안의 except 목록은 결과에 영향이 없다(M5 동치 근거).
5. **결과 적용.** 성공: 적용 시점의 `_review_details`로 813-819 판정을 하고, 아니면 820-825와 같은 문구를 쓴다(`건강 정보:` repr 유지). 실패: 808-810 안전 문구 **정확 일치** + 패널 처리(아래 7).
6. **명시 상세 우선(C-R1d).** 건강 상세(847)는 `_session_selected`를 거치지 않으므로 그 함수 안에서 선택 읽기 세대를 직접 무효화해야 한다(M21). 복구·확정 done은 920·992 `refresh_sessions()`가 같은 선택 재렌더로 세대를 올리므로 이전 읽기는 버려진다. 그 재렌더가 낸 읽기는 적용 시점에 review가 일치해 review 문구를 쓴다. 건강 상세는 제어 pool, 선택 읽기는 `_inventory_pool`이라 결과 도착 순서를 FIFO에 맡길 수 없다.
7. **AP-1·P-b.** slot에서 `ai_bridge.selection`을 C-R6 상수로 동기 guard하고, 성공하면 `panel.setEnabled(True)`를 동기로 한다(`test_recovery_ui.py:701`). guard 실패 분기(M4 위치): 선택이 바뀐 경우 비활성 + `panel.session_id = None` + `show_transcript(None)` + `_show_summary(None)` + `versions.clear()`(1085-1089 선례에 versions 추가). 같은 선택 재읽기 실패는 비활성 + 유지(GD-25). 같은 세대에서 동기 load가 실패했다면, 뒤의 비동기 성공 결과가 패널을 다시 활성하지 않게 상태를 기억해야 한다. 비동기 실패 결과에서도 패널 처리를 하면 Q1에서 M4가 가려질 수 있다. M4의 검출 행(R4 4행)이 살아 있는지 변이 실행으로 확인한다.
8. **R4 행의 details 기대.** BASE는 `ai_bridge.selection` 실패도 같은 try에서 안전 문구로 보냈다. AP-1에서 동기 load만 실패하고 비동기 읽기는 성공할 때 details가 정상 상세인지 안전 문구인지는 사례 행에서 확정해야 한다(M3·M10 검출 행에 R4가 없음).
9. **C-R6 상수 하나.** `(KeyError, ValueError, OSError, sqlite3.Error)`를 모듈 상수로 두고 R4 guard, R6 `ai_bridge.tick` 격리, R7 `_tick` chunks(1465), R8 `_render_sessions`(730), R9 `pause_resume`(600)이 같이 쓴다(M5 단일 span). `_recording_live` 515(OBS1-FIX)와 `_observe_pending` 1095는 M5 목록에 없다. 이 둘까지 상수로 바꾸면 M5가 OBS1-FIX 행(RM-02e·RM-03e 등)에도 걸리므로, 바꿀지는 따로 정한다.
10. **`_tick` 재배치(GD-26).** 1441 → 1442-1443 → 1444-1446 → 1448-1450 → 1451-1476(1465 guard) → 1477-1480 → 1481-1483 → 마지막에 1447 `ai_bridge.tick()`(guard). R6-XO(안전 집합 밖 예외)는 그대로 나가지만 표시 갱신은 이미 끝나 있다.
11. **C-L 캐시.** key `(recording.session_id, tuple(sorted(recording.epochs.items())))`. busy(1465)·읽기 실패면 같은 key의 캐시 previous를 쓰고, key가 다르면 previous 0(L13, M17), `recording is None`이면 `수락된 오디오: 없음`(L12, M18. BASE는 마지막 값이 남음). 현재 epoch 수락 frame(1474)은 매 tick 메모리 값이다. M11 위치는 1472 `!=`, 표기 `:.2f`(1475), 접두(1476)는 그대로 둔다.
12. **C-R5.** `pause_resume` 600 guard와 대체 동작(메모리 `capture_progress().control_mode` 사용 가능)은 R9 행 기대에 맞춘다. 복구·확정 done 924·996은 콜백 안에 둔 채 guard한다. worker로 옮기면 R10 행(콜백 읽기 주입)의 주입 지점 정의가 달라진다.
13. **보류 중 감사 금지(contract §2.1 6항).** 선택 읽기 barrier는 `_inventory_pool`(history 682·inventory 721·pending 1130과 공유)을 막는다. 보류 중 `audit()`은 끝나지 않는다.
14. **창 파괴.** `QThreadPool(self)` 소멸자는 실행 중 task를 기다린다(Qt 문서, 미실행). QG-destroyed는 barrier를 풀어 주는 경로가 있어야 GUI thread가 멈추지 않는다.
15. **OBS-8.** None 선택은 지금처럼 details·패널을 둔다(범위는 root 결정). 1번 세대 위치만 지키면 늦은 결과가 None 상태에 적용되지 않는다.
16. **소유 범위.** GD-27로 `test_track_health_ui.py` 최소 대기만 고칠 수 있다. `test_blocked_reason_ui.py:799`의 타이밍 의존은 소유 밖이므로 고치지 말고 보고한다.

## 6. 확인하지 않은 것

- 시험·변이·probe를 실행하지 않았다. §4의 통과·실패 판단은 정적 추론이다.
- Qt QThreadPool 같은 priority FIFO, 소멸자 대기, PySide 큐 연결의 전달 순서는 문서·코드 근거이며 실행으로 확인하지 않았다.
- `test_blocked_reason_ui.py:799`의 실제 실패 확률은 재지 않았다.
- R9·R10·R4의 정확한 기대 문구는 사례 행 문서(`research/rows.md`)의 몫이라 여기서 정하지 않았다.
