ACCEPTABLE — G-P13B-D·C-I-PUBLISH-DOCS-R1(두 후보). 각 절·제품·시험 bytes가 원 후보와 같고, 실린 R1 원문(내 검토 2건)도 바이트 그대로이며, 변경 파일·trailer 0이 맞다. 서술 정밀도 S3 2건(d 후보, 공개 전 정정 권장, 차단 아님). c-i 후보는 발견 0

# G-P13b-d·c-i 공개 문서 확인 R1(rcy-claude-p8, root r64)

- **역할:** rcy-claude-p8은 두 단위(작성 p9)의 작성자가 아니다. 실린 R1 검토 2건은 내가 썼다. 그래서 이 확인은 **실린 원문이 내 원 파일과 바이트가 같은지**와 머리말·commit의 사실만 본다. 내 R1의 결론을 다시 판정하지 않는다. 최종 판정과 공개는 root가 한다(D06 예외).
- **방법:** Git 읽기와 bytes 대조만 했다. 시험은 실행하지 않았다.

| 후보 | commit | parent | branch |
|---|---|---|---|
| d | `e010f0a9223eb0efc3245dc7f3629a3053d7ba21`, tree `3786dc0c…` | G11b `8a11ecf` | — |
| c-i | `8879446ed2dd1ca5a16f68576810d9f4f96f3a49`, tree `323fe97f…` | d `e010f0a` | `task/g-p13b-ci-publish` |

## 1. 각 절과 원 후보의 바이트 일치

- parent `8a11ecf`의 `g13-manual-model-cases.md`는 e76cf56과 bytes가 같다(두 후보의 기준 HEAD).

| 대조 | 결과 |
|---|---|
| d commit 사례 문서 = d 후보 `candidate/docs/testing/…`(`c23482a7…`) | 같음 |
| d commit 사례 문서 = parent 문서 + `build/g-p13b-d/work/section.md` | 같음 |
| c-i commit 사례 문서(`483be12a…`) = parent 문서 + §d 절 + §c-i 절(`build/g-p13b-ci/work/section.md`) | **같음**. d commit 문서가 접두사이고, 꼬리가 c-i 절과 바이트가 같다 |
| d `src/recoryn/models/artifacts.py` = d 후보(`fba63e52…`) | 같음 |
| c-i `tests/unit/test_g13b_guard_identity.py` = c-i 후보(`f3522d45…`) | 같음 |
| CR | 다섯 blob 모두 0 |

- c-i 절의 원 후보는 HEAD 문서 위에서 만들어졌다. root가 d 절 뒤에 이어 붙였고, 절 bytes는 바뀌지 않았다(머리말 7행 서술과 맞음).

## 2. 실린 R1 원문

| 리뷰 문서 | 실린 원문 | 머리말 raw SHA256 | 위치 |
|---|---|---|---|
| `docs/reviews/g-p13b-d-review.md`(d commit, 7,932 B, CR 0) | `build/g-p13b-d/review-p8-r1.md` | `da35e5a8…`(내 원 파일과 같음) | `## 검토 R1 원문\n\n` 바로 뒤 byte 1954부터 **바이트 동일**이고, 문서 끝과 원문 끝이 같다 |
| `docs/reviews/g-p13b-ci-review.md`(c-i commit, 6,893 B, CR 0) | `build/g-p13b-ci/review-p8-r1.md` | `25d92043…`(같음) | byte 1873부터 **바이트 동일**이고, 문서 끝과 같다 |

- 머리말의 나머지 hash는 실측과 같다.
  - 작성자 보고 `7607dda3…`·`2f3642ac…`
  - 계약 `ea769387…`, 판정 `afd89e5d…`
  - 공개 파일 d `fba63e52…`·`c23482a7…`, c-i `f3522d45…`·`483be12a…`

## 3. 변경 파일

| 후보 | parent 대비 | 판정 |
|---|---|---|
| d | `A docs/reviews/g-p13b-d-review.md`(+80), `M docs/testing/g13-manual-model-cases.md`(+25/−0), `M src/recoryn/models/artifacts.py`(+3/−3) | 3파일. 제품 변경은 주석 3줄뿐이다(내 R1의 무동작 재현 대상과 같은 bytes) |
| c-i | `A docs/reviews/g-p13b-ci-review.md`(+83), `M docs/testing/g13-manual-model-cases.md`(+32/−0), `A tests/unit/test_g13b_guard_identity.py`(+103) | 3파일. 제품 변경 0 |

## 4. commit 메시지와 trailer

- **trailer:** 두 commit 모두 `%(trailers)`가 빈 줄 하나이고, `git interpret-trailers --parse`는 0줄이다. CR 0, 귀속 문구(Co-authored·Signed-off·Generated with·Claude·Anthropic) 0이다. 각 메시지는 `publish/message.txt`와 같다(끝 줄바꿈만 다름).
- **c-i 메시지:** 사실과 맞다. 대조한 서술은 다음과 같다.
  - 첫 파일 guard 직전에 bundle을 바꾸는 2행(bundle 밖 hardlink alias, junction 교체)
  - 둘 다 guard identity 검사가 거부함
  - 제품 변경 0
  - 사례·검토 문서 경로
- **d 메시지:** 아래 S3-1 한 문장 말고는 맞다. "The comment stays on the same three lines and the module's syntax tree is unchanged"는 맞고, 검토 문서 경로도 맞다.

## 5. 발견(d 후보, 서술 정밀도, 둘 다 S3, 공개 차단 아님)

### S3-1 d commit 메시지가 거부가 사라진 것처럼 읽힌다

- **현재:**
  - "The case document and the artifacts module comment said a model folder holding both vocabulary forms is ambiguous and refused. Correct both: either form is optional, and with both the runtime uses one of them."
- **사실:**
  - 동작은 바뀌지 않았다. 두 파일이 다 있으면 여전히 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다.
  - 정정한 것은 거부의 **근거**다. SDK 요구가 아니라 G13 정책이며, CTranslate2는 json을 쓰고 txt를 무시한다(사례 문서 §G-P13b-d §1, 새 주석).
  - 지금 문장은 "refused"가 틀렸던 것처럼, 또 "one of them"으로 어느 쪽인지 흐리게 읽힌다.
- **제안:**
  - "…said a folder holding both vocabulary forms is ambiguous, as if the SDK required one. Correct the reason: either form is optional and, with both, CTranslate2 uses vocabulary.json and ignores vocabulary.txt; G13 still refuses both by policy so an unused file never enters the digest. Behavior is unchanged."
  - 또는 이와 같은 뜻의 짧은 문장

### S3-2 d 리뷰 문서 머리말의 "D13 A 조건 네 가지" 목록

- **현재:** 3행 "판정 D13 A의 조건은 네 가지"이고, 4-7행 목록은 다음과 같다.
  - 줄 수 유지
  - `#` 줄
  - ast·bytecode·token
  - 사례 문서 append-only
- **판정 원문:** `decisions-r2.json` D13의 조건은 다음 넷이다.
  - lines 37-39 count 유지
  - `ast.dump` 동일
  - diff는 주석 줄뿐
  - 유형 표기("policy/design docs + one src comment file")
- **차이:** 목록의 넷째(사례 문서 append-only)는 계약 §3.4의 요구이고 D13 조건이 아니다. D13의 넷째(유형 표기)는 8행에 따로 있다. bytecode·token은 작성자와 검토자가 더한 보강이다.
- **제안:** "판정 D13 A의 조건(줄 수 유지, `ast.dump` 동일, diff는 `#` 줄뿐, 유형 표기)과 계약 §3.4의 append-only를 작성자와 검토자가 독립 재현했다"처럼 출처를 나눈다.

## 6. 관찰(발견 아님)

- **공개 순서:** 두 후보는 G11b(`8a11ecf`) 위에 쌓였다. 지금 로컬 `main`은 e76cf56이므로 G-P12c → GS-P03b → G11b → d → c-i 순서로 공개돼야 한다.
- **시험 실행 범위:** c-i 머리말의 "HEAD에서 LF·CRLF 모두 PASS"는 e76cf56 위 실행(작성자와 내 R1)이다. 공개 stack(G11b·d 포함)에서는 다시 돌리지 않았다. 두 변경(ai_bridge·주석)은 c-i 시험이 쓰는 `models/_artifact_io.py`·`artifacts.py`의 동작을 바꾸지 않는다(d는 주석만).

## 미검증

- 시험 미실행(배정 범위). remote와 push 상태 미확인(Git 쓰기·네트워크 0).
- 쓰기는 이 파일과 scratchpad 임시 파일(지움)뿐이다.
