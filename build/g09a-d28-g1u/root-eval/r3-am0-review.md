SEAL_READY — am0.md sha256 571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb

# G09a-D28-G1U r3 AM0 비작성자 재확인

- **검토자:** rcy-claude04(root)가 지정한 비작성자 검토 에이전트. 작성자 rcy-claude-p8과 다른 세션이다. 단독 최종 승인이 아니며 봉인은 root가 한다.
- **판정:** 봉인을 막는 항목 0. R2-01~05·R2-10 CLOSED, R2-06~08 CLOSED(범위안), R2-09 DEFERRED_OK(plan). 비차단 메모 5건(N-1~N-5)은 봉인 bytes를 바꾸지 않고 처리할 수 있다.
- **대상(raw SHA256, 직접 재계산):**
  - `build/g09a-d28-g1u/r3/am0.md`: 7904 B, `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`(python hashlib과 certutil 두 도구 일치)
  - `r3/scope.md`: 24303 B, `cf3acdb6547d8495f17b1083c2b921f302110d8c6e0070d055ccf434dd7d50b1`
  - `r3/response.md`: `188f7af4bb71fe0cbd53d2c19752458f5e8c5380dd77f9d680faefd077ff1f7f`
  - `r3/report.md`: `244c9118cb823d16174fb2331fe15aac93c1a3bce3f809425cc0a0883bfb6698`
  - 판정 기준: `root-eval/r2-review.md` `ece1b817…`, `decisions-r1.json` `84ab7bbf…`
- **기준 tree:** main HEAD `4d7b297`. 규범 문서 blob은 HEAD·fb6c500·cf1e561 모두 `0e41c2826a1d…`(499271 B, LF, raw `561f285b…`)로 같다. golden `tests/fixtures/g09_schema_v1.json`은 306337 B, `8b3611904a5d…`로 규범 §2.2(cases:798)의 고정값과 같고 cf1e561 이후 변경 0이다.
- **실행 범위:** 파일·git 객체 읽기, python `-I` stdlib(json, hashlib, re)만 쓴 재계산. 제품 import 0, pytest 0, 네트워크 0, Git 쓰기 0, herdr 0, 메모리 쓰기 0. repo 안 쓰기는 이 파일 하나이고, 검산 스크립트는 세션 scratchpad(repo 밖)에만 두었다.

## 1. R2 발견 처리

| ID | 상태 | 근거 |
|---|---|---|
| R2-01 (S2) 단독 정본 파일 | **CLOSED** | `am0.md` 1~54행이 붙일 bytes 그대로다. LF 54, CR 0, BOM 0, 끝은 LF 하나(`\n\n` 아님), 인용 접두 0, 탭 0, 줄 끝 공백 0, 문자 `\n` 0이다. 위치와 경계는 scope.md:46~54에 있다. 경계 모의를 직접 재현했다: HEAD LF blob 끝에 `## G09a D28` 제목·도입, am0, `\n### …`를 붙이면 포함 1회, 앞 `\n\n`, 뒤 `\n###`이다. EOF 종료형도 1회다. 현재 문서 안 am0 bytes는 0회다 |
| R2-02 (S3) 비권위 문장 | **CLOSED** | am0:34~36. KNOWN_LEGACY/MIGRATION_REQUIRED는 이행 실행, owner/ACK, 동의·금융·삭제 권위를 주지 않는다. old grant 승계 0(`old_grant_transferred=false` 불변). role 열은 `DatasetLayout`/`RolePath`, 검증된 physical role map, 제품 role 집합을 만들거나 바꾸지 않는다 |
| R2-03 (S3) GR/T 미정의·충돌 | **CLOSED** | 정규식으로 am0에서 단독 `GR`, `T`, `G`가 0건임을 확인했다. "trio 3표"는 am0:3에서 정의한다(규범 문서에서 `trio`는 0건이라 새 용어이며 충돌 없음). 범위안도 GR-typed/GR-untyped와 trio로 바꿨다(scope:27~28). 남은 단일 문자는 "S family" 2건뿐이다(N-4, 충돌 아님) |
| R2-04 (S3) S1 영향 문구 | **CLOSED** | am0:37~39. `expected_shape_wire` 입출력 불변(schema.py:475~493, `_CATALOG`만 parse). 추가 식별자는 `security_grants` 하나뿐이고 catalog FP 일치가 아니다. 새 legacy component 2개는 카탈로그·current 12·target 30·공개 S1이 아니며 공개 호출은 ValueError다(`_expected` :476~478, `component_shape_wire` :663~674로 확인) |
| R2-05 (S3) 참조 표기 | **CLOSED** | am0에 `C:NNN` 0, `build/` 0, `.md` 0, `probe`·`recheck`·`hand-wires` 0, `HEAD`·`*.py:NNN` 0, `§9` 0건이다. 참조는 "조립안 §2.2 명명형 단락/G1U B안 단락"(am0:3), "§2.2 첫 단락(shape wire 계약)"(am0:9), "같은 조립안 §10.2"(am0:3, :40)다. `### 2.2`와 `### 10.2`는 문서 안에 각 1개뿐이다(cases:788, :1118). 소스는 commit+blob(am0:6, :17, :53)으로 고정했고, 세 commit 30703fe·9d46b4a·fb6c500은 모두 main과 origin/main의 조상이며 7자리로 모호하지 않다 |
| R2-06 (S3) version 판정 범위 | **CLOSED**(범위안) | scope:89 `:3771~3787`. schema.py:3771~3787이 version 읽기→KNOWN_LEGACY→`>=3` UNSUPPORTED→INVALID fallback 블록임을 확인했다 |
| R2-07 (S3) U2 파일 수 | **CLOSED**(범위안) | scope:168. `git diff --name-only eb6d8ca 85a16d4`는 23(docs 4 / src 7 / tests 12)이다. merge-base(cf1e561)..`1622f9c`는 25다. 표기 결함이 있다(N-1) |
| R2-08 (S3) 참조 오기 4 | **CLOSED**(범위안) | ① scope:40 "(§10, AM0 7항)" ② scope:70 C:790(§2.2 첫 단락 = cases:790) ③ scope:86 `:3150~3156` ④ scope:111. 30703fe consent blob `be085f2c…`에서 65~77 executescript, 78~85 열 탐지+ALTER, 86~89 INSERT를 확인했고, scope:122는 ledger blob `5eb103cf…` 38~47(:45 UNIQUE)이다 |
| R2-09 (S3) 읽기 순서 | **DEFERRED_OK**(plan) | scope:141 4항이 component·DTO 순서를 이름순으로 고정하고, 다른 순서면 코드 전에 plan을 재봉인하게 했다. 손 trace 수치는 plan 봉인 대상이다. 표기 결함이 있다(N-1) |
| R2-10 (S3) profile→golden family | **CLOSED** | am0:26~31 표. golden `G1U_named_source_target_policy` 20행을 직접 읽었다. `G1U_ONLY`→`F2_S_CONS`, `G1U_CONS2`→`F2_S_CONS`, `G1U_CONS2_COST1`→`F2_S_CONS_COST1`, `G1U_CONS2_COST2`→`F2_S_CONS_COST2`이고 넷 다 `[0,1]`, `old_grant_transferred=false`다. 나머지 16행은 L/LJ/LC/LJC 계열 `[1]`이어서 am0:33의 "16 family"와 맞다 |

## 2. am0.md 내용 확인

### 2.1 형식과 append 전용

- **bytes:** UTF-8, BOM 0, CR 0, LF 54, 끝 LF 1개. ASCII가 아닌 문자는 한글, `§`(U+00A7), `·`(U+00B7)뿐이다. 코드 펜스 2쌍(am0:12/14, :20/22) 안의 wire는 접두·줄바꿈 없이 한 줄이다.
- **append 전용:** am0:3이 고치지 않는 대상을 명시한다. 대상은 §2.2 명명형 단락(cases:804), G1U B안 단락(cases:806), §10.2 X-G1U-01~07(cases:1229~1235), golden이다. 본문은 새 `###` 하위 절 하나이고 기존 문장을 바꾸는 지시가 없다. 7항(am0:40)은 formal 입력 `"G1U":"UNTYPED8_FIRST3_PK"`와 기대를 바꾸지 않는다고 다시 적는다.
- **붙일 위치:** am0 자체에는 자기 위치가 없다(N-2). 위치와 경계 4규칙은 scope:47~54에 있고 위 모의로 성립을 확인했다. D26-AM1(cases:2238)과 D27-AM1(cases:2292)도 본문에 자기 위치를 적지 않았다.

### 2.2 고정 literal의 독립 재계산

| literal | am0 | 독립 확인 |
|---|---|---|
| 변형 key `G1U_TYPED8_FIRST3_PK` | :5 | 새 이름이다. golden `legacy_variants` key는 `CONS2_LOCAL3`, `COST2_META8`, `G1U` 3개이고, 규범 문서에는 `UNTYPED8_FIRST3_PK`(cases:1229~1235)만 있다. scope:62와 같다 |
| 열 DDL `provider TEXT, … allowed INTEGER, PRIMARY KEY(provider,endpoint,data_type)` | :6 | 30703fe blob `be085f2c…` 68~71행과 공백 정규화 후 같다. 9d46b4a의 consent blob도 `be085f2c…`로 같다. 현 시험 LS016 `U_DDL`(test_schema_catalog.py:40360)에 정확한 부분 문자열로 있다 |
| `security.grants_legacy` v1 | :8 | golden `legacy_variants.G1U.model`의 component/version과 같다. `CONS2_LOCAL3`도 `security.consent` v2이면서 FP가 `c422673f…`로 current `6a9f50c4…`와 다르다. FP로 변형을 구별한다는 선례가 맞다 |
| GR wire 690 B, `recoryn-shape-v1:33ae4fbba32d45ccd075176e5444e9729cdf1a84d4d6fdcba6e8bba218664bc8` | :10, :13 | 먼저 golden component 12개와 variant 3개의 wire·길이·FP 15개를 `json.dumps(sort_keys, (",",":"), ensure_ascii=False, allow_nan=False)`로 모두 재현했다. 그다음 golden G1U 모델의 type 칸 8개(원래 모두 `""`)만 TEXT×5/INTEGER/REAL/INTEGER로 바꿨다. 결과는 690 B, `33ae4fbb…`이고 am0 펜스 bytes, `r2/hand-wires.json` `/GR_typed/wire_utf8`과 byte 일치한다 |
| `security.consent.legacy` v1 1047 B, `recoryn-shape-v1:3510b4e79e42aca1c3c58cd517b3a0894bf0bb3eb2feff9cf6ad1dac114794f0` | :16~21 | golden `components["security.consent"].model`(5표)에서 trio 3표를 바꾸지 않고 꺼내 (name, kind) 순서로 감쌌다. 결과는 1047 B, `3510b4e7…`이고 am0 펜스 bytes, `hand-wires.json` `/T/wire_utf8`과 byte 일치한다. trio 표를 참조하는 index·trigger는 0이다. 30703fe DDL(:67, :72~75)과 ALTER(:84)의 열·type·NOT NULL·DEFAULT `[["n","0"]]`·PK가 golden 모델과 같다 |
| profile_id 4개 | :28~31 | 새 이름이다(schema.py와 문서의 기존 `LEGACY_SECURITY_*`는 CONS2_LOCAL4/COST1/COST2_META9 3개뿐). component 열은 이름순이다(`security.consent` < `security.consent.legacy` < `security.cost` < `security.cost.legacy` < `security.grants_legacy`). 기존 3 tuple에 `security.grants_legacy`를 더한 구성이고, 객체 집합이 서로 다르며 기존 22행과도 겹치지 않는다. r2 scope의 AM0 인용과 ID 문자열이 같고, r3 scope는 축약(`…_COST1` 등)으로만 가리킨다 |
| role 열 | :28~31 | consent1-legacy / consent는 cases:806, consent·cost는 cases:806 "consent/cost"와 cases:820 role 집합에서 왔다(N-3) |
| 8항 사실 | :51~54 | fb6c500 consent blob `6c4c7782…`(= HEAD blob)의 `ConsentStore._initialize`(183~248)와 파일 전체에 `security_grants`(비 v2) 참조가 0이다. 30703fe의 security 모듈은 user_version을 설정하지 않는다(`_core.py:225`는 (0,1) 검사만 한다). 30703fe·9d46b4a의 security DDL은 consent 4표와 ledger 3표뿐이다. ledger 3표는 golden `security.cost.legacy` 모델(UNIQUE autoindex `u` 포함)과 같다. 그래서 "완료된 security 파일 = trio 3표 + `security_grants` + `security.cost.legacy`"가 맞다 |

모든 literal은 손으로 쓴 값이다. golden 손 모델과 30703fe 원문에서 stdlib만으로 재계산해 일치를 확인했으며 제품 parser·enum·catalog·관측값은 쓰지 않았다.

### 2.3 이름 충돌

- **G:** am0의 단독 `G` 0건. 규범의 G=g09.management(cases:802)와 겹치지 않는다.
- **case 군 T와 QUOTA text T:** am0의 단독 `T` 0건.
- **`D28-AM0`:** 규범 문서에 `D28` 0건이다. `AM0` 3건은 모두 `CAM0x` 부분 문자열이다. 기존 AM은 `D26-AM1`, `D27-AM1`처럼 단위 접두를 붙인다.
- **`security.grants_legacy`·`security.consent.legacy`:** 규범 문서와 src에 0건이다. golden에는 앞의 것이 `legacy_variants.G1U` 모델 이름으로만 있고, 이는 의도된 같은 이름이다(am0:8).

### 2.4 문서 결합 위험

- `tests/`, `tools/`, `scripts/`, `.github/` 안에서 g09 사례 문서를 읽거나 hash로 고정하는 코드는 0이다(grep: `g09-migration-backup-cases`, `561f285b`, `0e41c282`). am0을 append해도 시험 입력은 바뀌지 않는다.

## 3. 비차단 메모

| ID | 심각도 | 위치 | 내용 | 권고 |
|---|---|---|---|---|
| N-1 | S3 | scope.md:141, :168(am0 아님) | 문자 그대로의 `\n`(backslash-n) 때문에 목록 항목이 한 줄로 합쳐졌다. :141은 4항(읽기 순서)과 5항(금지)이 붙었고, :168은 U2 하위 목록 3개가 붙었다. r2 scope에는 0건이다. :50/:51/:54의 `\n`은 bytes 표기라 의도된 것이다 | 다음 범위 개정이나 plan에서 줄바꿈으로 고친다. 내용은 읽을 수 있고 봉인 대상이 아니다 |
| N-2 | S3 | am0 / scope:47~54 | am0 본문에는 붙는 위치가 없다. 위치·경계 규칙은 git이 무시하는 build의 scope에만 있다 | root 채택 기록에 sha와 함께 다음을 옮겨 적는다: "LF blob 끝 새 `## G09a D28` 절의 첫 하위 절. 1회 포함, 앞 `\n\n`, 뒤 `\n###` 또는 EOF, blob 기준". D28 절 도입 단락에도 채택 sha를 적는다(D26-AM1 선례) |
| N-3 | nit | am0:30~31, :36 | B안 단락의 role 문장은 consent1-legacy와 consent만 명시한다. COST 행의 `cost`는 같은 단락의 "consent/cost"와 cases:820에서 온 것이라 "옮겨 적은 것"은 다소 넓은 표현이다 | 5항이 role 권위를 명시적으로 막으므로 그대로 둬도 된다 |
| N-4 | nit | am0:24, :49 | "S family"가 단일 문자다. 규범의 "standalone S"(cases:802)와 `F2_S_*`를 따른 것이고 golden으로 한정했다. case 군(D/K/R/A/B/H/P/W/O/J/C/I/Q/T)에 S는 없어 충돌이 아니다 | 조치 불필요 |
| N-5 | nit | am0:38 | private inventory 투영에서는 S1 ValueError가 내부에서 None으로 사상된다(schema.py:3005~3014). 외부 관측으로는 "None 대신"이다. 문구는 R2-04 권고문을 따랐고 기술 계층 서술로는 정확하다 | 조치 불필요 |

## 4. 결론과 root에게

1. `r3/am0.md`는 봉인 가능하다. raw sha256은 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`(7904 B)다.
2. 채택 기록에는 N-2의 위치·경계 규칙을 sha와 함께 남긴다. D28 문서 단위는 blob 기준으로 그 규칙을 기계 확인한다.
3. N-1은 scope 표기 결함으로, 봉인과 무관하게 plan 단계에서 고친다. R2-09의 손 trace 수치도 plan에서 봉인한다.
4. **확인하지 않은 것:** pytest·B 1112·변이 실행, trio FP의 제품 측 대조(component가 아직 없음), G1U_CONS2 계열의 실제 관측, X00 원의도, 실제 생성 파일의 user_version 관측(정적 코드 읽기만 함).
