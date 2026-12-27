# UI-STALE-WARNING 검토 기록

- 단위: 두 캡처 시작 실패(`CAPTURE_START_FAILED_MEDIA_PRESERVED`, `CAPTURE_START_FAILED_ACK_PENDING`)에 고유 상태 글을 주고, 뒤의 재개·정지가 성공하면 그 성공이 보장하는 것만 말하는 과거형 줄로 주 창의 경고를 정리한다. 작성·검토 이력은 아래 원문 표의 검토 보고에 있다. 공개 준비는 비작성자 rcy-claude-p9, 공개 root rcy-claude04.
- 증거: HEAVY(판정 r8)는 잔류 process 검사 래퍼 아래 잔류 0, 회귀 LF·CRLF 각 1,011 passed, 변이 13/13 KILLED다. UM-10은 실행기가 pytest의 줄어든 `AssertionError` 머리를 읽지 못해 INVALID로 냈으나, 24개 실패가 모두 시험 본문 82행 assert에서 났음을 같은 junit으로 다시 판정했다.
- HEAVY tree는 `c95dab89`(`1c919eb`의 rebase 전 판) + WRITER r5 + 후보 6파일이었다. 후보 6파일과 회귀 7모듈은 `c95dab89`부터 `13470007`까지 bytes가 같다(공개 준비 §3). WRITER와 함께 도는 확인은 이 commit의 CI가 맡는다.
- 부모: `13470007`. 6파일만 얹은 tree는 `b3c181cb`이고, 이 문서를 더한 commit tree는 공개 기록에 적는다. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮긴다.
- 원문 44개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 설계 | `build/ui-stale-warning/r1/contract-draft.md` | `97014d09a7f95da1` | 10532 | hash만 | 계약 r1 |
| 설계 | `build/ui-stale-warning/r1/case-space-draft.md` | `76325b7ea60fcb44` | 7824 | hash만 | 경우의 수 r1 |
| 설계 | `build/ui-stale-warning/r1/report.md` | `e587ee16f8fcfae8` | 2781 | hash만 |  |
| 설계 | `build/ui-stale-warning/r2/contract-draft.md` | `66c66c9c367fae68` | 10727 | hash만 | 계약 r2 |
| 설계 | `build/ui-stale-warning/r2/case-space-draft.md` | `121b0cfcd6308ac8` | 10443 | hash만 |  |
| 설계 | `build/ui-stale-warning/r2/report.md` | `05c72bc58bcdd444` | 2939 | hash만 |  |
| 설계 | `build/ui-stale-warning/r3/contract-draft.md` | `6dd592e049ac2b9e` | 11419 | hash만 | 계약 r3(판정 r4 수락) |
| 설계 | `build/ui-stale-warning/r3/case-space-draft.md` | `d78f56a1c5ee5cfe` | 14291 | hash만 | 경우의 수 r3(판정 r4 수락) |
| 설계 | `build/ui-stale-warning/r3/report.md` | `7fe0801b0494339b` | 3594 | hash만 |  |
| 봉인 | `build/ui-stale-warning/impl/seal/contract.md` | `fd4aadd8efd68e7a` | 12643 | hash만 |  |
| 봉인 | `build/ui-stale-warning/impl/seal/case-space.md` | `fce144aa6342032e` | 18109 | hash만 |  |
| 봉인 | `build/ui-stale-warning/impl/seal/changes.md` | `1bb7f768cfa0f032` | 6624 | hash만 |  |
| 봉인 | `build/ui-stale-warning/impl/seal/seal.txt` | `091157ddba41bb1f` | 640 | hash만 |  |
| 검토 | `build/ui-stale-warning/review-p8-r1/report.md` | `5824953a740a46a3` | 11563 | 아래 원문 |  |
| 검토 | `build/ui-stale-warning/review-p8-r2/report.md` | `71b9e0725bdc4284` | 7964 | 아래 원문 |  |
| 검토 | `build/ui-stale-warning/review-p8-r3/report.md` | `a724932d4628c4bd` | 12538 | 아래 원문 |  |
| 검토 | `build/ui-stale-warning/review-p8-impl-r1/report.md` | `ef5ff09a4acab34e` | 12873 | 아래 원문 |  |
| 검토 | `build/ui-stale-warning/review-p8-impl-r2/report.md` | `762d2ea4ec3da446` | 4601 | 아래 원문 |  |
| 검토 | `build/ui-stale-warning/review-p8-impl-r2b/report.md` | `d826c2a593d039ff` | 3914 | hash만 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/code-map.md` | `ad20e925e2517d75` | 7089 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/report.md` | `d7081419b7742eaf` | 4438 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r1/addendum-r446.md` | `89c6305af5635f8d` | 4037 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r1/report.md` | `a617786668087e85` | 6112 | 아래 원문 | 구현 r1(판정 r5 수락) |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/addendum-r461.md` | `4e13d3995d531fe7` | 2761 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/report.md` | `53518620392d8259` | 5770 | 아래 원문 | 구현 r2(판정 r6 수락) |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/writer-r5-files.txt` | `bc7f8b584602039b` | 2172 | hash만 | HEAVY tree의 WRITER r5 21파일 목록 |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/heavy/note.md` | `a3c521863beede98` | 2439 | 아래 원문 | HEAVY 실행 전 기록 |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/heavy/note-seal.txt` | `e9c26a3d950fd8e4` | 390 | hash만 |  |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/heavy/report.md` | `f27f98da08ea40b0` | 3253 | 아래 원문 | HEAVY(판정 r8 수락) |
| 구현·HEAVY 보고 | `build/ui-stale-warning/impl/r2/heavy/work-tree.txt` | `ba8ec50ac5ba36a4` | 67 | hash만 |  |
| 사후 관찰 | `build/ui-stale-warning/impl/r1/impl-post.md` | `2eca83eb8055635e` | 6565 | 아래 원문 |  |
| 사후 관찰 | `build/ui-stale-warning/impl/r2/impl-post.md` | `3dd035f4d9b30ad1` | 8753 | 아래 원문 |  |
| 사후 관찰 | `build/ui-stale-warning/impl/r2/heavy/post-1.md` | `69d85c0b9115ad92` | 2392 | 아래 원문 | UM-10 판독(판정 r8 다시 판정 수락) |
| 사후 관찰 | `build/ui-stale-warning/impl/r2/heavy/post-1-seal.txt` | `2c1ae68e0caf887e` | 224 | hash만 |  |
| 판정 | `build/ui-stale-warning/decisions-r1.json` | `3aa7c9c7f57077ef` | 1568 | hash만 |  |
| 판정 | `build/ui-stale-warning/decisions-r2.json` | `13b022c78f02645e` | 1082 | hash만 |  |
| 판정 | `build/ui-stale-warning/decisions-r3.json` | `dcedb9eab462c322` | 433 | hash만 |  |
| 판정 | `build/ui-stale-warning/decisions-r4.json` | `a835258bb48dcf4a` | 591 | hash만 | 설계 r3 수락 |
| 판정 | `build/ui-stale-warning/decisions-r5.json` | `b824e8e8addda757` | 924 | hash만 | 구현 r1 수락 |
| 판정 | `build/ui-stale-warning/decisions-r6.json` | `721257a88889d50c` | 1201 | hash만 | 구현 r2 수락 |
| 판정 | `build/ui-stale-warning/decisions-r7.json` | `8de27535df28cc73` | 383 | hash만 | 잔류 검사 고침 수락, HEAVY 준비 |
| 판정 | `build/ui-stale-warning/decisions-r8.json` | `35a2f5e31c5d518f` | 655 | hash만 | HEAVY 수락, 공개 순서 WRITER → UI-STALE |
| 판정 | `build/orchestrator-resource/decision-heavy-procs-r1.json` | `e11d3e1b4e87b425` | 1223 | hash만 | 잔류 검사 도구 |
| 판정 | `build/orchestrator-resource/decision-heavy-tree-location-r1.json` | `a08a574be5b7c2e5` | 541 | hash만 | HEAVY tree 위치 |

- 공개 파일:
  - `docs/testing/ui-stale-warning-cases.md` `1dc3cb1b23c74cdb`
  - `docs/testing/ui-status-wording-cases.md` `c3a11824841909b8`
  - `src/recoryn/app/status.py` `9c6d4cf17fc0087e`
  - `src/recoryn/ui/main.py` `690b626c8cfbeba2`
  - `tests/ui/test_ui_stale_warning_ui.py` `76961f4ed0c5aab8`
  - `tests/unit/test_stale_resolution.py` `241a75c33c68b25f`

## 검토: `build/ui-stale-warning/review-p8-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 3, 관찰 2 — UI-STALE-WARNING 설계 r1 비작성자 검토(rcy-claude-p8, root 배정 r409). 작성 rcy-claude-pb. 대상 `build/ui-stale-warning/r1/report.md` `e587ee16f8fcfae8`, `contract-draft.md` `97014d09a7f95da1`, `case-space-draft.md` `76325b7ea60fcb44`. 기준 `f73b4a8a`. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다

- **(1) "이미 닫힘"은 맞다.**
  - `3c9440a4`(UI-STATUS-WORDING)는 `f73b4a8a`의 조상이다.
  - 그 commit이 `tests/ui/test_pause_retry_ui.py`의 L3·L6-G·L7 기대를 각각 `""`(W4a)·PAUSE_RESOLVED(W3)·CLOSE_RESOLVED(W4b)로 바꿨다.
- **설계의 중심 전제(T 갈래 실패 → 같은 동작 성공)는 제품 제어 경로에서 일어나지 않는다(S2-1).**
  - DesktopRecorder는 장치 정지 오류를 `CAPTURE_ACK_PENDING`(R)으로, 재개 오류를 `CAPTURE_START_FAILED_*`(P)로 감싼다. 그래서 T code 다섯은 pause·suspend·stop·resume의 UI 실패 code가 될 수 없다.
  - W7은 가짜 recorder 경로에서만 작동한다. 실제로 남는 낡은 경고는 resume 실패(P) 뒤 resume 성공이다.
- "T에는 ack 관문 없음"의 근거도 코드와 맞지 않는다(S2-2).

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 출발 판정 | `build/def-desktop-pause-ack/decisions-r4.json`(L3·L6-G·L7 혼합 표시 수용, UI-STALE-WARNING과 "일부 원본 보존" 문구 단위 개설) |
| 기준 코드(`f73b4a8a`) | `ui/main.py` `_resolution`(`:107`), 작업 콜백 `success`·`failure`(`:646-672`), `_announce`·`_set_warning`·`_ack_settled`·`_supersede`·`_after_drain`(`:1606-1675`). `app/status.py` `_FAILURE_TEXTS`·`RETRY_CODES`·`failure_text`(`:13-34`). `app/desktop.py` `_open_sources`(`:307-354`)·`_close_sources`(`:355-372`)·`pause`·`resume`·`stop`(`:386-443`). `capture/wasapi.py` `stop`(`:416-429`)·worker finally(`:503-512`). `ui/tasks.py` `SAFE_CODES`·`run`(`:20-84`) |
| 기준 시험·문서 | `tests/ui/test_pause_retry_ui.py`, `tests/ui/test_ui_status_wording_ui.py`(`Win.fail` `:65-67`, SW-W3-06 `:153`), `docs/testing/ui-status-wording-cases.md`(§1.2·§1.3·§2·§7 결정 머리 `:10`), `docs/testing/case-space.md`(`:7`·`:23`·`:52-54`) |
| 겹침 | `build/def-writer-throughput/impl/r4/candidate`, `build/gf-14/impl/r2`(`base-to-candidate.diff`) |
| 방법 | `git --no-optional-locks show·diff·merge-base`, 판독 |

## 1. (1) "이미 닫힘" 확인 — 맞음

| PAUSE-ACK r4 경우 | `3c9440a4` diff(`test_pause_retry_ui.py`) | 규칙(`ui/main.py` `f73b4a8a`) |
|---|---|---|
| L3(DPA-U3S) | `(PAUSED_TEXT, "", SUSPEND_NOTICE)` → `(PAUSED_TEXT, "", "")` | W4a `_supersede`의 `("notice","suspend","suspend")` |
| L6-G(DPA-U6G) | `(SUSPENDED_TEXT, "", FAILED)` → `(SUSPENDED_TEXT, "", RESOLVED)` | W3(`RETRY_CODES` ∧ 같은 동작 ∧ `_ack_settled`) |
| L7(DPA-U7S) | `(PAUSED_TEXT, "", CLOSE_REFUSED)` → `(PAUSED_TEXT, "", CLOSE_RESOLVED)` | W4b `_after_drain` |

- `git merge-base --is-ancestor 3c9440a4 f73b4a8a`가 참이다. 작성자의 표와 같다.

## 2. 지적

### S2-1 T 갈래는 제품 제어 경로에서 UI 실패 code가 되지 않는다(전제)

- **사실(`f73b4a8a` 판독):**
  - **pause·suspend·stop:** `DesktopRecorder._close_sources`(`desktop.py:355-368`)가 각 `source.stop(timeout)`의 **모든 예외**를 잡는다. 하나라도 실패하면 `_ack_pending = True`로 두고 `RecordingError("CAPTURE_ACK_PENDING")`(R)을 낸다.
    - 그래서 `capture/wasapi.py`의 `STOP_TIMEOUT`(`:427`)·`DEVICE_STOP_FAILED`(`:508`)·`DEVICE_RELEASE_FAILED`(`:512`)는 UI까지 그 이름으로 오지 않는다.
  - **resume:** `DesktopRecorder.resume` → `_open_sources`(`:307-354`)가 source 시작의 **모든 예외**(`DEVICE_UNAVAILABLE`·`DEVICE_ACCESS_DENIED`·`FORMAT_CHANGED`·자기 `DEVICE_FORMAT_CHANGED` `:327` 포함)를 잡는다. 정리가 되면 `CAPTURE_START_FAILED_MEDIA_PRESERVED`, 아니면 `CAPTURE_START_FAILED_ACK_PENDING`을 낸다(둘 다 계약의 P).
  - **UI:** `ui/tasks.py` `run`(`:69-84`)은 예외 `args[0]`이 `SAFE_CODES`면 그 code, 아니면 `OPERATION_FAILED_MEDIA_PRESERVED`다. T 다섯이 `SAFE_CODES`에 있는 것은 다른 작업(AI·모델·장치 목록 등) 때문이다.
  - **기존 행 SW-W3-06:** `Win.fail(code)`(`test_ui_status_wording_ui.py:65-67`)가 작업 안에서 `RecordingError("DEVICE_STOP_FAILED")`를 **직접** 던지는 합성 경로다. 그 행이 고정한 "T 실패 → 같은 동작 성공"은 가짜 recorder에서만 생긴다.
- **결과:**
  - W7·`_resolution_t`·새 문구 둘·변이 UV-01~08은 제품 경로에서 작동할 입력이 없다.
  - 한편 실제로 남는 낡은 경고는 **resume 실패(P: `CAPTURE_START_FAILED_MEDIA_PRESERVED`) 뒤 resume 성공**이다. 녹음 중 상태 줄 옆에 "작업 실패: CAPTURE_START_FAILED_MEDIA_PRESERVED · 보존된 원본과 복구 정보를 확인하세요."가 남는다.
    - 이 경우는 PAUSE-ACK r4가 연 "뒤 작업 성공 뒤 앞선 실패 경고" 범주의 실제 남은 사례다.
    - 이 설계는 D-2(가)로 그것을 그대로 둔다.
- **권고(D-1 전에 범위 재설정):**
  - 계약 §1 code 분류표를 `SAFE_CODES` 목록이 아니라 **제어 작업별 실제 raise 자리**로 다시 만든다. 작성자가 경우의 수 §5에서 "구현 첫 단계"로 미룬 대조를 설계 단계로 당긴다. 아래는 판독 결과다.

    | action | 실제 UI code |
    |---|---|
    | pause·suspend | R(`CAPTURE_ACK_PENDING`·`WRITER_ACK_PENDING`), `OPERATION_FAILED_MEDIA_PRESERVED`(모르는 예외) |
    | stop | 같음 |
    | resume | `CAPTURE_START_FAILED_MEDIA_PRESERVED`·`CAPTURE_START_FAILED_ACK_PENDING`, 그 밖 recording·state 예외 |

  - 그 표로 D-1을 다시 묻는다.
    - **(가′)** resume P 실패 → resume 성공의 해결 문구(원본 보존 사실을 지우지 않는 합친 글, 아래 S2-2와 같은 "보장된 것만" 원칙). `CAPTURE_START_FAILED_ACK_PENDING`은 ack 사실 관문을 둔다.
    - **(나)** 이 단위를 닫고 "SW-W3-06은 합성 경로" 사실을 UI-STATUS-WORDING 사례 문서에 덧붙인다.

### S2-2 "T에는 ack 관문 없음"과 T·P 경계가 코드 의미와 다르다

- 계약 §2.1은 "T는 종료 확인 지연이 아니어서 `_ack_settled()`를 요구하지 않는다"고 한다. 그런데 제품에서 장치 정지 실패는 바로 **종료 확인 지연**이다. `_close_sources`가 `_ack_pending = True` + `CAPTURE_ACK_PENDING`으로 만든다.
- **`DEVICE_STOP_FAILED`의 뜻:** worker finally에서 `backend.stop()`이 실패한 것이다(`wasapi.py:503-508`). 장치가 시작된 채 남았을 수 있다.
  - 계약이 `DEVICE_RELEASE_FAILED`를 "장치가 남았을 수 있음"으로 P에 둔 것과 같은 성격인데, T에 넣었다.
  - 또 `_cleanup_error`는 다음 `start`(`:398`)까지 지워지지 않는다. 그래서 같은 source의 다음 `stop`은 다시 그 오류를 낸다.
- **결과:** 만약 T가 stop·pause에 도달하는 경로가 생기면, 관문 없는 W7이 STOP_RESOLVED("앞의 정지는 다시 시도해 **종료 확인을 마쳤습니다**")를 ack 미확인 상태에서 쓸 수 있다. 이는 §1.3 "보장된 것만 말한다" 원칙과 어긋난다.
- **권고:**
  - 장치 정지 계열(`STOP_TIMEOUT`·`DEVICE_STOP_FAILED`·`DEVICE_RELEASE_FAILED`)은 R과 같은 ack 관문 아래 두거나 P로 둔다.
  - 해결 글은 성공이 실제로 보장하는 사실만 말하게 한다.
  - (S2-1 재설정 뒤 이 갈래가 남을 때만 해당)

### S3-1 경우의 수: |F|·선택 방법·tuple 기록이 없다(`case-space.md:7`·`:23`·`:52`)

- **분모:** 3,360 = 14 × 10 × 4 × 3 × 2는 무제약 |Ω|다. "불가능·접힘 칸"을 말로만 적어 제약 후 |F|가 없다. 생성기와 독립인 분모 대조 방법도 없다.
  - 숫자가 UI-STATUS-WORDING의 3,360(그 문서 §2)과 같지만 축의 뜻이 다르다. 우연이라도 다시 세어 적기를 권한다.
- **A 축 제외:** {pause, suspend, resume, stop} × {R, T, P} 12칸 가운데 S2-1의 실제 raise 사실로 **제품 경로 불가**인 칸(모든 action × T, pause·suspend·stop × start-P 등)을 근거와 함께 표시해야 한다. 합성 rig로만 닿는 칸은 따로 표시한다.
- **34행 선택:** 위험 기반 필수 행인지, t-wise인지 방법이 없다. 축 값별 관측 수·빠진 tuple 기록이 없다(`case-space.md:23`).
- **oracle:** 손 literal, `app/status.py` import 0, 실제 `MainWindow`는 기준과 맞다. SW7-C-01의 "11개 손 목록"은 S2-1 표로 다시 만들어야 한다.
- **변이 10:** 형식은 맞다. 다만 UV-01~08 대부분이 S2-1에 따라 합성 경로 판별력만 보인다. 재설정 뒤 실제 경로 행으로 다시 짠다.

### S3-2 겹침 서술 갱신

- **DEF-WRITER-THROUGHPUT:**
  - 계약은 "p9 r3, `impl/r3/candidate`"를 인용한다. 지금 최신은 `impl/r4/candidate`이고, 그 `app/status.py`는 `f73b4a8a` 대비 `writer_load_lines` 정의와 `track_health_lines` 안 호출 한 줄만 더한다.
  - `RETRY_CODES`·문구 상수 자리와 다르다. 충돌은 없을 것으로 본다.
- **GF-14:**
  - `impl/r2`는 기준 `c71281ec`(UI-STATUS-WORDING 전)에 있다. 자기 변경은 `ui/main.py` import(`:60`)와 `_default_root`·`run`(`:1822`)이다.
  - `_supersede`(`f73b4a8a :1634`)와 다른 자리다. 다만 GF-14 자체가 `3c9440a4` 위로 다시 얹어야 한다. 구현 때 3-way는 각 단위의 자기 기준으로 확인한다.

### S3-3 결정 넷에 대한 검토 의견

| 결정 | 의견 |
|---|---|
| D-1 | 지금 형태((가) T 확장)로는 받지 않기를 권한다(S2-1). 실제 raise 표로 다시 묻는다: (가′) resume P 해결 / (나) 닫기 |
| D-2 | pause·stop의 `OPERATION_FAILED_MEDIA_PRESERVED`(원인 모름)는 (가) 유지가 맞다. resume의 `CAPTURE_START_FAILED_MEDIA_PRESERVED`는 실제 낡은 경고라 (나)형 합친 글을 고려할 가치가 있다. 원본 보존 사실은 남기고 실패는 해소로 바꾼다. `_ACK_PENDING` 쪽은 ack 관문을 둔다 |
| D-3 | T가 제어 경로에 없으면 논점이 사라진다 |
| D-4 | `ui-status-wording-cases.md` 끝 덧붙이기(append-only)가 맞다. 어느 결정이든 "SW-W3-06은 합성 경로" 한 줄을 넣기를 권한다 |

## 3. 관찰(심각도 없음)

- **O-1 지워서는 안 되는 경고:**
  - 녹음 손실·장치 경고는 alert 출처(`_alert_text`)로 오고, `_announce`가 alert를 덮지 않는다(`main.py:1606-1617`, G05R-01). W7도 W2(작업 시작 뒤 쓰기 0)와 시작 꼬리표가 failure일 때만 작동한다.
  - 그래서 손실 alert를 지우는 길은 설계상 없다. 이 성질은 SW7-G-01·A-01이 고정한다.
  - 단, 실패 글 자체의 "보존된 원본과 복구 정보를 확인하세요" 안내를 해결 글로 바꿀 때 그 안내가 아직 유효한지가 S2-2의 문제다.
- **O-2 "일부 원본 보존" 문구 단위(작성자 결정 5):**
  - ack 상태 줄은 UI-STATUS-WORDING이 이미 바꿨다(`ACK_PENDING_STATUS = "종료 확인 대기 · 다시 시도해 확인 필요"`, `status.py:13`).
  - 남는 것은 P 실패 글 하나다. S2-1 재설정의 (가′)가 resume P를 다루면 그 단위와 겹친다. root가 한 단위로 묶을지 정하기를 권한다.

## 4. 운영

- **쓰기:** `build/ui-stale-warning/review-p8-r1/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/ui-stale-warning/review-p8-r2/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 2, 관찰 1 — UI-STALE-WARNING 설계 r2 재확인(rcy-claude-p8, root 배정 r415). 작성 rcy-claude-pb. 대상 `build/ui-stale-warning/r2/report.md` `05c72bc58bcdd444`, `contract-draft.md` `66c66c9c367fae68`, `case-space-draft.md` `121b0cfcd6308ac8`, `tools/f-cells.json` `329b3258`. 판정 `decisions-r1.json`. 기준 `c95dab89`. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다

- **판정 r1 항목은 대부분 닫혔다.**
  - 실제 raise 표가 코드와 맞는다.
  - T 갈래 제거
  - MP 해결 글의 원본 보존 사실 보존
  - AP의 ack 관문
  - "일부 원본 보존" 문구 합침(MP·AP code별 실패 글)
  - |F|·선택 방법·tuple 기록
  - 겹침 갱신
  - "SW-W3-06은 합성 경로" 한 줄
- **남은 S2 하나:** AP 실패 뒤 **pause·suspend 성공**(ack 확정)은 실제로 가장 먼저 오는 성공이다. 그런데도 "장치 종료를 확인하지 못했습니다" 글을 남기고, 그것을 변이 UM-05로 고정한다.

## 0. 대조

| 판정 r1 | r2 | 판정 |
|---|---|---|
| S2-1 실제 raise 표 | 계약 §1. `c95dab89` 판독과 같다: pause·suspend·stop은 `_close_sources` → `CAPTURE_ACK_PENDING`, 재시도 포기 → `WRITER_ACK_PENDING`, resume·start `_open_sources` → MP(`desktop.py:354`)·AP(`:353`). `NO_RECORDING`(StateConflict)·`RESUME_REQUIRES_PAUSED`·`RECORDING_ALREADY_ACTIVE`는 `SAFE_CODES` 밖이라 OPF(`ui/tasks.py` `run`). T 다섯 제어 code 0 | 닫힘 |
| S2-1 W7·T 문구·UV-01~08 삭제 | 삭제 | 닫힘 |
| D-1 (가′) MP → resume 해결 글이 원본 보존 사실을 지킴 | START_RETRY_RESOLVED "… 그 전 원본은 보존돼 있습니다." MP 경로는 `_close_sources` → `recording.pause()` → `PAUSED`·`_ack_pending = False` 뒤 raise(`desktop.py:343-354`)라 보존·ack 확정이 보장된다 | 닫힘 |
| AP ack 관문 | W8 (f): AP일 때만 `_ack_settled()`, MP·그 밖은 recorder 읽기 0(UM-10) | 닫힘 |
| S2-2 보장된 것만 | §2.3 "보장하는 사실" 칸. AP 해결 글은 원본 보존을 말하지 않음. stop 짝은 stop 성공 자체(세션 끝·원본 저장)를 근거로 둠 | 닫힘 |
| O-2 문구 합침 | §2.4 MP·AP code별 실패 글, code 끝 괄호(§1.3 말투), `RETRY_CODES` 불변(SW8-C-01), OPF 일반 글 유지 | 닫힘 |
| S3-1 |F|·선택·tuple | |Ω| 540, 실행 가능 짝 71 × 2 × 3 = |F| 426, 독립 산출 `count_f.py`(import는 stdlib뿐), 해결 칸 16 손 목록, 결정 함수 전수 + 위험 기반 창 18행, node ↔ F 칸 대응 기록 계획 | 대부분 닫힘. S3-1(아래) |
| S3-2 겹침 | WRITER `impl/r4` 다른 자리. GF-14는 `c95dab89`에 들어감(`f73b4a8a..c95dab89` `ui/main.py` +14·−1) | 닫힘 |
| 판정 S3 SW-W3-06 한 줄 | §3에 문장 고정 | 닫힘 |

## 1. 지적

### S2-1 AP 뒤 pause·suspend 성공은 ack를 확정하는데 "확인하지 못했습니다"가 남는다

- **실제 경로(계약 §1 "실패 뒤 상태"와 경우의 수 §1 제약이 스스로 적음):**
  - AP 뒤 녹음은 기록 상태이고 ack 대기다. 다음 성공은 pause·suspend·stop이다.
  - resume은 pause 성공(쓰기 없음)을 거친 뒤에야 가능하다.
- **코드:**
  - AP는 `_open_sources`의 정리(`_close_sources`)가 실패해 `_ack_pending = True`인 채로 raise된다(`desktop.py:343-353`). 녹음은 resume·start가 이미 RECORDING으로 만든 상태다.
  - 다음 pause가 성공하면 `_close_sources`가 남은 source 정지를 확인(`_sources.clear()`)하고, `recording.pause` 뒤 `_ack_pending = False`, `PAUSED`가 된다(`:386-409`).
  - 그 순간 경고 칸의 AP 글 "녹음을 시작하지 못했고 **장치 종료를 확인하지 못했습니다** · 잠시 뒤 다시 시도하세요."는 사실과 다르게 된다.
- **설계:**
  - SW8-06 "AP 실패 글 그대로(pause는 해결 아님)"
  - 변이 UM-05 "pause 성공도 해결"을 결함으로 둠
  - 그래서 사용자는 일시정지 상태에서 "확인하지 못했다"는 글을 본다. resume(SW8-04)이나 stop을 한 뒤에야 바뀐다.
  - 이는 이 단위의 목적(뒤 성공이 앞 실패 경고를 해소)과 §1.3("보장된 것만")에 어긋난다. R 갈래에서 W3가 같은 동작 재시도로 해소하는 것과도 균형이 맞지 않는다.
- **권고:** W8에 짝 하나를 더한다. AP → pause·suspend 성공 ∧ `_ack_settled()` → 새 글
  - 예: `앞의 녹음 시작 실패 뒤 장치 종료 확인을 마쳤습니다 · 일시정지 상태입니다.`
  - 근거: pause 성공 = source 정지 확인 + 녹음 PAUSED
  - **원본 보존은 말하지 않는다.** pause가 그 전 원본을 봉인하지만, 그 문장이 꼭 필요하지는 않다. 넣으려면 MP와 같은 근거 칸을 쓴다.
- **바뀌는 것:**
  - 해결 칸 +4(resume·start AP × pause·suspend × settled)
  - SW8-06 기대
  - UM-05를 "AP pause 해결 없음"으로 뒤집기
  - SW8-04는 pause 뒤 이미 해결 글이 써지므로, 다음 resume은 W8 대상이 아니다(시작 꼬리표가 result). 그래서 "resume 뒤 해결 글 그대로 또는 지움"으로 고친다.
- 대안: 지금 동작을 root 결정으로 기록한다(AP는 resume·stop으로만 해소). 그러면 SW8-06을 "의도된 낡은 글"로 사례 문서에 적는다.

### S3-1 결정 함수의 정의역과 F의 C 축이 다르다

- 계약 §2.1: `_stale_resolution(start, action, ack_settled)`는 W2를 받지 않는다. `_supersede`가 W2를 먼저 본 뒤 부른다.
- 경우의 수 §2는 결정 함수를 "F 전수(426)"로 매개변수화한다. 그런데 426 = 71 × **C(W2) 2** × D 3에서 C는 그 함수가 볼 수 없는 축이다.
- **둘 중 하나로 맞춘다:**
  - (가) 함수에 `w2_clean: bool`을 넣어 정의역 = F(426)
  - (나) 함수 전수는 213칸(71 × 3)이고, C 축은 `_supersede` 단위 행 둘(written이면 함수 호출 0)과 창 행 SW8-09로 덮는다고 적는다
- 해결 칸 16의 "C = 없음" 조건도 같은 자리에서 판정한다.

### S3-2 제외 근거의 확인 시점

- F 제외 근거(71 짝)는 판독이다. "구현 첫 단계 probe"로 미뤘다. 검토자가 표본 셋을 판독으로 확인했다.
  - MP 뒤 pause 불가: 이미 PAUSED라 `recording.pause`가 거부
  - pause·suspend R 뒤 resume 불가: pause 성공이 같은 동작 짝이라 W3가 씀
  - start OPF 뒤 resume·pause·stop 불가: 세션 없음
- 봉인 전에 probe 행(금지 짝마다 실제 rig로 "도달 불가 = 앞 성공이 경고를 이미 썼거나 작업 자체가 실패")을 경우의 수에 **행으로** 넣기를 권한다(`case-space.md:7` "제외는 구체 근거와 독립 검토"). 결과가 다르면 추록으로 바꾸는 절차는 그대로 둔다.

## 2. 관찰

- **O-1 AP → stop 짝의 관문:** stop 성공 경로는 `_close_sources` 성공과 `_ack_pending = False`(`desktop.py:418-443`)를 이미 포함한다. 그래서 AP → stop의 `_ack_settled()` 관문은 늘 참이다. 해롭지는 않다(UM-02가 stop 칸을 잡지 못할 뿐). 경우의 수 §1 해결 칸 표의 "AP stop settled" 2칸은 사실상 "AP stop" 전체다. 그 점을 한 줄 적어 두면 변이 판독이 쉽다.

## 3. 결정 의견

| 결정 | 의견 |
|---|---|
| D-2′(시작 실패 code별 글) | 넣음에 찬성. code 끝 괄호로 기존 `in` 단언 유지 |
| D-3(stop 짝) | 넣음에 찬성. stop 성공 콜백이 경고를 쓰지 않아 "원본 저장 완료" 옆에 시작 실패 글이 남는 실제 낡은 경고다 |
| D-5(결정 함수 분리) | 찬성. 단 S3-1의 정의역 정리가 따른다 |
| OPF 유지 | 찬성(원인 모름) |
| S2-1 새 짝 | 위 권고(AP → pause·suspend ∧ ack 관문) |

## 4. 운영

- **쓰기:** `build/ui-stale-warning/review-p8-r2/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/ui-stale-warning/review-p8-r3/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2, 관찰 1 — UI-STALE-WARNING 설계 r3 재확인(rcy-claude-p8, root 배정 r422). 작성 rcy-claude-pb. 대상 `build/ui-stale-warning/r3/report.md` `7fe0801b0494339b`, `contract-draft.md` `6dd592e049ac2b9e`, `case-space-draft.md` `d78f56a1c5ee5cfe`, `tools/count_f.py` `37e1f1c9`, `tools/f-cells.json` `1e860f08`(파일 해시가 `r3/sha256.txt`와 같음). 판정 `decisions-r2.json` `13b022c7`, `decisions-r3.json` `dcedb9ea`(D-6 그대로 둠). 기준 `c95dab89`. 판독만 했다(실행 0, 도구도 돌리지 않음). 검토자 판정이며 최종 승인이 아니다

- **r2 S2-1은 닫혔다.**
  - AP 뒤 pause·suspend 성공은 `_ack_settled()` 관문 아래에서 START_FAILURE_PAUSE_RESOLVED를 쓴다.
  - 글은 그 성공이 보장하는 사실(장치 종료 확인, 일시정지)만 과거형으로 말한다.
  - SW8-06이 바뀌었고, UM-05가 낡은 글 변형을 죽이도록 뒤집혔다.
- **S3-1·S3-2·O-1도 반영됐다.**
- **남은 S3 둘은 계약을 바꾸지 않는다.**
  - S3-1: 창 행 셋의 구성·관측 시점이 글로 고정돼 있지 않다.
  - S3-2: 분모 근거 문장 둘이 코드와 다르다. 셈은 바뀌지 않는다.
- **수락 조건:** S3-1 세 줄을 봉인 본문에 넣는다(root 봉인 때 또는 pB 한 줄 고침). S3-2는 봉인 때 문장만 고친다.

## 0. 대조

| r2 지적·판정 | r3 | 판정 |
|---|---|---|
| **S2-1** AP 뒤 pause·suspend 성공에 낡은 "확인하지 못했습니다" | 계약 §2.1 표에 (AP, pause·suspend, `w2_clean` ∧ `ack_settled()`) → START_FAILURE_PAUSE_RESOLVED `앞의 녹음 시작 실패 뒤 장치 종료 확인과 일시정지를 마쳤습니다.` | 닫힘. 근거는 아래 |
| 해결 글이 보장하는 사실만 | pause 성공 = `_close_sources` 성공(남은 `_sources` 모두 정지 확인 → `clear`, `desktop.py:356-373`) + `recording.pause` 성공(`_transition(PAUSED)`가 drain 뒤, `recording.py:1504-1523`) + `_ack_pending = False`(`desktop.py:409`). suspend는 RECORDING이면 같은 `pause(reason="SUSPEND")`다(`power.py:19-30`). "해결"·원본 보존 주장은 0 | 맞음 |
| 과거형(p8 예시 "일시정지 상태입니다"를 고침) | 네 글 모두 과거형. 뒤 resume 뒤에도 참이다. D-6 (가)와 SW8-04가 맞물림 | 맞음. p8 예시의 결함을 작성자가 바로잡았다 |
| SW8-06 교체 | (start, AP) → pause → 해결 글(낡은 AP 글이 남으면 실패) | 맞음 |
| UM-05 뒤집기 | "AP pause·suspend 해결 없음" → 단위 4칸, SW8-04·06·19. UM-12(시작 주장)·UM-13(suspend 빠짐) 추가 | 맞음. 칸 수 4·4·2 대조함 |
| **S3-1** 정의역 ↔ C 축 | 안 (가). `_stale_resolution(start, action, w2_clean, ack_settled)`, |Ω_fn| = 15 × 6 × 2 × 2 = 360. 관문 호출 1회 = AP ∧ clean ∧ B ∈ {pause, suspend, resume, stop} = 2 × 4 × 2 = 16칸, 나머지 344칸 0. `_supersede` 앞머리: W8 → None이고 clean이면 W3·W4a. W8 꼬리표(code MP·AP)는 `RETRY_CODES`·notice·refusal과 서로 겹치지 않음 | 닫힘 |
| **S3-2** 제외 근거 시점 | probe PR-01~04를 봉인 행으로 넣음. 다시 세어 r2 제외 19짝 중 15짝이 실제로 닿음을 스스로 찾음. r3 제외는 MP × {pause, start} 4짝 | 닫힘. 표본 판독은 아래 §2 |
| **O-1** AP → stop 관문 늘 참 | 계약 §2.1 끝에 기록. pause `:409`·resume `_begin_run` `:150`·stop `:443`도 같음. UM-02는 단위 거짓 8칸과 SW8-07·08로만 죽음 | 닫힘. 단 거짓 길 문장 하나는 S3-2(가) |
| 조건 (b) 제거 | MP·AP는 `_open_sources`에서만 난다(`desktop.py:353-354`). 그것을 부르는 것은 `start`·`resume`뿐이다(`power.resume` → `recorder.resume`). library 일괄 실패(`ui/main.py:1440`)는 이 code를 싣지 않는다 | 맞음(같은 변이) |
| D-6 | 판정 r3 (가) 그대로 | 이견 없음 |

## 1. 지적

### S3-1 창 행 셋의 구성·관측 시점이 글로 고정되지 않았다(봉인 전 한 줄씩)

**(가) SW8-19는 절전 알림이 실패하는 resume 작업 도중에 와야만 닿는다.**

- 절전 작업은 늘 알림 쓰기 뒤에 시작한다: `_power_event("suspend")`가 먼저 `_set_warning(..., "notice", "suspend")`(`ui/main.py:605`)를 쓰고, 그다음 `_drain_power`(`:613`, `:625`)를 부른다.
- 그래서 "AP 실패 → 그다음 절전 알림"으로 짜면 다음이 일어난다.
  - 알림이 AP 꼬리표를 덮는다.
  - suspend 작업의 시작 꼬리표는 (notice, suspend)가 된다.
  - 성공하면 W4a가 지운다(`:1649-1652`).
  - 그 결과 기대 글 대신 빈 경고가 된다.
- AP 꼬리표가 suspend 시작 꼬리표가 되는 유일한 순서는 이렇다.
  1. resume 작업이 도는 동안 절전 알림이 온다(busy라 drain은 미뤄진다).
  2. AP 실패의 `_announce`(`:671`)가 알림 위에 AP 꼬리표를 쓴다.
  3. `failure`의 `_drain_power`(`:673`)가 suspend 작업을 시작한다.
- 기존 SW-F-01(`tests/ui/test_ui_status_wording_ui.py:181`, `c95dab89`)이 같은 모양이다: `pause_and_hold` → `_power_event("suspend")` → `release_and_settle`.
- **고칠 글:** "resume을 붙든 채 절전 알림 → 놓아 AP 실패 → drain된 suspend 성공(True)"
- SW8-19는 UM-13의 유일한 창 행이고, UM-05·12의 suspend 쪽 창 행이다.

**(나) SW8-09의 기대 "절전 알림 글"은 drain된 suspend가 끝나기 전에만 참이다.**

- resume 작업 중 알림이 쓰이면 W2로 W8이 빠진다(맞음).
- 그러나 resume 성공의 `_drain_power`(`:658`)가 곧바로 suspend 작업을 시작한다. 그 시작 꼬리표는 (notice, suspend)이고, 성공하면 W4a가 `""`로 지운다.
- 그래서 가라앉은 뒤 경고는 `""`이고, indicator는 `Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다`다.
- **고칠 것:** 관측 시점(resume 성공 직후, suspend를 붙든 채)을 적거나, 가라앉은 뒤 기대(`""` + indicator)로 바꾼다.
  - 어느 쪽이든 UM-11은 죽는다. 변이에서는 resume 성공이 해결 글을 쓰고, drain된 suspend의 시작 꼬리표가 result라 W4a가 지우지 않는다. 그래서 최종 글이 해결 글로 남는다.
  - SW8-09는 UM-11의 유일한 창 행이다.
- 이 행은 r2부터 같았는데 p8 r2 검토가 놓쳤다.

**(다) 사실 주입(SW8-07·08·20)은 `_ack_settled`의 읽기에만 걸어야 한다.**

- 같은 성공 콜백 안에서 `capture_progress`를 보호 없이 읽는 자리가 셋 더 있다:
  - `_recording_live`(`:697`, `_update_controls`에서)
  - `pause_resume` 대체 읽기(`:795`)
  - `_show_capture_status`(`:1897`, pause_resume의 `done`에서)
- 그래서 `recorder.capture_progress` 전체를 바꾸면 문제가 생긴다.
  - 예외 주입(SW8-08)은 `done`이나 `_update_controls`에서 터진다. pytest-qt가 이벤트 루프 예외로 실패시킨다.
  - 값 주입(SW8-07 `ack_pending=True`)은 control_mode·indicator를 바꾼다.
- 기존 SW-F-03(`:167-178`)의 호출자 한정(`sys._getframe(1).f_code.co_name == "_ack_settled"`)을 쓰라고 §2.2 "사실 주입" 줄에 적는다.
- SW8-20은 주입을 SW8-08의 pause 성공 한 번에만 두고, resume 때는 사실대로 읽는다(행 글은 이미 그렇다).

### S3-2 분모 근거 문장 둘이 코드와 다르다(셈은 그대로)

**(가) "suspend가 RECORDING이 아닌 상태에서 False로 성공하면 관문이 거짓"(계약 §2.1 O-1, 경우의 수 §1 O-1)은 닿지 않는다.**

- AP 뒤 RECORDING을 벗어나는 성공(pause `:409`, stop `:443`, resume `:150`)은 모두 ack를 지운다. False 성공은 그 지운 표시를 그대로 둔다. 그래서 그 suspend의 관문은 참이다.
  - 도구의 상태 모델에서도 비 REC 상태는 늘 `clear`다.
- 게다가 (A, suspend)는 실패 작업 바로 다음에서만 닿는다(S3-1 (가)). 중간 성공을 거친 suspend는 앞의 알림 쓰기가 A 꼬리표를 덮는다.
- 그래서 AP 뒤 관문 거짓은 읽기 주입(값·예외) 하나뿐이다. 문장을 이렇게 고친다.
- `count_f.py`의 `model_pairs`는 suspend를 자유로운 중간 성공으로 둔다. 검토자가 짝마다 따져 보니 suspend 중간 성공에만 기대는 짝은 0이다.
  - R의 pause·suspend 짝과 AP는 pause 중간 성공이 같은 상태를 만든다.
  - MP·stop R·OPF에서 suspend는 상태를 바꾸지 않거나 다른 길이 있다.
  - 그래서 NAT 72·INJ 86은 그대로다. "suspend 작업은 알림 쓰기 뒤라 중간 성공이 될 수 없음, 짝 집합 영향 0" 한 줄을 §1에 둔다.

**(나) start OPF × pause·resume·stop 3짝의 근거 "`RECORDING_ALREADY_ACTIVE`(살아 있는 세션에서 나는 OPF) 뒤"는 UI에서 닿지 않는다.**

- 녹음 시작 단추는 `_recording_live() is False`일 때만 켜진다(`ui/main.py:706-710`). REC·PAUSED면 꺼진다.
- `desktop.start`의 `RECORDING_ALREADY_ACTIVE`(`desktop.py:181-187`)가 UI에서 나는 경우는 CREATED뿐이다(`_recording_live`는 CREATED를 살아 있음으로 보지 않음). 그때는 pause가 `PAUSE_REQUIRES_RECORDING`으로 실패하고 stop 단추는 꺼져 있다.
  - PR-03·04의 "시작 컨트롤 비활성" 기대와 같은 사실이다.
- 3짝을 F에 두는 것 자체는 해롭지 않다. 정의역 360 전수라 단위가 덮고, 창 행은 이 짝을 쓰지 않는다.
- 근거만 고친다. 다음 중 하나다.
  - "OPF는 원인 모름 → 6상태 보수 포함"(도구 `START_STATES`가 이미 그렇다)
  - 구체 길: `RecordingService.start`가 RECORDING 전이 뒤 실패해 `START_FAILED`·세션 RECORDING으로 남는 OPF. 이 길은 확인하지 않았다.
  - 또는 probe 행

## 2. 표본 판독(r3가 새로 넣은 F 짝)

- **(pause, CAP) × resume(주입):**
  1. pause 성공에서 W3 `_resolution("pause", "pause")`의 관문 읽기가 예외 → 쓰기 없음
  2. PAUSED
  3. `pause_resume`이 library PAUSED라 resume을 고름(`:788-811`)
  4. 성공해도 W3 `("pause", "resume")`는 None
  - 닿는다.
- **(resume, AP) × start(주입):**
  1. stop 성공의 W8 관문 읽기 예외 → 쓰기 없음
  2. 세션 끝 → `_recording_live` False → 시작 단추 켜짐
  3. start 성공은 STARTED를 씀
  - 닿는다.
- **(resume, AP) × resume(주입) = SW8-20:**
  1. pause 성공 관문 예외 → PAUSED
  2. resume 성공 → `_begin_run`이 ack를 지움 → 관문 참 → START_RETRY_ACK_RESOLVED
  - 글이 보장하는 사실(다시 시작 + ack 확정)과 맞는다.
- **(stop, CAP) × resume(자연) = SW8-16:**
  1. stop이 `_close_sources`에서 실패 → REC, pending
  2. pause 성공: W3 `("stop", "pause")`는 같은 동작 짝이 아님 → 쓰기 없음
  3. resume 성공 → R 글 그대로
  - 맞다.
- **제외 MP × pause(PR-01):**
  - MP 뒤 library PAUSED라 `pause_resume`이 resume을 고른다.
  - 별도 rig의 `recorder.pause()` 직접 호출은 `recording.pause`의 `PAUSE_REQUIRES_RECORDING`(`recording.py:1517`)로 실패한다.
  - 그 직접 호출은 `_ack_pending = True`를 남긴다(`desktop.py:405`). "별도 rig"라는 행 글이 맞다.
- **도구:**
  - `NAT`·`INJ` 손 표와 `model_pairs`를 (resume, AP)·(resume, MP) 두 짝에서 손으로 돌려 표와 같음을 확인했다.
  - 해결 16칸, 관문 호출 16칸, UM-02 8칸, UM-07 6칸을 대조했다.
  - 창 20행 → 서로 다른 F 칸 15, 해결 칸 8, 축 관측 A 8/15·B 6/6·C 2/2·D 2/2. 검토자가 행마다 세어 같았다.

## 3. 관찰

- **O-1 D 축은 함수 수준 축이다.**
  - 관문을 부르지 않는 칸(AP 해결 짝 밖)에서 제품의 D 참·거짓은 구별되지 않는다(읽기 0).
  - 그래서 |F| 344 가운데 제품에서 구별되는 칸은 86 × 2 + 8 = 180이다.
  - 정의역 전수 360을 단위가 돌므로 덮음 손실은 없다. 계약 §2.1의 D 정의("함수가 받는 관문 값")와도 맞다. F를 "함수 정의역 가운데 제품 도달 짝의 칸"으로 읽으면 된다는 한 줄이면 충분하다.

## 4. 운영

- **판독:** `git --no-optional-locks show c95dab89:`
  - `src/recoryn/app/desktop.py`, `app/power.py`, `app/recording.py`, `ui/main.py`
  - `tests/ui/test_ui_status_wording_ui.py`
  - 임시 사본 둘은 scratchpad에 두었다.
- **기준 사슬:** `c95dab89`는 현재 `HEAD` `93ea258b`의 자손이다(`task/gf-14-publish-r2`). 판독 기준으로는 r3 보고와 같다.
- **쓰기:** `build/ui-stale-warning/review-p8-r3/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리

## 검토: `build/ui-stale-warning/review-p8-impl-r1/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3, 관찰 2

**UI-STALE-WARNING 구현 r1 비작성자 코드 검토(rcy-claude-p8, root 배정 r448, 설계 검토자).**

- **대상(hash 대조함):**
  - `impl/r1/report.md` `a6177866`, `addendum-r446.md` `89c6305a`
  - `candidate/`·`candidate.diff`·`mutants/`·`runs/`·`tools/`·`impl-post.md`
  - 봉인 `impl/seal/`: `seal.txt`가 적은 contract `fd4aadd8`, case-space `fce144aa`, changes `1bb7f768`과 같음
  - 판정 `decisions-r1~r4.json`
- **작성자:** rcy-claude-pb
- 자기 최종 승인 아님.

## 0. 확인한 기준 tree

- 기준 tree를 scratch에 다시 만들었다: `c95dab89` + **DEF-WRITER-THROUGHPUT r5 후보 21파일 전체** + r1 후보 6파일.
- **작성자 scratch tree와 같다:** 작성자 기준 tree(`…/7f9219be-…/scratchpad/usw/base`)와 `diff -rq` 0. 작업 tree는 `.mypy_cache`·`.ruff_cache`만 다르다(읽기만 함).
- `make_candidate.py`와 같은 방식(difflib)으로 재생성한 diff가 `candidate.diff`와 bytes 같다. src 변경은 `status.py` +22 −0, `ui/main.py` +44 −2다.

## 1. 다섯 항목

### (1) 봉인이 코드보다 앞서는가 — 맞음

- **seal 시각:** `seal.txt` `sealed_at 2026-12-26T20:23:15Z`. 봉인 파일 mtime은 20:23:05~15Z다.
- **봉인 직후 보고:** 준비 보고 `impl/report.md`(20:26:52Z)가 "코드 0, 시험 실행 0"이라 적었다.
- **코드는 그 뒤다:** 진행본 `r1/wip/`가 20:57Z, 후보와 `candidate.diff`가 21:13:53Z다.
- **봉인 = r3 초안 + 표시된 고침뿐:** r3 초안(`6dd592e0`·`d78f56a1`) 대비 차이는 봉인 머리 단락과 "(봉인 고침·더함, p8 r3 …)" 표시 줄뿐이고, `changes.md`의 일곱 곳과 맞는다.
- **사례 문서:** `ui-stale-warning-cases.md`는 봉인 contract·case-space bytes를 각각 정확히 한 번 담고, `impl-post.md`로 끝난다(재확인함).
- **참고:** `runs/` 로그 mtime은 모두 21:13:53Z(복사 시각)이므로 실행 시각 증거는 아니다.

### (2) 해결 글과 보장 사실 — 맞음(S3-3 기록 보완)

- **결정 함수:** `_stale_resolution`(`ui/main.py` 후보)은 봉인 계약 §2.1 표 그대로다.
  - `w2_clean` 거짓이거나 kind ≠ failure면 None이다.
  - MP는 표 `{resume, stop}`이고 관문을 읽지 않는다.
  - AP는 표 `{pause, suspend, resume, stop}`에 있을 때만 `ack_settled()`를 읽는다(`text is not None and ack_settled()`의 단락 평가).
  - `_supersede` 연결은 계약의 의사 코드와 같다. W3·W4a 이하는 바뀌지 않았다.
- **resume P(MP) 실패 → resume 성공:** `START_RETRY_RESOLVED` "…다시 시작해 해결됐습니다 · **그 전 원본은 보존돼 있습니다.**" 원본 보존 사실을 지킨다(판정 r1 S2-1 D-1 (가′)).
  - MP는 `_open_sources`의 정리가 `_close_sources` 성공 → `recording.pause` 성공 → `_ack_pending=False` 뒤에 낸다(`app/desktop.py:338-354`, 기준 tree 판독).
- **AP는 네 action 모두 관문 아래에서만 해결된다.**
  - pause·suspend 글 "장치 종료 확인과 일시정지를 마쳤습니다"에는 시작에 대한 주장이 0이다.
  - pause 성공은 `_close_sources`가 AP 때 남은 source를 다시 멈춘 확인이다(`:386-409`). AP 뒤 `self._sources`가 비워지지 않으므로 같은 source를 다시 정지한다.
  - stop 글은 `_close_sources` 성공 + `recording.stop` 성공 + ENDED가 보장한다(`:418-445`).
- **T 갈래 0:** W7·`_resolution_t`·T 글 둘·UV 행 흔적이 후보 diff에 0이다(판정 r1 S2-1).
- **"일부 원본 보존" 문구 합침:** PAUSE-ACK 판정 r4·r5가 연 후속 단위를 판정 r1 O-2가 이 단위로 합쳤다. 남은 P 실패 글은 `_START_FAILURE_TEXTS`의 MP 글 "그 전 원본은 보존됐으니 다시 시도하세요."이고, `RETRY_CODES`(= `frozenset(_FAILURE_TEXTS)`, 그대로)의 밖이다. 단위 SW8-C-01·02가 지킨다.

### (3) 녹음 손실·장치 경고(alert)를 지우는 길 — 없음

- 경고 칸 쓰기는 `_set_warning` 한 곳(`warning.setText` 유일, `ui/main.py` 후보 `:1656-1662`)뿐이고, 쓸 때마다 꼬리표와 번호를 바꾼다.
- alert는 `_alert` → `_set_warning(…, "alert")`(`:2050-2052`)이다. 실패 글은 `_announce`가 alert 표시 중이면 양보한다(`:1652-1653`).
- **W8이 쓰는 조건:** 시작 꼬리표가 failure(MP·AP)이고 그 뒤 쓰기가 0(`seq` 같음)일 때뿐이다.
  - alert가 작업 전에 있었으면 시작 꼬리표가 alert다 → None(SW8-17).
  - 작업 중에 쓰였으면 `seq`가 바뀐다 → None(단위 C 거짓 칸, UM-03).
- W8은 `_alert_text`, `indicator`(저장 오류), `track_health`를 건드리지 않는다. `_tick`의 저장 실패·프레임 유실 alert는 조건이 남아 있는 동안 매 tick 다시 쓴다.

### (4) 손 literal oracle과 BASE 실패 17 — 맞음(재현함)

- **단위:**
  - 해결 글 넷과 해결 16칸(`RESOLVING`)은 손 literal과 손 목록이다. `recoryn.app.status` 상수는 import하지 않는다.
  - `status`는 분류 행 C-01·02(`RETRY_CODES`, `_START_FAILURE_TEXTS` 키)에만 쓴다.
  - 관문 호출 16칸(`GATE_READ`)은 봉인 §2.1의 정의 문장을 그대로 옮긴 내포식이다.
- **창:** 글 18개 모두 손 literal이다. MP·AP·CAP는 가짜 장치의 시작·정지 예외에서 제품 감싸기(`_open_sources`·`_close_sources`)로 생긴다. 사실 주입은 `_ack_settled` 호출자로 한정한다(SW-F-03 방식).
- **검토자 실행**(scratch tree, 단일 모듈, 시작마다 커밋 여유 확인, offscreen, 로그 `runs/`):

| 실행 | tree | 시작 때 커밋 여유 | 결과 |
|---|---|---|---|
| `tests/unit/test_stale_resolution.py` | 작업(LF) | 7.88 GB | **364 passed**(`work-lf-unit.log` `3d7443c5`) |
| `tests/ui/test_ui_stale_warning_ui.py` | 작업(LF) | 7.93 GB | **24 passed**(`work-lf-ui.log` `0f55df37`) |
| 같은 창 모듈 | BASE(제품 변경 0) + 새 시험 파일만 | 7.80 GB | **17 failed, 7 passed**(`base-lf-ui.log` `0075ba6a`) |

- **BASE 결과 해석:**
  - 실패 17은 작성자 `runs/base-ui-lf.log`의 node 목록과 같다. 17건 모두 `AssertionError`(`--tb=line` 34줄 = 요약 17 + 위치 17)이고 시간 초과·오류는 0이다.
  - 통과 7은 SW8-09·11·14·15·16·17·18로, 동작이 같아야 하는 행이다.
  - BASE 실패 가운데 SW8-07·08·10·12·13과 PR-01~04는 실패 글 표(`_START_FAILURE_TEXTS`) 차이로 실패한다. W8 자체의 판별은 변이(HEAVY)가 맡는다.

### (5) 변이 정의와 실행기 — 맞음(S3-2 보강)

- **정의가 봉인 §5의 죽일 행 전체다.** 생성기(`make_mutants.py`)의 `MUTANTS`와 `mutants/UM-*.json`을 메모리에서 대조했다(`tools/usw_check.py` `b16805bb`).
  - `file`·`edits`·`expect` 13개가 모두 같다.
  - 모든 고정 문자열이 후보에서 정확히 한 번 나온다.
  - 칸 수: 합 130, 서로 다른 node 90
- **독립 재평가:** 후보의 W8 블록에 변이를 걸어 360칸을 다시 계산하고, 값이나 관문 호출 수가 바뀌는 칸을 셌다.
  - 13개 모두 **기대 단위 칸 가운데 바뀌지 않는 칸이 0**이다. 기대 집합의 단위 칸은 전부 죽일 수 있다.
  - 기대 밖에서 더 바뀌는 칸은 관문 호출 수만 바뀌는 칸이다(UM-01·02·03 8, UM-05 4, UM-07·13 2). 봉인이 요구하지 않은 추가 검출이라 기대에 넣지 않아도 된다.
- **창 행:** 기대에 든 창 행이 변이에서 실패하는지 경로로 따졌다. UM-01의 01~06·19·20, UM-02의 07·08, UM-05의 04·06·19, UM-06의 01·20, UM-07의 03·05, UM-09의 12, UM-11의 09(① 직후 글이 해결 글), UM-12의 06·19, UM-13의 19가 모두 첫 글 단언에서 갈린다.
- **작성자 해석 질문 넷(UM-03·04·06·10):** 찬성한다. 위 재평가에서 넷의 기대 단위 칸은 "변이가 값(UM-10은 호출 수)을 바꾸는 칸 전체"와 같다.
- **UM-01 자리 이동:** 함수 첫 문장 `return None`으로 옮긴 것에 찬성한다. 호출 자리 변이는 함수를 직접 부르는 단위 16칸이 볼 수 없다.
- **실행기 판정은 봉인 행 전체 실패 = KILLED다.** `mutants.py` `verdict`를 판독했다.
  - KILLED는 `FAILED == expect`, `ERROR` 0, `PASSED ∪ FAILED ∪ ERROR == expect`, exit 0·1일 때만이다.
  - 하나라도 통과하면 PARTIAL(KILLED 아님), 빠짐·남음·오류·exit 2 이상은 INVALID다.
  - 실행 대상은 기대 node만이고, 파일 복원은 `finally`다.
  - 실패 원인은 가리지 않는다(S3-2).

## 2. 작성자 검토 요청(report §2)

| 요청 | 판단 |
|---|---|
| SW8-11·14: `RecordingService.resume` 한 번 `RecordingError("RESUME_REQUIRES_PAUSED")` | 받아들임. 제품 예외 type 그대로이고 `DesktopRecorder.resume`이 `_begin_run` 전에 던진다. 상태가 PAUSED로 남아 뒤 resume이 자연히 성공한다 |
| SW8-18: probe `RuntimeError` | 받아들임(안전 code 아님 → OPF) |
| SW8-10: `window.operation(lambda: None, action="library")` | 받아들임(봉인 "결과 글 안 쓰는 library 성공") |
| PR-01·02: 별도 rig의 직접 `pause()` | 받아들임. 봉인 글 그대로다. 남는 ack 대기는 관찰 O-2 |

## 3. 지적

| ID | 심각도 | 자리 | 요지 | 고침 |
|---|---|---|---|---|
| S3-1 | S3 | `impl-post.md` 머리 "기준 tree", `r1/report.md` 머리, `wip/WIP.txt` | 기준 tree를 "WRITER r5 후보(`status.py` `0420d572`, `recording.py` `eac92b39`)"로 적는다. 실제로는 후보 21파일 전체를 얹었다(작성자 scratch와 대조). 두 파일만 얹으면 깨진 tree가 된다: r5 `recording.py`가 c95의 `capture/queue.py`에 없는 `pending.get_many`(`:1480`)와 `storage/chunks.py`에 없는 `WRITE_BATCH_MS`(`:313`·`:1452`)를 부른다. 검토자가 처음에 그렇게 재구성했다. 이 기록은 사례 문서에 실려 공개된다 | "WRITER r5 후보 전체(21파일)를 얹음"과 그 목록 hash 하나를 적는다. WRITER 공개 뒤 재기준 때 함께 고쳐도 된다 |
| S3-2 | S3 | `tools/mutants.py` `verdict`, `heavy.sh` | FAILED의 원인을 가리지 않는다. 창 행의 `_spin` 시간 초과도 `AssertionError`(`tests/ui/test_blocked_reason_ui.py:39`)라 목표 글 단언 실패와 같은 FAILED로 세진다. 또 변이 단계 뒤 작업 tree가 후보와 같은지 다시 보지 않고 회귀 묶음으로 넘어간다 | `--tb=line`의 실패 위치를 node별로 `results.json`에 남긴다. 위치가 `tests/ui/test_ui_stale_warning_ui.py`·`tests/unit/test_stale_resolution.py`의 단언 줄이 아니면 INVALID로 둔다. `heavy.sh` 1단계 뒤 4파일 `cmp`를 다시 한다 |
| S3-3 | S3 | `impl-post.md`(봉인 계약 §2.3의 START_RETRY_ACK_RESOLVED "보장 사실" 칸 보완) | "장치 종료 확인도 끝났습니다"의 근거를 계약은 "resume 성공 + `ack_pending is False`"로 적는다. 그러나 resume 뒤의 관문은 `_begin_run`(`desktop.py:150`)이 무조건 지운 값이라 증거가 아니다(봉인 O-1이 "늘 참"으로 적은 칸). 글이 참인 이유는 경로다: AP 뒤 상태는 RECORDING이다. RECORDING에서 나가는 성공(pause·suspend·stop)은 모두 `_close_sources` 성공을 거치고, RECORDING에서의 resume은 `RESUME_REQUIRES_PAUSED` → OPF로 꼬리표를 바꾼다. 그래서 (AP, resume) 해결 전에는 늘 정지 확인 성공이 있다. 이 불변식은 관문이 아니라 경로가 지키므로, 뒤에 RECORDING → resume 성공 길이 생기면 글이 거짓이 된다 | 코드 변경 0. 구현 기록에 위 경로 근거와 "이 칸의 관문은 증거가 아님"을 한 문단 적는다. 그런 길을 여는 단위가 이 글을 다시 보게 하는 문장도 함께 적는다 |

## 4. 관찰

- **O-1 CRLF 사본:** `run_single.py crlf`가 `.json`·`.txt`를 모두 CRLF로 바꾼다. `.gitattributes`의 `-text` 파일(`tests/fixtures/g09_*`·`packaging/notices/**`)도 바뀌어 autocrlf checkout과 다르다. 이 단위의 7모듈은 그 파일을 읽지 않으므로 결과는 같다. 다른 묶음에 다시 쓰려면 `-text` 경로를 빼야 한다.
- **O-2 제품 동작(범위 밖):** PAUSED에서 직접 `DesktopRecorder.pause()`를 부르면 `PAUSE_REQUIRES_RECORDING` 거부가 except로 가서 `_ack_pending = True`가 된다(`desktop.py:403-405`). 그 뒤 `_ack_settled`는 다음 성공까지 거짓이다. UI의 `pause_resume`은 PAUSED에서 pause를 고르지 않아 닿지 않는다(PR-01이 확인). 기록만 한다.

## 5. 운영

- 쓰기는 `build/ui-stale-warning/review-p8-impl-r1/`(report, `runs/` 셋, `tools/usw_check.py`)와 scratch뿐이다.
- 작성자 scratch는 읽기만 했다.
- 실행은 단일 모듈 셋이고, 각 시작 전에 커밋 여유를 확인했다(7.80~7.93 GB).
- 0인 것: 변이 실행, 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, build/ 재귀 검색
- 미추적 보류 4건은 그대로다.

## 검토: `build/ui-stale-warning/review-p8-impl-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1, 관찰 1

**UI-STALE-WARNING 구현 r2 재확인(rcy-claude-p8, root 판정 r456, 설계 검토자).**

- **대상:** `impl/r2/report.md` `53518620`(hash 대조함), `candidate/`·`impl-post.md`·`tools/`·`runs/`·`writer-r5-files.txt`
- **판정:** `decisions-r5.json` `b824e8e8`
- **작성자:** rcy-claude-pb
- 실행 0(판독과 hash 대조만). 자기 최종 승인 아님.

## 1. r1 S3 셋

| r1 지적 | r2 | 판단 |
|---|---|---|
| S3-1 기준 tree 기록 | `impl-post.md` 머리를 "WRITER r5 후보 21파일 전체"로 고쳤다. `writer-r5-files.txt`(21줄, `bc7f8b58`)가 붙었다. **검토자가 21줄 hash를 `build/def-writer-throughput/impl/r5/candidate`와 대조했고 21/21 일치**한다 | 닫힘 |
| S3-2 실행기 | 아래 셋 모두 있다 | 닫힘(S3-1 새로) |
| S3-3 AP→resume 근거 | `impl-post.md` §5가 경로 근거를 적는다: AP 뒤 RECORDING, 나가는 성공은 모두 `_close_sources` 정지 확인, RECORDING에서 resume은 OPF로 꼬리표 교체. "관문은 증거가 아님"과 "RECORDING→resume 성공 길을 여는 단위는 다시 볼 것"도 적었다. 코드 변경 0 | 닫힘 |

- **S3-2의 세 부분:**
  - **실패 위치 판정:**
    - `--tb=short --junitxml`의 마지막 `file:line: in func` frame과 message의 예외 이름으로 판정한다.
    - 목표 실패는 두 시험 모듈의 `test_*` 함수 안 `assert` 줄(ast)에서 난 `AssertionError`뿐이다. 그 밖의 실패는 INVALID이고 위치가 함께 남는다.
    - `results.json`에 node별 위치가 기록된다(`tools/mutants.py:63-138` 판독).
  - **4파일 `cmp`:** 변이 단계 앞뒤로 비교한다(`heavy.sh` `same_as_candidate start`·`after-mutants`, 다르면 `exit 2`).
  - **확인 기록:** 합성 8가지가 모두 맞다(`runs/validate-synthetic.out`). 실제 BASE 1회에서 SW8 실패 13은 TARGET(시험 본문 줄), PR 4는 OTHER(`_after_media_preserved` 전제 단언)다(`runs/validate-real.out`). PR 행은 어떤 변이 기대에도 없다.

## 2. 그 밖 확인

- **후보 바이트:** r1과 다른 후보는 사례 문서 하나(`1dc3cb1b`)다. 나머지 5파일은 r1과 바이트가 같다(`cmp`, sha 앞 16 일치).
- **사례 문서:** 봉인 contract·case-space bytes를 각각 정확히 한 번 담고, `impl-post.md` r2로 끝난다(재확인).
- **O-1(CRLF 사본):** 고쳐졌다. `run_single.py crlf`가 `.gitattributes`의 `-text` 패턴(`fnmatch`)에 맞는 파일의 바이트를 그대로 둔다.
- **`make_candidate.py`:** r1 대비 docstring 한 줄만 다르다.

## 3. 지적

| ID | 심각도 | 자리 | 요지 | 고침 |
|---|---|---|---|---|
| S3-1 | S3 | `heavy.sh` `no_leftover`, `run_single.py procs` | **남은 프로세스 확인이 남은 pytest를 볼 수 없다.**<br>• `procs`는 명령줄에 표지 문자열(여기선 WORK tree 경로)이 든 python 프로세스만 센다.<br>• 그런데 변이·suite pytest의 명령줄에는 WORK 경로가 없다. `cwd=tree`(명령줄 밖), 상대 경로 `tests/...` node, `--basetemp=<OUT>/…`, `--junitxml=<OUT>/…`뿐이다(`mutants.py:50-56`, `run_single.py:86`·`_pytest`).<br>• 그래서 단계 뒤 남은 pytest가 있어도 0으로 나온다.<br>• 판정 r453 규칙("단계마다 남은 python 프로세스 확인")이 실제로는 비어 있다. 지금까지의 "0"(보고 §2)은 이 표지로 잰 값이다 | 표지를 `OUT`(=`runs/heavy`)으로 바꾼다. 모든 변이·suite pytest의 `--basetemp`·`--junitxml`이 그 아래다. 아니면 WORK와 OUT 둘 다로 센다. 합성 확인 한 줄로 고정한다: 표지 경로를 `--basetemp`에만 가진 잠자는 python 하나 → `procs`가 1 |

## 4. 관찰

- **O-1 목표 실패의 범위:** 목표 줄은 `test_*` 함수 본문의 모든 `assert`다. 본문 안의 전제 단언(예: SW8-02의 첫 `assert warning(r) == MP_FAILED`)도 목표로 센다.
  - 지금의 13 변이 × 기대 집합에서는 전제 단언이 먼저 깨지는 조합이 없다. 판독 근거:
    - 실패 글을 바꾸는 변이는 UM-09 하나이고, 그 기대는 SW8-12(단언 하나)뿐이다.
    - 다른 변이는 해결 글·관문만 바꿔 각 행의 전제 단언(실패 글)이 그대로다.
  - 따라서 결과에는 영향이 없다. 뒤에 변이나 행이 늘면 다시 볼 자리로 적어 둔다.

## 5. 운영

- 쓰기는 `build/ui-stale-warning/review-p8-impl-r2/report.md`뿐이다.
- 0인 것: pytest·변이 실행, 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, build/ 재귀 검색
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/code-map.md`

**UI-STALE-WARNING 코드 지도(rcy-claude-pb, root 배정 r431). 구현 봉인 `seal/seal.txt`(2026-12-26T20:23:15Z)과 짝이다. 코드 0.**

- **기준:**
  - `ui/main.py`·`app/desktop.py`·`app/power.py`·UI 시험은 사슬 맨 위 `c95dab89`다. WRITER r5는 이 파일들을 바꾸지 않는다.
  - `app/status.py`·`app/recording.py`는 DEF-WRITER-THROUGHPUT r5 후보(`build/def-writer-throughput/impl/r5/candidate/`, 읽기만)다. WRITER가 먼저 공개되기 때문이다.
- 줄 번호는 `tools/check_map.py`의 고정 문자열 56개로 확인했다(misses 0).
- **WRITER 공개 뒤:** `python tools/check_map.py --writer <공개 commit>`으로 다시 확인한다. 어긋나면 이 지도를 그 commit 줄로 고친 뒤 코드를 쓴다.

# UI-STALE-WARNING 코드 지도

## 1. `src/recoryn/app/status.py`(WRITER r5 줄)

| 줄 | 지금 | 바꿀 것(봉인 계약 §2.3·§2.4) |
|---|---|---|
| `:14-21` | `_FAILURE_TEXTS`(R 두 code의 글) | 그대로 |
| `:22` | `RETRY_CODES = frozenset(_FAILURE_TEXTS)` | **그대로.** 이 집합은 `_FAILURE_TEXTS`의 키에서 만들어진다. 그래서 시작 실패 두 글을 이 표에 넣으면 곧 `RETRY_CODES`가 바뀐다(변이 UM-08의 결함 모양). 새 글은 따로 둔다 |
| `:22` 뒤 | — | `_START_FAILURE_TEXTS = {MP: …, AP: …}`(계약 §2.4 글 둘, code 끝 괄호) |
| `:23-26` | `PAUSE_RESOLVED`·`STOP_RESOLVED`·`PAUSE_STOP_RESOLVED`·`CLOSE_RESOLVED` | 그 뒤에 해결 상수 넷: `START_RETRY_RESOLVED`, `START_RETRY_ACK_RESOLVED`, `START_FAILURE_STOP_RESOLVED`, `START_FAILURE_PAUSE_RESOLVED`(계약 §2.3 글 그대로) |
| `:29-34` | `failure_text`: `_FAILURE_TEXTS.get(code)` → 없으면 일반 글 | `_FAILURE_TEXTS` → `_START_FAILURE_TEXTS` → 일반 글 순서. 조회 한 줄 |
| `:137`, `:165-175` | WRITER의 `writer_load_lines` 호출·정의 | 건드리지 않음(겹침 0) |

## 2. `src/recoryn/ui/main.py`(`c95dab89` 줄)

| 줄 | 지금 | 바꿀 것 |
|---|---|---|
| `:62-69` | `from recoryn.app.status import (CLOSE_RESOLVED, PAUSE_RESOLVED, PAUSE_STOP_RESOLVED, RETRY_CODES, STOP_RESOLVED, failure_text)` | 해결 상수 넷을 정렬 순서로 더함 |
| `:94-101` | `WarningTag(kind, action, code, text, seq)` | 그대로. 결정 함수의 입력 |
| `:104-116` | `_PAUSE_ACTIONS`, `_W5_ACTIONS`, `_resolution`(W3) | 그대로 |
| `:116` 뒤, `:120` `_DELETION_CODES` 앞 | — | 모듈 수준 `_stale_resolution(start, action, w2_clean, ack_settled) -> str \| None`과 시작 실패 code 상수 둘(MP·AP). 결과 표는 봉인 계약 §2.1이다. 관문은 AP ∧ `w2_clean` ∧ action ∈ {pause, suspend, resume, stop}일 때만 부른다. 조건 (b) start.action은 두지 않는다 |
| `:1635-1652` `_supersede` | `:1641` seq 다르면 return, `:1643-1647` W3, `:1648-1652` W4a | 앞머리를 계약 §2.1 연결로: `clean = seq 같음` → `_stale_resolution(start, action, clean, self._ack_settled)` → 글이 있으면 `_set_warning(text, "result", action)` 후 return → `if not clean: return` → W3·W4a 그대로. docstring에 W8 한 줄 |
| `:1628-1633` `_ack_settled` | W3 사실 관문(읽기 예외 → False) | 그대로. 결정 함수에 callable로 넘김 |
| `:648-659` `success` | `:653` `_supersede(start, action)` | 그대로 |
| `:661-674` `failure` | `:671` `_announce(failure_text(code), "failure", action, code)`, `:673` `_drain_power()` | 그대로(실패 글은 `status.failure_text`가 바꿈) |

**읽기만 하는 근거 자리(창 행의 구성):**

| 자리 | 줄 |
|---|---|
| `_power_event`: 절전 알림 쓰기 → drain | `:588-613`(알림 `:605`, drain `:613`) |
| `_drain_power` → `operation(power.suspend, …, action="suspend")` | `:615-625` |
| `_recording_live`의 `capture_progress` 읽기(주입 밖) | `:686-704`(`:697`) |
| `_update_controls`: 녹음 시작 단추는 `idle`(= `_recording_live() is False`)일 때만 | `:706-716`(`:709`) |
| `start_recording` → `action="start"` | `:750-786`(`:786`) |
| `pause_resume` → `action="resume"`/`"pause"`, 대체 읽기(주입 밖) | `:788-812`(`:795`, `:811`) |
| `stop_recording` → `action="stop"` | `:814-830`(`:830`) |
| `_show_capture_status`의 읽기(주입 밖) | `:1894-`(`:1897`) |

## 3. 제품 근거(읽기만)

| 파일 | 자리 |
|---|---|
| `app/desktop.py`(`c95dab89`) | `_begin_run` `:144-151`(ack 지움 `:150`), `start`의 `RECORDING_ALREADY_ACTIVE` `:187`, `_open_sources` AP `:353`·MP `:354`, `_close_sources` `CAPTURE_ACK_PENDING` `:368`, pause 성공 ack 지움 `:409`, stop 성공 ack 지움 `:443` |
| `app/power.py`(`c95dab89`) | `suspend`: RECORDING이면 `pause(reason="SUSPEND")` `:28` |
| `app/recording.py`(WRITER r5) | `pause` `:1715`, `PAUSE_REQUIRES_RECORDING` `:1728`, `resume` `:1736`, `RESUME_REQUIRES_PAUSED` `:1738`(`c95dab89`에서는 `:1504`·`:1517`·`:1525`·`:1527`) |

## 4. 시험 자리

**새 파일:**

| 파일 | 내용 |
|---|---|
| `tests/unit/test_stale_resolution.py` | 결정 함수 정의역 360 전수(손 literal 해결 16칸, 관문 호출 수 16칸 1회·344칸 0회), U-K1, SW8-C-01(`RETRY_CODES` 손 literal)·C-02(시작 실패 표 키). `recoryn.ui.main` import는 선례가 있다(`tests/unit/test_gf14_sync_root.py`). PySide6은 `requirements-desktop.txt`로 설치된다 |
| `tests/ui/test_ui_stale_warning_ui.py` | 실제 창 20행 + probe PR-01~04 |
| `docs/testing/ui-stale-warning-cases.md` | 봉인 사례 문서(`seal/contract.md`·`seal/case-space.md` 기반) |

**본뜰 기존 도우미(`c95dab89`):**

| 쓰임 | 자리 |
|---|---|
| 실제 창 + 실제 `DesktopRecorder` + 가짜 장치 source(시작 실패 → MP·AP) | `tests/ui/test_capture_start_ui.py`: `Source` `:115`(시작 예외 `:130`), 실제 창 시험 `:521` |
| 작업을 붙들고 놓기(SW8-09·19 구성) | `tests/ui/test_pause_retry_ui.py`: `rig` `:84`, `pause_and_hold` `:123`, `release_and_settle` `:129` |
| 붙듦 → 절전 알림 → 놓음 모양 | `tests/ui/test_ui_status_wording_ui.py` SW-F-01 `:181` |
| 호출자 한정 사실 주입(`_ack_settled`만) | 같은 파일 SW-F-03 `:167-178`(`:172` `sys._getframe(1).f_code.co_name == "_ack_settled"`) |

**덧붙일 기존 문서:** `docs/testing/ui-status-wording-cases.md`(243줄) 끝에 SW-W3-06 합성 경로 한 줄. 문장은 봉인 계약 §3에 고정돼 있다.

## 5. 겹침(구현 때 다시 확인)

| 단위 | 파일 | 자리 | 영향 |
|---|---|---|---|
| DEF-WRITER-THROUGHPUT r5 | `app/status.py` | `:137`, `:165-175` | 이 지도의 기준. WRITER 공개 뒤 그 commit 위에서 구현한다 |
| G-P09a a-2b1(진행 중) | `ui/main.py` | `from recoryn.maintenance import …` 한 줄(`from recoryn.domain` 다음, `c95dab89` `:70` 뒤), `run()` 근처 블록(`:2067`대) | UI-STALE의 status import 블록(`:62-69`)과 사이에 바뀌지 않는 줄 둘(`:69` `)`, `:70`). 3-way 충돌 0 예상. 공개 순서에 따라 뒤 단위가 병합한다 |
| 그 밖 진행 후보 | — | — | `build/*/impl/r*/candidate`에서 `ui/main.py`·`app/status.py`를 가진 것은 위 둘과 이미 공개된 GF-14·UI-STATUS-WORDING뿐이다 |

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/report.md`

READY — UI-STALE-WARNING 구현 준비(rcy-claude-pb, root 배정 r431, 판정 `build/ui-stale-warning/decisions-r4.json`). 구현 봉인과 코드 지도만 했다. 코드 0, 시험 실행 0. 구현은 DEF-WRITER-THROUGHPUT 공개 뒤 root가 알린다. 코드 검토는 p8. 자기 최종 승인 아님.

# UI-STALE-WARNING 구현 준비 보고

## 산출(`build/ui-stale-warning/impl/`)

| 파일 | 내용 |
|---|---|
| `seal/contract.md` `fd4aadd8` | r3 계약(`6dd592e0`) + S3-2 문장 둘 고침 + 봉인 표시 |
| `seal/case-space.md` `fce144aa` | r3 경우의 수(`d78f56a1`) + S3-1 창 행 셋 + S3-2 문장 고침·더함 + O-1 한 줄 + 봉인 표시 |
| `seal/changes.md` `1bb7f768` | 고친 일곱 곳의 옛·새 문자열 |
| `seal/seal.txt` | sha256 셋과 `sealed_at 2026-12-26T20:23:15Z`(코드 전), 코드 지도 기준 |
| `code-map.md` | 바꿀 자리·근거 자리·시험 자리·겹침, 기준 `c95dab89` + WRITER r5 후보 |
| `tools/make_seal.py` | r3 hash를 고정하고, 옛 문자열마다 정확히 한 번 나오는지 단언한 뒤 봉인본을 만든다 |
| `tools/check_map.py` | 코드 지도 고정 문자열 56개 확인(지금 misses 0). WRITER 공개 뒤 `--writer <commit>`으로 다시 확인 |

## 판정 r4(p8 r3 S3 2·관찰 1) 반영

- **S3-1 (가) SW8-19:** 구성 순서를 고정했다.
  1. resume 작업을 붙든 채 절전 알림을 보낸다.
  2. 놓으면 AP 실패가 알림 위에 쓴다.
  3. 그 실패의 drain이 suspend를 시작하고 성공한다(SW-F-01 모양).
  - AP 실패 뒤에 알림을 보내면 이 칸에 닿지 않는다는 이유도 행에 적었다.
- **S3-1 (나) SW8-09:** 관측을 둘로 했다.
  - ① resume 성공 직후(drain된 suspend를 붙든 채): 절전 알림 글
  - ② 가라앉은 뒤: `""`(W4a), indicator `Ⅱ 절전 일시정지 · 재개는 사용자 동작이 필요합니다`
  - UM-11에서 ②가 해결 글로 남는 이유를 적었다.
- **S3-1 (다) 사실 주입:** `_ack_settled` 호출자로 한정했다(SW-F-03 `:172` 모양).
  - 다른 읽기 셋(`:697`·`:795`·`:1897`)은 사실대로 둔다.
  - SW8-20은 pause 성공 한 번에만 주입한다.
- **S3-2 (가):** "suspend False 성공이 관문을 거짓으로"를 "관문 읽기 주입 하나뿐"으로 고쳤다(계약 §2.1, 경우의 수 §1).
  - "suspend는 중간 성공이 될 수 없음, 짝 집합 영향 0, NAT 72·INJ 86 그대로" 한 줄을 더했다.
- **S3-2 (나):** start OPF 3짝의 근거를 "OPF 원인 모름 → 6상태 보수 포함"으로 고쳤다. UI 녹음 시작 단추는 `_recording_live() is False`일 때만 켜진다(`ui/main.py:709`).
- **O-1:** D 축은 함수 수준 축이다. 제품에서 구별되는 칸은 180이고, 정의역 360 전수라 덮음 손실이 없다. 한 줄로 적었다.
- r3의 그 밖 bytes는 그대로다. 셈(|Ω_fn| 360, |F| 344, 해결 16, 창 20행, probe 4, 변이 13)도 바뀌지 않는다.

## 코드 지도 요지

- **`app/status.py`(WRITER r5 줄):**
  - `RETRY_CODES = frozenset(_FAILURE_TEXTS)`(`:22`)라 시작 실패 글은 별도 표 `_START_FAILURE_TEXTS`로 둔다(같은 표에 넣으면 UM-08 결함).
  - 해결 상수 넷은 `:26` 뒤, `failure_text`(`:29-34`)는 조회 한 줄을 더한다.
  - WRITER 자리(`:137`, `:165-175`)는 건드리지 않는다.
- **`ui/main.py`(`c95dab89` 줄):**
  - status import(`:62-69`)
  - `_stale_resolution`은 `_resolution`(`:108-116`) 뒤 모듈 수준
  - `_supersede`(`:1635-1652`) 앞머리를 계약 §2.1 연결로 바꾼다.
- **겹침:**
  - G-P09a a-2b1 후보가 `ui/main.py`에 import 한 줄(`:70` 뒤)과 `run()` 블록을 더한다.
  - UI-STALE의 import 블록과는 바뀌지 않는 줄 둘을 사이에 두어 3-way 충돌 0을 예상한다.

## 운영

- **판독:** 판정 r4, p8 r3 보고, r3 초안, `git --no-optional-locks show c95dab89:`(`ui/main.py`·`desktop.py`·`power.py`·`recording.py`·`status.py`·UI 시험 셋·`ui-status-wording-cases.md`·`requirements-dev.txt`), WRITER r5 후보(`status.py`·`recording.py`·`rebase-note.md`), a-2b1 후보 `ui/main.py`(차이만)
- **실행:** `tools/make_seal.py` 한 번, `tools/check_map.py` 두 번(첫 실행 misses 2 → 줄 번호 고침 → 0). pytest 0
- **쓰기:** `build/ui-stale-warning/impl/`뿐이다. 판독용 임시 사본은 지웠다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r1/addendum-r446.md`

# UI-STALE-WARNING 구현 r1 추록 r446(rcy-claude-pb)

이 추록은 root 판정 r446에 따른 것이다. `report.md` §4-1의 "슬롯 전에 고칠 것"을 고쳤다. 후보 6파일(`candidate/`, `candidate.diff`)은 그대로다.

## 1. 변이 정의(`tools/make_mutants.py` → `mutants/UM-*.json`)

- `expect`는 봉인 경우의 수 §5 "죽일 행"을 빠짐없이 담는다.
- 각 JSON의 `sealed_rows`에 봉인 글을 어떻게 읽어 node 집합으로 옮겼는지 적었다.
- 서로 다른 node는 90개이고, 변이별 합은 130이다.

| 변이 | 기대 node | 봉인 행을 node로 옮긴 방식 |
|---|---|---|
| UM-01 | 24 | 단위 해결 16칸 + SW8-01~06·19·20 |
| UM-02 | 10 | (AP, pause·suspend·resume·stop, 참, 거짓) 8칸 + SW8-07·08 |
| UM-03 | 16 | "C 거짓의 해결 상 칸" = 해결 16칸의 `w2_clean`을 거짓으로 바꾼 16칸 |
| UM-04 | 21 | "OPF 칸" = OPF 가운데 MP처럼 해결되면 결과가 바뀌는 20칸(앞 action 5 × resume·stop × 관문 2, `w2_clean` 참) + SW8-11 |
| UM-05 | 7 | (AP, pause·suspend, 참, 참) 4칸 + SW8-04·06·19 |
| UM-06 | 8 | "단위" = resume 해결 6칸(MP 4, AP 2) + SW8-01·20 |
| UM-07 | 8 | stop 해결 6칸 + SW8-03·05 |
| UM-08 | 1 | SW8-C-01 |
| UM-09 | 1 | SW8-12 |
| UM-10 | 24 | "관문 호출 수 단언" = MP 칸 가운데 `w2_clean`이 참인 24칸(관문 0회여야 함) |
| UM-11 | 1 | SW8-09 |
| UM-12 | 6 | (AP, pause·suspend, 참, 참) 4칸 + SW8-06·19 |
| UM-13 | 3 | (AP, suspend, 참, 참) 2칸 + SW8-19 |

- **UM-01 변이 자리를 옮겼다(검토 요청):**
  - 예전에는 `_supersede`의 호출을 `text = None`으로 바꿨다. 그러면 단위 시험은 함수를 직접 부르므로 봉인 행 "단위 해결 16칸"이 잡을 수 없다.
  - 그래서 함수 첫 문장을 `return None`으로 바꾸는 "W8 없음"으로 옮겼다. 단위 16칸과 창 8행이 모두 닿는다.
- **UM-03·04·06·10 해석(검토 요청):** 봉인 글이 칸 수를 적지 않은 넷은 표처럼 읽었다. 변이가 결과를 바꾸는 칸 전체다.
- 모든 고정 문자열이 후보 파일에서 정확히 한 번 나온다(생성 때 단언).

## 2. 실행기(`tools/mutants.py`)

- `-rA` 요약 줄(PASSED·FAILED·ERROR <node>)로 판정한다.
  - **KILLED:** 기대 집합 전체가 FAILED이고, error가 없고, 보고된 node 집합이 기대 집합과 같다.
  - **PARTIAL:** 기대 node 하나라도 통과한다. 살아남은 node를 적고, KILLED가 아니다.
  - **SURVIVED:** 기대 node 전체가 통과한다.
  - **INVALID:** error, 빠진 node·남는 node, exit 0·1이 아닌 값
- 판정 함수는 합성 로그 7가지(KILLED·PARTIAL·SURVIVED·error·빠짐·exit 4·남음)로 확인했다. 모두 맞았다.
- basetemp는 mutant마다 지운다. 로그 경로는 절대 경로로 바꾼다.
- **collect-only 확인:** 고치지 않은 작업 tree(= 후보, 4파일 바이트 같음)에서 기대 node 90개가 모두 수집됐다. 시작 때 커밋 여유는 4.65 GB였다(`runs/mutants-check.log`).

## 3. 슬롯 큐(root에게)

- **명령:** `bash build/ui-stale-warning/impl/r1/tools/heavy.sh <scratch>/usw/work`
  - **작업 tree:** `c95dab89` + WRITER r5 후보 + r1 후보, LF. 4파일이 후보와 다르면 시작하지 않는다.
- **순서(한 번에 pytest 하나, 시작마다 커밋 여유 3 GB 이상까지 기다림):**
  1. 변이 13개(각 기대 집합만): 단위 node는 짧고, 창 node는 많아야 9개다.
  2. 여러 모듈 회귀를 pytest 하나로 돌린다(새 2개 + 이웃 5개, LF). 모듈 하나씩 합한 시간은 약 60초다.
  3. 같은 회귀를 CRLF 사본에서 돌린다.
- **산출:** `runs/heavy/`(`mutants/results.json`, 변이별 로그, `suite-lf.log`, `suite-crlf.log`)
- `run_single.py`에 `suite` 모드를 더했다. HEAVY 슬롯 전용이고, 여러 모듈을 pytest 하나로 돌린다.

## 4. 남은 것

- HEAVY 슬롯
- WRITER 공개 뒤 재기준(`impl/tools/check_map.py --writer <commit>`)
- p8 코드 검토(G-P09b 범위 r2 뒤)

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r1/report.md`

REVIEW_READY(HEAVY 대기) — UI-STALE-WARNING 구현 r1(rcy-claude-pb, root 배정 r438·r440, 판정 `build/ui-stale-warning/decisions-r4.json`). 기준 tree는 사슬 `c95dab89` + DEF-WRITER-THROUGHPUT r5 후보(읽기만)이고, 봉인(`impl/seal/seal.txt`)대로 구현했다. 단일 모듈 LF·CRLF는 통과했다. 변이 13과 여러 모듈 회귀는 HEAVY 슬롯 차례다. WRITER 공개 뒤 그 위로 다시 맞춘다. 코드 검토는 p8. 자기 최종 승인 아님.

# UI-STALE-WARNING 구현 r1 보고

## 0. 산출(`build/ui-stale-warning/impl/r1/`)

| 파일 | 내용 |
|---|---|
| `candidate/`(6파일), `candidate.diff` | 기준 tree(`c95dab89` + WRITER r5) 대비 |
| `impl-post.md` | 구현 기록(사례 문서 끝에 그대로 붙음): 구현에서 정한 것, 행 ↔ node 대응, 실행 |
| `tools/make_candidate.py` | 사례 문서 조립(봉인 계약·경우의 수 hash 고정 + 구현 기록), 복사, diff |
| `tools/run_single.py` | 단일 모듈 실행기(시작마다 커밋 여유, 로그 첫 줄) + CRLF 사본 |
| `tools/make_mutants.py`, `mutants/UM-01..13.json`, `tools/mutants.py` | 변이 정의(고정 문자열 1회 단언)와 슬롯용 실행기. 지금은 `check`만 돌렸다 |
| `runs/` | 실행 로그(아래 §3) |
| `wip/` | r439 때 보존한 진행본. 이 후보가 대신한다 |

**후보 6파일:**

| 파일 | sha256(앞 16) |
|---|---|
| `src/recoryn/app/status.py` | `9c6d4cf17fc0087e` |
| `src/recoryn/ui/main.py` | `690b626c8cfbeba2` |
| `tests/unit/test_stale_resolution.py`(새) | `241a75c33c68b25f` |
| `tests/ui/test_ui_stale_warning_ui.py`(새) | `76961f4ed0c5aab8` |
| `docs/testing/ui-stale-warning-cases.md`(새) | `1ded30a66b470b1c` |
| `docs/testing/ui-status-wording-cases.md` | `c3a11824841909b8` |

## 1. 구현 요지(봉인 대로)

- **`status.py`:**
  - 시작 실패 두 글은 `_START_FAILURE_TEXTS`에 둔다. `RETRY_CODES`는 `_FAILURE_TEXTS`에서만 만들어져 그대로다.
  - 해결 상수 넷을 더했다.
  - `failure_text`는 `_FAILURE_TEXTS` → `_START_FAILURE_TEXTS` → 일반 글 순서로 찾는다.
- **`ui/main.py`:**
  - 모듈 함수 `_stale_resolution(start, action, w2_clean, ack_settled)`와 표 둘(MP: resume·stop, AP: pause·suspend·resume·stop)을 더했다.
  - 관문은 AP이고 표에 있는 action일 때만 읽는다.
  - `_supersede` 앞머리는 계약 §2.1 연결 그대로다. W3·W4a는 바뀌지 않았다.
- **UI-STATUS-WORDING 사례 문서:** 끝에 봉인 계약 §3의 고정 문장 한 줄을 붙였다.
- **창 시험 rig:**
  - 실제 창, Library, `DesktopRecorder`를 쓰고 장치 source만 생성 순번으로 실패를 정한다.
  - MP·AP·`CAPTURE_ACK_PENDING`은 제품의 감싸기에서 나온다. AP는 두 트랙에서 "먼저 시작된 source 정지 실패"로 만든다.
  - 사실 주입은 `_ack_settled` 호출자로 한정한다(SW8-07·08·20).
  - 붙듦은 `window.power.resume`·`suspend`를 감싸서 한다(SW8-09·19).
  - 세부는 `impl-post.md` §2에 있다.
- **probe PR-01~04:** 모두 기대대로다(제외 4짝은 도달 불가, F 추록 없음).

## 2. 검토 요청(구현 판단)

- **SW8-11·14(OPF):** `RecordingService.resume`이 한 번 제품 예외 `RecordingError("RESUME_REQUIRES_PAUSED")`를 내게 했다. UI에서 그 상태를 자연스럽게 만들 길이 없어 서비스 층에서 주입했다.
- **SW8-18(start OPF):** 장치 probe의 `RuntimeError`(안전 code 아님)로 만든다.
- **SW8-10의 library 작업:** `window.operation(lambda: None, action="library")`다(결과 글 없는 작업).
- **PR-01·02의 직접 `DesktopRecorder.pause()`:** 별도 rig에서 한다. 그 호출이 남기는 ack 대기는 창 닫기의 `stop()`이 지운다(`DesktopRecorder.close` 판독).

## 3. 실행(단일 모듈 하나씩, 시작마다 커밋 여유 확인; 로그 `runs/`)

| 실행 | tree | 시작 때 여유 | 결과 |
|---|---|---|---|
| `test_stale_resolution` | LF | 6.36 GB | 364 passed(r439 이전 실행, 로그는 콘솔에만 남음) |
| `test_ui_stale_warning_ui` | LF | 5.11 GB | 24 passed(`runs/ui-lf-1.log`) |
| 새 창 모듈 on **BASE**(제품 변경 없음) | LF | 5.14 GB | **17 failed, 7 passed**(`runs/base-ui-lf.log`): 실패는 모두 글 차이, 통과 7은 동작이 같아야 하는 행 |
| `test_ui_status_wording_ui` | LF | 5.28 GB | 36 passed |
| `test_pause_retry_ui` | LF | 5.08 GB | 8 passed |
| `test_capture_start_ui` | LF | 5.26 GB | 493 passed |
| `test_gsp01c_warning_slot_ui` | LF | 5.26 GB | 70 passed |
| `test_desktop_ui` | LF | 5.34 GB | 16 passed |
| `test_stale_resolution` | CRLF | 5.17 GB | 364 passed |
| `test_ui_stale_warning_ui` | CRLF | 5.23 GB | 24 passed |
| 변이 기대 node 17개 collect-only | LF | 5.44 GB | 17 collected(`runs/mutants-check.log`) |

- **정적:** 바뀐 넷 ruff check·`ruff format --check` 통과, `mypy src/recoryn`(strict) 94 소스 문제 0
- **코드 지도:** `impl/tools/check_map.py` 고정 문자열 56곳이 여전히 맞다(기준 tree).

## 4. 남은 것

1. **HEAVY 슬롯:** `tools/mutants.py run <tree> <out>`(UM-01~13, 기대 node 실패 = KILLED, 그 밖 non-zero = INVALID)과 여러 모듈 회귀(위 다섯 + 새 둘, LF·CRLF)
   - **슬롯 전에 고칠 것(자기 발견, r441로 중단):** `mutants/UM-*.json`의 기대 node는 봉인 §5 "죽일 행"의 일부뿐이다(예: UM-01은 단위 16칸 + SW8-01~06·19·20인데 3 node만 담음). `mutants.py`도 pytest exit 1만 보므로, 기대 node 하나만 실패해도 KILLED가 된다. 기대 node를 봉인 행 집합 전체로 넓히고, 실패한 node 집합이 기대 집합을 모두 덮을 때만 KILLED로 판정하게 고친 뒤 슬롯에 넣는다.
2. WRITER 공개 뒤 `impl/tools/check_map.py --writer <commit>`으로 재확인하고 그 위로 다시 맞춘다.
3. p8 코드 검토

## 5. 운영

- **쓰기:** `build/ui-stale-warning/impl/r1/`과 scratch(정리, 기준·작업 tree만 남김)뿐이다.
- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, 변이 실행, `build/` 재귀 검색
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r2/addendum-r461.md`

# UI-STALE-WARNING 구현 r2 추록 r461(rcy-claude-pb, 판정 r6 S3-1)

이 추록은 판정 `build/ui-stale-warning/decisions-r6.json` `721257a8` S3-1과 p8 재확인 `review-p8-impl-r2/report.md` `762d2ea4`에 따른 것이다. 후보 6파일·`candidate.diff`·`report.md`는 그대로다. 바뀐 것은 HEAVY 도구뿐이다.

## 1. 결함

- r2 `run_single.py procs <작업 tree>`는 명령줄에 작업 tree 경로가 든 python만 셌다.
- 그런데 실행기가 띄우는 pytest는 cwd가 작업 tree이고 node 이름이 상대 경로라, 명령줄에 tree 경로가 없다.
- 그래서 늘 0을 냈다. r2 보고 §2의 "각 단계 뒤 내 python 프로세스 0"은 근거가 아니다.

## 2. 고침(`tools/`)

| 파일 | 바뀜 |
|---|---|
| `own_procs.py`(새) | p9 `own_procs.py` 꼴이다. python 명령줄에 다음 셋 가운데 하나가 있으면 센다. 자기 자신은 뺀다 |
| | ① 표지 `rcy-pb-usw-` |
| | ② `ui-stale-warning/impl/r<N>/runs/` 경로 |
| | ③ runner 경로 `ui-stale-warning/impl/r<N>/tools/(mutants\|run_single).py` |
| | `--probe`는 표지마다 더미 python을 띄워 모두 잡는지, 멈춘 뒤 0인지 확인한다 |
| `mutants.py` | 변이 pytest의 basetemp 이름을 `rcy-pb-usw-bt-<변이>`로 바꿨다. 명령줄에 표지가 실린다 |
| `run_single.py` | `suite` pytest의 basetemp 이름을 `rcy-pb-usw-bt-<로그>`로 바꿨다 |
| `heavy.sh` | 시작 때 `own_procs.py --probe`를 돌리고, 더미를 놓치면 `HEAVY-STOPPED`(exit 3)다. 각 단계 앞뒤 `no_leftover`는 `own_procs.py`이고, 0이 아니면 `HEAVY-STOPPED`(exit 3)다 |

## 3. 증명(`runs/own-procs-probe.txt`)

- **더미 셋**(basetemp 표지, runs 경로, runner 경로): `probe caught: {'basetemp': True, 'runs': True, 'runner': True}`, 멈춘 뒤 0
- **실제 실행:** `run_single.py suite`로 창 모듈 하나를 띄웠다(가벼운 단일 모듈, 시작 6.57 GB, 24 passed).
  - 도는 동안 4개를 잡았다. runner 둘과 pytest 둘이고, venv launcher가 호출마다 자식 하나를 더 띄운다. pytest 명령줄에 `--basetemp=…rcy-pb-usw-bt-suite`가 있다.
  - 끝난 뒤 0이다.

## 4. 같은 결함의 다른 자리

- 내 WRITER r6·TRG r2 재확인(`review-pb-r6`·`review-pb-r2`)도 같은 꼴의 확인("scratchpad\wrr6"·"…\trg2" 표지)을 썼다. 그 "0"도 근거가 아니다.
- 그 실행들은 모두 blocking `subprocess.run`이었다. 그래서 구조상 남을 수는 없었다.
- 그 실행들의 실제 표지(로그·basetemp 경로 `review-pb-r6`·`review-pb-r2`·`tmp-l*`·`tmp-t*`, `r17.py`)로 다시 셌다. 더미를 잡는 것을 먼저 확인했고(`dummy caught: True`), 지금 살아 있는 것은 0이다. 기록은 각 검토 폴더의 `procs-recheck.txt`다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r2/report.md`

REVIEW_READY(HEAVY 대기) — UI-STALE-WARNING 구현 r2(rcy-claude-pb, root 판정 r453, `build/ui-stale-warning/decisions-r5.json`). p8 구현 검토(`review-p8-impl-r1/report.md` `ef5ff09a`, ACCEPTABLE S3 3)의 S3 셋을 반영했다. 제품·시험 코드는 r1과 같고, 사례 문서와 변이 실행기만 바뀌었다. 재확인은 p8. 자기 최종 승인 아님.

# UI-STALE-WARNING 구현 r2 보고

## 0. 산출(`build/ui-stale-warning/impl/r2/`)

| 파일 | 내용 |
|---|---|
| `candidate/`(6파일), `candidate.diff` | 기준 tree(`c95dab89` + WRITER r5 후보 21파일) 대비 |
| `impl-post.md` | 구현 기록 r2. 사례 문서 끝에 붙는다 |
| `writer-r5-files.txt` | 기준 tree에 얹은 WRITER r5 후보 21파일과 각 sha256. 파일 hash는 `bc7f8b584602039b`이고, 작성자 기준 tree와 21/21 같다 |
| `tools/mutants.py` | 변이 실행기 r2. 정의는 `impl/r1/mutants/` 그대로 |
| `tools/heavy.sh`, `tools/run_single.py` | 슬롯 명령과 실행기 |
| `tools/make_candidate.py` | r1과 같고 docstring 한 줄만 다르다 |
| `tools/validate_runner.py`, `runs/` | 실행기 판정 확인과 그 로그 |

- r1과 다른 후보 파일은 `docs/testing/ui-stale-warning-cases.md` 하나다(`1ded30a6…` → **`1dc3cb1b23c74cdb`**). 나머지 5파일은 r1과 바이트가 같다(`status.py` `9c6d4cf1`, `main.py` `690b626c`, 단위 `241a75c3`, 창 `76961f4e`, UI-STATUS-WORDING 문서 `c3a11824`).

## 1. 반영

- **S3-1(기준 tree 기록):**
  - 구현 기록 머리를 "WRITER r5 후보 21파일 전체"로 고쳤다. 목록 파일과 그 hash를 붙였고, 두 파일만 얹으면 깨지는 이유도 적었다.
  - r1의 `report.md`·`wip/WIP.txt`는 고치지 않았다. 이 r2 기록이 대신한다.
- **S3-2(실행기):**
  - **실패 위치로 판정한다.** pytest를 `--tb=short --junitxml`로 돌린다. junit 실패 본문의 마지막 `file:line: in func`가 실패 위치이고, 예외 종류는 `message`에서 읽는다.
    - "목표 실패"는 두 시험 모듈의 `test_*` 함수 본문 `assert` 줄(ast로 셈: 창 39줄, 단위 9줄)에서 난 `AssertionError`뿐이다.
    - `_spin` 시간 초과(`test_blocked_reason_ui.py:39`), `Hold` 대기, 도우미의 전제 단언(`arm_ap`·`recording_now`·`_after_media_preserved`)은 목표 실패가 아니다.
    - 목표가 아닌 실패가 하나라도 있으면 INVALID이고, 위치를 함께 남긴다.
    - node마다 위치(file·line·func·exception)를 `results.json`에 기록한다.
  - **변이 단계 앞뒤로 4파일을 `cmp`한다.** `heavy.sh`가 변이 단계 앞과 뒤에 작업 tree의 4파일을 후보와 비교한다. 다르면 파일과 첫 차이 위치를 `stages.txt`에 적고 멈춘다.
  - **단계마다 남은 python 프로세스를 확인한다**(r453 규칙). `run_single.py procs <작업 tree>`가 0개여야 한다.
- **S3-3(근거 문단):** 구현 기록 §5를 새로 썼다. 코드 변경은 0이다.
  - (AP, resume) 해결 글의 근거는 관문 값이 아니다(resume 뒤 `_begin_run`이 지운 값). 그 전에 반드시 지나는 pause·suspend·stop의 `_close_sources` 정지 확인 경로가 근거다.
  - RECORDING에서 resume을 바로 하면 OPF로 꼬리표가 바뀌므로 이 칸에 닿지 않는다.
  - RECORDING → resume 성공 길을 여는 단위는 이 글을 다시 봐야 한다는 문장도 적었다.
- **관찰 O-1:** CRLF 사본이 `.gitattributes`의 `-text` 경로 바이트를 그대로 둔다(r2 `run_single.py crlf`).
- **관찰 O-2:** 범위 밖이라 기록만 한다.

## 2. 실행기 확인(슬롯 밖, 가벼운 실행만)

| 확인 | 결과 |
|---|---|
| 합성 junit 8가지(`runs/validate-synthetic.out`) | 모두 맞음: KILLED, PARTIAL, SURVIVED, INVALID 다섯(`_spin` 시간 초과, 도우미 assert, assert 아닌 줄, `Failed` 예외, node 빠짐) |
| 실제 1회: BASE + 새 창 모듈, 단일 모듈(시작 9.20 GB, `runs/validate-real.out`) | 17 failed 가운데 목표 실패 13(SW8 행, 시험 본문 assert), OTHER 4(PR-01~04, 공용 도우미 `_after_media_preserved` 439행의 전제 단언). PR 행은 어떤 변이의 기대에도 없다 |
| 기대 node collect-only(r2 실행기, 작업 tree, 시작 9.18 GB) | 서로 다른 90 node 모두 수집 |
| 판독: BASE에서 통과해 위치를 못 본 기대 창 행 SW8-09·11 | 갈리는 단언이 모두 시험 함수 본문에 있다(SW8-09 ①, SW8-11 끝) |
| 각 단계 뒤 내 python 프로세스 | 0 |

## 3. 슬롯 큐(root에게)

- **명령:** `bash build/ui-stale-warning/impl/r2/tools/heavy.sh <scratch>/usw/work`
  - **작업 tree:** `c95dab89` + WRITER r5 21파일 + 후보, LF. 4파일이 후보와 같아야 시작한다.
- **순서:**
  1. 4파일 `cmp`와 프로세스 확인
  2. 변이 13개(봉인 행 전체, 목표 위치 판정)
  3. 4파일 `cmp` 다시
  4. 여러 모듈 회귀를 pytest 하나로(새 2개 + 이웃 5개, LF)
  5. 같은 회귀를 CRLF 사본에서
- pytest는 한 번에 하나다. 시작마다 커밋 여유가 3 GB 이상일 때까지 기다리고, 단계마다 프로세스 0을 확인한다.
- **산출:** `impl/r2/runs/heavy/`(`stages.txt`, `mutants/results.json`과 변이별 log·xml, `suite-lf.log`·`suite-crlf.log`)

## 4. 남은 것

- HEAVY 슬롯(root 알림 뒤)
- WRITER 공개 뒤 재기준. 그 공개 바이트 위로 맞추고, 그때 `writer-r5-files.txt` 기록도 공개본으로 바꾼다.
- p8 재확인

## 5. 운영

- **쓰기:** `build/ui-stale-warning/impl/r2/`와 scratch뿐이다. BASE tree에 시험 파일 둘을 잠시 얹었다가 지웠다.
- **0인 것:** 변이 실행, 여러 모듈 실행, 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, `build/` 재귀 검색
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r2/heavy/note.md`

**UI-STALE-WARNING r2 HEAVY 실행 전 기록(rcy-claude-pb, HEAVY 슬롯 `heavy-slot.json` `6f8f8e13`, root 알림 r585 = `decision-heavy-procs-r1.json` `e11d3e1b`, 실행 전 봉인).** 자기 최종 승인 아님.

# UI-STALE r2 HEAVY 실행 전 기록

## 1. 무엇을 돌리나

- r2 보고 §3의 묶음이다. 순서는 다음과 같다.
  1. 4파일 `cmp`와 잔류 확인
  2. 변이 UM-01~13(목표 위치 판정)
  3. 4파일 `cmp` 다시
  4. 7모듈 회귀 LF(pytest 하나)
  5. 같은 회귀 CRLF 사본
- **작업 tree:** `git -c core.autocrlf=false archive c95dab89` + WRITER r5 후보 21파일 + UI-STALE r2 후보 6파일
  - WRITER r5 21파일은 `writer-r5-files.txt`(목록 hash `bc7f8b58`)의 sha256을 하나씩 단언한다.
  - 후보는 r2 `candidate/`다.
  - 자리는 `heavy/scratch/usw/work`이고, 만드는 도구는 `heavy/tools/make_work.py`다.
  - CRLF 사본은 `heavy/scratch/usw/heavy-crlf`(heavy.sh가 끝에 지움)다.

## 2. r585에 따른 실행기 변경(원본 `tools/heavy.sh` `9b491f38`은 그대로 둔다)

- **`heavy/heavy-hp.sh`:** `tools/heavy.sh`의 사본이고 다른 점은 하나다. `no_leftover` 단계 가드가 옛 `own_procs.py`(r469 검토 `own_procs 0` 판정)에 더해 `heavy_procs.py check --owner pB`도 부른다(판정 heavy-procs r1).
  - check는 자기와 조상을 빼고 센다. 그래서 파이프 형제가 함께 돌지 않게 명령 치환으로 혼자 부르고, 출력은 그 뒤에 `stages.txt`에 붙인다.
  - check 종료가 0이 아니면 `HEAVY-STOPPED`이고 exit 3이다.
- **묶음 전체:** `heavy_procs.py run --owner pB --label usw-r2 -- bash heavy/heavy-hp.sh <work>`로 감싼다. 래퍼 종료 4면 잔류가 있었던 것이고, 그 묶음의 잔류 증거는 무효다.
- **메모리:** runner의 pytest 시작 대기는 commit 여유 3 GB 이상이다(r2 그대로). 시작 전에 RAM 6 GB 이상, commit 3 GB 이상을 내가 따로 확인한다(L34).

## 3. 결과 읽기

| 대상 | 읽는 법 |
|---|---|
| 변이 | `runs/heavy/mutants/results.json`이다. KILLED는 목표 node 모두가 시험 본문 `assert`에서 난 AssertionError일 때뿐이다. 나머지는 PARTIAL·SURVIVED·INVALID다 |
| 회귀 | `suite-lf.log`·`suite-crlf.log`의 passed 수 |
| 잔류 | 래퍼 끝 줄(LEFTOVER 수, 종료 코드)과 단계마다의 `heavy_procs pB 0` |

- 기대와 다르면 고치기 전에 `heavy/post-*.md`에 먼저 적는다.

## 구현·HEAVY 보고: `build/ui-stale-warning/impl/r2/heavy/report.md`

HEAVY 끝 — UI-STALE-WARNING r2(rcy-claude-pb, HEAVY 슬롯, root 알림 r585)

- **실행 전 기록:** `note.md` `a3c52186`, 2026-12-27T04:35:00Z 봉인
- **사후 기록:** `post-1.md` `69d85c0b`, 04:38:40Z 봉인. 다시 판정 전이다.
- 자기 최종 승인 아님.

# UI-STALE r2 HEAVY 보고

## 1. 묶음

- **명령:** `heavy_procs.py run --owner pB --label usw-r2 -- bash heavy/heavy-hp.sh heavy/scratch/usw/work`
- **시각:** 2026-12-27T04:35:05Z~04:37:28Z
- **래퍼:** 종료 0, `leftovers=0`(`run.log`)
- **작업 tree:** `git -c core.autocrlf=false archive c95dab89` + WRITER r5 21파일(목록 `bc7f8b58` sha256 단언) + r2 후보 6파일. 덧붙인 파일 CR 0이다(`work-tree.txt`).
- **`heavy-hp.sh` `d06eb4ca`:** `tools/heavy.sh`(`9b491f38`)와 다른 점은 단계 가드에 `heavy_procs.py check --owner pB`를 더한 것뿐이다(`tools/make_hp.py`가 정확 치환).

## 2. 결과(`runs/heavy/`)

| 단계 | 결과 |
|---|---|
| probe(옛 `own_procs.py`) | 더미 셋을 다 잡고, 멈춘 뒤 0 |
| 4파일 `cmp`(시작, 변이 뒤) | 둘 다 후보와 같음 |
| 단계 가드 5곳(start, mutants, before-suite-lf, suite-lf, suite-crlf) | `own_procs 0`, `heavy_procs pB 0`(열린 job 1 = 이 묶음. job 밖 부모 없는 python 3은 다른 세션 것이라 세지 않음) |
| 변이 13 | **KILLED 12 + UM-10 INVALID → 다시 판정 KILLED**(아래 §3) |
| 회귀 7모듈 LF(pytest 하나) | **1011 passed**(31.78 s, 시작 commit 8.77 GB) |
| 같은 회귀 CRLF 사본 | **1011 passed**(31.96 s, 시작 8.94 GB, `-text` 파일 35개는 bytes 그대로) |

- **변이별(expected = failed):** UM-01 24, 02 10, 03 16, 04 21, 05 7, 06 8, 07 8, 08 1, 09 1, 10 24, 11 1, 12 6, 13 3

## 3. UM-10(`post-1.md`)

- **실행기 판정:** INVALID(`results.json`은 그대로 둔다). 24개 실패가 모두 `non_target`으로 셈해졌다.
- **실제:** 24개 모두 `test_stale_resolution.py:82: in test_w8_cell`에서 실패했다. 그 줄은 시험 본문의 `assert len(calls) == …`이고, 실패 본문은 `E   assert 1 == 0`이다.
- **원인:** 실행기는 예외 종류를 `message`의 콜론 앞부분으로 읽는다. pytest가 이 실패의 `message`에서 `AssertionError: ` 앞머리를 떼어 종류가 `assert 1 == 0`으로 읽혔다.
- **다시 판정(`tools/rejudge.py`, 실행 0, 같은 `UM-10.xml`):** 봉인 규칙 그대로이고, `assert `로 시작하는 message만 AssertionError로 읽는다. 결과는 **24/24 목표 실패, KILLED**(`runs/heavy/mutants/rejudge-UM-10.json`)다.
- **영향:** 이 판독 차이는 INVALID 쪽으로만 작용한다. 그래서 다른 12개 KILLED는 바뀌지 않는다.
- **root 결정 요청:** 다시 판정을 받을지, 아니면 실행기를 고쳐 UM-10을 다시 돌릴지. 실행기 고침은 다음 판(WRITER 공개 뒤 재기준)에 넣기를 권한다.

## 4. 운영

- **L34:** 한 번에 pytest 하나였다. 시작 전 RAM 18.35 GB, commit 9.28 GB였고, runner가 pytest마다 commit 3 GB 이상을 확인했다.
- **쓰기:** `impl/r2/heavy/`와 `impl/r2/runs/heavy/`다. 작업 tree와 CRLF 사본은 `heavy/scratch/`에 두었고 끝에 지웠다.
- **0인 것:** Git 쓰기, 자동 메모리 쓰기, 하위 에이전트, `build/` 재귀 검색

## 사후 관찰: `build/ui-stale-warning/impl/r1/impl-post.md`

# UI-STALE-WARNING 구현 기록 r1(rcy-claude-pb, root 배정 r438·r440)

- **기준 tree:** 사슬 `c95dab891e1719fa1a756f595a9a862891f2c7a6` + DEF-WRITER-THROUGHPUT r5 후보(`build/def-writer-throughput/impl/r5/candidate`, 읽기만, scratch에 얹음; `status.py` `0420d572`, `recording.py` `eac92b39`)
- WRITER가 먼저 공개되고, 이 후보는 그 위로 다시 맞춘다(코드 지도 `tools/check_map.py --writer <commit>`).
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

- 정적: 바뀐 넷 ruff check·`ruff format --check` 통과, `mypy src/recoryn`(strict) 94 소스 문제 0
- **HEAVY 차례에 남은 것:**
  - 변이 UM-01~13(봉인 §5)
  - 여러 모듈 회귀 묶음(위 다섯 + 새 둘, LF·CRLF)
  - WRITER 공개 뒤 재기준

## 사후 관찰: `build/ui-stale-warning/impl/r2/impl-post.md`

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

## 사후 관찰: `build/ui-stale-warning/impl/r2/heavy/post-1.md`

**UI-STALE r2 HEAVY 사후 기록 1(rcy-claude-pb, 다시 판정 전 봉인).** 자기 최종 승인 아님.

# P-1: UM-10 INVALID는 실행기의 예외 종류 판독 탓

## 관찰

- 묶음은 끝났다(`run.log`: `heavy_procs run pB usw-r2 rc=0 leftovers=0`).
- 결과:
  - 변이 KILLED 12, **UM-10 INVALID**
  - 회귀 LF·CRLF 모두 1011 passed
  - 단계 가드는 모두 `heavy_procs pB 0`
- **UM-10 판정 내용(`runs/heavy/mutants/results.json`):** expected 24, failed 24, missing 0, extra 0, error·skip 0이다. 그런데 24개 모두 `non_target`이다.
  - 24개 위치가 모두 같다: `tests\unit\test_stale_resolution.py:82: in test_w8_cell`
  - 그 줄은 `assert len(calls) == (1 if cell in GATE_READ else 0)`이다. 시험 함수 본문의 `assert`이고, 실행기의 ast 셈에도 든 줄이다.
  - junit `failure` 본문의 마지막 줄은 `E   assert 1 == 0`이다.
- **원인:** `tools/mutants.py` `read_junit`은 예외 종류를 `message.split(":", 1)[0]`으로 읽는다.
  - UM-10의 `message`는 `assert 1 == 0\n +  where 1 = len([1])`이다. pytest가 재작성된 assert의 실패를 줄여 쓰면서 `AssertionError: ` 앞머리를 뗀 꼴이다.
  - 그래서 종류가 `assert 1 == 0`이 되어 `AssertionError`와 다르고, 목표 실패에서 빠졌다.
  - UM-09 등 다른 변이의 메시지는 `AssertionError: assert …` 꼴이라 맞게 읽혔다.
- **영향:** 이 판독 차이는 INVALID를 더 많이 만드는 쪽으로만 작용한다(목표 아님으로 셈). 그래서 이미 KILLED인 12개 판정은 바뀌지 않는다.

## 다시 판정(실행 0, 같은 `UM-10.xml`로)

- `heavy/tools/rejudge.py`가 판정 규칙(목표 node 모두가 시험 본문 `assert` 줄에서 난 AssertionError)을 그대로 쓴다. 예외 종류 판독 하나만 바꾼다.
  - `message`가 `assert `로 시작하면 AssertionError로 본다(pytest의 앞머리 뗀 꼴).
  - 그 밖은 지금처럼 콜론 앞부분이다.
- 위치는 junit 마지막 frame이고, 목표 줄은 작업 tree 시험 파일의 ast `assert` 줄이다. 둘 다 실행기와 같다.
- 결과는 `runs/heavy/mutants/rejudge-UM-10.json`이다. 원래 `results.json`은 그대로 둔다.
- **제안:** 실행기 다음 판(재기준 때)에서 `read_junit`의 예외 종류 판독을 이 규칙으로 고친다. 이번 HEAVY는 다시 돌리지 않는다. root가 정한다.
