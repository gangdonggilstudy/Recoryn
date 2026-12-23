# OBS-AIB-01 삭제 이력 거부 안내와 해제 검토

AI 작업이 자기 읽기에서 삭제 이력을 확인하지 못해 거부되면, 브리지는 삭제 이력을 먼저 확인하라는 준비 차단 안내 대신 일반 실패 'OPERATION_FAILED_MEDIA_PRESERVED'를 보였다(OBS-4). 또 삭제 이력 감사가 READY가 된 뒤에도 내용 패널에는 거부 안내가 남았다(OBS-3). 이 단위는 `guarded`가 `DELETION_HISTORY_UNAVAILABLE`을 실은 `StateConflict`와 `ValidationError`를 G11b live 경로와 같게 다루게 한다. 선택 tick은 이력 영수증 상태가 바뀌면 바쁘지 않을 때만 내용을 한 번 다시 불러오고 작업 상태 표시는 건드리지 않는다. 거부 뒤의 성공 load는 한 번 다시 그려 안내를 지운다. 새 행은 10개이고, 바뀐 기존 기대는 0이다.

이 문서는 비작성자 검토 세 개를 싣는다. 오케스트레이터는 본문을 고치지 않았다. 원문은 작업자가 Windows에서 CRLF로 썼으므로, 이 문서에는 줄바꿈만 LF로 바꾸어 싣고 원문 raw SHA256과 LF SHA256을 함께 적는다.

- 검토 R1: rcy-claude-p9가 r2를 main ad4a7b1 기준으로 검토했다. CHANGES_REQUESTED, S3 2건(P9-01 tick key가 작업 상태를 다시 그려 준비 차단 안내를 덮음, P9-02 거부 표지 범위의 행 부족)이다.
- 검토 R2: rcy-claude-pb가 r3를 재확인했다. P9-01·P9-02는 닫혔고 S3 1건(PB3-01 새 갈래의 바쁨 조건을 고정하는 행 없음)이다.
- 검토 R3: rcy-claude-pb가 r4를 재확인했다. ACCEPTABLE이고 열린 발견 0이다. r4의 제품 bytes는 r3와 같다.
- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 전체 시험 실행은 관련 14모듈 LF·CRLF였다. `tests/ui` 전체는 이 commit의 CI가 맡는다.

- 검토 R1(rcy-claude-p9, r2 대상, CHANGES_REQUESTED S3 2): `build/obs-aib-01/review-p9-r1/report.md` raw SHA256 `ccf6338be7d011b79e10dcb5c830b99a39866983d0834bb28775967063e1400c`, LF SHA256 `ccf6338be7d011b79e10dcb5c830b99a39866983d0834bb28775967063e1400c`.
- 검토 R2(rcy-claude-pb, r3 대상, CHANGES_REQUESTED S3 1): `build/obs-aib-01/review-pb-r3/report.md` raw SHA256 `504a317973a36a89d4fe6e7ec2081d6357d967110de5f0d7d4a7e608e5fa3541`, LF SHA256 `504a317973a36a89d4fe6e7ec2081d6357d967110de5f0d7d4a7e608e5fa3541`.
- 검토 R3(rcy-claude-pb, r4 대상, ACCEPTABLE 열린 발견 0): `build/obs-aib-01/review-pb-r4/report.md` raw SHA256 `83ad677feb49f94e029e9c5cf61434f74fa6fc24c57246d937a9bce28177c964`, LF SHA256 `83ad677feb49f94e029e9c5cf61434f74fa6fc24c57246d937a9bce28177c964`.
- 작성자 증거: `build/obs-aib-01/r2/report.md` `0777634d07dd5d4672654a103ba939df56c9083187f31020efbd4e021ad17300`, `build/obs-aib-01/r3/report.md` `da3188adcc0ddbd16b0557ee7c28d0b576e8730ea5754c7addc060d6ec54b13c`, `build/obs-aib-01/r4/report.md` `fe9608cab004eedd48e05f05c149e474f267cd5617e66b471995a7b1accac8c7`.
- 판정: `build/obs-3-4-memo/decisions-r1.json` `e2283c98792955fc57c59d0f9b129194d5cd32b94fc51b4018ce277a05c69cd9`, `build/obs-3-4-memo/decisions-r2.json` `f451dbf4ef1bd961cd0f042cbf0a881fc450a5c1fb236f5babfa2c6e6eab952c`, `build/obs-3-4-memo/decisions-r3.json` `9b063493f1914c24ae886ca1476ae0440ea269859c02a1be40ef13d3309d9b0e`, `build/obs-3-4-memo/decisions-r4.json` `c82d1e15265e3918695144bffd57c83bd2bb472ae9872fc2ddc66f513c74d43e`.
- 사례 문서는 부모 commit 문서 bytes 뒤에 이 단위의 절만 덧붙였다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/ai_bridge.py `8d6c811c1fee387f28647aca413b3f95eb39153d4fcb14340a7f0896010e2e5b`
  - src/recoryn/ui/content.py `7cb35dd0ef069dca6db1f5303d102fc4df5fd4ac50705373285d930d5a9ee19d`
  - tests/ui/test_obs_aib_01_ui.py `a7f8993f804dd359bc365942225d361c917b7f6f7833d22f5d1737402946fda8`
  - docs/testing/gs-p01-x1-tick-cases.md `b77ab3753e5ed3b3e1f2ff998b79c15c3a39072121b7180f996444404d583c73`

## 검토 R1(rcy-claude-p9, r2 대상, CHANGES_REQUESTED S3 2) 원문

CHANGES_REQUESTED — OBS-AIB-01-R2-REVIEW(비작성자). OPEN: S0 0 / S1 0 / S2 0 / S3 2.

**확인한 것.**
- OBS-4 수정(`guarded`)의 조건식은 G11b live 경로와 같다.
- content 표지는 G-P12c 삭제 계열 slot 동작을 바꾸지 않았다. 다른 세션으로 새지도 않았다.
- BASE 02·03 FAIL → 후보 4/4, 작성자 변이 7개의 기록 줄, 관련 14모듈 LF·CRLF 1,686/1,686(G-P12c 47 포함)을 독립 실행기로 재현했다.

**지적 둘.**
- ① **OBS-3 수정이 OBS-4 안내를 지운다(P9-01).** 이력 상태를 tick key에 넣었기 때문에, 이력 상태가 바뀌면 작업 상태 블록도 다시 그려진다. 작업 자신의 읽기가 이력 영수증을 무효화하는 일시적 경우(실제로 DHU가 나는 대표 경로)가 있다. 그때 준비 차단 안내가 다음 tick(250 ms)에서 이전 작업 상태로 덮인다. 내 probe P5에서 실측했다.
- ② **표지 범위가 행으로 고정되지 않았다(P9-02).** "어떤 거부든" 세운다는 점과 "다른 세션에서 표지가 소진된다"는 점이다. 내 변이 MP9-1·MP9-2가 작성자 4행을 통과한다.

# OBS-AIB-01 r2 비작성자 검토 R1(p9)

## 0. 대상·독립성·방법

- **배정.** root 배정 r107이다.
- **검토자.** rcy-claude-p9다. 작성자(rcy-claude-p8)가 아니다. 모두 Claude이므로 D06 예외다. 실제 GUI 표시·스크린리더는 대체하지 않는다.
- **대상.** `build/obs-aib-01/r2/`
  - report `0777634d…`(REVIEW_READY)
  - 봉인 case-space-r2 `a09b99a9…`(2026-12-23T14:18:28Z, 후보 0)
  - 후보:

    | 파일 | sha256 | blob |
    | --- | --- | --- |
    | `ai_bridge.py` | `f9c57efd…` | `dd8cc96` |
    | `content.py` | `cf69190a…` | `1151337` |
    | `tests/ui/test_obs_aib_01_ui.py` | `9b56b050…` | `dae193d` |
    | 사례 문서 | `8b4a07e4…` | `3adbe68` |

- **판정.** `build/obs-3-4-memo/decisions-r1.json`(`e2283c98…`), `decisions-r2.json`(`f451dbf4…`)
- **기준.** BASE `ad4a7b1`. `content.py`는 main `0a4f28f`과 bytes가 같다.
- **기계 확인.**
  - `candidate.diff`(`da2ab8b8…`)의 앞뒤 blob id가 BASE blob(`bd099a7`·`a2352c2`·`d0d683d`)과 후보 blob에 정확히 대응한다.
  - 후보 4파일의 CR은 0이다.
  - 사례 문서는 `ad4a7b1` bytes 뒤에 `§OBS-AIB-01` 절만 덧붙였다.
- **방법.**
  - 독립 실행기 `tools/run.py`(`063520c6…`): `git archive <기준>`의 각 파일을 blob id로 대조하고 후보를 덮는다. CRLF는 모든 `.py`를 바꾼다. TEMP는 C:이고 L34를 assert한다.
  - 변이는 작성자 정의를 내 생성기 `tools/make_mutants.py`(`c221cf1b…`)로 다시 구현하고, 내 변이 3개를 더했다(`mutants/index.json` `69bf7f9f…`).
  - 검토 전용 probe 시험 `tools/test_p9_obs_aib_probe.py`(`f9596b59…`)는 제품 시험이 아니다. 실제 MainWindow에서 돌렸다.
  - 실행 기록은 `runs/<label>/`, probe 기록은 `probe/<tree>/P*.json`이다.
  - 시험 프로세스는 한 번에 하나였고, 자동 retry는 0이다.

## 1. OBS-4 — `guarded`와 G11b live 경로

| 항목 | 후보 `guarded`(`ai_bridge.py:401-405`) | G11b `_live_tick`(`ad4a7b1` `:1531-1538`) |
| --- | --- | --- |
| 조건 | `isinstance(error, (StateConflict, ValidationError)) and error.args == ("DELETION_HISTORY_UNAVAILABLE",)` | `isinstance(error, (ValidationError, StateConflict)) and error.args == ("DELETION_HISTORY_UNAVAILABLE",)` |
| 결과 | `NormalizedFailure("DELETION_HISTORY_UNAVAILABLE", outcome_known=normalize_failure(error).outcome_known)` | 보류 안내 `_LIVE_HOLD_TEXT["DELETION_HISTORY_UNAVAILABLE"]` |

- **같다.** 두 예외는 형제 클래스다(`domain/__init__.py:25·29`, 둘 다 `ValueError`).
- `normalize_failure`(`jobs/failures.py:90-101`)는 두 형을 같은 갈래로 다룬다. code는 `args[0]`, `outcome_known`은 속성 기본값 True다. 그래서 두 형의 `NormalizedFailure`가 같다.
- 실제로 저장 계층은 `ValidationError(DHU)`를 낸다(`storage/deletion_history.py:41·92·…`). 내 probe P5에서도 작업 자신의 읽기가 `ValidationError('DELETION_HISTORY_UNAVAILABLE',)`를 냈다.
  - BASE: "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED · 원본은 보존됩니다.", 콜백 `OPERATION_FAILED_MEDIA_PRESERVED`
  - 후보: 준비 차단 안내, 콜백 `DELETION_HISTORY_UNAVAILABLE`
  - 수정이 실제 경로에서 물린다.

## 2. OBS-3 — content 표지와 G-P12c

**코드(`content.py`).**
- 표지를 세우는 곳은 거부 분기 하나다(`:438`, 어떤 거부 사유든).
- 다시 그리기 조건에 `getattr(self, "_load_refused", False)`가 더해졌다(`:468`).
- 성공 load 끝에서 표지를 내린다(`:471`).
- 다른 slot(`_version_changed`·`select_version`·`saved`)은 표지를 세우지도 보지도 않는다.
- 안내를 지우는 것은 `show_transcript` 끝의 `status` 갱신이다(`:799`).

**검토 probe(BASE `ad4a7b1` 대 후보, 같은 MainWindow fixture).**

| 행 | 순서 | BASE | 후보 | 판단 |
| --- | --- | --- | --- | --- |
| P1 | 같은 세션, 이력 외 거부(`ValidationError("P9_PROBE_BROKEN")`, "unreadable") → 같은 revision 성공 load | 다시 그리기 0, 안내 남음 | 다시 그리기 1, 안내 지워짐, 표지 내림 | 판정 r2 문구("거부 안내를 쓴 load")대로의 새 동작. 작성자 행에는 없다(P9-02) |
| P2 | A 이력 거부 → B 성공 load ×2 → A 성공 load ×2 | 다시 그리기 1·0·1·0 | **같다** 1·0·1·0. B의 첫 load에서 표지 내림 | 다른 세션으로 새지 않는다 |
| P3 | 영구 삭제 거부 ×3(G-P12c 삭제 계열) | 다시 그리기 0, 삭제 안내 매번 | **같다**(표지는 True로 남지만 성공 load가 없다) | G-P12c 동작 불변 |
| P4 | 이력 거부 → 편집 중 load(조기 반환) → 편집 끝 뒤 성공 load | 다시 그리기 0 | 조기 반환 동안 표지 유지, 뒤에 1회 | 편집 보호(조기 반환) 불변. 표지는 다음 성공 load까지 남는다 |

- 다른 revision으로 바뀌는 load는 BASE 조건(`revision_id` 다름)이 이미 다시 그린다. 표지는 결과를 바꾸지 않고 내려가기만 한다(코드 확인).
- **G-P12c 47행.** 관련 14모듈 실행에서 `test_content_deletion_slots_ui.py`는 LF·CRLF 모두 47/47이다(junit 집계, 실패·건너뜀 0).

## 3. 독립 실행(기준 `ad4a7b1`)

| label | 내용 | 결과 |
| --- | --- | --- |
| `base-tests` | BASE 제품 + 새 시험 | 2 failed / 2 passed: **02**(`:84`, "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED…"), **03**(`:112`, load 1회). 작성자와 같다 |
| `cand-new` | 후보 | **4 passed** |
| `mods-lf` / `mods-crlf` | 관련 14모듈(작성자 `work/modules.txt`) | **1,686 / 1,686**, **1,686 / 1,686**. G-P12c 47/47 |
| `a11y-subset-lf` | `test_basis_a11y_ui.py` 중 n·r·t·x·y·z·trace·e(tick·poll·알림·편집과 닿는 함수) | **270 passed**(984 deselected), 7.3 s |
| 정적 | 후보 3파일 ruff check·format | PASS. mypy는 작성자 기록(101파일 0 issue)을 인용한다 |

- **L34.** 실행마다 실행기가 RAM ≥ 6 GB, commit ≥ 2 GB를 assert했다(모두 통과). TEMP 잔여는 0이다.

## 4. 변이(새 모듈 4행, 각 1회)

| ID | 구분 | 결함 | 결과(실패 행·줄) |
| --- | --- | --- | --- |
| MO1 | 작성자 정의 재구현 | `guarded`를 `StateConflict`만으로 | KILLED: 02(`:84`) |
| MO2 | 작성자 정의 재구현 | key에서 이력 상태 제외 | KILLED: 03(`:112`) |
| MO3 | 작성자 정의 재구현 | key가 매 tick 바뀜(`object()`) | KILLED: 04(`:134`) |
| MO5 | 작성자 정의 재구현 | load 전 상태만 기억 | KILLED: 03(`:112`) |
| MC1 | 작성자 정의 재구현 | 표지를 세우지 않음 | KILLED: 03(`:113`) |
| MC2 | 작성자 정의 재구현 | 표지를 내리지 않음 | KILLED: 03(`:117`) |
| MC3 | 작성자 정의 재구현 | 조건 없이 다시 그림 | KILLED: 03(`:117`) |
| **MP9-1** | 내 변이 | 표지를 이력 사유에서만 세움 | **SURVIVED**(4 passed). probe P1에서 후보와 갈린다(다시 그리기 0, 안내 남음) |
| **MP9-2** | 내 변이 | 같은 세션 load에서만 표지를 내림 | **SURVIVED**(4 passed). probe P2 둘째 단계에서 갈린다(B를 한 번 더 다시 그림) |
| **MP9-3** | 내 변이 | `guarded`가 모든 예외 형의 `("DELETION_HISTORY_UNAVAILABLE",)`를 같게 봄 | **SURVIVED**(4 passed). 관찰 O-2 |

- 작성자 변이 7개는 작성자 보고의 행과 줄에서 그대로 죽었다.

## 5. 발견

### P9-01 · S3 — 이력 상태가 바뀌면 작업 상태 블록도 다시 그려져, 일시적 경로에서 OBS-4 준비 차단 안내가 다음 tick에 덮인다

- **구조.**
  - `_selected_tick`은 key가 바뀌면 두 일을 한다. ① 바쁘지 않을 때 key를 기억하고 `panel.load`. ② `if jobs:`이면 최근 작업의 상태를 `job_status`에 다시 쓴다(`ai_bridge.py:1414-1474`).
  - 후보는 이력 상태를 key에 넣었으므로, 이력 상태만 바뀌어도 ②가 돈다.
  - 작업이 제출 전에 거부되면 `_last_snapshot`은 비워지지 않는다. `_last_snapshot = ""`는 `submitted` 두 곳(`:902`·`:1002`)과 초기화(`:378`)뿐이다.
- **probe P5(BASE 대 후보).** 세션에 작업 1개가 있는 fixture로 했다.
  1. tick으로 READY key를 기억시켰다.
  2. 작업 동작이 자기 읽기(`active_transcript`)에서 journal 읽기 실패(`_writer_intent` OSError)를 만나게 했다. 그러면 영수증이 무효화되고 `ValidationError(DHU)`가 난다.
  3. tick 1회, 감사 READY, tick 1회를 차례로 돌렸다.

  | 시점 | BASE `job_status` | 후보 `job_status` |
  | --- | --- | --- |
  | 작업 거부 직후 | "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED · 원본은 보존됩니다." | "실행 준비 차단·작업 미접수 · 삭제 이력 확인 불가 · 새 전송 없음; 삭제 이력을 확인한 뒤 다시 요청하세요" |
  | 다음 tick | 그대로 | **"AI: SUCCEEDED · 기존 원본·결과 보존 · 이 PC · …"**(이전 작업 상태로 덮임) |
  | 감사 READY 뒤 tick | 그대로 | "AI: SUCCEEDED · …" |

- **영향.**
  - MainWindow tick은 250 ms(`ui/main.py:245`)다. 그래서 작업 자신의 읽기에서 처음 이력 실패가 나는 일시적 경우에는, 고친 안내가 화면에 250 ms 안팎만 남는다. 사용자는 요청 뒤 이전 작업의 "SUCCEEDED" 상태를 보게 된다.
  - 알림(announcer)은 `_show_preparation`에서 한 번 나간다. content 영역에는 "삭제 이력을 확인할 수 없어 …" 안내가 남는다.
  - 이력이 작업 전에 이미 UNAVAILABLE였고 직전 tick이 그것을 기억했다면 덮이지 않는다. 작업이 없는 세션도 덮이지 않는다.
- **왜 작성자 행이 못 보나.** 행 01·02는 동작이 `DHU`를 직접 던지게 하고 영수증을 무효화하지 않는다. 그래서 이력 상태가 READY로 남고 key가 바뀌지 않는다.
- **제안.**
  - 이력 상태는 **content 재load에만** 쓰고, 작업 상태 다시 그리기의 key에는 넣지 않는다. 예: load용 key(이력 상태 포함)와 상태용 key(지금 BASE key)를 나눈다.
  - P5 형태의 행을 하나 더한다. 작업 자신의 읽기에서 영수증 무효화 → 준비 차단 안내 → 다음 tick 뒤에도 안내 유지 → 감사 READY 뒤 content 재load 1회.
  - 변이: "상태 key에 이력 상태를 다시 넣음" → 새 행이 잡는다.
  - 고친 뒤에도 MO2·MO3·MO5가 죽는지 다시 확인한다.

### P9-02 · S3 — 표지의 범위(어떤 거부든, 다른 세션에서 소진)가 행으로 고정되지 않았다

- **판정 r2와 사례 문서.** "load가 거부 안내를 쓰면 표지를 세운다"(사유 무관). 문서 §OBS-AIB-01은 "같은 세션·같은 revision이어도 다시 그린다", "표지가 없으면 G-P12c 조건 그대로"다.
- **행 03의 범위.** 같은 세션의 **이력** 거부 하나만 본다.
- **결과.**
  - MP9-1(이력 사유에서만 표지)이 4행을 통과한다. 이력 외 일시 거부(예: "unreadable"·"missing") 뒤 같은 revision 성공 load에서 안내가 남는 회귀를 막지 못한다.
  - MP9-2(같은 세션 load에서만 표지를 내림)도 통과한다. A의 거부 뒤 B로 옮기면, B의 다음 같은 revision load가 한 번 더 다시 그린다. 이것이 root가 확인을 요청한 "다른 세션에서 지우지 않음"의 반례다.
  - 둘 다 내 probe(P1·P2)에서는 후보와 갈린다.
- **제안.** 행 두 개를 더한다(손 literal, 실제 MainWindow).
  - (a) 이력 외 거부(`ValidationError("…")` 또는 `KeyError`) 뒤 같은 revision 성공 load → 다시 그리기 1회, 안내 해제
  - (b) A 거부 → B 성공 load ×2 → B의 둘째 load 다시 그리기 0
  - 이 행들은 MP9-1·MP9-2를 잡는다.

## 6. 관찰(발견 아님)

- **O-1 tick 비용.** `_history_status()`는 tick마다 `deletion_history_status()`(root mutex 아래 O(1), `library.py:398-404`)를 부르고, load한 tick에서는 한 번 더 부른다. 같은 tick이 이미 `get_session`으로 root mutex를 잡는다. `test_seal_mutex.py`의 IDX-UI는 실제 tick이 아니라 `chunks()` 대리 tick을 재므로 이 변경의 영향을 받지 않는다.
- **O-2 MP9-3(모든 예외 형).** 실제로 `("DELETION_HISTORY_UNAVAILABLE",)`를 args로 가진 다른 형은 없다. G11b live 경로는 두 형 밖을 `LIVE_READ_REFUSED`로 나눈다. "G11b와 같은 규칙"을 고정하려면 음수 행 하나(예: `RuntimeError(DHU)` → 준비 차단 아님)를 더할 수 있다. 선택 사항이다.
- **O-3 표지 선언.** `_load_refused`는 `__init__`에 없고 `getattr` 기본값으로 읽는다. 동작에는 문제가 없다. 다만 P3처럼 영구 거부 뒤 True로 남는 상태를 읽는 사람을 위해 `__init__`에서 False로 선언하는 편이 분명하다.
- **O-4 다른 slot의 낡은 이력 안내.** `_version_changed`·`select_version`·`saved`의 이력 거부 안내는 표지를 세우지 않는다. 다음 tick이 그 사이 감사로 READY를 이미 보면 안내가 남을 수 있다. OBS-3의 범위(tick load)는 아니므로 기록만 한다.
- **O-5 BASE의 content 영역.** P5에서 BASE는 작업 실패 뒤 content 상태가 "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."였다. 후보는 이력 거부 안내였다. OBS-4 수정이 예외 대신 `NormalizedFailure`를 돌려준 결과로 보이며, 후보 쪽이 사실에 맞다[원인은 추적하지 않음].
- **O-6 a11y 전체.** 1,254행 중 tick·poll·알림·편집과 닿는 270행만 돌렸고, 7.3 s였다. 전체는 작성자 표기와 이전 단위 관례대로 HEAVY 후보로 남긴다. 실측으로 보아 비용은 작을 것이다.

## 7. 확인하지 않은 것

- a11y 전체(1,254), 원격 CI, 실제 GUI 표시·스크린리더
- mypy 재실행(작성자 기록 인용)
- P9-01 제안의 구현 효과(제안만)

## 8. 운영

- **하위 에이전트.** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기 범위.** `build/obs-aib-01/review-p9-r1/`(report, checkpoint, tools, mutants, runs, probe)와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 자동 메모리에는 쓰지 않았다.
- probe 기록 경로를 한 번 잘못 넘겨 `probe$id` 폴더가 생겼다. 내 산출 폴더 안이라 지우고 올바른 경로로 다시 돌렸다.

## 검토 R2(rcy-claude-pb, r3 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — OBS-AIB-01-R3-RECHECK(비작성자, rcy-claude-pb). OPEN: S0 0 / S1 0 / S2 0 / S3 1.

**닫힌 것.**
- **P9-01:** 작업 상태 key는 BASE와 글자 그대로 같다. 이력 영수증 상태는 content 재load 갈래에서만 쓰인다. p9 P5 형태를 inventory 대기와 선택 확인을 넣어 다시 돌렸다. 후보에서는 준비 차단 안내가 다음 tick에도, 감사 READY 뒤 tick에도 그대로 남았다(재현 안 됨). 같은 probe를 MK tree에서 돌리면 첫 tick에 "AI: SUCCEEDED …"로 덮인다(재현됨).
- **P9-02:** 행 06·07이 MP9-1·MP9-2를 06:218·07:243에서 실제로 잡는다.
- **G-P12c:** 삭제 계열 slot은 코드상 바뀌지 않았다. 47행은 LF·CRLF 모두 통과했다.
- **변이:** 작성자 변이 11개를 내 생성기로 다시 구현해 돌렸다. 11개 모두 작성자 보고와 같은 행·줄에서 죽었다.

**남은 것 하나(PB3-01, S3).** 새 갈래의 "바쁘지 않을 때만 load" 조건을 고정하는 행이 없다. 코드는 바쁠 때 load하지 않는다(probe로 확인). 그러나 조건을 지운 변이 MPB-1이 새 8행과 기존 바쁨·live tick 모듈 48행을 모두 통과한다. 행 하나로 닫힌다. 제품 코드는 바꿀 필요가 없다.

# OBS-AIB-01 r3 비작성자 재확인(pB)

## 0. 대상·독립성·방법

- **배정·역할:** root 배정 r113. 검토자는 rcy-claude-pb이고, 이 단위의 작성자(rcy-claude-p8)가 아니다. 모두 Claude라 D06 예외다. 실제 GUI 표시·스크린리더는 대체하지 않는다. 자기 최종 승인이 아니다.
- **대상:** `build/obs-aib-01/r3/`
  - report `da3188ad…`(REVIEW_READY)
  - 봉인 `case-space-r3.md` `34209915…`(봉인 2026-12-23T15:02:18Z, 후보 0)
  - 후보 파일:

    | 파일 | sha256 | blob |
    | --- | --- | --- |
    | `ai_bridge.py` | `8d6c811c…` | `a332170` |
    | `content.py` | `7cb35dd0…` | `bddeffb` |
    | 시험 | `3883e7a9…` | `319f1c8` |
    | 사례 문서 | `ff926a73…` | `95b40b8` |
- **근거:** p9 R1 `../review-p9-r1/report.md` `ccf6338b…`, 판정 `decisions-r1` `e2283c98…`·`r2` `f451dbf4…`·`r3` `9b063493…`
- **기준:** BASE `ad4a7b1`
- **기계 대조:**
  - `candidate.diff`의 `index` 줄이 BASE blob(`bd099a7`·`a2352c2`·`d0d683d`)과 후보 blob에 정확히 대응한다.
  - 후보 파일의 CR은 0이다.
  - 사례 문서는 `ad4a7b1` bytes(16,480 B, `0273bf25…`)를 접두로 갖고 4,840 B를 덧붙였다.
- **독립 도구:** `tools/`, 작성자 실행기·변이 스크립트는 쓰지 않았다.

  | 도구 | sha256 | 하는 일 |
  | --- | --- | --- |
  | `build_tree.py` | `aee45e0b…` | `ad4a7b1` 내보내기 → BASE blob 대조 → 후보 덮기 → 변이 정확 치환(각 1회 단언) → 줄바꿈 전수 단언 |
  | `run.sh` | `1e015d7e…` | 실행마다 L34 단언, 시험 프로세스 1개, `-W error::ResourceWarning` |
  | `test_pb_obs_aib_probe.py` | `23748d39…` | 검토 전용 probe, 제품 시험 아님 |

- **줄바꿈 tree:**
  - 이 clone은 `core.autocrlf=true`이고 `git archive`가 그것을 따른다. 그래서 그냥 내보내면 저장소 파일은 CRLF, 덮은 후보는 LF인 섞인 tree가 된다. 처음 만든 tree에서 이것을 발견해 버렸다.
  - LF tree는 `-c core.autocrlf=false`로 내보내고 `.py` 246개에 CR 0을 단언했다.
  - CRLF tree는 `.py` 245개(후보 포함)를 모두 CRLF로 바꾸고 단언했다.
- **실행 범위:** 가벼운 실행만 했다(pA HEAVY 중). 14모듈 전체는 돌리지 않았다.
- **L34:** 24회 실행 모두 통과했다. 최저 RAM 13.27 GB, 커밋 9.23 GB였다.

## 1. P9-01 — tick key 분리

**코드(`ai_bridge.py`, BASE 대비 +21/−1).**
- `_selected_tick`의 `key = str([...])` 여섯 항목은 BASE와 글자 그대로 같다. 이력 상태는 key에 없다.
- `if key != self._last_snapshot:` 블록(작업 상태 다시 그리기)도 같다. 다른 점은 load 뒤 `_last_load_history = self._history_status()` 한 줄뿐이다.
- 새 갈래는 `key == self._last_snapshot and 이력 상태 != _last_load_history and not self.busy and not self.window.busy`일 때 `panel.load` 뒤 기억값을 갱신한다. `job_status`·`show_ai_status`·알림은 건드리지 않는다.
- 이력 상태 값은 `READY`/`UNAVAILABLE` 둘뿐이다(`library.py:398-404`). 그래서 새 갈래는 전이 때만 돈다.
- `guarded`는 `(StateConflict, ValidationError)` + `args == (DHU,)`이고 r2와 같다.

**probe PB5(p9 P5 형태).** 세션에 SUCCEEDED 작업 1개가 있다. inventory가 끝나기를 기다리고, tick으로 READY를 기억시킨다. 작업의 자기 읽기(`active_transcript`)에서 `_writer_intent` OSError를 내면 영수증이 무효화되고 `ValidationError(DHU)`가 난다. 이어서 tick, 감사 READY, tick, tick 2회를 돌렸다.

| 시점 | BASE | 후보 | MK tree(r2 방식) |
| --- | --- | --- | --- |
| 작업 거부 직후 `job_status` | "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED…" | 준비 차단 안내 | 준비 차단 안내 |
| 선택 유지 | true | true | true |
| tick 1: `job_status` / load | 그대로 / 0 | **준비 차단 안내 유지** / 1(content는 이력 거부 안내) | **"AI: SUCCEEDED …"로 덮임** / 1 |
| 감사 READY 뒤 tick: `job_status` / load | 그대로 / 0 | **안내 유지** / 2(content 다시 그림) | SUCCEEDED / 2 |
| tick 2회 더: load | 0 | **2(반복 없음)** | 2 |

- 결론: p9 P5는 r3 후보에서 재현되지 않는다. 같은 probe가 MK tree에서는 재현되므로, probe가 차이를 볼 수 있다는 것도 확인됐다.
- 기록: `probe/probe-{base,cand,mut-MK}/PB5.json`

**바쁠 때(PB6·PB7·PB8).** 영수증을 무효화한 뒤 `bridge.busy` 또는 `window.busy`를 세운 채 tick했다.

| probe | 후보 | MPB-1(바쁨 조건 제거) | MPB-2(새 갈래가 기억값을 갱신하지 않음) |
| --- | --- | --- | --- |
| PB6 bridge 바쁨 tick의 load | **0** | 1 | — |
| PB7 window 바쁨 tick의 load | **0** | 1 | — |
| PB8 바쁨 → 풀림(여전히 UNAVAILABLE) → 다음 tick → 감사 READY 뒤 tick, 누적 load | **0 → 1 → 1 → 2** | 1 → 1 → 1 → 2 | 0 → 1 → **2**(매 tick 반복) → 2 |

- 후보는 바쁠 때 load하지 않는다. 미뤄 둔 load는 바쁨이 풀린 첫 tick에서 한 번 일어나고, UNAVAILABLE이 계속돼도 반복하지 않는다(작성자 O-r3-3과 맞음).
- 바쁠 때 `job_status`는 그대로였다.
- 기록: `probe/probe-*/PB6·PB7.json`, `probe/probe8-*/PB8.json`. PB8은 PB5~7을 돌린 뒤 probe 파일에 더했다. 그래서 위 sha256은 PB8을 포함한 최종본이고, PB5~7 본문은 같다.

## 2. G-P12c 삭제 계열 slot

- **`content.py` 변경(+4):**
  - `__init__`에서 `_load_refused = False`를 선언한다.
  - 거부 분기에서 표지를 세운다(사유 무관).
  - 다시 그리기 조건에 `or self._load_refused`를 더했다.
  - 성공 load 끝에서 표지를 내린다.
  - `_version_changed`·`select_version`·`saved`·`_unreadable`·`_show_unavailable`는 바뀌지 않았다.
- **삭제 의도 거부(영구):** 성공 load가 없으므로 다시 그리기 결과가 BASE와 같다. 영수증도 READY로 남는다(행 04가 단언). 그래서 새 tick 갈래도 돌지 않는다.
- **G-P12c 47행:** LF·CRLF 모두 47/47(새 8행과 함께 55/55)이다.

## 3. P9-02 — 행 06·07

- **행 06:** `ValidationError("OBS_AIB_01_BROKEN")`(G-P12c 사유 "unreadable") 거부 뒤, 같은 세션·같은 revision의 성공 load에서 다시 그리기가 1회이고 안내가 지워진다. MP9-1(표지를 이력 사유에서만 세움)에서는 다시 그리기가 0이라 `:218`에서 죽는다.
- **행 07:** 실제 STT 작업으로 둘째 세션 B를 만든다. A가 이력 거부된 뒤 B를 두 번 load하면, 둘째 load의 다시 그리기는 0이다. MP9-2(같은 세션 load에서만 표지를 내림)에서는 표지가 B로 넘어가 둘째 load가 다시 그려지므로 `:243`에서 죽는다.
- 두 행 모두 p9 P1·P2의 순서를 손 literal과 실제 MainWindow로 고정했다.

## 4. 독립 실행(기준 `ad4a7b1`)

| label | 내용 | 결과 |
| --- | --- | --- |
| `base-new` | BASE + 새 시험 | 4 failed / 4 passed. **02:88, 03:116, 05:194, 06:218**(작성자와 같음) |
| `cand-lf` | 후보 LF: 새 8행 + `test_content_deletion_slots_ui.py` | **55 passed** |
| `cand-crlf` | 후보 CRLF: 같은 두 모듈 | **55 passed** |
| `probe-*`, `probe8-*` | §1 probe(BASE·후보·MK·MPB-1·MPB-2) | 기록만, 제품 단언 없음 |
| `mpb1-busy-mods` | MPB-1 tree에서 `test_operation_busy_ui.py`·`test_g11b_live_tick_defense_ui.py` | 48 passed(MPB-1 생존) |

## 5. 변이(새 8행, 각 1회, 내 재구현)

| ID | 변이 | 결과(실패 행 : 줄) | 작성자 보고와 |
| --- | --- | --- | --- |
| MO1 | `guarded`를 `StateConflict`만으로 | KILLED 02:88, 05:194 | 같음 |
| MO2 | content 재load 갈래 끔 | KILLED 03:116, 05:202 | 같음 |
| MO3 | 상태 key가 매 tick 바뀜(key에 `uuid4().hex`) | KILLED 04:138, 05:197 | 같음 |
| MO5 | 두 갈래 모두 load 전 영수증 상태를 기억 | KILLED 03:116 | 같음 |
| MK | 상태 key에 이력 상태를 다시 넣음 | KILLED 05:197 | 같음 |
| MC1 | 표지를 세우지 않음 | KILLED 03:117, 05:204, 06:218 | 같음 |
| MC2 | 표지를 내리지 않음 | KILLED 03:121, 07:243 | 같음 |
| MC3 | 조건 없이 다시 그림 | KILLED 03:121, 07:243 | 같음 |
| MP9-1 | 표지를 이력 사유에서만 세움 | KILLED 06:218 | 같음 |
| MP9-2 | 같은 세션 load에서만 표지를 내림 | KILLED 07:243 | 같음 |
| MP9-3 | `guarded`가 모든 예외 형의 DHU args를 매핑 | KILLED 08:258 | 같음 |
| **MPB-1** | **새 갈래의 `not self.busy and not self.window.busy` 제거** | **SURVIVED**(8 passed) | 내 변이 |
| MPB-2 | 새 갈래가 load 뒤 `_last_load_history`를 갱신하지 않음 | KILLED 05:202 | 내 변이 |

- 판정 r3이 다시 확인하라고 한 MO2·MO3·MO5는 분리 뒤에도 죽는다.
- 기록: `runs/mutants.txt` `b94f0719…`, `runs/mut-*.log·xml`

## 6. 발견

### PB3-01 · S3 — 새 갈래의 바쁨 조건이 행으로 고정되지 않았다

- **사실:**
  - 봉인 case-space r3의 F2'(tick key 분리) 절은 "바쁘지 않으면 content만 한 번 다시 load한다"를 규칙으로 적었다. 코드도 그렇다(§1 PB6~8).
  - 그러나 이 조건을 지운 MPB-1이 새 8행을 모두 통과한다. 기존 `test_operation_busy_ui.py`·`test_g11b_live_tick_defense_ui.py` 48행도 통과한다.
  - 새 8행 가운데 tick 중 바쁜 상태를 만드는 행은 없다.
- **영향:** 조건이 빠져도 시험이 실패하지 않는다. 빠지면 작업이 돌고 있는 동안 GUI가 content를 다시 읽는다. BASE의 key 갈래는 같은 조건으로 그것을 막는다. 지금 제품 동작은 맞으므로 S3다.
- **제안:**
  - 행 하나(행 09)를 더한다. 손 literal, 실제 MainWindow, 시험이 센 load 수로, PB8 순서를 그대로 쓴다.
    1. 영수증 무효화
    2. `bridge.busy` 중 tick → load 0, `job_status` 불변
    3. 바쁨 해제 tick → load 1
    4. UNAVAILABLE 유지 tick → load 1(반복 없음)
    5. 감사 READY 뒤 tick → load 2
  - 이 행은 MPB-1(2단계에서 1)과 MPB-2(4단계에서 2)를 잡는다. 작성자 O-r3-3(영구 UNAVAILABLE 반복 없음)도 함께 고정한다.
  - `window.busy` 갈래까지 고정하려면 같은 행을 `window.busy`로 매개변수화한다.
  - 변이 목록에 MPB-1을 더한다.
  - 제품 코드 변경은 없다.

## 7. 관찰(발견 아님)

- **O-1 줄바꿈 tree 만들기:** 이 clone에서 `git archive`는 autocrlf를 따라 CRLF를 낸다. 그래서 "LF tree"는 `-c core.autocrlf=false`로 내보내야 한다. 작성자 실행기(`work/run.sh`)는 이미 만든 tree를 받으므로 그 tree를 어떻게 만들었는지는 확인하지 않았다. 내 LF·CRLF 실행은 둘 다 전수 단언 뒤에 했다.
- **O-2 재load 빈도:** 영수증 상태가 두 값뿐이라 새 갈래의 load는 READY↔UNAVAILABLE 전이 때만 일어난다. 반복 없음은 PB5·PB8에서 확인했다.
- **O-3 봉인본 §4 숫자:** "변이 13개"라고 썼으나 정의된 것은 11개다. 작성자가 보고 §6에서 이미 정정했다.
- **O-4 MO3 구현:** 작성자 정의 "상태 key가 매 tick 바뀜"을 `uuid4().hex`로 구현했다. `object()`는 주소 재사용으로 key가 우연히 같아질 수 있어 피했다. 결과 줄은 작성자와 같다.

## 8. 확인하지 않은 것

- 관련 14모듈 전체(작성자 1,690/1,690 인용), a11y 전체(1,254행), mypy·ruff 재실행(작성자 기록 인용)
- 원격 CI, 실제 GUI 표시·스크린리더
- 제안한 행 09의 실제 구현(probe PB8로 동작만 확인)

## 9. 운영

- **하위 에이전트:** 0이다. Workflow 도구는 쓰지 않았다.
- **쓰기:** `build/obs-aib-01/review-pb-r3/`(report, checkpoint, tools, runs, probe)와 scratchpad `pbr3/`(실행 tree, 끝나고 지움)뿐이다.
- **쓰지 않은 곳:** Git, 공유 src·tests·docs, 자동 메모리. 작성자 산출(`r3/`)은 읽기만 했다.
- **시험 프로세스:** 한 번에 하나였고, 자동 retry는 0이다.

## 검토 R3(rcy-claude-pb, r4 대상, ACCEPTABLE 열린 발견 0) 원문

ACCEPTABLE — OBS-AIB-01-R4-RECHECK(비작성자, rcy-claude-pb). OPEN: S0 0 / S1 0 / S2 0 / S3 0. PB3-01 닫힘.

**확인한 것.**
- **제품:** `ai_bridge.py`·`content.py`는 r3 후보와 bytes가 같다(`cmp`, diff blob `a332170`·`bddeffb`).
- **시험:** 시험 파일은 r3 시험을 접두로 그대로 두고 행 09(51줄)만 덧붙였다.
- **행 09:** 판정 순서를 손 literal로 고정했다. 바쁜 tick에서 load 0 → 바쁨 해제 tick 1 → UNAVAILABLE 유지 tick 1 → 감사 READY 뒤 2이고, 모든 단계에서 `job_status`가 불변이다. `bridge.busy`·`window.busy` 두 출처로 나뉜다.
- **실행:** 내 독립 tree에서 새 10행을 돌렸다.

  | tree | 결과 |
  | --- | --- |
  | BASE | 02·03·05·06·09×2 FAIL(작성자와 같은 줄) |
  | 후보 LF·CRLF | 10/10 |
  | MPB-1 | 09-bridge·09-window `:298`(바쁜 tick load 0 단언)에서 죽음 |
  | MPB-2 | 05 `:202`, 09×2 `:306`(UNAVAILABLE 유지 tick load 1 단언)에서 죽음 |

# OBS-AIB-01 r4 비작성자 재확인(pB)

## 0. 대상·독립성·방법

- **배정:** root r121 (1). 검토자는 rcy-claude-pb이고 작성자(rcy-claude-p8)가 아니다. 모두 Claude라 D06 예외다. 실제 GUI·스크린리더는 대체하지 않는다. 자기 최종 승인이 아니다.
- **대상:** `build/obs-aib-01/r4/`
  - report `fe9608ca…`(REVIEW_READY)
  - 봉인 `case-space-r4.md` `f7c95711…`(2026-12-23T16:05:24Z, 후보 0, seal `23d153f6…`)
  - 시험 `a7f8993f…`(blob `16410fa`)
  - `candidate.diff` `6309f09d…`
- **근거:**
  - 내 r3 재확인 `../review-pb-r3/report.md` `504a3179…`(PB3-01)
  - 판정 `build/obs-3-4-memo/decisions-r4.json` `c82d1e15…`
- **기준:** BASE `ad4a7b1`.
- **도구:** r3 검토 도구를 r4 경로로만 바꿔 썼다. 작성자 실행기·변이 스크립트는 쓰지 않았다.
  - `tools/build_tree.py` `de79e7d8…`: `-c core.autocrlf=false`로 내보내고 BASE blob을 대조한 뒤 후보를 덮는다. 변이는 정확 치환(각 1회 단언)이고, `.py` 245개의 줄바꿈을 전수 단언한다.
  - `tools/run.sh` `408a3755…`: 실행마다 L34를 단언하고, 시험 프로세스는 1개다.
- **L34:**
  - 배정을 받았을 때 여유 RAM이 5.49 GB(pA HEAVY 중)라 실행을 보류했다. 그 사이 실행이 필요 없는 (2) STG-TORN-01 계약을 먼저 썼다.
  - 30초 간격 감시로 8.68 GB / 커밋 5.86 GB 회복을 확인한 뒤 실행했다.
  - 실행 5회의 최저값은 RAM 7.32 GB, 커밋 4.49 GB였다.

## 1. 정적 대조

| 항목 | 결과 |
| --- | --- |
| 제품 2파일 | r3 후보와 `cmp` 같음. `candidate.diff`의 제품 `index` 줄 = r3(`bd099a7..a332170`, `a2352c2..bddeffb`) |
| 시험 파일 | r3 시험 bytes를 접두로 갖고 +2,478 B / +51줄, CR 0 |
| 사례 문서 | `ad4a7b1` bytes 접두, +5,815 B, CR 0 |
| 봉인 시각 | 판정 r4(16:04:10Z) 뒤, 후보 0일 때(16:05:24Z) |
| 행 09 순서 | inventory 대기 → tick으로 READY 기억 → `job_status` 저장 → journal 읽기 실패 대역 → 패널 store 자기 읽기가 `ValidationError(DHU)`, 영수증 UNAVAILABLE → 바쁨(`try/finally`) tick: load 0·`job_status` 불변(`:298`) → 해제 tick: load 1(`:303`), 여전히 UNAVAILABLE → 유지 tick: load 1(`:306`) → 감사 READY → tick: load 2(`:310`). 판정 r4 문구와 같다 |
| 매개변수화 | `OBS-AIB-01-09-bridge`(`bridge.busy`), `OBS-AIB-01-09-window`(`window.busy`) |

## 2. 실행(새 10행만, 기준 `ad4a7b1`)

| label | tree | 결과 | 실패 행 : 줄 |
| --- | --- | --- | --- |
| `base-new` | BASE + r4 시험(LF) | 6 failed / 4 passed | 02:88, 03:116, 05:194, 06:218, 09-bridge:303, 09-window:303(작성자와 같음) |
| `cand-lf` | 후보 LF | **10 passed** | — |
| `cand-crlf` | 후보 CRLF(`.py` 245개 CRLF) | **10 passed** | — |
| `mut-MPB-1` | 새 갈래의 바쁨 조건 제거 | 2 failed / 8 passed | **09-bridge:298, 09-window:298** |
| `mut-MPB-2` | 새 갈래가 기억값을 갱신하지 않음 | 3 failed / 7 passed | **05:202, 09-bridge:306, 09-window:306** |

- 기록: `runs/<label>.log·xml`, `runs/summary.txt` `e4df8c19…`
- 두 변이의 실패 줄은 작성자 보고(MPB-1 `09:298`, MPB-2 `05:202·09:306`)와 같다.
- BASE에서 09가 `:303`에서 실패하는 것은 BASE에 새 갈래가 없어 해제 tick의 load가 0이기 때문이다. 판정이 요구한 "새 갈래가 있어야 통과"의 근거다.

## 3. 발견

없음. PB3-01은 판정 r4대로 닫혔다.

## 4. 관찰(발견 아님)

- **O-1:** 행 09는 MO5(load 전 영수증 상태 기억)를 잡지 않는다. 행 09의 재load는 load 전후 영수증이 모두 UNAVAILABLE이라 구별되지 않는다. 작성자가 이미 밝혔고, MO5는 행 03이 잡는다(r3에서 확인).
- **O-2:** 행 09는 마지막 load 뒤 content 안내가 지워졌는지는 단언하지 않는다(load 수와 `job_status`만 본다). 그 성질은 행 03·05가 고정하므로 빈틈은 아니다.
- **O-3:** 실행 전 L34 보류 때문에 r121의 (1)·(2) 순서를 바꿔 (2)를 먼저 마쳤다(`build/stg-torn-01-contract/r1/report.md` `be5207f8…`).

## 5. 확인하지 않은 것

- 관련 14모듈 전체(작성자 1,692/1,692 인용), a11y 전체, mypy·ruff 재실행(제품 bytes가 r3와 같아 r3 기록 인용)
- 작성자 변이 11개의 재실행(제품이 r3와 같고 r3에서 내 재구현으로 모두 확인함). 이번에는 판정이 요구한 MPB-1·MPB-2만 돌렸다.
- 원격 CI, 실제 GUI 표시·스크린리더

## 6. 운영

- **하위 에이전트·Workflow:** 하위 에이전트 0, Workflow 미사용.
- **쓰기:** `build/obs-aib-01/review-pb-r4/`(report, checkpoint, tools, runs)와 scratchpad `pbr4/`(실행 tree, 끝나고 지움)뿐이다.
- **쓰지 않은 곳:** Git, 공유 src·tests·docs, 자동 메모리. 작성자 산출은 읽기만 했다.
- **시험 프로세스:** 한 번에 하나였고, 자동 retry는 0이다.
