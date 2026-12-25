# C4 요구 파일 hash lock(C4-LOCK) 검토

이 문서는 비작성자 검토 보고 셋을 바이트 그대로 싣는다(원문 모두 LF). 실린 검토 r1 `build/c4-release-refresh/review-pb-r1/report.md`, 재확인 r2 `build/c4-release-refresh/review-pb-r2/report.md`, 재확인 r3 `build/c4-release-refresh/review-pb-r3/report.md`는 모두 검토자 rcy-claude-pb(pB)가 직접 쓴 파일이다. 세 보고의 운영 절은 쓰기를 각자의 `review-pb-r*/` 폴더뿐이라고 적는다. 실린 것 가운데 root가 저장한 사본은 없고, 세 원문 어디에도 'root 저장 메모'가 없다. r1·r2는 C4-DOCS 둘째 판 `22efcfb`의 검토 문서 `docs/reviews/c4-release-refresh-review.md`에도 같은 bytes로 실려 있다. r2 bytes는 판정 r1이 입력으로 적은 sha(`936aa71c838604bc`)와 같다. r3 bytes는 판정 r3가 입력으로 적은 sha(`4b8666927d9a3695`)와 같다. 작성자 rcy-claude-p8(p8)의 보고(r1 `build/c4-release-refresh/report.md`, r2 `build/c4-release-refresh/r2/report.md`, r4 `build/c4-release-refresh/r4-lock/report.md`)는 싣지 않고 아래 증거 목록에 sha로만 적는다. 원문이 가리키는 증거(`tools/`, `runs/`, `verify-*.json`, `candidate/`)는 `build/c4-release-refresh/`의 작업 기록이며 저장소에 없다.

이 commit은 C4 릴리스 준비물 갱신의 나머지 절반(C4-LOCK)이다. 판정 r1(`build/c4-release-refresh/decisions-r1.json`)은 이 묶음(`requirements-dev.txt`·`requirements-desktop.txt`·`requirements-release.txt`·`README.md`·`.github/workflows/core.yml`)을 coverage 7.17.3, hypothesis 6.170.15, mypy 1.20.2, numpy 2.3.5의 cp311 hash가 들어올 때까지 미뤘다. 판정 r2(`build/c4-release-refresh/decisions-r2.json`, 2026-12-25T07:12:53Z)가 그 hash를 기록하고 다음 순서를 정했다. p8이 hash를 넣고 MISSING 표지를 지우며, pB가 재확인하고, 묶음의 정확한 commit CI(3.11·3.13)가 증거다. 판정 r2는 묶음을 그때의 main 위에 공개한다고 적었다. 판정 r3(`build/c4-release-refresh/decisions-r3.json`, 2026-12-25T08:00:57Z)의 공개 순서는 C4-DOCS 둘째 판(`22efcfb`) → AM-3 → G-P09a a-1 → C4-LOCK이다(g-p09a decisions-r9). 이 문서를 만든 부모는 `10820e2`('feat: judge open format versions, G1U policy and record context')이다. 바꾸는 파일은 묶음 다섯과 `docs/implementation/release-checklist.md`(판정 r3의 root 편집 r5), 그리고 이 검토 문서다. `requirements-release.txt`만 새 파일이다. `src/`·`tests/` 경로는 없다.

이 commit은 CI가 의존성을 설치하는 방법을 바꾼다. core job(Python 3.11·3.13)의 설치 단계는 `python -m pip install -r requirements-dev.txt` 한 줄에서 두 줄이 된다. 먼저 `python -m pip install --require-hashes -r requirements-dev.txt`로 잠긴 wheel을 받고, 이어 `python -m pip install --no-deps --no-build-isolation -e .`로 앱을 따로 설치한다. pip의 hash 검사 모드는 editable 요구를 받지 않아 `requirements-dev.txt`에서 `-e .`가 빠지고, 그 build backend인 setuptools 84.2.1이 hash와 함께 들어간다. core의 wheel 빌드(`pip wheel --no-deps`)에 `--no-build-isolation`이 붙어 hash로 받은 setuptools를 쓴다. optional-runtime job은 첫 줄만 `--require-hashes`가 되고, 둘째 줄 `pip install '.[local-ai,packaging,diarization]'`은 hash 없이 그대로다. lint·format·mypy·pytest 단계는 바뀌지 않는다. 이 생성기가 부모 대비 `core.yml`의 바뀐 줄이 이 셋뿐임을 확인했다(+5/−3). README의 개발 설치도 같은 두 줄로 바뀌고, 9행 끝에 잠금 범위 문장(고정한 wheel은 Windows x64 CPython 3.11·3.13용뿐이라 다른 Python 버전이나 OS에서는 설치가 실패하고, 그 환경은 개발 검증 범위 밖)이 붙는다. 부모 README 31행(새 판 32행)의 `python -m pip install -e '.[desktop]'`은 그대로다(r2 보고는 잠금 설치 뒤라 이미 설치된 pin으로 만족된다고 적었다).

증거는 이 commit 자신의 정확한 commit CI다(판정 r2). core 3.11·3.13과 optional-runtime이 이 tree에서 통과해야 한다. 그 CI가 실패하면 root는 이 commit을 push하지 않는다(판정 r2: 'if CI fails the bundle is not pushed').

hash 출처: `requirements-dev.txt`와 `requirements-desktop.txt`의 hash 29개 가운데 22개는 이 PC에 이미 있던 wheel bytes(pip cache `http-v2` 본문과 `build/` 아래 wheel)에서 계산한 값이다. 이 생성기가 그 22개가 모두 `wheel-inventory.json`에 있음을 확인했고, pB r1·r2가 원본을 다시 hash했다. 나머지 7개는 root가 PyPI 공개 JSON 메타데이터를 읽기 전용으로 가져와(`https://pypi.org/pypi/<이름>/<버전>/json`의 GET) 기록한 값이다(`build/c4-release-refresh/cp311-hashes.json` `66934edca8974d57`, 판정 r2). 패키지는 내려받지 않았고 저장소에 들어온 패키지 파일도 없다. 그 7개는 coverage·mypy의 cp311 win_amd64와 py3-none-any, hypothesis의 cp311-cp311과 cp311-abi3, numpy의 cp311 win_amd64 wheel이다. 하나도 inventory에 없어 bytes를 대조하지 못했다. 값이 틀리면 CI 3.11이 설치 단계에서 hash 불일치로 실패한다(pB r3 O-1). 이 생성기는 `requirements-dev.txt`가 r2 후보에 그 7개를 pin별로 더하고 `# MISSING for cp311` 표지 4개를 지우고 setuptools 위 주석 2줄을 고친 것뿐임을 확인했다. pin과 버전은 r2·부모와 같다.

새 파일 `requirements-release.txt`는 릴리스 빌드 lock이다. 첫 줄은 이 lock이 아직 frozen 빌드에 쓰이지 않았다고 적는다(r5). pin 37개가 모두 cp313 hash 하나씩을 갖고, ctranslate2는 L-P06 자체 빌드 `4.9.0+recoryn.cpu1`이다. CI는 이 파일로 설치하지 않는다. 빌더는 `requirements*.txt`를 입력 snapshot으로 복사해 hash만 기록한다(`22efcfb`의 `scripts/build_release.py` 39행, 부모의 그 파일도 같은 blob이다). 그래서 다음 빌드부터 입력이 하나 는다. 빌더가 lock hash를 provenance 게이트로 쓰는 일은 이 commit 밖이다(r2 보고 §5 결정 2). `22efcfb`에서 요구 파일 이름을 읽는 파일은 `core.yml`과 합성 입력만 쓰는 `tests/release/test_build_inputs.py`뿐이다.

미검증: cp311 오프라인 설치는 이 PC에서 돌리지 못했다. 이 PC에 cp311 wheel이 없어서다. p8 r4와 pB r3의 `--no-index` 해석은 모두 3.11에서 `No matching distribution found for coverage==7.17.3`로 멈췄다. 3.13 해석은 로컬 wheel 22개로 21개 모두 통과했다. 실제 설치 순서(`--require-hashes` → `--no-deps --no-build-isolation -e .` → `pip check` → import·CLI → wheel 빌드)는 pB r1이 새 cp313 venv에서 r1 후보로 재현했고, p8 r2가 README 순서를 cp313에서 재현했다. 지금의 `requirements-dev.txt`로 다시 설치하지는 않았다. cp313 CI runner가 어느 wheel을 고를지(pB r3 O-2), cp311 hash 7개의 bytes, optional-runtime의 extras 설치, r5.1 반영분(C4L-DR-01)의 docs 검토자 재확인, Windows 실장비도 미검증이다.

r5(root 편집, 판정 r3): 이 생성기의 앞 판 dry run이 두 문제를 남겼다(판정 r3 입력의 generator_note). 하나는 lock이 들어가면 checklist 53행과 114행의 R3 상태('0건')가 거짓이 된다는 것이다. 다른 하나는 `requirements-release.txt` 1행이 작업 회차·세션 표지를 담고, 4행이 이제 없는 MISSING 줄과 저장소 밖 보고를 가리킨다는 것이다. root가 `build/c4-release-refresh/r5-lock/make_r5.py`(`014130e84900d012`)로 그 네 줄을 고쳤고, 이 commit의 파일 목록에 `docs/implementation/release-checklist.md`가 더해졌다. 그 밖의 bytes는 r4-lock 또는 C4-DOCS 둘째 판 `22efcfb`의 blob 그대로다. 이 생성기는 `make_r5.py`의 바꿈 목록(REL·CHK)을 AST로 읽었다. REL은 자기 사본과 같고, CHK는 53·114행의 옛 줄을 한 줄씩 바꾸며 아래의 내용을 담는다. 그 바꿈을 r4-lock bytes와 `22efcfb`의 checklist blob에 다시 적용한 결과가 공개 bytes와 같고, 바뀐 줄은 그 넷뿐이다. release lock의 두 줄은 주석이라 pip이 읽지 않는다. 새 R3 문장은 이 commit의 README·`core.yml`이 `--require-hashes`로 설치하고, optional-runtime의 extras 설치와 README의 `-e '.[desktop]'`는 hash가 없다는 사실과 맞다. r5.1은 docs 검토 §4l(`build/orchestrator-resource/docs-review-r1/report.md`, ACCEPTABLE S3 1)의 C4L-DR-01을 적용해 53·114행에 hash 없이 남는 설치를 적었다. 판정 r3가 적은 스크립트는 r5 판(`c08b1556`)이고, 지금의 `make_r5.py`(`014130e8`)와 checklist(`e6944897`, r5는 `1db91b9b`)는 r5.1 판이다. 네 줄의 전후는 이렇다(전은 r4-lock과 C4-DOCS 둘째 판, 후는 r5.1).

```text
requirements-release.txt 1행
전: # DRAFT (C4 r2, p8): release-build lock for Windows x64 / CPython 3.13 from the build venv's versions
후: # Release-build lock for Windows x64 / CPython 3.13 from the build venv's versions; not yet used by a frozen build
requirements-release.txt 4행
전: # Hashes are from wheels already on this machine only; MISSING lines need the command in the report.
후: # Hashes are the sha256 of the wheels on the build machine (docs/implementation/release-checklist.md R3).
docs/implementation/release-checklist.md 53행
전: - **전이 패키지 hash lock(R3):** 아직 0건이다(§6).
후: - **전이 패키지 hash lock(R3):** 개발·CI 설치(`requirements-dev.txt`, `requirements-desktop.txt`)는 Windows x64 CPython 3.11·3.13 wheel의 sha256으로 잠갔고, README의 개발 설치와 CI는 `--require-hashes`로 설치한다. 다만 CI optional-runtime 작업의 extras 설치와 README의 데스크톱 설치(`-e '.[desktop]'`)는 hash 없이 설치한다. 릴리스 빌드 lock(`requirements-release.txt`, CPython 3.13)은 아직 frozen 빌드에 쓰이지 않았다(§6).
docs/implementation/release-checklist.md 114행
전: | R3 | 전이 패키지 wheel hash lock | 0건. 요구 파일·README·CI를 함께 바꾸는 `--hash` 안과 릴리스 빌드 lock 초안은 C4 산출이다(root 결정 대기) |
후: | R3 | 전이 패키지 wheel hash lock | 개발·CI 요구 파일은 hash로 잠갔고 CI가 `--require-hashes`로 설치한다(optional-runtime 작업의 extras 설치는 hash 없음). 릴리스 빌드 lock(`requirements-release.txt`)은 아직 frozen 빌드에 쓰이지 않았다 |
```

r5의 네 줄은 p8도 pB도 검토하지 않았다. 판정 r3에 따라 docs 검토자가 이 차이를 비작성자로 검토한다. 설치 변경의 증거는 여전히 이 commit의 정확한 commit CI(3.11·3.13)다. product-results 41행(`22efcfb`)의 남은 게이트 '전이 wheel hash lock(R3)'은 r5가 고치지 않았다. 새 R3 행이 적듯 릴리스 빌드 lock이 아직 frozen 빌드에 쓰이지 않았기 때문이다.

검토: pB의 검토 r1(CHANGES_REQUESTED S3 4) 가운데 PB-C4-01(릴리스 lock 초안에 `desktop` extra 누락)과 PB-C4-02(요구 파일 lock·README·CI는 함께만 바뀌어야 함)가 이 묶음의 지적이었다. p8 r2가 둘을 반영했고 pB 재확인 r2가 ACCEPTABLE S3 0으로 닫았다. p8 r4(`r4-lock`)가 판정 r2의 hash를 넣었고, pB 재확인 r3(`r4-lock/report.md` `0baee4fa` 대상)가 ACCEPTABLE, OPEN S0 0 · S1 0 · S2 0 · S3 0으로 판정했다. r3는 더해진 hash 7개가 JSON과 pin별로 같고, r2 hash가 하나도 빠지지 않았으며, 나머지 4파일이 r2와 bytes가 같다고 적었다. r3의 관찰은 셋이다. O-1은 hash 7개의 bytes를 대조할 수 없다는 것, O-2는 cp313 job에서 받아들여지는 wheel이 셋 늘었다는 것이다. O-3(r2 경미 n-1)은 C4-DOCS 둘째 판 `22efcfb`이 checklist 105행을 `--output '<새 결과 폴더>'`로 고쳐 닫혔다.

- 부모 대조: 부모는 `10820e2`('feat: judge open format versions, G1U policy and record context')다. 묶음 다섯 경로의 부모 blob은 `42e23f4`의 blob과 같고, `requirements-release.txt`는 둘 다에 없다. `docs/implementation/release-checklist.md`의 부모 blob은 C4-DOCS 둘째 판 `22efcfb`의 blob과 같다. `22efcfb`는 부모의 조상이다. 이 생성기는 부모에서 이 여섯 blob만 단언하고, 그 밖의 경로에 관한 사실은 고정 commit `42e23f4`·`22efcfb`에서 읽는다. `22efcfb`의 부모는 `42e23f4`이고, 바뀐 경로는 문서 셋뿐이다. 이 검토 문서는 부모에 없는 새 파일이다.
- 공개하는 파일: `build/c4-release-refresh/r5-lock/candidate/`의 bytes 그대로다(판정 r3). sha는 r5 `sha256.txt`와 같다. `requirements-dev.txt`·`requirements-desktop.txt`·`README.md`·`core.yml`은 r4-lock과 bytes가 같고, `requirements-release.txt`는 r4-lock(= r2)과 1·4행만 다르다. `requirements-dev.txt` 밖의 r4-lock 넷은 r2 후보(`build/c4-release-refresh/r2/candidate/`)와 bytes가 같다. checklist는 `22efcfb` blob과 53·114행만 다르다. r4-lock의 sha는 r4 `sha256.txt`, r4 보고 §1, 재확인 r3 §0의 값과 같다. 공개 경로는 일곱(r5 여섯과 이 검토 문서)이고 `src/`·`tests/` 경로는 없다.
- 부모 대비 줄 수(`git diff --no-index --numstat`에 부모 blob을 stdin으로 준 값, LF로 나눈 줄의 difflib 셈과 같음): `requirements-dev.txt` +46/−18, `requirements-desktop.txt` +6/−3, `requirements-release.txt` +78/−0, `README.md` +3/−2, `.github/workflows/core.yml` +5/−3, `docs/implementation/release-checklist.md` +2/−2.
- 실행 범위: p8 r4와 pB r3는 pytest 0, 네트워크 0, Git 쓰기 0을 적었다. 네트워크를 쓴 것은 root의 PyPI 메타데이터 읽기 하나다(판정 r2). 이 생성기도 네트워크를 쓰지 않았다.
- 검토자와 작성자: 실린 세 보고의 검토자 pB는 이 단위의 작성자가 아니고, 작성자 p8은 어느 판도 검토하지 않았다. cp311 hash 기록과 r5 편집은 root가 했다. r5의 네 줄은 p8·pB가 보지 않았고, 판정 r3에 따라 docs 검토자가 검토한다. 모두 Claude이므로 D06 예외다.

- 비작성자 검토 r1(rcy-claude-pb, root 배정 r257, CHANGES_REQUESTED S3 4, 검토자가 쓴 파일): `build/c4-release-refresh/review-pb-r1/report.md` SHA256 `d8608332fa27729ec7a8f6371221fff9e4fa9e75b293d72328922582a1d87261`.
- 비작성자 재확인 r2(rcy-claude-pb, root 배정 r265, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/c4-release-refresh/review-pb-r2/report.md` SHA256 `936aa71c838604bc95b84770eb9083d17246f4e402a6577fedecb59f50f68fa3`.
- 비작성자 재확인 r3(rcy-claude-pb, root 배정 r272, C4-LOCK r4 대상, ACCEPTABLE S3 0, 검토자가 쓴 파일): `build/c4-release-refresh/review-pb-r3/report.md` SHA256 `4b8666927d9a3695727af44a9b9aef745a86c9e54009d532c9c606b9d4876e15`.
- 작성자 보고·도구·실행 기록(p8): `build/c4-release-refresh/report.md` `4e1706cd433b65d03a6549ab4e943e63c878539e563d9cd973e7568a15ab93ec`, `build/c4-release-refresh/r2/report.md` `63e1472075146371011ce8dcc01b0b4a84906bdde573041122457b6317bda80b`, `build/c4-release-refresh/r2/runs/readme-flow-cp313.txt` `b62b695fa089cc2798808ae5a28da0e5a09d06fa4f693f2cd572ac64217fa85e`, `build/c4-release-refresh/r2/runs/dryrun-release-cp313.txt` `5c32744548c7a545b145b1620c2c172099f717ac8a562ae5c904848f283da014`, `build/c4-release-refresh/r4-lock/report.md` `0baee4fa37b577642cdeda8bbefa4fc60561dce18f562e93bb611622999b5347`, `build/c4-release-refresh/r4-lock/sha256.txt` `5ac0df623711b4969b180fc83554104209d38c5aa4d60cc41fb2794b112bc62f`, `build/c4-release-refresh/r4-lock/verify-lock.json` `712e889c4e42c91690d816a817c51d82230c05f0aa4acc4d37f4e0bee0e7dc03`, `build/c4-release-refresh/r4-lock/runs/dryrun-dev-cp311.txt` `f03be333c3057ac53ed0d123c158c8284b332692a7cb13d2e678058f1c46bfa9`, `build/c4-release-refresh/r4-lock/runs/dryrun-dev-cp313.txt` `7dea60046b0b5ca58df204e3be30a89a5bb723c78f5af12c2f329383b9708435`, `build/c4-release-refresh/r4-lock/tools/make_lock.py` `c74e4893fc8523ae2c7f4ac83ad62a7dd0b58b414d22aa7260920f2f21281163`, `build/c4-release-refresh/r4-lock/tools/verify_lock.py` `4901b26f891a9db4ec5cc5b5b8bd274f1cb85570f67bb15ccc49b4a05eef7fc0`, `build/c4-release-refresh/wheel-inventory.json` `3e357d04a453bddf2d8877174bab7431c7b5279f6454670e74f778aa8ead8da4`.
- 검토 증거(pB): `build/c4-release-refresh/review-pb-r1/runs/ci-proposal-cp313.txt` `d735cf217788d9c06f6e5b101037663ae1ba8b312f03643d563d5c6bddfc0a04`, `build/c4-release-refresh/review-pb-r3/verify-r4.json` `bbdab0ad62a98840adffa9f356df72494c35af321e0835907dedd5b5edd72c3e`, `build/c4-release-refresh/review-pb-r3/tools/verify_r4.py` `0fcd027b0081a44c85e51e1b28507375d22dd07be88e84df40ab634c0c51c78e`, `build/c4-release-refresh/review-pb-r3/runs/dryrun-dev-cp311.txt` `cb3b99cea127fb918d1254b9d244a845e02894553073f65ee34810191968085f`, `build/c4-release-refresh/review-pb-r3/runs/dryrun-dev-cp313.txt` `d514606e27a7f13beb5f3b87db1e4d7441d4efd5aeb20c36ae737e9874960dd2`.
- 판정과 root의 hash 기록: `build/c4-release-refresh/decisions-r1.json` `9b23d9ba4a8a21a0fd53f8aaec181c2bac414c1db0afdaaa1fe738321592905e`, `build/c4-release-refresh/decisions-r2.json` `505847b6b2651f9ee296f1d7491fe009c8a634534881c1d5aad00c1c83d79e9c`, `build/c4-release-refresh/decisions-r3.json` `05b910c0506a80e1fb7425b4ab31e128d9351a7be2b4bd79b0355adf824f01e3`, `build/c4-release-refresh/cp311-hashes.json` `66934edca8974d579d736523f479946ed68f9e5180e50dec7e7b245cbb7ea046`.
- r2 묶음 후보(세 개는 공개 bytes와 같음): `build/c4-release-refresh/r2/candidate/requirements-dev.txt` `b6b46603c94b7d2a05917fe497ead23d83bae69d3e067776d7e321a11e2e80e2`, `build/c4-release-refresh/r2/candidate/requirements-desktop.txt` `e41ffd7d02b199cd035b589a9c650f568056ab1b1a0481cb6db1581645fde2d7`, `build/c4-release-refresh/r2/candidate/requirements-release.txt` `4171edf8085e949a6a03c00cf32b2dedf007b480339bdead60879c107b044df1`, `build/c4-release-refresh/r2/candidate/README.md` `295f9bce557c5b87af6d77a00cbed75900c3a324decf81033cb662613da0e482`, `build/c4-release-refresh/r2/candidate/.github/workflows/core.yml` `b353352484f3201a5cde790a5c2edf00496d7760c758db217ff2dd90e9bb5930`.
- r4-lock 묶음(pB r3 대상, 넷은 공개 bytes와 같음): `build/c4-release-refresh/r4-lock/candidate/requirements-dev.txt` `51e0a670f1d207522424ad73e7cd5c650abb3b39c1424181f1b22b31b5ec4b81`, `build/c4-release-refresh/r4-lock/candidate/requirements-desktop.txt` `e41ffd7d02b199cd035b589a9c650f568056ab1b1a0481cb6db1581645fde2d7`, `build/c4-release-refresh/r4-lock/candidate/requirements-release.txt` `4171edf8085e949a6a03c00cf32b2dedf007b480339bdead60879c107b044df1`, `build/c4-release-refresh/r4-lock/candidate/README.md` `295f9bce557c5b87af6d77a00cbed75900c3a324decf81033cb662613da0e482`, `build/c4-release-refresh/r4-lock/candidate/.github/workflows/core.yml` `b353352484f3201a5cde790a5c2edf00496d7760c758db217ff2dd90e9bb5930`.
- root 편집 r5(판정 r3, p8·pB 미검토, docs 검토자 몫): `build/c4-release-refresh/r5-lock/make_r5.py` `014130e84900d0121c75c216bb0e8662a2e8a875ea99c3b9855a593644eabfa9`, `build/c4-release-refresh/r5-lock/sha256.txt` `bab9a11a96ab365c17a009ee51cabe83f69782a7d3962e8a8057c924c5f43c38`.
- 공개 파일(이 commit, LF SHA256):
  - requirements-dev.txt `51e0a670f1d207522424ad73e7cd5c650abb3b39c1424181f1b22b31b5ec4b81`
  - requirements-desktop.txt `e41ffd7d02b199cd035b589a9c650f568056ab1b1a0481cb6db1581645fde2d7`
  - requirements-release.txt `e26315aee854d385078881422aee04a4268667b4a41dcd09e1651361d30f3aac`
  - README.md `295f9bce557c5b87af6d77a00cbed75900c3a324decf81033cb662613da0e482`
  - .github/workflows/core.yml `b353352484f3201a5cde790a5c2edf00496d7760c758db217ff2dd90e9bb5930`
  - docs/implementation/release-checklist.md `e6944897ca088e404dc97aec38ca281dd9bed1546f446f2e0ca28363abbd5e50`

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

## 비작성자 재확인 r3(rcy-claude-pb, root 배정 r272, C4-LOCK r4 대상, ACCEPTABLE S3 0, 검토자가 쓴 파일) 원문

ACCEPTABLE — OPEN S0 0 · S1 0 · S2 0 · S3 0. C4-LOCK r4 재확인(rcy-claude-pb, root 배정 r272, 대상 `r4-lock/report.md` `0baee4fa37b57764`).
- **hash가 JSON과 맞는다:** `requirements-dev.txt`에 더해진 hash 7개가 `cp311-hashes.json`(`66934edc`)과 pin별로 정확히 같다.
  - r2 hash는 하나도 빠지지 않았다.
  - 출처 없는 hash 0, 버전 변경 0
- **파일 이름:** JSON의 파일 이름 7개는 PEP 427 이름으로 읽힌다. 배포 이름·버전이 pin과 같고, 태그(cp311-cp311-win_amd64 4, cp311-abi3-win_amd64 1, py3-none-any 2)가 모두 Windows x64 CPython 3.11에서 받아들여진다.
- **두 환경 모두 덮임:** 네 pin 모두 cp311과 cp313 양쪽에서 받아들여지는 hash가 있다.
- **묶음의 나머지 4파일은 r2와 bytes가 같다:** `requirements-desktop.txt`, `requirements-release.txt`, `README.md`, `core.yml`.
- **`requirements-dev.txt`의 r2 대비 차이:** hash 줄, MISSING 표지 4개 제거, setuptools 위 주석 2줄 문구뿐이다(내용 같음).
- **새 다운로드 0:** pip cache의 최신 파일은 여전히 2026-12-24T16:01:21이다. JSON은 root의 PyPI 메타데이터 읽기 기록이다(판정 r2, 이 단위 밖).
- **cp313 해석은 그대로다:** 로컬 wheel 22개만으로 `--require-hashes` 오프라인 해석 21개가 r2와 같다.
- **미검증:** cp311은 이 PC에 그 wheel bytes가 없어 hash 7개의 bytes 대조와 해석을 할 수 없다. 최종 증거는 묶음 commit의 CI(3.11·3.13)다.
- 검토자 판정이며 최종 승인 아님

# C4-LOCK r4 재확인(pB)

## 0. 대상과 방법

| 항목 | 값 |
|---|---|
| 대상 | `r4-lock/report.md` `0baee4fa`, `r4-lock/candidate/`(dev `51e0a670`, desktop `e41ffd7d`, release `4171edf8`, README `295f9bce`, core.yml `b3533524`), `cp311-hashes.json` `66934edc` |
| 비교 기준 | r2 후보(`r2/candidate/`, 내 r2 재확인 `review-pb-r2/report.md` `936aa71c` ACCEPTABLE) |
| 내 실행(네트워크 0, pytest 0) | `tools/verify_r4.py`: r2·r4 hash 집합 비교, JSON 파일 이름의 PEP 427 해석과 태그 판정(`packaging.tags`, Windows x64 cp311·cp313), pin별 두 환경 덮기 → `verify-r4.json` |
| | 로컬 wheel 22개 wheelhouse로 `--no-index` dry-run cp313·cp311(`runs/`) |
| | 묶음 4파일 `cmp`, pip cache 최신 시각 |

## 1. 확인

| 항목 | 결과 |
|---|---|
| 더해진 hash = JSON | coverage +2(`21745c08` py3-none-any, `35137f71` cp311), hypothesis +2(`b48cb851` cp311, `de9fe573` cp311-abi3), mypy +2(`a94c5a76` py3-none-any, `baf593f2` cp311), numpy +1(`a414504b` cp311). JSON 7개와 정확히 같다(`problems: []`) |
| 빠진 hash | 0(r2의 cp313 로컬 hash 네 개가 그대로 있다) |
| pin·버전 | 18줄(desktop은 `-r`), r2와 같다 |
| 두 환경 덮기 | coverage: cp311 2개·cp313 2개, hypothesis: 2·2, mypy: 2·2, numpy: 1·1. 나머지 pin은 r1·r2 그대로 |
| 묶음 4파일 | r2와 bytes가 같다(`cmp`) |
| 공개 C4-DOCS `456ce99` | `42e23f41`의 후손이다. README·core.yml·두 요구 파일을 바꾸지 않았다(diff 0). 묶음의 부모 파일이 같다 |
| 새 다운로드 | pip cache 최신 2026-12-24T16:01:21(r1·r2 때와 같음). 이 단위의 실행은 모두 `--no-index`·`PIP_NO_INDEX=1`·cache 끔 |
| cp313 오프라인 해석 | rc 0, "Would install" 21(`runs/dryrun-dev-cp313.txt`). r2와 같은 집합 |
| cp311 오프라인 해석 | rc 1, `No matching distribution found for coverage==7.17.3`(`runs/dryrun-dev-cp311.txt`). 새 hash의 wheel bytes가 이 PC에 없어서다. 미검증으로 남는다 |

## 2. 관찰(차단 아님)

- **O-1:** hash 7개의 bytes는 이 PC에서 대조할 수 없다. 기록(root의 PyPI 메타데이터 읽기)이 유일한 근거이고, 틀리면 CI 3.11이 hash 불일치로 설치 단계에서 실패한다. 이는 lock이 의도대로 막는 것이다. CI 3.11·3.13 결과를 묶음 공개의 최종 증거로 둔다(r4 보고와 같음).
- **O-2:** cp313 job에서 받아들여지는 wheel이 셋 늘었다(coverage·mypy의 py3-none-any, hypothesis의 cp311-abi3). pip은 태그가 가장 구체적인 cp313-cp313 wheel을 고르지만, 어느 쪽이든 hash가 lock 안에 있다.
- **O-3:** r2 재확인의 경미 n-1(`gpu_frozen_smoke.py --output`은 새 폴더)은 이 단위 범위 밖이다(문서 묶음은 C4-DOCS로 이미 공개됨).

## 3. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, pytest 0, 네트워크 0
- **쓰기:** `review-pb-r3/`(이 보고, `tools/verify_r4.py`, `verify-r4.json`, `runs/`)뿐이다. scratch wheelhouse는 지웠다.
- GS-P11b의 백그라운드 회귀 실행은 그대로 이어지는 중이고, 이 재확인 뒤 돌아간다.
