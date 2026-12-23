# U2P-R-14 초안 근거 — D08의 fence와 `_mark_interrupted` 순서

작성: rcy-claude-pa(w5:pA)가 띄운 하위 에이전트 B, 2026-12-23. **초안이다.**

- patch: `r14-tests.patch`. `tests/integration/test_management_commit_isolation.py`만 바꾼다(base LF `a41ae2b7…`). 제품 코드는 바꾸지 않는다.
- 출발점은 r11 notes §1과 같다.

## 1. 선행 fence의 제품 출처(코드 추적, R16 후보 줄 번호)

1. **fence를 게시하는 곳은 한 곳뿐이다.** `Library._sql_section`의 except 분기다(`library.py:6006–6011`). `session_id`가 있고 `state.view.commit_attempted`이면 `self._sql_fenced.add(session_id)`를 한다.
   - `src/recoryn` 전체에서 `_sql_fenced.add`를 부르는 곳은 이것 하나다(grep 확인).
   - 따라서 선행 fence는 "capture" 세션의 쓰기 section이 COMMIT을 시도한 뒤 예외로 끝났다는 뜻이다.
2. **D08 공개 subtrace 전에 그런 section이 될 수 있는 것.**
   - `register_chunk`는 아니다. 시험이 capture loan의 native 호출 0을 단언한다(`native_calls == []`). 그래서 COMMIT 시도가 없다.
   - `_mark_interrupted` → `transition`도 아니다. root를 blocking으로 다시 잡으므로 COMMIT 뒤 거부가 없다.
   - **남는 것은 writer 스레드의 health 쓰기다.**
     - 경로: `RecordingService._consume`(`recording.py:738`)이 queue.Empty(0.1 s)마다 `_checkpoint_health()`를 부른다(751). 블록마다도 부른다(761).
     - `_write_health_checkpoint`(571)는 1 s throttle(574)을 거친다.
     - `_health_call`(245)은 `_sql_bound_scope("health")`(`library.py:5653`) 안에서 실행된다.
     - 이 scope의 root 획득은 try-only다(`_acquire_sql_root` 5675).
     - native COMMIT이 돌아온 뒤 `_without_root`(5705)의 finally가 root를 다시 잡는다. 이때 다른 스레드가 root를 쥐고 있으면 `_defer_sql_bound`(5640)가 `_HealthDeferred`를 만든다. 예외가 `_sql_section`으로 올라가고 fence가 게시된다.
     - 결정 지연 marker(`_retry_defer_markers` → `defer_capture_health`)도 같은 경로다.
3. **fence가 marking보다 먼저면.**
   - sealer의 `_mark_interrupted`(294–299, 호출 827)와 writer의 `_mark_interrupted`(785)는 `_capture_session()`(162)으로 proof 값 RECORDING/1을 읽는다.
   - 이어 엄격 `transition`이 drained ACK를 기다리는 재조정을 요구한다. 그러나 워커가 아직 살아 있으므로 `StateConflict("SESSION_OPERATION_IN_PROGRESS")`로 거부된다. 호출자는 이 예외를 삼킨다(828–829, 786–791).
   - 그래서 INTERRUPTED가 commit되지 않는다. 이후 다시 표시하는 경로는 이 시나리오에 없다.
4. **충돌하는 root 보유자.**
   - 시험 주 스레드: `proof_deadline_subtrace`의 `with library._mutex:`(R16 시험 177행)를 `wait(entered)` 직후에 잡는다.
   - 또는 sealer의 등록·marking 단계.
   - 아래 강제 실행은 첫째 경우를 강제했다. 그 결과 R16 실패 실행(`fix-r16/runs/b-new89-r1-crlf`)의 관측과 **완전히 같은 형태**가 재현됐다: 공개 subtrace fence stamp 1→2, 2→3, 3→4, 0→5, get_session RECORDING/1.
   - 실패 실행이 실제로 어느 보유자와 충돌했는지는 그 실행의 증거로 구분할 수 없다(추정: 주 스레드 경우가 유력). 기제(writer health COMMIT 직후의 try-only root 재획득 실패)는 확인했다.

**판단.** 두 결과는 모두 제품의 정당한 동작이다. 원본은 보존되고 녹음은 다시 시작되지 않는다. 어느 쪽이 나올지는 writer의 1 s 주기 checkpoint와 다른 스레드의 root 획득 사이의 경합이 정한다. 그래서 순서를 강제한 **두 행**으로 나누고, 행마다 손 기대값을 적었다.

marking이 거부된 뒤 제품이 INTERRUPTED 표시를 재시도해야 하는지는 제품 결정이다. root 소관이고, 이 초안은 제품을 바꾸지 않는다.

## 2. 초안 시험 구조

- `test_management_deadline[G04-HU2-D08]`(node ID 그대로)은 `proof_deadline_subtrace(..., 2, order=...)`를 두 번 실행한다. 순서는 `"mark-first"` → `"fence-first"`다.
- D01(`order=None`)은 이전과 같다.
- `_d08_order(library, recorder, order)`
  - 두 순서 모두 `_sql_fenced.add`와 `recorder._mark_interrupted`를 감싸 관측만 한다. 기록하는 것은 게시 스레드·purpose·stamp, marking 직전 fence, marking 결과다.
  - **mark-first**
    - writer가 chunk를 넘길 때(`_hand_off`, 이때 writer의 health 호출은 진행 중이 아니다) quiet로 들어간다.
    - 그 뒤 writer의 `_checkpoint_health`는 sealer의 `_mark_interrupted`가 돌아올 때까지 대기한다. 그 뒤에는 no-op이다(1 s throttle이 아직 지나지 않은 것과 같은 정당한 일정).
    - 그래서 등록·시험 root·marking 구간에 health 쓰기가 없다. fence가 생길 수 없다.
  - **fence-first**
    - sealer가 proof cut(cut 2)에서 기다리는 시점에 무장한다.
    - writer의 다음 주기 health COMMIT이 돌아오면 그 section을 붙잡는다. 시험이 root를 잡으면 놓는다.
    - 그러면 제품 자신의 try-only 재획득이 실패하고, 제품이 fence를 게시한다. 이것이 생산 경합을 강제한 것이다.
    - 처음에는 무장 없이 붙잡았다. 그러자 cut 2 이전의 checkpoint가 잡혀 sealer가 cut에 닿지 못했다(`dev-d08-lf` FAIL 보존). 그래서 cut 2 뒤에 무장한다.
- `_d08_order_facts`: 강제한 순서가 실제로 일어났는지 손 사실로 단언한다.
  - mark-first: capture fence 0건. sealer 첫 marking이 `fence_at_entry 0`이고 정상 반환.
  - fence-first: 첫 capture fence가 writer의 `_health_authority` section에서 marking 0건일 때 게시됨. 모든 marking이 fence > 0을 보고, 하나도 정상 반환하지 않음.
- `_public_fence_subtraces(..., order)`: 손 기대값을 순서별로 둔다.
  - get_session: mark-first `["INTERRUPTED", 2]`, fence-first `["RECORDING", 1]`.
  - 첫 공개 fence의 `stamp_before`: mark-first 0, fence-first > 0.
  - 나머지(chunks `[]`, create_session "Session already exists", list `["capture"]`, stamp 유지·삭제 규칙, drained ACK)는 두 순서 공통이고 바꾸지 않았다.
- `_global_fence_subtraces`는 mark-first 행에서만 돈다. R16에서 실제로 돌던 순서다. fence-first에서의 동작은 검증하지 않았다.
- 증거 파일 이름에 순서를 붙였다: `D08-order-<order>.json`, `D08-public-fence-subtraces-<order>.json`, `D08-append-fence-fallback-<order>.json`, `proof-2-<order>-observation.json`.

## 3. 확인 실행

| 실행 | 구성 | 결과 |
|---|---|---|
| `dev-d08-lf` | 초기 초안(fence-first 무장 없음) | FAIL. mark-first는 통과했다. fence-first는 cut 2 이전 checkpoint를 잡아 `wait(entered)` 15 s 초과. 보존 |
| `dev2-d08-lf` | 무장 수정 | PASS |
| `g-d01-d08-lf` | D01 + D08, LF | 2/2 PASS |
| `rep-d08-crlf-a/b/c` | D08, CRLF, 10+5+5 = **20회**(회마다 새 pytest 프로세스, 같은 tree) | **20/20 PASS** |
| `static-draft-lf` | ruff check·format | 통과 |

집계(`r14/d08-table.json`, `tools/d08_table.py`, dev 실행 포함 45행):
- **mark-first 23/23이 같은 형태다:** capture fence 없음, sealer marking `fence 0 → returned`, get_session INTERRUPTED/2, 공개 stamp (0,1),(1,2),(2,3),(0,4).
- **fence-first 22/22가 같은 형태다:** fence 1건(stamp 1, writer, `_health_authority`, marking 0건 전), sealer marking `fence 1 → StateConflict SESSION_OPERATION_IN_PROGRESS`, get_session RECORDING/1, 공개 stamp (1,2),(2,3),(3,4),(0,5).
  - 이 형태는 R16 실패 실행의 관측과 같다.
  - writer의 marking은 21회 없었고 1회 있었다(거부). writer가 `_writer_error`를 보기 전에 큐 EOF로 끝나는 경우가 있기 때문이다. 단언은 이 차이에 의존하지 않는다.
- mark-first에서는 sealer와 writer가 모두 marking했다. writer는 sealer 뒤에 parked였으므로 INTERRUPTED를 보고 no-op로 끝났다.

## 4. 남은 위험

- fence-first는 "시험 주 스레드의 root 획득"과의 충돌만 강제했다. sealer의 root 단계와의 충돌은 강제하지 않았다. 결과 형태는 같을 것으로 추정한다(같은 fence 기제와 같은 marking 거부).
- mark-first의 quiet는 writer의 주기 checkpoint를 한 번 미룬다(no-op). 제품의 health 기록 횟수가 원래 일정과 다를 수 있다. 이후 공개 subtrace의 health fence는 주 스레드의 `defer_capture_health`가 만들므로 영향이 없다(확인: 23회 같은 형태).
- D08 실행 시간이 약 +8 s 늘었다(행 2개). R16 CRLF D08 14.8 s → 초안 약 19–22 s.
- 제품이 거부된 marking을 다시 시도해야 하는지는 정하지 않았다(root 결정).
