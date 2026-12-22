ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. TG-01·TG-02는 RECHECKED → CLOSED다. `fb6c500`은 `0174143` 대비 검토 문서 2줄만 다르고, 그 밖의 변경은 0이다.

# TEST-G16S-AUDIT-01-PUBLISH-DOCS-R2 재확인(p8)

- 대상: 새 공개 후보 `fb6c500b7e314ba69c5c583af98741c73f3930ba`(parent `cf1e561f…`, tree `ed86588eee37c96f7efd8c198019ae9ea56ff7cc`). 로컬 브랜치 `task/test-g16s-audit-01-publish-r2`가 이 commit을 가리킨다. 원격과 CI는 네트워크 금지라 확인하지 않았다.
- 검토자 rcy-claude-p8(w5:p8). r1(`docs-review-p8-r1.md`)과 같은 검토자이고 수정자는 root다. D06 예외: 같은 모델이며 인간 전문가나 실장비 검증을 대체하지 않는다.
- 방법: git 읽기(`cat-file`, `log`, `diff --word-diff`, `show`, `interpret-trailers --parse`, `rev-parse`)만 썼다. 시험 실행 0, 하위 에이전트 0.

## 1. 0174143 대비 차이

| 항목 | 결과 |
|---|---|
| 바뀐 파일 | `docs/reviews/test-g16s-audit-01-review.md` 1개, +2/−2줄(머리말 3행과 10행) |
| 시험 | blob `910a06e04819f207…`(41108 B)로 r1과 같다 |
| 사례 문서 | blob `c80c0f733919aea5…`(46217 B)로 r1과 같다 |
| 검토 문서 | `c391a82145a0658e…`(26229 B). 배정문의 `c391a821…`·26229 B와 같다 |
| cf1e561 대비 범위 | 여전히 정확히 3파일(A review, M g16 cases, M test), 모드 100644 |
| commit 메시지 | `0174143`과 byte 같다(TG 수정은 메시지에 영향 없음). trailer parse 빈 결과, 귀속 문구 0, gpgsig 없음 |
| author/committer | `gangdonggil <gangdonggil@gmail.com>` 2026-12-23 00:29:28 +0900 |
| R1·R2 원문 | `f681a052…`가 offset 2904에서 1회, `959f2a67…`가 offset 22465에서 1회 byte 그대로 있다. 머리말이 146 B 늘어 offset만 바뀌었다. CR 0, 끝 LF |

## 2. 발견 재확인

| ID | r1 지적 | 수정 내용(word diff) | 재확인 |
|---|---|---|---|
| TG-01 | 오류를 모두 StateConflict라고 일반화 | "오류는 **주로** `StateConflict: DELETION_HISTORY_UNAVAILABLE`이었다(R14 17건 모두, R15 5건 중 4건). R15의 G16-S-176 1건은 그 귀결인 상태 단언 실패(`'BLOCKED' == 'QUEUED'`)였다." | r1에서 직접 집계한 junit(R14 17/17 StateConflict, R15 S-176 AssertionError, S-177~180 StateConflict)과 맞다. "그 귀결"은 작성자 root의 원인 분류(R15 보고 "R14의 17 FAIL과 R15의 5 FAIL은 같은 원인")와 일치하는 해석 표현이다. **CLOSED** |
| TG-02 | READY 단언이 조건부로 읽힘 | "감사가 시작됐으면 응답 전달까지 **기다리고, 행마다** `deletion_history_status()`가 READY임을 단언한다." | 시험 code(`SEnv.audit()`의 무조건 assert)와 §10.4 문구와 맞다. **CLOSED** |

## 3. 남은 관찰(r1 §3, 발견 아님)

r1의 관찰은 그대로 유효하다. 상태 변화는 없다.
- 시험 docstring의 과장 문구: 후속 단위에서 정정을 권한다.
- QA tree와 commit tree의 차이(문서만 다르다): QA-R2를 대신할 근거를 root가 기록해 두기를 권한다.
- 배정표 행을 나중 문서 commit에 넣는다는 조건 3개.

main 반영 전에는 이 SHA의 CI 성공을 확인해야 한다(push-units). 이 재확인은 최종 승인이 아니며 종결은 root가 한다.
