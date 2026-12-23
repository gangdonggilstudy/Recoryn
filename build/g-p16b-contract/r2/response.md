# G-P16b 계약 r2 응답(작성자 rcy-claude-pb)

- **입력:** 비작성자 검토 R1 `../review-root-r1/report.md` `b3f6b2d7…`(CHANGES_REQUESTED S2 5 / S3 9), root 판정 `../decisions-r1.json` `d6f3ac10…`
- **산출:** `contract.md`, `cases.md`, `report.md`(이 폴더)
- 이 응답은 비작성자 재확인을 대체하지 않는다. 자기 최종 승인은 0이다.

## 1. S2 5건

| ID | 처리 | 위치 |
|---|---|---|
| GP16B-R1-01 재조회가 저장 뒤 conflicted를 지움 | 재조회 일정은 "시작 뒤 save·reset 요청 0"일 때만 둔다. 요청 즉시 취소한다. worker 쪽 채택은 `chain.lock` 안에서 `revision is None and not conflicted`일 때만 한다. 반례 행 RR-35·36과 변이 PM-20·21을 더했다 | contract C-R2, cases RR ③·§4 |
| GP16B-R1-02 훑기와 늦은 응답의 우선순위 | 우선순위 표를 두었다: BROWSING 중 응답은 파일 쪽만 갱신하고 그림자 상태를 계산하며, 표시와 알림은 0이다. SAVED·RESTORED는 generation이 그대로일 때만 표시한다. 끝낼 때의 규칙(commit·revert)도 정했다. KB-C 진행 중 응답 축 8행(+2)과 변이 PM-22·29를 더했다 | C-R6·C-R7, cases KB-C·§4 |
| GP16B-R1-03 단위 파일 집합 | 단위 1이 `device_policy.py` 전체를 가진다(store, controller 상태기계, 재조회 일정 API `next_retry_at`/`poll_retry`, 훑기·확정 API `browse`/`commit`/`revert`, 문구, 우선순위). 단위 2는 main.py 배선만 맡고 단위 1 공개에 의존한다 | contract §2·§4 |
| GP16B-R1-04 확인 재설정이 헛돎 | CONFLICT와 REFUSED 응답의 `current`를 모두 사슬에 채택한다. CONFLICT/UNOBSERVED에서 current가 INVALID·FUTURE이면 해당 상태로 표시해 "다시 선택하면 저장합니다"를 쓰지 않는다. 연쇄 행 UO-15와 PM-23을 더했다 | C-R3, cases UO |
| GP16B-R1-05 UI 배선 가족 | 단위 2에 RW 8행(재조회 결과 × 창 × 선택)을 둔다. PM-19가 분모 안에서 검출되고, X-03 spy로 AI 작업 0을 실제 창에서 본다 | C-W1, cases RW |

## 2. S3 9건

| ID | 처리 |
|---|---|
| R1-06 C-R1 범위 | 재시도는 load 경로에만 둔다. 잠금을 쥔 채 관측함을 적었다. 공유 위반과 ACL 거부가 모두 PermissionError라 READ_BUSY에 함께 든다는 것과 3회 뒤 정지를 적었다. save·reset 사전 관측 거부 행 RB-13·14를 더했다. deadline은 둘이고 공유 변이는 PM-25다 |
| R1-07 PF 자리 | 축을 {LOCALAPPDATA, Recoryn, preferences, 설정 파일 자리, 잠금 자리} × 3 + 대조 1 + 비로컬 lstat 0 1 = 17로 넓혔다. 잠금 자리 디렉터리의 LOCK_TIMEOUT 오분류를 PATH_UNSAFE로 고친다(PM-24). UO 위치 행은 PATH_NOT_LOCAL(fake drive)로 바꿨다 |
| R1-08 영향 목록·서명 | 목록을 integration 285·372·498·506·521, ui 700으로 고쳤다(611 제외, 498 추가). `observed_revision`은 기본값 없는 필수 keyword다 |
| R1-09 문구 전달·대기 저장 reason | `status_text(..., *, reason, retrying)`로 전달 경로를 정했다. 대기 저장 CONFLICT는 사슬이 기억한 원래 reason을 쓴다(PM-27). 문구 손 리터럴 가족 TX 7행을 더했다 |
| R1-10 RR 정의 | 기준 시각 t0와 5·15·45 간격을 손 시계표로 정했다. 영구 code 5개를 전부 넣었다. 재조회 결과의 영구 분할과 선택 종류 {없음, 훑기}를 두었다. 확정은 ③에서 일정 취소로 따로 다룬다. 실제 store 행 RR-40으로 PM-03을 잡는다 |
| R1-11 oracle 정밀도 | fake 시계 모형(sleep에서만 전진, `>=` 판정, 199/200 경계)을 정했다. "쓰기 0"은 io 계수로, 원본 보존은 replace 시점 snapshot으로 본다. PM-08 계수를 고쳤다(save RESTORED 2, INVALID reset 1, UO-13). UO BASE FAIL은 손 계산 6행이다 |
| R1-12 C-R6 입력 | 닫힌 Enter는 `PolicyComboBox`가 직접 확정한다. 훑기 없는 Enter = 현재 값 확정(멱등). FocusOut 이유는 Tab·Backtab·Mouse·Shortcut만 확정이다. Escape는 되돌린다. busy 검사 뒤 닫기 확정이다. KB 착지 값 손 표를 두었다. RG에 닫힌 Enter → `activated` 0, Space·F4 → 열림 행을 더했다. `POLICY_DESCRIPTION`은 확정 저장 뒤에도 사실이라 그대로 둔다 |
| R1-13 GD-08 오기·시간·게이트·ID | RR은 UI가 아님을 고쳤다. 시간은 착수 첫 실행에서 다시 재 기준값으로 적는다. 정확 tree CRLF 전체 회귀·coverage 게이트(HEAVY)를 더했다. ID ↔ tuple 손 목록과 census를 두었다 |
| R1-14 닫기 지연 | 재조회 work는 시작할 때 닫힘 flag를 보고 I/O 없이 끝난다(PM-28, RR-39). 닫기 지연 상한은 시작된 저장 1회, 최악 약 4 s다(C-W3) |

## 3. 결정과 순서·후속

- **결정 GD-P16b-01~09:** decisions-r1대로 검토 §5 조건부 권고를 그대로 채택했다(contract §5).
- **공개 순서:** G-P16b-1은 지금의 main.py 사슬이 main에 오른 뒤다. G-P16b-2는 GS-P01c와 G-P16b-1 뒤다(contract §2).
- **OBS-1:** `ai_bridge._ANNOUNCEMENT_TEXT["RESOURCE_POLICY_UNVERIFIED"]`의 낡은 안내는 후속 DEF-G16-GUIDE로 기록했다(contract §2, 이 단위 파일 밖).

## 4. 작성자 해석 3건(root 확인 요청)

| ID | 해석 | 이유와 영향 |
|---|---|---|
| **R2-I1** | 복원이 아닌 프로그램 선택(`select(user=False)`, 시험의 `setCurrentText`)도 BROWSING으로 둔다 | R1-02의 "SAVED·RESTORED는 generation이 그대로일 때만"을 지키면서 상태 표시를 닫으려면 비확정 값 변화에 하나의 상태가 있어야 한다. production의 비복원 프로그램 선택은 0이다(main.py의 `setCurrentText`·`setCurrentIndex`는 복원 guard뿐). 영향: X-02 기대(RESTORED → BROWSING). resource_policy·gpu_runtime 시험 14곳은 정책 상태를 단언하지 않는다(grep 0) |
| **R2-I2** | revert 뒤 그림자가 SAVED이면 알림 0이다. 긴급 상태는 ASSERTIVE 1, 훑기 동안 알리지 않은 RESTORED는 POLITE 1이다 | 이미 확정한 결과의 재진술을 피하고, 숨겨진 실패·복원은 한 번 알린다 |
| **R2-I3** | revert의 목표는 "훑기가 없었다면 보였을 상태"다. 훑기 중 load·재조회 RESTORED는 origin을 대신한다 | LOADING 중 훑다가 Escape하면 안전 기본이 아니라 복원 값으로 간다. 저장 응답은 origin을 바꾸지 않는다 |
