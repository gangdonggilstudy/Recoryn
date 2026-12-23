# 체크포인트: GS-P03b 구현(rcy-claude-p9, w5:p9, root 배정 r46)

## 배정

- 시험만 바꾸고 제품 변경은 0이다. 기준은 계약 r4(`build/gs-p03-contract/r4/`) 단위 b 52행과 판정 `decisions-r5.json`이다. 재확인 `r4-review-root/report.md` §5에 따라 바로 착수한다.
- BASE는 main e76cf56이다. 행 번호를 이 HEAD로 다시 고정한다(main.py는 +26행).
- 파일·층은 계약 §5를 따른다: e2e 49, tests/ui 3. tests/ui는 HOME·USERPROFILE patch와 격리를 쓴다.
- 순서:
  1. 경우의 수를 먼저 봉인한다.
  2. 필수 변이 MB-01·02·04·05·07을 실행한다.
  3. HEAD에서 52행 모두 PASS여야 한다.
- G-P09b 착수 전에 공개할 단위다.
- 산출: `build/gs-p03b/`(case-space.md, candidate, report.md 첫 줄 REVIEW_READY)
- 공통: 하위 에이전트는 Agent 도구로만 쓴다. L34와 동시 시험 2개 이하를 지킨다. 무거운 실행은 HEAVY 요청으로 한다. 지정 산출 외 쓰기를 하지 않는다.

## 진행
- [x] case-space.md를 봉인했다(6a22b83f…, 후보 없음).
- [x] 시험 2파일을 썼다(e2e 49, ui 3). ruff check·format 통과(후보 위치 기준, tree 안 확인은 게이트에서 한다).
- [x] 실행기(`work/run_tests.py`, BASE e76cf56)와 정적 검사기(`work/run_static.py`)를 만들었다.
- [x] dev: HEAD LF 52/52(5.1초). 수집 ID가 계약 r4 b 52개와 같고 skip은 0이다.
- [x] 필수 변이 5개를 만들었다(`work/make_mutants.py`, HEAD cli.py `67e538bb…`).
- [ ] 게이트 백그라운드 실행 중: HEAD LF·CRLF, MB×5, 관련 6모듈 LF, tree 안 정적
- [x] 사례 문서 초안은 `work/doc_draft.md`에 있다. 게이트 뒤 후보로 옮긴다.
- [x] 1차 게이트(`runs-v1/`): HEAD LF·CRLF 52/52, MB×5 KILLED, 관련 6모듈 110/110. tree 안 ruff check는 I001 1건이었다. 원인은 후보 위치의 ruff가 `tests.e2e`를 다르게 분류한 것이다. tree 기준 순서로 고쳤고, tree 안 정적 검사가 PASS다.
- [ ] 최종 bytes로 게이트 재실행 중(LF·CRLF, MB×5, 관련 LF·CRLF)
- [x] 최종 게이트: HEAD LF·CRLF 52/52, MB×5 KILLED, 관련 6모듈 LF·CRLF 110/110, tree 안 ruff PASS
- [x] 사례 문서를 후보에 넣었다(`work/doc_draft.md` + `work/gate_results.md`).
- [x] report.md를 썼다(첫 줄 REVIEW_READY). 끝났다.
