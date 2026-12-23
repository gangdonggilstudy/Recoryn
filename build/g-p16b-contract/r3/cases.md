# G-P16b 경우의 수 r3 — 입력 분할·분모·독립 oracle·변이

- **상태:** DRAFT r3. 계약 `contract.md`(r3) C-R1~C-R8·C-W1~C-W4와 decisions-r3에 맞춘다. r2(`../r2/cases.md` `fa937897…`)를 대체한다.
- **기준:** main 8e4e533. G16 기존 분모는 636이다.
- **원칙:** 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 계산하지 않는다.

## 1. 공통 모형

### 1.1 ID와 tuple 대응

- 가족마다 축 순서를 아래 표대로 고정한다. 행 ID는 곱 순서에 따라 `G16B-<가족>-NN`이다.
- 가족 접두는 서로 겹치지 않는다: RB, RR, UO, PF, RT, TX, **KC**(r2의 KB-C, R2-10), KB, RG, RW
- 시험은 손으로 쓴 (ID, tuple) 목록을 두고, census 행이 수집된 매개변수와 이 목록이 순서까지 같은지 단언한다.

### 1.2 fake 시계·io(RB·RT·RR·KC, R2-05)

- **시계:** fake monotonic은 `now = n × 0.01`이다(n = 지금까지의 sleep 호출 수, **곱셈**이며 누적 덧셈이 아니다).
  - `sleep(d)`는 d == 0.01을 단언하고 n을 1 늘린다.
  - 읽기·잠금 시도·replace는 시계를 움직이지 않는다.
- **산술 확인:** 제품 재시도 패턴(시도 → 실패 → `now >= deadline`이면 포기 → sleep)을 표준 Python으로 모사해 이 모형의 sleep 수를 확인했다(제품 미사용). 결과는 아래 RB 표와 같다.
  - 잠금 199 busy 뒤 영구 읽기 실패: 읽기 deadline은 1.99 + 2.0이고, 포기는 n = 399다. 399 × 0.01 = 3.99 ≥ 3.99
  - 덧셈 모형이면 이 값이 400이 된다(검토 R2-05).
- **RR·KC 시계:** controller에 `monotonic=` keyword로 주입한다. 행은 값을 직접 정한다(예: t0 = 100.0).
- **fake io:** 호출마다 계수(read, try_lock, open_new, write, fsync, replace, remove, makedirs, lstat)와 replace 시점의 대상 bytes snapshot을 기록한다.
  - "쓰기 0"은 open_new·replace·remove·makedirs가 모두 0이라는 뜻이다.
- **fake submit:** controller 행은 수동 FIFO 큐를 쓴다. 시험이 work 실행과 done 전달을 **따로** 진행한다. 그래야 R2-02의 순서(work 실행과 GUI 전달 사이의 요청)를 결정적으로 만든다.

### 1.3 RV-02와 U 행 감사(GD-P16b-08, R2-10)

- 단위 2의 KB·RG·RW·X-B2 행은 **행마다 새 Library·새 창**으로 시작한다. `timer.stop()`과 settle 뒤 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
- RR·KC는 controller 단위(fake submit·시계)라 창이 없다.
- 다시 기대를 쓰는 U 45행은 module 창 `UEnv`를 쓴다.
  - 지금의 `audit()`는 `SEnv`의 메서드다(ui:264-275). 그래서 단위 2에서 그 점검을 module 함수 `audit_window(window)`로 옮긴다. SEnv는 그 함수를 부르게 바꾸고, U 행은 행 시작마다 그 함수를 부른다.
  - 시험 파일 안의 리팩터이며 기대는 바뀌지 않는다.

## 2. 새 가족과 분모

### 2.1 단위 1(controller·store)

| 가족 | 축·행 | 행 |
|---|---|---:|
| **RB** | 읽기 fault {없음, PermissionError 1회, 199회, 영구} × 잠금 {비어 있음, 199회 busy 뒤 획득, 영구 busy} = 12. RB-13·14: save·reset 사전 관측의 PermissionError(재시도 0 → FAILED/IO_ERROR). **RB-15(R2-05):** fake io read가 ValidationError → load UNAVAILABLE/PATH_UNSAFE, read 1, sleep 0. **RB-16(R2-05):** 파일 부재 → DEFAULT, read 1, sleep 0 | 16 |
| **RR** | 아래 다섯 묶음. 모든 행은 따로 적지 않으면 `enable_retry_poll()`을 부른 뒤 시작한다 | 43 |
| | ① 일시 reason {LOCK_TIMEOUT, READ_BUSY} × 재조회 결과 {DEFAULT, RESTORED(GPU_ONLY), INVALID, FUTURE, 일시 지속, 영구(PATH_UNSAFE)} × 그 사이 선택 {없음, 훑기(AUTO, user)} = 24(RR-01~24) | |
| | ② 영구 시작 code {PATH_NOT_LOCAL, PATH_NOT_ABSOLUTE, PATH_UNSAFE, LOCATION_UNAVAILABLE, IO_ERROR} × {없음, 훑기} = 10(RR-25~34) | |
| | ③ 요청과 재조회: RR-35(1차 예약 전 확정 → 일정 취소). **RR-36(R2-02 FIFO로 다시 씀):** 재조회 제출(work 미실행) → 사용자 확정(표지 세움) → 재조회 work 실행(채택 0) → save1 실행 → CONFLICT/UNOBSERVED | |
| | ④ 일정·닫힘·실제 store: RR-37(3차 성공), RR-38(3회 실패 뒤 정지). **RR-39(R2-05 재정의):** `poll_retry()` 제출 → `close()` → work 실행 → store.load 0. RR-40(실제 store + fake io 영구 PermissionError → READ_BUSY → t0 + 5 예약) | |
| | ⑤ 새 행: **RR-41(경계 R3-I1):** 재조회 work 실행(채택) → 전달 전에 사용자 확정 → 재조회 전달(ticket 바뀜, 무시) → save1 → SAVED. **RR-42:** `close()` 뒤 예약 시각 → `poll_retry()` False, 제출 0(r2의 RR-39 내용). **RR-43(R2-08):** poller 꺼짐 + LOCK_TIMEOUT → `next_retry_at()` None, `poll_retry()` False, 문구에 꼬리 없음 | |
| **UO** | 현재 파일 {부재, RESTORED 같은 정책, RESTORED 다른 정책, INVALID, FUTURE, PATH_NOT_LOCAL(fake drive)} × 동작 {save, reset_invalid(확인)} = 12. 연쇄 3: UO-13, UO-14, UO-15(r2와 같음) | 15 |
| **PF** | 자리 5 × {load, save, reset} = 15. PF-16 대조(모두 부재 → DEFAULT, **load의 read 1·sleep 0**, 그 뒤 save가 생성). PF-17 비로컬(PATH_NOT_LOCAL, lstat 0) | 17 |
| **RT** | replace PermissionError {1회, 199회, 상한 초과} × 기존 파일 {부재, RESTORED} = 6, 실패 뒤 새 저장 1, 비-PermissionError OSError 1 | 8 |
| **TX** | `status_text` 직접. BROWSING × {AUTO, CPU_ONLY, GPU_ONLY}(source user) = 3, **TX-08 BROWSING source program(R2-07)**, UNOBSERVED × file_policy {있음, 없음} = 2, UNAVAILABLE × retrying {참, 거짓} = 2 | 8 |
| **KC** | 진행 중 응답 {초기 load RESTORED, save SAVED, save CONFLICT, save FAILED} × 끝 {commit, revert} = 8(KC-01~08). KC-09 응답 없이 revert. KC-10 훑기 없는 commit. **KC-11~13(R2-01):** revert 뒤 도착 {load RESTORED, save SAVED, 재조회 RESTORED}. **KC-14(R2-07):** NO_STORE의 browse·commit·revert. **KC-15(R2-04):** 비BROWSING 암묵 commit. **KC-16(R2-07):** program browse 뒤 암묵 commit. **KC-17(R2-09):** 비BROWSING revert | 17 |
| **단위 1 합** | | **124** |

### 2.2 단위 2(실제 창·키 이벤트)

| 가족 | 축·행 | 행 |
|---|---|---:|
| **KB** | 훑기 입력 {↓, End, 휠, 타입어헤드} × 끝 {없음, Enter, 목록(Alt+↓·Enter), Tab, Backtab, 마우스 초점 이동, 단축키 초점 이동, Escape, 창 닫기} = 36(KB-01~36). KB-37·38 연쇄. KB-39 Enter만. KB-40 busy 중 닫기. KB-41·42 비확정 초점 이동 {Popup, ActiveWindow}. **KB-43~46(R2-04):** 훑기 없이 {Backtab, 마우스, 단축키, 창 닫기} → 저장 0. **KB-47(R2-07):** 프로그램 선택(`setCurrentText`) 뒤 창 닫기 → 저장 0 | 47 |
| **RG** | Qt 사실(신호·이벤트 spy): RG-01 닫힌 ↓ → `activated` 1, RG-02 휠 → `activated` 여부, RG-03 Alt+↓ 목록 Enter → `activated` 1, RG-04 목록 클릭 → `activated` 1, RG-05 닫힌 Enter → `activated` 0, RG-06 Space·F4 → 목록 열림. **RG-07(R2-10):** Tab·Backtab·마우스·단축키 초점 이동의 `focusOutEvent` reason이 각각 Tab·Backtab·Mouse·Shortcut이다. **RG-08(R2-10):** 목록 열기와 창 비활성화의 reason이 Popup·ActiveWindow이거나 FocusOut이 없다 | 8 |
| **RW** | 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기} = 8. 시계는 fake다(아래 RW 절) | 8 |
| **단위 2 합** | | **63** |

**합계:** 새 행 124 + 63 = **187**이고, G16 분모는 636 + 187 = **823**이다. 가족 안은 곱 전수이고, 가족 사이는 전수라고 주장하지 않는다.

### 2.3 다시 기대를 쓰는 기존 행과 회귀 대상(새 분모 아님)

| 단위 | 행·위치 | 바뀌는 기대 또는 확인할 것 |
|---|---|---|
| 1 | integration 285·372·498·506·521, ui 700 | 미관측 맹목 저장 대신 명시 관측 revision 또는 ABSENT를 넘긴다(행 의도 유지) |
| 1 | X-02(integration 304~318) | 프로그램 선택 뒤 늦은 load: 상태 RESTORED → **BROWSING**(R2-I1 수락). current FALLBACK, file_policy GPU, 저장 0은 그대로. 문구는 TX-08 형이다 |
| 2 | U Arrow 18 ∪ poll new 36 = 45행 | 실제 ↓ → 저장 0·BROWSING, 이어 Enter → 저장 1·SAVED 알림 1. 행마다 `audit_window` |
| 2 | X-01 | ↓ 뒤 Enter로 저장 |
| 2 | 회귀(R2-10 정정) | 아래 목록 |

- **회귀 목록:**
  - `tests/ui`의 정책 사용 모듈: resource_policy·gpu_runtime, `setCurrentText` 14곳
  - **`tests/integration/test_resource_policy.py:181`**(`window.device_policy.setCurrentText(policy)` → 이제 program browse. 요청 정책은 즉시 적용되고 저장은 0)
  - **`tests/integration/test_deletion_history_authority.py:681`·`:738`**(MainWindow에 `DevicePolicyStore`를 넘긴다. 생성자·start 경로 회귀)

### 2.4 X-B 행(r1 정의를 옮김, R2-10)

- **X-B1(integration, 실제 시간):** 실제 자식 프로세스가 설정 파일을 공유 없이 1.0 s 연다. load가 상한 재시도 안에 RESTORED가 된다. 3.0 s 보유이면 READ_BUSY 뒤 재조회(5 s)에서 RESTORED가 된다. 1회 실행이다.
- **X-B2(ui):** 창 닫기 뒤 재조회 타이머가 0이다. 시작된 재조회 응답은 무시한다.
- **X-B3(integration):** 01b 반례 B 재현형이다. UNAVAILABLE 중 다른 writer가 AUTO를 저장하고 사용자가 CPU_ONLY를 고르면 CONFLICT다. 파일은 AUTO bytes이고, 다시 고르면 SAVED다.
- X-B는 보강 행이며 분모 187에 넣지 않는다(r1·r2와 같음).

## 3. 행 기대(손 표)

### RB(C-R1, 곱 모형 §1.2)

| 읽기 fault \\ 잠금 | 비어 있음 | 199 busy 뒤 획득 | 영구 busy |
|---|---|---|---|
| 없음 | RESTORED, read 1, sleep 0 | RESTORED, sleep 199 | UNAVAILABLE/LOCK_TIMEOUT, read 0, sleep 200 |
| 1회 | RESTORED, read 2, sleep 1 | RESTORED, sleep 200 | LOCK_TIMEOUT, read 0, sleep 200 |
| 199회 | RESTORED, read 200, sleep 199 | **RESTORED, sleep 398**(deadline 둘, PM-25) | LOCK_TIMEOUT, read 0, sleep 200 |
| 영구 | **UNAVAILABLE/READ_BUSY**, sleep 200 | READ_BUSY, sleep 399 | LOCK_TIMEOUT, read 0, sleep 200 |

- fixture 파일은 v1 GPU_ONLY이고 revision은 손 계산 `sha256:size`다. 모든 행에서 쓰기 계수는 0이다.
- 영구 busy 열은 읽기에 닿지 않는다(read 0).
- RB-13·14: FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0
- RB-15: UNAVAILABLE/PATH_UNSAFE, read 1, sleep 0
- RB-16: DEFAULT, revision ABSENT, read 1, sleep 0

### RR(C-R2, 손 시계표)

- t0 = 시작 load 결과를 처리한 시각이다. 예약 시각은 t0 + 5, (1차 처리 + 15), (2차 처리 + 45)다.
- **①·②:** r2와 같다.
  - ① 선택 없음:
    - RESTORED → GPU_ONLY·RESTORED·POLITE 1
    - DEFAULT → 알림 0
    - INVALID·FUTURE → ASSERTIVE 1
    - 일시 지속 → 다음 예약, 꼬리 " · 잠시 뒤 다시 확인합니다"
    - 영구 → 정지, 꼬리 없음
  - ① 훑기: 표시 BROWSING, current AUTO, 알림 0. 파일 쪽만 반영한다.
  - ②: 재조회 0회, 예약 None, 꼬리 없음
- **RR-36(FIFO):**
  - 기대:
    - 재조회 work의 채택 0(`chain.revision is None`)
    - 그 전달은 ticket이 바뀌어 무시된다
    - save1 → CONFLICT/UNOBSERVED, current X(GPU_ONLY)
    - 표시 CONFLICT, 문구 = TX-04, ASSERTIVE 1
    - 파일 = X bytes(쓰기 0)
  - 표지를 세울 때 GUI의 `chain.lock` 획득은 첫 요청 1회뿐이다(lock spy 계수).
- **RR-41(경계 R3-I1):** 기대는 save1 → SAVED(AUTO), 파일 = AUTO v1이다. G16 시작 load와 같은 의미이고, root가 해석을 바꾸면 CONFLICT/UNOBSERVED로 바뀐다.
- **RR-39:** 기대는 store.load 0, 전달 무시, 알림 0이다.
- **RR-42:** 기대는 `poll_retry()` False, 제출 0이다.
- **RR-43:**
  - `next_retry_at()` None, `poll_retry()` False
  - 문구는 기존 UNAVAILABLE 문장(꼬리 없음) 손 리터럴
  - 시계를 크게 움직여도 제출 0
- **모든 행:** store.save·reset 0(RR-36·41의 사용자 확정 제외), AI spy 0

### UO(C-R3)

r2 표와 같다.

- **BASE FAIL(손 예상, R2-05 정정): 5행.**
  - RESTORED 같은 정책 save, RESTORED 다른 정책 save, INVALID reset, UO-13, UO-14
  - UO-15는 BASE에서도 PASS할 수 있다. BASE는 REFUSED current를 채택하지 않지만, BASE `reset_invalid(None)`가 비교 없이 진행해 SAVED가 되기 때문이다. UO-15는 r3 규칙의 회귀 방어 행이다.

### PF(C-R4)

- 15행: load → UNAVAILABLE/PATH_UNSAFE·ASSERTIVE 1, save·reset → FAILED/PATH_UNSAFE. 생성 0이고, 놓인 파일·디렉터리 bytes·목록은 불변이다.
- PF-16: DEFAULT, load read 1, sleep 0. 그 뒤 save가 디렉터리와 v1을 만든다.
- PF-17: PATH_NOT_LOCAL, lstat 0

### RT(C-R5)

r2와 같다. 곱 모형으로 1회 → sleep 1, 199회 → sleep 199, 상한 초과 → sleep 200이다.

### TX(C-R8, 기대 문장은 계약 표의 손 리터럴 그대로)

- TX-01~03: BROWSING(user) × AUTO·CPU_ONLY·GPU_ONLY
- TX-04·05: UNOBSERVED, file_policy 있음(GPU_ONLY)·없음
- TX-06·07: UNAVAILABLE, retrying 참·거짓
- TX-08: BROWSING(program), GPU_ONLY

### KC(C-R6·C-R7)

| 행 | 진행 | 기대 |
|---|---|---|
| KC-01 | LOADING → 훑기(GPU) → load RESTORED(AUTO) 도착 → commit | 훑기 중 BROWSING·알림 0, file_policy AUTO. commit → SAVING → SAVED(GPU) |
| KC-02 | LOADING → 훑기(GPU) → load RESTORED(AUTO) 도착 → revert | current AUTO(R2-I3), RESTORED, POLITE 1 |
| KC-03 | Enter(X) → 훑기 → save SAVED(X) 도착 → commit | 새 저장 요청 1, SAVED(훑은 값) |
| KC-04 | 같은 진행 → revert | current X, SAVED, 알림 0(R2-I2) |
| KC-05 | Enter(save1, 관측 rA) → 다른 writer Z → 훑기 → save1 CONFLICT/REVISION 도착 → commit | **save2 work가 conflicted를 보고 CONFLICT/REVISION을 돌려준다.** store.save 호출 1(save1만), 파일 = Z bytes, 표시 CONFLICT, ASSERTIVE 1, 표시 때 rZ 채택(R2-03) |
| KC-06 | 같은 진행 → revert → Enter | revert: CONFLICT 표시·ASSERTIVE 1·rZ 채택. 이어 Enter → SAVED(사용자가 Z를 본 뒤의 확정) |
| KC-07 | Enter → 훑기 → save FAILED 도착 → commit | 새 저장 요청 1 |
| KC-08 | 같은 진행 → revert | SAVE_FAILED 표시, ASSERTIVE 1 |
| KC-09 | 훑기 → revert(응답 없음) | 훑기 전 표시 상태, 알림 0 |
| KC-10 | commit만(훑기 없음) | 저장 요청 1, 같은 bytes 멱등 쓰기 0, SAVED POLITE 1 |
| KC-11 | LOADING → 훑기(GPU) → revert → load RESTORED(AUTO) 도착 | current AUTO, RESTORED, POLITE 1(반례 B 해소) |
| KC-12 | RESTORED(GPU) → 훑기 AUTO·Enter(save1) → 훑기 CPU → revert → SAVED(AUTO) 도착 | revert 직후 current AUTO·SAVING. 도착 뒤 SAVED(AUTO)·POLITE 1(반례 A 해소) |
| KC-13 | UNAVAILABLE(LOCK_TIMEOUT)·poller → 재조회 제출 → 훑기(GPU) → revert → 재조회 RESTORED(AUTO) 도착 | current AUTO, RESTORED, POLITE 1 |
| KC-14 | NO_STORE: browse(GPU) → commit() → revert() → browse(AUTO) → commit(implicit=True) | 상태 내내 NO_STORE, current = 마지막 browse 값(AUTO), store 호출 0, 문구 = 기존 NO_STORE 문장 |
| KC-15 | RESTORED(GPU), 훑기 없음 → commit(implicit=True) | 저장 0, 상태·알림 불변 |
| KC-16 | browse(GPU, source program) → commit(implicit=True) | 저장 0, BROWSING 유지, 문구 TX-08. 이어 commit() → 저장 1 |
| KC-17 | RESTORED(GPU), 훑기 없음 → revert() | 무동작: current·상태·generation 불변, 알림 0 |

- KC 행은 BROWSING 동안 표시 BROWSING·알림 0도 단언한다.

### KB·RG·RW(단위 2)

- **KB 초기 상태(R2-10):**
  - 행 시작 때 설정 파일은 v1 CPU_ONLY(RESTORED)다. 창의 load가 settle된 뒤 시작한다. 콤보 값은 CPU_ONLY이고 상태는 RESTORED다.
  - 착지 값 손 표: ↓ → GPU_ONLY, End → AUTO, 휠 아래 1칸 → GPU_ONLY, 타입어헤드 "A" → AUTO
- **KB 끝별 기대:**
  - {없음}: 저장 0, BROWSING, 알림 0
  - {Enter, 목록, Tab, Backtab, 마우스, 단축키, 닫기}: 저장 1, 착지 값 v1, SAVED POLITE 1. 닫기는 창이 닫힌 뒤 파일만 확인한다.
  - {Escape}: 저장 0, current = CPU_ONLY, RESTORED 표시
- **KB-43~46:** 훑기 없이 Backtab·마우스·단축키 초점 이동·창 닫기. 저장 0, 파일 = CPU_ONLY v1 bytes, 상태 RESTORED
- **KB-47:** `setCurrentText(GPU_ONLY 표시)`(program browse) → 문구 TX-08 → 창 닫기. 저장 0, 파일 = CPU_ONLY v1 bytes
- **RG:** 신호·이벤트 spy만 쓴다. 다르면 C-W2를 다시 정한다는 신호다(행은 사실 기록으로 PASS·FAIL을 둔다).
- **RW(R2-09):**
  - controller 시계는 `monkeypatch.setattr(main_module, "PolicyController", partial(PolicyController, monotonic=fake))`로 창 생성 전에 주입한다.
  - 시험은 fake 시계를 움직인 뒤 재조회 타이머의 `timeout`을 직접 발화한다. 실제 시간 대기는 0이다.
  - 행 기대:
    - RESTORED × 열림 × 없음 → current GPU_ONLY·POLITE 1·AI spy 0
    - 훑기 → BROWSING 유지
    - 닫기 직전 → `close` 뒤 타이머 비활성·재조회 I/O 0
    - 3회 실패 → 3회 뒤 타이머 비활성
  - 매 notify 뒤 타이머 간격 = 예약 시각 − fake 현재(ms, 손 계산)

## 4. 필수 변이와 검출 행

| ID | 주입 | 단위 | 검출 행 |
|---|---|---|---|
| PM-01 | 읽기 재시도 제거 | 1 | **RB 읽기 {1회, 199회} × 잠금 {비어 있음, 199 busy} 4행**(R2-05 정정) |
| PM-02a | **부재 결과(read None)도 재시도**(R2-05 재정의) | 1 | RB-16, PF-16(load sleep 0) |
| PM-02b | ValidationError도 재시도 | 1 | **RB-15**(R2-05) |
| PM-03 | READ_BUSY 대신 IO_ERROR | 1 | RB 영구 읽기 × {비어 있음, 199 busy} 2행, RR-40 |
| PM-04 | 재조회 일정 제거 | 1 | RR ① 24행, RR-37·38 |
| PM-05 | 영구 code도 재조회 | 1 | RR ② 10행 |
| PM-06 | 늦은 복원이 generation·BROWSING 무시 | 1 | RR ① RESTORED×훑기 2행, KC-01·02 |
| PM-07 | 재조회가 저장 요청 | 1 | RR 전 행(save 0) |
| PM-08 | 미관측 비교 복귀 | 1 | UO RESTORED save 2, INVALID reset 1, UO-13 |
| PM-09 | 미관측이면 부재도 CONFLICT | 1 | UO 부재 save |
| PM-10 | 미관측에서도 멱등 생략 | 1 | UO RESTORED 같은 정책 save |
| PM-11 | 자리 검사 제거 | 1 | PF 15행 |
| PM-12 | replace 재시도 제거(= GM8) | 1 | RT 1회·199회 4행 |
| PM-13 | replace 재시도를 모든 OSError에 | 1 | RT 비-PermissionError 행 |
| PM-20 | 저장 요청 뒤에도 재조회 | 1 | RR-35 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | 1 | KC-01·03·05·07(훑기 구간 단언), RR ① 훑기×RESTORED 2행 |
| PM-23 | REFUSED current 미채택 | 1 | UO-15(BASE PASS 가능, r3 규칙 아래 회귀 방어) |
| PM-24 | LOCALAPPDATA·잠금 자리 검사 누락 | 1 | PF LOCALAPPDATA 3·잠금 3행 |
| PM-25 | 잠금·읽기 deadline 공유 | 1 | RB(199 busy × 199 읽기) |
| PM-27 | UNOBSERVED 문구가 REVISION 문구로 | 1 | TX-04·05, UO-13·14, RR-36 |
| PM-28 | 닫힌 뒤 대기 재조회 work가 I/O | 1 | **RR-39(재정의)** |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | 1 | KC-06·08 |
| **PM-37** | revert가 진입 generation을 되돌리지 않음(R2-01) | 1 | KC-11·12·13 |
| **PM-38** | BROWSING 중 CONFLICT를 즉시 채택(R2-03) | 1 | KC-05 |
| **PM-40** | 암묵 commit이 BROWSING·source 조건 무시(R2-04·07) | 1 | KC-15·16 |
| **PM-41** | poller 없이 일정·꼬리(R2-08) | 1 | RR-43 |
| **PM-42** | 재조회 work가 요청 표지 무시(R2-02) | 1 | RR-36 |
| PM-14 | 훑기를 확정으로 취급(현재 동작) | 2 | KB 끝 {없음} 4행, 연쇄 2 |
| PM-15 | FocusOut 확정 누락 | 2 | KB Tab·Backtab·마우스·단축키 16행 |
| PM-16 | 닫기 확정 누락 | 2 | KB 닫기 4행, busy 닫기 1 |
| PM-17 | 훑기에도 알림 | 2 | KB 끝 {없음} 4행 |
| PM-18 | 휠을 훑기에서 뺌 | 2 | KB 휠 9행 |
| PM-19 | 닫기 때 재조회 타이머를 멈추지 않음 | 2 | RW 닫기 직전 4행 |
| PM-26 | PopupFocusReason에서 확정 | 2 | KB-41, KB 목록 4행(목록 열기 때 저장 0) |
| PM-30 | Escape가 저장 | 2 | KB Escape 4행 |
| PM-31 | 닫힌 Enter를 `activated`에 기대(확정 없음) | 2 | KB Enter 4행, KB-39 |
| **PM-39** | FocusOut·닫기가 명시 commit을 부름(R2-04) | 2 | KB-43~46 |
| **PM-43** | 표지 없는 `currentIndexChanged`를 user browse로(R2-07) | 2 | KB-47 |

- **필수 합계: 38(단위 1 27, 단위 2 11).**
  - r2의 32에서 PM-21을 뺐다(등가 선언, 아래).
  - 단위 1에 PM-37·38·40·41·42를, 단위 2에 PM-39·43을 더했다.
- **PM-21(재조회 채택이 conflicted 무시)은 도달 불가 방어로 등가 선언한다(R2-02).** conflicted는 저장 work만 세운다. 저장 work는 첫 요청 뒤에만 있고, 그때는 `requested`가 이미 True다. 그래서 정상 구현과 PM-21 변이의 관측 동작이 같다. white-box 단언도 두지 않는다.
- **선택 변이(실행은 착수 때 판단):**
  - PM-44: revert가 그림자 CONFLICT를 채택하지 않음 → KC-06의 이어진 Enter가 CONFLICT
  - PM-45: 비BROWSING revert가 origin 복귀 → KC-17
  - PM-46: NO_STORE가 BROWSING 진입 → KC-14
  - PM-47: program BROWSING이 user 문구 → TX-08·KC-16
- 기존 G16 변이 M01~M19·GM1~GM10은 단위 1·2 회귀로 다시 돌린다(HEAVY 요청).
- 행 수는 손 계산이다. 착수 때 실측과 다르면 사례 문서에 차이와 이유를 적는다.

## 5. BASE FAIL 손 예상(R2-05, 착수 때 실측)

| 가족 | 예상 BASE FAIL | 근거 |
|---|---|---|
| RB | 6 | 읽기 fault {1회, 199회, 영구} × 잠금 {비어 있음, 199 busy}. BASE는 PermissionError를 IO_ERROR로 낸다. 영구 busy 열·RB-13~16은 BASE와 같은 결과다 |
| RR | 43 | 활성화·일정 API가 없다 |
| UO | 5 | §3 UO |
| PF | 착수 때 실측 | BASE `check_path`의 비디렉터리 구성요소 처리가 자리마다 다를 수 있다. PF-16·17은 PASS 예상 |
| RT | 0 | BASE에 replace 재시도가 있다. GM8 생존을 닫는 변이 검출 행이다 |
| TX | 8 | 새 keyword·문장 |
| KC | 17 | 새 API |
| KB·RG·RW | 착수 때 실측 | RG는 사실 기록 행이라 BASE에서도 PASS할 수 있다 |

## 6. 배치·시간·게이트

| 파일 | 단위 | 새 행 |
|---|---|---|
| `tests/unit/test_device_policy.py` | 1 | RB 16, TX 8, census |
| `tests/integration/test_device_policy.py` | 1 | RR 43, UO 15, PF 17, RT 8, KC 17, X-B1·X-B3, X-02 재기대, 01b 6곳 |
| `tests/ui/test_device_policy_ui.py` | 1(ui:700 1곳) / 2 | KB 47, RG 8, RW 8, X-B2, U 45·X-01 재기대, `audit_window` 리팩터 |

- **시간:** 각 단위 착수 첫 실행에서 BASE의 G16 3파일 시간을 다시 잰다. 목표는 단위 1 새 행 +10 s, 단위 2 새 행 +50 s 안이다. 실제 시간 행은 X-B1 하나(~5 s)다.
- **게이트(단위별):**
  - 경우의 수를 코드보다 먼저 봉인한다(단위 2는 RG 실측 뒤 봉인).
  - BASE FAIL → 후보 PASS
  - 새 행 LF 3회·CRLF 1회
  - 필수 변이 전수
  - G16 3파일 + §2.3 회귀 목록
  - 정적 3종
  - 정확 tree CRLF 전체 회귀 + coverage 7종(HEAVY, root)
  - 단위 2는 a11y(HEAVY)와 닫기 지연 실측
