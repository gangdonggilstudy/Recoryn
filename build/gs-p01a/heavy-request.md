# HEAVY 요청 v2 — GS-P01a 작성자 게이트 재실행(rcy-claude-p9)

v1 요청(`work/heavy-request-v1.md`)은 root 승인을 받아 2026-12-23T01:16:10Z~01:29:56Z에 실행했다. 결과는 `runs/heavy-v1/`(heavy-summary.json, h-*)로 옮겨 보존했다.
- 변이 9개는 모두 KILLED였다.
- `test_basis_a11y_ui` 1254는 LF·CRLF 각 12 FAIL이었다(G12-F-045~048·237~240·285~288).

12 FAIL의 원인은 후보의 부작용이었다.
- `select_session`이 세션 변경 때 범위 콤보를 되돌리는 programmatic `setCurrentIndex(0)`이 새 `_scope_changed`를 불러 명령 nonce를 바꿨다.
- 그래서 대화상자에서 Yes로 확인한 동작이 버려졌다.
- 고친 후보 `ba778379…`는 그 되돌리기 동안만 콤보 신호를 막는다.
- 12노드 재실행 결과는 PASS다(`runs/v2-a11y-f12`). 새 모듈은 277/277이다(`runs/v2-cand-lf`).

후보가 바뀌었으므로 v1 결과는 증거로 쓰지 않는다. 아래를 새 후보로 다시 돌리도록 요청한다.

## H1'. 변이 묶음(필수 6 + 선택 3 + 신호 차단 검출 1)

- 정의: `work/make_mutants.py` → `work/mutants/`(새 후보 `ba778379…` 기준. v1 변이는 `work/mutants-v1/`에 보존)
- 실행 방식은 v1과 같다: 대조 1회 → 변이 9개, 각각 새 모듈 277 node
- 추가 MSB:
  - 변이: `select_session`의 `blockSignals` 세 줄을 BASE의 `setCurrentIndex(0)` 한 줄로 되돌린다.
  - 기대 검출: `tests/ui/test_basis_a11y_ui.py -k test_f_modals` 288 node 가운데 G12-F 12행
- 시험 프로세스는 1개, 합계 약 15분이다.

## H2'. `tests/ui/test_basis_a11y_ui.py`(1254) LF·CRLF, `-s`

stderr의 `Internal C++ object`를 센다.
