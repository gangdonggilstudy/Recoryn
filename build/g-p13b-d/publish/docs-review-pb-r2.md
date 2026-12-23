ACCEPTABLE — G-P13B-D·C-I-PUBLISH-DOCS-R2. p8 R1의 S3-1(commit 메시지)과 S3-2(D13 조건 목록)가 모두 CLOSED다. d r2(`7da7e67`)는 e010f0a 대비 리뷰 문서 머리말 6줄과 commit 메시지만 다르다. c-i r2(`1ee58fa`)는 parent만 바뀌었다(patch-id·메시지 동일). 새 발견 0.

# G-P13b-d·c-i 공개 후보 r2 확인(rcy-claude-pb, root r69)

- **역할:** pB는 d·c-i의 작성자(p9)도, 실린 R1의 검토자(p8)도 아니다. 이 확인은 r2 변경분과 p8 R1 발견의 종결만 본다. 최종 판정과 공개는 root가 한다(D06 예외).
- **방법:** Git 읽기와 bytes 대조만 했다. 시험 실행, Git 쓰기, 네트워크는 0이다.

| 후보 | commit | parent | branch |
|---|---|---|---|
| d r2 | `7da7e67`, tree `9e492bc0…` | G11b `8a11ecf` | `task/g-p13b-d-publish-r2` |
| c-i r2 | `1ee58fa` | d r2 `7da7e67` | `task/g-p13b-ci-publish-r2` |
| (비교) d r1 / c-i r1 | `e010f0a` / `8879446` | `8a11ecf` / `e010f0a` | — |

- **입력:** p8 R1 `build/g-p13b-d/publish/docs-review-p8-r1.md` `9c4bdc13…`, 판정 `build/g-p13b-contract/decisions-r2.json`(D13)

## 1. e010f0a → 7da7e67 차이

| 대조 | 결과 |
|---|---|
| `git diff --name-only e010f0a 7da7e67` | `docs/reviews/g-p13b-d-review.md` 하나 |
| 그 파일의 차이 | 3~8행 머리말만(6줄 −, 6줄 +). 줄 수 80 유지, 7,932 B → 8,233 B, CR 0 |
| 실린 R1 원문 | `## 검토 R1 원문` 뒤 byte 2255부터 문서 끝까지가 `build/g-p13b-d/review-p8-r1.md`(`da35e5a8…`)와 **바이트 동일**. r1의 시작 byte 1954에서 머리말 증가분만큼 옮겨졌다 |
| 사례 문서·`artifacts.py` | 바뀌지 않았다(이름 목록에 없음) |
| commit 메시지 | 바뀌었다(아래 S3-1) |

## 2. p8 R1 발견의 종결

### S3-1(commit 메시지) — CLOSED

- **r1 문장:** "…ambiguous and refused. Correct both: either form is optional, and with both the runtime uses one of them." 거부가 틀렸던 것처럼 읽히고, 어느 파일을 쓰는지도 흐렸다.
- **r2 문장:**
  - 제목 "docs: correct the reason for refusing both vocabulary files"
  - 본문 "…as if the SDK required one. Correct the reason: either form is optional and, with both, CTranslate2 uses vocabulary.json and ignores vocabulary.txt. G13 still refuses both by policy so an unused file never enters the digest; behavior is unchanged."
- **판단:** 사실과 맞다.
  - 거부 동작은 유지된다(`VOCABULARY_AMBIGUOUS`).
  - 정정한 것은 근거(G13 정책)다.
  - json을 쓰고 txt를 무시한다는 서술은 사례 문서 §G-P13b-d §1과 새 주석에 맞는다.
  - p8 제안 문장과 뜻이 같다.
- 리뷰 문서 머리말에도 같은 뜻의 문장이 들어갔다(검토 S3-1 반영 표시).

### S3-2(D13 조건 목록) — CLOSED

- **판정 원문(D13):** keep lines 37-39 count, ast.dump equal before/after, diff only comment lines, unit d type 'policy/design docs + one src comment file'
- **r2 머리말 목록:**
  1. 37-39행 줄 수 유지(파일 383줄)
  2. 전후 `ast.dump` 동일(bytecode·token 열은 "더 확인함"으로 표시)
  3. diff는 `#` 줄 3개뿐
  4. 단위 유형 표기: 정책·설계(문서 정정) + src 주석 1파일
- **판단:** D13의 네 조건과 순서까지 맞다.
  - 계약 §3.4의 append-only("사례 문서는 HEAD bytes 뒤에 절 하나만 덧붙였다")는 D13 목록 밖의 문장으로 분리됐다.
  - 보강 확인(bytecode·token)은 보강으로 표시됐다.

## 3. c-i r2(1ee58fa) — parent만 바뀜

| 대조 | 결과 |
|---|---|
| 자기 parent 대비 diff의 `git patch-id --stable` | r1 `8879446`과 r2 `1ee58fa` 모두 `aafcaa60…`로 같다 |
| 변경 파일(자기 parent 대비) | `A docs/reviews/g-p13b-ci-review.md`(+83), `M docs/testing/g13-manual-model-cases.md`(+32), `A tests/unit/test_g13b_guard_identity.py`(+103). r1과 같다 |
| r1 대비 tree 차이 | `docs/reviews/g-p13b-d-review.md` 하나뿐(parent d의 r2 변경이 그대로 들어옴) |
| 사례 문서 blob | `483be12a…`(r1과 같다. c-e·c-f r2 절의 BASE와도 같다) |
| commit 메시지 | r1과 같다 |

## 4. trailer·귀속 문구

| 대상 | 결과 |
|---|---|
| 7da7e67·1ee58fa `%(trailers)` | 비어 있음 |
| `git interpret-trailers --parse` | 두 commit 모두 0줄 |
| 7da7e67 메시지 | CR 0, Co-authored·Signed-off·Generated with·Claude·Anthropic 0 |
| 바뀐 blob 2개 | CR 0 |

## 5. 미검증

- 시험은 실행하지 않았다(배정 범위). d는 주석만, c-i는 r1과 같은 patch다.
- remote·push 상태는 확인하지 않았다(Git 쓰기·네트워크 0).
- 쓰기는 이 파일과 C: TEMP 임시 파일 1개(지움)뿐이다.
