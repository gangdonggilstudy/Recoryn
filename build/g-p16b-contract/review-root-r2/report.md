CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 3 / S3 7

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, root가 반환 본문을 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 판정, 발견, 반례, 권고는 반환 본문 그대로다. root 판정은 `build/g-p16b-contract/decisions-r3.json`이다.

# G-P16b 계약 r2 비작성자 재확인 R2 (root 대리)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root(rcy-claude04)를 대리하는 하위 에이전트의 비작성자 재확인이다. 작성자는 rcy-claude-pb이고, 검토자는 작성자가 아니다. 같은 Claude끼리의 검토라 D06 예외다 |
| 기준 | main `8e4e533843b2…`(계약 기준 `e76cf5630f30…`) |
| 대상(raw sha256) | `r2/contract.md` `dab7a8c48681c68a…`, `r2/cases.md` `fa93789749395478…`, `r2/response.md` `9fe69e3eb3651543…`, `r2/report.md` `80d4dab5bafa0824…` |
| 입력 | R1 `b3f6b2d7…`, decisions-r1 `d6f3ac10…`, decisions-r2 `d88b463f…`(R2-I1~I3 수락) |
| 방법 | 읽기 전용. 시험, Git 쓰기, 네트워크, herdr는 모두 0이다 |

## 1. 기준 동일성(e76cf56 → 8e4e533)

- 단위 1 파일 6개(`device_policy.py`, `_safe.py`, unit·integration·ui 시험, g16 문서)의 blob이 두 commit에서 같다.
- `main.py`의 정책 구간은 LF sha가 같다(`6524b177…`, `3f2007df…`). 행 번호만 밀렸다: :210→:224, :362-363→:377-378, :1347→:1441, :1375→:1468, `policy.close()` :1620.

## 2. R1 발견 14건 판정

| R1 | 판정 | 근거 |
| --- | --- | --- |
| R1-01 | **CLOSED**. 원 반례는 이제 불가능하다. FIFO 변형은 R2-02로 넘긴다 | contract.md:56(일정은 `_ticket == 0`일 때만), :62(요청하면 즉시 취소), :66(worker guard) |
| R1-02 | **CLOSED**. 원 반례는 이제 불가능하다. 새 변형은 R2-01·R2-03으로 넘긴다 | contract.md:138(BROWSING 행), :142-147 |
| R1-03 | **CLOSED**. API 세부는 R2-09로 넘긴다 | contract.md:33-34, :71-73, :113-121, :151 |
| R1-04 | **CLOSED** | contract.md:88-91, UO-15. 손 추적 결과 SAVED 1회 |
| R1-05 | **CLOSED** | RW 8행, PM-19가 분모 안, X-03 spy |
| R1-06 | **CLOSED** | contract.md:46-52 |
| R1-07 | **CLOSED** | contract.md:97-105, cases.md:41 |
| R1-08 | **CLOSED** | 영향 목록을 원문과 대조했다. 필수 keyword는 :78 |
| R1-09 | **CLOSED** | contract.md:92, :151-163, TX 7행 |
| R1-10 | **CLOSED** | 일시·영구 code 7개가 load의 UNAVAILABLE code 전부와 같다 |
| R1-11 | **CLOSED**. 세부는 R2-05로 넘긴다 | cases.md:14-20, :118 |
| R1-12 | **CLOSED**. 비훑기 전제는 R2-04로 넘긴다 | contract.md:122-128 |
| R1-13 | **CLOSED**. 문서 세부는 R2-10으로 넘긴다 | cases.md:9-12, :216, :226 |
| R1-14 | **OPEN → R2-06(S3)** | 닫힘 flag는 반영됐다. 상한 수치가 틀렸고 PM-28 검출 행이 맞지 않는다 |

## 3. 분모·ID·변이

- **분모.** 다시 계산한 값이 모두 일치한다.

  | 단위 | 가족별 계산 | 합 |
  | --- | --- | --- |
  | 단위 1 | RB 4×3+2 = 14, RR 2×6×2+5×2+2+4 = 40, UO 6×2+3 = 15, PF 5×3+1+1 = 17, RT 3×2+2 = 8, TX 3+2+2 = 7, KB-C 4×2+2 = 10 | 111 |
  | 단위 2 | KB 4×9+2+1+1+2 = 42, RG 6, RW 2×2×2 = 8 | 56 |
  | 합계 | 167(G16 803) | |

- **ID.** 충돌은 0이다.
- **필수 변이.** 32개(단위 1 23, 단위 2 9)이고 중복은 0이다. R1이 요구한 9개(PM-20~28)가 모두 있다.
- **검출 행에 문제가 있는 변이.**
  - PM-21: 도달 가능한 동작으로는 등가다(R2-02).
  - PM-02a·02b·28: 경로가 맞지 않는다.
  - PM-01: 계수가 틀렸다(R2-05).
- **빠진 변이.** 다음 셋이 없다.
  - BROWSING 중 CONFLICT를 즉시 채택하는 변이
  - revert 뒤 응답을 폐기하는 변이
  - 비훑기 FocusOut·닫기 commit 변이

## 4. 단위·API·작성자 해석

- **파일 집합.** 닫혀 있다. 두 단위 모두 `_tick`과 `ai_bridge`를 건드리지 않는다.
- **단위 1만 공개된 사이.** 사이 동작은 G16과 같다(`activated`가 commit). 다만 Qt 신호 사실은 RG 실측 대상이다.
- **API.** `next_retry_at`, `poll_retry`, `browse`, `commit`, `revert`, `status_text(*, reason, retrying)`가 정해졌다. 세부 공백은 R2-09에 적었다.
- **R2-I1.** production에서 일관되고 안전하다. 남은 문제는 R2-07이다.
- **R2-I2.** 안전하다. 다만 근거 문구가 틀렸다(R2-10).
- **R2-I3.** 훑기 중 도착 응답에는 일관된다. revert 뒤 도착 응답에서는 반대로 동작한다(R2-01). GD-P16b-04 문구에 예외 한 줄이 필요하다.

## 5. 신규 발견

| ID | 심각도 | 요약 |
| --- | --- | --- |
| GP16B-R2-01 | S2 | revert 뒤 도착한 load·save·재조회 응답이 :140에 걸린다. 그 결과 상태가 SAVING·LOADING으로 고착되고, 복원이 빠지고, 거짓 문구가 남는다 |
| GP16B-R2-02 | S2 | RR-36·PM-21은 FIFO 순서로 구성할 수 없다. 실제로 가능한 순서(재조회 제출 → 저장 요청)에서는 사용자가 보지 못한 X를 덮는다 |
| GP16B-R2-03 | S2 | BROWSING 중 CONFLICT 응답의 사슬 채택 규칙(:88·:138)이 KB-C 기대(cases:150)와 모순된다. 숨겨진 충돌을 확정으로 덮는 경로가 열린다 |
| GP16B-R2-04 | S3 | 훑기 없는 FocusOut·닫기는 확정하지 않는다는 전제가 적혀 있지 않다. 비훑기 행이 0이다 |
| GP16B-R2-05 | S3 | PM-01·02a·02b·28 검출 행과 계수가 맞지 않는다. UO BASE FAIL은 5일 수 있다. fake 시계 산술이 미정이다 |
| GP16B-R2-06 | S3 | 닫기 지연 상한 "최악 약 4 s"가 틀렸다. 대기한 work가 있으면 8 s 이상이다 |
| GP16B-R2-07 | S3 | NO_STORE 창의 browse·commit·revert가 미정이다. R2-I1과 C-W3을 함께 쓰면 프로그램 선택이 닫을 때 저장된다 |
| GP16B-R2-08 | S3 | 단위 1만 공개된 사이에는 poll하는 쪽이 없다. 그런데도 "잠시 뒤 다시 확인합니다"가 표시된다 |
| GP16B-R2-09 | S3 | 단위 2용 API 세부가 비어 있다: 시계 주입과 생성자 호환, 시계 원천, 타이머 재설정 계기, 비BROWSING commit·revert, RW의 실제 시간 회피 |
| GP16B-R2-10 | S3 | 문서·사실 오류: X-B 정의 누락, RG FocusOut, UEnv의 audit(), KB 초기 상태, 접두사 겹침, 회귀 목록, OBS-1 기호, R2-I2 근거 |

**R2-01 반례 A(save).**
1. RESTORED(GPU)에서 ↓ AUTO를 고르고 Enter를 누른다. save1(generation g)이 시작된다.
2. ↓ CPU를 누른다. BROWSING(g+1)이 된다.
3. Escape를 누른다. current는 AUTO, 표시는 SAVING이다.
4. SAVED(AUTO)가 도착한다. generation이 달라 :140이 적용된다.

결과: "AUTO · 저장 중"이 고착된다.

**R2-01 반례 B(load).**
1. LOADING에서 ↓ GPU를 누르고 Escape를 누른다.
2. RESTORED(AUTO)가 도착하지만 :140이 적용된다.

결과: 복원이 빠진다.

**R2-01 재조회 변형.** worker는 X를 이미 채택했다. 그래서 이후 Enter가 보이지 않은 X를 덮는다.

**R2-01 권고.**
- revert가 BROWSING 진입 때의 generation을 되돌리게 한다. 또는 동등하게 "훑기가 없었던 것처럼 G16 규칙으로 처리"한다.
- :140 문장을 고친다.
- KB-C에 "revert 뒤 도착" 3행을 더하고, 필수 변이도 더한다.

**R2-02 실제로 가능한 순서.**
1. 시작 load가 LOCK_TIMEOUT으로 끝난다.
2. t0+5에 재조회가 제출된다.
3. work가 끝나기 전에 사용자가 A를 확정한다. 일정은 취소된다.
4. 재조회 work가 adopt(rX)를 한다.
5. save1이 X를 덮고 SAVED가 된다.

**R2-02 권고.**
- **(a)** 요청 표지를 `chain.lock` 안에 둔다. 재조회 work는 그 표지가 있으면 채택하지 않는다. 그러면 save1이 UNOBSERVED CONFLICT가 된다. RR-36을 FIFO 순서로 다시 쓰고, 변이 "요청 표지 무시"를 더한다.
- **(b)** G16 LOADING 의미를 따른다. RR-36의 기대를 SAVED로 고친다.
- 어느 쪽이든 PM-21은 등가로 선언하거나 white-box로 명시한다.

**R2-03 반례.**
1. Enter로 save1을 보낸다.
2. 다른 앱이 Z를 쓴다.
3. save1이 CONFLICT가 된다.
4. 훑는 중에 CONFLICT가 도착한다. GUI가 adopt(rZ)를 해 conflicted가 False가 된다.
5. Enter를 누르면 save2가 Z를 덮는다.

**R2-03 권고.**
- BROWSING 중 CONFLICT 채택은 보류하고 그림자에만 기록한다.
- revert로 그 CONFLICT가 표시될 때 채택한다.
- commit은 conflicted를 유지한 채 CONFLICT를 받는다.
- REFUSED 채택은 쓰기를 만들지 않으므로 유지한다.
- 필수 변이를 더하고, KB-C CONFLICT×commit 행으로 검출한다.

**R2-04 권고.**
- "FocusOut·닫기 확정은 BROWSING일 때만이다. 훑기 없는 확정은 Enter와 목록 선택뿐이다"를 계약에 적는다.
- 비훑기 {Backtab, Mouse, Shortcut, 닫기} × 저장 0 행과 변이를 더한다.

**R2-05 세부.**
- PM-01: 영구 busy 열은 읽기에 닿지 않는다.
- PM-02a: UO 부재 행은 save·reset 경로다. FNF는 None으로 바뀐다. 변이를 "부재 결과 재시도"로 다시 정의하고, load 부재 행(read 1, sleep 0)으로 잡는다.
- PM-02b: C-R4는 읽기 전에 거부한다. fake io read의 ValidationError load 행이 필요하다.
- PM-28: "poll_retry 제출 → close() → worker 실행 → store 0" 행이 필요하다.
- UO-15는 BASE에서도 PASS할 수 있다.
- fake 시계는 sleep 횟수 × 0.01 곱이나 정수 tick으로 계산한다. 누적 덧셈을 쓰면 sleep이 400이 된다.

**R2-06 권고.**
- 상한을 "시작된 work 1개 + 대기한 work 수 × 약 4 s"로 고친다. 또는 대기 저장을 마지막 하나로 합친다.
- 수치는 실측한다. 녹음 영향은 없다(recorder.close가 먼저 돈다).

**R2-07 권고.**
- NO_STORE는 browse·commit·revert 동안 NO_STORE로 유지하고, TX 또는 KB-C 행 1개로 고정한다.
- 프로그램 선택의 닫기 저장은 둘 중 하나로 정한다: 문서에 적거나, browse에 출처 표지를 둔다.

**R2-08 권고.**
- 단위 2가 부르는 활성화 API를 둔다(기본 꺼짐). 또는 꼬리 문구를 단위 2로 옮긴다.

**R2-09 권고.**
- 시계는 기본값 있는 keyword로 주입해 기존 생성자 호출을 유지한다.
- `poll_retry(now)`와 controller 시계를 한 원천으로 둔다.
- 타이머 재설정 계기를 정한다(예: 매 notify 뒤).
- 비BROWSING일 때 revert는 무동작, commit은 그 동작을 명시한다.
- RW는 fake 시계나 timeout 직접 발화로 실제 시간을 피한다.

**R2-10 세부.**
- X-B1~3 정의는 r1에만 있다.
- RG에 FocusOut 행이 없다.
- audit()는 SEnv 메서드다.
- KB 초기 파일이 미정이다.
- `G16B-KB-`/`G16B-KB-C-` 접두사가 겹친다.
- 회귀 목록에서 `test_resource_policy.py:181`, `test_deletion_history_authority.py:681`·`:738`이 빠졌다.
- OBS-1은 `_GUIDANCE`(ai_bridge.py:49-54)다.
- R2-I2 근거: SAVING은 알림 없이 emit되므로 숨은 SAVED는 한 번도 알려지지 않았다.

## 6. 안전

- 비밀, 네트워크, 녹음 경로의 새 경로는 0이다.
- R2-02와 R2-03은 보지 못한 설정을 확정으로 덮는 경로다. 그래서 계약에서 이 둘을 닫기 전에는 단위 1 착수를 권하지 않는다.

## 7. 한계

- 시험을 실행하지 않았다. 반례는 손 추적이다.
- Qt 신호 사실은 지식에 근거한다. RG 실측이 필요하다.
- 시간 예산과 BASE FAIL 수는 실측하지 않았다.
- R2-I1~I3 수락을 전제로 검토했다.
