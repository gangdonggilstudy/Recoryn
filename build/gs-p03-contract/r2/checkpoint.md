# 체크포인트: GS-P03-CONTRACT-R2(rcy-claude-p9, w5:p9, root 배정 r29)

## 배정

- pB r1 초안(`build/gs-p03-contract/`, report `4a77698d…`)을 이어받는다. 작성자는 pB(r1)와 p9(r2)다.
- root 판정: `decisions-r1.json`(GD-P03-01 A, GD-P03-11 3단위 a·b·c, 나머지 권고 채택, fix_in_r2 4묶음). 평가 근거는 `root-eval/eval.md`다.
- 미추적 `docs/testing/g10-export-split-cases.md`는 읽기만 한다.
- 산출: `r2/`(contract.md, cases.md, response.md, report.md 첫 줄 DRAFT_READY). 단위 a·b·c별로 절을 나눈다.
- 공통: 하위 에이전트는 Agent 도구로만, L34, 동시 시험 2개 이하. 지정 산출 외 쓰기, Git 쓰기, 자동 메모리 쓰기를 하지 않는다. 한국어로 쓰고, 자기 최종 승인은 하지 않는다.

## 진행

- [x] 입력 목록 확인(2026-12-23, KST 11:2x)
- [x] 입력 정독: decisions-r1.json, root-eval/eval.md(F1~F6, GD 판정, §3 분모·변이), r1 contract-draft·cases-draft·report
- [x] HEAD 확인: main 여전히 ddbb909. src·tests 변경 0이라 r1 행 번호를 그대로 쓴다.
- [x] F1~F6를 원문으로 확인했다(모두 맞음).
  - F1 g09:387-388
  - F2 store.py:1077-1078·1084-1085, test_content.py:108-122
  - F3 test_cli_pending_deletions.py:30-41
  - F4 test_app_service.py:249-252
  - F5 _artifact_io.py:56
  - F6 ai_bridge.py:385-420
- [x] 새로 확인한 사실
  - sqlite3.Error의 `__name__`은 "Error"다(CE 손 표).
  - `content.py:942`는 클릭 때 revision이 None이면 return한다.
  - `content.py:954`는 dialog 뒤 None이면 TypeError를 낸다 [추론]. `show_transcript(None)`은 `:624`다.
  - simulate의 첫 Library 쓰기는 `RecordingService.__init__`의 `create_session`(recording.py:112)이다.
  - `tests/ui/conftest.py:30`이 LOCALAPPDATA를 TEMP로 바꾼다.
  - StateConflict·ValidationError는 ValueError의 하위다.
- [ ] contract.md / cases.md / response.md / report.md
- [x] contract.md 초안을 썼다. 단위 a·b·c별 절과 새 결정 GD-P03-10a·10b·13이 들어 있다. 행 번호 4곳을 원문 대조로 고쳤다.
- [x] cases.md 초안을 썼다: a 52 / b 52 / c 8 = 112. `work/case_ids.py` → `case-ids.json` `a4e9f85c…`로 유일성·산술을 확인했다.
- [x] response.md 초안을 썼다(R-01~R-12, N-01~N-07, 남은 결정 6).
- [ ] 사실 대조 하위 에이전트 1개(Agent 도구, 읽기 전용, 쓰기는 `work/factcheck.md`만). 시작 때 RAM 10.2·커밋 6.1 GB였다. 결과를 내가 원문으로 다시 확인한 뒤 반영한다.
- [ ] report.md(첫 줄 DRAFT_READY)
- [x] 사실 대조 결과(OK 95 / LINE 6 / WRONG 0)를 원문으로 다시 확인했다. LINE 6건과 부수 관찰 O1(write_manifest가 manifest.json·DB를 다시 씀 → C-B4·RE-01은 원본 미디어만)·O2를 반영했다. 하위 에이전트의 쓰기 범위가 지켜졌음을 확인했다.
- [x] report.md를 썼다(첫 줄 DRAFT_READY). 끝났고, root 판정과 비작성자 검토를 기다린다.

## 멈춤(root r30, 우선순위 변경)

- 2026-12-23 KST 12시 무렵 멈췄다. 이 단위는 이미 끝난 상태다(report.md DRAFT_READY `42d1c59e…`). 진행 중이던 쓰기와 실행은 0이다.
- 다시 시작할 때: root 판정(GD-P03-10a·10b·13, R-08, c 자리, DEF-P03-1)과 비작성자 검토를 받은 뒤 r3에서 반영한다.
