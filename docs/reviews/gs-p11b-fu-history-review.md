# GS-P11b-FU-HISTORY 검토 기록

- 단위: GS-P11b(`24bde6da`)가 더한 `test_session_page_scale.py`의 시험 시간 가정 수정이다. 시험만 바꾼다(제품 bytes 0). 작성 rcy-claude-pb, 공개 root rcy-claude04.
- 결함: 모듈 fixture `SLibraries`가 실제 시계로 연 S = 32·300·3000 Library를 모듈 뒤쪽 행이 다시 쓴다. Library의 삭제 이력 권한은 마지막 전체 검증에서 30초(`LIFETIME_NS`) 동안만 유효하므로, 느린 CI runner에서는 목록 읽기(`list_sessions → sessions_page → _require_history`)가 `DELETION_HISTORY_UNAVAILABLE`로 닫혔다. `24bde6da` CI 3.13은 X-CLI-007~009, 3.11은 X-PAGE-001~003과 X-CLI-007~009(fixture 준비만 37.20초), `c661d6b7`(CI-TIMING-07) 3.13은 X-CLI-007·008이 실패했다. 제품은 만료된 권한을 설계대로 거부했다(판정 decision-ci-flake-r13과 추록 둘).
- 고침: `SLibraries.__getitem__`이 Library를 돌려주기 전마다 `verify_deletion_history(fresh=True)`로 권한을 새로 세우고 READY를 단언한다. 공유 Library를 쓰는 여섯 행은 모두 성공 경로를 기대하며, 실패를 기대하는 행은 이 fixture를 쓰지 않는다. 사례 문서에는 §21.11을 덧붙였다.
- 실행(작성자, 이 PC, Python 3.13.1, 한 번에 pytest 하나): 후보는 모형 없이·느린 시계 모형으로 LF·CRLF 모두 48 passed, BASE `c71281ec`는 느린 모형에서 기대한 5행 실패, 생성자 안 모형 변형에서 3.11 집합 6행 실패를 재현했고 후보는 6행 통과, 변이 FH-2(다시 열 때만 검증)는 죽었다.
- 비작성자 검토 r1(아래 원문, root 하위 검토자, 최종 승인 아님): ACCEPTABLE S3 1. 원인·갱신·약화 없음·모듈 감사를 확인했고, `c71281ec` + 후보 LF에서 48 passed였다. S3-1(3.11 증거와 모형 한계를 문서에)은 작성자 r2가 §21.11과 보고서에 반영했다. 그 반영은 공개 문서 검토가 확인한다.
- 부모: `9f751236`(DEF-DESKTOP-PAUSE-ACK가 `c71281ec` 위에 있다). `c71281ec`와 부모 사이 commit은 이 세 경로를 바꾸지 않는다. PAUSE-ACK 위 commit: 없다.
- 미검증: 이 정확 tree의 전체 suite와 Python 3.11 실행은 이 commit의 CI가 처음 돌린다. CI 전체 실행 중 다른 모듈의 알려진 흔들림(decision-ci-flake-r9·r10·r12)은 이 단위 밖이다. Windows 실장비와 무관한 시험 수정이다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r13.json` `16f778620065a15b`
  - `build/orchestrator-resource/decision-ci-flake-r13-addendum.json` `df0600f1ccc34f98`
  - `build/orchestrator-resource/decision-ci-flake-r13-addendum2.json` `6b707c5910bdb8c3`
  - `build/gs-p11b-fu-history/decisions-r1.json` `bcf77f9b0200b5f1`
  - `build/ci-evidence/24bde6da-313.log` `7e19303c61c7a01e`
  - `build/ci-evidence/24bde6da-311.log` `3c7d62e691bfe7cd`
  - `build/ci-evidence/c661d6b7-313.log` `dcc5e0a5d97ccaca`
  - `build/gs-p11b-fu-history/sha256.txt` `a103df9686bffa9a`
  - `build/gs-p11b-fu-history/tools/slow_history_clock.py` `ac81517412c8a8d5`
  - `build/gs-p11b-fu-history/review-root-r1/tools/ast_compare.py` `7b373c764247d815`
  - `build/gs-p11b-fu-history/review-root-r1/runs/cand-lf.log` `0aa11e426510dd5d`
  - `build/gs-p11b-fu-history/review-root-r1/runs/ages-lf.json` `881d507e2222dc15`
  - 공개 파일(LF SHA256): `tests/integration/test_session_page_scale.py` `b818272338f29d59`, `docs/testing/gs11-deletion-history-scale-cases.md` `bb19f1aef7f55265`

## 비작성자 검토 r1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `tools/ast_compare.py` `7b373c76`, `tools/run_observed.py` `064202b2`, `runs/cand-lf.log` `0aa11e42`, `runs/ages-lf.json` `881d507e`다.

# GS-P11b-FU-HISTORY 비작성자 검토 r1(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `report.md` `796a62c3`(sha256.txt 12항목 일치), 기준 사슬 머리 `c71281ec`(base 파일이 blob과 바이트 같음).
- **원인 맞음:** `_require_history`(`library.py:2460`/`:2473`)는 `DeletionHistoryIndex.valid()`(`clock().within(receipt.started)`, `LIFETIME_NS` 30 s)가 거짓이면 닫힌다. `receipt.started`를 새로 쓰는 곳은 `publish()`뿐이고 `create_session`·CLI `_stream_list`는 갱신하지 않는다. 3.11·3.13 로그의 같은 `SLibraries` 객체, X-PAGE-001 setup 3.11 37.20 s / 3.13 27.04 s.
- **갱신 맞음:** `verify_deletion_history(fresh=True)` → `begin_scan(fresh=True)`(invalidate 후 새 started) → `publish` → `_authority_stamp` 갱신 → READY는 "방금 세운 권한이 지금 유효".
- **행 안 여유:** 관찰 plugin 측정 최대 권한 나이 X-PAGE-003 0.050 s, X-CLI-009 0.151 s(tracemalloc 포함), CI 환산(×5.2) 약 0.8 s. 사용 가까이로 옮길 필요 없음.
- **약화 없음:** AST 89단위 중 `SLibraries.__getitem__`만 바뀜(반환 객체 같음), docstring은 `SLibraries`만, 문서는 §21.11 54행 덧붙임만. 공유 Library 6행은 모두 성공 경로 기대, UNAVAILABLE 기대 행(X-VIEW-002/003, X-CLI-004)은 `s_libraries`와 무관. 재검증은 쓰기 없음, peak 측정 구간 밖.
- **모듈 감사:** `scale`은 `fixed_clock`, `call_oracle`은 dict, `cli_root`·행 안 Library는 행 안에서 쓰고 닫음(최대 0.37 s). 놓친 사용 없음.
- **재실행:** `c71281ec` archive LF + 후보(sha 일치, 597 파일, CR 0), `recoryn.__file__` 트리 안, commit 5.16 GB, **48 passed in 70.35 s**.

| ID | 심각도 | 요지 |
|---|---|---|
| S3-1 | S3 | §21.11과 보고서 §0·§3가 3.13 증거만 인용한다. 3.11에서는 setup 37.20 s 때문에 X-PAGE-001도 실패했고, 느린 모형(시험 사이만 시계 이동)은 setup 안 만료를 재현하지 못한다. 3.11 증거(6행, setup 37.20 s / 27.04 s)와 "X-PAGE-001의 BASE 통과는 모형 한계" 한 줄 추가. 선택: 생성자 안에서 Library마다 시계를 미는 모형 변형으로 3.11 집합 재현 |

- 검토하지 않은 것: LF·CRLF × 세 모형, FH-2 변이, CRLF 실행, 느린 모형 재현(작성자 묶음).
