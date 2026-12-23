# 체크포인트: GS-P03-CONTRACT-R3(rcy-claude-p9, w5:p9, root 대기 입력 "G11b 다음")

## 배정

- 입력:
  - root 비작성자 검토 `r2-review-root/report.md`(`9ae9c543…`, S2 6 / S3 10)
  - 판정 `decisions-r2.json`
- 반영할 것:
  - S2-1~6, S3-1~10 전부
  - GD-P03-10a/10b/13 A, R-08 수용, 순서 b→c(b는 G-P09b 전, a는 G-P12c 뒤·GS-P09 전)
  - DEF-P03-1은 보류
- 산출: `r3/`(contract.md, cases.md, response.md, report.md 첫 줄 DRAFT_READY)
- 공통: 하위 에이전트는 Agent 도구로만 쓴다. L34를 지킨다. Git 쓰기와 지정 산출 외 쓰기를 하지 않는다. 한국어로 쓴다.

## 진행

- [x] G11b REVIEW_READY(`b78b52c6…`) 뒤 시작했다.
- [x] 원문을 확인했다.
  - desktop.py:366-367
  - library.py:1124-1139
  - store.py:286-288·370-375
  - G-P12c 후보 `_DELETED_CODES`(content.py:54)
  - _safe.py:24-35·114-131·155-170·178-189·192-210
  - content.py:605-607
  - cli.py:142·418
  - s3 계획 :65
  - test_network_boundary.py:49
  - assignments.md:536
- [x] r2 contract.md를 r3로 복사했다(수정 전).
- [x] contract.md: `work/edit_contract.py`로 수정 28개를 적용했고, `_writer_intent` 행 번호 1개를 정정했다.
- [x] cases.md를 새로 썼다: a 57(unit 31 / UI 26) / b 52 / c 10 = 119. `work/case_ids.py` → `case-ids.json` `85876237…`.
- [x] response.md를 썼다(S2 6, S3 10, 판정, 행 수 차이, N3-01~04).
- [ ] 사실 대조 하위 에이전트 1개(Agent 도구, 읽기 전용, 쓰기는 `work/factcheck.md`만). 시작 때 RAM 11.7·커밋 8.2 GB였다.
- [ ] 대조 반영 → report.md(첫 줄 DRAFT_READY)
- [x] 사실 대조 결과(OK 101 / LINE 1 / WRONG 1 / UNCHECKABLE 1)와 부수 관찰 7건을 원문으로 확인했다. `work/edit_factcheck.py`로 반영했다.
  - WRONG: 작성 중 main이 9b7ad0a로 이동했다. 기준 문단을 고쳤다.
- [x] report.md를 썼다(첫 줄 DRAFT_READY). 끝났고, root 판정과 비작성자 검토를 기다린다.
