CODE-FACTS — 항목 8 / 열림 판정: G16R-01a OPEN, 01b OPEN, 02 OPEN, 03 OPEN, 04 OPEN

기준: main `e76cf56`. 모든 코드 인용은 `git show e76cf56:<path>`의 줄 번호다(작업 트리는 읽지 않았다). 단, 항목 7의 RV-02 정의만은 버전 관리 밖인 `build/gs-p01-contract/r4/contract.md`(작업 트리)에서 읽었고, 그 사실을 따로 표시한다.
작성: rcy-claude-pb의 하위 에이전트. 읽기 전용 조사다. 시험 실행·제품 import·Python 실행은 0건이다. 아래 동작 서술은 코드 읽기와 공개 리뷰의 실측(반례 A–D)에 근거하며, 이번 조사에서 새로 실행한 증거는 없다.

## 0. 전제 사실: 검토 이후 store 코드가 바뀌지 않았다

- `src/recoryn/app/device_policy.py`(665줄)의 e76cf56 SHA-256은 `5d0921c9b50b…`다(LF·CRLF 같음). G16 독립 검토가 대상으로 삼은 tree의 같은 파일 hash `5d0921c9b50b`(`docs/reviews/g16-device-policy-review.md:9`)와 같다.
- 정책 파일의 커밋 이력(`git log e76cf56 -- …`):
  - `47530a2`(G-P16 본 구현) 뒤에 바뀐 것은 시험과 문서뿐이다.
    - `tests/ui/test_device_policy_ui.py`: 3566862 G-P13, 5dda553, fb6c500 TEST-G16S-AUDIT-01
    - g16 사례 문서 1줄: fb6c500
  - store와 정책 UI 코드는 47530a2 이후 그대로다.
- G16R-01~04는 리뷰 `docs/reviews/g16-device-policy-review.md:40-45`에 S3 OPEN으로 있다. 배정 `docs/collaboration/assignments.md:541`(G16b PLANNED)의 쓰기 범위는 `app/device_policy.py, ui/main.py, G16 시험, g16 문서`다.
- g16 사례 문서(`docs/testing/g16-device-policy-cases.md`) e76cf56판에는 `G16R` 문자열이 없다(`git grep G16R e76cf56`에서 hit는 assignments.md·리뷰뿐).

## 1. G16R-01a 시작 읽기 — OPEN

**복원 경로(유일).**
- `main.py:182`가 `PolicyController(policy_store, self._policy_submit, self._show_policy)`를 만든다. `main.py:210`의 `self.policy.start()`가 생성자 끝에서 1회 호출된다.
- `start()`(`device_policy.py:552-565`)가 worker에 `work`를 넣는다.
  ```
  558	        def work() -> PolicyReadResult:
  559	            result = store.load()
  560	            chain.adopt(result.revision)  # in FIFO order, before any queued save runs
  561	            return result
  ```
- `store.load()`의 src 호출 지점은 `device_policy.py:559` 하나뿐이다(`git grep "store\.load\|policy\.start"` → 559, main.py:210).
- `_tick`(`main.py:1440-1483`)에는 정책 호출이 없다. main.py에서 `self.policy.` 사용은 182·210·1373·1379·1389·1393·1500뿐이다(select·reset·close).
- 따라서 실행 중 다시 읽는 경로는 없다. 시작 읽기가 실패하면 그 실행 내내 고착된다.

**재시도.**
- 협력 잠금 획득만 상한 재시도한다(`_acquire`, `device_policy.py:414-435`). 상한은 `lock_timeout` 기본 `LOCK_TIMEOUT = 2.0`(`:40`), 간격은 `self._sleep(0.01)`(`:435`), 시계는 주입 가능한 monotonic(`:254-255`, `:421`)이다.
- `try_lock`은 FileNotFoundError·NotADirectoryError를 제외한 OSError를 "busy"(None)로 돌려준다(`:228-232`). 그래서 잠금 파일의 공유 거부도 재시도 대상이다.
- 읽기(load)는 잠금 파일이 없으면 잠금 없이 읽는다(`:425-428`). 상한을 넘으면 `_Unavailable("LOCK_TIMEOUT")`이다(`:431-434`).
- **설정 파일 자체의 열기·읽기**(`PolicyIo.read` `:181-188` → `open_file`)에는 재시도가 없다. 공유 거부(PermissionError)는 곧바로 `load`의 `except OSError`로 간다.
  ```
  302	            except OSError:
  303	                return PolicyReadResult(UNAVAILABLE, DEFAULT_POLICY, None, "IO_ERROR")
  ```

**상한 뒤 상태.**
- store 결과는 `PolicyReadResult(UNAVAILABLE, "CPU_ONLY", revision=None, reason)`이다(`:298-303`). reason은 LOCK_TIMEOUT·IO_ERROR·PATH_*·LOCATION_UNAVAILABLE 중 하나다.
- controller `_loaded`(`:625-637`)는 다음을 한다.
  - `read_state = UNAVAILABLE`, `file_policy = None`
  - generation이 같으면 `current = CPU_ONLY`
  - `state = UNAVAILABLE`, `_emit(announce=True)`(DEFAULT만 비알림)
- worker 응답이 없으면(Task 실패) `_policy_submit`의 `failed`가 `done(None)`을 보낸다(`main.py:1340-1342`). `_loaded`는 이를 UNAVAILABLE/IO_ERROR로 바꾼다(`device_policy.py:628-629`). 이때 `chain.adopt`는 실행되지 않아 chain.revision은 초깃값 None 그대로다(`:494`).
- 표시는 `"현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함. 로컬 Ollama 요약은 …"`이다(`:479`, `:483-485`). 알림은 ASSERTIVE다(`main.py:1362-1365`).
- 재설정 버튼은 비활성이다(`reset_allowed = state == INVALID`, `device_policy.py:541`).

**상태 enum/문자열 전부**(`device_policy.py`).
- 읽기 상태(`:44-50`): `DEFAULT`, `RESTORED`, `INVALID`, `FUTURE_VERSION`, `UNAVAILABLE`
- 쓰기 결과(`:52`): `SAVED`, `FAILED`, `CONFLICT`, `REFUSED`
- GUI 상태(`:440-447`): `LOADING`, `SAVING`, `SAVE_FAILED`, `NO_STORE`, `CLOSED`, `SAVED_STATE="SAVED"`
- revision 표식: `ABSENT = "ABSENT"`(`:41`). 그 밖의 revision은 `sha256hex + ":" + size`(`:140-141`)다.
- reason 코드:
  - `classify`(`:105-137`): SIZE_LIMIT·SYNTAX·NOT_OBJECT·VERSION_MISSING·FUTURE_VERSION·VERSION_UNSUPPORTED·FIELDS·POLICY_UNSUPPORTED
  - 위치(`:99`, `:275-283`, `:301`, `:412`): LOCATION_UNAVAILABLE·PATH_NOT_LOCAL·PATH_NOT_ABSOLUTE·PATH_UNSAFE
  - IO_ERROR(`:303`, `:357`, `:629`, `:643`), LOCK_TIMEOUT(`:347`, `:434`)
  - NOT_CONFIRMED(`:333`), NOT_INVALID(`:367`), RESET_REQUIRED(`:369`), REVISION(`:371`, `:590`)
  - WRITE_FAILED·WRITE_FAILED_TEMP_LEFT(`:382`, `:387`)
- "재시도 중"이나 "다시 확인" 같은 상태는 없다. `status_text`는 `{…}[state]` 사전 조회라(`:466-482`), 새 상태를 만들면 tail 항목이 없을 때 KeyError가 난다.

**기존 시험.**
- U 가족의 상태 10개(`tests/ui/test_device_policy_ui.py:471-482`)에 UNAVAILABLE이 없다.
- UNAVAILABLE을 다루는 행:
  - F `uninspectable`: hardlink → PATH_UNSAFE, 영구(`tests/integration/test_device_policy.py:563`, `:579-580`)
  - P 가족 local·denied: fake 영구 PermissionError → IO_ERROR(`tests/unit/test_device_policy.py:291-293`)
  - X-04: 자식 프로세스가 잠금을 잡음, `lock_timeout=0.2`, LOCK_TIMEOUT(`integration:362-366`)
  - X-06: LOCALAPPDATA 없음(`integration:409-434`)
  - X-11: 응답 누락(`integration:535-548`)
- "일시 실패가 상한 안에 풀림" 행과 "고착 뒤 다시 읽기" 행은 없다.

**판정 근거.** 공개 리뷰 반례 A·B(`g16-device-policy-review.md:49-57`)와 같은 코드다. 파일 읽기의 공유 거부에는 상한 재시도가 없고, 실행 중 다시 읽는 경로도 없다 → OPEN.

참고(설계 아님):
- P local·denied 2행은 실시간 시계 store(`unit:280`, monotonic 주입 없음)를 쓴다. 읽기 PermissionError에 2초 상한 재시도를 넣으면 이 행이 실제로 최대 2초씩 대기하고, IO_ERROR 기대는 그대로 유지된다.
- PATH_UNSAFE·PATH_NOT_LOCAL·LOCATION_UNAVAILABLE은 영구 원인이라 재시도 대상과 구분해야 한다.

## 2. G16R-01b revision 미관측 저장 — OPEN

**CAS 구조.**
- 저장은 잠금 안에서 현재 파일을 다시 관측하고(`_write_locked` `:362`), 관측한 revision과 비교한다.
  ```
  370	        if observed is not None and current.revision != observed:
  371	            return PolicyWriteResult(CONFLICT, policy, current.revision, "REVISION", current)
  ```
- docstring이 이 의미를 정한다: "None means no earlier observation exists."(`:323-324`)

**읽기 실패 뒤의 저장.**
1. load가 UNAVAILABLE이면 revision은 None이고, `chain.adopt(None)`이 된다(`:560`, `:498-502`).
2. 사용자가 선택하면 `_request_save`의 worker가 `store.save(policy, observed_revision=chain.revision)`, 곧 None으로 저장한다(`:585-597`).
3. 그러면 `:370`의 비교를 건너뛴다.
4. 현재 파일이 FUTURE_VERSION(`:363-364`)이거나 INVALID(`:368-369`)가 아니면 그대로 TEMP→replace로 덮는다(`:375-389`). 결과는 SAVED이고, `_saved`가 `SAVED_STATE`·`read_state=RESTORED`로 둔다(`:650-652`).
- 따라서 다른 writer가 그사이 저장한 정상 값(RESTORED)을 CONFLICT 없이 덮는다. 리뷰 반례 B(`review.md:53-57`)가 실측한 동작이다.
- DEFAULT(파일 없음)는 revision이 `ABSENT`라(`:308`) 비교가 동작한다. None이 생기는 경로는 UNAVAILABLE(모든 reason), worker 응답 누락(초깃값 None), NO_STORE(저장 자체 없음)뿐이다.

**결과 코드는 이미 있다.**
- `CONFLICT`(`:52`), reason `REVISION`(`:371`)·`NOT_INVALID`(`:367`)
- 새 관측 `current`(`PolicyWriteResult.current`, `:86`)
- UI 문구 CONFLICT(`:476-478`)는 파일 정책 label을 붙이고 "다시 선택하면 저장합니다"로 끝난다.
- CONFLICT 뒤 처리:
  - 대기 중이던 저장은 `chain.conflicted`로 쓰지 않고 CONFLICT를 낸다(`:587-591`, `:595-596`).
  - GUI는 `chain.adopt(observed.revision)`로 새 관측을 채택한다(`:648-649`). 사용자가 다시 고르면 저장된다.

**기존 시험이 "None = 무조건 저장" 의미에 기대는 지점**(store API 의미를 바꾸면 영향).
- 다른 앱 writer 흉내: `integration:285`, `:521`, `tests/ui/test_device_policy_ui.py:700`
- 기존 파일을 다른 값으로 덮고 SAVED를 기대: `integration:372`(X-04, CPU→GPU), `:506`(X-09, CPU→GPU)
- `unit:285`(P save, 파일 없음 → ABSENT 상황), `integration:363`·`:423`·`:498`·`:747`은 FAILED·REFUSED 기대라 영향이 작다. 다만 확인은 하지 않았다.

참고: store 쪽 None 의미를 바꾸는 안과, controller가 UNAVAILABLE 뒤에 None을 넘기지 않게 하는 안은 영향 시험 집합이 다르다(앞 목록).

## 3. G16R-02 설정 폴더 자리가 파일 — OPEN

**위치.** `user_location`은 `Path(LOCALAPPDATA) / "Recoryn" / "preferences" / "device-policy.json"`이다(`device_policy.py:95-100`). conftest와 시험도 같은 꼴을 쓴다.

**load 경로**(Windows, `%LOCALAPPDATA%\Recoryn` 또는 `…\preferences`가 일반 파일일 때).
1. `path()`(`:268-284`) → `check_path`(`storage/_safe.py:114-131`)
   - 각 구성요소를 lstat한다. FileNotFoundError면 `continue`(`_safe.py:122-125`). 일반 파일(nlink 1)은 통과한다(`:126-131`).
   - 파일 아래 구성요소는 Windows에서 FileNotFoundError라 건너뛴다(리뷰 `review.md:73`의 원인 서술).
2. `_acquire(create=False)`: `try_lock`이 FileNotFoundError를 다시 던지고(`device_policy.py:230-231`), `_acquire`는 None을 돌려준다(`:425-428`).
3. `_observe` → `PolicyIo.read`가 FileNotFoundError면 None이다(`:182-185`). 그러면 `PolicyReadResult(DEFAULT, CPU_ONLY, ABSENT)`가 된다(`:307-308`).
4. UI는 `"현재 실행: CPU_ONLY · 저장된 설정 없음 · 기본값. …"`(`:468`)을 보이고 알림은 없다(`_loaded` `:637` announce는 DEFAULT 제외).
- 리뷰 반례 D(`review.md:70-72`)가 Windows 실측으로 같은 표시를 확인했다.

**save 경로.**
1. `_make_parent`(`:406-412`): `exists`=`os.path.lexists`(`:208-209`)가 False → `makedirs`=`mkdir(parents=True, exist_ok=True)`(`:190-191`)가 OSError를 낸다. 정확한 예외 형은 미확인이다.
2. `_write`의 `except OSError`(`:356-357`)가 `FAILED/IO_ERROR`로 바꾼다. `_saved`는 이를 `SAVE_FAILED`로 표시한다(`:659-660`, 문구 `:475`, ASSERTIVE `main.py:1362`).
- 리뷰 반례 D에서 `SAVE_FAILED`로 실측됐다.

**UNAVAILABLE 상태는 이미 있다.** `UNAVAILABLE`(`:44-50`), 위치 문구(`:479`), reason `PATH_UNSAFE`(`:283`, `:301`, `:412`). 지금은 이 경우에 쓰이지 않는다. 사례 문서 §5 F(`g16-device-policy-cases.md:110`)는 "읽을 수 없는 파일을 정상 부재로 취급하지 않는다", §2.2(`:53`)는 "I/O·경로·잠금 문제 → CPU_ONLY / UNAVAILABLE"이라고 한다.

**기존 시험.** P8(`unit:187`: local/relative/unc/extended/device/network/reparse/hardlink)과 F·L에는 "상위 구성요소가 파일" 행이 없다(`git grep -i "NotADirectory\|일반 파일\|as a file"` → 정책 시험 3파일에서 0).

참고:
- POSIX에서는 파일 아래 lstat가 NotADirectoryError다. `check_path`는 FileNotFoundError만 건너뛰므로(`_safe.py:124`) OSError → `load` IO_ERROR → UNAVAILABLE로 갈 것으로 읽힌다. 플랫폼마다 결과가 다르다는 뜻이다. 실행해 확인하지는 않았다.
- `run()`의 기본 library root도 `%LOCALAPPDATA%\Recoryn`이다(`main.py:1536-1539`). 그래서 그 자리가 파일인 경우 정책 UI에 닿는 것은 명시 root를 준 실행이거나, `preferences`가 파일인 경우일 수 있다(Library 쪽 동작은 확인하지 않았다).

## 4. G16R-03 replace 재시도 — OPEN

**코드.**
```
396	        deadline = self._monotonic() + self.lock_timeout
397	        while True:
398	            try:
399	                self.io.replace(temporary, path)
400	                return
401	            except PermissionError:
```
`device_policy.py:391-404`(이어서 `:402-404` 상한이면 raise, 아니면 `self._sleep(0.01)`).
- 상한은 `lock_timeout`(기본 2.0 s)이고 같은 monotonic을 쓴다. 대상 예외는 PermissionError뿐이다.
- 실패하면 `_write_locked`의 `except OSError`가 TEMP를 정리하고 `FAILED/WRITE_FAILED`(또는 `_TEMP_LEFT`)를 낸다(`:381-388`). 지속 상태는 남지 않는다(docstring `:392-394`).

**기존 시험.**
- W 가족의 replace fault는 매 호출 영구 PermissionError다.
  ```
  90	    def replace(self, source: Path, target: Path) -> None:
  91	        self.hooks["replace"] += 1
  92	        if self.fault == "replace":
  93	            raise PermissionError("G16 sharing violation")
  ```
  `tests/integration/test_device_policy.py:90-94`. 기대는 `FAILED/WRITE_FAILED`(`:127-128`)다.
- fake `Clock`은 읽을 때마다 0.75씩 전진하고(`:51-63`), `sleeps`를 세지만 단언하지 않는다. `hooks["replace"]`는 0인지만 단언한다(`:132-133`).
- U `SAVE_FAILED`는 `FailingReplace`(영구, `ui:501-503`)와 실시간 `lock_timeout=0.2`(`ui:682-684`)를 쓴다.
- "N회 거부 뒤 성공(SAVED)" 행과 재시도 횟수·sleep 단언은 없다(`git grep transient|일시|_replace` → 0).

**변이 GM8.** "`_replace`의 PermissionError 재시도를 첫 실패에서 바로 raise로 바꿨다. 신규 3파일 650 passed(생존)"(`review.md:80`, 표 `:144`). 원인은 "일시 거부가 상한 안에서 풀려 SAVED가 되는 행이 없다"(`:81`)이다. 작성자 mutation 표(M01–M19, `cases.md:237-257`)에는 replace 재시도 변이가 없다.

판정: 코드는 있고 시험 보호가 없다 → OPEN(시험 단위 항목).

## 5. G16R-04 닫힌 콤보 화살표 — OPEN

**신호 연결.**
```
361	        self.device_policy = PolicyComboBox()
362	        self.device_policy.currentIndexChanged.connect(self._policy_changed)
363	        self.device_policy.activated.connect(self._policy_activated)
```
`main.py:361-363`. `textActivated`·`highlighted` 연결은 없다(src 전체 `device_policy` 사용처: main.py와 ai_bridge.py:571·676·1001뿐이고, ai_bridge 쪽은 읽기·초점·접근성 이름만 다룬다).

**슬롯.**
- `_policy_changed`(`main.py:1367-1373`)는 `select(user=False)`다. 현재 실행에만 적용하고 저장하지 않는다. 복원 중(`_policy_applying`, `:1353-1357`)에는 무시한다.
- `_policy_activated`(`:1375-1379`)는 `select(user=True)`이고, 이것이 `_request_save`(`device_policy.py:572-573`, `:577-601`)로 이어진다.
- `PolicyComboBox`(`main.py:90-111`)는 keyPressEvent를 재정의하지 않는다. 닫힌 콤보의 ↓·↑는 Qt 기본 처리를 따른다.

**닫힌 상태 ↓가 저장·알림을 일으킨다는 근거.**
- 설계 결정 6: "Qt는 닫힌 콤보의 화살표 키에도 `activated`를 내므로 키보드 선택도 사용자 선택으로 저장한다"(`cases.md:204`).
- 시험이 이 동작을 **기대값으로 고정**한다.
  - U Arrow 행: `QTest.keyClick(combo, Key_Down|Key_Up)`(`ui:705-711`) 뒤 `store.calls == [*calls, "save"]`, 알림 +1(`ui:757-772`)
  - U poll "new" 행: 모두 `arrow()`로 새 선택 → 저장 1회와 알림 1건 단언(`ui:812-828`)
  - X-01: 닫힌 콤보 `Key_Down` 뒤 `policy.state == "SAVED"`(`ui:903-906`)
- 리뷰 실측: ↓ 2회에 저장 2회와 polite "저장됨" 알림 2회(`review.md:90-93`).
- 저장마다 쓰기가 생긴다. 멱등 생략은 같은 bytes일 때만이다(`device_policy.py:372-374`).
- 연쇄 debounce나 "목록 열기(Alt+↓) 후 확정"의 구분은 없다.

**알림 호출 지점.**
- `main.py:1361-1365`
  ```
  1361	        if announce:
  1362	            urgent = view.state in (INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)
  1363	            self._policy_announce(
  1364	                self.policy_status, view.text, a11y.ASSERTIVE if urgent else a11y.POLITE
  ```
- `_policy_announce = a11y.qt_announce`(`main.py:181`)를 직접 부른다. `a11y.Announcer`의 kind 표는 거치지 않는다.
- 알림 여부는 controller가 정한다.
  - `_emit`이 (state, current) 직전 알림과 같으면 억제한다(`device_policy.py:545-550`).
  - `_loaded`는 DEFAULT가 아니면 알린다(`:637`). `_saved`는 항상 알림을 요청한다(`:661`).
  - start·select·SAVING 표시는 알리지 않는다.
- 화살표 훑기에서는 정책이 매번 달라 (SAVED, p) key가 달라지므로 매번 알린다.

**영향 행 수**(참고, 손 계산). U 80 = 상태10(CLOSED 포함) × 키4 × poll2(`ui:483-485`)다. CLOSED가 아닌 9상태 기준으로 다음과 같다.
- Arrow 18행 ∪ poll "new" 36행 = **45행**, 그리고 X-01 1행
- 직접 `activated.emit`을 쓰는 helper(진짜 키가 아님):
  - `select()`(`ui:83-89`, S 180행의 `choose`가 사용, `ui:259-262`)
  - `establish` SAVING(`ui:694-696`)
  - `Closed`(`ui:645-647`)
- 이 helper들은 저장 트리거 신호를 바꾸면 함께 바뀐다.

## 6. 손 리터럴·알림 kind

**상태 문구**(`device_policy.py:463-486`, `status_text`). 형식은 `"현재 실행: " + label(current) + " · " + tail`이다. current ≠ FALLBACK이면 `". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)"`를 덧붙인다(`:484-485`).

| state | tail(줄) |
| --- | --- |
| LOADING | 저장된 설정 확인 중 (`:467`) |
| DEFAULT | 저장된 설정 없음 · 기본값 (`:468`) |
| RESTORED | 저장된 설정 복원됨 (`:469`) |
| SAVING | 저장 중 (`:470`) |
| SAVED | 저장됨 · 다음 시작에도 유지 (`:471`) |
| INVALID | 설정 파일 손상 · 저장 안 됨, 다음 시작에 유지되지 않을 수 있음. ‘설정 재설정’으로 교체할 수 있습니다 (`:472-473`) |
| FUTURE_VERSION | 다른(새) 버전의 설정을 보존 · 이 버전에서는 저장하지 않음 (`:474`) |
| SAVE_FAILED | 저장 안 됨, 다음 시작에 유지되지 않을 수 있음 (`:475`) |
| CONFLICT | 저장 안 됨 · 다른 곳에서 설정이 바뀌었습니다 + `(파일: <label>)`(file_policy 있을 때) + `. 다시 선택하면 저장합니다` (`:476-478`) |
| UNAVAILABLE | 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 (`:479`) |
| NO_STORE | 이 창은 설정을 저장하지 않음 (`:480`) |
| CLOSED | 창 닫힘 (`:481`) |

- label: `AUTO_LABEL = "AUTO — GPU 우선, CPU 사용 허용"`(`:34`), `LABELS`(`:35`)
- 쓰기 결과 FAILED는 별도 문구 없이 SAVE_FAILED로 보인다(`:659-660`). REFUSED FUTURE_VERSION과 RESET_REQUIRED는 각각 FUTURE_VERSION·INVALID 문구로 돌아간다(`:655-658`). REFUSED POLICY_UNSUPPORTED는 controller에서 걸러진다(`:568`).

**UI 리터럴**(main.py).
- form label `"AI 실행 정책"`(`:364`)
- 상태 label 이름 `"AI 실행 정책 저장 상태"`, 설명 `"현재 실행 정책과 다음 시작에 유지되는지를 따로 알립니다"`(`:367-371`)
- 버튼 `"설정 재설정"`(`:373`), 이름 `"AI 실행 정책 설정 재설정"`, 설명 `"손상된 설정 파일을 현재 정책으로 교체합니다. 확인 창의 기본값은 아니요입니다"`(`:374-378`)
- 확인창 제목 `"AI 실행 정책 설정 재설정"`, 본문 `"손상된 설정 파일을 현재 정책 " + label + "(으)로 교체합니다. 손상된 파일의 내용은 보존되지 않습니다. 교체할까요?"`(`:1385-1392`)
- 콤보 접근성: `POLICY_NAME = "AI 실행 정책"`, `POLICY_DESCRIPTION`(4문장)(`ai_bridge.py:163-169`)
- 시험은 이 문구를 손으로 다시 적는다: `TAIL`·`NOTE`·`AUTO_TEXT`(`ui:40-56`), X-06 전문(`integration:430-433`).

**알림 kind.**
- 공용 표 `a11y.ANNOUNCEMENTS`(`a11y.py:22-37`)의 kind는 13개다. PREPARATION_BLOCKED, QUEUED, RUNNING, CANCEL_REQUESTED, LOCAL_ACK, REMOTE_UNKNOWN, REVOCATION_PERSISTED, SELECTION_CONFLICT, BLOCKED, BACKOFF, ABANDONED, FAILED, NEW_ACTIVE_SUMMARY.
- **정책 상태 kind는 이 표에 없다.** 정책 UI는 kind 없이 politeness만 정해 `qt_announce`(`a11y.py:46-57`)를 직접 부른다.
  - ASSERTIVE: INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT
  - POLITE: 나머지(RESTORED, SAVED 등)
- `Announcer.announce`에 표에 없는 kind를 넣으면 `ValueError("unknown announcement kind")`다(`a11y.py:100-101`).

## 7. 시험 격리·영수증 fixture 규칙

**conftest**(`tests/ui/conftest.py:18-35`).
- `scope="module", autouse=True`다. 창마다 `base/window-N/Recoryn/preferences/device-policy.json`의 **실제** `DevicePolicyStore`를 만들도록 `main_module.default_policy_store`만 교체한다(`:25-30`).
- `LOCALAPPDATA`도 TEMP로 돌리고(`:31`), 모듈 끝에 undo한다(`:34-35`).
- 규칙의 근거:
  - 사례 문서 §8: "제품 초기화/실제 load를 무조건 성공 fake로 우회하지 않음"(`cases.md:158`)
  - §10.2(`:195`), 결정 3(`:201`)
  - 리뷰 §4-4: conftest 유무에 따른 결과 차이 0(`review.md:120-124`)
- conftest store는 기본 시계와 `lock_timeout` 2.0을 쓴다.
- tests/ui 밖의 `MainWindow(library)`는 `default_policy_store()`가 None이라 NO_STORE다(`main.py:114-120`, `:138-139`). 실제 store는 `run()`→`user_window()`만 넘긴다(`:123-125`, `:1540`).

**TEST-G16S-AUDIT-01**(`docs/reviews/test-g16s-audit-01-review.md`).
- 원인(`:5-8`):
  - 모듈 범위 S fixture가 `window.timer.stop()`을 하므로, 창 `HistoryAuditCoordinator`의 5초 주기 감사가 돌지 않는다.
  - S 구간이 초기화 영수증 수명 30 s를 넘으면 claim·block_pending·명시 계속(resume)이 HISTORY_UNAVAILABLE로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다(`:110`, `:147`).
- 수정(`:10`): S 행마다 창 자신의 `_request_history()`를 부르고, 감사가 시작됐으면 응답 전달까지 기다리며, **행마다** READY를 단언한다. 분모·oracle·ID는 불변이고 제품 source 변경은 0이다.
- 구현은 `SEnv.audit()`(`tests/ui/test_device_policy_ui.py:264-275`)이고, 호출은 S 시험 첫 줄 `env.audit()`(`:388`)이다.
  ```
  273	        self.window._request_history()
  274	        spin(self.app, lambda: not self.window._history_tasks)
  275	        assert self.library.deletion_history_status() == {"status": "READY", "code": ""}
  ```
- 사례 문서 §10.4(`cases.md:215`)에 같은 해석이 있다.
- X-03은 Job 전이가 없어 audit을 두지 않은 것이 타당하다고 판정됐다(review `:64`).
- 같은 규칙의 두 번째 적용은 TEST-UI-RECEIPT-02(`docs/reviews/test-ui-receipt-02-review.md:3-9`)다. resource-policy `env`에 바이트 동일한 `audit()`를 넣었다.

**RV-02.** e76cf56의 버전 관리 문서에는 정의가 없고, 참조만 두 곳 있다.
- `docs/testing/gs-p01a-consent-status-cases.md:395`: "영수증 전제(RV-02) 미적용. 단위 a는 Library를 부르지 않는다 …"
- `docs/reviews/gs-p01a-consent-status-review.md:98`

정의는 **버전 관리 밖** `build/gs-p01-contract/r4/contract.md:73-90`(작업 트리, GS-P01b·c 범위)에 있다. 요지:
1. 창을 쓰고 목록 조회·관리·Job 전이를 하는 행은 유효 영수증 전제에서 시작한다.
2. 기본은 행마다 새 Library·새 창이다. `timer.stop()`과 settle 뒤 `deletion_history_status() == {"status":"READY","code":""}`를 단언한다.
3. 공유 창은 제한적으로만 허용하며, 행 시작마다 위 `audit()` 형태를 쓴다(`test_device_policy_ui.py:264-275`와 같음).
4. 의도적 손상·무효화 행은 예외다. 그런 행도 사건 전에는 READY를 단언한다.
5. 한 호출 지점에 넣은 주입 오류는 예외가 아니다.

이 정의는 GS-P01 단위의 계약이다. G-P16b에 적용할지는 계약 결정 사항이다.

**G-P16b 시험 작성과의 관계(사실만).**
- U fixture `uenv`는 module 범위다(`ui:607`). `timer.stop()`(`ui:557`)을 하고 `audit()`는 없다. U 행은 정책 control·재설정·`ai_bridge.tick()`만 다루고 Job 전이는 없다.
- S fixture `senv`(module, `ui:326`)는 행마다 `audit()`를 부른다.
- `Closed`(`ui:620-660`)와 X-01(`ui:859-921`)은 자체 창·Library를 쓴다.
- 그러므로 새 UI 행을 `senv`에 넣으면 audit 규칙을 따라야 하고, `uenv`에 넣으면 현재는 audit이 없다.

## 8. ui/main.py 정책 UI 범위와 진행 단위의 겹침

**계보.** `c5055bd`(X1)와 `8e4e533`(GS-P01b)는 모두 e76cf56의 자손이다. `8e4e533`의 부모가 `c5055bd`다(`git log e76cf56..8e4e533` = 2커밋). 각각 브랜치 `task/gs-p01-x1-tick-fix-publish-r2`, `task/gs-p01b-publish-r2`에 있고 main에는 아직 없다.

**정책 관련 파일 변경은 0이다.** `git diff --stat e76cf56 8e4e533 -- app/device_policy.py tests/ui/conftest.py 정책 시험 3파일 g16 사례 문서 ui/a11y.py`가 빈 출력이다.

**e76cf56 정책 UI 줄 범위**(main.py).
- import `39-50`
- `PolicyComboBox`·`default_policy_store`·`user_window` `90-125`
- 생성자 `134`, `138-139`, `176-182`, `210`
- `_build` 위젯 `361-382`
- 정책 메서드 `1329-1393`
- 닫기 `1500`, `1525`
- `run` `1534-1542`

**hunk(옛 줄 기준)와 비교.**

| 단위 | main.py hunk(옛 쪽) | 정책 범위와의 관계 |
| --- | --- | --- |
| X1 e76cf56..c5055bd | `+@64`(3줄 삽입), `-1447`, `-1465..1476`, `+@1483`(4줄) — 모두 `_REFUSALS` 앞과 `_tick` | 겹침 0. `_tick`(1440-1483)은 정책을 다루지 않는다. 다만 G16R-01a를 "주기 재조회"로 풀어 `_tick`에 넣으면 X1 hunk와 같은 함수가 된다 |
| GS-P01b c5055bd..8e4e533(e76cf56 옛 줄로 환산한 결합 diff) | `+@64`, `+@175`(9줄), `+@351`(1줄), `600`, `730`, `773-829`, `921-927`, `993-999`, `1447`, `1465-1483`, `+@1504`(2줄) | 줄 겹침 0. 인접 2곳: ① `+@175`는 `self._review_details`(175) 바로 뒤, 정책 init 주석(176) 바로 앞이다. ② `+@1504`는 `closeEvent`의 `self.policy.close()`(1500)에서 4줄 아래다. `+@351`은 정책 위젯(361)에서 10줄 위다 |

**내용 동일성.** 정책 블록을 e76cf56과 8e4e533에서 잘라 SHA-256을 비교했고 모두 같다.
- 메서드 `1329-1394` ↔ 8e4e533 `1422-1487`
- 위젯 `361-382` ↔ `376-397`
- 콤보·store `90-125` ↔ `95-130`
- init `176-182` ↔ `190-196`

정책 코드는 두 단위에서 줄 위치만 바뀐다.

| 표식 | e76cf56 | c5055bd | 8e4e533 |
| --- | ---: | ---: | ---: |
| `class PolicyComboBox` | 90 | 93 | 95 |
| `# G-P16: its own` | 176 | 179 | 190 |
| `self.policy.start()` | 210 | 213 | 224 |
| `self.device_policy = PolicyComboBox()` | 361 | 364 | 376 |
| `# --- G-P16 execution` | 1329 | 1332 | 1422 |
| `self.policy.close()` | 1500 | 1514 | 1620 |

참고: G-P16b가 8e4e533 위에 올라가면 줄 번호 인용을 새로 해야 한다. 텍스트 충돌 위험은 위 인접 2곳(생성자 175/176, closeEvent 1500/1504)과, `_tick`을 건드리는 경우로 한정된다.

## 확인하지 못한 것

- **실행 증거 없음.** 이 조사는 코드 읽기만 했다. G16R-01~04의 실제 동작은 공개 리뷰의 실측(반례 A–D, `review.md:49-96`)에 기댄다. 이번에는 다시 실행하지 않았다.
- G16R-02의 save 쪽 예외 형(FileExistsError인지 FileNotFoundError인지), POSIX의 NotADirectoryError 경로, `device-policy.json` 자리가 디렉터리일 때의 결과(PermissionError → UNAVAILABLE/IO_ERROR로 추정)는 실측하지 않았다.
- `%LOCALAPPDATA%\Recoryn`이 파일일 때 `run()` 기본 library root(`main.py:1536-1539`) 쪽 `Library(...)`가 창 생성 전에 실패하는지는 추적하지 않았다.
- 닫힌 콤보 ↓에서 `activated`가 나오는 것은 Qt 동작이다. 근거는 설계 결정 6 문서·시험 고정·리뷰 실측뿐이고, Qt 소스는 보지 않았다. 열린 목록(Alt+↓)의 확정 동작과 Narrator 낭독은 확인하지 않았다(외부 게이트).
- §2의 "None 의미 의존" 시험 목록은 `observed_revision=` grep 결과에서 손으로 분류했다. 의미 변경 시 실제로 실패하는 node 수는 세지 않았다.
- RV-02의 정본은 버전 관리 밖 build 문서다. GS-P01 계약 r4 이후 판(r5 등)이 있는지, 그 판이 이 내용과 같은지는 확인하지 않았다.
- `uenv`의 U 행이 30 s 영수증 만료에 걸리는 경로(예: `ai_bridge.tick()`의 Job 조회)가 있는지는 추적하지 않았다. 현재 U 행이 통과한다는 것은 문서상 수치(`cases.md:270`)뿐이다.
- 절차 기록: 조사 중 diff 출력을 보려고 scratchpad에 임시 파일 1개(`…/scratchpad/m.diff`)를 만들었다가 즉시 지웠다. 저장소 쓰기는 이 파일 하나뿐이다.
