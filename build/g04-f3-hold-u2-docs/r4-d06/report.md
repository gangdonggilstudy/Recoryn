**DRAFT_READY — G04-F3-HOLD-U2-DOCS-R4 / p8 r3 검토 발견 13건(S2 2·S3 11)과 관찰 7건을 모두 처리한 문서 4개 LF 후보(BASE `fb6c500`). r7·R16 결정·TEST-G16S-AUDIT-01 검토와 main 공개·FIX-R15 정정을 반영했다. 남은 자리표시는 `[R16 결과 대기]`·`[r8 판정 대기]`뿐이고 자기 최종 승인은 0이다.**

작성 rcy-claude-p9(w5:p9, D06 Claude 세션). 배정은 root r6(`assign-r6-p9-sent.jsonl` `1c30a6b7…`)이고 재부팅 2차 뒤 r7(`assign-r7-sent.jsonl` `36de5c10…`)로 재개했다. r3 폴더와 final/은 고치지 않았다. 다음 게이트는 p8 재확인과 root 판정이다.

## 산출

| 파일 | bytes | raw=LF SHA256 | 형태 |
| --- | ---: | --- | --- |
| `candidate/g04-management-commit-boundary.md` | 38196 | `c046e3dc4f7c93e9dcf076b27dd5ffa8334d637c7176bbc522f3e1786b7f7d4a` | 새 문서(BASE에 없음) |
| `candidate/g04-unfinished-session-cases.md` | 178543 | `cc239355e12c1429f8a567cefe61e5c78966d02fb38ddc3de7ffc46f04adbf66` | BASE 133624B byte 보존 + `\n` + §19(C1~C11 + 추가분) |
| `candidate/g04-f3-hold-review.md` | 111238 | `cadefe208d47693bfc91a40be8b7a86e476d93edf2b1e31a933e651d705fef2c` | 새 문서. 새 머리말 + r1~r7 원문 byte 그대로 |
| `candidate/assignments.md` | 378943 | `620de366a5ce33b8fdaa699005fc6f5e2c377f60d05f15afec648bbca8542c7a` | BASE + 16행 + 상태 칸3. 역변환하면 BASE와 같음 |
| `response.md` | — | `c22bfda8…` | p8 발견·관찰별 대응표, 배정 사실 반영, 사실 대조 반영(§4), r7 반영(§5) |
| `sources.md` | — | `566786bb…` | 원 기록 S01~S52(S22·S32 re-pin), r3 대비 변경과 근거, 자리표시, 직접 관측 |
| `factcheck.md` | — | `dc3e41b0…` | 같은 세션 하위 에이전트의 사실 대조 원문(반영 전 후보 대상) |
| `work/` | — | 생성기 `make_r4.py` `f7042654…`, 증명 `docs-proof-r4.json` `8a6ccb78…`, 치환 기록(`cases-replacements-r4.json`, `edits-cases-additions-r4.json`, `factcheck-fixes-r4.json`, `r7-audit-base-edits.json`), 생성기 패치 `patch_make_r4.py`, 검사기 `check_r4.py`, 조각, r3→r4 diff | 재생성 가능한 조립 자료 |

- **형식:** 네 후보 모두 CR 0, BOM 0, 끝 LF가 있다.
- **생성기 assert:**
  - 원 검토 7개의 hash, r1~r4가 final 조립본 bytes와 같음
  - 두 새 문서가 BASE `fb6c500`에 없음, 사례 문서 BASE 접두 보존
  - 배정표 역변환으로 BASE 복원
  - 옛 자리표시 `[r7 판정 대기]`·`[정확25 QA 결과 대기]` 0
- **BASE 이동 근거:** U2가 바꾸는 BASE 두 파일의 blob은 `cf1e561`과 `fb6c500`에서 같다.

## 처리 요약(상세는 response.md)

- **S2 두 건**
  - D3R-01: R12-ACK01을 "capture 경로·GS02 계약 불변을 조건으로 했다"로 고쳤다. r7의 U2P-R-07 판정과 root R16 결정을 적고, 충족 여부는 자리표시로 두었다.
  - D3R-02: U2P-PERF-01의 관찰 토큰을 `OPEN_S2_FIX_IN_R16`으로 바꿨다. 분류 주체를 root로 밝히고, r7 측정·기제 정정과 root의 P2·P1 결정으로 다시 썼다.
- **S3 11건:** 현재 후보 표기, r7 변이, AUD-R1 정정과 26의 성격, 원 기록 re-pin과 백업판(`fa4c3e0`), final 대비 삭제 복원, 귀속 3곳, profile 표 선택 기준과 빠진 6행, PERF 수치 재집계 병기, 치환 C9·C10, PRODUCT-REVIEW 토큰, 근거 표기를 모두 처리했다.
- **관찰 7건**
  - 정확25 QA RESOURCE 중단을 사실로 적었다.
  - "부채" 주장을 뺐다.
  - 23파일을 유지했다(결정 scope).
  - 손 기대 범위를 구분했다.
  - ROOT-DECISIONS에 조건을 넣었다(BASE의 두 행은 범위 밖으로 남김).
  - exact8 11회 표기를 고쳤다.
  - R04→AM4 연결을 적었다.
- **배정 사실**
  - r7 원문을 7번째 verbatim으로 결속했다. 머리말·사례에 r7 판정과 R16 결정 표를 넣었다.
  - TEST-G16S-AUDIT-01의 R1→R2와 공개 문서 R1(0174143)→R2(fb6c500)를 반영했다.
  - FIX-R15 정정 문구를 따랐다.
- **r7 지시**
  - AUDIT의 main `fb6c500` 공개(CI 51096229121 success3)를 반영했다.
  - AUDIT 행 초안을 추가했다.
  - BASE를 `fb6c500`으로 옮겼다. U2 실행 증거는 `cf1e561` 기준이라고 밝혔다.

## 검증

- **정적 검사(`check_r4.py`):** 표 열·상대 링크·build 링크·금지 패턴 모두 문제0이다. 배정표 BASE 545행의 기존 열 불일치 1건은 원래 있던 것이다. r7 원문의 `D[db_row_only](fence 쪽이 값을 반환)`는 대상에 공백이 있어 CommonMark 링크가 아니므로 따로 셌다.
- **사실 대조(같은 세션 하위 에이전트 1개, 비작성자 검토 아님):** `factcheck.md` MISMATCH 6 / OVERSTATED 1 / MATCH 54였다. 7건 모두 원문으로 다시 확인하고 15건 치환과 생성기 C1·C9로 반영했다(response §4).
- **r7 반영분 직접 대조:** r7 반영분(BASE 이동, AUDIT 공개·행)은 원 기록과 직접 대조했다.
  - fleet 350행(17:38:59Z PUSH, CI 51096229121 success3)
  - `git show --stat fb6c500`(3파일)
  - 로컬 `main`·`origin/main` = `fb6c500`
  - 검토 hash
- **반영 뒤 재대조 없음:** 사실 대조 반영과 r7 반영 뒤의 최종 후보는 하위 에이전트가 다시 대조하지 않았다.
- **실행한 것:** 제품 시험·QA·변이는 0이다. 실행한 것은 생성기·검사기·hash 계산뿐이다.

## 자리표시

| 자리표시 | boundary/cases/review/assignments | 채울 근거 |
| --- | --- | --- |
| `[R16 결과 대기]` | 7/5/3/6 | FIX-R16 최종 작성자 결과, 정확 tree QA, 공개 SHA, 같은 SHA CI |
| `[r8 판정 대기]` | 4/7/3/5 | pB `recheck-r8.md`와 root 판정. 검토 문서에는 R8 verbatim 절을 생성기 `REVIEWS`에 더해 붙인다 |

## root에게 확인할 사항

1. **FIX-R16 중간 보고의 반영 방식.** r4 첫 생성 뒤 `fix-r16/report.md`가 생겼다(01:03 KST 판 `6e7e133b…`, BLOCKED: 수정 완료, 변이 묶음23 HEAVY 대기, 신규89 3회차 LF·CRLF 88/89 I10 원인 미확정, 전체 suite·coverage 대기). 이 판은 작성 기준 시각을 밝히고 그 요지를 사실로 적었다. 최종 결과는 `[R16 결과 대기]`로 두었고, 배정표 IMPLEMENTATION 토큰은 `FIX_R16_AUTHOR_BLOCKED`다. 자리표시만 남기는 쪽을 원하면 알려 달라.
2. **원 기록 정정.**
   - `fix-r15/report.md`:81의 cProfile 문구(read·check 수치 혼합, p8 D3R-10)는 아직 정정되지 않았다. 문서는 원 값과 p8 재집계를 함께 적었다.
   - r7 원문 3행은 R12~R15 작성자를 root로 적었다. 원 보고와 fleet 기준으로 R12·R13의 작성자는 pA다. r7은 byte 결속이라 고치지 않았으니, 필요하면 머리말 주석을 root가 정한다.
3. **BASE 두 행.** G04-F3-HOLD 행(BASE 69행)의 "설계는 Codex 별도 배정"과 RCY-D04-ROLES 행(BASE 84행)의 "ACTIVE"는 D06과 맞지 않는다. 다만 이 단위의 변경 범위(삽입 행과 상태 칸 3개) 밖이라 두었다.
4. **AUDIT 행.** 이 단위 commit에 넣을 초안으로 추가했다. 위치는 PUBLISH 행 뒤, 토큰은 `PUSHED_CI_SUCCESS`다. CI 51096229121은 같은 SHA의 후보 CI로 적었다.
5. **공개 전 다시 pin할 것.** R16·r8이 나오면 다음을 다시 pin해야 한다. 자리표시를 채운 뒤 생성기를 다시 돌리면 된다.
   - S22 R15 보고
   - S47 R16 보고
   - fleet 로그(append-only)

## 미검증·한계

- 긴 보고서(r7 등)는 판정·발견·결정 절을 중심으로 읽었다. r7 perf 원시 JSON과 p8 pstats는 다시 계산하지 않았다.
- `fix-r16/report.md`는 첫 줄과 절 제목만 읽었다(갱신 중일 수 있음).
- 원격 push·CI는 root 기록과 로컬 ref로만 확인했다. 새 원격 조회는 0이다.

## 규칙 준수

- **쓰기:** `build/g04-f3-hold-u2-docs/r4-d06/` 안에서만 했다. 하위 에이전트도 `factcheck.md` 하나만 썼다.
- **동시 실행 수:** 동시 하위 에이전트는 최대 1개, 시험 프로세스는 0개였다.
- **Git:** 읽기(`show`, `cat-file`, `ls-tree`, `rev-parse`, `log`, `diff --no-index`)만 했고, `git status`는 시작 때와 같다(미추적 보류 4건).
- **건드리지 않은 것:** 공유 src/tests/docs, 배정표, 후보 원본, Claude 자동 메모리, herdr.
- **외부 호출:** 실음성·모델·유료/외부 네트워크 호출은 0이다.
