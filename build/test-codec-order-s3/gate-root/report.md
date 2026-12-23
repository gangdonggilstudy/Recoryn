PASS — TEST-CODEC-ORDER-S3 root HEAVY 게이트, 정확 tree e76cf56(LF·CRLF).
- 세 모듈 B는 LF·CRLF 각 1112 passed다(실패·오류·skip 0).
- 진단 r06형 순서(U2 5 module 뒤 36 node, 710 node)는 BASE r06과 node 단위로 같은 순서였고 710 passed다(BASE는 36 FAIL / 674 PASS).
- 신규 모듈은 LF·CRLF 각 18 passed다.

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 `summary.json` 8862b51f…다(commit e76cf56, branch_matches True). 본문은 반환 보고를 줄 단위로 옮긴 것이다.

# TEST-CODEC-ORDER-S3 root HEAVY 게이트 보고

- **실행자:** rcy-claude04(root)가 맡긴 비작성자 게이트 하위 에이전트다. 작성자는 rcy-claude-pb, 검토자는 rcy-claude-pa다. 이 결과는 게이트 실행 근거일 뿐이며 단독 최종 승인이 아니다.
- **쓰기 범위:** `build/test-codec-order-s3/gate-root/`뿐이다. repo src·tests·docs 수정, git 쓰기, herdr, 네트워크, 자동 메모리 쓰기는 0이다. `git status --short`는 시작 시점과 같다(기존 untracked 4개).
- **환경:** Windows 11, Python 3.13.1, pytest 9.2.0, PySide6/shiboken6 6.12.0, `QT_QPA_PLATFORM=offscreen`
- **실행 규칙:** 시험 프로세스는 한 번에 1개씩 순차로 돌렸다. 매 프로세스 직전에 메모리를 확인했고(RAM ≥ 6 GB, commit ≥ 2 GB), 대기나 중단은 없었다.

## 1. 실행 결과

| label | tree | 대상 | 결과(junit) | wall s | 직전 RAM / commit free (GB) |
| --- | --- | --- | --- | --- | --- |
| b-lf | LF | property `test_management_wire_case_space` + unit `test_schema_catalog` + unit `test_management_wire_api` | 1112 passed, 0/0/0 (rc 0) | 15.3 | 13.47 / 9.65 |
| b-crlf | CRLF | 같은 3 module | 1112 passed, 0/0/0 (rc 0) | 15.5 | 13.76 / 10.14 |
| new-lf | LF | `tests/integration/test_management_codec_no_io.py` | 18 passed (rc 0) | 4.7 | 13.42 / 9.99 |
| new-crlf | CRLF | 같은 module | 18 passed (rc 0) | 4.7 | 13.41 / 9.86 |
| r06-lf | LF | U2 5 module + 36 node(`u2obs17-nodes.txt`), U2형 환경, 탐지 probe 켬 | 710 passed (rc 0) | 240.1 | 13.08 / 8.77 |
| r06-lf-nodetect(보조) | LF | 같은 선택, 탐지 probe 끔 | 710 passed (rc 0) | 250.1 | 14.21 / 10.51 |

- 모든 실행의 stderr는 0 byte다.
- 공통 인자: `-q -p no:cacheprovider -W error::ResourceWarning --junitxml`
- 공통 환경: `PYTHONPATH=<tree>/src`, TEMP·TMP는 gate-root 안, `PYTEST_ADDOPTS` 제거
- **제품 출처 확인.** `test_schema_catalog.py:5677-5678`이 import된 `schema.py`의 LF sha를 rebinding `current_source_sha256`(`5b3696bd…` = 후보)와 대조하고, 이 시험이 통과했다. 따라서 import된 것은 후보 사본이다.

## 2. r06형 순서 재구성

- **근거:**
  - 진단 `report.md` §2 r06 행
  - `runs/r06-integ-then-36.json`: argv, python, u2env, sys_path, calls 710개
  - `u2obs17-nodes.txt` d356956d…(36행)
  - `probes/run_node.py` 65ad4a08…
- **선택:** 5 module 뒤에 36 node를 같은 순서로 두었다. 5 module은 `test_job_publication`, `test_deletion_history_authority`, `test_unfinished_recovery`, `test_append_fencing`, `test_pending_deletion_restart`다.
- **해석기와 환경:**
  - 물리 Python 3.13을 `-I -B`로 실행했다.
  - `CODEC_PROBE_U2ENV`는 .venv site-packages로 두었다.
  - 탐지 probe는 BASE와 같이 켰다.
- **실행 순서 대조(`runs/r06-lf-compare.json`):**
  - collected는 710으로 BASE와 같다.
  - 실행 순서 sha256 `1f54802c…`가 BASE와 같다.
  - 마지막 36개는 `u2obs17-nodes.txt`와 같다.
  - BASE의 failed 36이 이번에는 모두 passed다.
- **실패 조건 성립 확인:**
  - GS11-X-UI-initial 뒤에 `builtins.__import__`가 `__feature_import__`로 바뀌었다. BASE와 같다.
  - 그런데도 `encodings.utf_16_le`는 끝까지 적재되지 않았다.
  - recoryn module 66개는 모두 tree에서 왔다.
- **BASE와 다른 점(결과 영향 없음으로 판단):**
  - run_node.py는 현재 판이다. BASE 판의 원문은 남아 있지 않다.
  - junitxml을 추가했다.
  - tree가 e76cf56이다. 5 module과 API 시험은 4d7b297과 diff 0이다.
- **보조 실행:** probe를 끄고 한 번 더 돌렸다. 710 passed, codec 적재 0이다.

## 3. 정확 tree 검증

- **commit:** `git cat-file -e e76cf56^{commit}` 성공. `task/test-codec-order-s3-publish-r2`가 같은 SHA이고, parent는 ceed858이다.
- **LF tree:**
  - `git -c core.autocrlf=false archive`로 만들었다.
  - 파일 482개가 ls-tree와 같고, 모든 blob sha1이 일치한다.
- **CRLF tree:**
  - `git -c core.autocrlf=true archive`로 만들었고, 418개가 변환됐다(.py 242, .md 162 등).
  - `-text` 지정 35개와 binary는 변환하지 않았다.
  - LF로 되돌리면 LF tree와 차이가 0이다.
- **CODEC 4파일:** LF sha256과 크기가 manifest와 모두 일치한다.
  - schema.py 5b3696bd…
  - fixture ea7d7d14…(-text, LF 유지)
  - catalog 시험 4c108117…
  - 무I/O 시험 2ca7e0bf…

## 4. 한계

- 지정된 세 묶음만 돌렸다. 전체 suite, coverage, 원격 CI, wheel, mypy·ruff, 변이 MX-1·MX-2는 실행하지 않았다.
- r06형은 LF tree에서만 돌렸다.
- U2형 환경은 run_node.py 현재 판으로 재현했다.
- 실측 환경은 Python 3.13.1, shiboken6 6.12.0, 이 장비뿐이다. frozen 앱은 실측하지 않았다.
- **정리:**
  - 지운 것: 추출 tree, tar, TEMP
  - 남긴 것: logs, junit, runs, summary.json, scripts(gate.py fcc6936a…, compare_order.py 5a739d1e…, run_node.py 65ad4a08…)
