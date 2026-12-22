# GS-P01-OBS1-FIX 경우의 수 — operation 시작부 busy 고착과 안전한 컨트롤 read model

- **상태:** 작성자 경우의 수(코드보다 먼저 작성). 비작성자 검토 전이다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r8이고 판정 근거는 `build/gs-p01-obs1/severity-decision.json`(OBS-1 = S1)이다.
- **BASE:** PRIV-QTIMER-S3 공개 후보 `4d7b29756915d7a9b3be243be53d34a90f6e2546`(parent fb6c500). `src/recoryn/ui/main.py` LF `47dc60f4…`. 행 번호는 이 BASE 기준이다.
- **결함 근거:** `build/gs-p01-obs1/report.md`(REPRODUCED, 실행 10/10).

## 1. 요구사항과 위험

**결함(OBS-1).** `operation()`(457~460)은 `busy = True` 다음 Task를 만들기 전에 `_update_controls()`를 부른다. `_update_controls`(486~489)는 `recorder.session_id`가 있으면 `library.get_session`을 읽는다. 이 읽기가 한 번 실패하면(`ValidationError('DELETION_HISTORY_UNAVAILABLE')`, `library.py` 1133~1137) Task가 생기지 않고 busy가 영구히 True로 남는다. 그 결과 정지(598), 닫기(1498), 절전(`_drain_power` 443)이 모두 막히고, 원인이 사라져도 풀리지 않는다.

- **R1(busy 해소).** `operation()`의 어느 경로에서 예외가 나도, 그 operation이 끝난 뒤 busy가 True로 남지 않는다.
  - Task가 시작되기 전의 예외: 즉시 busy=False, `_tasks` 비움, 예외는 호출자에게 그대로 전파한다.
  - Task가 시작된 뒤: Task의 success/failure가 busy를 푼다(기존).
- **R2(안전한 read model).** `_update_controls()`는 저장소 읽기 실패로 예외를 내지 않는다. 녹음 활성 여부는 세 값 중 하나다.
  - **recorder 메모리 사실 우선:** control_mode가 STARTING·ACTIVE·PAUSED이면 활성, ENDED이면 비활성이다. 이 경우 저장소를 읽지 않는다.
  - 그 밖의 모드(STOPPING·START_FAILED 등, 메모리만으로 판단할 수 없음)에서만 `get_session`을 읽는다. 읽기가 실패하면(KeyError·ValueError 계열·OSError·sqlite3.Error) **알 수 없음**이다.
  - **알 수 없음:** 정지·일시정지는 열고(fail-open), 녹음 시작·장치 선택·장치 새로고침은 닫는다(fail-closed). 활성과 비활성은 BASE 규칙 그대로다.
- **R3(녹음·저장 불변).** 녹음 시작·정지·일시정지·저장·삭제 경로와 `app/`·`storage/`는 바꾸지 않는다. 바꾸는 파일은 `src/recoryn/ui/main.py`의 `operation()`과 `_update_controls()`, 그리고 새 helper 1개뿐이다.
- **R4(결정성).** 회귀 행은 fake source, 멈춘 창 타이머, 술어 대기로 결정적이다. sleep 길이에 기대지 않는다. 모든 행은 BASE에서 FAIL하고 수정본에서 PASS한다.

**범위 밖 관측(이 단위에서 고치지 않음).**
- 녹음 중 `.tmp-` 잔여가 생기면 writer도 같은 삭제 이력 검사로 실패한다(`storage_failed`, INTERRUPTED). 이는 U2 GS02·U2P-R-05 계열이다.
- 잔여가 지속되는 동안 `desktop.close`(361~375)가 DHU를 다시 던져 닫기 Task가 실패한다. 이번 단위는 그 실패가 busy를 남기지 않고, 치유 뒤 닫기가 완료되는 것만 고정한다.
- closeEvent가 operation 전에 세우는 `_closing_requested`·central 비활성(1469~1479)은 바꾸지 않는다. Task 시작 전 예외는 R1로 busy만 풀린다. 다음 닫기 시도가 같은 경로를 다시 밟는다.
- `_tick`은 `_update_controls`를 부르지 않는다. 그래서 치유 뒤 컨트롤 표시는 다음 operation이나 선택 이벤트 때 갱신된다.

**위험 등급:** S1(root 판정). 녹음 정지·닫기·절전 처리 불가이며, 실제 잔여만으로 재현된다.

## 2. 인자, 동치류, 경계

| 인자 | 동치류(대표) | 근거 |
|---|---|---|
| E operation 진입 | stop(정지 버튼) / close(closeEvent) / suspend(`_power_event`→`_drain_power`) / direct(`operation` 직접 호출) | 고착이 사용자에게 보이는 세 경로와 R1 단위 경로 |
| F 시작부 결함 | none / transient(GUI thread·operation 안의 `get_session` 1회 DHU) / persistent(실제 `deletion-journal/.tmp-` 잔여) / prestart(Task 생성자 예외, 읽기 아님) | OBS-1 실측 3종과 R1의 일반 예외 |
| M recorder 메모리 | ACTIVE / ENDED / 메모리만으로 판단 불가(STOPPING) | R2의 세 갈래 |
| H 치유 | 없음 / 잔여 제거 뒤 재시도 | "원인이 사라져도 풀리지 않음"의 반례 |

## 3. 제약과 분모

- Ω = E(4) × F(4) × M(3) × H(2) = 96은 구성 가능한 조합보다 훨씬 크다. 다음 제약으로 줄인다.
  - prestart는 E=direct에서만 의미가 있다. 다른 진입은 같은 `operation()` 본문을 거치므로 R1 단위 행 1개로 대표한다.
  - transient의 H는 "없음"뿐이다(1회 결함이라 치유가 자동).
  - persistent × stop의 M은 ACTIVE에서 시작해 Task 뒤 STOPPING이 된다(실측).
  - persistent × close는 녹음을 마친 창(ENDED)이 실측 경로다.
  - suspend는 ACTIVE에서만 의미가 있다.
- read model(R2) 자체는 M × {읽기 성공, 실패}의 결정표로 따로 센다(§4의 RM 행).
- **채택 행 F = 10**(아래). r1 초안 9행에 OB-07을 더했다. 변이 X8(갱신 위치)이 시험상 동치로 살아남는 것을 보고, R1의 "어느 경로에서든"을 관측하는 행이 필요해서다. 분모 산식은 위험 기반 선택이며 전수가 아니다. 빠진 조합과 근거는 §6에 있다.

## 4. 사례 표(유일 ID, 손 기대값)

**공통 기대.**
- 진입 조작 뒤 술어 대기가 끝나면 `busy is False`이고 `_tasks`가 비어 있다.
- 조작 중 `sys.excepthook`에 보고된 예외가 0이다. direct-prestart 행만 예외가 호출자에게 전파된다.

| ID | E | F | M | H | 손 기대(수정본) | BASE 관측(근거) |
|---|---|---|---|---|---|---|
| OB-01 STOP-TRANSIENT | stop | transient | ACTIVE | — | 정지 Task가 시작되고 끝난다. control_mode ENDED, accepting False, DB FINALIZED. 정지 뒤 녹음 시작 버튼 활성, 정지 버튼 비활성 | busy True 고착, 정지 재시도 무반응, 녹음 계속 수락(Q6-STOP) |
| OB-02 CLOSE-TRANSIENT | close | transient | ACTIVE | — | 닫기 Task가 끝난다. `_closing` True, 녹음 FINALIZED | busy True, `_closing_requested` True, 닫기 불가(Q6-CLOSE) |
| OB-03 SUSPEND-TRANSIENT | suspend | transient | ACTIVE | — | `power.suspend`가 실행된다. control_mode PAUSED, accepting False | busy True, 절전 미처리(Q6-STOP의 suspend 관측) |
| OB-04 CLOSE-RESIDUE-HEAL | close | persistent | ENDED | 치유 | 잔여가 있는 동안 닫기 시도마다 busy False(닫기 Task 실패는 범위 밖 관측). 잔여 제거 뒤 닫기가 완료되어 `_closing` True | busy True, 치유 뒤에도 닫기 불가(REAL-IDLE) |
| OB-05 STOP-RESIDUE-HEAL | stop | persistent | ACTIVE→STOPPING | 치유 | 첫 정지 뒤 busy False, 캡처 소스 해제(accepting False). 메모리 STOPPING + 읽기 실패 = 알 수 없음 → 정지·일시정지 활성, 녹음 시작·장치 비활성. 잔여 제거 뒤 닫기가 완료되어 `_closing` True. writer 결과(storage_failed·INTERRUPTED)는 단언하지 않음(범위 밖) | busy True, 치유 뒤에도 정지·닫기 불가(REAL-REC) |
| OB-06 DIRECT-PRESTART | direct | prestart | — | — | 두 시작 전 실패를 차례로 넣는다. (a) Task 생성자 예외, (b) 생성은 됐지만 signal 연결·시작 전 예외. 각각 예외를 그대로 전파하고 직후 busy False, `_tasks` 비어 있음. 이어서 정상 operation이 실행된다 | busy True 고착(BASE에는 예외 뒤 복구 코드 없음) |
| OB-07 DIRECT-REFRESH-RAISES | direct | refresh(저장소 읽기가 아닌 원인으로 컨트롤 갱신 자체가 예외) | — | — | `operation()` 안의 갱신 1회만 예외를 내게 한다. 예외는 호출자에게 전파되지만 Task는 이미 시작돼 완료되고(결과 전달), busy False, `_tasks` 비어 있음, slot 밖 예외 0 | 갱신이 Task 앞이라 busy True 고착 |
| RM-01 MEMORY-ACTIVE | `_update_controls` 직접 | persistent read failure | ACTIVE | — | 예외 0, **`get_session` 호출 0**, 정지·일시정지 활성, 녹음 시작·장치 비활성 | `get_session`이 DHU를 던진다 |
| RM-02 MEMORY-ENDED | 같음 | 같음 | ENDED | — | 예외 0, 호출 0, 녹음 시작·장치 활성, 정지·일시정지 비활성 | 같음 |
| RM-03 UNKNOWN | 같음 | 같음 | STOPPING(실제 소스 정지 실패로 만듦) | — | 예외 0, 호출 1, 알 수 없음 → 정지·일시정지 활성, 녹음 시작·장치 비활성 | 같음 |

- **분모 대조:** 시험 parametrize ID 10개 = 표 ID 10개이고, 누락·중복은 0이다.
- **계층:** UI 통합(실제 MainWindow, 실제 Library와 deletion-journal, fake capture source)이며, operation 결정표와 상태 의존 컨트롤 결정표를 함께 다룬다.
- **동시성:** Task 완료는 queued 전달이고, 술어 대기(`busy` False, `_closing` True 등)로 순서를 강제한다. 시간 상한은 술어 대기 deadline(10초)이며 단언 기준이 아니다.

## 5. 독립 oracle

- 기대값은 R1~R3과 BASE 실측(`build/gs-p01-obs1/report.md`)에서 손으로 썼다. 제품의 helper를 import해 기대를 계산하지 않는다.
- 예외는 `sys.excepthook` monkeypatch 기록으로 관측한다(PySide slot·virtual override 예외 경로).
- **transient 주입:** `library.get_session`을 감싼 wrapper가 GUI thread에서, 호출 stack에 `operation` frame이 있을 때만 1회 DHU를 던진다. worker thread의 정지 Task 읽기는 막지 않는다. 수정본은 메모리 우선이라 operation 안에서 읽지 않을 수 있다. 그래서 주입 발화 여부는 단언하지 않고 결과만 단언한다(BASE에서는 발화해 고착된다).
- **persistent 주입:** 실제 `deletion-journal/.tmp-` 파일(내용 `{`). 제품의 실제 검사(`library.py` 1054~1058 → 1133~1137)를 거친다.
- **RM-03의 STOPPING:** fake source의 `stop()`이 예외를 내게 해 실제 `_close_sources` 실패 경로로 만든다(제품 내부 상태를 직접 쓰지 않음). 그다음 실제 잔여를 넣는다.
- **호출 수:** `get_session` wrapper의 GUI thread 호출 수로 센다.

## 6. 제외·미검증

- **E=pause·start, F=persistent × M=ENDED × stop:** 정지 버튼이 비활성인 상태라 사용자 경로가 아니다. pause·start는 같은 `operation()` 본문이라 OB-06과 RM 행으로 대표한다.
- **prestart의 실제 원인:** Task 생성자·`pool.start` 실패는 제품에서 관측되지 않았다. 단위 행으로만 고정한다.
- **치유 뒤 표시의 즉시 갱신:** `_tick`이 `_update_controls`를 부르지 않으므로 다음 이벤트 때 갱신된다. 단언하지 않는다.
- **writer 실패와 최종 저장 상태(OB-05):** 범위 밖(U2)이다.
- **실제 GUI 클릭, 창 모드 stderr, Windows 실장비:** 미실행이다.

## 7. 변이(결함 facet마다 1개 이상)

각 변이는 수정본의 한 지점만 바꾼다. r1 초안의 X2("BASE 형태로 되돌림")는 두 facet을 섞은 복합 변이였다. 그래서 코드를 쓴 뒤 단일 지점 변이 X2(시작 실패 처리)와 X8(갱신 순서)로 나눴다.

| ID | 변이(단일 지점) | facet | 목표 행 |
|---|---|---|---|
| X1 | Task 생성 실패 except에서 busy 복구 제거 | R1 | OB-06(a) |
| X2 | 연결·시작 실패 except에서 busy 복구와 `_tasks` 정리 제거 | R1 | OB-06(b) |
| X3 | read model이 메모리 판단(STARTING·ACTIVE·PAUSED, ENDED)을 건너뛰고 항상 DB를 읽음 | R2 메모리 우선 | RM-01·RM-02 |
| X4 | 정지 버튼을 "확실히 활성"일 때만 켬(알 수 없음 → 정지 닫힘) | R2 fail-open | RM-03, OB-05 |
| X5 | 알 수 없음을 비활성으로 취급(녹음 시작·장치 열림, 정지 닫힘) | R2 fail-closed | RM-03, OB-05 |
| X6 | ENDED를 메모리 판단에서 빼서 DB 읽기로 보냄 | R2 메모리 우선 | RM-02 |
| X7 | read model이 ValueError 계열(DHU)을 잡지 않음 | R2 예외 없음 | RM-03, OB-05 |
| X8 | `_update_controls()`를 Task 생성 앞(BASE 위치)으로 되돌림 | R1 순서 | OB-07. 첫 9행만으로는 시험상 동치(SURVIVED)였다. read model이 저장소 예외를 내지 않기 때문이다. 그래서 OB-07을 더했다 |

정상본 PASS와, 변이를 하나씩 넣은 실행의 목표 단언 FAIL을 기록한다. import·수집 오류만 난 경우는 KILLED로 세지 않는다.

## 8. 실제 관측(작성자 실행, 이 단위 사본)

사본:
- `run/base-lf`: BASE 4d7b297 + 새 시험
- `run/fix-lf`: BASE + 후보 main.py + 새 시험
- `run/fix-crlf`: 같은 내용의 CRLF판
- `run/mut-lf`: 변이 전용

실행기는 `work/run.sh`다(`-p no:cacheprovider -W error::ResourceWarning`, offscreen, 실행 전 여유 메모리 3 GB 미만이면 실행하지 않음). 기록은 `runs/`에 있다.

- **BASE + 새 시험(최종판):** 10/10 FAIL이고, 모두 목표 단언에서 실패했다.
  - OB-01·05·07: busy 대기 실패(busy True 고착)
  - OB-02·04: closeEvent override의 DHU 직접 전파
  - OB-03: suspend operation의 DHU 직접 전파
  - OB-06: `busy is False` 단언
  - RM-01~03: `_update_controls`의 DHU 직접 전파

  setup·수집 오류는 0이다. 초기판의 BASE OB-06 teardown ERROR 1건은 시험 구성 문제였다. 실패한 단언 때문에 Task monkeypatch가 복구되기 전에 teardown 닫기가 실행된 것이다. `monkeypatch.context()`로 고쳐 0이 됐다.
- **후보 + 새 시험(최종판):** LF 10/10 PASS, CRLF 10/10 PASS다.
- **안정성:**
  - 최종판 모듈 5회 순차 실행: 50/50 PASS
  - OB-05를 LF·CRLF 동시 부하(pytest 2개)로 각 10회: 20/20 PASS
  - 이전 판(대기 상한 5초)에서는 OB-05의 치유 뒤 닫기 대기가 동시 실행 부하 아래에서 2회 실패했다(`runs/mut-normal` 1회, 회귀 `crlf-operation_busy_ui` 1회). 같은 흐름의 진단 probe 5회는 닫기가 0.12~0.14초에 끝났다(`runs/probe-ob05.json`). 그래서 최종판은 대기 상한을 15초로 늘리고, 실패하면 창 상태(`seen`)를 단언 메시지에 남긴다. 그 두 실패가 "느린 종료"였는지 "거부된 종료"였는지는 당시 진단이 없어 확정하지 못했다.
- **기존 관련 모듈(후보 main.py, 새 시험은 이전 판):** `tests/ui` 20개 + `tests/integration` 5개 + 새 모듈 = 26 모듈, 사본마다 3296개다. 기존 25 모듈은 LF·CRLF 모두 FAIL·ERROR·SKIP 0이다. 새 모듈 이전 판의 CRLF OB-05 1건은 위 안정성 항목에 적었다.
- **HEAVY 요청:** `tests/ui/test_basis_a11y_ui.py`(수집 1254)는 HEAVY 규칙에 따라 실행하지 않았다.
- **정적:** ruff check와 ruff format --check(두 코드 파일) PASS. mypy(`src/recoryn scripts packaging`, `MYPYPATH=src`) 100 source files 오류 0.

## 9. mutation 결과(최종판 시험, 단일 지점, 하나씩)

정상본 10 PASS. harness는 `work/mutants.py`다. 각 치환이 정확히 1회인지 단언하고, 실행 뒤 정상본으로 복원했다(복원 hash가 후보와 같음).

| 변이 | 판정 | 실패 행(단언 줄) |
|---|---|---|
| X1 | KILLED | OB-06(:354) |
| X2 | KILLED | OB-06(:354) |
| X3 | KILLED | RM-01, RM-02(:431 호출 수) |
| X4 | KILLED | OB-05(:322), RM-03(:432 컨트롤) |
| X5 | KILLED | OB-05(:322), RM-03(:432) |
| X6 | KILLED | RM-02(:431) |
| X7 | KILLED | OB-04(:305), OB-05(:322), RM-03(:425 직접 예외) |
| X8 | KILLED | OB-07(:372 busy 대기) |

8/8 KILLED이고, 모두 목표 단언에서 잡혔다. SURVIVED·INVALID는 0이다. 첫 9행만 있을 때 X8은 SURVIVED였고, OB-07을 더한 뒤 KILLED가 됐다(§3). 일부 변이의 결과이며 전체 mutation coverage가 아니다.
