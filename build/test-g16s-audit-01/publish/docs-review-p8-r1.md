CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 0 / S3 2(검토 문서 머리말 문구만). commit 메시지, tree 3파일, R1·R2 원문 byte 보존, §10.4 항목은 이상이 없다. S3 2건은 판정 의미를 바꾸지 않으므로, root가 보류를 수용하면 지금 판으로 공개할 수 있다. 다만 main 반영 전에 고치기를 권한다. 고치면 검토 문서 blob이 바뀌므로 commit을 다시 만들어야 한다.

# TEST-G16S-AUDIT-01-PUBLISH-DOCS-R1 문서 검토(p8)

## 0. 대상·독립성·방법

- **대상:**
  - 공개 후보 commit `01741433e33addb7a7502eadb8f5812c8587129c`(parent `cf1e561f…`, tree `359631459cc1932e22b1f7420988d62765446c6b`)
  - `build/test-g16s-audit-01/publish/message.txt`
  - 신규 `docs/reviews/test-g16s-audit-01-review.md`(26083 B, `70f9090f…`)
  - `docs/testing/g16-device-policy-cases.md` r2(`c80c0f73…`)의 §10.4 항목
- **세션:**
  - 검토자 rcy-claude-p8(w5:p8, Claude)
  - 작성자: 시험·사례 문서·보고는 root rcy-claude04, 검토 문서 머리말과 조립은 root, R1·R2 원문은 pA rcy-claude-pa
  - 이 세션은 이 단위의 어느 산출물도 쓰지 않았다
  - 같은 모델 사이의 검토이므로 D06 예외이고, 인간 전문가나 실장비 검증을 대체하지 않는다
- **방법:**
  - git 읽기 명령만 썼다(`cat-file`, `log`, `diff`, `show`, `ls-tree`, `interpret-trailers --parse`, `rev-parse`)
  - 시험 실행 0, 하위 에이전트 0(이 항목). 공개 후보, 원 보고, Git은 수정하지 않았다
  - 원격 조회는 네트워크 금지라 하지 않았다

## 1. 확인 결과

| 항목 | 결과 |
|---|---|
| commit 메타 | parent `cf1e561f8972f19c72f1417590fca8e69cdb6cde` 하나. author·committer `gangdonggil <gangdonggil@gmail.com>` 2026-12-23 00:14:05 +0900. gpgsig 없음. 로컬 브랜치 `task/test-g16s-audit-01-publish`가 이 commit을 가리킨다(원격 ref는 확인하지 않음. `publish-spec-result.json`의 `PUSHED_VERIFIED`·`remote_head_after`는 root 기록이다) |
| 메시지 전문 | commit 본문이 `message.txt`(876 B)와 byte 같다. 16줄, 모두 ASCII, CR 0, 끝 LF, 72자 초과 줄 0 |
| trailer·귀속 | `git interpret-trailers --parse` 결과가 비어 있다. `%(trailers)`도 비어 있다. `Co-authored`, `Signed-off`, `Generated with`, `Claude`, `Anthropic` 문자열 0건 |
| 메시지 사실 | "claim, block_pending and the explicit continue were refused": fail 제외로 정정된 판과 맞다. "existed on the base", "Inputs, IDs, denominators and oracles are unchanged, and product code is unchanged": diff상 src 변경 0. "Each S row … waits for a started audit and asserts READY": 시험 code와 맞다(아래 TG-02 참고). shortened-lifetime harness 서술도 작성자 보고 기제 표와 맞다 |
| tree 범위 | `git diff --name-status cf1e561 01741433`이 정확히 3파일이다. `A docs/reviews/test-g16s-audit-01-review.md`(+220), `M docs/testing/g16-device-policy-cases.md`(+1), `M tests/ui/test_device_policy_ui.py`(+14). 삭제 0, 모드 모두 100644 |
| blob 대조 | 시험 `910a06e04819f207…`(41108 B) = 후보 = QA exact1 spec의 `lf_sha256`. 사례 문서 `c80c0f733919aea5…`(46217 B) = 후보. 검토 문서 `70f9090f50b49b37…`(26083 B) = `publish/candidate` |
| R1·R2 원문 | 검토 문서 안에 `review-pa-r1/report.md`(19539 B, raw `f681a052…ba1cec1`, 직접 계산)가 offset 2758에서 정확히 1회, `review-pa-r2/report.md`(3764 B, raw `959f2a67…fa970`)가 offset 22319에서 정확히 1회 byte 그대로 있다. 두 원문 사이는 `\n## 검토 R2 원문\n\n`뿐이고 R2 뒤에는 아무것도 없다. 머리말에 적힌 두 SHA는 직접 계산한 값과 같다. CR 0, BOM 0, 끝 LF |
| 머리말 사실 | 대부분 일치한다. R14 17건과 R15 5건(junit 직접 집계), 첫 실패 S 구간 29.9 s, fail 제외 문구, 6 s 기제 시험(BASE 원 FAIL, 수정본 BASE·U2 180 PASS), 분모 S180·모듈 263, R1 "S3 3건 CHANGES_REQUESTED·시험 code 수용"과 R2 "AUD-R1-01·02·03 CLOSED, ACCEPTABLE"(각 원문 첫 줄), 작성자 보고 raw `240390092b88…235b515d`(직접 계산), QA tree `2239303c…`·QA commit `60dc8905…`·31239 PASS, 시험·사례 문서 LF SHA. 예외 2건은 §2 |
| §10.4 항목 | `### 10.4 시험 fixture 해석·편차`(210행) 아래 215행의 1줄만 추가됐다. 내용은 시험 code(`SEnv.audit()`: `_request_history()` → `spin(…not _history_tasks)` → 항상 `assert deletion_history_status() == READY`)와 맞는다. R1 지적이 모두 반영됐다: "시작 후 30초를 넘는 실행"(AUD-R1-02a), "행마다 … READY임을 단언"(02b), "개수는 실행 속도에 따라 다르다, 예: 26"(02c), fail 제외(01) |

## 2. 발견

| ID | 심각도 | 위치 | 내용 | 근거(직접 확인) | 수정 제안 |
|---|---|---|---|---|---|
| TG-01 | S3 | 검토 문서 머리말 3행 "실패 수는 17건과 5건이었고 … 오류는 `StateConflict: DELETION_HISTORY_UNAVAILABLE`이었다." | 오류 종류를 하나로 일반화했다. R15의 5건 중 G16-S-176은 `AssertionError: assert ('BLOCKED' == 'QUEUED' …)`이고, 나머지 4건(177~180)이 StateConflict다. R14 17건은 모두 StateConflict다 | `fix-r15/qa-exact23-r1/junit.xml`·`fix-r14/qa-exact23-r1/junit.xml`의 failure message 집계 | "오류는 주로 StateConflict(R15의 1건은 그 귀결인 상태 단언 실패)" 정도로 고친다 |
| TG-02 | S3 | 검토 문서 머리말 10행 "감사가 시작됐으면 응답 전달까지 기다린 뒤 `deletion_history_status()`가 READY임을 단언한다." | READY 단언이 감사가 시작됐을 때만 있는 것처럼 읽힌다. 실제로는 매 행 단언한다. pA가 R1 AUD-R1-02(b)에서 §10.4의 같은 모호함을 지적했고 §10.4는 "행마다"로 정정됐는데, 머리말에는 같은 모호함이 남았다 | 시험 diff `SEnv.audit()`(spin 뒤 조건 없는 assert), `review-pa-r1/report.md` :127 AUD-R1-02(b), §10.4 215행 | "…감사가 시작됐으면 응답 전달까지 기다리고, 행마다 READY임을 단언한다"로 고친다 |

공개 판단:
- 두 건 모두 S3 문구이고 판정·게이트 의미를 바꾸지 않는다.
- 품질 체계상 S3 보류는 이유·담당·기한과 root 수용을 기록하면 공개를 막지 않는다.
- 다만 이 문서는 원 기록 정본으로 main에 남으므로, main 반영 전에 고치는 편이 낫다. 고치면 검토 문서 blob과 tree, commit이 바뀌므로 CI와 원격 확인을 다시 해야 한다.
- 지금 판 그대로(보류 수용) 공개할지, 고쳐서 다시 만들지는 root가 정한다. 고친 판은 이 검토자가 재확인한다.

## 3. 관찰(발견 수에 넣지 않음)

1. **시험 docstring 문구(범위 밖, 시험 code).** `SEnv.audit()` docstring의 "the initial 30 s receipt expires mid-module and each Job transition is refused HISTORY_UNAVAILABLE"은 AUD-R1-01(fail은 거부되지 않음)과 AUD-R1-02(a)(무조건 만료처럼 읽힘)가 문서에서 고친 것과 같은 과장을 담고 있다. R1·R2는 이 docstring을 다루지 않았다(grep 0). 고치면 시험 code blob이 바뀌어 QA 근거(`910a06e0…`)가 무효가 된다. 그래서 이번에는 그대로 두고, 같은 파일을 다시 고치는 후속 단위(예: G-P16b, TEST-UI-RECEIPT-SWEEP-01)에서 함께 정정하기를 권한다.
2. **QA tree와 commit tree가 다르다.** QA exact1 tree `2239303c…`는 시험 1파일(BASE+후보)이다. commit tree `35963145…`에는 사례 문서 r2와 새 검토 문서가 더 있다. 시험 blob은 같고, 더해진 것은 문서뿐이다. 그런데 작성자 보고는 "문서·검토 문서·assignments 행을 넣은 정확 tree QA-R2는 공개 전에 따로 실행한다"고 적었다. 지금은 HEAVY 규칙상 root만 시작할 수 있다. QA-R2 대신 task 브랜치 CI를 쓸지, 문서만 다른 tree라 QA-R2를 생략할지 root가 기록해 두기를 권한다. 어느 쪽이든 main 반영 전에 같은 SHA의 CI 성공을 확인해야 한다(push-units §공유 workspace 5·6).
3. **배정표 행을 이번 commit에서 뺀 결정에 대한 의견.**
   - 선례 중 정확 tree에 배정표를 함께 넣은 공개 단위들(G04-F3-CI-FIX-PUBLISH "정확4: … 이 표", G09a-D25/D26/D27 "정확8 … 배정표")과는 다르다.
   - 그러나 D07 next_wave 규칙("assignments rows go into a later docs commit", `orchestrator-current.json` `directive_D07.next_wave.rule`), push-units의 "manifest를 배정표 **또는 해당 단위 기록**에 먼저 적는다"와는 맞는다.
   - 이 commit이 `assignments.md`를 건드리지 않아 U2 r3 배정표 후보의 BASE를 다시 만들지 않아도 된다는 이점도 있다.
   - 따라서 다음 조건이면 타당하다고 본다. (a) 단위 기록(`publish-spec.json`·`-result.json`, `orchestrator-current.json`, fleet)에 이 commit과 미뤄 둔 행이 남아 있을 것. (b) 다음 문서 commit에서 이 단위 행(작성·검토 R1/R2·QA·commit SHA·CI)을 넣을 것. (c) 그 문서 commit의 배정표 BASE가 이 commit 뒤 main인지 확인할 것.
4. 로컬 브랜치 `task/test-g16s-audit-01`(`04d2df1` "wip: correct the G16-S audit fixture note after review R1")은 공개 후보가 아니다. 이번 검토 대상이 아니며 내용을 보지 않았다.

## 4. 확인하지 못한 것

- 원격 `task/test-g16s-audit-01-publish`의 실제 head와 CI 결과(네트워크 금지)
- 시험 code 자체의 정확성: pA R1·R2가 검토했고, 이 문서 검토의 범위 밖이다

## 5. 자기 점검

쓴 파일은 이 보고서 1개다. 이 판정은 최종 승인이 아니다. 채택과 종결은 root가 하고, 수정되면 재확인은 이 검토자가 한다.
