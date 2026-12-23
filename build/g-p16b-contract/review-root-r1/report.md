CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 5 / S3 9

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, root가 반환 본문을 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 발견 표, 근거, 권고, 결정 권고는 반환 본문 그대로 옮겼다. root 판정은 `build/g-p16b-contract/decisions-r1.json`이다.

# G-P16b 계약 초안 비작성자 검토 R1 (root 대리)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root(rcy-claude04)를 대리하는 하위 에이전트가 맡은 비작성자 검토 |
| 작성자 | rcy-claude-pb. 검토자는 작성자가 아니다. 같은 Claude끼리의 검토라 D06 예외로 처리했다. 인간 전문가 검토나 실장비 검증을 대신하지 않는다 |
| 기준 | main `e76cf5630f30…` |
| 대상(raw sha256) | `contract.md` `6254a62917332c58…`, `cases.md` `8007da3c6c3e010b…`, `report.md` `e105281f3cac40a4…`(DRAFT_READY), `research/code-facts.md` `6bed523c9c61f6cf…`, `checkpoint.md` `097722721838c59a…` |
| 원문 대조 | `git show e76cf56:`으로 `app/device_policy.py`(665행), `ui/main.py`(1542행), `storage/_safe.py`, `ui/ai_bridge.py`, 시험 3파일, g16 문서·검토, TEST-G16S-AUDIT-01 검토, 배정표, survey, GS-P01 r4 §2.1을 읽었다. 사슬 commit 3개와 GS-P01c 후보 main.py도 대조했다 |
| 방법 | 읽기 전용. 시험·Git 쓰기·네트워크·herdr는 0이다. 계산은 `python -I` 산술만 썼다 |

## 1. 재감사(e76cf56): 다섯 항목 모두 OPEN

| 항목 | 근거 | 판정 |
| --- | --- | --- |
| G16R-01a 읽기 고착 | `PolicyIo.read`(:181-188)는 FNF만 잡고 재시도하지 않는다. `load`(:302-303)는 OSError를 IO_ERROR로 바꾼다. `start()`(:558-561)는 생성자(main.py:210)에서 한 번만 불린다. `_tick`에는 정책 경로가 없다 | OPEN |
| G16R-01b 미관측 덮기 | load가 실패하면 revision이 None이다. `chain.adopt(None)` 뒤 `_request_save`가 `observed_revision=None`을 넘기고, `_write_locked`는 `observed is not None`일 때만 비교한다(:370-371) | OPEN |
| G16R-02 상위가 파일 | `check_path`는 FNF인 구성요소를 건너뛰고, 일반 파일인 중간 구성요소도 통과시킨다(`_safe.py:122-131`). 그 결과 DEFAULT/ABSENT가 된다 | OPEN |
| G16R-03 replace 무시험 | `_replace`(:391-404)를 지키는 시험이 없다. W fault는 영구 PermissionError이고, fake Clock은 읽을 때마다 0.75씩 전진한다 | OPEN(시험) |
| G16R-04 닫힌 콤보 저장 | main.py:362-363 신호와 `_policy_activated`(:1375-1379)의 `select(user=True)`가 원인이다. U Arrow·poll new 행과 X-01이 이 동작을 기대값으로 고정해 두었다 | OPEN |

- 정책 블록의 LF hash는 G16 공개 commit과 e76cf56에서 같다.
- U 재기대 45행(18 + 36 − 9)의 계산이 맞다.

## 2. 단위 분할 판정

- **사슬과의 독립.** 사슬 3개 commit과 GS-P01c 후보는 G-P16b-1 파일을 건드리지 않는다. GS-P01c의 main.py hunk도 정책 블록과 closeEvent에 닿지 않는다. G-P16b-2를 사슬 뒤에 직렬로 두는 데 동의한다.
- **파일 집합이 닫혀 있지 않다(R1-03, S2).**
  - C-R6(BROWSING)과 C-R2b(꼬리 문구)는 `device_policy.py`를 바꿔야 한다. 그런데 이 파일이 단위 2에 없다.
  - C-R2a의 API가 정해지지 않았다.
- **권고 분할.**
  - **G-P16b-1:** `device_policy.py` 전체(store와 controller 상태기계, 재조회 일정, 훑기·확정 API, 문구, R1-01·02 우선순위) + unit·integration 시험 + ui:700 한 줄 + g16 문서
  - **G-P16b-2:** main.py 배선 + ui 시험 + g16 문서. GS-P01c 공개와 G-P16b-1 공개 뒤에 한다.
  - G-P16b-1을 사슬보다 먼저 공개하면 사슬을 다시 QA해야 한다. 순서는 root가 정한다.

## 3. 경우의 수 재계산·ID·oracle·변이

- **분모.** RB 12 + RR 28 + UO 14 + PF 10 + RT 8 + KB 32 + RG 4 = 108이다. G16 전체는 636 + 108 = 744다. 작성자 수와 같다(단위 1은 72, 단위 2는 36).
- **ID.** 기존 ID와 충돌하지 않는다. 다만 ID와 tuple의 대응이 고정되지 않았다(R1-13).
- **oracle.** 원칙은 맞다. 약점은 R1-09·10·11에 정리했다.
- **변이.**
  - PM-19는 분모 밖 X-B2로만 검출된다(R1-05).
  - PM-08의 검출 행 수가 과대하다. 실제 검출 행은 save RESTORED 2, INVALID reset 1, UO-13이다.
  - PM-03 검출은 RR store가 fake이면 성립하지 않는다.
  - PM-02 가운데 "PATH 재시도" 부분은 등가로 보이므로, FNF와 ValidationError로 나눈다.
- **추가할 필수 변이.**
  - 재조회 adopt가 conflicted를 지움
  - 저장 요청 뒤에도 재조회함
  - 훑기 중 늦은 응답이 SAVED·RESTORED를 표시함
  - REFUSED 응답을 채택하지 않음
  - LOCALAPPDATA·lock 자리 검사 누락
  - 잠금과 읽기가 deadline 하나를 공유함
  - PopupFocusReason에서 확정함
  - UNOBSERVED 문구가 REVISION 문구로 바뀜
  - 닫힌 뒤 대기열 재조회가 I/O를 함
- **내구성.** 전원 장애는 주장하지 않는다. "원본은 replace 전까지 그대로"와 "쓰기 0"은 끝 상태 bytes만으로는 시험되지 않는다(R1-11).

## 4. 발견 사항

| ID | 심각도 | 요약 |
| --- | --- | --- |
| GP16B-R1-01 | S2 | 재조회가 저장 요청 뒤에도 돌 수 있다. 그때 재조회 work의 `chain.adopt`가 앞선 저장이 세운 `conflicted`를 지워, 미관측 덮기가 재조회 경로로 되살아난다 |
| GP16B-R1-02 | S2 | 훑기(BROWSING)와 늦은 save·load·재조회 응답 사이에 우선순위가 없다. 저장되지 않은 값에 "저장됨 · 다음 시작에도 유지"가 알려진다 |
| GP16B-R1-03 | S2 | 단위 2의 파일 집합에 `device_policy.py`가 없다. C-R2a API가 정해지지 않았고, 단위 1 공개에 대한 의존도 적혀 있지 않다 |
| GP16B-R1-04 | S2 | 손상 파일의 확인 재설정이 CONFLICT/UNOBSERVED로 한 번 헛돈다. 이때 "다시 선택하면 저장합니다"는 사실과 다르다 |
| GP16B-R1-05 | S2 | C-R2b UI 배선에 정식 사례 가족이 없다. PM-19는 분모 밖에서만 검출되고, 늦은 복원의 AI 작업 0은 controller 단위에서 관측할 수 없다 |
| GP16B-R1-06 | S3 | C-R1 범위가 미정이다: 재시도 위치, 협력 잠금 보유, ACL 거부와 공유 위반의 혼합 |
| GP16B-R1-07 | S3 | PF 자리 축에 LOCALAPPDATA와 lock 자리가 없다. lock 자리가 디렉터리이면 LOCK_TIMEOUT으로 잘못 분류된다. UO 위치 행은 PF와 중복이다 |
| GP16B-R1-08 | S3 | 01b 영향 시험 목록이 틀렸다(:611은 영향 없음, :498 누락). 정확한 목록은 integration 285·372·498·506·521과 ui 700이다. C-R3 서명에 기본값 `=None`이 적혀 있다 |
| GP16B-R1-09 | S3 | UNOBSERVED 문구와 재시도 꼬리를 view로 전달할 경로가 없다. 대기 저장의 CONFLICT가 REVISION 문구를 보인다. 문구 손 리터럴 행이 없다 |
| GP16B-R1-10 | S3 | RR 정의가 부족하다: 일정 5·15·45의 의미와 기준 시각 미정, 영구 code가 5개 중 3개뿐, 재조회 결과가 영구 code인 분할 없음, 선택 종류 미정 |
| GP16B-R1-11 | S3 | RB·RT·UO oracle의 정밀도(분할, 시계 모델, 쓰기 0 판정, 원본 보존)가 부족하다. PM-08 계수와 BASE FAIL 주장(UO의 BASE FAIL은 약 7행)도 과대하다 |
| GP16B-R1-12 | S3 | C-R6 입력 정의가 미정이다: 닫힌 콤보 Enter에 `activated` 없음, 훑기 없는 Enter, FocusOut 이유, Escape, busy 닫기, KB 착지 값, `POLICY_DESCRIPTION` |
| GP16B-R1-13 | S3 | GD-08의 "RR UI 행"은 오기다. 시간 기준값이 낡았다. 정확 tree CRLF 전체 회귀·coverage 게이트가 없다. ID-tuple 대응이 고정되지 않았다 |
| GP16B-R1-14 | S3 | 대기열의 재조회와 닫기 확정 저장이 shutdown `waitForDone`을 최악 4~6 s 늦춘다. 닫힌 뒤 대기열 재조회의 I/O도 막지 않는다 |

**R1-01 손 추적 반례.**
1. 시작 load가 LOCK_TIMEOUT으로 끝나 revision이 None이고, 재조회가 t+5 s로 예약된다.
2. 사용자가 A를 확정한다(save1). save1은 잠금을 기다린다.
3. t+5 s에 재조회가 제출된다(FIFO에서 save1 뒤).
4. save1이 X를 보고 CONFLICT를 내 `conflicted=True`가 된다.
5. 재조회가 `adopt(X)`를 해 `conflicted=False`가 된다.
6. 사용자가 B를 확정하면(save2) X를 덮고 SAVED가 된다.

사용자는 X를 한 번도 보지 못했다.

**권고.**
- 재조회 조건을 "시작 뒤 save·reset 요청 0"으로 바꾸고, 요청이 생기면 일정을 취소한다.
- 재조회는 `chain.lock` 안에서 `revision is None and not conflicted`일 때만 adopt한다.
- 행 2개와 변이를 더한다.

**R1-02 반례.**
1. GPU_ONLY를 Enter로 확정한다(SAVING).
2. ↓로 AUTO를 훑는다.
3. `_saved(n, SAVED GPU)`가 도착한다.
4. "현재 실행: AUTO · 저장됨 · 다음 시작에도 유지"가 POLITE로 알려진다.

LOADING 중에 훑을 때도 같은 일이 생긴다.

**권고.**
- 훑기 중 도착한 응답은 파일 쪽만 갱신하고 BROWSING을 유지하며, 알림은 0으로 한다.
- SAVED·RESTORED는 요청 이후 generation이 바뀌지 않았을 때만 표시한다.
- KB에 "진행 중 응답" 축을 더해 최소 6행을 둔다.

**R1-04 권고.** REFUSED 응답의 `current`도 사슬에 채택한다. 쓰기 안전성은 store가 유지한다. UO에 연쇄 행을 하나 더한다.

**R1-05 권고.** 단위 2에 RW 가족을 둔다: 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기 중}. PM-19 검출을 이 가족 안으로 옮기고, X-03 spy로 AI 작업 0을 확인한다.

**R1-06 권고.**
- 재시도는 load 경로로 한정한다.
- 잠금을 쥔 채 관측한다는 사실을 문서에 적는다.
- ACL 거부도 READ_BUSY로 분류하고, 3회 뒤 멈춘다고 문서화한다.
- save 사전 관측이 거부되는 행을 1~2개 둔다.

**R1-07 권고.**
- 자리 축을 {LOCALAPPDATA, Recoryn, preferences, json 자리, lock 자리}로 넓힌다(5×3 + 대조 1).
- lock 자리가 비정규이면 PATH_UNSAFE로 둔다.
- UO 위치 행은 다른 code로 바꾼다.

**R1-12 권고.**
- `PolicyComboBox`가 Enter를 직접 확정한다.
- RG에 "닫힌 Enter → activated 0"과 "Space·F4 → 열림" 행을 더한다.
- KB 착지 값 손 표를 둔다.
- 확정은 busy 검사 뒤 `policy.close()` 앞에서 한다.

**R1-14 권고.**
- 재조회 work가 시작할 때 닫힘 flag를 본다.
- 닫기 지연의 상한을 계약에 적는다.

## 5. root 결정 9건 권고

| ID | 내 권고 |
| --- | --- |
| GD-P16b-01 | (a) 수락. 조건: `observed_revision`은 기본값 없는 필수 keyword로 둔다. REFUSED `current`도 채택한다(R1-04). 영향 시험 목록을 정정한다(R1-08) |
| GD-P16b-02 | {LOCK_TIMEOUT, READ_BUSY} 수락. READ_BUSY에 ACL 거부가 들어감을 문서화한다 |
| GD-P16b-03 | 5·15·45 s·3회 수락. 기준 시각과 간격을 fake 시계 손 표로 고정한다. 정지 조건은 save·reset 요청, 비일시 결과, 창 닫기다 |
| GD-P16b-04 | 늦은 복원 수락. 조건: 시작 뒤 save 요청 0이고 generation이 그대로일 때만 적용, POLITE 1회, `_show_policy` guard 사용, AI 작업 0은 실제 창으로 확인한다 |
| GD-P16b-05 | 조건부 수락. NOTE 접미까지 포함한 전체 문장 리터럴, file_policy가 없을 때의 UNOBSERVED 형, BROWSING 문구와 확정 입력의 정합, 전달 경로(R1-09) |
| GD-P16b-06 | PATH_UNSAFE 재사용 수락. LOCALAPPDATA와 lock 자리까지 넓힌다 |
| GD-P16b-07 | 수정 수락. 확정 입력은 ① Enter(현재 값 확정) ② 목록 선택 ③ busy 검사 뒤 창 닫기 ④ Tab·Backtab·마우스·단축키로 인한 FocusOut이다(Popup·ActiveWindow 이유는 제외). ⑤ Escape는 마지막 확정 값으로 되돌리고 저장하지 않는다. ⑥ R1-02 우선순위를 함께 정한다 |
| GD-P16b-08 | RV-02 수락, 범위 정정. KB·RG·RW·X-B2는 행마다 새 Library·창을 쓴다. RR은 UI가 아니다. U 45행은 근거를 적거나 `audit()`를 부른다. 시간 예산을 다시 잡는다 |
| GD-P16b-09 | 분할 수락, 파일 집합 재정의. 단위 1 = device_policy.py 전체 + unit·integration + ui:700 + g16 문서(지금 착수). 단위 2 = main.py + ui 시험 + g16 문서(GS-P01c 공개와 단위 1 공개 뒤) |

## 6. 안전

- 비밀, 네트워크, 녹음 경로 위반은 0이다.
- C-R4 lstat는 UNC·네트워크 판정 뒤에 둔다. 보조로 "network 매핑이면 lstat 0" 단언을 권고한다.
- 설정 I/O는 `_policy_pool` worker에서만 한다.
- 다만 R1-01은 사용자 설정을 허락 없이 덮는 경로다. 그래서 계약을 고치기 전에는 착수를 권하지 않는다.

## 7. 관찰과 한계

- **OBS-1(이 단위 밖).** `ai_bridge._GUIDANCE["RESOURCE_POLICY_UNVERIFIED"]`(:53)의 "앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다"는 G16 이후 사실이 아니다. :168 설명과도 어긋난다.
- **OBS-2.** 배정문이 말한 `work/`는 없다.
- **한계.**
  - 시험은 실행하지 않았다.
  - Qt 신호 사실은 지식에 근거한다. RG 실측으로 확인해야 한다.
  - winerror 세부는 실측하지 않았다.
  - 반례는 손 추적이다.
