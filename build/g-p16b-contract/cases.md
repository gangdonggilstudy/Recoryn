# G-P16b 경우의 수 초안 — 입력 분할·분모·독립 oracle·변이

- **상태:** DRAFT. 계약 `contract.md`의 C-R1~C-R7과 결정 GD-P16b-01~09(권고안 기준)에 맞춘다. 결정이 바뀌면 해당 가족의 기대 열만 바뀌고, 분모 구조는 유지한다.
- **기준:** main e76cf56. G16 기존 분모는 636이다(L96·P32·W108·S180·R72·F32·U80·N36, 사례 문서 §5·§10.5).
- **작성 원칙(`docs/testing/case-space.md`):** 입력 분할과 조합 분모를 먼저 정하고, 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 만들지 않는다.

## 1. 새 가족과 분모

| 가족 / ID | 단위 | 입력 축(유한 대표) | 행 | 독립 oracle |
|---|---|---|---:|---|
| **RB** / `G16B-RB-01…12` | 1(unit) | 파일 읽기 fault {없음, PermissionError 1회, 상한 직전까지 반복, 영구} × 잠금 {비어 있음, 상한 안에 풀림, 영구 busy} = 4×3 | 12 | fake io·fake monotonic. 결과 state·reason 손 표, read 호출 수, sleep 수·합, 파일·잠금 파일 생성 0, revision(손 계산 sha256:size) |
| **RR** / `G16B-RR-01…28` | 1(controller, fake submit·시계) | ① 일시 reason {LOCK_TIMEOUT, READ_BUSY} × 재조회 시점 파일 {부재, RESTORED GPU_ONLY, INVALID, FUTURE, 여전히 busy} × 그 전 선택 {없음, 사용자 선택 있음} = 2×5×2 = 20. ② 영구 reason {PATH_UNSAFE, LOCATION_UNAVAILABLE, IO_ERROR} × 선택 {없음, 있음} = 6. ③ 일정 {3회째 성공, 3회 모두 실패 뒤 정지} = 2 | 28 | 재조회 횟수·시각(fake 시계 손 표 5·15·45 s), store.save 호출 0, generation 규칙(선택 있음 → current 불변), 알림 횟수·politeness 손 표, AI 요청·Job·dispatch 0 |
| **UO** / `G16B-UO-01…14` | 1(integration, 실제 파일) | 저장 때 현재 파일 {부재, RESTORED 같은 정책, RESTORED 다른 정책, INVALID, FUTURE, 위치 문제} × 동작 {save, reset_invalid(확인)} = 6×2 = 12, controller 연쇄 2(CONFLICT 채택 뒤 재선택 → SAVED, 충돌 중 대기 저장 → CONFLICT) | 14 | 결과 state·reason 손 표, 원본 raw bytes sha 전후, TEMP 0, `current` 관측 내용, 재선택 저장 bytes = 손 v1 |
| **PF** / `G16B-PF-01…10` | 1(integration, 실제 NTFS 모양) | 일반 파일이 놓인 자리 {`…\Recoryn`, `…\preferences`, `device-policy.json` 자리에 디렉터리} × 동작 {load, save, reset} = 3×3 = 9, 대조 1(모든 자리 부재 → DEFAULT, 저장이 디렉터리·파일 생성) | 10 | state·reason 손 표(UNAVAILABLE/PATH_UNSAFE, FAILED/PATH_UNSAFE), 디렉터리·파일 생성 0, 놓인 일반 파일 bytes 불변 |
| **RT** / `G16B-RT-01…08` | 1(integration, fake io·시계) | replace PermissionError 횟수 {1, 상한 직전, 상한 초과} × 기존 파일 {부재, RESTORED} = 6, 실패 뒤 새 저장 1, PermissionError 아닌 OSError 1 | 8 | replace 호출 수·sleep 수 손 표, SAVED bytes = 손 v1, FAILED 때 원본 bytes 불변·TEMP 0 |
| **KB** / `G16B-KB-01…32` | 2(UI, 실제 키·휠 이벤트) | 훑기 입력 {↓, ↑, PageDown, End, 휠, 타입어헤드} × 확정 {없음, Enter, Tab(FocusOut), Alt+↓ 목록 Enter, 창 닫기} = 6×5 = 30, 연쇄 2(↓↓ 뒤 Enter → 마지막 값 1회 저장, ↓ 뒤 ↑로 원래 값 → Tab → 쓰기 0) | 32 | store.save 호출 수, 파일 raw bytes, 상태 문구 손 리터럴(BROWSING·SAVED), 알림 sink 횟수·politeness, 현재 실행 정책(새 요청 capture), 초점 위치 |
| **RG** / `G16B-RG-01…04` | 2(UI, 착수 첫 행) | Qt 사실 고정: 닫힌 콤보 ↓ → `activated` 발생, 휠 → `activated` 발생 여부, Alt+↓ 목록 Enter → `activated` 1회, 목록 마우스 클릭 → `activated` 1회 | 4 | 신호 spy(제품 연결 전 순수 Qt). C-R6 구현 전제를 실측으로 고정한다. 결과가 다르면 C-R6 입력 집합을 다시 정한다 |
| **합계(새 행)** | | | **108** | |

**바뀌는 기존 행(재기대, 새 분모 아님).**
- U Arrow 18행 ∪ poll "new" 36행 = **45행**(ui:757-772, 812-828). 기대를 "실제 ↓ → 저장 0·BROWSING, 이어 Enter → 저장 1·SAVED 알림 1"로 바꾼다.
- X-01(ui:903-906)은 ↓ 뒤 Enter로 저장한다.
- 01b 의미 변경으로 바뀌는 6곳(integration:285·372·506·521·611, ui:700)은 명시 관측 revision을 넘기게 고친다. 행 의도와 ID는 유지한다.

**G16 분모:** 636 + 새 108 = **744**. 보강 행(X-*)은 분모 밖이다. 각 가족 안은 표의 곱 전수다. 가족 사이의 곱을 전수라고 주장하지 않는다.

## 2. 행 기대(손 표, 권고 결정 기준)

### RB(C-R1)

| 파일 fault \\ 잠금 | 비어 있음 | 상한 안 풀림 | 영구 busy |
|---|---|---|---|
| 없음 | 정상 관측(파일 상태대로) | 정상 관측, 잠금 sleep ≥1 | UNAVAILABLE/LOCK_TIMEOUT, read 0 |
| 1회 | 정상 관측, read 2·sleep 1 | 정상 관측 | UNAVAILABLE/LOCK_TIMEOUT |
| 상한 직전까지 | 정상 관측, 누적 시간 < 2.0 | 정상 관측 | UNAVAILABLE/LOCK_TIMEOUT |
| 영구 | **UNAVAILABLE/READ_BUSY**, 누적 ≥ 2.0 | UNAVAILABLE/READ_BUSY | UNAVAILABLE/LOCK_TIMEOUT |

- "정상 관측"은 fixture 파일(v1 GPU_ONLY)의 RESTORED/GPU_ONLY와 손 revision이다.
- 모든 행에서 파일·잠금 파일 생성 0, 쓰기 0이다.

### RR(C-R2a)

- 일시 reason 20행:
  - 선택 없음 → 재조회 결과에 따라 current가 바뀐다(RESTORED이면 GPU_ONLY, 그 밖은 CPU_ONLY).
  - 선택 있음 → current 불변, `read_state`·`file_policy`만 갱신한다. 사용자 선택 값은 AUTO로 둔다. 파일 값(GPU_ONLY)과 안전 기본(CPU_ONLY) 어느 쪽과도 달라야 PM-06을 가를 수 있기 때문이다.
  - "여전히 busy"는 다음 일정으로 넘어간다.
  - 알림: 상태가 바뀔 때 1회(RESTORED POLITE, INVALID·FUTURE ASSERTIVE, DEFAULT 비알림), 같은 UNAVAILABLE 반복은 0회다.
- 영구 reason 6행: 재조회 0회, 일정 없음.
- 일정 2행: 시각 5·15·45 s(fake 시계), 3회 실패 뒤 4번째 0회.
- 모든 행에서 store.save 0, AI 요청·준비·Job·dispatch·consent 0이다(G16 X-03과 같은 spy).

### UO(C-R3)

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재 | SAVED, 파일 = 손 v1 | CONFLICT/NOT_INVALID(지금과 같음), 쓰기 0 |
| RESTORED 같은 정책 | **CONFLICT/UNOBSERVED**, 쓰기 0(멱등 생략 없음) | CONFLICT/NOT_INVALID |
| RESTORED 다른 정책 | **CONFLICT/UNOBSERVED**, 원본 bytes 불변 | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED(지금과 같음) | **CONFLICT/UNOBSERVED**, 손상 bytes 불변 |
| FUTURE | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |
| 위치 문제 | FAILED/해당 code | FAILED/해당 code |

- 연쇄 2행:
  - UO-13: UNAVAILABLE 시작 → 사용자 CPU_ONLY 선택 → CONFLICT(파일 AUTO 표시) → 다시 선택 → SAVED, 파일 = v1 CPU_ONLY
  - UO-14: 충돌 응답 전 대기 저장 → CONFLICT, 쓰기 0

### PF(C-R4)

- 9행: load → UNAVAILABLE/PATH_UNSAFE, ASSERTIVE 알림 1회, CPU_ONLY. save·reset → FAILED/PATH_UNSAFE. 생성 0이고, 놓인 일반 파일 bytes는 불변이다.
- 대조 1행: 모든 자리 부재 → DEFAULT, 이어진 save가 `Recoryn\preferences` 디렉터리와 v1 파일을 만든다.

### RT(C-R5)

| 행 | 기대 |
|---|---|
| PermissionError 1회 | SAVED, replace 2·sleep 1 |
| 상한 직전까지 | SAVED, 누적 < 2.0 |
| 상한 초과 | FAILED/WRITE_FAILED, 원본 불변·TEMP 0 |
| 위 3 × 기존 파일 {부재, RESTORED} | 각각 같은 결과, 부재 행은 원본 없음 유지 |
| 실패 뒤 새 저장 | SAVED |
| PermissionError 아닌 OSError | FAILED/WRITE_FAILED, replace 1·sleep 0 |

### KB(C-R6)

| 확정 \\ 훑기 | ↓·↑·PageDown·End·휠·타입어헤드 |
|---|---|
| 없음 | 저장 0, 상태 BROWSING 문구, 알림 0, 현재 실행 = 훑은 값 |
| Enter | 저장 1, SAVED 문구, POLITE 알림 1 |
| Tab(FocusOut) | 저장 1, 초점은 다음 control |
| Alt+↓ 목록 Enter | 저장 1(목록 선택 확정) |
| 창 닫기 | 저장 1이 shutdown 전에 끝남(파일 = 손 v1), 닫힌 뒤 응답은 무시 |

- 연쇄 2행: KB-31(↓↓ → Enter: 저장 1, 값 = 두 번째), KB-32(↓ → ↑ → Tab: 저장 요청 1, 멱등으로 쓰기 0, 알림 규칙 (SAVED, p) 손 표).

## 3. 필수 변이와 검출 행

| ID | 주입(단일 지점) | 단위 | 검출 행(예상) |
|---|---|---|---|
| PM-01 | 읽기 PermissionError 재시도 제거 | 1 | RB 1회·상한 직전 행(정상 관측 기대가 READ_BUSY로) |
| PM-02 | 읽기 재시도를 FileNotFound·PATH에도 적용 | 1 | RB·PF의 sleep 0 단언, PF load 시간 |
| PM-03 | READ_BUSY 대신 IO_ERROR | 1 | RB 영구 행 reason, RR READ_BUSY 10행(재조회 0) |
| PM-04 | 재조회 일정 제거 | 1 | RR 일시 20행·일정 2행 |
| PM-05 | 영구 reason도 재조회 | 1 | RR 영구 6행 |
| PM-06 | 늦은 복원이 generation 무시 | 1 | RR 선택 있음 행 중 재조회가 결과를 낸 8행("여전히 busy" 2행 제외) |
| PM-07 | 재조회 결과로 저장 요청 | 1 | RR 전 행 save 0 |
| PM-08 | 미관측 비교 복귀(`observed is not None`) | 1 | UO RESTORED 4행·INVALID reset 행 |
| PM-09 | 미관측이면 부재도 CONFLICT | 1 | UO 부재 save 행(GD-P16b-01 부속 결정이 (b)일 때) |
| PM-10 | 미관측에서도 멱등 생략 | 1 | UO RESTORED 같은 정책 save 행 |
| PM-11 | 상위 구성요소 디렉터리 검사 제거 | 1 | PF 9행 |
| PM-12 | replace 재시도 제거(= GM8) | 1 | RT 1회·상한 직전 4행 |
| PM-13 | replace 재시도를 모든 OSError에 | 1 | RT 비-PermissionError 행 |
| PM-14 | 훑기도 확정으로 취급(현재 동작) | 2 | KB 확정 없음 6행, KB-31 저장 수 |
| PM-15 | FocusOut 확정 누락 | 2 | KB Tab 6행 |
| PM-16 | 창 닫기 확정 누락 | 2 | KB 닫기 6행(GD-P16b-07 권고일 때) |
| PM-17 | 훑기에도 알림 | 2 | KB 확정 없음 6행 알림 0 |
| PM-18 | 휠을 훑기에서 뺌 | 2 | KB 휠 5행 |
| PM-19 | 재조회 타이머를 창 닫기에서 멈추지 않음 | 2 | RR UI 닫기 보강 행(아래 X-B2) |

- 기존 G16 변이 M01~M19·GM1~GM10은 단위 1·2의 회귀로 다시 돌린다(HEAVY 요청).
- GM8은 PM-12와 같으므로, 이번에 검출되어야 한다.

## 4. 보강 행(분모 밖)

- **X-B1:** 실제 자식 프로세스가 설정 파일을 공유 없이 1.0 s 연다(검토 반례 B 재현형). load가 상한 재시도 안에 RESTORED가 된다. 3.0 s 보유이면 READ_BUSY 뒤 재조회(5 s)에서 RESTORED가 된다. 실제 시간 행이며 1회 실행이다.
- **X-B2:** 창 닫기 뒤 재조회 타이머가 0이다. 시작된 재조회 응답은 무시한다.
- **X-B3:** 01b 반례 B 재현형. UNAVAILABLE 중 다른 writer가 AUTO를 저장하고 사용자가 CPU_ONLY를 고르면 CONFLICT다. 파일은 AUTO bytes이고, 다시 고르면 SAVED다.

## 5. 시험 배치·fixture·시간

| 파일 | 단위 | 새 행 |
|---|---|---|
| `tests/unit/test_device_policy.py` | 1 | RB 12 |
| `tests/integration/test_device_policy.py` | 1 | RR 28(fake submit), UO 14, PF 10, RT 8, X-B1·X-B3 |
| `tests/ui/test_device_policy_ui.py` | 2(01b의 ui:700 1곳은 1) | KB 32, RG 4, X-B2, U 45행·X-01 재기대 |

- **RV-02(GD-P16b-08 적용 시):**
  - KB·RG·X-B2는 행마다 새 Library·새 창(function 범위)으로 시작한다. `timer.stop()`과 settle 뒤 `deletion_history_status() == {"status": "READY", "code": ""}`를 단언한다.
  - module 범위 창(`uenv` 꼴)을 쓰려면 TEST-G16S-AUDIT-01의 `audit()`(ui:264-275)를 행마다 부른다.
  - 의도적 손상 행(PF·UO INVALID)도 사건 전에는 READY를 단언한다.
- **conftest:** TEMP 실제 store 규칙은 유지한다(G16 결정 3). 실제 `%LOCALAPPDATA%` 접근은 0이고, 시험 뒤 실제 경로가 없음을 확인한다(G16 검토 §2 관례).
- **시간:**
  - 재시도·재조회 행은 fake monotonic만 쓴다. 실제 시간은 X-B1 하나다(~5 s).
  - 새 행 전체 목표는 +20 s 안(G16 기존 3파일 19.9 s + 20 s)이다.
- **ID 감사:** 수집된 매개변수 ID를 손 집합과 대조한다(missing·duplicate·extra·skip 0, G16 §10.5 방식).

## 6. 게이트(단위별)

| 게이트 | 단위 1 | 단위 2 |
|---|---|---|
| 경우의 수를 코드보다 먼저 봉인 | 이 문서의 RB·RR·UO·PF·RT 절 | KB·RG 절(RG 실측 뒤 봉인) |
| BASE FAIL → 후보 PASS | RB 일시·RR·UO·PF 행 BASE FAIL, RT는 BASE PASS(제품 동작 이미 맞음) | KB 확정 없음·Tab 행 BASE FAIL, U 45행 재기대 BASE FAIL |
| LF·CRLF, 반복 | 새 행 LF 3회·CRLF 1회 | 같음 |
| 변이 | PM-01~13 + GM8 | PM-14~19 |
| 관련 모듈 회귀 | G16 3파일 + tests/ui 정책 사용 모듈 | 같음 + a11y(HEAVY) |
| 정적 | ruff·format·mypy | 같음 |
