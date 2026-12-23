**REVIEW_READY — FIX-R20: (P) 관리 사전 검증 재사용과 depth-4 4-node 분할을 구현했고, HEAVY 실측을 마쳤다. 자기 최종 승인 아님.**
- pB recheck r11 범위: R19의 A·E1·W·R-18, R20의 P·분할
- 3.11 판정: R20 정확 tree 원격 CI(root)

# FIX-R20 보고서 — G04-F3-HOLD-U2(decision-r20 `22d25708…`)

- **작성:** rcy-claude-pa(w5:pA)
- **BASE:** main `ddbb909b…`
- **R19 gate:** `f94c67fc…`. 로컬 commit이고, fix-r19 후보 19/19 byte가 일치한다.
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0
- **interpreter:** 이 프로젝트 `.venv` 3.13.1뿐이다.

## 1. 후보(spec `spec-exact24-r20.json` `e0fa1e19…`, 24파일 = 코드 20 + 문서 4)

R19 대비 바뀐 3파일:

| 파일 | R19 LF | R20 LF | 내용 |
|---|---|---|---|
| `src/recoryn/storage/library.py` | `e8a381ca…` | `0c6ad96e…` | (P) `_health_verified`, `_verified_health_index()`, 사전 검증 생략 판단, 결정 시점 재확인, 세션 세대 비교 |
| `tests/unit/test_library_db_lanes.py` | `e661483d…` | `a89cf56c…` | R20 P1~P8 행(`test_management_preflight_reuse`) |
| `tests/property/test_pending_deletion_case_space.py`(새 24번째) | BASE `f22dc8f7…` | `3b572c30…` | depth-4를 4 shard node로 나눴다(`indexes[k::4]`). `test_depth4_shards_partition_the_depth`를 추가했다 |

나머지 17파일은 R19와 byte가 같다. diff는 `diffs/`에 있다.

**문서**
- `safety.md` `b15fb428…`: §8에 (P) 논증, 낡은 index 사건표, 분할, 남는 위험을 적었다.
- `case-space.md` `b5d59f9e…`: §9를 썼다.
  - **순서를 사실대로 밝힌다.** §9는 시험 초안을 쓴 뒤, 실행 전에 썼다. 규칙상 순서(경우의 수 먼저)를 지키지 못했다.
  - **실행 뒤 손 기대를 2건 고쳤고, 경위를 적었다.**
    - 준비 단계에서 authority를 다시 검증한다. mtime 변경이 authority를 무효화하기 때문이다.
    - P2의 결과는 전체 검증 뒤 HISTORY_UNAVAILABLE이다.

## 2. (P) 요지(상세는 safety §8)

**재사용 조건(모두 만족할 때만).** 그 밖에는 기존과 같은 전체 사전 검증을 한다.
- 같은 세대
- 그 뒤 게시 없음
- 같은 index 객체
- 안정된 관측
- stamp가 현재
- 실패 기억 없음
- history 있음, 열림

**결정 시점.** 같은 조건을 다시 보고 이 세션 세대를 비교한다. 아니면 HISTORY_UNAVAILABLE로 fail closed한다.

**행(`G04-HU2-R20-*`, 실제 Library·journal):**

| ID | 상황 | 결과 |
|---|---|---|
| P1 | 현재 index | 재사용(0/0/0), 결과가 fresh와 같다 |
| P2 | stamp 변화 | 전체 검증(1/1/2), authority 무효로 거부 |
| P3 | 세대 증가 | 전체 검증 |
| P4 | 미안정 | 전체 검증 |
| P5 | 실제 index 갱신(다른 게시) | 전체 검증 |
| P6 | index 객체 교체 | 전체 검증 |
| P7 | 판단과 결정 사이 교체 | 거부(0/0/0), 다음 호출은 전체 검증 |
| P8 | 재사용 index의 세션 세대 불일치 | 거부 |

**변이(`mutants/results-r20.json`):** CONTROL 9/9. KILLED 9, SURVIVED 1.
- MR20-P4(epoch 조건 제거)는 동치다. `_published_observation`을 쓰는 모든 지점이 새 index 객체를 만들거나(740·1104·5656행) journal을 써서 stamp를 바꾼다(5227행). epoch 조건은 다중 방어로 남겼다.
- MR20-S1(shard 중복)과 S2(누락)는 분할 census가 검출한다.

## 3. 작성자 게이트(HEAVY 외, `tools/run_nodes.py`: ddbb909 archive + 24 overlay, 1회, retry 0)

| 실행 | 결과 |
|---|---|
| R20·R19 행, 분할 census, 분모(`rows-lf-2`) | 16/16 |
| 관련 모듈 A~E LF | 652·598·298·200·383·637 = **2,768/2,768** |
| 관련 모듈 A~E CRLF | **2,768/2,768** |
| property 가벼운 node(depth-0~2, 분모, 분할) LF / CRLF | 5/5 / 5/5 |
| 정적 | ruff check 0, format 0(243), mypy 0(101 files) |

- track_health 383(G08-X 관리 health root 밖 원칙)이 통과한다.
- 변이 실행은 단일 프로세스·약 9 node·11회·합계 약 30 s라 가벼운 확인이다.
- **결정적 지표(cProfile·줄 사건, 단일 프로세스 61 trace, trace당):**

| tree | stat | journal 본문 읽기 | 줄 사건 |
|---|---:|---:|---:|
| BASE | 4,245 | 1.5 | 44.1k |
| R19 | 5,359 | 8.0 | 91.5k |
| R20 | 5,007(1.18배) | 2.5 | 88.7k |

## 4. HEAVY(root 승인, decision-r20 HEAVY)

**조건과 순서.**
- 시작 전에 p8의 G-P12c r2 HEAVY 완료를 확인했다(`build/g-p12c/r2/report.md`, 14:48 "HEAVY 완료").
- 시작 직전 L34는 RAM 16.1 GB, 커밋 11.9 GB였다.
- BASE → R19 → R20 순으로 각 1회 돌렸고, 동시 시험은 1개였다.
- 실행기는 `tools/heavy_depth4.py`다: CI와 같은 `pytest -W error::ResourceWarning --cov=recoryn --cov-branch`, tree pyproject의 `patch = subprocess`(자식 추적), `PYTHON_CPU_COUNT=4`(worker 4), LF.

| tree | node | 결과 | node 시간(`--durations`) |
|---|---|---|---:|
| BASE ddbb909 | `G05-TRACE-depth-4` | PASS, 2,401 실행, worker 4 | **138.8 s** |
| R19 gate f94c67f | `G05-TRACE-depth-4` | PASS, 2,401, worker 4 | **190.7 s**(BASE 대비 1.37) |
| R20 | `…-depth-4-shard-1~4of4` | 4/4 PASS(601·600·600·600) | **47.3~48.8 s**(합계 191.3 s) |

- **증거:** `runs/heavy-{base,r19,r20}/`(summary.json, pytest.log). TEMP는 지웠다.
- **CI 환산(추정).**
  - 로컬 BASE node 139 s가 CI 3.11 main의 약 500 s에 해당한다고 보면 배율은 약 3.6이다(d19 로그 기준, 최근 main 로그는 없음).
  - 그러면 R20 shard는 CI에서 약 175 s, 느린 runner(×1.3)에서도 약 230 s다. node당 600 s 한도 안으로 예상한다.
  - 분할 전 R19 node는 같은 환산으로 약 690 s여서, 관측 784 s와 같은 쪽이다.
- **(P)의 효과.** 이 실측에서 합계 시간에 나타나지 않았다(R19 190.7 대 R20 191.3, 잡음 범위). shard마다 worker 4개를 새로 띄우는 비용(16 자식, 각 import와 coverage 시작)과 상쇄된 것으로 본다. 결정적 지표는 위 §3처럼 줄었다.

## 5. 남는 위험·판정 대상

- **job 전체 시간(120분 한도).** U2는 저장소를 많이 쓰는 시험을 약 1.3~1.4배 느리게 한다.
  - R16 gate 3.11은 93분이었다.
  - fb55c83은 느린 runner에서 120분에 취소됐다.
  - R20 정확 tree CI의 job 시간이 lane 빠른 경로(decision-r20 4, 보류)를 다룰지 결정하는 근거가 된다.
- **3.11의 다른 실패 8건.** FIX-R19 §1.1의 추정(시간 초과와 연쇄)은 R20 CI로 다시 확인해야 한다.
- **(A)의 의미 변화.** decision-r20에서 수용됐고, pB가 다시 판정한다.
- **U2P-R-12(S2).** OPEN이다.
- **쓰기 범위.** `fix-r20/` 아래와 C: TEMP뿐이다(정리함). 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
