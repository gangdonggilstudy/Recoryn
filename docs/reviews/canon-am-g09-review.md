# CANON-AM-G09 검토 기록

- 단위: root가 승인한 G-P09 정본 추가(AM)를 정본 시험 문서 넷에 넣고, 같은 commit에서 배정표 기록(RECORDS-R4)을 main `5ff8dd4` 기준으로 갱신한다. 문서만 바꾼다. 작성 rcy-claude-pa(정본 추가 r1·r2, 배정표 r4)·rcy-claude-pb(배정표 r3), 비작성자 검토 root 하위 문서 검토자, 공개 root rcy-claude04.
- 정본 추가: 폐쇄 code 15 → 18(`BACKUP_LOCATION_REFUSED`, `RESTORE_STATE_CHANGED`, `MAINTENANCE_PLAN_CHANGED`), 닫힌 guidance 목록 10값을 처음 넣음(a-3 8값 + `RESTORE_AGAIN`·`CHOOSE_BACKUP_LOCATION`), OperationKind에 RESTORE·IMPORT, ManagementObjectKind 6 → 9(RESTORE_RESULT·RELINK·AUTHORITY_LINK, AUTHORITY_LINK는 종류 이름만), `:164` CLI 목록, `:879` 메모(b 단위는 OPERATING receipt를 세우지 않음), `restore.json` `imported_jobs`·`imported-jobs.json`, `:825` MaintenanceError 표시에 guidance 칸과 code 둘(`MAINTENANCE_CONTROL_UNAVAILABLE`, `MAINTENANCE_PLAN_CHANGED`), `:1074` 표시 규칙, CLI 세 닫힌 목록(G04 `:163`, G05 `:135`·`:307`, GS11 `:1114` 뒤)에 유지보수 거부 code 셋. 기존 행의 기대는 바뀌지 않는다.
- 근거 보충(문서 검토 r2 CANON2-01): AM-15의 근거에 `build/g-p09a/a3/rs05-literal-addendum-1.json`(RS-05 literal을 repair도 공유)을 더한다. 정본 글은 그대로다.
- 배정표: main 이동 행 셋(`f73b4a8`, `f8a73fd`, `5ff8dd4`), PUSHED_MAIN 행 15 → 29(사슬 넷 포함), 봉인 기록, 판정, 정정 행 RECORDS-R4-ERRATA 다섯 항목(CI-SHARDS AL-01과 관찰, `c049ba0` 메시지, gf-14 검토 6행, `:879` 메모, R18-DR-01: `5ff8dd4` commit 메시지의 'failed four rows'는 '세 행에서 실패 넷', 'the previous commit fixed'는 `c049ba0`)을 담는다. 기준 시각 뒤 사건(a-3 판정 r21, r532 배정)은 다음 기록 갱신에 들어간다.
- 부모: `5ff8dd44`. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮긴다.
- 근거:
  - `build/canon-am-g09/decisions-r1.json` `efe9ad03fc4c8f6b`
  - `build/canon-am-g09/decisions-r2.json` `256a3ba6f9256af3`
  - `build/records-r4/decisions-r3.json` `359b0b23a9f756e0`
  - `build/g-p09a/a3/rs05-literal.json` `087e617c479dfbcf`
  - `build/g-p09a/a3/rs05-literal-addendum-1.json` `b95a257963ba9f7c`
  - `build/canon-am-g09/r2/work/manifest.json` `8eb3185292c1bec3`
  - `build/orchestrator-resource/push-main-5ff8dd44.json` `d85f1fd460b16813`
  - `build/def-ci-flake-r18/decisions-publish.json` `b53c3be0dd2aeb8d`
  - 공개 `docs/testing/g04-unfinished-session-cases.md` `eb963f633a5e4885`
  - 공개 `docs/testing/g05-pending-deletion-cases.md` `7a1b3352e2f0047a`
  - 공개 `docs/testing/g09-migration-backup-cases.md` `abf7a68d526aa208`
  - 공개 `docs/testing/gs11-deletion-history-scale-cases.md` `3f123ad9056e06c5`
  - 공개 `docs/collaboration/assignments.md` `3d0fca6e532d851e`

## CANON-AM-G09 r2 작성자 보고(rcy-claude-pa) 원문

**CANON-AM-G09 r2(rcy-claude-pa, root 배정 r514, 판정 r525 = `build/canon-am-g09/decisions-r1.json` `efe9ad03`). 검토 r1(`review-root/review.txt` `a28653c6`, S2 2)의 CANON-01·CANON-02를 반영했다. 정본 파일은 바꾸지 않았다. 자기 최종 승인 아님. 확인은 같은 문서 검토자다.**

# CANON-AM-G09 r2

## 1. r1 → r2

| 지적 | 반영 |
|---|---|
| CANON-01 기준 | 네 패치를 main `5ff8dd44` blob 위에서 다시 만들었다. g09·g05는 blob이 r1 기준과 같다. g04(`a982870e`)·gs11(`5d5b9a92`)은 GF-14 줄이 더해진 blob이다 |
| CANON-01 gs11 순서 | AM-14 새 줄을 GF-14 예외 줄(`:1115`) **뒤**에 둔다. 순서: GF-14 루트 검사 → 유지보수 control 거부 → 갈래 code. 도구가 앞 줄이 `  - **예외(GF-14, `로 시작함을 단언한다 |
| CANON-02 `:825` | AM-15: MaintenanceError 표시 칸에 `guidance`(§7 닫힌 guidance)를 더하고, code 목록에 `MAINTENANCE_CONTROL_UNAVAILABLE`·`MAINTENANCE_PLAN_CHANGED`를 더했다 |
| CANON-02와 같은 취지 | AM-16: `:1074` "code/phase/disposition 만표시"를 "code/phase/disposition/guidance(enum이름) 만표시"로 고쳤다. AM-15만 넣으면 `:1074`가 새 `:825`와 어긋나기 때문이다. a-3 Q-AM 목록 항목이고 판정 r1 목록 밖이라 따로 적는다. 빼려면 이 한 덩이만 빼면 된다 |
| AM-05 | 판정 r1대로 그대로 둔다(OperationKind RESTORE·IMPORT) |

- AM-01~13의 글은 r1과 같다. AM-14는 위치만 바뀌었다.

## 2. 새 편집의 근거

| ID | 문서:기준 행(5ff8dd44) | 근거(파일 `hash`, 원문) |
|---|---|---|
| AM-15 | g09 `:825` | a-3 `decisions-r2.json` `15bd7226` R2-03 "a closed guidance field on MaintenanceError … with the canonical :825 AM and :1074 display hygiene". a-3 `decisions-r5.json` `70aa18bc` R5-01 "StateConflict('MAINTENANCE_CONTROL_UNAVAILABLE') … kept as its own closed code through the facade (canonical :825 AM in Q-AM)". a-3 `decisions-r6.json` `99cb6e58` "Q-AM: accepted, the whole list". `rs05-literal.json` `087e617c`(exception MaintenanceError, code MAINTENANCE_PLAN_CHANGED, guidance NONE). a-3 `decisions-r10.json` `0d757a58`("a code outside :825 goes through the Q-AM canonical AM first"). a-3 `design-r6.md` `967aa5ab` §3.2·§14 Q-AM 목록(봉인 `seal/seal.json` `8e30ee7a`) |
| AM-16 | g09 `:1074` | a-3 판정 r2 R2-03(위 원문의 ":1074 display hygiene"), a-3 설계 r6 §14 Q-AM "`:1074`: 표시·로그에 guidance enum 이름만", 판정 r6 Q-AM 전체 승인 |
| AM-14(위치) | gs11 `:1114`·`:1115` 뒤 | `decisions-r1.json` `efe9ad03` CANON-01 "in gs11 place the new line after the GF-14 line", 검토 r1 §2 |

- 나머지 편집(AM-01~13)의 근거는 r1 보고 §2 그대로다(`build/canon-am-g09/report.md` `19ff31b6`).
- 전체 근거 hash는 `work/manifest.json`에 있다.

## 3. 결과

| 문서 | 5ff8dd44 blob | 편집 | 줄 수 | 패치 후 LF sha256(앞 16) |
|---|---|---|---|---|
| g09 | `3f9fa916` | AM-01~10, 15, 16(12) | 2714 → 2717 | `abf7a68d526aa208` |
| g04 | `a982870e` | AM-11 | 1798 → 1799 | `eb963f633a5e4885` |
| g05 | `d450858c` | AM-12, 13 | 533 → 535 | `7a1b3352e2f0047a` |
| gs11 | `5d5b9a92` | AM-14 | 1360 → 1361 | `3f123ad9056e06c5` |

- **재현:** 기준 사본에 `patch -p1`로 네 패치를 적용한 결과가 `patched/`와 byte가 같다.
- **작업 트리:** 지금 HEAD는 `5ff8dd4`다. 작업 트리 네 문서는 5ff8dd44 blob과 같다(CRLF 제외). 그 위에 `git --no-optional-locks apply --check`를 돌린 결과 네 패치 모두 종료 0이다(쓰기 없음, index 사용 없음).
- **정본 안 일치:**
  - AM-15·16 뒤 g09에서 `guidance` 칸과 `MAINTENANCE_CONTROL_UNAVAILABLE`이 `:825`에 정의된다. AM-03(§7 guidance 목록)과 AM-11~14(세 목록 문장)는 그것을 가리킨다.
  - "code/phase/disposition만" 꼴의 표시 규칙은 g09에 `:825`·`:1074` 두 곳뿐이고, 둘 다 고쳤다.

## 4. 기존 행 기대 불변(AM-15·16 추가분)

| AM | 확인 | 결과 |
|---|---|---|
| AM-15 | MaintenanceError의 기존 code 7개와 phase·disposition 표시는 그대로다. 새 두 code와 guidance 칸은 기존 행에 쓰인 적이 없다(g09에 `MAINTENANCE_CONTROL_UNAVAILABLE` 0회, `guidance` 0회) | 불변 |
| AM-16 | `:1074` catch 순서와 금지 목록(rawpath/SQL/exception/secret)은 그대로이고, 표시 허용에 enum 이름 하나가 더해진다 | 불변 |

- 나머지는 r1 §3 그대로다(검토 r1 §3 "맞음").

## 5. 그대로 남는 것(root 결정 사항)

- 검토 r1 §3 관찰: `:1475`·`:1477`(2026-11-27 D12 증분 기록 절)의 "여섯"에 "b-3a에서 9종으로 확장(§3 `:819`)" 한 줄 표시를 둘지. 판정 r1에 없어 넣지 않았다.
- r1 §4.2의 나머지(범위 r9 §5A.8의 relink·authority path, restore 안쪽 값, facade API 등)는 그대로 목록 밖이다.

## 6. 산출(`build/canon-am-g09/r2/`)

| 파일 | 내용 |
|---|---|
| `patches/*.patch` | 문서별 unified diff(a/ b/ = `docs/testing/…`), 5ff8dd44 기준 |
| `patched/*.md` | 패치 적용 LF 판 |
| `base/*.md` | 5ff8dd44 blob(LF) |
| `work/manifest.json` | 편집 ID·기준 행·근거 파일·sha256 |
| `tools/make_am_r2.py` | 생성 도구(r1 도구 + 기준 5ff8dd44, AM-14 위치 단언, AM-15·16) |
| `sha256.txt` | 위 파일들의 sha256 |

## CANON-AM-G09 r1 작성자 보고(rcy-claude-pa) 원문

**CANON-AM-G09 초안(rcy-claude-pa, root 배정 r514). root가 승인한 정본 추가(AM) 가운데 배정문이 고른 것을 정본 문서 넷의 패치로 만든다. 정본 파일은 바꾸지 않았다. 자기 최종 승인 아님. 확인은 root 문서 검토자다.**

# CANON-AM-G09 초안

## 1. 요약

- **기준:** main `f8a73fdf` blob(LF)이다. 행 번호는 모두 그 blob 기준이다.
  - 작업 트리 파일은 같은 내용의 CRLF 판이다. `rs05-literal.json`이 적은 g09 hash `10be6b76`이 그 CRLF 판의 sha256이다.
- **편집 14개(AM-01~14)를 네 문서에 냈다.**

  | 문서 | 편집 | 줄 수 |
  |---|---|---|
  | `docs/testing/g09-migration-backup-cases.md` | 10 | 2714 → 2717 |
  | `docs/testing/g04-unfinished-session-cases.md` | 1 | 1797 → 1798 |
  | `docs/testing/g05-pending-deletion-cases.md` | 2 | 533 → 535 |
  | `docs/testing/gs11-deletion-history-scale-cases.md` | 1 | 1359 → 1360 |

- **기존 행의 기대는 바뀌지 않는다(§3).** 예외는 하나다. ManagementObjectKind 개수 감사 행(`test_management_wire_api`)은 b-3a 봉인에서 갱신이 이미 승인됐다.
- **배정문과 다르게 한 것 셋(§4.1):**
  - 폐쇄 코드 줄은 `:166`이 아니라 `:167`이다.
  - ManagementObjectKind 새 값은 봉인 이름 `RESTORE_RESULT·RELINK·AUTHORITY_LINK`로 했다. `RESTORE·IMPORT`는 OperationKind로 넣었다.
  - BACKUP_LOCATION_REFUSED·CHOOSE_BACKUP_LOCATION의 근거는 b-2 판정 r1 Q-B2다.
- **이 패치 밖으로 남긴 승인 AM(§4.2):**
  - a-3 Q-AM(`:825` guidance 칸·`MAINTENANCE_CONTROL_UNAVAILABLE`, `:1074` 등)
  - 범위 r9 §5A.8의 나머지 줄

## 2. 편집과 근거

- 근거 hash는 파일 sha256의 앞 16자다. 전체 값은 `work/manifest.json`에 있다.

| ID | 문서:기준 행 | 내용 | 근거(파일 `hash`) |
|---|---|---|---|
| AM-01 | g09 `:164` | CLI 제안 목록 끝에 "`maintenance repair`(control header 수리, a-3 R5-03·Q-AM 갈래)" | g-p09b `decisions-r6.json` `9bd47b8e`(Q-B4 3 (ga) "canonical :164 CLI list AM"), b-4 `design-r2/design.md` `6274d153` §11 Q-B4-3 문장, b-4 `seal.json` `f06a22f7` |
| AM-02 | g09 `:167` | 폐쇄 코드 15 → 18: `BACKUP_LOCATION_REFUSED`, `RESTORE_STATE_CHANGED`, `MAINTENANCE_PLAN_CHANGED` | b-2 `decisions-r1.json` `851f6a09`(Q-B2, 15 → 16), g-p09b `decisions-r8.json` `74e8d4d0`(BA-02 거부), `decisions-r9.json` `ec81546d`(→ 17, 18), a-3 `rs05-literal.json` `087e617c`(18), `decisions-r15.json` `d046264a`(RS-05 기록), `decisions-r16.json` `ede9c6d2`(18 고정), `scope-r9/scope.md` `8da05c04` §5A.8, b-4 `seal.json` `f06a22f7`(AM_CODES 18) |
| AM-03 | g09 `:167` 뒤 새 줄 | 닫힌 guidance 10값: a-3 8값 + `RESTORE_AGAIN` + `CHOOSE_BACKUP_LOCATION`. 표시·로그는 enum 이름만, 문구는 b의 닫힌 글 표, CLI는 enum 이름만 | a-3 `design-r6.md` `967aa5ab` §3.2(봉인 `seal/seal.json` `8e30ee7a`), a-3 `decisions-r2.json` `15bd7226`(R2-03), `decisions-r6.json` `99cb6e58`(Q-AM), g-p09b `decisions-r3.json` `d9596e22`(Q18, 8 → 9), b-2 `decisions-r1.json` `851f6a09`(Q-B2, 9 → 10), b-1 `decisions-r1.json` `c518cccc`(BR "guidance 9 values"), `scope-r9/scope.md` `8da05c04` §5A.8 |
| AM-04 | g09 `:819` | ManagementObjectKind에 `RESTORE_RESULT/RELINK/AUTHORITY_LINK`(6 → 9) | g-p09b `decisions-r4.json` `5a30685f`(Q21), `decisions-r3.json` `d9596e22`(Q15), b-3a `design-r2/design.md` `0ce887c9` §7(봉인 `seal.json` `666d4a4a`), `scope-r9` §5A.8 |
| AM-05 | g09 `:821` | OperationKind에 `RESTORE/IMPORT` | g-p09b `decisions-r3.json` `d9596e22`(Q15 공개 wire RESTORE/IMPORT), b-3a 설계 r2 §7, `scope-r9` §5A.8 `:821` |
| AM-06 | g09 `:849` | "위6종" → "위9종" | `decisions-r4.json` `5a30685f`, b-3a 설계 r2 §7(`:849` AM), `scope-r9` §5A.8 |
| AM-07 | g09 `:879` | 끝에 "G-P09b의 어느 b 단위도 OPERATING production receipt를 세우지 않으므로 REG-07은 UNESTABLISHED로 남는다." | b-1 `decisions-r1.json` `c518cccc`(B1Q 1 (ga) "canonical :879 note"), `scope-r9` SR4-03 줄 |
| AM-08 | g09 `:909` 뒤 두 줄 | 객체 표에 `restore`(최상위 exact key, kind·result·holds 값, `imported_jobs {count,digest}`)와 `imported-jobs`(`{format,operation_id,jobs}`, 원소 규칙) | g-p09b `decisions-r9.json` `ec81546d`(BA-10), `decisions-r10.json` `182ca872`(SR-02 (ga)), `decisions-r13.json` `fe46e5bb`(SS-09: key `jobs`), b-3a 추록 `design-addendum-r4.md` `bc4f02a2` A1-7, b-3a 설계 r2 §3.4, `scope-r9` §5A.4·§5A.8 |
| AM-09 | g09 `:931` | 고정 path에 `imported-jobs.json`·`restore.json`(RESTORE·IMPORT operation만) | `decisions-r10.json` `182ca872`, b-3a A1-7, b-3a 설계 r2 §7, `scope-r9` §5A.8 |
| AM-10 | g09 `:962` | RESTORE·IMPORT는 VERIFIED record digest와 complete 사이에 `imported-jobs→restore`를 둔다. restore는 imported-jobs digest를 싣고, complete는 restore 검증 뒤에만 쓴다 | `decisions-r10.json` `182ca872`, b-3a A1-7 쓰는 순서, b-3a 설계 r2 §7, `scope-r9` §5A.8 |
| AM-11 | g04 `:163`(하위 줄 `:164` 뒤) | 닫힌 코드에 "유지보수 control 거부 우선(G-P09b AM)" + b-4 추록 A1-7 문장 | g-p09b `decisions-r16.json` `ede9c6d2`(Q-B4-12 (ga)), b-4 추록 `design-addendum-r2.md` `86b131d1` A1-7, b-4 `seal.json` `f06a22f7`("canonical AM text for Q-B4-12 goes through CANON-AM-G09") |
| AM-12 | g05 `:135` 뒤 새 문단 | 같은 문장 | 같음 |
| AM-13 | g05 `:307` | `cli.py` 줄 "닫힌 코드·exit" 뒤에 "(유지보수 control 거부 우선은 §4.2 AM)" | `decisions-r16.json`, b-4 A1-7 표의 자리 `:135`·`:307` |
| AM-14 | gs11 `:1114` 뒤 하위 줄 | 같은 문장 | 같음 |

- **A1-7 문장(세 목록 공통, 그대로 옮김):** "CLI 공용 except에서 a-2b store 층 control 거부(`StateConflict(code)`, `args == (code,)`, code ∈ {`MAINTENANCE_RESUME_REQUIRED`, `MAINTENANCE_CONTROL_UNAVAILABLE`, `MAINTENANCE_BUSY`})는 이 목록의 갈래 code보다 앞이고, 그 세 값으로 `code` 칸을 낸다. `guidance` 칸은 이 세 값과만 함께 나온다. exit 1과 `error`·`message`는 그대로다."

## 3. 기존 행 기대 불변 대조표

- 방법: 기준 blob 넷을 경로 지정으로 읽고, 새 이름이 이미 쓰였는지와 바뀌는 목록의 개수·값을 못박은 줄을 셌다.

| AM | 확인한 것 | 결과 |
|---|---|---|
| AM-01 | g09에 `maintenance repair` 0회. `:164`는 "CLI 제안" 목록이고, 명령 개수를 못박은 행이 없다 | 기존 행 불변. 새 명령 행은 b-4 봉인 몫이다 |
| AM-02 | 새 code 셋은 g09에 0회. 기존 15 code를 쓰는 행은 값이 그대로다. 개수 15를 단언하는 줄은 없다 | 불변. 18 고정은 b-4 `AM_CODES`·CT 표(봉인)가 한다 |
| AM-03 | g09에 `guidance` 0회(지금 정본에 칸이 없음) | 불변(새 목록) |
| AM-04·06 | "여섯"을 쓴 줄 넷: `:1475`·`:1477`(a-1 S7 증분 채택 기록: ManagementObjectKind 여섯 값, root class 여섯), `:1516`(RestoreEffect 문자열, 무관), `:2458`(분할 인자, 무관). `:1555`는 "다른 kind … 변경하지 않는다"(그 증분의 범위) | 그 증분 기록은 고치지 않았다. 개수 감사 행(`test_management_wire_api`의 kind 목록·hash)은 판정 r3 Q15가 b-3a 봉인에서 갱신을 승인했다. b-3a 설계 §7 WR-03에 따라 기존 literal ID·hash는 불변이다. 검토자 확인 대상 |
| AM-05 | `APPLY/ROLLBACK` 고정 줄: `:821`(이번 AM), `:939`(PreviewApprovalCore kind), `:1535`(원70 기록). `restore_effect` 규칙 `:922`와 행 CAN-14·15는 APPLY·ROLLBACK만 다룬다 | 기존 행(CAN-14·15 등)은 불변. RESTORE·IMPORT의 `restore_effect`와 approval core kind는 정본에도 봉인된 b-3a에도 없다(§4.3) |
| AM-07 | REG-07 행 `:1020`·`:1178`이 production_bootstrap UNESTABLISHED를 기대한다 | 불변(같은 사실을 b 쪽에서 다시 적음) |
| AM-08~10 | `restore.json`·`imported-jobs` 0회. 새 path와 hash 순서는 RESTORE·IMPORT operation에만 붙는다 | APPLY·ROLLBACK의 path 집합과 순서는 불변. `g09.management` 모양 불변은 b-3a RC-08이 고정한다 |
| AM-11~14 | 세 문서에 `MAINTENANCE_` 0회. 기존 `StateConflict` 행의 code는 g04 `DELETE_PENDING`·`SESSION_LIVE`·`STALE_SESSION_VERSION`·`REGISTRATION_ADMISSION_STALLED` 등, g05 `STALE_DELETE_GENERATION`, gs11 `:705` 문구 거부·`:1080` GUI page 결과 분류(CLI 밖)다 | 조건이 정확 args(`args == (code,)`, 세 유지보수 값)라, 일반 type·canary 주입 행의 기대는 바뀌지 않는다(b-4 A1-7: I8N 2행, B4M-09·21) |

## 4. 열린 것과 판정 요청

### 4.1 배정문과 다르게 한 것

1. **폐쇄 코드 줄 번호:** f8a73fdf blob에서 폐쇄 코드 목록은 `:167`이다. `:166`은 exit 줄이다. 배정문과 `rs05-literal.json`은 `:166`이라고 적었고, 범위 r9는 `:167`이다.
2. **ManagementObjectKind 이름:** 배정문은 "RESTORE·IMPORT·AUTHORITY_LINK"다.
   - 봉인된 b-3a 설계 r2 §7과 범위 r9 §5A.8은 `RESTORE_RESULT·RELINK·AUTHORITY_LINK`다. AM-04는 봉인 이름을 썼다.
   - `RESTORE·IMPORT`는 OperationKind 값이라 AM-05로 따로 넣었다(판정 r3 Q15 공개 wire). 빼려면 AM-05 한 덩이만 빼면 된다.
3. **guidance·폐쇄 code 근거:** BACKUP_LOCATION_REFUSED(15 → 16)와 CHOOSE_BACKUP_LOCATION(9 → 10)은 g-p09b `decisions-r6.json`에 없다. 근거는 `build/g-p09b/b2/decisions-r1.json` `851f6a09` Q-B2다.

### 4.2 이 패치 밖에 남긴 승인 AM(의존 표시)

- **a-3 Q-AM(a-3 판정 r6 "accepted, the whole list"):**
  - 내용: `:825` MaintenanceError의 `guidance` 칸과 code `MAINTENANCE_CONTROL_UNAVAILABLE`, `:1074` 표시 위생, `:821`·`:837-847` repair API, `:953`, `:900`·`:901`·`:908`, Q-T 범위
  - f8a73fdf 정본에 아직 없다.
  - AM-03(guidance 목록)과 AM-11~14(`MAINTENANCE_CONTROL_UNAVAILABLE`·`guidance` 칸)는 그 칸·code를 전제로 한다.
  - a-3 판정 r10은 "`:825` 밖 code는 Q-AM 정본 AM을 먼저 거친다"고 했다. 그래서 `MAINTENANCE_PLAN_CHANGED`를 `:825` code 목록에도 더해야 하고, 범위 r9 §5A.8도 "`:167`·`:825`"라고 적었다.
  - **권고:** a-3 Q-AM 정본 패치를 이 단위 다음 델타로 하나 더 두거나, 이 패치와 같이 공개한다. root가 정한다.
- **범위 r9 §5A.8의 나머지 줄:**
  - `:138` 해석 한 줄
  - `:837-847` facade(`restore_admission`·`plan_relink`·`relink`, 추록 A2 `reopen_at_start`·`StartReopenReport`)
  - relink 객체 줄과 `:931`의 `relinks/<R′>/<g>.json`·`authority/<R′>/<g>.json`
  - reason 칸(SR4-02·Q23: restore의 deletion·ledger 안쪽 값)
  - a-3 F0·NO_OPERATION·RP-03 확장
  - r2 Q7 문구
  - 배정문 목록 밖이라 넣지 않았다. AUTHORITY_LINK 객체는 b-3b-R가 아직 봉인되지 않았다.
- **restore 행의 안쪽 값:** AM-08은 최상위 key와 `imported_jobs`만 정했다. `deletion`·`ledger`·`authority`·`source`의 안쪽 key는 b-3a 추록 A1-5와 범위 r9 §5A.4에 있다. 정본에 함께 넣을지 root가 정한다.

### 4.3 검토자 확인 대상

- **`restore_effect`·approval core kind:** RESTORE·IMPORT record의 `restore_effect`(`:922`는 APPLY NULL·ROLLBACK 값만)와 approval core kind(`:939` APPLY/ROLLBACK)는 봉인된 b-3a 문서에도 정해져 있지 않다. b-3a 구현 추록에서 고정할 일로 본다.
- **imported-jobs는 ManagementObjectKind가 아니다:** 9종 밖이고, b-3a 봉인 그대로다. `:849` 문장은 INPUT/approval core가 새 durable path를 만들지 않는다는 뜻이라 모순은 없다고 판단했다.
- **`jobs` key:** 범위 r9 §5A.4는 `job_ids`라고 적었지만, 판정 r13 SS-09가 봉인된 b-3a A1-7의 `jobs`를 따르게 했다. AM-08은 `jobs`다.

## 5. 문서 소유

- **g09:** 머리말 작성자는 w5:p8(Codex)이다. 그 뒤 변경은 root 공개 단위로 들어갔다(배정표 G-P09a-AM3·A1, G09a-D20~D24 PUBLISH). 진행 중 배정은 G09A-QUEUE(CONTRACT_READY, 구현 배정 전)뿐이고, 이 문서를 쓰는 활성 작성자는 없다.
- **g04·gs11:** DEF-HISTORY-CLOCK-STEP(pA 작성, root 공개)이 두 문서를 고쳤다. 배정표 상태는 PUBLISH_PENDING(`15ccbc2`)이지만, `15ccbc2`는 이미 f8a73fdf의 조상이라 겹침이 없다. 배정표 표시가 늦다.
  - gs11의 §21은 GS-P11b(pB 작성)가 쓴 절이다. AM-14는 그 절의 `:1114`에 하위 줄 하나를 더한다.
- **g05:** G05·G05b(C00 하위 에이전트, VERIFIED) 뒤 활성 작성자는 없다.
- **공개:** 네 문서 모두 root 공개로만 바뀐다. 이 초안은 정본을 고치지 않았다.

## 6. 검증

- **도구:** `tools/make_am.py`(sha256 §7)
  - 기준 blob을 `git --no-optional-locks show f8a73fdf:…`로 읽는다.
  - 편집마다 원문 조각이 기준에 꼭 한 번 나오는지 단언한다.
  - `base/`, `patched/`, `patches/`, `work/manifest.json`을 쓴다.
- **재현:** 기준 사본에 `patch -p1`로 네 패치를 적용한 결과가 `patched/`와 byte가 같다.
- **작업 트리 대상:** `git --no-optional-locks apply --check` 네 패치 모두 종료 0이다(쓰기 없음, 작업 트리는 CRLF).
- **줄 수:** 편집 위치 외 줄은 바뀌지 않았다(패치 네 파일 합 113줄, 문서 줄 수는 §1 표).

## 7. 산출

| 파일 | 내용 |
|---|---|
| `patches/*.patch` | 문서별 unified diff(a/ b/ = `docs/testing/…`) |
| `patched/*.md` | 패치를 적용한 LF 판(검토용) |
| `base/*.md` | f8a73fdf blob(LF) |
| `work/manifest.json` | 편집 ID·문서·기준 행·근거 파일·sha256 |
| `tools/make_am.py` | 생성 도구 |
| `sha256.txt` | 위 파일들의 sha256 |

## 문서 검토 r1(root 하위 문서 검토자 작성 원문, CHANGES_REQUESTED S2 2)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 0 — CANON-AM-G09 초안(pA, build/canon-am-g09/, report 19ff31b6) 비작성자 검토(root 하위 문서 검토자, D06, 최종 승인 아님)

산출(이 폴더): g09-5ff8dd44.md(main 5ff8dd44의 g09 blob 사본, 판독용). 임시 index는 만들어 쓰고 지웠다.

0. 묶음과 기준
- sha256.txt가 모두 맞다. base/ 넷은 f8a73fdf blob과 바이트가 같다. pA는 f8a73fdf를 기준으로 썼다.
- main 5ff8dd44와의 차이:
  - g05(d450858c)와 g09(3f9fa916)는 blob이 같다. 행 번호와 패치가 그대로 맞는다.
  - g04(4bec1fab → a982870e)와 gs11(ac65539c → 5d5b9a92)은 다르다. GF-14(1c919ebc)가 각 문서에 '예외(GF-14 …)' 하위 줄 하나를 더했다:
    - g04: 165행 '`code` 키…' 아래
    - gs11: 1114행 '실패는 … exit 1이다.' 아래
- 5ff8dd44에 대한 임시 index 'git apply --check --cached' 결과: g05·g09 패치는 통과하고, g04·gs11 패치는 'patch does not apply'다(아래 CANON-01).

1. 근거 대조: 맞음
- manifest의 근거 파일 59개를 파일에서 다시 계산했고 모두 맞다.
- 결정이 실제로 그렇게 말하는지 판정문 원문으로 확인했다:
  - AM-01: g-p09b r6 Q-B4 '3 (ga) with the canonical :164 CLI list AM'. b-4 설계 r2 :313이 AM 문장('`maintenance repair`(control header 수리, a-3 R5-03·Q-AM 갈래)')을 그대로 정한다.
  - AM-02: 18까지 셋이 모두 근거가 있다.
    - 16: b-2 r1 Q-B2 'BACKUP_LOCATION_REFUSED (closed codes 15->16)'
    - 17: g-p09b r8 BA-02 RESTORE_STATE_CHANGED, r9 '5A.8 (RESTORE_STATE_CHANGED -> closed codes 17, 18 if RS-05 is a new code)'
    - 18: rs05-literal.json 'MaintenanceError MAINTENANCE_PLAN_CHANGED … closed code 18', g-p09b r15 'RS-05 recorded … closed code 18', r16 'AM_CODES and CT tables at 18'
  - AM-03: a-3 설계 r6 §3.2의 guidance 8값 이름이 그대로다. 여기에 r3 Q18 RESTORE_AGAIN(8 → 9)과 b-2 r1 Q-B2 CHOOSE_BACKUP_LOCATION(9 → 10)을 더했다.
  - AM-04: r4 Q21 '6 -> 9 (replaces the 6 -> 8 wording of decisions-r3)'. 이름 RESTORE_RESULT·RELINK·AUTHORITY_LINK는 봉인된 b-3a 설계 r2 :292와 범위 r9 :559와 같다.
  - AM-05: r3 Q15 'the public wire change RESTORE/IMPORT'와 b-3a 설계 r2 :291('정본 :821 AM, APPLY·ROLLBACK + RESTORE·IMPORT')
  - AM-07: b-1 r1 B1Q 1 'canonical :879 note'
  - AM-08~10:
    - r9 BA-10과 r10 SR-02 (ga): imported-jobs.json, restore.imported_jobs = {count, digest}, complete 앞
    - r13 SS-09: key `jobs`, 원소 규칙
    - b-3a 추록 r4 A1-7: 쓰는 순서 VERIFIED record → output → imported-jobs → restore → complete
    - b-3a 설계 r2 §3.4: restore key 13개 + imported_jobs
  - AM-11~14: g-p09b r16 Q-B4-12 'canonical AMs to the three closed lists (g04 unfinished-session :163, G05 pending-deletion codes, GS-P11b page codes) with "maintenance control refusal precedes the branch code", "`guidance` appears only with these three", exit 1 and error … unchanged'. A1-7 문장이 이것과 맞는다.
- root가 승인하지 않은 추가는 없다. 다만 AM-05(OperationKind RESTORE/IMPORT)는 배정문 목록에는 없다. 승인(r3 Q15, b-3a 봉인 §7)은 있다. 넣을지는 root가 정한다(pA §4.1-2와 같은 의견).

2. 지적
- CANON-01(S2, 대상 main에 적용 안 됨): g04·gs11 패치가 5ff8dd44에 적용되지 않는다.
  - 원인은 GF-14가 더한 '예외(GF-14 …)' 하위 줄 때문에 문맥이 어긋나는 것이다. 바뀌는 행 번호는 그대로(g04 :163~164, gs11 :1114)이고 문맥만 다르다.
  - 기준을 5ff8dd44로 다시 잡아 두 패치를 새로 만든다.
  - gs11에서는 같은 bullet 아래에 GF-14 예외 줄과 새 AM 줄이 함께 놓인다. 우선순위에 맞게 놓기를 권한다: GF-14 루트 검사 → 유지보수 control 거부 → 갈래 code. 곧 새 AM 줄을 GF-14 줄 뒤에 둔다. 판정 A2 봉인 AQ-01(reopen_at_start는 GF-14 루트 검사 뒤)과도 같은 순서다.
  - g04에서는 새 줄이 '닫힌 코드' bullet 아래로 가고 GF-14 줄은 '`code` 키' bullet 아래라, 문맥만 바꾸면 된다.
  - report §1·§6의 '기준 f8a73fdf, apply --check 네 패치 모두 0'도 5ff8dd44 기준으로 고친다.
- CANON-02(S2, 정본 안 모순: pA §4.2가 밝힌 의존이 그대로 남음): 이 부분집합만 공개하면 g09 정본이 스스로 어긋난다.
  - §3 :825 MaintenanceError는 'code/phase|None/disposition|None만 안전 표시'이고, code 목록 7개에 MAINTENANCE_CONTROL_UNAVAILABLE·MAINTENANCE_PLAN_CHANGED가 없다. g09에서 MAINTENANCE_CONTROL_UNAVAILABLE은 0회다.
  - 그런데 새 AM-03은 '유지보수 오류의 `guidance` 칸'을, AM-11~14는 `MAINTENANCE_CONTROL_UNAVAILABLE`과 '`guidance` 칸'을 말한다.
  - MAINTENANCE_PLAN_CHANGED는 rs05-literal상 MaintenanceError다. a-3 판정 r10은 ':825 밖 code는 Q-AM 정본 AM을 먼저 거친다'고 했다.
  - a-3 Q-AM(:825 guidance 칸과 code 추가)은 a-3 판정 r6이 'the whole list'로 이미 승인했다.
  - 같은 공개 commit에 :825 델타(guidance 칸, MAINTENANCE_CONTROL_UNAVAILABLE, MAINTENANCE_PLAN_CHANGED)를 넣거나, 그 델타가 들어갈 때까지 AM-02의 18번째 값, AM-03, AM-11~14를 보류한다. root가 정한다.

3. 기존 행 기대 불변(대조표): 맞음
- AM-02·03: 개수 15를 못박은 줄이 g09에 없고, guidance는 새 목록이다.
- AM-05: CAN-14·15와 :922·:939는 APPLY·ROLLBACK만 다루고 바뀌지 않는다.
- AM-07: REG-07 행 :1020·:1178과 같은 사실이다.
- AM-08~10: 새 path와 순서는 RESTORE·IMPORT에만 붙는다. APPLY·ROLLBACK 집합과 순서는 그대로다.
- AM-11~14: 조건이 정확 args라 일반 type 주입 행은 바뀌지 않는다.
- 관찰: :1475('ManagementObjectKind는 정확 … 여섯 Enum 값')·:1477은 '## 2026-11-27 D12' 증분 기록 절 안이다. 날짜가 붙은 과거 기록이라 고치지 않은 판단은 받아들일 만하다.
  - 다만 독자가 지금 규칙으로 읽을 수 있다. D12 절 끝에 'b-3a에서 9종으로 확장(§3 :819)' 한 줄 표시를 둘지 root가 정한다.
  - kind 개수 감사 행(test_management_wire_api)의 갱신은 b-3a 봉인 몫이다(r3 Q15). 이 패치에서 행 기대가 바뀌는 것은 없다.

4. 글
- 새 줄은 정본의 기존 꼴(쉼표 목록, 백틱 code, 짧은 단정문)을 따른다. 읽기 쉽다.

5. 운영
- git --no-optional-locks show/rev-parse/read-tree/apply --check만 썼다.
- 임시 index 하나를 이 폴더에서 만들고 지웠다. 쓰기는 이 폴더뿐이다.

## 문서 검토 r2(root 하위 문서 검토자 작성 원문, ACCEPTABLE S3 1)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — CANON-AM-G09 r2(pA, build/canon-am-g09/r2/, report fd7a0d5c) 재확인(root 하위 문서 검토자, D06, 최종 승인 아님)

산출(이 폴더): 없음(판독만). 임시 index는 만들어 쓰고 지웠다.

0. 기준과 적용
- sha256.txt가 모두 맞다. base/ 넷은 main 5ff8dd44 blob과 바이트가 같다(g04 a982870e, g05 d450858c, g09 3f9fa916, gs11 5d5b9a92).
- 이 폴더의 임시 index(read-tree 5ff8dd44)에서 'git apply --check --cached'가 네 패치 모두 통과했다(rc 0).
- 내 적용기로 5ff8dd44 blob에 패치를 적용한 결과가 patched/ 넷과 바이트가 같다. 줄 수는 보고와 같다: 1798→1799, 533→535, 2714→2717, 1360→1361.
- 바뀐 곳은 편집 위치뿐이다:
  - g09: 164, 167(+1), 819, 821, 825, 849, 879, 909 뒤 2줄, 931, 962, 1074
  - g04: 164 뒤 1줄
  - g05: 135 뒤 2줄, 307
  - gs11: 1115 뒤 1줄

1. 판정 r1 반영
- CANON-01 닫힘: 네 패치가 5ff8dd44 기준이다. gs11의 새 줄(AM-14)은 GF-14 예외 줄(1115행) 바로 뒤에 있다(patched 1112~1116행 직접 확인).
- CANON-02 닫힘:
  - AM-15 g09 :825: 'code/phase|None/disposition|None/guidance만 안전 표시(guidance는 §7 닫힌 guidance)', code 목록 끝에 MAINTENANCE_CONTROL_UNAVAILABLE·MAINTENANCE_PLAN_CHANGED
  - AM-16 :1074: 'code/phase/disposition/guidance(enum이름) 만표시'
  - 이제 §3 :825, :1074, §7 guidance 목록(AM-03), 세 닫힌 목록 문장(AM-11~14)이 서로 맞는다. g09 안의 'code/phase/disposition만' 꼴 표시 규칙은 이 두 곳뿐이다.
  - AM-16은 판정 r1 목록 밖이다. 그러나 a-3 판정 r2 R2-03('with the canonical :825 AM and :1074 display hygiene')과 설계 r6 :128('`:1074` 표시·로그는 code/phase/disposition/guidance만'), 판정 r6 Q-AM 전체 승인에 근거한다. 빼면 :1074가 새 :825와 어긋나므로 넣는 것이 맞다.
- AM-05 포함: OperationKind APPLY/ROLLBACK/RESTORE/IMPORT
- AM-01~13의 더한 줄은 r1과 글이 같다. r2에서 새로 생긴 + 줄은 AM-15·16 둘뿐이다.

2. 근거
- manifest 근거 73개의 sha256이 파일에서 다시 계산해 모두 맞다.
- AM-15 근거 원문 확인:
  - a-3 r2 R2-03
  - a-3 r5 R5-01: 'StateConflict(MAINTENANCE_CONTROL_UNAVAILABLE) … own closed code through the facade (canonical :825 AM in Q-AM)'
  - a-3 r6: Q-AM 전체 승인
  - rs05-literal.json: MaintenanceError, MAINTENANCE_PLAN_CHANGED, guidance NONE
  - a-3 r10
  - 설계 r6 :125·:127·:582

3. 지적
- CANON2-01(S3, 근거 하나 빠짐): root가 인용하라고 한 build/g-p09a/a3/rs05-literal-addendum-1.json(01:45:21Z, 'RS-05 also covers repair')이 manifest와 report에 없다.
  - pA의 패치·manifest(10:44:27 KST)와 보고(10:45:13 KST)는 이 추록(10:45:21 KST)보다 먼저 만들어졌다.
  - 정본 글은 code 목록만 바꾸므로 글 자체는 이 추록 때문에 바뀌지 않는다.
  - 공개 전에 AM-15 근거에 이 파일과 hash를 더한다. root 기록에 적어도 된다.

4. 기존 행 기대 불변
- g09 기준 blob에서 guidance·MAINTENANCE_CONTROL_UNAVAILABLE·MAINTENANCE_PLAN_CHANGED는 0회다. :825·:1074를 행 기대로 인용한 줄도 없다.
- 5ff8dd44의 tests에서 MaintenanceError의 phase·disposition 표시를 단언하는 줄도 찾지 못했다(git grep).
- AM-15·16은 허용 표시에 칸 하나와 code 둘을 더할 뿐이다. 기존 code 7개, phase·disposition, 금지 목록(rawpath/SQL/exception/secret)은 그대로다.
- 나머지는 r1 검토 §3 그대로 맞다.

5. 글
- 새 두 줄은 정본의 기존 꼴(붙여 쓴 :1074 문체 포함)을 따른다. 뜻이 분명하다.
- 남은 root 결정(:1475 D12 기록 절의 '여섯' 표시 한 줄)은 r1 관찰 그대로다.

6. 운영
- git --no-optional-locks show/read-tree/apply --check/grep만 썼다. 임시 index는 지웠다. 쓰기는 이 폴더뿐이다.

## 배정표 기록 RECORDS-R4 r4 작성자 보고(rcy-claude-pa) 원문

REVIEW_READY — 배정표 기록 RECORDS-R4 r4 갱신(rcy-claude-pa, root 배정 r530, 판정 `build/records-r4/decisions-r3.json` `359b0b23`)

- **바탕:** r3 `build/records-r4/r3/`(pB, 검토 ACCEPTABLE S3 0, `review-root/review.txt` `88480616`)
- **대상:** `docs/collaboration/assignments.md`, main `5ff8dd44` blob `1f007f8a`(r3와 같은 blob, 도구가 단언)
- 저장소 파일은 쓰지 않았다. 확인은 root 문서 검토자, 적용·commit은 root다. 자기 최종 승인 아님.

# RECORDS-R4 r4 — 근거

## 0. 산출(`build/records-r4/r4/`)

| 파일 | 내용 |
| --- | --- |
| `assignments.patch` | unified diff(문맥 3줄, LF), hunk 둘, 790 → **813줄**, 적용 결과 sha256 `3d0fca6e532d851e`, patch sha256 `eec9c88c147f7944` |
| `tools/derive_r4.py` | r3 도구(`../r3/tools/make_patch.py` `0ca6cb67`)에 정확 치환 51개(각 횟수 단언)를 적용해 r4 도구를 만든 기록. r3와의 차이는 이 파일 하나에 다 있다 |
| `tools/make_patch.py` | 파생된 r4 도구(904줄). 사실을 단언하고, patch를 쓰고, 빈 임시 저장소에서 `git apply --check`·`git apply`로 bytes를 대조한다 |

- **기준 시각:** fleet-events 1045행 `2026-12-27T01:52:01Z`(r530 배정 줄). 모든 진행 행이 이 시각으로 끝난다(도구 단언).
- **실행 결과:** "base 54f710df088781fc 790 -> new 3d0fca6e532d851e 813 patch eec9c88c147f7944 hunks 2 new rows 23"

## 1. 판정 r3 갱신 목록과 배정 r530 추가분

| 항목 | 반영 |
| --- | --- |
| MAIN-NEXT → **MAIN-5FF8DD44** | 자리표 행을 MAIN_MOVED 행으로 바꿨다(`5ff8dd4`, 2026-12-27T01:36:00Z, `build/orchestrator-resource/push-main-5ff8dd44.json`). 단위 넷, 사슬 머리 규칙, `5ff8dd44` 자기 CI 11/11, 중간 셋의 기록된 flake, 메시지 trailer 0·attribution 0·72자, 문서 검토 닫힘(정정 AL-01·R18-DR-01), tree `4fbdc75d`, ls-remote. MAIN_MOVED는 3이다 |
| 사슬 넷 PUSHED_MAIN | CI-SHARDS `b3178bf`·DEF-CI-FLAKE-R17 `c049ba0`·GF-14 `1c919eb`·DEF-CI-FLAKE-R18 `5ff8dd4`이 PUBLISH_PENDING에서 PUSHED_MAIN이 됐다. 꼬리 문장은 새 MAIN3(main `5ff8dd44` 포함, 사슬 머리 자기 CI 11/11). 옛 사슬 문장("main 공개 대기")은 없앴다. R18 행의 "자기 CI는 위 사슬 문장"은 "자기 CI 11/11 success(MAIN-5FF8DD44 행)"로 고쳤다 |
| TRG·WRITER 조건 충족 + writer r17 | 두 행 상태에 '사슬 착지 조건 충족(main `5ff8dd44`, 01:36:00Z) → 판정 writer r17'을 적었다. WRITER는 A~F HEAVY 끝까지 → r6을 `5ff8dd44` 위로 다시 자름(R18과 겹친 시험 둘 3-way, 충돌·풀이 기록) → 두 모듈 LF·CRLF와 해당 변이 하나씩 → pB 델타 재확인·문서 검토 → 공개. TRG는 `pyproject.toml`·conftest 3-way와 자기 작은 재실행. 근거 칸에 writer 판정 r17 `91da3c75`. 'HEAVY B 단계'(fleet-events 1039행) |
| GF-10 3-way 기준 | "공개 때 `1c919eb` 위 3-way" → "공개 때 main `5ff8dd44`(사슬 착지) 위 3-way" |
| UD 두 행 | "RECORDS-R4(main `f8a73fdf`, …)" → main `5ff8dd44`와 새 기준 시각(두 행, 도구 단언) |
| G-P09b | 봉인 다섯(b-4 01:23:51Z, PENDING 57행 블록; 판정 a3 r18: A3 봉인과 그 코드 조각 뒤 13행 열림, 막힘 57 → 44·실행 196 → 209). 열림: b-3b-R, b-2 추록 A1(r2 확인 S2 1 → 판정 r17 BA1-02, 행 78·변이 20). 판정 r16 문장에 'AM은 CANON-AM-G09로', r17 한 줄. 근거 칸에 판정 r17 `3abfd3ec`, b-4 봉인 기록, b-2 추록 A1 r2 확인 |
| A2B r11~r13 | 판정 a2b r11(b1 r3 ACCEPTABLE S3 1, b2 r2 ACCEPTABLE S3 0)·r12(정리 델타 수락, 지금 후보)·r13(공개 준비 조사, 공개 계획), 추록 r20 재확인 대기, a-2b2 HEAVY는 pA 다음 슬롯. 근거 칸에 r11~r13, 추록 r17~r20, 검토 둘, r3b 보고, 조사 보고, b2 r2 검토 |
| A3 r18~r20·추록 A3 봉인·RS-05 추록 1 | 추록 A3 봉인(01:45:21Z, 봉인 파일 A3 r2): 델타 RA-01~03, 정정 RA-04(A3R-13, a-3 S7 구현), RS-05 추록 1(repair도 같은 literal), b-4 기록. 역할 칸에 A3 r1·r2 확인. 근거 칸에 판정 a3 r18~r20, A3 r2, 두 확인, 봉인 기록, 추록 1 |
| A3-S1~S6 진행 | S1~S5 수락(a3 r19·r20; S5의 PlanChanged는 facade 감쌈 전까지 Exception 하위), S6 r2 S3 2(a3 r20: JSON 왕복 NOT_ISSUED 행, S6M-07 결정적 seam 행) → r3 보고 준비, S7(repair facade, r526·r527) 시작. 파일 칸은 S6 r3 `candidate.diff` 기준 |
| 새 행 CANON-AM-G09 | 진행 행 마지막. REVIEW_ACCEPTED(판정 r2 `256a3ba6`), 이 기록과 같은 문서 전용 공개 commit에 실림, AM 16 요약, r1 S2 둘 → r2, CANON2-01(AM-15 근거에 RS-05 추록 1, 공개 검토 문서에서). 근거 칸에 판정 r1·r2, 초안 r1·r2 보고, 검토 r1·r2 |
| 정정 R18-DR-01 | r3의 RECORDS-R4-ERRATA (5)를 그대로 싣는다(근거 `build/def-ci-flake-r18/decisions-publish.json`, 도구 단언: 메시지 원문 두 구절, 정정문 원문) |

## 2. 도구가 단언하는 것(r3에 더한 것)

- `git rev-parse main` = `5ff8dd44`. `5ff8dd44`·`f8a73fdf`·r3의 모든 기준이 `assignments.md` blob `1f007f8a`다.
- **사슬 착지:**
  - `b3178bf`·`c049ba0`·`1c919eb`·`5ff8dd4`는 main `5ff8dd44`의 조상이고 `f8a73fdf`의 조상은 아니다. `c95dab8`은 main 조상이 아니다.
  - "main에 있음"(PUSHED_MAIN)은 실제 main 조상만이다.
- **push 기록:** from `f8a73fdf`·to `5ff8dd44`·fast-forward·force 0, 단위 넷의 순서, '11/11 success', '01:36:00Z', 'ls-remote verified', 'tree 4fbdc75d'(실제 tree hash와 대조)
- **fleet-events 줄:** 1027(b-4 봉인 57행 PENDING), 1028(a2b r11), 1031·1032(a3 r18·r19), 1033(push, 11/11, 01:36:00Z), 1034(writer r17), 1036·1037(g-p09b r17, a2b r12), 1038(CANON S2 2, RECORDS r3 ACCEPTABLE), 1039(WRITER HEAVY B 단계), 1040(A3 봉인), 1043·1044(a3 r20, a2b r13), 1045(기준 시각, CANON r2, RECORDS r4). r3의 1026행 시각도 다시 단언한다
- **판정 원문:**
  - writer r17: rebase 문장, `pyproject.toml/conftest`, '5ff8dd44 위 공개'
  - g-p09b r17: '행 78, 변이 20'
  - a3 r18: '57 -> 44, 196 -> 209'
  - a3 r19: 'S1..S4 accepted', 'Exception (not ValueError)'
  - a3 r20: 'S1..S5 accepted', NOT_ISSUED, seam row
  - a2b r11: 'AG-02/AG-01/RG-01 kill them', 'next write 0'
  - a2b r12: 지금 후보
  - a2b r13: 'never ran in a HEAVY'
  - CANON r2: 'accepted for publish', CANON2-01, 공개 묶음
- **봉인 기록:** b-4 `sealed_at` 01:23:51Z, A3 `sealed_at` 01:45:21Z와 정정 RA-04, RS-05 추록 1의 'also covers repair', S6 r3 보고 머리 REVIEW_READY
- **결과:**
  - PUSHED_MAIN 증가 14(9 + TPOST + 사슬 넷), PUBLISH_PENDING 0, MAIN_MOVED 3
  - 'PLACEHOLDER'·'| MAIN-NEXT |'·'위 사슬 문장'·'`1c919eb` 위 3-way를 다시 본다'·'RECORDS-R4(main `f8a73fdf`' 모두 0
  - 'RECORDS-R4(main `5ff8dd44`' 둘
  - 새 행 안에 칸 구분 밖의 '|' 0
  - 행 ID마다 한 번(MAIN-5FF8DD44, CANON-AM-G09 포함), 모든 새 행 5칸
- **TRG·WRITER:** '사슬 착지 조건 충족'과 '판정 writer r17'이 있고 '공개는 사슬 착지 뒤'는 없다.
- r3의 단언(RECR4R2-01 표현, R18-DR-01 둘 이상, 진행 행에 '판정 대기' 0 등)은 그대로 유지된다.
- 인용 `build/` hash는 모두 파일에서 계산한다(행 안 표기는 앞 8자리).

## 3. r3 적용본과 r4 적용본의 차이(행 단위)

- **바뀐 행 15:**

  | 묶음 | 행 |
  | --- | --- |
  | 사슬 넷 | CI-SHARDS, DEF-CI-FLAKE-R17, GF-14, DEF-CI-FLAKE-R18 |
  | 진행 | G-P09a-A2B, G-P09a-A3, GF-10, TEST-RESIDUAL-GUARD, DEF-WRITER-THROUGHPUT, G-P09b, G-P09a-A3-S1 |
  | UD | UD-INSPECTOR-01, UD-CONSENT-SCOPE-01 |
  | 기준 시각만 | UI-STALE-WARNING, G09A-G1U-CLS |

- **바뀐 행 ID:** MAIN-NEXT가 빠지고 MAIN-5FF8DD44가 들어갔다. 새 행은 CANON-AM-G09다.
- 그 밖의 행은 r3와 byte가 같다(scratch에서 두 패치를 같은 blob에 적용해 비교, 판독 뒤 지움).

## 4. 적용 때 root가 다시 볼 것

- **기준 시각(01:52:01Z) 뒤의 사건:**
  - WRITER·TRG의 `5ff8dd44` 재자름과 재실행
  - a-2b r20 재확인
  - a-3 S6 r3 검토·S7
  - b-2 추록 A1 r3
  - CANON-AM-G09·이 기록의 공개 commit 자체
- **CANON-AM-G09 행:** 공개 commit에 실리면 상태를 그 commit으로 바꿀지 root가 정한다. 지금은 REVIEW_ACCEPTED와 '같은 공개 commit에 실림'이다.
- **G09A-G1U-CLS 행:** HEAVY 계획 문장 'main `f8a73fdf` rebase 확인'은 r3 문장 그대로 두었다. 배정 목록 밖이다. 지금 main은 `5ff8dd44`이니, 고칠지 root가 정한다.

## 5. 운영

- **판독(경로 지정):**
  - r3 폴더(보고·도구), 판정 r3
  - push 기록, fleet-events(단일 파일)
  - 각 판정·봉인 기록 JSON(writer r17, g-p09b r17, a3 r18~r20, A3 봉인, RS-05 추록 1, a2b r11~r13, CANON r1·r2)
  - a-3 조각 보고 머리
  - `git --no-optional-locks`(rev-parse·log·show·merge-base)
- **실행:** 도구 둘(파생, 생성). 생성 도구가 빈 임시 저장소에서 `git apply`를 돌리고 지웠다. pytest·네트워크는 0이다.
- **0인 것:** Git 쓰기(저장소), 자동 메모리 쓰기, `build/` 재귀 검색, 하위 에이전트
- **쓰기:** `build/records-r4/r4/`뿐이다(scratch 비교는 세션 scratchpad에서 하고 지웠다). r3·r2·r1 폴더는 그대로 둔다.

## 배정표 기록 검토 r4(root 하위 문서 검토자 작성 원문, ACCEPTABLE S3 0)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — RECORDS-R4 r4(pA, build/records-r4/r4/, patch eec9c88c, report 54a487aa) 재확인(root 하위 문서 검토자, D06, 최종 승인 아님)

산출(이 폴더): assignments.applied.md(적용 결과), rows.txt(r3 대비 표시와 칸별 펼침), check_rows.py·check_rows.out(main 5ff8dd44). 임시 index는 만들어 쓰고 지웠다.

0. 적용
- sha256.txt가 모두 맞다. 5ff8dd44의 배정표 blob은 1f007f8a다.
- 이 폴더의 임시 index(read-tree 5ff8dd44)에서 'git apply --check --cached'가 통과했다. 결과는 sha256 3d0fca6e532d851e, 813줄로 보고와 같다.
- r3 대비:
  - 그대로 14행: 70행, PUSHED_MAIN 10, MAIN 둘, 정정
  - 바뀐 행 15: 사슬 넷, 진행 아홉, UD 둘
  - MAIN-NEXT는 빠지고 MAIN-5FF8DD44가 들어갔다. CANON-AM-G09가 새로 들어갔다.
- 모든 행이 5칸이고, ID는 한 번씩만 나온다.

1. 판정 r3 목록 반영(모두 있음)
- MAIN-5FF8DD44: push 기록 d85f1fd4와 문장 하나하나 맞는다.
  - MAIN_MOVED(`5ff8dd4`) 01:36:00Z, fast-forward f8a73fdf → 5ff8dd44
  - 단위 넷과 그 순서, 관문(사슬 머리 규칙, 11 job 모두 success)
  - 중간 셋의 기록된 flake(r17·r18)
  - 메시지 trailer 0·attribution 0·72자, 문서 검토 닫힘(AL-01, R18-DR-01)
  - tree 4fbdc75d(5ff8dd44^{tree}와 같음), ls-remote, 로컬 ff-only
- 사슬 넷 → PUSHED_MAIN:
  - 네 commit(b3178bf, c049ba0, 1c919eb, 5ff8dd4)이 모두 main 5ff8dd44의 조상이다. 제목, 날짜, 부모, 파일, branch, publish 결과가 git과 맞는다.
  - 꼬리 문장은 'main 5ff8dd44에 포함(…, push 기록 d85f1fd4). CI: 사슬 머리 11/11, 중간 실패는 기록된 flake'로 바뀌었다.
  - '공개 대기'·'PLACEHOLDER'·'위 사슬 문장'은 0회다. PUBLISH_PENDING은 0, MAIN_MOVED는 3이다.
- TRG·WRITER: '사슬 착지 조건 충족(main 5ff8dd44, 01:36:00Z) → 판정 writer r17'.
  - WRITER: A~F와 TRG 변이는 끝까지, r6을 5ff8dd44 위로 3-way(R18과 겹친 시험 둘), 두 모듈 LF·CRLF와 해당 변이 다시, pB 델타 재확인, 공개
  - TRG: pyproject·conftest 3-way와 작은 재실행
  - 둘 다 writer r17 원문과 같다.
- GF-10: '공개 때 main 5ff8dd44(사슬 착지) 위 3-way'
- UD 두 행: 'RECORDS-R4(main 5ff8dd44, 2026-12-27T01:52:01Z)'
- 판정 원문과 맞는 행:
  - G-P09b: b-4 봉인 01:23:51Z(PENDING 57), g-p09b r17 BA1-02('rows 78, mutants 20')
  - A2B: a2b r11·r12·r13. r13은 r3b가 5ff8dd44 + WRITER 위로 합쳐지고, GF-14와 함께 도는 a-2b1 줄은 HEAVY에서 돈 적이 없다는 내용이다.
  - A3: a3 r18~r20, 추록 A3 봉인 01:45:21Z, RS-05 추록 1('also covers repair')
  - A3-S1: S1~S5 수락(a3 r19·r20), S6 r2 S3 2 → r3 REVIEW_READY, S7 시작
- 정정 R18-DR-01은 r3 그대로 실려 있다(공개 판정 원문과 같음).

2. hash와 main
- hash 298개가 파일과 git에서 다시 계산해 모두 맞다.
  - 도구가 271개를 계산했다.
  - 경로 없이 적힌 27개는 따로 확인했다: a3 r14~r20, g-p09b r8~r17, a2b r10, writer r15~r17, r15·추록, gf02 r2~r4, tree 4fbdc75d. 이 가운데 새로 나온 것은 a3 r18 52e55b5f·r19 3aa87b79·r20 39b2c727, g-p09b r17 3abfd3ec, writer r17 91da3c75다.
- main 조상: PUSHED_MAIN 14행(옛 10 + 사슬 넷)이 모두 5ff8dd44의 조상이다. 버린 c95dab89·9faab91a는 조상이 아니다.

3. 'main에 있음' 앞지름 검사
- CANON-AM-G09 행 상태는 'REVIEW_ACCEPTED — … 이 배정표 갱신(RECORDS-R4)과 같은 문서 전용 공개 commit에 실린다'다. 'main에 있음'이라고 쓰지 않았다.
  - 그 commit 안에서 읽어도 맞는 글이다.
  - 'CANON2-01: AM-15 근거에 RS-05 추록 1을 공개 검토 문서에서 더함'도 같은 commit의 검토 기록이 할 일과 맞다(CANON 판정 r2).
- 그 밖에 기준 시각 01:52:01Z(fleet 1045행) 뒤 사실을 앞서 적은 곳은 없다.

4. 관찰(차단 아님)
- G09A-G1U-CLS 행의 HEAVY 계획 'main f8a73fdf rebase 확인'은 g1u 판정 r4의 항목 이름이다. HEAVY가 아직 돌지 않았으므로 실제 대상은 이제 main 5ff8dd44다. pA §4가 root 결정으로 남겼다. 고친다면 '(지금 main 5ff8dd44)'를 덧붙이면 된다.
- CANON-AM-G09 행 파일 칸은 정본 넷만 적는다. 공개 commit에는 docs/reviews/canon-am-g09-review.md도 실린다. 다른 단위 행 꼴('정확N')로 맞출지는 root가 공개 때 정한다.

5. 적용 때 낡을 행(01:52:01Z 뒤)
- G-P09a-A3·A3-S1: a3 판정 r21(02:01:51Z).
  - Q-3: ui/main.py 두 처리기 함께 유지 병합을 a-2b 공개 전까지 후보 stack에서 허용
  - Q-1·Q-2: 봉인 검토자에게
  - S7b는 Q-1을 기다림
  - S6 r3·S7a는 코드 검토자에게
- G-P09a-A2B: pA a-2b2 HEAVY 준비(r532)
- G-P09b: b-2 S1 검토자 배정(r532)
- CANON-AM-G09와 이 기록: 공개 commit 자체의 sha와 시각

6. 운영
- 읽기만 했다(경로 지정, git --no-optional-locks). 임시 index 하나를 이 폴더에서 만들고 지웠다. 쓰기는 이 폴더뿐이다.
