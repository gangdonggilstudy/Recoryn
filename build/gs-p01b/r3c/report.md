REVIEW_READY: GS-P01b r3c(GPB-R2-01). 사례 문서만 6줄 고침, 새 hash `b5c14216128de48f6fb97d43d7590f2b8c179aab90d55a04e5d52075f3c57f53`. 시험·제품 bytes 불변. 자기 최종 승인 아님

# GS-P01b r3c 작성자 보고

- 작성자: rcy-claude-p8(w5:p8).
- 입력: root 비작성자 재확인 `build/gs-p01b/review-root-r2/report.md`(ACCEPTABLE, S3 1). 지적 GPB-R2-01: 사례 문서에 낡은 서술 두 줄.
- 원본: `r3/case-space.md` `07117f9cbeec60b9…`(94행).
- 산출: `r3c/case-space.md` = `r3c/candidate/docs/testing/gs-p01b-safe-reads-cases.md` `b5c14216128de48f…`(83300 B, 94행).
- 편집기는 `work/r3c_edits.py` `dcb14cfb…`다. 원본 hash를 단언하고, 치환마다 일치 횟수를 단언한다.
- diff는 줄 단위 `r3c/case-space.diff` `9e2357d8…`, 단어 단위 `r3c/case-space.wdiff` `1ecc6b59…`다.

## 바뀐 줄(numstat 6 / 6)

| 위치 | 전 | 후 |
|---|---|---|
| (a) §7 | `Q1S는 주입으로 바꿨다(§2). 실제 세션 데이터 손상 형은 확인하지 않았다.` | `Q1S는 r3에서 실제 손상 형(FINALIZED 세션의 chunks.descriptor = {)으로 바꿨다(§2).` |
| (b) §3 예외 X5 | `R4·R6 주입 지점의 ContentStore 읽기에서 ValidationError("CONTENT_REVISION_INTEGRITY")` | `ValidationError("CONTENT_REVISION_INTEGRITY")`. R4는 호출 지점(`ai_bridge.selection` wrapper, r3b)에서 낸다. R6은 X1 대응 행(`ai_bridge.tick`)이다 |
| (선택) §5 R4 4행(X1·X2·X5·X7) 손 기대 | `details 기대 미정: r1 C-R2는 SAFE(…)이나 AP-1에서는 worker 읽기가 성공할 수 있음(rows.md §6 U1);` | `details == SAFE(§2 U1 확정: 동기 호출 지점이 실패하면 그 세대의 비동기 선택 읽기를 제출하지 않는다. B의 worker 선택 읽기 0도 단언);` |

- §5 R4 행의 새 기대는 시험이 이미 단언하던 내용 그대로다. `expect.equal("details (U1)", …, SAFE)`와 `selection reads submitted for B (U1) == []`이고, 시험 bytes는 바꾸지 않았다.
- 행 ID 목록은 r3와 순서까지 같다(94 = 94).

## 불변 확인

| 파일 | sha256 | 비고 |
|---|---|---|
| 시험 `test_gsp01b_safe_reads_ui.py` | `cc50dae2…` | r3와 같음 |
| 시험 `test_track_health_ui.py` | `7517453b…` | r3와 같음 |
| 제품 main.py | `89feac97…` | r3와 같음 |

시험·제품이 그대로이므로 시험은 다시 돌리지 않았다. r3 결과와 root 재확인 결과(G-P12c 적용 tree 94/94 포함)가 그대로 유효하다.

## 참고·잔여

- r3 사례 문서는 생성기 `work/make_cases_r3.py`와 `work/r3_case_edits.py`로 만들었다. r3c는 그 결과에 `work/r3c_edits.py`를 덧붙여 적용한 것이다. 생성기를 다시 돌리면 r3c 편집도 다시 적용해야 한다.
- §3 읽기 지점 목록의 `R4 ai_bridge.selection→content.load(803)`는 코드 경로를 설명하는 줄이라 그대로 두었다. 주입 위치가 아니다.
- GS-P01b a11y HEAVY는 root 큐에서 돈다(결과 미수신).
