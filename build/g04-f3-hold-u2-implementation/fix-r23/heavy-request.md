# FIX-R23 HEAVY 요청 (rcy-claude-pa, U2 구현 작성자)

## 범위(decision-r24 gates: 변이 묶음 + 모듈 A~E 이중 실행)

| 항목 | 내용 | 예상 시간 |
|---|---|---|
| 변이 | CONTROL + MF1-1, MF2-1~4. `mutants/*.json`(span 1회 출현과 compile 확인 끝). 노드는 `nodes/u23.json`(U23 6행) | 회당 약 8 s, 합 약 1분 |
| 모듈 A~E LF | `nodes/mod-A`·`B`·`C1`·`C2`·`D`·`E`(R20 분할 그대로) | R20 기준 약 13분 |
| 모듈 A~E CRLF | 같은 노드, CRLF | R20 기준 약 15.5분 |

- **실행 방식:** `tools/run_nodes.py`(ddbb909 archive + 후보 25 overlay)로 단일 프로세스, 순차 실행한다. 동시 시험은 1개다.
- **판정:**
  - 변이는 failed > 0, error 0, 기대 검출 행 포함일 때 KILLED다.
  - 모듈 수 기대: mod-A 657(R22 654 + U23 3), mod-B 601(598 + U23 3). C1 298, C2 200, D 383, E 637은 R20과 같다.
- **L34:** 실행 직전에 다시 확인한다(RAM < 6 GB면 멈춤). 요청 시점은 RAM 10.0 GB, 커밋 5.9 GB다.

## 이미 끝난 가벼운 게이트

| 게이트 | 결과 |
|---|---|
| U23 R22 제품(BASE) | 6/6 FAIL, 모두 의미 실패 |
| U23 후보 LF | 6 passed ×3 |
| U23 후보 CRLF | 6 passed |
| G17 모듈 LF / CRLF | 122 / 122 passed |
| (B) build probe | 2 passed |
| 정적 3종 | 통과 |
