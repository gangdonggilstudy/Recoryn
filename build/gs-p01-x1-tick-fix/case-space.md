# GS-P01-X1-TICK-FIX 경우의 수 — 녹음 표시가 AI tick·저장소 읽기 실패에 가려지지 않게

- **상태:** 작성자 경우의 수(코드보다 먼저). 비작성자 검토 전이다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r24다.
- **근거:**
  - 판정 `build/x1-live-tick/severity-decision.json`(`6047f5c2…`, X1-SEVERITY-R1, S1, GD-26 결정)
  - 재현 `build/x1-live-tick/report.md`(`fed6267e…`, REPRODUCED)
  - 재현 시험 `build/x1-live-tick/test_x1_live_tick.py`(`08fb1151…`)
- **BASE:** OBS1-FIX 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`. `src/recoryn/ui/main.py`는 `91d9ee8f…`이고, 행 번호는 이 BASE 기준이다.
- **관련 계약:** GS-P01 계약 r4 C-R4(`build/gs-p01-contract/r4/contract.md`). 이 단위는 GS-P01b에서 C-R4만 먼저 떼어 낸 S1 단위다. GS-P01b는 이 단위의 공개 tree 위에서 다시 고정한다(`build/gs-p01b/checkpoint.md` 갱신 5).

## 1. 결함과 요구사항

**결함(X-1).** `MainWindow._tick`(1440~1483)은 `ai_bridge.tick()`(1447)을 녹음 표시보다 먼저 부르고, 예외 처리가 없다. 녹음 표시는 장치 alert, capture status, 트랙 건강, 저장 오류 indicator·alert, dropped alert, `library.chunks`(1465)와 수락 오디오, 미터, 삭제 대기다.

녹음 중 `deletion-journal/.tmp-` 잔여가 생기면 두 일이 함께 일어난다.
- writer가 append를 거부한다(`storage_failed`).
- 임시 전사가 켜져 있으면 `DesktopAI._live_tick` → `Library.get_session`이 tick마다 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 낸다. 그래서 저장 오류 표시에 한 번도 닿지 않는다.

임시 전사가 꺼져 있어도 `library.chunks`(1465)에서 같은 예외가 나, 수락 오디오·미터·삭제 대기가 빠진다.

- **R1(순서).** 녹음 상태, 건강, 저장 오류, 장치 alert, dropped, 미터, 삭제 대기 구간은 모두 `ai_bridge.tick()`보다 먼저 실행한다(GD-26).
- **R2(격리).** `ai_bridge.tick()`과 `library.chunks` 읽기를 **각각** 안전 예외 집합 `(KeyError, ValueError, OSError, sqlite3.Error)`으로 격리한다.
  - 이 집합은 모듈 상수 `_SAFE_READ_ERRORS` 하나로 둔다(GS-P01 계약 C-R6과 같은 이름).
  - `StateConflict`·`ValidationError`는 `ValueError` 하위형이다.
  - 집합 밖 예외는 격리하지 않는다. 다만 R1 덕분에 그 전에 녹음 표시가 이미 갱신돼 있다.
- **R3(확인 불가).** `chunks` 읽기가 실패하면 수락 오디오 label을 `수락된 오디오 (저장 확정과 별개): 확인 불가`로 두고 tick의 나머지를 계속한다. 손으로 정한 리터럴이며, 판정의 "합계를 확인 불가로"를 따른다.
- **R4(불변).** 녹음·저장 경로(`app/`, `storage/`), `ai_bridge.py`, `content.py`는 바꾸지 않는다. 바꾸는 것은 `ui/main.py`의 `_tick`과 모듈 상수 1개뿐이다. busy일 때 `chunks = []`인 BASE 동작(수락 오디오가 0부터 다시 셈)은 그대로 둔다. 이는 GS-P01b의 C-L이 다룬다.
- **범위 밖:** `_live_tick` 자체의 방어(G11b 후속 보조 단위), AI 상태 문구, 선택 상세(GS-P01b), content 내부(G-P12c).

## 2. 인자

| 인자 | 동치류 | 근거 |
|---|---|---|
| Z 잔여 | 없음 / 있음(실제 `.tmp-` 파일) | 재현 R-*·C-* |
| L 임시 전사 | 켬 / 끔 | 켬이면 `_live_tick`이 예외를 내고, 끔이면 `chunks`가 예외를 낸다(재현 §1(b′)) |
| F 녹음 결함 | 저장(잔여가 실제 append를 거부, 대조는 OSError seam) / 장치(`{"event": "error"}` health) | 재현 CASES |
| X 격리 대상 예외(주입) | 대상 `ai_bridge.tick`·`library.chunks` × 종류 `KeyError`·`StateConflict`(ValueError 계열)·`OSError`·`sqlite3.Error` / 집합 밖 `RuntimeError` | R2 집합의 각 원소를 고정한다. 집합 밖 예외는 R1 순서를 판별한다 |
| E 진입 | `_tick()` 직접 호출 / `timer.timeout.emit()`(PySide slot) / 실제 250 ms timer | 재현 tick·timer_emit·real_timer |

## 3. 분모와 행(유일 ID, 16행)

공통 준비는 재현 시험의 Rig와 같다. 장치 없는 Source, 합성 모델 폴더와 가짜 STT, 실제 Library와 창, 멈춘 timer를 쓴다. 기준 tick에서 오류 0과 REC 표시를 확인한 뒤 결함을 넣는다.

**공통 oracle(손 리터럴).**
- STORAGE_INDICATOR `저장 오류 · 녹음 지속을 확인할 수 없습니다`
- STORAGE_ALERT `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.`
- DEVICE_ALERT `장치 상태: DEVICE_INVALIDATED_FIXTURE`
- DEVICE_INDICATOR `장치 오류 · 일부 원본 보존 · 상태 확인 필요`
- UNKNOWN_CAPTURED `수락된 오디오 (저장 확정과 별개): 확인 불가`
- **sentinel tick:** indicator·warning·track_health·captured·미터를 표지값으로 바꾼 뒤 tick을 1회 돌린다. 모든 구간이 실행됐으면 모든 표지가 바뀐다. 구간은 S0 경과, S2/S3/S5 indicator, S2/S5/S6 warning, S4 track_health, S7 captured, S8 미터다.
- **excepthook:** `timer.timeout.emit()`과 실제 timer에서의 PySide slot 예외 수집이다.
- **세션 상태:** SQLite 읽기 전용으로 읽는다(재현과 같다).

| ID | Z | L | F·주입 | 손 기대(수정본) | BASE 예상 |
|---|---|---|---|---|---|
| X1-R-S | 있음 | 켬 | 저장(잔여가 거부) | **첫 tick부터** 직접 호출 예외 0. indicator = STORAGE_INDICATOR, warning = STORAGE_ALERT, captured = UNKNOWN_CAPTURED. sentinel 6구간 모두 실행. timer emit excepthook 0. 세션은 RECORDING(잔여가 interruption 표시도 거부, 재현과 같음) | FAIL(tick마다 DHU, REC 표시 고정) |
| X1-R-S-off | 있음 | 끔 | 저장 | 위와 같음 | FAIL(`chunks` DHU, captured·미터 미실행) |
| X1-R-D | 있음 | 켬 | 장치 | 첫 tick부터 예외 0. warning = DEVICE_ALERT, indicator = DEVICE_INDICATOR, captured = UNKNOWN_CAPTURED. sentinel 모두 실행. excepthook 0 | FAIL(REC 고정) |
| X1-R-D-off | 있음 | 끔 | 장치 | 위와 같음 | FAIL(`chunks` DHU, captured·미터 미실행) |
| X1-C-S | 없음 | 켬 | 저장(OSError seam) | 재현 대조와 같다. STORAGE 표시, captured는 숫자, sentinel 모두 실행, excepthook 0, 세션 INTERRUPTED | PASS(회귀 방지) |
| X1-C-D | 없음 | 켬 | 장치 | 재현 대조와 같다. DEVICE 표시, sentinel 모두 실행, excepthook 0 | PASS(회귀 방지) |
| X1-XO-tick | 없음 | 켬 | 저장(OSError seam) + `ai_bridge.tick`이 `RuntimeError` | 직접 호출은 `RuntimeError`를 그대로 낸다(집합 밖, 격리 안 함). 그래도 sentinel 6구간이 모두 실행됐고 STORAGE 표시가 나온다(R1 순서) | FAIL(RuntimeError가 먼저 나서 구간 미실행) |
| X1-TICK-{KeyError, StateConflict, OSError, sqlite3} | 없음 | 켬 | 저장(OSError seam) + `ai_bridge.tick`이 해당 예외 | 직접 호출 예외 0, STORAGE 표시, sentinel 모두 실행, excepthook 0(4행) | FAIL(예외 전파, 구간 미실행) |
| X1-CHUNKS-{KeyError, StateConflict, OSError, sqlite3} | 없음 | 끔 | 저장(OSError seam) + `library.chunks`(`_tick` 호출자 frame만)가 해당 예외 | 직접 호출 예외 0, captured = UNKNOWN_CAPTURED, 미터 실행(sentinel 모두 실행), excepthook 0(4행) | FAIL(예외 전파, captured·미터 미실행) |
| X1-TIMER-R-S | 있음 | 켬 | 저장 | 실제 250 ms timer로 1초 이상 돌린다. excepthook 0, indicator = STORAGE_INDICATOR(벽시계 보조 행) | FAIL(timeout마다 slot 예외) |

- **분모:** 4 + 2 + 1 + 4 + 4 + 1 = **16**. 시험 parametrize ID 16개는 표 ID와 같다.
- **위험 기반 선택.** Z×L×F의 8조합 가운데 잔여 4개와 대조 2개를 두었다. 잔여 없음 × 끔 대조는 BASE에서도 예외가 없어 빠진 행이 판별할 것이 없다. X는 집합 원소마다 1행씩, 대상 2개에 두고, 집합 밖은 순서 판별 1행이다.
- **결정성:** timer를 멈추고 시험이 tick을 직접 부른다. writer 결함은 실제 잔여 또는 seam으로 만들고 `storage_failed`와 writer 종료를 술어 대기로 기다린다(재현과 같다). 실제 timer 행만 벽시계를 쓰며, 결과는 "1초 이상 동안 excepthook 0"이라는 느슨한 형태다.
- **영수증 전제:** 행마다 새 Library와 새 창을 쓰고, 결함 전에 READY를 단언한다. 잔여 행은 잔여 뒤 HISTORY_UNAVAILABLE 계열을 기대한다.

## 4. 독립 oracle

- 기대는 손 리터럴과 재현 관측(`build/x1-live-tick/observations/obs1/*.json`)에서 왔다. 제품 helper(`capture_status`, `track_health_lines`)로 기대를 계산하지 않는다.
- 실행 구간은 sentinel 표지로 관측한다. 제품 내부 호출 횟수에 기대지 않는다.
- 주입은 대상 호출 하나로 한정한다. `ai_bridge.tick`은 창의 bridge 인스턴스 속성이고, `library.chunks`는 바로 위 호출자 frame이 `_tick`인 호출만이다. 주입이 1회 이상 발화했는지 보조 단언한다.

## 5. 변이(단일 지점)

| ID | 변이 | facet | 목표 행 |
|---|---|---|---|
| XT1 | 격리된 `ai_bridge.tick()` 블록을 `_tick` 앞쪽(녹음 구간 전)으로 되돌림(순서, 블록 이동이라 2 span) | R1 | X1-XO-tick |
| XT2 | `ai_bridge.tick()`의 try/except 격리 제거 | R2 | X1-R-S, X1-R-D, X1-TICK-* |
| XT3 | `chunks` 읽기의 try/except 격리 제거 | R2 | X1-R-S-off, X1-R-D-off, X1-CHUNKS-*. 잔여 행은 L을 켜도 chunks를 지나므로 X1-R-S·X1-R-D·X1-TIMER-R-S도 잡는다 |
| XT4 | `chunks` 실패 때 '확인 불가' 대신 `chunks = []`(합계 0으로 표시) | R3 | 잔여 4행, X1-CHUNKS-*, X1-TIMER-R-S |
| XT5 | `chunks` 실패 때 tick의 나머지를 `return`으로 건너뜀 | R2·R3 | 잔여 4행, X1-CHUNKS-*, X1-TIMER-R-S(captured가 '확인 불가'로 바뀌지 않음) |
| XT6 | 안전 집합에서 `ValueError` 제거 | R2 | 잔여 4행, X1-TICK-StateConflict, X1-CHUNKS-StateConflict |
| XT7 | 안전 집합에서 `KeyError` 제거 | R2 | X1-TICK-KeyError, X1-CHUNKS-KeyError |
| XT8 | 안전 집합에서 `OSError` 제거 | R2 | X1-TICK-OSError, X1-CHUNKS-OSError |
| XT9 | 안전 집합에서 `sqlite3.Error` 제거 | R2 | X1-TICK-sqlite3, X1-CHUNKS-sqlite3 |
| XT10 | 미터 구간을 `ai_bridge.tick()` 뒤로 옮김(부분 순서, 블록 이동이라 2 span) | R1 | X1-XO-tick |

정상본 PASS와, 변이를 하나씩 넣었을 때 목표 행의 목표 단언 FAIL을 기록한다. 수집 오류는 세지 않는다.

## 6. 제외·미검증

- 녹음 객체가 없을 때의 `_tick`, 일시정지 중 잔여, 다중 트랙은 재현 범위 밖이라 두지 않는다. 순서와 격리는 같은 코드 경로다.
- 실제 WASAPI, 창 모드와 frozen 배포, 실장비는 실행하지 않는다.
- `_live_tick` 자체의 방어(G11b)는 범위 밖이다. 이 단위 뒤에도 `_live_tick`은 잔여 동안 매 tick 실패한다. 다만 격리되어 녹음 표시를 가리지 않는다.

## 7. 실행 결과(작성자 실행, `build/gs-p01-x1-tick-fix/runs/`)

- **사본:** `run/base-lf`(6a69f8c LF archive + 새 시험), `run/cand-lf`(+ 후보 main.py), `run/cand-crlf`(autocrlf=true archive + CRLF 후보, .py 241/241 CRLF).
- **실행기:** `work/run.sh`. 옵션은 `-p no:cacheprovider -W error::ResourceWarning`, offscreen이고, RAM 6 GB 미만 또는 커밋 여유 2 GB 미만이면 거부한다.
- **BASE(`base-1`):** 14 FAIL / 2 PASS. PASS는 대조 X1-C-S·X1-C-D다. FAIL은 모두 목표 단언에서 났다.
  - 잔여 4행: tick 직접 호출 예외(`ValidationError('DELETION_HISTORY_UNAVAILABLE')`, 432행)
  - XO: 구간 미실행(465행)
  - TICK-*·CHUNKS-*: 예외 전파(486·513행)
  - TIMER: slot 예외 기록 4건 이상(534행)
- **후보:** LF `cand-1~4` 4회 64/64 PASS(회당 약 36초), CRLF `crlf-1` 16/16 PASS.
- **변이(`work/mutants_x1.py`, `runs/mutation-summary.json`):** **10/10 KILLED**. 목표 행 누락 0, 수집 오류 0이고, 복원 hash는 후보와 같다.
  - XT1·XT10: XO(465)
  - XT2: 잔여 켬 2행·TICK-*·TIMER
  - XT3: 잔여 4행·CHUNKS-*·TIMER
  - XT4·XT5: 잔여 4행(440 captured)·CHUNKS-*(514)·TIMER(536)
  - XT6: 잔여 4행·TICK/CHUNKS-StateConflict·TIMER
  - XT7·XT8·XT9: 해당 종류의 TICK·CHUNKS 각 1행
- **정적:** ruff check·format PASS(두 코드 파일), mypy(`src/recoryn scripts packaging`) 100 files 오류 0. 시험 파일은 프로젝트 mypy 범위 밖이다.
- **관련 tests/ui 모듈 LF·CRLF:** 하위 에이전트가 실행한다(`runs/reg-lf`, `reg-crlf`). 결과는 report에 적는다.
- **HEAVY:** `tests/ui/test_basis_a11y_ui.py`(1254)는 실행하지 않았다. root에 요청한다.
