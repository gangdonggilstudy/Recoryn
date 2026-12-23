# 검토 probe 색인(pA, 비작성자)

모든 probe는 `git -c core.autocrlf=false archive 4d7b297`에 덮어쓴 LF tree에서 실행했다. BASE tree는 후보 시험 파일만 덮었고, 후보 tree는 후보 시험 파일과 후보 `main.py`를 덮었다. pytest는 1개씩 전경에서 돌렸다. 실행이 끝나면 사본 tree와 임시 폴더를 지웠다.

- probe는 관측 전용이다. 작성자 시험 모듈의 fixture와 helper(`Source`, `Windows`, `wait`, `controls`, `seen`)를 import해서 썼다. 기록하는 값과 해석은 검토자가 정했다.
- 주입:
  - `test_review_deferred_stop.py`: worker thread의 `capture_health_pending`이 True를 내고, `recover_session`이 1회 예외를 낸다. 그러면 제품 자체의 DEFERRED 대체 경로(`recording.py:894-900`)를 탄다.
  - `test_review_interrupted.py`: `register_chunk`가 1회 OSError를 낸다. 그러면 writer 실패 → INTERRUPTED 경로를 탄다.
  - `test_review_ob05_branch.py`: 주입 없이 실제 `.tmp-` 잔여만 쓴다(OB-05 흐름 24회).

| 폴더 | 실행기 | 내용 |
|---|---|---|
| `r1/` | `run_probe.py` 초판 | DEFERRED 정지 뒤 컨트롤 상태와 두 번째 정지. 시험 파일은 "after" 블록이 없는 초판이다 |
| `r2/` | 같음 | r1에 현재 세션 확정 허용 여부와 녹음 시작 클릭 결과를 더했다(현재 `test_review_deferred_stop.py` `122a42ef…`) |
| `r3/` | `run_probe.py`(PROBES 2개) | INTERRUPTED probe 첫 판. 후보 쪽 실패는 probe 결함이다. submit이 저장 실패 뒤 `STORAGE_FAILED_CAPTURE_STOP`를 던지는데 이를 잡지 않았다. 제품 판단 근거로 쓰지 않는다 |
| `r4/` | `run_probe.py`(`ee9a4bd6…`) | DEFERRED와 INTERRUPTED 최종(`test_review_interrupted.py` `0f81a0ac…`). BASE와 후보 모두 2 passed |
| `r5/` | `run_branch.py`(`3d409017…`) | 후보만 실행한 OB-05 분기 24회(`ob05-branch.jsonl`) |
