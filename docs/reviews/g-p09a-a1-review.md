# G-P09a a-1 형식 판정·G1U 명명 정책·RECORD 문맥 검사 검토

이 문서는 비작성자 검토 보고 둘을 바이트 그대로 싣는다(원문 모두 LF). 둘 다 root가 띄운 하위 검토자(G-P09a 착수 묶음을 본 같은 검토자이고, R1과 R2도 같은 검토자)의 반환 본문을 root가 저장한 사본이다(`build/g-p09a/a1/review-root-r1/report.md`, `build/g-p09a/a1/review-root-r2/report.md`). 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·지적·수치는 반환 본문 그대로이며 근거 서술은 요지만 옮겼다(각 원문 머리의 'root 저장 메모'). 원문이 가리키는 실행 기록(`gb-*`, `reg-*`, `ga-*`의 log·xml)은 각 검토 폴더에 있고 싣지 않는다. 실린 bytes는 판정 r8·r9가 입력으로 적은 sha(`5eb24d6e72504845`, `fc87e4d62db9bdfa`)와 같다. 검토자는 작성자가 아니지만 작성자와 같은 모델(Claude)이므로 D06 예외의 같은 모델 비작성자 검토이고, 최종 승인이 아니다. 작성자 rcy-claude-pa(pA)의 보고 둘(r1 `build/g-p09a/a1/report.md`, r2 `build/g-p09a/a1/r2/report.md`)은 싣지 않고 아래에 요지와 sha를 적는다.

이 commit은 G-P09a의 첫 단계 a-1이다. `src/recoryn/schema.py` 끝에 private 순수 함수 셋과 표 둘, DTO 하나를 더한다. 기존 3988줄은 bytes 그대로이고(+134/−0), import 변경은 0이다. `_format_open_versions(role, registry)`(판정 D-6)는 store가 자기 연결에서 읽은 사실만으로 열 수 있는 물리 version을 낸다. registry가 ABSENT면 library·jobs·security는 (0, 1), content는 (1,)이고, REGISTERED면 모두 (2,)다. 그 밖의 입력은 `ValueError("INVALID_FORMAT_INPUT")`이다. `_g1u_named_policy(source_family, physical_version)`는 named G1U family 30개의 정책 표다. 20 family는 versioned golden과 같은 target으로 가고, CONS2 없이 비용만 있는 10 family는 미지원이다. 모든 정책은 옛 grant를 복사하지 않고, 새 실행에 명시 재동의를 요구하며, 기존 동의·비용 이력과 부채를 보존한다. 정책은 schema 사실이고 이행·동의·비용·삭제 권위를 주지 않는다. `_verify_record_context(record, *, plan, prior)`는 관리 wire RECORD를 plan과 앞 record에 비춰 검사한다. POST의 credit은 계획 E와 같아야 하고, APPLY의 restore_effect는 NULL, ROLLBACK은 값이 있어야 하며, q>0이면 정확한 q−1 record digest를 지녀야 한다. 그 밖에 타입, operation_id, target db_id 목록, sequence 0의 prior 없음, prior의 operation_id·plan_digest를 검사하고, 위반은 `SchemaWireError("MALFORMED")`다. 셋 다 I/O·입장·소유 변경이 없고, 이 commit에서 부르는 제품 코드는 없다(store 생성자 연결은 a-2, plan_digest 결속과 이행은 a-3).

시험은 a-1 88행(CAW 26 / CAN 18 / H 17 / SC 12 / FP 8 / G1U 7)이다. SC 12·FP 8·CAW 26·CAN 14의 60행은 기존 node를 그대로 쓰고(증분 0), 새 28행(CAN-08·13·14·15, G1U 7, H 17)은 봉인된 손 literal(`_A1_HAND_SHA256` `fc3dc5c6…`)을 기대로 쓴다. 분모 밖으로 문맥 규칙 음성 8 node(`test_management_record_context_rules`)와 감사 node가 있다. `tests/unit/test_schema_catalog.py`는 +959/−6줄이다. D18 native fixture(`tests/fixtures/g09_inventory_native_memory_literals_v1.json`)는 재결속 기록 하나로 binding 값 넷을 바꿔(+4/−4, 길이 같음) 공개 `schema.py`를 결속하고, 좌표 5개와 보존 위치는 그대로다. property 시험(`tests/property/test_management_wire_case_space.py`, +35/−0)은 선택 범위 감사의 허용 합집합에 a-1 node 39개(`_a1_nodes()`)를 더한다. 이 두 적응이 a-1 파일 셋을 3에서 5로 늘린 AD-7이고, H08 음성 짝이 primary key 대신 `settings_key`의 NOT NULL을 지우는 것이 AD-8이다(판정 r7 잠정, 판정 r8 확정). 사례 문서에는 a-1 절(AM-1 규범 개정 storage→schema 단방향, 범위, 제품 함수, 행과 oracle, 결속 적응, 결과, 미검증)을 덧붙인다.

경위는 다음과 같다. 판정 r4·r5는 a-1을 먼저 하고 공개 inspector(P1)를 나중에 재기준 tree에서 하기로 했다((가)). a-1은 `producer_source_pins`를 갱신하지 않는다(r4 #4, 봉인 추록 r1 AD-3). pA는 코드보다 먼저 경우의 수를 봉인했다(`case-space.md` `7b63a33e`, 추록 r1 `d778d2e2`·r2 `cff395c1`·r3 `a5352e9a`). pA r1(root 배정 r255·r256·r258·r266, BASE main `42e23f4`)은 88행의 primary node 통과, schema 의존 4모듈 LF·CRLF 각 1161 passed, BASE 제품 위 새 행 13 failed / 32 passed(새 제품이 필요한 행 전부), 회귀 18파일(하한) LF·CRLF 각 2,809 passed, 변이 16/16 KILLED, ruff·format(281)·mypy(103) 통과, import 비용 잡음 수준을 보고했다. 이 작성자 실행에는 CI의 `-W error::ResourceWarning`이 없었다. 검토 R1은 CHANGES_REQUESTED, S2 1 / S3 1이다. `-W error::ResourceWarning`으로 4모듈 LF·CRLF 1161/1161과 회귀 일부(test_storage, test_deletion_history_index) 198/198을 재현했고, AD-7·AD-8을 확정했다. RA1-01(S2)은 `_verify_record_context`의 봉인 규칙 1·4(operation_id, target db_id 목록, sequence 0의 prior, prior의 operation_id·plan_digest·타입)가 시험 0이라 변이 X1~X6이 모두 생존했다는 것이고, RA1-02(S3)는 정본 a-1 절의 '분류 행 14'와 '판정 r1~r5'가 틀렸다는 것이다. 판정 r8이 둘을 고치게 했다.

pA r2(root 배정 r270)는 규칙마다 단일 decode를 통과하는 음성 8 node를 더하고(`_A1_HAND_SHA256`을 `fc3dc5c6…`로 다시 봉인, `_a1_nodes()` 31 → 39), X7(record·plan 타입 검사)을 스스로 더해 변이 23/23 KILLED(error 0, 목표 누락 0)를 보고했다. G-A(새 행·문맥 규칙·감사와 기존 CAN) LF·CRLF 각 53 passed, BASE 제품 위 21 failed / 32 passed, G-B(schema 의존 4모듈) LF·CRLF 각 1169 passed이고 둘 다 `-W error::ResourceWarning`이다. `schema.py`와 fixture는 r1과 같아 G-C(회귀 18파일)는 다시 돌리지 않았다. 정본 절의 수치와 문구를 고쳤다(분류 행 15, 판정 r1~r8, 문맥 규칙 문단, node 39). 재확인 R2는 ACCEPTABLE, S3 0이다. RA1-01·02가 닫혔고, X1~X7을 다시 걸어 모두 목표 node에서 실패함을 확인했고, G-A 53/53·G-B 1169/1169(LF·CRLF, 같은 경고 설정)와 junit 88/88·12/12를 재현했다. 시험은 r1 대비 추가와 해시 한 줄뿐이라 약화가 없다고 보았고, G-C를 다시 돌리지 않은 근거도 타당하다고 보았다. 판정 r9가 a-1을 받고 공개 순서를 정했다.

공개 조립(이 생성기): 코드·시험·fixture 넷은 r2 후보 bytes 그대로이고, 넷의 부모 blob은 `42e23f4`의 blob과 같다. `schema.py`와 fixture는 r1 보존본(`r1-candidate/`)과 bytes가 같아, R1 §8의 'schema.py가 바뀌면 `apply_tests.py`를 다시 돌린다'는 해당하지 않는다. fixture의 재결속 기록은 공개 `schema.py`의 sha를 current로, 부모의 `schema.py`·fixture sha를 prior로 적는다. 사례 문서는 같은 파일 끝에 붙는 AM-3 다음이라 다시 만들었다. r2 후보 문서가 `42e23f4` 문서 bytes + `"\n"` + `work/doc_a1_section.md`(`069c09aa`)임을 확인했고, 공개 문서는 부모 문서(AM-3을 덧붙인 bytes) + `"\n"` + 같은 절에 아래 4줄 편집을 한 것이다. 편집한 절 sha는 `8eda139728fdda63`이고, 부모 대비 +76/−0줄(순수 덧붙임)이다.

정본 절 편집(root, 공개 때): 작성 시점 문구가 검토 뒤 제목과 어긋나지 않게, r2 절에 줄 단위 정확 치환 4개를 차례로 걸었다. 각 치환 전 문구는 절 안에서 줄 머리에 정확히 한 번 나오고(생성기가 단언), 다른 줄은 r2 bytes 그대로다. 제목은 판정 r9와 R1 §7·R2 §2의 S4가, 나머지 셋은 root 결정이 정했다.

1. 전 '### 작성자 게이트 결과(비작성자 검토 전)' → 후 '### 작성자 게이트 결과와 비작성자 재확인(R1 CHANGES_REQUESTED → R2 ACCEPTABLE)'
2. 전 '- 이 결과는 작성자 단독 결과이며 비작성자 승인이 아니다.' → 후 '- 비작성자 재확인 R2는 ACCEPTABLE이며, 이는 같은 모델의 D06 비작성자 검토이고 최종 승인이 아니다([G-P09a a-1 검토](../reviews/g-p09a-a1-review.md)).'
3. 전 '- 경우의 수 봉인은 `build/g-p09a/a1/case-space.md`와 추록 r1·r2다.' → 후 '- 경우의 수 봉인은 `build/g-p09a/a1/case-space.md`와 추록 r1~r3다.'
4. 전 '- 비작성자 제품 검토, 정확 tree 전체 suite·coverage7·offline wheel·원격 CI(3.11·3.13)와 공개' → 후 '- 정확 tree 전체 suite·coverage7·offline wheel·원격 CI(3.11·3.13)와 공개'

그대로 둔 것: 'BASE는 main `42e23f4`다'는 후보를 만들고 작성자·검토자가 실행한 기준이라 맞으므로 남긴다(공개 부모는 AM-3 commit). 넷째 편집은 '비작성자 제품 검토'만 빼고 '사람 전문가 검토'로 바꾸지 않았다. 이 사례 문서는 그 표현을 쓰지 않으며, 남은 항목만으로 목록이 뜻을 잃지 않는다. 둘째 편집의 링크는 이 commit이 더하는 이 검토 문서를 가리킨다. 편집은 a-1 절 안에만 걸고, 부모 문서의 D28 절에 있는 같은 옛 제목은 그대로 둔다. 이 편집들은 어느 검토자도 보지 않았다.

- 검토자와 작성자: 실린 두 보고의 검토자(root 하위 에이전트)는 a-1의 작성자가 아니고, 작성자 pA는 검토하지 않았다. 모두 Claude이므로 D06 예외의 같은 모델 비작성자 검토이며 최종 승인이 아니다. 이 공개 생성기의 확인은 검토가 아니라 공개 전 확인이다.
- 실행 tree: 작성자와 검토자의 실행은 `git archive 42e23f4` + 후보 tree였다. 이 commit의 tree는 그 tree와 `docs/` 아래 문서만 다르다(`docs/implementation/product-results.md`, `docs/implementation/release-checklist.md`, `docs/reviews/c4-release-refresh-review.md`, `docs/reviews/g-p09a-am3-review.md`, 사례 문서, 이 검토 문서). 부모의 `src`·`tests`·`scripts`·`packaging`·`.github`와 공개 코드 넷에서 사례 문서나 `docs/reviews`를 이름으로 읽는 곳은 없다. 이 생성기는 시험을 돌리지 않았다.
- 실행 범위: `-W error::ResourceWarning`으로 돈 것은 G-A(53)·G-B(1169)의 r2 bytes 실행(pA r2와 R2, LF·CRLF)과 R1의 r1 bytes 실행(4모듈 1161, 회귀 일부 198)이다. G-C(회귀 18파일 2,809)는 pA r1이 경고 설정 없이 LF·CRLF로 한 번 돌렸다. 변이 23은 pA가 돌렸고, R2는 X1~X7을 다시 걸었다.
- 미검증: 이 정확한 tree의 전체 suite·coverage, wheel, 실사용자 DB와 장치, `-W error::ResourceWarning` 아래의 G-C(회귀 18파일). 원격 CI(Python 3.11·3.13)가 증거다. 그 밖에 무타입·L 계열 G1U DB의 실제 분류, H06·H22 `None`의 전체 닫힘, store 생성자 연결(a-2), plan_digest 결속과 실제 이행(a-3)은 뒤 단계 몫이다.
- 공개 순서(판정 r9): main `42e23f4` → C4-DOCS -r2 `22efcfb` → AM-3(이 commit의 부모) → 이 a-1 → C4-LOCK.

- a-1 비작성자 검토 R1(root 하위 검토자, CHANGES_REQUESTED S2 1 / S3 1, root 저장 사본): `build/g-p09a/a1/review-root-r1/report.md` SHA256 `5eb24d6e725048456ec5349ba0186f0564b01ddbc36c8078b4d821cc22564bd6`.
- a-1 r2 재확인 R2(R1과 같은 검토자, ACCEPTABLE S3 0, root 저장 사본): `build/g-p09a/a1/review-root-r2/report.md` SHA256 `fc87e4d62db9bdfa38cdf53939161712e31c05099ce53f84ddc301aad5b74126`.
- 작성자 보고·봉인·도구·후보(pA): `build/g-p09a/a1/r2/report.md` `7c2797ad49ac29a29b3400b1594e98cce71c7277600562fe483a93ed078f41e1`, `build/g-p09a/a1/case-space-addendum-r3.md` `a5352e9ac23ad7d13fe25f88cbf879e6fa24cbefc0fb984b7ef9974effd73c07`, `build/g-p09a/a1/r2/candidate/src/recoryn/schema.py` `93fc8d4c5bef85f068b3f8b0a611e7b668ade78200341f1b364199dba308762f`, `build/g-p09a/a1/r2/candidate/tests/unit/test_schema_catalog.py` `e65b157b6afb1de0619278544aba1c8bc414c51c76e21f022c24e7ac67ef80bd`, `build/g-p09a/a1/r2/candidate/tests/fixtures/g09_inventory_native_memory_literals_v1.json` `5d67f5c41626ff0e3ac80190dda98e5303e2b3c204eb4781f70d81bffc614ede`, `build/g-p09a/a1/r2/candidate/tests/property/test_management_wire_case_space.py` `df93a92a444fefaa237ce3d9ab9735ead5544787eb2860224932d339dfb5f4cd`, `build/g-p09a/a1/r2/candidate/docs/testing/g09-migration-backup-cases.md` `e9330781a322b825c428462fe4e1f7c33fcfe845061cb1fc107ed573e25def79`, `build/g-p09a/a1/tools/apply_tests.py` `8ef3130419abebd1f48686408eb0c4dd84264c70aa78e9725bee77b015e620ed`, `build/g-p09a/a1/tools/mutants.py` `756a4beaa454e649418841155eae3872da3b06be6a720d01bd8c7cdddacf6377`, `build/g-p09a/a1/tools/make_doc.py` `63cdad7ea43ab1a9be4bdb9c822b9cc2384519dc657597c8ede47e18999c5902`, `build/g-p09a/a1/work/a1_can_block.py` `8bbce70900d7ab0c9916628ab986ee99da7bb8d468a8327ffcffb6acfd3a9721`, `build/g-p09a/a1/work/a1_tests_block.py` `4fdeadf288dfa96b618f98aac831512d90552968aae61497fed1fe9deb52dc0b`, `build/g-p09a/a1/work/doc_a1_section.md` `069c09aa55bf18b6c7566c5a3ab94521ae6bf12ae688d60afe078038c8e36a9b`, `build/g-p09a/a1/runs/mut2-summary.json` `fb11421587d13c7d35da024bd90cb73a3650d7e78f9772b0f6d05239b0a0bc73`, `build/g-p09a/a1/report.md` `e840ff9750ca46b06946f9d7b88b0d08eceb57a70e02b722efa9bb6130af653a`, `build/g-p09a/a1/case-space.md` `7b63a33eb7dbafc3a90b7199102727e30951ad48feb4ce75f7e342e66daee8bd`, `build/g-p09a/a1/case-space-addendum-r1.md` `d778d2e2546c032c479746205261e08745ba4c64ab1bd22256588fcf9c4436cc`, `build/g-p09a/a1/case-space-addendum-r2.md` `cff395c1589a6a4667ce058f158790b2918647dfe7c3e7b943691139ddef9085`, `build/g-p09a/a1/sha256.txt` `dd0e57165a520b56393ba30cf2505ea2d0ca8a65c232139d51ee8bb495f68dc6`, `build/g-p09a/a1/runs/mut1-summary.json` `58e2239437dd86c3b49e4c3081d60af8ec5bbf0df2c956500fc96b7dba49250a`, `build/g-p09a/a1/r2/sha256.txt` `436b3e76f703d7d121502d64e90b702fb684b5bec9b8c73223ca1fa37891bd6d`.
- 판정: `build/g-p09a-contract/decisions-r4.json` `5b8bcb55d0a5cb9ff4d6f6e91278fa1940a8d75bb3f8e0d8242ce448c8bf593e`, `build/g-p09a-contract/decisions-r5.json` `710b8417d59746ad4f4b68707b6b3eb06dbdf6790f8ca0144393c094bb98e117`, `build/g-p09a-contract/decisions-r6.json` `55e5ef4c593e0df46ba840ce0289d3632ed012488e49c87dd6aaf44b9f773054`, `build/g-p09a-contract/decisions-r7.json` `7dca90b808d5e65b63364e7d464259051bf45d64ee55bb4ef729f164b7e83dbd`, `build/g-p09a-contract/decisions-r8.json` `0bc30ff657064ed677bab41a567df6522cedf5173d0c5739923b252948c34208`, `build/g-p09a-contract/decisions-r9.json` `771fbf70dd7125de0ffda77720a85889b3946f8be49c585dd502391188156743`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/schema.py `93fc8d4c5bef85f068b3f8b0a611e7b668ade78200341f1b364199dba308762f`
  - tests/unit/test_schema_catalog.py `e65b157b6afb1de0619278544aba1c8bc414c51c76e21f022c24e7ac67ef80bd`
  - tests/fixtures/g09_inventory_native_memory_literals_v1.json `5d67f5c41626ff0e3ac80190dda98e5303e2b3c204eb4781f70d81bffc614ede`
  - tests/property/test_management_wire_case_space.py `df93a92a444fefaa237ce3d9ab9735ead5544787eb2860224932d339dfb5f4cd`
  - docs/testing/g09-migration-backup-cases.md `5bcc0bfe6385fe0074799a27fc5a769887f51ddd95a0b1c2c8af5655483fad90`

## a-1 비작성자 검토 R1(root 하위 검토자, CHANGES_REQUESTED S2 1 / S3 1, root 저장 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 1

> root 저장 메모: 하위 검토자(착수 묶음을 본 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §2·§4·§6 근거 서술은 요지만 옮겼다. 실행 기록은 같은 폴더의 `gb-{lf,crlf}.log/.xml`, `reg-{lf,crlf}.log/.xml`이다. root 판정은 `build/g-p09a-contract/decisions-r8.json`이다.

# G-P09a a-1 비작성자 검토 R1(D06, 작성 rcy-claude-pa, 최종 승인 아님)

## 0. 대상

- `build/g-p09a/a1/report.md` `e840ff97`, 봉인 `7b63a33e`, 추록 r1 `d778d2e2`, 추록 r2 `cff395c1`, 후보 5파일, 변이 16, `sha256.txt` 17개 OK. 판정 r4~r7, BASE main `42e23f4`.

## 1. 재실행(`-W error::ResourceWarning`, 출처 단언, L34, 약 1분 30초)

| 실행 | 결과 |
|---|---|
| LF / CRLF: schema_catalog, management_wire_api, property management_wire_case_space, management_codec_no_io | 1161 passed / 1161 passed |
| LF / CRLF 회귀: test_storage, test_deletion_history_index | 198 passed / 198 passed |
| junit 대조 | a-1 88행(CAW 26 / CAN 18 / H 17 / SC 12 / FP 8 / G1U 7) 모두 통과, skip 0, 감사 4 node 통과 |
| ruff | 통과(작성자 mypy 103 source files Success) |

## 2. 88행과 oracle

- 재사용 60행은 기존 node 그대로 통과. 새 28행은 손 literal(`_A1_HAND_SHA256` 봉인). BASE 제품 위 실행은 새 제품이 필요한 13행만 정확히 실패.

## 3. RR1-03·04·06·09

- a-1에 lock 전제 0, AM-4 0, pin·`_D25_HAND`·`_D25_HAND_SHA256` 바이트 그대로, 계약 §7 문장은 추록 r1 AD-4로 고침, 회귀 18파일 통과(하한).

## 4. schema.py

- 기존 3988행 바이트 동일 + 134행 덧붙임(표 둘, 함수 셋, DTO 하나, 모두 private·순수·I/O 0), import 변경 0, 이름 충돌 0, schema를 import하는 제품 모듈 0.

## 5. 변이

- 16/16 KILLED(목표 단언 메시지 확인, overlay = 최종 후보). MG5를 감사 node가 잡은 것은 수락(90칸 의미 대조, `_a1_nodes()` 포함).
- **RA1-01(S2):** `_verify_record_context`의 봉인 규칙 1(operation_id 일치, target db_id 목록 일치)과 규칙 4(sequence 0이면 prior 없음, prior의 operation_id·plan_digest 일치)가 시험 0이다. 변이 X1~X6(operation_id 검사 제거, db_id 목록 비교 제거, sequence 0 prior 거부 제거, prior.operation_id 비교 제거, prior.plan_digest 비교 제거, prior 타입 검사 제거)이 모두 45 passed로 생존했다. X4·X5는 다른 operation의 record를 이어 붙이는 사슬을 막는 검사이고 a-3 journal reader가 이 함수에 기댈 예정이다. 요청: 규칙마다 단일 decode를 통과하는 음성 추가(CAN-08·13 음성 또는 분모 밖 감사 node), 손 literal 해시와 `_a1_nodes()` 맞춤, X1~X6을 변이 목록에 더해 KILLED, G-A·G-B LF·CRLF 재실행.

## 6. AD-7·AD-8

- **AD-7 확정:** fixture JSON 변경은 binding 해시 4값뿐이고 좌표·literal 입력·길이는 그대로, 시험 쪽은 해시 literal과 BASE fixture를 정확히 되살리는 `a1_prior` 단계뿐, property 감사는 허용 합집합에 31 node 추가. 입력·손 기대·분모 불변.
- **AD-8 확정:** `settings_key TEXT NOT NULL`은 DDL에서 정확히 한 곳, 정상 `LEGACY_LIBRARY_H0G0_CONTENT_S1`, 음성 `INVALID/SCHEMA_COMPONENT_MISMATCH`, MH4에서 음성이 KNOWN_LEGACY로 바뀌어 잡힘. 판별력 유지.

## 7. 정본 a-1 절

- **RA1-02(S3):** "분류 행 14"는 15가 맞고, "판정 r1~r5"는 r7까지로 고친다. [S4] "작성자 게이트 결과(비작성자 검토 전)"는 공개 때 갱신.

## 8. 관찰(S4)

- 작성자 실행에 CI의 `-W error::ResourceWarning`이 없었다(이 검토의 재실행은 켜고 통과, G-C 18파일은 원격 CI가 본다). G-C 묶음 3이 10분 목표를 넘었다. 공개 때 AM-3 문서 commit과 같은 파일 끝에 붙이고, schema.py가 바뀌면 `apply_tests.py`를 다시 돌린다.

## 9. 미검증

- 정확 tree 전체 suite·coverage·wheel·원격 CI, G-C의 ResourceWarning 재실행, 실사용자 DB·장치.

## a-1 r2 재확인 R2(R1과 같은 검토자, ACCEPTABLE S3 0, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(R1과 같은 검토자)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §1·§3 서술은 요지만 옮겼다. 실행 기록은 같은 폴더의 `ga-*.log`, `gb-*.log`, `gb-*.xml`이다. root 판정은 `build/g-p09a-contract/decisions-r9.json`이다.

# G-P09a a-1 r2 재확인 R2(D06, 작성 rcy-claude-pa, 최종 승인 아님)

## 0. 대상

- `build/g-p09a/a1/r2/` 보고서 `7c2797ad`, 봉인 추록 r3 `a5352e9a`, 판정 r8, r1 보존본 `r1-candidate/`, `r2/sha256.txt` 14개 OK.

## 1. RA1-01 — 닫힘

- 규칙 0·1·4마다 `decode_management`를 통과하고 규칙 하나만 어기는 음성 8개(`test_management_record_context_rules`): R0 타입 둘, R1 plan operation_id·target db_id, R4 sequence 0 prior·prior operation_id·prior plan_digest·prior가 PLAN. 기대는 MALFORMED type·args와 `__cause__`·`__context__` None.
- `_A1_HAND_SHA256` `fc3dc5c6`, `_a1_nodes()` 31 → 39. 검토자가 X1~X7을 다시 걸어 모두 목표 node에서 실패, 작성자 mut2 23개 모두 KILLED(errors 0, targets_missed 0). [S4] X2·X6·X7은 새어 나온 다른 예외가 닫힌 오류 타입 단언에 걸려 검출된다(판별력 충분).

## 2. RA1-02 — 닫힘

- 정본 a-1 절 "분류 행 15", "판정 r1~r8", 문맥 규칙 문단, 결과 수치 갱신. main blob 접두 + `"\n"` + work 절 구조, CR 0. [S4] "작성자 게이트 결과(비작성자 검토 전)" 제목은 공개 때 고친다.

## 3. 약화 없음

- `schema.py` `93fc8d4c`, fixture `5d67f5c4`는 r1과 같다. 시험은 r1 대비 추가와 해시 한 줄뿐(AST 삭제 0, `_A1_HAND` r1 키 동일, 감사 함수가 r1 문장 9개를 순서대로 포함, `_a1_nodes` 반환이 r1 피연산자 포함).

## 4. 재실행(L34, `-W error::ResourceWarning`, 출처 단언, 약 1분)

| 실행 | 결과 |
|---|---|
| G-A LF / CRLF | 53 / 53 passed |
| G-B LF / CRLF | 1169 / 1169 passed |
| junit 대조 | a-1 88행 88/88, 문맥 규칙 8 + 감사 4 = 12/12, skip 0 |

## 5. 관찰(S4)

- r1 `sha256.txt`는 `candidate/`·`tools/`·`work/`를 그 자리에서 r2로 바꿔 8개 항목이 불일치한다(r1 코드는 `r1-candidate/`에 보존). r1 해시 파일에 "r1-candidate 기준" 주석을 권고.
- G-C(회귀 18파일) 생략 근거는 타당하다(schema.py·fixture가 r1과 같음).
- 검토자 운영 실수: junit 두 파일이 잠시 허용 폴더 밖(`build/g-p09a/a1/` 아래)에 생겼다가 곧바로 `review-root-r2/`로 옮겨졌다(남은 파일 0).

## 6. 미검증

- 정확 tree 전체 suite, coverage, wheel, 원격 CI(3.11·3.13), G-C의 ResourceWarning 재실행, 실사용자 DB·장치.
