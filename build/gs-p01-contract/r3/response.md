# GS-P01-CONTRACT-R3 — 검토·판정 발견별 대응표

대상:
- pA 비작성자 검토 `build/gs-p01-contract/r2-review-pa/report.md` `5e045f20…`(ACCEPTABLE, OPEN S3 2)
- root 판정 R2 `build/gs-p01-contract/decisions-r2.json` `cc12dc1f…`(GS-P01-DECISIONS-R2)

작성 rcy-claude-p9. 처리 상태는 작성자 주장이고, 종결은 비작성자 재확인과 root 판정으로 정한다. 위치는 r3 `contract.md`·`cases.md` 기준이다.

## 1. 판정 R2 항목

| 판정 | 내용 | 처리 | r3 위치 |
| --- | --- | --- | --- |
| GD-23 | A: 범위·데이터 종류 변경 때 명령 nonce 교체(I7과 일관). G2B E2·E3 oracle을 닫음 | C-G3b를 결정 대기에서 계약으로 바꿨다. T·D에서 그 kind의 nonce를 `_changed`(`privacy.py:1175`)와 같은 형태로 교체하되, `_changed`·`invalidate_kind`는 부르지 않는다(C-G5 유지) | 단위 a a.1·a.2 C-G3b·a.3 G2B T·D 행 |
| | | 닫힌 행은 E2·E3 × ECR × {stt-T, summary-T, summary-D} 6행이다. 기대: 늦은 응답 적용 0, `_status_errors[kind]` 없음, 그 응답 때문에 생긴 `_request_view` 0, 확인 대화상자 0. 응답 전 CHECKING, view 응답 뒤 새 문맥 FACT | |
| | | 검출 변이 MG9(T·D nonce 교체 제거)는 선택에 두었다. 판정이 필수로 올린 것은 MG10·MG11뿐이다 | |
| | | 부수 결과 두 가지를 기록했다. ① 이전 문맥의 commit 결과 응답도 버려져 철회 저장 알림이 나오지 않는다(설정 변경·선택 변경 때와 같은 기존 성질). ② E3 key 결과도 status에 오르지 않는다(GD-03과 같은 방향). key 상태가 다음 view에 보이는지는 미검증이다 | |
| GD-22a | MG10(C-O6/GD-10 검출)·MG11(C-O5/GD-11 검출)을 필수로 | 단위 c 변이 필수 9 → 11. GS-P01 필수 26 → 28. 남은 권고 후보는 10개다(b M17~M24, c MO-12·MLT-1) | contract §1 GD-22·GD-22a 행, §5 GD-22a 행, 단위 c c.3 변이, cases §2 |
| RV-01 | 대응 수락: M1→X7, M2→X4/X5, M9→X1/X2, Q5·Q6→OB-01/OB-02/OB-05. 필수 29를 "GS-P01 28 + OBS1-FIX 대응 3"으로 추적 | 단위 b b.0의 "귀속은 미정"을 대응표로 바꿨다 | 단위 b b.0, cases §2 변이 표의 OBS1-FIX 행 |
| | | 대응표의 근거는 `gs-p01-obs1-fix/case-space.md`(`72ce1eb3…`)다: 사례 표 58~67행, 변이 표 96~103행, 결과 140~147행. 각 변이의 KILLED 행을 직접 대조했다 | |
| | | 대응이 덮지 않는 3부분은 기록만 했다. ① Q5-P(일시정지 상태의 정지) ② R1의 예외 종류 축(KeyError·OSError·`sqlite3.Error`, OBS1-FIX 주입은 DHU뿐) ③ R1c 다른 호출처 5곳. 추가 행은 만들지 않았다 | |
| RV-02 | 영수증 전제를 목록 조회·삭제 관리·Job 전이를 하는 모든 행으로 넓히고, b·c 모듈 fixture 범위를 명시 | §4 참고 | contract §2.1, 단위 b b.3, 단위 c c.3 |
| GD-11a | STARTED를 결과 영역과 warning 모두에 쓰는 것을 I2의 명시 예외로 적음(근거 `main.py:162`·`:1457`) | §2에 I2 예외 문단을 넣었다. 단위 c C-O5를 판정 (b)로 바꾸고, S1 STARTED 기대 문단을 더했다(A0·A1 모두 결과 영역과 warning이 시작 문구, 다른 S1 경로의 A1과 반대) | contract §2, 단위 c c.1·C-O5·c.3 |

## 2. pA 검토 발견

| ID | 심각도 | 처리 |
| --- | --- | --- |
| RV-01 | S3 | **FIXED(주장).** 위 §1 RV-01 |
| RV-02 | S3 | **FIXED(주장).** 아래 §4 |

## 3. pA 검토 관찰

| 관찰 | 처리 |
| --- | --- |
| GS-P01a 착수 전 GD-23 결정 필요 | 판정 A로 닫혔다(§1) |
| GD-22a: 두 제품 변경의 검출 변이 MG10·MG11을 필수로 | 판정으로 반영했다(§1) |
| QTIMER 행 이동 1482~1487 표기 누락 | 머리말에 fb6c500→4d7b297 행 대응표를 넣었다(`git diff -U0` hunk로 직접 확인). 1483~1486은 +6이고, 1482와 1487은 바뀐 행이다. 469~470은 바뀌었고 471~474는 +1이다 |
| `_inventory_pool` 공유(이력 감사와 선택 읽기의 FIFO 경쟁) | §4 RV-02와 함께 반영했다. 단위 b b.3 Q4 기대를 선택 읽기 사이 순서로 좁혔고, contract §2.1 6항에 보류 중 감사 금지를 넣었다 |
| GD-11a I2 예외 명시 | 판정으로 반영했다(§1) |

## 4. RV-02 처리(영수증 전제와 fixture 범위)

- **조사.** 하위 에이전트가 `r3/research/rv02-receipt.md`(DONE)를 썼다. 계약에 넣은 사실은 fb6c500 원문으로 다시 확인했다.
  - 목록 조회의 영수증 요구: `list_sessions`→`sessions_page`→`_require_history`(`library.py:1418`·`:1370`)
  - 삭제·대기 목록·관리 작업: `:3831`·`:3398`·`:1250`/`:1455`
  - 건강 상세: `_health_input`
  - Library 생성의 fresh 감사: `:384-386`
  - 생성자의 `initially_verified`: `main.py:170-172`
  - 전원 사건의 무효화: `main.py:422-427`
  - `.tmp-` 손상 때 선택 소실: `main.py:701-705`·`:731-734`·`:756-757`
- **계약.** contract §2.1에 여섯 문장을 넣었다.
  - 전제 범위: b 112행·c 69행, 단위 a는 해당 없음
  - 기본 fixture: 행마다 새 창 + 새 Library + READY 단언
  - 공유 창 허용: b D=N T1 주입 28행만, 행마다 `audit()`
  - 예외 행: b Q1·Q2·Q3·Q7 10행, c LT-07·LT-08 2행. 사건 전 READY를 둔다
  - 주입 행은 예외가 아님
  - barrier 보류 중 감사 금지: 순서 행은 `_history_needs_refresh` False를 단언하고 선택 읽기 task만 기록
- **분류 집계.**
  - b: 창 112, 영수증 필요 102(직접 요구 16), 예외 10, 창 없음 8
  - c: 창 69, 영수증 필요 67(직접 요구 37), 예외 2
- **Q1S 정정.** r2는 손상 방식을 정하지 않았다. 이력 `.tmp-`로 만들면 목록이 비고 선택이 사라져 기대가 성립하지 않는다. 그래서 "A의 세션 데이터 손상(이력은 READY)"으로 정했다. 실제 실패 형은 구현 때 확인한다.
- **Q4 순서 단언.** "선택 읽기 task 사이의 실행 순서"로 좁혔다. 감사·inventory·pending task가 끼는 것은 정상 동작으로 적었다(pA 관찰과 조사 §6).
- **기존 문장 교체.** 단위 c의 "삭제 행은 행마다 새 창" 전제와 cases §1의 같은 문장을 §2.1 참조로 바꿨다. 단위 c는 69행 모두 행마다 새 창이다.
- **새 관찰 OBS-8.** 목록 조회 실패로 선택이 사라지면 `_session_selected`가 None에서 return한다. 그래서 details·AI 패널에 이전 세션 내용이 남는다(정적 읽기). 행·조항은 더하지 않고 root 판단으로 넘겼다(contract §6).

## 5. 그 밖의 갱신

- **QTIMER 공개:** PRIV-QTIMER-S3가 main에 공개됐다(`fb6c500..4d7b297`, 2026-12-22T18:55:17Z, CI 51125763911 success3). 그래서 기준 문단과 §3 선행 상태(F6)를 고쳤다. 행 번호는 fb6c500 기준으로 두고 대응표를 붙였다.
- **OBS-1 재현 report hash:** 판정 입력은 `0e8b8803…`이고 현재 파일은 `34b3802c…`다(판정 뒤 사본 삭제 문구 추가). 두 값을 모두 적었다.
- **OBS1-FIX 상태:** 작성자 보고 `48f9a320…`가 REVIEW_READY다. 비작성자 검토(pA)와 HEAVY 1건이 남았다(fleet 18:53:57Z).
- **분모와 ID:** r2와 같은 465행이다. r3 열거 결과 `case-ids-r3.json`은 r2 `case-ids-r2.json`과 byte 단위로 같다(`04c24b88…`).

## 6. 재개 r16 갱신(체크포인트 뒤)

- **OBS1-FIX 비작성자 검토 R1 반영**(pA `8b2d7229…`, CHANGES_REQUESTED S2 2 / S3 3). 단위 b b.0 RV-01 절에 다음을 적었다.
  - §1(3)의 대응 확인을 적었다. M1·M2·M9는 성립하고, X7은 DHU만 검출한다.
  - RV1-05(Q5는 D=A만)와 RV1-03(예외 종류 축 미시험)은 r3의 "대응이 덮지 않는 부분" 기록과 같다.
  - Q6 대응은 BASE 판별 행으로 성립한다. 변이 검출은 결정적 단언이 맡는다.
  - OBS1-FIX r2 뒤에 대응 행을 다시 고정한다.
  - 검토 관측 `pause_resume` 직접 읽기는 GS-P01b C-R5와 T1-R9 8행이 다룬다.
- **분모 독립 재계산**(하위 에이전트, `recount.md`): MATCH 79 / MISMATCH 0. 수치에 영향 없는 지적 A1~A6을 반영했다.
  - cases §0의 참조를 r2 `response.md` §3로 정정했다.
  - X4 문자 적용과 현재 선택 재선택 전이를 정의했다(`privacy.py:1026-1039`).
  - 단위 절을 옮길 때 함께 옮길 정의 목록을 넣었다.
  - RV-02 하위 집계 범위를 밝혔다(c 직접 요구 35~38, b 예외 최대 12).
  - r1 선택 변이 MC-3·M12·M13·M14·M16을 복원했다(r2에서 사유 없이 빠짐).
  - L=3 대안 수치를 적었다.
- **최종본 사실 재대조**(하위 에이전트, `factcheck-r2.md`): MISMATCH 4 / INCONSISTENT 6 / MATCH 66이고, 조립 누락은 0이다. 대조 도중 내가 재조립해서 일부는 두 판에 걸쳐 확인됐다. 10건 모두 원문으로 확인하고 고쳤다.
  - P1: OBS1-FIX 선행 상태를 검토 R1·r2 배정으로 갱신했다.
  - P2: Q5-P의 시작 상태에 STOPPING(RM-03)을 넣었다.
  - P3: 결정적 단언을 `:305`·`:322`·`:425`·`:432`·`:354`로, 비결정을 `:326`으로 구분했다.
  - P4: r2는 RV1-01~05 전부를 처리한다고 고쳤다.
  - P5·P6: 귀속을 RV-01 대응표로 통일했다.
  - P7: b.3에 RV-02 영수증 전제 항목을 넣었다.
  - P8·P9: 872 대안은 a 980·전체 1169이고, 길이 2+3인 1040은 a 1148·전체 1337로 고쳤다.
  - P10: 구현 선택과 무관한 것은 창 사용 합계뿐이라고 고쳤다. b 예외가 12이면 영수증 필요는 100이다.
- **root에 보고할 배정 문구 차이**(GS-P01a 배정 r15, pA)
  - 시험 파일: 배정은 `tests/ui/test_gsp01_consent_status_ui.py`, 계약 r2·r3는 `tests/ui/test_gsp01a_consent_status_ui.py`다.
  - 사례 문서: 배정은 `docs/testing/gs-p01-gui-status-cases.md`의 G02B 절, 계약은 단위별 `docs/testing/gs-p01a-consent-status-cases.md`다(GD-21 3단위 판정).
  - 분모: 배정은 "L=2, 238행"(r1 값), 계약은 276행이다(E3 30행은 GD-03 조건, G2S 8행은 GD-06 조건).
  - 배정은 pA에게 "r3와 다르게 해석한 곳은 보고서에 적고 r3가 나오면 맞춘다"고 했으므로, root가 pA에게 r3 기준을 알리면 된다.
