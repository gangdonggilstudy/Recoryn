# GS-P01 GUI 상태·경고·안전 선택 — 계약 r2

상태: **초안 r2(DRAFT)**, 제품·시험 코드 변경 0.
- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- 배정: r6b GS-P01-CONTRACT-R2. r7 재개 뒤 OBS-1 분리 지시를 반영했다.
- r1 파일(`build/gs-p01-contract/contract-draft.md`·`cases-draft.md`)은 고치지 않았다.
- 경우의 수는 [cases.md](cases.md), 평가 발견별 대응은 [response.md](response.md)에 있다.

입력:

- root 판정 `build/gs-p01-contract/decisions-r1.json` raw `512c4d517271464c5779d41affe0a8f98720160a129d6afc9e25f7a9a9c13495`(GD 18건 권고 채택, GD-10·11·21·22 변경, F1~F8 구현 전 수정)
- 독립 평가 `build/gs-p01-contract/root-eval/eval.md` raw `71b7e3acd6d3edace4c2746e84c148a94e82976278699348fbb13ac2def82c30`(AGREE 18 / DISAGREE 4 / 사실 오류 8, 범위 위험 R1~R9)
- OBS-1 판정 `build/gs-p01-obs1/severity-decision.json` `da070656…`(S1, 별도 단위 GS-P01-OBS1-FIX)와 p8 재현 `build/gs-p01-obs1/report.md` `0e8b8803…`(REPRODUCED)
- r1 근거(재감사 `414ae1d9…`, 계획 P01·§5, 배정표 543행 GS APPROVED ②)와 r1 조사 3개
- 같은 세션 하위 에이전트 2개의 r2 정적 조사 `r2/research/unit-b.md`·`unit-c.md`. 핵심 사실은 내가 원문 행으로 다시 확인했다(report.md "직접 확인한 것").

기준: main `fb6c500`(TEST-G16S-AUDIT-01 공개). `cf1e561..fb6c500`의 src 차이는 0이라 아래 HEAD 행은 두 commit에서 같다. main.py 단위는 PRIV-QTIMER-S3 공개 후보 `4d7b297`(task 브랜치, parent fb6c500) 위에서 행을 다시 고정한다. 이동은 HEAD 475~1481행 +3, 1488행 이후 +7이며, 이 값은 조사와 직접 diff로 확인했다.

## 1. 판정 반영표

| GD | 판정 | r2 반영 |
| --- | --- | --- |
| GD-01~07 | 권고 채택 | 단위 a. GD-03 조건: key 저장 오류도 지운다(E3 행). GD-06 조건: L≥3 미검증 명시 + 고정 seed 상태열 8행 |
| GD-08 | 권고 채택(조건) | 단위 c C-O7 결과 영역 수명. 방식은 새 결정 GD-08a(권고 LT-B) |
| GD-09 | 권고 채택(조건) | 단위 c C-O4: 두 닫힌 code만 정확 일치, 나머지는 Task 규칙 유지(F5). 변형은 GD-09a(권고 α-M). `tasks.py`는 계획 R2-O1 행의 범위에 들어 있지만(F3) 바꾸지 않는다 |
| GD-10 | **변경: 제품 변경** | 단위 c C-O6: 장치 alert 중에도 삭제 결과를 결과 영역에 쓴다. 재시도 결과 포함은 GD-10a |
| GD-11 | **변경: S1** | 단위 c C-O5: 작업 결과 경로 6곳(내보내기 포함)을 결과 영역으로. 전원 알림·즉시 안내는 범위 밖(C-O8). 녹음 시작 결과는 GD-11a |
| GD-12 | 권고 채택 | 단위 c C-O9 |
| GD-13 | 권고 채택 | 단위 b: GS-P01은 main.py 호출 지점 격리·패널 초기화만. read model은 main.py 안에 두고 추출은 P10(eval 근거). 근거 문구 정정(F2) |
| GD-14 | 권고 채택 | 정지 허용 방향(C-A)은 OBS1-FIX 수정 원칙(stop/pause fail-open)과 같다. 다만 r1 C-A는 재개를 비활성으로 두었고 pause_button은 일시정지·재개 토글이라 PAUSED에서 두 원칙이 갈릴 수 있다. `_update_controls` 계약은 OBS1-FIX가 정한다 |
| GD-15 | 권고 채택(조건) | 단위 b C-L: 캐시 key (session_id, epochs), L11 의미, L13. busy 중 재개 epoch 변경은 GD-15a |
| GD-16 | 권고 채택 | 단위 b C-R6·C-R9 |
| GD-17 | 권고 채택(조건) | 단위 b C-R1~C-R1d: `_inventory_pool`(직렬·shutdown 대기)·합치기, 대기 표시, 닫기·파괴 guard, 명시 상세 우선. 근거를 계획 R2-O2 행으로 고침 |
| GD-18 | 권고 채택 | 단위 b C-R8 |
| GD-19 | 권고 채택 → **OBS-1 S1 분리로 대체** | Q6 재현은 p8이 수행해 REPRODUCED. root가 S1로 판정하고 GS-P01-OBS1-FIX로 분리. 단위 b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)과 Q6 2행 제외. 귀속은 OBS1-FIX 계약과 root가 정함 |
| GD-20 | 권고 채택 | 단위 b C16P·C16W, (b)는 `test_recovery_ui.py:432` 대응 |
| GD-21 | **변경: 3단위** | a privacy(독립), b 안전 읽기, c 경고 slot. 순서 PRIV-QTIMER-S3 → OBS1-FIX → b → c. 경우의 수 문서도 단위별 |
| GD-22 | **변경: 필수 29** | 29개 중 M1·M2·M9는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠져 GS-P01 필수에서 뺐다. OBS1-FIX 필수로 넘길지는 root 확인. GS-P01 3단위 필수는 26(a 6, b 11, c 9). 권고 추가 후보 12개(b·c)는 GD-22a |

## 2. 공통 불변식

r1과 같다(I1 화면 문구는 권한을 만들지 않음, I2 alert 우선과 결과 별도 표시, I3 조회 실패를 허용으로 처리하지 않음, I4 정지 요청을 막지 않음, I5 저장소 불변, I6 닫힌 code, I7 늦은 결과 미적용, I8 GUI thread 새 열거 금지). 근거 정정은 다음 두 가지다.

- I5의 근거는 `main.py:776-777` 주석과 계획 R2-O2 행의 "손상 이력을 허용으로 처리하면 안 된다"다.
- I4는 OBS1-FIX의 fail-open 정지 원칙이 구현한다.

## 3. 단위·파일·순서

| 단위 | 실패 계약 | 제품 | 시험·문서(새 파일) | 선행·직렬 |
| --- | --- | --- | --- | --- |
| GS-P01a 동의 패널 status | G02B-01 ①~④ | `src/recoryn/ui/privacy.py` | `tests/ui/test_gsp01a_consent_status_ui.py`, `docs/testing/gs-p01a-consent-status-cases.md` | main.py 직렬과 독립. privacy.py의 GS-P04b와 순서는 배정 때 정함(eval R6) |
| GS-P01-OBS1-FIX(별도 우선 단위, 작성 p8) | OBS-1 busy 고착(S1) | `src/recoryn/ui/main.py`(`operation()`·`_update_controls()`) | 그 단위 계약이 정함 | PRIV-QTIMER-S3 공개 뒤 |
| GS-P01b 안전 읽기 | R2-O2, G01BR-12, G01BR-16(c) | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01b_safe_reads_ui.py`, `docs/testing/gs-p01b-safe-reads-cases.md`. 기존 `tests/ui/test_track_health_ui.py` 최소 조정은 GD-27 | OBS1-FIX 공개 뒤. content 패널 API는 G-P12c와 순서 고정 또는 API 동결(eval R2) |
| GS-P01c 경고 slot | R2-O1, G05R-07, GD-10·GD-11 | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01c_warning_slot_ui.py`, `docs/testing/gs-p01c-warning-slot-cases.md` | GS-P01b 공개 뒤(삭제 실패 재조회가 OBS1-FIX의 `_update_controls` 안전화와 b의 C-R9에 기댐) |

- **공통 조건**
  - 각 main.py 단위는 앞 단위 공개 tree에서 행을 다시 고정한다.
  - 그 다음은 G-P16b → P10 순서다.
- **공개 시점**
  - 공개는 U2 뒤다. U2 공개 tree에서 X1·X2 예외 형, `.tmp-` fixture, `delete_session`·`pending_deletions` 사실을 다시 확인한다(eval R4).
  - 배정표 manifest 행도 U2 뒤에 쓴다.
- **바꾸지 않는 파일:** `ui/tasks.py`(GD-09), `ui/content.py`·`ui/ai_bridge.py`(GD-13·GD-18), `app/desktop.py`(GD-12), U2 동결 파일 전부.
- **선행 상태(F6)**
  - PRIV-QTIMER-S3는 r1 작성 때 "미배정"이었다.
  - 지금은 검토가 닫혔고(pB ACCEPTABLE, p8 문서 R2 ACCEPTABLE), 공개 후보 `4d7b297`(parent fb6c500, 4파일)이 task 브랜치에 있다(fleet 352행).

## 4. 단위별 현재 사실과 계약

### 단위 a — GS-P01a 동의 패널 status(G02B-01)

제품 파일은 `src/recoryn/ui/privacy.py` 하나다. main.py 직렬과 독립이며, privacy.py의 다음 writer GS-P04b와의 순서는 배정 때 정한다(eval R6). 결정은 GD-01~GD-07(권고 채택)과 GD-23(새, root 결정 요청)이다.

#### a.1 현재 사실(HEAD = fb6c500, privacy.py는 cf1e561과 같음)

- status를 현재 선택의 grant 사실로 다시 쓰는 곳은 view 응답 처리 `:1544` 하나다. `select_session`(`:1026-1039`), `_retry_scope_views`(`:1052-1054`), 범위·데이터 종류 콤보(`:911-914`)는 `_show_scope`(`:1510-1512`, `-> str`)의 반환값을 버린다.
- `selection_pending`(`:1041-1050`)은 scope_info만 "선택 갱신 중 — 전송 불가"로 바꾼다. `_render_scope`의 pending 문구는 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076`)이고, pending 중 view 응답이 오면 HEAD도 이미 이 문구를 status에 쓴다(`:1543-1544`).
- `_status_errors`는 설정 변경 `_changed`(`:1172-1180`, pop은 `:1176`)와 모든 동작 시작 `_action`(`:1682`)에서 지워진다. **refresh 버튼도 `_action(k, "refresh")`(`:893-895`)라서 오류를 지운다.** `_refresh`(`:1514`)는 호출처가 0이다(eval F1, 직접 확인).
- 오류를 세우는 곳은 명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다), 자원 오류(`:1584`), 동기 오류(`:1734`)다. 키 저장 오류 `VAULT_WRITE_FAILED`도 `:1555`로 들어온다(`tests/ui/test_privacy_ui.py:233-237`).
- 명령 응답은 선택 세대와 명령 nonce가 맞을 때만 적용된다(`:1546-1550`). 범위·데이터 종류 콤보 변경은 세대도 nonce도 바꾸지 않는다.
- **④(r1 새 관찰).** 범위 콤보 변경은 캐시를 지우지 않고 `_show_scope`만 부른다. 그래서 응답 전까지 이전 문맥의 사실이 새 라벨에 붙는다. 재감사 probe 기록 `g02b01_library_{stt,summary}.immediate`에서 확인했다.

#### a.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-G1 | 선택 세대가 바뀌면 응답 전 status는 CHECKING이다 | "동의 정보 확인 중" 포함. "동의 활성"·"동의 없음"·"전송 불가"·"아직 완료되지 않았습니다" 미포함 |
| C-G2 | selection_pending 중 status는 PENDING이다 | 정확히 "선택 갱신 중 — 실행 준비 시 대상·권한을 확인합니다"(`:1076` 기존 문구). 같은 선택(origin)으로 돌아오면 status를 다시 렌더 |
| C-G3 | 선택 세대가 바뀌면 `_status_errors`를 지운다. 범위·데이터 종류 변경도 지운다. 같은 선택 재선택(pending→origin)은 유지한다 | 지우는 대상은 선택 의존 code(CONSENT_REQUIRED)와 선택 무관 code(SETTLEMENT_CONFIRMATION_REQUIRED, key 저장 VAULT_WRITE_FAILED)를 가리지 않는다(eval GD-03 조건). 같은 문맥의 오류는 응답 뒤에도 유지(기존 `test_privacy_ui.py:237`·GS05 회귀) |
| C-G3b | 범위·데이터 종류 변경 뒤 도착하는 이전 문맥의 명령 응답 처리 | **GD-23 결정 대기.** 권고 A: T·D에서 명령 nonce를 교체해 이전 문맥 응답을 적용하지 않는다(I7과 일관). B: 현행(같은 세대·nonce이므로 적용) |
| C-G4 | 범위·데이터 종류 콤보가 바뀌면 그 kind의 캐시 view를 무효화한다(`_views.pop`) | 응답 전 status CHECKING, scope_info에 " / 만료 " 없음. 응답 뒤 새 문맥 사실 |
| C-G5 | 위 변경은 `_changed`·`invalidate_kind`를 호출하지 않는다 | grant가 철회되지 않는다(`_changed`→`invalidate_kind` `:1178`→다음 `read_view`의 `revoke_pending` `:350`) |
| C-G6 | 유지 | CHECKING에 "전송 불가" 없음(G02B-CHECKING), 이전 세대·nonce 응답 무시(I7), fixed_session 실행 준비 불변(I1), pending·응답 전 allow/revoke 비활성 |

refresh는 HEAD와 같이 오류를 지운다(기준선). r1 초안의 "refresh 뒤 오류 유지" 기대는 HEAD와 반대였으므로 고쳤다(F1). 유지로 바꾸려면 `_action`을 바꿔야 하는데, 이 단위는 그렇게 하지 않는다.

경우의 수는 cases.md의 같은 단위 절에 있다.

### 단위 b — GS-P01b 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

제품 파일은 `src/recoryn/ui/main.py`다. read model은 main.py 안에 두고 추출은 P10이 맡는다(GD-13, eval GD-13 근거). 순서는 PRIV-QTIMER-S3 → **GS-P01-OBS1-FIX** → **GS-P01b** → GS-P01c다. 결정은 GD-13~GD-20(권고 채택, GD-19는 OBS-1 분리로 대체), 새 결정 GD-15a·GD-24~GD-27이다.

#### b.0 선행 단위 GS-P01-OBS1-FIX(OBS-1, S1)

- **재현.** OBS-1은 p8 재현 `build/gs-p01-obs1/report.md`(`0e8b8803…`)에서 REPRODUCED였다. BASE·fb6c500·PRIV-QTIMER-S3 후보 사본에서 10/10이고, 주입 2행과 주입 없는 실제 `.tmp-` 잔여 2행을 포함한다.
- **판정.** root `build/gs-p01-obs1/severity-decision.json`(`da070656…`, OBS1-SEVERITY-R1, 2026-12-22T18:00:53Z)이 **S1**로 판정했다. `operation()`→`_update_controls()`의 저장소 읽기 1회 실패로 busy가 영구 True가 된다. 그러면 녹음 중 정지·창 닫기·절전 처리가 모두 막힌다.
- **단위 분리.** 별도 우선 단위 GS-P01-OBS1-FIX(작성 p8, 비작성자 검토 pB 또는 pA, base PRIV-QTIMER-S3 공개 commit)로 떼었다.
- **OBS1-FIX의 수정 원칙(판정 파일):**
  - `operation()`은 Task 시작 전 예외에서도 busy를 남기지 않는다.
  - `_update_controls()`는 읽기 실패 때 정지·일시정지는 열고(fail-open), 시작·장치 변경은 닫으며(fail-closed), recorder 메모리 사실을 우선한다.
  - 녹음·저장 경로는 바꾸지 않는다.
- **GS-P01b에서 뺀 것.** GS-P01b는 r1의 C-R3(`_update_controls` guard)를 갖지 않는다. `operation()`→`_update_controls()` 경로를 지나는 아래 행과 변이도 b에서 뺐다(root 지시 "OBS-1 행과 Q6을 빼고", 판정 파일 `gs_p01_effect`).
  - T1의 R1 15행과 R1 다른 호출처 5행(R1c)
  - T2의 Q5 2행과 Q6 2행. Q5(실패 상태에서 정지 클릭)는 정지가 `operation()`→`_update_controls()`를 지나는 OBS-1 경로 그 자체라 작성자 판단으로 함께 뺐다
  - 변이 M1(guard 제거), M2(정지까지 비활성. 검출 행 R1·Q5가 모두 빠짐), M9(busy 복구 누락)
- **귀속은 미정.** 이 행과 변이를 OBS1-FIX의 회귀 행·필수 변이로 쓸지는 판정 파일에 없다. 그 단위 계약과 root가 정한다. Q5를 뺀 것도 root 확인 대상이다.
- **GS-P01b의 전제.** GS-P01b의 행은 OBS1-FIX가 공개된 tree 위에서 `_update_controls`가 예외를 내지 않는다는 것을 전제로 한다.

#### b.1 현재 사실(HEAD = fb6c500, main.py는 cf1e561과 같음. QTIMER 후보 `4d7b297` 기준 이동은 HEAD 475~1481행 +3, 1488행 이후 +7)

- 494342a의 try(`:771-782`)는 `except (KeyError, ValueError, OSError)`로 선택 slot 일부만 감싼다. `:794` `capture_health`는 try 뒤이고, raw `sqlite3.Error`는 잡히지 않는다(`_observe_pending` `:1066`은 잡음).
- 선택이 inventory에서 `inspection_error`(`:758-763`)이거나 `DIRECTORY_ONLY`(`:765-770`)이면 details를 동기로 그리고 패널을 끈 뒤 return한다.
- `_tick`은 `ai_bridge.tick()`(`:1418`)을 장치 alert(`:1419-1421`)·녹음 블록(`:1422-1447`)·미터·삭제 대기보다 먼저 부른다. `:1418` 실패는 그 tick의 나머지를 모두 건너뛰고, `:1436` `chunks` 실패는 captured·미터·삭제 대기를 건너뛴다.
- `_inventory_pool`은 `QThreadPool`이고 `setMaxThreadCount(1)`이다(`:164-165`). shutdown이 `waitForDone()`으로 기다린다(`:1491`).
- 건강 상세는 요청 때 details에 `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다`(`:818`)를 쓰고 세대로 늦은 결과를 버린다.
- `content.load`는 읽기 전에 `self.session_id`를 새 id로 바꾼다(`content.py:311`). `ai_bridge.tick`은 load 전에 `_last_snapshot`을 대입한다(`ai_bridge.py:1388-1390`). 둘 다 범위 밖이다(GD-13·GD-18).
- captured: previous는 봉인 chunk의 frame/rate 합이고 busy이면 `chunks = []`(`:1436`)라 0이 된다. 녹음 객체가 없으면 갱신하지 않아 마지막 값이 남는다. capture 사실의 epoch 표현은 `tuple(sorted(recorder.epochs.items()))`다(`desktop.py:88`).

#### b.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-R1 | 선택 상세 읽기(get_session·chunks·capture_health)를 `_inventory_pool`(직렬, shutdown이 기다림)에 세대 검증 비동기로 올린다. 요청은 "진행 1개 + 최신 1개"로 합친다. 선택 읽기 세대는 `_session_selected` 호출마다(같은 선택 재렌더 포함) 올린다. 제어 pool(`self.pool`)은 쓰지 않는다 | 늦은 결과는 버린다. 선택 slot에서 main.py가 **직접** 부르는 GUI thread `Library.get_session`·`chunks`·`capture_health` 호출 0(eval F4). Library 메서드 spy의 호출 thread와 호출자 frame으로 잰다 |
| C-R1a | 남는 GUI thread 읽기를 명시한다 | G1 `_update_controls`(OBS1-FIX가 안전화), G2 `ai_bridge.selection`→`content.load`(content store 경유 간접 `get_session`, 호출 지점 guard), G3 `_render_sessions` `list_sessions`(C-R9), G4 `pause_resume`, G5 복구·확정 done, G6 `_tick` chunks, G7 `ai_bridge.tick`, G8 생성자 1회. 새 GUI 열거는 0(I8) |
| C-R1b | 응답 전 표시: 선택이 바뀐 경우에만 details를 `세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다`로 바꾼다(`:818` 형식). 같은 선택 재렌더는 details를 바꾸지 않는다 | "세션: <이전 id>", "녹음 상태:", "확정 청크:", "건강 정보:" 없음 |
| C-R1c | 결과 적용은 `_closing_requested`이거나 창이 파괴됐으면 하지 않는다 | excepthook 0, 닫기 뒤 적용 0 |
| C-R1d | 명시 상세(건강 상세, 복구·확정 결과)가 그보다 먼저 요청된 선택 결과보다 우선한다. review 일치는 **적용 시점**의 `_review_details`로 판정한다 | 명시 상세 뒤 도착한 이전 선택 결과가 details를 덮지 않는다 |
| C-R2 | 선택 읽기 실패(X1~X7)는 안전 상태로 바꾼다 | details는 정확히 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`(기존 `:779-781`). "녹음 상태:" 없음. AI 패널은 GD-24·GD-25에 따른다(권고 AP-1·P-b: 패널 비활성, `panel.session_id=None`, 전사 표·요약·versions 콤보에 이전 세션 내용 없음). slot 밖 예외 0 |
| C-R4 | `_tick`은 녹음·alert·indicator·미터·삭제 대기 갱신을 `ai_bridge.tick()`보다 먼저 하고, `ai_bridge.tick()`과 `chunks` 실패를 안전 집합으로 격리한다(GD-26 권고) | 실패 tick에서도 장치·저장 alert, indicator, 미터, 삭제 대기가 갱신된다. 안전 집합 밖 예외(R6-XO)도 그 전에 녹음 표시가 갱신돼 있다 |
| C-R5 | `pause_resume`(`:571`)과 복구·확정 done(`:895`·`:967`)의 읽기 실패도 slot 밖으로 나가지 않는다 | 안전 문구, 나머지 처리 수행 |
| C-R6 | 안전 실패 집합: KeyError, ValidationError·StateConflict(ValueError 계열), OSError, `sqlite3.Error`(GD-16). 표시는 닫힌 문구 | 예외 문자열 노출 0 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | DB·journal·세션 폴더 hash 전후 같음, 부활 0 |
| C-R8 | 범위 밖: `content.load` 내부 선대입, `ai_bridge.tick`의 `_last_snapshot`, `_live_tick`(R6b), `list_sessions` worker 이전(O3) | 호출 지점 격리와 패널 초기화만 맡는다 |
| C-R9 | `_render_sessions`의 동기 except에 `sqlite3.Error`를 더한다(eval F8) | 실패 문구는 기존 리터럴 그대로, 빈 목록, slot 밖 예외 0 |
| C-L | 수락 시간 label: previous 캐시를 `(recording.session_id, tuple(sorted(epochs.items())))`에 묶는다. busy·읽기 실패면 캐시 previous를 쓰고, 새 session이면 0, `recording is None`이면 `수락된 오디오: 없음`. 현재 epoch 수락 frame은 메모리 값이라 계속 갱신한다(GD-15 조건). key의 session_id는 epoch id가 시작·재개마다 새 uuid4라(`recording.py:264`) 중복 정보이며, `desktop.py:88` 형식에 맞추려고 둔다 | L06·L11·L12·L13. busy 중 재개로 epoch가 바뀌는 경우는 GD-15a |
| C-16c | PAUSED 안내 | `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`(우선순위 storage_failed > ack_pending > failure > PAUSED) |

경우의 수는 cases.md의 같은 단위 절에 있다.

### 단위 c — GS-P01c 경고 slot과 결과 영역(R2-O1, G05R-07)

제품 파일은 `src/recoryn/ui/main.py`이고 `ui/tasks.py`는 바꾸지 않는다(GD-09). 순서는 PRIV-QTIMER-S3 → GS-P01-OBS1-FIX → GS-P01b → **GS-P01c**다. 삭제 실패 재조회(`refresh_sessions`→`_render_sessions`(:614)→`list_sessions`·`_update_controls`)가 OBS1-FIX의 `_update_controls` 안전화와 GS-P01b C-R9의 `sqlite3.Error` guard에 기대기 때문이다(eval GD-21). 결정은 GD-08·GD-09·GD-12(권고 채택), GD-10·GD-11(root 변경), 새 결정 GD-08a·GD-09a·GD-10a·GD-11a다.

#### c.1 현재 사실(HEAD = fb6c500, main.py는 cf1e561과 같음. QTIMER 후보 `4d7b297` 행은 Q로 적는다)

- `operation()`의 실패(`:472-480`)가 `:478`에서 warning을 직접 써서 alert guard(`:1187-1191`)를 우회한다. QTIMER 후보에서는 같은 문장이 `Q:481`이다. failure는 bookkeeping 뒤 `if not a11y.alive(self): return`(`Q:476-477`)을 갖고, success는 `done(result)` **뒤**의 두 줄만 guard로 감싼다(`Q:469-471`, 직접 확인).
- 장치 alert는 `_health`가 `start()`(`desktop.py:124-126`)에서만 비워지므로, 다음 녹음 시작까지 tick마다 다시 쓰인다(`main.py:1419-1421`). `_alert_text`는 `:1457`에서만 쓰이고 지워지지 않는다(직접 확인).
- 작업 결과 경로 6곳은 모두 warning을 직접 쓴다(직접 확인. 경로 세부는 `research/unit-c.md` §1.2).

| 경로 | HEAD→Q | 사건 | 문구 |
| --- | --- | --- | --- |
| DEVICES | `:530`→`:533` | 장치 새로고침 성공 | `장치 목록을 갱신했습니다. 녹음할 트랙을 직접 선택하세요.` |
| STARTED | `:561`→`:564` | 녹음 시작 성공 | `AI 실패는 원본 저장을 중단시키지 않습니다.` |
| REFUSAL | `:807`→`:810` | 복구·확정 worker 거부, 그리고 동기 거부(`recover_selected` `:864-866`, busy 검사 없음) | `_REFUSALS[code]` |
| RECOVERED | `:899`→`:902` | 복구 검토 성공 | `복구 결과를 확인하세요. 누락되거나 불확실한 구간은 원본으로 복원되지 않습니다.` |
| FINALIZED | `:971`→`:974` | 확정 완료(3변형) | 예: `세션을 확정했습니다. 내보내기와 전사를 요청할 수 있습니다. 중단·누락 구간은 복원되지 않습니다.` |
| EXPORTED | `:997`→`:1000` | 오디오 내보내기 완료 | `오디오 내보내기 완료: ` + 대상 경로(warning이 유일한 표시) |

- 삭제는 `operation()`에 delete 작업과 `_delete_result` done callback을 넘긴다(`:1025`). 실패하면 공통 failure만 지나고 재조회가 0이다. 삭제 중 `recorder.close()`의 ACK 대기는 `RecordingError("CAPTURE_ACK_PENDING")`(`desktop.py:296`)이고, `tests/integration/test_desktop_independent.py:691`이 "ACK_PENDING"을 단언한다.
- `_delete_result`의 대기·행 없음(`:1044-1048`)과 NOT_FOUND(`:1049-1052`)는 `_announce`만 쓴다. 그래서 alert 표시 중이면 이 두 결과는 어디에도 남지 않는다. 재시도 결과(`_retry_done`의 `:1293`·`:1297`)도 같은 이유로 warning에는 남지 않지만, 완료 문구와 대기 문구는 `deletion_status`(`:1195`·`:1221`)에도 쓰인다.
- `Task` 실패 code 규칙(`tasks.py:68-84`)은 세 단계다. ① `code = getattr(error, "code", None)` ② `StateConflict`·`ValidationError`·`RecordingError`이고 args가 1개 str이며 그 값이 `SAFE_CODES` 안이면 `code = args[0]`(①을 덮어씀) ③ 그 뒤 `code`가 str가 아니거나 `SAFE_CODES` 밖이면 `OPERATION_FAILED_MEDIA_PRESERVED`. 따라서 ①의 `.code`도 `SAFE_CODES` 안일 때만 남는다. `SAFE_CODES`에 삭제 이력 code 2개는 없다.

#### c.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-O1 | 전용 결과 영역(새 label, 이름은 구현 계약에서 고정, 후보 `operation_status`·"작업 결과")을 둔다. 모든 `operation()` 실패의 "작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요."를 결과 영역에 쓴다 | 다음 tick 뒤에도 남는다. QTIMER guard(`Q:476-477`) 뒤에 쓴다 |
| C-O2 | alert 표시 중이면 warning을 바꾸지 않는다. alert가 없으면 warning에도 쓴다(`_announce` 의미) | `test_desktop_ui.py:67-68`, `test_desktop_independent.py:531`·`:691`, QT-S3-05/06이 그대로 통과 |
| C-O3 | 삭제 실패 뒤 `_adopt_pending`과 `refresh_sessions()`로 재조회한다(`fresh_history=True` 아님, 닫기 요청 중 아님) | 화면의 대기 목록·세션 목록·`deletion_status`·재시도 버튼이 시험이 직접 부른 `library.pending_deletions()`·`list_sessions()` 결과(또는 예외)와 맞는다 |
| C-O4 | 삭제 worker는 예외를 잡아 결과로 돌려준다(GD-09a 권고 α-M). 두 닫힌 code만 정확히 일치할 때 매핑한다: `ValidationError("DELETION_HISTORY_UNAVAILABLE")`→DELETION_HISTORY_UNAVAILABLE, `StateConflict("DELETE_HISTORY_CONFLICT")`→DELETE_HISTORY_CONFLICT(args 1개, 형 정확). 그 밖은 `Task.SAFE_CODES` 규칙(위 ①~③, 같은 객체)을 그대로 쓴다 | `CAPTURE_ACK_PENDING` 등 SAFE code 보존(eval F5). 교차형·args 2개는 일반 code. canary 노출 0 |
| C-O4b | 삭제 실패 표시는 C-O1과 별도 조항이다. 문구 형식은 C-O1과 같고, 결과 영역에는 항상, warning에는 `_announce` 규칙으로 쓴 뒤 C-O3 재조회를 한다 | α-M은 실패를 success 신호로 보내므로 C-O1 경로를 타지 않는다(eval F5). 형식이 같아 `:691` 부분 단언이 유지된다 |
| C-O5 | 작업 결과 경로 6곳(DEVICES·STARTED·REFUSAL(비동기·동기)·RECOVERED·FINALIZED·EXPORTED)을 결과 영역에 쓴다(GD-11 S1). 결과 쓰기와 `_announce`를 묶은 단일 helper를 쓴다 | DEVICES·REFUSAL·RECOVERED·FINALIZED·EXPORTED: 결과 영역 = 문구, warning은 A0이면 문구·A1이면 alert. **STARTED는 GD-11a**(권고 b: 결과 영역과 warning에 직접 씀. 시작 성공은 alert 원천이 끝나는 시점이고 `_alert_text`가 지워지지 않기 때문) |
| C-O6 | 삭제 결과도 결과 영역에 쓴다(GD-10). 단일 helper가 `_announce` 안에서 결과 영역을 먼저 쓴다 | alert 표시 중에도 NOT_FOUND·대기(행 없음) 결과가 결과 영역에 남는다. 재시도 결과도 같은 helper로 결과 영역에 간다(GD-10a 권고: 포함) |
| C-O7 | 결과 영역 수명(GD-08 조건, GD-08a 권고 LT-B): 결과 영역은 "마지막으로 완료된 operation의 결과(없으면 빈 문자열)"다. success는 `done(result)` 앞에서 두 번째 alive guard 안에서 비우고, done이 쓰면 그 문구가 남는다. failure는 실패 문구로 교체한다. 동기 거부는 교체한다 | 실패 뒤 문구 없는 성공에서 이전 실패가 남지 않는다. 같은 callback 안의 `_drain_power` 연쇄 시작이 방금 쓴 결과를 지우지 않는다(LT-A의 위험) |
| C-O8 | 범위 밖 경로 `:434`·`:436`(전원 알림), `:542`·`:1466`(즉시 안내)는 바꾸지 않고 결과 영역도 건드리지 않는다 | LT-08 |
| C-O9 | 장치 alert의 현재 수명(다음 start까지 tick마다 재주장)은 사실로 적고 바꾸지 않는다(GD-12) | 시험은 완료 직후와 다음 `_tick()` 뒤를 모두 관측한다 |

경우의 수는 cases.md의 같은 단위 절에 있다.

## 5. root 결정 요청(r2에서 새로 생긴 것)

r1의 GD-01~GD-22는 `decisions-r1.json`으로 정해졌다. 아래는 r2 작성 중 새로 드러난 결정이다.

| ID | 단위 | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- | --- |
| GD-23 | a | 범위·데이터 종류 변경(T·D) 뒤 도착하는 이전 문맥의 명령 응답 | A T·D에서 명령 nonce 교체로 적용 안 함 / B 현행(같은 세대·nonce라 적용) | A(I7과 일관). G2B의 E2·E3 × E·Cx·R × T·D 행 기대가 이 결정에 따른다 |
| GD-08a | c | 결과 영역 수명 방식 | LT-A 시작 때 비움 / **LT-B 완료 기준** / LT-B′ 절전 연쇄 제외 / LT-C 비우지 않음(불가) | LT-B. LT-A는 같은 callback 안의 `_drain_power` 연쇄가 방금 쓴 결과를 지운다. success 비움은 `done` 앞 두 번째 alive guard 안에서 한다(QTIMER guard는 done 뒤 두 줄만 감쌈) |
| GD-09a | c | 삭제 α의 변형 | **α-M** worker가 모두 잡고 같은 `Task.SAFE_CODES` 규칙으로 code를 정한 뒤 재조회 / α-R 두 code 밖은 재전파 | α-M. α-R은 intent 기록 뒤 F1에서 대기 목록이 오래된 채 남는다 |
| GD-10a | c | 재시도 결과(`_retry_done`)도 결과 영역에 | **포함**(단일 helper의 자연 결과, +4행) / 삭제만(호출처별 helper 필요) | 포함. g05 계약 `:454`가 사용자 삭제·재시도 결과를 같은 규칙으로 묶음 |
| GD-11a | c | 녹음 시작 결과(STARTED)의 warning | (a) `_announce`로 통일 / **(b) 결과 영역과 warning에 직접** / (c) `_announce` + 시작 때 `_alert_text=None` | (b). 시작 성공은 alert 원천이 끝나는 시점이고 `_alert_text`는 지워지지 않으므로, (a)는 이전 녹음의 alert를 무기한 남김 |
| GD-15a | b | busy 중 재개로 epoch가 바뀔 때 captured | (a) 마지막 표시 합계를 하한으로 이어받음 / (b) 문구 동결 / 현행(0.00으로 감소) | (a). 정해지면 L14 1행을 더함 |
| GD-24 | b | 선택 때 AI 패널 처리 | **AP-1** `ai_bridge.selection`은 slot에서 동기+호출 지점 guard, details만 비동기 / AP-2 패널도 결과까지 대기 | AP-1. AP-2는 선택 직후 패널을 쓰는 기존 시험 다수에 대기 조건이 필요함(`test_recovery_ui.py:675-703`, `test_blocked_reason_ui.py:782-799` 등) |
| GD-25 | b | 선택 실패 때 이전 AI 내용 | P-a 비활성+유지(DIRECTORY_ONLY 선례) / **P-b 비활성+초기화**(`_delete_result` 선례) | P-b. 실패한 `content.load`가 `session_id`만 새 id로 바꿔 두기 때문. 초기화 대상 위젯(전사 표, 요약, versions 콤보)을 명시. 같은 선택 재읽기 실패는 비활성+유지 |
| GD-26 | b | `_tick` 순서 보장 방식 | **순서 변경 + 안전 집합 격리 + R6-XO 1행** / ai_bridge.tick만 Exception 전체 격리 | 순서 변경. AI 실패가 녹음 표시를 가리지 않는다는 불변식을 구조로 지킴(eval 구현 참고 6) |
| GD-27 | b | `tests/ui/test_track_health_ui.py:292-300`(선택 직후 details 캡처)의 대기 조정 | GS-P01b 소유 범위에 넣음 / details 비동기를 건강 상세 경로와 분리 | 넣음(최소 대기만, 기대 의미 불변) |
| GD-22a | b·c | 권고 추가 필수 변이 | b: M17~M24 8개, c: MG10·MG11·MO-12·MLT-1 4개 | 채택하면 필수 26 → 38. 각각 새 조항의 유일한 검출 변이다 |

## 6. 범위 밖 관찰(r1 OBS-2~7의 갱신)

| ID | 관찰 | r2 처리 |
| --- | --- | --- |
| OBS-1 | busy 고착 | **S1로 판정되어 GS-P01-OBS1-FIX로 분리**(`severity-decision.json` `da070656…`, 재현 REPRODUCED). GS-P01b는 선행으로 참조 |
| OBS-2 | 장치 alert의 tick 재주장 | 단위 c C-O9 사실 기록 |
| OBS-3 | `content.load`·`ai_bridge.tick` 선대입 | decisions scope는 OBS-3·4를 ai_bridge(G11b) 관찰로 귀속했다. content 부분(`content.py:311`)을 G-P12c 범위로 넓히거나 새 관찰 행으로 두자는 것은 eval R2 권고이며 root 채택 기록은 없다(참고) |
| OBS-4 | ai_bridge의 StateConflict 한정 매핑 | decisions scope: G11b 관찰 |
| OBS-5 | G02B ⑤⑥⑦ | 별도 S3 관찰(GD-05) |
| OBS-6 | 저장 실패 INTERRUPTED 때 정지 비활성 | 미재현. OBS1-FIX의 fail-open 정지 원칙과 함께 그 단위가 판단 |
| OBS-7 | closeEvent의 `recorder.close` 예외 | decisions scope: QTIMER에 붙이지 않음. 별도 관찰 |
| (r2 새) | warning label의 접근성 이름 "경고 및 처리 결과"가 새 결과 영역과 의미 겹침 | G-P12 접근성과 조율(단위 c 구현 때) |

## 7. 미검증·한계

- 이 계약의 사실은 정적 읽기, 재감사·OBS-1 재현 기록, r2 조사에 근거한다. 이 세션이 r2에서 실행한 것은 분모 산술 스크립트뿐이다. 제품 시험·probe·변이 실행은 0이다.
- Qt의 같은 priority FIFO, pool 소멸 대기, `_tick` 순서를 바꿔도 의미가 같은지, 같은 key 안에서 previous가 바뀌지 않는지, AP-2에서 기존 시험이 실제로 실패하는지는 실행으로 확인하지 않았다.
- QTIMER 후보 `4d7b297`은 task 브랜치이고 main이 아니다. 행 이동은 그 후보 기준이다.
- 신규 행의 실행 시간·메모리는 재지 않았다(eval R9). 모듈 60초 이하, 동시 프로세스 2개 이하를 수락 기준으로 둔다.
