# G15 / G-P15 청크 seal의 root mutex 보유 축소: 계약안과 경우의 수

- 배정: G15 / push G-P15, 계약 단계. 작성자는 w5:p7 Claude다. 독립 검토자는 C00이 정한다.
- 상태: **G-P15 push `90c6123`. G-P15b(§17, 독립 검토 S3 4건과 main CI 판정 정정) READY — 기준 HEAD `90c6123`, 독립 검토 전이다.** G-P15 본체는 PART1(`storage/chunks.py`·`app/recording.py`)과 PART2(`storage/library.py`·`storage/_coordination.py`)다. 신규 시험은 2개다. C00 결정(§15.3 (가), §11.6 수용)을 반영했다.
  - 결정은 §10.3·§12.4, 추가 범위는 §11에 있다.
  - PART1의 구현 반영은 §12, 실행 결과는 §13에 있다.
  - PART2의 구현 반영은 §14, 실행 결과는 §15에 있다.
- 기준: commit `8e09b62`(HEAD). 근거 코드는 모두 `git show HEAD:<path>`로 읽었다. 작업 트리에 섞여 있는 미완성 G-P05·G-P06 변경은 근거로 쓰지 않았다.
- 정본: [통합 계획](../implementation/v1-gap-plan.md) G-P15 행(S2), [G04 경우의 수](g04-unfinished-session-cases.md) §16, `tests/integration/test_unfinished_recovery.py::test_management_never_blocks_another_recording`.
- 아래 행 번호는 모두 HEAD 기준이다.

## 1. 요구와 위험

- 관측(C00 보고, G04 §16에 인용):
  - G-P04 정확한 tree 검증 중, 동시 부하에서 녹음 블록 거부 133~432개가 관측됐다.
  - 50ms 이상 root mutex를 보유한 기록은 모두 `recoryn-writer-rec` thread의 `_consume → seal → __exit__`였고, 0.9~1.9초였다.
  - 단독 실행에서는 유실 0이었다.
- G04 FIX5의 직접 재측정(§16.1)에서도 같은 양상이 나왔다.
  - 전체 root 최장은 부하 없는 반복에서도 1.0~1.2초였다.
  - 거부는 다른 세션의 무거운 관리 작업(확정 900묶음)이나 별도 pytest 부하와 겹칠 때만 났다(9~263블록).
- 위험 **S2**: 원본 손실이 아니라 수락 단계의 결정적 유실이다. 거부 블록은 건강 정보의 `QUEUE_DROP` gap으로 기록된다. 다만 사용자가 느끼는 녹음 품질 저하이고, 부하에 따라 재현된다.
  - 같은 root mutex를 GUI의 250ms 갱신도 쓴다(`ui/main.py` `_tick`의 `library.chunks`, `:831` 부근). 그래서 seal이 mutex를 잡는 동안 화면 갱신도 멈출 수 있다. 이번 계약에서 직접 측정하지는 않았다.

## 2. 직접 확인한 근거

### 2.1 코드 경로

| 위치 | 사실 |
| --- | --- |
| `capture/queue.py:43-58` | `offer`는 비차단이다. 블록 수나 바이트가 상한이면 새 블록을 버리고 False를 돌려준다 |
| `app/recording.py:177-222` `_consume` | **하나의 소비자 thread**가 모든 트랙의 append, 그리고 청크가 차면 `seal()`과 `register_chunk()`를 동기로 처리한다(`:194`, `:201`, `:204-205`). 그동안 큐를 비우지 않는다 |
| `storage/chunks.py:342-393` append | root mutex 안에서 `check_write_allowed`(매번 SQLite 읽기 연결), payload write+fsync, journal write+fsync를 한다 |
| `storage/chunks.py:395-437` seal | root mutex 안에서 순서대로: `check_write_allowed` → pcm·journal fsync → descriptor write+fsync → `abort()`(파일 닫기, `_pcm=None`) → **`scan_prefix(strict)` 전체 재검증** → mkdir → rename → **`verify_bundle` = 두 번째 전체 재검증** |
| `storage/chunks.py:43-47` | `has_active_writer`는 `_pcm is not None`일 때만 참이다. seal의 `abort()` 뒤에는 이미 거짓이다 |
| `storage/library.py:427-466` `register_chunk` | `verify_bundle`(세 번째 전체 재검증)은 mutex 밖이지만 소비자 thread에서 돈다. mutex 안의 겹침 검사는 `self.chunks()`로 그 세션의 **모든 이전 descriptor를 디코딩**한다(`:450-457`) |
| `storage/library.py:1043-1113` `delete_session` | 삭제 의도 기록과 판단(claim, `has_active_writer`, 활성 작업)은 root mutex 안이다. **트리 삭제는 mutex 밖**(`_session_operation`)이다 |
| `storage/_coordination.py:18-54` | 프로세스 안 root별 RLock 하나를 모든 세션·writer·Library가 공유한다. `check_write_allowed`는 journal 의도와 `deleted_sessions` 세대를 검사한다 |
| `app/recording.py:61-68` `is_live` | 입력 수락 중이거나 소비자 thread가 살아 있으면 참이다 |

### 2.2 직접 측정(계약 단계 probe, 저장소 미수정)

- HEAD의 `src`와 `pyproject.toml`을 `git archive`로 `%TEMP%\recoryn-g15-head-fb891b23e1cf488b8f4caf66f6903409`에 풀고, `PYTHONPATH`로 그 사본을 import해 실행했다.
- import 경로가 사본의 `chunks.py`인지 확인했다. 부하를 걸지 않은 개발 PC의 수치이며 상한이 아니다.

**probe 1: 기본 청크 하나(200블록 × 480프레임 = 96,000프레임), 5회**
- 파일: `C:\Users\gangd\AppData\Local\Temp\claude\e47d15555ed7cfa9\d9354f5a-75d0-44dc-8069-db32589569d1\scratchpad\g15probe\probe_seal_phases.py`, LF sha256 `d14cc8c5…2f27`
- 결과 sha256: `aa8884b3…10a1`

| 구간 | 5회 범위 | 중앙값 | 비고 |
| --- | --- | ---: | --- |
| append 200블록 | 0.378~0.445초 | 블록당 1.9ms | 그중 fsync 0.147~0.176초(블록당 2회) |
| seal 전체 | 0.434~0.655초 | 0.467초 | `scan_prefix` 합계 0.42~0.64초(직접 1회 + `verify_bundle` 안 1회), fsync 0.7~1.9ms |
| `register_chunk` | 0.205~0.325초 | 0.289초 | 거의 전부 `verify_bundle` |

해석:
- 소비자 thread는 2초 분량 오디오마다 약 1.1초를 쓴다(append 0.38 + seal 0.47 + register 0.29).
- seal의 root mutex 보유는 **fsync가 아니라 중복 재검증(CPU)**이 대부분이다.
- 부하로 CPU·디스크가 느려지면 소비자가 실시간을 따라가지 못하고, 큐(256블록 = 2.56초)가 넘친다.

**probe 2: 기존 청크 n개가 있을 때 다음 `register_chunk`의 root mutex 최장 보유**
- 파일: `…\g15probe\probe_register_scaling.py`, LF sha256 `6cf341f2…cf40b`
- 결과 sha256: `52df88c8…61a1`

| 기존 청크 n | 등록 전체 | root 최장 보유 |
| ---: | ---: | ---: |
| 0 | 4.3ms | 1.6ms |
| 900(30분) | 45.1ms | 42.4ms |
| 3,600(2시간) | 170.5ms | 167.9ms |

- 겹침 검사가 n에 선형이다. 2시간 녹음에서는 청크마다 mutex를 약 0.17초 잡는다.

### 2.3 C00 초안 방향의 검증

- **맞는 점:** 무거운 일을 root mutex 밖으로 빼야 한다. 그래야 관리 작업, 다른 세션, GUI 갱신이 writer를 기다리지 않는다(경합 문제).
- **바로잡을 점 1:** 긴 보유의 주성분은 fsync가 아니라 **같은 청크를 두세 번 다시 해시·파싱하는 검증**이다(probe 1).
- **바로잡을 점 2:** 블록 거부의 직접 원인은 **소비자 thread 자신이 seal·등록을 동기로 처리하며 큐를 비우지 못하는 시간**이다. mutex를 잡든 안 잡든 같은 thread가 같은 시간을 쓰면 거부는 그대로다. 그래서 mutex 축소만으로는 거부가 사라지지 않는다. 아래 계약은 다음 세 가지를 함께 다룬다.
  1. 검증 1회
  2. 소비자 밖 게시 pipeline
  3. mutex 축소

## 3. 권고 계약

### 3.1 불변식(바뀌지 않음)

- **I1 삭제 의도 뒤 새 게시 0:** 삭제 의도가 commit된 뒤에는 그 세션의 `tracks/`에 새 bundle이 생기지 않고, catalog에 새 행도 생기지 않는다.
- **I2 봉인 청크 유실 0:** seal이 성공을 돌려준 청크는 catalog에 등록되거나, 크래시라면 복구에서 채택된다. 예외는 사용자가 요청한 삭제가 끝난 경우뿐이다.
- **I3 원본 부활 0:** 삭제가 완료된 세션 디렉터리를 writer·복구·확정이 다시 만들지 않는다.
- **I4 크래시 복구 가능성:** 아래 §5의 모든 지점에서 프로세스가 죽어도, 복구가 손계산한 prefix를 정확히 채택한다. 중복 frame도 없다.
- **I5 내구성 의미 불변:** append마다 payload와 journal을 fsync하는 현재 순서와 횟수를 유지한다. 전원 장애·디스크 캐시 내구성은 주장하지 않는다(기존과 같음).
- **I6 G-P04 claim 의미 불변:** live 세션의 복구·확정은 `SESSION_LIVE`로 거부한다. 관리 작업은 녹음 writer를 기다리게 하지 않는다.

### 3.2 seal을 준비와 게시로 나눔(`storage/chunks.py`)

- **writer 상태:** OPEN → SEALING → PUBLISHED, 실패하면 ABORTED.
  - `has_active_writer`는 **OPEN 또는 SEALING**이면 참이다.
  - 지금처럼 파일을 닫는 순간(`_pcm=None`) 비활성으로 보이지 않게 한다. seal이 mutex 밖에서 검증하는 동안 `delete_session`이 "활성 writer 없음"으로 판단해 staging을 지우는 것을 막기 위해서다.
- **준비 단계(mutex 밖, writer 전용 staging만 다룸):**
  - pcm·journal 마지막 fsync, descriptor 작성+fsync, 파일 닫기
  - **`scan_prefix(strict)` 1회**로 staging을 검증하고, writer가 누적한 descriptor와 같은지 비교한다
  - 최종 경로에서 할 위치 검사(`relative_path`의 마지막 6요소)도 미리 계산한다
- **게시 단계(root mutex 안, 짧게):**
  - `check_write_allowed`(I1) → 대상 상위 디렉터리 mkdir → 대상 부재 확인 → rename
  - 게시 뒤 `verify_bundle`은 하지 않는다. rename은 바이트를 바꾸지 않고, 준비 단계에서 같은 검사를 이미 했다.
  - 결과로 **`SealedChunk`**(descriptor + 이 프로세스의 writer가 검증했다는 내부 capability)를 돌려준다.
- **실패 처리:**
  - 준비 단계 검증이 실패하면 게시하지 않는다. ABORTED, staging 보존, 예외를 올린다.
  - 게시 단계에서 의도가 있으면 rename하지 않는다. ABORTED, staging 보존, `StateConflict`를 올린다.
- **SEALING에서 PUBLISHED로 바뀌는 시점:** 게시를 넘어 **catalog 등록 완료 시점까지** writer를 활성으로 본다(§3.3). 그동안의 삭제는 `DELETE_PENDING(ACTIVE_READER_OR_WRITER)`로 미뤄진다.
- **append(선택 항목 §10-4):** check+write는 mutex 안에 그대로 둔다(I1). fsync만 mutex 밖으로 뺀다. 순서는 payload write(안) → fsync(밖) → journal write(안) → fsync(밖)다.

### 3.3 등록(`storage/library.py`, **G-P05 push 뒤**)

- **녹음 경로:** `register_chunk`가 `SealedChunk`를 받으면 전체 재검증을 생략한다. 대신 mutex 밖에서 값싼 동일성 검사를 한다(descriptor.json 바이트, 파일 크기).
  - 공개 `register_chunk(descriptor)`의 의미는 그대로다. 외부 descriptor와 복구 채택은 지금처럼 `verify_bundle`을 거친다.
- **mutex 안:** claim·`_live`(I1) 검사, 같은 ID 충돌 검사, **겹침 검사를 같은 (트랙, epoch)의 인접 범위만 보도록 축소**(§10-3), insert·commit.
  - 겹침 검사 축소의 후보: SQLite JSON1 질의 또는 (session, track, epoch)별 마지막 sequence 조회. probe 2의 선형 증가를 상수 또는 로그 시간으로 줄인다.
- 등록이 끝나면 writer를 PUBLISHED로 바꾼다(삭제가 이제 진행 가능해진다).

### 3.4 소비자 밖 게시 pipeline(`app/recording.py`)

- 청크가 기준에 도달하면 소비자는 그 writer를 **분리**해, 서비스당 하나인 **sealer thread**의 제한 FIFO에 넘긴다. 용량은 §10-5로 정하며, 기본 제안은 청크 4개(8초)다.
- 소비자는 즉시 다음 블록을 위한 새 writer를 연다. 분리된 writer는 소비자가 더 만지지 않는다.
- sealer는 FIFO 순서로 준비 → 게시 → 등록을 한다. 그래서 같은 (트랙, epoch)의 등록 순서가 seal 순서와 같다.
- **backpressure:** FIFO가 가득 차면 소비자는 공간이 날 때까지 기다린다. 그동안 큐 초과는 지금처럼 `QUEUE_DROP`으로 기록된다. 메모리는 제한된 채로 남는다.
- **`is_live()`:** 수락 중 OR 소비자 thread 생존 OR **sealer thread 생존 또는 FIFO 비어 있지 않음**. 등록되지 않은 청크가 있는 동안 복구·확정은 `SESSION_LIVE`로 거부된다(I6).
- **`_drain`:** 큐를 닫고, 소비자가 남은 writer를 FIFO에 넣은 뒤, sealer가 FIFO를 모두 처리할 때까지 기다린다. 시간 초과 의미는 기존 `WRITER_ACK_PENDING`을 sealer까지 넓힌다. 건강 기록과 FINALIZING은 그 뒤에만 한다.
- **오류:** sealer 오류는 `_writer_error`로 소비자에게 전달한다. 수락을 멈추고, FIFO에 남은 writer와 열린 writer는 abort한다(staging 보존). 상태는 INTERRUPTED다. 지금의 실패 의미와 같다.

### 3.5 바꾸지 않는 것

- 삭제 journal·tombstone·`deleted_sessions` 형식, G-P05의 삭제 대기 목록과 재시도, G-P04의 claim·inventory·확정 API, UI·CLI는 바꾸지 않는다.
- 공개 `ChunkWriter.seal()`의 반환 타입은 `ChunkDescriptor` 호환을 유지한다. 기존 직접 호출자(시험과 `test_process_crash.py`의 자식 script)가 그대로 동작해야 한다.

## 4. 경우의 수

### 4.1 차원과 동치류

| 차원 | 동치류 | 크기 |
| --- | --- | ---: |
| P: seal 위치 | V(mutex 밖 검증 중) / P(게시: 의도 검사+rename) / G(등록 commit) | 3 |
| X: 경쟁자 | 같은 세션 삭제 / 같은 세션 확정 / 같은 세션 복구 / 다른 세션 관리(목록·확정·복구) / 같은 세션 다른 트랙 append / seal 검증 실패(abort) | 6 |
| C: 크래시 지점 | §5의 C1~C7 | 7 |
| L: 주입 지연 | seal 준비 단계 {0, 0.2, 1.0, 3.0초} × append fsync {0, 5ms} | 8 |
| N: 기존 청크 수 | {0, 900, 3,600} | 3 |
| W: writer 상태 × 동작 | {OPEN, SEALING, PUBLISHED, ABORTED} × {append, seal, abort, has_active} | 16 |

### 4.2 분모

| 집합 | 정의 | 분모 |
| --- | --- | ---: |
| HB1 seal ∥ 삭제 | 사슬 V<P<G와 단일 사건 D의 linear extension 4개(D<V, V<D<P, P<D<G, G<D) | 4 |
| HB2 seal ∥ 같은 세션 확정 | 같은 4위치 | 4 |
| HB3 seal ∥ 같은 세션 복구 | 같은 4위치 | 4 |
| HB4 seal ∥ 다른 세션 관리 | 관리 3종 × seal 위치 3(V, P, G) | 9 |
| HB5 같은 세션 다른 트랙 append | 트랙 A seal 중 트랙 B append의 위치 3(P 전, P와 G 사이, G 뒤) | 3 |
| HB6 검증 실패 abort ∥ 삭제 | abort 사슬(V 실패 → ABORTED)과 D의 위치 4 | 4 |
| CRASH | C1~C7, 자식 프로세스 kill | 7 |
| LAT | L 8행 | 8 |
| REG | N 3행 | 3 |
| UNIT | W 16 + 검증 1회 계수 1 + 손상 staging 3(비트 뒤집기, 잘린 journal, 기록 없는 PCM 꼬리) + fsync 횟수 불변 1 | 21 |
| **합계** | | **67** |

- 무제약 P×X×C×L×N = 3×6×7×8×3 = 3,024다. 이를 합하지 않고 위처럼 나눈 근거는 다음과 같다.
  - 크래시(C)는 경쟁(X)이 없는 한 프로세스의 지점이다.
  - 지연(L)과 청크 수(N)는 측정 축이며, 결과 판정(I1~I6)이 지연에 따라 달라지지 않는다는 것이 이 계약의 주장이다.
  - 그래서 생략한 교차 조합은 **독립성 가정에 기댄 미검증 조합**으로 남긴다. 독립 검토 대상이다.
- HB의 순서는 sealer thread에 넣은 hook(Event로 V·P·G 직전과 직후에 멈춤)으로 강제한다. 긴 sleep에 기대지 않는다.

### 4.3 독립 oracle(손으로 쓴 기대)

| 집합 | 기대 |
| --- | --- |
| HB1 | D<V·V<D<P: P가 의도를 보고 거부한다. `tracks/`에 새 bundle 0, catalog 새 행 0. 삭제는 그동안 `DELETE_PENDING(ACTIVE_READER_OR_WRITER)`이고, writer 정지 뒤 재시도하면 `DELETED_LOCAL`이다. P<D<G: bundle은 의도 전에 게시됐다. D는 활성 writer 때문에 미뤄지고, G가 `_live`로 거부돼 catalog 새 행 0이다. 재시도 뒤 디렉터리가 없다. G<D: 정상 등록 뒤 삭제한다. **네 순서 모두 최종 디렉터리 부재, tombstone 유지, 이후 복구가 세션을 다시 만들지 않는다(I3)** |
| HB2·HB3 | 네 위치 모두 `SESSION_LIVE`. 상태·파일 불변. 녹음은 계속되고 정지가 성공한다 |
| HB4 | 관리 작업 결과가 손계산과 같다(G04 PERF와 같은 기대). 관리 thread의 root 최장 보유 <50ms, writer의 root 최장 보유 <50ms |
| HB5 | 두 트랙 모두 손계산 frame 전체가 등록되고, 겹침 오류는 0 |
| HB6 | 검증 실패 청크는 게시 0, 등록 0, staging 보존. writer 오류로 INTERRUPTED. 복구는 검증된 prefix만 채택한다. 삭제는 재시도 뒤 완료된다 |
| CRASH | 손계산 prefix frame 수 = 복구 뒤 등록 frame 합. 원본 바이트 불변(hashlib 직접 계산), 재복구 멱등, 중복 0 |
| LAT | (a) writer thread의 root 최장 보유 <50ms(8행 모두). (b) 구조 검사: `seal`·`register_chunk`가 **소비자 thread에서 한 번도 호출되지 않음**(8행 모두). (c) 거부 블록 수는 기록한다. seal 지연 ≤1.0초이고 append fsync 지연 0인 3행에서는 0을 assert한다. 3.0초 행은 FIFO 상한 이하 유지만 assert한다. append fsync 5ms 행은 측정만 한다(§9) |
| REG | n=900·3,600에서도 등록의 root 최장 보유 <50ms(§10-3 승인 시). 미승인이면 측정만 하고 §9 한계에 둔다 |
| UNIT | W 표는 손으로 쓴다: OPEN은 append·seal·abort 허용, SEALING은 append 거부·abort 허용·active 참, PUBLISHED·ABORTED는 모두 거부·active 거짓. seal 1회당 `scan_prefix` 호출 1, 게시 뒤 `verify_bundle` 0. 손상 staging 3종은 게시 0. append당 fsync 2, seal당 descriptor fsync 1(I5) |

- 기대값은 구현의 상태 함수나 검증 함수를 import해 만들지 않는다. frame 수와 바이트는 시험의 합성 블록에서 손으로 계산한다.

## 5. 크래시 checkpoint

자식 프로세스는 READY 표식을 원자 게시(임시 파일 + `os.replace`)하고 멈춘다. 부모는 그 뒤 kill한다(G04 K 사슬과 같은 방식).

| ID | 지점 | 손계산 결과 |
| --- | --- | --- |
| C1 | append payload fsync 뒤, journal write 전 | journal 기록 수만큼만 채택한다(기존 K1과 같음) |
| C2 | 청크가 FIFO에 분리됐고 아직 준비 전 | staging 전체를 복구로 채택한다(`recovered-…`) |
| C3 | descriptor 작성+fsync 뒤, 검증 전 | C2와 같다(descriptor가 있는 staging도 살린다) |
| C4 | 검증 뒤, 게시 mutex 진입 전 | C2와 같다 |
| C5 | rename 뒤, 등록 전 | 고아 bundle로 채택한다(기존 K3) |
| C6 | 등록 commit 뒤 | catalog 그대로다(기존 K4) |
| C7 | 청크 n은 SEALING, 청크 n+1은 OPEN | 두 staging 모두 채택한다. sequence 범위가 서로 겹치지 않는다 |

## 6. 기존 시험과의 관계

| 기존 node | 관계 |
| --- | --- |
| `tests/integration/test_process_crash.py::test_actual_process_kill_preserves_exact_prefix[4 phase]` | 직접 `ChunkWriter`를 쓰는 기존 4지점. 공개 seal 호환이 유지되면 그대로 통과해야 한다. C1·C5·C6과 같은 의미 |
| `tests/integration/test_unfinished_recovery.py::test_management_never_blocks_another_recording[3]` | 관리 보유 <50ms를 이미 assert한다. 이번 단위 뒤에는 writer 최장 보유도 함께 출력되며, LAT에서 writer 보유를 따로 assert한다. 이 node의 거부 블록 수는 계속 측정값이다 |
| `…::test_f3_claim_competitors` 등 G-P04 claim 시험 | I6 회귀 |
| `tests/unit/test_storage.py`의 seal·삭제 계열(`test_p11_late_writer_is_fenced_after_delete`, `test_delete_and_recover_do_not_race_live_writer`, `test_storage_faults_preserve_verified_prefix`, `test_short_write_and_failed_atomic_replace_preserve_old_result`) | I1·I2·I4 회귀. 특히 삭제 뒤 늦은 writer 차단 의미를 유지한다 |
| `tests/integration/test_storage_integrity.py`, `tests/property/test_pcm_storage_oracle.py` | 원본 바이트·prefix oracle 회귀 |
| `tests/integration/test_app_service.py`, `tests/e2e/test_recording_control.py` | 저장 실패 뒤 INTERRUPTED와 복구, rotation 실패. pipeline 오류 전달이 같은 의미인지 확인한다 |

- 기존 시험 파일은 수정하지 않는 것을 원칙으로 한다. 기존 시험이 내부 구현(seal 안의 `verify_bundle` 호출 등)을 직접 가정해 실패하면, 그 실패를 근거로 C00에 재배정을 요청한다.

## 7. mutation 계획

구현 뒤 OS TEMP 사본(`pyproject.toml`, `src`, `tests` 함께)에서 하나씩 적용한다. sentinel로 사본 import를 확인하고, 하위 프로세스의 `PYTHONPATH`도 사본 `src`로 둔다.

| ID | 변이 | 잡아야 할 assertion |
| --- | --- | --- |
| MU1 | 게시 단계의 `check_write_allowed` 제거(검사 없이 rename) | HB1 D<V·V<D<P의 새 bundle 0 |
| MU2 | 파일을 닫는 순간 비활성으로 표시(지금처럼) | HB1 V<D<P에서 삭제가 `DELETE_PENDING`이 아니라 즉시 제거를 시도 |
| MU3 | 준비 단계 검증 생략 | UNIT 손상 staging 3행의 게시 0 |
| MU4 | 등록의 mutex 안 `_live` 재검사 생략 | HB1 P<D<G의 catalog 새 행 0 |
| MU5 | `_drain`이 sealer FIFO를 기다리지 않음 | 정지 뒤 확정 목록 frame 수(LAT 0행, HB5) |
| MU6 | `is_live`가 sealer FIFO를 보지 않음 | HB2·HB3의 `SESSION_LIVE` |
| MU7 | 준비 단계 검증을 다시 mutex 안으로 | LAT 0.2·1.0·3.0초 행의 writer 보유 <50ms |
| MU8 | 겹침 검사를 마지막 청크 하나와만 비교(축소 구현 결함) | UNIT에 추가할 의도적 겹침 행(같은 트랙·epoch의 이전 청크와 겹침) |

## 8. 측정 방법

- **root 보유 계측:** G04 PERF 시험의 `RootHoldMeter`와 같은 방식이다. 최외곽 보유만 thread별로 기록하고 대기 시간은 제외한다. 새 시험 파일에 작게 다시 쓰며 G04 시험을 import하지 않는다.
- **결정적 부하(LAT):**
  - `chunks.sync`와 준비 단계 검증 함수에 지연을 주입해 CPU·디스크가 느린 상황을 흉내 낸다.
  - 생산자는 100블록/초로 정해진 수(예: 600블록)를 제출한다.
  - 기록 항목: writer와 관리 thread별 최장 보유, 50ms 이상 보유 목록, 소비자 thread에서의 seal·등록 호출 수, 거부 블록, FIFO 최대 길이, 등록 frame 합.
- **실부하(보고만):** G04 PERF 3행을 별도 pytest 부하와 동시에 실행해, 구현 전후의 writer 최장 보유와 거부 블록을 비교 기록한다. 환경 의존이므로 assert하지 않는다.
- **청크 수 확장(REG):** probe 2와 같은 일괄 catalog fixture로 n=0·900·3,600에서 다음 등록의 mutex 보유를 잰다.
- 모든 실행은 `-p no:cacheprovider`, OS TEMP의 고유 basetemp, offscreen, `-W error::ResourceWarning`을 쓴다.

## 9. 미검증 한계

- 전원 장애, OS 크래시, 디스크 쓰기 캐시의 내구성은 주장하지 않는다. fsync 순서·횟수를 유지할 뿐이다(I5).
- **append당 fsync 2회가 정하는 처리량 한계:** fsync 지연이 블록 간격의 절반(10ms 블록이면 5ms)을 넘으면, pipeline이 있어도 소비자가 실시간을 따라가지 못한다. 이를 고치려면 fsync 묶음(group commit) 같은 **내구성 단위 변경**이 필요하다. 이 단위에서 하지 않고 §10-6의 결정 대상으로 둔다.
- 실장비 캡처의 실제 블록 간격과 장치 버퍼, CI 부하별 거부 수, 3,600청크를 넘는 세션은 검증하지 않는다.
- 다중 프로세스는 Library OS 잠금이 막으므로 범위 밖이다.
- GUI 갱신 정지(§1)는 원인으로 추정할 뿐이다. 이번 계약에서 직접 측정하지 않았다.

## 10. C00 결정 요청

1. **범위:** 권장은 §3 전체다(검증 1회 + 준비·게시 분리와 mutex 축소 + 소비자 밖 sealer pipeline). C00 초안처럼 mutex 축소만 하면 경합(관리, 다른 세션, GUI)은 줄지만, 소비자 thread의 동기 처리 시간이 남아 부하 시 블록 거부가 계속된다(§2.3).
2. **`SealedChunk` 경로로 등록 재검증 생략:** 공개 `register_chunk` 의미는 유지하고, 녹음 경로만 프로세스 안 capability로 재검증을 건너뛴다. `storage/library.py`를 바꾸므로 **G-P05 push 뒤**에 한다.
3. **겹침 검사 축소:** probe 2의 선형 증가(2시간에 0.17초)를 이 단위에서 고칠지, 별도 단위로 둘지. 권장은 이 단위다. 녹음 중 등록마다 mutex를 잡는 같은 원인이기 때문이다.
4. **append의 fsync를 mutex 밖으로:** check+write는 안에 두어 I1을 지킨다. 포함할지, LAT 측정 뒤로 미룰지.
5. **sealer FIFO 용량과 backpressure:** 기본 제안은 청크 4개다. 가득 차면 소비자가 기다리고, 큐 초과는 `QUEUE_DROP`으로 기록한다.
6. **fsync 묶음(내구성 단위 변경):** 이 단위에서 제외하고, LAT의 append fsync 행 결과를 보고 별도 결정한다.

### 10.1 구현 쓰기 범위(승인 요청)

| 파일 | 변경 | 순서 |
| --- | --- | --- |
| `src/recoryn/storage/chunks.py` | writer 상태, 준비·게시 분리, `SealedChunk`, (선택) append fsync 위치 | 즉시 가능 |
| `src/recoryn/app/recording.py` | sealer pipeline, `is_live`, `_drain`, 오류 전달 | 즉시 가능(G-P05·G-P06 범위 밖임을 착수 때 다시 확인) |
| `src/recoryn/storage/library.py` | `SealedChunk` 등록 경로, 겹침 검사 축소 | **G-P05 push 뒤** |
| `src/recoryn/storage/_coordination.py` | append 판정이 열린 Library의 색인을 쓰는 등록부(§12.4 (1), C00 추가 승인) | G-P05 push 뒤 |
| `tests/unit/test_seal_phases.py`(신규) | UNIT 21 | — |
| `tests/integration/test_seal_mutex.py`(신규) | HB 28, CRASH 7, LAT 8, REG 3 | — |
| `docs/testing/g15-seal-mutex-cases.md` | 이 문서(결과 갱신) | — |

- 쓰지 않는 파일: `ui/main.py`, `cli.py`, `app/ai.py`, security·providers·adapters·`ui/privacy.py`·`ui/ai_bridge.py`(G-P06), 기존 시험 파일. `storage/_coordination.py`는 처음에 이 목록에 있었으나 C00이 PART2 범위로 추가 승인했다.
- 기존 시험이 내부 구현 가정 때문에 실패하면, 실제 실패를 근거로 먼저 재배정을 요청한다.

### 10.2 대안과 기각 사유

| 대안 | 기각 사유 |
| --- | --- |
| mutex 축소만(C00 초안) | 경합은 줄지만 소비자 동기 처리(약 1.1초/2초)가 남아 거부의 직접 원인을 못 없앤다 |
| 검증 완전 생략(writer가 계산한 해시를 신뢰) | 설계의 "writer drain과 청크 검증" 단계를 없앤다. 디스크에서 다시 읽어 확인하는 유일한 검사다 |
| 캡처 큐만 키우기(예: 10초) | 정지를 가릴 뿐 경합을 못 고친다. 메모리 상한(16MB) 설계와 충돌한다. 보조 수단으로는 별도 결정 가능하다 |
| fsync 묶음 | 내구성 단위를 바꾼다. 측정상 seal의 fsync는 1~2ms이고 append fsync는 블록당 약 0.75ms라 주원인이 아니다. §10-6 |
| 세션별 mutex로 root mutex 대체 | 삭제 journal·tombstone이 root 단위라 조정 구조 전체를 다시 설계해야 한다. 이 단위 범위를 넘는다 |

### 10.3 C00 결정(승인)

1. 범위: §3 전체 승인.
2. `SealedChunk`로 등록 재검증 생략: 승인. 조건은 다음과 같다.
   - capability는 `chunks.py`의 sealer만 만들 수 있는 프로세스 안 객체여야 한다. descriptor나 공개 데이터만으로 위조할 수 없어야 한다.
   - mutex 밖의 값싼 동일성 검사(descriptor.json 바이트·크기)는 유지한다.
   - 공개 `register_chunk`와 복구 채택은 지금처럼 `verify_bundle`을 거친다.
3. 겹침 검사 축소: 이 단위에 포함.
4. append fsync를 mutex 밖으로: 기본은 지금처럼 안에 둔다. LAT 측정으로 효과와 I1 증명을 보고한 뒤 C00이 따로 결정한다.
5. sealer FIFO 용량 4, 가득 차면 소비자 대기와 `QUEUE_DROP` 기록: 승인.
6. fsync 묶음: 이 단위에서 제외.
7. 추가 범위: `_deletion_intents()`의 root mutex 아래 journal 전체 읽기를 포함한다(§11).

순서: `storage/library.py` 변경(§3.3, §11)은 G-P05 push 뒤 C00 신호를 받고 시작한다. 시험과 mutation은 `git archive HEAD` 격리 사본에 G-P15 파일만 덮어써서 실행한다.

## 11. 추가 범위(삭제 의도 색인, C00 결정 7)

### 11.1 문제와 근거

- `storage/library.py:206-227`(HEAD) `_deletion_intents()`는 root mutex 아래에서 두 가지를 매번 한다.
  - `deleted_sessions` 전체 행을 읽는다.
  - `deletion-journal/`의 **모든 JSON을 읽어 schema·identifier·세대를 검증**한다.
- 이를 부르는 곳: `_live`(`register_chunk`, `get_session`, `create_session`, `register_live_owner` 등), `list_sessions`, 복구·삭제·inventory·claim admission.
- tombstone journal은 영구 보존되므로 비용이 삭제 기록 수 N에 비례해 계속 커진다.
  - C00 전달: G-P05 구현자가 삭제 기록 400건에서 `create_session` 등의 보유를 최대 2.6초로 관측했고, writer의 `register_chunk`도 길어졌다.
  - **G-P05 독립 검토자의 측정**(`docs/reviews/g05-pending-deletion-review.md`의 G05R-02, LF sha256 `b49ac4582f3b84b1…`, C00 전달로 인용, 이 문서의 직접 측정 아님):
    - HEAD 2933573과 G-P05를 번갈아 측정했고 두 값이 같았다. 따라서 기존 결함(S1)이다.
    - 같은 journal 전체 읽기가 writer `register_chunk`에서 청크당 3회, GUI `_tick`의 `chunks()`에서 250ms마다 반복된다.
    - 1트랙 실시간 12초(576,000프레임) 기준 거부 블록/유실 프레임:

      | 조건 | 거부 블록 | 유실 프레임 |
      | --- | ---: | ---: |
      | 완료 삭제 0·100·200건 | 0 | 0 |
      | writer만, 1000건 | 344 | 165,120 |
      | UI tick 포함, 400건 | 543 | 260,640 |
      | UI tick 포함, 1000건 | 923 | 443,040 |

    - 이 PC의 임계는 200~400건 사이다.
    - 관찰 O1: 2트랙 녹음은 tombstone 0건에서도 HEAD에서 378,240프레임이 유실됐다. writer 처리량(§3 pipeline 범위)일 가능성이 있어 PART1 LAT에 2트랙 행을 더했다(§12.2).
- 녹음 중 청크 등록마다 같은 root mutex를 잡는 같은 원인이라 G-P15에 포함한다.

### 11.2 설계(권고)

- **색인:** Library가 메모리 색인 `_intent_index`(journal의 유효한 의도 세션 집합)와 journal 디렉터리 stamp(`st_mtime_ns`, 항목 수)를 가진다.
  - 열 때 한 번 journal 전체를 지금과 같은 규칙으로 검증해 만든다. 생성자 안이라 다른 thread가 기다리지 않는다.
  - 검증이 실패하면(`.tmp`, 미인식 항목, 손상 JSON, journal 부재) 색인을 "무효"로 둔다. 그러면 모든 의도 질의가 지금처럼 매번 `ValidationError`로 실패하고(fail closed), 그때만 매번 재검증한다. 열기 자체는 지금처럼 성공한다(UI 시작 의미 불변).
- **mutex 안 질의(O(1)에 가깝게):**
  - journal 디렉터리 `os.stat` 한 번으로 stamp를 비교한다.
  - stamp가 같으면 `sid in _intent_index` 또는 `deleted_sessions` PK 조회(`WHERE session_id=?`)로 판정한다. DB 행과의 합집합 의미는 그대로다(journal이 사라진 DB-only 기록도 의도로 본다).
  - stamp가 다르면(이 프로세스의 삭제 경로가 아닌 외부 변경) 전체를 재검증해 색인을 다시 만든다. 드문 경로이며 그 보유 시간은 따로 측정한다.
- **삭제 경로:** `delete_session`은 mutex 안에서 의도 파일을 원자 기록한 직후, 색인에 sid를 넣고 stamp를 갱신한다. I1을 위해 같은 mutex 구간에서 한다. 이후 모든 `_live`·`register_chunk`·`check_write_allowed`가 즉시 의도를 본다.
- **전체 집합이 필요한 호출**(`list_sessions`, inventory): 색인 ∪ `deleted_sessions` 전체 행을 쓴다. SQL 한 번이고 파일 읽기는 없다.
- **녹음 writer 경로는 journal 파일 I/O 오류로 멈추지 않음**(G05R-04, C00 전달):
  - 근거: G-P05 재확인 `docs/reviews/g05-pending-deletion-review.md` 'RECHECK 1'의 G05R-04(LF sha256 `07edfe8f…`), 인용이며 직접 측정 아님.
    - 녹음 writer의 `register_chunk`가 `_live` → `_deletion_intents`로 **모든 세션의** journal 파일을 연다.
    - Windows에서는 방금 rename으로 게시한 파일을 처음 열 때 잠깐 `PermissionError`가 날 수 있다.
    - 녹음 중 다른 세션을 삭제한 직후 그 journal 읽기에 `PermissionError`를 한 번 주입하면, 녹음이 멈추고 400블록 중 294블록이 거부됐다(HEAD 295블록).
    - 자연 발생은 같은 프로세스 3,000회 게시 동안 0회, 프로세스 간 1회 관측이었다.
  - 설계:
    - writer 경로(`register_chunk`, 그리고 §12.4가 승인되면 append)의 의도 판정은 **자기 세션**만 본다: 색인 소속, `deleted_sessions` PK 조회, 자기 세션 의도 파일의 존재. 다른 세션의 journal 파일은 열지 않는다. stamp가 달라도 writer 경로에서는 전체 재검증을 하지 않는다.
    - 자기 세션의 의도 판정 자체가 I/O 오류로 확인되지 않으면, 그 세션의 등록은 거부한다(I1 쪽으로 fail closed).
    - 열기와 관리 경로(`create_session`, `list_sessions`, inventory, 복구·확정 admission, 삭제)의 journal 검증은 지금처럼 fail closed다. 오류는 그 관리 작업만 실패시키고 다른 세션의 녹음은 멈추지 않는다.
- **`check_write_allowed`(`_coordination.py`):** 바꾸지 않는다. 그 세션의 의도 파일 존재와 DB 세대만 보며 N에 비례하지 않는다. append마다 SQLite 읽기 연결을 여는 비용은 LAT 측정값으로만 남긴다.
- **의미 차이 하나(C00 확인 요청 §11.6):**
  - 이미 유효했던 의도 파일의 **내용만** 외부에서 손상되면 디렉터리 stamp가 바뀌지 않아, 다음 열기 때까지 감지하지 못한다.
  - 그동안 그 세션은 계속 의도 있음(차단)으로 남으므로, 그 세션에 대해서는 fail closed다.
  - 지금은 매 호출 `ValidationError`로 Library 전체가 실패한다.
  - 항목마다 stat하면 감지할 수 있지만 N에 비례하는 syscall이 mutex 안으로 돌아온다.

### 11.3 분모

| 집합 | 정의 | 분모 |
| --- | --- | ---: |
| IDX-SCALE | 삭제 기록 N {0, 100, 400, 1000} × 동작 {`create_session`, `get_session`, `register_chunk`, `list_sessions`} | 16 |
| IDX-FAIL | journal 상태 7(정상 / 열린 뒤 `.tmp` 추가 / 열린 뒤 미인식 파일 추가 / 열린 뒤 손상 의도 파일 추가 / 의도 파일 외부 삭제 / journal 디렉터리 제거 / DB 행만 있고 journal 파일 없음) × 질의 2(`_live(sid)` 경유 `get_session`, `list_sessions`) | 14 |
| IDX-HB | N=400 tombstone이 있는 상태에서 HB1(seal ∥ 삭제) 4위치 | 4 |
| IDX-OPEN | 열 때 상태 3(정상 N=400 / `.tmp` 있음 / 손상 의도 있음) | 3 |
| IDX-UI | 실시간 녹음 12초 + 250ms마다 `chunks()`를 부르는 GUI tick 대리 thread, 완료 삭제 N {0, 1000} × 트랙 {1, 2} (G05R-02 권고) | 4 |
| IDX-IO | G05R-04 반례와 경계 5행: IO1 녹음 중 다른 세션 삭제 직후 그 journal 읽기에 `PermissionError` 1회 주입 / IO2 같은 파일에 지속 주입 / IO3 자기 세션 의도 확인에 I/O 오류 / IO4 외부 journal 변경 뒤 관리 `list_sessions`에 `PermissionError` / IO5 열 때 journal 파일 `PermissionError` | 5 |
| **합계** | | **46** |

### 11.4 독립 oracle

- **IDX-SCALE:** 결과 집합은 시험이 `json` 모듈로 journal과 DB를 직접 읽어 계산한 집합과 같아야 한다. 각 동작의 root 최장 보유 <50ms이고, N이 늘어도 상한을 넘지 않는다.
- **IDX-FAIL:**
  - `.tmp`, 미인식 파일, 손상 의도 추가, journal 제거: `ValidationError`(지금과 같은 fail closed)
  - 의도 파일 외부 삭제: 그 세션이 더는 의도로 보이지 않는다(지금과 같음). 단 DB 행이 있으면 계속 의도다.
  - DB 행만 있음: 의도로 본다.
- **IDX-HB:** HB1 기대(§4.3)를 그대로 쓴다. tombstone이 많아도 의도 반영이 즉시 이루어지는지 본다.
- **IDX-OPEN:** 열기는 성공한다. 정상이면 색인이 oracle 집합과 같고, 손상이면 첫 질의부터 `ValidationError`다.
- **IDX-IO:**
  - IO1·IO2: 녹음은 계속된다. 400블록 중 거부 0, `storage_failed` 거짓, 삭제된 세션은 그대로 차단된다.
  - IO3: 그 세션의 등록은 거부되고 writer 오류로 INTERRUPTED가 된다. 의도 뒤 새 행은 0이다(I1).
  - IO4: 관리 작업만 `ValidationError`(또는 비민감 오류)로 실패한다. 동시에 녹음 중인 다른 세션은 거부 0이다.
  - IO5: 열기는 성공한다. 첫 관리 질의부터 fail closed이고, 새 세션 생성도 거부된다.
- **IDX-UI:** 네 행 모두 다음을 만족한다.
  - GUI tick 대리 thread와 writer·sealer의 root 최장 보유 <50ms
  - 거부 블록 0, 유실 프레임 0
  - 저장 프레임 = 제출 프레임(1트랙 576,000, 2트랙 1,152,000)

### 11.5 mutation

| ID | 변이 | 잡아야 할 assertion |
| --- | --- | --- |
| IX1 | 삭제 경로가 색인을 갱신하지 않음 | IDX-HB D<V·V<D<P의 새 bundle 0, P<D<G의 catalog 새 행 0 |
| IX2 | stamp 비교 제거(외부 변경을 재검증하지 않음) | IDX-FAIL의 열린 뒤 `.tmp`·미인식·손상 추가 행 |
| IX3 | DB 행 합집합 제거(색인만 사용) | IDX-FAIL의 DB 행만 있음 행 |
| IX4 | 매 호출 전체 재검증(회귀) | IDX-SCALE N=1000 행의 보유 <50ms |
| IX5 | writer 경로가 지금처럼 모든 세션의 journal을 연다 | IDX-IO IO1·IO2의 거부 0(G05R-04 반례) |

### 11.6 C00 확인 요청

- §11.2의 의미 차이: 기존 유효 의도 파일의 내용만 손상된 경우 다음 열기까지 감지하지 않는다. 그 세션은 계속 차단된다. 이를 수용할지, 항목별 stat(N에 비례)을 택할지 정해 주세요.
- 측정 수치는 G-P05 독립 검토자의 결과를 받은 뒤 이 절에 덧붙인다.
- 구현 상태(PART2): 답을 받기 전에, 차이를 `_live`와 writer 경로로만 좁혀 구현했다. 관리 경로는 내용 손상을 계속 매번 감지한다. 자세한 내용은 §14.3·§14.4-10에 있다.

**C00 결정: 수용**(IMPLEMENTATION_READY 보고 뒤)
- 수용한 범위:
  - 색인 판정은 `_live`와 writer 경로에 한정한다(`get_session`, `chunks`, `create_session`, 외부 `register_chunk`, append·seal·capability 등록).
  - 관리 경로는 journal 내용 손상을 계속 매 호출 감지한다: `list_sessions`, inventory, 복구·확정·seal admission, 삭제·재시도·대기 목록.
- 수용 근거:
  - 그 세션은 차단된 채로 남는다. 제자리 손상은 항목 이름을 바꾸지 않아 색인과 이름 목록이 계속 의도를 보이므로, 녹음·등록·조회는 fail closed다(`inplace_rewrite` 2행).
  - 손상은 관리 작업에서 드러난다. 목록·삭제·복구·확정이 `DELETION_HISTORY_UNAVAILABLE`로 실패하고, 다음 열기는 전체 검증한다.
  - 항목별 stat(A5)은 N에 비례하는 syscall을 mutex 안으로 되돌린다. G05R-02·G05R-04(녹음 정지)를 다시 만든다.
- 남는 한계(외부 도구가 journal을 직접 바꾸는 경우, §14.3 표):
  - 기존 의도 파일의 제자리 내용 손상과 다른 세션 DB 행의 손상은 `_live`와 writer 경로가 감지하지 않는다. 관리 작업이나 다음 열기까지 남는다.
  - 파일 시스템 시계를 믿을 수 없는 볼륨에서는 같은 tick의 외부 변경을 놓칠 수 있다. settle 규칙(2.5초)은 이 PC의 NTFS에서만 확인했다. FAT·exFAT·네트워크 볼륨은 미검증 한계로 둔다(C00 결정 (3)).

## 12. PART1 구현 반영(2026-11-23, `chunks.py`·`recording.py`)

### 12.1 구현

- **`storage/chunks.py`:**
  - writer 상태: `_sealing`(seal 시작부터 release까지), `_held`(소유자가 등록까지 붙잡음), `_capability`.
  - `has_active_writer`는 `_pcm is not None or _sealing`이다.
  - `seal_chunk()` 흐름:
    1. mutex 안: 삭제 검사, 봉인 가능 확인, SEALING 시작
    2. mutex 밖: `_prepare` — fsync, descriptor, 파일 닫기, 1회 검증
    3. mutex 안: 삭제 재검사, mkdir, rename, capability 발급
  - `seal()`은 `seal_chunk()` 뒤 붙잡혀 있지 않으면 바로 release한다. 기존 직접 호출자와 호환된다.
  - 게시 뒤 `verify_bundle`은 없앴다. 1회 검증은 `verify_bundle`과 같은 검사를 최종 위치 기준으로 한다(`_verified(path, location)`로 공통화).
  - 복구의 비공개 `_seal()`은 잠금 없는 전체 seal 의미를 유지한다. HEAD `library.py`의 `_salvage`가 이 비공개 메서드를 직접 부르고, `library.py`는 G-P05 뒤에만 바꿀 수 있기 때문이다.
  - capability: `SealedChunk`는 모듈 `WeakSet` `_issued`에 등록된 **바로 그 객체**이고, writer의 `_capability`가 같은 객체일 때만 `is_issued()`가 참이다. descriptor, 직접 생성한 객체, 복사본, release된 객체는 거짓이다(단위 시험 CAP 4행).
- **`app/recording.py`:**
  - 소비자는 append만 한다. 청크가 차면 `SEAL_CAPACITY=4` FIFO로 넘긴다(PART1 당시 값. 이후 5, DEF-G15-R3부터 형식별 C: §21).
  - sealer thread는 FIFO 순서로 `hold()` → `seal()` → `register_chunk()` → `unhold()`를 한다.
  - `is_live`와 `worker_alive`는 두 thread를 모두 본다. `_drain`과 `join_writer`는 두 thread를 같은 시간 제한으로 join한다(`WRITER_ACK_PENDING` 의미 유지).
  - 오류는 첫 오류만 `_writer_error`에 남기고 수락을 멈춘다. 이후 FIFO의 writer는 abort(staging 보존), 상태는 INTERRUPTED다.
- **sealer가 `seal_chunk()` 대신 `hold()`+`seal()`을 쓰는 이유:** 기존 시험 여러 개(`test_app_service.py`, `test_recording_control.py`, G04 시험)가 `ChunkWriter.seal`을 monkeypatch해 seal 실패를 주입한다. 주입 지점을 그대로 살려 기존 시험의 의미를 바꾸지 않으려는 것이다. 기존 시험 파일은 수정하지 않았다.

### 12.2 계약과 달라진 점

1. **UNIT 분모 21 → 25:** C00 결정 2의 capability 위조 불가 조건을 시험하는 CAP 4행(발급 / release 뒤 / 직접 생성 / 복사)을 더했다.
2. **W 표의 abort:** 계약 §4.3의 "PUBLISHED·ABORTED는 모두 거부"는 abort를 포함하지 않는다. abort는 어느 상태에서도 예외 없이 열린 것만 닫는다. SEALING에서 abort해도 붙잡힌 seal은 활성으로 남는다.
3. **HB 위치를 mutex 밖에서만 멈추게 정의:**
   - HB1: D<V(`_prepare` 직전), V<D<P(`_prepare` 직후), P<D<G(`register_chunk` 직전), G<D(release 뒤 정지·삭제)
   - HB2·HB3: 앞 세 위치 + release 직전(`unhold` 직전). 정지(drain)를 별도 thread로 진행하는 동안 시도한다.
   - HB4: V 전·V 후·등록 전 3위치
   - HB5: 같은 3위치. 다른 트랙의 청크가 FIFO에 들어가는지로 소비자가 막히지 않음을 확인한다.
   - HB6: 검증 전 / 검증 중 / 실패 처리 뒤 / 정지 뒤
4. **MU6 동등성과 MU6b 추가:**
   - MU6(`is_live`가 sealer를 보지 않음)은 동등 mutant로 예상했다. 붙잡힌 writer가 `has_active_writer`로 이미 live이므로, 확정·복구 거부가 그대로 나기 때문이다. 결과는 §13에 적는다.
   - 대신 MU6b(sealer가 `hold()` 없이 seal → 등록 전에 비활성)를 추가했다.
5. **LAT 지연 주입 위치:** 청크당 한 번, `_prepare` 앞(mutex 밖)에 넣었다. backpressure를 만들려고 청크를 1초(48,000프레임)로 줄였다.
   - G05R-02의 관찰 O1에 따라 2트랙 행 2개(`G15-LAT2-two-tracks-seal0`, `-seal1`)를 더했다. 그래서 LAT는 8 → 10이다. 두 행 모두 거부 0을 assert한다.
6. **MU4·MU8과 REG:** `library.py` 범위라 PART2로 넘긴다.
7. **보유 상한 oracle을 경로별로 나눔:**
   - 계약 §4.3은 "writer thread의 root 최장 보유 <50ms(LAT 전 행)"였다. 그런데 G15 뒤 소비자(`recoryn-writer-*`) thread가 root mutex를 잡는 곳은 **append뿐**이다. 소비자의 seal·등록 호출 0회는 구조 검사가 따로 확인한다.
   - append는 C00 결정 4에 따라 fsync 2회를 mutex 안에 남겼으므로, 그 꼬리는 디스크 지연을 따른다.
   - 최종 실행 1회차에서 `G15-LAT2-two-tracks-seal1`의 소비자 최장 보유가 **50.3ms**로 상한을 넘어 실패했다(§13). 원인은 append fsync의 꼬리이며 seal 경로가 아니다.
   - 그래서 다음과 같이 나눴다.
     - sealer와 관리 경로: <50ms(`SHORT_BOUND`)
     - append 전용 소비자: <0.2초(`APPEND_ONLY_BOUND`). seal이 소비자로 돌아오면 0.4초 이상(§2.2)이므로 이 상한과 구조 검사가 둘 다 잡는다.
   - 결정 4의 판단 근거로 소비자 보유의 p99도 기록한다.
   - HB4의 `recoryn-*` 보유 검사도 같은 기준으로 나눴다.
8. **지연 0일 때 시험 wrapper의 양보 제거:** 처음 LAT wrapper는 지연이 0이어도 `time.sleep(0)`을 불렀다. 이 호출은 GIL을 내놓고 thread를 양보해, 소비자가 append마다 두 번씩 sealer에 자리를 내줬다. 지연이 있을 때만 sleep하도록 고쳤다(시험 코드의 교란이며 제품 결함이 아니다).
9. **2트랙 LAT 행은 거부 수를 측정만 함:**
   - LAT2 두 행(2트랙, 1초 청크, 초당 200블록)은 단독 반복 실행에서도 거부가 0·23·29·35·48·57블록으로 흔들렸다(§13.3). FIFO 최대는 1~4로 상한 안이었고, sealer 보유도 짧았다.
   - 병목은 소비자의 append다. probe 3에서 append 중앙값 1.82ms 가운데 `check_write_allowed`가 0.98ms(블록마다 SQLite 읽기 연결을 새로 엶), fsync 2회가 0.72ms였고, 둘 다 mutex 안이다.
   - 이 비용은 PART1 범위(seal pipeline) 밖이다. 그래서 LAT2는 구조 검사와 보유 상한만 assert하고, 거부 수는 측정값으로 남긴다. 1트랙 행의 거부 0 assert는 유지한다(모든 실행에서 0).
   - 같은 조건을 2초 청크·12초로 재면 HEAD 510·540블록 대 PART1 0·0이었다(§13.3, probe 4). G05R-02의 관찰 O1은 PART1이 크게 줄인다. 다만 포화 여유는 좁다.

### 12.4 PART2 전 추가 결정 요청

- **append의 삭제 검사 비용:**
  - 현상: `check_write_allowed`는 append마다 SQLite 읽기 연결을 열어 `deleted_sessions`를 조회한다(블록당 중앙값 약 1ms, append의 54%, root mutex 안). 2트랙에서는 소비자 포화의 주원인이다.
  - 제안: §11 색인을 만든 뒤, 같은 프로세스의 Library가 root별 메모리 의도 집합을 `_coordination`에 등록한다. append는 그 집합을 O(1)로 보고, durable 검사는 writer 열기와 게시(seal)에서만 한다. Library가 없는 직접 사용은 지금처럼 durable 검사를 한다.
  - 필요한 일: `storage/_coordination.py` 수정(지금 승인 범위 밖)과 `library.py`의 삭제 경로 갱신. 같은 mutex 구간에서 집합을 갱신하므로 I1은 유지된다.
  - 포함 여부를 정해 주세요.
- **append fsync를 mutex 밖으로(결정 4):** LAT의 소비자 보유 p99(§13.3)와 probe 3을 근거로 판단해 주세요. 바뀌는 범위는 `chunks.py` append뿐이다. check+write는 mutex 안에 두므로 I1(의도 뒤 write 0)은 유지된다.

**C00 결정(PART1 보고 뒤)**
1. `storage/_coordination.py`를 쓰기 범위에 더한다. 색인을 append 판정에도 쓰되, 다음 두 가지를 문서에 적는다.
   - 같은 프로세스 안에서 I1을 어떻게 보장하는지(색인 갱신과 의도 기록의 순서·잠금) → §14.2
   - 단일 writer 계약 밖에서 기존보다 약해지는 점과 대안 → §14.3
2. append fsync는 mutex 안에 둔다. (1) 뒤 2트랙을 다시 재고, 거부가 남을 때만 근거와 함께 다시 요청한다 → §15
3. 2트랙 거부는 측정값으로 둔다. (1) 뒤 안정적으로 0이면 assert로 올린다. 경로별 상한(sealer·관리 <50ms, append 전용 소비자 <0.2초)은 승인한다. CI 러너가 이 PC보다 1.4~1.7배 느린 점(GT-P04 50.2ms 사례)에 대한 여유 근거를 적는다 → §15

### 12.3 분모 재집계

| 단계 | 집합 | 분모 |
| --- | --- | ---: |
| PART1(실행) | UNIT 25 + HB 28 + CRASH 7 + LAT 10 | 70 |
| PART2(대기) | REG 3 + 겹침 의도 행 1 + §11 IDX 46 | 50 |
| **합계** | | **120** |

## 13. PART1 실행 결과(2026-11-23)

- 환경: Windows `.venv` Python 3.13.1, `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, OS TEMP 아래 고유 basetemp, `-W error::ResourceWarning`.
- 모든 실행은 **`git archive HEAD` + G-P15 파일 4개만 덮어쓴 격리 사본**에서 했고, import 경로가 사본 `src`임을 매번 확인했다.
- 작업 중 HEAD가 2933573에서 `d26f974`(GT-P04, 시험 1개만 변경)로 바뀌었다. 두 commit 사이에 `chunks.py`·`recording.py`·`library.py` 차이는 없다. 최종 시험(§13.1 3회차)과 최종 mutation(§13.4)은 둘 다 `d26f974` 기준이다.

### 13.1 시험

| 실행 | 결과 |
| --- | --- |
| 신규 2파일 + 기존 관련 시험: `test_storage.py`, `test_process_crash.py`, `test_storage_integrity.py`, `test_pcm_storage_oracle.py`, `test_app_service.py`, `test_recording_control.py`, `test_desktop_independent.py`, `test_desktop.py`, `test_unfinished_sessions.py`, `test_unfinished_recovery.py`(G04 PERF 포함), `test_cli.py`, `test_cli_finalize.py`, `tests/ui` 전체 | **1025 passed**(482.96s), 실패·오류·skip 0. 사본 `%TEMP%\recoryn-g15-final3-…`, JUnit sha256 `3c3064f9…37cfc13e` |
| 분모 | UNIT 25 + HB 28 + CRASH 7 + LAT 10 = 70. 분모 대조 node 2개(단위 1, 통합 1)가 누락·중복 0을 확인했다 |
| 기존 시험 파일 | 수정 없음. seal 실패 주입(`ChunkWriter.seal` monkeypatch)을 쓰는 기존 시험도 그대로 통과했다 |

최종 실행까지의 경과(숨기지 않음):
- 1회차: 1024 passed, 1 failed. `G15-LAT2-two-tracks-seal1`에서 소비자 root 최장 보유가 50.3ms로 50ms 상한을 넘었다. 원인과 oracle 분리는 §12.2-7이다.
- 2회차: 1024 passed, 1 failed. `G15-LAT2-two-tracks-seal0`에서 거부가 233블록이었다. 원인과 측정 전용 전환은 §12.2-8·9다.
- 3회차(최종): 1025 passed.

### 13.2 측정: 변경 전후

**probe 4: 같은 seal 지연을 변경 전 HEAD에 주입**(1트랙, 1초 청크, 6초)
- 파일: `…\g15probe\probe_head_latency.py`, LF sha256 `75110a71…f786`
- 결과 sha256: `0b3b4d32…a726`

| seal 지연 | 변경 전 writer root 최장 | 변경 전 거부 블록 | 변경 후(LAT 최종) writer 최장 | 변경 후 sealer 최장 | 변경 후 거부 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0초 | 0.415초 | 0 | 39ms | 5ms | 0 |
| 1초 | 1.351초 | 35 | 16ms | 37ms | 0 |
| 3초 | 3.370초 | 144 | 22ms | 37ms | 0 |

**probe 5: 2트랙, 2초 청크, 12초, 지연 주입 없음**(G05R-02 관찰 O1 재현)
- 파일: `…\g15probe\probe_two_tracks.py`, LF sha256 `b144ae62…348a`

| 코드 | 회차 | 거부 블록 | 유실 프레임 | writer root 최장 |
| --- | ---: | ---: | ---: | ---: |
| HEAD | 1 | 510 | 244,800 | 0.811초 |
| HEAD | 2 | 540 | 259,200 | 0.724초 |
| PART1 | 1 | 0 | 0 | 0.105초 |
| PART1 | 2 | 0 | 0 | 0.022초 |
| PART1 + 등록 재검증 생략(PART2 흉내) | 1 | 0 | 0 | 0.029초 |
| PART1 + 등록 재검증 생략(PART2 흉내) | 2 | 0 | 0 | 0.028초 |

### 13.3 LAT 최종 측정(최종 사본, 10행)

`lat_final.jsonl` sha256은 §13.5 표에 있다. 모든 행에서 소비자 thread의 seal·등록 호출은 0회였고, 저장 프레임 = 제출 프레임이었다.

| 행 | 트랙 | seal 지연 | append 지연 | writer 최장 | writer p99 | sealer 최장 | 거부 | FIFO 최대 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| LAT-seal0-append0ms | 1 | 0 | 0 | 39.4ms | 10.9ms | 5.0ms | 0 | 0 |
| LAT-seal0.2-append0ms | 1 | 0.2초 | 0 | 21.3ms | 12.3ms | 4.7ms | 0 | 0 |
| LAT-seal1-append0ms | 1 | 1초 | 0 | 16.1ms | 9.3ms | 36.9ms | 0 | 2 |
| LAT-seal3-append0ms | 1 | 3초 | 0 | 22.1ms | 9.2ms | 36.6ms | 0 | 3 |
| LAT-seal0-append5ms | 1 | 0 | 5ms | 26.2ms | 21.4ms | 4.6ms | 0 | 0 |
| LAT-seal0.2-append5ms | 1 | 0.2초 | 5ms | 25.1ms | 22.2ms | 4.5ms | 0 | 0 |
| LAT-seal1-append5ms | 1 | 1초 | 5ms | 30.2ms | 21.5ms | 5.2ms | 0 | 0 |
| LAT-seal3-append5ms | 1 | 3초 | 5ms | 41.1ms | 21.8ms | 35.7ms | 0 | 2 |
| LAT2-two-tracks-seal0 | 2 | 0 | 0 | 19.9ms | 12.4ms | 9.8ms | 0 | 1 |
| LAT2-two-tracks-seal1 | 2 | 1초 | 0 | 14.7ms | 5.9ms | 13.2ms | 0 | 4 |

- 2트랙 행의 이전 단독 반복(시험 wrapper 교란 제거 뒤 3회): 거부가 23·57, 0·0, 0·29블록이었다. 같은 PC에서 다른 세션이 작업 중이었다. 그래서 2트랙의 거부 0은 assert하지 않는다(§12.2-9).

**probe 3: append 한 번의 비용**(1트랙, 1,000블록, 결정 4 근거)
- 파일: `…\g15probe\probe_append_cost.py`, LF sha256 `489462b9…e376`
- 결과 sha256: `be8fe334…d64f`

| 구간 | 중앙값 | p99 | 최대 |
| --- | ---: | ---: | ---: |
| append 전체(mutex 안) | 1.822ms | 3.031ms | 15.642ms |
| `check_write_allowed` | 0.976ms | 1.505ms | 10.691ms |
| fsync 2회 | 0.718ms | 1.625ms | 3.726ms |

### 13.4 mutation

방법:
- 사본은 `%TEMP%\recoryn-g15-mut-a830268d48ee47759368583ebf1c7cd7`(HEAD `d26f974` + G-P15 4파일)이다. sentinel exit 0으로 사본 import를 확인했다.
- 대상은 신규 2파일 72 node(분모 70 + 대조 2)다.
- 정상본: 72 passed. 정상본 LF sha256은 `chunks.py` `ae40822e…942a`, `recording.py` `2159eb07…ff7e`이며, 모든 mutant 뒤 복원 hash가 같았다.
- 보고서 sha256: `413b0ba47b98de1477df1a84f60453116d459063ff172f9112a9d0da8649aadd`

| mutant | 변이 | 실패 수 | 목표 검출 | 대표 실패 node |
| --- | --- | ---: | --- | --- |
| MU1 | 게시 단계의 삭제 재검사 제거 | 2 | 예 | HB1 before-verify·after-verify |
| MU2 | 파일 닫는 순간 비활성(`_sealing` 무시) | 8 | 예 | HB1 after-verify·before-register, HB3 3행, HB6 during-verify, W SEALING 2행 |
| MU3 | 준비 단계 검증 생략 | 6 | 예 | 손상 staging 3행, HB6 2행, verify-once |
| MU5 | `_drain`이 sealer를 기다리지 않음 | 34 | 예 | HB1~HB6 다수, LAT 다수 |
| MU6 | `is_live`가 sealer를 보지 않음 | 0 | **아니오(동등)** | — |
| MU6b | sealer가 `hold()` 없이 seal(등록 전 비활성) | 3 | 예 | HB1 before-register, HB3 before-register·before-release |
| MU7 | 준비 단계 검증을 다시 mutex 안으로 | 25 | 예 | LAT의 sealer 보유, HB4 관리 대기, HB1·HB2·HB3 일부 |

- **MU6은 동등 mutant다.**
  - sealer가 청크를 처리하는 동안 writer는 붙잡혀(`hold`) 있어 `has_active_writer`가 이미 참이다. 그래서 확정·복구 거부가 `is_live`와 무관하게 난다.
  - 마지막 청크를 등록하고 release한 뒤 sealer가 STOP을 받기 전까지의 구간에는, 등록되지 않은 청크가 없다.
  - 따라서 `is_live`의 sealer 포함은 방어 중복이다. 첫 실행(HEAD 2933573, 보고서 `77c876e0…f2d2`)에서도 같은 결과였다.
- MU4(등록의 `_live` 재검사)와 MU8(겹침 검사 축소 결함)은 `library.py` 범위라 PART2에서 실행한다.

### 13.5 제출 파일과 sha256(LF)

| 파일 | sha256(LF) |
| --- | --- |
| `src/recoryn/storage/chunks.py` | `ae40822e3018d4c08f51a8cab229a827afb6364253dc5de6652f0af052c8942a` |
| `src/recoryn/app/recording.py` | `2159eb07b14c4a17f20bed61d3045946ac703a5efaa33f3aae314f2b1e84ff7e` |
| `tests/unit/test_seal_phases.py`(신규) | `390b04fb2bfee5468e80d3328783d362329a20e9ea951c5a69dec2234b8d6974` |
| `tests/integration/test_seal_mutex.py`(신규) | `895f434c7bc910bbd2868b5bdb611e3852c2f187a45fb6530eba4fedab9c315d` |
| LAT 최종 측정 `lat_final.jsonl`(scratchpad의 `g15probe`) | `3eaec58737142068629d833dbae4b28d78c4600c7414aa468094119227f15a03` |

- 이 문서 자체의 hash는 자기 참조를 피하려고 PART1_READY 보고에 적는다.

### 13.6 정적 검사(최종 사본 안)

- `ruff check --no-cache src tests scripts packaging`: 통과
- `ruff format --no-cache --check src tests scripts packaging`: 159파일 통과
- `python -m mypy src/recoryn scripts packaging`: 84파일 이상 없음

## 14. PART2 구현 반영(2026-11-23, 기준 HEAD `133b010`)

- C00 신호(G-P05 push `133b010`) 뒤 `storage/library.py`를 바꿨다. C00 결정(§12.4 (1))으로 `storage/_coordination.py`가 쓰기 범위에 더해졌다.
- 착수 전 `_coordination.py`가 HEAD와 같음을 확인했다. 다른 단위가 고치고 있지 않았다.
- `chunks.py`·`recording.py`는 PART1 위에 각각 함수 하나, 줄 하나를 더했다.

### 14.1 구현

**등록(§3.3, `register_chunk`)**
- 인자로 `ChunkDescriptor`나 `SealedChunk`를 받는다.
- `chunks.issued_descriptor(candidate, root)`는 이 프로세스의 sealer가 **이 root에** 발급한, 살아 있는 capability만 받아들인다.
- capability 경로는 mutex 밖에서 값싼 동일성 검사만 한다.
  - `descriptor.json` 바이트가 `canonical(descriptor) + "\n"`과 같은지 본다.
  - `audio.pcm` 크기가 `byte_count`와 같은지 본다.
  - 다르면 `ValidationError("Sealed chunk changed before registration")`이다.
- 나머지는 지금처럼 `verify_bundle` 뒤 `_live`를 거친다: 공개 descriptor, release·복사·직접 생성한 capability, 복구 채택.
- mutex 안의 순서는 다음과 같다.
  1. claim 검사
  2. 의도 검사: capability는 자기 세션만(§14.1 writer 경로), 그 밖은 `_live`
  3. 같은 ID 충돌 검사
  4. 세션 상태 확인. `get_session` 대신 직접 SELECT해 `_live`의 중복 호출을 없앴다.
  5. 겹침 검사
  6. insert
- 겹침 검사는 같은 세션·트랙·epoch에서 범위가 겹치는 행 하나를 SQLite JSON1(`json_extract`) 질의로 찾는다.
  - Python에서 세션의 모든 행을 decode하지 않는다.
  - 스키마와 색인은 바꾸지 않았다(이주 없음). 질의는 여전히 그 세션의 행을 훑지만, 그 일을 C에서 한다. 비용은 REG 측정(§15)에 있다.

**삭제 의도 색인(§11)**
- 상태:
  - `_intent_journal`: 검증된 journal(세션 → 세대)
  - `_intent_stamp`: journal 디렉터리의 `(st_dev, st_ino, st_mtime_ns)`
  - `_intent_names`: 색인이 뜻하는 항목 이름 집합
  - `_intent_settled`: settle된 이름 목록이 그 stamp에서 색인과 일치했는지
- 열 때 journal 전체를 지금과 같은 규칙으로 한 번 검증한다. 실패하면 색인을 무효로 두고 열기는 성공한다. 그 뒤 모든 질의가 전체 재검증을 시도하고, 실패하면 `DELETION_HISTORY_UNAVAILABLE`이다.
- `_index_current()`:
  - stat 1회로 stamp를 비교한다.
  - stamp가 아직 settle되지 않았으면 항목 이름 목록(`os.scandir`)을 색인과 비교한다. 항목은 열지 않는다.
- **settle 규칙**(probe 6, §15):
  - 디렉터리 mtime은 tick 단위로 바뀐다. 이 PC의 NTFS에서는 약 0.5~1ms, FAT에서는 2초다. 같은 tick 안의 두 번째 변경은 stamp를 바꾸지 않는다.
  - 그래서 stamp만 믿는 것은 이름 목록을 그 mtime보다 `_STAMP_SETTLE_NS`(2.5초) 넘게 뒤에 관찰했을 때뿐이다. 그 뒤의 변경은 반드시 더 늦은 tick에 떨어진다.
  - 그 전에는 질의마다 이름 목록을 본다(1,000항목에 약 0.74ms).
- `_live(session)`:
  - 색인과 자기 세션의 `deleted_sessions` 행(PK 조회)으로 판정한다. DB 행과의 합집합 의미는 그대로다.
  - 색인이 현재가 아니면 전체 재검증한다.
  - `get_session`, `chunks`(GUI tick), `create_session`, 외부 `register_chunk`가 이 경로다.
- **관리 경로는 매 호출 전체 검증한다**(§14.4-2):
  - 대상: `list_sessions`, inventory, 복구·확정·seal admission, `recover_session`, `finalize_unfinished`, 그리고 삭제·재시도·대기 목록(G-P05 그대로)
  - G-P05의 선읽기(`_journal_prefetch`)로 mutex 밖에서 읽는다. 이 Library가 그 사이 의도를 게시했으면 mutex 안에서 다시 읽는다.
- `_publish_intent`는 한 root mutex 구간에서 다음을 차례로 한다.
  1. `_history_version` 증가
  2. 색인 무효화
  3. 의도 파일 원자 기록(`atomic_json`)
  4. 색인에 세션 추가와 새 stamp 기록. 이때 stamp는 settle 전이다.
  - 기록이 실패하면 색인은 무효로 남고, 다음 질의가 다시 검증한다.
- **writer 경로 `_writer_intent(session)`**(G05R-04):
  - 항목 **이름**과 자기 세션의 DB 행만 본다. journal 파일은 하나도 열지 않는다.
  - 색인이 현재면 `_intent_names`, 아니면 stamp별로 캐시한 이름 목록을 쓴다.
  - `.tmp-` 항목이 있으면 `ValidationError("Incomplete deletion intent")`다. 기존 `check_write_allowed`와 같다.
  - 자기 세션의 답을 확인할 수 없으면 `ValidationError("Cannot verify writer deletion intent")`로 그 쓰기를 거부한다(I1 쪽 fail closed).
- `_append_check`는 `_coordination`에 등록하는 콜백이다. 닫힌 Library면 `None`을 돌려 durable 검사로 넘긴다.

**`storage/_coordination.py`**
- root별 약참조 콜백 등록부(`register_intent_check`, `unregister_intent_check`)를 더했다. Library는 열기 끝에 등록하고 `close()` 첫 단계에 해제한다.
- `check_write_allowed`의 동작:
  - 콜백이 `True`/`False`를 주면 그 답을 쓴다. SQLite 연결을 새로 열지 않는다.
  - 콜백이 없거나 `None`이면 기존 durable 검사를 그대로 한다(의도 파일 존재와 SQLite 읽기 연결).

**`chunks.py`·`recording.py`**
- `issued_descriptor(candidate, root)`: `is_issued`와 같은 조건에 writer root 일치를 더했다.
- sealer는 `register_chunk(item.capability or descriptor)`를 부른다.

### 14.2 같은 프로세스에서 I1을 보장하는 방법(순서와 잠금)

- 쓰기 판정과 의도 게시는 모두 **같은 root mutex**(프로세스 전역 RLock) 안에서 한다.
  - append: `ChunkWriter.append`가 root mutex를 잡은 채 `check_write_allowed` → 콜백 `_writer_intent` → payload·journal 기록과 fsync를 끝낸 뒤 놓는다.
  - seal 게시: mutex 안에서 재검사한 뒤 mkdir·rename한다.
  - 등록: mutex 안에서 `_writer_intent`를 확인한 뒤 insert·commit한다.
  - 의도 게시: `_progress_deletion`이 mutex 한 구간에서 `_publish_intent`(파일 + 색인)와 `_project_intent`(DB 행)를 모두 한다.
- 그래서 어떤 쓰기 판정도 "의도 파일은 있는데 색인에는 없는" 중간 상태를 볼 수 없다.
  - 판정이 mutex를 먼저 잡으면, 그 쓰기는 게시 전에 끝난다.
  - 게시가 먼저면, 다음 판정은 색인과 DB 행 모두에서 의도를 본다.
- 판정은 서로 독립한 세 근거 중 하나라도 의도를 보이면 거부한다.
  - (a) 색인의 세션 소속
  - (b) settle 전 이름 목록. 게시 직후 stamp는 언제나 settle 전이라, 다음 판정은 실제 항목 이름을 본다.
  - (c) `deleted_sessions` PK 조회
- 콜백 해제와 경쟁하는 경우도 막는다. 콜백을 꺼낸 직후 Library가 닫히면 콜백이 `None`을 돌려 durable 검사로 넘어간다(`G15-U-append-closed-library-durable`).
- mutation 확인(§15):
  - MU4(등록 재검사 제거)는 검출된다.
  - IX1(게시가 색인에 세션을 넣지 않음)은 (b)·(c)가 막아 동등이다.
  - IX1b(IX1 + 즉시 settle 표시)는 (c)가 없는 DB 투영 실패 행에서만 검출된다. 세 근거가 실제로 겹쳐 있음을 보인다.

### 14.3 단일 writer 계약 밖(다른 프로세스·외부 변경)

- 다른 프로세스가 같은 라이브러리를 Library로 여는 것은 OS 잠금(`.writer.lock`)이 막는다. 따라서 다른 프로세스의 Library가 의도를 게시하는 경우는 생기지 않는다(기존과 같다).
- 다른 프로세스가 `ChunkWriter`만 직접 쓰는 경우는 약해지지 않는다. 그 프로세스에는 Library 콜백이 없어 기존 durable 검사를 그대로 한다.
- 기존보다 약해지는 점은 Library를 거치지 않는 **외부 변경**(사람이나 다른 도구가 `deletion-journal/`을 직접 바꿈)에 있다.

| 외부 변경 | G15 전 | G15 뒤 |
| --- | --- | --- |
| 항목 추가·삭제·이름 변경(`.tmp`, 미인식 파일, 새·손상 의도, 의도 삭제, 디렉터리 제거) | 다음 질의에서 감지 | 다음 질의에서 감지: stamp가 바뀌거나, settle 전이면 이름 목록이 다르다(IDX-FAIL 12행) |
| 기존 의도 파일의 **제자리 내용 변경** | 모든 `_live` 질의가 `DELETION_HISTORY_UNAVAILABLE` | 관리 경로만 감지한다(목록·삭제·복구·확정). `_live`와 writer 경로는 감지하지 않지만, 그 세션은 이름이 남아 계속 차단된다(`inplace_rewrite` 2행) |
| 다른 세션 DB 행의 손상 | 모든 `_live` 질의가 실패 | 관리 경로만 실패한다. `_live`는 자기 세션 행만 검증한다 |
| 시계 가정이 깨지는 볼륨(원격 공유의 서버 시계, 시스템 시계 급진) | 영향 없음 | settle 판정이 틀려 같은 tick의 외부 변경을 놓칠 수 있다. 시계 역행은 settle을 늦출 뿐이라 안전하다 |

- 위 표의 근거는 직접 확인했다.
  - probe 6: 제자리 다시 쓰기는 디렉터리 mtime을 바꾸지 않았다(TEMP·`D:` 모두).
  - 같은 디렉터리의 연속 생성 400회 가운데 167회(TEMP)와 304회(`D:`)가 직전과 같은 mtime이었다. 해상도는 약 0.5~1ms였다.
- 대안(제안):
  - **A1 열 때 감지 + fail closed(구현함):** 열 때 전체 검증하고, 실패하면 모든 의도 질의가 fail closed다(IDX-OPEN, IO5).
  - **A2 관리 경로 전체 검증(구현함):** 내용 손상은 목록·삭제·복구·확정에서 드러나고, 그 작업만 실패한다.
  - **A3 주기적 전체 검증:** 예를 들어 GUI tick이 N초마다 mutex 밖에서 선읽기와 대조한다. 제자리 변경을 감지하는 지연에 상한이 생긴다. 비용은 mutex 밖 O(N) 파일 읽기다. 구현하지 않았다.
  - **A4 시계를 믿을 수 없는 볼륨:** settle을 끄고 매번 이름 목록을 비교한다(1,000항목 약 0.74ms). 또는 열 때 그런 볼륨을 거부한다. 구현하지 않았다.
  - **A5 항목별 stat(§11.6 원안):** 제자리 변경까지 본다. 대신 N에 비례하는 syscall이 mutex 안으로 돌아온다. 기각을 권고한다.

### 14.4 계약과 달라진 점

1. **stamp 정의:**
   - §11.2는 `(st_mtime_ns, 항목 수)`였다. 항목 수를 알려면 목록이 필요하다(O(N)).
   - 대신 `(st_dev, st_ino, st_mtime_ns)`에 settle 규칙을 더하고, settle 전에는 이름 목록을 본다.
   - 이유는 probe 6이다. mtime만으로는 같은 tick의 두 번째 변경을 놓친다. 시험의 외부 변경이 대부분 열기 직후 같은 tick에서 일어나므로, 이 규칙 없이는 IDX-FAIL이 불안정해진다.
2. **전체 집합 질의:**
   - §11.2는 "색인 ∪ DB 전체 행, 파일 읽기 없음"이었다.
   - 구현은 G-P05 선읽기로 매 호출 전체 검증한다(mutex 밖). 그 이유는 다음과 같다.
     - 내용 손상 = 관리 실패라는 기존 의미를 지킨다. §11.6의 의미 차이를 `_live`와 writer 경로로 좁힌다.
     - G-P05의 손상 시험(제자리 내용 손상을 포함한 HISTORY 표)을 수정 없이 통과한다.
   - 비용은 `list_sessions`, inventory, admission이 mutex 밖에서 N개 파일을 읽는 것이다. IDX-SCALE은 root 보유만 잰다.
3. **`check_write_allowed`:** §11.2는 "바꾸지 않음"이었다. C00 결정(§12.4 (1))에 따라 색인을 append 판정에도 쓴다.
4. **등록의 세션 상태 확인:** `get_session`(`_live` 재호출) 대신 직접 SELECT한다. 의도는 바로 앞의 `_writer_intent`나 `_live`가 이미 확인했다.
5. **자기 세션 확인 실패의 오류 문구:** `Cannot verify writer deletion intent`(ValidationError)다. Library가 닫힌 뒤의 durable 검사는 기존 문구(`Cannot verify writer deletion generation`)를 그대로 쓴다.
6. **`133b010` 의미 반영(G15 신규 시험만 수정):**
   - G-P05는 살아 있는 녹음 소유자를 첫 삭제 차단 사유(`SESSION_LIVE`)로 둔다. 회귀 1회차에서 G15 시험 4개가 실패했다(§15).
     - HB1 3행의 첫 삭제 사유를 `ACTIVE_READER_OR_WRITER`에서 `SESSION_LIVE`로 고쳤다.
     - HB6 after-failure의 첫 삭제를 `DELETED_LOCAL`에서 `DELETE_PENDING`으로 고쳤다. sealer가 join될 때까지 녹음은 live다.
   - 기존 시험 파일은 고치지 않았다.
   - MU2의 목표 node를 HB1에서 W 표 SEALING 2행으로 옮겼다. HB1에서는 `SESSION_LIVE`가 먼저 막아 MU2가 가려진다.
7. **분모 추가:**
   - IDX-FAIL 14 → 16: 제자리 내용 변경 상태를 더해 §11.6의 수용 차이를 시험으로 고정했다.
   - IDX-HB 4 → 5: DB 투영 실패 행. 색인과 이름 목록만으로 막는지 본다.
   - UNIT +19:
     - 겹침 의도 행 1(§7 MU8 계획)
     - 등록 경로 5: C00 결정 2의 조건. capability만 `verify_bundle`을 생략하고, 동일성 검사는 남는다.
     - append 판정 2: 열린 Library는 색인, 닫힌 Library는 durable 검사
     - fail closed 11(FC): CI와 같은 coverage 검사에서 storage 묶음 여유가 줄어(§15.6), 새 코드의 오류 경로마다 손으로 쓴 기대를 가진 행을 더했다.
       - 같은 mtime tick의 이름 변경
       - 재검증 중의 변경
       - journal 폴더 소실(질의와 capture 모두 거부)
       - 지원하지 않는 DB 상태
       - settle된 이름 목록 캐시와 그 뒤 자기 세션 의도
       - close 뒤 콜백
       - 행 없는 세션의 capability
       - 준비 단계 read-back 불일치
       - 최종 폴더가 이미 있음
       - 게시 중 색인 확인 실패
       - 게시 뒤 stamp 읽기 실패
8. **mutation 추가:** IX1b, 그리고 CO1(append가 등록된 콜백을 무시).
9. **REG 3행:** §4.3은 "결정 승인 시 <50ms"였다. §10.3-3에서 승인됐으므로 assert한다.
10. **§11.6:** 수용 차이를 `_live`·writer 경로로 좁혀 구현했다. 관리 경로는 내용 손상을 계속 감지한다. C00이 수용했다(근거와 한계는 §11.6).
11. **시간 상한과 구조 판정(C00 결정 §15.3 (가)):**
    - 관리·sealer·GUI tick·catalog 경로의 판정 상한을 50ms(`SHORT_BOUND`)에서 0.5초(`HOLD_LIMIT_SECONDS`)로 바꿨다. append 전용 소비자 0.2초는 유지한다.
    - 50ms 이상 보유는 각 MEASURE 행의 `long_holds`에 진단으로만 남는다.
    - 상한을 넓히면 시간으로만 잡던 회귀를 놓칠 수 있다(HEAD 등록은 3,600청크에서 168ms, IX4의 `get_session`은 0.44초). 그래서 기존 행에 구조 판정을 더했다. 분모는 그대로다.
      - REG 3행: 등록 중 catalog descriptor decode 0회, `verify_bundle` 0회
      - IDX-SCALE 16행: root mutex를 쥔 채 journal 파일 읽기 0회(측정 동작과 거부 확인 반복 모두)
    - mutation RG1(겹침 검사를 HEAD의 Python 반복으로 되돌림)을 더했다. 새 구조 판정이 잡는지 본다.

### 14.5 분모 재집계

| 단계 | 집합 | 분모 |
| --- | --- | ---: |
| PART1 | UNIT 25 + HB 28 + CRASH 7 + LAT 10 | 70 |
| PART2 | UNIT 19(겹침 1, 등록 경로 5, append 판정 2, FC 11) + REG 3 + IDX 49(SCALE 16, FAIL 16, HB 5, OPEN 3, UI 4, IO 5) | 71 |
| **합계** | | **141** |

- 분모 대조 node 2개(단위 1, 통합 1)가 누락·중복 0을 확인한다. 그래서 두 파일의 시험 node는 143개다(단위 45, 통합 98).

## 15. PART2 실행 결과(2026-11-23)

- 환경: Windows `.venv` Python 3.13.1, `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, OS TEMP 아래 고유 basetemp, `-W error::ResourceWarning`.
- 모든 실행은 **`git archive 133b010` + G-P15 파일 6개만 덮어쓴 격리 사본**에서 했다. import 경로가 사본 `src`임을 매번 확인했다.
- 작업 트리에 섞여 있는 다른 단위의 미완성 변경(G-P05b, G-P06)은 사본에 들어가지 않는다.

### 15.1 시험

| 실행 | 결과 |
| --- | --- |
| 최종: G15 2파일 + 관련 기존 시험(`test_storage.py`, `test_process_crash.py`, `test_storage_integrity.py`, `test_pcm_storage_oracle.py`, `test_app_service.py`, `test_recording_control.py`, `test_desktop_independent.py`, `test_desktop.py`, `test_unfinished_sessions.py`, `test_unfinished_recovery.py`, `test_cli.py`, `test_cli_finalize.py`, G-P05 5파일, `tests/ui` 전체) | **1476 passed**(597.36s), 실패·오류·skip 0. 사본 `%TEMP%\recoryn-g15-p2final-fde8b1ea573741318fc8a74a266fe3d9`, JUnit sha256 `a55f91e8d23cedd9dcb392d5160518f3f9720a9a98df3155833a565de51bfc2a`, 전체 로그 sha256 `5cc8f6d44bfa80a463ebfc8cde6f4dae20739d02649c0f563928e39e5e0c1774` |
| 재실행: HEAD가 `6072ef1`(G-P05b: `ui/main.py`, `tests/ui/test_pending_deletion_ui.py`, 문서)로 바뀐 뒤 같은 목록 | **1480 passed**(610.07s), 실패·오류·skip 0. 사본 `%TEMP%\recoryn-g15-p2final2-df1ccfb97320466d8b4d001c9efa9213`, JUnit sha256 `11327255cce45fb6ffbcfdaf8c1dcb71ddf91af9fa3be2a728e213b3e3fa15ee`, 로그 sha256 `b0ce2ca930fb575830198ddfaefd64d6c0b2306bd38238586be945930d3f69e3`. 늘어난 4 node는 G-P05b의 UI 시험이다 |
| G15 2파일 | 위 두 실행에서는 132 node(단위 34, 통합 98)가 모두 통과했다. FC 11행을 더한 최종판 143 node(단위 45, 통합 98)는 단위 파일 단독(45 passed)과 CI 동등 실행(§15.6)에서 모두 통과했다 |
| G-P05 5파일(`test_pending_deletions.py` 141, `test_pending_deletion_restart.py` 137, `test_pending_deletion_case_space.py` 6, `test_cli_pending_deletions.py` 39, `tests/ui/test_pending_deletion_ui.py`(HEAD판) 68) | 391 node 모두 수정 없이 통과. 버전 대조 선읽기와 짧은 mutex 보유 동작도 그대로다 |
| 기존 시험 파일 | 수정 없음 |

최종 실행까지의 경과(숨기지 않음):
- 1회차(settle 규칙 전 `library.py`, LF `4297d2bf…`): 1412 passed, 4 failed. 4건 모두 G15 신규 시험이었다(HB1 3행, HB6 after-failure). 원인은 `133b010`의 `SESSION_LIVE` 우선순위다(§14.4-6).
- 그 사이 probe 6으로 stamp의 같은 tick 결함을 찾아 settle 규칙을 넣었다(§14.4-1).
- 2회차(G15 2파일만): 130 passed, 2 failed. 새 append 판정 2행의 fixture 결함이었다.
  - append 전의 writer는 활성이 아니어서 삭제가 바로 끝났다. 그래서 append 뒤 삭제하도록 고쳤다.
  - G-P05에서는 활성 writer도 `SESSION_LIVE`로 보고된다. 기대값을 그에 맞췄다.
- 그 뒤 단위 파일 34 passed, 최종 1476 passed.

### 15.2 측정(최종 실행 로그의 MEASURE 행)

**REG: 기존 청크 n개 뒤 등록의 root 보유**(capability 경로)

| n | PART1(probe 2, HEAD 등록) | PART2 |
| ---: | ---: | ---: |
| 0 | 1.6ms | 3.1ms |
| 900 | 42.4ms | 4.4ms |
| 3,600 | 167.9ms | 11.4ms |

- 겹침 질의는 여전히 n에 비례하지만 기울기가 약 15분의 1이다. 3,600 청크(2시간) 뒤에도 11ms다.

**IDX-SCALE: 완료 삭제 N개에서 각 동작의 root 보유**

| N | `create_session` | `get_session` | `register_chunk` | `list_sessions` |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 4.1ms | 0.9ms | 3.1ms | 0.3ms |
| 100 | 4.6ms | 1.8ms | 3.4ms | 0.8ms |
| 400 | 4.5ms | 1.2ms | 3.4ms | 1.9ms |
| 1,000 | 19.9ms | 2.1ms | 3.9ms | 5.9ms |

- G05R-02의 HEAD 관측은 400건에서 최대 2.6초였다(인용). `create_session` 1,000건의 19.9ms는 commit 1회를 포함한 한 번의 측정값이다.

**IDX-UI: 실시간 12초 + GUI tick 대리(250ms마다 `chunks()`)**

| N | 트랙 | tick 최장 | sealer 최장 | writer 최장 | writer p99 | 거부 | 저장 프레임 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1.8ms | 6.0ms | 15.7ms | 7.8ms | 0 | 576,000 |
| 0 | 2 | 2.0ms | 4.4ms | 12.8ms | 7.6ms | 0 | 1,152,000 |
| 1,000 | 1 | 2.3ms | 3.9ms | 33.1ms | 2.9ms | 0 | 576,000 |
| 1,000 | 2 | 1.8ms | 4.3ms | 10.8ms | 2.8ms | 0 | 1,152,000 |

- G05R-02의 HEAD 관측(인용)은 UI tick 포함 1,000건에서 923블록 거부, 443,040프레임 유실이었다.

**HB4(9행):** 관리 thread 최장 0.5~4.3ms, sealer 최장 3.4~4.4ms, writer 최장 6.4~13.1ms.

**LAT(10행, 최종 실행):** 모든 행에서 소비자 thread의 seal·등록 호출이 0회이고, 저장 = 제출이다.

| 행 | writer 최장 | writer p99 | sealer 최장 | 거부 | FIFO 최대 |
| --- | ---: | ---: | ---: | ---: | ---: |
| LAT-seal0-append0ms | 47.9ms | 8.5ms | 4.6ms | 0 | 0 |
| LAT-seal0.2-append0ms | 14.3ms | 8.2ms | 5.4ms | 0 | 0 |
| LAT-seal1-append0ms | 18.2ms | 7.5ms | 4.0ms | 0 | 1 |
| LAT-seal3-append0ms | 12.9ms | 7.8ms | 4.2ms | 0 | 3 |
| LAT-seal0-append5ms | 54.0ms | 19.6ms | 3.9ms | 0 | 0 |
| LAT-seal0.2-append5ms | 19.5ms | 18.1ms | 35.2ms | 0 | 0 |
| LAT-seal1-append5ms | 20.0ms | 18.1ms | 4.1ms | 0 | 0 |
| LAT-seal3-append5ms | 57.5ms | 18.3ms | 3.9ms | 0 | 2 |
| LAT2-two-tracks-seal0 | 11.2ms | 8.4ms | 5.6ms | 0 | 1 |
| LAT2-two-tracks-seal1 | 14.6ms | 8.0ms | 35.3ms | 0 | 4 |

**C00 결정 (2)·(3)의 재측정: 2트랙 거부**(별도 사본 `%TEMP%\recoryn-g15-measure2-8376c9a8…`)
- 스크립트: `…\scratchpad\g15_measure2.py`(LF `259f32b3…e3a6`)
- 결과: `measure2.jsonl` sha256 `57b88956053df711c329358597564b6ad036fb9b50d2cbbf0b499fd7d0a78af6`

| 측정 | 회차 | 거부 블록 |
| --- | ---: | --- |
| LAT2 2행(2트랙, 1초 청크, 6초) | 5회 × 2행 | 10/10행 0 |
| probe 5(2트랙, 2초 청크, 12초) | 3회 | 3/3회 0. writer 최장 4.6~11.7ms |
| IDX-UI 2트랙 행(최종 실행) | 2행 | 2/2행 0(그중 1행은 완료 삭제 1,000건) |
| PART1 참고(§13.3) | 3회 × 2행 | 0~57블록 |

- 판단:
  - 결정 (1) 뒤 이 PC에서는 2트랙 거부가 안정적으로 0이었다. 그래서 결정 (3)에 따라 LAT2 두 행의 거부 0을 assert로 올렸다. 조건은 append 지연 0이고 seal 지연 ≤1초인 행이며, 1트랙과 같다.
  - **뒤에 되돌렸다(§16.1):** CI 명령(전체 시험 + coverage 추적)에서 IDX-UI 2트랙 행이 3·81블록을 거부했다. 따라서 "안정적으로 0"이라는 승격 조건이 CI 조건에서 성립하지 않는다.
  - 결정 (2)의 재요청(append fsync를 mutex 밖으로)은 하지 않는다. 거부가 남지 않았기 때문이다.

**probe 3 재측정: append 한 번의 비용**(1,000블록)
- 파일: `…\g15probe\probe_append_cost.py`. `--settle` 옵션을 더했다(LF는 §15.5).
- settle 결과: `append_cost_settled.json` sha256 `f145d14f…ca34`

| 구간 | HEAD(§13.3) | PART2, journal 생성 직후(settle 전) | PART2, settle 뒤 |
| --- | ---: | ---: | ---: |
| append 전체 중앙값 | 1.822ms | 1.371ms | 1.178ms |
| `check_write_allowed` 중앙값 | 0.976ms | 0.558ms | 0.332ms |
| `check_write_allowed` p99 | 1.505ms | 0.996ms | 0.755ms |
| fsync 2회 중앙값 | 0.718ms | 0.689ms | 0.744ms |

- settle 뒤 `check_write_allowed` 0.28ms(직접 2,000회 중앙값)의 내역은 다음과 같다.
  - `_check_version` 0.088ms. 그 안의 `_db` 속성 경로 검사가 0.063ms다.
  - journal stamp 0.088ms. 대부분 `safe_path`다.
  - 자기 세션 PK 조회 0.076ms
- 더 줄이려면 journal 경로 캐시와 `_db` 이중 접근 제거로 약 0.15ms를 더 뺄 수 있다. 2트랙 거부가 0이라 이번에는 하지 않았다(후속 선택).

**probe 6: 디렉터리 mtime 해상도**(§14.4-1의 근거)
- 파일: `…\g15probe\probe_dir_mtime.py`, LF `b2a736f9353a30b78e828f1331209575ae56c76f4838074299f37b3541b02041`
- 출력은 터미널에서 확인했다. 결과 파일은 남기지 않았다.

| 위치 | 연속 생성 400회 중 직전과 같은 mtime | 변화 간격 최소 | 변화 간격 중앙값 | 제자리 다시 쓰기가 디렉터리 mtime을 바꿈 |
| --- | ---: | ---: | ---: | --- |
| OS TEMP | 167 | 0.503ms | 1.006ms | 아니오 |
| `D:\project` 아래 임시 폴더 | 304 | 0.504ms | 1.000ms | 아니오 |

- `D:` 측정은 저장소 밖 `D:\project` 아래에 임시 폴더를 만들었다가 지웠다. 저장소 파일은 건드리지 않았다. 그 뒤 측정은 모두 OS TEMP에서만 했다.

### 15.3 경로별 보유 상한과 CI 여유(C00 결정 (3))

- C00 근거: CI 러너는 이 PC보다 1.4~1.7배 느리다(GT-P04 50.2ms 사례).
- 아래 표의 "이 PC 최장"은 이번 최종 실행과 재측정 가운데 최댓값이다.

| 경로 | 상한 | 이 PC 최장 | ×1.7 | 여유(상한 ÷ 최장) |
| --- | ---: | ---: | ---: | ---: |
| append 전용 소비자(LAT·IDX-UI·HB) | 0.2초 | 57.5ms | 97.8ms | 3.5배 |
| sealer(LAT·IDX-UI·HB) | 50ms | 35.3ms | 60.0ms | **1.42배** |
| 관리(HB4) | 50ms | 4.3ms | 7.3ms | 11.6배 |
| GUI tick 대리(IDX-UI) | 50ms | 2.3ms | 3.9ms | 21.7배 |
| IDX-SCALE 각 동작 | 50ms | 19.9ms | 33.8ms | 2.5배 |
| REG | 50ms | 11.4ms | 19.4ms | 4.4배 |

- **sealer 상한의 여유가 부족하다.**
  - sealer는 10행 중 2행에서 35ms대였다. PART1에서도 37ms였다(§13.3).
  - sealer의 mutex 구간은 게시(stat·mkdir·rename·의도 검사)와 등록(insert + SQLite commit)이다. 긴 값은 commit의 fsync이거나, mutex를 쥔 채 GIL을 기다린 시간으로 본다. GT-P04의 50.2ms도 같은 종류의 commit fsync였다.
  - 따라서 1.7배 느린 러너에서는 50ms를 넘을 수 있다(오탐 위험).
- **나머지 경로는 여유가 있다.** append 전용 0.2초 상한도 1.7배 러너에서 약 2배 여유가 남는다.
- **결정 요청(sealer 상한):** 다음 중 하나를 정해 주세요. 바꾸기 전까지 승인대로 50ms를 유지한다.
  - (가) GT-P04처럼 sealer 판정 상한을 0.5초(`MANAGEMENT_HOLD_LIMIT_SECONDS`와 같은 값)로 둔다. 50ms 이상은 진단 기록으로 남긴다.
    - 보존하는 성질: 한 번의 보유가 녹음 큐(2트랙 공유 약 1.28초)를 넘치게 하지 않는다.
    - 구조 검사(소비자의 seal·등록 0회, mutex 밖 검증)는 그대로 assert한다.
    - 검출력: MU7(검증을 mutex 안으로) 변이의 sealer 보유는 §15.4에 적는다.
  - (나) 50ms를 유지하고, CI에서 넘으면 그때 재조정한다.

**C00 결정: (가) 채택.** 시험(`tests/integration/test_seal_mutex.py`)을 다음과 같이 바꿨다. 상한의 근거는 그 파일의 상수 주석에도 적었다.

| 상수 | 값 | 쓰는 판정 | 근거 |
| --- | ---: | --- | --- |
| `HOLD_LIMIT_SECONDS` | 0.5초 | sealer(HB4·LAT·IDX-UI), 관리(HB4), GUI tick(IDX-UI), catalog 동작(REG, IDX-SCALE) | 녹음 큐보다 작다: 2트랙 공유 약 1.28초의 2.5분의 1, 1트랙 2.56초의 5분의 1. 이 PC 최장 35.3ms에 CI 1.7배를 곱해도 60ms라 약 8배 여유다. 시간으로 판정되는 변이보다 작다: MU7은 주입한 1초·3초 이상, IX4는 1.07초(§15.4) |
| `APPEND_ONLY_BOUND` | 0.2초(유지) | append 전용 소비자(HB4·LAT·IDX-UI) | seal이 소비자로 돌아오면 0.4초 이상이다(§2.2). 이 PC 최장 57.5ms(fsync 5ms 주입 행)에 1.7배를 곱하면 98ms라 약 2배 여유다. 구조 판정(소비자의 seal·등록 0회)이 같이 잡는다 |
| `DIAGNOSTIC_SECONDS` | 50ms | 판정 없음 | 50ms 이상 보유를 MEASURE 행의 `long_holds`에 남긴다(GT-P04의 long_holds와 같은 방식) |

- 50ms가 판정에 쓰이던 곳은 모두 정리했다: HB4 2곳, LAT 1곳, REG 1곳, IDX-SCALE 1곳, IDX-UI 2곳. 단위 파일에는 시간 상한이 없다.
- 상한을 넓힌 대신, 시간으로만 잡던 회귀는 구조 판정이 잡는다(§14.4-11).
  - REG: 등록 중 descriptor decode 0회와 `verify_bundle` 0회. HEAD 방식(3,600청크에서 168ms)은 0.5초보다 짧아 시간으로는 놓친다.
  - IDX-SCALE: mutex 안 journal 파일 읽기 0회. IX4의 `get_session`(0.44초)도 0.5초보다 짧다.

### 15.4 mutation

방법:
- 사본: `%TEMP%\recoryn-g15-mut-1e3fa146bb7c4d649c0564d58ef2fa18`(HEAD + G-P15 6파일). sentinel exit 0으로 사본 import를 확인했다.
- 실행 중 HEAD가 `133b010`에서 `6072ef1`(G-P05b)로 바뀌어, 이 사본의 기준은 `6072ef1`이다. 두 commit 사이에는 G15 파일이나 `storage/`·`app/recording.py`의 차이가 없다(문서, `ui/main.py`, `tests/ui/test_pending_deletion_ui.py`만 다르다).
- 정상본: G15 2파일 132 passed. 모든 mutant 뒤 복원 hash가 정상본과 같았다.
- 실시간 행(LAT, IDX-UI, 약 2분)은 그 행을 겨냥한 mutant에서만 돌렸다. 나머지 mutant는 118 node를 실행했다.
- 보고서 sha256: `ef382cf3167f874c24b791bf0881d854ba00f1b7ff2e6188c7b3c3222561466a`

| mutant | 변이 | 실행 node | 실패 | 판정 | 실패 node |
| --- | --- | ---: | ---: | --- | --- |
| MU1 | 게시 단계의 삭제 재검사 제거 | 118 | 4 | 검출 | HB1·IDX-HB의 before-verify·after-verify |
| MU2 | 파일 닫는 순간 비활성(`_sealing` 무시) | 118 | 5 | 검출 | W SEALING 2행, HB3 3행 |
| MU3 | 준비 단계 검증 생략 | 118 | 8 | 검출 | 손상 staging 3행, HB6 3행, verify-once, C3 |
| MU5 | `_drain`이 sealer를 기다리지 않음 | 118 | 25 | 검출 | HB1~HB5 다수 |
| MU6 | `is_live`가 sealer를 보지 않음 | 118 | 0 | **동등**(§13.4와 같은 이유) | — |
| MU6b | sealer가 `hold()` 없이 seal | 118 | 3 | 검출 | HB3 before-register·before-release, IDX-IO4 |
| MU7 | 준비 단계 검증을 다시 mutex 안으로 | 19(LAT·HB4) | 16 | 검출 | LAT 10행, HB4 6행 |
| MU4 | 등록의 mutex 안 의도 재검사 제거 | 118 | 3 | 검출 | HB1 before-register, IDX-HB before-register·projection-failed |
| MU8 | 겹침 검사를 같은 트랙·epoch의 마지막 청크와만 | 118 | 3 | 검출 | 겹침 의도 행, REG n900·n3600 |
| IX1 | 게시가 색인에 세션을 넣지 않음(stamp는 갱신) | 118 | 0 | **동등**(§14.2의 (b)·(c)가 막음) | — |
| IX1b | IX1 + 게시 직후 settle 표시 | 118 | 1 | 검출 | IDX-HB projection-failed |
| IX2 | stamp·이름 비교 제거 | 118 | 5 | 검출 | IDX-FAIL get 5행(tmp·미인식·손상 추가, 의도 삭제, 디렉터리 제거) |
| IX3 | `_live`의 DB 행 합집합 제거 | 118 | 1 | 검출 | IDX-FAIL db_only-get |
| IX4 | 매 호출 전체 재검증(회귀) | 16(IDX-SCALE) | — | 900초 시간 초과. 다시 돌려 검출(아래) | — |
| IX5 | writer 경로가 모든 journal을 엶(HEAD 방식) | 9(IDX-IO·IDX-UI) | 6 | 검출 | IO1·IO2·IO3·IO4, IDX-UI n1000 2행 |
| CO1 | append가 등록된 콜백을 무시(매번 durable) | 118 | 1 | 검출 | append-open-library-index |

- 판정을 다룬 방식(숨기지 않음):
  - **MU8:** 스크립트의 목표 이름을 docstring의 ID(`G15-U-overlap-older-chunk`)로 적어, 자동 판정이 "아니오"로 나왔다. 실제 node(`test_overlap_with_an_older_chunk_of_the_same_track_and_epoch`)는 실패 목록에 있다. 목표 이름을 고쳐 다시 돌렸다(아래).
  - **MU6b:** 계획한 목표 HB1 before-register는 통과했다. G-P05의 `SESSION_LIVE`가 활성 writer 여부와 무관하게 삭제를 먼저 막기 때문이다(MU2와 같은 가림). HB3 2행과 IO4가 검출했다. 목표를 HB3 2행으로 바꿔 다시 돌렸다.
  - **IX5의 IO3:** 이 변이에서는 자기 세션 확인에 주입한 오류 대신 journal 전체 읽기가 먼저 실패해 오류 문구가 달라진다.
  - **MU6과 IX1:** 동등 mutant다. IX1이 살아남는 것은 설계대로다. 세 근거가 겹쳐 있어, 색인 갱신 하나가 빠져도 이름 목록과 DB 행이 막는다. IX1b가 그 겹침이 실제로 일함을 보인다.
**재실행(목표 이름 정정·선택 축소, HEAD `6072ef1`)**
- 사본: `%TEMP%\recoryn-g15-mut-a3df79000e2b4617ac0f5b08345bb1b4`. 정상본 132 passed, sentinel exit 0, 복원 hash 일치.
- 보고서 sha256: `1dd6f12e666bcaf74aa3ec1116105e69f764d1e51513032f3229f4ffe0e80473`

| mutant | 실행 node | 실패 | 판정 | 근거 |
| --- | ---: | ---: | --- | --- |
| MU6b | 118 | 3 | 검출(목표 HB3 2행 모두) | HB3 before-register·before-release, IDX-IO4 |
| MU8 | 118 | 3 | 검출(목표 3개 모두) | 겹침 의도 행, REG n900·n3600 |
| IX4 | 2(IDX-SCALE n1000의 `get_session`·`create_session`) | 2 | 검출 | root 보유 `create_session` 1.066초, `get_session` 0.440초(상한 50ms). 정상본은 같은 행에서 2~20ms |

- IX4의 첫 실행이 시간 초과였던 이유: 이 변이에서는 1,000개 tombstone 각각에 대한 거부 확인이 매번 journal 1,000개를 읽는다. 16행 전체는 900초를 넘었다. 두 행만 고른 재실행은 1,010초 걸렸다(스크립트 시간 제한 1,800초).

- (가) 제안(sealer 상한 0.5초)에서의 MU7: LAT seal1·seal3 행은 1초·3초 지연이 mutex 안으로 들어가므로 0.5초를 넘는다. HB4는 보유 시간이 아니라 "관리가 seal을 기다렸는가"로 판정한다. 따라서 (가)에서도 MU7은 검출된다.

### 15.5 제출 파일과 sha256(LF)

| 파일 | 변경 | sha256(LF) |
| --- | --- | --- |
| `src/recoryn/storage/library.py` | PART2 | `4dd035d128f388acb805ac9eea9faceb6ca5be660e58734cebdeb77180dd0136` |
| `src/recoryn/storage/_coordination.py` | PART2 | `46d76a8f86ef7438a12dea7f5a201d87244b1c89e37707878c47a8e23eabb8c9` |
| `src/recoryn/storage/chunks.py` | PART1 + `issued_descriptor` | `618a0e2a12c2ec1cbacc36fa7f3bb3370663258249ae27689ee2ca83ce63f34f` |
| `src/recoryn/app/recording.py` | PART1 + capability 등록 1줄 | `1b6ee4fd4edacd5750393bf7b07e8c96a28ef1137758ef61ebd58174007e1ea4` |
| `tests/unit/test_seal_phases.py`(신규) | 45 node | `362400d001043230450c55ea225b966a4d148f35d92f3f65c55bc306428becb4` |
| `tests/integration/test_seal_mutex.py`(신규) | 98 node | `d24566a7573d8004fe02b0cd7bf1afdd606dcc43988a24661954efb7ee5dd7ad` |

도구와 probe(scratchpad, 저장소 밖):

| 파일 | sha256(LF) |
| --- | --- |
| `g15_copy.py`(격리 사본 실행) | `de78b044c62865a822a098c767b1428898f7b87b828266247491a45a09c7bd30` |
| `g15_mutation.py`(첫 실행 판) | `96f29e159e319724f226e80b30b4b8ac8ed9a2aa6aee30c015a517af93450aed` |
| `g15_measure2.py` | `259f32b330608b0da75300df7e6482901be1b89b3d05a2579c9c9a9a8b68e3a6` |
| `g15probe/probe_append_cost.py`(`--settle` 추가 판) | `38497bf571262bed8cdfc11be2ab602fcc24da53e3278a18f5483c71e8f8bf7e` |
| `g15probe/probe_two_tracks.py` | `b144ae629ff38e75abb2cac2d8e0a06e5506c96735b10a5de2c7b7209015348a` |
| `g15probe/probe_dir_mtime.py` | `b2a736f9353a30b78e828f1331209575ae56c76f4838074299f37b3541b02041` |
| `g15_mutation.py`(재실행 판) | `597b41df273aff57066b4d2f4f2395983de6f39e8f4292bbe8305965c7f93601` |
| `g15_ci.py`(CI 동등 실행) | `8d3f8ccafc11fce895a095e77a2d8ab030e7d699bcb40207c480221984735065` |

- `g15_mutation.py`의 재실행 판은 첫 실행 판에 목표 이름 정정, IX4 선택 축소, `-s`와 측정 수집, 시간 제한 1,800초를 더한 것이다.
- mutation은 FC 11행을 더하기 전 시험으로 돌렸다. 시험을 더하는 것은 검출을 줄이지 않으므로 §15.4의 판정은 그대로다.
- 이 문서 자체의 hash는 자기 참조를 피하려고 IMPLEMENTATION_READY 보고에 적는다.

### 15.6 CI 동등 실행(정적 검사·전체 시험·coverage 예산)

- C00 요청(G-P06 되돌림 뒤): CI와 같은 명령으로 전 묶음 PASS를 확인한다.
- 방법:
  - `g15_ci.py`가 `git archive 6072ef1` + G-P15 6파일만 덮어쓴 사본에서 `.github/workflows/core.yml`의 core job 단계를 같은 순서·같은 옵션으로 돌린다.
  - 더한 것은 OS TEMP 아래 고유 `--basetemp` 하나다.
  - 사본에는 sentinel 모듈을 넣지 않았다. 그래서 coverage 분모는 HEAD의 `src`와 덮어쓴 파일뿐이다.
  - G15 시험은 원문 코드를 tmp에 써서 `recoryn.*`로 싣지 않는다. CRASH 자식 프로세스는 `PYTHONPATH`로 사본의 실제 `src`를 import한다.
- 사본: `%TEMP%\recoryn-g15-ci-a3145328fe5e48919cfb1f6626bb57cd`

| 단계 | 명령(CI와 같음) | 결과 |
| --- | --- | --- |
| Lint | `ruff check src tests scripts packaging` | 통과 |
| Formatting | `ruff format --check src tests scripts packaging` | 164파일 통과 |
| Types | `MYPYPATH=src mypy src/recoryn scripts packaging` | 84파일 이상 없음 |
| 시험 | `pytest -q -p no:cacheprovider -W error::ResourceWarning --cov=recoryn --cov-branch --cov-report=term-missing --cov-report=json:coverage.json --cov-fail-under=85` | **10085 passed**(1066.72s), 전체 coverage 92.29% |
| 예산 | `python scripts/check_coverage.py coverage.json` | **전 묶음 PASS**(아래) |

| 묶음 | line(예산) | branch(예산) | 판정 |
| --- | --- | --- | --- |
| domain | 100.00%(95) | 100.00%(90) | PASS |
| capture | 99.85%(95) | 98.57%(90) | PASS |
| jobs | 98.89%(95) | 97.47%(90) | PASS |
| **storage** | **96.54%(95)** | **92.16%(90)** | PASS |
| security | 98.09%(95) | 93.95%(90) | PASS |
| content | 99.59%(95) | 98.75%(90) | PASS |
| all | 93.74%(85) | 87.77%(80) | PASS |

- `coverage.json` sha256: `cb6857e19b9873dd2b0cae6c3cd63c79dcbe36c8c7bc6a6f02ba792d66d9a166`
- 단계 로그 sha256: tests `110fba8f…67be`, 예산 `e0254357…908c`
- **storage 묶음의 경과(숨기지 않음):**
  - FC 11행 전 같은 실행(사본 `recoryn-g15-ci-eaf4cfc8…`, 10074 passed)에서 storage는 line 95.66%, branch 90.30%였다. 모두 PASS지만, C00이 알려 준 직전 값(96.30·91.56)보다 여유가 줄었다.
  - 원인은 PART2 새 코드의 fail closed 분기였다(library.py 12줄·9분기, chunks.py PART1 2줄·2분기).
  - FC 11행(§14.4-7)으로 그 줄을 모두 덮어 96.54·92.16이 됐다. 새 코드에 남은 미검사 분기는 `finalize_unfinished`의 admission 뒤 재확인 1개(1259→1260)다. admission이 같은 조건을 먼저 거부하므로, 경쟁 없이는 도달하지 않는다.
- security 묶음 값은 G-P06이 되돌려진 HEAD 기준이다.

### 15.7 미해결 위험과 확인 요청

1. **sealer 보유 상한(해결):** C00이 (가)를 채택했다. 판정 상한은 0.5초이고, 50ms 이상은 진단 기록이다(§15.3).
2. **§11.6 의미 차이(수용):** C00이 수용했다. 근거와 남는 한계는 §11.6에 있다.
   - 기존 의도 파일의 제자리 내용 손상과 다른 세션 DB 행의 손상은 `_live`와 writer 경로가 감지하지 않는다.
   - 관리 경로는 계속 감지한다.
3. **단일 writer 계약 밖의 약화(미검증 한계로 유지)**(§14.3):
   - 시계 가정이 깨지는 볼륨에서는 같은 tick의 외부 변경을 놓칠 수 있다.
   - 대안 A3(주기적 전체 검증)·A4(그런 볼륨에서 settle 끄기 또는 거부)는 구현하지 않았다.
   - settle 규칙(2.5초)의 근거는 이 PC의 NTFS 측정뿐이다. FAT·exFAT·네트워크 볼륨은 미검증이다(C00 결정 (3)).
4. **동등 mutant 2종(MU6, IX1):** 방어 중복이라 살아남는다. 근거는 §13.4·§14.2다.
5. **검증하지 않은 것:** 실장비 캡처, CI 러너에서의 G15 시간 측정, 전원 장애 내구성(I5는 fsync 순서·횟수 유지만 주장), 3,600청크를 넘는 세션, 완료 삭제 1,000건을 넘는 라이브러리
6. **후속 선택(성능):** append 판정에서 journal 경로 캐시와 `_db` 이중 접근 제거로 약 0.15ms를 더 줄일 수 있다(§15.2). 이 PC에서는 2트랙 거부가 0이라 이번에는 하지 않았다. CI 조건의 2트랙 여유는 §16.1에 있다.
7. **작업 과정 고지:** probe 6의 `D:` 측정이 저장소 밖 `D:\project` 아래에 임시 폴더를 만들고 지웠다(§15.2). 저장소와 다른 작업자 파일은 건드리지 않았다.

## 16. FINAL_READY 반영과 검증(HEAD `68fbbda`)

- 기준: HEAD `68fbbda`(G-P06 push). `6072ef1..68fbbda`는 G15 파일과 `storage/`·`app/recording.py`를 바꾸지 않는다.
- 모든 실행은 `git archive 68fbbda` + G-P15 7파일(코드 4, 시험 2, 이 문서)만 덮어쓴 격리 사본에서 했다. 이 문서는 시험이 읽지 않는다. 사본에 들어간 문서는 실행 시점의 판이다.

### 16.1 바꾼 것

1. **시간 상한(C00 결정 (가))**과 **구조 판정:** §15.3과 §14.4-11에 적었다. 분모는 그대로다(141 + 대조 2).
2. **2트랙 거부 assert를 측정으로 되돌림(C00 결정 (3)의 조건):**
   - 경과: 첫 CI 동등 실행(사본 `%TEMP%\recoryn-g15-ci-3d1d996cee294f0287610a76b52cc67b`, 15172 node)에서 2 failed였다. 두 행 모두 보유는 짧았고(`long_holds` 없음), 거부만 났다.

     | 행 | 거부 | 저장 프레임 | writer 최장 | sealer 최장 |
     | --- | ---: | ---: | ---: | ---: |
     | `G15-IDX-UI-n0-tracks2` | 3 | 1,150,560 | 33.7ms | 27.2ms |
     | `G15-IDX-UI-n1000-tracks2` | 81 | 1,113,120 | 23.4ms | 5.2ms |

   - 해석:
     - coverage 줄 추적 아래에서는 소비자의 append당 비용이 커진다. 그래서 초당 200 append(2트랙)의 여유가 없다.
     - n1000 행은 tombstone 파일을 녹음 직전에 만들었다. 그래서 처음 2.5초 동안 append마다 이름 목록(1,000항목)을 비교한다(settle 전). 시험 fixture가 만든 조건이지만, 실제로도 삭제 직후 2.5초 동안 같은 비용이 든다.
     - 같은 사본·같은 명령의 앞선 두 실행(`6072ef1`)에서는 이 행들이 통과했다. coverage 없는 실행에서는 모든 회차가 0이었다.
   - 결정 (3)은 "안정적으로 0이면 assert"였다. CI 조건에서 그 조건이 깨졌으므로 2트랙(LAT2 2행, IDX-UI 2행)의 거부를 다시 측정값으로 돌렸다.
   - 유지하는 assert:
     - 1트랙 행의 거부 0. coverage 실행을 포함해 모든 회차에서 0이었다.
     - 모든 행의 보존 조건: 저장 프레임 = (제출 블록 − 거부 블록) × 480
     - 보유 상한, 구조 판정
   - 2트랙 처리량을 CI 조건에서도 0으로 만들려면 소비자 비용을 더 줄여야 한다. 후보는 §16.4에 있다.

### 16.2 mutation(새 상한, HEAD `68fbbda`)

- 사본: `%TEMP%\recoryn-g15-mut-b67b861b4aac46309fbc6392060b741a`. 정상본 143 passed, sentinel exit 0, 복원 hash 일치.
- 보고서 sha256: `1ebf23bb17da84ee24fa554a7e235e154f04834c2d72f5fecf13090b1a44b7b1`
- 이 mutation은 2트랙 되돌림 전 시험판(LF `676f57aa…8b72`)으로 돌렸다. 되돌림은 2트랙 거부 assert만 측정으로 바꾼다. 아래 mutant의 검출 node는 어느 것도 2트랙 거부 assert에 기대지 않는다.

| mutant | 실행 node | 실패 | 판정 | 근거(측정) |
| --- | ---: | ---: | --- | --- |
| MU7(검증을 mutex 안으로) | 19(LAT·HB4) | 11 | 검출 | HB4 6행(관리가 seal을 기다림, 구조). LAT seal1·seal3 4행과 LAT2-seal1의 sealer 보유 1.17~3.20초 > 0.5초 |
| IX4(매 호출 전체 재검증) | 16(IDX-SCALE) | 6 | 검출 | mutex 안 journal 읽기 100~2,000회(구조, n100부터). n1000 보유 `create_session` 1.054초·`get_session` 0.518초 |
| RG1(겹침 검사를 HEAD의 Python 반복으로) | 29(REG 포함) | 2 | 검출 | REG n900·n3600의 descriptor decode 900·3,600회(구조). 보유 37ms·152ms는 0.5초보다 짧다. 시간 판정만으로는 놓치는 회귀다 |
| MU8(겹침 검사를 마지막 청크와만) | 129 | 3 | 검출 | 겹침 의도 행, REG n900·n3600 |

- **MU7 자동 판정이 "아니오"인 이유:**
  - 미리 정한 목표 중 LAT seal0.2-append0ms 행은 sealer 보유 0.366초로 새 상한 0.5초 아래다. (가)를 고를 때 예상한 결과다(§15.4 끝).
  - 그 대신 seal1·seal3 행과 HB4가 검출한다. 목표 선정의 문제이고 검출력의 문제는 아니다.
- 합계(정정): 첫 실행은 **16종**이었다(§15.4 표의 행 수). 앞선 보고의 "17종 중 15종"은 잘못 센 것이다. RG1을 더해 지금은 17종이다.
  - 검출 15종: MU1~MU5, MU6b, MU7, MU8, IX1b, IX2~IX5, CO1, RG1
  - 동등 2종: MU6, IX1

### 16.3 시험·회귀·CI 동등 실행

| 실행 | 시험판 | 결과 |
| --- | --- | --- |
| 관련 회귀(§15.1 목록) | 2트랙 되돌림 전(`676f57aa…`) | **1547 passed**(678.65s), 실패 0. 사본 `%TEMP%\recoryn-g15-g15final-f78bc9a87d7d4672b6fee2d8e17bc6bf`, JUnit `02a44b34…c452` |
| CI 동등 1회차 | 되돌림 전 | 15172 node 중 2 failed(§16.1). 예산은 전 묶음 PASS(storage 96.54·92.16) |
| G15 2파일(최종판, `-s`로 측정 수집) | 최종 | **143 passed**(268.76s). 사본 `%TEMP%\recoryn-g15-g15final2-d4af038b9e774b06851b21338edb6f71`, JUnit `6c6d0bb90b7a87b266f5918599e12ed635048020a4d11885c48ec81cceccb2ea`, 로그 `5d3d0de9e5709a35b10bad040f88d929df6393ea5c1ea79f5cb4ed26334c6923`. 2트랙 4행 모두 거부 0. 모든 MEASURE 행의 `long_holds`가 비었다(50ms 이상 보유 0) |
| CI 동등 2회차(최종판) | 최종 | 아래 표 |

CI 동등 2회차(사본 `%TEMP%\recoryn-g15-ci-d8f15f43aafb4ef0bfd1e215a15dadd5`, `g15_ci.py`)의 결과:

| 단계 | 결과 |
| --- | --- |
| Lint / Formatting / Types | 통과 / 170파일 통과 / 86파일 이상 없음 |
| 시험(CI 명령, coverage 포함) | **15174 passed**(1193.18s), 실패 0, 전체 coverage 92.57% |
| 예산 `check_coverage.py` | **전 묶음 PASS** |

| 묶음 | line(예산) | branch(예산) |
| --- | --- | --- |
| domain | 100.00%(95) | 100.00%(90) |
| capture | 99.85%(95) | 98.57%(90) |
| jobs | 98.89%(95) | 97.47%(90) |
| **storage** | **96.54%(95)** | **92.16%(90)** |
| security | 98.11%(95) | 94.43%(90) |
| content | 99.59%(95) | 98.75%(90) |
| all | 93.98%(85) | 88.29%(80) |

- `coverage.json` sha256 `7317bd69fdd2ba1641ee69b1d6a9d826b7f129993faa6c5a80fbfe1e4a15426b`. 시험 단계 로그 `6c161251…abfa2`, 예산 로그 `29032836…aa01`.

### 16.4 남은 위험과 후속 후보

1. **CI 조건의 2트랙 처리량:** 거부를 측정으로 되돌렸다(§16.1). 후보는 다음과 같다(C00 결정 대상).
   - (a) append 판정 경로 비용 축소: journal 경로 캐시, `_db` 이중 접근 제거. 약 0.15ms 절감(§15.2)
   - (b) settle 창을 파일 시스템 해상도에 맞춤: 미세 mtime이면 약 0.1초, 짝수 초 mtime이면 2.5초. 삭제 직후의 이름 목록 비용 구간이 줄어든다.
   - (c) 결정 4(append fsync를 mutex 밖으로) 재검토
2. **§11.6 수용 범위의 한계**(외부 도구가 journal을 직접 바꾸는 경우): §11.6에 남겼다.
3. **미검증:**
   - settle 규칙의 FAT·exFAT·네트워크 볼륨
   - CI 러너에서의 G15 시간 측정
   - 실장비 캡처
   - 전원 장애 내구성
   - 3,600청크 또는 완료 삭제 1,000건을 넘는 규모

### 16.5 최종 제출 파일과 sha256(LF)

| 파일 | sha256(LF) |
| --- | --- |
| `src/recoryn/storage/library.py` | `4dd035d128f388acb805ac9eea9faceb6ca5be660e58734cebdeb77180dd0136` |
| `src/recoryn/storage/_coordination.py` | `46d76a8f86ef7438a12dea7f5a201d87244b1c89e37707878c47a8e23eabb8c9` |
| `src/recoryn/storage/chunks.py` | `618a0e2a12c2ec1cbacc36fa7f3bb3370663258249ae27689ee2ca83ce63f34f` |
| `src/recoryn/app/recording.py` | `1b6ee4fd4edacd5750393bf7b07e8c96a28ef1137758ef61ebd58174007e1ea4` |
| `tests/unit/test_seal_phases.py`(45 node) | `362400d001043230450c55ea225b966a4d148f35d92f3f65c55bc306428becb4` |
| `tests/integration/test_seal_mutex.py`(98 node) | `23af1e55ad509403aafb8b2bfd69c3ff5c3af05d1fc91245f31e1c8c0ef7cae9` |

- 코드 4파일과 시험 2파일은 §16.3의 최종 두 실행에 덮어쓴 hash와 같다.
- 이 문서의 hash는 FINAL_READY 보고에 적는다. 사본에 들어간 문서는 그보다 앞선 판이다. 시험은 문서를 읽지 않는다.
- 도구의 최종판(scratchpad, 저장소 밖, 7파일 덮어쓰기):

  | 파일 | sha256(LF) |
  | --- | --- |
  | `g15_mutation.py`(RG1 추가) | `b564bb5bfb7b895a1395b3cdfe5426d9acfc31289fece15f917e64ca1e4e38dc` |
  | `g15_ci.py` | `f83c2c08850f6bdb98fffb931d1e9ce80a0a7157b1a178e558b2f9b5fb2375ff` |
  | `g15_copy.py` | `8d0aec029dd57b86885a0b78d911ba4f8b6f68ea8adc4f839eaf6ba39912f016` |

## 17. G-P15b: 독립 검토 S3 4건과 main CI 실패 반영(기준 HEAD `90c6123`)

- 입력은 세 가지다.
  - G-P15 push `90c6123`
  - 독립 검토 `docs/reviews/g15-seal-mutex-review.md`(LF `4f7bf3f9…6a87`): S0·S1·S2 0, S3 4(G15R-01~04)
  - main CI run 45234308753: core 3.11·3.13 실패, optional-runtime 성공
- C00 배정 범위는 `storage/chunks.py`, `app/recording.py`, 신규 시험 2파일, 이 문서다.
  - `storage/library.py`는 G-P07이 수정 중이어서 건드리지 않았다.
  - 격리 사본은 `library.py`·`_coordination.py`를 HEAD에서 가져오고, G-P15b 5파일만 덮어쓴다(`g15_copy.py` 등의 목록을 그렇게 바꿨다).
- C00 결정에 따라 CI 실패에 대해서는 제품 코드를 바꾸지 않았다. append fsync의 처리량 한계는 후속 G-P17(내구성 단위 재검토)로 넘어간다.

### 17.1 검토 발견의 수정

| 발견 | 원인 | 수정 | 고정 시험 | 검출 변이 |
| --- | --- | --- | --- | --- |
| G15R-01 | `SealedChunk.descriptor`가 쓰기 가능한 공개 속성이었다. `issued_descriptor`는 그 값을 그대로 돌려줬다. 그래서 descriptor를 바꾼 capability가 손상된 고아 묶음을 검증 없이 등록시켰다 | `chunks.py`. ① descriptor를 읽기 전용 property로 바꿨다(slot `_descriptor`). ② 발급할 때 writer가 봉인한 descriptor를 `_sealed`에 기록한다. `_capability`와 같은 `_writers_lock` 구간에서 한다. ③ `_bound`가 `candidate._descriptor is writer._sealed`를 요구한다. ④ `issued_descriptor`는 호출자가 넣은 값이 아니라 `writer._sealed`를 돌려준다. root 조건은 그대로다. `library.py`는 바뀌지 않는다. 바뀐 capability는 None을 받아 기존 전체 검증 경로(`verify_bundle`)로 간다 | 단위 BINDING 3행: 읽기 전용, `object.__setattr__`로 우회한 바꿔치기 → ValidationError·catalog 0, 다른 root의 같은 상대 경로에 둔 손상 사본 → ValidationError·catalog 0 | R5(root 조건 제거), B1(결속 제거 + 호출자 값 반환 = 원래 결함) |
| G15R-02 | 소비자 thread 시작이 실패하면 이미 시작한 sealer가 `_STOP`을 받지 못해 남았다. 세션은 live로 고착되고 프로세스 종료가 멈췄다 | `recording.py`. 두 시작을 한 `try`에 넣었다. 실패하면 살아 있는 sealer에 `_STOP`을 넣고 join한다. 캡처 큐를 닫고 두 thread 핸들을 None으로 둔다 | 통합 START 2행(소비자·sealer 시작 실패). RuntimeError, `recoryn-*` thread 0, `is_live()` 거짓, `join_writer` 무동작, 복구 `CREATED`, 삭제 `DELETED_LOCAL`(HEAD `0d846d6`와 같음) | S1(정리 제거): 두 행 실패. 그 뒤 남은 non-daemon sealer 때문에 pytest 프로세스가 끝나지 않아 1,800초 시간 초과로 종료됐다(G15R-02 증상 그대로) |
| G15R-03 | sealer 오류 경로의 계약 oracle(HB6의 staging 보존·검증된 prefix만 복구, §3.4의 FIFO 잔여 writer abort)이 시험에 없었다 | 제품 변경 없음. 동작은 검토자 probe대로 맞았다 | ① HB6R: 둘째 청크 블록 5의 바이트를 검증 직전에 뒤집는다. 실행 중 catalog [(0,2)], 게시 1, staging 1, INTERRUPTED. 복구 뒤 [(0,2),(3,4)], `STAGING_TAIL_NOT_ADOPTED`, 재복구 0, 채택 바이트 = 블록 3·4. ② FIFO-abort: 청크 1이 준비 전에 멈췄다가 실패한다. 그동안 청크 2~4는 FIFO(qsize 3)에, 블록 12~13은 열린 writer에 있다. 실패 뒤 INTERRUPTED, 게시·catalog 0, writer 5개 모두 비활성, staging 5개 보존. 복구 프레임 = append 14블록×4 = 56, 바이트 일치, 재복구 0 | R10(FIFO writer abort 제거) |
| G15R-04 | capture 경로 이름 목록 캐시의 settle 조건을 고정하는 시험이 없었다 | 제품 변경 없음 | 단위 FC 1행: 외부 `ext.json`이 생기면 settle 전 stamp에서 이름 목록을 한 번 만든다. 그다음 자기 세션 의도 파일을 같은 tick에 둔다(디렉터리 mtime 복원). 그러면 다음 append가 거부된다 | R16(`library.py`의 `cached[3]` 조건 제거, 사본에서만) |

### 17.2 main CI 실패와 판정 정정(C00 결정)

- **실패:** `test_injected_latency_keeps_the_root_mutex_short`의 714행 `assert measurement["writer_root_max_s"] < APPEND_ONLY_BOUND`(0.2초)다.
  - 3.13: seal3-append0ms 0.26, seal0-append5ms 0.59, seal0.2-append5ms 1.04, seal1-append5ms 0.69, seal3-append5ms 0.23, LAT2-two-tracks-seal0 0.50초
  - 3.11: seal3-append5ms 0.81초
  - 예를 들어 seal0.2-append5ms 1트랙은 writer p99 0.79초, sealer 최장 0.14초, 거부 46블록이었다. 소비자의 seal·등록 호출은 0이었다.
- **원인:** CI 디스크에서는 소비자 append의 mutex 안 fsync(블록당 2회, C00 결정 4)만으로 보유가 0.2~1초가 된다. 그래서 1트랙도 거부가 난다. seal을 소비자 밖으로 옮긴 G-P15의 성질(소비자 seal·등록 0, sealer 보유 짧음)은 CI에서도 성립했다.
- **정정:**
  - LAT·LAT2·HB4·IDX-UI·IDX-IO에서 소비자(append) 보유와 거부 수를 측정값으로만 기록한다. `APPEND_ONLY_BOUND`와 1트랙 거부 0 assert는 없앴다. IDX-IO의 "거부 0" 판정도 같은 원칙으로 측정값이 됐다. 이 행의 목적은 "녹음이 멈추지 않음(`storage_failed` 거짓)"이고, 그 판정은 남는다.
  - 판정은 다음으로 한다.
    - **구조:** 소비자 thread의 seal·등록·검증(`_verified`)·decode(`ChunkDescriptor.from_dict`) 호출 0, 어느 thread든 root mutex를 쥔 채 deletion journal 파일 읽기 0, seal·등록은 sealer가 했다(LAT에서 seal 수 = 등록 수 ≥ 1)
    - **sealer 보유:** 0.5초 상한(`HOLD_LIMIT_SECONDS`)
    - **보존:** `assert_conserved`. 지속 capture health의 트랙별 수락 + 탈락 = 제출, 탈락 = 거부 블록, 모든 gap은 `QUEUE_DROP`이고 그 프레임 합 = 탈락, 저장 프레임 = 수락 프레임 합
  - 관리·GUI tick·catalog 경로의 0.5초 상한과 HB·IDX의 결과 판정은 그대로다.
- **이 PC의 근거(주입 지연 없는 행, 측정 기록으로 남김):**
  - §15.2와 재측정에서 1트랙은 모든 회차가 거부 0이었다. LAT seal0-append0ms, IDX-UI 1트랙 n0·n1000, IDX-IO 4행이다.
  - 2트랙도 이 PC 단독 실행에서는 0이었다. LAT2 10/10행, 12초 probe 3/3회, IDX-UI 2트랙이다.
  - 소비자 최장 보유는 지연 없는 행에서 6~48ms였다. 이것은 CI 디스크에서의 보장이 아니다.

### 17.3 관찰 두 가지에 대한 판단

1. **외부 손상으로 색인이 무효일 때 GUI tick의 root 보유 0.50~0.60초**(검토 §5)
   - 원인: 미인식 항목 등으로 `_read_journal`이 실패하면 색인은 None으로 남는다. 그러면 `_live`(GUI tick의 `chunks()`)가 호출마다 `_refresh_intent_index`로 journal 전체를 root mutex 아래에서 다시 검증한다. 계약 §11.2의 fail closed 동작이다.
   - 판단: 이번에는 고치지 않는다(`library.py`는 G-P07 작업 중). 영향은 외부 손상이 있는 열화 상태에 한정되고, 녹음은 계속된다(capture 경로는 이름만 본다, 검토 §5 거부 0). G15 시험은 이 상태의 보유를 판정하지 않는다. IDX-FAIL은 결과만 본다.
   - 후속 제안(C00 결정):
     - (가) **실패 결과 음성 캐시(권고):** settle된 stamp에서 전체 검증이 실패하면, 같은 stamp 동안 재검증 없이 곧바로 `DELETION_HISTORY_UNAVAILABLE`로 답한다(stat 1회, fail closed 유지). 항목이 추가·삭제되어 stamp가 바뀌거나 다시 열면 재검증한다. 한계는 제자리 내용 수정으로 손상을 고친 경우다. 다시 열기 전까지 실패가 이어지지만 fail closed 쪽이다.
     - (나) 전체 재검증을 G-P05 선읽기처럼 mutex 밖으로 옮긴다. `_live` 호출자가 mutex를 쥔 채 부르므로 구조 변경이 크다.
     - (다) UI tick 백오프: 이력 확인 불가를 본 tick이 다음 `chunks()` 호출을 늦춘다. `ui/main.py`는 G-P07 소유다.
2. **GC-P02 구조 판정과 `_live`의 journal 이름 목록**
   - 사실: GC-P02(`tests/integration/test_pending_deletion_restart.py`)는 관리 thread가 root mutex를 쥔 동안 `Path.iterdir`·`os.scandir`·`os.listdir`·`remove_tree` 호출 0을 판정한다.
   - G15의 `_index_current`는 settle 전 stamp에서 `os.scandir`로 journal 이름 목록을 mutex 안에서 만든다(`_live`, `_publish_intent`, capture 경로). 지금 GC-P02의 관리 동작은 선읽기만 써서 충돌하지 않는다(`90c6123` 정확한 tree 15178 PASS).
   - 위험: 앞으로 `_live`를 거치는 관리 경로를 같은 판정에 넣거나, journal이 바뀐 직후(settle 전) 관리 thread가 `_live`를 부르면 판정이 실패한다. 실패는 거짓 양성이다. 열거는 이름만이고 항목을 열지 않으며, 1,000항목에 약 0.74ms다.
   - 선택지(C00 결정):
     - (가) 판정 규칙에 "journal 이름 목록 1회(항목 열지 않음)"를 예외로 둔다.
     - (나) 이름 목록을 mutex 밖에서 만들고, mutex 안에서는 stamp만 대조한다. 외부 변경에 대한 보장은 지금과 같다. settle 전에는 다음 질의가 다시 목록을 본다. in-process 게시와 경쟁하면 이름이 달라 재검증 쪽으로 떨어진다. `library.py` 변경이므로 G-P07 뒤 별도 단위다.
     - (다) 판정 범위를 넓힐 때 함께 정한다.
     - 권고는 (나)를 후속으로 두되, 그전까지 (가)를 적용하는 것이다.

### 17.4 분모와 mutation

- 분모는 141에서 **149**가 됐다.
  - 단위 +4: BINDING 3, FC 11→12
  - 통합 +4: START 2, HB6R 1, FIFO-abort 1
  - 대조 node 2개를 더한 시험 node는 **151**이다(단위 49, 통합 102).
  - 판정 정정은 행을 줄이거나 늘리지 않았다.
- mutation(사본 `%TEMP%\recoryn-g15-mut-dc4d6135d9524399844608c7109658cb`, HEAD `90c6123` + G-P15b 5파일, `library.py`는 HEAD판, 보고서 `bb3454d0…fed8`):
  - 정상본 151 passed, sentinel 0, 복원 hash 일치
  - 이 사본은 §17.2 판정 정정 전의 시험판이다. 아래 검출 node는 정정과 무관하다.

| 변이 | 대상 | 결과 | 잡은 node |
| --- | --- | --- | --- |
| R5(검토자) | `issued_descriptor`의 root 조건 제거 | 검출 | `G15-U-reg-other-root-verifies` |
| B1 | 결속 제거 + 호출자 descriptor 반환(원래 G15R-01) | 검출 | `G15-U-reg-swapped-descriptor-verifies` |
| R10(검토자) | 실패 뒤 FIFO writer abort 제거 | 검출 | `test_sealer_failure_aborts_every_queued_writer_and_loses_no_appended_block` |
| S1 | 시작 실패 정리 제거(원래 G15R-02) | 검출(JUnit: START 2행 실패 `assert ['recoryn-sealer-s'] == []`). 남은 sealer 때문에 프로세스가 끝나지 않아 스크립트는 TIMEOUT으로 기록했다 | START 2행 |
| R16(검토자) | capture 이름 목록 캐시가 settle 전 목록 재사용 | 검출 | `G15-U-fc-unsettled-listing-not-reused` |

### 17.5 실행 결과

- 모든 실행은 `git archive 90c6123` + G-P15b 5파일 사본에서 했다.
  - 하위 프로세스(CRASH 자식)를 포함해 `PYTHONPATH`를 사본 `src`로 고정했다. `.venv`의 editable 설치가 작업 트리 src를 불러오지 않도록 하기 위해서다.
  - `library.py`·`_coordination.py`는 HEAD판이다.

| 실행 | 결과 |
| --- | --- |
| G15 2파일(`-s`, 측정 수집) | **151 passed**(270.87s). 사본 `%TEMP%\recoryn-g15-g15b-46b3ebc7bb094136bd3ae44afa76c19a`, JUnit `c7fc990e…a8dcf`, 로그 `1c8d3565…d024`. 주입 지연 없는 행은 모두 거부 0이었다: LAT 1트랙·2트랙, IDX-UI 4행, IDX-IO 3행 |
| 느린 디스크 흉내(`g15_slowdisk.py`, plugin `g15_slow_sync.py`가 모든 `chunks.sync` 앞에 지연) | 아래 표. **모든 행 통과**. 결과 `slowdisk.jsonl` sha256 `d342e2dafff9f602b63e750cdab438c2018673d54f773f08123275a2af0608ab`, 사본 `%TEMP%\recoryn-g15-slowdisk-a389f659622a46efb87c475782a49b87` |

| sync 지연 | 실행 행 | 통과 | 소비자 최장 보유 | sealer 최장 | 관리 최장(HB4) | GUI tick 최장 | 거부 블록 | 소비자 seal·등록·검증·decode / mutex 안 journal 읽기 |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 50ms | LAT 10, HB4 9, IDX-UI 4 | 23/23 | 0.109~0.151초 | 3.5~36.2ms | 0.5~3.1ms | 1.7~2.7ms | 285~2,030 | 모두 0 / 0 |
| 100ms | LAT 10, HB4 9 | 19/19 | 0.210~0.221초 | 3.1~5.5ms | 0.6~4.0ms | — | 314~914 | 모두 0 / 0 |
| 200ms | LAT seal0-append0ms, LAT2-seal0, HB4-inventory 3 | 5/5 | 0.410~0.421초 | 3.2~5.3ms | 0.5~0.6ms | — | 329~929 | 모두 0 / 0 |

- 해석:
  - 소비자의 보유는 지연의 약 2배(append당 fsync 2회)로 디스크를 그대로 따른다. CI의 0.23~1.04초와 같은 종류이며, 거부도 그만큼 난다.
  - 그래도 새 판정은 흔들리지 않았다.
    - 구조: 소비자는 seal·등록·검증·decode를 하지 않는다.
    - sealer·관리·tick 보유는 짧다.
    - 보존: 모든 탈락이 QUEUE_DROP gap으로 기록되고, 저장 = 수락이다.
  - 이 처리량 한계는 G-P17(append fsync의 위치·묶음, 전원 장애 창)의 근거다.

| 실행 | 결과 |
| --- | --- |
| 관련 회귀(§15.1 목록: G15 2파일 + storage·crash·app service·desktop·G-P04·G-P05 5파일·CLI·`tests/ui` 전체) | **1555 passed**(622.10s), 실패 0. 사본 `%TEMP%\recoryn-g15-g15bregress-15d1bdb99cba4a959f663aa7bfcc64de`, JUnit `33a942a4…6534`, 로그 `b7bb65b4…362d` |
| CI 동등(`g15_ci.py`: core job 순서·옵션, `--basetemp`만 추가) | lint 통과, format 170파일 통과, mypy 86파일 이상 없음. 시험 **15186 passed**(1173.26s), 전체 coverage 92.64%. 사본 `%TEMP%\recoryn-g15-ci-ad66511d74b04c2b86b0737cb96f0f71`, `coverage.json` `3f37a52c…5564` |
| coverage 예산 | **전 묶음 PASS**: domain 100.00/100.00, capture 99.85/98.57, jobs 98.89/97.47, **storage 96.56/92.16**, security 98.11/94.43, content 99.59/98.75, all 94.03/88.40(line/branch %) |

### 17.6 제출 파일과 sha256(LF)

| 파일 | G-P15b 변경 | sha256(LF) |
| --- | --- | --- |
| `src/recoryn/storage/chunks.py` | capability 결속(G15R-01) | `e289f3fd8b3f83b58b059cd537211eb12de2007b198e4cade03dd26dce4df6d5` |
| `src/recoryn/app/recording.py` | 시작 실패 정리(G15R-02) | `7a379d10ad794066cb62177c99316535f4138d77eeadee5e123c240488680c29` |
| `tests/unit/test_seal_phases.py` | BINDING 3, FC +1(49 node) | `b006ee9aa1394143d6090d08b8bec0e849dc654e885b62b60cca43bc9fe319e1` |
| `tests/integration/test_seal_mutex.py` | START 2·HB6R·FIFO-abort, CI 판정 정정(102 node) | `9c5cfc918a5031764bef654970663aba1eda498af5f45f76e64ec6c22281113e` |

도구(scratchpad, 저장소 밖):

| 파일 | sha256(LF) |
| --- | --- |
| `g15_copy.py`(5파일 덮어쓰기) | `97213258fb8d32e26feae1406c7e9e429ebac6c14a44191f85e33968b89510ab` |
| `g15_mutation.py`(R5·B1·R10·S1·R16) | `dbef867f37b843db87ec43a5f2970e0ab07be449a350323d0d88dc3be103c801` |
| `g15_ci.py` | `e0ff4502bbf44e5eea4c4d4b07baa6edcfdffedeef605f04f08e028c0764be2e` |
| `g15_slowdisk.py` | `fd60b3f9f3872a5262fd78103ea10cf66be07521d6dabb2c0f13460e9907b0f3` |
| `g15_slow_sync.py`(pytest plugin) | `a19cb6ea3741508e9e0a89f41bd94490234c76e7e7e805dc944c000433dd14d3` |

- `storage/library.py`·`storage/_coordination.py`는 G-P15b에서 바꾸지 않았다. 작업 트리의 `library.py` 차이는 G-P07의 것이며, 모든 사본은 HEAD판을 썼다.
- 이 문서의 hash는 G15b READY 보고에 적는다.

## 18. CI-TIMING-01: sealer 보유 판정을 귀속 보유로(기준 main `8e4e533`)

- **배정:** root r64·r70. 작성 rcy-claude-p8. 시험만 바꾼다(`tests/integration/test_seal_mutex.py`). 제품 코드는 바꾸지 않는다.
- **근거 문서:**
  - 분석 `build/ci-timing-01/r2/analysis.md`
  - 비작성자 검토 R1 `build/ci-timing-01/review-root-r1/report.md`
  - 판정 `build/ci-timing-01/decisions-r2.json`(D-1 (B) 채택)
- **실패:** `test_injected_latency_keeps_the_root_mutex_short`의 sealer 판정(`sealer_root_max_s < 0.5`)이 원격 CI에서 세 번 실패했다.
  - CODEC gate `d2c4f07` core 3.11, `G15-LAT2-two-tracks-seal1`: 3.6145초, 거부 378
  - G-P12c 후보 `dbff6b4` core 3.13, `G15-LAT-seal1-append0ms`: 0.5177초, 거부 105
  - GS-P03b 후보 `7a849e2` core 3.13, `G15-LAT-seal0-append5ms`: 0.8243초, 거부 164
  - 세 commit 모두 이 시험과 seal 경로를 바꾸지 않았다.

### 18.1 무엇을 재고 있었나

- `RootHoldMeter`는 바깥쪽 acquire가 돌아온 때부터 마지막 release까지를 **벽시계**로 잰다. 그 구간에는 lock 안의 CPU 작업과 함께 lock 안의 디스크 대기, GIL 대기, OS 선점이 모두 들어간다.
- sealer는 설계상 root를 쥔 채 다음 일을 한다.
  - descriptor 생성·쓰기(fsync는 lock 밖), mkdir, rename
  - 등록의 SQLite 트랜잭션: WAL commit(`synchronous=FULL`), 자동 checkpoint 포함
- CI에서 길어진 원인은 **이 commit이 가장 유력하지만 성분별로 측정하지는 않았다.** 같은 기전이 관리 경로에서 진단된 적이 있다(D24 `build/g04-f3-ci-d24-diagnosis`, root 안 commit 지연 3.54초).
- G15가 lock 밖으로 옮긴 것(fsync, 재검증 `_verified`, 해시, decode)은 정상 코드에서 lock 안에 없다. 소비자의 블록당 fsync도 G-P17a 이후 root 밖이다.

### 18.2 바꾼 판정

- **귀속 보유(판정):** LAT의 sealer 상한 0.5초(`HOLD_LIMIT_SECONDS`, 값 그대로)를 **벽시계 − 그 보유 안의 실제 SQLite 호출 구간 합**에 적용한다. `test_unfinished_recovery.py`의 관리 귀속 보유와 같은 방식이다(`db2edae`). SQLite 호출은 `library._connection`을 감싼 `SQLiteCallMeter`가 잰다.
- **보유별 CPU(보조 판정):** sealer 보유마다 CPU(`thread_time`)가 0.5초보다 작아야 한다. SQLite 호출 안에서 도는 Python CPU 일이 빼기 뒤에 숨지 못한다(검토 변이 R3).
- **구조 판정:** sealer가 root를 쥔 채 `chunks.sync`나 `chunks._verified`를 부른 횟수가 0이어야 한다(`sealer_locked_sync`, `sealer_locked_verify`). LAT과 IDX-UI에 함께 적용된다.
- **배선 대조:** 같은 wrapper가 sealer의 lock 밖 sync·verify를 각각 seal 수 이상 본다(`sealer_unlocked_*` ≥ seal 수). 구조 판정 0이 wrapper가 걸리지 않아서 나온 값이 아님을 보인다.
- **양성 대조 1행 `G15-LATQ-seal0-commit700ms`:** sealer가 root 안에서 하는 commit마다 0.7초를 주입한다. 기대는 다음과 같다.
  - 벽시계 ≥ 0.65, 그 보유의 SQLite 합 ≥ 0.65(타이머 해상도를 고려해 주입값보다 50ms 낮춤)
  - 귀속 < 0.5
  - 구조 0, 보존 성립
- **기록(판정 아님):**
  - 50ms 이상 보유마다 [thread, 벽시계, SQLite, CPU, 끝난 제품 frame]을 남긴다. SQLiteCallMeter가 없는 시험(HB4·IDX-UI)에서는 SQLite가 null이다.
  - LAT은 벽시계 최장, sealer CPU 최장, writer의 root acquire 대기(최장·p99)도 남긴다.
  - meter의 release는 `finally`에서 한다. 기록 중 예외가 나도 root가 풀린다.
- **분모:** LAT 8 + 2 + 1 = 11. 모듈 ID 합계는 28 + 7 + 11 + 3 + 49 + 2 + 2 = 102다.
- HB4·IDX-UI의 벽시계 sealer 판정은 그대로 둔다(D-2). 흔들리면 다시 본다.

### 18.3 한계, 제품 감사, 남는 위험

- **SQLite 호출 안의 Python:** UDF·callback·adapter·Python row_factory·지연 parameter iterator에서 도는 Python은 S에 들어가 귀속에서 빠진다.
  - CPU 일은 보유별 CPU 보조 판정이 잡는다.
  - 그 안의 sleep·대기는 여전히 빠진다.
  - 제품 감사(검토 R1 §2, main 8e4e533): 이런 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`이고, authorizer는 다른 연결(JobStore)에만 있다.
- **lock 안 무거운 SQL:** LAT 시간으로는 잡지 못한다. REG·IDX의 구조 판정(decode 수, journal 읽기 수)과 IDX-SCALE 벽시계 판정이 맡는다.
- **빼지 않은 것:** 파일 생성·rename 지연(백신 검사 등), OS 선점, GIL 대기는 귀속에 남는다. 기록에서 이것이 주원인으로 보이면 root가 다시 정한다.
- **제품 위험 DEF-G15-SLOWDISK(S2, root 기록):** 느린 디스크에서 QUEUE_DROP이 생긴다.
  - 기전은 소비자의 블록당 fsync 처리량(root 밖)과, 가능하면 sealer의 root 안 commit이다.
  - 1트랙 실패 둘(0.52·0.82초)은 단일 보유가 큐(2.56초)보다 짧다. 그래서 그 거부는 소비자 처리량에서 왔을 가능성이 크다. d2c4f07(2트랙, 3.61초)은 두 설명과 모두 맞는다.
  - 손실은 고지된다(녹음 중 경고, health의 QUEUE_DROP gap, 상태 표시).
  - 소유는 G-P17이 1순위다. sealer의 lock 안 commit 경계는 G04-F3-HOLD 계열과 함께 본다. 실장비에서 재현되면 S1로 올린다.
  - **이 시험 정정은 그 위험을 해결하지 않는다.**

### 18.4 실행 결과(작성자, 이 PC, `git archive 8e4e533` + r2 후보 시험)

| 실행 | 결과 | 기록(`build/ci-timing-01/r2/runs/`) |
|---|---|---|
| 모듈 전체 LF | 103/103(278초) | `module-lf` |
| 모듈 전체 CRLF(src .py 87개 중 LF 전용 0) | 103/103(301초) | `module-crlf` |
| LAT 정상 10행(LF) | sealer 벽시계 4.0~5.1ms, 귀속 3.9~5.1ms, CPU ≤ 15.6ms(해상도), 구조 0. 배선은 1트랙 sync 18·verify 6, 2트랙 36·12회이고 모두 seal 수 이상이다 | `module-lf` |
| 양성 대조 행(LF) | 벽시계 0.703, SQLite 0.701, 귀속 0.004초. 끝난 frame은 `_seal_loop:757` → `register_chunk:1657`이다. 같은 동안 writer의 root acquire 대기 최장이 0.704초였다(느린 commit 보유가 소비자를 막는 모양이 기록됨) | `module-lf` |
| 정적 | 시험 ruff check·format PASS | — |

**검출력(각 1회, LAT 11행):**

| 변이 | 주입 | 결과 |
|---|---|---|
| R1(검토 정의) | descriptor `sync`를 root 안으로 | **11/11 FAIL**. 구조 판정이다(lock 안 sync 6회). 귀속은 0.05~0.22초라 시간만으로는 놓친다 |
| R3(검토 정의, 속임) | SQLite `executemany`의 지연 parameter 안에서 0.6초 CPU 일 | **11/11 FAIL**. 보유별 CPU 보조 판정이 잡는다(CPU 0.59~0.61초). 귀속은 0.004~0.039초라 빼기만으로는 숨는다 |
| MW0 | 시험이 `chunks.sync`를 감싸지 않음(배선 고장) | **11/11 FAIL**. 배선 대조가 잡는다(lock 밖 sync 0 < seal 수) |

- **meter 점검**(`build/ci-timing-01/r2/work/meter-check.txt`):
  - SQLiteCallMeter 없이 생긴 긴 보유의 SQLite 열은 `None`이고, 있으면 숫자다.
  - 기록 중 예외를 강제하면, r2는 release가 일어나 다른 thread가 root를 얻는다. r1 meter는 얻지 못했다.
- **이번 모듈 실행에서** HB4·IDX-UI에는 50ms 이상 보유가 없어 null이 실제로 찍히지 않았다. 동작은 위 점검으로 확인했다.
- **미실행:** 원격 CI, 3.11, Windows runner 디스크, 실제 백신 검사 지연. 이 후보로 CI 실패가 사라지는지는 원격 CI에서만 확인된다.

## 19. CI-TIMING-02: HB4·IDX-UI 판정, `held()` 기록, 소비자 주석(기준 `f1e08bf`)

- **배정:** root r79. 판정 `build/ci-timing-01/decisions-r3.json`의 CIT01R2-01, O1/D-2, O3을 다룬다. 작성 rcy-claude-p8. 바꾼 것은 `tests/integration/test_seal_mutex.py`와 이 문서뿐이고, 제품 코드는 바꾸지 않는다.
- **r2:** 비작성자 재확인 `build/ci-timing-02/recheck-root/report.md`(`6ce4ea41…`, ACCEPTABLE S3 3)과 판정 `build/ci-timing-02/decisions-r1.json`(`629b5874…`)을 반영했다. 이 문서는 §19만 덧붙이고 §18은 바꾸지 않는다(CIT02R-01). 시험은 주석만 바뀌었다(CIT02R-02).
- **근거 문서:**
  - 분석 `build/ci-timing-02/analysis.md`
  - 경우의 수 `build/ci-timing-02/case-space.md`. 코드보다 먼저 썼다(봉인 `case-space-seal.txt`, 2026-12-23T10:59:52Z, 후보 0파일).

### 19.1 바꾼 것

- **(a) `held()` 기록(CIT01R2-01):**
  - `held()`가 `holds`와 함께 `details`·`waits`도 같은 guard 안에서 비운다. REG·IDX-SCALE의 진단 기록(`long_holds`)과 대기 기록이 그 동작만 담는다. 판정(`longest`)은 원래 `holds` 기준이라 바뀌지 않는다.
  - 대조 행 `G15-METER-held-alone`(`test_held_measures_the_action_alone`)을 더했다. 계측 대상은 `threading.RLock()`이고 제품 import는 없다.
    - setup에서 0.06초 보유한 뒤 `held(동작 없음)`이면 세 목록과 `long_holds()`가 비고 반환값이 0이다.
    - 이어서 `held(0.06초 보유)`이면 기록이 그 보유 1건뿐이다. SQLite는 null, 대기는 1건이고, 반환값은 기록의 벽시계와 같다.
- **(b) HB4·IDX-UI 판정(D-2/O1):**
  - 두 시험에 `SQLiteCallMeter`를 설치한다(LAT와 같음, 지연 0).
  - 판정 대상: HB4는 관리 thread와 sealer, IDX-UI는 GUI tick 대리와 sealer다. 모두 LAT sealer와 같은 판정을 받는다.
    - 귀속 보유(벽시계 − 그 보유 안 실제 SQLite 호출 합) < 0.5초
    - 보유별 CPU < 0.5초
  - **배선 판정:** `sql_metered`가 참이고, 판정 thread(관리 또는 tick) 보유 중 SQLite 시간이 0보다 큰 것이 1개 이상 있어야 한다. 계측이 빠지면 귀속 보유가 조용히 벽시계와 같아지기 때문이다.
  - 모든 보유에서 `0 <= SQLite <= 벽시계`를 판정한다.
  - **기록:** 벽시계 키(`management_root_max_s`·`tick_root_max_s`·`sealer_root_max_s`)는 그대로 남긴다. 계열별 `*_attributable_max_s`·`*_cpu_max_s`를 더했다.
  - HB4의 핵심 판정(관리가 park된 seal을 기다리지 않음, `finished_while_parked`)과 IDX-UI의 tick 오류·횟수·구조·보존 판정은 그대로다.
- **(c) 소비자 주석(O3):** HEAD 주석 "append keeps its two fsyncs per block inside the mutex"를 고쳤다. G-P17a(`6156b65`) 이후 사실은 다음과 같다(`storage/chunks.py`의 `_append` 439~503행, root 구간 473~495행).
  - append는 블록마다 짧은 root 구간 셋(payload 쓰기, journal 쓰기, 상태 갱신)만 쥔다.
  - 두 fsync는 그 사이에서 root 밖으로 돌고, append는 둘이 끝난 뒤 돌아온다.
  - 0.23~1.04초는 G-P17a 전 CI 측정이다.
  - HB4의 "append hold follows the disk" 주석도 같은 이유로 고쳤다. 소비자 보유와 거부 블록을 측정만 한다는 C00 판정은 그대로다.
- **분모:** 통합 ID는 102 + 1(`G15-METER-held-alone`) = **103**, 모듈 node는 **104**다. HB4 9행과 IDX-UI 4행은 그대로다.

### 19.2 0.4518초와 이 판정이 덮는 범위

- **보유 구성별로 누가 잡나:**

| 0.5초 이상 회귀 보유의 구성(root 안) | 벽시계(이전) | 귀속 AND CPU(지금) |
|---|---|---|
| Python CPU 일(SQLite 밖) | 잡음 | 잡음(귀속·CPU) |
| SQLite 밖 대기(sleep, 파일 I/O, 다른 잠금) | 잡음 | 잡음(귀속) |
| SQLite 안 CPU 일(큰 scan, SQLite가 부른 Python 계산) | 잡음 | 잡음(CPU) |
| SQLite 안 대기(busy 대기, I/O, SQLite가 부른 Python의 sleep) | 잡음 | **놓침(빈틈 G)** |

- **빈틈 G(판정 r1에서 수용, 재확인 K5로 실측):** LAT sealer에서 받아들인 것(§18.3, D-1 (B))과 같다.
  - sealer 등록의 busy 대기는 G-P17a의 구조 시험(`tests/integration/test_append_fencing.py`)이 root 밖으로 막는다.
  - 관리·GUI tick 경로의 SQLite 안 대기는 시간으로 판정하지 않는다. 관리 쓰기(`_transaction()`의 `BEGIN IMMEDIATE`)와 tick 읽기는 연결 기본 busy timeout(5초, `library.py:284`)으로 root 안에서 기다릴 수 있다. HB4·IDX-UI는 SQLite 경합을 만들지 않으므로 이전 벽시계 판정도 이 경우를 보지 않았다.
  - 단일 호출의 결정적 지연은 IDX-SCALE 벽시계(`held()`, SQLite 계측 없음)가 덮는다.
- **tick 보유의 구성(이번 모듈 실행에서 실측):** tick 보유는 거의 모두 SQLite 밖 시간이다.
  - CRLF 실행의 최장은 벽시계 0.0494초, 귀속 0.0492초, CPU 0.0156초(해상도)였다.
  - LF 실행은 벽시계 0.0023~0.0036초, 귀속 0.0022~0.0036초였다.
  - [추론] tick 보유의 `get_session`은 이력 감사 prefetch(이름 목록 등)를 하고, 매 SQL 접근의 `_db`는 `check_path`(경로 성분마다 lstat)를 한다. 이런 파일 시스템 대기와 GIL 대기·OS 선점이 tick 시간의 대부분일 것으로 본다.
  - 그래서 CPU 0으로 관측된 0.4518초가 같은 종류였다면, 새 판정도 그 흔들림을 없애지는 못한다. 새 판정이 더하는 것은 두 가지다. 하나는 SQLite 안 CPU 일에 대한 CPU 판정이고, 다른 하나는 다음 흔들림 때 원인을 가를 SQLite 열이다.
  - **D-2(판정 r1에서 채택):** 이 단위는 GUI tick 흔들림 위험을 줄이지 않는다. 다음 CI 흔들림 때 새 SQLite·CPU 열로 원인을 가른 뒤 tick 상한을 따로 본다.

### 19.3 실행 결과(작성자, 이 PC, `git archive f1e08bf` + 후보 시험)

| 실행 | 결과 | 기록(`build/ci-timing-02/runs/`) |
|---|---|---|
| 모듈 전체 LF | **104/104**(278초) | `module-lf` |
| 모듈 전체 CRLF(autocrlf=true archive + CRLF 시험, src·tests .py 238개 중 LF 전용 0) | **104/104**(305초) | `module-crlf` |
| HB4 측정(LF / CRLF) | 관리 벽시계 0.0010~0.0044 / 0.0014~0.0059, 귀속 0.0009~0.0035 / 0.0012~0.0051, CPU ≤ 0.0156(해상도), sealer 귀속 0.0036~0.0049 / 0.0036~0.0052. 50ms 이상 보유 0 | `module-*` |
| IDX-UI 측정(LF / CRLF) | tick 벽시계 0.0023~0.0036 / 0.0048~0.0494, 귀속 0.0022~0.0036 / 0.0047~0.0492, sealer 귀속 0.0039~0.0048 / 0.0051~0.0215. 50ms 이상 보유 0, 거부 0 | `module-*` |
| 정적 | 시험 ruff check·format PASS | — |
| r2 모듈 전체 LF(시험은 주석만 바뀜, r1 시험과 AST 같음) | **104/104**(287초) | `build/ci-timing-02/r2/runs/module-lf` |

### 19.4 검출력(각 1회, 변이마다 대상 행만)

- 정의는 `build/ci-timing-02/work/mutants_02.py`에 있다. 제품 변이는 `f1e08bf` src에 적용하고, 판정 thread를 이름으로 골라 지연을 넣는다. tick 변이는 Library마다 첫 tick 한 번에만 넣어 tick 횟수 판정이 먼저 깨지지 않게 했다.
- "이전 판정"은 같은 변이를 `f1e08bf` 시험(벽시계 판정)으로 돌린 결과다.
- **MT4 대상(CIT02R-03 (i)):** 봉인된 경우의 수 §4의 MT4는 `unfinished_sessions`·HB4 inventory 3행이었다. 실행한 정의는 MT5와 같은 `finalize_unfinished`에 sleep을 넣었고 대상은 HB4 finalize 3행이다. r1 보고에는 이 변경을 적지 않았다. 재확인의 K4가 inventory를 포함한 HB4 9행 모두에서 같은 종류(SQLite 밖 root 안 sleep)를 잡았다.

| 변이 | 주입 | 지금 판정 | 이전 판정 |
|---|---|---|---|
| MT1 | `Library.chunks` root 안 0.6초 sleep | **4/4 FAIL**, tick 귀속 0.602~0.603초 | 4/4 FAIL(벽시계 0.601~0.605) |
| MT2 | `Library.chunks` root 안 재귀 CTE(SQLite 안 CPU) | **4/4 FAIL**, tick CPU 1.20~1.36초(귀속 0.003~0.015초라 빼기로는 숨음) | 4/4 FAIL(1.12~1.23) |
| MT3 | `Library.chunks` root 안 SQLite 함수 속 0.6초 sleep | **4/4 PASS(빈틈 G, 기대대로 생존)**. 벽시계 0.603~0.604, 귀속 0.004~0.012, CPU 0.0156 | 4/4 FAIL(0.602~0.604) |
| MT4 | `finalize_unfinished` root 안 0.6초 sleep | **3/3 FAIL**(HB4 finalize), 관리 귀속 0.602~0.605초 | 3/3 FAIL(0.603~0.604) |
| MT5 | `finalize_unfinished` root 안 재귀 CTE | **3/3 FAIL**, 관리 CPU 2.02~2.06초. 그 보유는 벽시계 2.32~3.11, SQLite 2.31~3.11초 | 3/3 FAIL(1.33~1.68) |
| R1(CI-TIMING-01 검토 정의) | descriptor fsync를 sealer root 안으로 | **4/4 FAIL**(IDX-UI), 구조 판정(lock 안 sync) | — |
| R3(CI-TIMING-01 검토 정의) | 등록 executemany 지연 parameter 안 0.6초 CPU | **13/13 FAIL**(HB4 9 + IDX-UI 4), sealer CPU 0.56~0.61초 | — |
| MW1(시험) | HB4·IDX-UI가 SQLite 계측을 설치하지 않음 | **13/13 FAIL**, 배선 판정(`sql_metered`) | — |
| MH1(시험) | `held()`가 holds만 비움(`f1e08bf` 방식) | **1/1 FAIL**(`G15-METER-held-alone`) | — |
| MH2(시험) | `held()`가 waits를 비우지 않음 | **1/1 FAIL** | — |

- 요약은 `runs/mutants-summary.json`이다. 15회 실행이 모두 손 기대와 같았다.
- MT5의 CTE는 단독 측정에서 약 1.03초 CPU였다. 시험 안에서는 2.0초 안팎이었다(다른 작업자 시험과 동시 실행). 판정 여유에는 영향이 없다.

### 19.5 남는 것

- 빈틈 G(SQLite 안 대기)는 HB4·IDX-UI에서도 시간으로 잡지 않는다. MT3와 재확인 K5가 실측으로 보인다. root가 판정 r1에서 수용했다(§19.2).
- SQLite 밖 off-CPU 대기(파일 시스템, GIL, 선점)는 여전히 귀속 보유로 판정된다. tick의 흔들림 위험은 이전과 거의 같다(§19.2). 다음 흔들림 때 SQLite·CPU 열로 원인을 가른 뒤 tick 상한을 따로 본다(D-2, 채택).
- 미실행: 원격 CI, 3.11, Windows runner 디스크, 부하 상태에서의 tick 보유 재현

## 20. U2(G04-F3-HOLD-U2 FIX-R25): CI-TIMING 배선의 U2판(gate 기준 `44fa342`, U2와 함께 공개)

- **배정과 근거:** U2 문서 r6d(작성 rcy-claude-p9, root 배정 r139, r6e에서 결정 R32대로 다듬음)가 결정 `build/g04-f3-hold-u2-scope/decision-r31.json`의 S3-3으로 이 절을 쓴다. 시험 변경은 G04-F3-HOLD-U2 FIX-R25(작성 rcy-claude-pa, `build/g04-f3-hold-u2-implementation/fix-r25/report.md`)이고, 비작성자 재확인은 `fix-r25/review-root-r1/report.md`(ACCEPTABLE S3 3)다. 이 절은 §18·§19를 바꾸지 않는다. §18·§19는 main(U2 전) 기준의 기록이다.
- **왜 바뀌나:** U2는 native SQL을 `root_mutex` 밖의 lane 연결에서 실행한다(`_sql_call`이 root를 놓는다). §18.2의 "SQLite 호출은 `library._connection`을 감싼 `SQLiteCallMeter`가 잰다"와 §19.1 (b)의 배선 판정(판정 thread 보유 중 SQLite 시간이 0보다 큰 보유 ≥ 1)은 root 안 SQL을 전제로 한다. 그래서 U2 tree에서 HB4 9·LATQ·IDX-UI 4가 결정적으로 실패했다(R24 gate `e7d0aa5`, U2P-R-26).

### 20.1 측정기와 계측(U2판)

- `RootHoldMeter`:
  - `__enter__`/`__exit__`뿐 아니라 `acquire`/`release`로 얻은 보유도 기록한다(RLock 깊이 0↔1 경계). U2는 root를 `acquire(blocking=False/timeout)`와 `release()`로 다룬다.
  - `_is_owned`를 실제 lock에 위임한다. 그래야 측정 중에도 U2의 `_sql_root_owned()`가 실제와 같다.
  - root 밖 SQLite 호출을 thread별로 기록한다(`outside_calls`, `longest_outside`).
  - patch 지점(`library._mutex`와 coordination의 root 표)은 U2의 모든 root 사용처를 덮는다(재확인 R1 §2.1).
- `sql_meter`: bootstrap 연결뿐 아니라 이 Library owner의 lane 연결 loan(`_ConnectionLoan._check`)도 계측한다. 선택 인자 `delay`는 계측한 호출 안에서 돈다. 어느 호출을 늦출지는 시험이 고른다. LATQ의 `slow_commit`은 sealer thread의 `commit`에만 지연을 넣으므로, 지연은 sealer의 lane COMMIT(등록 COMMIT)에 걸린다.

### 20.2 판정과 배선(U2판)

| 행 | 판정 | 배선(U2판) |
| --- | --- | --- |
| HB4 9(관리·sealer), IDX-UI 4(tick·sealer) | 귀속 보유 < 0.5초, 보유별 CPU < 0.5초(그대로) | 판정 가족의 보유가 기록됨(≥ 1). 그 가족의 root 밖 SQL이 계측됨(≥ 1). 판정·대상 가족 보유 안의 SQLite = 0 |
| LAT 정상 행 | sealer 귀속·CPU 판정(그대로) | 모든 LAT 행에서 sealer 보유가 기록됨 |
| LATQ(`G15-LATQ-seal0-commit700ms`) | 귀속·CPU < 0.5초(그대로) + sealer 벽시계 보유 < 0.5초(새) | `slow_commit`이 지연을 sealer lane COMMIT에만 주입. 주입 ≥ 1회이고 모두 root 밖(`holding()` False)(새). root 밖 최장 SQL ≥ 0.65초(새) |

- root 안 SQLite가 0이므로 HB4·IDX-UI의 귀속 보유는 벽시계와 같다. main의 "벽시계 − SQLite"보다 엄격하다(재확인 R1 §2.2).
- §18.2의 LATQ 기대 두 개가 바뀌었다. 'sealer 보유 안 SQLite ≥ 0.65초'는 '주입이 모두 root 밖'과 'root 밖 최장 SQL ≥ 0.65초'로 바뀌었다. 'sealer 벽시계 보유 ≥ 0.65초'는 '< 0.5초'로 뒤집혔다. 지연이 root 밖으로 나갔기 때문이다. 귀속·CPU < 0.5초 판정은 그대로다. 대체 없이 지운 단언은 없다(재확인 R1의 diff 전수 확인).
- U2에서는 root 안 SQL이 제품 guard(`ROOT_SQL_REENTRY`)로 막힌다(아래 변이 MS-1·MS-1b). 그래서 §19.2의 빈틈 G(root 안 SQLite 대기)는 root 보유에 생기지 않는다. SQL 지연은 root 밖(lane)에서 관측되고, 그 영향은 sealer FIFO 역압 쪽이다(§20.4).
- **main 코드에서:** 이 시험 파일은 main(U2 전)에서 실패한다. main은 root 안에서 SQL을 실행하기 때문이다. 이 파일은 U2 경로 집합(27)에 들어가 U2와 함께 공개된다(재확인 R1 §2.2).

### 20.3 실행과 검출력(작성자·재확인 기록)

- **봉인 전 사실(작성자 probe):** root 안 SQLite는 HB4·IDX-UI·LATQ 모두 0이었다.
  - HB4 finalize × 3: 관리 339·sealer 35~36 보유, 최대 3.6 ms
  - IDX-UI n0 tracks2: tick 493·sealer 373 보유, 최대 14.2 ms
  - LATQ: sealer 194 보유, 최대 4.5 ms. 주입 6회가 모두 root 밖이었다(root 밖 최장 0.7015초)
- **게이트:** 모듈 전체 LF ×3·CRLF ×3 각 104 passed다. 모듈 node 수는 §19.1과 같은 104다. 작성자 실행은 Python 3.13.1뿐이고, 3.11은 R25 gate 원격 CI가 본다.
- **변이(노드 15: HB4 9, LATQ, IDX-UI 4, V4b):**

| 변이 | 주입 | 결과 |
| --- | --- | --- |
| MS-1 | `_without_root`가 root를 놓지 않음 | 15 FAIL. 단, 제품 guard(lane `_check` → `ROOT_SQL_REENTRY` → `DELETION_HISTORY_UNAVAILABLE`)로 |
| MS-1b | `_sql_call`의 native 호출만 root 안 | 15 FAIL, 같은 guard |
| MS-2 | 측정기가 보유를 기록하지 않음 | 14 FAIL(HB4·IDX-UI·LATQ 배선) |
| MS-3 | lane 계측 없음 | 14 FAIL(root 밖 SQL 0, 지연 미주입) |
| MS-4 | 주입 지연을 root를 쥔 채 실행 | LATQ FAIL(귀속 0.70초 ≥ 0.5) |
| RX-1(재확인 R1의 제품 측 변이) | `_SQLAccess.commit`이 `run` fence 없이 COMMIT하고 그 COMMIT의 `owner.outside()` guard를 건너뜀 | LATQ FAIL(sealer 보유 0.7025초 중 SQLite 0.7024초), HB4 FAIL(root 안 SQLite = 0 단언). main 시대 판정이었다면 둘 다 통과했다 |

- MS-1·MS-1b는 guard에서 죽어 판정의 민감도를 직접 보이지 못했다. 시간 판정의 민감도는 MS-2·3·4와 RX-1이 보인다.
- **재확인 R1의 재현(gate `813f35b` tree):** LATQ(주입 6, 보유 중 주입 0, root 밖 최장 0.7195초, sealer 최대 보유 3.7 ms, fifo 0, 거부 0), HB4-finalize-before-register, U23-V4b가 통과했다.

### 20.4 남는 것

- 지연이 root 밖(lane)으로 옮겨가면서, 느린 등록 COMMIT은 소비자를 직접 막지 않는다. 대신 sealer FIFO 역압으로 QUEUE_DROP이 날 수 있다(DEF-G15-SLOWDISK R3, `build/def-g15-slowdisk/decisions-r2.json`: U2 공개 뒤 G04 sealer 계열 첫 단위). 이 시험 정정은 그 위험을 해결하지 않는다(§18.3과 같음).
- U2 전 코드의 CI에서도 이 모듈의 LAT 행이 귀속 판정에 걸린 기록이 있다. GS-P06b 공개 후보 `4431ac2`(GS-P06b 공개 commit `4837b90`과 같은 tree)의 CI run 51409050446에서 `G15-LAT-seal0-append5ms`가 core3.13 귀속 0.5488초 > 0.5로 실패했다. root는 이를 CI-TIMING-OBS-03으로 기록하고 U2 뒤 다시 보기로 했다(2026-12-23T19:47:34Z).
- 미실행은 Python 3.11 로컬(R25 gate의 원격 CI가 본다), Windows runner 디스크, 부하 상태의 재현이다.

## 21. DEF-G15-R3: sealer back-pressure의 보존·사전 알림·FIFO 용량·정지 재시도(기준 G-P08b 공개 후보 `c8b9833`. 처음 준비는 U2 R25 gate `813f35b`)

- **근거:** 계약 r2(pB), 판정 `decisions-r2`. 경우의 수는 봉인본과 부록 r1~r3이다(`build/def-g15-r3/`).
- **범위:**
  - R3-C: back-pressure 아래 보존
  - H2: 손실 전 알림과 상태 줄
  - F: FIFO 용량
  - R3F-3: desktop 정지 자동 재시도
  - H2-UI(경고 칸, 닫기 → 취소 연결)는 UI 사슬의 별도 단위다.

### 21.1 바꾼 것

| 파일 | 내용 |
|---|---|
| `app/recording.py` | 상수 `SEAL_CAPACITY_MIN` 5, `SEAL_CAPACITY_MAX` 32, `SEAL_SECONDS` 10(`SEAL_CAPACITY` 삭제). `seal_capacity_for()`. 공개 `RecordingService.seal_capacity`·`note_stop_retry()`. `health_snapshot()["storage_backlog"]`. RAM 전용 `_Backlog`(leaf 잠금 하나) |
| `app/status.py` | `track_health_lines`가 `storage_backlog_lines`를 덧붙인다. 고정 literal과 정수만 쓴다 |
| `app/desktop.py` | `STOP_RETRY_WINDOW` 65 s, `STOP_RETRY_CAP` 120 s, `cancel_stop_retry()` |
| `tests/integration/test_seal_mutex.py` | U-LAT 11행: `service.seal_capacity == C_hand`(1트랙 10, 2트랙 20), `fifo_max <= C_hand` |
| `tests/integration/test_seal_backpressure.py` | 새 32행(r2에서 H2-11~14 추가, r6에서 H2-7 판정식 강화) |
| `tests/ui/test_capture_start_ui.py` | 판정 r6: `FakeRecording`에 빈 `note_stop_retry`(하위 가짜 셋이 상속). G07-FIX1-WINDOW-03·ACK-03(둘 다 stop 갈래)은 `STOP_RETRY_WINDOW`를 0으로 두고 ACK 포기 뒤 상태·표시를 본다. 가짜 stop이 곧바로 `WRITER_ACK_PENDING`을 내고 진행이 없어, 창이 열려 있으면 WINDOW-03은 대기 15 s를 넘기고 ACK-03은 65 s가 걸린다(부록 r8). 정지 재시도 동안의 화면은 H2-UI 단위가 본다 |
| `tests/integration/test_management_commit_isolation.py` | case 11이 w1 FIFO를 literal 5가 아니라 `seal_capacity`까지 채운다. 기록 필드 `free`도 같은 용량으로 센다. 판정 r3: U2 → G-P08b r2 → R3 순서로, 재정렬 때 G-P08b r2 bytes 위에 다시 적용한다 |

- §12.1의 `SEAL_CAPACITY=4`는 PART1 당시 값이다. 이후 5였고, 이 절부터 형식별 C다.

### 21.2 규칙

- **FIFO 용량:** C = clamp(⌈10 s × Σ(rate / chunk_frames)⌉, 5, 32)
  - 정확 산술(`Fraction`)로 계산하고, 실패하면 5다.
  - 시작 전에도 읽을 수 있다.
  - 예: 1트랙 2 s chunk 5, 2트랙 10, 48k+44.1k 10, LATQ 1트랙 10, LATQ 2트랙 20, 0.1 s chunk 32(상한)
- **`storage_backlog`:** `seal_waiting`, `seal_in_flight`, `seal_capacity`, `waiting_audio_s`, `handoff_wait_s`, `registered`, `level`, `stop_retry_left_s`
  - `seal_waiting`은 FIFO와 소비자가 넣으려고 기다리는 하나를 합한 수다.
  - `waiting_audio_s`는 트랙별 (대기 + 처리 중) 오디오의 최댓값이다.
  - 건강 schema와 영속 기록은 바뀌지 않는다.
- **사건과 잠금:**
  - 사건(hand-off 시작·첫 put 실패·성공·철회, sealer 꺼냄, 등록 반환·실패, 정지 마감 알림) 때만 leaf 잠금 안에서 계수와 이력을 고친다.
  - leaf 잠금은 가장 안쪽이다. `_gate` 안에서 잡을 수 있고, 반대는 없다. 쥔 동안 대기·SQL·콜백은 0이다.
  - FIFO 대기와 등록은 leaf를 쥐지 않는다.
  - 스냅샷은 `_gate` 구간 밖에서 만든다.
- **단계(`level`, 순수 함수):**
  - 저장 실패나 알림 계산 실패 → null
  - hand-off 대기 ≥ 0.5 s → 2
  - 다음 중 하나면 1: 대기 오디오 ≥ W1, 깊이 ≥ C − K + 1이 1 s 이상, 래치가 있고 calm(대기 오디오 < W1/2이고 hand-off 대기 없음)이 2 s 미만
  - W1 = max(2 s, 10 s/2, 가장 긴 트랙 chunk 길이 + 2 s)다(판정 r4, 부록 r5 F1). epoch 시작 때 트랙 형식에서 정한다. 48k·44.1k·32k는 5 s, 22.05k는 6.35 s, 16k는 8 s, 8k는 14 s다. 처리 중 chunk 하나는 backlog가 아니므로, 낮은 표본율 장치도 정상 녹음에서 경고하지 않는다.
  - 그 밖은 0
  - 읽기는 상태를 바꾸지 않는다. 래치는 사건 때 이전 기간의 calm·깊이로 먼저 정리한다.
- **상태 줄:**
  - `저장 지연 · 봉인 대기 오디오 약 {s}초 · 계속되면 오디오가 유실될 수 있습니다`
  - `저장 지연 · 오디오 큐 대기 중 · 곧 오디오가 유실될 수 있습니다`
  - `정지 중 · 봉인 대기 {n}개 · 최대 {m}초 남음`
  - level null이면 알림 줄은 0이다. 손실 사실 줄과 따로 있다.
- **정지 자동 재시도:**
  - `WRITER_ACK_PENDING`만 다시 부른다. 그 밖의 예외는 그대로 전파한다.
  - 진행은 `registered` 증가다. 마지막 진행에서 65 s, 전체 120 s, 또는 취소 때 멈추고 `_ack_pending`을 남긴다(손실 0, 소유 유지).
  - 65 s는 U2 admission 상한 60 s + 조각이다. publication 상한과 겹치는 드문 경우는 전체 상한과 사용자 재정지가 맡는다.
  - 취소는 진행 중 시도 하나가 끝난 뒤 보인다(≤ 5 s + 여유).

### 21.3 경우의 수와 oracle

- **분모:** 43 = 새 32 + 기존 11(U-LAT)
  - R3-C 5: R3C-1a·1b·2a·2b·3
  - H2 14: H2-1~10, H2-11·12(16 kHz·8 kHz 정상 녹음 경고 0), H2-13(16 kHz 실제 정체는 T_tol 안에 경고), H2-14(고정 시계 `_Backlog` 래치 순서)
  - P 2: P1·P2
  - F·R3F 11: R3F-0·1·2·3·3b·3c(기록)·3d·3e·4·5·6
- **지연 주입:**
  - `sqlite3.connect` factory의 연결 subclass가 sealer thread의 쓰기 COMMIT(직전 COMMIT 뒤 `total_changes` 변화)에만 sleep이나 Event를 건다.
  - 등록 붙잡기는 `Library.register_chunk` 앞이다(D 비보유).
- **T_tol(부록 r1 정정식):** (⌈(C+2)/K⌉ − 1) × d + 256/(100K)
  - 처리 중 1 + FIFO C + 막힘 1이다.
  - 기본 2트랙 C = 10이면 11.28 s다. 측정한 첫 거부는 정체 시작 + 10.9 s였다.
  - **기준점(O-3):** 식은 정체된 chunk의 **경계**부터 센다. 행은 정체를 그 chunk의 쓰기 COMMIT 시작(경계 + p, 이 PC p ≈ 0.43 s)부터 잰다. 그래서 R3C-2a·H2-3(정체 T_tol − 1.5)의 실제 여유는 1.5 − p다. p가 1.5 s를 넘는 runner에서는 두 행이 back-pressure 거부로 실패할 수 있다.
- **거부의 원인 분리(부록 r2 B5):**
  - 거부 순간 소비자가 hand-off에서 1 s 이상 기다리고 있었으면 back-pressure 거부다. 빈 queue가 차는 데는 1.28 s 이상 걸린다.
  - 그 밖은 소비자 블록별 fsync 지연(§17의 CI 디스크 항목)이다.
  - 보존 단언(저장 + 계수 = 생산, QUEUE_DROP gap 좌표 = 시험이 거부한 sequence)에는 모든 거부가 들어간다.
  - "거부 0"과 "첫 거부 시각"은 back-pressure 거부만 본다.
- **순서 단언:**
  - H2-1: level 1 < hand-off 대기 시작 < 첫 back-pressure 거부
  - H2-2: level 2 < 첫 back-pressure 거부
  - H2-3: 기준점 s는 끝까지 이어지는 level 0 구간 z 직전까지 끊김 없이 이어진 calm 구간의 시작이다. [s, s + 1.8] 동안 1이고, z − s ≤ 2.5다. 앞의 끊긴 calm 구간마다 끊기기 전에 0이 되지 않았다(부록 r5 F3).
  - 초 단위 값은 기록이나 0.8 × 모형 하한이다.
- **구조 단언:**
  - H2-7: hand-off 대기 중 `_gate`·leaf 비차단 획득, `submit` 반환
  - H2-10: 고정 시계에서 1 ms·500 ms 두 thread 읽기가 같고, 시간만 넘기면 사건 없이 0이 된다.

### 21.4 결과(작성자, 이 PC, `git archive c8b9833` + 후보)

| 실행 | 결과 |
|---|---|
| BASE(BASE 제품 + 후보 시험) | `813f35b`: FAIL 11 / FAIL-S 22 / PASS 9 / 기록 1(봉인 예상과 행 단위로 같음). `c8b9833`: 새 H2-11~14 4행 FAIL-S(`storage_backlog`·`_backlog_clock` 없음) |
| 모듈 `test_seal_backpressure.py` 32행 | LF×3·CRLF×1 매회 32 passed |
| 모듈 `test_seal_mutex.py`(U-LAT 11 포함) | LF×3·CRLF×1 매회 104 passed |
| case 9·10·11(`c8b9833` bytes 위 case 11) | 3 passed, 관련 회귀에서도 통과 |
| 변이 26(지정 행만) | 26 KILLED, 기대 누락 0, error 0 |
| 관련 회귀 53모듈(48 + `c8b9833`에서 새로 바뀐 제품을 쓰는 5) | LF·CRLF 모두 통과(g1 1,614 + 836, g2 1,006, g3 2,387, g4 235 + 317, g5 1,191, g6 133) |
| 정적 | ruff 0, format, mypy 103 OK |
| 낮은 표본율(r2 probe, 고정 시계, 봉인 비용 0.4 s) | 48k~8k × 1·2트랙 알림 비율 0. W1은 48k·44.1k·32k 5.0 s |
| 측정 | 첫 back-pressure 거부 13.28 s(정체 12.78 s). 단계 1 앞섬 7.28 s, hand-off 대기보다 6.11 s 먼저. 단계 2 앞섬 0.78 s |
| 측정(정지) | R3F-3 정지 4회 시도 42.5 s, R3F-3b 시도 3회, R3F-3d 취소 → 끝 3.0 s, R3F-3e 시도 2회 |

- **경과:**
  - HEAVY 중 시험 판정식 둘을 고쳤다. 부록 r6은 H2-7을 20 표본 중 15 이상으로 바꿨고(MH7 생존 때문), 부록 r7은 H2-6을 사건 기준으로 바꿨다(벽시계 2.5 s가 경합에서 깨짐).
  - 판정 r6은 `test_capture_start_ui.py`를 이 집합에 넣었다.
  - 결과 표는 그 뒤의 최종 bytes 결과다. 먼저 `813f35b` 위에서도 같은 묶음이 모두 통과했다.

### 21.5 남는 것

- **실제 봉인 비용:** 이 PC에서 2 s chunk당 약 0.36~0.41 s다(부록 r2 B2). 매 쓰기 지연 S에 대해 S + s_real ≥ d/K이면 sealer가 따라가지 못하고 알림이 정당하게 켜진다. H2-4b는 S = 0.3 s다.
- **R3F-2:** s_real가 약 1 s까지 느린 runner에서는 C = 10의 24 s 판정이 흔들릴 수 있다(부록 r3 C1).
- **case 11:** 판정 r3으로 이 단위가 고친다(§21.1). `c8b9833` bytes 위에 같은 span 5개로 다시 적용했다.
- H2-UI 단위와 DEF-G15-R1(건강 thread)은 순서상 뒤다. R1 봉인이 진행 정의(`registered`)와 65 s 창을 인용한다.
- **R1 경계(O-4):** R1 WIP의 `_join_workers`도 건강 thread가 살아 있으면 같은 `WRITER_ACK_PENDING`을 낸다. R3 재시도는 code만 보므로, 등록 진행이 없는 그 경우를 최대 65 s 이어받은 뒤 `_ack_pending`으로 간다. code 구분은 R1 단위의 몫이다.
- **경합 표시(O-2):** 측정 줄의 `latency_rejections`가 0이 아니면 그 run은 소비자 디스크 경합 중이었다. "back-pressure 거부 0" 행의 주장이 그만큼 약하다.
- **경합에 약한 행:** 같은 PC에서 다른 pytest가 디스크를 크게 쓰면 소비자 지연 거부(`latency_rejections` 230~1,166)가 back-pressure보다 먼저 나서, H2-1·H2-2·R3C-2b가 back-pressure 분류 0으로 실패할 수 있다. 그런 run은 O-2 기준으로 무효로 보고 다시 돌렸다(1회).
- 원격 CI, 3.11, 실장비 디스크는 확인하지 않았다.

### 21.6 r5(부록 r9): CI 실패와 시험 고침

- **덧붙인 방식:** 이 소절은 DEF-G15-R3 -r2 공개 생성기가 r4 문서 끝에 덧붙였다. 첫 공개 판의 CI가 이 단위의 back-pressure 행과 그 연쇄로 실패해(판정 `decision-ci-flake-r8`), r5(작성 rcy-claude-p9)가 시험 2파일만 고쳤다. 제품 bytes는 r4 그대로다. 아래 두 원문은 r5의 경우의 수 기록을 바이트 그대로 옮긴 것이다(원문 LF). 원문의 제목 단계와 `r5/…`·`build/…` 경로는 원문 그대로이며, 그 작업 기록은 저장소에 없다.
  - 부록 r9: `build/def-g15-r3/r5/case-space-addendum-r9.md` SHA256 `73d2856953a377a8434756b9ec964b1a36f9dcab442fc6852d4c4289c415c5b9`. 봉인 기록 `case-space-addendum-r9-seal.txt`: 2026-12-25T06:36:40Z, 시험·제품 변경 전
  - 봉인 뒤 관측 기록 1: `build/def-g15-r3/r5/case-space-addendum-r9-post-1.md` SHA256 `d27b6015bddf52fb0d00b070db7a80b32214b27071f5a517d77a42faed7d0525`
- **바뀐 행(부록 r9 §2):**
  - F1 stall-over(R3C-2b-a·H2-1·H2-2가 함께 읽는 실행)는 첫 sealer 쓰기를 고정 `sleep(T_tol + 1.5)` 대신 사건으로 푼다. 해제는 T_tol + 1.5 s가 지났고 첫 back-pressure 거부를 본 지 1 s가 지났을 때다(상한 120 s). F2 R3C-1a는 해제 조건(첫 back-pressure + 1 s)을 그대로 두고 상한을 40 s에서 120 s로 늘린다. 둘 다 구동을 해제 뒤 3 s까지 늘린다(상한 150 s).
  - F3 H2-6-a는 첫 unknown 표본 뒤 2.5 s까지 구동한다. F4 R3F-4-a의 자식은 capture queue가 192 block 미만일 때 넣는다.
  - F5 `profile_case`(I09~I11)는 M1 전에 `verify_deletion_history(fresh=True)`로 권한을 새로 받는다. F6 `profile_case`의 정리는 모든 actor를 join하고 모든 recorder를 멈춘 뒤 첫 실패를 다시 낸다.
  - 단언은 `test_seal_backpressure.py` 123 = 123(순서와 글자 같음), `test_management_commit_isolation.py` 234 → 235(F5 하나 삽입)다. 분모 43은 그대로다.
- **정정(비작성자 검토 S3-1):** 부록 r9 §0의 "3.13은 붙잡기 0.47~0.59 s 뒤에 시작한다."는 3.13 측정 셋 가운데 둘에만 맞다. `4eea3ec` R3C-2b는 첫 거부 3.69 s가 붙잡기 시작 3.22 s 뒤, `dd16430` R3C-1a는 2.66 s가 2.07 s 뒤다. `dd16430` R3C-2b는 첫 거부 2.67 s가 붙잡기 시작 4.27 s보다 1.60 s 앞이다. 셋 모두 back-pressure 거부 0, 단계 2 없음이라 원인 분류는 같다.
- **남는 틈(검토 S3-4, 판정 r11 후속, 나중 시험 단위):** F6은 `profile_case`의 `try:`(1498행) 안의 실패만 정리한다. 그 앞 `recorder.start()`(1369행)부터 `try:`까지의 실패는 이 정리를 거치지 않는다. 실패 경로의 `recorder.join_writer()`는 기한이 없어, writer가 끝나지 않으면 그 행은 시간 제한 없이 기다린다.
- **검토와 판정:** root 하위 검토자의 r5 비작성자 검토(ACCEPTABLE, S3 6)와 판정 r11은 `docs/reviews/def-g15-r3-review.md`에 있다.

#### 부록 r9 원문

# DEF-G15-R3 경우의 수 부록 r9(CI 실패 원인과 r5, 시험·제품 변경 전) — rcy-claude-p9

- **근거:**
  - 판정 `build/orchestrator-resource/decision-ci-flake-r8.json`(root r261)
  - CI 로그 `build/ci-evidence/{4eea3ec3,dd16430c}-core{311,313}.log`
- **이전:** 봉인 `case-space.md` `8a20beab`, 부록 r1~r7, r8 `r4/case-space-addendum-r8.md` `d38ad7a4`
- **작성자:** r5부터 p9(pA는 G-P09a 임계 경로)
- **기준:** main `42e23f41` + R3 r4 후보(6파일 + isolation 600d831c 병합본 `644751428ce5c504`). 이 tree는 4eea3ec3의 src·tests bytes와 같다.
- **측정:** 아래 측정은 이 부록 전에 r4 tree에서 한 것이다(`r5/runs/l0-*`, `s1-*`, probe `r5/tools/r5_probe.py`). 시험·제품은 바꾸지 않았다.

## 0. CI 사실(로그에서)

| 실행 | 결과 |
|---|---|
| 4eea3ec3 3.13 | 3 failed: R3C-2b-a, H2-1, H2-2 |
| dd16430c 3.13 | 4 failed: 위 셋 + R3C-1a |
| 4eea3ec3 3.11 | 10 failed: 위 넷 + H2-6-a, R3F-4-a, isolation I11, packet_split GS06-G-007, seal_mutex G15-START ×2. 시험은 1:49:07에 끝났으나 job은 120분에 취소 |
| dd16430c 3.11 | 같은 10(GS06-G-008), 취소 |

- **back-pressure 측정(`R3-MEASURE`):** 모든 실패 실행에서 `pressure_rejections` 0이고, 단계 2(`first_level2_s`)는 없다.
  - 3.11은 첫 거부가 1.88~2.02 s로, 첫 sealer 쓰기(3.09~7.31 s)보다 **앞**이다.
  - 3.13은 붙잡기 0.47~0.59 s 뒤에 시작한다.
  - 거부는 모두 "latency" 거부다(시험의 분류: hand-off에서 1 s 이상 기다린 동안의 거부만 back-pressure).
- **R3F-4-a:** `{"capacity": 32, "accepted": 315, "rejected": 15, "journal_lines": 315, "waiting": 30}`. 회복의 근거(accepted = journal)는 맞고, 실패는 전제 단언이다.
- **G15-START:** 남은 thread 이름은 `recoryn-sealer-w0`, `recoryn-writer-w0`, `recoryn-sealer-w1`, `recoryn-writer-w1`이다. `w0`·`w1`은 isolation `profile_case`의 session이다.

## 1. 원인 분류(측정 근거)

| 행 | 분류 | 원인 | 근거 |
|---|---|---|---|
| R3C-1a, R3C-2b-a, H2-1, H2-2 | **(1) 시험 timing 가정** | 행이 consumer(writer)가 2 트랙 × 100 block/s 실시간 입력을 넉넉히 따라간다고 가정한다(block당 5 ms 예산). 느린 runner에서는 consumer 자신의 block당 지연으로 capture queue가 먼저 넘친다. chunk가 늦게 차서, 계획한 붙잡기(T_tol+1.5 s, 고정 20 s 구동) 안에 FIFO가 차지 않는다. 그래서 back-pressure 손실도 단계 2도 없다 | 로컬 block당 `append` p50 2.3 ms, p95 3.3 ms(`l0-r4-stall`). append +3 ms 모형(`s1-r4-bp-append3`)에서 stall-over 세 행이 CI와 같은 서명(pressure 0, 단계 2 없음)으로 실패한다 |
| H2-6-a | (1) | 6 s 고정 구동이 첫 writer/sealer 시계 사건을 2.0~2.74 s(r7 측정)로 가정한다. 느리면 사건이 창 밖이다 | CI 첫 sealer 쓰기 7.31 s |
| R3F-4-a | (1) | 자식이 2 ms 간격(500 block/s)으로 넣는다. block당 2 ms를 넘는 host에서는 capture queue가 넘친다 | CI rejected 15, waiting 30. 회복 근거는 맞음 |
| isolation I11 | (1) | R3가 case 11의 warm FIFO 목표를 5에서 C(이 형식 10)로 두 배로 늘렸다. 느린 runner에서 warm이 deletion history 양의 권한 수명(Library 열 때 감사)을 넘긴다. M1 `finalize_unfinished`는 승인 단계 `_require_history`에서 즉시 `DELETION_HISTORY_UNAVAILABLE`로 거절한다(제품 fail-closed, 설계대로). 시험은 receipt가 warm 동안 산다고 가정했다 | append +15 ms 모형(`s1-r4-i11-append15`)에서 CI와 같은 서명으로 재현. traceback: `finalize_unfinished` → `_session_operation` → `_admit_session` → `_require_management_or_capture` → `_require_history`(0.0 s 만에) |
| packet_split GS06-G-007/008, seal_mutex G15-START ×2, 3.11 job 취소 | **연쇄** | I11 실패 때 `profile_case`의 `finally`가 첫 `_join(actor)` 단언에서 끝나, `recorder.join_writer()`와 `library.close()`를 건너뛴다. 그래서 `w0`·`w1` writer·sealer(non-daemon)가 남는다 | 같은 재현에서 pytest는 63 s에 끝났지만 프로세스가 20분 이상 끝나지 않았다(직접 종료) |
| | | 남은 writer의 `_consume` idle 갈래가 0.1 s마다 class에 patch된 `_checkpoint_health`를 불러 GS06-G의 기록을 흐린다 | |
| | | 남은 이름이 G15-START의 "남은 worker 0"에 걸린다 | |
| | | non-daemon thread가 interpreter 종료를 막아 3.11 job이 120분에 취소된다 | |

- **(2) 제품 결함:** 찾지 못했다.
  - C 계산은 형식만의 함수다.
  - 단계 판정은 사건 상태와 시각의 순수 함수다. 단계 2는 hand-off 0.5 s, 시험의 back-pressure 분류는 1.0 s라 FIFO가 차면 순서는 구조적이다.
  - kill 회복은 CI에서도 accepted = journal lines였다.
  - consumer 자신의 지연으로 생기는 손실(g15 §17)은 R3 범위 밖이고 main과 같다. R3는 `chunks.py`를 바꾸지 않았다.
  - I11의 거절은 수명이 지난 권한에서의 fail-closed다.

## 2. r5 변경(시험만, 제품 bytes 0)

- **F1 stall-over(R3C-2b-a, H2-1, H2-2가 함께 읽는 실행):** 첫 sealer 쓰기의 붙잡기를 `sleep(T_tol+1.5)`에서 사건 해제로 바꾼다.
  - 해제는 "붙잡기 시작 뒤 T_tol+1.5 s가 지났고, 첫 back-pressure 거부를 본 뒤 1 s가 지남" 둘 다다. 상한은 120 s다.
  - 구동은 해제 뒤 3 s까지 늘린다(상한 150 s). 빠른 host에서는 지금과 같은 붙잡기다.
  - 단언(`first_pressure - stall_start ≥ 0.8·T_tol`, 순서, 보존)은 그대로다.
- **F1u stall-under(R3C-2a):** 바꾸지 않는다(느리면 손실이 더 줄 뿐).
- **F2 R3C-1a:** 해제 조건(첫 back-pressure + 1 s)은 그대로다. 상한 40 s는 120 s로 바꾸고, 구동은 해제 뒤 3 s까지 늘린다(상한 150 s).
- **F3 H2-6-a:** 구동을 6 s 고정에서 "첫 unknown 표본 뒤 2.5 s"까지로 바꾼다(상한 60 s). 단언(unknown 뒤 ≥ 2.0 s 내내 unknown, 경고 줄 없음, 보존)은 그대로다.
- **F4 R3F-4-a 자식:** submit 전에 capture queue `queued_blocks`가 192 미만이 될 때까지 기다린다(흐름 조절, 기한 60 s).
  - `rejected == 0` 단언은 그대로다. 흐름 조절이 지켰는지를 본다.
  - 나머지 단언(waiting = C, journal = accepted, 회복)도 그대로다.
- **F5 I11:** warm FIFO가 C로 찬 뒤, M1을 시작하기 전에 `library.verify_deletion_history(fresh=True) == {"status": "READY", "code": ""}`를 단언한다. 이 파일 764행과 같은 쓰임이고, 관리 호출자의 계약대로 권한을 새로 받는다.
- **F6 profile_case 정리:** `finally`에서 모든 actor의 `_join`을 모은다. 이어 모든 recorder의 `join_writer()`와 store를 닫은 다음, 첫 actor 단언 실패를 다시 낸다. 실패해도 worker를 남기지 않는다.

## 3. 느린·빠른 runner 모양(probe, scratch 전용)

| 모형 | 내용 | 대상 |
|---|---|---|
| fast | 지연 없음(이 PC) | r4·r5 모두 통과 |
| slow-3 | writer `ChunkWriter.append` +3 ms(CI 3.13 모양) | back-pressure 행 |
| slow-6 | +6 ms(CI 3.11 모양) | back-pressure 행, R3C-1a·H2-6-a 포함 |
| slow-child | R3F-4-a 자식에 append +3 ms(자식 `-c`에서만 켜지는 scratch `sitecustomize`) | R3F-4-a |
| slow-15 | +15 ms | I11과, 그 뒤 차례의 packet_split GS06-G·seal_mutex G15-START(연쇄) |

- **기대:**
  - r4는 slow 모형에서 CI와 같은 서명으로 실패한다. slow-15는 pytest가 끝난 뒤에도 프로세스가 남는다(runner 시간 제한으로 끝냄).
  - r5는 모든 모형에서 통과하고 프로세스가 정상 종료한다.
- **변이(r5 위):**
  - **MF1:** stall-over를 sleep 붙잡기로 되돌림 → slow-3에서 실패
  - **MF5:** I11의 verify 제거 → slow-15에서 실패
  - **MF6:** 정리 순서를 되돌림 → slow-15에서 연쇄와 프로세스 잔류가 다시 남
  - **MF4:** 흐름 조절 제거 → slow-child에서 실패

## 4. 실행 계획(L34: commit < 2 GB면 새 HEAVY 보류, 3 GB 이상 재개, 프로젝트당 HEAVY 하나)

- **R3 모듈 LF·CRLF(r5):** `test_seal_backpressure.py`, `test_seal_mutex.py`, `test_management_commit_isolation.py`, `test_capture_start_ui.py`
- **관련 회귀(r5, 12모듈 미만):** `test_packet_split.py`, `test_track_health.py`, `test_desktop_independent.py`, `test_append_fencing.py`, `tests/unit/test_desktop.py`
- **위 모형과 변이 실행:** §3
- **정적:** ruff check·format, CR 0, AST(바뀐 함수, 단언 목록 비교), `candidate.diff` 왕복

## 5. 위험·미검증

- 실제 CI runner의 block당 지연 분포는 모른다. 상한(120/150 s)을 넘는 runner에서는 행이 크게 실패한다.
- 3.11은 로컬에 없다.
- F1·F2의 사건 해제는 "C가 T_tol 이상을 버틴다"는 하한 단언을 지킨다. 다만 상한 쪽("계획 T_tol+1.5 s 안에 손실이 난다")은 빠른 host에서만 본다. r4의 행도 상한을 단언하지 않았다.

#### 봉인 뒤 관측 기록 1 원문

# DEF-G15-R3 부록 r9 봉인 뒤 관측 기록 1(p9)

- **봉인:** `case-space-addendum-r9.md` `73d2856953a377a8`(06:36:40Z)는 바꾸지 않았다.

## P-1. kill 자식 모형의 지연값: 3 ms → 12 ms

- **관측:** §3의 slow-child(+3 ms)에서 r4도 통과했다(`m-r4-kill-child3`, rejected 0).
- **이유:**
  - 자식은 330 block을 2 ms 간격(약 0.66 s)으로 넣는다. capture queue는 256 block이다.
  - 그래서 consumer가 0.66 s 동안 74 block 넘게 처리하면, 곧 초당 약 112 block보다 빠르면 넘치지 않는다. block당 약 9 ms 지연이 문턱이다.
  - CI rejected 15·21은 초당 약 90 block에 해당한다.
- **바꾼 것:** 모형을 +12 ms로 다시 돌렸다(`m-*-kill-child12`).
  - r4는 CI 모양으로 실패했다(rejected 21, waiting 29).
  - r5는 통과했다(rejected 0, waiting 32).
  - MF4는 실패했다.
- +3 ms 실행 셋(`m-*-kill-child3`)은 그대로 남긴다. 셋 다 통과다.

## P-2. GS06-G 연쇄는 이번 로컬 실행에서 나오지 않았다

- **관측:** r4 연쇄 모형(`m-r4-cascade-slow15`)에서 I11과 G15-START 2행은 실패했다. GS06-G 8행은 통과했다.
- **읽기:** 남은 writer의 idle 갈래가 0.1 s마다 class patch된 `_checkpoint_health`를 부른다. 그 부름이 GS06-G 한 행의 짧은 창에 겹쳐야만 실패한다. CI에서도 실행마다 8행 중 1행(G-007 또는 G-008)만 실패했다.
- **근거:** 판독과 CI 기록이다. 연쇄의 원인(남은 worker)은 같은 실행의 G15-START와 프로세스 잔류로 확인했다.
- r5와 MF5에서는 남은 worker가 없으므로 이 경로도 없다.

## P-3. 이 PC의 부하

- 빠른 모형의 r5 실행(`f-r5-changed`)에서도 latency 거부가 많았다(R3C-2a 780개). 앞 측정 `l0-r4-stall`보다 이 PC가 바빴다.
- 사건 해제로 판정은 섰다. 다른 세션의 실행과 겹친 것으로 읽는다.

### 21.7 FU-FLAKE(DEF-G15-R3-FU-FLAKE): 소비자 실시간 가정 감사와 시험 고침

- **근거:**
  - 판정 `build/orchestrator-resource/decision-ci-flake-r9.json`
  - CI `f04acb9d`: core 3.11은 H2-13-a `assert (None is not None)`와 H2-10 submit False(sequence 379), core 3.13은 H2-13-a다. 로그는 `build/ci-evidence/f04acb9d-311.log` `2a453b39aa31b5d3`, `-313.log` `3f8549c55224b8f6`다.
  - CI `24bde6da` core 3.11에서도 H2-13-a가 같은 서명으로 다시 실패했다(봉인 뒤 CI, 비작성자 검토 R-5).
    - `assert (None is not None)`, 지연 거부 691(압박 0), 첫 거부 5.58 s, 최대 대기 오디오 6.0 s, 단계 1 없음
    - 로그는 `build/ci-evidence/24bde6da-311.log` `3c7d62e691bfe7cd`다.
- **봉인:**
  - `build/def-g15-r3-fu-flake/case-space.md` SHA256 `291af64a90831da7…`(2026-12-25T12:09:03Z, 시험 변경 전)
  - 봉인 뒤 관측 기록 1 `2a7d1dffe4fbddbe…`, 기록 2 `c22556d188b79fb0…`
  - 기록 2의 MH8 문장 정정은 `r2/case-space-post-2-correction.md`에 있다.
- **감사:** 시험 파일의 모든 행을 소비자 느린 모형(append 앞 +6, +10·+15·+20 ms + coverage)으로 돌렸다.
  - 기준(main `204a880f`)에서 H2-13-a(+10cov부터), H2-10·R3F-3b(+15cov부터)가 실패했다.
  - H2-3(정체 끝 − 첫 경고 6.1 → 0.5 s)와 H2-12(첫 chunk 13.4 → 31.3 s, 구동 30 s)는 여유가 사라졌다.
  - 바뀐 7행(H2-10, H2-13-a, stall-under를 읽는 R3C-2a·H2-3, H2-11, H2-12, R3F-3b)을 뺀 25행은 +20cov까지 단언과 뜻이 유지됐다.
- **바뀐 행(단언은 하나도 빼거나 바꾸지 않음, 기준 단언 123개가 같은 순서로 남음):**
  - **FU-1 H2-10:** submit마다 capture queue 자리를 기다린다(`queued_blocks < 192`, 60 s).
  - **FU-2 H2-13-a:** 고정 15 s sleep 정체를 사건 붙잡기로 바꾼다. 하한 15 s, 그리고 둘째 chunk를 sealer 경로로 넘긴 뒤 1 s까지 붙잡는다(상한 60 s). 해제 뒤 3 s 더 구동한다.
  - **FU-3 stall-under(R3C-2a·H2-3):** 하한 T_tol − 1.5 s, 그리고 어느 한 트랙이 chunk 셋을 넘긴 뒤 1 s까지 붙잡는다(상한 120 s). 해제 뒤 18 s 더 구동한다.
  - **FU-4 H2-11·12:** chunk 하나가 대기 오디오로 보인 뒤 1 s까지 구동한다(상한 120 s).
  - **FU-5 R3F-3b:** stop 전에 capture queue가 빌 때까지 기다린다.
  - FU-2·FU-3의 해제 사건은 시험이 `RecordingService._hand_off` 반환을 트랙별로 센 값이다. 알림 상태는 읽지 않는다(관측 기록 1·2).
- **결과:**
  - 모듈 LF·CRLF 각 32/32
  - **느린 모형(바뀐 행을 두 묶음으로 봄):**
    - 바뀐 붙잡기를 읽는 7행(R3C-2a, H2-3, H2-13-a, stall-over를 읽는 R3C-2b·H2-1·H2-2·H2-5)은 최종 bytes로 +6~+30 ms(+cov)에서 모두 통과한다.
    - 바뀐 함수의 7행(H2-10, H2-13-a, R3C-2a, H2-3, H2-11, H2-12, R3F-3b)을 같은 +30cov로 보면 기준 r5에서 6개가 실패하고(R3C-2a만 통과), 후보에서는 7개가 모두 통과한다.
  - kill 자식 +12·+25 ms 통과
  - 제품 변이 MH9·MH3·MW1·MW2·MF5·MF6·MF7·MH1·MW3(새)가 모두 KILLED다(`204a880f` 제품 위).
  - 사슬 맨 위 `93ea258b` + 후보 r2(`e56c3b23488dde6a`): 단일 모듈 LF 32/32(547 s)
- **알려진 한계(코드 변경 없음, 비작성자 검토 R-3·R-4):**
  - **R-3 변이 기준 문자열:** MF5·MF6 변이의 기준 문자열은 사슬 맨 위 `desktop.py`에 없다. `9f751236`(DEF-DESKTOP-PAUSE-ACK)이 재시도 고리를 `_retry_writer_ack(window=…, cap=…)`로 옮겼다.
    - 이 단위의 kill 근거는 `204a880f` 제품 위의 것이다.
    - R3F-3b가 바꾸는 `STOP_RETRY_WINDOW`·`STOP_RETRY_CAP`은 `stop()`이 호출 때 모듈 값을 넘기므로, 사슬 맨 위에서도 시험은 같은 경로를 친다.
    - R3 변이 묶음을 사슬 위에서 다시 돌릴 때는 기준 문자열을 다시 잡아야 한다.
  - **R-4 남는 고정 시간 둘:**
    - H2-13-a의 `< T_tol(C, 1, 6 s) = 38.56 s`는 벽시계 상한이다. 1트랙 소비자의 받는 비율 f가 약 0.16 미만이면 둘째 chunk가 정체 뒤 38.56 s를 넘겨 넘어가 다시 실패한다. 여유는 +30cov에서 f ≈ 0.27(경고 22.27 s)이다. CI 관측은 f ≈ 0.69(`f04acb9d`, 거부 551 / 1,800)·0.62(`24bde6da`, 691 / 1,800)로 그보다 훨씬 빠르다.
    - H2-3의 해제 뒤 18 s 꼬리는 sealer drain 속도에 기대는 고정 시간이다(기준과 같은 길이).
  - **R3F-3·3c:** "가득 찬 backlog" 크기는 소비자가 느리면 작아진다(최대 대기 오디오 10 → 2 s). 단언(재시도 ≥ 2, FINALIZED, 보존)은 EOF 봉인으로 성립한다.

## 22. DEF-G15-R1 — 건강 checkpoint 전용 thread(SLOW-4), W·`T_post`·K(구현)

- **배정:** root r152·r172·r205·r219. 계약 작성 rcy-claude-pb, 구현 rcy-claude-p8(G-P08b B1 작성자).
- **근거:**
  - 계약 r2 `build/def-g15-r1-contract/r2/contract.md`, 경우의 수 계획 r2
  - 재확인 R2(R2R-01~06은 봉인에서 닫음), 판정 r1·r2·r3(`build/def-g15-r1-contract/decisions-r3.json`)
  - pB 사전 검토 pre1 `build/def-g15-r1/review-pb-pre1/report.md`(PB-R1P-01~03)
  - G-P08b 판정 r7(`build/g-p08b-contract/decisions-r7.json`: P는 G-P08b r4로 앞당김)
  - D-9 (i) `T_post`(U2 작성자 pA 검토 요청)
- **경우의 수:** `build/def-g15-r1/case-space.md` `2ac4c70a…`(2026-12-23T22:51:44Z, 코드보다 먼저 봉인). 구현 중 차이는 `case-space-addenda.md`(AD-1~39)에 있다.
- **BASE:** 구현과 HEAVY는 `c8b9833` + G-P08b r4에서 했다(AD-31). 공개 기준은 사슬 위 tree다. 공개 부모는 CI-TIMING-06-FIX -r2 `f04acb9d`다(`42e23f41` 위 사슬: C4-DOCS -r2 `22efcfbd` → AM-3 `76f5c1d3` → G-P09a a-1 `10820e2b` → C4-LOCK r5.1 `1872e6c6` → DEF-G15-R3 -r2 `204a880f` → CI-TIMING-06-FIX -r2 `f04acb9d`). R1이 바꾸는 아홉 경로 가운데 이 부모의 blob이 seq-top r4 기준(main `42e23f41` + R3 r4 제품 + R3 r5 시험 2파일 + 06-FIX)과 다른 것은 이 문서(R3 -r2가 21.6을 덧붙임)뿐이다(새 시험 파일은 양쪽 모두 없다). 다시 맞춘 기록은 22.5에 있다. 공개 순서는 DEF-G15-R3 -r2 → CI-TIMING-06-FIX -r2 → 이 단위다. 이 단위 위로 TEST-QT-LIFETIME-02가 온다(판정 r7: 그 conftest 변경이 이 단위를 막지 않도록 이 단위 위로 옮김). 그 밖의 뒤 순서는 DEF-DESKTOP-RETRY-SPIN → CI-TIMING-07 → 07B다(`build/ci-timing-07-sweep/decisions-r1.json`).
- **P(계약 r2):** health bound의 `_HealthDeferred`를 capture 권위 확인이 지우지 않는 것. G-P08b r4가 같은 코드로 BASE에 넣었으므로 이 단위의 diff에는 없다. 행 F5a~F5d와 변이 MP1·MP2는 남는다(AD-32).

### 22.1 바꾼 것

| 파일 | 내용 |
|---|---|
| `src/recoryn/app/recording.py` | 건강 thread `recoryn-health-<sid>`: 시작은 `_accepting` 블록 뒤의 별도 try(시작 실패 = 쓰기 연기). 끝나는 조건은 Event·queue 닫힘·writer_error·소비자 종료·run id 변경이고 0.1초 조각으로 본다. K = max(1초, 2 × 직전 시도). Event를 세우는 곳은 `_drain`·`join_writer`·`_begin_epoch` 실패 두 곳이다. ACK 셋째 원소·`worker_alive`·`_join_workers`에 건강 thread가 들어간다. 비정상 종료는 drain이 쓰기 연기로 분류한다. 소비자의 `_checkpoint_health` 두 호출을 지웠다 |
| `src/recoryn/storage/library.py` | W(건강 thread bound만: 획득마다 `T_root` 50 ms, bound 누적 `W_cap` 150 ms), `T_post`(모든 health bound: COMMIT 반환 뒤 0.5초 조각으로 1.0초) |
| `tests/integration/test_health_checkpoint_thread.py`(신규) | 45행(노드 47). S 행의 실시간 문턱은 엄격 모드에서만 단언한다(아래). 변이 첫 실행 뒤 F1·F2는 R1에서 건강 thread가 살아 있음을 직접 단언하고(AD-36), F2는 기회 본문 밖으로 새는 예외도 넣는다(AD-38). rig 정리는 최대 30초 watchdog으로 join한다(AD-36) |
| `tests/integration/test_health_deferral_resolution.py` | G-P08b r4 행 C-5의 주입 조건이 건강 쓰기 주체를 건강 thread로 본다(AD-34). oracle은 그대로다 |
| `tests/integration/test_packet_split.py` | GS06-G: "마지막 fragment에서만 checkpoint" → "어느 fragment에서든 셀 frame은 packet 전체 또는 0" |
| `tests/integration/test_management_commit_isolation.py` | `_d08_order`: fence 게시자 = 건강 thread. fence-first는 사건으로 고정한다. 건강 쓰기 주체가 아닌 thread의 marking은 첫 capture fence 게시를 기다린다(AD-27, PB-R1P-03 (가)). `_ADMISSION_LIMIT`은 1.0초 그대로다. CI-TIMING-05-FIX가 공개되면 그 위로 재정렬하며 이 부분을 뺀다(AD-33) |
| `tests/unit/test_library_db_lanes.py` | L21(`_r13_query_only_case`)의 관측 창에 I14 방식 정지: `start()` 전부터 건강 기회 진입을 세고, 시작 직후 다음 시도 시각 셋을 inf로 두고 진행 중 연산을 기다린다. 정리 전에 되돌리고, 실패하면 건강 상태를 남긴다(AD-28, 판정 r3 L21 (A)). 다른 lanes 행은 그대로다 |

- **S 행 판정(AD-29, PB-R1P-02 (나)):** "거부 0"·`checkpoint_seq ≥ 4`·S11의 n ≥ 4·duty ≤ 0.4는 `RECORYN_R1_STRICT_TIMING=1`일 때만 단언한다. 이 변수는 로컬 HEAVY(S 행 묶음, 변이 MT1·MK1·MK2)에서만 켠다. CI suite에서는 같은 값을 junit 속성(`r1_strict_timing`·`r1_rejected`·`r1_checkpoint_seq`·`r1_attempt_starts`·`r1_duty`·`r1_deferrals_s`)으로 기록하는 특성으로 둔다. bytes·손실·영속 분기 같은 공통 단언은 늘 단언한다. `pyproject.toml`은 바꾸지 않는다.
- **정지 지연 상한(R2R-03 a):** n × (`W_cap` + d_COMMIT + `T_post`). 시도당 bound 수 n ≤ 4다(G-P08b r2 P08bI-05 뒤).
- **R3 인계(R2R-03 b):** R3 r1 §7.2의 정지 자동 재시도는 건강 thread만 남은 경우를 이어받지 않는다. 그 경우는 desktop의 `_ack_pending`으로 간다.
- **I5 (a):** "COMMIT 반환 뒤 root 재획득에서 생기는 fence 0"이다. `T_post`를 넘는 root 보유(F10)만 잔여다. DEF-TPOST-OBS(p8 I5 확인, §22.6.10·22.6.11): 잔여 fence가 남은 동안 건강 thread의 쓰기는 계속되고, health 읽기는 기존 fence 의미대로 거부된다: 공개 `capture_health()`와 위층의 관리 health 입력(`_health_input`)은 같은 입구에서 `SESSION_OPERATION_IN_PROGRESS`(공개 읽기는 실측)이고, 입구를 지나지 않는 capture 범위·중첩 호출만 `DELETION_HISTORY_UNAVAILABLE`(판독)이다. 그래서 desktop backend 기록과 stop의 `health_extra` 쓰기는 연기(`_defer_health`)되고, 같은 세션의 관리 확정·복구는 DEFERRED가 된다(원본 손실 0, 다음 프로세스나 재시도에서 회복).
- **동작 변화(R2R-06 b):** 기존 seam(`_real_health_fence`, lanes `_real_health_fence` 계열)은 `T_post` 만료 1.0초 뒤에 같은 `_HealthDeferred`·fence를 낸다. 호출마다 1.0초가 는다. G-P08b 시험 모듈도 느려진다(아래).

### 22.2 행과 결과(이 PC, offscreen, 한 번에 pytest 하나, L34)

| 게이트(다른 작업자 Recoryn 시험 0~19개가 함께 돌았다) | 결과 |
|---|---|
| 새 모듈 후보 LF / CRLF(CI 방식) | 47 / 47 passed(약 5분 20초. S 12행과 F4 5회 반복이 대부분) |
| 적응 후보 | `test_packet_split` 117, `test_management_commit_isolation` 27, unit `test_library_db_lanes` 86. CRLF 230(세 모듈 합) |
| G-P08b 모듈 on R1(AD-34 적응) LF / CRLF | 64 / 64 passed(약 210초, `T_post` 영향). 적응 전에는 C-5a·5b·5c·5e 4개가 실패했다(주입 thread 전제) |
| D08 ×10 / L21 ×10(후보) | 10/10 / 10/10 |
| 회귀 LF | `test_append_fencing` 183, `test_track_health`+`test_health_crash` 425, `test_append_durability_crash` 134, `test_seal_mutex` 104 passed |
| 정적 | ruff check·format 276파일, mypy `src/recoryn scripts packaging` 103 source files 0 issue |
| HEAVY 엄격 S(H-R1-S, 후보) | 14/14(S1~S12 엄격 + F4 + O2). 다른 Recoryn 시험 0. 거부 0을 단언하는 행은 모두 0, S1 seq 5, S11 시도 시작 4·duty 0.33 |
| HEAVY 변이 24(root r228: L35, 묶음마다 함께 돈 Recoryn pytest 0~2개) | **24/24 KILLED.** 첫 실행은 18 KILLED였다. 봉인 기대와 다른 여섯은 한 번 다시 돌려도 같았다. 원인은 셋이다. 변이 구현이 계획 정의보다 약했던 것(MT1·MT3, AD-35), 시험 약점(MF1·MJ1, AD-36·38), 지정 행이 가를 수 없던 것(MT1 S5·MT3·MT4·MO2, AD-37·37b)이다. 고친 뒤 다시 돌린 결과는 `runs/mutants-final.json`이다. MJ1은 행이 모두 실패한 뒤 프로세스가 끝나지 않았다(AD-39) |

| BASE(`c8b9833` + G-P08b r4 제품 + R1 시험) | 봉인 예상 FAIL | 관측 FAIL(엄격 모드, `runs/w3-base-strict`) |
|---|---|---|
| S | S3·S4·S5·S10·S11 | 같음 + S1·S2·S7(부하에 따라 실패, AD-30: BASE 거부 50·352·228, 다른 시험 10개) |
| L | L6·L10(FAIL-S) | 같음 |
| T | T5(FAIL-S) | 같음 |
| F | F5a·F5b·F5d·F6a·F9·F12 | F6a·F9·F12. F5a·F5b·F5d는 BASE가 P를 갖춰 통과한다(AD-32) |
| D | D1 | 같음 |

- 엄격 모드 BASE는 15 failed / 32 passed다.
- CI 방식 BASE(`runs/w3-base-ci`)는 7 failed / 40 passed다(L6·L10·T5·F6a·F9·F12·D1). S 행은 문턱을 단언하지 않으므로 BASE에서도 통과한다. 대신 기록한 특성으로 갈린다. 같은 날 CI 방식 거부 수는 다음과 같다.
  - BASE: S2 45, S3 275, S4 461, S5 45, S10 254, S11 1,148
  - 후보: 같은 행 모두 0. 다만 다른 시험 10개가 겹친 한 실행에서 S11이 574였다. 이어 S11을 3회 다시 돌렸을 때(다른 시험 10~19개)는 모두 0이었다.
  - 경계·기록 행 S8·S9는 두 쪽 모두 거부가 있다(설계상).

### 22.3 D08과 L21(판정 r3)

- **D08(PB-R1P-03 (가), AD-27):** WIP 2는 fence-first의 등록 대기 기한을 `T_post` 뒤로 늘렸다(AD-26). 이것을 사건 고정으로 바꿨다. `_d08_order`의 `add` 감싸기가 첫 `capture` fence에서 `fenced`를 세우고, 건강 쓰기 주체가 아닌 thread의 `mark()`는 그것을 기다린다. mark-first가 writer checkpoint를 park해 반대 순서를 강제하는 것과 대칭이다. BASE에서는 건강 writer(소비자)가 자기 marking 전에 fence를 내므로 기다리지 않는다. 이것으로 CI-TIMING-OBS-05(PB-P08b-02, BASE에서 드문 fence-first 실패)의 D08 경쟁도 닫는다. 같은 고정은 별도 단위 CI-TIMING-05-FIX(pB)가 출처를 밝혀 재사용한다. 새 BASE 후보에서 ×10 통과했다. 옛 BASE에서는 후보 ×20·BASE ×20이 통과했다(`runs/r3b-summary.txt`).
- **L21(판정 r3 (A), AD-28):** WIP 2에서 후보는 단독 10/10 실패, BASE는 10/10 통과였다. 원인은 관측 창에 끼어드는 건강 thread의 쓰기였다(G-P08b B1 포함, W·`T_post`로 성공이 늘어남). 정지를 넣은 뒤 결과: 새 BASE 후보에서 lanes 모듈 86/86, L21 ×10 통과(약 21초, `T_post` 대기가 늘림).

### 22.4 남는 것

- O2의 p99 문턱은 드문 긴 막힘(1,200여 submit 가운데 몇 번)을 보지 못한다(AD-37, 관찰). MO2는 L5·T4·S 행이 잡는다
- pA의 D-9 (i) 검토, 비작성자 검토
- 공개 순서상 앞 단위(CI-TIMING-04b r5, CI-TIMING-05-FIX, TEST-QT-LIFETIME-01 r2, DEF-G13B-LIVESEL, DEF-FINALIZE-RECEIPT, DEF-G15-R3) 위 재정렬. `recording.py` 겹침은 R3의 `_begin_epoch`·`_join_workers`·`health_snapshot`이다
- 실제 장치·느린 디스크·백신 환경, fsync 경합(G-P17)은 확인하지 않았다. S 행의 지연은 sleep 모형이다.

### 22.5 사슬 위 재정렬(seq-top r1~r4, root r240·r254·r262·r275)

- **기준(판마다):**
  - r1(root r240): `42e23f4`(U2-FOLLOWUP-S3 후보) 위에 DEF-G15-R3 r4 후보(600d831c 병합본)를 얹은 tree다. R1이 바꾸는 파일마다 3-way 병합했다. base는 R1의 이전 BASE(`c8b9833` + G-P08b r4), ours는 이 기준, theirs는 R1이다. 증거는 `build/def-g15-r1/seq-top/`다.
  - r2(root r254): 기준에 CI-TIMING-06-FIX(isolation `lane_map_audit`의 `stop(timeout=60.0)`)를 더했다. 그 hunk는 R1 diff에 없다. 증거는 `seq-top/r2/`다.
  - r3(root r262): S2-1(mark-first에서 sealer가 아닌 marking은 sealer의 marking을 기다리고 기다렸는지 기록한다)과 S3-2(건강 writer 문구). 증거는 `seq-top/r3/`다.
  - r4(root r275): 기준을 main `42e23f41` + R3 r4 제품(`4eea3ec`의 src) + R3 r5 시험 2파일 + 06-FIX로 바꿨다. 이 기준은 dd16430c와 시험 두 파일만 다르다. isolation은 R3 r5판(F5 M1 전 권한 갱신, F6 worker를 남기지 않는 정리) 위에 06-FIX를 3-way로 얹고, 그 위에 R1 r3을 3-way로 얹었다(base는 dd16430c판). 두 병합 모두 충돌 0, 대칭이다. R1의 문장 변경은 두 기준에서 같다(docstring 제외, assert 235 유지). 나머지 R1 일곱 파일은 기준이 dd16430c와 같아 r3 bytes 그대로다. mark-first의 `hand_off` 주석과 docstring은 R1 전제로 고쳤다(BASE에서는 handoff 때 건강 쓰기가 없고, R1에서는 이미 진행 중인 건강 thread 쓰기가 끝날 수 있다; seq-top r3 확인 관찰). 증거는 `seq-top/r4/`다. 공개 판은 부모 `f04acb9d` 위다. 이 문서만 root 확인자가 3-way로 병합했다(base는 r4 기준 문서, 양쪽이 21.5 끝에 덧붙여 충돌 1, 21.6 다음 22로 풀었다). 나머지 여덟 파일은 부모 blob이 r4 기준과 같아(새 시험 파일은 양쪽 모두 없다) r4 bytes 그대로다.
    - 21.6의 isolation 줄 번호: R1이 그 앞의 `_d08_order`·`_d08_order_facts`를 고쳐 줄이 33줄 늘어, 21.6 '남는 틈'의 `recorder.start()`(1369행)와 `try:`(1498행)는 R1 공개 뒤 1402행과 1531행이다. 21.6 본문(DEF-G15-R3 -r2)은 그대로 둔다.
- **병합:** `recording.py`(R3)·`library.py`(FINALIZE)·isolation 시험(600d831c + R3)은 충돌 0이다. 셋 다 대칭이고 재생이 일치한다. 나머지 시험 셋은 기준이 R1의 BASE와 같아 R1 bytes 그대로다.
- **적응(seq-top 부록):**
  - AD-40: isolation의 D08 고정은 600d831c의 것을 쓰고 R1의 AD-27은 뺐다. 그 줄의 "건강 쓰기 주체"를 R1 전제(건강 thread)로 맞췄다.
  - AD-41: R3가 sealer FIFO를 녹음마다 정한다(`seal_capacity`, 모듈 상수 `SEAL_CAPACITY` 없음). 그래서 S8은 이 녹음의 C로 `T_tol(C)`를 잡고, 관측 창을 지연 + 2초 이상으로 늘렸다.
  - AD-42: CI-TIMING-04b의 forced 행 G17-NS-03b·05b는 BASE에서는 소비자의 첫 block에서 강제 거부가 일어난다. R1에서는 건강 thread의 첫 시도(시작 1초 뒤) 전에 짧은 actor가 stop한다. 그래서 forced 장치가 stage-13 stop 직전에 거부 한 번을 기다리게 했다(최대 10초). BASE에서는 기다리지 않는다. 이 파일이 R1 파일 집합에 들어온다.
- **결과:**

| 실행(이 PC, 한 번에 pytest 하나, L34, 함께 돈 Recoryn pytest 0~1개) | 결과 |
|---|---|
| 새 모듈 LF / CRLF(CI 방식) | 47 / 47 |
| isolation LF / D08 | 27. D08 ×5와 ×10이 모두 통과했다. ×10은 두 순서를 기록했다. mark-first는 sealer가 fence 0에서 marking하고 끝났다. fence-first는 첫 capture fence를 건강 thread가 냈고, 소비자와 sealer의 marking이 모두 그 fence를 기다린 뒤 거부됐다 |
| D08 대조(isolation만 600d831c·R3 판) | 실패. 붙잡을 건강 COMMIT이 소비자 thread에서 오지 않아 15초 대기가 끝났다(PB-R1-01의 실측과 같다) |
| resolution / packet_split + lanes LF | 64 / 203. CRLF는 isolation 포함 네 모듈 합 294 |
| R3·FINALIZE·UI | `test_seal_backpressure` + `test_finalize_receipt` + `tests/ui/test_capture_start_ui.py` 553, `test_seal_mutex` 104 |
| 회귀 | `test_append_fencing` + `test_track_health` + `test_health_crash` 610. `test_append_durability_crash`는 AD-42 전 2 failed, 뒤 152(LF·CRLF), 같은 시험을 BASE 제품에서 돌려도 152 |
| Qt 모듈 다음 R1 모듈(한 세션, conftest의 `gc.freeze` 경로) | 540 passed |
| BASE(기준 tree + R1 시험, CI 방식) | 8 failed / 39 passed. 일곱(L6·L10·T5·F6a·F9·F12·D1)은 예상대로다. L5는 모듈 실행에서 실패했고 단독 3회는 통과했다(BASE 쪽 시점, AD-39) |
| 정적 | ruff check·format 283파일, mypy 103 source files 0 issue |

- **r4 실행(r4 기준 tree, 이 PC, 한 번에 pytest 하나, L34, 함께 돈 Recoryn pytest 0~2개):**
  - isolation LF / CRLF 27 / 27
  - D08 ×5 두 순서: mark-first는 sealer가 fence 0에서 marking하고 끝났다. fence-first는 첫 capture fence를 건강 thread가 냈고, 두 marking이 그 fence를 기다린 뒤 거부됐다
  - 확인자 탐침 P1 ×3: 3/3. 소비자가 sealer의 marking을 기다린 뒤(`waited_for_sealer_mark` true) 전이 없이 끝났다
  - 새 모듈 LF / CRLF 47 / 47
  - R3 back-pressure(R3 r5 시험) LF / CRLF 32 / 32
- **COMMIT 뒤 D 보유(U2 작성자 pA의 D-9 (i) 검토 RD9-01, 판정 r8):** `T_post`는 root 재획득마다 새로 쓰는 예산이고 health section은 COMMIT 뒤 root를 두 번(COMMIT 반환 뒤와 PRAGMA busy_timeout 복원 때) 다시 잡으므로, COMMIT 뒤 D 보유의 최악은 약 2 × `T_post`(약 2초)로 G09D-01의 10초 안이며, 계약 §5.7의 문언과 R2R-03(a)의 정지 지연식(22.1)은 이 배수를 넣어 n × (`W_cap` + d_COMMIT + 2 × `T_post`)로 읽는다.

### 22.6 DEF-TPOST-OBS: health COMMIT 뒤 root 재획득 대기의 기록(봉인, 기준 main `5bf2dd2b`)

- **판정:**
  - `build/def-tpost-obs/decisions-r1.json`~`decisions-r3.json`
    - 설계 v3 `c840a1e7` 수락
    - RV3-A1 안 (나): COMMIT(section view)마다 계수 재시작과 두-COMMIT unit 행
    - U4·U6 rig 메모
  - 배정 r327
- **probe에 따른 행 정정(구현 첫 단계, `build/def-tpost-obs/impl/probe/report.md` `955cba00`):**
  - P-1: 건강 section마다 COMMIT 뒤 root 획득은 한 번이다(`_health_authority.__exit__` → `_without_root`, 건강 스레드·제어 thread 모두).
  - P-2: fence가 있어도 건강 COMMIT은 다음 K 주기에 계속되고, R1 rig의 feed·공개 읽기는 fence를 풀지 않는다.
  - 그래서 설계 v3의 O5는 사실 행 O5'로, O8'은 feed 없는 반복 행으로 바꾸고, O8'-0은 뺀다. 제품 논리는 판정 r3 그대로다.

#### 22.6.1 계약(제품, `src/recoryn/storage/library.py`)

| 자리 | 규칙 |
|---|---|
| `_SQLBound` | `post_commit_reacquires: int = 0`, `post_commit_view: Any = None` |
| `_post_commit_point(state)` | health bound이고, 이 thread가 root를 쥐지 않았고(`not _sql_root_owned()`), 지금 section view의 `commit_returned`가 참일 때만 센다 |
| | view가 `state.post_commit_view`와 다르면(`is not`) 계수를 0으로 하고 그 view를 기억한다(RV3-A1 안 나) |
| | 그다음 +1 한다. 1이면 `"commit"`, 2 이상이면 `"restore"`, 아니면 `None` |
| `_acquire_sql_root` | `state.failed` 검사 뒤, **비차단 시도 앞에서** point를 구한다 |
| | 비차단 실패 뒤 `point is not None`이면 `_acquire_post_commit_root(state, point)`로 간다 |
| | 옛 조건(health ∧ commit_returned)과 같은 뜻이다: 비차단 실패면 이 thread는 root(RLock)를 쥐지 않았다 |
| `_acquire_post_commit_root(state, point)` | 대기 0.5 s 조각, 최대 1.0 s(지금과 같음) |
| | 결과 `outcome ∈ {"acquired","stalled"}`, `waited = clock − 시작` |
| | `stalled`이거나 `waited >= _HEALTH_POST_RECORD_SECONDS`(0.1)면 `_publication_waits`에 정확히 키 여섯을 넣는다: `{"kind": "health", "phase": "health_post_commit", "point": point, "seconds": waited, "outcome": outcome, "past_deadline": F2와 같은 식}` |
| | `stalled`면 `_log.warning("HEALTH_POST_COMMIT_WAIT point=%s outcome=%s seconds=%.3f", …)` 한 줄을 낸 뒤 `raise self._defer_sql_bound()`(bound 안, F2 선례) |
| §8 결정 | 1 stall 한 번에 한 줄, 2 bound 안, 3 고리 32·문턱 0.1 s, 4 `test_append_fencing.py:1489`·`:1590` phase 거름을 이 단위에 |

#### 22.6.2 입력 분할과 분모

| 축 | 값 |
|---|---|
| A 대기 결과 | 경합 없음 / 0.1 s 미만 / 정확히 0.1 s / 0.1 s 넘게 획득 / stall |
| B 차례 | 1번째 / 2번째 이상 / 재진입(세지 않음) |
| C 범위 | 같은 view / 새 view(같은 bound) / 새 bound |
| D bound 종류 | health(건강 스레드) / health(제어 thread) / register / 없음(`force=True`) |
| 분모 | 5 × 3 × 3 × 4 = 180 |

- **불가능·동치 칸:**
  - register·없음 bound는 A·B·C와 무관하게 이 기록이 0이다(U8·O10이 대표).
  - 제품 경로의 B = 2번째 이상은 지금 코드에서 생기지 않는다(P-1). unit에서만 만든다.

#### 22.6.3 unit 행(새 `tests/unit/test_health_post_commit_record.py`, 결정적)

- **rig:**
  - 실제 `Library(tmp_path)`의 `_mutex`를 상태 있는 가짜 `FakeRoot`로 잠시 바꾼다(try/finally 복원).
  - `_sql_bounds.current = _SQLBound(...)`, `_sql_current.value = SimpleNamespace(view=SimpleNamespace(commit_returned=True))`
  - `library_module._publication_clock`를 가짜 시계로 바꾼다(0.0 시작).
- **`FakeRoot`:**
  - 다른 보유자는 `free_at`(None = 영원)에 놓는다.
  - 비차단 획득은 `now >= free_at`일 때 성공한다.
  - `acquire(timeout)`은 `free_at − now <= timeout`이면 `now = free_at`로 성공하고, 아니면 `now += timeout`으로 실패한다. **시계를 미는 곳은 이것뿐이다.**
  - 재진입: 이 thread의 depth > 0이면 즉시 성공한다. `release`는 depth −1이다.
  - `_is_owned()`는 depth > 0이다(U3에서는 0이라 False, 판정 RV2-A3·검토 U4·U6 메모).
- **값:** 2진 정확 값(0.25, 0.5)과 경계 0.1(`0.1 − 0.0`)만 쓴다.

| 행 | 입력 | 기대(손 literal) |
|---|---|---|
| U1 | `free_at = 0.0999` | 기록 0, 경고 0, 계수 1 |
| U2 | `free_at = 0.1` | 기록 정확히 `{"kind": "health", "phase": "health_post_commit", "point": "commit", "seconds": 0.1, "outcome": "acquired", "past_deadline": False}`, 경고 0 |
| U3 | `free_at = None` | `_HealthDeferred`(type 정확), 기록 `{… "seconds": 1.0, "outcome": "stalled", "point": "commit" …}`, 경고 정확히 `["HEALTH_POST_COMMIT_WAIT point=commit outcome=stalled seconds=1.000"]`, `state.failed`, depth 0 |
| U4 | 같은 view: ① 비차단 성공 → release → ② `free_at = now + 0.25` | 기록 1(②) `point == "restore"`, `seconds == 0.25`, 계수 2 |
| U5 | bound A에서 ① 비차단 성공. 새 bound B(**같은 view 객체**, bound 범위만 떼어 봄)에서 `free_at + 0.25` | B의 기록 `point == "commit"`(bound마다 0부터) |
| U6 | depth 1(이미 쥠)에서 재진입 → release 둘 → `free_at + 0.25` | 기록 `point == "commit"`(재진입 세지 않음) |
| U7(RV3-A1) | 같은 bound: view1 ① 비차단 성공, ② 0.25 경합 → view2로 바꾸고 ③ 0.25 경합 | 기록 point 순서 `["restore", "commit"]`(COMMIT마다 첫 재획득이 commit) |
| U8 | register bound(마감 없음 대신 넉넉한 마감)에서 `commit_returned` 참, 0.25 경합 | `health_post_commit` 기록 0, 계수 0, F2 기록(`phase == "publication"`) 1 |

#### 22.6.4 통합 행(`tests/integration/test_health_checkpoint_thread.py`, R1 rig)

| 행 | 입력 | 기대 |
|---|---|---|
| O1 | feed 0, 건강 checkpoint 성공 ≥ 2 | `health_post_commit` 기록 0, 경고 0 |
| O2 | feed 0, COMMIT 반환 hook에서 root 0.03 s | 기록 0, 경고 0 |
| O3 = R1-F9 | 0.3 s(기존 단언 유지) | 기록 정확히 1: `commit`, `acquired`, `seconds >= 0.1`. 경고 0 |
| O4 = R1-F10 | 1.5 s(기존 단언 유지) | 기록 정확히 1: `commit`, `stalled`, `seconds >= 1.0`. 경고 정확히 1줄 `^HEALTH_POST_COMMIT_WAIT point=commit outcome=stalled seconds=\d+\.\d{3}$` |
| **O5'(P-1)** | feed 0, `library._post_commit_point` spy, 건강 checkpoint 성공 ≥ 2 | 건강 스레드의 point가 모두 `"commit"`이고 2개 이상, `"restore"` 0, 기록 0 |
| O6 = R1-F12 | 제어 thread, 0.3 s(기존 단언 유지) | 기록 정확히 1: `commit`, `acquired`. 경고 0 |
| O7 | feed 0, 첫 checkpoint 뒤 고리에 F2 모양 32건(`seconds = i`)을 넣고 1.5 s | `len == 32`, 마지막 = health `stalled` `commit`, 앞 31건 = 넣은 것의 `[1:]` |
| **O8'(P-2)** | feed 0. `seam.on_commit`이 건강 스레드의 `_checkpoint_health` 시도 안 COMMIT(Rig `local.attempt`)에서만, 보유자가 없을 때 root를 1.5 s 쥔다(재무장). 약 10 s | stalled 기록 수 = 경고 줄 수 = N ≥ 2. 이웃 경고 `created` 차 ≥ 2.9 s. 모든 기록 `commit`. 끝에 `sid in _sql_fenced`(fence가 있어도 COMMIT이 계속됨) |
| O9 | 모든 O 행 | 기록 키 집합 정확히 여섯, `point ∈ {"commit","restore"}`, 기록 값과 경고 글에 세션 id·root 경로·run id 0 |
| O10 | 제어 thread `_health_call(defer_capture_health, …, force=True)` 중 0.3 s | 기록 0 |

- **기존 시험 phase 거름(결정 4):** `tests/integration/test_append_fencing.py:1489`·`:1590`의 `last = list(library._publication_waits)[-1]`을 `health_post_commit`을 거른 목록의 마지막으로 바꾼다. 단언 자체는 그대로다.
- **읽기 규칙(TP-03):** 고리는 `list(library._publication_waits)` 스냅숏 또는 join 뒤에 읽는다.

#### 22.6.5 독립 oracle

- **unit:** 가짜 시계·mutex의 정해진 값에서 손 literal로 낸 기록·경고 글이다. 제품 상수 import는 `_HealthDeferred` type과 `_SQLBound` 생성뿐이다.
- **통합:** 하한(`>= 0.1`, `>= 1.0`, `>= 2.9`)과 개수만 본다. 상한은 없다(TP-05).
  - O8'의 2.9 s: K 식에서 stall 시도 길이 d ≥ 1.0 → 다음 시작 ≥ 끝 + 2d → 이웃 경고 ≥ 3.0 s다.

#### 22.6.6 변이(정확히 한 번 편집, 지정 행만, LF)

| ID | 변이 | 죽일 행 |
|---|---|---|
| T1 | stall에 기록 없음 | U3, O4 |
| T2 | 문턱 0 | U1, O2 |
| T3 | stall만 기록 | U2, O3, O6 |
| T4 | acquired에도 경고 | U2, O3 |
| T5 | 경고에 세션 id | O9 |
| T6 | phase를 `"publication"` | U2, O3 |
| T7 | `raise` 뒤 기록(기록 없음) | U3, O4 |
| T8 | `seconds`에 상수 | U2 |
| T9 | `maxlen` 변경 | O7 |
| T10 | 조각마다 경고 | U3 |
| T11 | 프로세스당 경고 한 번 | O8' |
| T12 | stall마다 경고 둘 | O8', U3 |
| T13 | `>=` → `>` | U2 |
| T14 | point 늘 `"commit"` | U4, U7 |
| T15 | 계수를 Library에 둠(bound 아님) | U5 |
| T16 | 증가를 비차단 시도 뒤로 | U4 |
| T17 | 재진입도 셈 | U6 |
| T18 | view마다 재시작 없음 | U7 |
| T19 | health 아닌 bound도 셈 | U8 |

#### 22.6.7 실행 계획(L34)

- **지금(슬롯 없이):**
  - 짧은 단일 모듈만, 한 번에 하나, 시작마다 commit ≥ 3 GB
  - unit 새 파일 전체
  - `test_health_checkpoint_thread.py`의 O·F9·F10·F12 행
  - `test_append_fencing.py`의 두 phase 거름 행
  - ruff·mypy
- **HEAVY 차례(p9 → p8 → pB):**
  - 세 모듈 전체 LF·CRLF
  - 영향 모듈(`test_append_fencing.py`, `test_management_commit_isolation.py`, `test_library_db_lanes.py`, `test_seal_mutex.py`) 묶음
  - `:1590` SR 빈도 probe 반복
  - 변이 T1~T19

#### 22.6.8 남는 위험

- TPO-R1(실장비 계수는 영속 sink가 필요)은 그대로다.
- `"restore"`는 지금 제품 경로에서 나오지 않는다(P-1). 미래 경로 대비이고 unit이 덮는다.

#### 22.6.9 봉인 추록 r2(판정 r4 TI-01·I5, 코드 검토 `review-root-impl-r1` `23c23d75`)

- §22.6.1~22.6.8의 bytes는 봉인 `19cf971e` 그대로다. 행·변이 수는 바뀌지 않는다.
- **TI-01(FU-F4 규칙: 지연 상한은 `RECORYN_R1_STRICT_TIMING`, 기본 실행은 구조 단언 + 넉넉한 대기):**

| 행 | 봉인 §22.6.4 | r2 |
|---|---|---|
| O2 | 0.03 s 보유 → 기록 0, 경고 0 | **보유 0.01 s.** "기록 0"은 STRICT_TIMING에서만 단언한다. 기본 실행은 경고 0과, 기록이 있다면 모두 `seconds >= 0.1`(문턱 일관성)만 단언한다 |
| O8' | 약 10 s 실행 뒤 단언 | **stalled 기록이 2개가 될 때까지 최대 60 s 기다린 뒤** 단언한다. N ≥ 2, 경고 = N, 이웃 간격 ≥ 2.9 s(하한 유지), 모두 `commit`, fence 남음 |
| O8'·O10의 새 hook | `taken.wait(5)` | `taken.wait(15)` |

- **I5(p8 확인 `build/def-g15-r1-fu-f4/i5-check/report.md` `44e9118b` CONSISTENT, 판정 r4 `r1_notes_i5`):**
  - O8' 끝에 공개 `capture_health()`가 `StateConflict("DELETION_HISTORY_UNAVAILABLE")`로 거부됨을 단언한다(잔여 fence의 기존 의미, 선택 단언).
  - §22 I5 (a) 줄에 한 문장을 더한다(아래 "공개 문서 문장").
- **공개 문서 문장(§22 I5 (a) 줄 끝):** "잔여 fence가 남은 동안 건강 thread의 쓰기는 계속되고, 관리·공개 health 읽기(`capture_health()` 등)는 기존 fence 의미대로 `DELETION_HISTORY_UNAVAILABLE`로 거부된다. 그래서 desktop backend 기록과 stop의 `health_extra` 쓰기는 연기(`_defer_health`)되고, 같은 세션의 관리 확정·복구는 DEFERRED가 된다(원본 손실 0, 다음 프로세스나 재시도에서 회복)."

#### 22.6.10 봉인 정정 r2a(실행 결과에 따른 정정)

- §22.6.9(추록 r2 `f4753b76`)의 bytes는 그대로다. 이 절이 그 가운데 한 줄을 고친다.
- **고치는 것:** O8' 끝의 공개 읽기 거부 단언의 code
  - 추록 r2는 p8 판독대로 `StateConflict("DELETION_HISTORY_UNAVAILABLE")`라 적었다.
  - r2 첫 실행에서 실제 값은 **`StateConflict("SESSION_OPERATION_IN_PROGRESS")`**였다(`runs/hct-rows-lf.log`).
- **까닭(판독, `5bf2dd2b`):**
  - 공개 `capture_health(sid)`(`for_capture=False`, `library.py:3229-3240`)는 `session_id`가 있는 비 query-only `_sql_section`을 연다.
  - fence가 있는 세션이면 그 입구(입구 reconcile `:1815-`, `_live` `:1634`)가 `SESSION_OPERATION_IN_PROGRESS`로 거부한다.
  - probe P-2의 "discard 시도 0, `StateConflict`"와 같다.
  - p8이 짚은 `_job_authority_state` → `DELETION_HISTORY_UNAVAILABLE`(`:944`)은 관리 health 입력 경로(`_health_input`)의 거부다.
- **행:** O8'은 `StateConflict` 형과 args `("SESSION_OPERATION_IN_PROGRESS",)`를 단언한다.
- **공개 문서 문장(§22 I5 (a)):** 공개 `capture_health()`는 `SESSION_OPERATION_IN_PROGRESS`(실측)로, 관리 health 입력은 `DELETION_HISTORY_UNAVAILABLE`(판독)로 나눠 적는다.

#### 22.6.11 봉인 정정 r3(p9 재확인 r2 P9-R2-01, 판정 r5)

- §22.6.9(추록 r2 `f4753b76`)와 §22.6.10(정정 r2a `38ea88e8`)의 bytes는 그대로다. 이 절이 §22.6.10 끝 줄과 §22 I5 (a) 줄의 한 구절을 고친다. 시험·코드는 바뀌지 않는다.
- **고치는 구절:** "관리 health 입력은 `DELETION_HISTORY_UNAVAILABLE`(판독)"
- **까닭(판독, `library.py` blob `99460562`, `5bf2dd2b`와 사슬 머리 `64af9192`에서 같음):**
  - 관리 health 입력 `_health_input(session_id)`(`capture=False`, `:3393`)은 `_health_authority`(`:3263-3268`)에서 먼저 `self._sql_section(session_id, purpose="_health_authority_probe")`를 연다.
  - 이것은 공개 `capture_health()`(`:3229-3239`)와 같은 모양(세션 id, query-only 아님)이다. 그래서 위층 호출(현재 section·bound 없음)은 같은 입구 reconcile에서 `SESSION_OPERATION_IN_PROGRESS`로 거부된다.
  - `DELETION_HISTORY_UNAVAILABLE`은 입구를 지나지 않는 호출에서만 난다: capture 범위(`capture=True`, 예 `capture_health(..., for_capture=True)`)와 중첩 호출이 `_job_authority_state`(`:944` `HISTORY_UNAVAILABLE`)를 거쳐 `_health_input`(`:3399-3401`)에서 받는다.
  - §22.6.10의 "p8이 짚은 `_job_authority_state` → `DELETION_HISTORY_UNAVAILABLE`은 관리 health 입력 경로의 거부"도 이 범위(입구 뒤)로 읽는다.
- **인과는 그대로다:** desktop backend 기록(`desktop.py:378`, 사슬 머리 줄)과 stop의 `health_extra`(`recording.py:1566`)는 둘 다 먼저 공개 `library.capture_health(...)`를 부른다. 그래서 그 연기는 `SESSION_OPERATION_IN_PROGRESS` 거부(실측)에서 온다.
- **공개 문서 문장(§22 I5 (a), 바뀐 구절):** "health 읽기는 기존 fence 의미대로 거부된다: 공개 `capture_health()`와 위층의 관리 health 입력(`_health_input`)은 같은 입구에서 `SESSION_OPERATION_IN_PROGRESS`(공개 읽기는 실측)이고, 입구를 지나지 않는 capture 범위·중첩 호출만 `DELETION_HISTORY_UNAVAILABLE`(판독)이다."
- **실측 근거 문구(p9 R-2):** §22.6.10의 "`runs/hct-rows-lf.log`"는 정정 뒤 재실행 로그(9 passed)다. 그 값은 그 재실행이 `args == ("SESSION_OPERATION_IN_PROGRESS",)` 단언으로 통과한 것이 증명한다. 실패한 첫 실행 로그는 덮어써져 남아 있지 않다. r3부터는 실행마다 로그를 따로 둔다.

## 23. DEF-DESKTOP-RETRY-SPIN: 정지 재시도 시도 사이 최소 간격(기준 DEF-G15-R3 r4 `d1a4ffa0`, 공개는 R3 뒤)

근거: 제안 r2 `build/def-desktop-retry-spin/proposal-r2.md` `980335118d6b49ec`(판정 `decision-r1.json` `39c12a48` 방향 B, root 배정 r250), pA 검토 r1 `888f1ab1`(PA-01~03)

### 23.1 요구와 위험

- **요구:** `DesktopRecorder.stop()`의 자동 재시도(R3)가 즉시 `WRITER_ACK_PENDING`을 받을 때 한 core를 다 쓰지 않는다.
  - 이웃 시도의 시작은 `STOP_RETRY_MIN_INTERVAL`(0.5 s) 이상 떨어진다.
  - 실패한 시도가 그보다 짧으면 **남은 시간만** 쉰다. 길면 쉬지 않는다.
  - 쉬는 중의 `cancel_stop_retry()`는 곧바로 끝낸다.
- **바뀌지 않아야 하는 것:**
  - 제품 경로(실패 시도마다 `_join_workers(5.0)`, 시도 ≥ 2.9 s)의 시점과 시도 수
  - 창 65 s·상한 120 s 검사식과 그 순서(포기 검사가 쉼보다 먼저)
  - `ack_pending`·`note_stop_retry`·다른 오류 경로
  - 녹음 저장 경로: 쉼은 소스가 닫힌 뒤에만 있고 어떤 잠금도 쥐지 않는다. 포기해도 원본이 남고 다시 정지하면 모두 회복된다.
- **위험:**
  - 산술 오류(늘 MIN, 짧으면 MIN 통째로, 루프 시작부터 잼)
  - 순서 오류(쉼이 포기 검사 앞)
  - 깨지 않는 쉼(`time.sleep`)
  - 취소 뒤 한 번 더 시도, 취소 뒤 다시 던지지 않음
  - 벽시계에 기댄 시험의 CI 흔들림

### 23.2 계약

```python
STOP_RETRY_MIN_INTERVAL = 0.5
...
            while True:
                attempt = _stop_clock()
                try:
                    result = recording.stop(health_extra=extra)
                    break
                except RecordingError as error:
                    ...  # R3: progress, cancel / window / cap checks, raise
                    remaining = STOP_RETRY_MIN_INTERVAL - (now - attempt)
                    if remaining > 0 and self._stop_cancel.wait(remaining):
                        raise
```

- `now`는 포기 검사가 쓰는 실패 직후의 `_stop_clock()` 읽기다(`_registered`보다 먼저 읽힘).
- 쉼은 `self._stop_cancel.wait`로만 하고, 시각은 `_stop_clock()`으로만 읽는다. 이 둘이 가상 시간 시험의 seam이다.
- `remaining > 0`은 엄격하다. d = MIN이면 쉼 호출이 없다.
- MIN = 0이면 쉼이 없어 R3 r4와 같다.
- **상한 넘침:** 마지막으로 통과한 실패 뒤의 쉼은 `started + CAP`을 넘을 수 있다. 넘침은 MIN + d 이하다. 그동안 `stop_retry_left_s`는 0이다. 제품 경로는 쉼이 없어 R3와 같다.

### 23.3 입력 분할

| 축 | 값 | V 대표(가상 s) | R 대표(실시간) |
|---|---|---|---|
| F 실패 시도 길이 d | f1 긴 d ≥ MIN | 1.0 | 1.0 s 막힘 |
| | f2 즉시 | 0 | ≈ 0 |
| | f4 짧은 0 < d < MIN | 0.25 | 0.2 s 막힘 |
| | f3 섞임 | 주기 (0, 0.25, 1.0) | — |
| | 경계 | 0.5 / 0.4375 / 0.5625 | — |
| P 진행 | p0 없음 / p1 창 안 한 번 / p2 매 실패 뒤 | 끝난 시도 수 기준 각본 | |
| E 끝 | e1 k ≥ 2번째 성공 / e2 창 / e3 상한 / e4 쉼 중 취소 / e5 시도 중 취소(그 시도 실패) / e6 다른 오류 | e6 = `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED` | |
| W 창 | w65 기본 / ws 작은 값 / w0 | | |
| M 최소 간격 | m 양수(0.5, R04·L2는 3.0) / m0 | | |
| C 부르는 곳 | `stop()` / `close()`(상태 RECORDING) | | |

- **dyadic 값:** V의 모든 길이·창·상한·취소 시점은 0.0625의 배수인 dyadic 값이다. 그래서 가상 시계 덧셈이 정확하고, 기대는 `==`로, 창·상한의 `>=` 경계도 정확히 고정한다.

### 23.4 분모

- **Ω** = F 4 × P 3 × E 6 × W 3 × M 2 × C 2 = 864
- **제외:**

| ID | 규칙 | 근거 | 수(첫 규칙 기준) |
|---|---|---|---|
| X1 | e4 ∧ (f1 ∨ m0 ∨ w0) | 쉼이 없다 | 108 |
| X2 | w0 ∧ (e1 ∨ e3) | 첫 실패에서 늘 포기한다 | 96 |
| X3 | ¬w0 ∧ e2 ∧ p2 | 매 실패 뒤 진행이 창을 되감는다 | 32 |

- **|F| = 628**
- **V로 만들 수 없는 칸 20:** m0 ∧ f2 ∧ ¬w0 ∧ (e2 ∨ e3)
  - 가상 시계가 멈춰 각본 끝에 닿는다.
  - 실시간에서는 R3 r4의 바쁜 루프 자체다.
  - 행을 두지 않는다. m0의 뜻은 V26이 고정한다.
- **덮기(필수):**

| ID | 기준 | 수 |
|---|---|---|
| K1 | 축마다 모든 값 | 21값 |
| K2 | (F × E) 성립 쌍 | 23 |
| K3 | (W × F) | 12 |
| K4 | d 경계, 창·상한 `>=` 경계, 상한 넘침 | — |
| K5 | 녹음 저장 경로·손실 행 | L1·L2, Ω 밖의 불변식 행 |
| K6 | 독립 모델 생성 비교 | M01 |

### 23.5 시험 계층(`tests/integration/test_desktop_stop_retry.py`, 새 파일)

- 제안 r2의 `tests/unit/`에서 옮겼다. L 행이 실제 `Library`·SQLite·thread를 쓰므로 `integration` 표지다.

**공통 가짜 `FakeRecording`**
- `stop(health_extra)`는 각본의 i번째 `(d, 결과)`를 따른다. 결과는 ack, ack + 안에서 취소(공개 API `cancel_stop_retry()`), ok, err다.
- 각본을 넘는 호출은 `ScriptEnd`(시험 전용 예외)를 낸다. 그래서 루프를 늘리는 변이도 멈추지 않고 실패한다.
- `health_snapshot()`의 `storage_backlog.registered`는 **끝난 시도 수**로 각본을 따른다. 호출 수와 무관하다.
- `note_stop_retry` 기록, `sources_released`, `join_writer` 횟수, `epochs = {}`, `session_id`를 둔다.
- `DesktopRecorder(FakeLibrary(), factory)`에 `recording`만 꽂는다. `FakeLibrary.get_session().state`는 RECORDING이다.

**V(가상 시간)**
- `desktop._stop_clock`을 가상 시계로 바꾼다(0.0 시작). 가짜 `stop`이 시계를 d만큼 민다.
- `recorder._stop_cancel`은 `FakeEvent`다.
  - `wait(τ)`는 τ를 적고 시계를 τ만큼 민 뒤 거짓을 돌려준다.
  - 각본의 "j번째 쉼 +x 취소"면 x만 밀고 깃발을 세운 뒤 참이다. 이미 서 있으면 참이다.

**R(실시간)**
- 실제 시계를 쓴다. `recorder._stop_cancel`은 `SpyEvent(threading.Event)`다. τ, 들어감과 나옴을 적고 실제 `wait`를 부른다.
- 가짜 막힘은 다른 Event의 `wait(d)`다(CPU 0).
- 취소는 다른 thread(`threading.Timer`)가 한다.

**L(실제 저장)**
- 실제 `Library`, 실제 `RecordingService`, 실제 `DesktopRecorder`를 쓴다. 두 트랙(mic, system loopback)이다.
- 가짜 소스가 desktop 콜백으로 트랙마다 구별되는 10 ms block을 넣는다.
- 정지 때 그 service 인스턴스의 `stop`을 감싼다. 처음 k번은 즉시 `WRITER_ACK_PENDING`을 내고 service는 부르지 않는다. 앞으로 생길 수 있는 즉시 실패 경로의 대역이다.

**M(모델)**
- 시험 파일 안에 §23.2 문장으로 쓴 시뮬레이터를 둔다. 구현을 import하지 않는다.
- Hypothesis가 각본을 만든다. V harness 위 실제 `DesktopRecorder`의 관측과 `==`로 비교한다.

### 23.6 V 행(CAND = B, MIN 0.5, CAP 120, W 65, C stop이 기본)

공통 기대:
- `note_stop_retry` 기록 = `[CAP, None]`
- 실패 끝이면 그 `RecordingError` args이고 `capture_progress().ack_pending`이 참이다.
- 성공 끝이면 ack가 거짓이고 `_control_mode == "ENDED"`다.

보조 불변식(모든 V·M):
- 이어진 이웃 시도: `시작_{k+1} − 시작_k = max(d_k, MIN)`
- 쉼 인자 = `MIN − d_k`(양수일 때만)
- 취소를 본 뒤 시도 0

| 행 | 쌍 | 각본, P·W·CAP·M·C | 시도 시작 | 쉼 인자 | 끝 | BASE |
|---|---|---|---|---|---|---|
| V01 | f2·e1 | 0 ack ×3 → ok(0) | 0, .5, 1, 1.5 | .5 ×3 | ok 1.5 | FAIL |
| V02 | f2·e2 | 0 ack 반복 | 0 … 65(131) | .5 ×130 | ACK 65.0 | FAIL |
| V03 | f2·e3 | 0 ack 반복, p2 | 0 … 120(241) | .5 ×240 | ACK 120.0 | FAIL |
| V04 | f2·e4 | 0 ack 반복, 쉼 #2 +.125 취소 | 0, .5, 1 | .5, .5, .5 | ACK 1.125, 취소 뒤 시도 0 | FAIL |
| V05 | f2·e5 | 0 ack, 0 ack, 0 ack + 취소 | 0, .5, 1 | .5, .5 | ACK 1.0 | FAIL |
| V06 | f2·e6 | 0 ack ×2 → err(0) | 0, .5, 1 | .5, .5 | err 1.0 | FAIL |
| V07 | f1·e1 | 1 ack ×2 → ok(1) | 0, 1, 2 | — | ok 3.0 | PASS |
| V08 | f1·e2 | 1 ack 반복, W 2.5 | 0, 1, 2 | — | ACK 3.0 | PASS |
| V09 | f1·e3 | 1 ack 반복, p2, CAP 3.5 | 0, 1, 2, 3 | — | ACK 4.0 | PASS |
| V10 | f1·e5 | 1 ack, 1 ack + 취소 | 0, 1 | — | ACK 2.0 | PASS |
| V11 | f1·e6 | 1 ack → err(1) | 0, 1 | — | err 2.0 | PASS |
| V12 | f4·e1 | .25 ack ×2 → ok(.25) | 0, .5, 1 | .25, .25 | ok 1.25 | FAIL |
| V13 | f4·e2 | .25 ack 반복, W 1.75 | 0, .5, 1, 1.5 | .25 ×3 | ACK 1.75 | FAIL |
| V14 | f4·e3 | .25 ack 반복, p2, CAP 1.25 | 0, .5, 1 | .25, .25 | ACK 1.25 | FAIL |
| V15 | f4·e4 | .25 ack 반복, 쉼 #1 +.125 취소 | 0, .5 | .25, .25 | ACK .875, 취소 뒤 시도 0 | FAIL |
| V16 | f4·e5 | .25 ack, .25 ack + 취소 | 0, .5 | .25 | ACK .75 | FAIL |
| V17 | f4·e6 | .25 ack → err(.25) | 0, .5 | .25 | err .75 | FAIL |
| V18 | f3·e1 | 0, .25, 1 ack → ok(0) | 0, .5, 1, 2 | .5, .25 | ok 2.0 | FAIL |
| V19 | f3·e2 | (0, .25, 1) 반복, W 3.5 | 0, .5, 1, 2, 2.5, 3 | .5, .25, .5, .25 | ACK 4.0 | FAIL |
| V20 | f3·e3 | (0, .25, 1) 반복, p2, CAP 2.5 | 0, .5, 1, 2, 2.5 | .5, .25, .5 | ACK 2.75 | FAIL |
| V21 | f3·e4 | (0, .25, 1) 반복, 쉼 #2 +.125 취소 | 0, .5, 1, 2 | .5, .25, .5 | ACK 2.125, 취소 뒤 시도 0 | FAIL |
| V22 | f3·e5 | 0, .25, 1 + 취소 | 0, .5, 1 | .5, .25 | ACK 2.0 | FAIL |
| V23 | f3·e6 | 0, .25 ack → err(1) | 0, .5, 1 | .5, .25 | err 2.0 | FAIL |
| V24 | f2·e2·p1 | 0 ack 반복, 셋째 실패 뒤 등록 1, W 2.0 | 0 … 3(7) | .5 ×6 | ACK 3.0 | FAIL |
| V25 | 경계 | .5, .4375, .5625 ack → ok(0) | 0, .5, 1, 1.5625 | .0625 | ok 1.5625 | FAIL |
| V26 | m0 | MIN 0, .25 ack 반복, W 1.0 | 0, .25, .5, .75 | — | ACK 1.0 | PASS |
| V27 | C close | V18 각본, `close()` | V18 | V18 | 정상 반환, `join_writer` 1 | FAIL |
| V28a~d | w0 × f1·f2·f3·f4 | 첫 시도 ack, W 0 | 0 | — | ACK 1.0 / 0 / 0 / .25 | PASS |
| V29 | f2·e3 넘침 | 0 ack 반복, p2, CAP 1.25 | 0, .5, 1, 1.5 | .5 ×3 | ACK 1.5 | FAIL |

- "반복" 각본은 기대 시도 수 + 2개이고, 그 뒤 `ScriptEnd`다.
- BASE(R3 r4)는 가상 시계를 밀지 않는다. 그래서 반복 각본의 BASE는 `ScriptEnd`로 끝난다(FAIL).
- 쉼 번호(#)는 0부터 센다.

### 23.7 R 행(실시간, 효과)

| 행 | 쌍 | 입력 | 단언 | BASE |
|---|---|---|---|---|
| R01 | f2·e2 | 즉시 ack, W 2.0 | 시도 thread의 `thread_time` 증분 ≤ 0.2 s | FAIL |
| | | | 시도 수 ∈ [2, 6] | |
| | | | 이웃 시작 간격 ≥ 0.48 | |
| | | | 경과 ≥ 2.0 | |
| | | | ACK, ack 참 | |
| R02 | f4·e2 | 0.2 s 막힘 ack, W 1.5 | 쉼 ≥ 1회 | FAIL |
| | | | 모든 τ_k ≤ MIN − (가짜 끝_k − 가짜 시작_k) + 1e-6 | |
| | | | 이웃 시작 간격 ≥ 0.48 | |
| | | | 경과 ≥ 1.5 | |
| | | | ACK | |
| R03 | f1·e1 | 1.0 s 막힘 ack ×2 → ok | 시도 3, 쉼 호출 0 | PASS |
| | | | ok, ack 거짓, ENDED | |
| | | | 경과 ≥ 2.0 | |
| R04 | f2·e4 | 즉시 ack, M 3.0, Timer가 첫 시도 +0.3 s 취소 | 시도 1, 취소 뒤 시도 0 | FAIL |
| | | | args `("WRITER_ACK_PENDING",)`, `ack_pending` 참 | |
| | | | note `[x, None]`, t_call + CAP ≤ x ≤ 가짜 시작_1 + CAP | |
| | | | 취소 → 끝 ≤ 1.0 s | |
| R05 | f1·e5 | 1.0 s 막힘 ack, Timer +0.3 s 취소 | 시도 1, 쉼 호출 0, R04와 같은 결과 셋 | PASS |

- 기록만(user property·측정 줄): 경과, 간격, τ, 지연

### 23.8 L 행(녹음 저장 경로·손실, 실제 저장)

| 행 | 입력 | 단언 | BASE |
|---|---|---|---|
| L1 | 두 트랙 × 50 block, 정지 때 즉시 실패 3회 → 실제 stop | 시도 4, 쉼 3회(각 0 < τ ≤ 0.5), 이웃 시작 간격 ≥ 0.48 | FAIL(쉼 0). 저장 단언은 PASS |
| | | 결과 `FINALIZED`, `frame_count` = 받아들인 frame 합, ack 거짓 | |
| | | 트랙마다 저장된 PCM(첫 sequence 순 chunk 이음) = 받아들인 block payload를 sequence 순으로 이은 것 | |
| | | mic chunk에는 mic payload만, system에는 system만 | |
| L2 | 같은 녹음, M 3.0, W 5.0, 정지의 모든 시도 즉시 실패 | 정지 thread가 첫 쉼 안에 있는 동안 다른 thread의 `capture_progress()`, `recording.health_snapshot()`, `observations()`가 모두 돌아온다(그 사이 SpyEvent 나옴 0: 쉼이 desktop `_lock`·recording `_gate`를 쥐지 않음) | FAIL(쉼이 없어 5 s 안에 쉼 진입 없음) |
| | | `cancel_stop_retry()` → args `("WRITER_ACK_PENDING",)`, 시도 1, `ack_pending` 참, `stop_retry_left_s` None | |
| | | 대역을 걷고 `recorder.stop()`을 다시 부르면 `FINALIZED` | |
| | | 저장 PCM이 L1과 같은 단언을 만족한다(포기해도 원본 보존, 회복 경로 그대로) | |

### 23.9 M01(Hypothesis, 가상 시간)

| 항목 | 값 |
|---|---|
| 각본 | 1~12시도 |
| d | {0, .0625, .125, .25, .4375, .5, .5625, .75, 1} |
| 결과 | ack(가중 6), ack + 취소, ok, err |
| 진행 | 시도마다 +0/+1 |
| W | {0, .75, 1.5, 2.25, 65} |
| CAP | {1.25, 2.5, 120} |
| MIN | {0, .5} |
| 쉼 중 취소 | 없음 또는 (j ∈ 0~3, +.0625·.125) |
| C | stop·close |

- **비교:** 시도 시작, 쉼 인자, 끝(결과 종류·code·시각), note 기록, `ack_pending`, `join_writer` 수를 모델과 `==`로 비교한다.
- **설정:** `max_examples = 400`, `derandomize = True`, `deadline = None`, `database = None`
- **기록:** 관측 칸 (F, E, W, P, M, C)의 수를 측정 줄로 남긴다. 칸 전수는 필수 아니다.
- **bound 밖은 미검증이다:** 13시도 이상, 다른 d. 긴 이력은 V02·V03이 진다.

### 23.10 대응표

**(F × E) 23쌍**

| | e1 | e2 | e3 | e4 | e5 | e6 |
|---|---|---|---|---|---|---|
| f1 | V07, R03 | V08 | V09 | 불가(X1) | V10, R05 | V11 |
| f2 | V01 | V02, V24, R01 | V03, V29 | V04, R04 | V05 | V06 |
| f3 | V18, V27 | V19 | V20 | V21 | V22 | V23 |
| f4 | V12 | V13, R02 | V14 | V15 | V16 | V17 |

**(W × F) 12쌍**

| | f1 | f2 | f3 | f4 |
|---|---|---|---|---|
| w65 | V07, V09~V11 | V01~V06 | V18, V20~V23 | V12, V14~V17 |
| ws | V08 | V24, R01 | V19 | V13, R02 |
| w0 | V28a | V28b | V28c | V28d |

**그 밖의 값**

| 축 값 | 행 |
|---|---|
| p1 | V24 |
| p2 | V03, V09, V14, V20, V29 |
| m0 | V26 |
| m 3.0 | R04, L2 |
| C close | V27 |
| d 경계 | V25 |
| 창 `>=` | V02, V24 |
| 상한 `>=` | V03, V14 |
| 넘침 | V29 |
| 저장 | L1, L2 |

### 23.11 oracle과 벽시계 정책

- **V·M:** 벽시계가 없다. 가상 시각의 손 literal(V)과 독립 모델(M)을 `==`로 비교한다.
- **R·L의 벽시계 단언은 하한과 사건 순서만이다:**
  - 경과 ≥ 창
  - 간격 ≥ MIN − 0.02
  - τ ≤ MIN − 가짜 경과(같은 단조 시계의 순서)
- **상한은 둘뿐이다:**
  - `thread_time` ≤ 0.2 s(CPU라 다른 프로세스 부하와 무관)
  - R04 취소 → 끝 ≤ 1.0 s(B는 수 ms, `time.sleep` 변이는 2.7 s 이상)
- **시도 수 상한:** 간격 하한에서 나온다(부하는 시도 수를 줄이기만 한다).

### 23.12 변이(CAND 위, 정확히 한 번 편집, 지정 행만, LF)

| ID | 변이 | 지정 행 |
|---|---|---|
| MS-1 | 쉼 제거(= R3 r4) | V01, R01 |
| MS-2 | 쉼을 포기 검사 앞으로 | V28b, V02 |
| MS-3 | `self._stop_cancel.wait(remaining)` → `time.sleep(remaining)`(깨움 없음) | V04, R04 |
| MS-4 | 늘 MIN(안 A) | V07, R03 |
| MS-5 | 간격을 `started`부터 | V18, R01 |
| MS-6 | 쉼 중 취소에 한 번 더 시도 | V04, R04 |
| MS-7 | 짧으면 MIN 통째로 | V12, R02 |
| MS-8 | 쉼 중 취소에 `break` | V04, R04 |
| MS-9 | `remaining > 0` → `>= 0` | V25 |

- **KILLED:** 지정 행 가운데 하나 이상이 단언에서 실패해야 KILLED다.
- **M01·L:** 기록만 한다.

### 23.13 실행 계획(L35, 한 번에 하나, 반복마다 시작 직전 RAM·commit ≥ 6 GB)

- **실행 tree:** `git archive 42e23f41`(core.autocrlf=false) + R3 r4 후보 8파일(`candidate-600d831c-merge`, sha 단언) + 이 단위 3파일
- **BASE:** 같은 tree에서 `desktop.py`만 R3 r4 `d1a4ffa0`
- **새 모듈:**
  - BASE 1회 LF: 기대 열과 대조
  - CAND LF 1회 · CRLF 1회
  - CAND 반복 3회 LF: 시간 민감 판정
- **변이 9:** 지정 행만, 한 묶음
- **R3 desktop 회귀:**
  - `test_seal_backpressure.py`의 R3F-3·3b·3c·3d·3e: 측정 줄의 시도 수·`cancel_to_end_s`·결과를 R3 r4 기록과 비교
  - `tests/ui/test_capture_start_ui.py` 모듈
  - R3 변이 가운데 desktop 대상
- **정적 검사:** ruff check·format, mypy `src/recoryn`
- **HEAVY:** desktop을 쓰는 27모듈 전체는 이 단위에서 돌지 않는다. root 승인이나 공개 생성기 몫이다.

### 23.14 결과(작성자 pB, 이 PC)

- **봉인:** §23.1~23.13은 `build/def-desktop-retry-spin/impl/case-space.md` `6b414608`이다(봉인본에서는 §22.1~22.13이고, 공개 때 절 번호만 23으로 바꿨다). 2026-12-24T14:07:09Z, 시험·제품 편집 전에 봉인했다.
- **봉인 뒤 추록**(`impl/r2/case-space-addenda.md`):
  - AD-1·AD-8: M01 관측 칸 셈 방식, 판정 무관
  - AD-2·AD-3·AD-9: 운영과 기준
  - AD-4: X4(w0 ∧ f3)를 제외해 **\|F\| = 592**, (W × F) 11쌍. V28c는 V28b와 같은 중복 행
  - AD-5: 간격 하한을 `MIN − 0.02 − 2 × time.get_clock_info("monotonic").resolution`으로
  - AD-6: R02의 τ를 진입 때 끝난 시도로 짝지음
  - AD-7: r1 메모리 범위 정정

**r1**(`git archive 42e23f41` + R3 r4 공개 파일 8 + 이 단위 3파일, 시험 `cab4444c`)

| 실행 | 결과 |
|---|---|
| BASE(R3 `desktop.py`) 새 모듈 | 28 failed · 12 passed. 40 node 모두 §23.6~23.8의 BASE 열과 같다 |
| | L1은 저장 단언을 모두 통과한 뒤 "쉼 3회"에서 실패한다(0회) |
| CAND LF 1, CRLF 1, LF ×3 | 다섯 번 모두 40 passed(11.9~12.4 s) |
| 측정(다섯 번) | R01: 시도 5, `thread_time` 0.0 s, 경과 2.026~2.047 s |
| | R02: τ 0.2845~0.2999 s(가짜 시도 0.200~0.215 s) |
| | R04: 취소 → 끝 0.0001 s |
| | L1: 두 트랙 50/50 block 저장 일치 |
| | 이웃 시작 간격 최소 0.4994 s |
| M01 | 400예가 모델과 같다 |
| 변이 MS-1~MS-9 | **9/9 KILLED**(지정 행이 모두 단언에서 실패). M01도 돌린 8개(MS-3 제외)에서 모두 실패 |
| R3 회귀 `test_seal_backpressure.py -k r3f_3` | CAND·BASE 5 passed |
| | 시도 수 4·3·4·1·2와 오류가 BASE, R3 기록과 같다 |
| | 3d `cancel_to_end_s` 3.002 s(BASE 3.004) |
| UI `tests/ui/test_capture_start_ui.py` | CAND·BASE 493 passed |
| R3 변이 MF4~MF9(CAND 위에 적용) | 6/6 KILLED |
| 정적 | ruff check·format(283파일), mypy `src/recoryn scripts packaging`(103파일) 통과 |
| L35(AD-7) | 26반복(24실행) 시작 직전 RAM 10.30~13.11 GB · commit 6.07~9.03 GB. 거부와 재실행은 AD-3. HEAVY 0 |

**r2**(`git archive dd16430c`(R3 공개 `4eea3ec` + CI-TIMING-06-FIX) + 이 단위 3파일, 시험 `c9095f56`, 제품 `03f946a8` 그대로)

| 실행 | 결과 |
|---|---|
| CAND LF, CRLF | 둘 다 40 passed(12.25·12.26 s) |
| | 하한 `GAP_FLOOR` 0.48(3.13.1 QPC) |
| | 측정 간격 최소: R01 0.5001·0.5061, R02 0.507, L1 0.5056 |
| | R02 짝 `[1, 2, 3]`, τ 0.2854~0.2997 |
| BASE 새 모듈 | 28 failed · 12 passed. BASE 열과 40/40 같다 |
| 바뀐 행의 변이(MS-1 R01, MS-4 R03, MS-5 R01, MS-7 R02) | 4/4 KILLED |
| | MS-7은 R02의 진입 짝에서 τ 0.5 > 0.5 − 0.205로 실패 |
| 시계 probe(`tools/probe_clock.py`, pytest 없이 실제 `DesktopRecorder.stop()` 재시도) | **CPython 3.11.15**: `GetTickCount64()` 0.015625 s, 바닥 0.44875 |
| | 즉시 실패 간격 48개 최소 **0.500**(값은 500·515·516 ms뿐, 바닥 아래 0, 0.48 아래 0) |
| | 0.2 s 시도의 쉼 12개 진입 짝 위반 0 |
| | **3.13.1**: QPC 1e-7, 바닥 0.48, 최소 0.5005, 위반 0 |
| L35 | r2 7실행 시작 직전 RAM 17.34~17.66 GB · commit 7.18~7.37 GB. HEAVY 0 |

### 23.15 남는 것

- desktop을 쓰는 27모듈 전체(HEAVY)는 돌지 않았다. root 승인이나 공개 생성기 몫이다.
- **3.11에서 새 모듈 전체는 돌지 않았다:** 이 PC에 3.11용 hypothesis wheel이 없고 네트워크는 금지다. 3.11 근거는 판독(30 tick = 0.46875 ≥ 바닥 0.44875)과 위 probe다. 원격 CI 3.11 첫 실행이 최종 증거다.
- 실장비·배터리는 확인하지 않았다.
- 바쁜 루프의 SQL·`_gate` 경합은 측정하지 않았다. 이 단위 뒤에는 즉시 실패 경로에서도 시도가 초당 2회 이하다.
- R1 경계(§21.5)는 그대로다. 절 번호는 DEF-G15-R1(`39a50dee`)이 §22로 먼저 공개되어 23이다(판정 r3 O-3, 판정 r4). 시험 파일 `tests/integration/test_desktop_stop_retry.py`의 docstring·주석이 가리키는 §22와 §22.x(22.2·22.6·22.8·22.9·22.11)는 이 절 §23과 §23.x다. 이 절의 r1·r2 실행은 R1이 없는 tree(`42e23f41` + R3 r4, `dd16430c`)에서 했다. 공개 부모 `0014f646` tree(R1의 건강 thread, TEST-QT-LIFETIME-02의 conftest 포함)에서는 root가 공개 전에 이 절의 시험 모듈과 `test_desktop_independent.py`를 가볍게 돌렸다(Python 3.13.1, 69 passed, `build/def-desktop-retry-spin/root-exact-run/run.log` `a26cfd03`). Python 3.11과 전체 suite의 첫 실행은 이 commit의 CI다.
