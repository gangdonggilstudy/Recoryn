# CI-TIMING-07B-SWEEP 경우의 수(시험의 기본 5초 `RecordingService.pause()` 16곳)

이 문서는 CI-TIMING-07B-SWEEP 작성자 rcy-claude-p8의 경우의 수 기록 2개를 봉인 순서대로 바이트 그대로 잇는다(원문 모두 LF). 공개 생성기가 더한 것은 이 머리말과 각 원문 앞의 `## … 원문` 제목뿐이다. 검토자(root 하위 검토자)는 이 이은 문서가 아니라 아래 원본 파일을 보았다. 앞 commit의 CI-TIMING-07-SWEEP 사례(`docs/testing/ci-timing-07-sweep-cases.md`)와 같은 방법이고, 같은 이유로 새 문서로 둔다. 원문이 적은 '기준'은 작성 당시의 `dd16430`(CI-TIMING-06-FIX 첫 판, 공개하지 않음)에 CI-TIMING-07-SWEEP 후보를 얹은 tree다. 이 commit은 같은 16곳을 CI-TIMING-07-SWEEP 공개 commit 위에 놓는다(판정 r3). 원문의 시험 파일 줄 번호는 그 기준 판이다. 이 commit의 파일에서는 `tests/integration/test_desktop_independent.py`의 414·760행이 415·775행이고, 나머지 14곳은 줄이 같다. 원문의 `recording.py`·`desktop.py` 줄 번호도 그 기준 판이다. 부모에서 `pause`는 1504행이고, 원문의 `desktop.py:335`(`DesktopRecorder.pause`)는 340행, 그 안의 기본 호출 `:340`은 345행, `_open_sources`의 `:294`는 299행이다. 원문 안의 상대 경로(`scan/…`, `tools/…`, `runs/…`, `candidate.diff`, `candidate-d1.diff`, `report.md`)는 원본이 있던 `build/ci-timing-07b-sweep/`의 작업 기록을 가리키며, 그 기록은 저장소에 없다. 추록 A-1은 root가 정한 주 분모 D1(모듈 코드 12호출·10파일)과 별도 분할 D2(`test_health_crash.py` 자식 스크립트 4호출)를 나눴다. 07B 판정 r1이 D2를 넣은 11파일 판(`candidate.diff`)을 골랐다. 검토 원문과 판정 요약은 `docs/reviews/ci-timing-07b-sweep-review.md`에 있다.

- 봉인(case-space.md): `build/ci-timing-07b-sweep/case-space.md` SHA256 `0ac4b4d21f96b4f76a3dec68380a43cadf5d3c716cf8ee1baf1a7e047af11390`. 봉인 기록 `seal.txt`: 2026-12-25T07:17:28Z, 후보를 만들기 전. 실행 도구 `tools/c07b_census.py`·`tools/c07b_probe_exit.py`는 `seal-tools.txt`(2026-12-25T07:18:56Z, 실행 전)에 봉인했다.
- 추록 A-1(case-space-addendum-a1.md): `build/ci-timing-07b-sweep/case-space-addendum-a1.md` SHA256 `3e4094af2c235a9144471e20d3a5480599bccdafb4b8087489a5250ae362d885`. 봉인 기록 `seal-a1.txt`: 2026-12-25T07:30:56Z. 봉인 기록이 적듯 E6~E8 배치가 도는 중에 root r268을 받고 썼고, 실행 대상 모듈은 바뀌지 않았다.

## 봉인(case-space.md) 원문

# CI-TIMING-07B-SWEEP 경우의 수(rcy-claude-p8, root r267) — 후보를 만들기 전에 봉인

- **목적:** 기본 5초 `RecordingService.pause()` 호출 가운데 지연 검사 행(O)이 아닌 것에만 명시 `timeout=60`을 준다. 단언과 제품 bytes는 바꾸지 않는다(AST로 확인).
- **방법:** CI-TIMING-07-SWEEP과 같다. 07의 교훈대로 손 분류를 실행 기록(진입 시 `worker_alive`)으로 검증한다.
- **기준:** dd16430 위에 CI-TIMING-07-SWEEP 후보(`build/ci-timing-07-sweep/candidate.diff` `e21c4378`)를 얹은 상태다. 공개 순서상 07b는 07 위에 놓인다(`build/ci-timing-07-sweep/decisions-r1.json`). 두 훑기는 사슬 끝에서 한 번 재정렬한다.
- **근거:** 07 보고 §5-1(`build/ci-timing-07-sweep/report.md` `61954979`), root r267
- **제품 사실(dd16430):**
  - `pause(timeout=5.0, *, reason="PAUSE")`(`recording.py:1404`)는 RECORDING일 때 `_drain(timeout)`으로 writer·sealer join 기한 하나를 쓴다. stop과 같은 `_join_workers`다.
  - RECORDING이 아니면 drain 전에 거부한다(`PAUSE_REQUIRES_RECORDING`).
  - `DesktopRecorder.pause(*, reason)`(`desktop.py:335`)는 timeout 인자가 없다. 제품 안에서 `recording.pause(reason=reason)`를 기본값으로 부른다.

## 1. 모집단(`tools/scan_calls.py`, 07의 `scan_stops.py`에서 메서드만 `pause`로 바꾸고 07 후보를 읽게 함)

| 항목 | 수 |
|---|---|
| tests 전체 `.pause(...)` 호출 노드(모듈 코드) | 60 |
| 그중 timeout 있음 | 30 |
| timeout 없음 | 30(모두 함수 범위, 모듈 수준 0) |
| 문자열 스크립트 안 `.pause(...)` | 4(모두 timeout 없음, `test_health_crash.py` 자식 스크립트) |
| integration·e2e의 timeout 없음 | 모듈 16(12파일, root 집계와 같음) + 문자열 4 |

- **범위 밖 receiver:**
  - `DesktopRecorder.pause` 4곳(`test_append_fencing.py:413`, `test_blocked_reason_flow.py:85`, `test_desktop_independent.py:601`, `test_track_health.py:1620`)
  - 호출 없이 넘겨지는 `desktop.pause` 참조 2곳(`test_append_fencing.py:417`, `test_packet_split.py:197`). 둘 다 DesktopRecorder다.
- **범위 밖 디렉터리:** unit `RecordingService` 1, ui 2(보고만)

## 2. 분류 규칙(07과 같음)

| 분류 | 뜻 | 편집 |
|---|---|---|
| O | 그 호출의 5초 기한 아래 결과나 소요 시간을 행이 검사한다 | 바꾸지 않음 |
| A1 | 호출 시점에 worker가 살아 있고, 행이 join 완료를 기대한다 | `timeout=60` |
| A0 | 기한이 쓰이지 않는다(drain 전에 거부, 또는 시험이 `_join_workers`를 바꿔 끼움) | `timeout=60`(규칙을 한 가지로 둔다) |

## 3. 봉인 분류(`scan/classification.json`, `tools/classify.py`)

- 범위 안 16호출, 11파일. A1 13, A0 3, **O 0**
- 문자열 스크립트 4곳은 `test_health_crash.py:128·131·138·140`이다.

| 파일 | 줄 | 분류 |
|---|---|---|
| `tests/e2e/test_ai_workflow.py` | 237(`emit_epoch`) | A1 |
| `tests/e2e/test_recording_control.py` | 140 / 177 | A1 / A0 |
| `tests/integration/test_ai_independent.py` | 578(`seal`) | A1 |
| `tests/integration/test_app_service.py` | 50 | A1 |
| `tests/integration/test_desktop_independent.py` | 414, 760 | A1 |
| `tests/integration/test_gsp09b_export.py` | 420 | A1 |
| `tests/integration/test_gsp09b_inheritance.py` | 153(`record_two`) | A1 |
| `tests/integration/test_health_crash.py`(자식) | 128 / 131, 138, 140 | A0 / A1 |
| `tests/integration/test_live_scope_follow.py` | 109(`Rig.chunk`) | A1 |
| `tests/integration/test_track_health.py` | 1022 | A0 |
| `tests/integration/test_unfinished_recovery.py` | 1562 | A1 |

- **O 0의 근거:**
  - 같은 모듈들의 pause 지연 검사는 명시 timeout을 쓴다. e2e `pause(timeout=0)`, app_service `pause(timeout=0.01)`, isolation `pause(timeout=5)`(07 범위 밖 파일) 등이다.
  - `test_track_health.py:1022`는 `_join_workers`를 WRITER_ACK_PENDING을 던지는 lambda로 바꾼 행이다. 기한 값은 쓰이지 않는다.

## 4. 기대 결과(봉인)

| ID | oracle | 기대 |
|---|---|---|
| E1/E2/E4 | AST oracle: 후보에서 봉인 16곳의 `timeout=60`만 걷어낸 모듈 AST가 기준(dd16430 + 07)과 같다. 문자열 스크립트는 한 줄 텍스트 되돌림. 경로는 tests뿐 | 11/11 같음, assert 수·순서 같음 |
| E3 | oracle 변이 M1~M6(07과 같은 종류) | 6/6 거부 |
| E5 | `ruff check`·`ruff format --check` | 통과 |
| E6 | 11모듈의 수집 수 기준 = 후보, 후보 LF·CRLF | 모두 통과 |
| E7 | census(LF, `RecordingService.pause`를 감싸 직접 호출자·실효 timeout·진입 시 `worker_alive` 기록) | 시험이 직접 부른 봉인 자리의 호출은 모두 60이고, 시험 직접 호출 중 기본 5.0은 0이다. 제품 경유(desktop.py)는 D로 센다. 관측 안 된 곳은 적는다 |
| E7-a | 같은 기록의 `worker_alive`로 다시 분류(A1 = 한 번이라도 alive, A0 = 모두 not alive). 시험이 `_join_workers`를 바꾼 행은 alive여도 A0이다 | 손 분류와 다르면 그대로 보고한다(편집 규칙은 같음) |
| E8 | 느린 writer 종료 probe(pause 진행 중 writer thread의 `_consume`이 반환 뒤 7초 대기). 행은 아래 표 | 기준은 `WRITER_ACK_PENDING`으로 실패, 후보는 통과. 대조 행은 둘 다 통과. 기준이 실패하지 않으면 "비판별"로 적는다 |
| E9 | 겹침: 07 후보 위에만 만든다 | R1·R3·DESKTOP과의 겹침을 hunk 위치로 적는다 |

E8 행:

| ID | node | 분류 |
|---|---|---|
| B1 | `tests/integration/test_app_service.py::test_pause_resume_preserves_separate_track_epochs_and_private_payloads`(50) | A1 |
| B2 | `tests/integration/test_gsp09b_export.py::test_GS09B_Q_04_streaming_revision`(420) | A1 |
| B3 | `tests/integration/test_unfinished_recovery.py::test_another_owner_cannot_hide_a_real_recording_service[G04-FIX-OWNER-1]`(1562) | A1 |
| B4 | `tests/e2e/test_ai_workflow.py::test_streaming_accumulates_only_fresh_chunks_and_protects_edits_and_config`(237) | A1 |
| BC | `tests/e2e/test_recording_control.py::test_empty_session_and_idempotent_stop_keep_finalized_state`(177) | A0 대조 |

- B1의 정확한 node 이름은 실행 전에 수집으로 확인한다. 이름이 다르면 같은 함수의 실제 이름을 쓰고 그 사실을 적는다.
- **자원:** L34(commit < 2 GB면 보류, 3 GB 이상에서 재개)와 RAM 6 GB. pytest는 하나씩 돌린다.
- `test_health_crash.py`는 자식 프로세스를 많이 띄운다. 그래서 E6에서 한 모듈이 2분을 넘을 수 있다. 실행 시간을 적는다.

## 추록 A-1(case-space-addendum-a1.md) 원문

# CI-TIMING-07B-SWEEP 경우의 수 추록 A-1(root r268 분모, 판정 07 decisions-r2 S3-4)

- 본 봉인: `case-space.md` `0ac4b4d2`(`seal.txt` 2026-12-25T07:17:28Z). 범위 안은 16호출·11파일이었다.
- 이 추록은 E6~E8 배치가 도는 중에 r268을 받고 쓴다. 실행 대상 모듈은 바뀌지 않는다(같은 11모듈).

## 주 분모 D1(root 지정)

- **D1:** `RecordingService.pause()` 모듈 코드 호출 **12호출·10파일**이다. 판정 07 decisions-r2 S3-4다.
- **훑기와 대조:**
  - 봉인 §3의 모듈 코드 행이 정확히 이 12호출·10파일이다.
  - 10파일: e2e `test_ai_workflow.py`·`test_recording_control.py`, integration `test_ai_independent.py`·`test_app_service.py`·`test_desktop_independent.py`·`test_gsp09b_export.py`·`test_gsp09b_inheritance.py`·`test_live_scope_follow.py`·`test_track_health.py`·`test_unfinished_recovery.py`
- **제외:** `DesktopRecorder.pause()` 4곳은 timeout 인자가 없어 뺀다. 본 봉인과 같다.
- **recording_control 177:** CREATED 상태에서 `PAUSE_REQUIRES_RECORDING`을 기대하는 행이다. 본 봉인의 A0과 같다.

## 별도 분할 D2(자식 프로세스 문자열 스크립트, root 결정 대기)

- **D2:** `test_health_crash.py`의 자식 스크립트 문자열 안 `svc.pause()` 4호출(128·131·138·140)이다.
  - root 분모에는 없다. 07 검토와 S3-4가 07 보고의 모듈 코드 집계에서 출발했기 때문이다.
  - 같은 방법(문자열 상수 훑기)으로 07은 자식 스크립트 930을 범위에 넣었다(07의 38곳, 판정 r2가 받음).
- **분류(본 봉인 그대로):** 128은 A0(시험이 `_join_workers`를 park로 바꿈), 131·138·140은 A1이다.
- **처리:** D2는 `test_health_crash.py` 한 파일에만 있다. 그래서 후보를 둘로 낸다.
  - `candidate.diff`: D1+D2, 11파일
  - `candidate-d1.diff`: D1만, 10파일. `test_health_crash.py`를 뺀다.
  - root가 고른다.

## 기대 결과에 미치는 영향

- E1~E5는 D1·D2 각각의 소계를 함께 적는다.
- E6(11모듈 회귀)은 그대로다. `test_health_crash.py`를 D2를 넣은 판으로 돌린다. D1만 고르면 그 모듈은 기준과 bytes가 같다.
- E7 census는 D1만 관측할 수 있다. D2는 자식 프로세스라 관측할 수 없다.
- 지연 검사 행(O)은 D1·D2 모두 0이다.
