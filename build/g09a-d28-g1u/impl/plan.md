# G09a-D28-G1U 구현 pre-code plan (작성자 rcy-claude-pb)

BASE `fb6c500b7e314ba69c5c583af98741c73f3930ba`(main). 입력 hash: scope r2 `e08938ee1281`, decisions-r1 `84ab7bbf817e`, r2-review `ece1b8178241`, hand-wires `3994a9de8c1a`. AM0 봉인은 아직이다(p8 r3). 이 plan은 r2 본문이 손으로 고정한 literal(변형 key, component 이름·version·FP, profile_id 4개, 손 wire 690 B `33ae4fbb…`·1047 B `3510b4e7…`)을 따르고, AM0 literal이 바뀌면 다시 맞춘다.

## 제품 변경(schema.py, 범위 §6 S1~S7)
- S1: `_IDENTIFIERS` 닫는 줄 90을 `) | {"security_grants"}`로 바꾼다. 3390줄 이전의 유일한 편집이고 줄 수 불변.
- S2: 파일 끝(3390줄 뒤)에 `_LEGACY_COMPONENTS`(2개: `security.consent.legacy` v1, `security.grants_legacy` v1, 손 FP literal)와 `_LEGACY_COMPONENT_DDL`, `_legacy_expected()`를 둔다. `_CATALOG`, `_CP_COMPONENTS`, `_expected`는 바꾸지 않는다.
- S3·S4: `_inv_parse_table`, `_table`, `known`(3116)은 바꾸지 않는다.
- S5: legacy 루프가 `_CP_COMPONENTS + _LEGACY_COMPONENTS`에서 profile component를 고르고(읽기·DTO 순서는 이름순과 같음, R2-09), legacy component는 `_legacy_expected`로 기대 모델을 만든다.
- S6: `_LEGACY_INSPECTION_PROFILES` 끝에 AM0의 4 tuple을 더한다(26행, 객체 집합 고유).
- S7: version 판정 블록(BASE 3771~3787)은 byte 동일.

## 시험·fixture·property
- 새 24행 `test_private_legacy_g1u[PRIVATE-GU001~024]` + 감사 `test_private_legacy_g1u_literal_audit`. 분모 PASS 8/VERSION 2/SHAPE 3/MATCH 7/QUOTA 4 = 24 + 1 = 25. B 1087 → 1112(HEAVY, root 요청).
- GU001: 30703fe `consent.py`(blob `be085f2c`) 65~77 executescript와 78~85 조건부 ALTER를 literal로 재생한다(INSERT 86~89는 data라 생략). GU015: + `ledger.py`(blob `5eb103cf`) 38~47.
- CONS2 계열은 D26 `_d26_database`(실제 ConsentStore·CostLedger)로 만든 뒤 필요 없는 표를 지우고 같은 C04 literal을 재생한다(IF NOT EXISTS로 GR만 생김). GU020은 CONS2 + g09.management DDL + 손 registry 2행(F2_S_CONS) + NORMAL pointer, user_version 2.
- D28-AM1: LS016은 같은 입력·ID로 기대를 NONE에서 `LEGACY_SECURITY_G1U_TYPED_ONLY` KNOWN_LEGACY 손 DTO로 바꾼다(prefix shape·version 추가). 원 `_D26_HAND`(sha `3f08ee49`)는 그대로. LS017은 trace 불변(손으로 재확인: inventory 동일, shape·version 0).
- D28-AM2: D27 감사 `== expected and len 22`를 `[:22]`로 한 곳만 바꾼다.
- fixture: source/prior metadata 4값만. loader에 d27 복원 단계를 더한다(D27 방식). property: 선택 함수 1개와 union 1줄.

## 손 oracle(표준 라이브러리만, 제품·SQLite 0)
- 생성 규칙은 D26 26행과 D27 17행의 손 prefix를 모두 재현한 뒤 D28에 썼다(LS017 UNIQUE 없는 준비, LC014 index 제거 반영).
- QUOTA(COST2_META9 + GR): shape 64 query, R=261, T=30567 B. component별 합 security.consent 72/7873, security.cost 100/8513, security.cost.legacy 48/7294, security.grants_legacy 41/6887. R−1은 마지막 schema_version 행에서, T−1은 그 header에서 LIMIT. 교차 확인(oracle 아님): 표준 sqlite3로 64 query 모두 일치(`crosscheck/quota-engine.json`).
- 첫 부족 query·순서: component 읽기 = 이름순(security.consent → security.cost → security.cost.legacy → security.grants_legacy).

| ID | 분류 | profile | 입력 | uv | 기대/첫 실패 | prefix d22/I2/shape/U |
|---|---|---|---|---:|---|---|
| PRIVATE-GU001 | PASS | 0 | c04 | 0 | KNOWN_LEGACY/NONE | 16/15/21/1 |
| PRIVATE-GU002 | PASS | 0 | c04 | 1 | KNOWN_LEGACY/NONE | 16/15/21/1 |
| PRIVATE-GU003 | PASS | 1 | cons2-gr | 0 | KNOWN_LEGACY/NONE | 22/21/29/1 |
| PRIVATE-GU004 | PASS | 1 | cons2-gr | 1 | KNOWN_LEGACY/NONE | 22/21/29/1 |
| PRIVATE-GU005 | PASS | 2 | cost1-gr | 0 | KNOWN_LEGACY/NONE | 31/30/44/1 |
| PRIVATE-GU006 | PASS | 2 | cost1-gr | 1 | KNOWN_LEGACY/NONE | 31/30/44/1 |
| PRIVATE-GU007 | PASS | 3 | cost2-gr | 0 | KNOWN_LEGACY/NONE | 44/43/64/1 |
| PRIVATE-GU008 | PASS | 3 | cost2-gr | 1 | KNOWN_LEGACY/NONE | 44/43/64/1 |
| PRIVATE-GU009 | VERSION | 0 | c04 | 2 | INVALID/NONE | 16/15/21/1 |
| PRIVATE-GU010 | VERSION | 0 | c04 | 3 | UNSUPPORTED/NONE | 16/15/21/1 |
| PRIVATE-GU011 | SHAPE | 0 | c04-shape-gr | 0 | INVALID/FP_MISMATCH | 16/15/21/0 |
| PRIVATE-GU012 | SHAPE | 0 | c04-shape-local | 0 | INVALID/FP_MISMATCH | 16/15/14/0 |
| PRIVATE-GU013 | SHAPE | 1 | cons2-gr-shape-gr | 0 | INVALID/FP_MISMATCH | 22/21/29/0 |
| PRIVATE-GU014 | MATCH | 0 | c04-untyped | 0 | NONE/NONE | 16/15/0/0 |
| PRIVATE-GU015 | MATCH | 0 | c05 | 0 | NONE/NONE | 25/24/0/0 |
| PRIVATE-GU016 | MATCH | 0 | t-gr-cost2 | 0 | NONE/NONE | 38/37/0/0 |
| PRIVATE-GU017 | MATCH | 0 | library-c04 | 1 | NONE/NONE | 28/27/0/0 |
| PRIVATE-GU018 | MATCH | 0 | gr-only | 0 | NONE/NONE | 8/7/0/0 |
| PRIVATE-GU019 | MATCH | 0 | cons2-no-meta-gr | 0 | NONE/NONE | 20/19/0/0 |
| PRIVATE-GU020 | MATCH | 0 | current-s-cons-gr | 2 | NONE/NONE | 27/26/0/0 |
| PRIVATE-GU021 | QUOTA | 3 | quota-R | 0 | KNOWN_LEGACY/NONE | 44/43/64/1 |
| PRIVATE-GU022 | QUOTA | 3 | quota-R-1 | 0 | INDETERMINATE/LIMIT | 44/43/64/0 |
| PRIVATE-GU023 | QUOTA | 3 | quota-T | 0 | KNOWN_LEGACY/NONE | 44/43/64/1 |
| PRIVATE-GU024 | QUOTA | 3 | quota-T-1 | 0 | INDETERMINATE/LIMIT | 44/43/64/0 |

## 작성자 게이트(D07, 동시 시험 2 이하, 실행 전 3 GB 확인)
- 새 25 노드 LF·CRLF 각 1회, 영향 노드(D26 LS001~026·감사, D27 감사, D25 LD030·LD017~020, loader/native-memory 시험) LF 1회.
- 정적 3종: ruff check, ruff format --check, mypy(src/recoryn scripts packaging), 사본 tree.
- native-memory 좌표 단언: BASE 3390줄 이전은 90행 한 줄만 다르고 줄 수 동일, fixture 좌표 값 불변.
- 자기 변이 샘플(범위 §12 후보 중 일부, 한 사본 한 span, control 노드 먼저). 10건 전체는 pA 검토 몫.
- 세 모듈 B 1112 LF/CRLF와 정확 tree QA는 HEAVY라 root에게 요청한다.

실패는 oracle을 바꾸지 않고 준비 오류나 제품 결함으로 보고한다. 자동 retry 0. 자기 최종 승인 0.
