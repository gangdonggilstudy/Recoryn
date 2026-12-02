# G09a-LEGACY-DESKTOP-D25 제품 독립 검토

아래는 비작성자 w5:pB의 제품 검토 원문을 byte 그대로 수록한 것이다. 구현·property는 w5:pA, 범위안/조사·문서 초안은 w5:p9, 범위·문서 검토는 w5:p8, 최종 판정·공개는 rcy-claude04다(D04). 원문은 검토 당시의 결과이며 이 머리말이 제품 전체 재승인·정확 tree QA/공개/CI 완료를 뜻하지 않는다.

- BASE D24 공개 `2688a04a442fbcaa872fd3cec24214f93113ef0e`, tree a7ea2e87d5442c3880f07b1164529874c0563ad8. 범위 r2 raw SHA `94a10cf2d70768b9094c86262a9d098f368a76773b6ef70fe55bae5413b6abb0`, 채택 `5b06e75969317c4ec9661d697e147b0d59e35899873e6241d5234a0e575f67b3`의 gate_amendment를 적용했다. 원 r1·p8 CHANGES_REQUESTED와 r2 RECHECKED/OPEN0 이력은 보존한다.
- 작성자 report `e5f74b6b933a1412cedfd3d8387aaa9e6ee3df6f7d96e5c4be2ac81b65791f6a`, seal `7cf5370aab3efe5a6e765e1de236e33e535295cc6ddf652feba7778da2ca8892`, plan `2b67108d3d55115e55b62ce32dd76de15c05547c09909fbd6d4abc2f191cbb62`: 신규43·세 모듈1042·정적3 PASS·실패/재실행0이다.
- 후보 LF SHA: source `f5a190e0e0a3b40c4d94a5421c169afa644a0c06847b2b96cf5ee928d66e4e51`, unit `48cdc637ce8525814e693b7a6940ead4e8a04e1f2df192297c961b5aafe7d8d7`, native fixture `10895cd4b8801659e44534e89a6a6caacbeebf5d19a7c348417f821a33673b83`, property `052ece98d8fbaf34d31536103df2981521a7a33e1879f06d2fdb4bb72d4eeea5`.
- 원문 `build/g09a-legacy-desktop-d25-product-review/report.md` raw SHA `f0d9fde1e6cebd31ebf9afc3322808e67f793b892ffd5354a9b71ee34847e3c8`: ACCEPTABLE/OPEN0, LF·CRLF 각1042 PASS, 동적 KILLED7+정책 감사 검출1이다. M06은 감사 검출만이며 새 혼합 physical2의 동적 거부로 확대하지 않는다.
- D24 CI는 core3.11/optional 성공·core3.13의 범위 밖 G04 성능1실패, D23/D24 node 양 Python PASS였다는 root 기록이다. D25 공개는 G04-F3 수정 단위의 실제 부모 CI3 성공 뒤이며 runtime4 변동 시 재기준·재검토한다. G04-F3 자체의 진행 상태를 여기서 기록하지 않는다.

build/TEMP는 로컬 근거 위치이고 Git 정본이 아니다. schema 사실 밖의 migration/owner/ACK·readonly-WAL·동의/비용·실사용자/실장비 보장은 별도다. 본문은 수정하지 않는다.

<!-- R1 원문 시작 -->

**ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0**

G09a-D25-PRODUCT-REVIEW-R1, 2026-12-02, 비작성자 w5:pB. 작성 pA, 최종 인수 root(D04). BASE `2688a04a442fbcaa872fd3cec24214f93113ef0e`와 채택 r2·gate_amendment를 기준으로 이 증분을 검토했다. 필수 수정 발견은 없다. 기존 G09 전체 구현·권위·자기 upstream의 최종 승인으로 확대하지 않는다.

### 제품·시험·독립 기대

- `src/recoryn/schema.py:3734,3813`의 docstring 같은 줄 1개와 마지막 표의 논리 8행 추가뿐이다. 새 tuple 8개 제거·docstring 역패치로 BASE LF 전체 bytes가 복구됐다. 기존 함수 AST·좌표, 기존 Jobs 표, 7행 값/순서/version 집합, 이름 3개가 동일하다. 새 8행은 r2 §2의 정확 profile/component 집합과 `(1,)`다. 실제 순회·FP 비교·version·오류 body와 S1/public API 변경은 없다. helper 이름 유지는 이 private 증분에서 필수 수정 대상이 아니다.
- unit의 기존 top-level 변경은 `_native_memory_fixture`와 D24 감사뿐이다. D24 감사는 제품 표 비교의 `[:7]` 한 곳을 되돌리면 원 bytes와 같으며, D23 및 D24 기능/literal/helper 14개 블록도 decorator 포함 raw 동일하다. D25 감사(`test_schema_catalog.py:40019`)는 별도 손 literal로 제품 15행 전체를 정확 비교한다.
- 새 분할은 PASS8·VERSION2·SHAPE6·MATCH14·READ3·QUOTA4·BUDGET5=42(N34/P8), 감사1=43이다. 원안 ID42 순서는 r2 표와 같고 축약47행의 기존 LJ/LL node가 BASE999에 모두 존재한다. LL004~010과 LJ009~012/026~037의 실제 손 입력·갈래도 대조했다. 이들은 새 혼합 입력과 같은 행으로 세지 않으며, 변경 없는 predicate의 기존 회귀 근거다.
- component/version/FP/객체 손 literal은 golden `8b3611904a5db6371d2ebef831f7477a9cd8fa2c6b13ad55f0774417911dedbb`와 일치한다. 제품 표·반환값으로 기대를 생성하지 않는다. plan의 JSON prefix42를 독립 파싱해 손 literal 및 이번 실제 SQL prefix와 일치함을 확인했다.
- 손 응답120개의 행 수·header와 str cell의 UTF-8 길이를 독립 재합산한 결과 **R=673, T=95466B**다. query119까지 `[672,95452]`, query120은 header14B+row1이므로 R−1은 마지막 row, T−1은 마지막 header에서 LIMIT다. 실제 QUOTA4의 per-query 비용·shape 누적 usage·뒷 user_version 1/0도 일치한다. 실행 usage로 기대를 역생성하지 않았다.
- 준비(`unit:39487~39662`)는 공개 Library→Content→Jobs 생성·READY·close 뒤 객체를 제거하며 재호출0이다. SHAPE6는 지정 5열(같은 jobs 열의 physical3 포함) 중 한 곳만 바꾸고 trigger6·index를 복원한다. 실제 전체 schema map의 다른 객체가 같고 두 inventory 투영 뒤 FP 불일치에 도달했다. MATCH14도 계약대로 shape/U0·None이다.
- READ(`unit:39842~39969`)는 SCHEMA_CHANGED 및 실제 S1 ValueError/close OperationalError의 단계·동일 객체 전파를 확인했다. BUDGET5는 정상 객체 생성 후 무효화해 helper에서 cursor/read/D22call0으로 거부됐다. 정상 생성자 setup 실패를 분모에 넣지 않았다.
- fixture 변경은 source binding/rebinding metadata 네 값뿐이다. 이를 역변경하면 D24 원 fixture 183259B/`a4aa147491ca822023f522ec7fd0d7bf484d7e0655aa2c0ae1ee82515bcb40b8` 전체 raw가 복원된다. loader는 D24 전체 역복구를 추가하고 D23~D19·최초 D18 historical raw/원 binding/effective call5·좌표·예산 단언을 유지했다. property는 순수 선택 함수1+union1만 추가되며 역제거로 BASE raw가 복구된다.

정적 근거: `build/g09a-legacy-desktop-d25-product-review/static-audit.json`, `loader.diff`, `property.diff`, `readback-audit.json`.

### 직접 실행

새 archive465+후보4 사본을 사용했다. 비소유461 raw를 실행 전·후 대조했다. 부모 제품 import0, physical Python3.13.1 직접 spawn의 단일 PPID·copy source/code/globals·cwd/rootdir/config/PYTHONPATH를 검증했다. 고유 소유 TEMP, offscreen, bytecode/cacheprovider/자동 plugin0, ResourceWarning 오류화, offline/socket 차단을 적용했다.

| 조건 | 수집 | PASS | failure/error/skipped | setup/call/teardown | child wall |
|---|---:|---:|---|---|---:|
| LF | 1042 | 1042 | 0/0/0 | 각1042 PASS | 10.525초 |
| Python source·시험 CRLF | 1042 | 1042 | 0/0/0 | 각1042 PASS | 10.373초 |

두 줄끝 조건 모두 실제 세 모듈 선택은 **기존999 ∪ 신규43**의 정확 집합이다. D23 43·D24 17·D25 43이 각1회 포함되며 누락·중복·skip/xfail0이다. stderr0, 관리 I/O·쓰기 시도0. 새42 caller 연결은 실제 close 뒤 재사용 거부까지 확인했다. 정상 실행마다 SQLite connect493(소유 file217/:memory:178/엄격 local URI98)이며 외부 경로·네트워크 거부 사건0이다. 준비 DB 쓰기와 helper 구간 쓰기0을 구분한다. 모든 store 내부 handle의 개별 close event를 계측했다는 주장은 아니다.

### 단일 변이

각 새 사본에서 고정 source의 단일 연속 span만 바꿨으며 정역 적용·실제 source hash를 대조했다. 사본마다 신규43만 1회 실행했다. 정상 control/target은 LF 회귀에서 PASS였고 mutant의 control도 모두 PASS다. 모든 mutant setup/teardown 각43 PASS, import/선택 오류0이다. 아래 줄은 `tests/unit/test_schema_catalog.py`에서 실제 목표의 첫 AssertionError 위치다. 원 결과·XML·longrepr은 M01~M08 하위 폴더에 보존했다.

| 변이 | 단일 변화 | control / 목표 | 첫 assertion | 판정 |
|---|---|---|---|---|
| M01 | 새 profile1 제거 | LD002 / LD001 | 39843 `D25_HAND_PHASE_PREFIX:shape` | KILLED |
| M02 | profile1에 summary 추가 | LD002 / LD001 | 39843 `D25_HAND_PHASE_PREFIX:shape` | KILLED |
| M03 | profile2 checkpoints 누락 | LD001 / LD002 | 39843 `D25_HAND_PHASE_PREFIX:shape` | KILLED |
| M04 | profile1 receipts 누락·R0 수락 | LD003 / LD023 | 39843 `D25_HAND_PHASE_PREFIX:shape` | KILLED |
| M05 | profile8 version0 추가 | LD008 / LD009 | 39865 KNOWN_LEGACY != INVALID | KILLED |
| M06 | profile8 version2 추가 | LD008 / literal audit | 40019 `D25_EXACT_ALL15_POLICY` | 정책 감사 검출만 |
| M07 | legacy FP 비교 생략 | LD008 / LD016 | 39843 `D25_HAND_PHASE_PREFIX:shape` | KILLED |
| M08 | component별 shape usage reset | LD008 / LD035 | 39843 `D25_HAND_PHASE_PREFIX:version` | KILLED |

**동적 KILLED7 + 정책 감사 검출1, MASKED0/SURVIVED0/INVALID0**이다. M06은 기능42 PASS·감사1 FAIL이며, 새 혼합 physical2의 동적 거부를 입증한 것으로 세지 않는다. 다른 catalog 변이에서 함께 난 감사 실패도 별도 보존했고 실제 기능 목표 FAIL과 혼동하지 않았다. 자식 wall 합계56.675초는 LF/CRLF+변이8의 합이며 정적 준비/작성 시간을 포함하지 않는다.

### 고정 입력 raw SHA256·한계

| 입력 | SHA256 |
|---|---|
| scope proposal-r2.md | 94a10cf2d70768b9094c86262a9d098f368a76773b6ef70fe55bae5413b6abb0 |
| scope adopted.json | 5b06e75969317c4ec9661d697e147b0d59e35899873e6241d5234a0e575f67b3 |
| 작성자 report.md | e5f74b6b933a1412cedfd3d8387aaa9e6ee3df6f7d96e5c4be2ac81b65791f6a |
| 작성자 seal.json | 7cf5370aab3efe5a6e765e1de236e33e535295cc6ddf652feba7778da2ca8892 |
| 작성자 plan.md | 2b67108d3d55115e55b62ce32dd76de15c05547c09909fbd6d4abc2f191cbb62 |
| candidate/src/recoryn/schema.py | f5a190e0e0a3b40c4d94a5421c169afa644a0c06847b2b96cf5ee928d66e4e51 |
| candidate/tests/unit/test_schema_catalog.py | 48cdc637ce8525814e693b7a6940ead4e8a04e1f2df192297c961b5aafe7d8d7 |
| candidate/tests/fixtures/g09_inventory_native_memory_literals_v1.json | 10895cd4b8801659e44534e89a6a6caacbeebf5d19a7c348417f821a33673b83 |
| candidate/tests/property/test_management_wire_case_space.py | 052ece98d8fbaf34d31536103df2981521a7a33e1879f06d2fdb4bb72d4eeea5 |
| LF/results.xml | 1244c2e7b148cf246f02e978952d484c57e1c2357942dc732d188a1f21a055d6 |
| CRLF/results.xml | e28b0b293e3f6d411ec9869f91984864c271b9d293b4683d0b3d29ff8cb3187d |

실행 후에도 후보4·고정 입력·작성자 seal57개가 동일하다. `inputs.json`에 모든 pin과 harness/정적 감사 hash를 보존했다. Git ignore 읽기 권한 경고는 제품 FAIL/INVALID로 세지 않았다.

full/coverage7/wheel/실3.11/원격 조회·CI/실서비스/실장비/모델/vault는 미실행이다. D24 CI 판정은 root 통지이며 이 보고는 CI3 성공을 주장하지 않는다. D25 공개는 G04-F3 수정 단위의 실제 부모 CI 성공 뒤라는 gate를 유지한다. 부모가 runtime4를 변경하면 재기준·재검토가 필요하다. 공유 후보·제품/시험/docs/배정표·Git 쓰기·다른 pane 입력·위임0이다. 최종 인수·통합은 root 소관이다.
