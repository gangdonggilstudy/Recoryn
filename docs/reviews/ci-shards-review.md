# CI-SHARDS 검토 기록

- 단위: core 시험 job을 Python(3.11·3.13)마다 정적 검사 job 하나, 결정적 시험 샤드 넷, coverage 결합 job 하나, 집계 job 하나로 나눈다. 판정 CI-TIME-BUDGET r1의 '샤드는 G-P09a a-3 전, coverage 결합과 함께'. 작성 rcy-claude-pb, 공개 root rcy-claude04.
- 내용: `scripts/ci_shard.py`가 측정 가중치 표(`scripts/ci_shard_weights.json`, f2c5057e 3.11 로그 배분, 0 가중치 넷은 하한)로 시험 파일을 결정적 LPT로 나누고 샤드 결과의 빠짐·중복·수집 skip을 검증한다. coverage는 Python마다 네 샤드를 결합해 기존 `--fail-under=85`와 `check_coverage.py` 예산을 그대로 건다. 집계 job(`core (3.11)`·`core (3.13)`)은 정적·샤드·coverage가 모두 성공일 때만 성공한다(`scripts/ci_gate.py`). optional-runtime job은 그대로다.
- 로컬 확인: `tests/unit/test_ci_shard.py` LF·CRLF 116 passed(작성자·검토자), 샤드 계획 47·46·46·46파일·최장 약 33.5분(측정 가중치 추정, 실제 시간은 이 commit의 CI가 처음 잰다).
- 부모: `f8a73fdf`(main). 후보 7파일은 `f73b4a8a`와 부모에서 같은 blob 위에 얹힌다.
- 미검증: 기존 단일 job과의 결과 비교, 장애 주입·재현 행(A·F·R)은 이 commit의 CI run이 처음 확인한다. 변이 CM-01~14는 HEAVY 차례.
- 근거:
  - `build/ci-time-budget/decisions-r1.json` `779ab2c13482b6c6`
  - `build/ci-shards/decisions-r1.json` `e7a9ecdcc2a6f76e`
  - `build/ci-shards/decisions-r2.json` `2978efe2eacd3977`
  - `build/ci-shards/decisions-r3.json` `2d0d204afdd14708`
  - `build/ci-shards/r2/design.md` `ac9d6bdcbf97a98e`
  - `build/ci-shards/r2/case-space.md` `676e3f9d93f2e1e4`
  - `build/ci-shards/impl/report.md` `35c24ce207307898`
  - `build/ci-shards/impl/r2/report.md` `29665d2d4974854a`
  - `build/ci-shards/impl/r2/sha256.txt` `c5e48f203e32eaff`
  - 공개 `.github/workflows/core.yml` `ae7507279f13a11c`
  - 공개 `docs/testing/ci-shards-cases.md` `8c576c6987eda8f5`
  - 공개 `pyproject.toml` `7c543117c5846636`
  - 공개 `scripts/ci_gate.py` `05a9bbdb3cf1ac93`
  - 공개 `scripts/ci_shard.py` `b8ba8c629f95db33`
  - 공개 `scripts/ci_shard_weights.json` `05e9e1189ad53911`
  - 공개 `tests/unit/test_ci_shard.py` `42ea0891d5eb150d`

## 설계 r1 검토(root 하위 검토자 작성 원문, CHANGES_REQUESTED S3 3)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3 — CI-SHARDS 설계 r1(pB, build/ci-shards/r1/: report dcf2deb9, design c9caf557, case-space 09786ec7) 비작성자 설계 검토(root 하위 검토자, D06, 최종 승인 아님)

산출(이 폴더): tools/simulate.py(r1 사본, 같은 bytes), tools/simulate-{fast,median311}.json, sim-*.out

0. 확인 방법
- sha256.txt 5/5가 맞다.
- 모의 도구는 표준 라이브러리뿐(json, pathlib)이라 `python -I`로 두 방식을 한 번씩 돌렸다. 결과 json이 r1의 두 파일과 bytes가 같다.
- 근거 대조
  - 판정 `build/ci-time-budget/decisions-r1.json`(deferred.shards), `proposal.md`, `work/attribution.json`
  - 93ea258b와 c95dab89의 `.github/workflows/core.yml`, `pyproject.toml`, `scripts/check_coverage.py`
  - `build/ci-evidence`의 3.11 로그 셋(10820e2b, 64af9192, f2c5057e)
  - `build/q-ci-read.py`

1. 샤드 분할(항목 1): 방향은 맞다.
- 파일 단위, (가중치 내림차순, 경로) LPT, 샤드 안은 전체 정렬 순서의 부분열이다. 그래서 (파일 목록, 가중치, k)의 순수 함수이고, 모듈·module fixture가 쪼개지지 않는다.
- 모의 입력은 실제 자료다. pA attribution은 저장 CI 로그 다섯 개의 -q 진행 줄(72시험 해상도)을 그 commit tree의 collect-only로 파일에 대응시킨 것이다. 각 run의 실제 파일 시간으로 계획을 평가한다.
- 결과: k=4 최장은 느린 3.11에서 28.0~30.8분(median311), 29.5~31.4분(fast)이다. 하한(전체/4)에 가깝다.
- job당 준비 시간도 로그와 맞다. job 시작 → pytest 단계가 47~62 s(설치·ruff·mypy 포함), pytest 시작 → 첫 진행 줄(수집)이 41~60 s다. 그래서 설계의 '샤드당 약 1.5~2분'은 보수적이다. 수집은 샤드 파일만 하므로 더 짧아진다.
- 기대 이득(약 130분 → 약 40분)은 가중치가 지금 tree에 맞으면 그럴듯하다. 다만 아래 CS-01.

2. coverage(항목 2): 약해지는 gate는 없다.
- 샤드는 `--cov=recoryn --cov-branch --cov-report=`로 data만 남긴다.
- 결합 job이 `coverage combine` → `report --fail-under=85` → json → `check_coverage.py`를 돈다. 같은 total 계산이고(coverage의 should_fail_under), 같은 묶음 예산이고, `check_coverage.py`의 입력 형식도 같다.
- 정적 검사는 static job으로 옮길 뿐 그대로다.
- 빠진 샤드는 fail closed다.
  - 결합은 needs 기본 조건(모든 샤드 success)이 아니면 skipped이고, 집계 `ci_gate.py`는 skipped·cancelled·failure를 모두 실패로 본다(G 64칸 전수).
  - verify가 MISSING_SHARD·OVERLAP·UNASSIGNED·NODE_COUNT를 본다.
- A-02(파일별 covered line·branch를 비샤드와 비교)가 자식 data·경로 결합 차이를 잡는다.
- `[tool.coverage.paths]` 추가는 결합 쪽 안전장치로 맞다(지금 설정: branch, source=recoryn, patch=subprocess).

3. Python·재현·timeout·다른 job(항목 3)
- 두 Python 모두 샤드 4이고, Python별 결합과 예산을 따로 본다.
- 재현: 머리 줄 `CI-SHARD i/k … weights=<hash> commit=`과 artifact `shard-args.txt`, 로컬 `plan --shard i/4`, R-01이 있다.
- timeout: 샤드 75분(기대 34~45분의 약 1.7배), GC-P03 150분 회수. 합리적이다.
- 93ea258b workflow의 job은 `core`·`optional-runtime` 둘뿐이고, network-boundary job은 없다(설계 판독과 같음). 같은 offline env는 S-01이 본다. `optional-runtime`은 그대로다.
- `build/q-ci-read.py`는 job 이름을 고정해 읽지 않고, run의 jobs를 `per_page=30`으로 나열한다. 14 job이면 한 쪽에 든다.
- `ci_job_log.py`는 경로를 몰라 보지 못했다(재귀 검색 금지). 이 도구가 'core (3.11)'의 로그에서 pytest 요약을 읽는다면, 집계 job 로그에는 gate 출력뿐이므로 샤드 job 로그로 바꿔야 한다. 설계 §3.8의 '<sha>-311-sN.log'가 그 방향이다.

4. 순서·세션 상태(항목 4)
- 파일 단위라 module fixture와 TQL 모듈 끝 정리는 그대로다.
- session fixture와 session 끝 hook(TEST-RESIDUAL-GUARD 후보의 잔류 스레드 검사, TQL `pytest_unconfigure` freeze 검사)과 a-2b1의 LOCALAPPDATA 격리 autouse fixture는 샤드마다 한 번씩 돈다. 그래서 검사 범위는 같고 횟수만 는다.
- 파일 사이의 숨은 순서 의존(R-1)은 A-01(같은 commit 비샤드 대 샤드, node별 결과 비교)이 본다.
- `-W error::ResourceWarning`의 gc 시점 경고가 다른 파일 자리로 옮겨 날 수 있다. 실패가 사라지는 쪽이 아니라 자리가 바뀌는 쪽이고, A-01이 본다.

5. 지적(S3)
- CS-01 v0 가중치가 지금 tree의 무거운 새 모듈을 거의 0으로 둔다. 그래서 '결합까지 약 40분'은 지금 파일 집합으로 모의한 값이 아니다.
  - (a) `simulate.py` median311은 run에 없는 파일을 `r.get(f, 0.0)`으로 0으로 센다. test_seal_backpressure.py는 다섯 3.11 run 중 4eea3ec에만 있어(4.7분) 중앙값이 0이다. test_live_scope_follow·test_finalize_receipt도 0이다. 설계 §3.4 v0('다섯 run 파일별 중앙값')를 이 코드로 만들면 같다.
  - (b) 지금 tree 185파일 가운데 11개는 attribution에 아예 없어 default 30 s가 된다. 무거운 R1 test_health_checkpoint_thread(이 PC LF 315 s, 느린 3.11에서는 더 큼), test_session_page_scale(약 85~110 s), test_migration_backup, test_history_clock_step 등이다. proposal은 3.11 CI에서 test_seal_backpressure 자체를 10.6분으로 적는다.
  - (c) LPT는 가중치 0 파일을 모두 그때 가장 가벼운 한 샤드에 넣는다. 부하가 안 늘기 때문이다.
  - 제안
    - v0를 가장 새 3.11 로그(`build/ci-evidence/f2c5057e-311.log`, 33,259 시험)의 attribution(pA 도구, 그 tree의 collect-only)으로 만들거나 더한다.
    - 중앙값은 그 파일이 있는 run만으로 낸다.
    - 한 번도 못 본 파일은 보수적 기본값(예: 알려진 파일 시간의 상위 분위)으로 둔다.
    - c95dab89의 185파일로 다시 모의해 k=4 최장을 적는다.
  - 첫 샤드 run의 불균형은 v1(junit)이 고치므로 정합성 문제는 아니다. 다만 D-1·D-3 판정의 근거 숫자다.
- CS-02 V-10(junit `tests` 합 = collect-only 수)의 셈 규칙을 정해야 한다.
  - pytest junitxml은 수집 단계 skip(모듈 수준 `pytest.skip(allow_module_level=True)`, 모듈 수준 importorskip)을 testcase로 적는다. `--collect-only -q`의 시험 수에는 들지 않는다. 그래서 그런 모듈이 생기면 verify가 거짓 실패한다.
  - c95dab89 tests/에는 지금 그런 모듈이 0이다(git grep 확인).
  - 제안: 수집 skip·수집 error를 따로 세어 비교하고, V 행과 D fixture에 모듈 수준 skip 파일 하나를 더한다.
- CS-03 실패 샤드 '다시 실행'과 artifact 이름.
  - upload-artifact v4는 artifact 이름이 run 안에서 하나다. 'Re-run failed jobs'로 샤드 하나를 다시 돌리면 같은 이름 `core-<py>-<i>`가 충돌해 올리기가 실패한다(`overwrite` 없으면).
  - CI-TIMING 이력상 흔들림 재실행은 흔하다.
  - 제안: `overwrite: true`(또는 run_attempt를 넣은 이름과 verify의 '샤드마다 정확히 하나' 규칙)를 설계에 적고, F 행(F-04: 샤드 하나 재실행 뒤 결합 success)을 더한다.

6. 관찰(집계 안 함)
- 모의 median311은 가중치를 만든 다섯 run으로 평가해 약간 낙관적이다. fast(d11b5ae 가중치)로 본 다른 run 값(최대 31.4분)이 표본 밖 값으로 더 정직하다. 설계는 둘 다 적는다.
- 동시 job 한도·과금·보호 규칙 check 이름은 설계도 이 검토도 보지 못했다(네트워크 0). A-03에서 본다.
- D-7 권고(Python별 job 묶음, `core (3.11)`·`core (3.13)` 집계)가 상태 이름의 뜻을 지키는 가장 작은 변경이라는 데 동의한다. S-05가 두 벌의 차이를 판 문자열로 묶는 것도 맞다.

7. 운영
- 읽기만 했다. 경로를 지정해 읽었고 재귀 grep은 0이다. git은 --no-optional-locks다. 모의 도구는 이 폴더의 사본으로 두 번 돌렸다. 네트워크·CI 0. 쓰기는 이 폴더뿐이다.

## 설계 r2 재확인(root 하위 검토자 작성 원문, ACCEPTABLE S3 1)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — CI-SHARDS 설계 r2(pB, build/ci-shards/r2/ report e6de8c9c) 재확인(같은 root 하위 검토자, D06, 최종 승인 아님)

산출(이 폴더): tools/attribute_f2c.py·simulate_r2.py(r2 사본), work/(r2 입력 사본과 다시 만든 출력), attribute.out, simulate.out

0. 방법
- r2 sha256.txt가 맞다.
- 표준 라이브러리 도구 둘(attribute_f2c.py, simulate_r2.py, git은 --no-optional-locks 읽기만)을 이 폴더 사본에서 `python -I`로 한 번씩 돌렸다. `attribution-f2c5057e.json`, `weights-v0.json`, `simulate-r2.json`이 r2와 bytes가 같다.
- 수집 도구(collect_files.py)는 돌리지 않았다. node 수는 로그 요약과 맞아 따로 확인할 필요가 없었다.

1. CS-01: 닫힘(남은 것 아래 CSR2-01)
- f2c5057e 3.11 배분이다.
  - 파일 하나씩 수집한 33,259 node(`collect-f2c5057e.txt` 33,259줄)가 로그 요약 "1 failed, 33258 passed"와 같다.
  - durations 50개를 먼저 반영했고 잘린 줄은 0이다.
  - 유일한 F가 진행 문자 4,165번째(index 4164)이고, 수집 순서 4,165번째가 `test_history_clock_step.py::…[HCS-06c]`다(직접 확인).
- 무거운 새 모듈이 실측 가중치를 받는다: seal_backpressure 570.1 s, R1 health_checkpoint_thread 377.0 s(47 → 53 node 비례), session_page_scale 128.8 s.
- 바뀐·새 6파일은 node 비례 또는 max(P90 119 s, node × 폴더 중앙값)이다. 그 뒤 파일의 default_s는 118.6 s다.
- 지금 185파일 모두 가중치가 있다(빠짐 0, 남음 0).
- 모의: k=4 같은 run 최장 33.4분(하한과 같음). 같은 계획을 옛 run 시간으로 재면 느린 3.11에서 39.5·39.6·42.0분, 3.13에서 21.8~31.1분이다. 교차 확인(있는 run만의 중앙값)은 37.4분이다.
- 'run 끝까지 약 38~48분' 서술은 이 값과 job 준비(로그 47~62 s + 수집)로 그럴듯하다. 같은 run 값은 표본 안이라 낙관적이고, 설계가 옛 run 평가를 함께 적어 균형이 맞다.

2. CS-02: 닫힘
- junit의 `<skipped message="collection skipped">`(S_i)를 빼고 세고, `<error message="collection failure">`(E_i) > 0이면 COLLECTION_ERROR다. 설치된 pytest 9.2 `_pytest/junitxml.py` 254~260행(append_collect_error·append_collect_skipped)과 맞다.
- D-01에 모듈 수준 skip·importorskip fixture 둘, V-13·V-14, CM-11·CM-13이 더해졌다.

3. CS-03: 닫힘
- upload-artifact에 `overwrite: true`와 `include-hidden-files: true`를 쓴다(`.coverage*`는 숨은 파일이라는 지적도 맞다). 판과 입력은 구현 때 판 문서로 확인한다.
- verify는 샤드마다 정확히 하나(MISSING_SHARD·DUPLICATE_SHARD)를 보고, 머리 줄에 attempt를 기록한다.
- F-04(첫 attempt에서만 실패 → 'Re-run failed jobs' → 샤드 2·결합·집계만 다시 돌고 verify OK)와 S-11·CM-12가 더해졌다.

4. §3.11 root 도구: 맞음
- `build/orchestrator-tools/ci_job_log.py`는 `runs/{id}/jobs`(쪽 크기 기본 30, filter 기본 latest)에서 `j["name"] == job_name`으로 정확히 대조한다. 그래서 설계가 적은 이름 `core shard i/4 (3.11)`·`core coverage (3.11)`을 넘겨야 하고, 집계 `core (3.11)` 로그에는 pytest 출력이 없다는 서술이 맞다.
- run당 15 job은 한 쪽에 든다. 재실행 뒤에는 마지막 attempt가 나온다.
- `build/q-ci-read.py --jobs`는 이름을 고정하지 않고 `per_page=30`으로 나열하므로 그대로다. `failed_steps`로 샤드와 결합 실패를 가르는 안내가 맞다.
- 증거 파일 이름 `<sha>-311-s<i>.log`·`-cov.log` 권고는 root 도구의 변경 몫으로 적혀 있다.

5. 지적
- CSR2-01(S3, 보고의 사실 오기): 보고 'v0: … 0 가중치는 0개'와 설계 §3.4 'LPT는 0 가중치 파일을 한 샤드에 몰지 않는다'가 틀렸다.
  - weights-v0.json에 0.0인 파일이 넷 있다: tests/contract/test_diarization_contract.py(35 node), tests/contract/test_provider_contracts.py(21), tests/e2e/test_ai_workflow.py(9), tests/e2e/test_cli.py(7).
  - 원인: 넷의 node 합 35+21+9+7 = 72가 로그의 첫 진행 줄이다. attribute_f2c.py는 첫 줄(index 0)의 delta를 0으로 두고 그 시간을 startup_s 59.5 s에 넣는다. 그래서 attribution per_file도 0.0이고, simulate_r2.py가 그 값을 그대로 쓴다.
  - 실제 시간은 몇 초라 균형 영향은 작다. 그래도 판정 r1 CS-01 '0 가중치 없음'과 다르고, LPT는 이 넷을 한 샤드에 함께 넣는다.
  - 제안: v0를 만들 때 하한(예: node × 폴더 중앙 node 시간, 또는 1 s)을 두고 보고 문장을 고친다. 구현 단위가 `scripts/ci_shard_weights.json`을 만들 때 고쳐도 되며, r3는 필요 없다고 본다.

6. 운영
- 읽기만 했다(경로 지정, 재귀 grep 0). 도구 사본은 이 폴더에서만 돌렸다. pytest·CI·네트워크 0, 쓰기는 이 폴더뿐이다.

## 구현 검토(root 하위 검토자 작성 원문, CHANGES_REQUESTED S3 2)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2 — CI-SHARDS 구현(pB, build/ci-shards/impl/ report 35c24ce2, candidate.diff ea6260da) 비작성자 검토(같은 root 하위 검토자, D06, 최종 승인 아님)

산출(이 폴더): check_diff.py·.out, tools/(runner.py, run.sh, check_plan.py), check_plan.out, tree/(git archive f73b4a8a LF + 후보 7파일), runs/(unit-lf.log·.xml, plan.out, shard-args-1.txt, shard-plan-1.json)

0. 묶음
- sha256.txt가 모두 맞다. report 35c24ce2, diff ea6260da다.
- candidate.diff를 f73b4a8a에 적용한 결과가 후보 7파일과 바이트가 같다. 문맥은 모두 맞고, CR은 0이다.
- 겹침이 없다.
  - f73b4a8a → f8a73fdf(TPOST)는 6파일을 바꾼다: library.py, 시험 셋(test_append_fencing, test_health_checkpoint_thread, test_health_post_commit_record), 문서 둘. root 메모의 "library.py와 시험 둘"보다 많지만, 어느 것도 후보와 겹치지 않는다.
  - core.yml(01b6081a)과 pyproject.toml(301c6051)은 f73b4a8a·f8a73fdf·c95dab89에서 같은 blob이다.
  - 새 파일 다섯은 c95dab89에 없다.
  - 그래서 후보는 main f8a73fdf와 사슬 머리 어디에도 그대로 얹힌다.

1. core.yml(PyYAML로도 해석해 구조 확인)
- job 9개: static-311/313, shard-311/313(matrix 1..4, fail-fast false), coverage-311/313(needs shard), core-311/313(needs 셋, if always()), optional-runtime.
- optional-runtime은 base와 바이트가 같다(S-10).
- 관문:
  - coverage는 if가 없어서 샤드가 하나라도 성공이 아니면 skipped다.
  - 집계 ci_gate.py는 needs 집합이 정확히 셋이고 셋 다 success일 때만 0이다. failure·cancelled·skipped, needs 빠짐·불일치는 모두 1이다(G 64칸 시험).
  - 샤드가 skip·cancel되면 관문을 통과할 수 없다. 'Re-run failed jobs'는 실패 샤드, coverage, 집계를 다시 돈다.
- 약해진 관문이 없다:
  - Python마다 ruff check, ruff format --check, mypy(src/recoryn scripts packaging), wheel이 static에서 돈다.
  - 샤드 pytest는 base의 -q -p no:cacheprovider -W error::ResourceWarning --durations=50 --cov=recoryn --cov-branch와 오프라인 env 셋을 그대로 쓴다. 바뀐 것은 --junitxml과 --cov-report=(빈 값)이다. pytest-cov 7.1은 빈 값을 보고 없음으로 처리하고 데이터는 저장한다.
  - 예산은 coverage job에서 본다: combine --keep(네 샤드 .coverage 경로) → report --show-missing --fail-under=85 → json → 바뀌지 않은 check_coverage.py. check_coverage.py는 키의 '\'를 '/'로 맞춰 묶음을 찾으므로 [tool.coverage.paths]가 키 모양을 바꾸어도 영향이 없다. 설치된 coverage 7.17.3 PathAliases.map도 canonical_filename으로 절대 경로를 다시 만든다.
- 시간 한도: static 20, shard 75, coverage 20, 집계 5분.
  - 75분은 느린 3.11 run(f2c5057e) 기준 샤드 33~34분의 약 2.2배다.
- artifact: core-<py>-s<i>, overwrite true, include-hidden-files true, if: always(), 7일 보존이다.
  - download는 pattern core-<py>-s*, path shards이고 merge-multiple을 쓰지 않는다. 그래서 shards/<이름>/.coverage가 된다. 결합 경로와 맞는다.
- pytest @파일: 설치된 pytest 9.2가 argparsing.py:509에서 fromfile_prefix_chars="@"를 쓴다. pwsh의 splatting은 따옴표로 피했다.
  - @파일이 펼쳐지지 않으면 pytest가 그 이름을 경로로 받아 '없음'(exit 4)으로 실패한다. 닫힌 쪽이다.
  - 이 경로는 로컬 시험에서 실행되지 않았고, CI run이 첫 실행이다.

2. scripts/ci_shard.py
- plan:
  - 결정적 LPT다. 큰 가중치 먼저, 동률은 경로 순서다. 샤드 선택은 (부하, 파일 수, 번호) 순이다.
  - 출력은 전역 순서의 부분열이다. 빈 샤드면 EMPTY_SHARD(exit 2)로 멈춘다.
  - 가중치 hash는 CRLF를 LF로 바꾼 bytes로 낸다. CRLF 사본으로 직접 재도 05e9e1189ad53911로 같다.
  - 가중치 표는 0 이하이거나 유한하지 않거나 bool이면 거부한다.
- verify:
  - 샤드 번호마다 정확히 하나여야 한다(MISSING_SHARD, DUPLICATE_SHARD). COUNT·WEIGHTS·COMMIT 불일치, MISSING_COVERAGE, MISSING_JUNIT, OVERLAP, UNASSIGNED, UNKNOWN을 본다.
  - 마지막으로 NODE_COUNT = Σ(junit testcase − 'collection skipped')를 collect-only의 '::' 줄 수와 비교한다(CS-02).
  - 'collection failure'는 COLLECTION_ERROR다.
  - coverage job은 모든 샤드가 성공했을 때만 돌기 때문에, 실패한 시험이 junit testcase를 둘로 만드는 경우는 셈에 들어오지 않는다.

3. 파일 분할(tools/check_plan.py: 순수 함수를 import해서 계산, pytest 없음)
- discover(tree)가 git ls-tree f73b4a8a의 tests 아래 test_*.py·*_test.py에 test_ci_shard.py를 더한 184개와 같다. norecurse 폴더 아래의 시험 파일은 없다.
- k=4 분할은 서로소이고 빠짐이 없다.
  - f73b4a8a + 후보: 46·46·46·46파일, 1980.0~1980.1 s
  - f8a73fdf + 후보: 47·46·46·46, 최장 2009.8 s = 33.5분
  - c95dab89 + 후보: 47·46·46·47, 34.0분
- 표에 없는 test_ci_shard.py는 default_s 118.6을 받는다. stale은 2, 1, 0이다.
- 나중에 생긴 가상의 새 파일도 정확히 한 샤드에 든다. pytest가 모으는데 계획에 없는 파일은 verify의 UNASSIGNED가 잡는다.
- plan 실행(한 번, 커밋 여유 5.21 GB):
  - 'CI-SHARD 1/4 files=46 weight=1980.0 total=7920.2 weights=05e9e1189ad53911 … stale=2'
  - 샤드 1 목록이 함수로 계산한 샤드 1과 같다.

4. 시험·사례 문서
- tests/unit/test_ci_shard.py를 LF tree에서 한 번 돌렸다(커밋 여유 5.21 GB): 116 passed in 4.43 s.
  - 피시험 ci_shard.py·ci_gate.py가 tree 안에서 왔다(REVIEW_ORIGIN inside_tree=True).
- 가중치 표: 185파일이다. r2와 다른 것은 CSR2-01의 넷(11.2·6.7·3.6·2.8 s)뿐이고 최소값은 0.2다.
- 사례 문서:
  - r2 case-space(676e3f9d)를 바이트 그대로 담고, 그 뒤에 '\n---\n\n'과 impl-notes.md를 바이트 그대로 붙였다.
  - CSR2-01의 틀린 두 문장(r2 보고, 설계 §3.4)은 구현 기록 §2가 원인(첫 진행 줄의 delta 0)과 함께 고친다.

5. root 도구
- job 이름(run당 15):
  - static (3.11/3.13)
  - core shard 1/4 … 4/4 (3.11/3.13)
  - core coverage (3.11/3.13)
  - core (3.11/3.13)
  - optional-runtime
- 샤드 pytest 출력은 job 'core shard i/4 (py)'의 단계 'Offline core tests (shard i/4)'에 있다. 머리 줄은 앞 단계 'Shard plan i/4'에 있다.
- 결합 보고(term-missing, TOTAL, 묶음 PASS·FAIL)는 'core coverage (py)'의 'Combined coverage budget'에 있다. 집계 'core (py)'에는 needs 결과 셋과 CI-GATE 줄만 있다.
- ci_job_log.py는 정확한 이름을 대조하므로 위 이름을 그대로 넘긴다. q-ci-read.py --jobs(per_page=30)에는 15개가 한 쪽에 든다. failed_steps로 샤드 실패와 결합 실패를 가른다.

6. 지적
- CIMPL-01(S3, 공개 문서와 시험의 불일치): 사례 문서에 그대로 담긴 r2 행 U-B08은 기대를 'work/weights-v0.json 값이 모두 > 0, default_s 손 literal 119'로 적는다.
  - 시험 test_u_b08은 커밋 표 scripts/ci_shard_weights.json과 118.6을 단언한다.
  - work/weights-v0.json에는 CSR2-01의 0.0 넷이 그대로 있다.
  - 구현 기록 §2·§3에는 이 바뀜이 없다.
  - 제안: 구현 기록에 한 줄을 더한다. 'U-B08은 커밋 표에 적용, default_s literal 118.6(설계의 119는 반올림)'.
- CIMPL-02(S3, workflow 이유의 실패 위험, 가능성은 낮고 실패하면 닫힌 쪽): 집계 job core (3.11/3.13)는 setup-python 없이 python scripts/ci_gate.py를 부른다. 그래서 runner image의 기본 PATH Python에 기댄다.
  - ci_gate.py 문법은 3.7 이상에서 돈다.
  - image에 python이 없거나 Store 별칭이면 관문이 실패한다. 이때 오류가 시험 실패처럼 보이지는 않고 'core (py)' 단계에서 난다.
  - 제안: 같은 고정 SHA의 setup-python(해당 Python 판)을 집계 job에 넣고, S-05·S-09 시험 문자열을 맞춘다.

7. 관찰(공개 전 root 확인)
- download-artifact fa0a91b8…(v4.1.8)는 pB가 적은 대로 미검증이다(네트워크 0).
  - 내 기억으로는 이 값이 v4.1.8이고 upload-artifact ea165f8d…가 v4.6.2다. 기억은 검증이 아니므로 공개 전에 ls-remote로 둘 다 대조하기를 권한다.
  - 같은 확인 때 두 artifact action(v4 계열, node20)의 runner 지원 상태도 본다. checkout과 setup-python은 v6이다.
- R-1(순서 의존): tests/conftest.py의 Qt 수명 규칙은 첫 Qt 모듈 이후 heap을 freeze한다. 샤드는 이 경계 앞뒤에 놓이는 시험을 바꾼다. 문제가 생기면 샤드 실패로 드러나므로 결과가 잘못 보이지는 않는다. A-01 비교(f73b4a8a run 51991853646과 node·결과·TOTAL)로 본다.
- pB가 보고한 자원 규칙 이탈(pytest 2·3회는 시작 직전 커밋 여유를 확인하지 않음)은 root가 처리할 몫이다.
- pB가 보고한 static 통과(ruff, format, mypy)는 실행 허가 밖이라 다시 돌리지 않았다. 첫 CI run의 static job이 근거다.

8. 운영
- 실행: 커밋 여유를 확인하고 test_ci_shard.py LF 한 번, plan 한 번만 돌렸다. 나머지는 import 계산과 YAML 해석뿐이다.
- 0인 것: 네트워크, CI, Git 쓰기, 재귀 grep. 쓰기는 이 폴더뿐이다.

## 구현 r2 재확인(root 하위 검토자 작성 원문, ACCEPTABLE S3 0)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — CI-SHARDS 구현 r2(pB, build/ci-shards/impl/r2/ report 29665d2d, candidate.diff 31267b02) 재확인(같은 root 하위 검토자, D06, 최종 승인 아님)

산출(이 폴더): check_diff.py·.out, tools/(runner.py, run.sh), tree/(git archive f8a73fdf LF + r2 후보 7파일), runs/unit-lf.log·.xml

0. 묶음
- sha256.txt가 모두 맞다.
- candidate.diff를 main f8a73fdf에 적용한 결과가 r2 후보 7파일과 바이트가 같다. 문맥은 모두 맞고 CR은 0이다.

1. r1 대비 바뀐 것(파일별 diff)
- pyproject.toml, ci_gate.py, ci_shard.py, ci_shard_weights.json: r1과 바이트가 같다.
- core.yml:
  - 바뀐 곳은 core-311과 core-313 두 곳뿐이다. 각 곳에서 checkout 다음에 세 줄을 넣었다: `actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1 # v6`와 python-version "3.11" 또는 "3.13".
  - 다른 job과 같은 고정 SHA다.
  - YAML 해석으로 본 집계 단계: checkout → setup-python(그 판) → Aggregate.
- test_ci_shard.py: S-09에 '고정 SHA setup-python + 그 판 + 바로 뒤 Aggregate' 문자열 단언 여섯 줄을 더했다.
  - 이 문자열은 r1 core.yml에 없고 r2에 있다(직접 확인). 그래서 단언이 r1을 거부한다.
- ci-shards-cases.md:
  - 1행 머리에 'decisions-r3'와 '§6 r2'를 더했다.
  - 끝에 impl-notes-r2.md를 바이트 그대로 붙였다(1,743 bytes). r1 본문은 그대로다.
- CIMPL-01 닫힘: §6 첫 줄에 'U-B08은 커밋 표(하한 뒤), default_s literal 118.6. 설계 행의 work/weights-v0.json·119는 하한 전 표와 반올림 값'이라고 적었다.
- CIMPL-02 닫힘: 위 setup-python 단계와 S-09 단언이다. 집계 시간 한도 5분은 toolcache 설치에 충분하다.
- §6의 action 고정 문장은 판정 r3의 root ls-remote 기록과 맞는다(v4.6.2 ea165f8d…, v4.1.8 fa0a91b8…).

2. 실행
- test_ci_shard.py LF 한 번(f8a73fdf + r2 후보, 시작 때 커밋 여유 4.91 GB): 116 passed in 4.81 s.
- 피시험 ci_shard.py와 ci_gate.py가 tree 안에서 왔다(inside_tree=True).
- 분할(f8a73fdf, 47·46·46·46, 최장 2009.8 s)은 r1 검토 §3에서 같은 가중치와 파일 집합으로 계산한 값과 같다. 이번에는 plan을 다시 돌리지 않았다.

3. 남은 관찰(r1 검토 §7 그대로, 차단 아님)
- 두 artifact action의 node20 실행 상태와 conftest gc.freeze에 따른 순서 의존은 첫 샤드 run의 A-01에서 본다(판정 r3).

4. 운영
- 쓰기는 이 폴더뿐이다. 네트워크, CI, Git 쓰기는 0이다.
