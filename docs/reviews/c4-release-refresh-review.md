# C4 릴리스 준비물 문서 갱신(C4-DOCS) 검토

이 문서는 비작성자 검토 보고 둘을 바이트 그대로 싣는다(원문 모두 LF). 실린 검토 r1 `build/c4-release-refresh/review-pb-r1/report.md`와 재확인 r2 `build/c4-release-refresh/review-pb-r2/report.md`는 둘 다 검토자 rcy-claude-pb(pB)가 직접 쓴 파일이다. 두 보고의 운영 절은 쓰기를 각자의 `review-pb-r*/` 폴더(이 보고, 도구, 검증 JSON, `runs/`)뿐이라고 적고, scratch는 따로 지운다고 적는다. 실린 것 가운데 root가 저장한 사본은 없고, 두 원문 어디에도 'root 저장 메모'가 없다. 이 둘째 판을 낳은 docs 검토 r1(`build/orchestrator-resource/docs-review-r1/report.md` §4j)은 root가 하위 docs 검토자의 반환 본문을 저장한 사본이라 첫머리에 'root 저장 메모'가 있다. 이 문서는 그것을 싣지 않는다. 여러 단위의 절을 이어 쓰는 파일이라 sha 없이 경로와 절로만 가리킨다. r2 bytes는 판정 r1(`build/c4-release-refresh/decisions-r1.json`)이 입력으로 적은 sha(`936aa71c838604bc`)와 같다. r1 bytes는 작성자 r2 보고 §0과 재확인 r2 §0이 적은 sha(`d8608332fa27729e`)와 같다. 작성자 rcy-claude-p8(p8)의 보고 둘(r1 `build/c4-release-refresh/report.md`, r2 `build/c4-release-refresh/r2/report.md`)은 싣지 않고 아래 증거 목록에 sha로만 적는다. 원문이 가리키는 증거(`tools/`, `runs/`, `verify-locks.json`, `verify-r2.json`, `candidate/`)는 `build/c4-release-refresh/`의 작업 기록이며 저장소에 없다.

이 commit은 C4 릴리스 준비물 갱신 가운데 문서 절반(C4-DOCS)만 공개한다. 바꾸는 파일은 `docs/implementation/release-checklist.md`, `docs/implementation/product-results.md`와 이 검토 문서다. 판정 r1(root, 2026-12-25T06:46:32Z)은 단위를 나눴다. 요구 파일 hash lock 묶음 C4-LOCK(`requirements-dev.txt`·`requirements-desktop.txt`·`requirements-release.txt`·`README.md`·`.github/workflows/core.yml`)은 미뤘다. coverage 7.17.3, hypothesis 6.170.15, mypy 1.20.2, numpy 2.3.5의 cp311 hash를 lock에 넣기 전에는 core 3.11 job이 `--require-hashes` 설치에서 실패하기 때문이다. 판정이 적은 다음 순서는 이렇다. root가 그 네 cp311 win_amd64(또는 pure-Python) wheel의 sha256 값을 PyPI release metadata에서 읽는다(패키지를 저장소로 내려받지 않는다). p8이 lock을 고치고 pB가 재확인한다. 묶음의 정확한 commit CI가 증거이고, 공개는 그 CI를 기다린다. 그래서 이 commit은 요구 파일·README·워크플로를 바꾸지 않는다. 부모 `.github/workflows/core.yml`의 core와 optional-runtime 두 job은 모두 `python -m pip install -r requirements-dev.txt`로 hash 없이 설치한다. 부모 `requirements-dev.txt`의 끝 줄은 `-e .`이고 `--hash`가 없으며, `requirements-release.txt`는 부모에 없다. 이 생성기가 이를 부모에서 확인했다. r2 후보의 C4-LOCK 파일 다섯은 아래 목록에 sha로만 적는다.

이 commit은 C4-DOCS의 둘째 판이다. 첫 판 `456ce99`(branch `task/c4-docs-publish`, 부모 `42e23f4`)은 p8의 r2 문서 bytes를 공개 후보로 올렸다. root가 띄운 비작성자 docs 검토 r1은 그 commit을 CHANGES_REQUESTED, S0 0 / S1 0 / S2 0 / S3 1로 판정했다(§4j). 지적 C4-DR-01은 product-results 새 절의 `bb1192a` 문장이다. 그 문장은 G-P08b r4(`28fd955`)의 G-P08b 제품 결함 수정까지 시간·순서에 기대는 시험 행의 일로 읽히게 했고, `bb1192a`의 core 3.13 실패(G17-R-02)를 빠뜨렸다. 부모의 `docs/reviews/g-p08b-r4-review.md`는 `bb1192a`의 CI에서 G17-R-02가 3.11·3.13 모두 실패했다고 적고(5행), 그 원인을 미기록 사건 상한(원인 1, 7행)과 G-P08b 제품 결함(원인 2, 9행) 둘로 적으며, CI 실패가 어느 쪽이었는지는 미검증이라고 적는다. 이 생성기가 그 줄들을 확인했다.

그래서 root가 r2 위에 편집 r3(`build/c4-release-refresh/r3/make_r3.py`)를 만들었다. r3는 r2에 한 번씩만 맞는 바꿈 둘을 더한 것뿐이다. 하나는 C4-DR-01이다. product-results 94행을 '`bb1192a` core 3.11 2 failed(G04-HU2-D08, G17-R-02)·core 3.13 1 failed(G17-R-02)다. CI-TIMING-04b(`4bac3b4`)와 CI-TIMING-05-FIX(`600d831`)는 시간·순서에 기대는 시험 행을 고쳤고, G-P08b r4(`28fd955`)는 G17-R 시험 판정과 함께 G-P08b 제품 결함을 고쳤다(CI 실패가 어느 원인이었는지는 미검증)'로 고치고, G-P08b r4 검토 링크를 더한다. 다른 하나는 pB r2의 n-1이다. checklist 105행의 `--output '<결과 JSON>'`을 `--output '<새 결과 폴더>'`로 고친다. 이 생성기는 `make_r3.py`의 EDITS를 AST로 읽어 자기 사본과 같음을 확인했다. 그 바꿈을 r2 bytes에 다시 적용한 결과가 r3 bytes와 같고, 두 문서 모두 r2 대비 바뀐 줄이 하나(+1/−1)다. 이 두 변경은 docs 검토 뒤의 root 편집이며, 작성자 p8도 검토자 pB도 검토하지 않았다. docs 재확인이 이를 본다. 아래에 실린 pB의 두 보고는 r2 후보를 대상으로 쓴 것이다.

두 문서에서 lock의 지금 상태를 적는 문장은 셋이다. checklist §3의 '전이 패키지 hash lock(R3): 아직 0건이다(§6)', §6 R3 행의 '0건. 요구 파일·README·CI를 함께 바꾸는 `--hash` 안과 릴리스 빌드 lock 초안은 C4 산출이다(root 결정 대기)', product-results 구현 추적 표 '진단·보존·패키지' 행의 남은 게이트 '전이 wheel hash lock(R3)'이다. 셋 다 lock 묶음이 없는 부모 위에서 맞다. 묶음을 적용했거나 채택했다고 적은 문장, CI나 README가 hash로 설치한다고 적은 문장은 없다. 이 생성기가 두 문서에서 `require-hashes`·`--hash`·`hash lock`·`README`·`requirements-`·`core.yml`·`no-build-isolation`·`-e .`·`setuptools`·`cp311`·`C4`를 담은 줄을 모두 모았고, 위 셋과 다음 셋, 모두 6줄뿐이다. checklist §3의 CTranslate2 빌드 스크립트 문장(빌드 의존 4개 pybind11·setuptools·wheel·packaging을 `--require-hashes`로 받는다)은 부모 `scripts/build_ctranslate2_cpu.py`의 `BUILD_DEPS` 넷과 `pip download --require-hashes`로 맞고, lock 묶음과 무관하다. §5의 'lint·format·타입 검사는 CI(`.github/workflows/core.yml`)와 같은 명령이다'는 부모 `core.yml`의 ruff check·ruff format·mypy 명령과 같다. C4-LOCK 후보 `core.yml`도 그 세 명령을 그대로 둔다. §8 이력의 '모든 전이 패키지의 wheel hash lock과 깨끗한 빌드 commit은 root의 후속 게이트다.'는 2026-11-14 원문이다. R3 행의 'root 결정 대기'는 판정 r1 전에 쓴 문구다. 판정 r1 뒤의 상태는 '네 cp311 hash와 묶음 CI를 기다리며 미룸'이다. 'C4 산출'은 저장소 밖 `build/c4-release-refresh/`의 기록이다. r3도 이 lock 문구는 고치지 않았다.

checklist는 B23 제출(`30703fe`, 2026-11-14) 뒤 바뀐 적이 없었다. 부모 판의 제목은 'B23 Windows 개발 후보 패키징 체크리스트'이고, 상태 줄은 'REVIEW_READY — 자체 검증 및 BR42의 두 발견 RECHECKED, root 통합 대기.'로 시작한다. 새 판은 §1~§7에 기준 main `42e23f41`의 현재 상태를 쓴다. L-P02~L-P08을 반영한 배포물 구성, 빌더, 빌드 입력 pin 12개, 산출물과 provenance 게이트, 시험·빌드 명령, 남은 게이트 R1~R11, 저장소에 기록된 최근 후보다. 옛 본문은 §8 이력으로 둔다. 이 생성기가 보면, 부모 판의 첫 `## ` 제목(옛 6행)부터 끝까지에서 `## ` 제목만 `### `로 바꾼 bytes가 새 판의 끝에 정확히 한 번 있다. 부모 대비 지운 9줄은 옛 머리 3줄(제목, 상태 줄, 작성자 문단)과 `###`로 내린 제목 6줄이다. §8.0 표의 다섯 파일 값은 부모 blob의 LF SHA256, `30703fe` blob SHA256의 앞 8자리, 부모에서의 마지막 변경 commit과 같다. product-results에서 지운 11줄은 상태 줄, 환경 2줄, 구현 추적 표 4행(AI 어댑터, 녹음·전사·요약 UI, 로컬 추론 격리, 진단·보존·패키지), dev2 두 절의 제목, 외부 검증 두 문단이고, 각각 고친 줄로 바뀌었다. 더한 것은 그 고친 줄과, dev2 패키지 절 머리의 이력 표시 문단, 새 절 'L-P02~L-P08 뒤의 패키지(기준 main `42e23f41`)'다. 부모 대비 줄 수는 checklist +160/−9, product-results +30/−11다. 셈은 `git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값이고, LF로 나눈 줄의 difflib 셈과 같다.

작성은 p8이다. r1(root 배정 r254, 기준 `b14bf09a`)이 두 문서 후보와 요구 파일 lock 안을 냈다. pB의 검토 r1(root 배정 r257)은 CHANGES_REQUESTED, OPEN S0 0 · S1 0 · S2 0 · S3 4이고, 수에 넣지 않는 경미 10건을 더했다. 문서에 걸린 지적은 PB-C4-03(두 문서의 기준 표기 `b14bf09a`, product-results '최근 기록된 수치'의 낡음과 빠진 main CI 실패 기록), PB-C4-04(L-P06 int8 MKL→oneDNN 남은 위험 누락)와 경미 m-1~m-10이다. PB-C4-01(릴리스 lock 초안에 `desktop` extra 누락)과 PB-C4-02(요구 파일 lock·README·CI는 함께만 바뀌어야 함)는 C4-LOCK 쪽이다. r2(root 배정 r264, 기준 `42e23f41`)가 넷과 경미 10건을 반영했다. 검토가 든 `c3cc072`는 main 조상이 아니어서 r2가 main CI 기록에서 뺐다. 이 생성기도 `c3cc072`가 부모의 조상이 아님을 확인했다. pB의 재확인 r2(root 배정 r265)는 ACCEPTABLE, OPEN S0 0 · S1 0 · S2 0 · S3 0이다. 지적 넷과 경미 10건이 모두 닫혔다고 보았고, `c3cc072` 지적은 자기 r1의 잘못이라고 적었다. 판정 r1은 이 재확인을 입력으로 받아 단위를 나눴다.

재확인 r2가 남긴 열린 항목은 셋이었다. 판정 r1은 O-2를 C4-LOCK을 미룬 이유로 삼았고, O-1 가운데 결정 1과 결정 2의 lock 파일을 C4-LOCK에 넣었다. n-1은 판정 r1이 다루지 않았고, root 편집 r3가 고쳤다.

n-1(경미, 수에 넣지 않음, r3에서 고침): r2 checklist 105행의 `python scripts/gpu_frozen_smoke.py … --output '<결과 JSON>'`에서 `--output`은 JSON 파일이 아니라 새 폴더다. 부모 `scripts/gpu_frozen_smoke.py` 227행이 `options.output.mkdir(parents=True)`이고(폴더가 이미 있으면 실패), 그 안에 `model-small/`, `probe.stderr.log`, `gpu-smoke.json`을 쓴다. 이 생성기가 그 줄들을 확인했다. 재확인 r2는 자리표시를 '<새 결과 폴더>'로 바꾸는 것이 정확하다고 적었고, r3가 그대로 바꿨다. 이 commit이 공개하는 105행은 `--output '<새 결과 폴더>'`이고, '<결과 JSON>'은 문서에 없다.

O-1: r2 보고 §3의 '남는 것' 둘과 §5의 root 결정 여섯은 이 단위의 차단 사항이 아니다. 남는 것은 optional-runtime 둘째 줄 `pip install '.[local-ai,packaging,diarization]'`이 hash 없이 남는다는 것(부모 `core.yml`에 있고 C4-LOCK 후보도 그대로 둔다)과, README의 `pip install -e '.[desktop]'`가 hash 모드가 아니라는 것(부모 README 31행)이다. 판정 r1은 결정 1(요구 파일·README·CI 묶음)과 결정 2의 릴리스 lock 파일(`requirements-release.txt`)을 C4-LOCK에 넣어 미뤘다. 결정 2에 딸린 빌더 코드 변경(lock hash를 provenance 게이트로 기록, r2 보고는 이 단위 밖이라 적음), 결정 3(optional-runtime extras 설치를 잠글지), 결정 4(`local-ai` extra의 `av==16.1.0`·PyPI `ctranslate2==4.9.0`, 부모 `pyproject.toml`에 있음), 결정 5(r2 보고가 든 두 문서 밖 `license-results.md`·`license-review.md`의 낡은 문장), 결정 6(현재 main frozen 빌드, HEAVY)은 판정 r1에 없다.

O-2: cp311 hash 넷은 아직 없다. 재확인 r2는 네트워크 승인 대기라고 적었고, 판정 r1은 root가 PyPI release metadata에서 읽기로 정했다. 그 전에 묶음을 공개하면 core 3.11이 해석 단계에서 실패한다. 판정 r1이 이 이유로 C4-LOCK을 미뤘다.

검토 r1의 관찰 O-1(R5의 '두 EXE attribution `REVIEW_REQUIRED`'는 L01(dev2) 기록에 근거하고, L-P06 후보의 `native-origins.json`은 저장소에 없어 확인하지 못함)은 r2가 다시 다루지 않았다. 공개하는 R5 행은 그 문구 그대로다.

product-results의 CI 기록은 '고른 대표값'이고, 부모의 저장소 문서에 있는 기록만 든다. 저장소 밖 판정 `build/orchestrator-resource/decision-ci-flake-r7.json`은 `600d831`(CI-TIMING-05-FIX)의 CI에서도 core3.11의 다른 행 하나(`test_management_lane_map_audit`, `WRITER_ACK_PENDING`)가 실패했다고 적었다. 부모의 `docs`에는 그 기록과 처리 단위 CI-TIMING-06-FIX가 없다('CI-TIMING-06'이 0건). 그래서 문서가 CI-TIMING-05-FIX(`600d831`)를 시험 행을 고친 단위로 드는 것은 앞의 실패를 다뤘다는 뜻이고, `600d831`의 CI가 모두 통과했다는 뜻이 아니다. 문서도 '현재 main `42e23f41` 자체의 CI 결과는 저장소 문서에 없다'고 적는다.

- 부모 대조: 부모 `42e23f4`는 U2-FOLLOWUP-S3 공개 commit이고, 판정 r1이 정한 main 자리다. 두 문서의 부모 blob(`ddcd6581f5`, `75298ef237`)은 `b14bf09a`의 blob과 같고, 두 파일의 마지막 변경은 `30703fe`다. r1 후보는 `b14bf09` blob에서(`tools/make_docs.py`), r2 후보는 r1 후보를 고쳐(`r2/tools/make_r2.py`) 만들었다. r2 보고 §0의 기준은 main `42e23f41`이다. r3는 r2에 root 바꿈 둘을 더해(`r3/make_r3.py`) 만들었다. `b14bf09a`에서 부모까지 바뀐 경로는 문서 2개(`docs/reviews/u2-followup-s3-review.md`, `docs/testing/g04-unfinished-session-cases.md`)와 시험 2개뿐이다(r2 보고 §0과 같음). 이 검토 문서는 부모에 없는 새 파일이다. 공개 경로는 셋이고, `src/`·`tests/`·`packaging/`·`scripts/`·`.github/` 아래 경로, 요구 파일, `README.md`, `pyproject.toml`이 없다. 부모의 `src`·`tests`·`scripts`·`packaging`·`.github`에서 두 문서 이름을 읽는 파일은 없다.
- 공개 위치: 판정 r1은 이 공개가 막혀 있는 commit 사슬('blocked R3 chain')과 겹치지 않고, 그 사슬은 그때의 main 위에서 다시 자른다고 적었다. 로컬의 DEF-G15-R3(`4eea3ec`)·CI-TIMING-06-FIX(`dd16430`) 공개 commit 둘은 `42e23f4` 위에 있고, `42e23f4`에서 11경로를 바꾸며 이 commit의 세 경로는 그 안에 없다.
- 공개하는 두 문서: `build/c4-release-refresh/r3/candidate/`의 bytes 그대로다(checklist `1a0817b0`, product-results `4e8734e2`). 그 바탕인 r2 후보의 sha는 r2 `sha256.txt`, r2 보고 §2, 재확인 r2 §0의 값(checklist `9cfbc141`, product-results `fb7fd20e`)과 같다. 첫 판 `456ce99`의 두 문서 blob은 r2 bytes와 같다. r1 후보(checklist `3267011d`, product-results `decd4077`)는 r1 `sha256.txt`와 같다.
- 문서 사실 대조: pB r1은 읽기 전용 하위 에이전트로 checklist §1~§7의 약 78개 주장, §7의 L-P06·L-P08 값 18개, product-results 약 25건을 `42e23f41` 원문과 대조했고, 주요 지적은 직접 원문으로 다시 확인했다. pB r2는 추가 기록(CI 실패 셋, coverage 94.25%/88.25%)과 인용 원문을 대조했다. pB의 대조는 r2 후보가 대상이고, r3의 두 줄은 보지 않았다. docs 검토 r1은 첫 판의 C4-DR-01 밖 사실이 기록과 같다고 적었다. 이 생성기가 다시 확인한 것은 다음이다. 문서가 든 commit 18개가 모두 부모의 조상이다. checklist §1 표의 L-P02~L-P08 commit 7개는 제목에 그 단위 이름이 있고 표가 든 파일을 바꿨다. 두 문서의 상대 링크 14개가 모두 부모에 있다. 그리고 위에 적은 §8 이력 bytes와 §8.0 표, §5 명령과 CI의 대조, §3의 빌드 스크립트, 판정기 227행, C4-DR-01 문장과 G-P08b r4 검토의 대조다. L-P06·L-P08 수치·hash를 `license-results.md`와 다시 대조하지 않았고, 빌드 입력 62파일도 다시 세지 않았다.
- 판정 r1(`9b23d9ba`, root): C4-DOCS를 main `42e23f41` 위 문서만의 commit으로 지금 공개하고, C4-LOCK은 위처럼 미룬다.
- 실행 범위: 이 단위는 문서와 lock 후보만 다뤘다. r2 보고와 두 검토는 pytest 0을 적었다. 네트워크는 작성자 r1('네트워크·다운로드·Git 쓰기는 하지 않았다'), r2(`PIP_NO_INDEX=1`), 두 검토(`--no-index`·`PIP_NO_INDEX=1`) 모두 0이라고 적었다. 이 commit은 문서만 바꾸며, 이 commit의 정확한 tree 위 실행은 이 commit의 CI가 처음이다.
- 검토자와 작성자: 실린 두 보고의 검토자 pB는 이 단위의 작성자가 아니고, 작성자 p8은 두 판을 검토하지 않았다. r3의 두 줄은 root가 docs 검토 뒤에 쓴 편집이고, p8도 pB도 검토하지 않았다(docs 재확인 몫). 모두 Claude이므로 D06 예외다.
- 미검증: r3 두 줄의 비작성자 검토(docs 재확인 몫), 현재 main으로 만든 frozen 빌드와 그 smoke(R1), cp311 hash 넷과 C4-LOCK 묶음의 CI, 부모 `42e23f41` 자체의 CI 결과(저장소 문서에 없음), G17-R-02 CI 실패의 원인(G-P08b r4 검토의 미검증), Windows 실장비.

- 비작성자 검토 r1(rcy-claude-pb, root 배정 r257, CHANGES_REQUESTED S3 4, 검토자가 쓴 파일): `build/c4-release-refresh/review-pb-r1/report.md` SHA256 `d8608332fa27729ec7a8f6371221fff9e4fa9e75b293d72328922582a1d87261`.
- 비작성자 재확인 r2(rcy-claude-pb, root 배정 r265, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/c4-release-refresh/review-pb-r2/report.md` SHA256 `936aa71c838604bc95b84770eb9083d17246f4e402a6577fedecb59f50f68fa3`.
- 작성자 보고·도구·문서 후보(p8): `build/c4-release-refresh/report.md` `4e1706cd433b65d03a6549ab4e943e63c878539e563d9cd973e7568a15ab93ec`, `build/c4-release-refresh/r2/report.md` `63e1472075146371011ce8dcc01b0b4a84906bdde573041122457b6317bda80b`, `build/c4-release-refresh/sha256.txt` `030f1a7aaf5afc2c75ffad105124b3ad6a5a6785aa3ad6e3095a59589a4c991a`, `build/c4-release-refresh/r2/sha256.txt` `0e200c524afc6d73fced6630e5fa5aa783d1dc305e55ce99ff809022e4a77a49`, `build/c4-release-refresh/tools/make_docs.py` `f635e732e821616015a7f9f5b529d2e97d5e9063dad4beb300bd698ff091826f`, `build/c4-release-refresh/work/checklist-current.md` `17711909fd887d7e2932820971fc6182b9667e3779632afc275375e563f477de`, `build/c4-release-refresh/r2/tools/make_r2.py` `65cc0cb651898b53afb6096a3c465a3278ad8e906480552996193b7c2bff6507`, `build/c4-release-refresh/candidate/docs/implementation/release-checklist.md` `3267011d9c9907d56b8bffa33339d21d0024a1b6cdfe4e22063e5f4e0c0dc91c`, `build/c4-release-refresh/candidate/docs/implementation/product-results.md` `decd40776e3587c13845812d13cae59d0dbf34d9c6c0ce507b3998f8fcbb477f`.
- 검토 증거(pB): `build/c4-release-refresh/review-pb-r1/verify-locks.json` `50015d99f8d73dd3d046854e8465bc5ee3444fb2492ea55a862edad61e69d36f`, `build/c4-release-refresh/review-pb-r1/tools/verify_locks.py` `cf39ce05e772a2474c12fe923e731ce9eb606d037445f88ee5d7d4a1f9515eb4`, `build/c4-release-refresh/review-pb-r1/runs/ci-proposal-cp313.txt` `d735cf217788d9c06f6e5b101037663ae1ba8b312f03643d563d5c6bddfc0a04`, `build/c4-release-refresh/review-pb-r1/runs/dryrun-dev-cp311.txt` `2757378fd88188d51cddf0d9fc58d225d221dc2ed185c398cc90be6347fd528c`, `build/c4-release-refresh/review-pb-r1/runs/dryrun-dev-cp313.txt` `ecc0a8f29e211d0dbfba5f4003c4a9d667f8b9ab3f3ae55ecc9f168a82fe91b5`, `build/c4-release-refresh/review-pb-r1/runs/dryrun-editable.txt` `36b747f4fc8ce614ac33e02c3c147dc8883fe0023d5fb9ae0b84466323160533`, `build/c4-release-refresh/review-pb-r1/runs/dryrun-release-cp313.txt` `894087937fb8c2ce93c8ecab221398828acc4bd43b3293ea9f9f929a8308248b`, `build/c4-release-refresh/review-pb-r2/verify-r2.json` `42707c65a8f9368105781ca587a00e5ee8cfdd76571c2ef13fd7206dd4e74c05`, `build/c4-release-refresh/review-pb-r2/tools/verify_r2.py` `ba40de8442218c15449daebec63e0fe131962442e0884f5d5bd4836f5e001362`, `build/c4-release-refresh/review-pb-r2/runs/dryrun-release-cp313.txt` `1e179c8dc0f77ac8adaea20ac96e3185f2528d1b646bcfdab9cb9340751113e1`.
- 판정: `build/c4-release-refresh/decisions-r1.json` `9b23d9ba4a8a21a0fd53f8aaec181c2bac414c1db0afdaaa1fe738321592905e`, `build/orchestrator-resource/decision-ci-flake-r7.json` `ccaa028b6a4adb499acb8a82f47a50251d6ea926024d9da70cb5f9c9e94db4df`.
- docs 검토 r1(root 하위 docs 검토자, 첫 판 `456ce99` 대상, CHANGES_REQUESTED S3 1, root가 저장한 사본, 싣지 않음): `build/orchestrator-resource/docs-review-r1/report.md` §4j(이어 쓰는 파일이라 sha 없음).
- root 편집 r3(docs 검토 뒤, p8·pB 미검토): `build/c4-release-refresh/r3/make_r3.py` `ef1a81c6a4e90c97d92e510db6efee4d5402be3ef42428f710fa9986a339971e`, `build/c4-release-refresh/r3/candidate/docs/implementation/release-checklist.md` `1a0817b082c7ec6d75f670cabbe3de86be13b43bbbb7a5a127291e2349d7406b`, `build/c4-release-refresh/r3/candidate/docs/implementation/product-results.md` `4e8734e297027e12b0c720974279a04311a2cc0cae68cf835c1d859adcf033d9`.
- 미룬 C4-LOCK 자료(싣지 않음): `build/c4-release-refresh/r2/candidate/requirements-dev.txt` `b6b46603c94b7d2a05917fe497ead23d83bae69d3e067776d7e321a11e2e80e2`, `build/c4-release-refresh/r2/candidate/requirements-desktop.txt` `e41ffd7d02b199cd035b589a9c650f568056ab1b1a0481cb6db1581645fde2d7`, `build/c4-release-refresh/r2/candidate/requirements-release.txt` `4171edf8085e949a6a03c00cf32b2dedf007b480339bdead60879c107b044df1`, `build/c4-release-refresh/r2/candidate/README.md` `295f9bce557c5b87af6d77a00cbed75900c3a324decf81033cb662613da0e482`, `build/c4-release-refresh/r2/candidate/.github/workflows/core.yml` `b353352484f3201a5cde790a5c2edf00496d7760c758db217ff2dd90e9bb5930`, `build/c4-release-refresh/r2/release-lock.json` `746ffbd87df9b63e0e961e9af692c34b9874adca50ff1711291a034c1e930aa5`, `build/c4-release-refresh/r2/release-lock.txt` `8cf16d69013bb3f114931e4a72cc35b2ef4af06af33ca11a01a7a52cc9fe6dc8`, `build/c4-release-refresh/r2/runs/dryrun-release-cp313.txt` `5c32744548c7a545b145b1620c2c172099f717ac8a562ae5c904848f283da014`, `build/c4-release-refresh/r2/runs/readme-flow-cp313.txt` `b62b695fa089cc2798808ae5a28da0e5a09d06fa4f693f2cd572ac64217fa85e`, `build/c4-release-refresh/r2/tools/release_lock.py` `29b9ac945e2cc7f69a1d1de3c11a2551e597eb68e0458daa69903732e9ff4ad6`, `build/c4-release-refresh/candidate/requirements-dev.txt` `b6b46603c94b7d2a05917fe497ead23d83bae69d3e067776d7e321a11e2e80e2`, `build/c4-release-refresh/candidate/requirements-desktop.txt` `e41ffd7d02b199cd035b589a9c650f568056ab1b1a0481cb6db1581645fde2d7`, `build/c4-release-refresh/candidate/requirements-release.txt` `0d30336ced45e94b6a66946b4403e2823dc962314b7554e44497bb7e2baf2062`, `build/c4-release-refresh/hash-lock.json` `785ce8e03cd6119721370eb0c383081d660551633393f2e703646276eefcc69c`, `build/c4-release-refresh/release-lock.json` `09a7e1c518531adcebb76c856aad30620ea980e148069689a1509fa92fdafd0f`, `build/c4-release-refresh/wheel-inventory.json` `3e357d04a453bddf2d8877174bab7431c7b5279f6454670e74f778aa8ead8da4`, `build/c4-release-refresh/tools/hash_lock.py` `422f184d40643ca51e0098837cefb524ed5d073169d3e9a2715b3d02cb16ef71`, `build/c4-release-refresh/tools/release_lock.py` `be4f99094c10da271f43849b88e71dcb852a45d513be968e89bd49a06b75109d`, `build/c4-release-refresh/tools/scan_wheels.py` `6b357adbdba05fbbccf9ebea79b8fa6a45790e27820433c19d590c3df18fc370`, `build/c4-release-refresh/tools/wheelhouse.py` `291a1f352047d8b494bfd6c8ec57e956dff3ece1b3f9e7ae0dd96eaa26282f2c`.
- 공개 파일(이 commit, LF SHA256):
  - docs/implementation/release-checklist.md `1a0817b082c7ec6d75f670cabbe3de86be13b43bbbb7a5a127291e2349d7406b`
  - docs/implementation/product-results.md `4e8734e297027e12b0c720974279a04311a2cc0cae68cf835c1d859adcf033d9`

## 비작성자 검토 r1(rcy-claude-pb, root 배정 r257, CHANGES_REQUESTED S3 4, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 · S1 0 · S2 0 · S3 4. C4 릴리스 준비물 갱신 비작성자 검토 r1(rcy-claude-pb, root 배정 r257, 작성 p8, 대상 `report.md` `4e1706cd433b65d0`).
- **hash lock 안은 기록대로다.**
  - **출처:** 후보 세 요구 파일의 hash가 모두 이 PC에 이미 있던 wheel bytes에서 나왔다. 원본 파일을 다시 hash하고 dist-info를 다시 읽어도 불일치가 0이다.
  - **새 다운로드 0:** 원본의 최신 수정 시각은 2026-11-16이다. p8 작업 시간대에 pip cache 변경도 없다.
  - **cp313 완결:** 오프라인 해석을 재현했다(21개). 새 cp313 venv에 실제로 설치하고 제안한 CI 순서(`--require-hashes` → `--no-deps --no-build-isolation -e .`)를 돌리니 `pip check`·import·CLI·wheel 빌드가 모두 통과했다.
  - **cp311 넷 미검증:** 재현된다. 내 독립 cache 탐색(wheel 1,097개)에도 그 네 버전의 cp311 호환 wheel은 없다. 전이 닫힘은 wheel METADATA 기준으로 cp311·cp313 모두 빈틈 0이다.
  - **지금 CI는 깨지지 않는다:** 저장소 파일 변경이 0이고 `build/`는 무시된다.
- **고칠 것 넷(S3):**
  - **PB-C4-01:** 릴리스 lock 초안의 닫힘에 `desktop` extra(PySide6)가 빠졌다. 빌더가 PySide6를 pin하므로 §4의 사용 절차가 실패한다.
  - **PB-C4-02:** 요구 파일 lock을 받으면 README의 개발 설치 안내가 깨진다. 파일 lock과 CI 변경은 함께 가야 하는데 보고 §3·§5에 README가 없다.
  - **PB-C4-03:** product-results의 "최근 기록된 수치"가 낡았다(뒤의 main CI 기록에 실패 포함). 두 문서의 기준 표기도 `b14bf09a`다.
  - **PB-C4-04:** L-P06의 int8 MKL→oneDNN 남은 위험이 두 문서에 없다.
- **경미한 부정확 10건(§3):** 수에 넣지 않는다.
- 검토자 판정이며 최종 승인 아님

# C4 릴리스 준비물 갱신 비작성자 검토 r1(pB)

## 0. 대상과 방법

| 항목 | 값 |
|---|---|
| 대상 | `build/c4-release-refresh/`: `report.md` `4e1706cd`, `candidate/`(checklist `3267011d`, product-results `decd4077`, desktop `e41ffd7d`, dev `b6b46603`, release `0d30336c`), `hash-lock.json` `785ce8e0`, `release-lock.json` `09a7e1c5`, `wheel-inventory.json` `3e357d04`, `tools/` |
| 근거 | V1 조사 `memo.md` `15878099` §3 C4·§4, `root-decision.json` `0c974990`(C4 병행 채택) |
| 기준 | main `42e23f41`. `b14bf09a`에서 문서 2개와 시험 2개만 바뀌었고, 패키징·빌드 입력·요구 파일은 같다 |
| 내 실행(네트워크 0) | `tools/verify_locks.py`: hash 재계산, dist-info, cp311 탐색, METADATA 닫힘 → `verify-locks.json` |
| | `--no-index` pip dry-run 셋(`runs/dryrun-*.txt`) |
| | 새 cp313 venv 오프라인 설치(`runs/ci-proposal-cp313.txt`) |
| | wheelhouse·venv·repo 사본은 scratch에만 두었다 |
| 문서 사실 대조 | 읽기 전용 하위 에이전트 1(Agent)이 두 후보의 주장을 `42e23f41` 원문과 대조했다. 주요 지적(CI 기록, int8 위험, GPU 문구, §8 머리)은 내가 원문으로 다시 확인했다 |

## 1. 지정 항목

### 1.1 `--hash`가 실제 wheel 자료에서 나왔나(새 다운로드 0) — **그렇다**

- **hash 출처:** 후보 세 파일의 모든 `--hash`(desktop 3, dev 19, release 34 dist)는 다음 세 가지가 모두 맞는다. 불일치 0(`verify-locks.json` `problems: []`).
  - `wheel-inventory.json`의 원본 파일을 다시 sha256하면 같다.
  - wheel 안 `*.dist-info/METADATA`의 Name·Version이 pin과 같다.
  - `WHEEL` Tag가 기록과 같다.
- **새 다운로드 0의 근거:**
  - 쓰인 원본 파일의 최신 수정 시각은 2026-11-16T18:18:59(로컬)다. CT2 자체 빌드 wheel도 L-P06 시기다.
  - pip cache 전체에서 2026-12-23 뒤 바뀐 파일은 3개뿐이고, 모두 2026-12-24T16:01:21(로컬)이다. root 결정 14:22Z(로컬 23:22)와 p8 작업(23:44~00:06)보다 7시간 앞이라 p8의 다운로드가 아니다.
- **교차 확인:** setuptools 84.2.1(`ca140b45…`)과 CT2 `62149b88…`는 보고 §2.1과 같다.

### 1.2 cp313 완결·cp311 넷 미검증의 근거 — **재현된다**

| 확인 | 결과 |
|---|---|
| cp313 dry-run(`--no-index --require-hashes --only-binary=:all: --python-version 3.13 --abi cp313`, 후보 hash 원본 22 wheel만 모은 wheelhouse) | rc 0, "Would install" 21(`runs/dryrun-dev-cp313.txt`) |
| cp311 dry-run(같은 명령, 3.11) | rc 1, `No matching distribution found for coverage==7.17.3`(`runs/dryrun-dev-cp311.txt`) |
| 독립 탐색: `%LOCALAPPDATA%\pip\cache`(http-v2·wheels), uv cache, `~/.cache`의 wheel 1,097개를 dist-info로 읽음 | coverage 7.17.3은 cp312·cp313, hypothesis 6.170.15·mypy 1.20.2·numpy 2.3.5는 cp313뿐이다. cp311 호환은 0. 보고의 넷과 같다 |
| 전이 닫힘(설치판이 아니라 후보 hash wheel의 METADATA `Requires-Dist`, marker를 Windows x64 CPython 3.11·3.13으로 평가, extra 전파) | 두 환경 모두 pin 밖 의존 0, 버전 범위 위반 0 |
| editable(`-e` + hash 한 줄) | `The editable requirement … cannot be installed when requiring hashes`로 거부된다(`runs/dryrun-editable.txt`) |
| 릴리스 초안 cp313 dry-run(34 wheel) | rc 0, "Would install" 34(`runs/dryrun-release-cp313.txt`). 다만 §2 PB-C4-01 |

- **남는 미검증:** 다음 둘은 오프라인으로 알 수 없다. 보고 §2.4대로 네트워크 승인이 필요하다.
  - 그 네 버전에 cp311 wheel이 실제로 있는지. 여기 hypothesis wheel은 cp313 태그 컴파일판이다.
  - 그 hash

### 1.3 CI·packaging 설치 명령 영향 — **지금 CI는 깨지지 않는다. 받을 때의 조건은 §2**

- **지금:** 이 단위는 저장소 파일을 바꾸지 않았다(`git status`는 보류 4건뿐, `build/`는 `.gitignore:13`). `core.yml`이 설치하는 `requirements-dev.txt`는 `42e23f41`의 `92640430` 그대로다.
- **제안한 CI 순서의 재현:** 새 cp313 venv(pip 24.3.1)와 `git archive 42e23f41` 사본에 후보 요구 파일을 넣고 오프라인으로 돌렸다. 모두 성공했다(`runs/ci-proposal-cp313.txt`).
  1. `pip install --require-hashes -r requirements-dev.txt`
  2. `pip install --no-deps --no-build-isolation -e .`
  3. `pip check`(No broken requirements)
  4. `import recoryn, PySide6, numpy, mypy, hypothesis`
  5. `recoryn --help`
  6. `pip wheel --no-deps --no-build-isolation .`
- **`--no-deps -e .`이 안전한 근거:** `pyproject.toml`의 `dependencies = []`이고, build backend 요구가 `setuptools>=77`이라 lock의 84.2.1로 충분하다.
- **요구 파일을 읽는 코드·시험:** `scripts/build_release.py:39`(입력 snapshot으로 복사만)와 `tests/release/test_build_inputs.py`(합성 내용)뿐이다. hash 줄은 이것들에 영향이 없다.
- **packaging:** 빌더는 요구 파일을 입력 hash로만 기록한다. 보고 §4와 같다.

### 1.4 문서 두 후보가 `42e23f41` 사실과 맞나 — **틀린 사실은 없다. 낡은 기준과 빠진 위험이 있다(PB-C4-03·04, §3)**

- **내가 직접 확인한 것:**
  - §8.0 다섯 파일의 `30703fe`·`42e23f41` hash와 마지막 변경 commit
  - L-P02~L-P08 commit 일곱의 제목·날짜
  - 패키징 코드의 마지막 변경 `72b2212`
  - 72b2212 뒤 빌드 입력 집합(`snapshot_inputs` 정의로 셈)의 변경 62파일(`b14bf09a`·`42e23f41` 모두 62)
  - 빌더 pin 12(`build_release.py:240-253`)
  - `pyproject.toml` local-ai extra의 `av==16.1.0`·`ctranslate2==4.9.0`
- **하위 에이전트 대조(원문 확인 포함):**
  - checklist §1~§7의 약 78개 주장, §7의 L-P06·L-P08 값 18개가 license-results와 같다
  - §8 본문은 옛 :6-98과 diff 0이다
  - product-results 약 25건이 맞다
- **L-P02~L-P08 반영:**
  - D1~D10과 L-P08이 §1 표에 모두 있다
  - 단위별 commit·파일 귀속이 맞다
  - 빠진 것은 L-P06의 int8 남은 위험(PB-C4-04)과 L-P08 독립 판정기 `scripts/gpu_frozen_smoke.py`(§3 m-7)다

## 2. 발견(S3)

### PB-C4-01 — 릴리스 lock 초안의 닫힘에 `desktop` extra가 빠져 §4의 사용 절차가 빌드에서 실패한다

- **사실:**
  - `tools/release_lock.py`의 뿌리는 `local-ai`·`packaging`·`diarization` extra뿐이다(:36-38).
  - 빌더는 `PySide6-Essentials`·`PySide6-Addons` 6.12.0을 요구한다(`scripts/build_release.py:242-243`). 그래서 `version()` 검사에서 거부되거나 실패한다.
  - `requirements-release.txt`에는 PySide6·shiboken6 줄이 없다(`grep -i pyside` 0).
- **영향:** 보고 §4의 "닫힘: 빌드 venv 설치판 기준 34개"와 "새 빌드 venv에서 `-r requirements-release.txt` 설치 → `build_release.py`" 절차를 따르면 PySide6 없는 venv가 된다.
- **고칠 것:**
  - 뿌리에 `desktop` extra를 더한다. hash는 이미 `candidate/requirements-desktop.txt`의 abi3 wheel 셋에 있다.
  - 그다음 닫힘을 37로 다시 내고 오프라인 dry-run을 다시 돈다.
  - 아니면 절차를 `-r requirements-desktop.txt -r requirements-release.txt`로 고치고 그 조합의 dry-run을 보인다.

### PB-C4-02 — 요구 파일 lock은 README 개발 설치와 함께 바뀌어야 하고, CI 변경과 분리할 수 없다

- **README:**
  - README `:9`는 "Python 3.11 이상", `:13`은 `pip install -r requirements-dev.txt`, 그 아래는 `python -m recoryn …`이다.
  - 후보는 `-e .`를 뺀다. 그래서 이 순서만으로는 `recoryn`이 설치되지 않고, src 배치라 `python -m recoryn`이 import에 실패한다.
  - hash가 Windows x64 cp311·cp313만 덮으므로 3.12(README가 허용하는 판)나 다른 OS 개발 환경에서는 설치가 실패한다(보고 §2.3이 인정).
  - 보고 §3·§5의 변경·결정 목록에 README가 없다.
- **CI 결합:** e2e 시험이 `sys.executable -m recoryn`을 PYTHONPATH 없이 자식 프로세스로 띄운다(`tests/e2e/test_cli.py:16-18`, `test_cli_finalize.py:36-44`, `test_cli_pending_deletions.py:138`). 그래서 요구 파일만 받고 CI 설치 단계(§3)를 같이 바꾸지 않으면 core 두 job이 e2e에서 깨진다. 보고 §5의 결정 1과 2는 한 단위여야 한다.
- **고칠 것:** §3·§5에 README `:9`·`:13` 변경(별도 `-e .` 설치 줄, hash 범위 문구)을 넣는다. 결정 1·2를 "함께만 적용"으로 묶는다.

### PB-C4-03 — product-results "최근 기록된 수치"와 두 문서의 기준 표기가 낡았다

- **CI 기록:** `product-results.md:93`은 "main 근처 원격 CI"로 `d11b5ae` run 51485765182(32,585 passed)만 든다. 그러나 `42e23f41`에는 그 뒤 main commit의 CI 기록이 있고 실패를 포함한다.
  - `46ce863` core 3.11: 1 failed · 32,731 passed(`docs/reviews/ci-timing-04b-review.md:180`)
  - `ef31494` core 3.11: 3 failed(`:11`)
  - `c3cc072` core 3.13: 1 failed, `bb1192a` core 3.11: 2 failed(`docs/reviews/ci-timing-05-fix-review.md:11`)
  - 그 실패는 CI-TIMING-04b·05-FIX 시험 수정으로 다뤄졌다.
- **coverage:** L-P06 시점(93.62/87.16)보다 새 기록이 있다(하위 에이전트 지적: `docs/reviews/gs-p07-review.md:12`).
- **기준 표기:** 두 문서의 기준 main이 `b14bf09a`다(checklist :5·:143, product-results :3·:83·:94). 지금 main은 `42e23f41`이다. 값은 같으나 표기를 고친다.
- **고칠 것:** "최근 수치"는 `42e23f41`에 기록된 가장 최근 main CI 결과(실패와 그 처리 단위 포함)로 바꾸거나 "선택한 대표 run"임을 밝힌다. 기준 표기를 `42e23f41`로 바꾼다.

### PB-C4-04 — L-P06의 int8 남은 위험이 두 문서에 없다

- **사실:** `docs/implementation/license-results.md:357-363`의 내용은 다음과 같다.
  - Intel CPU에서 CPU int8 경로가 PyPI판 MKL에서 oneDNN으로 바뀐다.
  - base 모델에서 생성 토큰이 갈렸다.
  - Intel CPU 속도와 실제 Whisper 가중치·음성의 전사 차이는 NOT_RUN이라 남은 위험이다.
- 후보는 L-P02의 리샘플 차이 NOT_RUN만 적는다. checklist §1 D9 행, §6, product-results의 AI 어댑터·패키지 행 어디에도 이 위험이 없다.
- **고칠 것:** checklist §6(또는 §1 D9)과 product-results의 패키지 절·외부 검증 문단에 한 줄씩 넣고 license-results를 가리킨다. 배정의 "L-P02~L-P08 반영" 범위다.

## 3. 경미(수에 넣지 않음, 후보를 고칠 때 함께)

| ID | 자리 | 내용 |
|---|---|---|
| m-1 | checklist :9 | §8을 "그대로" 남긴다고 하나 옛 :1-4(제목, B23 상태 줄 "REVIEW_READY … root 통합 대기", 작성자 문단)는 빠졌다. 빠진 것을 밝힌다 |
| m-2 | checklist :136-139 | §8에서 바뀐 값이 "특히 둘"이라 하나, CTranslate2 pin(4.9.0 → `4.9.0+recoryn.cpu1`)과 Qt/FFmpeg corresponding source 상태(지금 gate `NOT_DISTRIBUTED_L01_D1_D7`)도 바뀌었다 |
| m-3 | checklist :63 | `license_status`에 `PATENT_REVIEW_REQUIRED`도 있다(`release_evidence.py:64-69`) |
| m-4 | checklist :74 | `transitive_native_license_review`의 `MAPPED`(모두 DECLARED)가 빠졌다. L-P06 후보의 실제 값(RP 14라 `MAPPED_WITH_OPEN_CONDITIONS`)을 적으면 명확하다 |
| m-5 | checklist :81 | "CI와 같은 범위"라 하나 pytest가 다르다. CI는 전체 suite + coverage와 optional-runtime 셋을 돌리고, 후보는 `tests/release`만 돌리며 offscreen·HF offline env도 없다 |
| m-6 | checklist :22, :102-103 | L-P08의 GPU 판정은 `scripts/gpu_frozen_smoke.py` 독립 판정기의 결과다(license-results.md:552-559). CLI exit 0만으로는 판정이 아니다 |
| m-7 | checklist :122 / product-results :37·:105 | L-P07 실장비는 무작위 가중치 **base**급 모델이고 "소형"은 L-P08 판정기의 모델이다. product-results :105 "활성화만 PASS"는 checklist :122 "활성화와 생성 PASS"와 어긋난다(L-P07·L-P08 모두 생성까지 함, license-results.md:526-528·609-610) |
| m-8 | checklist :129 | "EXE `81c84346…`"은 `Recoryn.exe`다. CLI EXE `1375db5e…`도 있다(license-results.md:415-416) |
| m-9 | product-results :8 | 가중치가 아닌 다운로드 목록이 전수처럼 읽힌다. L-P05 고지 원문 재다운로드, L-P06 PyPI판 비교 venv, GPU 가능성 확인용 wheel이 빠졌다 |
| m-10 | checklist :21 | D9 "번들 앱에서는 GPU 가속이 안 된다"는 L-P07·L-P08 뒤 "자체 빌드 CT2로는"이 정확하다. frozen 앱도 사용자가 받은 GPU 런타임으로 GPU를 쓴다 |

## 4. 관찰(차단 아님)

- **O-1:** checklist R5의 "두 EXE attribution `REVIEW_REQUIRED`"는 L01(dev2) 기록에 근거한다. L-P06 후보의 `native-origins.json`은 저장소에 없어 확인하지 못했다.
- **O-2:** cp311 hash를 받는 일(보고 §2.4)은 네트워크라 root·사용자 승인이 필요하다. 받은 뒤에도 CI 3.11 job이 최종 증거다. 그 전에 cp313 hash만 넣고 공개하면 3.11 job이 실패한다(보고 §5-1과 같음).
- **O-3:** `optional-runtime` job의 `pip install '.[local-ai,packaging,diarization]'`는 hash 없이 남는다(보고 §3과 같음). 잠그려면 PB-C4-01을 고친 릴리스 lock이나 PyPI판 CT2 lock이 필요하다.

## 5. 운영

- 하위 에이전트 1(읽기 전용 문서 대조. 첫 시도는 사용량 한도로 멈춰 이어서 끝냈다), Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, pytest 0, 네트워크 0(모든 pip 명령은 `--no-index`·`PIP_NO_INDEX=1`·cache 끔)
- **쓰기:** `review-pb-r1/`(이 보고, `tools/verify_locks.py`, `verify-locks.json`, `runs/`)뿐이다. scratch(wheelhouse 둘, cp313 venv, repo 사본)는 지운다. 미추적 보류 4건은 그대로다.

## 비작성자 재확인 r2(rcy-claude-pb, root 배정 r265, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 · S1 0 · S2 0 · S3 0. C4 r2 재확인(rcy-claude-pb, root 배정 r265, 대상 `r2/report.md` `63e1472075146371`).
- **내 r1 지적:** S3 4건과 경미 10건이 모두 닫혔다.
- **PB-C4-01(릴리스 lock):** 닫힘이 정확하다.
  - 내가 wheel METADATA로 다시 낸 닫힘이 37개와 정확히 같다. 빠짐 0, 남는 항목 0이다.
  - 빌더 pin 12개(PySide6 셋 포함)가 모두 lock과 같다.
  - 오프라인 `--require-hashes` 해석 37개를 재현했다.
- **PB-C4-02(README·lock·CI 묶음):** 후보 README와 core.yml이 지정한 곳만 바꾼다. YAML 구조 비교로 core는 설치·wheel 두 단계, optional-runtime은 첫 줄만 다르다. "함께만 적용"이 보고 §3에 묶여 있다.
- **새 다운로드 0:** r2의 모든 hash가 이 PC에 있던 wheel bytes에서 나왔다. 원본 최신 시각은 2026-11-16이고, pip cache에는 2026-12-24T16:01 뒤 변경이 0이다.
- **지금 CI 무영향:** 저장소 파일 변경이 0이다(보류 4건뿐, `build/`는 무시).
- **새 경미 1건(n-1):** 수에 넣지 않는다.
- **내 r1의 잘못 하나:** p8 지적대로 `c3cc072`는 main 조상이 아니다(내가 확인함). r2가 이를 main 기록에서 뺀 것이 맞다.
- 검토자 판정이며 최종 승인 아님

# C4 r2 재확인(pB)

## 0. 대상과 방법

| 항목 | 값 |
|---|---|
| 대상 | `r2/report.md` `63e14720`, `r2/candidate/`(checklist `9cfbc141`, product-results `fb7fd20e`, README `295f9bce`, core.yml `b3533524`, desktop `e41ffd7d`, dev `b6b46603`, release `4171edf8`), `r2/release-lock.json`, `r2/runs/` |
| 내 r1 | `review-pb-r1/report.md` `d8608332` |
| 기준 | main `42e23f41` |
| 내 실행(네트워크 0, pytest 0) | `tools/verify_r2.py`(r1 도구 재사용): 세 요구 파일의 hash 재계산·dist-info, 릴리스 lock 닫힘(뿌리 = `42e23f41` pyproject의 desktop·local-ai·packaging·diarization extra, 빌더 pin 대조) → `verify-r2.json` |
| | `--no-index` 릴리스 dry-run(`runs/dryrun-release-cp313.txt`) |
| | README·core.yml diff와 YAML 구조 비교 |
| | 인용 원문 대조 |
| | wheelhouse는 scratch에 두고 지웠다 |

## 1. 지적별 확인

| 지적 | 판단 | 근거 |
|---|---|---|
| PB-C4-01 | **닫힘** | hash 불일치 0. 닫힘 빠짐 0, lock 안 도달하지 않는 항목 0, 37개 |
| | | 빌더 pin 12(`build_release.py`)와 lock 버전 불일치 0(PySide6-Essentials·Addons·shiboken6 6.12.0, ctranslate2 `4.9.0+recoryn.cpu1`) |
| | | dry-run rc 0, "Would install" 37 |
| PB-C4-02 | **닫힘** | README: `:9` 끝에 hash 범위 문장(Windows x64 CPython 3.11·3.13 wheel만, 다른 환경은 실패), `:13`이 `--require-hashes` 설치와 `--no-deps --no-build-isolation -e .` 두 줄 |
| | | core.yml(YAML 비교): core는 step 2(설치)·8(wheel `--no-build-isolation`)만, optional-runtime은 step 2 첫 줄만 다르다. 최상위 키·다른 단계는 같다 |
| | | 보고 §3에서 결정 1·2를 한 묶음으로 했고, cp311 hash 넷을 받기 전 공개 금지를 선행 조건으로 적었다 |
| | | p8의 README 순서 실행 기록: 설치·`-e .`·`pip check`·`simulate`·`list` 성공, recoryn 제거 뒤 `No module named recoryn`. 내가 r1에서 재현한 CI 순서와 같다 |
| PB-C4-03 | **닫힘** | 두 문서 기준 `42e23f41`, "고른 대표값" 명시 |
| | | 추가 기록이 원문과 같다: `ef31494` 3 failed(`ci-timing-04b-review.md:11`), `46ce863` core3.11 1 failed·32,731 / core3.13 32,732(`:180`), `bb1192a` 2 failed(`ci-timing-05-fix-review.md:11`), coverage 94.25/88.25(`gs-p07-review.md:12`, `4837b90` 위 GS-P07 최종 파일) |
| | | 든 commit 여덟은 모두 main 조상이다(`git merge-base --is-ancestor`) |
| PB-C4-04 | **닫힘** | checklist §1 D9·§6, product-results 패키지 절·외부 검증 문단에 int8 MKL→oneDNN과 NOT_RUN 두 항목이 license-results L-P06을 가리키며 들어갔다 |
| m-1·m-2 | 닫힘 | §8 머리 설명, 바뀐 값 "전부가 아니다" + CTranslate2·Qt/FFmpeg 게이트 |
| m-3 | 닫힘 | `PATENT_REVIEW_REQUIRED`(`release_evidence.py:64-69`의 `NATIVE_STATUSES`) |
| m-4 | 닫힘 | 게이트 세 값의 순서가 코드(`:606-612`)와 같다 |
| m-5 | 닫힘 | "같은 명령"은 lint·format·타입뿐이고, pytest 범위 차이와 env를 적었다 |
| m-6 | 닫힘(아래 n-1) | 판정기 `scripts/gpu_frozen_smoke.py`와 "exit 0만으로는 판정 아님" |
| m-7 | 닫힘 | L-P07 base급, L-P08 소형, 둘 다 활성화와 생성. product-results의 "활성화만"도 고쳤다 |
| m-8 | 닫힘 | 두 EXE hash(`license-results.md:415-416`) |
| m-9 | 닫힘 | 전수 아님 + 예 셋(`:257`·`:343`·`:428`) |
| m-10 | 닫힘 | "이 자체 빌드로는 GPU 가속이 안 된다. frozen 앱도 받은 런타임으로 GPU를 쓴다" |

## 2. 새 경미(수에 넣지 않음)

- **n-1 checklist :105:** `gpu_frozen_smoke.py --output '<결과 JSON>'`의 `--output`은 JSON 파일이 아니라 **새 폴더**다.
  - 근거: `scripts/gpu_frozen_smoke.py:227`의 `options.output.mkdir(parents=True)`(있으면 실패). 그 안에 `model-small/`, `probe.stderr.log`, `gpu-smoke.json`을 쓴다.
  - 자리표시를 `'<새 결과 폴더>'`로 바꾸는 것이 정확하다.

## 3. 관찰

- **O-1:** r2 보고 §3의 "남는 것"(optional-runtime extras 설치는 hash 없음, README `pip install -e '.[desktop]'`)과 §5의 root 결정 여섯은 r1 관찰과 같다. 이 단위의 차단 사항이 아니다.
- **O-2:** cp311 hash 넷은 여전히 네트워크 승인 대기다. 그 전에 묶음을 공개하면 core 3.11이 해석 단계에서 실패한다(r2 §3에 적힘).

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, pytest 0, 네트워크 0(`--no-index`·`PIP_NO_INDEX=1`·cache 끔)
- 쓰기는 `review-pb-r2/`(이 보고, `tools/verify_r2.py`, `verify-r2.json`, `runs/`)뿐이다. scratch는 지웠다.
- GS-P11b는 재고정까지 마친 자리에서 멈췄다(`build/gs-p11b/checkpoint.md`). 이 보고 뒤 이어 간다.
