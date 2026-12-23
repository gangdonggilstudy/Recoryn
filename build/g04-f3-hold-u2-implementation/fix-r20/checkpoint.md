# CHECKPOINT — FIX-R20(root 판정 decision-r20 `22d25708…`) / rcy-claude-pa(w5:pA), 작성자

**갱신 1(착수).**

- **판정:**
  - (1) (A)를 수용한다. pB가 safety §7을 다시 판정한다.
  - (2) (P)를 채택한다. 검증된 index가 같은 세대에서 현재이면 fresh prefetch를 생략한다. 낡거나 교체된 index는 전체 검증을 거친다는 안전 논증과 행이 필요하다.
  - (3) depth-4를 4 node로 분할한다(같은 2,401 trace, 서로 겹치지 않고 빠짐없이). spec은 24파일이 된다.
  - (4) lane 빠른 경로는 보류한다.
- **HEAVY:** R20 구현 뒤 실행한다. 대상은 BASE·R19·R20이고, CI처럼 coverage branch, subprocess patch, worker 4로 LF 순차 1회씩 돌린다.
- **R19 gate:** `f94c67fc…`(원격 CI 실측은 root 소관)
- **기반:**
  - R19 후보 19파일에 ddbb909의 `tests/property/test_pending_deletion_case_space.py`를 더했다(20 code + 4 docs = 24).
  - `base-r19-hashes.txt`
- **도구:** fix-r19에서 복사했다.

**갱신 2: (P)·분할 구현과 행.**

- **(P) 구현(`library.py`):**
  - `_health_verified`, `_verified_health_index()`
  - 사전 검증 생략 판단(root 안)
  - 결정 시점 재확인과 세션 세대 비교
  - 수락 뒤 기억
- **분할:** `tests/property/test_pending_deletion_case_space.py`
  - `DEPTH4_SHARDS = 4`, `trace_indexes()`, shard ID 4개
  - `test_depth4_shards_partition_the_depth`
- **행:**
  - R20 P1~P8을 실행했다. 실행 뒤 정정 2건(준비 단계의 authority 재검증, P2 결과)은 case-space §9에 적었다.
  - 분할 census를 넣었다.
  - R19 행 6개와 함께 16/16이다.
- **case-space §9:** 시험 초안 뒤, 실행 전에 썼다(순서 위반을 사실대로 기록).
- **변이 10:** CONTROL 9/9. KILLED 9, SURVIVED 1(MR20-P4 epoch 조건, 동치 근거는 `mutants/results-r20.json`).
- **run_nodes:** 24파일 overlay로 고쳤다. heredoc CR 바이트 오류가 1회 났고 바이트 교정으로 고쳤다.

**갱신 3: 관련 모듈 게이트 완료와 HEAVY 시작.**

- **관련 모듈 A~E LF·CRLF:** 2,768/2,768. property 가벼운 node(depth-0~2, 분모, 분할)는 5/5다.
- **정적 3종:** 통과
- **결정적 지표(trace당):**

| tree | stat | 본문 읽기 | 줄 사건 |
|---|---:|---:|---:|
| BASE | 4,245 | 1.5 | 44.1k |
| R19 | 5,359 | 8.0 | 91.5k |
| R20 | 5,007 | 2.5 | 88.7k |

- **슬롯:** p8의 G-P12c r2 HEAVY 완료를 확인했다(`build/g-p12c/r2/report.md` 14:48, "HEAVY 완료").
- **HEAVY 시작:** 15:2x. L34는 RAM 16.1 GB, 커밋 11.9 GB다. 순서는 BASE → R19(gate f94c67f, fix-r19 후보와 19/19 일치) → R20이다. 실행기는 `tools/heavy_depth4.py`이고, `--cov --cov-branch`, `PYTHON_CPU_COUNT=4`, LF로 돌린다.

**갱신 4: HEAVY 완료, REVIEW_READY.**

| tree | 결과 |
|---|---|
| BASE | node 138.8 s |
| R19 | node 190.7 s |
| R20 | shard 47.3~48.8 s, 합계 191.3 s |

- 모두 PASS, worker 4, coverage 자식 추적 조건이다(`runs/heavy-*`).
- **산출:**
  - spec `e0fa1e19…`(24)
  - safety `b15fb428…`(§8)
  - case-space `b5d59f9e…`(§9)
  - 변이 `mutants/results-r20.json`(9 KILLED, 1 동치)
- **report.md:** 첫 줄 REVIEW_READY
- **TEMP:** 정리했다.
- **다음:** pB r11과 root의 R20 정확 tree CI를 기다린다.
