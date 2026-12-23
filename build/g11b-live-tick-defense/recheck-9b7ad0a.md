# G11b-LIVE-TICK-DEFENSE 부록 — 새 main `9b7ad0a` 재확인(report.md 불변)

- **작성:** rcy-claude-p9. 검토 중인 `report.md`(`b78b52c6…`)는 바꾸지 않았다. 이 부록은 덧붙인 확인이다.
- **이유:** 작업 중 main이 `ddbb909`에서 `9b7ad0a`로 fast-forward됐다(2026-12-23 12:23 KST, `2b8275a` OBS1-FIX, `9b7ad0a` G1U).
  - `src/recoryn/ui/ai_bridge.py`는 두 commit 모두에서 bytes가 같다(`23fc136f…`). 그래서 후보 `ai_bridge.py`(`1327f9e2…`)는 그대로 적용된다.
  - 다만 `ui/main.py`(OBS1-FIX)와 새 시험 `tests/ui/test_operation_busy_ui.py`가 바뀌었다.
- **실행기:** `work/run_tests-base-override.py`(`858b96fcdf8e644e…`)다.
  - `work/run_tests.py`에 환경 변수 `G11B_BASE` 덮어쓰기 한 줄을 더한 판이고, 이 판으로 `9b7ad0a` tree를 만들었다(477파일 blob 대조).
  - `work/run_tests.py`는 report §6 hash(`afde2fae…`)로 되돌렸다.
- **관련 모듈:** `9b7ad0a`에서 다시 셌다(`work/related-modules-9b7ad0a.txt`, 23개). 22개에 `tests/ui/test_operation_busy_ui.py`가 더해졌다.

| 실행(`runs/m9-*`) | 결과 |
| --- | --- |
| 신규 23행, 후보, LF | 23/23(37.4초) |
| 신규 23행, 후보, CRLF | 23/23(37.5초) |
| 신규 23행, BASE `9b7ad0a` | `ddbb909`와 같은 19 FAIL / 4 PASS |
| 관련 23모듈, 후보, LF | 4564/4564(280.7초) |
| 관련 23모듈, 후보, CRLF | 4564/4564(269.2초) |

- **결론.** 새 main(OBS1-FIX의 `main.py` 포함)에서도 결과가 같다.
  - 잔여 행에서 ai_bridge 유래 예외는 0이다.
  - 저장 오류·장치 표시가 보인다.
  - BASE FAIL 집합이 같다.
  - 관련 모듈 회귀가 0이다.
- **바뀌지 않은 것:** 후보 3파일, 변이, HEAVY 요청이다. HEAVY는 root 큐 차례를 기다린다.

| 파일 | sha256 |
| --- | --- |
| `work/run_tests-base-override.py` | `858b96fcdf8e644e06613a457c569a131c6bdb91a20c6dd80c520912bb2e349c` |
| `work/related-modules-9b7ad0a.txt` | `0a884773bc618a77e7953844cb96a9fbab8e73d29494ed7c4182d7db48fa1163` |
| `work/run_tests.py`(report와 같음) | `afde2faeb3d06471e9e9189473d5899625cb9f034a070bd070c96ce33179d1f6` |
