**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 1.**
- 확인한 것:
  - 공개 후보 70e77ee는 9b7ad0a 대비 정확히 5파일만 바꾼다.
  - 코드·시험·사례 문서 4 blob은 작성자 r2 후보와 bytes가 같다.
  - 리뷰 문서에 실린 R1·R2 원문은 원 파일과 바이트가 같고, raw SHA도 일치한다.
  - commit 메시지는 사실과 맞고 trailer는 0이다.
- **S3 1건(PUB-PB-01):** 머리말의 R1 요약 "변이 7개 중 6개를 독립 재현했다"가 R1 원문보다 부정확하다. 공개 전 정정하거나, root가 보류 사유를 기록해 수락한다(`docs/quality-system.md:112`).

GS-P01a-PUBLISH-DOCS-R1 검토다(root 대기 입력, X1 검토 뒤).
- **검토자:** rcy-claude-pb(w5:pB). 이 단위의 작성자(pA·p9)도, R1·R2 검토자(root 하위 에이전트)도 아니다. 같은 모델이라 D06 예외이고, 단독 최종 승인이 아니다.
- **방법:** 읽기와 git 읽기(`cat-file`·`show`·`diff`·`ls-tree`·`rev-parse`·`interpret-trailers --parse`)만 했다. 시험은 실행하지 않았고 하위 에이전트도 쓰지 않았다.

## 1. 대상

| 항목 | 값 |
|---|---|
| commit | `70e77eefdd483d9295c7afe471c0b6c8043ed175`(= `task/gs-p01a-publish`), tree `ce5b105c…` |
| parent | `9b7ad0a8c85d…`(G1U r3, "feat: classify the old consent G1U security layout") |
| 머리 | author·committer `gangdonggil`. gpgsig 등 추가 header는 0이다 |
| root 공개 기록 | `publish/publish-spec-result.json`(files 5, secret_hits [], PUSHED_VERIFIED) |

## 2. (3) 변경 범위: 9b7ad0a 대비

`git diff --name-status 9b7ad0a 70e77ee`의 결과는 정확히 5개다. 모두 mode 100644이고 CR은 0이다.

| 상태 | 파일 | blob | LF sha256 |
|---|---|---|---|
| M | `src/recoryn/ui/privacy.py` | `dfee75dc…` | `ba778379…` |
| A | `tests/ui/test_gsp01a_consent_status_ui.py` | `673ae418…` | `ac83599c…` |
| M | `tests/ui/test_secret_lifetime_ui.py` | `b8b0f76d…` | `89007a69…` |
| A | `docs/testing/gs-p01a-consent-status-cases.md` | `d8c36389…` | `1bfcfb97…` |
| A | `docs/reviews/gs-p01a-consent-status-review.md` | `36c947bc…` | `fb2efb81…` |

- 수정된 두 파일의 parent 쪽 blob은 4d7b297·ddbb909·9b7ad0a에서 모두 같다(privacy.py `3c55b5d2…`, test_secret_lifetime `6d175a1c…`). 그래서 공개 diff는 작성자·R1·R2가 본 ddbb909 대비 diff와 같다.
- blob id 4개는 R2 §2 표(`dfee75dc`·`673ae418`·`b8b0f76d`·`d8c36389`)와 일치한다.

## 3. (2) 4 blob = 작성자 r2 후보

`build/gs-p01a/r2/candidate/`의 4파일 sha256이 commit blob 내용과 모두 같다(위 표의 LF sha256). 작성자 r2 보고 §1 표의 값과도 같다. 리뷰 문서는 r2 후보에 없다. 리뷰 문서는 `publish/candidate/docs/reviews/…`(`fb2efb81…`)와 같다.

## 4. (1) 리뷰 문서: 원문 바이트와 머리말 서술

### 4.1 원문 바이트

리뷰 문서(20830 B)는 정확히 다음과 같이 나뉜다. 남는 바이트는 0이다.
- 머리말 3943 B(끝이 `## 검토 R1 원문\n\n`)
- R1 원 파일 전체
- `\n## 검토 R2 원문\n\n`
- R2 원 파일 전체

| 원 파일 | raw sha256(현재 파일) | 머리말 기재 | 문서 안 등장 |
|---|---|---|---|
| `review-root-r1/report.md`(5696 B) | `38cc4cee…aa877` | 같음 | 1회, 바이트 일치 |
| `review-root-r2/report.md`(11169 B) | `d7673810…c37dd` | 같음 | 1회, 바이트 일치 |
| 작성자 `r2/report.md` | `13c70c2b…4601b` | 같음 | (원문은 싣지 않음, hash만) |
| `decisions-r2.json` | `948b9d2a…` | 경로만 | — |

### 4.2 머리말 서술 대조

| 머리말 서술 | 근거 | 결과 |
|---|---|---|
| C-G1~C-G5 요약, C-G2의 오류 우선 명시 예외(GPA-R1-02) | 사례 문서 75행 C-G3b, R2 표 GPA-R1-02(`privacy.py:1570`), 판정 GPA-R1-02 | 맞음 |
| "범위·데이터 종류를 바꾸면 그 종류의 캐시를 버리고 명령 nonce를 바꿔…" | 공개 diff `_scope_changed`: `_command_nonces[kind] = uuid4().hex`, `_status_errors.pop`, `_views.pop` | 맞음 |
| 신규 시험 "계약 r4 열거 276행과 ID 시험 1행. BASE 220 FAIL, 후보 LF·CRLF 각 277 PASS" | R1 §독립 재현(BASE 220 FAIL / 57 PASS, 후보 277/277), 작성자 r2 표(LF·CRLF 277/277), 시험 `test_gsp01a_case_ids` | 맞음 |
| 869행 한 줄과 새 node, "BASE·후보 두 판에서 PRIVR-01 계열 helper를 고정 단언으로 잡는다" | commit 파일 869행이 바뀐 단언이다. R2 요약(attempt1·1b × 두 판 FAIL, 고정 단언), 작성자 r2 §2 | 맞음 |
| "BASE 4d7b297과 main ddbb909의 차이 3파일은 이 단위의 파일과 실행 모듈 밖(R2 O-1)" | R2 105행 O-1 | 맞음 |
| 두 검토 모두 root 하위 에이전트, 하네스가 .md 쓰기를 막아 root가 저장 | R1·R2 머리의 검토자·저장 항목 | 맞음 |
| R1: CHANGES_REQUESTED, S2 1 / S3 3, "GPA-R1-01은 869행 판별력, 02~04는 문서·계약 문구" | R1 첫 줄과 §1 표 | 맞음 |
| R1: "제품은 계약대로이고 **신규 행과 변이 7개 중 6개를 독립 재현했다**" | R1 2·59·60행 | **부정확 → PUB-PB-01** |
| R2: ACCEPTABLE, GPA-R1-01~04와 RM-5 메모 모두 CLOSED | R2 첫 줄과 §1 표 | 맞음 |
| 판정: GPA-R1-01은 (a), 02는 명시 예외로 기록하고 계약 문구는 다음 판으로 이월 | `decisions-r2.json` | 맞음 |
| 작성자 증거: 12모듈 LF·CRLF 각 2518, 13번째 각 72, r1 HEAVY v2(변이 10/10, a11y 1254 0 FAIL), 정적 3종, 4파일 LF sha256 | 작성자 r2 보고 §1·§2 | 맞음(4 hash 모두 전체 일치) |

## 5. (4) commit 메시지

- **원문:** 제목 1줄과 본문 2문단이다. `publish/message.txt`와 바이트가 같다(`cmp`).
- **trailer:** `git interpret-trailers --parse` 결과 0줄이다. `Co-authored-by`·`Signed-off-by`, 생성·서명 문구, 모델·도구 이름도 0이다(대소문자 무시 grep).
- **형식:** 72자를 넘는 줄은 0이다. 끝은 `.\n`이다.
- **사실 대조:**
  - 제목 "keep the consent panel status in step with its context": 맞다.
  - 본문 1문단: checking 표시, pending 문구, 문맥 변경 때 오류 지움, 그 종류의 캐시 view와 명령 nonce 처리, 철회·재요청 0, 전송 0. C-G1~C-G5와 공개 diff에 맞는다.
  - 본문 2문단: 신규 행, 869 단언 1개 수정, 새 node 1개, 두 문서. 공개 파일과 맞다.
  - 표현이 느슨한 곳이 두 군데 있으나 사실과 어긋나지는 않는다(관찰 O-2).

## 6. 발견

### PUB-PB-01 · S3 — 머리말의 R1 요약 "변이 7개 중 6개를 독립 재현"

- **R1 원문**(59·60행):
  - "신규 277 node: BASE에서 LF·CRLF 각 220 FAIL / 57 PASS, 후보에서 277/277"
  - "검토자 변이 7개: RM-1 63, RM-2 6, RM-3 16, RM-4 70, RM-6 12, RM-7 16 KILLED. RM-5만 신규 모듈에서 살아남았다"
  - 49행: RM-5는 기존 관련 6모듈에서 55건 KILLED
- **문제:** 이 변이는 R1 검토자가 새로 만든 변이이고, 작성자 변이(10/10)를 재현한 것이 아니다. 7번째는 재현에 실패한 것이 아니라, 신규 모듈에서 생존하고 suite 수준에서 검출된 것이다. "7개 중 6개를 독립 재현"은 작성자 변이 결과를 6/7 재현했다거나, 1개가 재현되지 않았다는 뜻으로 읽힐 수 있다.
- **제안 문구:** "신규 277 node를 독립 재현했고(BASE 220 FAIL, 후보 277 PASS), 검토자 변이 7개 중 6개가 신규 모듈에서 KILLED였다. RM-5는 관련 6모듈에서 55건 KILLED(suite 수준 검출)"
- 리뷰 문서 머리말만 바뀐다. 실린 원문은 바이트 그대로 유지된다.

## 7. 관찰(발견으로 세지 않음)

- **O-1, 결합 tree:** 작성자·R1·R2 실행 tree는 4d7b297·ddbb909였다. 공개 parent 9b7ad0a는 ddbb909 대비 11파일이 다르다.
  - 그중 `src/recoryn/ui/main.py`(OBS1 2b8275a), `src/recoryn/schema.py`, `tests/ui/test_operation_busy_ui.py` 등이 있다.
  - `tests/ui/test_secret_lifetime_ui.py`는 `MainWindow`를 쓴다(2곳, `recoryn.ui.main` import).
  - 따라서 70e77ee 결합 tree에서 privacy 관련 모듈이 통과하는지는 이 문서들에 근거가 없다. root의 정확 tree CI로 확인한다고 이해한다. 머리말은 실행 BASE만 말하고 공개 parent를 말하지 않는다. 서술이 틀린 것은 아니다.
- **O-2, 메시지 표현:**
  - "Add 277 rows for the enumerated cases": 실제는 열거 276행과 ID census 1행이다(머리말은 정확히 구분).
  - "drops … the command nonce": 코드는 nonce를 새 값으로 바꾼다. 효과("late replies … are ignored")는 맞다.
  - 둘 다 정정이 필요할 정도는 아니라고 본다.
- **O-3, 문서 구조:** 실린 원문 안에 H1(`# GS-P01a root 비작성자 검토 R1`/`R2`)이 있다. 그래서 `## 검토 R1 원문` 아래에 H1이 오는 heading 역전이 생긴다. 바이트 보존을 택한 결과이며 렌더링 외 영향은 없다.
- **O-4, "변경 파일은 4개다":** 머리말의 이 문장은 단위 후보 기준이다. commit은 리뷰 문서를 포함해 5파일을 바꾼다. 맥락상 오해 소지는 작다.

## 8. 쓰기 범위

- 이 파일(`build/gs-p01a/publish/docs-review-pb-r1.md`) 하나만 썼다.
- C: TEMP에 임시 사본 3개(`pb-gsp01a-review.md`, `pb-msg-body.txt`, `pb-gsp01a-msg.txt`)를 만들었고, 끝난 뒤 지웠다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
