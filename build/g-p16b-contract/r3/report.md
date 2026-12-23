**DRAFT_READY — G-P16b 계약·경우의 수 r3. 재확인 R2의 S2 3건과 S3 7건을 decisions-r3대로 모두 반영했다. 새 행은 187(단위 1 124 + 단위 2 63)이고 G16 분모는 823이다. 필수 변이는 38(27 + 11)이고, PM-21은 등가로 선언했다. 작성자 해석 4건(R3-I1~I4)은 root 확인을 요청한다. 구현·실행 0이며 자기 최종 승인 아님.**

# G-P16b 계약 r3 보고(rcy-claude-pb)

- **입력:**
  - 재확인 R2 `../review-root-r2/report.md` `71caee91…`
  - 판정 `../decisions-r3.json` `eec0f308…`, `../decisions-r2.json` `d88b463f…`
  - r2 `../r2/contract.md` `dab7a8c4…`, `../r2/cases.md` `fa937897…`
- **기준:** main 8e4e533. 단위 1 파일은 e76cf56과 blob이 같고, main.py 정책 구간은 줄만 밀렸다.
- **순서:** G-P13b c-e·c-f(REVIEW_READY) 뒤에 썼다(root 지시).
- **하위 에이전트·시험 실행:** 0. 사실 확인은 `git show 8e4e533:`로 읽었다.

## 1. 산출(`build/g-p16b-contract/r3/`)

| 파일 | sha256 | 내용 |
|---|---|---|
| `contract.md` | `8dceda0e…` | 재감사, 단위·순서·사이 동작, C-R1~C-R8, C-W1~C-W4, 결정 표, 한계 |
| `cases.md` | `6f9fe2a5…` | 공통 모형(곱 시계, 수동 FIFO, `audit_window`), 가족 10개와 분모, X-B 정의, 회귀 목록, 손 표, 필수 변이 38과 검출 행, BASE FAIL 예상, 게이트 |
| `response.md` | `5f62dd0d…` | 발견 10건의 처리, 작성자 해석 4건, 수치 변화 |

## 2. 요지

- **R2-01:** revert가 진입 generation을 되돌린다. 그래서 revert 뒤 도착한 응답은 G16 규칙을 따른다(KC-11~13, PM-37).
- **R2-02:** `_Chain.requested` 표지를 둔다. GUI는 첫 요청 때만 `chain.lock`을 잡고 세운다. 재조회 work는 lock 안에서 표지가 있으면 채택하지 않는다(RR-36 FIFO, PM-42). PM-21은 등가로 선언했다.
- **R2-03:** BROWSING 중 CONFLICT는 그림자에만 두고 revert 때 채택한다. commit은 원래 reason의 CONFLICT를 받는다(KC-05·06, PM-38).
- **R2-04·07:** `commit(implicit=True)`는 사용자 훑기 중에만 확정한다. NO_STORE는 BROWSING에 들어가지 않는다. 프로그램 선택은 닫기로 저장되지 않는다(KC-14~16, KB-43~47, PM-39·40·43).
- **R2-08·09:**
  - `enable_retry_poll`(기본 꺼짐), 시계 keyword, 인자 없는 `poll_retry()`
  - 매 notify 뒤 타이머 재설정
  - 비BROWSING revert는 무동작, 비BROWSING commit은 Enter와 같음
  - RW는 fake 시계를 쓴다
- **R2-05·06·10:**
  - 변이 정의·계수 정정, 곱 시계 모형(RB 표를 모사로 확인), BASE FAIL 예상
  - 닫기 상한 = 시작 work 1 + 대기 저장 work 수 × 약 4 s
  - 문서·사실 정정(X-B, RG FocusOut, `audit_window`, KB 초기 상태, KC 접두, 회귀 3곳, `_GUIDANCE`, R2-I2 근거)

## 3. root 확인 요청(response §3)

| ID | 해석 |
|---|---|
| R3-I1 | 재조회가 요청 전에 채택했고 표시 전에 확정되면 SAVED다. G16 시작 load와 같은 의미이고 RR-41 경계 행으로 둔다. 닫으려면 채택을 GUI 표시 시점으로 옮겨야 한다 |
| R3-I2 | 표지는 첫 요청 때만 `chain.lock` 안에서 세운다. 저장 work가 lock을 쥔 채 I/O를 하므로 GUI가 멈추는 것을 피한다 |
| R3-I3 | 암묵 확정은 마지막 browse가 user 출처일 때만 저장한다 |
| R3-I4 | 프로그램 BROWSING 문구는 "Enter를 누르면 저장합니다"다(TX-08) |

## 4. 미검증·한계

- Qt 신호·FocusOut 이유는 단위 2 착수 첫 행 RG 8에서 실측한다.
- BASE FAIL 수(RB 6, RR 43, UO 5, TX 8, KC 17)는 손 예상이고, PF·KB·RG·RW는 착수 때 잰다.
- 닫기 지연 수치는 단위 2에서 실측한다.
- 쓰기 범위는 `build/g-p16b-contract/r3/`와 `checkpoint.md`뿐이다. Git, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
