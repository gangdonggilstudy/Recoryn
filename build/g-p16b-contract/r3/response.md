# G-P16b 계약 r3 응답(작성자 rcy-claude-pb)

- **입력:**
  - 비작성자 재확인 R2 `../review-root-r2/report.md` `71caee91…`(CHANGES_REQUESTED S2 3 / S3 7, R1 13건 CLOSED)
  - root 판정 `../decisions-r3.json` `eec0f308…`
  - R2-I1~I3 수락 `../decisions-r2.json` `d88b463f…`
- **산출:** `contract.md`, `cases.md`, `report.md`(이 폴더)
- 이 응답은 비작성자 재확인을 대체하지 않는다. 자기 최종 승인은 0이다.

## 1. S2 3건

| ID | 판정(decisions-r3) | 처리 | 위치 |
|---|---|---|---|
| GP16B-R2-01 revert 뒤 응답이 :140에 걸림 | revert가 BROWSING 진입 때의 generation을 되돌린다. :140 문장을 고친다. KC +3, 필수 변이 | browse가 처음 들어갈 때 진입 generation을 기록하고, revert가 되돌린다. 우선순위 표 #4·#5를 다시 썼다. #5(generation 다름)는 정상 구현에서 도달하지 않는 방어 행이며, 이 행 때문에 변이가 드러난다. 반례 A·B와 재조회 변형을 KC-11·12·13으로 고정하고, 필수 변이 PM-37을 더했다. GD-P16b-04에 예외 한 줄을 더했다 | C-R6, C-R7, §5, cases KC·§4 |
| GP16B-R2-02 RR-36·PM-21 FIFO 불가, 실제 순서는 X 덮음 | (a) 요청 표지를 `chain.lock` 안에 둔다. 재조회 work는 표지가 있으면 채택하지 않는다. RR-36을 FIFO로 다시 쓰고 변이 "표지 무시"를 더한다. PM-21은 등가 선언 | `_Chain.requested`를 둔다. GUI는 첫 요청 때 `chain.lock` 안에서 세운다. 재조회 work는 lock 안에서 `not requested`일 때만 채택한다. RR-36을 수동 FIFO(work 실행과 전달 분리)로 다시 썼다. 변이 PM-42를 더했고, PM-21은 도달 불가 방어로 등가 선언해 필수에서 뺐다. GUI가 lock을 잡아도 멈추지 않는 근거는 §3 R3-I1·I2에 적었다 | C-R2, cases RR ③·⑤·§4 |
| GP16B-R2-03 BROWSING 중 CONFLICT 채택이 숨은 충돌을 덮음 | BROWSING 중 CONFLICT는 그림자에만 두고 revert 때 채택한다. commit은 conflicted를 유지한 채 원래 reason의 CONFLICT를 받는다. REFUSED 채택은 유지한다. 필수 변이와 KC CONFLICT×commit 행 | C-R3에 예외를 두었고, C-R7 #3에서 CONFLICT를 채택하지 않게 했다. revert가 표시할 때 채택한다. KC-05에 "save2 work가 conflicted로 CONFLICT, store.save 1회, 파일 = Z bytes"를 단언한다. KC-06에는 "revert 때 채택 → 이어진 Enter SAVED"를 단언한다. 필수 변이 PM-38을 더했다 | C-R3, C-R7, cases KC-05·06·§4 |

## 2. S3 7건

| ID | 판정 | 처리 |
|---|---|---|
| R2-04 비훑기 FocusOut·닫기 | FocusOut·닫기 확정은 BROWSING일 때만이고, 비훑기 확정은 Enter·목록 선택뿐임을 적는다. 비훑기 {Backtab, Mouse, Shortcut, close} × 저장 0 행과 변이 | `commit(implicit=True)`를 두었다. BROWSING이고 user 출처일 때만 확정하고, 아니면 무동작이다. 비훑기 Tab은 기존 U 행(`U_KEYS` Tab)이 다룬다. KB-43~46과 KC-15, 변이 PM-39(단위 2 배선)·PM-40(단위 1 조건)을 더했다 |
| R2-05 변이 정의·계수·시계 | 권고대로 고친다. 정수 tick 또는 곱 모형. BASE FAIL을 다시 적는다 | PM-01 검출을 4행으로 고쳤다(영구 busy 열 제외). PM-02a는 "부재 결과 재시도"로 다시 정의했다(RB-16·PF-16). PM-02b는 RB-15(fake read ValidationError)로 잡는다. PM-28은 RR-39를 "제출 → close → 실행 → load 0"으로 다시 정의했다. 시계는 곱 모형 `n × 0.01`로 정했다. RB 손 표를 표준 Python 모사로 확인했고, 값은 r2 표와 같다(399 등). UO BASE FAIL은 5이고, UO-15는 BASE PASS일 수 있다. 가족별 BASE FAIL 예상은 cases §5에 있다 |
| R2-06 닫기 지연 상한 | 시작된 work 1 + 대기 work 수 × 약 4 s. 단위 2에서 실측. 합치지 않음 | C-W3 문장을 고쳤다. 대기 재조회는 I/O 0이라 셈에서 뺐다. 실측은 단위 2 게이트에 두었다 |
| R2-07 NO_STORE와 프로그램 선택 | NO_STORE는 browse·commit·revert 동안 NO_STORE(행). browse 출처 표지로 프로그램 선택은 닫기로 저장되지 않음 | NO_STORE의 browse는 BROWSING에 들어가지 않는다(KC-14). `browse(source=)`를 두었고, 암묵 commit은 user 출처만 확정한다(KC-16, KB-47, 변이 PM-43). 프로그램 BROWSING 문구는 "이동하면 저장"을 빼고 "Enter를 누르면 저장합니다"로 했다(TX-08, 사실과 다른 문구 방지). X-02 "저장 0"이 유지된다 |
| R2-08 poller 없는 꼬리 | `enable_retry_poll`(기본 꺼짐). 꼬리는 poller가 붙었을 때만. 단위 2가 켠다 | C-R2와 C-R8에 넣었다. 단위 1만 공개된 사이에는 재조회도 꼬리도 없다(RR-43, 변이 PM-41) |
| R2-09 API 세부 | 기본값 있는 시계 keyword, `poll_retry`의 시계 원천 하나, 매 notify 뒤 타이머 재설정, 비BROWSING revert 무동작, commit은 Enter와 같음, RW는 fake 시계 또는 timeout 직접 발화 | `PolicyController(..., *, monotonic=time.monotonic)`. `poll_retry()`는 인자 없이 controller 시계를 쓴다(r2의 `now` 인자는 뺐다). C-W1에 매 `_show_policy` 뒤 재설정을 적었다. KC-17은 비BROWSING revert 무동작, KC-10은 비BROWSING commit이다. RW는 `partial(PolicyController, monotonic=fake)` 주입과 timeout 직접 발화를 쓴다 |
| R2-10 문서·사실 오류 | 모두 고친다 | 고친 것: X-B1~3 정의를 옮김(cases §2.4). RG-07·08(FocusOut 이유). `audit()`는 SEnv 메서드이므로 `audit_window` 함수로 옮기는 단위 2 리팩터를 적음. KB 초기 상태(v1 CPU_ONLY RESTORED). 접두 KB-C → KC. 회귀 목록에 `tests/integration/test_resource_policy.py:181`, `test_deletion_history_authority.py:681`·`:738` 추가. OBS-1 기호를 `_GUIDANCE["RESOURCE_POLICY_UNVERIFIED"]`(ai_bridge.py:49-54)로 정정. R2-I2 근거를 고침(숨은 SAVED는 알려진 적이 없다는 사실 인정, 알림 0의 이유는 Escape가 앞선 확정 결과를 알리지 않게 하려는 것) |

## 3. 작성자 해석(root 확인 요청)

| ID | 해석 | 이유와 영향 |
|---|---|---|
| **R3-I1** | 재조회 work가 요청 **전에** 이미 채택했고 그 결과가 표시되기 **전에** 사용자가 확정하면, save1은 채택된 revision으로 비교해 SAVED가 된다(RR-41 경계 행) | (a)는 "요청 뒤 채택"만 막는다. 이 순서는 G16 시작 load와 같은 의미다(worker가 관측한 것은 관측으로 본다, start work 안 `chain.adopt`). 닫으려면 재조회 채택을 GUI 표시 시점으로 옮겨야 한다. 그러면 표지 없이도 두 순서가 닫히지만 판정 (a)와 구조가 달라지고, PM-42는 등가가 된다. root가 닫기를 고르면 RR-41 기대를 CONFLICT/UNOBSERVED로 바꾸고 변이를 다시 정한다 |
| **R3-I2** | 요청 표지는 GUI가 **첫 요청 때만** `chain.lock`을 잡고 세운다. 그 뒤 요청은 lock을 잡지 않는다 | 저장 work는 lock 안에서 store I/O(최대 약 4 s)를 하므로, 매 요청마다 lock을 잡으면 GUI가 멈출 수 있다. 첫 요청 전에는 lock을 짧게만 잡는 load·재조회 work뿐이다. 표지는 다시 내려가지 않고 일정도 첫 요청에서 끝나므로, 첫 요청 뒤의 표지는 의미가 없다. RR-36에서 GUI lock 획득 1회를 단언한다 |
| **R3-I3** | 암묵 확정(FocusOut·닫기)은 **마지막** browse가 user 출처일 때만 저장한다 | 프로그램 선택은 production에 0이다. 사용자 훑기 뒤 프로그램 선택이 오면, 마지막 값은 사용자가 고르지 않은 값이므로 암묵 저장하지 않는다. 명시 확정(Enter·목록)은 출처와 무관하게 저장한다 |
| **R3-I4** | 프로그램 BROWSING의 문구는 "Enter를 누르면 저장합니다"다(TX-08) | R2-07 규칙 아래에서 "다른 곳으로 이동하면 저장합니다"는 사실이 아니다. 문구 행이 1개 는다 |

## 4. 수치 변화

- **분모:** r2 167 → r3 187(단위 1 111 → 124, 단위 2 56 → 63). G16은 803 → 823이다.
  - 단위 1 +13: RB +2(15·16), RR +3(41·42·43), TX +1(08), KC +7(11~17)
  - 단위 2 +7: KB +5(43~47), RG +2(07·08)
- **필수 변이:** 32 → 38.
  - 단위 1 23 → 27: −PM-21, +PM-37·38·40·41·42
  - 단위 2 9 → 11: +PM-39·43
- 선택 변이 PM-44~47을 적었다.
- 정의를 고친 변이: PM-01·02a·02b·28
