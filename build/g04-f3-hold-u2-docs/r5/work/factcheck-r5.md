# U2 문서 r5 사실 대조(읽기 전용 하위 에이전트 1개)

- **수행.** 이 세션(p9)이 Agent 도구로 띄운 general-purpose 하위 에이전트 1개다. 읽기 전용이고, 파일·git 쓰기와 pytest·네트워크는 0이다. 대상은 r4/r4b → r5 diff의 새·바뀐 문장(반영 전 후보)이다. 근거는 U2 원 기록, 다른 단위의 보고·검토·판정, root 기록(당시 updated_at 08:31Z), git이다.
- **저장.** 하위 에이전트는 본문만 돌려주었다. 이 파일은 작성자(p9)가 그 반환을 요약해 저장한 것이다. 같은 모델의 자기 세션 대조이므로 비작성자 검토를 대체하지 않는다.
- **결과.** `FACTCHECK-R5 — MATCH 약 690 / MISMATCH 6 / OVERSTATED 3 / UNSUPPORTED 0`(MATCH는 사실 단위 어림값)
  - hash 약 120개(다른 단위)와 U2 원 기록 hash는 전부 맞았다.
  - commit parent·파일 수, push 시각, FIX-R16~R22 수치, gate CI 표, spec 구성도 맞았다.

## 지적과 반영(모두 반영, `make_r5.py`·행 자료)

| # | 판정 | 위치 | 반영 |
| --- | --- | --- | --- |
| 1 | MISMATCH | 경계 새 절: U2P-R-12의 발단 | r8은 R15 tree `85a16d4` run 51079962623 core3.13의 depth-4 timeout(pA `fix-r16/prop-timeout`)을 근거로 열었고, root 결정 R17이 R16 gate `2e38575` core3.11 FAIL을 입력으로 더해 수락했다고 고쳤다 |
| 2 | MISMATCH(축소) | 경계 R22 문단, 검토 r11 행 | U2P-R-19를 "safety §8 서술 정밀도: 조건 목록(`memo.journal is None`)·게시 지점 근거(세대 조건, MR20-P4 포함)·'범위 밖'"으로 고쳤다 |
| 3 | MISMATCH(인용) | 경계 시험 문단 | 인용을 원문 "새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변"으로 고쳤다 |
| 4 | MISMATCH | 경계 U2P-R-10 문장 | U2P-R-10을 채운 행을 R16-T01·T05·T06a·T07·T08·T10과 R16-M05-A/B/C로 고쳤다(C·Q·D·P·N·R은 다른 발견 대응) |
| 5 | MISMATCH(누락) | 배정표 GS-P01 행 | 역할에 w5:pB 계약 r3 재확인을, 근거에 `6742f4d5`(ACCEPTABLE S3 3)를 더했다 |
| 6 | OVERSTATED | 경계 (A) 문단, IMPLEMENTATION 행 | `check_path`를 "결속 시점(owner 생성의 `read`와 `_open`)"으로 고쳤다 |
| 7 | OVERSTATED(경미) | 같음 | 같음 |
| 8 | OVERSTATED | 경계 시험 문단 "관측 지점만 바꿨고 … 그대로다" | AM3·AM4에 한정했다. R20 분할은 node ID를 바꿨고(분모·손 기대·한도 불변), R21 T1은 G17 oracle 공백을 메웠다고 덧붙였다 |
| 9 | 문서 간 불일치 | 검토 33행 "이 r4가 그 발견을 처리한다" | "r4·r4b는 p8 재확인 ee5f1d71 CHANGES_REQUESTED(S3 8)였다. 이 판(r5)이 그 발견을 처리한다"로 고쳤다 |

## 참고 관찰과 반영

- **덧붙인 상태 문장 앞 구분.** 생성기가 원 상태 칸 끝에 마침표가 없으면 넣고 덧붙이게 했다. 대상은 G04-F3-HOLD와 G14다.
- **`## Product review` 문자열 개수.** 수록 계획에 "머리 개수로 검사할 때는 inline code 밖만 센다"를 적었다.
- **사실 기준 시각 뒤의 변화.**
  - CI-TIMING-01은 p8 DRAFT_READY `743d1c3f`, decisions-r1 `8d2d5939`로 행을 갱신했다(root 기록 09:00:44Z).
  - U2 HOLD는 root 기록 09:06:27Z와 root 배정 r71로 반영했다. 직접 확인한 원문은 `units["G04-F3-HOLD-U2"]`의 `state`·`hold_reason`·`next`다.
- **D05-D06-U2-ROLE-CHANGE 행.** D06 당시 기록이라 바꾸지 않았다(root 판단).

## 한계

- 하위 에이전트는 반영 **전** 후보를 대조했다. 반영 뒤의 최종 후보는 다시 대조받지 않았다.
- 반영분 9건과 HOLD 사실은 작성자가 원문과 직접 대조했다.
