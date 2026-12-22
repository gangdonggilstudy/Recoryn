# GS-P01-CONTRACT-R2 — 독립 평가 발견별 대응표

대상:
- 평가 `build/gs-p01-contract/root-eval/eval.md` `71b7e3ac…`
- 판정 `build/gs-p01-contract/decisions-r1.json` `512c4d51…`
- OBS-1 판정 `build/gs-p01-obs1/severity-decision.json` `da070656…`

작성 rcy-claude-p9. 처리 상태는 작성자 주장이며, 종결은 비작성자 검토와 root 판정으로 정한다. 위치는 r2 `contract.md`·`cases.md` 기준이다.

## 1. 사실 오류 F1~F8

| # | eval 지적 | 처리 | r2 위치 |
| --- | --- | --- | --- |
| F1 | G2B refresh 뒤 오류 기대가 `privacy.py:1682`와 반대 | **FIXED.** refresh 버튼은 `_action(k, "refresh")`(`:893-895`)이고 `_action`이 `:1682`에서 오류를 지운다. `_refresh`(`:1514`)는 호출처 0이다(직접 확인). refresh 행 기대를 "지워짐(기준선)"으로 바꿨고, 유지를 위한 `_action` 변경은 하지 않는다고 명시했다 | contract §4 a.1·a.2 끝 문단, cases a.3 G2B 기대 |
| F2 | 새 app 모듈은 "계획 목록 밖", O2는 "GS-P11b 재사용 전제"라는 근거가 틀림 | **FIXED.** 근거를 다음과 같이 고쳤다. read model은 main.py 안에 둔다(eval GD-13) | contract §1 GD-13·GD-17 행, b 서두·C-R1 |
| | | - 계획 P01 행이 "필요한 app 읽기 모델"을 포함한다 | |
| | | - R2-O2 행이 "app read model 추출은 P10과 경계를 먼저 정한다"고 한다 | |
| | | - GS-P11b 재사용 문구는 GUI **목록** read model을 말한다 | |
| F3 | `tasks.py` SAFE_CODES 추가가 "P01 목록 밖" | **FIXED.** 계획 R2-O1 행이 "필요 시 Task 안전 코드 목록"을 P01 범위로 적었다는 사실을 밝혔다. α 권고는 유지하고 `tasks.py`는 바꾸지 않는다 | contract §1 GD-09 행 |
| F4 | C-R1 "GUI thread 읽기 0"이 C-R3·GD-13(a)와 모순 | **FIXED.** C-R1 oracle을 "선택 slot에서 main.py가 **직접** 부르는 GUI thread `get_session`·`chunks`·`capture_health` 0"으로 좁혔다. 잔여 GUI 읽기 G1~G8을 C-R1a로 명시했다(G1 `_update_controls`는 OBS1-FIX 소유). 측정은 Library spy의 thread·호출자 frame으로 한다 | contract b C-R1·C-R1a, cases b.3 oracle |
| F5 | C-O4 "그 밖은 일반 code"가 `test_desktop_independent.py:691` ACK_PENDING을 깨뜨림. C-O1이 삭제 실패를 덮지 않음. K1×F2 행 누락 | **FIXED.** 세 곳을 고쳤다 | contract c C-O4·C-O4b, cases c.3 O1 |
| | | - C-O4는 두 닫힌 code만 형·args까지 정확 일치로 매핑하고, 나머지는 `Task.SAFE_CODES` 규칙(같은 객체)을 그대로 쓴다. 그래서 `CAPTURE_ACK_PENDING`이 보존된다(`desktop.py:296` 출처) | |
| | | - 삭제 실패 표시를 C-O4b 별도 조항으로 뒀다(α가 success로 보내므로) | |
| | | - O1에 K1×{A0, A1}×F2 2행을 더했다 | |
| F6 | PRIV-QTIMER-S3 "미배정" | **FIXED(갱신).** 검토가 닫혔고(pB ACCEPTABLE, p8 문서 R2 ACCEPTABLE), 공개 후보 `4d7b297`(parent fb6c500, 4파일)이 task 브랜치에 있다(fleet 352행). main.py 단위는 그 tree에서 행을 다시 고정한다 | contract 기준 문단, §3 끝 |
| F7 | Q4의 결과 C→결과 B 순서 누락 | **FIXED.** 두 가지로 처리했다 | contract b C-R1, cases b.3 Q4·Q4S·제외 |
| | | - 선택 읽기를 직렬 `_inventory_pool`(max 1, `:164-165`)에 진행 1개 + 최신 1개 합치기로 고정했다. 비동기 C→B는 생기지 않는다는 근거를 계약에 적고 제외 사유로 남겼다. Qt FIFO는 추론이라고 밝혔고, Q4 실행 순서 단언으로 근거를 남긴다 | |
| | | - 실제로 남는 위험인 **동기로 그려지는 C**(`DIRECTORY_ONLY`·`inspection_error`, `:758-770`) 뒤에 늦은 B가 오는 순서를 Q4S 2행으로 더했다. M8이 최종 상태로 검출된다 | |
| F8 | RO2T1 R8 3행에 대응 조항이 없음 | **FIXED.** C-R9를 더했다: `_render_sessions` 동기 except에 `sqlite3.Error` 추가, 실패 문구는 기존 리터럴. R8 3행 유지 | contract b C-R9 |

## 2. GD 판정 반영

| GD | eval | 처리 |
| --- | --- | --- |
| GD-03 조건 | key 저장 오류도 지워짐을 G2B 기대에 | E3 `VAULT_WRITE_FAILED`(key 저장, `test_privacy_ui.py:233-237` 기법) 30행 추가. C-G3에 code 종류 무관 명시 |
| GD-06 조건 | "시간 허락 시 L=3"을 지금 정함 | L≥3은 미검증이라고 명시했다. 같은 추상 모델로 확인하는 고정 seed 길이 8 사건열 8행(G2S)을 더했다(`case_ids_r2.py`의 seed 101·202·303·404) |
| GD-08 조건 | 결과 영역 수명 | C-O7과 LT 8행. 방식은 GD-08a(권고 LT-B)로 올렸다. QTIMER success guard가 `done` 뒤 두 줄만 감싸므로 두 번째 guard가 필요하다(직접 확인) |
| GD-09 조건 | 정확 일치 + 나머지 Task 규칙, K1×F2 | F5 참고. 변형은 GD-09a로 올렸다 |
| GD-10 변경 | 제품 변경(alert 중 삭제 결과도 결과 영역) | C-O6을 두고 G05를 alert{A0, A1} × 4결과 8행으로 다시 짰다. 재시도 결과 포함은 GD-10a(+4행) |
| GD-11 변경 | S1 | C-O5에 작업 결과 경로 6곳을 넣었다. 동기 거부를 포함해 S1 14행이다. 전원 알림·즉시 안내는 C-O8(LT-08로 불변 고정). 녹음 시작 결과는 `_alert_text`가 지워지지 않는 사실 때문에 GD-11a로 올렸다 |
| GD-13 | AGREE (a), 위치 main.py | 반영(F2 근거 포함) |
| GD-15 조건 | 캐시 key·L11 의미 | C-L에 key `(session_id, tuple(sorted(epochs.items())))`(`desktop.py:88` 선례)를 두고, L11은 0.06, L13 새 행을 더했다. epoch id가 시작·재개마다 새 uuid4라 session_id만 뺀 변이는 동치이므로 M17은 key 비교 제거로 정의했다. busy 중 재개는 GD-15a |
| GD-17 조건 | pool·대기 표시·guard·명시 상세 경쟁 | C-R1(`_inventory_pool`, shutdown 대기 `:1491`), C-R1b(대기 문구), C-R1c(닫기·파괴 guard, QG 2행), C-R1d(명시 상세 우선, Q8 3행). AI 패널 처리는 GD-24·GD-25 |
| GD-19 | 수정 전 재현 | p8이 재현했고(REPRODUCED 10/10) root가 S1로 판정해 GS-P01-OBS1-FIX로 분리했다. b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)·Q6 2행·C-R3·M1·M2·M9를 뺐고, 선행 단위로 참조한다. Q5(실패 상태 정지 클릭)는 `operation()`→`_update_controls()`를 지나므로 작성자 판단으로 함께 뺐다. 이 행·변이의 OBS1-FIX 귀속은 판정 파일에 없어 그 단위 계약과 root가 정한다 |
| GD-21 변경 | 3단위 | contract §3, cases 단위별 절과 목표 문서 3개. 순서는 PRIV-QTIMER-S3 → OBS1-FIX → b → c이고 a는 독립 |
| GD-22 변경 | 필수 29 | 29 = r1 24 + M4·M5·M6·M7·M9다. OBS-1 분리로 M1·M2·M9의 검출 행이 모두 b에서 빠져 GS-P01 필수는 26이다. 셋을 OBS1-FIX 필수로 넘길지는 root가 확인할 사항이다. 새 조항의 검출 변이 12개(b·c)는 GD-22a로 올렸다 |
| 나머지 AGREE | GD-01·02·04·05·07·12·14·16·18·20 | 그대로 반영 |

## 3. 분모 재계산

| 단위 | r1 | r2 | 변화 |
| --- | ---: | ---: | --- |
| a | 238 | 276 | +30 E3, +8 G2S |
| b | 133(RO2T1 94, RO2T2 16, L12 12, C16 11) | 120 | 빠진 것과 더한 것은 아래와 같다 |
| | | | - 빠진 것: R1·R1c 20, Q5 2, Q6 2(OBS-1 경로) |
| | | | - 더한 것: R6-XO 1, Q4S 2, Q8 3, QG 2, Q1S 1, Q9 1, L13 1 |
| c | 36(O1 33, G05 3) | 69 | +2 O1 K1×F2, +8 LT, +9 G05(alert{A0, A1}×4결과 8 + 재시도 4 − r1 3), +14 S1 |
| 합계 | 407 | 465 | +58 |

eval의 추정(약 430행)보다 많다. 원인은 E3 30행·G2S 8행(GD-03·06 조건)과 LT 8행·S1 14행(조사로 드러난 판별 행)이다. 모든 ID는 `work/case_ids_r2.py`가 열거하고, 선언 분모 일치와 중복 0을 assert한다.

## 4. 범위 위험 R1~R9

| # | 처리 |
| --- | --- |
| R1 QTIMER | main.py 단위는 QTIMER 공개 tree에서 행을 다시 고정한다(이동 +3/+7). 새 표시 코드는 failure guard 뒤에 두고, success 결과 영역 비움은 `done` 앞 두 번째 guard 안에 둔다. OBS-7은 QTIMER에 붙이지 않는다 |
| R2 G-P12c | content 패널 private API(`_show_summary` 등) 사용은 G-P12c와 순서를 고정하거나 API를 동결한다(contract §3). OBS-3은 content와 ai_bridge 부분으로 나눴다(§6) |
| R3 G-P16b | 순서 … → OBS1-FIX → b → c → G-P16b → P10 |
| R4 U2 | 공개는 U2 뒤에 하고, U2 tree에서 예외 형·fixture를 다시 확인한다(contract §3) |
| R5 AUDIT 기제 | 삭제·관리 행은 행마다 새 창을 쓰고 감사 READY를 단언한다(cases §1) |
| R6 GS-P04b | privacy.py 순서는 배정 때 고정한다 |
| R7 단위 간 파일 결합 | 경우의 수 문서를 단위별 3개로 나눴다 |
| R8 시험 fixture 범위 | 44.1 kHz source는 새 모듈 안에 지역으로 둔다 |
| R9 시험 비용 | 모듈 60초 이하, 동시 시험 프로세스 2개 이하를 수락 기준에 넣었다. 변이 묶음은 root 승인 HEAVY |
