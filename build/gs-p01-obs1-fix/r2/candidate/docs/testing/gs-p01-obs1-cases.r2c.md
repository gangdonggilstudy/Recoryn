# GS-P01-OBS1-FIX 경우의 수 — operation 시작부 busy 고착과 안전한 컨트롤 read model

- **상태:** r2c(공개 문서 검토 pB `docs-review-pb-r1` PBD-02: 알려진 잔여를 관측 범위로 줄이고 치유 뒤 관측을 더함). 그 앞 r2b(root 비작성자 재검토 `review-root-r2` ACCEPTABLE S3 2의 문서 정정: OBF-R2-01 seam 문구, OBF-R2-02 알려진 잔여). 아래는 r2 상태 문장이다. r2 작성자 경우의 수다. 코드보다 먼저 썼고, 비작성자 검토 R1(pA, CHANGES_REQUESTED S2 2 / S3 3)을 반영했다. r2 비작성자 재검토 전이다.
- **작성:** rcy-claude-p8(w5:p8).
- **배정과 판정 근거:**
  - 배정: root r8(r1), r15·r16(r2)
  - 판정: `build/gs-p01-obs1/severity-decision.json`(OBS-1 = S1)
  - 검토: `build/gs-p01-obs1-fix/review-pa-r1/report.md`(`8b2d7229…`)
- **BASE:** main `4d7b29756915d7a9b3be243be53d34a90f6e2546`(PRIV-QTIMER-S3 공개). `src/recoryn/ui/main.py` LF `47dc60f4…`. 행 번호는 이 BASE 기준이다.
- **결함 근거:** `build/gs-p01-obs1/report.md`(REPRODUCED). 실행 10/10은 주입 2행 × 3사본 + 실제 잔여 2행 × 2사본(fb6c500·QTIMER)이다.

## 0. r2 개정 요약(r1 대비)

| 검토 발견 | r2 변경 |
|---|---|
| RV1-01 S2: DEFERRED 정지 뒤 현재 세션을 확정할 수 없음 | R2 규칙을 바꿨다. ENDED는 메모리만으로 확정을 판단할 수 없는 모드다. health DEFERRED면 `finalized: False`이고 DB는 PAUSED인데, desktop은 mode를 ENDED로 둔다. 그래서 STOPPING처럼 저장소를 읽는다. 새 행 OB-08 DEFERRED-STOP과 변이 X6(ENDED 무조건 비활성, r1 형태)을 더했다. RM-02의 기대를 r1(읽기 0, 비활성)에서 "읽기 1, 실패 시 알 수 없음"으로 바꾸고, RM-04(읽기 성공 → 비활성)를 더했다 |
| RV1-02 S2: OB-05가 writer 분기 때문에 비결정적 | OB-05를 writer 분기별 2행으로 나눴다. OB-05a는 writer가 깨끗한 분기(W0), OB-05b는 writer가 실패한 분기(W1)다. 시험 seam이 분기를 강제한다(§5) |
| RV1-03 S3: 예외 종류 분할에 시험이 없음 | RM-02와 RM-03을 예외 5종으로 펼쳤다(RM-02a~e, RM-03a~e). 변이 X9~X11(종류별 except 제거)을 더했다. GS-P01 R1 15행이 접히는 대응을 §3에 적었다 |
| RV1-04 S3: 문서가 동작과 다름 | §1 동작 변화에 writer·sealer 실패 주 경로와 probe 관측을 적었다. §5의 RM-03 주입 서술을 실제(always wrapper)로 고쳤다 |
| RV1-05 S3: Q5×P 행 없음 | 새 행 OB-09 PAUSE-RESIDUE-STOP-HEAL(일시정지 중 잔여 → 정지 → 치유 → 닫기)과 RM-05(메모리 PAUSED, 읽기 0)를 더했다 |

## 1. 요구사항과 위험

**결함(OBS-1).** `operation()`(457~460)은 `busy = True` 다음 Task를 만들기 전에 `_update_controls()`를 부른다. `_update_controls`(486~489)는 `recorder.session_id`가 있으면 `library.get_session`을 읽는다. 이 읽기가 한 번 실패하면(`ValidationError('DELETION_HISTORY_UNAVAILABLE')`, `library.py` 1133~1137) Task가 생기지 않고 busy가 영구히 True로 남는다. 그 결과 정지(598), 닫기(1498), 절전(`_drain_power` 443)이 모두 막히고, 원인이 사라져도 풀리지 않는다.

- **R1(busy 해소).** `operation()`의 어느 경로에서 예외가 나도, 그 operation이 끝난 뒤 busy가 True로 남지 않는다.
  - Task가 시작되기 전의 예외: 즉시 busy=False, `_tasks` 비움, 예외는 호출자에게 그대로 전파한다.
  - Task가 시작된 뒤: Task의 success/failure가 busy를 푼다(기존).
- **R2(안전한 read model, r2 개정).** `_update_controls()`는 저장소 읽기 실패로 예외를 내지 않는다. 녹음 활성 여부는 다음 세 값 중 하나다.
  - **recorder 메모리 사실 우선:** control_mode가 STARTING·ACTIVE·PAUSED이면 활성이고, 저장소를 읽지 않는다. 캡처 소스와 writer가 살아 있는 모드라 정지가 항상 의미 있다.
  - **그 밖의 모드(STOPPING, ENDED, START_FAILED 등):** 메모리만으로 판단할 수 없으므로 `get_session`을 읽는다.
    - ENDED는 정지 Task가 끝났다는 뜻일 뿐 확정을 뜻하지 않는다. health 복구가 DEFERRED이면 `RecordingService.stop`이 `finalized: False`를 돌려주고 DB는 PAUSED다(`recording.py` 885~912). 그런데도 `DesktopRecorder.stop`은 mode를 ENDED로 바꾼다(`desktop.py` 352).
    - 읽은 DB 상태가 RECORDING·PAUSED이면 활성, 그 밖이면 비활성이다.
    - 읽기가 실패하면(KeyError·ValueError 계열·OSError·sqlite3.Error) **알 수 없음**이다.
  - **알 수 없음:** 정지·일시정지는 열고(fail-open), 녹음 시작·장치 선택·장치 새로고침은 닫는다(fail-closed).
  - **활성과 비활성:** BASE 규칙 그대로다.
- **R3(녹음·저장 불변).** 녹음 시작·정지·일시정지·저장·삭제 경로와 `app/`·`storage/`는 바꾸지 않는다. 바꾸는 파일은 `src/recoryn/ui/main.py`의 `operation()`과 `_update_controls()`, 그리고 새 helper 1개뿐이다.
- **R4(결정성).** 회귀 행은 결정적이어야 한다. 수단은 fake source, 멈춘 창 타이머, 술어 대기, 분기를 강제하는 시험 seam이며, sleep 길이에 기대지 않는다. 결함 행은 BASE에서 FAIL하고 수정본에서 PASS한다. 회귀 방지 행(OB-08, RM-04)은 BASE에서도 PASS하고, r1 후보에서 FAIL하며, r2에서 PASS한다.

**동작 변화(의도, RV1-04(a)).** 메모리가 ACTIVE·PAUSED인데 DB가 RECORDING·PAUSED가 아닐 때, 수정본은 정지를 열고 시작을 닫는다. 이 상태는 드물지 않다. 녹음 중 writer·sealer가 실패하면 `_fail`·`_mark_interrupted`가 DB를 INTERRUPTED로 바꾸지만 desktop mode는 ACTIVE로 남는다(`recording.py` 720~733, 757~768). 이것이 주 경로다.
- pA probe(`review-pa-r1/probe/r4`, `register_chunk` 1회 실패)에서 수정본은 다음처럼 동작했다.
  - 정지가 열려 있다.
  - 정지를 누르면 `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED` 문구가 뜨고 캡처 소스가 해제된다.
  - 그 뒤 비활성 컨트롤이 되고, 녹음 시작으로 새 세션이 생긴다.
- BASE는 바로 시작을 연다.
- 현재 세션 확정 허용은 둘 다 True다. 막히는 경로는 없고, 실패 문구가 한 번 더 뜬다.
- 캡처 소스가 살아 있는 동안 정지를 여는 것이 원칙 ②(정지 fail-open)에 맞으므로 유지한다.

**범위 밖 관측(이 단위에서 고치지 않음).**
- 녹음 중 `.tmp-` 잔여가 생긴 뒤 writer가 block을 append하면, 같은 삭제 이력 검사로 writer가 실패한다(`storage_failed`). `_mark_interrupted`도 DHU로 실패해 DB는 RECORDING에 남는다.
  - 이 분기(W1)에서는 치유 뒤 첫 닫기가 `_drain`의 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`로 실패한다. 두 번째 닫기는 상태가 INTERRUPTED라 정지를 건너뛰고 완료된다.
  - "writer가 실패한 녹음은 닫기를 두 번 해야 한다"는 U2 GS02·U2P-R-05 계열 제품 동작이다. root에 관측으로 넘긴다.
- 잔여가 지속되는 동안 `desktop.close`(361~375)가 DHU를 다시 던져 닫기 Task가 실패한다. 이번 단위는 그 실패가 busy를 남기지 않고, 치유 뒤 닫기가 완료되는 것만 고정한다.
- closeEvent가 operation 전에 세우는 `_closing_requested`와 central 비활성(1469~1479)은 바꾸지 않는다.
- `_tick`은 `_update_controls`를 부르지 않는다. 그래서 치유 뒤 컨트롤 표시는 다음 operation이나 선택 이벤트 때 갱신된다.
- DEFERRED 정지 결과에도 `■ 원본 확정 · manifest 동기화 대기`가 표시된다(BASE 618, pA 관측). 범위 밖이다.
- `pause_resume`은 operation 밖에서 저장소를 직접 읽는다(BASE 571). GS-P01 R9 쪽이다.
- **알려진 잔여(OBF-R2-02, root가 원칙 ②의 결과로 수용, GS-P01b/c 후속 관측):** FINALIZED 녹음 + ENDED + 저장소 읽기 실패(실제 `.tmp-` 잔여)에서 컨트롤이 알 수 없음이 되어 정지가 열린다. 누르면 busy는 False지만 STOPPING·`ack_pending` True가 되고, 정지 클릭 직후 "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED"와 "종료 확인 대기 · 일부 원본 보존"이 표시된다(관측). 잔여를 지우면 컨트롤은 IDLE(시작 열림·정지 닫힘)로 돌아오고, DB는 FINALIZED 그대로이며, 닫기는 1회로 완료된다(관측: 작성자 진단 probe, 비작성자 재검토 R2). 치유 뒤 두 문구가 다음 시작 전까지 남는지는 관측하지 않았다([정적 추론, 미관측] `_tick`이 recorder 메모리로 indicator를 다시 그리고 warning은 덮어쓰기 전까지 남으므로 남을 수 있다). 원본과 DB는 영향이 없다.

**위험 등급:** S1(root 판정). 녹음 정지·닫기·절전 처리 불가이며, 실제 잔여만으로 재현된다.

## 2. 인자, 동치류, 경계

| 인자 | 동치류(대표) | 근거 |
|---|---|---|
| E operation 진입 | stop(정지 버튼) / close(closeEvent) / suspend(`_power_event`→`_drain_power`) / direct(`operation` 직접 호출) | 고착이 사용자에게 보이는 세 경로와 R1 단위 경로 |
| F 시작부 결함 | none / transient(GUI thread·operation 안의 `get_session` 1회 DHU) / persistent(실제 `deletion-journal/.tmp-` 잔여) / prestart(Task 생성자·연결 예외) / refresh(갱신 자체 예외) | OBS-1 실측 3종과 R1의 일반 예외 |
| M recorder 메모리 | ACTIVE / PAUSED / STOPPING / ENDED | R2의 갈래. ACTIVE·PAUSED는 메모리로 판단하고, STOPPING·ENDED는 저장소를 읽는다 |
| D DB 상태(읽기 성공 시) | RECORDING·PAUSED(활성) / FINALIZED(비활성) | ENDED가 DEFERRED(PAUSED)일 수 있음(RV1-01) |
| X 읽기 실패 종류 | X1 `ValidationError(DHU)` / X2 `StateConflict("Session has a deletion intent")` / X3 `KeyError` / X6 `OSError` / X7 `sqlite3.Error` | GS-P01 계약 R1의 X 축(cases-draft §3.6)을 같은 이름으로 쓴다 |
| W writer 분기(persistent × 녹음 중) | W0 잔여 전에 writer가 받은 block을 모두 append함 / W1 잔여 뒤 writer가 block을 append해 실패함 | RV1-02 분기 probe 24회 중 6회가 W1 |
| H 치유 | 없음 / 잔여 제거 뒤 재시도 | "원인이 사라져도 풀리지 않음"의 반례 |

## 3. 제약과 분모

- **조합 공간:** OB 쪽은 E × F × M × W × H, RM 쪽은 M × (D | X)다. 구성 가능한 조합만 위험 기반으로 고른다. 다음 제약으로 줄인다.
  - prestart·refresh는 E=direct에서만 의미가 있다. 다른 진입은 같은 `operation()` 본문을 거치므로 R1 단위 행으로 대표한다.
  - transient의 H는 "없음"뿐이다. 1회 결함이라 치유가 자동이다.
  - persistent × stop은 ACTIVE(OB-05a·b)와 PAUSED(OB-09)에서 시작한다. 정지 Task 뒤 메모리는 STOPPING이다(실측).
  - W 분기는 ACTIVE에서만 생긴다. PAUSED에서는 일시정지 drain이 끝나 writer에 남은 block이 없다.
  - persistent × close는 녹음을 마친 창(ENDED)이 실측 경로다(OB-04).
  - suspend는 ACTIVE에서만 의미가 있다.
  - DEFERRED는 정지 결과로만 생긴다(OB-08).
- **read model 결정표(RM):**
  - 메모리로 판단하는 모드(ACTIVE, PAUSED)는 읽기 0이므로 X 축이 관측되지 않는다. 그래서 대표 1행씩 둔다(RM-01, RM-05).
  - 저장소를 읽는 모드(ENDED, STOPPING)는 X 5종을 모두 펼친다(RM-02a~e, RM-03a~e).
  - ENDED는 읽기 성공(FINALIZED) 1행을 더한다(RM-04). 읽기 성공 × DEFERRED(PAUSED)는 OB-08이 맡는다.
- **GS-P01 R1 15행의 접힘(RV1-03, RV-01 대응):** R1 15행은 X ∈ {X1, X2, X3, X6, X7} × D ∈ {A, P, E}다. 수정본에서는 다음처럼 대응한다.
  - A(녹음 중) → RM-01. 읽기 0이라 X 5종이 같은 행으로 접힌다.
  - P(일시정지) → RM-05. 읽기 0이라 마찬가지로 접힌다.
  - E(끝난 뒤 session_id 유지) → RM-02a~e. X 5종이 각각 1행이다.
  - 추가로 STOPPING × X 5종 → RM-03a~e(R1에 없던 메모리 판단 불가 모드)다.
- **GS-P01 Q5·Q6 대응(RV-01):**
  - Q5 D ∈ {A, P} → OB-05a·OB-05b(A의 두 writer 분기)와 OB-09(P)
  - Q6 {stop, close} → OB-01·OB-02
- **채택 행 F = 23**(아래 표). OB 10행 + RM 13행이다. r1은 10행이었다. 분모 산식은 위험 기반 선택이며 전수가 아니다. 빠진 조합과 근거는 §6에 있다.

## 4. 사례 표(유일 ID, 손 기대값)

**공통 기대.**
- 진입 조작 뒤 술어 대기가 끝나면 `busy is False`이고 `_tasks`가 비어 있다.
- 조작 중 `sys.excepthook`에 보고된 예외가 0이다. direct 행만 예외가 호출자에게 전파된다.
- 컨트롤 표기:
  - **LIVE_OR_UNKNOWN**: 정지·일시정지 활성, 녹음 시작·마이크·시스템·장치 새로고침 비활성
  - **IDLE**: 그 반대

| ID | E | F | M | W·D·X | H | 손 기대(수정본) | BASE / r1 예상 |
|---|---|---|---|---|---|---|---|
| OB-01 STOP-TRANSIENT | stop | transient | ACTIVE | — | — | 정지 Task가 끝난다. mode ENDED, accepting False, DB FINALIZED, 컨트롤 IDLE | BASE FAIL(busy 고착), r1 PASS |
| OB-02 CLOSE-TRANSIENT | close | transient | ACTIVE | — | — | 닫기 완료(`_closing` True), DB FINALIZED | BASE FAIL, r1 PASS |
| OB-03 SUSPEND-TRANSIENT | suspend | transient | ACTIVE | — | — | mode PAUSED, accepting False, 소스 정지 | BASE FAIL, r1 PASS |
| OB-04 CLOSE-RESIDUE-HEAL | close | persistent | ENDED | — | 치유 | 잔여 동안 닫기는 busy False·`_closing` False. 잔여 제거 뒤 다음 닫기 완료 | BASE FAIL, r1 PASS |
| OB-05a STOP-RESIDUE-HEAL-W0 | stop | persistent | ACTIVE→STOPPING | W0 | 치유 | 시작 때 낸 block의 append 완료(성공 1, 거부 0) 뒤 잔여를 만든다. 정지 뒤 busy False, 소스 해제, mode STOPPING, **storage_failed False**, 컨트롤 LIVE_OR_UNKNOWN, append 수 그대로. 잔여 제거 뒤 DB RECORDING(정지가 실행되지 않았음). **첫** 닫기 완료(`_closing` True), DB FINALIZED | BASE FAIL, r1 PASS(W0 분기로 강제됐을 때) |
| OB-05b STOP-RESIDUE-HEAL-W1 | stop | persistent | ACTIVE→STOPPING | W1 | 치유 | 잔여 뒤 block 1개를 더 내고(queue 수락 True), storage_failed True와 writer 종료(`worker_alive` False)를 기다린다. append는 성공 1, 거부 1이다. 정지 뒤 busy False, 소스 해제, mode STOPPING, 컨트롤 LIVE_OR_UNKNOWN. 잔여 제거 뒤 DB RECORDING. 첫 닫기는 실패하지만 busy False·`_closing` False이고 DB INTERRUPTED(닫기의 drain이 표시)다. 두 번째 닫기는 완료된다(시도 상한 2) | BASE FAIL, r1 PASS(분기 강제 시) |
| OB-06 DIRECT-PRESTART | direct | prestart | — | — | — | (a) Task 생성자 예외, (b) 연결·시작 전 예외. 각각 예외를 그대로 전파하고 직후 busy False, `_tasks` 비어 있음. 이어서 정상 operation이 실행된다 | BASE FAIL, r1 PASS |
| OB-07 DIRECT-REFRESH-RAISES | direct | refresh | — | — | — | `operation()` 안의 갱신 1회만 예외를 낸다. 예외는 전파되지만 Task는 완료되고(결과 전달), busy False, `_tasks` 비어 있음 | BASE FAIL, r1 PASS |
| OB-08 DEFERRED-STOP | stop ×2 | DEFERRED 주입 | ACTIVE→ENDED | D=PAUSED | — | 첫 정지 뒤 mode ENDED, DB PAUSED, 컨트롤 LIVE_OR_UNKNOWN(정지·일시정지 활성, 시작·장치 비활성), 현재 세션 확정 버튼 비활성. 두 번째 정지 뒤 DB FINALIZED, 컨트롤 IDLE | **BASE PASS, r1 FAIL** |
| OB-09 PAUSE-RESIDUE-STOP-HEAL | stop | persistent | PAUSED→STOPPING | — | 치유 | 일시정지 뒤 잔여 → 정지 뒤 busy False, mode STOPPING, 컨트롤 LIVE_OR_UNKNOWN. 잔여 제거 뒤 첫 닫기 완료, DB FINALIZED | BASE FAIL, r1 PASS |
| RM-01 MEMORY-ACTIVE | `_update_controls` 직접 | 읽기 항상 실패(X1) | ACTIVE | — | — | 예외 0, GUI `get_session` 호출 0, LIVE_OR_UNKNOWN | BASE FAIL(DHU 전파), r1 PASS |
| RM-02a~e ENDED-READ-FAILS-{X1,X2,X3,X6,X7} | 같음 | 읽기 항상 실패(해당 X) | ENDED(정상 정지 뒤) | X | — | 예외 0, 호출 1, 알 수 없음 → LIVE_OR_UNKNOWN | BASE FAIL, **r1 FAIL**(r1은 읽기 0·IDLE) |
| RM-03a~e STOPPING-READ-FAILS-{X1,X2,X3,X6,X7} | 같음 | 같음 | STOPPING(소스 stop 거부로 만듦) | X | — | 예외 0, 호출 1, LIVE_OR_UNKNOWN | BASE FAIL, r1 PASS |
| RM-04 ENDED-FINALIZED | 같음 | 읽기 성공(세기만 함) | ENDED | D=FINALIZED | — | 예외 0, 호출 1, IDLE | **BASE PASS**, r1 FAIL(호출 0) |
| RM-05 MEMORY-PAUSED | 같음 | 읽기 항상 실패(X1) | PAUSED | — | — | 예외 0, 호출 0, LIVE_OR_UNKNOWN | BASE FAIL, r1 PASS |

- **분모 대조:** 시험 parametrize ID 23개 = 표 ID 23개(RM-02·RM-03은 a~e 각 5)이고, 누락·중복은 0이다.
- **X 접미사:** a=X1 DHU, b=X2 삭제 의도 StateConflict, c=X3 KeyError, d=X6 OSError, e=X7 sqlite3.Error.
- **계층:** UI 통합이다. 실제 MainWindow, 실제 Library와 deletion-journal, fake capture source를 쓴다. operation 결정표와 상태 의존 컨트롤 결정표를 함께 다룬다.
- **동시성:** Task 완료는 queued 전달이고, 술어 대기로 순서를 강제한다. writer 분기는 §5 seam으로 강제한다. 시간 상한은 술어 대기 deadline(15초)이며 단언 기준이 아니다. 실패하면 창 상태(`seen`)를 단언 메시지에 남긴다.

## 5. 독립 oracle과 주입

- 기대값은 R1~R3, BASE 실측(`build/gs-p01-obs1/report.md`), 비작성자 probe 관측에서 손으로 썼다. 제품 helper를 import해 기대를 계산하지 않는다. 시험은 `_recording_live`를 참조하지 않는다.
- 예외는 `sys.excepthook` monkeypatch 기록으로 관측한다(PySide slot·virtual override 예외 경로).
- **transient 주입:** `library.get_session`을 감싼 wrapper가 GUI thread에서, 호출 stack에 `operation` frame이 있을 때만 1회 DHU를 던진다. worker thread의 정지 Task 읽기는 막지 않는다. 수정본은 메모리 우선이라 operation 안에서 읽지 않을 수 있다. 그래서 주입 발화 여부는 단언하지 않고 결과만 단언한다.
- **persistent 주입:** 실제 `deletion-journal/.tmp-` 파일(내용 `{`)을 쓴다. 제품의 실제 검사(`library.py` `_writer_names` → `_live`)를 거친다.
- **RM 읽기 주입(RV1-04(b) 정정):** RM 행은 모두 `get_session` wrapper의 **always 모드**로 주입한다. 실제 잔여가 아니라 GUI thread의 모든 읽기가 해당 X를 던진다. RM-04만 실패 없이 호출 수를 센다.
- **STOPPING 만들기:** fake source의 `stop()`이 예외를 내게 해 실제 `_close_sources` 실패 경로로 만든다. 제품 내부 상태를 직접 쓰지 않는다.
- **writer 분기 seam(OB-05a·b):** 시험이 `recoryn.app.recording` 모듈의 chunk writer를 subclass로 감싼다. `append`가 끝날 때마다 시험 쪽 lock 아래에서 성공·거부 카운터를 갱신한다. 시험은 이 카운터를 술어 폴링(`wait`)으로 기다린다. Event는 쓰지 않는다(진단 probe의 Event 방식과 다르다). 제품 코드는 바꾸지 않는다.
  - W0: 시작 때 낸 block 수만큼 append 완료를 기다린 뒤 잔여를 만든다. 정지 전에 writer가 더 append할 block이 없다.
  - W1: 잔여 뒤 `source.emit()`로 block 1개를 더 내고(반환 True 단언), `capture_progress().storage_failed`가 True이고 writer thread가 끝날(`worker_alive` False) 때까지 기다린다. writer 종료까지 기다려야 writer 자신의 interruption 표시(잔여 때문에 거부됨)가 치유 전에 끝난다.
  - **W1 첫 닫기 oracle:** 경고 문구는 쓰지 않는다. 닫기 실패 코드 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`는 `ui/tasks.py` 72~84의 안전 코드가 아니어서 `OPERATION_FAILED_MEDIA_PRESERVED`로 바뀐다. 그래서 앞선 정지 실패 문구와 같다. 대신 DB INTERRUPTED, busy False, `_closing` False로 판정한다.
  - **닫기 대기:** 실패가 예상되는 닫기도 있으므로 `busy` False를 기다린 뒤 `_closing`을 판정한다. 성공 slot은 두 값을 같은 호출에서 세운다.
  - **seam 결정성(작성자 진단 probe `r2/probe-ob05/`, 4d7b297 + r1 main.py):** 교차 순서 40회가 40 passed였다. W0 10/10, W1 10/10이고, 덧붙인 변형 W0H(패치 없이 `has_active_writer` 폴링)와 W0D(health DEFERRED 뒤 정지)도 각 10/10이었다. 첫 정지는 40/40 `recording.py` 867의 첫 `get_session`에서 DHU로 실패했다. W1 첫 닫기는 10/10 `desktop.py` 374 → `recording.py` 876 → 848 `_drain`에서 실패했다. `windows.recording()`이 돌아온 시점에 첫 append가 아직 끝나지 않은 경우가 30회 중 17회(최대 6.56 ms)였다. 이것이 r1의 자연 분기 원인이다.
- **DEFERRED 주입(OB-08):** 비작성자 probe와 같은 제품 경로를 쓴다. library 인스턴스의 `capture_health_pending`이 True를 내고, `recover_session`이 1회 예외를 낸다. 둘 다 정지 Task의 worker thread에서 불린다. 그러면 제품 자체의 DEFERRED 대체 결과(`recording.py` 894~900)가 나온다. 두 번째 정지 때는 `recover_session`이 원래대로 동작한다.
- **호출 수:** `get_session` wrapper의 GUI thread 호출 수로 센다.
- **DB 상태:** wrapper의 원래 함수로 읽는다. 잔여가 있으면 잔여를 지운 뒤 읽는다.

## 6. 제외·미검증

- **E=pause·start, F=persistent × M=ENDED × stop:** 정지 버튼이 비활성인 상태라 사용자 경로가 아니다. pause·start는 같은 `operation()` 본문이라 OB-06과 RM 행으로 대표한다.
- **X4(다른 ValidationError)·X5(Content 전용 오류):** read model은 ValueError 계열을 한 갈래로 잡는다. X1(ValidationError)과 X2(StateConflict)가 그 계열의 두 하위형을 대표한다. X5는 `get_session` 경로에서 나지 않는다.
- **메모리 ACTIVE·PAUSED × 읽기 성공(D 축):** 읽기 0이라 D가 관측되지 않는다. RM-01·RM-05의 호출 수 0이 이를 고정한다.
- **START_FAILED·IDLE:** session_id가 없으면 비활성이고, 있으면 저장소를 읽는 갈래(ENDED·STOPPING과 같은 코드 경로)다. 별도 행은 두지 않는다.
- **prestart의 실제 원인:** Task 생성자·`pool.start` 실패는 제품에서 관측되지 않았다. 단위 행으로만 고정한다.
- **치유 뒤 표시의 즉시 갱신:** `_tick`이 `_update_controls`를 부르지 않으므로 다음 이벤트 때 갱신된다. 단언하지 않는다.
- **writer 실패 뒤 최종 저장 상태(OB-05b의 INTERRUPTED 등):** 범위 밖(U2)이다. 닫기 두 번 필요는 관측으로 넘긴다.
- **DEFERRED의 자연 발생 빈도:** 측정하지 않았다. 원인 코드 경로는 `library.py` 2506~2523이다(pA).
- **실제 GUI 클릭, 창 모드 stderr, Windows 실장비:** 미실행이다.

## 7. 변이(결함 facet마다 1개 이상)

각 변이는 수정본의 한 지점만 바꾼다. r1 X6("ENDED를 DB 읽기로 보냄")은 r2에서 수정 방향 자체가 됐으므로 폐기했다. 그 자리에 r1 형태로 되돌리는 변이를 X6으로 다시 정의했다.

| ID | 변이(단일 지점) | facet | 목표 행 |
|---|---|---|---|
| X1 | Task 생성 실패 except에서 busy 복구 제거 | R1 | OB-06(a) |
| X2 | 연결·시작 실패 except에서 busy 복구와 `_tasks` 정리 제거 | R1 | OB-06(b) |
| X3 | 메모리 판단(STARTING·ACTIVE·PAUSED)을 건너뛰고 항상 DB를 읽음 | R2 메모리 우선 | RM-01·RM-05(호출 수) |
| X4 | 정지 버튼을 "확실히 활성"일 때만 켬(알 수 없음 → 정지 닫힘) | R2 fail-open | RM-02·RM-03, OB-05a·b, OB-09 |
| X5 | 알 수 없음을 비활성으로 취급(녹음 시작·장치 열림, 정지 닫힘) | R2 fail-closed | 같음 |
| X6 | ENDED를 메모리상 무조건 비활성으로 봄(r1 형태) | R2 ENDED 읽기 | OB-08, RM-02, RM-04 |
| X7 | read model이 ValueError 계열을 잡지 않음 | R2 예외 없음 | RM-02a·b, RM-03a·b, OB-04·05·09 |
| X8 | `_update_controls()`를 Task 생성 앞(BASE 위치)으로 되돌림 | R1 순서 | OB-07 |
| X9 | except 목록에서 KeyError 제거 | R2 예외 종류 | RM-02c, RM-03c |
| X10 | except 목록에서 OSError 제거 | R2 예외 종류 | RM-02d, RM-03d |
| X11 | except 목록에서 sqlite3.Error 제거 | R2 예외 종류 | RM-02e, RM-03e |
| X12 | 메모리 판단 집합에서 PAUSED 제거 | R2 메모리 우선 | RM-05(호출 수) |

정상본 PASS와, 변이를 하나씩 넣은 실행의 목표 단언 FAIL을 기록한다. import·수집 오류만 난 경우는 KILLED로 세지 않는다.

## 8. r1 관측(이력, 기록 보존)

- r1 사본 실행: BASE + 새 시험 10/10 FAIL(모두 목표 단언), 후보 LF·CRLF 10/10 PASS, 변이 X1~X8 8/8 KILLED.
- 기존 관련 25 모듈은 LF·CRLF 각 3287개 PASS다. 근거는 `build/gs-p01-obs1-fix/runs/`, r1 보고 `48f9a320…`이다.
- 비작성자 R1:
  - 독립 재현에서 OB-05가 1회 실패했다(LF 3회차).
  - 분기 probe 24회 중 6회가 W1이었다.
  - 보조 변이 3개가 SURVIVED였다(KeyError·OSError·sqlite3.Error 제거).
  - HEAVY `test_basis_a11y_ui` 1254개는 PASS였다.
- r1의 미확정 질문("OB-05 실패가 느린 종료인가 거부된 종료인가")의 답은 **거부된 종료**다(W1 분기, pA §RV1-02).

## 9. r2 관측(작성자 실행)

**사본**(모두 `build/gs-p01-obs1-fix/r2/run/`):
- `g-base`: 4d7b297 + 새 시험
- `g-r1`: + r1 main.py `a738307c…`
- `g-r2`: + r2 main.py `91d9ee8f…`
- `g-r2-crlf`: autocrlf=true archive + CRLF 후보, .py 240/240 CRLF
- `g-mut`: 변이 전용

**실행기**는 `r2/work/run.sh`다. 옵션은 `-p no:cacheprovider -W error::ResourceWarning`, offscreen이고, RAM 6 GB 미만 또는 커밋 여유 2 GB 미만이면 실행하지 않는다. 기록은 `r2/runs/`에 있다.

- **세 사본 대조(최종 시험):** 23행이 §4의 예상 열과 모두 일치했다(불일치 0).
  - BASE: 21 FAIL / 2 PASS. PASS는 OB-08·RM-04, 곧 회귀 방지 행이다. FAIL은 모두 목표 단언에서 났다.
    - OB-01·05a·05b·07·09: busy 고착 대기 실패
    - OB-02·03·04: DHU 직접 전파
    - OB-06: busy 단언
    - RM 행: `_update_controls`의 예외 직접 전파. X별 예외형이 그대로 보인다
  - r1: 7 FAIL / 16 PASS. FAIL은 OB-08(첫 정지 뒤 컨트롤), RM-02a~e·RM-04(호출 수 0 ≠ 1)로, 예상과 같다.
  - r2: LF 23 PASS, CRLF 23 PASS.
- **결정성:** r2 LF 모듈을 10회 연속 실행해 230/230 PASS(회당 6.0~6.7초)였다. OB-05a·b의 seam 강제는 작성자 진단 probe에서 W0·W1 각 10/10이었다(§5).
- **변이(§7, `r2/work/mutants.py`):** 12/12 KILLED였다. 모두 목표 행에서만 실패했고 목표 밖 실패는 0, 수집 오류는 0이다. 복원 hash는 후보와 같다. 행별 결과는 다음과 같다.
  - X1·X2: OB-06(busy 단언)
  - X3: RM-01·05(호출 수)
  - X4·X5: OB-05a·05b·09, RM-02a~e, RM-03a~e(컨트롤)
  - X6: OB-08(첫 정지 뒤 컨트롤), RM-02a~e·RM-04(호출 수)
  - X7: OB-04(닫기 직접 예외), OB-05a·05b·09(컨트롤), RM-02a·b·03a·b(직접 예외)
  - X8: OB-07(busy 대기)
  - X9·X10·X11: RM-02·03의 c·d·e(직접 예외)
  - X12: RM-05(호출 수)
  - 일부 변이의 결과이며 전체 mutation coverage가 아니다.
- **정적:** ruff check와 format --check(두 코드 파일) PASS. mypy(`src/recoryn scripts packaging`, `MYPYPATH=src`) 100 source files 오류 0. 시험 파일은 프로젝트 mypy 범위 밖이다(r1과 같음).
- **기존 관련 모듈 LF·CRLF:** 별도 기록(`r2/runs/regression-summary.json`, 작성자 보고 §3).
- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 r1 후보로 비작성자가 1254 PASS를 확인했다. r2 main.py로 다시 돌릴지는 root가 정한다.
- **수정안 검증 probe(작성자 진단, `r2/probe-deferred/`):** BASE·r1·수정안 세 tree에서 DEFERRED 정지, 정상 정지, 정상 정지 뒤 잔여, START_FAILED, INTERRUPTED를 비교했다.
  - 수정안은 DEFERRED에서 BASE와 같은 컨트롤을 보였고, 두 번째 정지로 FINALIZED가 됐다.
  - 수정안에만 있는 경로가 하나 관측됐다(작성자 보고 §4). 정상 확정 뒤 잔여가 있어 알 수 없음이 되면 정지가 열린다. 이때 정지를 누르면 "작업 실패"와 "종료 확인 대기 · 일부 원본 보존"이 다음 시작 전까지 남는다. 원본과 DB에는 영향이 없다.
