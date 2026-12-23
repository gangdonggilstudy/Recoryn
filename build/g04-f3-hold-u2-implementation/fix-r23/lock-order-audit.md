# FIX-R23 lock-order 감사 — F2(COMMIT 반환 뒤 root 재획득) 안전성

- **판정 근거:** decision-r24 `803a0e56…` lock-order 조항. 구현 전에 쓰고 검토 증거로 쓴다. 반례가 하나라도 있으면 구현을 멈추고 root에 보고한다(F2 상한으로 덮지 않음).
- **작성:** rcy-claude-pa(U2 구현 작성자). 방법은 코드 판독이다(R22 후보 = fix-r23 후보 시작본, 줄 번호는 R22). 시험 실행은 0이다.
- **결론:** **반례 0.** 아래 명제는 동적 증명이 아니라 코드의 입구 guard에 근거한 구조적 논증이다. 동적 확인은 U23-L1(상한 행), U23-V4a·V4b(실제 경합 뒤 성공), 기존 U2 모듈 회귀가 맡는다.

## 1. 명제

> F2 지점(register bound, `commit_returned` 뒤 `_without_root` 종료·`_sql_root()` 재진입)에서 sealer가 root를 기다리는 동안, root를 쥔 어떤 thread도 sealer가 그때 쥔 자원을 기다리지 않는다.

이 명제가 서면 sealer의 root 대기는 다른 holder가 root를 놓을 때 끝난다. 교착은 없고, holder의 처리 시간만큼만 늘어난다. F2의 60 s 상한은 이 논증 밖의 이상(예: holder 자신의 무한 I/O 정체)을 드러내는 안전망이다.

## 2. F2 지점에서 sealer가 쥐고 있는 것

| 자원 | 근거 |
|---|---|
| coordinator D permit(활성 요청 1개, GRANTED) | `_register_chunk`의 `queue.request(..., deadline=...)`(`library.py:2862`)와 `_sql_reservation_impl`의 `queue.acquire`(`:5919`). `try_acquire`의 `self._active is not None → False`(`_library_db.py:315` 부근)로 활성은 하나뿐이다 |
| H 임대(`_sql_h`)·K 임대(세션 gate) | `_sql_reservation_impl` `:5924-5928`(`h.try_acquire`, `k.try_acquire`), `coordinator.push`(`_library_db.py:336-345`) |
| W 연결 loan(C) | `owner.try_borrow(lane, request)`(`library.py:5930`) |
| thread-local 표지: `_sql_bounds`, `_sql_current`, `_sql_capture` | `library.py:5735-5755, 6176-6185`. 잠금이 아니다 |
| ChunkWriter 잠금 | **없다.** `hold()`·`unhold()`는 `_writers_lock` 안에서 표지만 바꾸고 바로 놓는다(`chunks.py:545-556`). 등록은 `_operation_lock` 밖에서 돈다(seal loop `recording.py:807-818`: `seal()`이 끝난 뒤 `register_chunk`) |
| `_sql_gates_lock` | **없다.** `_sql_gate()` 안에서 dict `setdefault` 동안만 쥔다(`library.py:5843-5859`) |
| SQLite 쓰기 잠금 | **없다**(COMMIT이 이미 반환됨). COMMIT 전 지점은 F2 대상이 아니다 |

## 3. 자원별 입구 guard: root 보유자가 기다릴 수 없음

| 자원 | 얻는 입구 | guard | 결과 |
|---|---|---|---|
| D permit | `_WriteCoordinator.request`·`try_acquire`·`acquire`·`push`·`pop`·`start_transaction` 등 | 각 메서드 첫 줄 `self._outside()`(`_library_db.py:250, 302, 331, 337, 367, 393, 399, 412`). `_outside` = `Library._sql_outside`(`library.py:407, 414`). root 보유면 `StateConflict("ROOT_SQL_REENTRY")`(`:5718-5720`) | root 보유자는 D를 기다리지 못하고 즉시 실패한다 |
| H·K 임대 | `_RankGate.try_acquire` | `self._mutex.acquire(blocking=False)`(`_library_db.py:520`) + `coordinator.push` → `_outside()` | 기다리지 않는다(try-only). root 보유면 실패한다 |
| 연결 loan | `try_borrow`, `borrow` | `slot.mutex.acquire(blocking=False)` → None(`_library_db.py:984`). `borrow`는 None이면 `CONNECTION_TRY_FAILED`(`:1027-1030`) | 기다리지 않는다 |
| `_sql_gates_lock` | `_sql_gate()` 하나뿐(`library.py:5908`에서만 호출) | 호출자 `_sql_reservation_impl`의 첫 줄이 `self._sql_outside()`(`:5903`) | root 보유 중에는 얻지 않는다 |
| ChunkWriter `_writers_lock`·`_operation_lock` | `chunks.py` 여러 곳 | sealer는 F2 지점에서 둘 다 쥐지 않는다(§2) | 기다릴 대상이 없다. root → registry 순서(U2-D03)는 허용된 순서다 |

## 4. root를 쥐는 경로의 분류

| 분류 | 지점 | root 아래에서 기다리는 것 |
|---|---|---|
| Library 내부 `with self._mutex`, `_sql_root()` | `library.py` 52곳 | SQL은 `_sql_call` → `_without_root()`로 root를 놓고 실행한다(`:5812-5838`). section 진입은 root를 놓은 뒤 reservation을 한다(`:6053-6062`). 대기 호출(`_registration_wait` `:2910, :5411, :5973`)은 모두 section 종료 뒤나 reservation 재시도 루프(root 밖)다 |
| `_coordination.write_fence` | writer thread(`_coordination.py:254-320`) | root를 얻을 때까지 non-blocking spin(`:270-274`)이고, 얻은 뒤에는 generation과 journal 관측이다. sealer 자원을 기다리지 않는다 |
| main 코드 `root_mutex(library.root)` | `app/media.py:135, 146`, `ui/ai_bridge.py:1194` | `library.get_session`·`chunks`·`mkdir`. 공개 읽기는 `_sql_section`에서 root를 놓고 들어간다(위). 그래서 root를 쥔 채 lease를 기다리지 않는다 |
| content store 자체 mutex | `content/store.py:283` | root가 아닌 별도 RLock(대상 아님) |

- `library.py`와 `_coordination.py`에서 `.wait(`, `.join(`, `acquire(timeout`, 무인자 `acquire()`를 전수 grep했다. root 아래의 대기는 `_without_root` 종료 재획득(`:5802`, bound 없을 때)과 `_acquire_sql_root`의 timed acquire(`:5765`)뿐이다. 이것들이 root 자신을 얻는 대기다.

## 5. 남는 한계

- **동적 증명이 아니다.** 새 코드 경로가 guard를 우회하면 명제가 깨질 수 있다. U2 모듈 A~E 회귀와 U23 행이 동적 근거다.
- **holder의 처리 시간 자체는 줄이지 않는다.** root 아래의 file I/O·journal 검사가 느리면 sealer가 그만큼 기다린다. 60 s를 넘으면 `REGISTRATION_PUBLICATION_STALLED`로 드러난다.
- **COMMIT 전 지점은 이 감사의 대상이 아니다.** 그 지점은 계약대로 등록 기한을 쓰고, F1 뒤 BUSY origin=permit로 끝난다(DEF-U2-PRECOMMIT-BUDGET).
- 요약을 boundary 문서로 옮기는 일은 U2 문서 r6(p9)이 한다(decision-r24 §6-3).
