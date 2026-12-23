DRAFT_READY — G04-F3-HOLD-U2 문서 r5(root 배정 r69·r71). U2 공개 묶음의 문서 4개를 최신 사실에 맞췄다. FIX-R16~R22, pB recheck r8~r12, root 결정 R16·R17·R20·R21·R22를 반영했고, R22 gate core3.13 실패에 따른 U2 HOLD와 FIX-R23 자리를 남겼다. p8 r4 재확인의 S3 8건, 배정표 새 행 17개와 정정 행, 검토 문서 원문 수록 계획을 넣었다. 남은 자리표시는 `[공개 대기]`와 `[FIX-R23 결과 대기]` 두 형태뿐이다. 자기 최종 승인은 0이고, p8이나 다른 비작성자가 검토한다.

# G04-F3-HOLD-U2 문서 r5 작성 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r69(문서 r5), r71(G-P13b-a r2를 먼저 한 뒤 재개, U2 HOLD 사유와 FIX-R23 자리 반영). 작성자는 rcy-claude-p9(r4·r4b 작성자)다. 같은 모델 사이의 작업이다(D06 예외) |
| BASE | U2 R22 exact tree(`fix-r22/spec-exact25-r22.json` e0fd033c)의 문서 4개 = `../final/candidate/`다. 생성 입력은 그 뒤의 판인 r4 후보 3개와 r4b 배정표 후보(hash 고정)다. 사례 문서와 배정표의 BASE blob은 main `8e4e533`과 `cf1e561`에서 같다(main은 `4d7b297` 이후 두 파일을 바꾸지 않음) |
| 사실 기준 | root 기록 `build/orchestrator-current.json` updated_at 2026-12-23T08:18:08Z(배정 시점). 그 뒤의 변화는 두 가지만 반영했다. U2 HOLD(09:06:27Z)와 CI-TIMING-01(09:00:44Z)이다 |
| 공개 | root가 공개 시점 main HEAD 위에 25파일을 얹는다(root 확인: 25파일은 `ddbb909` 이후 main·공개 대기 사슬과 겹침0) |

## 1. 산출(`candidate/`)

| 문서 | 형태 | 요지 |
| --- | --- | --- |
| `g04-management-commit-boundary.md` | 새 문서(main에 없음) | 머리말 다시 씀(정확25, gate tree `ddbb909`, r12, HOLD, FIX-R23). 새 절 'FIX-R16~R22: U2P-R-12 성능·3.11 CI·T1·R22 gate HOLD'((A), (P)와 조건, depth-4 4-node 분할, 3.11 분석과 T1, R22의 R-19~21, gate CI 표, HOLD). 98·140·147·151·153행과 시험 문단 갱신(D4R-08 포함) |
| `g04-unfinished-session-cases.md` | BASE + append | §19 머리 문단·r8 표 행·변이 행·현재 상태를 다시 썼다. 'FIX-R16~R22와 재확인 r8~r12' 소절을 새로 넣었다. BASE 133624B 접두는 보존했다(생성기 assert) |
| `g04-f3-hold-review.md` | 새 문서 | 머리말 갱신(범위, 세션, 결정 R17·R20·R21·R22, FIX-R16~R22, gate CI, r8~r12 표, HOLD). 'recheck-r4~r12 원문 수록 계획' 표를 넣었다(r4~r7 결속됨, r8~r12 root 수록). 원문 R1~R7은 byte 그대로다(생성기 assert) |
| `assignments.md` | BASE + 행 + 상태 칸 | r4b 대비 U2 행 4개와 r4b 행 6개·TEST-CODEC 행을 교체했다. 새 행 17개를 넣고, BASE 행 6개의 상태 칸을 바꿨다(PROGRESS, G04-F3-HOLD 덧붙임, PRIV-QTIMER-S3, G12c, G13b, G14 덧붙임). 역변환하면 BASE에 행 삽입과 허용 BASE 행의 상태 칸 변화만 남는다(생성기 assert) |

- **새 행 17개.** GS-P01a, GS-P01-X1-TICK-FIX, GS-P01b, G-P12c, GS-P03b, G11b-LIVE-TICK-DEFENSE, G-P13b-d, G-P13b-c-i, GS-P03a, GS-P03c, DEF-GS01-15a, DEF-GS01-R9S, DEF-G16-GUIDE, DEF-G13B-LIVESEL, DEF-P03-1, G17-C-STAGE14, CI-TIMING-01이다.
- **공개 대기 단위.** G-P12c, GS-P03b, G11b, G-P13b-d, G-P13b-c-i의 상태 칸은 "공개 대기"로 시작한다(root가 공개 때 고침).
- **G13b 행.** TEMP 고아 사본 정리는 G13b에서 빼 G14 행으로 옮겼다(G-P13b decisions-r1 R1-12 (마)).

## 2. 검증

| 검사 | 결과 |
| --- | --- |
| 생성기 `work/make_r5.py` | 입력 4개 hash, CR 0·끝 LF, 치환 exact-once·줄 교체 prefix, 사례 BASE 접두, 검토 R1~R7 byte 결속(R7 뒤 EOF), 배정표 역변환 성립, 옛 자리표시 11종 0, build 링크 0. 증명 `work/docs-proof-r5.json`, 편집 기록 `work/edits-r5.json` |
| 정적 `work/check_r5.py` | 표 열 불일치 새 문제 0(배정표의 기존 1건은 BASE), CR 0, BOM 0, 끝 LF |
| 정적 점검의 누락 링크(모두 예상한 것) | 사례 → 경계 2개는 같은 공개 commit에서 생기는 새 문서라서 누락으로 잡혔다. 검토 1개는 r7 원문의 `D[db_row_only](fence 쪽이 값을 반환)`이고, CommonMark 링크가 아니다 |
| 자리표시 | boundary `[공개 대기]` 1·`[FIX-R23 결과 대기]` 2, cases 1·2, review 0·2, assignments 6·4 |
| 사실 대조 | 읽기 전용 하위 에이전트 1개가 반영 전 후보를 대조했다. 결과는 MATCH 약 690 / MISMATCH 6 / OVERSTATED 3 / UNSUPPORTED 0이었고, p8 D4R-01~06·08 CLOSED, D4R-07은 근거 문서 대기였다. 9건 모두 반영했다(`work/factcheck-r5.md`). 반영 뒤 후보는 다시 대조받지 않았다 |
| 직접 확인 | decision 5·recheck r4~r12(전체 sha256·bytes·첫 줄)·FIX-R16~R22 보고 7·analysis·spec 구성(src 7·tests 14·docs 4)의 hash, r8 측정·판정 줄, R20 depth-4 분모 줄, HOLD 원문(`state`·`hold_reason`·`next`) |

- diff는 `work/diffs/`에 있다: r4/r4b → r5 4개, final(R22 tree 문서) → r5 4개.
- 실행한 것은 생성기·검사기·hash 계산뿐이다. 시험·빌드·변이는 0이다.

## 3. root가 정할 것(response.md §5)

1. **검토 문서의 수록 범위.** r5에는 r4 판의 결속이 그대로 있어 R1~R7(r4~r7 포함)이 들어 있다. root가 r4~r12 전체를 다시 조립하려면 R5~R7 결속을 빼고 final 판에서 시작하면 된다.
2. **G04-F3-HOLD 행의 세션 칸.** "설계는 Codex 별도 배정"(BASE)과 D05-D06-U2-ROLE-CHANGE 행(D06 당시 기록)은 바꾸지 않았다.
3. **공개 순서.** U2 문서 commit이 공개 대기 단위보다 뒤에 나가면, 그 행들의 "공개 대기"를 실제 공개 사실로 바꿔야 한다. U2 HOLD 뒤의 FIX-R23 결과도 `[FIX-R23 결과 대기]` 자리에 채운다.

## 4. 원 기록끼리의 차이(문서는 원 기록을 따름)

- **R19 3.11 실패 원인의 표현.** root 기록은 "audio files"라고 적었지만, 로그와 analysis에 따르면 실제로는 `blocks.jsonl`이 없었다(`journal.stat()`). 문서는 로그 쪽을 따랐다.
- **FIX-R17 보고의 두 판.** r9가 인용한 판은 `da77bea3`(BLOCKED)이고 현재 판은 `39a336b2`(REVIEW_READY)다. 둘 다 적었다.
- **N-scaled 측정.** 작성자 R16(1.458초/19.3초)과 pB r8(0.693초/11.2초)은 서로 다른 독립 측정이라 출처를 나눠 적었다.
- **U2P-R-12 판정 근거.** 결정 R22는 R20/R21 gate 결과까지 HOLD였는데, r12는 root 지시(r66)로 R20만으로 조건부 종결했다. 그 뒤 R21 gate(core3.11)와 R22 gate(core3.13)가 실패했다.
- **run ID 미기록.** 공개 7건(ddbb909~8e4e533)과 R19~R22 gate의 run ID는 root 기록에 없다. 행에는 "run ID는 root 기록에 없음"으로 적었다.

## 5. 운영

- **하위 에이전트.** Agent 도구로 3개를 썼다(SA-1 U2 사실, SA-2 배정표 행 사실, 사실 대조). 동시에는 최대 2개였고, Workflow 도구는 쓰지 않았다. 시작 전 L34는 RAM 14.4 GB, commit 9.1 GB였다. SA-1은 보고 뒤 남은 백그라운드 작업을 멈췄다. 하위 에이전트는 파일을 쓰지 않았다. 반환 본문은 작성자가 요약해 저장했다.
- **중단과 재개.** r71 지시로 사실 대조 반영 직전에 멈췄다(checkpoint에 재개 할 일 11개). G-P13b-a r2(`build/g-p13b-a/r2/report.md` 533a316f)를 마친 뒤 재개했다.
- **쓰기 범위.** `build/g04-f3-hold-u2-docs/r5/` 밖은 0이다(같은 기간의 G-P13b-a r2는 그 단위 폴더). Git, 공유 src·tests·docs, 배정표 원본, 자동 메모리에는 쓰지 않았다. 읽기 전용 Git만 썼다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `candidate/g04-management-commit-boundary.md` | 49812 | `27acb971ab6b460ff5b79b7510f4f007a655a4536ec3034c8c891b7a77ce789a` |
| `candidate/g04-unfinished-session-cases.md` | 183661 | `7fb60201711d455c9e30f964dbcbc6a96007de74af78e1a506edc6ac257b3c6d` |
| `candidate/g04-f3-hold-review.md` | 116716 | `958d7d6b4e6e6be2bb40e386bb309cdc51a397804defa1d1327e827bbfbfef4d` |
| `candidate/assignments.md` | 402552 | `cf413699503a6901a0265fdf4f8338ae9ad5f639ad37bb18fb5ded357e085b66` |
| `response.md` | 8790 | `f902b3d100de447a8769d2e35ab75aa102b5d74204005442a7d28780da9a0034` |
| `checkpoint.md` | 3998 | `a10bceb88334c0dcc3c64b2ec9e2995f9fbf9da9256fbf8849145ec5015c3886` |
| `work/make_r5.py` | 50350 | `28c426436941b8cc03fa38b284ac1f0503f34e7f046fdddce9f0bf7b0ad98636` |
| `work/rows-r5-replace.txt` | 14339 | `b4071decae9f3830b1aae6d3376af56e9d150ac5d371da83374131ee93ca24bd` |
| `work/rows-r5-new.txt` | 12313 | `69dd08afdb3e4a582850d8026dd56634145b3e9153d60f33fb87f6b0107fe073` |
| `work/status-r5.txt` | 3504 | `3f1d1c2d7f5d2f07f3e2a4cde757a9dac2567fa91529e013ae9657a454fa011c` |
| `work/docs-proof-r5.json` | 3956 | `7bce36d7d25c495fc93e946a6a24d6fc39d8aec2e030d739077f63f027b2cf96` |
| `work/edits-r5.json` | 4851 | `3a5e8e81591ccf1e485e0235177cf3a3ea9c25aedfd43d95fd64daab6170a5a6` |
| `work/check_r5.py` | 3453 | `dbc4b23555d6649d47eea1331d20518781883d0c3071764bdd53cecfae2fa80f` |
| `work/check-r5.json` | 1548 | `d7283cb7778ea45d68767389b6970932bb93884c1b55cf53ecb21b8761195a21` |
| `work/factcheck-r5.md` | 3676 | `079eb4971b93f38f6caa49f029e2eba48a9cc8e5e974aa4d6f0e56361bf4cb8d` |
| `work/make_report.py` | 9051 | `1f2ecc305ebf9e66e347430a2ff32a833c1da358c1d3f335aebc10520dcf1f29` |
