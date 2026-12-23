# 체크포인트: G11b r2(rcy-claude-p9, w5:p9, root 대기 입력 "GS-P03 r4 다음")

## 배정

- 입력: 검토 `review-root-r1/report.md`(`2063e3a0…`, CHANGES_REQUESTED S2 1 / S3 5), 판정 `decisions-r1.json`
- 반영할 것:
  - R1-01 (a): RS-01·02·03·06을 X1 무관 불변식으로 바꾸고, X1 없는 tree와 X1 후보 main.py tree 양쪽에서 돌린다.
  - R1-02: 정상 경로 구간 순서 행(R1-M1)
  - R1-03: LN-05(R1-M2)
  - R1-04·05: 알려진 S3 잔여로 문서에 기록
  - R1-06: 파일 수 473, m9 실행 보고
- 분모 25. HEAVY는 r2 후보로 다시 요청한다.
- 산출: `r2/`(candidate, response.md, report.md 첫 줄 REVIEW_READY, heavy-request.md)
- G-P13b 사실 대조 하위 에이전트는 백그라운드에서 계속 돈다(쓰기는 `build/g-p13b-contract/work/factcheck.md`만).

## 진행

- [x] r1 후보 3파일을 r2/candidate로 복사했다(ai_bridge `1327f9e2…`는 그대로).
- [x] 시험을 고쳤다(`work/edit_test.py`, 11개): RS 불변식, LI-04, LN-05. 결과 `801729eb…`, ruff 통과
- [x] r2 실행기(`work/run_tests.py`)를 만들었다. G11B_BASE, G11B_X1_MAIN 덮어쓰기를 지원한다.
- [x] dev: ddbb909 cand LF 25/25
- [x] 변이 12개(`work/make_mutants.py`), heavy-request.md, run_heavy.py를 준비했다.
- [x] 문서 수정 스크립트(`work/edit_doc.py`)를 준비했다. 게이트 결과 파일을 기다린다.
- [ ] 게이트 백그라운드 실행 중: ddbb LF·CRLF, 9b LF, 9b+X1 LF·CRLF, BASE, R1-M1·M2
- [x] 게이트를 마쳤다.
  - X1 없는 tree: ddbb909 LF·CRLF, 9b7ad0a LF 모두 25/25
  - X1 후보 main.py tree: 9b7ad0a + X1 LF·CRLF 25/25
  - BASE: 20 FAIL / 5 PASS
  - 검토 변이: R1-M1은 LI-04, R1-M2는 LN-05가 KILLED
- [x] 문서 절을 고쳤다(`71dc63c2…`). response.md, report.md(첫 줄 REVIEW_READY, `86292166…`), heavy-request.md를 썼다. 끝났다.
- 다음: G-P13b를 재개한다(사실 대조 결과 반영 → report.md).
- [ ] HEAVY 승인(root, 승인 시점 RAM 14.9·커밋 11.5 GB). 시작 직전 RAM 14.8·커밋 11.0 GB, 2026-12-23T13:36 KST. 백그라운드 실행 중(`work/run_heavy.py`): 대조 + ML-01~12 → a11y LF·CRLF. 실행 중 다른 시험은 0이다. 끝나면 report.md HEAVY 절을 갱신하고 root에 알린다.
- [x] HEAVY 완료(04:36:20Z~04:47:09Z): 변이 12/12 KILLED, a11y 1254 LF·CRLF 0 FAIL·C++ 0. report.md §2.1을 갱신했다. 끝났다.
