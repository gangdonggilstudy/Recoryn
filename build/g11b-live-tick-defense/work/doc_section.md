
## §G11b-LIVE-TICK-DEFENSE(X-1 보조 방어, ddbb909 기준)

- **근거.** X-1(S1)의 보조 방어 단위다.
  - X-1: 녹음 중 deletion-journal `.tmp-` 잔여와 "녹음 중 임시 전사"가 겹치면 `DesktopAI._live_tick`의 `get_session`이 tick마다 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 내고, 그 예외가 저장 오류 표시를 가린다.
  - 재현은 `build/x1-live-tick/report.md`, 판정은 `severity-decision.json`이다.
  - 주 수정 X1-TICK-FIX는 `MainWindow._tick`을 격리한다(GD-26, GS-P01 C-R4). 이 단위는 `ai_bridge.py` 쪽 방어다. `_live_tick` 읽기(R6b)는 GS-P01 GD-18·C-R8에서 G11b 소유로 남겼다.
  - 이 단위만으로는 R-S-off(`main.py`의 `library.chunks` 읽기)가 남으므로 X1을 대체하지 않는다.
- **파일.** `src/recoryn/ui/ai_bridge.py`, 신규 `tests/ui/test_g11b_live_tick_defense_ui.py`, 이 절.
  - X1 후보 파일(`ui/main.py`, `tests/ui/test_x1_tick_isolation_ui.py`, `docs/testing/gs-p01-x1-tick-cases.md`)과 겹침은 0이다.
  - 바꾸지 않은 것: 녹음·저장 경로, `_transcribe` 본문, provider·worker, `main.py`, `a11y.py`
- **경우의 수는 코드보다 먼저 썼다**(`build/g11b-live-tick-defense/case-space.md`, 봉인 2026-12-23T03:09:29Z).

### 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-L1 | `_live_tick`의 읽기·준비 구간에서 안전 집합 {`ValueError`(ValidationError·StateConflict 포함), `KeyError`, `OSError`, `sqlite3.Error`}이 나면 이번 tick의 임시 전사를 보류한다. 대상 구간은 다음 네 곳이다. ① `library.get_session` ② 첫 live tick의 `_history.list_for_session` ③ 이전 live job 기록의 `service.jobs.get` ④ `_transcribe` 진입부 동기 읽기 | `_live_tick` 밖으로 나가는 예외 0. 새 live 작업 제출 0. `_live_blocked`에 넣지 않는다(다음 tick에 다시 시도) |
| C-L2 | 안전 집합 밖(예: `TypeError`)은 숨기지 않는다 | 그대로 나간다. 안내 0 |
| C-L3 | 보류 안내는 AI 패널 `job_status`에 같은 상태(녹음 세션, 보류 code)에서 한 번만 쓴다 | 삭제 이력 거부(`args == ("DELETION_HISTORY_UNAVAILABLE",)`인 ValidationError·StateConflict)는 "삭제 이력 확인 불가 · 임시 전사 보류"다. 그 밖은 "세션 상태 확인 불가 · 임시 전사 보류"다. 예외 문자열 노출 0 |
| C-L4 | 상태 초기화 | 읽기가 거부 없이 끝난 tick은 상태를 지운다. code가 바뀌면 새 상태다. live를 끄는 이른 return은 상태를 지우지 않는다 |
| C-L5 | `DesktopAI.tick`의 다른 구간과 독립 | 선택 세션 구간이 예외로 끝나도 같은 tick의 `_live_tick`이 실행된다. 그 예외는 그대로 나간다(격리는 X1 소유) |
| C-L6 | 녹음·저장·STT 불변 | writer 거부, `storage_failed`, 세션 상태, provider 호출이 BASE와 같다 |

**구현.**
- 모듈 상수 `_LIVE_READ_ERRORS`·`_LIVE_HOLD_TEXT`를 둔다.
- `tick`은 `try: _selected_tick() finally: _live_tick()`이다. 기존 본문은 `_selected_tick`으로 이름만 바꿨다.
- `_live_tick`은 기존 이른 return 조건 뒤 `_live_step`(기존 본문 그대로)을 안전 집합으로 감싼다.
- 상태는 `_live_hold`(세션, code)이다.
- BASE 대비 +37/−2줄이다(`build/g11b-live-tick-defense/work/ai_bridge.diff`).

### 경우의 수(23행)

| 가족 | 분할 | 구동 | Ω=F / E |
| --- | --- | --- | --- |
| LA `_live_tick` 단독 | 구간 ①~④ × 예외(아래 표) 10 | rig 위에서 `_live_tick()` 직접 | 10 / 10 |
| LN 안내 상태 | 사건열 4 | `_live_tick()` 반복 | 4 / 4 |
| LI tick 구간 독립 | 3 | `tick()` | 3 / 3 |
| RS 재현 행(X1 없음, BASE `main.py`) | R-S, R-D, R-S-off, C-S, C-D, 회복 | `MainWindow._tick()`과 `timer.timeout` | 6 / 6 |
| 합계 | | | **23 / 23** |

**LA 행.** H는 삭제 이력 문구, G는 그 밖 문구다.

| ID | 구간 | 예외 | 안내 |
| --- | --- | --- | --- |
| LA-01 | ① 실제 잔여 | DHU ValidationError | H |
| LA-02 | ① | `StateConflict(DHU)` | H |
| LA-03 | ① | `StateConflict("CONTENT_SESSION_MISSING")` | G |
| LA-04 | ① | `KeyError` | G |
| LA-05 | ① | `OSError` | G |
| LA-06 | ① | `sqlite3.OperationalError` | G |
| LA-07 | ② | `sqlite3.OperationalError` | G |
| LA-08 | ③ | `KeyError` | G |
| LA-09 | ④ `library.chunks` | DHU ValidationError | H |
| LA-10 | ① | `TypeError` | 없음, 예외가 그대로 나감 |

- **LN 행.** 기대 안내 횟수는 다음과 같다.
  - H·H·H는 1회다.
  - H·H·G·H는 3회다.
  - H·회복·H는 2회다.
  - H·live 끔·live 켬·H는 1회다.
- **LI 행.**
  - 앞 구간 `ValueError`·`TypeError`: 그 예외가 나가고 live는 `_transcribe`에 도달한다.
  - 앞 구간 정상 + 보류: 예외 0, 앞 구간 실행, 안내 H다.
- **RS 행.** 재현 시험(`build/x1-live-tick/test_x1_live_tick.py`)의 rig를 tests/ui 격리 아래로 옮겼다.
  - 잔여 행에서는 ai_bridge frame을 가진 예외가 0이다. `_tick` 예외는 `library.chunks`에서 난다(R-S-off 모양).
  - 저장 오류·장치 indicator와 alert는 X1 없이도 보인다.
  - provider 호출은 0이고, 안내 H는 1회다.
  - 대조 행에서는 예외가 0이다.
- **주입.** 주입은 바로 위 호출자 함수 이름이 live 경로(`_live_tick`·`_live_step`, ④는 `_transcribe`)일 때만 건다. 그래서 녹음 worker, 선택 세션 load, `MainWindow._tick`의 같은 읽기는 원본 그대로다.
- **LA-08의 전제.** 녹음 직후에는 봉인된 chunk가 없어 실제 live job이 생기지 않는다. 그래서 서비스를 만든 뒤 `_live_jobs`에 이전 job id를 기록해 그 기록 읽기를 거부한다. 코드 전 경우의 수의 "이전 live job 있음"을 이렇게 구현했다.
- **oracle.**
  - 문구는 손 literal이다. 제품 상수는 import하지 않는다.
  - 안내 횟수는 `job_status.setText` spy로 센다.
  - canary(`G11B_CANARY …`)가 나오면 안 된다.
  - 행마다 새 rig를 쓰고 READY를 단언한다.

### 작성자 게이트 결과

[게이트 결과 대기]

### 남은 위험

- **R-S-off.** `main.py`의 `library.chunks` 읽기는 X1이 닫는다. 이 단위만으로는 잔여가 있는 동안 수락 오디오와 미터가 갱신되지 않는다.
- **안내 방식.** `job_status` 문구만 쓰고 announcer는 쓰지 않는다. 기존 `_live_tick` 보류 문구와 같은 방식이다.
- **미실행.** 실제 WASAPI, 창 모드·frozen 배포, Python 3.11, 원격 CI는 돌리지 않았다.
