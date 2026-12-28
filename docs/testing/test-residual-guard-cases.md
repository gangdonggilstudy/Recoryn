# TEST-RESIDUAL-GUARD 경우의 수와 결과

- **단위:** TEST-RESIDUAL-GUARD. 시험 세션 끝의 잔류 non-daemon 스레드와 실행 중 정지를 job 상한 전에 빠른 실패로 바꾼다.
- **설계:** `build/test-residual-guard/design-v2.md`(pB, `bd5755dfc07c61eb`)
- **재확인·판정:** `review-p8-r2/report.md`(`ca4bcf93caceab33`, 관찰 셋), 판정 `decisions-r2.json`(설계 수락)·`decisions-r3.json`(구현 p9, 검토 p8)
- **구현:** rcy-claude-p9, 기준은 사슬 맨 위 `93ea258b`다.
- **봉인:** `build/test-residual-guard/impl/case-space.md` SHA256 `a3ce4471d495bc19…`(2026-12-25T15:08:31Z, 코드 변경 전)
  - 추록 1 `159be5ed722664a2…`(시험 모듈 전): A행 watchdog 값, A27 판정, B14·B16 값, 판정 정규식
  - 추록 2 `85ff9aab81140184…`(첫 실행 전): 행 수 53 정정, A행 faulthandler 30 s, A09 notice 5 s, B17 손자 ini
  - 봉인 뒤 관측 기록 1 `abcbd01f780c2eab…`: P-1 출력 경로(`os.dup(2)`), P-2 B08 phase 10 s

## 1. 규칙(`tests/conftest.py`의 `_ResidualGuard`)

- **등록:** `pytest_configure`가 `config.pluginmanager.register(_ResidualGuard(), "test-residual-guard")`를 한다. 부수효과(stderr 사본, watchdog 시작, threading atexit 등록)는 플러그인 자기 `pytest_configure`에서 한다. 그래서 `-p no:test-residual-guard`면 등록과 부수효과가 0이다.
- **ini(기본값):** 모두 s 단위다.
  - `residual_guard_grace_s` 120, `residual_guard_interrupted_grace_s` 10, `residual_guard_notice_s` 1
  - `residual_guard_diag_s` 600, `residual_guard_test_backstop_s` 1260, `residual_guard_phase_s` 1200, `residual_guard_final_s` 300
- **pyproject:** `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`
- **세션 끝(R-A1~A9):**
  - `concurrent.futures.process`·`.thread`를 먼저 import한 뒤 `threading._register_atexit`에 등록한다. 그래서 인터프리터가 non-daemon을 join하기 직전, stdlib executor의 종료 hook보다 먼저 돈다.
  - idle executor worker를 인터프리터처럼 깨운다(thread pool queue에 `None`, process pool wakeup).
  - non-daemon 스레드를 grace 동안 기다린다(INTERRUPTED면 interrupted grace, 대기 중 Ctrl+C면 곧바로 보고).
  - 끝나면 통과다. 대기가 notice 문턱 이상이었으면 한 줄을 낸다.
  - 남으면 헤더 + 스레드 줄 + 모든 stack을 내고 `os._exit`한다. 코드는 pytest 상태이고, 그것이 0이면 7이다.
  - 통과하면 남은 종료 단계에 `faulthandler.dump_traceback_later(final, exit=True)`를 건다.
  - 귀속: 시험마다 logfinish에서 처음 보는 non-daemon을 그 nodeid로 적는다. 세션 뒤에 생긴 것은 "the session"이다.
- **실행 중(R-B1~B5):**
  - pytest faulthandler(1,200 s, 종료)가 시험 안 정지를 끝낸다.
  - daemon watchdog 하나(`pytest-residual-guard-watchdog`)가 맡는 것은 셋이다.
    - 시험이 diag s를 넘으면 그 시험에서 한 번 진단 덤프(종료 없음)
    - 시험이 backstop s를 넘으면(pytest 타이머는 실패 뒤 취소된다) 종료 8
    - 시험 밖에서 phase s 동안 박동이 없으면 종료 8
  - **박동:** sessionstart, collectstart·collectreport, runtest_logstart·logfinish, sessionfinish 앞·뒤, terminal summary, unconfigure. pdb 진입에서 멈추고 이탈에서 다시 센다.
  - **주기:** min(5 s, max(0.05 s, min(diag, backstop, phase)/10))
- **출력:** 모든 guard 출력(진단, watchdog 종료, notice, 잔류 실패, dump, 종료 타이머)은 `pytest_configure`에서 `os.dup(2)`로 얻은 진짜 stderr 사본에 쓴다. 시험·수집 동안 fd 2는 pytest의 잡기 파일이기 때문이다(관측 기록 1 P-1). `os._exit` 전에 `sys.stdout`·`sys.stderr`를 flush한다.
- **줄 형식(정규식, 시험의 손 literal):**
  - 헤더 `TEST-RESIDUAL-GUARD: <n> non-daemon thread(s) still alive <t> s after the session (pytest exit <s>); exit <e>`
  - 스레드 `TEST-RESIDUAL-GUARD:   <이름> ident=<ident> first seen after <nodeid | the session>`
  - notice `TEST-RESIDUAL-GUARD: <n> thread(s) ended <t> s after the session: <이름> (first seen after <nodeid>), …`
  - 진단 `TEST-RESIDUAL-GUARD: <nodeid> running <t> s (diagnostic, no exit)`
  - watchdog `TEST-RESIDUAL-GUARD: watchdog: <단계> <t> s without progress after <nodeid>; exit 8`

## 2. 판정 r2 관찰 셋의 반영

| 관찰 | 반영 |
| --- | --- |
| O-1 watchdog을 "멈춘다"의 뜻 | 세션 끝 콜백의 첫 일은 `monitoring = False`다. 감시만 멈추고 watchdog 스레드는 끝내지 않는다(daemon이라 인터프리터와 함께 사라진다) |
| | 구조 행 RG-S03이 이 세션의 watchdog이 하나뿐이고 `daemon is True`이며 살아 있음을 본다 |
| | 변이 G16(non-daemon)은 RG-S03과 RG-A01(잔류 없는 run이 exit 7)이 죽인다 |
| O-2 Timer 개수 | 기준 `93ea258b`에서 시험의 `threading.Timer`는 7곳이다. `1822c692`의 6곳에 DESKTOP(`5bf2dd2b`)이 하나를 더했다(§3). 모두 0.1~6 s로 grace 안이다 |
| O-3 줄 번호 | 이 문서와 코드 주석은 함수 이름으로 가리킨다. `test_append_durability_crash.py`의 주석 고침도 둘레 문구("Liveness guards, not oracles")로 찾는다 |

## 3. 영향 받는 기존 시험(기준 `93ea258b`, 함수 이름)

- **시험의 `threading.Timer`(non-daemon, 7곳):**
  - `test_desktop_stop_retry.run_real.on_attempt`(0.3 s)
  - `test_health_checkpoint_thread.test_real_root_contention_in_the_intent_query_stays_resolvable`의 `observed`(0.25 s)
  - `test_seal_backpressure.test_r3f_3b_a_stop_without_progress_ends_after_the_window`(3 s)
  - `test_seal_backpressure.test_r3f_3e_an_admission_wait_is_not_a_stall`(6 s)
  - `test_gsp01b_safe_reads_ui.qg`(0.3 s)
  - `test_qt_lifetime_guard_ui.test_qtl2_guard_02_rule`(1 s)
  - `test_qt_lifetime_guard_ui._busy_row`(0.1 s)
- **스레드를 세는 곳(watchdog 이름은 어느 필터에도 걸리지 않음):**
  - `conftest._busy_threads`
  - `test_append_durability_crash`의 자식 스크립트
  - `test_health_checkpoint_thread.health_threads`
  - `test_management_commit_isolation._coordinator_requests`
  - `test_seal_mutex.test_start_failure_leaves_no_worker_and_no_live_session`
  - `test_manual_model_ui.test_explicit_continue_without_a_confirmation_creates_nothing`
- **`Thread.start`를 바꾸는 시험:** 시험 안에서만 바꾸고 되돌린다. watchdog은 이미 시작했다.
  - `test_health_checkpoint_thread`의 `test_a_health_thread_that_cannot_start_is_a_write_deferral`·`test_a_failing_begin_epoch_leaves_no_health_thread`
  - `test_seal_mutex.test_start_failure_leaves_no_worker_and_no_live_session`
- **TQL-02 wiring(`test_qt_lifetime_guard_ui.test_qtl2_guard_04_wiring`):** `pytest_configure`에 등록 호출과 `_FixtureOwner()`가 있는지만 본다. 등록 한 줄을 더해도 깨지지 않는다(§5 실행).
- **제품 non-daemon:**
  - `RecordingService._begin_epoch`의 `recoryn-sealer-`·`recoryn-writer-`·`recoryn-health-<sid>`(`_join_workers`가 join)
  - `CredentialService.try_enqueue_key_change`의 `recoryn-key` executor
  - `PrivacyBackend.__init__`의 `recoryn-privacy` executor
- **닫지 않은 시험 executor:** `test_models_ui.test_attestation_poll_is_coalesced_and_late_reply_cannot_restore_retired_owner`(idle이면 깨워져 통과)

## 4. 행(`tests/integration/test_residual_guard.py`, 53 node)

- **구동:** 행마다 자식 pytest를 임시 프로젝트에서 돌린다.
  - 저장소 `tests/conftest.py` bytes를 복사하고 sha256을 단언한다.
  - 작은 ini를 쓴다. 단 `faulthandler_exit_on_timeout`은 저장소 `pyproject.toml`에서 그대로 읽는다.
  - `PYTHONPATH = src;프로젝트`, offscreen
- **ini 값:**
  - A행: grace 3, interrupted 1, notice 0.5, diag 30, backstop 60, phase 60, final 3, faulthandler 30
  - B행: diag 1, backstop 4, phase 2, faulthandler 3(나머지는 A행과 같음)

| 묶음 | 행 |
| --- | --- |
| S 구조(4) | S01 stdlib 비공개 이름 여섯 · S02 ini 기본값·pyproject 두 줄 · S03 watchdog daemon 하나 · S04 이름 등록과 pdb 멈춤·재개 |
| A 세션 끝(31) | A01 잔류 없음(줄 0, < 5 s) · A02/A03 1.5 s·0.2 s 뒤 끝(notice 1·0) · A04/A05 영구(exit 7, 헤더·스레드 줄·dump의 함수 이름·요약 줄·벽시계 3~13 s) · A06 daemon · A07 idle thread pool · A08 바쁜 pool · A09 idle process pool · A10/A11 Timer 1.5·100 s · A12 세션 뒤 시작 |
| | A13~21 영구 셋(스레드·pool·Timer) × pytest 상태 1·2·5(상태 보존, 2는 interrupted grace) · A22/A23 coverage json(먼저 씀) · A24 `-p no:` 영구(끝나지 않음) |
| | A25/A26 귀속 · A27 두 번째 Ctrl+C(헤더 대기 < 2.5 s) · A28 남은 종료 단계 정지(종료 타이머 3 s) · A29 늦은 pool import · A30/A31 실제 `RecordingService` stop 안 함(writer·sealer·health 셋)·stop함 |
| B 실행 중(18) | B01/B02/B04 setup·call·module fixture(faulthandler exit 1, 진단 1) · B03 실패 뒤 teardown(backstop exit 8) · B05~B07 수집·sessionfinish·terminal summary(watchdog exit 8, 단계 이름) |
| | B08 TQL Qt 정리(`_watched` exit 1, dump에 `_deliver_deferred_deletes`) · B09 GIL 쥔 call(C 타이머) · B10 GIL 쥔 실패 뒤 teardown(알려진 한계: 끝나지 않음) · B11~B13 0.5 s·2 s·영구(진단 0·1·1) |
| | B14 진단 한 번 · B15 짧은 시험 40개(발화 0) · B16 `-p no:faulthandler` backstop 기준점 · B17 손자 pytest · B18 정상 Qt 모듈 |

## 5. 결과

| 실행 | 결과 |
| --- | --- |
| 첫 판 LF(`rg1-lf`) | 10 failed, 43 passed(관측 기록 1의 P-1·P-2) |
| 고친 판 LF(`rg2-lf`) | **53 passed**(158 s) |
| 고친 판 CRLF(`rg2-crlf`) | **53 passed**(157 s) |
| TQL guard 모듈 LF(`tql-lf`, wiring 04 포함) | **13 passed** |
| 부모 세션의 guard 줄(위 세 실행) | 0(잔류·발화 없음) |
| 변이 G1~G21(G19 둘, 22개) | HEAVY 슬롯 차례(`mutants/`, 후보에 정확히 한 번씩 맞음) |
| 전체 suite report 모드 probe | HEAVY 슬롯 차례 |

## 6. 한계

- **B10:** GIL을 쥔 정지가 실패한 시험의 teardown에서 나면 아무것도 끝내지 못한다. pytest의 C 타이머는 취소됐고 watchdog은 돌 수 없다. job 상한이 마지막이다.
- **GIL을 쥔 정지의 진단:** 600 s 진단은 Python watchdog이 하므로, GIL을 쥔 정지에서는 진단이 없다. 1,200 s C 타이머의 덤프와 종료만 남는다(설계 O-1).
- **B08:** phase가 TQL 정리의 faulthandler보다 짧으면 watchdog이 먼저(exit 8) 끝낸다. 기본값에서는 둘 다 1,200 s라 어느 쪽이 먼저인지는 정하지 않는다(관측 기록 1 P-2).
- **실패 경로 `os._exit`:** 일반 atexit을 건너뛴다. pytest-cov 보고는 그 전에 끝난다(A23). `coverage run` 방식이면 자료를 잃는다.
- **확인 범위:** 3.11 동작은 CI에서 처음 본다. 로컬은 3.13.1이다.

## 7. 추록(HEAVY 뒤, 판정 r4)

앞 본문은 HEAVY 전 그대로다. 아래가 덧붙이고 바로잡는다(봉인 추록 3).

- **새 행 A04c(54 node, A행 32):**
  - 시험이 `threading._register_atexit(go.set)`를 등록한 뒤 non-daemon 스레드를 시작한다. 그 스레드는 `go.wait()` 뒤 stdout에 `LATE-MARKER` 한 줄을 쓰고 영구 대기한다.
  - `go.set`은 guard의 `_at_exit`보다 먼저 돈다(역순). 그래서 그 줄은 pytest의 마지막 flush 뒤에 버퍼에 들어간다.
  - 기대: exit 7, 헤더 하나, 귀속 `test_case.py::test_x`, stdout 마지막 줄 = marker
  - guard가 `os._exit` 전에 flush하지 않으면(G5) 그 줄이 사라진다.
- **HEAVY 변이(봉인 사상 기준): 죽임 20/22.**
  - **G5**(flush 없음): 봉인 expect A04로는 생존이다. 시험 공백이고 등가 변이가 아니다. `python -m pytest`의 요약 줄은 pytest가 먼저 flush해서 A04가 가르지 못했다. A04c가 그 공백을 맡는다.
  - **G10**(logfinish 없음): 봉인 사상 G10 → B15가 틀렸다. 시험마다 logstart가 기준점을 다시 정한다.
    - 보조 실행(모듈 전체)에서는 A02·A04·A05·A25·A26·B06·B07이 죽였다.
    - 사후 정정 expect는 B06(단계)과 A25(귀속)다. 이 정정은 보조 실행 결과 뒤에 했다.
- **CRLF:** 새 모듈 53/53, TQL guard 모듈 13/13(HEAVY 전·중), A04c 포함 54/54(r2 뒤 단일 모듈 실행)
