CHANGES_REQUESTED — G11B-R1-01(S2): 신규 시험 RS-01·02·03·06은 "X1이 없다"를 무조건 단언한다. 그래서 X1 후보 `main.py`(`03105b52…`)와 합치면 4/23이 FAIL한다(r15). 제품 파일 `ai_bridge.py`(`1327f9e2…`)의 변경은 수용 가능하다. OPEN S0 0 / S1 0 / S2 1 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 `runs/index.json` cf116ab7…(r15 행 19 PASS / 4 FAILURE 확인), `work/run.py` 7049f351…, `mutants/mutants.json` 5951b722…다. root 판정은 `build/g11b-live-tick-defense/decisions-r1.json`이다.

# G11b-LIVE-TICK-DEFENSE 비작성자 검토 r1 (root 하위 에이전트)

## 0. 역할과 범위

| 항목 | 내용 |
| --- | --- |
| 검토자 | root rcy-claude04의 비작성자 검토 하위 에이전트. 작성자 rcy-claude-p9가 아니다 |
| 독립성 | 작성자와 검토자가 모두 Claude다(D06 예외: 교차 모델 검토를 비작성자 Claude 검토로 대신한다). 이 검토는 최종 승인이 아니다. 판정과 수용은 root가 한다 |
| 대상 | `build/g11b-live-tick-defense/`. report.md `b78b52c6…`(REVIEW_READY), case-space.md `dc909557…`, 후보 3파일 |
| 쓰기 범위 | `review-root-r1/`만 썼다. report.md 쓰기는 하네스가 거부해 이 본문으로 대신한다. 저장소 src·tests·docs, git 쓰기, herdr, 네트워크, 자동 메모리, Workflow 도구는 0이다. 실행 끝의 `git status --short`가 시작 때와 같았다 |
| 실행 방식 | 작성자 실행기를 쓰지 않았다. 직접 쓴 `work/run.py`로 `git archive` tree를 만들었다. LF tree는 blob id로 대조했다. CRLF tree는 `core.autocrlf=true` archive로 만들었고(Windows clone과 같은 변환, 텍스트 409파일), LF로 되돌린 값을 blob과 대조했다. TEMP와 basetemp는 `review-root-r1/t/` 아래에 두었고, 실행 뒤 tree와 tmp를 모두 지웠다 |

## 1. 입력 대조

- **해시.** 해시가 작성자 보고 §6과 같은 파일은 다음과 같다.
  - report.md, 후보 3파일(`1327f9e2…`, `c020b4de…`, `e274e804…`)
  - case-space.md, seal, `work/` 산출, heavy-request.md
- **봉인 시각.** case-space.md의 mtime은 12:09:28 KST(=03:09:28Z)이고 seal과 맞다. 후보 `ai_bridge.py`는 그 29초 뒤에 생겼다.
- **BASE.**
  - `ddbb909:src/recoryn/ui/ai_bridge.py`는 `23fc136f…`다.
  - `ddbb909..9b7ad0a` 사이에 `ai_bridge.py`를 바꾼 commit은 0이다(`git log` 결과 비어 있음). 작업 tree의 사본은 CRLF이고, LF로 바꾸면 같은 `23fc136f…`다.
  - 그 사이 `main.py`는 `2b8275a`에서 바뀌었다(`_update_controls`/`_recording_live`). `9b7ad0a`의 `main.py`(`91d9ee8f…`)는 X1 후보의 BASE(OBS1 `6a69f8c`)의 `main.py`와 같다. 그래서 X1 후보 `main.py`를 `9b7ad0a`에 올려 결합 tree를 만들 수 있다(r15·r16).
- **사례 문서.** BASE 951줄 뒤에 절만 더했다(기존 줄 삭제·변경 0). 붙인 본문은 `work/doc_section.md`에 게이트 결과를 채운 것이다.

## 2. 발견

### G11B-R1-01 (S2, 수정 필요) — RS 가족이 X1 부재에 묶여 있다

- **근거(r15).** tree는 `9b7ad0a` + X1 후보 `main.py`(`03105b52…`) + G11b 후보다. 신규 모듈 결과는 19 PASS / 4 FAIL이다.
  - FAIL 행: RS-01, RS-02, RS-03, RS-06
  - 네 행 모두 `assert type(item["error"]) is ValidationError`에서 났다. X1이 `_tick`을 격리해 error가 None이 되었기 때문이다.
  - RS 행의 `len(reports) == 1`도 같은 이유로 깨진다.
- **반대 방향은 깨지지 않는다(r16).** 같은 결합 tree에서 X1 모듈 `test_x1_tick_isolation_ui.py`(`1fe436cd…`)는 16/16이다. 충돌은 G11b 시험 쪽에서만 난다.
- **원인.** 봉인된 case-space는 이 기대를 조건부로 썼다. RS-01은 "`_tick` 예외가 **나면** 첫 recoryn frame 뒤가 `library.py chunks`"다. 그런데 시험(`test_reproduction_rows_without_x1`)은 이를 무조건 단언한다. RS-03은 X1이 고치는 R-S-off의 BASE 동작 자체를 단언한다.
- **영향.**
  - severity-decision에 따르면 X1(S1)이 먼저 공개되는 순서다. 그러면 G11b는 통합될 tree에서 자기 시험이 FAIL하므로 푸시 게이트를 통과할 수 없다.
  - 반대로 G11b가 먼저 공개되면, X1의 게이트에서 G11b 시험 파일을 고쳐야 한다. X1 작성자의 파일 범위 밖이다.
  - 작성자 보고 §4-4("통합 때 확인을 권한다")는 이 확정 FAIL을 적지 않았다.
- **요구.** 둘 중 하나를 root가 정한다.
  - (a) **X1과 무관하게 쓴다(권장).** RS 행을 다음처럼 바꾸고, 23행을 X1이 없는 tree와 X1이 있는 tree 양쪽에서 다시 돌린다.
    - tick마다 `error`는 None이거나, ValidationError(DHU)이면서 `frames[0]==("main.py","_tick")`, `frames[1]==("library.py","chunks")`이다.
    - 어느 경우든 ai_bridge frame은 0이다.
    - `reports`는 0개 또는 1개이고, ai_bridge frame은 0이다.
    - RS-03도 X1 유무와 무관한 불변식만 남긴다: ai_bridge frame 0, 안내 0, 저장 오류 표시.
  - (b) **X1이 들어간 뒤 rebase한다.** RS-01·02·03·06을 X1이 있을 때의 기대(error None, reports [])로 뒤집는다.
  - 어느 쪽이든 사례 문서 절의 RS 설명("`_tick` 예외는 `library.chunks`에서 난다")과 report §2도 함께 고친다.

### G11B-R1-02 (S3, 시험 공백) — 정상 경로의 구간 순서를 고정하는 행이 없다

- **근거.** 변이 R1-M1은 `tick`을 `self._live_tick(); self._selected_tick()`으로 바꾼다(live를 먼저 실행). 이 변이는 신규 23/23(r6)과 `test_live_ui.py` 10/10(r9)에서 모두 살아남았다.
- **제품 결함은 아니다.** 후보는 순서를 지킨다.
  - BASE `tick` 본문(1354–1445)에는 return이나 yield가 없다. `self._live_tick()`이 마지막 문장이다.
  - 후보 `_selected_tick` 본문은 BASE 본문과 글자가 같다. diff는 이름 변경과 마지막 줄 제거뿐이다.
- **순서는 관측 가능하다.** live가 먼저 작업을 등록하면 `busy=True`가 된다. 그러면 `_selected_tick`이 `panel.load`를 건너뛰고, 마지막 `job_status` 문구가 달라진다.
- **제안.** 정상 경로에서 "선택 구간 → live" 순서를 단언하는 행을 하나 둔다. 예: spy 호출 순서, 또는 선택 세션 상태 문구와 보류 문구 중 마지막 값.

### G11B-R1-03 (S3, 시험 공백) — 보류 상태의 세션 성분을 고정하는 행이 없다

- **근거.** 변이 R1-M2는 상태 비교를 code만으로 한다(`if self._live_hold is None or self._live_hold[1] != code`). 이 변이는 신규 23/23(r7)에서 살아남았다.
- **공백.** C-L3은 상태를 (녹음 세션, code)로 정의한다. 그런데 같은 code로 세션만 바뀌는 행이 없다. 예: 세션 A가 G 보류 → 정지 → 새 녹음 B가 G 보류. 세션이 None이면 이른 return이라 `_live_hold`가 지워지지 않으므로, 이 경로에서 안내가 다시 나오는지는 세션 성분에만 달려 있다.
- **제안.** LN-05(A 보류 → 정지 → B 보류 → 안내 2회)를 두거나, 가치가 낮다고 보고 root가 수용한다.

### G11B-R1-04 (S3, 표시, 코드 읽기만 함) — 보류 안내가 공유 label에 한 번만 쓰여 쉽게 가려진다

- **덮어쓰는 경로.** 같은 tick 안에서 `_selected_tick`이 `_live_tick`보다 먼저 실행된다. key가 바뀌면 `_selected_tick`이 `job_status`를 덮어쓴다.
  - `panel.load` → `show_ai_status("AI 대기 …")`(`content.py:282-283`)
  - 후보 `ai_bridge.py` 1429행 `setText`
- **다시 보이지 않는다.** `_live_hold`가 그대로면 보류 문구를 다시 쓰지 않는다. LN-04처럼 live를 껐다 켜도 아무것도 보이지 않는다.
- **결과.** 사용자가 녹음 중 다른 세션을 누르거나 기존 job 상태가 바뀌면, 임시 전사가 계속 보류되는 동안에도 AI 패널에는 다른 문구가 남는다.
- 기존 `_live_tick` 안내("미완료 임시 전사 이력 …", "임시 전사 중단 …")도 같은 방식이므로 일관성은 있다. 실행으로 확인하지 않았다.
- **root 결정.** 그대로 수용하거나, `job_status` 문구가 보류 문구와 다를 때 다시 쓰도록 할지 정한다.

### G11B-R1-05 (S3, 범위) — 안전 집합 catch가 `_transcribe`의 동기 구간 전체를 덮는다

- **범위.** `_live_step` 전체가 `(ValueError, KeyError, OSError, sqlite3.Error)`로 감싸져 있다. 그래서 읽기가 아닌 거부와 프로그래밍 수준의 예외도 함께 삼킨다.
  - 읽기가 아닌 거부: `ResourceRequest.__post_init__`과 `plan_static`의 `ValidationError("INVALID_RESOURCE_REQUEST")`(`models/resources.py:178, 368`)
  - 프로그래밍 수준 예외: unpacking ValueError, dict KeyError 등
- **표시와 흔적.** 이런 예외는 "세션 상태 확인 불가 · 임시 전사 보류"로 보인다. 원인과 맞지 않는 문구다. 흔적도 남지 않는다. BASE에서는 excepthook traceback이 남았다.
- **밖으로 나가는 예외.** TypeError·AttributeError·NameError는 그대로 나간다. R1-M3는 LA-10이 잡았다(r8).
- **정합성.** GD-26 안전 집합과 봉인된 C-L1 ④에는 맞는다.
- **finally의 부작용.** 선택 구간 예외와 `_live_tick`의 안전 집합 밖 예외가 겹치면, 앞의 것은 `__context__`로만 남는다.
- **root 결정.** 수용하거나, ④를 `library.chunks` 읽기로 좁힐지 정한다. 문구를 일반화하는 방법도 있다.

### G11B-R1-06 (S3, 문서)

- **파일 수.** 사례 문서 절과 gate_results는 실행 tree를 "`git archive ddbb909` 472파일"이라고 적었다. 실제 `git ls-tree -r ddbb909`는 473 blob이고, 작성자 summary도 `files: 473`이다.
- **보고에 없는 실행.** 작성자가 REVIEW_READY 뒤에 돌린 `runs/m9-*`가 report.md(`b78b52c6…`)에 없다. 이 실행은 `9b7ad0a` 기준이다.
  - 신규 LF·CRLF 23/23
  - BASE 19 FAIL
  - 관련 LF·CRLF 4564/4564

## 3. 검토 항목별 결과

### (1) diff

- **배정 일치.**
  - `_live_tick`이 거부되면 이번 tick의 임시 전사를 보류하고 밖으로 예외를 내지 않는다.
  - DHU이면 정확히 "삭제 이력 확인 불가 · 임시 전사 보류"를 쓴다. 판정은 `isinstance(ValidationError|StateConflict) and args == (DHU,)`다. 라이브러리는 모두 인자 하나로 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 낸다.
  - 같은 (세션, code)에서는 한 번만 쓴다. 거부 없이 끝난 tick은 상태를 지운다.
  - `_live_blocked`에 넣지 않으므로 다음 tick에 다시 시도한다.
  - 녹음·저장 경로, `_transcribe` 본문, provider·worker, `main.py`, `a11y.py`는 바뀌지 않았다.
- **배정보다 넓은 점.** 배정 문구는 `get_session`을 말하지만, 후보는 ②③④도 덮는다. 코드 전 C-L1에 명시된 범위이고 R1-05로 남긴다.
- **안전 집합의 범위.** 프로그래밍 오류 중 TypeError, AttributeError, NameError, AssertionError, RuntimeError는 밖으로 나간다. ValueError·KeyError 계열은 삼킨다(R1-05).
- **안내 상태.** 위 내용과 같다. 남은 점은 R1-03(세션 성분 미고정)과 R1-04(가려짐)다.
- **tick 재구성.** 정상 경로의 순서와 부작용은 BASE와 같다(R1-02 근거). 예외 경로만 달라진다. 선택 구간이 예외를 내도 live가 실행되고, 그 예외는 그대로 밖으로 나간다(LI-01·02).
- **네트워크·STT·동의.**
  - 보류 시 ①②③에서는 `_transcribe`에 도달하지 않는다. ④에서는 `self.operation` 전에 예외가 나므로 작업 등록과 provider 호출이 0이다.
  - 동의 캡처(`privacy.capture_execution`)와 그 `except Exception` 처리는 그대로다.
  - 의도된 변화가 하나 있다. 선택 구간이 실패하는 tick에도 이제 live 경로가 `_transcribe`까지 간다. 동의와 정책 게이트는 그대로 적용된다. root가 인지할 사항이다.

### (2) 독립 재현

| 확인 | 결과 |
| --- | --- |
| BASE `ddbb909` LF 신규 23행(r1) | **19 FAIL / 4 PASS**(작성자와 같음) |
| FAIL 행 | LA-01~09, LN-01~04, LI-01~03, RS-01·02·06. 이유도 맞다: LA·LN은 예외가 나감, LI-01·02는 live 미실행, LI-03은 DHU가 나감, RS는 `ai_bridge.py tick` frame |
| PASS 행 | LA-10, RS-03·04·05 |
| 후보 LF(r2) | 23/23 |
| 후보 CRLF(r3, tree 전체 CRLF) | 23/23 |
| 후보를 현 main `9b7ad0a`에 올린 LF(r4) | 23/23 |
| X-1 재현 시험을 후보 tree에서 실행(r5, X1 없음) | 아래 |

r5 결과:
- **R-S·R-D.** 세 tick 모두 사슬이 `main.py:1439 _tick → library.py:1696 chunks → get_session → _live`다. ai_bridge frame은 0이다.
  - 저장 오류(R-S)와 장치 오류(R-D)의 indicator·alert가 보인다.
  - sentinel 구간: indicator, warning, track_health는 실행되었다. captured와 meter는 실행되지 않았다(R-S-off 모양).
  - `stt_calls`는 []다.
  - 재현 시험은 결함 존재를 단언하므로 이 두 행은 FAIL한다. 이는 기대한 뒤집힘이다.
- **R-S-off·C-S·C-D.** PASS(BASE와 같음)다.
- **real_timer.** excepthook 7건이 모두 `chunks` 유래 DHU이고, indicator는 저장 오류다. 이 행도 결함을 단언하므로 FAIL하며, 기대한 뒤집힘이다.
- **결론.** X1 없이 `_live_tick`에서 나가는 예외는 0이다. 남은 예외는 X1 소유의 `chunks`뿐이다.

### (3) 검토자 변이(3개, 각각 신규 모듈 23 node)

| ID | 변이 | 결과 | 잡은 행 |
| --- | --- | --- | --- |
| R1-M1 | `tick`에서 live를 먼저, 선택 구간을 나중에 실행 | **생존** 23/23(r6). `test_live_ui` 10/10(r9) | 없음 → R1-02 |
| R1-M2 | 보류 상태 key를 code만으로 | **생존** 23/23(r7) | 없음 → R1-03 |
| R1-M3 | 안전 집합에 TypeError 추가 | **검출**(r8) | LA-10(1행) |

- 작성자 변이 ML-01~10은 HEAVY 대기라 돌리지 않았다. ML-03(Exception으로 넓힘)은 R1-M3과 같은 계열이고 LA-10만 잡을 것으로 본다.
- R1-M1·M2는 작성자의 ML 목록에 없다.

### (4) 경우의 수

- **산술.**
  - 분모: LA 10 + LN 4 + LI 3 + RS 6 = 23
  - BASE FAIL: 9 + 4 + 3 + 3 = 19
  - BASE PASS: 1 + 3 = 4
  - case-space §2, 문서 절, 시험 parametrize가 서로 맞다.
- **ID.** `G11B-{LA,LN,LI,RS}-NN` 23개가 고유하다. 기존 docs·tests·src와 충돌하지 않는다.
- **oracle.**
  - 안내 문구, `main.py` 문구, frame 이름이 손 literal이다.
  - 제품에서 import하는 것은 주입용 예외 타입과 rig 구성요소뿐이다. `_LIVE_READ_ERRORS`·`_LIVE_HOLD_TEXT`는 import하지 않는다.
  - 주입이 비어 있지 않음은 LA 행의 `refusal.raised == 1`이 보장한다. LN 행은 안내 개수가 보장한다.
- **case-space와 다른 점.**
  - 주입 범위를 caller 이름으로 정한 것과 LA-08 전제는 작성자가 밝혔다.
  - RS-01의 조건부 기대를 무조건 단언으로 구현한 것은 밝히지 않았다(R1-01).

### (5) 관련 모듈(후보, 1개씩)

| 실행 | 결과 |
| --- | --- |
| `tests/ui/test_blocked_reason_ui.py`, ddbb909 LF(r10) | 229/229 |
| `tests/ui/test_live_ui.py`, 9b7ad0a CRLF(r11) | 10/10 |
| `tests/ui/test_manual_model_ui.py`, 9b7ad0a LF(r12) | 332/332 |
| `tests/ui/test_operation_busy_ui.py`(BASE 뒤 2b8275a에서 추가), 9b7ad0a LF(r13) | 23/23 |
| `tests/integration/test_ai_independent.py`, ddbb909 LF(r14) | 36/36 |
| X1 모듈, 결합 tree(r16) | 16/16 |
| ruff check, ruff format --check(후보 2파일) | PASS. mypy는 다시 돌리지 않았다 |

## 4. 실행 표

모든 실행은 순차 1 프로세스다. 메모리는 시작 직전 값(L34: RAM ≥ 6 GB, 커밋 여유 ≥ 2 GB)이다. 기록은 `review-root-r1/runs/<label>/`(summary.json, junit.xml, stdout/stderr)와 `runs/index.json`에 있다.

| label | tree | ai_bridge(LF sha) | 대상 | 결과 | 초 | RAM / 커밋 여유 GB |
| --- | --- | --- | --- | --- | ---: | --- |
| r1-base-lf | ddbb909 LF | 23fc136f | 신규 | 19 F / 4 P | 37.6 | 13.82 / 10.58 |
| r2-cand-lf | ddbb909 LF | 1327f9e2 | 신규 | 23 P | 37.7 | 13.30 / 9.58 |
| r3-cand-crlf | ddbb909 CRLF | 1327f9e2 | 신규 | 23 P | 37.3 | 13.20 / 9.53 |
| r4-cand-main-lf | 9b7ad0a LF | 1327f9e2 | 신규 | 23 P | 37.4 | 12.17 / 8.55 |
| r5-x1-cand-lf | ddbb909 LF | 1327f9e2 | X-1 재현 6 node | 3 F(기대한 뒤집힘) / 3 P | 35.6 | 12.48 / 8.96 |
| r6-m1-order | ddbb909 LF | 9b25c8b8(M1) | 신규 | 23 P(생존) | 37.7 | 11.71 / 8.24 |
| r7-m2-codekey | ddbb909 LF | 90d75918(M2) | 신규 | 23 P(생존) | 37.2 | 12.86 / 10.19 |
| r8-m3-typeerror | ddbb909 LF | 995e8952(M3) | 신규 | 22 P / 1 F(LA-10) | 37.6 | 12.59 / 9.95 |
| r9-m1-liveui | ddbb909 LF | 9b25c8b8(M1) | test_live_ui | 10 P(생존) | 6.0 | 13.04 / 10.29 |
| r10-cand-blocked-lf | ddbb909 LF | 1327f9e2 | test_blocked_reason_ui | 229 P | 18.6 | 12.97 / 10.32 |
| r11-cand-live-crlf | 9b7ad0a CRLF | 1327f9e2 | test_live_ui | 10 P | 6.1 | 12.90 / 10.24 |
| r12-cand-manual-lf | 9b7ad0a LF | 1327f9e2 | test_manual_model_ui | 332 P | 8.6 | 13.01 / 10.38 |
| r13-cand-opbusy-lf | 9b7ad0a LF | 1327f9e2 | test_operation_busy_ui | 23 P | 7.1 | 12.92 / 10.30 |
| r14-cand-aiindep-lf | ddbb909 LF | 1327f9e2 | test_ai_independent | 36 P | 8.4 | 12.97 / 10.37 |
| r15-cand-x1-main-lf | 9b7ad0a LF + X1 main 03105b52 | 1327f9e2 | 신규 | **19 P / 4 F(RS-01·02·03·06)** | 37.0 | 12.87 / 9.93 |
| r16-x1mod-on-x1+g11b | 9b7ad0a LF + X1 main + X1 시험 1fe436cd | 1327f9e2 | X1 모듈 | 16 P | 36.5 | 12.53 / 9.93 |

최저 메모리는 RAM 11.71 GB, 커밋 여유 8.24 GB였다. 무거운 실행은 0이다(a11y 1254, 전체 suite, coverage, 3개를 넘는 변이 묶음 없음).

## 5. 한계와 미검증

- **돌리지 않은 것.** HEAVY(작성자 ML-01~10, `test_basis_a11y_ui` 1254 LF·CRLF)와 mypy, 관련 22모듈 전체는 돌리지 않았다. 관련 모듈은 작성자 기록(ddbb909에서 4541, 9b7ad0a에서 4564, 각각 LF·CRLF 0 FAIL)의 junit 합계만 대조했다.
- **R1-04는 코드 읽기만 했다.** 보류 문구가 가려지는 사건열은 실행하지 않았다.
- **결합 tree의 성격.** r15·r16의 결합 tree는 아직 리뷰 중인 X1 후보(`build/gs-p01-x1-tick-fix/candidate`, 지금 폴더에 있는 바이트)를 썼다. X1이 고쳐지면 다시 확인해야 한다.
- **실행 환경.** 실제 WASAPI, 창 모드·frozen 배포, Python 3.11, 원격 CI는 돌리지 않았다.
- **동시 실행.** 작성자의 `m9-related-crlf`(~13:03에 끝남)가 내 실행 일부와 겹쳤을 수 있다. 매 실행 전 L34를 만족했다.

## 6. 산출물(`build/g11b-live-tick-defense/review-root-r1/`)

- `work/run.py`: 검토자 실행기
- `work/make_mutants.py`, `mutants/R1-M1-order.py`, `mutants/R1-M2-code-only-key.py`, `mutants/R1-M3-typeerror.py`, `mutants/mutants.json`: 변이
- `runs/r1…r16/`: 실행 기록. `runs/index.json`은 실행 표의 원자료이고, `runs/r5-x1-cand-lf/observations/`는 X-1 관측 JSON이다
- `t/`: 비어 있다(tree와 tmp는 삭제함)
- report.md: 하네스가 거부해 이 본문으로 대신함
