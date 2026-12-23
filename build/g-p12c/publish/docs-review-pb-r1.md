**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 0.**
- 공개 후보 dbff6b4는 parent 8e4e533(GS-P01b r2) 대비 정확히 4파일만 바꾼다.
- content.py는 r2와, 시험·사례 문서는 r2b와 bytes가 같다.
- 실린 R1·R2 원문은 원 파일과 바이트가 같고, 머리말의 raw SHA 9개가 현재 파일과 일치한다.
- commit 메시지는 사실과 맞고 trailer는 0이다.

G-P12c-PUBLISH-DOCS-R1 검토다(root 대기 입력, G-P16b 초안 다음).
- **검토자:** rcy-claude-pb(w5:pB). G-P12c의 작성자(p8 범위·r2·r2b, pA r1)가 아니다.
- **자기 대조 부분:** 실린 R1·R2는 내가 쓴 원문이라 바이트 일치만 확인했다. 머리말의 R1·R2 요약은 내 원문과 대조했다(작성자 자신의 대조).
- **방법:** 읽기와 git 읽기만 했다. 시험·하위 에이전트는 0이다. 자기 최종 승인은 0이다.

## 1. 대상

| 항목 | 값 |
|---|---|
| commit | `dbff6b44263122ac81375e1c7e83154fba619f8d` = `task/g-p12c-publish`, tree `6551864e…`. 추가 header는 0이다 |
| parent | `8e4e5338…`(GS-P01b r2 공개 후보, parent X1 r2 c5055bd, 그 parent main e76cf56) |

## 2. (c) 변경 범위

`git diff --name-status 8e4e533 dbff6b4`의 결과는 정확히 4개다(+1971/−33). 모두 mode 100644이고 CR은 0이다.

| 상태 | 파일 | blob | LF sha256 |
|---|---|---|---|
| A | `docs/reviews/g-p12c-content-deletion-slots-review.md` | `0c968d91…` | `2b946ff9…`(`publish/candidate`와 같음) |
| M | `docs/testing/g12-basis-a11y-cases.md` | `84aeefe3…` | `ef66b933…` |
| M | `src/recoryn/ui/content.py` | `a304204f…` | `3cd3ef3e…` |
| A | `tests/ui/test_content_deletion_slots_ui.py` | `eb56b159…` | `4845e885…` |

- 수정된 두 파일의 parent 쪽 blob은 e76cf56과 같다: content.py `17e6f7ac…`(ddbb909·4d7b297과도 같음), 사례 문서 `26dfc2c3…`.
- 그러므로 공개 diff는 내 R1·R2가 본 BASE 대비 diff와 같다. 사례 문서의 "절 앞 bytes = BASE(`ee12eee6…`)"도 이 parent 파일에 대한 서술이다.

## 3. (b) blob = 작성자 후보

| 파일 | commit 내용 | 작성자 후보 |
|---|---|---|
| content.py | `3cd3ef3e…` | `r2/candidate` 같음(r2b는 content를 두지 않음) |
| 새 시험 | `4845e885…` | `r2b/candidate` 같음(시험 함수 수도 같음) |
| 사례 문서 | `ef66b933…` | `r2b/candidate` 같음 |

이는 내 R2가 본 r2·r2b 후보 bytes와 같다(R2 고정 입력 표).

## 4. (a) 리뷰 문서

### 4.1 원문 바이트

리뷰 문서(33276 B)는 정확히 다음과 같이 나뉜다. 남는 바이트는 0이다.
- 머리말 3883 B(끝이 `## 검토 R1 원문\n\n`)
- R1 원 파일 전체
- `\n## 검토 R2 원문\n\n`
- R2 원 파일 전체

| 원 파일 | raw sha256(현재) | 머리말 | 문서 안 |
|---|---|---|---|
| `review-pb-r1/report.md` | `f1d1c867…246be` | 같음 | 1회, 바이트 일치 |
| `review-pb-r2/report.md` | `b2696ac5…37c2da` | 같음 | 1회, 바이트 일치 |
| `decisions-r1` / `r2` / `r3` / `r4` | `20793aeb…` / `cf3113ab…` / `52b508c3…` / `85487a3d…` | 같음 | (hash만) |
| `impl/report.md` | `939b41f9…` | 같음 | (hash만) |
| `r2/report.md` | `c452e59e…` | 같음 | (hash만) |
| `r2b/report.md` | `5068bfed…` | 같음 | (hash만). 내 R2 작성 때는 `3ef76437…`였고, 작성자가 그 뒤 갱신했다(14:56). r2b 후보 bytes(시험 `4845e885…`, 문서 `ef66b933…`)는 R2 때와 같다 |

### 4.2 머리말 서술 대조

| 서술 | 근거 | 결과 |
|---|---|---|
| 다섯 경로 봉쇄, 삭제 의도·DHU는 code 기준 문구, 메시지 파싱 없음 | content.py `_unreadable_reason`(정확 일치 비교), 내 R1 §1·§3 | 맞음. "정확한 args"는 실제로 `args[0]` 정확 일치다. 제품 raise가 모두 인자 1개라 같은 결과다(내 R1 §1, 관찰 O-1) |
| KeyError(폴더만) 별도 문구, 거짓 삭제 안내 0, 넷째 일반 문구, 버전 선택 완료 경로, `SELECTION_CONFLICT` 재사용 | decisions-r1 조건, decisions-r2 P7·alert_kind, 내 R1 §1·§2 | 맞음 |
| 무세션 문구, 권유는 살아 있는 세션에 revision이 없을 때만, DEF-GS01-AP1W를 닫음 | decisions-r3 GP12C-PB-01·"GS-P01b" 항목, 내 R2 §1 | 맞음 |
| 결합 상태에서 삭제 사실 유지 | decisions-r3, 내 R2 §1(soft 3회, 순서별 2행) | 맞음 |
| 전송·녹음·저장 경로 불변 | 공개 diff 4파일(app·storage 0) | 맞음 |
| 새 시험 38행·수집 47, stack LF·CRLF 47/47, BASE 39 FAIL / 8 PASS, T 행 r2b 대기 | r2b 보고(모듈 47/47 LF·CRLF, BASE 39F/8P), 내 R2 §1·§3 | 맞음 |
| 사례 문서에 경우의 수·변이 실측·알려진 잔여 OBS-G12C-1(담당 P10) | 문서 922행, decisions-r2 OBS-G12C-1 | 맞음. 문서에는 OBS-G12C-R2-1(요약 영역 권유, 957행)도 적혀 있다. 머리말은 이를 언급하지 않는다(관찰 O-2) |
| 원문 무수정, 작성자·검토자 역할, D06 | 원문 바이트 일치, decisions-r3 author 항목 | 맞음 |
| R1: ACCEPTABLE S3 2(PB-01 결합 상태, PB-02 서술), R2: ACCEPTABLE(r2 + r2b), 남은 0 | 내 원문 첫 줄 | 맞음(자기 대조) |
| 작성자 증거: HEAVY a11y 1254 LF·CRLF PASS, MG-* 14/14, 새 변이 3/3, 관련 33 모듈 각 4,293 PASS | r2 보고 첫 줄과 게이트 표, 내 R2 §4(junit 직접 집계) | 맞음 |
| 공개 파일 hash 3줄이 "공개 파일(이 commit)" 항목 아래 | §3 | 맞음(X1PUB-PB-01 이후 구조) |

## 5. (d) commit 메시지

- **원문:** 제목 1줄과 본문 2문단이다. `publish/message.txt`와 바이트가 같다(`cmp`).
- **trailer:** `interpret-trailers --parse` 결과 0줄이다. 생성·서명 문구, 모델·도구 이름도 0이다.
- **형식:** 72자를 넘는 줄은 0이다.
- **사실 대조:**
  - 1문단: 다섯 경로, 삭제 중·이력 확인 불가·폴더만 남은 세션, 닫힌 문구, 정확 인자 분류, missing 별도 문구, 일반 문구, 버전 선택 같은 규칙, 무세션에서 전사 권유 없음, 결합 상태에서 삭제 사실 유지, 전송·녹음 불변. 계약·diff·R1·R2와 맞다.
  - 2문단: 47 수집 행, 두 문서. 공개 파일과 맞다.
  - "classified by exact arguments"는 관찰 O-1과 같은 성격이다.

## 6. 관찰(발견으로 세지 않음)

- **O-1, "정확한 args":** 머리말과 메시지는 "exact arguments"라고 쓴다. 코드는 `args[0]`만 정확 일치로 비교하고 인자 개수는 보지 않는다. 지금 제품의 raise는 모두 인자 1개라 결과는 같다(내 R1 §1). 정밀하게 쓰려면 "첫 인자(code)의 정확 일치"다.
- **O-2, 알려진 잔여 목록:** 머리말은 OBS-G12C-1만 잔여로 든다. 사례 문서와 내 R2 §5에는 다음도 있다.
  - OBS-G12C-R2-1: 무세션 상태의 요약 영역 권유, root 결정 대기
  - OBS-G12C-R2-2·3: GS-P01b 범위의 선택 직후 활성 구간, 삭제 완료 뒤 패널 상태
  - GS-P01b 머리말 형식(알려진 잔여 목록)과 맞추려면 이 셋을 담당·기한과 함께 적는 편이 일관된다.
- **O-3, 결합 끝 tree:** e76cf56 → X1 r2 → GS-P01b r2 → G-P12c의 전체 판정은 root 원격 CI가 한다. 부분 근거는 내 R2의 stack 200/200(LF·CRLF)과 작성자 HEAVY다.

## 7. 쓰기 범위

- 이 파일 하나만 썼다.
- C: TEMP 임시 사본 2개는 지웠다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
