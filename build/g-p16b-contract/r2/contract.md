# G-P16b 계약 r2 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·훑기와 확정(G16R-01~04)

- **상태:** DRAFT r2(작성자 rcy-claude-pb). r1(`../contract.md` `6254a629…`)을 대체한다.
- **반영 근거:** 비작성자 검토 R1(`../review-root-r1/report.md` `b3f6b2d7…`, CHANGES_REQUESTED S2 5 / S3 9)과 root 판정 `../decisions-r1.json` `d6f3ac10…`. 발견별 처리는 `response.md`에 있다.
- **기준:** main `e76cf5630f30…`. file:line은 이 commit 기준이다(main.py는 단위 2 착수 때 다시 고정).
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

## 1. 재감사(e76cf56) — 다섯 항목 모두 OPEN

r1 §1과 같다. 검토 R1 §1이 독립적으로 같은 판정을 냈다.

| ID | 핵심 근거 |
|---|---|
| G16R-01a | `PolicyIo.read`(:181-188)에 재시도가 없다. `start()`(:558-561)는 생성자(main.py:210)에서 1회뿐이다 |
| G16R-01b | `_write_locked`가 `observed is not None`일 때만 비교한다(:370-371) |
| G16R-02 | `check_path`가 FNF 구성요소를 건너뛴다(`_safe.py:122-125`). 읽기 FNF는 DEFAULT다 |
| G16R-03 | `_replace`(:391-404)를 고정하는 행이 없다(GM8 생존) |
| G16R-04 | `activated`가 저장이다(main.py:363, :1375-1379) |

## 2. 단위 분할과 공개 순서(GD-P16b-09, decisions-r1 order)

| 단위 | 파일 집합(닫힘) | 착수·공개 |
|---|---|---|
| **G-P16b-1** | `src/recoryn/app/device_policy.py` **전체**: store, controller 상태기계, 재조회 일정 API, 훑기·확정 API, 문구, 우선순위 규칙. 더해서 `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py`의 01b 영향 1곳(ui:700), `docs/testing/g16-device-policy-cases.md` | 지금 착수할 수 있다. 공개는 지금의 main.py 사슬(X1 → GS-P01b → G-P12c)이 main에 오른 뒤다(사슬 재QA 없음) |
| **G-P16b-2** | `src/recoryn/ui/main.py`의 정책 블록 **배선만**(single-shot QTimer, `PolicyComboBox` 입력 분류, closeEvent 확정), `tests/ui/test_device_policy_ui.py`, g16 문서 | GS-P01c 공개와 G-P16b-1 공개 **뒤**. G-P16b-1의 API에 의존한다. BASE와 행 번호는 착수 때 다시 고정한다 |

- 사슬 3개 commit과 GS-P01c 후보는 단위 1 파일을 건드리지 않는다(검토 R1 §2 확인).
- 단위 2는 `_tick`을 건드리지 않는다(사슬의 `_tick` hunk와 분리).
- `ui/ai_bridge.py`는 어느 단위에도 없다.
  - `POLICY_DESCRIPTION`(ai_bridge.py:164-169) "직접 고른 정책은 이 PC 사용자 설정에 저장됩니다"는 확정 시점 저장 뒤에도 사실이라 바꾸지 않는다.
  - 낡은 안내 `_ANNOUNCEMENT_TEXT["RESOURCE_POLICY_UNVERIFIED"]`(:50-54)의 "앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다"는 후속 **DEF-G16-GUIDE**(S3, ai_bridge.py 소유, G11b 공개 뒤)다.

## 3. 계약 조항 — 단위 1(`device_policy.py`)

### C-R1 load의 읽기 일시 거부 상한 재시도(GD-P16b-02)

- **위치:** 재시도는 `load()` 경로의 관측(`_observe`의 `io.read`)에만 둔다. save·reset의 잠금 안 사전 관측(`_write_locked` :362)은 재시도하지 않고 지금처럼 `FAILED/IO_ERROR`다(RB-13·14).
- **잠금:** load는 협력 잠금을 쥔 채(`_acquire(create=False)` 성공 시) 관측한다. 따라서 읽기 재시도 동안 같은 경로의 협력 writer는 기다린다. 잠금 파일이 없으면 잠금 없이 읽는다(BASE :425-428).
- **deadline 둘:** 잠금 대기와 읽기 재시도는 **각각** `lock_timeout`(2.0 s) deadline을 가진다. 읽기 deadline은 잠금을 얻은 뒤 첫 읽기 시도 때 시작한다. 하나의 deadline을 공유하는 변이는 PM-25다.
- **대상:** `PermissionError`만 재시도한다. Windows에서 공유 위반과 ACL 거부는 둘 다 PermissionError라 구별하지 않는다. 그래서 ACL 거부도 재시도한 뒤 `READ_BUSY`가 되고, C-R2의 재조회 3회 뒤 멈춘다(문서화된 한계).
- **결과:** 상한 안에 풀리면 정상 관측을 낸다. 상한을 넘으면 `UNAVAILABLE`/`READ_BUSY`(새 닫힌 code)이고, 그 밖의 OSError는 `IO_ERROR`다.
- **재시도하지 않는 것:** FNF(부재), `_Unavailable` 계열, ValidationError
- **최악 시간:** 한 load는 잠금 2 s + 읽기 2 s 안이며 worker에서만 흐른다.

### C-R2 시작 읽기 실패 뒤 재조회(GD-P16b-03·04, R1-01 반영)

- **일정 대상:** 마지막 읽기 결과가 UNAVAILABLE이고 reason이 `{LOCK_TIMEOUT, READ_BUSY}`이며, **시작 뒤 save·reset 요청이 0회**(controller `_ticket == 0`)일 때만 일정을 둔다.
- **일정(주입 시계, 손 표):**
  - 시작 load 결과를 GUI에서 처리한 시각 t0 기준으로 1차는 t0 + 5 s다.
  - 2차는 1차 결과 처리 시각 + 15 s, 3차는 2차 결과 처리 시각 + 45 s다.
  - 3차 결과도 일시 code이면 멈춘다(재시도 0).
- **정지 조건:**
  1. save·reset 요청(ticket 증가). 요청 즉시 일정을 취소하고, 이미 제출된 재조회의 결과는 상태를 덮지 않는다(기존 ticket 규칙).
  2. 일시가 아닌 결과(DEFAULT, RESTORED, INVALID, FUTURE_VERSION, 영구 code)
  3. 창 닫힘(CLOSED)
  4. 3회 소진
- **worker 쪽 채택:** 재조회 work는 `chain.lock` 안에서 `chain.revision is None and not chain.conflicted`일 때만 `adopt(result.revision)`한다. 아니면 결과만 돌려주고 채택하지 않는다(R1-01 반례의 `conflicted` 소거 차단, PM-21).
- **닫힘:** 재조회 work는 시작할 때 controller의 닫힘 flag를 보고, 닫혔으면 store I/O 없이 끝난다(R1-14, PM-28).
- **결과 적용(GUI):** §3 C-R7 우선순위 표를 따른다. 늦은 복원 조건(GD-P16b-04):
  - 시작 뒤 save 요청 0이고 generation이 그대로이며 BROWSING이 아닐 때만 RESTORED 정책을 현재 실행의 **새 요청에** 적용한다. POLITE 알림은 1회다.
  - 적용은 `notify` → main.py `_show_policy`의 `_policy_applying` guard 경로이므로 선택 이벤트를 다시 만들지 않는다.
- **API(단위 2가 쓰는 것):**
  - `next_retry_at() -> float | None`: 예약된 다음 재조회 시각(주입 시계 기준). 없으면 None
  - `poll_retry(now: float) -> bool`: 시각이 됐고 조건이 맞으면 재조회를 제출하고 True. 아니면 False
- **영구 code(재조회 안 함):** `PATH_NOT_LOCAL`, `PATH_NOT_ABSOLUTE`, `PATH_UNSAFE`, `LOCATION_UNAVAILABLE`, `IO_ERROR`

### C-R3 미관측 저장은 덮지 않는다(GD-P16b-01, R1-04·08 반영)

- **서명:** `save(policy, *, observed_revision)`와 `reset_invalid(policy, *, observed_revision, confirmed)`의 `observed_revision`은 **기본값 없는 필수 keyword**다. None은 "관측하지 못함"을 뜻한다.
- **잠금 안 재관측 결과에 따른 동작(None일 때):**

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재(DEFAULT) | 저장(덮을 대상 없음) | CONFLICT/NOT_INVALID(지금과 같음) |
| RESTORED | **CONFLICT/`UNOBSERVED`**, current = 새 관측, 쓰기 0(같은 정책이어도) | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED(지금과 같음) | **CONFLICT/`UNOBSERVED`**, 쓰기 0 |
| FUTURE_VERSION | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |

- **controller 채택:** CONFLICT와 **REFUSED** 응답의 `current`를 모두 사슬에 채택한다(`chain.adopt(current.revision)`, R1-04). 그래서 미관측에서 RESET_REQUIRED를 받은 뒤의 확인 재설정은 관측 revision으로 비교되어 한 번에 진행된다(UO-15).
- **controller 상태:**
  - CONFLICT/UNOBSERVED에서 current가 INVALID이면 상태를 INVALID로 둔다(재설정 활성). FUTURE이면 FUTURE_VERSION으로 둔다.
  - current가 RESTORED일 때만 CONFLICT 표시를 한다(사실과 다른 "다시 선택하면 저장합니다" 방지).
- **대기 저장:** `chain.conflicted` 상태의 대기 저장은 사슬이 기억한 **원래 reason**(REVISION 또는 UNOBSERVED)으로 CONFLICT를 낸다(R1-09, PM-27).
- **01b 영향 기존 시험(정정, R1-08):** integration 285·372·498·506·521, ui 700. 이들은 명시 관측 revision(`store.load().revision`) 또는 ABSENT를 넘기게 고치고 행 의도는 유지한다. integration 611(`reset_invalid(None, confirmed=True)` → 기대가 바뀌지 않음)은 영향이 없다.

### C-R4 위치 구성요소가 비디렉터리면 UNAVAILABLE(GD-P16b-06, R1-07 반영)

- **판정 대상 자리 5개:** `LOCALAPPDATA`, `…\Recoryn`, `…\preferences`, 설정 파일 자리(`device-policy.json`), 잠금 자리(`LOCK_NAME = "device-policy.lock"`, :39)
  - 앞의 셋은 존재하고 디렉터리가 아니면 비정상이다.
  - 설정 파일·잠금 자리는 존재하고 일반 파일이 아니면 비정상이다.
- **결과:**
  - load: `UNAVAILABLE`/`PATH_UNSAFE`
  - save·reset: `FAILED`/`PATH_UNSAFE`
  - 잠금 자리가 디렉터리일 때 지금은 `try_lock`이 busy로 보아 LOCK_TIMEOUT으로 잘못 분류된다(:228-232). r2는 이를 PATH_UNSAFE로 바로잡는다(PM-24).
- **판정 순서:** 비로컬 판정(:275-280) 뒤, 잠금·읽기 전에 lstat로 한다. 비로컬(UNC·network 매핑)이면 lstat을 하지 않는다(PF-17, 보조 단언). 생성은 0이다.
- 영구 code이므로 재조회하지 않는다.

### C-R5 replace 일시 거부 행(G16R-03, 시험만)

r1과 같다. 제품은 바꾸지 않는다. 시계 모델은 cases §1.3을 따른다.

### C-R6 훑기·확정 상태기계(controller, GD-P16b-07)

- **API:**
  - `browse(policy)`: 현재 실행에 즉시 적용(generation +1), 상태 `BROWSING`, 저장 0, 알림 0
    - 처음 들어갈 때 `origin`(직전 확정·복원 값)과 그때의 표시 상태를 기억한다.
  - `commit()`: 현재 값을 확정 저장 요청으로 보낸다(`_request_save`). BROWSING을 끝낸다.
    - 훑기 없는 commit(Enter만)도 현재 값 저장 요청이다. 같은 bytes면 store가 멱등 생략한다.
  - `revert()`(Escape): `current ← origin`, 저장 0. 표시는 그동안 갱신된 그림자 상태(C-R7)이고, BROWSING을 끝낸다. 훑기 동안 load·재조회가 RESTORED를 냈으면 그 정책이 origin을 대신한다(R2-I3: "훑기가 없었다면 보였을 상태"). 저장 응답은 origin을 바꾸지 않는다.
  - 기존 `select(policy, *, user)`는 유지한다.
    - `user=True` = `browse(policy)` 후 `commit()`. 목록 선택·코드의 `activated.emit()` helper가 이 경로다.
    - `user=False` = `browse(policy)`(**r2 해석, response 참조**).
- **확정 입력(단위 2가 분류해 부른다):**
  - ① Enter(닫힌 콤보. `activated`가 없으므로 `PolicyComboBox`가 직접 처리한다)
  - ② 열린 목록에서 항목 선택(`activated`)
  - ③ busy 검사 뒤의 창 닫기
  - ④ FocusOut 이유 Tab·Backtab·Mouse·Shortcut
- **확정 아님:** FocusOut 이유 Popup·ActiveWindow·Other. Escape는 `revert()`다.
- **훑기 입력:** 닫힌 콤보의 ↑·↓·PageUp·PageDown·Home·End, 휠, 타입어헤드. 또한 복원이 아닌 프로그램 `currentIndexChanged`다(r2 해석).

### C-R7 응답 우선순위 표(R1-02 반영)

모든 load·재조회·save·reset 응답은 요청 때의 generation과 ticket을 지닌다.

| 도착 때 상태 | 응답 | 처리 |
|---|---|---|
| CLOSED | 모두 | 무시(기존) |
| ticket이 바뀜(그 뒤 새 save·reset 요청) | 모두 | 무시(기존). 단 worker 사슬 채택은 C-R2·C-R3 규칙대로 이미 일어났다 |
| **BROWSING** | load·재조회·save·reset | **파일 쪽만** 갱신한다: `read_state`, `file_policy`, 사슬 채택(규칙대로). 그리고 **그림자 상태**(BROWSING이 아니었다면 보일 상태)만 계산한다. 표시는 BROWSING 그대로이고 알림은 0이다. SAVED·RESTORED는 표시하지 않는다 |
| 그 밖, generation이 요청 때와 같음 | 모두 | G16 그대로: 상태 표시와 알림 규칙 |
| 그 밖, generation이 바뀜 | save·load | 파일 쪽만 갱신하고 SAVED·RESTORED는 표시하지 않는다. r2 해석에서 비복원 선택은 모두 BROWSING이므로 이 행은 복원 guard 경합 외에는 생기지 않는다 |

- **BROWSING을 끝낼 때:**
  - `commit()`: 그림자 상태를 버리고 SAVING으로 간다. 새 응답이 결과를 낸다.
  - `revert()`: 그림자 상태를 표시한다. 알림은 상태별로 다르다(R2-I2).
    - 긴급 상태(INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)이고 그 (상태, 정책)을 아직 알리지 않았으면 ASSERTIVE 1회다.
    - RESTORED(훑기 동안 알리지 않은 복원)는 POLITE 1회다.
    - SAVED와 그 밖은 0이다.

### C-R8 문구(GD-P16b-05, R1-09 반영)

- **형식:** `status_text(current, state, file_policy=None, *, reason=None, retrying=False)`다. controller가 `reason`(마지막 CONFLICT의 reason)과 `retrying`(재조회 예약 중)을 넘긴다. 전달 경로는 기존 `PolicyView.text`다.
- **전체 문장 손 리터럴:**
  - `<run>` = "현재 실행: " + label(current)
  - NOTE = ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)". current가 AUTO가 아닐 때만 붙는다(기존 :483-485).

| 상태·조건 | 문장 |
|---|---|
| BROWSING | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 있음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: " + label(file_policy) + "). 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 없음(controller로는 생기지 않음, `status_text` 직접 호출 행) | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason REVISION | 기존 문장 그대로 |
| UNAVAILABLE, retrying | `<run>` + " · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| UNAVAILABLE, 재조회 없음(영구 code나 3회 소진) | 기존 문장 그대로 |

## 4. 계약 조항 — 단위 2(`main.py` 배선)

- **C-W1 재조회 타이머:**
  - 정책 블록이 single-shot `QTimer` 하나를 둔다. `policy.next_retry_at()`에 맞춰 다시 걸고, 만료 때 `policy.poll_retry(monotonic())`를 부른다.
  - closeEvent의 busy 검사 뒤에 멈추고, 다시 걸지 않는다(PM-19). `_tick`에는 넣지 않는다.
- **C-W2 입력 분류:** `PolicyComboBox`가 다음을 분류해 controller를 부른다.
  - keyPress: Enter·Return → commit, Escape → revert(목록이 닫혀 있을 때)
  - 닫힌 상태의 탐색 키·휠·타입어헤드 → 그 뒤의 `currentIndexChanged`를 browse로 표시
  - `activated` 중 목록에서 온 것 → commit, 닫힌 키·휠에서 온 것 → 무시(이미 browse)
  - focusOutEvent의 이유 → commit 또는 무시
  - Qt 신호 사실은 착수 첫 행(RG)에서 실측으로 고정한다.
- **C-W3 닫기:** closeEvent 순서는 `if self.busy: return`(기존) → BROWSING이면 `policy.commit()` → `policy.close()`다. 닫기 지연의 상한은 시작된 저장 1회(잠금 2 s + replace 재시도 2 s)이고, 대기열의 재조회는 I/O 0이다(C-R2). 그래서 `waitForDone`은 최악 약 4 s 늦어진다.
- **C-W4 상태 표시:** 기존 `_show_policy`(:1347-1365)가 그대로 표시와 알림을 한다. BROWSING은 POLITE 대상이지만 controller가 알림을 요청하지 않으므로 알림은 0이다.

## 5. 결정(decisions-r1이 검토 §5 조건부 권고를 그대로 채택)

| ID | 채택 내용(이 계약의 조항) |
|---|---|
| GD-P16b-01 | store None = 미관측, 필수 keyword, REFUSED current 채택, 영향 목록 정정(C-R3) |
| GD-P16b-02 | 일시 code `{LOCK_TIMEOUT, READ_BUSY}`, READ_BUSY에 ACL 거부 포함 문서화(C-R1) |
| GD-P16b-03 | 5·15·45 s·3회, 기준 시각·간격의 fake 시계 손 표, 정지 조건(save·reset 요청, 비일시 결과, 창 닫기)(C-R2) |
| GD-P16b-04 | 늦은 복원: save 요청 0·generation 불변일 때만, POLITE 1회, `_show_policy` guard, AI 작업 0은 실제 창(RW)으로 확인(C-R2, §4) |
| GD-P16b-05 | 전체 문장 리터럴·NOTE·file_policy 없는 형·BROWSING과 확정 입력의 정합·전달 경로(C-R8) |
| GD-P16b-06 | PATH_UNSAFE 재사용, LOCALAPPDATA·잠금 자리 포함(C-R4) |
| GD-P16b-07 | 확정 = Enter·목록 선택·busy 검사 뒤 닫기·Tab/Backtab/Mouse/Shortcut FocusOut, Escape는 되돌리고 저장 0, R1-02 우선순위(C-R6·C-R7·C-W2·C-W3) |
| GD-P16b-08 | RV-02: KB·RG·RW·X-B2는 행마다 새 Library·창. RR은 UI가 아니다. U 45행은 근거 기록 또는 `audit()`. 시간 예산 재설정(cases §5) |
| GD-P16b-09 | 단위 분할과 파일 집합 재정의(§2) |

## 6. 미검증·한계

- Qt 신호 사실(닫힌 Enter의 `activated` 없음, 휠의 `activated`, FocusOut 이유, Space·F4 목록 열림)은 단위 2 착수 첫 행 RG 6개로 실측한다. 다르면 C-W2를 다시 정한다.
- Windows에서 PermissionError의 공유 위반과 ACL 거부를 구별하지 않는다. winerror 세부는 실측하지 않았다.
- `user=False`를 browse로 다루는 해석(response R2-I1)은 X-02 기대를 바꾼다. production의 비복원 프로그램 선택은 0이다(main.py `setCurrentText` 사용 0, 시험만). root 확인 대상이다.
- 구현·실행은 0이다.
