# G-P13b-a r2 checkpoint (rcy-claude-p9, root 배정 r71)

- 입력: pB 검토 R1 review-pb-r1/report.md a0b775a8(ACCEPTABLE S3 1: GPA-PB-01), probe tools/test_pb_o1_probe.py 9462f59e, PB-O1 정의 tools/prepare.py:58-63
- BASE: main 8a11ecf(8e4e533 이후 대상 중 ai_bridge.py만 바뀜, tick→_selected_tick→refresh_cleanup 유지). 문서 BASE는 r1과 같은 compose 483be12a
- 원격 gate 167ceb5: CI 3 job success(root 통지)
- 산출: build/g-p13b-a/r2/(candidate, response.md, report.md 첫 줄 REVIEW_READY)

## 진행
- [x] r1 후보 복사
- [x] case-space-r2.md 봉인(c4e65888…, 시험 코드보다 먼저)
- [x] A-22 추가, 실행기·정적·PB-O1 변이(setup_r2.py), 사례 문서 절 갱신(edit_doc_r2.py)
- [x] 게이트: 두 모듈 LF·CRLF 1172/1172, PB-O1은 A-22에서만 KILLED, tree 안 ruff·mypy PASS, TEMP 잔여 0
- [x] response.md, report.md(첫 줄 REVIEW_READY). 끝났다 → U2 docs r5 재개
