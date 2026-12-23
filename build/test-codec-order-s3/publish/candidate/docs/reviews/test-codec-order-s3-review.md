# TEST-CODEC-ORDER-S3 관리 codec 무I/O 순서 의존 수정 검토

관리 codec은 계약상 파일 I/O를 하지 않아야 한다. 그런데 `schema.py:933`의 길이 검사가 처음 불릴 때 Python codec 조회(`utf-16-le`)를 하고, PySide6의 `__feature_import__` hook이 깔린 프로세스에서는 그 첫 조회가 무I/O guard 안에서 import I/O를 일으켰다. 그래서 시험 수집 순서에 따라 36개 node가 실패했다(U2OBS17). 제품 앱도 첫 호출에서 같은 I/O를 하므로 시험 쪽 예열(안 b)은 기각했고, 제품 쪽 수정(안 a2)을 택했다(판정 `build/test-codec-order-s3/decision-r1.json`, raw SHA256 `fe456cfb2fe126ba2e57d8cdd817035b19ef939ecbb33d7dbd9c294ea5f26b48`). 심각도는 S3(데이터 피해 없는 계약 위반)다.

수정과 시험:
- `src/recoryn/schema.py`: 933행 한 줄을 codec 없는 UTF-16 길이 계산으로 제자리 교체했다. 줄 수 3988을 유지해 D18 native-memory 좌표가 바뀌지 않는다.
- `tests/fixtures/g09_inventory_native_memory_literals_v1.json`: source hash를 G1U 최종본 위에서 다시 결속했다.
- `tests/unit/test_schema_catalog.py`: fixture loader에 G1U 복원 고리를 하나 더했다.
- 새 `tests/integration/test_management_codec_no_io.py`: 새 subprocess에서 PySide6 hook과 합성 hook을 깔고 관리 codec이 I/O를 하지 않음을 확인한다. 길이 경계 행도 둔다. LF·CRLF 각 18 PASS다.

진단 BASE에서 36개 node가 순서 의존으로 실패했고, 후보에서는 같은 순서로 37 PASS다.

진단은 오케스트레이터 rcy-claude04의 하위 에이전트가, 구현은 rcy-claude-pb가, 비작성자 검토는 rcy-claude-pa가 했다. 아래에는 진단 보고와 검토 R1을 바이트 그대로 싣는다. 진단 보고는 하위 에이전트의 .md 쓰기를 하네스가 막아 오케스트레이터가 증거를 대조한 뒤 원 파일에 저장했다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 모두 Claude 세션이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- 진단 원문: 원 파일 `build/test-codec-order-s3/report.md`, raw SHA256 `2bb6279444cbda1c83faf47037d4e8b635bc01576b761677de6107f148b9b488`. REPRODUCED.
- 검토 R1 원문: 원 파일 `build/test-codec-order-s3/review-pa-r1/report.md`, raw SHA256 `21659dbd2dc07bfe07501876a769adf560ecd5ae85f2b1a072fd3f31431947a4`. ACCEPTABLE, S0~S3 모두 0. 의미 동치, 좌표 불변, rebinding, 무I/O 시험 판별력(변이 6/6 KILLED), 순서 재현 해소를 직접 확인했다.
- 작성자 증거: `build/test-codec-order-s3/impl/report.md`, raw SHA256 `f2e2287d4169ef39cf05e02d2014aa6e394788ca07f51db1f4b887430e038e28`.
  - src/recoryn/schema.py LF SHA256 `5b3696bdb77ee82292f76ec90a3378bba23ef7a2bfe275eeecd33a3ed67e0c9b`
  - tests/fixtures/g09_inventory_native_memory_literals_v1.json LF SHA256 `ea7d7d143a1c151cd13fd06261c2023952929ec4408a9249e5825087f68873fe`
  - tests/unit/test_schema_catalog.py LF SHA256 `4c1081173f1cd4ccc0507e11761d68a9c5dcf790cccaac9dedd7848eabdf8b98`
  - tests/integration/test_management_codec_no_io.py LF SHA256 `2ca7e0bf8c571cc93044a603b9b3b051dad7645d8119399eaf7c50a696f5178a`

## 진단 원문

REPRODUCED — 순수 main 4d7b297에서 U2OBS17의 36 FAIL(schema_catalog 13 + wire_api 23)을 재현했다. node 집합과 assertion 위치(`tests\unit\test_schema_catalog.py:520`)가 같다. 최소 재현은 node 2개다(GS11-X-UI-initial → CAW-01). 원인은 두 조건이 겹치는 것이다.
- PySide6(shiboken6 6.12.0)가 먼저 import되어 `builtins.__import__`가 `__feature_import__`로 바뀌어 있다.
- 그 상태에서 `schema.py:933`의 `encode("utf-16-le")`가 guard 안에서 codec을 처음 찾는다.

이때 shiboken hook이 `inspect.getsource` → `linecache` → Python 수준 `os.stat`을 호출한다.

# TEST-CODEC-ORDER-S3 (U2OBS17) 진단 보고

- 진단은 root rcy-claude04의 진단 하위 에이전트가 했다. 하위 에이전트의 .md 쓰기를 하네스가 막아서 root가 이 본문을 저장했다.
- 저장 전에 root가 핵심 증거를 대조했다.
  - `runs/r14` 36 failed / 1 passed
  - `runs/r17`(a2) 37 passed
  - `u2obs17-nodes.txt` d356956d…
  - `probes/p3_equivalence.py` 7ef0458e…
- 쓰기는 이 폴더에만 했다. repo의 src/tests/docs 수정, git 쓰기, 네트워크 사용은 0이다.
- 기준 사본은 `git -c core.autocrlf=false archive 4d7b297`(main-4d7b297.tar c30f04b4…)이다. 사본의 schema.py LF sha256은 native-memory fixture의 current_source_sha256과 같다.
- 환경: Python 3.13.1, pytest 9.2.0, PySide6/shiboken6 6.12.0, offscreen
- 실행 규칙: 매 실행 전에 메모리를 확인했다. 시험 프로세스는 한 번에 1개였고, 전체 suite와 coverage는 돌리지 않았다.

## 1. 메커니즘

```
schema._mb_name (schema.py:933) value.encode("utf-16-le")
 └ C codec cache miss → encodings.search_function
    └ __import__('encodings.utf_16_le', …)   ← builtins.__import__ = shiboken6 __feature_import__
       └ shibokensupport/feature.py feature_imported → _mod_uses_pyside
          └ inspect.getsource → linecache.updatecache → os.stat(...)  ← guard → AssertionError("MANAGEMENT_IO_ATTEMPT:os.stat")
```

36건이 모두 실패하는 이유는 다음과 같다.
- `_mod_uses_pyside`는 TypeError, OSError, SyntaxError만 잡는다. 그래서 AssertionError가 밖으로 나간다.
- `encodings.search_function`은 ImportError만 잡는다. 그래서 codec lookup이 실패하고, 실패 결과는 cache되지 않는다.
- 이후 guard 안의 모든 `_mb_name` 호출이 같은 경로로 다시 실패한다.

원 가설의 정정:
- lazy import만으로는 guard에 걸리지 않는다. importlib는 `nt.stat`과 `_io.open_code`를 쓰는데, guard는 이를 보지 못한다.
- 그래도 I/O가 없는 것은 아니다. audit hook으로 보면 PySide6가 없어도 첫 호출에서 pyc 파일 열기가 일어난다.
- PySide6가 있으면 codecs.py와 utf_16_le.py 원문 읽기까지 더해진다.
- 실제 데스크톱 앱은 PySide6 process다. 따라서 관리 codec 무I/O 계약(`docs/testing/g09-migration-backup-cases.md:1477`)은 첫 `_mb_name` 호출에서 실제로 깨진다.

PySide6 import의 출처는 `tests/integration/test_deletion_history_authority.py:534-537`의 module fixture `history_application`이다. 이를 처음 쓰는 시험이 GS11-X-UI-initial이다.

공개 CI 순서가 통과하는 이유: `tests/release/test_build_inputs.py:270-271`의 module 수준 parametrize `"libiomp5md".encode("utf-16-le")`가 수집 시점에 guard 밖에서 codec을 예열한다. r16에서 release node 1개를 더하자 3 passed가 됐다.

## 2. 최소 재현과 대조

| run | 조건 | 결과 |
| --- | --- | --- |
| r07 | GS11-X-UI-initial → CAW-01 | 1 failed, 1 passed (`test_schema_catalog.py:520`) |
| r08 | CAW-01만 | 1 passed |
| r09 | 역순 | 2 passed |
| r11 / r13 | PySide6 + `"".encode("utf-16-le")` / `codecs.lookup` 예열 | passed |
| r12 | PySide6 + `import encodings.utf_16_le`만 | **failed**(예열 불충분) |
| r14 | GS11 + 36 node | 36 failed / 1 passed(U2OBS17 집합과 같음) |
| r15 | r14 + encode 예열 | 37 passed |
| r16 | GS11 → CAW + release node 1 | 3 passed(수집 시 예열) |
| r06 | U2형 환경, 5 module U2 순서 뒤 36 node | 36 failed / 674 passed |

예열의 충분 조건(not_proven 해소): guard 밖에서 같은 철자로 `"".encode("utf-16-le")` 또는 `codecs.lookup("utf-16-le")`를 호출하면 충분하다. `import encodings.utf_16_le`만으로는 부족하다.

## 3. 다른 lazy codec·module

- guard를 거치는 관리 경로에서 lazy codec은 `encodings.utf_16_le`(`_mb_name`) 하나다.
- utf-8과 ascii는 C fast path라 lookup이 0이다.
- `idna`(security/_core.py:116)는 관리 wire guard에 도달하지 않는다. 같은 부류의 잠재 위험으로만 기록한다.
- 동적 확인(p5): wire fixture 60 case 기준으로, 예열이 없으면 search 1, `__import__` 1, audit 2(plain)·4(PySide6)였다. 예열 뒤에는 모두 0이다.

## 4. 수정안 비교(build 사본 실험)

| 안 | 내용 | 결과 | 계약 |
| --- | --- | --- | --- |
| a1 | schema.py 끝에 `"".encode("utf-16-le")` 문장 추가 | GS11→36: 37 passed, owned 3 module: 1083 passed / 5 failed(native-memory sha 결속) | 첫 I/O를 import 시점으로 옮긴다. 철자 의존 |
| **a2(권고)** | 933행 1줄 제자리 교체: `or (2 * (len(value) + sum(ord(c) > 0xFFFF for c in value)) > 510)` | GS11→36: 37 passed(codec 미로드), owned 3 module: 1083 passed / 5 failed(같은 결속). 전 scalar 1,112,064개에서 불일치 0(p3) | codec 의존을 없애 경로상 I/O 0을 구조적으로 보장한다. surrogate는 `_mb_text`가 먼저 거부한다(경우의 수 행으로 고정 필요) |
| b | 시험 3사본의 guard 진입 전에 encode 예열 | 1088 passed, 재결속 불필요 | 제품의 실제 첫 호출 I/O는 그대로 남고 guard가 가린다. 사본 3개 동기화 부담 |

a1과 a2의 5 failed는 `test_schema_catalog.py:5678`이 schema.py LF sha를 `rebinding["current_source_sha256"]`과 대조하기 때문이다. schema.py를 바꾸는 제품안이면 native-memory 재결속이 필수다.

a2의 수정 대상:
1. `src/recoryn/schema.py:933`의 1줄. 행 수가 보존되어 3390행 이전 좌표는 바뀌지 않는다.
2. `tests/fixtures/g09_inventory_native_memory_literals_v1.json`의 rebinding 단계 추가(prior는 G1U 최종 SHA).
3. `tests/unit/test_schema_catalog.py`의 fixture 길이·sha와 rebinding 기대.
4. fresh subprocess 회귀 시험(실제 PySide6.QtCore와 합성 stat-hook `__import__`, 60 case에서 search, import, audit, guard attempt가 모두 0).

## 5. 경우의 수 스케치

- 입력 분할
  - E(환경) 3: none, shiboken, synthetic
  - W(codec 상태) 3: cold, module-only, cache-warm
  - P(경로) 5: bindings 정상, bindings malformed, encode_management, plan physical name, CAN-18
  - L(이름 길이 경계) 8: BMP 255/256, astral 127+a / 128 / 127+aa, 한글 255, lone surrogate, 빈 이름
- 분모
  - 무I/O: E×W 9 × fixture 60 = 540
  - 의미: L 8
  - 순서: GS→CAW, CAW→GS, r06형 3
  - 합계 551
- hand oracle
  - UTF-16LE 바이트 수 = 2×(len + 보조평면 문자 수), 510 이하이면 수락
  - 손 계산: 255×2=510, 256×2=512, 127×4+2=510, 128×4=512, 127×4+4=512
  - 무I/O 계수는 모두 0이다.
  - PASS, xfail, skip으로의 전환은 금지다(cases-u2.md:53).
- mutation
  - 933행을 원래 codec 호출로 되돌리면 shiboken·synthetic × cold·module-only 4행이 FAIL해야 한다.
  - `ord(c)>0xFFFF` 항을 지우면 astral 경계 3행이 FAIL해야 한다.

## 6. 직렬 순서

- G09a-D28-G1U가 schema.py, test_schema_catalog.py, native-memory fixture를 고치고 있다. 그래서 이 수정은 G1U 통합 뒤에 시작하고, G1U 최종 LF SHA를 새 rebinding의 prior로 삼는다.
- a2는 좌표 값을 바꾸지 않는다. 다만 G1U가 933행이나 `_mb_name`을 바꿨다면 diff를 다시 확인한다.
- 검토는 진단 작성자(root 하위 에이전트)도, 수정 작성자도 아닌 세션이 한다.

## 7. 미검증·한계

- 실행하지 않음: 전체 suite, 공개 CI, 변형 tree의 mypy, 재결속 절차
- 확인 범위
  - shiboken은 6.12.0만 확인했다.
  - PySide6 외 `__import__` 대체 라이브러리는 조사하지 않았고, 합성 hook 행이 그 대리다.
  - frozen(PyInstaller) 앱의 PYZ 안 lazy import는 실측하지 않았다.
- 실행 기록: `run_node.py`는 중간에 개정했다. r01~r06은 이전 판으로 돌렸고, r05는 무효다.

## 8. 증거(이 폴더)

`main-4d7b297.tar`, `tree/`, `tree-a1/`(schema LF b9d92d86…), `tree-a2/`(47ff201f…), `tree-b/`, `u2obs17-nodes.txt`(d356956d…), `probes/`(run_node 65ad4a08…, p2 95dd5df5…, p3 7ef0458e…, p4 ffac1e1e…, p5 e9a48c7d…, p0 373c8cd9…), `runs/`(r01~r22, p2~p5, ruff-a1/a2, collect-schema-catalog).

## 검토 R1 원문

**ACCEPTABLE — TEST-CODEC-ORDER-S3-REVIEW-R1 / OPEN S0 0 · S1 0 · S2 0 · S3 0.** 배정 r27의 다섯 항목을 모두 직접 확인했다.
1. 933행 교체는 의미가 같다.
2. 줄 수와 D18 좌표는 바뀌지 않았다.
3. rebinding은 정확하다.
4. 새 subprocess 무I/O 시험은 PySide6와 합성 hook 양쪽에서 판별력이 있다(변이 6/6 KILLED).
5. 진단의 36 node 순서 재현은 해소됐다(BASE 36 FAIL → 후보 37 PASS).

남은 것은 root의 정확 tree 원격 CI(`d2c4f078`)와 작성자 HEAVY 요청(세 모듈 B 1112, r06형 순서)이다. 이 판정은 자기 최종 승인이 아니다.

- **검토자와 독립성:** 검토자는 rcy-claude-pa(w5:pA, Claude)다. 작성자(rcy-claude-pb)도 진단자(root 하위 에이전트)도 아니고, 같은 pane의 다른 세션이다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다.
- **하위 에이전트:** 쓰지 않았다. Workflow도 쓰지 않았다.
- **대상:** `build/test-codec-order-s3/impl/`. report.md는 `f2e2287d…`로 배정 hash와 같다.
- **기준:** 진단 `../report.md`(`2bb62794…`), 판정 `../decision-r1.json`(`fe456cfb…`, 제품안 a2)
- **tree:**
  - BASE `b1ad8f3`(G1U 공개 후보, main 밖 task 브랜치)
  - 정확 tree `d2c4f078`. `git diff --stat b1ad8f3 d2c4f078`의 결과는 정확히 4파일이다. 4파일의 LF sha256은 `impl/candidate`와 모두 같다(schema `5b3696bd…`, fixture `ea7d7d14…`, catalog `4c108117…`, 신규 시험 `2ca7e0bf…`).
  - 모든 실행은 이 두 commit을 `git -c core.autocrlf=false archive`로 받은 새 사본에서 했다(내 실행기 `tools/run.py`).

## 1. 933행 교체의 의미 동치

- **문맥(BASE `schema.py:904-907`, `922-936`).** `_mb_name`의 첫 줄은 `value = _mb_text(value)`이다. `_mb_text`는 `type(value) is str`이 아니거나 U+D800~U+DFFF 문자가 하나라도 있으면 `_mb_bad()`로 거부한다. 따라서 933행에 오는 값은 정확히 str이고 surrogate가 없다. 이 경우 `encode("utf-16-le")`는 예외 없이 `2 × (코드 포인트 수 + U+FFFF 초과 수)` 바이트를 낸다.
- **바꾼 것.** `or` 사슬의 마지막 항 하나다. 앞 항들과 short-circuit 순서는 같다.
- **독립 확인**(`tools/equivalence.py`, 제품 import 없음, `equivalence.json` `ff09241c…`):
  - surrogate가 아닌 scalar 1,112,064개 단문자: 불일치 0
  - BMP·한글·보조평면 혼합 무작위 40,000개: 불일치 0, 510 수락·거부 뒤바뀜 0
  - 보조평면 0~128 × BMP 0~255 가운데 510±4 근처 639쌍: 불일치 0
- **surrogate 행.** CODEC-L-07(`"a\ud800b"`)이 "길이 전에 거부"를 고정한다. 변이 MV1·MV3에서도 L-07만 실패하지 않았다. 계수가 0이었다는 것은 933행 전에 거부된다는 뜻이다.
- **남은 codec 사용.** 정확 tree `src/`의 `utf-16` 계열은 0건이다(`git grep`). schema.py의 나머지 codec 호출은 `utf-8`/`utf8`(C fast path)뿐이다.

## 2. 줄 수와 D18 좌표

- BASE와 후보 schema.py는 모두 3988줄이고, `diff`는 `933c933` 한 줄뿐이다.
- native-memory fixture의 좌표는 rebinding coordinates의 정수(3270, 3295, 3296, 3305)와 `locations_for_future_rebinding_only`(3110~3390)다. 모두 933행 뒤에 있고, 줄 수가 보존되어 값과 해당 줄 내용이 그대로다.
- D18(native 메모리 collector) 시험 4 node가 후보에서 PASS했다(`runs/native-cand-lf` 4/4).

## 3. native-memory rebinding(prior = G1U)

독립 대조 결과다(BASE blob은 `git show b1ad8f3:`).

| 값 | 후보 fixture | 독립 계산 |
|---|---|---|
| prior_fixture_sha256 | `0d16599b…` | BASE fixture 183259 B의 sha와 같음 |
| prior_source_sha256 | `da01c7a7…` | BASE schema.py LF와 같음(G1U 최종) |
| current_source_sha256, source_binding | `5b3696bd…` | 후보 schema.py LF와 같음 |

- **차이 범위.** BASE fixture와 후보 fixture의 JSON 차이는 정확히 4개 경로다(rebinding 3, source_binding 1). 이 4값을 BASE 값으로 되돌려 `json.dumps(ensure_ascii=False, indent=2) + "\n"`로 쓰면 BASE fixture와 **바이트가 같다**.
- **catalog 시험의 G1U 복원 고리.** 같은 성질을 단언한다(길이 183259, `0d16599b…`).
  - 기존 d27 사슬은 여전히 `data`에서 출발한다. G1U 고리가 사슬에 끼어든 것이 아니라 병렬로 하나 더 붙은 형태다.
  - d27 고리가 rebinding·source_binding을 덮어쓰므로 결과는 같고, native 4 node PASS가 이를 확인한다.

## 4. 새 subprocess 무I/O 시험의 판별력

**구조 검토.**
- 자식(`-I -B`)은 측정 전에 다음을 기록하고, 부모가 단언한다. 그래서 환경이 빠지면 공허하게 통과하지 않는다.
  - product 출처
  - cold의 codec 미적재
  - shiboken의 `__import__` 교체
  - 합성 hook 도달
- 계수 wrapper는 환경 hook 위 맨 바깥에 측정 동안만 설치된다.
- 계수는 네 가지다. search(setprofile), imports, audit(`import`·`open`), guard(`_management_no_io` 목록 복제)다.
- 기대는 fixture 손 필드와 손 길이 표에서 가져온다(제품 기대 계산 0).

**변이(검토자 정의 `tools/make_mutants.py`, 정확 tree `d2c4f078` 사본, 새 모듈 18 node, LF).** 계수 순서는 search, imports, audit, guard다.

| 변이 | 내용 | 결과 | 환경별 근거 |
|---|---|---|---|
| MV1(=작성자 MX-1) | 933행 codec 호출 복귀 | KILLED, 12 FAIL: N 6(3환경 × cold·module), L-01~06 | shiboken-cold [1,3,2,1], shiboken-module [1,1,0,1], synthetic-cold·module [1,1,0,1]. guard 1이 hook의 `os.stat` 시도다. none-cold [1,3,2,0]. warm 3 node는 codec cache로 PASS(설계대로) |
| MV2(=MX-2) | 보조평면 항 제거 | KILLED, L-04·L-05 | 작성자 정정(L-03은 510이라 비검출)과 같다 |
| MV3 | `_mb_name`에 미적재 모듈 lazy import | KILLED, 16 FAIL(N 9 전부, L 7) | shiboken [0,2,2,1], synthetic [0,1,0,1], none [0,5,2,0] |
| MV4 | 이미 적재된 모듈의 import 문(hook 없으면 I/O 0) | KILLED, 16 FAIL | **none은 imports 계수만**([0,4,0,0]), shiboken·synthetic은 hook I/O로 guard 1([0,1,0,1]). 이번 결함과 같은 부류다. 세 환경이 모두 잡지만 근거가 다르다 |
| MV5 | guard 대상 `sqlite3.connect` 호출 | KILLED, 16 FAIL | 모든 행 guard 1 |
| MV7 | 한도 510 → 512 | KILLED, L-02·04·05 | 손 길이 표 |

판단: PySide6(shiboken) 행과 합성 hook 행이 모두 판별력이 있다. 각 행이 hook 경로의 실제 I/O를 계수로 잡고, 공허한 통과 방지 전제도 단언된다.

## 5. 진단 36 node 순서 재현의 해소

| 실행(GS11-X-UI-initial → `u2obs17-nodes.txt` `d356956d…` 36 node, `-p no:randomly`) | 결과 |
|---|---|
| `runs/order-base-lf`(BASE b1ad8f3) | **36 failed / 1 passed**. 실패 집합 = u2obs17 36 node 정확히 같음. 원인 `MANAGEMENT_IO_ATTEMPT:os.stat`, `test_schema_catalog.py:520` |
| `runs/order-cand-lf` / `order-cand-crlf`(d2c4f078) | **37 passed** / **37 passed** |

진단의 r06형(U2 5 module 뒤, 710 node)은 HEAVY라 돌리지 않았다(작성자 HEAVY 요청 3).

## 6. 그 밖의 실행

| 실행 | 결과 |
|---|---|
| `runs/new-cand-lf` / `new-cand-crlf` | 18/18 / 18/18 |
| `runs/native-cand-lf` | 4/4 |
| ruff check, format --check(후보 3 .py) | PASS |

모든 실행에서 시험 중 감시 파일 hash가 그대로였고, 사본과 TEMP(`rcy-pa-codec`)는 삭제했다.

## 7. 관찰(OPEN 아님)

- **O-1 `can+` 14행.** `positive_raw`는 시험에서 쓰인 적 없는 fixture 필드라 결과 기대가 "SchemaWireError 밖 예외 0"뿐이다. 계수 0은 단언된다. 작성자 문서(§3.1)와 같다.
- **O-2 guard 목록 복제.** 새 시험은 `_management_no_io` 목록을 복제했다. 저장소 관례(`test_schema_catalog.py:286`)를 따른 것이지만, 원본 목록이 바뀔 때 함께 바꿔야 한다.
- **O-3 자식의 `sys.path` 상속.** `-I` 자식에 부모 `sys.path`를 넘겨 PySide6를 찾게 한다(작성자 r1 무효 기록의 수정). 이 때문에 격리가 일부 약해진다. product 출처 단언이 저장소 src 혼입을 막는다.
- **O-4 시험 범위.** 무I/O를 고정하는 범위는 관리 codec 경로의 `_mb_name`·decode·encode다. 앱 전체의 첫 호출 I/O나 `idna`는 범위 밖이다(진단 §3과 같음).

## 8. 미실행·한계

- 정확 tree `d2c4f078`의 원격 CI 결과는 root가 알려 준다. 아직 받지 않았다.
- 세 모듈 B 1112 LF·CRLF, r06형 순서, 변이 묶음 전체 선택은 HEAVY라 실행하지 않았다(지금은 p9 슬롯 사용 중).
- Python 3.11, 원격 CI 3.13.17, frozen 앱, 다른 `__import__` 대체 라이브러리는 실측하지 않았다(합성 hook이 대리).

## 9. 산출과 운영

- **산출 폴더:** `build/test-codec-order-s3/review-pa-r1/`
  - 도구: `tools/run.py` `46780ac3…`, `make_mutants.py` `d22311a3…`, `equivalence.py` `9d4a56b2…`, `summarize.py` `353b9f4d…`
  - 변이 정의: `mutants/MV*.json`
  - node 목록: `nodes/*.txt`
  - 실행 기록: `runs/*`(summary, pytest.log, junit)
  - 집계: `summary.json` `ca3cbd21…`, `equivalence.json`
- **실행 운영:** 시험 프로세스는 한 번에 1개였다. 실행 전 메모리는 최저 RAM 11.3 GB, 커밋 여유 6.1 GB였다.
- **쓰기 범위:** 지정 산출 폴더와 C: TEMP뿐이다. Git, 공유 src/tests/docs, 배정표, 작성자·진단 산출, 자동 메모리에는 쓰지 않았다. `git status`는 미추적 보류 4건 그대로다.
