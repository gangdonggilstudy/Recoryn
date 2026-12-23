CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 11

> **root 저장 메모.** 하위 에이전트의 .md 쓰기를 하네스가 막아, 반환 본문을 root가 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 본문의 표와 요구 사항은 반환 보고를 그대로 옮겼다. root 판정은 `build/g-p13b-contract/decisions-r1.json`에 있다.

# G-P13b 계약 초안 r1 비작성자 검토(root 대행)

- **검토자.** root(rcy-claude04)를 대행하는 비작성자 검토 에이전트다. 작성자 rcy-claude-p9가 아니다. 같은 모델끼리의 검토(D06 예외)이며, 인간 전문가 검토나 실장비 검증을 대체하지 않는다.
- **대상.** `build/g-p13b-contract/`
  - `report.md` DRAFT_READY, LF sha256 `eb7177884588bb5a…`
  - `contract.md` `1a9202e9…`, `cases.md` `c39cb1ab…`
  - `research/` 2개, `work/` 5개
  - 작성자 보고 §6의 해시 9개가 모두 일치했고, 모든 파일이 LF다.
- **기준.** main `e76cf56`. 계약이 쓴 기준 `9b7ad0a`보다 2커밋 뒤다.
  - 두 커밋이 바꾼 파일은 `ui/privacy.py`의 `select_session`·`_scope_changed`, `schema.py`, 그리고 이 계약과 무관한 시험·문서다.
  - RECHECK 1 tree 대비 수명 제품 파일의 차이는 0이다. 그래서 MY8·MY1·MX1 생존 결과는 e76cf56에서도 유효하다.
- **방법.** 읽기 전용으로 검토했다.
  - pytest, 변이, 실제 모달, 모델, 네트워크는 실행하지 않았다.
  - 실행한 것은 git 조회, 표준 라이브러리만 쓴 `python -I` 집계와 sha256뿐이다.

## 1. 판정 요약

| ID | 등급 | 요지 |
| --- | --- | --- |
| GP13B-R1-01 | **S2** | 단위 b의 파일 집합이 빠졌다. 부모 digest 대조가 프로세스 수준 기존 시험 5곳을 깨뜨리는데, 계약은 "바뀌지 않는다"고 쓴다 |
| GP13B-R1-02 | **S2** | 공간 해제(UI tick)와 동시 획득(AI runner)의 경쟁에 행도 변이도 없다. C-a3·I1의 핵심이고 제품에서 도달한다 |
| GP13B-R1-03 | S3 | C-a4: 사용 중 사본의 이름 목록이 다르면 코드가 옛 사본을 공유 반환한다. 계약의 "새 사본으로 진행"과 어긋난다 |
| GP13B-R1-04 | S3 | A 가족 분모가 고른 목록이다. 볼륨 크기 등급, 조회 경로, 다중 사본, 역할, listdir 실패 분할이 없다 |
| GP13B-R1-05 | S3 | C-a1의 "재복제 반복 없음"은 조건부다. 할당 여유 구간에서는 Job마다 수 GB를 다시 복제한다 |
| GP13B-R1-06 | S3 | (e): ME-1·ME-2의 span이 불명확하고, ME-2는 현 구조에서 성립하지 않는다. 세션 축과 grant oracle에 필수 변이가 없다 |
| GP13B-R1-07 | S3 | (f): F-02 oracle이 구현 출력에 종속된다. 원격·요약 key 단언이 T27과 다르다. MF-4의 절반이 등가다 |
| GP13B-R1-08 | S3 | (g) 행 세부: G-03은 다른 bytes, G-04는 ID 분리, G-05는 code 확정, MGb-3은 중복·등가, G-01은 손 digest |
| GP13B-R1-09 | S3 | 단위 경계: G13R1-04 문서 정정이 a에 섞였다. c는 서로 독립인 세 공백을 한 단위로 묶었다 |
| GP13B-R1-10 | S3 | 기준 commit이 낡았다. 진행 중인 tick·main.py 단위의 기재가 빠졌다 |
| GP13B-R1-11 | S3 | E 행의 새 MainWindow fixture에 가짜 CredentialVault 의무가 없다 |
| GP13B-R1-12 | S3 | root 결정 목록이 불완전하다(6건 누락) |
| GP13B-R1-13 | S3 | ID 산술 스크립트가 층별 수를 손 상수로 두어 동어반복이다 |

S2 2건은 계약 문서만 고치면 닫힌다. 제품 안전에 관한 S0·S1은 0이다. 여기서 제품 안전은 무동의 전송, 비밀, 원본 손실, 다른 bytes 실행을 뜻한다.

## 2. 항목 재감사(main `e76cf56`)

| 항목 | 판정 | 근거 |
| --- | --- | --- |
| G13R1-01 | OPEN | `release`는 `users`만 줄인다(`_artifact_io.py:836-845`). 대기 사본을 푸는 경로는 `_sweep`·`_retire`·`release_idle`뿐이다. tick(`ai_bridge.py:1354-1445`)에는 공간 검사가 없다 |
| G13R1-02 | OPEN | 재사용 경로 `:812-822`에 이름 목록 검사가 없다. 화자 쪽 hash 불일치 code는 `DIARIZATION_MODEL_CHECKSUM`(`:937`)이다 |
| G13R1-03 | OPEN | `:738` 판정 줄이 있다. X-15에는 "사용 중이면서 교체·무효"인 record가 없다 |
| G13R-09 (e) | OPEN | `test_manual_model_ui.py:131-137`이 fake를 건다. `:276`의 세 답이 모두 Return이다. 세션 변경은 `processEvents()`뿐이다 |
| G13R-09 (f) | OPEN | T27(`test_manual_models.py:968-985`)은 순수 함수와 registry만 본다 |
| G13R-09 (g) | OPEN | 응답이 config 값을 그대로 되돌린다(`diarization/backend.py:201-206`). digest는 `_artifact_io.py:929`에서 버려진다. 계약 정의 위치는 `diarization/contracts.py:104-138`이다 |
| G13R-09 (i) | OPEN | guard 대조는 `:196`·`:200-206`이다. X-20은 bytes만, X-22는 새 이름만 바꾼다 |
| G13R1-04 | OPEN | 사례 문서 `:506`·`:679`에 정정 절이 없다. `models/artifacts.py:37-39`도 마찬가지다 |

- e76cf56의 `privacy.py` 변경은 grant·config_key 계산을 바꾸지 않는다. E·F의 기대에 영향이 없다.
- 이미 고쳐졌거나 잘못 서술된 항목은 없다.

## 3. 지적

### GP13B-R1-01 · S2 — 단위 b의 파일 집합이 빠졌다

**근거**
- contract.md:94는 "bridge 수준 fake 결과 시험 7곳은 기본값 `""`라서 바뀌지 않는다"고 쓴다.
- 시험에서 `DiarizationResult`를 직접 만드는 곳은 8곳이다.
- 그중 부모 `process.py`를 거치지 않는 bridge 수준은 3곳뿐이다.
  - `test_ai_independent.py:742`
  - `test_selection_version_cas.py:707`
  - `test_live_ui.py:424`
- 나머지 5곳은 부모 `diarize()`나 `_decode`를 거친다. 그래서 C-b2대로 부모가 digest를 대조하면 기본값 `""`가 거부된다. 해당 위치는 다음과 같다.
  - `tests/unit/test_diarization.py:260-277` `_success_child`와 `:413-426`(`:422` `result.complete`). **이 파일은 b 집합 밖이다.**
  - `tests/integration/test_diarization_independent.py:301-330`, `:333-393`(`:389`), `:441-527`(`:527` TIMEOUT/CANCELLED). 계약은 `:396-437`만 적응 대상으로 적었다.
  - `tests/contract/test_diarization_contract.py:385-400`. `_decode`에 새 인자를 넣으면 깨진다. **이 파일도 b 집합 밖이다.**
- 대조를 `_decode`의 `try` 안에 두면 `:97-98`이 오류를 `DIARIZATION_RESULT_INVALID`로 바꾼다. D7 A의 `DIARIZATION_MODEL_CHECKSUM`은 대조가 `try` 밖에 있을 때만 성립한다.

**요구**
- 파일 집합을 고친다.
  - `tests/unit/test_diarization.py`를 b 집합에 넣는다.
  - `test_diarization_independent.py`의 적응 범위를 넓힌다.
- 대조 위치를 정한다. 다음 둘 중 하나다.
  - ① `_decode`에 새 인자를 두고 `try` 밖에서 분기한다. 이때는 계약 시험 파일도 b 집합에 넣는다.
  - ② `diarize()`에서 decode 뒤에 대조한다.
- fake child를 어떻게 적응할지 적는다.
- 이 적응을 root 승인 항목으로 둔다.

### GP13B-R1-02 · S2 — 공간 해제와 동시 획득의 경쟁에 행·변이가 없다

**근거**
- C-a3은 "공간 조회와 닫기는 `_LOCK` 밖에서 하고, lock 안에서 `users == 0`을 다시 확인한다"를 요구한다.
- 이 경쟁은 제품에서 도달한다. 두 쪽이 다른 스레드에서 돈다.
  - 검사: UI tick
  - 획득: AI runner lease 안의 worker
- 재사용 경로는 lock 밖에서 재검사하고, lock 안에서 `users += 1` 한다.
- A 12행은 모두 순차다. 그래서 "미리 뜬 대기 목록을 재확인 없이 pop해서 close"하는 결함이 살아남는다.
- 결과는 사용 중 사본의 guard 해제와 소유 이름 삭제다. 그러면 MODEL_MISSING, BUNDLE_CHANGED, CLEANUP_PENDING 중 하나로 끝난다. 다른 bytes를 실행하지는 않으므로 S2로 둔다.

**요구**
- `Disk.disk_usage` hook 행을 둔다. hook 안에서 같은 evidence로 `acquire`를 부르는 결정적 행이다(선례 X-20).
  - 기대: 사본은 sealed이고, 같은 객체이며, users는 1이다. release 뒤 다음 검사에서 CLOSED가 된다.
- 반대 순서도 행으로 둔다. pop 뒤에 획득하면 새 복제나 DISK_RESERVE가 되고, 닫힌 사본은 반환되지 않아야 한다.
- 필수 변이 MLA-10을 둔다. 변이 내용은 "lock 안에서 users와 객체 동일성을 재확인하지 않고 닫음"이다.

### GP13B-R1-03 · S3 — C-a4: 사용 중 사본의 이름 목록 불일치 경로가 정의되지 않았다

- `_retire`는 `users != 0`이면 아무것도 하지 않는다(`:768-771`). 그래서 `freeze` 뒤 `:824-833`이 새 사본을 닫고, 남의 이름이 섞인 옛 사본을 공유로 돌려준다.
- 단일 lease holder 구조라 제품에서는 도달하지 않는다.
- **요구.**
  - 권고 처리: 사용 중일 때는 복제하지 않고, 이번 Job을 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다. retire는 마지막 release 뒤 다음 획득에서 한다.
  - 이 경로의 행과 변이를 더한다.

### GP13B-R1-04 · S3 — A 가족 분모가 고른 목록이다

A 가족에 다음 분할이 없다.
1. **볼륨 크기 등급.** 4 GiB 볼륨에서 `free = 1 GiB` 행과 `1 GiB − 1` 행을 더하거나, `_reserve`와 같은 공용 식을 쓰도록 계약에 못 박는다.
2. **조회 경로 D2.** 사본 폴더 경로에만 낮은 free를 돌려주는 fake로 단언한다.
3. **같은 볼륨의 대기 사본 2개.**
4. **역할.** 화자 재사용 경로에서 C-a4를 확인하는 행이 없다.
5. **`listdir` OSError 분할.**

**요구.** 인자표를 다음 축으로 다시 적는다: 상태 × evidence × 트리거 × 이름 목록 × free × 볼륨 등급 × 역할. 그리고 F와 축약 근거를 적는다.

### GP13B-R1-05 · S3 — "재복제 반복 없음"은 조건부다

- 복제 전 free가 [size+reserve, 할당+reserve) 구간에 있으면, 대기 상태가 된 바로 다음 tick에 해제된다. 그러면 Job마다 수 GB를 다시 복제한다.
- **요구.** 다음 중 하나를 root 결정으로 정하고, 경계 행을 더한다.
  - 해제 임계를 `free < reserve − margin`으로 둔다.
  - 필요 크기를 cluster 단위로 올려 계산한다.

### GP13B-R1-06 · S3 — (e) 필수 변이 span과 세션 축

- **ME-1.** 공용 `a11y.confirm` 변이는 a11y 시험이 이미 잡는다. 그래서 `ui/models.py:731-737`의 지역 변이로 span을 고정한다.
- **ME-2.** 정적 `QMessageBox.question(Yes|No, No)`에서는 Esc와 No가 같은 값을 돌려준다(Qt 규칙, 미실행). research ME2처럼 구체 span을 적는다.
- **세션 축.** 세션 변경 6행과 grant oracle을 죽이는 필수 변이가 없다. ME3(세션 변경 때 확인 폐기)과 ME4(확인 기록의 grant·Job 부수효과)를 필수로 올린다.
- **모달 중 tick.** "모달 중" 축에 `window._tick()` 값을 더할지 정한다.

### GP13B-R1-07 · S3 — (f) oracle

- **F-02.** 기대를 손으로 도출할 수 있다. digest가 바뀌면 base가 없으므로 `calls == [0, 0, 2000]`이다(선례 `test_live_ui.py:256`). 이 행이 검출하는 변이도 둔다.
- **F-01.** T27이 요구하는 요약 kind key(`config_key("summary", session_id=…)`)가 앞뒤로 같다는 단언을 더한다.
- **MF-4.** `_live_snapshots` 쪽 절반은 등가다(`ai_bridge.py:1032`). checkpoint 쪽만 필수로 남긴다.

### GP13B-R1-08 · S3 — (g) 행 세부

- **G-03.** 반드시 다른 bytes의 확인이어야 한다(예: `variant=b"-other"`). 같은 bytes면 digest가 같다.
- **G-04.** 누락과 초과를 다른 ID로 나눈다. 초과 쪽은 기존 key 집합이 이미 거부하므로 회귀로 적는다.
- **G-05.** 기대 code를 손 literal로 적는다. 현행은 `DIARIZATION_MANIFEST_INVALID`다.
- **MGb-3.** 하나의 명명 결함으로 다시 쓰거나 등가로 분류한다.
- **G-01.** 손 canonical digest(`by_hand`)도 함께 단언한다.

### GP13B-R1-09 · S3 — 단위 경계

- **G13R1-04.** a의 실패 계약과 무관하다(`push-units.md:7`). D12를 B(별도 문서 단위)로 하거나, 예외 사유를 기록한다.
- **c.** (e)(f)(i)를 c-e·c-f·c-i로 따로 공개할 수 있게 할지 정한다.

### GP13B-R1-10 · S3 — 기준과 진행 중 단위

- 기준을 e76cf56으로 갱신한다.
- 진행 중 단위를 기재한다.
  - **G11b r2b:** `tick()`을 `_selected_tick()`과 `finally _live_tick()`으로 나눈다. 인용한 줄 번호가 바뀐다.
  - **X1-TICK-FIX r2:** `ai_bridge.tick()`을 녹음 구획 뒤로 옮긴다. 공개되면 I4의 근거 문장 contract.md:54가 틀리게 된다.
  - **main.py를 바꾸는 다른 후보:** GS-P01b·GS-P01c·priv-qtimer-s3·G-P09b. c는 공개 시점 HEAD에서 PASS를 다시 확인한다.

### GP13B-R1-11 · S3 — E fixture의 비밀 규칙

새 MainWindow fixture에 가짜 CredentialVault를 의무로 넣는다. 읽기는 None을 돌려주고, 쓰기·삭제는 `pytest.fail`로 막는다(선례 `test_manual_model_ui.py:460-472`). 실제 Credential Manager 접근은 0이어야 한다.

### GP13B-R1-12 · S3 — root 결정 누락

D1~D12 외에 다음 결정이 필요하다.
- (가) 사용 중 + 이름 목록 불일치
- (나) 같은 볼륨 대기 사본 여럿
- (다) 할당 여유·hysteresis
- (라) (g) 대조 위치와 시험 파일 집합·code 경로
- (마) 배정표 G13b 행 정정(TEMP 고아 정리 제외)
- (바) c의 부분 공개 허용

### GP13B-R1-13 · S3 — ID 산술 스크립트

`work/case_ids.py:25-26`이 층별 수를 하드코딩한다. 구현 단계의 ID 감사는 수집된 node에서 센다.

## 4. 산술·ID 재계산

- **표 행 ID.** 21개(A 12, G 5, F 2, I 2)이고 중복은 0이다.
- **E 가족.** 12행이다(역할 2 × 답 3 × 모달 중 2).
- **합계.** 33행이고 ID는 전부 고유하다.
- **층.** a는 unit 10 / ui 2, b는 unit 4 / integration 1, c는 ui 14 / unit 2다.
- **필수 변이.** a 11, b 4, c 5로 합 20이다. 모든 변이에 검출 행이 표에 있다.
- **손 추적.** 다음 변이가 해당 행에서 검출됨을 손으로 따라가 확인했다.
  - MY8: A-01·A-02
  - MY1: A-03
  - MLA-7: A-06
  - MX1: I-01·I-02
- **등가.** MGb-4의 등가 분류는 맞다. 새로 찾은 등가·중복 후보는 MF-4 절반, MGb-3, ME-2다.

## 5. 안전 점검

- 기본 네트워크는 0이다. 모델 다운로드도 0이다(가짜 downloader 사용).
- 비밀: 제품 변경에 비밀 경로가 없다. fixture 쪽 규칙은 R1-11에서 다룬다.
- 녹음 경로: a·b·c 모두 recording·desktop·capture를 바꾸지 않는다.
- 계약은 전원 장애 내구성을 주장하지 않는다.
- I5: R1-02·R1-03의 결함이 생겨도 다른 bytes 실행이 아니라 AI 실패로 끝난다.

## 6. 동의하는 사항

- 8항목의 OPEN 판정과 file:line이 맞다.
- D1 A(`refresh_cleanup` 결선)가 맞다. G11b와 파일이 겹치지 않는다.
- MY1 "다른 root" 함정, `_PENDING`, `Modals` fake 함정, (f) 전제, child 응답 때 폐기 대안을 배제한 근거가 원문과 맞다.
- D11 A가 합리적이다.
- D2·D3·D4·D6·D7·D8·D9 B·D10에 동의한다. 단 D7에는 R1-01의 조건이 붙는다.
- OBS-13b-1·2의 산술이 맞다.

## 7. 보지 않은 것

- 시험, 변이, 실제 모달, 실제 NTFS hardlink·junction guard는 실행하지 않았다.
- Qt escape 버튼 규칙은 실행으로 확인하지 않았다.
- research 문서는 인용한 줄만 대조했다.
- 진행 중 후보는 diff와 파일 목록만 보았다.
