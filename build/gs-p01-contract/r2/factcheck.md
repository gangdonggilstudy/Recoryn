FACTCHECK_R2: MISMATCH 5 / NOT_FOUND 1 / OVERSTATED 4 / MATCH 62

# GS-P01 계약 r2 사실 대조

- 대조 도중 r2가 갱신됐다(03:05~03:07, response.md 추가). 아래 판정은 **갱신본 기준**이다. raw sha256:
  - `r2/contract.md` 1da71df9…
  - `r2/cases.md` b3b49228…
  - `r2/response.md` d3922db8…
  - `r2/work/case-ids-r2.json` 312dad6f…
  - `r2/work/case_ids_r2.py` 2338150b…
- 갱신 전 판(contract 669bc431…, cases 96e3c81d…)에서 찾은 문제 가운데 세 가지는 갱신본에서 고쳐졌다. 이 셋은 MATCH로 셌다(§2 59~61).
  - Q4S의 inspection_error 제외와 ID 불일치
  - c 선행 근거의 `_update_controls` 귀속
  - response.md 부재
- 판정 입력 hash는 모두 맞았다(직접 sha256).
  - `decisions-r1.json` 512c4d51…(전체 일치)
  - `root-eval/eval.md` 71b7e3ac…
  - `gs-p01-obs1/severity-decision.json` da070656…
  - `gs-p01-obs1/report.md` 0e8b8803…
  - 재감사 414ae1d9…
  - r1 `contract-draft.md` 2cf88689…, `cases-draft.md` 9db1d73a…
- 기준
  - 작업 트리의 src·tests는 fb6c500과 같다(`git diff --quiet fb6c500 -- src tests`).
  - `cf1e561..fb6c500`의 src 차이는 0이다.
  - QTIMER 후보는 `git show 4d7b297:src/recoryn/ui/main.py`를 이 세션 scratchpad(저장소 밖)에 꺼내 읽었다.
- 방법
  - 정적 읽기, grep, sha256, `git show/log/diff`, `case-ids-r2.json`의 읽기 전용 JSON 집계만 했다.
  - `case_ids_r2.py`, pytest, probe, 변이는 실행하지 않았다. 쓰기는 이 파일 하나다.
- 판정 기준: 행 번호는 ±2를 허용했다. 따옴표 안 문구는 바이트 단위 `grep -F`로 대조했다.

## 1. 문제 항목

| # | 파일:행 | 문장 일부 | 판정 | 원문 근거 | 바로잡을 제안 |
| --- | --- | --- | --- | --- | --- |
| P1 | `cases.md:93`·`:122`, `contract.md:204`(GD-22a "유일한 검출 변이") | L13 "key에서 session_id를 뺀 변이는 0.04다", "M17: 캐시 key에서 session_id 제거 → L13" | MISMATCH | epoch는 `_begin_epoch`가 track마다 새 `uuid.uuid4().hex`로 만든다(`app/recording.py:260-264`). `start()`도 이 경로를 탄다(`:255-258`). 새 녹음마다 새 `RecordingService`가 생긴다(`app/desktop.py:130`). 그래서 session_id를 빼도 새 녹음의 key `(epochs)`는 이전 key와 다르고, 변이는 "key 다름" 분기를 탄다. 그 분기가 0이면 정답과 같은 0.01이 되어 L13으로 검출되지 않는다. GD-15a (a)·(b)를 따르면 0.05 이상이다. 0.04(캐시 previous 0.03 + 0.01)는 key 비교 자체를 없애 항상 캐시를 쓰는 변이에서만 나온다 | M17을 "busy·실패 때 key 비교 없이 캐시 previous 사용"처럼 0.04가 실제로 나오는 변이로 다시 정의한다. 또는 기대값을 "key 다름 분기 규칙(GD-15a)에 따름"으로 조건부로 적는다. GD-22a의 "유일한 검출 변이" 주장은 M17에 대해서는 보류한다 |
| P2 | `contract.md:169` (oracle 사용처 `cases.md:158`, 참조 `contract.md:178`) | Task 규칙 "① `getattr(error, "code", None)` ② … SAFE_CODES 안이면 그 code ③ 그 밖은 `OPERATION_FAILED_MEDIA_PRESERVED`" | MISMATCH | `tasks.py:74-83`: ①의 `.code` 속성도 str이고 `SAFE_CODES` 안일 때만 남는다(`:82-83`). ②가 성립하면 ①을 덮어쓴다(`:81`). 요약대로 읽으면 `.code="임의 문자열"`이 ①로 통과한다. r2 조사 `research/unit-c.md` §4.3 3단계 "code가 str가 아니거나 SAFE_CODES 밖이면"이 정확하다. C-O4가 이 규칙을 "같은 객체"로 재사용하고 cases가 이 손 표를 oracle로 쓰므로 영향이 있다 | ③을 "최종 code가 str가 아니거나 `SAFE_CODES` 밖이면 `OPERATION_FAILED_MEDIA_PRESERVED`(①의 `.code`도 이 검사를 거침, ②가 ①을 덮음)"로 고친다 |
| P3 | `contract.md:78` | "오류를 세우는 곳은 view·명령 응답의 오류(`:1555`)" | MISMATCH(경미) | view 응답은 `privacy.py:1523-1545`에서 처리를 끝내고 return한다. 오류는 `PrivacyView` unavailable로 바뀌고 `_status_errors`에 들어가지 않는다. `:1555`에 오는 것은 view가 아닌 명령(proposal·committed·key 등) 응답뿐이다. 쓰기 지점이 `:1555`·`:1584`·`:1734` 세 곳이라는 점은 맞다 | "명령 응답의 오류(`:1555`)"로 고친다 |
| P4 | `contract.md:204` | GD-22a 단위 열 "a·b·c" | MISMATCH(경미) | 같은 행 선택지에는 b(M17~M24)와 c(MG10·MG11·MO-12·MLT-1)만 있다. `cases.md:38`의 a 권고 후보도 "—"다 | 단위 열을 "b·c"로 고친다 |
| P5 | `response.md:57` | c 증감 "+9 G05(4결과×A2 8 + 재시도 4 − r1 3)" | MISMATCH(경미, 표기) | 산술(8+4−3=9)은 맞다. 그러나 같은 문서군에서 A2는 "표시 중·tick 재주장" alert 동치류다(`cases.md:147`). G05 8행은 alert{A0, A1}이고 A2를 쓰지 않는다(`cases.md:142`, JSON `GSP01C-G05-{A0,A1}-…`). 읽는 사람이 A2 동치류로 오해할 수 있다 | "4결과 × alert{A0, A1} 8"로 고친다 |
| P6 | `contract.md:15` | "핵심 사실은 내가 원문 행으로 다시 확인했다(report.md "직접 확인한 것")" | NOT_FOUND | `r2/report.md`가 아직 없다(갱신 뒤에도 `ls` 없음). `r2/work/report-body.md`만 있다. `build/gs-p01-contract/report.md:40`의 "직접 확인한 것"은 r1 보고서(r2 이전)다 | r2 report.md를 조립한 뒤 다시 대조한다. 또는 경로를 `work/report-body.md`나 정식 r2 보고서로 명시한다 |
| P7 | `contract.md:38`·`:111-114`, `cases.md:20`, `response.md:44`·`:46` | "M1·M2·M9는 … OBS1-FIX 소관이 됐다", "아래도 OBS1-FIX 몫이다", "R1 15행, R1 다른 호출처 5행, Q6 2행은 … OBS1-FIX의 회귀 행으로 옮겼다" | OVERSTATED | `severity-decision.json`에 있는 것은 단위 분리(`:7`), 수정 원칙과 회귀 행 원칙(`:8-13`, "fail on BASE … natural .tmp- residue rows"), "GS-P01b no longer contains OBS-1"(`:14`)뿐이다. 변이와 R1·Q6 행을 어디로 보낼지는 없다. OBS1-FIX 경우의 수는 "그 단위 계약이 정함"(`contract.md:52`)이다. `cases.md:43`·`response.md:46`도 root 확인 사항이라고 했다. 덧붙임: r1에서 M2가 검출해야 할 행은 "RO2T1 R1(A·P), Q5"다(`cases-draft.md:251`). Q5는 b에 남았으므로(`cases.md:83`) b의 Q5를 죽이는 필수 변이가 없다 | "OBS1-FIX로 넘기기를 제안한다(OBS1-FIX 계약과 root 확인 필요)"로 바꾼다. Q5를 b에 둘지, b에 Q5 검출 필수 변이를 둘지 적는다 |
| P8 | `contract.md:168` | "`_delete_result`의 대기·행 없음 …과 NOT_FOUND …, 재시도 결과(`_retry_done`의 `:1293`·`:1297`)는 `_announce`를 쓴다. alert 표시 중이면 결과가 어디에도 남지 않는다." | OVERSTATED | `_announce`를 쓴다는 앞 문장은 맞다. 뒤 문장은 대기·행 없음과 NOT_FOUND 두 분기에만 맞는다(eval GD-10 범위). 재시도 완료는 `_completion_note`(`main.py:1290-1293`)가 `_render_pending`(`:1294`→`:1158`)을 거쳐 `deletion_status`에 남는다(`:1195`·`:1221`). 재시도 실패는 `_show_pending_deletions(announce=True)`(`:1297`)가 문구를 `deletion_status`에 먼저 넣는다(`:1218`·`:1221`) | 뒤 문장을 둘로 나눈다. "대기·행 없음과 NOT_FOUND 결과는 alert 표시 중이면 어디에도 남지 않는다. 재시도 결과는 `deletion_status`에 남는다" |
| P9 | `contract.md:30` | GD-14 "정지 허용(C-A)은 OBS1-FIX 수정 원칙과 같다" | OVERSTATED(경미) | r1 C-A(`contract-draft.md:110`)는 "녹음·장치·재개 = 비활성"이다. OBS1 원칙(`severity-decision.json:10`)은 "stop/pause stay enabled"다. `pause_button`은 일시정지·재개 토글 하나다(`main.py:494`, `pause_resume` `:568-580`). 그래서 PAUSED에서 재개를 활성으로 둘지가 둘 사이에서 다를 수 있다. 정지 허용 부분은 같다 | "정지 허용은 같다. 일시정지·재개 토글의 실패 시 활성 여부는 OBS1-FIX 계약이 정한다"로 고친다 |
| P10 | `contract.md:212` (관련 `response.md:67`) | OBS-3 "decisions scope: ai_bridge 부분은 G11b 관찰. content 부분은 G-P12c 범위를 넓히거나 새 관찰 행(eval R2)" | OVERSTATED(경미, 귀속) | `decisions-r1.json:38`은 "OBS-3/4 belong to ai_bridge (G11b) observations"로, OBS-3을 나누지 않았다. content 부분을 따로 처리하자는 것은 eval R2(`eval.md:87`)의 권고이고, root가 이를 채택했다는 기록은 없다 | "decisions는 OBS-3/4를 G11b 관찰로 귀속했다. `content.py:311` 부분은 G11b 파일이 아니므로 eval R2 방식을 root에 확인 요청한다"로 귀속을 나눠 적는다 |

## 2. MATCH 요약

| # | 위치(r2) | 확인 내용 | 원문 근거 |
| --- | --- | --- | --- |
| 1 | contract:11 | decisions hash, 18 채택, 4 변경(GD-10·11·21·22), F1~F8 구현 전 수정 | `decisions-r1.json:10-36` |
| 2 | contract:12 | AGREE 18 / DISAGREE 4 / 사실 오류 8, R1~R9 | `eval.md:1`, §3 |
| 3 | contract:13·:104-105 | OBS1 hash, S1, OBS1-SEVERITY-R1, 2026-12-22T18:00:53Z, REPRODUCED 10/10, 주입 2 + 실제 `.tmp-` 2, BASE·fb6c500·후보 사본 | `severity-decision.json:2-6`, `obs1/report.md:1`·§1 |
| 4 | contract:14 | 재감사 414ae1d9…, 배정표 543행 ② | sha256, `assignments.md:543` |
| 5 | contract:17 | fb6c500 = TEST-G16S-AUDIT-01 공개, `cf1e561..fb6c500` src 0 | fleet 350행, `git diff --stat` 빈 출력 |
| 6 | contract:17·:117·:223 | 4d7b297 parent fb6c500, `task/priv-qtimer-s3-publish`, 4파일. 이동은 HEAD 475~1481 +3, 1488~ +7 | `git log`, `git diff -U0 fb6c500 4d7b297`(hunk 469·474·1482·1487) |
| 7 | contract:64-65 | QTIMER 검토 닫힘(pB ACCEPTABLE, p8 문서 R2 ACCEPTABLE), 후보 4파일, fleet 352행 | `fleet-events.log:352` |
| 8 | contract:5 | 배정 r6b GS-P01-CONTRACT-R2 | `d06-onboarding/assign-r6b-p9-sent.jsonl` assignment 필드 |
| 9 | contract:23 | GD-01~07 채택. GD-03 key 저장 오류 조건, GD-06 L≥3 미검증 + seed 행 | `eval.md:17`·`:20` |
| 10 | contract:24·:182 | GD-08 조건(결과 영역 수명) | `eval.md:22` |
| 11 | contract:25·:178 | GD-09 조건(두 code 정확 일치, 나머지 Task 규칙, K1×F2). F3 | `eval.md:23`·`:61`, `s3-bundle-plan.md:32` "필요 시 Task 안전 코드 목록" |
| 12 | contract:26·:181 | GD-10 제품 변경(alert 중 삭제 결과를 결과 영역에) | `decisions-r1.json:31`, `eval.md:24` |
| 13 | contract:27·:180·:183 | GD-11 S1, 경로 6곳(`:530`·`:561`·`:807`·`:899`·`:971`·`:997`), 전원·즉시 안내 제외(`:434`·`:436`·`:542`·`:1466`) | `decisions-r1.json:32`, `eval.md:25` |
| 14 | contract:28-29·:32·:34·:36 | GD-12, GD-13(main.py 안, P10 추출, F2), GD-16, GD-18, GD-20 | `eval.md:26-27`·`:30`·`:32`·`:34` |
| 15 | contract:31·:143 | GD-15 조건(key (session_id, epochs), L11 의미) | `eval.md:29` |
| 16 | contract:33·:131-135 | GD-17 조건 4개(직렬 `_inventory_pool`·shutdown 대기, 대기 표시, 닫기 guard, 명시 상세 경쟁). 근거를 R2-O2 행으로 고침 | `eval.md:31`, `s3-bundle-plan.md:33` |
| 17 | contract:35 | GD-19 → OBS-1 S1 분리, b에서 OBS-1 제외 | `severity-decision.json:7`·`:14`. 실행은 root 하위 에이전트 2회 + p8 8회(`obs1/report.md:7-14`) |
| 18 | contract:37·:100 | GD-21 3단위, a 독립. OBS1-FIX를 b 앞에 둔 근거는 severity의 "split out of GS-P01b and prioritised" | `decisions-r1.json:33`, `severity-decision.json:7` |
| 19 | contract:38, cases:43 | 필수 29 = 24 + M4·M5·M6·M7·M9 | `decisions-r1.json:34`, `cases-draft.md:229` |
| 20 | contract:106-110 | OBS1-FIX 단위명, 작성 p8, 비작성자 pB 또는 pA, base QTIMER publish commit, 수정 원칙 3개 | `severity-decision.json:7-11` |
| 21 | contract:112-113, cases:17·:20 | 옮긴 행 수 R1 15 + 다른 호출처 5 = 20, Q6 2(r1 수치와 같음) | `cases-draft.md:126-127`·`:166` |
| 22 | contract:77·:94, cases:67 | F1: refresh는 `_action(k,"refresh")`, `_action`이 `:1682`에서 pop, `_refresh` 호출처 0 | `privacy.py:893-895`·`:1682`·`:1718-1720`, src·tests grep 0 |
| 23 | contract:131-132 | F4: "직접" 호출 0으로 좁히고 남는 GUI 읽기 G1~G8을 명시 | `eval.md:62`, `main.py:206`·`:571`·`:700`·`:755`·`:895`·`:967`·`:1418`·`:1436` |
| 24 | contract:178-179, cases:140 | F5: C-O4b 별도 조항(success 경로), K1×{A0,A1}×F2 2행 | `eval.md:63`, JSON O1 K1 14행 |
| 25 | contract:64-65 | F6 선행 상태 갱신 | `eval.md:64` |
| 26 | cases:97-98·:107 | F7: FIFO 제외 사유(직렬 pool, 추론 표시)와 동기 C 경로 Q4S | `eval.md:65`, `main.py:164-165` |
| 27 | contract:142, cases:82 | F8: C-R9(`_render_sessions` except에 sqlite3.Error), R8 3행 유지 | `eval.md:66`, `main.py:700-705` |
| 28 | cases:9·:52-56 | a 276 = G2A 168 + G2B 90(3×2×15) + G2C 10 + G2S 8 | JSON counts |
| 29 | cases:10·:82-87 | b 122 = T1 75(15+6+4+6+8+1+18+3+8+6) + T2 23(3+3+2+2+2+2+2+3+2+1+1) + L 13 + C16P 8 + C16W 3 | JSON(ID 접두별 집계) |
| 30 | cases:11·:140-144 | c 69 = O1 35(16+12+2+3+2) + LT 8 + G05 12(8+4) + S1 14(7×2) | JSON |
| 31 | cases:12 | 합계 467, ID 467개 모두 유일 | JSON, `set` 크기 |
| 32 | cases:15-18 | r1 407 = a 238(168+60+10) + b 133(94+16+12+8+3) + c 36(3+33). +60 = +38 −11 +33. b는 −22 +11, c는 +2+8+9+14 | `cases-draft.md:30-40`, 산술 |
| 33 | cases:21·:58 | 대안 L=3 872 | JSON `alternatives.G2A_L3_X1_X4` |
| 34 | cases:55 | G2S seed{101,202,303,404}, 길이 8. 시작(홀수 N0)·fact(<300 F1)를 seed로 고정, 같은 제외 규칙 | `case_ids_r2.py` G2S 블록 |
| 35 | cases:36-41 | 필수 26 = a 6 + b 11 + c 9(29에서 M1·M2·M9를 뺀 집합과 같음). 권고 12 = 8 + 4, 26 → 38 | 집합 대조 |
| 36 | contract:75 | status를 사실로 다시 쓰는 곳 `:1544`. `:1026-1039`·`:1052-1054`·`:911-914`는 `_show_scope`(`:1510-1512`, `-> str`) 반환값을 버림 | `privacy.py` 해당 행 |
| 37 | contract:76·:87 | `selection_pending` `:1041-1050`, "선택 갱신 중 — 전송 불가", `:1076` 문구, `:1543-1544` | `privacy.py`(바이트 일치) |
| 38 | contract:77 | `_changed` `:1172-1180`, pop `:1176`, `_action` `:1682` | `privacy.py` |
| 39 | contract:78 | `:1584`·`:1734`, `VAULT_WRITE_FAILED` 시험 `test_privacy_ui.py:233-237` | 해당 행 |
| 40 | contract:79·:194 | 명령 응답은 세대·nonce가 맞을 때만 적용(`:1546-1550`). 콤보는 세대·nonce를 바꾸지 않음(GD-23 B 근거) | `_command_nonces` 쓰기는 `:1175`·`:1681`뿐, 세대 증가는 `:1030`뿐 |
| 41 | contract:80 | ④ probe `g02b01_library_{stt,summary}.immediate` = "동의 활성…"·"… / 만료 …" | `gs-p01-reaudit/evidence/probe-probe-head.json` |
| 42 | contract:91 | `_changed`→`invalidate_kind` `:1178`, `read_view`의 `revoke_pending` `:350` | `privacy.py:349-350`·`:1178` |
| 43 | cases:69 | ACTION_PENDING `:1732`·`:1716` 문구 | `privacy.py` |
| 44 | contract:119 | 494342a의 try `:771-782`, except `(KeyError, ValueError, OSError)`, `:794`는 try 뒤, `_observe_pending` `:1066`은 sqlite3.Error를 잡음 | `main.py`, `git log -S` → 494342a |
| 45 | contract:120 | inspection_error `:758-763`, DIRECTORY_ONLY `:765-770`: 동기 표시·패널 비활성·return | `main.py:758-770` |
| 46 | contract:121·:137 | `_tick` 순서: `:1418` → alert `:1419-1421` → 녹음 `:1422-1447`(`:1436` chunks) → 미터 → 삭제 대기 | `main.py:1411-1454` |
| 47 | contract:122 | `_inventory_pool`은 `QThreadPool`, `setMaxThreadCount(1)` `:164-165`, shutdown `waitForDone()` `:1491` | `main.py` |
| 48 | contract:123·:133 | 건강 상세 대기 문구 `:818`, 세대로 늦은 결과 폐기 | `main.py:814-832` |
| 49 | contract:124 | `content.py:311` 선대입, `ai_bridge.py:1388-1390` `_last_snapshot` | 해당 행 |
| 50 | contract:125 | busy → `chunks=[]`(`:1436`), 녹음 없으면 갱신 없음, `desktop.py:88` epoch 표현 | 해당 행 |
| 51 | contract:44·:136 | `:776-777` 주석, C-R2 문구 `:779-781`, 계획 R2-O2 "손상 이력을 허용으로 처리하면 안 된다" | `main.py`, `s3-bundle-plan.md:33`(바이트 일치) |
| 52 | contract:138·:144 | `pause_resume` `:571`, done `:895`·`:967`. C-16c 문구와 우선순위 | `main.py`, `status.py:28-38` |
| 53 | contract:154·:195 | HEAD `:472-480`·`:478`, guard `:1187-1191`, Q `:481`, failure guard `Q:476-477`. **success guard는 `done(result)` 뒤 두 줄(`_update_controls`·`_drain_power`)만 감쌈** `Q:469-471` | `main.py`, 4d7b297 main.py 464-481 |
| 54 | contract:155·:198 | `_health`는 `start()`에서만 비워짐(`desktop.py:124-126`), tick 재주장 `:1419-1421`. **`_alert_text`는 초기화 `:162` 외에는 `:1457`에서만 쓰고 지우는 곳이 없음** | `desktop.py:126`(clear 유일), `main.py` grep(`:162`·`:1189`·`:1457`) |
| 55 | contract:160-165 | 6경로 HEAD→Q 행(530→533, 561→564, 807→810, 899→902, 971→974, 997→1000)과 문구. REFUSAL 동기 `recover_selected` `:864-866`(busy 검사 없음, 같은 `:807`). FINALIZED 3변형 | `main.py`, Q grep, 바이트 일치 |
| 56 | contract:167·:176 | 삭제 `:1025`, 실패 뒤 재조회 0, `desktop.py:296` `RecordingError("CAPTURE_ACK_PENDING")`(close→`_close_sources`), "ACK_PENDING" 단언 `test_desktop_independent.py:691`·`:531`, `test_desktop_ui.py:67-68` | 해당 행 |
| 57 | contract:182·:195 | LT-A 위험: success에서 `done` 뒤 `_drain_power`가 `operation`을 다시 시작함 | `main.py:442-452`, Q:469-471 |
| 58 | 기타 인용 | 아래 표 아래 목록 참고 | 각 원문 |
| 59 | cases:83·:98·:108, `case_ids_r2.py` T2 | (갱신으로 해소) Q4S 2행 = DIRECTORY_ONLY × 늦은 B{성공, 실패}, inspection_error는 같은 동기 분기라 제외. JSON ID `GSP01B-Q4S-directory-only-{late-ok,late-fail}`와 일치 | JSON T2 |
| 60 | contract:54·:150 | (갱신으로 해소) c의 선행 근거를 "OBS1-FIX의 `_update_controls` 안전화와 b의 C-R9"로 나눔. `refresh_sessions`→`_render_sessions` `:614` | `main.py:614`·`:700-701`·`:737` |
| 61 | contract:7, cases:19, response §3 | (갱신으로 해소) response.md가 있다. §3 분모 대조는 a +30+8, b 133(94+16+12+11)→122, c 36(33+3)→69, 합 +60으로 산술이 맞다(표기 문제는 P5) | `response.md:49-60` |
| 62 | cases:99-102 | QG·Q1S·Q9 기대가 C-R1b(같은 선택은 대기 문구 없음)·C-R1c·C-R1(제어 pool 미사용)과 맞고, JSON ID(`QG-closing-requested/destroyed`, `Q1S-…`, `Q9-…`)와 일치 | contract:131-134, JSON T2 |

MATCH 58번 "기타 인용"에 묶은 항목은 다음과 같다.

- `SAFE_CODES`에 두 삭제 이력 code가 없음(`tasks.py:20-60`)
- 두 code의 실제 형: `deletion_history.py:41` ValidationError, `library.py:3397` StateConflict
- `_REFUSALS` 6종
- g05 `:454`가 삭제·재시도 결과를 같은 규칙으로 묶음
- GD-10a +4행
- `SEnv.audit()` 방식(`test_device_policy_ui.py:264-275`)
- QT-S3-01~08 존재와 QT-S3-05/06의 경고 code
- 기존 시험 ID G04-U2·U5·U7, G05-FIX1-0006~0008, FIX2-0000~0003 존재
- 시험 행 `test_track_health_ui.py:292-300`, `test_recovery_ui.py:432`·`:675-703`, `test_blocked_reason_ui.py:782-799`, `test_privacy_ui.py:292`·`:307`·`:435`
- warning 접근성 이름 "경고 및 처리 결과"(`main.py:291`)
- fleet 352행, 배정표 544 GS-P04b
- eval R1~R9 반영: U2 뒤 공개, G-P16b → P10, 단위별 cases, 지역 source, 60초·2프로세스

## 3. 확인하지 못한 범위

- `[조사]`나 추론으로 표시된 주장은 행 위치만 확인하고 실제 동작은 보지 않았다. 대상은 다음과 같다.
  - Qt 같은 priority FIFO
  - AP-2에서 기존 시험이 실제로 실패하는지
  - α-R의 오래된 대기 목록(GD-09a)
  - LT-B′
  - 같은 key 안에서 previous가 변하지 않는다는 주장
- 변이 검출 주장은 P1(M17)만 깊게 봤다. 다음 주장의 검출 행은 검토하지 않았다.
  - M18~M24, MG10, MG11, MO-12, MLT-1, MLT-3, M6b
  - M5의 "worker 안에서는 동치"
- r1에서 그대로 가져온 행은 eval이 이미 확인했으므로 다시 전수하지 않았다. 대상은 L01~L10 기대값, R2~R10의 예외·상태 조합, G02B 기존 시험 ID 범위, `test_consent_scope_ui.py` 행 번호다.
- 조사·작업 파일은 P1·P2 근거에 필요한 절만 읽었다. 대상은 r2 `research/unit-b.md`·`unit-c.md`, `work/unit-*.md`, `work/report-body.md`다.
- "r7 재개 뒤 OBS-1 분리 지시를 반영했다"(contract:5)는 지시문 원본을 찾지 못했다. 배정 jsonl 본문이 이 콘솔에서 깨져 읽혔다. severity-decision.json과 fleet 355행으로 갈음했다.
- r2 본문에는 `docs/testing/gs11-deletion-history-scale-cases.md` 인용이 없어 대조하지 않았다.
- r2 파일은 대조 중에도 갱신됐다. 이 판정은 위 hash에만 유효하다. r2 report.md가 조립되면 P6을 다시 봐야 한다.
- 실행 확인은 0이다. pytest, probe, 변이, `case_ids_r2.py`를 돌리지 않았다. 분모는 저장된 JSON과 스크립트 소스를 읽어서 대조했다.
