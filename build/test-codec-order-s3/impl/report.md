**REVIEW_READY — TEST-CODEC-ORDER-S3 구현(제품안 a2, BASE G1U 공개 후보 b1ad8f3).** `schema.py:933` 한 줄을 codec 없는 UTF-16 길이 계산으로 제자리 교체했다(줄 수 3988 유지, D18 좌표 불변). native-memory fixture에 rebinding 단계를 더했고(prior = G1U 최종 `da01c7a7…`), 시험 loader에 G1U 복원 고리를 하나 더했다. 새 fresh-subprocess 회귀 시험을 두었다. 작성자 게이트 결과는 다음과 같다: 새 시험 LF·CRLF 각 18/18(N 540·L 8 관측 0 위반), 순서 O-01~03 PASS(GS11→36 node 37 PASS), native-memory 4·profile shape 96·G1U 25 PASS, 정적 3종 PASS, 자기 변이 MX-1·MX-2 KILLED, 전 scalar 동치 0 불일치. 남은 것은 HEAVY 요청(세 모듈 B 1112, 정확 tree, r06형 순서)과 비작성자 검토다.

## 0. 정보

| 항목 | 내용 |
|---|---|
| 배정 | TEST-CODEC-ORDER-S3 구현(root 배정 r26) |
| 작성자 | rcy-claude-pb(w5:pB). 진단 작성자(root 하위 에이전트)가 아니다. 자기 최종 승인은 하지 않는다. D06 예외(같은 모델 Claude) |
| 판정·진단 | `../decision-r1.json` `fe456cfb…`(제품안 a2), `../report.md` `2bb62794…` |
| BASE | `b1ad8f3facc060e37ecac454305e6602db9f2235`(G1U 공개 후보). raw git blob 477개(`base-b1ad8f3-blobs.tar` `8d309d51…`, `base.json`). schema `da01c7a7…`, fixture `0d16599b…`, catalog 시험 `d2604d08…`은 G1U r5와 같다 |
| 경우의 수 | `case-space.md`를 코드보다 먼저 썼고 `precode-seal.json`이 봉인했다(9694 B, `f50a8b66…`). `build_candidate.py`가 봉인 hash를 확인한 뒤에만 후보를 만든다 |
| 하위 에이전트 | 쓰지 않았다. Workflow 도구도 쓰지 않았다 |

## 1. 후보(`candidate/`, 정확 4파일, 모두 LF·CR 0)

줄 수는 빈 줄을 포함한다(`diffs/summary.json`).

|파일|bytes|LF sha256|BASE 대비|
|---|---:|---|---|
|`src/recoryn/schema.py`|148323|`5b3696bdb77ee82292f76ec90a3378bba23ef7a2bfe275eeecd33a3ed67e0c9b`|+1/−1(3988 → 3988). 933행만 바뀜|
|`tests/fixtures/g09_inventory_native_memory_literals_v1.json`|183259|`ea7d7d143a1c151cd13fd06261c2023952929ec4408a9249e5825087f68873fe`|+4/−4(값 4개, 길이 같음)|
|`tests/unit/test_schema_catalog.py`|4399641|`4c1081173f1cd4ccc0507e11761d68a9c5dcf790cccaac9dedd7848eabdf8b98`|+24/−5|
|`tests/integration/test_management_codec_no_io.py`(신규)|11134|`2ca7e0bf8c571cc93044a603b9b3b051dad7645d8119399eaf7c50a696f5178a`|+267|

- **`schema.py:933`.** `or (len(value.encode("utf-16-le")) > 510)`을 `or (2 * (len(value) + sum(ord(c) > 0xFFFF for c in value)) > 510)`로 바꿨다.
  - `build_candidate.py`가 단언한 것: 바뀐 줄 `[933]`, 줄 수 동일, 그 줄에 `utf-16` 없음.
  - lone surrogate는 이 줄 전에 `_mb_text`(`:904-907`)가 거부한다. CODEC-L-07이 이를 고정한다.
- **fixture**
  - `rebinding`: prior_fixture `de7490be…` → `0d16599b…`(G1U), prior_source `ceaab4a3…` → `da01c7a7…`(G1U), current `da01c7a7…` → `5b3696bd…`
  - `source_binding.current_source_SHA256` → `5b3696bd…`
  - 좌표 값, effective hash, literals·observability는 그대로다. 원 fixture를 `json.dumps(…, ensure_ascii=False, indent=2) + "\n"`로 재현할 수 있음을 먼저 확인했다.
- **catalog 시험**
  - `_native_memory_fixture`의 fixture sha, rebinding 3값, source_binding 1값을 바꿨다.
  - 복원 사슬 맨 앞에 G1U 고리(19줄)를 더했다. 현재 fixture에서 G1U fixture를 bytes까지 만들어 길이 183259와 `0d16599b…`를 단언한다. 기존 d27 이하 사슬은 그대로다.
- **신규 시험.** 노드 18개다.
  - `test_management_codec_case_space_literals` 1(분모 literal: 60 case, 540, L 8)
  - `test_management_codec_no_io[E-W]` 9(E×W 칸마다 fresh `sys.executable -I -B` 자식 1개, 60 case 측정)
  - `test_management_name_length_boundary[CODEC-L-01~08]` 8
  - 자식은 측정 구간에서 계수 4종을 센다: `encodings.search_function` 호출(setprofile), `builtins.__import__` 호출(맨 바깥 계수 wrapper), audit `import`·`open`, guard 시도(`_management_no_io` 목록 복제).
  - 기대는 fixture 손 필드와 손 길이 표에서만 가져온다. 제품 함수나 상수로 기대를 계산하지 않는다.
  - 환경 전제(PySide6의 `__import__` 교체, 합성 hook 도달, cold의 codec 미적재 등)는 자식이 기록하고 부모가 단언한다.

## 2. 작성자 게이트 결과

실행기는 `runner.py`(G1U 실행기 사본, TEMP `recoryn-pb-codec`, 메모리 gate RAM 8 GB·커밋 3 GB)다. 사본은 BASE blob 477개에 후보를 덮었고, CRLF는 `.py`만 바꿨다. 각 실행은 1회이고 자동 retry는 0이다.

|실행|결과|
|---|---|
|`new-lf-r3` / `new-crlf-r3`|18/18 / 18/18(phase 54 PASS, 실행 중 파일 불변, 노드 집합 일치: `runs/new-r3-postcheck.json`)|
|`native-lf-r2`|native-memory 4/4|
|`impact-shape-g1u-r3`|121/121 = profile shape 감사 계열 96 + G1U 신규 25|
|`O01-gs-caw-r2`(GS11 → CAW-01)|2/2|
|`O02-caw-gs-r2`(역순)|2/2|
|`O03-gs-36-r2`(GS11 → 진단 36 node, `u2obs17-nodes.txt` `d356956d…`)|**37/37**(BASE r14에서는 36 FAIL)|
|정적 3종(r3 사본, `static/*-r3.log`)|ruff check PASS, ruff format 241 files PASS, mypy 100 files PASS|
|`MX1-new-r3`(933행 codec 호출 복귀)|KILLED. 무I/O 6 node(E 3 × cold·module) + L 6행이 계수 단언에서 실패했다. 예: shiboken-cold 계수 (search 1, import 3, audit 2, guard 1)|
|`MX2-new-r3`(astral 항 제거)|KILLED. 정확히 L-04, L-05 두 행이 결과 단언에서 실패했다|
|`verify_equivalence.py`(작성자 검증, 시험 행 아님)|scalar 1,112,064개 불일치 0, BMP·보조평면 혼합 34,060쌍 불일치 0, 510 수락·거부 뒤바뀜 0(`equivalence.json`)|

- **r2와 r3의 관계:** r2와 r3는 새 시험 파일의 형식만 다르다(AST 동일, ruff format 적용). schema·fixture·catalog 시험은 bytes가 같다(`runs/new-r3-postcheck.json`). 그래서 r2의 native·O 결과가 r3 후보에도 그대로 성립한다.
- **분모 551 대응:**
  - N 540 = 9 node × 60 case, 모두 계수 0과 결과 기대 충족
  - L 8 = 8 node
  - O 3 = 위 O-01~03
  - 분모 literal 감사 1 node는 분모 밖의 구조 확인이다.

## 3. 무효·정정 기록(원본 보존)

- **`history/new-lf-r1-INVALID-harness-path`: 무효.** shiboken 3 node가 자식에서 `ModuleNotFoundError: PySide6`로 실패했다.
  - 원인: 실행기가 venv가 아닌 물리 interpreter로 pytest를 띄우고 site-packages를 `sys.path`로만 넣는데, 시험의 자식(`sys.executable -I`)은 그 경로를 받지 못한다.
  - 고친 것: 자식이 부모 시험 프로세스의 `sys.path`를 product src 뒤에 이어받게 했다. 저장소 관례(`child_environment`의 `PYTHONPATH`)는 `-I`에서 무시되므로 인자로 넘긴다.
  - CI와 일반 venv에서는 원래도 PySide6가 보였을 것이다(추론).
  - r1 CRLF는 실행하지 않았다.
- **실행기 사후 감사 불일치:** 새 시험 실행의 runner 종료 코드는 1이다. 실행기 감사가 "부모 프로세스의 recoryn 모듈 출처 ⊆ 사본 src"를 요구하는데, 이 시험은 제품을 자식에서만 import해서 출처 목록이 비어 있기 때문이다.
  - pytest 결과는 18 PASS다.
  - 감사의 나머지 두 항목(파일 불변, 노드 일치)은 따로 확인했다(`runs/new-r{2,3}-postcheck.json`).
  - 자식 출처는 각 자식의 `product_from_source` 단언이 맡는다.
- **진단 스케치와 다른 점:**
  - ① MX-2 검출은 2행이다(L-03은 510 B라 항이 없어도 수락).
  - ② O-03은 r06형이 아니라 GS11→36(r14형)이다(root 배정 r26 문구). r06형은 HEAVY로 넘겼다.
  - ③ `can+`(`positive_raw`)는 시험 사용처가 없는 fixture 필드라, 결과 기대는 "SchemaWireError 밖 예외 0"만 둔다.

## 4. HEAVY 요청(root)

1. **세 모듈 B 1112 LF·CRLF.** 대상은 property·schema·API 세 모듈이다.
   - catalog 시험이 바뀌었으므로 다시 실행한다. node 수는 변하지 않는다(catalog에 새 node 0).
   - 사본은 BASE b1ad8f3 + 후보 4파일이다.
   - 기대: 1112 PASS, failure·error·skip 0.
2. **정확 tree QA.** 정확 파일은 후보 4개와 공개용 사례 문서다. 사례 문서의 위치는 root가 정한다(§5).
3. **진단 r06형 순서.** U2 5 module 순서 뒤 36 node다. BASE에서 36 FAIL / 674 PASS였고, 후보 기대는 전부 PASS다.
4. **(선택) 변이 묶음.** MX-1·MX-2를 세 모듈 B와 신규 모듈 전체 선택으로 돌린다.

## 5. 공개 시 정할 것

- **사례 문서:** `case-space.md`를 공개 문서로 옮길 위치는 정해야 한다. 예: 신규 `docs/testing/codec-order-s3-cases.md`, 또는 `g09-migration-backup-cases.md`에 절 추가. 무I/O 계약(`:1477`)이 g09 문서에 있으므로 root가 정한다.
- **배정표 행:** 없다.
- **리뷰 문서:** 비작성자 검토 뒤에 만든다.

## 6. 미검증·한계

- shiboken6 6.12.0, Python 3.13.1, Windows 11 로컬만이다. 원격 CI(3.13.17), 실 3.11, frozen(PyInstaller) 앱, 다른 `__import__` 대체 라이브러리는 실측하지 않았다(합성 hook이 대리).
- `idna`(security/_core.py:116)는 관리 wire guard 밖이라 다루지 않았다(진단 §3).
- 이 단위는 관리 codec 경로의 무I/O만 고정한다. 앱 전체의 첫 호출 I/O를 다룬 것이 아니다.

## 7. 쓰기 범위와 운영

- **쓰기 범위:** `build/test-codec-order-s3/impl/`와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 배정표, 판정·진단 원본, 자동 메모리에는 쓰지 않았다.
- **메모리 L34:** 실행 전마다 확인했다(최저 RAM 12.8 GB, 커밋 5.9 GB). 동시 시험은 1개였다.
- **정리:** 끝난 사본 tree와 TEMP는 지웠다. spec, 로그, phases, results.xml, 사후 확인 JSON은 남겼다. 다시 만들려면 `build_runs.py`를 쓴다.
