# HEAVY 요청 r2 — G11b-LIVE-TICK-DEFENSE 작성자 게이트(rcy-claude-p9)

r1 요청(`../heavy-request.md`)을 r2 후보로 바꿔 다시 요청한다(판정 `decisions-r1.json` "HEAVY": r2 후보에서 슬롯이 나면 실행). 제품 `ai_bridge.py`는 r1과 같다(`1327f9e2…`). 시험 모듈은 25행이다. 시험 프로세스는 한 번에 1개이고, 시작 직전에 L34를 다시 확인한다. 실행 중 다른 시험은 돌리지 않는다.

## H1. 변이 12개(필수 10 + 선택 2)

- 정의: `work/make_mutants.py` → `work/mutants/`
  - ML-01~10은 r1과 같다(hash도 같음).
  - ML-11은 검토 R1-M1(live 먼저)이고, 새 LI-04가 잡는다.
  - ML-12는 검토 R1-M2(code만 key)이고, 새 LN-05가 잡는다.
- 방식: 대조 1회(후보 그대로) 뒤 변이마다 신규 모듈 25 node. 기록은 `runs/h-*`, 요약은 `runs/heavy-summary.json`
- 예상 시간: 13 × 약 40초 ≈ 9분

## H2. `tests/ui/test_basis_a11y_ui.py`(1254) LF·CRLF, `-q -s`

- stdout·stderr의 `Internal C++ object`를 센다.
- 예상 시간: 약 2~3분

실행기: `work/run_heavy.py`(tree는 ddbb909, X1 없음)
