# DEF-G15-R1-FU-F4 검토 기록

- 단위: DEF-G15-R1(health checkpoint 전용 thread)의 시험이 느린 CI runner에서 흔들린 것(판정 decision-ci-flake-r10, r12)을 고친 시험 단위다. 제품 bytes 0. 작성 rcy-claude-p8, 공개 root rcy-claude04.
- 결함: R1 시험 일부가 실시간 창 안의 개수와 짧은 대기 예산에 기댔다(3.13 R1-F4 checkpoint 3 < 4). G08-FIX1-10의 `StateConflict`는 R1의 health thread가 같은 세션 건강 기록을 쓰는 경쟁이었다.
- 고침(판정 r1): 기다림 예산만 15 s로 넓히고, 지연 상한(6 s 안 4, F8·F11·T1의 시간, O2 p99)은 `STRICT_TIMING`으로 옮기며 기본 실행에는 구조 단언을 둔다. `HealthThreadGate`가 health thread의 `_checkpoint_health`·`_defer_health`를 한 창으로 막아 G08-FIX1-10 경합을 없앤다(r2, 새 행 GATE-01).
- 실행(작성자): R1 모듈 LF·느린 모형 0.7·1.0 s·CRLF 47/47, byte budget 느린 쓰기 BASE 4 failed / 후보 4 passed, track_health CRLF 383, 직접 쓰기 여섯 모듈 + census 1166, 변이 19 KILLED + MJ1(R1 규칙 KILLED, 엄격 INVALID), r2에서 MO2 × O2 KILLED·MT1S STRICT에서 죽음. 검토자 실행: 93ea258b + 후보 R1 모듈 47 passed(r1·r2), track_health 383 passed.
- 부모: `1269917e`. `93ea258b`와 부모 사이 commit(64af9192, 15ccbc20, 1269917e)은 이 두 시험 파일을 바꾸지 않는다.
- 미검증: 이 정확 tree의 전체 suite와 Python 3.11 실행은 이 commit의 CI가 처음 돌린다. 실장비와 무관한 시험 수정이다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r10.json` `f98ff26bf9d7627e`
  - `build/orchestrator-resource/decision-ci-flake-r12.json` `5c23505874782327`
  - `build/def-g15-r1-fu-f4/decisions-r1.json` `92cfc08bc7021216`
  - `build/def-g15-r1-fu-f4/decisions-r2.json` `c4eb4dc1193d0d99`
  - `build/def-g15-r1-fu-f4/report.md` `139e4dfeefc7cf12`
  - `build/def-g15-r1-fu-f4/r2/report.md` `8dba9e1a1491aa07`
  - `build/def-g15-r1-fu-f4/r2/seal.txt` `32038b196e37b8bd`
  - `build/def-g15-r1-fu-f4/r2/sha256.txt` `a6cb390244dd9fc5`
  - 공개 `tests/integration/test_health_checkpoint_thread.py` `6c90c079fade3b6c`
  - 공개 `tests/integration/test_track_health.py` `097e539bc681bcd4`

## 경우의 수 r1(작성자, 첫 시험 편집 전 작성, seal 파일 없음 — 검토 r1 관찰) 원문

**DEF-G15-R1-FU-F4 — 경우의 수(rcy-claude-p8, root 배정 r308, 판정 decision-ci-flake-r10). 시험만 바꾼다(제품 0). 대상 `tests/integration/test_health_checkpoint_thread.py`(R1이 만든 파일, 39a50de~24bde6da blob `621f6dea`). 시험 코드보다 먼저 썼다. 자기 최종 승인 아님.**

# 경우의 수

## 0. 요구와 위험

- **요구(판정 r10):**
  - F4의 checkpoint 수 조건을 사건 기반으로 바꾸거나, 측정한 간격·경과에서 하한을 끌어낸다.
  - root 원인 연기 단언(`during == []`)은 그대로 둔다.
  - R1 행 가운데 wall-clock 개수에 기대는 다른 행을 감사한다.
  - 느린 모형으로 재현한다(지금 판 실패, 새 판 통과).
- **사실(제품, 24bde6da `app/recording.py`):**
  - health thread의 첫 시도는 시작 뒤 P = 1 s다(`:548`).
  - 그 뒤 다음 시도는 `끝 + max(P, 2 × 시도 시간)`이다(`:572`). 기다림은 0.1 s 조각이다(`:562`).
  - 성공한 쓰기만 `_persisted_checkpoint`를 올린다(`:1136-1140`). 쓰기는 마지막 성공에서 1 s 안이면 건너뛴다(`:1092`).
  - 그래서 health COMMIT이 d초 걸리면 주기가 `d + max(1, 2d)`이다.
    - d = 0.6 s면 6 s 안에 끝나는 시도는 1.6·3.4·5.2 s 셋이다.
    - CI 3.13 실패(repeat 2, persisted 3)와 같은 모양이다.
- **위험:**
  1. 개수 문턱이 runner 속도에 기대어 흔들린다(이번 실패).
  2. 고치면서 F4의 판별력을 잃는다. MW1(try-only root)을 못 잡거나, checkpoint가 아예 없는 퇴화를 못 잡게 된다.
  3. 같은 성격의 다른 행이 남는다.
  4. 고친 행이 BASE·후보 공용 규칙(이 파일 머리말: 같은 행이 BASE와 후보에서 돈다)을 깬다.

## 1. 독립 oracle

- **제품 일정 규칙(손 계산):**
  - 시도 시작 `s₁ = t₀ + 1`
  - `s_{k+1} = e_k + max(1, 2(e_k − s_k))`
  - 6 s 창 안 persisted 수 `n(d) = #{k : s_k + d ≤ 6}`
- **느린 모형(시험 쪽만):** 플러그인 `tools/r1_slow.py`가 이 파일의 `CommitSeam`을 감싼다. 모든 Rig의 health COMMIT 지연 기본값을 `R1_SLOW_COMMIT` 초로 둔다. 제품 코드는 건드리지 않는다. 행이 스스로 지연을 정하면(`r.delay`·`r.seam.delay`·`r.seam.delays`) 그 값이 이긴다.
- **손 기대(F4, 지금 판):**
  - d = 0: n = 5 → 통과
  - d = 0.7: 끝 1.7·3.8·5.9, n = 3 → **실패 (k, 3)**
  - d = 1.0: 끝 2.0·5.0, n = 2 → **실패**
- **손 기대(F4, 새 판):** 4번째 persisted는 다음 시각에 생긴다. 모두 기한 30 s 안이므로 통과다.
  - d = 0: 약 4.0 s
  - d = 0.7: 약 8.0 s(1.7·3.8·5.9·8.0)
  - d = 1.0: 약 11 s
- **판별력 oracle(변이, §5):**
  - MW1(try-only root)은 `during ≠ []`로 죽어야 한다.
  - checkpoint 0 퇴화(health 쓰기가 성공하지 않음)는 `seq < 4`로 죽어야 한다(기한 뒤).
  - 바꾼 다른 행을 잡던 R1 변이는 새 판에서도 죽어야 한다.

## 2. 입력 분할

| 차원 | 값 | 이유 |
|---|---|---|
| SL 느린 모형 | 0 / 0.7 s / 1.0 s | 0은 지금 PC, 0.7은 CI 실패 모양(n = 3), 1.0은 더 느린 runner(n = 2) |
| V 판 | 지금(24bde6da) / 새(후보) | 재현과 고침 |
| R 행 | F4 + 감사에서 고칠 행(§3) | 고칠 행 |
| E 줄끝 | LF / CRLF | CI 방식 |

- **분모:**
  - 느린 모형: 파일 전체 47노드 × SL{0, 0.7, 1.0} × V{지금, 새} = 282노드 실행. 감사를 넓히려고 SL 1.0도 파일 전체로 돈다.
  - 정상: 새 판 파일 전체 LF·CRLF 47 × 2
  - 변이: §5
- **판정 규칙(감사):** 지금 판이 SL 0.7에서 실패한 행 가운데 실패 원인이 "시도 간격·시도 수를 고정 wall-clock 창으로 가정함"인 행을 고친다. 실패 원인이 다른 행(행이 일부러 정한 지연과 모형 지연이 겹침 등)은 근거와 함께 기록만 한다. SL 0.7에서 통과한 시간 의존 행은 등급(§3)과 함께 기록한다.

## 3. 감사 목록(행의 시간 의존 종류)

| 종류 | 뜻 | 위험 방향 |
|---|---|---|
| T1 창 안 개수 | 고정 시간 창 안 persisted·시도 수가 문턱 이상 | 느리면 거짓 실패 |
| T2 도착 가정 sleep | sleep 뒤 다음 시도가 이미 시작했다고 가정 | 느리면 거짓 실패 |
| T3 부정 창 | sleep 동안 아무 일도 없어야 함 | 느리면 감도만 줄고 거짓 실패 없음 |
| T4 사건 기다림 + 기한 | `until(조건, 기한)` | 기한보다 느릴 때만 실패(기한이 넉넉한지 본다) |
| T5 STRICT 문턱 | `STRICT_TIMING`일 때만 단언(AD-29) | CI에서 기록만 |
| T6 지연 비교 | p99 대 p99 같은 실측 비교 | 부하 잡음 |

행별 분류와 SL 0.7 결과는 보고 §2에 적는다.

## 4. 고침 규칙

- **F4:**
  - 모든 repeat는 적어도 6 s(지금과 같은 노출)를 녹음한다. 그 뒤 persisted checkpoint가 4개가 될 때까지 실시간 녹음을 이어간다(사건). 기한은 시작부터 30 s다.
  - `during == []`(root 원인 연기 0)은 그대로이고, 이어간 구간까지 덮는다.
  - `seq ≥ 4`는 사건으로 도달한 값에 단언한다.
  - "6 s 안에 4개"라는 실시간 문턱은 `STRICT_TIMING`일 때만 단언하고, CI에서는 junit 속성으로 기록한다. AD-29(PB-R1P-02 (나))와 같은 규칙이다.
- **측정 간격에서 하한을 끌어내는 안을 버린 이유:** 시도 사이 간격의 위 상한에는 thread 깨어남 지연 여유가 들어가야 한다. 그 여유가 다시 wall-clock 가정이 된다. 사건 기반은 기한(30 s, 손 기대 최대 11 s의 약 3배)만 남긴다.
- **T1 성격의 T4 행(개수를 짧은 기한 안에 기다림):** 기한을 파일 기본(15 s)으로 넓힌다.
  - 예: L2 `until(seq ≥ 2, 6 s)`는 새 run의 checkpoint 2개를 요구한다. 손 계산으로 `1 + 4(d + c) < 6`, 곧 COMMIT 약 1.15 s에서 실패한다.
  - 사건 하나를 기다리는 T4 행(5~8 s)은 손 계산 문턱 `d*`와 함께 기록만 한다(보고 §2).
- **T2 행:** sleep을 사건 기다림으로 바꾼다. 예: 지연된 COMMIT이 시작됨, 다음 시도가 시작됨. 사건 신호가 없으면 이 파일의 `CommitSeam`에 기록만 하는 신호를 더한다(제품 0).
- **불변:** 행의 원래 단언, R1 변이를 잡는 경로, BASE·후보 공용(`hasattr` 분기)은 그대로 둔다.

## 5. 변이

| ID | 대상 | 결함 | 잡을 행 | 기대 |
|---|---|---|---|---|
| MW1 | 제품(R1 표 그대로) | health thread root를 try-only로 | F4 | 새 판에서 KILLED(`during ≠ []`) |
| FU1 | 제품 | health 쓰기가 끝내 성공하지 않음(`checkpoint_capture_health`가 늘 `HEALTH_SNAPSHOT_CHANGED`) | F4 | 새 판에서 KILLED(`seq < 4`, 기한 30 s 뒤) |
| FU2 | 시험 oracle | 새 F4의 사건 루프 조건 문턱을 1로(`< 1`) | F4 | SL 0.7에서 KILLED(`seq ≥ 4` 실패). 사건 루프가 문턱을 실제로 기다림을 보인다 |
| MO2 | 제품(R1 표) | `_health_call`이 `_gate`를 쥔 채 SQL | L5 | 새 판·지금 판 모두 KILLED |
| MT2 | 제품(R1 표) | resume이 옛 health thread handle을 남겨 새 thread를 시작하지 않음 | L2 | 새 판에서 KILLED(기한 15 s 뒤) |

- **KILLED 정의:** 정상본 통과 뒤 지정 node의 목표 단언 실패(failed > 0, error 0). 수집·import 오류·timeout은 INVALID다.

## 5b. 넓힘(root r315, 판정 decision-ci-flake-r12): byte budget 행과 직접 쓰기

- **실패:** `tests/integration/test_track_health.py::test_compatibility_projection_has_a_byte_budget[G08-FIX1-10]`, core 3.11 `failures == ['StateConflict']`(`build/ci-evidence/0014f646-311.log`)
- **파일:** 39a50de~5bf2dd2b~24bde6da blob `0e29e1c5`(R1이 바꾸지 않음)
- **사실(제품):**
  - `Library.record_capture_health`(5bf2dd2b `storage/library.py:3070`)는 저장값이 v2이면 권한 열쇠 아홉(`health_version`·`checkpoint_seq` 등)이 하나라도 다를 때 `StateConflict("HEALTH_EVENT_CONFLICT")`를 낸다.
  - 이 행은 녹음 중에 `capture_health`를 읽고, `backend_events`를 덧붙여 다시 쓴다. 그 사이에 health thread가 checkpoint하면 CAS가 거부한다(설계된 동작).
  - 마지막 성공 뒤 1 s 동안은 비강제 쓰기를 건너뛴다(`recording.py:1092`). 그래서 강제 checkpoint 뒤 읽고 쓰기가 1 s를 넘거나, 진행 중 시도가 있을 때만 경쟁이 생긴다.
- **고침 규칙:**
  - 같은 파일에 시험 쪽 문 `HealthThreadGate`를 둔다. 이 문은 health thread(`recoryn-health-` 이름)의 `_checkpoint_health` 입구만 막는다.
  - 문을 닫을 때 진행 중 시도가 끝나기를 기다린다(기한 30 s). 제어 thread의 호출은 그대로 지나간다.
  - 이 행은 강제 checkpoint부터 `record_capture_health`까지를 문 안에서 한다. 단언과 쓰기 시점(녹음 중, pause 전)은 그대로다. 그래서 pause의 마감 쓰기가 큰 legacy 값을 견디는지 보는 원래 범위를 지킨다.
- **입력 분할(이 행):**
  - case 7~10(기존 매개변수) × 느린 쓰기 모형 SW{0, 2.5 s}
  - SW는 플러그인 `tools/r1_slow.py`의 `R1_SLOW_RECORD`다. 녹음 중(health thread 살아 있음)에 시험이 부른 `record_capture_health` 앞에 sleep을 둔다. 그래서 health thread의 다음 checkpoint가 그 사이에 오게 한다. 제품은 건드리지 않는다.
- **손 기대:**
  - 지금 판 SW 2.5: 첫 run에서 `['StateConflict']`로 실패한다.
  - 새 판 SW 2.5: 통과한다(문이 닫혀 health thread 쓰기 0).
  - SW 0: 둘 다 통과한다.
- **직접 쓰기 감사(r315 (2)):**
  - 정적: `tools/scan_writes.py`로 `record_capture_health`·`checkpoint_capture_health`·`defer_capture_health`·raw `SET capture_health`를 모두 뽑고, 녹음 상태를 판독한다.
  - 런타임 census(슬롯): 플러그인 `tools/c_health_writes.py`가 그 세 메서드를 감싼다. 시험 파일에서 직접 부른 호출마다 같은 session의 health thread가 살아 있었는지 기록한다.
  - 대상 모듈은 직접 쓰기가 있는 파일 전부다.
- **제품 판독(r315 (3)):** `record_capture_health` 제품 호출자(`app/recording.py:1568`, `app/desktop.py:336`)마다 health thread가 살아 있을 수 있는지 본다. 그런 곳이 있으면 제품 결함 후보로 따로 보고한다.
- **변이(더함):**

| ID | 대상 | 결함 | 잡을 행 | 기대 |
|---|---|---|---|---|
| FU3 | 시험 oracle | 문이 막지 않음(`_parked` 검사 지움) | byte budget, SW 2.5 | KILLED(`['StateConflict']`) |

- **제품 변이를 더하지 않은 이유:** 고침은 문 줄과 `with` 한 겹만 더하고, 이 행의 단언·쓰기·순서는 바꾸지 않는다(diff로 보인다). 그래서 이 행이 원래 잡던 제품 결함은 그대로 잡힌다. 예산 끔 같은 후보는 pause의 마감 쓰기가 다시 투영할 수 있어, 크기 단언으로 죽는다는 보장이 없어 뺐다.

## 5c. 판정 decisions-r1(root r319): 기다림 예산과 지연 상한

- **규칙:**
  - 조건을 기다리는 숫자 기한(`until(…, n)`, `join(n)`, `taken.wait(n)`, n ≤ 8 s)은 기다림 예산이다. `until` 기본 15 s를 쓰거나 15 s로 넓힌다.
  - 기한이 시험하는 성질(지연 상한)이면 그 단언을 `STRICT_TIMING`으로 옮긴다. 대신 기본 실행에 시간에 기대지 않는 같은 성질의 구조 단언을 둔다.
  - hold 시간(`release.wait(2)`, `time.sleep(0.04)`), 10 s 이상 기한, 부정 창(T3)은 기다림 예산이 아니라 그대로 둔다.
- **기다림 예산 → 15 s(test_health_checkpoint_thread.py, 줄은 24bde6da):**
  - `held_root` :139 `taken.wait(5)`
  - L1 :428·L4 :473·T4 :644 "a health COMMIT held"
  - L10 :587 "abnormal end", :588 `join(2)`
  - T5 :670 `join(0.3)`
  - F1 :688
  - F2 :706·:718
  - F5d :825 `taken.wait(5)`
  - F9·F10 :879 `taken.wait(5)`, :895 "the hook fired", :901 "the attempt ended"
  - D1 :953(6)·:957(8), D2 :973(6)
  - T1 :1145(0.5)·:1153 `join(5)`, T2 :1171 `join(5)`
  - F11 :1266 `taken.wait(5)`, :1298(5)·:1300(1)
  - (L2 :452는 §4에서 이미 바꿨다.)
- **지연 상한 → STRICT + 구조 단언:**

| 행 | 지연 상한(STRICT로) | 기본 실행 구조 단언(시간 무관) | R1 변이 |
|---|---|---|---|
| F8 :846 | `took ≤ W_cap + 50 ms` | holder가 root를 Event로 쥔 채(안전 기한 15 s) `_HealthDeferred`가 돌아온다(포기했고 root를 기다리지 않음). `held_root`에 선택 `release` Event와 holder thread 반환을 더한다 | MW2(무한 대기 → holder가 놓을 때까지 막힌 뒤 성공 → raises 실패) |
| F11 :1287 | `Σ waits ≤ W_cap + 50 ms` | bound가 요청한 모든 root 대기(commit 뒤 경로 제외)가 그 순간 남은 예산 `root_budget − root_waited` 이하다(제품이 같은 값으로 `min`을 계산하므로 정확). `sleep(1.0)`은 "그 bound의 시도가 끝남" 사건으로 바꾼다(Rig에 시도 끝 시각 `ends`를 기록 전용으로 더함) | MW3(대기마다 `root_wait` → 남은 예산을 넘는 요청) |
| O2 :1392 | p99(1.5 s COMMIT) ≤ p99(지연 없음) + 20 ms | health COMMIT을 hold한 채(끝나지 않음, `seam.commits` 수 불변으로 확인) 제출 100개가 끝나고 모두 받아들여진다(기다림 예산 15 s) | MO2(`_gate`를 쥔 채 SQL → 제출이 막힘) |

- p99 값과 F8 `took`은 junit 속성으로 늘 기록한다.
- **다시 돌릴 변이:** 바뀐 행을 잡는 R1 변이 16개다. 각 변이는 R1 JSON의 행 목록 전체를 기본 실행(STRICT 꺼짐)으로 돌린다.
  - MW1, MW2, MW3, MO2, MT2, MT3, MT4, MA2, MJ1, MJ2, MJ3, MS3, MF1, MR3, MP1, MD1
  - 여기에 MO2-base, FU1, FU2, FU3을 더한다.
  - 기대는 모두 KILLED다. 넓힌 예산 때문에 죽는 시점은 최대 15 s 늦어질 수 있다.

## 6. 실행 묶음(L34, 한 번에 pytest 하나)

1. 지금 판 파일 전체: SL 0, SL 0.7
2. 새 판 파일 전체: SL 0, SL 0.7, LF·CRLF(SL 0)
3. 고친 행만: 지금·새 × SL 1.0
4. 변이: §5

## 경우의 수 추록 r2(작성자, seal.txt 16:33:55Z) 원문

**DEF-G15-R1-FU-F4 경우의 수 추록 r2(rcy-claude-p8, root 배정 r372).**
- 근거: 판정 `build/def-g15-r1-fu-f4/decisions-r2.json`, 검토 `review-root-r1/report.md` `dc1b2b54f03e1a47`(RF-01~03)
- 봉인 문서 `case-space.md` `8fcf678a`는 바꾸지 않는다. 이 추록이 아래를 더한다. 코드보다 먼저 쓰고 `seal.txt`(sha256·UTC 시각)로 봉인한다.
- 기준: main `93ea258b`(`test_track_health.py` blob `6158e390`, `test_health_checkpoint_thread.py` blob `621f6dea`). r1 후보: th `125a7c25c59dc034`, hct `94a34e1294ba581f`
- 제품 변경 0이다. 시험 두 파일만 바꾼다.

# 1. RF-02 시험 문이 덮는 범위

## 1.1 녹음 중 같은 세션의 `capture_health` 쓰기 주체(분할, `recording.py` `93ea258b` 판독)

| # | 주체 | 경로 | r1 문 | r2 문 |
|---|---|---|---|---|
| W1 | health thread의 시도 | loop → `_checkpoint_health()`(checkpoint 쓰기, 그 안의 marker 재시도) | 덮음 | 덮음 |
| W2 | health thread의 시도 뒤 연기 | loop의 `except` → `_defer_health(error)` → `_retry_defer_markers(force=True)` → `defer_capture_health` | **안 덮음(RF-02)** | 덮음 |
| W3 | W1 안의 중첩 연기 | `_checkpoint_health` 안 `_defer_health(...)` | W1 창 안 | W1 창 안(통과) |
| W4 | 제어 thread | 시험 자신(`_checkpoint_health(force=True)`, start·pause·stop의 `_defer_health`·drain) | 통과 | 통과 |
| W5 | consumer(`recoryn-writer-`) | health SQL 0(R1 행 `test_the_consumer_writes_no_health_sql`) | 대상 아님 | 대상 아님 |
| W6 | sealer(`recoryn-sealer-`) | `_seal_loop`에 health 쓰기 없음(판독) | 대상 아님 | 대상 아님 |

## 1.2 규칙(한 시도 = 한 창)

- health thread(`recoryn-health-`)에서 **깊이 0**의 `_checkpoint_health` 또는 `_defer_health` 호출이 창 하나다.
  - 문이 닫혀 있으면 입구에서 기다린다. 열리면 `active`를 올리고 들어간다.
  - 문을 닫는 쪽(`__enter__`)은 `active == 0`을 기다린다(진행 중 창은 끝난다).
- 창 안의 중첩 호출(깊이 > 0, W3)은 기다리지 않고 통과한다. 그렇지 않으면 닫는 쪽(`active == 0` 대기)과 중첩 호출(열림 대기)이 서로 기다린다.
- 깊이는 thread-local이다. 제어 thread는 깊이와 무관하게 통과한다.
- 기다림·active 계산은 helper 하나(`_enter`·`_leave`)로 둔다. 그래서 변이 FU3(문이 막지 않음)가 두 입구에 함께 걸린다.

# 2. 새 행 `FU-F4-GATE-01`(파일 `tests/integration/test_track_health.py`)

- **이름:** `test_the_gate_parks_the_health_thread_deferral_marker`
- **입력:** byte budget 행과 같은 Library·RecordingService(트랙 mic·system, `session_id="s"`), 녹음 시작
- **결정적 순서:**
  1. health thread의 첫 시도(문 안쪽 실제 호출 자리)가 `entered`를 알리고, 문이 닫힐 때까지(`gate._parked`, ≤ 15 s) 기다린 뒤 `_HealthDeferred("HEALTH_WRITE_DEFERRED")`를 던진다. 이 fault는 첫 health 시도에만 건다.
  2. 시험은 `entered`(≤ 15 s) 뒤 `with gate:`로 닫는다. 시도가 fault로 끝나 `active == 0`이 되면 `__enter__`가 돌아온다.
  3. 그 순간 health thread는 loop의 `except`에서 `_defer_health(error)`로 간다(W2).
  4. 문 안에서 시험은 `health = library.capture_health("s")`를 읽고, health thread의 marker 시도를 **2.5 s**까지 기다린다(SW 2.5: 느린 runner의 읽고-고쳐-쓰기 창). 그 뒤 `record_capture_health("s", health)`를 한다.
- **oracle(손 기대):**

| # | 단언 | r2 문 | FU4(r1 문) | FU3(막지 않음) |
|---|---|---|---|---|
| G1 | 문 안에서 health thread의 `defer_capture_health` 호출 0 | 0 | ≥ 1(ms 안) | ≥ 1 |
| G2 | 문 안 `record_capture_health` 예외 0(`failures == []`) | `[]` | `['StateConflict']`(marker가 `has_unknown`·`detail_complete`를 바꿔 CAS `HEALTH_EVENT_CONFLICT`) | 같음 |
| G3 | 문을 연 뒤 15 s 안에 health thread의 `defer_capture_health` 호출 ≥ 1(비공허: W2가 실제로 돌았음) | ≥ 1 | — | — |
| G4 | 첫 marker 호출 때 문은 열려 있었다(`parked` 거짓) | 참 | 거짓 | 거짓 |

- 마무리: `service.stop(timeout=60)`, `join_writer()`(상태는 단언하지 않는다. 연기 해소는 이 행의 목적이 아니다).
- byte budget 행(G08-FIX1-07~10)의 단언·순서는 바뀌지 않는다. 문 구현만 넓어진다.

# 3. RF-03 T1(`test_a_writer_error_ends_the_health_thread_before_another_attempt`)

- **기본 실행:** 기다림 예산만. health thread 끝을 `until`(15 s)로, `join_writer()`를 `join(15)`로 기다린다. `late == []`와 joiner가 끝났음을 단언한다.
- **STRICT_TIMING:**
  - `ended_s`(writer_error 관측 뒤 health thread가 없어질 때까지) ≤ 0.5
  - `joined_s`(`join_writer()` 단독) ≤ 5.0
- 두 값은 `user_properties`의 `r1_t1_ended_s`·`r1_t1_joined_s`로 남긴다.
- docstring을 "STRICT에서 0.5 s·5 s, 기본은 기다림 예산"으로 고친다.
- **변이 MT1S(시험 판별력):** health loop가 끝나는 갈래에서 `return` 전에 1.0 s를 잔다.
  - 기대: 기본 실행 PASS(예산 안), STRICT FAIL(`ended_s` > 0.5).

# 4. RF-01 MO2 × O2

- R1 변이 MO2(`_health_call`이 `self._gate`를 쥔 채 operation)를 r2 후보 tree에 적용한다.
- O2 행 `test_a_slow_health_commit_never_delays_submit` 하나를 STRICT 꺼짐으로 돌린다.
- 기대: 구조 단언 `finished and held` 실패(KILLED). 살아남으면 그대로 적고, r1 보고의 표를 실제 실행 행으로 고친다.

# 5. 실행 계획

- 단일 모듈, 한 번에 하나만 돌린다. 시작마다 커밋 여유 ≥ 3 GB(r311)를 확인한다. 슬롯은 필요 없다.
- tree: `git archive 93ea258b` + r2 후보 두 파일(LF), CRLF tree는 같은 두 파일만 CRLF로 둔다.

| 실행 | 대상 | 기대 |
|---|---|---|
| th-lf | `test_track_health.py` 전체 | 383 + 1 = 384 passed |
| th-budget-sw25 | byte budget 4행, `R1_SLOW_RECORD=2.5` | 4 passed(r1 문과 같음) |
| hct-lf | `test_health_checkpoint_thread.py` 전체 | 47 passed |
| t1-strict | T1, `RECORYN_R1_STRICT_TIMING=1` | passed(이 PC) |
| th-crlf·hct-crlf | CRLF tree 두 모듈 | 384·47 passed |
| mut FU4·FU3 | 새 행 | 둘 다 FAIL(G1 또는 G2) |
| mut MT1S | T1 기본·STRICT | 기본 PASS, STRICT FAIL |
| mut MO2 × O2 | O2 행 | FAIL |

- ruff check·format: 두 파일

# 6. 남는 것

- 제품 thread가 늘어 새 health 쓰기 주체가 생기면 §1.1 표를 다시 센다.
- `_defer_health`를 두 번째 입구로 감싼 것은 시험 문 한정이다. 제품 동작은 바뀌지 않는다.

## 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 3, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `hct.log` `99ca6b5d`, `th.log` `2c69a95c`다.

# DEF-G15-R1-FU-F4 비작성자 검토 r1(TPOST 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상 report `139e4dfe`(sha256.txt 19개 OK), candidate.diff `ca989633`, case-space `8fcf678a`. 판정 flake r10·r12, decisions-r1(Q1 기다림 5 → 15 s, 지연 상한 STRICT + 기본 실행 구조 단언, Q2 O2 p99 STRICT). 기준 main `93ea258b`(health 시험 blob `621f6dea` = 5bf2dd2b).
- **봉인 선행:** seal 기록(hash·시각)이 없어 mtime·진술로만 판단(관찰 — 다음 단위부터 seal 파일 권고).
- **행 의미 유지:** F4(사건으로 persisted 4까지, "6 s 안 4"는 STRICT, MW1·FU1·FU2 죽음), L5(sleep → 사건, MO2 죽음), L2(기다림 예산, MT2 죽음), F8(구조 단언이 MW2를 잡음), F11(구조 단언이 MW3를 잡음), O2(판독상 의미 있음, 실행 증거 없음 — RF-01), 나머지 22곳 ≤ 8 s → 15 s(조건 기다림).
- **G08-FIX1-10:** `HealthThreadGate`가 health thread의 `_checkpoint_health` 입구만 막고 제어 thread는 통과. 느린 쓰기 모형 BASE 4 failed / 후보 4 passed, FU3 죽음. 틈은 RF-02.
- **변이:** 19 KILLED + MJ1(R1 규칙 KILLED, 엄격 INVALID — 보고서가 밝힘). MO2·MO2-base는 R1 행 목록만 돌아 O2 없음.
- **느린 모형(작성자 로그):** BASE SL 0.7/1.0 실패, 후보 최종 SL 0·0.7·1.0·CRLF 47/47, byte budget BASE 4 failed / 후보 4 passed, track_health CRLF 383, 직접 쓰기 여섯 모듈 + census 1166.
- **TPOST r2 겹침:** BASE `621f6dea` 위 FU-F4 + TPOST r2 `git merge-file` 충돌 0, ruff·ast 통과(`d5edd70c`). 기계적 rebase로 충분, 합친 파일로 TPOST 행·R1 모듈 재실행 필요.
- **실행(93ea258b + 후보 LF, 출처 단언):** R1 모듈 47 passed(299.7 s, commit 8.17 GB), track_health 383 passed(47.8 s, 7.91 GB).

| ID | 심각도 | 요지 |
|---|---|---|
| RF-01 | S3 | O2 구조 단언이 MO2를 잡는다는 표의 주장은 로그로 확인되지 않음(MO2 실행 대상에 O2 없음) — MO2 × O2(STRICT 꺼짐) 한 줄 실행, 표를 실제 실행 행으로 |
| RF-02 | S3 | `HealthThreadGate`는 `_checkpoint_health`만 셈: 실패한 시도 뒤 `_defer_health` → `defer_capture_health` marker 쓰기가 문이 닫힌 동안 지나갈 수 있어 같은 CAS 거부가 드물게 재발 — `_defer_health`도 같은 `_active`·parking으로 감싸거나 한 시도를 한 창으로, FU3 모양 행 하나 추가 |
| RF-03 | S3 | T1 docstring("0.5 s 안에 끝남, 5 s 안에 join")과 단언(둘 다 15 s, STRICT 없음)이 어긋남 — Q1대로 STRICT로 옮기거나 docstring·분류를 "기다림 예산"으로 |

## 비작성자 재확인 r2(같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `hct.log` `719d65dc`다.

# DEF-G15-R1-FU-F4 r2 재확인(r1 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- RF-02 닫힘: 문이 health thread의 `_checkpoint_health`·`_defer_health`를 모두 감싸고 바깥 호출 하나가 한 창, 창 사이에 문이 닫히면 `_defer_health`는 `_enter`에서 기다려 문 안 marker 쓰기 0. 새 행 GATE-01이 순서를 결정적으로 만들고 FU4(r1 문)·FU3(막지 않음)이 이 행에서 죽음.
- G2 판단: 변이에서 G2가 경쟁에 따라 갈린다는 p8 지적이 맞고(spy가 실제 쓰기 전에 알림), 결정적 단언은 G1. 봉인 G2 칸은 예측이었고 사후 기록 P-1로 남음. r2 문에서는 G1·G2 모두 결정적 통과.
- RF-03 닫힘(T1 0.5 s·5 s는 STRICT, 기본은 `late == []`·15 s, 변이 MT1S는 기본 통과·STRICT에서 죽음), RF-01 닫힘(MO2 × O2 `(False, True)` KILLED, 표를 실제 행으로).
- 봉인: `seal.txt` sha `dff94172` = 추록, 16:33:55Z, 후보는 그 뒤.
- r1 → r2 diff는 T1 한 함수와 track_health의 문·새 행·import뿐. 보고서의 "+96 −18"은 실제 +105 −18(셈만 틀림).
- 실행(93ea258b + r2 두 파일 LF, 출처 단언, commit 4.52 GB): R1 모듈 47 passed(299.9 s).
