# G09A-G1U-CLS 검토 기록

- 단위: schema inventory가 정본 untyped G1U grants 표(golden legacy_variants.G1U)를 받아들이고, G1U도 가진 L·LC·LJC 파일을 그 library profile과 단독 G1U profile의 합으로 이름 붙인다. legacy profile ID 124개를 더했고(untyped 4, 합성 120) 기존 이름 26개는 그대로다. untyped와 typed 쌍은 security.grants_legacy를 한 번 읽어 가른다. 알려진 legacy profile은 schema 사실일 뿐 이행·owner·동의 등 어떤 권한도 주지 않는다. 작성 rcy-claude-p8, 비작성자 검토 root 하위 검토자들, 비작성자 공개 준비 rcy-claude-pa, 공개 root rcy-claude04.
- 증거: HEAVY(잔류 프로세스 0)는 main `13470007` 위 재기반에서 세 모듈 LF·CRLF 1319 passed, 변이 GM-01..17 모두 죽음(`build/g-p09a/a3/decisions-r40.json`). 공개 준비는 `ac51d077` 위 정확 tree에서 세 모듈 1319 passed, 실패·오류·건너뜀 0이다. 사례 문서는 3-way 병합이 충돌 없이 HEAVY 재기반본과 bytes가 같다.
- 사슬: 부모는 a-2b1 공개 commit `ac51d077`(그 아래 GF-10 `ae1d14aa`, UI-STALE `7feaaf18`, WRITER `13470007`)다. a-2b2와 겹치는 경로가 0이고 a-2b2가 재검토 중이라 그보다 먼저 올린다(`build/g09a-g1u-cls/decisions-r5.json`). main은 자체 CI가 모두 통과한 가장 높은 사슬 commit으로 옮긴다.
- 6파일만 `ac51d077` 위에 얹은 tree의 파일별 hash는 공개 준비 기록과 같다. 이 문서를 더한 commit tree는 공개 기록에 적는다.
- 원문 39개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 설계 | `build/g09a-g1u-cls/r1/contract-draft.md` | `aefd8e1ea8bda79d` | 21730 | hash만 | 계약 초안 r1 |
| 설계 | `build/g09a-g1u-cls/r1/case-space-draft.md` | `477415ec771d6845` | 15376 | hash만 | 경우의 수 초안 r1 |
| 설계 | `build/g09a-g1u-cls/r1/report.md` | `2dc6a24d639c1a4c` | 5691 | hash만 | 설계 r1 보고 |
| 설계 | `build/g09a-g1u-cls/r2/contract-draft.md` | `33588a0bbfc632c4` | 18802 | hash만 | 계약 r2(봉인 기준) |
| 설계 | `build/g09a-g1u-cls/r2/case-space-draft.md` | `05bfd4542dc22aa5` | 14415 | hash만 | 경우의 수 r2(봉인 기준) |
| 설계 | `build/g09a-g1u-cls/r2/report.md` | `d84a514cb712781a` | 4017 | hash만 | 설계 r2 보고 |
| 봉인 | `build/g09a-g1u-cls/impl/seal.md` | `0b78137516c52757` | 3791 | hash만 | 구현 봉인(코드 전) |
| 봉인 | `build/g09a-g1u-cls/impl/seal.sha256` | `67a0c3486b79d053` | 74 | hash만 | 구현 봉인 hash |
| 봉인 | `build/g09a-g1u-cls/heavy/plan.md` | `0de0ce57ea31e250` | 2501 | hash만 | HEAVY 계획(실행 전 봉인) |
| 봉인 | `build/g09a-g1u-cls/heavy/seal.txt` | `6888e36800578bfc` | 197 | hash만 | HEAVY 계획 봉인 기록 |
| 검토 | `build/g09a-g1u-cls/review-root-r1/report.md` | `0914d128affd1ae5` | 2831 | 아래 원문 | 설계 r1 검토(S2 1·S3 3) |
| 검토 | `build/g09a-g1u-cls/review-root-r2/report.md` | `a39cde623da7862b` | 2087 | 아래 원문 | 설계 r2 재검토(ACCEPTABLE S3 3) |
| 검토 | `build/g09a-g1u-cls/review-root-impl/report.md` | `53f67c4d7f1b5261` | 2153 | 아래 원문 | 코드 검토(ACCEPTABLE S3 3) |
| 검토 | `build/g09a-g1u-cls/review-root-impl-r2/report.md` | `7e9dc7917ff8b908` | 1037 | 아래 원문 | 구현 r2 재확인(ACCEPTABLE S3 0) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/report.md` | `cbf7d97d23981cae` | 11135 | 아래 원문 | 구현 r1 보고 |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/candidate.diff` | `351f21eef56aca21` | 125534 | hash만 | 구현 r1 diff(f73b4a8a 대비) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/sha256.txt` | `3ba2175796e01254` | 3098 | hash만 | 구현 r1 hash |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/r2/report.md` | `dd2b4e5cf7e16d9b` | 3818 | 아래 원문 | 구현 r2 보고(IR-01~03) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/r2/candidate.diff` | `2321c66b5b22136d` | 128050 | hash만 | 구현 r2 diff(f8a73fdf 대비) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/impl/r2/sha256.txt` | `87551558d5f68520` | 2497 | hash만 | 구현 r2 hash(후보 6파일) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/heavy/report.md` | `c7d9899df62c4b25` | 4129 | 아래 원문 | HEAVY 보고(세 모듈 LF·CRLF 1319, GM-01~17 KILLED) |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/heavy/sha256.txt` | `822dc8f35be4f74c` | 3236 | hash만 | HEAVY hash |
| 구현·HEAVY 보고 | `build/g09a-g1u-cls/heavy/runs/g1u-gm-results.jsonl` | `d3be0aa9b4fe36f6` | 30317 | hash만 | GM 결과 |
| 공개 준비 | `build/g09a-g1u-cls/heavy/rebased/docs/testing/g09-migration-backup-cases.md` | `d8a813743d4b7c2e` | 564777 | hash만 | 재기반 사례 문서(3-way 무충돌) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/work/merge-record.json` | `9dd826f94aa93859` | 1849 | hash만 | 공개 준비 사슬·재계산 기록(ac51d077) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/tree-g1u-cls-on-ac51d077.json` | `13feb50ba4969115` | 2343 | hash만 | 정확 tree(ac51d077 위) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/g1u-cls-publish.diff` | `42ea31d282ff3423` | 126174 | hash만 | 공개 diff(ac51d077 대비) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/work/overlap.json` | `5284579be1ee7658` | 1238 | hash만 | a-2b2 r3 후보와의 겹침(0) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/runs/schema-catalog/junit.xml` | `aae9b90982080f8f` | 11728670 | hash만 | ac51d077 정확 tree test_schema_catalog |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/runs/wire-case-space/junit.xml` | `bcc66e194b30e7db` | 625 | hash만 | ac51d077 정확 tree property |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/runs/wire-api/junit.xml` | `2b87c9c165274008` | 35293 | hash만 | ac51d077 정확 tree management_wire_api |
| 판정 | `build/g09a-g1u-cls/decisions-r1.json` | `52718f1a84981246` | 1942 | hash만 | G1U-CLS 판정 r1(설계 r1) |
| 판정 | `build/g09a-g1u-cls/decisions-r2.json` | `3b9b198a041c96c0` | 999 | hash만 | G1U-CLS 판정 r2(봉인 기준) |
| 판정 | `build/g09a-g1u-cls/decisions-r3.json` | `2f6f0afcfc43cbde` | 551 | hash만 | G1U-CLS 판정 r3(코드 검토 종결) |
| 판정 | `build/g09a-g1u-cls/decisions-r4.json` | `480c680d3d7a0584` | 403 | hash만 | G1U-CLS 판정 r4(재확인 종결) |
| 판정 | `build/g-p09a/a3/decisions-r40.json` | `869ef36ef1348afd` | 1511 | hash만 | a-3 판정 r40(G1U-CLS HEAVY 수락) |
| 판정 | `build/test-residual-guard/decisions-r6.json` | `b3c15747158cdbff` | 1348 | hash만 | TRG 판정 r6(사슬 꼭대기 변경) |
| 판정 | `build/g09a-g1u-cls/decisions-r5.json` | `51d5d856747b2477` | 650 | hash만 | 공개 순서 판정(a-2b2보다 먼저, 겹치는 경로 0) |
| 공개 준비 | `build/g09a-g1u-cls/publish-prep/report.md` | `50cc584a09e1b4cf` | 8390 | hash만 | 비작성자 공개 준비(rcy-claude-pa, ac51d077 바탕) |

- 공개 파일:
  - `docs/implementation/v1-gap-plan.md` `3a0474264733da06`
  - `docs/testing/g09-migration-backup-cases.md` `d8a813743d4b7c2e`
  - `src/recoryn/schema.py` `b1caf4d9ad01aa65`
  - `tests/fixtures/g09_inventory_native_memory_literals_v1.json` `77cbf9f4d8ad8d1b`
  - `tests/property/test_management_wire_case_space.py` `e4a171b13e4bbbd9`
  - `tests/unit/test_schema_catalog.py` `5a733872cb972e34`

## 검토: `build/g09a-g1u-cls/review-root-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·ID·심각도는 반환 본문 그대로다. 증거는 같은 폴더의 재실행 산출 셋(`profiles-rerun.json` `b1bea893`, `summary-rerun.txt`, `pairs-rerun.txt`)이다.

# G09A-G1U-CLS 설계 r1 비작성자 검토(a-3 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상 report `2dc6a24d`, contract `aefd8e1e`, case space `477415ec`, 손 도구 둘(`python -I` 재실행 결과 같음: 새 ID sha256 `2defb058…`, 128 = 4 + 124, |Ω| 768, 쌍 92/92, commit 7.44 GB). 분류 규칙·target·AM·경우의 수(Ω 768, 분할 136/376/256, 변이 GM-01~15, 옛 grant 복사 0)·순서 맞음.
- 열린 세 점: (1) `_table` 두 줄 줄 수 보존 편집 가능(82·97자), (2) 결과 수준 겹침은 GU014·GU017뿐(trace는 R10-02에 달림), (3) BASE는 코드상 무타입 G1U를 `G1U_UNTYPED_CONS2_LOCAL4`로, UI 경로에서는 `…COST2_META9`까지(consent.py의 `security_grants` 참조 0, `:170-177` ALTER, `:192-257` CREATE IF NOT EXISTS) — 관측 아님, a-3 BASE probe로 확정.
- 권고: Q1~Q6 모두 (가)(Q2는 R10-02 조건부), C-1 trio 포함(조건: consent·consent1-legacy 역할 없음, 정리 표·행 수를 change_contract·preview typed 사실로, before-image·ROLLBACK_SAFE 창 안에서만 되돌림).

| ID | 심각도 | 요지 |
|---|---|---|
| R10-01 | **S2** | 파일 집합: D18 fixture가 `schema.py` LF sha256(`current_source_SHA256` `93fc8d4c…`, `rebinding`)도 결속해 줄 수를 지켜도 재결속 기록 1(4값) 필수(a-1 AD-7, D19~D28 선례), property `test_management_wire_selected_scope`(`:450-476`)에 `_private_legacy_g1u_cls_nodes()` 필요(a-1 G-B는 없이 6 failed) — 지금 계약은 '불가하면 정지'에 반드시 걸림, 파일 집합 다섯(+gap plan), 정지는 좌표 이동 때로 |
| R10-02 | S3 | 변형 선택은 정본 `:2408` 이름순 차례(`security.grants_legacy`)에서 shape 1회 읽어 두 FP와 비교(§3.2 글자대로면 GU001~013·LS016 trace가 바뀌어 R8과 모순), 감사 'D28 GU001~024 trace byte 동일' |
| R10-03 | S3 | HELD 88 되살림: 배치 C layout은 cost 역할도 두므로 J·T·I·Q C 칸 fixture `…_SECURITY_G1U_TYPED_CONS2_LOCAL4`는 a-3 (다)에서 OPEN_NORMALLY_FIRST로 거부됨 — fixture를 `…_COST2_META9`/target `F2_LJC_CONS_COST2`로, 또는 C layout 역할을 a-3 추록에; a-3 추록 몫은 L `*_G1U_ONLY` trio 정리·배치 C 단일 DB hook 규칙·HELD 재분류, A digest 제외 변경은 불필요해 보임 |
| R10-04 | S3 | AM-G1U 5항에 정본 `:806` 문면 대체 명시, C-1 역할 제한에 consent1-legacy, `_table`의 이름 비교를 정규화된 이름으로 + GRAMMAR 행 |

## 검토: `build/g09a-g1u-cls/review-root-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·ID·수치는 반환 본문 그대로다. 손 도구와 work/가 r1과 bytes가 같아 재실행 산출은 없다.

# G09A-G1U-CLS 설계 r2 재확인(r1 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 대상 `r2/`(sha256.txt 8항 일치: report `d84a514c`, contract `33588a0b`, case space `05bfd454`, 도구·work는 r1과 같음), 기준 r1 검토 `0914d128`, 판정 r1 `52718f1a`, main `f73b4a8a`(대상 일곱 파일 blob이 c95dab89와 같아 r1 인용 유효). D18 fixture 183,259 B `5d67f5c4…`, `schema.py` LF `93fc8d4c…`.
- R10-01(S2) 닫힘(파일 다섯 + gap plan, 정지는 좌표 이동 때만, 재결속 네 값·사슬 고리·`_private_legacy_g1u_cls_nodes()`), R10-02(한 번 읽기 가능 — 두 변형 객체 집합 같음), R10-03(COST2_META9 합성 target `F2_LJC_CONS_COST2`, source − target = {grants_legacy}), R10-04(AM 5 `:806` G1U-only 부분 대체, consent1-legacy 제한, 정규화·G004), Q1~Q6·C-1, GM-01~17 반영. 수: 새 profile 124, 양성 128, |Ω| 768, node 168, 쌍 92/92, ID sha `2defb058`.
- p8 질문: root 견해 맞음 — 감사 (a) GU014·GU017 뺀 22행 네 단계 trace가 `_D28_HAND`와 byte 동일·`_D28_HAND_SHA256` `51ec8942…` 불변, (b) `PRIVATE-LS016` trace byte 동일(GM-16 kill 행에도), (c) GU014·GU017은 d22·inventory2 단계 byte 동일, shape·version·DTO만 AM 8 손 literal.

| ID | 심각도 | 요지 |
|---|---|---|
| GR2-01 | S3 | D18 재결속에서 `test_schema_catalog.py`가 고칠 곳 넷(`:5724` sha, `:5758-5797` rebinding 세 값, `:5806-5807` source_binding, 새 사슬 고리), 계약 머리 '대상 파일 다섯'을 '판독 대상'으로 |
| GR2-02 | S3 | trace 감사 범위 (a)(b)(c)를 사례 §3.8·§5와 GM-16 kill 행에(LS016은 봉인 문구에) |
| GR2-03 | S3 | a-1 `_A1_HAND`를 제자리에서 고치지 말고 D28 AM 8처럼 원 literal·sha 보존 + AM-G1U 5 덮어쓰기 표 |

## 검토: `build/g09a-g1u-cls/review-root-impl/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·ID·수치는 반환 본문 그대로다. 증거는 같은 폴더의 `runs/`(test_schema_catalog log `96663bb5`·xml `49df5e19`, property log `979da827`·xml `b7584600`), `probe_case.py` `e3f558d5`, `probe_budget.py` `c900263e`다.

# G09A-G1U-CLS 구현 비작성자 코드 검토(설계 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- 봉인 20:47:19Z가 후보(21:08Z)보다 앞섬, GR2-01~03 봉인 문구에 있음, 후보 diff를 f73b4a8a LF tree에 붙인 결과가 후보 6파일과 bytes 같음, main f8a73fdf(TPOST) 변경과 겹침 0.
- `schema.py` 3742줄 앞 변경은 `_table` 세 줄뿐(줄 수 보존, D18 좌표 byte 동일), 이름순 한 번 읽기·grants 차례 쌍 선택·정규화 이름 비교, 새 ID 124 sha `2defb058`, PASS 128 = 봉인 profiles.json 전수, 정책 5행·정리 허용 목록 맞음. D18 fixture는 재결속 기록 하나의 네 값만(183,259 B), 시험은 GR2-01 네 곳 + 새 고리 `cls_prior`.
- 감사 (a)(b)(c) 맞음, `_A1_HAND`와 sha 불변, 손 표 `_G1C_HAND`·`_G1C_AM8`은 AST상 순수 literal.
- 실행(f73b4a8a + 후보, LF): test_schema_catalog 1031 passed(5.26 GB), property 3 passed(5.31 GB) — 첫 시도는 %TEMP% 권한 거부(인프라, 355 error)로 --basetemp를 검토 폴더로 다시.
- p8 질문: 대소문자 다른 표 이름은 None(D18 구역 `known` 제한, 실패 쪽으로 닫힘, 검토자 r2 판단 정정), QUOTA 합성 최대 1,358행·약 221 KB(예산의 약 22%), 시험 이름 적절.

| ID | 심각도 | 요지 |
|---|---|---|
| IR-01 | S3 | AM-G1U 2에 '분류는 소문자 정규 이름 `security_grants`만, 대소문자가 다르면 None' 규범 + 대소문자 다른 전체 파일 → NONE 단언 행 |
| IR-02 | S3 | '봉인과 다른 점' QUOTA 항목에 예산 측정(1,358행 / 약 221 KB, 약 22%) |
| IR-03 | S3 | '봉인과 다른 점'에 `_table` 세 줄·덮어쓰기 표 이름 변경(`_G1C_HAND["policy_override"]`), report GM-17 자리 `:125` |

## 검토: `build/g09a-g1u-cls/review-root-impl-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`(log `f4c5e4c8`, xml `4bb99d73`)다.

# G09A-G1U-CLS 구현 r2 짧은 재확인(코드 검토자, D06, 작성 rcy-claude-p8, 최종 승인 아님)

- IR-01 AM-G1U 2 규범 + 감사에 trio + `"Security_Grants"` 전체 파일 무타입·유형 지정 모두 None 단언(node 증감 0), `schema.py`는 r1과 bytes 같음(D18 좌표 불변). IR-02 예산 측정 기록. IR-03 세 줄·덮어쓰기 표 이름·GM-17 `:125`.
- r1 대비 나머지 불변(`schema.py`, D18 fixture, property, gap plan bytes 같음; 시험 감사 +16줄·사례 문서 IR 문장만), 후보 6파일은 f73b4a8·f8a73fd base blob 같음.
- 실행(f73b4a8a + r2 LF): test_schema_catalog 1031 passed(23.57 s, 5.12 GB). p8 L34 이탈(여섯 실행 중 커밋 여유 두 번 확인) 기록.

## 구현·HEAVY 보고: `build/g09a-g1u-cls/impl/report.md`

REVIEW_READY — G09A-G1U-CLS 구현(rcy-claude-p8, root 배정 r437). 작성자 게이트만 통과했고 최종 승인이 아니다. 비작성자 코드 검토는 root 하위 검토자, HEAVY 항목은 root 슬롯 차례다.

# G09A-G1U-CLS 구현 보고

## 0. 기준과 봉인

- **코드 기준:** main `f73b4a8a`
- **구현 봉인:** `impl/seal.md` sha256 `0b78137516c52757f2b7c39d43a0c36e3a2daf969547e93a9cbc21a3c3e78a9d`
  - 봉인 UTC 2026-12-26T20:47:19Z. 코드 편집은 그 뒤에 시작했다.
  - 봉인 기준: 계약 r2 `33588a0b…`, 경우의 수 r2 `05bfd454…`, GR2-01~03 문구
- **작업 방식:**
  - 공유 작업 트리는 쓰지 않았다. `git archive f73b4a8a` 사본 셋(CRLF 작업 tree, LF tree, CRLF tree)을 scratchpad에 두고 작업했다.
  - 산출은 `build/g09a-g1u-cls/impl/`뿐이다.

## 1. 후보(`impl/candidate/`, LF bytes)와 `candidate.diff`

| 파일 | LF sha256 앞 16 | diff |
|---|---|---|
| `src/recoryn/schema.py` | `b1caf4d9ad01aa65` | +65 −15 |
| `tests/unit/test_schema_catalog.py` | `58ee4cf77e56272b` | +3015 −16 |
| `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | `77cbf9f4d8ad8d1b` | +4 −4 |
| `tests/property/test_management_wire_case_space.py` | `e4a171b13e4bbbd9` | +12 −0 |
| `docs/testing/g09-migration-backup-cases.md` | `cc467f1e0ab8e4a4` | +66 −0 |
| `docs/implementation/v1-gap-plan.md` | `3a0474264733da06` | +8 −0 |

- 전체 +3170 −35(`git diff --numstat`), 6파일(다섯 + gap plan, 판정 R10-01)이다. `candidate.diff`는 LF base(`git -c core.autocrlf=false archive f73b4a8a`) 대비다.
- 바꾸지 않은 것: golden `g09_schema_v1.json`, `test_management_wire_api.py`, `maintenance/__init__.py`, 그 밖 전부

## 2. 구현 요지

**`schema.py`**

- **`_table` `:297-298`·`:300` 세 줄(줄 수 보존).** 정규화된 표 이름이 `security_grants`일 때만 bare-name 열을 type `""`로 기술한다.
  - 3390줄 앞의 편집은 이 세 줄뿐이다.
  - D18 좌표 줄(`3110`·`3223`·`3261`·`3270`·`3295`·`3296`·`3305`·`3309`·`3312`·`3316`·`3319`·`3390`)은 base와 byte 같다(줄 단위 diff로 확인).
- **legacy 루프.**
  - `_LEGACY_INSPECTION_PROFILES`(26, 그대로) 뒤에 `_G1U_CLS_PROFILES`(합성 60)을 이어 본다.
  - component를 이름순으로 읽는다(`:2408`). 26행은 이미 이름순이라 읽기 순서가 바뀌지 않는다.
  - `security.grants_legacy` FP가 고정값과 다르고 무타입 FP와 같으면 `_G1U_CLS_UNTYPED_TWIN`(64)으로 쌍을 고른다(1회 읽기).
- **`_G1U_UNTYPED_GRANTS_FP`(golden `7c59f858…`), `_g1u_cls_profiles()`, `_G1U_LEGACY_ONLY_COMPONENTS`.**
- **`_G1U_NAMED_POLICY` 5행:** `G1U_ONLY` → None, L/LJ/LC/LJC `_G1U_ONLY` → `F2_L*`
- **새 124 ID 정렬 sha256:** 제품 표로 계산하면 `2defb0587f72bcd367bd08cd65c1336c9e1d9fc36669f35cd037e18245427772`이다. 설계 손 목록과 같다.
- `_LEGACY_COMPONENTS`·`_LEGACY_COMPONENT_DDL`·`_CATALOG`·`_IDENTIFIERS`는 그대로다.

**D18 재결속(GR2-01)**

- **fixture 네 값:**
  - `prior_fixture_sha256` `5d67f5c4…`
  - `prior_source_sha256` `93fc8d4c…`
  - `current_source_sha256` = `literals.source_binding.current_source_SHA256` = `b1caf4d9ad01aa65e7fab0a9b6f5f1b3c7d051b596dc88a27e4744734ecdc1bf`
  - 좌표 다섯은 prior = current 그대로다.
  - 새 fixture는 183,259 B(길이 그대로), sha256 `77cbf9f4d8ad8d1bf68051dff23a3063603100e55ce91bf35bfa08c7e21eea98`
- **시험 고칠 곳 넷:**
  1. `:5724` 원본 sha literal
  2. 현재 rebinding의 세 값
  3. source_binding 한 값
  4. 새 사슬 고리 `cls_prior`. 되돌리면 `5d67f5c4…`·183,259 B가 나온다. 앞 고리(a-1·D28·D27)는 그대로다.

**시험(`test_schema_catalog.py`)**

- **새 node 168:** `test_private_g1u_cls[G1C-…]` 167 + `test_private_g1u_cls_literal_audit` 1
  - 구성: PASS 128, VERSION 12, VARIANT 5, GRAMMAR 4, MATCH 14, QUOTA 2, OLDGRANT 2
  - 손 data `_G1C_HAND`와 AM8 literal `_G1C_AM8`은 `_G1C_HAND_SHA256` `a4bb456698d9375890630201b7bde45716a836276d0f65993f5087b0ced93d3b`로 고정했다.
- **손 기대의 출처(제품 표·parser 사용 0):**
  - trace: 봉인된 `_D27_HAND`·`_D28_HAND` shape 프로그램과 손 표별 index 목록을 합성한다. 표별 index 목록은 D23~D28 손 prefix에서 수확했다.
  - DTO: 같은 손 component FP와 golden 무타입 FP
  - QUOTA: D27·D28 quota 상세의 query별 비용 합
  - 감사가 손 inventory 규칙을 D28 24행 inventory2로 교정한다.
- **GR2-02:**
  - (a) D28 per-row 시험은 GU014·GU017 밖 22행에서 `_D28_HAND` 네 단계 trace를 원문 그대로 단언한다. `_D28_HAND_SHA256` `51ec8942…`는 D28 감사와 새 감사가 함께 단언한다.
  - (b) `PRIVATE-LS016` 시험은 무수정이고 통과한다.
  - (c) GU014·GU017은 d22·inventory2를 `_D28_HAND`로, shape·version·DTO를 `_G1C_AM8`로 단언한다. 새 감사가 `_G1C_AM8`의 d22·inventory2 = `_D28_HAND`임을 단언한다.
- **GR2-03:**
  - `_A1_HAND`와 sha `fc3dc5c6…`는 무수정이다.
  - 덮어쓰기 표는 `_G1C_HAND["policy_override"]`(5 family)다.
  - 정책 시험은 원 기대(`sealed`)로 golden을, 덮어쓴 기대로 제품을 비교한다. 정책 감사의 지원 칸은 22다.
- **property:** `_private_legacy_g1u_cls_nodes()`(168 node) + 선택 범위 합집합 한 항

**문서:** 사례 문서에 "G09a G1U-CLS" 절(AM-G1U 1~9, 범위·구현·경우의 수·봉인과 다른 점·남는 것)을, gap plan에 같은 절을 append했다.

## 3. 실행(작성자, 단일 모듈, 시작마다 메모리 확인)

| tree | 모듈 | 결과 | 시작 전 커밋 여유 |
|---|---|---|---|
| LF | `tests/unit/test_schema_catalog.py` | 1031 passed(27.07 s) | 5.53 GB |
| LF | `tests/property/test_management_wire_case_space.py` | 3 passed | 같은 묶음 |
| LF | `tests/unit/test_management_wire_api.py` | 285 passed | 같은 묶음 |
| CRLF | 같은 셋 | 1031 / 3 / 285 passed | 5.66 GB |
| LF | `mypy src/recoryn scripts packaging` | 106 파일 문제 0 | — |
| LF | `ruff check`·`ruff format --check`(src·tests·scripts·packaging) | 통과 | — |

- 기존 module node는 863개이고 그대로 통과했다. 새 168과 합해 1031이다.
- 기록은 `impl/runs/`(junit XML·console log·mypy·ruff)에 있다.
- 새 시험과 D18 sha 단언이 통과했으므로 실행이 후보 `schema.py`를 import한 것이 확인된다.
- 작업 중간에 고친 것:
  - O001 비교의 행 type(`sqlite3.Row` 대 tuple)
  - 감사의 합성 표 순서 비교(집합 비교로. 분할이 서로 달라 첫 일치 순서는 결과와 무관함을 같은 감사가 단언한다)
  - ruff B007 하나

## 4. 봉인과 다른 점(검토 확인 요청)

1. **G1C-G004:** 대소문자가 다른 표 이름 `"Security_Grants"`의 **분류**는 None이다(봉인은 KNOWN_LEGACY).
   - 원인: inventory 투영의 `known` 집합(`schema.py:3116-3118`, D18 좌표 구역)에 `security_grants`가 없어 원 표기가 남고 `_inv_parse_table`이 None을 낸다. 기존 동작이고 유형 지정도 같다.
   - 고치려면 좌표 구역 편집이 필요해 정지 조건에 걸린다.
   - 그래서 행은 따옴표 소문자 `"security_grants"`로 분류해 KNOWN_LEGACY를 본다. 세 표기는 `_objects` 직접 기술로 같은 손 모델을 단언한다.
2. **QUOTA 합성:** 봉인의 LJC 무타입 COST2 대신 `LEGACY_LIBRARY_H3G3_CONTENT_S1_SECURITY_G1U_TYPED_CONS2_LOCAL4_COST2_META9`을 썼다.
   - 독립 손 비용이 있는 fixture가 D27 quota(LC H3G3 S1)와 D28 quota(유형 지정 COST2)뿐이다.
   - fixture는 D28 quota 생성 + D27 library sql 원문 재생이다.
3. **D28 감사 `[:26]` 적응 불요:** 합성·쌍을 별도 표에 두어 `_LEGACY_INSPECTION_PROFILES`(26)·`_LEGACY_COMPONENTS`가 그대로다. D28 감사는 무수정으로 통과한다.
4. **이름:**
   - 새 시험 이름은 `test_private_g1u_cls`다. D28 감사가 `::test_private_legacy_g1u` 부분 일치로 node 25개를 세기 때문이다. property 함수 이름은 판정대로 `_private_legacy_g1u_cls_nodes`다.
   - 봉인 GR2-03의 표 이름 `_G1U_CLS_POLICY_OVERRIDE`는 `_G1C_HAND["policy_override"]`로 두었다(같은 sha 고정 안).

## 5. 남은 것(HEAVY 슬롯 차례, 미실행)

- 세 모듈 B(`test_schema_catalog`·`test_management_wire_api`·`test_management_wire_case_space` 함께), 정확 tree QA(CRLF clone), 전체 suite·coverage 예산
- **변이 GM-01~17(단일 span, 임시 tree, n = 1).** 편집 자리와 죽일 행:

| ID | 편집(후보 `schema.py`) | 죽일 행 |
|---|---|---|
| GM-01 | twin 분기 `if name == "security.grants_legacy" and observed_fp == _G1U_UNTYPED_GRANTS_FP:` → `if False:` | 무타입 PASS, GU014 |
| GM-02 | `_table` `:297` `if item or name != "security_grants"` → `if item` | G001·G003 |
| GM-03 | `composites.append((composite, names, library_versions))` → `(composite, names, (0, 1))` | V003·V009·V011 |
| GM-04 | `security` 선택에 `"LEGACY_SECURITY_CONS2_LOCAL4"` 접두 추가 | M010 |
| GM-05 | 합성 security 집합에 CONS2 없는 G1U + cost 묶음 추가 | M001~M009 |
| GM-06 | `("L_G1U_ONLY", (1,), "F2_L")` → `"F2_L_CONS"` | a-1 `G09a-X-G1U-01`, 정책 감사, 새 감사 |
| GM-07 | `("G1U_ONLY", (0, 1), None)` → `"F2_S_CONS"` | 정책 감사, 새 감사 |
| GM-08 | `_NamedLegacyPolicy(…, False, True, True)`의 old grant → `True` | 정책 행, 감사, O001·O002 |
| GM-09 | twin 조건 `observed_fp == _G1U_UNTYPED_GRANTS_FP` → `True` | A001~A003 |
| GM-10 | `library_id + "_" + typed.removeprefix("LEGACY_")` → `typed + "_" + library_id.removeprefix("LEGACY_")` | L 계열 PASS, 새 감사 |
| GM-11 | `_table` `:300` `column_type or ""` → `column_type or "BLOB"` | 무타입 PASS |
| GM-12 | `_G1U_LEGACY_ONLY_COMPONENTS`에 `"security.consent"` 추가 | 새 감사 |
| GM-13 | 루프의 grants 차례에 `SELECT count(*) FROM security_grants` 읽기 추가 | O001·O002(authorizer 행 읽기), PASS trace |
| GM-14 | FP 비교를 library 쪽 component에서 건너뜀 | A005 |
| GM-15 | library 목록에 LJ 꼴(library + jobs) 합성 추가 | M011 |
| GM-16 | component 루프 앞에 `security.grants_legacy` 사전 shape 읽기 | 새 감사(손 trace), PASS trace, GU001~013 등 D28 22행, `PRIVATE-LS016` |
| GM-17 | `_tokens` `:124` `("i", value.lower())` → `("i", value)` | G004 |

- 줄 인용은 공개 HEAD에서 다시 고정한다.
- BASE 무타입 G1U 열기 결과는 a-3 BASE probe가 확정한다.

## 6. 운영

- **재현 도구(`impl/tools/`):**
  - `g1c_harvest.py`: 표별 index 수확
  - `g1c_gen.py`·`g1c_hand.json`: 손 행·표
  - `g1c_tests.tmpl`·`g1c_inject.py`: 시험 block과 AM8 literal
  - `g1c_rebind.py`: D18 네 값과 시험 고칠 곳 넷
  - 모두 표준 라이브러리이고 제품 import는 0이다. 단 `g1u_probe.py`는 개발 중 제품 동작 확인용이라 산출에 넣지 않았다.
- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, 네트워크, 공유 작업 트리 쓰기
- **build/ 재귀 검색:** 이 배정에서는 0이다(경로 지정 읽기만).
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/g09a-g1u-cls/impl/r2/report.md`

REVIEW_READY — G09A-G1U-CLS 구현 r2(rcy-claude-p8, root 판정 r444). 반영한 것은 판정 `decisions-r3.json` `2f6f0afc`과 코드 검토 `review-root-impl/report.md` `53f67c4d`(ACCEPTABLE S3 3)이다. 코드 기준은 main `f8a73fdf`다. 작성자 게이트만 통과했고 최종 승인이 아니다. HEAVY는 슬롯 큐 차례다.

# G09A-G1U-CLS 구현 r2 보고

## 0. 기준

- **main `f8a73fdf`.** `f73b4a8a`와 다른 파일은 `storage/library.py`와 시험 셋이다. 후보 6파일은 두 기준에서 base blob이 같다(바이트 대조). 그래서 r1 후보가 그대로 올라간다.
- **r1과 같은 것:** `schema.py`(LF sha256 `b1caf4d9…`), D18 fixture(`77cbf9f4…`). D18 재결속 네 값도 그대로다.

## 1. 판정별

- **IR-01**
  - 사례 문서 AM-G1U 2에 규범 문장을 더했다. "파일 분류는 소문자로 저장된 이름 `security_grants`만. 대소문자가 다르면 inventory 투영의 `known`(`schema.py:3116-3118`, D18 구역)이 원 표기를 남겨 None. `_objects` 문법 기술은 정규화한다."
  - `test_private_g1u_cls_literal_audit`에 단언을 더했다. trio + `"Security_Grants"` 전체 파일을 무타입·유형 지정 두 변형으로 분류하면 모두 None이다(node 증감 0).
- **IR-02:** 사례 문서 "봉인과 다른 점" QUOTA 항목에 예산 측정을 더했다.
  - 가장 큰 합성(LJC H3G3 R1K1 + COST2)의 shape 단계 누적은 1,358행, text 221,273 B(유형 지정) / 220,683 B(무타입)다.
  - 제품 caller 예산 1,000,000 대비 text 약 22%, 행 약 0.14%다.
  - 작성자 재측정(`g1c_budget.py`)이 검토자 `probe_budget.py`와 같다.
- **IR-03**
  - 사례 문서에 두 가지를 더했다. `_table` 편집은 세 줄(`:297-298`·`:300`)이고, 덮어쓰기 표 이름은 `_G1C_HAND["policy_override"]`다(봉인의 `_G1U_CLS_POLICY_OVERRIDE` 대신, 같은 sha 고정 안).
  - GM-17 자리는 `schema.py:125`(`result.append(("i", value.lower()))`)다. r1 보고의 `:124`를 바로잡는다.

## 2. 후보(`impl/r2/candidate/`, LF)와 `candidate.diff`(`f8a73fdf` LF 기준)

| 파일 | 변경(`--numstat`) | r1 대비 |
|---|---|---|
| `src/recoryn/schema.py` | +65 −15 | 같음 |
| `tests/unit/test_schema_catalog.py` | +3031 −16 | 감사에 IR-01 단언 +16 |
| `tests/fixtures/g09_inventory_native_memory_literals_v1.json` | +4 −4 | 같음 |
| `tests/property/test_management_wire_case_space.py` | +12 −0 | 같음 |
| `docs/testing/g09-migration-backup-cases.md` | +80 −0 | IR-01·02·03 문장 +14 |
| `docs/implementation/v1-gap-plan.md` | +8 −0 | 같음 |

- 파일별 sha256은 `sha256.txt`에 있다.

## 3. 실행(작성자, 단일 모듈)

| tree | `test_schema_catalog` | property | `management_wire_api` |
|---|---|---|---|
| LF(`f8a73fdf` + 후보) | 1031 passed | 3 passed | 285 passed |
| CRLF(`f8a73fdf` + 후보) | 1031 passed | 3 passed | 285 passed |

- mypy(`src/recoryn scripts packaging`, 106 파일) 문제 0, ruff check·format 통과
- 기록은 `impl/r2/runs/`에 있다. basetemp는 scratchpad 작업 폴더를 썼다(TEMP 권한 문제 없음).
- **자원 규칙 이탈(사실 기록):** 커밋 여유는 여섯 실행 묶음 앞에서 한 번(5.36 GB), mypy 앞에서 한 번(5.71 GB)만 확인했다. 실행마다 확인하지 않았다. 실행은 각 30초 미만 단일 모듈이었다.

## 4. 남은 것(HEAVY 슬롯 차례, 미실행)

- 변이 GM-01~17: 자리는 r1 보고 §5 표, GM-17은 `:125`
- 세 모듈 B, 정확 tree QA(CRLF clone), main rebase 확인
- 공개 순서: a-3 코드보다 먼저(판정 r3)

## 5. 운영

- 쓰기는 `build/g09a-g1u-cls/impl/r2/`뿐이다.
- 0인 것: 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, 네트워크, 공유 작업 트리 쓰기, build/ 재귀 검색
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/g09a-g1u-cls/heavy/report.md`

REVIEW_READY — G09A-G1U-CLS HEAVY(rcy-claude-p8, 슬롯 r629·재개 r631, 판정 `decisions-r4.json`): 세 모듈 B LF·CRLF 1319/1319, GM-01~17 모두 KILLED, main `1347000` 재기반 문서 3-way 무충돌. 모든 pytest는 `heavy_procs run --owner p8` 안이고 잔류는 매번 0이다. 자기 최종 승인 아님.

- **봉인:** `plan.md` `0de0ce57…`, `seal.txt` 2026-12-28T06:18:10Z
- **실행:** 06:19~06:28Z
- **커밋 여유:** 23.0~26.6 GB(재부팅 뒤)
- **임시 tree:** 이 단위 `scratch/` 안에 두었다(OS TEMP 0). 끝나고 지웠다.

# G1U-CLS HEAVY 보고

## 1. 재기반(지금 main `1347000`)

- **base blob이 `f8a73fdf`와 같은 것:** `schema.py`, `test_schema_catalog.py`, D18 fixture, property 시험, `v1-gap-plan.md`. 후보가 그대로 올라간다.
- **정본 사례 문서:** main이 바뀌었다(AM-17~21, digest 정의). `git merge-file`(base `f8a73fdf`, ours main, theirs 후보)이 **충돌 0**으로 합쳤다.
  - 결과는 `rebased/docs/testing/g09-migration-backup-cases.md` `d8a81374`다.
  - main 대비 +80/−0이다. 후보의 기준 대비 +80과 같으니, 후보 추가분만 얹혔다.
  - **공개 때는 이 파일을 쓴다.**

## 2. 세 모듈 B(정확 tree = `git archive 1347000` + 후보 5파일 + 합친 문서)

| tree | 결과 | wrapper |
|---|---|---|
| LF | **1319 passed**(1031 + 3 + 285) | `g1u-b-lf` rc 0, leftovers 0 |
| CRLF(정확 tree QA, Windows clone 꼴) | **1319 passed** | `g1u-b-crlf2` rc 0, leftovers 0 |

- **CRLF 첫 tree(기록):**
  - 결과는 5 failed였다(`runs/b-crlf-first-tree.log`). 모두 D18 fixture의 bytes 길이 대조다.
  - 원인은 내 tree 도구다. 후보 파일을 git 속성과 상관없이 CRLF로 바꿨다. 그런데 이 fixture는 `.gitattributes` `-text`라 실제 clone에서도 LF bytes다.
  - 도구가 `check-attr text`를 따르게 고쳐 tree를 다시 만들었다. `-text` fixture 둘은 LF, 코드는 CRLF였고 결과는 1319 passed였다.
  - 제품 결함이 아니다.

## 3. GM-01~17(설계 r2 §7, LF tree, n = 1, `-k "g1u or named_legacy_profile_policy"`, 기준 201 passed)

| GM | 판정 | 죽인 행(설계 죽일 행과 대조) |
|---|---|---|
| 01 | KILLED 79 | 무타입 PASS(P·GU014 …) |
| 02 | KILLED 3 | G001·G003 + 감사 |
| 03 | KILLED 4 | V003·V009·V011 … |
| 04 | KILLED 2 | M010 + 감사 |
| 05 | KILLED 4 | M003·M006·M008 …(M001~M009 범위) |
| 06 | KILLED 3 | a-1 G1U-01 + 정책 감사 |
| 07 | KILLED 2 | 정책 감사 |
| 08 | KILLED 11 | a-1 정책 행 G1U-01~03 … |
| 09 | KILLED 76 | A 계열·GU 행 |
| 10 | KILLED 124 | L 계열 PASS |
| 11 | KILLED 92 | 무타입 PASS |
| 12 | KILLED 1 | 감사 |
| 13 | KILLED 164 | GU·O 계열 |
| 14 | **KILLED 1**(고친 꼴) | **A005** |
| 15 | KILLED 2 | M011 + 감사 |
| 16 | KILLED 169 | D28 trace·PASS trace |
| 17 | KILLED 1 | G004 |

- **GM-14 첫 꼴(기록):**
  - 첫 꼴은 `library.`로 시작하는 component만 비교를 건너뛰었고 SURVIVED였다.
  - A005는 합성 library 쪽의 `content.core`를 바꾸는 행이라 그 꼴이 닿지 않았다.
  - 설계 문구("합성에서 library 쪽" = security 아닌 component 전부)대로 고친 꼴은 A005 하나에서 죽었다.
  - 변이 정의 쪽 잘못이다. 첫 꼴 기록은 `runs/gm-14-first-form.txt`, 재실행은 `runs/gm14-rerun.log`에 있다.
- **매 변이 뒤:** 원문 bytes 복원 단언, `heavy_procs check --owner p8` → 0

## 4. 산출

- `tools/hv.py`(범용 HEAVY 실행기: tree·check·run), `tools/gm_defs.py`
- `runs/`:
  - B: `b-lf.log`, `b-crlf.log`, `junit-b-*.xml`, 첫 CRLF tree 기록
  - GM: `g1u-gm-check.txt`, `g1u-gm-results.jsonl`(GM-14는 두 줄, 마지막이 고친 꼴), `gm-run.log`, `gm14-rerun.log`, junit
- `rebased/docs/testing/g09-migration-backup-cases.md`
- `scratch/`: `merge-lf`·`merge-crlf`(3-way 입력과 결과)만 남았다. tree·basetemp는 지웠다.

## 5. 운영

- **0인 것:** Git 쓰기, 자동 메모리, 하위 에이전트, build/ 재귀 검색
- **다음:** 같은 슬롯에서 a-3 변이 묶음(70: S1~S6 68 + S7 미룬 2)을 돌린다. `build/g-p09a/a3/heavy/r2/`
