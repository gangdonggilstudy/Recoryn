**CI-SHARDS 사례 문서(구현, root 판정 r439·decisions-r3). 아래는 설계 r2의 경우의 수(`build/ci-shards/r2/case-space.md` `676e3f9d`, 문서 검토 r2 ACCEPTABLE)를 bytes 그대로 둔 것이고, 구현에서 정한 것과 실행 사실은 끝의 구현 기록(§1~§5 r1, §6 r2)에 있다.**

**CI-SHARDS 경우의 수 초안 r2(rcy-claude-pb, root 배정 r435). `design.md`(r2)와 짝이다. r1(`r1/case-space.md` `09786ec7`)에 판정 r1 CS-01·CS-02·CS-03 행을 더했다("(r2)" 표시). 봉인 전 초안이고 실행 0. 자기 최종 승인 아님.**

# CI-SHARDS 경우의 수 초안 r2

## 0. 요구·위험

- **요구:** 두 Python 모두 모든 시험을 정확히 한 번 돈다. coverage 예산은 지금과 같다. 샤드는 결정적이고 로컬에서 재현된다. 빠짐·겹침·누락 artifact는 실패다.
- **위험(설계 §5):** R-1 순서 의존, R-2 결합 차이, R-3 동시 한도, R-5 가중치 낡음, R-6 이름, R-9 불일치

## 1. 층과 대상

| 층 | 대상 | 어디서 | 비용 |
|---|---|---|---|
| U(유닛·속성) | `ci_shard.py plan`의 순수 배정 함수, 입력 거부 | `tests/unit/test_ci_shard.py` | 짧음, 슬롯 불필요 |
| D(발견) | `ci_shard.py`의 파일 목록과 pytest 수집의 일치 | 같은 모듈, 작은 fixture 폴더에 자식 `pytest --collect-only` | 짧음 |
| V(검증 표) | `ci_shard.py verify` | 같은 모듈, 가짜 artifact 폴더 | 짧음 |
| G(집계) | `ci_gate.py` | 같은 모듈 | 짧음 |
| S(구조) | `.github/workflows/core.yml` 텍스트 | 같은 모듈(PyYAML 없음, 줄 단위 판독) | 짧음 |
| A(CI A/B) | 같은 commit의 샤드 run 대 비샤드 run | task 브랜치, root가 띄움 | CI 2회 이상 |
| F(장애 주입) | 일부러 깨뜨린 task 브랜치 commit | CI | CI 3회 |
| R(재현) | 로컬 plan과 CI 머리 줄 | 로컬 | 짧음 |

## 2. U: 배정 함수 `plan(files, weights, k) -> list[list[str]]`

### 2.1 인자·동치류

| 인자 | 동치류 |
|---|---|
| n = 파일 수 | 0, 1, k−1, k, k+1, 그 이상(185) |
| 가중치 | 표에 있음 / 없음(`default_s`), 0, 같은 값(동률), 하나만 아주 큼 |
| k | 1, 2, 3, 4, k > n |
| 입력 순서 | 정렬 / 섞음(순열) |

### 2.2 전수 분모(U-ALL)

- n ∈ {0, …, 6}, 각 파일 가중치 ∈ {0, 1, 2, 5}(표에 없음 = `default_s`를 다섯째 값으로 포함, 5값), k ∈ {1, 2, 3, 4}
- **|F| = Σ_{n=0..6} 5^n × 4 = 19,531 × 4 = 78,124**
  - 파일 이름은 고정 목록 `t0.py` … `t6.py`의 앞 n개다. 이름 축은 §2.3이 본다.
  - 순수 함수라 한 칸이 수 μs다. 유닛 시간은 수 초로 예상한다(구현 때 잰다).
- **칸마다 단언(독립 oracle, 구현 import 0):**
  - **P1 겹침 0:** 샤드끼리 교집합이 빈다.
  - **P2 빠짐 0:** 합집합 = 입력 집합
  - **P3 결정성:** 같은 입력 두 번 같은 출력. 입력 순열 셋(정렬·역순·고정 섞음)에서 같은 출력
  - **P4 k = 1:** 한 샤드 = 전체(정렬 순서)
  - **P5 순서:** 각 샤드 안 순서 = 전체 정렬 순서의 부분열
  - **P7:** n ≥ k이면 빈 샤드 0
- **P6 상한(n ≤ 6, k ≤ 3):**
  - oracle: k^n 배정을 전부 훑어 최적 최장값 OPT를 구한다(손 brute force, 구현과 독립).
  - 단언: LPT 최장 ≤ (4/3 − 1/(3k))·OPT + ε(Graham 상한)
  - 칸 수: Σ_{n=0..6} 5^n × 3 = 58,593. 그중 k^n ≤ 729다.
  - OPT는 (가중치 다중집합, k)로 캐시한다. 크기 6 다중집합은 C(10, 4) = 210개라 전수 탐색 횟수가 작다.

### 2.3 이름·경계 행(U-B)

| ID | 입력 | 기대 |
|---|---|---|
| U-B01 | 경로에 `\` | `/`로 정규화한 뒤 배정. 출력은 `/` |
| U-B02 | 같은 파일이 두 번(`a/b.py`, `a\\b.py`) | 거부 `DUPLICATE_PATH`, exit 2 |
| U-B03 | 가중치 음수·NaN·문자열 | 거부 `BAD_WEIGHT`, exit 2 |
| U-B04 | `--shard 0/4`, `5/4`, `1/0`, `a/b` | 거부 `BAD_SHARD`, exit 2 |
| U-B05 | 가중치 표에만 있고 tree에 없는 파일 | 무시하고 머리 줄에 `stale=N` |
| U-B06 | 큰 동률(모든 가중치 같음, n = 185, k = 4) | 샤드 크기 차 ≤ 1, P1~P5 |
| U-B07 | 실제 v0 가중치 + `c95dab89` 파일 185개, k = 4 | 손으로 적은 기대 샤드 크기와 부하 합(구현 때 계산해 봉인, 이후 회귀 행) |
| U-B08(r2) | v0 가중치 파일(`work/weights-v0.json`)의 값이 모두 > 0이고 `default_s` = 표의 P90 | 0 가중치 파일 0개(CS-01 (a)·(c)), `default_s` 손 literal 119 |

## 3. D: 파일 목록 = pytest 수집

- **D-01:**
  - fixture 폴더에 다음 열 종을 둔다: `test_a.py`(시험 1), `b_test.py`(시험 1), `helper.py`, `conftest.py`, `__init__.py`, `test_empty.py`(시험 0), `sub/test_c.py`, `test_d.txt`, (r2) `test_skipmod.py`(모듈 수준 `pytest.skip("x", allow_module_level=True)`), (r2) `test_importskip.py`(모듈 수준 `pytest.importorskip("no_such_module_rcy")`)
  - **oracle:** 자식 `python -m pytest --collect-only -q <fixture>`에서 시험이 나온 파일 집합(실제 pytest)
  - **기대:**
    - `ci_shard.py`의 후보 목록은 `{test_a, b_test, test_empty, sub/test_c}`다.
    - 수집에서 시험이 나온 집합은 `{test_a, b_test, sub/test_c}`다. 차이 `test_empty`는 verify가 "시험 0 파일"로 허용한다(V-09).
    - (r2) 후보 목록에는 `test_skipmod`·`test_importskip`도 든다. collect-only 항목은 0이고, 같은 fixture를 `--junitxml`로 돌리면 두 파일이 각각 `<skipped message="collection skipped">` testcase 하나로 남는다(oracle: 실제 pytest의 junit). 그래서 V-13 규칙(Σ(T − S) = 수집 수)이 이 fixture에서 3 = 3으로 맞는다.

## 4. V: verify 결정 표

- 입력은 샤드 artifact k개다(각 `shard-args.txt` 머리·목록, junit `tests` 수). 비교 대상은 collect-only 결과다.
- 단일 결함 행 10, 우선순위 행 2.

| ID | 결함 | 기대(exit, 첫 진단) |
|---|---|---|
| V-01 | 없음 | 0, `OK files=… nodes=…` |
| V-02 | 샤드 하나 artifact 없음 | 1, `MISSING_SHARD i` |
| V-03 | 샤드 번호가 k 밖(5/4) | 1, `BAD_SHARD` |
| V-04 | 머리의 k가 서로 다름 | 1, `COUNT_MISMATCH` |
| V-05 | weights hash가 서로 다름 | 1, `WEIGHTS_MISMATCH` |
| V-06 | 한 파일이 두 샤드에 | 1, `OVERLAP <path>` |
| V-07 | 수집에 있고 샤드에 없는 파일 | 1, `UNASSIGNED <path>` |
| V-08 | 샤드에 있고 수집에 없는 파일(시험 1개 이상 가정이 깨짐) | 1, `UNKNOWN <path>` |
| V-09 | 샤드에 있고 수집에서 시험 0개인 파일 | 0(허용), 머리에 `empty=1` |
| V-10 | junit `tests` 합 ≠ 수집 수 | 1, `NODE_COUNT a≠b` |
| V-11 | V-02 + V-06 | 1, 첫 진단 `MISSING_SHARD`(누락이 먼저) |
| V-12 | V-06 + V-10 | 1, 첫 진단 `OVERLAP`(집합 검사가 수 검사보다 먼저) |
| V-13(r2) | 한 샤드 junit에 `collection skipped` testcase 2개(T = 수집 + 2) | 0, Σ(T − S) = 수집 수 |
| V-14(r2) | 한 샤드 junit에 `collection failure` testcase 1개 | 1, `COLLECTION_ERROR <path>` |
| V-15(r2) | 같은 샤드 번호의 artifact가 둘(재실행 뒤 overwrite 없음을 흉내) | 1, `DUPLICATE_SHARD i` |
| V-16(r2) | 한 샤드 머리의 commit이 다름 | 1, `COMMIT_MISMATCH` |
| V-17(r2) | 샤드 2 머리 `attempt=2`, 나머지 `attempt=1`(재실행 정상) | 0, 머리에 `attempts=1,2,1,1` 기록 |

## 5. G: 집계 `ci_gate.py`

- **분모:** needs 셋(static, shard, coverage) × 결과 {success, failure, cancelled, skipped} = **4³ = 64 전수**
- **oracle:** 셋 모두 success ⇔ exit 0(손 literal 표, 한 칸만 0)
- **거부 행:**
  - G-B01: `NEEDS` env 없음 → 1
  - G-B02: JSON 아님 → 1
  - G-B03: needs 이름이 기대 셋과 다름(빠짐·더함) → 1

## 6. S: workflow 구조(텍스트 판독, 구현 core.yml)

| ID | 단언 |
|---|---|
| S-01 | 모든 시험 job의 시험 단계 env가 정확히 `QT_QPA_PLATFORM=offscreen`, `HF_HUB_OFFLINE='1'`, `HF_HUB_DISABLE_TELEMETRY='1'`이다(지금과 같음) |
| S-02 | 샤드 matrix `shard` 목록 = `1..SHARD_COUNT`이고, `plan --shard ${{ matrix.shard }}/${{ env.SHARD_COUNT }}`를 쓴다 |
| S-03 | 모든 `uses:`가 40자리 hex SHA와 판 주석이다 |
| S-04 | 결합 job이 `coverage report … --fail-under=85`와 `scripts/check_coverage.py coverage.json`을 둘 다 부른다 |
| S-05 | Python별 job 묶음 두 벌이 판 문자열(`3.11`/`3.13`, `311`/`313`)만 다르다(D-7 권고안) |
| S-06 | timeout: 샤드 75, 결합 20, static 20, 집계 5, optional 20(D-8) |
| S-07 | `permissions: contents: read` 그대로, job별 더 넓힘 0 |
| S-08 | 샤드 pytest 명령에 `--cov-fail-under` 없음. 지금 플래그 `-q -p no:cacheprovider -W error::ResourceWarning --durations=50 --cov=recoryn --cov-branch`는 모두 있음 |
| S-09 | 집계 job이 `if: always()`이고 needs가 그 Python의 셋이다 |
| S-10 | `optional-runtime` 블록 bytes가 지금과 같다 |
| S-11(r2) | 모든 `upload-artifact` 단계가 `overwrite: true`, `include-hidden-files: true`, 이름 `core-311-s${{ matrix.shard }}`·`core-313-s${{ matrix.shard }}`를 쓴다 |
| S-12(r2) | job 표시 이름이 설계 §3.11 표와 글자까지 같다(`static (3.11)`, `core shard ${{ matrix.shard }}/4 (3.11)`, `core coverage (3.11)`, `core (3.11)`과 3.13 짝, `optional-runtime`). root 도구가 이 이름을 그대로 쓴다 |
| S-13(r2) | 시험 단계 이름이 `Offline core tests (shard ${{ matrix.shard }}/4)`, 결합 단계 이름이 `Verify shards`·`Combined coverage budget`이다(§3.11의 `failed_steps` 읽기) |

- 시험 함수당 결함 수가 아니라 행마다 하나씩 단언한다. 기대는 손 literal이고, workflow를 다시 만드는 코드가 아니다.

## 7. A: CI A/B(task 브랜치, root가 띄움, 한 commit)

| ID | 무엇 | 통과 기준 |
|---|---|---|
| A-01 | 같은 commit을 지금 workflow(비샤드)와 샤드 workflow로 각 한 번 | 두 Python 각각 junit node 집합이 같다(겹침 0, 빠짐 0). 결과(pass·fail·skip·xfail)가 node마다 같다. 다르면 node 목록과 R-1 분석 |
| A-02 | coverage 비교 | 결합 `coverage.json`과 비샤드 `coverage.json`의 파일별 `covered_lines`·`covered_branches`·`num_statements`·`num_branches`가 같다. 다르면 파일·줄 목록과 원인(자식 data, 경로) |
| A-03 | 시간 | 샤드별 pytest 시간, job 벽시계, 큐 대기, run 전체(첫 job 시작 → 집계 끝), runner 분 합. 비샤드와 표로 |
| A-04 | 반복 | A-01~03을 한 번 더(편차). 3.11 느린 runner가 걸리면 그 값도 기록 |
| R-01 | 재현 | 로컬 `plan --shard i/4`의 목록 sha256 = CI 샤드 artifact `shard-args.txt` sha256(네 샤드, 한 Python) |

- A 행은 CI 비용이 든다. 순서는 구현 PASS 뒤 root가 정한다.
- 비샤드 run은 지금 `core.yml`을 쓰는 별도 브랜치 commit이다(같은 tree, workflow만 다름).

## 8. F: 장애 주입(task 브랜치, 일부러 깨뜨린 commit, 공개 안 함)

| ID | 주입 | 기대 |
|---|---|---|
| F-01 | 샤드 2에 드는 시험 하나에 `assert False` | 그 샤드만 실패, 다른 샤드 success, 결합 `skipped`, `core (3.11)`·`core (3.13)` failure |
| F-02 | `ci_shard.py`가 마지막 파일을 빠뜨리는 변형 | 결합 job의 verify `UNASSIGNED`로 실패 |
| F-03 | 샤드 3의 artifact 올리기 단계 제거 | verify `MISSING_SHARD`로 실패 |
| F-04(r2) | 샤드 2에 드는 시험 하나가 `GITHUB_RUN_ATTEMPT == "1"`일 때만 실패 → 'Re-run failed jobs' | 첫 attempt: 샤드 2 실패, 결합 `skipped`, 집계 failure. 재실행: 샤드 2·결합·집계만 다시 돎, 샤드 2 artifact가 overwrite로 바뀜, verify OK(샤드마다 artifact 하나, `attempts=1,2,1,1`), 결합 success, 집계 success |

## 9. 변이(스크립트, 임시 사본에서 하나씩)

| ID | 변이 | 죽일 행 |
|---|---|---|
| CM-01 | LPT 동률 깨기(경로) 제거 → 입력 순서 의존 | U-ALL P3(순열) |
| CM-02 | 샤드 번호 0/1 기준 어긋남 | U-ALL P2, V-03 |
| CM-03 | 표에 없는 파일을 버림(default 무시) | U-ALL P2(5번째 값) |
| CM-04 | 샤드 안 순서를 배정 순서로 | U-ALL P5 |
| CM-05 | verify의 겹침 검사 제거 | V-06, V-12 |
| CM-06 | verify의 수 검사 제거 | V-10 |
| CM-07 | gate가 `skipped`를 success로 | G 전수(`skipped` 칸 37개) |
| CM-08 | gate가 `cancelled`를 success로 | G 전수 |
| CM-09 | 발견에 `conftest.py` 포함 | D-01 |
| CM-10 | 가장 가벼운 샤드 대신 가장 무거운 샤드에 넣음 | U-ALL P6 |
| CM-11(r2) | verify가 `collection skipped`를 빼지 않음 | V-13, D-01(r2 fixture) |
| CM-12(r2) | verify가 같은 번호 artifact 둘을 허용 | V-15 |
| CM-13(r2) | verify가 수집 실패를 세지 않음 | V-14 |
| CM-14(r2) | 표에 없는 파일의 가중치를 0으로 | U-B08, U-ALL P2(5번째 값) |

## 10. 범위 밖·미검증

- 동시 job 한도, 과금, 보호 규칙 이름은 A-03에서 실제 값으로 본다.
- 샤드 안 시험의 시간 민감 흔들림(R-10)은 A-04 기록으로만 본다. 판정 기준이 아니다.
- node 단위 배정(설계 §3.3 대안)과 가중치 자동 갱신은 이 단위 밖이다.

---

# CI-SHARDS 구현 기록(rcy-claude-pb, root 판정 r439, `build/ci-shards/decisions-r2.json`)

- **기준:** main `f73b4a8a1002e5698ef54b3a252eba04d0099f49`
- **설계:** `build/ci-shards/r2/design.md`(수락, 판정 r2), 검토 `review-root-r2/review.txt` `6c1b4424`(ACCEPTABLE S3 1 CSR2-01)
- 위의 경우의 수(r2 초안) bytes는 그대로 두고, 구현에서 정한 것과 실행 사실을 여기에 적는다.

## 1. 바뀐 파일

| 파일 | 내용 |
|---|---|
| `.github/workflows/core.yml` | Python별 `static`·`shard`(matrix 1~4)·`coverage`·집계 job, `optional-runtime` 그대로 |
| `pyproject.toml` | `[tool.coverage.paths]` 한 절 |
| `scripts/ci_shard.py`(새) | `plan`·`verify` |
| `scripts/ci_gate.py`(새) | 집계 판정 |
| `scripts/ci_shard_weights.json`(새) | v0 가중치(185파일, `default_s` 118.6, CSR2-01 하한) |
| `tests/unit/test_ci_shard.py`(새) | 로컬 행 |
| `docs/testing/ci-shards-cases.md`(새) | 이 문서 |

## 2. 구현에서 정한 것

- **CSR2-01(가중치 0 넷):**
  - 0.0이던 넷만 하한 max(1 s, node × 폴더 중앙 node 시간)으로 올렸다. tests/contract는 0이 아닌 파일이 없어 전체 중앙값을 썼다.
    - `test_diarization_contract` 11.2 s(35 node)
    - `test_provider_contracts` 6.7 s(21)
    - `test_ai_workflow` 3.6 s(9)
    - `test_cli` 2.8 s(7)
  - 측정된 가중치는 r2와 같다.
  - 0이 생긴 까닭은 `f2c5057e` 로그의 첫 진행 줄(이 넷의 72 node)이 시작·수집 시간과 같은 자리라 배분에서 0으로 둔 것이다. r2 보고의 "0 가중치 0개"와 설계 §3.4의 "LPT는 0 가중치 파일을 한 샤드에 몰지 않는다"는 이 기록으로 고친다.
  - 생성 도구는 `build/ci-shards/impl/tools/make_weights.py`다.
- **동률 규칙:**
  - LPT의 부하 동률은 (부하, **파일 수**, 샤드 번호) 순으로 가른다.
  - r2의 (부하, 번호)로는 0 가중치 파일이 모두 1번 샤드로 가서, n ≥ k에서도 빈 샤드가 생길 수 있었다(U-ALL P7이 함수 정의역의 가중치 0 칸에서 잡음).
  - 결정성과 Graham 상한(P6)은 그대로다.
- **가중치 hash:** 줄 끝을 LF로 맞춘 bytes의 sha256 앞 16자리다. Windows checkout(autocrlf)에서도 샤드마다 같은 값이 되고, verify의 `WEIGHTS_MISMATCH`가 거짓으로 나지 않는다. CRLF 사본 실행으로 확인했다.
- **빈 샤드(U-B09):** `plan`은 샤드가 비면 `EMPTY_SHARD`(exit 2)로 멈춘다. 파일 인자가 없는 `pytest`는 `testpaths` 전체를 돌기 때문이다.
- **계획 기록:**
  - `@` 인자 파일(`shard-args.txt`)은 경로만 담는다. pytest가 줄마다 인자로 읽으므로 머리 줄을 넣을 수 없다.
  - 샤드 번호·k·가중치 hash·commit·attempt·파일은 `shard-plan.json`에 둔다. artifact에 함께 올리고 verify가 읽는다.
  - 머리 줄 `CI-SHARD i/k …`는 stdout(job 로그)에 찍는다.
- **pwsh 인자:** `@`는 PowerShell splatting 기호라 `"@shard-args.txt"`로 따옴표를 쳤다.
- **결합 입력:**
  - 샤드 끝에는 pytest-cov가 자식 data까지 합친 `.coverage` 파일 하나가 남는다(pytest-cov 7.1·coverage 7.17.3, 작은 probe로 확인).
  - `coverage combine`은 디렉터리 인자로는 `.coverage.*`만 찾아 "No data to combine"이 된다. 그래서 결합 단계는 네 샤드의 `.coverage` 경로를 직접 준다(S-02가 네 경로를 본다).
  - verify는 샤드마다 `.coverage`가 있는지 본다(새 행 **V-18 `MISSING_COVERAGE`**).
- **수집 단계:** 결합 job의 collect-only는 bash에서 `python -X utf8 -m pytest --collect-only -q … > collected.txt`다(UTF-8 고정, pwsh 재지정 인코딩 회피). 수집 오류가 있으면 pytest exit가 0이 아니므로 그 단계가 실패한다.
- **`[tool.coverage.paths]`:**
  - `["src/recoryn", "*/src/recoryn", '*\src\recoryn']`(TOML 리터럴 문자열)
  - 보통 실행(pytest-cov 단독)의 coverage json 파일 키와 total이 이 절의 유무로 바뀌지 않는다(작은 probe로 확인).
- **action 고정:**
  - `actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4.6.2`: 로컬의 다른 두 저장소 workflow에서 같은 고정값을 확인했다. `overwrite`(v4.2+)·`include-hidden-files`(v4.4+)가 있는 판이다.
  - `actions/download-artifact@fa0a91b85d4f404e444e00e005971372dc801d16 # v4.1.8`: **미검증(네트워크 0)**. 로컬에 고정 예가 없다. root가 공개 전 `git ls-remote https://github.com/actions/download-artifact refs/tags/v4.1.8`로 대조해야 한다. 틀리면 그 CI run의 job 준비 단계에서 실패한다.
  - 둘 다 `contents: read`만으로 같은 run의 artifact를 올리고 받는 v4 계열이다. 필요 권한은 판 문서로 root가 확인한다.

## 3. 로컬 행 ↔ 시험 node(`tests/unit/test_ci_shard.py`)

| 행 | node |
|---|---|
| U-ALL P1~P5·P7(78,124칸) | `test_u_all_every_small_cell_partitions_in_order` |
| U-ALL P6(58,593칸) | `test_u_all_p6_lpt_stays_within_grahams_bound` |
| U-B01~B09 | `test_u_b01…`~`test_u_b09…`(B03·B04 매개변수 5·5) |
| D-01(r2 fixture 포함) | `test_d_01_the_file_list_matches_pytest_and_collection_skips_balance`(자식 pytest로 수집·junit) |
| V-01·V-09·V-17 | `test_v_01_09_17_a_good_set_passes_with_an_empty_file_and_attempts` |
| V-02~V-08, V-10~V-12, V-14~V-16, V-18 | `test_v_findings[…]`(첫 진단 literal) |
| V-13 | `test_v_13_collection_skips_are_not_counted` |
| G 64칸, G-B01~B03 | `test_g_all_64_cells[…]`, `test_g_bad_needs_fail[…]` |
| S-01~S-13 | `test_s_…`(workflow 텍스트 판독, PyYAML 없음) |

## 4. 로컬에서 못 보는 행(CI run이 근거)

- **A-01~A-04**(비샤드 대 샤드 node·결과·coverage·시간 비교): root가 단독 commit으로 사슬에 올린 뒤 그 run과, 같은 tree의 비샤드 run 기록(`f73b4a8a` run 51991853646 등)을 비교한다.
- **F-01~F-04**(장애 주입, 재실행): 공개하지 않는 task 브랜치 commit이 필요하다. root가 정한다.
- **R-01**(로컬 plan 목록 = CI artifact `shard-args.txt`): CI artifact를 받은 뒤 확인한다.
- **CM-01~CM-14 변이:** HEAVY 슬롯 차례에 임시 사본에서 돈다(스크립트 변이라 짧다).

## 5. 실행(scratch tree = `git archive f73b4a8a` + 이 후보, 한 번에 pytest 하나)

| 실행 | 시작 때 커밋 여유 | 결과 |
|---|---|---|
| `tests/unit/test_ci_shard.py` LF | 6.10 GB | **116 passed** |
| 같은 모듈 CRLF 사본 | 5.84 GB | **116 passed** |
| static 범위(`ruff check`·`ruff format --check` `src tests scripts packaging`, `mypy src/recoryn scripts packaging`) | — | 통과(298파일 형식 그대로, mypy 108 소스 문제 0) |
| `plan` 네 샤드(이 후보 tree, 184파일 = `f73b4a8a` 183 + `test_ci_shard.py`는 표에 없어 기본 118.6 s; stale 2 = TPOST·GF-14가 더할 두 파일) | — | 46·46·46·46 파일, 각 1980.0~1980.1 s(약 33분), 겹침 0, 합 184 |

- **같은 모듈을 다섯 번 돌렸다(모두 단일 모듈, 각 약 4 s):**

| 회 | 시작 직전 커밋 여유 확인 | 결과 |
|---|---|---|
| 1 | 5.88 GB | 2 failed, 85 passed, 29 errors(기본 basetemp 권한의 PermissionError) |
| 2 | **확인 안 함**(1회 직전 값 5.88 GB에 기댐) | `--basetemp` scratch, 2 failed(P7 동률, U-B07 literal 추정 오류) |
| 3 | **확인 안 함** | 동률 규칙·U-B07 고친 뒤 116 passed |
| 4 | 6.10 GB | 가중치 hash LF 맞춤 뒤 116 passed(`runs/lf.log`, 표의 LF 행) |
| 5 | 5.84 GB | CRLF 사본 116 passed(`runs/crlf.log`) |

- 2·3회는 L34 "모든 pytest 시작 직전에 커밋 여유 확인"을 지키지 않았다. 직전 확인값은 3 GB 이상이었지만 규칙 이탈이므로 그대로 적는다.

## 6. r2(root 판정 `build/ci-shards/decisions-r3.json`, 구현 검토 `review-root-impl/review.txt` `07ad8173` S3 2)

- **CIMPL-01:** U-B08은 커밋 표 `scripts/ci_shard_weights.json`(CSR2-01 하한 적용 뒤, 0 가중치 0개)에 적용하고, `default_s` literal은 118.6이다. 위 설계 행의 `work/weights-v0.json`과 119는 하한 전 표와 반올림 값이다.
- **CIMPL-02:** 집계 job `core (3.11)`·`core (3.13)`에 같은 고정 SHA의 `actions/setup-python`(그 job의 Python 판)을 checkout 다음에 넣었다. `ci_gate.py`가 runner image의 기본 PATH Python에 기대지 않는다. S-09가 그 단계를 단언한다.
- **action 고정:** root가 `git ls-remote`로 upload-artifact v4.6.2 `ea165f8d…`와 download-artifact v4.1.8 `fa0a91b8…`을 확인했다(판정 r3). §2의 "미검증"은 이것으로 닫힌다.
- **기준:** main `f8a73fdf`
  - `core.yml`·`pyproject.toml`은 `f73b4a8a`와 같은 blob이고, 새 파일 다섯은 없다.
  - 이 tree에서 `plan`은 47·46·46·46파일, 최장 약 2,009.8 s다(검토 §3과 같음).
- **실행(scratch = `git -c core.autocrlf=false archive f8a73fdf` + 이 후보, 시작마다 커밋 여유 확인):**

| 실행 | 시작 때 커밋 여유 | 결과 |
|---|---|---|
| `tests/unit/test_ci_shard.py` LF | 5.17 GB | 116 passed |
| 같은 모듈 CRLF 사본 | 5.04 GB | 116 passed |
| `plan` 1/4~4/4 | — | 47·46·46·46파일, 2009.8·2009.7·2009.6·2009.7 s, 합 185, 겹침 0, stale 1, 가중치 hash `05e9e1189ad53911` |
| 바뀐 시험 파일과 `scripts`의 ruff check, `ruff format --check` | — | 통과 |

- r1의 `core.yml`에는 집계 job의 setup-python 세 줄이 없다(r2 diff). 그래서 새 S-09 단언은 r1 후보에서 실패한다.
