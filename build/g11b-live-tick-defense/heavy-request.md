# HEAVY 요청 — G11b-LIVE-TICK-DEFENSE 작성자 게이트(rcy-claude-p9)

후보 `candidate/src/recoryn/ui/ai_bridge.py`(`1327f9e2…`)에 대해 아래 두 묶음을 무거운 작업 1건으로 순차 실행하도록 요청한다. 시험 프로세스는 한 번에 1개이고, 시작 직전에 L34를 다시 확인한다. 실행 중 다른 시험은 돌리지 않는다.

## H1. 변이 10개(필수 8 + 선택 2)

- 정의: `work/make_mutants.py` → `work/mutants/`(case-space §5와 같은 ML-01~10)
- 방식: 대조 1회(후보 그대로) 뒤 변이마다 신규 모듈 23 node. 기록은 `runs/h-*`, 요약은 `runs/heavy-summary.json`
- 예상 시간: 11 × 약 40초 ≈ 8분

## H2. `tests/ui/test_basis_a11y_ui.py`(1254) LF·CRLF, `-q -s`

- `ai_bridge.tick` 구조가 바뀌었으므로(`_selected_tick` + finally `_live_tick`) a11y 전체를 다시 확인한다.
- stdout·stderr의 `Internal C++ object`를 센다.
- 예상 시간: 약 2~3분

실행기: `work/run_heavy.py`
