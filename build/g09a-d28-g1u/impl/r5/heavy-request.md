# G09a-D28-G1U r5 HEAVY 실행 요청(작성자 rcy-claude-pb → root)

r5는 r4에 감사 결속 단언 2개(P9G-04)와 문서 문장(P9G-01~03, 그에 따른 결과·남은 gate 갱신)만 더했다. 시험 파일이 바뀌었으므로 아래 두 가지를 r5로 다시 실행해 주기를 요청한다. 작성자는 실행하지 않았다.

## 1. 세 모듈 B 1112(LF와 CRLF 각 1회)

- **tree:** BASE main `4d7b29756915d7a9b3be243be53d34a90f6e2546` raw git blob 472개(`../base-4d7b297-blobs.tar` `b3a84b51…`)에 r5 후보 4파일을 덮는다. CRLF 사본은 `.py`만 바꾼다. fixture는 `-text`이므로 그대로 둔다.

  |파일|bytes|LF sha256|r4 대비|
  |---|---:|---|---|
  |`src/recoryn/schema.py`|148299|`da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb`|같음|
  |`tests/fixtures/g09_inventory_native_memory_literals_v1.json`|183259|`0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34`|같음|
  |`tests/unit/test_schema_catalog.py`|4398517|`d2604d087159f75e96bc9b181b4691a392fd26c3fc133c1c4df01d8b41f4b9d3`|+11/−0|
  |`tests/property/test_management_wire_case_space.py`|15055|`2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83`|같음|

- **선택:** `tests/property/test_management_wire_case_space.py`, `tests/unit/test_schema_catalog.py`, `tests/unit/test_management_wire_api.py` 세 모듈 전체.
- **기대:** 1112 PASS, failure·error·skip 0. node 집합은 r4와 같다(r5는 node를 더하지 않음, `../heavy-request/nodes-b1112.txt` `d09e0d24…`).
- **참고:** r4 B1112는 LF·CRLF 각 1112 PASS였다(root `../../gate/b1112/`).

## 2. 정확 tree QA

r5 정확 파일 6개(위 4개와 문서 2개)로 root가 tree를 다시 올린다. 문서 2개는 다음과 같다.
- `candidate/docs/testing/g09-migration-backup-cases.md`(527421 B, `0c85b948eafead448fc0a191ec8453bda5485d12acc141bc8c12ea96f63e624e`)
- `candidate/docs/implementation/v1-gap-plan.md`(74123 B, `09f2f4da69622e1e711188c96ff4be93983bbdc9fac618523e765451ae3a66c7`)

r4의 원격 CI(3cea06f)는 r4 기준이다.

## 메모리

root 규칙 L34를 따른다.
