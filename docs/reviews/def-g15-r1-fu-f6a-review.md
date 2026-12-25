# DEF-G15-R1-FU-F6A 검토 기록

- 단위: R1 시험 행 R1-F6a `test_the_consumer_writes_no_health_sql`의 흔들림(판정 decision-ci-flake-r15와 추록)을 고친 시험 단위다. 제품 bytes 0. 작성 rcy-claude-p8, 공개 root rcy-claude04.
- 결함: `9f751236` CI 3.11에서 `AssertionError: (8, 5)`. 원인은 시험 oracle의 셈 가정이다. R1 계약 I5(b)의 '경합 대체 시도당 1 이하'를 수로 옮겼는데, U2 write_fence는 블록마다 대체할 수 있어 느린 runner에서 한 시도에 대체가 여럿 생긴다. 제품의 consumer는 health SQL을 쓰지 않는다.
- 고침: 기본 실행은 구조 규칙을 단언한다(G1 consumer health SQL 0, G2 consumer 비건강 transaction은 모두 같은 thread의 `_read_target_snapshot` 구간 안, G3 대체는 첫 health 시도보다 먼저 시작하지 않음). 수 상한은 `STRICT_TIMING`으로 옮겼다.
- 실행: 작성자 root 보유 모형 10·15 ms에서 후보 기본 통과·STRICT 실패·BASE 실패, 변이 MT1·MI1·MF6a가 G1·G2·G3에서 죽음, R1 모듈 LF·CRLF 47/47. 검토자 3c9440a4 + 후보 47 passed.
- 부모: `f9f99cf5`. `3c9440a4`와 부모 사이 commit(f9f99cf5)은 이 시험 파일을 바꾸지 않는다.
- 미검증: 이 정확 tree의 전체 suite와 Python 3.11 실행은 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r15.json` `5528d1e296aa9353`
  - `build/orchestrator-resource/decision-ci-flake-r15-addendum.json` `6578139469f890e0`
  - `build/def-g15-r1-fu-f4/triage-r15/report.md` `80bd6c80f407446c`
  - `build/def-g15-r1-fu-f6a/report.md` `9a0a872d7aabb17d`
  - `build/def-g15-r1-fu-f6a/seal.txt` `af29f94b2a6264c2`
  - `build/def-g15-r1-fu-f6a/sha256.txt` `38d097349b857f74`
  - `build/ci-evidence/9f751236-311.log` `ebf04d86bcf9c8c1`
  - 공개 `tests/integration/test_health_checkpoint_thread.py` `4dd01ae42ea05e01`

## 경우의 수(작성자, seal.txt 17:33:07Z) 원문

**DEF-G15-R1-FU-F6A 경우의 수(코드보다 먼저, rcy-claude-p8, root 배정 r394).**
- 근거: 판정 `build/orchestrator-resource/decision-ci-flake-r15-addendum.json`(I5(b)의 수 형태는 성립하지 않음. "consumer 비건강 SQL은 target 대체 snapshot뿐, 각각 health 시도 시작 뒤"로 읽음), 분석 `build/def-g15-r1-fu-f4/triage-r15/report.md` `80bd6c80f407446c`
- 기준: 사슬 맨 위 `3c9440a4`. `tests/integration/test_health_checkpoint_thread.py`는 blob `5fe179d2`(LF sha256 `6c90c079fade3b6c`)로 FU-F4 r2 판과 같다.
- **바꾸는 것:** 그 파일의 `test_the_consumer_writes_no_health_sql`(R1-F6a) 한 함수뿐이다. 제품 0, 다른 시험 0이다. R1 계약 메모의 I5(b) 읽기는 root 기록이다.
- `seal.txt`(sha256·UTC 시각)로 봉인한다. 뒤 변경은 새 추록으로 한다.

# 1. 성질과 분할

- **관측 대상:** 녹음 중(`start` → `produce(6.0)` → `stop`) consumer thread(`recoryn-writer-`)가 commit한 SQL transaction. R1 seam `SeamConnection`이 commit과 autocommit 문장을 `(thread, health, at)`로 센다.
- **consumer SQL의 분할(`3c9440a4` 판독):**

| # | 출처 | 허용 |
|---|---|---|
| P1 | health SQL(capture_health 쓰기) | **0**(R1 I5, 변이 MT1) |
| P2 | U2 target 대체: `write_fence`가 RAM 검사 3번/10 ms 실패 뒤 `_append_target_check` 또는 writer intent 관측의 `_target_writer_intent`가 부르는 `Library._read_target_snapshot`(읽기 전용 committed snapshot 하나) | **허용**. 수는 경합하는 root 보유 시간에 비례 |
| P3 | 그 밖(예: `_append_check`의 색인 hot path가 낡아 `owner.borrow("R")` 읽기를 블록마다 함) | **0**(변이 MI1) |

- **경합의 출처:** 녹음 창 안 root 보유자는 health thread다. stop 중에는 제어 thread도 있다. 창 안 첫 health 시도 전에는 경합이 없다(첫 시도는 start 약 1 s 뒤, `_HEALTH_PERIOD`).

# 2. 행(F6a 한 함수, node 1)

- **계측(시험 안, 제품 변경 0):** `r.patch.setattr(r.library, "_read_target_snapshot", wrapper)`. wrapper는 호출마다 `(thread, 시작, 끝)`을 기록한다(try/finally). 인스턴스 속성으로 찾으므로 두 호출부 모두 지난다.
- **단언(기본 실행):**

| ID | 단언 | 범위 | 잡는 것 |
|---|---|---|---|
| G1 | consumer health transaction 0 | produce 창 | MT1(그대로) |
| G2 | consumer의 비건강 transaction마다, 같은 consumer thread의 target snapshot 호출 구간 `[시작, 끝]` 안에 그 commit 시각이 있다(바깥 0) | start부터 stop 반환까지 전부 | MI1(P3), 그 밖 consumer SQL 경로 |
| G3 | consumer target snapshot마다, 그보다 먼저 시작한 health 시도가 있다(`첫 health 시도 시작 ≤ snapshot 시작`) | 전부 | 경합 없는 대체(새 변이 MF6a) |
| G4 | (그대로) `stop` FINALIZED, `r.common()` | — | — |

- **STRICT_TIMING(`RECORYN_R1_STRICT_TIMING=1`):** G5 `len(창 안 consumer 비건강) ≤ len(창 안 health 시도)`(옛 수 단언, 빠른 host의 특성)
- **기록(늘):** `user_properties` `r1_f6a_counts` = `[창 안 consumer 비건강, 창 안 consumer target 대체, 창 안 health 시도]`
- docstring은 I5(b) 읽기(판정 추록)와 STRICT 분리를 적는다.

# 3. 손 기대

| 실행 | 기본 | STRICT |
|---|---|---|
| 후보, 이 PC | pass(분석의 pause-1~3: 대체 0~3, 모두 P2) | pass일 가능성이 높음(특성, 실패해도 이 단위의 판정 대상 아님. 값 기록) |
| 후보 + root 보유 모형 10·15 ms(triage-r15 `probe_f6a`의 `F6A_HEALTH_ROOT_MS`) | **pass**(G2·G3 성립: 대체는 모두 P2이고 첫 시도 뒤) | **fail**(G5, 분석에서 11 > 4, 12 > 4) |
| 기준(지금 행) + 같은 모형 15 ms | fail(분석 재현, 대조) | — |
| MT1(R1 JSON) | **fail G1** | — |
| MI1(R1 JSON) | **fail G2**(분석: 1,200건이 `_append_check` 경로, snapshot 밖) | — |
| MF6a(새, `_coordination.write_fence`의 `target_only = _target_mode(generation)` → `target_only = True`) | **fail G3**(0 s부터 대체, 첫 health 시도 전) | — |

- MT1·MI1은 R1 변이 JSON(`build/def-g15-r1/mutants/`)을 `3c9440a4` 제품에 정확히 한 번 적용한다. 적용이 안 되면 멈추고 보고한다.

# 4. 실행(단일 모듈·단일 행, 한 번에 하나, 시작마다 커밋 여유 ≥ 3 GB)

- 행 단독: 후보 기본 3회, STRICT 1회, 모형 10·15 ms × {기본, STRICT}, 기준 모형 15 ms 1회, 변이 3
- 모듈 전체: 후보 LF 1, CRLF 1(R1 모듈 47 node, 약 5분씩)
- 정적: ruff check·format, `candidate.diff` 왕복

# 5. 남는 것

- 이 PC 기본 실행으로 CI 3.11 실패를 직접 재현하지 못한다(분석과 같음). 모형으로 보인다.
- 경합이 health 말고 다른 root 보유자에게서 창 안에 생기는 제품 변경이 오면 G3를 다시 본다.

## 비작성자 검토 r1(root 하위 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다.

# DEF-G15-R1-FU-F6A 비작성자 검토 r1(FU-F4·TPOST 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 봉인 선행: `seal.txt` 17:33:07Z sha `b3771235` = `case-space.md`, 후보·생성기는 그 뒤.
- 바뀐 곳은 `test_the_consumer_writes_no_health_sql` 한 함수(2 hunk). G1(consumer health SQL 0) 유지 — consumer가 health SQL을 쓰면 실패(I5(b) 의도). G2: consumer 비건강 transaction은 모두 같은 thread의 `_read_target_snapshot` 구간 안. G3: 대체는 첫 health 시도보다 먼저 시작하지 않음(판정 추록 읽기). 수 상한은 STRICT.
- 작성자 로그: root 보유 모형 10·15 ms에서 후보 기본 통과, 같은 모형 STRICT(G5) 실패, BASE 실패. MT1 → G1, MI1 → G2, MF6a → G3에서 실패. R1 모듈 LF·CRLF 47/47.
- 겹침: F6A × TPOST r3(BASE 3c9440a4), 이어서 WRITER r3(BASE 64af9192) `git merge-file` 충돌 0, 병합본 `18cbcf94` ruff 통과.
- 실행(3c9440a4 + 후보 LF, 출처 단언, commit 4.50 GB): 47 passed(297.7 s), `r1_f6a_counts` `[0, 0, 5]`, 로그 `hct.log` `7fd92459`.
- 관찰: 검토 중 작성자가 보고서를 갱신(`b6e5a6c4` → `9a0a872d`, §2.1·sha256.txt 29개 OK), 후보 bytes `4dd01ae4`는 그대로.
