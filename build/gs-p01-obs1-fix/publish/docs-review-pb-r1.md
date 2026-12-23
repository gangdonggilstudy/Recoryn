**CHANGES_REQUESTED — GS-P01-OBS1-FIX-PUBLISH-DOCS-R1 / OPEN S0 0 · S1 0 · S2 0 · S3 2. commit 메시지(trailer·귀속 0, 사실 정확), 4파일 tree, R1·R2 원문 바이트 동일성, r2b의 OBF-R2-01 정정은 맞다. 공개 문서의 사실 서술 두 곳이 원 기록보다 넓거나 관측 밖이다(PBD-01 재현 범위, PBD-02 알려진 잔여의 지속). 두 문장만 고치면 된다**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | GS-P01-OBS1-FIX-PUBLISH-DOCS-R1(root 배정 r21). 비작성자 문서 검토 |
| 검토자 | rcy-claude-pb(w5:pB). 이 단위의 작성자(p8), R1 검토자(pA), R2 검토자(root 하위 에이전트), 공개 문서 머리말 작성자(root)가 아니다. D06 예외(같은 모델 Claude)이며, 자기 결과를 최종 승인하지 않는다 |
| 대상 | 공개 후보 commit `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`(parent `ddbb909b317856a22ee072577b5ae7ff1dd95aa2`). 메시지 `publish/message.txt`(973 B, `debff31e…`), 검토 문서 `publish/candidate/docs/reviews/gs-p01-obs1-fix-review.md`(26596 B, `c840bb4c8a4db7a4…`), 사례 문서 r2b(`40dca2c66b6886b8…`) |
| 대조 원 기록 | `build/gs-p01-obs1/severity-decision.json` `da070656…`, `build/gs-p01-obs1/report.md` `34b3802c…`, `r2/report.md` `c1cb973e…`, `review-pa-r1/report.md` `8b2d7229…`, `review-root-r2/report.md` `38f7a19b…`와 그 `evidence/probe-s5-r2-lf.json`, `build/orchestrator-current.json:410-411` |
| 방법 | git 읽기(`cat-file`, `show`, `diff`, `interpret-trailers`)와 파일 대조뿐이다. 시험 실행 0, Git 쓰기 0, 자동 메모리 0이다 |

## 1. 항목별 확인

### ① commit 메시지

- **본문:** `git cat-file commit`의 본문이 `message.txt`와 바이트까지 같다(973 B, `debff31e…`, CR 0).
- **헤더:** tree·parent·author·committer뿐이다. 서명이나 추가 헤더는 없다.
- **trailer:** `git interpret-trailers --parse` 결과가 비어 있다. `Co-authored-by`·`Signed-off-by` 같은 귀속 문구는 본문에도 0이다.
- **사실:** 모두 원 기록과 맞다.

| 메시지 문장 | 대조 근거 |
| --- | --- |
| 저장소 읽기 1회 실패로 busy 고착 | severity-decision `verdict` |
| 녹음 중 정지 불가, 캡처는 계속 쓰임 | severity-decision `verdict` |
| 닫기·절전 처리 막힘 | severity-decision `verdict` |
| deletion journal의 `.tmp-` 잔여로 발생 | OBS-1 report §3 46행 |
| 모든 경로에서 busy 해제 | r2 report §1 |
| 안전 read model(정지·일시정지 열림, 시작·장치 변경 닫힘, recorder 메모리 우선) | 판정 `fix_principles` ②, r2 report §1 |
| ENDED 미확정 세션은 저장소를 읽어 확정 유지 | r2 report 1행 RV1-01 대응, R2 RV1-01 CLOSED |
| 녹음·저장 경로 불변 | `fix_principles` ③, R2 §73-76 |
| 23행(실제 잔여, writer 두 분기 포함) | r2 report §1 시험 23행(OB-05a·05b) |

### ② 공개 검토 문서(`c840bb4c…`)

- **원문 바이트 동일성.** 원 파일을 공개 문서와 대조했다.
  - R1 원 파일은 16064 B, raw `8b2d72298d3d8e06…`이고, R2 원 파일은 7015 B, raw `38f7a19b5878f4f7…`이다. 머리말의 hash와 같다.
  - 공개 문서 안에서 각 원 파일 bytes가 **정확히 1회** 부분 문자열로 나타난다.
  - R2 구간은 `## 검토 R2 원문\n\n` 뒤부터 파일 끝까지이고, R2 원 파일과 바이트가 같다.
  - R1 구간은 `## 검토 R1 원문\n\n` 뒤부터 R2 제목 앞 빈 줄 직전까지이고, R1 원 파일과 같다.
- **머리말 사실(맞는 것).**
  - 23행, BASE 21 FAIL·회귀 방지 2 PASS, LF·CRLF 23 PASS, 230/230, 변이 12/12, 기존 25 모듈 3287, 3파일 hash는 r2 report 1~5·18~46행과 같다.
  - R1은 CHANGES_REQUESTED S2 2·S3 3이고, RV1-01·02 요지가 맞다.
  - R2는 ACCEPTABLE S3 2, a11y 1254 PASS(R2 9·80행), 변이 13/13(R2 58행)이다.
  - OBF-R2-01은 r2b가 고쳤다.
  - OBF-R2-02를 원칙 ②로 수용하고 GS-P01b/c 후속 관측으로 둔 것은 `orchestrator-current.json:410`과 같다.
  - S1 판정과 "정지 중" 오표시는 OBS-1 report 38·55행, 판정 `verdict`와 같다.
- **고칠 것:** PBD-01, PBD-02의 머리말 부분(§2).
- **관찰:** 머리말은 "RV1-01~05는 모두 CLOSED"라고 적었다. 그러나 R2 31행은 RV1-05를 "CLOSED(단위 수준)"로 적고 "GD-22 표 반영은 root의 일"이라고 남겼다. 원문이 바로 아래 바이트 그대로 실리므로 발견으로 세지 않는다. 고칠 때 "(RV1-05는 단위 수준)"을 덧붙이기를 권한다.

### ③ 사례 문서 r2b(`40dca2c6…`)

r2(`438d02d5…`) 대비 차이는 세 곳뿐이다(`diff`).
- 3행: 상태 문장에 r2b 사유를 앞에 붙였다.
- 58행: 알려진 잔여 한 줄을 새로 넣었다.
- 138행: seam 문구를 고쳤다.

판정은 다음과 같다.
- **OBF-R2-01 정정(138행): 맞다.** 공개 시험 `tests/ui/test_operation_busy_ui.py`의 `Appends`(commit의 101~130행)는 `threading.Lock` 아래에서 `finished`·`refused` 카운터만 갱신한다. Event는 쓰지 않는다. r2b의 "lock 아래 성공·거부 카운터, 술어 폴링, Event 미사용"과 같다.
- **알려진 잔여(58행): 앞부분은 R2 44행·probe S5와 맞고, 지속 서술은 고칠 것이 있다(PBD-02).**

### ④ tree 범위

`git diff --name-status ddbb909 6a69f8c` 결과는 정확히 4파일이다.
- 추가: `docs/reviews/gs-p01-obs1-fix-review.md`, `docs/testing/gs-p01-obs1-cases.md`, `tests/ui/test_operation_busy_ui.py`
- 수정: `src/recoryn/ui/main.py`
- 줄 수: +1218/−16

네 blob은 `publish-spec.json`의 출처 파일과 바이트가 같고, 모두 CR 0이다.
- main.py `91d9ee8f…`
- 시험 `9fef4fc3…`
- 사례 r2b `40dca2c6…`
- 검토 문서 `c840bb4c…`

`ddbb909`의 `main.py`는 `4d7b297`과 같다. 그래서 r2의 BASE(4d7b297) 대비 diff가 그대로 성립한다.

## 2. 발견(OPEN)

| ID | 심각도 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- |
| PBD-01 | S3 | 공개 검토 문서 머리말 3행 | 머리말은 "인위적 주입 없이 실제 `deletion-journal/.tmp-` 잔여만으로 BASE, fb6c500, 4d7b297에서 모두 재현됐다(10/10)"라고 쓴다. 원 재현 보고(`gs-p01-obs1/report.md` 1·18~23행)와 두 군데 다르다. ① 10/10은 주입 행 6회(Q6-STOP·Q6-CLOSE × 이어받은 `tree`·fb6c500·qtimer 사본)와 실제 잔여 행 4회(REAL-IDLE·REAL-REC × fb6c500·qtimer 사본)를 합친 전체 실행 수다. ② 실제 잔여 행은 BASE(`tree`) 사본에서 돌지 않았다. severity-decision의 `verdict` 문구도 같은 식으로 줄여 적었지만, 공개 문서는 원 보고 기준이 맞다. 핵심 사실(주입 없이 실제 잔여로 재현됨)은 맞다 | 예: "주입 2행(BASE·fb6c500·4d7b297 사본)과 주입 없는 실제 `.tmp-` 잔여 2행(fb6c500·4d7b297 사본)으로 재현됐다(실행 10/10)". 참고로 `tree` 사본의 src 내용은 cf1e561 = fb6c500이다(원 보고 0절) |
| PBD-02 | S3 | 사례 문서 r2b 58행(알려진 잔여), 공개 검토 문서 머리말 OBF-R2-02 괄호 | r2b는 "'작업 실패…'와 '종료 확인 대기 · 일부 원본 보존' 표시가 **다음 시작 전까지 남는다**"고 단정한다. R2 44행과 probe S5(`evidence/probe-s5-r2-lf.json`)가 관측한 것은 정지 클릭 직후의 표시, 그리고 치유 뒤의 컨트롤(시작 열림·정지 닫힘), DB FINALIZED, 첫 닫기 완료뿐이다. 치유 뒤 warning·indicator 문구는 기록되지 않았다. 정적으로는 그럴 법하다. `_tick`이 녹음 객체가 있는 동안 recorder 메모리(STOPPING·ack_pending)로 indicator를 다시 그리고(후보 main.py 1440~1453), warning은 덮어쓰기 전까지 남는다. 그래도 관측 사실은 아니다. 또 r2b는 R2가 적은 "치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회"를 빼서, 사용자가 치유 뒤에도 묶인 것처럼 읽힐 수 있다. 머리말의 "'작업 실패' 문구가 남음"도 같은 지속 서술이다 | r2b 58행에 R2의 치유 뒤 관측(컨트롤 정상 복귀, DB FINALIZED, 첫 닫기 완료)을 넣는다. 표시 지속은 "[정적 추론, 미관측] 다음 시작 전까지 남을 수 있다"로 표시하거나 관측으로 뒷받침한다. 머리말 괄호도 같은 수준으로 맞춘다 |

S0·S1·S2는 0건이다.

## 3. 미검증·한계

- 시험·probe를 실행하지 않았다. 원격 CI(진행 중) 결과는 보지 않았다.
- 메시지와 머리말의 사실은 원 기록 문서·증거 JSON과 대조했다. 원 재현 실행 자체를 다시 하지는 않았다.
- `ddbb909` 이후 main이 움직였는지는 확인하지 않았다. 대상 commit의 parent만 확인했다.

## 4. 쓰기 범위

이 파일 하나뿐이다. Git, 공유 src/tests/docs, 공개 후보 파일, 배정표, 자동 메모리에는 쓰지 않았다.
