**BLOCKED — FIX-R19는 제품 성능 수정과 U2P-R-18 정정, 작성자 게이트(HEAVY 제외)를 마쳤다. 3.11 한도 안 완료는 아직 확인되지 않았고, HEAVY 실측과 root 판정 3건을 기다린다. 자기 최종 승인 아님.**

# FIX-R19 보고서 — G04-F3-HOLD-U2, 정확 tree fb55c83의 core 3.11 실패

- **작성:** rcy-claude-pa(w5:pA)
- **근거:** root 배정 r42, CI 로그 `fix-r17/ci/core311-fb55c83.log`, pB recheck-r10(`7bed2446…`) U2P-R-18
- **BASE:** main `ddbb909b…`(23개 경로의 blob은 4d7b297과 같음)
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0
- **실행 interpreter:** 이 프로젝트의 `.venv` 3.13.1뿐이다. 다른 프로젝트의 interpreter는 쓰지 않았다.

## 1. 원인 격리

### 1.1 CI 로그(읽기 전용, `tools/ci_gaps.py`·`ci_lines.py`·`ci_blocks.py`, `ci/`)

| run(3.11) | pytest 시간 | depth-4 구간 | 실패 위치 |
|---|---:|---:|---|
| fb55c83(R17) | 7,128 s(120분 취소) | 784 s | 262·263·264·3750·3766·4538·5318·5319·19758 |
| 2e38575(R16 gate) | 5,603 s | 750 s | 19758만 |
| d19(main 시기, 2026-11-29) | 4,460 s | **500 s** | — |

- **R16 gate도 이미 실패했다.** 3.11 depth-4가 600 s를 넘었고, 위치 19758에서 F다.
- **fb55c83 runner는 전반적으로 느렸다.** 같은 수집 위치끼리 비교한 R17/R16 비율이 U2와 거의 무관한 빠른 단위 시험 블록에서도 1.14~1.35다(`ci/blocks-r16-r17.json`).
- **main도 한도의 83%를 쓴다.** d19의 depth-4가 500 s였다. 그래서 U2의 coverage 아래 trace 비용 비율(R17 측정 약 1.6배)만큼 늘면 한도를 넘는다(500 × 1.6 ≈ 800 s, 관측 784 s).
- **나머지 실패 8건의 시험.** 위치는 fb55c83을 로컬에서 수집해 대응시켰다(19758 = depth-4로 검증, `ci/fb55c83-fail-positions.json`).

| 위치 | 시험 | 원인 추정(실패 문구는 로그에 없음) |
|---|---|---|
| 262~264 | G17-C-076~078 | tracks=2·stage=13. 자식의 `stop(timeout=30)`과 부모의 `wait(15)` 사이 시간 초과 |
| 4538 | GS06-G-007 | `stop(timeout=30)` 지연 |
| 5318·5319 | G15-START 두 행 | `recoryn-` thread 0개 단언의 연쇄 실패. faulthandler 덤프에 녹음 thread 4개가 살아 있었다 |
| 3750·3766 | G04-HU2-I11, lane audit | 확인하지 못했다 |

  - 모두 3.11에서 U2가 느려진 데서 온 것으로 보지만 추정이다. R19 tree의 CI에서 다시 판정해야 한다.

### 1.2 로컬 분해(3.13, 단일 프로세스, depth-4 61 trace = `indexes[0::40]`, 모두 PASS, `perf/`)

| 지표(trace당) | BASE | R18 | R19 |
|---|---:|---:|---:|
| stat + lstat(cProfile 호출 수, 결정적) | 4,257 | 8,656(2.03배) | **5,362(1.26배)** |
| check_path | 308 | 649 | 375 |
| Python 줄 사건(coverage 비용의 대리) | 44.2k | 111.1k(2.51배) | **91.5k(2.07배)** |
| 벽시계 plain, 3회 중앙값 | 1.00 | 1.43 | 1.17~1.19 |
| 벽시계 coverage(branch, CTracer), 3회 중앙값 | 1.00 | 1.49 | 1.23~1.30 |

- **R18 회귀의 주원인은 사용 때의 경로 검사다.**
  - identity 확인이 trace당 249회 일어나고, 회마다 DB 경로의 모든 구성요소를 lstat한 뒤 stat을 한다.
  - pathlib 부하가 붙는다.
  - cProfile diff로 보면 늘어난 자기 시간 91 ms 중 약 65 ms다(`perf/prof-diff-base-r18.txt`).
- **3.11과 3.13의 차이(정적 근거, 추정).**
  - 3.12에서 Windows `os.stat`·`lstat`이 `GetFileInformationByName` 빠른 경로를 쓰게 됐다. 3.11은 핸들을 여는 경로다.
  - pathlib도 3.11에서 더 느리다.
  - 그래서 같은 stat 배수가 3.11에서 더 큰 시간 차이로 나타난다고 본다.
  - sqlite3 모듈이나 threading 차이의 근거는 찾지 못했다.
- **R17 분해(identity 40% 등)와의 관계.** 이번 분해는 같은 도구(`fix-r17/perf/decomp/tools/decomp.py`)에 cProfile 호출자 분석(`tools/prof_callers.py`·`prof_diff.py`)과 줄 사건 계측(`tools/line_events.py`)을 더했다.

## 2. 수정(제품 2파일 + 시험 1파일, R18 대비)

| 파일 | R18 LF | R19 LF | 내용 |
|---|---|---|---|
| `src/recoryn/storage/_library_db.py` | `c0a042fd…` | `ca06e347…` | **(A)** 사용 때 identity 확인을 바꿨다: DB 파일 `os.lstat` 1회, `_final_component`(check_path 구성요소 규칙 그대로), (dev, ino) 비교. `_open`은 connect 앞뒤에 `check_path`로 결속 시점 조상 전체를 검사한다 |
| `src/recoryn/storage/library.py` | `3cdee32e…` | `e8a381ca…` | **(E1)** `_list_journal`의 중복 `check_path`를 뺐다(BASE부터 있던 중복). **(W)** `_writer_intent` 두 번째 관측의 stamp를 같은 디렉터리 stat 1회로 한다(`_writer_revisit`, `_journal_restamp`) |
| `tests/unit/test_library_db_lanes.py` | `884a7f16…` | `e661483d…` | RP-H01 손 기대 변경, 새 R19 행 6개 |

**안전 논증:** `safety.md`(`1c8d9042…`) §7.
- DATABASE_REPLACED 탐지 위치와 횟수는 그대로다.
- 마지막 구성요소 규칙도 그대로다.
- **바뀐 의미는 하나다.** 같은 파일을 가리키는 조상 junction을 사용 때가 아니라 결속 때만 거부한다(§4 판정 요청).

**경우의 수:** `case-space.md`(`2cea7707…`) §8을 코드보다 먼저 썼다. E1 손 기대 1건은 실행 뒤 고쳤고 경위를 적었다.

**새 행(`test_library_db_path_check_cost`, `G04-HU2-R19-*`):**

| ID | 단언 |
|---|---|
| ID01 | 사용 확인 1회 = DB 경로 lstat 1회, check_path 0, stat 0 |
| ID02 | 추가된 hard link → `check_path`와 같은 ValidationError |
| ID03 | ① reader가 열려 있는 동안 상위 디렉터리 rename이 `PermissionError`다(**실측**, U2P-R-17 근거). ② legacy 없는 owner의 빈 pool 결속은 조상 junction을 거부한다 |
| E1 | listing의 journal 경로 검사가 안정 전 1회, 안정 뒤 2회다 |
| W1 | 쌍 1회의 journal 경로 검사가 1회이고, 표식이 남지 않는다 |
| W2 | 두 관측 사이에 시작된 `.tmp-` 게시를 두 번째 관측이 본다 |

## 3. 작성자 게이트(`tools/run_nodes.py`: ddbb909 archive 473 + R19 정확 23 overlay, 실행 1회, retry 0)

| 실행 | 결과 |
|---|---|
| R19 행 + RP-H01(`rows-lf-2`) | 7/7 |
| 관련 모듈 A~E LF(`modA~E-lf`) | 644·598·298·200·383·637 = **2,760/2,760** |
| 관련 모듈 A~E CRLF | **2,760/2,760** |
| 정적(`static-lf`) | ruff check 0, format 0(243), mypy 0(101 files) |
| 변이(`mutants/results-r19.json`) | CONTROL 34/34. **7/7 KILLED**, 손 기대 행에서 검출 |

변이별 검출 행:

| 변이 | 검출 행 |
|---|---|
| A1 | ID01·H01 |
| A2 | ID02 |
| A3 | RP-D02·G03·H01 |
| A4 | ID03 |
| E1 | E1 |
| W1 | W1·W2 |
| W2 | W1·W2 |

- MR19-W2가 W1까지 깨는 이유는 오래된 stamp 때문에 관측이 "Cannot verify"로 실패하기 때문이다.
- 변이 실행은 단일 프로세스·약 35 node·8회·합계 약 2분이라 가벼운 확인으로 분류했다(R18 분류 수용에 준함). root가 다르게 보면 참고값으로 쓴다.
- **spec:** `spec-exact23-r19.json` `0aeaac08…`. base ddbb909이고, R18 대비 바뀐 것은 3파일이다.
- **diff:** `diffs/`
- **L34:** 최저 RAM 8.4 GB, 커밋 7.4 GB. 동시 시험 프로세스는 1개였다. TEMP는 정리했다.

## 4. root 판정 요청

1. **(A)의 의미 변화 수용 여부.** 같은 파일을 가리키는 조상 junction을 결속 때만 거부한다.
   - 제품 owner 셋은 모두 legacy가 있어 OPEN 동안 도달할 수 없다(ID03 실측).
   - BASE에는 사용 때 확인이 없었다.
   - 수용하지 않으면 경로 검사 비용을 다른 방법으로 줄여야 한다. 다만 사용 때 조상 전체를 검사하는 한 syscall 수가 남는다.
2. **(P) 관리 사전 검증 축소.**
   - 대상: `_health_authority`의 `_journal_prefetch(fresh=True)`(AM3P-03 설계, journal 본문 읽기가 BASE 1.5 → U2 8.0회/trace)
   - 안: 검증된 index가 현재일 때 생략해 BASE의 본문 검증 빈도로 되돌린다.
   - 실험 상한: −757 stat/trace(R19 기준 1.26 → 약 1.08배)
   - 검토로 들어간 설계라 작성자가 단독으로 바꾸지 않았다.
3. **시험 쪽 여유(근거와 함께 요청).**
   - main도 depth-4에 한도의 83%를 쓴다.
   - 안: `G05-TRACE-depth-4` node를 같은 2,401 trace로 여러 node(예: 4개)로 나눈다. 분모와 손 기대, 한도 600 s는 바꾸지 않는다.
   - 이 경우 시험 파일 `tests/property/test_pending_deletion_case_space.py`가 23개 밖이라 spec이 24개로 는다.
   - 이것은 한도 증가가 아니라, node당 작업량을 한도 안으로 두는 분할이다.
4. **(선택) lane 빠른 경로의 Python 부하.** R19에 남은 줄 사건 약 +47k/trace의 출처: `_sql_root_owned`, `_sql_section`, `_without_root`, try_borrow·release, `_sql_call`, loan 생성, 재사용 `_configure` 등. 줄이려면 별도 단위(FIX-R20)가 필요하다.

## 5. HEAVY 요청(승인 전 미실행)

- **실행:** 로컬 CI 유사 depth-4 node 실측 3회
  - CI처럼 `pytest --cov`(branch, `patch = subprocess`로 자식까지 추적)
  - `PYTHON_CPU_COUNT=4`로 worker 4개, worker당 600 trace
  - node `tests/property/test_pending_deletion_case_space.py::test_bounded_command_sequences_follow_the_model[G05-TRACE-depth-4]`
- **tree:** BASE ddbb909, R18, R19 각 1회, LF
- **목적:** worker당 시간과 비율을 확인한다. 그래도 CI 3.11 판정은 root 원격 CI로 한다.
- **예상 시간:** node당 수 분, 합계 약 15~25분

## 6. 남은 위험·미검증

- **3.11 실측 없음.** 로컬 추정으로 R19의 coverage 비율 1.23~1.30을 main 500 s에 곱하면 약 615~650 s다. §4의 판정 1~3이 없으면 다시 한도를 넘을 수 있다.
- **8건의 원인.** 위 추정이고, 새 정확 tree의 CI에서 다시 판정해야 한다.
- **U2P-R-12(S2).** OPEN 상태다.
- **쓰기 범위.** `fix-r19/` 아래와 C: TEMP뿐이다(정리함). 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
