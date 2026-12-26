# DEF-HISTORY-CLOCK-STEP — 관리 갱신 지점의 시계 비일관 영수증(경우의 수, 봉인)

- **단위:** 판정 `build/orchestrator-resource/decision-ci-flake-r14-addendum.json` `3f1d18c598df2f0b`(root 배정 r341)
  - 근거: p8 분석 `build/def-g15-r1-fu-f4/triage-r14/report.md` `f095aec6c49936c9`
  - 받는 것: P-A + T-A + `HEALTH_UNREADABLE` 이름 맞춤
  - 받지 않는 것: P-B, T-B, T-C
- **기준:** 사슬 맨 위 `93ea258b`(가지 `task/gs-p11b-fu-history-publish`)
- **구현:** rcy-claude-pa. 봉인은 제품·시험 코드를 고치기 전이다(`build/def-history-clock-step/case-space-seal.txt`). 봉인 뒤 변경은 추록으로만 한다.

## 1. 결함과 고침(`src/recoryn/storage/library.py`, hunk 둘)

- **지금(`_refresh_finalization_history`):**
  - `renew = LIFETIME_NS − elapsed < MANAGEMENT_RENEW_MARGIN_NS`를 계산한다.
  - `if not renew or not now.within(receipt.started, elapsed + 1): return None`
  - 그래서 시계가 어긋난(무효) 영수증은 갱신하지 않고 지나간다. 이어서 health 회복의 이력 검사가 `DELETION_HISTORY_UNAVAILABLE` → DEFERRED가 된다.
  - 데스크톱 `HistoryAuditCoordinator`의 `due()`(`deletion_history.py:284-288`)는 같은 영수증을 갱신 시점으로 본다.
- **P-A:** 시계 일관(`now.within(receipt.started, elapsed + 1)`)이고 갱신 여유가 남았을 때만 건너뛴다.
  - 시계 비일관이면 일관 영수증의 나이와 관계없이 갱신(`verify_deletion_history(can_publish=…)`)으로 간다.
  - 갱신이 READY가 아니면 지금처럼 `ValidationError(DELETION_HISTORY_UNAVAILABLE)` → `_renewed_capture_health`가 DEFERRED(`DELETION_HISTORY_UNAVAILABLE`)다.
  - 영수증 수명·불확실성 규칙(`HistoryClockSample.within`)은 그대로다.
- **이름 맞춤:** `_recover_capture_health`의 `(ValueError, …)` 분기에서 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`는 code `DELETION_HISTORY_UNAVAILABLE`로 둔다. 지금은 `HEALTH_UNREADABLE`이라 원인 이름이 가려진다. StateConflict 분기와 같은 이름이 된다. 다른 값의 매핑은 그대로다.
- **T-A(`tests/integration/test_unfinished_recovery.py` G04-F3-PERF):**
  - finalize 갈래: `finalized`·`health_recovery`를 단언 메시지에 싣는다.
  - recover 갈래: `health_recovery`를 단언 메시지에 싣는다.
  - 키 접근은 `.get`이라, DEFERRED 모양에서도 `KeyError` 대신 code가 보인다. 행의 기대·측정·ID는 바뀌지 않는다.

## 2. 입력 분할

| 축 | 값 |
|---|---|
| 계단(관리 health 회복 입구에서 wall clock만 이동) | 0 / +1 ms(불확실성 약 2 ms 안) / +3 ms / −3 ms |
| 영수증 나이 | 젊음(여유 남음) / 늙음(단조·벽시계를 함께 +16 s, 일관) |
| 갱신 결과 | READY / READY 아님(영수증 뒤 journal 항목을 제자리 손상) |
| 동작 | `finalize_unfinished` / `recover_session` |
| `_recover_capture_health` 입력 오류 | `ValidationError(DELETION_HISTORY_UNAVAILABLE)` / `ValidationError(HEALTH_UNREADABLE)` / `ValidationError(그 밖)` / `StateConflict(DELETION_HISTORY_UNAVAILABLE)` |

- **fixture:** 세션 하나, 청크 3개(실제 `ChunkWriter` 봉인, G04 행과 같은 등록 방식), INTERRUPTED, `verify_deletion_history(fresh=True)` READY. 녹음과 감사 thread는 없다.
- **계단 주입:** 시험이 `deletion_history._utc_ns`(와 늙음이면 `_monotonic_ns`)를 offset 함수로 바꾼다. offset은 `Library._renewed_capture_health` 입구에서 한 번 바뀌고 그 뒤 유지된다(시계 계단). 이것은 p8 `tools/r14_probe.py` 계단 모형과 같은 자리다.
- **갱신 계수:** 관리 동안 `verify_deletion_history` 호출 수를 센다. 관리 갱신은 그 함수를 부른다.

## 3. 명명 행(`tests/integration/test_history_clock_step.py`)

| ID | 입력 | 기대(손 literal) | BASE `93ea258b` |
|---|---|---|---|
| HCS-01a | finalize, 젊음, +3 ms, 갱신 READY | `finalized` True, `chunk_count` 3, 갱신 1회 | 실패(DEFERRED `DELETION_HISTORY_UNAVAILABLE`) |
| HCS-01b | recover, 젊음, +3 ms | `health_recovery.status` ≠ DEFERRED, 갱신 1회 | 실패 |
| HCS-01c | finalize, 젊음, −3 ms(벽시계 뒤로) | HCS-01a와 같다 | 실패 |
| HCS-02 | finalize, 젊음, +1 ms(대조) | `finalized` True, 갱신 0회 | 통과 |
| HCS-02b | finalize, 젊음, 계단 0 | `finalized` True, 갱신 0회 | 통과 |
| HCS-03 | finalize, 젊음, +3 ms, 영수증 뒤 journal 항목 손상(갱신 READY 아님) | `finalized` False, `health_recovery` == `{"status": "DEFERRED", "code": "DELETION_HISTORY_UNAVAILABLE", "has_unknown": True}`, `chunk_count` 없음, 갱신 1회, 청크 파일 bytes 불변 | 실패(갱신 0회) |
| HCS-05 | finalize, 늙음(일관), 계단 0 | `finalized` True, 갱신 1회(기존 갱신 분기 유지) | 통과 |
| HCS-04a | `_recover_capture_health`, 입력 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | `{"status": "DEFERRED", "code": "DELETION_HISTORY_UNAVAILABLE", "has_unknown": True}` | 실패(`HEALTH_UNREADABLE`) |
| HCS-04b | 같음, `ValidationError("HEALTH_UNREADABLE")` | code `HEALTH_UNREADABLE` | 통과 |
| HCS-04c | 같음, `ValidationError("UNEXPECTED")` | code `HEALTH_UNREADABLE` | 통과 |
| HCS-04d | 같음, `StateConflict("DELETION_HISTORY_UNAVAILABLE")` | code `DELETION_HISTORY_UNAVAILABLE` | 통과 |

- **HCS-04의 입력:** `_recover_capture_health`의 첫 호출 `_health_input`을 인스턴스 속성으로 바꿔 넣는다(seam). 매핑만 가르는 행이다.
- **T-A 확인:** 행 추가는 없다. G04-F3-PERF finalize 갈래의 실패 메시지에 `health_recovery`가 들어가는지를 시험 코드 diff로 보인다.
  - 가능하면 p8 계단 모형으로 BASE 제품에서 한 번 실행해 메시지에 `DELETION_HISTORY_UNAVAILABLE`이 보이는지 확인한다(단일 node).

## 4. 변이

| ID | 결함 | 잡을 행 |
|---|---|---|
| HCS-M1 | 갱신 분기 되돌림(시계 비일관이면 건너뜀, BASE 조건) | HCS-01a·01b·01c·03 |
| HCS-M2 | 늘 갱신(젊은 일관 영수증도) | HCS-02·02b |
| HCS-M3 | 늙은 일관 영수증을 갱신하지 않음(`renew` 무시) | HCS-05 |
| HCS-M4 | 이름 맞춤 되돌림(`HEALTH_UNREADABLE`) | HCS-04a |

- **KILLED:** 정상본 통과 뒤 지정 node의 목표 단언 실패(failed > 0, error 0). 수집 오류와 timeout은 INVALID다.
- **실행:** HEAVY 슬롯을 받은 뒤 병렬 1로 한다.

## 5. 회귀

- **바뀌는 파일:** `tests/integration/test_unfinished_recovery.py`
- **이력·관리를 쓰는 파일:** `test_finalize_receipt.py`, `test_health_deferral_resolution.py`, `test_deletion_history_authority.py`, `test_deletion_history_races.py`, `tests/unit/test_storage.py`, `tests/unit/test_library_db_lanes.py`
- **실행 규칙:** 새 모듈은 단일 실행이다. 여러 모듈 묶음은 슬롯 차례에 a-2a·GF-14 r2 묶음과 순서대로 돈다.

## 6. 추록 r1(판정 `build/def-history-clock-step/decisions-r1.json` `47dc28a7faf12dd7`, 검토 `review-root-r1/report.md` `b1ed02f9f2c7636e`)

위 §1~§5는 바꾸지 않는다. 이 절이 바뀌는 것을 대체한다.

### 6.1 P-A 축소(S1-1, 판정 (b))

- **새 이름 상수:** `MANAGEMENT_CLOCK_SKEW_RENEW_NS = 1_000_000_000`(1 s, 평상시 시간 동기화 범위)
- **관리 갱신 지점(`_refresh_finalization_history`)의 규칙:**
  - 시계 일관 영수증은 지금 그대로다(여유가 남았으면 건너뛰고, 늙었으면 갱신).
  - 시계 비일관 영수증은 두 경과값(Δmono, Δwall)이 모두 0 이상이고 `|Δmono − Δwall| ≤ 1 s`일 때만 한 번 갱신한다. 갱신이 READY가 아니면 지금처럼 DEFERRED다.
  - 그보다 큰 skew와 역행(Δ < 0)은 지금처럼 닫힌 실패다(갱신 0).
- **봉인 계약 개정(이 추록이 개정 문장이다):**
  - GS11a(`docs/testing/gs11-deletion-history-scale-cases.md`의 "clock 역행/불일치 … 는 자동 회복하지 않는다")
  - DEF-FINALIZE-RECEIPT 계약 r2 `:56`("연속성 검사 … 그대로다")
  - `docs/testing/g04-unfinished-session-cases.md`의 같은 문장
  - **개정 문장:** "1 s 안의 skew(두 경과값이 음수 아님)는 관리 갱신 지점에서 1회 갱신한다. 그 밖의 불일치와 역행은 자동 회복하지 않는다."
  - 두 문서에는 해당 문장 바로 뒤에 이 추록을 가리키는 한 줄을 더한다.
- **G04-F3-AUTH-09·10:** AUTH-09(UTC 역행)와 AUTH-10(skew 30 s)의 봉인 oracle은 그대로 통과해야 한다(역행, 1 s 초과).
- **P-B(유효 허용폭 넓히기):** 범위 밖 그대로다.

### 6.2 계단과 분해능 축(S1-2)

- **분해능 사실:**
  - 영수증의 시계 일치 허용폭은 두 표본의 span + precision이다. precision = max(1 ms, 시계 분해능)이다.
  - 3.11의 `time`·`monotonic` 분해능은 15.625 ms라 허용폭이 약 31 ms이고, 3.13(이 PC)은 1 ms 바닥이라 약 2 ms다.
  - p8의 "문턱 약 2 ms"는 3.13 값이다.
- **계단:** 분해능 허용폭 밖이고 1 s 안인 **100 ms**를 쓴다. +1 ms 대조는 둘 다 허용폭 안이라 그대로 둔다.
- **분해능 축 행(HCS-06):** `deletion_history._clock_info`를 모형으로 바꿔 영수증부터 그 분해능으로 만든다.

### 6.3 바뀐 행표(§3을 대체)

| ID | 입력 | 기대 | BASE `93ea258b` |
|---|---|---|---|
| HCS-01a | finalize, wall +100 ms | FINALIZED, 청크 3, 갱신 1 | 실패(DEFERRED) |
| HCS-01b | recover, wall +100 ms | `health_recovery` ≠ DEFERRED, 갱신 1 | 실패 |
| HCS-01c | finalize, 영수증 기준 Δmono 5 s·Δwall 4.9 s(벽시계 뒤로, 경과는 양수) | FINALIZED, 갱신 1 | 실패 |
| HCS-07a | finalize, wall +0.9 s(경계 안) | FINALIZED, 갱신 1 | 실패 |
| HCS-07b | finalize, wall +1.5 s(경계 밖) | DEFERRED `DELETION_HISTORY_UNAVAILABLE`, 갱신 0, 청크 bytes 불변 | 통과 |
| HCS-07c | finalize, Δmono 0.2 s·Δwall −0.1 s(역행, skew 0.3 s) | DEFERRED, 갱신 0, 청크 bytes 불변 | 통과 |
| HCS-02 | +1 ms 대조 | FINALIZED, 갱신 0 | 통과 |
| HCS-02b | 계단 0 | FINALIZED, 갱신 0 | 통과 |
| HCS-03 | +100 ms + 영수증 뒤 journal 손상 | DEFERRED, `chunk_count` 없음, 갱신 1, 청크 bytes 불변 | 실패(갱신 0) |
| HCS-05 | 늙은 일관(Δmono = Δwall = 16 s) | FINALIZED, 갱신 1 | 통과 |
| HCS-06a | 3.11 모형(15.625 ms), +3 ms | FINALIZED, 갱신 0(허용폭 안) | 통과 |
| HCS-06b | 3.11 모형, +100 ms | FINALIZED, 갱신 1 | 실패 |
| HCS-06c | 3.13 모형(1e-7 → 1 ms 바닥), +3 ms | FINALIZED, 갱신 1 | 실패 |
| HCS-04a~d | 매핑(§3과 같음) | §3과 같음 | 04a만 실패 |

- **경과값 지정(HCS-01c·05·07c):** 계단 순간에 영수증 시작 표본을 기준으로 두 offset을 정한다. 그래서 실행 속도(영수증 나이)와 무관하게 결정적이다.
- **wall 계단(나머지):** Δwall = Δmono + 계단이라 skew가 정확히 계단 값이다.

### 6.4 변이(§4를 대체)

| ID | 결함 | 잡을 행 |
|---|---|---|
| HCS-M1 | BASE 조건으로 되돌림(비일관이면 늘 건너뜀) | HCS-01a·01b·01c·03·07a·06b·06c |
| HCS-M2 | 늘 갱신 | HCS-02·02b·06a |
| HCS-M3 | 늙은 일관 영수증을 갱신하지 않음 | HCS-05 |
| HCS-M4 | 이름 맞춤 되돌림 | HCS-04a |
| HCS-M5(새) | skew 상한 없음(r1의 P-A) | HCS-07b, G04-F3-AUTH-10 |
| HCS-M6(새) | 역행 허용(`wall < 0` 검사 없음) | HCS-07c |

- G04-F3-AUTH-09(Δmono +1 s, Δwall −1 s)는 skew가 2 s라 역행 검사와 1 s 상한이 둘 다 막는다. 그래서 한 변이로 죽지 않는다. 역행 검사만 따로 보는 행은 HCS-07c(skew 0.3 s)다. AUTH-10(Δmono +1 s, Δwall +31 s)은 상한만 막는다(M5).

### 6.5 표현 정정·이탈 기록(S3-1·S3-2)

- **S3-1:** "데스크톱 coordinator의 `due()`가 같은 영수증을 갱신 시점으로 본다"를 고친다. 규칙은 `DeletionHistoryIndex.due()`와 같지만 그 함수의 호출처는 0이다. 실제 `HistoryAuditCoordinator`는 영수증과 무관하게 단조 5 s 간격으로 다시 검증한다.
  - 판정 r1의 이유는 이렇다: coordinator가 어차피 5 s 안에 다시 검증하므로, 작은 skew를 그 자리에서 갱신해도 새 신뢰를 더하지 않는다.
- **S3-2 이탈:**
  - (1) 성공 결과에는 `finalized` 키가 없어 `state`(`FINALIZED`)와 `chunk_count`로 본다.
  - (2) "청크 파일 bytes 불변"은 `sessions/*/tracks/` 아래를 비교한다. recover가 쓰는 `manifest.json`은 BASE 동작이다.
  - (3) 이 판정의 축소 규칙
  - (4) 분해능 축

### 6.6 READY 전 gate(판정 r1)

- `tests/integration/test_unfinished_recovery.py` 모듈 전체를 단일 모듈 실행으로 LF·CRLF 돈다. F3-AUTH 14행이 그 안에 있다.
- 새 모듈도 LF·CRLF로 돈다.
- 여러 모듈 회귀와 변이는 HEAVY 슬롯 차례에 돈다.

## 7. 추록 r2(판정 `build/def-history-clock-step/decisions-r2.json` `055cfcc222231968`, 재확인 `review-root-r2/report.md` `c10335dbad1e829c`)

위 §1~§6은 바꾸지 않는다. 이 절은 §6.3 표의 HCS-06a·06c 두 칸만 대체한다. 이 절을 봉인한 뒤에 시험을 바꾼다.

### 7.1 HCS-06a·06c 계단을 10 ms로 넓힌다

- **이유(재확인 정보):**
  - 실제 3.11의 두 시계는 15.625 ms 틱으로 함께 움직이고, ms 내림 지터는 0.875 ms 이하다.
  - 그래서 +3 ms 계단을 쓰는 HCS-06c(1 ms 바닥 모형, 허용폭 약 2 ms)의 실제 3.11 여유는 최소 0.125 ms뿐이다.
- **바뀐 칸(§6.3을 대체):**

| ID | 입력 | 기대 | BASE `93ea258b` |
|---|---|---|---|
| HCS-06a | 3.11 모형(15.625 ms), **+10 ms** | FINALIZED, 갱신 0(허용폭 약 31 ms 안) | 통과 |
| HCS-06c | 3.13 모형(1e-7 → 1 ms 바닥), **+10 ms** | FINALIZED, 갱신 1(허용폭 약 2 ms 밖) | 실패 |

- **여유(지터 0.875 ms 가정):**
  - 06a: 31.25 − 10 − 0.875 ≈ 20 ms
  - 06c: 10 − 2 − 0.875 ≈ 7 ms
  - 둘 다 1 s 상한 안이라 06c는 비일관 + 작은 skew로 갱신된다.
- **그대로인 것:**
  - 06b(3.11 모형, +100 ms, 갱신 1)
  - 나머지 행, 변이 표 §6.4
  - 시험 node 이름(`[HCS-06a]`·`[HCS-06c]`)

### 7.2 기록

- **봉인 순서(판정 r2가 명시 수용):** 추록 r1(15:27:56Z)은 코드와 실행 5건(`new-lf`, `base-lf`, `tur-lf`, `tur-crlf`, `new-crlf`, 15:21:08Z~15:26:55Z)보다 늦게 봉인됐다.
  - 손 oracle은 판정 r1 문장(15:17:41Z)에서 나왔다.
  - BASE 열은 검토자가 제품 규칙에서 따로 끌어내 실행과 같음을 확인했다.
- **`mono < 0` 검사:** 이 검사를 지우는 변이를 잡는 행은 없다.
  - 같은 프로세스의 단조 시계는 뒤로 가지 않으므로 운영상 동치다(재확인 정보).
  - Δmono < 0이면 Δwall ≥ 0일 때 skew가 그만큼 커지고, 1 s를 넘으면 상한이 따로 막는다.
- **계약 r2 `:56` 파일:** 그대로 둔다. 추록 §6.1이 개정 수단이다(판정 r2).

## 8. 추록 FU1(판정 `build/orchestrator-resource/decision-ci-flake-r16.json`, DEF-HISTORY-CLOCK-STEP-FU1)

위 §1~§7은 바꾸지 않는다. 이 절은 HCS-06 행의 시계 입력을 바꾼다. 경우의 수 `build/def-history-clock-step-fu1/case-space.md`를 시험 변경 전에 봉인했다.

### 8.1 결함

- **CI:** 사슬 맨 위 `f2c5057e`의 core 3.11에서 HCS-06c가 준비 단계 `verify_deletion_history(fresh=True)` = UNAVAILABLE로 실패했다(`build/ci-evidence/f2c5057e-311.log`). `15ccbc20` 위 사슬 commit 모두 3.11에서 실패하고 3.13은 통과한다.
- **까닭:** 기준 HCS-06은 `_clock_info`만 모형 분해능으로 바꾸고 실제 시계를 썼다.
  - 실제 3.11은 `time.time`·`monotonic`이 둘 다 약 15.6 ms로 양자화되고, 틱 시각이 서로 다르다.
  - 그래서 계단 없이도 한 표본 쌍의 |Δmono − Δwall|이 한 틱에 이른다.
  - 1 ms 바닥 모형(허용폭 약 2 ms)에서는 새 영수증부터 시계 비일관이 된다.
  - §7.1의 "두 시계가 함께 움직임, 지터 ≤ 0.875 ms" 가정은 time.time의 거친 분해능과 위상 차이를 넣지 않았다.

### 8.2 행

| ID | 입력 | 기대 |
|---|---|---|
| HCS-06a | 주입 시계 쌍(`Library(history_clock=…)`), precision 15,625,000 ns(3.11 분해능 0.015625 s), +10 ms | FINALIZED, 갱신 0(허용폭 31.25 ms 안) |
| HCS-06b | 같은 쌍, +100 ms | FINALIZED, 갱신 1 |
| HCS-06c | 주입 시계 쌍, precision 1,000,000 ns(3.13 분해능 1e-7 → 1 ms 바닥), +10 ms | FINALIZED, 갱신 1(허용폭 2 ms 밖) |
| HCS-06g(새) | 실제 시계와 실제 `_clock_info`, +10 ms. 제품이 읽는 두 시계 분해능이 모두 1 ms 이하일 때만 돈다(아니면 skip, 이유에 두 값) | FINALIZED, 갱신 1 |

- **주입 시계 쌍:** 읽을 때마다 단조값이 1 µs 늘고, wall = 단조 + 고정 오프셋 + 계단이며, span은 0이다. runner의 실제 분해능과 무관하다.
- **분해능 → precision:** 06a~c는 행 분해능으로 바꾼 `_clock_info` 아래에서 제품 `HistoryClockSample.now().precision_ns`가 그 행 precision과 같음을 단언한다. 이 값은 `_clock_info`에만 기댄다.
  - "허용폭이 분해능을 따른다"는 뜻은 두 단계로 남는다. 분해능 → precision은 제품 `now()`가, precision → 갱신은 제품 `within`과 관리 갱신 지점이 맡는다.
- **변이 판별(§6.4):** HCS-M1은 06b·06c가, HCS-M2는 06a가 그대로 잡는다. `now()`가 분해능을 무시하는 결함은 06a·06b의 사상 단언이 잡는다.
- 모듈 node는 17 → 18이다.

### 8.3 재현 모형

- **모형:** 실행 tree에서만 `deletion_history.py`의 시계 import를 바꾼다(`build/def-history-clock-step-fu1/tools/coarse-model.json`).
  - 두 시계는 실제 단조 시간을 15.625 ms로 내린다. wall은 Q/2 위상으로 내린다.
  - `_clock_info`는 두 시계 모두 0.015625를 낸다.
- **기준:** HCS-06c가 CI와 같은 서명으로 실패한다(비율은 FU1 보고).
- **FU1 후보:** HCS-06a~c 통과, HCS-06g skip, 나머지 행 통과.
