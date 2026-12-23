OBS1_R2_MAP: DONE

# GS-P01 계약 r4 b.0용 조사: OBS1-FIX r2 기준 RV-01 대응표 다시 쓰기

- **역할:** rcy-claude-p9 세션의 하위 에이전트가 정적으로 조사했다. 시험, pytest, probe, 변이는 실행하지 않았다. Git은 `show`와 `status`만 썼다(읽기).
- **승인 아님:** 이 문서는 계약 작성자(p9) 쪽 조사 자료다. OBS1-FIX의 종결과 RV-01 재해석은 비작성자 검토와 root가 정한다.
- **경로 기준:** 모두 `D:/project/Recoryn/` 기준이다. 아래 약칭을 쓴다(sha256 앞 8자리, 09:38 KST에 다시 확인).

| 약칭 | 파일 | sha256 |
|---|---|---|
| CS2 | `build/gs-p01-obs1-fix/r2/case-space.md`(후보 `docs/testing/gs-p01-obs1-cases.md`와 같은 bytes) | `438d02d5` |
| RS2 | `build/gs-p01-obs1-fix/r2/response.md` | `c0aed7bc` |
| RP2 | `build/gs-p01-obs1-fix/r2/report.md` | `c1cb973e` |
| TS2 | `build/gs-p01-obs1-fix/r2/candidate/tests/ui/test_operation_busy_ui.py` | `9fef4fc3` |
| MS2 | `build/gs-p01-obs1-fix/r2/runs/mutation-summary.json` | `149a7f6c` |
| MU2 | `build/gs-p01-obs1-fix/r2/work/mutants.py` | `29fd3792` |
| PY2 | `build/gs-p01-obs1-fix/r2/candidate/src/recoryn/ui/main.py` | `91d9ee8f` |
| CS1 | `build/gs-p01-obs1-fix/case-space.md`(OBS1-FIX r1) | `72ce1eb3` |
| MU1 | `build/gs-p01-obs1-fix/work/mutants.py`(r1) | `f4a324b3` |
| PY1 | `build/gs-p01-obs1-fix/candidate/src/recoryn/ui/main.py`(r1) | `a738307c` |
| PA1 | `build/gs-p01-obs1-fix/review-pa-r1/report.md`(비작성자 검토 R1) | `8b2d7229` |
| C3 | `build/gs-p01-contract/r3/contract.md` | `07015d90` |
| K3 | `build/gs-p01-contract/r3/cases.md` | `5ba43021` |
| CD1 | `build/gs-p01-contract/cases-draft.md`(GS-P01 r1) | `9db1d73a` |
| RM1 | `build/gs-p01-contract/research/readmodel.md`(GS-P01 r1 조사) | `83c093c3` |
| DR2 | `build/gs-p01-contract/decisions-r2.json` | `cc12dc1f` |
| PB | `build/gs-p01-contract/r3-review-pb/report.md` | `6742f4d5` |
| PBM | `build/gs-p01-contract/r3-review-pb/obs1-map.md` | `70556850` |

## 요약

1. **r2 사례는 23행이다**(r1은 10행). OB 10행, RM 13행이고(CS2:95, :106~122), 변이는 X1~X12의 12개다(CS2:163~176). 바뀐 점은 다음과 같다.
   - 새 행: OB-05a·05b(r1 OB-05를 writer 분기로 나눔), OB-08, OB-09, RM-04, RM-05
   - RM-02: 이름과 기대가 반대로 바뀌었고 5행으로 펼쳐졌다
   - RM-03: 5행으로 펼쳐졌다
   - 변이 X3의 뜻이 좁아졌고, X6은 r1과 반대 뜻이 됐다. X9~X12는 새로 생겼다
2. **GS-P01 r1 항목 대응**(판정 기준은 §2 첫머리). r2 대응표 원문(RS2:39)과 같다. 다만 r3와는 Q5가 다르다. r3는 Q5에 OB-01을 넣었고 P는 대응이 없었다.

   | 항목 | r2 대응 | 판정 |
   |---|---|---|
   | M1 | 변이 X7 | **부분**. X7 하나는 예외 X1·X2만 검출한다. X7과 X9~X11을 합쳐야 ENDED·STOPPING 축이 완전하다 |
   | M2 | X4·X5 | **완전** |
   | M9 | X1·X2 | **완전**(정의 기준). X8은 보조 |
   | Q5 | A는 OB-05a·05b, P는 OB-09 | **완전**. "닫기 가능"은 치유한 뒤에만 성립한다 |
   | Q6 | OB-01·OB-02 | **완전**(BASE 판별 기준). 이 행으로 잡히는 변이는 0이다 |
   | R1 15행 | A는 RM-01, P는 RM-05(접힘), E는 RM-02a~e | **완전** |
   | R1c | 명시 대응 없음 | **부분**(추론으로만 덮인다) |

3. **r3의 "덮지 않는 부분" 셋**
   - Q5-P: r2에서 **덮인다**(OB-09·RM-05·X12)
   - R1 예외 종류 축: r2에서 **덮인다**(RM-02a~e·RM-03a~e, X9~X11)
   - R1c 다른 호출처 5곳: **여전히 덮이지 않는다**
4. **root 판정 문구 "Q5/Q6->OB-01/OB-02/OB-05"**
   - 읽는 방법은 세 가지다: r3 분할, r2 분할, 합집합 읽기.
   - r2 분할을 권고한다. 근거는 r2 작성자(RS2:39), pA 검토 R1(PA1:61), r1 사례 표의 BASE 열 "Q6-STOP/Q6-CLOSE"(CS1:58~59)가 모두 같은 쪽을 가리킨다는 점이다.
   - 다만 OB-09와 OB-05a·05b는 판정 문구에 없으므로 root 확인이 필요하다.
5. **GS-P01b D=E 영향 [추론]**
   - r2에서는 ENDED인 모든 `_update_controls`가 GUI thread에서 `get_session`을 1회 읽는다(PY2:510~516). `_session_selected`는 선택 읽기보다 **먼저** 이 갱신을 부른다(PY2:784 → :801).
   - T1 D=E 11행 가운데 R2×E 5행은 주입 방식에 따라 `_update_controls` 읽기가 같이 실패할 수 있다.
     - 1회성 전역 주입이면 실패를 `_recording_live`가 먼저 소비한다. 그러면 행 기대가 깨진다.
   - R7×E 6행은 같이 실패하지 않는다(chunks 주입, `_tick`은 `_update_controls`를 부르지 않음).
   - T2 Q1-E·Q2-E(실제 손상)에서는 읽기가 반드시 실패해 컨트롤이 "알 수 없음"이 된다.

## 1. r2 사례·변이 표와 r1 대비 변화

### 1.1 사례 행(CS2 사례 표 :106~122, 23행)

r2의 표기 규칙(CS2:102~104)은 두 가지다.
- **LIVE_OR_UNKNOWN:** 정지·일시정지 활성, 시작·장치 비활성
- **IDLE:** 그 반대

| r2 행 | ID | 진입 E / 결함 F / 시작 M | r2 손 기대 요지 | BASE / r1 예상 | r1 대응(CS1 행) | 변화 |
|---|---|---|---|---|---|---|
| :108 | OB-01 STOP-TRANSIENT | stop / transient / ACTIVE | 정지 완료. ENDED, DB FINALIZED, IDLE | BASE FAIL, r1 PASS | :58 OB-01 | 입력·기대는 같다. r1의 BASE 관측 열 "(Q6-STOP)"이 "BASE FAIL, r1 PASS"로 바뀌었다. Q6 표기는 :94로 옮겨졌다 |
| :109 | OB-02 CLOSE-TRANSIENT | close / transient / ACTIVE | 닫기 완료, DB FINALIZED | BASE FAIL, r1 PASS | :59 OB-02 | 같다. "(Q6-CLOSE)"는 :94로 옮겨졌다 |
| :110 | OB-03 SUSPEND-TRANSIENT | suspend / transient / ACTIVE | PAUSED, accepting False | BASE FAIL, r1 PASS | :60 | 같다 |
| :111 | OB-04 CLOSE-RESIDUE-HEAL | close / persistent / ENDED | 잔여 동안 닫기 busy False, 치유 뒤 닫기 완료 | BASE FAIL, r1 PASS | :61 | 입력은 같다. 다만 ENDED가 이제 읽기를 하므로 변이 X7의 검출 단언이 바뀌었다. r1 `:305`(조용한 닫기 실패)에서 r2 TS2:372(닫기 직접 예외)가 됐다(MS2 X7, PBM:57) |
| :112 | **OB-05a** STOP-RESIDUE-HEAL-W0 | stop / persistent / ACTIVE→STOPPING, W0 | storage_failed False, LIVE_OR_UNKNOWN. 치유 뒤 **첫** 닫기 완료, FINALIZED | BASE FAIL, r1 PASS(W0 강제 시) | :62 OB-05 | **새 행.** OB-05를 writer 분기로 나눴다(RV1-02, CS2:17) |
| :113 | **OB-05b** STOP-RESIDUE-HEAL-W1 | 같음, W1 | storage_failed True. 첫 닫기는 실패하고 DB INTERRUPTED가 된다. 두 번째 닫기는 완료된다 | BASE FAIL, r1 PASS(분기 강제 시) | :62 OB-05 | **새 행**(같은 분할) |
| :114 | OB-06 DIRECT-PRESTART | direct / prestart | (a)·(b) 예외 전파, busy False | BASE FAIL, r1 PASS | :63 | 같다 |
| :115 | OB-07 DIRECT-REFRESH-RAISES | direct / refresh | 예외는 전파되지만 Task는 완료된다 | BASE FAIL, r1 PASS | :64 | 같다 |
| :116 | **OB-08** DEFERRED-STOP | stop ×2 / DEFERRED / ACTIVE→ENDED, D=PAUSED | 첫 정지 뒤 LIVE_OR_UNKNOWN, 확정 버튼 비활성. 두 번째 정지 뒤 FINALIZED, IDLE | **BASE PASS, r1 FAIL** | 없음 | **새 행**(RV1-01, CS2:16). 회귀 방지 행이다(CS2:38) |
| :117 | **OB-09** PAUSE-RESIDUE-STOP-HEAL | stop / persistent / PAUSED→STOPPING | busy False, STOPPING, LIVE_OR_UNKNOWN. 치유 뒤 첫 닫기 완료, FINALIZED | BASE FAIL, r1 PASS | 없음 | **새 행**(RV1-05, CS2:20). Q5-P 대응이다 |
| :118 | RM-01 MEMORY-ACTIVE | `_update_controls` 직접 / 읽기 항상 실패(X1) / ACTIVE | 예외 0, GUI 호출 0, LIVE_OR_UNKNOWN | BASE FAIL, r1 PASS | :65 | 같다 |
| :119 | **RM-02a~e** ENDED-READ-FAILS-{X1,X2,X3,X6,X7} | 같음 / 해당 예외 / ENDED | 예외 0, 호출 **1**, LIVE_OR_UNKNOWN | BASE FAIL, **r1 FAIL** | :66 RM-02 MEMORY-ENDED(호출 0, IDLE) | **이름과 뜻이 바뀌었다.** r1의 "ENDED는 메모리로 비활성"이 "ENDED는 읽고, 실패하면 알 수 없음"으로 뒤집혔다. 예외 5종으로 펼쳐 5행이 됐다(RV1-01·RV1-03, RS2:14·:29) |
| :120 | **RM-03a~e** STOPPING-READ-FAILS-{X1,X2,X3,X6,X7} | 같음 / 해당 예외 / STOPPING | 예외 0, 호출 1, LIVE_OR_UNKNOWN | BASE FAIL, r1 PASS | :67 RM-03 UNKNOWN(DHU만) | 예외 5종으로 펼쳐 5행이 됐다(RV1-03) |
| :121 | **RM-04** ENDED-FINALIZED | 같음 / 읽기 성공 / ENDED, D=FINALIZED | 예외 0, 호출 1, IDLE | **BASE PASS**, r1 FAIL | 없음 | **새 행**(RV1-01). 회귀 방지 행이다 |
| :122 | **RM-05** MEMORY-PAUSED | 같음 / 항상 실패(X1) / PAUSED | 예외 0, 호출 0, LIVE_OR_UNKNOWN | BASE FAIL, r1 PASS | 없음 | **새 행**(RV1-05) |

- **집계:** r2는 OB 10(01·02·03·04·05a·05b·06·07·08·09)과 RM 13(01, 02a~e, 03a~e, 04, 05)으로 23행이다(CS2:95, :124, TS2:554~565·:583~589). r1은 10행이었다(CS1:48).
- **X 접미사**(CS2:125, TS2:42~48):
  - a = X1 `ValidationError(DHU)`
  - b = X2 `StateConflict("Session has a deletion intent")`
  - c = X3 `KeyError`
  - d = X6 `OSError`
  - e = X7 `sqlite3.Error`(시험은 `sqlite3.OperationalError`)

### 1.2 변이(CS2 변이 표 :163~176, 결과는 CS2:211~220과 RP2:35~43, MS2)

| ID | r2 정의(CS2 행) | r1 정의(CS1 행) | 변화 | r2 KILLED 행(TS2 단언 줄, MS2) |
|---|---|---|---|---|
| X1 | Task 생성 실패 except에서 busy 복구 제거(:165) | 같음(:96) | 없음(치환 문자열 같음, MU1:10~15·MU2 X1) | OB-06(:475) |
| X2 | 연결·시작 실패 except에서 복구·`_tasks` 정리 제거(:166) | 같음(:97) | 없음 | OB-06(:475) |
| X3 | 메모리 판단(STARTING·ACTIVE·PAUSED)을 건너뛰고 항상 읽음(:167) | 메모리 판단(STARTING·ACTIVE·PAUSED, **ENDED**)을 건너뜀(:98) | **뜻이 좁아졌다.** ENDED가 메모리 집합에서 빠졌다. 목표도 RM-01·RM-02에서 RM-01·RM-05로 바뀌었다 | RM-01·RM-05(:621 호출 수) |
| X4 | 정지를 `live is True`일 때만 켬(:168) | 같음(:99) | 정의는 같다. 목표 행이 늘었다 | OB-05a·05b(:412), OB-09(:545), RM-02a~e·RM-03a~e(:622) |
| X5 | 알 수 없음을 비활성으로 취급(:169) | 같음(:100) | 같음 | X4와 같다 |
| X6 | **ENDED를 메모리상 무조건 비활성으로 봄(r1 형태)**(:170) | **ENDED를 메모리 판단에서 빼서 DB 읽기로 보냄**(:101) | **뜻이 반대다.** r1 X6은 r2의 수정 방향 자체다(CS2:161). 치환으로 보면 r1은 `if mode == "ENDED": return False`를 지우고(MU1:33~35), r2는 같은 줄을 더한다(MU2 X6) | OB-08(:523), RM-02a~e·RM-04(:621) |
| X7 | read model이 ValueError 계열을 잡지 않음(:171) | read model이 ValueError 계열(DHU)을 잡지 않음(:102) | 치환이 같다(except 튜플에서 `ValueError` 제거, MU1:36~38·MU2 X7). 목표 행이 늘었다 | OB-04(:372), OB-05a·05b(:412), OB-09(:545), RM-02a·b·RM-03a·b(:620) |
| X8 | `_update_controls()`를 Task 생성 앞(BASE 위치)으로 되돌림(:172) | 같음(:103) | 없음 | OB-07(:493) |
| X9 | except에서 KeyError 제거(:173) | 없음 | **새 변이**(pA 보조 변이 SURVIVED → 정식) | RM-02c·RM-03c(:620) |
| X10 | except에서 OSError 제거(:174) | 없음 | **새 변이** | RM-02d·RM-03d(:620) |
| X11 | except에서 sqlite3.Error 제거(:175) | 없음 | **새 변이** | RM-02e·RM-03e(:620) |
| X12 | 메모리 집합에서 PAUSED 제거(:176) | 없음 | **새 변이**(RV1-05) | RM-05(:621) |

- **집계:** 12/12 KILLED다. 목표 밖 실패 0, 수집 오류 0(CS2:211, RP2:35, MS2 각 항목 `extra`·`errors`가 빈 배열). r1은 8/8이었다(CS1:149).
- **MS2 관찰:** OB-01·OB-02·OB-03은 어떤 변이의 `failed`에도 없다. 곧 Q6 대응 행은 r2에서도 변이를 잡지 않는다. r1에서도 마찬가지였다(CS1:140~147, PA1:60).

### 1.3 그 밖에 r1 대비 바뀐 점

- **R2 규칙**(CS2:29~36, RS2:11, PY2:499~517): 메모리로 판단하는 모드는 STARTING·ACTIVE·PAUSED뿐이다. ENDED는 STOPPING처럼 저장소를 읽는다. r1은 `if mode == "ENDED": return False`였다(PY1:511~512, `diff PY1 PY2`).
- **R4 결정성**(CS2:38): "모든 행 BASE FAIL"(CS1:20)에서 "회귀 방지 행 OB-08·RM-04는 BASE PASS·r1 FAIL"로 바뀌었다.
- **X 이름 충돌**(CS2:69·:125 대 :163~176):
  - 예외 종류에 GS-P01 R1의 X 이름(X1·X2·X3·X6·X7)을 쓰고, 변이에도 X1~X12를 쓴다.
  - 그래서 r2에서 "X7"은 둘 중 하나다. sqlite3.Error 종류(RM-02e·03e)이거나, 변이 X7(ValueError 미처리)이다. 같은 지적이 PB:64와 PBM:91~95에 있다.
- **인용 행 이동:** r3가 인용한 r1 행(CS1 58~67·96~103·140~147)은 r2에서 각각 CS2 106~122·163~176·211~220에 있다. r3의 "결정적 :322 / 비결정 :326" 구분(C3:196)은 r2가 분기를 강제하면서(CS2:137~141) 더 이상 맞지 않는다(PBM:35).

## 2. GS-P01 r1 항목 → r2 대응과 판정

**r2 원문 인용.**
- RS2:39: "**RV-01 대응표:** Q5 {A, P} → OB-05a·05b(A의 두 분기)·OB-09(P), Q6 → OB-01·02, M1 → X7, M2 → X4·X5, M9 → X1·X2"
- RS2:31: "GS-P01 R1 15행의 접힘을 문서 §3에 적었다: A → RM-01, P → RM-05(둘 다 읽기 0이라 X 축이 접힘), E → RM-02a~e. 추가로 STOPPING → RM-03a~e"
- CS2:92~94: "Q5 D ∈ {A, P} → OB-05a·OB-05b(A의 두 writer 분기)와 OB-09(P) / Q6 {stop, close} → OB-01·OB-02"
- RP2:87~92: 같은 대응이고, "root 대응표(GD-22 추적)에 반영을 요청한다"고 적었다.

**판정 기준.**
- **완전:** GS-P01 항목의 입력 분할(D·진입·예외 종류)과 기대가 r2 행·변이에 모두 있다. 그리고 그 행이 r2 실행에서 변이를 결정적으로 잡거나, BASE를 판별한다.
- **부분:** 일부 축이나 일부 뜻만 대응한다.
- **없음:** 대응하는 행·변이가 없다.

| GS-P01 항목(원문) | r2 대응(CS2 행) | r2 변이 결과 근거 | 판정 | 근거 |
|---|---|---|---|---|
| **M1** `_update_controls` guard 제거. 검출 "RO2T1 R1, Q6"(CD1:250) 또는 "T1 R1, Q1(E)"(RM1:316) | 변이 X7(:171). 보조 X9·X10·X11(:173~175) | X7: OB-04 :372, OB-05a·05b :412, OB-09 :545, RM-02a·b·03a·b :620(MS2, CS2:216). X9~X11: RM-02c~e·03c~e :620(CS2:218) | **부분**(X7 단독) | X7은 except에서 `ValueError`만 뺀다(MU2 X7). 그래서 예외 X1·X2 행만 실패한다. M1(guard 전체 제거)에 해당하는 것은 X7·X9·X10·X11을 합한 것이고, 그러면 ENDED·STOPPING의 예외 5종을 모두 덮는다. D=A·P는 r2에서 읽기 자체가 0이라 guard가 걸리지 않는다(PY2:511~512). 그 자리는 호출 수 0 단언(RM-01·05, TS2:621)과 변이 X3·X12가 대신한다. PB:75와 PBM:105~107(O4)도 같은 지적이다 |
| **M2** 조회 실패 시 정지까지 비활성. 검출 "R1(A·P), Q5"(CD1:251) | 변이 X4(:168)·X5(:169) | OB-05a·05b :412(A 출발), OB-09 :545(P 출발), RM-02a~e·RM-03a~e :622(MS2, CS2:214) | **완전** | X4는 M2와 같은 결함이다. X5는 여기에 fail-closed 위반을 더한다. r1에는 P 쪽 검출이 없었는데 r2에서 OB-09가 생겼다(PBM:58). 다만 r2에서 "알 수 없음"은 메모리 A·P에서는 생기지 않는다. 정지가 실패해 STOPPING이 된 뒤, 또는 ENDED에서 생긴다(CS2:30~35) |
| **M9** operation 시작 예외 때 busy 복구 누락. 검출 Q6(RM1:324) | 변이 X1(:165)·X2(:166) | OB-06 :475(MS2, CS2:212) | **완전**(정의 기준) | 정의와 뜻이 같다. 다만 GS-P01이 M9 검출에 쓰려던 Q6 경로(시작부 `_update_controls` 예외)는 r2에서 복구 코드가 아니라 호출 순서로 막힌다(PY2:496~497). 그 경로에 맞는 변이는 X8(OB-07 :493)이다(PB:75, PBM:101~104 O3). 보조로 넣을지는 root가 정한다 |
| **Q5** D=A: 실패 상태에서 정지 클릭 → dispatch·busy 해제·닫기 가능(CD1:165) | OB-05a(:112)·OB-05b(:113) | BASE에서 busy 고착 대기 실패(CS2:204). r2에서 X4·X5·X7을 :412로 검출 | **완전**(조건 있음) | 정지 클릭 뒤 busy False, 소스 해제, STOPPING, LIVE_OR_UNKNOWN을 확인한다(TS2:407~412). 단 "닫기 가능"은 잔여를 지운 뒤에만 성립한다. W0은 첫 닫기에서(TS2:425~428), W1은 첫 닫기 실패·INTERRUPTED(TS2:440~443) 뒤 두 번째 닫기에서(TS2:445~447) 완료된다. 잔여가 남아 있는 동안 닫기 실패는 범위 밖이고(CS2:53), 그때도 busy는 남지 않는다(OB-04 :111). r3의 조건 없는 "닫기 가능"(C3:184)과 다르다(PBM:60 덧붙임) |
| **Q5** D=P | OB-09(:117). 보조 RM-05(:122)·X12(:176) | BASE FAIL(CS2:204). X4·X5·X7을 :545로 검출. X12는 RM-05 :621 | **완전**(r2 신규) | PAUSED에서 잔여를 만든 뒤 정지하면 busy False, STOPPING, LIVE_OR_UNKNOWN이 된다. 치유 뒤 첫 닫기에서 FINALIZED가 된다(TS2:534~552). PAUSED에서는 writer 분기가 생기지 않는다(CS2:79) |
| **Q6** stop: operation 시작 1회 실패 → busy 고착 0 → 다음 조작 정상. "수정 전 기준본에서 먼저 실행"(CD1:166) | OB-01(:108) | BASE FAIL(busy 고착, CS2:204). 이 행으로 잡히는 변이는 0(MS2) | **완전**(BASE 판별 기준) | 입력(transient 1회 DHU, `once_in_operation`, TS2:136~141·:328)과 기대(ENDED·FINALIZED·IDLE, TS2:330~335)는 r1과 같다. 수정본에서는 ACTIVE를 메모리로 판단하므로 주입이 발화하지 않을 수 있다. r2는 이를 단언하지 않는다(CS2:133). 그래서 변이 검출은 M1·M2·M9 행이 맡는다(PA1:60) |
| **Q6** close | OB-02(:109) | BASE FAIL(DHU 직접 전파, CS2:205). 변이 0(MS2) | **완전**(BASE 판별 기준) | 위와 같다(TS2:338~346) |
| **R1** 15행: 예외 {X1,X2,X3,X6,X7} × D {A,P,E}, `_update_controls` 선택 slot 경로(CD1:126) | A 5행 → RM-01(:118), P 5행 → RM-05(:122), E 5행 → RM-02a~e(:119). 추가로 STOPPING × 5 → RM-03a~e(:120)(CS2:87~91) | RM-01·05: X3·X12가 :621(호출 수)로 검출. RM-02a~e: X4·X5 :622, X6 :621, X7(a·b)·X9(c)·X10(d)·X11(e) :620 | **완전** | E 5행은 1:1로 대응한다. A·P 10행은 2행으로 접힌다. 접힘의 근거는 읽기 0을 직접 단언한다는 점이다(TS2:584·:588 expected_reads 0). 진입 경로는 다르다. GS-P01은 선택 slot(fb6c500 `:755`)이고 RM은 `_update_controls` 직접 호출이다(CS2:118). r2의 `_session_selected`(PY2:784)는 같은 함수를 부르고 RM이 예외 0을 단언하므로(TS2:620) 같은 결과라고 [추론]한다. GS-P01 r1의 A·P 기대(정지 활성·녹음 비활성, CD1:152)는 r2의 LIVE_OR_UNKNOWN과 같다 |
| **R1c** 다른 호출처 5곳: fb6c500 `:460`·`:469`·`:479`·`:737`·`:1185`, X1 × A(CD1:127·:141) | **명시 대응 없음.** r2 대응 위치는 PY2 `:497`(operation, Task 시작 뒤로 옮김), `:473`(success), `:485`(failure), `:766`(`_render_sessions`), `:1214`(`_pending_selected`)다 | — | **부분** | CS2·RS2·RP2 어디에도 R1c와 "호출처" 언급이 없다(전문 확인, PBM:69 C3와 같음). D=A에서는 `_recording_live`가 어느 호출처에서든 읽지 않으므로(PY2:511~512) 결과는 RM-01과 같다. 다만 이 접힘은 [추론]이다. 행이 지나는지는 호출처마다 다르다. `:497`은 OB-07(다른 원인의 갱신 예외), `:473`·`:485`는 OB-01~05b·08·09의 정지·닫기 흐름이 지난다. `:766`·`:1214`를 지나는 r2 행은 없다 |

## 3. r3 "대응이 덮지 않는 부분"(C3:188~192)의 r2 상태

| r3 기록 | r2 근거 | 판정 | 설명 |
|---|---|---|---|
| Q5-P(C3:189: "PAUSED에서 시작하는 정지 행이 없다") | OB-09(CS2:117), RM-05(:122), X12(:176), 대응 :93, RS2:37~39 | **덮인다** | PAUSED에서 시작하는 정지 행이 생겼다. X4·X5·X7이 :545로, X12가 RM-05 :621로 검출된다(MS2). 조건은 Q5-A와 같다. 닫기는 치유 뒤에 완료된다 |
| R1 예외 종류 축(C3:190: "주입은 DHU만 … 행으로 고정돼 있지 않다") | RM-02a~e(:119)·RM-03a~e(:120), X 축 :69, 접힘 :87~91, X9~X11(:173~175), RS2:29~31 | **덮인다**(ENDED·STOPPING). A·P는 읽기 0으로 접힘 | pA가 SURVIVED로 보고한 보조 변이 3개(PA1:50·:147)가 r2에서 X9~X11로 정식화됐고 모두 KILLED다(CS2:218). GS-P01 X4(다른 ValidationError)와 X5(Content 오류)는 원래 R1 축에 없었다(CD1:126). r2는 그 제외 근거를 적었다(CS2:150) |
| R1c 다른 호출처 5곳(C3:191: "OB-07은 `operation()` 안 갱신만 다룬다") | r2 문서에 대응 없음. OB-07 정의는 r1과 같다(CS2:115, CS1:64) | **덮이지 않는다**(명시 기준) | §2의 R1c 행과 같다. 덮인다고 볼 길은 하나다. "D=A는 호출처와 무관하게 읽기 0이라 RM-01로 접힌다"는 추론을 r4에 적고 root가 수락하는 것이다. 아니면 OBS1-FIX 공개판 검토 때 행 추가를 요청한다 |

**결론:** r3 b.0의 "덮지 않는 부분 3가지"는 r2 기준으로 1가지(R1c)만 남는다. 같은 결론이 PB:63과 PBM:67~69에 있다.

## 4. root 판정 문구 "Q5/Q6->OB-01/OB-02/OB-05" 읽기

**원문**(DR2:12): "accept the mapping to GS-P01-OBS1-FIX: M1->X7, M2->X4/X5, M9->X1/X2, Q5/Q6->OB-01/OB-02/OB-05; track the GD-22 mandatory set as GS-P01 26 + MG10 + MG11 = 28 in GS-P01 and 3 mapped to OBS1-FIX"

| 선택지 | Q5 | Q6 | r2 ID로 옮기면 | 근거 | 문제 |
|---|---|---|---|---|---|
| **(가) r3 분할** | OB-01 + OB-05(A만) | OB-01·OB-02 | Q5 → OB-01·OB-05a·OB-05b(+P는 없음), Q6 → OB-01·OB-02 | C3:184~185 | OB-01은 일회성 주입이라 Q5의 "실패 상태"(T2 실제 손상 상태열, CD1:157·:165)와 다르다. r1 BASE 열도 OB-01을 "Q6-STOP"이라 적었다(CS1:58). P 대응이 없으므로 r2의 OB-09를 따로 넣어야 한다 |
| **(나) r2 분할** | OB-05a·OB-05b(A)·OB-09(P) | OB-01·OB-02 | 그대로 | RS2:39, RP2:87~89, CS2:92~94. pA 검토 R1의 Q5 → OB-05(A만)(PA1:61). r1 BASE 열 "(Q6-STOP)"·"(Q6-CLOSE)"(CS1:58~59) | 판정 문구에 OB-09가 없다. "OB-05"가 OB-05a·05b 둘을 뜻한다는 해석이 필요하다 |
| **(다) 합집합 읽기** | {Q5, Q6} → {OB-01, OB-02, OB-05} 묶음 | (같은 묶음) | {OB-01, OB-02, OB-05a, OB-05b}, OB-09는 따로 | 문구를 글자 그대로 읽은 것(PBM:87 U2) | 항목별 추적이 안 된다. Q5-P가 묶음 밖에 남는다 |

**권고:** (나). 이유는 다음 세 가지다.
- 대응의 뜻이 맞는다. Q5는 지속 실패이고, Q6은 일회성 시작부 실패다.
- 서로 다른 세 출처가 같은 분할을 쓴다. r2 작성자(RS2:39), 비작성자 검토(PA1:61), r1 사례 문서(CS1:58~59)다.
- r3의 OB-01 ∈ Q5는 판정 문구를 풀어 쓰면서 r3가 고른 해석이다(PB:62).

**root 확인이 필요한 점**
1. **Q5·Q6 분할:** (가)·(나)·(다) 중 무엇을 RV-01의 뜻으로 볼지
2. **OB-09 추가:** Q5-P 대응으로 OB-09(보조 RM-05·X12)를 RV-01 대응에 넣는지. 판정 문구에는 없다
3. **OB-05 분할:** 판정의 "OB-05"를 OB-05a·OB-05b 두 행으로 읽는지
4. **M1 추적:** 변이 X7 하나인지, X7에 X9~X11을 보조로 더하는지. 추적 수 "OBS1-FIX 대응 3"(GD-22, C3:187)은 어느 쪽이든 3으로 둘 수 있다(PB:75)
5. **M9 추적:** X1·X2만인지, X8을 보조로 더하는지(PB:75)
6. **R1 15행 접힘 수락:** A → RM-01, P → RM-05, E → RM-02a~e를 GS-P01 R1 행의 추적으로 기록하는지. 판정 RV-01은 변이와 Q5·Q6만 적었고 R1 행은 적지 않았다(DR2:12, C3:174)
7. **R1c 처리:** 추론 접힘을 기록하는지, OBS1-FIX 공개판 검토에 행 추가를 요청하는지, "덮지 않음"으로 두는지(§3)
8. **이름 판 표기:** 대응표에서 "변이 X7"과 "예외 X7"을 구분하는지. r2 X6·X3의 뜻 변화(§1.2)도 표기하는지
9. **고정 시점:** r2는 REVIEW_READY이고 비작성자 재검토 전이다(CS2:3, RP2:1·:9). 그래서 위 행 번호와 ID는 공개판에서 다시 고정한다(C3:197, PB:61 권고)

## 5. GS-P01b D=E 행에 대한 영향(정적, 모두 [추론])

### 5.1 r2 코드 사실(PY2)

- **`_recording_live`(:499~517)**
  - `recorder.session_id`가 없으면 False이고 읽지 않는다(:507~509).
  - mode가 STARTING·ACTIVE·PAUSED이면 True이고 읽지 않는다(:510~512).
  - 그 밖(ENDED·STOPPING·START_FAILED)은 **호출한 thread에서** `self.library.get_session(session_id)`를 1회 읽는다(:514).
  - KeyError·ValueError·OSError·sqlite3.Error이면 None이다(:515~516).
- **`_update_controls`(:519~531)는 `_recording_live`를 1회 부르고, 그 결과로 다음을 정한다.**
  - None(알 수 없음) → 정지·일시정지 활성, 시작·장치 비활성(:521~527)
- **비교 판본**
  - r1: ENDED에서 읽지 않았다(PY1:511~512)
  - BASE: session_id가 있으면 늘 읽고 예외를 그대로 냈다(CS2:24)
- **`_update_controls` 호출처**(:412·:473·:485·:497·:766·:784·:1214)
  - `_session_selected`는 선택 읽기 try(:800~803, `get_session` :801)보다 **먼저** `_update_controls()`(:784)를 부른다.
- **`_tick`(:1440~1484)**
  - `_update_controls`를 부르지 않는다(CS2:55와 같음).
  - `chunks`는 :1465에서 읽는다.
- **정지 성공 뒤 흐름:** done(:615~623) → `refresh_sessions`(:623) → `_render_sessions`(:643) → `_session_selected`(:765)와 `_update_controls`(:766). 이 흐름이 ENDED에서 GUI thread 읽기를 1회 이상 만든다.

### 5.2 해당 행 열거

| 가족 | D=E 행 | 근거 |
|---|---|---|
| T1 R2 선택 `get_session` | 예외 X1·X2·X3·X6·X7 × E = **5** | CD1:128, K3:100 |
| T1 R7 `_tick` `chunks` | X1·X2·X3·X4·X6·X7 × E = **6** | CD1:133 |
| T1 R6 `_tick` `ai_bridge.tick` | 없음(D ∈ {N, A}) | CD1:132 |
| T1 R9 `pause_resume` | 없음(D ∈ {A, P}) | CD1:135 |
| T1 R1 | b에서 뺐다(OBS1-FIX로 귀속) | C3:174 |
| (참고) T2 실제 손상 | Q1-E, Q2-E, Q3-E = 3 | CD1:161~163 |

T1 D=E는 모두 11행이다.

### 5.3 판정

| 행 | `_update_controls` 읽기가 같이 실패하는가 | 결과와 근거 |
|---|---|---|
| **R2×E(5행)** | **주입 방식에 따라 그렇다** | GS-P01b C-R1은 선택 읽기를 `_inventory_pool` worker로 옮긴다(C3:215). 하지만 `_update_controls`는 GUI thread에 남는 읽기 G1이다(C3:216). 그리고 선택 slot이 선택 읽기보다 먼저 이것을 부른다(PY2:784). 주입 방식별로 다음과 같다 |
| | (a) 호출 지점(worker 선택 읽기 함수) 또는 worker thread로 한정 | 같이 실패하지 않는다. 컨트롤은 IDLE이다(DB FINALIZED). C3:85의 "한 호출 지점에 넣은" 주입을 문자 그대로 구현한 경우다 |
| | (b) `Library.get_session` 전체에 항상 실패 | 같이 실패한다. `_recording_live`가 None이 되어 LIVE_OR_UNKNOWN(정지·일시정지 활성, 시작·장치 비활성)이 된다. 예외는 잡히므로 slot 밖 예외는 0이다. details 기대(C-R2 안전 문구)는 영향받지 않는다. r1 tree에서는 IDLE이다 |
| | (c) `Library.get_session` 전체에 **1회** 실패 | **행 기대가 깨질 수 있다.** GUI의 동기 읽기(:784→:514)가 worker 선택 읽기보다 먼저 1회 실패를 소비한다. 그러면 선택 읽기는 성공해 정상 상세가 나오고, 안전 문구 기대는 FAIL한다. 제품 결함이 아니라 시험 설계 결함이다. r1 tree에서는 ENDED 읽기가 0이라 이 문제가 없었다 |
| | (d) 보조 확인 "주입 지점이 1회 이상 호출"(C3:85)을 메서드 전체 호출 수로 셈 | `_recording_live`의 GUI 읽기만으로 충족된다. 그래서 선택 읽기 주입이 공허하게 통과할 위험이 있다 |
| | (e) session id로 거르는 경우 | 선택한 세션이 recorder 세션과 같으면 (b)·(c)와 같다. 다르면 영향이 없다. r3는 E 행의 선택 대상을 정하지 않았다(K3:100, CD1:128) |
| **R7×E(6행)** | **아니다** | `_tick`은 `_update_controls`를 부르지 않는다(PY2:1440~1484). `_update_controls`·`_recording_live`는 `chunks`를 읽지 않는다(PY2:499~531). chunks 주입은 `get_session`과 무관하다. 행을 준비하는 정지 단계의 ENDED 읽기는 주입 전이라 성공한다 |
| (참고) T2 **Q1-E·Q2-E** | **그렇다(실제 손상이라 피할 수 없음)** | 실제 `.tmp-` 잔여는 `get_session`을 DHU로 실패시킨다(CS2:24·:134). r2에서 ENDED의 `_update_controls`가 그 잔여 때문에 실패하는 것은 OB-04의 X7 검출(TS2:372)로 확인된다. 그래서 컨트롤은 LIVE_OR_UNKNOWN이다. r1 tree에서는 IDLE이었고, BASE에서는 예외가 전파됐다(OBS-1). 또 RM1:316이 M1의 검출 행으로 적은 "Q1(E)"는 r2 tree에서 다시 OBS1-FIX의 except를 지난다. 그래서 GS-P01b Q1-E가 OBS1-FIX 변이 X7 같은 결함을 보조로 잡을 수 있다 |
| (참고) T2 Q3-E | 손상을 지운 뒤에는 아니다 | 새로고침 뒤 읽기가 성공하고 FINALIZED이므로 IDLE이다 |
| (참고) Q9(D=A, 선택 읽기 보류 중 정지, K3:121) | 보류 방식에 따라 막힐 수 있다 | 정지 성공 뒤 ENDED 흐름(5.1 마지막 항)이 GUI thread에서 `get_session`을 부른다. barrier를 `Library.get_session` 전체에 걸면 GUI thread가 barrier에서 멈출 수 있다. 같은 문제가 STOPPING 시점의 `:497` 읽기에서도 생길 수 있지만, 그 읽기는 r1에도 있었다 |
| (참고) C-R1 측정(C3:215) | 해당 | D=E에서 `_session_selected` 중에 GUI thread `get_session`이 1회 생긴다(호출자 frame은 `_recording_live`). "직접" 판정을 **바로 위 호출자 frame**으로 하면 0이다. **stack 포함 여부**로 하면 1이 되어 C-R1 위반으로 오판한다. stack 방식은 OBS1-FIX 시험의 `_inside_operation`(TS2:136~141)이 쓰는 방식이다 |
| D=N·A·P 행 | 아니다 | 읽기가 0이다(PY2:507~512) |

**PB:76·PBM:96~100(O2)에 대한 답.**
- "D=E 주입 행에서 `_update_controls` 읽기도 같이 실패할 수 있다"는 R2×E 5행에서 **성립한다**(주입 방식 (b)·(c)·(e)-같은 세션).
- R7×E 6행에서는 **성립하지 않는다**.
- T2 Q1-E·Q2-E에서는 언제나 성립한다.
- r3는 E의 컨트롤 기대를 적지 않았으므로(CD1:152는 A·P만) 문서끼리 모순은 없다. 다만 (c)는 행 자체가 깨지는 위험이다.

### 5.4 r4 b.3 권고(GS-P01b 재고정 때)

1. **주입 한정:** T1 R2 주입은 worker 선택 읽기 호출 지점(또는 `_inventory_pool` thread)으로 한정한다. GUI thread의 `_recording_live` 읽기(G1)는 주입 대상에서 뺀다. 1회성 주입은 대상 호출 지점의 호출만 센다.
2. **보조 확인:** C3:85의 "주입 지점이 1회 이상 호출"은 주입 대상 호출 지점의 호출 수로 잰다.
3. **E 컨트롤 기대 명시**
   - T1 D=E 주입 행: IDLE
   - Q1-E·Q2-E: LIVE_OR_UNKNOWN(OBS1-FIX r2 규칙, CS2:35)
   - Q3-E: IDLE
4. **C-R1 측정 정의:** "직접"은 바로 위 호출자 frame이 선택 slot이나 선택 worker 함수인 경우로 정의한다. `_recording_live` frame은 셈에서 뺀다.
5. **Q9 barrier 위치:** 선택 worker 함수 안에 둔다. `Library.get_session` 전체에 두지 않는다.

## 6. 계약 r4 b.0 대응표 초안(r3 C3:177~197을 대체, `r4/work/unit-b.md` 18~38행 자리)

> 아래는 바로 붙일 수 있는 초안이다. 행 번호는 OBS1-FIX r2(`438d02d5…`) 기준이다. 판정 칸의 "root 확인"은 §4 목록을 가리킨다.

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
    | R1c 다른 호출처 5곳(fb6c500 `:460`·`:469`·`:479`·`:737`·`:1185`. r2 후보 `:497`·`:473`·`:485`·`:766`·`:1214`) | r2 문서에 대응 없음 | 부분. D=A에서는 `_recording_live`가 호출처와 무관하게 읽지 않으므로(r2 후보 511~512행) RM-01과 같다는 추론만 있다. `:766`·`:1214`를 지나는 행은 없다 |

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
    - 대응표의 변이 X1·X2·X4·X5·X7은 치환 문자열이 r1과 같다(r1·r2 `work/mutants.py`).
    - r1 X6을 인용할 때는 판을 밝힌다.
  - **재고정.** 위 행 번호, ID, 대응 내용, 덮지 않는 부분은 OBS1-FIX r2 기준이다. OBS1-FIX 공개판에서 다시 고정하고 root 확인을 받는다.
- **GS-P01b의 전제.** GS-P01b의 행은 OBS1-FIX가 공개된 tree 위에서 `_update_controls`가 예외를 내지 않는다는 것을 전제로 한다. r2는 메모리 ENDED에서도 GUI thread가 저장소를 1회 읽는다(r2 후보 510~516행). 그래서 D=E 행에는 다음 셋을 b.3에 적는다.
  - T1 주입을 worker 선택 읽기 호출 지점으로 한정한다.
  - E의 컨트롤 기대를 적는다. T1 주입 행은 IDLE, Q1-E·Q2-E는 정지·일시정지 활성과 시작·장치 비활성, Q3-E는 IDLE이다.
  - C-R1의 "직접"을 바로 위 호출자 frame으로 정의한다.

## 7. 확인하지 못한 범위

- **실행:** 시험·변이·probe는 실행하지 않았다. MS2의 KILLED 기록과 TS2 단언 줄은 파일을 읽어 대조만 했다. OB-01·OB-02 주입이 수정본에서 실제로 발화하는지는 r2도 단언하지 않았고, 나도 확인하지 않았다.
- **r2 미종결:** r2는 비작성자 재검토 전이다(CS2:3). 공개판의 ID와 행은 바뀔 수 있다.
- **§5의 성격:** §5는 모두 정적 추론이다. GS-P01b는 아직 구현되지 않았다. C-R1 뒤 `_session_selected`가 여전히 `_update_controls()`를 먼저 부를지는 구현이 정한다. r3는 G1을 남는 GUI 읽기로 적었다(C3:216).
- **T1 주입 구현:** r3 문서에 "한 호출 지점"(C3:85) 외의 구현 서술이 없어서 (a)~(e)로 나눠 적었다.
- **실제 손상의 범위:** `.tmp-` 잔여가 `get_session`을 실패시키는 경로(`library.py` `_writer_names` → `_live`)는 CS2:24·:134와 OB-04 변이 결과로만 확인했다. `library.py` 원문은 읽지 않았다.
- **GS-P01 r1 R1c 원본 행:** fb6c500 `main.py` 호출처 7곳(`git show fb6c500:src/recoryn/ui/main.py`)은 원문으로 확인했다. 다만 4d7b297 사이의 행 이동은 grep 결과로만 봤다(:412·:460·:470·:482·:740·:758·:1188).
- **읽지 않은 원자료:** `r2/probe-ob05/`, `r2/probe-deferred/`, `r2/runs/` junit, `review-pa-r1/` probe·repro. CS2 §9와 RP2 §2~3의 요약만 썼다.
- **r3 범위:** contract는 b.0(164~199행), §2.1(68~102행), §3(104~127행), C-R1·C-R1a만 읽었다. cases는 §0, §2, b.3만 읽었다.

## 8. 쓰기 범위와 사고 기록

- 이 파일 하나만 쓰기로 했다. 그런데 Git BASE 파일을 비교하려고 `git show 4d7b297:src/recoryn/ui/main.py`를 리디렉션할 때 `$TMPDIR`이 설정돼 있었다. 그래서 `C:\Users\gangd\AppData\Local\Temp\base_main.py`(69012 bytes, sha256 `47dc60f4…` = BASE main.py)가 **실수로 만들어졌다**.
- 내용이 BASE main.py와 같은 것을 확인하고 바로 삭제했다(09:33 KST 생성, 같은 분에 삭제).
- 그 뒤 BASE는 파이프로만 읽었다.
- 저장소, 공유 src·tests·docs, 배정표, 다른 build 파일, Git 인덱스, 자동 메모리에는 쓰지 않았다. `git status --short`는 시작 때와 같다(미추적 4건).
