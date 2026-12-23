**REVIEW_READY — G-P13b c-e r2: 사례 문서 절 `§G-P13b-c-e`를 썼다(CE-R1-01). 문서 BASE(`483be12a…`, HEAD + d + c-i 절) 뒤에 덧붙였고 삭제는 0이다. 시험 bytes는 바꾸지 않았다(`da8635af…`). 자기 최종 승인 아님.**

# G-P13b c-e r2 보고(구현 작성자 rcy-claude-pb)

- **배정:** root 대기 입력(recheck-r12 다음)
- **판정:** `build/g-p13b-contract/decisions-r3.json` `c1d83b24…`(CE-R1-01/CF-R1-01)
- **검토 R1:** `../review-root-r1/report.md` `5eada4c6…`(ACCEPTABLE, S3 1)
- **문서 BASE:** `build/g-p13b-ci/publish/compose/g13-manual-model-cases.md` `483be12a…`(759줄)
- **하위 에이전트·시험 실행:** 0. 근거 줄은 `git show 8e4e533:`로 대조했다.
- **Git 쓰기:** 0

## 1. 산출(`build/g-p13b-ce/r2/`)

| 파일 | sha256 | 내용 |
|---|---|---|
| `section-c-e.md` | `a19ad63d…`(72줄) | 덧붙인 절 본문(빈 줄로 시작) |
| `g13-manual-model-cases.md` | `ed987067…`(831줄) | BASE + `§G-P13b-c-e`. 앞 759줄은 BASE와 byte가 같다 |
| `cases-section.diff` | `b6386046…` | BASE → 위 문서의 unified diff. `-` 줄 0, `+` 72줄 |

- **c-f r2와의 관계:** c-f r2 문서(`../../g-p13b-cf/r2/g13-manual-model-cases.md`)는 이 문서 뒤에 `§G-P13b-c-f`를 덧붙인 것이다. 공개 순서대로 쓰면 c-e 절 다음에 c-f 절이 온다.

## 2. 절 내용

- 상태·작성·근거를 적었다(계약 r2 C-c1, decisions-r1 R1-06·R1-11, decisions-r3).
- **§1 공백과 행:**
  - G13R-09 (e) 공백(fake 모달, 세 답 `Key_Return`, `processEvents`뿐)
  - Modals 함정을 피한 실제 모달 구동, fixture와 가짜 vault
  - 축 표(18 = 2 × 3 × 3), 공통 기대·답별 기대 손 literal
- **§2 결과:**
  - 작성자 LF·CRLF 19/19, 결합 회귀 1,618/1,618
  - 비작성자 독립 실행 4회 19/19
  - 변이 ME-1~ME4 표(작성자·검토 구분)와 효과만으로 검출되는지의 진단
  - ME3 span 재고정(`:772` → `:794`)
  - 공개 조건(G11b 뒤 HEAD 재확인)과 미검증

## 3. 확인한 것

- 문서 BASE의 sha가 `483be12a…`이고, 줄끝이 LF이며 마지막 줄바꿈이 있다.
- 조립한 문서가 BASE로 시작한다(삭제 0).
- 시험 docstring이 가리키는 "section G-P13b-c-e"가 절 제목 `## §G-P13b-c-e`와 맞는다.
- 인용 줄은 모두 HEAD 원문과 맞는다: `tests/ui/test_manual_model_ui.py:131-137`·`:272-273`·`:276`, `tests/ui/test_basis_a11y_ui.py:127`, `ui/models.py:731-737`·`:752`, `ui/main.py:794`
- 시험 후보 bytes는 그대로다: `candidate/tests/ui/test_g13b_real_modal_ui.py` `da8635af…`

## 4. 미검증·남은 것

- 공개 시점(G11b 뒤) HEAD에서 18행, 변이, span을 다시 확인해야 한다(decisions-r3 publish).
- a 절은 root가 나중에 조립한다(decisions-r3). 이 문서는 a 절이 없는 BASE 위에 있다.
- **쓰기 범위:** `build/g-p13b-ce/r2/`와 `checkpoint.md`뿐이다. 공유 docs/tests/src, 배정표, Git, 자동 메모리에는 쓰지 않았다.
