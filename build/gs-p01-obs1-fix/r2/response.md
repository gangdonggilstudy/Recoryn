# GS-P01-OBS1-FIX r2 — 비작성자 검토 R1 발견별 대응

- **대상 검토:** `build/gs-p01-obs1-fix/review-pa-r1/report.md`(raw sha256 `8b2d72298d3d8e06…`, CHANGES_REQUESTED, OPEN S0 0 / S1 0 / S2 2 / S3 3). 검토자는 rcy-claude-pa(w5:pA)다.
- **작성:** rcy-claude-p8(w5:p8). 배정은 root r15·r16이다.
- **처리 상태:** 작성자 주장이다. 종결은 비작성자 재확인과 root 판정으로 정한다.
- **r2 후보:** `r2/candidate/`, 정확 3파일. r1 후보(`candidate/`)는 그대로 보존했다.

| ID | 심각도 | 처리 | 내용과 근거 |
|---|---|---|---|
| RV1-01 | S2 | **FIXED(권고 (a))** | 아래 소항목 |
| | | | - **수정:** `_recording_live`의 `if mode == "ENDED": return False`를 지웠다. 이제 ENDED도 STOPPING처럼 저장소를 읽는다. 메모리 단락은 STARTING·ACTIVE·PAUSED만 남는다. ENDED는 "정지 Task가 끝났다"는 뜻일 뿐이다. DEFERRED에서는 `finalized: False`, DB PAUSED이기 때문이다. docstring도 이렇게 고쳤다. `main.py`는 r1 대비 +4/−4줄이고, `work/apply_r2.py`가 정확 치환 2건을 단언했다 |
| | | | - **새 행 OB-08 DEFERRED-STOP:** 주입은 pA와 같은 제품 경로다(worker의 `capture_health_pending` True, `recover_session` 1회 예외). 첫 정지 뒤 기대는 mode ENDED, DB PAUSED, 정지·일시정지 활성, 시작·장치 비활성, 현재 세션 확정 버튼 비활성이다. 두 번째 정지 뒤 FINALIZED와 IDLE이다. 결과는 **BASE PASS, r1 FAIL(:523 컨트롤), r2 PASS**다 |
| | | | - **변이 X6(ENDED를 무조건 비활성, r1 형태):** KILLED(OB-08, RM-02a~e, RM-04) |
| | | | - **RM-02의 기대가 바뀌었다:** r1은 "ENDED 읽기 0, IDLE", r2는 "읽기 1, 실패 시 알 수 없음"이다. RM-04(ENDED + FINALIZED 읽기 성공 → IDLE, 읽기 1)를 더했다. BASE에서는 PASS, r1에서는 FAIL이다 |
| | | | - **(b)를 고르지 않은 이유:** 창이 정지 결과를 보관하는 방식은 `stop_recording` 콜백까지 범위를 넓힌다(R3). (a)는 BASE의 읽기 의미로 돌아가는 최소 변경이다 |
| | | | - **수정안 검증(작성자 진단 probe `r2/probe-deferred/`, BASE·r1·수정안):** 다음을 확인했다. 부작용 하나는 report §4로 넘긴다 |
| | | | &nbsp;&nbsp;· DEFERRED 컨트롤과 두 번째 정지 FINALIZED가 BASE와 같다 |
| | | | &nbsp;&nbsp;· 정상 정지·닫기·START_FAILED·INTERRUPTED에서 r1 대비 회귀가 없다 |
| | | | &nbsp;&nbsp;· 현재 세션을 삭제하면 창이 `recorder.recording = None`으로 비우므로(main.py 972-973, 1049-1050, 1289-1290) ENDED 읽기가 시작을 막지 않는다(코드 확인) |
| RV1-02 | S2 | **FIXED(행 분할 + 분기 강제)** | 아래 소항목 |
| | | | - **원인 확정(작성자 진단 probe `r2/probe-ob05/`, 코드 근거 포함):** 녹음 시작 때 낸 첫 block의 `ChunkWriter.append` 허가 검사(intent 검사)는 writer thread에서 비동기로 돈다. 시험의 잔여 쓰기와 이 검사가 경쟁한다. `windows.recording()`이 돌아온 시점에 첫 append가 아직 끝나지 않은 경우가 30회 중 17회였다. 검사가 잔여 뒤에 돌면 writer가 실패한다(W1). 그러면 치유 뒤 첫 닫기는 `_drain`의 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`로 거부되고 두 번째 닫기가 완료된다. pA 결론(거부된 종료)과 같다 |
| | | | - **시험:** OB-05를 OB-05a(W0)와 OB-05b(W1) 2행으로 나눴다. 시험 seam `Appends`는 `recoryn.app.recording.ChunkWriter`를 subclass로 바꿔 append 성공·거부 수를 센다. 제품 코드는 바꾸지 않는다. 이 seam으로 분기를 강제한다 |
| | | | &nbsp;&nbsp;· W0: 첫 append 완료를 기다린 뒤 잔여를 만든다. 첫 닫기가 완료되고 DB는 FINALIZED다 |
| | | | &nbsp;&nbsp;· W1: 잔여 뒤 block을 하나 더 낸다. storage_failed와 writer 종료를 기다리고, append (성공 1, 거부 1)을 확인한다. 첫 닫기는 busy False, `_closing` False, DB INTERRUPTED이고, 두 번째 닫기가 완료된다 |
| | | | - **oracle 정정:** 경고 문구는 W1 첫 닫기를 구별하지 못한다. 닫기 실패 코드도 정지 실패 때와 같은 `OPERATION_FAILED_MEDIA_PRESERVED`로 바뀌기 때문이다(`ui/tasks.py` 72-84). 그래서 DB 상태로 판정한다 |
| | | | - **결정성:** probe 교차 40회 40 passed(W0·W1·W0H·W0D 각 10/10). 최종 시험으로는 r2 LF 모듈 10회 연속 230/230, LF·CRLF 각 1회 23/23 |
| | | | - "writer가 실패한 녹음은 닫기를 두 번 해야 한다"는 제품 동작은 범위 밖(U2 계열)이라 관측으로 넘긴다(report §4) |
| RV1-03 | S3 | **FIXED** | 아래 소항목 |
| | | | - RM-02(ENDED)와 RM-03(STOPPING)을 X 5종으로 펼쳤다(a~e). 종류는 X1 `ValidationError(DHU)`, X2 `StateConflict("Session has a deletion intent")`, X3 `KeyError`, X6 `OSError`, X7 `sqlite3.Error`다 |
| | | | - 변이 X9(KeyError 제거), X10(OSError), X11(sqlite3.Error)이 모두 KILLED다. r1 검토의 SURVIVED 3개가 이것들이다 |
| | | | - **GS-P01 R1 15행의 접힘을 문서 §3에 적었다:** A → RM-01, P → RM-05(둘 다 읽기 0이라 X 축이 접힘), E → RM-02a~e. 추가로 STOPPING → RM-03a~e |
| RV1-04 | S3 | **FIXED(문서)** | 아래 소항목 |
| | | | - (a) 문서 §1 "동작 변화"에 writer·sealer 실패가 주 경로임(`recording.py` 720-733, 757-768)과 pA probe 관측을 적었다. 정지가 소스를 해제하는 동작은 원칙 ②에 맞으므로 유지한다. 작성자 진단 probe에서도 수정안은 r1과 같았다 |
| | | | - (b) 문서 §5의 RM 주입 서술을 "always wrapper"로 고쳤다 |
| | | | - r1 보고 §4.2의 "드문 경우" 문장은 r2 report에서 정정한다. r1 보고 파일은 보존을 위해 고치지 않았다 |
| RV1-05 | S3 | **FIXED** | 아래 소항목 |
| | | | - 새 행 OB-09 PAUSE-RESIDUE-STOP-HEAL을 더했다. 일시정지 뒤 잔여 → 정지(busy False, STOPPING, 알 수 없음 컨트롤) → 치유 → 첫 닫기 완료, DB FINALIZED다. BASE에서 FAIL(busy 고착), r2에서 PASS다 |
| | | | - RM-05(메모리 PAUSED, 읽기 0)와 변이 X12(PAUSED를 메모리 판단에서 뺌, KILLED)도 더했다 |
| | | | - **RV-01 대응표:** Q5 {A, P} → OB-05a·05b(A의 두 분기)·OB-09(P), Q6 → OB-01·02, M1 → X7, M2 → X4·X5, M9 → X1·X2 |

## 관측(§3) 처리

| 관측 | 처리 |
|---|---|
| `pause_resume`의 직접 읽기 | 범위 밖이다. GS-P01 R9 쪽에 남긴다(문서 §1) |
| DEFERRED 정지 문구 "원본 확정" | 범위 밖이다(BASE부터 있음). 문서 §1에 적었다 |
| probe의 한계 | 해당 없음 |

## r2b 문서 정정(root r19b, 비작성자 재검토 `review-root-r2/report.md` ACCEPTABLE S3 2)

- **바꾼 것:** 문서만 바꿨다. 코드와 시험은 바꾸지 않았다(main.py `91d9ee8f…`, 시험 `9fef4fc3…` 그대로).
- **r2b 문서:** `candidate/docs/testing/gs-p01-obs1-cases.r2b.md`. LF, CR 0, BOM 0, 끝 LF.
  - **27827 bytes, sha256 `40dca2c66b6886b866f015c10921f1c03ac29f204a47cc519c530dfdd36105e7`**
  - 공개 때 `docs/testing/gs-p01-obs1-cases.md`로 쓴다.
  - r2 문서 `gs-p01-obs1-cases.md`(`438d02d5…`)와 `case-space.md`는 보존했다.
- **적용 방법:** r2 문서에 정확 치환 3건을 했다(각 1회 단언).
  1. **OBF-R2-01:** §5 seam 문구를 실제 동작으로 고쳤다. "append가 끝날 때마다 lock 아래에서 성공·거부 카운터를 갱신하고, 시험은 술어 폴링(`wait`)으로 기다린다. Event는 쓰지 않는다(진단 probe의 Event 방식과 다르다)."
  2. **OBF-R2-02:** §1 범위 밖 관측에 "알려진 잔여" 한 줄을 더했다. 내용은 FINALIZED + ENDED + 읽기 실패에서 정지가 열리고, 누르면 STOPPING·`ack_pending`과 "작업 실패"·"종료 확인 대기" 표시가 다음 시작 전까지 남는다는 것이다. 원본과 DB 영향은 없다. root가 원칙 ②의 결과로 수용했고 GS-P01b/c 후속 관측으로 넘긴다.
  3. **머리 상태 줄:** r2b 정정 사유를 적었다.

## r2c 문서 정정(root 추가 지시, 공개 문서 검토 pB `publish/docs-review-pb-r1.md` `42c50e20…` PBD-02)

- **바꾼 것:** 문서만 바꿨다. 코드와 시험은 그대로다.
- **r2c 문서:** `candidate/docs/testing/gs-p01-obs1-cases.r2c.md`. LF, CR 0, BOM 0, 끝 LF.
  - **28409 bytes, sha256 `124d588a18612a0f76c796cddb04eabede47dd87411459f47880fa1b00978515`**
  - r2b(`40dca2c6…`)는 보존했다.
- **적용 방법:** r2b에 정확 치환 2건을 했다(각 1회 단언).
  1. **알려진 잔여 줄(PBD-02):**
     - 정지 클릭 직후의 두 문구 표시만 관측 사실로 적었다.
     - 치유 뒤의 관측(컨트롤 IDLE 복귀, DB FINALIZED 유지, 닫기 1회 완료)을 더했다.
     - 두 문구가 다음 시작 전까지 남는지는 `[정적 추론, 미관측]`으로 표시했다.
  2. **머리 상태 줄:** r2c 사유를 적었다.
- **공개 검토 문서:** 머리말 괄호(같은 지속 서술)는 root 쪽 공개 문서 단위의 일이라 이 파일에서 고치지 않았다.
