**ACCEPTABLE(두 후보) — S0 0 / S1 0 / S2 0 / S3 0. X1PUB-PB-01 CLOSED.**
- X1 r2 c5055bd와 GS-P01b r2 8e4e533은 이전 후보(814c4c8, d4825ea) 대비 리뷰 문서 머리말만 바뀌었다.
- 실린 원문 bytes와 코드·시험·사례 문서 blob, commit 메시지는 그대로다.

X1-TICK-FIX·GS-P01b 공개 문서 재확인 R2다(root 배정 r50).
- **검토자:** rcy-claude-pb(w5:pB). 두 단위 작성자(p8)가 아니다.
- **자기 대조 부분:** 실린 원문 중 X1 R1·R2와 GS-P01b r3c는 내가 쓴 것이라 바이트 일치만 확인했다.
- **방법:** 읽기와 git 읽기만 했다. 시험·하위 에이전트는 0이다. 자기 최종 승인은 0이다.

## 1. 대상

| 후보 | commit | parent | ref |
|---|---|---|---|
| X1 r2 | `c5055bd51002a0b5eeeef7eb3f65cbd765cfe889`, tree `3916f4c2…` | `e76cf563…`(main) | `task/gs-p01-x1-tick-fix-publish-r2` |
| GS-P01b r2 | `8e4e533843b2192cd8ea23929fdb7eaf43b037a7`, tree `76f89c39…` | `c5055bd…`(X1 r2) | `task/gs-p01b-publish-r2` |

두 commit 모두 추가 header(gpgsig 등)가 0이다.

## 2. (2) 이전 후보 대비 diff

| 비교 | 결과 |
|---|---|
| X1 r2 vs 814c4c8 | `docs/reviews/gs-p01-x1-tick-fix-review.md` 1파일, +2/−1 |
| X1 r2 vs e76cf56 | 4파일(A 리뷰 문서·사례 문서·시험, M main.py). 814c4c8과 같은 집합이다 |
| GS-P01b r2 vs d4825ea | X1 리뷰 문서 +2/−1(parent X1 r2에서 이어받음, blob이 c5055bd의 것과 같음), GS-P01b 리뷰 문서 +1/−0. 그 밖은 0이다 |
| GS-P01b r2 vs X1 r2 | 5파일(A 리뷰 문서·사례 문서·새 시험, M main.py·track_health 시험). d4825ea의 814c4c8 대비 집합과 같다 |
| 코드·시험·사례 문서 blob | X1 3개는 c5055bd = 814c4c8, GS-P01b 4개는 8e4e533 = d4825ea(`git rev-parse` 일치) |
| commit 메시지 | c5055bd = 814c4c8, 8e4e533 = d4825ea(바이트 `cmp` 같음). 두 메시지 모두 trailer 0줄이다(`interpret-trailers --parse`) |

**리뷰 문서.**

| 문서 | 이전 → 새 | 머리말 길이 | 머리말 뒤 본문 | 실린 원문 |
|---|---|---|---|---|
| X1 `gs-p01-x1-tick-fix-review.md` | 27766 B → 27951 B, sha256 `f990d8d6…`(`publish/candidate`와 같음), CR 0 | 3980 → 4165 B | 이전과 바이트 동일 | R1 `48d05b1d…`, R2 `f79baf0a…` 각 1회 |
| GS-P01b `gs-p01b-safe-reads-review.md` | 34068 B → 34108 B, sha256 `5233815f…`(`publish/candidate`와 같음), CR 0 | 4637 → 4677 B | 이전과 바이트 동일 | R1 `470eaa78…`, R2 `2901d83f…`, r3c `a89b22cf…` 각 1회 |

## 3. (1) X1PUB-PB-01 → CLOSED

X1 머리말 변경(diff 원문):
- **HEAVY 항목:** "GS-P01b와 합친 tree에서 …"가 "X1 r1 시험과 GS-P01b r3 후보를 합친 tree(main.py는 GS-P01b 후보 `89feac97…`)에서 a11y 1254 LF·CRLF PASS, `Internal C++ object` 0 … 이 tree는 아래 공개 파일과 같지 않다(검토 X1PUB-PB-01 반영)"로 바뀌었다.
  - `build/gs-p01b/heavy-root/report.md`의 정확 트리 표와 맞는다: main.py `89feac97…`, X1 시험 `1fe436cd…`.
- **새 항목:** "공개 파일(이 commit, LF SHA256):"이 생겼고, hash 3줄(`03105b52…`, `1871ed6f…`, `0273bf25…`)이 그 아래로 옮겨졌다. 이는 commit 내용과 같다.

GS-P01b 머리말은 같은 구조로 "공개 파일(이 commit, LF SHA256):" 항목 1줄만 더했다. hash 4줄은 그 아래에 그대로 있고, commit 내용과 같다.

r1 제안(귀속 정정, 실제 tree 명시)과 맞다. 다만 "X1 단독 commit의 a11y는 CI·끝 tree 판정으로 대신한다"는 문장은 따로 없다. "이 tree는 아래 공개 파일과 같지 않다"로 차이가 드러나므로 발견으로 세지 않는다.

## 4. 관찰

- 결합 끝 tree(e76cf56 → X1 r2 → GS-P01b r2)의 전체 판정은 root 원격 CI가 한다. 이는 r1 두 검토의 O-1과 같다. 이번 변경은 문서 머리말뿐이라 CI 영향이 없다.

## 5. 쓰기 범위

- 이 파일 하나만 썼다.
- C: TEMP 임시 사본(`pb-r50-*.md`, `pb-m-*.txt`)은 끝난 뒤 지운다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
