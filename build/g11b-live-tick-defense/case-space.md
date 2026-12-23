# G11b-LIVE-TICK-DEFENSE 경우의 수(코드 전)

상태: **코드 전 봉인본**. 작성 rcy-claude-p9(w5:p9, root 배정 r32). 자기 최종 승인은 0이다. 행은 모두 계획이고 실행 집합 E는 0이다.

## 0. 근거와 범위

- **근거.**
  - X-1 재현 `build/x1-live-tick/report.md` §5-2: `ai_bridge` 방어는 2순위(G11b)이고, R-S-off가 남으므로 X1을 대체하지 않는다.
  - 판정 `build/x1-live-tick/severity-decision.json`(S1, "G11b `_live_tick` defense is a later secondary unit")
  - `build/g-p12c/root-eval/eval.md` §7 X-1: 소유는 GS-P01b C-R4와 G11b(R6b)
  - GS-P01 계약 r4 GD-18·C-R8: R6b `_live_tick` 읽기는 범위 밖이고 G11b 소유다
- **BASE.** main `ddbb909`. `src/recoryn/ui/ai_bridge.py`는 1592줄이다. 대상은 `DesktopAI.tick` `:1354-1445`와 `_live_tick` `:1500-1543`이다.
- **X1과의 관계.** X1-TICK-FIX(p8) 후보 파일은 `ui/main.py`, `tests/ui/test_x1_tick_isolation_ui.py`, `docs/testing/gs-p01-x1-tick-cases.md`다. 이 단위 파일과 겹침은 0이다. 이 단위는 X1 없이(BASE `main.py`) 확인한다.
- **바꾸지 않는 것.** 녹음·저장 경로(`app/`, `storage/`), 실제 STT 호출(`_transcribe` 본문, provider, worker), `main.py`, `a11y.py`.

## 1. 요구(이 단위의 계약)

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-L1 | `_live_tick`의 읽기·준비 구간에서 안전 집합 {`ValueError`(ValidationError·StateConflict 포함), `KeyError`, `OSError`, `sqlite3.Error`} 예외가 나면 이번 tick의 임시 전사를 보류한다. 대상 구간은 다음과 같다. ① `library.get_session` ② 첫 live tick의 `_history.list_for_session` ③ 이전 live job의 `service.jobs.get` ④ `_transcribe` 진입부 동기 읽기(`library.chunks` 등) | `_live_tick` 밖으로 나가는 예외 0. 새 live 작업 제출 0(`busy` 그대로 False, provider 호출 0). `_live_blocked`에 넣지 않는다(다음 tick에 다시 시도) |
| C-L2 | 안전 집합 밖 예외(예: `TypeError`)는 숨기지 않는다 | 그대로 밖으로 나간다. 안내 0 |
| C-L3 | 보류 안내는 AI 패널 `job_status`에 같은 상태에서 한 번만 쓴다. 상태 = (녹음 세션, 보류 code) | 삭제 이력 거부(`args == ("DELETION_HISTORY_UNAVAILABLE",)`인 ValidationError·StateConflict)는 정확히 "삭제 이력 확인 불가 · 임시 전사 보류"다. 그 밖의 안전 집합은 정확히 "세션 상태 확인 불가 · 임시 전사 보류"다. 예외 문자열·경로 노출은 0이다 |
| C-L4 | 상태 초기화 | 읽기가 거부 없이 끝난 tick은 보류 상태를 지운다. 그래서 같은 거부가 다시 생기면 다시 한 번 알린다. code가 바뀌면 새 상태다. live를 끄면 이른 return이므로 상태를 지우지 않는다(같은 상태 유지) |
| C-L5 | `DesktopAI.tick`의 다른 구간과 독립 | 선택 세션 구간(앞 구간)이 예외로 끝나도 같은 tick의 `_live_tick`은 실행된다. 앞 구간의 예외는 그대로 밖으로 나간다(격리는 X1 `main.py` 소유). `_live_tick`의 보류는 앞 구간에 영향 0 |
| C-L6 | 녹음·저장·STT 불변 | writer 거부, `storage_failed`, 세션 상태, provider 호출은 BASE와 같다 |

## 2. 가족과 분모

| 가족 | 분할 | 구동 | Ω=F / E |
| --- | --- | --- | --- |
| LA `_live_tick` 단독 | 아래 10행(구간 × 예외) | rig 위에서 `ai_bridge._live_tick()` 직접 호출 | **10 / 0** |
| LN 안내 상태 | 사건열 4개 | `_live_tick()` 반복 | **4 / 0** |
| LI tick 구간 독립 | 3행 | `ai_bridge.tick()` | **3 / 0** |
| RS 재현 행의 ai_bridge 단독 관점(X1 없음, BASE `main.py`) | R-S, R-D, R-S-off, C-S, C-D, 회복 | `MainWindow._tick()`과 `timer.timeout` | **6 / 0** |
| 합계 | | | **23 / 0** |

**LA(10).**

| ID | 주입 구간 | 예외 | 기대 안내 |
| --- | --- | --- | --- |
| G11B-LA-01 | ① 실제 `.tmp-` 잔여 | `ValidationError("DELETION_HISTORY_UNAVAILABLE")`(주입 아님) | H |
| G11B-LA-02 | ① | `StateConflict("DELETION_HISTORY_UNAVAILABLE")` | H |
| G11B-LA-03 | ① | `StateConflict("CONTENT_SESSION_MISSING")` | G |
| G11B-LA-04 | ① | `KeyError(canary)` | G |
| G11B-LA-05 | ① | `OSError(canary)` | G |
| G11B-LA-06 | ① | `sqlite3.OperationalError(canary)` | G |
| G11B-LA-07 | ② 첫 live tick | `sqlite3.OperationalError(canary)` | G |
| G11B-LA-08 | ③ 이전 live job 있음 | `KeyError(canary)` | G |
| G11B-LA-09 | ④ `_transcribe` 진입부 `library.chunks` | `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | H |
| G11B-LA-10 | ① | `TypeError(canary)`(안전 집합 밖) | 없음, 예외가 그대로 나감 |

- H = "삭제 이력 확인 불가 · 임시 전사 보류", G = "세션 상태 확인 불가 · 임시 전사 보류"(손 literal).
- 주입은 GUI 스레드 호출에만 건다. 녹음 worker 스레드의 같은 메서드 호출은 원본 그대로 둔다.

**LN(4).** ①에 주입한다.

| ID | 사건열 | 기대 |
| --- | --- | --- |
| G11B-LN-01 | H, H, H | 보류 문구 쓰기 1회 |
| G11B-LN-02 | H, H, G, H | 3회(H, G, H) |
| G11B-LN-03 | H, 회복(주입 해제, 읽기 성공), H | 2회 |
| G11B-LN-04 | H, live 끔 tick, live 켬, H | 1회 |

**LI(3).**

| ID | 구동 | 기대 |
| --- | --- | --- |
| G11B-LI-01 | 앞 구간 `_name_policy_control`이 `ValueError(canary)` | `tick()`은 그 ValueError를 낸다. 같은 tick에 `_live_tick`이 정상 경로로 `_transcribe`에 도달한다 |
| G11B-LI-02 | 앞 구간이 `TypeError(canary)` | 같다(TypeError가 나가고 live는 실행됨) |
| G11B-LI-03 | 앞 구간 정상 + ① 주입 H | `tick()` 예외 0. 앞 구간 실행(`request_attestation_check` spy 1회). 안내 H |

**RS(6).** 재현 시험 `build/x1-live-tick/test_x1_live_tick.py`(`08fb1151…`)의 rig를 tests/ui 격리 아래로 옮긴다. BASE `main.py` 그대로(X1 없음)에서 기대는 다음과 같다.

| ID | 재현 행 | 기대(tick 3회 + sentinel tick + timer 1회) |
| --- | --- | --- |
| G11B-RS-01 | R-S(잔여 + live + 저장 오류) | ai_bridge frame이 있는 예외 0. `_tick` 예외가 나면 첫 recoryn frame 뒤가 `library.py chunks`다(R-S-off와 같은 모양). 저장 오류 indicator·alert가 보인다. provider 호출 0. 안내 H는 1회. writer 거부 1건("Incomplete deletion intent"), 세션 RECORDING(C-L6) |
| G11B-RS-02 | R-D(잔여 + live + 장치 오류) | ai_bridge 유래 예외 0. 장치 indicator·alert가 보인다. 안내 H는 1회 |
| G11B-RS-03 | R-S-off(live 끔) | BASE와 같다(`chunks` 예외, 저장 오류 보임). 안내 0 |
| G11B-RS-04 | C-S(잔여 없음 + 저장 오류) | 예외 0. 저장 오류 indicator. 안내 0 |
| G11B-RS-05 | C-D(잔여 없음 + 장치 오류) | 예외 0. 장치 alert. `_transcribe` 도달. 안내 0 |
| G11B-RS-06 | R-S 뒤 잔여 제거 | 제거 뒤 tick 예외 0. 저장 오류 indicator. 안내 H는 제거 전 1회뿐 |

- timer 행(RS-01·02): `timer.timeout.emit()` 때 excepthook 보고 중 ai_bridge frame을 가진 것이 0이다.

**BASE 기대.**
- FAIL 19: LA-01~09, LN 4, LI 3, RS-01·02·06
- PASS 4: LA-10, RS-03·04·05(경계·대조)
- 후보에서는 23행 모두 PASS다.

## 3. oracle 규약

- 기대는 손 literal과 손 표다. 제품의 안내 상수, 안전 집합 상수, `main.py` 문구 상수를 import하지 않는다. `main.py` 문구는 재현 시험과 같은 손 literal이다.
- 안내 횟수는 `panel.job_status.setText` spy로 센다. 횟수는 정확한 문구 일치로 센다.
- canary `G11B_CANARY C:\G11B\secret tok-7c2d`가 `job_status`·`warning`·`indicator`에 없어야 한다.
- 새 live 작업 제출 0은 세 가지로 본다. 호출 직후 `ai_bridge.busy is False`, `_live_jobs` 불변, provider 호출 수 불변.
- 행마다 새 rig(Library, MainWindow, 녹음)를 쓴다. Library를 쓰므로 rig 준비 뒤 `deletion_history_status()`가 READY인지 단언한다(RV-02와 같은 원칙).
- QTimer는 멈추고 tick은 시험이 직접 구동한다. sleep으로 순서를 만들지 않는다.

## 4. 제외와 사유

- **X1과 결합한 tree:** X1이 공개되면 그 단위가 `main.py` 격리를 맡는다. 이 단위는 X1 없이 `_live_tick` 예외 0을 보이는 것이 목적이다.
- **실제 WASAPI·장치·모델·네트워크:** 장치 없는 source, 합성 모델 폴더, 가짜 STT를 쓴다.
- **선택 세션 AI 블록 안의 읽기 실패(`panel.load` 등):** G-P12c·GD-13 소유다.
- **`_transcribe`가 작업을 제출한 뒤의 worker 실패:** 기존 `failed` 경로(`_live_blocked`)이고 바꾸지 않는다.

## 5. 변이(실행은 HEAVY 요청)

| ID | 결함 | 검출 행 | 구분 |
| --- | --- | --- | --- |
| ML-01 | `_live_tick` 방어 제거 | LA-01~09, RS-01·02·06, LN 전부 | 필수 |
| ML-02 | 잡는 예외를 ValidationError만으로 좁힘 | LA-02~08 | 필수 |
| ML-03 | 잡는 예외를 `Exception`으로 넓힘 | LA-10 | 필수 |
| ML-04 | 안내를 tick마다 씀 | LN-01, RS-01 | 필수 |
| ML-05 | 성공 tick에 상태를 지우지 않음 | LN-03 | 필수 |
| ML-06 | 보류 대신 `_live_blocked`에 넣음(영구 차단) | LN-03, RS-06 | 필수 |
| ML-07 | `tick`의 finally 제거(앞 구간 예외 때 live 건너뜀) | LI-01·02 | 필수 |
| ML-08 | 앞 구간 예외까지 삼킴(try/except) | LI-01·02 | 필수 |
| ML-09 | 모든 거부를 H 문구로 | LA-03~08 | 선택 |
| ML-10 | 안내에 `str(error)` 포함 | LA-04~08(canary) | 선택 |

## 6. 파일(후보)

- `src/recoryn/ui/ai_bridge.py`
- 신규 `tests/ui/test_g11b_live_tick_defense_ui.py`
- `docs/testing/g11-resource-policy-cases.md` 끝에 `§G11b-LIVE-TICK-DEFENSE` 절 추가

## 7. 시간 예산

- 모듈 60초 이하가 목표다. 23행 × rig 1개다.
- 동시 시험 프로세스는 2개 이하다.
- 변이 10개 묶음은 HEAVY 요청이다.
