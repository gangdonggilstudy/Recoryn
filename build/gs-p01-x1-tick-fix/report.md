**REVIEW_READY — GS-P01-X1-TICK-FIX(S1) / 작성자 게이트를 모두 통과했다.**

- **수정:** `MainWindow._tick`에서 녹음 상태·건강·저장 오류·장치 alert·dropped·미터·삭제 대기 구간을 모두 `ai_bridge.tick()` 앞으로 옮겼다. `ai_bridge.tick()`과 `library.chunks` 읽기는 각각 안전 예외 집합으로 격리했다. chunks가 실패하면 수락 오디오를 '확인 불가'로 두고 tick을 계속한다(GD-26, C-R4).
- **새 시험 16행:**
  - BASE: 14 FAIL, 대조 2행은 PASS
  - 후보: LF 4회 64/64, CRLF 16/16
- **변이:** 순서·격리·예외 종류 10/10 KILLED
- **정적 3종:** PASS
- **관련 tests/ui·integration 27 모듈:** CRLF 3326/3326 PASS. LF는 3325/3326이고, 실패 1건은 재현되지 않는 비용 패널 타이밍 실패다(§3).
- HEAVY a11y(1254)는 root에 요청한다. 자기 최종 승인은 0이다.

- **배정·근거:**
  - 배정: root r24
  - 판정: `build/x1-live-tick/severity-decision.json`(`6047f5c2…`, X1-SEVERITY-R1, S1)
  - 재현: `build/x1-live-tick/report.md`(`fed6267e…`)
  - 수락 oracle: 재현 시험 `test_x1_live_tick.py`(`08fb1151…`)의 R-S·R-D·R-S-off를 수정 후 기대로 뒤집었다.
- **작성자:** rcy-claude-p8(w5:p8, Claude). 비작성자 검토는 다른 세션이 한다. 같은 모델 사이의 검토는 D06 예외이며, 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **BASE:** OBS1-FIX 공개 후보 `6a69f8ce3e5cd9e3fc6aebc05a53a2e024432549`. `ui/main.py`는 `91d9ee8f…`다.
- **같은 시기 처리한 짧은 지시:** OBS1 r2b(`40dca2c6…`)와 r2c(`124d588a…`) 문서 정정(`build/gs-p01-obs1-fix/r2/response.md` 끝). GS-P01b는 `build/gs-p01b/checkpoint.md`에서 일시 중단 중이다.

## 1. 후보(정확 3파일, 모두 LF, CR 0)

| 파일 | bytes | sha256 | 내용 |
|---|---:|---|---|
| `src/recoryn/ui/main.py` | 71072 | `03105b52c5753b4d48367ef2470332c3d69c4f2f3f69abcbc1d753e570a270cc` | BASE 대비 +27/−13. 모듈 상수 `_SAFE_READ_ERRORS` 1개를 더하고 `_tick` 본문을 재배치·격리했다. `work/apply_x1.py`가 정확 치환 2건을 단언하며 적용했다 |
| `tests/ui/test_x1_tick_isolation_ui.py`(신규) | 21613 | `1fe436cdfeb4a3d41cbea5b3bee596ef658c744cd51d724121b82e39aa6d909c` | 16행. rig(장치 없는 source, 합성 모델, 가짜 STT, ChunkWriter seam)는 root 재현 시험의 `class Provider`부터 `inject`까지를 그대로 가져왔다(`work/make_test.py`). 행 함수는 새로 썼다 |
| `docs/testing/gs-p01-x1-tick-cases.md`(신규) | — | `a033e791b6d21c82c611378b27697eb0e68fe8e5246da3bbfa5aee722d400ecf` | 경우의 수. 코드보다 먼저 썼고 §7에 실행 결과를 채웠다. `case-space.md`와 같은 bytes다 |

**바꾸지 않은 것:** 녹음·저장 경로(`app/`, `storage/`), `ai_bridge.py`(`_live_tick` 방어는 G11b 후속), `content.py`, 그 밖의 `main.py`. busy일 때 `chunks = []`(수락 오디오를 0부터 다시 셈)는 BASE 그대로이고 GS-P01b C-L이 다룬다.

## 2. 작성자 게이트(근거는 `runs/`)

| 게이트 | 결과 |
|---|---|
| 경우의 수를 코드보다 먼저 | 16행과 변이 XT1~XT10을 먼저 썼다. 코드 뒤에 바꾼 것은 두 가지다. ① XT10을 "미터 구간을 뒤로"로 고정했다. 저장 오류 구간은 elif 사슬이라 단일 블록 이동이 어려웠다. ② 변이 목표 행 열을 실제 실패 행에 맞게 넓혔다. 잔여 행은 L을 켜도 chunks를 지나기 때문이다 |
| BASE FAIL → 후보 PASS | BASE `base-1`: 14 FAIL / 2 PASS(대조 X1-C-S·X1-C-D). FAIL은 모두 목표 단언에서 났다 |
| | - 잔여 4행: 첫 tick부터 `ValidationError('DELETION_HISTORY_UNAVAILABLE')`가 직접 전파됐다 |
| | - XO: 구간이 실행되지 않았다 |
| | - TICK·CHUNKS 8행: 예외가 전파됐다 |
| | - TIMER: timeout마다 slot 예외가 났다 |
| | 후보 LF는 `cand-1~4` 4회 64/64(회당 약 36초), CRLF는 `crlf-1` 16/16이다 |
| 수락 oracle(판정 문구) | 잔여 행 4개(R-S, R-S-off, R-D, R-D-off: 임시 전사 켬과 끔 모두)에서 다음을 확인했다 |
| | - 첫 tick부터 저장 오류 indicator·alert(R-D·R-D-off는 장치 alert·indicator)가 나온다 |
| | - sentinel 6구간이 모두 실행된다 |
| | - `timer.timeout.emit()` excepthook이 0이다 |
| | - 수락 오디오는 '확인 불가'다 |
| | 실제 250 ms timer 행(X1-TIMER-R-S)에서도 excepthook 0과 저장 오류 표시를 확인했다 |
| 변이(`work/mutants_x1.py`) | **10/10 KILLED**. 목표 행 누락 0, 수집 오류 0이고, 복원 hash는 후보와 같다(`runs/mutation-summary.json`) |
| | - 순서: XT1(AI tick을 앞으로), XT10(미터를 AI tick 뒤로) → XO |
| | - 격리: XT2(AI tick 격리 제거) → 잔여 켬 2행·TICK-*·TIMER. XT3(chunks 격리 제거) → 잔여 4행·CHUNKS-*·TIMER |
| | - 확인 불가: XT4(0으로 표시), XT5(나머지 건너뜀) → 잔여 4행·CHUNKS-*·TIMER |
| | - 예외 종류: XT6(ValueError 제거) → 잔여 4행·StateConflict 2행·TIMER. XT7·XT8·XT9 → 해당 종류 2행 |
| 정적 3종 | ruff check PASS, format --check PASS(두 코드 파일), mypy(`src/recoryn scripts packaging`, `MYPYPATH=src`) 100 files 오류 0 |
| 관련 모듈 LF·CRLF | 하위 에이전트가 실행했고, junit은 이 세션이 다시 집계했다. 대상은 27 모듈(`tests/ui` 22개, a11y 제외 + `tests/integration` 5개)이다 |
| | - `reg-crlf`: 3326/3326 PASS |
| | - `reg-lf`: 3325/3326. 실패 1건은 §3이다 |
| | - 새 X1 모듈은 양쪽 16/16이고, 나머지 26 모듈 수는 OBS1-FIX r2 회귀(3310)와 같다 |
| HEAVY | `tests/ui/test_basis_a11y_ui.py`(1254)는 실행하지 않았다. **root에 HEAVY 실행을 요청한다.** 전체 suite, coverage, 정확 tree QA도 root가 정한다 |

## 3. 비결정 실패 1건(재현 안 됨, 후보와 무관하다고 판단)

- **노드:** `tests/ui/test_cost_cap_ui.py::test_main_window_cost_failure_never_blocks_the_recording_controls[clock]`(LF 회귀 1071번째)
- **실패 내용:** 단언 406행 `"유료 원격 전송 차단" in balance.text()`이 실제로는 `'비용 정보 확인 중'`이었다.
- **재실행:** 단독으로 1/1 PASS(`reg-lf-rerun-1`)였다. 이 세션이 모듈 전체를 3회 더 돌려 56/56 × 3 PASS였다(`costcap-cand-1~3`). CRLF 회귀에서도 PASS였다.
- **판단(코드 읽기, 원인 미확정):** 시험은 비용 패널 thread pool의 `read_view` 결과를 기다리지 않고 `processEvents()`를 1회만 부른 뒤 단언한다. 그래서 동시 부하에서 초기 문구를 볼 수 있다. 실행 중 같은 장비에서 다른 세션의 pytest(gs-p01a 변이, 다른 프로젝트)가 돌고 있었다.
- 후보 변경(`_tick`)은 privacy 패널을 건드리지 않고, 이 시험 파일은 BASE와 같다. 기존 시험의 잠복 타이밍 의존으로 보고 root 관측으로 넘긴다. 고치지 않았다.

## 4. 주의·범위 밖

1. **`_live_tick`은 계속 실패한다.** 이 단위 뒤에도 잔여가 있는 동안 `_live_tick`은 매 tick 예외를 낸다. 다만 격리되므로 녹음 표시는 가리지 않는다. 그 tick의 AI 상태 갱신은 건너뛰어진다. `_live_tick` 방어는 G11b 후속 보조 단위다.
2. **집합 밖 예외(XO).** `ai_bridge.tick()`의 예외가 안전 집합 밖이면 격리하지 않는다. 직접 호출은 예외를 받고, timer에서는 slot 예외로 보고된다. 다만 R1 순서 덕분에 녹음 표시는 이미 갱신돼 있다.
3. **G-P12c 영향(판정 파일 명시).** G-P12c 재현의 tick 행(`build/g-p12c/repro2/tick/`)은 "tick이 실패하면 `_tick`의 나머지가 건너뛰어진다"를 관측했다. 이 단위 뒤에는 그 부수 효과가 사라진다. 그래서 G-P12c의 T 행 oracle을 다시 맞춰야 한다.
4. **GS-P01b 관계.** GS-P01b 후보(`build/gs-p01b/`, 일시 중단)는 같은 `_tick`을 다르게 바꿨다. GS-P01b는 chunks 실패 때 C-L 캐시를 쓰고, 이 단위는 '확인 불가'로 둔다. 이 단위가 공개되면 GS-P01b는 그 tree 위에서 다시 고정한다. C-L과 '확인 불가'의 관계는 그때 계약을 다시 맞춰야 한다(`build/gs-p01b/checkpoint.md` 갱신 5).
5. **'확인 불가' 리터럴.** `수락된 오디오 (저장 확정과 별개): 확인 불가`는 판정의 "합계를 확인 불가로"를 작성자가 리터럴로 정한 것이다. 문구는 root 확인 대상이다.

## 5. 산출물(`build/gs-p01-x1-tick-fix/`)

- `candidate/`: 3파일(§1)
- `case-space.md`: 사례 문서 원본
- `checkpoint.md`: 단계별 상태
- `work/`: `apply_x1.py`, `make_test.py`, `test_tail.py`, `mutants_x1.py`, `run.sh`
  - `run.sh`의 basetemp 경로가 다른 단위 폴더를 가리키던 것을 실행 뒤에 고쳤다. 남은 basetemp는 지웠다.
- `runs/`: 모든 실행의 log·junit, `mutation-summary.json`, `regression-summary.json`(하위 에이전트)
- **사본 tree는 삭제했다.**
  - 다시 만드는 방법: `git -c core.autocrlf=false archive 6a69f8c`(CRLF는 `-c core.autocrlf=true`)에 `candidate/` 파일을 얹는다. CRLF판은 후보를 CRLF로 바꾼다.
  - 실행: `work/run.sh <label> <tree> tests/ui/test_x1_tick_isolation_ui.py`
  - 변이: `work/mutants_x1.py <XT…|RESTORE> <tree>`

## 6. 실행·규칙

- **하위 에이전트:** 1개(관련 모듈 회귀)를 썼다. 같은 시간에 GS-P01b의 하위 에이전트 2개(시험 작성, 변이 하네스)가 이어서 돌았다. 동시 하위 에이전트는 최대 2개, 동시 시험 프로세스는 이 세션 쪽 최대 2개였다.
- **메모리:** 실행기마다 기록했다. 최저는 RAM 12.0 GB, 커밋 여유 5.39 GB였고, 중단(RESOURCE)은 0건이다.
- **도구:** Workflow 도구는 쓰지 않았다.
- **쓰기:** `build/gs-p01-x1-tick-fix/`, `build/gs-p01b/`(체크포인트와 하위 에이전트 산출), `build/gs-p01-obs1-fix/r2/`(r2b·r2c 문서와 response) 안, 그리고 scratchpad만 썼다.
- **쓰지 않은 것:** 공유 src/tests/docs, 배정표, Git, Claude 자동 메모리.
- **외부 호출:** 실음성, 실제 장치, 모델 다운로드, 네트워크는 0이다.
