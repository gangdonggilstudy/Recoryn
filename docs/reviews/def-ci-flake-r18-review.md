# DEF-CI-FLAKE-R18 검토 기록

- 단위: 첫 샤드 CI에서 난 실패 넷이 제품 결함이 아닌 flake로 판정된 뒤(decision-ci-flake-r18) 시험만 고친다. 제품 bytes 0. 작성 root 하위 분석자, 비작성자 검토 root 하위 코드 검토자, 공개 root rcy-claude04.
- 분류: b3178bfd 3.11 R1-L5는 r17 부류(c049ba0f가 고침). c049ba0f 3.11·1c919ebc 3.13의 R1-F4 `stop(timeout=30)` → WRITER_ACK_PENDING과 1c919ebc 3.11 G04-HU2-D12 'one genuine capture request'는 CI runner에서 sealer가 수 초~수십 초 멈춘 부하 flake다. 로컬 재현 0(R1-F4 join 1.15~1.45 s, 실제 시계·3.11 모형·coverage·shard-3 순서 재현 모두 통과). 멈춘 지점은 CI 로그에 없어 미상이다.
- 고침: FU-F4 규칙(대기 예산은 시험 대상 지연 상한이 아님)대로 R1 파일의 drain 대기 32곳을 `DRAIN_BUDGET = 120.0`(O1 runner 180 s)으로, commit isolation 파일의 sealer 사건 대기 12곳을 `SEALER_WAIT = 60.0`으로 넓혔다. 단언하는 값(R1-L5 0.5 s, STRICT_TIMING 상한, D12 busy 예산)은 그대로다.
- 진단: 새 도우미 `tests/stall_diagnostics.py`가 WRITER_ACK_PENDING·대기 초과 때만 살아 있는 writer·health·sealer frame과 Library `_publication_waits`를 16줄 안으로 메시지에 붙인다. 절대 경로·session id·payload 0, 예외를 내지 않는다. 다음 재발 때 runner와 제품을 가른다.
- 실행: R1 모듈 LF·CRLF 53/53, commit isolation 27/27, R1-F4·D12 실제 시계·3.11 모형 각 10/10(작성자); 검토자 정확 tree LF 53/53·27/27. 변이 MF4-1·MD12-2 KILLED, MDIAG-1~3 원래 실패 유지.
- 부모: `1c919ebc`(GF-14 다시 얹기, 공개 사슬 맨 위). 이 commit의 CI가 모두 통과하면 사슬 셋(CI-SHARDS, R17, GF-14)과 함께 main으로 간다.
- 알려진 위험: 진짜 교착이면 실패까지 120 s(파일 B 60 s)가 걸린다. 실제 Python 3.11 실행은 이 commit의 CI가 처음이다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r18.json` `f81d9ef0cebd4d9f`
  - `build/ci-evidence/c049ba0f-shard3-311.log` `0710cc4b59e23056`
  - `build/ci-evidence/1c919ebc-coreshard34313.log` `7e02b192a42763b7`
  - `build/ci-evidence/1c919ebc-coreshard44311.log` `3e4fc75b10df7ba7`
  - `build/def-ci-flake-r18/seal.txt` `9c707fb3dfaaf34f`
  - `build/def-ci-flake-r18/r2/r1-to-r2.diff` `38e41b15ac91d9a4`
  - `build/def-ci-flake-r18/r2/candidate.diff` `4e8edb1842c6361f`
  - `build/def-ci-flake-r18/r2/sha256.txt` `72427884673eedd4`
  - 공개 `tests/integration/test_health_checkpoint_thread.py` `25510cf457768800`
  - 공개 `tests/integration/test_management_commit_isolation.py` `62f1d0fc04b6c58f`
  - 공개 `tests/stall_diagnostics.py` `ffc13173393bca99`

## 경우의 수(작성자 root 하위 분석자, 봉인 23:30:23Z) 원문

# DEF-CI-FLAKE-R18 경우의 수 (코드 전 봉인)

- **배정:** root 판정 `build/orchestrator-resource/decision-ci-flake-r18.json` `f81d9ef0…`
  - 근거 보고: `build/ci-flake-r18/report.md` `6829f215…`
- **작성:** root 분석 subagent(r18 분류 작성자). 비작성자 검토는 root code reviewer가 한다.
- **기준:** 1c919ebc. 기준 blob은 `git --no-optional-locks show 1c919ebc:<path>`로 꺼낸다(LF).
  - `tests/integration/test_health_checkpoint_thread.py` `f204c363…`
  - `tests/integration/test_management_commit_isolation.py` `ed091204…`
- **범위:** 시험 파일만 바꾼다. 제품 bytes 0.
  - 위 두 파일을 바꾼다.
  - 공용 진단 도우미 `tests/stall_diagnostics.py`를 새로 만든다. `tests/resource_fakes.py`·`tests/g09a_layouts.py`와 같은 비수집 도우미다.

## 1. 결함 (r18 분류)

- CI runner에서 sealer가 수 초에서 수십 초 멈췄다. 로컬에서는 결정적으로 짧다.
  - R1-F4: stop의 join 30 s 초과. 로컬 sealer join은 1.15~1.45 s다.
  - D12: capture 등록 요청이 15 s 안에 오지 않았다. 로컬 약 3 s/회다.
- 시험이 기다리는 예산이 이 정지를 넘지 못해 행이 실패했다. 행이 단언하는 속성은 깨지지 않았다.
- 멈춘 지점은 CI 로그에 남지 않았다. 다음 재발 때 지점이 남도록 실패 메시지에 진단을 싣는다.

## 2. 규칙: 대기 예산과 단언 상한 (FU-F4)

- **대기 예산:** 시험이 어떤 사건(작업자 종료, 사건 event)을 얼마나 오래 기다리는가. 통과하는 실행에서는 값이 결과에 영향이 없다. 실패하는 실행에서만 기다림이 길어진다.
- **단언 상한:** 시험하는 속성 자체가 시간인 수. 이 일에서는 바꾸지 않는다.
- **같은 부류 선정 기준:** 기다리는 사건이 sealer thread의 진행(봉인·검증·등록, 또는 그 join)을 필요로 하는 대기만 넓힌다.
  - 시험이 직접 통제하는 사건(release, hold, 시험 peer)은 그대로 둔다.
  - health·관리·writer만의 진행을 기다리는 대기도 그대로 둔다. r18 증거 세 건은 모두 sealer 쪽이다.

## 3. 입력: 바꾸는 대기와 새 값

### 3.1 `test_health_checkpoint_thread.py`

새 상수 `DRAIN_BUDGET = 120.0`을 둔다. stop·pause·join_writer의 drain은 writer·health·sealer를 같은 마감으로 join한다(`RecordingService._join_workers`). rig 기본 `chunk_frames=10**8`이라 모든 녹음 bytes가 drain 때 sealer에서 봉인된다.

**120 s의 근거**
- r18 CI 정지는 stop 시작부터 약 43~46 s(30 s 초과 뒤 teardown 12.7~15.6 s)였다. 120 s는 그 2.6배 이상이다.
- 진짜 교착이면 120 s 뒤에 실패한다. teardown 감시 행도 같은 값을 쓴다.

| 위치(기준 줄) | 행 | 옛 값 | 새 값 | 종류 |
|---|---|---|---|---|
| 425, 433 | rig teardown 감시 `joiner.join(30)`과 그 메시지 | 30 | DRAIN_BUDGET | 예산 |
| 450, 456 | R1-L1 stopper의 `stop(timeout=30)`, `stopper.join(30)` | 30, 30 | DRAIN_BUDGET | 예산 |
| 466 | R1-L2 `pause(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 475 | R1-L2 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 483, 485 | R1-L3 `pause`·`stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 541 | R1-L6 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 574 | `stop(timeout=30)`이 STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED를 내는 행 | 30 | DRAIN_BUDGET | 예산(기대 오류는 drain 뒤에 난다) |
| 621 | abnormal end 행 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 722, 752 | write deferral·escaped error 행 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 789, 809, 827, 881, 1007, 1187 | F5·TPOST 행 `pause(timeout=30)`(quiet) | 30 | DRAIN_BUDGET | 예산 |
| 1237, 1260 | D1·D2 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 1332 | S 행 `stop(timeout=60)` | 60 | DRAIN_BUDGET | 예산 |
| 1383 | A 행 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 1434 | R1-T1 `joiner.join(15)`(join_writer). docstring의 "default run waits up to 15 s for each" 중 join 쪽 | 15 | DRAIN_BUDGET | 예산. STRICT_TIMING의 5 s는 단언 상한이므로 그대로 |
| 1457 | R1-T2 `joiner.join(15)`(join_writer) | 15 | DRAIN_BUDGET | 예산 |
| **1513** | **R1-F4 `stop(timeout=30)`** | **30** | **DRAIN_BUDGET (120)** | **예산(판정 지정)** |
| 1549 | R1-F6a `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 1666 | F11 `stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 1731, 1736 | O1 주기의 `pause`·`stop(timeout=30)` | 30 | DRAIN_BUDGET | 예산 |
| 1742 | O1 `runner.join(60)`(drain 10회 전체의 예산) | 60 | DRAIN_BUDGET + 60 | 예산(정지 한 번을 덮음) |

**그대로 두는 것**

| 위치 | 대기 | 까닭 |
|---|---|---|
| 515 | R1-L5 `stop(timeout=0.5)` | 시험하는 상한(MO2: 0.5 s 안에 WRITER_ACK_PENDING) |
| 100 | `seam.hold.wait(30)` | 시험 통제 |
| 123 | `until(..., 15.0)` 전부 | health·checkpoint 진행 |
| 161 | `held_root`의 `thread.join(10)` | 시험 holder |
| 615, 697 | `_health_thread.join(15)` | health thread만 |
| 685 | `joiner.join(10)` | chunk 없음: sealer 일 없음 |
| 1406 | `release.wait(30)` | 시험 통제 |
| 1453 | `deleter.join(10)` | 삭제, sealer 아님 |
| 1466 | `F4_DEADLINE = 30.0` | checkpoint 도달 예산, health |
| 1745 | `manager.join(30)` | 관리 thread |
| 1164 | `holder.join(5)` | 시험 holder |
| 그 밖 | STRICT_TIMING 상한 | 단언 상한 |

### 3.2 `test_management_commit_isolation.py`

**도우미 변경**
- `wait(event, label)` → `wait(event, label, budget=15)`. 기본값 15는 그대로다.
- 새 상수 `SEALER_WAIT = 60.0`을 둔다. 이 파일이 이미 stop에 쓰는 60 s 예산과 같다. r18 정지(D12 15 s 초과 직후 도착, R1-F4 약 45 s)를 넘는다.
- sealer가 사건을 일으키는 호출만 `SEALER_WAIT`를 넘긴다.

**넓히는 호출(15 → SEALER_WAIT 60)**

| 기준 줄 | label | sealer 사건 |
|---|---|---|
| 227 | the sealer marked first under mark-first | sealer marking |
| 353 | real sealer must reach the named proof validator cut | sealer registration |
| 368 | the admission limit must end the wait while root is held | sealer register outcome |
| 387 | the registration completes once root is released | sealer register |
| 395 | sealer _mark_interrupted returned under the forced order | sealer |
| **990** | **one genuine capture request** | **sealer 등록 요청(D12 실패 지점, 판정 지정)** |
| 1011 | queued register must observe closing before permit expiry | sealer register |
| 1018 | actual production BEGIN must return native BUSY | sealer BEGIN |
| 1030 | native BUSY then H/K/C retry | sealer retry |
| 1041 | actual registration outcome | sealer register |
| 1547 | real held sealer reaches pre-API warm barrier | sealer |
| 1856 | actual consumer drain hands the partial writer to sealer | sealer register entry |

**그대로 두는 호출(15)**

| 기준 줄 | 까닭 |
|---|---|
| 221, 357 | health writer 사건 |
| 258, 283, 966, 1841 | 시험 통제 release·taken |
| 321, 527, 739 | 시험 peer·holder |
| 1289, 1313, 1576 | 관리 사건 |
| 1315, 1969 | writer append·sync. writer 쪽이라 r18 증거 밖 |
| `until(..., 15)`, `actor[0].join(...)`, 기존 `stop(timeout=60)` | 이미 60 s이거나 sealer 아님 |

## 4. 진단(실패 메시지에만)

**새 도우미 `tests/stall_diagnostics.py`의 `stall_note()`**
- 살아 있는 `recoryn-writer-*`·`recoryn-health-*`·`recoryn-sealer-*` thread의 가장 안쪽 frame 6개를 보인다.
  - frame은 `<recoryn/… 또는 tests/… 상대 경로, 그 밖은 파일 이름만>:<line> <function>` 형식이다.
  - thread는 역할(writer, health, sealer)로만 이름 붙인다. session id는 쓰지 않는다.
- 열린 Library마다(`Library._job_authorities`, 있을 때) `_publication_waits`의 마지막 8개를 보인다.
  - 필드는 kind, phase, point, seconds(소수 3자리), outcome, past_deadline이다.
  - 경로와 db 이름은 쓰지 않는다.
- 어떤 내부 오류도 밖으로 내지 않는다. `try/except Exception` → "unavailable: <예외 이름>". 그래서 진단이 원래 실패를 가리지 못한다.
- 대문자 오류 code 문자열을 만들지 않는다(frame 이름과 ring 필드는 소문자 식별자와 수). 그래서 `pytest.raises(match=…)`가 note를 보고 다른 오류를 맞다고 볼 수 없다.

**붙이는 자리(단언·예외 종류는 그대로)**

| 자리 | 방식 |
|---|---|
| R1 rig fixture | `RecordingService._join_workers`를 원본을 그대로 부르는 래퍼로 바꾼다. WRITER_ACK_PENDING `RecordingError`에 `add_note(stall_note())` 뒤 같은 예외를 다시 낸다(PEP 678). rig 행의 모든 stop·pause·join_writer가 덮인다 |
| R1 teardown 감시 단언 | `"join_writer() did not return within {DRAIN_BUDGET} s"` + `stall_note()` |
| 파일 B `wait()` | `assert event.wait(budget), label + stall_note()`. message는 실패할 때만 계산된다 |

## 5. Oracle (독립, 그대로)

| 행 | 단언 | 변경 |
|---|---|---|
| R1-F4 | `during == []`(root 원인 health 보류 0), `seq >= F4_CHECKPOINTS`, stop 결과 `state == "FINALIZED"`, `r.common()`(저장 bytes = 받은 bytes 등), STRICT_TIMING `in_window` | 없음 |
| D12 | 첫 pass(5000 ms) 전부. 둘째 pass(1000 ms)의 `len(errors) == 1`, OperationalError, `errors[0] is native_errors[-1]`, `spent >= budget − 0.1`, `spent < 4.0`, 요청 1, deadline None, 정리 단언 | 없음 |
| 그 밖에 넓히는 행 | 각 행의 단언 | 바뀌지 않는다. 바뀌는 것은 drain·사건을 기다리는 시간의 상한뿐이다 |

R1-L5(stop 0.5 s → WRITER_ACK_PENDING)와 R1-L4는 note가 붙어도 `match="WRITER_ACK_PENDING"`이 str에서 맞는다. 단언은 그대로다.

## 6. 변이 (각각 단일 node 실행, 정상본 통과 뒤 목표 단언 실패 = KILLED)

| ID | 결함 | 대상 node | 기대 |
|---|---|---|---|
| MF4-1 | 제품 `RecordingService._join_workers`가 sealer를 join하지 않는다(writer·health만) | R1-F4 | KILLED: stop 결과·`r.common()` 또는 finalize 경로 실패 |
| MD12-1 | 제품 `_library_db.py` 원래 연결의 native 예산을 무시한다(`self.native_timeout_ms = 5000`) | D12 | KILLED: `spent < 4.0` |
| MDIAG-1 | 후보 R1 파일 `DRAIN_BUDGET = 0.001` | R1-F4 | 실패가 가려지지 않는다: `RecordingError: WRITER_ACK_PENDING`, note에 "stall diagnostics"와 sealer frame |
| MDIAG-2 | 후보 파일 B `SEALER_WAIT = 0.001` | D12 | 실패가 가려지지 않는다: AssertionError에 label "one genuine capture request"와 "stall diagnostics" |
| MDIAG-3 | MDIAG-1 + `stall_note` 안의 `sys._current_frames`가 예외를 낸다 | R1-F4 | 같은 `RecordingError: WRITER_ACK_PENDING`, note "unavailable". 진단 오류가 원래 실패를 바꾸지 않는다 |

## 7. 실행 (L34, 단일 모듈·단일 node, 시작마다 commit 여유 3 GB 이상)

**트리:** `git archive 1c919ebc` + 후보(LF)와 그 CRLF 판

| 실행 | 횟수 |
|---|---|
| 두 모듈 전체 | LF 1회, CRLF 1회 |
| R1-F4·D12 node | 실제 시계 10회, 3.11 모형(`time.monotonic` 15.625 ms 틱) 10회 |
| 변이 5개 | 각 1회(단일 node) |
| 정적 | ruff check·format(바꾼 세 파일) |

## 8. 남는 것

- 이 일은 대기 예산과 진단만 바꾼다. sealer 정지의 원인(runner인가 제품인가)은 다음 재발 때 진단으로 가른다(판정 r18 next).
- 넓힌 예산 때문에 진짜 교착이면 실패까지 120 s(파일 B는 60 s)가 걸린다.

## 사후 관찰 1(봉인 뒤, 작성자) 원문

# DEF-CI-FLAKE-R18 사후 관찰 1 (봉인 뒤, 변이 첫 실행 뒤)

- **봉인:** `case-space.md` `67c34977…`(2026-12-26T23:30:23Z)은 그대로 둔다.
- 이 기록은 변이 묶음(`runs/mut-*.json`) 첫 실행 뒤에 썼다.

## P-1: MD12-1은 도달하지 않는 변이였다 (INVALID)

**봉인한 정의**
- `src/recoryn/storage/_library_db.py`의 `self.native_timeout_ms = self.original_timeout_ms`를 `= 5000`으로 바꾼다.
- 그 줄은 `if preserve_native_timeout:` 안에 있다.

**실제 동작**
- Library의 owner는 `_sql._DatabaseOwner(coordinator, legacy=connection, …)`(`library.py:471`)로 만들어진다. 기본값이 `preserve_native_timeout=False`라 그 줄은 한 번도 실행되지 않는다.
- 결과는 `runs/mut-MD12-1.json`: 1 passed다. 그러나 실행되지 않은 변이이므로 SURVIVED가 아니라 INVALID로 센다.

**D12가 실제로 보는 예산**
- `library.py:2824` `budget = owner.original_timeout_ms / 1000`이다.
- `register_chunk`의 capture native BUSY·LOCKED 재시도 예산으로, 첫 native BUSY부터 센다(FIX-R24 r26 (ii)).

## P-2: MD12-2를 더한다 (같은 결함을 실제 자리에)

| ID | 결함 | 대상 node | 기대 |
|---|---|---|---|
| MD12-2 | 제품 `library.py` `budget = owner.original_timeout_ms / 1000` → `budget = 5000 / 1000`. 원래 연결의 busy 예산(D12 둘째 pass 1000 ms)을 무시하고 5 s를 쓴다 | D12 | KILLED: `spent < 4.0`(약 5 s 소비) |

- 행·oracle·대기 예산·진단은 바뀌지 않는다. 바뀐 것은 D12 busy 예산 변이의 위치뿐이다.

## 사후 관찰 2(검토 뒤, r2 코드 전, 작성자) 원문

# DEF-CI-FLAKE-R18 사후 관찰 2 (비작성자 검토 뒤, r2 코드 전)

- **봉인:** `case-space.md` `67c34977…`(2026-12-26T23:30:23Z)과 사후 관찰 1 `ef66830e…`은 그대로 둔다.
- **입력:**
  - 비작성자 검토 `build/def-ci-flake-r18/review-root/review.md` `3e134f53…`(CHANGES_REQUESTED, S3 3)
  - root 판정(검토 뒤 지시)
- 이 기록은 검토 뒤, r2 후보 코드보다 먼저 썼다.

## P-3 (S3-1): 넓히는 목록에 두 곳을 더한다

§3.1 표에 아래 두 줄을 더한다.

| 위치(기준 줄) | 행 | 옛 값 | 새 값 | 종류 |
|---|---|---|---|---|
| 1783 | R1-O2 `test_a_slow_health_commit_never_delays_submit`의 `stop(timeout=60)` | 60 | DRAIN_BUDGET | 예산(S 행 1332와 같은 부류) |
| 1825 | R1-A1 `test_each_persisted_checkpoint_moves_forward`의 `stop(timeout=60)` | 60 | DRAIN_BUDGET | 예산(같음) |

- 두 행은 drain 동안 녹음 bytes를 sealer가 봉인한다. r1의 §3.1 넓힘 목록에도 유지 목록에도 없었다.
- 행의 단언(R1-O2의 submit 구조 단언과 STRICT p99, R1-A1의 checkpoint 순서)은 그대로다.

## P-4 (S3-2): R1-O1 docstring

- "all within the 60 s watchdog"을 실제 값 "within the watchdog (DRAIN_BUDGET + 60 s)"(180 s)로 고친다.
- 코드는 r1부터 이미 `runner.join(DRAIN_BUDGET + 60)`이다.

## P-5 (S3-3): 개수 정정

- 파일 B의 대기는 26곳이다. sealer 사건 대기 12곳을 60 s로 넓혔고, 14곳은 15 s 그대로다.
- r1 보고 사본의 "나머지 15곳"은 14곳이 맞다. 봉인 §3.2 유지 표는 이미 14줄이다.

## P-6 (선택 관찰 O-1, O-2를 받는다)

진단 도우미 `tests/stall_diagnostics.py`만 바뀐다. 단언·예외 종류·대기 예산은 바뀌지 않는다.

- **O-1:** note 본문을 모두 합쳐 `_LINES = 16`줄로 자른다. 나머지는 "… k more lines"로 센다.
- **O-2:** frame 부분과 대기 부분을 따로 감싼다. 한쪽 오류가 다른 쪽을 지우지 않는다.
  - 오류 표기는 "frames unavailable: <예외>" 또는 "waits unavailable: <예외>"다.
- **MDIAG-3 기대:** 같은 `RecordingError: WRITER_ACK_PENDING`이고, note에 "frames unavailable: AttributeError"와 대기 줄이 있다.
- O-3~O-6은 받지 않는다. 등급 없는 관찰이고, 단언·예산·비공개성에 영향이 없다.

## r2 실행

L34, 한 번에 pytest 하나, 시작마다 commit 여유 3 GB 이상.

**root가 요구한 실행**
- R1 모듈: LF·CRLF 정확 트리에서 각 1회
- R1-O2·R1-A1 node: 각 3회

**도우미가 바뀌어 더 돌리는 실행**
- 파일 B 모듈: LF 1회
- MDIAG-1·2·3: 각 1회

## CI 실패 분류 ci-flake-r18(root 하위 분석자, root 저장 사본, 요약)

# ci-flake-r18 — 첫 샤드 실행 3건 분류(root 하위 분석자, root 저장 사본, 요약)

> root 저장 메모: 하위 분석자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 분류·수치는 반환 본문 그대로다. 실행 기록은 같은 폴더 `runs/`, 도구는 `tools/`.

- 입력: 사슬 f8a73fdf → b3178bfd(CI-SHARDS) → c049ba0f(R17) → 1c919ebc(GF-14); 로그 `b3178bfd-shard3-311.log` `94967dfa`, `c049ba0f-shard3-311.log` `0710cc4b`, `1c919ebc-coreshard34313.log` `7e02b192`, `1c919ebc-coreshard44311.log` `3e4fc75b`.
- 실패 1(b3178bfd s3 3.11, R1-L5 DID NOT RAISE): FLAKE — r17의 3.11 15.6 ms 시계 결함, c049ba0f R17이 고침, 이후 재발 0.
- 실패 2(c049ba0f s3 3.11·1c919ebc s3 3.13, R1-F4 `stop(timeout=30)` → WRITER_ACK_PENDING): FLAKE(부하). 작업자별 join: writer 0.0 s, health 0.0 s, sealer 1.17~1.21 s — stop 시간은 sealer의 두 chunk 봉인·등록. R17·TPOST·GF-14·shard 순서는 실행으로 배제(R1-F4 단독 실제 시계 20/20, 3.11 모형 20/20, coverage 2/2, c049ba0f·1c919ebc shard-3 순서 7파일 coverage 통과, join 1.15~1.45 s). CI에서 sealer가 30 s 넘게 멈춤(끝나는 정지, teardown 15.6 s 안에 끝남), 멈춘 지점은 UNKNOWN.
- 실패 3(1c919ebc s4 3.11, G04-HU2-D12 'one genuine capture request'): FLAKE(부하, 같은 계열) — sealer가 15 s 안에 등록 요청까지 못 감, 로컬 20/20.
- 공통: r17 G17-F1(readback 5 s), D12(등록 요청 15 s), R1-F4(봉인·등록 30 s) — CI runner의 sealer 정지(후보 fsync·write_fence·등록 대기 중 runner 정지, 증거 없음).
- 제안(시험만): FU-F4 규칙대로 대기 예산 넓힘(R1-F4 stop 30 → 120 s, D12 wait 15 → 60 s), WRITER_ACK_PENDING·대기 초과 때 살아 있는 작업자 stack과 `library._publication_waits`를 실패 메시지에. 제품 stop 시간 초과 처리(fail-safe, 저장 소유 유지)는 설계대로.

## 작성자 보고 r1(root 저장 사본, 요약)

READY — DEF-CI-FLAKE-R18(작성 root 하위 분석자 a493ac2ff60757798, 시험만, 제품 bytes 0, 기준 1c919ebc, 자기 최종 승인 아님)

> root 저장 메모: 작성자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 수치·ID는 반환 본문 그대로다. 산출물은 이 폴더(`sha256.txt` 125항목).

# DEF-CI-FLAKE-R18 보고(root 저장 사본, 요약)

- 판정 `decision-ci-flake-r18.json` `f81d9ef0`, 근거 `build/ci-flake-r18/report.md` `6829f215`.
- 봉인: `case-space.md` `67c34977161f01c4`, `seal.txt` 2026-12-26T23:30:23Z(후보 코드 전). 사후 관찰 1 `case-space-post-1.md` `ef66830e596fe8c6`: MD12-1(`_library_db.py:845`)은 `preserve_native_timeout=False`라 실행 안 되는 줄 → INVALID, 같은 결함을 실제 예산 자리 `library.py:2824`에 MD12-2로.
- 후보 `candidate.diff` `77b3aa9160313d4a`(3파일 +158/−46): `test_health_checkpoint_thread.py` `2f2b7e973802c18e`(`DRAIN_BUDGET = 120.0`, drain 대기 30곳: stop·pause 30 → 120 s, S 행 60 → 120 s, R1-T1·T2 join 15 → 120 s, R1-L1 30 → 120 s, teardown 감시 30 → 120 s, O1 runner 60 → 180 s; R1-L5 0.5 s·STRICT_TIMING 상한은 그대로; rig는 원본 `_join_workers` 호출, WRITER_ACK_PENDING에만 `add_note(stall_note())`), `test_management_commit_isolation.py` `62f1d0fc04b6c58f`(`wait(event, label, budget=15)`, `SEALER_WAIT = 60.0`, sealer 사건 대기 12곳만 60 s, 나머지 15곳 15 s), 새 `tests/stall_diagnostics.py` `d91dd532e262c600`(살아 있는 writer·health·sealer frame 6개 상대 경로, Library `_publication_waits` 마지막 8개, 절대 경로·session id·payload 0, 내부 오류면 'unavailable'). 단언·예외 종류·node 수(53/27) 불변.
- 실행(정확 tree LF·CRLF, 커밋 여유 6.6~7.6 GB): R1 모듈 53/53 passed, commit isolation 27/27, R1-F4 실제 시계 10/10·3.11 모형 10/10, D12 10/10·10/10, ruff check·format LF·CRLF 통과.
- 변이: MF4-1(sealer join 생략) KILLED(SESSION_LIVE), MD12-1 INVALID, MD12-2(capture native 예산 5 s) KILLED(`5.0009 < 4.0`), MDIAG-1~3(진단이 실패를 가리지 않음) 실패 유지, 로그 절대 경로 0.
- 남는 것: sealer 정지 원인은 재발 때 진단으로; 진짜 교착이면 실패까지 120 s(파일 B 60 s); 실제 3.11 실행은 이 commit CI가 처음.

## 비작성자 검토 r1(root 하위 코드 검토자 작성 원문, CHANGES_REQUESTED S3 3)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3

# DEF-CI-FLAKE-R18 비작성자 검토

- **검토자:** root code reviewer `a002977e0ced27b01`. D06 같은 모델 비작성자 검토이며 최종 승인이 아니다. 이 파일들의 작성에는 관여하지 않았다.
- **대상:** `build/def-ci-flake-r18/`
  - `case-space.md` `67c34977…`, `seal.txt`(2026-12-26T23:30:23Z), `case-space-post-1.md` `ef66830e…`
  - `candidate.diff` `77b3aa91…`, 후보 3파일, `mutants/`, `runs/`, `tools/`, `report.md`
- **근거:**
  - `decision-ci-flake-r18.json` `f81d9ef0…`
  - `build/ci-flake-r18/report.md` `6829f215…`
  - FU-F4 규칙(대기 예산은 단언 상한이 아니다)

## 1. 판정 요지

- 넓힌 수는 모두 대기 예산이다. 단언 상한으로 본 것은 없다.
  - R1-L5 `stop(timeout=0.5)`와 STRICT_TIMING 상한은 그대로다.
  - D12의 busy 예산 단언(`spent >= budget - 0.1`, `spent < 4.0`)도 그대로다.
  - 파일 B는 sealer 사건 대기 12곳만 60 s가 됐다.
- 진단 도우미에 대해 확인한 것:
  - 예외를 내지 않는다.
  - 절대 경로·session id·payload를 싣지 않는다.
  - 실패할 때만 계산된다.
  - 시험으로 수집되지 않는다.
- node는 53/27로 같고, node ID도 같다.
- 내 정확 tree 실행: LF 모듈 27/27, 53/53. 변이 MF4-1·MD12-2를 다시 돌려 둘 다 KILLED였다.
- 남는 것은 S3 셋이다. 모두 고치기 싸다. 가장 실질적인 것은 S3-1이다.
  - S3-1: 같은 부류 drain 대기 둘이 넓힘 목록에도 유지 목록에도 없다.
  - S3-2: R1-O1 docstring이 옛 값이다.
  - S3-3: 보고 사본의 개수가 틀렸다.
- S3-1은 판정이 요구한 "each listed"를 채우지 못한다. 그래서 CHANGES_REQUESTED로 둔다. r2는 좁게 확인할 수 있다.

## 2. 지적

### S3-1 같은 부류 drain 대기 둘이 목록에 없다 (`test_health_checkpoint_thread.py`)

**위치**
- 기준 1783(후보 1803)은 R1-O2 `test_a_slow_health_commit_never_delays_submit`의 `r.service.stop(timeout=60)`이다.
- 기준 1825(후보 1845)는 R1-A1 `test_each_persisted_checkpoint_moves_forward`의 `r.service.stop(timeout=60)`이다.

**같은 부류인 근거**
- 두 행 모두 기본 `rig()`(`chunk_frames=10**8`, 후보 188)를 쓴다. 그래서 녹음 bytes 전부가 stop의 drain에서 sealer로 봉인·등록된다.
  - R1-O2는 `produce(3.0)`과 `produce(6.0)`을 돈다.
  - R1-A1은 `produce(6.0)`을 돈다.
- 이는 CI에서 실패한 R1-F4(`produce` 6 s 이상 뒤 stop)와 같은 모양이다.
- 봉인 §2의 선정 기준은 "sealer thread의 진행(…그 join)을 필요로 하는 대기만 넓힌다"이다. 두 곳은 이 기준에 든다.
- 같은 60 s였던 S 행 1332는 DRAIN_BUDGET으로 넓혔다.

**누락**
- §3.1 넓힘 표에 없다.
- 유지 표에도 없다. "그 밖 = STRICT_TIMING 상한"에도 해당하지 않는다.
- 판정 `fix`의 "the same-class fixed sealer waits the author finds, each listed"를 채우지 못한다.

**영향**
- 지금 값 60 s는 r18 관측 정지(stop 시작부터 약 43~46 s)보다 크다. 그래서 행이 틀린 것은 아니다.
- 그러나 60~120 s 정지가 오면 이 두 행만 흔들린다.
- note는 rig 래퍼로 붙는다.

**제안 (택일)**
- 두 줄을 `DRAIN_BUDGET`으로 바꾸고, 사후 관찰 2에 적는다.
- 또는 유지 표에 까닭과 함께 적는다.

### S3-2 R1-O1 docstring이 옛 watchdog 값을 말한다

- 후보 1712의 docstring은 "all within the 60 s watchdog"이다. 그러나 `runner.join`은 이제 `DRAIN_BUDGET + 60`(180 s)이다.
- 봉인 §3.1에는 이 변경이 적혀 있다. 그러나 행의 원래 oracle 문구가 바뀐다는 점은 적혀 있지 않다.
  - 원래 문구는 `build/def-g15-r1-contract/r2/cases-plan.md:106`의 "watchdog 60초 안에 끝남, 교착 0"이다.
  - 이 문구가 감시 예산 변경이 된다.
- 60 s는 교착 감시이고 지연 상한이 아니다. 따라서 FU-F4상 넓혀도 된다.
- 이를 단 R1 변이도 없다. 확인한 계획 §4에서 O1을 잡을 행으로 지정한 변이는 0이다.
- **제안:** docstring을 "within the watchdog (DRAIN_BUDGET + 60 s)"로 고친다.

### S3-3 `report.md`의 개수가 틀렸다

- `report.md`에는 "나머지 15곳 15 s"라고 적혀 있다.
- 기준 파일 B의 `wait(` 도우미 호출은 26개다.
  - 넓힌 것이 12개(`SEALER_WAIT` 사용 12줄)다.
  - 유지한 것이 14개다: 후보 228, 265, 290, 328, 364, 540, 752, 979, 1306, 1330, 1332, 1593, 1858, 1986.
- 봉인 §3.2 유지 표도 14줄이다. 그래서 틀린 것은 root 저장 요약뿐이다.

## 3. 항목별 확인

| 항목 | 결과 | 근거 |
|---|---|---|
| 무결성 | 성립 | `sha256.txt` 125항목 모두 OK |
| 바뀌는 경로 | 정확히 3 | `candidate.diff`의 `diff --git` 3개, +158/−46. 내가 `base/`↔`candidate/`로 만든 ± 줄이 `candidate.diff`의 ± 줄과 바이트 단위로 같다(`my-diff-lines.txt` = `their-diff-lines.txt` `94bc8aa6…`) |
| 기준 blob | 성립 | `base/` git blob이 `bfe3ce9e…`·`2b6726c3…`이고 `1c919ebc:` 두 경로와 같다. sha256 `f204c363…`·`ed091204…`는 `seal.txt`와 같다. `tests/stall_diagnostics.py`는 1c919ebc에 없다(새 파일) |
| 줄 끝 | 성립 | 후보 3파일과 base 2파일의 CR이 0이다 |
| 봉인 순서 | mtime 기준 성립 | `case-space.md` 08:30:17, `seal.txt` 08:30:23, `tools/stall_diagnostics.py` 08:31:44, `make_candidate.py` 08:31:52, candidate 08:32:07(+09:00). mtime이므로 증명이 아니라 정합이다 |
| post-1의 정직성 | 성립 | 아래 목록 |
| 파일 A 넓힘 30곳 | 모두 예산 | `DRAIN_BUDGET` 33회 = 정의 1 + docstring 1 + 메시지 1 + 대기 30. 봉인 표의 30곳과 같다. stop·pause의 timeout은 drain join 예산이고 뒤 단언은 `state == "FINALIZED"`·`r.common()`·구조 단언이다. `joiner.join`·`stopper.join`·teardown 감시 뒤는 `not is_alive()`다. O1 `runner.join`은 교착 감시다 |
| 유지한 상한 | 성립 | R1-L5 `stop(timeout=0.5)`(후보 535)와 `match="WRITER_ACK_PENDING"`. R1-T1 STRICT `ended_s <= 0.5 and joined_s <= 5.0`(1460~1461). R1-F4 STRICT `in_window >= F4_CHECKPOINTS`와 `F4_DEADLINE = 30.0`. F11 STRICT `sum(seam.waits) <= cap + 0.05`. O2 STRICT p99 |
| 파일 B | 12곳만 60 s | 후보 234, 360, 375, 396, 404, 1003, 1024, 1035, 1047, 1058, 1564, 1873. 모두 sealer가 일으키는 사건이다(표지, 증명 cut, 등록 결과, BEGIN BUSY, 재시도 신호, warm barrier, drain hand-off). 유지 14곳은 시험 통제(release·taken·resumes. 979와 1858은 sealer thread가 시험의 release를 기다리는 hook이다), peer·holder, 관리, writer, health writer 사건이다 |
| D12 단언 | 그대로 | `len(errors) == 1`, `type is OperationalError`, `errors[0] is native_errors[-1]`, `spent >= budget - 0.1`, `spent < 4.0`(1066~1071), `requests` 1, `deadline is None`. `spent`는 stamp로 재므로 `wait(done, 60)`과 무관하다 |
| rig 래퍼 | 성립 | `real_join = RecordingService._join_workers`를 fixture에서 잡고 `real_join(self, timeout)`을 그대로 부른다. 시그니처는 제품 `_join_workers(self, timeout: float \| None)`(recording.py:1365)과 같다. `except RecordingError`만 note를 붙이고 같은 객체를 `raise`한다. 제품 `_join_workers`가 내는 RecordingError는 `WRITER_ACK_PENDING`(1373) 하나뿐이므로 "WRITER_ACK_PENDING에만"과 같다. 다른 모듈의 `_join_workers` 패치는 모두 인스턴스 단위이고 이 모듈을 가져다 쓰는 곳은 0이다 |
| note와 `match=` | 성립 | pytest 9.2는 `match`에 `__notes__`를 포함한다. 파일 A의 match는 모두 앵커가 없다(`WRITER_ACK_PENDING`, `STORAGE_FAILED_…`, `SESSION_LIVE`, 문장). note에는 frame과 ring의 소문자 식별자만 있다. 대문자 토큰은 머리말의 `DEF-CI-FLAKE-R18`(탐침 `upper_tokens = ["FLAKE"]`)뿐이며 맞는 match는 0이다. `str()`·`args`·형은 add_note로 바뀌지 않는다 |
| 진단: 예외 0 | 성립 | 본문 전체가 `try/except Exception`이다. 탐침에서 registry `values()`가 RuntimeError를 내면 "unavailable: RuntimeError"였다. ring 항목이 dict가 아니면 "unavailable: AttributeError"였다. MDIAG-3 로그는 "unavailable: AttributeError"이고 원래 예외가 그대로다 |
| 진단: 비공개 | 성립 | 탐침에서 thread 이름에 `sess-…-SECRET`을 넣은 21개 thread를 확인했다. 역할만 나왔다(`sid_in_note: false`). ring 항목에 `session_id`·`path` 키를 더해도 출력되지 않았다(닫힌 6필드만). Library 경로·TEMP·tree 경로·드라이브 표기는 0이다. `_where`는 절대 경로를 내지 않는다(아래 목록). 제품 ring의 필드는 kind·phase·point·seconds·outcome·past_deadline뿐이다(library.py 6123·6150·6247) |
| 진단: 크기 | 줄 단위로 제한 | thread당 frame 6개, Library당 대기 8개다. 총량에는 상한이 없다(관찰 O-1) |
| 진단: 계산 시점 | 성립 | 파일 B는 `assert event.wait(budget), label + stall_note()`라서 실패할 때만 계산한다. teardown 감시도 assert 메시지다. 래퍼는 except 갈래에서만 계산한다 |
| 수집 안 됨 | 성립 | pytest 설정에 `python_files`가 없어 기본 `test_*.py`·`*_test.py`다. `scripts/ci_shard.py` `PATTERNS`도 같다. 파일을 명시해 수집해도 `no tests collected`(0 items)다 |
| node 수 | 53/27 같음 | 내 collect-only의 기준과 후보가 각각 53+27=80이다. node ID 목록이 바이트 단위로 같다 |
| ruff | 통과 | `ruff check`·`format --check`(0.15.22) 3파일 통과 |
| mypy | 해당 없음 | pyproject `files = ["src/recoryn"]`, CI `mypy src/recoryn scripts packaging`. tests는 범위 밖이다 |

**post-1의 정직성 근거**
- MD12-1의 줄은 `_library_db.py:844-845`의 `if preserve_native_timeout:` 안에 있다.
- Library 소유자(library.py:471-477)는 이 인자를 넘기지 않으므로 기본값 False가 된다. `preserve_native_timeout=True`는 `content/store.py`·`jobs`에만 있다.
- 따라서 실행되지 않는 변이를 SURVIVED가 아니라 INVALID로 센 것이 맞다.
- MD12-2의 자리 library.py:2824 `budget = owner.original_timeout_ms / 1000`은 D12가 실제로 쓰는 예산이다.
- 봉인 파일은 그대로이고, 사후 기록은 변이 첫 실행(08:33) 뒤인 08:34에 썼다.

**`_where` 확인 결과**
- `D:\a\Recoryn\Recoryn\src\recoryn\app\recording.py` → `recoryn/app/recording.py`
- 소문자 checkout의 tests 파일 → `recoryn/tests/integration/test_x.py`
- hostedtoolcache의 stdlib 파일 → `threading.py`
- `""` → `?`

## 4. 변이

**작성자 기록**
- MF4-1은 `SESSION_LIVE`로 KILLED다. `_capture_control`(recording.py:398)에서 났으며 봉인한 "finalize 경로 실패"에 해당한다.
- MD12-2는 `5.0009 < 4.0`으로 KILLED다.
- MDIAG-1은 `RecordingError: WRITER_ACK_PENDING`을 그대로 낸다. note에 sealer frame(`chunks.py … seal_chunk`, `_safe.py … read_json`)이 실리고, teardown 감시도 note와 함께 실패한다.
- MDIAG-2는 `AssertionError: one genuine capture request`에 진단이 붙는다.
- MDIAG-3은 같은 형과 같은 문구이고 note만 "unavailable"이다.
- 진단이 실패를 가리거나 형을 바꾼 경우는 0이다.

**내 재실행** (정확 tree, 단일 node, 적용 → 실행 → 되돌림. 되돌린 뒤 1c919ebc·후보 bytes와 `cmp`가 같았다)
- MD12-2는 `assert 5.001878… < 4.0`으로 KILLED였다(7 s).
- MF4-1은 `StateConflict: SESSION_LIVE`로 KILLED였다(7 s).
- MDIAG-2에서는 AssertionError label 아래에 sealer(`_seal_loop`)·writer(`write_fence`)·health(`_health_loop`) frame과 `library 0 waits none`이 실렸다. 형은 그대로였다.

## 5. 관찰 (등급 없음, 선택)

- **O-1 크기:** 줄마다 상한이 있지만 줄 수는 살아 있는 recoryn 작업자 수 + 열린 Library 수만큼이다.
  - 탐침에서 21 thread와 Library 1개면 4,354자, 24줄이었다.
  - 실패 메시지로는 감당할 크기다. 원하면 앞의 N개만 싣고 "+k more"를 붙일 수 있다.
- **O-2 한 try:** frame과 대기를 한 try로 감싼다. 그래서 대기 쪽 오류(예: registry 순회 중 RuntimeError)에 frame까지 잃는다. 원하면 두 부분을 따로 감쌀 수 있다.
- **O-3 같은 60:** `SEALER_WAIT = 60.0`은 제품 `_ADMISSION_LIMIT`·`_PUBLICATION_ROOT_LIMIT`(60.0)과 같다.
  - cut-2 행(후보 375, 시험이 `_ADMISSION_LIMIT = 1.0`으로 패치)은 더 이상 "패치한 1 s 한도"와 "제품 자체 60 s 한도"를 예산으로 가르지 못한다.
  - 단언 상한이 아니므로 FU-F4 위반은 아니다.
- **O-4 `_where`의 상대 경로:** 위쪽 디렉터리에 `recoryn`이나 `tests`라는 이름이 있으면 더 긴 상대 경로가 나온다(예: 사용자 이름이 recoryn이면 `recoryn/AppData/…/queue.py`). 절대 경로는 아니다.
- **O-5 봉인 문구:** 봉인 §4의 "대문자 오류 code 문자열을 만들지 않는다"는 머리말의 `DEF-CI-FLAKE-R18`을 빼면 맞다. 실제 영향은 0이다.
- **O-6 until 분류:** R1-T4(후보 695)의 `until(... sealer ended ...)`는 봉인 유지 표에서 "until 전부: health·checkpoint 진행"으로 묶였다. 실제로는 소비자와 sealer의 종료를 기다린다. 다만 chunk가 없어 sealer 일이 0이므로 넓히지 않은 판단 자체는 맞다.

## 6. 내 실행

- **tree:** `git -c core.autocrlf=false archive 1c919ebc`에 후보 3파일을 덮었다(LF, sha256 `2f2b7e97…`·`62f1d0fc…`·`d91dd532…`).
- **환경:**
  - 검토 전용 플러그인이 다음을 확인했다.
    - `recoryn.__file__`가 tree 안이다.
    - `tests.stall_diagnostics`가 tree 안이다.
    - tempdir가 `review-root/temp` 안이다.
  - TEMP·TMP·LOCALAPPDATA는 `review-root/temp/<label>`이었다.
  - PYTHONPATH는 tree/src였다.
  - 명령은 `python -I -B -m pytest -o pythonpath="src ." -p no:cacheprovider -W error::ResourceWarning`이다.
- 한 번에 pytest 하나만 돌렸고, 시작마다 commit 여유를 확인했다.

| 실행 | commit 여유 | 결과 |
|---|---|---|
| collect 기준 | 6.88 GB | 80 (53+27) |
| collect 후보 | 6.85 GB | 80, node ID 같음 |
| collect 도우미 | 6.83 GB | 0 items |
| 탐침 `probe_note.py` | 6.75 GB | 위 결과 |
| 모듈 B LF | 6.74 GB | 27 passed, 72.00 s |
| 모듈 A(R1) LF | 6.78 GB | 53 passed, 313.90 s(R1-F4 47.72 s) |
| MD12-2 | 7.82 GB | KILLED |
| MF4-1 | 7.77 GB | KILLED |
| MDIAG-2 | 7.65 GB | 실패 유지, 진단 붙음 |

## 7. 환경 공개와 하지 않은 것

- **하네스 기록:** 하네스가 R1 모듈 실행과 그 끝을 기다린 `tail -f` 명령을 백그라운드로 옮겼다.
  - 그 stdout(commit 여유·경로·exit 몇 줄과 `53 passed` 한 줄)은 하네스의 task 출력 파일(`%TEMP%\claude\…\tasks\*.output`)에 기록됐다.
  - 내가 만든 사본은 아니다. pytest 로그는 review-root에만 있다.
- **임시 파일:** `/tmp`, `tee`, scratchpad에 쓴 것은 0이다.
- **정리:** tree와 temp는 지웠다. 비교용으로 꺼냈던 제품 소스 사본 3개도 지웠다.
- **하지 않은 것:**
  - CRLF 실행, R1-F4·D12 반복 실행, 3.11 시계 모형 실행. 이는 작성자 기록을 읽기만 했다.
  - 제품 소스 확인. 기록과 현 상태 모두 제품 bytes 0이다.
  - 실제 3.11 CI 실행. 이 commit의 CI가 처음이다.
- 저장소 편집, git 쓰기, herdr, 네트워크, auto-memory, Workflow, 하위 에이전트 사용은 모두 0이다.

## 8. 산출물 (review-root)

| 파일 | sha256 앞 16자리 |
|---|---|
| `probe_note.py` | `217e386e64c86e88` |
| `mutate.py` | `dc3bca52e3c3d7c9` |
| `runone.sh` | `7e43a5f961eee967` |
| `logs/collect-base.log` | `b1a4dfe3ec6364c0` |
| `logs/collect-cand.log` | `b5dbc05f0a2d95fc` |
| `logs/collect-helper.log` | `2e5973f26737b680` |
| `logs/mod-b-lf.log` | `a2698e76495a6f21` |
| `logs/mod-a-lf.log` | `f9f5cc0cc70ed378` |
| `logs/mut-MD12-2.log` | `4c60ed1dbbf8c11f` |
| `logs/mut-MF4-1.log` | `bcbf1c67c78c30e5` |
| `logs/mut-MDIAG-2.log` | `24d31d4f0cb1ffa6` |
| `logs/probe_note.json` | `5947c07b5ac7e17b` |
| `logs/ruff.log` | `c6486b51f4832493` |
| `my-diff-lines.txt`, `their-diff-lines.txt` | `94bc8aa61b348cf4` (둘이 같다) |

## 비작성자 재확인 r2(root 하위 코드 검토자 작성 원문, ACCEPTABLE S3 0)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

# DEF-CI-FLAKE-R18 r2 비작성자 재검토

- **검토자:** root code reviewer `a002977e0ced27b01`. D06 같은 모델 비작성자 검토이며 최종 승인이 아니다.
- **기준:** 내 r1 검토 `build/def-ci-flake-r18/review-root/review.md` `3e134f53…`(S3-1~3, 관찰 O-1~O-6)
- **대상:** `build/def-ci-flake-r18/r2/`
  - `r1-to-r2.diff` `38e41b15…`
  - `candidate.diff` `4e8edb18…`
  - `case-space-post-2.md` `f29a07c6…`
  - `runs/`, `tools/`

## 1. 무결성과 델타

- **해시:** `r2/sha256.txt` 전 항목 OK. 상위 `sha256.txt`(`fd20b2f6…`, 162항목)도 전 항목 OK이고, review-root 항목은 0이다.
- **r1 → r2:** 내가 r1 후보와 r2 후보로 직접 만든 ± 줄이 `r1-to-r2.diff`와 같다(+19/−11, 두 파일).
  - **R1 파일 세 곳:**
    - O1 docstring "within the watchdog (DRAIN_BUDGET + 60 s)"
    - R1-O2 `stop(timeout=DRAIN_BUDGET)`
    - R1-A1 `stop(timeout=DRAIN_BUDGET)`
  - **도우미:** `_LINES = 16`, frames·waits를 따로 감싸기, "… k more lines", docstring 한 문장
  - **파일 B:** 바뀌지 않았다(`62f1d0fc…`).
- **기준 대비:** `1c919ebc` blob과 r2 후보로 만든 ± 줄이 `candidate.diff`와 같다(+171/−51, 세 경로). 세 파일 모두 CR 0이다.
- **R1 파일의 남은 15·30 s 대기:** `_health_thread.join(15)`, health `thread.join(15)`, `manager.join(30)`, `feeder.join(15)`뿐이다. 모두 봉인 유지 표에 있는 비 sealer 대기다.
- **순서(mtime):** post-2 09:26:29 → 후보 09:26:49 → 실행 09:27 이후. 봉인 원본과 post-1은 그대로다.

## 2. r1 지적의 처리

| r1 | 결과 |
|---|---|
| S3-1 O2·A1의 60 s | 닫힘. post-2 P-3에 표 두 줄로 적혔고 코드도 같다. 두 행의 단언은 그대로다 |
| S3-2 O1 docstring | 닫힘(P-4) |
| S3-3 개수 | 닫힘(P-5, 26 = 12 + 14) |
| O-1 상한 | 받음. 본문 전체 16줄 + "  ... k more lines" |
| O-2 분리 | 받음. "frames unavailable: X" / "waits unavailable: X" |
| O-3~O-6 | 받지 않음. 등급 없는 관찰이므로 문제없다 |

## 3. 도우미 r2: 예외 0·누출 0·상한

**탐침** (`probe_note_r2.py`, 결과 `logs/probe_note_r2.json`)

| 경우 | 결과 |
|---|---|
| 작업자 3 + Library 1 | 4줄 |
| 작업자 33 | 16줄 + `  ... 18 more lines`(정규식 일치), 2,922자 |
| registry 오류 | frame 유지 |
| frame 오류 | `frames unavailable: AttributeError` + `library 0 waits (…)` 유지 |
| 둘 다 오류 | `frames unavailable: AttributeError`, `waits unavailable: RuntimeError` |
| `_waits`가 1,000줄 반환 | 16 + `... 1017 more lines` |

- 모든 경우 `stall_note()`가 문자열을 돌려주었다. raise는 0이다.
- thread 이름 속 session id, ring에 넣은 `session_id`·`path` 키, Library·TEMP·tree 경로, 드라이브 표기는 모두 0이다.
- 대문자 토큰은 머리말의 `FLAKE` 하나다(r1과 같다).
- **판독:** per-part try 밖에 남은 연산은 `len`, slice, f-string, `"\n".join`뿐이다. 두 part는 str 목록만 돌려준다.
- **작성자 MDIAG-3 로그:** 같은 `RecordingError: WRITER_ACK_PENDING` 아래에 `frames unavailable: AttributeError`와 `library 0 waits none`이 있다(call·teardown 둘 다).
- **관찰(등급 없음, 선택):** 상한이 frame부터 채운다. 그래서 frame 줄이 16 이상이면 대기 줄이나 그 오류 줄이 잘린다(탐침 `many`·`broken_waits`). 이 두 모듈의 실제 동시 작업자는 그보다 훨씬 적다. 원하면 부분별 몫(예: frame 12 + 대기 4)을 둘 수 있다.

## 4. node와 내 실행

- **tree:** `git -c core.autocrlf=false archive 1c919ebc`에 r2 후보 세 파일을 덮었다(LF, `25510cf4…`·`62f1d0fc…`·`ffc13173…`).
- **환경:** 검토 플러그인이 다음을 확인했다.
  - `recoryn`과 `tests.stall_diagnostics`가 tree 안이다.
  - tempdir가 `r2/review-root/temp` 안이다.
- **collect:** 53 + 27 = 80이다. node ID 목록이 r1 검토의 기준 수집(1c919ebc)과 바이트 단위로 같다. 도우미를 명시해 수집해도 0 items다.
- **R1 모듈 LF:** 시작 때 commit 여유 7.1 GB였다. **53 passed, 314.57 s**(R1-F4 47.71 s, R1-O2 14.87 s). 한 번에 pytest 하나만 돌렸다.
- **탐침:** 모듈이 끝난 뒤 commit 여유 8.74 GB에서 돌렸다.

## 5. 환경 공개

- 쓰기는 `r2/review-root/` 안뿐이다. 형제 경로나 다른 곳에 쓴 임시 파일은 0이고, tree와 temp는 지웠다.
- R1 실행의 stdout은 `logs/runone-mod-a-lf.out`으로 돌렸다. 하네스가 이 실행과 기다림 명령을 백그라운드 task로 다루었기 때문에, task 출력 파일(`%TEMP%\claude\…\tasks\*.output`)은 하네스가 만들었다. 그 안에 들어가는 것은 기다림 명령이 찍는 몇 줄뿐이다. `exit=0` 줄과 runone 요약 4줄(commit 여유, tree 안 recoryn 경로, review-root 안 tempdir 경로, exit)이다.
- 저장소 편집, git 쓰기, 네트워크, herdr, auto-memory, 하위 에이전트는 모두 0이다.

## 6. 산출물

| 파일 | sha256 앞 16자리 |
|---|---|
| `probe_note_r2.py` | `c0812cf76ebe626a` |
| `runone.sh` | `ac50bd97c1564fbd` |
| `logs/collect.log` | `c4f7720344bc8237` |
| `logs/mod-a-lf.log` | `579f98a95945a265` |
| `logs/probe_note_r2.json` | `da066c7db38bdaec` |
| `logs/runone-mod-a-lf.out` | `ff934b8ba6876939` |
