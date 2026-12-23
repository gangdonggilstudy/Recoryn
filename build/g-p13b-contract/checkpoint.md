# 체크포인트: G-P13b 계약 초안(rcy-claude-p9, w5:p9, root 배정 r39)

## 배정

- 범위:
  - G13R1-01(여유 공간 부족 시 대기 봉인 사본 release_idle)
  - G13R1-02(재사용 직전 사본 폴더 이름 목록 검사)
  - G13R1-03(생존 변이 MY8·MY1을 잡는 시험)
  - G13R1-04(문서 정정)
  - G13R-09 (e) 실제 모달 Esc·세션 변경, (f) T27 공개 경로, (g) 화자 응답 bundle digest 결속, (i) MX1 guard identity 변이 seam
- 제외: G13R-08(G-P09 인계), crash 뒤 TEMP 고아 정리(G-P14와 조율)
- 근거: assignments.md G13b 행(PLANNED), docs/reviews/g13-manual-model-review.md 153·236-237·245-251, build/d06-onboarding/next-wave-survey.md §6
- 할 일:
  - main 9b7ad0a에서 각 항목을 재감사한다.
  - 수정 파일을 확정한다. ai_bridge.py는 G11b와 같은 파일이므로 순서를 적는다.
  - 경우의 수(입력 분할, 분모, 독립 oracle, 필수 변이), 단위 분할(한 실패 계약씩), root 결정 목록을 낸다.
- 금지: 실제 모델 다운로드·실음성·유료 호출
- 산출: `build/g-p13b-contract/`(contract.md, cases.md, report.md 첫 줄 DRAFT_READY)
- 공통:
  - 하위 에이전트는 Agent 도구로만 쓴다(Workflow 금지).
  - L34와 동시 시험 2개 이하를 지킨다.
  - 지정 산출 외 쓰기, Git 쓰기, 자동 메모리 쓰기를 하지 않는다. 한국어로 쓴다.
- 부수: GS-P03 판정 r3을 받았다(119행 수용, c는 G-P09b 전 별도 공개, DEF-P03-1은 GS-P03b 뒤 별도 단위). G11b HEAVY는 큐에 있다. G11b 새 main(9b7ad0a) 재확인 실행이 백그라운드에서 돌고 있고, 결과는 부록 파일로 남긴다.

## 진행

- [ ] 근거 읽기
- [x] 근거를 읽었다.
  - assignments.md:534 G13b 행
  - g13 검토 153-163(G13R-09), 225-237(변이 표), 300-361(R5·R6·R7)
  - next-wave-survey §6(162-180)
  - g13 사례 문서 구조(702줄)
- [ ] 재감사 하위 에이전트 2개(Agent 도구, 읽기 전용, 시작 때 RAM 12.0·커밋 8.1 GB):
  - A: G13R1-01·02·03·(i), 쓰기는 `research/lifecycle-guard.md`만
  - B: (e)(f)(g)·G13R1-04, 쓰기는 `research/ui-response-docs.md`만
  - 결론은 내가 원문으로 다시 확인한다.
- [x] 재감사 결과 2개를 받아 원문으로 다시 확인했다. 8항목 모두 OPEN이다.
  - `_artifact_io.py:628-636·716-860·194-205·929`
  - `ui/models.py:770-777`, `ai_bridge.py:1355-1360`, `main.py:207-209`
  - `inference.py:120-124·271-279·298-305`
  - `diarization/backend.py:199-207`, `process.py:80-86·222-232`
  - 시험 `test_manual_model_ui.py:128-138·268-280`, `test_manual_models.py:966-986·1148-1154`, `test_model_bundle.py:644·1128`
  - 문서 `g13 cases:506·679`, `artifacts.py:37-39`, `test_basis_a11y_ui.py:118-130`
- [x] contract.md 초안을 썼다: 단위 a·b·c, 결정 D1~D12, 관찰 4개.
- [x] cases.md 초안을 썼다: a 12 / b 5 / c 16 = 33.

## 멈춤(root r40, 우선순위 변경, 2026-12-23)

- 멈춘 지점: contract.md·cases.md 초안을 쓴 뒤다. 아래 세 가지가 남았다.
  - `work/case_ids.py`(ID 산술)
  - 인용 사실 대조(하위 에이전트 1개 예정)
  - report.md(첫 줄 DRAFT_READY)
- 진행 중인 쓰기와 실행은 0이다.
- 다시 시작할 때: case_ids.py → 사실 대조 → report.md 순서로 한다.

## 재개(GS-P03 r4 DRAFT_READY `e9e64b0e…` 뒤)

- [x] `work/case_ids.py`: a 12 / b 5 / c 16 = 33(`90094129…`)
- [ ] 사실 대조 하위 에이전트 1개(Agent 도구, 읽기 전용, 쓰기는 `work/factcheck.md`만). 시작 때 RAM 14.7·커밋 11.0 GB였다.
- [ ] 대조 반영 → report.md(첫 줄 DRAFT_READY)
