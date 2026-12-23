# G-P16b-2 AI 실행 정책 선택 UI 배선 검토

G16 단위 2는 AI 실행 정책 콤보를 main.py에 배선한다(계약 r3 C-W1~C-W4). 목록을 훑는 동안은 저장하지 않고, 확정 입력(Enter, 목록 선택, Tab·마우스·단축키 초점 이동, 창 닫기)에서만 저장한다. 설정 파일을 읽지 못해 정책을 확인할 수 없으면 '잠시 뒤 다시 확인합니다'를 보이고 타이머로 다시 확인한다. 창을 닫으면 훑던 값을 확정하고 재조회 타이머를 멈춘다. 시작된 저장과 대기 저장은 기존 shutdown 순서에서 끝난다. r2는 검토 R1의 지적을 고쳤다: 타이머가 예약보다 일찍 만료되면 같은 규칙으로 다시 건다(RV-01). 재설정이 허용된 상태에서 초점이 재설정 버튼으로 가면 암묵 저장을 건너뛴다(RV-02). 시험 단언을 보강하고 닫기 지연을 실측했다(RV-03~06). 단위 1(G-P16b-1)의 저장 규칙(보지 못한 설정 파일을 덮지 않음)은 그대로다.

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다. 검토 R1 원문 첫머리의 인용 메모는 오케스트레이터가 하위 에이전트의 반환 전문을 저장하며 붙인 것이다.

- 검토 R1: root가 띄운 비작성자 하위 에이전트가 r1을 검토했다. CHANGES_REQUESTED, S2 1건(RV-01 재조회 타이머 조기 만료 뒤 재무장 없음)과 S3 5건이다.
- 검토 R2: rcy-claude-p9가 r2를 재확인했다. ACCEPTABLE이고 열린 발견 0이다.
- r1 작성자는 rcy-claude-pa, r2 변경분 작성자는 rcy-claude-p8이다(판정 decisions-r8로 재배정). 검토자는 둘 다 아니다. 모두 Claude이므로 D06 예외다.
- 이 commit은 UI-S3-AB 위에 쌓는다. main.py에서 두 단위의 변경 영역은 겹치지 않는다.
- 아래 작성자 증거의 `r2/report.md`는 HEAVY 결과 절(§9)을 덧붙인 판이다. 덧붙이기 전 판은 `5ef095dc…`(p9 R2가 대상으로 적은 판)이다.
- 작성자 실행: G16 3파일 LF·CRLF, 통합 692, 변이(필수 15), 그리고 UI-S3-AB와 묶은 tree에서 `tests/ui` 전체 LF·CRLF 4,334/4,334다. 전체 suite는 이 commit의 CI가 맡는다.

- 검토 R1(root 하위 에이전트, r1 대상, CHANGES_REQUESTED S2 1 / S3 5): `build/g-p16b-2/review-root-r1/report.md` SHA256 `e79c395e45c1af8b94e82819feca4725726b2019db2088928c675d70981d0031`.
- 검토 R2(rcy-claude-p9, r2 대상, ACCEPTABLE 열린 발견 0): `build/g-p16b-2/review-p9-r2/report.md` SHA256 `2cce65094b4b17930e4c1106b75eefb60c6002de68532a682da95f611f9c7a24`.
- 작성자 증거와 판정: `build/g-p16b-2/report.md` `4d5ff8f600be181f87d5f30ad7e39f3a99e292e3b921a167aff549aae0e27301`, `build/g-p16b-2/r2/report.md` `5f98351a76d968ad016ce7c7b8969976ece90899e73572bcac8cd981c9c6c5fb`, `build/g-p16b-2/heavy/README.md` `bafe3004bf6db08e2ebf5f863e6a19629fccfee43aefaa83467742cab9750f13`, `build/g-p16b-contract/decisions-r7.json` `7c368ef348f0edb0400503e993bc480ad991ba128fa42ff758eef332d25440f3`, `build/g-p16b-contract/decisions-r8.json` `55cbff2fbb6ec6a3bc2ce7805d869fc1e9f2e29e4b56802c98ec04379ae69037`.
- 사례 문서는 부모 commit 문서 bytes 뒤에 이 단위의 절(§13)만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/main.py `ebefae1850f7eeb0ee968199b04feb4f11f4ad5dc2f6ace0f28579eed9633ae5`
  - tests/ui/test_device_policy_ui.py `bae76f32dd17863ee34040d353da90d9c946f3f172a65c3c8d26af5cc9085ada`
  - docs/testing/g16-device-policy-cases.md `7b336e255bc415cc83590e7cc11714dc601374a7d7aa2a2cfa04ed1a145865fd`

## 검토 R1(root 하위 에이전트, r1 대상, CHANGES_REQUESTED S2 1 / S3 5) 원문

CHANGES_REQUESTED — S0 0 / S1 0 / S2 1 / S3 5. GP16B2-RV-01(S2): 재조회 타이머가 controller 시계의 예약 시각보다 먼저 만료되면 `poll_retry()`가 False를 돌려준다. 그 뒤 아무도 타이머를 다시 걸지 않아 재조회가 멈추고, "잠시 뒤 다시 확인합니다"가 계속 보인다. 재현했고, 이 PC의 실제 QTimer에서 조기 만료도 실측했다.

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 전문을 저장했다. 증거 hash를 root가 대조했다(`probes/run_review.py` 871335ad…, `probes/test_zz_review_probe.py` bd3c47fa…, `runs/probes.jsonl` 5f7f0d1c…, `runs/run.log` c3c3c17c…, `runs/junit.xml` 8a584976…, tests 332 failures 0). 아래 본문은 반환 전문 그대로다. root 판정은 `build/g-p16b-contract/decisions-r7.json`이다.

# G-P16b-2 비작성자 검토 r1(root 하위 에이전트, rcy-claude04 배정)

## 0. 대상·근거·방법

- **대상:** `build/g-p16b-2/report.md` `4d5ff8f6…` REVIEW_READY(작성 rcy-claude-pa)
  - 후보: `main.py` `2dcb9cdc…`, `test_device_policy_ui.py` `c716d989…`, g16 문서 `68ff2541…`
  - `sha256.txt` 67줄을 다시 계산했고 모두 일치한다. `spec-exact3-gp16b2.json`의 BASE와 3경로 hash도 같다.
- **근거:** 계약 r3 `contract.md` `8dceda0e…`, `cases.md` `6f9fe2a5…`; decisions-r1~r6(r4 `1179c211…`, r5 `6472ba4c…`, r6 `619ff226…`); 봉인 `case-space.md` `60d67307…`
- **BASE:** main `ad4a7b1`(지금 HEAD와 같다)
- **읽은 것:** main.py diff 전체(검토자가 `git show ad4a7b1:`로 다시 만든 diff가 작성자의 `diffs/main.py.diff`와 같다), 시험 diff 전체, ad4a7b1 `device_policy.py`의 controller, 문서 §13 전체, 변이 11개의 정의와 `runs/ad-mut-*` junit 실패 행, `ad-basefail`과 게이트들의 `summary.json`(base_product, overlay hash)
- **재현(가벼움, 한 프로세스):** 실행 전 여유 RAM 9.59 GB, commit 5.56 GB. scratch는 `git archive ad4a7b1`에 후보 코드 2파일을 덮었고 `recoryn.__file__`가 사본 안인지 단언했다. ① Qt 타이머 측정(P4) ② G16 UI 파일 전체 + 검토 probe 4행(P1~P3). 결과 332 passed(후보 328 + probe 4), 25.29 s. tests/ui 전체와 변이 묶음은 돌리지 않았다. scratch는 삭제했다.
- **증거(`build/g-p16b-2/review-root-r1/`):** `probes/run_review.py`, `probes/test_zz_review_probe.py`, `runs/probes.jsonl`, `runs/run.log`, `runs/junit.xml`

## 1. 질문별 판정

| # | 질문 | 판정 |
|---|---|---|
| 1 | main.py diff가 C-W1~C-W4 그대로이고, 정책 블록 밖 변경이 0인가 | **조건부 PASS.** 바뀐 곳은 import 2줄, `PolicyComboBox`, 생성자의 정책 초기화, `_build`의 신호 연결 2줄, `_show_policy` 꼬리와 새 메서드·슬롯, closeEvent 2줄이다. 그 밖은 0이다. 닫힌 콤보의 Enter·Escape를 이제 소비하지만 부모·QAction에 Enter·Escape 처리가 없으므로(grep) 동작 차이는 0이다. 다만 C-W1 만료 경로가 False를 처리하지 않는다 → RV-01 |
| 2 | 정책 불변식 | **PASS(약화 없음).** 저장·복원은 X-01의 `run()` 경로로 확인된다. 안전 실패 CPU_ONLY는 단위 1 그대로다. 네트워크·모델·비밀의 새 경로는 0이다. 모든 저장이 controller → store 규칙을 거치므로 G-P16b-1의 미관측 덮기 금지는 약해지지 않았다. 단 RW-04·08의 해당 단언은 판별력이 없다(RV-04) |
| 3 | U 45·X-01 재기대 | **계약의 직접 귀결이며 약해진 oracle이 아니다**(cases r3 §2.3). 기존 단언은 하나도 빠지지 않고 Enter 뒤로 옮겨졌고 중간 단언이 더해졌다. gated 경로의 "SAVING 표시, 호출 불변"도 유지된다 |
| 4 | oracle 독립 | **PASS.** TAIL·SHOWN·NOTE·v1·said·browsing·KB_LAND와 간격 5000/15000/45000 ms가 모두 손 리터럴이다 |
| 5 | 변이 | **11/11 KILLED.** 각 junit 실패 행에 봉인한 검출 행이 들어 있다. PM-18만 9행 중 4행이며 문서에 적혀 있다. 원인은 RV-03 |
| 6 | 문서 = main bytes + 한 절 | **PASS.** 후보 앞 118,948 bytes가 ad4a7b1 blob(`417967da…`)과 cmp로 같다. 뒤는 `\n## 13.` 한 절(### 13.1~13.9)뿐이고 끝 개행이 있다 |
| 7 | 겹침 | **hunk 겹침 0.** UI-S3-B는 봉인한 BASE가 이 후보(2dcb9cdc)이고 `_tick :1680`과 `run() :1782`를 이 후보 기준 줄 번호로 적었다. RV-01을 고치면 `_policy_poll`(:1570) 뒤의 줄이 밀리므로 UI-S3-B가 이미 계획한 추록이 필요하다. `pause_resume :694`는 영향이 없다. OBS-AIB-01 r4는 ai_bridge.py와 새 시험 파일만 바꾸므로 겹침이 0이다 |

## 2. 발견

| ID | 심각도 | 요약 |
|---|---|---|
| **GP16B2-RV-01** | **S2** | 조기 만료 → `poll_retry()` False → 재무장 없음 → 재조회 정지, 거짓 꼬리 "잠시 뒤 다시 확인합니다" |
| GP16B2-RV-02 | S3 | INVALID를 훑는 중 재설정 버튼으로 초점이 가면 암묵 commit이 먼저 돈다. 첫 마우스 클릭이 사라지고, Tab은 버튼을 건너뛴다. 실제 창에서 R3-03 경로에 닿지 않는다 |
| GP16B2-RV-03 | S3 | KB 확정 끝 28행이 훑기 직후 상태를 단언하지 않는다. 그래서 KB 47행 중 29행이 BASE에서도 PASS하고, PM-18은 9행에서 4행으로 줄었다 |
| GP16B2-RV-04 | S3 | RW-04·08의 "an unobserved save never overwrites"는 같은 bytes(GPU = GPU)를 비교해 덮어쓰기를 판별하지 못한다 |
| GP16B2-RV-05 | S3 | C-W3 닫기 지연 실측(계약 §4 "수치는 단위 2에서 실측", cases §6 게이트) 기록이 없다 |
| GP16B2-RV-06 | S3 | 시험 :1011 주석 "g16 document section 12"는 §13이어야 한다 |

### RV-01(S2) 재조회 타이머 조기 만료

- **코드:** 후보 main.py :1570-1572 `_policy_poll`은 `if not self._closing_requested: self.policy.poll_retry()`다. device_policy.py :724는 `if self._clock() < due: return False`이고 제출도 notify도 없이 `_due`가 남는다. 타이머는 `_show_policy` 안에서만 다시 걸리므로 다음 notify까지 꺼져 있고, `next_retry_at()`이 남아 꼬리 문구가 유지된다.
- **재현 P1(실제 창, fake 시계):** UNAVAILABLE/LOCK_TIMEOUT, 예약 105.0에서 104.999에 single-shot 만료를 모사했다. 결과: 타이머 비활성, next_retry_at 105.0, load 1, 문구 불변. 시계를 300.0으로 옮겨도 load 1, UNAVAILABLE이고 꼬리가 유지된다.
- **재현 P4(이 PC, 실제 QTimer, offscreen):** coarse 간격 30회 중 3회가 예약 전에 만료했다(−15.036, −2.382, −0.444 ms). 20.4 s는 −401 ms였다. 제품 간격 5000/15000/45000 ms는 같은 coarse 경로를 탄다.
- **영향:** C-R2의 일시 거부 뒤 복원이 실기기에서 확률적으로 멈춘다. 안전 방향(CPU_ONLY, 쓰기 0)이라 S1은 아니다. 그동안 문구가 지켜지지 않는 약속을 계속 보인다.
- **원인:** C-W1 문장을 그대로 구현했고 계약이 False 경로를 정하지 않았다.
- **권고:** `_policy_poll`에서 `if not self._closing_requested and not self.policy.poll_retry(): self._arm_policy_retry()`; `_arm_policy_retry` 간격을 `math.ceil(delay * 1000)`으로 올림(선택: PreciseTimer); 행 1개(예약 −0.001 s 만료 → 다시 활성, 예약 시각 만료 → load 2, RESTORED)와 변이 "False 뒤 재무장 없음"; C-W1 추록 "False이고 예약이 남아 있으면 같은 규칙으로 다시 건다".

### RV-02(S3) 재설정 버튼으로 가는 초점 이동이 먼저 commit한다

- INVALID에서 ↓로 훑어 BROWSING(그림자 INVALID, 버튼 활성) 뒤 버튼을 마우스로 누르면, Qt가 press 전에 초점을 옮겨 암묵 commit → SAVING → 버튼 비활성이 되고 press는 버려진다. 저장 결과는 REFUSED/RESET_REQUIRED → INVALID, ASSERTIVE 1이다.
- 재현 P3-mouse: 첫 클릭에서 질문 0, save 1, INVALID, 파일 불변. 두 번째 클릭에서 질문 1. P3-keyboard: ↓ 뒤 Tab 직후 초점이 버튼에 없다(기제는 추론).
- 영향: 쓰기 0. decisions-r4 R3-03의 "BROWSING 중 재설정"에 실제 창에서 닿지 않는다.
- 선택지: (a) 새 초점 위젯이 재설정 버튼이고 재설정이 허용 상태이면 암묵 commit을 건너뛴다(KB 행 2개). (b) 현재 동작을 한계로 문서화하고 고정 행 1개.

### RV-03(S3) KB 확정 끝 행의 판별력

- 확정 끝 28행은 "save 1, SAVED"만 본다. ad-basefail에서 KB 47행 중 29행이 PASS했고 PM-18 실패는 4행이다.
- 권고: `browse_input` 직후 `assert (env.saves(), window.policy.state) == (0, "BROWSING")`를 더한다(KB-37·38·40 포함).

### RV-04(S3) RW 닫기 직전 × 훑기 행

- RW-04·08은 훑은 값과 파일 값이 같아 덮어써도 bytes가 같다. 권고: `identity(path)`(ino, mtime_ns) 전후 비교 또는 파일과 다른 값을 훑는다(End → AUTO).

### RV-05(S3) 닫기 지연 실측 누락

- 시작된 저장 1개 + 대기 저장 n개일 때의 닫기 시간을 실측해 §13에 적거나 root가 면제를 기록한다.

### RV-06(S3)

- 시험 :1011의 "g16 document section 12"를 "section 13"으로 고친다.

## 3. 작성자 해석

- **I-U2-1 수락.** 표지 없는 activated는 목록 선택이고 S 행의 select() 장치와 같은 경로다. P2: 목록을 마우스로 열어 다른 항목을 고르면 save 1, SAVED(AUTO), POLITE 1이다(고정 행은 선택 권고).
- **I-U2-2 조건부 수락.** 비공개 `_clock`을 읽는다. 다음 단위 1 변경 때 공개 접근자를 둘 것을 권한다.
- **I-U2-3 수락.**

## 4. 관찰(심각도 없음)

- UEnv.bind와 X-03은 controller 교체 때 `enable_retry_poll()`을 부르지 않는다. U_STATES에 UNAVAILABLE이 없어 영향은 0이다.
- census는 동어반복형이다(공개된 단위 1과 같은 방식).
- (미검증) 탭 전환과 앱이 부르는 setFocus()는 OtherFocusReason일 것으로 본다. 그러면 닫을 때까지 확정되지 않아 "다른 곳으로 이동하면 저장합니다" 문구와 어긋날 수 있다. 계약 수준(C-R6·C-W2)의 문제다.
- 게이트 기록은 report와 일치한다: BASE FAIL 73, G16 851(LF×3·CRLF), tests/ui 4,261×2, 통합 692, 정적 3종.

## 5. 미검증

- BASE FAIL, 변이, tests/ui 전체, CRLF는 다시 실행하지 않았다(기록만 확인).
- P4는 offscreen QPA에서만 쟀다. windows QPA에서의 빈도는 재지 않았다.
- RV-02 키보드 경우의 기제는 추론이다.
- 실제 키보드·마우스·스크린 리더는 확인하지 않았다.

## 검토 R2(rcy-claude-p9, r2 대상, ACCEPTABLE 열린 발견 0) 원문

ACCEPTABLE — G-P16b-2 r2 비작성자 재확인(rcy-claude-p9, root 배정 r137). OPEN: S0 0 / S1 0 / S2 0 / S3 0. RV-01~06이 판정 r7·r8대로 닫혔다. UI-S3-AB와 hunk 겹침 0, 사례 문서는 `44fa342` bytes + §13 한 절이다. 제 정확 tree로 재현했다: G16 3파일 LF·CRLF 855/855, BASE 101 실패 / 231 통과. 제 변이 7개 가운데 PM-44~47에 해당하는 4개는 각자 지정 행에서만 죽었고, 3개는 동등 변이로 생존했다. 자기 최종 승인 아님.

# G-P16b-2 r2 비작성자 재확인(p9)

## 0. 대상·독립성·방법

- **배정:** root r137. r1 작성자는 rcy-claude-pa, r2 변경분 작성자는 rcy-claude-p8이고, p9는 둘 다 아니다. 모두 Claude라 D06 예외이고, 인간 전문가나 실장비 검증을 대체하지 않는다.
- **대상:** `build/g-p16b-2/r2/report.md`(`5ef095dc…`, REVIEW_READY)
  - 후보 `main.py` `ebefae18…`, `test_device_policy_ui.py` `bae76f32…`, g16 문서 `7b336e25…`, `candidate.diff` `c2284171…`
  - `sha256.txt` 38줄을 다시 계산했고 모두 일치한다.
- **근거:**
  - r1 검토 `build/g-p16b-2/review-root-r1/report.md`(`e79c395e…`, S2 RV-01, S3 RV-02~06)
  - 판정 `build/g-p16b-contract/decisions-r7.json`(`7c368ef3…`)·`decisions-r8.json`(`55cbff2f…`)
  - r2 추록 `case-space-r2.md`(`2d1525eb…`). 봉인 기록은 20:05:33Z이고, 후보 파일 mtime은 그 뒤다(`main.py` 20:06:03Z, 시험 20:07:51Z, 문서 20:22:03Z).
- **BASE:** UI-S3-AB r3 후보 = main `44fa342` + `build/ui-s3-ab/r3/candidate.diff`(`e72a42fb…`). 제 tree의 T-AB `main.py`가 `c4f4e2dd…`로 `spec-r2.json`과 같다.
- **방법:**
  - 코드 판독: r2 변경분 전체, 후보의 정책 블록, `44fa342` `device_policy.py` controller
  - 제 실행기 `tools/run.py`(작성자 도구 미사용)
    - 정확 tree를 만든다: `git archive 44fa342` → UI-S3-AB r3 diff → r2 diff. 3경로가 `spec-r2.json`과 같음을 단언한다.
    - 자식 import 출처가 그 tree인지 단언한다. TEMP는 C:다.
  - 제 변이 7개(작성자 변이 파일 미사용, 정확히 한 번 치환)
  - **r2 변경분 역적용:** 후보에 `diffs/r2-delta.diff`를 거꾸로 적용하면 `main.py`는 `007a8646…`(보고의 r2 출발점), 시험은 r1 후보 `c716d989…`와 같아진다. 그래서 변경분은 r1 위의 순수한 차이다.

## 1. 배정이 짚은 항목

| 항목 | 판단 | 근거 |
| --- | --- | --- |
| **RV-01 재무장(S2)** | 닫힘 | `_policy_poll`은 닫는 중이 아니고 `poll_retry()`가 False면 `_arm_policy_retry()`를 부른다. 간격은 `math.ceil(max(0, 예약 − 시계) × 1000)`이다. `next_retry_at()`이 None이면 정지한다 |
| └ 0 ms 반복 없음 | 확인 | controller(`44fa342` `device_policy.py`)에서 False인데 예약이 남는 경우는 "시계 < 예약"뿐이다. 근거는 셋이다. ① `_due`를 정하는 곳은 `enable_retry_poll`(:712)과 `_schedule`(:756)뿐이고, 둘 다 `_ticket == 0`을 요구한다. ② `_begin_request`(:824)가 `_due`를 지우고, `_ticket`은 0으로 돌아가지 않는다(:652만 대입). ③ store가 None이면 load가 없어 `_waiting`·`_due`가 생기지 않는다(store는 생성자 :642에서만 대입). 그래서 재무장 간격은 1 ms 이상의 올림이다 |
| └ C-W1 추록 | 있음 | 추록 §1.1, 문서 §13.1(:27-35). 표현 정밀도는 O-1 |
| └ 행·변이 | 확인 | RW-09: 예약 −2⁻¹⁰·−2⁻¹² s 만료 → 타이머 다시 활성(간격 1), load 1, 문구·알림 불변. 예약 시각 만료 → load 2, RESTORED, 알림 1, save 0. 판정의 −0.001 s 대신 이진 정확값을 쓴 이유(부동소수로 ⌈1.00000000000477⌉ = 2)가 타당하다. −2⁻¹² 단계가 올림과 반올림을 가른다. **제 V-1(재무장 없음)·V-2(반올림)이 각각 RW-09 한 행에서만 죽었다** |
| **RV-02 재설정 버튼 초점** | 닫힘 | `_policy_confirmed`: implicit이고, 버튼이 활성이고, `QApplication.focusWidget() is button`이면 commit하지 않는다. 재설정은 `_reset_allowed`(INVALID 또는 그림자 INVALID, :681-683)일 때만 활성이다. 그래서 건너뛴 commit은 어차피 `REFUSED/RESET_REQUIRED`가 될 저장뿐이고, 데이터 영향은 0이다 |
| └ KB-48·49·50 | 확인 | KB-48(마우스, 예): 질문 1, 초점 버튼, 재설정 뒤 SAVED·GPU·파일 v1(GPU), `save` 호출 0(`reset_invalid` 경로). KB-49(Tab → Space, 아니요): Tab 뒤 초점 버튼, (0, BROWSING), 질문 1, 파일 `b"{"`, store 호출 `["load"]`. KB-50(작성자 추가, `local_model` 마우스): 암묵 commit 1 → INVALID, 알림 assertive 1, 질문 0. **KB-50 추가는 타당하다.** 목적지 판정을 뺀 변이를 잡는 행이 없었고, 제 V-4(= PM-47)도 KB-50에서만 죽었다. 제 V-3(= PM-46, 건너뜀 없음)은 KB-48·49에서 죽었다 |
| └ 동등 변이 | 확인 | 제 V-5(= PM-48, 활성 조건 제거)는 생존했다. 비활성 버튼은 초점을 받지 않는다는 실측 F-5와 맞는다 |
| **RV-03 확정 끝 KB 단언** | 닫힘 | `kb_browse`가 훑기 직후 `(saves, state) == (0, "BROWSING")`를 단언한다. 적용 행을 세면 44행이다: KB-01~36, 37(두 번), 38(두 번), 40, 41·42, 48·49, 50. 훑기가 없는 KB-39·43~47은 대상이 아니다 |
| └ BASE FAIL 재계수 | 같음 | 제 재현은 **101 실패 / 231 통과**다. 내역은 U 45, KB 45(01~42·48~50), RW 9, X-01(`test_entry_point_saves_and_restores_through_the_user_location`), X-B2(`test_a_closed_window_drops_its_requery`)로, 보고·추록 §5와 같다 |
| **RV-04 identity** | 닫힘 | RW 훑기를 End(→ `GPU_WITH_CPU_FALLBACK_ALLOWED`)로 바꿨다. 닫기 직전 행은 파일 v1(GPU) bytes와 `identity(path)` 불변을 함께 본다. store가 같은 정책을 멱등 SAVED로 처리한다는 근거(`device_policy.py` :432-434)를 원문으로 확인했다. 그래서 identity만으로는 같은 값 덮어쓰기를 못 본다는 설명이 맞다. SV-04 민감도 기록(r1 시험 2 passed / r2 시험 2 failed)은 다시 돌리지 않았다 |
| **RV-05 닫기 지연** | 닫힘 | 문서 §13.8: 저장 1+n개에서 `close()` → `_closing` 중앙값은 9.8 ms(기준선) ~ 320.3 ms(n = 64)이고, 저장당 약 4.8 ms다. 이 PC의 SSD·offscreen 한계를 적었다. 측정값 자체는 다시 재지 않았다 |
| **RV-06 주석** | 닫힘 | 시험 :1011-1013이 "g16 document section 13"이다 |
| **UI-S3-AB와 hunk 겹침** | 0 | 제 검사(`runs/check/check.json`): r2 `candidate.diff`의 `main.py` hunk 범위(문맥 포함, T-AB 줄 번호)는 UI-S3-AB r3가 더한 37줄에 하나도 닿지 않는다. r2가 지우는 8줄도 UI-S3-AB 줄이 아니다. UI-S3-AB는 g16 문서와 `test_device_policy_ui.py`를 바꾸지 않는다 |
| **사례 문서** | 맞음 | 후보 앞 118,948 bytes가 `44fa342` blob(`417967da…`)과 같다. 뒤는 `\n## 13. G-P16b-2 — …` 한 절(§13.1~13.10)뿐이고, CR은 0이다 |

## 2. 재현(이 PC, offscreen, 시험 프로세스 1개씩, `-W error::ResourceWarning`)

| 실행(`runs/`) | 결과 |
| --- | --- |
| `cand-g16-lf`(`tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py`) | **855 passed**(40.3 s) |
| `cand-g16-crlf`(같은 3파일, tree의 모든 `.py` CRLF) | **855 passed**(41.7 s) |
| `base-ui`(T-AB `main.py` + r2 시험) | **101 failed / 231 passed** |
| 제 변이(UI 파일 332행) | 아래 표 |

| 변이 | 주입 | 결과 |
| --- | --- | --- |
| V-1 | `_policy_poll`이 False 뒤 재무장하지 않음(= PM-44) | RW-09만 FAIL |
| V-2 | 간격 반올림(= PM-45) | RW-09만 FAIL |
| V-3 | 재설정 버튼 목적지 건너뜀 없음(= PM-46) | KB-48·49만 FAIL |
| V-4 | 버튼 활성이면 늘 건너뜀(= PM-47) | KB-50만 FAIL |
| V-5 | 활성 조건 없이 목적지만으로 건너뜀(= PM-48) | 생존(동등 기대대로) |
| V-6(p9 추가) | `_policy_poll`의 닫는 중 조건 제거 | 생존(동등, O-2) |
| V-7(p9 추가) | 건너뜀에서 `implicit` 조건 제거 | 생존(동등, O-2) |

- 매 실행 전 L34를 확인했다. 최소값은 RAM 12.2 GB, 커밋 여유 6.6 GB였고, 대기 0이었다.
- `tests/ui` 전체와 작성자 변이 묶음은 돌리지 않았다(HEAVY, 작성자 `heavy-request.md`).

## 3. 발견

없음(S0~S3 0).

## 4. 관찰(심각도 없음)

- **O-1(근거 문장의 정밀도):**
  - 추록 §1.1은 "closed·store 없음·poll 없음·예약 없음이면 `next_retry_at()`이 None(:717)"이라고 쓴다. 문서 §13.1은 "`_ticket ≠ 0`·닫힘·poll 없음이면 None"이라고 쓴다.
  - 그러나 `next_retry_at()`은 `_poll`과 `closed`만 본다. store 없음·`_ticket ≠ 0`일 때 None인 것은 §1의 불변식(예약은 load 결과와 `_ticket == 0`에서만 생기고 요청이 지움) 덕분이다.
  - 결론(0 ms 반복 없음)은 맞다. 다음에 문서를 고칠 때 "불변식으로 None"이라고 적으면 정확하다.
- **O-2(동등 변이 둘):**
  - **V-6:** `closeEvent`는 `_policy_retry.stop()` → `_closing_requested = True` → 다음 줄 `policy.close()`다. 이벤트 루프가 끼지 않으므로, 플래그가 참이면 controller는 이미 닫혀 있다. 그러면 `poll_retry`는 False, `next_retry_at`은 None이고 타이머는 정지한다. 즉 `_policy_poll`의 닫는 중 조건은 r1부터 있던 방어 조건이고, 지금 순서에서는 어떤 시험으로도 구별되지 않는다. 닫기 순서가 바뀌면(예: `policy.close()`를 shutdown으로 미룸) 살아나는 조건이니, 그때 행을 더하기를 권한다.
  - **V-7:** 명시 확정(Enter·목록 선택) 때 초점은 콤보에 있어 버튼이 아니므로 동등이다.
- **O-3(RV-02의 Qt 사실):** "FocusOut 전에 새 초점 위젯이 정해진다"(F-1~F-4)는 offscreen에서만 쟀다. Qt가 focus widget을 바꾼 뒤 이전 위젯에 FocusOut을 보내는 순서는 플랫폼과 무관하다고 본다[추론]. windows QPA에서는 재지 않았다.
- **O-4(문구):** 재설정 버튼으로 간 뒤 다른 곳으로 가면, 훑은 값은 닫을 때까지 확정되지 않는다. 그래서 BROWSING 문장 "다른 곳으로 이동하면 저장합니다"와 어긋난다. INVALID에서만 생기고, 그 확정은 거부(`RESET_REQUIRED`)될 저장이다. 작성자가 범위 밖 관찰로 기록했고, 판정 r7 (a)의 귀결이다.

## 5. 확인하지 않은 것

- `tests/ui` 전체 LF·CRLF(작성자 HEAVY 요청)
- 작성자 변이 16개 재실행(제 변이 4개가 PM-44~47의 지정 행을 재현함)
- SV-04, RV-05 수치, 통합 회귀 692, 정적 검사 재실행
- 실제 키보드·마우스·스크린 리더, windows QPA, 원격 CI

## 6. 운영

- 하위 에이전트 0, Workflow 도구 미사용
- **쓰기:** `build/g-p16b-2/review-p9-r2/`(이 보고, `tools/run.py`, `runs/`)와 scratchpad `p16chk/`(역적용 확인, 지움)뿐이다. C: TEMP의 실행 tree는 실행마다 지웠다.
- Git 쓰기, 대상 산출(`build/g-p16b-2/r2/`) 쓰기, 자동 메모리 쓰기 없음
