# CHECKPOINT — FIX-R19(root r42) / rcy-claude-pa(w5:pA), 작성자

**갱신 1(착수, 조사).**

- **배정:**
  - fb55c83(R17) 원격 CI의 core 3.11 실패를 격리하고, 제품 쪽 성능 회귀를 고친다.
  - pB recheck-r10의 U2P-R-18(safety.md:61 줄 번호)도 고친다.
  - depth-4 실측은 HEAVY 요청으로 낸다.
  - U2P-R-12는 OPEN 상태다.
- **CI 로그 분석(`tools/ci_gaps.py`, 읽기 전용):**

| tree | pytest 시간 | depth-4 공백 | 실패 위치 |
|---|---|---|---|
| fb55c83(R17) 3.11 | 7128 s(취소) | 783 s | 262·263·264·3750·3766·4538·5318·5319·19758 |
| 2e38575(R16 gate) 3.11 | 5603 s | 750 s | 19758만 |
| d19(11-29) 3.11 | 4460 s | 500 s | — |

  - **결론 1:** R16도 3.11 depth-4에서 이미 한도 600 s를 넘었다.
- **실패 위치의 시험(`tools/collect_positions.py`, fb55c83 수집, 3.13; 19758 = depth-4로 매핑을 검증함):**

| 위치 | 시험 |
|---|---|
| 262~264 | G17-C-076~078(`test_append_durability_crash`) |
| 3750 | G04-HU2-I11 |
| 3766 | `test_management_lane_map_audit` |
| 4538 | GS06-G-007(`test_packet_split`) |
| 5318·5319 | G15-START consumer-fails·sealer-fails(`test_seal_mutex`) |

  - 이 8건은 R16 gate 3.11에는 없던 실패다.
  - faulthandler 덤프에 녹음 thread(`_consume`·`_seal_loop` 각 2개)가 남아 있었다. G15 두 행이 남긴 것으로 추정한다.
- **interpreter:** 이 프로젝트는 `.venv` 3.13.1 하나뿐이다(sqlite 3.45.3). 3.11 차이는 정적 근거로만 추정한다.

**갱신 2: 로컬 분해(3.13, 단일 프로세스, depth-4 61 trace = `indexes[0::40]`, 모두 PASS).**

- **CI 로그 추가 분석:**
  - R17/R16 블록별 시간 비율은 U2와 무관한 빠른 단위 시험 블록(7200~13000)에서도 1.14~1.35다(`ci/blocks-r16-r17.json`). 따라서 fb55c83 runner가 전반적으로 느렸다.
  - 핵심은 main(d19)의 depth-4가 이미 500 s(한도의 83%)였다는 점이다. U2는 coverage 아래 BASE의 약 1.6배이므로 500 × 1.6 ≈ 800 s로 관측(784 s)과 맞는다.
- **trace당 wall(`perf/*-2.json`):**

| 조건 | BASE | R18 | 비율 |
|---|---:|---:|---:|
| plain | 0.129 s | 0.188 s | 1.46 |
| coverage(branch, CTracer) | 0.153 s | 0.250 s | 1.64 |

- **cProfile diff(`perf/prof-diff-base-r18.txt`):** R18이 늘어난 자기 시간은 +91 ms/trace다.
  - `nt.stat` +26 ms(4,257 → 8,656회)
  - pathlib 내부 약 +25 ms
  - `check_path` +6 ms
  - SQL +3.5 ms
  - lane 기구 약 +6 ms
- **check_path가 309 → 649회/trace로 늘어난 원천:**
  - identity 확인 249회(try_borrow 96, loan._check 93, coordinator request·try_acquire 각 26)
  - `_health_authority`의 관리 사전 검증 `_journal_prefetch(fresh=True)`(safe_path +65; AM3P-03 설계)
  - `_db` 등 소량
- **실험 x1(TEMP 사본, 후보 아님):** identity 확인을 최종 파일 `os.lstat` 1회 + (dev, ino) 비교로 줄였다. 결과는 plain 1.14배, coverage 1.20배다(`perf/x1-*.json`).
- **3.11 추정(정적 지식, 실측 아님):** 3.12에서 Windows `os.stat`·`lstat`이 `GetFileInformationByName` 빠른 경로를 쓰게 됐다. 3.11은 핸들을 여는 느린 경로이고 pathlib도 순수 Python이라 더 느리다. 그래서 stat 수의 배수가 3.11에서 더 크게 시간으로 나타난다고 본다.

**갱신 3: 결정적 지표(cProfile 호출 수, trace당)와 수정 방향.**

| 변형 | stat+lstat | check_path | SQL |
|---|---:|---:|---:|
| BASE | 4,257 | 308 | 158 |
| R18 | 8,656 | 649 | 537 |
| x1(identity를 lstat 1회로) | 5,712 | 404 | 537 |
| y(x1 + 관리 사전 검증 생략) | 4,955 | 344 | 537 |

- **벽시계 측정은 잡음이 ±10%라 횟수를 1차 지표로 쓴다.** y와 z의 wall 차이는 잡음 안이다.
- **남은 증가분의 원천:**
  - `_writer_intent`가 SQL 앞뒤로 `_writer_target`을 2회 호출한다(root 해제 사이 재관측). 그래서 `_journal_stamp`(safe_path 전체 검사)가 BASE의 2배다.
  - `_health_authority`의 사전 검증(`_journal_prefetch(fresh=True)`, journal 본문 읽기가 BASE 1.5 → 8.0회/trace)
- **3.11의 다른 실패 8건(추정, 실패 문구는 로그에 없음):**
  - G17-C-076~078은 tracks=2·stage=13이다. 자식이 `stop(timeout=30)`까지 가고 부모가 `wait(timeout=15)`로 기다리므로 시간 초과로 본다.
  - GS06-G-007(`stop(timeout=30)`)이 thread를 남기고, G15 두 행(`recoryn-` thread 0개 단언)이 연쇄로 실패한 것으로 본다.
  - I11·lane audit은 확인하지 못했다.
- **방향:**
  - (A) identity 확인을 최종 lstat 1회 + 최종 구성요소 정책 + (dev, ino) 비교로 바꾸고, `_open`의 조상 전체 검사는 유지한다.
  - (W) 두 번째 관측의 stamp는 조상 재검사 없이 stat만 한다.
  - (P) 관리 사전 검증은 root 판정 대상으로 올린다.

**갱신 4: 후보 구현과 게이트(HEAVY 제외).**

- **제품(R18 대비 2파일):**
  - `_library_db.py`(A): `check` = 최종 lstat 1회 + `_final_component` + (dev, ino). `_open`의 connect 앞뒤에 `check_path`를 둔다.
  - `library.py`(E1): `_list_journal`의 중복 `check_path`를 뺐다.
  - `library.py`(W): `_writer_revisit` thread-local과 `_journal_restamp`
- **시험(`test_library_db_lanes.py`):** RP-H01 손 기대를 바꿨다(사용 확인 PASS, R16 규칙 기준 유지, `read`는 거부). 새 R19 행 6개(ID01·ID02·ID03·E1·W1·W2)를 넣었다.
  - ID03에서 reader가 열려 있는 동안 상위 디렉터리 rename이 `PermissionError`임을 실측했다(U2P-R-17의 고정 근거).
- **E1 손 기대 정정:** 실행 뒤 고쳤다. 안정 전 1·안정 뒤 2이고, case-space에 경위를 적었다.
- **변이 7:** CONTROL 34/34. 7/7 KILLED(`mutants/results-r19.json`). 3.5분 이하 단일 프로세스라 가벼운 확인으로 분류했다.
- **관련 모듈 A~E LF·CRLF:** 2,760/2,760(R17 2,754 + 새 6)
- **정적 3종:** 통과
- **stat(cProfile, trace당):** R19 5,362(BASE 4,257, 1.26배; R18 8,656, 2.03배)
- **벽시계(r19c, 3회 중앙값):** plain 1.17배, coverage 1.23배(R18 1.43·1.49배)

**갱신 5: 보고서 작성(첫 줄 BLOCKED, HEAVY 실측과 root 판정 3건 대기).**

- **줄 사건(coverage 비용 대리, trace당):** BASE 44.2k, R18 111.1k, R19 91.5k
- **최종 벽시계(3회 중앙값):** plain 1.19, coverage 1.30(기계가 덜 붐빈 회차라 BASE가 빨랐다). 앞 회차는 1.17·1.23이었다.
- **safety.md:** `1c8d9042…`(§7, U2P-R-18 정정)
- **spec:** `0aeaac08…`
- **TEMP:** 정리했다.
- **재개 때:** HEAVY 승인을 받으면 BASE·R18·R19 depth-4 node를 CI처럼 실행한다(`--cov`, `PYTHON_CPU_COUNT=4`). 판정이 오면 FIX-R20 범위를 정한다.
