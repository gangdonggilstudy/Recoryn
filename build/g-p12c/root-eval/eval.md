EVAL — G-P12c: severity S3 / AGREE 8 / DISAGREE 0 / factual 7

- **평가자:** root 독립 평가 하위 에이전트(Claude, rcy-claude04가 위임). 범위 작성자 rcy-claude-p8과 다른 세션이다. 같은 모델 사이의 검토(D06 예외)이므로 인간 전문가나 실장비 검증을 대체하지 않는다.
- **기준:** main `ddbb909`. `4d7b297`(보고서 BASE)과 비교하면 docs 2개와 `tests/ui/test_resource_policy_ui.py`만 다르고 `src/` 변경은 0이다. `ui/content.py`의 LF sha256은 `29c9978d…`로 보고서와 같다. `ui/main.py`는 LF `47dc60f4…`, 1516줄이다.
- **입력:** `build/g-p12c/report.md` `dfac1d5b…`, `build/g-p12c/scope-draft.md`(165줄)
- **방법:** 코드만 직접 읽었다. 시험·재현 실행은 0이다. 보고서의 실행 수치는 다시 돌리지 않고 코드 경로만 대조했다. 이 파일 말고 쓴 것은 없다.

## 1. 핵심 주장 대조

| # | 주장 | 판정 | 근거(ddbb909 file:line) |
|---|---|---|---|
| C1 | A: `done` → `_refresh_candidates` → `selection_state`. `focus.restore`가 건너뛰어진다 | 확인 | `content.py:587-604`, `:603`, `:355`(`:358`, `:350`), `:604`. 확인 창은 `restore=False`(`:576`)다. 실제 전달은 `ai_bridge.py:407` `finished` → **`:424`** `done(value)`이다(F1). `_tasks`와 busy는 `done`보다 먼저 정리된다(`:408-409`). busy가 묶여 남지 않는다 |
| C2 | B: `_version_changed` → `store.transcript`에 예외 처리가 없다 | 확인 | `content.py:144`, `:674-676`. gone은 `store.py:450` `KeyError(revision_id)`다(CASCADE `store.py:298`) |
| C3 | C: `load`가 311에서 먼저 대입한 뒤 312·315·339를 처리 없이 읽는다 | 확인 | `content.py:311-315`, `:339`. 읽기 **전에** 바뀌는 상태가 더 있다: `:289-290` AI 상태 초기화, `:302-308` 세대 증가·열람 초기화·`announcer.advance`(Q3 조건) |
| C4 | D: `select_version` 681 | 확인하고 누락 1건 | `content.py:147`, `:681`. 완료 콜백 **`:686` `lambda value: self.load(session_id)`도 GUI thread에서 load를 부르는 6번째 경로**인데 열거에 없다. 이 콜백에는 세션 guard도 없다(F7) |
| C5 | E: `saved` 706·709·710 | 확인 | `content.py:700-712` |
| C6 | 선택 경로는 main.py guard가 막는다 | 확인 | `main.py:774-785`의 guard는 `(KeyError, ValueError, OSError)`다. `StateConflict`·`ValidationError`는 ValueError 하위다(`domain/__init__.py:25`, `:29`). load보다 먼저 `get_session`(`:775`)이 실패한다 |
| C7 | T8 폴더만 있음 | 확인(코드) | `main.py:768-773`은 패널을 끄고 return한다. tick은 `selected_session()`만 본다(`ai_bridge.py:1360`) → `:1391` load → `library.py:1290-1291` `KeyError` |
| C8 | 예외 출처 | 확인 | `library.py:1124-1139`(`_live`). `:1041`은 `deleted_sessions` 행을 상태와 무관하게 의도로 본다. `.tmp-`는 `:1054-1058`에서 Incomplete가 되고 `:1035-1037`에서 다시 던져진 뒤 `:1135-1137`에서 DHU가 된다. `store.py:364-382` |
| C9 | tick이 실패하면 `_tick`의 나머지가 건너뛰어진다 | 확인하되 범위 보정 | §1.1 |
| C10 | 녹음 자체는 계속된다 | 확인(코드) | §1.1 |

### 1.1 `_tick`이 건너뛰는 범위·지속성·녹음 영향

- **실패 지점:** `main.py:1421` `self.ai_bridge.tick()` ← `ai_bridge.py:1391` `panel.load`
- **건너뛰는 것(main.py):**
  - `:1422-1424` 장치 health alert
  - `:1427` `_show_capture_status`(REC·일시정지 indicator)
  - `:1431` 트랙 건강 표시
  - `:1432-1434` **저장 오류 indicator와 alert**
  - `:1435-1438` **dropped frame alert**
  - `:1439-1450` 수락 오디오
  - `:1451-1454` 미터
  - `:1455-1457` 삭제 대기 표시
- **건너뛰지 않는 것:** `:1415` 이력 요청, `:1418-1420` 경과 시간
- **건너뛰는 것(`DesktopAI.tick` 안):** `:1392-1444` AI 상태 블록과 **`:1445` `_live_tick()`**. 보고서 서술에는 `_live_tick()`이 빠져 있다(F5).
- **지속성: key가 바뀔 때마다 1 tick이다.**
  - `_last_snapshot = key`가 load 앞(`:1390`)에 있다. 그래서 key가 같으면 다음 tick부터 load하지 않는다(`:1388`).
  - key(`:1378-1387`)는 세션, JobRecord, reader, resource_ack, admission_error, 정책 텍스트로 이루어진다. JobRecord(`jobs/__init__.py:41-54`)에는 heartbeat나 시각 필드가 없다. 그래서 key는 상태가 전이할 때만 바뀐다.
  - busy이면 대입도 미뤄진다(`:1389`).
- **손실은 없다. 표시가 최대 1 tick(250 ms) 늦을 뿐이다.**
  - `observations()`는 복사본을 돌려주고 비우지 않는다(`app/desktop.py:357-359`). 비우는 곳은 start의 `:126`뿐이다.
  - `storage_failed`는 `_writer_error` 상태다(`recording.py:164-172`, `:179`). `dropped_frames`는 누계다.
  - 그래서 다음 tick이 같은 내용을 다시 그린다.
- **녹음은 계속된다.**
  - capture와 writer는 자체 thread에서 돈다. `_tick`은 읽기만 한다(`capture_progress`, `health_snapshot`, `chunks`).
  - 단, **저장 실패를 사용자에게 알리는 경로는 `_tick` 폴링 하나뿐이다.** `_fail`에는 UI 콜백이 없다(`recording.py:164-172`).
  - 따라서 tick이 **매번** 실패하는 경로가 있으면 저장 실패가 숨겨진다. 그런 경로를 하나 찾았지만 G-P12c 소유가 아니다(§7 X-1).

## 2. 심각도 재판정: **S3 유지**

| 관점 | 사실 | 등급 영향 |
|---|---|---|
| 쓰기·데이터 | 잘못된 쓰기는 0이다. A·E의 쓰기는 의도보다 먼저 commit됐다. busy가 묶여 남지 않는다(`ai_bridge.py:408-409`) | S1 사유가 없다 |
| 녹음 독립 | G-P12c 경로의 tick 실패는 key 변경당 1 tick이다. 표시 원천이 비워지지 않는 상태값이라 다음 tick에 복원된다. 녹음 thread에는 영향이 없다 | S2 근거가 부족하다 |
| 실제 앱 도달성 | 의도는 창 삭제와 대기 재시도(`window.operation`)에서만 생긴다. T5·T8에서는 main.py가 먼저 패널을 끈다(`:763`, `:771`, `:781`). 그래서 OBS-3 불일치는 꺼진 패널 안의 표시 문제에 그치고 편집·export 오조작으로 이어지지 않는다 | 표시 문제다 |
| 사용자 영향 | 안내가 없다. AI 상태가 key 변경 때까지 멈춘다. A는 초점을 복원하지 않는다(경쟁 창이 필요하며 G12R-10과 같은 부류 S3). T8은 평범한 선택으로 결정적으로 생기지만, 결과는 stderr 출력과 1 tick 지연이다 | S3 |
| 불변식 위반의 소유 | "AI 실패가 녹음 표시를 가림"은 GS-P01 root eval(GD-22행)이 이미 불변식 위반으로 판정했다. GS-P01b C-R4(GD-26 순서 변경·격리, M6·M7 필수)가 구조로 닫는다. G-P12c는 원인 하나를 없앨 뿐이다 | G-P12c 등급을 올릴 사유가 아니다 |

- **결론:** 녹음 중 `_tick`이 건너뛰어지는 문제는 G-P12c 경로에서 1회성이고 손실이 없다. 그래서 G-P12c를 S2로 올리지 않는다.
- **G12R-11 종결 근거에 적을 것:** "녹음 표시 불변식은 GS-P01b C-R4로 닫힌다". G-P12c만으로 그 불변식이 닫혔다고 쓰지 않는다(`quality-system.md:112` "제품 원칙 위반은 예외 처리하지 않는다").
- **재판정 조건(미검증):**
  - (1) G-P12c load 실패가 매 tick 반복되는 key 경로를 찾으면 S2로 올린다.
  - (2) 창 모드(stderr None)나 frozen 배포에서 slot 예외가 종료나 대화상자를 일으키면 S1 또는 S2로 다시 본다.
  - (3) GS-P01b C-R4가 공개되지 않으면 그 위험은 GS-P01b가 추적한다.

## 3. root 결정 8건

### Q1 D·E 포함: **AGREE**

- 권고: 포함
- 근거: 같은 파일, 같은 기제(GUI thread에서 store를 예외 처리 없이 읽음), 같은 실패 계약(삭제 계열 읽기 실패 → 안내, 상태 일치, 쓰기 0)이다. `push-units.md:7`의 "실패 계약 하나"에 맞는다. 빼면 G12R-11을 CLOSED로 바꾼 뒤에도 같은 결함이 남는다.
- **조건:** 완료 콜백 `:686`(load 호출)을 경로 D2로 추가하고 행을 둔다(F7).
- `:686`의 세션 guard 부재는 늦은 완료라는 다른 계약이라 관찰로만 남긴다. 다른 세션으로 바꾼 뒤 완료되면 패널이 옛 세션을 load하지만, 다음 tick에 key가 달라 스스로 복구된다.

### Q2 예외 집합: **AGREE**

- 권고: `(KeyError, StateConflict, ValidationError)`
- 근거:
  - 같은 파일의 기존 처리 5곳(`:427`, `:471`, `:550`, `:808`, `:920`)과 같은 집합이라, 파일 안 계약이 하나로 유지된다.
  - `OSError`·`sqlite3.Error`는 저장 I/O라는 다른 실패 계약이고 문구도 달라진다.
  - tick 경로의 OSError·sqlite3.Error는 GS-P01b C-R6 안전 집합이 main.py 호출 지점에서 잡는다.
  - KeyError가 필수라는 데 동의한다(B gone, C3).
- **조건:**
  - (a) content 내부 slot(A·B·D·E)에서 OSError·sqlite3.Error가 여전히 나가는 문제를 새 관찰 행으로 등록한다(S3, 소유 후보 P10).
  - (b) KeyError 문구를 삭제 문구와 분리한다(Q7).
  - (c) KeyError 제거 변이를 필수로 둔다(§5 K3).

### Q3 OBS-3 content 부분 포함: **AGREE**

- 권고: 포함
- 근거: **포함이 사실상 필수다.** load 경계만 넣고 선대입을 두면, 예외는 사라지지만 "새 세션 id + 이전 내용"이 **조용히** 남는다. 지금보다 나빠진다.
- GD-13(a)에 따라 content.py 내부는 G-P12c 소유다. root eval R2도 범위를 명시적으로 넓히는 것을 허용했다.
- **조건:** 읽기 전에 일어나는 상태 변경을 모두 정리한다. `:289-290`, `:302-308`, `:311`을 읽기 뒤로 옮기거나 실패 처리에서 명시적으로 정한다.
- ai_bridge의 선대입(`:1390`)과 OBS-4는 G11b에 남긴다.

### Q4 다른 세션 전환 실패 시 화면: **AGREE**

- 권고: 비우고 안내한다
- 근거: 목록은 이미 새 세션을 선택했다. 이전 내용을 어떤 id로 유지하든 오귀속이다. 비우면 export(`:942`, revision None이면 return)와 편집도 자연스럽게 막힌다. GS-P03a와도 안전하다.
- **조건:**
  - (a) 안내는 `show_transcript(None)`(`:658` "전체 전사를 실행하세요")보다 **뒤에** 쓴다. 그래야 삭제 중인 세션에 전사 실행을 권하지 않는다.
  - (b) 비운 상태의 정의(새 id 유지)를 GS-P01b AP-1 초기화(`main.py:1061-1063`, `session_id=None`)와 대조해, 두 문서에 모두 적는다.
  - (c) C2 oracle을 이에 맞게 좁힌다(K11).

### Q5 새 시험 모듈: **AGREE**

- 권고: 새 모듈
- 근거: HEAVY `test_basis_a11y_ui`(1254)에 더하지 않는 것이 맞다.
- **조건:** G-P12b는 ID census `tests/property/test_basis_a11y_case_space.py`도 고쳤다(de27a81, 6파일).
  - G12C ID는 이 census(`G12-*` 2,555행) 밖이다. 그래서 새 모듈 안에 자체 census(분모·유일성 단언)를 둔다.
  - cases 문서에는 "G12 census 밖의 별도 family"라고 적는다. 이렇게 하면 4파일이 유지된다.
  - census에 편입하는 쪽을 고르면 5번째 파일이 된다.

### Q6 순서: **AGREE**

- 권고: content.py 단위와는 직렬, GS-P01b와는 병행, 공개는 U2 뒤
- 근거: 파일 겹침은 실제로 0이다. GS-P01b와 OBS1-FIX는 main.py만 바꾼다. GS-P03a는 자기 계약(`contract-draft.md:138`)에 "G-P12c 뒤"라고 적었다.
- **조건:**
  - 파일은 달라도 시험의 의미가 맞물린다. §6의 3건(R4·R6 주입 위치, `_tick` 순서 oracle, 패널 불가 상태)을 두 단위 문서에 모두 적는다.
  - 나중에 공개하는 단위는 두 단위를 합친 tree에서 맞물린 행을 다시 돌린다.
  - p8이 GS-P01b를 구현하고 있고 G-P12c 범위도 썼다. 그러므로 G-P12c의 구현과 검토는 다른 세션이 맡는다.

### Q7 진행 중과 완료를 구별하지 않음: **AGREE**

- 권고: 구별하지 않는다
- 근거: 두 상태가 같은 예외로 보고된다(`library.py:1041` → `:1139`). 구별하려면 읽기를 하나 더 해야 하는데, 그 읽기도 같은 이유로 실패할 수 있다.
- **조건:** 문구를 세 가지로 닫는다.
  - StateConflict: "삭제됐거나 진행 중"
  - ValidationError: "삭제 이력 확인 불가"
  - **KeyError: "찾을 수 없음, 목록이 바뀜"**(선례 `main.py:783`). C3는 삭제된 세션이 아니라 catalog 행이 없는 폴더다. "삭제됐다"고 쓰면 거짓 안내가 된다(F6).

### Q8 C3 포함: **AGREE**

- 권고: 포함
- 근거: 같은 load 경계가 KeyError를 잡으면 함께 닫힌다. 평범한 선택만으로 결정적으로 생긴다. 근본 원인(tick이 DIRECTORY_ONLY 세션을 load함)을 G11b 관찰로 넘기는 것은 GD-13(a)에 맞다.
- **조건:**
  - C3 행은 실제 MainWindow 경로(inventory의 DIRECTORY_ONLY 항목 선택 → tick)로 구동한다.
  - 문구 oracle은 Q7의 KeyError 문구를 쓴다.

## 4. 사실 오류와 불일치(7건)

| F | 위치 | 내용 | 정정 |
|---|---|---|---|
| F1 | report §1 A, scope §1 A행 | `done(value)`는 `ai_bridge.py:424`에 있다(`finished` `:407-424`). 문서에는 `:421`, `407~422`로 적혀 있다 | 행 번호 |
| F2 | scope §4·§3-7, report §4 | `_tick`의 `ai_bridge.tick()`은 `main.py:1421`이다(§4의 1420은 틀림, 보고서 §1의 1414~1421은 맞음). `_show_summary` 선례는 `:1061-1063`이다(`:1060` 아님) | 행 번호. OBS1-FIX와 GS-P01b 공개 뒤 다시 고정한다 |
| F3 | scope §7 | 새 모듈 행 수 "26 또는 38"이 §5 합계 29·41과 다르다(r19 보강 전 값으로 보인다) | §5 값(권고 반영 시 §5 끝) |
| F4 | scope §5 ID | `G12C-{P}-{F}[-{O\|U}]`에는 T 축이 없다. 그래서 C 실제 `_tick` 2행의 ID가 C1·C2 핵심 행과 겹친다. report는 `{O\|U\|T}`다 | T 접미를 넣고, 고정 ID 목록으로 유일성을 단언한다 |
| F5 | report §3b·§4, scope §1 C행·§4 | 건너뛰는 범위에서 `_live_tick()`(`ai_bridge.py:1445`), 저장 오류 indicator, dropped alert(`main.py:1427-1438`)가 빠졌다. "G-P12c 뒤 tick 부수 효과가 사라진다"는 load에서 나온 예외에만 맞다. `_live_tick`의 `get_session`(`:1513`, R6b)과 `chunks`(`main.py:1439`, R7)는 남는다 | 문장을 load 유래로 한정하고, 나머지는 GS-P01b C-R4 소유로 적는다 |
| F6 | scope §3-1, Q8 | KeyError를 삭제 문구로 덮으면 C3(삭제되지 않은 DIRECTORY_ONLY)에 거짓 안내가 나간다 | Q7 조건의 세 갈래 문구 |
| F7 | report §2 AST 열거, scope §1 D행 | `select_version` 완료 콜백 `:686`의 load 호출이 빠졌다 | 경로 D2로 추가한다 |

## 5. 경우의 수 초안

**산술은 맞다.**
- 기본 분모: 12(6×2) + 6 + 4 + 2 + 2 + 0 + 1 + 2 = **29**
- Q2를 넓힐 때: 29 + 12 = **41**
- 변이: 5 + 1 + 1 + 1 + 2 = **10**

**문제와 권고**

| # | 항목 | 문제 | 권고 |
|---|---|---|---|
| K1 | 변이 "A의 finally 되돌림" | 예외 집합 안의 예외는 경계가 잡는다. 그래서 restore가 `finally`에 있든 순서대로 있든 똑같이 실행된다. 29행으로는 이 변이를 **구별할 수 없다** | A × 집합 밖 예외(OSError 또는 RuntimeError) 1행을 둔다. restore 1회를 단언한다 |
| K2 | 변이 "read-before-assign 되돌림" | Q4(실패하면 새 id로 비움)를 택하면 선대입 여부와 상관없이 최종 상태가 같다. 이 변이도 **구별할 수 없다** | C2 × 집합 밖 예외 1행을 둔다. 세션과 표시가 일치하는지(OBS-3 없음) 단언한다. GS-P01b 호출 지점 guard와의 경계도 함께 문서화된다 |
| K3 | KeyError | Q2에서 KeyError를 필수라고 했지만 제거 변이가 없다 | 필수 변이 +1(B-gone, C3가 검출) |
| K4 | D2 | F7 | 1행 추가 |
| K5 | C1 oracle | 같은 세션 poll이 실패하면 "표시 유지"라고 했지만(§3-4) 이를 단언하는 oracle이 없다 | 표시 revision id, 표 행, 콤보가 바뀌지 않음을 단언한다. 선택 변이로 "같은 세션 실패 시 비움"을 둔다 |
| K6 | T행 oracle | "tick 뒤 `_tick` 나머지 실행"은 GS-P01b C-R4(순서 변경·격리)가 공개되면 G-P12c 없이도 통과한다. 판별력을 잃고, "BASE에서 FAIL" 문장도 깨진다 | 판별 oracle을 ai_bridge 안쪽에 둔다: 같은 tick에 AI 상태 블록 적용(`show_ai_status` spy, `:1419`), `_live_tick` 호출 spy, 패널 안내 토큰. main.py 나머지 실행은 보조로 쓴다 |
| K7 | A·E commit oracle | "fault를 제거한 뒤 원본 읽기"는 history 행에서만 된다. intent는 `deleted_sessions` 행이 남는다. gone은 CASCADE로 content가 지워진다 | intent: 읽기 전용 raw SQLite로 commit을 확인한다. gone: "추가 쓰기 0"만 단언한다. 쓰기 counter는 raw DB 행 수와 `state_version` 차이로 보강한다 |
| K8 | 안내 oracle | announcer 알림 횟수와 초점 불이동을 단언하는 oracle이 없다. G-P12b 선례는 "알림 1회"다 | announce spy 1회, A를 뺀 경로에서 초점 불변 |
| K9 | U 2행 | F가 정해지지 않았다. "초점을 옮기지 않음" 행은 A 핵심 행과 겹칠 수 있다 | F를 정하고, 겹치면 대체한다 |
| K10 | A 경쟁 순서 | `case-space.md:31` 기준 DAG는 {W commit → F done}이고 I(의도)가 들어갈 자리는 3개다. 행은 결함 순서 1개뿐이다 | 나머지 2순서를 근거와 함께 기록하거나 대조행으로 둔다: I<W는 failed 경로, F<I는 결함 없음 |
| K11 | C2 oracle | "같거나 비어 있다"는 OR 조건이라 Q4에서 거절한 안도 통과한다 | Q4를 채택하면 "비어 있음 + 안내 + status에 전사 실행 권유 없음"으로 좁힌다 |

**권고 분모와 변이**
- 좁은 Q2 분모: 29 + A×X 1 + C2×X 1 + D2 1 = **32**
- 필수 변이: 10 + KeyError 1 = **11**. 권장 변이로 announce 누락 1개를 더한다.
- 넓은 Q2를 택하면 X가 집합 안이 된다. 그때 K1·K2의 "집합 밖" 행에는 RuntimeError를 쓴다(GS-P01 R6-XO 선례).

**oracle 독립성:** excepthook, restore spy, 손으로 쓴 토큰, raw DB는 제품 helper에 의존하지 않는다. cases 문서에 "제품 경계 helper와 문구 상수 import 금지"를 명시한다.

## 6. 다른 단위와의 충돌

### GS-P01b

- **범위:** main.py. p8이 구현 중이고 BASE는 OBS1-FIX 후보 `6a69f8ce`다.
- **파일 겹침:** 0
- **의미 충돌:**
  - (1) R4·R6 행의 X1·X2와 StateConflict 계열 X5를 store 읽기에 주입하면, G-P12c 뒤에는 load가 이 예외를 삼켜 행이 공허해진다. 그러면 M4·M6은 좁은 Q2에서 X7 행으로만 검출되고, 넓은 Q2에서는 검출 근거가 더 줄어든다.
  - (2) C-R4의 순서 변경이 G-P12c T행 oracle을 무력화한다(K6).
  - (3) "표시 불가" 상태가 둘이 된다. AP-1은 `session_id=None`이고 G-P12c Q4는 새 id를 유지한다.
- **조치:**
  - (1) GS-P01b의 주입 지점을 호출 지점(`ai_bridge.selection`·`tick` 또는 `panel.load` 자체)으로 고정한다.
  - (2) K6을 적용한다.
  - (3) 두 문서에 두 상태 정의를 함께 적는다.

### GS-P01c

- **범위:** main.py 결과·경고 slot
- **파일 겹침:** 0
- **의미 충돌:** G-P12c 안내가 `window.warning`에 쓰이면 alert 우선 계약과 부딪힌다.
- **조치:** G-P12c 계약에 "안내는 패널의 `status`와 `candidate_info`에만 쓰고 warning slot 쓰기는 0"을 명시하고 단언한다.

### OBS1-FIX

- **범위:** main.py `operation`·`_update_controls`
- **파일 겹침:** 0
- **의미 충돌:** 없다. main.py 행 번호만 바뀐다(1516줄 → 1542줄).
- **조치:** T행은 행 번호가 아니라 timer나 공개 호출로 구동한다.

### GS-P03a

- **범위:** content.py export `:941-961`과 새 app 모듈
- **파일 겹침:** 같은 파일이지만 hunk는 분리된다.
- **의미 충돌:** `status` label을 함께 쓴다(export 완료·AI busy 안내와 삭제 안내). Q4의 비움이 export 오귀속을 막는다.
- **조치:** GS-P03a 자기 계약대로 G-P12c 공개 뒤에 진행한다.

### GS-P09

- **범위:** content.py, ai_bridge.py, store
- **파일 겹침:** 같은 파일
- **의미 충돌:** load와 목록 구조가 바뀔 수 있다.
- **조치:** G-P12c를 먼저 한다(작고 독립적이다).

### U2

- **범위:** store.py, library.py
- **파일 겹침:** 0
- **의미 충돌:** 예외 형과 `.tmp-` fixture 사실이 바뀔 수 있다.
- **조치:** U2 공개 tree에서 X1·X2의 형과 gone 동작을 다시 확인한다. GS-P01 r4 `contract.md:123`과 같은 조건이다.

## 7. 범위 밖 교차 발견(root 보고)

**X-1 [코드 추론, 미재현] 녹음 중 저장 실패가 UI에서 계속 숨겨질 수 있는 경로**

- **조건:** 두 조건이 겹쳐야 한다.
  - 녹음 중에 삭제 이력 `.tmp-` 잔여(DHU)가 생긴다.
  - "녹음 중 임시 전사"(`main.py:383-384`, 기본 꺼짐)가 켜져 있다.
- **흐름:**
  1. `_live_tick`(`ai_bridge.py:1500-1513`)의 `get_session`이 매 tick DHU를 낸다.
  2. 그러면 `ai_bridge.tick()`이 매 tick 실패하고, `main.py:1422-1457`이 **매 tick** 건너뛰어진다.
  3. 같은 잔여 때문에 writer의 의도 확인(`_coordination.py:106-113` → `library.py:1065-1070`)이 append를 거부하면 `storage_failed`가 된다.
  4. 이를 보여 줄 유일한 경로(`main.py:1432-1434`)가 막혀 있다. 반면 경과 시간(`:1418-1420`)은 계속 흐른다.
- **판단:** "조용한 손실 금지"에 해당한다.
- **소유:** G-P12c가 아니다. GS-P01b C-R4(GD-26, 아직 판정 전)와 G11b(R6b, GD-18 범위 밖)다.
- **권고:**
  - GD-26을 지금 "순서 변경 + 격리"로 판정한다.
  - 이 경로를 1행으로 재현한다.
  - 재현 결과로 등급을 정한다: S2 후보이고, writer 거부와 표시 부재가 확인되면 S1을 검토한다.

## 8. 미검증

- 시험과 재현은 실행하지 않았다. 보고서의 실행 수치(56/56, 63/63, 36/36 등)도 다시 돌리지 않았다.
- PySide6 6.12의 창 모드(stderr None)나 frozen 배포에서 slot 예외가 어떻게 동작하는지 확인하지 않았다. 저장소에 사용자 정의 `sys.excepthook`은 없다(grep 0).
- X-1 전체를 재현하지 않았다. 실행 중 `.tmp-` 잔여가 얼마나 자주 생기는지(Windows AV 잠금 등)도 확인하지 않았다.
- U2 tree에서 예외 형을 확인하지 않았다. `:686`의 늦은 완료가 실제로 생기는 창의 길이도 확인하지 않았다.
