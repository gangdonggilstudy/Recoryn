# CI-TIMING-07-SWEEP 경우의 수(시험의 기본 5초 `RecordingService.stop()` 38곳)

이 문서는 CI-TIMING-07-SWEEP 작성자 rcy-claude-p8의 경우의 수 기록 4개를 봉인 순서대로 바이트 그대로 잇는다(원문 모두 LF). 공개 생성기가 더한 것은 이 머리말과 각 원문 앞의 `## … 원문` 제목뿐이다. 검토자(root 하위 검토자)는 이 이은 문서가 아니라 아래 원본 파일을 보았다. 새 문서로 둔 까닭은 이 훑기가 시험 파일 11개에 걸치고, 그 파일들의 사례 기록이 한 문서에 모여 있지 않기 때문이다. CI-TIMING-06-FIX도 같은 이유로 `docs/testing/ci-timing-06-fix-cases.md`를 새로 두었다. 원문이 적은 '기준'은 작성 당시의 `dd16430`(CI-TIMING-06-FIX 첫 판, 공개하지 않음)이다. 이 commit은 같은 38곳을 사슬 맨 위 `24bde6d`(GS-P11b) 위에 놓는다(판정 r3). 원문의 시험 파일 줄 번호는 `dd16430` 판 기준이다. 이 commit의 파일에서는 `tests/integration/test_management_commit_isolation.py`의 1313·1738·1741·1836·1976행이 1346·1775·1778·1881·2021행, `tests/integration/test_desktop_independent.py`의 233·432·800행이 234·433·815행이고, 나머지 30곳은 줄이 같다. 원문의 `recording.py`·`desktop.py` 줄 번호도 `dd16430` 판 기준이다. 부모에서 `_join_workers`는 1365행, `pause`는 1504행이고, 원문의 `desktop.py:374` 정지 호출은 380행이다. 원문 안의 상대 경로(`scan/…`, `tools/…`, `runs/…`, `candidate/`, `candidate.diff`, `report.md`)는 원본이 있던 `build/ci-timing-07-sweep/`의 작업 기록을 가리키며, 그 기록은 저장소에 없다. 추록 A-3은 봉인 분류의 A1/A0 여섯 곳을 실행 기록으로 바로잡았다. 편집(38곳 모두 `timeout=60`)과 O 0 판정은 바뀌지 않았다. 같은 방법으로 기본 5초 `pause()`를 다루는 CI-TIMING-07B-SWEEP의 사례는 다음 commit의 `docs/testing/ci-timing-07b-sweep-cases.md`에 있다. 검토 원문과 판정 요약은 `docs/reviews/ci-timing-07-sweep-review.md`에 있다.

- 봉인(case-space.md): `build/ci-timing-07-sweep/case-space.md` SHA256 `83844e46eea4c91faafa38a1a14994127195e7bb8bf3aefd8d6cc9e723c4e24d`. 봉인 기록 `seal.txt`: 2026-12-25T06:08:01Z, 후보를 만들기 전.
- 추록 A-1(case-space-addendum-a1.md): `build/ci-timing-07-sweep/case-space-addendum-a1.md` SHA256 `c2e84731fd0df6bbc09c91f56ec1ac004c869ef0f3fff1e800bae466181c4cde`. 봉인 기록 `seal-a1.txt`: 2026-12-25T06:31:38Z, 실행(E6~E8) 전. 실행 도구 `tools/c07_probe.py`·`tools/c07_census.py`도 함께 봉인했다.
- 추록 A-2(case-space-addendum-a2.md): `build/ci-timing-07-sweep/case-space-addendum-a2.md` SHA256 `b6e5ca30c0cdb22b2d11abe6b3c4a03152b60adecaeee4538864f9f046c0fae5`. 봉인 기록 `seal-a2.txt`: 2026-12-25T06:48:15Z, A-1 실행 뒤·A-2 실행 전. `tools/c07_probe_exit.py`도 함께 봉인했다.
- 추록 A-3(case-space-addendum-a3.md): `build/ci-timing-07-sweep/case-space-addendum-a3.md` SHA256 `b296fe26f551160f405982d0a45c6e892951a84a4f3a24a75d4121f32fda5d84`. 봉인 기록 `seal-a3.txt`: 2026-12-25T06:50:02Z, A-2 실행 뒤·A-3 실행 전. `tools/c07_alive.py`도 함께 봉인했다.

## 봉인(case-space.md) 원문

# CI-TIMING-07-SWEEP 경우의 수(rcy-claude-p8, root r259) — 후보를 만들기 전에 봉인

- 목적: 기본 5초 `RecordingService.stop()` 호출 가운데 지연 검사 행(latency oracle)이 아닌 것에만 명시 `timeout=60`을 준다. 단언 불변(AST), 제품 bytes 0. 기준 dd16430(06-FIX, 공개 사슬 맨 위)
- 근거: 06-FIX 검토 S3-1(`build/ci-timing-06-fix/review-root-r1/report.md` da52a67c). GT-P02 선례(21a58bf)처럼 block 하나 녹음도 느린 runner에서 5초 join을 넘을 수 있다
- 제품 사실(dd16430): `stop(timeout=5.0)`의 timeout은 `_join_workers`의 writer·sealer join 기한 하나뿐이다(`recording.py:1268-1276`). 기한 안에 스레드가 끝나면 값이 결과를 바꾸지 않는다. 기한을 넘기면 `WRITER_ACK_PENDING`이다. 이미 join된 스레드(앞선 `join_writer()`·`pause()`)나 시작 안 한 세션(CREATED)·FINALIZED 세션에서는 기한이 쓰이지 않는다
- 표기: 관례 `timeout=60`(dd16430 integration·e2e에 31곳, `60.0`은 06-FIX 1곳)

## 1. 모집단(분모)

도구 `tools/scan_stops.py`(검토자 도구에서 출발, tests 전체·문자열 스크립트·receiver 바인딩으로 넓힘). dd16430 `tests/**/*.py`:

| 항목 | 수 |
|---|---|
| `.stop(...)` 호출 노드(모듈 코드) | 344 |
| 그중 timeout(위치 인자 또는 `timeout=`) 있음 | 101 |
| timeout 없음 = 함수 범위에 귀속된 행 | 243(모듈 수준 0) |
| 문자열 스크립트 안의 `.stop(...)` | 3(timeout 있음 2, 없음 1) |
| 훑기 행 합계(`scan/stops-dd16430.jsonl`) | 244 |

- 호출 없이 넘겨지는 `.stop` 참조 3곳: `test_append_fencing.py:418`·`test_packet_split.py:203`(DesktopRecorder.stop), `test_seal_backpressure.py:666`(인자를 그대로 넘기는 `RecordingService.stop` 감싸개). `getattr(x, "stop")` 0
- 분할 P1 디렉터리: 범위 = `tests/integration`·`tests/e2e`. 그 밖(unit RecordingService 13, ui 2 등)은 모집단 보고만(`scan/population-dd16430.txt`)
- 분할 P2 receiver:

| receiver | 판정 |
|---|---|
| RecordingService(함수 안 바인딩, `Rig.recorder`, `profile_case`의 recorder) | 범위 |
| 자식 프로세스 문자열 스크립트의 RecordingService | 범위 |
| `Rec.stop` 감싸개(`test_health_deferral_resolution.py:334`, `timeout=30` 위임) 35행 | 범위 밖(기본값 아님) |
| DesktopRecorder(제품 `desktop.py:374`가 기본 5초로 부르고 `WRITER_ACK_PENDING`을 진전 없이 65초·전체 120초까지 재시도) | 범위 밖(시험에서 못 바꿈, 잔여 D로 보고) |
| source·runner·Qt timer·기타 | 범위 밖(다른 stop) |

## 2. 분류 규칙

- **O(지연 검사):** 그 호출의 5초 기한 아래 결과나 소요 시간이 행이 검사하는 것이다. `WRITER_ACK_PENDING`을 기대하거나, 시간 상한을 재거나, 5초로 정체를 끝내는 데 기댄다 → 바꾸지 않음
- **A1:** 호출 시점에 worker가 살아 있고, 행이 join 완료를 기대한다(FINALIZED, STORAGE_FAILED, 계수, INTERRUPTED, 자식이 pause 지점에 닿음) → `timeout=60`
- **A0:** 호출 시점에 worker가 이미 join됐거나 시작하지 않았다 → `timeout=60`(지금은 효과 없음, 규칙을 한 가지로 두고 뒤 수정에도 견디게)
- **플래그 C:** 정리 호출(finally·suppress)

## 3. 봉인 분류(`scan/classification.json`, `tools/classify.py`)

- 범위 안 38호출, 11파일(e2e 2, integration 9). A1 31, A0 7, **O 0**, 정리 C 3
- O 0의 근거: 같은 모듈들의 지연 검사는 이미 명시 timeout을 쓴다
  - `tests/e2e/test_recording_control.py`의 `pause(timeout=0)`
  - `tests/integration/test_app_service.py`의 `pause(timeout=0.01)`
  - isolation `acknowledgement_case`의 `stop(timeout=0.05)`
  - 06-FIX의 `lane_map_audit` `stop(timeout=60.0)`
- 시계를 읽는 함수 3개(isolation `isolation_cut`·`acknowledgement_case`·`health_case`)는 사건 기록·try 경과 기록용이다. stop의 소요 시간을 단언하지 않는다(맥락 확인)
- 각 행의 근거는 classification.json `reason`

## 4. 기대 결과(봉인)

| ID | oracle(독립) | 기대 |
|---|---|---|
| E1 | 후보 diff | 정확히 38곳에 `timeout=60`, 11파일, 그 밖의 변경 0 |
| E2 | AST oracle `tools/ast_oracle.py`: 후보에서 봉인 38곳의 `timeout=60`만 걷어낸 모듈 AST(위치 정보 제외)와 기준 AST가 같다. 문자열 스크립트는 안의 코드를 parse해 같은 방식으로 비교. 걷어낼 곳은 봉인 목록에서 읽고 편집 도구와 공유하지 않는다 | 11/11 같음, assert 수·순서 같음, 봉인 밖의 `timeout=60` 추가 0 |
| E3 | oracle 변이(oracle이 결함을 잡는지) | M1 assert 비교값 변경, M2 `timeout=61`, M3 범위 밖 호출(`Rec`의 `r.stop()`)에 추가, M4 봉인 한 곳 누락, M5 문자열 스크립트를 다른 값으로, M6 단언 아닌 문장 변경 → 6/6 거부 |
| E4 | 제품 bytes | diff 경로가 `tests/integration`·`tests/e2e`뿐, `src/` 0 |
| E5 | lint | `ruff check`·`ruff format --check` 후보 11파일 통과(CI와 같은 명령) |
| E6 | 실행 회귀 | 11모듈 LF·CRLF 통과, 수집 수 = 기준 수집 수 |
| E7 | census(LF, `RecordingService.stop` 감싸 호출 위치·실효 timeout 기록) | 11모듈에서 시험 파일이 직접 부른 호출의 timeout은 모두 60이다(5.0은 0). 관측된 위치는 봉인 목록 안에 있다. 관측 안 된 위치와 자식 스크립트(930)는 따로 적는다. 제품(desktop.py)을 거친 5.0은 D로 센다 |
| E8 | 느린 writer probe(stop 진행 중 `ChunkWriter.seal` 직전 7초 지연) | 대표 A1 행에서 기준은 `WRITER_ACK_PENDING`으로 실패하고 후보는 통과한다. 기준이 실패하지 않는 행은 "probe 비판별"로 적는다 |
| E9 | 겹침 | R1 seq-top r2 isolation(19892110) 위에 fuzz 없이 적용(위치 이동만), DESKTOP(desktop.py·test_desktop_stop_retry.py·g15 문서)과 겹침 0 |

- E6~E8은 실행이다. 규칙은 L34(commit < 2 GB면 새 HEAVY 보류)이고, 11모듈 LF·CRLF는 모듈별 프로세스로 돌린다
- probe 행은 실행 전에 E8 추록으로 봉인한다

## 5. 범위 밖(보고만)

- **pause() 기본 5초:** 같은 join 기한을 쓴다(`recording.py:1404`). 이번 배정은 stop만 다룬다
- **unit·ui의 RecordingService 기본 stop:** unit 13, ui 2
- **진행 중 후보의 기본 stop:**
  - DESKTOP `test_desktop_stop_retry.py`: DesktopRecorder 경로
  - R1 r2: isolation 5(같은 호출이 +11행), `test_library_db_lanes.py`(unit) 2
- **CI에서 실제로 무엇이 느렸는지:** 모른다(06-FIX 검토와 같음)

## 추록 A-1(case-space-addendum-a1.md) 원문

# CI-TIMING-07-SWEEP 경우의 수 추록 A-1(실행 단계, 실행 전에 봉인)

- 본 봉인: `case-space.md` `83844e46`(`seal.txt` 2026-12-25T06:08:01Z)
- 이 추록은 E6~E8을 실행하기 전에 쓴다. 정적 단계 결과(`report.md` `00886212`)는 바꾸지 않는다.
- 기준은 그대로 dd16430이다. R3 r5가 들어오면 다시 정한다.

## 트리

| 이름 | 만드는 법 |
|---|---|
| base | `git -c core.autocrlf=false archive dd16430` |
| cand | base에 `candidate/` 11파일을 얹는다 |
| crlf | `git -c core.autocrlf=true archive dd16430`에 후보 11파일의 CRLF판을 얹는다 |

import 출처가 트리 안의 `src`인지 실행마다 기록한다.

## E6 회귀와 E7 census

| 단계 | 할 일 | 기대 |
|---|---|---|
| E6-collect | 11모듈의 수집 수를 base와 cand에서 `--collect-only -q`로 센다 | 같다 |
| E6-LF+E7 | cand 11모듈을 모듈별 프로세스로 돌린다. `-p c07_census`(`tools/c07_census.py`)를 켠다. 이 감싸기는 같은 인자로 실제 메서드를 부른다. 11모듈 안에 `RecordingService.stop`을 패치하는 시험은 없다(확인함) | 모두 통과 |
| E6-CRLF | crlf 11모듈을 감싸기 없이 모듈별로 돌린다 | 모두 통과 |
| E7 판정 | census에서 직접 호출자가 시험 파일이고 줄이 봉인 38곳(자식 스크립트 930 제외 37곳) 안인 행을 본다 | timeout이 모두 60이다 |
| | 시험 파일이 직접 부르면서 timeout 5.0인 행 | 0 |
| | 직접 호출자가 `desktop.py`인 행 | D로 센다(timeout 5.0 예상) |
| | 봉인 37곳 가운데 관측되지 않은 곳 | 따로 적는다 |

## E8 probe

- **도구:** `tools/c07_probe.py`. stop 진행 중 `ChunkWriter.seal`이 실제 seal 전에 7초 기다린다.
- **방식:** 행마다 base와 cand를 한 번씩, LF로 돌린다.
- **기대(봉인):**
  - P1~P6: base는 실패하고 오류가 `WRITER_ACK_PENDING`이다. cand는 통과한다.
  - base가 실패하지 않은 P 행은 "probe 비판별"로 적는다. 결함으로 세지 않는다.
  - C1(A0 대조): base와 cand 모두 통과한다. probe가 seal 없는 종료를 깨지 않는다는 대조다.

| ID | node | 분류 |
|---|---|---|
| P1 | `tests/e2e/test_ai_workflow.py::test_streaming_accumulates_only_fresh_chunks_and_protects_edits_and_config` | A1(288, CI `WRITER_ACK_PENDING` 기록 행) |
| P2 | `tests/e2e/test_recording_control.py::test_export_splits_a_source_gap_inside_one_chunk` | A1(213) |
| P3 | `tests/integration/test_app_service.py::test_job_failure_and_cancel_do_not_end_recording` | A1(209) |
| P4 | `tests/integration/test_gsp09b_export.py::test_GS09B_Q_01_stt_publication` | A1(123, `_transcribed` → `_record`) |
| P5 | `tests/integration/test_unfinished_recovery.py::test_h4_live_recording_refuses_recovery_and_finalize[G04-H4-live-writer-open]` | A1(1503) |
| P6 | `tests/integration/test_live_scope_follow.py::test_f01_the_final_transcription_after_stop_is_unchanged` | A1(515) |
| C1 | `tests/e2e/test_recording_control.py::test_empty_session_and_idempotent_stop_keep_finalized_state` | A0(178·179) |

## 자원

- r262·r264 규칙(L34)을 따른다: commit < 2 GB면 보류하고, 3 GB 이상에서 다시 시작한다.
- RAM 6 GB 미만이어도 보류한다.
- pytest는 한 번에 하나만 돌리고, 함께 돈 Recoryn pytest 수를 적는다.

## 추록 A-2(case-space-addendum-a2.md) 원문

# CI-TIMING-07-SWEEP 경우의 수 추록 A-2(A-1 실행 뒤 관측, 실행 전에 봉인)

## 계기(관측)

- A-1의 E8 seal probe에서 P2~P5는 판별됐다: 기준 실패, 후보 통과.
- P1·P6은 stop 동안 seal이 없었다(`delayed_seals=0`). 그래서 "probe 비판별"이다.
- P1은 CI의 `WRITER_ACK_PENDING` 기록 행이다. 그래서 다른 지연 모형을 하나 더 둔다. 정적 단계와 A-1의 결과는 바꾸지 않는다.

## 모형과 행

- **도구:** `tools/c07_probe_exit.py`. stop 진행 중에는 writer thread의 대상(`RecordingService._consume`)이 반환한 뒤 7초 기다렸다가 thread가 끝난다.
  - 느린 runner에서 writer의 마지막 일이 stop의 join보다 오래 걸리는 모형이다.
  - 제품 코드는 바꾸지 않는다. 이 감싸기는 실행 중에만 class에 건다.
- **방식:** 행마다 base와 cand를 한 번씩, LF로 돌린다.

| ID | node | 기대(봉인) |
|---|---|---|
| X1 | A-1의 P1 | base는 `WRITER_ACK_PENDING`으로 실패, cand는 통과 |
| X6 | A-1의 P6 | 위와 같음 |
| X3 | A-1의 P3(교차 확인) | 위와 같음 |
| XC | A-1의 C1(A0 대조, writer thread 없음) | base·cand 모두 통과 |

- 기대와 다른 행은 그대로 적는다.
- 자원 규칙은 A-1과 같다.

## 추록 A-3(case-space-addendum-a3.md) 원문

# CI-TIMING-07-SWEEP 경우의 수 추록 A-3(A-2 뒤 관측, 실행 전에 봉인)

## 계기(관측, 봉인 분류의 오류)

A-2에서 X1(e2e `test_ai_workflow.py:288`)과 X6(`test_live_scope_follow.py:515`)은 stop 동안 writer 종료 지연이 0회였다. 그래서 시험 본문을 다시 읽었다.

- **288:** `emit_epoch()`(`test_ai_workflow.py` 도우미)가 매번 `recorder.pause()`를 부른다. stop 시점에 worker는 이미 join됐다. 봉인 §3의 A1은 틀렸고 A0이 맞다.
  - 근거로 적은 "CI `WRITER_ACK_PENDING` 기록 행"도 틀렸다.
  - CI에 기록된 e2e 실패(`build/ci-evidence/run-45076718852-core313-attempt1.log`, 2026-11-22)는 `recording()` 도우미 44행의 stop이다(`test_cancel_revokes_publication_even_when_model_ignores_cancel`).
  - 그 줄은 GT-P02 선례로 이미 `stop(timeout=60)`이다.
- **live_scope:** `Rig.chunk()`도 끝에 `self.recorder.pause()`(seal)를 부른다. 같은 이유로 그 stop들은 A0일 수 있다.
- **영향:**
  - 편집은 바뀌지 않는다. A0·A1 모두 `timeout=60`이고 O는 없다.
  - 손 분류의 A1/A0 구분과 근거 문장은 고쳐야 한다.
  - 기본 `pause()`(timeout 없음)는 integration·e2e에 16호출(12파일)이 있다. 같은 join 기한을 쓰므로 같은 위험이지만 배정 범위(stop) 밖이다.

## 실행 증거로 다시 분류

- **도구:** `tools/c07_alive.py`. 모든 `RecordingService.stop()` 호출에서, 들어갈 때 제품의 `worker_alive`(writer나 sealer thread가 살아 있음)를 기록한다. 같은 인자로 실제 메서드를 부르므로 동작은 같다.
- **실행:** cand 11모듈 LF, 모듈별 프로세스(A-1의 E6-LF와 같은 트리)
- **재분류 규칙(봉인):**

| 경우 | 분류 |
|---|---|
| 봉인 37곳(자식 스크립트 제외) 중 한 번이라도 `alive=true` | A1 |
| 관측된 실행이 모두 `alive=false` | A0 |
| 관측되지 않은 곳 | 손 분류를 그대로 두고 "미관측"으로 적는다 |
| 자식 스크립트 930 | 손 분류(A1)를 그대로 둔다. 자식이 submit 직후 stop을 부르므로 worker가 살아 있다고 읽었다 |

- **재분류의 쓰임:** 보고의 분류표와 근거만 고친다. O 판정(0)과 편집 규칙(A0·A1 모두 60)은 그대로라 후보는 바뀌지 않는다.
- **자원 규칙:** A-1과 같다.
