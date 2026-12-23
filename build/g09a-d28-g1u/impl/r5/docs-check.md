DOCS MATCH 34 / MISMATCH 2 / UNDETERMINED 1

# G1U r5 문서 사실 대조(작성자 측, 비작성자 검토 아님)

- 수행: rcy-claude-pb(G1U 구현 작성자) 세션의 하위 에이전트. 작성자 측 사실 대조이며 승인이 아니다. 최종 판단은 비작성자 재확인과 root가 한다.
- 쓰기: 이 파일 하나. Git 쓰기 0, pytest·ruff·mypy·제품 import 0. 표준 라이브러리(`python -I -B`, `ast.literal_eval`, `tarfile`, `xml.etree`, 읽기 전용 `sqlite3` URI)와 `diff`·`grep`·`sha256sum`만 썼다.
- 대상 hash(sha256)
  - r5 cases `439ddd60…`, r5 v1-gap-plan `dfa8436f…`, r5 test `d2604d08…`
  - r4 cases `b75efcb9…`, r4 v1-gap-plan `77811b38…`, r4 test `18068429…`. 이 셋은 p9 보고 §0 "대상"의 hash와 같다.
  - schema `da01c7a7…`, fixture `0d16599b…`, property `2697734f…`는 r4와 r5가 같다.
  - 지적 원문 `review-p9-r1/report.md` `4f3ae914b5766a5d…`(요청 hash와 같음)
- 행 번호 표기: `cases` = `impl/r5/candidate/docs/testing/g09-migration-backup-cases.md`, `gap` = `impl/r5/candidate/docs/implementation/v1-gap-plan.md`, `test` = `impl/r5/candidate/tests/unit/test_schema_catalog.py`, `prep` = `impl/prepare-hand.py`, `p9` = `review-p9-r1/report.md`.

## MISMATCH 목록(둘 다 경미, 과소·범위 서술)

1. **2-8:** `cases:2438`의 "query 수는 QUOTA 4행에서만 단언한다". 실제로 `test:57001-57004`가 24행 모두에서 네 단계 SQL 목록을 손 prefix와 list 동등으로 비교한다. 그래서 단계별 query 수(예: GU001 shape 21개, MATCH 행 shape 0개)는 24행 모두에서 고정된다. QUOTA에만 있는 것은 usage 기록 읽기 수를 손 64와 비교하는 `len(shape_reads) == q["queries"]`(`test:57097`)뿐이다.
   - 수정 예: "query별 usage 값(행·header·cell), 누적 usage, usage 기준 shape 읽기 수(64)는 QUOTA 4행에서만 단언한다. 단계별 query 수는 위 SQL 정확 일치로 24행 모두에서 고정된다."
2. **5-9:** `cases:2525`의 "감사 단언 하나(P9G-04)와 이 절·v1 gap plan 절의 문장(P9G-01~03)만 바뀌었다". r4→r5 문서 diff에는 P9G-01~03이 아닌 r5 결과·남은 gate 갱신도 있다.
   - cases: 2501~2506, 2519, 2525 자신, 2538
   - gap: 383, 394의 앞 두 문장
   - 수정 예: "…문장(P9G-01~03과 그에 따른 결과·남은 gate 갱신)만 바뀌었다."

## 1. r4 → r5 diff 범위

판정 근거: `diff impl/candidate/docs/… impl/r5/candidate/docs/…`(GNU diff, byte 비교).

| # | 문서 위치(r4 → r5) | 근거 | 판정 | 설명 |
| --- | --- | --- | --- | --- |
| 1-1 | cases 7 hunk: 2404c2404, 2419c2419, 2430c2430-2438, 2493-2498c2501-2506, 2510a2519, 2515a2525, 2523-2524c2533-2538 | `p9:129-131`(P9G-01 2404·2523, P9G-02 2430, P9G-03 2419) | MATCH | 2404·2533-2538의 앞부분은 P9G-01, 2430→2430-2438은 P9G-02, 2419는 P9G-03이다. 2501-2506·2519·2525·2538은 결과 절의 r5 갱신이다. 그 밖의 hunk는 없다. 줄 수는 −11/+25이고 r5 `checkpoint.md`의 "+25/−11"과 같다. 2533-2537의 R1 요약(CHANGES_REQUESTED S3 4, 제품 코드·oracle 수용, KILLED 8·동치 2(M6·M8))은 새 사실 서술이다. `p9:1`, `p9:90-123`과 대조했고 맞다(5-10). |
| 1-2 | gap 3 hunk: 381c381, 383c383, 394c394 | `p9:129` | MATCH | 381은 P9G-01, 383은 결과 r5 갱신이다. 394는 P9G-01(R1(p9))과 결과·gate 갱신(r4 B1112 결과, "r5 재확인" gate)이다. 그 밖의 hunk는 없다. P9G-02·03 대상 문장은 gap에 원래 없다(`재현`·`비교 항목`·`D26 26행` 검색 0). |
| 1-3 | 두 문서 전체 | `diff` 결과, byte 검사 | MATCH | cases의 첫 변경은 2404행이다. 그래서 BASE 접두(≤2337)와 D28-AM0 봉인 영역(2343~2396)은 r4와 byte가 같다. 두 r5 문서 모두 CR 0, BOM 없음, 끝 LF 1개다. r5 시험 파일의 r4 대비 변경은 `test:57265-57275`의 11줄 추가 하나뿐이다(주석 2, 대입 1, assert 2). |

## 2. P9G-02: `cases:2430-2438`과 `test_private_legacy_g1u` 판정부

`test:56830-57264`는 r4와 r5가 같다. 그래서 p9가 인용한 r4 행 번호(57076~57081, 57085~57099)가 그대로 맞는다. 행 기대는 `_D28_HAND["rows24"]`(`test:52773~`의 literal)를 `ast.literal_eval`로 읽어 확인했다. expected `NONE`은 정확히 MATCH 7행(GU014~020)이고, first `LIMIT`은 정확히 GU022·GU024다.

| # | 문서 위치 | 근거 | 판정 | 설명 |
| --- | --- | --- | --- | --- |
| 2-1 | cases:2431 "네 단계의 SQL 정확 일치" | test:57001-57004; `_D23Cursor.execute` test:23118-23120 | MATCH | 단계마다 `state["executed"]`의 SQL 목록을 `_D28_HAND["prefix24"][id][phase]`와 list 동등으로 비교한다. d22 단계에는 첫 inventory 읽기도 들어 있다. |
| 2-2 | cases:2432 "MATCH는 None, 그 밖은 kind·reason, KNOWN_LEGACY는 전체 DTO, 나머지는 빈 DTO" | test:57007-57039; rows24 | MATCH | NONE이면 `result is error is None`(57008)이다. 그 밖은 kind(57013)와 reason 표(57015-57023)를 본다. KNOWN_LEGACY는 `asdict(result)`를 `dto24` 손 DTO와 비교한다(57026-57029). 나머지는 physical·profile·pointer None과 components `()`(57036-57039)를 본다. |
| 2-3 | cases:2433 "두 번째 inventory의 투영 여부와 logical 집합" | test:57046-57053; `_d28_prepare` test:56813-56816 | MATCH | 실제로는 두 inventory(d22 안의 첫 inventory와 두 번째) 모두에 같은 단언을 한다. 문서가 과소 서술한 것이고 과장은 아니다. 비교 기준 `log["preparation"]["logical"]`은 56816에서 손 `configs24[id]["logical"]`과 같음이 단언된 값이다. 그래서 손 기대 비교가 맞다. profile_candidate None(57047)은 목록에 없다. |
| 2-4 | cases:2434 "legacy shape를 읽은 component 순서와 FP가 어긋난 component" | test:57054-57070 | MATCH | 순서는 `profiles4[profile][1]`을 불일치 component까지 자른 것과 비교한다(57065-57067). MATCH 행은 shape 읽기 0이다(57063). FP는 읽은 component마다 `(FP != 손 FP) == (component == 손 shape_change[3])`로 본다(57057-57061). |
| 2-5 | cases:2435 "usage 객체의 단계별 분리: inventory마다 새 usage, shape 단계는 component 사이에서 공유" | test:57071-57084 | MATCH | 첫 inventory와 두 번째 inventory의 schema_version 읽기가 서로 다른 usage 객체다(57076). shape 읽기는 모두 첫 shape 읽기의 usage 객체를 공유한다(57079). 그 객체는 shape가 아닌 읽기와 공유되지 않는다(57080-57084). MATCH 행은 shape 읽기가 없어 shape 항목이 공허하게 참이다. |
| 2-6 | cases:2436 "cursor 1회 close, I/O·쓰기 0, caller 트랜잭션 유지" | test:57100-57107 | MATCH | io_events·writes 0, total_changes 불변, `in_transaction`(57100-57105), cursor마다 close_attempt 1·closed(57107)를 본다. row/text factory 유지(57106)는 목록에 없다. |
| 2-7 | cases:2438 "query별·누적 usage 값 … QUOTA 4행에서만" | test:57085-57096 | MATCH | `family == "QUOTA"` 블록에만 있다. query마다 SQL과 rows·header·cell(57086-57093)을, 누적은 마지막 shape 읽기 뒤 usage(57094-57096)를 본다. 다른 행에는 usage 값 단언이 없다. |
| 2-8 | cases:2438 "(…)과 query 수는 QUOTA 4행에서만" | test:57097 vs test:57001-57004 | **MISMATCH(경미)** | MISMATCH 목록 1 참조. 단계별 query 수는 2-1의 SQL list 동등으로 24행 모두 고정된다. |
| 2-9 | cases:2438 "첫 실패 예외(`LIMIT`)는 그중 1부족 2행에서만" | test:57043-57045; rows24 | MATCH | `first == "LIMIT"`인 행은 GU022·GU024뿐이다. 이 두 행에서 마지막으로 기록된 예외가 `_InventoryCollectionError("LIMIT")`임을 본다. SHAPE 행의 first `FP_MISMATCH`는 예외로 단언하지 않는다. 문서도 그렇게 주장하지 않는다. |

**정보(집계 제외): 목록에 없는 판정부 단언.** 목록은 전수라고 주장하지 않으므로 MISMATCH로 세지 않았다.
- d22 1회·None(57005), budget 객체 동일성(57006)
- KNOWN_LEGACY의 타입(57030-57034), slots·frozen(57040-57042)
- QUOTA −1 행의 마지막 shape FP 부재(57068-57070), `quota-T-1` fetchmany 0(57098-57099)
- factory 유지(57106), native close 뒤 ProgrammingError(57132-57133)

## 3. P9G-03: `cases:2419` 대조 범위와 `prepare-hand.py:216-235`

행 수는 prepare-hand.py와 같은 방식으로 셌다. `impl/base-fb6c500-blobs.tar`(470 파일)의 `tests/unit/test_schema_catalog.py`에서 `_D26_HAND`·`_D27_HAND`를 `ast.literal_eval`로 읽었다. 제품은 import하지 않았다. 두 literal의 sha256(정렬 JSON)은 `3f08ee49…`·`4d945efc…`로 prep:50-51의 assert와 같다. r5 후보의 같은 literal도 BASE와 같다.

| # | 문서 위치 | 근거 | 판정 | 설명 |
| --- | --- | --- | --- | --- |
| 3-1 | cases:2419 "security 3 component(`security.consent`·`security.cost`·`security.cost.legacy`)의 shape SQL 프로그램" | prep:217-218 | MATCH | 세 이름에 대해서만 `shape_program(name) == D26["shape"][name]`이다. `D26["shape"]`에 있는 `g09.management`는 대조하지 않는다. 문서도 3개만 적는다. |
| 3-2 | cases:2419 "D26 26행 가운데 24행(LS021·LS022 제외)의 두 번째 inventory와 d22 읽기" | prep:221-231; D26 literal 계산 | MATCH | configs26·prefix26은 각 26행이다. prep:224는 `ident in ("PRIVATE-LS022",) or not p["inventory2"]`이면 건너뛴다. inventory2가 빈 행은 LS021 하나뿐이다(d22 115·inventory2 0·shape 0·version 0). 그래서 LS021·LS022가 빠지고 24행이 남는다. 이 24행 모두에서 inventory2(prep:228)와 d22 전체(prep:231)를 비교한다. prep:230의 `ident != "PRIVATE-LS021"` 조건은 LS021이 224에서 이미 빠지므로 도달하지 않는 보호문이다. |
| 3-3 | cases:2419 "D27 17행 전부의 두 번째 inventory 읽기" | prep:232-235; D27 literal 계산 | MATCH | configs17·prefix17은 각 17행이고 inventory2가 빈 행은 0이다. 그래서 `if p["inventory2"]` 조건으로 빠지는 행이 없고 17행 모두 비교된다. D27의 d22는 대조하지 않는다. 문서도 D27에는 두 번째 inventory만 적는다. |
| 3-4 | cases:2419 "D26·D27의 행별 shape·version 읽기 prefix는 대조하지 않았다" | prep:216-235 | MATCH | 루프는 `p["shape"]`·`p["version"]`을 읽지 않는다. shape는 3-1의 component별 프로그램만 비교한다. |
| 3-5 | cases:2419 "이 대조는 생성 규칙의 확인이며, D28 기대값의 출처가 아니다" | p9:131 "기대값 독립성에는 영향이 없다" | MATCH | 검토자 판단과 같은 서술이다. |

**LS021이 빠지는 이유(코드 조건).** D26 rows26의 LS021은 `['PRIVATE-LS021','MATCH','N',2,'full-G',2,'INVALID','REGISTRY_EMPTY']`다.
- D22 `_inspect_schema_facts`가 current 경로로 결과(INVALID/REGISTRY_EMPTY)를 내므로 legacy 경로의 두 번째 inventory가 실행되지 않는다.
- 그래서 손 prefix26의 inventory2가 빈 목록이다.
- prep:224의 `not p["inventory2"]` 조건으로 제외된다.
- cases:2470 "EMPTY/current 위임: …, LS020/021"과도 맞다.

LS022(`READ`/`P`/`read-s1`/`RAISE`/`S1_VALUE_ERROR`)는 inventory2가 40개로 비어 있지 않다. prep:224의 명시 ID로 제외되며, 코드에 이유 주석은 없다.

**정보(집계 제외)**
- D26 LS017의 inventory 대조는 손 index override(`LS017_OVERRIDE`, prep:219·227)로 통과했다. 문서는 이 예외를 적지 않는다. 과장은 아니다. LS017 준비가 UNIQUE를 뺀 형태라는 사실은 cases:2487에 있다.
- prepare-hand.py docstring(prep:5)은 아직 "reproducing every D26/D27 hand prefix"라고 쓴다. 공개 파일이 아니고 봉인 대상이므로 문서 판정에는 넣지 않았다.

## 4. P9G-01: 담당 표기

| # | 문서 위치 | 근거 | 판정 | 설명 |
| --- | --- | --- | --- | --- |
| 4-1 | cases:2404 | p9:9-10(배정 root r17, 검토자 rcy-claude-p9(w5:p9)); impl/report.md:7(구현 root r8), :9(예정 비작성자 pA) | MATCH | 구현 pB(r8), 비작성자 제품 검토·변이 10은 p9(r17)가 "했다"로 적는다. pA는 "r8 배정은 이 검토를 pA에게 둘 예정이었고"와 범위 §12 인용 "구현 pA, 제품 검토 pB"의 이력 서술 2곳에만 남는다. |
| 4-2 | cases:2533 | p9:1, p9:9-10 | MATCH | "비작성자 제품 검토 R1(rcy-claude-p9, root 배정 r17)" |
| 4-3 | gap:381 | p9:9-10; impl/report.md:7 | MATCH | 구현 pB(r8), 검토·변이 10은 p9(r17)다. gap에는 pA 이력도 없다. |
| 4-4 | gap:394 | p9:1 | MATCH | "비작성자 제품 검토 R1(p9)" |
| 4-5 | 두 문서의 D28 절 전체(cases 2339~2546, gap 371~394)에서 `pA`·`rcy-claude-pa`·`w5:pA` 검색 | 검색 결과; `impl/r5/docs-boundary-check.json` count_pA 2 / 0 | MATCH | cases는 2404행의 이력 2곳뿐이고 gap은 0이다. D28 절 밖의 pA(cases 605·1847 등, gap 270~351)는 다른 단위의 과거 기록이며 이번 diff에서 바뀌지 않았다. |

## 5. 결과 절 수치

| # | 문서 위치 | 근거 | 판정 | 설명 |
| --- | --- | --- | --- | --- |
| 5-1 | cases:2501 (r5 = r4 + 감사 단언, source·fixture·property r4와 bytes 같음, BASE 4d7b297 raw blob 472, 각 1회) | sha256(1-3); `impl/base-4d7b297-blobs.tar` 파일 472; `impl/r5/build_runs_r5.py:20-24,43-58`; runs 디렉터리마다 1개 | MATCH | 주석 두 가지. (a) "감사 단언 하나"는 실제로 assert 문 2개다(`set(sealed_am1) == {"PRIVATE-LS016"}` 보호문과 동등 비교, test:57268-57275). 의미상 결속 단언 1건으로 읽을 수 있다. (b) 실행 기록 경로가 `build/g09a-d28-g1u/impl/runs/*-r4`와 `impl/r5/runs/*-r5`로 기준이 섞여 있다. 둘 다 존재한다. |
| 5-2 | cases:2502 "새 25 node(r5): LF 25/25, CRLF 25/25" | `impl/r5/runs/new25-lf-r5`·`new25-crlf-r5` stdout "25 passed", phases.jsonl 25 node setup·call·teardown 모두 passed, collection-errors `[]` | MATCH | LF spec의 test hash `d2604d08…`는 r5다. CRLF spec의 test `5faa7222…`·schema `231f50d1…`·property `529926ae…`는 r5 파일의 `\n→\r\n` 변환 hash와 같다. CRLF는 `.py`에만 적용됐다(build_runs_r5.py:50). |
| 5-3 | cases:2503 "영향 55 node(r5): LF 55/55" 및 구성 | `impl/r5/runs/impact55-lf-r5` stdout "55 passed", phases 55 passed; spec selection | MATCH | 구성은 LS001~026 26, security 감사 1, LC 1·2·3·4·8~20 17, lcprefix 감사 1, LD017~020·LD030 5, native-memory 4, property `test_management_wire_selected_scope` 1이다. 합 55이고 test hash는 r5다. |
| 5-4 | cases:2504 "감사 4계열 전체 199(r4): LF 199/199 … r5가 바꾼 줄은 이 계열 밖" | `impl/runs/impact2-lf-r4` stdout "199 passed", phases 199 passed, test hash `18068429…`(r4) | MATCH | 구성은 desktop 42+1, library 16+1, jobs 42+1, profile shape 95+1 = 199다. r5 변경(test:57265-57275)은 `test_private_legacy_g1u_literal_audit` 안에 있다. 시험 파일은 자기 bytes를 hash하지 않는다(`__file__` 사용은 fixture 경로뿐). |
| 5-5 | cases:2505 "정적 3종(r5): ruff check, ruff format(239 files), mypy(100 files) PASS" | `impl/r5/static/ruff-check.log` "All checks passed!", `ruff-format.log` "239 files already formatted", `mypy.log` "Success: no issues found in 100 source files" | MATCH | 수치는 맞다. 다만 로그에 대상 tree·명령이 기록돼 있지 않다. r5 귀속은 위치(`r5/static/`)와 시각(09:35:41, r5 test 파일 09:33:22 뒤), mypy 캐시의 `src\recoryn\schema.py` sha1 `a6a24d73…`(후보 schema와 같음, BASE는 `59018d2f…`)로 추정했다. r5에서만 바뀐 시험 파일이 정적 검사 대상이었는지는 로그로 직접 확인하지 못했다. |
| 5-6 | cases:2506 "세 모듈 수집(r4): 1112(신규 25 포함). r5는 node를 더하지 않는다" | `impl/runs/collect-b-r4/collect.log` "1112 tests collected", `nodes-b1112.txt` 1112행 중 `test_private_legacy_g1u` 25; spec test hash `18068429…` | MATCH | r5 diff는 기존 감사 함수 안의 assert 추가뿐이라 node 수가 같다. |
| 5-7 | cases:2513-2518 자기 변이 5(r4 사본) | `impl/runs/M01·M02·M07·M09·M10-new25-r4` phases | MATCH | 변경되지 않은 문장이다. M1은 24 FAIL(GU014를 뺀 23행 + 감사), M2는 GU002 + 감사, M7은 17 FAIL(GU001~013·021~024 = MATCH를 뺀 17), M9는 GU013, M10은 GU020이다. 모두 test hash r4다. |
| 5-8 | cases:2519 "r5 감사 결속 확인(r5 사본): LS016 literal에 키 하나를 더한 시험 변이는 새 결속 단언에서만 실패(감사 1, 나머지 24 PASS)" | build_runs_r5.py:69-81(`"r5_mutant_extra": None` 1줄 삽입); `impl/r5/runs/MP9G04-new25-r5` stdout "1 failed, 24 passed", 실패 `>       assert am1 == {` 와 `test_schema_catalog.py:57270`(삽입 1줄로 원 57269가 밀림), "Left contains 1 more item: {'r5_mutant_extra': None}" | MATCH | 실행 범위는 새 25뿐이다. LS016 literal을 쓰는 다른 시험(D26 영역)은 이 변이 실행에 포함되지 않았다. 문서의 괄호가 범위를 25로 한정하므로 모순은 없다. |
| 5-9 | cases:2525 "감사 단언 하나(P9G-04)와 이 절·v1 gap plan 절의 문장(P9G-01~03)만 바뀌었다" | 1-1·1-2의 diff | **MISMATCH(경미)** | MISMATCH 목록 2 참조. r4 후보가 `impl/candidate/`에 보존됐다는 서술은 맞다(hash가 p9 대상과 같음). |
| 5-10 | cases:2533-2537 R1 요약 | p9:1(판정 줄), p9:90-123(§2 변이 표 107-116·요약 123 "KILLED 8, 동치 2"), p9:125-134(§3) | MATCH | CHANGES_REQUESTED, S3 4, 제품 코드·oracle 수용, 변이 8 KILLED·M6·M8 동치다. S3 4건의 이름은 P9G-01~04와 각각 대응한다. "재확인이 남았다"는 사실 서술이다. |
| 5-11 | cases:2538 "r4 후보는 root가 LF·CRLF 각 1112 PASS(failure·error·skip 0, 신규 25 포함)" | `gate/b1112/junit-lf.xml`(sha256 `d1d35fb5…`)·`junit-crlf.xml`(`93441e91…`) 직접 집계; `summary.json` lf·crlf returncode 0 "1112 passed"; `gate/spec.json` files가 `impl/candidate/…`(r4)를 가리킴; `gate/b1112/tree-lf`의 test `18068429…`·schema `da01c7a7…` | MATCH | 두 junit 모두 tests 1112, failures 0, errors 0, skipped 0, testcase 1112, `test_private_legacy_g1u*` 25다. junit hash 접두는 p9 보고와 같다. |
| 5-12 | cases:2538 "정확 7 tree QA(root HEAVY)도 r5로 **다시** 한다" | `build/g09a-d28-g1u/gate/`에는 B1112와 push 기록(`spec-result.json` PUSHED_VERIFIED `3cea06f…`)만 있다 | UNDETERMINED | r4 후보에서 정확 tree QA가 실행됐다는 기록을 이 단위 디렉터리에서 찾지 못했다. r4 문서는 이를 남은 gate로 적었고, p9는 3cea06f의 원격 CI도 미확인이라고 썼다. r4 QA가 실행되지 않았다면 "다시"는 부정확하다("r5에서 한다"가 맞다). build 전체 검색은 시간 안에 끝나지 않았다. |
| 5-13 | gap:383 "최종 후보 r5(r4에 감사 결속 단언 하나를 더함) … 새 25·영향 55·정적 3종은 r5에서, 감사 4계열 199·세 모듈 수집·자기 변이 5는 r4에서" | 5-2~5-7 | MATCH | 정보: 같은 목록의 native 좌표(gap:389)는 r3에서 대조했다(cases:2512). gap 383의 귀속 문장은 이를 언급하지 않는다. r3·r4·r5의 source·fixture bytes가 같아 사실 오류는 아니다. |
| 5-14 | gap:384-390 수치(25/25·25/25, 55/55, 199/199, 239·100, 1112·신규 25, 자기 변이 5 KILLED) | 5-2~5-7 | MATCH | 줄 자체는 r4와 같고, 383의 r5/r4 귀속과 함께 읽으면 실행 기록과 맞다. |
| 5-15 | gap:394 앞 두 문장과 gate 목록 | p9:1; 5-11 | MATCH | R1(p9) CHANGES_REQUESTED S3 4, 코드·oracle 수용, 8 KILLED·2 동치, r4 B1112 LF·CRLF 각 1112 PASS다. 남은 gate에 "r5 재확인, r5의 B1112·정확7 tree QA"를 적는다. 여기에는 "다시"가 없어 5-12 문제가 없다. |

## 확인하지 못한 것

- **5-12:** r4 후보의 정확 7 tree QA 실행 여부. `build/` 전체 검색이 120초 안에 끝나지 않았고, 이 단위 디렉터리에는 기록이 없다.
- **5-5:** r5 정적 3종의 대상 tree. 로그에 경로·명령 기록이 없다. ruff 캐시는 경로 hash 키라 대조하지 않았다. mypy 캐시로 schema만 후보임을 확인했다(r4와 r5가 같아 둘을 구별하지 못한다).
- 원격 CI(3cea06f, r5 대응 commit) 결과는 근거 범위 밖이다.
- cases 표(2442-2446)의 행별 prefix 수치와 2-1~2-9 밖의 문서 문장은 r4와 같은 줄이라 이번 대조 범위에서 다시 계산하지 않았다.
