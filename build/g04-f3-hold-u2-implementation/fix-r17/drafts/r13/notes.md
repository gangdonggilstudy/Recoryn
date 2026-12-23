# U2P-R-13 초안 근거 — I10 Δ에서 시험이 만든 hold 연장 빼기

작성: rcy-claude-pa(w5:pA)가 띄운 하위 에이전트 B, 2026-12-23. **초안이다.**

- patch: `r13-tests.patch`. `tests/integration/test_management_commit_isolation.py`만 바꾼다(base LF `a41ae2b7…`). 제품 코드는 바꾸지 않는다.
- 출발점은 r11 notes §1과 같은 고정 출발점이다.

## 1. 문제(pB recheck-r8 §3)

R16은 주입 M1 hold를 "요청 1.0 s 이상, 그리고 시험이 in-hold PCM 관측을 마칠 때까지"로 바꿨다.

- Δ = `leading_M[0][2] − entry["enqueue"]`이다. 즉 등록이 M1 뒤에서 기다린 시간이다.
- 관측이 늦어 hold가 늘면, 그만큼 Δ에 들어간다.
- 그래서 시험 자신의 지연이 `PERFORMANCE_DELTA_EXCEEDS_1_5`(제품 성능 실패)로 보고된다.

## 2. 고른 방안: 연장분을 따로 재고, 등록 enqueue 뒤에 겹친 부분만 Δ에서 뺀다

- cut에서 `time.sleep(requested_hold)` 직후의 시각을 `injection["requested_end"]`로 기록한다.
- 그 뒤 `sampled.wait(60)`이 끝난 `inject_end`까지가 **시험이 만든 연장 구간** `[requested_end, inject_end]`이다. 이 구간에 M1은 시험의 cut 안에서 시험 신호만 기다린다. M1의 제품 코드는 실행되지 않는다.
- 표본마다 다음을 계산한다.
  - `extension = max(0, inject_end − max(requested_end, enqueue))`
  - 조건: 그 표본의 leading M이 주입된 M1일 때만(`leading_M[0] is active[injection["ordinal"]]`). 다른 M 뒤에서 기다린 경우는 빼지 않는다.
  - `delta = delta_raw − extension`. 단언 `0 ≤ extension ≤ delta_raw`.
- **1.5 s 판정식은 그대로다**: `independent_delta_ok = all(delta ≤ 1.5)`. 시간 상한은 올리지 않았다.
- **사건 분할(r)은 raw Δ로 유지한다**: `residual = E − delta_raw − gamma − s_own`.
  - 연장분이 r로 옮겨 가 `E_max`/FIFO 판정에 들어가는 일이 없다.
  - `E_max = 1.5 + gamma_bound + s_own + r`은 상수 1.5를 쓰므로 측정 Δ와 무관하다.
- 증거 필드를 더했다: `delta_raw`, `test_hold_extension`(표본별), `injection["test_extension_seconds"]`.

### 판정이 약해지지 않는다는 근거

- **연장이 0일 때**(관측이 요청 hold 안에 끝날 때), delta는 delta_raw와 같다. 판정은 R15/R16과 비트 단위로 같다. 확인: d00 실행에서 extension 0.0, delta = delta_raw.
- **빼는 양.** M1이 시험 신호를 기다린 시간 가운데 그 등록이 이미 줄에 선 뒤의 부분만 뺀다.
  - 그래서 delta는 "M1 hold가 정확히 요청값에서 끝났다면 잰 값"과 같다.
  - 요청 hold의 sleep 초과분은 `requested_end` 앞에 있으므로 빼지 않는다(보수적).
- **제품 시간은 남는다.** M1 cut 뒤의 native COMMIT, 요청 반환, handoff, 다른 M 뒤의 대기는 연장 구간 밖이다. 그래서 그대로 Δ나 r에 남는다.
  - 확인: 제품 사본에 M lane COMMIT 뒤 1.5 s 지연을 넣으면 관측 지연 0과 2.0 모두에서 FAIL했다(아래 표).
- **PCM 지연.** 관측이 늦는 원인이 제품 PCM 경로라도 이제 Δ에 들어가지 않는다.
  - 다만 Δ의 정의는 "등록이 M 뒤에서 기다린 시간"이다. PCM 지연은 원래 Δ의 대상이 아니다.
  - R16의 구조 단언은 그대로다: 관측 시점에 M1이 hold 중이고, 두 등록이 grant 전이며, seq 200이 기록됨. 따라서 "등록이 대기하는 동안 PCM이 수락·기록된다"는 성질은 시간 없이 계속 단언된다.
  - PCM 지연의 상한은 R16과 같이 `until` 15 s뿐이다. R16에서는 약 1.1 s를 넘으면 Δ 실패로 나타났다. 이 차이는 의도한 변화이고, root 확인 대상으로 적는다.

### 택하지 않은 방안

- **PCM 관측을 등록 enqueue 전에 끝내기:** 관측 시점에 "두 등록이 M1 뒤에 줄 서 있음"을 단언할 수 없게 된다. 시험하는 성질 자체가 약해진다.
- **횟수만 단언:** 1.5 s 성능 계약을 버리게 된다.

## 3. 확인 실행

방법:
- 노드는 `test_management_isolation[G04-HU2-I10]`이다. pB 진단 plugin `probes/i10_delay.py`를 바이트 그대로 썼다(`r13/injections/i10_delay.py`, sha256 `022a580b…`). `-p i10_delay`, `I10_SAMPLE_DELAY_S`로 지연을 준다.
- 제품 지연 사본은 `r13/injections/slow-commit.json`으로 만들었다. `_library_db.py`의 `_SQLAccess.commit`에서 native COMMIT 직후 `R17_POST_COMMIT_<lane>`초만큼 sleep한다. 진단용 사본이고, 정확히 1회 치환한다.

전체 표는 `r13/i10-table.json`에 있다(`tools/i10_table.py`).

| 실행 | 시험 | 관측 지연 | 제품 지연 | 결과 | hold | 연장 | Δ raw(w0,w1) | Δ 판정값 |
|---|---|---:|---|---|---:|---:|---|---|
| `b-r16test-d20-lf` | R16 | 2.0 | — | **FAIL** `PERFORMANCE_DELTA_EXCEEDS_1_5` | 2.400 | — | 2.025, 2.016 | (=raw) |
| `d-draft-d00-lf` | 초안 | 0 | — | PASS | 1.000 | 0.000 | 0.597, 0.578 | 0.597, 0.578 |
| `d-draft-d06-lf` | 초안 | 0.6 | — | PASS | 1.000 | 0.000 | 0.637, 0.629 | 0.637, 0.629 |
| `d-draft-d20-lf` | 초안 | 2.0 | — | PASS | 2.392 | 1.392 | 2.012, 2.010 | 0.620, 0.618 |
| `d-draft-d30-lf` | 초안 | 3.0 | — | PASS | 3.387 | 2.387 | 3.021, 3.011 | 0.635, 0.624 |
| `d-draft-d00-crlf` | 초안 | 0 | — | PASS | 1.000 | 0.000 | 0.472, 0.457 | 0.472, 0.457 |
| `d-draft-d06-crlf` | 초안 | 0.6 | — | PASS | 1.141 | 0.141 | 0.626, 0.623 | 0.486, 0.482 |
| `d-draft-d20-crlf` | 초안 | 2.0 | — | PASS | 2.541 | 1.541 | 2.031, 2.021 | 0.491, 0.480 |
| `p-mslow15-d00-lf` | 초안 | 0 | M COMMIT 뒤 +1.5 s | **FAIL** `PERFORMANCE_DELTA_EXCEEDS_1_5` | 1.000 | 0.000 | 2.016, 2.002 | 2.016, 2.002 |
| `p-mslow15-d20-lf` | 초안 | 2.0 | M COMMIT 뒤 +1.5 s | **FAIL** `PERFORMANCE_DELTA_EXCEEDS_1_5` | 2.561 | 1.561 | 3.535, 3.516 | 1.973, 1.955 |
| `p-wslow15-d00-lf` | 초안 | 0 | W(등록) COMMIT 뒤 +1.5 s | **FAIL** `PERFORMANCE_FIFO_INSUFFICIENT`(F_required 7) | 1.001 | 0.000 | 0.560, 0.540 | 0.560, 0.540 |
| `reg-i09-i11-lf` / `-crlf` | 초안 | (plugin 없음) | — | I09·I10·I11 3/3 PASS | | | | |
| `static-draft-lf` | 초안 | | | ruff check·format 통과 | | | | |

- r(사건 분할 잔여)은 관측 지연과 무관하게 0.29–0.54로 일정했다. 연장분이 r로 옮겨 가지 않았다는 확인이다.
- 관측 지연 0.6에서 LF hold가 1.000인 것은 관측이 요청 hold 안에 끝났기 때문이다(실행 환경의 시점 차이).

## 4. 남은 위험

- **원 등록 기한.** 관측이 약 4.5 s 넘게 늦으면, 시험이 붙잡은 M1 때문에 등록의 원래 기한(5 s)이 지난다. 그러면 제품이 정당하게 등록을 거부하고 다른 단언에서 실패한다(추정. 3.0 s까지만 확인했다). 이것은 Δ가 아니라 제품 기한 계약의 결과다.
- **FIFO 여유.** CRLF 실행에서 `F_required = 5`(한계와 같음)가 나왔다. r이 0.5 s를 넘었기 때문이다(seal fsync 등). 관측 지연과 무관한 R16 이전부터의 시간 의존이고, R-13 범위 밖이다. 부하가 큰 CI에서 FIFO 판정이 흔들릴 수 있다.
- **PCM 지연 상한.** PCM 경로 지연은 이제 `until` 15 s로만 묶인다(§2). root가 별도 상한을 원하면 Δ가 아닌 독립 단언으로 다뤄야 한다.
- 지연 주입은 표본 1회씩이다. 반복 실행이나 부하 실행은 하지 않았다.
