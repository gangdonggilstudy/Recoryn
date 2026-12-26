# DEF-HISTORY-CLOCK-STEP-FU1 검토 기록

- 단위: DEF-HISTORY-CLOCK-STEP(`15ccbc20`)의 분해능 행 HCS-06이 실제 Python 3.11에서 실패한 것(판정 decision-ci-flake-r16)을 고친 시험 단위다. 제품 bytes 0. 작성 rcy-claude-p9, 공개 root rcy-claude04.
- 결함: HCS-06c는 분해능 정보만 1 ms로 바꾸고 실제 시계를 썼다. 실제 3.11에서는 time.time과 monotonic이 각각 약 15.6 ms 단위로, 서로 다른 위상에서 움직여 새 영수증부터 2 ms 허용폭을 넘었다(사슬 15ccbc20 이후 3.11 CI 실패).
- 고침: HCS-06a·06b·06c는 결정적 시계 쌍을 `Library(history_clock=…)`로 주입해 분해능 축을 runner와 무관하게 확인하고, 실제 시계 확인은 두 분해능이 1 ms 이하인 runner에서만 도는 HCS-06g로 옮겼다.
- 실행: 위상이 다른 15.625 ms 양자화 모형에서 기준은 HCS-06c 실패·후보는 통과, 실제 3.13에서 후보 18 passed, 변이 셋 KILLED(검토자).
- 부모: `f2c5057e`(사슬 머리). 처음 공개한 `0b407c24`(부모 G-P09a a-2a `8b794f4e`)는 a-2a 공개 문구를 고치느라 버렸고, 같은 시험·사례 문서 bytes를 이 부모 위에 다시 올렸다.
- 미검증: 실제 Python 3.11 실행은 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r16.json` `0af5fb824e8d2fac`
  - `build/ci-evidence/f2c5057e-311.log` `8b470d9c73f8ac35`
  - `build/def-history-clock-step-fu1/report.md` `18550a0c3c59727c`
  - `build/def-history-clock-step-fu1/case-space-seal.txt` `da1c882e82f44062`
  - `build/def-history-clock-step-fu1/sha256.txt` `60599dd7a80bb450`
  - `build/def-history-clock-step-fu1/decisions-r1.json` `25cd176ecbddc448`
  - 공개 `tests/integration/test_history_clock_step.py` `e8eb16826eb41c9b`
  - 공개 `docs/testing/history-clock-step-cases.md` `02b151083f76fc6d`

## 경우의 수(작성자, 봉인) 원문

# DEF-HISTORY-CLOCK-STEP-FU1 경우의 수(코드 변경 전 봉인) — rcy-claude-p9

- **배정:** root r400, 판정 `build/orchestrator-resource/decision-ci-flake-r16.json`
- **CI 증거:** `build/ci-evidence/f2c5057e-311.log` `8b470d9c73f8ac35`
- **기준:** 사슬 맨 위 `f2c5057e`
  - 시험 blob `f5716d35`
  - 사례 문서 blob `d3ce49a9`
  - `deletion_history.py` blob `21b8f175`
- **범위:** 시험만 바꾼다. 제품 bytes는 0이다. 바꾸는 파일은 `tests/integration/test_history_clock_step.py`와 사례 문서 `docs/testing/history-clock-step-cases.md`(끝에 §8 덧붙임) 둘이다.

## 1. 사실(판독)

- **허용폭:** 영수증 시계 일치는 `HistoryClockSample.within`이 판정한다.
  - 조건은 `|Δmono − Δwall| ≤ span(두 표본) + precision(두 표본)`이다.
  - `HistoryClockSample.now()`는 precision = max(1 ms, ⌈`_clock_info("time"/"monotonic").resolution` × 1e9⌉)로 정한다.
- **HCS-06의 결함(기준 `:262-279`):**
  - `_clock_info`만 모형 분해능으로 바꾸고 `_utc_ns`·`_monotonic_ns`는 실제 시계를 쓴다.
  - HCS-06c(1e-7 → 1 ms 바닥, 허용폭 약 2 ms)를 실제 3.11에서 돌리면 문제가 된다. 3.11은 `time.time`·`monotonic`이 둘 다 약 15.6 ms로 양자화되고 두 시계의 틱 시각이 다르다.
  - 그래서 계단 없이도 한 표본 쌍의 |Δmono − Δwall|이 한 틱(15.625 ms)에 이를 수 있다.
  - 준비 단계 `verify_deletion_history(fresh=True)`의 발행 검사(`publish`의 `in_window`)가 이 때문에 UNAVAILABLE이 된다. CI 1 failed 지점이 `:98` 준비 단언이다.
- **추록 r2 §7.1의 가정:** "두 시계가 함께 움직이고 지터 ≤ 0.875 ms"였다. 이는 time.time의 거친 분해능과 틱 위상 차이를 모형화하지 않았다(판정 r16).
- **주입 경로:** 이력 시계는 `Library(root, history_clock=…)` 하나로 바꿀 수 있다(`library.py:273·292`).
  - 다른 시험이 이렇게 쓴다: `test_deletion_history_authority`, `test_finalize_receipt`, `test_commit_publish_races`, `test_deletion_history_races`.
  - 관리 갱신 지점(`_refresh_finalization_history`, `state.clock()`)과 발행 검사도 같은 시계를 쓴다.

## 2. 바꾸는 행(뜻 유지)

### 2.1 HCS-06a·06b·06c: 주입한 결정적 시계 쌍

**시험 시계 `PairClock(precision_ns)`:**
- 부를 때마다 단조값을 1 µs 늘린다.
- wall = 단조 + 고정 오프셋 + `step`이다.
- span 0, precision은 행 값이다.
- lock으로 보호한다.
- `wall_step(step_ns)`는 계단 지점(관리 health 회복 입구, 기존 `step_at_health_recovery`)에서 `step`을 한 번 바꾼다.

**Library:** `interrupted_library(root, history_clock=pair)`로 연다. helper는 기본값 `None`을 받아 다른 행의 동작이 그대로다.

**행 값(손 literal):**

| 행 | 분해능 모형 | precision | 허용폭(2 × precision) | 계단 | 기대(갱신 수) | 근거 |
| --- | --- | --- | --- | --- | --- | --- |
| HCS-06a | 3.11(0.015625 s) | 15,625,000 ns | 31.25 ms | +10 ms | FINALIZED, 0 | 10 ≤ 31.25, 일관 · 젊음 |
| HCS-06b | 3.11 | 15,625,000 | 31.25 ms | +100 ms | FINALIZED, 1 | 100 > 31.25, 1 s 안 |
| HCS-06c | 3.13(1e-7 → 1 ms 바닥) | 1,000,000 | 2 ms | +10 ms | FINALIZED, 1 | 10 > 2, 1 s 안 |

**분해능 → precision 사상 단언(행마다, 결정적):**
- `_clock_info`를 그 행 분해능으로 바꾼 채 `HistoryClockSample.now().precision_ns == precision`을 단언한다.
- precision은 `_clock_info`에만 기대고 실제 시계 값과 무관하다.
- 그래서 "허용폭이 분해능을 따른다"는 축은 다음 두 단계로 모두 덮인다.
  - 분해능 → precision: 제품 `now()`
  - precision → 갱신: 주입 시계 + 제품 `within`·관리 갱신
- 행 이름 `[HCS-06a]`·`[HCS-06b]`·`[HCS-06c]`는 그대로다.

### 2.2 HCS-06g(새, 실제 시계 guard 행)

- **실행 조건:** 실제 시계 분해능이 고울 때만 돈다.
  - 조건: `history_module._clock_info("time").resolution <= 1e-3`이고 `"monotonic"`도 그렇다(제품이 보는 같은 함수).
  - 아니면 `pytest.skip`하고, 이유에 두 분해능 값을 적는다.
- **입력:** 실제 시계와 실제 `_clock_info`, 기존 `Clock` offset으로 +10 ms 계단
- **기대:** FINALIZED, 갱신 1. 실제 고운 분해능의 허용폭은 약 2 ms + span이다.
- 기준 HCS-06c의 "실제 시계에서의 고운 분해능" 뜻을 guard로 남긴다.

### 2.3 바뀌지 않는 것

- HCS-01a~c·02·02b·03·04a~d·05·07a~c의 코드와 기대
- `Clock`·`step_at_health_recovery`·`count_renewals`·`chunk_files` helper(`interrupted_library`의 선택 인자 하나만 더함)
- **node 수:** 19 → 20(HCS-06g 추가)

## 3. 변이(기준 단위 §6.4) 판별 유지

- **HCS-M1(BASE 조건, 비일관이면 건너뜀):** 06b·06c는 갱신 1을 기대하고 M1에서는 0이다. 주입 시계에서도 비일관이 결정적이라 죽는다.
- **HCS-M2(늘 갱신):** 06a는 갱신 0을 기대하고 M2에서는 1이다. 죽는다.
- **분해능 사상 단언이 새로 죽이는 결함:** `now()`가 분해능을 무시하는 결함(precision = 1 ms 고정). 06a·06b의 사상 단언에서 죽는다.
- **실행 시기:** 변이 실행은 HEAVY 슬롯 차례다. 이 배정은 단일 모듈만이다. 대신 판별 근거를 위 손 값으로 적는다.

## 4. 재현 모형(판정 r16: "time.time도 15.625 ms 양자화")

**거친 실제 시계 모형:** 실행 tree에서만 `deletion_history.py`의 시계 import 세 줄을 바꾼다(정확히 한 번, `tools/coarse-model.json`).
- `_monotonic_ns`: 실제 단조 시간을 Q = 15,625,000 ns로 내림한다.
- `_utc_ns`: 같은 실제 단조 시간에 고정 wall 오프셋을 더해 Q/2 위상으로 내림한다. 두 시계가 Q/2 떨어져 틱한다.
- `_clock_info`: 두 시계 모두 0.015625를 낸다(실제 3.11과 같음).

**기대:**

| 대상 | 기대 |
| --- | --- |
| BASE HCS-06c(모형, N = 20회) | 한 번 이상 실패, 실패율 기록. 실패 서명은 CI와 같은 준비 단언 `:98` UNAVAILABLE |
| 후보 모듈 전체(모형, N = 10회) | 매번 HCS-06a·b·c 통과, HCS-06g skip(모형 분해능이 거칢), 나머지 행 통과 |
| 후보 모듈 전체(이 PC 실제 3.13, LF·CRLF) | 20 passed(HCS-06g 실행) |
| BASE 모듈(이 PC 실제 3.13) | 19 passed. CI 3.13과 같다 |

- **모형의 한계:** 틱 위상과 준비 단계 길이에 따라 BASE 실패가 확률적이다. 그래서 회수와 비율을 적는다. 결정적 판별은 §2의 손 값과 사상 단언이 맡는다.

## 5. 실행(L34)

- 단일 모듈, 한 번에 pytest 하나, 시작마다 commit ≥ 3 GB(실행기 가드)
- 모형 반복 실행도 회마다 같은 가드를 지난다.

## 비작성자 검토 r1(root 하위 검토자, root 저장 사본, 요약)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·수치는 반환 본문 그대로다. 증거는 같은 폴더의 `tools/run_phase.py` `d1b042b7`과 `runs/` 13쌍이다.

# DEF-HISTORY-CLOCK-STEP-FU1 비작성자 검토 r1(CLOCK-STEP r1~r3 검토자, D06, 작성 rcy-claude-p9, 최종 승인 아님)

- 대상 report `18550a0c`(sha256.txt 일치), 판정 flake r16, CI 증거 `f2c5057e-311.log`(HCS-06c 하나 실패, `:98` UNAVAILABLE), 기준 사슬 머리 `f2c5057e`, 후보 시험 `e8eb1682`·문서 `02b15108`(§8 추록 FU1만), 제품 0.
- 주입 시계: HCS-06a·06b·06c가 결정적 `PairClock`을 `Library(history_clock=…)`로 주입 — 06a(15.625 ms) 갱신 0, 06b 갱신 1, 06c(1 ms) 갱신 1, 분해능 → precision 사상을 행마다 단언. 실제 시계 guard 행 HCS-06g는 두 분해능이 모두 1 ms 이하일 때만(3.11 Windows는 skip).
- 재현 모형(두 시계 15.625 ms 양자화, wall 위상 차 F)을 f2c5057e + 후보 LF로 직접: 기준은 F = 0.25·0.5·0.75에서 HCS-06c만 실패, 후보는 모든 위상에서 17 passed + 1 skipped, 실제 3.13은 후보 18 passed. F = 0(같은 위상)이면 기준도 통과 — 검토자 r2·r3 모형이 이 가정으로 결함을 가렸음을 스스로 정정(r3의 '06c 여유 0.125 ms' 판단도 틀림).
- 약화 없음: AST상 바뀐 단위는 HCS-06 함수·`RESOLUTION`·헬퍼 선택 인자, 더한 것 `PairClock`·HCS-06g, 지운 것 0. 변이 M1·M2·분해능 무시 모두 KILLED. 봉인 18:07:08Z가 시험 수정 18:08:30Z보다 앞섬.
- 3.11 실제 시계에 남은 행(01·02·03·05·07)은 허용폭 31.25 ms 아래 여유 14~84 ms이고 f2c5057e 3.11 CI에서 HCS-06c 말고는 모두 통과. 실제 3.11 실행은 이 commit의 CI가 최종 확인.
