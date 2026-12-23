# G-P16b 경우의 수 r2 — 입력 분할·분모·독립 oracle·변이

- **상태:** DRAFT r2. 계약 `contract.md`(r2) C-R1~C-R8·C-W1~C-W4와 결정 GD-P16b-01~09(decisions-r1 채택안)에 맞춘다. r1(`../cases.md` `8007da3c…`)을 대체한다.
- **기준:** main e76cf56. G16 기존 분모는 636이다.
- **원칙:** 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 계산하지 않는다(TX 행의 기대 문장도 손으로 쓴다).

## 1. 공통 모형

### 1.1 ID와 tuple 대응(R1-13)

- 가족마다 축 순서를 아래 표대로 고정한다. 행 ID는 축 순서의 곱(`itertools.product` 순서)에 따라 `G16B-<가족>-NN`(두 자리)으로 붙인다.
- 시험은 **손으로 쓴 (ID, tuple) 목록**을 두고, census 행이 수집된 매개변수와 이 목록이 순서까지 같은지 단언한다(missing·duplicate·extra 0).

### 1.2 fake 시계·io(RB·RT·RR)

- **시계:** fake monotonic은 `sleep(d)`에서만 d만큼 전진한다. 읽기·잠금 시도·replace는 시계를 움직이지 않는다. 상한 판정은 `now >= deadline`이다(기존 :402, :431).
- **간격:** 재시도 간격은 0.01이다. 상한 2.0 안에서 sleep 199회(누적 1.99)는 통과하고, 200회째 판정에서 상한이다.
- **fake io:** 호출마다 계수(read, try_lock, open_new, write, fsync, replace, remove, makedirs)와 replace 시점의 대상 bytes snapshot을 기록한다.
  - **"쓰기 0"은 계수로 판정한다:** open_new·replace·remove·makedirs 모두 0.
  - "원본은 replace 전까지 그대로"는 replace 시점 snapshot이 원본 bytes인지로 본다(R1-11).

### 1.3 RV-02(GD-P16b-08)

- 단위 2의 KB·RG·RW·X-B2 행은 **행마다 새 Library·새 창**으로 시작한다. `timer.stop()`과 settle 뒤 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
- RR·KB-C는 controller 단위(fake submit·시계)라 창이 없다. RV-02 대상이 아니다.
- 다시 기대를 쓰는 U 45행(module 창 `uenv`)은 행 시작마다 TEST-G16S-AUDIT-01의 `audit()`(ui:264-275)를 부른다.

## 2. 새 가족과 분모

### 2.1 단위 1(controller·store, fake 또는 실제 파일)

| 가족 | 축(순서대로) | 행 |
|---|---|---:|
| **RB** | 파일 읽기 fault {없음, PermissionError 1회, 199회(상한 직전), 영구} × 잠금 {비어 있음, 199회 busy 뒤 획득, 영구 busy} = 12. 그리고 RB-13 save 사전 관측의 PermissionError(재시도 0 → FAILED/IO_ERROR), RB-14 reset 사전 관측의 같은 경우 | 14 |
| **RR** | 아래 네 묶음 | 40 |
| | ① 일시 reason {LOCK_TIMEOUT, READ_BUSY} × 재조회 결과 {DEFAULT, RESTORED(GPU_ONLY), INVALID, FUTURE, 일시 지속, 영구(PATH_UNSAFE)} × 그 사이 선택 {없음, 훑기(AUTO)} = 24 | |
| | ② 영구 시작 code {PATH_NOT_LOCAL, PATH_NOT_ABSOLUTE, PATH_UNSAFE, LOCATION_UNAVAILABLE, IO_ERROR} × {없음, 훑기} = 10 | |
| | ③ R1-01 반례 2: RR-35는 1차 전에 확정 저장 요청 → 일정 취소. RR-36은 재조회가 제출된 뒤 저장 요청 → 그 저장이 CONFLICT, 재조회 결과는 사슬을 채택하지 않음(conflicted 유지), 다음 확정은 CONFLICT | |
| | ④ 일정 2(RR-37: 3차 성공, RR-38: 3회 실패 뒤 정지), 닫힘 1(RR-39: 닫힌 뒤 예약 시각 도래 → I/O 0), 실제 store 1(RR-40: 실제 `DevicePolicyStore` + fake io 영구 PermissionError → READ_BUSY → t0 + 5 s 예약) | |
| **UO** | 현재 파일 {부재, RESTORED 같은 정책, RESTORED 다른 정책, INVALID, FUTURE, PATH_NOT_LOCAL(fake drive)} × 동작 {save, reset_invalid(확인)} = 12. 연쇄 3: UO-13 UNOBSERVED CONFLICT → 재선택 SAVED, UO-14 충돌 중 대기 저장 → CONFLICT·reason UNOBSERVED, UO-15 미관측 save → REFUSED/RESET_REQUIRED 채택 → 확인 reset SAVED 1회 | 15 |
| **PF** | 자리 {LOCALAPPDATA, Recoryn, preferences, 설정 파일 자리(디렉터리), 잠금 자리(디렉터리)} × 동작 {load, save, reset} = 15. 대조 1(모두 부재 → DEFAULT, save가 디렉터리와 v1 생성), 비로컬 1(fake drive 4 → PATH_NOT_LOCAL, lstat 0) | 17 |
| **RT** | replace PermissionError {1회, 199회, 상한 초과} × 기존 파일 {부재, RESTORED} = 6. 실패 뒤 새 저장 1, PermissionError 아닌 OSError 1 | 8 |
| **TX** | `status_text` 직접: BROWSING × {AUTO, CPU_ONLY, GPU_ONLY} = 3, UNOBSERVED × file_policy {있음, 없음} = 2, UNAVAILABLE × retrying {참, 거짓} = 2 | 7 |
| **KB-C** | 진행 중 응답 {초기 load RESTORED, save SAVED, save CONFLICT, save FAILED} × 끝 {commit, revert} = 8. 그리고 KB-C-09 응답 없이 revert, KB-C-10 훑기 없는 commit(같은 값, 멱등) | 10 |
| **단위 1 합** | | **111** |

### 2.2 단위 2(실제 창·키 이벤트)

| 가족 | 축 | 행 |
|---|---|---:|
| **KB** | 훑기 입력 {↓, End, 휠, 타입어헤드} × 끝 {없음, Enter, 목록(Alt+↓·Enter), Tab, Backtab, 마우스 초점 이동, 단축키 초점 이동, Escape, 창 닫기} = 36. 연쇄 2(↓↓ → Enter, ↓ → ↑ → Tab: 멱등 쓰기 0). Enter만 1. busy 중 닫기 1(닫기 거부·commit 0, busy 해제 뒤 닫기 → commit 1). 비확정 초점 이동 {Popup, ActiveWindow} 2 | 42 |
| **RG** | Qt 사실: 닫힌 ↓ → `activated` 1, 휠 → `activated` 여부, Alt+↓ 목록 Enter → `activated` 1, 목록 클릭 → `activated` 1, **닫힌 Enter → `activated` 0**, **Space·F4 → 목록 열림** | 6 |
| **RW** | 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기} = 8. QTimer 예약·만료, X-03 spy(AI 요청·준비·Job·dispatch 0), 닫기 직전 행은 타이머 정지·재조회 I/O 0 | 8 |
| **단위 2 합** | | **56** |

**합계:** 새 행 111 + 56 = **167**. G16 분모는 636 + 167 = **803**이다. 가족 안은 곱 전수이고, 가족 사이는 전수라고 주장하지 않는다.

### 2.3 다시 기대를 쓰는 기존 행(새 분모 아님)

| 단위 | 행 | 바뀌는 기대 |
|---|---|---|
| 1 | integration 285·372·498·506·521, ui 700 | 미관측 맹목 저장 대신 명시 관측 revision 또는 ABSENT를 넘긴다(행 의도 유지) |
| 1 | X-02(integration 304~318) | 프로그램 선택 뒤 늦은 load: 상태 RESTORED → **BROWSING**(r2 해석, response R2-I1). current FALLBACK, file_policy GPU, 저장 0은 그대로 |
| 2 | U Arrow 18 ∪ poll new 36 = 45행 | 실제 ↓ → 저장 0·BROWSING, 이어 Enter → 저장 1·SAVED 알림 1 |
| 2 | X-01 | ↓ 뒤 Enter로 저장 |

## 3. 행 기대(손 표)

### RB(C-R1)

| 읽기 fault \\ 잠금 | 비어 있음 | 199 busy 뒤 획득 | 영구 busy |
|---|---|---|---|
| 없음 | RESTORED, read 1, sleep 0 | RESTORED, sleep 199 | UNAVAILABLE/LOCK_TIMEOUT, read 0, sleep 200 |
| 1회 | RESTORED, read 2, sleep 1 | RESTORED, sleep 200 | LOCK_TIMEOUT |
| 199회 | RESTORED, read 200, sleep 199 | **RESTORED, sleep 398**(deadline 둘, PM-25) | LOCK_TIMEOUT |
| 영구 | **UNAVAILABLE/READ_BUSY**, sleep 200 | READ_BUSY, sleep 399 | LOCK_TIMEOUT |

- fixture 파일은 v1 GPU_ONLY이고 revision은 손 계산 `sha256:size`다. 모든 행에서 쓰기 계수는 0이다.
- RB-13·14: save·reset 사전 관측 read가 PermissionError → FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0

### RR(C-R2, 손 시계표)

- t0 = 시작 load 결과 처리 시각이다. 예약 시각은 t0 + 5, (1차 처리 + 15), (2차 처리 + 45)다.
- **① 선택 없음:**
  - RESTORED → current GPU_ONLY, 상태 RESTORED, POLITE 1
  - DEFAULT → 상태 DEFAULT, 알림 0
  - INVALID → INVALID, ASSERTIVE 1
  - FUTURE → FUTURE_VERSION, ASSERTIVE 1
  - 일시 지속 → 다음 예약, 알림 0, 문구에 " · 잠시 뒤 다시 확인합니다"
  - 영구 → 정지, 꼬리 없는 UNAVAILABLE 문구, 알림 0
- **① 훑기:** 표시 BROWSING, current AUTO, 알림 0이다. 파일 쪽(`file_policy`·`read_state`)만 결과를 반영한다. 사용자 선택 값 AUTO는 파일 값·안전 기본 어느 쪽과도 달라야 PM-06을 가른다.
- **②:** 재조회 0회, 예약 None, 문구에 꼬리 없음
- **③:**
  - RR-35: 저장 요청 시 `next_retry_at() is None`, 재조회 I/O 0
  - RR-36: 재조회 결과 채택 0(`chain.conflicted` 참 유지), 다음 확정 → CONFLICT, 파일 = 다른 writer bytes
- **④:**
  - RR-37: 시각 5·20·65에 성공(각 처리 즉시라고 가정한 손 표)
  - RR-38: 3회 뒤 `next_retry_at() is None`
  - RR-39: close 뒤 `poll_retry(due)` → False, I/O 0
  - RR-40: 실제 store reason READ_BUSY, 예약 t0 + 5
- **모든 행:** store.save·reset 0(재조회가 저장을 만들지 않음), AI spy 0

### UO(C-R3)

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재 | SAVED, 파일 = 손 v1 | CONFLICT/NOT_INVALID, 쓰기 0 |
| RESTORED 같은 정책 | **CONFLICT/UNOBSERVED**, 쓰기 0 | CONFLICT/NOT_INVALID |
| RESTORED 다른 정책 | **CONFLICT/UNOBSERVED**, 원본 bytes 불변, 쓰기 0 | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED | **CONFLICT/UNOBSERVED**, 쓰기 0 |
| FUTURE | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |
| PATH_NOT_LOCAL | FAILED/PATH_NOT_LOCAL | FAILED/PATH_NOT_LOCAL |

- 연쇄 행:
  - UO-13: 화면 문구 = TX-04 문장, 재선택 → SAVED v1
  - UO-14: 대기 저장 reason UNOBSERVED, 문구 TX-04
  - UO-15: REFUSED current 채택 → 상태 INVALID, 확인 reset → SAVED(1회, CONFLICT 0)
- **BASE FAIL(손 계산, 착수 때 실측):** RESTORED 같은·다른 정책 save, INVALID reset, UO-13·14·15 = 6행

### PF(C-R4)

- 15행 기대: load → UNAVAILABLE/PATH_UNSAFE와 ASSERTIVE 1, save·reset → FAILED/PATH_UNSAFE. 생성 0이고, 놓인 파일·디렉터리 bytes·목록은 불변이다.
  - 잠금 자리 디렉터리 행은 지금의 LOCK_TIMEOUT 오분류를 PATH_UNSAFE로 고정한다(PM-24).
- PF-16: 대조 DEFAULT, 그 뒤 save가 생성한다
- PF-17: PATH_NOT_LOCAL, lstat 0

### RT(C-R5)

- PermissionError 1회 → SAVED, replace 2·sleep 1
- 199회 → SAVED, sleep 199
- 상한 초과 → FAILED/WRITE_FAILED, replace 시점 snapshot = 원본, TEMP 0
- 부재·RESTORED 두 기존 파일에서 같은 결과다
- 실패 뒤 새 저장 → SAVED
- 비-PermissionError OSError → FAILED, replace 1·sleep 0

### TX(C-R8, 기대 문장은 계약 표의 손 리터럴 그대로)

- TX-01~03: BROWSING × AUTO·CPU_ONLY·GPU_ONLY. AUTO에는 NOTE가 없다.
- TX-04: UNOBSERVED, file_policy GPU_ONLY
- TX-05: UNOBSERVED, file_policy 없음
- TX-06: UNAVAILABLE retrying
- TX-07: UNAVAILABLE, 재조회 없음

### KB-C(C-R6·C-R7)

| 진행 중 응답 \\ 끝 | commit | revert |
|---|---|---|
| 초기 load RESTORED(GPU) | 훑기 중 BROWSING·알림 0, file_policy GPU. commit → SAVING → SAVED(훑은 값) | current = GPU(그림자 RESTORED의 정책, R2-I3), 표시 RESTORED, POLITE 1(복원은 아직 알리지 않은 결과) |
| save SAVED(앞 확정 X) | 훑기 중 BROWSING·알림 0. commit → 새 저장 | current = X, 표시 SAVED(X), 알림 0(R2-I2) |
| save CONFLICT | commit → 대기 사슬 CONFLICT | 그림자 CONFLICT 표시, **ASSERTIVE 1** |
| save FAILED | commit → 새 저장 | 그림자 SAVE_FAILED 표시, **ASSERTIVE 1** |

- KB-C-09: 응답 없는 revert → 훑기 전 표시 상태, 알림 0
- KB-C-10: 훑기 없는 commit → 저장 요청 1, 같은 bytes 멱등 쓰기 0, SAVED 알림 POLITE 1
- **주(작성자 해석 R2-I2, root 확인):** revert 뒤 그림자가 SAVED이면 알림 0이다(사용자가 확정할 때 이미 요청한 결과의 재진술을 피함). 긴급 상태는 ASSERTIVE 1이다. 복원(RESTORED)은 훑기 동안 알리지 않았으므로 POLITE 1이다.
- **주(R2-I3):** revert의 목표는 "훑기가 없었다면 보였을 상태"다. 훑기 동안 load·재조회가 RESTORED를 내면, 그 정책이 origin을 대신한다(LOADING 중 훑기의 origin인 안전 기본 CPU_ONLY보다 복원 값이 우선). 저장 응답은 origin을 바꾸지 않는다.

### KB·RG·RW(단위 2)

- **KB 착지 값 손 표:** 초기 CPU_ONLY에서 ↓ → GPU_ONLY, End → AUTO, 휠 아래 1칸 → GPU_ONLY, 타입어헤드 "A" → AUTO
  - 끝 {없음}: 저장 0, BROWSING, 알림 0
  - {Enter, 목록, Tab, Backtab, 마우스, 단축키, 닫기}: 저장 1·착지 값 v1·SAVED POLITE 1(닫기는 창이 닫힌 뒤 파일만 확인)
  - {Escape}: 저장 0, current = 초기값, 훑기 전 표시
- **RG:** 신호 spy만 쓴다. 기대가 다르면 C-W2 재설계 신호다(행은 사실 기록으로 PASS·FAIL을 둔다).
- **RW:** RESTORED × 열림 × 없음 → current GPU_ONLY·POLITE 1·AI spy 0. 훑기 → BROWSING 유지. 닫기 직전 → `close` 뒤 타이머 비활성·재조회 I/O 0. 3회 실패 → 타이머 3회 뒤 비활성

## 4. 필수 변이와 검출 행

| ID | 주입 | 단위 | 검출 행 |
|---|---|---|---|
| PM-01 | 읽기 재시도 제거 | 1 | RB 1회·199회 6행 |
| PM-02a | FNF도 재시도 | 1 | PF-16, UO 부재 2행(sleep 0) |
| PM-02b | ValidationError도 재시도 | 1 | PF 15행(sleep 0) |
| PM-03 | READ_BUSY 대신 IO_ERROR | 1 | RB 영구 2행, RR-40 |
| PM-04 | 재조회 일정 제거 | 1 | RR ① 24행, RR-37·38 |
| PM-05 | 영구 code도 재조회 | 1 | RR ② 10행 |
| PM-06 | 늦은 복원이 generation·BROWSING 무시 | 1 | RR ① RESTORED×훑기 2행, KB-C 초기 load 2행 |
| PM-07 | 재조회가 저장 요청 | 1 | RR 전 행(save 0) |
| PM-08 | 미관측 비교 복귀 | 1 | UO RESTORED save 2, INVALID reset 1, UO-13(정정) |
| PM-09 | 미관측이면 부재도 CONFLICT | 1 | UO 부재 save |
| PM-10 | 미관측에서도 멱등 생략 | 1 | UO RESTORED 같은 정책 save |
| PM-11 | 자리 검사 제거 | 1 | PF 15행 |
| PM-12 | replace 재시도 제거(= GM8) | 1 | RT 1회·199회 4행 |
| PM-13 | replace 재시도를 모든 OSError에 | 1 | RT 비-PermissionError 행 |
| PM-20 | 저장 요청 뒤에도 재조회 | 1 | RR-35 |
| PM-21 | 재조회 adopt가 conflicted를 지움 | 1 | RR-36 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | 1 | KB-C 진행 중 응답 4행(훑기 구간 단언), RR ① 훑기×RESTORED 2행 |
| PM-23 | REFUSED current 미채택 | 1 | UO-15 |
| PM-24 | LOCALAPPDATA·잠금 자리 검사 누락 | 1 | PF LOCALAPPDATA 3·잠금 3행 |
| PM-25 | 잠금·읽기 deadline 하나 공유 | 1 | RB(199 busy × 199 읽기) |
| PM-27 | UNOBSERVED 문구가 REVISION 문구로 | 1 | TX-04·05, UO-13·14 |
| PM-28 | 닫힌 뒤 대기 재조회가 I/O | 1 | RR-39 |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | 1 | KB-C CONFLICT·FAILED × revert 2행 |
| PM-14 | 훑기를 확정으로 취급(현재 동작) | 2 | KB 끝 {없음} 4행, 연쇄 2 |
| PM-15 | FocusOut 확정 누락 | 2 | KB Tab·Backtab·마우스·단축키 16행 |
| PM-16 | 닫기 확정 누락 | 2 | KB 닫기 4행, busy 닫기 1 |
| PM-17 | 훑기에도 알림 | 2 | KB 끝 {없음} 4행 |
| PM-18 | 휠을 훑기에서 뺌 | 2 | KB 휠 9행 |
| PM-19 | 닫기 때 재조회 타이머를 멈추지 않음 | 2 | RW 닫기 직전 4행 |
| PM-26 | PopupFocusReason에서 확정 | 2 | KB 비확정 Popup 1, KB 목록 4행(목록 열기 때 저장 0) |
| PM-30 | Escape가 저장 | 2 | KB Escape 4행 |
| PM-31 | 닫힌 Enter를 `activated`에 기대(확정 없음) | 2 | KB Enter 4행, Enter만 1 |

- 기존 G16 변이 M01~M19·GM1~GM10은 단위 1·2 회귀로 다시 돌린다(HEAVY 요청).
- 행 수는 손 계산이다. 착수 때 실측과 다르면 사례 문서에 차이와 이유를 적는다.

## 5. 배치·시간·게이트

| 파일 | 단위 | 새 행 |
|---|---|---|
| `tests/unit/test_device_policy.py` | 1 | RB 14, TX 7, census |
| `tests/integration/test_device_policy.py` | 1 | RR 40, UO 15, PF 17, RT 8, KB-C 10, X-B1·X-B3, X-02 재기대, 01b 6곳 |
| `tests/ui/test_device_policy_ui.py` | 1(ui:700 1곳) / 2 | KB 42, RG 6, RW 8, X-B2, U 45·X-01 재기대 |

- **시간:**
  - r1의 19.9 s는 b6da7e0 시점 값이라 낡았다(R1-13). 각 단위 착수 첫 실행에서 e76cf56(또는 그 시점 BASE)의 G16 3파일 시간을 다시 재고 기준값으로 적는다.
  - 목표: 단위 1 새 행은 fake 위주로 +10 s 안, 단위 2 새 행은 행마다 창이라 +45 s 안
  - 실제 시간 행은 X-B1 하나(~5 s)뿐이다.
- **게이트(단위별):**
  - 경우의 수를 코드보다 먼저 봉인한다(단위 2는 RG 실측 뒤 봉인)
  - BASE FAIL → 후보 PASS
  - 새 행 LF 3회·CRLF 1회
  - 필수 변이 전수
  - G16 3파일 + tests/ui 정책 사용 모듈 회귀(resource_policy·gpu_runtime 포함, `setCurrentText` 14곳)
  - 정적 3종
  - **정확 tree CRLF 전체 회귀 + coverage 7종**(HEAVY, root, R1-13)
  - 단위 2는 a11y(HEAVY)
