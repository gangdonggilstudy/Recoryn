FACTCHECK_R3: MISMATCH 2 / NOT_FOUND 1 / OVERSTATED 1 / MATCH 62

# GS-P01 계약 r3 사실 대조

- 대상: `build/gs-p01-contract/r3/work/edits-r3.json`의 new 문장 52개(r2에서 그대로 온 문장은 제외). 판정은 조립된 최종 `contract.md`·`cases.md`의 행을 기준으로 했다.
- 기준 원문: `git show fb6c500:src/recoryn/ui/main.py`, `fb6c500:src/recoryn/storage/library.py`, `fb6c500:src/recoryn/ui/privacy.py`(fb6c500·4d7b297·cf1e561·작업 트리에서 동일, `git diff --quiet` 확인), `fb6c500:src/recoryn/app/desktop.py`, `src/recoryn/app/history.py`, `git diff -U0 fb6c500 4d7b297 -- src/recoryn/ui/main.py`.
- 방법: 정적 읽기, grep, sha256만 사용. pytest·빌드·네트워크는 실행하지 않았다.

## 1. 문제 항목

| # | 위치 | 문장 일부 | 판정 | 원문 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| P1 | cases.md:75(edit 16, 단위 a "GD-23 A의 부수 결과") | "`REVOCATION_PERSISTED` announce, `:1587-1600`" | MISMATCH(경미) | privacy.py fb6c500: `if ... action == "revoke":`가 1587행이고, `self.announcer.announce(`는 1589행이다. `version=(...)` 튜플은 1594~1602행, 호출을 닫는 `)`는 1603행이다. 인용 범위가 호출 중간(1600 `intent.scope.kind,`)에서 끊긴다 | `:1587-1603`으로 고친다 |
| P2 | cases.md:110(edit 40, 단위 b Q1S 하위 항목) | "fb6c500 `main.py:701-705`·`:731-735`" | MISMATCH(경미) | main.py fb6c500 731~734행은 선택 소실 분기(`if self.selected_session() != current:` … `emit(..., None)`)이고, 735행은 `else:`다. 같은 사실을 인용한 contract.md:284(OBS-8)는 `:731-734`라 r3 안에서 범위가 다르다 | `:731-734`로 통일한다 |
| P3 | contract.md:178(edit 13, b.0 "대응이 덮지 않는 부분" Q5-P) | "PAUSED는 메모리 판단 X3 대상 집합에만 있다" | OVERSTATED(경미) | 핵심 사실은 맞다. OBS1-FIX case-space.md §2(36행) M 축은 ACTIVE/ENDED/STOPPING이고, 사례 표 58~67행에서 PAUSED로 시작하는 행은 없다. 다만 PAUSED는 X3(98행) 말고도 세 곳에 나온다. R2 요구의 메모리 판단 집합(16행), OB-03의 기대 결과 `control_mode PAUSED`(60행), 그 report §2(24행)·§4(49행)다. 그래서 "X3에만 있다"는 문언은 사실보다 강하다 | "PAUSED에서 시작하는 행은 없다. PAUSED는 R2 메모리 판단 집합(16행)·변이 X3(98행)과 OB-03의 결과 상태(60행)에만 나온다"로 바꾼다 |
| P4 | contract.md:17(edit 21)과 cases.md:3(edit 34) | "(report.md \"직접 확인한 것\")", "(열거 결과 대조는 report.md)" | NOT_FOUND | 대조 시점의 `build/gs-p01-contract/r3/`에는 cases.md·contract.md·response.md·research/·work/만 있고 report.md가 없다. "직접 확인한 것" 절은 `r2/report.md:66`(§4)에만 있다. 인용된 내용 자체는 성립한다. r2·r3 `case-ids`의 ID 465개는 순서까지 같고 counts도 같다(이 대조에서 직접 비교) | r3 report.md를 제출 전에 작성하고 그 절 이름을 맞춘다. 또는 경로를 `r3/report.md`로 명시한다 |

## 2. MATCH 요약(62)

### 2.1 GD-23 A 반영(11)

- privacy.py의 인용 행이 모두 맞다.
  - `_changed`의 nonce 교체는 `:1175`다.
  - 명령 응답의 세대·nonce 검사는 `:1546-1550`이다.
  - 확인 대화상자 뒤 commit 직전의 재검사는 `:1565-1570`이다. `_closed`·`closing`·nonce를 다시 보고 1570에서 return한다.
  - `_action`의 nonce 교체는 `:1681`이다.
  - `_command_nonces` 대입은 1175·1681 두 곳뿐이다(grep).
- 중간 edit 1·2에는 `:1565-1569`가 있었다. edit 14·15가 이를 바꿔 최종 contract.md:130·140에는 `:1565-1570`만 남았다.
- 범위·데이터 종류 콤보 변경은 세대도 명령 nonce도 바꾸지 않는다. 두 콤보는 `_show_scope`에 연결돼 있고(privacy.py:911-914), `_show_scope`는 `_request_view`와 `_render_scope`만 부른다(1510-1512). 선택 세대는 `select_session`(1030)에서만 바뀐다.
- G2B 영향 6행의 ID가 case-ids-r3.json에 모두 있다. `GSP01A-G2B-E2-ECR-stt-T`, `-E2-ECR-summary-T`, `-E2-ECR-summary-D`와 E3의 같은 세 행이다. stt 사건은 7개이고 D가 없으며, summary 사건은 8개라 산식과 맞다.
- "확인 대화상자 0", `_request_view` 0, status 미기록의 기대가 코드 흐름과 맞다. T·D 뒤 도착한 응답은 1550에서 return한다. 그래서 `_confirm_proposal`(1563), 오류 기록(1555-1557), `_request_view`(1604)에 닿지 않는다.
- E3 key 결과도 버려진다. `key_done`이 동작 시점 nonce로 `PrivacyReply`를 만들기 때문이다(1691-1692). key는 provider·endpoint 단위다(`_vault_key` 1169-1170, `CredentialTarget` 1689).
- 설정 변경(`_changed`)과 선택 세대 변경 때도 commit 결과가 버려진다는 문장이 맞다. nonce와 세대 검사가 같은 지점(1546-1550)에 있다.
- GD-03 조건(key 저장 오류도 지움)은 decisions-r1.json `adopt_draft_recommendation`의 GD-03과 contract.md:38·139에 있다.
- MG9(T·D nonce 교체 제거)를 넣으면 6행의 응답이 다시 적용되므로 검출된다(추론). decisions-r2 GD-22a가 필수로 올린 변이는 MG10·MG11뿐이다.
- decisions-r2 GD-23 문구("replace the request nonce … closes the G2B E2/E3 x E/Cx/R x T/D oracles")와 맞다.

### 2.2 RV-01 대응표(9)

- 대응표의 변이 결과 인용이 맞다. 인용 행은 모두 OBS1-FIX case-space.md다.
  - M1→X7: 146행에서 X7은 OB-04·OB-05·RM-03으로 KILLED다.
  - M2→X4·X5: 143·144행에서 X4·X5는 OB-05·RM-03으로 KILLED다.
  - M9→X1·X2: 140·141행에서 X1·X2는 OB-06으로 KILLED다.
  - 변이 이름은 96~103행 정의와 같다. X1은 Task 생성 실패 복구 제거, X2는 연결·시작 실패 복구 제거, X4는 확실히 활성일 때만 정지, X5는 알 수 없음을 비활성으로 취급, X7은 DHU를 잡지 않음이다.
- 사례 행 인용도 맞다.
  - Q5→OB-01·OB-05는 58·62행이다.
  - Q6→OB-01·OB-02는 58·59행이다. 두 행의 BASE 관측 열에 "(Q6-STOP)"과 "(Q6-CLOSE)"가 있다.
- M1·M2·Q5·Q6의 의미는 r1 cases-draft.md와 같다(165·166행, 250·251행).
- "R1 예외 종류 축" 항목이 맞다.
  - R1의 X축은 X1·X2·X3·X6·X7이다(cases-draft.md:126·138).
  - OBS1-FIX 주입은 DHU뿐이다(case-space.md:77-78).
  - KeyError·OSError·sqlite3.Error를 잡는다는 서술은 report.md:25(§2)에 있고 행으로 고정돼 있지 않다.
  - 계약이 빠뜨린 X2 `StateConflict`는 `ValidationError`와 같이 `ValueError`를 상속한다(`domain/__init__.py:25`·`:29`). 따라서 "ValueError 계열" 서술과 어긋나지 않는다.
- "R1c 다른 호출처 5곳" 항목이 맞다. 다섯 곳은 cases-draft.md:127의 `:460`·`:469`·`:479`·`:737`·`:1185`이고, OB-07은 `operation()` 안의 갱신 1회만 다룬다(case-space.md:64).
- decisions-r2 RV-01("Q5/Q6->OB-01/OB-02/OB-05", "26 + MG10 + MG11 = 28 … 3 mapped")과 맞는다.

### 2.3 변이 집계(5)

- 필수는 a 6, b 11, c 11로 합계 28이다(cases.md 2절 표 목록을 직접 셈).
- 권고는 b M17~M24 8개와 c MO-12·MLT-1 2개로 10이다. 모두 채택하면 38이 된다.
- OBS1-FIX 대응은 3이다.
- r2의 필수는 a 6, b 11, c 9로 26이다(r2 cases.md:38-41, pA report.md:23). 29 − 3 + 2 = 28이므로 29 + 2 = 28 + 3(=31)이 성립한다.

### 2.4 GD-11a(5)

- `_alert_text` 대입은 fb6c500의 `:162`·`:1457` 두 곳뿐이고, 4d7b297에서는 `:162`·`:1460`이다. 지우는 코드는 없다(grep).
- `_announce` 조건은 `:1189`(Q `:1192`)에 있다.
- `desktop.py:124-126`은 `with self._lock:`, `_meters.clear()`, `_health.clear()`다. desktop.py는 fb6c500과 4d7b297에서 같다.
- STARTED 기대 문단의 추론이 코드와 맞다.
  - `started()`는 warning에 직접 쓴다(main.py:561). 쓴 뒤에는 `warning.text() != _alert_text`라 1189 조건이 거짓이다.
  - `_tick`은 health가 비어 있지 않을 때만 `_alert`를 부른다(1419-1421).
  - `observations()`는 `_health`를 비우지 않고 복사해 돌려준다(desktop.py:357-359). 그래서 이전 녹음의 장치 alert는 `start()` 전까지 tick마다 다시 쓰인다. 이 점이 "무기한 가린다"를 뒷받침한다.
- decisions-r2 GD-11a의 근거 인용("main.py:162, :1457")과 같다.

### 2.5 RV-02 §2.1(19)

- library.py fb6c500의 인용 행이 모두 맞다.
  - `:1418`은 `list_sessions`이고, 이것이 `sessions_page`를 부른다(1423).
  - `:1370`은 `_require_history`다.
  - `:3398`은 `pending_deletions`의 `_require_history`다.
  - `:3831`은 NOT_FOUND 판정(3840)보다 먼저 온다.
  - `:1250`은 `_require_management_or_capture`의 `_require_history`이고, `:1455`는 `_admit_session`의 호출이다.
  - `_health_input`은 `HISTORY_UNAVAILABLE`이면 `StateConflict`를 낸다(1929-1932).
  - `get_session`(`:1284-1291`)은 `_live`만 본다. `chunks`(1694-1698)와 `capture_health`(1837-1838)는 `get_session`을 거친다.
  - `:384-386`은 `verify_deletion_history(fresh=True)`다.
  - `deletion_history_status`의 반환 dict는 398-404행이다.
- main.py fb6c500의 인용 행이 모두 맞다.
  - `:170-172`는 `_history_needs_refresh`와 `HistoryAuditCoordinator(initially_verified=…)`다. 닫는 괄호는 173행이다.
  - `:422-427`은 `set_suspended(True)`와 `invalidate_deletion_history()`다.
  - `:701-705`는 `(ValueError, OSError)`를 잡아 빈 목록과 문구를 만든다.
  - `:731-734`는 선택 소실 시 `emit(None)`이다.
  - `:756-757`은 None이면 return한다.
  - 창 생성자는 `refresh_sessions()`(206)를 부르고, `_request_history()`(211)도 부른다.
- 감사 task는 `_inventory_pool`에 넣는다(653). 이 pool의 max는 1이다(165).
- suspended 상태에서는 `request()`가 None을 돌려준다(history.py:55-56). 그래서 LT-07·LT-08은 `audit()`으로 READY를 되찾을 수 없다.
- 영수증 수명 30 s는 `LIFETIME_NS`(deletion_history.py:34)와 맞다.
- `audit()` 선례는 fb6c500 `tests/ui/test_device_policy_ui.py:264-275`의 `_request_history` → `_history_tasks` 대기 → READY 단언과 같다.
- 집계표의 b 값 112/102/16/10/8이 맞다.
  - 창 사용은 120 − C16P 8 = 112다.
  - 조사 §3.3의 101/15에 Q1S 1을 C로 옮기면 102/16이 된다.
  - 16의 내역은 R8 3 + R10 6 + Q4S 2 + Q8 3 + L12 1 + Q1S 1이다.
  - 예외는 Q1 3 + Q2 3 + Q3 2 + Q7 2 = 10이다.
  - 모든 ID가 case-ids-r3.json에 있다.
- 집계표의 c 값 69/67/37/2/0이 맞다. 37은 O1-K1 14 + LT-06 1 + G05 12 + S1 10이다. S1의 10은 REFUSAL·REFUSAL-SYNC·RECOVERED·FINALIZED·EXPORTED 각 2행이다.
- 공유 창이 허용되는 D=N T1 주입 28행이 맞다. R2-N 5(X1·X2·X3·X6·X7), R3 6, R4 4, R5 6, R6-N 4(X1·X2·X5·X7), R8 3을 ID로 셌다.
- Q1S를 "설계 확인"에서 C로 옮긴 근거는 조사 §3.1의 (a)안(rv02-receipt.md:138)이다.
- 단위 a에 이 전제가 걸리지 않는다는 문장이 맞다. privacy.py에는 Library·storage import가 없다(grep 0).
- 참고(문제 아님): §2.1의 1항 목록에는 "내보내기"가 없다. 그런데 집계표는 S1 EXPORTED를 C로 센다. 이 C 근거는 `capture_health_details`, 즉 "건강 상세" 경로다(rv02-receipt.md:49·163). 원하면 1항에 "(schema 2 내보내기 포함)"을 붙인다.

### 2.6 QTIMER 공개와 행 대응표(6)

- fleet-events.log 끝 20행에 `RCY PUSH recoryn(PRIV-QTIMER-S3 fb6c500..4d7b297 main; 4 files; trailers 0; candidate CI 51125763911 success3; …) 2026-12-22T18:55:17Z`가 있다.
- r2 작성 때의 task 브랜치 후보 상태는 17:40:25Z PROGRESS 행과 맞다.
- `git rev-parse main origin/main`은 둘 다 `4d7b297`이다. `git interpret-trailers --parse` 결과는 0이다. `git diff --name-only fb6c500 4d7b297`은 4파일이다.
- hunk(−469,2 +469,3 / −474,0 +476,2 / −1482 +1485,4 / −1487 +1493,2)가 실제 diff와 같다. 행 대응표의 각 구간(같음, 469~471로 바뀜, +1, +3, 1485~1488로 바뀜, +6, 1493~1494로 바뀜, +7)도 hunk에서 계산한 값과 같다.
- privacy.py는 QTIMER로 바뀌지 않았다. `cf1e561..fb6c500`의 src 차이도 0이다(diff stat은 tests·docs 3파일뿐).

### 2.7 OBS-8(1)

- OBS-8 서술이 코드와 맞다.
  - `list_sessions`가 실패하면 목록이 비고(701-705) 선택이 사라져 `emit(None)`이 나간다(731-734).
  - `_session_selected`는 `_update_controls` 뒤 None이면 return한다(755-757). 그래서 details의 `setPlainText`와 `ai_bridge.panel.setEnabled(False)`(760·778)에 닿지 않는다.
  - AI 패널의 tick 재로딩도 선택이 있을 때만 일어난다(ai_bridge.py:1360-1391).
- 보충: 같은 시점에 동의·비용 탭(privacy panel)은 `selection_pending()` → `select_session(None)`을 받는다(ai_bridge.py:444-452). "AI 패널"이 `ai_bridge.panel`을 가리킨다면 맞는 문장이다.

### 2.8 판정·입력 인용(6)

- sha256 전체 값이 인용과 모두 일치한다.
  - decisions-r2 `cc12dc1f…4841658`
  - pA report `5e045f20…895d8`
  - decisions-r1 `512c4d51…9495`
  - severity-decision `da070656…`
  - obs1 report `34b3802c…`
  - obs1-fix report `48f9a320…`
  - case-space `72ce1eb3…`
  - r2 report `f26a4137…`
- severity-decision의 input은 `0e8b8803`이다. 판정 시각은 18:00:53Z(03:00 KST)이고, obs1 report의 mtime은 2026-12-23 03:38:43 KST다. 117행에 사본 tree 삭제 문구가 있어 "판정 뒤(03:38 KST) 사본 삭제 문구"와 맞다.
- OBS1-FIX report 1행은 REVIEW_READY이고, 남은 일은 HEAVY(a11y 1254)와 비작성자 검토라고 적혀 있다. 검토자 "pB 또는 pA"는 severity-decision `unit`과 맞다.
- decisions-r2의 시각(18:50:02Z)과 다섯 결정의 요지가 contract.md:11과 맞다. pA 판정(ACCEPTABLE, OPEN S3 2: RV-01·RV-02)은 r2-review-pa/report.md:1·83·84와 맞다.
- r12 배정에 GS-P01-CONTRACT-R3이 있다(`build/d06-onboarding/assign-r12-sent.jsonl`).
- r2·r3의 ID 465개가 같다(set 동일, 순서 동일, counts 동일).

## 3. 확인하지 못한 범위

- **MG9 유일성.** "MG9는 C-G3b의 유일한 검출 변이"인지 보려면 MG1~MG8의 정의를 r2 전체에서 다시 읽어야 한다. 이번에는 읽지 않았다. 반례는 찾지 못했다.
- **Q1S 손상 방식.** 세션 데이터 손상(chunk descriptor)으로 바꾼 Q1S는 "실제 실패 형은 구현 때 확인"으로 유보돼 있다. A가 미완료 inventory에 들어가 `inspection_error`가 붙으면 details가 `세션: …` 접두 문구(main.py:759-763)로 가서 기대와 달라질 수 있다. 실행하지 않았으므로 미검증이다.
- **설계 조항의 기대.** C-G4의 "응답 전 CHECKING", C-G3의 T·D 오류 지움, 결과 영역은 설계상 새 동작이라 현재 코드와 대조할 대상이 없다.
- **실행 이력 서술.** "이 세션이 r2·r3에서 실행한 것은 분모 열거·조립 스크립트뿐"(edit 49)은 검증할 수 없다.
- **판정 입력 hash.** `0e8b8803`의 이전 본문은 남아 있지 않다. severity-decision의 input 필드로만 확인했다.
- **조사 원문.** r2 조사 `r2/research/unit-b.md`·`unit-c.md`와 response.md는 이번 대상이 아니라 읽지 않았다.
- **후속 상태.** OBS1-FIX의 비작성자 검토(fleet 18:53:57Z 배정)가 지금 어디까지 왔는지는 확인하지 않았다.
- **실행.** pytest·변이·실행 관측은 0이다. 모든 판정은 정적 읽기에 근거한다.
