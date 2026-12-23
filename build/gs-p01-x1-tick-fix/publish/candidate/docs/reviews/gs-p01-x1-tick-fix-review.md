# GS-P01-X1-TICK-FIX 녹음 중 저장 오류 표시 가림(S1) 수정 검토

녹음 중 deletion-journal `.tmp-` 잔여가 생기고 "녹음 중 임시 전사"가 켜져 있으면, `DesktopAI._live_tick`이 tick마다 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`를 냈다. 이 예외는 `ai_bridge.tick`과 `MainWindow._tick` 밖으로 나갔다. 같은 잔여 때문에 writer가 append를 거부해 저장이 멈췄는데도, 그 뒤의 저장 오류 indicator·alert, 장치 alert, 트랙 건강, 수락 오디오, 미터, 삭제 대기 갱신이 모두 건너뛰어졌다. 화면은 "녹음 중 · 로컬 저장"을 계속 보였고, 놓친 오디오는 복구할 수 없었다. 임시 전사를 꺼도 `library.chunks` 읽기에서 같은 예외가 나 수락 오디오와 미터가 멈췄다. 오케스트레이터는 이를 S1로 판정했다(판정 GD-26).

수정은 `src/recoryn/ui/main.py`의 `MainWindow._tick` 한 곳이다.
- 녹음 상태, 건강, 저장 오류, 장치 alert, dropped, 미터, 삭제 대기 구간을 모두 `ai_bridge.tick()` 앞으로 옮겼다.
- `ai_bridge.tick()`과 `library.chunks` 읽기를 각각 안전 예외 집합(KeyError, ValueError, OSError, sqlite3.Error)으로 격리했다. 그 밖의 예외는 그대로 나간다.
- `chunks` 읽기가 실패하면 수락 오디오를 '확인 불가'로 두고 tick을 계속한다.
- 녹음·저장 경로와 STT 호출은 바꾸지 않았다.

`tests/ui/test_x1_tick_isolation_ui.py`의 16행이 재현 행(R-S, R-D, R-S-off)을 수정 뒤 기대로 뒤집어 확인한다. 첫 tick에 저장 오류 indicator와 alert가 나오고, sentinel 구간이 모두 실행되고, excepthook이 0이다. 삭제 대기 구간의 순서와 호출 순서도 고정한다(검토 X1R-PB-01 반영). 경우의 수는 `docs/testing/gs-p01-x1-tick-cases.md`에 있다. 보조 방어(`ai_bridge.py`)는 별도 단위 G11b가 맡는다.

이 문서는 비작성자 검토 R1·R2(rcy-claude-pb)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p8이다. 재현은 오케스트레이터의 하위 에이전트가 했다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 재현 보고: `build/x1-live-tick/report.md`, raw SHA256 `fed6267e52a020db1aab254887f0814a711d93ba290df1cad33b6cfd4aa09bc3`(REPRODUCED). 심각도 판정: `build/x1-live-tick/severity-decision.json`, raw SHA256 `6047f5c2d06723bf892a3f408d080d0f5400e05370caecc3373ba977e80f1096`(S1, GD-26).
- R1 원문: 원 파일 `build/gs-p01-x1-tick-fix/review-pb-r1/report.md`, raw SHA256 `48d05b1d7b971544f8b4612a04b112ec5c8d762d9fcf23611a01007a506415b7`. ACCEPTABLE, S3 2(X1R-PB-01 삭제 대기 순서 미고정, X1R-PB-02 사례 문서 시점 서술).
- R2 원문: 원 파일 `build/gs-p01-x1-tick-fix/review-pb-r2/report.md`, raw SHA256 `f79baf0a5df2ceb9cc5716f4adb6c962075c4e34ddb07ebf0fa5fd4e792b11c4`. ACCEPTABLE, 남은 발견 0. main.py는 r1과 같고, 16행이 2b8275a와 main e76cf56에서 LF·CRLF 16/16이며, 변이 MR4를 15행이 잡는다.
- 작성자 증거: `build/gs-p01-x1-tick-fix/report.md` raw SHA256 `85a9a25d82000cd6d04e79765cffb6b57901ee42167712c588e478757a7f370e`, `build/gs-p01-x1-tick-fix/r2/report.md` raw SHA256 `be9c87c34911f464eba5921e386c8b0306a07751a1b4416a1e4904de3531420b`(시험 r2, 변이 XT1~XT11 11/11 KILLED).
- 오케스트레이터 무거운 실행: X1 r1 시험과 GS-P01b r3 후보를 합친 tree(main.py는 GS-P01b 후보 `89feac97…`)에서 a11y 1254 LF·CRLF PASS, `Internal C++ object` 0(`build/gs-p01b/heavy-root/report.md`). 이 tree는 아래 공개 파일과 같지 않다(검토 X1PUB-PB-01 반영).
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/main.py LF SHA256 `03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc`
  - tests/ui/test_x1_tick_isolation_ui.py LF SHA256 `1871ed6f0ced86e0a79243045ec0ca8dc1fefdd6ed2eadf8b4879b1779de3630`
  - docs/testing/gs-p01-x1-tick-cases.md LF SHA256 `0273bf2586334f3cdc4d6392e4eb787237a7e2e4bf7caa52fb46a163a834bbbc`

## 검토 R1 원문

**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 2.**
- X-1(S1)은 후보에서 해소됐다. 근거는 독립 재현 세 갈래다.
  - 원 재현 시험이 BASE에서 8/8 PASS(결함 재현)이고 후보에서 결함 단언 5행이 FAIL이다.
  - 뒤집은 독립 probe가 BASE에서 11 FAIL, 후보에서 LF·CRLF 12/12 PASS다.
  - 작성자 16행이 후보에서 PASS다.
- 순서 되돌림, AI tick 격리 제거, chunks 격리 제거 변이는 모두 KILLED다.
- S3 2건(U1·U2)은 공개 전에 정정하거나, `docs/quality-system.md:112`에 따라 root가 보류 사유·담당·기한을 기록해 수락해야 한다.
  - **X1R-PB-01:** C-R4의 삭제 대기 순서가 작성자 시험에 고정되지 않았다. 변이 MR4가 작성자 16행을 통과한다.
  - **X1R-PB-02:** 공개될 사례 문서에 작성 시점 상태와 미래형 문장이 남아 있다.

GS-P01-X1-TICK-FIX(S1) 비작성자 검토 r1이다(root 배정 r31).
- **역할:** 검토자는 rcy-claude-pb(w5:pB)이고, 작성자 rcy-claude-p8(w5:p8)과 그 하위 에이전트가 아니다. 같은 모델 사이의 검토(D06 예외)이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다. 자기 결과를 최종 승인하지 않는다.
- **하위 에이전트:** 이번 검토에서 쓰지 않았다. Workflow 도구도 쓰지 않았다.

## 고정 입력

| 입력 | sha256 / commit |
|---|---|
| 작성자 보고 `build/gs-p01-x1-tick-fix/report.md` | `85a9a25d…`(REVIEW_READY) |
| 후보 `src/recoryn/ui/main.py` | `03105b52…`(LF) |
| 후보 `tests/ui/test_x1_tick_isolation_ui.py` | `1fe436cd…` |
| 후보 `docs/testing/gs-p01-x1-tick-cases.md` | `a033e791…`(`case-space.md`와 같은 bytes) |
| root 판정 `build/x1-live-tick/severity-decision.json` | `6047f5c2…`(X1-SEVERITY-R1, GD-26) |
| 재현 보고 / 재현 시험 | `fed6267e…` / `08fb1151…` |
| BASE | root 지정 `2b8275a46e92…`(parent ddbb909) |

**BASE 차이.** 작성자는 `6a69f8c`를 BASE로 썼다.
- 두 commit의 차이는 docs 2파일(`docs/reviews/gs-p01-obs1-fix-review.md`, `docs/testing/gs-p01-obs1-cases.md`)뿐이다.
- `ui/main.py`는 둘 다 `91d9ee8f…`다.
- 내 사본은 모두 2b8275a archive(blob 단위 `git ls-tree` 대조)에 후보 3파일을 얹어 만들었다. 그래서 후보가 2b8275a 위에서 깨끗이 적용되고 동작함도 함께 확인됐다.

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| X1R-PB-01 | S3 | OPEN | C-R4가 명시한 "삭제 대기" 구간의 AI tick 앞 순서를 작성자 시험이 고정하지 않는다. sentinel 6구간에 삭제 대기 영역이 없고 rig에 삭제 대기 항목도 없다. 그래서 변이 MR4(삭제 대기 블록을 AI tick 뒤로)가 작성자 16행을 모두 통과한다. 내 probe 7행은 이를 검출한다 |
| X1R-PB-02 | S3 | OPEN | 공개될 `docs/testing/gs-p01-x1-tick-cases.md`에 오래된 서술이 남아 있다(아래 §2) |

**배정 질문 (1)~(5) 답:**
- (1) 순서는 보장된다(§1.1).
- (2) 격리는 녹음 결함을 가리지 않는다. 다만 AI 쪽 실패가 조용해진다. 관찰 O-1·O-2로 적는다.
- (3) 재현 행이 수정 전 FAIL·수정 후 PASS로 뒤집혔고, excepthook 0과 sentinel 전 구간 실행을 확인했다.
- (4) 순서 되돌림, AI 격리 제거, chunks 격리 제거 변이는 KILLED다.
- (5) K6 진단이 맞다. 안쪽 oracle은 판별력을 유지한다(§1.5).

## 1. 확인

### 1.1 (1) 순서: 녹음 표시가 ai_bridge 실패와 무관하게 갱신되는가

**코드(후보 `_tick`, `main.py:1443-1497`).**
- 순서는 `_request_history`, 경과 → `observations`(장치 alert) → `_show_capture_status` → 트랙 건강 → 저장 오류 indicator·alert 또는 dropped alert → `chunks`(격리) → 수락 오디오 → 미터 → 삭제 대기 → `ai_bridge.tick()`(격리)이다.
- `ai_bridge.tick`은 맨 끝에 한 번만 불린다.

**덮어쓰기 없음(정적).** BASE `ai_bridge.py`의 `tick`·`_live_tick`·`_transcribe`가 쓰는 화면 요소는 AI 패널(`panel.job_status`, `panel.status`, `show_ai_status`, announcer)과 model panel뿐이다.
- 창의 `indicator`·`warning`·`captured`·`track_health`·`deletion_status`를 쓰는 곳은 0이다(grep).
- `MainWindow._alert`도 호출하지 않는다.
- 그래서 AI tick을 뒤로 옮겨도, 같은 tick에서 녹음 표시가 덮어써지지 않는다.

**실행(순서 spy).** probe가 `observations`, `_show_capture_status`, `library.chunks`, `_show_pending_deletions`, `ai_bridge.tick` 호출을 감쌌다. 감싼 함수는 label만 남기고 실제 코드를 부른다. 6개 사례의 모든 tick에서 사건열은 같은 형태였다(`run3/pb-cand-*/obs/flip-*.json`).
- **R-S:** `observations → capture_status → chunks → chunks!ValidationError → (pending) → ai_tick → ai_tick!ValidationError`. `_tick` 자체는 예외가 0이다.
- **R-S-off:** AI tick 안 예외가 0이고, chunks만 실패한다.
- **R-D:** R-S와 같다.
- **C-S·C-D:** 예외가 0이다.
- BASE에서는 사건열이 `ai_tick`으로 시작해 C-S·C-D 행도 FAIL이다(578행).

**표시(후보, 실패 뒤 첫 tick부터).**
- R-S·R-S-off·C-S: indicator `저장 오류 · 녹음 지속을 확인할 수 없습니다`, warning `확정된 원본은 보존됩니다. 정지 후 복구 정보를 확인하세요.`
- R-D·R-D-off·C-D: `장치 오류 · 일부 원본 보존 · 상태 확인 필요` / `장치 상태: DEVICE_INVALIDATED_FIXTURE`
- 잔여 행의 captured는 `수락된 오디오 (저장 확정과 별개): 확인 불가`다.

### 1.2 (2) 격리가 다른 결함을 가리는가

**안전 집합의 범위.**
- `_SAFE_READ_ERRORS = (KeyError, ValueError, OSError, sqlite3.Error)`는 r4 C-R6("KeyError, ValueError 계열, OSError, `sqlite3.Error`", 모듈 상수 하나)과 같다. `ValidationError`·`StateConflict`는 `ValueError` 하위형이다(`domain/__init__.py:25,29`).
- `RecordingError(RuntimeError)`와 U2의 `_LaneError(RuntimeError)`는 집합 밖이다. U2 r9 GW probe에서 공개 API는 `_LaneError`를 `ValidationError`로 바꿔 냈다. 그래서 `chunks` 경로로 집합 밖 예외가 나오는 제품 경로는 찾지 못했다.

**격리 범위.**
- chunks 격리는 읽기 한 줄만 감싸고, 합계 계산(`capture_health[...]` 접근)은 격리 밖이다. 좁다.
- AI tick 격리는 `ai_bridge.tick()` 전체를 감싼다. 이것은 GD-26이 "Exception 전체 격리" 대신 고른 안이다.
- 넓힌 변이(MR5, `except Exception`)는 작성자 XO 행과 내 XO 행이 모두 검출한다.

**녹음 결함을 가리지 않음.** 격리되는 두 지점은 녹음 표시가 이미 갱신된 뒤에 있다.
- chunks 실패는 '확인 불가'로 드러난다.
- 녹음 경로(`app/`, `storage/`)는 바뀌지 않았다(diff 3파일).
- 잔여를 지우면 다음 tick부터 합계가 숫자로 돌아온다(`test_pb_heal_after_residue_removed`). 격리는 tick마다 일어나며 상태가 남지 않는다.

**기록·표시.** 격리된 AI 실패는 아무 기록도, 표시도 남기지 않는다. 관찰 O-1·O-2에 적었다. 판정과 C-R4가 요구한 것이 아니고, 범위 밖(G11b)이라 발견으로 세지 않았다.

### 1.3 (3) X-1 행의 수정 전 FAIL·수정 후 PASS(독립 재현)

**① root 원 재현 시험(수정 안 함), 내 실행.**
- **BASE 2b8275a:** 8/8 PASS다. 결함이 재현된다.
- **후보:** 정확히 결함 단언에서 5행이 FAIL하고, 대조 3행은 PASS다.

| 행 | 후보 결과 | 실패 위치와 의미 |
|---|---|---|
| `test_x1_tick[R-S]`·`[R-S-off]`·`[R-D]` | FAIL | 509행. "tick마다 ValidationError"였던 것이 이제 `None`이다 |
| `test_x1_stop[R-S]` | FAIL | 589행. Stop 전 tick이 더는 REC를 보이지 않는다 |
| `test_x1_real_timer` | FAIL | 624행. excepthook이 0건이다(BASE는 4건 이상) |
| `C-S`·`C-D`·`stop[C-S]` | PASS | 대조 행 |

**② 뒤집은 독립 probe** `test_x1_review_pb.py` 12행.
- **구성:** 원 재현 시험의 `def dump` 앞(Rig, inject, fixture)을 byte 그대로 쓰고, 행 함수는 내가 새로 썼다. 작성자 시험은 쓰지 않았다.
- **기대:** 손 리터럴이다. '확인 불가' 문구만 작성자 리터럴을 판정 문구("unknown totals")와 대조해 받아들였다.

| 행 | 확인 내용 |
|---|---|
| `test_pb_flipped[R-S, R-S-off, R-D, R-D-off, C-S, C-D]` | 실패 뒤 **첫 tick부터** 3 tick 모두 예외 0, indicator·warning 정확 일치, 잔여면 '확인 불가'. sentinel **7구간**(작성자 6구간 + S9 삭제 대기 영역) 모두 실행, `timer.timeout.emit()` excepthook 0, 순서 spy |
| `test_pb_flipped_real_timer` | 실제 250 ms timer로 1.6 s 동안 excepthook 0, 저장 오류 표시, '확인 불가' |
| `test_pb_heal_after_residue_removed` | 잔여를 지운 뒤 합계 복귀, 예외 0 |
| `test_pb_ai_tick_failure_with_pending[RuntimeError, KeyError]` | AI tick이 집합 밖 예외(전파) 또는 집합 안 예외(격리)를 내도 7구간이 먼저 실행된다 |
| `test_pb_gp12c_k6[load-ok, load-fails]` | §1.5 |

결과:

| 사본 | 결과 |
|---|---|
| BASE LF | 11 FAIL / 1 PASS. PASS는 결함 없는 `k6[load-ok]`이고, FAIL은 모두 목표 단언이다(564·578·607·622·650·651·697행) |
| 후보 LF | 12/12 PASS |
| 후보 CRLF | 12/12 PASS |

**③ 작성자 16행 + 내 12행을 한 프로세스로 실행(후보 LF):** 28/28 PASS다. 작성자 실행과 독립적이다.

**정적 검사(후보 사본).** ruff check PASS, ruff format --check PASS(두 코드 파일). mypy `src/recoryn scripts packaging`(`MYPYPATH=src`)는 100 files 오류 0이다.

### 1.4 (4) 순서·격리 변이(내 변이, 후보 main.py 단일 지점 치환)

diff는 `mutants/MR*.diff`에 있다. 변이마다 작성자 16행과 내 12행을 함께 돌렸다(28 node, LF).

| 변이 | 내용 | 작성자 16 | pb 12 | 판정 |
|---|---|---|---|---|
| MR1 | 순서 되돌림(격리된 AI tick을 녹음 구간 앞으로) | 1 FAIL(XO 465) | 7 FAIL(순서 578, XO 651) | **KILLED** |
| MR2 | AI tick 격리 제거 | 7 FAIL(R-S·R-D 432, TICK-* 486, TIMER 534) | 6 FAIL | **KILLED** |
| MR3 | chunks 격리 제거 | 9 FAIL(잔여 4 432, CHUNKS-* 513, TIMER 534) | 6 FAIL | **KILLED** |
| MR4 | 삭제 대기 블록을 AI tick 뒤로 | **0 FAIL(생존)** | 7 FAIL(586 순서, 651 S9) | 작성자 시험 기준 **생존** → X1R-PB-01 |
| MR5 | AI tick 격리를 `except Exception`으로 넓힘 | 1 FAIL(XO 464) | 1 FAIL(648) | **KILLED** |

- MR1·MR2·MR3의 작성자 검출 집합은 작성자 `runs/mutation-summary.json`의 XT1·XT2·XT3과 정확히 같다. 작성자의 나머지 변이 XT4~XT10은 다시 돌리지 않았고 원문을 인용했다.
- MR1은 작성자 시험에서 XO 1행만 검출한다. 단일 행 의존이지만 KILLED다.

### 1.5 (5) G-P12c T행 oracle(eval K6)과의 관계

**K6 진단은 맞다.** 이 단위 뒤에는 `panel.load`가 실패해도 `_tick`의 나머지가 실행되고 slot 예외도 0이다.
- G-P12c 없이 X1만 적용된 상태에서 `load-fails` 행은 예외 0이고 녹음 구간이 모두 실행됐다.
- BASE에서는 `StateConflict`가 전파돼 구간이 모두 건너뛰어졌다(697행 FAIL).
- 그래서 "tick 뒤 `_tick` 나머지 실행"과 "slot 예외 수"는 X1 공개 뒤 판별력을 잃는다.
- `build/g-p12c/repro2/tick/test_gp12c_tick_probe.py`의 `recorder_observations_calls == 0`(392), `slot_errors` 1건(425·472) 같은 재현 단언은 X1 tree에서 뒤집힌다. 따라서 G-P12c 구현은 이 재현 단언을 oracle로 가져오면 안 된다.

**안쪽 oracle은 판별력을 유지한다.**

| 행 | `panel.load` | `show_ai_status` | `_live_tick` | 결과 |
|---|---|---|---|---|
| `load-fails` | 1 | 0 | 0 | BASE와 후보에서 같다 |
| `load-ok` | 1 | 1 | 1 | BASE와 후보에서 같다 |

- `ai_bridge.tick`은 `panel.load` 뒤에 `show_ai_status`와 `_live_tick`을 부른다. X1 격리는 `ai_bridge.tick` 바깥에 있으므로 안쪽 순서는 그대로다.
- G-P12c 구현 경우의 수(`build/g-p12c/impl/case-space.md:94-96,139`)는 이미 이 안쪽 oracle(load spy, show_ai_status spy, `_live_tick` spy, 패널 안내 토큰)을 판별 oracle로 두었고, `_tick` 나머지는 보조 관측으로만 둔다. K6 권고와 맞다.
- G-P12c는 BASE를 X1 공개 tree로 옮길 때 이 안쪽 oracle이 그대로 FAIL→PASS하는지 다시 확인하면 된다.

## 2. 발견

### X1R-PB-01 · S3 OPEN — 삭제 대기 구간 순서가 작성자 시험에 고정되지 않음

- **요구:** C-R4(`build/gs-p01-contract/r4/contract.md:260`)는 "실패 tick에서도 장치·저장 alert, indicator, 미터, **삭제 대기**가 갱신된다"를 수락 기준으로 둔다. 사례 문서 R1(`gs-p01-x1-tick-cases.md:22`)도 삭제 대기 구간을 `ai_bridge.tick()` 앞에 둔다.
- **빈틈:** 작성자 sentinel은 6구간(`ALL_SECTIONS`, 시험 379-386행, 사례 문서 51행)이다. 삭제 대기 영역(`deletion_status`)이 없고, rig에는 삭제 대기 항목도 없어 그 구간이 아예 실행되지 않는다.
- **증거:** 변이 MR4(`mutants/MR4.diff`)는 후보 순서를 깨는데도 작성자 16행이 모두 PASS다(`mut-MR4`).
  - 내 probe는 한 tick 동안만 `_pending_unconfirmed` 항목을 주입한다. `deletion_status`를 표지로 바꾸고, `_tick` 직후 processEvents 전에 읽는다.
  - 그 결과 7행이 MR4를 검출한다.
- 제품 코드는 맞다(후보 순서 확인, §1.1). 이것은 시험 빈틈이다.
- **제안:** sentinel tick에 S9 삭제 대기 영역을 더하고, 삭제 대기 이동 변이(XT11)를 경우의 수 §5에 더한다. 시험 파일만 바뀐다.
  - 또는 GS-P01b의 C-R4 전체 행으로 넘긴다면, root가 사유·담당·기한을 기록한다.

### X1R-PB-02 · S3 OPEN — 공개 사례 문서의 시점 서술

`docs/testing/gs-p01-x1-tick-cases.md`(공개 후보)에 작성 시점 서술이 남아 있다.
- 3행: "비작성자 검토 전이다."
- 9행: BASE `6a69f8c`. 공개 BASE는 2b8275a다. 차이는 docs뿐이라 행 번호는 유효하다.
- 120행: "관련 tests/ui 모듈 LF·CRLF: 하위 에이전트가 실행한다 … 결과는 report에 적는다." 미래형이고, 결과(CRLF 3326/3326, LF 3325/3326과 비결정 1건)가 문서에 없다.
- 121행: HEAVY 요청이다(결과 미기재).

**제안:** 공개 전에 상태·BASE·회귀 결과·HEAVY 처리 결과를 사실로 바꾼다.

## 3. 관찰(발견으로 세지 않음)

- **O-1(G11b):** 잔여 + 임시 전사 켬에서 `_live_tick`은 tick마다 실패하고 조용히 격리된다.
  - 그동안 AI 패널은 기준 문구 `AI 대기 · 녹음 조작과 독립적으로 실행합니다.`를 유지한다(`flip-R-S.json`의 ai_status_after).
  - 사용자는 임시 전사가 멈춘 이유를 AI 쪽에서 알 수 없다. 저장 오류 표시는 나온다.
  - G11b의 `_live_tick` 방어에 "임시 전사 중단" 표시를 포함하기를 권한다.
- **O-2:** AI tick 격리가 `KeyError`·`ValueError`를 넓게 잡는다. 그래서 `ai_bridge.tick` 안의 같은 종류 프로그래밍 오류도 흔적 없이 사라진다(UI 로깅 0, tests/ui conftest의 excepthook 단언 0).
  - GD-26이 고른 안의 대가다.
  - 진단 계수(예: 마지막 격리 예외 종류)를 둘지는 GS-P01b·G11b가 판단한다.
- **O-3:** chunks에서 집합 밖 예외가 나면 미터·삭제 대기·AI tick이 건너뛰어진다. indicator·alert는 그 전에 갱신된다.
  - C-R4의 XO 행은 R6(AI tick)에만 정의돼 있다.
  - 현재 `chunks`가 집합 밖 예외를 내는 제품 경로는 찾지 못했다(§1.2).
- **O-4:** 작성자 보고 §3의 비결정 실패(`test_cost_cap_ui.py::…[clock]`)는 다시 돌리지 않았다. root 관측 사항이다.
- **O-5:** `수락된 오디오 (저장 확정과 별개): 확인 불가`는 작성자가 정한 문구다. 판정의 "unknown totals"와 맞는다. 문구 확정은 root 사항이다.

## 4. 실행 기록

**실행 방식.** 사본마다 선택한 node를 1회 실행했고, 자동 retry는 0이다.
- 부모는 제품을 import하지 않고 물리 interpreter를 자식으로 띄웠다. 정확 선택, 선언 파일 raw 전후 불변, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 audit 차단을 썼다.
- TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-x1\`다.
- 메모리 gate는 RAM 8·커밋 3이다. 실행 전 측정값은 run1·run2·run3에서 RAM 11.7/10.9/9.1 GB, 커밋 7.7/7.1/5.1 GB였다.
- 동시 시험 프로세스는 최대 2개다(정적 검사 중에 실행기 1개).
- 도구 hash: `prepare.py` `3eb9ab06…`, `runner.py` `e7bf7804…`, `probes/pb_tail.py` `37759b68…`(run3), `summarize.py` `6293a7e3…`

| 실행 | 결과 | wall(s) |
|---|---|---:|
| repro-base-lf(원 재현 8) | 8 PASS | 41.0 |
| repro-cand-lf(원 재현 8) | 5 FAIL(결함 단언) / 3 PASS | 39.4 |
| pb-base-lf(12) | 11 FAIL / 1 PASS | 52.4 |
| pb-cand-lf / pb-cand-crlf(12) | 12 / 12 PASS | 51.2 / 51.2 |
| both-cand-lf(작성자 16 + pb 12) | 28/28 PASS | 88.3 |
| mut-MR1~MR5(28 each) | 표 §1.4 | 85~95 |

**무효 실행(보존, `history/`).** 내 probe 오류 2건이다.
- **run1:** K6 행이 봉인 chunk가 없어 Job이 생기지 않는 것을 기다리다 시간 초과했다(하네스 오류).
- **run2:** 무결함 행에서 warning 표지가 바뀌기를 기대했다(oracle 오류).
- 둘 다 고친 뒤 run3에서 모든 사본을 다시 실행했다. 원 재현 실행 2건(run1)은 유효하다.

**보존한 것.**
- 관측 JSON: `*/obs/`
- 실행별: `phases.jsonl`, `results.xml`, `audit.json`
- 요약: `run3-summary.json`
- 사본 tree와 TEMP는 지웠다.

## 5. 미실행·한계

- 작성자 회귀 27 모듈, HEAVY a11y(1254), 전체 suite, coverage, 정확 tree QA는 실행하지 않았다(root 소관).
- 작성자 변이 XT4~XT10은 다시 실행하지 않았다.
- 실 WASAPI, 창 모드·frozen 배포, 실장비, 음성·모델·네트워크는 0이다.
- probe의 순서 spy와 삭제 대기 주입은 창 내부 속성을 쓴다. 감싼 함수는 실제 코드를 그대로 부르지만, 공개 API만 쓴 관측은 아니다.
- 쓰기는 `build/gs-p01-x1-tick-fix/review-pb-r1/`과 C: TEMP뿐이다. Git(archive·ls-tree 읽기만 함), 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.

## 검토 R2 원문

**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. X1R-PB-01·02 CLOSED.**
- `main.py`는 r1과 bytes가 같다(`03105b52…`, `cmp` 동일).
- r2 시험 16행은 BASE 2b8275a와 현재 main e76cf56 위에서 LF·CRLF 모두 16/16이다.
- r1에서 작성자 시험을 통과하던 변이 MR4(삭제 대기 구간을 AI tick 뒤로)를 이제 15행이 잡는다.

X1-TICK-FIX r2 비작성자 재확인이다(root 배정 r46 (1)).
- **검토자:** rcy-claude-pb(w5:pB). 작성자 rcy-claude-p8이 아니다. D06 예외이고 자기 최종 승인은 0이다.
- **하위 에이전트·Workflow:** 0개다.

## 고정 입력

| 입력 | sha256 |
|---|---|
| 작성자 보고 `r2/report.md` | `be9c87c3…`(REVIEW_READY) |
| 응답 `r2/response.md` | (발견별 처리, 읽음) |
| 후보 `src/recoryn/ui/main.py` | `03105b52…`(r1 `candidate/`와 `cmp` 동일) |
| 후보 `tests/ui/test_x1_tick_isolation_ui.py` | `1871ed6f…` |
| 후보 사례 문서 = `r2/case-space.md` | `0273bf25…`(`cmp` 동일) |
| 내 r1 검토 | `review-pb-r1/report.md` `48d05b1d…` |

## 1. X1R-PB-01(S3) → CLOSED

**시험 diff(r1 → r2) 원문 확인.**
- 새 `marked_tick`이 기존 `rig.tick(sentinels=True)`를 감싼다. 그 tick 동안만 확인 전 삭제 대기 항목 1개(`_pending_unconfirmed=True`, count만 읽는 분기)를 넣고 `deletion_status`에 표지를 둔다.
- `_tick`을 감싼 wrapper의 `finally`에서 `deletion_status`를 읽는다. 즉 `_tick` 직후, rig의 processEvents 전이다.
- 바뀐 값이면 손 리터럴 `"삭제 이력 확인 불가 · 마지막으로 확인한 목록을 확인 전 상태로 보여줍니다. "`가 들어 있는지 단언한다.
- 순서 spy가 `_show_pending_deletions`와 `ai_bridge.tick`을 감싼다. 감싼 함수는 label만 남기고 실제 코드를 부르며, 끝나면 원 속성을 복원한다. `order[:2] == ["pending", "ai_tick"]`을 `ALL_SECTIONS`의 새 키 두 개로 단언한다.
- monkeypatch된 `ai_bridge.tick`(실패 주입 행)도 spy가 그 위를 감싸고 복원하므로 행의 주입이 유지된다.
- r1 제안(S9 표지, processEvents 전 읽기, 순서 고정, XT11 추가)과 맞는다.

**실행**(내 실행기. `git archive` blob 대조, 고정 LF overlay, 정확 16 node, `-I -B`, offscreen, `-W error::ResourceWarning`, 소켓 차단, 각 1회, retry 0).

| 실행 | tree | 결과 | wall(s) |
|---|---|---|---:|
| base-2b8275a-lf | 2b8275a + r2 시험만 | **16 FAIL** | 41.0 |
| cand-2b8275a-lf / crlf | 2b8275a + r2 3파일 | 16/16 / 16/16 | 39.8 / 40.6 |
| cand-e76cf56-lf / crlf | **e76cf56(현재 main)** + r2 3파일 | 16/16 / 16/16 | 40.0 / 39.9 |

BASE의 실패 위치: 잔여 4행은 tick 예외(503행), C-S·C-D는 sections 단언(514행), XO는 536행, TICK-*는 557행, CHUNKS-*는 584행, TIMER는 605행이다.
- C-S·C-D는 r1에서 BASE PASS였고 r2에서 FAIL로 바뀐 두 행이다. 원인은 BASE `_tick`이 AI tick을 삭제 대기보다 먼저 부르는 것이고, 순서 키 하나만 거짓이다. 작성자 서술과 같다.

**변이**(r1에서 쓴 내 정의를 그대로 r2 시험에 적용. 2b8275a + r2 후보, 16 node).

| 변이 | r1 시험(작성자 16) | r2 시험 | 실패 위치 |
|---|---|---|---|
| MR1 순서 되돌림 | 1 FAIL | **15 FAIL** | sections(514·536·560·587) |
| MR2 AI tick 격리 제거 | 7 | **7** | — |
| MR3 chunks 격리 제거 | 9 | **9** | — |
| **MR4 삭제 대기를 AI tick 뒤로** | **0(생존)** | **15 FAIL** | sections의 S9 순서(514 6, 536 1, 560 4, 587 4) |
| MR5 격리를 `except Exception`으로 | 1 | **1** | 535(XO `RuntimeError` 기대) |

- MR4 15행은 작성자 XT11 결과(15)와 같다. TIMER 행은 sentinel을 쓰지 않으므로 빠지는 것이 맞다.

## 2. X1R-PB-02(S3) → CLOSED

사례 문서 diff(r1 → r2):
- 3행 상태: r2와 내 r1 검토(`48d05b1d…`) 반영으로 바꿨다.
- 9행 BASE: 공개 BASE 2b8275a를 적었다. r1의 6a69f8c와는 docs만 다르므로 행 번호가 유효하다고 밝혔다(내 r1 확인과 같음).
- 회귀 줄: 실제 결과(CRLF 3326/3326, LF 3325/3326, 비결정 1건)를 적었다.
- HEAVY 줄: "root에 요청했고 결과 미수신"으로 바꿨다.
- 행 표: X1-C-S·C-D의 BASE 예상을 r2 FAIL로 바꾸고 이유를 적었다.
- §5에 XT11을 더했고, r2 실행 결과 절을 더했다.

미래형과 작성 시점 서술은 남지 않았다.

## 3. 관찰(발견으로 세지 않음)

- **XT10:** 미터 구간 순서는 여전히 XO 1행만 검출한다. 미터가 spy 대상이 아니기 때문이다. 작성자가 범위 밖으로 밝혔다. C-R4의 미터 순서는 XO 행이 고정한다.
- **HEAVY a11y(1254):** 결과는 아직 없다. root 소관이다.
- **e76cf56 결합:** e76cf56(main)은 2b8275a 대비 G1U r3·GS-P01a·CODEC을 더한 tree다. 그 위에서도 r2 16행이 LF·CRLF로 통과했다.

## 4. 기록

- **도구:** `prepare.py` `0ecf39d3…`, `runner.py` `04dd3ba9…`
- **보존:** 실행별 `phases.jsonl`·`results.xml`·`audit.json`·`spec.json`·`overlay.json`
- **정리:** 사본 tree와 TEMP(`recoryn-pb-x1r2`)는 지웠다.
- **메모리:** 시작 때 RAM 8.8 GB, 커밋 8.1 GB였다. 실행기 gate는 RAM 8·커밋 3이다. 동시 시험 프로세스는 1개다.
- **쓰기 범위:** 이 폴더와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
