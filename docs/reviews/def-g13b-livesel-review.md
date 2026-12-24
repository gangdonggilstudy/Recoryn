# DEF-G13B-LIVESEL live 전사 결과의 scope 전환 따름 검토

이 문서는 비작성자 검토·확인 원문 세 개를 바이트 그대로 싣는다(세 원문 모두 LF). 앞의 둘, pB 구현 검토 R1(`build/def-g13b-livesel/impl/review-pb-r1/report.md`)과 pB 재확인 R2(`build/def-g13b-livesel/impl/review-pb-r2/report.md`)는 rcy-claude-pb가 직접 쓴 파일이다. root가 저장한 사본이 아니며 'root 저장 메모'도 없다. 셋째, 재정렬 비작성자 확인(`build/def-g13b-livesel/seq-check-root/report.md`)은 root가 저장한 사본이다. 하네스가 root 하위 확인자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 판정·hash·수치·관찰은 반환 본문 그대로이며 일부 서술은 요지만 옮겼다(원문 머리의 'root 저장 메모'). 실린 bytes는 판정 r2·r3·r4가 입력으로 적은 sha(`a1cb7fb8…`, `66c5a13e…`, `f3f85fc9…`)와 같다.

녹음 중 live 전사는 tick마다 그 시점의 설정으로 provisional job을 내고, 결과 draft의 checkpoint에 `stream_scope`(`config_key`·`language`·`origin_ns`, live에서 실제로 바뀌는 것은 `config_key`)를 남긴다. 녹음 중 로컬 모델 파일·장치·제공업체·원격 설정이 바뀌면 scope가 바뀌고, 새 scope 사슬에는 같은 scope의 base가 없다. 선택 CAS의 기존 분기는 자기가 잇는 base가 선택돼 있을 때만 그것을 대체하므로, 새 사슬의 draft는 녹음이 끝날 때까지 후보로만 쌓였고 패널 표는 바뀌기 전 draft에서 멈췄다. 원본과 모든 draft가 남아 손실은 없다. 그러나 실시간 화면이 조용히 멈추고, 정지 뒤 전체 정정 전사 전에 패널에서 내보내면 scope가 바뀐 시점까지만 담긴 draft가 나간다(메모 `build/def-g13b-livesel/memo.md` `a30ccbb4` §1·§2, `b4a340d` 판독). 판정 r1(`13e72d77`)은 이를 S3(오해, 손실 없음, 접근성 가중 기록)으로 보고 메모의 권고 B2 + A를 root 결정으로 채택했다. 녹음 중 확인 대화(C)와 녹음 중 설정 고정(E)은 채택하지 않았으므로 사용자 결정이 필요 없고, 제공업체 전환 때 이전 청크를 다시 보내는 지금의 동작(DEF-LIVE-RESEND)은 별도 관찰로 분리했다.

B2(`app/ai.py`): `AIService`는 세션별 RAM 기록 `_live_owned`(잠금 보호)를 둔다. provisional job의 완료 게시 직후 `_note_live_selection`이 `selection_state`를 읽고, 선택이 바로 그 revision이고 version이 접수 version v의 `v + 1`일 때만 `(revision, v + 1)`을 기록한다. provisional job이 기대값을 정할 때, 선택된 revision이 있고 그것이 자기가 잇는 base가 아니면 `_follows_live`가 그 선택을 본다. 기록이 (선택 id, 접수 version)과 같고, kind가 `draft`이며, `stream_scope`가 있고 이번 scope와 다를 때만 선택된 revision을 기대값으로 건다. 그 밖에는 예전처럼 맞을 수 없는 기대값이라 후보로 게시된다. 그래서 live job이 스스로 선택했고 그 뒤 선택이 바뀌지 않은, 편집되지 않은 live draft만 새 scope 사슬이 대체한다. 편집본, 전체 정정본, 사용자가 고른 revision(같은 revision을 떠났다 돌아온 경우와 나중에 고른 live 후보 포함)은 대체하지 않는다. 새 `AIService`(앱 재시작)는 기록이 없어 예전 규칙으로 닫힌다. 저장소 선택 CAS와 version 보호, base 찾기, 비 provisional 경로, 청크 계획·제공자 선택·동의·녹음 경로는 바뀌지 않는다. `ui/ai_bridge.py`와 `content/store.py`는 바꾸지 않는다(소유는 `AIService`가 안다, 봉인 §1).

A(`ui/content.py`): 버전 목록에서 live draft(checkpoint에 `stream_scope`가 있는 draft) 항목에만 scope 단서를 붙인다. producer가 있으면 `provider_id`와 (있을 때) `model_label`이고, 없으면 목록에서 그 scope가 처음 나온 순번의 `설정 n`이다. 같은 세션에서 화면이 활성을 따라가는 중에 표시가 다른 scope의 live draft로 바뀌면, 상태 문구 끝에 ' · 임시 전사 설정이 바뀌어 새 결과로 전환했습니다 · 이전 결과는 버전 목록에 보존합니다'를 붙인다. 같은 scope 갱신, 세션 전환, 과거 버전 열람 중에는 붙이지 않는다. 낭독(G12 kind `LIVE_SCOPE_SWITCHED`)은 그 kind가 `ui/a11y.py`의 `ANNOUNCEMENTS`에 있을 때만 나간다. 이 commit은 `a11y.py`를 바꾸지 않고 부모 표(14 항목)에도 그 kind가 없으므로 낭독 경로는 꺼진 채다(kind 결정 대기, 행 U-02b 없음).

새 시험은 서비스 `tests/integration/test_live_scope_follow.py`(L-00~04, S-01~07, R-01~04, P-01, F-01 = 18행 + 분모 행)와 화면 `tests/ui/test_live_scope_ui.py`(U-01, U-02a, U-03, U-04 = 4행 + 분모 행)다. 사례는 `docs/testing/g13-manual-model-cases.md` 끝에 §DEF-G13B-LIVESEL 절로 덧붙인다.

- 경우의 수 봉인: rcy-claude-p9가 코드보다 먼저 `build/def-g13b-livesel/impl/case-space.md`를 봉인했다(`a905f296…`, 2026-12-24T03:36:22Z, 코드 0줄, `case-space-seal.txt`). 추록 A-1~A-4(`71c5eef0`)는 시험 코드 전의 R-04 추가와 MV-3 재정의, BASE 관측 뒤의 S-03·F-01·U-04 BASE 예상 정정이고, U-02b는 kind 결정 전이라 두지 않았다. r2 추록 A-5(`a4c25dc1`)는 시험 변경 전에 S-06·S-07과 필수 변이 PB-V1을 더했다.
- 작성자 r1(rcy-claude-p9, root 배정 r192·r195): BASE는 `git archive d11b5ae` + GS-P09a 구현 후보 6파일 + GS-P09b r3 후보 8파일이다. 첫 서비스 LF 실행(`svc-cand-lf1`)은 R-04 하나가 실패했고 작성자는 시험 쪽을 고쳤다(r1 보고 §2). 그 뒤 서비스 16행 + 분모는 17/17(LF 4회·CRLF 1회), BASE 8 실패 / 9 통과(A-3)이고, 화면 4행 + 분모는 5/5(LF 2회·CRLF 1회), BASE 3 실패 / 2 통과(A-4)다. mypy 수정 뒤 새 두 파일은 22/22(LF·CRLF)다. 변이 MV-1~8은 모두 지정 행에서 죽었고 MV-9는 생존(봉인 §6대로 동치)이다. 관련 12모듈 318 passed(2회), ruff·format·mypy 통과다.
- 비작성자 검토 R1(pB, root 배정 r197): CHANGES_REQUESTED, OPEN S3 1이다. 검토자는 제품 규칙이 판정 r1과 맞다고 보았다. 그 근거로 따름 판정의 네 조건과 완료 게시 직후의 소유 기록, 앱이 `AIService`를 `ui/ai_bridge.py` `_service()`에서 한 번만 만들므로 기록은 재시작에서만 사라진다는 것, 안내는 자동 전환에서만 나온다는 것, 녹음 경로·원본·동의·전송 무영향, 경쟁 행의 결정성을 확인했다. 독립 실행기 재현은 후보 LF·CRLF 24/24(새 22행 + 검토 probe 2), BASE 11 실패 / 13 통과(A-3·A-4와 같음), 작성자 MV-2(7행)·MV-3(R-04) 일치다. PB-LS-01(S3, 시험 적정성)은 사용자가 직접 고른 live 후보가 뒤의 scope 전환에서 대체되지 않음을 지키는 행이 없다는 것이다. 기록 조건을 `True`로 바꾼 검토 변이 PB-V1이 새 22행을 모두 통과하고 검토 probe 2행에서만 죽었다. 관찰 O-1(이론상 창)·O-2(낭독 경로 미실행)·O-3(섞인 표기)·O-4(단일 worker 순서)는 차단이 아니다.
- 판정 r2(`c797cbc6`): PB-LS-01은 검토자 probe 둘을 바탕으로 한 행 둘과 필수 변이 PB-V1로 닫고, 추록을 시험 변경보다 먼저 쓴다. 작성은 p9 r2, 재확인은 pB가 가볍게 한다.
- r2(p9, root 배정 r199): S-06(같은 서비스에서 사용자가 고른 B 후보 `(b1, 4)`가 C job 뒤에도 그대로)과 S-07(재시작 뒤 사용자가 고른 B 후보 `(b1, 2)`가 그대로)을 더해 서비스 분모가 18이 됐다. 제품 bytes는 r1과 같다. 후보 24/24(LF 2회·CRLF 1회), BASE 11 실패 / 13 통과(S-06·S-07은 BASE에서 통과)이고, PB-V1은 S-06·S-07에서만 죽었으며(17 통과), MV-2는 9행, MV-3은 R-04에서 죽었다. ruff·format 통과이고, mypy와 12모듈 회귀는 제품 bytes가 같아 r1 결과를 둔다.
- 가벼운 재확인 R2(pB, root 알림 r199): ACCEPTABLE, OPEN S3 0, PB-LS-01 CLOSED다. S-06·S-07은 R1 probe와 같은 흐름이고, A-5는 파일 시각으로 시험 변경 전이며, 제품 bytes는 r1과 같다(직접 계산). 재현은 후보 LF·CRLF 24/24, BASE 11 실패 / 13 통과, PB-V1에서 S-06·S-07만 실패(17 통과)다. 새 관찰은 없고, R1의 O-1·O-3은 관찰로, O-2(G12 kind와 U-02b)는 root 결정 대기로 남는다.
- 판정 r3(`f5ecded2`): 구현 r2를 받았다. 공개는 GS-P09b(`app/ai.py`, `ui/ai_bridge.py`)와 GS-P09a(`ui/content.py`) 뒤이고, 재정렬 확인은 GS-P09b 공개 commit 위에서 한다. GS-P09a-FU 판정 r2(`f5c8dd40`)는 `ui/content.py`의 공개 순서를 GS-P09a-FU 먼저, 그 위에 LIVESEL 재정렬로 정했다.
- 재정렬 준비(p9, root 알림 r210): `git merge-file -p`로 base `7795855` `ui/content.py`(`9311aae1`), ours GS-P09a-FU r2(`6434199a`), theirs LIVESEL r2(`2cfa5a61`)를 병합해 충돌 0, 병합본 `0333c61b`를 얻었다. ours·theirs를 바꿔도 같고, 두 쪽 hunk(7·4)를 base에 다시 적용하면 병합본과 같으며, 겹치는 편집은 0이다(`merge-proof.json`). 두 알림은 kind가 달라(`LIVE_SCOPE_SWITCHED` / `NEW_MACHINE_RESULT`) 서로 가리지 않고, 병합 tree에서도 LIVESEL 낭독은 꺼진 채다. `content.py`를 건드리는 변이 12개(FU 9, LIVESEL 3)의 편집 원문이 병합본에 각각 한 번 있음은 정적으로만 확인했다(`anchors.json`). `app/ai.py`는 GS-P09b r3 bytes(`71b23731`) 위다. `git archive c8b9833` + 7파일 overlay에서 두 단위 행은 35/35(LF·CRLF, 모듈별 19·5·11), 관련 8모듈은 1,341 passed, ruff·format·mypy는 통과였다. LIVESEL 밖 발견(gs-p09a 사례 문서에서 FU 절과 GS-P09b 절의 자리 충돌)은 FU 공개 생성기가 GS-P09b 절 뒤 순수 덧붙임으로 정했고, LIVESEL은 그 문서를 건드리지 않는다.
- 재정렬 비작성자 확인(root 하위 확인자, root 저장 사본): ACCEPTABLE, OPEN S0~S3 0이다. 독립 병합이 `0333c61b`를 재현했고 대칭이다. 별도 도구로 base→ours 7 hunk +28/−2, base→theirs 4 hunk +58/−0, 겹침 0, 재적용 결과 bytes 같음, 가장 가까운 두 hunk 간격 base 18줄을 확인했다. FU 생성기가 요구하는 8개 문구는 병합본에 각각 한 번 있다. `app/ai.py`는 `71b23731` 위 +43/−1이고 지운 한 줄은 LIVESEL 자신의 편집이라 GS-P09b 변경 손실은 0이며, hunk 본문과 머리 5개가 `impl/ai.diff`와 같다. g13 문서는 `dda4766e` 뒤 4,594 bytes·59줄의 순수 덧붙임이다. 실행은 `c8b9833` archive(LF·CRLF) + 7파일에서 두 단위 행 35/35(LF·CRLF), 관련 8모듈 1,341 passed(LF·CRLF), 추가로 `ai.py` 쪽 6모듈 229 passed(LF)였고, tree 밖 모듈 적재는 0이었다. 정적 검사는 p9 기록을 판독만 했고 변이는 돌리지 않았다.
- 판정 r4(`cfd1a800`): 재정렬을 받았다(병합 `ui/content.py` `0333c61b`, `app/ai.py` LIVESEL r2 `47fa7d85`를 `71b23731` 위에, g13 사례 문서 순수 덧붙임). GS-P09a-FU 뒤에 공개한다. 공개 메모는 O-5(생성기가 다시 자른 GS-P09a-FU commit에서 `content.py`·`a11y.py`·`ai.py`·`ai_bridge.py` blob을 다시 대조)와 O-4(아래)다.
- 공개 순서: 판정 r4와 확인 O-5는 재절단 계획(`decision-ci-flake-r3` `99edff3c`: G-P08b r4·STG-FU·종결·GS-P09a-FU를 다시 쌓음) 아래에서 '다시 자른 GS-P09a-FU commit'을 말한다. 그 뒤 stack 판정 r1(`dfed43a2`)이 그 계획을 대체했다. 검토된 후보는 bytes를 그대로 두고 다시 자르지 않으며, 순서는 `7795855 -> 0c79d80 -> 46ce863 -> c8b9833 -> 9793644 -> bb1192a -> d1b0ffa -> G-P08b r4 -> CI-TIMING-04b r5 -> CI-TIMING-05-FIX -> TEST-QT-LIFETIME-01 r2 -> DEF-G13B-LIVESEL -> DEF-FINALIZE-RECEIPT (re-sequenced on the r4 library.py) -> DEF-G15-R3 -> DEF-G15-R1`다. 그 뒤 GS-P09a-FU `d1b0ffa`는 검토 문서 문구 정정만을 위해 `97a584f`로 다시 잘렸고(부모 `bb1192a`, 두 tree의 차이는 `docs/reviews/gs-p09a-fu-review.md`뿐), G-P08b r4는 그 위에 `28fd955`로 다시 만들어졌다(문서 판정 r1 `7325899d`). 이 commit은 순서의 DEF-G13B-LIVESEL 자리, 곧 TEST-QT-LIFETIME-01 r2 뒤, DEF-FINALIZE-RECEIPT 앞에 온다(부모까지의 실제 commit은 아래 부모 대조). 이 생성기는 O-5의 대조를 지금의 GS-P09a-FU commit `97a584f`에 대해 했다. 부모의 `ui/content.py`·`ui/a11y.py`·`app/ai.py`·`ui/ai_bridge.py`·`content/store.py` blob이 `97a584f`의 blob과 같다.
- 사례 문서 상태 줄(확인 O-4, 판정 r4): 이 commit이 덧붙이는 g13 §DEF-G13B-LIVESEL 절의 상태 줄은 작성 시점 그대로 '상태: **WIP 구현(작성자 게이트 진행 중)**.'이다. 같은 절의 '3. 남은 것'도 비작성자 검토와 'GS-P09a·GS-P09b 공개 뒤 BASE 재정렬과 정확 tree CI'를 남은 일로 적는다. 사례 문서는 덧붙이기만 하는 기록이므로(g13 사례 문서 §G-P13b-d의 'append-only 관례', stack 판정 r1의 docs 규칙) 작성자 bytes를 고치지 않았다. 같은 문서의 앞 절들도 상태 줄이 작성 시점 값으로 남아 있다(머리 'C00 계약 승인 대기', §구현 결과 '독립 검토·C00 통합 대기', §FIX1 '같은 검토자의 재확인 대기'). 공개 시점의 상태는 이 문서가 기록한다. 비작성자 검토 R1·R2와 GS-P09a-FU 위 재정렬·그 확인은 끝났고, 정확 tree 실행은 이 commit의 CI가 처음이며, G12 kind와 U-02b는 결정 대기다.
- 부모 대조: 부모 `5a18f79`의 `ui/content.py`는 GS-P09a-FU r2 bytes(`6434199a…`, blob `14b429e061`), `ui/a11y.py`는 FU r2 bytes(`6714217f…`, `ANNOUNCEMENTS` 14 항목, `LIVE_SCOPE_SWITCHED` 없음), `app/ai.py`는 GS-P09b r3 bytes(`71b23731…`), `ui/ai_bridge.py`는 `f2400ad0…`, `content/store.py`는 `044d0071…`이고, 다섯 blob 모두 `97a584f`의 blob과 같다. g13 사례 문서는 `dda4766e…`로 `7795855`의 blob과 같다. 새 시험 두 파일과 이 검토 문서는 부모에 없다. `97a584f` 뒤 부모까지의 commit 4개(`28fd955`, `4bac3b4`, `600d831`, `5a18f79`)는 17경로를 바꿨고, 이 commit의 파일과 `ui/a11y.py`·`ui/ai_bridge.py`·`content/store.py`는 그 안에 없다.
- 병합 재확인(이 생성기): `git merge-file -p`로 base `7795855:src/recoryn/ui/content.py`, ours 부모 `ui/content.py`, theirs LIVESEL r2 `content.py`를 다시 병합했다. 충돌 0이고 결과는 `seq/candidate`의 `0333c61b…`와 bytes가 같으며, ours·theirs를 바꿔도 같다. 부모 대비 차이는 LIVESEL이 `7795855` 판에 더한 줄과 같은 58줄이고(hunk 4, 지운 줄 0), `app/ai.py`는 부모 대비 +43/−1(hunk 5)이며 작성자 `impl/ai.diff`가 부모 blob에 그대로 적용된다. 사례 문서는 부모 bytes 뒤에 덧붙이기만 한다(+59줄, 지운 줄 0).
- 줄 수: 작성자 r1 보고 §1은 `app/ai.py`를 +40/−1, `ui/content.py`를 +52로 적었지만, 그 diff 파일(`impl/ai.diff`, `impl/content.diff`)의 실제 줄은 +43/−1, +58/−0이다. 재정렬 보고와 root 확인의 +43/−1, +58/−0이 맞다. 이 문서의 수는 생성기가 센 것이다.
- 실행 범위: 위 실행은 모두 이 commit과 다른 tree 위였다. 작성자 r1·r2와 pB R1·R2는 `d11b5ae` + GS-P09a 후보 + GS-P09b r3 후보 BASE, 재정렬과 root 확인은 `c8b9833` + 7파일 overlay였다. 부모 위의 이 정확 tree는 아무도 돌리지 않았으므로 이 commit의 CI가 처음이다. 재정렬 뒤 변이는 다시 돌리지 않았고(anchor 정적 확인만), `ai.py` 쪽 6모듈은 LF만 돌았으며, `tests/ui` 전체 같은 넓은 회귀와 coverage는 로컬에서 돌리지 않았다(L35).
- 미검증: 실제 GUI 화면, 화면 낭독기(이 commit에서 낭독 경로는 꺼져 있다), 실제 모델과 실제 음성(시험은 가짜 제공자이고 모델 다운로드와 유료 호출은 0), Windows 실장비 검증(실제 녹음 장치와 실제 STT 결과).
- 남은 일과 관찰: G12 낭독 kind `LIVE_SCOPE_SWITCHED`는 root 결정 대기다. 더하면 U-02b 행과 변이를 두고, GS-P09a-FU의 GS09AFU-08 손 표(14 항목)와 G12 속성 분모도 함께 고친다(재정렬 보고 §5). DEF-LIVE-RESEND는 판정 r1이 분리한 별도 관찰이다. pB R1의 O-1(게시 commit과 기록 읽기 사이의 이론상 창, 사람 조작으로는 닿지 않음)과 O-3(producer가 있는 scope와 없는 scope가 섞인 표기)은 추록 A-5.5대로 관찰로 남는다. 따름 판정이 앞 job의 소유 기록 뒤에 돈다는 것은 worker가 하나라는 판독에 기대고, worker가 늘면 따르지 않는 쪽(예전 규칙)으로 닫힌다(작성자 관찰, pB R1 O-4). root 확인의 O-1(`ai.py` diff hunk 머리도 같음)·O-2(gs-p09a 문서 FU 절 자리는 LIVESEL과 무관)·O-3(p9 실행 때 commit 여유 4.4~4.7 GB, 6 GB 이상 재실행 결과 같음)은 원문 그대로다.
- 검토자와 작성자: 실린 검토자 pB와 root 하위 확인자는 이 단위 작성자 p9가 아니다. 병합본은 FU 작성자 pB가 아니라 root 하위 확인자가 확인했다. 모두 Claude이므로 D06 예외다.

- 비작성자 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/def-g13b-livesel/impl/review-pb-r1/report.md` SHA256 `a1cb7fb8fbf2fee9f40a3063fef52910bbfa704aca1c85803c0a4f235e20930c`.
- 가벼운 재확인 R2(같은 검토자, r2 대상, ACCEPTABLE S3 0): `build/def-g13b-livesel/impl/review-pb-r2/report.md` SHA256 `66c5a13ec7123904041a2242460d44cbf77f2739c55e9dec14380a94395aa254`.
- 재정렬 비작성자 확인(root 하위 확인자, 재정렬 대상, ACCEPTABLE, root 저장 사본): `build/def-g13b-livesel/seq-check-root/report.md` SHA256 `f3f85fc968f2af859bf67968773ccbdf4fe6bb7f7cd886b4b473e95197131e99`.
- 작성자 증거와 판정: `build/def-g13b-livesel/memo.md` `a30ccbb441e2878c4e2e11f843b11ae98c73df659ebbab43fb14c5f1447ca613`, `build/def-g13b-livesel/decision-r1.json` `13e72d77b1973917a6beafb08e66b03a8018244a165590fb25855140e44d4e64`, `build/def-g13b-livesel/impl/case-space.md` `a905f296d1d26d09e08f998119e02c0e7af43c4383d7b3183223960d1ffb08e1`, `build/def-g13b-livesel/impl/case-space-seal.txt` `f9ec299da8425ec71cf0d43972fc2562cad35a97f6d9fe4b1ede00abed22fa2d`, `build/def-g13b-livesel/impl/case-space-addenda.md` `71c5eef02f3299ee275774bd603a48a74f2c237f85601a07d9be368e06f52417`, `build/def-g13b-livesel/impl/report.md` `81da85e9d66ea1a0cf586e1bb74fb41009dd6fc46f553d1a2742f0a89376fae9`, `build/def-g13b-livesel/impl/ai.diff` `6c99934b9276ef73173d9a0878da2725e9093fd97cd157bd82c4bb10864afe6b`, `build/def-g13b-livesel/impl/content.diff` `9184cb3f900bed213dc63c6a0a9929969eeed90483747c959178d398573c0014`, `build/def-g13b-livesel/decision-r2.json` `c797cbc6c1f3b77ed66d5efc5133afa5092b5e389efcb5d497e673ecf52659b7`, `build/def-g13b-livesel/impl/r2/case-space-addendum-a5.md` `a4c25dc1493e17b03e9f1299ea7cc61c9e93723995f9ff5c73cf9aadc4f9fbd7`, `build/def-g13b-livesel/impl/r2/report.md` `88b37d8b4075497f85ba32c31e5b12355295d42f8b1d86992c2eedff567ab245`, `build/def-g13b-livesel/impl/r2/r1-to-r2-test.diff` `fe2cce6a6c41723d043b3bc7caeb4c02807e30d8b4e0dc163628816fd91f7f4d`, `build/def-g13b-livesel/impl/r2/r1-to-r2-doc.diff` `60c7fe4038681be6a50dc0a78292cf854b71abf55eeced24fee294429acd3af7`, `build/def-g13b-livesel/decision-r3.json` `f5ecded28c996d0d6253461fd0c5fc98ebc83bfa290186b751f1cb74d40b6158`, `build/gs-p09a-fu/decisions-r2.json` `f5c8dd40e89d1b2f0d16ef1a9a42cdfdc8d0e5405a77ec0eb664ea1ac6a715c3`, `build/def-g13b-livesel/seq/report.md` `181810aa564d9130755d2f79ec47b36ccc65bd75ecaf300346a0a80b0db4a0df`, `build/def-g13b-livesel/seq/inputs.json` `d7b7fb33bd82b4b3e8f32e15e89eb5ea571a73578d9f4ef0d25da1c61d9f9f75`, `build/def-g13b-livesel/seq/merge-proof.json` `1d4084dd4711d8e4cffdaa03d02767d6474ae2f0672de079f1e3984232f638f9`, `build/def-g13b-livesel/seq/anchors.json` `53edab9db24df28776d0c89766531e740358f9bbd96036c9d9f6c39309e8cd79`, `build/def-g13b-livesel/seq/spec-seq-livesel.json` `11a3a782c4180d6101451ff49a7f0844cc9ebd4f39860cff28bde2a066276f76`, `build/def-g13b-livesel/decision-r4.json` `cfd1a800729dd9ff879df49cef70af47b83753d6521a75081205ee6e6f83844e`, `build/orchestrator-resource/decision-ci-flake-r3.json` `99edff3c8d9848135dc9fad7cbfa9616154b1a6acff7da3e1ff7a2dad7da51ac`, `build/orchestrator-resource/decision-stack-r1.json` `dfed43a27b7234a4d1d080ccc4875b88afec5cd398529643ae0e0615a08aabba`, `build/orchestrator-resource/decision-docs-r1.json` `7325899dc5dfc3216de310f69fb1dacf019716f9dc631097942e87eaeec45518`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/content.py `0333c61be6f875c13f246278066a5fe598f12421e090c9df05844c6c51df8cc5`
  - src/recoryn/app/ai.py `47fa7d85e2dfdc58d854ff81848c133c5211315c18e61b4a8cffdbd65cc9b145`
  - tests/integration/test_live_scope_follow.py `4e96596508304a2cb512d5ba805bda4ddf81aae890e03a49de12a31eca4ba884`
  - tests/ui/test_live_scope_ui.py `aef62f285687877d52f75db574e369163199644be22e01520340ff278b213298`
  - docs/testing/g13-manual-model-cases.md `56de9022be6328061ecf8f7e1a11a331f3c4e0ec5b85e8d51e6124482a47fd04`

## 비작성자 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED — DEF-G13B-LIVESEL 구현 비작성자 검토 R1(rcy-claude-pb, GS-P09 계약 작성자, root 배정 r197) / OPEN S0 0 · S1 0 · S2 0 · S3 1.
- **맞는 것:**
  - 제품 규칙은 판정 r1(B2 + A)과 맞다.
    - live가 스스로 선택했고 그 뒤 선택 version이 그대로인 draft만 다른 scope 사슬이 따른다.
    - 편집본·전체 정정본·사용자가 고른 revision은 대체하지 않는다.
    - 재시작(새 `AIService`)하면 따르지 않는 쪽으로 닫힌다. 앱은 `AIService`를 한 번만 만드므로 녹음 중 설정이 바뀌어도 기록이 유지된다.
    - 안내는 자동 전환 때만 한 번 뜬다(수동 선택에는 뜨지 않음). 버전 목록 표기는 봉인 형식대로다.
    - 녹음 경로·원본·동의·전송은 바뀌지 않는다.
  - 새 22행은 후보 LF·CRLF 22/22다. BASE 분포는 추록 A-3·A-4와 같다. 작성자 변이 MV-2·MV-3 재실행 결과도 주장과 같다.
- **고칠 것 하나(PB-LS-01, 시험):** "사용자가 직접 고른 live **후보**는 뒤의 scope 전환에서 대체되지 않는다"를 지키는 행이 없다.
  - 검토 변이 PB-V1(게시마다 소유로 기록)이 새 22행을 모두 통과한다.
  - 검토 probe 2행은 후보·BASE에서 통과하고 PB-V1에서만 실패한다.
  - 제품 결함은 아니다. 행 둘과 변이 하나를 더하면 된다.
- 검토자 판정이며 최종 승인 아님

# DEF-G13B-LIVESEL 구현 검토 R1(pB)

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r197. 작성 p9 |
| 근거 | 판정 `decision-r1.json` `13e72d77`(B2 + A, S3), 메모 `memo.md` `a30ccbb4` |
| 대상 | `impl/report.md` `81da85e9`, 봉인 `case-space.md` `a905f296`(03:36:22Z, 코드 0줄), 추록 `71c5eef0`(A-1~A-4), `ai.diff` `6c99934b`, `content.diff` `9184cb3f` |
| 후보 | `ai.py` `47fa7d85`, `content.py` `2cfa5a61`, 서비스 시험 `d9ce4c91`, 화면 시험 `aef62f28`, 사례 문서 `2966634d` |
| BASE | `git archive d11b5ae` + GS-P09a 구현 후보 6 + GS-P09b r3 후보 8(겹치면 P09b). 작성자 봉인과 같은 sha256 접두로 확인 |
| 실행기 | 내가 따로 썼다: `review-pb-r1/tools/run.py` `e541c258`. overlay 접두·변이 exact-once·L34·import 출처 단언, `-B`, tree는 실행 뒤 삭제 |

## 1. 지정 항목

| 항목 | 판단 | 근거 |
|---|---|---|
| live가 스스로 고르고 그 뒤 version이 그대로인 편집 안 된 draft만 새 scope 사슬을 따르는가 | **성립** | 따름 판정 `_follows_live`(task 안 :579)의 조건은 넷이다.<br>(1) `_live_owned[session] == (선택 id, 접수 version)`: 접수 version은 :451에서 잡고, 게시 CAS도 같은 값을 쓴다.<br>(2) kind `draft`<br>(3) checkpoint에 `stream_scope`가 있다.<br>(4) 그 scope가 이번 scope와 다르다.<br>소유 기록은 완료 게시 직후 `selection_state`가 `(rev, v+1)`일 때만 쓴다.<br>같은 scope는 기존 base 분기가 먼저 처리한다. 재현: L-01~04 |
| 편집본·전체 정정본·사용자가 고른 revision은 대체하지 않는가 | **제품은 성립. 시험은 PB-LS-01** | 편집: 접수의 `kind == "edited"` → uuid(기존). 편집은 선택 version도 바꾼다(S-02·R-02).<br>사용자 선택: version 증가로 소유 기록과 어긋난다(S-01·S-03·S-04·R-01).<br>정정본: kind `corrected`라 조건 (2)에서 빠지고, 정지 뒤에만 생긴다(F-01).<br>다만 **사용자가 고른 후보**를 지키는 기록 조건(`transcript_id == revision_id`)은 행으로 고정되지 않았다(§2) |
| 재시작 뒤 출처가 사라지면 따르지 않는 쪽으로 닫히는가 | **성립** | 기록은 인스턴스 RAM이다(MV-5가 L-00·S-05에서 잡힘).<br>앱에서 `AIService`는 `ui/ai_bridge.py` `_service()` 한 곳에서 한 번만 만들어진다(`self.service is None`일 때). 다시 만드는 경로가 없음을 grep으로 확인했다. 그래서 녹음 중 설정 변경에도 기록이 유지되고, 사라지는 것은 재시작 때뿐이다.<br>`selection_state` 읽기가 실패하면 기록하지 않는다(보수) |
| 전환 안내 1회와 버전 목록 표기 | **성립** | `switched`의 조건: 같은 세션, `following_active`, 직전 표시 ≠ 새 표시, 둘 다 live draft, scope 다름.<br>사용자가 "이 버전 선택"으로 고를 때는 이미 그 버전을 보는 중(`following_active` 거짓)이라 안내가 뜨지 않는다(`select_version` → `load` 판독). 같은 scope 갱신에는 scope가 같아 뜨지 않는다(U-03).<br>그래서 안내는 B2 자동 전환에서만 나온다.<br>표기 `{kind} · {id10} · {단서}[ · 선택됨]`: producer가 있으면 `provider_id model_label`, 없으면 `설정 n`(U-01). live가 아닌 revision은 `_live_scope`가 None이라 단서가 없다.<br>낭독은 G12 kind 결정 대기라 실행 경로가 없다(작성자 기재 그대로) |
| 녹음 경로·원본·동의·전송 무영향 | **성립** | 제품 diff는 `app/ai.py`의 기대값 분기·기록, `ui/content.py`의 표기·문구뿐이다.<br>청크 계획(`fresh`), 제공자 선택, 동의 경로, `recording.py`는 바뀌지 않았다.<br>행마다 원본 PCM hash와 revision 수를 단언하고, 제공자 호출 수를 손 literal로 본다(L-01 `(1, 2)`, L-04 `3` 등). DEF-LIVE-RESEND는 판정대로 분리됐다 |
| 경쟁 행의 결정성 | **성립** | R-01·R-02: `gated` 제공자의 `entered`/`release` 사건으로 "판정 뒤·게시 전"에 선택·편집을 넣는다. 판정은 제공자 호출 전에 끝나므로 순서가 고정된다.<br>R-04: `publish_transcript` 감싸기 seam이다.<br>`settled()`는 worker task가 반환할 때까지 기다린다(5 s 기한).<br>후보 LF·CRLF에서 모두 통과했다(작성자 LF 5회·CRLF 포함) |
| 변이 | **작성자 9개는 주장대로. 검토 변이 1개 생존(PB-LS-01)** | 재실행: MV-2 → 7행(L-00·S-01·S-03·S-04·S-05·R-01·R-04), MV-3 → R-04. 작성자 기재와 같다.<br>MV-9 동치 판단(소유 기록이 live draft만 담음)에 동의한다 |

## 2. 발견

### PB-LS-01 (S3, 시험 적정성) — 사용자가 고른 live 후보를 지키는 기록 조건이 시험되지 않는다

- **사실:**
  - `_note_live_selection`은 게시 직후 상태가 `(rev, v+1)`일 때만 소유로 기록한다. 이 가운데 `transcript_id == revision_id`는 **후보로 게시된 revision**(live가 선택하지 않은 결과)을 소유로 남기지 않게 하는 조건이다.
  - 이 조건이 없으면 문제가 생기는 흐름이 있다.
    1. 사용자가 그 후보를 나중에 한 번 직접 고른다(version `v+1`).
    2. 그 뒤 설정이 바뀐다.
    3. 다음 scope job이 사용자의 선택을 대체한다.
  - 판정 r1의 "사용자가 고른 revision은 절대 대체하지 않는다"가 걸린 자리다.
  - 실제로 생길 수 있는 흐름이다. 예를 들어 옛 결과로 돌아간 사용자가 새 설정의 최신 후보를 고른 뒤, 설정을 다시 바꾸는 경우다. 재시작 뒤 새 후보를 고른 경우(S-05 모양)도 같다.
  - R-04는 "선택하며 게시된 직후 옮겼다 되돌림(+2)"만 본다. 이 경우는 따름 판정의 version 비교가 이미 막으므로, 기록 조건 자체를 지키지 않는다(추록 A-2와 같은 이유).
- **재현(이 PC, `review-pb-r1/runs/`):**

  | 실행 | 결과 |
  |---|---|
  | `mut-PB-V1`: 기록 조건을 `if True`로 바꿈, 변이 `a29ac832` | 새 22행 **22 passed**(생존). 검토 probe 2행만 실패 |
  | `cand-lf` / `cand-crlf`(probe 포함) | 24 passed / 24 passed |
  | `base-lf`(probe 포함) | 11 failed / 13 passed. 실패는 서비스 8·화면 3으로 A-3·A-4와 같다. probe 2행은 BASE에서 통과한다(BASE는 따르지 않음) |

  - probe `tools/test_pb_probe_livesel.py` `07c598b7`(scratch tree에만 넣음)의 두 행:
    - **PB-S06:** A 두 번 → 사용자가 A 이전 draft 선택 → B 후보 → 사용자가 B 후보 선택(`(b1, 4)`) → C job → 선택이 `(b1, 4)` 그대로여야 한다.
    - **PB-S06b:** 재시작 → B 후보 → 사용자 선택 `(b1, 2)` → C job → 그대로여야 한다.
- **고칠 것:**
  - 추록 A-5를 시험 코드 전에 쓰고, 서비스 시험에 위 두 행(또는 같은 뜻의 행)과 분모(16 → 18)를 더한다.
  - 변이 목록에 PB-V1(기록 조건 제거)을 넣어 그 행에서 죽는지 확인한다.
  - 제품 bytes는 바꿀 필요가 없다.

## 3. 관찰(차단 아님)

- **O-1 — 이론상 창(행 불필요).** 기록은 "게시가 선택했는가"를 사후 상태로 추정한다(저장소 게시는 revision id만 돌려준다). 그래서 "후보 게시 commit과 기록 읽기 사이에 사용자가 바로 그 새 revision을 한 번 고르는" 창이 이론상 있다. 하지만 막혀 있다고 본다.
  - 새 revision은 그 commit 뒤의 load에서야 목록에 나타난다.
  - 기록 읽기는 같은 worker에서 곧바로 이어진다.
  - 앱 안에 그 revision을 자동으로 고르는 경로가 없다.
  - 그래서 사람 조작으로는 닿지 않는다. 바꿀 필요는 없다. 저장소가 "이번 게시가 선택했는지"를 돌려주게 되면 그때 기록 조건을 그것으로 바꾸면 된다.
- **O-2 — 낭독 경로는 아직 한 번도 돌지 않는다.** `LIVE_SCOPE_SWITCHED`가 G12 표에 없어서다. root가 kind를 더하면 U-02b와 변이를 함께 둔다. 이 표는 GS-P09a-FU(`NEW_MACHINE_RESULT`, 내 WIP)와 겹치므로 공개 때 병합 순서를 정해야 한다.
- **O-3 — 섞인 표기는 행이 없다.** producer가 있는 scope와 없는 scope가 섞인 목록 말이다. 순번 `설정 n`은 producer 유무와 관계없이 모든 live scope의 첫 등장 순서로 센다(봉인 §2.2 정의와 같다). 그래서 "openai x"와 "설정 2"가 함께 보일 수 있다. 정의대로이므로 차단은 아니다.
- **O-4 — 단일 worker 순서는 판독과 같다.** 따름 판정(task 시작)과 앞 job의 소유 기록(task 끝)이 같은 worker에서 차례로 돈다. 접수 version은 task 밖(:451)에서 잡지만, 그 사이 선택이 바뀌면 게시 CAS와 기록 비교가 모두 어긋나 따르지 않는 쪽으로 닫힌다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 실행은 6번이고 모두 L34 기준 이상이었다(RAM 12.9~13.1 GB, 커밋 8.0~8.2 GB). 가장 큰 실행은 24 node, 약 23 s다. L35 HEAVY는 0이다.
- 작성자의 넓은 회귀(12모듈 318)는 다시 돌리지 않았다(배정: 새 행만 가볍게).
- **쓰기:** `impl/review-pb-r1/`(보고서, checkpoint, `tools/` 실행기·probe·변이 3, `runs/` 6)와 scratchpad(끝나고 지움)뿐이다. 작성자 산출(`candidate/`, `runs/`, `tools/`)은 읽기만 했다.

## 가벼운 재확인 R2(같은 검토자, r2 대상, ACCEPTABLE S3 0) 원문

ACCEPTABLE — DEF-G13B-LIVESEL r2 재확인 R2(rcy-claude-pb, R1 검토자, root 알림 r199) / OPEN S0 0 · S1 0 · S2 0 · S3 0. PB-LS-01 CLOSED.
- **새 행:** S-06·S-07이 내 R1 probe(PB-S06·S06b)와 같은 흐름으로 들어갔다. 서비스 분모는 18이다.
- **추록 A-5:** 시험 변경 전에 썼다. 파일 시각은 A-5 13:33:03 KST, 시험 13:33:38이다.
- **제품 bytes:** r1과 같다(`ai.py`, `content.py`, 화면 시험).
- **독립 재현(제 실행기):**
  - 후보 LF·CRLF 24/24
  - BASE 11 failed / 13 passed. A-3·A-4와 같고, 새 두 행은 BASE에서 통과한다.
  - PB-V1에서는 **S-06·S-07만 실패**한다(17 통과).
- 검토자 판정이며 최종 승인 아님

# DEF-G13B-LIVESEL r2 재확인 R2(pB)

## 0. 입력

| 항목 | 내용 |
|---|---|
| 알림 | root r199. 판정 `decision-r2.json` `c797cbc6`(PB-LS-01: 행 둘, 필수 변이 PB-V1, 추록 먼저) |
| 대상 | `r2/report.md` `88b37d8b`, 추록 `r2/case-space-addendum-a5.md` `a4c25dc1`, `r1-to-r2-test.diff` `fe2cce6a`, `r1-to-r2-doc.diff` `60c7fe40` |
| r2 후보 | 서비스 시험 `4e965965`, 사례 문서 `56de9022`. `ai.py` `47fa7d85`·`content.py` `2cfa5a61`·화면 시험 `aef62f28`은 r1과 같다(직접 계산) |
| 실행기 | `review-pb-r2/tools/run.py` `8a4831a7`. R1 실행기에서 다섯 줄만 바꿨다: 출력 폴더, scratch 이름, 후보 폴더 `r2/candidate`, 서비스 시험 접두 `4e965965`, 머리말. BASE 조립과 단언은 R1과 같다 |
| 변이 | `PB-V1.json` `a29ac832`(R1과 같은 파일) |

## 1. 바뀐 것 대조

| 항목 | 결과 |
|---|---|
| 시험 diff | `test_s06_…`·`test_s07_…` 두 함수(+44줄)와 분모 단언 16 → 18(주석 "S 7")뿐이다. 다른 행은 바뀌지 않았다 |
| S-06 | 내 PB-S06과 같은 입력·기대 literal이다(`(a1, 3)` → B 후보 → `(b1, 4)` → C 뒤 `(b1, 4)`). "C head ≠ b1" 단언이 하나 더 있다 |
| S-07 | 내 PB-S06b와 같다(`(a1, 1)` → 새 서비스 B 후보 → `(b1, 2)` → C 뒤 `(b1, 2)`) |
| 추록 A-5 | 기제는 내 R1 §2와 같다: 기록 조건의 id 확인이 후보를 소유로 남기지 않게 한다. 두 행 모두 사용자 선택 뒤 version이 `v + 1`이라 PB-V1의 기록값과 맞아떨어진다.<br>BASE 예상(서비스 8F/11P, 화면 3F/2P)과 PB-V1 필수 표기도 있다.<br>시점은 시험 변경 전이다(파일 시각으로 확인한 범위) |
| 사례 문서 diff | §DEF-G13B-LIVESEL 안에서만 바뀌었다: 추록 범위 A-1~A-5, 서비스 행 표(S-01~07 = 18, 19/19, BASE 8F/11P), MV-2 검출 행에 S-06·S-07, PB-V1 행 |

## 2. 재현(이 PC, 한 번에 하나, 실행마다 L34: RAM 12.5~12.7 GB, 커밋 7.8~8.1 GB)

| 실행(`review-pb-r2/runs/`) | 결과 |
|---|---|
| `cand-lf` / `cand-crlf` | 24 passed / 24 passed(서비스 18 + 분모, 화면 4 + 분모) |
| `base-lf` | 11 failed / 13 passed. 실패는 L-01~04, S-03, R-03, P-01, F-01, U-01, U-02a, U-04로 A-3·A-4와 같다. S-06·S-07은 통과한다 |
| `mut-PB-V1`(서비스 시험) | **2 failed**(S-06, S-07) / 17 passed |

- 작성자가 다시 돌린 MV-2(9행)·MV-3(R-04)은 다시 돌리지 않았다. 새 두 행은 시험만 더한 것이고, MV-2·MV-3은 R1에서 내가 이미 재현했다.

## 3. 관찰

- 없음. R1의 O-1(이론상 창)·O-3(섞인 표기)은 A-5.5대로 관찰로 남는다.
- O-2(G12 kind `LIVE_SCOPE_SWITCHED`와 U-02b, GS-P09a-FU와 같은 표)는 root 결정 대기다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0, L35 HEAVY 0
- **쓰기:** `impl/review-pb-r2/`(보고서, checkpoint, `tools/` 실행기·변이, `runs/` 4)와 scratchpad(끝나고 지움)뿐이다. 작성자 `r2/` 산출은 읽기만 했다.

## 재정렬 비작성자 확인(root 하위 확인자, 재정렬 대상, ACCEPTABLE, root 저장 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 확인자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·hash·수치·관찰은 반환 본문 그대로이고 일부 서술은 요지만 옮겼다. 증거는 같은 폴더의 `work/`, `tools/`, `runs/`다. root 판정은 `build/def-g13b-livesel/decision-r4.json`이다.

# DEF-G13B-LIVESEL 재정렬 비작성자 확인(root 하위 확인자)

- 대상: `build/def-g13b-livesel/seq/report.md` `181810aa564d9130`(작성 rcy-claude-p9). D06 비작성자 확인이며 최종 승인이 아니다.

## 1. `ui/content.py` 독립 병합

- base `7795855` `9311aae16c74ebc6`, ours GS-P09a-FU r2 `6434199a32123d9c`, theirs LIVESEL r2 `2cfa5a614ad673c9`, 셋 모두 CR 0.
- `git merge-file -p` 충돌 0, 결과 `0333c61be6f875c13f246278066a5fe598f12421e090c9df05844c6c51df8cc5` = p9 `seq/candidate/…/content.py` = `seq/merge/merged.py`(cmp). ours·theirs를 바꿔도 같다.
- 변경 줄 보존(별도 도구 `tools/hunks.py` `f4facbc6`): base→ours 7 hunk +28/−2, base→theirs 4 hunk +58/−0, 겹침 0, 두 쪽 hunk 재적용 결과가 병합본과 bytes까지 같다. 가장 가까운 두 hunk 간격은 base 18줄.
- FU 생성기가 요구하는 8개 문구가 병합본에 각각 정확히 한 번, `_enter_session`의 `self._seen_machine = None`과 LIVESEL의 `LIVE_SCOPE_SWITCHED`가 남아 있다.

## 2. `app/ai.py`·`ui/ai_bridge.py`

- `app/ai.py`: `c8b9833` = GS-P09b r3 `71b23731` 위에 LIVESEL +43/−1. 지운 1줄(`return self.content.publish_transcript(`)은 LIVESEL 자신의 편집이고 GS-P09b diff에서는 문맥 줄이다. GS-P09b 변경 손실 0. hunk 본문과 머리 5개가 `impl/ai.diff`와 같다.
- `ui/ai_bridge.py`: `f2400ad0` 그대로, LIVESEL은 바꾸지 않는다. `content/store.py` `044d0071`.
- 봉인 BASE 나머지 8파일이 `c8b9833` blob과 cmp로 같다. `c8b9833..d1b0ffa`의 `src/` 차이는 `ui/a11y.py`·`ui/content.py`(FU r2 bytes)뿐이다. G-P08b r4 후보는 `tests/integration/test_append_fencing.py` 하나로 LIVESEL·FU 파일과 겹치지 않는다.

## 3. 사례 문서

- LIVESEL은 `docs/testing/g13-manual-model-cases.md`에 순수 덧붙임(`dda4766e` 뒤 4,594 bytes, 59줄, CR 0)을 한다. gs-p09a 문서는 건드리지 않아 FU 절과 합칠 일이 없다. FU 공개판 문서 `129dca0f`(= `d1b0ffa` blob)는 그대로 둔다.
- p9 §4의 충돌(96/178/228행)은 재현되며, FU 공개 생성기가 "GS-P09b 절 뒤 순수 덧붙임"으로 정했다.

## 4. 실행(`runs/`, `tools/run.py` `e48d83e4`, `tools/_wrap.py` `2b1ae842`)

| 실행 | 대상 | 결과 | 시작 RAM / commit | 시간 |
| --- | --- | --- | --- | --- |
| `rows-lf` | LIVESEL 19 + 5, FU 11 | 35 passed | 11.91 / 6.31 GB | 20.2 s |
| `rows-crlf` | 같음 | 35 passed | 11.40 / 6.61 GB | 20.7 s |
| `rel-lf` | p9 관련 8모듈 | 1,341 passed | 11.25 / 6.40 GB | 83.3 s |
| `rel-crlf` | 같음 | 1,341 passed | 11.11 / 6.37 GB | 84.8 s |
| `ai-lf`(추가) | ai.py 쪽 6모듈 | 229 passed | 11.08 / 6.13 GB | 64.7 s |

- `c8b9833` archive(LF·CRLF) 위에 7파일을 sha256·CR 단언으로 얹었다. `recoryn.__file__`이 tree 안이고 tree 밖 모듈 적재 0. `-W error::ResourceWarning`, 한 번에 한 프로세스. tree는 모두 지웠다. 처음 `rows-crlf`는 commit 5.70 GB로 HOLD 뒤 6.3 GB에서 다시 돌렸다.
- 정적 검사는 p9 `runs/st-*` 기록 판독만(ruff·format·mypy rc 0). 변이는 돌리지 않았다.

## 5. p9 hash·개수 대조

- 도구·산출 hash, §1 표 31칸, hunk 수·위치, 변이 anchor 12개, 실행 수치, `+43/−1`, 8,964 / 3,795 bytes, r1 회귀 318 passed가 모두 파일과 맞다.

## 6. 관찰(미결 지적 아님)

- O-1: `ai.py` diff의 hunk 머리도 같다(p9 서술보다 강한 결과).
- O-2: gs-p09a 문서의 FU 절은 root 결정으로 GS-P09b 절 뒤 순수 덧붙임이며 LIVESEL과 관계없다.
- O-3: p9 실행 때 commit은 4.4~4.7 GB로 6 GB 기준보다 낮았다. HEAVY는 아니었고 6 GB 이상에서 다시 돌린 결과가 같다.
- O-4: LIVESEL g13 절의 상태 줄이 작성 시점 "WIP"로 남아 있다(같은 문서의 다른 절과 같은 append-only 관행). 공개 검토 문서에 기록하면 된다.
- O-5: G-P08b r4 위로 다시 자른 FU commit에서 `content.py`·`a11y.py`·`ai.py`·`ai_bridge.py` blob을 다시 대조해야 한다.

## 7. 미검증

- 변이 실행, `ai-lf`의 CRLF 실행, 공개 commit 전체 CI와 `tests/ui` 전체 회귀, G-P08b r4 위로 다시 자른 stack의 정확 tree, 실제 GUI와 화면 낭독기.
