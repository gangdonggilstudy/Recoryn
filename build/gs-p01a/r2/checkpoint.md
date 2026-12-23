# 체크포인트: GS-P01a r2(rcy-claude-p9, w5:p9, root 배정 r30)

## 배정

- 입력:
  - root 비작성자 검토 `review-root-r1/report.md`(CHANGES_REQUESTED, S2 1 / S3 3)
  - root 판정 `decisions-r2.json`
- 할 일:
  - GPA-R1-01 (a): 869 node는 그대로 두고 refresh driver node를 하나 더한다. 사례 문서의 '목적 유지' 문장을 고친다.
  - GPA-R1-02: C-G2 명시 예외로 기록한다.
  - GPA-R1-03: 사례 문서 머리말·hash·helper·파일 목록을 고친다.
  - GPA-R1-04: reset_clock 부수 결과를 더한다.
  - RM-5: §10.1 (3)에 한 줄을 적는다.
  - 새 node가 BASE판·후보판에서 attempt1b를 잡는지 변이 실행으로 보인다.
  - 관련 모듈을 다시 돌린다.
- 산출: `build/gs-p01a/r2/`(candidate, response.md, report.md 첫 줄 REVIEW_READY)
- 공통: 하위 에이전트는 Agent 도구로만 쓴다. L34를 지키고, 자기 최종 승인은 하지 않는다.

## 진행

- [x] r1 후보 4파일을 `r2/candidate/`에 복사했다(시작점).
- [x] 새 node `test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view`를 869 시험 바로 뒤에 더했다. 파일은 `89007a69…`, 42803 B, 993줄이고 ruff check·format 통과다.
- [x] r2 실행기를 만들었다(`work/run_tests.py`, --edit 덮어쓰기, `work/run_static.py`). 결함 helper 변형은 `work/make_helper_variants.py`가 만든다(attempt1 `75bee1cc…`, attempt1b `f02aff60…`, attempt1b helper는 검토자 것과 같음).
- [x] 검출 실행(LF): 대조와 attempt1·attempt1b × BASE판·후보판. 새 node는 정상 helper에서 두 판 모두 PASS, 결함 helper 4경우 모두 고정 단언으로 FAIL이다. 후보판 869 node는 attempt1b를 놓친다(재현).
- [x] 사례 문서 수정 20곳(`work/edit_doc.py`, r1 `d147db49…` → `8208e413…`): GPA-R1-01·02·03·04, RM-5, E 열.
- [ ] 백그라운드 게이트(반복 5×2, 관련 12모듈 LF·CRLF, 신규 LF·CRLF, 정적) → §9 표 채우기 → response.md·report.md
- [x] 게이트를 마쳤다.
  - 반복: 정상 5/5 PASS, attempt1b 5/5 FAIL
  - 관련 12모듈: LF·CRLF 2518
  - 빠졌던 test_local_server_notice_ui: LF·CRLF 72
  - 신규 모듈: LF·CRLF 277
  - 정적 3종: PASS
- [x] 사례 문서 §9를 채웠다(`1bfcfb97…`). C-G2 예외는 §2.1 표 아래 문단에 두었다.
- [x] response.md, report.md(첫 줄 REVIEW_READY)를 썼다. 끝났고, root 재확인을 기다린다.
