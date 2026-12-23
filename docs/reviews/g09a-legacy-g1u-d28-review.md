# G09a-D28 구 consent G1U 투영 확장 검토

규범의 G1U는 무타입 8열(앞 3열 PK) `security_grants`와 execution/sessions/local-endpoints로 이뤄진다. 실제 30703fe 파일 C04(U, user_version 0)·C05(U+V1)는 같은 8열에 type을 붙인 유형 지정 형태다. D16 inventory 투영은 `security_grants`를 등록 식별자로 몰라 이 파일들을 투영 단계에서 None으로 떨어뜨렸다. 이 단위는 유형 지정 형태(변형 key `G1U_TYPED8_FIRST3_PK`)만 KNOWN_LEGACY로 분류하고, 무타입 G1U는 계속 미지원(None)이다(검토 P9GP-01 반영).

이 단위는 private legacy 분류에 다음을 결속한다.
- 규범 개정 AM0: append 전용이다. 오케스트레이터가 봉인했다. `am0.md` 7904 B, raw SHA256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`, 봉인 기록 raw SHA256 `dc052c3052a70b40ddce0a964d18efe37d53923088c2b7ac69c02b97ddf22607`.
- S1 등록 식별자 `security_grants`
- legacy component 2개와 손 FP(690 B, 1047 B)
- profile 4개(physical 0/1)

old grant 승계는 0이다. 이 분류는 schema 사실일 뿐이며, 이행·owner·RolePath 권한을 주지 않는다. D18 native-memory 좌표는 그대로다(3390행 이전에서는 줄 수를 보존했다). 30703fe SQL은 literal로 재생한다. 신규 기능 행 24개와 감사 1개로 25행이고, 세 모듈 B는 1112다. 후속 관측도 하나 있다. 30703fe의 완료된 security 파일 C05는 규범상 계속 미지원(None)이며, 지원하려면 별도 규범 결정이 필요하다.

범위는 rcy-claude-p8이, 구현은 rcy-claude-pb가 썼다. 범위 판정과 AM0 봉인 전 재확인은 오케스트레이터 하위 에이전트가 했다(`build/g09a-d28-g1u/root-eval/`). 아래에는 비작성자 제품 검토 R1·R2(rcy-claude-p9)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 모두 Claude 세션이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g09a-d28-g1u/review-p9-r1/report.md`, raw SHA256 `4f3ae914b5766a5d4fc46ea3b83a120b86dc19a7b16fa4550ade0097dbe26d02`. CHANGES_REQUESTED, S3 4. 제품 코드와 oracle은 수용했다. 변이 10개 중 8개 KILLED, 2개는 동치다.
- R2 원문: 원 파일 `build/g09a-d28-g1u/review-p9-r2/report.md`, raw SHA256 `0292939208daf9c04a57b1ed89006681247a63c3585b7cba19ca25ae39e439ff`. ACCEPTABLE, P9G-01~04는 모두 CLOSED다.
- 작성자 증거: `build/g09a-d28-g1u/impl/r5/report.md`, raw SHA256 `f40ab41eab57ff5a8d3cc6cec02dcf9d4f467df5d9e64c0c54957486eb1760d2`. 오케스트레이터가 r5 후보로 세 모듈 B 1112를 LF·CRLF 각 1112 PASS로 실행했다(`build/g09a-d28-g1u/gate/b1112-r5/`).

## 검토 R1 원문

CHANGES_REQUESTED — G09a-D28-G1U-PRODUCT-REVIEW-R1 / OPEN S0 0 · S1 0 · S2 0 · S3 4. 제품 코드와 시험 oracle은 수용한다. D16 투영 확장, old grant 승계 0, D18 좌표 불변, 30703fe 재생, AM0 붙임 4규칙이 모두 맞다. 변이 10개 중 8개는 의미 있는 기능 노드로 KILLED이고, 2개(M6, M8)는 동작상 동치다. 남은 4건은 공개 문서·시험 결속의 S3다.

# G09a-D28-G1U 비작성자 제품 검토 R1(p9)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root r17 G09a-D28-G1U-PRODUCT-REVIEW-R1. 무거운 실행 1건(변이 10)은 root가 승인했다(B1112 종료 뒤 대기 입력) |
| 검토자 | rcy-claude-p9(w5:p9, Claude). 구현 작성자 rcy-claude-pb와 범위 작성자 rcy-claude-p8이 아니다. 이 단위의 범위·AM0·구현 어디에도 관여하지 않았다 |
| 독립성 한계 | D06 예외다(작성자와 검토자 모두 Claude). 인간 전문가 검토와 Windows 실장비 검증을 대체하지 않는다 |
| 하위 에이전트(D07) | 2개를 병렬로 썼다. (A) 제품 코드·D18 좌표 정적 검토(`work/code-review.md` `16b3c382…`), (B) 시험 oracle·30703fe·문서 정적 검토(`work/test-doc-review.md` `749a9542…`). 둘 다 이 세션의 일부이고, 쓰기 대상이 서로 겹치지 않았다. 판정에는 내가 원문으로 다시 확인한 것만 넣었다. 변이 정의·실행·판정은 내가 직접 했다 |
| 대상 | `build/g09a-d28-g1u/impl/` 작성자 보고 `report.md` raw `16d47cb290dfe09d39fb…`(REVIEW_READY), 후보 6파일. sha256은 `schema.py` `da01c7a7…`, fixture `0d16599b…`, `test_schema_catalog.py` `18068429…`, property `2697734f…`, cases `b75efcb9…`, v1-gap-plan `77811b38…`다 |
| 기준 | 범위 r3 `r3/scope.md` `cf3acdb6…`, AM0 봉인 `am0-seal.json` `dc052c30…`(am0.md 7904 B `571511678825716b…`), 판정 `decisions-r1.json` `84ab7bbf…` |
| BASE | main `4d7b29756915d7a9b3be243be53d34a90f6e2546`. `schema.py` blob은 cf1e561·fb6c500·4d7b297에서 같다(sha256 `ceaab4a3…`) |
| 쓰기 범위 | `build/g09a-d28-g1u/review-p9-r1/`와 C: TEMP(실행 뒤 삭제)뿐이다. 저장소 src/tests/docs, 배정표, Git 쓰기, 자동 메모리는 0이다 |

## 1. 배정 항목별 확인

### (1) D16 투영 확장, old grant 승계 0, 물리 0/1, 비권위

| 확인 | 결과와 근거 |
| --- | --- |
| S1 | `_IDENTIFIERS` 닫는 줄(90행)만 `) \| {"security_grants"}`로 바뀌었다. 줄 수는 그대로다(diff hunk `-87,7 +87,7`) |
| S2·S3·S4 | `_CATALOG`·`_CP_COMPONENTS`·`_CP_PROFILES`는 AST가 BASE와 같다. `_expected`(lru_cache 12)·`_table`·`_inv_parse_table`·`known`·`_project_supplied_inventory`는 byte가 BASE와 같다(하위 A). 새 정의 `_LEGACY_COMPONENTS`·`_LEGACY_COMPONENT_DDL`·`_legacy_expected`는 파일 끝 3951~3988행에 있어 3390행 뒤다 |
| S5 | legacy 루프가 `_CP_COMPONENTS + _LEGACY_COMPONENTS`에서 component를 찾는다. legacy 이름은 `_legacy_expected`로 shape를 읽는다(후보 3747~3751, 3768~3769) |
| S6 | `_LEGACY_INSPECTION_PROFILES`가 22행에서 26행으로 늘었고, 앞 22행은 BASE와 같다. 새 4행의 id·component·`(0, 1)`이 AM0 4항과 같다. 26행의 객체 집합은 서로 다르다. C05형(trio+GR+V1), GU016형, GU018형 집합은 어디에도 없다(하위 A) |
| S7 | version 판정 블록 BASE 3771~3787과 후보 3776~3792가 byte 동일하다. 함수 안 변경은 component 조회와 expected 선택 2곳뿐이다 |
| 손 wire | GR 690 B `33ae4fbb…`와 trio 1047 B `3510b4e7…`가 후보 FP literal·객체 목록과 맞는다. 하위 A는 제품 parser 없이 쓴 축소 변환기로, 하위 B는 golden wire에서 시작하는 다른 경로로 각각 다시 만들었고 둘 다 byte 동일했다 |
| 공개 S1 거부 | `expected_shape_wire`·`component_shape_wire`는 `_expected`가 `_CATALOG` 밖 이름에 `_invalid()`를 내므로(후보 475~478) DB를 읽기 전에 두 legacy 이름을 거부한다. 직접 확인했다 |
| 비권위·old grant 0 | 추가된 70줄에 이행·owner·ACK·RolePath·쓰기 코드가 없다. KNOWN_LEGACY는 private DTO이고 src 안에 소비처가 없다(하위 A) |
| 물리 0/1 | 새 tuple은 모두 `(0, 1)`이다. GU002·GU004·GU006·GU008(physical 1)과 GU009·GU010(2·3 거부)이 동적으로 고정한다. 변이 M2가 GU007·GU021·GU023에서 검출됐다(§2) |

### (2) D18 native-memory 좌표와 fixture 재결속

- 3390행 이전의 차이는 90행 1줄뿐이다. project 3110~3223, read_rows 3261~3309, stamp 3312~3316, collector 3319~3390 구간과 fixture가 참조하는 행 15개가 byte 동일하다(하위 A). diff hunk로 직접 다시 확인했다(`-87,7`, `-3744,7`, `-3761,7`, `-3918,4`).
- fixture 변경은 잎 4개다(`diffs-r4/…json.diff` 직접 확인).
  - `source_binding.current_source_SHA256`: `ceaab4a3…` → `da01c7a7…`(후보 schema)
  - `rebinding.prior_fixture_sha256`: `de7490be…`(BASE fixture)
  - `rebinding.prior_source_sha256`: `ceaab4a3…`(BASE schema)
  - `rebinding.current_source_sha256`: `da01c7a7…`(후보 schema)
- S4 `known` 불변, S7 byte 동일이 지켜져 범위 §6의 조건을 만족한다.

### (3) 신규 25행·감사의 독립 손 oracle, AM0 붙임 4규칙

- **oracle 독립성**(하위 B, 표본 직접 확인)
  - DTO·SQL·shape FP·QUOTA·LS016 기대는 모두 손 literal이다. 제품 함수나 상수로 기대값을 계산하는 경로는 0이다.
  - `_D28_HAND`는 `hand-oracle.json["hand"]`의 25개 key와 같다(canonical sha `51ec8942`). 코드 전 봉인 `precode-seal.json` 5항목도 일치한다.
- **분할:** 24행과 감사 1행이 범위 §8과 1:1이다(PASS 8 / VERSION 2 / SHAPE 3 / MATCH 7 / QUOTA 4).
- **감사:** 다음을 모두 단언한다.
  - 26행 손 literal
  - 객체 집합 고유성
  - legacy 손 wire·FP
  - `_IDENTIFIERS − words(_CATALOG DDL) == {"security_grants"}`
  - AM1·AM2 보존
  - 공개 S1 거부
- **기존 행 −11줄:** loader pin 재결속 4건, AM1 적응 3건, AM2 1건이고 모두 범위 §11 안이다.
- **AM0 붙임 4규칙**(하위 B, 범위 §4·봉인 placement): 후보 cases(LF)에서 다음을 확인했다.
  - am0.md bytes가 정확히 1회
  - 앞 2 bytes `\n\n`, 뒤 `\n###`
  - D28 절의 첫 하위 절
  - CR·BOM 0, 끝 LF 1개
  - BASE blob이 byte 접두(append only)
- **gate commit 대조:** 후보 6파일은 gate commit `3cea06f`의 blob과 6/6 같다.

### (4) 30703fe SQL literal 재생

- consent blob `be085f2c`(65~77행 executescript, 78~85행 열 탐지·조건부 ALTER)와 ledger blob `5eb103cf`(38~47행)를 시험 literal `C04_SCRIPT` 811 B와 `C05_LEDGER_SCRIPT` 593 B로 동결했다. byte가 같다(하위 B).
- INSERT(86~89행) 생략 사실은 literal 옆 주석에 적혀 있다.
- 두 blob은 9d46b4a에서도 같다.
- 하위 A도 consent 65~77행 DDL과 78~85행 ALTER가 후보 legacy DDL과 같음을 독립적으로 확인했다.

### (5) 문서 2개

- 정확한 것(하위 B, 수치 일부 직접 확인)
  - 인용 hash 13개, 25 = 24 + 1, B 1112 = 1087 + 25
  - QUOTA 64 query·R 261·text 30567 B, component별 값, AM1 16/15/0/0 → 16/15/21/1
  - X-G1U 대응, 후속 관측(a)(b)(c)
- 고칠 것: §3의 P9G-01·P9G-02·P9G-03.

### (6) 변이 10개

§2에 있다.

### root의 HEAVY 결과(인용과 직접 집계)

- 세 모듈 B1112는 LF 1112 PASS / CRLF 1112 PASS다. failure·error·skip은 0이고, 신규 G1U 25노드가 포함돼 있다. `gate/b1112/junit-lf.xml`(`d1d35fb5…`)·`junit-crlf.xml`(`93441e91…`)을 내가 직접 집계했다.
- 정확 tree commit `3cea06fd70654c09914dd778fe9bef64a03fd1d3`의 원격 CI 결과는 이 보고 시점에 root에게서 받지 못했다(미확인).

## 2. 변이 10개(비작성자, root 승인 HEAVY 1건)

- **실행 시간:** 시작 2026-12-23T09:17:54+09:00, 종료 2026-12-23T09:22:32+09:00(UTC 00:17:54~00:22:32)
- **메모리(L34):** 시작 RAM 16.2 GB·커밋 여유 4.8 GB, 종료 14.7 GB·4.1 GB. 실행 중 최저는 커밋 여유 3.9 GB(M9)였다. 실행 중 다른 시험 프로세스는 0이었다(하위 에이전트 2개는 정적 대조만 함).
- **사본**
  - `git -c core.autocrlf=false archive 4d7b297`의 472파일을 모두 git blob id로 대조한 뒤, 후보 6파일(sha256 고정)을 덮었다. LF 한 벌이다.
  - import 출처는 사본 `src/recoryn/__init__.py`였다.
  - 작성자의 tar·실행기·변이 정의는 쓰지 않았다.
- **실행 방식**
  - 대조(무변이) 1회와 변이 10회를 순차로 돌렸다. 매번 세 모듈 1112노드 전체를 돌렸다.
  - 각 변이는 `schema.py`의 단일 연속 span 1곳이고, 원문이 정확히 1회 나타나는지 assert로 확인했다.
  - 매 변이 뒤 원본으로 복원하고 hash를 확인했다.
  - 대조는 1112 PASS였다.
- **판정 기준:** 시험 5개(`test_private_inventory_native_empty_parity`·`…_empty_row_limit`·`…_r08_projection`·`…_r08_text_limit`, `test_private_profile_shape_literal_audit`)는 `schema.py` 파일 hash를 고정한다. 그래서 어떤 편집에도 실패하며 의미가 없다. 판정은 이 5개를 뺀 기능 노드로 했다.

| 변이 | 단일 span | 기능 노드 실패 | 판정 |
| --- | --- | --- | --- |
| M1 | 90행 `\| {"security_grants"}` 제거 | 25: LS016, GU001~013·015~024, 감사 | KILLED |
| M2 | COST2_META9 tuple physical `(0, 1)` → `(1,)` | 4: GU007·GU021·GU023, 감사 | KILLED |
| M3 | G1U_TYPED_ONLY tuple 삭제 | 8: LS016, GU001·002·009~012, 감사 | KILLED |
| M4 | CONS2 없는 G1U+V1(C05) tuple 추가 | 3: LS017, GU015, 감사 | KILLED |
| M5 | `_IDENTIFIERS`에 H05~H07 표 이름 5개 추가(일반 확장) | 1: 감사 | KILLED(감사 단독. H05~H07은 다른 미지원 어휘로 계속 None) |
| M6 | `_table`이 무타입 열을 BLOB으로 허용 | 0 | **동치(SURVIVED)** |
| M7 | legacy 루프가 `_LEGACY_COMPONENTS`를 찾지 않음 | 18: LS016, GU001~013·021~024 | KILLED |
| M8 | legacy trio DDL에서 `model_digest` 열 삭제 | 0 | **동치(SURVIVED)** |
| M9 | 혼합 profile에서 legacy FP 비교 생략 | 1: GU013 | KILLED |
| M10 | current 후보 판정이 `security_grants`를 무시 | 1: GU020 | KILLED |

**M6과 M8은 동작상 동치다(원문으로 확인).**
- **M6:** 무타입 열을 BLOB으로 받아도 투영의 `_inv_columns_match`가 PRAGMA 실제 타입 `''`와 `BLOB`을 비교해 거부한다(후보 `_inv_columns_match` 3022~3040). 그래서 GU014의 결과(None)가 그대로다. 무타입 거부가 parser(`_table`)와 PRAGMA 대조 두 겹이고, 시험은 결과만 고정한다.
- **M8:** `_component_shape_wire_read`는 `expected`에서 객체 이름·종류와 wire 머리(component·version)만 쓴다. 실제 shape는 DB의 `sqlite_schema`·PRAGMA에서 읽는다(후보 597~660). 그래서 legacy DDL의 열 내용은 결과에 영향이 없다. catalog `_expected`도 같은 구조다.
- 범위 r3 §12가 예상한 검출 행(M6 → GU014, M8 → GU001)은 맞지 않는다. 이것은 시험 공백이 아니라 동치 변이다. 관찰 O-3에 권고를 적었다.

요약하면 KILLED 8, 동치 2, INVALID 0, 대조 실패 0이다. 결과는 `run/summary.json`(`a7863a8a…`), 표는 `work/mutation-table.md`(`ea98b7cf…`), 변이 정의·실행기는 `work/run_mutants.py`(`5efbec65…`), 노드별 junit·로그는 `run/`에 있다. 사본 tree와 TEMP는 지웠다.

## 3. 발견(OPEN)

| ID | 심각도 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- |
| P9G-01 | S3 | cases D28 절 2404행·2523행, v1-gap-plan 381행·394행 | 비작성자 제품 검토와 변이 10개의 담당을 pA로 적었다. 실제 비작성자 검토와 변이 실행은 root 배정 r17로 p9가 했다(이 보고). 공개 문서에 사실과 다른 역할이 남는다 | 공개 전에 담당을 p9(rcy-claude-p9, root 배정 r17)로 고친다. r8 배정 서술은 이력으로 남겨도 된다 |
| P9G-02 | S3 | cases 2430행 | "모든 기능 행은 손 기대와 비교한다. 비교 항목은 … 첫 실패, 단계별 SQL·usage …"라고 쓴다. 실제로 query별·누적 usage 값은 QUOTA 4행에서만 단언한다(test 57085~57099). 다른 행은 usage 객체의 동일성·reset만 본다(test 57076~57081). 첫 실패도 예외로는 LIMIT 행만 단언한다 | 문구를 실제 단언 범위로 줄인다(D25~D27 선례와 같은 방식) |
| P9G-03 | S3 | cases 2419행 | "D26 26행과 D27 17행의 손 prefix를 모두 재현한 뒤에" D28에 적용했다고 쓴다. `prepare-hand.py:216-235`가 실제로 대조하는 것은 다음뿐이다: security 3 component의 shape 프로그램, D26 inventory2(LS022와 빈 행 제외)와 d22(LS021 제외), D27 17행의 inventory2. 기대값 독립성에는 영향이 없다 | 재현 범위를 실제대로 적는다 |
| P9G-04 | S3 | test 감사(57264행 부근) | LS016의 실제 oracle `_D28_AM1_LS016`이 코드 전 봉인으로 hash된 `_D28_HAND["AM1"]`과 시험 안에서 묶여 있지 않다. 지금은 두 literal이 같다(하위 B) | 감사에 `_D28_AM1_LS016`과 `_D28_HAND["AM1"]`의 동등 단언 한 줄을 더한다 |

S0·S1·S2는 0건이다.

## 4. 관찰(OPEN 아님)

- **O-1(작성자 증거 표기):** `impl/native-coordinates.json`의 `base_lines` 3922·`candidate_lines` 3989는 실제 3921·3988보다 1씩 크다(`build-candidate.py:91`의 `split("\n")`). 좌표 판정은 맞고, 공개 파일이 아니다.
- **O-2(범위 §13 R3 보강, [추론]):** 토큰 추가의 결과는 "None 또는 GR FP INVALID"만이 아니다. catalog 표 SQL이 `security_grants`를 참조하는 파일(예: FK)은 BASE에서 None이었지만, 후보에서는 catalog FP 불일치 INVALID로 바뀔 수 있다. 승인 쪽으로 열리는 경우가 아니고 AM0 6항 범위 안이다. 다만 이 전환을 고정하는 행은 없다. 검토 문서 위험 항목에 한 줄 적기를 권한다.
- **O-3(M6·M8 동치):** 시험 결함은 아니다. 원하면 다음 단위에서 둘을 더할 수 있다.
  - parser 수준 단언 1줄: 무타입 열 DDL에 `_objects`가 "Unsupported component shape"를 냄. 범위 S3가 ":297 거부"를 계약으로 적었기 때문이다.
  - 감사 단언 1줄: `_legacy_expected(name)`의 객체 목록 = 손 wire의 객체 목록. 이것이 없으면 legacy DDL의 열 내용은 검사되지 않는 상세로 남는다.
  - 그리고 범위 §12 예상과 다르다는 사실을 검토 문서에 기록한다.
- **O-4(변이 방법):** `schema.py`를 바꾸면 hash 고정 시험 5개가 항상 실패한다. 그래서 변이 판정은 이 5개를 빼고 해야 한다. 작성자의 자기 변이 5개(M01·M02·M07·M09·M10)도 기능 행으로 보고했다.
- **O-5:** AM1·AM2에는 별도 root 채택 hash가 없고, 문서가 그 사실을 적었다. 공개 전에 root가 확인하기를 권한다.
- **O-6:** 문서가 gitignore된 `build/` 경로를 인용한다(D27 선례가 있다).

## 5. 한계

- 정적 검토와 LF 사본 한 벌의 변이 실행이다. CRLF 변이, Python 3.11, 정확 tree 전체 suite·coverage·wheel, 원격 CI, 실장비는 실행하지 않았다.
- prefix 24행의 SQL 문자열을 하나씩 손으로 다시 도출하지는 않았다. hand-oracle 동일성과 길이·합산 교차 확인으로 대신했다(하위 B).
- 코드 전 봉인의 순서는 파일 mtime으로만 확인했다.
- 나는 이 검토를 최종 승인하지 않는다. 종결은 root가 판단한다.

## 6. 증거(이 폴더)

| 경로 | sha256(앞 16) | 내용 |
| --- | --- | --- |
| `work/code-review.md` | `16b3c38223db9c9f` | 하위 A 정적 검토(S3 2, 확인 21) |
| `work/code_check.py` | `335c838c0c18f0ce` | 하위 A 대조 스크립트(74/74) |
| `work/test-doc-review.md` | `749a95423368dc3a` | 하위 B 정적 검토(S3 4, 확인 136) |
| `work/test_doc_check.py` | `566124eee44af8f0` | 하위 B 대조 스크립트 |
| `work/run_mutants.py` | `5efbec654eba7839` | 변이 정의·실행기 |
| `work/run_mutants.console.log` | `0be896cda9a81723` | 실행 콘솔 |
| `work/mutation-table.md` | `ea98b7cfaec57180` | 의미 판정 표 |
| `run/summary.json` | `a7863a8af75ead13` | 실행 요약(시각, 메모리, 노드별 실패) |
| `run/junit-*.xml`, `run/stdout-*.log`, `run/stderr-*.log` | — | 대조 1 + 변이 10 원 기록 |

## 검토 R2 원문

ACCEPTABLE — G09a-D28-G1U-PRODUCT-REVIEW-R2 / OPEN S0 0 · S1 0 · S2 0 · S3 0. R1의 S3 4건(P9G-01~04)은 모두 CLOSED다. r5는 제품 `schema.py`·fixture·property가 r4와 bytes가 같고, 시험에 감사 결속 단언 2개(+11줄)만 늘었다. P9G-04 결속 변이는 r5에서 새 단언에서만 실패하고, r4에서는 검출되지 않았다(직접 실행).

# G09a-D28-G1U 비작성자 재확인 R2(p9)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root r20(대기 입력) G09a-D28-G1U 재확인 R2 |
| 검토자 | rcy-claude-p9(w5:p9, Claude). R1 검토자이고, 구현 작성자 pB·범위 작성자 p8이 아니다. D06 예외(같은 모델)이며 인간 전문가·실장비 검증을 대체하지 않는다 |
| 대상 | 작성자 r5 `impl/r5/report.md` raw `f40ab41eab57ff5a…`(REVIEW_READY), `impl/r5/response.md` `dcf0a9e941d50e00…`, 후보 `impl/r5/candidate/` 6파일 |
| 기준 | R1 `review-p9-r1/report.md` `4f3ae914…`(CHANGES_REQUESTED S3 4), AM0 봉인 `am0-seal.json` `dc052c30…`, 범위 r3 `r3/scope.md` `cf3acdb6…` |
| 방법 | 정적 대조와 소규모 실행 1건이다. 결속 변이를 r5·r4 시험에 대해 대조와 변이로 각 1회, 26노드씩 돌렸다. 무거운 실행은 하지 않았다. 하위 에이전트는 쓰지 않았다(짧은 재확인이라 직접 했다) |
| 쓰기 범위 | `build/g09a-d28-g1u/review-p9-r2/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git 쓰기·자동 메모리·공유 파일 쓰기는 0이다 |

## 1. r4 대비 바뀐 범위

- **같은 파일:** `cmp`로 r4와 bytes가 같음을 확인했다.
  - `schema.py` `da01c7a7…`
  - fixture `0d16599b…`
  - property `2697734f…`
- **바뀐 시험:** `diff`가 감사 함수 안 r5 57265~57275행 추가 11줄뿐이다. 시험 sha256은 `18068429…`에서 `d2604d08…`로 바뀌었다.
  - 결속 단언 2개: `set(_D28_HAND["AM1"]) == {"PRIVATE-LS016"}`, 그리고 `_D28_AM1_LS016 ==` 봉인 AM1(components만 tuple)
  - 같은 감사의 `_D28_HAND_SHA256` 단언(57254행)이 `_D28_HAND`를 코드 전 봉인 canonical hash `51ec8942…`에 묶는다.
- **바뀐 문서:** cases `0c85b948…`(+25/−11), v1-gap-plan `09f2f4da…`(+4/−4).

## 2. 발견 판정

| ID | R1 내용 | r5 | 판정 |
| --- | --- | --- | --- |
| P9G-01 | 두 문서 4곳이 비작성자 검토와 변이 담당을 pA로 적음 | cases D28 절 66행(2404행)과 195행, v1-gap-plan 394행이 rcy-claude-p9(root r17)를 적는다. pA는 cases 2404행의 이력 문장("r8 배정은 이 검토를 pA에게 둘 예정이었고 … 대체됐다")에만 남는다. v1-gap-plan D28 절에는 pA가 없다(직접 검색) | **CLOSED** |
| P9G-02 | "모든 행이 usage를 비교"가 과장 | D28 절 100행이 실제 범위를 적는다. query별·누적 usage와 shape 읽기 수(64)는 QUOTA 4행에서만, 첫 실패 `LIMIT`은 1부족 2행에서만 단언한다. 단계별 query 수는 SQL 정확 일치로 24행 모두에서 고정된다. 97행은 usage 객체의 단계별 분리를 적는다. R1에서 확인한 시험 구조(`test_private_legacy_g1u`, QUOTA 분기·usage 동일성 단언)와 맞다 | **CLOSED** |
| P9G-03 | "D26 26행·D27 17행 prefix 모두 재현"이 과장 | D28 절 81행이 실제 대조 범위를 적는다: security 3 component shape SQL 프로그램, D26 26행 중 24행(LS021·LS022 제외)의 두 번째 inventory와 d22, D27 17행 전부의 두 번째 inventory. 행별 shape·version prefix는 대조하지 않았다고 밝혔다. 내가 BASE 4d7b297 시험의 손 literal을 `ast.literal_eval`로 직접 셌다: D26 26행 중 inventory2가 빈 행은 LS021뿐이고 LS022는 `prepare-hand.py:225`에서 명시 제외된다(=24). D27 17행은 모두 inventory2가 있다(=17) | **CLOSED** |
| P9G-04 | `_D28_AM1_LS016`이 봉인 hash된 `_D28_HAND["AM1"]`과 묶이지 않음 | 결속 단언 2개를 더했다(§1). 아래 §3 실행으로 결속이 실제로 작동함을 확인했다 | **CLOSED** |

S0·S1·S2·S3 OPEN은 0건이다.

## 3. P9G-04 결속 변이(직접 실행, 소규모)

- **실행 정보**
  - 시각: 2026-12-23T00:59:33Z~00:59:54Z(KST 09:59)
  - 메모리: 각 실행 직전 RAM 8.4~8.8 GB, 커밋 여유 4.4~4.7 GB
  - 무거운 실행 슬롯은 쓰지 않았다(root의 r5 B1112가 쓰는 중이었다).
- **변이:** 시험 파일의 `_D28_AM1_LS016 = {` 바로 아래에 키 `"p9_binding_probe": 1`을 하나 더한다. 단일 span이고 제품은 바꾸지 않는다.
  - LS016 행은 그 literal의 `dto`·`prefix`만 읽으므로, 이 변이는 결속 단언만 검출할 수 있다.
- **사본:** `git archive 4d7b297`을 blob id로 대조한 뒤, r5 schema·fixture·property를 덮고(sha256 고정), 각 판의 시험을 덮었다.
- **노드:** `-k "test_private_legacy_g1u or PRIVATE-LS016"` 26노드(G1U 24행 + 감사 + LS016 행)다.

| 실행 | 시험 판 | 결과 |
| --- | --- | --- |
| r5-control | r5 `d2604d08…` | 26 PASS |
| r5-binding | r5 + 변이 `11e98006…` | 25 PASS / 1 FAIL: `test_private_legacy_g1u_literal_audit`, `test_schema_catalog.py:57270`. 변이로 한 줄이 밀렸으므로 r5 원본 57269행의 새 단언 `assert am1 == {…}`이다. 메시지는 "Left contains 1 more item: {'p9_binding_probe': 1}"다 |
| r4-control | r4 `18068429…` | 26 PASS |
| r4-binding | r4 + 같은 변이 `6a8e3023…` | 26 PASS. r4에서는 이 표류가 검출되지 않았다 |

결론: 새 단언만이 이 변이를 검출한다. 작성자 기록(`impl/r5/runs/MP9G04-new25-r5`, 57270행 FAIL)과 같다. 기록은 `run/summary.json`(`67e86bce…`)과 실행별 `stdout.log`·`junit.xml`에 있다. 사본 tree와 TEMP는 지웠다.

## 4. root의 r5 HEAVY 결과(직접 집계)

- **세 모듈 B1112(`gate/b1112-r5/`):** LF 1112 PASS / CRLF 1112 PASS, failure·error·skip 0, G1U 25노드 포함이다. `junit-lf.xml` `bc2f6adbd7783a79…`, `junit-crlf.xml` `03947ce66f08fbe3…`다.
- **실행 tree:** 실행 tree의 시험은 r5(`d2604d08…`, CRLF는 LF 정규화 뒤 같음)이고 schema는 `da01c7a7…`이다.
- **원격 CI:** 정확 tree commit `1d4c93a`의 원격 CI 결과는 아직 받지 못했다(미확인).

## 5. 관찰(OPEN 아님)

- R1 관찰 O-1~O-6은 작성자 `response.md` §2가 처리했다.
  - O-1: 수치 인정
  - O-2·O-3: 이 단위 밖으로 기록
  - O-4: 기능 노드 판정
  - O-5: root 확인 사항
  - O-6: 선례
- 나는 이 처리에 이견이 없다. O-2(catalog FK 파일의 None→INVALID 전환)와 O-3(M6·M8 보강 단언)은 다음 단위의 후보로 남는다.

## 6. 한계

- 결속 변이는 1종이다. 정확 tree 전체 suite·coverage·wheel, 실 3.11, 원격 CI, 실장비는 실행하지 않았다.
- 나는 이 재확인을 최종 승인하지 않는다. 종결은 root가 판단한다.
