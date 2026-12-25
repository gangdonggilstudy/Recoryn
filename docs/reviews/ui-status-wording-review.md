# UI-STATUS-WORDING 검토 기록

- 단위: 데스크톱 상태·경고 칸의 문구와 해소 규칙. 뒤 작업이 성공해도 남던 앞 경고(UI-STALE-WARNING), 재시도형 실패 문구, 닫기 거절·복귀 안내의 해소를 정했다. 작성 rcy-claude-pb, 공개 root rcy-claude04.
- 고침: 경고마다 꼬리표(kind, action, code, seq)를 두고 W0~W6 규칙으로 대체·해결·해소한다. 재시도형 code(WRITER_ACK_PENDING, CAPTURE_ACK_PENDING)는 code별 문구를 쓰고, 실제 확인 대기가 끝났을 때만(사실 gate) 해결 문구로 바꾼다. drain이 끼면 W5 후보를 넘긴다. 손실을 숨기는 문구("유실 없음", "보존됨")는 새로 쓰지 않는다. CLI 출력은 바뀌지 않는다.
- 시험: 새 UI 모듈 36행, 기존 UI 시험 네 파일의 문구·기대 갱신, 사례 문서 셋 갱신. HEAVY(작성자): tests/ui 전체 4478 passed LF·CRLF, test_desktop_independent 통과, 변이 21/21 KILLED(UW-11은 동치 표시).
- 검토: 설계 r1(pA)~r4(root 하위 검토자), 구현 코드 검토 r1 ACCEPTABLE S3 2 → r2 ACCEPTABLE S3 0. 검토자 실행: 93ea258b + 후보 새 모듈 36 passed, test_pause_retry_ui 8 passed.
- 부모: `13d92aad`. `93ea258b`와 부모 사이 commit(64af9192, 15ccbc20, 1269917e, 13d92aad)은 이 경로들을 바꾸지 않는다.
- 미검증: Windows 실장비 화면, 접근성 도구 읽기. 이 정확 tree의 전체 suite와 Python 3.11 실행은 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/ui-status-wording/decisions-r1.json` `716303b0b93d8f34`
  - `build/ui-status-wording/decisions-r2.json` `c7f7579f49dce08b`
  - `build/ui-status-wording/decisions-r3.json` `c9556d9a6d4c3a23`
  - `build/ui-status-wording/decisions-r4.json` `a4b3b712ff3f86d6`
  - `build/ui-status-wording/decisions-r5.json` `e787042e8c207cdb`
  - `build/ui-status-wording/decisions-r6.json` `8a10e063cbe96031`
  - `build/ui-status-wording/impl/report.md` `7a55e27995edaa4e`
  - `build/ui-status-wording/impl/r2/report.md` `7fcce87c78fd04c2`
  - `build/ui-status-wording/impl/r2/sha256.txt` `1d14d4fec3b72cf3`
  - `build/ui-status-wording/impl/seal/seal.json` `b4128e0274cbb595`
  - 공개 `docs/testing/desktop-pause-ack-cases.md` `603e8a6e428bb8d1`
  - 공개 `docs/testing/gs-p01b-safe-reads-cases.md` `c6ad5c1443feb47d`
  - 공개 `docs/testing/gs-p01c-warning-slot-cases.md` `5b3001876eb60032`
  - 공개 `docs/testing/ui-status-wording-cases.md` `eae039f425740f82`
  - 공개 `src/recoryn/app/status.py` `15346a29e815d656`
  - 공개 `src/recoryn/ui/main.py` `27bd1865a000d62f`
  - 공개 `tests/ui/test_capture_start_ui.py` `16ccad72f75e7903`
  - 공개 `tests/ui/test_gsp01b_safe_reads_ui.py` `28e0cc50089fcd4e`
  - 공개 `tests/ui/test_gsp01c_warning_slot_ui.py` `f6c340dd044e6eb3`
  - 공개 `tests/ui/test_pause_retry_ui.py` `f3b66bc7919cbf40`
  - 공개 `tests/ui/test_ui_status_wording_ui.py` `42c8cd4d1a8f50ec`

## 설계 검토 r1(rcy-claude-pa, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — S0 0 · S1 1 · S2 3 · S3 5

UI-STATUS-WORDING 설계 v1의 비작성자 검토 r1이다.
- 검토자: rcy-claude-pa(root 배정 r312). 작성자: pB
- 대상: `build/ui-status-wording/design.md` `1092fa4a693bb3af`
- 근거: main `204a880f` 판독, PAUSE-ACK 구현 r2 후보·GS-P11b r5 후보 대조
- 실행 0. 판독과 읽기 git(`--no-optional-locks`)만 썼다. 최종 승인은 root가 한다.

# UI-STATUS-WORDING 설계 검토 r1

## 0. 요지

- **판독은 대체로 맞다.**
  - §2.1의 warning 쓰기 자리와 줄 번호가 main과 일치한다.
  - 정지 재시도가 한 operation 안에서 끝난다는 판독(`desktop.py` stop 고리)도 맞다.
  - 그래서 낡은 경고는 operation 사이에서만 생긴다. "정지 실패 → 정지 성공"의 세 칸 값도 맞다.
- **문구는 고쳐야 한다.**
  - 권고 실패 문구 "받은 오디오는 버리지 않았습니다"는 큐 포화 유실이 있으면 거짓이다(S1).
  - `ack_pending` 새 상태 줄은 `ack_pending`이 켜지는 경로 전부에서 참이어야 하는데 그렇지 않다(S2-1).
- **대체 규칙 W3도 고쳐야 한다.**
  - 범위가 너무 넓다(S2-2). 다른 동작·다른 code의 성공이 "해결됐습니다"가 된다.
  - 평가 시점이 정해지지 않았다(S2-3). 결과로 전달되는 실패가 자기 operation에 "해결"될 수 있다.

## 1. 지적

### S1-1 "받은 오디오는 버리지 않았습니다"는 유실이 있으면 거짓이다(손실을 숨김)

- **사실:**
  - 앱은 큐가 차면 받은 블록을 버린다. `recording.py:1091-1100`의 `accepted=False` 경로에서 `dropped_frames`가 늘고 `QUEUE_DROP` 간격이 생긴다.
  - 그러면 tick이 alert "오디오 저장 큐 포화로 유실된 프레임이 있습니다. …"를 쓴다(`ui/main.py:1702-1705`).
  - `WRITER_ACK_PENDING`은 writer·sealer가 늦을 때 난다(`recording.py:1272-1281`). 큐 포화도 writer가 늦을 때 난다. 두 사건은 같은 원인에서 함께 나기 쉽다.
  - 세션 앞쪽의 유실 하나만 있어도 "받은 오디오는 버리지 않았습니다"는 거짓이다.
- **화면 모순:**
  - alert가 표시 중이면 `_announce`는 결과 칸에만 쓴다(`:1424-1429`).
  - 그래서 결과 칸에는 "받은 오디오는 버리지 않았습니다"가, warning에는 "유실된 프레임이 있습니다"가 동시에 보인다.
- **기준 위반:** 설계 자신의 원칙("보장한 것만 말한다")과 제품 불변식(손실을 시험 없이 보장하지 않음)에 어긋난다.
- **고칠 것:** 주장을 이 실패에 한정하거나 뺀다.
  - **예 1:** "종료 확인이 늦어지고 있습니다 · 이 지연으로 지운 오디오는 없습니다 · 잠시 뒤 다시 시도하세요."
    - 종료 확인 대기 중에는 수락이 이미 닫혀 새 유실이 생기지 않는다. 그래서 이 한정은 참이다.
  - **예 2:** 주장 없이 "종료 확인이 늦어지고 있습니다 · 잠시 뒤 다시 시도하세요 · 큐 유실은 트랙 건강에 표시됩니다."
  - 경우의 수에 행 둘을 더한다.
    - 유실 누계 > 0에서 이 실패가 나고 alert 표시 중이면 결과 칸·warning에 모순 문구 0
    - 같은 조건에서 alert가 없는 시점

### S2-1 `ack_pending`의 뜻 판독이 불완전하다. 새 상태 줄이 모든 경로에서 참이 아니다

- **사실:** `DesktopRecorder._ack_pending`은 writer 지연 때만 켜지지 않는다(main `app/desktop.py`).

  | 줄 | 켜지는 경우 |
  |---|---|
  | `:301` | 시작 실패 정리 |
  | `:316` | `_close_sources` 실패 = `CAPTURE_ACK_PENDING`, 장치가 멈추지 않음 |
  | `:344` | `recording.pause`·health 기록의 모든 예외 |
  | `:390` | `recording.stop`의 모든 예외(포기 포함) |

  - 꺼지는 곳은 다음 성공(`:298`·`:348`·`:396`)과 `_begin_run`(`:99`)뿐이다.
- **결과:**
  - GS-P01c 시험의 F2·K2·K3 행은 바로 `CAPTURE_ACK_PENDING`이다(`tests/ui/test_gsp01c_warning_slot_ui.py:67`, `:917`, `:954`).
  - 권고안대로면 장치가 멈추지 않은 상황에 "받은 오디오 저장 확인 중"이 나온다. 바로 옆에는 그대로 남는 "작업 실패: CAPTURE_ACK_PENDING · 보존된 원본과 복구 정보를 확인하세요."가 놓인다.
  - "확인 중"은 진행 중인 확인을 뜻한다. 그러나 다음 사용자 시도 전까지 아무것도 다시 확인하지 않는다. writer가 뒤에서 끝나도 상태 줄은 그대로다(`_ack_pending`은 계속 켜진 채 남는다).
- **고칠 것:**
  - §2.2에 켜는 자리 넷과 끄는 자리를 적는다.
  - 문구는 그 모든 경로에서 참인 것으로 고른다. 예: "종료 확인 대기 · 다시 시도해 확인 필요", "종료 확인 대기 · 정지 또는 일시정지를 다시 누르세요"
  - 행을 더한다: `CAPTURE_ACK_PENDING`(F2), 시작 실패 정리, 그 밖 예외 각 1

### S2-2 W3의 범위가 넓다. 다른 동작·다른 code의 성공이 "해결됐습니다"가 된다

- **(a) code:** W3는 모든 `(failure, capture)`를 대체한다.
  - 문구가 실제로 손실 위험을 알리는 code가 있다. 예: `DEVICE_STOP_FAILED`, `FORMAT_CHANGED`, `CAPTURE_START_FAILED_MEDIA_PRESERVED`, `OPERATION_FAILED_MEDIA_PRESERVED`
  - 이런 실패의 "보존된 원본과 복구 정보를 확인하세요"는 뒤 성공 뒤에도 유효하다. 중단 구간이 남을 수 있다.
  - "해결됐습니다"는 그것을 숨긴다.
- **(b) capture scope:** 시작·일시정지·재개·정지를 한 scope로 묶는다.
  - 정지 실패 → 재개 성공이면 정지는 해결되지 않았다. 녹음이 다시 시작됐다.
  - 일시정지 실패 → 정지 성공은 같은 시도가 아니다.
  - "다음 시도"라는 말과 맞지 않는다.
- **(c) library scope:** 내보내기·삭제·복구·확정·장치 목록은 서로 관계없다. 예: 삭제 실패 → 내보내기 성공 = "해결"
  - 게다가 이 성공들은 거의 모두 자기 결과를 announce한다(`:662`, `:1126`, `:1192`, `:1218`, `:1271`, `:1531`). 그래서 W3가 실제로 남기는 효과가 거의 없고 위험만 남는다.
- **고칠 것:** 해결 대체를 다음으로 좁힌다.
  - **code:** 재시도형 code(`WRITER_ACK_PENDING`, 결정에 따라 `CAPTURE_ACK_PENDING`)
  - **동작:** 같은 동작의 성공
    - pause → pause(사용자 또는 SUSPEND)
    - stop → stop
    - 닫기 → 닫기
    - pause 실패 → stop 성공을 해결로 볼지는 결정 항목으로 둔다.
  - library scope는 W3에서 뺀다. "삭제 대기 재시도"처럼 같은 대상의 같은 동작만 따로 정할 수 있다.
  - 실패 쪽은 `(kind, action, code)`를 저장한다.

### S2-3 W3·W4 평가 시점과 `_announce` 자리의 kind가 정해지지 않았다

- **사실 1:** library의 실패·거부·보류는 operation **성공** 콜백(`done`) 안에서 announce된다.
  - 삭제 실패 `:1255`(GD-09a α-M: worker가 예외를 결과로 돌려줌)
  - 거부 `:1040`
  - 삭제 대기 `:1283`·`:1458`
  - 복구 경고 `:1126`
  - 확정 보류 `:1192`
- **사실 2:** STARTED는 `done` 안에서 warning을 직접 쓴다. 이것은 C-O5의 I2 명시 예외다(`:695`).
- **결과:** §5는 "`operation()` success의 W3·W4"라고만 적었다.
  - **`done` 뒤에 평가하면:** 방금 쓴 삭제 실패가 자기 operation의 성공으로 "해결"된다. 시작 실패 → 시작 성공에서는 STARTED 문구가 해결 문구로 덮여 I2 예외가 깨진다.
  - **`done` 앞에 평가하면:** `done`이 쓴 것이 이긴다.
- **고칠 것:**
  - operation 시작 때 warning의 `(kind, action, code)`를 잡아 두고, W3·W4는 그 값으로 `done` **앞**에 적용한다. `done`이 쓴 문구가 이긴다.
  - `_announce` 13자리와 직접 쓰기 7자리에 kind를 표로 매긴다. 실패 문구 `:587`·`:1255`는 failure, 거부·보류는 result 또는 별도 kind로 둔다.
  - 행을 더한다: 삭제 실패(성공 안 실패) 1, 시작 실패 → 시작 성공의 최종 warning(STARTED 문구) 1
  - 변이를 더한다: "W3를 `done` 뒤에", "실패를 result로 태깅"

### S3-1 경우의 수 축 C와 분모

- **C의 정의가 겹친다.** "alert 표시 중"은 A = alert와 같은 뜻이다(`warning.text() == _alert_text`). 그래서 A×C 140칸에 불가능한 칸이 섞인다.
- **실제로 나뉘는 것:** alert 출처가 살아 있느냐다. 살아 있으면 tick마다 다시 쓰인다(C-O9).
  - 출처: health 사건, `storage_failed`, 유실 누계 > 0
  - 그래서 실패 문구가 보이더라도 다음 tick에 덮인다.
- **고칠 것:**
  - C를 "alert 출처 살아 있음"으로 정의하고 불가능 칸을 표시한다.
  - A에 빠진 값을 넣는다: 시작 안내(`:674`), 거부·보류 결과
  - B에 빠진 사건을 넣는다:
    - 절전·복귀 알림 도착
    - STARTED
    - 성공 안 실패(S2-3)
    - 닫기 shutdown 실패. 이때는 `_closing_requested`·창 비활성이다. GS-P01c K2 경로다.
  - **oracle:** "settle 뒤 첫 관측과 다음 `_tick()` 뒤"를 모두 본다(GS-P01c C-O9 규율). alert는 tick이 다시 쓰기 때문이다.
  - **변이:** S2-2·S2-3의 셋을 더한다.
    - 다른 동작 성공으로 해결
    - 재시도형이 아닌 code 해결
    - `done` 뒤 평가

### S3-2 계약·영향 목록이 빠졌다

- **C-O1:** "모든 `operation()` 실패의 `작업 실패: {code} · 보존된 원본과 복구 정보를 확인하세요.`"를 code별 문구가 바꾼다. 그런데 §5는 C-O8 개정과 C-O10 추가만 적었다. C-O5(STARTED 직접 쓰기)와의 순서도 적는다.
- **리터럴 목록에 빠진 것:**
  - `tests/ui/test_gsp01c_warning_slot_ui.py:104` `ACK_STATUS`
  - `docs/testing/gs-p01b-safe-reads-cases.md` U4(`status.py:32·34` 리터럴을 손으로 옮김)
- **PAUSE-ACK 영향 행:**
  - §0은 "u2·u3·u6g·u7s 넷"이라 적었다. 실제로는 문구 변경까지 u2·u3(둘)·u6g·u7s·u7f다. §4의 8행과도 맞지 않는다.
  - 후보의 실패 문구 리터럴 `FAILED`·`PENDING_TEXT`는 `tests/ui/test_pause_retry_ui.py:29`·`:31`에 있다.
  - `test_capture_start_ui.py`의 해당 줄은 PAUSE-ACK 후보에서 `:353`·`:472`다(main은 `:350`·`:466`).

### S3-3 "code는 결과·로그에 남는다"는 사실이 아니다

- `_announce`는 결과 칸에도 같은 문구를 쓴다(`:1426`).
- `Task.run`은 code를 signal로만 내보내고 기록하지 않는다(`ui/tasks.py:84`). main에도 이 실패의 로그는 없다.
- 그래서 문구에서 code를 빼면 code는 화면 어디에도 남지 않는다.
- **고칠 것:** 결과 칸 또는 문구 끝에 code를 남긴다. 예: "… 다시 시도하세요. (WRITER_ACK_PENDING)" 또는 로그를 추가한다. 결정 항목으로 둔다.

### S3-4 GS-P11b와 함수 겹침이 있다

- GS-P11b r5 후보(`build/gs-p11b/r5/candidate/src/recoryn/ui/main.py`)는 다음 두 함수 안에 줄을 더한다. 이 단위도 두 함수를 바꾼다.
  - `_power_event`: main `:526` 뒤 후보 `:557-558`. `session_view.invalidate()`, `_show_page_status()`
  - `closeEvent`: 후보 `:1909`. `session_view.close()`
- 두 단위가 고치는 줄은 서로 다르고, "GS-P11b 공개 뒤" 순서도 그대로 유효하다. 다만 §0·§5의 "함수 겹침 0"은 고친다.
- GS-P11b는 warning 쓰기 자리를 더하거나 바꾸지 않는다(쓰기 20줄이 같다).

### S3-5 접근성 판독과 결정 4

- main은 이미 `a11y.qt_announce`를 직접 쓴다. `self._policy_announce = a11y.qt_announce`(`:267`, G-P16)다.
- 그래서 polite 알림은 `ANNOUNCEMENTS` 표의 kind 없이도 낼 수 있다. 결정 4의 비용 설명을 고친다.
- 덧붙일 점: 지금은 실패도 알림 이벤트가 없다. 해결만 알리면 비대칭이 생긴다. 결정 4에 "실패·해결 모두 / 둘 다 없음"을 두는 편이 낫다.

## 2. 관찰(수에 넣지 않음)

- **O-1:** §2.1의 줄 번호와 수명 판독을 main에서 하나씩 확인했다. 모두 일치한다.
  - 초기값 `:379-381`
  - alert `:1763-1765`와 tick `:1691`·`:1701`·`:1703`
  - `_announce` `:1424-1429`
  - STARTED `:695`
  - 절전 `:534`·`:536-539`
  - 닫기 거절 `:1773`
  - 시작 안내 `:674-676`
  - 미상 `:711`
  - `operation` `:554-600`
  - `status.py:28-56`
- **O-2:** 정지 재시도 판독이 맞다. 재시도 고리가 `DesktopRecorder.stop` 안이라 한 operation 안에서 끝난다. "정지 실패 → 정지 성공"의 indicator·결과 칸·warning 값도 `stop_recording.done`·`operation.success`대로다.
- **O-3:** W4의 닫기 거절 해소를 `""`로 하면, 행동이 가능해진 바로 그때 안내가 사라진다. 창은 열린 채다. "작업 확인이 끝났습니다 · 이제 닫을 수 있습니다."를 결정 항목으로 두는 편이 낫다.
- **O-4:** W4의 절전 알림 해소 조건 글("그 절전으로 시작된 capture 작업(사용자 pause 재시도 …)")은 정확하지 않다. 사용자 pause는 절전 전에 시작됐다. 정확한 조건은 "`_drain_power`의 `power.suspend` operation 성공(True·False 모두)"이다.
- **O-5:** W5에 따라 정지 성공이 복귀 안내를 지우면, "중단 구간은 복원되지 않습니다"도 함께 사라진다. 그 사실은 트랙 건강에 남으니 받아들일 만하다. 문서에 적어 둔다.
- **O-6:** §3.3의 "`setWordWrap(True)`라 배치 영향은 작다"는 warning에만 맞는다.
  - indicator(`:323-324`)는 줄바꿈이 없다.
  - 새 상태 줄(약 23자, "일시정지 요청 · " 접두 포함 약 33자)은 지금 가장 긴 indicator 문구보다 짧아 영향은 작다.
- **O-7:** `status.py:34` 장치 오류 문구를 그대로 두는 권고에 동의한다. 장치가 멈춘 뒤는 녹음되지 않으므로 "일부"가 사실에 가깝다.
- **O-8:** 번역 기반이 없다는 판독도 맞다. `src`에 `gettext`·`tr(`이 없다. 상수로 모으는 권고에 동의한다.

## 3. 결정 요청에 대한 검토 의견

| # | 의견 |
|---|---|
| 1 | C에 동의한다. 단 S2-2·S2-3대로 `(action, code)` 단위로 좁히고 평가 시점을 정한다 |
| 2 | 해결 문구에 동의한다. 범위가 좁아지면 "앞의 정지(일시정지)는 다시 시도해 완료됐습니다"처럼 동작을 밝히는 편이 낫다 |
| 3 | 그대로에 동의한다(O-7) |
| 4 | S3-5대로 비용 설명을 고친 뒤 정한다 |
| 5 | S1-1·S2-1대로 바꾼다 |
| 6 | 동의한다. C-O1 개정도 같은 승인에 넣는다(S3-2) |

## 4. 운영

- 하위 에이전트 0, 실행 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0
- 쓰기는 `build/ui-status-wording/review-pa-r1/`뿐이다. 미추적 보류 4건은 그대로다.
- 판독용 사본(`$TEMP/pa-*-204.py` 셋)은 끝에 지웠다.

## 설계 재확인 r2(root 하위 검토자, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 4

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적 ID·심각도는 반환 본문 그대로이고 서술은 요지만 옮겼다. 실행 0(판독만).

# UI-STATUS-WORDING 설계 v2 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `design-v2.md` `53f665ca`, 앞 검토 pA r1, 판정 r1 `716303b0`, 코드 main `5bf2dd2b`, GS-P11b `24bde6da`, PAUSE-ACK r2 후보.
- 닫힘: S1-1(새 문구 어디에도 유실·보존 주장 없음, 유실 누계 > 0 행 둘), S2-1(ack_pending 켬 `desktop.py:306/321/349/399`, 끔 `:303/353/405/104`, 새 상태 줄이 모든 경로에서 참), S2-2, S3-1~5. `_announce` 13 + 직접 쓰기 7 = 20 재셈 일치.
- **R2A-01(S2):** W1의 `prior`는 operation 시작 때 잡혀, busy 중에만 쓰이는 닫기 거절(`main.py:1772-1774`)이 해소되지 않는다(W4·결정 6 미동작, PAUSE-ACK u7s 재고정 주장과 모순). 단조 쓰기 번호 `seq` 도입(W2는 `seq == prior.seq`, W4는 `seq > start_seq`), 행 셋과 변이.
- R2A-02(S3): `power.suspend`가 False를 돌려줘도 W3가 해결로 센다 → 사실 gate(성공 뒤 `ack_pending is False`) 또는 SUSPEND는 True만.
- R2A-03(S3): UW-11·UW-12는 동치 변이, W2 문자열 비교의 틈 → `seq`, 죽일 행 또는 동치 표시.
- R2A-04(S3): C-O4b(`gs-p01c-warning-slot-cases.md:18`)와 `:1255` 삭제 실패 문구, GS-P11b의 `test_gsp01b_safe_reads_ui.py` 줄 이동, gs-p01c K3 리터럴 3곳, PAUSE-ACK cases 절 번호(§3.4), PAUSE-ACK 뒤 desktop.py 줄.
- R2A-05(S3): CAPTURE_ACK_PENDING "늦어지고"는 바로 실패한 경우도 포함하므로 "확인하지 못했습니다"로, stop 해결 "완료됐습니다"는 DEFERRED 정지(finalized False)에서 과장 → 종료 확인만 말하거나 분기.

## 설계 재확인 r3(같은 검토자, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·심각도는 반환 본문 그대로이고 서술은 요지만 옮겼다. 검토자는 읽기 명령 하나가 사용자 Temp 폴더에 사본을 남긴 것을 바로 지웠다고 보고했다(저장소·build 영향 없음).

# UI-STATUS-WORDING 설계 v3 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `design-v3.md` `f4e701f2`, 판정 r2 `c7f7579f`, 근거 사슬 머리 `c71281ec`·main `5bf2dd2b`, 실행 0.
- R2A-01(seq, W2 `seq == start.seq`, W4 `current.seq > start.seq`, 행 ①~④, UW-14·15)·R2A-02(사실 gate ⑤, UW-16)·R2A-03(UW-11 동치 근거, UW-12 구조 고정)·R2A-05(CAPTURE "확인하지 못했습니다", stop 해결 "종료 확인을 마쳤습니다") 닫힘. R2A-04는 설계 닫힘(`:619`·`:1382` 모두 `_failure_text`). 행 46·분모 3,360 맞음. 손실 숨김 문구 없음.

| ID | 심각도 | 요지 |
|---|---|---|
| R3A-01 | S3 | UW-18의 "삭제 실패 code는 RETRY_CODES 밖"은 거짓: 삭제 worker가 녹음 세션이면 `recorder.close()`를 불러(`:1366-1369`) `WRITER_ACK_PENDING`·`CAPTURE_ACK_PENDING`(SAFE_CODES)이 온다. 행 1(삭제 중 close가 ACK_PENDING → 재시도형 문구 손 literal)로 UW-18을 죽인다 |
| R3A-02 | S3 | (a) W4 닫기·W5가 성공 콜백에서 `current`를 보는데 같은 콜백의 `_drain_power`가 곧 새 작업(`_pending_suspend`)을 열 수 있어 "이제 닫을 수 있습니다"가 잠시 거짓 — `not self._pending_suspend` 조건(또는 drain 뒤 `not busy`일 때 평가) + 행 1. (b) R2A-02 첫 행 "바쁜 pause 실패 뒤 세션 PAUSED"는 제품 경로로 못 만든다(`recording.py:1504-1523`) — INTERRUPTED 길(`:1359`)로 만들거나 합성으로 표시, oracle 그대로 |

- 관찰: O-1 `_alert`도 seq를 올려 250 ms보다 긴 작업에서 W2는 늘 거짓(의도와 같음, 한 줄), O-2 `_announce`가 alert에 양보할 때 seq 불변을 W0에 명시, O-3 UW-12 "행동 동치, 구조 고정" 표시.

## 설계 재확인 r4(같은 검토자, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·심각도는 반환 본문 그대로이고 서술은 요지만 옮겼다. 실행 0, 임시 사본 0.

# UI-STATUS-WORDING 설계 v4 재확인(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `design-v4.md` `9549cf7e`(v3 `f4e701f2`의 변경분), 판정 r3 `c9556d9a`, 근거 `c71281ec` `ui/main.py`, main `5bf2dd2b`, PAUSE-ACK r2 후보.
- 닫힘: R3A-01(삭제 경로 행이 UW-18을 죽임), R3A-02 (a) 닫기 해소(영구 미해소 길 없음: busy는 `operation()`에서만, done 안 새 작업은 `_drain_power`뿐, drain한 SUSPEND 성공이면 그 (5)에서 풀림, 실패면 실패 문구가 덮음, drain은 `_pending_suspend`를 소비해 유한; 행과 UW-19), O-1~O-3, 행 48.

| ID | 심각도 | 요지 |
|---|---|---|
| R4A-01 | S3 | W5를 (5)로 옮겨, 사용자 정지 중 절전·복귀가 오면 drain이 끼고 정지 성공의 W5가 사라져 "재개를 직접 선택하세요"가 정지된 녹음 옆에 다음 작업까지 남는다(과경고, 손실 숨김 아님). 고침: (5)를 건너뛸 때 W5 후보(사용자 동작 종류)를 넘기고, drain 작업의 (5)에서 그 동작이 정지·시작이었거나 `power.suspend`가 False였으면 W5 적용. 행 1과 변이 1 |
| R4A-02 | S3 | R3A-02 (b)의 INTERRUPTED 길은 적힌 순서(pause 실패 → writer 실패 → INTERRUPTED → 절전)로는 SUSPEND의 `start`가 pause 실패가 아니어서 W3 후보가 안 되고 UW-16을 못 죽인다(PAUSE-ACK 재시도·tick alert도 방해). 고침: 절전을 pause 작업이 바쁠 때 보냄, `PAUSE_RETRY_WINDOW = 0`, raise 뒤 실패 콜백 전 writer 실패 주입, timer 정지, `start`가 그 실패임을 먼저 단언 — 어려우면 합성 길(가짜 suspend False + 진짜 `ack_pending` True)을 기본으로 |

## 구현 코드 검토 r1(같은 검토자, ACCEPTABLE S3 2, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 실행 tree와 TEMP는 검토 폴더 안에 두었다가 지웠다.

# UI-STATUS-WORDING 구현 비작성자 코드 검토 r1(설계 v2~v4 재확인자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `impl/` report `7a55e279`, 봉인 `seal/ui-status-wording-cases.md` `bfc098c4`, `seal.json` `b4128e02`, 후보 11파일(LF), 변이 19, `rows.json` `30ed3179`. 기준 사슬 머리 `93ea258b`. 판정 r1~r4.
- **봉인 선행:** 봉인 14:38:13Z, 제품 편집 14:39:58Z 이후, 새 시험 14:44:28Z. 후보 cases 문서 = 봉인 bytes. 판정 r4(R4A-01: §1.2 W5 넘김·SW-W5-04·UW-20, R4A-02: SW-F-01 합성 길) 반영.
- **제품:** `app/status.py` +26 −1(글자가 봉인 §1.3과 같음, `capture_status` 호출자는 UI뿐이라 CLI 불변). `ui/main.py` +140 −24: `WarningTag`·`_set_warning`(남은 `setText`는 그 안 하나), kind·action 표, W1 순서, `_supersede`(W2·W3·W4a), `_after_drain`(W4b·W5·넘김), `_ack_settled`, `:619`·`:1382` `failure_text` — 봉인과 맞음. `operation` 첫 인자 `action` → `work`는 안전(main.py 13곳·시험 모두 위치 인자, `ai_bridge`·`content`의 operation은 `DesktopAI.operation`, 재정의·monkeypatch 0). 바뀐 문구는 의도한 것뿐, 손실 숨김 주장 0.
- **시험:** 새 33행은 봉인 §3.1과 1:1, 손 literal, 합성 행 표시. 기존 시험은 봉인 §3.2 자리만 바뀜. `desktop_independent`의 `"ACK_PENDING" in warning`은 계속 성립.
- **변이:** 19개가 봉인 §5와 같음, UW-11 동치 이유 성립(판독, 실행 안 함).
- **겹침:** a-2a·def-history-clock-step 후보와 파일 겹침 0.
- **실행(93ea258b LF + 후보, 출처·TEMP 단언):** 새 모듈 33 passed(3.84 s, commit 8.30 GB), `test_pause_retry_ui.py` 8 passed(4.21 s, 7.90 GB).

| ID | 심각도 | 요지 |
|---|---|---|
| R5-01 | S3 | R4A-01 넘김의 "suspend ∧ 넘김 = resume" 두 가지(결과 False → 지움, True → 남김)에 행이 없어 `result is False` 변이가 산다 — 행 둘 + 변이 하나. 또 정지 성공 → (5) 건너뜀(넘김 stop) → drain SUSPEND 실패면 실패 콜백이 `_w5_carry`를 지우지 않아 다음 성공 작업의 (5)에서 관계없이 쓰인다 — 실패 콜백에서 `_w5_carry = None` |
| R5-02 | S3 | 봉인 문서의 rig·행 구성 설명이 실제 시험과 다르다(W3 rig는 실제 recorder 사실 False, SW-F-01은 PAUSE-ACK 녹음 rig의 실제 pause 실패, SW-W4-03은 KeyError, SW-R3A01은 `controller.close` 대역 표시 없음). oracle·분모 그대로, 봉인 추록으로 맞춘다 |

- 관찰: `sha256.txt`가 runs·변이 파일을 덮지 않음, `_ack_settled`의 추가 읽기 비용은 작음, HEAVY 묶음·변이 실행은 아직.

## 구현 재확인 r2(같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 실행 tree와 TEMP는 검토 폴더 안에 두었다가 지웠다.

# UI-STATUS-WORDING 구현 r2 재확인(r1 코드 검토자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `impl/r2/` report `a5f7dc85`(sha256.txt 42줄 OK), 판정 r5, 기준 `93ea258b`.
- **봉인 추록:** `seal/addendum-r2.md` `661c96d0`, 15:01:40Z(판정 r5 15:00:38Z 뒤, r2 코드 앞). 후보 cases 문서 = 봉인 `bfc098c4` + 추록 bytes. oracle(§4)·분모(§2) 불변.
- **r1 → r2 diff:** main.py 한 줄(실패 콜백 `self._w5_carry = None`), 새 시험 +49줄(SW-W5-05·06·07), cases 문서 추록. 나머지 8파일 같음, LF.
- **R5-01 닫힘:** SW-W5-05·06(넘김 resume × SUSPEND False → 지움, True → 남김), SW-W5-07(실패 콜백 지움), UW-21·UW-22. 지움이 필요한 넘김을 버리지 않음: 넘김이 있는 동안 끝날 수 있는 작업은 drain이 연 SUSPEND뿐이고, 그것이 실패하면 넘김을 쓸 (5)가 오지 않으며 실패 글 또는 alert가 복귀 안내를 덮는다.
- **R5-02 닫힘:** 추록 §8.2가 rig·SW-F-01·SW-W4-03 KeyError·대역 표시를 시험과 맞춤.
- **변이:** 21개(r1 19 + UW-21 + UW-22), 모두 r2 후보 위 단일 편집, `rows.json`이 추록 §8.4와 같음.
- **실행(93ea258b LF + r2, 출처·TEMP 단언):** 새 모듈 36 passed(4.17 s, commit 8.20 GB), `test_pause_retry_ui.py` 8 passed(4.37 s, 8.23 GB).
- 지적 없음.
