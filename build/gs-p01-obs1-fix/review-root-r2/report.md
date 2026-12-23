ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

# GS-P01-OBS1-FIX r2 비작성자 재검토(root R2)

- **검토자:** root rcy-claude04의 하위 에이전트(Claude)다. 작성자(rcy-claude-p8)도, R1 검토자(rcy-claude-pa)도 아니다. 같은 모델 사이의 검토이므로 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다. 최종 승인은 root가 한다.
- **저장 경위:** 하위 에이전트의 .md 쓰기는 하네스가 막았다. root가 증거 hash를 대조한 뒤 이 본문을 저장했다.
  - `evidence/mutation-summary.json` 463e9d3f…
  - `evidence/trees.json` 2c4827c1…
  - `evidence/runs/heavy-a11y-r2-lf.xml` f2490263…(1254 tests / 0 failures / 0 errors)
- **대상:** `r2/report.md`(`c1cb973e…`, REVIEW_READY), `r2/response.md`(`c0aed7bc…`).
  - 후보 3파일: `main.py` `91d9ee8f…`, 시험 `9fef4fc3…`, 문서 `438d02d5…`(= `r2/case-space.md`)
  - R1 보고: `review-pa-r1/report.md` `8b2d7229…`
  - BASE `4d7b297`, `main.py` LF `47dc60f4…`
- **BASE 대비 diff(직접 생성):** `src/`에서 바뀐 것은 `ui/main.py` 하나다. 변경 위치는 `operation()`(454~497), 새 `_recording_live()`(499~517), `_update_controls()`(519~531)이다. r1 대비로는 ENDED 단락 2줄 삭제와 docstring 정정이다(+4/−4).
- **실행기:** 작성자 스크립트는 쓰지 않고 모두 새로 썼다(`tools/`).
  - `make_trees.py`
  - `run_review.py`: 메모리 확인, junit 직접 집계
  - `rcy_rep.py`: 프로세스 안 반복
  - `mutate.py`: M1~M13
  - `probe_live_window.py`
- **정적 검사:** ruff check PASS, format PASS, mypy(`src/recoryn scripts packaging`) 100 files 오류 0.

## 1. R1 발견별 판정

| ID | 판정 | 근거 |
| --- | --- | --- |
| RV1-01 [S2] | CLOSED | 아래 RV1-01 상세 참조 |
| RV1-02 [S2] | CLOSED | OB-05a·05b가 분기를 행 안에서 단언한다(test:392, :400-406, :411). 4행을 각 73회 실행해 모두 PASS였다(rep30-lf 120/120, rep30-crlf 120/120, rep10-module 230/230) |
| RV1-03 [S3] | CLOSED | RM-02a~e·03a~e가 있다. R1에서 SURVIVED였던 3종은 각 해당 행에서만 실패해 KILLED다(M11 KeyError → c, M12 OSError → d, M13 sqlite3.Error → e). M10(ValidationError 누출)도 KILLED다 |
| RV1-04 [S3] | CLOSED | 문서 §1을 probe S3(두 번째 append에 OSError)로 확인했다. 결과는 읽기 0, 정지 열림, 정지 클릭 뒤 작업 실패·STOPPING, 그 뒤 읽기 1로 비활성. 문서와 같다. §5의 always 주입 서술은 test:616-618과 같다 |
| RV1-05 [S3] | CLOSED(단위 수준) | OB-09와 RM-05는 BASE에서 FAIL, r2에서 PASS다. Q5·Q6 대응표는 response.md와 문서 §3에 있다. GD-22 표 반영은 root의 일이다 |

**RV1-01 상세**
- 메모리만으로 판단하는 모드가 STARTING·ACTIVE·PAUSED로 줄었다. ENDED는 이제 `get_session`을 읽는다(`main.py:511-517`).
- OB-08과 RM-04는 BASE PASS, r1 FAIL, r2 PASS다.
- 자체 probe S2에서는 다른 주입으로 library의 DEFERRED를 만들었다. BASE와 r2는 같았고, 두 번째 정지 뒤 FINALIZED·IDLE이 됐다. r1에서는 시작이 열렸고, 누르면 작업 실패가 나며 PAUSED로 남았다.
- 변이 M6·M7은 KILLED다.

## 2. 새 발견(OPEN)

| ID | 심각도 | 내용 | 권고 |
| --- | --- | --- | --- |
| OBF-R2-01 | S3 | 문서 §5(137행)는 seam이 "카운터와 Event를 갱신한다"고 적었다. 실제 `Appends`(test:101-130)는 lock과 카운터만 쓰고, 대기는 술어 폴링이다 | 문구를 고친다. 동작에는 영향이 없다 |
| OBF-R2-02 | S3 | r2에만 있는 부수 경로다(probe S5). FINALIZED 녹음 + ENDED + 실제 `.tmp-` 잔여에서 컨트롤이 '알 수 없음'이 되어 정지가 열린다. 누르면 busy는 False지만 STOPPING·ack_pending True가 되고, "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED"와 "종료 확인 대기 · 일부 원본 보존"이 표시된다. 치유 뒤에는 IDLE·FINALIZED로 돌아오고 닫기는 1회다. BASE는 같은 상태에서 `_update_controls`가 DHU를 냈다(operation 안이면 busy 고착). r1은 IDLE이었다 | 데이터 영향은 없다. 원칙 ②의 결과로 수용하거나 후속(GS-P01b/c)으로 넘긴다. 차단 사유가 아니다 |

**넘긴 관측(OPEN 아님)**
- DEFERRED 표시줄의 "원본 확정" 문구는 BASE부터 있다.
- 알 수 없음 상태에서 열린 일시정지는 `pause_resume`에서 직접 읽는다(GS-P01 R9).
- OB-05b의 닫기 2회와 START_FAILED 뒤 재시작 불가는 범위 밖이거나 BASE부터 있다.

## 3. 독립 재현

**새 23행**
- BASE: 21 FAIL / 2 PASS(OB-08·RM-04). 모두 목표 단언에서 실패했고 setup 오류는 0이다.
- r1: 7 FAIL(OB-08 :523, RM-02a~e·04 :621)
- r2: LF 23/23, CRLF 23/23. CRLF 사본의 .py 227/227이 CRLF다.

**자체 변이 13/13 KILLED**(매번 복원 hash 단언, 일부 변이이며 전체 coverage가 아님)

| 변이 | 잡은 행 |
| --- | --- |
| M1·M2 busy 복구 제거 | OB-06 |
| M3 `_tasks` 정리 제거 | OB-06 |
| M4 정지 fail-open 위반 | OB-05a·05b·09, RM-02·03 13행 |
| M5 알 수 없음에서 시작 열림 | M4와 같은 13행 |
| M6 ENDED를 활성으로 봄 | OB-01·08, RM-02·04 |
| M7 ENDED를 비활성으로 봄 | OB-08, RM-02·04 |
| M8 BASE 순서 | OB-07 |
| M9 Task 시작 뒤 갱신 제거 | OB-07 |
| M10 ValidationError 누출 | RM-02a·03a, OB-04·05a·05b·09 |
| M11~M13 예외 종류별 제거 | c, d, e 행 |

**녹음·저장 경로와 seam**
- `src/` 변경은 `ui/main.py` 하나다. ENDED 변경은 GUI thread의 `get_session` 읽기 1회이고, BASE와 같은 SELECT다.
- 살아 있는 창의 ENDED 컨트롤은 BASE와 같다.
- seam `Appends`는 monkeypatch로 `recording.ChunkWriter`를 바꾸고 되돌린다. 제품에는 시험용 분기나 환경변수가 없다.
- 관련 기존 UI 5모듈(desktop, capture_start, recovery, pending_deletion, live)은 r2 LF에서 622/622 PASS다.

**HEAVY(root 승인 1건)**
- `test_basis_a11y_ui.py`를 r2 LF로 1회 실행했다. 1254/1254 PASS, 55.1 s.
- 시작은 00:49:47Z이고, 직전 메모리는 RAM 12.4 GB, 커밋 여유 5.4 GB였다.
- 'Internal C++ object'는 프로세스 stderr 0 B, stdout 0건이다.
- L-01: `-s` 없이 기본 fd capture로 돌렸으므로, 통과한 시험 안의 stderr는 보존되지 않았다. 새 23행 모듈은 `-s`로 따로 돌렸고 23 PASS, stderr 0 B다.

**실행 합계**
- pytest 프로세스 28개, 시험 2774건, 동시 최대 2개
- RESOURCE 거부 0건, 최저 커밋 여유 2.2 GB

## 4. 한계

- 실제 GUI 클릭, 창 모드 stderr, 실장비, 전체 suite·coverage·CRLF clone 정확 tree QA는 실행하지 않았다.
- probe는 시험 전용 주입이다. DEFERRED의 자연 발생 빈도는 측정하지 않았다.
- 결정성은 반복과 코드 근거로만 판단했다.
- 기존 모듈은 5개만 재실행했다.
- HEAVY 실행에는 L-01 한계가 있다.
- 사본 tree는 삭제했다. 다시 만들려면 `tools/make_trees.py`와 `mutate.py setup`을 쓴다.
