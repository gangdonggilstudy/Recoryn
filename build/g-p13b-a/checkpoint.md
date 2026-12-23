# G-P13b-a checkpoint (rcy-claude-p9, root 배정 r60)

- 범위: 계약 G-P13b r2 단위 a(A 21행, 필수 변이 19), 판정 decisions-r1·r2(R2-01, O-1, O-5 포함)
- BASE: main 8e4e533(e76cf56 이후 ui/main.py만 바뀜, 대상 파일 bytes 동일)
- 파일: models/_artifact_io.py, ui/models.py(refresh_cleanup), tests/unit/test_manual_models.py, tests/ui/test_manual_model_ui.py, docs/testing/g13-manual-model-cases.md. ai_bridge.py 불변
- 산출: build/g-p13b-a/(case-space.md, candidate, report.md 첫 줄 REVIEW_READY, heavy-request.md)

## 진행
- [x] BASE 확인, 검토 r2 R2-01·R2-03·O-1~O-5 읽음
- [x] case-space.md 봉인(c1c7718356b0326d…, 후보 0)
- [x] 봉인 뒤 정정 1건(보고서·사례 문서에 기록): R2-03 Whisper 8 = 필수 3 + 선택 최대 2 + license 최대 3(봉인본은 '선택 3 + license 2'로 적음, 합계·결론 같음)
- [x] 제품 후보(_artifact_io.py 332b1d30…, ui/models.py 5687c894…), 시험 21행(unit 19, ui 2), 변이 21(필수 19 + 선택 2)
- [x] 게이트: 두 모듈 LF·CRLF 1171/1171, 관련 4모듈 LF·CRLF 598/598, tree 안 ruff·mypy(100파일) PASS, MY8 배선 확인 KILLED(A-01·A-02)
- [x] heavy-request.md(변이 묶음 약 8분 + CI core 전체 CRLF·coverage 약 40분). 승인 대기 — 그동안 시험 0
- [x] 사례 문서 후보: 문서 BASE compose(483be12a…, d·c-i 포함) + §G-P13b-a(게이트·변이 결과, Whisper 수 정정)
- [x] HEAVY A 승인(root). 시작 2026-12-23T07:43:42Z, L34 RAM 11.2 GB / commit 6.4 GB. 실행 중 다른 시험 0
  - HEAVY A 끝 2026-12-23T07:52:43Z
- [x] HEAVY A 결과: 필수 19/19 KILLED(계약 검출 행), MLA-19 KILLED, MLA-10b SURVIVED(O-3). gate 167ceb5의 4파일 = 후보(읽기 대조)
- [x] report.md(첫 줄 REVIEW_READY). CI core 전체는 root 원격 CI 대기
