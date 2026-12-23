**DRAFT r2 — FIX-R23 수정안. root 진단(report.md `ce577aae…`)과 판정 decision-r23(`774266e1…`)에 맞췄다. U2P-R-23(S1)은 F1·F2로, (B)는 시험만으로 고친다. root 확인 전이며 구현 0, 시험 실행 0이다. 자기 최종 승인 아님.**

# FIX-R23 수정안(U2 구현 작성자 rcy-claude-pa)

## 0. 입력과 대조

| 입력 | 내용 |
|---|---|
| root r71·r73 배정 | 이 수정안의 범위 |
| root 독립 진단 `build/g04-f3-hold-u2-ci-r22/analysis-root/report.md` `ce577aae…` | 결정 재현과 원인 |
| 판정 `build/g04-f3-hold-u2-scope/decision-r23.json` `774266e1…` | U2P-R-23(S1 OPEN), 필수 F1·F2, 회귀 행 3종과 F1·F2 변이, (B) 시험 수정. F3·F4·F5는 범위 밖 |
| CI 기록 | `build/ci-observations/core313-9135500.log`, `core311-18f9ca0.log` |
| 작성자 독립 분석 `analysis-pa.md` | root 진단을 읽기 전에 썼다 |

**작성자 분석과 root 진단의 대조**

| 항목 | 작성자 분석 | root 진단·판정 | 이 판 |
|---|---|---|---|
| (A) 인과 | COMMIT 성공 뒤 `_without_root` 재획득이 등록 기한으로 만료되고, `_sql_call`이 HISTORY_UNAVAILABLE로 바꾼다 | 같음. contextlib `typ is None` 분기로 COMMIT 반환을 확정했고, probe V4는 U2 FAIL·main PASS, A2는 chunk 행 1·INTERRUPTED | **일치**. root 근거를 따른다 |
| 분류 결함 | R23-B(`_sql_call`이 adapter의 BUSY 매핑을 우회) | 위반 1, F1. recover_session adoption 오보고 P2도 같은 뿌리 | **일치**. 작성자는 P2를 놓쳤고, root 진단으로 보탠다 |
| COMMIT 뒤 실패 | R23-A(실패 ACK) | 위반 2, F2(긴 상한 + 진단 + lock-order 감사) | **일치**. 상한을 둔다(작성자 초안은 무기한 획득이었다) |
| COMMIT 전 in-process 대기 기한 | R23-C: 없애자(F1 초안) | 범위 밖(F3·F5와 같이 이번 단위 아님). 계약 U2-D06 유지 | **판정을 따른다.** 잔여 위험으로 §5에 적는다 |
| (B) | C-077·078은 하네스 연쇄, C-076은 미확정 | 러너 약 2배 지연 + 하네스 결함. U2 기여는 +0.1~0.2 s | **일치**. 시험만 고친다 |

## 1. U2P-R-23(S1) 수정

### F1 — 분류 정정(필수)

- **위치:** `library.py` `_sql_call`(R22 :5812-5838)의 `except _sql._LaneError`
- **바꿀 내용:**
  - thread의 bound가 register이고 예외가 `_PermitExpired`이면 변환하지 않고 그대로 올린다.
  - 그러면 `_register_chunk`(:2852·:2873·:2892)와 `register_chunk`(:2747)의 기존 adapter가 `sqlite3.OperationalError("database is locked")`, code 5, note `origin=permit`로 사상한다. 계약(U2-D06 permit-only 매핑)과 같다.
  - native 오류가 먼저 있었으면 그 원 객체가 우선이다(`last_native`, :2893). 이것도 기존 규칙 그대로다.
- **다른 kind(health·read)는 그대로다.** 이들의 bound 예외는 `_HealthDeferred`·`RetryWriteObservation`이라 `_LaneError`가 아니다(root 진단 §3).
- **효과:**
  - COMMIT 전 문장(SELECT·INSERT·UPDATE) 뒤의 재획득 만료가 HISTORY_UNAVAILABLE 대신 BUSY origin=permit가 된다(계약 의미). commit_attempted가 거짓이므로 fence는 없다.
  - **recover_session adoption(P2):** register_chunk가 OperationalError를 내므로 `except (ValueError, OSError)`(:4576·:4598 부근)에 잡히지 않는다. INVALID_BUNDLE/INVALID_STAGING 격리 오보고가 사라지고, recover_session이 BUSY로 실패한다. stop은 health pending 분기에서 DEFERRED가 된다(main과 같은 의미).

### F2 — COMMIT 반환 뒤의 게시용 root 재획득은 등록 기한을 쓰지 않는다(필수)

- **판별:** 현재 section의 `_SQLAccess`가 `commit_returned`(`_library_db.py:1266`)이면, 그 뒤의 root 획득은 모두 "COMMIT 반환 뒤"다. `_without_root` 종료 재획득과 이어지는 `_sql_root()` 진입이 여기에 든다.
- **위치:** `library.py` `_acquire_sql_root`(R22 :5757-5767)
  - register bound에서 COMMIT 반환 뒤이면 `state.deadline` 대신 **안전 상한 `_PUBLICATION_ROOT_LIMIT`(60.0 s)**까지 기다린다.
  - 대기는 0.5 s 단위의 timed acquire로 나눈다. 상한은 별도 시계(`_publication_clock`, `time.monotonic`)로 잰다. 등록 시계 고정이나 점프가 이 상한을 앞당기지 않는다.
- **결과:**
  - 상한 안에 얻으면 게시를 끝내고 **성공**을 돌려준다. chunk 등록 1, fence 0, 녹음은 계속된다.
  - **상한을 넘으면 [판정 §6-1]:** 권장은 (a)다. 등록 기한 만료(BUSY)나 HISTORY_UNAVAILABLE이 아닌 **별도 닫힌 code**로 실패한다. 이름 안은 `StateConflict("REGISTRATION_PUBLICATION_STALLED")`다.
    - 이미 commit_attempted이므로 기존 규칙대로 fence가 남고, recovery가 정본으로 재조정한다.
    - 60 s 동안 root를 놓지 않는 holder는 lock-order 감사가 없다고 보인 교착이거나 그에 준하는 정체이므로, 숨기지 않고 드러낸다.
    - 대안 (b)는 진단만 남기고 계속 기다리는 것이다.
- **진단:**
  - Library에 RAM 고리(최대 32건) `_publication_waits`를 둔다. 기록은 (kind, 대기 초, 결과 acquired/stalled, 등록 기한을 넘었는지)다.
  - 대기가 5 s 이상이거나 stalled이면 `recoryn.storage.library` logger에 warning 1줄을 남긴다. 경로·session ID·비밀 없이 code와 초만 쓴다.
  - 시험은 고리로 판정한다.
- **COMMIT 전은 그대로다.** COMMIT 전 문장 뒤의 재획득과 D/H/K/C·gate·writer 관측 대기는 지금처럼 등록 기한을 쓴다(F1로 BUSY origin=permit). 계약 U2-D06이 그대로다.
- **lock-order 감사(판정 필수, 문서):** `lock-order-audit.md`를 구현 전에 쓴다(코드 판독 + 행).
  - 명제: "root 보유자는 sealer의 D/H/K/C 임대·연결 loan, `_sql_gates_lock`, ChunkWriter 잠금을 기다리지 않는다."
  - 방법:
    1. root를 잡는 모든 지점(`with self._mutex`, `_sql_root()`, `root_mutex(...)`, `write_fence`)을 전수 나열한다.
    2. 각 구간 안의 대기 호출(queue `acquire`·`try_acquire`, `_sql_gate`, loan `_check`, `threading.Lock.acquire` 계열, ChunkWriter lock)을 표로 만든다.
    3. 기존 방어(`_WriteCoordinator.acquire`의 `_outside()` → ROOT_SQL_REENTRY, `_sql_outside`)를 근거로 대응시킨다.
  - 반례가 하나라도 있으면 F2 상한으로 덮지 않는다. 그 경로를 따로 보고하고 root 판정을 받는다.
  - 감사 결과를 `docs/implementation/g04-management-commit-boundary.md`에 옮기는 일은 U2 문서 단위(p9 r5)와 맞춘다[판정 §6-3].

### 회귀 행(판정 tests, 결정적)

자세한 손 기대는 `case-space.md`(DRAFT r2)에 있다.

| 행 | 자극 | 손 기대 | 검출 변이 |
|---|---|---|---|
| U23-V4a | Library 수준 sealed 등록. COMMIT 시작 때 등록 시계 +6 s, 다른 thread가 COMMIT 반환 직후부터 root를 0.1 s 쥠 | `register_chunk` 성공, chunks 행 1, fence 0, `_publication_waits` 1건(acquired, 기한 넘음) | MF2-1·MF2-4 |
| U23-V4b | 녹음 수준(GS06-W-020 모양, 2트랙). 첫 sealer COMMIT에 같은 주입(probe V4형, trace callback hook) | 녹음 FINALIZED, chunk 8, STORAGE_FAILED 0, INTERRUPTED 0 | MF2-1 |
| U23-S1 | Library 수준. 등록 attempt의 첫 SELECT 뒤 등록 시계 +6 s, root를 0.1 s 쥠 | `sqlite3.OperationalError` code 5, note origin=permit. DELETION_HISTORY_UNAVAILABLE 0, chunks 행 0, fence 0 | MF1-1·MF2-3 |
| U23-R1 | `recover_session` adoption(staging salvage 경로)에 U23-V4a 주입 | ADOPTED, INVALID_* 0, quarantined 0 | MF2-1 |
| U23-R2 | `recover_session` adoption에 U23-S1 주입 | recover_session이 BUSY로 실패, INVALID_STAGING·INVALID_BUNDLE 0, quarantined 0 | MF1-1 |
| U23-L1 | COMMIT 반환 뒤 root를 상한(시험에서는 `_PUBLICATION_ROOT_LIMIT`를 0.3 s로 줄임)보다 오래 쥠 | [판정 §6-1 a] StateConflict REGISTRATION_PUBLICATION_STALLED, fence 1, `_publication_waits` stalled 1, warning 1. 대기 thread는 상한 + 여유 안에 끝남 | MF2-2·MF2-4 |

### 필수 변이(F1·F2)

| ID | 주입 | 검출 행 |
|---|---|---|
| MF1-1 | `_sql_call`이 register `_PermitExpired`를 다시 HISTORY_UNAVAILABLE로 바꿈(F1 제거) | U23-S1, U23-R2 |
| MF2-1 | COMMIT 반환 뒤 재획득이 다시 등록 기한을 씀(F2 제거) | U23-V4a, U23-V4b, U23-R1 |
| MF2-2 | COMMIT 반환 뒤 재획득에 상한 없음(무기한) | U23-L1(시험 thread join 한도로 판정) |
| MF2-3 | 상한 대기를 COMMIT 전 재획득에도 적용 | U23-S1 |
| MF2-4 | 진단 기록 제거 | U23-V4a, U23-L1 |

### 기대가 바뀌는 기존 행

없을 것으로 본다. 기존 PERMIT_EXPIRED 행 8곳은 모두 COMMIT 전 지점이고(root 진단 §1.4), F1·F2는 COMMIT 전 의미를 바꾸지 않는다. 구현 전에 U2 시험 전체를 grep(`origin=permit`, `_registration_clock`, `PERMIT_EXPIRED`, `DELETION_HISTORY_UNAVAILABLE`)으로 다시 대조하고, 다르면 행별로 보고한다.

## 2. (B) G17 하네스 수정(시험만, 분모·기대 불변)

- **파일:** `tests/integration/test_append_durability_crash.py`의 `checkpoint_image`와 CHILD 시작부

| 항목 | 바꿀 내용 |
|---|---|
| 시도별 디렉터리 | `artifact = Path(tempfile.mkdtemp(dir=directory, prefix=f"tracks{tracks}-C{stage:02}-"))`. 실패하면 `shutil.rmtree(artifact, ignore_errors=True)`. 다음 행은 자기 시도로 판정되고 첫 행의 FAIL은 그대로 남는다 |
| 기한 분리 | child가 import 직후 `started.json`을 쓴다. 부모는 시작 120 s, 그 뒤 ready까지 작업 60 s를 따로 잰다 |
| child 진단 | 부모가 env에 `PYTHONUNBUFFERED=1`을 준다. child는 시작 때 `faulthandler.enable(file=log)`와 `faulthandler.dump_traceback_later(55, exit=False, file=log)`를 둔다(작업 기한 − 5 s). ready를 쓰면 `cancel_dump_traceback_later()` |
| 부모 assertion | (command, 단계(start/work), 경과 초, `process.poll()`, actor.log 끝부분)을 담는다 |

- **기한 근거(liveness guard이며 oracle이 아님):**
  - 로컬 stage 13 actor는 중앙값 0.5~0.73 s, 최대 2.4 s다(root probe B 25회).
  - CI 3.11은 약 2배 느리고 coverage subprocess 추적 비용이 든다.
  - child 내부 `service.stop(timeout=30)`보다 작업 기한을 크게 두어, child 자신의 진단이 먼저 나오게 한다.
  - pytest faulthandler_timeout 600 s 안이다. 제품 timeout은 바꾸지 않는다.
- **확인 방법(분모 밖, build probe):**
  - (1) actor가 ready 전에 끝나는 child로 같은 key를 두 번 부르면, 두 번 모두 같은 단계의 AssertionError가 나고 FileExistsError는 0이다.
  - (2) 일부러 멈춘 child면 작업 기한에 faulthandler 스택이 log에 남고, 부모 메시지에 경과·poll이 있다.
  - (3) 정상 경로에서 G17 모듈 전체가 기존 분모(C 78 등)로 PASS한다.

## 3. 파일 집합

| 파일 | 내용 |
|---|---|
| `src/recoryn/storage/library.py` | F1, F2, 진단 고리 |
| `tests/unit/test_library_db_lanes.py` | U23-V4a, U23-S1, U23-L1. 기존 R20 장치를 재사용한다 |
| `tests/integration/test_append_fencing.py` | U23-V4b, U23-R1, U23-R2(녹음·recovery 수준) [행 배치는 구현 때 확정] |
| `tests/integration/test_append_durability_crash.py` | (B) 하네스 |
| `build/.../fix-r23/lock-order-audit.md` | 감사(문서 단위로 옮김) |

- 모두 R22 정확 25파일 안이다. 새 파일은 0이고 `_library_db.py`·`_coordination.py`는 바꾸지 않는다.
- 사례 문서(`docs/testing/g04-unfinished-session-cases.md`)의 행 등록은 U2 문서 단위와 맞춘다[판정 §6-3].

## 4. 작성자 게이트(구현 승인 뒤)

1. case-space 봉인(코드 전)
2. lock-order-audit.md
3. R22 FAIL → R23 PASS. U23-V4a·V4b·S1·R1·R2는 R22에서 FAIL로 예상한다. U23-L1은 R22에서 HISTORY_UNAVAILABLE이라 FAIL 예상이다.
4. 새 행 LF 3회·CRLF 1회
5. 필수 변이 5
6. U2 모듈 A~E LF·CRLF(R20 분할)
7. G17 모듈 LF·CRLF와 (B) build probe 3종
8. 정적 3종
9. 정확 tree 새 gate는 root가 만든다. 그 CI 3.11·3.13으로 U2P-R-23과 R-12를 판정한다.

무거운 실행(변이 묶음, 모듈 A~E 이중 실행)은 HEAVY로 요청한다.

## 5. 잔여 위험(범위 밖, 판정을 따름)

- **COMMIT 전의 등록 기한 만료는 여전히 녹음을 멈춘다**(root 진단 §3 P1b~P1d). F1 뒤에는 정확히 BUSY origin=permit로 보고된다. 시간만으로 녹음이 멈출 수 있다는 점은 남고, sealer 재시도(F3)·예산(F5)·구조(F4)는 후속이다.
- **main과의 차이:** main은 root 대기에 기한이 없다. U2는 COMMIT 전 대기(D/H/K/C·gate·root·writer 관측)가 5 s 예산을 함께 쓴다. 느린 러너나 CPU 포화(로컬 AI 추론)에서 이 예산이 소진될 수 있다(root 진단 §1.4, 추론).
- **main은 full verify 뒤에 기한을 계산하고 U2는 verify 전에 계산한다**(root 진단 §1.5, 참고). 이번 범위에서 바꾸지 않는다.
- **절전·재개 때 monotonic 경과로 진행 중 등록이 만료될 가능성**은 미검증 추론이다.
- **(B) hang의 완전 배제는 빈 로그만으로 불가능하다.** 하네스 진단(faulthandler)이 다음 발생 때 구별해 준다.

## 6. root 확인 요청

1. **F2 상한을 넘었을 때:** (a) 별도 닫힌 code `REGISTRATION_PUBLICATION_STALLED`로 실패하고 fence를 남긴다(권장) / (b) 진단만 남기고 계속 기다린다. 상한 값은 60 s를 제안한다(root 진단 30~60 s).
2. **진단 형식:** RAM 고리 32건 + 5 s 이상 또는 stalled일 때 warning 1줄(경로·ID·비밀 0). 시험은 고리로 판정한다.
3. **문서 이관:** lock-order 감사와 U23 행을 boundary 문서와 g04 사례 문서에 옮기는 일을 U2 문서 단위(p9 r5)와 맞출지, 이 단위 후보에 문서 2개를 넣을지
4. **행 배치:** 녹음·recovery 수준 3행을 `test_append_fencing.py`에 둔다(파일 집합 안, 새 파일 0)
