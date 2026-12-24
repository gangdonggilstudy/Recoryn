# CI-TIMING-04-FIX G17 stage-13 '하네스 신호 없음'의 진단과 즉시 분류 검토

G17 append crash family C의 stage 13은 `service.stop()` 안의 `library.finish_capture_health` hook 한 곳에서만 checkpoint를 발동한다. U2의 try-only 건강 쓰기가 유예되면 `_drain`이 그 호출을 건너뛰고, stop()은 보류를 복구한 뒤 FINALIZED로 돌아온다. 지금까지 actor는 stop 뒤 무한 루프에 남았고, 하네스는 WORK_GUARD 60 s를 다 기다린 뒤 원인이 없는 'phase work, poll None' 튜플로 실패했다(CI 3.11 G17-C-076, 60.4 s, actor.log에는 55 s faulthandler 덤프 `Timeout (0:00:55)`만 남음). 이 단위는 시험 하네스만 바꾼다. stage-13 actor의 stop()이 checkpoint 없이 돌아오면, actor는 진단 `no-checkpoint.json`을 쓰고 종료 코드 3으로 바로 끝난다. 진단 key 9개 가운데 `health_deferred`는 recorder의 실제 보류 상태다. CHILD가 stop 안에서 worker join이 반환될 때마다, 그리고 `recover_session`에 들어갈 때마다 `_health_deferred`·`_deferred_health_runs`·`_write_deferred_runs`(G-P08b에만 있음)를 보고, 하나라도 참이었으면 참이다. `stop_recovered`는 `recover_session` 호출 수, `deferral_resolved`는 `resolve_capture_health_deferral` 정상 반환 수다. 하네스는 이 경우를 55 s·60 s 시간 초과로 두지 않고 `HarnessNoSignal`(`AssertionError` 하위, 접두 `HARNESS_NO_SIGNAL:`)로 분류한다. 메시지에는 원인 조각(보류 관측, 또는 보류 없음·제품 경로 확인)과 진단, 종료 코드, 경과 시간, actor.log 끝을 싣는다. 그 밖의 actor 실패는 기존 튜플 그대로다. 새 6행(G17-NS-01~06)이 이를 단언한다. 이 경우에 걸린 행은 여전히 실패한다(통과 처리 아님). 제품 bytes는 0이다. 시험 파일은 부모 대비 +195/−4이고, 사례 문서는 앞 절을 고치지 않고 §25(59줄)만 덧붙인다(append-only).

이 문서는 비작성자 구현 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 출발점: CI-TIMING-OBS-04. U2 R26 분석 `build/g04-f3-hold-u2-ci-r26/analysis-root/report.md` §B(CI-TIMING · S4)와 결정 R43 `build/g04-f3-hold-u2-scope/decision-r43.json`의 U2P-R-31 후속('actor writes a diagnostic and exits non-zero when stop() returns without the checkpoint')이다.
- 작성자는 rcy-claude-p9이다(root r179, r2는 r184). 경우의 수를 코드보다 먼저 봉인했다(2026-12-24T01:57:03Z, 후보 0파일). 봉인은 행 G17-NS-01~04, 변이 MT-1~5, 진단 key 7, 종료 코드 3, 접두 `HARNESS_NO_SIGNAL:`을 고정했다. 추록 A-1(01:58:48Z, 코드 전)은 봉인의 `health_deferred` = `service._health_deferred`를 'stop이 `recover_session`을 불렀는가'로 바꿨다. stop은 recover가 성공하면 보류 표시를 지운 뒤 돌아오므로 stop 뒤의 표시는 거짓이기 때문이다(R26 probe의 `stopped.json`도 `deferred: false`).
- 구현 검토 R1: rcy-claude-pb(root r180)가 r1(새 4행)을 검토했다. CHANGES_REQUESTED, S3 1건(PB-CT04-01: A-1의 `health_deferred`가 실제 보류를 재지 못한다. 보류 없는 제품 회귀인 검토 변이 PB-P1은 true로, G-P08b 위에서 stop의 B3가 닫은 실제 쓰기 보류는 false로 나온다)이다. 즉시 종료(진단 + 종료 코드 3), `HarnessNoSignal` 분류, 다른 실패의 기존 튜플 유지, 주입 행의 결정성, 제품 bytes 0, 기존 128행 불변, 변이 5개 검출은 성립한다고 했다.
- 판정 r1(`decisions-r1.json`): `health_deferred`는 recover 호출 여부가 아니라 recorder의 실제 보류 상태를 담는다. PB-P1은 false, G-P08b bytes 위에서 B3가 닫은 실제 쓰기 보류는 true인 행을 더하고, 추록을 코드보다 먼저 쓴다.
- 작성자 r2: 추록 A-2(본문 02:44:00Z, hash 고정 02:44:05Z, 시험 수정 전)가 A-1을 대체한다. key는 7에서 9(`stop_recovered`, `deferral_resolved`)로, 행은 4에서 6으로, 변이는 5에서 8로 늘었고, 메시지에 원인 조각을 붙였다. NS-05는 hook 설치 줄을 finish를 실행하지 않는 대역으로 바꾼 PB-P1 모양(보류 없음)이다. NS-06은 stop 안에서 닫히는 실제 쓰기 보류다. 제품에 `_resolve_closing`이 있으면 B3 갈래 (True, 0, 1), 없으면 U2 갈래 (True, 1, 0)를 기대한다. 시험은 r1 대비 +97/−12다(r2 보고의 +91/−12는 빈 줄 6개를 빼고 센 수다). 사례 문서는 §25만 다시 썼다. 진단 probe `r2/tools/test_r2_note_probe.py`는 실행 tree에만 넣은 도구라 공개하지 않는다.
- 구현 재확인 R2: rcy-claude-pb(root r187)가 자기 실행기로 r2를 재확인했다. ACCEPTABLE, S3 0, PB-CT04-01 CLOSED다. 새 6행은 U2와 G-P08b r3 제품 위에서 LF·CRLF 모두 6/6이다. PB-P1(U2)과 PB-P1g(G-P08b)는 NS-03·C-037·C-076 3행 모두 `HarnessNoSignal`에 (False, 1, 0)·조각 NO이고, NS-06의 G-P08b 갈래는 (True, 0, 1)이다. 관찰 넷은 차단이 아니다. O-1: recover 진입 관측점은 이 actor에서 겹치는 안전망이다(그 점을 지운 PB-M1 생존은 등가). O-2: join 뒤 관측점을 지운 PB-M2는 U2 tree에서 살고 G-P08b에서는 NS-06이 잡는다. O-3: NS-06 갈래는 `hasattr(RecordingService, "_resolve_closing")`로 갈려, 그 이름이 바뀌면 B3 검사가 실패 없이 사라질 수 있다. G-P08b 공개 단위에서 따로 단언하길 권했다. O-4: 추록 A-2.1의 줄 표기 :1072는 `join_writer()`다(사례 문서에는 없음).
- 판정 r2(`decisions-r2.json`): 구현을 받는다. G17-C-STAGE14와 GS-P09a 뒤(`7795855` 위)에 공개하고, g17 사례 문서 §25를 이 단위가 가진다. G-P08b는 그 위로 다시 맞추고 자기 g17 절 번호를 §26으로 바꾼다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(r2, `git archive 810bec5` + 후보, 가벼운 게이트 L34): 새 6행 LF 3회·CRLF 1회 6/6, G-P08b 제품 overlay LF·CRLF 6/6, 후보 모듈 LF·CRLF 134/134, G-P08b overlay 모듈 134, 선언 BASE(G17-C-STAGE14 시험) 수집 128(r1 보고의 122는 `810bec5` 자체 시험 파일의 수였다), ruff 통과다. 변이는 각각 지정 행에서 실패했다. MT-1~4는 NS-01·02·05·06, MT-5는 NS-04, MT-6은 NS-05(G-P08b에서 NS-05·06), MT-7은 NS-01·02·06, MT-8은 NS-05다. 검토 변이 PB-P1 × 3행은 모두 `HarnessNoSignal`, `health_deferred` false, `stop_recovered` 1이었다. 제품 변경이 0이고 BASE에는 새 행이 없으므로 BASE FAIL 대조는 없다. 음성 대조는 변이다(MT-1은 actor를, MT-2는 하네스 분류를 BASE 동작으로 되돌린다).전체 suite·coverage는 로컬에서 돌리지 않았고(L35), 이 commit의 CI가 정확 tree를 돌린다.
- 실행 tree와 부모: 작성자·검토자 실행은 `810bec5` 위였다. 부모에서 `recording.py`(U2 `d2895f8b…`), `chunks.py`, `tests/unit/test_append_durability.py`는 `810bec5`와 blob이 같다. `library.py`만 STG-TORN-01(`ebed3fb`)로 다르다. 그 변경은 `_staging_prefix`의 descriptor 판정뿐이고, 이 actor가 감싸는 `recover_session`·`finish_capture_health`의 정의는 바꾸지 않는다.
- 바꾸는 두 파일의 부모 blob은 G17-C-STAGE14 공개 commit `ef31494`와 같고(시험 `edacc830c9`, 사례 문서 `93f8d9f447`), 작성자가 기준으로 삼은 bytes(G17 r1 시험 `d0d220ab…`, G17 r2 사례 문서 `1dab2e2b…`)와 같다. GS-P09a(`7795855`)는 두 파일을 바꾸지 않았다. 사례 문서는 부모 bytes 뒤에 §25만 덧붙인 것이다.
- 남는 것·범위 밖: CI 3.11 느린 조건의 보류 빈도는 재지 않았다. 유예 때 stage-13 checkpoint를 다른 지점에서 대신 발동하는 방식은 범위 밖이다(G-P08b B3 경로에서도 hook이 불리지 않아 신호 없음이 남는다, R1 O-2, 공개 순서에 따라 root가 정함). NS-06의 G-P08b 갈래는 G-P08b가 없는 이 부모 tree에서는 돌지 않고 overlay 실행으로만 확인했다. NS-05·06과 관측 wrapper는 private 이름(`_join_workers`, `_health_deferred` 등)에 기댄다.

- 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/ci-timing-04-fix/review-pb-r1/report.md` SHA256 `83a2ea83ffa7579d73d1ad4904f0d94b968df15140d8bfc5546b7beed4dcd4e4`.
- 구현 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE): `build/ci-timing-04-fix/review-pb-r2/report.md` SHA256 `8f8967c1b133561592cfd0b8ec0ef6791dd0b61a75ad1c998b2ca2d9ec06d881`.
- 작성자 증거와 판정: `build/ci-timing-04-fix/report.md` `bc8f913847c203db7e9a94f55d83c021f15a9e84fcd64d4c984efac73bb55186`, `build/ci-timing-04-fix/r2/report.md` `cfb36122ff730737a376a15c91ddf2492d1d3f703852244660f3406eb7778648`, `build/ci-timing-04-fix/case-space-sealed.md` `c437382c4123184a48755704e51ca18739239edacccf6a16f4d7e487127ba480`, `build/ci-timing-04-fix/case-space-seal.txt` `3d18f91c98f4644002d6f59bd59281a286c616856c9e549fe54713d7e7db9baa`, `build/ci-timing-04-fix/seal-addenda.md` `b29d3cb0a9e6919276e045c719201efdab420a7c1eed4cea9762896e20ecb260`, `build/ci-timing-04-fix/r2/seal-addendum-a2.md` `f0b2121b992d99423cec0e90cc0b7cea41fbe98bf36cbf762895badd2e8389fb`, `build/ci-timing-04-fix/decisions-r1.json` `29d81019e4b0ece18efa78ad098b6c6af3135189690fb0b9338659da87872ba5`, `build/ci-timing-04-fix/decisions-r2.json` `0ded69283cb5b513af81bbfb98cc3d518a6e89f2882de75acf3f989bd11c58d1`, `build/g04-f3-hold-u2-ci-r26/analysis-root/report.md` `7e53561b2075863727007c9b2789a3999dfb380c0e85bd4f0a4bb04ce0cd2eab`, `build/g04-f3-hold-u2-scope/decision-r43.json` `3066661cfc8d85104ffc57aafbf637d52630bf55d1d42a4e233f750dd8897ab6`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_append_durability_crash.py `3d02bb656ab1c4f88616d124222b6863e566978a28764d956c4b27d916eade1d`
  - docs/testing/g17-append-durability-cases.md `ff6c4bc42f9baa83f18a1e3ef43509f8be5886958b97adfd232a2a2a908648c5`

## 구현 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — CI-TIMING-04-FIX 비작성자 검토 R1(rcy-claude-pb, G17-C-STAGE14 R1 검토자, root 배정 r180) / OPEN S0 0 · S1 0 · S2 0 · S3 1.
- **맞는 것:** actor의 즉시 종료(진단 + 종료 코드 3), `HarnessNoSignal` 분류, 다른 실패의 기존 튜플 유지, probe 행의 결정성(LF 3회·CRLF 1회 4/4), 제품 bytes 0, 기존 128행 불변(모듈 132 통과), 변이 5개 지정 행 검출.
- **고칠 것(PB-CT04-01):** 진단의 `health_deferred`(추록 A-1: `recover_session` 호출 여부)가 실제 보류를 재지 못해 양쪽으로 틀린다.
  - 보류 없는 제품 회귀(검토 변이 PB-P1)는 `true`로 나온다.
  - G-P08b 위에서 실제 쓰기 보류를 stop의 B3가 닫으면 `false`로 나온다.
  - 그래서 진짜 결함이 알려진 CI 하네스 문제와 똑같은 진단으로 보이거나, 실제 원인이 "보류 아님"으로 보인다.
- 검토자 판정이며 최종 승인 아님

# CI-TIMING-04-FIX 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r180(r181로 G-P08b r3 재확인을 먼저 함). 작성자 p9, 검토 pB |
| 대상 | `build/ci-timing-04-fix/report.md` `bc8f9138`, 봉인 `case-space-sealed.md` `c437382c`(01:57:03Z, 후보 0파일), 추록 A-1 `b29d3cb0`(01:58:48Z, 코드 전) |
| 근거 | U2 R26 분석 `build/g04-f3-hold-u2-ci-r26/analysis-root/report.md` §B |
| BASE | U2 R27 gate `810bec5` + G17-C-STAGE14 후보 시험(`d0d220ab`). 관련 파일 blob은 `813f35b`와 같다(확인) |
| 후보 | 시험 `632f048c`(+110/−4), 사례 문서 `cdab27ad`(§25 append). `stage14-to-candidate.diff`의 시험 부분을 `d0d220ab`에 적용하면 후보와 bytes가 같다(확인). 제품 파일은 0이다 |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| stop()이 checkpoint 없이 돌아오면 진단 + 종료 코드 3으로 즉시 끝나는가 | **성립** | CHILD stage 13: `result = service.stop(timeout=30)` 뒤 `marked`가 거짓이면 다음 순서로 돈다. 정상 경로는 `finish_capture_health` hook 안 `checkpoint()`에서 영원히 멈추므로, stop 반환 = checkpoint 없음이다.<br>1. `no-checkpoint.json`을 원자 교체로 쓴다(key 7개).<br>2. stderr에 `G17-HARNESS-NO-SIGNAL`을 쓴다.<br>3. faulthandler 지연 덤프를 취소한다.<br>4. `os._exit(3)`<br>재현: NS-01·02가 3.3~3.5 s에 끝난다(이전에는 WORK_GUARD 60 s) |
| 하네스가 `HarnessNoSignal`로 분류하되 기존 실패 분류를 가리지 않는가 | **분류 경로는 성립. 진단 내용은 PB-CT04-01** | `no-checkpoint.json`이 있을 때만 `HarnessNoSignal`이고, 그 밖은 기존 튜플 그대로다.<br>정상 kill 경로(ready.json 뒤 kill)는 바뀌지 않는다.<br>NS-04(`SystemExit(2)`)는 기존 튜플(phase work, poll 2)이다.<br>MT-5(모든 비0을 신호 없음으로)는 NS-04에서 죽는다.<br>stage 13의 stop이 예외를 내면 진단 파일 없이 끝나 기존 튜플이 된다[판독].<br>다만 PB-P1처럼 **제품이 finish를 건너뛰는 회귀**도 같은 `HarnessNoSignal`이 된다. 행은 실패하므로 결함이 숨지는 않는다. 그러나 진단이 알려진 하네스 문제와 같아 보인다(§2) |
| 건강 보류를 일으키는 probe 행의 결정성 | **성립** | NS-01·02는 stop 직전 `service._defer_health()`를 한 번 넣는다. stop의 `pending_health`가 RAM 보류로 참 → `recover_session` → finish를 부르지 않음 → stop 반환 순서다. 시간에 기대지 않는다.<br>재현: LF 3회 + CRLF 1회 모두 4/4. G-P08b r2 제품 위에서도 4/4다(오류 없는 `_defer_health()`는 관측 미상이라 해소되지 않음) |
| 제품 bytes 0 | **성립** | 두 diff 모두 시험·문서뿐이다. 재현 tree의 `recording.py`는 `810bec5` 그대로다(`d2895f8b`) |
| 기존 행 의미 불변 | **성립** | CHILD 변경은 stage-13 stop 뒤 분기와 `recover_session` 감싸기(세고 넘김)뿐이다. 하네스 seam은 기본값이 기존 값이다.<br>후보 모듈 LF 132 passed(C 84 + media 42 + T1-NEG 2 + NS 4). BASE(stage14 후보) 수집은 128이다 |
| 변이 5개 | **모두 지정 행에서 검출** | MT-1 NS-01·02(20 s guard 뒤 기존 튜플, 43 s), MT-2·3·4 NS-01·02, MT-5 NS-04. 다른 행은 통과했다 |

## 2. 발견

### PB-CT04-01 (S3) — 진단 `health_deferred`(= `recover_session` 호출 여부)가 실제 보류를 재지 못한다

- **정의(추록 A-1):** "stop이 건강 보류를 보고 `recover_session`을 불렀는가"
- **실제 코드(`810bec5` `recording.py` `stop()`):**
  - `pending_health = _health_deferred or bool(_deferred_health_runs) or library.capture_health_pending(session_id)`가 참이면 `recover_session`을 부른다.
  - 곧 RAM 보류뿐 아니라 **DB가 건강을 미완료로 볼 때**도 recover한다.
- **거짓 양성(검토 변이 PB-P1, `tools/PB-P1.json`):**
  - 제품 `_drain`의 STOP_CONFIRMED·`finish_capture_health` 블록을 건너뛴다. 보류 표시는 세우지 않는다.
  - 결과: NS-03(대조)·G17-C-037·G17-C-076이 모두 `HarnessNoSignal`이다. 진단 6건 모두 `"health_deferred": true`(run이 OPEN으로 남아 `capture_health_pending` → recover)였다.
  - 보류 없는 제품 회귀가 R26의 CI 하네스 문제와 **똑같은** 진단(`HARNESS_NO_SIGNAL`, `health_deferred: true`, FINALIZED)으로 보인다.
- **거짓 음성(G-P08b r2 제품 위 검토 probe, `tools/test_pb_resolvable_probe.py`, scratch tree에만 넣음):**
  - stop 직전에 해소 가능한 쓰기 보류(`_defer_health(_HealthDeferred('HEALTH_WRITE_DEFERRED'))`)를 넣었다. R26의 실제 원인인 try-only 쓰기 보류다.

    | 경우 | 결과 |
    |---|---|
    | B1이 가능할 때 | 1·2트랙 모두 **READY**(B1이 stop 전에 해소, finish 경로로 stage-13 도달) |
    | B1을 막아 B3만 남겼을 때(`_next_resolve_attempt = inf`) | 1·2트랙 모두 `HarnessNoSignal`, 진단 **`"health_deferred": false`** |

  - B3(`_resolve_closing`)는 `resolve_capture_health_deferral`로 닫고 `finish_capture_health`를 부르지 않는다. `capture_health_pending`도 거짓이 돼 recover가 없다.
  - G-P08b가 먼저 공개되면, 이 단위가 설명하려는 바로 그 경우(lane이 stop 직전까지 바빠 B3가 닫음)가 "보류 아님"으로 기록된다.
- **고칠 것(제안):**
  - 진단에 사실을 따로 싣는다.
    - (a) `_drain`이 끝난 직후(stop이 표시를 지우기 전)의 RAM 보류 `service._health_deferred or bool(service._deferred_health_runs)`(CHILD가 `service._drain`을 감싸 기록)
    - (b) `recover_session` 호출 수(지금 값, key 이름을 `stop_recovered` 등 뜻대로)
    - (c) 있으면 `library.resolve_capture_health_deferral` 호출 수(G-P08b 뒤)
  - 분류 메시지는 (a)·(c)가 모두 거짓이면 "보류 없이 finish 없음(제품 경로 확인 필요)"처럼 다르게 쓴다.
  - 행 하나를 더한다: PB-P1형 제품 대역에서 진단이 보류 아님을 단언한다. 행 수와 key 집합은 추록으로 정한다.

## 3. 관찰(차단 아님)

- **O-1(BASE 수):** 보고 §3의 `mod-base-lf` 122는 `810bec5` 자체 시험 파일 기준이다. 선언한 BASE(G17-C-STAGE14 후보 위)의 수집 수는 128이다(재현). 후보 132 = 128 + 4와 맞으니 표기만 고치면 된다.
- **O-2(G-P08b와의 관계):**
  - G-P08b 위에서는 B1이 stop 전 보류를 해소해 R26의 CI 문제 자체를 줄인다(위 probe READY).
  - 그래도 B3 경로에서는 stage-13 hook(`finish_capture_health`)이 불리지 않아 "신호 없음"이 남는다. hook을 `resolve_capture_health_deferral`에도 거는 방식은 봉인이 범위 밖으로 둔 trigger 추가와 같은 부류다. G-P08b 공개 순서에 따라 root가 정할 일이다.

## 4. 실행(이 PC, `git archive 810bec5` + overlay, import 출처 단언, `-W error::ResourceWarning`, pytest 한 번에 하나, 실행마다 L34)

| 실행 | 결과 | 기록(`runs/`) |
|---|---|---|
| 새 4행 LF × 3 | 4/4 × 3(3.3~3.5 s) | `ns-lf1~3` |
| 새 4행 CRLF | 4/4 | `ns-crlf` |
| 후보 모듈 LF | 132 passed(41 s) | `mod-cand-lf` |
| BASE(stage14 후보) 수집 | 128 | `base-collect` |
| MT-1~5 × 새 4행 | MT-1~4 NS-01·02 실패, MT-5 NS-04 실패 | `mut-mt_1~5` |
| PB-P1 × NS-03·C-037·C-076 | 3 실패, 모두 `HarnessNoSignal` + `health_deferred: true` | `mut-pb_p1` |
| G-P08b r2 제품 + 후보 시험, 새 4행 | 4/4 | `ns-p08b` |
| 해소 가능 보류 probe(G-P08b) | B1 READY, B3 `HarnessNoSignal` + `health_deferred: false` | `probe-resolvable-p08b` |

- **자원:** RAM ≥ 12.4 GB, 커밋 ≥ 6.6 GB였다. 가장 긴 것은 MT-1 43 s다.
- **도구(`tools/`):**
  - `build.py` `0fe9395c`, `run.sh` `bfd16aae`
  - 변이 JSON: MT-1 `99a41ded`, MT-2 `9634fc7a`, MT-3 `471b16fc`, MT-4 `c3c47ccf`, MT-5 `d0aeef29`(작성자 `tools/run.py` 정의를 같은 치환으로 옮김), PB-P1 `6783101f`
  - probe `test_pb_resolvable_probe.py` `e75fc137`

## 5. 미검증

- 실제 CI 3.11 느린 조건의 보류 빈도
- U2·G17-C-STAGE14·G-P08b 공개 순서에 따른 재정렬

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/ci-timing-04-fix/review-pb-r1/`과 scratchpad(끝나고 지움)뿐이다.

## 구현 재확인 R2(rcy-claude-pb, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE — CI-TIMING-04-FIX r2 비작성자 재확인(rcy-claude-pb, R1 검토자, root 알림 r187) / OPEN S0 0 · S1 0 · S2 0 · S3 0. PB-CT04-01 CLOSED.
- **지정 확인 둘 모두 성립(이 PC에서 직접 실행):**
  - 보류 없는 finish 누락(검토 변이 PB-P1)은 `health_deferred` false, 조각 `[NO recorder health deferral`이다.
    - U2: PB-P1 × NS-03·C-037·C-076 3행
    - G-P08b r3: 같은 모양 PB-P1g × 같은 3행
  - G-P08b 위에서 B3가 닫은 실제 쓰기 보류(NS-06)는 (True, 0, 1)이고 조각은 observed다(LF·CRLF).
- **결과:**
  - 새 6행은 U2 LF·CRLF, G-P08b LF·CRLF 모두 6/6이다(모듈 134 = 128 + 6).
  - 관측점 제거 검토 변이 둘 가운데 PB-M2(join 뒤)는 G-P08b에서 NS-06이 잡는다.
  - PB-M1(recover 진입)은 이 actor에서 등가다(코드 판독, O-1).
- 관찰 넷은 차단이 아니다. 검토자 판정이며 최종 승인 아님

# CI-TIMING-04-FIX r2 재확인(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 알림 | root r187(종결 초안 검토 r186 뒤, 가볍게) |
| 대상 | `r2/report.md` `cfb36122`(확인), 추록 A-2 `f0b2121b`, 시험 `3d02bb65`, 사례 문서 `ff6c4bc4` |
| 판정 | `decisions-r1.json`(PB-CT04-01: 실제 보류 상태, PB-P1 false, G-P08b B3 true, 추록 먼저) |
| 내 R1 | `review-pb-r1/report.md` `83a2ea83` |
| 기준 tree | `git archive 810bec5`(`core.autocrlf=false`) + r2 시험. G-P08b는 `build/g-p08b/r3/candidate`의 `recording.py` `6509473d`·`library.py` `7e02adb2`다. 이 둘은 r2 bytes와 같으므로, 작성자 overlay(r2)가 수락된 G-P08b r3 제품과 같다(확인) |
| 실행기 | 내가 따로 썼다: `review-pb-r2/tools/run.py` `53af076b`. 입력 sha256·변이 exact-once·L34·import 출처를 단언하고, tree는 실행 뒤 지운다 |

## 1. 판정 r1 대조

| 판정 문구 | 결과 | 근거 |
|---|---|---|
| `health_deferred`가 recover 호출이 아니라 recorder의 실제 보류를 담음 | **성립** | CHILD `debt()` = `_health_deferred or _deferred_health_runs or _write_deferred_runs`를 두 점에서 잰다: `_join_workers` 반환 뒤, `recover_session` 진입 때. 진단 값은 `any(debt_seen)`이다. recover 호출 수는 `stop_recovered`로 따로 남는다 |
| PB-P1(보류 없는 제품 회귀)은 false | **성립** | `pb-p1-u2`: 3행 모두 `HarnessNoSignal`, (False, 1, 0), 조각 NO, FINALIZED, exit 3, 0.8~1.0 s<br>`pb-p1g-p08b`(G-P08b `_drain`의 finish 조건을 `if False`로): 같은 결과<br>시험 안 대역 행 NS-05도 두 제품에서 통과 |
| G-P08b bytes 위 B3가 닫은 실제 쓰기 보류는 true | **성립** | `ns-p08b-lf`·`ns-p08b-crlf`에서 NS-06 통과. 기대는 (`health_deferred`, (`stop_recovered`, `deferral_resolved`)) = (True, (0, 1))이다<br>B3 = `_drain` :1115 join → `_resolve_closing` → `resolve_capture_health_deferral`. 이 메서드는 성공하면 version을 반환하고 실패하면 예외를 낸다. 그래서 "정상 반환 수"가 해소 수와 같다(판독) |
| 추록을 코드보다 먼저 | **성립(시각 기록 범위)** | 파일 시각: A-2 11:44:05 KST(= 02:44:05Z, 작성자 기재와 같음), 시험 11:45:15, 문서 11:53:52. 마지막 수정 시각만 보이므로, 첫 수정 시각은 작성자 기재를 따른다 |

- **다른 확인:**
  - 사례 문서 §25 앞부분이 r1(`cdab27ad`)과 bytes가 같다. CR은 0이다.
  - §25는 key 9, 행 6, 변이 8, 134/128로 A-2와 맞는다.
  - 제품 bytes 0(U2 `recording.py` `d2895f8b` 그대로)이다.

## 2. 실행(이 PC, 한 번에 하나, 실행마다 L34: RAM 14.7~15.8 GB, 커밋 10.5~11.1 GB)

| 실행(`review-pb-r2/runs/`) | 제품 | 변이 | 결과 |
|---|---|---|---|
| `ns-u2-lf` / `ns-u2-crlf` | U2 | — | 6 passed, 128 deselected / 같음(약 5.5 s) |
| `ns-p08b-lf` / `ns-p08b-crlf` | G-P08b r3 | — | 6 passed, 128 deselected / 같음 |
| `pb-p1-u2` | U2 | PB-P1(R1 `PB-P1.json` 그대로, `6783101f`) | NS-03·C-037·C-076 3 failed, 모두 NO·(False, 1, 0) |
| `pb-p1g-p08b` | G-P08b r3 | PB-P1g(`c9035e63`) | 같음 |
| `pb-m1-u2` / `pb-m1-p08b` | U2 / G-P08b | PB-M1: recover 진입 관측 제거(`526922fd`) | 6 passed / 6 passed(생존, O-1) |
| `pb-m2-u2` / `pb-m2-p08b` | U2 / G-P08b | PB-M2: join 뒤 관측 제거(`8f5d4347`) | 6 passed(생존, O-2) / **NS-06 failed**, 5 passed |

## 3. 관찰(차단 아님)

- **O-1 — PB-M1 생존은 등가다.**
  - stage-13 actor에서 "신호 없음"이 나려면 `_drain`이 finish를 건너뛰어야 한다. finish가 돌면 hook 안 checkpoint에서 멈춰 stop이 돌아오지 않는다.
  - 건너뛰게 만드는 `_health_deferred`는 join 반환 때 이미 참이다(점 1에서 보인다).
    - **U2(:912~921):** join과 finish 판단 사이의 `_defer_health()`(:915)는 이미 참일 때만 불린다. `_retry_defer_markers`는 실패해도 `continue`만 한다.
    - **G-P08b(:1115~1131):** B3는 `_write_deferred_runs`가 있을 때만 시도된다.
  - 그래서 점 2는 겹치는 안전망이다.
  - A-2.1이 점 2의 이유로 든 "stop 자신의 `health_extra` 실패"는 drain 뒤의 일이다. 이 actor에서는 신호 없음을 만들지 못한다(finish가 이미 돌았고, actor는 `health_extra`를 넘기지 않는다).
  - 고칠 필요는 없다. 문서에 "점 2는 겹치는 안전망"이라 적어 두면 다음 검토가 짧아진다.
- **O-2 — PB-M2는 U2 tree에서 생존한다.**
  - U2의 모든 보류는 recover로 이어져 점 2가 같은 값을 보므로 U2에서는 등가다.
  - G-P08b가 들어간 tree에서는 NS-06이 잡는다. 작성자 §4의 한계와 같다.
- **O-3 — NS-06 갈래 선택이 조용히 바뀔 수 있다.**
  - 갈래는 `hasattr(RecordingService, "_resolve_closing")`로 고른다.
  - 그 이름이 바뀌면 B3 제품에서도 U2 갈래로 간다. 그 갈래는 직접 표시 → `_resolvable_run` 불가 → recover이므로 (True, 1, 0)으로 통과한다.
  - 결과적으로 B3 검사가 실패 없이 사라진다.
  - 원하면 G-P08b 공개 단위에서 "B3 제품이면 B3 갈래"를 따로 단언한다(예: 공개 tree의 기대 모양을 행에 고정). 이 단위 차단은 아니다.
- **O-4 — 추록 A-2.1의 줄 표기.** "stop 자신의 join(U2 :1072)"이라 했지만 :1072는 `join_writer()`다. stop 안의 join은 `_drain`의 :912 하나다. 사례 문서 §25에는 이 표기가 없다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- L35 HEAVY 0(가장 큰 실행은 6행)
- **쓰기:** `review-pb-r2/`(보고서, checkpoint, `tools/` 실행기·변이 4, `runs/` 10)와 scratchpad(끝나고 지움)뿐이다.
- 작성자 `r2/`와 내 R1 산출은 읽기만 했다(`PB-P1.json`은 복사해 썼다).
