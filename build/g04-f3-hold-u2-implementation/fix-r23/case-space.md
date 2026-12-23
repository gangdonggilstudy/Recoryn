# FIX-R23 경우의 수 r3(봉인본) — U2P-R-23 F1·F2 회귀 행과 G17 하네스

- **상태:** 봉인본. 코드 0인 상태에서 썼다. decision-r23 `774266e1…`, decision-r24 `803a0e56…`(구현 승인, §6-1 (a), 진단 형식, 문서 이관, 배치)을 따른다.
  - r1(F1 초안 26행)과 r2(DRAFT)를 대체한다.
- **기준:** U2 R22 후보(`fix-r22/candidate` 21 코드 + fix-r15 spec 문서 4). 새 행은 R22에서 FAIL, R23 후보에서 PASS가 목표다.
- **감사:** `lock-order-audit.md`에서 반례 0을 확인했다(구현 전).

## 1. 제품 명세(F1·F2·진단)

- **F1(`library.py` `_sql_call`):** `except _sql._LaneError`에서 known failure이고, 닫힘이 아니고, thread bound가 register이고, 예외가 `_PermitExpired`이면 그대로 다시 올린다. 판정 순서는 닫힘 → register permit → schema → HISTORY_UNAVAILABLE이다.
- **F2(`_acquire_sql_root`):** register bound이고 현재 section의 `_SQLAccess.commit_returned`가 참이면 등록 기한을 보지 않는다. 대신 `_acquire_publication_root`로 간다.
  - `self._mutex.acquire(timeout=_PUBLICATION_ROOT_SLICE)`(0.5 s)를 되풀이하고, 경과는 `_publication_clock`(`time.monotonic`, 등록 시계와 별개)으로 잰다.
  - `_PUBLICATION_ROOT_LIMIT`(60.0 s)를 넘으면 stalled다.
- **stalled:**
  - state.failed = 참, frame token = 거짓(root를 놓지 않은 frame이 release하지 않게 함)
  - `StateConflict("REGISTRATION_PUBLICATION_STALLED")`의 private 하위형을 낸다. register adapter는 이것을 BUSY로 바꾸지 않는다.
  - `_sql_section`의 commit_attempted fence는 기존대로 남는다.
- **진단:** Library의 `_publication_waits`(deque, maxlen 32)에 기록한다.
  - 기록하는 때: 첫 non-blocking 획득이 실패해 실제로 기다린 경우만
  - 형식: `{"kind": "register", "seconds": float, "outcome": "acquired" 또는 "stalled", "past_deadline": bool}`. `past_deadline`은 대기가 끝났을 때 등록 시계 ≥ 등록 기한인지다.
  - seconds ≥ 5.0이거나 stalled이면 logger `recoryn.storage.library`에 warning 1줄을 남긴다: `REGISTRATION_PUBLICATION_WAIT outcome=<acquired|stalled> seconds=<%.3f>`. 경로·session ID·비밀은 0이다.
- **바뀌지 않는 것:** COMMIT 전 재획득과 D/H/K/C·gate·writer 관측 대기(등록 기한, 만료 시 F1로 BUSY origin=permit), health·read kind, 닫힘·삭제·권위 오류, 기존 행의 기대

## 2. 시험 장치(손 값)

| 장치 | 정의 |
|---|---|
| JUMP | `monkeypatch.setattr(library_module, "_registration_clock", lambda: real() + 6.0)`. 등록 시계와 queue 시계(`library.py:415` lambda)가 같은 이름을 본다 |
| HOLDER | 시험 thread가 `library._mutex`를 `acquire()`하고 `held` Event를 세운 뒤 HOLD초 쥐고 놓는다 |
| POST(COMMIT 반환 뒤) | `library._sql_owner.coordinator.committed`를 instance 수준으로 감싼다. 원래를 부른 뒤, 그 thread의 `library._sql_bounds.current`가 register이고 아직 쓰지 않은 1회차이면 JUMP를 걸고 HOLDER를 시작해 `held.wait(5)`를 기다린다. native COMMIT 반환 직후, root 재획득 전이다(`_library_db.py:1262-1268`) |
| PRE(첫 SELECT) | `library._db.set_trace_callback`으로 `SELECT descriptor FROM chunks WHERE chunk_id`로 시작하는 문장의 시작을 잡는다. 같은 thread의 bound가 register인 1회차에 JUMP와 HOLDER(1.0 s), 그리고 `held.wait(5)`. 문장이 실행된 뒤 `_sql_call`의 재획득이 이 대상이다 |
| 행 수 대조 | holder가 놓은 뒤 별도 `sqlite3.connect(library.db_path)`로 `SELECT COUNT(*) FROM chunks WHERE session_id=?` |
| join 한도 | 모든 HOLDER·등록 thread는 시험 쪽 10 s join. 넘으면 hang으로 FAIL |

## 3. U23 가족(6행)

| ID | 파일 | 준비와 자극 | 손 기대 | R22 예상 |
|---|---|---|---|---|
| U23-V4a | `tests/unit/test_library_db_lanes.py` | Library, `create_session("u23")`, ChunkWriter 1블록, `seal_chunk()` → sealed capability. POST(HOLD 0.2 s) 아래 `library.register_chunk(sealed)` | 정상 반환. chunks 행 1. `"u23" not in library._sql_fenced`. `list(library._publication_waits)` = 1건, kind "register", outcome "acquired", past_deadline 참, 0 < seconds < 5 | FAIL(ValidationError DELETION_HISTORY_UNAVAILABLE) |
| U23-S1 | 같은 파일 | 같은 준비. PRE 아래 `register_chunk(sealed)` | `sqlite3.OperationalError`, args ("database is locked",), sqlite_errorcode 5, notes 중 "origin=permit" 포함 1개 이상. chunks 행 0. fence 0. `_publication_waits` 0건 | FAIL(ValidationError) |
| U23-L1 | 같은 파일 | 같은 준비. `_PUBLICATION_ROOT_LIMIT` = 0.3, `_PUBLICATION_ROOT_SLICE` = 0.1로 줄임. POST(HOLD 1.5 s) 아래 `register_chunk(sealed)`. caplog WARNING 수집 | `StateConflict`, args ("REGISTRATION_PUBLICATION_STALLED",). 등록 thread가 HOLD를 놓기 전에 끝난다(반환 시각 < held 시각 + 1.5). holder가 놓은 뒤 chunks 행 1. `"u23" in library._sql_fenced`. `_publication_waits` 마지막 1건 outcome "stalled". warning 1줄에 "REGISTRATION_PUBLICATION_WAIT"와 "outcome=stalled"가 있고 "u23"과 library 경로는 없다. 그 뒤 `library.close()` 예외 0 | FAIL(정상 반환: 기한 안 timed wait로 성공, stalled 없음) |
| U23-V4b | `tests/integration/test_append_fencing.py` | `RecordingService(library, {"mic", "system"}, session_id="s", chunk_frames=4)`. POST(HOLD 0.2 s, sealer thread의 첫 등록). 트랙마다 블록 3개 submit → `stop(timeout=30)` | state FINALIZED, frame_count 24, `library.chunks("s")` 6개, STORAGE_FAILED 0, `_publication_waits` 1건(acquired, past_deadline 참), `not service.worker_alive` | FAIL(RecordingError STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED) |
| U23-R1 | 같은 파일 | `create_session("s")`, ChunkWriter 1블록, `seal_chunk()` 뒤 capability `release()`와 `writer.abort()` → 등록 안 된 bundle. POST(HOLD 0.2 s) 아래 `recover_session("s")` | 결과 adopted 1, quarantined 0, warnings에 "INVALID_BUNDLE" 0, details에 상태 "ADOPTED" 1. chunks 행 1. `_publication_waits` 1건 acquired | FAIL(adopted 0, INVALID_BUNDLE, quarantined 1) |
| U23-R2 | 같은 파일 | 같은 준비. PRE 아래 `recover_session("s")` | `sqlite3.OperationalError` code 5, notes origin=permit가 recover_session 밖으로 나온다. chunks 행 0. bundle 디렉터리는 그대로다. 이어서 주입 없이 `recover_session("s")` → adopted 1 | FAIL(정상 반환 + INVALID_BUNDLE) |

- 시간 비교는 하한이나 여유 있는 상한으로만 둔다(flake 방지).
- U23-V4b의 6·24는 같은 틀의 G17-R FIFO 행(`test_append_fencing.py:874-918`)과 같은 손 값이다(3블록 × 2트랙 × 4 frame).

## 4. 필수 변이

| ID | 주입 | 검출 행 |
|---|---|---|
| MF1-1 | F1 재발생 분기 제거 | U23-S1, U23-R2 |
| MF2-1 | COMMIT 반환 뒤에도 등록 기한 경로 사용(F2 분기 제거) | U23-V4a, U23-V4b, U23-R1 |
| MF2-2 | 상한 없음(stalled 판정 제거, 무기한 slice 반복) | U23-L1(반환 시각 단언 또는 join 한도) |
| MF2-3 | COMMIT 전 재획득에도 상한 대기 적용 | U23-S1 |
| MF2-4 | `_publication_waits` 기록 제거 | U23-V4a, U23-L1 |

## 5. (B) G17 하네스(분모·기대 불변)

- **파일:** `tests/integration/test_append_durability_crash.py`

| 항목 | 내용 |
|---|---|
| 시도별 디렉터리 | `checkpoint_image`가 `tempfile.mkdtemp(dir=directory, prefix=f"tracks{tracks}-C{stage:02}-")`를 쓰고, 실패하면 `shutil.rmtree(artifact, ignore_errors=True)` 뒤 원 AssertionError를 다시 낸다 |
| 기한 분리 | child가 import 직후 `started.json`을 쓴다. 부모는 started까지 120 s, 그 뒤 ready까지 60 s |
| child 진단 | 부모 env에 `PYTHONUNBUFFERED=1`. child 첫머리에서 `faulthandler.enable(file=로그)`, `faulthandler.dump_traceback_later(55, exit=False, file=로그)`, ready를 쓴 뒤 `cancel_dump_traceback_later()` |
| 부모 메시지 | `(command, phase, round(elapsed, 1), process.poll(), actor.log 끝 4000자)` |

- **확인 probe(build 전용, 분모 밖):**
  - B-P1: ready 전에 끝나는 child로 같은 key 2회 → 2회 모두 AssertionError(phase 포함), FileExistsError 0, 시도 디렉터리 정리
  - B-P2: work 단계에서 멈추는 child, 시험용 짧은 기한 → 로그에 faulthandler 스택, 메시지에 elapsed·poll
  - B-P3: 정상 G17 모듈 PASS, 분모 그대로

## 6. 분모

새 정식 행은 U23 6행이다. 기존 분모와 기대는 바꾸지 않는다. (B)는 행을 늘리지 않는다.
