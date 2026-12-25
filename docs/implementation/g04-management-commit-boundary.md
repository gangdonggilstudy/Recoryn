# G04 관리 commit 경계 — HOLD U2

이 문서는 U2의 관리 commit 경계를 설명한다. R24까지의 공개 범위는 정확25파일 = runtime7 + 시험14 + 문서4다(`fix-r24/spec-exact25-r24.json` 3aca92e7…, 경로 집합은 R22·R23 spec과 같다). FIX-R25 뒤에는 `tests/integration/test_seal_mutex.py`와 `tests/integration/test_deletion_history_races.py`가 더해져 시험16·정확27파일이 된다(결정 R29·R30, `fix-r25/spec-exact27-r25.json` 5a5da027…, BASE `ad4a7b1` 전체 SHA, 27경로). 시험14는 FIX-R5의 8에 root 범위 개정 U2-AM3의 관측 적응3, U2-AM4의 관측 적응1, root 결정 R20 `3_split`의 `tests/property/test_pending_deletion_case_space.py`(depth-4 분할), R21 `T1`의 `tests/integration/test_append_durability_crash.py`를 더한 수다. root 정확 tree gate는 R17~R22 `ddbb909`, R23 `49f257c`, R24 `ad4a7b1` 위에 만들었고(작성자 실행 기준은 FIX-R23·R24도 `ddbb909` + overlay), 공개 때 root가 그때의 main HEAD 위에 공개 경로 31(FIX-R27 뒤 정확 29 + S3-3 문서 2)을 얹는다. 이 문서는 U2 공개 시점의 main 위를 전제로 쓰며, U2와 다른 대기 단위의 공개 순서는 root가 정한다. 25파일의 겹침 확인은 그 당시의 것이다: root는 25파일이 `ddbb909` 이후 main과 공개 대기 사슬의 어느 변경과도 겹치지 않음을 확인했다(2026-12-23T08:18:08Z). R24 gate 기록에서도 25경로는 `ddbb909..ad4a7b1`에서 바뀌지 않았다. 다만 새로 더하는 `test_seal_mutex.py`는 그 사이 main의 CI-TIMING-01(`f1e08bf`)·02(`046ea59`)가 바꾼 파일이다(U2P-R-26). `test_deletion_history_races.py`는 그 사이 바뀌지 않았다. FIX-R25의 BASE는 main `ad4a7b1` 위의 R24 후보다(결정 R29). 그 뒤 main은 OBS-AIB-01 공개로 `44fa342`(5경로), GS-P06b 공개로 `4837b90`(6경로), UI-S3-AB 공개로 `6df4ce0`(8경로), G-P16b-2 공개로 `a108589`(4경로), GS-P07 공개로 `2237acb`(8경로), GS-P07-FU 공개로 지금 `b4a340d`(4경로)가 됐다. 이 구간의 경로 가운데 공개 경로 31과 겹치는 것은 둘이다. OBS-AIB-01이 만든 `tests/ui/test_obs_aib_01_ui.py`는 U2(FIX-R26)가 main `44fa342` 판 위에서 고쳤다. UI-S3-AB가 만든 `tests/ui/test_ui_s3a_ui.py`는 U2(FIX-R27)가 main `6df4ce0` 판 위에서 고친다. 두 파일은 그 뒤 `b4a340d`까지 바뀌지 않았다. R25 정확 tree gate `813f35b`는 `44fa342` 위에 만들었다(27경로). 결정 R31로 S3-3 문서 2개(`docs/testing/g15-seal-mutex-cases.md`, `docs/testing/gs11-deletion-history-scale-cases.md`)가 U2와 함께 공개된다. 그래서 공개 경로 집합은 27에 그 둘을 더한 29(runtime7 + 시험16 + 문서6)였다. FIX-R26(결정 R35)이 `tests/ui/test_obs_aib_01_ui.py`를 정확 경로에 더해 gate는 28경로가 됐다. 공개 경로 집합은 28에 S3-3 문서 2개를 더한 30(runtime7 + 시험17 + 문서6)이었다. FIX-R27(결정 R43)이 UI-S3-AB가 만든 `tests/ui/test_ui_s3a_ui.py`를 더해 정확 경로는 29(runtime7 + 시험18 + 문서4)가 되고, 공개 경로 집합은 31(runtime7 + 시험18 + 문서6)이다. 두 문서는 시험·CI에 영향이 없어 gate에 들지 않는다. 이 판(r6k)의 사실 기준은 지금 main `b4a340d`와 결정 R29~R45이고, 공개 때는 그때의 main 위를 전제로 한다. FIX-R15까지의 U2 실행 증거(QA tree, 전체 실행 등)는 `cf1e561` 기준 그대로다.

마지막 작성자 제출은 FIX-R27(pA, `fix-r27/report.md` 717aad2f…, REVIEW_READY, 시험 1개만, 제품 bytes 불변, 재확인 R1 ACCEPTABLE S3 2, 결정 R43·R44)이다. 그 앞은 FIX-R26(pA, `fix-r26/report.md` 2eed8eca…, 시험 2개만, 제품 bytes 불변, 재확인 R1 ACCEPTABLE S3 0, 결정 R36)이고, 그 앞 제출은 FIX-R25(pA, `fix-r25/report.md` 3071e66e…, 시험 쪽만, 제품 변경 0)다. 비작성자 재확인 R1(root 하위 에이전트, `fix-r25/review-root-r1/report.md` 75e2655f…)이 ACCEPTABLE(OPEN S3 3)로 판정했고, root 결정 R31(2026-12-23T20:50:29Z)이 U2P-R-25·26·27을 FIX-R25로 닫았다(R25 gate CI 대기). 그 앞의 FIX-R24(`fix-r24/report.md` 735b480a…)는 재확인 R1(`fix-r24/review-root-r1/report.md` 27c3dd08…)에서 ACCEPTABLE(OPEN S3 3)이었고, root 결정 R27(2026-12-23T15:40:08Z)이 U2P-R-24를 CLOSED로 두었다. 그 뒤 R23 gate `4998604`의 CI(run 51318040331)에서 core3.11 1건이 실패해, 결정 R28이 새 보류 항목 U2P-R-25를 열었고, 결정 R30이 이를 S1·분류 B(제품 회귀 아님, 시험 oracle)로 정했다. R24 gate `e7d0aa5`의 CI(run 51366883333)는 core3.11·3.13 모두 같은 15건으로 실패했다. 결정 R29는 그중 `test_seal_mutex.py` 14건을 U2P-R-26(S1, main CI-TIMING-01·02 배선 검사와 U2의 root 밖 SQL 설계의 충돌)으로, U23-V4b 1건을 U2P-R-27(S2, oracle)로 열었다. 셋 다 pA의 FIX-R25(시험 쪽 수정, 경로 집합 27)가 고쳤다. FIX-R27 뒤 R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 원격 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). U2는 공개 commit `d11b5ae`(정확 commit CI run 51485765182 success3)로 main에 들어갔다(b4a340d..d11b5ae fast-forward, 2026-12-24T03:05:57Z). 앞선 R25 gate `813f35b`(run 51432264067, 결정 R34)와 R26 gate `26dfadc`(run 51461380149, 결정 R42)의 원격 CI는 실패했다. 이 문서 r6의 비작성자 검토(root 하위 에이전트, ACCEPTABLE S3 3)는 r6b가 반영했다. r6c는 R24 gate CI와 결정 R29·R30을, r6d는 FIX-R25 결과·재확인, 결정 R31과 S3-3 문서 항목을 더했다. r6d의 비작성자 검토(root 하위 에이전트, `build/g04-f3-hold-u2-docs-review/r6d-root/report.md` f078b500…)는 ACCEPTABLE S3 5(사실 오류 0)였고, r6e가 그 S3를 결정 R32(2026-12-23T21:31:44Z)대로 반영했다. r6f는 결정 R33의 네 구절을 고쳤고, r6g는 R25 gate CI 실패와 결정 R34~R36, FIX-R26과 그 재확인을 더했다('R25 gate CI와 FIX-R26' 절). r6g의 비작성자 확인(root 하위 에이전트, `build/g04-f3-hold-u2-docs/r6g-check-root/report.md` 1e636130…)은 CHANGES_REQUESTED S3 6(재생·새 문장의 사실은 맞음, 낡은 현재형 문장 정리)이었고, r6h가 그 S3를 결정 R37대로 고쳤다. r6h의 재확인(root 하위 에이전트, `build/g04-f3-hold-u2-docs/r6h-check-root/report.md` 4441e69f…)은 CHANGES_REQUESTED S3 3이었고, r6i가 그 세 구절을 결정 R38대로 고쳤다(결정 R39로 수락). r6j는 R26 gate CI 실패와 결정 R40~R44, FIX-R27과 그 재확인을 더했다('R26 gate CI와 FIX-R27' 절). r6j의 비작성자 확인(root 하위 에이전트, `build/g04-f3-hold-u2-docs/r6j-check-root/report.md` 84bf5742…)은 CHANGES_REQUESTED S3 2였고, 이 판(r6k)이 그 두 구절을 결정 R45대로 고친다. 그 앞의 경과는 이렇다. FIX-R22(`fix-r22/report.md` 6ee51542…)는 pB r12(`recheck-r12.md` 1889e999…)에서 ACCEPTABLE(조건부) OPEN0이었다(조건: U2P-R-12, R22 gate core3.11). R22 gate `9135500`의 core3.11은 success였지만 core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. root는 U2를 HOLD로 되돌렸다(root 기록 2026-12-23T09:06:27Z). 진단 뒤 결정 R23이 U2P-R-23(S1)을 열었고 FIX-R23이 고쳤다. 그 검토 R1이 COMMIT 전 공유 5초 기한의 녹음 중단을 S1로 재분류하라고 권했고, 결정 R25가 U2P-R-23을 CLOSED(R23 gate CI 대기)로, 재분류를 U2P-R-24로 정했다. 결정 R26이 고칠 방식을 정했고 FIX-R24가 고쳤다. FIX-R16~R22와 gate CI는 'FIX-R16~R22' 절, FIX-R23~R24는 'FIX-R23~R24' 절, 바뀐 등록 기한 계약은 '등록 deadline·예산' 절에 있다.

작성은 단계①~④·FIX-R1~R13·FIX-R16~R27이 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB r1~r6(D04 당시 Codex 세션)과 r7~r12(D06에 따라 같은 pane의 다른 Claude 세션), 그리고 root 하위 에이전트(FIX-R23 검토 R1, FIX-R24·FIX-R25·FIX-R26·FIX-R27 재확인 R1)다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 문서 초안은 p9(final은 같은 pane의 이전 Codex 세션, r3~r5는 D06 새 Claude 세션)·검토 p8, 통합·판정은 root다. final 단계의 문서 1단계(`04362291…`, 조립 전 후보3·행 조각·메시지)와 2단계(`e6daf44a…`, 최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z) ACCEPTABLE OPEN0은 그 판에 한정하며 이 판의 검토를 대신하지 않는다. root가 FIX-R5 후보15를 제품 후보로 인수한 뒤 정확19 QA-R1에서 전체 suite·coverage가 실패해 FIX-R6~R22가 이어졌다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). **G04-F3-HOLD는 CLOSED**다. 근거는 종결 단위 G04-F3-HOLD-CLOSURE의 기준 대조(`build/g04-f3-hold-closure/criteria.md`, 결정 R50)다. 문서 검토·공개 tree CI·공개는 별도 게이트다.

## 문제와 유지 계약

기존 finalize/recover의 최종 SQLite transaction은 공유 connection 때문에 root mutex 안에서 실행됐다. 느린 COMMIT이 다른 녹음 writer를 막는 기전은 앞선 진단에서 확인했지만, 당시 CI 3.54초의 직접 원인이 I/O인지 선점인지는 확정하지 않았다. [G04 경우의 수](../testing/g04-unfinished-session-cases.md) §18의 시간 분리는 측정 oracle 정정이며 제품 경계 수리가 아니었다. U2는 관리 전용 connection·준비/게시 분리를 실제 제품 경로에 적용한다.

PER_BLOCK·synchronous FULL·원 ACK 의미·F3 동시 관리·원 단조 등록 deadline·authority receipt/삭제 우선 검사는 유지한다(capture 등록의 COMMIT 전 대기와 native 예산 시작점은 결정 R26의 U2-D06 변경, '등록 deadline·예산' 절). seal FIFO만 root 범위 개정 U2-AM2로 `SEAL_CAPACITY` 4→5가 됐다(아래 예산 절). 그 밖의 queue 확대, 기본 BATCHED 전환, 내구성 완화, capture 수 제한은 하지 않는다. G15의 청크 seal root 축소와 이어지지만 writer seal/fsync와 예산 밖 저장 지연은 FIX5 저장 계층 한계로 남는다. G-P17b의 기본값 사용자 결정도 이 단위에서 대신하지 않는다.

## lane·grant·rank

신규 private `storage/_library_db.py`는 canonical DB identity에 결속한 `_WriteCoordinator`와 저장소별 `_DatabaseOwner`를 둔다. L은 기존 연결/호환 접근, M은 관리 쓰기, W는 capture 등록, R은 별도 readonly snapshot lane이다. cursor를 root 보유 구간 밖에서 materialize하고 RAM 검사는 짧은 root 구간에서 한다. root/registry/capture gate/일반 writer 작업 잠금을 보유한 채 native SQL이나 DB permit 대기를 숨기지 않는다. `_sql_outside`의 ROOT_SQL_REENTRY와 rank 검사를 우회하지 않는다.

D(DB write permit) → H(history lease) → K(commit 검증 lease) → C(connection loan)를 순서대로 얻고 역순으로 반환한다. publication의 S(session operation)와 삭제 phase를 포함한 전체 순서는 설계/시험 trace에 결속한다. 삭제 게시에서 S를 얻기 전 H/K/D/C를 정리하며 낮은 자원을 가진 채 D를 기다리지 않는다. capture는 하위 자원을 try-only로 얻고 실패하면 전부 반납한 뒤 **같은 token·ordinal·deadline**으로 대기한다(FIX-R24 뒤 capture 요청의 coordinator deadline은 없고 누적 상한 `_ADMISSION_LIMIT`만 쓴다, '등록 deadline·예산' 절). generic H가 full-audit 권위나 다른 capture 세션 권한을 만들지는 않는다.

arbiter는 요청 등록과 grant 선택을 같은 mutex에서 원자적으로 처리한다. pending capture가 있으면 새 관리/Job/Content 요청은 먼저 D를 얻지 못하며 capture 사이에는 FIFO를 쓴다. 실제 owner/run/capability/thread에 결속한 proof로 capture class 위조를 거부한다. arbiter mutex 안에서 SQL/callback을 실행하지 않는다. 우선 grant는 관리 starvation 부재나 미래 장치의 절대 지연 상한 증명이 아니다.

U2-AM3(`amendment-am3.json` 61f38e0b…)에 따라 유효·최신·fence 없는 capture index의 정상 append는 **append당 SQLite 연결0**을 유지한다. 이것은 G15 성능 계약이며 `tests/unit/test_seal_phases.py`는 byte 그대로다. 별도 readonly R은 session에 fence·불확실성이 있거나 권위가 유효하지 않을 때의 fallback으로만 쓴다. 같은 단계(FIX-R6-AM3)의 AM3P-01은 `_stage_intent`가 prepare I/O 전 예약과 게시 직전 실제 D 소유를 구별하도록 고쳤다. 실제 intent 게시 전에 D 예약이 빠져 있던 결함이다(pB r5 대조).

## 등록 deadline·예산

비capture 등록은 준비·D/H/K/C 획득·native BUSY 재시도·dispatch를 기존 단조 deadline 하나에 포함한다(FIX-R22까지는 capture 등록도 같았고, 그 뒤 capture 등록은 아래 목록의 U2-D06 변경을 따른다). retry마다 시간을 새로 주지 않는다. Library의 register 경계에서만 **permit-origin 만료**를 기존 SQLite BUSY code5 채널로 사상한다. 이것을 native SQLite BUSY가 발생한 관측이라고 쓰지 않는다. 실제 native 오류는 같은 객체/type/args/extended code를 보존하며, 닫힘·삭제·권위·취소를 BUSY로 접지 않는다. Job/Content 등 다른 공개 API에 새 private permit 예외를 유출하지 않는다.

FIX-R23·R24 뒤의 등록 기한 계약(U2-D06 변경, 결정 R23·R24·R26·R27)은 다음과 같다.

- 비capture 등록(recover_session 채택, 직접 호출)은 위 단일 deadline을 그대로 쓴다(U2-D06: 5초, permit 만료는 BUSY origin=permit, 정지 때 DEFERRED).
- capture 등록(sealer, `_capture_registration`)은 COMMIT 전 in-process 대기 넷에 5초 등록 기한을 쓰지 않는다. 넷은 D permit(H/K/C 재입장 포함), 경합 root, gate dict 잠금, writer 관측 시간 검사다. D permit·root·gate 대기에는 별도 단조 시계(`_publication_clock`)로 등록 진입부터 누적 60.0초 상한을 두고(root·gate는 0.5초 단위 `_admission_wait`, D는 coordinator의 `give_up` 검사), writer 관측은 시간 검사를 하지 않는다. 코드 상수는 `_ADMISSION_LIMIT`이다(결정 R26 문구의 `_ADMISSION_ROOT_LIMIT`과 같은 것). 넘으면 닫힌 code `StateConflict` REGISTRATION_ADMISSION_STALLED로 거부하며, COMMIT·fence·chunk 행은 0이고 staging은 남는다.
- capture 등록의 native 예산은 연결의 원래 busy_timeout이다. 첫 native BUSY/LOCKED부터 벽시계로 재며, 그 뒤의 in-process 대기(재시도 사이의 D 재입장, root, gate)도 그 창에 포함된다. 첫 BUSY 전의 대기는 포함되지 않는다. 결정 R26 §8-2의 문구("in-process waits never spend it")와 다른 이 현행 동작을 결정 R27이 유지했다.
- capture 등록의 sealed read는 등록 기한 한도(`bounded_sealed_reads`)를 열지 않고 자체 1초 재시도를 쓴다(main과 같음). 코드는 `nullcontext() if capture else bounded_sealed_reads(...)`다.
- register 경계(capture·비capture 모두)에서 COMMIT이 반환된 뒤의 게시 root 재획득은 등록 deadline을 쓰지 않는다. 별도 시계 60.0초 상한(`_PUBLICATION_ROOT_LIMIT`, 0.5초 단위)으로 기다리고, 넘으면 `StateConflict` REGISTRATION_PUBLICATION_STALLED로 실패하며 기존 fence를 유지한다(결정 R24 (a)).
- register 경계의 permit 만료(`_PermitExpired`)는 DELETION_HISTORY_UNAVAILABLE로 바꾸지 않고 위 BUSY code5 origin=permit 채널로 보낸다. `_sql_call`의 판정 순서는 닫힘 → register permit → schema → history다.
- 대기 진단은 RAM 고리 32칸이다. 기록은 `{kind, phase, point, seconds, outcome, past_deadline}`이다. admission 대기는 0.1초 이상(`_ADMISSION_RECORD_SECONDS`)과 상한 초과만 남기고, 게시 대기는 phase "publication"·point "root"로 남긴다. warning은 `REGISTRATION_ADMISSION_WAIT`(지점·결과·초)와 `REGISTRATION_PUBLICATION_WAIT`(결과·초)이다.

경위와 시험은 아래 'FIX-R23~R24' 절에 있다.

FIX-R10은 GS02의 stale names 원인을 내부 재관측 신호(RetryWriteObservation)로 구분했다. 그러나 실제 stamp 경쟁을 건 공개 `register_chunk`에서 이 private 예외가 그대로 나오는 결정적 반례(FIX-R10-REG01, S2)가 남았다. root 판정에 따라 FIX-R11은 register의 stale names를 원 단일 deadline 안에서 실제로 재관측한다. 최종 COMMIT guard는 같은 native transaction을 유지한 채 read cut만 재관측하며 업무 transaction body를 다시 실행하지 않는다. 만료는 기존 `OperationalError("database is locked")`/code5/origin=permit이고 native BUSY 관측이라고 쓰지 않는다. 재관측 상한은 capture가 3회/10ms(fence 소유)다. register는 admission과 최종 guard 각각 read cut 2개로 4 cut, cut당 ≤3회/10ms, 전체 ≤12 names/40ms에 target R 최대4이며 FIX-R11 당시에는 모든 cut이 원 deadline을 추가 상한으로 썼다(FIX-R24 뒤 capture 등록의 writer 관측은 시간 검사를 하지 않는다, '등록 deadline·예산' 절). 이 값은 추가 optimistic 시도 budget이다. 이미 실행 중인 OS/native I/O를 자르는 hard realtime 상한이 아니다. 호출점45개는 `fix-r11/retry-call-audit.md`에 파일:행·caller·callee·처리별로 있다.

target 확인은 실제 readonly child loan과 새 read transaction으로 committed DB version·그 session의 삭제 행·해당 journal entry를 본다. 부모 M/W loan은 교체하지 않고 child 반환 때 정확한 객체로 복원한다. child는 `_active`·coordinator loan·close 실패 정리에 포함돼 Library.close가 실제로 기다린다. target proof는 provider·해당 entry·해당 RAM negative cut에 묶이며 다른 session의 stamp나 global epoch를 전체 권위로 쓰지 않는다. 새 positive receipt나 관리 권위를 만들지 않는다. BASE의 unidentified `.tmp-*` 게시 거부를 보존하려고 fallback에서 names-only negative hint를 1회 읽으며, 그 비용은 directory 크기에 의존한다.

관리 기여 예산은 **Δ≤1.5초**다. 이는 enqueue 당시 진행 중인 관리 D의 남은 기여분이고 전체 등록 시간 상한이 아니다. `E_max = Δ + Γ + s_own + r`, `Γ ≤ n_ahead × s_cap`, `F ≥ b + ceil(λ × E_max)`를 별도로 판정한다. s_cap은 선행 등록 한 건의 profile 서비스 값, Γ는 선행 서비스 누적합이다. 실제 Γ와 Γ_bound를 구분하고 FIFO 예산에는 선언한 Γ_bound를 쓴다. r에는 같은 capability의 seal 시작부터 등록 반환까지의 준비/dispatch/재시도가 포함된다.

실제 sealer당 미완료 등록은 하나이며 다른 활성 sealer 수로 n_ahead를 제한한다. 두 트랙을 sealer 두 개나 FIFO 병렬 등록 여러 개로 세지 않는다. 정상 hold 주입1.0초와 enqueue→선행 관리 D 반환의 **실제 측정 기여분**을 분리한다. Δ gate를 통과한 profile만 식에 선언값1.5를 사용한다. 초과분을 r로 옮기거나 clamp/표본 제거해 통과시키지 않는다.

FIFO 용량은 U2-AM2(`amendment-am2.json` bc49535c…, 2026-12-03T07:14Z)로 4→5가 됐다. 계기는 정확19 QA-R1의 전체 suite+coverage에서 I10이 r=0.542920초·E_max=2.063090초·F_required=5>4를 기록한 것이다(`build/g04-f3-hold-u2-qa/I10-profile-before-gate.json` f0529196…, pA R6-CAP01 `76c7bfca…`). 식·선언 Δ1.5초·r 무clamp·gate는 그대로다. 증분은 서비스당 대기 ChunkWriter 참조1, 마지막 block payload≤MAX_PCM_BLOCK_BYTES(16MiB), 파일 handle≤2의 설계 상한이며 RSS·OS handle peak 실측이 아니다. AM2 근거상 F5는 E_max≤3.0초까지 식을 만족한다. seal 경로 최적화는 하지 않았다.

아래는 이 컴퓨터의 작성자 관측이다. E_max는 선언한 Γ_bound/s_own/r과 같은 capability의 seal을 포함해 계산한 profile 값이다. 표의 선택 기준은 두 가지다. FIX-R5 행은 AM2 이전 F4 당시의 신규89·회귀 실행 이력이다(final과 같은 6행). 나머지는 AM2 이후 작성자 보고에 수치가 있는 **전체 CRLF suite 실행 전부**(FIX-R6-AM3, R7, R9-CONT, R10, R11)다. 신규89만 돌린 실행 행과 FIX-R8·R9(전체 미실행)는 넣지 않았다. QA-R1 I10의 2.063090초는 위 AM2 문단에 따로 적었다. FIX-R12~R22 보고에는 이 형식(Δ·E_max·F)의 전체 CRLF suite profile 수치가 없다(FIX-R16의 isolation I10 강제 순서 변경은 아래 FIX-R16~R22 절). **유한 관측 최대는 미래 장치의 보장 상한이 아니다.**

| 실행/행 | 관측 Δ 최대(s) | E_max(s) | 필요 F / FIFO |
| --- | ---: | ---: | --- |
| FIX-R5 LF 신규89 I09 | 0.667342 | 1.834164 | 2 / 4 |
| FIX-R5 LF 신규89 I10 | 0.663448 | 1.852305 | 4 / 4 |
| FIX-R5 CRLF 신규89 I09 | 0.667534 | 1.838566 | 2 / 4 |
| FIX-R5 CRLF 신규89 I10 | 0.663662 | 1.847930 | 4 / 4 |
| FIX-R5 CRLF 회귀2338 I09 | 0.657366 | 1.853351 | 2 / 4 |
| FIX-R5 CRLF 회귀2338 I10 | 0.666506 | 1.843713 | 4 / 4 |
| FIX-R6-AM3 전체 CRLF I09 | 0.649891 | 1.872087 | 2 / 5 |
| FIX-R6-AM3 전체 CRLF I10 | 0.630686 | 1.894846 | 4 / 5 |
| FIX-R7 전체 CRLF I09 | 0.553086 | 1.966550 | 2 / 5 |
| FIX-R7 전체 CRLF I10 | 0.657738 | 1.868327 | 4 / 5 |
| FIX-R9-CONT 전체 CRLF I09 | 0.645093 | 1.874986 | 2 / 5 |
| FIX-R9-CONT 전체 CRLF I10 | 0.645997 | 1.876930 | 4 / 5 |
| FIX-R10 전체 CRLF I09 | 0.664116 | 1.861654 | 2 / 5 |
| FIX-R10 전체 CRLF I10 | 0.646595 | 1.874828 | 4 / 5 |
| FIX-R11 전체 CRLF I09 | 0.670789 | 1.853743 | 2 / 5 |
| FIX-R11 전체 CRLF I10 | 0.655788 | 1.868891 | 4 / 5 |

I11의 4초 barrier는 예산 밖 한계 실험이다. QUEUE_DROP·거부를 정직하게 기록하고 이미 수락한 payload/sequence 보존·drain 뒤 실제 ACK를 확인한다. 정상 profile·무손실 PASS로 세지 않는다. 더 느린 제품 profile은 예산을 다시 열며 queue/ACK/내구성을 자동 완화하지 않는다.

## 연결 수명·cleanup

Library/JobStore/ContentStore는 같은 canonical DB의 coordinator를 공유해도 **자기 connection pool·close**를 소유한다. owner는 L과 필요 lane을 관리하고 connection loan은 반환까지 추적한다. 새 연결은 FK, WAL 확인, version 검사, writable FULL을 유지한다. R은 `mode=ro`/query_only/timeout0이고 Library의 native wait와 원 등록 예산을 분리한다. Job/Content는 기존 native timeout도 보존한다. 이것은 공개 path inspector의 무쓰기 source cut 구현이 아니다.

FIX-R6(R6-CAP01, 제품 변경0 BLOCKED)이 정확19 QA-R1의 대량 실패를 분류했고, FIX-R6-CONT가 BASE 의미를 복원했다. `:memory:` JobStore는 native 연결1개를 유지하고 physical path coordinator를 만들지 않는다. Job의 초기 `_ensure_open`은 store lock 아래 검사하고, lock을 놓은 뒤 D를 기다리므로 rank를 바꾸지 않는다. 재조정 시계와 등록 시계를 명시 결속해 fixture의 전역 time 교체와 분리했다. private `PRAGMA busy_timeout`은 원 legacy L 연결의 설정을 읽고 쓴다. 알려진 RAM health·오류 literal도 BASE로 복원했다. pB r5는 이 가운데 `:memory:` 수명과 시계·Job lock을 독립 대조했다. busy_timeout과 RAM health·오류 literal 복원은 r5 대조 표에 없으며 작성자 보고(`fix-r6-am3/prior-submission/report.md`)에만 근거한다.

owner.close는 새 borrow를 막고 실제 활성 loan/reader 종료와 native close를 root 밖에서 확인한 뒤 refcount를 한 번 반납한다. 마지막 owner에서만 coordinator를 retire한다. Library.close 성공 뒤 살아 있는 Job owner를 함께 닫지 않는다. Library의 authority/OS owner lock 해제는 자신의 native close 성공 뒤다. close 오류가 있는데 소유권을 반환했다고 꾸미지 않는다.

U2P-R-02 정정의 `_closing_cursor`는 body의 원 primary를 bare raise로 보존하고 실제 cursor.close의 secondary는 안전한 type note로만 붙인다. primary 없는 close-only 실패는 원 객체를 전파한다. `_DatabaseOwner._scalar`, `_SQLAccess.materialize`, executemany, coordination durable check와 bootstrap permit 정리를 함께 감사했다. native fetch primary와 주입 close 오류를 구별한 손 반례·재확인은 별도 제품 검토 자료이며 문서 작성자가 재실행한 것이 아니다.

FIX-R2는 U2P-R-03의 **finally 판단에 ambient `sys.exception()`/`sys.exc_info()[1]`을 쓰던 여섯 지점**을 local primary로 고쳤다. 보호 body 전에 None을 두고 그 body의 except에서만 실제 객체를 저장한다. 바깥 except에서 이미 처리 중인 예외는 이 primary가 아니다. 그렇지 않으면 body 성공 뒤 cleanup-only 실패를 note로 삼켜 정상 반환하는 반례가 생긴다. outer-handled named subtrace17과 원 bootstrap 반례를 보존했고 pB r3에서 원01~03 CLOSED를 확인했다. pB r6도 src의 ambient `sys.exc_info`/`sys.exception` 호출0을 확인했다.

## 오류 채널·관측 cut 정정

FIX-R6-AM3의 정확22 전체 CRLF는 31328 중 31200 PASS/126 FAIL/2 skip이었다. root는 진단 묶음별로 다음을 판정했고 FIX-R7이 적용했다(fleet 2026-12-03T09:51Z).

- AM3-R01: 빠른 index 확인과 root 소유 continuation의 실제 OSError를 BASE `ValidationError("Cannot verify writer deletion intent")`로 거부한다. 파일 부재를 정상 부재로 승인하거나 불확실성을 positive로 바꾸지 않는다.
- AM3-R02: capture index의 stale/version을 관리 history receipt 수명과 분리했다. loose/private 쓰기 전에는 capture index만 stale로 만들고 실제 R fallback을 쓴다. 관리 authority를 전역 무효화하거나 임의 재발급하지 않는다.
- AM3-R03: `_live`와 Content fence가 off-root names 관측을 시작할 때 history version·authority epoch/stamp·receipt identity를 잡는다. 실패 뒤에도 같은 cut일 때만 기존 negative invalidation을 한다. 그 사이 게시된 새 receipt는 옛 관측이 취소하지 않는다.
- AM3-R05: 기존 AUTH08의 audit-read fault는 실제 `verify_deletion_history` 안에만 결속했다. health preflight의 실제 읽기 오류 뒤에는 DEFERRED/UNAVAILABLE·finalized=False이며 완료로 세지 않는다.
- AM3-R04/R06: 원 입력·기대로 재검증했다. UI 시험 수정·thread 강제 종료·ACK 위조는 없다. R06은 FIX-R7에서 통과했지만 R04 잔여 2건(START census 행)은 FIX-R7에서도 FAIL이었다(R7-THREAD-01, `fix-r7/remaining-findings.md`). FIX-R8이 그 thread가 GS11-X-UI 시험의 비동기 close에서 생긴다는 것을 찾았고, U2-AM4(R8SCOPE01)의 close ACK 관측 적응으로 해소됐다.

R7-DEAD-01(`decision-r7-dead-01.json` ecf079c4…)은 U2 재구성으로 production 호출자가 없어진 private `Library._set_index`·`Library._indexed_journal`과 `_deletion_history`의 prefetched=None arm의 삭제를 채택한 root 결정이고, 실제 삭제는 FIX-R8이 적용했다. 남은 호출은 모두 observation을 공급한다. 공개 API·fixture·시험·분모·coverage exclude 변경은 없고, 삭제로 줄어든 coverage 분모와 새 시험의 실제 도달은 따로 기록했다. FIX-R8의 R8P-01은 FINALIZED descriptor의 잘못된 항목에서 AttributeError가 새던 경로에 dict guard를 최소로 더했다.

## commit 불명·재조정과 진입 경계

COMMIT 결과 불명·commit 성공 뒤 RAM 게시 실패는 session fence를 남기고 원 호출을 성공으로 바꾸지 않는다. M 연결에 남았을 수 있는 미commit transaction을 근거로 상태를 읽지 않는다. 별도 R transaction이 committed session tuple과 FINALIZED event를 **같은 snapshot**에서 읽고, owner/instance/epoch·삭제·권위·fence stamp를 재검사한 뒤에만 재조정한다. closed가 된 경우는 closed 오류가 먼저다. 새 fence와 동시에 과거 fence를 지우지 않는다. 모호한 재시작 결과를 초기화/원본 부활로 처리하지 않는다.

U2S4-03은 이 재조정을 stop/control 입장 여러 곳에 일관되게 연결한 정정이다. 실제 health COMMIT 뒤 root try 실패로 fence가 생겼는데 stop이 `_live`를 먼저 읽어 실패하던 순서를 수정했다. RecordingService는 같은 run의 실제 source/consumer/sealer drain·ACK를 먼저 확인하고 공통 capture 재조정 경계로 들어간다. Library는 capture_control/scope/session operation/issued context의 최외곽 입장에서 같은 owner/run/권한·S·별도 R·동일 stamp 조건을 적용한 뒤 원 `_live`/admission을 다시 한다. active capture·bounded health/read/register·중첩 SQL/root 안에 새 blocking 재조정을 넣지 않았다. 가짜 ACK·새 deadline·원 오류 성공 변환은 없다.

FIX2-CONT-01의 `chunks()` 거부는 capture 입장 밖에서도 같은 target fence가 남는 반례였다. FIX-R3는 공개 target 진입에 공통 `_reconcile_entry_target`을 연결했다. root와 target S는 **try-only**, 실제 별도 R transaction은 root 밖에서 `busy_timeout=0`으로 읽고 공유1초 monotonic 예산을 쓴다. FIX-R3 당시 재시도는0이었다. root는 r6 판정(fleet 2026-12-03T20:07Z)에서 try-only 경합이 '미확정'이 아니라고 명확히 했다. 이에 따라 FIX-R12부터 비capture target 진입은 실제 root/S try 획득 실패에 한해 root 밖에서 1ms 간격·추가 최대1000회, 원 단일1초 안에서 재시도한다. 실제 R 오류·권위·동시 stamp 변경은 재시도로 바꾸지 않고 capture 기본은 원 단회다. 미확정/초과면 원 거부와 같은 stamp를 유지하며 동시 새 fence를 옛 snapshot으로 지우지 않는다. **1초는 단계별 예산 확인이며 blocking native I/O를 선점 취소하는 hard timeout이 아니다.**

root의 시험 계약 결정①은 P10/P13/P14의 후속 공개 조회를 “무조건 fence 거부”에서 **committed R 재조정 뒤 진행, 미확정이면 거부**로 바꿨다. 같은 실패 COMMIT의 원 primary를 성공으로 바꾸는 것은 아니다. 원 손 tuple/pending/event/media와 P14 restart 단언은 유지하고 P11은 read-error/closed의 부정 경로를 남긴다. 1초 초과·동시 stamp 교체 부정 subtrace도 결속했다. 이것을 단순 관측 적응이나 옛 기대 완전 불변이라고 부르지 않는다. 이 결정의 읽기 쪽 귀결은 아래 R13HAND01이 다시 정했다.

### 비capture 조회의 query-only proof

재확인 r6의 U2P-R-06(S2)은 원 GS02 harness를 3사본×8행으로 돌린 24회 중 1회에서 tick의 `chunks('rec')`가 `StateConflict('SESSION_OPERATION_IN_PROGRESS')`로 거부된 반례다. FIX-R12는 실제 barrier로 하나의 충분 반례를 확인했다. 활성 녹음 중 health COMMIT 반환 뒤 peer root 경합이 fence(stamp1)를 남겼고, 진입 재조정이 drain된 controller ACK(False×3)를 요구해 R 조회 전에 거부했다. 별도 실제 readonly R transaction은 committed facts(version1, RECORDING/v1/g2, 삭제 행 없음)를 읽을 수 있었다. 이것을 pB 자연 발생 건의 내부 raise와 같다고 소급 확정하지는 않았다.

root R12-ACK01(`decision-r12-ack01.json` 460dd1b7…)은 읽기 증명과 제어·쓰기 재조정을 분리했다. 비capture 읽기 전용 공개 조회(get_session, chunks, 목록·page 읽기)는 fence가 걸린 target에서도 별도 readonly R committed snapshot의 query-only proof로 진행한다. drain ACK를 요구하지 않고 fence도 지우지 않는다. 반환값은 R committed snapshot이나 같은 cut에서 그것과 같다고 증명된 RAM에서만 오며, fenced target의 RAM-only 상태를 반환하지 않는다. 같은 owner/run/instance/epoch와 target 삭제를 검사하고, R 읽기 전후 stamp가 다르면 1초 안에서 재시도한 뒤 원 거부로 끝낸다. fence 해제와 모든 제어·쓰기·admission은 기존 엄격 규칙(같은 owner/run·실제 ACK·instance/epoch·삭제 우선·동일 stamp)을 유지한다. R12-ACK01은 capture 경로와 GS02 계약을 바꾸지 않는 것을 조건으로 했다(결정 conditions "Capture paths unchanged", "GS02 contract stays").

r7은 이 조건에 대해 다음을 판정했다. U2P-R-06은 원 GS02 harness 3사본 24행이 모두 PASS해 CLOSED(재확인)다. 그러나 U2P-R-07(S2)이 새로 열렸다. R15에서는 `_sql_section(query_only=True)`가 capture scope와 무관하게 진입 재조정을 건너뛰고, `_query_only_eligible()`은 capture scope에서 proof를 막는다. 그래서 capture scope 안의 최상위 get_session·chunks가 proof도 재조정도 없이 fence에 거부된다. 같은 probe에서 R11 library는 성공했다(`recover_session(capture_control=…)` 포함). r7은 이것이 "Capture paths unchanged"와 어긋난다고 보았다. 원본 손실은 없고 fail-closed 거부·복구 지연으로 나타나며, 전제 조건이 좁아 자연 발생 재현은 관측하지 못했다. root는 이를 수락해 R16에서 재조정 생략 조건을 "query_only이고 capture scope와 sql_capture가 모두 없을 때"로 좁히기로 했다. capture scope 안에서는 R11의 원 단회 capture 재조정을 유지하고, 그 조건을 되돌린 변이가 실패해야 한다. FIX-R16이 그 조건을 적용했다. r8은 r7 capture probe를 byte 그대로 R16에서 돌려 3/3 PASS(LF·CRLF, R15는 0/3)를 확인했고, capture에서도 경합 재시도하는 독립 변이(r7 M05와 같은 의미)를 L21이 잡아 U2P-R-07을 CLOSED로 판정했다(`recheck-r8.md` 2b84d217… :23·:40~41).

r7은 그 밖에 S3 셋을 열었다. U2P-R-08: 일반 조회가 거부된 직후 fence가 지워지면 두 번째 proof가 None이 되어, committed이고 fence도 없는 상태에서 원 거부를 다시 던진다(R11 대비 회귀는 아님). root는 같은 1초 예산 안에서 일반 읽기를 한 번 더 하도록 정했다. U2P-R-09: 같은 committed 상태에서 fence 유무에 따라 공개 오류 literal이 두 곳(`user_version=2`, 손상 deletion status) 다르다. root는 proof의 공개 오류를 fence 없는 일반 경로 literal로 정규화하고, R15 손 oracle #8·#10의 기대를 fence 없는 Library와의 차등 비교로 정하도록 했다. U2P-R-10은 아래 시험 절에 있다.

FIX-R13은 get_session/chunks/sessions_page와 이를 쓰는 list_sessions에 이 proof를 결속했다. 같은 readonly R transaction의 session/chunk/page·삭제 행에서 반환하고 page의 기존 history·cursor 계약을 지킨다. proof는 write/control API·nested SQL·capture·등록에 들어가지 않는다. 그 결과 기존 시험의 읽기 쪽 기대 5곳(L14, P10, P13, P14, D08)이 계약과 충돌했고, root R13HAND01(`decision-r13-hand01.json` 986ef0c0…)이 귀결을 승인했다.

1. query-only 읽기 뒤 fence stamp는 유지된다.
2. stamp0은 실제로 fence를 정리하는 엄격 제어/쓰기 재조정 뒤에만 요구한다.
3. 읽기는 stamp가 한 번 바뀐 뒤 새 stable R cut이면 성공한다. '옛 snapshot은 새 fence를 지우지 못한다'는 oracle은 엄격 진입에서 유지한다.
4. R12 경합 subtrace는 query-only와 엄격 진입 변형으로 나눈다.

FIX-R14가 이 기대를 적용했다. 제품 src 변경은 없고 입력·ID·분모와 엄격 제어/쓰기 기대는 그대로다.

### 전역 진입은 target 단위로 처리

root의 계약 결정②(ADAPT-REG-01)는 다른 target의 fence 때문에 상태 조회·권위 무효화/검증·전체 목록을 함께 거부하지 않는 것이다. FIX-R4는 `global_reconciliation: none|best_effort`를 호출점에 명시한다. purpose 문자열로 정책을 추론하지 않는다. FIX-R4 당시 총9함수·16지점(compatibility private 진입 포함)을 다음처럼 분류했다.

| 정책 | 함수와 지점 수 | 의미 |
| --- | --- | --- |
| none: 11 | deletion_history_status1, invalidate_deletion_history1, _verify_deletion_history_impl7, check_local_catalog1, check_management_history1 | target S/ACK 재조정을 전역 선행조건으로 삼지 않음. verify의 자체 committed 검증과 원 권위/오류 채널 유지 |
| best_effort: 5 | sessions_page1, pending_deletions2, _inventory1, private _transaction compatibility1 | 공유1초 예산·try-only root/S·별도 R로 선택적 target 재조정. 한 target repair 실패가 전체 목록을 거부하지 않음 |

FIX-R13 이후 sessions_page는 위 query-only proof로 읽고 엄격 재조정을 시도하지 않는다(FIX-R14 D08 관측 `query_page_repair_attempts == [0]`). FIX-R15 후보 source의 best_effort 호출은 pending_deletions2·_inventory1·private _transaction compatibility1이고 none 11지점은 그대로다.

best_effort는 optional repair의 Exception만 격리하고 BaseException을 삼키지 않는다. 실제 목록 SQL/journal 검증은 catch 밖에서 원 오류를 전파한다. 미재조정 target을 RAM tuple이나 빈 결과로 대체하지 않는다. durable state/version은 committed SQL에서 오며 기존 live/claim transient 표시는 durable 사실이 아니다. target이 정해진 진입의 strict 원칙과 `_live` 자체의 거부는 유지한다.

### 논리 fence와 native 부채의 분리

U2P-R-04(S1)는 별도 R이 target fence를 풀어도 M의 실패 rollback transaction이 남아, 다음 `create_session`이 committed 행 없이 성공을 반환한 독립 반례다. 실제 Connection의 native effect **전** COMMIT/rollback 오류를 명시 주입했고 같은 공개 BASE counterpart는 다음 쓰기를 거부했다. 실디스크 사고를 관측한 것은 아니다. 기존 P12는 실제 rollback 완료 **후** 오류 주입이므로 다른 cut이다.

FIX-R5는 `_Slot.native_debt`를 논리 target fence/과거 cleanup_errors와 구별한다. 새 M/W/L loan은 C와 slot을 소유한 뒤 **업무 SQL·caller 연결 전달 전** 실제 native transaction을 rollback하고 상태를 재확인한다. 실패하면 원 오류·부채를 유지해 거부하고, 정상 반환했어도 transaction 잔존이면 알려진 TRANSACTION_CLEANUP_PENDING을 기존 공개 채널로 매핑한다. 자동 연결 폐기/재개방은 도입하지 않았다. 실제 정리가 확인된 때만 새 BEGIN과 업무 SQL을 허용한다.

정상 중첩은 같은 loan·thread·현재 request token의 명시적인 `transaction_frame` 깊이로만 판정한다. Library/Loan.transaction과 Job/Content가 이 frame을 공유하고 constructor/legacy도 명시 connection/threadlocal 깊이를 쓴다. native `in_transaction`은 정리 필요성의 관측이지 중첩의 근거가 아니다. release는 cursor/rollback 오류를 원 primary note에 남기거나 cleanup-only 오류로 전파하면서 실제 loan/C/active 반환을 시도한다. 부채는 확인된 정리/close만 해소한다. R의 committed health/status 반환이나 논리 fence 해제를 native 청소 ACK로 세지 않는다. L14 repair/refuse/control/nested 네 subtrace의 작성자 통과는 pB의 최종 S1 재확인과 구분한다. query-only proof는 fence를 지우지 않는다(R12-ACK01 "WITHOUT clearing the fence"). FIX-R11의 target 확인 child는 부모의 실제 transaction·tx_depth·native 부채를 유지한 채 committed 값만 읽는다.

pB r4는 원 독립 반례2행을 byte 그대로 새 source에서 실행해 정상/장애 후 새 create 모두 PASS로 확인했다. 추가6행은 Library M/Job L/Content L × rollback 예외/no-effect이며, loan body·업무 SQL0 거부와 원 오류/부채 유지·주입 해제 후 실제 정리/재사용을 확인했다. 이6행을 Job/Content 공개 callback 전체 검증으로 확대하지 않는다. 같은 loan/thread/token의 frame 깊이1→2→1→0과 다른 실제 thread/request의 거부, legacy 같은 connection 중첩·다른 connection 거부/종료 뒤 threadlocal 해제도 확인했다. 잘못된 root 보유 선행조건의 최초 frame 표본은 harness INVALID1(9 PASS/1 FAIL)로 보존했고, 선행조건을 바로잡은 단독1회 PASS를 원 실행10 PASS로 소급하지 않았다. pB r5·r6도 원 native-debt 반례2를 byte 그대로 재실행해 PASS를 확인했다.

## FIX-R16~R22: U2P-R-12 성능·3.11 CI·T1·R22 gate HOLD

FIX-R16(pA, `fix-r16/report.md` a886ca0a…)은 r7의 U2P-R-07~10과 U2P-PERF-01(P1·P2)을 고쳤다. 신규89는 LF·CRLF 89/89, 작성자 변이 묶음은 23/23 KILLED(CONTROL 5/5)였고, isolation I10은 강제 순서로 바꿨다. r8(`recheck-r8.md` 2b84d217…)은 U2P-R-07~10과 PERF-01을 CLOSED로 판정하고 새 S3 U2P-R-11·13·14와 S2 U2P-R-12를 열었다. U2P-R-12는 읽기마다 R 연결을 새로 빌리는 비용이다. r8은 R15 tree `85a16d4`의 CI(run 51079962623) core3.13에서 G05-TRACE depth-4가 시간 한도를 넘은 것(pA `fix-r16/prop-timeout`)을 근거로 이를 열었다. root 결정 R17-RECHECK-R8(`decision-r17-recheck-r8.json` 0cd21d61…)은 R16 gate `2e38575`의 core3.11 FAIL(같은 node timeout)을 입력으로 더해, 이를 공개 차단 S2로 수락하고 읽기당 R 연결 비용을 줄이되 시험 timeout은 올리지 않게 했다. gate는 현재 main 위 정확 tree의 원격 CI다.

FIX-R17(`fix-r17/report.md` 39a336b2…, r9가 인용한 판은 da77bea3… BLOCKED)은 `_library_db.py`에 P-POOL(idle 상한 2)·P-ACQ·P-ID(resolve 생략)를 넣고 U2P-R-11·13·14를 고쳤다. 61 trace 측정에서 BASE 대비 plain은 1.36~1.42배(R16 2.68~2.96배), branch coverage는 1.57~1.9배(R16 2.80~4.11배)였고, identity 확인은 trace당 969회에서 477회로 줄었다. 작성자 변이 24개 중 23 KILLED였고 MP8 1개는 설계상 동치다(r10 수용). FIX-R18(caf4626f…)은 r9의 S3 셋을 고쳤다. `_PLAIN_READ_HEADS`에서 EXPLAIN을 빼 pool 상태 문제를 없앴고(U2P-R-15), 공허한 close 단언(U2P-R-16)과 safety 문서(U2P-R-17)를 고쳤다. R18의 별도 gate는 두지 않았다.

FIX-R19(4d4ab019…, BLOCKED: root 결정 요청 3건)의 (A)는 identity 확인 비용을 줄였다. `_DatabaseIdentity.check`는 DB 파일의 `os.lstat` 1회, 마지막 구성 요소, (dev, ino) 비교만 하고, 조상 전체를 보는 `check_path`는 결속 시점(owner 생성의 `read`와 connect 앞뒤의 `_open`)에만 한다. 의미 변화는 하나다. 같은 파일을 가리키는 조상 junction을 사용 때가 아니라 결속 때만 거부한다. trace당 stat+lstat은 BASE 4,257회, R18 8,656회(×2.03), R19 5,362회(×1.26)였고, `check_path`는 308 / 649 / 375회였다. root 결정 R20(`decision-r20.json` 22d25708…) `1_A`가 이를 수락했다. pB r11은 R18 대비 바뀐 의미가 '조상 junction → 같은 파일' 하나뿐임을 확인했고, 변이 M-A6의 생존은 사실상 동치로 보아 발견으로 세지 않았다.

FIX-R20(678758e6…)의 (P)는 관리 사전 검증(`_health_authority`의 `_journal_prefetch(fresh=True)`)을 기억(`_health_verified`)이 현재일 때 생략한다. 재사용 조건은 같은 세대, 그 뒤 게시 없음, 같은 index 객체, settled, 실패 기억 없음, `memo.journal is not None`, stamp가 `_intent_stamp`·현재 `_journal_stamp()` 둘 다와 같음(stat 오류면 재사용하지 않음), history 있음·열림이다(R22판 `fix-r22/safety.md` §8). 결정 시점 재확인에 실패하면 HISTORY_UNAVAILABLE이다. journal 본문 읽기는 trace당 8.0회에서 2.5회로 줄었지만 HEAVY 합계 시간에는 차이가 보이지 않았다(R19 190.7초, R20 191.3초). 결정 R20 `2_P`가 채택했다. 같은 판의 depth-4 분할(결정 `3_split`)은 한도 증가가 아니라 node당 작업량 조정이다. `DEPTH4_SHARDS = 4`로 depth-4 trace를 4 node(`G05-TRACE-depth-4-shard-{k}of4`)로 나누고, census node가 크기 [601, 600, 600, 600]·합 2,401·중복 0을 단언한다. 선언 trace 분모 2,801과 worker당 600초는 그대로이고 depth node는 5개에서 8개가 됐다. 이 분할 시험 파일이 정확 범위의 24번째 파일이다. 결정 `4_lane`(lane 분리)은 R20 정확 tree CI가 그래도 3.11 한도를 넘을 때만 하기로 미뤘다.

R19 gate `f94c67f`의 core3.11은 depth-4는 통과했지만 G17-C-067~069(2트랙, stage 10, kill·sync-prefix·tear)에서 `blocks.jsonl`이 없어 시험의 `journal.stat()`가 FileNotFoundError로 실패했다(3/31,370). FIX-R21(dfcf3c59…, BLOCKED)의 분석(`fix-r21/analysis.md` d8bee15f…)에 따르면 U2는 생성 순서(mkdir → pcm → journal, `storage/chunks.py`)를 바꾸지 않았다. 바뀐 것은 상대 타이밍이고, checkpoint 뒤에 파일이 생기는 비율이 BASE 0/30, R19·R20 각 18/30이었다. 이 경쟁은 BASE fixture 구조에도 있다(3.11에서 창이 더 길다는 것은 정적 추정이다). 강제 재현에서 원래 oracle은 BASE·R19·R20 모두 FileNotFoundError ×3이었다. root 결정 R21(`decision-r21.json` 4030645f…)은 제품 대안을 채택하지 않고 시험 oracle T1을 채택했다. snapshot 기록이 0건인 writer 폴더에 한해 pcm이나 journal이 없어도 받아들이며, 그 writer는 sequence를 내지 않는다. 분모·손 기대·한도는 그대로이고 이 시험 파일이 25번째 파일이다. stage 14에서 pcm 생성과 journal 생성 사이를 결정적으로 kill하는 6행(T2)은 U2 공개 뒤 별도 단위 G17-C-STAGE14다.

FIX-R22는 r11의 S3 셋을 고쳤다. U2P-R-19는 safety §8 서술의 정밀도다. 조건 목록에 `memo.journal is None`이 빠졌고, 게시 지점 근거(세대 조건, MR20-P4 동치 근거 포함)를 바로잡았으며, '범위 밖' 서술을 고쳤다. U2P-R-20은 (P) 조건 행 P9(`memo.journal is None`)·P10(stamp stat 오류)이다. U2P-R-21은 T1의 음성 대조다. 기록이 있는 writer의 파일이 없으면 거부하는 `T1_REFUSAL`과 상시 행 2개를 더했다(r11 대조에서는 T1 단언이 없으면 마지막 기록 writer의 journal 손실 2/4가 통과했다). 작성자 변이 M-P9·M-P10·M-T1은 3/3 KILLED였고, r12에서 M-T1b·M-T1c까지 KILLED였으며 r11 대조 16행은 R22 tree에서 16/16 PASS였다. root 결정 R22(`decision-r22.json` 421990f4…)는 U2P-R-12를 R20/R21 gate CI 3.11 결과까지 HOLD로 두고, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 갖는다고 정했다. r12는 root 지시(r66)에 따라 R20 결과만으로 U2P-R-12를 조건부 종결했다. 그 뒤의 R21 gate `18f9ca0` core3.11은 G17-C-076의 actor ready timeout 30초(빈 로그)와 C-077·078의 FileExistsError 연쇄로 실패했다.

R22 gate `9135500`의 core3.13은 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. 원본 미디어는 보존됐다(오류 code 이름). root는 U2를 HOLD로 되돌렸다(root 기록 2026-12-23T09:06:27Z). 그 뒤의 진단·결정과 FIX-R23~R24는 아래 'FIX-R23~R24' 절에 있다.

gate tree의 원격 CI는 다음과 같다(root 기록과 결정 R28, 문서 작성자의 원격 조회0).

| gate(작성자 판) | parent | core3.11 | core3.13 | optional |
| --- | --- | --- | --- | --- |
| R16 `2e38575`, run 51139185635 | fb6c500 | FAIL: G05-TRACE depth-4 timeout(1 failed/31,327 passed), coverage 단계 미도달 | success | 기록 없음 |
| R17 `fb55c83`, run 51224546720 | ddbb909 | FAIL: depth-4 node가 10분 한도를 넘음(03:34Z), teardown 연쇄, job 120분에 취소(04:05Z) | success | success |
| R18 | — | 별도 gate 없음(작성자는 R17 CI가 R18에도 해당한다고 보고 재실행 여부를 root에 넘김) | — | — |
| R19 `f94c67f` | ddbb909 | FAIL 3/31,370: G17-C-067~069 FileNotFoundError(depth-4 PASS) | 기록 없음 | 기록 없음 |
| R20 `101b1ea` | ddbb909 | success | success | success |
| R21 `18f9ca0` | ddbb909 | FAIL: G17-C-076 actor ready timeout 30초(빈 로그), C-077·078 FileExistsError 연쇄 | success | 기록 없음 |
| R22 `9135500` | ddbb909 | success | FAIL: GS06-W-020 `register_chunk` commit의 `_PermitExpired` → 녹음 저장 중단 | success |
| R23 `4998604`, run 51318040331 | 49f257c | FAIL 1 failed/31,990 passed: GS11-H-029 소유 thread 호출 수 oracle(stat 413 대 435, lstat 152 대 154) | success | success |
| R24 `e7d0aa5`, run 51366883333 | ad4a7b1 | FAIL 15 failed/32,318 passed: `test_seal_mutex.py` 14(G15-HB4 9, G15-LATQ-seal0-commit700ms, G15-IDX-UI 4), G04-HU2-U23-V4b | FAIL: 같은 15건(15 failed/32,318 passed) | success |
| R25 `813f35b`(branch `task/g04-f3-hold-u2-r25-gate`, 27경로) | 44fa342 | FAIL 6 failed/32,337 passed: `test_obs_aib_01_ui.py` 03·04·05·09-bridge·09-window, `G04-F3-PERF-finalize-900` KeyError('chunk_count') | FAIL 5 failed/32,338 passed: `test_obs_aib_01_ui.py` 03·04·05·09-bridge·09-window | success |
| R26 `26dfadc`(branch `task/g04-f3-hold-u2-r26-gate`, 28경로) | a108589 | FAIL 2 failed/32,494 passed: `test_ui_s3a_ui.py` S3A-G1-V-REAL, `G17-C-076` | FAIL 1 failed/32,495 passed: `test_ui_s3a_ui.py` S3A-G1-V-REAL | success |
| R27 `810bec5`(branch `task/g04-f3-hold-u2-r27-gate`, 29경로), run 51481310133 | b4a340d | success: 32,585 passed(0:53:10, coverage 92.85%) | success: 32,585 passed(1:03:50, coverage 92.87%) | success |

R19~R22 gate의 run ID는 root 기록에 없다(R21·R22 결과는 root 기록 2026-12-23T09:06:27Z와 그 뒤의 `r21_gate_ci`·`r22_gate_ci`). R23 gate는 run 51318040331이다(로그 `build/ci-evidence/u2-r23-4998604-core311.log` a141bead…). root가 늦게 확인했고, 그 전까지 root 기록은 'CI pending'으로 잘못 남아 있었다(결정 R28). R24 gate는 run 51366883333이다(로그 `build/ci-evidence/u2-r24-e7d0aa5-core311.log` 47df5f65…, `build/ci-evidence/u2-r24-e7d0aa5-core313.log` bb70e978…, 결정 R29). R25 gate `813f35b`(parent main `44fa342`)의 CI는 실패했다(run 51432264067, 결정 R34). R26 gate `26dfadc`(parent main `a108589`, 28경로)의 CI도 실패했다(run 51461380149, 결정 R42). R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). R15 tree `85a16d4`의 run 51079962623 core3.13도 G05-TRACE depth-4 subprocess timeout 1건과 UI 영수증 결함 6건(G11-UB-43~48, 뒤의 TEST-UI-RECEIPT-02)으로 실패했다. U2P-R-12는 r8 OPEN(S2) → r9 검증 대기 → r10 CI 대기 → r11 HOLD → r12 조건부 CLOSED로 바뀌었다. 단위 U2는 그 뒤 R22 gate core3.13 실패로 HOLD가 됐고, FIX-R23·R24와 결정 R25·R27로 U2P-R-23·24가 닫혔다(아래 'FIX-R23~R24' 절).

## FIX-R23~R24: 게시 root 재획득(U2P-R-23)과 COMMIT 전 등록 대기(U2P-R-24)

R22 gate 실패 뒤 root 하위 에이전트 진단(`build/g04-f3-hold-u2-ci-r22/analysis-root/report.md` ce577aae…)은 원인을 둘로 나눴다. A는 U2 회귀(S1)다. `register_chunk`의 단일 5초 deadline이 COMMIT이 반환된 뒤의 root 재획득까지 포함했고, 그 만료가 `_sql_call`에서 DELETION_HISTORY_UNAVAILABLE로 잘못 분류됐다. main은 이 지점에서 root를 무기한 기다린다. 결정적 probe V4는 R22에서 FAIL, main에서 PASS였다. B는 러너 지연에 G17 하네스 결함이 겹친 것이다. G17 actor가 30초 안에 ready.json을 쓰지 못했고, 하네스 결함이 C-077·078로 연쇄됐다.

root 결정 R23(`decision-r23.json` 774266e1…, 2026-12-23T09:31:18Z)은 U2P-R-23을 S1 OPEN·공개 차단으로 열었다. 등록된 chunk가 실패로 보고되고 세션이 fence되어 녹음이 멈추며, 같은 src로 R20부터 잠복해 있었다는 판단이다. 고칠 것은 셋이다. F1은 register 경계의 permit 만료를 BUSY code5 origin=permit로 보내는 것이고, F2는 COMMIT이 반환된 뒤에는 등록 기한을 쓰지 않고 긴 안전 상한과 진단으로 기다리는 것이다(서면 lock-order 감사 동반). G17 하네스 B는 시험만 고치고 분모와 기대는 바꾸지 않는다. F3(sealer 재시도)·F4(게시 재설계)·F5(예산만 변경)는 범위 밖이다. 결정 R24(`decision-r24.json` 803a0e56…, 09:38:04Z)는 FIX-R23 구현을 승인하고 F2 상한 처리를 (a)로 정했다. 상한을 넘으면 `StateConflict` REGISTRATION_PUBLICATION_STALLED로 실패하고 기존 fence를 유지하며, 상한은 별도 단조 시계 60.0초·0.5초 단위다. 진단은 RAM 고리 32칸이고, warning은 5초 이상이거나 상한 초과일 때 code와 초만 남긴다. 같은 결정이 COMMIT 전 공유 5초 예산이 녹음을 멈출 수 있다는 문제를 DEF-U2-PRECOMMIT-BUDGET(S2 후보)으로 기록했고, lock-order 감사 요약과 U23 행을 이 문서 r6에 넘겼다.

FIX-R23(pA, `fix-r23/report.md` f23cf4d0…)의 제품 변경은 `src/recoryn/storage/library.py` 하나다. F1은 `_sql_call`이 register 경계의 `_PermitExpired`를 다시 올려 BUSY 채널로 보내게 했다(판정 순서 닫힘 → register permit → schema → history). F2는 register 경계에서 COMMIT이 반환된 뒤 `_acquire_publication_root`가 별도 시계 `_publication_clock`, 0.5초 단위, `_PUBLICATION_ROOT_LIMIT`(60.0초)로 기다리게 했다. 진단의 F2 권장은 register·health 경계였지만 결정과 구현은 register만이고, health·read 경계는 바뀌지 않았다. 진단 기록은 `_publication_waits`(32칸)와 warning `REGISTRATION_PUBLICATION_WAIT`다. G17 하네스 B는 `tests/integration/test_append_durability_crash.py`만 바꿨다. 시도마다 고유 checkpoint 폴더를 쓰고 실패 때 정리하며, `started.json`, 시작 120초·작업 60초, PYTHONUNBUFFERED와 faulthandler, 부모 단언 메시지의 단계·경과·poll을 더했다.

FIX-R23의 새 행 U23 6개는 `tests/unit/test_library_db_lanes.py`(U23-V4a·S1·L1)와 `tests/integration/test_append_fencing.py`(U23-V4b·R1·R2)에 있고, 시험 파일 수 14는 그대로다. R22 product에서 6/6이 의미 FAIL이고 후보에서 LF 6 passed ×3·CRLF 6 passed다. 필수 변이 MF1-1·MF2-1~4는 5/5 KILLED(CONTROL 6 passed)다. 모듈 A~E는 LF·CRLF 모두 PASS(A 657, B 601, C1 298, C2 200, D 383, E 637), G17은 122/122, ruff·format·mypy(101파일)는 통과다. lock-order 감사(`fix-r23/lock-order-audit.md` 39158df3…)의 결론은 반례 0이다. 이는 입구 guard에 근거한 구조 논증이며 동적 증명은 아니다. F2 지점의 sealer는 D·H·K·W loan을 쥐지만 ChunkWriter 잠금·`_sql_gates_lock`·SQLite 쓰기 잠금은 쥐지 않는다. root 보유자는 `_outside()` guard와 try-only 때문에 sealer를 기다리지 못한다.

R23 gate는 `4998604`다(parent main `49f257c`, tree `a0c706fe`, branch `task/g04-f3-hold-u2-r23-gate`, 25파일이 `fix-r23/spec-exact25-r23.json`과 같음). 그 원격 CI는 run 51318040331이다. core3.13·optional은 success였고, core3.11은 1 failed/31,990 passed였다. 실패한 것은 `tests/integration/test_deletion_history_races.py`의 GS11-H-029(`test_history_scale_management_preserves_every_accepted_recording_block`)이며, 소유 thread 호출 수 oracle이 stat 413 대 435, lstat 152 대 154로 달랐다(이력 1,000 대 10,000, 동시 capture). 로그는 `build/ci-evidence/u2-r23-4998604-core311.log`(a141bead…)다. root가 늦게 확인했고, 그 전 root 기록은 'CI pending'으로 남아 있었다. FIX-R23의 비작성자 검토 R1은 root 하위 에이전트가 했다(`fix-r23/review-root-r1/report.md` 1db3cb8b…, ACCEPTABLE, OPEN S0 0/S1 1/S2 0/S3 2). 결정 R23의 절차 문구와 FIX-R23 보고는 재확인자를 pB로 적었지만, 실제 검토는 이 R1이다. R1은 결정 11항목과의 일치, lock-order 반례 0, gate tree LF·CRLF에서 U23 6·lanes 84·fencing 176·G17 122 PASS를 확인했고, FIX-R23이 만든 S0~S2는 0이었다. 발견은 셋이다.

- S1(재분류 권고): 관리 `create_session`이나 ContentStore `create_transcript`의 COMMIT이 5.5초 걸리면 U2 녹음이 멈춘다. gate는 t≈5.3초에 sealer가 실패해 INTERRUPTED·chunk 2이고, main은 FINALIZED·chunk 6이다. 4.5초면 gate도 FINALIZED·chunk 6이다(main은 그 값으로 재지 않음). capture 우선순위는 활성 D 보유자를 선점하지 않고, permit `try_acquire`가 만료되며, writer 관측 기한은 경합이 없어도 실패한다.
- S3-a: 자체 변이 MO-1(commit_returned → commit_attempted)이 생존한다.
- S3-b: `_PublicationStalled`가 recover_session의 `except (ValueError, OSError)`에 잡혀 INVALID_BUNDLE·INVALID_STAGING으로 보고된다.

root 결정 R25(`decision-r25.json` 94804c43…, 11:48:44Z)는 U2P-R-23을 FIX-R23으로 CLOSED(R23 gate CI 대기)로 두고, DEF-U2-PRECOMMIT-BUDGET를 U2P-R-24(S1, 공개 차단)로 재분류했다. 무관한 D 보유자 하나가 5.5초 정체하면 main은 FINALIZED인데 U2는 녹음을 멈춘다(BUSY origin=permit, INTERRUPTED). 이는 녹음 저장이 STT·LLM과 독립이고 시간 만료로 멈추지 않는다는 불변식 위반이라는 판단이다. 고칠 방식은 (b)가 기본이다. D permit 대기, COMMIT 전 경합 root·gate 대기, writer 관측 대기에서 5초 기한을 빼고, 5초 busy_timeout은 native SQLITE_BUSY/LOCKED 재시도에만 남긴다(main 의미). S3-a·S3-b도 함께 고친다. 결정 R26(`decision-r26.json` fcc16948…, 12:19:54Z)은 (b)를 capture 등록에만 적용하고 native 예산의 시작점, COMMIT 전 상한과 닫힌 code, D행 재기대를 정했다. 승인한 재기대는 D01·D02·D08·D10·D12와 공통 deadline 단언이며, 이것을 capture 등록에 대한 U2-D06 계약 변경으로 보고 이 문서에 적게 했다. U24-M·C는 실제 5.5초 정체로, U24-O·R·G는 시계 점프로 둔다. 계약 내용은 위 '등록 deadline·예산' 절에 있다.

FIX-R24(pA, `fix-r24/report.md` 735b480a…)가 결정 R26을 구현했다. 제품 변경은 `library.py`와 `_library_db.py`(`_WriteCoordinator.acquire(..., give_up=None)`)다. capture 등록은 `_SQLBound.capture`로 판별하고, capture 요청의 coordinator deadline은 없으며 H/K/C 재입장 루프도 같은 상한을 쓴다. COMMIT 전 경합 root·gate 대기는 0.5초 단위 `_admission_wait`이고, writer 관측 대기는 시간 검사를 하지 않는다. 같은 제출이 세 가지를 더 고쳤다.

- S3-a(U24-A): 비capture 등록의 native COMMIT IOERR가 같은 오류 객체로 나오고 고리 기록이 0임을 고정한다(commit_returned 판별).
- S3-b(U24-B): recover_session의 bundle·staging 처리와 `_session_operation`이 두 stalled 예외를 일반 처리보다 먼저 다시 올린다.
- U2-OBS-1(U24-BT): G-P08b 검토에서 넘어온 관찰이다. delete_session 뒤 M lane busy_timeout이 0에서 5000으로 남던 것을, 세 곳에서 연결의 원래 값으로 복원한다.

U24 9행은 다음과 같다(fencing = `tests/integration/test_append_fencing.py`, lanes = `tests/unit/test_library_db_lanes.py`).

| 행 | 위치 | 자극 | R23 product | FIX-R24 |
| --- | --- | --- | --- | --- |
| U24-M | fencing | 관리 COMMIT 5.5초(실제 정체) | FAIL: 녹음 중단 | PASS: D 대기 5.36초, FINALIZED, chunk 6 |
| U24-C | fencing | ContentStore COMMIT 5.5초(실제 정체) | FAIL: 녹음 중단 | PASS: D 대기 5.36~5.37초 |
| U24-O | fencing | 첫 catalog SELECT에서 시계 +6초 | FAIL: STORAGE_FAILED | PASS |
| U24-R | fencing | 시계 점프 + root 0.3초 | FAIL | PASS: admission root 0.30초 |
| U24-G | fencing | capture 요청 직후 시계 점프 + gate dict 잠금 0.3초 | FAIL | PASS: admission gate 0.30초 |
| U24-L | fencing | 상한 0.3초, 관리 COMMIT 1.5초 | FAIL: 정체 없이 성공 | PASS: warning 1줄, queue 비움, chunk 행 2, recovery adopt 2 |
| U24-B | fencing | recovery 중 게시 상한 0.3초, root 1.5초 | FAIL: INVALID_BUNDLE 경로 | PASS: 닫힌 code, 두 번째 recovery 정상 |
| U24-A | lanes | 비capture, native COMMIT IOERR + 시계 점프 + root 2.0초 | PASS(고정 행) | PASS: 같은 오류 객체, 고리 0 |
| U24-BT | lanes | delete 뒤와 projection 재작성 뒤의 lane busy | FAIL: M 5000 | PASS: M 0, L 5000 |

BASE(R23 product)에서 23행(U24 9 + D01~D12 + I09·I10)은 22 failed/1 passed다. 기존 행의 기대는 이렇게 바뀌었다(`fix-r24/report.md` §5). D01·D08·D10·D12와 D01·D08 subtrace는 재기대했고, D04는 단언을 더했으며, D02·D03·D05~D07·D09·D11은 공통 단언만 바뀌었다. 결정 R26 목록 밖의 작성자 판단 넷은 결정 R27이 수용했다.

1. I09·I10의 비교 기준을 capture 요청 deadline에서 `register_entry + 5.0`으로 바꿨다. 직접 귀결이고 손 literal로 같거나 더 엄격하다.
2. U23-V4b의 고리 비교를 phase "publication" 기록으로 좁혔다. 승인된 고리 확장의 직접 귀결이며 작은 손실을 수용했다.
3. S3-b 재전파를 `_session_operation`까지 넓혔다. 결정 R25 S3-b의 의도 안이며, `register_chunk`에 닿는 것은 `_recover_session`뿐이다.
4. D08 subtrace를 `_ADMISSION_LIMIT` 1.0초의 실패 경로로 유지했다. MF4-5b를 죽이는 유일한 행이며, 결정 R26의 '성공' 문구를 대체한다.

변이 15개(MF4-1~4, MF4-5·5b, MF4-6~8, MF4-8b, MF4-9, MF4-10a~c, MO-1)는 15/15 KILLED다(CONTROL 29 passed). 모듈 A~E는 LF·CRLF 모두 PASS다(A 659, B 608, C1 298, C2 200, D 383, E 637). 행 29(U24 9 + U23 6 + D01~D12 + I09·I10)는 LF 29 ×3·CRLF 29이고, G17은 122/122, ruff·format·mypy(101파일)는 통과다. lock-order 감사 r24(`fix-r24/lock-order-audit-r24.md` f2ee713a…)의 결론도 반례 0이다. 새 대기 A1(D permit)·A2(COMMIT 전 root)·A3(`_sql_gates_lock`)와 시간 검사가 없어진 A4(writer 관측)를 대조했다. 감사 뒤 들어간 재전파와 OBS-1 PRAGMA 한 문장은 새 대기를 만들지 않는다.

FIX-R24의 비작성자 재확인 R1은 root 하위 에이전트가 했다(`fix-r24/review-root-r1/report.md` 27c3dd08…, ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 3). 정확 tree gate `e7d0aa5`에서 LF로 16 passed였다(U24 9, U23-V4b, D01·D08·D12, 검토자 probe 3). 검토자 probe에는 PR-1(거래 중 root 정체)과 PR-2(gate 정체)가 들어 있다. 결정 R27(`decision-r27.json` 53d10107…, 15:40:08Z)은 U2P-R-24를 결정 R26 범위 안에서 CLOSED로 두고 위 이탈 넷을 수용했다. S3 셋은 이렇게 정했다.

- S3-1(native 예산 문구): 현행 동작을 유지하고, '등록 deadline·예산' 절에 정확히 적는다.
- S3-2는 후속 결함 DEF-U2-U24MC-SENSITIVITY다. U24-M·C는 `any(seconds >= 4.0)`만 단언한다. 그래서 느린 host에서 D 대기가 5초 아래로 내려가면, 행이 R23 판별력을 잃은 채 PASS할 수 있다(실측 5.36초, 여유 0.36초). 다음에 `test_append_fencing.py`를 고칠 때 `max(seconds) >= 5.0`(또는 정체 시작 직후 submit)을 단언한다.
- S3-3은 후속 결함 DEF-U2-PR12-ROWS다. 거래 중 root 정체와 gate 정체의 두 경로를 이후 단위에서 PR-1·PR-2 행으로 채택한다.

S3-2·S3-3은 공개를 막지 않는다. 결정 R27이 기록한 남는 위험은 셋이고, 결함으로 세지 않는다.

- desktop stop의 기본 timeout은 5초다. sealer가 느린 D 보유자를 5초 넘게 기다리면 stop이 `WRITER_ACK_PENDING`(다시 시도 가능)을 낸다.
- 긴 대기 중 seal FIFO와 capture queue가 차면 블록 거부(손실 계수)가 날 수 있다. 이것은 행으로 고정되지 않았다.
- 60초를 넘는 디스크급 정체(AI 쓰기 포함)는 승인된 안전 상한대로 녹음을 멈춘다.

R24 gate는 `e7d0aa5`다(parent main `ad4a7b1`, tree `830f2b08`, branch `task/g04-f3-hold-u2-r24-gate`, 25파일이 `fix-r24/spec-exact25-r24.json`과 같음). R23 gate 대비 25경로 중 5파일이 바뀌었다. 그 원격 CI 결과는 아래 'R24 gate CI와 FIX-R25' 절에 있다. 결정 R27의 다음 단계는 R24 gate CI 성공, 이 문서 r6과 그 비작성자 검토, main 공개였다.

결정 R28(`decision-r28.json` c9f67d84…, 2026-12-23T16:30:37Z)은 r6 문서의 비작성자 검토(root 하위 에이전트, ACCEPTABLE S3 3)를 r6b로 고치게 하고, R23 gate CI의 GS11-H-029 실패를 새 보류 항목 U2P-R-25로 열었다. 동시 capture에서 U2 tree의 GS11-H-029 소유 thread 호출 수가 흔들린다는 것이고, 심각도는 분석 뒤에 정한다. U2 공개는 이것이 분류되고(시험 oracle의 시간 문제인지, 제품 hot-path 재시도 회귀인지) R24 gate CI 결과가 나올 때까지 보류된다고 정했다. 분석은 root 하위 에이전트가 맡았고(읽기 전용, `ad4a7b1`·`e7d0aa5`에서 단일 시험의 가벼운 재현), 그 결과와 결정 R29·R30은 아래 'R24 gate CI와 FIX-R25' 절에 있다.

## R24 gate CI와 FIX-R25: U2P-R-25·26·27

R24 정확 tree gate `e7d0aa5`의 원격 CI(run 51366883333)는 optional만 success였다. core3.11은 15 failed/32,318 passed였고, core3.13도 같은 15건으로 실패했다(로그 `build/ci-evidence/u2-r24-e7d0aa5-core311.log` 47df5f65…, `build/ci-evidence/u2-r24-e7d0aa5-core313.log` bb70e978…). 15건은 `tests/integration/test_seal_mutex.py` 14건(G15-HB4 9, G15-LATQ-seal0-commit700ms, G15-IDX-UI 4)과 G04-HU2-U23-V4b다.

root 결정 R29(`decision-r29.json` f49a3709…, 2026-12-23T16:49:33Z)는 두 항목을 열었다.

- U2P-R-26(S1, 공개 차단): main의 CI-TIMING-01·02 시험과 U2 설계의 의미 충돌이다. `test_seal_mutex.py`는 `49f257c..ad4a7b1`에서 CI-TIMING-01(`f1e08bf`)·02(`046ea59`)가 바꿨고 U2 경로 집합 밖이었다. `assert_attributable_bounds`의 배선 검사는 어떤 sealer root 보유가 SQLite 시간을 보여야 한다고 요구하고, LATQ는 주입한 commit 지연이 sealer 보유 안에 있기를 요구한다. 그러나 U2는 native SQL을 `root_mutex` 밖에서 실행한다(`_sql_call`이 root를 놓는다). 그래서 sealer의 root 보유에는 SQL이 없고, 두 Python에서 결정적으로 실패한다. 고칠 곳은 U2 쪽 시험이다. CI-TIMING의 의도는 지킨다: sealer 귀속·CPU 보유는 `HOLD_LIMIT_SECONDS` 아래여야 하고, 700 ms commit 주입에서도 sealer root 보유가 한도 아래이며 지연은 root 밖에서(예: lane·연결 시간) 관측되어야 한다. 이 의도 안에서 배선 검사를 U2 설계에 맞게 다시 기대한다. `tests/integration/test_seal_mutex.py`가 U2 경로 집합에 들어간다(26).
- U2P-R-27(S2, 공개 차단): U23-V4b의 oracle이 CI 시간에서 너무 엄격하다. 게시 기록 하나(register, acquired, False)가 더 나타났다. past_deadline True 기록은 정확히 하나이고, 다른 게시 기록은 acquired·past_deadline False이며 stalled가 없을 때만 허용하도록 고친다.

결정 R29는 FIX-R25를 pA에 맡겼다. 분석이 달리 증명하지 않는 한 시험 쪽만 고친다. BASE는 main `ad4a7b1` 위의 R24 후보다. HEAVY(`test_seal_mutex.py`·`test_append_fencing.py`·`test_library_db_lanes.py` LF·CRLF ×3과 oracle 민감도의 새 변이) 뒤 새 정확 tree gate를 만든다.

root 하위 에이전트 분석(`build/g04-f3-hold-u2-ci-r23/analysis-root/report.md` 13f4e88b…, CLASS B·S1 제안·공개 보류)은 R23 gate의 GS11-H-029를 이렇게 설명했다.

- 실패 행은 (histories 10,000, tracks 2, job)이고, oracle을 기록한 행은 GS11-H-021(1,000, 2, job)이다.
- CI의 차이(+22 stat, +2 lstat)는 owner thread에서 SQLite 연결을 한 번 더 연 비용과 정확히 같다.
- 원인은 둘이다. U2의 Library R 연결 pool(`_READ_POOL_LIMIT = 2`)을 owner thread와 RecordingService writer thread가 함께 쓴다. 그리고 D permit을 polling하는 `_WriteCoordinator.acquire`가 10 ms마다 `identity.check()`를 부른다. main에는 이런 출처가 없다.
- 로컬 재현에서 main은 자연·강제 섭동 모두 값이 일정했다. U2는 writer health checkpoint를 겹치게 하면 2/2 실패했다(lstat 152 대 153).
- 추가 비용은 상한이 있고 history 수와 무관하다. 그래서 제품 회귀는 아니다.

결정 R30(`decision-r30.json` d18b4d97…, 17:06:11Z)은 U2P-R-25를 S1·공개 차단·분류 B로 정했다. R17(U2P-R-12) 이후 공유 R pool과 D permit polling이 owner thread의 stat/lstat 수를 capture 타이밍에 의존하게 만들었고, GS11-H-029의 정확 동등 oracle은 설계상 맞지 않는다. 같은 잠복 flake가 R24와 delete 행에도 있다. 수정은 FIX-R25에 넣는다.

- `tests/integration/test_deletion_history_races.py`가 U2 경로 집합에 들어간다(`test_seal_mutex.py`와 함께 27).
- history를 건드리는 범주(open, fstat, scandir, names, body, full_sql, sql)와 새 `journal_meta` 범주(owner의 os.stat/os.lstat 가운데 deletion-journal 디렉터리와 그 항목에 대한 것, 결정 R31 S3-2 문구)는 정확 비교를 유지한다.
- 총 stat/lstat은 측정으로 정한 history 무관 경합 예산 안의 차이만 허용한다. 분석의 산술 출발점은 128이고, job·delete 행과 강제 섭동 P1(health checkpoint)·P2(owner pool miss)로 확인한다.
- 변이 M1~M3을 죽이고 P1·P2는 PASS해야 한다. 가능한 범위에서 3.11·3.13 LF·CRLF로 돌린다.

수정 없이 green 재실행을 받아들이는 안은 택하지 않았다(main에 알려진 flake가 남기 때문이다).

FIX-R25의 결과와 비작성자 재확인은 아래 'FIX-R25 결과와 비작성자 재확인' 절에 있다. R25 gate `813f35b`의 원격 CI는 실패했다(run 51432264067, 아래 'R25 gate CI와 FIX-R26' 절).

## FIX-R25 결과와 비작성자 재확인: U2P-R-25·26·27

pA의 FIX-R25(`fix-r25/report.md` 3071e66e…, REVIEW_READY)는 세 항목을 시험 쪽 변경만으로 고쳤다. 제품 변경은 0이다. R24 tree에서 CI 실패 15건 가운데 `test_seal_mutex.py` 14건을 로컬에서 재현했다. U23-V4b는 로컬에서 PASS였다(CI 시점에만 생기는 게시 기록 때문). 원인은 시험 장치와 oracle이었다.

- **바뀐 시험 3개**(경로 집합 27, `fix-r25/spec-exact27-r25.json` 5a5da027…):
  - `tests/integration/test_seal_mutex.py`: main 판(`8775fa50…`) 대비 +97/−31(작성자 보고 §1의 +88/−29는 오기)
  - `tests/integration/test_deletion_history_races.py`: main 판(`c68135ba…`) 대비 +24/−4
  - `tests/integration/test_append_fencing.py`: R24 판(`508a6996…`) 대비 +8/−3(V4b)
- **봉인:** `fix-r25/case-space.md`(d7d2dc0a…, U2P-R-26·27의 T1~T7)와 부록 `fix-r25/case-space-addendum-r25.md`(c6af06fd…, U2P-R-25의 H1~H4와 P·M)

### U2P-R-26(S1): CI-TIMING 배선의 U2판

- **원인 셋**(시험 장치와 U2 설계의 불일치, 제품 결함 아님):
  1. `RootHoldMeter`는 `__enter__`/`__exit__`만 기록했다. U2는 root를 `acquire(blocking=False/timeout)`와 `release()`로 다룬다(`_acquire_sql_root`, `_without_root`, `write_fence`).
  2. 측정기에 `_is_owned`가 없었다. 그래서 측정 중에는 U2의 `_sql_root_owned()`가 늘 False였고, U2 동작이 실제와 달랐다.
  3. SQLite 계측과 700 ms 지연은 `library._connection`(bootstrap 연결)에만 걸렸다. U2의 SQL과 등록 COMMIT은 lane 연결(`_ConnectionLoan._check()`)에서 일어난다.
  - CI-TIMING의 배선 검사는 이 빈 측정을 올바르게 잡았다.
- **고친 것:**
  - `RootHoldMeter`는 acquire/release로 얻은 보유도 기록한다(RLock 깊이 0↔1 경계). `_is_owned`는 실제 lock에 위임한다. root 밖 SQLite 호출을 thread별로 기록한다(`outside_calls`, `longest_outside`).
  - `sql_meter`는 이 Library owner의 lane 연결 loan(`_ConnectionLoan._check`)도 계측한다. 선택 인자 `delay`는 계측한 호출 안에서 돈다. LATQ의 `slow_commit`이 지연을 sealer thread의 `commit`에만 넣으므로, 지연은 sealer의 lane COMMIT(등록 COMMIT)에 걸린다.
  - HB4·IDX-UI(`assert_attributable_bounds`)의 판정(귀속·CPU < 0.5초)은 그대로다. 배선은 셋으로 바꿨다: 판정 가족의 보유가 기록됨, 그 가족의 root 밖 SQL이 계측됨, 판정·대상 가족 보유 안의 SQLite = 0.
  - LAT은 모든 행에서 sealer 보유가 기록돼야 한다. LATQ는 "주입 ≥ 1회이고 모두 root 밖, root 밖 최장 SQL ≥ 0.65초, sealer 벽시계 보유 < 0.5초"다. 귀속·CPU < 0.5초 판정은 그대로다. G15 사례 문서 §18.2는 LATQ의 sealer 벽시계 보유가 0.65초 이상이기를 기대했다(지연이 root 안). U2판은 그 기대를 0.5초 미만으로 뒤집는다.
- **봉인 전 사실(probe):** root 안 SQLite는 HB4·IDX-UI·LATQ 모두 0이었다. 최대 보유는 HB4 3.6 ms, IDX-UI 14.2 ms, LATQ 4.5 ms였다. LATQ의 주입 6회는 모두 root 밖이었고, root 밖 최장은 0.7015초였다.
- 이 배선은 G15 사례 문서 §20에 적었다(결정 R31 S3-3).

### U2P-R-27(S2): U23-V4b oracle

게시 기록 가운데 past_deadline True는 정확히 1건이고 (register, acquired)다. 나머지 게시 기록은 (register, acquired, False)만 허용한다. 고리 전체에 stalled는 0이다.

### U2P-R-25(S1): GS11-H 호출 수를 범주 exact와 경합 예산으로

- history를 건드리는 범주(open, fstat, scandir, names, sql, body, full_sql)와 새 `journal_meta`는 exact로 비교한다. `journal_meta`는 owner의 os.stat·os.lstat 가운데 deletion-journal 디렉터리와 그 항목에 대한 것이다. 구현은 경로에 `deletion-journal`이 든 호출을 세므로 디렉터리 자체도 센다(결정 R31 S3-2 문구).
- stat과 lstat은 각각 두 H 사이 차이 Δ의 절댓값이 `CONTENTION_BUDGET` = 128 이하일 때만 허용한다. 128은 규칙 H3(관측 최대의 2배 이상, 변이 M2의 Δ 846 미만)으로 확정했다.
- **섭동**(oracle 쌍 8행, 비교 행 10000에만, 10회 모두 8 passed): P0 자연 1회(Δ 모두 0), P1 writer health checkpoint 강제 3회(lstat +1~+4), P2 owner pool miss 강제 3회(job 쌍 stat +24·lstat +2, delete 쌍 0), P1+P2 3회. 관측 최대는 stat 24, lstat 4다.
- **분류 규칙(결정 R31 S3-1):** HISTORY_EXACT 8범주가 모두 같고 lstat만 예산을 넘으면, 그 실패는 history 회귀가 아니라 경합으로 분류한다. lstat 예산은 시간에 비례한다(owner가 D를 기다리는 10 ms마다 lstat 1회, 128은 누적 약 1.28초). 측정은 로컬 고속 디스크뿐이라 CI 디스크의 꼬리를 대표하지 못한다. writer health commit 0.7초 지연(P3) 실측은 선택으로 나중에 더한다. 이 규칙은 GS11 사례 문서 §7.1과 끝 절 'U2 FIX-R25: H 호출 수 oracle 개정'에 적었다.

### 변이와 게이트(작성자, 최종 bytes)

| 대상 | 결과 |
| --- | --- |
| seal 변이(노드 15: HB4 9, LATQ, IDX-UI 4, V4b) | CONTROL 15 passed. MS-1(`_without_root`가 root를 놓지 않음)·MS-1b(native 호출만 root 안)는 제품 guard(`ROOT_SQL_REENTRY` → `DELETION_HISTORY_UNAVAILABLE`)로 15 FAIL. MS-2(측정기가 보유를 기록하지 않음)·MS-3(lane 계측 없음)은 14 FAIL, MS-4(주입 지연을 root를 쥔 채)는 LATQ FAIL, MV4b-1·MF2-1은 V4b FAIL. 모두 KILLED |
| history 변이 | M1(history 1000개마다 journal 항목 stat): `journal_meta` 72 ≠ 18. M2(64개마다 db stat): stat 846 > 128. M3(`deleted_sessions` 전체 조회): full_sql 6. 모두 KILLED |
| 집계 | 기록된 변이는 10개(seal 7, history 3)이고 모두 KILLED다. 작성자 보고 첫 줄은 "변이 11/11 KILLED"로 적었다 |
| `test_seal_mutex.py` | LF ×3·CRLF ×3 각 104 passed |
| `test_append_fencing.py` + `test_library_db_lanes.py` | LF ×3·CRLF ×3 각 269 passed |
| `test_deletion_history_races.py` H 16행 | LF ×3·CRLF ×3 각 16 passed |
| main 대조 | main 제품 + 새 history 시험에서 H16 16 passed |
| 정적 | ruff 0, format 261, mypy 102파일 OK |

- 위 실행은 모두 작성자의 것이다. 작성자 실행은 Python 3.13.1뿐이고, 3.11은 R25 gate 원격 CI가 본다.

### 비작성자 재확인 R1과 결정 R31

- **재확인 R1**(root 하위 에이전트, `fix-r25/review-root-r1/report.md` 75e2655f…): ACCEPTABLE, OPEN S0 0 / S1 0 / S2 0 / S3 3.
  - gate `813f35b`(parent main `44fa342`)의 변경 경로는 spec 27경로와 정확히 같고(대칭차 0), 27/27 bytes가 같다. `e7d0aa5`와 같은 경로는 24개이고 제품 7파일이 모두 든다. 다른 경로는 시험 3개뿐이다.
  - `e7d0aa5..813f35b`의 src 차이는 `ui/ai_bridge.py`·`ui/content.py`뿐이다(main `ad4a7b1..44fa342`의 OBS-AIB-01). 그 구간의 5경로는 27경로와 겹치지 않는다.
  - 재현(gate tree, 한 프로세스, 5 passed): LATQ(주입 6, 보유 중 주입 0, root 밖 최장 0.7195초, sealer 최대 보유 3.7 ms, fifo 0, 거부 0), HB4-finalize-before-register, U23-V4b.
  - **RX-1**(검토자의 제품 측 변이, guard와 독립): `_SQLAccess.commit`이 `run` fence 없이 COMMIT하고 그 COMMIT에 한해 `owner.outside()` guard를 건너뛴다. LATQ(sealer 보유 0.7025초 중 SQLite 0.7024초)와 HB4(root 안 SQLite = 0 단언)가 이를 잡았다. main 시대 oracle이었다면 둘 다 통과했다. 작성자의 MS-1·MS-1b가 guard에서 죽어 남은 oracle 민감도 공백을 RX-1이 닫았다.
  - S3는 셋이다. S3-1은 lstat 예산의 시간 비례, S3-2는 `journal_meta` 문구, S3-3은 문서 후속이 gate tree에 없다는 점이다.
- **결정 R31**(`decision-r31.json` e1e6bf9d…, 2026-12-23T20:50:29Z):
  - U2P-R-25·26·27은 FIX-R25(시험 쪽)로 닫는다. R25 gate `813f35b` CI 성공이 조건이다.
  - S3-1은 GS11 문서에 분류 규칙을 적고, P3 측정은 선택이다.
  - S3-2는 문서와 주석 문구를 '디렉터리와 그 항목'으로 맞춘다. 문서 쪽은 맞췄다. 시험 주석(`test_deletion_history_races.py`의 'deletion-journal entries')은 지금 고치지 않는다. 고치면 시험 bytes가 바뀌어 R25 gate tree와 공개 시험 bytes가 달라지기 때문이다. 후속 단위가 맞춘다(결정 R32 O7, 배정표 DEF-U2-DHR-COMMENT).
  - S3-3(G15 사례 문서의 배선 문구, GS11 §7.1, 이 경계 문서)은 U2 문서(r6d부터)에 넣어 U2와 함께 공개한다. 그래서 공개 경로 집합은 27에 `docs/testing/g15-seal-mutex-cases.md`, `docs/testing/gs11-deletion-history-scale-cases.md`를 더한 29(runtime7 + 시험16 + 문서6)다. 두 문서는 시험·CI에 영향이 없어 gate 27경로는 그대로다.
  - 결정 R31의 다음 단계는 R25 gate CI 성공, 문서 r6d의 비작성자 검토, U2 공개였다. r6d 검토는 ACCEPTABLE S3 5였고(결정 R32), r6e가 그 S3를 고쳤다. 그 뒤 r6f(결정 R33), r6g(결정 R34~R36), r6h(결정 R37), r6i(결정 R38), r6j(결정 R43), r6k(결정 R45)가 이어졌다.

### 남는 위험(결정 R27의 셋에 더함)

- **U2-OBS-2(소비자 건강 쓰기의 끈적한 fence):**
  - U2(R24, FIX-R25에서도 제품은 같음)에서 소비자 thread 자신의 건강 checkpoint COMMIT이 반환된 뒤, `_without_root` 끝의 root 재획득은 health 비차단(try-only)이다.
  - 그때 다른 thread가 root를 쥐고 있으면 `_HealthDeferred`가 나고, COMMIT을 시도했으므로 세션 fence가 게시되어 남는다.
  - 그러면 소비자는 append마다 R lane 읽기 transaction을 쓴다. 실행 중에는 이 fence를 풀 수 없다.
  - DEF-G15-R1(계약 r2 §5.7의 규칙 (i))이 이를 닫았다. `T_post`는 root 재획득마다 1.0초이고, 남는 것은 `T_post`를 넘는 장기 root 보유가 남기는 fence다(행 F10). U2 작성자 pA가 검토했다(`build/def-g15-r1/review-pa-d9/report.md`, ACCEPTABLE S3 3, 판정 r8). COMMIT 반환 뒤의 건강 root 재획득에 별도 상한 `T_post`(F2와 같은 모양)를 두고, 모든 health bound에 적용한다(DEF-G15-R1 판정 r1 `decisions-r1.json` abcb68cc…의 D-9 (i)와 U2-OBS-2 항목). 구현은 U2 공개 뒤의 DEF-G15-R1 단위다.
- 결정 R27의 둘째 위험(긴 대기 중 seal FIFO와 capture queue 포화로 인한 손실 계수, 행 미고정)의 관련 후속은 DEF-G15-SLOWDISK R3 판정(`build/def-g15-slowdisk/decisions-r2.json` 86050acd…)이다. 그 판정은 U2 공개 뒤 G04 sealer 계열 첫 단위(DEF-G15-R3)가 행 R3C-1~3으로 지금 동작을 고정하고, 손실 전 고지(H2)와 초·트랙 수를 반영한 FIFO 용량·정지 drain을 더하도록 정했다.

## R25 gate CI와 FIX-R26: U2P-R-28·29

결정 R34(`decision-r34.json` 9265ac3a…, 2026-12-23T22:17:02Z)는 R25 gate `813f35b`의 원격 CI run 51432264067을 기록했다. optional job은 성공했다. core3.13은 5 failed / 32,338 passed, core3.11은 6 failed / 32,337 passed(1:36:26)였다. 로그는 `build/ci-evidence/u2-r25-813f35b-core311.log`(886e0fd9…)와 `build/ci-evidence/u2-r25-813f35b-core313.log`(3e2fafad…)다.

- **U2P-R-28:** 두 Python에서 `tests/ui/test_obs_aib_01_ui.py`의 03·04·05·09-bridge·09-window가 실패했다. 이 OBS-AIB-01 시험(main `44fa342`, gate의 parent)은 삭제 이력 거부를 `library._writer_intent`로 주입한다. U2의 `ContentStore._live`는 `library._content_session_fence`를 쓰므로 주입이 닿지 않았다. 결정 R34는 S1·공개 차단으로 열었다.
- **U2P-R-29:** core3.11에서만 `tests/integration/test_unfinished_recovery.py::test_management_never_blocks_another_recording[G04-F3-PERF-finalize-900]`이 실패했다. `finalize_unfinished`가 50.8초 뒤 `chunk_count` 없는 dict를 돌려줘 `KeyError('chunk_count')`가 났다. R23·R24 gate에서는 통과했고, R24 뒤 제품은 같다. 결정 R34는 심각도를 분석 뒤로 미뤘다.

결정 R35(`decision-r35.json` 1d30660b…, 22:41:08Z)는 root 하위 에이전트의 분석(`build/g04-f3-hold-u2-ci-r25/analysis-root/report.md` 65432060…)을 받아 둘을 정했다.

- **U2P-R-28은 S2·공개 차단이고, 시험 rig 불일치이며 제품 회귀가 아니다.** 같은 뜻의 주입으로 U2에서 OBS-AIB-01 동작(DELETION_HISTORY_UNAVAILABLE 대응, READY 뒤 재load)을 확인했고, 변이 M1·M2가 죽었다. 고칠 방식은 `library._writer_names` 주입과 도달 oracle이다. `tests/ui/test_obs_aib_01_ui.py`가 U2 경로 집합에 들어간다.
- **U2P-R-29는 S3 분류 A다.** 느린 recover 동안 30초 삭제 이력 수신증이 만료되면 `finalize_unfinished`는 정당하게 DEFERRED를 돌려준다. 고칠 방식은 관리 작업 동안 5초마다 `verify_deletion_history()`를 부르는 감사 thread이고, 최종 oracle은 그대로다.
- **DEF-FINALIZE-RECEIPT(후속 S3, main에도 있음):** 앱의 주기 감사가 없을 때, recover 확인만으로 30초를 넘는 세션은 recover 전에 수신증이 새로 고쳐지지 않아 재시도마다 DEFERRED가 된다. U2 공개 뒤 G04 계열 단위가 맡고, U2 공개를 막지 않는다.

FIX-R26(pA, `fix-r26/report.md` 2eed8eca…, REVIEW_READY)은 root diff 두 개를 적용했다. 시험 2개만 바뀌었고 제품 bytes는 불변이다. 경로 집합은 28이다(`fix-r26/spec-exact28-r26.json` 57e78e96…, runtime7 + 시험17 + 문서4).

- **`tests/ui/test_obs_aib_01_ui.py`(새 28번째 경로):** 주입을 `library._writer_names`로 옮기고, helper `break_journal_names`와 도달 oracle(03·05 `hits >= 1`, 04 `hits`)을 더했다. 지운 단언은 없다.
- **`tests/integration/test_unfinished_recovery.py`:** `g04-history-audit` thread(+14/−0)를 더했다. 보유 판정은 thread 이름 `g04-management`의 정확 일치로만 하므로, 감사 thread는 판정에 들지 않는다.
- **작성자 실행(이 PC, gate `813f35b` + 후보 2파일):**
  - BASE의 obs 시험은 CI와 같은 5행이 실패했다.
  - 두 파일 LF·CRLF는 각 73 passed다.
  - M1(`guarded()`가 `StateConflict`만 잡음)은 02·05에서, M2(수신증 변화 재load 조건 무력화)는 03·05·09-bridge·09-window에서 죽었다.
  - 정적 검사(ruff, format, mypy 102)는 통과했다. root diff 대비 차이는 `ruff format`의 줄 나눔·따옴표뿐이다.
  - 느린 runner의 PERF 재현은 분석가의 재현(`verify_bundle`에 35 ms 지연)을 인용한다.

비작성자 재확인 R1(root 하위 에이전트, `fix-r26/review-root-r1/report.md` 2bf56334…)은 ACCEPTABLE, OPEN S0 0/S1 0/S2 0/S3 0이다.

- 제품 7경로가 `e7d0aa5`·`813f35b`·`26dfadc`에서 spec과 같다. R25 대비 추가 경로는 obs 시험 하나이고, bytes가 바뀐 기존 경로는 `test_unfinished_recovery.py` 하나다.
- R26 gate `26dfadc`(branch `task/g04-f3-hold-u2-r26-gate`, parent main `a108589`)는 parent 대비 정확히 28경로이고, 28 blob이 spec과 같다(tree `898544f6…`, trailer 0).
- **관찰:**
  - 작성자 실행에는 CI의 `-W error::ResourceWarning`이 없었다. obs 파일은 재확인에서 그 플래그로 통과했고, PERF 행은 R26 gate CI가 본다.
  - `print("AUDITS", …)` 진단 출력이 남는다(실패 때만 보임).

결정 R36(`decision-r36.json` 8b621909…, 23:23:31Z)은 U2P-R-28·29를 FIX-R26(시험 쪽)으로 닫았다. 그때의 조건은 R26 gate CI 성공이었고, AUDITS 출력은 남긴다. 그때의 공개 순서는 다음과 같았다(결정 R43이 R27 gate로 옮겼다, 'R26 gate CI와 FIX-R27' 절).

1. R26 gate CI 성공과 이 문서의 기계·root 확인(결정 R36 당시 r6g, 결정 R37 뒤 r6h, 결정 R38 뒤 r6i)
2. 그때의 main 위에 정확 28경로와 확인을 통과한 판(결정 R39 때 r6i)의 문서로 U2 공개 commit(후보 `0cf7607` → `dcb6e5d`, 결정 R40·R41; R26 gate CI 실패로 보류, 결정 R42)
3. 그 commit의 CI
4. main

- R26 gate의 원격 CI는 실패했다(run 51461380149, 결정 R42, 아래 'R26 gate CI와 FIX-R27' 절).
- main은 R25 gate 뒤 GS-P06b(`4837b90`), UI-S3-AB(`6df4ce0`), G-P16b-2(`a108589`), GS-P07(`2237acb`)로 나아갔다. 28경로는 `44fa342..2237acb`에서 바뀌지 않았다. 재확인 R1이 `a108589`까지 확인했고, root가 `a108589..2237acb`의 겹침 0을 확인했다.

## R26 gate CI와 FIX-R27: U2P-R-30·31

결정 R42(`decision-r42.json` 46f7cbd9…, 2026-12-24T00:56:56Z)는 R26 gate `26dfadc`의 원격 CI run 51461380149를 기록했다. optional job은 성공했다. core3.11은 2 failed / 32,494 passed, core3.13은 1 failed / 32,495 passed였다. 로그는 `build/ci-evidence/u2-r26-26dfadc-core311.log`와 `build/ci-evidence/u2-r26-26dfadc-core313.log`다.

- **U2P-R-30:** 두 Python에서 `tests/ui/test_ui_s3a_ui.py`의 S3A-G1-V-REAL이 실패했다. 이 UI-S3-AB 시험(R25 BASE 뒤 공개, `6df4ce0`)은 실제 읽기 실패를 `store._db.close()`로 주입한다. U2에서는 읽기마다 새 R lane 연결을 쓰므로 그 주입이 읽기에 닿지 않는다.
- **U2P-R-31:** core3.11에서만 `G17-C-076` crash 행이 실패했다.

결정 R43(`decision-r43.json` 3066661c…, 01:13:57Z)은 root 하위 에이전트의 분석(`build/g04-f3-hold-u2-ci-r26/analysis-root/report.md` 7e53561b…)을 받아 정했다.

- **U2P-R-30은 S3, 시험 rig 불일치다.** 실제 읽기 실패에서 제품은 보이던 revision을 지킨다. 공개 close와 읽기 도중 R 연결 닫기를 모두 확인했다.
  - FIX-R27은 `build/g04-f3-hold-u2-ci-r26/analysis-root/fix-r27-s3a-v-real.diff`(ec3bd2a3…)를 적용한다. 그 읽기 자신의 연결을 닫는 주입과 도달 oracle을 더하고, literal oracle은 모두 남긴다.
  - gate tree와 main `2237acb`에서 통과하고, 변이 M1~M5가 죽는다(M3은 이 행만 잡는다).
  - `tests/ui/test_ui_s3a_ui.py`가 U2 경로 집합에 들어가 정확 29경로(runtime7 + 시험18 + 문서4)가 된다. 공개 경로는 31이다.
- **U2P-R-31은 S4 CI-TIMING이다(CI-TIMING-OBS-04).** 하네스의 liveness 틈이다.
  - stage-13 trigger는 `finish_capture_health`에만 있다. U2 try-only 경로에서 건강 쓰기가 미뤄지면 그것을 건너뛰고, `stop()`이 FINALIZED를 돌려준다.
  - U2에서는 고치지 않는다. 후속은 `stop()`이 checkpoint 없이 돌아오면 actor가 진단을 쓰고 0이 아닌 코드로 끝나게 하는 것이다.
- **관찰 OBS-U2-M2-ABORT:** 변이 M2만 넣은 UI 파일에서 gate tree의 native abort(0xC0000005)가 3회 중 2회 났다(main 0/3, 변이 없이는 0). 후속 관찰로 둔다.

그 사이의 결정은 다음과 같다.

- **결정 R39**(`decision-r39.json` 5083298c…): r6i를 U2 공개 문서로 받았다.
- **결정 R40**(04cda39b…): 공개 조립을 기록했다(후보 `0cf7607`, 30경로).
- **결정 R41**(2cb7c023…): 공개 문서 검토 S3 2를 받았다(메시지를 고친 후보 `dcb6e5d`, 같은 tree). 배정표 공개 행의 상태 표기와 CI 결과는 U2가 들어간 뒤 종결 단위가 적는다.
- R26 gate CI가 실패해 그 후보는 보류다(결정 R42).

FIX-R27(pA, `build/g04-f3-hold-u2-implementation/fix-r27/report.md` 717aad2f…)은 REVIEW_READY다. spec은 `spec-exact29-r27.json`(e2900b0f…, 29경로)이고, 원래 literal oracle 123개를 모두 유지하며 도달 oracle 2개를 더했다. 비작성자 재확인 R1(root 하위 에이전트, `fix-r27/review-root-r1/report.md` 747b5b9a…)은 ACCEPTABLE(OPEN S3 2)이고, 결정 R44(`decision-r44.json` 95926689…)가 U2P-R-30을 FIX-R27로 닫았다(R27 gate CI가 조건이었고, 그 CI는 run 51481310133에서 성공했다, 결정 R48). R1-S3-1은 기록만 하고, R1-S3-2(3.11의 sqlite3 문구)는 R27 gate의 3.11 다리가 확인했다(run 51481310133, 결정 R48).

공개 순서(결정 R43)는 다음과 같다.

1. FIX-R27
2. R27 정확 tree gate `810bec5`(branch `task/g04-f3-hold-u2-r27-gate`, parent main `b4a340d`, tree `af926148`, 29경로)
3. 그 gate의 CI
4. U2 공개 후보 r3(정확 29경로 + 이 문서들)
5. 그 commit의 CI
6. main

- R27 gate `810bec5`(parent main `b4a340d`, 29경로)의 원격 CI(run 51481310133)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R48). U2 공개 commit `d11b5ae`의 같은 SHA CI(run 51485765182)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R49).
- main은 그 뒤 GS-P07-FU(`b4a340d`)로 나아갔다. 4경로이고, U2 29경로와 겹치지 않는다.

## DDL·시험·남은 게이트

U2S4-02에서 생성자 DDL을 옮기며 생긴 공백 변화까지 복원했다. 기존 runtime6의 CREATE TABLE/INDEX/TRIGGER SQL literal multiset은 BASE와 **문자열 byte 동일**, 신규 primitive의 DDL 추가0이다. 의미상 같은 DDL이라는 주장으로 G09 FP/읽기 quota의 원 기대를 적응시키지 않았다.

경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이며 FIX-R6~R22에서 formal ID·분모를 바꾸지 않았다(FIX-R16 보고 '새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변'). FIX-R17~R22는 그 밖의 회귀·조건 행을 더했다: R17 RP 28 node와 L21 안의 R-11 52행, R19 6 node, R20 (P) P1~P8·depth-4 census 1·shard 4(선언 trace 분모 2,801 불변, depth node 5→8), R22 4 node(R20-P9·P10, G17 T1 음성 대조 2). 시험 파일은 U2-AM3의 관측 적응3(`test_blocked_reason_flow.py`·`test_publication_case_space.py`·`test_track_health.py`), U2-AM4의 close ACK 관측 적응1(`test_deletion_history_authority.py`), root 결정 R20의 `tests/property/test_pending_deletion_case_space.py`, R21의 `tests/integration/test_append_durability_crash.py`를 더해 14개다. AM3·AM4 적응은 관측 지점만 바꿨고 입력·손 oracle·ID·분모는 그대로다. R20 분할은 depth-4 node ID를 shard 4개와 census로 바꿨고(선언 분모·손 기대·한도 불변), R21 T1은 G17 시험 oracle의 공백을 메웠다(분모·손 기대·한도 불변). FIX-R6~R15에서 root가 채택한 손 기대 변경은 두 종류다. 기존 시험의 손 기대(원 oracle) 변경은 U2-AM2의 F 의존 손 값 재유도(free=5−qsize, I11 warm 조건)와 R13HAND01이다. 새 subtrace·행의 첫 기대 정정은 R8HAND01, R9HAND02, 그리고 R8/R9 새 coverage subtrace의 첫 오류 정정 사전 승인(변경 없는 BASE가 먼저 검사하는 경우, 입력 불변·BASE 행 인용, fleet 2026-12-03T13:47Z)이다. 그 이전의 계약 결정①·FIX3-OBS01 등은 §19 이력에 있다. 신규 관측의 가정 정정(R7OBS01, R11OBS02 등)과 작성자 구현 오류 정정(R11P01 등)은 원 oracle 변경이 아니며, 작성자가 정정하고 원 FAIL을 보존했다. FIX-R5 당시 작성자 실행은 LF/CRLF 신규 각89 PASS, CRLF 회귀2338 중2302 PASS/36 FAIL, 민감4모듈 CRLF 반복1회288 PASS였다. 이력과 결과는 [경우의 수](../testing/g04-unfinished-session-cases.md) §19에 원 실패와 구분해 기록한다.

FIX-R23·R24는 기존 시험 파일에 새 행 U23 6개와 U24 9개를 더했다. 결정 R26 8-4는 기존 formal 행의 손 기대를 바꿨고(D01·D02·D08·D10·D12와 공통 deadline 단언, D04 단언 추가, D01·D08 subtrace), 결정 R27은 I09·I10의 비교 기준 변경(`register_entry + 5.0`)을 수용했다. 상세는 위 'FIX-R23~R24' 절과 사례 문서 §19 'FIX-R23~R24와 비작성자 검토' 소절에 있다. FIX-R25는 `test_seal_mutex.py`·`test_deletion_history_races.py`를 경로 집합에 더하고, 그 시험 기대와 U23-V4b를 고쳤다. 결과는 위 'FIX-R25 결과와 비작성자 재확인' 절과 사례 문서 §19의 같은 이름 소절에 있다.

FIX-R15의 정확23 QA(tree `00665b74a1730fb762564b7a5bfff8226628ca0a`)는 정적3 PASS, 전체 31323 PASS/5 FAIL, coverage7 PASS(storage line95.71%·branch90.12%=1761/1954), offline wheel PASS였다. 5 FAIL(`test_device_policy_ui.py`의 G16-S-176..180)은 작성자 root가 BASE부터 있던 `senv` fixture의 감사 영수증 만료 결함으로 분류했다. fixture가 창 타이머를 멈춰 5초 주기 감사가 돌지 않으므로, S 구간이 영수증 시작 후 30초를 넘는 실행에서는 Job 전이 일부(claim, block_pending, 명시 계속)가 HISTORY_UNAVAILABLE로 거부된다. fail은 acknowledgement 경로라 거부되지 않는다(TEST-G16S-AUDIT-01 검토 AUD-R1-01에 따른 원 기록 정정). 의존 단위 TEST-G16S-AUDIT-01이 그 시험1파일과 사례 문서1파일을 고치며, 정책·Job 동작·입력·ID·분모는 바꾸지 않는다. 그 단위의 비작성자 검토는 pA R1 CHANGES_REQUESTED(S3 3, 문구) → R2 ACCEPTABLE(AUD-R1-01~03 CLOSED)이다. 첫 공개 후보 `0174143`에 대한 문서 검토 p8 R1(S3 2) 뒤 정정한 새 후보 `fb6c500`(parent `cf1e561`, 3파일)을 R2가 ACCEPTABLE로 판정했고, 그 commit이 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). U2 23과 그 단위 2파일을 합친 정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다. FIX-R16부터는 로컬 정확 tree QA 대신 root가 정확 tree gate의 원격 CI(core 3.11·3.13·optional, 전체 suite·coverage 단계 포함)를 돌렸다. 결과는 위 FIX-R16~R22 절의 gate 표에 있다.

U2P-PERF-01: 작성자 root는 FIX-R15 보고에서 이를 정확성 문제가 아닌 관찰로 분류했다. 모듈 단독 cProfile(S 180 case, 수정 시험)은 BASE 11.8초, U2 34.9초였다. 원 보고는 최대 항목을 `_library_db._DatabaseIdentity.read` 30,424회·누적16.3초로 적었다. p8 문서 검토가 같은 profile을 다시 집계해 보니 `read`(`_library_db.py:101`)는 30,424회·cum 16.00초, `check`(`:108`)는 30,415회·cum 16.32초로, 두 함수의 수치가 섞여 있었다(원 기록 정정은 root 몫). r7은 이를 **S2 OPEN 성능 회귀**로 판정했다. 확인은 "lane 진입마다"가 아니라 문장·fetch·커서 행마다 돌고, loan 없는 읽기 구간은 문장마다 새 R 연결을 빌린다. 그래서 `sessions_page`와 삭제 이력 감사의 비용이 세션 수에 선형으로 커진다. r7 측정은 다음과 같다(부하 상태의 측정이라 절대값보다 비율을 본다).
- `list_sessions`(1,000 세션): BASE 0.217초 → U2 2.93초
- 감사(20,000): 0.12초 → 8.9~9.2초
- 8,000 세션에서 생성자 직후 `list_sessions`: U2는 `DELETION_HISTORY_UNAVAILABLE`로 실패

root는 이를 S2로 수락하고 U2 공개 전에 고치기로 했다. DATABASE_REPLACED 탐지는 약화하지 않는다. 감사 행 순회는 `fetchall` 1회(P2)로, `sessions_page`의 행별 `_db_intent`는 페이지당 한 문장(P1)으로 바꾼다. 회귀는 시간 대신 호출 수 단언과 N 확장 probe로 본다. P3·P4·P5는 독립 안전 검토가 붙는 별도 단위로 미룬다. FIX-R16이 P1(`_db_intents`, 페이지당 한 문장)·P2(감사 `fetchall` 1회)를 적용했다. 작성자 측정은 N=8,000 생성자 직후 첫 목록 1.458초 성공(R15는 19.3초 뒤 거부), N=1,000 0.135초(R15 4.44초)였다. r8은 독립 측정 N=8,000 0.693초 성공(R15는 11.2초 뒤 거부)과 DATABASE_REPLACED 탐지 약화 없음을 확인하고 U2P-PERF-01을 CLOSED로 판정했다(root 판정 범위 P1·P2). 남은 읽기당 R 연결 비용은 r8이 U2P-R-12(S2)로 따로 열었다(위 'FIX-R16~R22' 절). 지원 규모에 따른 S1 상향 임계는 정해지지 않았다.

U2OBS17의 회귀 선택36 FAIL은 순수 BASE 동일 node/위치/E 문구 실패이며 공개 CI 순서 통과와 별도로 남긴다. 원인 해소·이번 U2 CI 통과를 주장하지 않는다. 별도 S3 후속 `TEST-CODEC-ORDER-S3`는 책임 root·기한 v1 release candidate 전으로 제안한 상태를 유지한다.

독립 판정은 r1 S2 원01/02 → r2 원01/02 CLOSED·새03 S2 → r3 원01~03 CLOSED·새04 S1 → r4 `e8a49128…` RECHECKED_ACCEPTABLE OPEN0/새04 CLOSED → r5 `5fbec379…` CHANGES_REQUESTED(원01~04 CLOSED 유지, FIX-R6~R9·AM2~AM4·R7-DEAD-01 독립 대조, 새05 S2: GS02 현재 후보 재현) → r6 `381ee677…` CHANGES_REQUESTED(05의 writer 중단 원인 정정 확인, REG01 상한·child·permit 확인, 새06 S2: GS02 tick 조회 거부) → r7 `92c082d4…` CHANGES_REQUESTED(06 CLOSED, 새07 S2·PERF-01 S2·08~10 S3) → r8 `2b84d217…` CHANGES_REQUESTED(07~10·PERF-01 CLOSED, 새 R-11·13·14 S3·R-12 S2) → r9 `d7f03b69…` CHANGES_REQUESTED(11·13·14 CLOSED, 새 15~17 S3) → r10 `7bed2446…` HOLD(15~17 CLOSED, MP8 동치 수용, 새 18 S3) → r11 `4822b05f…` HOLD(18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19~21 S3) → r12 `1889e999…` ACCEPTABLE(조건부) OPEN0(19~21 CLOSED, R-12 조건부 CLOSED) 순이다. FIX-R5 작성자 보고 `f706ed4e…`/seal `04a27072…`와 r4 판정을 근거로 root가 후보15를 인수했었다. 원 변이 r1 K7/MASKED2/정책1, r2 K3/정책1, r3 K3/MASKED2/INVALID1, r4 K4, r5 K6, r6 K4/MASKED1, r7 K4/SURVIVED1, r8 독립 M05 KILLED, r10 M-a·M-b·M-c KILLED, r11 M-A6 생존(동치 관찰)·M-P9·M-P10 생존(U2P-R-20), r12 M-P9·M-P10·M-T1·M-T1b·M-T1c KILLED는 각각 당시 source 결과이며 합산하지 않는다. r4는 정상 control4와 목표 assertion으로 4 KILLED를 확인했고 별도 harness INVALID1을 변이 INVALID로 세지 않았다. FIX-R5의 M01→D08 직접 검출을 독립 확인했지만 원 r3 P10 MASKED는 보존한다. r6의 M04(외부 register permit adapter 교체)는 내부 adapter가 먼저 정규화해 MASKED로 보존했다. r7의 M05(capture scope에서도 경합 재시도)는 선택 범위에서 SURVIVED다. 작성자 capture-default subtrace가 사적 `_reconcile_entry_target`을 직접 불러 그 분기를 지나지 않는다.

r7의 U2P-R-10(S3)은 시험 충분성 공백이다. M05 생존, R15 부분 경로 1·5·6a·7의 비판별(경로 1은 코드로 확인, 5·6a·7은 정적 추정), 경로 8 미도달(1934–1935), 경로 10의 복원 불완전이 그 내용이다. r7은 R14·R15 시험 적응이 엄격 oracle을 약화하지 않았음을 확인했다. root는 M05를 실제 `_sql_section` 경로로 죽이는 시험, 경로 1·5·6a·7이 목표 분기 제거 변이에서 실패하게 하거나 주장 철회, 경로 8 도달 또는 주장 철회, 경로 10 완전 복원을 요구했다. FIX-R16이 R16-T01·T05·T06a·T07·T08·T10과 R16-M05-A/B/C 행으로 이를 채웠고 r8이 U2P-R-10을 CLOSED로 판정했다. 문서 r6k를 포함한 공개 tree의 실장비·음성·모델·vault·전원 장애 검증은 NOT RUN이다. gate tree의 원격 CI는 위 FIX-R16~R22 절의 표(R23~R27 행 포함)에 있고, 공개 SHA `d11b5ae`의 같은 SHA CI(run 51485765182)는 성공했다(core3.11·core3.13 각 32,585 passed, optional-runtime success, 결정 R49).
