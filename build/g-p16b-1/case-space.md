# G-P16b-1 경우의 수 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·훑기와 확정(단위 1)

- **상태:** 봉인본(코드보다 먼저 씀). 작성 rcy-claude-pa(구현 작성자). 계약 작성자는 rcy-claude-pb다.
- **기준:** main `8e4e533`. `device_policy.py`는 e76cf56과 blob이 같다. G16 기존 분모는 636이다.
- **근거:** 계약 r3(contract `8dceda0e…`, cases `6f9fe2a5…`), root 판정 decisions-r1~r4, 비작성자 재확인 R3(ACCEPTABLE S3 6).
  - **decisions-r4의 조건은 구속력이 있다.** R3-I1~I4, R3-01~06을 모두 이 문서에 반영했다(§1.9).
- **자기완결(R3-06):** 이 문서는 `build/`의 계약·사례 문서 없이 읽히도록 r2·r3의 표와 정의를 옮겨 적는다. g16 사례 문서의 G-P16b-1 절은 이 문서의 본문과 같다.
- **원칙:** 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 계산하지 않는다. revision 기대는 시험 안에서 `hashlib.sha256(bytes).hexdigest() + ":" + str(len(bytes))`로 따로 계산한다(제품 함수 미사용).

## 1. 단위 1 계약(구현이 따를 명세)

### 1.1 범위와 불변

- **파일 집합(닫힘):**
  - `src/recoryn/app/device_policy.py` 전체(store, controller 상태기계, 재조회 일정과 활성화 API, 훑기·확정 API, 문구, 응답 우선순위)
  - `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`
  - `tests/ui/test_device_policy_ui.py`의 01b 영향 1곳(:700)
  - `docs/testing/g16-device-policy-cases.md`
  - `src/recoryn/ui/main.py`는 바꾸지 않는다(단위 2).
- **G16 불변:**
  - 녹음·시작·AI guard와 독립이다.
  - 설정 I/O는 직렬 worker에서만 한다.
  - 안전 실패는 CPU_ONLY다.
  - 미래·손상 파일은 보존한다.
  - 정책은 새 snapshot에만 적용하고, config_key는 바꾸지 않는다.
  - 복원·재조회는 AI 요청·준비·Job·dispatch·consent를 만들지 않는다.
  - 네트워크는 0이다.
  - 비밀·SQLite·로그·내보내기에 정책 원문은 0이다.
  - 전원 장애 내구성은 주장하지 않는다.
- **덮기 불변(R3-01, 계약 :23 교체):** **미관측 맹목 덮기 0.** 모든 저장은 요청 전에 worker가 만든 관측과 비교하거나, 그렇지 않으면 `UNOBSERVED`를 돌려준다.
  - 예외 1: G16 시작 load의 의미(`select_load_save`). 시작 load work가 FIFO로 먼저 관측을 채택한다. 사용자가 그 결과를 보기 전에 확정한 저장도 그 관측과 비교한다.
  - 예외 2: KC-01(LOADING 중 훑은 뒤의 확정). 예외 1과 같은 이유다.
- **단위 1만 공개된 사이의 동작:**
  - main.py는 그대로다. `activated`가 `select(user=True)`, 곧 browse 뒤 commit이므로 G16과 같이 저장한다.
  - 표시 없는 `currentIndexChanged`는 `select(user=False)`, 곧 program browse다.
  - 재조회 poller는 붙지 않는다(`enable_retry_poll` 미호출). 그래서 재조회 일정도 "잠시 뒤 다시 확인합니다" 꼬리도 없다.
  - load 안의 읽기 상한 재시도(C-R1)는 바로 효과가 있다.

### 1.2 C-R1 load의 읽기 일시 거부 상한 재시도

- **위치:** 재시도는 `load()` 경로의 관측에만 둔다. save·reset의 잠금 안 사전 관측은 재시도하지 않고 `FAILED/IO_ERROR`다(RB-13·14).
- **잠금:** load는 협력 잠금을 쥔 채 관측한다(`_acquire(create=False)` 성공 시). 잠금 파일이 없으면 잠금 없이 읽는다.
- **deadline 둘:** 잠금 대기와 읽기 재시도는 **각각** `lock_timeout`(2.0 s) deadline을 가진다.
  - 읽기 deadline은 잠금을 얻은 뒤 **첫 읽기 실패 판정 때의 시계**로 시작한다.
  - 패턴: 시도 → 실패 → `monotonic() >= deadline`이면 포기 → `sleep(0.01)`
- **대상:** `PermissionError`만 재시도한다. Windows에서 공유 위반과 ACL 거부는 둘 다 PermissionError라 구별하지 않는다. ACL 거부도 재시도한 뒤 `READ_BUSY`가 된다(문서화된 한계).
- **결과:**
  - 상한 안에 풀리면 정상 관측이다.
  - 상한을 넘으면 `UNAVAILABLE`/`READ_BUSY`(새 닫힌 code)다.
  - 그 밖의 OSError는 `IO_ERROR`다.
- **재시도하지 않는 것:** 부재(`io.read`가 None), `_Unavailable` 계열, `ValidationError`(load에서 `PATH_UNSAFE`)
- **최악 시간:** 한 load는 잠금 2 s + 읽기 2 s 안이며 worker에서만 흐른다.

### 1.3 C-R2 시작 읽기 실패 뒤 재조회

- **활성화:** `enable_retry_poll() -> None`을 부른 controller만 재조회 일정을 둔다(기본 꺼짐).
  - 꺼져 있으면 `next_retry_at()`은 None, `poll_retry()`는 False, 문구의 `retrying` 꼬리는 0이다.
  - 결과를 처리한 뒤에 켜면 기준 시각 t0는 (결과 처리 시각, 활성화 시각) 중 늦은 쪽, 곧 활성화 시각이다.
- **시계:** `PolicyController(store, submit, notify, *, monotonic=time.monotonic)`. 기존 세 인자 호출은 그대로 유효하다. 일정, `next_retry_at()`, `poll_retry()`는 이 시계 하나를 쓴다.
- **일정 대상:** 다음을 모두 만족할 때만 일정을 둔다.
  - 처리된 마지막 읽기 결과가 UNAVAILABLE이고 reason이 `{LOCK_TIMEOUT, READ_BUSY}`(일시 code)다.
  - poller가 켜져 있다.
  - 시작 뒤 save·reset 요청이 0회다(`_ticket == 0`).
  - 재조회를 3회 다 쓰지 않았다.
- **일정:** 1차 t0 + 5 s, 2차 (1차 결과 처리 시각) + 15 s, 3차 (2차 결과 처리 시각) + 45 s. 3차 결과도 일시 code이면 멈춘다.
- **정지 조건:**
  1. save·reset 요청. 요청 즉시 일정을 취소한다.
  2. 일시가 아닌 결과(DEFAULT, RESTORED, INVALID, FUTURE_VERSION, 영구 code)
  3. 창 닫힘(CLOSED)
  4. 3회 소진
- **영구 code(재조회 안 함):** `PATH_NOT_LOCAL`, `PATH_NOT_ABSOLUTE`, `PATH_UNSAFE`, `LOCATION_UNAVAILABLE`, `IO_ERROR`
- **요청 표지:**
  - `_Chain.requested`(bool, 처음 False)를 둔다.
  - GUI는 **처음** save·reset을 요청할 때만 `chain.lock`을 잡고 `requested = True`로 세운 뒤 work를 제출한다.
  - 표지는 다시 내려가지 않는다. 두 번째 요청부터는 GUI가 표지를 보고 lock을 잡지 않는다. 표지를 쓰는 쪽은 GUI뿐이다.
- **R3-I1(root 대안 채택):** 첫 요청의 lock 안에서, 재조회 work가 채택했지만 GUI가 아직 #4 행으로 표시하지 않은 revision이 있으면 `chain.revision`을 None으로 되돌린다.
  - 그러면 그 요청의 저장은 미관측 저장이 된다. 파일이 RESTORED이면 `CONFLICT/UNOBSERVED`다(RR-41, RR-44).
  - 표시 여부는 GUI 쪽 표지로 안다. 재조회 결과가 #4 행으로 적용될 때 세운다.
- **재조회 work:**
  - 시작할 때 controller가 닫혔으면 store I/O 없이 끝난다(RR-39).
  - 아니면 `store.load()` 뒤 `chain.lock` 안에서 `not chain.requested and chain.revision is None and not chain.conflicted`일 때만 채택한다. 채택은 revision 대입이고, revision이 None이 아니면 "재조회 채택" 표지를 세운다.
  - 조건이 맞지 않으면 채택하지 않고 결과만 돌려준다.
  - `not chain.conflicted`는 도달 불가 방어다(PM-21 등가). conflicted는 저장 work만 세우고, 저장 work는 첫 요청 뒤에만 있어 그때는 `requested`가 이미 True다.
- **재조회 요청의 generation(기준 generation):** BROWSING이면 진입 generation, 아니면 현재 generation이다.
- **늦은 복원:** 재조회 결과는 C-R7 #4 행일 때만 현재 실행에 적용한다. #4는 시작 뒤 save 요청 0(#2 통과), generation 같음, BROWSING 아님을 뜻한다. 알림은 POLITE 1회다(RESTORED). INVALID·FUTURE는 ASSERTIVE다.
- **API(단위 2가 쓰는 것):** `enable_retry_poll()`, `next_retry_at() -> float | None`(예약된 다음 재조회 시각, controller 시계 기준), `poll_retry() -> bool`(시각이 됐고 조건이 맞으면 재조회를 제출하고 True)

### 1.4 C-R3 미관측 저장은 덮지 않는다

- **서명:** `save(policy, *, observed_revision)`와 `reset_invalid(policy, *, observed_revision, confirmed)`의 `observed_revision`은 기본값 없는 필수 keyword다. None은 "관측하지 못함"이다.
- **잠금 안 재관측 결과에 따른 동작(None일 때):**

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재(DEFAULT) | 저장(덮을 대상 없음) | CONFLICT/NOT_INVALID(G16과 같음) |
| RESTORED | **CONFLICT/UNOBSERVED**, current = 새 관측, 쓰기 0(같은 정책이어도) | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED(G16과 같음) | **CONFLICT/UNOBSERVED**, 쓰기 0 |
| FUTURE_VERSION | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |

- **controller 채택:** CONFLICT와 REFUSED 응답의 `current`를 사슬에 채택한다.
  - BROWSING 중 도착한 CONFLICT는 채택하지 않고 그림자에만 기록한다(관측 포함). revert로 그 CONFLICT를 표시할 때 채택한다.
  - REFUSED 채택은 BROWSING 중에도 즉시 한다. 쓰기를 만들지 않기 때문이다.
- **controller 상태:** CONFLICT 응답에서 current가 INVALID이면 INVALID(재설정 활성), FUTURE_VERSION이면 FUTURE_VERSION, 그 밖이면 CONFLICT를 표시한다.
- **대기 저장:** `chain.conflicted` 상태의 대기 저장은 사슬이 기억한 **원래 reason**(REVISION 또는 UNOBSERVED)으로 CONFLICT를 낸다.
- **`_Chain` 잠금(R3-04 6):** `chain.lock`은 재진입하지 않는다. 그래서 한 임계 구역 안에서는 `adopt()`를 부르지 않고 필드를 직접 대입한다.

### 1.5 C-R4 위치 구성요소가 비정규면 UNAVAILABLE

- **판정 대상 자리 5개:**
  - 설정 파일의 세 조상(`LOCALAPPDATA`, `…\Recoryn`, `…\preferences`): 존재하고 디렉터리가 아니면 비정상이다.
  - 설정 파일 자리(`device-policy.json`), 잠금 자리(`device-policy.lock`): 존재하고 일반 파일이 아니면 비정상이다.
- **결과:** load는 `UNAVAILABLE`/`PATH_UNSAFE`, save·reset은 `FAILED`/`PATH_UNSAFE`. 잠금 자리가 디렉터리일 때의 LOCK_TIMEOUT 오분류를 바로잡는다.
- **판정 순서:** 비로컬 판정(문자열·절대·drive type) 뒤, 경로 점검(`check_path`)·잠금·읽기 전에 `PolicyIo.lstat`로 바깥에서 안쪽 순으로 한다.
  - 비로컬이면 lstat을 하지 않는다(PF-17). 생성은 0이다.
  - 없는 자리(FileNotFoundError·NotADirectoryError)는 건너뛴다.
- 영구 code이므로 재조회하지 않는다.

### 1.6 C-R5 replace 일시 거부 행(시험만)

제품은 바꾸지 않는다. 시계는 §3.2 곱 모형이다.

### 1.7 C-R6 훑기·확정 상태기계

- **`browse(policy, *, source="user")`**, source는 `"user"`·`"program"`이다.
  - 닫혔거나 지원하지 않는 정책이면 무동작이다(R3-04 3).
  - **store가 있으면:**
    - 처음 들어갈 때 진입 기록을 남긴다. 진입 generation은 **browse 직전(증가 전)** generation이다(R3-04 1). origin은 **진입 직전 current**다(R3-04 2). 그림자 (상태, 정책)의 처음 값은 그때의 (표시 상태, current)다.
    - 그다음 current = policy, generation + 1, 상태 `BROWSING`. 저장 0, 알림 0(notify announce=False)
    - 마지막 browse의 source를 기억한다.
  - **NO_STORE이면:** current = policy, generation + 1, 상태는 NO_STORE 그대로다. BROWSING에 들어가지 않는다.
- **`commit(*, implicit=False)`:**
  - 닫혔으면 무동작이다. NO_STORE이면 명시 commit은 emit만, 암묵 commit은 무동작이다.
  - 암묵(`implicit=True`, FocusOut Tab·Backtab·Mouse·Shortcut, busy 검사 뒤 창 닫기): **BROWSING이고 마지막 browse의 source가 `"user"`일 때만** 명시 commit과 같다. 아니면 무동작(저장 0, 알림 0)이다.
  - 명시(Enter·목록 선택): 현재 값을 확정 저장 요청으로 보낸다. BROWSING이었으면 끝낸다(그림자를 버린다).
    - 비BROWSING에서도 같은 동작이다. 같은 bytes면 store가 멱등 생략한다.
    - **예외(R3-02 (i)):** LOADING 중의 비훑기 명시 commit은 무동작이다(저장 0, 상태와 문구 불변, notify 0).
- **`revert()`(Escape):**
  - 닫혔거나 비BROWSING(NO_STORE 포함)이면 무동작이다.
  - BROWSING이면:
    - current ← 그림자 정책. 훑기 동안 load·재조회가 진입 generation으로 결과를 냈으면 그 정책이 origin을 대신한다(R2-I3).
    - generation ← 진입 generation
    - 상태 ← 그림자 상태. BROWSING을 끝낸다. 저장 0
    - 그림자 CONFLICT를 표시하면 이때 그 관측 revision을 채택한다.
  - **알림:**
    - 그림자 상태가 긴급(INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)이고 그 (상태, 정책)을 아직 알리지 않았으면 1회다(ASSERTIVE).
    - RESTORED는 1회다(POLITE). 이미 알린 같은 (상태, 정책)이면 0이다.
    - SAVED와 그 밖은 0이다.
- **`reset(*, confirmed)`(R3-03 (i)):**
  - 허용 조건 `reset_allowed` = 상태 INVALID **또는** (BROWSING이고 그림자 상태 INVALID)
  - 허용되지 않으면 무동작이다.
  - 확인 아니면 notify만 한다.
  - 확인이면 대상은 현재(훑은) current다. BROWSING을 명시 commit처럼 끝내고 reset work를 제출한다.
  - `PolicyView.reset_allowed`도 같은 조건이다.
- **기존 `select(policy, *, user)`는 유지한다.**
  - 닫혔거나 지원하지 않는 정책이면 무동작이다.
  - `user=True` = `browse(policy, source="user")` 뒤 `commit()`
  - `user=False` = `browse(policy, source="program")`
  - 그래서 프로그램 선택은 닫기·FocusOut으로 저장되지 않는다.

### 1.8 C-R7 응답 우선순위와 C-R8 문구

모든 load·재조회·save·reset 응답은 요청 때의 (generation, ticket)을 지닌다.

| # | 도착 때 상태 | 처리 |
|---|---|---|
| 1 | CLOSED | 무시 |
| 2 | ticket이 바뀜(그 뒤 새 save·reset 요청) | 무시 |
| 3 | BROWSING | **파일 쪽만** 갱신한다(`read_state`, `file_policy`). REFUSED current는 채택하고, CONFLICT는 채택하지 않는다(그림자에 기록). 그림자 (상태, 정책)을 G16 규칙으로 계산한다(generation 비교는 진입 generation). 저장 응답은 그림자 정책을 바꾸지 않는다. notify announce=False |
| 4 | 그 밖, 요청 generation = 현재 generation | G16 규칙 그대로(표시와 알림) |
| 5 | 그 밖, 요청 generation ≠ 현재 generation | 방어 행: 파일 쪽만 갱신하고 표시는 바꾸지 않는다. 정상 구현에서는 도달하지 않는다 |

- 재조회 일정은 #2를 통과한 읽기 결과마다 다시 계산한다(#3·#4·#5 공통).

**문구:** `status_text(current, state, file_policy=None, *, reason=None, retrying=False, source="user", read_state=None)`

- `<run>` = "현재 실행: " + label(current). AUTO의 label은 "AUTO — GPU 우선, CPU 사용 허용"이다.
- NOTE = ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)". current가 AUTO가 아닐 때만 붙는다.

| 상태·조건 | 문장 |
|---|---|
| BROWSING, read_state INVALID(source 무관, R3-03) | `<run>` + " · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE |
| BROWSING, read_state FUTURE_VERSION(source 무관, R3-03) | `<run>` + " · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" + NOTE |
| BROWSING, 그 밖, source user | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| BROWSING, 그 밖, source program | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 있음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: " + label(file_policy) + "). 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 없음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, 그 밖의 reason | 기존 문장 그대로 |
| UNAVAILABLE, retrying | `<run>` + " · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| 그 밖 | 기존 문장 그대로 |

controller가 넘기는 값:
- `reason`: 표시 중인 CONFLICT의 reason
- `retrying`: poller가 켜져 있고 재조회가 예약 중
- `source`: BROWSING의 마지막 browse 출처
- `read_state`: 현재 `read_state`
- 전달 경로는 기존 `PolicyView.text`다.

### 1.9 decisions-r4 조건의 반영 위치

| 조건 | 반영 |
|---|---|
| R3-I1 첫 요청 lock에서 미표시 재조회 채택 revision을 None으로 | §1.3. RR-41 기대 CONFLICT/UNOBSERVED, N1 행 = RR-44, PM-49. PM-42는 RR-36이 검출 |
| R3-I2 lock spy(표지 획득만 셈)와 요청 2회 행 | §3.5 SpyLock 정의. RR-36 spy, RR-45, PM-53 |
| R3-I3 입력 표지 수명 | 단위 2(§10). 표지는 그 키·휠 이벤트를 처리하는 동안만 유효하다 |
| R3-I4 | 수락(r3 그대로) |
| R3-01 :23 교체와 예외 목록 | §1.1 덮기 불변 |
| R3-02 (i) LOADING 중 비훑기 명시 commit 무동작 | §1.7. KC-18, PM-50 |
| R3-03 (i) BROWSING이고 그림자 INVALID면 reset 허용 | §1.7. G16-N reset 12행은 그대로 둔다. KC-19, TX-09·10, PM-51·52 |
| R3-04 명세 정밀도 6건 | 1: §1.7 진입 generation, 2: §1.7 origin, 3: §1.7 닫힌 뒤 무동작, 4: §1.8 #3 notify(announce=False), 5: §10 입력 표지 수명, 6: §1.4 `_Chain` 직접 대입 |
| R3-05 oracle 6건 | 1: RR-36·45 spy, 2: §10 KB-46·Escape의 저장 0 = store save 호출 spy, 3: §10 U 재기대 문장, 4: PM-27 이름 정정과 PM-48 분리(§7), 5: RR-40 fake 시계 주입, 6: X-B1 약 8 s |
| R3-06 자기완결, §2.3 회귀 목록은 단위 1에도 실행 전용 | 이 문서 전체, §6 |

## 2. 작성자 해석(구현 검토자 확인 대상)

| ID | 해석 | 이유 |
|---|---|---|
| I-1 | R3-I1의 "표시"는 #4 행 적용만 뜻한다. revert의 그림자 표시와 BROWSING 문구는 표시로 세지 않는다 | 판정 문구 "(#4)"를 그대로 따른다. 결과는 보수적이다: 그 경우 첫 저장은 CONFLICT/UNOBSERVED로 파일 값을 보이고 쓰기 0이다. 덮기는 생기지 않는다 |
| I-2 | TX-09·10의 문장은 작성자가 정했다 | 판정은 "저장 약속 없음"만 정했다. 두 문장 모두 사실만 말한다 |
| I-3 | REFUSED 채택(C-R3)과 revert의 그림자 CONFLICT 채택도 GUI가 `chain.lock`을 잡는다 | R3-05 1의 "GUI 획득 = 표지 1 + CONFLICT 채택 1"은 RR-36 순서의 계수다. 대기 저장 work가 lock을 쥔 동안 GUI가 짧게 기다릴 수 있는 것은 G16의 CONFLICT 채택과 같은 성질이다(한계 §11) |
| I-4 | `_saved(ticket, result, generation=None)`, `_loaded(generation, ticket, result, adopted=False)` | 기존 UI 시험(closed_window)이 `controller._saved(ticket, result)`를 직접 부른다. 단위 1은 그 파일을 :700 한 줄만 바꿀 수 있어 서명을 호환으로 둔다. generation이 None이면 현재 generation으로 본다 |
| I-5 | 자리 판정을 `path()` 안에서 drive type 판정 뒤, `check_path` 전에 둔다 | 조상이 파일이면 그 아래 구성요소의 lstat이 FileNotFoundError(winerror 3)가 되어 `check_path`가 건너뛴다. 실측했다. 계약의 "비로컬 판정 뒤, 잠금·읽기 전"을 만족한다 |
| I-6 | PM-27은 "status_text가 UNOBSERVED 문장 대신 REVISION 문장을 냄"이다. "대기 저장이 원래 reason 대신 REVISION을 냄"은 PM-48로 나눈다 | R3-05 4. 하나의 변이로 두 위치를 가리킬 수 없다 |
| I-7 | `select(user=True)`는 정책을 먼저 검사한다. 지원하지 않는 정책이면 browse도 commit도 하지 않는다 | G16-N의 `select("AUTO", user=True)`가 저장 요청을 만들지 않아야 한다(분리 호출이면 commit이 현재 값을 저장한다) |
| I-8 | LOADING 중 비훑기 명시 commit은 notify도 하지 않는다 | R3-02 "status unchanged" |

## 3. 공통 모형

### 3.1 ID와 tuple 대응

- 가족마다 축 순서를 고정한다. 행 ID는 `G16B-<가족>-NN`(두 자리)이다.
- 가족 접두: RB, RR, UO, PF, RT, TX, KC. 서로 겹치지 않는다.
- 곱 가족은 `itertools.product`로 행을 만들고, 이름 행은 손 목록으로 붙인다. census 행이 매개변수 ID의 순서와 개수를 손으로 쓴 기대(곱의 크기, `G16B-<가족>-01…NN`)와 대조한다.

### 3.2 fake 시계(RB·RT·PF-16)

- **Tick:** `now = n × 0.01`이다(n = 지금까지의 sleep 호출 수, 곱셈).
  - `sleep(d)`는 `d == 0.01`을 단언하고 n을 1 늘린다.
  - 읽기·잠금 시도·replace는 시계를 움직이지 않는다.
- **산술 확인:** 제품 재시도 패턴을 표준 Python으로 모사해 RB 12칸의 sleep 수를 셌다(제품 미사용). §5.1 표와 같다.
  - 잠금 199 busy 뒤 영구 읽기 실패: 읽기 deadline은 1.99 + 2.0이고, 포기는 n = 399다.

### 3.3 fake io(RB·RT·PF)

- **ScriptIo(PolicyIo 하위):** 실제 TEMP 파일 위에서 일부 OS 단계만 바꾼다.
  - 계수: read, try_lock, open_new, write, fsync, replace, remove, makedirs, lstat
  - replace 시점의 대상 bytes snapshot을 기록한다.
- **"쓰기 0"**은 open_new·replace·remove·makedirs가 모두 0이라는 뜻이다.
- RB의 잠금 fake는 실제 OS 잠금 대신 해제만 하는 표지를 돌려준다(free = 즉시, busy N = None을 N회 뒤 표지, 영구 = 항상 None).

### 3.4 fake store와 controller 장치(RR·UO·KC·X-B3)

- **ScriptedStore(DevicePolicyStore 하위):** `load()`가 손으로 쓴 `PolicyReadResult` 목록을 앞에서부터 돌려준다. 목록 항목이 None이거나 목록이 비면 실제 load를 한다. save·reset은 실제 store다. 호출 이름을 순서대로 기록한다.
- **Manual worker:** 기존 G16 장치다. 시험이 work 실행(worker thread)과 done 전달(GUI thread = 시험 thread)을 따로 진행한다.
- **Views:** notify마다 view를 기록하고, announce=True인 view를 따로 기록한다.
  - **알림 분류(손 집합):** main.py가 긴급 상태 {INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT}를 ASSERTIVE로, 나머지를 POLITE로 낸다.
  - 그래서 controller 행의 "ASSERTIVE 1"은 announce된 view 1개의 상태가 긴급 집합이라는 뜻이고, "POLITE 1"은 그 상태가 RESTORED 또는 SAVED라는 뜻이다.
- **Clock:** 행이 값을 직접 정하는 controller 시계다(`t = 100.0`에서 시작). `monotonic=` keyword로 주입한다.

### 3.5 SpyLock(R3-I2, R3-05 1)

- `_Chain.lock`을 같은 의미의 lock으로 바꾸고, 획득마다 획득한 thread를 기록한다.
- **"표지 획득"은 GUI thread가 요청 호출(`commit`·`select`·`reset`) 안에서 한 획득이다.** 시험은 요청 호출 직전과 직후의 GUI thread 획득 수 차이로 센다. done 전달 안의 CONFLICT 채택 획득은 세지 않는다.
- `_chain` 접근은 시험 seam이다(사적 속성, 행 기대에는 쓰지 않음).

## 4. 가족과 분모(단위 1)

| 가족 | 축·행 | 행 |
|---|---|---:|
| **RB** | 읽기 fault {없음, PermissionError 1회, 199회, 영구} × 잠금 {free, 199 busy 뒤 획득, 영구 busy} = 12(RB-01~12, 읽기 바깥·잠금 안쪽). RB-13 save 사전 관측 PermissionError, RB-14 reset 사전 관측 PermissionError, RB-15 read ValidationError, RB-16 파일 부재 | 16 |
| **RR** | ① 일시 reason {LOCK_TIMEOUT, READ_BUSY} × 재조회 결과 {DEFAULT, RESTORED(GPU), INVALID, FUTURE, 일시 지속, 영구(PATH_UNSAFE)} × 그 사이 선택 {없음, 훑기(AUTO, user)} = 24(RR-01~24). ② 영구 시작 code {PATH_NOT_LOCAL, PATH_NOT_ABSOLUTE, PATH_UNSAFE, LOCATION_UNAVAILABLE, IO_ERROR} × {없음, 훑기} = 10(RR-25~34). ③ RR-35·36. ④ RR-37~40. ⑤ RR-41~43. ⑥ **RR-44(N1, R3-I1)·RR-45(요청 2회, R3-I2)** | 45 |
| **UO** | 현재 파일 {부재, RESTORED 같은 정책, RESTORED 다른 정책, INVALID, FUTURE, PATH_NOT_LOCAL(fake drive)} × 동작 {save, reset_invalid(확인)} = 12. 연쇄 UO-13·14·15 | 15 |
| **PF** | 자리 {LOCALAPPDATA, Recoryn, preferences, 설정 파일 자리(디렉터리), 잠금 자리(디렉터리)} × 동작 {load, save, reset} = 15. PF-16 대조, PF-17 비로컬 | 17 |
| **RT** | replace PermissionError {1회, 199회, 상한 초과} × 기존 파일 {부재, RESTORED} = 6. RT-07 실패 뒤 새 저장, RT-08 비-PermissionError OSError | 8 |
| **TX** | `status_text` 직접: TX-01~03 BROWSING(user) × {AUTO, CPU_ONLY, GPU_ONLY}, TX-04·05 UNOBSERVED × file_policy {있음, 없음}, TX-06·07 UNAVAILABLE × retrying {참, 거짓}, TX-08 BROWSING(program), **TX-09 BROWSING(user)·read_state INVALID, TX-10 BROWSING(program)·read_state FUTURE_VERSION(R3-03)** | 10 |
| **KC** | KC-01~08 진행 중 응답 {초기 load RESTORED, save SAVED, save CONFLICT, save FAILED} × 끝 {commit, revert}. KC-09~17(r3). **KC-18(R3-02)·KC-19(R3-03)** | 19 |
| **합** | | **130** |

- r3 손 계산 124에 decisions-r4가 정한 6행을 더했다: RR-44, RR-45, TX-09, TX-10, KC-18, KC-19
- 가족 안은 곱 전수이고, 가족 사이는 전수라고 주장하지 않는다.
- 단위 2는 63행 예정이다(§10). 합계 예정은 130 + 63 = 193, G16 분모 636 + 193 = 829다. 단위 2가 확정한다.
- **보강 행(분모 밖):** X-B1(실제 시간), X-B3(01b 반례 B 재현형), X-02 재기대

## 5. 행 기대(손 표)

공통으로 쓰는 값이다.

| 이름 | 값 |
|---|---|
| CPU | `"CPU_ONLY"` |
| GPU | `"GPU_ONLY"` |
| FALLBACK | `"GPU_WITH_CPU_FALLBACK_ALLOWED"`(표시 AUTO) |
| v1(p) | `b'{"schema_version":1,"execution_policy":"' + p + b'"}'` |
| r(bytes) | 손 revision |
| NOTE | ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)" |

### 5.1 RB(C-R1, 곱 시계, unit)

- 파일은 실제 TEMP v1(GPU)다(RB-16 제외).
- store는 `DevicePolicyStore(path, io=ScriptIo, monotonic=tick, sleep=tick)`이다.

| 행 | 읽기 fault | 잠금 | 결과(state/reason, policy) | read | try_lock | sleep |
|---|---|---|---|---:|---:|---:|
| RB-01 | 없음 | free | RESTORED, GPU, r(v1 GPU) | 1 | 1 | 0 |
| RB-02 | 없음 | 199 busy | RESTORED | 1 | 200 | 199 |
| RB-03 | 없음 | 영구 busy | UNAVAILABLE/LOCK_TIMEOUT, CPU, None | 0 | 201 | 200 |
| RB-04 | 1회 | free | RESTORED | 2 | 1 | 1 |
| RB-05 | 1회 | 199 busy | RESTORED | 2 | 200 | 200 |
| RB-06 | 1회 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |
| RB-07 | 199회 | free | RESTORED | 200 | 1 | 199 |
| RB-08 | 199회 | 199 busy | **RESTORED**(deadline 둘, PM-25) | 200 | 200 | 398 |
| RB-09 | 199회 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |
| RB-10 | 영구 | free | **UNAVAILABLE/READ_BUSY**, CPU, None | 201 | 1 | 200 |
| RB-11 | 영구 | 199 busy | READ_BUSY | 201 | 200 | 399 |
| RB-12 | 영구 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |

- RB-01~12 모두 쓰기 0이다.
- **RB-13:** `save(GPU, observed_revision=r(v1 GPU))`이고 read가 PermissionError를 낸다. 결과는 FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0이다.
- **RB-14:** `reset_invalid(CPU, observed_revision=r(v1 GPU), confirmed=True)`, 같은 fault다. 결과는 FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0이다.
- **RB-15:** read가 ValidationError를 낸다. 결과는 UNAVAILABLE/PATH_UNSAFE, read 1, sleep 0이다.
- **RB-16:** 파일 부재. 결과는 DEFAULT, CPU, revision "ABSENT", read 1, sleep 0이다.

### 5.2 RR(C-R2, controller 시계, integration)

**장치**
- ScriptedStore, Manual, Views, Clock(t0 = 100.0)
- 따로 적지 않으면 `enable_retry_poll()` 뒤 `start()`다.
- 시작 load(job 0)를 실행·전달한 시각이 t0다.

**시작 결과 처리 직후 공통 기대(일시 시작)**
- 상태 UNAVAILABLE, current CPU
- `next_retry_at() == 105.0`
- 문구 = "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE
- 알림 1(UNAVAILABLE)

**① RR-01~24**
- 진행:
  1. (훑기 행이면 `browse(FALLBACK, source="user")`)
  2. 시계 105.0
  3. `poll_retry()` → True(job 1 제출)
  4. job 1 실행·전달. 재조회 결과는 손 PolicyReadResult다.
- 일시 지속 결과는 시작과 같은 reason이다. 영구 결과는 UNAVAILABLE/PATH_UNSAFE다.
- 모든 행:
  - store 호출은 `["load", "load"]`다(save·reset 0).
  - 시작 뒤 추가 알림은 아래 표의 수다.

| 재조회 결과 | 선택 없음 | 훑기(AUTO, user) |
|---|---|---|
| DEFAULT | 상태 DEFAULT, current CPU, 알림 +0, 예약 None, 문구 "현재 실행: CPU_ONLY · 저장된 설정 없음 · 기본값" + NOTE | 표시 BROWSING, current FALLBACK, 알림 +0, read_state DEFAULT, file_policy None, 예약 None, 문구 T-U(AUTO) |
| RESTORED(GPU) | RESTORED, current GPU, 알림 +1(RESTORED), 예약 None | BROWSING, current FALLBACK, 알림 +0, read_state RESTORED, file_policy GPU, 예약 None, 문구 T-U(AUTO) |
| INVALID | INVALID, CPU, 알림 +1(INVALID), reset_allowed 참, 예약 None | BROWSING, FALLBACK, 알림 +0, read_state INVALID, reset_allowed 참, 예약 None, 문구 T-INV(AUTO) |
| FUTURE | FUTURE_VERSION, CPU, 알림 +1(FUTURE_VERSION), 예약 None | BROWSING, FALLBACK, 알림 +0, read_state FUTURE_VERSION, reset_allowed 거짓, 예약 None, 문구 T-FUT(AUTO) |
| 일시 지속 | UNAVAILABLE, CPU, 알림 +0, 예약 120.0(105 + 15), 문구 retrying | BROWSING, FALLBACK, 알림 +0, read_state UNAVAILABLE, 예약 120.0, 문구 T-U(AUTO) |
| 영구 | UNAVAILABLE, CPU, 알림 +0, 예약 None, 문구 "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함" + NOTE | BROWSING, FALLBACK, 알림 +0, 예약 None, 문구 T-U(AUTO) |

AUTO 문구는 NOTE가 없다.

| 이름 | 문장 |
|---|---|
| T-U(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" |
| T-INV(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 설정 파일 손상" |
| T-FUT(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" |

**② RR-25~34**
- 시작 결과 = UNAVAILABLE/<영구 code>다.
- 기대:
  - `next_retry_at()` None
  - 시계 1100.0에서 `poll_retry()` False
  - store 호출 `["load"]`
  - 문구: 선택 없음이면 꼬리 없는 UNAVAILABLE 문장(위 영구 칸), 훑기면 T-U(AUTO)

**③**
- **RR-35:** 일시 시작(LOCK_TIMEOUT) → 시계 103.0에서 `select(FALLBACK, user=True)` → `next_retry_at()` None → 시계 200.0에서 `poll_retry()` False → store 호출 `["load", "save"]`
  - 실제 파일 부재, save 결과 SAVED
- **RR-36(FIFO):**
  - 실제 파일 v1(GPU), 시작은 손 UNAVAILABLE/LOCK_TIMEOUT이다.
  - 진행:
    1. 시계 105.0, `poll_retry()`(job 1, 미실행)
    2. `select(FALLBACK, user=True)`(job 2)
    3. job 1 실행
    4. job 2 실행
    5. job 1 전달
    6. job 2 전달
  - 기대:
    - job 1 뒤 `chain.revision is None`(채택 0)
    - job 1 전달은 무시된다(notify 0)
    - job 2 결과 CONFLICT/UNOBSERVED, current RESTORED GPU
    - 표시 CONFLICT, 문구 = T-CU(AUTO, GPU), 알림 +1(CONFLICT)
    - 파일 = v1(GPU) bytes(store.save 1, 쓰기 0)
    - **표지 획득 = 1**(요청 호출 1회 동안 GUI 획득 차이)
  - T-CU(AUTO, GPU) = "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다"

**④**
- **RR-37:** 일시 시작(READ_BUSY). 재조회 세 결과 = 일시, 일시, RESTORED(GPU)다.
  - 예약 시각 기대: 105.0, 120.0(105 + 15), 165.0(120 + 45)
  - 각 시각에 시계를 맞추고 poll·실행·전달한다.
  - 마지막에 RESTORED, current GPU, 알림 +1이다.
- **RR-38:** 재조회 세 결과가 모두 일시다.
  - 3차 전달 뒤 `next_retry_at()` None, 시계 1000.0에서 `poll_retry()` False
  - 문구는 꼬리 없는 UNAVAILABLE 문장, store load 4
- **RR-39:** 일시 시작 → 시계 105.0 `poll_retry()`(job 1) → `close()` → job 1 실행 → job 1 전달
  - store 호출 `["load"]`(재조회 I/O 0), close 뒤 notify 0, 알림 +0
- **RR-40:** 실제 `DevicePolicyStore(path, io=영구 PermissionError read, monotonic=tick, sleep=tick)`(R3-05 5)
  - 시작 결과 UNAVAILABLE/READ_BUSY(store sleep 200), t0 = 100.0, `next_retry_at() == 105.0`

**⑤**
- **RR-41(R3-I1 경계):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. job 1 실행. 채택되어 `chain.revision` = r(v1 GPU)가 된다.
    3. 전달 전에 `select(FALLBACK, user=True)`(job 2). 첫 요청이 미표시 채택을 None으로 되돌린다.
    4. job 1 전달(ticket 바뀜, 무시)
    5. job 2 실행·전달
  - 기대: CONFLICT/UNOBSERVED, 표시 CONFLICT, 문구 T-CU(AUTO, GPU), 알림 +1, 파일 = v1(GPU)(쓰기 0)
- **RR-42:** 일시 시작 → `close()` → 시계 105.0 → `poll_retry()` False, 제출 0(jobs 1)
- **RR-43:** `enable_retry_poll()` 없이 시작, 손 UNAVAILABLE/LOCK_TIMEOUT
  - 기대:
    - `next_retry_at()` None, `poll_retry()` False
    - 문구 = 꼬리 없는 UNAVAILABLE 문장
    - 시계 10100.0에서도 `poll_retry()` False, jobs 1

**⑥**
- **RR-44(N1, R3-I1):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. `browse(FALLBACK, source="user")`
    3. job 1 실행(채택) → 전달(#3, 그림자 RESTORED GPU, file_policy GPU, 표시 BROWSING, 알림 +0)
    4. `commit()`(job 2) → 실행 → 전달
  - 기대: CONFLICT/UNOBSERVED, 표시 CONFLICT, 문구 T-CU(AUTO, GPU), 알림 +1, 파일 = v1(GPU)
- **RR-45(R3-I2, 요청 2회):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. `select(FALLBACK, user=True)`(job 2)
    3. `select(CPU, user=True)`(job 3)
    4. job 1~3 순서대로 실행
    5. 순서대로 전달
  - 기대:
    - 표지 획득 = 1(두 요청 호출 동안 GUI 획득 차이의 합)
    - job 2 결과 CONFLICT/UNOBSERVED, job 3 결과 CONFLICT, reason UNOBSERVED(I/O 0, store.save 1)
    - 표시 CONFLICT, 문구 = T-CU(CPU, GPU) = "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다" + NOTE
    - 파일 = v1(GPU)

### 5.3 UO(C-R3, integration)

**UO-01~12**
- 실제 TEMP이고, preferences 디렉터리는 미리 있다.
- 정책은 CPU다. "같은 정책" 파일은 v1(CPU), "다른 정책" 파일은 v1(GPU), INVALID는 `b"{"`, FUTURE는 `b'{"schema_version":2}'`다.
- PATH_NOT_LOCAL은 drive type 4를 주는 fake io다.
- 호출은 `save(CPU, observed_revision=None)`와 `reset_invalid(CPU, observed_revision=None, confirmed=True)`다.

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재 | UO-01: SAVED, 파일 = v1(CPU) | UO-02: CONFLICT/NOT_INVALID, current DEFAULT, 쓰기 0 |
| RESTORED 같은 정책 | UO-03: **CONFLICT/UNOBSERVED**, current RESTORED CPU, 쓰기 0 | UO-04: CONFLICT/NOT_INVALID |
| RESTORED 다른 정책 | UO-05: **CONFLICT/UNOBSERVED**, current RESTORED GPU, 원본 bytes 불변, 쓰기 0 | UO-06: CONFLICT/NOT_INVALID |
| INVALID | UO-07: REFUSED/RESET_REQUIRED, current INVALID | UO-08: **CONFLICT/UNOBSERVED**, current INVALID, 쓰기 0 |
| FUTURE | UO-09: REFUSED/FUTURE_VERSION | UO-10: REFUSED/FUTURE_VERSION |
| PATH_NOT_LOCAL | UO-11: FAILED/PATH_NOT_LOCAL | UO-12: FAILED/PATH_NOT_LOCAL |

- 모든 행에서 파일 bytes는 UO-01을 빼고 원본과 같다. TEMP 잔여도 0이다.

**연쇄 행**
- 공통: ScriptedStore 시작 = 손 UNAVAILABLE/LOCK_TIMEOUT(chain None), poller 꺼짐
- **UO-13:** 파일 v1(GPU)
  1. `select(CPU, user=True)` → 실행·전달
     - 상태 CONFLICT, file_policy GPU, 알림 +1(CONFLICT)
     - 문구 = T-CU(CPU, GPU), 파일 v1(GPU)
  2. `select(CPU, user=True)` → SAVED, 파일 v1(CPU)
- **UO-14:** 파일 v1(GPU)
  1. `select(CPU, user=True)`, `select(FALLBACK, user=True)`(job 1·2)
  2. 둘 다 실행: job 1 CONFLICT/UNOBSERVED, job 2 CONFLICT, reason **UNOBSERVED**, store.save 1
  3. 둘 다 전달
     - 상태 CONFLICT
     - 문구 = T-CU(AUTO, GPU)
     - 파일 v1(GPU)
- **UO-15:** 파일 `b"{"`
  1. `select(GPU, user=True)` → REFUSED/RESET_REQUIRED(current INVALID) → 상태 INVALID, reset_allowed 참
  2. `reset(confirmed=True)` → SAVED, store 호출 = `["load", "save", "reset"]`, CONFLICT 0, 파일 v1(GPU)

### 5.4 PF(C-R4, integration)

- 실제 TEMP다. 각 행 전에 놓은 것의 tree(경로, 종류, bytes)를 기록하고, 뒤에 같은지 대조한다(생성 0, 불변).
- 놓는 것:
  - **LOCALAPPDATA:** appdata 경로가 파일(`b"g16b"`)이다.
  - **Recoryn:** appdata 디렉터리 아래 `Recoryn`이 파일이다.
  - **preferences:** `Recoryn` 아래 `preferences`가 파일이다.
  - **설정 자리:** `preferences/device-policy.json`이 디렉터리다.
  - **잠금 자리:** `preferences/device-policy.lock`이 디렉터리이고, 설정 파일 v1(GPU)도 있다.
- 동작:
  - **load:** controller(start → 실행·전달)로 한다. job 0 결과 = UNAVAILABLE/PATH_UNSAFE, 상태 UNAVAILABLE, 알림 1(UNAVAILABLE)
  - **save:** `save(GPU, observed_revision=None)` → FAILED/PATH_UNSAFE
  - **reset:** `reset_invalid(CPU, observed_revision=None, confirmed=True)` → FAILED/PATH_UNSAFE
- **PF-16:** 모두 부재다.
  - load(Tick·계수 io): DEFAULT, revision "ABSENT", read 1, sleep 0
  - 그 뒤 `save(GPU, observed_revision="ABSENT")`가 디렉터리와 v1(GPU)을 만든다.
- **PF-17:** drive type 4. load = UNAVAILABLE/PATH_NOT_LOCAL, lstat 0

### 5.5 RT(C-R5, integration)

- store는 `DevicePolicyStore(path, io=ScriptIo(replace fault), monotonic=tick, sleep=tick)`다. 잠금은 실제다.
- 기존 파일: 부재는 `save(GPU, observed_revision="ABSENT")`, RESTORED v1(CPU)는 `save(GPU, observed_revision=r(v1 CPU))`다.

| 행 | replace PermissionError | 기존 | 결과 | replace | sleep | 파일 |
|---|---|---|---|---:|---:|---|
| RT-01 | 1회 | 부재 | SAVED | 2 | 1 | v1(GPU) |
| RT-02 | 1회 | RESTORED | SAVED | 2 | 1 | v1(GPU) |
| RT-03 | 199회 | 부재 | SAVED | 200 | 199 | v1(GPU) |
| RT-04 | 199회 | RESTORED | SAVED | 200 | 199 | v1(GPU) |
| RT-05 | 상한 초과(영구) | 부재 | FAILED/WRITE_FAILED | 201 | 200 | 부재, replace 시점 snapshot = 부재 |
| RT-06 | 상한 초과(영구) | RESTORED | FAILED/WRITE_FAILED | 201 | 200 | v1(CPU), replace 시점 snapshot = v1(CPU) |

- 모든 행에서 TEMP 잔여는 0이다.
- **RT-07:** RT-06 뒤 fault를 끄고 새 저장(observed r(v1 CPU))을 한다. SAVED, replace 1, 파일 v1(GPU)
- **RT-08:** replace가 `OSError`(PermissionError 아님)를 낸다. FAILED/WRITE_FAILED, replace 1, sleep 0, 파일 v1(CPU)

### 5.6 TX(C-R8, unit, 손 리터럴)

| 행 | 호출 | 기대 문장 |
|---|---|---|
| TX-01 | `(FALLBACK, "BROWSING", None, reason=None, retrying=False, source="user", read_state=None)` | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" |
| TX-02 | `(CPU, "BROWSING", …, source="user")` | "현재 실행: CPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| TX-03 | `(GPU, "BROWSING", …, source="user")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| TX-04 | `(CPU, "CONFLICT", GPU, reason="UNOBSERVED")` | "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다" + NOTE |
| TX-05 | `(CPU, "CONFLICT", None, reason="UNOBSERVED")` | "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| TX-06 | `(CPU, "UNAVAILABLE", None, retrying=True)` | "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| TX-07 | `(CPU, "UNAVAILABLE", None, retrying=False)` | "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함" + NOTE |
| TX-08 | `(GPU, "BROWSING", None, source="program")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE |
| TX-09 | `(GPU, "BROWSING", None, source="user", read_state="INVALID")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE |
| TX-10 | `(FALLBACK, "BROWSING", None, source="program", read_state="FUTURE_VERSION")` | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" |

- 각 행은 표의 keyword를 모두 넘긴다(적지 않은 keyword는 기본값을 명시해 넘긴다).

### 5.7 KC(C-R6·C-R7, integration, 실제 파일·Manual·Views)

| 행 | 진행 | 기대 |
|---|---|---|
| KC-01 | 파일 v1(FALLBACK). start(LOADING) → `browse(GPU)` → job 0 실행·전달(RESTORED FALLBACK) → `commit()` → job 1 실행·전달 | 훑기 구간: 표시 BROWSING, 알림 0, file_policy FALLBACK, current GPU. 끝: SAVED, current GPU, 알림 [SAVED], 파일 v1(GPU) |
| KC-02 | 같은 진행에서 load 전달 뒤 `revert()` | current FALLBACK, RESTORED, 알림 [RESTORED], jobs 1, 파일 v1(FALLBACK) |
| KC-03 | 파일 v1(CPU). load 실행·전달(알림 [RESTORED]) → `select(GPU, user=True)`(job 1) → `browse(FALLBACK)` → job 1 실행·전달 → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0, file_policy GPU. 끝: SAVED, current FALLBACK, 알림 +1(SAVED), store.save 2, 파일 v1(FALLBACK) |
| KC-04 | KC-03의 job 1 전달 뒤 `revert()` | current GPU, SAVED, 알림 +0, 파일 v1(GPU) |
| KC-05 | 파일 v1(CPU). load → `select(GPU, user=True)`(job 1) → 다른 writer `save(FALLBACK, observed_revision=r(v1 CPU))` → `browse(CPU)` → job 1 실행·전달(CONFLICT/REVISION) → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0, file_policy FALLBACK. job 2 결과 CONFLICT/REVISION(store.save 1). 끝: CONFLICT, 알림 +1(CONFLICT), `chain.revision == r(v1 FALLBACK)`, 파일 v1(FALLBACK) |
| KC-06 | KC-05의 job 1 전달 뒤 `revert()` → `commit()`(job 2) → 실행·전달 | revert: CONFLICT, current GPU, 알림 +1(CONFLICT), `chain.revision == r(v1 FALLBACK)`. 끝: SAVED, 파일 v1(GPU) |
| KC-07 | 파일 v1(CPU), store io의 fsync가 1회 실패. load → `select(GPU, user=True)`(job 1) → `browse(FALLBACK)` → job 1 실행·전달(FAILED) → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0. 끝: SAVED, store.save 2, 파일 v1(FALLBACK) |
| KC-08 | KC-07의 job 1 전달 뒤 `revert()` | SAVE_FAILED, current GPU, 알림 +1(SAVE_FAILED), 파일 v1(CPU) |
| KC-09 | 파일 v1(CPU). load → `browse(GPU)` → `revert()` | current CPU, RESTORED, 알림 +0(시작 1 그대로), jobs 1, `_generation` = browse 전 값 |
| KC-10 | 파일 v1(CPU). load → `commit()` | jobs 2, SAVED, 알림 +1(SAVED), 파일 v1(CPU), 파일 (ino, mtime_ns) 불변 |
| KC-11 | 파일 v1(FALLBACK). start → `browse(GPU)` → `revert()` → job 0 실행·전달 | revert 직후: LOADING, current CPU, 알림 0. 끝: RESTORED, current FALLBACK, 알림 [RESTORED] |
| KC-12 | 파일 v1(GPU). load → `select(FALLBACK, user=True)`(job 1) → `browse(CPU)` → `revert()` → job 1 실행·전달 | revert 직후: current FALLBACK, SAVING, 알림 +0. 끝: SAVED, current FALLBACK, 알림 +1(SAVED), 파일 v1(FALLBACK) |
| KC-13 | ScriptedStore 시작 손 UNAVAILABLE/LOCK_TIMEOUT, 파일 v1(FALLBACK), poller. t0 = 100.0, 시계 105.0 `poll_retry()`(job 1) → `browse(GPU)` → `revert()` → job 1 실행·전달 | RESTORED, current FALLBACK, 알림 +1(RESTORED) |
| KC-14 | store None. `start()` → `browse(GPU)` → `commit()` → `revert()` → `browse(FALLBACK)` → `commit(implicit=True)` | 상태 내내 NO_STORE, current FALLBACK, submit 0, 문구 "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 이 창은 설정을 저장하지 않음" |
| KC-15 | 파일 v1(GPU). load → `commit(implicit=True)` | jobs 1, RESTORED, 알림 +0, notify +0 |
| KC-16 | 파일 v1(CPU). load → `browse(GPU, source="program")` → `commit(implicit=True)` → `commit()` → 실행·전달 | 암묵 commit 뒤: jobs 1, BROWSING, 문구 "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE. 끝: SAVED, 파일 v1(GPU) |
| KC-17 | 파일 v1(GPU). load → `revert()` | current GPU, RESTORED, `_generation` 불변, 알림 +0, notify +0 |
| KC-18 | 파일 v1(GPU). start(LOADING) → `commit()` → job 0 실행·전달 | commit 뒤: jobs 1, LOADING, notify +0. 끝: RESTORED, current GPU, 알림 [RESTORED], 파일 v1(GPU)(쓰기 0) |
| KC-19 | 파일 `b"{"`. load(INVALID, reset_allowed 참) → `browse(GPU)` → `reset(confirmed=True)`(job 1) → 실행·전달 | browse 뒤: BROWSING, reset_allowed 참, 문구 "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE. reset 뒤 SAVING. 끝: SAVED, current GPU, store 호출에 reset 1, 파일 v1(GPU) |

- browse의 source는 따로 적지 않으면 user다.
- "알림 [X]"는 그 행에서 announce된 view 상태 목록이다. "+n"은 앞 단계 대비 증가다.

### 5.8 보강 행(분모 밖)

- **X-B1(integration, 실제 시간, Windows):**
  - 자식 프로세스가 `CreateFileW(share 0)`으로 설정 파일을 연다.
  - (a) 1.0 s 보유 중의 `load()`는 상한 재시도 안에 RESTORED(GPU)가 된다(sleep 1회 이상).
  - (b) 3.0 s 보유 중에는 controller(poller, 실제 시계)의 시작 load가 READ_BUSY가 되고, 그 뒤 예약 시각(t0 + 5 s)까지 기다린 재조회가 RESTORED가 된다.
  - 1회 실행이고 약 8 s다.
- **X-B3(integration):**
  - ScriptedStore 시작 = 손 UNAVAILABLE/LOCK_TIMEOUT
  - 다른 writer가 부재 파일에 FALLBACK을 저장한다(observed "ABSENT").
  - `select(CPU, user=True)` → CONFLICT(UNOBSERVED), 파일 v1(FALLBACK)
  - 다시 `select(CPU, user=True)` → SAVED, 파일 v1(CPU)
- **X-02 재기대(integration 304~320):** 프로그램 선택 뒤 늦은 load
  - 상태 RESTORED → **BROWSING**
  - current FALLBACK, file_policy GPU, 저장 0은 그대로다.
  - 문구는 TX-08 형(AUTO, program) "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다"이다.

## 6. 다시 기대를 쓰는 기존 행과 회귀 대상(새 분모 아님)

| 위치 | 바꾸는 것 |
|---|---|
| integration :285(R other_process_changed의 다른 앱 저장) | `observed_revision=DevicePolicyStore(path).load().revision`. 행 의도 유지 |
| integration :372(X-04 해제 뒤 저장) | 같은 방식 |
| integration :498·:506(X-09) | 같은 방식 |
| integration :521(X-10 다른 앱 저장) | 같은 방식 |
| ui :700(U CONFLICT 수립) | 같은 방식 |
| integration :611 | 영향 없음(FUTURE는 미관측이어도 REFUSED) |
| X-02 | §5.8 |

- **회귀 목록(단위 1에서 실행만, R3-06):**
  - G16 3파일 전체
  - `tests/ui`의 정책 사용 모듈: `test_resource_policy_ui.py`, `test_gpu_runtime_ui.py`(`setCurrentText` 14곳)
  - `tests/integration/test_resource_policy.py`(:181 `setCurrentText` → program browse)
  - `tests/integration/test_deletion_history_authority.py`(:681·:738 MainWindow에 store 전달)

## 7. 필수 변이와 검출 행(단위 1)

| ID | 주입 | 검출 행 |
|---|---|---|
| PM-01 | 읽기 재시도 제거 | RB-04·05·07·08 |
| PM-02a | 부재 결과(read None)도 재시도 | RB-16, PF-16 |
| PM-02b | ValidationError도 재시도 | RB-15 |
| PM-03 | READ_BUSY 대신 IO_ERROR | RB-10·11, RR-40 |
| PM-04 | 재조회 일정 제거 | RR ① 24행, RR-37·38 |
| PM-05 | 영구 code도 재조회 | RR ② 10행 |
| PM-06 | 늦은 복원이 generation·BROWSING 무시 | RR ① RESTORED×훑기 2행, KC-01·02 |
| PM-07 | 재조회가 저장 요청 | RR ① 전 행(store save 0) |
| PM-08 | 미관측 비교 복귀(BASE) | UO-03·05·08·13 |
| PM-09 | 미관측이면 부재도 CONFLICT | UO-01 |
| PM-10 | 미관측에서도 멱등 생략 | UO-03 |
| PM-11 | 자리 검사 제거 | PF 15행 |
| PM-12 | replace 재시도 제거 | RT-01~04 |
| PM-13 | replace 재시도를 모든 OSError에 | RT-08 |
| PM-20 | 저장 요청 뒤에도 재조회 | RR-35 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | KC-01·03·05·07(훑기 구간), RR ① 훑기×RESTORED 2행 |
| PM-23 | REFUSED current 미채택 | UO-15 |
| PM-24 | LOCALAPPDATA·잠금 자리 검사 누락 | PF LOCALAPPDATA 3·잠금 3행 |
| PM-25 | 잠금·읽기 deadline 공유 | RB-08 |
| PM-27 | status_text가 UNOBSERVED 문장 대신 REVISION 문장(I-6) | TX-04·05, UO-13·14, RR-36·41·44·45 |
| PM-28 | 닫힌 뒤 대기 재조회 work가 I/O | RR-39 |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | KC-06·08 |
| PM-37 | revert가 진입 generation을 되돌리지 않음 | KC-11·12·13 |
| PM-38 | BROWSING 중 CONFLICT를 즉시 채택 | KC-05 |
| PM-40 | 암묵 commit이 BROWSING·source 조건 무시 | KC-15·16 |
| PM-41 | poller 없이 일정·꼬리 | RR-43 |
| PM-42 | 재조회 work가 요청 표지 무시 | RR-36 |
| **PM-48** | 대기 저장이 원래 reason 대신 REVISION을 냄(I-6) | UO-14, RR-45 |
| **PM-49** | 첫 요청이 미표시 재조회 채택을 None으로 되돌리지 않음(R3-I1) | RR-41·44 |
| **PM-50** | LOADING 중 비훑기 명시 commit이 저장(R3-02) | KC-18 |
| **PM-51** | BROWSING·그림자 INVALID의 reset 거부(R3-03) | KC-19, G16-N reset 12행 |
| **PM-52** | BROWSING INVALID·FUTURE 문구가 저장을 약속(R3-03) | TX-09·10, RR ① 훑기×{INVALID, FUTURE} 4행 |
| **PM-53** | 요청마다 표지 lock 획득(R3-I2) | RR-45 |

- **필수 합계: 단위 1 33개.** r3의 27개에 decisions-r4와 R3-05에서 나온 6개(PM-48~53)를 더했다.
- **PM-21(재조회 채택이 conflicted 무시)은 도달 불가 방어로 등가 선언한다(r3, R2-02 판정).** white-box 단언을 두지 않는다.
- **선택 변이(실행한다):**

| ID | 주입 | 검출 행 |
|---|---|---|
| PM-44 | revert가 그림자 CONFLICT를 채택하지 않음 | KC-06 |
| PM-45 | 비BROWSING revert가 origin 복귀 | KC-17 |
| PM-46 | NO_STORE가 BROWSING 진입 | KC-14 |
| PM-47 | program BROWSING이 user 문구 | TX-08, KC-16 |

- **판정:** 변이는 정확 tree 사본에서 하나씩 적용한다. 대상 노드 실행이 failed > 0, error 0, 검출 행 포함일 때 KILLED다. 적용 실패나 수집 오류는 INVALID다.
- **기존 G16 변이 M01~M19·GM1~GM10의 회귀 재실행은 HEAVY 요청으로 root가 정한다.**

## 8. BASE FAIL 손 예상(착수 때 실측)

| 가족 | 예상 BASE FAIL | 근거 |
|---|---:|---|
| RB | 6 | 읽기 fault {1회, 199회, 영구} × 잠금 {free, 199 busy}. BASE는 PermissionError를 IO_ERROR로 낸다 |
| RR | 45 | 활성화·일정·훑기 API가 없다 |
| UO | 5 | UO-03·05·08·13·14. UO-15는 BASE도 PASS할 수 있다(BASE `reset_invalid(None)`가 비교 없이 진행) |
| PF | 15 | BASE는 자리 검사가 없다(조상 파일 → DEFAULT 또는 IO_ERROR, 설정 디렉터리 → IO_ERROR, 잠금 디렉터리 → LOCK_TIMEOUT 2 s). PF-16·17은 PASS |
| RT | 0 | BASE에 replace 재시도가 있다 |
| TX | 10 | 새 keyword |
| KC | 19 | 새 API |
| 합 | **100** | |

- X-02 재기대, X-B1, X-B3도 BASE에서 FAIL 예상이다. 01b로 고친 6곳은 BASE에서도 PASS다.

## 9. 배치·시간·게이트

| 파일 | 새 행 |
|---|---|
| `tests/unit/test_device_policy.py` | RB 16, TX 10, census |
| `tests/integration/test_device_policy.py` | RR 45, UO 15, PF 17, RT 8, KC 19, X-B1·X-B3, X-02 재기대, 01b 5곳, census |
| `tests/ui/test_device_policy_ui.py` | :700 한 줄(01b) |

- **시간:** BASE의 G16 3파일 시간을 착수 첫 실행에서 잰다. 목표는 단위 1 새 행 + 10 s 안이다. 실제 시간 행은 X-B1 하나(약 8 s)다.
- **게이트:**
  - 이 문서 봉인 → 코드
  - BASE FAIL 실측 → 후보 PASS
  - 새 행 LF 3회·CRLF 1회
  - 필수 변이 33 전수와 선택 4
  - G16 3파일과 §6 회귀 목록
  - 정적 3종(ruff check, ruff format --check, mypy)
  - 정확 tree CRLF 전체 회귀 + coverage 7종은 HEAVY(root)

## 10. 단위 2 예정(자기완결용 사본, 단위 2가 확정)

- **파일:** `src/recoryn/ui/main.py`의 정책 블록 배선만, `tests/ui/test_device_policy_ui.py`, g16 문서. GS-P01c 공개와 G-P16b-1 공개 뒤다.
- **C-W1 재조회 타이머:**
  - `start()` 전에 `enable_retry_poll()`을 부르고 single-shot QTimer 하나를 둔다.
  - 매 notify 뒤 다시 건다. `next_retry_at()`이 None이면 멈추고, 아니면 max(0, 예약 − controller 시계 현재)로 건다.
  - 만료 때 `poll_retry()`를 부른다.
  - closeEvent의 busy 검사 뒤 멈추고 다시 걸지 않는다(PM-19). `_tick`에는 넣지 않는다.
- **C-W2 입력 분류:**
  - Enter·Return → `commit()`. Escape(목록 닫힘) → `revert()`
  - 닫힌 상태의 탐색 키·휠·타입어헤드 → 사용자 입력 표지. 그 뒤의 `currentIndexChanged`는 `browse(source="user")`다.
    - **R3-I3: 표지는 그 키·휠 이벤트를 처리하는 동안만 유효하다.**
  - 표지 없는 `currentIndexChanged`(복원 guard 밖) → `browse(source="program")`
  - 목록에서 온 `activated` → `commit()`. 닫힌 키·휠에서 온 `activated`는 무시한다.
  - focusOutEvent 이유 Tab·Backtab·Mouse·Shortcut → `commit(implicit=True)`. 그 밖의 이유는 무시한다.
- **C-W3 닫기:** `if self.busy: return` → `policy.commit(implicit=True)` → 재조회 타이머 정지 → `policy.close()`
  - 닫기 지연 상한 = 시작된 work 1개 + 대기 저장 work 수 × 약 4 s. 대기 저장을 합치지 않는다.
- **C-W4:** 기존 `_show_policy`가 표시와 알림을 한다. BROWSING은 알림 0이다.
- **가족(r3):**

| 가족 | 행 | 내용 |
|---|---:|---|
| KB | 47 | 훑기 입력 {↓, End, 휠, 타입어헤드} × 끝 {없음, Enter, 목록, Tab, Backtab, 마우스, 단축키, Escape, 창 닫기} 36. 연쇄 2, Enter만 1, busy 닫기 1, 비확정 초점 {Popup, ActiveWindow} 2, 훑기 없는 {Backtab, 마우스, 단축키, 닫기} 4, 프로그램 선택 뒤 닫기 1 |
| RG | 8 | Qt 신호 사실(닫힌 ↓·휠·Alt+↓·클릭의 `activated`, 닫힌 Enter의 `activated` 0, Space·F4 목록 열림, FocusOut 이유 Tab·Backtab·Mouse·Shortcut, Popup·ActiveWindow) |
| RW | 8 | 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기}. controller 시계를 창 생성 전에 `partial(PolicyController, monotonic=fake)`로 주입한다 |

- **R3-05 2:** KB-46(닫기)과 Escape 행의 "저장 0"은 store save 호출 수(spy)로 정의한다. 파일 bytes만으로는 같은 bytes 멱등 저장 변이를 구별하지 못한다.
- **R3-05 3:** U 재기대 문장. 실제 ↓ → 저장 0·BROWSING. 이어 Enter → 저장 1. 알림은 SAVED면 POLITE 1이다. INVALID·FUTURE·SAVE_FAILED이면 REFUSED·FAILED 응답이고 ASSERTIVE 1이다.
- **필수 변이(단위 2, 11):** PM-14, 15, 16, 17, 18, 19, 26, 30, 31, 39, 43
- **보강:** X-B2(창 닫기 뒤 재조회 타이머 0, 시작된 재조회 응답 무시)

## 11. 한계

- Windows에서 PermissionError의 공유 위반과 ACL 거부를 구별하지 않는다. ACL 거부 파일은 READ_BUSY로 보이고, 재조회 3회 뒤 멈춘다.
- **I-1 결과:** 재조회 결과가 훑는 중에 도착해 그림자로만 반영되면, revert로 본 뒤라도 첫 저장은 CONFLICT/UNOBSERVED가 된다. 사용자는 한 번 더 선택해야 한다(덮기 0).
- **I-3:** GUI가 REFUSED·CONFLICT 채택 때 `chain.lock`을 잡는다. 대기 저장 work가 store I/O 중이면 그 work가 끝날 때까지 기다릴 수 있다. G16의 CONFLICT 채택과 같은 성질이며, 상한은 work 1개 약 4 s다.
- Qt 신호 사실은 단위 2의 RG에서 실측한다.
- 전원 장애 내구성은 주장하지 않는다.
