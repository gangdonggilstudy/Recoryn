# G-P16b 계약 r3 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·훑기와 확정(G16R-01~04)

- **상태:** DRAFT r3(작성자 rcy-claude-pb). r2(`../r2/contract.md` `dab7a8c4…`)를 대체한다.
- **반영 근거:**
  - 비작성자 재확인 R2(`../review-root-r2/report.md` `71caee91…`, CHANGES_REQUESTED S2 3 / S3 7, R1 13건 CLOSED)
  - root 판정 `../decisions-r3.json` `eec0f308…`. 작성자 해석 R2-I1~I3 수락은 `../decisions-r2.json` `d88b463f…`
  - 발견별 처리는 `response.md`에 있다.
- **기준:** main `8e4e533`. 단위 1 파일 6개의 blob은 e76cf56과 같다(검토 R2 §1). `main.py` 정책 구간은 줄만 밀렸다:
  - 생성자 `PolicyController(...)` :196, `start()` :224
  - 신호 연결 :377-378, `_show_policy` :1441, `_policy_changed` :1460, `_policy_activated` :1468
  - closeEvent의 `policy.close()` :1620
  - 단위 2 착수 때 다시 고정한다.
- **불변(G16 그대로):**
  - 녹음·시작·AI guard와 독립이다.
  - 설정 I/O는 `_policy_pool` 직렬 worker에서만 한다.
  - 안전 실패는 CPU_ONLY다.
  - 미래·손상 파일은 보존한다.
  - 정책은 새 snapshot에만 적용하고, config_key는 바꾸지 않는다.
  - 복원·재조회는 AI 요청·준비·Job·dispatch·consent를 만들지 않는다.
  - 네트워크는 0이다.
  - 비밀·SQLite·로그·내보내기에 정책 원문은 0이다.
  - 전원 장애 내구성은 주장하지 않는다.
  - **사용자가 보지 못한 설정을 확정 저장으로 덮지 않는다**(R2-02·R2-03). 예외는 §3 C-R2의 경계 R3-I1 하나다.

## 1. 재감사 — 다섯 항목 모두 OPEN(r1 §1과 같음)

| ID | 핵심 근거(device_policy.py는 8e4e533에서 e76cf56과 같다) |
|---|---|
| G16R-01a | `PolicyIo.read`(:181-188)에 재시도가 없다. `start()`(:552-565)는 생성자 뒤 main.py:224에서 1회뿐이다 |
| G16R-01b | `_write_locked`가 `observed is not None`일 때만 비교한다(:370-371) |
| G16R-02 | `check_path`가 FNF 구성요소를 건너뛴다(`_safe.py:122-125`). 읽기 FNF는 DEFAULT다 |
| G16R-03 | `_replace`(:391-404)를 고정하는 행이 없다(GM8 생존) |
| G16R-04 | `activated`가 저장이다(main.py:378, :1468) |

## 2. 단위 분할과 공개 순서(GD-P16b-09)

| 단위 | 파일 집합(닫힘) | 착수·공개 |
|---|---|---|
| **G-P16b-1** | `src/recoryn/app/device_policy.py` **전체**: store, controller 상태기계, 재조회 일정과 활성화 API, 훑기·확정 API, 문구, 응답 우선순위. 더해서 `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py`의 01b 영향 1곳(ui:700), `docs/testing/g16-device-policy-cases.md` | 지금 착수할 수 있다. 공개는 지금의 main.py 사슬이 main에 오른 뒤다(사슬 재QA 없음) |
| **G-P16b-2** | `src/recoryn/ui/main.py`의 정책 블록 **배선만**(single-shot QTimer, 재조회 활성화 호출, `PolicyComboBox` 입력·출처 분류, closeEvent 확정), `tests/ui/test_device_policy_ui.py`, g16 문서 | GS-P01c 공개와 G-P16b-1 공개 **뒤**. 단위 1 API에 의존한다 |

- 두 단위 모두 `_tick`과 `ui/ai_bridge.py`를 건드리지 않는다.
- **단위 1만 공개된 사이의 동작.**
  - main.py는 그대로다. `activated`가 `select(user=True)` = browse 뒤 commit이므로 G16과 같이 저장한다.
  - 재조회 poller는 붙지 않는다(`enable_retry_poll` 미호출). 그래서 재조회 일정도 "잠시 뒤 다시 확인합니다" 꼬리도 없다(R2-08).
  - load 안의 읽기 상한 재시도(C-R1)는 바로 효과가 있다.
- `POLICY_DESCRIPTION`(ai_bridge.py:164-169)의 "직접 고른 정책은 이 PC 사용자 설정에 저장됩니다"는 확정 시점 저장 뒤에도 사실이라 바꾸지 않는다.
- 낡은 안내는 후속 **DEF-G16-GUIDE**다(S3, ai_bridge.py 소유, G11b 공개 뒤). 위치는 `_GUIDANCE["RESOURCE_POLICY_UNVERIFIED"]`(ai_bridge.py:49-54)이고, 문구는 "앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다"다(R2-10 정정).

## 3. 계약 조항 — 단위 1(`device_policy.py`)

### C-R1 load의 읽기 일시 거부 상한 재시도(GD-P16b-02)

- **위치:** 재시도는 `load()` 경로의 관측(`_observe`의 `io.read`)에만 둔다. save·reset의 잠금 안 사전 관측(`_write_locked`)은 재시도하지 않고 지금처럼 `FAILED/IO_ERROR`다(RB-13·14).
- **잠금:** load는 협력 잠금을 쥔 채(`_acquire(create=False)` 성공 시) 관측한다. 잠금 파일이 없으면 잠금 없이 읽는다(BASE :425-428).
- **deadline 둘:** 잠금 대기와 읽기 재시도는 **각각** `lock_timeout`(2.0 s) deadline을 가진다. 읽기 deadline은 잠금을 얻은 뒤 첫 읽기 실패 판정 때의 시계로 시작한다. 패턴은 BASE `_acquire`·`_replace`와 같다: 시도 → 실패 → `monotonic() >= deadline`이면 포기 → `sleep(0.01)`. 하나의 deadline을 공유하는 변이는 PM-25다.
- **대상:** `PermissionError`만 재시도한다. Windows에서 공유 위반과 ACL 거부는 둘 다 PermissionError라 구별하지 않는다. ACL 거부도 재시도한 뒤 `READ_BUSY`가 되고, 재조회 3회 뒤 멈춘다(문서화된 한계).
- **결과:**
  - 상한 안에 풀리면 정상 관측이다.
  - 상한을 넘으면 `UNAVAILABLE`/`READ_BUSY`(새 닫힌 code)다.
  - 그 밖의 OSError는 `IO_ERROR`다.
- **재시도하지 않는 것:**
  - 부재(`io.read`가 None, FNF는 read 안에서 None이 된다)
  - `_Unavailable` 계열
  - `ValidationError`(load의 `except ValidationError` → `PATH_UNSAFE`)
- **최악 시간:** 한 load는 잠금 2 s + 읽기 2 s 안이며 worker에서만 흐른다.

### C-R2 시작 읽기 실패 뒤 재조회(GD-P16b-03·04, R2-02·R2-08·R2-09)

- **활성화(R2-08):** `enable_retry_poll()`을 부른 controller만 재조회 일정을 둔다(기본 꺼짐). 단위 2가 `start()` 전에 부른다.
  - 꺼져 있으면 다음과 같다: `next_retry_at()`은 None, `poll_retry()`는 False, 문구의 `retrying` 꼬리 0(RR-43).
  - 결과를 처리한 뒤에 켜면, 기준 시각 t0는 (결과 처리 시각, 활성화 시각) 중 늦은 쪽이다.
- **시계(R2-09):** `PolicyController(store, submit, notify, *, monotonic=time.monotonic)`. keyword에 기본값이 있으므로 기존 세 인자 호출은 그대로 유효하다. 일정, `next_retry_at()`, `poll_retry()`는 모두 이 시계 하나를 쓴다.
- **일정 대상:** 다음을 모두 만족할 때만 일정을 둔다.
  - 마지막 읽기 결과가 UNAVAILABLE이고 reason이 `{LOCK_TIMEOUT, READ_BUSY}`다.
  - poller가 켜져 있다.
  - **시작 뒤 save·reset 요청이 0회**다(`_ticket == 0`).
- **일정:**
  - 1차: t0 + 5 s
  - 2차: 1차 결과 처리 시각 + 15 s
  - 3차: 2차 결과 처리 시각 + 45 s
  - 3차 결과도 일시 code이면 멈춘다.
- **정지 조건:**
  1. save·reset 요청. 요청 즉시 일정을 취소한다.
  2. 일시가 아닌 결과(DEFAULT, RESTORED, INVALID, FUTURE_VERSION, 영구 code)
  3. 창 닫힘(CLOSED)
  4. 3회 소진
- **요청 표지(R2-02 (a)):**
  - `_Chain.requested`(bool, 처음 False)를 둔다. GUI는 **처음** save·reset을 요청할 때 `chain.lock`을 잡고 `requested = True`로 세운 뒤 work를 제출한다.
  - 표지는 다시 내려가지 않는다. 두 번째 요청부터는 이미 True이므로 lock을 잡지 않는다(GUI만 쓰는 값).
  - **GUI가 멈추지 않는 이유:** 첫 요청 전에 제출된 work는 시작 load와 재조회뿐이다. 둘 다 `store.load()`를 lock 밖에서 하고, 채택만 lock 안에서 짧게 한다. 저장 work(lock 안에서 store I/O)는 첫 요청 뒤에만 생긴다.
- **재조회 work:**
  - 시작할 때 controller가 닫혔으면 store I/O 없이 끝난다(PM-28, RR-39).
  - 아니면 `store.load()` 뒤 `chain.lock` 안에서 `not chain.requested and chain.revision is None and not chain.conflicted`일 때만 `adopt(result.revision)`한다. 아니면 채택하지 않고 결과만 돌려준다.
  - 따라서 재조회가 제출된 뒤 work가 돌기 전에 사용자가 확정하면 save1은 관측 None으로 돌고, 파일이 RESTORED이면 `CONFLICT/UNOBSERVED`가 되어 파일 값 X를 먼저 보인다(RR-36, PM-42).
- **`not chain.conflicted` 조건은 도달 불가 방어다(PM-21 등가 선언).** conflicted는 저장 work만 세운다. 저장 work는 첫 요청 뒤에만 있고, 그때는 이미 `requested`가 True라 앞 조건에서 채택이 막힌다.
- **경계 R3-I1(작성자 해석, root 확인):** 재조회 work가 요청 **전에** 이미 채택했고, 그 결과가 GUI에 표시되기 **전에** 사용자가 확정하는 순서다. 이때 save1은 채택된 revision으로 비교해 SAVED가 된다(RR-41).
  - 이것은 G16 시작 load의 의미와 같다: worker가 관측한 것은 관측으로 본다(start의 work 안 `chain.adopt`, :558-561).
  - 닫으려면 재조회 채택을 GUI 표시 시점으로 옮기는 설계 변경이 필요하다. 그러면 RR-41의 기대가 CONFLICT/UNOBSERVED로 바뀐다.
- **결과 적용(GUI):** C-R7 표를 따른다.
  - 재조회 요청의 generation은 **기준 generation**이다: BROWSING이면 진입 때의 generation, 아니면 현재 generation.
  - 늦은 복원(GD-P16b-04)은 다음 조건을 모두 만족할 때만 RESTORED 정책을 현재 실행의 새 요청에 적용한다. POLITE 알림은 1회이고, 적용은 `notify` → main.py `_show_policy`의 `_policy_applying` guard 경로다.
    - 시작 뒤 save 요청이 0이다.
    - generation이 그대로다.
    - BROWSING이 아니다.
  - **revert 뒤 도착한 응답은 훑기가 없었던 것처럼 G16 규칙을 따른다(R2-01, C-R6).**
- **API(단위 2가 쓰는 것):**
  - `enable_retry_poll() -> None`
  - `next_retry_at() -> float | None`: 예약된 다음 재조회 시각(controller 시계 기준). 없으면 None
  - `poll_retry() -> bool`: controller 시계로 시각이 됐고 조건이 맞으면 재조회를 제출하고 True. 아니면 False
- **영구 code(재조회 안 함):** `PATH_NOT_LOCAL`, `PATH_NOT_ABSOLUTE`, `PATH_UNSAFE`, `LOCATION_UNAVAILABLE`, `IO_ERROR`

### C-R3 미관측 저장은 덮지 않는다(GD-P16b-01)

- **서명:** `save(policy, *, observed_revision)`와 `reset_invalid(policy, *, observed_revision, confirmed)`의 `observed_revision`은 **기본값 없는 필수 keyword**다. None은 "관측하지 못함"을 뜻한다.
- **잠금 안 재관측 결과에 따른 동작(None일 때):**

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재(DEFAULT) | 저장(덮을 대상 없음) | CONFLICT/NOT_INVALID(지금과 같음) |
| RESTORED | **CONFLICT/`UNOBSERVED`**, current = 새 관측, 쓰기 0(같은 정책이어도) | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED(지금과 같음) | **CONFLICT/`UNOBSERVED`**, 쓰기 0 |
| FUTURE_VERSION | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |

- **controller 채택:** CONFLICT와 REFUSED 응답의 `current`를 사슬에 채택한다(`chain.adopt(current.revision)`).
  - **예외(R2-03):** BROWSING 중 도착한 CONFLICT는 채택하지 않고 그림자에만 기록한다(관측 revision 포함). revert로 그 CONFLICT를 표시할 때 채택한다.
  - REFUSED 채택은 BROWSING 중에도 즉시 한다. 쓰기를 만들지 않기 때문이다: INVALID·FUTURE 파일은 save가 언제나 거부한다.
- **controller 상태:**
  - CONFLICT/UNOBSERVED에서 current가 INVALID이면 상태를 INVALID로 둔다(재설정 활성). FUTURE이면 FUTURE_VERSION으로 둔다.
  - current가 RESTORED일 때만 CONFLICT 표시를 한다.
- **대기 저장:** `chain.conflicted` 상태의 대기 저장은 사슬이 기억한 **원래 reason**(REVISION 또는 UNOBSERVED)으로 CONFLICT를 낸다(PM-27).
- **01b 영향 기존 시험:** integration 285·372·498·506·521, ui 700. 명시 관측 revision(`store.load().revision`) 또는 ABSENT를 넘기게 고치고, 행 의도는 유지한다. integration 611은 영향이 없다.

### C-R4 위치 구성요소가 비정규면 UNAVAILABLE(GD-P16b-06)

- **판정 대상 자리 5개:**
  - `LOCALAPPDATA`, `…\Recoryn`, `…\preferences`: 존재하고 디렉터리가 아니면 비정상이다.
  - 설정 파일 자리(`device-policy.json`), 잠금 자리(`device-policy.lock`, :39): 존재하고 일반 파일이 아니면 비정상이다.
- **결과:**
  - load: `UNAVAILABLE`/`PATH_UNSAFE`
  - save·reset: `FAILED`/`PATH_UNSAFE`
  - 잠금 자리가 디렉터리일 때의 LOCK_TIMEOUT 오분류(:228-232)를 바로잡는다(PM-24).
- **판정 순서:** 비로컬 판정(:275-280) 뒤, 잠금·읽기 전에 lstat로 한다. 비로컬이면 lstat을 하지 않는다(PF-17). 생성은 0이다.
- 영구 code이므로 재조회하지 않는다.

### C-R5 replace 일시 거부 행(G16R-03, 시험만)

제품은 바꾸지 않는다. 시계 모형은 cases §1.2를 따른다.

### C-R6 훑기·확정 상태기계(GD-P16b-07, R2-01·R2-04·R2-07·R2-09)

- **`browse(policy, *, source="user")`**, source는 `"user"`·`"program"`이다.
  - store가 있으면:
    - current = policy, generation + 1, 상태 `BROWSING`, 저장 0, 알림 0
    - **처음 들어갈 때** 진입 기록을 남긴다: 진입 generation, origin(직전 확정·복원 값), 그때의 표시 상태
    - 마지막 browse의 source를 기억한다(R2-07 출처 표지)
  - **NO_STORE이면**(R2-07) 다음과 같다(KC-14).
    - current = policy, generation + 1, 상태는 NO_STORE 그대로다.
    - BROWSING에 들어가지 않는다. 그래서 그 뒤 revert와 암묵 commit은 무동작이다.
    - 명시 commit은 G16처럼 emit만 한다.
- **`commit(*, implicit=False)`.**
  - 명시(`implicit=False`, Enter·목록 선택): 현재 값을 확정 저장 요청으로 보낸다(`_request_save`). BROWSING이었으면 끝낸다.
    - **비BROWSING에서도 같은 동작이다(R2-09, Enter와 같음).** 같은 bytes면 store가 멱등 생략한다.
  - 암묵(`implicit=True`, FocusOut Tab·Backtab·Mouse·Shortcut, busy 검사 뒤 창 닫기)(R2-04·R2-07): **BROWSING이고 마지막 browse의 source가 `"user"`일 때만** 명시 commit과 같다. 아니면 무동작(저장 0, 알림 0)이다.
- **`revert()`(Escape).**
  - BROWSING이면 다음과 같다.
    - current ← origin(훑기 동안 load·재조회가 기준 generation으로 RESTORED를 냈으면 그 정책, R2-I3)
    - **generation ← 진입 generation(R2-01)**
    - 상태 ← 그림자 상태, BROWSING을 끝낸다. 저장 0
    - 그림자 CONFLICT를 표시하면 이때 그 관측 revision을 채택한다(R2-03)
  - **비BROWSING이면 무동작이다(R2-09).**
  - 진입 generation을 되돌리므로, 훑기 전에 요청한 응답이 revert 뒤에 도착하면 "generation 같음" 행(G16 규칙)으로 처리된다. 효과는 다음과 같다.
    - LOADING 중 훑다가 Escape한 뒤의 RESTORED는 복원을 적용한다(KC-11).
    - SAVING 중 훑다가 Escape한 뒤의 SAVED는 SAVED를 표시한다(KC-12).
    - revert 뒤의 재조회 RESTORED도 적용한다(KC-13).
- **기존 `select(policy, *, user)`는 유지한다.**
  - `user=True` = `browse(policy, source="user")` 뒤 `commit()`
  - `user=False` = `browse(policy, source="program")`(R2-I1 수락)
  - 그래서 프로그램 선택은 닫기·FocusOut으로 저장되지 않는다(X-02 "저장 0" 유지, KC-16·KB-47).
- **확정 입력의 분류(단위 2가 부른다):**
  - 명시 commit: ① Enter(닫힌 콤보, `PolicyComboBox`가 직접 처리), ② 열린 목록에서 항목 선택(`activated`)
  - 암묵 commit: ③ busy 검사 뒤의 창 닫기, ④ FocusOut 이유 Tab·Backtab·Mouse·Shortcut
  - **비BROWSING에서 확정이 되는 입력은 ①·②뿐이다(R2-04).** ③·④는 암묵 commit 규칙으로 무동작이다.
  - 확정 아님: FocusOut 이유 Popup·ActiveWindow·Other. Escape는 `revert()`다.
- **훑기 입력:**
  - 닫힌 콤보의 ↑·↓·PageUp·PageDown·Home·End, 휠, 타입어헤드 → `source="user"`
  - 표시 없는 `currentIndexChanged`(복원 guard 밖) → `source="program"`

### C-R7 응답 우선순위 표(R2-01·R2-03)

모든 load·재조회·save·reset 응답은 요청 때의 (generation, ticket)을 지닌다. 재조회의 generation은 기준 generation이다(C-R2).

| # | 도착 때 상태 | 처리 |
|---|---|---|
| 1 | CLOSED | 무시(기존) |
| 2 | ticket이 바뀜(그 뒤 새 save·reset 요청) | 무시(기존). worker 쪽 사슬 효과는 C-R2·C-R3 규칙대로 이미 일어났다 |
| 3 | **BROWSING** | **파일 쪽만** 갱신한다: `read_state`, `file_policy`. REFUSED current는 채택하고, **CONFLICT는 채택하지 않는다(R2-03).** 그리고 **그림자 상태**를 계산한다. 그림자는 BROWSING이 아니었다면 G16 규칙으로 보였을 (상태, 정책)이다. generation 비교에는 진입 generation을 쓴다. 표시는 BROWSING 그대로이고 알림은 0이다 |
| 4 | 그 밖, 요청 generation = 현재 generation | G16 규칙 그대로(표시와 알림) |
| 5 | 그 밖, 요청 generation ≠ 현재 generation | 방어 행: 파일 쪽만 갱신하고 SAVED·RESTORED는 표시하지 않는다. 정상 구현에서는 도달하지 않는다. 이유: 비복원 선택은 모두 BROWSING이고(R2-I1), commit은 ticket을 바꾸며, revert는 generation을 되돌린다. 이 행 때문에 PM-37(revert가 generation을 되돌리지 않음)이 KC-11~13에서 드러난다 |

- **BROWSING을 끝낼 때:**
  - 명시·암묵 commit: 그림자를 버리고 SAVING으로 간다. chain이 conflicted이면 새 저장 work가 원래 reason의 CONFLICT를 돌려준다. 그 CONFLICT는 #4 행으로 표시되고, 표시 때 채택된다(G16 `_saved`).
  - `revert()`: 그림자 상태를 표시한다. 알림은 상태별로 다르다(R2-I2 수락).
    - 긴급 상태(INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)이고 그 (상태, 정책)을 아직 알리지 않았으면 ASSERTIVE 1회다.
    - RESTORED(훑기 동안 알리지 않은 복원)는 POLITE 1회다.
    - SAVED와 그 밖은 0이다.
  - **R2-I2 근거(R2-10 정정):** 확정 때 SAVING은 알림 없이 emit되므로 훑기 중의 SAVED는 한 번도 알려지지 않았다. 그래도 revert 뒤 SAVED 알림은 0으로 둔다. Escape는 훑기를 취소하는 동작이라, 앞선 확정의 결과를 Escape가 알리지 않게 한다. 결과는 상태 문구에 남는다. root가 수락한 해석(decisions-r2)이다.

### C-R8 문구(GD-P16b-05, R2-07·R2-08)

- **형식:** `status_text(current, state, file_policy=None, *, reason=None, retrying=False, source="user")`. controller가 다음을 넘긴다.
  - `reason`: 마지막 CONFLICT의 reason
  - `retrying`: poller가 켜져 있고 재조회가 예약 중
  - `source`: BROWSING의 마지막 browse 출처
  - 전달 경로는 기존 `PolicyView.text`다.
- **전체 문장 손 리터럴:**
  - `<run>` = "현재 실행: " + label(current)
  - NOTE = ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)". current가 AUTO가 아닐 때만 붙는다.

| 상태·조건 | 문장 |
|---|---|
| BROWSING, source user | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| BROWSING, source program(R2-07) | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 있음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: " + label(file_policy) + "). 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 없음(`status_text` 직접 호출 행) | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason REVISION | 기존 문장 그대로 |
| UNAVAILABLE, retrying(poller 켜짐·예약 중) | `<run>` + " · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| UNAVAILABLE, 그 밖(poller 꺼짐, 영구 code, 3회 소진) | 기존 문장 그대로 |

## 4. 계약 조항 — 단위 2(`main.py` 배선)

- **C-W1 재조회 타이머(R2-09):**
  - 정책 블록이 `start()` 전에 `policy.enable_retry_poll()`을 부르고, single-shot `QTimer` 하나를 둔다.
  - **매 `notify`(`_show_policy`) 뒤에 다시 건다:**
    - `next_retry_at()`이 None이면 멈춘다.
    - 아니면 간격 = max(0, `next_retry_at()` − `policy` 시계의 현재)로 다시 건다.
  - 만료 때 `policy.poll_retry()`를 부른다.
  - closeEvent의 busy 검사 뒤에 멈추고 다시 걸지 않는다(PM-19). `_tick`에는 넣지 않는다.
- **C-W2 입력 분류(R2-04·R2-07):** `PolicyComboBox`가 다음을 분류한다.
  - keyPress Enter·Return → `commit()`(명시). Escape(목록 닫힘) → `revert()`
  - 닫힌 상태의 탐색 키·휠·타입어헤드 → 사용자 입력 표지를 세운다. 그 뒤의 `currentIndexChanged`는 `browse(source="user")`다.
  - 표지 없는 `currentIndexChanged`(복원 guard 밖) → `browse(source="program")`
  - `activated` 중 목록에서 온 것 → `commit()`(명시). 닫힌 키·휠에서 온 것 → 무시(이미 browse)
  - focusOutEvent 이유 Tab·Backtab·Mouse·Shortcut → `commit(implicit=True)`. 그 밖의 이유 → 무시
  - Qt 신호 사실은 착수 첫 행(RG 8, FocusOut 이유 포함)에서 실측으로 고정한다.
- **C-W3 닫기(R2-06):**
  - closeEvent 순서: `if self.busy: return`(기존) → `policy.commit(implicit=True)` → 재조회 타이머 정지 → `policy.close()`
  - 닫기 지연의 상한 = **시작된 work 1개 + 대기한 저장 work 수 × 약 4 s**(잠금 2 s + replace 재시도 2 s)다. 대기한 재조회 work는 I/O 0이다(C-R2).
  - 대기 저장을 합치지 않는다(decisions-r3).
  - 수치는 단위 2에서 실측한다. 녹음에는 영향이 없다(recorder.close가 먼저 돈다).
- **C-W4 상태 표시:** 기존 `_show_policy`(:1441)가 표시와 알림을 한다. BROWSING은 controller가 알림을 요청하지 않으므로 알림 0이다.

## 5. 결정(decisions-r1 채택안 + decisions-r3)

| ID | 채택 내용(이 계약의 조항) |
|---|---|
| GD-P16b-01 | store None = 미관측, 필수 keyword, REFUSED current 채택(BROWSING 중에도), BROWSING 중 CONFLICT는 그림자만(C-R3) |
| GD-P16b-02 | 일시 code `{LOCK_TIMEOUT, READ_BUSY}`, READ_BUSY에 ACL 거부 포함 문서화(C-R1) |
| GD-P16b-03 | 5·15·45 s·3회, 활성화 API, 시계 keyword, 정지 조건, 요청 표지(C-R2) |
| GD-P16b-04 | 늦은 복원: save 요청 0·generation 불변·비BROWSING일 때만, POLITE 1회, `_show_policy` guard. **예외: revert 뒤 도착 응답은 훑기가 없었던 것처럼 G16 규칙**(R2-01)(C-R2·C-R6·C-R7) |
| GD-P16b-05 | 전체 문장 리터럴, NOTE, file_policy 없는 형, BROWSING 출처별 문장, poller 조건의 꼬리(C-R8) |
| GD-P16b-06 | PATH_UNSAFE 재사용, LOCALAPPDATA·잠금 자리 포함(C-R4) |
| GD-P16b-07 | 명시 확정 = Enter·목록 선택. 암묵 확정 = 사용자 훑기 중의 FocusOut Tab/Backtab/Mouse/Shortcut·busy 검사 뒤 닫기. Escape는 되돌리고 저장 0. 비BROWSING revert 무동작(C-R6·C-W2·C-W3) |
| GD-P16b-08 | RV-02: KB·RG·RW·X-B2는 행마다 새 Library·창. U 45행은 행마다 감사 함수(cases §1.3) |
| GD-P16b-09 | 단위 분할과 파일 집합(§2) |

## 6. 미검증·한계

- Qt 신호 사실(닫힌 Enter의 `activated` 없음, 휠, FocusOut 이유, Space·F4 목록 열림)은 단위 2 착수 첫 행 RG 8개로 실측한다. 다르면 C-W2를 다시 정한다.
- Windows에서 PermissionError의 공유 위반과 ACL 거부를 구별하지 않는다.
- 경계 R3-I1(재조회가 요청 전에 채택했고 표시 전에 확정된 경우 SAVED)은 root 확인 대상이다.
- 닫기 지연 수치는 단위 2에서 실측한다.
- 구현·실행은 0이다.
