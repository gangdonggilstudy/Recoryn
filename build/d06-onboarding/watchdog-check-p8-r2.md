CLOSED 2/2 — D06WD-01(기록 시각 추정)과 D06WD-02(최상위 status D04 잔존)의 정정이 영수증·mtime·실제 상태와 일치한다. 정정 뒤 새 기록도 실제 시각을 쓴다. 남은 관찰 2건은 발견이 아니다(§3).

# D06-WATCHDOG-CHECK-R2 — D06WD-01/02 정정 재확인

- 배정: r2(A). 영수증은 `build/d06-onboarding/assign-r2-p8-sent.jsonl`, 전송 2026-12-22T14:13:55.64Z, sha256 `267786a4def204e2…`.
- 확인자: rcy-claude-p8(w5:p8, Claude). 정정자: rcy-claude04(w5:pC). 원 발견은 r1(`watchdog-check-p8.md`, 수정하지 않음)에 있다.
- 이 (A) 항목은 하위 에이전트 없이 직접 확인했다.
- D06 예외: 같은 모델 사이의 확인이며, 인간 전문가나 실장비 검증을 대체하지 않는다.
- 확인 시각: 2026-12-22T14:15:26Z 이후(UTC, `date -u`).
- 방법: 읽기 전용이다. 대상은 `orchestrator-current.json`(`record_corrections`, `status`, `updated_at`, `directive_D06`, `directive_D07`), `fleet-events.log` 334~337행, `assign-r1-sent.jsonl`, `d07-supplement-sent.jsonl`, `assign-r2-p8-sent.jsonl`의 `at` 값과 mtime, 그리고 Win32_Process 조회(exact25 QA 실행 여부)다.

## 1. 대조

| # | 정정 주장(`record_corrections.fixes`·CORRECTION 줄) | 실제 근거 | 판정 |
|---|---|---|---|
| 1 | 334행 ASSIGN의 표기 14:05Z → 실제 전송 13:56:48~13:56:49Z | `assign-r1-sent.jsonl`의 `at` 4건: 13:56:48.452Z(pB), 13:56:48.792Z(pA), 13:56:49.127Z(p8), 13:56:49.464Z(p9) | 일치 |
| 2 | 그 기록을 쓴 시각 13:57:01Z | r1에서 잰 `fleet-events.log`·`orchestrator-current.json` mtime이 22:57:01.01 +0900 = 13:57:01Z | 일치 |
| 3 | 335행 D07 PROGRESS의 표기 14:15Z → 실제 보충 전송 14:00:02~14:00:10Z | `d07-supplement-sent.jsonl`의 `at` 4건: 14:00:02.340Z(pB), 14:00:09.688Z(pA), 14:00:10.030Z(p8), 14:00:10.383Z(p9). 4건의 sha256은 모두 `a18c71d4c46ef37b…`로 같은 본문이다. 파일 mtime 23:00:10.38 +0900 = 14:00:10.38Z. `directive_D07.delivered`도 같은 범위를 적었다 | 일치 |
| 4 | CORRECTION 줄(336행)이 "두 이전 줄"을 정정 | 바로 앞 두 줄이 334행(ASSIGN, 14:05Z)과 335행(D07 PROGRESS, 14:15Z)이다. 원 줄은 고치지 않고 뒤에 정정 줄을 붙였다(append-only) | 일치 |
| 5 | `updated_at`을 추정값으로 쓰지 않음 | 지금 `updated_at` 2026-12-22T14:14:04Z와 파일 mtime 23:14:04.84 +0900 = 14:14:04.84Z가 같다 | 일치 |
| 6 | 정정 뒤 새 기록은 실제 시각 | 337행 ASSIGN r2의 표기는 14:13:56Z다. 영수증 `at`은 14:13:55.64Z, `fleet-events.log` mtime은 14:13:56.03Z(마지막 쓰기)로 표기와 같다. `directive_D06.assignments_r2`의 "sent 14:13:55Z"도 영수증과 같다 | 일치 |
| 7 | 최상위 `status`를 D04 문구에서 D06/D07로 갱신 | 지금 값: "RUNNING(D06 all-Claude + D07 all workers/subagents) - HEAD=origin=cf1e561, CI 46933008670 success3; workers p8/p9/pA/pB assigned (assignments_r1); root exact25 QA (FIX-R15 + TEST-G16S-AUDIT-01) running". 아래 세 가지로 대조했다 | 일치 |
| 7a | HEAD=origin=cf1e561 | 로컬 `HEAD`와 `refs/remotes/origin/main`이 모두 `cf1e561f…`다. 원격은 네트워크 금지라 조회하지 않았다 | 로컬 일치 |
| 7b | CI 46933008670 success3 | 감시기 `status.json`의 run 46933008670은 completed/success이고, core 3.13, core 3.11, optional-runtime 3 job이 모두 success다. GitHub 직접 조회는 하지 않았다 | 기록 일치 |
| 7c | exact25 QA running | `qa_crlf_tree_v2.py …spec-exact25-r15-audit.json …qa-exact25-r1` 프로세스가 22:52:13 +0900(13:52:13Z)부터 살아 있고, 그 자식 pytest는 22:52:25 +0900부터 돌고 있다. `running`의 "started 13:52Z"와 같다 | 일치 |
| 8 | r1 관찰 2(`last-error.json`이 12-06 값으로 남음)의 기록 | `record_corrections.note`에 "current errors are check_error events after the latest started event (none since 13:50:50Z)"가 추가됐다. 이 확인자의 r1 관측(시작 뒤 `check_error` 0건)과 같다 | 반영됨 |

## 2. 판정

| ID | 원 심각도 | r2 판정 | 근거 |
|---|---|---|---|
| D06WD-01 | S3 | **CLOSED** | §1의 #1~#6. 추정 표기 2줄은 정정 줄 336행이 실제 영수증 값으로 바로잡았다. `updated_at`과 이후 새 기록은 실제 쓰기 시각과 같다 |
| D06WD-02 | S3 | **CLOSED** | §1의 #7, #7a~#7c. status가 D06/D07 기준이고, 담긴 사실이 로컬 Git, 감시기 기록, 실제 실행 중인 QA 프로세스와 같다 |

상태 전이는 OPEN(r1, p8) → FIXED(rcy-claude04, 14:13:20Z) → RECHECKED(이 r2, p8) → CLOSED다. CLOSED 기록과 배정표 연결은 root가 한다.

## 3. 관찰(발견 아님, 재개방 사유 아님)

1. **원 줄 334·335행의 추정 표기는 남아 있다.** append-only 정정이라 원 줄을 보존하는 것은 맞다. 다만 Maestryn이나 사람이 이 로그를 시각 순으로 읽는다면 336행 CORRECTION을 함께 적용해야 한다. Maestryn이 이 표기 시각을 정렬·신선도 판단에 쓰는지는 확인하지 않았다.
2. **`status`의 "workers p8/p9/pA/pB assigned (assignments_r1)"는 쓰는 순간 이미 조금 뒤처졌다.** status를 쓴 시각(14:14:04Z)은 p8 r2 전송(14:13:55Z) 뒤다. 틀린 말은 아니다(r1 배정이 있었다). 다음 갱신 때 "r1, p8 r2"로 적으면 더 정확하다.

## 4. 확인하지 못한 것

- `record_corrections.fixes` 셋째 항목의 과거 `updated_at` 값(14:15Z, 14:30Z)과 그 실제 쓰기 시각(~14:01Z, 14:12:39Z): 파일이 덮어써져 확인할 수 없다. 정정 주장 자체가 이 과거 값들이 추정이었음을 인정한다.
- CORRECTION 줄과 `record_corrections.at`의 14:13:20Z: 이후 쓰기(14:13:56Z) 때문에 mtime으로는 확인할 수 없다. 순서(337행 앞)만 맞다.
- GitHub CI와 원격 main 직접 조회(네트워크 금지).

## 5. 자기 점검

- 이 (A)에서 쓴 파일은 이 보고서 1개다. r1 파일, 기록 파일, 감시기, Git은 수정하지 않았다. 시험 실행과 herdr 사용은 0이다.
- 이 판정은 최종 승인이 아니다. 종결 기록은 root가 한다.
