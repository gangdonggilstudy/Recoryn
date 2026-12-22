ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0. commit 메시지, tree 4파일, 검토 원문 3개의 byte 보존, 사례 문서 r3의 2항목 변경이 모두 맞다. 머리말의 사소한 요약 누락 1건과 공개 게이트 관련 관찰은 §3에 적었다.

# PRIV-QTIMER-S3-PUBLISH-DOCS-R1 문서 검토(p8)

## 0. 대상·독립성·방법

- **대상:**
  - 공개 후보 `4d7b29756915d7a9b3be243be53d34a90f6e2546`(parent `fb6c500b…`, tree `8fe22de2fdb1f48d370123bb6e7e66c8b2b1a08c`). 로컬 브랜치 `task/priv-qtimer-s3-publish`가 이 commit을 가리킨다. 원격과 CI는 네트워크 금지라 확인하지 않았다. `publish-spec-result.json`의 `PUSHED_VERIFIED`는 root 기록이다.
  - `publish/message.txt`
  - `docs/reviews/priv-qtimer-s3-review.md`(35864 B, `bfaf2003…`)
  - `docs/testing/priv-qtimer-s3-cases.md` r3(23761 B, `f6735d83…`)
- **세션:** 검토자 rcy-claude-p8(w5:p8, Claude).
  - 이 세션은 사례 문서 R1·R2 검토 보고를 썼고, 그 보고가 검토 문서에 원문으로 실린다. 그래서 이번 검토는 그 원문의 **보존 여부**만 본다. 그 내용을 다시 판정하지 않는다.
  - 제품 code와 머리말 작성자는 root와 그 하위 에이전트이고, code 검토자는 pB다.
  - 같은 모델 사이의 검토이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.
- **방법:** git 읽기(`cat-file`, `log`, `diff`, `show`, `ls-tree`, `interpret-trailers --parse`, `rev-parse`), 파일 hash와 byte 위치 대조, junit 집계(읽기)만 썼다. 시험 실행 0, 하위 에이전트 0.

## 1. 확인 결과

| 항목 | 결과(직접 확인) |
|---|---|
| commit 메타 | parent `fb6c500` 하나. author·committer `gangdonggil <gangdonggil@gmail.com>` 2026-12-23 02:40:04 +0900. gpgsig 없음 |
| 메시지 | commit 본문이 `message.txt`(803 B)와 byte 같다. 16줄, ASCII, CR 0, 최장 71자 |
| trailer·귀속 | `interpret-trailers --parse` 빈 결과. `Co-authored`·`Signed-off`·`Generated with`·`Claude`·`Anthropic` 0건 |
| 메시지 사실 | ① 파괴된 창에 queued 완료가 오면 timer 정지가 "Internal C++ object already deleted"를 내고, 그 예외가 native filter 제거를 건너뛰었다(BASE `closed`에서 `timer.stop()`이 `removeNativeEventFilter`보다 앞) → 사례 문서 §1과 일치. ② "touches the timer, the controls and the window only while they are alive" → 후보 469~471·476~477·1487·1493행. ③ "A successful shutdown always removes the filter and records that it finished" → 1491~1492행. ④ "Behaviour for a live window is unchanged" → R4(관측 범위 한정)와 모순 없음. ⑤ "Eight … Four of them fail before the change" → BASE 4/8 FAIL |
| tree 범위 | `git diff --name-status fb6c500 4d7b297`이 정확히 4파일이다. A `docs/reviews/priv-qtimer-s3-review.md`(+306), A `docs/testing/priv-qtimer-s3-cases.md`(+201), M `src/recoryn/ui/main.py`(+11/−4), M `tests/ui/test_desktop_ui.py`(+77). 모드 모두 100644. `publish-spec.json`의 4파일 매핑과 같다 |
| blob 대조 | main.py `47dc60f4…`(69012 B) = 후보. 시험 `36d37b17…`(8596 B) = 후보. 검토 문서 `bfaf2003…`(35864 B) = `publish/candidate`. 사례 문서 `f6735d83…`(23761 B) = `candidate/docs/testing`(r3). code 2파일은 사례 문서 검토 R1·R2 때와 같은 hash다 |
| 원문 byte 보존 | pB `review-pb-r1/report.md`(11118 B, raw `b7c85feb…8737`)는 offset 3675, p8 `docs-review-p8-r1.md`(12135 B, `97aec456…bd20`)는 14829, p8 `docs-review-p8-r2.md`(8864 B, `21847d6b…86f8`)는 27000에서 **각각 정확히 1회** 있다. 원문 사이에는 `## 사례 문서 검토 R1 원문`, `## … R2 원문` 제목만 있고 R2 뒤에는 아무것도 없다. 머리말의 세 SHA는 직접 계산한 값과 같다. CR 0, BOM 0, 끝 LF |
| 사례 문서 r2→r3 | `candidate-r2-docs/`(`8e6c0d0c…`) 대비 **정확히 2줄**(199·201행)만 다르다 |
| r3 199행(PQS3-R-01) | "실패 종료 뒤 창이 파괴돼도 native filter를 유지하는 것은 R3의 의도된 정책(07·08이 제거 0을 고정) … 창 wrapper가 회수되면 `~QAbstractNativeEventFilter`가 자동 제거한다고 본다(Qt 문서 근거의 추정, 검토 probe `filter_ref_probe.json`에서 gc 뒤 filter·holder 회수 관측) … 정책을 바꾸려면 07·08 기대를 다시 판정". pB R1의 제안 문구(`review-pb-r1/report.md` 120~124행)와 맞는다. probe `review-pb-r1/agent/runs/filter_ref_probe.json` 세 경우 모두 `filter_alive_after_gc`·`holder_alive_after_gc` false다. "누수" 표현은 사라졌다 |
| r3 201행(PQS3-R-02) | 관측에 ID **PRIV-QTIMER-OBS-01**을 붙이고, 수정 뒤 stderr 신호가 사라지므로 배정표 후속 항목으로 추적한다고 적었다. pB 제안(126~129행)과 맞다 |
| 머리말 사실 | 진단 4점(receiver 없는 Python closure 근거 `diagnosis.md:13`, 자연 재현 BASE 5/5·후보 0/5), 수정 범위(main.py 한 곳, `a11y.alive`), 8행 구성과 BASE 4 FAIL·후보 8 PASS·변이 6/6. pB R1 "ACCEPTABLE, S3 2(PQS3-R-01·02)"(원문 첫 줄·120·126행). p8 R1 "CHANGES_REQUESTED S3 11". p8 R2 "ACCEPTABLE, CLOSED 5·ACCEPTED_NARROWED 6". 작성자 보고 `5d4050f6…`. "후보 8 run 수집 2860, FAIL 0": `verify/runs`의 LF·CRLF desktop 16·a11y 1254·secret 131·independent 29를 합하면 2860이고 failures·errors 0이다(직접 집계). 세 LF SHA. 원 관측 출처 "PRIV-FLAKY-02 … OPEN_S3_OBSERVATION"은 BASE 배정표 118행과 맞다 |

## 2. 발견

없다(OPEN 0).

## 3. 관찰(발견 아님)

1. **머리말 25~28행의 "남은 공백 3건" 요약.** p8 R2 §3-3은 "timer만 삭제한 fixture **와 파괴된 창의 부분 실패(X6)**"를 함께 적었다. 머리말 세 번째 항목은 timer만 삭제한 구성만 적었다. 부분 실패(X6)는 같은 commit의 사례 문서 §3 X6과 §9에 잔여 위험으로 남아 있어 정보는 사라지지 않는다. 또 "수용" 목록은 root 자신의 결정 기록이므로 발견으로 세지 않는다. 다음 문서 갱신 때 "(파괴된 창의 부분 실패 X6 포함)"을 덧붙이면 R2 원문과 정확히 맞는다.
2. **공개 게이트.**
   - 검증 실행(`verify/`, 2860 PASS)은 cf1e561 + 후보 code 2파일의 사본에서 했다.
   - commit tree는 fb6c500(TEST-G16S-AUDIT-01 반영)에 문서 2개를 더한 것이다. code 2파일 blob은 검증 대상과 같다. fb6c500의 추가분은 `test_device_policy_ui.py`, g16 문서, 검토 문서로 실행 모듈과 겹치지 않는다.
   - 정확 tree QA는 하지 않았다. main 반영 전에 이 SHA의 CI 성공을 확인해야 한다(push-units). QA-R2가 필요한지는 HEAVY 규칙상 root가 정한다.
3. **배정표 미룸과 OBS-01 추적.** PRIV-QTIMER-OBS-01의 "배정표 후속 항목"은 U2 문서 commit으로 미룬 배정표 행에 기대므로, 그 문서 commit에서 이 단위 행과 OBS-01 후속 행을 함께 넣어야 추적이 이어진다. AUDIT 공개 때 적은 조건 3개와 같다.
4. **OBS-1과의 관계(참고).** 같은 `operation()`의 시작부 busy 고착(GS-P01-OBS1, `build/gs-p01-obs1/report.md`, REPRODUCED)은 이 후보로 바뀌지 않는다. 후보 사본에서도 재현을 확인했다. commit 메시지, 사례 문서, 검토 문서 어디에도 그 결함을 고쳤다는 주장이 없어 모순은 없다. 순서는 PRIV-QTIMER-S3 → GS-P01이다.

## 4. 자기 점검

쓴 파일은 이 보고서 1개다. 공개 후보, 원문, 공유 src/tests/docs, 배정표, Git, 메모리는 수정하지 않았다. 이 판정은 최종 승인이 아니며 종결은 root가 한다.
