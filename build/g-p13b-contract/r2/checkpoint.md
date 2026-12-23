# G-P13b 계약 r2 checkpoint (rcy-claude-p9)

- 배정: root 대기 입력(GS-P03b 다음). 입력: `review-root-r1/report.md`(CHANGES_REQUESTED S2 2 / S3 11), `decisions-r1.json`
- 산출: `build/g-p13b-contract/r2/`(contract.md, cases.md, response.md, report.md 첫 줄 DRAFT_READY)
- 기준: main e76cf56

## 진행
- [x] 검토·판정 읽음. GS-P03b REVIEW_READY(5cda4b48…) 뒤 착수
- [x] e76cf56에서 (g) 경로(diarize·_decode·fake child 3곳·직접 호출 2곳), 수명 경로(_reserve·_sweep·_retire·acquire·release·close), (e)(f) span(models.py:731-737·:752, main.py:772, ai_bridge.py:834·:858·:1032, ai.py:381·:400, privacy.py:1186-1194)을 확인
- [x] contract.md, cases.md, response.md 초안
- [x] work/case_ids.py: 50행(a21 b7 c-e18 c-f2 c-i2), unit 28 / ui 22, 필수 변이 33(a19 b6 c8). §0·E 순서·a.4 경계·변이↔행 대조 PASS
- [ ] 인용 factcheck(읽기 전용 하위 에이전트 1개, L34 RAM 12.6 GB / commit 9.1 GB) 대기 → 반영 → report.md
- [x] factcheck: OK 144 / LINE 0 / WRONG 0 / UNVERIFIABLE 1. 인용 밖 지적 10건 반영(work/factcheck.md, factcheck-fixes.diff). ME-2 검출 행을 12행으로 맞춰 표 밖 예외 0
- [x] work/case_ids.py·make_report.py ruff PASS
- [x] report.md(첫 줄 DRAFT_READY) 생성. 끝났다
