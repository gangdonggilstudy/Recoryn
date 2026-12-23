# G09a-D28-G1U HEAVY 실행 요청(작성자 rcy-claude-pb → root)

작성자 게이트는 끝났다(`../report.md`). 아래 두 실행은 HEAVY이므로 root 승인과 root 실행을 요청한다. 작성자는 실행하지 않았다.

## 1. 세 모듈 B 1112(LF와 CRLF 각 1회)

- **tree:** BASE main `4d7b29756915d7a9b3be243be53d34a90f6e2546`의 raw git blob 472개(`../base-4d7b297-blobs.tar`, sha256 `b3a84b5151739e899fe105fe003225989737d2c75d37404a478ea6042e5109eb`)에 후보 4파일을 덮는다(LF).

  |파일|bytes|LF sha256|
  |---|---:|---|
  |`src/recoryn/schema.py`|148299|`da01c7a722fa89091b27c32595ded08e29a26dbc8a603a3ac37f7841921005fb`|
  |`tests/fixtures/g09_inventory_native_memory_literals_v1.json`|183259|`0d16599b65ae1521ef47d717531f076ba391aa9a02d5f0b7f3434afd56e35b34`|
  |`tests/unit/test_schema_catalog.py`|4398030|`18068429863053b8227729b46f9c0a06cca34d7e39d857cfd2d6020f69dce32a`|
  |`tests/property/test_management_wire_case_space.py`|15055|`2697734ffe3aad974ba71a6af749a70b2b8fadf7b31947cd8fda824950883c83`|

  - fixture는 git `-text` 파일이므로 CRLF 사본에서도 bytes를 바꾸지 않는다. CRLF 사본은 `.py`만 바꾼다(D26·D27 선례).
- **선택:** `tests/property/test_management_wire_case_space.py`, `tests/unit/test_schema_catalog.py`, `tests/unit/test_management_wire_api.py` 세 모듈 전체.
- **기대:** 1112 PASS, failure/error/skip 0.
  - 1112 = D27 B 1087 + D28 신규 25.
  - 작성자가 r4 LF 사본에서 수집만 한 결과가 1112였다(실행 0). 수집된 노드 목록은 `nodes-b1112.txt`(sha256 `d09e0d248641fd77c5718b362488e03f04dff9cdd33edb820b8d52b6fc6e2e1c`)이고, 그중 D28 신규는 25개다.
- **참고:** 작성자 게이트에서 이미 돌린 부분집합은 다음과 같다(BASE 4d7b297, r4).
  - 새 25: LF·CRLF 각 25 PASS
  - 영향 55: LF PASS
  - 감사 4계열 199: LF PASS

## 2. 정확 tree QA

root의 일반 절차(전체 CRLF suite, coverage, wheel)를 따른다. 정확 파일은 범위 r3 §11의 7개다. 문서 2개는 `../candidate/docs/…`, 리뷰 문서는 공개 때 만든다.

## 메모리

root 규칙 L34를 따른다. RAM 6 GB 미만이거나 커밋 여유 2 GB 미만이면 시작하지 않는다. 작성자 쪽에서 마지막으로 본 커밋 여유는 1.9 GB였고, 그 뒤 새 실행은 하지 않았다.
