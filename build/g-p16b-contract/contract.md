# G-P16b 계약 초안 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·키보드 저장 시점(G16R-01~04)

- **상태:** DRAFT(작성자 초안, root 결정 전). 작성자 rcy-claude-pb(w5:pB), root 배정 r51.
- **기준:** main `e76cf5630f30049a5f2cb3e741fb73016c19607a`. 아래 file:line은 모두 이 commit의 `git show` 기준이다.
- **근거:**
  - `docs/collaboration/assignments.md:541`(G16b PLANNED, 쓰기 범위 "app/device_policy.py, ui/main.py, G16 시험, g16 문서")
  - `docs/reviews/g16-device-policy-review.md:40-96`(G16R-01~04, 반례 A~D, GM8)
  - `docs/testing/g16-device-policy-cases.md`(G16 계약 §2.2·§2.3·§10.3 결정 1~10, 분모 636)
  - `docs/reviews/test-g16s-audit-01-review.md`(S fixture 영수증 구동 규칙)
  - `build/d06-onboarding/next-wave-survey.md` §10
  - 코드 사실 조사 `research/code-facts.md`(하위 에이전트, 작성자가 표본 대조)
- **불변(G16에서 그대로):**
  - 녹음·시작·AI guard와 독립이다.
  - 설정 I/O는 전용 직렬 worker에서만 한다.
  - 안전 실패는 CPU_ONLY다.
  - 미래 형식과 손상 파일은 보존한다.
  - 정책은 새 snapshot에만 적용하고, config_key는 바꾸지 않는다.
  - 복원은 AI 요청·준비·Job·dispatch를 만들지 않는다.
  - 네트워크는 0이다.
  - 비밀·SQLite·로그·내보내기에 정책 원문은 0이다.

## 1. 재감사(e76cf56) — 다섯 항목 모두 OPEN

store·정책 UI 코드는 G16 검토 tree 이후 바뀌지 않았다. `device_policy.py` sha256 `5d0921c9b50b…`가 검토 문서 9행과 같다. 그래서 검토의 실측 반례가 그대로 적용된다.

| ID | 현재 동작(근거) | 판정 |
|---|---|---|
| G16R-01a 시작 읽기 고착 | ① 설정 파일 열기·읽기(`PolicyIo.read` :181-188)에는 재시도가 없다. 공유 거부는 바로 `load`의 `except OSError`(:302-303)로 가서 UNAVAILABLE/IO_ERROR가 된다. 협력 잠금만 2 s 상한 재시도한다(`_acquire` :414-435). ② `store.load()` 호출은 controller `start()`(:552-565)의 한 곳뿐이고, `start()`는 생성자에서 1회다(main.py:210). `_tick`(main.py:1440-1483)에는 정책 경로가 없다 | OPEN |
| G16R-01b 미관측 저장 덮기 | load가 UNAVAILABLE이면 revision이 None이다(:298-303). `chain.adopt(None)`(:560) 뒤 사용자 선택은 `save(observed_revision=None)`(:585-597)로 간다. `_write_locked`는 `observed is not None`일 때만 비교한다(:370-371). 그래서 다른 writer의 RESTORED 값을 CONFLICT 없이 덮는다(검토 반례 B) | OPEN |
| G16R-02 위치 상위가 파일 | `check_path`가 FileNotFoundError 구성요소를 건너뛴다(`storage/_safe.py:122-125`). Windows에서 파일 아래 경로는 FileNotFoundError라, 잠금 열기(:425-428)와 읽기(:182-185)가 "부재"로 처리해 DEFAULT/ABSENT(:307-308)가 된다. 저장은 `_make_parent`에서 실패해 SAVE_FAILED가 된다(검토 반례 D) | OPEN |
| G16R-03 replace 재시도 무시험 | `_replace`(:391-404)는 PermissionError를 `lock_timeout`까지 0.01 s 간격으로 재시도한다. 시험 W 가족의 replace fault는 영구다(integration:90-94). sleep·호출 수 단언이 없어 GM8(재시도 제거)이 생존했다 | OPEN(시험 항목) |
| G16R-04 닫힌 콤보 훑기 저장 | `activated`가 저장이다(main.py:363 → `_policy_activated` :1375-1379 → `select(user=True)` → `_request_save`). Qt는 닫힌 콤보의 화살표마다 `activated`를 낸다. 시험이 이 동작을 기대로 고정한다: U Arrow·poll "new" 45행(ui:757-772, 812-828), X-01(ui:903-906) | OPEN |

## 2. 범위, 단위 분할, 직렬 조건

| 단위 | 항목 | 쓰기 파일(제안) | 착수 조건 |
|---|---|---|---|
| **G-P16b-1(store·controller)** | 01a 중 load 안 상한 재시도와 controller의 재조회 API(배선 없이), 01b, 02, 03 행 | `src/recoryn/app/device_policy.py`, `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py`(01b 의미 변경에 걸리는 1곳, ui:700), `docs/testing/g16-device-policy-cases.md` | main.py를 건드리지 않으므로 ui/main.py 사슬과 독립이다. 착수 시 main의 그 시점 commit을 BASE로 고정한다 |
| **G-P16b-2(UI 배선)** | 01a 중 '나중에 다시 읽기' 계기, 04 훑기·확정 구분 | `src/recoryn/ui/main.py`(정책 블록만), `tests/ui/test_device_policy_ui.py`, g16 사례 문서 | ui/main.py는 X1(c5055bd) → GS-P01b(8e4e533) → G-P12c r2 → GS-P01c 사슬 **뒤에 직렬**로 온다. 구현 BASE와 행 번호는 그 시점에 다시 고정한다(이 문서의 main.py 줄 번호는 e76cf56 기준) |

- **사슬과의 겹침(사실):**
  - X1·GS-P01b는 정책 블록을 바꾸지 않는다. 블록 hash는 같고 줄만 옮겨진다(code-facts §8: 1329 → 1422 등).
  - 인접은 두 곳이다: 생성자 175/176, closeEvent 1500/1504.
  - `_tick`은 X1과 GS-P01b가 모두 바꾸는 함수다. 그래서 G-P16b-2는 `_tick`을 건드리지 않는 배선을 기본으로 한다(C-R2b).
- **범위 밖:**
  - Narrator 실사용(외부 게이트)
  - 네트워크 드라이브·폴더 리디렉션·로밍 프로필
  - POSIX의 NotADirectoryError 경로 실측. 계약은 플랫폼 중립으로 쓰되, 시험은 Windows 실측 행만 정식으로 둔다(GD-P16b-06)

## 3. 계약 조항

### C-R1 읽기 일시 거부의 상한 재시도(G16R-01a 일부, G-P16b-1)

- `load()`에서 설정 파일 열기·읽기의 `PermissionError`(Windows 공유 거부)는 `lock_timeout`(기본 2.0 s)과 같은 주입 monotonic 상한 안에서 0.01 s 간격으로 다시 시도한다.
  - 상한 안에 풀리면 정상 관측 결과를 낸다(DEFAULT·RESTORED·INVALID·FUTURE_VERSION).
- 상한을 넘으면 `UNAVAILABLE`이고 reason은 새 닫힌 code `READ_BUSY`다(GD-P16b-02). `IO_ERROR`는 그 밖의 OSError용으로 남긴다.
- 재시도하지 않는 것:
  - FileNotFoundError(부재)
  - `_Unavailable` 계열(PATH_NOT_LOCAL·PATH_NOT_ABSOLUTE·PATH_UNSAFE·LOCATION_UNAVAILABLE)
  - ValidationError
- 잠금 대기(최대 2 s)와 읽기 재시도(최대 2 s)는 각각 상한을 가진다. 한 load의 최악 시간은 약 4 s이고 설정 worker에서만 흐른다. GUI·녹음은 기다리지 않는다(G16 결정 1·검토 반례 A 유지).
- 재시도는 그 호출 안에서만 일어나고 지속 상태를 남기지 않는다(`_replace` docstring과 같은 원칙).

### C-R2 시작 읽기 실패 뒤 나중에 다시 읽기(G16R-01a 나머지)

**C-R2a controller(G-P16b-1, 배선 없이 API만).**
- `PolicyController`에 재조회 일정을 둔다.
  - 대상: 마지막 읽기 결과가 `UNAVAILABLE`이고 reason이 일시 code 집합 `{LOCK_TIMEOUT, READ_BUSY}`(GD-P16b-02)에 속하며, 아직 저장 응답을 받지 않은 상태다.
  - 일정: 주입 시계 기준 backoff 5 s → 15 s → 45 s, 최대 3회(GD-P16b-03)이고, 그 뒤 멈춘다.
- 재조회는 시작 load와 같은 직렬 worker에서 같은 `store.load()`를 쓰고, FIFO로 `chain.adopt(result.revision)`를 한다.
- 결과 적용은 기존 `_loaded` 규칙을 따른다.
  - 재조회 요청 뒤 저장 요청이 있었으면(ticket 변화) 상태를 덮지 않는다.
  - 시작 뒤 사용자·프로그램 선택이 있었으면(generation 변화) 현재 정책을 바꾸지 않고, `read_state`·`file_policy`·chain revision만 갱신한다.
  - 선택이 없었으면 RESTORED 정책을 현재 실행의 **새 요청에만** 적용한다(늦은 복원, GD-P16b-04).
- 재조회는 저장·AI 요청·준비·Job·dispatch·consent를 만들지 않는다.
- 알림:
  - 재조회 성공(RESTORED·DEFAULT·INVALID·FUTURE)은 상태가 바뀌었을 때만 기존 politeness 규칙대로 한 번 알린다. DEFAULT는 알리지 않던 규칙을 유지한다.
  - 같은 UNAVAILABLE이 반복되면 다시 알리지 않는다(`_emit` 중복 억제 유지).
- 영구 code(PATH_*, LOCATION_UNAVAILABLE, IO_ERROR)는 재조회하지 않는다.
- 창이 닫히면 일정을 버린다(CLOSED). 시작된 재조회 응답은 무시한다.

**C-R2b UI 배선(G-P16b-2).**
- main.py 정책 블록이 single-shot `QTimer` 하나로 controller의 다음 재조회 시각을 깨운다. `_tick`에는 넣지 않는다. 사슬의 `_tick` hunk와 충돌하지 않게 하기 위함이다.
- 타이머는 창 닫기에서 멈춘다.
- 사용자에게 재시도 중임을 알리는 문구는 GD-P16b-05에서 정한다. 권고: UNAVAILABLE 문구 끝에 " · 잠시 뒤 다시 확인합니다"를 붙이고, 마지막 시도 뒤에는 뺀다.

### C-R3 revision 미관측 저장은 덮지 않는다(G16R-01b, G-P16b-1)

- store의 `save(policy, *, observed_revision=None)`와 `reset_invalid(..., observed_revision=None, ...)`의 None은 "이 호출자는 현재 파일을 관측하지 못했다"를 뜻한다(GD-P16b-01 권고안).
  - 잠금 안의 재관측(`_write_locked`)이 `DEFAULT`(파일 없음, ABSENT)이면 일반 저장은 진행한다. 덮을 대상이 없기 때문이다(GD-P16b-01 (b)).
  - 파일이 있으면(RESTORED·INVALID·FUTURE_VERSION) 쓰지 않는다.
    - RESTORED → `CONFLICT`, reason 새 code `UNOBSERVED`, `current`에 새 관측
    - FUTURE_VERSION → 지금처럼 `REFUSED/FUTURE_VERSION`
    - INVALID 위 일반 저장 → 지금처럼 `REFUSED/RESET_REQUIRED`
    - INVALID 위 reset → `CONFLICT/UNOBSERVED`(확인 재설정도 관측 뒤에만)
- 같은 정책이어도 CONFLICT다. 멱등 생략(:372-374)은 관측이 있을 때만 적용한다.
- controller는 CONFLICT 응답의 `current`를 채택한다(:646-649 기존 경로). 사용자가 다시 고르면 새 관측 revision으로 저장한다. 대기 중이던 저장은 `chain.conflicted`로 자동 덮기 없이 CONFLICT다(기존).
- 표시:
  - state는 CONFLICT(ASSERTIVE)다.
  - 문구는 reason UNOBSERVED일 때 "다른 곳에서 바뀌었습니다" 대신 사실만 적는다. 권고: "저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: <label>). 다시 선택하면 저장합니다"(GD-P16b-05).
  - 기존 REVISION 문구는 그대로다.
- 기존 시험 영향:
  - "None = 맹목 저장"을 쓰는 다른 앱 흉내·덮기 기대가 있다: integration:285·372·506·521, ui:700, integration:611(reset).
  - 이들은 명시 관측 revision(`store.load().revision`) 또는 ABSENT를 넘기도록 고친다. 고친 뒤에도 그 행의 원래 의도(다른 앱 저장, 일시 거부 해제 뒤 저장 등)를 유지한다.

### C-R4 설정 위치 상위가 파일이면 UNAVAILABLE(G16R-02, G-P16b-1)

- 다음 구성요소 중 하나라도 존재하고 디렉터리가 아니면, load는 `UNAVAILABLE` + reason `PATH_UNSAFE`(GD-P16b-06: 기존 code 재사용 권고)이고 save·reset은 `FAILED` + 같은 reason이다.
  - `LOCALAPPDATA`
  - `…\Recoryn`
  - `…\Recoryn\preferences`
- 판정은 열기 전에 lstat로 한다. 비로컬 판정(:275-280) 뒤, 잠금·읽기 전이다. 파일 생성이나 디렉터리 생성은 하지 않는다.
- 설정 파일 자리(`device-policy.json`)가 디렉터리이거나 일반 파일이 아닌 경우도 같은 결과다. 지금은 열기 오류로 IO_ERROR가 날 것으로 읽힌다. 실측으로 고정한다.
- 영구 code이므로 C-R2 재조회 대상이 아니다.
- 표시는 기존 UNAVAILABLE 문구("설정 위치 확인 필요 · 저장된 설정을 읽지 못함")와 ASSERTIVE 알림이다. DEFAULT로 보이지 않는다.

### C-R5 replace 일시 거부 행(G16R-03, G-P16b-1, 시험만)

- 제품 동작은 그대로다(:391-404).
- 시험이 고정할 것:
  - fake monotonic과 fake io로 "PermissionError k회 뒤 성공"이 SAVED가 되고, replace 호출 k+1회, sleep k회(각 0.01)이며, 원본은 replace 전까지 그대로다.
  - 누적 시간이 상한을 넘으면 FAILED/WRITE_FAILED이고 TEMP가 정리된다.
  - 그 뒤 새 저장은 SAVED다(지속 상태 없음).
  - PermissionError가 아닌 OSError는 재시도 없이 FAILED다.

### C-R6 닫힌 콤보의 훑기와 확정 구분(G16R-04, G-P16b-2)

- **훑기 입력:** 목록이 닫힌 정책 콤보에서 일어나는 다음 입력이다.
  - ↑·↓·PageUp·PageDown·Home·End 키
  - 마우스 휠
  - 글자 타입어헤드
- 이 입력으로 index가 바뀌면 G16 결정 5대로 **현재 실행에 즉시 적용**한다(`currentIndexChanged` → `select(user=False)`). 그러나 **저장하지 않고 "저장됨"을 알리지 않는다.**
  - 상태 문구는 새 GUI 상태 `BROWSING`이다. 권고: "현재 실행: <label> · 선택 중 · Enter로 저장"(GD-P16b-07).
  - 알림은 하지 않는다. 콤보 값 변화는 낭독기가 자체 접근성 이벤트로 읽는다.
- **확정 입력:** 다음 중 하나다.
  - 닫힌 콤보의 Enter/Return
  - 열린 목록에서 항목 선택(마우스 클릭, Enter)
  - 훑기 중 초점 이탈(Tab 등 FocusOut)
  - 훑기 중 창 닫기(GD-P16b-07: 닫기 전 확정 저장 1회를 시작하고, shutdown이 기다린다)
- 확정은 지금의 `activated` 저장과 같다: `select(user=True)`, 같은 bytes면 멱등 생략, 알림 규칙 유지.
- **구현 원칙:**
  - `PolicyComboBox`가 훑기 입력을 표시해, 그로 인한 `activated`를 확정에서 뺀다.
  - 코드가 직접 보내는 `activated.emit()`(시험 helper `select()`·`establish`·`Closed`)과 목록 선택은 지금처럼 확정이다. 그래서 S 180행 등 helper 기반 행의 기대는 그대로다.
- 훑기 뒤 원래 값으로 돌아와 확정하면 저장 요청은 1회지만 멱등 생략으로 쓰기는 0이다. 알림은 (SAVED, p) 키 규칙을 따른다.
- 복원·poll·Tab만 이동(값 변화 없음)·G-P07 정책 탐색은 지금처럼 저장하지 않는다.
- **바뀌는 기존 기대:**
  - G16 결정 6("화살표도 사용자 선택으로 저장")을 대체한다.
  - U 가족의 Arrow 18행과 poll "new" 36행(합집합 45행)은 "훑기 → 저장 0, 그 뒤 확정 → 저장 1"로 다시 쓴다.
  - X-01은 ↓ 뒤 Enter로 저장한다.

### C-R7 공통

- 새 reason code(`READ_BUSY`, `UNOBSERVED`)와 새 GUI 상태(`BROWSING`)는 닫힌 집합에 더하고, `status_text` 사전에 문구를 둔다. 지금 사전 조회는 항목이 없으면 KeyError다(:466-482).
- 오류 본문에 경로·예외 문자열을 노출하지 않는다(G16 §2.2 유지).
- 알림은 G-P12 adapter(`a11y.qt_announce`)를 그대로 쓴다. 공용 kind 표는 바꾸지 않는다.

## 4. root 결정 요청

| ID | 결정 | 선택지 | 권고와 이유 |
|---|---|---|---|
| GD-P16b-01 | 미관측 저장 표현 | (a) store의 None 의미를 "미관측"으로 바꾼다(구조 보장, 시험 6곳 갱신) / (b) controller만 새 sentinel `UNOBSERVED`를 넘기고 store의 None은 맹목 저장으로 둔다(시험 영향 최소) | **(a).** 현재 docstring도 None을 "no earlier observation"이라 정의한다. 어떤 caller도 맹목 덮기를 할 수 없게 하는 편이 계약 §2.2 "새 파일을 옛 확인으로 덮지 않음"과 맞다. 부속 결정: 파일이 없을 때는 미관측이어도 저장 허용(덮을 대상 없음) |
| GD-P16b-02 | 일시 code 집합과 새 code | `{LOCK_TIMEOUT, READ_BUSY}` / IO_ERROR 전체 포함 | **`{LOCK_TIMEOUT, READ_BUSY}`.** IO_ERROR는 원인이 열려 있어 자동 반복의 근거가 약하다. READ_BUSY는 재시도 뒤에도 남은 PermissionError만 가리킨다 |
| GD-P16b-03 | 재조회 일정 | 5·15·45 s 3회 / 주기 무한 / 수동만 | **5·15·45 s 3회.** 무한 주기는 협력 잠금이 오래 잡힌 실행에서 불필요한 I/O다. 수동만은 G16R-01a의 '나중에 다시 읽기'를 사용자 행동에 기댄다. 사용자가 다시 고르면 C-R3 경로가 관측을 겸한다 |
| GD-P16b-04 | 늦은 복원이 현재 정책을 바꾸는가 | 사용자 선택이 없었으면 바꾼다 / 표시만 하고 바꾸지 않는다 | **바꾼다(새 요청에만).** 사용자가 저장한 선택을 이번 실행에서도 따르는 것이 G-P16 목적이다. 소급 금지·config_key 불변은 C00 ③대로 유지한다 |
| GD-P16b-05 | 새 문구 | 재시도 안내 꼬리, UNOBSERVED CONFLICT 문구 | §3의 권고 문구. 손 리터럴로 고정한다 |
| GD-P16b-06 | 위치 문제 code | PATH_UNSAFE 재사용 / 새 code `LOCATION_NOT_DIRECTORY` | **재사용.** 사용자에게 같은 "설정 위치 확인 필요"이고, 닫힌 code를 늘리지 않는다. POSIX 경로는 시험 대상 밖으로 명시한다 |
| GD-P16b-07 | 훑기·확정 | 확정 입력 집합, 창 닫기 때 훑기 확정 여부, BROWSING 문구 | **Enter·목록 선택·FocusOut·창 닫기(확정 저장 1회).** 닫기에서 버리면 사용자가 마지막으로 본 값과 다음 시작 값이 달라진다 |
| GD-P16b-08 | RV-02(GS-P01 r4 영수증 전제) 적용 | G-P16b UI 행에 적용 / 미적용 | **적용.** RR·KB UI 행은 행마다 새 Library·창으로 시작해 `deletion_history_status() == READY`를 단언한다. module 범위 창을 쓰면 TEST-G16S-AUDIT-01의 `audit()`를 행마다 부른다. 이 행들은 Job 전이가 없어도 30 s 경계를 넘을 수 있는 module fixture를 만들지 않는다 |
| GD-P16b-09 | 단위 분할 | 1단위 / **G-P16b-1·2로 분할** | **분할.** store 쪽(01a 일부·01b·02·03)은 main.py 사슬과 무관해 지금 진행할 수 있다. UI 배선(01a 계기·04)만 사슬 뒤 직렬이다 |

## 5. 미검증·한계

- Narrator 실사용, 열린 목록(Alt+↓)에서 Qt 확정 신호의 세부(마우스·키), 휠의 `activated` 발생은 Qt 동작이다. G-P16b-2 착수 때 실측으로 먼저 고정한다(cases RG 행).
- G16R-02의 save 예외 형, `device-policy.json`이 디렉터리일 때의 결과, `%LOCALAPPDATA%\Recoryn`이 파일일 때 `run()` 기본 library root 쪽 동작은 실측하지 않았다.
- RV-02 정본은 버전 관리 밖(`build/gs-p01-contract/r4/contract.md:73-90`)이다. 공개 판에 들어간 형태는 GS-P01b 공개 문서를 따른다.
- 이 초안은 구현·실행 0이다. 줄 번호는 e76cf56 기준이고, G-P16b-2는 착수 시 다시 고정한다.
