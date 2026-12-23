**REVIEW_READY — GS-P01-OBS1-FIX r2(S1) / 비작성자 검토 R1 발견 5건(S2 2·S3 3)을 모두 처리했고 작성자 게이트를 통과했다.**
- RV1-01: ENDED도 저장소를 읽게 해 DEFERRED 정지 뒤 정지 경로를 복구했다. 결과는 BASE와 같다.
- RV1-02: OB-05를 writer 분기별 2행으로 나누고 시험 seam으로 분기를 강제했다.
- 새 시험 23행: BASE 21 FAIL / 회귀 방지 2 PASS, r1 7 FAIL, r2 LF·CRLF 23 PASS, 10회 230/230.
- 변이 12/12 KILLED, ruff·format·mypy PASS. 기존 25 모듈은 LF·CRLF 각 3287 PASS다.
- HEAVY a11y(1254)를 r2로 다시 돌릴지는 root가 정한다. 자기 최종 승인은 0이다.

- **배정:** root r15(우선순위 변경), r16(재개). 대상 검토는 pA `review-pa-r1/report.md`(`8b2d7229…`)다.
- **작성자:** rcy-claude-p8(w5:p8, Claude). 비작성자 재검토는 다른 세션이 한다. 같은 모델 사이의 검토는 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **BASE:** main `4d7b29756915d7a9b3be243be53d34a90f6e2546`, `ui/main.py` LF `47dc60f4…`.
- **r1 보존:** r1 후보 `build/gs-p01-obs1-fix/candidate/`(`a738307c…`, `e7283087…`, `72ce1eb3…`)와 r1 보고(`48f9a320…`)는 고치지 않았다.
- **발견별 대응:** `response.md`(`c0aed7bc…`)

## 1. r2 후보(정확 3파일, 모두 LF, CR 0, BOM 0, 끝 LF)

| 파일 | bytes | sha256 | BASE 대비 / r1 대비 |
|---|---:|---|---|
| `src/recoryn/ui/main.py` | 70240 | `91d9ee8f64dad57161f73133c688bf406ebba9051ce9dd5b5e9c361d376ff549` | `operation()`, `_recording_live()`, `_update_controls()`만 바꿨다. r1 대비 +4/−4줄: ENDED 단락 2줄 삭제와 docstring 정정이다. 적용은 `work/apply_r2.py`(`49a7c638…`)가 정확 치환 2건을 단언하며 했다 |
| `tests/ui/test_operation_busy_ui.py`(신규) | 25696 | `9fef4fc36779a89cab680f21ac957aa3b36dcd8d2515f9a6ba6091d0c8191d0f` | 23행: OB-01~04, 05a, 05b, 06~09, RM-01, RM-02a~e, RM-03a~e, RM-04, RM-05 |
| `docs/testing/gs-p01-obs1-cases.md`(신규) | 26996 | `438d02d5382b2d880c737eb5e4e833c6d63f194d4ce49f7fbbe4afb752dea3ae` | r2 경우의 수. 코드보다 먼저 썼고 §0에 r1 대비 개정 요약이 있다. `case-space.md`와 같은 bytes다 |

**수정 내용(r1 대비).** `_recording_live`는 메모리 mode가 STARTING·ACTIVE·PAUSED일 때만 저장소 없이 활성으로 본다. 그 밖의 모드(STOPPING, ENDED, START_FAILED)는 `get_session`을 읽는다. ENDED는 정지 Task가 끝났다는 뜻일 뿐 확정을 뜻하지 않는다. health 복구가 DEFERRED이면 결과는 `finalized: False`이고 DB는 PAUSED다(`recording.py` 885~912, `desktop.py` 352). 읽기가 실패하면 알 수 없음이다(정지·일시정지 열림, 시작·장치 닫힘). `operation()`의 busy 처리(r1)는 그대로다.

## 2. 작성자 게이트(근거는 `r2/runs/`)

| 게이트 | 결과 |
|---|---|
| 경우의 수를 코드보다 먼저 | r2 문서를 먼저 쓰고(23행, 변이 X1~X12) 그다음 main.py와 시험을 썼다. 코드를 쓴 뒤 바뀐 것은 하나다. 작성자 진단 probe 결과로 OB-05b의 oracle을 경고 문구에서 DB INTERRUPTED로 바꾸고, W1 대기에 writer 종료를 더했다. 문서 §4·§5에 그 이유를 적었다 |
| BASE·r1·r2 행별 대조 | 23행 모두 문서 §4 예상과 일치했다(불일치 0) |
| | - BASE `base-2`: 21 FAIL / 2 PASS. PASS인 OB-08·RM-04는 회귀 방지 행이고, FAIL은 모두 목표 단언에서 났다 |
| | - r1 `r1-2`: 7 FAIL(OB-08, RM-02a~e, RM-04) / 16 PASS |
| | - r2 `r2-lf-2`: 23 PASS |
| CRLF | `r2-crlf-1` 23 PASS. autocrlf=true archive에 CRLF 후보를 얹었고 .py 240/240이 CRLF다 |
| 결정성 | r2 LF 모듈 10회 연속 `rep-lf-1..10`: 230/230(회당 6.0~6.7초). OB-05a·b의 seam 강제는 진단 probe 교차 40회 40 passed였다(§3) |
| 변이(§7, `work/mutants.py` `29fd3792…`) | **12/12 KILLED**. 모두 목표 행에서만 실패했다(목표 밖 0, 누락 0, 수집 오류 0). 복원 hash는 후보와 같다(`runs/mutation-summary.json` `149a7f6c…`) |
| | - X1·X2: OB-06(:475) |
| | - X3: RM-01·05(:621 호출 수) |
| | - X4·X5: OB-05a·05b(:412), OB-09(:545), RM-02a~e·03a~e(:622 컨트롤) |
| | - X6: OB-08(:523), RM-02a~e·RM-04(:621) |
| | - X7: OB-04(:372), OB-05a·b·09, RM-02a·b·03a·b(:620) |
| | - X8: OB-07(:493) |
| | - X9·X10·X11: RM-02·03의 c·d·e(:620) |
| | - X12: RM-05(:621) |
| ruff·format·mypy | ruff check PASS, format --check "2 files already formatted", mypy(`src/recoryn scripts packaging`, `MYPYPATH=src`) 100 files 오류 0. 시험 파일은 r1과 같이 프로젝트 mypy 범위 밖이다 |
| 관련 기존 모듈 LF·CRLF | 하위 에이전트가 실행했고 junit은 이 세션이 직접 다시 집계했다. 26 모듈 = `tests/ui` 21(a11y 제외) + `tests/integration` 5다 |
| | - `reg-lf`: 3310 = 기존 25 모듈 3287 + 새 23. FAIL·ERROR·SKIP 0 |
| | - `reg-crlf`: 3310, FAIL·ERROR·SKIP 0 |
| | - 모듈별 수가 r1과 같다(`runs/regression-summary.json` `5f92ca67…`) |
| HEAVY | `tests/ui/test_basis_a11y_ui.py`(1254)는 r1 후보로 pA가 1254 PASS를 확인했다. r2는 ENDED 경로만 바꿨다. **r2 main.py로 다시 돌릴지는 root 결정을 요청한다.** 전체 suite, coverage, 정확 tree QA도 root가 정한다 |
| 변이 실행의 HEAVY 해당 여부 | 단일 모듈(23행) 변이 12개를 1 프로세스로 차례로 돌렸다. root r15가 작성자 게이트로 지시한 "변이 재실행"으로 보고 HEAVY 요청 없이 실행했다. 이 판단이 다르면 알려 달라 |

## 3. 작성자 진단 probe(하위 에이전트, 결론은 이 세션이 확인함)

하위 에이전트 2개가 진단을 맡았다. 두 에이전트 모두 `report.md` 쓰기를 하네스가 막아 응답 본문으로만 보고했다. 요지는 아래와 같고, probe 코드·로그·JSONL은 각 폴더에 있다.

- **`r2/probe-ob05/` — CONFIRMED.**
  - **분기 원인:** 녹음 시작 때 낸 첫 block의 `ChunkWriter.append` 허가 검사는 writer thread에서 비동기로 돈다(`chunks.py` 472~476, `_coordination.check_write_allowed` → `library.py` `_writer_names`의 `.tmp-` → "Incomplete deletion intent"). 이 검사와 시험의 잔여 쓰기가 경쟁한다. `windows.recording()`이 돌아온 시점에 첫 append가 아직 끝나지 않은 경우가 30회 중 17회(최대 6.56 ms)였다.
  - **seam 강제 결과:** 4d7b297 + r1 main.py, 교차 40회 40 passed였다.
    - W0 10/10: STOPPING, storage_failed False, 첫 닫기 완료, FINALIZED
    - W1 10/10: storage_failed True, 첫 닫기 실패, DB INTERRUPTED, 두 번째 닫기 완료
    - W0H(패치 없이 `has_active_writer` 폴링) 10/10
    - W0D(health DEFERRED 뒤 정지) 10/10
  - **실패 위치:** 첫 정지는 40/40 `recording.py` 867의 첫 `get_session`에서 DHU로 실패했다. W1 첫 닫기는 `desktop.py` 374 → `recording.py` 876 → 848 `_drain`에서 났다.
  - **정정한 점:** W1 첫 닫기 경고는 `OPERATION_FAILED_MEDIA_PRESERVED`로 정지 실패 때와 같다(`ui/tasks.py` 72~84). 그래서 시험 oracle을 DB 상태로 바꿨다.
  - 이 세션은 결과 JSONL 경로·코드 근거와 함께 최종 시험 10회 반복으로 확인했다.
- **`r2/probe-deferred/` — FIX_A_HOLDS.**
  - **DEFERRED(세 tree 비교):** 첫 정지 뒤 컨트롤은 BASE와 수정안이 같다(정지·일시정지 활성). r1은 시작이 열렸다. 두 번째 정지는 BASE와 수정안에서 FINALIZED가 됐다. `finalize_button`은 세 tree 모두 비활성이었다.
  - **부작용 점검 1(정상 정지):** `_update_controls` 1회당 GUI 읽기가 BASE와 같은 1회 생긴다. r1은 0회였다. `_tick`은 `_update_controls`를 부르지 않으므로 주기적인 추가 읽기는 없다.
  - **부작용 점검 2(정상 확정 뒤 실제 잔여):** 예외 0, 알 수 없음 컨트롤이다. 잔여를 지우면 IDLE로 돌아온다.
  - **다른 경로:** 닫기, START_FAILED(세 tree 같음), IDLE(session_id 없음 → 읽기 0), INTERRUPTED(r1과 같음)에서 회귀가 없었다.
  - 수정안 tree는 `probe-deferred/tree-a`(`a7868606…`, 이 세션의 r2 main.py와 docstring만 다름)였다. 이 세션은 최종 시험 OB-08·RM-02·RM-04로 같은 결론을 확인했다.

## 4. 주의·범위 밖 관측(root에게)

1. **수정안 (a)에만 있는 경로(부작용, 데이터 영향 없음).**
   - 상황: 정상 확정 뒤 recorder 세션의 저장소 읽기가 실패하면(예: `.tmp-` 잔여) 알 수 없음이 되어 정지가 열린다.
   - 이때 정지를 누르는 경우의 순서:
     1. `_close_sources`가 mode를 STOPPING으로 바꾼다.
     2. `recording.stop`의 첫 `get_session`이 DHU를 낸다.
     3. 그 결과 "작업 실패: OPERATION_FAILED_MEDIA_PRESERVED"가 뜨고, 표시줄 "종료 확인 대기 · 일부 원본 보존"과 `ack_pending`이 다음 시작 전까지 남는다.
   - 잔여를 지우면 컨트롤은 IDLE로 돌아온다. DB는 FINALIZED 그대로이고 닫기도 완료된다.
   - 이미 확정된 녹음에 오해를 부르는 문구가 붙는다. 그러나 알 수 없음에서 정지를 여는 원칙 ②의 결과이고, BASE는 같은 상태에서 busy가 고착됐다. 그래서 수용 가능한 S3 이하로 보고 이 단위에서 고치지 않았다.
   - 피하려면 pA 권고 (b)처럼 정지 결과의 `finalized`를 창이 보관하는 방법이 있다. 그러면 `stop_recording` 콜백까지 범위가 넓어진다. root가 정한다.
2. **writer가 실패한 녹음은 닫기를 두 번 해야 한다(OB-05b, U2 계열).** 치유 뒤 첫 닫기의 drain이 INTERRUPTED를 표시하고 실패하며, 두 번째 닫기가 완료된다. 제품 동작 자체는 범위 밖이다. U2 GS02·U2P-R-05 쪽으로 넘긴다.
3. **START_FAILED 뒤 재시작 불가(BASE부터, probe-deferred 관측).** `RecordingService.start`가 1회 실패하면 START_FAILED, DB CREATED가 되고, 다시 시작하면 `RECORDING_ALREADY_ACTIVE`로 계속 실패한다. 세 tree가 같다. 범위 밖 관측이다.
4. **r1 보고 §4.2 정정(RV1-04(a)).** "메모리 ACTIVE·PAUSED인데 DB가 아닌 경우는 드물다"는 틀렸다. 녹음 중 writer·sealer 실패의 주 경로다. r2 문서 §1에 고쳐 적었다. r1 보고 파일은 보존을 위해 고치지 않았다.
5. **GS-P01 RV-01 대응.**
   - Q5 {A, P} → OB-05a·05b·OB-09
   - Q6 → OB-01·02
   - M1 → X7, M2 → X4·X5, M9 → X1·X2
   - R1 15행 → RM-01(A), RM-05(P), RM-02a~e(E). STOPPING × X는 RM-03a~e다.
   - root 대응표(GD-22 추적)에 반영을 요청한다.

## 5. 산출물(`build/gs-p01-obs1-fix/r2/`)

- `candidate/`: 3파일(§1)
- `case-space.md`: 사례 문서 원본. 후보 문서와 같은 bytes다
- `response.md`: RV1-01~05 대응표
- `checkpoint.md`: 단계별 상태
- `work/`: `apply_r2.py`, `mutants.py`, `run.sh`(`369fdd30…`, RAM·커밋 여유 확인 포함)
- `runs/`: 모든 실행의 log·junit, `mutation-summary.json`, `regression-summary.json`
- `probe-ob05/`, `probe-deferred/`: 진단 probe 코드·로그·JSONL. report.md는 없다(§3)
- **사본 tree는 삭제했다**(§6).
  - 다시 만드는 방법: `git -c core.autocrlf=false archive 4d7b297`(CRLF는 `-c core.autocrlf=true`)에 `candidate/` 3파일을 얹는다. CRLF판은 후보를 CRLF로 바꾼다.
  - 실행: `work/run.sh <label> <tree> tests/ui/test_operation_busy_ui.py`
  - 변이: 변이 사본에서 `work/mutants.py <ID>`. 경로는 `r2/run/g-mut`이다.

## 6. 실행·규칙

- **D07 하위 에이전트:** 3개(진단 2개 동시, 회귀 1개)를 썼다. 모두 메모리 확인 뒤 시작했고 동시 2개를 넘지 않았다. 결론은 이 세션이 junit·결과·코드로 다시 확인한 뒤 반영했다.
- **동시 시험 프로세스:** 이 세션과 하위 에이전트를 합쳐 최대 2개였다.
  - 회귀 에이전트는 Bash 10분 제한 때문에 자기 시험 1개를 백그라운드로 돌렸다.
  - 실행 중 다른 세션의 `tools/run.py r13 …` 프로세스 2개가 떠 있었다. 그 세션은 확인하지 않았다.
- **메모리:** 실행기마다 RAM과 커밋 여유를 기록했다. 최저는 커밋 여유 5.60 GB(이 세션 실행 기준)다. probe 하위 에이전트는 커밋 여유가 2 GB 아래로 떨어진 동안 시험을 시작하지 않고 기다렸다. 중단(RESOURCE)은 0건이다.
- **쓰기:** `build/gs-p01-obs1-fix/r2/` 안과 scratchpad만 썼다. G-P12c 체크포인트(`build/g-p12c/checkpoint.md`)는 root r15 지시에 따른 것이다.
- **쓰지 않은 것:** 공유 src/tests/docs, 배정표, Git, Claude 자동 메모리.
- **외부 호출:** 실음성, 실제 장치, 모델, 네트워크는 0이다.
- **사본 tree 문서 버전:** 사본 tree 안의 `docs/testing/gs-p01-obs1-cases.md`는 §9를 채우기 전 판(`525882e2…`)이었다. 시험 실행과는 무관하다.
