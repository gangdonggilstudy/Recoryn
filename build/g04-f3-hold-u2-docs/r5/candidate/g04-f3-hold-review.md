# G04-F3-HOLD U2 제품 검토 기록

이 단위는 runtime7·시험14·문서4=정확25파일이다(`fix-r22/spec-exact25-r22.json` e0fd033c…). 작성자 gate tree는 FIX-R17부터 main `ddbb909` 위에 만들었고, 공개 때 root가 그때의 main HEAD 위에 같은 25파일을 다시 얹는다(root 확인: `ddbb909` 이후 main·공개 대기 사슬과 겹침0, 2026-12-23T08:18:08Z). 이 판(r5)의 사실 기준은 main `8e4e533`이다. FIX-R15까지의 U2 실행 증거는 `cf1e561` 기준 그대로다. 구현은 단계①~④·FIX-R1~R13·FIX-R16~R22가 pA, FIX-R14·R15가 root(D05 직접 작성)다. 비작성자 제품 검토는 pB, 문서 초안 p9/검토 p8, 최종 판정/공개는 root다. 원 r1과 재확인 r2~r12는 서로 다른 후보 hash의 기록이며 원 S1/S2 발견·실패를 후속 판정으로 덮지 않는다. G04-F3-HOLD의 OPEN_S2는 공개 tree·같은 SHA CI 성공 뒤 다음 단위의 종결 기록 전까지 유지한다.

검토 세션 기록: r1~r6은 D04 당시 w5:pB의 Codex 세션이 썼다. r7~r12는 D06(2026-12-22)에 따라 같은 pane의 다른 세션인 Claude 세션 w5:pB가 썼다. r7이 본 변경의 작성자(R12/R13 pA, R14/R15 root)와 r8~r12가 본 FIX-R16~R22의 작성자(pA)는 모두 검토 세션과 다른 세션이다. 그러나 같은 모델(Claude) 사이의 검토는 D06 예외로 기록한다. 이 검토는 인간 전문가나 실장비 검증을 대체하지 않는다. 이 머리말의 초안 작성자도 같은 pane(w5:p9)의 다른 세션이다(final은 이전 Codex 세션, r3~r5는 D06 새 Claude 세션).

설계·선행 근거(모두 로컬 증거 경로는 inline code):

- 선택지 `build/g04-f3-hold-options/memo.md` 4cfe5f98…·root 결정 0f355ce2…: 관리 전용 connection/준비·게시 분리 방향 채택. 단순 상한 확대·내구성 완화가 아니다.
- 설계 `build/g04-f3-hold-design/design-r3.md` 7e29c700…·adopted cc33868e…: p9 작성, pB r1 7495ada8… HOLDD-01 → root 판정080c2086…/d3e2422f…의 전체 상한 표현 정정 → pB c4a16d01… RECHECKED. Δ 관리 기여와 전체 E_max 구분.
- U1 `build/g04-f3-hold-u1/report.md` 558ceddc… PARTIAL(pA), 비작성자 p8 `build/g04-f3-hold-u1-review/report.md` bd599b09… ACCEPTABLE, root 판정53a719f2…: F01/우선 grant/F02 두 순서/M9 수용·Δ1.5초, 전수 runtime/ACK/오류 입증은 후속.
- 범위 `build/g04-f3-hold-u2-scope/proposal-r2.md` 29eff15f…·adopted57c9d84e…: p9 작성, p8 r1 64f5e163… U2R-01 → fd49e2da… RECHECKED. U2-AM1은 기존 private 접점 관측 적응을 허용해 시험 파일 수를 늘린 root 결정이다.
- plan `build/g04-f3-hold-u2-plan-review/report.md`와 `recheck-r3.md` 0a0084ab…: pB 비작성자 검토, U2P-01 계획상 정정. plan r3 e00cb4f8…/r4 ed4a4f30…, U2PLAN04·U2OBS10의 BASE 손식 정정은 원 자료와 함께 보존했다.
- FIX-R5 작성자 `build/g04-f3-hold-u2-implementation/fix-r6/prior-submission/report.md` f706ed4e…·같은 폴더 `seal.json` 04a27072…·후보 `fix-r5/candidate/`15파일: LF/CRLF 신규89 PASS, CRLF 회귀2302 PASS/36 BASE 동일 FAIL, 민감4모듈CRLF1회288 PASS. 자기 최종 승인0이다. root가 r4 판정으로 제품 후보로 인수했다(`build/g04-f3-hold-u2-docs/final/root-final-intake.json`). FIX-R1~R4 제출과 각 실패·원문은 fix-r2~r5의 prior-submission 및 원 경로에 남아 있다.
- root의 두 시험 계약 결정은 `build/orchestrator-watchdog/fleet-events.log`의 `2026-12-03T02:32Z`와 `02:59Z` U2 VERDICT다. P10/P13/P14의 후속 조회는 재조정 후 진행/미확정 거부, P11 부정은 유지한다. 전역 진입은 target 단위 none/best_effort 명시 정책으로 하고 다른 target fence 때문에 전체 진입을 거부하지 않는다. 단순 관측 적응과 구별했다.
- 정확19 QA-R1 `build/g04-f3-hold-u2-qa/report-r1.md` 28788751…(p9 이전 Codex 세션): FAIL. 전체 31,328 = 24,834 PASS/6,150 FAIL/344 ERROR, coverage3종 FAIL, I10 FIFO gate FAIL. 이 실패가 FIX-R6 이후의 출발점이다.
- root 범위 개정·결정(`build/g04-f3-hold-u2-scope/`):
  - U2-AM2 `amendment-am2.json` bc49535c…(SEAL_CAPACITY 4→5)
  - U2-AM3 `amendment-am3.json` 61f38e0b…(외부 시험3 관측 적응, seal_phases 불변·정상 append 연결0 복원)
  - R7-DEAD-01 `decision-r7-dead-01.json` ecf079c4…(private dead code 삭제 채택, 적용은 FIX-R8)
  - U2-AM4 `amendment-am4.json` e6564d48…(외부 시험1 close ACK 관측 적응, R8HAND01, R8DIAG01)
  - R12-ACK01 `decision-r12-ack01.json` 460dd1b7…(비capture 조회의 query-only proof, capture 경로·GS02 계약 불변 조건)
  - R13HAND01 `decision-r13-hand01.json` 986ef0c0…(그 시험 계약 귀결, 엄격 경로 oracle 보존)
  - R16-RECHECK-R7 `decision-r16-recheck-r7.json` 75a575c6…(r7 발견 07~10·PERF-01 수락, FIX-R16 pA·r8 pB, 정확23 범위 유지)
  - R17-RECHECK-R8 `decision-r17-recheck-r8.json` 0cd21d61…(U2P-R-12 공개 차단 S2 수락: 읽기당 R 연결 비용을 줄이고 시험 timeout은 올리지 않음, R-11·13·14 S3, gate는 현재 main 위 정확 tree 원격 CI)
  - R20 `decision-r20.json` 22d25708…((A) 수락, (P) 채택, depth-4 분할 채택으로 24파일, lane 분리는 R20 CI가 그래도 3.11 한도를 넘을 때만)
  - R21 `decision-r21.json` 4030645f…(시험 oracle T1 채택으로 25파일, 제품 대안 불채택, T2는 U2 공개 뒤 G17-C-STAGE14)
  - R22 `decision-r22.json` 421990f4…(r11 S3 셋 수정 지시, U2P-R-12는 R20/R21 gate 3.11 결과까지 HOLD, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 가짐)
  - FIX-R18·R19의 근거는 별도 결정 파일이 아니라 root 배정(fleet r31·r42)이다
  - fleet의 각 U2 VERDICT: R6-AM3의 AM3-R01~R06(2026-12-03T09:51Z), R9HAND02(13:47Z), FIX-R10-REG01(16:40Z), r6의 try-only 경합 명확화(20:07Z)
- 작성자 제출 FIX-R6~R22(`build/g04-f3-hold-u2-implementation/`): R6 76c7bfca…, R6-CONT d384bcf5…, R6-AM3 1989d81d…, R7 8af243c4…, R8 8c68a040…, R9 b53792a0…, R9-CONT 071a881b… REVIEW_READY, R10 5f4f1093…, R11 10a74d7c… REVIEW_READY, R12 0c25954c…, R13 e2594b7b…, R14 f5351779…(root), R15 현재 bc3228b2…(root, PENDING. 작성 시점 판 63b7af5f…는 D08 백업 commit `fa4c3e0`에 있고, 차이는 AUD-R1-01 문구 정정), R16 a886ca0a… REVIEW_READY, R17 39a336b2… REVIEW_READY(r9가 인용한 판 da77bea3…는 BLOCKED), R18 caf4626f… REVIEW_READY, R19 4d4ab019… BLOCKED(결정 요청 3건), R20 678758e6… REVIEW_READY, R21 dfcf3c59… BLOCKED(분석 `fix-r21/analysis.md` d8bee15f…, root T1 채택), R22 6ee51542… REVIEW_READY. 원 FAIL/INVALID와 이전 봉인은 각 fix의 prior-submission과 원 경로에 남아 있다.
- 의존 단위 TEST-G16S-AUDIT-01 `build/test-g16s-audit-01/report.md` 현재 24039009…(root 작성, 첫 줄 REVIEW_READY r2. 작성 시점 판 cfaf44a9…는 `fa4c3e0`에 있다):
  - 목적: R14/R15 전체의 UI G16-S 실패를 BASE 잠복 fixture 결함으로 분류하고 시험1파일과 사례 문서1파일을 고친다.
  - 정확1 QA: `qa-exact1-r1/qa.json` 8a56a460… 31239 passed.
  - 비작성자 검토: pA R1 `review-pa-r1/report.md` f681a052… CHANGES_REQUESTED(S3 3: AUD-R1-01 fail 제외, -02 조건·1회 수치, -03 8 s 표기) → R2 `review-pa-r2/report.md` 959f2a67… ACCEPTABLE(모두 CLOSED).
  - 공개 후보: 첫 후보 `0174143`에 대한 문서 검토 p8 R1 bb91a074…(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2 3ab5a31a…가 ACCEPTABLE로 판정했다. 그 commit이 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3).
- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`: 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록), 재실행하지 않았다. FIX-R16부터는 로컬 정확 tree QA 대신 root가 작성자 gate tree를 원격 CI로 돌렸다: R16 `2e38575` run 51139185635(core3.11 FAIL depth-4 timeout, core3.13 success), R17 `fb55c83` run 51224546720(core3.11 FAIL depth-4 10분 한도·job 120분 취소, core3.13·optional success), R19 `f94c67f`(core3.11 FAIL G17-C-067~069), R20 `101b1ea`(success3), R21 `18f9ca0`(core3.11 FAIL G17-C-076 actor ready timeout·C-077·078 FileExistsError 연쇄), R22 `9135500`(core3.13 FAIL GS06-W-020: `register_chunk` commit의 `_PermitExpired`로 녹음 저장 중단, U2가 들여온 경로). 이에 따라 root는 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). FIX-R23은 [FIX-R23 결과 대기]다.
- 문서 검토: final 단계에서 1단계 `build/g04-f3-hold-u2-docs-review/report.md` 04362291… ACCEPTABLE OPEN0(조립 전 후보3건·행 조각·메시지)과 2단계 `recheck-p2.md` e6daf44a… ACCEPTABLE OPEN0(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)이 있었다. r3 초안은 p8 `r3-d06-review-p8.md` b843c012… CHANGES_REQUESTED(S2 2/S3 11)였고, r4·r4b는 p8 재확인 `r4-d06-review-p8.md` ee5f1d71… CHANGES_REQUESTED(S3 8)였다. 이 판(r5)이 그 발견을 처리한다. 앞선 판정들은 이 판의 검토를 대신하지 않는다.

## 제품 판정과 root 제품 후보 인수

| 원문 | 해당 시점 판정·요지 |
| --- | --- |
| r1 report `4a59a42e…` | CHANGES_REQUESTED, U2P-R-01 CRLF loader·02 native fetch primary S2 두 건. 원 K7/MASKED2/정책1·CRLF collection ERROR 보존 |
| recheck-r2 `ced07782…` | CHANGES_REQUESTED, 원01/02 CLOSED·새03 S2(ambient handled exception이 cleanup-only 오류를 삼킴). 별도 K3/정책1·원 bootstrap 반례FAIL |
| recheck-r3 `8122358f…` | CHANGES_REQUESTED, 원01~03 CLOSED·새04 S1(native transaction 잔존의 미저장 성공). 두 시험 계약 결정과 양립함을 확인했지만 전체수락은 불가. K3/MASKED2/INVALID1 보존 |
| recheck-r4 `e8a49128…` | RECHECKED_ACCEPTABLE OPEN0, 원04 CLOSED·새발견0. 원반례2·owner별6행·frame 소유/중첩·LF/CRLF89·KILLED4. 최초 frame 표본 harness INVALID1과 올바른 선행조건의 단독PASS를 구분 |
| recheck-r5 `5fbec379…` | CHANGES_REQUESTED, 원01~04 CLOSED 유지. FIX-R6~R9·AM2/AM3/AM4·R7-DEAD-01 독립 대조, 새05 S2(GS02 현재 후보 재현). r5는 4385 실행의 stop 거부(INTERRUPTED/v2/g3·chunk0)와 별도 8행의 writer 첫 오류→SEALER_FAILED를 따로 기록했다. 둘을 한 사슬로 묶은 것은 root 요약(fleet 15:29Z)이다. 6 KILLED |
| recheck-r6 `381ee677…` | CHANGES_REQUESTED, 05의 writer 중단 원인 정정 확인·REG01 상한/child/permit 확인, 새06 S2(GS02 tick `chunks('rec')`의 SESSION_OPERATION_IN_PROGRESS 1/24). 4 KILLED/1 MASKED |
| recheck-r7 `92c082d4…` | CHANGES_REQUESTED(S2 2/S3 3). 06 CLOSED(원 GS02 24행 PASS), 새07 S2(capture scope 안 최상위 조회의 재조정 상실, R11 대비 성공→거부), PERF-01 S2(사용자 관측 성능 회귀), 08 S3(두 번째 proof의 fence 소멸 창), 09 S3(fence 유무에 따른 오류 literal 차이), 10 S3(시험 충분성 공백). 4 KILLED/1 SURVIVED(M05) |
| recheck-r8 `2b84d217…` | CHANGES_REQUESTED(S2 1/S3 3). 07~10·PERF-01 CLOSED(capture probe 3/3, 독립 M05 KILLED, N=8,000 첫 목록 0.693초). 새 U2P-R-12 S2(읽기당 R 연결 비용, 공개 차단)·11·13·14 S3 |
| recheck-r9 `d7f03b69…` | CHANGES_REQUESTED(S2 1/S3 3). 11·13·14 CLOSED, 새 15(EXPLAIN과 pool 상태)·16(공허한 close 단언)·17(safety 문서) S3, 12 검증 대기 |
| recheck-r10 `7bed2446…` | HOLD(U2P-R-12 원격 CI 대기, S2 1/S3 1). 15~17 CLOSED, MP8 동치 수용, 새 18 S3(safety 문서 줄 번호) |
| recheck-r11 `4822b05f…` | HOLD(U2P-R-12: R20·R21 gate 3.11 대기, S2 1/S3 3). 18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19(safety §8 서술 정밀도: 조건 목록·근거·'범위 밖')·20((P) 조건 행 둘)·21(T1 음성 대조) S3 |
| recheck-r12 `1889e999…` | ACCEPTABLE(조건부) OPEN0. 19~21 CLOSED. U2P-R-12는 R20 gate 101b1ea success3을 근거로 조건부 CLOSED, R22 gate 9135500의 core3.11이 실패하거나 시간 한도로 취소되면 HOLD |

root는 r4 판정과 FIX-R5 report f706ed4e…/seal04a27072…를 근거로 `fix-r5/candidate/`15파일을 제품 후보로 인수했었다. 그 뒤 정확19 QA-R1이 실패해 FIX-R6~R22가 이어졌다. r5·r6은 각각 새 S2로, r7은 새 S2 2건과 S3 3건으로 CHANGES_REQUESTED였다. root는 R16-RECHECK-R7으로 r7 발견을 수락했고, r8의 U2P-R-12를 R17-RECHECK-R8로 공개 차단 S2로 수락했다. 그 뒤 R20·R21·R22 결정으로 (A)·(P)·depth-4 분할·T1이 정해졌고, r12가 FIX-R22를 ACCEPTABLE(조건부)로 판정했다. 그러나 R22 gate의 core3.13이 GS06-W-020(U2 경로의 permit 만료로 녹음 저장 중단)에서 실패해 root가 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). FIX-R23과 그 재확인은 [FIX-R23 결과 대기]다. root의 제품 후보 인수 기록은 FIX-R5 뒤로 없다. root의 계약 결정①·②, R12-ACK01·R13HAND01·R16-RECHECK-R7·R17-RECHECK-R8·R20·R21·R22는 원 판정대로 기록하며 그 수정을 단순 관측 정정으로 축소하지 않는다. 제품 후보 인수는 문서/공개 tree/같은 SHA CI·공개 승인이나 G04-F3-HOLD 종결을 대신하지 않는다.

일곱 원문의 raw SHA256은 순서대로 다음과 같다.
- `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e`
- `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`
- `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a`
- `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9`
- `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3`

경로는 `build/g04-f3-hold-u2-product-review/`의 `report.md`, `recheck-r2.md`~`recheck-r7.md`다. 각 원문을 byte 그대로 결속하고 build Markdown 링크를 만들지 않는다. recheck-r8~r12 원문은 아래 수록 계획에 따라 root가 공개 때 같은 방식으로 덧붙인다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.

원문 수록 계획(recheck-r4~r12, 수록은 root):

| 원문 | raw SHA256 | bytes | 첫 줄 판정 | 이 후보 |
| --- | --- | ---: | --- | --- |
| recheck-r4 | `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` | 11226 | RECHECKED_ACCEPTABLE OPEN0 | 결속됨(byte 확인) |
| recheck-r5 | `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a` | 15484 | CHANGES_REQUESTED S2 1 | 결속됨(byte 확인) |
| recheck-r6 | `381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9` | 13168 | CHANGES_REQUESTED S2 1 | 결속됨(byte 확인) |
| recheck-r7 | `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3` | 23769 | CHANGES_REQUESTED S2 2/S3 3 | 결속됨(byte 확인) |
| recheck-r8 | `2b84d21716bdb68c4bb5589c5997f10b7cf21215c19c622b5807cf63dba90b47` | 22232 | CHANGES_REQUESTED S2 1/S3 3 | 미결속 — root가 공개 때 덧붙임 |
| recheck-r9 | `d7f03b6950ed7e2ab417ee343d9e114d2934b31bfd413ef33e65ac2525bd35e2` | 16285 | CHANGES_REQUESTED S2 1/S3 3 | 미결속 — root가 공개 때 덧붙임 |
| recheck-r10 | `7bed24460062d574ac572a7144e5759a5de06c4777b4b0858395640bf67e68e3` | 12542 | HOLD(U2P-R-12 원격 CI 대기) S2 1/S3 1 | 미결속 — root가 공개 때 덧붙임 |
| recheck-r11 | `4822b05ff8dee74d149851f8454247e75545900d4179d739e6ea73d7ef262273` | 21046 | HOLD(U2P-R-12: R20·R21 gate CI 3.11 대기) S2 1/S3 3 | 미결속 — root가 공개 때 덧붙임 |
| recheck-r12 | `1889e99935a785c20b7214019272b96b293ce0eed6dfe5765781e1dd52afdfbb` | 10303 | ACCEPTABLE(조건부) OPEN0 | 미결속 — root가 공개 때 덧붙임 |

- 형식은 위 R1~R7과 같다. 각 원문 앞에 `\n\n## Product review Rn - verbatim\n\n`을 두고 원문을 byte 그대로 붙이며, 마지막 원문 뒤는 EOF다. r8~r12 원문은 모두 LF이고 build Markdown 링크가 없다(작성자 확인).
- root는 덧붙인 뒤 각 원문 위치의 sha256이 표의 값과 같은지 확인하고, 아래 '마지막 결속 재확인' 줄을 recheck-r12로 바꾼다.
- 원문이 공개 전에 다시 갱신되면 그 판의 hash로 다시 pin한다. FIX-R23 뒤의 재확인 원문도 같은 방식으로 이어 붙인다.
- 이 설명 줄 자체가 같은 머리 문자열을 inline code로 담고 있다. 머리 개수로 검사할 때는 inline code 밖만 센다.

마지막 결속 재확인: `build/g04-f3-hold-u2-product-review/recheck-r7.md` / raw SHA256 `92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3` / 첫 상태 CHANGES_REQUESTED. recheck-r8~r12는 위 원문 수록 계획에 따라 root가 덧붙인다.



## Product review R1 - verbatim

**CHANGES_REQUESTED — S2 OPEN 2건(U2P-R-01/02), S0·S1·S3 OPEN 0건.**

pA 작성 최종 `stage-4-r4/candidate/`의 비작성자 검토다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`이며, 공유 파일·Git·배정표·다른 pane·제품 후보는 수정하지 않았다. root의 최종 채택과 G04-F3-HOLD 종결을 대신하지 않는다. 아래 `build/` 증거는 로컬 보존 자료이며 공개 저장소 링크가 아니다.

**U2P-R-01 / S2 OPEN — LF raw 해시를 강제해 CRLF에서 신규 모듈 수집이 중단된다.**

근거: `tests/integration/test_management_commit_isolation.py:37`. `_load_publish_hand`가 형제 `test_commit_publish_races.py`의 `read_bytes()`를 LF 해시 `d810bd64a3b9d129df4c920ee6bd7745d2ee7536b925bec384c8d21cc7364432`와 대조한다. 같은 파일의 CRLF raw는 32249B / `d8a4b7e083ef0761bc6bf2842a5ce9503928fa0cd5cf55494ba3ff3c1bbf652f`이고, CRLF→LF 뒤에는 원 31430B/해시와 정확히 같다. CRLF 신규·회귀 실행 모두 이 단언의 실제 collection ERROR였다. 기대·후보를 고치거나 수집 성공으로 처리하지 않았다.

최소 정정안: 이 텍스트 모듈의 LF canonical bytes를 해시하고 물리 raw 출처는 별도로 기록한다. 원 LF blob에 CR이 없음을 선고정하여 내용 변경 검출을 유지한다. 프로젝트 전체 줄끝 정책 변경은 필요하지 않다. 수정 뒤 CRLF 수집/실행은 별도 재배정이 필요하다. 증거: `crlf-new89/`, `crlf-regression2338/`, `crlf-hand-binding-static.json`.

**U2P-R-02 / S2 OPEN — cursor cleanup이 실제 native fetch primary를 덮는다.**

근거: `src/recoryn/storage/_library_db.py:984`의 `_SQLAccess.materialize`, 특히 `:990`의 무조건적인 `finally: cursor.close()`. 실제 stdlib SQLite memory 연결에서 둘째 행의 식 평가가 native `OperationalError("user-defined function raised exception")`, code1을 발생시키게 했다. 투명 cursor wrapper는 원 fetch를 그대로 호출하고, 실제 cursor.close 완료 뒤에만 명시적인 보조 `OSError`를 주입했다. 정상 close 대조는 원 native 객체를 전파했지만, 이중 장애에서는 보조 OSError가 전파되어 `NATIVE_FETCH_PRIMARY_MUST_SURVIVE_SECONDARY_CLOSE`가 실제 call FAIL했다. native primary가 `__context__`에 남는 것으로 같은 객체/오류 채널 보존을 대신할 수 없다. 주입한 보조 오류를 production에서 관측한 native close 오류라고 주장하지 않는다.

최소 정정안: fetch primary를 보관하여 close 오류는 primary의 보조 정보로만 남기고, primary가 없는 close-only 실패만 전파한다. 같은 모양의 `_DatabaseOwner._scalar`(`:727~732`) 등도 함께 감사하고 동일한 결정적 이중 장애 회귀를 결속한다. `_scalar`의 이중 장애는 이번에 직접 실행하지 않았다. 이는 U2-D06 및 손 CLEAN의 primary/cleanup 우선순위 위반이다. 증거: 코드 전 `cleanup-probe-plan.md`, `cleanup-counterexample/`(control PASS / target assertion FAIL, 3.821초), `retained-observations/cleanup-counterexample/`.

**실행과 BASE 대조**

독립 runner로 물리 Python3.13.1을 직접 spawn하고 PPID=parent, cwd/rootdir/pyproject/PYTHONPATH, 사본 src import와 raw 해시를 확인했다. 부모 product import0, offscreen, `-I -B`, ResourceWarning error, cacheprovider 차단, 전용 basetemp, socket audit 거부를 적용했다. BASE archive 469개는 먼저 raw 동일성을 확인했다. 후보는 기존11+신규4, 비overlay458이다. LF는 archive raw를 유지했고 별도 CRLF 조건에서만 Python 파일 줄끝을 바꿨다. fixture·LICENSE 등은 변환하지 않았다. 각 사본의 입력 raw 전후 동일, 자동 retry0이다.

| 독립 실행 | 실제 수집 | call PASS/FAIL | XML failure/error/skip | 부모 wall 초 |
|---|---:|---:|---:|---:|
| LF 신규 | 89 | 89/0 | 0/0/0 | 103.749 |
| LF 회귀 | 2338 | 2302/36 | 36/0/0 | 508.746 |
| CRLF 신규(예정89) | 62 | 실행0 | 0/1/0 | 4.032 |
| CRLF 회귀(예정2338) | 2311 | 실행0 | 0/1/0 | 5.629 |
| 순수 BASE 공통 | 2282 | 2246/36 | 36/0/0 | 241.350 |

CRLF XML은 수집 오류 testcase 하나를 담은 완결 문서이며, 예정 시험이 실행된 것이 아니다. 정상 LF·BASE는 setup/teardown 전부 PASS다. LF의 36 FAIL은 순수 BASE 및 작성자 R4와 **node 집합·최종 assertion 위치가 전부 동일**했다. 이들을 PASS/xfail/skip으로 바꾸지 않았다. 그 밖 LF 선택의 신규 실패는 없었다. 신규89와 회귀2338은 56개 중복, 고유 합2371이며 회귀에서 신규를 뺀 집합이 순수 BASE2282와 같다. 원 86기능+감사3 및 formal 분모를 늘리지 않는다. `selection-audit.json`, `evidence-summary-r2.json`에 집합·phase·XML·출처와 raw SHA를 보존했다.

**설계·시험 정적 대조**

`_WriteCoordinator.try_acquire`의 같은 mutex 안 capture 우선 선택, D 선행 H/K/C try-only와 역반납·같은 request/deadline 재대기, register adapter만의 permit-origin code5 변환을 확인했다. Job/Content는 자기 owner/연결의 close를 유지하고 공개 method signature는 유지한다. AST 비교의 `Library.register_chunk.attempt` 이동 표시는 중첩 private 함수의 이동이며 공개 signature 변경이 아니다. 별도 R transaction의 committed tuple/event 관측, closed 우선과 instance/epoch·삭제·fence stamp 재검사, 실제 drained controller의 ACK 기반 진입 재조정을 읽기 대조했다. generic H를 full-audit/capture 권위로 승격하지 않는다. unknown commit의 원 호출을 자동 성공으로 바꾸는 경로는 확인하지 못했다.

기존 runtime6의 CREATE TABLE/INDEX/TRIGGER literal multiset은 BASE와 byte 동일했고 신규 primitive에 새 DDL은 없다. PER_BLOCK payload→journal sync와 FIFO 등록·drain 뒤 ACK를 신규 I·기존 G17/F4 선택에서 확인했다. F03 318 multiset/307 고유 map·구조85·authorizer2의 정적/유한 guard 감사는 모든 interleaving의 동적 입증과 구분한다. U2S4-03의 작성자 결정적 전후 barrier 증거는 읽기로 감사했고, 같은 observer 전후 실험을 다시 실행한 것은 아니다.

새 L24/A12/D12/I14/P24와 감사3의 ID를 손 분할과 대조했다. payload·CHUNK·event/state 기대는 손 literal 및 표준 hash 식이고 제품 반환으로 expected를 생성하지 않는다. U2PLAN04의 direct FIN v3/g4→v4/g5와 U2OBS10의 health-aware FINALIZED v4/g6은 BASE `library.py:1554~1563,1994~2344,2794~2851`의 전이/health generation 증가와 맞는다. 원 plan/hand의 당시 기대를 현행 결과로 소급하지 않는다. D05는 실제 production 설정 BUSY5·code6 부재, D06은 명시 주입 extended LOCKED262의 원 identity 보존으로 분리돼 있다.

U2-AM1의 변경 기존 함수12개를 AST로 대조했다. 달라진 assertion5곳은 원 timeout 정책 3, 별도 readonly의 미래 version 관측1, 실제 초기 native BadClose 출처1이다. 나머지 원 assertion은 유지된다. native M authorizer·supplied publisher connection, 재귀 RLock의 acquire 반환/timeout, close 실패 후 재호출 등도 대조했다. 관측 적응을 입력·결과 oracle 변경으로 사용한 새 사례는 확인하지 못했다. 범위는 runtime7+시험8이며 문서4는 이번 제품 후보가 아니다.

**독립 profile 재계산**

enqueue/grant/return 원 event에서 관리 잔여 Δ, 선행 capture 서비스 Γ, 자기 서비스, seal 시작→등록 반환 E와 잔여 r을 다시 계산했다. Δ≤1.5와 FIFO는 독립 조건이며 clamp하지 않는다. 각 표본에서 선행 capture≤1, 관리 추월0이다.

| LF 신규 실행 | Δ 최대 | Γ 상한=s_cap | s_own 상한 | r 상한 | E_max | 필요 F / 실제 F |
|---|---:|---:|---:|---:|---:|---:|
| I09 | 0.672614 | 0.005887 | 0.005887 | 0.329080 | 1.840854 | 2/4 |
| I10 | 0.655121 | 0.006036 | 0.006036 | 0.341637 | 1.853709 | 4/4 |

정확 중간값은 `independent-profile-arithmetic.json`이 정본이다. 별도 LF 회귀에서도 Δ 최대 I09 .668811/I10 .673241, E_max 1.866212/1.850195, F2/4로 통과했다. 작성자 Δ 약 .61~.66·E_max 약1.85~1.90과 모순되지 않는다. I11 4초는 한계 관측이며 무손실/정상 profile 수락으로 세지 않는다. 이 컴퓨터의 유한 관측이고 임의 fsync 지연·부하·sealer 수의 상한 보장이 아니다.

**단일 변이 10건**

매번 별도 사본·단일 연속 span, 정역복구 byte 동일, 원 기대 불변이다. 모든 control은 setup/call/teardown PASS이고 target setup PASS다. 다음은 raw pytest 실패 수가 아닌 **목표 도달 기준 분류**다.

| 변이 | 목표·최초 call 실패 | 분류 |
|---|---|---|
| RM01 capture 우선 제거 | A01, lane 시험:433 `not queue.try_acquire(late)` | KILLED |
| RM02 deadline >=→> | A09, lane:505 `_PermitExpired` DID NOT RAISE | KILLED |
| RM03 foreign thread 검사 제거 | L16, lane:95 actor의 `_LaneError` 미발생 | KILLED |
| RM04 control health flush 제거 | 기존 F4 LIVE recover, unfinished:178 gap frame 합0≠4800 | KILLED |
| RM05 owner count 무시 | Library close가 먼저 실패하고 Job cleanup이 덮음, Job:205 | MASKED |
| RM06 post-R closed 우선 제거 | P11, publish:361 ValueError 대신 ValidationError | KILLED |
| RM07 COMMIT root 밖 실행 제거 | isolation I06 준비 중 library:4812 ROOT_SQL_REENTRY | MASKED |
| RM08 uncertainty fence 기록 제거 | P13, publish:402 `old in _sql_fenced` | KILLED |
| RM09 permit를 LOCKED로 오분류 | D10, isolation:418 native code6≠5 | KILLED |
| RM10 DDL 공백 하나 변경 | 독립 BASE literal 감사:7 | 정책 감사만 검출 |

KILLED7 / MASKED2 / 정책 감사1 / SURVIVED0 / INVALID0 / CONTROL_BROKEN0. RM05는 close 뒤 정상 Job 사용, RM07은 실제 held-root COMMIT/PCM 목표에 도달하지 못했다. 해당 위험의 목표 kill로 확대하지 않는다. RM01/02는 목표 call FAIL 뒤 pending request가 남아 teardown ERROR도 발생했다. pytest XML이 같은 node를 call/teardown testcase 둘로 기록하므로 중복 수집/새 ID가 아니며 원 XML/error를 보존했다. `mutation-classification.json`에 실제 node·첫 실패·모든 raw SHA가 있다.

집계기의 최초 XML 단일 testcase 가정과 후속 메타데이터 준비 인용 오류는 `metadata-audit-invalid1.json`에 남겼다. 집계기만 새 이름으로 정정했으며 시험·제품·mutant 재실행0이다. 이 집계 오류를 제품 mutation INVALID나 제품 PASS로 세지 않는다.

**고정 입력·한계**

원 작성 report `a275284c2586a032ffd4dbbb15958755ca986f39cf65b31e4c0db1cdf997881c`, seal `9de4bd59d128d483b9ce8c8e0fb240ee05e810a3f68a3e173864ba6986b13230`, scope `29eff15f77b882e584f06b207f08f1f22e302fe37f6932ac5e89e20adeefc098`, adopted `57c9d84e00d1627e3ffff3068fffea597d2463c91f1648d3004355bb18da53c7`, plan-r3 `e00cb4f893354d2ffc2288157efd12e8b348ddfdacf5fc77e8e67ce4f18ced7d`, plan-r4 `ed4a4f30a282569c21f917efc3178597b1f5f8ddb8a1fed23489e85b11e343b0`을 고정했다. adopted의 옛 BASE0c3는 당시 기록이며 현재 명시 배정의 BASE cf1e archive/member-map을 사용했다.

후보15의 full raw SHA, 독립 archive/member-map과 계획은 `inputs.json` SHA `548a01422f436145d063027bff4bde4e424f7e270b452c0ff7dc8fe50029312f`에 모두 있다. 핵심 runtime은 `_library_db.py` `4562d19df394e6f891a4ef3e030ad108d3019ea2007d2901397190ffec90e5c2`, `library.py` `53fcffb6f0bc58a4589598f50f68f67bc14e50110a8e91565aa3c72057b07de9`, `recording.py` `773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`이다. 원 후보·입력 pin을 마지막에도 다시 대조한다.

독립 정적 AST/hand 대조, LF/CRLF 시도·BASE·profile·변이는 위 범위만 수행했다. 작성자 단계별 원 FAIL/INVALID, U2OBS/U2S/U2PLAN04/U2LIFE/U2TOOLS 이력은 고치지 않았으며 중간 PASS를 최종 후보의 독립 실행으로 소급하지 않았다. CRLF 본문·수정 뒤 검증, 정확 공개 tree/full/coverage7/wheel, 실제3.11·원격 CI, 실장비·음성·모델·vault·전원 장애 검증은 NOT_RUN이다. 새로운 공학/사용자 정책을 채택하지 않는다. 두 OPEN의 수정·재검토와 이후 정확 tree QA/CI 전에는 최종 공개·S2 종결 근거로 사용할 수 없다.


## Product review R2 - verbatim

**CHANGES_REQUESTED — S2 OPEN 1건(U2P-R-03), S0·S1·S3 OPEN 0건.**

pA `fix-r1/candidate/`의 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 원 R1 보고·후보·봉인과 공유 source/시험/Git는 변경하지 않았다. 최종 채택은 root다.

| 원 항목 | 재확인 상태 |
|---|---|
| U2P-R-01 | CLOSED. LF/CRLF 신규89가 모두 수집·실행됨. 고정 hand의 CRLF→LF, 잔여 CR0·31430B·원 SHA 단언과 물리 raw 출처 분리가 내용 변경 검출을 유지함 |
| U2P-R-02 | 원 cursor 반례 CLOSED. 원 독립 반례2를 bytes 그대로 새 source에서 실행해 FAIL→PASS, native fetch primary `is` 보존. 추가 scalar 정상/이중 장애/close-only와 bootstrap body-primary/finish-only도 PASS. 다만 아래 새 bootstrap 경계 때문에 전체 cleanup 수락은 불가 |
| 원 RM05 | MASKED 유지, production 보호 재확인. 같은 span을 새 source에 적용하자 열린 Job owner가 남은 `retire()`의 무조건 owner-count guard가 먼저 거부. 정상 L18의 실제 Library close→같은 Job get/create는 신규89에서 PASS |
| 원 RM07 | MASKED 유지, production 보호 재확인. 같은 span에서 실제 loan `_check()`→bound `owner.outside()`→`ROOT_SQL_REENTRY`가 native commit 호출 전에 거부. 해당 보호는 시험 observer에만 있는 것이 아님. 정상 I06은 PASS |

위 MASKED를 원 목표 KILLED로 바꾸지 않는다. 이 **동일 span·정상 production binding 경로**의 보호를 인정하며, raw 연결을 먼저 보유한 뒤 새 root 획득을 추가하는 다른 프로그램 전체까지 차단한다고 일반화하지 않는다.

**U2P-R-03 / S2 OPEN — 바깥에서 처리 중인 예외가 bootstrap close-only 오류를 삼키게 한다.**

근거: `src/recoryn/storage/_library_db.py:969~976`, `_bootstrap_write`의 `cleanup_primary = sys.exception()`. 이 값은 해당 body에서 발생한 primary에 한정되지 않는다. 정상 bootstrap을 이미 다른 예외를 처리하는 `except ValueError` 안에서 호출하면 그 바깥 예외를 가져온다. 따라서 body 성공 뒤 finish-only 오류도 note로 삼켜 버린다.

독립 정상 대조의 동일 helper·입력·기대(`test_bootstrap_finish_cleanup(False, ...)`)를 다음 호출 맥락에서 실행했다.

```python
try:
    raise prior_value_error
except ValueError:
    exercise_finish_only_with_same_oracle()
```

실제 SQLite 연결과 실제 coordinator의 finish를 끝낸 뒤 명시 OSError를 주입했다. queue가 비고 real-finish가 한 번 완료된 것까지 확인했지만, 호출자에게 전달된 예외는 `None`이었다. `BOOTSTRAP_PRIMARY_OR_CLOSE_ONLY_IDENTITY`가 실제 call FAIL했고, 원 바깥 ValueError에는 `secondary SQL cleanup error: OSError` note가 붙었다. setup/teardown은 PASS다. native finish 장애나 production incident를 관측했다는 주장은 아니다. **정의된 close-only 오류 채널이 정상 반환으로 바뀌는 결정적 반례**다.

최소 정정안: 보호 body 진입 전에 local primary를 `None`으로 두고, 그 body의 `except BaseException`에서만 실제 객체를 저장한다. finally는 이 local 값으로 primary/close-only를 구분해야 한다. `sys.exc_info()[1]`로 단순 교체해도 바깥 handled exception을 가져오는 문제를 해결하지 못한다. 같은 호출 맥락의 반례를 보강하고 실제 body-primary·close-only·정상 성공을 재확인한다. 후보는 수정하지 않았다. 원자료는 `recheck-r2-evidence/bootstrap-handled-outer/`에 있다.

**범위·정적 대조**

R4→FIX1 변경은 `_library_db.py`, `_coordination.py`, isolation 시험 loader, lane 시험 L14/L18의 정확4파일이며 나머지11은 raw 동일하다. 제품 변경은 `_closing_cursor`, cursor 사용4곳, bootstrap의 primary 보호/변수명 정정과 필요한 import뿐이다. 기존 lane assertion·decorator와 DDL literal은 그대로다. L14/L18은 기존 ID에 named subtrace를 추가했다.

나머지 cleanup 표본은 readonly rollback/close, loan release/borrow, Library reservation, Job transaction의 primary 전달과 RAM rank 반납을 구분해 보았다. 네 cursor 지점은 새 helper로 닫히지만 bootstrap에는 위 OPEN이 있다. 원 hash 식9개의 분류와 신규 raw 출처 기록2식을 구분했다. 같은 LF 고정파일 pin 문제는 loader 한 곳이다. embedded 프로그램6개는 호스트4파일이 R4와 byte 동일함으로 원 감사를 연결했으며, 여섯 개를 새로 모두 복원·실행했다고 주장하지 않는다.

**직접 실행**

동일 archive469+후보15, 부모 product import0·물리 interpreter 직접 spawn/PPID·사본 src origin·cwd/rootdir/설정/PYTHONPATH·raw 전후 동일성을 확인했다. offline, offscreen, no-bytecode, ResourceWarning error, no:cacheprovider, 별도 basetemp를 유지했다. CRLF 조건은 별도 사본의 Python 줄끝만 바꾸었으며 fixture/라이선스는 보존했다. 자동 retry0이다.

| 실행 | PASS / FAIL | error / skip | 부모 wall 초 |
|---|---:|---:|---:|
| Ruff / format / mypy(새 cache) | 모두 exit0 | 해당 없음 | .239 / .157 / 5.267 |
| LF 신규89 | 89 / 0 | 0 / 0 | 102.383 |
| CRLF 신규89 | 89 / 0 | 0 / 0 | 105.030 |
| 원 cleanup2 + scalar3 + bootstrap2 | 7 / 0 | 0 / 0 | 3.532 |
| 독립 loader/AST 정상 대조 | 2 / 0 | 0 / 0 | 3.393 |
| bootstrap 바깥 handled-exception 반례 | 0 / 1 | 0 / 0 | 3.593 |

LF/CRLF 신규89는 수집·setup/call/teardown 각각89 PASS, XML 완결·ID 중복0이다. 추가 probe를 formal 분모에 더하지 않는다. 원 RM05/RM07 재적용은 각각 control1 PASS/target1 call FAIL, setup/teardown PASS이며 위 MASKED 보호 확인으로만 센다.

**변경 코드 단일 변이4개**

| 변이 | 첫 목표 실패 | 판정 |
|---|---|---|
| N01 primary 대신 close secondary 전파 | 원 독립 cleanup:40, native primary identity | KILLED |
| N02 secondary note 누락 | L14 lane:259, `[]`≠원 note 목록 | KILLED |
| N03 loader raw hash 경로 복귀 | CRLF 실제 loader 호출 isolation:41, CR0/길이 단언 | KILLED |
| N04 CR0 단언만 제거 | 독립 AST 계약:20 | 정책 감사만 검출 |

각 사본 단일 연속 span·정역복구, control의 세 phase PASS 및 target setup PASS를 확인했다. N03은 수집 오류를 kill로 센 것이 아니라 정상 caller 대조가 PASS한 동일 loader 호출의 실제 assertion FAIL이다. N04는 고정 SHA 자체도 CR 없는 정본을 결속하므로, 중복된 명시 CR0 조건의 제거를 동적 의미 kill로 주장하지 않는다. 신규 변이 KILLED3 / 정책감사1 / MASKED·SURVIVED·INVALID·CONTROL_BROKEN0. 원 MASKED 재확인2는 이 수와 별도다.

**고정 입력·미검증**

작성 report `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`, seal `51a2cb098fe6f0222a8f41255242c013235f6f11753f5f9b18bfd212851cb083`, 변이 제안 `13664513ddff0a4e9d44170b47ea60037b3cf73bbaeb6809763bf015101aeb15`을 고정했다. 후보 runtime pin은 `_library_db.py` `4155c7334e435941784b70a1250e6d2d4087adbb5d6460076031b9982b830718`, `_coordination.py` `9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`다. 원 보고·봉인과 후보15·전체 읽기 pin은 `recheck-r2-evidence/inputs.json` SHA `b5f3ca39c63165bf5c2f46bf97569b66c8c1e840a5a1b8d1934be902512d6085`에 있다. phase/XML/log·원 assert 및 정역 patch는 같은 폴더의 최종 evidence/seal로 결속한다.

정적 scanner가 literal 프로그램만으로 6개를 세려던 준비 가정은 보존하고, 변경 없는 호스트 byte 대조로 좁혀 정정했다. 집계의 코드 escape 정규화도 raw excerpt로 정정했다. 이 메타데이터 정정으로 제품·시험을 재실행하지 않았다. 원 R1 이력은 유지한다.

회귀2338·전체 suite·coverage/wheel·실3.11·새 원격 CI는 이번에 실행하지 않았다. 작성자의 회귀2302/36 보고를 독립 R2 결과로 소급하지 않는다. 실사용자 DB·서비스·장치·음성·모델·vault·네트워크·공유/Git 쓰기0이다. 새 OPEN 정정·재확인과 이후 정확 tree QA는 별도 gate다.


## Product review R3 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 1 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R3 비작성자 독립 재확인이다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 작성자 `fix-r4/candidate/` 정확 15파일이다. 이전 report와 recheck-r2 및 실패 이력은 변경하지 않았다. 제품 후보를 고치지 않았으며 최종 채택은 오케스트레이터 소관이다.

U2P-R-01(CRLF 해시), U2P-R-02(cursor primary 보존), U2P-R-03(외부 handled exception을 local primary로 오인)은 이번 입력에서 CLOSED다. LF·CRLF 신규 89건, 원 bootstrap 반례와 scalar/cursor/cleanup·독립 Job/Library 표본 12건이 모두 PASS했다. 원 R2의 outer-handled bootstrap FAIL은 이번 동일 반례에서 PASS다. 소유 source 전체 AST의 `sys.exc_info`·`sys.exception` 호출은 0개다. M06은 아래와 같이 검증용 recipe 자체가 무효이므로 이 종결 근거에 더하지 않았다.

U2P-R-04 · **S1 OPEN — 실패한 native rollback의 transaction이 다음 새 요청으로 넘어가 미저장 성공을 반환한다.** 근거는 후보 `src/recoryn/storage/_library_db.py:652`의 loan 반환, `:670`의 실패 rollback 처리, `:793`의 새 loan 수락과 `src/recoryn/storage/library.py:933`의 `nested = connection.in_transaction`이다. transaction 잔존과 정당한 같은 요청의 중첩을 구별하지 않는다. 오류는 notes/cleanup_errors에 남지만 M slot은 다음 요청에서 재사용된다.

독립 합성 DB 실험 `recheck-r3-evidence/native-debt/`에서 실제 native Connection의 commit·rollback을 두고, 선택한 M connection에만 두 호출의 **native effect 전 OSError**를 명시 주입했다. 정상 control은 반환한 세션과 독립 readonly R 행이 일치한다. 장애 입력의 순서는 다음과 같다.

1. `old`를 생성하고 별도 native readonly 연결에서 `CREATED/0`을 확인했다.
2. transition의 COMMIT과 뒤따르는 두 rollback 시도를 effect 전에 실패시켰다. 원 COMMIT primary 객체는 그대로 전파됐고, M의 `in_transaction=True` 및 target fence가 남았다.
3. 주입을 해제한 다음 `get_session('old')`는 별도 R의 committed `CREATED/0`으로 재조정해 fence를 해제했다. **M의 native transaction은 여전히 True였다.**
4. `create_session('later')`는 오류 없이 `Session(CREATED,0)`을 반환했으나 별도 native readonly R에는 `later` 행이 없었다. 그 뒤 M transaction은 False가 됐다. 원 작업뿐 아니라 새 작업도 rollback된다는 소스 흐름과 일치한다.

첫 실패는 독립 probe `test_review_native_debt.py:53`의 `RETURNED_SESSION_MUST_HAVE_COMMITTED_ROW`다. 후보는 정상 1 PASS / 장애 1 FAIL, ERROR·SKIP 0이다. 순수 BASE archive에 같은 전제·주입·공개 호출을 적용한 counterpart는 2 PASS다. BASE 장애 경로는 다음 쓰기를 `OperationalError`로 거부하고 행도 없으므로 거짓 성공을 내지 않았다. BASE에서 이전 조회가 미커밋 상태를 보이는 별도 한계도 관측 파일에 보존했으며 이를 후보의 장점이나 새 발견으로 바꾸어 세지 않았다. 이는 **현재 U2 후보 대 공개 BASE의 회귀**이고, FIX-R3/R4가 처음 도입했다는 bisect 결론은 아니다. 실디스크 장애·사용자 DB·실제 녹음 손실을 관측한 실험도 아니다.

최소 정정은 target의 논리 fence와 native transaction/cleanup 부채를 분리하는 것이다. 새 loan/새 request에서 이전 transaction을 중첩으로 인정하지 말고 **업무 SQL 전** 해당 쓰기 연결을 안전하게 정리·격리하거나 거부해야 한다. 정리에 실패하면 원 오류와 부채를 유지해야 한다. 동일 loan·동일 token의 정상 중첩은 보존한다. 모든 전역 진단을 다시 엄격 fence로 막는 방식은 이 소유 문제의 해법이 아니다. 기존 P12의 실제 native rollback 완료 뒤 예외 주입과 이번 effect 전 실패를 구별해, 후속 새 요청의 성공이면 독립 committed 행이 반드시 있어야 한다는 손 oracle를 고정할 것을 권고한다. 코드 수정은 하지 않았다.

계약 판단: FIX3-CONT의 “후속 명시 호출이 별도 R committed snapshot으로 확인한 뒤 진행, 미확정이면 원 거부”와 FIX-R4의 target별 fence 원칙은 채택 설계·BASE 공개 조회 의도와 양립한다. 원 실패 COMMIT의 반환을 성공으로 고치는 동작은 아니다. 다만 R이 확인한 논리 상태가 native 쓰기 연결의 정리 완료를 증명하지는 않으므로 U2P-R-04를 닫기 전 전체 수락은 불가하다.

`_reconcile_entry_target`(:1489), `_sql_section`(:5200), `_reconcile_sql_target`(:5444)을 읽었다. 재조정 R SQL은 root 밖이며 write permit을 받지 않고, R busy timeout은 0이다. root·target S는 try-only, 단조시계 1초 예산을 공유하고 자동 retry는 없다. owner/run/등록된 ACK와 capture binding, instance/epoch·삭제 우선 검사를 진입 전후에 적용하고, 마지막 `discard_when`(:5539)은 캡처한 동일 stamp와 대조한다. capture/full-history 권위를 generic loan으로 대체하지 않는다. 이 예산은 native I/O를 선점 취소하는 hard timeout 보장이 아니다. profile의 관리 기여 Δ 수락과도 별도다.

전역 정책은 9함수·16지점으로 일치했다. none 11지점은 `deletion_history_status` 1, `invalidate_deletion_history` 1, `_verify_deletion_history_impl` 7, `check_local_catalog` 1, `check_management_history` 1이다. best_effort 5지점은 `sessions_page` 1, `pending_deletions` 2, `_inventory` 1, private `_transaction` compatibility 진입 1이다. strict target 진입은 이 선택과 별개로 유지된다. `_reconcile_global_targets`는 Exception만 격리하고 BaseException은 전파한다. 목록의 durable state/version 등은 실제 SQL 결과를 사용하며 실패한 optional repair를 RAM tuple로 대체하지 않는다. live/claim과 같은 기존 transient 표시를 durable 사실로 계산하지 않았다. 기존 `_live` AST와 12호출 및 DDL literal은 fix-r1 대비 그대로다.

fix-r1 이후 변경은 15파일 중 6개(jobs, _library_db, library, publish-race 시험, isolation 시험, lane 시험)이고 나머지 9개는 raw 동일하다. 6곳 local-primary 정정, OBS01/02의 `sqlite3.Row`를 tuple로 관측하는 정정, BASE `_seal_loop`/`_mark_interrupted`에 따른 INTERRUPTED/v2 손 기대 정정, P10/P13/P14의 채택된 계약 적응, P11 read-error 부정 보존, 전역 정책 추가를 각 중간 diff와 root 판정 스냅샷에 연결했다. P10의 stamp 경쟁은 실제 peer COMMIT 후 명시 오류로 새 fence를 만드는 입력이며 단순 set 삽입으로 대신하지 않았다. 새 사용자 동작 변경을 별도로 수락하지 않았다.

독립 실행은 다음과 같다. 시간은 부모 physical child 완료까지의 wall 초이며, 각 선택은 자동 retry 없이 한 번이다. ERROR·SKIP는 모든 표 행에서 0이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|신규89 LF|89|89|0|106.744|
|신규89 CRLF|89|89|0|107.858|
|회귀2338 CRLF|2338|2302|36|536.187|
|fence 민감4모듈 CRLF 추가1회|288|288|0|381.909|
|원반례·cleanup·local 표본|12|12|0|3.997|
|독립 native-debt 후보|2|1|1|4.144|
|동일 장애 순수 BASE counterpart|2|2|0|4.172|

회귀 36 FAIL은 기존 독립 순수 BASE 2282선택의 36 FAIL과 **ID 집합·최종 실패 assertion 위치·E 문구가 전부 동일**했다. 이를 PASS로 바꾸지 않았다. BASE 기록의 2246 PASS와 후보의 2302 PASS 차이는 이 선택에 포함된 새 56건이다. 신규89와 회귀2338의 교집합56, 고유 합집합2371이며 별도 288 반복은 추가 의미행 분모가 아니다. Ruff check·format --check·mypy는 모두 exit0(0.875/0.170/7.859초), mypy는 새 cache를 썼다.

archive 고정 사본+정확15 overlay를 사용했다. LF와 CRLF raw는 각 newline-map에 따로 기록했고 실행 후 모든 선언 파일 raw가 입력과 같았다. 부모의 product import는 0, child는 physical base interpreter로 직접 spawn해 PPID를 부모 PID와 동일하게 단언했다. cwd/rootdir/pytest 설정·PYTHONPATH와 실제 recoryn import가 해당 사본 src에 속함을 확인했다. `-I -B`, `-p no:cacheprovider`, `-W error::ResourceWarning`, offscreen, owned TEMP/basetemp/cache 및 네트워크 거부 guard를 사용했다. 모든 XML은 완결, node 중복0·정확 선택 일치, 실패는 call 단계이고 setup/teardown PASS다. 실험 파일 DB는 전부 소유 build 사본 안의 합성 DB다.

I09/I10은 enqueue/grant/return 원시 event에서 interval을 다시 만들고, Δ·앞선 capture Γ·자기 서비스·잔여 r을 clamp 없이 재합산했다. 두 sealer의 앞선 미완료 등록 상한1을 사용한 `E_max=1.5+s_cap+s_own+r` 및 `b+ceil(λE_max)`를 독립 재계산했다. 모든 실행에서 capture pending 동안 관리 추월은 0이었다.

|선택|I09 Δ / E_max / 필요F|I10 Δ / E_max / 필요F|실제F|
|---|---|---|---|
|lf89|0.662114 / 1.847725 / 2|0.644011 / 1.867239 / 4|4|
|crlf89|0.667095 / 1.857256 / 2|0.653384 / 1.854481 / 4|4|
|crlf2338|0.658993 / 1.852817 / 2|0.676620 / 1.853580 / 4|4|
|crlf-sensitive288|0.671410 / 1.841538 / 2|0.675581 / 1.849635 / 4|4|

Δ는 독립 gate 1.5초 이하, FIFO는 2/4·4/4로 이전의 약0.67초·약1.85초와 일치한다. 이 컴퓨터의 유한 관측이며 native I/O 전체 최대시간이나 구현 전체의 무손실 보장이 아니다. I11의 4초 한계 실험을 정상 보장에 쓰지 않았다.

새 코드의 단일 span 변이는 최대6으로 마쳤다. 무관 control L01은 6건 모두 PASS이고 정역 patch로 원 raw 완전 복구를 확인했다. 결과에 맞추어 실행을 다시 만들지 않았다.

|변이|실제 target과 첫 실패|분류|
|---|---|---|
|M01 target 공개 입장 repair 생략|P10 call FAIL, `test_commit_publish_races.py:131`의 peer wait 실패 집계. 앞선 negative의 R 도달 barrier가 성립하지 않아 뒤의 의도한 positive assertion 미도달|MASKED(node FAIL을 목표 kill에 합산0)|
|M02 global none을 strict로|D08, `test_management_commit_isolation.py:495`, error열 index0이 StateConflict|KILLED|
|M03 best_effort repair 실패 재송출|D08, 같은 :495, error열 index2가 StateConflict|KILLED|
|M04 captured stamp를 최신stamp로 교체|P10, `test_commit_publish_races.py:573`, `DID NOT RAISE StateConflict`|KILLED(pytest의 거부 oracle 실패)|
|M05 마지막 publication deadline 비교 제거|P10 PASS. R 반환 후 시계 초과를 독립 `_reconciliation_root(deadline)` guard가 먼저 거부|MASKED(최종 비교 단독 검출 미입증)|
|M06 ambient exception으로 되돌리는 recipe|원 bootstrap 반례 PASS. 내 patch가 미사용 `primary`에 대입하고 실제 소비하는 `cleanup_primary`를 바꾸지 않았음|INVALID(검증자 recipe 오류, SURVIVED/kill 모두0)|

3 KILLED·2 MASKED·1 INVALID다. runtime은 target4 FAIL/2 PASS, control6 PASS로 분류와 node FAIL 수를 구별했다. M06은 source 실파일을 고치지 않고 무효 patch·로그·XML을 보존했다. 추가 site·정정 recipe 재실행은0이며 이 변이로 원03의 감도를 새로 주장하지 않는다. 준비 중 PowerShell 인용·불재 경로 읽기 오류도 metadata-read-errors에 남겼으며 제품 실험 INVALID에 섞지 않았다.

고정 입력(raw SHA256, LF 후보는 raw=LF)은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `9d5442bfc6cd4961c560db6fcec91efef386edf9dcdf81ac7bde41e1c0dccb86`
- `build/g04-f3-hold-u2-implementation/seal.json`: `6cddb68e1c84a4a8366d435ec01d05d931ac01b23063451f714f0b4c3e8c6167`
- `build/g04-f3-hold-u2-implementation/fix-r4/explicit-policies.json`: `447d2b6c448ee90108d15e8cef13a383d7b09d8eeaaf644190d34d42a8744faf`
- `build/g04-f3-hold-u2-implementation/fix-r4/candidate.diff`: `585efc5a55e869185188f81d693bdc28805183c9a7b708e193e222ce5b6609bd`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table.json`: `5b500bfc3f92bb158d4e8a2cf790e7930f4000f9e16eb80df0900028fb1f4130`
- `build/g04-f3-hold-u2-implementation/fix-r4/source-table-BASE-alias.json`: `0f2052ec97c1f0c20a4d3d11ec47152d7933432b79b9c26bdff448533159b56e`
- `build/g04-f3-hold-u2-product-review/recheck-r2.md`: `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821`
- `build/g04-f3-hold-u2-product-review/recheck-r2-evidence/seal.json`: `8a498a1450b03ddc68cf558e8ac3a0ef7ec9d59ce6fce3bfcf54b6317a778ec3`
- `build/g04-f3-hold-u2-product-review/recheck-r3-plan.md`: `713a3a75291f37a2245c474679e790a967db1fa6559e981e9b955b57c7d4c31a`

|候補path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`138a834538a336c1afc9abc864cc9d179e71cc20a4e9d3e34fe33bfc8d7cedc6`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`1e4c716dd7005a6de5edd08b56d0358503fd5b689090933686d027a6d013f6f9`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`fdceaf5e9d12117bb2e6876e6f1eae090236d9deba5f9a350182ff6038e7bedb`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

원자료·root 판정의 읽은 시점은 `recheck-r3-evidence/inputs.json`, `root-verdict-snapshot.json`, `static-review.json`에 고정했다. 선택·출처·XML·실패 대조는 `normal-audit.json`, 변이 정역 patch와 첫 실패는 `mutation-audit.json`, profile은 `independent-profile-arithmetic.json`에 남겼다. 관측 JSON도 `retained-observations/`에 복사했다. 원 R1/R2 봉인 자료와 후보15·작성자 입력의 최종 일치는 `final-input-check.json`, 이번 신규 자료는 `seal.json`으로 결속한다.

미실시: 전체 suite, coverage/wheel, 실제 Python3.11, 원격 CI, 실장비 음성·실제 vault·외부 서비스, 비협조 OS 장애의 전수 검증, native I/O의 hard preemption, 수정 후 S1 종결. R1/R2 당시 전체 결과를 이번 성공으로 옮기지 않았다. 공유 source/unit/계약/배정표/Git 쓰기, 다른 pane 조작, 위임은 0이다. 이번 제품 판정은 U2P-R-04 때문에 CHANGES_REQUESTED이며 자기 최종 승인이 아니다.


## Product review R4 - verbatim

**RECHECKED_ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R4 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 대상은 `fix-r5/candidate/` 정확15다. U2P-R-04는 이번 입력에서 CLOSED이고 새 제품 발견은 없다. 원 R3의 S1 FAIL과 R1/R2/MASKED/INVALID를 보존한다. 이 판정은 이번 정정 범위이며 정확 tree 전체 QA·최종 통합 승인은 root의 별도 gate다.

변경은 `_library_db.py`, `library.py`, `test_library_db_lanes.py` 세 파일뿐이며 다른12는 R4 raw와 같다. Library의 기존 메서드 중 변경은 `_transaction` 하나, 추가는 `_transaction_depth` 하나이고 다른168 메서드는 AST 동일하다. lane의 변경은 `_Slot.native_debt`, 알려진 private 오류 두 값, loan/frame/borrow/release/close의 지정 경계다. unit은 L14에서 새 subtrace를 부르는 한 줄과 그 helper append를 되돌리면 R4 bytes가 완전히 복구된다. 기존 DDL literal·권위/삭제/재조정 코드·Job/Content source는 불변이다. source 전체의 ambient `sys.exc_info/sys.exception` 호출은0이다.

U2P-R-04 종결 근거: 원 독립 probe `recheck-r3-evidence/native-debt/tree/test_review_native_debt.py`를 **bytes 그대로** 새 사본에 복사했다. 원 기대 “성공 반환이면 별도 native readonly R에 CREATED/0 행 존재”와 실제 native effect 전 COMMIT/rollback 주입을 유지했다. 정상 control과 장애→R 재조정→새 create 두 행이 모두 PASS했다. R이 논리 fence를 없앤 뒤에도 M의 transaction이 남는 cut을 그대로 지나지만, 새 요청이 먼저 실제 rollback을 완료하고 새 BEGIN/COMMIT한 뒤에만 성공한다. 이전 원 FAIL을 새 결과로 덮지 않았다. 주입은 명시 합성 오류이며 실제 디스크 장애 실측이 아니다.

독립 추가 표본은 Library M / Job L / Content L × rollback 예외·정상반환/no-effect의6행이다. 실제 native Connection에 BEGIN하여 transaction을 남기고 해당 rollback만 명시 주입했다. 모두 loan body 진입0·업무 SQL0으로 거부했다. 예외는 같은 OSError 객체, no-effect는 정확 `_LaneError('TRANSACTION_CLEANUP_PENDING')`였다. 실제 `in_transaction=True`·부채True를 확인했고, 주입 해제 뒤 **실제 정리 후** 같은 slot을 정상 transaction으로 재사용했다. 이는 각 실제 owner의 공통 진입에 대한 직접 실행이다. Job/Content 공개 callback 전체를 이6행으로 대체 검증했다고 주장하지 않는다. 두 공개 경로가 같은 owner.borrow(L, request)와 loan.transaction을 사용하고 실제 native connection을 공급하는 것은 source로 별도 대조했다.

동일 loan/thread/current/request token의 frame은 깊이1→2→1→0을 유지했다. 다른 실제 thread는 SQL 전에 SQL_LOAN_OWNER_INVALID로, 다른 실제 pending request identity는 TRANSACTION_OWNER_MISMATCH로 거부했고 기존 frame/token을 복구했다. Library legacy bookkeeping은 같은 connection이면 중첩, 다른 실제 connection이면 거부, 종료 후 threadlocal None임을 확인했다. unpublished constructor의 `_bootstrap_write` 본문은 AST 불변이며 실패 연결을 caller에 공급하지 않는다. constructor의 모든 실패 조합을 새로 실행한 것은 아니다.

검증자 harness 이력은 별도다. 처음 frame 표본은 root 아래에서 coordinator.request를 만들어 기존 ROOT_SQL_REENTRY에 막혔다. 원 실행은 **9 PASS/1 call FAIL(harness INVALID1)**로 보존했다. 요청 생성·finish만 `_without_root()`로 옮긴 새 사본에서 같은 frame 소유 단언을 단독1회 실행해 PASS했다. 입력·손 기대·source를 바꾼 것이 아니며, 원 실행을10PASS로 소급하지 않는다. 자동 retry는0이고 올바른 선행조건의 새 표본1회로 구분한다.

안전성 읽기 근거는 후보 `src/recoryn/storage/_library_db.py:623`(frame), `:646`(transaction), `:676`(release), `:823`(fresh loan), `:926`(실제 close)와 `src/recoryn/storage/library.py:923`(명시 depth), `:943`(BEGIN/COMMIT)다. fresh M/W/L은 C·slot을 소유한 뒤 native 상태를 검사하고 rollback 후 다시 검사한 다음에만 `_local.current`를 공개한다. native_debt bool만을 허가 증거로 쓰지 않는다. 정리가 실패하면 slot은 부채를 유지하고 실패한 취득의 C/active를 회수한다. 다음 요청도 같은 검사를 거치므로 부채를 지운 척한 재사용이 없다. 정상 반환한 rollback의 no-effect도 재확인으로 거부한다. release는 원 primary와 cleanup-only 오류 우선순위를 유지하며 실제 close 성공 때만 해당 쓰기 slot을 해소한다. 논리 target fence 해제는 native cleanup ACK가 아니다. 전역 none/best_effort나 capture 우선·원 Δ gate를 바꾸지 않았다.

실행 수치(각 선택1회, 부모 wall 초)는 다음과 같다. 모든 XML은 완결·고유 선택 일치이며 ERROR/SKIP0, setup/teardown PASS다.

|선택|수집|PASS|call FAIL|구분|초|
|---|---:|---:|---:|---|---:|
|신규89 LF|89|89|0|제품FAIL0|106.228|
|신규89 CRLF|89|89|0|제품FAIL0|107.212|
|원반례2+추가8|10|9|1|harness INVALID1 포함|3.812|
|올바른 frame 선행조건 단독|1|1|0|제품FAIL0|3.617|

정적3은 새 cache로 Ruff check·format --check·mypy 모두 exit0이다. 시간은 0.301/0.179/5.641초다.

부모 product import0, child는 physical base interpreter 직접 spawn·PPID 단일 hop이다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 archive+overlay 사본 src이며, 모든 선언 파일의 실행 전후 raw 동일을 확인했다. LF/CRLF는 별도 raw와 LF map으로 대조했다. `-I -B`, `-p no:cacheprovider`, offscreen, `-W error::ResourceWarning`, 네트워크 거부 guard를 유지했다. cache/TEMP/basetemp는 모두 `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/` 아래다. 사본은 기존 봉인 raw BASE archive에서 만들었고 Git 쓰기0이다.

변이는 단일 연속span·한사본한site이며 control L01→target 순서다. 전4 control PASS, target은 아래 첫 실제 call assertion FAIL이다. 정역 patch로 원 raw 복구·예측 mutant SHA 일치를 직접 확인했다. 4 KILLED, MASKED/감사만 검출/SURVIVED/변이INVALID는 모두0이다. 위 harness INVALID1과 변이 분류를 섞지 않는다.

|변이|target·첫 assertion|판정|
|---|---|---|
|M01 공개 target entry repair 생략|D08 `test_management_commit_isolation.py:350`, 첫 chunks error가 None 대신 SESSION_OPERATION_IN_PROGRESS|KILLED|
|M02 fresh-loan actual rollback 생략, 뒤 재확인 유지|L14 `test_library_db_lanes.py:1018`, transient fault 해제 후 repair 양성의 error None·outcome 존재 불일치|KILLED(안전한 거부지만 필요한 회복 양성을 잃음)|
|M03 rollback 뒤 native 재확인 제거|독립 library/noop `test_review_debt_r4.py:44`, CLEANUP_BEFORE_LOAN_BODY|KILLED|
|M04 fresh write-loan debt guard 전체생략|같은 독립 library/noop :44, CLEANUP_BEFORE_LOAN_BODY|KILLED|

M01은 pA 주장과 같은 source 문장 제거·D08 oracle를 독립 실행해 직접 확인했다. 내 pass 주석은 pA의 주석과 달라 mutant raw SHA를 별도로 남겼다(실행문·목표는 같다). R3 M01/P10의 앞선 barrier MASKED를 이 D08 kill로 고쳐 쓰지 않았다. M03/M04는 rollback이 정상 반환했지만 native transaction이 남는 경우를 구별하므로 단순 OSError 거부만으로 통과하지 않는다.

고정 입력 raw SHA256은 다음과 같다. 후보 LF bytes는 raw=LF다.

- `build/g04-f3-hold-u2-implementation/report.md`: `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`
- `build/g04-f3-hold-u2-implementation/seal.json`: `04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9`
- `build/g04-f3-hold-u2-implementation/fix-r5/candidate.diff`: `896253fcec9ca6b3680baff8a71ceb9d61e0a76a52c1e7a26854e99b7b5ab2b8`
- `build/g04-f3-hold-u2-implementation/fix-r5/plan.md`: `308c19b0cf555d43374fa70253b5783b7b04880501e5fd3bf2c78d7c5a60bb6f`
- `build/g04-f3-hold-u2-product-review/recheck-r3.md`: `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a`
- `build/g04-f3-hold-u2-product-review/recheck-r3-evidence/seal.json`: `4d2ceeb4450983f58daaa96f46ab108419fd05496df867c26ca48e113d43da69`
- `build/g04-f3-hold-u2-product-review/recheck-r4-plan.md`: `d113355ef7de3d96ab1b01f82dbba306dc4cba61311a33cfc45c6ccd7d389395`

|후보 path|raw SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`773a1de7f00f8b742dcd7765ab7661fe23c78cd0bddce6ab061375491911e150`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`5e9597e4e504341d998f2e869fce86dcd2ad53d8403db22ebf585518b31e6b7b`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`8d9b4879337c2ef46907d324186a24f867f610c6e38bcda382fa22709dbcaff4`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`96568f5492db410450f01220b75356715e717a818074c357515464533f92a320`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`0adcd72d91d9216a9007d60a18b3d6cdd98c65fd91a6913ae5ecbeaaade7032f`|
|`tests/integration/test_management_commit_isolation.py`|`fae88bcd39772f5ff470dc19f1747ecd4f546cabca4dcef24c22c6e24f10cdb7`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`fc2734c10120a6ae0c09d8e9b3725fbe0ab1945bfa0aca7293b6ce8854121e54`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`ba37d5ba19262e5e3000ca39f0451f6450a21e3c9c44cbb3b7a2b23193280da7`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|

계획은 `recheck-r4-plan.md`, 정확 입력은 `recheck-r4-evidence/inputs.json`·`probe-inputs.json`, 독립 delta·AST는 `delta.patch`·`static-review.json`, 실행·변이 첫 실패는 `result-audit.json`과 각 XML/phase/log에 있다. 원/정정 probe bytes는 `hand-probes/`, 판정에 필요한 합성 관측은 `retained-observations/`에 복사했다. 원 R1/R2/R3 봉인 자료·후보15·입력 불변 확인은 `final-check.json`, 신규 자료의 hash 결속은 `seal.json`이다.

미실행: 회귀2338·288 반복·전체 suite·coverage/wheel·실제3.11·원격CI·실장비/음성/모델/vault·native I/O hard timeout·모든 rollback/close 장애의 전수 검증. 이전2302/36을 이번 후보의 실행 수치로 옮기지 않았다. 원 R1~03 종결은 유지되지만 그 전체 증거를 새로 반복하지 않았다. 제품/시험/공유문서/배정표/Git 수정·다른 pane 조작·위임0. 본 보고는 원 결함 정정의 독립 재확인이고 최종 공개 승인이나 설계 전체 보장이 아니다.


## Product review R5 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R5 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, 입력은 작성자 report `071a881b…`의 정확23(source19=runtime7+시험12, 문서4)이다. 원 U2P-R-01~04는 CLOSED를 유지한다. 특히 원 native-debt 반례2를 바이트 그대로 재실행해 PASS했고, 새89의 원 primary/cleanup·실 ACK 단언도 통과했다. 이전 보고·봉인·실패·MASKED·INVALID는 변경하지 않았다.

U2P-R-05 · **S2 OPEN — 기존 GS02의 현재 후보 재현**이다. 별도 결함을 중복해2건으로 세지 않는다. 영향 모듈 CRLF 실행의 `tests/integration/test_index_failure.py::test_external_corruption_is_read_once_during_unsettled_recording[GS02-F1-PCM-01]`이 원 `:451`의 stop 호출에서 `src/recoryn/app/recording.py:1007`의 `RecordingError('STOP_REQUIRES_ACTIVE_SESSION')`로 실패했다. setup/teardown은 PASS다. 원 R7은2트랙, 이번에는1트랙에서 같은 종료 실패 계열이 재현됐으며 원인이 같다고 단정하지 않는다.

실패한 합성 DB는 원본에 SQLite open을 하지 않고 DB 파일을 별도 복사한 뒤 readonly로 읽었다. 원 DB hash는 읽기 전후 동일했다. 상태는 **INTERRUPTED/v2/g3, catalog chunk0**, staging에는 audio PCM **192000바이트**가 있다. 파일 크기 존재만 확인했으며 accepted 전체의 byte 일치·완전 복구·전원 내구성을 입증한 것이 아니다. 원 사용자 DB나 실장비는 사용하지 않았다.

원 GS02 함수·env·입력/stop/PCM/오류 기대를 그대로 부르는 별도8행(tracks1/2×4)의 한정 재현 시도도 **7 PASS/1 FAIL**이었다. 실패한 repeat1/track1에서 투명 `_fail` 관찰은 첫 `ValidationError('Cannot verify writer deletion intent')`, 뒤의 `RecordingError('SEALER_FAILED')`를 기록했고, 저장된 첫 `_writer_error` 타입은 ValidationError였다. 마지막에는 같은 STOP_REQUIRES_ACTIVE_SESSION이었다. 이는 현재 입력에서 미재현 상태를 유지할 근거가 아니라 **재현됨/원인 미확정**으로 기록할 근거다. 관찰자 유무가 다른 두 실행을 같은 interleaving 증명으로 합치지 않았다.

정적 연결은 `recording.py:199`의 첫 오류 보존·입력 차단, 소비자 `_loop`의 오류 처리·`_mark_interrupted`, `_seal_loop`(:794)에서 seal/등록 오류 후 중단·남은 writer abort, `stop`(:990)의 active-state 검사다. 이 경로는 INTERRUPTED·chunk0·종료 거부를 설명한다. capture의 삭제 검증에서 같은 문구로 합치는 여러 분기가 있어, 관찰된 메시지만으로 readonly SQLite 오류·names의 off-root 관측 경쟁 등 정확한 최초 분기를 확정하지 않는다. R7의 누락된 primary도 이번 것으로 발명하지 않는다.

최소 후속은 GS02를 S2 OPEN으로 두고 최초 예외의 traceback/cause와 실제 capture/receipt/version/stamp cut을 분기별로 보존하는 결정적 시험을 작성하는 것이다. 특히 `_writer_names`의 실제 off-root names 읽기 후 version/stamp 변경과 `_append_check`의 R 반환 cut을 구별할 필요가 있다. 옛 names 관측·실제 새 READY·옛 관측 반환을 barrier로 고정하고, **실제 target 삭제는 거부하되 무관 관리 검증 실패나 오래된 관측이 녹음을 중단시키지 않는** 손 oracle를 유지할 것을 권고한다. 특정 예외를 일괄 무시하거나 deadline·허용 손실·원 기대를 완화하지 않는다. 원인 정정과 같은 입력의 성공·부정 대조 전에는 전체 인수를 권고하지 않는다. 후보를 수정하지 않았다.

나머지 제품 정정에 대한 독립 의견은 다음과 같다.

|정정/결정|대조와 의견|
|---|---|
|`:memory:` 수명|JobStore가 native 연결1개를 유지하고 physical path coordinator를 만들지 않아 BASE 의미를 복원한다. 두 memory store의 독립성과 native 동작을 직접 확인했다.|
|시계·Job lock|재조정의 `_entry_clock`과 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. `_ensure_open`은 해당 진입에서 actual RLock 아래 관측됐고 본문의 재검사도 유지한다. 공개 예외/새 만료를 늘리지 않는다.|
|AM3P-01 `_stage_intent`|prepare I/O 앞 reserve와 publish 앞 D 소유를 구별한다. 생산 source의 `_publish_intent` 호출은 `_stage_intent`의1곳이고 publish 때 실제 loan/request를 확인했다. 단순 root mutex를 D 대신 쓰지 않는다.|
|names·append|names 열거를 root 밖에서 하고 version/stamp를 재검사한다. valid/current/unfenced capture index는 R0, 불명·fence·authority 무효 때 R fallback이라는 AM3 원칙은 타당하다. seal_phases는 BASE bytes 그대로이며 전체49행이 실행됐다. 다만 GS02의 실제 실패는 이 정상 계약 전체가 아직 닫히지 않았음을 보여준다.|
|오류 채널·receipt|FileNotFoundError 등 기존 ValueError/OSError 계열을 기존 ValidationError 채널로 복원하는 방향은 타당하다. capture-index stale과 관리 receipt 수명을 분리하고, 옛 cut은 version/epoch/stamp/receipt identity가 같은 경우에만 무효화한다. actual 새 READY를 만든 독립 손 대조에서 보존됐다.|
|AM2 F4→5|명시적 root 범위 변경이며 단순 시험 관측 적응이 아니다. Δ≤1.5·FIFO 식·r 무클램프는 유지한다. 추가 pending writer1, 마지막 payload≤16MiB·handle≤2는 선언/설계 상한으로 구별하며 RSS/OS peak 실측으로 세지 않는다. 정상 profile89 PASS가 모든 부하의 무손실 증명은 아니다.|
|R7-DEAD-01|미사용 private2 helper와 None arm 삭제를 확인했다. source/tests/scripts/packaging의 텍스트·AST 참조0, 남은 호출은 observation을 공급한다. BASE DDL literal은 그대로다. 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달을 구별하는 결정이 타당하다.|

AM3·AM4 외부4파일은 BASE의 test 함수·parameter decorator·ID가 모두 동일했다. blocked_reason은 private actor를 실제 D 예약에 맞추고 pending token을 관측한다. publication4행은 실제 rival D pending→grant 뒤 BEGIN을 보며 원 OLD/NEW/CAS 단언을 유지한다. track_health는 실제 health CAS 접점으로 barrier를 옮기고 Path.iterdir/os.scandir/os.listdir의 실제 outside 양성·inside0 감시를 보존한다. deletion_history_authority는 UI의 실제 비동기 close ACK를 bounded wait하고 단언하며, 입력/기능 기대/START census나 UI source를 바꾸지 않는다. source19 밖 시험을 추가 수정하지 않았다.

소유 시험의 추가 subtrace는 formal89/ID를 늘리지 않았다. 표본의 실제 post-COMMIT fence, native rollback 거부 뒤 primary·reopen row, valid health CAS8행의 저장 version/event 보존, 잘못된 receipt SQL0 등의 단언은 줄 통과만을 위한 호출보다 강하다. 모든 새 helper를 독립 완전 명세로 승인한 것은 아니다. FIX3-OBS01의 INTERRUPTED/v2는 BASE 전이 근거이고, R8HAND01은 일관되지 않은 event/track epoch의 선행 검증을 구별한다. R9HAND02는 BASE와 동일한 `domain/capture_health.py:133`의 EXACT_SOURCE 규칙에 따라 **21−10=11≠lost10**이라 CAS 전에 HEALTH_UNREADABLE이다. end와 lost를 함께 바꾼 별도 유효8행이 CAS StateConflict를 확인하므로 두 경계를 혼동하지 않는다. 제품 반환값으로 기대를 역생성하지 않았다.

직접 실행 결과는 다음과 같다. 시간은 부모 wall 초다. 모든 XML은 완결, 고유 node/선택 일치, ERROR/SKIP0이며 setup/teardown PASS다. 각 선택은 자동 retry 없이 한 번이다.

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손6+원 native-debt2|8|8|0|4.027|
|신규89 LF|89|89|0|97.385|
|신규89 CRLF|89|89|0|97.709|
|지정 영향13모듈 CRLF|4385|4384|1|709.679|
|GS02 한정 반복8|8|7|1|63.410|

정적3은 새 cache에서 모두 exit0(Ruff/format/mypy 0.296/0.166/5.430초)였다. 영향 모듈은 다음과 같고 누락/추가0이다.

|모듈|실행수|
|---|---:|
|`tests/integration/test_blocked_reason_flow.py`|357|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_job_publication.py`|3|
|`tests/integration/test_seal_mutex.py`|102|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_job_case_space.py`|1433|
|`tests/property/test_publication_case_space.py`|637|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_jobs.py`|79|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, child는 physical base interpreter 직접 spawn으로 PPID 단일 hop을 확인했다. cwd/rootdir/설정/PYTHONPATH·실제 recoryn 출처는 각각의 BASE archive+정확23 overlay 사본 src였다. LF/CRLF raw를 따로 고정하고 사후 전 파일 raw 동일을 확인했다. `-I -B`, offscreen, no:cacheprovider, ResourceWarning error, offline guard를 유지했다. 모든 cache/TEMP/basetemp는 `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/` 아래이며 공유 Git 쓰기0이다.

변이는 최대6으로 마쳤다. 각각 새 사본·단일 연속 span, 무관 L01 control→손 target 순서, forward/reverse raw 복구·예측 SHA 일치다. control6 PASS, target6 call FAIL이다. 6 KILLED, MASKED/감사만 검출/SURVIVED/INVALID는0이다. 실제 검출 형태를 구별한다.

|변이|첫 실제 실패|분류/한계|
|---|---|---|
|M01 Job 초기 `_ensure_open` lock 밖|손 `test_review_guards.py:14`, JOB_ENSURE_OPEN_REQUIRES_LOCK|runtime lock 불변식 KILLED. 이것만으로 모든 close 경쟁을 증명하지 않음|
|M02 memory를 physical owner로 결속|memory 정상 생성 call에서 WinError123 OSError, pathlib stat|KILLED: 유효 memory 입력의 constructor 실패. setup/import/선택 오류나 assertion kill로 오표기0|
|M03 정상 append index를 R fallback으로|손 :41, NORMAL_APPEND_ZERO_SQLITE_READ_CONNECTIONS|실제 R1 대 기대0, KILLED|
|M04 capture stale에서 authority 전역무효화|손 :50, CAPTURE_STALE_IS_NOT_MANAGEMENT_REVOCATION|실제 receipt/epoch/valid 보존 불일치, KILLED|
|M05 old-cut 동일 비교 제거|손 :60, OLD_OBSERVATION_CANNOT_CANCEL_NEW_READY|실제 새 READY receipt를 취소, KILLED|
|M06 stage publish의 write 예약 생략|손 :68, INTENT_PUBLISH_REQUIRES_REAL_D_RESERVATION|actual current loan=None, KILLED|

변이의 성공은 정상 후보 GS02 실패를 덮지 않는다. 원 R3/R4의 MASKED/INVALID를 바꾸거나 같은 숫자로 합산하지 않았다.

고정 입력 raw SHA256은 다음과 같다. read-snapshots는 읽은 당시의 원문을 보존한다.

- `build/g04-f3-hold-u2-implementation/report.md`: `071a881b14f9e87b8db52917f5245f2a3eacf3407f68c47132e93e8a17e49a36`
- `build/g04-f3-hold-u2-implementation/seal.json`: `0acdd3926972b843693292a52c8b3b81251f034d0b4f62923961557a2cf8e931`
- `build/g04-f3-hold-u2-implementation/final.json`: `9045c29544e6f74d29da966c31fa52a2b9e7bb2cf1f52d4192b423f5f1110f10`
- `build/g04-f3-hold-u2-scope/amendment-am2.json`: `bc49535cecc22c84ca1ee49112f44c2113c19c69880387e0b54ed15326adcb44`
- `build/g04-f3-hold-u2-scope/amendment-am3.json`: `61f38e0b2cf706ee33b5ccd934ae32f98bc90d095ae25e12b598cfb9cf9e8886`
- `build/g04-f3-hold-u2-scope/amendment-am4.json`: `e6564d4825226cdd4d8455940ce44bc9b7c7b7512565c75cc16fd971f5b7316d`
- `build/g04-f3-hold-u2-scope/decision-r7-dead-01.json`: `ecf079c4eb05ff6179413fcf1beab4709a3c90d9d1abba99f267370fd4cf1b4a`
- `build/g04-f3-hold-u2-product-review/recheck-r4.md`: `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49`
- `build/g04-f3-hold-u2-product-review/recheck-r4-evidence/seal.json`: `56241fd7c1a3d29b19d64490f7913a64b83308f4fc5842677e8f48ee69bc6d50`
- `build/g04-f3-hold-u2-qa/report-r1.md`: `2878875155f57a3b5b91ae84f8046973e29055aec19aa06d61735be704f16f28`

|source19 상대 path|raw=LF SHA256|
|---|---|
|`src/recoryn/app/recording.py`|`d2895f8b3338d87994c7592121d258e4391a774b3ba1cac7f16dbb9400092b0d`|
|`src/recoryn/content/store.py`|`2a862aeb69e9dbd51b6976d4038ed0f824872b61bac3ec8c528315aee50c8451`|
|`src/recoryn/jobs/__init__.py`|`80fb17bdc05d7eea6b0b4abff689937a85e9a6c5141eb33ef3254b9a4fe66251`|
|`src/recoryn/storage/_coordination.py`|`9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`|
|`src/recoryn/storage/_library_db.py`|`80bcf8299e435a134b44e9363ae6699a41757423a762fcf6afb2a560f6b83559`|
|`src/recoryn/storage/chunks.py`|`788472e725625952c17077657ca0f6bb6736419f9d05370647df7ffd9cd9c844`|
|`src/recoryn/storage/library.py`|`79914279e89fa023b3876bf5a70609b53e48ca3f9a83adaa4209e0c941dd47e3`|
|`tests/integration/test_append_fencing.py`|`74c247cfb660de0a0844382de1167d17ff84bf0e02ff17371e050f2459bf5665`|
|`tests/integration/test_commit_publish_races.py`|`884f27e5a2b2b09c1d8a3eeaafb6cb7ae243cd2b28f7618ab6970fe6caaf45b0`|
|`tests/integration/test_management_commit_isolation.py`|`48567baa2cc3760c681c37b74dd194018e2312be7947204188443776ebefc837`|
|`tests/integration/test_pending_deletion_restart.py`|`e3cececdb01d41441c46bf986d2e9bfd452836877392ac1b92311bef51f0f20c`|
|`tests/integration/test_unfinished_recovery.py`|`6d8744c1b2f6f70f85db8b8643a2d5534cc5de8ce840201907e419b5d22f336b`|
|`tests/unit/test_deletion_history_index.py`|`2d905a18bb2ff9b0c84e071e1d6264ffc9375bbd217c51bf4e84d025bcfe573b`|
|`tests/unit/test_library_db_lanes.py`|`16c635bc5aad9af9972f0629cc7af61fd85b2fc813f6f7a6511ff6d930db9dd1`|
|`tests/unit/test_storage.py`|`8918ec57721427ef83a2a77035c775c1b4979cf0be2e63300b161d37655ca6ca`|
|`tests/integration/test_blocked_reason_flow.py`|`6f316141d98a53abe167e992b4c0bf5c8d9bd5ed86c48340cb3f42d93f933fa3`|
|`tests/property/test_publication_case_space.py`|`ce8f6a8943c65b742ed3bc58f3d958313e000c297c67158fc967ada0b43e3a39`|
|`tests/integration/test_track_health.py`|`37420926e89e27dbcaf7c61541f375fa410739bbd624847bd6158496d6df05cc`|
|`tests/integration/test_deletion_history_authority.py`|`3feca6ed4bdc5a14a6a93aab6f2ae448776126e5bf2e1a677db273a33861cbad`|

정확23의 문서4는 입력 hash를 고정했지만 이번 제품 검토에서 그 의미를 최종 승인하지 않는다. 작성자 전체31328/coverage7/wheel/QA tree ce7488d의 성공은 읽기 증거다. 이를 내 독립 전체 성공으로 옮기지 않았다. 내4385에서 발생한 FAIL을 작성자 전체 PASS로 소거할 수 없다.

실행/첫 실패/출처는 `recheck-r5-evidence/result-audit.json`·각 XML/phases/log, GS02 원자료는 `gs02-first-failure-forensic/result.json`·`gs02-attempt8/`·`retained-observations/`에 있다. source/계약/손 검토는 `static-review.json`, `hand-scope-audit.json`, `external4-BASE.patch`, `fix5-to-final.patch`, root 판정 snapshot에 남겼다. 입력·원1~4 봉인 보존과 신규 자료는 `final-check.json`·`seal.json`으로 결속한다.

미실시: 전체 suite 재실행, coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault/서비스, GS02 최초 내부 분기의 결정적 재현·수정 후 종결, recovery로 accepted PCM 전량 복구 입증. root/p9 QA-R2는 별도이며 이번 S2 OPEN을 먼저 다뤄야 한다. 공유 source/tests/docs/배정표/원 후보/Git 수정, 다른 pane 조작·위임0, 자기 최종 승인0이다.


## Product review R6 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 1 / S3 0.**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R6 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`, FIX-R11 정확23(source19+문서4), 작성자 report `10a74d7c…`를 고정했다. 후보·공유 source/tests/docs/배정표/Git·원 보고를 고치지 않았다. 작성자 전체 성공은 읽기 증거이며 최종 통합·공개 승인은 root 소관이다.

U2P-R-01~04는 CLOSED를 유지한다. 원 native-debt probe2도 바이트 그대로 재실행해 PASS했다. **U2P-R-05의 stale names→writer 중단 원인 정정은 확인**했다. 실제 directory mtime 경쟁을 만든 손 대조가 진행됐고, 원 GS0224회에서 `_fail` 호출·`_writer_error`가0이었다. 다만 GS02 원 프로그램 전체 수락은 아래 새 조회 실패 때문에 종결할 수 없다. 기존 실패·원본·이력·MASKED/INVALID는 그대로 보존한다.

U2P-R-06 · **S2 OPEN — GS02 tick의 비등록 조회 거부와 원 시험 계약 불일치.** 원 harness/관찰자를 CRLF bytes 그대로 새 사본3개에서 실행했다. 첫8과 둘째8은 PASS, 셋째8은7 PASS/1 FAIL이었다. 실패는 `test_review_gs02.py::test_review_gs02_repeat[GS02-owned-0-2]`(3번째 사본, repeat0,2트랙), 원 `tests/integration/test_index_failure.py:445`의 `not thread.is_alive() and errors == []`다. 실제 오류 목록은 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`1개였다. setup/teardown은 PASS다.

tick에서 `_journal_prefetch`/관리 consume 뒤 `library.chunks('rec')`를 호출한다. shared `consume`은 StateConflict를 잡아 DELETED로 반환하므로 그 지점이 원인이면 tick의 첫 비교는 AssertionError가 된다. 관측된 **StateConflict는 뒤의 chunks 호출에서 나온 것**으로 소스상 구별된다. 내부의 정확한 raise 지점/fence·gate 상태는 이 원 harness가 저장하지 않아 미확정이다. 이는 이전 writer ValidationError·SEALER_FAILED·stop 거부와 다른 cut이며, 새 RetryWriteObservation의 공개 유출로 오표기하지 않는다.

이 행의 관찰에는 `_fail`0, `_writer_error=None`, `storage_failed=False`가 남았다. stop·PCM 검증에 도달하기 전에 조회 단언이 실패했으므로 해당 행의 FINALIZED/전량 PCM/3ACK를 성공으로 계산하지 않는다. 다른23행의 성공으로1 FAIL을 소거하지 않았다. 그 뒤 별도 영향3068은 모두 PASS였지만 이 반복 실패를 재시도해 통과시킨 근거로 사용하지 않는다.

최소 후속은 chunks 진입의 동일 오류 traceback/cause·purpose·target fence stamp·실제 S/H/K/owner/ACK 상태를 한정 관찰해 원인을 고정하는 것이다. 소스 경로는 `library.py:2454`의 chunks→`_sql_section`→get_session/_live이며 target 재조정·허용된 경합 거부 등 여러 지점에서 같은 공용 code를 낼 수 있다. **정당한 일시 거부라서 원 시험의 내부 가정이 틀린 것인지, 원 GS02의 healthy lookup 계약을 깨는 제품 동작인지 root 판정이 필요**하다. 전자여도 기대 적응은 계약 결정/별도 배정 뒤 해야 한다. 조회 오류를 무조건 무시하거나 fence를 건너뛰고 성공을 주거나 deadline을 늘리는 정정은 권고하지 않는다. 이번에는 제품·입력·손 기대를 바꾸지 않았다. S2 한 건으로 추적하고 GS02 전체 인수는 보류한다.

원칙별 독립 대조는 다음과 같다.

|경계|실제 확인|
|---|---|
|capture 상한/target fallback|실제 `_list_journal` 반환 뒤 directory mtime를1ms씩 바꿨다. clear/무관 malformed body는 최대3 names 뒤 actual target R로 진행하고 continuation도 통과했다. 10ms가 먼저 끝나면 names가3보다 적을 수 있다. 새 receipt/epoch 갱신0.|
|삭제·손상·hint|실제 committed target 삭제 row, target journal entry는 거부했다. unknown `.tmp-*`, 손상 generation row는 ValidationError로 거부했다. hint는 names-only negative이고 다른 session body를 열거나 positive authority를 만들지 않는다.|
|register 단일 deadline|admission churn과 최종 guard churn 성공 시 actual chunk1/INSERT1/guard1이었다. body를 재실행하지 않았다. deadline은 실제 clock 출발값에서5초 원 예산, 첫 관측 중6초를 넘겨 permit OperationalError/code5/origin=permit, chunk0/INSERT0을 확인했다. native BUSY 실측이라고 세지 않는다.|
|최종 guard와 child|guard의 target 확인 중 실제 parent transaction·tx_depth1·같은 parent object와 native debt가 유지됐다. 별도 child는 committed7을 읽고 parent의 pending8을 보지 않았다. parent 복원 뒤8을 읽고 COMMIT 후 독립 연결에서8을 확인했다.|
|child 오류·close|실제 child의 없는 table OperationalError가 같은 객체로 전파됐고 parent/active/debt를 복원했다. 열린 child barrier에서 owner CLOSING·active1·close 미완료를 확인한 뒤 반환 후 실제 CLOSED/active0으로 끝났다. 일반 mismatched nested-lane 거부를 없애지 않았다.|
|root·권위·비등록|target SQL helper는 root 밖에서 실행된다. 관리/health/read의 처리와 register/read kind를 명시 분기하고 purpose 문자열로 추론하지 않는다. 관리의 기존 names-publication 거부 기대도 신규89에서 유지됐다. 단 위 R06 때문에 모든 비등록 조회 동작이 수락됐다고 주장하지 않는다.|

capture의 총3회/10ms budget은 fence 소유이고 read helper가 내부3배 retry를 보태지 않는다. register는 admission/final guard×각2 read cut=4 cut, cut마다≤3회/10ms이고 같은 원 deadline을 추가 상한으로 쓴다. OS/native I/O 자체나 names hint의 directory 규모 비용을 hard realtime 상한으로 세지 않는다. target proof는 provider/해당 entry/해당 RAM negative cut을 묶고 다른 session stamp/global epoch를 전체 권위로 사용하지 않는다. positive history receipt와 저장·복원 가능한 운영 권위를 발급하지 않는다.

45개 호출점의 파일·행·caller/callee가 실제 AST와 모두 일치했다. 이 대조는 해당 표의 구문 결속이며 모든 미래 callback/예외 interleaving의 완전 증명은 아니다. source는 R9 대비 runtime3(_coordination/_library_db/library)+lane 시험에 집중됐다. public register/등록 body/최종 guard·기존 transaction/debt cleanup의 핵심 메서드와 BASE DDL literal은 AST/값 동일을 확인했다. 기존 formal parameter/ID·89 분모와 src의 ambient sys.exc_info/sys.exception0도 유지됐다.

실행 결과(각 사본 선택1회, 자동 retry0, 부모 wall 초):

|선택|수집|PASS|FAIL|초|
|---|---:|---:|---:|---:|
|독립 손12+원 native-debt2|14|14|0|4.628|
|원 GS02 첫8|8|8|0|67.924|
|원 GS02 둘째8|8|8|0|65.249|
|원 GS02 셋째8|8|7|1|62.069|
|신규89 LF|89|89|0|98.614|
|신규89 CRLF|89|89|0|99.926|
|지정 영향14모듈 CRLF|3068|3068|0|384.103|

모든 XML은 완결·node 중복0·고정 선택 일치, setup/teardown PASS, ERROR/SKIP0이다. GS02는8개의 같은 입력을3사본에서 실행한24회이며 새로운 semantic24행 분모가 아니다. 전체 pipeline launcher exit0은 증거 생성 완료이고, 각 process/XML의 FAIL을 PASS로 바꾸지 않는다. 정적3은 새 cache에서 exit0(Ruff/format/mypy 0.280/0.172/5.450초)이다.

|영향 모듈|실행수|
|---|---:|
|`tests/integration/test_append_durability_crash.py`|120|
|`tests/integration/test_append_fencing.py`|173|
|`tests/integration/test_commit_publish_races.py`|25|
|`tests/integration/test_deletion_history_authority.py`|298|
|`tests/integration/test_index_failure.py`|76|
|`tests/integration/test_management_commit_isolation.py`|27|
|`tests/integration/test_track_health.py`|383|
|`tests/property/test_append_durability_model.py`|860|
|`tests/property/test_track_health_case_space.py`|168|
|`tests/unit/test_append_durability.py`|52|
|`tests/unit/test_index_failure.py`|272|
|`tests/unit/test_library_db_lanes.py`|37|
|`tests/unit/test_seal_phases.py`|49|
|`tests/unit/test_track_health.py`|528|

부모 product import0, physical interpreter direct spawn/PPID 단일 hop, 실제 cwd/rootdir/설정/PYTHONPATH·recoryn import는 각 사본 src였다. raw BASE archive469+정확23 overlay, Python만 CRLF 변환·원 -text bytes 보존, 전체 선언 파일 raw 사후 동일을 확인했다. 원 GS02 harness의 실제 CRLF bytes는 R5 파일과3사본 모두 같다. no:cacheprovider/-I/-B/offscreen/ResourceWarning error/offline guard를 유지했고 cache/TEMP/basetemp는 `recheck-r6-evidence/` 안이다. 공유 Git/원 후보 쓰기0이다.

변이는 최대5에서 멈췄다. 단일 연속 span/새 사본/control L01→target 순서, 정역 patch의 원 raw 완전 복구·예측 mutant SHA 일치를 확인했다. control5 PASS다. **4 KILLED/1 MASKED, SURVIVED·INVALID·감사만 검출0**이며 KILLED의 구체 목표를 구별한다.

|변이|실제 결과|분류|
|---|---|---|
|M01 stale names를 ValidationError로 복귀|capture clear 진행 oracle가 actual ValidationError로 실패(`test_review_r6.py:55`)|KILLED|
|M02 stale-exception 경로의 재관측 상한 제거|names4가 실제 도달해 CAPTURE_NAMES_BOUND_MAX3 실패, 뒤의 positive 실패(:55)|KILLED, hang/timeout 검출로 세지 않음|
|M03 target verdict의 journal entry 무시|실제 target entry가 있는데 fence body가 진입, ACTUAL_TARGET_OR_CORRUPTION_MUST_REFUSE(:58)|KILLED|
|M04 외부 register permit adapter를 private Retry로 교체|control/target 모두PASS. 내부 `_register_chunk`(:2405) adapter가 먼저 OperationalError/code5/origin=permit로 정규화|MASKED, 바꾼 외부 branch 미도달. 외부 adapter 감도/kill 미입증|
|M05 child 반환 parent 복원 삭제|실제 current=None 대 원 parent 불일치, CHILD_MUST_RESTORE_EXACT_REAL_PARENT(:134)|KILLED|

M05의 test-finally는 원 assertion FAIL을 남긴 뒤 실제 원 parent object를 cleanup에만 복원해 고아 loan/timeout이 원 실패를 가리지 않게 했다. 정상 실행에 fake TLS/view/권위를 주입한 것이 아니며 mutant를 성공으로 고친 것도 아니다. M04를 독립 보호에 가린 것으로 보존하고 추가 site·수정 mutant를 실행하지 않았다.

고정 입력 raw SHA256은 다음과 같다.

- `build/g04-f3-hold-u2-implementation/report.md`: `10a74d7c362483cd76650d286bf2870600103a196f5e87674af7db59513e001e`
- `build/g04-f3-hold-u2-implementation/seal.json`: `ddac1adad7efe1b880ddb6c3b45c14c86b30f99e298de89b4a4522618685024c`
- `build/g04-f3-hold-u2-implementation/final.json`: `645654813d9e55213d927e266f5d6b123e0d5b03594e30edc81ba37b3f5d638e`
- `build/g04-f3-hold-u2-implementation/fix-r11/spec-exact23-final-r2.json`: `0ee2a8a30dc8c33b067fb14ef8e1bacdbee3e15e9d451992f90e425b21b1a50e`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.md`: `7ee1e771636d2556bb294ab10bce54dd28d927cebf02e07d1a5a36f08ad287f9`
- `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.json`: `b779983bfbc61b4eb38245516a3fbdc5be96a0f46cdd28bb9f43d5d132f70f40`
- `build/g04-f3-hold-u2-implementation/fix-r11/plan-clarifications.md`: `a646458b9f01adb331a8f2d73c06edab1a80ec3efcb6eb701a9023f139527e3e`
- `build/g04-f3-hold-u2-product-review/recheck-r5.md`: `5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a`
- `build/g04-f3-hold-u2-product-review/recheck-r5-evidence/seal.json`: `aa0c5483a5e85aabaea7c5f7cea099ad85c8081e5f60adb6b99d635bd775ffee`

|R11 핵심 변경 후보|raw=LF SHA256|
|---|---|
|`src/recoryn/storage/_coordination.py`|`cf235ba8a6cdea0c0796acf294b33b6be0a6177d2a70180d6ec7ce114f6ec003`|
|`src/recoryn/storage/_library_db.py`|`b5c9e8a6ac922612d9a61180c66410bb736386d9140fe75c98a4f3d28996dd67`|
|`src/recoryn/storage/library.py`|`a6e05842c4c7f2e66b03dc630a997526507dfd721649609926d1862efdabbec3`|
|`tests/unit/test_library_db_lanes.py`|`bbaa6a4df2a8075e9f6334dc9a574f4e7ecc95978eb2767016a927ca2a7408b7`|

정확23 전체 hash/path는 `recheck-r6-evidence/inputs.json`, 실행 입력/원 GS02 bytes 결속은 `execution-pins.json`·각 spec/newline-map, 결과/첫 실패는 `result-audit.json`·각 XML/phases/log다. `residual-analysis.json`은 R06의 source상 deduction과 미확정 지점을 구별한다. 호출점/AST·원 판정은 `static-review.json`·`root-verdict-snapshot.json`, 원 자료·후보 불변과 관측 사본은 `final-check.json`·`retained-observations/`, 신규 봉인은 `seal.json`에 있다. build 경로는 버전 문서로 존재하는 링크라고 표시하지 않았다.

미실행: 전체 suite/coverage/wheel 재실행, 실3.11·원격CI·실장비/음성/모델/vault, 비협조 외부 actor의 무제한 변경·I/O hard deadline, R06의 내부 raise 지점 결정적 추적과 수정 후 종결, 모든 관리 API의 churn 중 성공. 작성자 전체31326 PASS/skip2와 coverage7/wheel은 읽기 감사 자료이며 내 전체 성공으로 옮기지 않았다. 문서4는 hash 고정만 했고 의미·최종 공개를 자기 승인하지 않는다. root/p9 QA-R2와 최종 인수 전에 R06의 제품/시험 계약을 판정해야 한다.


## Product review R7 - verbatim

**CHANGES_REQUESTED — OPEN: S0 0 / S1 0 / S2 2 / S3 3. U2P-R-06은 CLOSED(재확인).**

G04-F3-HOLD-U2-PRODUCT-RECHECK-R7 비작성자 재확인이다. 검토자 rcy-claude-pb(w5:pB)는 **같은 pane, 다른 세션**이다. 이전 pB(Codex)의 산출물을 작성한 세션이 아니며 R12~R15 작성자(root rcy-claude04)와도 다른 세션이다. 작성자와 검토자가 모두 Claude이므로 이 검토는 **D06 예외**이고, 인간 전문가나 실장비 검증을 대체하지 않는다. D07에 따라 하위 에이전트 2개(perf, test-adapt)를 이 세션의 일부로 썼다. 그 결론은 내가 산출물로 확인한 것만 넣었고, 확인하지 못한 것은 추정으로 표시했다. 자기 결과를 최종 승인하지 않으며 최종 인수·공개는 root 소관이다.

## 고정 입력

BASE `cf1e561`이다. 대상은 정확 23개이고, spec은 `fix-r15/spec-exact23-r15.json`(`c154fca8…`)이다. 23개 출처 bytes는 모두 spec의 LF hash와 일치했다. `base.tar`의 469개 member는 `git ls-tree -r cf1e561`의 blob과 누락·추가·불일치 없이 같았다. 판정 R12-ACK01 `460dd1b7…`, R13HAND01 `986ef0c0…`, 작성자 보고 R12 `0c25954c…`·R13 `e2594b7b…`·R14 `f5351779…`·R15 `63b7af5f…`, 직전 `recheck-r6.md` `381ee677…`도 고정했다. 전체 hash는 `recheck-r7-evidence/inputs.json`에 있다.

R11→R15 사이 제품 변경은 직접 diff로 확인했다. 바뀐 파일은 `src/recoryn/storage/library.py` 하나뿐이고(`a6e05842…`→`c04e5ce0…`), R13→R15 제품 diff는 0이다. 다른 runtime 6개는 R11과 bytes가 같다. diff는 `recheck-r7-evidence/diffs/`에 있다.

## 판정 요약

|ID|심각도|상태|요지|
|---|---|---|---|
|U2P-R-06|S2|**CLOSED(재확인)**|원 GS02 harness를 새 CRLF 사본 3개에서 24행 실행해 모두 PASS했다. GS02 tick의 chunks가 fence 상태에서 query-only proof로 committed 값을 읽는다|
|U2P-R-07|**S2**|OPEN|capture scope 안의 최상위 get_session/chunks가 더 이상 capture 문맥으로 재조정하지 않는다. R11 대비 동작이 바뀌었고(성공→거부), ACK01의 "Capture paths unchanged"와 어긋난다|
|U2P-R-08|S3|OPEN|일반 조회가 거부된 직후 fence가 지워지면 두 번째 proof가 None을 돌려주고 원 거부를 다시 던진다. committed 상태이고 fence도 없는데 조회가 실패한다(R11 대비 회귀는 아님)|
|U2P-R-09|S3|OPEN|같은 committed 상태에서 fence 유무에 따라 공개 오류 literal이 2곳 다르다. R15 손 oracle #8·#10은 fence 쪽 literal을 기대값으로 고정했다|
|U2P-R-10|S3|OPEN|시험 충분성 공백이다. M05가 생존했고, R15 부분 경로 일부(1·5·6a·7·8)는 분기를 판별하지 못하며, #10의 복원이 불완전하다|
|U2P-PERF-01|**S2**|OPEN|정확성 결함은 아니지만 U2가 들여온 사용자 관측 성능 회귀다. 세션 수에 비례하는 GUI 목록 경로와 5 s 감사가 10~70배 느려지고, 8,000 세션에서는 영수증(30 s) 만료로 `list_sessions`가 실패해 UI에 빈 목록이 뜬다. 후속 단위가 필요하다. 지원 규모에 따라 S1로 올릴 수 있다|

U2P-R-01~05는 이전 재확인의 CLOSED 상태를 유지한다. 이번 범위에서 다시 열 근거를 찾지 못했다.

## (1) R12/R13 제품 변경 검토

**구조.** R12는 `_reconcile_entry_target`에 경합 재시도를 넣었다. 재시도 대상은 root 또는 S의 try 획득 실패로 표시된 attempt뿐이고, 1 s 안에서 최대 1000회, 1 ms 간격으로 root 밖에서 한다. R13은 `_query_only_read`/`_query_only_cut`을 추가했다. get_session·chunks·sessions_page(list_sessions 포함)에 붙어서, fence가 있으면 별도 readonly R snapshot(`readonly_snapshot`)으로 committed 값을 읽는다. 이 경로는 fence를 지우거나 ACK를 만들지 않는다. 같은 세 조회의 일반 경로는 `_sql_section(query_only=True)`로 진입 재조정을 건너뛴다.

|조항|코드 근거|독립 확인|
|---|---|---|
|ACK01 값은 R committed snapshot에서만|`_query_only_read`가 반환하는 session row·descriptors·page rows는 모두 `readonly_snapshot()` loan transaction에서 읽은 값이다. 결과 타입 `_QueryOnlyResult`의 사용처는 세 공개 조회뿐이다(grep)|C probe(sanity): 외부 연결에 미commit PAUSED/v2를 열어 둔 채 fence 상태로 읽으면 RECORDING/1, stamp 유지|
|ACK01 owner/run/instance/epoch·삭제·stamp 전후 동일, 아니면 1 s 재시도 뒤 원 거부|`_QueryOnlyCut`(owner, instance, epoch, history_version, stamps, controllers=(registration, controller, run))을 R 읽기 전후로 비교한다. owner나 instance가 바뀌면 HISTORY_UNAVAILABLE로 즉시 거부하므로 조항보다 엄격하다. 그 밖의 변화는 재시도하고, 기한이 지나면 `SESSION_OPERATION_IN_PROGRESS`|Q1: 1회 stamp 변경 뒤 R cut 2번째에 성공하고 stamp는 새 값(2)을 유지(session/chunks/page). Q2: 매 cut마다 변경하면 1.002 s·116 cut 뒤 원 거부, committed RECORDING/1 불변|
|ACK01 ACK 위조·쓰기 fence 우회 없음|`_query_only_cut`은 ACK를 읽기만 하고 False도 그대로 둔다. proof가 write/control에 공급되는 경로가 없다. `_query_only_eligible`은 root, loan, bound, capture scope, sql_capture, owner local 안에서는 proof를 막는다|S probe와 M01/M03 kill(아래)|
|ACK01 capture 경로 불변|`_sql_section`은 capture scope나 sql_capture가 있으면 `retry_contention=False`로 원 단회 재조정을 유지한다. **다만 query_only 세 조회는 capture scope 안에서도 재조정을 건너뛴다** → U2P-R-07|capture-r15/capture-r11lib 차등|
|HAND01 (1) 읽기 뒤 stamp 유지|성공 경로에 `_sql_fenced` 변경이 없다|D probe 7상태×4조회 모두 stamp 전후 동일|
|HAND01 (2) stamp 0은 엄격 재조정 뒤에만|`_reconcile_sql_target` 끝의 `discard_when(session_id, fence_stamp)`만 fence를 지운다|S: 공개 `transition` 재시도 뒤 stamp 0, PAUSED/2 committed|
|HAND01 (3) 옛 snapshot은 새 fence를 지우지 못함|첫 root cut에서 `fence_stamp`를 읽고, R 읽기 뒤 두 번째 root cut에서 같은 stamp일 때만 지운다. `_TargetFences.add`는 전역 serial을 증가시키므로 새 fence의 stamp는 항상 더 크다|S: 엄격 R 읽기 직후 새 fence(2)를 발행하면 공개 `transition`은 `SESSION_OPERATION_IN_PROGRESS`로 거부되고 fence 2 유지, committed RECORDING/1 불변. M03(현재 stamp로 삭제)은 작성자 P10과 S가 모두 잡음|

S probe는 공개 쓰기 메서드를 거쳐 이 불변식을 관측한다. 작성자 P10은 사적 `_reconcile_entry_target(…, retry_contention=True)`를 직접 부르므로(TA-05), S가 공개 경로 결속을 보완한다.

**R12 재시도의 안전성.** 재시도는 경합 표시가 있는 `SESSION_OPERATION_IN_PROGRESS`에만 한다. 매 attempt마다 ACK, 권한, 삭제, stamp를 처음부터 다시 검사하므로 재시도가 엄격 판정을 완화하지 않는다. 비용은 지연뿐이다(최대 1 s). capture scope와 sql_capture에서는 재시도하지 않는다. 다만 이 분기를 지키는 시험 kill 근거가 없다(M05, U2P-R-10).

**삭제 판정 동치.** proof의 `.tmp-` 이름 검사, journal entry 존재, DB 삭제 행, reserved/known 검사는 BASE `_live`→`_writer_intent`와 같은 사실을 본다. D probe에서 db_row_only, journal_tmp, public_deleted, missing 상태의 결과가 fence 유무와 관계없이 같았다. 단 `_live`가 실패할 때 하는 `_invalidate_same_history_observation`을 proof는 하지 않는다. 이후 엄격 경로가 같은 오류를 만나 무효화하므로 안전성 영향은 찾지 못했다(관찰만 기록).

**controller 즉시 거부 조건.** `_query_only_cut`은 등록 controller가 `_live_owners`와 맞지 않거나 상태 tuple이 잘못되면 즉시 거부한다. `register_capture_controller`는 `_live_owners`를 먼저 넣고, 두 표 모두 살아 있는 객체를 지우지 않는다. `capture_control_state()[0]`은 항상 str이다(`recording.py:100, 331`). 따라서 이 조건이 정상 녹음 중에 우연히 성립할 경로는 찾지 못했다.

### U2P-R-07 · S2 OPEN — capture scope 안의 최상위 조회가 재조정을 잃음

R11의 get_session/chunks는 일반 `_sql_section` 진입에서 `_reconcile_entry_target`을 불렀다. capture scope가 있으면 그 문맥(실제 drained ACK)으로 fence를 정리한 뒤 읽었다. R15에서는 두 조건이 겹친다. `_query_only_eligible()`은 capture scope에서 False이므로(`library.py:1833`) proof를 쓰지 않는다. `_sql_section(query_only=True)`는 capture scope와 무관하게 진입 재조정을 건너뛴다(`library.py:5812–5832`). 결과적으로 이 위치의 조회는 proof도 재조정도 없이 `_live`에서 fence를 만나 거부된다.

같은 probe bytes(`probes/test_review_r7_capture.py`)를 R15 사본과 R11 library 사본(library.py만 R11 `a6e05842…`로 교체)에서 실행했다. 설정: 등록된 drained controller, capture scope 진입 뒤 새 fence 발행.

|조회|R15|R11 library|
|---|---|---|
|capture scope 안 get_session|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`, stamp 1 유지|RECORDING/1, stamp 0|
|capture scope 안 chunks|같은 거부|`[]`, stamp 0|
|`recover_session(capture_control=ctx)`, 엄격 section 직후 새 fence|`StateConflict('SESSION_OPERATION_IN_PROGRESS')`|성공(previous RECORDING → INTERRUPTED)|

실제 호출 위치는 `_recover_session`의 엄격 section 뒤 `get_session`(4315)과 `chunks`(4334)다. `RecordingService` stop 경로는 `recover_session(capture_control=…)`의 예외를 잡아 `DEFERRED`로 처리한다. 그래서 원본 손실은 없고, fail-closed 거부와 복구 지연으로 나타난다. 전제 조건(scope 재조정 뒤 새 fence 발행)이 좁아서 자연 발생 재현은 관측하지 못했다. 그래도 R11 대비 결정적인 동작 변경이고 root 판정 조건에 어긋나므로 S2로 둔다.

수정 제안(제품은 고치지 않음): `_sql_section`이 진입 재조정을 건너뛰는 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁힌다. 그러면 capture scope 안에서는 R11과 같은 원 단회 capture 재조정이 유지된다. 또는 root가 이 거부를 계약 변경으로 받아들이고 문서와 시험에 명시한다.

### U2P-R-08 · S3 OPEN — 두 번째 proof의 fence 소멸 창

get_session/chunks의 순서는 proof(None) → 일반 조회 → `StateConflict` → proof다. 두 번째 proof 시점에 fence가 이미 지워져 있으면 None이 되고, 원 거부를 그대로 다시 던진다(`library.py:2196–2199, 2807–2809`). 결정적 순서 probe(`probes/test_review_r7_race.py`)로 재현했다: 일반 조회 직전에 fence 발행 → `_live` 거부 → 같은 stamp를 `discard_when`으로 정리 → 두 번째 proof. 결정 시점의 세션은 committed RECORDING/1이고 fence가 없는데 get_session과 chunks 모두 `SESSION_OPERATION_IN_PROGRESS`였다. 같은 Library에서 바로 다시 조회하면 성공한다. R11에도 같은 순서의 거부가 있으므로 회귀는 아니다. 다만 GS02 healthy lookup 계약의 남은 틈이다. 제안: 두 번째 proof가 None이면 같은 1 s 예산 안에서 일반 조회를 한 번 더 한다.

### U2P-R-09 · S3 OPEN — fence 유무에 따른 공개 오류 literal 차이

D 차등 probe(`probes/test_review_r7.py`, LF·CRLF 동일)는 같은 committed 상태의 두 Library에서 fence 없음과 명시 fence 있음을 비교했다. 7상태 중 5상태는 4조회 모두 같았다. 두 상태가 다르다.

|상태|조회|fence 없음|fence 있음|
|---|---|---|---|
|`PRAGMA user_version=2`|get_session, chunks|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported library schema`|
|deleted_sessions 손상 status|sessions_page, list_sessions|ValidationError `DELETION_HISTORY_UNAVAILABLE`|ValidationError `Unsupported deletion status`|

두 경우 모두 fail-closed이고 stamp는 유지된다. 그러나 R13 보고의 "손상 행의 기존 공개 오류 literal 유지" 주장과 맞지 않는다. R15 손 oracle #8과 #10은 fence 쪽 literal을 기대값으로 고정했다. #8의 literal은 proof 내부 schema 검사(1934–1935, 기본 설정에서 도달 불가)가 아니라 R lane 열기의 `DATABASE_VERSION_INVALID`→`_raise_sql_failure` 매핑에서 나온다(TA-02. 작성자 coverage 3회 모두 1935 MISS를 직접 확인). 제안: proof의 공개 오류를 일반 경로 literal로 정규화한다. #8·#10의 기대 변경은 root 판정 뒤에만 한다.

## (2) U2P-R-06 종결 확인

원 GS02 harness는 canonical `c2cb6ee1…`를 CRLF로 바꾼 것이고, 실제 bytes는 `7f23da58…`로 r6 execution-pins와 같다. 이것을 정확 23 CRLF 새 사본 3개에서 사본마다 8행씩 1회 실행했다(자동 retry 0).

|사본|수집|PASS|FAIL|부모 wall(s)|
|---|---:|---:|---:|---:|
|gs02-eight-1|8|8|0|123.709|
|gs02-eight-2|8|8|0|97.144|
|gs02-eight-3|8|8|0|104.123|

24행 관찰 JSON 모두 `error=None`, `_fail` 0, `writer_error=None`, `storage_failed=False`였다(`retained-observations/`). r6 실패의 원인 지점은 활성 녹음 중 fence 상태에서 chunks 진입 재조정이 drained ACK를 요구한 것이었다(R12 진단). 지금은 그 지점이 query-only proof로 committed 값을 읽는다. 따라서 **U2P-R-06을 CLOSED(재확인)로 본다**. 다만 24행 통과가 경쟁 부재를 증명하지는 않는다. 남은 좁은 창은 U2P-R-08로 따로 추적한다. wall이 r6(62~68 s)보다 긴 것은 root 정확25 QA와 시간이 겹쳤기 때문으로 보이며, 시간 측정 자료로 쓰지 않는다.

## (3) R14/R15 시험 적응

test-adapt 하위 에이전트의 정적 검토 보고를 `recheck-r7-evidence/test-adapt/report.md`에 저장했다. 내가 직접 확인한 것은 다음과 같다.
- delta 4개의 본문이 실제 후보 파일 간 `diff -u` 본문과 같다.
- TA-02의 coverage 근거와 R lane 버전 검증 코드.
- TA-03의 삭제 트리거(366–370).
- TA-01 경로 1의 비판별성(코드 읽기).

결론:
- **엄격 oracle 약화 없음.** L14는 stamp 0 확인을 실제로 fence를 지우는 엄격 진입 뒤로 옮겼다. P10/13/14의 읽기 뒤 기대는 0에서 '유지'로 바뀌었다. P10은 strict/query 4분할이고, strict 분기에서 '옛 snapshot이 새 fence를 지우지 못한다'를 유지한다. D08은 `query_page_repair_attempts == [0]`과 하한 3→2(R11 증거상 page 1 + pending 1 + inventory 1의 재분배)이고, execute hook은 관측만 한다. ID·분모(89 = 기능 86 + 감사 3)와 capture·GS02 기대도 그대로다.
- **R15 손 oracle은 구현을 복제하지 않는다.** 기대값을 제품 함수나 상수로 계산하지 않는다. 다만 시험 충분성에 공백이 있다 → U2P-R-10.

### U2P-R-10 · S3 OPEN — 시험 충분성 공백

1. **M05 생존.** `_sql_section`이 capture scope에서 `retry_contention=False`로 두는 분기를 `True`로 바꿔도, 선택한 작성자 6노드와 내 probe가 모두 통과했다. 작성자 capture-default subtrace는 `_reconcile_entry_target("old")`를 직접 불러 이 분기를 지나지 않는다(`test_commit_publish_races.py:1149–1151`). 더 넓은 모듈은 실행하지 않았다.
2. **R15 부분 경로 비판별(TA-01).** 경로 1은 정수 id가 fence 집합에 없으므로, 목표 분기를 지워도 결과가 같다(코드로 확인). 경로 5·6a·7은 같은 성격이라는 하위 에이전트의 정적 추정이며, 내가 변이로 확인하지는 않았다. storage branch 여유가 2 branch(1761/1954, 필요 1759)뿐이라 coverage 수치만으로 충분성을 승인할 수 없다.
3. **경로 8 미도달(TA-02).** 의도한 1934–1935 분기에 닿지 않는다.
4. **경로 10 복원 불완전(TA-03).** INSERT 트리거가 visible·pending 행을 바꾸는데 DELETE가 되돌리지 않는다. "restored after" 주석이 사실과 다르다. 마지막 경로라 현재 결과에는 영향이 없다.
5. **문서 줄 수(TA-04).** R14 보고의 줄 수(P +77, D +32)가 실측(+80, +33)과 다르다.

## (4) U2P-PERF-01

perf 하위 에이전트의 보고를 `recheck-r7-evidence/perf/report.md`에 저장했다. 스크립트, 원시 JSON, profile은 같은 폴더에 있다. 측정은 root QA와 다른 세션이 동시에 돌던 부하 상태(CPU 약 50%)에서 순차 1프로세스로 했으므로 절대값보다 비율을 본다.

**U2P-PERF-01 · S2 OPEN — 결함이다(정확성이 아니라 성능 회귀). 받아들이기 어렵고 후속 단위가 필요하다.**

**원인.** 내가 원문으로 확인했다.
- `_DatabaseIdentity.check`(check_path + `resolve(strict=True)` + stat)는 BASE에 없다.
- 이 확인은 "lane 진입마다"가 아니라 `_ConnectionLoan._check`를 통해 **문장·fetch·커서 행(`__next__`)마다** 돈다(`_library_db.py:547–549, 586`).
- loan 없는 읽기 구간의 `_SQLAccess.execute`는 **문장마다 새 R 연결**을 빌린다(`_library_db.py:1090–1097`).
- 따라서 행마다 `_db_intent`를 부르는 `sessions_page`와 행 순회하는 삭제 이력 감사의 비용이 세션 수 N에 선형으로 커진다.
- 작성자 보고의 "lane 진입마다"와 "약 2.5배"는 실제보다 작게 기술됐고, N 확장성은 빠져 있다.

**측정.** 산출 JSON으로 직접 대조한 값이다.

|연산|N|BASE|U2|
|---|---:|---:|---:|
|`list_sessions`|1,000|0.217 s|2.93 s(identity 4,096, connect 1,024)|
|`verify_deletion_history`(감사)|20,000|0.12 s|8.9~9.2 s(identity 20,022)|
|생성자 직후 `list_sessions`|8,000|1.72 s 성공|11.2 s 뒤 `DELETION_HISTORY_UNAVAILABLE`(`_require_history`), 재감사 3.5 s 뒤 재시도 24.4 s|

- S 모듈(수정 시험 180 case)은 BASE 대비 약 3.2배이고, `_DatabaseIdentity.read` 30,509회, connect 4,579회였다. 이 호출 수는 작성자 주장(30,424/4,576)과 맞는다.
- UI는 `refresh_sessions`에서 GUI 스레드로 `list_sessions()`를 부르고, 예외가 나면 `sessions = []`와 안내 문구를 표시한다(`ui/main.py:600–616, 700–705`).

**판단.**
- **결함인가.** 원본·게시·동의에는 영향이 없다(fail-closed). 하지만 1,000 세션에서 이미 목록 갱신 1회당 수 초의 GUI 정지가 생기고, 큰 N에서는 목록 기능이 거부된다. 그래서 S2(우회 가능한 기능·품질 문제)로 둔다.
- **S1 상향 조건.** 하위 에이전트는 지원 세션 규모가 약 8,000 이상이면 S1(핵심 기능 실패)로 올릴 것을 제안했다. 이 임계는 부하 상태의 1회 재현과 추정에 기대므로, 지원 규모를 정하는 PM과 root의 판단에 맡긴다.
- **녹음 저장 경로.** `register_chunk`가 약 2.8배 느렸지만(n이 작음) 쓰기 스레드 점유가 작아 녹음 손실 위험의 근거는 찾지 못했다.
- **처리.** U2를 공개하기 전에 최소 수정을 넣을지, 후속 단위로 넘길지는 root와 PM이 결정해야 한다.

**수정 제안(제안만).** 탐지 약화가 없는 순서로 다음을 권한다. 모두 기존 DATABASE_REPLACED 시험을 통과해야 하며, 시간 측정 대신 계수 단언 회귀 시험을 권한다.
- **P2.** 감사 행 순회를 `fetchall()` 1회로 바꾼다. identity 확인이 22+N에서 상수가 된다.
- **P1.** `sessions_page`의 행별 `_db_intent`를 페이지당 1문장(JOIN/IN)으로 바꾼다. R 연결이 O(N)에서 O(N/128)로 준다.
- **P3·P4.** resolve 생략, 대출 단위 확인은 탐지 시점이나 링크 처리에 영향이 있다. 그래서 독립 안전 검토를 붙인다.
- **P5.** R 연결 재사용은 root 비보유 불변식과 충돌할 수 있어 별도 설계 단위로 한다.
- 시간창 캐시는 권하지 않는다.

**미확인.** 실제 Qt 앱에서 N=8,000 반복 실패, 느린 저장장치나 백신, 실장비는 재현하지 않았다. 원 UI 5 FAIL 재현도 하지 않았다(작성자 자료만 읽음).

## (5) 실행 결과

각 사본 선택 1회, 자동 retry 0이다. 부모 product import 0이고, physical interpreter를 직접 자식으로 띄웠다(PPID 단일 hop). cwd/rootdir/inipath/recoryn import 출처는 모두 각 사본이고, 실행 전후 선언 파일 raw는 같았다. `-I -B`, offscreen, `ResourceWarning` error, 소켓 audit 차단, no:cacheprovider를 썼다. TEMP와 basetemp는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pb-r7\` 아래에 두었다. CRLF 사본은 `.py`만 바꿨다(library.py 6307줄 모두 CRLF).

|실행|수집|PASS|FAIL|부모 wall(s)|비고|
|---|---:|---:|---:|---:|---|
|신규89 LF|89|89|0|189.265|phase 267 PASS|
|신규89 CRLF|89|89|0|184.680|phase 267 PASS|
|원 GS02 ×3|24|24|0|위 표||
|probes r1 LF/CRLF|13/13|6/6|7/7|8.377/8.740|D 2건은 U2P-R-09. **5건은 harness 오류로 무효**(아래)|
|probes2(r7b) LF/CRLF|5/5|5/5|0/0|8.381/7.640|S·Q1×3·Q2|
|capture-r15 / capture-r11lib|3/3|0/3|3/0|5.441/5.584|U2P-R-07|
|race-r15|2|0|2|5.066|U2P-R-08|
|정적 3종(정확 23 LF 사본, 새 cache)|—|—|—|1.05/0.26/14.54|ruff check PASS, format 243 files PASS, mypy 101 files PASS|

**무효 처리.** r1 S/Q probe 5건(LF·CRLF 각각)은 내 harness 오류다. callable 인스턴스를 클래스 속성으로 넣어서 `identity`가 바인딩되지 않았고, 제품 코드 전에 TypeError가 났다. 제품 결과로 세지 않았고 원 로그는 보존했다. 오류를 고친 r7b(같은 oracle)를 새 label로 실행했다.

**변이**(최대 5, 사본 하나에 span 하나, 정역 patch 확인, control L01이 모두 PASS). import·수집 실패나 timeout은 없었다. 1차 사본의 r1 S/Q 행은 무효이므로 같은 변이를 r7b probe로 다시 실행했다(M0xb).

|변이|결과|잡은 단언|
|---|---|---|
|M01 query-only 성공 시 fence 삭제(비page)|KILLED|작성자 L14:1017, L21:4237, P10:617, P13/P14:470, D08:394. 내 D[normal/missing], C, S:108, Q1[session/chunks]:139|
|M02 query-only가 stamp 변화를 무시|KILLED|작성자 L21:4305, P10:621(R cut 1). 내 Q1×3:138, Q2:158(거부 대신 값)|
|M03 엄격 discard가 현재 stamp 사용|KILLED|작성자 P10 DID NOT RAISE. 내 S:104(공개 transition이 새 fence를 지우고 PAUSED/2 성공)|
|M04 비page 삭제 거부 제거|KILLED|작성자 L21 DID NOT RAISE. 내 D[db_row_only](fence 쪽이 값을 반환)|
|M05 capture scope에서도 경합 재시도|SURVIVED(선택 범위)|없음 → U2P-R-10|

분류 근거는 `mutation-classification.json`, 각 사본의 `patch.json`, `mutant-manifest.json`에 있다. 정상본에서 실패하는 D[corrupt_row]와 D[user_version2]는 kill 집계에서 뺐다.

## 미실행·한계

- 전체 suite, 전체 coverage, wheel은 실행하지 않았다(root 정확25 QA 완료 알림 전). M05의 넓은 모듈 실행도 하지 않았다.
- 실 3.11, 원격 CI, 실장비·음성·모델·vault는 하지 않았다.
- U2P-R-07의 자연 발생 재현과, 경쟁 부재의 증명(GS02 24행은 표본이다)은 하지 못했다.
- TA-01의 경로 5·6a·7은 정적 추정 그대로다.
- 작성자의 전체 suite 수치(R15 31323 PASS/5 FAIL)와 coverage 7종은 읽기 자료이며 내 결과로 옮기지 않았다. 문서 4는 hash 고정만 했고 의미를 재승인하지 않는다.

공유 Git, 후보, 원 보고서, 배정표, 자동 메모리에 쓴 것은 0이다. 네트워크·실음성·모델 사용도 0이다. 쓰기는 이 보고서와 `recheck-r7-evidence/`, C: TEMP뿐이다. 실행 근거는 `result-audit.json`·`result-audit-base.json`과 각 사본의 spec·launch·child-origin·audit·phases·XML·log에, 입력 결속은 `inputs.json`에, 봉인은 `seal.json`·`final-check.json`에 있다.
