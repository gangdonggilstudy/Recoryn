**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 0. GPB-R2-01 CLOSED.**
- r3 → r3c는 사례 문서 6줄만 바뀌었다(`diff` 6/6).
- GPB-R2-01의 두 문장(§7 Q1S, §3 X5)이 시험 원문과 맞게 고쳐졌다.
- 시험·제품 bytes는 r3와 같다.

GS-P01b r3c 문서 확인이다(root 배정 r46 (2)).
- **검토자:** rcy-claude-pb(w5:pB). 작성자 rcy-claude-p8이 아니고, GPB-R2-01을 낸 root 재확인 R2의 검토자도 아니다.
- **방법:** 읽기·`diff`·hash만 했다. 시험 실행과 하위 에이전트는 0이다. 자기 최종 승인은 0이다.

## 1. 대상과 bytes

| 파일 | sha256 | 결과 |
|---|---|---|
| `r3c/report.md` | `a2eb382e…` | REVIEW_READY |
| r3 사례 문서(`r3/case-space.md` = `r3/candidate/docs/…`) | `07117f9c…`, 83089 B, 301줄 | 원본 |
| r3c 사례 문서(`r3c/case-space.md` = `r3c/candidate/docs/testing/gs-p01b-safe-reads-cases.md`) | **`b5c14216…`**, 83300 B, 301줄, CR 0 | 보고 기재와 같음 |
| `r3c/case-space.diff` / `.wdiff` | `9e2357d8…` / `1ecc6b59…` | 보고 기재와 같음 |
| 편집기 `work/r3c_edits.py` | `dcb14cfb…` | 보고 기재와 같음 |
| 제품 `r3/candidate/src/recoryn/ui/main.py` | `89feac97…` | r3 그대로다. r3c에는 제품 사본이 없다 |
| 시험 `test_gsp01b_safe_reads_ui.py` / `test_track_health_ui.py` | `cc50dae2…` / `7517453b…` | r3 그대로다. r3c에는 시험 사본이 없다 |

r3c 폴더의 파일은 문서 1개, diff 2개, case-space, report뿐이다(`find`). 그래서 시험·제품은 r3 산출을 그대로 쓴다.

## 2. 줄 diff(r3 → r3c, 내 `diff` 실행)

바뀐 줄은 `79c79`, `161,164c161,164`, `268c268`의 6줄이다. 줄 수는 301로 같다.

| 줄 | 변경 | 근거 대조 |
|---|---|---|
| **268 (a) §7 Q1S** | "Q1S는 주입으로 바꿨다(§2). 실제 세션 데이터 손상 형은 확인하지 않았다." → "Q1S는 r3에서 실제 손상 형(FINALIZED 세션의 `chunks.descriptor` = `{`)으로 바꿨다(§2)." | 시험 1459~1476행: FINALIZED 세션의 chunk descriptor 행을 `UPDATE chunks SET descriptor='{'`로 손상시킨다. root R2 표(50행)의 서술과도 같다 |
| **79 (b) §3 X5** | "R4·R6 주입 지점의 `ContentStore` 읽기에서 …" → "`ValidationError("CONTENT_REVISION_INTEGRITY")`. R4는 호출 지점(`ai_bridge.selection` wrapper, r3b)에서 낸다. R6은 X1 대응 행(`ai_bridge.tick`)이다" | 시험 107행 X5 정의, 937~951행: R4는 slot의 `ai_bridge.selection(B)` 호출이 1회 실패한다. 시험 4행과 문서 61·68행: C-R4 27행(T1-R6·XO·R7)은 X1 대응표로 옮겼다 |
| **161~164 §5 R4-X1·X2·X5·X7** | "details 기대 미정: r1 C-R2는 SAFE…이나 AP-1에서는 worker 읽기가 성공할 수 있음(rows.md §6 U1)" → "details == SAFE(§2 U1 확정: …), B의 worker 선택 읽기 0도 단언" | 시험 965행 `expect.equal("details (U1)", …, SAFE)`, 969행 `expect.equal("selection reads submitted for B (U1)", worker, [])`. 시험이 이미 단언하던 내용을 문서가 따라온 것이다 |

- GPB-R2-01의 권고 (a)와 (b)가 그대로 반영됐다. root R2가 "참고, 발견 아님"으로 둔 §5 R4 "details 기대 미정" 문구도 함께 정리됐다.
- 행 ID 줄은 바뀌지 않았다. 변경 줄 161~164는 행 내용 칸만 바뀌었고 ID 칸은 같다.

## 3. 관찰

- 보고가 밝힌 대로, r3 문서 생성기(`work/make_cases_r3.py` 등)를 다시 돌리면 r3c 편집을 다시 적용해야 한다. 공개 때 문서를 다시 생성한다면 `r3c_edits.py`를 함께 쓴다.
- 결합 관련(이 단위 범위 밖): 내 G-P12c 검토 R1(`build/g-p12c/review-pb-r1/report.md` `f1d1c867…`, GP12C-PB-01)은 r3 tree 위에 G-P12c를 얹을 때 결합 상태가 다르다고 지적했다. root는 decisions-r3로 정했다. 이 문서 변경과는 무관하다.

## 4. 쓰기 범위

- 이 파일 하나만 썼다.
- C: TEMP 임시 diff 1개는 지웠다.
- Git, 공유 src/tests/docs, 작성자 산출, 배정표, 자동 메모리에는 쓰지 않았다.
