# 체크포인트: G11b-LIVE-TICK-DEFENSE(rcy-claude-p9, w5:p9, root 배정 r32)

## 배정

- X-1(S1)의 보조 방어 단위이고, 작성자는 p9다. 주 수정 X1-TICK-FIX(p8, pB 검토 중)와 파일이 겹치지 않아야 한다.
- 요구:
  - `DesktopAI._live_tick`이 `get_session`에서 ValidationError(DELETION_HISTORY_UNAVAILABLE)·StateConflict 등을 받으면, 이번 tick의 임시 전사를 보류하고 예외를 밖으로 내지 않는다.
  - AI 패널에 '삭제 이력 확인 불가 · 임시 전사 보류'를 같은 상태에서 한 번만 알린다.
  - `DesktopAI.tick`의 다른 구간과 독립되게 한다.
- 파일: `src/recoryn/ui/ai_bridge.py`, 시험 모듈(tests/ui), 사례 문서 절. BASE는 main ddbb909다.
- 순서:
  1. 경우의 수를 먼저 쓴다.
  2. `build/x1-live-tick/test_x1_live_tick.py`의 R-S 계열을 ai_bridge 단독 관점으로 바꾼 행을 둔다.
  3. X1 없이도 `_live_tick` 예외가 0인지 확인한다.
- 바꾸지 않는 것: 녹음·저장 경로, 실제 STT 호출.
- 산출: `build/g11b-live-tick-defense/`(case-space.md, candidate, report.md 첫 줄 REVIEW_READY)
- 공통:
  - 하위 에이전트는 Agent 도구로만 쓴다.
  - L34와 동시 시험 2개 이하를 지킨다. 무거운 실행은 HEAVY 요청으로 한다.
  - 지정 산출 외 쓰기, Git 쓰기, 자동 메모리 쓰기를 하지 않는다. 한국어로 쓴다.

## 진행

- [ ] 근거 읽기
- [x] 근거를 읽었다(x1 report §5-2, severity-decision, g-p12c eval X-1, GS-P01 GD-18·C-R8). X1 후보 3파일과 겹침은 0이다.
- [x] case-space.md를 봉인했다(`dc909557…`, 2026-12-23T03:09:29Z, 후보 없음). 23행: LA 10, LN 4, LI 3, RS 6.
- [x] 후보 ai_bridge.py를 만들었다(`1327f9e2…`, `work/apply_candidate.py`, +37/−2, ruff 통과).
- [x] 시험 모듈을 썼다. 후보 23/23, BASE 19 FAIL / 4 PASS(설계와 같음). LA-08 전제는 `_live_jobs`에 이전 job id를 기록하는 방식으로 바꿨다.
- [x] 변이 10개(`work/make_mutants.py`), HEAVY 요청서(`heavy-request.md`), 실행기(`work/run_heavy.py`)를 준비했다.
- [ ] 게이트(반복 3, CRLF, BASE CRLF, 관련 22모듈 LF·CRLF, 정적)를 재실행 중이다. 첫 실행은 cwd 문제로 아무것도 돌지 않았다.
- [ ] 문서 절(`work/doc_section.md`)을 g11 문서 끝에 붙이고 게이트 결과를 채운다 → report.md
- [x] 게이트를 마쳤다.
  - 신규 23행: 후보 LF 3회·CRLF 1회 23/23, BASE LF·CRLF 같은 19 FAIL
  - 관련 22모듈: LF·CRLF 4541/4541
  - 정적 3종: PASS
- [x] 문서 절을 g11 문서 끝에 붙였다(`e274e804…`). report.md를 썼다(첫 줄 REVIEW_READY, HEAVY 승인 대기 명시).
- 다음: HEAVY 승인이 오면 `work/run_heavy.py`를 돌리고 report §2를 갱신한다. 그동안 GS-P03 r3를 쓴다(문서만, 시험 0).
- [x] 새 main 9b7ad0a 재확인(부록 `recheck-9b7ad0a.md`): 신규 LF·CRLF 23/23, BASE 같은 19 FAIL, 관련 23모듈 LF·CRLF 4564/4564. report.md는 바꾸지 않았다. run_tests.py는 report hash로 되돌렸다.
