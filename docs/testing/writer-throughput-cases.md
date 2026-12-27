# 녹음 writer 묶음 쓰기와 저장 처리 지연 알림 경우의 수 (DEF-WRITER-THROUGHPUT)

## 근거

- **설계:**
  - `build/def-writer-throughput/proposal-r3.md`(W1·N1·내구성)
  - CI 추록 r4·r5
  - 판정 r1~r9(k_max 트랙당 100 ms)
- **구현 봉인:** `build/def-writer-throughput/impl/case-space.md`와 추록 1~4, 사후 관찰 1
- **실시간 상한:** FU-F4 규칙을 따른다.
  - 지연·상승·해제 시간의 상한은 `RECORYN_WT_STRICT_TIMING=1`(로컬 HEAVY)에서만 단언하고, 값은 늘 junit 속성으로 남긴다.
  - 기본 실행은 같은 성질의 구조 단언(규칙 일치, 논리 하한, 손실 0 보존식)을 한다.

## 제품 규칙

### W1 묶음 쓰기

- **소비자:**
  - `BoundedCaptureQueue.get_many`로 큐 앞부분을 꺼낸다. 상한은 writer(트랙, epoch)마다 `chunks.WRITE_BATCH_MS`(100 ms) × rate/1000 frame이다.
  - packet 조각은 늘 함께 꺼낸다. writer의 첫 packet은 상한을 넘어도 꺼낸다.
  - 상한을 넘기는 packet에서 꺼냄이 멈추고, 그 뒤는 큐에 남는다.
- **writer별 쓰기:**
  - 꺼낸 블록은 큐 순서로 writer마다 쌓는다.
  - chunk 끝(packet 끝)에 닿은 writer는 곧바로 `ChunkWriter.append_batch`로 쓰고 hand-off한다. 그래서 hand-off 순서는 완성 블록의 큐 순서다.
  - 나머지 writer는 처음 나온 순서로 쓴다.
- **`append_batch`:** 블록마다 지금과 같은 검증·레코드를 만든다. 쓰기는 묶음마다 다음 순서다.
  1. fence ①
  2. payload 쓰기 1번 → fsync
  3. fence ②
  4. journal 쓰기 1번 → fsync
  5. fence ③(계수)
- **`append_batch` 실패:**
  - 검증 실패 블록 앞까지는 쓰고, 그 블록의 예외를 올린다.
  - I/O 실패면 writer가 실패하고 staging은 복구용으로 남는다.
- **`append(block)`:** `append_batch((block,))`와 같다. 파일 형식은 바뀌지 않는다(기준 블록마다 쓰기의 golden sha256과 같음).

### N1 알림

`recording._WriterLoad`는 RAM에만 있고, 잎 lock 하나를 쓴다.

**신호:** 다음 중 하나가 켜지면 단계 1이다.

| 신호 | 조건 |
| --- | --- |
| S1 | 끝 시각이 최근 2 s 안인 묶음의 평균 길이 ≥ k_max/2 |
| S2 | 이용률 Û = λ̄(F/k_b + v) ≥ 0.8이 2 s 이어짐. F와 v는 묶음 (블록 수, 시간)의 최소제곱이다 |
| | 표본 < 10 또는 블록 수 분산 0이면 "not_applicable", 계산 예외면 "unknown"이다 |
| S3 | 큐 점유 ≥ 50 %가 0.5 s 이어짐 |
| S4 | 묶음 하나가 1 s 진행됨 |

**해제와 갱신:**
- 신호가 모두 2 s 꺼져 있으면 0이다. 고요는 신호가 꺼진 것을 처음 본 사건부터 잰다.
- 상태는 사건에서만 바뀐다. 읽기는 순수 함수다.
- 저장 실패나 모니터 고장이면 단계는 미상(None)이다. 녹음 경로로는 아무것도 나가지 않는다.

**노출:**
- `health_snapshot()["writer_load"]`
- 문구 `status.writer_load_lines`: 단계 1일 때 "저장 처리 지연 · 계속되면 오디오가 유실될 수 있습니다"(고정 literal)

## 시험

### `tests/unit/test_writer_load.py`(고정 시계, 13 node)

| 행 | 기대 |
| --- | --- |
| WL-01 | 49.9 ms → 0, 50.0 ms → 1. 평균 대 최댓값 짝. 2 s 창 경계 |
| WL-02 | Û 값(F 20 ms → 0.42, F 39 ms → 0.8), 2 s 유지(F 34 ms, 1.78125 s + 2 s), 대조 F 28 ms |
| WL-03 | 단일 블록은 "not_applicable" |
| WL-04 | 회귀 예외는 "unknown"이고 S1은 그대로 |
| WL-05 | S3 0.5 s |
| WL-06 | S4 1 s |
| WL-07 | 해제는 신호가 끝난 사건부터 2 s |
| WL-08 | 읽기는 상태를 바꾸지 않음 |
| WL-09 | 저장 실패·모니터 고장은 None이고 예외가 밖으로 나가지 않음 |
| WL-10 | 문구 |
| WL-11 | r1 식(ρ̂ = 1.03)은 알릴 기록에서 N1은 0 |

### `tests/integration/test_writer_batch.py`(54 node)

| 군 | 행 | 기대 |
| --- | --- | --- |
| A | A-01 | k = 1·2·5·10·25 묶음의 bytes가 기준 golden과 같음 |
| | A-02 | 검증 실패 앞부분 |
| | A-03 | 빈 묶음 |
| Q | Q-01~Q-06 | `get_many` 상한·packet·두 writer·멈춤·timeout·EOF |
| | C-04 | 닫힌 큐 |
| T | T-01 | gate 뒤 묶음 열 [1, 10×25, 6], 탈락 44 |
| | T-02 | 2트랙 묶음 열 손 literal과 트랙별 bytes·offset |
| | T-03 | fsync +2 ms 측정만 |
| | T-04 | F = 30 ms에서 STRICT 탈락 0, 기본은 묶음 > 1과 보존식 |
| B | B-01 | 묶음 안 chunk 경계 |
| | B-02a·b | packet 경계 우선 |
| | B-03 | 한쪽 몰림 |
| | B-04 | k_max는 ms(20 ms 블록 → 5블록) |
| | B-05 | epoch |
| | B-06 | hand-off 순서 |
| F | F-01~F-06 | payload·journal 쓰기·fsync, fence ②, 입장 거절 |
| | | 트랙마다 ("UNAVAILABLE", "STORAGE_FAILED"), 완료 묶음만 확인, 같은 꺼냄의 다른 writer 미시작, 큐 잔량 |
| | | 복구(F-04만 실패 묶음 journal 포함), 게시 뒤 payload 0 |
| C | C-01~C-04 | 밀린 상태의 pause·stop·삭제 요청과 서비스 큐 닫기 |
| D | D-01 | 묶음마다 payload 쓰기 → fsync → journal 쓰기 → fsync, `os.fsync` 2 |
| | D-02 | 장애 지점 17 × 파일별 찢김 9의 디스크 모형에서 fsync된 journal ⊆ 채택, 채택은 쓴 순서의 앞부분, 해시 |
| | D-03 | 묶음 journal 절반에서 프로세스 kill → 복구 = 앞 묶음 + 절반 안 온전한 줄 |
| N | N-01~N-07 | 실시간 F̂ 측정(r5) |
| | | 기본: 규칙 일치·해제 논리 하한(≥ 2 s)·보존식 |
| | | STRICT: N-01·N-06 0, N-02 0·창 평균 ≤ 30 ms·r1 busy ≥ 0.8, N-03 상승 ≤ 2.2 s, N-04 해제 ≤ 4 s, N-07 상승 ≤ 1.2 s |
| AU | AU-01·02 | tests 전체(문자열 자식 스크립트 포함)에서 `ChunkWriter.append`/`_append` 교체와 `append_batch` 없는 하위 클래스 재정의 0 |
| | | 허용: 직접 writer 시험 둘 |
| | AU-03 | 결함 형태 7과 깨끗한 형태 4 |

### 기존 seam 적응(14파일)

- **방식:** 블록마다의 뜻을 가진 seam은 `append_batch`를 감싸 블록마다 옛 hook과 `real(self, (block,))`를 부른다. 그래서 seam 아래 I/O 순서는 지금과 같다.
- **`_append`를 쓰던 두 곳**(fencing, 복구 자식)은 `_write_batch`로 옮긴다.
- **sync 순번에 기대는 두 곳**(`test_seal_mutex` 자식, 지연 측정)은 `WRITE_BATCH_MS = 0`이다.
- **바뀌지 않는 것:** 직접 writer 시험(`writer.append`)과 `test_stg_torn_01`·`test_process_crash`는 바뀌지 않는다.

## 변이(15)

| 변이 | 내용 | 잡는 행 |
| --- | --- | --- |
| MB1 | 묶음 끔 | T-01 |
| MB2 | 회전 넘는 묶음 | B-01 |
| MB3 | fsync 순서 | D-01·D-02 |
| MB4 | payload fsync 빼기 | D-01·D-02 |
| MB5 | 실패 삼킴 | F-01 |
| MB6 | writer 역순 | T-02 |
| MB7 | 알림 예외 전파 | WL-09·N-05 |
| MB8 | fence ② 빼기 | F-05 |
| MB9 | 옛 append | T-01 |
| MB10 | k_max를 블록 수로 | B-04 |
| MB11 | r1 식 | WL-11 |
| MB12 | 평균 대신 최댓값 | WL-01 |
| MB13 | packet 쪼갬 | Q-03 |
| MB14 | 검증 실패 앞부분 버림 | A-02 |
| MW1 | 고요 시계 재설정 빼기 | WL-07 |

## 범위 밖

- **실제 전원 장애 내구성:** 디스크 모형(D-02)과 프로세스 kill(D-03)이 보이는 것은 "journal fsync까지 끝난 블록은 채택"과 "채택은 검증된 앞부분"이다. 전원 장애 때 묶음 하나(트랙당 ≤ 100 ms)의 fsync 전 오디오가 잃어질 수 있다는 설계 상한은 실장비 검증 항목이다.
- **실제 장치 캡처와 실제 디스크 지연 분포:** 실장비 항목이다.

## 추록(구현 r2·r3, 판정 r11·r12)

앞 본문은 구현 r1 그대로다. 아래가 그것을 덧붙이거나 바로잡는다.

### r2: N-03/N-04 갈래(판정 r11, pB 정합)

- N-02와 같은 측정으로 F̂ ≤ 12.25 ms(F_cap)면 calm, 아니면 rule 갈래다(속성 `branch`).
- **기본 실행(모든 host):** 다음을 단언한다.
  - 주입부터 끝까지 모든 표본의 스냅숏 규칙(보이는 S1·S4 ⇒ 단계 1)
  - N-03 상승(30 s 안)
  - 해제가 있으면 논리 하한(마지막으로 보인 신호부터 ≥ 2 s)
- **STRICT:** 상승 ≤ 2.2 s. calm 갈래에서만 해제 ≤ 4 s다. rule 갈래는 해제를 요구하지 않는다(r5).

### r3: 설계 X2 "fence 지연"과 묶음당 fence 진입 수(판정 r12 (1), p8 정합)

- **D-01:** 묶음마다 `write_fence` 진입이 3(fence ①·②·③)이다. 묶음 크기와 무관하다. 시험의 `IOHooks`가 `chunks.write_fence`를 감싸 센다.
- **B-07(설계 이름 B-04, 구현 B-04는 k_max ms 행):** 2트랙 실시간 4 s, fence 진입마다 3 ms(root 보유 중, 묶음당 +9 ms)를 주입한다.
  - **기본:** 모든 묶음의 fence 진입 = 3, 묶음 > 1 관측, 저장 frame = 수락 frame
  - **STRICT:** 탈락 0. 블록마다 fence였다면 200 × 9 ms = 1.8 s/s라 손실이 난다.
- **변이 MB15:** 묶음의 둘째 블록부터 블록마다 fence에 한 번 더 들어간다(I/O 순서·bytes 같음). D-01·B-07이 죽인다. 변이는 16이다.
- `test_writer_batch`는 55 node다.

### 설계 §7.2 #11·#12 대체(판정 r12 (2), 수용 기록)

- 직접 writer 시험에 묶음 명령을 더하는 대신 새 모듈 행이 같은 성질을 맡는다.
  - A-01: k = 1·2·5·10·25 bytes가 기준 golden과 같음
  - A-02: 검증 실패 앞부분
  - D-01·D-02: 순서와 장애 지점
- `tests/unit/test_append_durability.py`와 `tests/property/test_append_durability_model.py`는 바뀌지 않는다. 묶음 1(`append`)을 그대로 본다.

### 설계 정정(p8 E-1~E-3)

- **E-1:** 설계가 순번 seam으로 든 `test_stg_torn_01_recovery`·`test_process_crash`는 자식이 `writer.append`를 직접 부른다(묶음 1). 그래서 바뀌지 않는다. 적응 파일은 14(설계의 영향 seam 12 = 클래스 속성 교체 10 + 하위 클래스 2, 그리고 설계 뒤에 생긴 `test_health_checkpoint_thread`·`test_operation_busy_ui`)다. 설계가 따로 든 sync·write_all·`os.fsync` 순번 6파일 가운데 이 둘이 바뀌지 않는다.
- **E-2:** T-03의 주입은 **fsync마다 2 ms, 묶음당 4 ms**다. 설계와 경우의 수의 "fsync +4 ms"는 묶음당 값이다.
- **E-3:** "해시 검사 없이 꼬리 채택" 변이를 D-02가 죽인다는 설계 문장은 성립하지 않는다.
  - D-02 모형은 payload fsync가 journal 쓰기보다 앞서는 순서를 지킨 상태만 만든다.
  - 그 검사는 W1이 바꾸지 않은 `scan_prefix`의 `payload_sha256` 비교다. 기존 `tests/unit/test_storage.py`의 손상 행이 잡는다.

### 프로세스 장애 노출(p8 관찰 O-3)

- 프로세스 장애 때 채택되지 않을 수 있는 오디오는 큐 ≤ 1,280 ms와 꺼낸 묶음 ≤ 100 ms/트랙이다.
- W1이 더 붙잡는 양은 지금이라면 큐가 차서 탈락했을 블록이라, 전체 손실을 늘리지 않는다.
- D-03은 "journal까지 OS 쓰기가 끝난 블록은 채택"을 보인다.

### r6: HEAVY 사후 관찰 두 건(판정 r14)

- **F-05·F-06 oracle:** 게시 뒤 `audio.pcm`·`blocks.jsonl`의 `write` 사건이 모두 0이다. 앞 판은 payload만 봤다.
  - 게시 뒤 journal 쓰기를 막는 것은 fence ② **진입**이다. `write_fence(…, generation=…)`가 진입할 때 세대를 비교하고 의도를 판정한다.
  - 그래서 이 oracle은 MB8(fence ② 안쪽 검사 빼기)을 가르지 못한다.
- **새 행 F-07(56 node):** 묶음 도중 다른 스레드가 `ChunkWriter.abort()`를 요청한다. abort는 lock을 기다리기 전에 `_closing`을 세운다.
  - 기대: 진행 중인 묶음은 journal을 쓰지 않고 실패한다. 요청 뒤 `write` 0, 확인 묶음 1, `storage_failed`
  - fence ② 안쪽 검사의 `_closing` 갈래가 이것을 막는다. 세대가 그대로라 진입은 통과한다.
  - MB8에서는 journal을 쓴 뒤 fence ③에서야 실패한다.
  - **사상 정정:** MB8 → F-05에서 **MB8 → F-07**로 바꾼다.
  - 지금 제품에서 묶음과 동시에 다른 스레드가 abort를 부르는 경로는 없다. F-07은 `ChunkWriter`의 동시 abort 계약을 본다.
  - 이 계약은 기준에 이미 있다(`chunks.py` `abort()`의 '기다리기 전 `_closing`'과 블록마다 append의 journal 직전 안쪽 검사). W1이 그 검사를 묶음마다 한 번으로 옮겼으므로, F-07은 그 옮김이 기준 계약을 지키는지 본다. 지금 이 행이 실패해도 제품 경로로 드러나는 결함은 아니다.
- **`test_unfinished_recovery` G04-F1-enospc 적응:** 이 행은 `write_all` 호출 순번에 기댄다(호출 5 = 셋째 블록 payload). 이것은 `RecordingService` 경로의 순번 seam이고, 위 AU(`append` 교체)는 보지 않는 종류다.
  - 블록 0·1은 그 블록의 journal 쓰기(호출 2·4)가 끝난 뒤 다음 블록을 넣는다. 그러면 꺼냄은 블록마다 하나다.
  - 호출 5는 블록마다 append에서도 묶음 쓰기에서도 셋째 블록 payload다.
  - oracle(`RecordingError`, INTERRUPTED, 복구 2블록)은 그대로다.
  - 적응 파일은 여전히 14다(`test_unfinished_recovery`는 이미 그 안에 있다).
