**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 0.**
- 공개 후보 d4825ea는 parent 814c4c8 대비 정확히 5파일만 바꾼다.
- 제품·시험 blob은 r3 후보와, 사례 문서는 r3c와 bytes가 같다.
- 리뷰 문서에 실린 R1·R2·r3c 원문 세 건은 원 파일과 바이트가 같고, raw SHA가 모두 일치한다.
- 머리말 서술과 알려진 잔여 4건은 원 보고·판정과 맞는다. DEF-GS01-AP1W의 담당(G-P12c r2)과 기한(G-P12c 공개)도 판정과 같다.
- commit 메시지는 사실과 맞고 trailer는 0이다.

GS-P01b-PUBLISH-DOCS-R1 검토다(root 배정 r49 (2)).
- **검토자:** rcy-claude-pb(w5:pB). GS-P01b 작성자(p8)가 아니고, R1·R2 검토자(root 하위 에이전트)도 아니다.
- **자기 대조 부분:** 실린 r3c 확인 원문은 내가 썼다. 그 부분은 바이트 일치만 확인했다.
- **방법:** 읽기와 git 읽기만 했다. 시험 실행과 하위 에이전트는 0이다. D06 예외이고 자기 최종 승인은 0이다.

## 1. 대상

| 항목 | 값 |
|---|---|
| commit | `d4825ea52cc64d651fa5c8bf489a30a8e2ea64a1` = `task/gs-p01b-publish`, tree `a58854c1…`. 추가 header는 0이다 |
| parent | `814c4c884bfb…`(X1 공개 후보, parent `main` e76cf56) |

## 2. (c) 변경 범위

`git diff --name-status 814c4c8 d4825ea`의 결과는 정확히 5개다. 모두 mode 100644이고 CR은 0이다.

| 상태 | 파일 | blob | LF sha256 |
|---|---|---|---|
| A | `docs/reviews/gs-p01b-safe-reads-review.md` | `0df7774a…` | `271cb161…`(`publish/candidate`와 같음) |
| A | `docs/testing/gs-p01b-safe-reads-cases.md` | `9cf7eb28…` | `b5c14216…` |
| M | `src/recoryn/ui/main.py` | `905d58cc…` | `89feac97…` |
| A | `tests/ui/test_gsp01b_safe_reads_ui.py` | `100906c0…` | `cc50dae2…` |
| M | `tests/ui/test_track_health_ui.py` | `fa139611…` | `7517453b…` |

수정된 두 파일의 parent 쪽 blob:
- main.py는 X1 공개본(`5ac0cd38…`, LF `03105b52…`)이다. GS-P01b r3가 "2b8275a + X1 후보" 위에서 만들어졌으므로 같은 바탕이다.
- `test_track_health_ui.py`는 2b8275a와 같은 `195807e7…`이다. diff는 +6/−0이다(주석 1, 대기 4, 성공 단언 1).

## 3. (b) blob = 작성자 후보

| 파일 | commit 내용 sha256 | 작성자 후보 |
|---|---|---|
| main.py | `89feac97…` | `r3/candidate` 같음(r2와도 같음) |
| test_gsp01b_safe_reads_ui.py | `cc50dae2…` | `r3/candidate` 같음 |
| test_track_health_ui.py | `7517453b…` | `r3/candidate` 같음 |
| 사례 문서 | `b5c14216…` | `r3c/candidate` 같음 |

## 4. (a) 리뷰 문서

### 4.1 원문 바이트

리뷰 문서(34068 B)는 정확히 다음과 같이 나뉜다. 남는 바이트는 0이다.
- 머리말 4637 B(끝이 `## 검토 R1 원문\n\n`)
- R1 원 파일 전체
- `\n## 검토 R2 원문\n\n`
- R2 원 파일 전체
- `\n## r3c 확인 원문\n\n`
- r3c 원 파일 전체

| 원 파일 | raw sha256(현재) | 머리말 | 문서 안 |
|---|---|---|---|
| `review-root-r1/report.md`(17821 B) | `470eaa78…87169` | 같음 | 1회, 바이트 일치 |
| `review-root-r2/report.md`(7544 B) | `2901d83f…dfbf29d` | 같음 | 1회, 바이트 일치 |
| `r3c-review-pb.md`(4021 B) | `a89b22cf…a73bd83` | 같음 | 1회, 바이트 일치 |
| `gs-p01-contract/decisions-r3.json` | `13c77de6…894c8` | 같음 | (hash만) |
| `gs-p01b/decisions-r4.json` | `174d14fa…48d95` | 같음 | (hash만) |
| `heavy-root/report.md` | `39ba3a4f…ac7` | 같음 | (hash만) |
| 작성자 `r3/report.md` / `r3c/report.md` | `63653b76…532e` / `a2eb382e…f21c` | 같음 | (hash만) |

### 4.2 머리말 서술 대조

| 서술 | 근거 | 결과 |
|---|---|---|
| 실패 때 상세 안전 문구 "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.", AI 패널 비활성, 이전 세션 내용 비움(GD-24 AP-1, GD-25 P-b) | 공개 main.py에 그 리터럴 1회(`grep -c`), 사례 문서 계약 표 | 맞음 |
| 같은 선택 재렌더도 세대 증가(C-R1, M22 행 Q10), 명시 상세 보호(C-R1d), 수락 시간 '확인 불가' 규칙(GD-26), 녹음·저장·쓰기·네트워크 불변 | R1 GPB-R1-01(M22) → r3 Q10, 사례 문서 17·56행 | 맞음 |
| X1(814c4c8) 위에 쌓고, C-R4 27행은 X1 대응표로 정리 | commit parent, 사례 문서 61행, 시험 4행 | 맞음 |
| 새 시험 94행: BASE 68 FAIL / 26 PASS, 후보 LF·CRLF 94/94 | r3 보고 12·17행 | 맞음 |
| track_health: 대기 4줄 + 성공 단언 1줄, 의미 불변(GD-27) | 공개 diff +6(주석 1 포함) | 맞음 |
| 필수 변이 9 + M22 KILLED, 관련 28 모듈 LF·CRLF 각 3419 PASS | r3 보고 1·39행, 작성자 보고 6·72·73행 | 맞음(3419는 r2 실행값이고 r3는 표본 207. 관찰 O-2) |
| 알려진 잔여 DEF-GS01-15a, DEF-GS01-R9S, C-R1d 부작용 | 사례 문서 262~264행 | 맞음 |
| **DEF-GS01-AP1W:** 실패한 선택 뒤 빈 AI 패널이 빈 전사 권유 문구를 보인다. 담당 G-P12c r2, 기한 G-P12c 공개 | `build/g-p12c/decisions-r3.json` `52b508c3…`의 "GS-P01b" 항목("recorded as known S3 residual DEF-GS01-AP1W in the GS-P01b publish review header with owner G-P12c r2 and deadline the G-P12c publish"). 내 G-P12c R1 실측(`soft-stack-base-lf`: BASE content + GS-P01b에서 최종 status가 그 권유 문구)과도 맞다 | 맞음 |
| R1: CHANGES_REQUESTED, S2 1(M22 비동치) / S3 7, 제품 변경 요구 0 | R1 첫 줄, 77·98행 | 맞음 |
| R2: ACCEPTABLE, S3 1(사례 문서 두 문장) | R2 첫 줄 | 맞음 |
| r3c: ACCEPTABLE, 남은 발견 0 | 내 원문 첫 줄 | 맞음(자기 대조) |
| HEAVY: a11y 1254 LF·CRLF PASS, `Internal C++ object` 0 | `heavy-root/report.md` 첫 줄 | 맞음. 그 tree의 main.py는 이 단위의 `89feac97…`다 |
| 파일 hash 4줄이 "작성자 증거" 아래에 있음 | 위 §3 | 맞음 |

## 5. (d) commit 메시지

- **원문:** 제목 1줄과 본문 2문단이다. `publish/message.txt`와 바이트가 같다(`cmp`).
- **trailer:** `git interpret-trailers --parse` 결과 0줄이다. 생성·서명 문구, 모델·도구 이름도 0이다.
- **형식:** 72자를 넘는 줄은 0이다.
- **사실 대조:**
  - 1문단: 실패 읽기 때 이전 세션 상세·AI 내용 잔류와 밀려난 읽기 적용(결함), 정확한 안전 문구, 패널 비활성, 전사·요약·버전 비움, 선택 렌더마다 세대 증가, 명시 상세 보호, 확인 불가 규칙, 녹음·저장 불변. 사례 문서 계약·diff와 맞다.
  - 2문단: 94행, track health 대기 1곳과 성공 단언, 사례 문서의 사례와 알려진 잔여, 리뷰 문서. 공개 파일과 맞다.
  - 사례 문서에 있는 잔여는 3건이고, AP1W는 판정대로 리뷰 머리말에 있다. 그래서 "known residue in docs/testing/…"는 사실과 어긋나지 않는다.

## 6. 관찰(발견으로 세지 않음)

- **O-1, 결합 tree:**
  - 작성자 r3 실행과 root HEAVY는 2b8275a + X1 후보 + r3 tree에서 돌았다. HEAVY의 X1 시험은 r1판 `1fe436cd…`다.
  - 공개 끝 tree는 e76cf56 → X1 r2 → GS-P01b다(G1U r3·GS-P01a·CODEC 포함, X1 시험 r2).
  - 끝 tree의 전체 판정은 root 원격 CI가 한다.
  - 부분 근거: 내 G-P12c R1 `stack-base-lf`(9b7ad0a + X1 + GS-P01b r3)에서 GS-P01b 137행 PASS. 내 X1 R2(e76cf56 + X1 r2 16/16).
- **O-2, 3419의 시점:** 관련 28 모듈 3419 PASS는 r2 시험판으로 돌린 값이다. r3에서 바뀐 `test_track_health_ui.py`는 r3 표본(207/207)에 들어 있다(r3 보고 16·39행). 머리말이 "(r2 실행값, r3는 표본)"을 밝히면 더 정확하다.
- **O-3, AP1W 기록 위치:** 머리말의 "경우의 수와 알려진 잔여는 사례 문서에 있다"와 잔여 4건 목록이 이어져, 4건 모두 사례 문서에 있는 것처럼 읽힐 수 있다. 실제 사례 문서에는 3건이 있고, AP1W는 decisions-r3대로 이 머리말에만 있다.
- **O-4, X1 문서와의 형식 차이:** 이 머리말은 파일 hash를 "작성자 증거" 아래에 둔다. X1 공개 문서 머리말(814c4c8)은 같은 목록을 HEAVY 항목 아래에 두어 귀속이 어긋난다(`build/gs-p01-x1-tick-fix/publish/docs-review-pb-r1.md` X1PUB-PB-01).

## 7. 쓰기 범위

- 이 파일 하나만 썼다.
- C: TEMP 임시 사본 2개(`pb-gsb-msg.txt`, `pb-gsb-review.md`)는 끝난 뒤 지운다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
