# GC-P03 CI core 작업 시간 상한과 느린 시험 기록 검토

- 작성: rcy-claude-pa(root 배정 r293). 판정: `build/ci-time-budget/decisions-r1.json`(채택 `adopt_now`). 분석: `build/ci-time-budget/proposal.md`.
- 비작성자 검토: root 하위 docs 검토자(D06 같은 모델, 최종 승인 아님). 원문은 아래 §2이고 `build/orchestrator-resource/docs-review-r1/report.md` §4s에서 그대로 옮겼다(sha256 `04e220b873f02a71`).
- 이 문서는 root가 생성기로 만들었다. 작성자 보고 `build/gc-p03/report.md` sha256 `51e73fe855004b39`, 후보 `core.yml` sha256 `eb7c3325785d27ca`, 기준 `core.yml` sha256 `b353352484f3201a`(main `1872e6c`와 공개 부모 `1822c69`가 같다).

## 1. 바뀐 것과 이유

- `.github/workflows/core.yml` 한 파일이다.
  - core job `timeout-minutes` 120 → 150. 기존 GC-P01·GC-P02 주석 뒤에 근거 주석 6줄을 더했다.
  - core pytest 단계에 `--durations=50`을 더했다(`-W error::ResourceWarning` 뒤, `--cov` 앞). coverage·fail-under·`coverage.json`·종료 코드는 바뀌지 않는다.
- 이유(분석 요지): 12-24 run들은 시험 수가 거의 같은데(약 32,600~32,900) core 3.11 pytest가 runner에 따라 53~113분, 3.13이 60~77분이었다. `10820e2b`의 3.11 job은 약 70분이었다. 120분을 위협하는 것은 시험 수보다 run 사이 편차이고, 편차는 소수의 무거운 자리에 몰린다. 30분은 G-P09a a-3 전 job 분할까지의 임시 여유이고, durations 기록으로 무거운 시험을 고치는 후속 단위를 고른다.
- 보류(판정 r1): coverage를 한 Python 버전에서만 재는 안은 bundle 예산이 버전과 무관하다는 근거를 본 뒤 정한다. job 분할은 G-P09a a-3 전이다.
- 위험: TEST-RESIDUAL-GUARD가 들어오기 전까지는 `4eea3ec`·`dd16430`처럼 남은 non-daemon thread가 종료를 막는 run이 120분이 아니라 150분 한도까지 runner를 쓴다.

## 2. 비작성자 검토 원문(§4s)

## 4s. GC-P03 core.yml 후보(작성 pA, 결과 파일 `check_gcp03.*`, `before-gcp03.txt`)

- ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0.
- 기계 검사
  - gc-p03의 sha256.txt 7/7이 맞다. 그 폴더에는 쓰지 않았고, make_candidate는 돌리지 않고 코드만 읽었다.
  - 후보 `eb7c3325`는 ASCII·LF이고 탭·줄 끝 공백 0, 끝 개행 하나다.
  - candidate.diff `61f73e35`는 기준→후보를 다시 계산한 unified diff와 본문이 같다.
- 항목 1(diff 범위): 맞다.
  - 텍스트로 본 변경은 둘뿐이다: 18행(주석 6줄 + `timeout-minutes` 120 → 150)과 48행(run에 `--durations=50` 하나).
  - PyYAML로 두 파일을 읽고 후보의 timeout과 run만 기준으로 되돌리면 기준과 같다.
  - 최상위 키, optional-runtime job 전체(timeout 20), core의 runs-on·strategy·matrix(3.11·3.13), 9단계의 이름·env, action pin 4개(checkout `d23441a4`, setup-python `ece7cb06`)는 그대로다.
- 항목 2(`--durations=50` 자리): 맞다.
  - `-W error::ResourceWarning` 바로 뒤, `--cov=recoryn` 앞에 들어갔다. 토큰 13 → 14이고 기존 순서는 그대로다.
  - pytest 옵션이라 자리가 coverage·fail-under·종료 코드·coverage.json(다음 단계 check_coverage.py 입력)에 영향을 주지 않는다. pyproject addopts에도 durations가 없어 겹치지 않는다.
  - 출력 형식(머리줄 + 50행, coverage 보고 뒤·요약 줄 앞)은 verify.json K4와 같고 받아들일 만하다.
- 항목 3(주석 사실): 맞다.
  - 12-24 로그에서 시험 수는 32,585~32,925다('약 32,600~32,900').
  - 3.11 pytest는 53.2분(810bec5)~112.5분(c3cc072 1:52:28)이고, 3.13은 60.3분(4eea)~76.5분(dd16)이다. '53 to 113', '60 to 77'은 관측을 모두 감싸는 범위다(위쪽은 올림).
  - 10820e2b 3.11은 pytest 1:08:41이고, job은 08:19:51~09:29:47 = 69분 56초로 '약 70분'이 맞다.
  - 새 주석에 run id는 없고, commit `10820e2b`는 실재한다. 'G-P09a a-3 전 분할'과 `--durations=50`은 판정 r1과 같다.
  - 줄 너비는 최대 78로 100 이하이고, 기존 주석(최대 80, 같은 `    # ` 들여쓰기, 측정 사실·id 양식)과 맞는다.
- 항목 4: 맞다.
  - 1822c692(= 1872e6c → 204a880 → f04acb9 → 39a50de → 1822c69)의 core.yml blob은 기준 `b3533524`와 bytes가 같다. 1872e6c6·f04acb9d·39a50dee도 같다.
  - 1872e6c6..1822c692에서 core.yml을 바꾼 commit은 0이다.
- 항목 5(정지 비용): 보고 §4가 이미 "정지 run 하나가 최대 150분(지금 120분)"이라고 적는다.
  - 주석은 150의 이유와 끝 조건(a-3 전 분할)만 적으면 되므로 더할 필요가 없다.
  - 대신 공개 메시지나 검토 문서에 한 줄 있으면 좋다: 4eea3ec3·dd16430c처럼 요약 뒤 남은 non-daemon worker가 종료를 막으면 이제 150분을 다 쓰고, TEST-RESIDUAL-GUARD가 이것을 빠른 실패로 바꾼다. R1이 non-daemon 건강 thread를 더한 뒤라 더 그렇다.
- 관찰(집계 안 함)
  - 보고와 verify.json의 줄 수 '80 → 86'은 split 원소 수다. 실제 줄(LF 수)은 79 → 85다.
  - 판정 r1의 입력 proposal sha는 `52c3cdc1`인데 지금 파일은 `28767fba`다(판정 뒤 c3cc072 행 등이 더해짐). 주석의 수치는 지금 판과 판정 문구 모두와 맞는다. 검토 문서가 근거 hash를 고정한다면 지금 판을 적고 이 개정을 밝히는 편이 좋다.
  - `--durations=50`은 가장 느린 50개 단계만 남긴다. 제안이 본 '무거운 줄'(5~10 s 시험 수십 개)의 합은 다 드러나지 않을 수 있다. 제안 O3의 `--durations-min=5` 변형은 판정이 택하지 않았다.
  - 주석의 `build/…` 경로는 저장소에 없다. 보고가 밝힌 대로 판정 id로 바꿀지는 root가 정한다.

## 3. 미검증

- 이 commit 자체의 CI(core 3.11·3.13, optional-runtime)가 증거다. durations 출력은 CI 로그에서 처음 확인한다.
