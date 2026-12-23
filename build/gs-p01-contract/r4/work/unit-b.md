## 단위 b — GS-P01b 안전 읽기(R2-O2, G01BR-12, G01BR-16(c))

제품 파일은 `src/recoryn/ui/main.py`다. read model은 main.py 안에 두고 추출은 P10이 맡는다(GD-13, eval GD-13 근거). 순서는 PRIV-QTIMER-S3 → **GS-P01-OBS1-FIX** → **GS-P01b** → GS-P01c다. 결정은 GD-13~GD-20(권고 채택, GD-19는 OBS-1 분리로 대체), 새 결정 GD-15a·GD-24~GD-27이다.

### b.0 선행 단위 GS-P01-OBS1-FIX(OBS-1, S1)

- **재현.** OBS-1은 p8 재현 `build/gs-p01-obs1/report.md`에서 REPRODUCED였다. 판정 입력 hash는 `0e8b8803…`이고, 현재 파일은 판정 뒤(03:38 KST) 사본 삭제 문구가 더해져 `34b3802c…`다. BASE·fb6c500·PRIV-QTIMER-S3 후보 사본에서 10/10이고, 주입 2행과 주입 없는 실제 `.tmp-` 잔여 2행을 포함한다.
- **판정.** root `build/gs-p01-obs1/severity-decision.json`(`da070656…`, OBS1-SEVERITY-R1, 2026-12-22T18:00:53Z)이 **S1**로 판정했다. `operation()`→`_update_controls()`의 저장소 읽기 1회 실패로 busy가 영구 True가 된다. 그러면 녹음 중 정지·창 닫기·절전 처리가 모두 막힌다.
- **단위 분리.** 별도 우선 단위 GS-P01-OBS1-FIX(작성 p8, 비작성자 검토 pB 또는 pA, base PRIV-QTIMER-S3 공개 commit `4d7b297`)로 떼었다. 작성자 보고 `build/gs-p01-obs1-fix/report.md`(`48f9a320…`)는 REVIEW_READY이고, 사례 문서는 `case-space.md`(`72ce1eb3…`)다.
- **OBS1-FIX의 수정 원칙(판정 파일):**
  - `operation()`은 Task 시작 전 예외에서도 busy를 남기지 않는다.
  - `_update_controls()`는 읽기 실패 때 정지·일시정지는 열고(fail-open), 시작·장치 변경은 닫으며(fail-closed), recorder 메모리 사실을 우선한다.
  - 녹음·저장 경로는 바꾸지 않는다.
- **GS-P01b에서 뺀 것.** GS-P01b는 r1의 C-R3(`_update_controls` guard)를 갖지 않는다. `operation()`→`_update_controls()` 경로를 지나는 아래 행과 변이도 b에서 뺐다(root 지시 "OBS-1 행과 Q6을 빼고", 판정 파일 `gs_p01_effect`).
  - T1의 R1 15행과 R1 다른 호출처 5행(R1c)
  - T2의 Q5 2행과 Q6 2행. Q5(실패 상태에서 정지 클릭)는 정지가 `operation()`→`_update_controls()`를 지나는 OBS-1 경로 그 자체라 작성자 판단으로 함께 뺐다
  - 변이 M1(guard 제거), M2(정지까지 비활성. 검출 행 R1·Q5가 모두 빠짐), M9(busy 복구 누락)
- *근거(R3PB-02(r4): 아래 대응표는 OBS1-FIX r2 기준으로 다시 썼다. 초안은 하위 에이전트 조사 `r4/research/obs1-r2-map.md`(7e478447…) §6이고, 핵심 근거(r2 `response.md:39`, `case-space.md` 87~94·106~122·211~220행, r2 후보 `main.py:505-517`)는 내가 원문으로 확인했다.)*
- **OBS1-FIX 대응(RV-01, root 판정 R2 수락. OBS1-FIX r2 기준으로 다시 씀).** 뺀 변이와 행은 OBS1-FIX의 변이·회귀 행으로 추적한다.
  - **근거 문서:**
    - OBS1-FIX r2(작성 p8, REVIEW_READY, 비작성자 재검토 전) `gs-p01-obs1-fix/r2/case-space.md`(`438d02d5…`, 후보 `docs/testing/gs-p01-obs1-cases.md`와 같은 bytes)
      - 사례 표 106~122행, 변이 표 163~176행, 변이 결과 211~220행, GS-P01 대응 87~94행
    - 변이 실행 기록 `r2/runs/mutation-summary.json`(`149a7f6c…`)
    - r2 대응표 `r2/response.md`(`c0aed7bc…`) 39행
  - **이름 구분:** r2는 변이와 예외 종류에 같은 X 이름을 쓴다(69·125행과 163~176행). 그래서 아래에서는 "변이 X7", "예외 X7(`sqlite3.Error`)"처럼 나눠 적는다.

  | GS-P01 r1 항목 | 의미 | OBS1-FIX r2 대응 | 대응 근거(r2 문서 행 / 변이 결과의 시험 단언 줄) | 판정 |
  | --- | --- | --- | --- | --- |
  | M1 | `_update_controls` 읽기 guard 제거 | 변이 X7(ValueError 계열 미처리). 보조: 변이 X9(KeyError)·X10(OSError)·X11(`sqlite3.Error`) | 정의 171행(173~175행). X7은 OB-04(`:372`)·OB-05a·05b(`:412`)·OB-09(`:545`)·RM-02a·b·RM-03a·b(`:620`)에서 KILLED(216행). X9~X11은 RM-02c~e·RM-03c~e(`:620`)에서 KILLED(218행) | 부분. X7 하나는 예외 X1·X2만 검출한다. X7~X11을 합치면 ENDED·STOPPING 읽기의 예외 5종을 덮는다. A·P는 읽기가 0이므로 호출 수 0 단언(RM-01·RM-05, 변이 X3·X12)이 대신한다. 보조 변이를 추적에 넣을지는 root 확인 |
  | M2 | 조회 실패 때 정지까지 비활성 | 변이 X4(정지를 확실히 활성일 때만 켬)·X5(알 수 없음을 비활성으로 취급) | 정의 168·169행. OB-05a·05b(`:412`)·OB-09(`:545`)·RM-02a~e·RM-03a~e(`:622`)에서 KILLED(214행) | 완전. A 출발(OB-05a·b)과 P 출발(OB-09)이 모두 검출한다 |
  | M9 | operation 시작 예외 때 busy 복구 누락 | 변이 X1(Task 생성 실패 복구 제거)·X2(연결·시작 실패 복구 제거) | 정의 165·166행. OB-06(`:475`)에서 KILLED(212행) | 완전(정의 기준). 원래 검출 경로(Q6, 시작부 갱신 예외)에 맞는 변이는 X8(OB-07 `:493`, 172·217행)이다. 보조로 넣을지는 root 확인 |
  | Q5(D=A) | 실패 상태에서 정지 클릭 → dispatch·busy 해제·닫기 가능 | OB-05a STOP-RESIDUE-HEAL-W0, OB-05b STOP-RESIDUE-HEAL-W1(writer 분기를 시험 seam으로 강제) | 112·113·93행. BASE FAIL(204행) | 완전. 닫기는 잔여를 지운 뒤에 완료된다(W1은 두 번째 닫기). 잔여 중 닫기 실패는 OBS1-FIX 범위 밖(53행)이고, 그때도 busy는 남지 않는다(OB-04, 111행) |
  | Q5(D=P) | 같음 | OB-09 PAUSE-RESIDUE-STOP-HEAL. 보조: RM-05·변이 X12 | 117·122·176·93행 | 완전(r2 신규) |
  | Q6(stop) | operation 시작 1회 실패 뒤 정지 정상 | OB-01 STOP-TRANSIENT | 108·94행. BASE FAIL(busy 고착, 204행) | 완전(BASE 판별). 수정본에서는 주입 발화를 단언하지 않는다(133행). 이 행이 잡는 변이는 0이고, 변이 검출은 M1·M2·M9 행이 맡는다 |
  | Q6(close) | operation 시작 1회 실패 뒤 닫기 정상 | OB-02 CLOSE-TRANSIENT | 109·94행. BASE FAIL(DHU 직접 전파, 205행) | 같음 |

  - **Q5·Q6 분할(root 확인).** 판정 문구 "Q5/Q6->OB-01/OB-02/OB-05"는 두 항목을 한데 적었다. r3는 OB-01을 Q5에도 넣었다. 위 표는 r2 분할을 따른다. 근거는 다음과 같다.
    - r2 대응표(39행)
    - OBS1-FIX 비작성자 검토 R1 §1(3)(`review-pa-r1/report.md` 61행)
    - r1 사례 표 BASE 열의 "Q6-STOP"·"Q6-CLOSE"
    - 판정의 "OB-05"는 OB-05a·05b로 읽는다. OB-09는 판정 문구에 없으므로 root 확인 대상이다.
  - **R1·R1c 행의 귀속(참고, GD-22 수 밖).**

    | GS-P01 r1 행 | OBS1-FIX r2 대응 | 판정 |
    | --- | --- | --- |
    | R1 15행(예외 X1·X2·X3·X6·X7 × D ∈ {A, P, E}) | D=A 5행 → RM-01, D=P 5행 → RM-05(읽기 0이라 예외 종류가 접힘), D=E 5행 → RM-02a~e(1:1). 추가로 STOPPING × 5 → RM-03a~e(87~91행) | 완전. 진입은 `_update_controls` 직접 호출이고(118행), 선택 slot 경로와 같은 결과라고 본다(추론) |
    | R1c 다른 호출처 5곳(fb6c500 `:460`·`:469`·`:479`·`:737`·`:1185`. r2 후보 `:497`·`:473`·`:485`·`:766`·`:1214`) | r2 문서에 대응 없음 | 부분. D=A에서는 `_recording_live`가 호출처와 무관하게 읽지 않으므로(r2 후보 511~512행) RM-01과 같다는 추론만 있다. `:766`·`:1214`에서 읽기 실패를 주입하거나 단언하는 행은 없다. 정지 done 경로(`refresh_sessions`→`_render_sessions`→`_update_controls` `:766`)는 OB-01·OB-08이 지나가지만, 그 호출처에서의 읽기 실패는 대상이 아니다 |

  - 판정 GD-22의 필수 29는 "GS-P01 26 + MG10 + MG11 = 28"과 "OBS1-FIX 대응 3(M1·M2·M9)"으로 추적한다. 보조 변이(M1의 X9~X11, M9의 X8)를 추적에 적을지는 root가 정한다. 그래도 대응 수는 3이다.
  - **대응이 덮지 않는 부분(r2 기준, 기록만, 추가 행 없음).**
    - R1c 다른 호출처 5곳: 위 표와 같다. OBS1-FIX 공개판 검토 때 행 추가를 요청할지, 추론 접힘을 수락할지는 root가 정한다.
    - r3가 적은 나머지 둘은 r2에서 해소됐다.
      - Q5-P: OB-09·RM-05·변이 X12가 덮는다.
      - R1 예외 종류 축: RM-02a~e·RM-03a~e와 변이 X9~X11이 덮는다. 검토 R1에서 SURVIVED였던 보조 변이 3개가 KILLED가 됐다(`r2/response.md` 30행).
  - **OBS1-FIX 비작성자 검토 R1(pA, `review-pa-r1/report.md` `8b2d7229…`)과 r2 처리.**
    - R1의 S2 2건과 S3 3건은 r2가 FIXED로 주장한다(`r2/response.md` 8~39행).
      - RV1-01: ENDED도 저장소를 읽게 했다
      - RV1-02: OB-05를 나누고 분기를 강제했다
      - RV1-03: 예외 5종으로 펼쳤다
      - RV1-04: 문서를 고쳤다
      - RV1-05: OB-09를 더했다
    - 종결은 r2 비작성자 재검토와 root가 정한다.
    - 검토 관측 "`pause_resume`의 operation 밖 직접 읽기"는 GS-P01b가 다룬다(C-R5, T1-R9 8행). 그 위치는 r2 후보에서도 `:600`이다.
  - **판 표기.**
    - r2에서 변이 X3은 ENDED를 메모리 집합에서 뺀 뜻으로 좁아졌다(167행, r1 98행).
    - 변이 X6은 r1과 반대 뜻이 됐다(170·161행, r1 101행). r1의 X6은 "ENDED를 DB 읽기로 보냄", r2의 X6은 "ENDED를 무조건 비활성으로 봄"이다.
    - 대응표의 변이 X1·X2·X4·X5는 치환 문자열이 r1과 같다. X7은 r1(2줄)과 r2(except 1줄)의 치환 문자열이 다르지만, 효과(ValueError 계열 미처리)는 같다(r1·r2 `work/mutants.py`).
    - r1 X6을 인용할 때는 판을 밝힌다.
  - **재고정.** 위 행 번호, ID, 대응 내용, 덮지 않는 부분은 OBS1-FIX r2 기준이다. OBS1-FIX 공개판에서 다시 고정하고 root 확인을 받는다.
- **GS-P01b의 전제.** GS-P01b의 행은 OBS1-FIX가 공개된 tree 위에서 `_update_controls`가 예외를 내지 않는다는 것을 전제로 한다. r2는 메모리 ENDED에서도 GUI thread가 저장소를 1회 읽는다(r2 후보 510~516행). 그래서 D=E 행에는 다음 셋을 b.3에 적는다.
  - T1 주입을 worker 선택 읽기 호출 지점으로 한정한다.
  - E의 컨트롤 기대를 적는다. T1 주입 행은 IDLE, Q1-E·Q2-E는 정지·일시정지 활성과 시작·장치 비활성, Q3-E는 IDLE이다.
  - C-R1의 "직접"을 바로 위 호출자 frame으로 정의한다.

### b.1 현재 사실(행은 fb6c500 기준. QTIMER `4d7b297` main 공개 뒤 행 이동은 머리말 대응표)

- 494342a의 try(`:771-782`)는 `except (KeyError, ValueError, OSError)`로 선택 slot 일부만 감싼다. `:794` `capture_health`는 try 뒤이고, raw `sqlite3.Error`는 잡히지 않는다(`_observe_pending` `:1066`은 잡음).
- 선택이 inventory에서 `inspection_error`(`:758-763`)이거나 `DIRECTORY_ONLY`(`:765-770`)이면 details를 동기로 그리고 패널을 끈 뒤 return한다.
- `_tick`은 `ai_bridge.tick()`(`:1418`)을 장치 alert(`:1419-1421`)·녹음 블록(`:1422-1447`)·미터·삭제 대기보다 먼저 부른다. `:1418` 실패는 그 tick의 나머지를 모두 건너뛰고, `:1436` `chunks` 실패는 captured·미터·삭제 대기를 건너뛴다.
- `_inventory_pool`은 `QThreadPool`이고 `setMaxThreadCount(1)`이다(`:164-165`). shutdown이 `waitForDone()`으로 기다린다(`:1491`).
- 건강 상세는 요청 때 details에 `건강 이력 확인 중 · 원본과 상태를 변경하지 않습니다`(`:818`)를 쓰고 세대로 늦은 결과를 버린다.
- `content.load`는 읽기 전에 `self.session_id`를 새 id로 바꾼다(`content.py:311`). `ai_bridge.tick`은 load 전에 `_last_snapshot`을 대입한다(`ai_bridge.py:1388-1390`). 둘 다 범위 밖이다(GD-13·GD-18).
- captured: previous는 봉인 chunk의 frame/rate 합이고 busy이면 `chunks = []`(`:1436`)라 0이 된다. 녹음 객체가 없으면 갱신하지 않아 마지막 값이 남는다. capture 사실의 epoch 표현은 `tuple(sorted(recorder.epochs.items()))`다(`desktop.py:88`).

### b.2 계약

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
| C-R6 | 안전 실패 집합: KeyError, ValidationError·StateConflict(ValueError 계열), OSError, `sqlite3.Error`(GD-16). 표시는 닫힌 문구. **r4: 이 집합은 모듈 상수 하나로 두고, 동기 guard 지점이 모두 그 상수를 쓴다**(M5 단일 span의 전제, b.4) | 예외 문자열 노출 0 |
| C-R7 | 읽기 실패는 저장소를 바꾸지 않는다 | DB·journal·세션 폴더 hash 전후 같음, 부활 0 |
| C-R8 | 범위 밖: `content.load` 내부 선대입, `ai_bridge.tick`의 `_last_snapshot`, `_live_tick`(R6b), `list_sessions` worker 이전(O3) | 호출 지점 격리와 패널 초기화만 맡는다 |
| C-R9 | `_render_sessions`의 동기 except에 `sqlite3.Error`를 더한다(eval F8) | 실패 문구는 기존 리터럴 그대로, 빈 목록, slot 밖 예외 0 |
| C-L | 수락 시간 label: previous 캐시를 `(recording.session_id, tuple(sorted(epochs.items())))`에 묶는다. busy·읽기 실패면 캐시 previous를 쓰고, 새 session이면 0, `recording is None`이면 `수락된 오디오: 없음`. 현재 epoch 수락 frame은 메모리 값이라 계속 갱신한다(GD-15 조건). key의 session_id는 epoch id가 시작·재개마다 새 uuid4라(`recording.py:264`) 중복 정보이며, `desktop.py:88` 형식에 맞추려고 둔다 | L06·L11·L12·L13. busy 중 재개로 epoch가 바뀌는 경우는 GD-15a |
| C-16c | PAUSED 안내 | `Ⅱ 일시정지 · 중단 구간은 복원되지 않습니다`(우선순위 storage_failed > ack_pending > failure > PAUSED) |

### b.3 경우의 수(목표 문서 `docs/testing/gs-p01b-safe-reads-cases.md`)

| 가족 | 분할·산식 | Ω=F / E |
| --- | --- | --- |
| T1 단일 읽기 실패(주입) | R2 15 + R3 6 + R4 4 + R5 6 + R6 8 + **R6-XO 1** + R7 18 + R8 3 + R9 8 + R10 6. R1·R1c 20행은 b에서 뺌(b.0) | **75 / 0** |
| T2 상태열(실제 손상 이력) | Q1 3, Q2 3, Q3 2, Q4(비동기 B→C, FIFO) 2, **Q4S(동기 C=DIRECTORY_ONLY × 늦은 B 성공·실패) 2**, Q7 2, **Q8 명시 상세 경쟁 3**, **QG 닫기·파괴 guard 2**, **Q1S 같은 선택 실패 1**, **Q9 선택 읽기 대기 중 정지 1**. Q5·Q6은 b에서 뺌(b.0) | **21 / 0** |
| L 수락 시간 | L01~L12(r1) + **L13 새 녹음에 이전 캐시 미승계** | **13 / 0** |
| C16P | control_mode=PAUSED × (storage_failed, ack_pending, failure) ∈ {F, T}³ | **8 / 0** |
| C16W | 일시정지 완료 직후 / 다음 tick 뒤 / 재개 뒤 사라짐 | **3 / 0** |
| 합계 | | **120 / 0** |

- **L 기대(손 리터럴, 48 kHz, 정수 산술 frames×100/rate).**
  - L06(busy tick): `수락된 오디오 (저장 확정과 별개): mic 0.05초`. HEAD는 0.02다.
  - L11(chunks 실패 중 480 추가 수락): `… mic 0.06초`. HEAD는 0.05에서 멈춘다.
  - L12(녹음 세션 삭제 뒤): `수락된 오디오: 없음`
  - L13(stop 뒤 새 녹음, chunks 실패 주입, 480 수락): `… mic 0.01초`. key 비교를 없앤 변이(M17, 마지막 캐시를 key와 무관하게 씀)는 0.03+0.01로 0.04다. session_id만 뺀 변이는 epoch id가 새 uuid4라 동치다(제외).
  - 나머지 행은 r1 cases §3.8과 같다.
  - 소수 셋째 자리가 정확히 5인 값은 피한다.
- **Q4·Q4S 기대.**
  - Q4: A → B(보류) → C(비동기) → B 해제 뒤 C 결과 전에 관측한다. details는 C의 대기 문구이고 B 내용·B 실패 문구가 없다. 최종은 C다. 선택 읽기 task 사이의 실행 순서 기록 = 제출 순서다. 감사·inventory·pending task가 그 사이에 끼는 것은 정상 동작이라 기록에서 뺀다(contract §2.1 6항).
  - Q4S(eval F7): A → B(보류) → C(`DIRECTORY_ONLY` 동기 표시) → B 해제·적용(B 성공·B 실패 각 1행). details는 C의 DIRECTORY_ONLY 문구 그대로이고 패널은 비활성 그대로다. B 결과 적용은 0이다.
- **QG·Q1S·Q9 기대.**
  - QG(closing-requested, destroyed): 선택 읽기 보류 중 닫기 요청 또는 창 파괴 뒤 결과 도착. 결과 적용 0, excepthook 0, stderr의 "Internal C++ object already deleted" 0(M20).
  - Q1S: A 정상 표시 → **A의 세션 데이터 손상**(이력은 READY로 둬 목록 조회가 성공하게 함. 예: A의 chunk descriptor 손상. 실제 실패 형은 구현 때 확인. inventory가 A에 `inspection_error`를 붙이는 손상이면 동기 분기 `:758-763`로 가서 기대가 달라지므로, 그런 손상은 쓰지 않는다) → 새로고침(선택 불변). 대기 문구 없이 details가 안전 문구와 정확히 일치하고 "녹음 상태:"가 없다. 같은 선택 경로의 M3를 죽인다.
    - r2는 손상 방식을 정하지 않았다. 이력 `.tmp-` 손상으로 만들면 새로고침의 `list_sessions`가 실패해 목록이 비고 선택이 사라진다(fb6c500 `main.py:701-705`·`:731-734`). 그러면 `_session_selected`가 None에서 return하므로(`:756-757`) details가 바뀌지 않아 이 기대가 성립하지 않는다(RV-02 조사, 원문 확인). 그래서 세션 데이터 손상으로 정했다.
  - Q9: 녹음 중 D=A 선택 읽기를 보류한 채 정지를 클릭한다. 정지가 dispatch·완료되고 busy는 False다. 선택 읽기가 제어 pool을 막지 않는다(M23).
- **Q8 기대.**
  - 건강 상세 경쟁: 최종 details는 건강 결과 문구이고 "녹음 상태:"가 없다.
  - 복구·확정 경쟁: 최종 details는 복구·확정 결과 문구이고 v0 결과는 버린다.
- **제외와 사유.**
  - 비동기 결과 C → 비동기 결과 B: `_inventory_pool` max 1, 진행 1개 합치기, 같은 priority FIFO와 queued 전달 때문에 생기지 않는다. Qt FIFO는 구현 근거라 추론이며, Q4의 선택 읽기 사이 실행 순서 단언으로 근거를 남긴다.
  - `inspection_error` × Q4S: DIRECTORY_ONLY와 같은 동기 분기다.
  - X8 `Library is closed`: 닫기 뒤에만 생긴다(QG·QTIMER 경계).
  - R3·R4·R5 × D≠N: 녹음 상태와 독립이다.
  - L14(busy 중 재개 epoch 변경): GD-15a가 정해지면 추가한다.
  - key에서 session_id만 뺀 변이: epoch id가 시작·재개마다 새 uuid4(`recording.py:264`)라 key가 여전히 갈려 동치다.
  - G01BR-16(b): `test_recovery_ui.py:432`에 대응한다(GD-20).
- **이력 영수증 전제(RV-02, contract §2.1).** 창을 쓰는 112행은 모두 행 동작 전에 READY를 단언한다.
  - 기본은 행마다 새 창 + 새 Library다. 공유 창은 D=N T1 주입 28행(R2-N·R3·R4·R5·R6-N·R8)에서만 허용하고, 행마다 공개된 `audit()` 구동을 쓴다.
  - 예외 행은 Q1·Q2·Q3·Q7(10행)이다. 손상 전에는 READY를 단언한다.
  - 순서 행(Q4·Q4S·Q8·QG·Q9)은 보류 전에 감사와 settle을 끝내고 `_history_needs_refresh is False`를 단언한다. 순서 기록은 선택 읽기 task만 한다.
  - C16P 8행은 창이 없다.
- **OBS1-FIX r2 위 D=E 행 주의(R3PB-02의 부수, [추론], `r4/research/obs1-r2-map.md` §5).** OBS1-FIX r2는 메모리 ENDED에서도 GUI thread가 `get_session`을 1회 읽는다(r2 후보 `main.py:505-517`). 그리고 `_session_selected`는 선택 읽기보다 먼저 `_update_controls`를 부른다. 그래서 GS-P01b를 OBS1-FIX 공개 tree에서 다시 고정할 때 다음을 지킨다.
  1. **주입 한정:** T1 R2 주입은 worker 선택 읽기 호출 지점(또는 `_inventory_pool` thread)으로 한정한다. GUI thread의 `_recording_live` 읽기(G1)는 주입 대상에서 뺀다. 1회성 주입은 대상 호출 지점의 호출만 센다.
  2. **보조 확인:** contract §2.1 5항의 "주입 지점이 1회 이상 호출"은 주입 대상 호출 지점의 호출 수로 잰다.
  3. **E 컨트롤 기대 명시**
     - T1 D=E 주입 행: IDLE
     - Q1-E·Q2-E: LIVE_OR_UNKNOWN(OBS1-FIX r2 규칙, `gs-p01-obs1-fix/r2/case-space.md` 35행)
     - Q3-E: IDLE
  4. **C-R1 측정 정의:** "직접"은 바로 위 호출자 frame이 선택 slot이나 선택 worker 함수인 경우로 정의한다. `_recording_live` frame은 셈에서 뺀다.
  5. **Q9 barrier 위치:** 선택 worker 함수 안에 둔다. `Library.get_session` 전체에 두지 않는다.
- **oracle.**
  - slot 예외는 `sys.excepthook` 수집이 0이어야 한다.
  - 문구는 손 리터럴로 단언한다. 실패 안전 문구는 정확 일치여야 대기 문구와 구별된다(M3).
  - 저장 진실은 hash와 시험이 직접 부른 조회로 본다.
  - 미터 기대는 fixture PCM 손계산값이다.
  - C-R1 호출 0은 Library spy의 thread·호출자 frame으로 잰다.
- **기존 시험과의 충돌(GD-27).** `tests/ui/test_track_health_ui.py:292-300`은 선택 직후 details를 캡처한다. 그래서 details를 비동기로 바꾸면 그 시험에 대기 조건이 필요하다. GS-P01b가 이 기존 파일에 최소 대기를 넣어도 되는지 root가 정한다.
- **변이(필수 11).** MC-1, MC-2, M3(실패 안전 문구 정확 일치 위치), M4(AP-1: 동기 load 실패 분기 초기화), M5(r4: C-R6 단일 상수에서 `sqlite3.Error` 제거 1 span, 검출은 R4·R6·R7·R8·R9의 X7 9행(b.4). worker 안에서는 동치), M6, M7, M8, M10, M11, M15다.
  - 권고 추가 필수 후보(GD-22a) 8개
    - M17: 캐시 key 비교 제거(마지막 캐시 previous를 key와 무관하게 사용) → L13(0.04)
    - M18: 녹음 소멸 때 초기화 생략 → L12
    - M19: busy·실패 때 previous=0 → L06·L11
    - M20: 닫기·파괴 guard 제거 → QG
    - M21: 명시 상세 우선 제거 → Q8
    - M22: 세대를 선택 변경 때만 증가 → Q8 복구·확정
    - M23: 선택 읽기를 제어 pool에 제출 → Q9
    - M24: 대기 문구 생략 → Q1·Q4 즉시 관측
  - 선택: M6b(ai_bridge.tick 순서 되돌림. R6-XO가 있으므로 의미 있음). r1의 선택 변이 MC-3(`pause_resume.done`에서 `_show_capture_status()` 제거 → C16W 완료 직후 행), M12(chunk rate 대신 첫 트랙 rate → L4 계열), M13(`:.2f`→`:.1f` → L 행), M14("(저장 확정과 별개)" 삭제 → L 행), M16(`_alert`를 `warning.setText`로 → 저장 alert 추적 상실)도 선택으로 유지한다. 정의는 r1 `research/warning.md:370`·`research/readmodel.md:327-331`이다. r2에서 사유 기록 없이 빠졌던 것을 되살렸다(재계산 A5).
- **시험 파일.** 새 `tests/ui/test_gsp01b_safe_reads_ui.py`에 둔다. 44.1 kHz 행을 위한 source는 새 모듈 안에 지역으로 둔다(eval R8). C16P는 같은 파일의 순수 함수 행이다.
- **시간 예산.** 모듈 60초 이하를 목표로 한다. 행 번호는 OBS1-FIX 공개 tree에서 다시 고정한다.

### b.4 case ID 형식과 필수 변이 정의·검출 행(R3PB-03, r4)

아래 두 표는 하위 에이전트가 원 정의 문서에서 모은 것(`r4/research/mutant-defs.md` `2e428b72…`)이다. 내가 표본을 원 출처와 대조했고, "r4 고정"·"r4 주의" 표시는 내가 정한 것이다. 단위 절을 `docs/testing` 문서로 옮길 때 이 절도 함께 옮긴다. 행 번호(예: `:1546`)는 출처 문서의 인용이며 fb6c500 기준이다.

**case ID 형식.** 접두는 `GSP01{A,B,C}-`다. 행 번호는 ID에 넣지 않는다. 각 ID는 아래 형식 중 정확히 하나와 맞는다.

| 가족 | 형식 | 축 값 집합 | 개수 | 예시 | 비고 |
| --- | --- | --- | ---: | --- | --- |
| T1 | ① `GSP01B-T1-{read}-{exc}-{rec}` ② `GSP01B-T1-R10-{exc}-{cb}` ③ `GSP01B-T1-R6-XO-A` | ① read별 (exc, rec)는 R2 {X1,X2,X3,X6,X7}×{N,A,E}, R3 {X1,X2,X3,X4,X6,X7}×{N}, R4 {X1,X2,X5,X7}×{N}, R5 {X1,X2,X3,X4,X6,X7}×{N}, R6 {X1,X2,X5,X7}×{N,A}, R7 {X1,X2,X3,X4,X6,X7}×{A,P,E}, R8 {X1,X6,X7}×{N}, R9 {X1,X2,X6,X7}×{A,P}. ② exc {X1,X2,X3}, cb {recover, finalize} | 68 + 6 + 1 = 75 | `GSP01B-T1-R2-X1-N`, `GSP01B-T1-R10-X3-finalize` | X1~X7과 D 집합의 정의는 `cases-draft.md:139`에 있다. R1·R1c는 없다(OBS1-FIX) |
| T2 | `GSP01B-{row}-{tail}`. **ID에 `T2` 토큰이 없다** | row {Q1, Q2, Q3, Q4, Q4S, Q7, Q8, QG, Q1S, Q9}. 꼬리는 아래 목록과 같다 | 21 | `GSP01B-Q1-N`, `GSP01B-Q9-stop-while-selection-read-pending` | Q5·Q6은 없다(OBS1-FIX) |
| L | `GSP01B-L{nn}` | nn 01~13(두 자리) | 13 | `GSP01B-L01`, `GSP01B-L13` | |
| C16P | `GSP01B-C16P-sf{0,1}-ack{0,1}-fail{0,1}` | sf = storage_failed, ack = ack_pending, fail = failure | 8 | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16P-sf1-ack1-fail1` | |
| C16W | `GSP01B-C16W-{when}` | when {after-pause, next-tick, after-resume} | 3 | `GSP01B-C16W-after-pause`, `GSP01B-C16W-after-resume` | |

T2 21개 전체 목록(꼬리 형식):

- `GSP01B-Q1-{N,A,E}`, `GSP01B-Q2-{N,A,E}`, `GSP01B-Q3-{N,E}`
- `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`
- `GSP01B-Q7-{inventory,pending}`
- `GSP01B-Q8-{track-health-detail,review-details-recover,review-details-finalize}`
- `GSP01B-QG-{closing-requested,destroyed}`
- `GSP01B-Q1S-same-selection-failure`, `GSP01B-Q9-stop-while-selection-read-pending`

**필수 변이 정의·검출 행.**

행 번호는 fb6c500 기준이다. QTIMER `4d7b297` 공개 뒤 이동은 `r3/contract.md:21-30`에 있다.

| 변이 | 한 줄 정의 | 검출 행 원문 | r3 검출 ID(행 수 · 대표) | 계약 조항 | 출처 |
| --- | --- | --- | --- | --- | --- |
| MC-1 | `status.py:38` PAUSED 문구에서 " · 중단 구간은 복원되지 않습니다"를 지운다 | C16P·C16W / r2 "C16P-S0A0F0, C16W-PAUSED·TICK" | `GSP01B-C16P-sf0-ack0-fail0`, `GSP01B-C16W-after-pause`, `GSP01B-C16W-next-tick`(3) | C-16c(`r3/contract.md:228`) | `cases-draft.md:248`, `research/warning.md:368`, `r2/research/unit-b.md:444` |
| MC-2 | **(r4 고정)** `status.py`의 PAUSED 분기를 함수의 첫 분기(`storage_failed` 검사 앞)로 올린다. "STOPPING 뒤로 옮기기" 변형은 control_mode=PAUSED에서 STOPPING 분기가 맞지 않아 동치이므로 쓰지 않는다(fb6c500 `status.py:30-40` 분기 순서) | C16P 우선순위 8행 / r2 "PAUSED+플래그 행" | `GSP01B-C16P-*`(8). 플래그가 하나 이상 참인 7행이 판별한다 | C-16c | `cases-draft.md:249`, `research/warning.md:369`, `r2/research/unit-b.md:445` |
| M3 | **(r3 정의)** 비동기 선택 읽기의 **실패 적용** 분기에서 details에 안전 문구 `세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었습니다. 새로고침하세요.`를 쓰는 setPlainText를 지운다. 그러면 대기 문구나 이전 상세가 남는다. 안전 문구 **정확 일치** 단언이 있어야 대기 문구와 구별된다 | RO2T1 R2·Q1(r1). r2: T1-R2·R3·R5, Q1, Q1S | `GSP01B-T1-R{2,3,5}-*`(27), `GSP01B-Q1-{N,A,E}`(3), `GSP01B-Q1S-same-selection-failure`(1) = 31. 대표 `GSP01B-Q1S-same-selection-failure`(같은 선택에서는 이전 `녹음 상태:`가 남음) | C-R2(`r3/contract.md:220`) | `r3/cases.md:145`·`:140`·`:119`, `r2/research/unit-b.md:448`, `cases-draft.md:252`, `research/readmodel.md:318` |
| M4 | **(r3 정의, AP-1)** 선택 slot의 동기 `ai_bridge.selection`→`content.load` 호출 지점 guard의 **실패 분기**에서 AI 패널 초기화를 지운다. 초기화는 비활성, `panel.session_id=None`, 전사 표·요약·versions 비움이다. AP-2를 채택하면 이 위치의 변이는 동치이므로 위치를 "선택 변경 직후 초기화"로 옮긴다 | Q1, O-c(r1). r2 AP-1: R4·Q1 | `GSP01B-T1-R4-{X1,X2,X5,X7}-N`(4), `GSP01B-Q1-{N,A,E}`(3) = 7 | C-R2, GD-24 AP-1(`r3/contract.md:220`·`:284`) | `r3/cases.md:145`, `r2/research/unit-b.md:449`, `research/readmodel.md:319` |
| M5 | **(r4 고정, 1 span)** C-R6의 안전 실패 집합 모듈 상수에서 `sqlite3.Error`를 뺀다. 이 상수는 동기 guard 지점이 모두 같이 쓴다(r4 C-R6 보강): R4 호출 지점 guard, R6 `ai_bridge.tick` 격리, R7 `_tick` chunks, R8 `_render_sessions` `list_sessions`(C-R9), R9 `pause_resume` get_session. worker 안에서는 `Task.run`이 모든 Exception을 잡아 동치이므로 제외한다 | T1 X7 행(r1). r2: R1-X7, R7-X7, R8-X7, R9-X7. R1은 OBS1-FIX로 이관 | `GSP01B-T1-R7-X7-{A,P,E}`, `GSP01B-T1-R8-X7-N`, `GSP01B-T1-R9-X7-{A,P}` 6 + 같은 상수를 쓰는 `GSP01B-T1-R4-X7-N`, `GSP01B-T1-R6-X7-{N,A}` 3 = 9 | C-R6·C-R9(`r3/contract.md:223`·`:226`) | `r3/cases.md:145`, `r2/research/unit-b.md:450`, `research/readmodel.md:320` |
| M6 | `_tick`의 `ai_bridge.tick()` 호출을 감싼 격리(안전 집합 except)를 지운다. 예외가 slot 밖으로 나가 excepthook으로 검출된다 | R6, O-f | `GSP01B-T1-R6-{X1,X2,X5,X7}-{N,A}`(8). `GSP01B-T1-R6-XO-A`는 안전 집합 밖 예외라 이 변이와 무관하다 [추론] | C-R4(`r3/contract.md:221`) | `research/readmodel.md:321`, `r2/research/unit-b.md:451` |
| M7 | `_tick`의 `chunks`(fb6c500 `:1436`)가 실패하면 tick의 나머지(captured·미터·삭제 대기)를 return으로 건너뛴다 | R7, O-f. r2: + L11 | `GSP01B-T1-R7-*`(18), `GSP01B-L11`(1) = 19 | C-R4 | `research/readmodel.md:322`, `r2/research/unit-b.md:452` |
| M8 | 비동기 선택 읽기 결과를 적용할 때 세대(또는 선택) 비교를 지운다 | Q4(r1). r2: Q4(중간 관측), Q4S(최종 상태), E-RECOVER·E-FINALIZE | `GSP01B-Q4-resB-resC-{late-ok,late-fail}`, `GSP01B-Q4S-directory-only-{late-ok,late-fail}`, `GSP01B-Q8-review-details-{recover,finalize}` = 6 | C-R1(`r3/contract.md:215`) | `cases-draft.md:253`, `research/readmodel.md:323`, `r2/research/unit-b.md:453` |
| M10 | 읽기 실패를 빈 chunks·정상 상세로 바꿔 처리한다(worker가 실패 대신 ok DTO를 돌려주는 허용 처리) | RO2T1 R2/R3, O-g(r1). r2: T1-R2·R3·R5, O-b, O-g | `GSP01B-T1-R{2,3,5}-*`(27). O-b(정상 상세 `녹음 상태:` 없음)와 O-g(DB·journal·폴더 hash 불변)로 판정 | C-R2·C-R7(`r3/contract.md:220`·`:224`) | `cases-draft.md:254`, `research/readmodel.md:325`, `r2/research/unit-b.md:455` |
| M11 | captured의 epoch 비교 `!=`를 `==`로 뒤집는다 | L05(r1). r2: L05(0.02 대 0.05), L06, L11 | `GSP01B-L05`, `GSP01B-L06`, `GSP01B-L11` = 3 | C-L(`r3/contract.md:227`) | `cases-draft.md:255`, `research/readmodel.md:326`, `r2/research/unit-b.md:456` |
| M15 | fb6c500 `:1430`(QT `:1433`)의 저장 실패 indicator 문구를 다른 리터럴로 바꾼다(**r4 고정: 문구 교체**. 순서 교환 변형은 쓰지 않는다) | L08·L09 | `GSP01B-L08`, `GSP01B-L09` = 2. 기대 문구는 `cases-draft.md:182-183` | G01BR-12 | `cases-draft.md:256`, `research/readmodel.md:330`, `r2/research/unit-b.md:457` |

참고로 OBS1-FIX 대응 3은 GS-P01 필수 28(a 6·b 11·c 11)에 넣지 않는다. M1(`_update_controls` 읽기 guard 제거) → X7, M2(조회 실패 때 정지까지 비활성) → X4·X5, M9(operation 시작 예외 때 busy 복구 누락) → X1·X2다. 근거는 `r3/contract.md:181-183`과 `decisions-r2.json` RV-01이다. 내용은 OBS1-FIX r2에서 바뀌었다(R3PB-02).

- **C-R6 보강(r4, M5 단일 span의 전제):** 안전 실패 집합(KeyError, ValueError 계열, OSError, `sqlite3.Error`)은 모듈 상수 하나로 두고, 위의 동기 guard 지점이 모두 그 상수를 쓴다. 지점마다 except 목록을 따로 쓰면 M5가 여러 span이 되어 "단일 span" 규칙을 지킬 수 없다.
