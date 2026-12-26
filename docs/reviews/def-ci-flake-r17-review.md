# DEF-CI-FLAKE-R17 검토 기록

- 단위: c95dab89(GF-14) core 3.11에서 실패한 두 시험이 GF-14와 무관한 flake로 판정된 뒤(decision-ci-flake-r17) 시험만 고친다. 제품 bytes 0. 작성 rcy-claude-pb, 공개 root rcy-claude04.
- R1-L5 `test_a_stop_timeout_during_a_health_commit_leaves_the_writer_ack_pending`: 3.11 monotonic 15.6 ms 틱에서 `at >= mark`가 지연되기 전 COMMIT을 잡던 결함을, COMMIT이 sleep 직전에 기록한 pause 값으로 판정하도록 바꿨다(3.11 시계 모형: 후보 20/20 통과, 기존 8/10 실패). docstring의 변이 표기를 MO2로 고쳤다.
- G17 `await_condition` 기본 대기 예산 5 → 15 s(FU-F4 규칙: 대기 예산이지 시험 대상 지연 상한이 아님). 통과하는 실행의 시간은 같다.
- 알려진 위험: `test_append_fencing.py`의 고정 `assert ev.wait(5)` 양성 대기 열 곳은 바꾸지 않았다. 다음에 같은 runner 정체로 실패하면 열 곳을 함께 15 s로 바꾼다.
- 실행: 두 모듈 LF·CRLF 통과(작성자), LF 통과(검토자: fencing 185, health 53). 변이 MT4는 R1-T4, MO2는 R1-L5가 죽인다.
- 부모: `b3178bfd`(CI-SHARDS). 두 시험 파일은 `f8a73fdf`와 부모에서 같은 blob 위에 얹힌다.
- 미검증: 실제 Python 3.11 runner 실행은 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r17.json` `229929f037a95e70`
  - `build/ci-evidence/c95dab89-311.log` `23c2f8f5742b14a9`
  - `build/def-ci-flake-r17/report.md` `a56194195dcd0d2d`
  - `build/def-ci-flake-r17/seal.txt` `6e2e99a4dea686d6`
  - `build/def-ci-flake-r17/sha256.txt` `6d2e3f1cf182abef`
  - 공개 `tests/integration/test_append_fencing.py` `f9b9aa0938df31a5`
  - 공개 `tests/integration/test_health_checkpoint_thread.py` `f204c36352661505`

## 경우의 수(작성자 rcy-claude-pb, 봉인) 원문

# DEF-CI-FLAKE-R17 경우의 수(코드 전 봉인, rcy-claude-pb, root 배정 r441)

- **기준:** main `f8a73fdfe045d60a852dc62f0ec513b35b93f2f7`. 시험만 바꾸고 제품은 0이다.
- **근거:**
  - 판정 `build/orchestrator-resource/decision-ci-flake-r17.json`
  - 분석 `build/ci-flake-r17/report.md` `81f76e20fca85067`
  - 분석자 변형 `build/ci-flake-r17/tools/test_health_checkpoint_thread_r17v.py`
- **바뀌는 파일:** `tests/integration/test_health_checkpoint_thread.py`, `tests/integration/test_append_fencing.py`

## 1. 바꾸는 것

- **C1(R1-L5 `test_a_stop_timeout_during_a_health_commit_leaves_the_writer_ack_pending`):**
  - `CommitSeam`에 `pauses`를 둔다. health COMMIT마다 읽은 pause 값을 적고, 적는 때는 pause를 읽은 직후·sleep 전이다.
  - 사건 판정을 `any(at >= mark for at in r.seam.begins)`에서 `any(p == 3.0 for p in r.seam.pauses)`로 바꾼다.
  - 이 행의 FU-F4 주석은 R17 설명으로 바꾼다.
  - `begins`는 남긴다. 다른 행은 읽지 않으므로 기록만 남는다(분석자 변형과 같다, 검토 요청).
- **C2(`test_append_fencing.py`의 `await_condition`):**
  - 기본 `deadline` 5를 15로 바꾼다(FU-F4 규칙: 조건을 기다리는 수치는 대기 예산이고, 시험 대상 지연의 상한이 아니다).
  - 기본값을 쓰는 호출은 4곳이다(L 행 2, F1 행 2). `deadline=10`을 명시한 4곳은 그대로다.
  - 같은 모듈의 다른 고정 대기(`wait(5)` 10곳)는 범위 밖이다. 관찰로만 적는다.

## 2. C1 분할: 판정이 보는 health COMMIT 하나

`commit()`이 하는 순서는 정해져 있다.

1. `began` 기록
2. `begins`에 추가
3. hold
4. pause 읽기
5. (새) `pauses`에 추가
6. sleep

시험 쪽에서는 `r.delay = 3.0`을 대입한 뒤 `mark`를 기록한다. 축은 다음 둘이다.

- **X:** 읽은 pause가 0.0인가(대입 전에 읽음), 3.0인가(대입 뒤에 읽음)
- **Y:** `began`이 `mark`보다 이른가(<), 같은가(==, 3.11의 15.6 ms 틱에서 같은 틱), 늦은가(>)

| 칸 | X | Y | 실제 지연 | 옛 판정(`began >= mark`) | 새 판정(`p == 3.0`) |
|---|---|---|---|---|---|
| C1-a | 0.0 | < | 없음 | 거부(맞음) | 거부(맞음) |
| C1-b | 0.0 | == | 없음 | **받아들임(틀림, CI 실패의 원인)** | 거부(맞음) |
| C1-c | 3.0 | < | 3 s | 거부(이 COMMIT을 놓친다. 다음 COMMIT은 3 s 뒤에 시작해 3.0을 읽으므로 느려질 뿐이다) | 받아들임(맞음) |
| C1-d | 3.0 | == | 3 s | 받아들임 | 받아들임 |
| C1-e | 3.0 | > | 3 s | 받아들임 | 받아들임 |
| (0.0, >) | — | — | — | 도달 불가: `began > mark`면 pause 읽기가 대입보다 뒤다 | — |

- **분모:** 6칸 가운데 도달할 수 있는 칸은 5칸이다.
- **새 판정의 정의:** 판정이 참 ⇔ 3.0을 읽은 COMMIT이 있음 ⇔ 그 COMMIT은 지금 sleep 3 s 안에 있다(추가가 sleep보다 먼저다).
- **남은 sleep:** 3.0 s에서 (poll 5 ms + 일정 지연)을 뺀 값이다. `stop(timeout=0.5)`은 그 창 안에서 시간 초과한다.
- **다른 3.0이 없음:** R1-L5는 `delays`(한 번만 쓰는 목록)를 쓰지 않는다. rig는 0.0으로 시작하고 teardown에서 0.0으로 되돌린다. 대입 전의 pause 값은 모두 0.0이다. 3.0은 대입한 float 그대로라 같음 비교가 정확하다.
- **oracle:** 위 순서의 코드 판독과 아래 행

| 행 | 내용 | 기대 |
|---|---|---|
| K-1 | 후보 R1-L5를 분석자 3.11 모형(`run_one.py --model q311`)으로 20회 | 20/20 통과 |
| K-2 | 후보 모듈 전체, 실제 시계, LF와 CRLF 각 1회 | 통과 |
| K-3(대조) | BASE(`f8a73fdf`, 옛 판정) R1-L5를 q311 모형으로 10회 | 실패 ≥ 1. 모형이 내 환경에서도 C1-b를 만든다는 대조다. 분석자는 17/20이었다. 0/10이면 K-1의 근거가 약하다고 보고한다 |

## 3. C2 분할: 조건이 참이 되는 시각 t(기본 deadline 호출 4곳)

| 칸 | t | 옛(5 s) | 새(15 s) |
|---|---|---|---|
| C2-a | t < 5 s | t 직후 첫 poll(1 ms)에 반환 | 같음(통과 실행 시간은 바뀌지 않음) |
| C2-b | 5 s ≤ t < 15 s | 실패(CI runner 정체, 판정된 flake) | 통과 |
| C2-c | t ≥ 15 s 또는 영영 아님 | 5 s에 실패 | 15 s에 같은 메시지로 실패(실패 지연만 늘어남) |

- `deadline=10`을 명시한 4곳은 바뀌지 않는다.
- **oracle:**
  - 코드 판독: 조건이 참이면 바로 반환하고, deadline은 실패 시각만 정한다.
  - 후보 모듈의 LF·CRLF 통과
  - BASE와 후보의 모듈 통과 시간 비교(관찰. 단언하지 않는다)
- **로컬에서 만들 수 없는 것:** C2-b(분석자 0/60). 판독으로만 닫는다.
- 기본값을 5로 되돌리는 변이를 잡을 로컬 행이 없다는 것도 그대로 적는다.

## 4. 변이

- **MT4(제품 변이, `build/def-g15-r1/mutants/MT4.json`):**
  - 봉인 행 R1-T4(`test_the_health_capture_ack_waits_for_the_health_thread`)가 후보 tree에서 실패해야 한다(KILLED).
  - 같은 변이 아래 R1-L5의 결과도 적는다. AD-37은 "L5는 MT4를 가를 수 없다(sealer join이 먼저 시간 초과)"라고 했으므로 통과를 예상한다.
  - 실행: 한 모듈의 두 node를 pytest 하나로 돌린다(짧은 단일 모듈 실행).
- **TM-0(C1 되돌림):** K-3 대조가 이것이다.

## 5. 실행 규칙

- **scratch:** `git archive f8a73fdf` = BASE, 후보 = BASE + 두 파일. CRLF 사본은 바이트 변환으로 만든다.
- **자원:** 한 번에 pytest 하나. 시작마다 커밋 여유를 확인한다(3 GB 이상에서 시작, 2 GB 미만이면 보류).
- 분석자 폴더(`build/ci-flake-r17/`)에는 쓰지 않는다. `run_one.py`는 경로 인자로만 실행한다(내 반복기).
- **정적:** 두 파일의 ruff check와 `ruff format --check`

## 작성자 사후 기록(impl-post) 원문

# DEF-CI-FLAKE-R17 봉인 뒤 기록(rcy-claude-pb, root 배정 r441)

- **봉인:** `case-space.md` `db5c03cf06652e8c`, 2026-12-26T21:18:33Z, 코드 전(`seal.txt`). 이 문서는 봉인 뒤 사실만 적는다.

## 1. 봉인 글과 다르게 한 것

- **`mark = time.monotonic()` 지움:** 분석자 변형은 판정만 바꾸고 `mark` 대입을 남겼다. 그대로 두면 쓰이지 않는 지역 변수라 ruff F841이 나고, CI static job이 실패한다. 그래서 대입을 지우고 주석을 "설정한 시계 틱"으로 고쳐 썼다. 판정 의미는 봉인 §2 그대로다.
- 나머지(`pauses` 기록 위치, 판정식 `p == 3.0`, `begins` 남김, `await_condition` 기본 15, 주석)는 봉인 §1 그대로다.

## 2. 후보(main `f8a73fdf` 대비, 시험만)

| 파일 | sha256(앞 16) | 바뀜 |
|---|---|---|
| `tests/integration/test_health_checkpoint_thread.py` | `2344f066a5a2d36e` | `CommitSeam.pauses`(+2줄), commit의 pause 기록(+1), R1-L5 판정과 주석(`mark` 없음) |
| `tests/integration/test_append_fencing.py` | `f9b9aa0938df31a5` | `await_condition(predicate, deadline=15)`와 두 줄 주석 |

- `candidate.diff`를 LF BASE 사본에 적용(`git -c core.autocrlf=false apply`)한 결과가 후보와 바이트가 같다.

## 3. 실행(scratch, `git -c core.autocrlf=false archive f8a73fdf` = BASE, 후보 = BASE + 두 파일; 한 번에 pytest 하나, 시작마다 커밋 여유)

| 행 | 실행 | 시작 때 여유 | 결과 |
|---|---|---|---|
| K-2 | 후보 `test_health_checkpoint_thread.py` LF | 5.32 GB | 53 passed, 316 s |
| K-2 | 후보 같은 모듈 CRLF 사본(CR 1,835 = 줄 수) | 5.34 GB | 53 passed, 315 s |
| C2 | 후보 `test_append_fencing.py` LF | 5.29 GB | 185 passed, 57.1 s |
| C2 | 후보 같은 모듈 CRLF | 5.73 GB | 185 passed, 57.7 s |
| C2 관찰 | **BASE** `test_append_fencing.py` LF | 5.35 GB | 185 passed, 55.7 s(후보와 1.4 s 차, 실행 간 흔들림 범위. 단언하지 않음) |
| **K-1** | 후보 R1-L5, 분석자 `run_one.py --model q311`, 20회 | 5.43 GB 이상(매회) | **20/20 통과**(각 5.7~5.9 s, recoryn은 후보 tree에서 import) |
| **K-3 대조** | BASE R1-L5, q311 모형, 10회 | 5.04 GB 이상(매회) | **8/10 실패**, 모두 `DID NOT RAISE RecordingError`(분석자 17/20과 같은 계열). 모형이 이 환경에서도 C1-b를 만든다 |
| **MT4** | 후보 + `build/def-g15-r1/mutants/MT4.json`, R1-T4와 R1-L5 두 node(pytest 하나) | 5.44 GB | **R1-T4 실패 → KILLED.** R1-L5는 통과(AD-37 예상대로: MT4에서도 sealer join이 먼저 시간 초과해 `WRITER_ACK_PENDING`) |

- **정적:** 두 파일 ruff check, `ruff format --check` 통과
- **로그:** `runs/`(모듈 로그 첫 줄에 커밋 여유와 tree, 끝 줄에 exit·wall; 모형 반복은 jsonl 한 줄에 한 회)

## 4. 관찰(바꾸지 않음)

- R1-L5 docstring은 `"""R1-L5 (MT4)"""`이다. AD-37 뒤 MT4의 봉인 행은 R1-T4이고, 위 MT4 실행도 L5가 MT4를 가르지 못함을 다시 보였다. docstring 정정은 이 단위 범위 밖이라 root 판단으로 넘긴다.
- `CommitSeam.begins`는 이제 아무 행도 읽지 않는다(기록만). 분석자 변형과 같이 남겼다(봉인 §1, 검토 요청).
- `test_append_fencing.py`의 다른 고정 대기 `wait(5)` 10곳은 범위 밖이다. C2-b와 같은 runner 정체에 걸릴 수 있는 대기 예산이다.
- C2-b(5~15 s 정체)는 로컬에서 만들 수 없다. 기본값을 5로 되돌리는 변이를 잡을 로컬 행도 없다. 판독으로만 닫는다(봉인 §3).

## 추록 r446(작성자) 원문

# DEF-CI-FLAKE-R17 추록 r446(검토 중 반영, rcy-claude-pb)

root 판정 r446에 따라 두 가지를 정했다. 앞의 `report.md` `a5619419`와 `impl-post.md`는 그대로 두고, 바뀐 것은 여기에만 적는다.

## 1. R1-L5 docstring 정정(이 단위에서 고침)

- **바뀜:** `"""R1-L5 (MT4)"""`를 `"""R1-L5 (MO2, AD-37)"""`로 바꿨다(한 줄).
- **근거:**
  - `build/def-g15-r1/mutants/MO2.json`의 봉인 행 첫 줄이 R1-L5다.
  - MT4의 봉인 행은 R1-T4뿐이다(AD-37: L5는 MT4를 가르지 못함).
  - 이 단위의 MT4 실행에서도 L5는 통과하고 T4가 실패했다.
- **새 판정식에서도 MO2를 잡는지:** 후보에 MO2를 적용하고 R1-L5만 한 번 돌렸다. 시작 때 커밋 여유는 4.79 GB였고, 결과는 `DID NOT RAISE RecordingError`로 **실패, 곧 KILLED**다(`runs/mo2-l5-cand.log`).
- **집계에서 뺀 실행:** 그 직전 한 번은 실행기에 상대 로그 경로를 넘겨 basetemp가 변이 tree 안으로 풀렸고, setup error로 끝났다(시작 때 4.32 GB). 시험 결과가 아니라 실행기 설정 오류라 집계에서 뺐다. 실행기는 로그 경로를 절대 경로로 바꾸게 고쳤다(`tools/r17.py` `module`).

| 파일 | 전 | 후 |
|---|---|---|
| `candidate/tests/integration/test_health_checkpoint_thread.py` | `2344f066a5a2d36e` | **`f204c36352661505`** |
| `candidate/tests/integration/test_append_fencing.py` | `f9b9aa0938df31a5` | 그대로 |
| `candidate.diff` | `f96749b7a00a7e7b` | **`0a392a0595b2dc68`** |

- LF `f8a73fdf`에 새 diff를 적용하면 두 파일 모두 후보와 바이트가 같다.
- 정적 검사(ruff check, `ruff format --check`)는 통과했다.
- 모듈 전체는 다시 돌리지 않았다. docstring 한 줄만 바뀌었기 때문이다.

## 2. `test_append_fencing.py`의 고정 `wait(5)` 10곳

- **처리:** 알려진 위험으로 기록만 한다. 이 단위에서는 바꾸지 않는다(판정 r446).
- **위험:** CI runner가 5 s 넘게 멈추면 C2-b와 같은 flake가 될 수 있는 대기 예산이다.

## CI 실패 분류 ci-flake-r17(root 하위 분석자, root 저장 사본, 요약)

# ci-flake-r17 분류 — c95dab89 (GF-14) core 3.11, 2 failed / 33,597 passed

> root 저장 메모: 하위 분석자(CLOCK-STEP 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·수치는 반환 본문 그대로다. 증거는 같은 폴더의 `tools/run_one.py` `64a5d31b`, `tools/repeat.py` `54015474`, `tools/test_health_checkpoint_thread_r17v.py` `8925d868`, `runs/*.jsonl`이다.

- **실패 1** `test_append_fencing.py::test_transient_sealed_reads_keep_recording_and_every_accepted_byte[G17-F1-IO-payload]`: FLAKE — CI runner가 5 s 대기 예산 안에 sealer의 첫 readback open에 닿지 못함. GF-14 코드는 이 경로 밖(active_store_root는 Library.__init__에서만, 계측 구간 전), 3.11 시계와 무관, 로컬 두 tree 실제 시계 0/40·3.11 모형 0/20, CI 선례 없음. 제안: await_condition 기본 deadline 5 → 15 s(FU-F4 규칙).
- **실패 2** `test_health_checkpoint_thread.py::test_a_stop_timeout_during_a_health_commit_leaves_the_writer_ack_pending`(R1-L5): FLAKE, 3.11 시계 양자화로 생긴 시험 결함(FU-F4 `13d92aa`의 `at >= mark` 비교) — 15.6 ms 틱에서 지연 전 COMMIT의 `began`이 `mark`와 같아져 지연되지 않은 COMMIT을 잡음. 3.11 모형에서 c95dab89 15/20·f8a73fdf 17/20 실패(같은 비율 → GF-14 무관), 실제 3.13 시계 0/40. 수정 변형(COMMIT이 읽은 pause 기록으로 판정)은 3.11 모형 20/20·실제 10/10 통과.
- 두 시험 파일·chunks.py·recording.py는 f8a73fdf와 c95dab89에서 sha가 같음. r13~r16에 같은 시험·기제 없음(r16과 기제 계열 같음).

## 비작성자 검토(root 하위 검토자 작성 원문, ACCEPTABLE S3 0)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — DEF-CI-FLAKE-R17(pB, build/def-ci-flake-r17/, report a5619419 + 추록 r446) 비작성자 검토(root 하위 검토자, D06, 최종 승인 아님)

산출(이 폴더): check_diff.py·.out, tools/(runner.py, run.sh), tree/(git archive f8a73fdf LF + 후보 2파일), runs/(fencing-lf.log·.xml, hct-lf.log·.xml)

0. 묶음과 순서
- 검토 중에 묶음이 바뀌었다. 06:41 KST에 r446 추록이 들어와 R1-L5 docstring을 고쳤다. 이 검토는 바뀐 뒤의 묶음을 대상으로 한다.
  - candidate.diff 0a392a05
  - test_health_checkpoint_thread.py f204c363
  - test_append_fencing.py f9b9aa09
- sha256.txt는 다시 확인해 모두 맞다.
- candidate.diff를 f8a73fdf에 적용한 결과가 두 파일과 바이트가 같다. 문맥은 모두 맞고, CR은 0이며, 시험 파일 둘만 바꾼다.
- 봉인이 코드보다 먼저다.
  - 배정 r441 21:15:55Z → 봉인 21:18:33Z(case-space db5c03cf, 직접 계산, 파일 시각 같음) → 첫 모듈 실행 시작 약 21:20Z(lf-health 316 s, 끝 21:25:22Z).
  - 봉인과 다른 것은 'mark 대입 지움' 하나다. 그대로 두면 쓰이지 않는 지역 변수라 ruff F(F841)가 static job을 깨뜨린다. impl-post에 기록되어 있고 판정 의미는 같다.

1. R1-L5 oracle(약해지지 않음, 더 강해짐)
- commit()에서 health COMMIT의 순서: began → begins 추가 → hold → pause 읽기 → pauses 추가(새) → sleep(pause).
- pauses는 Rig마다 새 CommitSeam의 목록이다(189행, teardown에서 SEAMS.clear). 그래서 R1-L5 rig에서 'r.delay = 3.0'(seam.delay setter, 224행) 전의 pause는 모두 0.0이다. delays 목록은 이 행에서 쓰지 않는다.
- 따라서 'any(p == 3.0)'이 참이면, 3.0을 읽은 COMMIT이 sleep 직전이거나 sleep 안에 있다는 뜻이다. 'a delayed COMMIT is in progress'를 그대로 증명한다.
- 옛 판정과의 비교:
  - 옛 판정 'began ≥ mark'는 15.6 ms 틱에서 0.0을 읽은 COMMIT(C1-b)도 받아들였다.
  - 새 판정은 pause를 읽은 뒤에야 참이 되므로, 옛 판정이 맞게 받아들이던 칸(C1-d/e)보다 시점이 같거나 늦다. stop(timeout=0.5)의 창은 남은 sleep 약 3 s 안이다.
  - until 뒤의 단언(WRITER_ACK_PENDING, finish_capture_health 0)은 바뀌지 않았다.
- 3.11 모형 기록(k1/k3 jsonl 직접 집계): 후보 20/20 exit 0, BASE 10 중 8 exit 1(모두 DID NOT RAISE). 모형은 q311 하나이고, recoryn은 각 tree에서 왔고, 커밋 여유는 최소 5.43 GB와 5.04 GB였다.

2. 변이
- MT4.json의 봉인 행은 R1-T4 하나다. mt4-cand.log에서 T4가 실패하고 L5가 통과한다(AD-37).
- MO2.json의 봉인 행 첫 줄이 R1-L5다. mo2-l5-cand.log에서 새 판정식의 L5가 DID NOT RAISE로 실패한다. 곧 MO2는 KILLED다.
  - 새 판정식에서는 0.0을 읽은 COMMIT이 참을 만들 수 없다. 그래서 이 실패는 C1-b flake가 아니라 변이 효과다.
- 그래서 docstring '(MO2, AD-37)'이 맞다. 저장소 안에서 R1-L5를 참조하는 다른 곳은 없다(git grep f8a73fdf).
- C2(await_condition 기본값 5 → 15)를 5로 되돌리는 변이는 로컬 행으로 잡을 수 없다. 봉인 §3이 이를 판독으로 닫는다고 적었고, 그것이 맞다.

3. await_condition(대기 예산만 바뀜)
- 함수는 조건이 참이 되는 첫 poll(1 ms)에 바로 돌아간다. deadline은 실패하는 시각만 정한다.
- 기본값을 쓰는 호출은 4곳(306, 319, 1016, 1017행)이고, 모두 조건이 참이 되기를 기다리는 양성 대기다. 음성 단언(조건이 오지 않음을 증명하는 대기)은 없다.
- deadline=10을 명시한 4곳은 그대로다.
- 통과 시간: 내 실행 56.07 s, pB BASE 55.72 s와 후보 57.1 s. 사실상 같다.

4. 실행(LF, 한 번씩, 시작마다 커밋 여유 확인, tree 안 recoryn)
- test_append_fencing.py: 185 passed in 56.07 s(시작 때 4.68 GB, inside_tree=True)
- test_health_checkpoint_thread.py(최종 후보 f204c363, docstring 정정 포함): 53 passed in 313.90 s(시작 때 4.42 GB, inside_tree=True). pB의 LF·CRLF 실행(316·315 s)은 docstring 정정 전 bytes였는데, 이 실행이 최종 bytes를 덮는다.

5. pB의 두 질문에 대한 root 입장: 동의한다
- docstring: 이 단위에서 고쳤다(r446). 'MO2, AD-37'은 변이 파일과 실행 기록에 맞는다.
- wait(5) 10곳(후보 줄 304, 394, 425, 695, 767, 797, 822, 933, 1130, 1346): 모두 'assert <event>.wait(5)' 꼴의 양성 대기 예산이다.
  - 이 단위에서 바꾸지 않고 알려진 위험으로 두는 데 동의한다. 판정된 flake는 G17-F1 하나이고, 범위를 좁게 두는 편이 맞다.
  - 제안(비차단): 위험 기록에 위 줄 목록을 적고, '다음에 이 중 하나가 runner 정체로 실패하면 열 곳을 한 단위에서 같은 규칙(15 s)으로 바꾼다'는 조건을 함께 둔다. 지금 r446 추록에는 줄 목록이 없다.
- 관찰: CommitSeam.begins는 이제 어느 행도 읽지 않는 기록이다. 분석자 변형과 같고 해는 없다.

6. 운영
- 쓰기는 이 폴더뿐이다. 분석자 폴더와 pB 폴더는 읽기만 했다. 네트워크, Git 쓰기, 재귀 grep은 0이다.
