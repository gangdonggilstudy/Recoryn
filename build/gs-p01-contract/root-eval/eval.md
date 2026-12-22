EVAL — GS-P01 contract: AGREE 18 / DISAGREE 4 / factual issues 8

# GS-P01 계약 초안 독립 평가 (root 결정 보조)

- 평가자: root(rcy-claude04)가 띄운 평가 하위 에이전트(Claude). 초안 작성자 rcy-claude-p9와 다른 세션이지만 같은 모델이다. 인간 전문가나 실장비 검증을 대체하지 않으며, 결정은 root가 한다.
- 기준: HEAD `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. `git diff --stat cf1e561 -- src tests` 차이 0, 미추적 보류 4건은 건드리지 않았다.
- 입력 raw sha256(직접 확인, 모두 일치): `contract-draft.md` 2cf88689…, `cases-draft.md` 9db1d73a…, `report.md` d416c94c…, `factcheck.md` 06bb364a…, 재감사 `build/gs-p01-reaudit/report.md` 414ae1d9…
- 방법: 코드와 문서를 정적으로만 읽었다. 시험·probe·변이 실행은 0이다. 분모 산술만 `python -I`로 다시 계산했다(시험 아님). 쓰기는 이 파일 하나이고 Git 쓰기·herdr·네트워크는 0이다.
- 표기: 아래 파일:행은 HEAD 기준이다. "AGREE(조건)"은 권고 선택지에 동의하되 계약 문구를 보강해야 한다는 뜻이며 AGREE로 센다.

## 1. GD 판정

| ID | 초안 권고 | 판정 | 근거 | 증거 |
| --- | --- | --- | --- | --- |
| GD-01 | A 즉시 CHECKING | AGREE | 선택을 바꾼 직후 이전 세션의 "동의 활성"이 남으면 사용자가 전송 범위를 오인한다(S3). `_show_scope` 반환값을 status에 쓰는 최소 변경으로 닫힌다. 권한은 worker fresh binding이 따로 검사하므로 이 변경은 표시만 fail-closed 쪽으로 옮긴다. checking 동안 allow/revoke 비활성도 유지된다 | `privacy.py:1026-1039`(반환값 버림), `:1510-1512`, `:1098-1108`, `:1544` |
| GD-02 | A(ii) `:1076` 기존 문구 | AGREE | pending 중 view 응답이 오면 HEAD도 이미 `_render_scope`의 이 문구를 status에 쓴다. 따라서 새 문구가 아니다. (i) "전송 불가"는 fixed_session 전송이 계속되는 G02B-GAP 의미와 어긋난다 | `privacy.py:1074-1076`, `:1543-1544`, `test_consent_scope_ui.py:961-1019` |
| GD-03 | A + T·D에서도 지움 + 같은 선택 재선택은 유지 | AGREE | 명령 응답은 이미 selection_generation에 묶여 있어 세대가 바뀌면 버려진다. 오류 표시를 세대에 묶는 것은 이와 일관된다(GS05-S view1도 같은 의미). 단 key 저장 오류(`VAULT_WRITE_FAILED` 등, `:1555`)도 함께 지워진다는 점을 G2B 기대에 적어야 한다. E1·E2만으로는 이 분류가 빠진다 | `privacy.py:1546-1556`, `:1682`, `test_privacy_ui.py:237` |
| GD-04 | A 콤보 변경 시 캐시 무효화 | AGREE | probe 기록이 LIBRARY 전환 직후 SESSION grant의 "동의 활성"과 만료 표시를 실제로 남겼다(직접 확인). 응답 처리는 intent가 어긋나면 이미 다시 요청하므로(`:1527`) 콤보 변경 때 `_views.pop`만 하면 된다. B는 더 일반적이지만 이 실패 계약에 비해 변경이 크다 | `privacy.py:911-914`, `:1087`, `:1524-1532`, `probe-probe-head.json` `g02b01_library_{stt,summary}.immediate` |
| GD-05 | ⑤⑥⑦ 별도 관찰 | AGREE | 미재현 정적 추론을 넣으면 단위의 실패 계약이 늘어나는데 oracle 근거는 없다(push-units "하나의 실패 계약") | `research/g02b.md` §3 |
| GD-06 | L=2 238행·새 파일, L=3은 여유 시 | AGREE(조건) | L=2 전수만으로 ①②④와 정착 일치가 모두 드러나고, 분모는 재계산과 같다. 다만 "시간이 허락하면 L=3"은 수락 기준을 흐린다. 지금 정해야 한다: L≥3을 미검증으로 명시하거나, 같은 추상 모델을 쓰는 고정 seed 상태열 소수 행으로 보강한다(case-space 상태열 절) | `cases-draft.md` §2·§3.1, `docs/testing/case-space.md:27-29` |
| GD-07 | ACTION_PENDING 별도 범주 | AGREE | E2 행은 응답 전 status가 이 문구이므로 범주가 필요하다. 단어도 "동의 정보 확인 중"과 겹치지 않는다 | `privacy.py:1716`, `:1732` |
| GD-08 | 새 label + alert가 없으면 warning에도 | AGREE(조건) | timer는 250 ms마다 돌고, 장치 alert는 다음 start 전까지 tick마다 다시 쓰인다. 그래서 전용 결과 영역이 없으면 실패 문구가 250 ms 안에 사라진다. warning 병기는 기존 시험 3곳과 QT-S3-05/06을 지킨다. **조건:** 결과 영역의 수명(다음 operation 시작이나 성공 때 비움·교체)을 계약과 행에 넣는다. 없으면 이전 실패가 이후 성공 옆에 남아 오표시가 된다 | `main.py:209`, `:478`, `:1420-1421`, `desktop.py:124-126`·`:357-359`, 후보 `test_desktop_ui.py:203` |
| GD-09 | main.py 삭제 경로 매핑(α) | AGREE(조건) | `Task.SAFE_CODES`는 앱 전체 Task에 적용되므로 영향이 넓다. α는 C-O3 재조회와 맞물리기도 쉽다. **조건:** α는 두 닫힌 code만 정확히 일치할 때 매핑하고, 나머지 예외는 Task와 같은 SAFE_CODES 규칙을 유지해야 한다. 그러지 않으면 삭제 중 ACK_PENDING 단언이 깨진다(F5). O1에 K1×F2 행을 더한다 | `tasks.py:68-84`, `main.py:1015-1025`, `tests/integration/test_desktop_independent.py:684-691` |
| GD-10 | 시험만(제품 불변) | **DISAGREE → "alert 중 결과 별도 표시까지"** | alert가 표시 중이면 NOT_FOUND와 대기(행 없음) 결과가 `_announce`에서 버려지고 다른 곳에도 남지 않는다. C00 결정 ②의 "결과 별도 표시"와 무손실 원칙에 어긋난다. 같은 단위에서 C-O1 결과 영역을 새로 만드므로, `_announce` 문구를 결과 영역에도 쓰는 한 줄 변경과 행 2개로 닫힌다 | `main.py:1044-1052`, `:1187-1191`, `assignments.md:543` ② |
| GD-11 | S0(`failure`만) | **DISAGREE → S1(작업 결과 경로까지)** | S0이면 결과 영역에는 실패만 남는다. 성공·거부 결과(`:530`·`:561`·`:807`·`:899`·`:971`·`:997`)는 여전히 alert를 덮고, 다음 tick에 사라진다. 특히 내보내기 완료(`:997`)는 warning이 유일한 표시라 경로가 사라진다. 결과 영역 쓰기와 `_announce`를 묶은 helper 하나로 처리하면 같은 "경고 slot과 결과" 실패 계약 안에 머문다. 전원 알림(`:434`·`:436`)과 즉시 안내(`:542`·`:1466`)는 계속 제외한다 | `main.py:530`, `:561`, `:807`, `:899`, `:971`, `:997` |
| GD-12 | 장치 alert 수명은 범위 밖 | AGREE | alert 수명은 G-P08 건강 의미와 얽힌 별도 정책이다. 결과 영역이 생기면 실패 문구 손실은 해소된다. 현재 수명은 C-O6처럼 사실로 기록한다 | `desktop.py:124-126`, `:357-359` |
| GD-13 | (a), read model 위치는 root 결정 | AGREE (a), 위치는 **main.py 안** | content.py 선대입은 G-P12c 파일이고 ai_bridge는 G11b 소유다. GS-P01은 호출 지점 격리만 맡는 것이 맞다. 새 app 모듈은 계획상 P10(UI→app read model) 경계를 먼저 정해야 한다. GS-P11b 재사용 문구는 **목록** read model을 말하므로 선택 상세 읽기로는 충족되지 않는다(F2). 그래서 지금은 main.py 안에 두고 추출은 P10이 맡는다. 단 OBS-3·OBS-4를 G-P12c로 넘기려면 G-P12c 행의 범위를 명시적으로 넓혀야 한다(범위 위험 R2) | `content.py:311`, `ai_bridge.py:386-395`·`:1388-1390`, `s3-bundle-plan.md:33`·`:58`·`:67`, `gs11-deletion-history-scale-cases.md:149`·`:380` |
| GD-14 | C-A 메모리 사실로 정지 허용 | AGREE | `DesktopRecorder.stop`은 source를 먼저 닫는다. 그래서 조회 실패 중 정지를 허용하면 장치 해제가 보장된다(I4). 시작·재개는 fail closed다. `capture_progress`는 DB를 읽지 않는다. OBS-6(INTERRUPTED 때 정지 비활성)은 미재현이므로 이 결정에 묶지 말고 별도 관찰로 둔다 | `desktop.py:81-104`, `:336-339`, `main.py:486-495` |
| GD-15 | busy 중 마지막 previous 유지·녹음 객체 소멸 시 초기화·읽기 실패 중 마지막 값 유지 | AGREE(조건) | HEAD는 busy이면 `chunks=[]`가 되어 수락 시간을 거짓으로 줄인다. **조건:** 캐시는 (recording session_id, epochs)에 묶어 새 녹음으로 넘어가지 않게 한다. L11의 "마지막 값 유지"는 "마지막 previous + 현재 epoch 수락 frame을 계속 갱신"으로 적는다. 현재 epoch frame은 메모리 값이라 읽기 실패와 무관하다 | `main.py:1436-1447`, `recording.py:268` |
| GD-16 | `sqlite3.Error`·raw OSError 포함 | AGREE | 같은 파일의 `_observe_pending`이 이미 같은 집합을 닫힌 code로 바꾼다. 조회 실패를 안전 상태로 바꾸는 fail-closed 방향이다 | `main.py:1062-1070`, `library.py:1124-1137` |
| GD-17 | O2 세대 검증 비동기 | AGREE(조건) | 승인 계획의 R2-O2 행이 이미 "세대 검증 있는 비동기 읽기"를 지정했다. 근거를 GS-P11b가 아니라 이 행으로 고친다. **조건:** (1) pool은 shutdown이 기다리는 직렬 `_inventory_pool`을 재사용한다(FIFO). 새 pool이면 shutdown 대기에 넣는다. (2) 응답 전 details와 AI 패널의 대기 표시를 정의한다. (3) `_closing_requested`·생존 guard를 둔다. (4) 명시 상세 보기(트랙 건강 상세, 복구·확정 `_review_details`)와의 경쟁 행을 더한다 | `s3-bundle-plan.md:33`, `main.py:653`, `:810-853`, `:884-898`, `:1489-1497` |
| GD-18 | R6b 범위 밖 | AGREE | ai_bridge는 G11b 소유이고, 계획은 "원칙적으로 건드리지 않는다"고 적었다 | `s3-bundle-plan.md:58` |
| GD-19 | 수정 전 재현(Q6) | AGREE(강화) | 재감사가 녹음이 끝난 창(recorder.session_id 유지)에서 `_update_controls` `:489`가 `ValidationError`를 내는 것을 이미 재현했다. 그래서 `operation()` `:459-460`의 busy 고착은 거의 확정이다. 녹음 중이면 정지와 닫기가 모두 막힌다. 이는 gs11 §13.4의 "단 한 번의 I/O 오류로 stop이 막히면 불합격"에 해당한다. 구현 착수 전 root가 Q6 1행 재현을 먼저 지시하고, S2이면 PRIV-QTIMER-S3 바로 뒤에 별도 최소 단위로 앞당긴다 | `main.py:457-460`, `:1465-1467`, `library.py:1124-1137`, 재감사 `report.md:31`, `gs11…:382` |
| GD-20 | (b)는 `:432` 대응으로 종료, 절전 복귀 제외 | AGREE | `:432`가 창 시작 문구를 정확히 비교하고 그 문구는 `main.py:288`과 같다. 절전 복귀 문구는 G01BR-16(c) 대상(`status.py:37`)이 아니다 | `test_recovery_ui.py:34`, `:432`, `main.py:287-289` |
| GD-21 | GS-P01a + GS-P01b 2분할 | **DISAGREE → 3분할** | GS-P01b는 서로 다른 두 실패 계약을 묶는다. 하나는 경고 slot 우선(R2-O1·G05R-07), 다른 하나는 읽기 실패 격리(R2-O2·OBS-1·G01BR-12)다. 신규 169행에 비동기 read model까지 더해져 검토가 크다. push-units는 한 단위에 실패 계약 하나를 두고, 커지면 계약 경계로 나누라고 한다. 제안은 다음 세 단위다. **P01a** privacy. **P01b** 안전 읽기: R2-O2, OBS-1, G01BR-12, G01BR-16(c). **P01c** 결과·경고 slot: R2-O1, G05R-07, GD-10·GD-11. 순서는 QTIMER → P01b → P01c다. P01c의 삭제 실패 재조회(`refresh_sessions`→`_update_controls`)가 P01b의 guard에 의존하기 때문이다. 경우의 수 문서도 단위별로 나눈다 | `push-units.md:7`, `main.py:600-616`·`:736-737`·`:755` |
| GD-22 | 필수 변이 24 | **DISAGREE → 필수 29** | 핵심 불변식을 지키는 변이가 선택으로 밀려 있다. M9는 OBS-1 busy 복구로 S2 후보다. M6·M7은 `_tick` 격리다. 현재 AI tick 예외가 녹음·저장 alert를 건너뛰게 하는 것은 "녹음은 AI와 독립"이라는 불변식 위반이다. M4는 실패한 선택에 AI 내용이 남는 문제(I3)다. M5는 `sqlite3.Error`(GD-16)다. 이 5개를 필수로 올린다(24+5=29). MO-6은 C-O3의 "fresh·close 아님" 조건을 검출하는 유일한 변이라 권장한다. GD-10·GD-11을 채택하면 각각 변이 1개를 더한다 | `research/readmodel.md:319-324`, `research/warning.md:361`, `main.py:1418-1436` |

### 분모 재계산(산술은 맞음)

- G2A: 2×2×2×21 = 168. X1~X4를 제외한 열거는 L=2/3/4에서 21/109/566이고, 시작 N0·A1이 같다(독립 재열거).
- 나머지 가족:
  - G2B: 2×2×(7+8) = 60
  - G2C: 10
  - G05: 3
  - O1: 16+12+3+2 = 33
  - C16P: 8
  - C16W: 3
  - RO2T1: 15+5+15+6+4+6+8+18+3+8+6 = 94
  - RO2T2: 16
  - L12: 12
- 합계 **407이 맞다**. 대안 942(=872+60+10), 64, 108도 맞다.
- 변이: 필수 24(MG 6 + R05 2 + MO 7 + MC 2 + M 7), 선택 15(R05x를 1개로 셈), 전체 39로 맞다.
- 아래 F1·F5·F7과 GD-10·GD-11·GD-17 조건을 반영하면 다시 계산해야 한다. 추정은 약 +25행(K1×F2 2, 결과 영역 수명 3~4, Q4 2, 비동기 대 명시 상세 2, GD-10 2, GD-11 약 12)으로 약 430행이고, 필수 변이는 29~31이다.

## 2. 사실 오류 (8)

| # | 위치 | 초안 주장 | 실제(HEAD) | 영향·수정 |
| --- | --- | --- | --- | --- |
| F1 | `cases-draft.md` §3.2 G2B | "같은 선택 재선택·refresh 뒤에는 (오류가) 남는다" | refresh 버튼은 `_action(k, "refresh")`(`privacy.py:893-895`)이고, `_action`은 시작에서 `_status_errors.pop`(`:1682`)을 한다. `_refresh`(`:1514`)는 호출처가 0이다. 조사 문서도 "A-refresh pop(k)"(`research/g02b.md:118`)라고 적었다 | refresh Cx 8행(E2×O2×kind2)의 기대가 HEAD와 반대다. 기대를 "지워짐(기준선)"으로 고치거나, 유지를 원하면 C-G3에 `_action` 변경을 명시한다 |
| F2 | `contract-draft.md` GD-13, `report.md` "root 확인 3" | 새 app 모듈은 "계획 파일 목록 밖"이고, O2는 "GS-P11b 재사용 전제" | 계획 P01 행은 "필요한 app 읽기 모델"을 파일 목록에 넣었다(`s3-bundle-plan.md:58`). R2-O2 행은 "app read model 추출은 P10과 경계를 먼저 정한다"(`:33`)고 했다. GS-P11b 재사용 문구는 **GUI 목록** read model·worker를 말한다(`gs11…:149`, `:380`). O2(선택 상세)는 목록 worker를 만들지 않는다(O3에 해당) | 위치 결정의 근거가 틀렸다. 근거를 "P10 경계"와 "계획 R2-O2 행"으로 고친다 |
| F3 | `contract-draft.md` GD-09 | `tasks.py` SAFE_CODES 추가는 "P01 파일 목록 밖" | 계획 R2-O1 행에 "필요 시 Task 안전 코드 목록"이 P01 범위로 적혀 있다(`s3-bundle-plan.md:32`) | 경미하다. 선택지 설명만 고친다. α 권고는 유지할 수 있다 |
| F4 | `contract-draft.md` C-R1 | 기대 "GUI thread 읽기 0" | C-R3(C-A)는 `_update_controls`의 GUI thread `get_session`(`main.py:489`, 선택 slot `:755`에서 호출)을 남긴다. GD-13(a)는 `ai_bridge.selection`→`content.load`의 store 읽기(`ai_bridge.py:474`, `content.py:311-315`)를 남긴다 | 내부 모순이다. 기대를 "선택 slot에서 get_session·chunks·capture_health 직접 호출 0"으로 좁히고, 남는 GUI thread 읽기를 명시한다(I8은 *새* 열거만 금지) |
| F5 | `contract-draft.md` C-O4 대 C-O2·C-O1 | C-O4 "그 밖은 기존 일반 code", C-O2 "`test_desktop_independent.py:691` 그대로 통과", C-O1 "모든 `operation()` 실패를 결과 영역에" | `:691`은 삭제 중 `recorder.close()`의 ACK 대기를 "ACK_PENDING"으로 단언한다(`:684-691`). α가 그 밖의 예외를 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾸면 깨진다. 또 α는 실패를 결과로 돌려 `success`→done으로 보내므로, `failure` 기준인 C-O1이 삭제 실패를 덮지 않는다 | C-O4에 "그 밖은 Task SAFE_CODES 규칙 유지(또는 재전파)"를 명시한다. 삭제 실패 표시(결과 영역+alert 우선)를 C-O1과 별도 조항으로 적는다. O1에 K1×{A0,A1}×F2를 더한다 |
| F6 | `contract-draft.md` 입력 4행, `report.md` "root 확인 5" | PRIV-QTIMER-S3는 "미배정" | 배정표 118행 문언은 그렇다. 그러나 `build/priv-qtimer-s3/report.md`에는 REVIEW_READY 후보(작성 root, main.py·`test_desktop_ui.py`·cases 3파일)가 있고, 문서 검토 r1·r2 응답도 있다. 후보 diff는 `prototype-main.diff`와 같은 hunk(`-466,12`, `-1479,12`)다(직접 diff 확인) | 경미하다. 선행 상태를 "후보 검토 중"으로 갱신하고, GS-P01 main.py 작업 기준을 QTIMER 공개 tree로 둔다 |
| F7 | `cases-draft.md` §3.7 Q4·§4 | 강제 순서는 "요청B→요청C→결과B→결과C"이고, "다른 순서는 현재 선택과 일치하는 결과이므로 정상 행이 덮는다" | 다른 선형화(결과C→결과B)에서도 늦은 B는 현재 선택 C와 다르다. 이 순서가 바로 오래된 결과가 최신을 덮는 가장 위험한 순서다. M8(세대 비교 제거)은 초안 순서에서는 최종 상태가 맞아 중간 관측으로만 잡힌다 | 문장이 틀렸다. 두 선형화를 모두 행으로 둔다(+2). 또는 pool을 직렬 `_inventory_pool`로 고정해 FIFO 근거를 계약에 적고 제외 사유로 남긴다(case-space 경쟁 절) |
| F8 | `cases-draft.md` §3.6 R8 | RO2T1에 `list_sessions` `:700` × X1·X6·X7 3행 | C-R1~C-R8 어디에도 `_render_sessions` 조항이 없다. HEAD except는 `(ValueError, OSError)`(`main.py:701`)라 X7 `sqlite3.Error`의 기대가 정의되지 않았다. GD-17은 list_sessions worker 이전(O3)을 제외했다 | 추적성 오류다. C-R 조항(동기 guard에 `sqlite3.Error` 추가, 안전 문구)을 더하거나 3행을 뺀다 |

참고(오류 아님, 확인됨): 다음 인용 행은 HEAD와 맞다.

- `main.py`
  - `operation()` `:454-484`, 실패 `:478`, `_announce` `:1187-1191`
  - 직접 `warning.setText` 10곳(`:434`·`:436`·`:530`·`:542`·`:561`·`:807`·`:899`·`:971`·`:997`·`:1466`)
  - `_update_controls` 호출 7곳, 선택 slot `:771-782`·`:794`, `_tick` `:1418`·`:1436`
- `privacy.py`: `:1026-1076`, `:1172-1180`, `:1510-1544`
- `app/desktop.py`: `:81`, `:124-126`, `:357-359`
- `app/status.py`: `:29-38`
- `tasks.py`: `:20-60`
- 기존 시험: `test_desktop_ui.py:67-68`, `test_recovery_ui.py:34`·`:432`, `test_pending_deletion_ui.py:797`

④ probe 값도 직접 확인했다.

## 3. 범위 위험

| # | 대상 | 위험 | 권고 |
| --- | --- | --- | --- |
| R1 | PRIV-QTIMER-S3 | 후보는 `operation.success` 꼬리(`:469-470`)를 생존 guard로 감싸고, `failure`에 guard를 넣고, `closed()`(`:1482-1487`)를 바꾼다. GS-P01이 고칠 `:478`(실패 표시), `:460`(OBS-1), success 꼬리(결과 영역 수명)와 문맥이 맞닿는다. 공개 뒤 행 번호는 +3/+4 이동한다. 후보 QT-S3-05/06은 실패 종료 때 warning의 `OPERATION_FAILED_MEDIA_PRESERVED`를 단언한다(후보 `test_desktop_ui.py:203`) | GS-P01 main.py 작업은 QTIMER 공개 tree에서 작성하고 행을 다시 고정한다. 새 표시 코드는 QTIMER guard 뒤에 둔다. OBS-7(closeEvent의 `recorder.close` 예외)을 이미 검토 중인 QTIMER에 붙이지 말고 별도 관찰로 둔다 |
| R2 | G-P12c(`ui/content.py`) | G-P12c 행(`assignments.md:532`)의 범위는 content.py slot 밖 StateConflict 전파뿐이다. OBS-3의 `content.py:311` 선대입은 같은 파일이지만 다른 실패다. `ai_bridge.py:1388-1390`의 `_last_snapshot`과 OBS-4(`ai_bridge.py:386-395` 매핑 불일치)는 G11b 소유 파일이라 G-P12c 경계가 아니다. 또 C-R2 초기화는 content 패널 private API(`_show_summary`, `main.py:1060` 선례)를 부르므로, G-P12c가 패널 API를 바꾸면 깨진다 | OBS-3(content)은 G-P12c 범위를 명시적으로 넓히거나 새 관찰 행으로 둔다. OBS-3(ai_bridge)과 OBS-4는 G11b 쪽 관찰로 나눈다. 순서는 G-P12c → GS-P01(안전 읽기)로 고정하거나, 사용하는 패널 API를 동결한다 |
| R3 | G-P16b(`ui/main.py` 정책 부분) | 기능 겹침은 작다(정책 `:1300-1365` 대 operation·선택·tick·삭제). 그러나 같은 파일이라 직렬이다. G-P16b는 AUDIT 공개를 기다린다 | 초안 순서(…→ GS-P01 main.py 단위 → G-P16b → P10)를 유지한다. 3분할을 채택하면 P01b·P01c가 모두 G-P16b보다 앞선다 |
| R4 | U2 동결 파일(`app/recording.py`, `content/store.py`, `jobs/__init__.py`, `storage/*`, `assignments.md` 포함 25파일) | GS-P01은 이 파일들을 수정하지 않는다(확인). 그러나 계약의 예외 분할(X1 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`은 `library.py:1124-1137` `_live`, X2 deletion intent)과 `.tmp-` journal fixture, `delete_session`·`pending_deletions` 동작은 U2가 바꾸는 `storage/library.py`·`chunks.py`·`_library_db.py`에 있다. U2보다 먼저 공개하면 U2 BASE가 바뀐다. 배정표는 U2 소유라 GS-P01 manifest 행도 U2 뒤에야 쓸 수 있다 | 구현과 검토는 지금 해도 된다. 공개는 U2 뒤에 한다. 공개 전 U2 공개 tree에서 X1·X2·C-O4·`.tmp-` fixture 사실을 다시 확인한다. OBS-4 해소가 storage 예외 형식을 바꾸지 않게 막는다 |
| R5 | TEST-G16S-AUDIT-01 | 소유 파일(`tests/ui/test_device_policy_ui.py`, `docs/testing/g16-device-policy-cases.md`)과 겹침은 0이다. 그러나 AUDIT가 밝힌 기제가 있다. timer를 멈춘 창은 5초 주기 이력 감사 요청을 잃고, 30초 영수증이 지나면 관리 작업이 HISTORY_UNAVAILABLE로 거부된다. 이 기제가 GS-P01의 K1·G05 삭제 행(`timer.stop()` 뒤 직접 `_tick`)을 부하에 따라 흔들 수 있다 | 삭제 행은 행마다 새 창을 쓰고, 삭제 전 감사가 유효함을 확인한다(AUDIT `SEnv.audit()` 방식). 이 전제를 cases 문서에 적는다 |
| R6 | privacy.py 공동 소유 | GS-P04b(`assignments.md:544`, 서버 신뢰·사실 표시)가 privacy.py에 대해 예정된 다음 writer다 | GS-P01a와 GS-P04b의 순서를 배정 때 고정한다 |
| R7 | 단위 간 파일 결합 | 초안은 하나의 `docs/testing/gs-p01-gui-status-cases.md`를 P01a·P01b가 나눠 쓴다. 그러면 "main.py와 독립"인 P01a도 공개 순서에 묶인다 | 경우의 수 문서를 단위별로 분리한다 |
| R8 | 시험 fixture 범위 | L04(44.1 kHz)를 위해 `tests/integration/test_desktop_independent.py`의 `ControlledSource`를 확장하면 공용 통합 시험 파일이 늘어난다 | 새 시험 모듈 안에 지역 source를 둔다 |
| R9 | 시험 비용(메모리 부족) | 신규 약 430행에 대부분 실제 MainWindow·Library·privacy worker를 쓰는데, 실행 시간과 메모리를 측정하지 않았다 | 모듈별 시간 예산(G-P16 선례: 신규 시험 60초)과 동시 프로세스 2개 이하를 수락 기준에 넣는다. 변이 29개는 소유 사본에서 순차로 돌린다 |

## 4. 종합 권고

**판정: 지금 상태로는 구현 착수 불가(조건부).** 계약은 사실 기반이 대체로 정확하다. 분모 산술도 맞고 범위 경계 인식도 좋다. 다만 아래 항목을 먼저 고쳐야 한다.

먼저 바꿀 것(우선순서):

1. **OBS-1 재현을 지금 지시한다(GD-19).** BASE에서 Q6 1행이면 된다. 녹음 중 정지·닫기 불가는 S2 후보다. 재현되면 PRIV-QTIMER-S3 바로 뒤에 별도 최소 단위로 앞당긴다. 범위는 operation 시작 guard와 busy 복구이며 M9를 필수로 한다.
2. **사실 오류를 수정한다.**
   - F1: G2B refresh 기대 8행
   - F4: C-R1 oracle 범위
   - F5: C-O4 매핑 규칙과 삭제 실패 표시 조항, K1×F2 행
   - F7: Q4 두 선형화 또는 FIFO 근거
   - F8: R8 조항
   - F2·F3·F6: 근거 문구 정정
3. **GD 결정을 반영한다.**
   - 3분할과 단위별 cases 문서(GD-21)
   - `_announce` 결과의 결과 영역 기록(GD-10)
   - S1 작업 결과 경로(GD-11)
   - 필수 변이 29(GD-22)
   - GD-08 결과 영역 수명
   - GD-15 캐시 key·L11 의미
   - GD-17 pool·대기 표시·생존 guard·명시 상세 경쟁 행
4. **실행 순서와 기준을 고정한다.**
   - P01a(privacy)는 GD-01~07 결정과 F1 수정 뒤 바로 구현할 수 있다(main.py와 독립).
   - main.py 단위는 PRIV-QTIMER-S3 공개 → (OBS-1 단위) → P01b 안전 읽기 → P01c 결과·경고 slot → G-P16b → P10 순서로 간다. 각 단위는 앞 단위 공개 tree에서 행을 다시 고정한다.
   - G-P12c와의 순서(R2)와 GS-P04b와의 privacy.py 순서(R6)를 배정 때 정한다.
5. **공개 게이트를 정한다.** 공개는 U2 뒤에 한다. U2 공개 tree에서 예외 분할·fixture 사실을 다시 확인한다(R4). 신규 모듈 시간 예산을 측정한다(R9).
6. **구현 참고(계약 문구 권장).** C-R4는 `_tick`에서 녹음·alert·indicator 갱신을 `ai_bridge.tick()`보다 먼저 하거나 격리한다. 그러면 AI 실패가 녹음 경고 표시를 가리지 않는다는 제품 불변식이 구조로 보장된다(현재 `main.py:1418`이 `:1419-1447`보다 앞선다).

미검증: 이 평가는 정적 읽기만 했다. 다음은 실행으로 확인하지 않았다.

- OBS-1·OBS-3·OBS-6, F7의 실제 발생 가능 여부(pool 선택에 따라 다름)
- PySide6가 slot 예외 뒤 같은 신호의 다른 slot을 계속 호출하는지
- 신규 행의 실행 시간
