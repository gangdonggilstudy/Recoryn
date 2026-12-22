**ACCEPTABLE — GS-P01-CONTRACT-R2-REVIEW / OPEN S0 0 · S1 0 · S2 0 · S3 2. 판정 반영 완료, F1~F8은 HEAD fb6c500 원문 대조로 모두 FIXED 확인, 분모·ID·변이 산술 일치, U2·AUDIT·RECEIPT-02·G1U와 파일 충돌 0. GS-P01a 착수 전에 GD-23 결정이 필요하다(§5)**

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | GS-P01-CONTRACT-R2-REVIEW(root 배정 r10) |
| 검토자 | rcy-claude-pa(w5:pA). 작성자(rcy-claude-p9)가 아니고 r1 평가자(root 하위 에이전트)도 아니다. 같은 pane의 이전 Codex와는 다른 세션이다 |
| 독립성 한계 | D06 예외(작성자와 검토자 모두 Claude). 인간 전문가 검토와 실장비 검증을 대체하지 않는다. 하위 에이전트는 쓰지 않았다 |
| 대상(raw sha256) | `r2/contract.md` 597cc36d…, `r2/cases.md` ece0b701…, `r2/response.md` c5d1ea7d…, `r2/report.md` f26a4137…(배정 값과 일치). 보조로 `r2/work/case-ids-r2.json` 04c24b88…, `case_ids_r2.py` 27140d93… |
| 기준 | root 판정 `decisions-r1.json` 512c4d51…, 독립 평가 `root-eval/eval.md` 71b7e3ac…, OBS-1 판정 `gs-p01-obs1/severity-decision.json` da070656… |
| 코드 기준 | HEAD = main `fb6c500`(src는 cf1e561과 같음). QTIMER 후보 `4d7b297`은 `git show`/`git diff`로 읽었다 |
| 방법 | 정적 대조만 했다. 시험·probe·변이 실행은 0이다. 분석 프로세스는 `case-ids-r2.json` 집계 1회뿐이다(실행 전 커밋 여유 7.3 GB). Git 쓰기·자동 메모리·네트워크는 0이고, 쓰기는 이 파일 하나다 |

## 1. 판정 반영(decisions-r1 + OBS-1 판정)

| 판정 | 요구 | r2 반영 | 결과 |
| --- | --- | --- | --- |
| GD 18 채택 | 권고대로 | contract §1 반영표. GD-03·06·08·09·15·17의 eval 조건까지 반영(E3 30행, G2S 8행, C-O7/LT, C-O4/C-O4b, C-L key·L13, C-R1~C-R1d) | 충족 |
| GD-10 | 장치 alert 중에도 삭제 결과를 결과 영역에(제품 변경) | C-O6, G05 alert{A0, A1}×4결과 8행(+재시도 4는 GD-10a) | 충족 |
| GD-11 | S1: 작업 결과 경로(내보내기 포함)를 결과 영역에. 전원 알림·즉시 안내 제외 | C-O5 6경로 + 동기 거부, S1 14행, C-O8/LT-08로 제외 경로 불변 고정 | 충족. STARTED의 warning 처리는 GD-11a(root 결정 요청) |
| GD-21 | 3단위 a/b/c, 순서 QTIMER → b → c, a 독립 | §3 단위표, 문서 3개, 순서 QTIMER → **OBS1-FIX** → b → c | 충족. OBS1-FIX 삽입은 OBS-1 판정의 "GS-P01b는 OBS-1을 갖지 않고 그 단위를 참조"와 b 행의 전제(`_update_controls` 무예외)에서 나온 정합적 구체화다 |
| GD-22 | 필수 29(24 + M4·M5·M6·M7·M9) | GS-P01 필수 26(a 6, b 11, c 9). M1·M2·M9는 검출 행이 OBS1-FIX로 갔으므로 제외하고 root 확인 요청 | 산술 일치(29 − 3). 귀속 추적 공백 → **RV-01** |
| F1~F8 구현 전 수정 | — | response §1 FIXED 주장 | §2에서 모두 FIXED 확인 |
| OBS-1 | S2이면 별도 단위 → 판정은 S1, GS-P01-OBS1-FIX 분리 | b.0, §6에 판정·재현 hash 인용. b에서 R1·R1c 20, Q5 2, Q6 2, C-R3, M1·M2·M9 제외 | 충족(귀속은 RV-01) |
| scope | main.py 단위는 QTIMER tree에서 행 재고정, U2 뒤 공개, OBS-3/4는 G11b 관찰, OBS-7은 QTIMER에 붙이지 않음 | §3 공통 조건·공개 시점, §6 | 충족 |

## 2. F1~F8 대조(HEAD fb6c500 원문 행)

| # | r2 주장 | 대조 결과 |
| --- | --- | --- |
| F1 | refresh는 `_action`이라 오류를 지운다. 기대를 "지워짐(기준선)"으로 | **FIXED 확인.** `privacy.py:893-895` refresh 버튼 → `self._action(k, "refresh")`. `_action`이 `:1682`에서 `_status_errors.pop(kind, None)`. `_refresh`(`:1514`)는 src 전체에서 호출처 0(grep). cases a.3 G2B 표 refresh 행 = "기준선: `_action`이 지움" |
| F2 | read model 위치 근거를 계획 P01/R2-O2 행과 P10 경계로 | **FIXED 확인.** `s3-bundle-plan.md:58` P01 행 "필요한 app 읽기 모델". `:33` R2-O2 행 "세대 검증 있는 비동기 읽기 … 필요한 app read model 추출은 P10과 경계를 먼저 정한다". `gs11-deletion-history-scale-cases.md:149`·`:380`은 GUI **목록** read model·worker 재사용 문구 |
| F3 | `tasks.py` SAFE_CODES는 계획 P01 범위 | **FIXED 확인.** `s3-bundle-plan.md:32` R2-O1 행 "필요 시 Task 안전 코드 목록". contract GD-09 행이 이를 밝히고 `tasks.py` 불변 |
| F4 | C-R1을 "선택 slot에서 main.py가 직접 부르는 get_session·chunks·capture_health 0"으로 좁히고 잔여 G1~G8 명시 | **FIXED 확인.** 선택 slot `main.py:743`의 직접 읽기는 `:772` get_session, `:773` chunks, `:794` capture_health. 남는 GUI 읽기는 `:755`→`_update_controls`의 `:489` get_session(G1)과 `:774` `ai_bridge.selection`(G2) → `content.py:311-312` |
| F5 | 두 닫힌 code만 정확 일치 매핑, 나머지 Task 규칙, C-O4b, K1×F2 2행 | **FIXED 확인.** Task 규칙은 `tasks.py:68-84`의 3단계(① `.code` ② 3형·args 1개·SAFE면 덮어씀 ③ 비SAFE면 `OPERATION_FAILED_MEDIA_PRESERVED`)로 c.1 서술과 같다. SAFE_CODES에 `CAPTURE_ACK_PENDING`이 있고 삭제 이력 code 2개는 없다. 출처는 `desktop.py:296`, 단언은 `test_desktop_independent.py:691`. O1에 K1×{A0, A1}×F2 2행(ID `GSP01C-O1-K1-A0-F2`/`-A1-F2` 계열) |
| F6 | QTIMER 후보 상태 갱신 | **FIXED 확인.** `4d7b297`, parent `fb6c500b…`, 4파일(main.py +15/−4, test_desktop_ui.py, 문서 2) |
| F7 | 직렬 `_inventory_pool`로 비동기 C→B 제외 + 동기 C 경로 Q4S 2행 | **FIXED 확인.** `main.py:164-165` `QThreadPool` + `setMaxThreadCount(1)`, shutdown `waitForDone` `:1491`. 동기 분기 `:758-763`(inspection_error)·`:765-770`(DIRECTORY_ONLY). Q4S 2행. Qt 같은 priority FIFO를 추론으로 표기한 점도 정직하다 |
| F8 | C-R9: `_render_sessions` 동기 except에 `sqlite3.Error` | **FIXED 확인.** `main.py:700` list_sessions, `:701` `except (ValueError, OSError)`. R8 3행 유지 |

그 밖에 직접 대조해 맞은 인용은 다음과 같다(행 번호 HEAD).
- privacy.py: `:911-914` 콤보 → `_show_scope`, `:1026-1039` select_session, `:1041-1050` selection_pending, `:1074-1076` pending 문구, `:1172-1180` `_changed`(pop `:1176`), `:1510-1512` `_show_scope -> str`, `:1544`, `:1546-1550`, `:1555`, `:1584`, `:1716`, `:1732`, `:1734`, `:350` revoke_pending. 시험 `test_privacy_ui.py:233-237`
- main.py: S1 경로 `:530`·`:561`·`:807`·`:899`·`:971`·`:997`, 범위 밖 `:434`·`:436`·`:542`·`:1466`, `_announce` `:1187-1191`, `_delete_result` `:1044-1052`, `_retry_done` `:1293`·`:1297`, `deletion_status` `:1195`·`:1221`, `_alert_text` 대입이 `:162`(초기 None)·`:1457`뿐, `recover_selected` `:859-866`(busy 검사 없음), `pause_resume` `:571`, 복구·확정 done `:895`·`:967`, 건강 대기 문구 `:818`, `_tick` `:1418`·`:1436`, 삭제 operation `:1025`
- ai_bridge.py: `:1388-1391`
- QTIMER 후보: success alive guard가 `done(result)` 뒤 두 줄만 감쌈(Q:469-471), failure guard Q:476-477, warning Q:481. hunk(−469 +469,3 / −474,0 +476,2 / −1482 +1485,4 / −1487 +1493,2)로 보아 HEAD 475~1481행 +3, 1488행 이후 +7이 맞다

## 3. 분모·유일 ID·oracle·변이 산술

`case-ids-r2.json`을 작성자 스크립트 없이 직접 집계했다.

| 단위 | 가족(선언 = 집계) | 합계 |
| --- | --- | ---: |
| a | G2A 168(2×2×2×21), G2B 90(3×2×15), G2C 10, G2S 8 | 276 |
| b | T1 75(R2 15+R3 6+R4 4+R5 6+R6 8+R6-XO 1+R7 18+R8 3+R9 8+R10 6), T2 21, L 13, C16P 8, C16W 3 | 120 |
| c | O1 35(16+12+2+3+2), LT 8, G05 12(8+4), S1 14(7×2) | 69 |
| 합계 | — | **465** |

- **ID:** 계획 ID 465개는 모두 유일하다(중복 0). 기존 회귀 재사용 `G05-FIX2-0000` 1개는 분모 밖이다.
- **r1 대비 산술:** a +38(E3 30, G2S 8). b −13(T1 94−20+1, T2 16−4+9). c +33(O1 +2, LT 8, G05 +9, S1 14). 합 +58로 response §3과 같다.
- **변이:** 필수 a 6 + b 11(MC 2 + M 9) + c 9(R05 2 + MO 7) = 26 = 판정 29 − M1·M2·M9. GD-22a 후보 12개(b 8, c 4)를 채택하면 38이다.
- **oracle 독립성:** 기대값은 손 리터럴, 추상 모델, plain 저장 진실, 손계산 frame이다. 제품 표(`_render_scope`, `_REFUSALS`, `_DELETION_REASONS`, `SAFE_CODES` 등) import 금지를 명시했다(cases §1·a.3·b.3·c.3). C-R1 호출 0은 Library spy의 thread·호출자 frame이라는 독립 관측이다. L 값의 정수 산술은 서로 정합이다(L06 0.05 → L11 +480 frame = 0.06, L13 0.01, M17 0.04).

## 4. 파일·선행 관계·충돌

| 단위 | 수정 파일 | 선행 |
| --- | --- | --- |
| GS-P01a | `ui/privacy.py`, 새 `tests/ui/test_gsp01a_consent_status_ui.py`, 새 `docs/testing/gs-p01a-consent-status-cases.md` | 독립(GS-P04b와 privacy.py 순서는 배정 때) |
| GS-P01-OBS1-FIX | (그 단위) `ui/main.py`, `tests/ui/test_operation_busy_ui.py`, `docs/testing/gs-p01-obs1-cases.md` | QTIMER 공개 뒤 |
| GS-P01b | `ui/main.py`, 새 시험·문서, (GD-27 채택 시) `tests/ui/test_track_health_ui.py` | OBS1-FIX 공개 뒤 |
| GS-P01c | `ui/main.py`, 새 시험·문서 | b 공개 뒤 |

충돌 대조 결과:
- **U2** 정확 23(src: recording·content/store·jobs·storage/*, tests 12, docs 4 + 배정표): GS-P01 파일과 겹침 0. U2의 `tests/integration/test_track_health.py`는 `tests/ui/test_track_health_ui.py`와 다른 파일이다.
- **AUDIT**(fb6c500: `tests/ui/test_device_policy_ui.py`, g16 cases·review 문서): 겹침 0.
- **RECEIPT-02**(`tests/ui/test_resource_policy_ui.py`, `docs/testing/g11-resource-policy-cases.md`): 겹침 0. RECEIPT-SWEEP-01이 다룬 모듈(resource_policy, manual_model, device_policy)도 GS-P01 파일이 아니다.
- **G1U**(`src/recoryn/schema.py`, `tests/unit/test_schema_catalog.py`, `tests/property/test_management_wire_case_space.py`, 배정표): 겹침 0.
- **main.py 직렬:** QTIMER(`4d7b297`) → OBS1-FIX(base 4d7b297) → b → c → G-P16b → P10. 각 단위가 앞 단위 공개 tree에서 행을 다시 고정하는 규칙이 명시되어 있다.

## 5. 발견 사항

| ID | 심각도 | 상태 | 위치 | 내용 | 권고 |
| --- | --- | --- | --- | --- | --- |
| RV-01 | S3 | OPEN | contract §1 GD-22·b.0 "귀속은 미정", cases §0·§2, report §3 | 판정 GD-22의 필수 29 가운데 M1·M2·M9와, b에서 뺀 R1·R1c·Q5·Q6 행을 "OBS1-FIX 귀속 미정·root 확인"으로만 남겼다. 그런데 GS-P01-OBS1-FIX(`build/gs-p01-obs1-fix/`, REVIEW_READY)는 이미 대응물을 갖고 있다. 회귀 행 OB-01 STOP·OB-02 CLOSE·OB-05 STOP-RESIDUE(Q5·Q6 의미), 변이 X1·X2(busy 복구 제거 = M9 역할), X4·X5(정지 fail-open 위반 = M2 역할), X7(read model 예외 미처리 = M1 역할)이다(`gs-p01-obs1-fix/case-space.md:58-64`·`:96-103`). 대응표가 없으면 판정 29의 추적이 닫히지 않는다 | GS-P01 계약에 "M1→X7, M2→X4/X5, M9→X1/X2, Q5·Q6→OB-01/02/05" 대응표를 두고 판정 29를 "GS-P01 26 + OBS1-FIX 대응 3"으로 추적한다. 대응을 인정할지는 root가 정한다 |
| RV-02 | S3 | OPEN | cases §1 "삭제·관리 행은 행마다 새 창 … READY 단언", c.3 이력 영수증 전제 | 영수증 전제가 삭제·관리 행에만 걸려 있다. 그러나 목록 조회도 영수증을 요구한다(`sessions_page` → `_require_history`, `library.py:1369-1370`). b의 새로고침 행(Q1S, 실제 손상 이력 상태열 일부), R8(`_render_sessions` → `list_sessions`), c의 C-O3 재조회(`refresh_sessions` → `list_sessions`)가 해당한다. b 행의 fixture 범위(행마다 새 창인지, module 공유인지)도 적혀 있지 않다. `timer.stop()`을 한 공유 창에서는 30 s 영수증 만료로 HISTORY_UNAVAILABLE이 나는 같은 잠복 결함이 이미 두 번 수정됐다(TEST-G16S-AUDIT-01, TEST-UI-RECEIPT-02) | 전제를 "목록 조회·관리·Job 전이를 하는 모든 행"으로 넓히고, b·c 모듈의 fixture 범위를 명시한다(행마다 새 창이거나 `_request_history()` + READY 단언). 의도적으로 손상 이력을 쓰는 행(실제 HISTORY_UNAVAILABLE 기대)은 예외로 적는다 |

S0·S1·S2는 0건이다.

## 6. 관찰과 root 결정 권고(발견으로 세지 않음)

- **GS-P01a 착수 조건.** C-G3b·GD-23(범위·데이터 종류 변경 뒤 이전 문맥 명령 응답)이 결정 대기다. G2B의 E2·E3 × E·Cx·R × T·D 행 기대가 이 결정에 따른다. GS-P01a 구현 배정 전에 GD-23을 정해야 이 행들의 oracle이 닫힌다. 권고 A(nonce 교체)는 I7과 일관된다.
- **GD-22a.** eval은 "GD-10·GD-11을 채택하면 각각 변이 1개를 더한다"고 했다. 그런데 판정 GD-22의 29에는 그것이 없고, r2에서 root 결정 제품 변경 C-O6(GD-10)과 C-O5(GD-11)의 검출 변이 MG10·MG11은 "권고 추가"에만 있다. 필수 26으로는 두 제품 변경을 검출하는 필수 변이가 없다. 적어도 MG10·MG11은 필수로 올리는 것을 권한다.
- **QTIMER 행 이동 표기.** "HEAD 475~1481 +3, 1488 이후 +7"은 맞다. 다만 1482~1487은 +6 구간인데 표기가 없다. 현재 계약 인용 가운데 이 구간을 쓰는 행은 없어서 영향은 없다.
- **`_inventory_pool` 공유.** 선택 읽기는 같은 직렬 pool의 inventory·이력 감사(`_start_history`)와 FIFO로 경쟁한다. 감사가 길면 선택 대기 표시가 길어질 수 있다. 정확성 문제는 아니고 계획 R2-O2("두 번째 pool 금지")와 맞는 선택이다. 구현 때 Q4 실행 순서 단언에 감사 task가 끼어드는 경우를 고려한다.
- **GD-11a(STARTED).** 결과 영역과 warning에 직접 쓰는 (b)는 `_alert_text`가 지워지지 않는 사실(`main.py:162`·`:1457`만 대입)에 근거한 타당한 예외다. I2(alert 우선)의 예외임을 계약에 명시하면 좋다.

## 7. 미검증·한계

- 정적 대조이며 시험·probe·변이를 실행하지 않았다. 계약의 실행 의존 추론은 검증하지 않았다. 대상: Qt FIFO, `_tick` 순서 의미 동치, 같은 key previous 불변, AP-2에서 기존 시험 실패.
- `factcheck.md`와 `research/`는 작성자 쪽 자료라 정독하지 않았다. 계약·cases의 주장을 원문 코드로 직접 대조했다.
- OBS1-FIX 대응(RV-01)은 그 단위 case-space의 행·변이 이름과 목적을 읽고 대응시킨 것이다. OBS1-FIX 자체는 검토하지 않았다.
- r1 cases §3.8의 L 시나리오 세부(L06 previous 0.03의 근거)는 r1 문서를 정독하지 않아 내부 정합만 확인했다.
- 자기 결과를 최종 승인하지 않는다. 종결은 root 판정을 따른다.
