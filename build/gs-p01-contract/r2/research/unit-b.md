RESEARCH_UNIT_B: DONE

# GS-P01b 안전 읽기 r2 조사 — R2-O2·OBS-1·G01BR-12·G01BR-16(c)

- 기준: main `fb6c500`(src는 `cf1e561`과 같음). 행 번호는 **HEAD행→QT행**으로 적는다. QT는 PRIV-QTIMER-S3 공개 후보 `4d7b297`(`task/priv-qtimer-s3-publish`, parent `fb6c500`)이다. `build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py`는 `git show 4d7b297:src/recoryn/ui/main.py`와 CR 제거 뒤 diff 0이다 [확인].
- 방법: 정적 읽기만 했다. 시험·probe·변이 실행은 0이다. OBS-1 재현 기록(`build/gs-p01-obs1/probe-*.json`)은 다른 세션의 실행 결과를 JSON으로 읽기만 했다. 쓰기는 이 파일 하나다.
- 표기:
  - [확인] 이 조사에서 원문 행을 직접 읽었다.
  - [기록] 다른 세션의 실행 기록을 읽었다.
  - [추론] 코드 흐름이나 Qt 문서 지식에 근거했고 실행하지 않았다.
- 입력: `decisions-r1.json`(GD-13·15·17 채택, GD-21 3분할, GD-22 필수 29), `root-eval/eval.md`(F4·F7·F8, 구현 참고 6), r1 `contract-draft.md` §3.4~3.6, `cases-draft.md` §3.6~3.9·§7, `research/readmodel.md`.

## 0. 핵심 결론

1. `_inventory_pool`은 thread 1개짜리 직렬 pool이다. shutdown이 `waitForDone`으로 기다린다. 이미 history·inventory·pending 세 작업이 같은 우선순위로 쓴다(§1). 선택 상세 읽기를 여기에 넣고 inventory처럼 **"1개 진행 + 최신 1개"로 합치면**, 비동기 결과 C가 비동기 결과 B보다 먼저 적용되는 순서는 구조상 생기지 않는다. 그래서 F7은 제외 사유로 닫을 수 있다. 다만 **C가 동기 표시 경로**(inventory의 `inspection_error`·`DIRECTORY_ONLY`, 선택 None)인 경우는 FIFO 밖이다. 이 순서는 실제로 남으므로 Q4 F7 +2행은 이 경로로 만든다.
2. details를 쓰는 명시 상세는 네 곳이다. 건강 상세, 복구, 확정은 제어 pool에서 돌고, ai_bridge의 blocked_open 메모가 하나 더 있다. 선택 읽기 결과는 이들과 FIFO 관계가 없다. 경쟁 행은 E1 건강, E2 복구, E3 확정 3개를 권고한다(§2). 기존 `test_track_health_ui.py:292-300`은 선택 직후 details를 캡처한다. 비동기로 바꾸면 이 단언이 흔들리므로 기대를 조정해야 한다.
3. AI 패널 대기 표시에는 선택지 두 개가 있다(§3).
   - **AP-1(권고):** `ai_bridge.selection`은 slot에서 동기 guard로 유지하고, details만 비동기로 읽는다.
   - **AP-2:** 패널도 결과를 기다린다. 이 경우 선택 직후 AI 패널을 쓰는 기존 시험(`test_recovery_ui.py:675-703` 등)이 깨진다.

   또 **DIRECTORY_ONLY 선례(이전 편집 유지)와 r1 C-R2의 "이전 내용 초기화"가 충돌**한다. 계약에서 정해야 한다.
4. F4의 oracle은 "선택 slot이 직접 부르는 GUI thread `get_session`·`chunks`·`capture_health` 0"으로 좁힌다. 남는 GUI thread 읽기는 8곳이다. 측정은 호출 frame으로 한다(§4).
5. captured 캐시 key는 `(recording.session_id, tuple(sorted(recording.epochs.items())))`로 둔다. 같은 형태가 이미 `CaptureProgress.epochs`(`desktop.py:88`)에 있다.
   - 재개 중 busy로 epoch가 바뀌는 경우는 GD-15만으로 정의되지 않는다. L14 또는 GD-15 보강 결정이 필요하다.
   - 손 리터럴: L06 `mic 0.05초`, L11 `mic 0.06초`, L12 `수락된 오디오: 없음`, L13 `mic 0.01초`(§5).
6. QTIMER `4d7b297`은 main.py에서 +11/−4다. HEAD 475~1481행은 **+3**, 1488행 이후는 **+7** 이동한다. OBS-1 재현 기록은 base·fb6c500·QT 세 tree 모두에서 busy 고착을 보였다. QT tree trace는 `:1505 closeEvent > :460 operation > :492 _update_controls`다(§6).
7. 단위 b 분모는 필수 **139**다: RO2T1 94 + RO2T2 21 + L 13 + C16P 8 + C16W 3. 권고 행까지 넣으면 **144**다(§7).
8. 필수 변이 14개 가운데 다수는 새 구조에서도 의미가 있다. 다만 네 개는 다시 정의해야 한다(§8).
   - **M4:** AP 선택에 따라 위치가 바뀐다.
   - **M5:** worker 안의 sqlite3.Error 누락은 동치이므로 동기 guard 지점으로 한정한다.
   - **M9:** C-R3만 두면 동치다. 별도 operation 시작 guard와 `_update_controls` 자체 주입 행이 필요하다.
   - **M3:** 대기 문구와 구별되도록 안전 문구를 정확 일치로 단언해야 한다.

---

## 1. `_inventory_pool` — 구조, 대기, 순서, 간섭

### 1.1 사실

| 항목 | 사실 | 근거 |
| --- | --- | --- |
| 생성 | `self._inventory_pool = QThreadPool(self)`, `setMaxThreadCount(1)`. 창의 자식이며 직렬 1 thread | `main.py:164-165`(QT 같음) [확인] |
| 제어 pool과 구분 | `self.pool`, max 1, 주석 "control operations are serialized". `operation()`이 busy를 켠다 | `:141-142`, `:454-484→:454-487` [확인] |
| 사용자 ① 이력 감사 | `_start_history`. 주석 "Reuse the existing serial inventory executor, Task and actual ACK. This controller owns no second pool" | `:623-653→:626-656` [확인] |
| 사용자 ② 미확정 inventory | `_start_inventory` | `:655-692→:658-695` [확인] |
| 사용자 ③ 삭제 대기 관찰 | `_start_pending`. 주석 "Same reader pool as the unfinished inventory: closing waits for both" | `:1080-1101→:1083-1104` [확인] |
| 우선순위 | 세 곳 모두 `start(task)`이고 priority 인자가 없다. 모두 기본값이다 | `:653`, `:692`, `:1101` [확인] |
| 결과 전달 | 세 곳 모두 `Qt.ConnectionType.QueuedConnection` | `:649-652`, `:688-691`, `:1095-1099` [확인] |
| shutdown 대기 | 순서는 다음과 같다. 그 뒤 policy pool 대기(`:1492→:1499`)가 이어진다 | [확인] |
| ↳ 1 | closeEvent에서 `_closing_requested=True` | `:1469→:1472` |
| ↳ 2 | `operation(shutdown, closed)` | `:1498→:1505` |
| ↳ 3 | `recorder.close()` | `:1490→:1497` |
| ↳ 4 | `_inventory_pool.waitForDone()`, 주석 "worker ACK before Library can close" | `:1491→:1498` |
| 닫기 뒤 새 시작 거부 | 다음 네 곳이 모두 새 시작을 막는다 | [확인] |
| ↳ | `refresh_sessions` | `:602→:605` |
| ↳ | `_start_inventory` | `:656→:659` |
| ↳ | `_start_pending` | `:1081→:1084` |
| ↳ | history coordinator `close()` | `:1470`, `app/history.py:113-116` |
| 창 파괴 | pool이 창의 자식이다. QThreadPool 소멸자는 남은 runnable이 끝날 때까지 막는다 | [추론·Qt 문서 "This function will block until all runnables have been completed"] |
| 이력 감사 주기 | `_tick`마다 `_request_history()`를 부른다(`:1412→:1415`). coordinator는 5초 간격으로 제한한다(`REQUEST_INTERVAL_NS = 5_000_000_000`). receipt 수명은 30초(`LIFETIME_NS`)다 | `storage/deletion_history.py:34-35`, `app/history.py:54-74` [확인] |

### 1.2 기존 세대·합치기 방식

| 작업 | 세대 증가 | 합치기 | 완료 guard |
| --- | --- | --- | --- |
| inventory | `_inventory_generation += 1`: refresh(`:610`), 절전(`:426`), 닫기(`:1472→:1475`). `_inventory_requested`는 최신 하나만 남긴다 | 진행은 1개다(`_inventory_tasks`가 비어야 시작, `:656`). 완료 뒤 `_start_inventory()`를 다시 부른다(`:686`) | `_closing_requested`를 먼저 본다(`:666`). 세대가 같을 때만 적용한다(`:668`) |
| pending | `_pending_generation`: `_refresh_pending`(`:1075`), `_adopt_pending`(`:1107`), 닫기(`:1474`) | 진행 1개(`:1081`), 완료 뒤 `_start_pending()`(`:1093`) | `_closing_requested`(`:1090`), `_apply_pending`의 세대 검사(`:1112`) |
| history | coordinator `generation`(`history.py:70`) | inflight 1개 + pending 1개(`:66-69`). 완료 때 following을 시작한다(`:102-111`, main `:646-647`) | `is_current`(`:93-100`), main `:634`에서 `_closing_requested` |
| (참고) 건강 상세: 제어 pool | `_health_query_generation`: 선택 변경(`:745-748`), 요청(`:814`) | busy라 1개 | `_closing_requested`·세대·선택(`:826-831`) |

- 세 reader 작업 모두 `a11y.alive(self)` guard가 없다. QTIMER 후보는 `operation` callback에만 guard를 넣는다(`:469`·`:476-477` QT) [확인].
- `a11y.alive`는 `shiboken6.isValid`다(`ui/a11y.py:41-43`) [확인].

### 1.3 선택 상세 읽기를 같은 pool에 넣을 때의 순서

| 질문 | 답 | 등급 |
| --- | --- | --- |
| 같은 pool·같은 priority의 실행 순서 | 삽입 순서(FIFO)다. Qt 문서는 "priority로 run queue 순서를 조절"한다고만 적는다. 같은 priority 안의 순서는 Qt 구현(같은 priority page에 뒤로 추가)에 근거한다 | [추론] |
| 완료 적용 순서 | thread가 1개이므로 signal은 실행 순서대로 방출된다. `TaskSignals`는 GUI thread에서 생성된다(`tasks.py:63-66`). 그래서 queued 이벤트는 GUI 이벤트 큐에 방출 순으로 쌓인다. 따라서 **적용 순서 = 제출 순서**다 | [추론] |
| 합치기를 쓸 때 | inventory 방식(1개 진행 + `_requested` 최신 1개)을 쓰면 C 요청은 B 완료 처리 안에서 시작된다. FIFO 가정 없이도 결과 B → 결과 C 순서가 보장된다 | [추론·`:655-692` 구조] |
| ⇒ 결과C→결과B(둘 다 비동기) | 불가능하다. F7은 **제외 사유**로 닫을 수 있다. 근거 문구: "`_inventory_pool` max 1(`:164-165`) + 합치기 1개 진행". FIFO는 Q4a의 실행 순서 기록 단언으로 보강하면 된다(행 추가 없음) | — |
| FIFO 밖에 남는 "C 표시 → 늦은 B 결과" | (a) C가 동기 표시 경로인 경우: `inspection_error` `:758-764→:761-767`, `DIRECTORY_ONLY` `:765-770→:768-773`, 선택 None `:756-757`(None이면 details를 바꾸지 않음) | [확인] |
| ↳ (b) | 제어 pool의 명시 상세: 건강(`:853→:856`), 복구(`:903→:906`), 확정(`:980→:983`) | [확인] |
| ↳ (c) | ai_bridge blocked_open 메모(`ai_bridge.py:647-655`, G11b 소유) | [확인] |

→ F7 +2행은 (a)로 만든다(Q4S, §7). (b)는 §2의 E행이 맡는다. (c)는 잔여 위험으로 둔다.

### 1.4 지연 간섭 [추론]

| 방향 | 내용 | 완화 |
| --- | --- | --- |
| 선택 읽기가 기다림 | history 감사(cold는 O(H)), inventory(폴더 검사), pending 뒤에 줄을 선다. 최악은 진행 중 1개 + 종류별 대기 1개씩이다. HEAD의 동기 읽기도 Library mutex를 기다리므로, "GUI 멈춤"이 "대기 표시가 길어짐"으로 바뀌는 것이다 | 대기 표시(§3)로 사용자에게 알린다. 대기 시간 상한은 보장하지 않는다(미검증으로 기록) |
| 선택 읽기가 남을 늦춤 | `get_session`·`chunks`·`capture_health` 1회가 history·pending보다 앞에 끼어든다. 합치기가 없으면 선택이 몰릴 때(화살표 키 연타) Task가 쌓여 history receipt(30초)와 pending 갱신이 밀린다 | **합치기 필수**(대기 중 선택 읽기 ≤1) |
| 제어 동작 | 제어 pool과 분리되어 있으므로 선택 읽기를 보류해도 정지·일시정지가 즉시 dispatch된다 | Q9 권고 행으로 확인(§7) |

### 1.5 시험 함정

- barrier로 보류한 선택 읽기가 `_inventory_pool`에 있으면 두 곳이 막힌다.
  - ① 닫기의 shutdown이 `waitForDone`(`:1491→:1498`)에서 해제를 기다린다.
  - ② `deleteLater`+DeferredDelete로 창을 파괴하면 pool 소멸자가 GUI thread를 막는다 [추론].
  - 해제는 파괴 전에 하거나 다른 thread의 timer로 한다. QTIMER 시험의 파괴 기법은 후보 `tests/ui/test_desktop_ui.py`(`QT_S3_CASES`)에 있다 [확인].
- 기존 `settle` helper는 선택 읽기를 기다리지 않는다. `test_recovery_ui.py:42-53`은 `busy`·`_inventory_loading`만, `test_pending_deletion_ui.py:71-78`은 여기에 `_pending_loading`만 더해 본다. 새 행은 "선택 읽기 진행 0" 같은 대기 조건을 따로 둬야 한다 [확인].

---

## 2. 명시 상세 보기와의 경쟁

### 2.1 `details` 위젯 쓰기 지점

| 쓰는 곳 | 행(HEAD→QT) | lane | 비고 [확인] |
| --- | --- | --- | --- |
| 선택 slot `inspection_error` | `:761-763→:764-766` | GUI 동기 | `f"세션: {id}\n" + _REFUSALS[...]` |
| 선택 slot `DIRECTORY_ONLY` | `:769→:772` | GUI 동기 | 주석 "Preserve previous edit input, but make every AI/edit control inert"(`:766-767→:769-770`) |
| 선택 slot 실패 안전 문구 | `:779-781→:782-784` | GUI 동기 | `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.` |
| 선택 slot review 고정 | `:788→:791` | GUI 동기 | `_review_details[:2] == (id, state_version)`(`:784-787`) |
| 선택 slot 일반 상세 | `:791-796→:794-799` | GUI 동기 | `세션:`/`녹음 상태:`/`확정 청크:`/`원본 트랙:`/`건강 정보:` |
| 건강 상세 대기 | `:818→:821` | GUI | `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다` |
| 건강 상세 결과 | `:851→:854` | 제어 pool(`operation`) | guard `:826-831` |
| 복구 결과 | `:898→:901` | 제어 pool | done 순서는 아래 세 단계다 |
| ↳ 1 | `refresh_sessions()` | `:891` | |
| ↳ 2 | `_review_details` 설정(GUI `get_session`) | `:893-897`, `:895→:898` | |
| ↳ 3 | details 쓰기 | `:898` | |
| 확정 결과 | `:970→:973` | 제어 pool | 같은 순서(`:963-970`, GUI `get_session` `:967→:970`) |
| ai_bridge blocked_open | `ai_bridge.py:653-654` `appendPlainText` | GUI(패널 버튼 클릭) | G11b 소유다. 패널이 비활성이면 클릭되지 않는다 |

### 2.2 현재 의미와 비동기 뒤 새 위험

- **HEAD:** 선택 slot이 동기로 쓴다. 그래서 "선택 → 명시 요청" 순서에서는 명시 상세가 항상 나중에 써지고, 최종 표시는 명시 상세다.
  - 같은 선택의 재렌더(`_render_sessions` `:736→:739`)는 일반 상세로 다시 덮는다. review만 version이 같으면 유지한다.
  - 건강 상세 중 선택이 바뀌면 `_health_query_generation`이 올라(`:745-748`) 늦은 건강 결과를 버린다 [확인].
- **비동기 뒤:** 선택 요청보다 늦게 요청된 명시 상세가 먼저 적용되고, 그 뒤 도착한 선택 결과가 덮을 수 있다. 제어 pool과 reader pool은 서로 순서 관계가 없다.

### 2.3 경쟁 행 후보 — 권고 3행

| ID 후보 | 순서(barrier로 강제) | 기대(손 리터럴·관측) | HEAD 대응 | 죽이는 변이 |
| --- | --- | --- | --- | --- |
| `GSP01B-T2-E-HEALTH` | A 정착 → B 선택(선택 읽기 B 보류) → `show_track_health_details()` → 건강 done 적용 → 선택 읽기 B 해제·적용 | 최종 details가 아래 조건을 모두 만족한다 | 동기라 이 순서가 생기지 않는다. 최종 상태는 HEAD 기본 순서와 같다 | M21(명시 우선 제거) |
| ↳ | | ① fixture에 맞는 건강 결과 꼬리 문구를 포함한다: `현재 snapshot 상세 마지막 페이지`(`:850`) 또는 `다음 페이지 있음 · 미조회는 유실 0을 뜻하지 않습니다` | | |
| ↳ | | ② `녹음 상태:`·`확정 청크:`가 없다 | | |
| ↳ | | ③ AI 패널은 B다(§3의 AP에 따름) | | |
| ↳ | | ④ excepthook 0 | | |
| `GSP01B-T2-E-RECOVER` | B 선택(읽기 v0 보류) → `recover_selected()` → 복구 done(내부 `refresh_sessions`가 새 읽기 v1을 요청한 뒤 review 설정) → v0 해제 → v1 적용 | details는 복구 결과 문구다(U2 손 리터럴, 예 `다음 행동: 복구 검토 / 세션 확정 / 세션 삭제`, `test_recovery_ui.py:467`). v0 결과는 버리고 `녹음 상태:`가 없다 | 같음 | M22(세대를 선택 변경 때만 증가), M8 |
| `GSP01B-T2-E-FINALIZE` | 같은 순서를 확정으로 한다 | `세션을 확정했습니다` 포함, `다음 행동: 내보내기 / 전사 요청 / 세션 삭제` 포함(`test_recovery_ui.py:564-565` 문구) | 같음 | M22 |

- 선택 행(분모 밖): `E-HEALTH-SWITCH`. 건강 A 보류 → B 선택 → B 결과 → 건강 A 해제 순서다. 건강 결과를 버리고 details는 B의 정착 상세가 된다. 기존 `test_track_health_ui.py:251-300`을 조정하면 이 행과 같아진다.
- 구현 기제 후보(계약 결정용, 제품 결정 아님) [추론]:
  - (i) 선택 읽기 세대는 `_session_selected` 호출마다(같은 선택 재렌더 포함) 올린다. 그래야 E2·E3의 v0가 버려진다.
  - (ii) 명시 상세의 요청과 적용이 "details 소유 세대"를 올린다. 그보다 먼저 요청된 선택 결과는 details를 쓰지 않고, 패널 활성 같은 나머지만 적용한다.
  - (iii) review 일치 검사는 **적용 시점**의 `_review_details`로 한다(`:784-790` 의미 유지).

### 2.4 기존 시험 충돌 [확인]

- `tests/ui/test_track_health_ui.py:292-300`은 B를 선택한 직후 `selected_text`를 캡처하고, 해제 뒤 `while window.busy` 루프를 돈 다음 `details == selected_text`를 단언한다. 비동기에서는 캡처값이 대기 문구다. 루프 중 선택 결과가 도착하면 값이 바뀌어 실패하거나 시간 의존이 된다.
  - 조정안: 기대를 "건강 결과 문구 없음 + B 정착 상세"로 바꾼다.
  - 이 파일 수정이 GS-P01b 소유 범위인지 root 확인이 필요하다.
- 같은 파일 `:290-291`은 같은 ID로 `_session_selected()`를 불러도 `_health_query_generation`이 그대로임을 단언한다. 건강 세대와 선택 읽기 세대를 분리하면 유지된다.

---

## 3. 응답 전 표시(details·AI 패널)

### 3.1 기존 대기 문구 선례 [확인]

| 문구 | 위치 |
| --- | --- |
| `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다` | `main.py:818→:821` |
| `미확정 세션 확인 중` | `:613→:616` |
| `삭제 이력 확인 중` | `:233`, `:626→:629` |
| `AI 대기 · 녹음 조작과 독립적으로 실행합니다.` | `content.py:290`(세션이 바뀌면 `load`가 쓴다) |
| `동의 정보 확인 중`, `선택 갱신 중 — 전송 불가` | privacy(GS-P01a 범위) |

### 3.2 details 후보

| 후보 | 문구·조건 | 장단 |
| --- | --- | --- |
| **D1(권고)** | **선택이 바뀐 경우에만** `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다`를 쓴다. 금지 부분문자열은 `세션: <이전 id>`, `녹음 상태:`, `확정 청크:`, `건강 정보:`다 | 건강 선례와 형식이 같고 oracle이 단순하다 |
| D2 | `세션: {새 id}\n세션 상태 확인 중 · …` | `inspection_error` 형식(`:762`)과 같고 대상이 보인다. 대신 O-b 단언이 "새 id만 허용"으로 복잡해진다 |
| 같은 선택 재렌더 | details를 바꾸지 않는다(대기 문구 없음) | 깜빡임이 없고 review·건강 상세 표시가 결과 도착까지 남는다. 권고 |

결과 적용 기대는 다음과 같다.

- 성공: `:784-796` 의미 그대로다(review 일치 시 review, 아니면 일반 상세).
- 실패: C-R2 안전 문구와 **정확히 일치**해야 한다. 그래야 M3가 대기 문구와 구별된다(§8).

### 3.3 AI 패널 후보 — 결정 필요

| 후보 | 내용 | 회귀 영향 [확인] |
| --- | --- | --- |
| **AP-1(권고)** | `ai_bridge.selection(id)`는 지금처럼 slot에서 **동기 + 호출 지점 guard**(GD-13(a))로 부르고, 성공하면 패널을 활성한다. 비동기 읽기는 details만 맡는다. 비동기 실패가 오면 패널을 비활성한다(HEAD try의 `chunks` 실패 → 비활성 의미 유지) | 기존 AI 시험이 그대로다. `test_recovery_ui.py:700-703`은 `select(b)` 직후 `panel.isEnabled()`·`panel.session_id == "b"`·table을 단언하는데 이것도 통과한다. 남는 GUI 읽기는 content store를 거친 `library.get_session`이며 §4 G2로 명시한다 |
| AP-2 | 선택이 바뀌면 즉시 패널을 비활성하고, 성공 적용 때 `ai_bridge.selection` 호출과 활성을 한다 | 응답 전 AI 조작은 0이다. 대신 아래 시험이 대기 조건 없이는 실패하거나 시간 의존이 된다 |
| ↳ | | `test_recovery_ui.py:675-681`(`select(a)` 직후 `panel.table.item(0,1)`), `:700-703` |
| ↳ | | `test_blocked_reason_ui.py:782-799`(blocked_open 클릭은 패널 활성이 필요하다) |
| ↳ | | 선택 직후 AI·패널을 쓰는 `setCurrentRow(0)` 사용처: `test_live_ui.py:127`, `test_gpu_runtime_ui.py:192`, `test_manual_model_ui.py:481`, `test_resource_policy_ui.py:94`, `test_device_policy_ui.py:170`, `test_blocked_reason_ui.py:106`·`:307`·`:782`, `tests/integration/test_resource_policy.py:108` |

- **이전 내용 처리 — 선례끼리 충돌하므로 결정이 필요하다.**
  - (P-a) 비활성 + 이전 내용 유지: `DIRECTORY_ONLY` 선례(`:765-770`)이고, `test_recovery_ui.py:692-699`가 orphan 선택 중 A의 revision과 편집이 남는 것을 단언한다.
  - (P-b) 비활성 + 초기화: `_delete_result` 선례(`:1056-1060→:1059-1063`)이고 r1 C-R2/O-c가 이쪽이다.
  - 실패 경로에서는 `content.load`가 읽기 **전에** `self.session_id`를 새 id로 바꾼다(`content.py:311`). 표와 versions는 이전 것으로 남는다(`content.py:320` `versions.clear()`는 읽기 뒤에 있다). 이 불일치 때문에 **P-b를 권고**한다.
  - `show_transcript(None)`은 `_unsaved_edit=False`로 만든다(`content.py:623`). 그래서 이전 세션의 저장하지 않은 편집은 버려진다. HEAD도 다른 세션을 load하면 버리므로 회귀는 아니다.
  - `_delete_result` 패턴은 **`versions` 콤보를 비우지 않는다.** O-c 대상 위젯(table 행 0, 요약 없음, versions, job_status)을 계약에 명시해야 한다.
- 같은 선택 재읽기 실패: 패널은 비활성하고 내용은 유지하기를 권고한다. 같은 세션의 내용은 I3의 "이전 세션 내용"이 아니고, 편집을 보존할 수 있다. 결정 항목이다.
- 응답 전 AI 조작 차단 근거: 패널이 비활성이면 blocked_open·continue를 클릭할 수 없다. 그래서 §1.3 (c) 경쟁은 선택 변경 때 구조적으로 막힌다. AP-1에서는 동기 load가 성공했을 때만 활성되므로 같은 효과다.
- 범위 밖 잔여: `ai_bridge.tick`은 key가 바뀌면 `window.selected_session()` 기준으로 `panel.load`를 다시 부른다(`ai_bridge.py:1388-1391`). 실패·대기 중인 선택에도 load를 시도하며, OBS-3(`_last_snapshot` 선대입)과 같은 경계다. GS-P01b는 `_tick` 호출 지점 격리만 한다.

---

## 4. 남는 GUI thread 읽기(F4)와 C-R1 oracle

### 4.1 목록 [확인]

| # | 위치(HEAD→QT) | 읽기 | 이번 처리 | 근거 |
| --- | --- | --- | --- | --- |
| G1 | `_update_controls` `:489→:492`. 호출처 7곳: `:412`·`:460`·`:469→:470`·`:479→:482`·`:737→:740`·`:755→:758`·`:1185→:1188` | `get_session(recorder.session_id)` | C-R3: guard하고 실패하면 `capture_progress()`(메모리, `desktop.py:81-104`)로 대체 | C-A(GD-14) |
| G2 | `_session_selected` → `ai_bridge.selection`(`:774→:777`) → `content.load` `:312`·`:315` → store `_live` `store.py:371` | content store 읽기 + **간접** `library.get_session(selected)` | 호출 지점 guard + 패널 초기화(GD-13(a)). AP-1이면 slot에, AP-2면 결과 적용에 남는다 | eval F4 |
| G3 | `_render_sessions` `list_sessions()` `:700→:703` | O(S) catalog | **C-R9**: 동기 guard에 `sqlite3.Error`를 더한다. 실패 문구는 기존 리터럴 `미확정 세션을 확인하지 못했습니다. ‘새로고침’으로 다시 확인하세요.`(`:703-704→:706-707`, 작은따옴표는 U+2018/U+2019) | eval F8, GD-16, GD-17(O3 제외) |
| G4 | `pause_resume` `:571→:574` | `get_session(recorder)` | C-R5 guard(R9) | |
| G5 | 복구·확정 done `:895→:898`, `:967→:970` | `get_session(selected).state_version` | C-R5 guard(R10). 대안은 worker가 state_version을 돌려주는 것 | |
| G6 | `_tick` `chunks` `:1436→:1439` | `chunks(recording.session_id)` | C-R4 격리 + GD-15 캐시(§5). 같은 key에서는 다시 읽지 않는 최적화가 가능하다 [추론] | |
| G7 | `_tick` → `ai_bridge.tick()` `:1418→:1421` → `list_for_session`·`local_reader_active`·`panel.load`·`_live_tick`(R6b) | JobStore·content | 호출 지점 격리. 내부는 범위 밖(GD-18) | |
| G8 | 생성자 `deletion_history_status()` `:170` | mutex 아래 메모리 확인(`library.py:398-404`) | 범위 밖(1회) | |

- 범위 밖 GUI 읽기:
  - ai_bridge 사용자 클릭 경로: `_transcribe :757`, seek·playback(`:1278`, `:1312-1341`)
  - content.py의 `_version_changed`·`select_version`·`_refresh_candidates`(G-P12c)
- `invalidate_deletion_history()`(`:424`, `:607`)는 mutex 아래 메모리 무효화다(`library.py:406-408`). 읽기가 아니다 [확인].
- I8("새 열거 금지") 기준으로 보면 이번 변경에서 새로 생기는 GUI 열거는 0이어야 한다. G3 `list_sessions`는 기존 열거다.

### 4.2 C-R1 oracle 정밀화(F4)

- 문구 제안: "선택 slot(`_session_selected`)과 그 안에서 main.py가 직접 부르는 GUI thread `Library.get_session`·`chunks`·`capture_health` 호출은 0이다. 단 `_update_controls`의 `get_session(recorder.session_id)`(G1)과 content store를 거친 간접 `get_session`(G2)은 잔여로 명시한다."
- 측정 방법 [추론]:
  - Library 세 메서드를 spy로 감싼다.
  - 각 호출에 대해 다음을 기록한다: `QThread.currentThread() == app.thread()`, 호출자 frame의 파일이 `ui/main.py`인지, 호출자 함수 이름.
  - 기대는 `setCurrentItem` 동안 (GUI thread이고 호출자 파일이 main.py이고 호출자가 `_update_controls`가 아닌 호출) = 0이다. worker thread 호출은 요청당 1회씩(get·chunks·health)이다.
  - D=A에서 녹음 세션 자신을 선택하면 인자가 같다. 그래서 호출자 함수 이름으로 구별해야 한다.
- 이 oracle은 행을 늘리지 않는다. Q3(B 정상 복귀)·Q4a에 부가 단언으로 붙이기를 권고한다.

### 4.3 `_tick` 순서(eval 구현 참고 6)

- 현재 `ai_bridge.tick()`(`:1418→:1421`)이 장치 alert(`:1419-1421→:1422-1424`), 녹음 블록(`:1422-1447→:1425-1450`), 미터·삭제 대기보다 앞에 있다 [확인].
- 권고: `ai_bridge.tick()`을 `_show_pending_deletions()`(`:1452-1454→:1455-1457`) 뒤로 옮기고 안전 집합으로 격리한다. ai_bridge.tick은 녹음 블록의 결과를 쓰지 않는다. 쓰는 것은 `window.busy`와 `selected_session()`뿐이다(`ai_bridge.py:1354-1391`). 그래서 순서를 바꿔도 의미는 같다 [추론].
- 관측성: 안전 집합 안의 예외에서는 순서를 관측할 수 없다(격리되면 결과가 같다). 순서를 행으로 지키려면 R6에 **안전 집합 밖 예외**(예 RuntimeError) 1행을 두고 "녹음 표시가 갱신된 뒤 예외 1건"을 단언해야 한다.
  - 다른 선택은 ai_bridge.tick만 `Exception`으로 넓게 격리하는 것이다. "AI 실패가 녹음을 중단시키지 않는다" 불변식과 맞지만, 이 경우 순서 변이는 동치가 된다.
  - 계약에서 둘 중 하나를 고른다.

---

## 5. captured 캐시(GD-15)

### 5.1 key 값 출처 [확인]

| 값 | 출처 | 변경 시점 |
| --- | --- | --- |
| `recording.session_id` | `RecordingService.__init__`: `session_id or uuid.uuid4().hex`(`recording.py:75`). `DesktopRecorder.start`는 매번 새 `RecordingService`를 만든다(`desktop.py:130-135`). 이전 녹음은 먼저 `close()`한다(`:116-119`) | 새 녹음마다 다르다 |
| `recording.epochs` | property이고 `_gate` 아래 dict 복사(`recording.py:153-156`) | `_begin_epoch`가 track마다 새 uuid를 만든다(`:260-264`). start와 resume(`:258`) 때 바뀐다. stop 때는 그대로다 |
| 같은 형태의 기존 값 | `CaptureProgress.epochs = tuple(sorted(recorder.epochs.items()))`(`desktop.py:88`, `status.py:16`) | key로 쓰면 hashable이다 |
| `recorder.recording = None` | 확정 `:944`, 삭제 `:1021`, 재시도 `:1261`(모두 worker) | 다음 tick에서 녹음 객체가 사라진다 |
| start 중 epochs | `_epochs`의 초기값은 `{}`이다(`recording.py:89`). `recorder.recording`은 worker에서 `.start()` 전에 대입된다(`desktop.py:130`). 그래서 busy tick이 `epochs == {}`를 볼 수 있다. HEAD는 `chunks=[]`라서 `epochs[track]`을 평가하지 않는다 | 캐시 구현이 `epochs[track]`을 직접 인덱싱하면 KeyError가 날 위험이 있다 [추론] |

- 권고 key: `(recording.session_id, tuple(sorted(recording.epochs.items())))`. tick 안에서 epochs는 **한 번만** 읽는다(HEAD `:1438→:1441`도 한 번이다).

### 5.2 동작 규칙 후보

| 상황 | previous 출처 | 비고 |
| --- | --- | --- |
| key 같음, 읽기 가능(busy 아님, 성공) | 새로 읽은 봉인 합. 캐시를 갱신한다 | HEAD와 같다 |
| key 같음, busy 또는 읽기 실패 | 캐시 previous | GD-15 "감소 0", L06·L11 |
| session_id가 다름(새 녹음), 미확인 | **0** | 첫 epoch에서는 정확하다. 이전 녹음 캐시를 넘겨받지 않는다(L13) |
| session_id 같음, epochs 다름(busy 중 재개), 미확인 | **미정의 → 결정 필요** | 아래 두 후보 |
| ↳ (a) | 마지막 표시 합계를 하한으로 이어받는다 | 감소 0 |
| ↳ (b) | 문구를 동결한다 | |
| ↳ HEAD·키 고정만 적용 시 | `0.00초`로 감소한다 | L14 |
| `recorder.recording is None` | 캐시를 버리고 `수락된 오디오: 없음` | L12. HEAD는 마지막 값이 남는다(`:1422` 조건, else가 없음) |

- 최적화(선택) [추론]: 같은 key 안에서 previous는 변하지 않는다. 그래서 key마다 한 번만 성공적으로 읽으면 tick마다 GUI 읽기를 하지 않아도 된다(G6).
  - 근거: `recording.py:56-57`(pause는 봉인·등록 뒤 ACK, resume은 항상 새 epoch). 현재 epoch는 previous에서 빠진다(`:1443`).
  - 시험으로 확인하지 않았다.

### 5.3 L행 손 리터럴(48 kHz, 정수 산술 frames×100/rate, 소수 셋째 자리 5 경계 없음)

공통 접두는 `수락된 오디오 (저장 확정과 별개): `이다(`:1447→:1450`). L05 상태는 E1 봉인 1440, E2 수락 960, 비busy tick 1회 뒤 key (sid,E2) 캐시 0.03이다.

| 행 | 입력 | 기대 `captured.text()` 정확 일치 | HEAD 값 | 산술 |
| --- | --- | --- | --- | --- |
| L06 | L05 → `busy=True` → tick | `수락된 오디오 (저장 확정과 별개): mic 0.05초` | `… mic 0.02초` | (1440+960)×100/48000 = 5 |
| L11 | L05 → `chunks`가 X1 주입 실패 → 480 수락 → tick | `수락된 오디오 (저장 확정과 별개): mic 0.06초`. 같은 tick에서 미터·삭제 대기 갱신, excepthook 0 | `… mic 0.05초`(`:1436`에서 예외가 나 동결) | (1440+1440)×100/48000 = 6 |
| L12 | L05 → 현재 녹음 세션 삭제(`recording=None`) → tick | `수락된 오디오: 없음` | `… mic 0.05초` 잔류 | — |
| **L13(신규)** | L05 → stop → 같은 트랙 mic로 **새 녹음** 시작 → `chunks` X1 주입 → 480 수락 → tick | `수락된 오디오 (저장 확정과 별개): mic 0.01초`. sid를 뺀 key 변이는 `mic 0.04초` | `… mic 0.05초`(동결) | 480×100/48000 = 1 |
| L14(조건부) | L03(E1 1440 미봉인, key (sid,E1) 캐시 0) → pause 완료 → 비busy tick → `busy=True` → resume(E2) → tick → 480 수락 → tick | (a) 채택 시 `… mic 0.03초` → `… mic 0.04초` | `… mic 0.00초` → `… mic 0.01초` | 1440→3, 1920→4 |

- L01~L05·L07~L10은 r1 그대로다(`cases-draft.md` §3.8). L07(stop 뒤 0.05 유지)은 stop이 epoch를 바꾸지 않으므로 같은 key의 캐시가 맞는다.
- L13은 HEAD에서도 busy 경로라면 0.00 + frames가 되어 통과한다. 그래서 반드시 **읽기 실패 주입**으로 만들어야 HEAD(동결 0.05), 정답(0.01), 변이(0.04)가 셋 다 갈린다.
- L14의 busy 중 재개는 시험이 창의 `busy`를 직접 세우고 재개를 시험 thread에서 부르는 주입으로 만든다 [추론].

---

## 6. PRIV-QTIMER-S3 후보에 따른 행 이동

### 6.1 hunk [확인]

`git diff fb6c500 4d7b297 -- src/recoryn/ui/main.py` 결과(main.py만 +11/−4)는 다음과 같다.

- `@@ -466,12 +466,15 @@`
  - success 꼬리: `_update_controls`·`_drain_power`를 `if a11y.alive(self):`로 감싼다. +1
  - failure: bookkeeping 뒤에 `if not a11y.alive(self): return`을 넣는다. +2
- `@@ -1479,12 +1482,16 @@`
  - `closed()`: `timer.stop()`을 주석 2줄 + `if a11y.alive(self.timer):`로 감싼다. +3
  - `self.close()`를 `if a11y.alive(self):`로 감싼다. +1

### 6.2 이동량

| HEAD 행 범위 | QT 이동 |
| --- | --- |
| 1~468 | 0 |
| 469~474 | +1 |
| (QT 476~477 신규 guard) | — |
| 475~1481 | **+3** |
| 1482(`timer.stop`) | QT 1485~1488로 대체 |
| 1483~1486 | +6 |
| 1487(`self.close`) | QT 1493~1494로 대체 |
| 1488~1509 | **+7** |

QT 파일에서 grep으로 직접 확인한 행: 460, 469-470, 473, 481-482, 487, 489, 492, 571, 574, 603, 656, 695, 697, 703-704, 740, 746, 758, 764, 772, 775-778, 782, 791, 794, 797, 813, 821, 824, 854, 883-884, 896-901, 957-958, 968-973, 1030, 1063, 1104, 1188, 1414, 1421, 1439, 1450, 1463, 1472, 1484, 1487, 1493, 1498-1499, 1505 [확인].

### 6.3 GS-P01b가 다시 고정할 주요 행

| 대상 | HEAD | QT |
| --- | --- | --- |
| `operation` 시작 / `busy=True` / `_update_controls()`(OBS-1) | 454 / 459 / 460 | 454 / 459 / 460(불변) |
| success 꼬리 guard / `_update_controls` | — / 469 | 469 / 470 |
| failure / alive guard / 실패 표시(P01c 대상) / `_update_controls` | 472 / — / 478 / 479 | 473 / 476-477 / 481 / 482 |
| `_update_controls` 정의 / `get_session` | 486 / 489 | 489 / 492 |
| `pause_resume` `get_session` | 571 | 574 |
| `refresh_sessions` closing 검사 | 602 | 605 |
| `_render_sessions` / `list_sessions` / except | 694 / 700 / 701 | 697 / 703 / 704 |
| `_session_selected` / 건강 세대 / `_update_controls` / try / except / 안전 문구 / 일반 상세 / `capture_health` | 743 / 745-748 / 755 / 771 / 775 / 779-781 / 791-796 / 794 | 746 / 748-751 / 758 / 774 / 778 / 782-784 / 794-799 / 797 |
| 건강 상세 / 대기 문구 / done guard | 810 / 818 / 826-831 | 813 / 821 / 829-834 |
| 복구 done `get_session` / 확정 done `get_session` | 895 / 967 | 898 / 970 |
| `_delete_result` 패널 초기화 | 1056-1060 | 1059-1063 |
| `_observe_pending` except | 1066 | 1069 |
| `_tick` / `ai_bridge.tick` / 저장 오류 indicator / `chunks` / captured | 1411 / 1418 / 1430 / 1436 / 1447 | 1414 / 1421 / 1433 / 1439 / 1450 |
| closeEvent busy 거부 / `_closing_requested=True` / `closed` / `waitForDone` / `operation(shutdown)` | 1465-1467 / 1469 / 1481 / 1491 / 1498 | 1468-1470 / 1472 / 1484 / 1498 / 1505 |

### 6.4 OBS-1 재현 기록 [기록]

`build/gs-p01-obs1/probe-{base,fb,qt}-{stop,close}.json`과 `probe-{fb,qt}-real-{rec,idle}.json`의 결과다. 이 조사는 실행하지 않았다.

| tree | 경로 | 결과 |
| --- | --- | --- |
| base·fb6c500·QT | Q6-STOP(1회 주입) | `hook_after_stop`에 `ValidationError('DELETION_HISTORY_UNAVAILABLE') @ stop_recording > :460 operation > _update_controls`가 있다(QT trace는 `:601 > :460 > :492`) |
| ↳ | ↳ 1.5초 뒤 | `busy=true, tasks=0, stop_enabled=true` |
| ↳ | ↳ 재클릭·Ctrl+. | 무반응 |
| ↳ | ↳ 닫기 | `현재 작업의 확인을 기다린 뒤 닫아주세요.`로 거부 |
| base·fb6c500·QT | Q6-CLOSE | closeEvent가 예외를 낸다(QT `:1505 > :460 > :492`) |
| ↳ | ↳ 결과 | `busy=true, closing_requested=true, central_enabled=false`. 정지·닫기 모두 불가 |
| fb·QT | REAL-REC·REAL-IDLE(실제 손상 이력) | 같은 고착이 일어난다. 손상을 치운 뒤(`after_heal`)에도 busy는 true로 남는다 |

- 결론: OBS-1은 재현됐다. QTIMER 후보는 고착을 바꾸지 않는다. Q6·Q5 기대는 이 기록을 수정 전 기준선으로 쓴다.
- 기록 JSON의 `warning` 문자열은 인코딩이 깨져 있어 확인하지 않았다. 문구는 원문 `:1466` 리터럴로 대신한다.

### 6.5 순서 의존

- GS-P01b는 QT 공개 tree에서 작성한다.
- OBS-1 수정 위치(`operation` 시작 `:457-461`)는 QT hunk 밖이라 텍스트가 충돌하지 않는다.
- `failure`의 `:481`(QT) 실패 표시는 GS-P01c(R2-O1) 대상이다. GS-P01b는 건드리지 않는다.
- `closed()`도 QTIMER가 바꾼 곳이므로 GS-P01b는 건드리지 않는다.

---

## 7. 단위 b 행 수 산식

### 7.1 산식

| 가족 | r1 | r2 제안 | 산식·변경 이유 |
| --- | ---: | ---: | --- |
| RO2T1 | 94 | **94** | 15+5+15+6+4+6+8+18+3+8+6. R8 3행(X1·X6·X7 × N)은 새 **C-R9** 조항으로 추적한다(F8). 비동기에서도 R2·R3·R5는 "worker 안에서 실패한 메서드"로 구별되는 입력 분할이므로 유지한다 |
| RO2T2 | 16 | **21** | Q1 3 + Q2 3 + Q3 2 + Q4 2 + **Q4S 2**(F7) + Q5 2 + Q6 2 + Q7 2 + **E 3**(GD-17(4)) |
| L | 12 | **13** | L01~L12 + **L13**(새 녹음에서 이전 캐시를 넘겨받지 않음) |
| C16P | 8 | 8 | PAUSED × (storage_failed, ack_pending, failure) ∈ {F,T}³ |
| C16W | 3 | 3 | 일시정지 완료 직후 / 다음 tick 뒤 / 재개 뒤 |
| **필수 합** | 133 | **139** | |
| 권고 추가 | — | +5 → **144** | 아래 표 |

| 권고 행 | 수 | 이유 |
| --- | ---: | --- |
| `G-CLOSING`, `G-DESTROYED` | 2 | GD-17(3) guard의 oracle이다. 없으면 M20이 죽지 않는다. 기대: 결과 적용 0, excepthook 0, stderr에 "Internal C++ object already deleted" 0 |
| `Q1S-N` | 1 | 같은 선택 재렌더 실패를 본다(A 정상 → 손상 → 새로고침, 선택 불변). details는 안전 문구 정확 일치이고 `녹음 상태:`가 없다. 같은 선택 경로의 M3를 죽인다 |
| `Q9-A` | 1 | 선택 읽기 보류 중(D=A)에 정지를 클릭한다. 정지가 dispatch·완료되고 busy False다. 제어 pool을 쓰지 않음을 확인한다(M23) |
| `L14` | 1 | GD-15 보강 결정이 (a)이면 넣는다(§5.2) |

선택(분모 밖): R10에 X7 +2(readmodel R10은 X7을 포함했다), R6에 안전 집합 밖 예외 +1(§4.3 순서 관측), `E-HEALTH-SWITCH`.

### 7.2 Q4·Q4S 기대

| 행 | 순서 | 기대 |
| --- | --- | --- |
| Q4-LATEOK / Q4-LATEFAIL | A → B(보류) → C(비동기) → B 해제 → **C 결과 전**에 관측 → C 결과 | B 결과 적용 직후에도 details는 C의 대기 문구이고, B 내용·B 실패 문구가 없다. 최종은 C다. 실행 순서 기록 = 제출 순서(FIFO 근거) |
| Q4S-LATEOK / Q4S-LATEFAIL(F7) | A → B(보류) → C(`DIRECTORY_ONLY` 동기 표시) → B 해제·적용 | details는 C의 `DIRECTORY_ONLY` 문구 그대로이고, 패널은 비활성 그대로다. B 결과 적용 0 |

`inspection_error`는 같은 동기 분기다. 그래서 대표 하나(`DIRECTORY_ONLY`)로 두고 나머지는 제외 사유로 적는다.

### 7.3 Q6 주입 위치(M9 보존)

- Q6은 `library.get_session`이 아니라 **`window._update_controls` 자체를 1회 raise**로 주입한다. 그래야 C-R3 fallback이 있어도 operation 시작 guard를 독립적으로 시험한다.
- library 주입 쪽(M1용)은 R1c-OPSTART가 맡는다.
- 기대 후보: 실패한 화면 갱신은 operation을 막지 않는다(I4). 첫 정지·닫기 요청이 그대로 dispatch·완료되고 busy는 False다.

### 7.4 유일 ID 형식

- 접두는 `GSP01B-`이다. 3분할 뒤 P01a·P01c와 충돌하지 않도록 단위 문자를 넣는다. r1의 `GSP01-RO2-T1-*`는 `GSP01B-T1-*`에 대응한다.
- **행 번호를 ID에 넣지 않는다.** QTIMER처럼 앞 단위가 공개되면 행이 이동하기 때문이다. 대신 기호 이름을 쓴다.

| 가족 | 형식 | 예 |
| --- | --- | --- |
| RO2T1 | `GSP01B-T1-R{1..10}-X{1..7}-{N\|A\|P\|E}` | `GSP01B-T1-R7-X4-P` |
| R1 다른 호출처 | `GSP01B-T1-R1C-{OPSTART\|OPDONE\|OPFAIL\|RENDER\|PENDSEL}-X1-A` | `GSP01B-T1-R1C-RENDER-X1-A` |
| R10 | `GSP01B-T1-R10-{RECOVER\|FINALIZE}-X{1\|2\|3}` | |
| RO2T2 | `GSP01B-T2-Q{1..7}-{변형}`, `GSP01B-T2-Q4S-{LATEOK\|LATEFAIL}`, `GSP01B-T2-E-{HEALTH\|RECOVER\|FINALIZE}`, 권고 `GSP01B-T2-G-{CLOSING\|DESTROYED}`·`GSP01B-T2-Q1S-N`·`GSP01B-T2-Q9-A` | `GSP01B-T2-Q6-CLOSE` |
| L | `GSP01B-L{01..14}` | `GSP01B-L13` |
| C16 | `GSP01B-C16P-S{0\|1}A{0\|1}F{0\|1}`, `GSP01B-C16W-{PAUSED\|TICK\|RESUMED}` | `GSP01B-C16P-S0A0F0` |

- 유일성은 r1처럼 열거 스크립트(`work/calc/case_ids.py` 방식)로 생성하고 중복 0을 확인하기를 권고한다.

### 7.5 제외 사유

| 대상 | 사유 |
| --- | --- |
| 비동기 결과 C → 비동기 결과 B | `_inventory_pool` max 1(`:164-165`) + 1개 진행 합치기다. 같은 pool·같은 priority FIFO와 queued 전달 순서도 받친다(§1.3). Q4a의 실행 순서 단언으로 근거를 남긴다 |
| `inspection_error` × Q4S | `DIRECTORY_ONLY`와 같은 동기 분기(`:758-770`)다 |
| X8 `Library is closed` | 닫기 뒤에만 생긴다. 권고 G행과 QTIMER 경계가 맡는다 |
| R6b `_live_tick` | GD-18 |
| R3·R4·R5 × D≠N | 녹음 상태와 독립이다(r1 사유 유지) |
| STARTING | busy라 R7을 건너뛴다. R1은 Q6이 덮는다 |
| ai_bridge blocked_open 메모 경쟁 | G11b 소유 writer다. 선택 변경 때는 패널 비활성으로 구조상 막힌다. 같은 선택 재렌더에서는 잔여 위험으로 기록한다 |
| G01BR-16(b) | `test_recovery_ui.py:432`에 대응한다(GD-20). 절전 복귀 문구는 제외한다 |
| 소수 셋째 자리가 정확히 5인 값 | float 표현에 따라 갈린다(r1 사유) |

---

## 8. 필수 변이 14 — 새 구조에서의 의미

| ID | 변이(r1) | 새 구조에서 의미 | 죽일 행 | 조치 |
| --- | --- | --- | --- | --- |
| MC-1 | PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다" 제거 | 있음(`status.py:38`은 바뀌지 않음) | C16P-S0A0F0, C16W-PAUSED·TICK | 유지 |
| MC-2 | PAUSED 분기 우선순위 이동 | 있음 | C16P 중 PAUSED+플래그 행(S1·A1·F1 계열) | 유지 |
| M1 | `_update_controls` guard 제거 | 있음(C-R3는 동기로 남음) | T1-R1-*, R1C-*. Q6은 `_update_controls` 자체 주입이므로 M1 검출에 쓰지 않는다 | 유지 |
| M2 | 조회 실패 시 정지까지 비활성 | 있음 | T1-R1-*-A·P, Q5 | 유지 |
| M3 | 실패 분기 details 갱신 생략 | 있음. 단 선택 변경 실패에서는 대기 문구가 남는다. **안전 문구 정확 일치 단언**이 필요하다 | T1-R2·R3·R5, Q1, 권고 Q1S(같은 선택에서는 이전 `녹음 상태:`가 남는다) | 위치를 "비동기 실패 적용"으로 다시 정의한다 |
| M4 | 실패 분기 AI 패널 초기화 생략 | AP에 따라 다르다. AP-1이면 동기 `content.load` 실패 분기의 초기화(T1-R4, Q1). AP-2면 응답 전 초기화가 이미 있으므로 실패 분기 변이는 **동치**다. 위치를 "선택 변경 직후 초기화"로 옮겨야 한다 | AP-1: R4·Q1. AP-2: 응답 전 관측(Q1 즉시) | 위치를 다시 정의한다 |
| M5 | except에서 `sqlite3.Error` 누락 | worker 읽기 안에서는 **동치**다. `Task.run`이 모든 Exception을 잡아 failed로 보내고(`tasks.py:70-84`), failed 경로도 안전 상태가 되기 때문이다. 동기 guard에서는 의미가 있다 | T1-R1-X7, R7-X7, **R8-X7(C-R9)**, R9-X7 | 범위를 "동기 guard 지점"으로 한정한다 |
| M6 | `_tick`의 `ai_bridge.tick()` 격리 제거 | 있음(excepthook으로 검출) | T1-R6-*. 순서를 바꾸면 O-f는 통과하고 excepthook이 죽인다 | 유지. 순서 변이 M6b는 §4.3 선택에 따라 동치일 수 있다 |
| M7 | `chunks` 실패 때 tick 나머지 return | 있음 | T1-R7-*(미터·삭제 대기), L11 | 유지 |
| M8 | 비동기 결과의 세대 비교 제거 | 있음 | Q4(중간 관측), **Q4S**(최종 상태로 검출), E-RECOVER·E-FINALIZE | 유지. Q4S로 강해진다 |
| M9 | operation 시작 예외 때 busy 복구 누락 | **조건부**다. C-R3만 있으면 동치다. 계약이 operation 시작 guard를 별도 조항으로 두고 Q6이 `_update_controls` 자체를 주입할 때만 의미가 있다 | Q6-STOP·CLOSE | 조항과 주입 위치를 계약에 명시한다(§7.3). OBS-1 재현 기록이 근거다(§6.4) |
| M10 | 실패를 빈 chunks·정상 상세로 대체 | 있음(worker가 ok DTO를 돌려주는 변이) | T1-R2·R3·R5, O-b, O-g | 유지 |
| M11 | captured epoch 비교 반전 | 있음 | L05(0.02 대 0.05), L06, L11 | 유지 |
| M15 | `:1430→:1433` 문구 교체 또는 순서 교환 | 있음(코드 불변) | L08, L09 | 유지 |

새 구조에서 추가하기를 권고하는 변이(필수 후보):

| ID | 변이 | 죽일 행 |
| --- | --- | --- |
| M17 | captured 캐시 key에서 session_id 제거 | L13(0.04) |
| M18 | `recording is None`일 때 초기화·캐시 폐기 생략 | L12 |
| M19 | busy·실패 때 previous=0(HEAD 동작) | L06(0.02), L11 |
| M20 | 선택 결과 적용의 `_closing_requested`·alive guard 제거 | G-CLOSING, G-DESTROYED |
| M21 | 선택 결과가 명시 상세 뒤에도 details를 씀 | E-HEALTH |
| M22 | 선택 읽기 세대를 선택 변경 때만 증가 | E-RECOVER, E-FINALIZE |
| M23 | 선택 읽기를 제어 pool(`self.pool`)에 제출 | Q9 |
| M24 | 선택 변경 직후 대기 문구 생략(이전 상세 유지) | Q1·Q4의 즉시 관측(`세션: <이전 id>`) |

- 선택 후보: M6b(`ai_bridge.tick` 순서 되돌림)는 §4.3 순서 행이 있을 때만 의미가 있다. L14 채택 시 epoch를 뺀 key 변이를 더한다.

---

## 9. 확인 범위와 한계

- **직접 확인(HEAD):**
  - `main.py`: 130-1509 전체(생략 없음)
  - `ai_bridge.py`: 425-540, 636-665, 1350-1400
  - `content.py`: 280-330, 622-647
  - `content/store.py`: 360-383
  - `app/desktop.py`: 40-145
  - `app/recording.py`: 56-100, 153-200, 258-275
  - `app/status.py`: 1-58
  - `app/history.py`: 1-122
  - `ui/tasks.py` 전체, `ui/a11y.py`: 41-43
  - `storage/library.py`: 398-408, 1418-1427
  - `storage/deletion_history.py`: 34-36
- **QT 후보:** diff 전체, QT main.py 주요 행 grep(§6.2). 후보 시험 diff는 QT_S3 부분만 봤다.
- **시험:**
  - `test_track_health_ui.py`: 214-305
  - `test_recovery_ui.py`: 42-56, 116-122, 440-470, 540-600, 630-745
  - `test_blocked_reason_ui.py`: 780-805
  - `test_pending_deletion_ui.py`: 71-78, 테스트 이름 위치
  - 선택 직후 사용처 grep
- **기록:** `build/gs-p01-obs1/probe-*.json` 10개의 단계별 상태.
- **추론(미실행):**
  - QThreadPool의 같은 priority FIFO와 소멸자 대기
  - queued 전달 순서
  - `_tick` 순서 변경의 의미 동치
  - 같은 key 안 previous 불변
  - busy 중 epochs `{}` 관측
  - 지연 간섭의 크기
  - AP-2에서 기존 시험이 실패하는지(실행하지 않음)
- **확인하지 않음:**
  - `test_consent_scope_ui.py`의 9개 선택 사용처(대부분 `linked_selection` 가짜 연결로 보이나 미확인)
  - privacy 패널이 `ai_bridge.selection`을 늦게 받을 때 GS-P01a와의 상호작용
  - 기록 JSON의 깨진 warning 문자열
