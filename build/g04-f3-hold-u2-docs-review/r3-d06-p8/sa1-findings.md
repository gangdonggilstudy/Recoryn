집계: MATCH 56(항목 묶음) / MISMATCH 2 / OVERSTATED 3 / UNSUPPORTED 1 / STALE_RISK 7 / 그 밖의 발견 8(§2 미설명 변경 5, 자리표시 1, 근거 표기 2) / 링크·경로 오류 0 · 심각도 후보 S2 1, S3 20

# SA1 발견 목록 초안: U2 문서 r3 boundary와 검토 머리말 사실 대조

- 작성: rcy-claude-p8(w5:p8)의 하위 에이전트 SA1. 발견 초안만 담았으며 최종 판정은 상위 세션이 한다.
- 대상
  - `build/g04-f3-hold-u2-docs/r3-d06/candidate/g04-management-commit-boundary.md`(29554 B, `work/fragments/boundary-u2.md`와 cmp 동일). 아래에서는 "B:줄"로 적는다.
  - `work/fragments/review-preface.md`(8159 B). 아래에서는 "P:줄"로 적는다.
  - `candidate/g04-f3-hold-review.md`:38의 결속 줄
- 비교 기준: `final/boundary-u2.md`(F-B:줄), `final/review-preface.md`(F-P:줄)
- 작성자의 자체 사실 대조(`factcheck/A.md`·`B.md`, `work/factcheck-fixes-*.json`)는 읽지 않았다.
- 시각 기준: 초안 조각의 mtime은 2026-12-22 23:24 KST(14:24Z)이고 후보는 23:27 KST(14:27Z)다. 그 뒤에 생긴 기록은 다음과 같다. 그래서 STALE_RISK 중 일부는 이미 실제로 어긋난다.
  - `recheck-r7.md`: 23:30 KST, 92c082d4…
  - `decision-r16-recheck-r7.json`: 14:44:49Z
  - `fix-r15/report.md` 갱신: 14:44:20Z
  - `test-g16s-audit-01/report.md` r2: 14:44:28Z
  - fleet 339행: 14:45:36Z

## 발견 표(MATCH 제외)

| ID | 위치(후보) | 원 기록 | 분류 | 심각도 후보 | 수정 제안 |
| --- | --- | --- | --- | --- | --- |
| SA1-01 | B:88 "capture 경로와 GS02 계약은 바꾸지 않았다." | 이 문장은 R12-ACK01의 조건이다(`decision-r12-ack01.json`:11 "GS02 contract stays", :12 "Capture paths unchanged."). 그런데 `recheck-r7.md`:16·:46~58의 U2P-R-07 S2를 보면 R15는 capture scope 안의 최상위 get_session·chunks에서 재조정을 건너뛴다. 그 결과 R11과 비교해 성공하던 조회가 거부로 바뀌었고, r7은 이것이 "Capture paths unchanged"와 어긋난다고 판정했다. root는 `decision-r16-recheck-r7.json`:10에서 ACCEPT하고 공개 전에 고치기로 했다(fleet 339행). | STALE_RISK(결정 조건을 구현 사실처럼 과거형 단정, 자리표시 없음) | S2 | "R12-ACK01은 capture 경로·GS02 계약 불변을 조건으로 두었다"로 바꾸고, 구현 충족 여부는 [r7 판정 대기]로 둔다. r7을 반영할 때는 "R15 구현은 capture scope 안 조회에서 이 조건을 어겼다(U2P-R-07 S2, FIX-R16 대상)"를 쓴다. |
| SA1-02 | B:130 "…정확성 결함으로 분류하지 않았다." | 이것은 작성자 root의 판단이다(`fix-r15/report.md`:83 "정확성 문제는 아니다"). 문장에 주어가 없어 문서나 독립 검토의 판정처럼 읽힌다. | OVERSTATED(작성자 판정의 주어 누락) | S3 | "작성자 root는 정확성 결함으로 분류하지 않았다"로 주체를 밝힌다. |
| SA1-03 | B:130 "관찰 U2P-PERF-01 … lane 진입마다 DB 동일성을 다시 확인하는 비용을 … 비작성자 검토와 PM이 판단할 항목이며, r7의 의견은 [r7 판정 대기]다." | 자리표시는 r7 의견 한 곳에만 있다. 그런데 r7과 R16은 다음을 모두 바꾼다. 원 기술은 `fix-r15/report.md`:83의 "lane 진입마다"다.<br>- 기제: r7은 확인이 "lane 진입마다"가 아니라 문장·fetch·커서 행마다 돈다고 정정했다(`recheck-r7.md`:117·:120 "작성자 보고의 'lane 진입마다'와 '약 2.5배'는 실제보다 작게 기술").<br>- 분류: r7은 S2 OPEN으로 두었다(`recheck-r7.md`:20·:113).<br>- 처리: root는 "ACCEPT as S2 to fix in U2 before publish"로 정했다(`decision-r16-recheck-r7.json`:14). | STALE_RISK | S3(채울 때 게이트 의미가 S2 수준으로 바뀜) | "관찰" 표기, 기제 문장, "PM이 판단할 항목"까지 자리표시 범위에 넣는다. 예: "분류·처리는 [r7 판정 대기]". |
| SA1-04 | B:128 "비작성자 검토(pA TEST-G16S-AUDIT-01-REVIEW-R1, 2026-12-22 배정)는 별도다." / P:19 "보고 첫 줄 REVIEW_READY(작성자 게이트). 비작성자 검토는 별도 배정(pA)이다." | `build/test-g16s-audit-01/review-pa-r1/report.md`:1은 **CHANGES_REQUESTED, S3 3건**이다. 파일 mtime은 23:15 KST로 **초안 작성보다 앞선다**. 현재 보고 첫 줄은 "REVIEW_READY r2 … pA 검토 R1(CHANGES_REQUESTED…) 정정 반영, 재확인 대기"다(`test-g16s-audit-01/report.md`:1). fleet 339행에 "AUDIT R1 S3x3 wording fixed by root, REVIEW-R2 배정"이 있다. | STALE_RISK(작성 시점에 이미 있던 결과가 빠짐) | S3 | "R1 CHANGES_REQUESTED(S3 3건, 문구만) → r2 정정, R2 재확인 대기"로 갱신하거나 자리표시를 둔다. |
| SA1-05 | B:128 "초기화 때 만든 30초 영수증이 만료되면 Job 전이가 HISTORY_UNAVAILABLE로 거부된다." | AUD-R1-01(`review-pa-r1/report.md`:89·:126): `fail`은 acknowledgement 경로라 거부되지 않는다. 정정본은 "Job 전이(claim, block_pending, 명시 계속) … fail은 거부되지 않는다"다(`test-g16s-audit-01/report.md`:7, `fix-r15/report.md`:63). | MISMATCH(범위 과일반화. 현재 원 기록과 다름) | S3 | "claim·block_pending·명시 계속이 거부된다(fail은 acknowledgement 경로라 진행)"로 고친다. |
| SA1-06 | P:18 "R15 63b7af5f…(root, 작성 시점 raw·PENDING)" / P:19 "`build/test-g16s-audit-01/report.md` cfaf44a9…(root 작성, 작성 시점 raw)" | 작성 시점 값은 맞다. assign-r1 pB 문구에 63b7af5f…가 있고, review-pa-r1 기준판이 cfaf44a9…다. 그러나 현재 raw SHA256은 바뀌었다.<br>- `fix-r15/report.md`: `bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9`(14:44:20Z)<br>- `test-g16s-audit-01/report.md`: `240390092b88fe8305d4d5ed1ae8b3bc21d8cb5724e95cd4d9b5e230235b515d`(14:44:28Z, r2)<br>(직접 재계산) | STALE_RISK(현재는 MISMATCH) | S3 | 공개 전에 다시 pin하거나 "작성 시점 raw"의 시각을 명시한다. |
| SA1-07 | B:3 "현재 작성 후보 FIX-R15", "작성은 … FIX-R14·R15가 root", "r7은 … pB가 맡는다" / P:3 "FIX-R14·R15가 root" / P:5 "r7은 … w5:pB가 맡는다" / P:34 "현재 후보 `fix-r15/candidate/` … 제품 판정과 root 인수는 [r7 판정 대기]다" | r7은 이미 나왔다(`recheck-r7.md`:1, CHANGES_REQUESTED S2 2/S3 3, U2P-R-06 CLOSED). root는 FIX-R16을 pA에, r8을 pB에 배정했다(`decision-r16-recheck-r7.json`:17, fleet 339행). P:34는 r7이 fix-r15를 인수 대상으로 판정한다는 전제 위에 서 있어서, 자리표시만 채워서는 문장이 성립하지 않는다. | STALE_RISK | S3 | 머리 문단에 "이 판 작성 시점(2026-12-22) 기준" 한정어를 넣는다. 현재 후보·작성자·검토 차수를 [r7 판정 대기]나 FIX-R16 대기로 묶고, P:34는 r7 반영 때 다시 쓴다고 명시한다. |
| SA1-08 | B:134 "원 변이 r1 … r4 K4, r5 K6, r6 K4/MASKED1은 각각 당시 source 결과이며" | 판정 계보에는 "→ r7 [r7 판정 대기]"가 있지만 변이 목록에는 r7 자리가 없다. r7의 변이 결과는 M01~M04 KILLED, M05 SURVIVED다(`recheck-r7.md`:165~173). | STALE_RISK(자리표시 누락) | S3 | 변이 목록에 "r7 [r7 판정 대기]"를 추가한다. |
| SA1-09 | B:54 "pB r5가 이 정정들을 독립 대조했다." | 앞 문장의 정정 목록은 memory, `_ensure_open`, 시계, busy_timeout, RAM health·오류 literal이다. r5 표(`recheck-r5.md`:19~25)가 명시적으로 대조한 것은 `:memory:` 수명과 시계·Job lock뿐이다(그 밖에 AM3P-01, names, 오류 채널(AM3-R01), AM2, R7-DEAD-01이 있다). busy_timeout(S11 `fix-r6-am3/prior-submission/report.md`:27)과 RAM health/literal 복원(같은 파일 :26)을 독립 대조한 기술은 없다. r5에서 busy_timeout을 검색해도 결과가 0건이다. | OVERSTATED(대조 범위 확대) | S3 | "pB r5가 memory 수명·시계·Job lock 정정을 독립 대조했다"로 범위를 좁힌다. |
| SA1-10 | B:118 "query-only proof도 fence와 부채를 정리하지 않는다." | 원 기록이 말하는 것은 fence뿐이다. `decision-r12-ack01.json`:7 "WITHOUT clearing the fence", `fix-r13/report.md`:9 "fence를 삭제하지 않고 drain ACK를 만들지 않는다". proof와 native 부채의 관계를 적은 원 기록은 찾지 못했다(R12·R13·R14 보고, r6·r7, 두 결정을 "부채/debt"로 검색). | UNSUPPORTED(부분, 낮은 확신) | S3 | "부채"를 빼거나 근거를 붙인다. |
| SA1-11 | B:72 "R7-DEAD-01(`decision-r7-dead-01.json` ecf079c4…)은 … 삭제했다." | R7-DEAD-01은 삭제 채택 결정이다(`decision-r7-dead-01.json`:11 "ADOPT deletion"). 실제 삭제는 FIX-R8이 적용했다(`fix-r8/report.md`:3·:29, fleet 308행 "dead-code deletion applied"). | MISMATCH(주체) | S3 | "R7-DEAD-01이 채택한 … 삭제를 FIX-R8이 적용했다"로 고친다. |
| SA1-12 | B:35~46 profile 표와 "FIX-R12~R15 보고에는 profile 수치가 없다" | 문장은 R6~R11의 전체 실행 profile이 모두 표에 있는 것처럼 읽힌다. 실제로는 다음 세 실행의 행이 빠졌다.<br>- FIX-R6-AM3 전체(`fix-r7/prior-submission/report.md`:67~68): I09 0.649891/1.872087, I10 0.630686/1.894846<br>- FIX-R7 전체(`fix-r8/prior-submission/report.md`:113~114): I09 0.553086/**1.966550**, I10 0.657738/1.868327<br>- FIX-R10 전체(`fix-r10/report.md`:59~60): 0.664116/1.861654, 0.646595/1.874828<br>R7의 E_max 1.966550은 표 최대 1.876930보다 크다. | OVERSTATED(선택 표시로 관측 범위가 좁아 보임) | S3 | 선택 기준(예: REVIEW_READY 제출의 전체 실행만)을 명시하거나 빠진 행을 추가한다. |
| SA1-13 | B:39~42(final 대비) | final의 FIX-R5 행 "CRLF 신규89 I09 0.667534/1.838566", "CRLF 신규89 I10 0.663662/1.847930"(F-B:33~34)이 삭제됐다. sources.md §2는 "R9-CONT·R11 행 추가·FIX-R5 행 이력 표시"만 설명한다. | §2 미설명 변경(의도하지 않은 변경 후보) | S3 | 두 행을 "FIX-R5 CRLF 신규89"로 되살리거나 삭제 사유를 §2에 적는다. |
| SA1-14 | B:118(final 대비) | F-B:77 끝 문장 "L14 repair/refuse/control/nested 네 subtrace의 작성자 통과는 pB의 최종 S1 재확인과 구분한다."가 삭제됐다. 작성자 통과와 독립 검토를 구분하는 단서 문장이다. §2 "논리 fence" 행은 추가만 설명한다. | §2 미설명 변경 | S3 | 문장을 복원하거나 삭제 사유를 적는다. |
| SA1-15 | B:3·B:126·B:134(final 대비) | 다음 내용이 삭제됐다.<br>- F-B:3: "1단계 문서 검토 ACCEPTABLE OPEN0은 당시 초안3건에 한정한다."<br>- F-B:85: FIX-R5의 "LF/CRLF 신규 각89 PASS, CRLF 회귀2338 중2302 PASS/36 FAIL, 민감4모듈 … 288 PASS"<br>- F-B:87: "FIX-R5 작성자 보고 f706ed4e…/seal 04a27072…와 r4 판정을 근거로 root가 후보15를 인수했다"의 hash, r4 변이 세부(정상control4·harness INVALID1을 변이 INVALID로 세지 않음·M01→D08 직접 검출·원 r3 P10 MASKED 보존)<br>§2는 변이를 "r4~r6"으로 정리한 것만 설명한다. | §2 미설명 변경 | S3 | 보존할 내용을 정하고 §2에 삭제 사유를 기록한다. r4 세부는 r3 P10 MASKED 보존 문구라도 남기기를 권한다. |
| SA1-16 | P:14(final 대비) | F-P:12의 "LF/CRLF 신규89 PASS, CRLF 회귀2302 PASS/36 BASE 동일 FAIL, 민감4모듈CRLF1회288 PASS. 자기 최종 승인0이다."가 삭제됐다. §2는 "FIX-R5 경로를 보존 사본으로 정정"만 설명한다. | §2 미설명 변경 | S3 | 결과 요약과 자기 최종 승인0을 복원하거나 사유를 적는다. |
| SA1-17 | 검토 후보:38 결속 줄 라벨 / P:22 제목 / B:31 | 의미상 무해하지만 §2에 명시되지 않은 변경이 셋 있다.<br>- 결속 줄 라벨: "게시 재확인"(final 조립본 :28) → "마지막 결속 재확인"<br>- 제목: "root 최종 제품 후보 인수"(F-P:16) → "root 제품 후보 인수"<br>- B:31: "FIFO4 병렬 등록 네 개"(F-B:25) → "FIFO 병렬 등록 여러 개"(AM2와 정합) | §2 미설명 변경(무해 추정) | S3 | §2에 한 줄로 기록한다. |
| SA1-18 | P 전체 | 머리말에는 `[정확25 QA 결과 대기]`가 0개다. 그런데 P:18은 R15를 PENDING으로 적고, R15 작성자 게이트는 정확25 QA로 닫힌다(`fix-r15/report.md`:1). 현재 `qa-exact25-r1/`에는 정적 단계 결과만 있다. | 자리표시 위치(누락 후보) | S3(선택) | P:18의 R15 항목에 "(작성자 게이트: [정확25 QA 결과 대기])"를 덧붙일지 결정한다. |
| SA1-19 | B:19 AM3P-01 "`_stage_intent`가 prepare I/O 전 예약과 게시 직전 실제 D 소유를 구별하도록 고쳤다" | 표현의 출처는 `recheck-r5.md`:21(S30)이다. S12(`fix-r7/prior-submission/report.md`:10)는 정정을 "게시 section write=False→write=True, 예약 누락"으로 적는다. sources.md §2의 lane 행 근거는 S02, S12, fleet 303행뿐이고 S30이 없다. 내용은 MATCH다. | 근거 표기 누락 | S3 | §2 lane 행 근거에 S30을 추가한다. |
| SA1-20 | sources.md:66 "손 기대 정정3건" | B:126은 4개 범주를 열거한다: AM2 재유도, R8HAND01, R9HAND02+R8/R9 첫 오류 정정 사전 승인(fleet 310행), R13HAND01. | 근거 표기 불일치(sources.md 내부) | S3 | §2 수치를 본문에 맞춘다. |
| SA1-21 | B:3 "정확 공개 범위는 runtime7+시험12+문서4=23파일이다. … 정확25 QA는 별도다." | fleet 338행 D08: `task/g04-f3-hold-u2 85a16d4 (exact25 tree, CI running)`. 백업 branch가 정확25 tree다. 공개 범위가 25로 바뀌면 이 문장이 틀어진다. 작성자 report.md 6항도 미반영이라고 밝혔다. | STALE_RISK(낮은 확신, 추정) | S3 | root의 공개 범위 결정 전까지 "[공개 범위: root 결정 대기]" 같은 단서를 둘지 판단한다. |

## MATCH로 확인한 범위(요약)

hash는 모두 `sha256sum`으로 직접 재계산했고, 수치는 원 파일의 줄과 대조했다.

### boundary

- **B:3 머리 문단**
  - 23파일과 시험12의 구성(8+AM3 3+AM4 1): `amendment-am3/am4.json`
  - TEST-G16S의 시험1·문서1과 정확25 QA 별도
  - 작성자 구분: R1~R13 pA, R14·R15 root(D05). `fix-r14/report.md`·`fix-r15/report.md`:3
  - r1~r6 D04 Codex, r7 D06 Claude pB, D06 예외와 인간 전문가 문구: `assign-r1-sent.jsonl` p9·pB 항목 ①②, D06 :21
  - p9 final Codex / r3 Claude, 검토 p8
  - FIX-R5 인수 뒤 QA-R1 실패에서 R6~R15로 이어짐, r5·r6 S2
- **B:9·B:33 AM2**: hash bc49535c, 07:14Z, I10 r 0.542920·E_max 2.063090·F 5>4, I10-profile f0529196, R6-CAP01 76c7bfca, 식·Δ·무clamp, 비용 설계 상한(16MiB·handle≤2·RSS 미실측), E_max≤3.0, seal 최적화 없음(S10:86~88, S11:34·:45, S16:55)
- **B:19 AM3**: hash 61f38e0b, 정상 append 연결0, seal_phases byte 불변, R fallback 조건(S12:13), AM3P-01 내용(S30:21)
- **B:25 REG01**: 결정적 반례(S17:3·:31), 단일 deadline 재관측, guard·body 비재실행, OperationalError code5 origin=permit, 3회/10ms, 4cut·≤12/40ms·R최대4, hard realtime 아님, 호출점45와 `retry-call-audit.md`(존재·7ee1e771)(S18:7~21)
- **B:27**: child loan·부모 복원·close 대기, target proof 범위, `.tmp-*` hint(S18:9~17, r6:26)
- **B:35**: R12~R15 보고에 profile 수치 없음(grep 0건)
- **B:43~46 행 값**: R9-CONT(S16:48~49), R11(S18:78~79)
- **B:54**: R6 BLOCKED·변경0(S10:1), R6-CONT 복원 내용(S11:22~27, r5:19~20, S25:125)
- **B:60**: r6의 src ambient 호출0(r6:28)
- **B:64~70**: 31328/31200/126/2skip(S12:1·:27), fleet 303행 09:51Z, AM3-R01~R06 서술(S13:17~36)
- **B:72**: R7-DEAD-01 hash·대상·observation·변경 없음·coverage 분리(결정 :8~14, S14:29·:37, S16:36), R8P-01(S14:30)
- **B:80**: FIX-R3 재시도0, r6 명확화 20:07Z(fleet 320행), R12 재시도 1ms·1000·1초·R 오류 비재시도·capture 단회(S19:17, S20:11, r7:26)
- **B:82·B:86·B:88(SA1-01 문장 제외)·B:90·B:92~95**: U2P-R-06의 24회 중 1회(r6:7), R12 반례 facts(S19:7~11), R12-ACK01 조건(결정 :7~13), R13 결속·5곳(S20:7~9·:19~24), R13HAND01 ①~④(결정 :7)
- **B:97**: R14 src 변경0과 엄격 기대 유지(S21:7·:33, r7:95 확인)
- **B:101·B:108**: "FIX-R4 당시" 분류, D08 `query_page_repair_attempts == [0]`(S21:30), R15 library.py의 best_effort 4(_transaction 1, _inventory 1, pending_deletions 2)·none 11(grep 재집계)
- **B:118(SA1-10 제외)·B:120**: R11 child의 부모 부채 유지(r6:22), r5·r6 반례2 PASS(r5:3, r6:5)
- **B:126**: 86+3 불변, 시험12 구성, 관측만 변경, 손 기대 변경 4범주(S11:34, 결정 AM4 :9, fleet 310행 13:47Z, R13HAND01)
- **B:128**: tree 00665b74, 정적3, 31323/5(qa.json tail), coverage storage 95.71%·90.12% = 1761/1954(coverage.json 재집계: 5083/5311, 1761/1954), wheel PASS, G16-S-176..180, root 분류, 5초·30초 기제, TEST-G16S의 정책·Job·입력·ID·분모 불변
- **B:130**: 11.8/34.9초, 30,424회/16.3초(S22:80~81)
- **B:132**: U2OBS17 36
- **B:134**: r4 e8a49128, r5·r6 판정 요지, 변이 r1~r6 수, r6 M04 MASKED 사유(r6:70)

### 머리말

- **P:3**: 23파일, 작성자 구분, r1~r6 후보 hash 상이(r1 stage-4, r2 FIX-R1, r3 FIX-R4, r4 FIX-R5, r5 071a881b, r6 10a74d7c)
- **P:5**: 세션 기록(assign-r1 ①②, D06 :21)
- **P:14**: FIX-R5 보존 경로 report f706ed4e·seal 04a27072(재계산), `root-final-intake.json` 내용, 원 경로 현재 내용 = R13 e2594b7b(재계산)
- **P:16**: QA-R1 28788751, 31,328 = 24,834/6,150/344, coverage3종(jobs·storage·content), I10(S07:62·:70·:166~172)
- **P:17**: 개정·결정 hash 6개(재계산), fleet 시각 09:51Z/13:47Z/16:40Z/20:07Z(303·310·316·320행)
- **P:18**: R6~R14 hash 12개(재계산), R9-CONT·R11 REVIEW_READY
- **P:19**: cfaf44a9(작성 시점 기준판, review-pa-r1 :0절), 8a56a460, 31239 passed(qa.json)
- **P:20**: 04362291(재계산), 당시 범위
- **P:30~31 r5·r6 행**: r5:1·:5~9·:60, r6:1·:5~7·:63
- **P:34·P:36**: 여섯 원문 raw SHA256(재계산 일치), 경로
- **검토 후보:38 결속 줄**: recheck-r6.md 381ee677(재계산), 첫 줄 CHANGES_REQUESTED

### 자리표시

- 현재 위치는 sources.md §3과 같다. `[r7 판정 대기]`는 boundary 3곳, 머리말 2곳, 검토 문서 3곳이고, `[정확25 QA 결과 대기]`는 boundary 1곳이다.
- 각 위치는 모두 필요한 곳이다. 불필요한 자리표시는 찾지 못했다.
- 누락·범위 부족은 SA1-01, SA1-03, SA1-07, SA1-08, SA1-18에 적었다.
- `qa-exact25-r1/`에는 정적 단계 결과만 있어 `[정확25 QA 결과 대기]`는 아직 유효하다.

### 링크·경로

- 확인한 경로는 다음과 같고 모두 존재한다.
  - `build/g04-f3-hold-u2-implementation/fix-r11/retry-call-audit.md`
  - `build/g04-f3-hold-u2-qa/I10-profile-before-gate.json`
  - `build/g04-f3-hold-u2-docs-review/report.md`
  - `build/g04-f3-hold-u2-docs/final/root-final-intake.json`
  - `build/test-g16s-audit-01/qa-exact1-r1/qa.json`
  - `fix-r6/prior-submission/seal.json`
  - `fix-r5/candidate/`(15파일)
  - `fix-r15/candidate/`(src 7 + tests 12)
- 상대 링크 `../testing/g04-unfinished-session-cases.md`의 형식도 정상이다.

## 보완 제안(분류는 MATCH)

- B:70 "AM3-R04/R06: 원 입력·기대로 재검증했다"는 원문(S13:31~32)과 같다. 다만 R04의 2건은 FIX-R7 전체 실행에서도 FAIL이었고(S13 R7-THREAD-01), FIX-R8의 원인 확인과 U2-AM4 close ACK 적응으로 해소됐다(S14:9, S15:3·:16). 이 연결이 문서에 없어 FIX-R7에서 끝난 것처럼 읽힐 수 있다.

## 확인하지 못한 것

- **작성 시점 원문 bytes**: `fix-r15/report.md` 63b7af5f… 판과 `test-g16s-audit-01/report.md` cfaf44a9… 판의 bytes는 현재 디스크에 없다(덮어써짐). 그래서 그 판의 문장을 직접 대조하지 못했다. 현재판과 review-pa-r1의 인용(AUD-R1-01이 인용한 원 문구)으로 추정했다.
- **긴 보고서의 세부 표**: 판정 줄·요약·관련 절만 대조했다(R6-CONT의 focused 표, R7·R8 coverage 보강 세부, R9 coverage 추정 표, retry-call-audit 45행의 실제 행 수 재집계).
- **final과 같은 문장**: 다시 대조하지 않았다. 범위 밖이다.
- **pB r1~r6이 Codex 세션이었다는 점**: 세션 로그로 확인하지 않았다. D04 시행 기간(2026-12-02~)과 r1~r6 작성 시각(2026-12-03)이 겹친다는 점에서 추론했다.
- **fleet 로그 hash**: append-only라 sources.md 값과 비교하지 않았다(현재 acb48e1f…). 인용한 행 번호와 내용은 직접 확인했다.
- **B:126의 "root가 채택한 손 기대 변경" 완전 열거 여부**: 일반 위임(fleet 243행)에 따른 신규 관측 가정 정정(R7OBS·R10OBS01·R11OBS02 등)이 "손 기대 변경"에 해당하는지는 해석 문제여서 발견으로 올리지 않았다.
- **실행하지 않은 것**: 시험 실행은 0건, Git 쓰기는 0건이다. 쓰기는 이 파일 하나뿐이다.
