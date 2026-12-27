**UI-STALE-WARNING 사례 문서. 아래 두 부분은 구현 봉인(`build/ui-stale-warning/impl/seal/seal.txt`, 2026-12-26T20:23:15Z, 코드 전)의 계약과 경우의 수를 bytes 그대로 둔 것이다. 구현에서 정한 것과 실행 사실은 끝의 구현 기록에 있다.**


---

<!-- seal/contract.md sha256 fd4aadd8efd68e7a6718747254cb1749850143715b3b706c4e3bfece3dd8de54 (unchanged) -->

**구현 봉인본(rcy-claude-pb, root 배정 r431, 판정 `build/ui-stale-warning/decisions-r4.json`). r3 초안(`r3/contract-draft.md` `6dd592e049ac2b9e`, `r3/case-space-draft.md` `d78f56a1c5ee5cfe`; p8 r3 재확인 `review-p8-r3/report.md` `a724932d` ACCEPTABLE S3 2)에 S3-1(창 행 셋)·S3-2(분모 문장 둘)·관찰 O-1 한 줄만 고쳤다. 고친 곳마다 "(봉인 고침·더함, p8 r3 …)" 표시가 있고 목록은 `changes.md`다. 봉인 기록은 `seal.txt`(코드 전). 아래 r3 머리의 "초안"·"실행 0" 문장은 r3 때의 기록이다.**

**UI-STALE-WARNING 계약 초안 r3(rcy-claude-pb, root 배정 r416, 판정 `build/ui-stale-warning/decisions-r2.json` `13b022c7`). r2 재확인 `review-p8-r2` `71b9e072`(S2 1·S3 2·관찰 1)을 반영했다. 설계만: 코드 0, 실행 0(분모 도구만). 기준은 사슬 맨 위 `c95dab89`. 경우의 수는 같은 폴더의 `case-space-draft.md`. 재확인은 p8. 자기 최종 승인 아님.**

# UI-STALE-WARNING — 낡은 시작 실패 경고의 해결과 남은 보존(P) 실패 글(계약 초안 r3)

## 0. r2 → r3

| 지적·판정 | r3 |
|---|---|
| **S2-1**(AP 뒤 pause·suspend 성공이 ack를 확정하는데 "확인하지 못했습니다"가 남음) | W8에 짝을 더했다. AP → pause·suspend 성공 ∧ `_ack_settled()`이면 새 글 START_FAILURE_PAUSE_RESOLVED를 쓴다(§2.3). 글은 그 성공이 보장하는 것만 말한다: 장치 종료 확인과 일시정지. 시작에 대한 주장은 0이다. 지난 일을 과거형으로 말하므로 뒤의 resume·stop 뒤에도 거짓이 되지 않는다. SW8-06의 기대를 바꾸고, 변이 UM-05는 낡은 글이 남는 변형을 죽이도록 뒤집었다 |
| **S3-1**(결정 함수 정의역 ↔ F의 C 축) | 안 (가)를 택했다. 함수가 `w2_clean: bool`을 받는다. D는 함수가 받는 관문 값(참·거짓 2)으로 정의한다(읽기 예외는 기존 `_ack_settled`가 거짓으로 접음, `ui/main.py:1628-1633`). 결정 함수 정의역 |Ω_fn| = 15 × 6 × 2 × 2 = 360이고 전수다. F 344는 그중 제품 경로 도달 칸이다(경우의 수 §1) |
| **S3-2**(제외 근거 확인 시점) | 검토 요청대로 했다. r2의 제외 짝 19 가운데 15는 틀렸다(아래). r3 제외는 4짝(MP × pause·start)뿐이고, 각각을 probe 행 PR-01~04로 경우의 수에 넣었다. 구현 첫 단계에 다른 행보다 먼저 돌리고, 결과가 다르면 추록으로 F에 넣는다 |
| **O-1**(AP → stop 관문은 늘 참) | 기록했다(§2.1 끝). 다시 읽어 보니 같은 사실이 AP → pause(`desktop.py:409`)·resume(`_begin_run` `:150`)·suspend(RECORDING이면 pause)에도 맞다. 관문은 원칙대로 둔다. UM-02가 닿는 곳은 관문 거짓 칸(단위)과 사실 주입 창 행뿐이다 |

**r2 제외 19짝 중 틀린 15짝:**
- 12짝(pause·suspend R × resume·start, stop R × start, AP × start)은 중간 성공의 관문 읽기가 실패하면 그 해결 쓰기가 빠져 실패 꼬리표가 남는 길로 닿는다.
- 3짝(start OPF × pause·resume·stop)은 OPF가 원인 모름이라 실패 직후 6상태를 보수적으로 포함한 결과다(`count_f.py` `START_STATES`). (봉인 고침, p8 r3 S3-2 (나)) r3 초안의 근거 "`RECORDING_ALREADY_ACTIVE`(살아 있는 세션에서 나는 OPF) 뒤"는 UI에서 닿지 않는다: 녹음 시작 단추는 `_recording_live() is False`일 때만 켜지고(`ui/main.py:709`), 그 code는 UI에서 CREATED에서만 나며 그때 pause·stop은 닿지 않는다. 구체 길은 확인하지 않았다. 단위 정의역 전수가 이 칸을 덮고, 창 행은 이 짝을 쓰지 않는다.

## 1. 실제 raise 자리(`c95dab89` 판독) → UI 실패 code

r2 §1 표를 그대로 둔다(p8 r2 "닫힘"). 줄여 적으면:
- pause·suspend·stop → `CAPTURE_ACK_PENDING`·`WRITER_ACK_PENDING`(R) 또는 OPF
- resume·start → MP(`desktop.py:354`)·AP(`:353`) 또는 OPF

T code 다섯은 제어 작업의 UI code가 되지 않는다.

r3에서 더한 판독(경우의 수 §1의 상태 모델 근거):

| 사실 | 자리 |
|---|---|
| `_persist_backend_health`는 예외를 삼킨다(`_defer_health`). 그래서 AP는 `_close_sources` 실패 또는 `recording.pause()` 실패에서만 생긴다. 어느 쪽이든 library 상태는 RECORDING(`recording.py:1504-1523`, 전이는 drain 뒤)이고 `_ack_pending = True`다 | `desktop.py:343-353`, `:375-384` |
| MP 뒤는 PAUSED이고 `_ack_pending = False`다 | `:346-349` |
| 성공이 ack 표시를 지운다: pause `:409`, resume은 `_begin_run`(`:150`), stop `:443`. suspend는 RECORDING일 때만 pause하고, 아니면 False로 성공하며 표시를 그대로 둔다 | `desktop.py`, `power.py:19-30` |
| pause는 RECORDING에서만 성공한다(`pause_resume`은 PAUSED면 resume을 고름, `recording.pause`는 `PAUSE_REQUIRES_RECORDING`). resume은 PAUSED에서만 성공한다. start는 살아 있는 세션(CREATED·RECORDING·PAUSED)이 없을 때만 성공한다(`RECORDING_ALREADY_ACTIVE`, `desktop.py:181-187`) | `ui/main.py:788-811`, `recording.py:1514-1527` |
| 코드를 싣는 경고 쓰기는 `failure()`(`ui/main.py:671`)와 library 일괄 실패(`:1440`, action library)뿐이다. MP·AP는 start·resume 실패에서만 실린다 | `ui/main.py` |

## 2. 계약

### 2.1 규칙 W8(시작 실패의 해결)

- **결정 함수:** `_stale_resolution(start: WarningTag, action: str, w2_clean: bool, ack_settled: Callable[[], bool]) -> str | None`. `ui/main.py` 모듈 수준 순수 함수이고 Qt는 0이다.
- **결과 표:**

| `start` 꼬리표 | 이번 성공 `action` | 조건 | 글 |
|---|---|---|---|
| failure, code MP | resume | `w2_clean` | START_RETRY_RESOLVED |
| failure, code MP | stop | `w2_clean` | START_FAILURE_STOP_RESOLVED |
| failure, code AP | pause, suspend | `w2_clean` ∧ `ack_settled()` | START_FAILURE_PAUSE_RESOLVED |
| failure, code AP | resume | `w2_clean` ∧ `ack_settled()` | START_RETRY_ACK_RESOLVED |
| failure, code AP | stop | `w2_clean` ∧ `ack_settled()` | START_FAILURE_STOP_RESOLVED |
| 그 밖 | — | — | None(앞 글 유지) |

- **관문 함수는 AP이고 `w2_clean`이며 action이 표에 있을 때만 부른다.** MP·OPF·R·다른 꼬리표에서는 recorder 읽기가 0이다(UM-10).
- **r2 조건 (b) `start.action ∈ {start, resume}`는 뺐다.** MP·AP는 start·resume 실패에서만 실리므로(§1) 그 조건은 제품 경로에서 같은 변이(equivalent)만 낳는다. kind 검사 (a)는 W3(`start.kind == "failure" and start.code in RETRY_CODES`)와 같은 꼴로 남긴다.
- **`_supersede` 연결:**

```
clean = self._warning_tag.seq == start.seq
text = _stale_resolution(start, action, clean, self._ack_settled)
if text is not None:
    self._set_warning(text, "result", action)
    return
if not clean:
    return
... W3·W4a 그대로
```

  - W8이 고르는 꼬리표(code MP·AP)는 W3(`RETRY_CODES`)·W4a(notice·refusal)와 서로 겹치지 않는다. 그래서 순서가 결과를 바꾸지 않는다.
  - W2 판정은 함수 안에서 끝난다(S3-1 안 (가)).
- **O-1(관문이 늘 참인 칸):** AP 뒤 pause·resume·stop 성공, 그리고 RECORDING에서의 suspend 성공은 모두 `_ack_pending`을 지운다(§1). 그래서 제품 경로에서 그 성공 뒤의 관문은 늘 참이다.
  - (봉인 고침, p8 r3 S3-2 (가)) 관문이 거짓이 되는 길은 관문 읽기 주입(값 `ack_pending=True` 또는 읽기 예외) 하나뿐이다. suspend의 False 성공은 앞 성공이 지운 ack 표시를 그대로 두므로 관문을 거짓으로 만들지 못한다. 또 (A, suspend)는 실패 작업 바로 다음에서만 닿는다(경우의 수 SW8-19).
  - 관문은 "해결 글은 사실 관문 아래" 원칙으로 둔다(판정 r2 S3).
  - UM-02는 단위의 관문 거짓 칸과 창의 사실 주입 행 SW8-07·08로만 죽는다.

### 2.2 바뀌지 않는 것

r2 §2.2와 같다:
- W3·W4a·W4b·W5·W6·alert 양보·결과 칸(C-O7)은 그대로다. `RETRY_CODES`도 그대로다.
- OPF는 어느 action이든 지우거나 바꾸지 않는다.
- start 성공은 STARTED 꼬리표가 바꾼다.
- library는 범위 밖이다.

### 2.3 해결 글(새 상수 넷, `app/status.py`)

| 이름 | 글 | 쓰는 칸 | 그 성공이 보장하는 사실(근거) |
|---|---|---|---|
| START_RETRY_RESOLVED | `앞의 녹음 시작 실패는 다시 시작해 해결됐습니다 · 그 전 원본은 보존돼 있습니다.` | MP → resume | resume 성공이 source를 열었다. MP는 정리 pause 성공 뒤의 raise다(`desktop.py:343-354`) |
| START_RETRY_ACK_RESOLVED | `앞의 녹음 시작 실패는 다시 시작해 해결됐고 장치 종료 확인도 끝났습니다.` | AP → resume ∧ 관문 | resume 성공 + `ack_pending is False`. 원본 보존은 말하지 않는다 |
| START_FAILURE_STOP_RESOLVED | `앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다.` | MP → stop, AP → stop ∧ 관문 | stop 성공은 source 정지 확인 + 보관 + 세션 끝이다(`:418-445`) |
| **START_FAILURE_PAUSE_RESOLVED(r3)** | `앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다.` | AP → pause·suspend ∧ 관문 | pause 성공 = `_close_sources` 성공(남은 source 정지 확인) + `recording.pause` 성공(PAUSED) + `_ack_pending = False`(`:386-409`). suspend는 RECORDING일 때 같은 pause다(`reason="SUSPEND"`). 시작은 해결되지 않았으므로 "해결"이라는 말이 없다. 원본 보존도 말하지 않는다(필요하지 않음, p8 권고) |

- **과거형:** 네 글 모두 지난 일만 말하고 지금 상태("일시정지 상태입니다")는 말하지 않는다. 그래서 뒤의 resume·stop 뒤에도 거짓이 되지 않는다.
  - START_FAILURE_PAUSE_RESOLVED가 쓰인 뒤의 resume 성공은 앞 꼬리표가 result(code 없음)라 W8 대상이 아니다. 글은 그대로 남는다(SW8-04).
  - **결정 D-6:** 그때 START_RETRY_ACK_RESOLVED로 이어 바꿀지. 권고는 (가) 그대로다. 과거형이라 거짓이 아니고, result 꼬리표를 다시 고르는 규칙은 W3에도 없다.
- 말투는 UI-STATUS-WORDING §1.3을 따른다. code·장치 이름·경로는 0이고 접근성 알림은 없다.

### 2.4 남은 P 실패 글

r2 §2.4와 같다(p8 r2 "닫힘", D-2′ 찬성):
- MP: `녹음을 시작하지 못했습니다 · 그 전 원본은 보존됐으니 다시 시도하세요. (CAPTURE_START_FAILED_MEDIA_PRESERVED)`
- AP: `녹음을 시작하지 못했고 장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_START_FAILED_ACK_PENDING)`
- OPF와 그 밖은 일반 글 그대로다.
- 표는 `_START_FAILURE_TEXTS`이고 `RETRY_CODES` 밖이다.

## 3. 기존 행·문서

r2 §3과 같다:
- SW-W3-06 기대는 그대로다.
- UI-STATUS-WORDING 사례 문서 끝에 다음 한 줄을 덧붙인다(문장 고정): "SW-W3-06의 `DEVICE_STOP_FAILED` 실패는 `Win.fail`이 작업 안에서 직접 던지는 합성 경로다. 제품 제어 경로에서는 장치 정지 실패가 `CAPTURE_ACK_PENDING`(R)으로 감싸진다(`app/desktop.py` `_close_sources`, UI-STALE-WARNING r2 §1)."
- UW-10은 그대로다.
- 시작 실패 화면 글을 단언하는 기존 시험은 판독상 없다(예외 `args` 단언뿐).
- DPA-S02·S03은 그대로다.

## 4. 바뀔 파일과 겹침(`c95dab89` 기준)

| 파일 | 바뀌는 것 | 진행 중 겹침 |
|---|---|---|
| `src/recoryn/app/status.py` | `_START_FAILURE_TEXTS`(2), `failure_text` 조회 한 줄, 해결 상수 넷 | DEF-WRITER-THROUGHPUT `impl/r4/candidate`(`writer_load_lines` 정의와 `track_health_lines` 안 호출 한 줄, 다른 자리). 판정 r2 `next`: WRITER-THROUGHPUT 게시 뒤 구현 |
| `src/recoryn/ui/main.py` | `_stale_resolution`(모듈 함수), `_supersede` 앞머리 네 줄(§2.1) | GF-14는 기준에 포함. 진행 중 후보 겹침은 판독상 없음 |
| 새 `tests/unit/test_stale_resolution.py` | 정의역 전수 360 + 꼬리표 kind 보강 1 | — |
| 새 `tests/ui/test_ui_stale_warning_ui.py` | probe 4 + 실제 창 20행 | — |
| 새 `docs/testing/ui-stale-warning-cases.md`, `ui-status-wording-cases.md`(한 줄 덧붙임) | — | — |

## 5. 결정

- **판정 r2에서 정해진 것:**
  - D-2′(code별 실패 글): 넣음
  - D-3(stop 짝): 넣음
  - D-5(결정 함수 분리): 분리
  - OPF 유지
- **r3에서 새로 요청:**
  - **D-6:** AP pause 해결 글 뒤 resume 성공 때 이어 바꿀지. 권고는 (가) 그대로, 대안은 (나) START_RETRY_ACK_RESOLVED로 이어 바꿈(result 꼬리표를 고르는 새 조건과 칸이 늘어남)

---

<!-- seal/case-space.md sha256 fce144aa6342032e13274f65db02b45272b11bfd10ea3ef9580d4945997b19c0 (unchanged) -->

**구현 봉인본(rcy-claude-pb, root 배정 r431, 판정 `build/ui-stale-warning/decisions-r4.json`). r3 초안(`r3/contract-draft.md` `6dd592e049ac2b9e`, `r3/case-space-draft.md` `d78f56a1c5ee5cfe`; p8 r3 재확인 `review-p8-r3/report.md` `a724932d` ACCEPTABLE S3 2)에 S3-1(창 행 셋)·S3-2(분모 문장 둘)·관찰 O-1 한 줄만 고쳤다. 고친 곳마다 "(봉인 고침·더함, p8 r3 …)" 표시가 있고 목록은 `changes.md`다. 봉인 기록은 `seal.txt`(코드 전). 아래 r3 머리의 "초안"·"실행 0" 문장은 r3 때의 기록이다.**

**UI-STALE-WARNING 경우의 수 초안 r3(rcy-claude-pb, root 배정 r416). `contract-draft.md`(r3)와 짝이다. 봉인 전 초안이고 실행 0(분모 도구만). 자기 최종 승인 아님.**

# UI-STALE-WARNING 경우의 수 초안 r3

## 0. 요구·위험

- **요구:** 시작 실패(MP·AP) 뒤에 그 실패를 정리하는 성공이 오면, 낡은 실패 경고를 그 성공이 보장하는 사실만 담은 과거형 해결 글로 바꾼다.
  - MP: resume·stop
  - AP: pause·suspend·resume·stop, 사실 관문 아래
  - 그 밖의 실패 글은 그대로다.
- **위험:**
  - (1) 해결되지 않은 것을 해결됐다고 말함: AP 관문 거짓, OPF, AP pause 뒤 "시작 해결"
  - (2) 해결됐는데 낡은 글이 남음: r2의 AP pause, p8 r2 S2-1
  - (3) 쓰기 경합(W2) 무시
  - (4) 기존 W3·W4·W5 회귀
  - (5) 원본 보존 사실을 지움
  - (6) 지금 상태를 말하는 글이 뒤 작업 뒤 거짓이 됨

## 1. 인자·동치류·정의역·F

| 인자 | 동치류(대표) | 수 |
|---|---|---|
| A 앞 실패 꼬리표 = (action, UI code) | pause·suspend·stop × {`CAPTURE_ACK_PENDING`, `WRITER_ACK_PENDING`, OPF}, resume·start × {MP, AP, OPF}(계약 §1) | 15 |
| B 다음 성공 action | pause / suspend / resume / stop / start / library | 6 |
| C `w2_clean` | B 시작 뒤 경고 쓰기 없음(참) / 있음(거짓) | 2 |
| D 관문 값(함수가 받는 `ack_settled()`) | 참 / 거짓 | 2 |

- **D의 근원:** 함수 밖 `_ack_settled`(`ui/main.py:1628-1633`, 바뀌지 않음)가 접는다.
  - `capture_progress().ack_pending`이 False → 참
  - True → 거짓
  - 읽기 예외 → 거짓
  - 거짓의 두 근원(대기, 예외)은 창 행 SW8-07·08이 하나씩 본다.
- **결정 함수 정의역 |Ω_fn| = 15 × 6 × 2 × 2 = 360(S3-1 안 (가)).** 단위 시험이 전수로 돈다. 순수 함수라 360칸 모두 단위에서 구성된다.
- **F(제품 경로 도달 칸):** B는 "실패 꼬리표가 아직 현재 경고 꼬리표인 동안 성공하는 다음 작업"이다. 경고를 쓰지 않는 중간 성공은 꼬리표를 유지한다.
  - **상태 모델(손으로 씀, `tools/count_f.py` `succeed`·`writes`):**
    - 상태 S ∈ {NONE, REC, PAUSED} × ack ∈ {대기, 지움}
    - 실패 직후 상태는 계약 §1 판독이다:
      - pause·suspend R: (REC, 대기)
      - stop `CAPTURE_ACK_PENDING`: (REC, 대기)
      - stop `WRITER_ACK_PENDING`: (REC 또는 PAUSED, 대기)
      - MP: (PAUSED, 지움)
      - AP: (REC, 대기)
      - OPF: 6상태 모두(원인 모름)
        - (봉인 더함, p8 r3 S3-2 (나)) 그래서 start OPF × pause·resume·stop 3짝은 보수 포함이다. UI 녹음 시작 단추는 `_recording_live() is False`일 때만 켜지므로(`ui/main.py:709`), `RECORDING_ALREADY_ACTIVE`는 UI에서 CREATED에서만 나고 그때 pause·stop은 닿지 않는다. 구체 길은 확인하지 않았다. 창 행은 이 짝을 쓰지 않는다.
    - 성공 조건:
      - pause는 REC → (PAUSED, 지움)
      - suspend는 REC면 pause, 아니면 그대로(False 성공)
      - resume은 PAUSED → (REC, 지움)
      - stop은 REC·PAUSED → (NONE, 지움)
      - start는 NONE에서만(늘 STARTED를 씀)
      - library는 그대로이고 쓰기 없음
    - 중간 성공의 쓰기:
      - W3(R, 같은 동작 짝, 관문)
      - W8(MP: resume·stop 무조건, AP: pause·suspend·resume·stop + 관문)
      - start
  - **자연(nat):** 모든 관문 읽기가 사실대로인 경우다. (A, B) 짝 72다.
  - **주입 포함(F):** 중간 성공의 관문 읽기가 실패할 수 있으면(그 해결 쓰기가 빠짐) 짝 86이다. 주입으로만 닿는 짝은 14다: pause·suspend R × resume·start 8, stop R × start 2, AP × resume·start 4.
  - 손 표(`NAT`·`INJ`)와 상태 모델이 같은 집합을 내는지 도구가 단언한다(두 번 유도).
  - **|F| = 86 × 2 × 2 = 344.** C 거짓은 B 작업 중 알림 쓰기로 어느 칸에서나 구성된다. D 거짓은 B 뒤 관문 읽기 주입으로, D 참은 사실대로 읽기로 구성된다.
- **Ω_fn ∖ F = 4짝 × 4 = 16칸:** (resume·start, MP) × (pause, start)
  - MP 뒤는 PAUSED다. pause는 PAUSED에서 성공하지 않는다. PAUSED를 벗어나는 성공(resume·stop)은 W8이 관문 없이 늘 쓰고, start는 살아 있는 세션에서 `RECORDING_ALREADY_ACTIVE`다.
  - 근거 확인은 probe 행 PR-01~04다(§2.3). 16칸은 단위 정의역에는 있고 기대는 None이다.
- **해결 칸 16**(손 목록 `RESOLVING`, 규칙에서 계산하지 않음, 모두 F 안):

| A | B | C | D | 글 | 칸 |
|---|---|---|---|---|---|
| (resume·start, MP) | resume | 참 | 참·거짓 | START_RETRY_RESOLVED | 4 |
| (resume·start, MP) | stop | 참 | 참·거짓 | START_FAILURE_STOP_RESOLVED | 4 |
| (resume·start, AP) | pause·suspend | 참 | 참 | START_FAILURE_PAUSE_RESOLVED | 4 |
| (resume·start, AP) | resume | 참 | 참 | START_RETRY_ACK_RESOLVED | 2 |
| (resume·start, AP) | stop | 참 | 참 | START_FAILURE_STOP_RESOLVED | 2 |

- 나머지 344칸은 None이다. 360 − 16 = 344는 |F| 344와 숫자만 같고 다른 집합이다.
- 도구 산출: `tools/count_f.py` `37e1f1c9`가 칸 목록 `tools/f-cells.json` `1e860f08`을 낸다. 열은 action·code·next·w2_clean·gate·in_F·nat·text다.
- **O-1:** 제품 경로에서 AP 해결 칸의 관문은 사실대로 읽으면 늘 참이다(계약 §2.1).
  - 거짓 칸 (AP, pause·suspend·resume·stop, 참, 거짓) 8개는 관문 읽기 주입(값 `ack_pending=True` 또는 읽기 예외)으로만 닿는다.
  - (봉인 고침, p8 r3 S3-2 (가)) suspend의 False 성공은 관문을 거짓으로 만들지 못한다. AP 뒤 RECORDING을 벗어나는 성공(pause `desktop.py:409`·stop `:443`·resume `_begin_run` `:150`)은 모두 ack를 지우고, False 성공은 그 지운 표시를 그대로 둔다. 또 (A, suspend)는 실패 작업 바로 다음에서만 닿는다(SW8-19 모양).
- **(봉인 더함, p8 r3 S3-2 (가)) suspend는 중간 성공이 될 수 없다:** suspend 작업은 늘 절전 알림 쓰기 뒤에 시작한다(`ui/main.py:605` → `_drain_power` `:613`·`:625`). 그래서 그 알림이 앞 실패 꼬리표를 덮는다. `count_f.py`의 `model_pairs`는 suspend를 자유로운 중간 성공으로 두지만, suspend 중간 성공에만 기대는 짝은 0이다(R의 pause·suspend 짝과 AP는 pause 중간 성공이 같은 상태를 만들고, MP·stop R·OPF에서 suspend는 상태를 바꾸지 않거나 다른 길이 있다). 그래서 NAT 72·INJ 86은 그대로다.
- **(봉인 더함, p8 r3 O-1) D 축 읽기:** D는 함수가 받는 관문 값이다. 관문을 부르지 않는 칸에서는 제품의 D 참·거짓이 구별되지 않는다. 그래서 |F| 344 중 제품에서 구별되는 칸은 86 × 2 + 8 = 180이다. F는 "함수 정의역 가운데 제품 도달 짝의 칸"으로 읽는다. 정의역 360을 단위가 전수로 도므로 덮음 손실은 없다.

## 2. 선택 방법

### 2.1 결정 함수(단위, 정의역 전수)

- `tests/unit/test_stale_resolution.py`는 360칸을 매개변수화한다.
  - 표는 시험 안 손 상수다. 생성기·`f-cells.json`과 별도로 쓰고, 시험이 두 표의 일치를 확인하지는 않는다. 일치는 검토가 대조한다.
  - oracle은 해결 16칸의 literal 글이고, 나머지는 None이다.
- **관문 호출 수 단언:** 호출 수 1인 칸은 code가 AP ∧ `w2_clean` ∧ B ∈ {pause, suspend, resume, stop}인 16칸이고, 나머지 344칸은 0이다.
- **꼬리표 kind 보강 U-K1:** (result, action pause, code None) × resume, 참, 참 → None. SW8-04의 단위 상이다.
- **분류 행:**
  - SW8-C-01: `RETRY_CODES == {"WRITER_ACK_PENDING", "CAPTURE_ACK_PENDING"}`
  - SW8-C-02: 시작 실패 code별 글 표의 키 = {MP, AP}
- **tuple 기록:** 정의역 전수라 함수 수준의 모든 인자 조합 tuple이 관측된다(360/360). t-wise 주장은 하지 않는다.

### 2.2 실제 창(위험 기반 필수 20행)

- **rig:** 제품 경로를 쓴다. 실제 `DesktopRecorder`와 가짜 장치 source(`test_capture_start_ui.py`·`test_pause_retry_ui.py` 방식)로, source `start`·`stop` 예외에서 MP·AP·`CAPTURE_ACK_PENDING`이 제품 감싸기로 생긴다. `Win.fail` 합성 경로는 쓰지 않는다.
- **사실 주입은 셋:** SW8-07(ack 대기 값), SW8-08·20(읽기 예외)이다.
  - (봉인 고침, p8 r3 S3-1 (다)) 주입은 `recorder.capture_progress`를 `_ack_settled`가 부를 때만 바꾼다. 기존 SW-F-03(`tests/ui/test_ui_status_wording_ui.py:167-178`)처럼 `sys._getframe(1).f_code.co_name == "_ack_settled"`로 호출자를 한정한다.
  - 같은 성공 콜백의 다른 읽기(`_recording_live` `ui/main.py:697`, `pause_resume` 대체 읽기 `:795`, `_show_capture_status` `:1897`)는 사실대로 둔다. 전체를 바꾸면 예외가 `done`·`_update_controls`에서 터지거나 control_mode·indicator가 바뀐다.
  - SW8-20은 주입을 SW8-08의 pause 성공 한 번에만 두고, resume 때는 사실대로 읽는다.
- 글은 모두 손 literal이다.

| ID | 입력(제품 경로) | 기대 | F 칸(A, B, C, D) · nat/inj |
|---|---|---|---|
| SW8-01 | resume에서 source 시작 실패 → MP → resume 성공 | `앞의 녹음 시작 실패는 다시 시작해 해결됐습니다 · 그 전 원본은 보존돼 있습니다.`, 상태 줄 녹음 중 | (resume,MP,resume,참,참) nat |
| SW8-02 | start에서 source 실패 → MP → resume 성공 | 같은 글 | (start,MP,resume,참,참) nat |
| SW8-03 | resume MP → stop 성공 | `앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다.`, indicator `■ 원본 저장 완료 · AI 처리는 별도` | (resume,MP,stop,참,참) nat |
| SW8-04 | resume에서 source 시작 실패 + 먼저 시작된 source 정지 실패 → AP → pause 성공 → resume 성공 | pause 뒤 `앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다.`, resume 뒤에도 **같은 글**(D-6 (가), result 꼬리표라 W8 대상 아님), 상태 줄 녹음 중 | (resume,AP,pause,참,참) nat, 그다음 A 밖(U-K1) |
| SW8-05 | resume AP → stop 성공 | `앞의 녹음 시작 실패 뒤 정지를 마쳤습니다 · 원본은 보존돼 있습니다.` | (resume,AP,stop,참,참) nat |
| **SW8-06(r3 바꿈)** | start AP → pause 성공 | `앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다.`(낡은 AP 글이 남으면 실패) | (start,AP,pause,참,참) nat |
| SW8-07 | resume AP → pause 성공, 관문 읽기에 `ack_pending=True` 주입 | AP 실패 글 그대로 | (resume,AP,pause,참,거짓) inj(D) |
| SW8-08 | 같은 흐름, 관문 읽기 예외 주입 | AP 실패 글 그대로 | (resume,AP,pause,참,거짓) inj(D) |
| SW8-09(봉인 고침, p8 r3 S3-1 (나)) | resume MP → resume 작업을 붙든 채 절전 알림 쓰기 → 놓아 resume 성공. 관측 둘: ① resume 성공 직후, drain된 suspend 작업을 붙든 채 ② 놓아 가라앉은 뒤 | ① 절전 알림 글(W8 없음) ② 경고 `""`(W4a가 suspend 성공에서 지움, `ui/main.py:1649-1652`), indicator `Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다`. UM-11에서는 resume 성공이 해결 글을 쓰고 suspend 시작 꼬리표가 result라 W4a가 지우지 않아 ②가 해결 글로 남는다 | (resume,MP,resume,거짓,참) nat |
| SW8-10 | resume MP → library 작업 성공(결과 글 안 쓰는 것) | MP 실패 글 그대로 | (resume,MP,library,참,참) nat |
| SW8-11 | `RESUME_REQUIRES_PAUSED`(제품 recording 예외 → OPF) → 뒤 resume 성공 | `작업 실패: OPERATION_FAILED_MEDIA_PRESERVED · 보존된 원본과 복구 정보를 확인하세요.` 그대로 | (resume,OPF,resume,참,참) nat |
| SW8-12 | MP 실패 직후 | `녹음을 시작하지 못했습니다 · 그 전 원본은 보존됐으니 다시 시도하세요. (CAPTURE_START_FAILED_MEDIA_PRESERVED)` | 실패 글 |
| SW8-13 | AP 실패 직후 | `녹음을 시작하지 못했고 장치 종료를 확인하지 못했습니다 · 잠시 뒤 다시 시도하세요. (CAPTURE_START_FAILED_ACK_PENDING)` | 실패 글 |
| SW8-14 | OPF 실패 직후 | 일반 글 그대로 | 실패 글 |
| SW8-15 | pause에서 source 정지 실패 → `CAPTURE_ACK_PENDING` → pause 성공 | `앞의 일시정지는 다시 시도해 완료됐습니다.`(W3 회귀, 제품 경로) | (pause,CAP,pause,참,참) nat |
| SW8-16 | stop `CAPTURE_ACK_PENDING` → pause 성공(쓰기 없음) → resume 성공 | R 실패 글 그대로 | (stop,CAP,resume,참,참) nat |
| SW8-17 | alert 출처가 살아 있는 동안 resume MP 실패(글 안 씀) → resume 성공 | alert 글 그대로 | A 밖(W2 보강) |
| SW8-18 | 세션 없음에서 start OPF → start 성공 | `AI 실패는 원본 저장을 중단시키지 않습니다.`(STARTED, 회귀) | (start,OPF,start,참,참) nat |
| **SW8-19(r3, 봉인 고침, p8 r3 S3-1 (가))** | resume 작업을 붙든 채 절전 알림(`_power_event("suspend")`, drain은 busy라 미뤄짐) → 놓아 resume이 AP로 실패(AP 글이 알림 위에 씀, `ui/main.py:671`) → 그 실패의 drain(`:673`)이 시작한 suspend 성공(True). 기존 SW-F-01(`test_ui_status_wording_ui.py:181`)의 붙듦 → 알림 → 놓음 모양이다. AP 실패 뒤에 알림을 보내면 알림이 AP 꼬리표를 덮고 W4a가 지우므로 이 칸에 닿지 않는다 | `앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다.` | (resume,AP,suspend,참,참) nat |
| **SW8-20(r3)** | SW8-08에 이어 resume 성공(관문 사실대로) | `앞의 녹음 시작 실패는 다시 시작해 해결됐고 장치 종료 확인도 끝났습니다.` | (resume,AP,resume,참,참) inj(짝) |

- **창 tuple 기록:**
  - 20행이 덮는 F 칸은 서로 다른 15칸이다(SW8-07·08은 같은 칸의 두 근원, SW8-12~14·17은 실패 글·A 밖).
  - 해결 칸 16 가운데 창으로 8칸을 본다(MP resume 2, MP stop 1, AP pause 2, AP suspend 1, AP resume 1, AP stop 1). 나머지 8칸은 단위 전수가 덮는다.
  - 축별 관측 값: A 8/15, B 6/6, C 2/2, D 2/2.
  - 창은 t-wise 선택이 아니다(위험 기반). 구현 때 `runs/`에 node ↔ F 칸 대응표를 남긴다.

### 2.3 제외 근거 probe(S3-2, 봉인 대상 행)

- 구현 첫 단계에 다른 행보다 먼저 돈다. 기대와 다르면 그 짝을 추록으로 F에 넣고 칸 기대를 다시 정한다.

| ID | 입력 | 기대(도달 불가의 모양) |
|---|---|---|
| PR-01 | resume MP 직후 pause_resume | 작업 action이 `resume`(PAUSED라 pause를 고르지 않음). 별도 rig에서 `recorder.pause()` 직접 호출은 `PAUSE_REQUIRES_RECORDING`으로 실패한다(성공 0) |
| PR-02 | start MP 직후 같은 두 관찰 | 같음 |
| PR-03 | resume MP 직후 녹음 시작 | start 성공 0이다. 시작 컨트롤 비활성으로 작업이 0이거나, `RECORDING_ALREADY_ACTIVE` → OPF 실패 글. MP 글 다음에 STARTED가 오지 않는다 |
| PR-04 | start MP 직후 녹음 시작 | 같음 |

## 3. 기존 시험 대응·회귀(구현 단계, 단일 모듈 하나씩)

- `tests/ui/test_ui_status_wording_ui.py`(SW-W3-06 기대 그대로, W3·W4·W5 행)
- `test_pause_retry_ui.py`
- `test_capture_start_ui.py`(시작 실패 흐름의 새 실패 글)
- `test_gsp01c_warning_slot_ui.py`
- `test_desktop_ui.py`
- 묶음과 변이는 슬롯 차례에 돈다.

## 4. oracle 원칙

- 글은 모두 시험 안 손 literal이고, `app/status.py` 상수는 import하지 않는다.
- 해결 칸은 손 목록이고, 규칙을 다시 짠 코드가 아니다.
- 창 행은 제품 감싸기로 code를 만든다. 사실 주입은 셋뿐이다.
- F는 손 표와 상태 모델 두 번으로 유도했다. 둘 다 시험 oracle이 아니라 분모 근거다.

## 5. 변이(13)

| ID | 변이 | 죽일 행 |
|---|---|---|
| UM-01 | W8 없음 | 단위 해결 16칸, SW8-01~06·19·20 |
| UM-02 | AP에 관문 없음 | 단위 (AP, pause·suspend·resume·stop, 참, 거짓) 8칸, SW8-07·08(O-1: 사실 주입 행으로만 닿음) |
| UM-03 | 함수가 `w2_clean` 무시 | 단위 C 거짓의 해결 상 칸 |
| UM-04 | W8이 OPF에도 | 단위 OPF 칸, SW8-11 |
| **UM-05(r3 뒤집음)** | AP pause·suspend 해결 없음(낡은 AP 글이 남는 변형) | 단위 (AP, pause·suspend, 참, 참) 4칸, SW8-04·06·19 |
| UM-06 | MP·AP resume 글이 서로 바뀜 | 단위, SW8-01·20 |
| UM-07 | stop 짝 없음 | 단위 stop 해결 6칸, SW8-03·05 |
| UM-08 | 시작 실패 code를 `RETRY_CODES`에 넣음 | SW8-C-01 |
| UM-09 | MP 실패 글이 일반 글로 되돌아감 | SW8-12 |
| UM-10 | MP 등에서도 관문을 부름 | 단위 관문 호출 수 단언 |
| UM-11(r3) | `_supersede`가 `w2_clean` 자리에 늘 참을 넘김 | SW8-09(SW8-17은 앞 꼬리표가 alert라 닿지 않음) |
| UM-12(r3) | AP pause·suspend 칸이 시작 해결 글(START_RETRY_ACK_RESOLVED)을 씀(시작에 대한 주장) | 단위 4칸, SW8-06·19 |
| UM-13(r3) | W8 표에서 suspend 빠짐 | 단위 (AP, suspend, 참, 참) 2칸, SW8-19 |

- r2 조건 (b)(start.action) 제거로, 그 조건을 지우는 변이는 정의역에서 같은 변이라 목록에 두지 않는다. kind 검사 (a)를 지우는 변이도 제품 경로에서 같은 변이다(code를 싣는 꼬리표는 failure뿐, 계약 §1). 단위 정의역 밖 합성 꼬리표로 죽이지 않는다.

## 6. 열린 것

- D-6(계약 §5)
- probe PR-01~04 결과(구현 첫 단계)

---

# UI-STALE-WARNING 구현 기록 r2(rcy-claude-pb, root 배정 r438·r440·r453)

- **기준 tree:** 사슬 `c95dab891e1719fa1a756f595a9a862891f2c7a6` + DEF-WRITER-THROUGHPUT r5 후보 **21파일 전체**를 얹은 tree다.
  - 후보는 `build/def-writer-throughput/impl/r5/candidate`(읽기만)이고, scratch에 얹었다.
  - 21파일 목록과 각 sha256은 `build/ui-stale-warning/impl/r2/writer-r5-files.txt`에 있다. 그 목록 파일의 sha256은 `bc7f8b584602039b`다.
  - 두 파일(`status.py`·`recording.py`)만 얹으면 깨진 tree가 된다. r5 `recording.py`가 같은 후보의 `capture/queue.py`·`storage/chunks.py` 바뀜을 부르기 때문이다(p8 구현 검토 S3-1).
- **WRITER 다음:** WRITER가 먼저 공개되고, 이 후보는 그 위로 다시 맞춘다(코드 지도 `tools/check_map.py --writer <commit>`).
- **봉인:** `build/ui-stale-warning/impl/seal/seal.txt`(코드 전)
- 위의 계약·경우의 수 bytes는 그대로다. 구현에서 정한 것과 실행 사실을 여기에 적는다.

## 1. 바뀐 파일

| 파일 | 내용 |
|---|---|
| `src/recoryn/app/status.py` | `_START_FAILURE_TEXTS`(MP·AP 글, `RETRY_CODES` 밖), 해결 상수 넷, `failure_text` 조회 한 줄 |
| `src/recoryn/ui/main.py` | status import 넷, 모듈 함수 `_stale_resolution`과 표 둘, `_supersede` 앞머리(계약 §2.1 연결) |
| `tests/unit/test_stale_resolution.py`(새) | 정의역 360 전수, 관문 호출 수, U-K1, SW8-C-01·02 |
| `tests/ui/test_ui_stale_warning_ui.py`(새) | SW8-01~20, PR-01~04(24 node) |
| `docs/testing/ui-stale-warning-cases.md`(새) | 이 문서 |
| `docs/testing/ui-status-wording-cases.md` | 끝에 SW-W3-06 합성 경로 한 줄(봉인 계약 §3 고정 문장) |

## 2. 구현에서 정한 것

- **rig:** 실제 `MainWindow`·`Library`·`DesktopRecorder`·`RecordingService`를 쓰고, 장치 source만 생성 순번으로 시작·정지 실패를 정한다.
  - **MP:** 한 트랙. 첫 장치 시작 실패 → 정리 성공 → 제품이 pause 뒤 MP를 낸다.
  - **AP:** 두 트랙(마이크·시스템). 먼저 시작된 마이크의 정지가 한 번 실패하고 시스템 시작이 실패한다 → 정리 실패 → 제품이 AP를 낸다. 봉인 SW8-04 글 "먼저 시작된 source 정지 실패" 그대로다.
- **SW8-07·08·20의 주입:** `recorder.capture_progress`를 바꾸되 `sys._getframe(1).f_code.co_name == "_ack_settled"`일 때만 값(`ack_pending=True`)이나 예외를 준다(SW-F-03 방식). SW8-20은 SW8-08의 pause 성공 뒤 원래 메서드로 되돌리고 resume한다.
- **SW8-09·SW8-19의 붙듦:** `window.power.resume`·`window.power.suspend`를 감싸 `release`까지 기다리게 했다. `pause_resume`·`_drain_power`가 부를 때 그 속성을 읽으므로 제품 경로 그대로다.
- **SW8-10:** library 작업은 `window.operation(lambda: None, action="library")`(결과 글 없음)
- **SW8-11·14:** `RecordingService.resume`이 한 번 제품 예외 `RecordingError("RESUME_REQUIRES_PAUSED")`를 낸다(안전 code 아님 → OPF).
- **SW8-17:** alert는 기존 SW-W2-01처럼 `window._alert(…)`
- **SW8-18:** start OPF는 장치 probe의 `RuntimeError`(안전 code 아님)
- **PR-01·02:**
  - 첫 rig에서 `pause_resume`이 고른 작업 action을 spy로 본다(`["resume"]`).
  - 별도 rig에서 `DesktopRecorder.pause()` 직접 호출이 `PAUSE_REQUIRES_RECORDING`인지 본다(봉인 글 그대로).
  - 그 직접 호출이 남기는 ack 대기는 창 닫기의 `stop()`이 지운다.
- **PR-03·04:** 녹음 시작 단추 비활성, `start_recording()` 뒤 작업 0, MP 글 그대로

## 3. 행 ↔ 시험 node(창 tuple 기록, 경우의 수 §2.2)

| 행 | node(`tests/ui/test_ui_stale_warning_ui.py::`) | F 칸(A, B, C, D) |
|---|---|---|
| SW8-01 | `test_sw8_01_resume_media_preserved_then_resume` | (resume,MP,resume,참,참) |
| SW8-02 | `test_sw8_02_start_media_preserved_then_resume` | (start,MP,resume,참,참) |
| SW8-03 | `test_sw8_03_resume_media_preserved_then_stop` | (resume,MP,stop,참,참) |
| SW8-04 | `test_sw8_04_ack_pending_then_pause_then_resume_keeps_the_text` | (resume,AP,pause,참,참), 그다음 A 밖(U-K1) |
| SW8-05 | `test_sw8_05_resume_ack_pending_then_stop` | (resume,AP,stop,참,참) |
| SW8-06 | `test_sw8_06_start_ack_pending_then_pause` | (start,AP,pause,참,참) |
| SW8-07 | `test_sw8_07_08_an_unsettled_gate_keeps_the_ack_pending_text[SW8-07]` | (resume,AP,pause,참,거짓) 값 |
| SW8-08 | `…[SW8-08]` | 같은 칸, 읽기 예외 |
| SW8-09 | `test_sw8_09_a_notice_during_the_resume_withholds_w8` | (resume,MP,resume,거짓,참) |
| SW8-10 | `test_sw8_10_a_library_success_keeps_the_text` | (resume,MP,library,참,참) |
| SW8-11 | `test_sw8_11_an_unknown_cause_is_never_resolved` | (resume,OPF,resume,참,참) |
| SW8-12·13·14 | `test_sw8_12_…`·`13_…`·`14_…` | 실패 글 |
| SW8-15 | `test_sw8_15_w3_on_the_product_path` | (pause,CAP,pause,참,참) |
| SW8-16 | `test_sw8_16_a_stop_failure_is_not_resolved_by_pause_and_resume` | (stop,CAP,resume,참,참) |
| SW8-17 | `test_sw8_17_an_alert_stays` | A 밖 |
| SW8-18 | `test_sw8_18_a_start_after_an_unknown_start_failure` | (start,OPF,start,참,참) |
| SW8-19 | `test_sw8_19_a_drained_suspend_settles_the_ack_pending_failure` | (resume,AP,suspend,참,참) |
| SW8-20 | `test_sw8_20_a_later_resume_settles_it` | (resume,AP,resume,참,참) 주입 |
| PR-01~04 | `test_pr_01_02_…[PR-01·02]`, `test_pr_03_04_…[PR-03·04]` | 제외 짝 |

- 서로 다른 F 칸 15, 해결 칸 8, 축 관측 A 8/15·B 6/6·C 2/2·D 2/2(봉인 §2.2와 같음)
- **probe PR-01~04:** 모두 기대대로다(제외 4짝은 도달 불가). F를 바꾸는 추록은 없다.

## 4. 실행(scratch tree, 단일 모듈 하나씩, 시작마다 커밋 여유 확인)

| 실행 | tree | 시작 때 여유 | 결과 |
|---|---|---|---|
| `tests/unit/test_stale_resolution.py` | LF | 6.36 GB | 364 passed |
| `tests/ui/test_ui_stale_warning_ui.py` | LF | 5.11 GB | 24 passed |
| 새 창 모듈 on **BASE**(제품 변경 없음, 시험 파일만) | LF | 5.14 GB | **17 failed, 7 passed**: 실패는 모두 글 차이(BASE는 `CAPTURE_START_FAILED_*`를 일반 실패 글로 보이고 W8이 없음). 통과 7은 동작이 같아야 하는 SW8-09·11·14·15·16·17·18 |
| `test_ui_status_wording_ui` | LF | 5.28 GB | 36 passed |
| `test_pause_retry_ui` | LF | 5.08 GB | 8 passed |
| `test_capture_start_ui` | LF | 5.26 GB | 493 passed |
| `test_gsp01c_warning_slot_ui` | LF | 5.26 GB | 70 passed |
| `test_desktop_ui` | LF | 5.34 GB | 16 passed |
| `tests/unit/test_stale_resolution.py` | CRLF | 5.17 GB | 364 passed |
| `tests/ui/test_ui_stale_warning_ui.py` | CRLF | 5.23 GB | 24 passed |

- **정적:** 바뀐 넷 ruff check·`ruff format --check` 통과, `mypy src/recoryn`(strict) 94 소스 문제 0
- **HEAVY 차례에 남은 것:**
  - 변이 UM-01~13(봉인 §5). 판정 규칙: 기대 node는 봉인 행 전체다. 모두 **시험 함수 본문의 `assert` 줄에서 `AssertionError`로** 실패해야 KILLED다. 대기 도우미의 시간 초과나 도우미의 전제 단언 실패는 KILLED가 아니다.
  - 여러 모듈 회귀 묶음(위 다섯 + 새 둘, LF·CRLF)
  - WRITER 공개 뒤 재기준

## 5. 해결 글의 보장 근거 보충(p8 구현 검토 S3-3)

- **봉인 글:** 봉인 계약 §2.3은 `START_RETRY_ACK_RESOLVED`("…다시 시작해 해결됐고 장치 종료 확인도 끝났습니다")의 보장 사실을 "resume 성공 + `ack_pending is False`"로 적는다.
- **이 칸의 관문 값은 증거가 아니다.** resume 성공은 `DesktopRecorder._begin_run`을 지나고, 그 함수가 ack 대기를 무조건 지운다. 그래서 resume 뒤 관문은 늘 참이다(봉인 O-1이 "늘 참"으로 적은 칸).
- **글이 참인 근거는 경로다.**
  - AP 실패 뒤 세션은 RECORDING에 남는다.
  - RECORDING에서 나가는 성공(pause·suspend·stop)은 모두 `_close_sources` 성공을 거친다. 곧 남은 source를 다시 멈춘 정지 확인이다.
  - RECORDING에서 바로 resume하면 `RESUME_REQUIRES_PAUSED` 거부가 꼬리표를 OPF로 바꾼다. 그래서 W8의 (AP, resume) 칸에 닿지 않는다.
  - 따라서 (AP, resume) 해결 앞에는 늘 pause·suspend·stop 가운데 하나의 정지 확인 성공이 있다.
  - 예: SW8-20에서는 pause 성공(정지 확인)의 관문 읽기가 실패해 AP 글이 남았고, 뒤의 resume이 해결한다.
- **이 불변식은 관문이 아니라 위 경로가 지킨다.** RECORDING에서 resume이 성공하는 길을 여는 단위는 이 글과 (AP, resume) 칸을 다시 봐야 한다. 예로 RECORDING 상태의 resume을 허용하거나, AP 뒤 상태를 PAUSED로 바꾸는 단위가 있다.
- 코드는 바뀌지 않는다.
