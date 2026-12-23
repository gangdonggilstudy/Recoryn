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
