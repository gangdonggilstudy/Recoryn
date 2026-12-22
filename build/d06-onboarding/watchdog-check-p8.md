CONFIRMED — D06 감시기 변경(설정 차이·스크립트 불변·PID 36348·heartbeat·events·WATCHER_START/RESUME·herdr 신원)이 실제 파일과 herdr 상태와 일치한다. 감시기 동작과 무관한 기록 발견 2건(S3, OPEN, root 소유)은 §4에 적었다.

# D06-WATCHDOG-CHECK-R1 — 감시기 설정 변경 독립 확인

- 배정: D06-WATCHDOG-CHECK-R1(root rcy-claude04가 2026-12-22T13:56:49Z에 전송). 산출물은 이 파일 하나다.
- 확인자: rcy-claude-p8(w5:p8, Claude). 변경 작성자: rcy-claude04(w5:pC). 작성 세션과 확인 세션이 다르다.
- 같은 pane, 다른 세션: 이전 w5:p8 Codex 세션이 D01 인계 검토(`build/d01-handoff-review/`, HP03)에서 이 감시기를 검토한 적이 있다. 이 세션은 그 대화가 아니다.
- D06 예외: 런북이 요구하는 Codex 독립 확인을 작성자가 아닌 Claude 세션의 확인으로 대신한다. 같은 모델(Claude) 사이의 확인이며, 인간 전문가나 실장비 검증을 대체하지 않는다.
- 기준: `D:/project/Maestryn/docs/runbooks/restart-recovery.md` v1.0의 "2. 각 오케스트레이터" 4단계와 "프로젝트별 감시기" 표의 Recoryn 행.
- 확인 시각: 2026-12-22T13:57Z~13:59:43Z(UTC, 시스템 `date -u`). 이 시각의 상태만 확인했고, 이후 변화는 보장하지 않는다.

## 1. 방법(읽기 전용)

- 파일 읽기: `config.json`, `config.before-d06.json`(비교용으로 `config.before-d02.json`, `config.before-codex-limit.json`도 봄), `process.json`, `status.json`(3회 표본), `events.jsonl`, `last-error.json`, `fleet-events.log`, `build/orchestrator-current.json`, 스크립트 원문, `docs/collaboration/orchestrator-handoff-d01.md` 167행.
- 해시와 시각: `sha256sum`, `stat`(mtime은 +0900 표기, UTC로 환산해 대조).
- 프로세스: PowerShell `Get-CimInstance Win32_Process`로 PID, 부모, 생성 시각, 명령줄을 조회했다.
- herdr 읽기: `herdr --skill`과 `herdr --help`, `herdr agent --help`를 먼저 읽었다. 그다음 `herdr agent list`를 1회, `herdr agent get`을 w5:pC/p8/p9/pA/pB에 각 1회 실행했다.
- 하지 않은 것: prompt, rename, send-keys, focus, 감시기 정지, 설정 변경, 시험 실행, 네트워크 조회(GitHub CI, `git ls-remote`), Maestryn 쪽 명령.

## 2. 항목별 대조

| # | 대상 | 기록·주장 | 실제 관측 | 판정 |
|---|---|---|---|---|
| 1 | 설정 차이 | worker_kind codex→claude, d06 메모 추가 | `diff` 결과는 두 곳뿐이다. 7행 `"worker_kind": "codex"`→`"claude"`, 그리고 19~20행에 `purpose` 끝 쉼표와 `"d06"` 키가 붙었다. enabled, root, root_kind, root_name, workers 4개, poll 60, ci_poll 300, cooldown 120, initial_checkpoint false는 그대로다 | 일치 |
| 2 | 백업이 실제 원본인가 | `config.before-d06.json` | sha256 `bb1e969520a2659c3695a3027d0ed4082c61aa216a84f45db3d40b830fb7fd6a`(708 B)이다. D01 인계서 167행의 config "708B raw `bb1e969520a2659c3…`"와 같고, `before-d02`·`before-codex-limit` 백업과도 같다. 새 `config.json`은 `c5cb7e68be7190f912b9054f2a01903d010f52ed5df27d4d632ce0f83b7da86f`(1004 B)다 | 일치 |
| 3 | 스크립트 불변 | sha256 4bda923f… | `4bda923f3264d42f822138040bca4e3cdc6528ab63b836533b0a3ec306ff93a3`(12876 B), mtime 2026-11-28 23:56:24 +0900이다. D01 인계서에 적힌 전체 hash와 같다 | 일치 |
| 4 | `config.json`의 d06 메모 내용 | "Identity uses pane IDs + root_name, not terminal IDs" | 스크립트 77~84행 `agent()`는 kind와 cwd를 검사하고, 168~170행은 claude root의 name을 검사한다. terminal_id는 읽지 않는다. 작업자는 pane, kind, cwd만 보고 name은 보지 않는다 | 일치 |
| 5 | 변경이 필요했는가 | worker_kind=claude | herdr에서 작업자 4개는 `agent=claude`다. 옛 값 codex로는 `agent()`가 예외를 내고 4개 모두 `unavailable`로 기록됐을 것이다(174~176행). 13:54:51Z 이벤트의 worker_states 4개가 `agent: claude`로 정상 기록됐으므로 새 값이 실제로 통과했다 | 일치 |
| 6 | 순서(런북 2단계) | 설정 수정 → 시작 → 확인 → 알림 | 백업 13:50:36.10Z, config 13:50:36.17Z, dry-run started 13:50:40.50Z, 본 실행 started 13:50:50.65Z, WATCHER_START·RESUME 13:52Z, 온보딩 전송 13:52:01Z 순서다. 신원을 맞춘 뒤 감시기를 켰다 | 일치 |
| 7 | `process.json` | PID 36348, started 13:50:50Z | `{"pid": 36348, "started_at": "2026-12-22T13:50:50.651178+00:00"}`이다. Win32_Process에서 36348은 살아 있고 부모는 11392다. 11392는 `.venv\Scripts\python.exe`이고 부모 13128은 종료됐다. 두 프로세스 모두 22:50:50 +0900에 생성됐고, 명령줄은 `"D:\project\Recoryn\.venv\Scripts\python.exe" D:/project/Recoryn/build/orchestrator-tools/recoryn_watchdog.py`다. `recoryn_watchdog` 명령줄을 가진 프로세스는 이 launcher+자식 1쌍뿐이다. `watchdog.lock`은 읽기가 막혀 있어 잠금이 유지되고 있다 | 일치 |
| 8 | 옛 PID | 15996은 재부팅으로 종료 | PID 15996과 dry-run PID 27932는 존재하지 않는다 | 일치 |
| 9 | heartbeat 신선도 | `status.json observed_at` | 표본 3회: 13:56:53.07Z, 13:57:53.14Z, 13:58:53.20Z(약 60 s 간격). 13:59:37Z 기준 나이는 44 s다. `pid` 36348, `root_kind` claude, `root_name` rcy-claude04, `direct_git_product_assignment_writes` false, `approval_ui_input` false | 일치 |
| 10 | 오류 0 | "no new error" | `check_error` 이벤트는 전체 2건이고, 마지막은 2026-12-06T09:20:15Z다. 13:50:50Z 시작 이후에는 0건이다. `watchdog.stderr.log`와 `stdout.log`는 0 B다. `last-error.json`은 12-06 값 그대로다(§5 관찰 2) | 일치 |
| 11 | `events.jsonl`의 12-22 기록 | started와 dry-run | 12-22 이벤트는 4건이다. ① 13:50:40.50Z `started` pid 27932 once=true dry_run=true. ② 13:50:50.65Z `started` pid 36348 once=false dry_run=false. ③ 13:54:51.29Z `wake_attempt`. ④ 13:54:51.63Z `herdr_wake_sent`. ③④에서 작업자 4개는 claude/done이고 이름은 rcy-claude-p8/p9/pa/pb다. receipt의 대상은 w5:pC rcy-claude04, cwd `D:\project\Recoryn`이다. ACK 4건이 13:53:47~13:54:00Z에 쓰인 뒤 root를 한 번 깨웠고, 이는 설계대로다 | 일치 |
| 12 | `directive_D06.watchdog.dry_run` | "root rcy-claude04 working, 4 workers claude idle, CI cf1e561 success" | 파일로 확인되는 것은 `started` 이벤트뿐이다. dry-run은 깨우지 않으면 `status.json`도 이벤트도 쓰지 않는다(193~196, 211행). `check_error`가 없으므로 root의 kind, cwd, name 검사는 통과했다. "작업자 idle"과 "root working"은 화면 출력에만 있어 확인하지 못했다. `dry_run_would_wake` 이벤트가 없다는 점은 root가 idle/done이 아니었다는 주장과 모순되지 않는다 | 부분 확인 |
| 13 | `directive_D06.watchdog.started` | launcher 11392 → 36348, 13:50:50Z, heartbeat 13:50:51Z | PID, 부모, 시각은 일치한다. 첫 heartbeat 13:50:51Z는 `status.json`이 덮어써져 확인할 수 없다 | 일치(heartbeat 시각은 확인 불가) |
| 14 | `directive_D06.watchdog.config_change` | worker_kind와 d06 메모, 백업, 4bda923f | #1~#3과 같다 | 일치 |
| 15 | 최상위 `watchdog` 항목 | pid, launcher_pid, started, cmdline, root, workers, worker_kind, previous | 모두 #7·#8·herdr 관측과 같다. cmdline의 따옴표·경로 구분자 표기 차이만 있고 의미는 같다 | 일치 |
| 16 | `state_at_resume.identity` | root term_66339167ffcffa, p8 term_66339167fd17d8, p9 term_66339167ffcc79, pA term_6633916802727b, pB term_66339168053d2c | `herdr agent get`의 terminal_id 5개가 모두 같다. 이름은 rcy-claude04, rcy-claude-p8, rcy-claude-p9, rcy-claude-pa, rcy-claude-pb이고 모두 agent claude, cwd `D:\project\Recoryn`이다. 기록의 "unnamed"는 재개 시점 서술이고, 뒤의 `onboarding.names`가 rename을 기록한다 | 일치 |
| 17 | `fleet-events.log` 332행 WATCHER_START | "dead(reboot 2026-12-12, old PID15996)→PID36348(launcher11392, worker_kind=claude, root w5:pC rcy-claude04) … 13:52Z" | #7·#8·#16과 같다. 시각 13:52Z는 시작(13:50:50Z) 뒤이고 온보딩(13:52:01Z)과 맞는다 | 일치 |
| 18 | `fleet-events.log` 333행 RESUME | "D06 all-Claude; watchdog PID36348; workers p8/p9/pA/pB onboarding next; TEST-G16S-AUDIT-01 author gate PASS, FIX-R15 PENDING" | PID가 같고, 두 단위 상태도 각 보고서의 머리 문구와 같다 | 일치 |
| 19 | 권한 기준(런북 2-1) | `authority`: rcy-claude04, w5:pC, claude | herdr w5:pC = rcy-claude04 claude다 | 일치 |
| 20 | 로컬 Git 기준 | HEAD = origin/main = cf1e561 | 로컬 `HEAD`와 `refs/remotes/origin/main`은 모두 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`다. 원격 ls-remote는 네트워크 금지라 실행하지 않았다 | 로컬만 일치 |

## 3. 런북 2단계 준수

1. 권한 기준 파일이 가리키는 pane·세션이 현재 root와 같다(#19).
2. 감시기 설정의 대상: pane은 그대로(w5:pC/p8/p9/pA/pB)이고, 바뀐 것은 kind다. 스크립트는 terminal을 쓰지 않으므로 terminal 값은 고칠 대상이 아니다(#1, #4, #5).
3. 새 PID, heartbeat, 오류 0을 확인했다(#7, #9, #10). Recoryn 행의 시작 방식과도 같다. venv python 명령줄, `watchdog.*.log` 리다이렉트 파일 생성이 맞고, `HERDR_ENV=1`이 아니면 스크립트가 144행에서 종료하는데 프로세스가 살아 있고 herdr 호출에 성공했다.
4. WATCHER_START와 RESUME 줄이 있다(#17, #18).

## 4. 발견(감시기 변경 범위 밖, 같은 기록 파일)

| ID | 심각도 | 위치 | 내용 | 근거 | 제안 |
|---|---|---|---|---|---|
| D06WD-01 | S3 / OPEN | `fleet-events.log` 334행 `RCY ASSIGN … 2026-12-22T14:05Z`, `orchestrator-current.json` `"updated_at": "2026-12-22T14:05Z"` | 기록 시각이 실제보다 약 8분 늦게(미래로) 적혀 있다 | `assign-r1-sent.jsonl`의 `at`은 13:56:48.45~13:56:49.46Z다. 두 파일의 mtime은 22:57:01 +0900(13:57:01Z)이다. 확인 시점 시스템 시각은 13:59:43Z로 아직 14:05Z 전이다 | root가 실제 전송 시각(13:56:49Z)과 기록 시각(13:57:01Z)으로 정정한다. 함대 알림 파일은 Maestryn이 읽으므로, 시각을 추정해 쓰지 말고 `date -u`나 영수증에서 옮긴다 |
| D06WD-02 | S3 / OPEN | `orchestrator-current.json` 최상위 `"status"` | 값이 "RUNNING(D04 codex-only) - D27 pushed cf1e561, CI pending; U2 stage 2 fix in progress"로 D06 이전 상태다 | 같은 파일의 `directive_D06`이 D04·D05를 대체했다. `status.json`의 CI는 run 46933008670 completed/success다 | D06 기준으로 갱신한다(예: RUNNING(D06 all-Claude), CI success, FIX-R15 exact25 QA 진행 중) |

두 건 모두 감시기의 대상 선택이나 깨우기 동작에는 영향이 없다. 그래서 첫 줄 판정은 감시기 변경에 대한 CONFIRMED로 두었다. 수정은 root가 하고, 닫기 전에 이 확인자가 재확인한다.

## 5. 관찰(발견 아님)

1. **독립 확인이 시작 뒤에 이뤄졌다.** 감시기는 13:50:50Z에 켜졌고 이 확인은 13:57Z 이후다. `directive_D06.watchdog.independent_check`에 "pending, after worker onboarding"으로 공개돼 있다. 런북은 확인 시점을 정하지 않는다. 시작 전후 사이에 보낸 것은 13:54:51Z의 root 깨우기 1회뿐이고, 대상은 맞았다(#11).
2. **`last-error.json`이 12-06 PermissionError로 남아 있다.** 스크립트는 이 파일을 지우지 않는다. 그래서 "오류 0" 판단은 `events.jsonl`의 시작 이후 `check_error` 0건으로 해야 한다. 파일만 보는 사람(지휘관, 사용자)은 현재 오류로 오해할 수 있다. 런북 Recoryn 행이나 `orchestrator-current.json`에 "옛 값"이라고 적어 두기를 권한다.
3. **작업자 신원 검사는 이름을 보지 않는다**(pane, kind, cwd만 본다). 같은 pane에 다른 Claude 세션이 들어와도 감지하지 못하지만, 런북 L29의 "pane ID로 지정" 원칙과 같은 설계다. root는 이름까지 검사한다.
4. `config.json`에 `codex_executable`이 남아 있다. root_kind=claude 경로(127행)에서는 쓰이지 않아 무해하다.

## 6. 확인하지 못한 것

- GitHub CI 결론(run 46933008670 success)과 원격 main: 네트워크 금지로 직접 조회하지 않았다. 감시기가 기록한 값을 읽었을 뿐이다.
- dry-run 화면 출력(root working, 작업자 idle)과 첫 heartbeat 13:50:51Z(#12, #13).
- Maestryn 쪽 `fleet.toml`, `maestryn status`/`doctor`, Maestryn pause/resume 상태: 배정 범위 밖이다.
- 감시기 프로세스의 환경 변수(HERDR_ENV) 직접 조회: 동작으로 추론했다(§3-3).
- 런북 "남은 확인"의 herdr만 재시작했을 때의 생존 여부: 이번 상황(PC 재부팅)과 다르다.

## 7. 자기 점검

- 쓴 파일은 이 보고서 1개다. 설정, 감시기, 배정표, Git, 다른 세션 산출물은 수정하지 않았다.
- herdr는 list/get과 도움말만 썼다.
- 시험·QA·네트워크 실행은 0이다. root의 exact25 QA 시간 측정에 영향을 줄 무거운 실행도 하지 않았다.
- 이 판정은 최종 승인이 아니다. 종결은 root가 한다.
