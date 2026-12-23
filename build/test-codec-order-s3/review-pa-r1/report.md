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
