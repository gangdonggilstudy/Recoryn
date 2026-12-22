**ACCEPTABLE — TEST-G16S-AUDIT-01-REVIEW-R2 / AUD-R1-01·02·03 모두 CLOSED, OPEN S0 0 · S1 0 · S2 0 · S3 0**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | TEST-G16S-AUDIT-01-REVIEW-R2 (root 배정 r3, 2026-12-22) |
| 검토자 | rcy-claude-pa, w5:pA. R1과 같은 세션이며 작성자(root rcy-claude04)가 아니다. 같은 pane의 이전 Codex와는 다른 세션이다 |
| 독립성 한계 | D06 예외(같은 모델 Claude 사이의 검토). 인간 전문가 검토나 실장비 검증을 대체하지 않는다. 하위 에이전트는 쓰지 않았다 |
| 대상 | 정정 스크립트 `apply_r2_wording.py`(65bcddb3…), 후보 문서 `candidate/docs/testing/g16-device-policy-cases.md`(LF 46217 B, c80c0f733919aea5…, CR 0), `report.md`(24039009…), `fix-r15/report.md`(bc3228b2…). 시험 code는 `910a06e0…`로 R1과 같다 |
| 방법 | 읽기 전용 대조만 했다. BASE 문서(`base/` c7600109…)와 diff, 스크립트의 치환 쌍, 세 파일의 해당 문장 확인. 시험 실행 0 |

## 1. 문서 변경 범위

`diff base/g16-device-policy-cases.md candidate/…` 결과는 214a215에 1줄(§10.4의 S 항목)만 추가된 것이다. 그 밖의 변경은 0이다. 스크립트는 그 항목을 시작 문자열부터 줄 끝까지 정확히 1회 바꾸고, 보고서 두 곳과 R15 보고서 한 곳도 각각 정확히 1회 치환을 assert한다.

## 2. 발견별 판정

| ID | R1 요청 | 정정 내용(확인 위치) | 판정 |
| --- | --- | --- | --- |
| AUD-R1-01 | 거부 전이 목록에서 `fail`을 빼고, acknowledgement 경로임을 적기 | 문서 §10.4: "claim·block_pending·명시 계속(resume)이 … 거부된다(fail은 acknowledgement 경로라 거부되지 않는다)". `report.md` 7행: "Job 전이(claim, block_pending, 명시 계속) … (fail은 acknowledgement 경로라 거부되지 않는다. AUD-R1-01 정정)". `fix-r15/report.md` 63행: "claim, block_pending, 명시 계속(resume)이 거부된다(fail은 acknowledgement 경로라 진행한다 …)". R1 근거(jobs/__init__.py:808, :243-244, failures.py:113-114, ai.py:162→:525)와 일치한다 | **CLOSED** |
| AUD-R1-02 | (a) 만료 조건 명시, (b) READY 단언이 매 행임을 명시, (c) FAIL 수가 실행 속도에 따라 다름을 명시 | (a) "S 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료되고". (b) "감사가 시작됐으면 응답 전달까지 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다". 코드(후보 :273-275: spin 뒤 무조건 assert)와 맞다. (c) "FAIL이었고(개수는 실행 속도에 따라 다르다, 예: 26)" | **CLOSED** |
| AUD-R1-03 | "구간 8.8 s"를 junit S 합이나 측정한 영수증 나이로 바꾸고, 통과 이유를 적기 | `report.md` 31행: "180 PASS(junit S 합 7.71/8.14 s. 마지막 권한 행 시점의 영수증 나이가 8 s 미만이었다고 보지만 직접 측정은 없다. AUD-R1-03 정정)". 수치는 R1 분석(`review-pa-r1/runs/junit-root-runs.json`: trace 7.708, mech 8.14)과 같다. 통과 이유를 측정이 아닌 추정으로 명시했으므로 R1 요청을 충족한다 | **CLOSED** |

## 3. 남은 사항

- 새 발견은 0건이다.
- `report.md` 검증 표의 "26 FAIL"(28행)은 해당 실행(mech-base-old-6s)의 결과로 표기돼 있어 문제없다.
- R1의 관찰 OBS-01(`test_resource_policy_ui.py` `env`의 같은 잠복 위험, U2 여유 3.3~6.4 s)은 이 단위의 OPEN이 아니다. 처리 여부는 root가 판단한다(R1 보고서 §7).
- 정정 뒤 정확 tree QA-R2(문서 포함)와 공개는 root 몫이다. 이 재확인은 문구 대조이며 새 실행 증거가 아니다.
- 나는 이 결과를 최종 승인하지 않는다.
