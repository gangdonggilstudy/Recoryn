# CANON-AM-G09 r4·RECORDS-R5 검토 기록

- 단위: root가 승인한 정본 추가(AM) 셋을 `docs/testing/g09-migration-backup-cases.md`에 넣고, 같은 commit에서 배정표 기록(RECORDS-R5)을 main `13583c8` 기준으로 갱신한다. 문서만 바꾼다. 작성 rcy-claude-pa(정본 추가 r3·r4, 배정표 r1·r1b), 비작성자 검토 root 하위 문서 검토자, 공개 root rcy-claude04.
- 정본 추가: AM-17 §5.2 삭제 이력·건강 기록 digest 정의(a-3 추록 A4-8 범위; 서명·open mode·spy 없음), AM-19 유지보수 오류 표시의 code 목록(§3, 9개)과 §7 폐쇄 code(18개)의 관계 한 줄, AM-21 plan 입력 core와 결과 target의 두 digest 칸이 §5.2를 가리킴. 기존 행의 기대는 바뀌지 않는다.
- 뺀 것: AM-18(X-API-02 기대 변경)은 문서 검토 r3 CANON3-01(S2)에 따라 뺐다. 그 행은 호출자가 만든 위조 intent(NOT_ISSUED)라 예상치 못한 오류 길로 남는다(a-3 판정 r23). root 기록 RS-05 추록 3이 추록 2의 'X-API-02' 표현을 정상 흐름의 VOIDED·NOT_APPROVED 거부로 바로잡았다. AM-20(저장소 층 MAINTENANCE_AUTHORITY_INVALID)은 a-2b1 공개 뒤 묶음으로 미뤘다.
- 배정표: main 이동 행(`13583c8`), G-P09b 여섯 단위와 a-3 추록 A2~A4 봉인, 그 뒤 판정, 원본 rollback journal 복사 공통 판정 r1·r2, 탐침과 A2A-INSPECT-JOURNAL 범위. 문서 검토 r1b RECR5-01(S3)에 따라 CANON-AM-G09 행의 역할 칸에 초안·검토 r3·r4를, 범위 칸에 r4(AM-17·19·21, 1파일, 기준 `13583c88`)를 root가 공개 때 더했다.
- 부모: `13583c88`. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮긴다.
- 근거:
  - `build/canon-am-g09/decisions-r3.json` `9bbeb10d01f6efec`
  - `build/canon-am-g09/decisions-r4.json` `c375d66cd2af61c4`
  - `build/g-p09a/a3/rs05-literal-addendum-3.json` `75d13d5b6392252b`
  - `build/records-r5/decisions-r1.json` `62413b166cd8fd9c`
  - `build/canon-am-g09/r4/work/manifest.json` `77004d1efa294631`
  - `build/orchestrator-resource/push-main-13583c88.json` `5d017bc7fb9cc76e`
  - 공개 `docs/testing/g09-migration-backup-cases.md` `97fde68b48d6fb29`
  - 공개 `docs/collaboration/assignments.md` `5f51ec413bda2453`

## CANON-AM-G09 r3 작성자 보고(rcy-claude-pa) 원문

**CANON-AM-G09 r3 초안(rcy-claude-pa, root 배정 r534 + 입력 r536·r541·r544). 다음 정본 추가 묶음이다. CANON r2는 다시 열지 않는다. 정본 파일은 바꾸지 않았다. 자기 최종 승인 아님. 확인은 root 문서 검토자다.**

# CANON-AM-G09 r3

## 1. 기준과 상태

- **main:** 지금 `5ff8dd44`이고, CANON r2는 아직 공개되지 않았다.
- **기준 bytes:** 배정대로 공개 후보 `build/canon-am-g09/publish/candidate/docs/testing/g09-migration-backup-cases.md`(sha256 `abf7a68d526aa208`, 2717줄)를 썼다. r2 `patched/`와 byte가 같음을 도구가 단언한다.
- **행 번호:** 모두 이 공개 후보 기준이다. CANON r2가 공개되면 같은 bytes가 main에 오므로 번호도 그대로다.
- **대상:** g09 하나다. 본 패치 결과는 2717 → 2731줄이고, 선택 AM-20을 더해도 2731줄이다.
- **§5.2(AM-17)를 옮겼다(입력 r544).**
  - 근거: a-3 추록 A4 봉인(`seal/seal-addendum-A4.json` `e41a775a`, 2026-12-27T02:31:25Z, 봉인 파일 `addendum-A4/r2/seal-addendum-a4.md` `89e32892`), 판정 a-3 r24 `ad570b5a`
  - 범위: A4-8 그대로다. 정의(A4-1·A4-2)에서 다음만 옮겼다.
    - object 모양(exact keys)
    - 정렬(row canonical bytes, 이름 UTF-8 bytes)
    - NULL(component 없음, 빈 표는 NULL 아님, component 없으면 journal을 읽지 않음)
    - UNKNOWN(구조 (a)~(c))과 일시 읽기 실패의 분류와 우선순위
    - 제외 칸(경로·mtime·ctime·크기·identity·속성)
    - health tag·`component`·table 셋, `sqlite_sequence` 칸 없음, AUTOINCREMENT 거부
  - **옮기지 않은 것(A4-8 "옮기지 않는 것"):** Python 서명, 오류 이름 문자열, open mode, spy, 시험 seam, 전제의 내부 오류 이름. 도구가 §5.2에 `deletion_digest(`·`connection`·`DELETION_EVIDENCE`·`COMPONENT_SEQUENCE`·`` `rb` ``·`spy`·줄 번호 표기가 0임을 단언한다.
  - **분류의 정본 길:** 입력 r544의 "구조 원인 → `:1068`, 읽기 실패 → `:1067`"은 5ff8dd44 번호다(공개 후보에서는 `:1071`·`:1070`). 정본 글에서는 낡을 줄 번호 대신 `## 8. 오류·결과` 표의 행 이름(`managedtyped 손상/필수자료유실`, `read/coherentcut/예산불명`)으로 가리켰다. 두 이름이 문서에서 각각 한 번만 나옴을 도구가 단언한다.
  - 내부 오류 이름(`DELETION_EVIDENCE_UNREADABLE`)은 A4-8이 옮기지 않는 '오류 이름 문자열'이라 글로만 적었다("UNKNOWN과 다른 내부 판정", "새 사용자 닫힌 code는 없다").
- **AM-21(A4-8 `:901`·`:908` 칸 설명):** INPUT core 줄(후보 `:902`)과 output/target 줄(후보 `:909`) 끝에 A4-8 문장 "`deletion_digest`=§5.2 deletion evidence, `health_digest`=§5.2 component data(`capture.health`)"를 더했다. NULL 표 행(A4-8의 `:925`는 5ff8dd44 번호, 후보 `:928` `nonapplicable media/deletion/health`)은 그대로다(A4-8).

## 2. 편집(본 패치 AM-17·21·18·19, 선택 AM-20)

| ID | 자리(후보 행) | 내용 | 근거(파일 `hash`) |
|---|---|---|---|
| AM-17 | `:994` 뒤, `## 6. 실제 registry…` 앞 | 새 절 `### 5.2 deletion·health digest`(머리 한 문단 + deletion evidence 여섯 줄 + component data 한 줄, 위 §1 범위) | A4 봉인 `e41a775a`, A4 r2 `89e32892` A4-1·A4-2·A4-8, 판정 a-3 r24 `ad570b5a`·r22 `81debb92` |
| AM-21 | `:902`·`:909` | INPUT core·output/target 줄 끝에 두 digest가 §5.2를 가리키는 문장 | A4 r2 A4-8 |
| AM-18 | `:1363` X-API-02 행 기대 칸 | `Approval refused` → `Approval refused (MaintenanceError MAINTENANCE_PLAN_CHANGED, guidance NONE)`. 나머지 칸은 그대로 | a-3 판정 r22 `81debb92` Q-2 (가), `rs05-literal-addendum-2.json` `570aba9d`("no new closed code"), `rs05-literal.json` `087e617c` |
| AM-19 | `:168`(닫힌 guidance 줄) 뒤 새 줄 | 두 code 목록의 관계(아래 §3) | a-3 판정 r23 `f8754d7f` canon note, 검토 관찰 7 `impl/r7/review-root/review.md` `1eb41dd6`, CANON 판정 r2 `256a3ba6` |
| AM-20(선택) | `:880` 권한 문단 끝(본 패치 뒤 `:881`) | store 층 `MAINTENANCE_AUTHORITY_INVALID` 한 문장(아래 §4). 승인은 root 몫이라 본 패치 위에 따로 얹는 패치로 냈다 | 판정 a2b r5 `b0db651a` R7-5, a-2b1 공개 기록 초안 `30ced45e` 남은 위험 |

- **AM-18:** 행 ID·node·입력·domain 칸은 그대로다. 기대 칸에 code·guidance만 더했다. a-3 쪽 시험 단언은 a-3 구현의 몫이다(판정 r22 Q-2: facade의 `ApprovalRefused`는 MaintenanceError 하위 type).

## 3. AM-19: 두 code 목록의 관계(입력 r536)

- 도구가 기준의 두 줄(`:167` 폐쇄 코드, `:826` MaintenanceError code)을 읽어 집합을 계산하고 단언한다. 18개·9개이고 각각 중복은 0이다.

| 묶음 | code |
|---|---|
| 겹침 8 | MIGRATION_REQUIRED, UNSUPPORTED_SCHEMA, SCHEMA_COMPONENT_MISMATCH, MAINTENANCE_BUSY, DB_BUSY, MAINTENANCE_RESUME_REQUIRED, MIGRATION_ROLLBACK_UNSAFE, MAINTENANCE_PLAN_CHANGED |
| MaintenanceError에만 1 | MAINTENANCE_CONTROL_UNAVAILABLE |
| 폐쇄 코드에만 10 | BACKUP_INCOMPLETE, BACKUP_VERIFY_FAILED, UNSUPPORTED_IMPORT_FORMAT, RESTORE_DELETE_HISTORY_UNKNOWN, RESTORE_LEDGER_UNRESOLVED, RESTORE_KEY_RELINK_REQUIRED, RESTORE_AUTHORITY_REQUIRED, RESTORE_GRANT_INACTIVE, BACKUP_LOCATION_REFUSED, RESTORE_STATE_CHANGED |

- **표현:** `:826`은 "유지보수 facade가 `MaintenanceError`로 내는 값", `:167`은 "UI·CLI에 보이는 유지보수·backup·복원·가져오기 code"라고 적었다.
  - 입력의 예시는 "사용자에게 보이는 … code 전체"였다. 그러나 MAINTENANCE_CONTROL_UNAVAILABLE은 `:167`에 없으면서 CLI `code` 칸에는 나온다(CANON r2 AM-11~14의 Q-B4-12 문장).
  - 그래서 '전체'라고 쓰지 않고, 그 code 옆에 그 사실을 적었다.
- **폐쇄 코드에만 있는 10:** "backup·복원·가져오기·권위 연결의 결과·보류·거부 code"라고만 적고 예외형은 단정하지 않았다.
  - RESTORE_STATE_CHANGED는 `SecurityError`다(b-3b-A 설계 r4 `:144`).
  - BACKUP_*·UNSUPPORTED_IMPORT_FORMAT은 guidance와 함께 나간다(b-2 설계 r2 `:273-277`, b-3a 설계 r2 `:125`).
- **root 질문:** MAINTENANCE_CONTROL_UNAVAILABLE을 §7 폐쇄 코드의 19번째로 넣을지. 넣으면 봉인된 b-4 `AM_CODES`·CT 표(18)가 바뀐다. 이번 줄은 지금 사실만 적었다.

## 4. `MAINTENANCE_AUTHORITY_INVALID` 판단(배정 r534 (3))

- **사실:**
  - store 층(`storage/_coordination.py`)의 권위 API가 내는 거부다. 같은 field 사본, 옛 root epoch 객체, 다른 key나 놓은 X로의 header 쓰기, cut guard 오용, CLOSED가 아닌 key의 재개 근거에서 `ValidationError(("MAINTENANCE_AUTHORITY_INVALID",))`를 낸다.
  - private API를 위조·오용할 때만 닿는다. 정상 사용자 흐름에서는 0이다. a-2b 봉인 행은 손 literal로 이 값을 단언한다.
  - `MaintenanceError`가 아니고, UI·CLI 폐쇄 code로 내는 자리도 없다.
- **판단:**
  - §7 폐쇄 코드와 §3 `MaintenanceError` code 목록에는 **필요 없다.** 넣으면 b-4 `AM_CODES`(18)·CT 표와 a-3 code 9가 바뀐다.
  - 판정 a2b r5 R7-5가 store 층 세 code를 정본 AM 대상으로 적었다. 둘(`MAINTENANCE_RESUME_REQUIRED`·`MAINTENANCE_CONTROL_UNAVAILABLE`)은 CANON r2의 `:826`과 Q-B4-12 문장에 들어갔고, 이것만 남았다.
  - 그래서 **code 목록이 아니라 권한 문단의 한 문장**(AM-20 초안)을 권한다. 승인은 root 몫이다. 넣지 않으면 a-2b1 공개 기록의 남은 위험 줄을 "정본 code 목록 불필요"로 닫으면 된다.

## 5. 기존 행 기대 대조

| AM | 확인 | 결과 |
|---|---|---|
| AM-17 | 새 절이다. §4 NULL 표(`:928` "nonapplicable … NULL")와 같은 뜻이다. `## 8. 오류·결과` 표 두 행은 글을 바꾸지 않고 가리키기만 한다. 행·변이는 a-3 추록 A4(A4R-01~15, A4M-01~18 + A3M-16) 몫이다 | 기존 행 불변 |
| AM-21 | 두 객체 줄의 key 목록은 그대로이고, 칸 설명 문장만 더했다 | 불변 |
| AM-18 | X-API-02 행의 기대 칸만 좁혔다(code·guidance). 새 닫힌 code는 0이다 | 이 행의 단언이 더 구체적이 된다(판정 r22 Q-2 승인). 다른 행은 그대로다 |
| AM-19 | 목록 두 줄은 그대로이고, 관계 문장만 더했다 | 불변 |
| AM-20 | 문단에 문장 하나를 더했다. code 목록은 그대로다 | 불변 |

## 6. 검증

- **도구 `tools/make_am_r3.py`가 단언하는 것:**
  - main = `5ff8dd44`이고, 공개 후보 = r2 patched다.
  - 판정 r22·r23과 RS-05 추록 2의 원문 구절
  - 두 code 목록의 개수·집합
  - 편집마다 원문 조각이 꼭 한 번 나온다.
  - A4 봉인 기록의 시각·파일 hash, A4-8의 '옮기지 않는 것' 문장, 판정 r24 원문 구절
  - §5.2 제목이 하나이고, A4-8 금지어(서명·오류 이름·open mode·spy·줄 번호)가 0이다.
  - `## 8. 오류·결과` 표의 두 행 이름이 각각 한 번이다.
- **재현:** 기준 사본에 `patch -p1`로 본 패치를 적용하면 `patched/…md`와 byte가 같다. 그 위에 선택 패치를 적용하면 `…with-AM-20.md`와 같다.

## 7. 산출(`build/canon-am-g09/r3/`)

| 파일 | 내용 |
|---|---|
| `patches/g09-migration-backup-cases.patch` | AM-17·21·18·19(56줄) |
| `patches/optional-AM-20-on-top.patch` | AM-20(본 패치 위, 11줄) |
| `patched/g09-migration-backup-cases.md` | r3 결과(`b4a35b383e587967`) |
| `patched/g09-migration-backup-cases.with-AM-20.md` | AM-20까지(`46182b302dd2d207`) |
| `base/g09-migration-backup-cases.md` | 기준(공개 후보 bytes) |
| `work/manifest.json` | 편집·기준 행·근거 hash·두 목록 집합 |
| `tools/make_am_r3.py` | 생성 도구 |
| `sha256.txt` | sha256 |

- **기록:** 도구에 §5.2를 넣는 첫 시도는 heredoc의 백슬래시 처리로 도구 파일의 문자열이 깨져 구문 오류로 멈췄다(산출 쓰기 전). 깨진 구간을 Write 도구로 쓴 수리 스크립트로 바꾸고 다시 생성했다.

## 문서 검토 r3(root 하위 문서 검토자 작성 원문, CHANGES_REQUESTED S2 1)

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 0 — CANON-AM-G09 r3(pA, build/canon-am-g09/r3/, report ef46936b) 비작성자 검토(root 하위 문서 검토자, D06, 최종 승인 아님)

산출(이 폴더): 이 파일뿐. 임시 index는 만들어 쓰고 지웠다(아래 §5 공개 하나).

0. 기준과 적용
- sha256.txt가 모두 맞다.
- base/g09는 main 13583c88의 g09 blob(abf7a68d)과 바이트가 같다. pA가 쓴 'CANON r2 공개 후보 bytes'가 지금 main과 같으므로 행 번호도 그대로 맞다.
- 임시 index(read-tree 13583c88)에서 본 패치 'apply --check --cached'가 통과했고, 그 위에 선택 AM-20 패치도 --check를 통과했다.
- patched/g09의 blob id(3c76495e1)가 임시 index에 적용한 결과와 같다. sha256 b4a35b38, 2731줄, CR 0이다.
- 바뀐 곳은 넷뿐이다: :168 뒤 1줄(AM-19), :902·:909(AM-21), :994 뒤 새 §5.2(AM-17), X-API-02 행(AM-18).

1. 근거 대조
- AM-17 §5.2: 봉인 A4 r2(89e32892, 봉인 기록 e41a775a 02:31:25Z) A4-1·A4-2의 정의를, A4-8과 판정 r24 'CANON r3' 범위 그대로 옮겼다.
  - 옮긴 것: object 모양, 정렬, NULL, UNKNOWN 구조 (a)~(c), 일시 읽기 실패 분류와 우선순위, 제외 칸, health tag·component·table 셋, sqlite_sequence 없음, AUTOINCREMENT 거부
  - 뜻을 하나씩 대조했고 빠지거나 넓어진 데가 없다.
  - 서명, 오류 이름 문자열(DELETION_EVIDENCE_*, COMPONENT_SEQUENCE_*), open mode, spy, seam은 들어가지 않았다.
  - 분류의 길은 §8 결과 표 행 이름 둘로 가리킨다. 판정 r24('C0 maps it per canonical :1067 … MAINTENANCE_BUSY … RESUME_REQUIRED + actual disposition', 구조 원인은 J CORRUPT_OR_INCOMPLETE)와 맞다. 두 행 이름은 문서에 한 번씩 나온다(13583c88 :1070·:1071).
  - 'lstat'·'SHA256' 같은 말은 정본이 이미 쓰는 수준이다(정본에 lstat·fstat·O_CREAT 15회). 구현 낱말로 보지 않는다.
- AM-21: A4-8 문장('`deletion_digest`=§5.2 deletion evidence, `health_digest`=§5.2 component data(`capture.health`)')을 그대로 붙였다. NULL 표(:928)는 그대로다.
- AM-19: 판정 r23 'canon note'(:826 9개와 §7 :166 18개의 관계 한 줄)와 맞는다.
  - 집합을 직접 계산했다: 겹침 8, MaintenanceError에만 MAINTENANCE_CONTROL_UNAVAILABLE, 폐쇄 코드에만 10. 문장의 나열과 같다.
  - MAINTENANCE_CONTROL_UNAVAILABLE이 CLI code 칸에 나온다는 설명은 CANON r2 Q-B4-12 문장과 맞는다.
- AM-20(선택): 문장 'store 층 `ValidationError("MAINTENANCE_AUTHORITY_INVALID")` … 프로그램 결함 경로'는 a-2b1 후보 코드(b1/r3 _coordination.py :720·:738·:832·:951·:955 `raise ValidationError(_AUTHORITY_INVALID)`)와 a2b r5 R7-5에 맞는다.
  - a-2b1이 아직 main에 없다. 그래서 넣는다면 a-2b1 공개와 같은 때가 자연스럽다.
  - 넣을지는 root가 정한다. 막지 않는다.

2. 지적
- CANON3-01(S2, AM-18이 root의 뒤 판정·구현과 어긋남): X-API-02 행 기대를 'Approval refused (MaintenanceError MAINTENANCE_PLAN_CHANGED, guidance NONE)'로 바꾸는 근거는 rs05-literal-addendum-2.json(02:05:37Z: 'the issuer approval refusal (canonical X-API-02) also carries MaintenanceError MAINTENANCE_PLAN_CHANGED / guidance NONE')과 판정 r22 Q-2다. 그런데 다음 기록들과 맞지 않는다.
  - X-API-02 행의 분할은 'Caller-created same-field intent but no issuing facade approval slot'이다. 곧 호출자가 같은 필드로 만든, 발급되지 않은 intent이고 NOT_ISSUED 경우다(S6·S7a 행 S6-JSON·S7A-COPY와 같은 부류).
  - 뒤의 판정 a3 r23(02:07:21Z)은 'VOIDED → MAINTENANCE_PLAN_CHANGED / NONE; NOT_APPROVED → MAINTENANCE_PLAN_CHANGED / NONE; NOT_ISSUED (forged/rebuilt) stays an unexpected-error path'라고 정했다.
  - 수락된 S7c1(impl/r8 보고 표 'NOT_ISSUED | 그대로(`:1077` unexpected)', 검토 'NOT_ISSUED → migration `ApprovalRefused` 그대로(MaintenanceError 아님)', 변이 S7C1M-05 KILLED)도 그렇게 구현됐다.
  - 따라서 AM-18을 그대로 공개하면, 정본 X-API-02 행이 구현·판정과 반대인 기대(MaintenanceError)를 적게 된다.
  - AM-18은 기존 행 기대를 바꾸는 유일한 편집이기도 하다.
  - root가 둘 중 하나로 정해야 한다:
    - (가) X-API-02(위조 intent)는 'Approval refused'(unexpected, MaintenanceError 아님) 그대로 두고 AM-18을 뺀다. addendum-2의 'canonical X-API-02' 표현은 'issuer의 VOIDED·NOT_APPROVED 거부'로 정정한다. 그 code는 해당 행(있다면)이나 b-4 :307 쪽에 적는다.
    - (나) addendum-2를 유지하고 NOT_ISSUED도 MAINTENANCE_PLAN_CHANGED로 바꾼다. 이 경우 r23과 S7c1을 고쳐야 한다.
  - pA는 root 입력(r22 Q-2, addendum-2)을 그대로 따랐으므로 작성 잘못은 아니다. 기록끼리의 충돌이다.

3. 기존 행 기대
- AM-17·19·21(과 선택 AM-20)은 문장·절을 더할 뿐이다. key 목록, code 목록, NULL 표, §8 표의 글은 그대로다.
- AM-18만 X-API-02 행 기대를 바꾼다(위 CANON3-01).

4. 글
- 새 §5.2는 길지만 정본의 기존 꼴(짧은 단정문, 백틱 key, 괄호 보충)을 따르고 뜻이 분명하다.
- 내부 오류 이름을 '내부 판정'으로 바꿔 쓴 것도 A4-8의 '옮기지 않는 것'에 맞다.

5. 운영
- git --no-optional-locks show/read-tree/apply/hash-object(쓰기 없는 계산)를 썼다. 임시 index는 이 폴더에 만들고 지웠다.
- 공개: AM-20 패치를 본 패치 위에서 --check하려고 임시 index에 본 패치를 --cached로 실제 적용했다. 이때 참조 없는 loose blob 하나(3c76495e1…, patched/g09와 같은 내용)가 저장소 object 저장소에 생겼다. ref·작업 tree·실제 index는 건드리지 않았고, git gc 때 사라진다.
- 쓰기는 이 폴더뿐이다.

## CANON-AM-G09 r4 작성자 보고(rcy-claude-pa) 원문

**CANON-AM-G09 r4(rcy-claude-pa, root 판정 r552 = `build/canon-am-g09/decisions-r3.json` `9bbeb10d`).** r3(검토 `r3/review-root/review.txt` `88166dec`, CHANGES_REQUESTED S2 1)에서 AM-18을 빼고, 선택 AM-20을 보류했다. 정본 파일은 바꾸지 않았다. 확인은 같은 root 문서 검토자다. 자기 최종 승인 아님.

# CANON-AM-G09 r4

## 1. 기준

- **main `13583c88`**(CANON r2 공개 뒤)의 g09 blob을 직접 읽는다(`git show`).
  - sha256 `abf7a68d526aa208`, 2717줄이다.
  - r3 기준 bytes(공개 후보)와 같음을 도구가 단언한다. 그래서 r3의 행 번호가 그대로다.

## 2. 편집(판정 r3에서 수락된 셋)

| ID | 자리(main 행) | 내용 | 근거(파일 `hash`) |
|---|---|---|---|
| AM-17 | `:994` 뒤, `## 6. 실제 registry…` 앞 | 새 절 `### 5.2 deletion·health digest`(A4-8 범위). r3와 글자가 같다 | A4 봉인 `e41a775a`, A4 r2 `89e32892`, a-3 판정 r24 `ad570b5a`·r22 `81debb92`, CANON 판정 r3 `9bbeb10d` |
| AM-21 | `:902`·`:909` | INPUT core·output/target 줄 끝에 두 digest가 §5.2를 가리키는 A4-8 문장. r3와 같다 | A4 r2 A4-8, 판정 r3 |
| AM-19 | `:168`(닫힌 guidance 줄) 뒤 새 줄 | 두 code 목록의 관계(겹침 8, MaintenanceError만 1, 폐쇄 코드만 10). r3와 같다 | a-3 판정 r23 `f8754d7f`, 검토 `1eb41dd6`, CANON 판정 r2 `256a3ba6`·r3 |

- **뺀 것: AM-18(판정 r3 CANON3-01 (가)).**
  - X-API-02 행은 그대로다(`Approval refused; C1/image/DDL/namespace mutation0`). 위조 intent = NOT_ISSUED이므로 unexpected 길이다.
  - 근거는 root 기록 `rs05-literal-addendum-3.json` `75d13d5b`다. 도구가 그 정정 문장("stays the unexpected-error path and its canonical text is not amended")을 단언한다.
- **보류: AM-20(store 층 `MAINTENANCE_AUTHORITY_INVALID` 문장).** a-2b1 공개 뒤 묶음으로 간다(판정 r3). 이 묶음에는 패치도 문장도 없고, 그 낱말의 출현 수가 기준과 같음을 단언한다.
  - a-2b1 공개 기록 초안(`b1/publish-notes/notes.md` `30ced45e`)의 남은 위험 줄과 짝이다.
- **비고만 고침:** AM-21 비고의 행 번호를 "A4-8 번호는 5ff8dd44 `:901`·`:908`, main 13583c88 `:902`·`:909`"로 적었다. 글은 바뀌지 않는다.

## 3. 결과와 검증

- **결과:** `patched/g09-migration-backup-cases.md` `97fde68b48d6fb29`, 2731줄, CR 0
- **r3와의 관계(도구 단언):** r4 결과 = r3 결과(`b4a35b38`)에서 AM-18 문장만 되돌린 것
  - 패치로 보면 r4 47줄 = r3 56줄에서 X-API-02 hunk 하나를 뺀 것이다(`diff`로 확인).
- **재현:** git 밖 scratch 사본에서 `patch -p1`을 하면 결과와 byte가 같다.
- **`git --no-optional-locks apply --check`:** 작업 tree 대상으로 통과했다. `--cached`·임시 index는 쓰지 않았다(판정 r3 reviewer note). `git status`는 그대로다(untracked 넷).
- **도구 단언(r3에서 이어짐):** A4 봉인·A4-8·판정 r22 Q-1·r23·r24 원문 구절, 두 code 목록 집합, 편집마다 원문 꼭 한 번, §5.2 금지어 0, §8 행 이름 각 한 번, §5.2 제목 하나

## 4. 산출(`build/canon-am-g09/r4/`)

| 파일 | 내용 |
|---|---|
| `patches/g09-migration-backup-cases.patch` | AM-17·21·19(47줄) |
| `patched/g09-migration-backup-cases.md` | r4 결과(`97fde68b`) |
| `base/g09-migration-backup-cases.md` | 기준(main `13583c88` blob) |
| `work/manifest.json` | 편집·기준 행·근거 hash·두 목록 집합·뺀 것 |
| `tools/make_am_r4.py` | 생성 도구(r3 도구에서 AM-18·AM-20을 빼고 기준을 main blob으로 바꿈) |
| `sha256.txt` | sha256(경로 지정 목록) |

- **운영:**
  - 쓰기는 이 폴더와 scratchpad(지움)뿐이다.
  - build/ 재귀 열거·검색은 0이다(경로 지정 읽기와 비재귀 `ls`만).
  - Git 쓰기와 자동 메모리 쓰기는 0이다.
  - **기록:** 도구 생성 스크립트의 자기 검사(지워진 낱말 목록)가 두 번 너무 넓게 걸려 멈췄다. 도구 파일을 쓰기 전이었고, 검사를 좁혀 다시 만들었다.

## 문서 검토 r4(root 하위 문서 검토자 작성 원문, ACCEPTABLE S3 0)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — CANON-AM-G09 r4(pA, build/canon-am-g09/r4/, report abb7bc84) 재확인(root 하위 문서 검토자, D06, 최종 승인 아님)

1. 판정 r3 반영
- CANON3-01 (가): AM-18이 빠졌다.
  - r3 대비 패치의 바뀐 줄 차이는 X-API-02의 -/+ 두 줄뿐이다.
  - 결과 파일의 차이도 그 한 행(1377행)뿐이다.
  - r4 결과의 X-API-02 행은 main 13583c88과 바이트가 같다.
  - root 기록 rs05-literal-addendum-3.json이 addendum-2의 'canonical X-API-02'를 VOIDED·NOT_APPROVED로 좁히고, X-API-02(NOT_ISSUED)는 unexpected 길로 그대로 둔다고 적는다. 판정 a3 r23·S7c1과 맞는다.
- AM-20은 r4에 없다(a-2b1 공개 뒤로 보류).
- AM-17(§5.2), AM-19, AM-21은 r3에서 받아들인 그대로다.

2. 적용
- base는 main 13583c88의 g09 blob과 바이트가 같다. HEAD와 origin/main도 13583c88이고, 작업 tree의 g09는 깨끗하다.
- 읽기 전용 'git --no-optional-locks apply --check'(작업 tree 대상)가 rc 0이다.
- 쓰기 없는 Python 적용기로 13583c88 blob에 패치를 적용한 결과가 r4 patched/와 바이트가 같다: sha256 97fde68b48d6fb29, 2731줄, CR 0.
- 이번에는 임시 index와 --cached를 쓰지 않았고, object를 하나도 쓰지 않았다.

3. 운영
- 쓰기는 이 폴더뿐이다.

## 배정표 기록 RECORDS-R5 r1 작성자 보고(rcy-claude-pa) 원문

REVIEW_READY — 배정표 기록 RECORDS-R5 r1(rcy-claude-pa, root 배정 r570)

- **대상:** `docs/collaboration/assignments.md`. main `13583c88` blob `dc50a19d`(sha256 `3d0fca6e532d851e`, 813줄)
  - 이 bytes는 RECORDS-R4 r4 적용본과 같다(도구 단언).
- **공개:** CANON-AM-G09 r4(수락)와 같은 문서 전용 commit으로 나간다(판정 canon r4).
- 저장소 파일은 쓰지 않았다. 확인은 root 문서 검토자, 적용·commit은 root다. 자기 최종 승인 아님.

# RECORDS-R5 r1 — 근거

## 0. 산출(`build/records-r5/r1/`)

| 파일 | 내용 |
| --- | --- |
| `assignments.patch` | unified diff(문맥 3줄, LF), hunk 둘, 813 → **816줄**. 적용 결과 sha256 `c5ae2b29cb690920`, patch sha256 `69fb5a3de6a60af8` |
| `tools/make_patch.py` | 사실을 단언하고, 정확 치환 24개(각 횟수 단언)로 새 bytes를 만들고, patch를 쓰고, 재현을 확인한다. 인용 `build/` hash는 모두 파일에서 계산해 글에 넣는다 |
| `work/manifest.json` | 기준·결과·patch hash, 편집 목록, 인용 hash 표 |

- **기준 시각:** fleet-events 1079행 `2026-12-27T03:22:38Z`(r570 배정 줄)이다. 진행 행의 "(… 기준)" 10개와 새 행 둘이 이 시각으로 끝난다(도구 단언 12).
- **재현:**
  - git 밖 scratch에서 기준 사본에 `patch -p1`을 하면 결과와 byte가 같다.
  - `git --no-optional-locks apply --check`를 작업 tree에 돌려 통과했다. 작업 tree는 `core.autocrlf=true` checkout이라 CRLF이지만 글은 main과 같고, index blob은 `dc50a19d`다(둘 다 단언).
  - `--cached`와 임시 index는 쓰지 않았다(판정 canon r3 reviewer note).

## 1. 반영 목록

| 항목 | 반영(행) |
| --- | --- |
| **main 이동 `13583c88`** | 새 행 **MAIN-13583C88**(MAIN-5FF8DD44 뒤). 아래 사실을 적었다. MAIN_MOVED는 4다 |
| **G-P09b 판정 r18~r22·b-2 판정 r2·b-4 구현 판정 r1** | G-P09b 행. 상태 DESIGN → **WORKING**(구현 시작)이다. 판정 목록에 r18~r22를 더하고, '구현:' 문장(b-2 S1 r2·S2a r2 후보 수락, S2b, b-4 구현 S1 CHANGES_REQUESTED S2 1·S3 1)을 넣었다. 근거 칸에 다섯 판정과 두 단위 판정을 넣었다 |
| **G-P09b 봉인** | "봉인 다섯" → "봉인 여섯 모두"이고, b-3b-R(03:14:41Z, R 960 + 자기 63, 변이 5 + 23)을 더했다. 추록 b-2 A1(02:14:11Z, 행 78·변이 20)·A2(03:14:41Z, 행 81·변이 22, 상한, super-journal 보류)를 넣었다. 옛 '열림:' 문장(b-3b-R 확인 중, b-2 A1 r2 S2)은 없앴다. b-1·b-2·b-3a·b-3b-A + A1·b-4 봉인은 R4에 이미 있다 |
| **a-3 판정 r21~r27·추록 A4·RS-05 추록 2·3** | A3 행. 근거 칸에 판정 r21~r27, 추록 2·3, A4 r2·A4 r2 확인·A4 봉인 기록을 넣었다. 상태 칸에 A4 봉인(02:31:25Z), 추록 2 → 3의 범위 정정, r21·r23·r27 요지를 넣었다. A2·A3 봉인과 RS-05 literal·추록 1은 R4에 이미 있다 |
| **a-3 조각 진행** | A3-S1 행. S6 r3 수락(r23), S7a r1 → r2 수락, S7c1(r25)·S7c2a(r26) 수락, S7c2b S2 1(r27) → r2를 S7b 코드 전에, S7b(A4로 열림). 근거 칸에 검토 여섯과 판정 r21~r27을 넣었다 |
| **CANON r1~r4** | CANON-AM-G09 행. 상태 **REVIEW_ACCEPTED(r4)**: r2는 PUSHED_MAIN `13583c8`(MAIN-13583C88 행), r3 S2 1 → 판정 r3(AM-18 뺌, AM-20 보류), r4 수락(AM-17·19·21, g09 `97fde68b` 2731줄), 이 기록과 같은 commit에 실림. r1·r2의 AM 목록 문장은 그대로 두었다 |
| **writer r15~r17·TRG** | 판정은 R4에 이미 있다. 그 뒤 사건으로 fleet-events 1057행 'WRITER HEAVY through stage F'(02:30:54Z)를 두 행에 넣었다. 두 행 끝에는 'main은 그 뒤 문서 전용 commit `13583c88`로 움직였고 코드·시험 bytes는 `5ff8dd44`와 같다'를 넣었다 |
| **ui-stale r6·r7, a2b r9~r13** | 판정은 모두 R4에 이미 있다(hash 대조). 그 뒤 판정은 없다 |
| **a-2b2 HEAVY 준비** | A2B 행. 준비가 끝난 사실(계획 봉인 02:30:52Z, 추록 1 02:52:23Z, NOT_BUILT 6·DEDUP 3은 root 판정 대기)을 넣었다. 근거 칸에 준비 보고·계획 봉인·추록 1을 넣었다 |
| **공통 판정 hot-journal r1·r2** | 새 행 **HOT-JOURNAL-COPY**. 규칙, 탐침 결과, 단위별 보류 표시, a-3 짝 행을 적었다 |
| **A2A-INSPECT-JOURNAL** | 새 행(DESIGN). 범위 r1 검토 → 공통 판정 → 범위 r2 검토 중, 착수 조건, 겹침 0을 적었다 |
| **기준 시각만** | GF-10·UI-STALE-WARNING·G09A-G1U-CLS. UD 두 행은 'RECORDS-R5(main `13583c88`, 03:22:38Z) 시점에도 대기'로 바꿨다 |
| **records_todo 정정 후보** | 새로 실을 것은 0이다. 아래 §4-1 |

- **MAIN-13583C88 행의 사실:**
  - 문서 전용 commit 하나, 6파일
  - 공개 branch push 02:08:01Z, push한 commit 재검토 ACCEPTABLE S3 0(`98fcc882`)
  - 자기 CI 11/11 뒤 ff 02:45:01Z
  - trailer 0·attribution 0·72자
  - tree `337a856b`, ls-remote 확인
  - 코드·시험 bytes는 `5ff8dd44`와 같다

## 2. 도구가 단언하는 것

- **git:**
  - `rev-parse main` = `13583c88`
  - `13583c88^` = `5ff8dd44`, tree `337a856b`
  - `5ff8dd44..13583c88` 바뀐 파일은 6개이고 모두 `docs/` 아래다.
  - 메시지 trailer 0
  - 기준 blob `dc50a19d`·sha256 `3d0fca6e`·813줄 = R4 r4 적용본
- **fleet-events 줄:** 1045(R4 기준), 1050·1051(공개 commit·재검토 `98fcc882`), 1053(b-2 A1 봉인), 1055(S7a r2 `82a07692`), 1057(WRITER F 단계 02:30:54Z), 1058(A4 봉인), 1061(main 이동), 1069(CANON r4·RECORDS-R5와 공개), 1070·1071(S7b r555, S7c2b r556), 1076(b-3b-R·b-2 A2 봉인, 여섯 모두), 1077(b-2 r2), 1078(b-4 구현 r1), 1079(기준 시각, 줄 끝)
- **판정·봉인 원문 구절:**
  - push 기록(from/to·ff·force 0·11/11·trailers 0·tree·ls-remote·`98fcc882`)
  - a3 r21~r27
  - G-P09b r18~r22, b-2 r2, b-4 구현 r1
  - canon r3·r4
  - 추록 b-2 A1·A2(행·변이 수·상한·보류 code), b-3b-R(R 960·자기 63·변이 5 + 23), a-3 A4(A4R·A4M)
  - RS-05 추록 2·3
  - hot-journal r1(네 단위, 셋 모두 hash)·r2(끝 기록, a-3 짝 행)
- **탐침 결과:** SQLite 3.45.3, 원본 불변 모두, H 3000/0, main만 2869, SJ-ABSENT 2869, SJ-ORPHAN sentinel 지워짐, 보류 넷, 스크립트 hash 일치
- **인용 hash:** 47개를 파일에서 계산하고, 주요한 것은 기록 대조 값과 같음을 단언한다.
  - G-P09b r18~r22 = `83360bfd·0f2f0770·09011d2c·e8b7d5c6·657795b3`
  - a3 r21~r27 = `ce2a995d·81debb92·f8754d7f·ad570b5a·6cfbb42b·a9b54988·b5b37ff2`
- **결과:**
  - '01:52:01Z 기준' 0, '(03:22:38Z 기준)' 12
  - 'RECORDS-R4(main' 0, 'RECORDS-R5(main `13583c88`, 03:22:38Z)' 2
  - 01:52:01Z는 CANON r2 판정 시각 하나만 남는다.
  - MAIN_MOVED 행 4
  - 새 행 셋은 5칸이고 칸 안 '|' 0이다. 새 행과 주요 행 ID는 한 번씩 나온다.
  - '봉인 다섯'·'열림: b-3b-R'·'r3 보고 준비(REVIEW_READY)' 0
  - 816줄

## 3. 행 단위 차이(기준 대비)

- **바뀐 행 12:**

  | 묶음 | 행 |
  | --- | --- |
  | 진행 | G-P09a-A2B, G-P09a-A3, TEST-RESIDUAL-GUARD, DEF-WRITER-THROUGHPUT, G-P09b, G-P09a-A3-S1, CANON-AM-G09 |
  | 기준 시각만 | GF-10, UI-STALE-WARNING, G09A-G1U-CLS |
  | UD | UD-INSPECTOR-01, UD-CONSENT-SCOPE-01 |

- **새 행 3:** MAIN-13583C88(MAIN-5FF8DD44 뒤), HOT-JOURNAL-COPY·A2A-INSPECT-JOURNAL(CANON-AM-G09 뒤)
- 그 밖의 행은 기준과 byte가 같다(정확 치환만 했고, 치환 횟수를 단언).

## 4. 적용 때 root가 볼 것

1. **records_todo의 정정 후보 셋은 이미 공개됐다.** RECORDS-R4-ERRATA 행 (1) ci-shards 'untested' 문장, (4) 정본 `:879` 메모, (5) R18-DR-01이 `13583c88`에 있다(행 89). 그래서 이번에 새 정정은 없다. `build/orchestrator-current.json` `records_todo`에서 그 셋을 지워도 된다.
   - 나머지 항목(정본 AM·a-3 입력·후속 단위)은 기록 정정이 아니다.
2. **목록 밖이지만 배정표에 hash가 없는 앞선 판정:** b-2 판정 r1 `851f6a09`(2026-12-26T22:46:18Z), b-3a 판정 r1 `0c435a7a`·r2 `faab2420`. R4 기준 시각보다 앞서고 배정 r570 목록에도 없어 넣지 않았다. 넣을지 root가 정한다.
3. **CANON-AM-G09 행 상태:** 이 commit이 공개되면 'REVIEW_ACCEPTED(r4)'를 그 commit의 PUSHED_MAIN으로 바꿀지 root가 정한다(R4 때와 같은 질문).
4. **R4가 넘긴 질문이 그대로다:** G09A-G1U-CLS 행의 'main `f8a73fdf` rebase 확인'(지금 main은 `13583c88`)과 GF-10 행의 '공개 때 main `5ff8dd44` 위 3-way'는 글을 바꾸지 않았다. `13583c88`은 문서 전용이라 코드 기준은 같다.
5. **기준 시각(03:22:38Z) 뒤의 사건:** 탐침·범위 r2 검토, b-3b-R·b-2 A2 뒤 구현, S7c2b r2·S7b, WRITER·TRG 재자름과 공개, 이 commit 자체
6. **작성 이력:** A2B·A2A-INSPECT-JOURNAL·HOT-JOURNAL-COPY 행이 가리키는 산출 가운데 a-2b(HEAVY 준비 포함), A2A 범위, 공유 탐침은 내 작성이다. 기록 문장의 사실 확인은 비작성자 문서 검토자가 한다.

## 5. 운영

- **판독(경로 지정):**
  - main 배정표(`git show`), R4 r4 보고·적용본
  - `orchestrator-current.json`의 records_todo·main
  - fleet-events(단일 파일, 1045~1079행)
  - 각 판정·봉인·push JSON, 검토 보고 hash 대상 파일
  - 탐침 결과
- **찾기:** 판정 파일 위치는 비재귀 `ls`로만 찾았다. `build/` 재귀 열거·검색은 0이다.
- **실행:** 도구 하나만 돌렸다. scratch에서 `patch -p1`을 하고 지웠다. `git apply --check`는 읽기 전용이다. pytest·네트워크는 0이다.
- **0인 것:** Git 쓰기(저장소), 자동 메모리 쓰기, 하위 에이전트
- **쓰기:** `build/records-r5/r1/`과 세션 scratchpad(지움)뿐이다.
- **기록:** 도구 첫 실행은 작업 tree 배정표를 main bytes와 byte로 비교하는 단언에서 멈췄다(CRLF checkout). 줄끝을 맞춘 비교와 index blob 대조로 바꾸고 다시 돌렸다. 문구 한 곳('3회 다시 시도한 뒤')을 고쳐 다시 생성했다.

## 배정표 기록 RECORDS-R5 r1b 작성자 보고(rcy-claude-pa) 원문

REVIEW_READY — 배정표 기록 RECORDS-R5 r1b(rcy-claude-pa, root 판정 r573 = `build/records-r5/decisions-r1.json` `62413b16`)

- **바탕:** r1 `build/records-r5/r1/`(보고 `ccd73282`, patch `69fb5a3d`)
- **대상:** 같은 기준이다(main `13583c88` blob `dc50a19d`, 813줄).
- 근거와 도구 단언 전체는 r1 보고에 있고, 이 보고는 바뀐 것만 적는다.
- 저장소 파일은 쓰지 않았다. 확인은 root 문서 검토자, 적용·commit은 root(CANON-AM-G09 r4와 한 문서 commit)다. 자기 최종 승인 아님.

# RECORDS-R5 r1b — r1에서 바뀐 것

## 0. 산출(`build/records-r5/r1b/`)

| 파일 | 내용 |
| --- | --- |
| `assignments.patch` | unified diff(문맥 3줄, LF), hunk 둘, 813 → **816줄**. 적용 결과 sha256 `75d341c6cd7c4806`, patch sha256 `3ad399768489e46f` |
| `tools/make_patch.py` | r1 도구에 판정 r1 Q2·Q3만 더함(아래). 정확 치환 25개, 인용 hash 51개 |
| `work/manifest.json` | 기준·결과·patch hash, 편집 목록, 인용 hash 표 |

## 1. 판정 r1 반영

| 판정 | 반영 |
| --- | --- |
| Q1 | root가 records_todo에서 지웠다. R5의 새 정정은 0이다(r1과 같음) |
| **Q2** | G-P09b 행에 앞선 판정 셋을 hash와 함께 넣었다 |
| **Q3** | CANON-AM-G09 행 상태를 R4가 자신을 적은 꼴로 바꿨다 |
| Q4 | G1U-CLS·GF-10 문장은 그대로다 |
| Q5 | 작성 이력 공개를 확인받았다 |

- **Q2(앞선 판정 셋):**
  - 근거 칸: b-2 판정 r1 `851f6a09`, b-3a 판정 r1 `0c435a7a`·r2 `faab2420`(각 경로와 함께)
  - 상태 칸: '앞 판정 r1~r7' 앞에 '단위 판정(앞선 기록, 이번에 hash를 실음):' 한 문장을 두고, 판정마다 한 마디씩 적었다.
    - b-2 r1: BB-01 원본 SQLite 열기 0·사본에서 `Connection.backup`, BB-03, BB-04 project copy-in, Q-B2 정본 AM 둘
    - b-3a r1: BT-01 대상 DB key는 header CLOSED로 태어나 R6 `_reopen_closed`, BT-02~05, Q-3A
    - b-3a r2: 설계 수락 S3 3, Q-3A-11 (가)·첫 구현 행 FR-BH, 봉인은 a-3 A2 r2 뒤
- **Q3(CANON 행 상태):** 'REVIEW_ACCEPTED — r4 수락(판정 r4, 02:57:26Z): AM-17·19·21 …, g09 결과 `97fde68b` 2731줄. **이 배정표 갱신(RECORDS-R5)과 같은 문서 전용 공개 commit에 실린다.**' 그 뒤에 r3 경위, 'r2는 공개됐다(`13583c8`, …, MAIN-13583C88 행)', r2 AM 목록 순이다.
  - r1의 'REVIEW_ACCEPTED(r4)'와 r2의 'PUSHED_MAIN(…)' 표기는 없앴다. 상태 표지는 하나(REVIEW_ACCEPTED)이고, r2의 공개는 사실 문장으로 남는다.
  - 다음 갱신이 이 commit의 hash로 PUSHED_MAIN을 적는다(판정 r1 Q3).

## 2. 도구가 더 단언하는 것

- 판정 r1 원문 구절: Q2 'b-2 r1 and b-3a r1/r2', Q3 'published in this records commit'
- **앞선 판정 셋의 원문 구절:**
  - b-2 r1: 시각 22:46:18Z, 'never open the source with SQLite', AUTHENTICATED_V2_META8, copy-in, BACKUP_LOCATION_REFUSED·CHOOSE_BACKUP_LOCATION
  - b-3a r1: 23:05:05Z, 'born with header CLOSED', COMPLETED_MARKER_VERIFIED, 'Q-3A 1..5 (ga), 6 (na), 7..10 (ga)'
  - b-3a r2: 23:17:40Z, 'b-3a design accepted', ACCEPTABLE S3 3, Q-3A-11 (ga)·FR-BH, 'A2 r2 is accepted'
- **r1 → r1b 차이:**
  - r1 patch(`69fb5a3d`)를 기준 사본에 적용한 결과(`c5ae2b29`)와 r1b 결과를 줄마다 비교했다.
  - 다른 줄은 **G-P09b와 CANON-AM-G09 두 행뿐**이다. 줄 수는 같다(816).
- r1의 단언은 모두 그대로 통과한다: 기준 시각 12, 'RECORDS-R5(main' 2, MAIN_MOVED 4, 새 행 5칸, `patch -p1` 재현, 작업 tree 대상 읽기 전용 `git apply --check`

## 3. 운영

- **판독:** 판정 r1, 앞선 판정 셋 JSON(경로 지정), r1 patch
- **실행:** 도구 하나만 돌렸다. scratch에서 `patch -p1` 두 번 하고 지웠다. `git apply --check`는 읽기 전용이다.
- **0인 것:** Git 쓰기(저장소), 자동 메모리 쓰기, `build/` 재귀 열거·검색, pytest, 하위 에이전트
- **쓰기:** `build/records-r5/r1b/`뿐이다. r1 폴더는 그대로 둔다.
  - 도구를 고치는 중 r1b `tools/` 안에 빈 임시 파일 하나를 만들었다 같은 명령에서 지웠다(남은 것 0).

## 배정표 기록 검토 r1b(root 하위 문서 검토자 작성 원문, ACCEPTABLE S3 1)

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — RECORDS-R5 r1b(pA, build/records-r5/r1b/, patch 3ad39976, report b640741c) 비작성자 확인(root 하위 문서 검토자, D06, 최종 승인 아님)

산출(이 폴더만): assignments.applied.md(메모리 적용 결과), rows.txt(바뀐 행 칸별 펼침), check_hashes.py·check_hashes.out. 다른 곳에는 쓰지 않았다(TMP·TEMP·TMPDIR = 이 폴더 scratch/, 비어 있음).

0. 적용
- sha256.txt가 모두 맞다. main(HEAD = origin/main) 13583c88의 배정표 blob은 dc50a19d(sha256 3d0fca6e, 813줄)다.
- 읽기 전용 'git --no-optional-locks apply --check'(작업 tree, 배정표는 깨끗함)가 rc 0이다.
- 쓰기 없는 Python 적용(메모리)은 문맥이 모두 맞는다. 결과는 sha256 75d341c6cd7c4806, 816줄로 보고와 같다.
- 바뀐 곳:
  - 새 행 3: MAIN-13583C88(89행), HOT-JOURNAL-COPY·A2A-INSPECT-JOURNAL(101·102행)
  - 바뀐 행 12: A2B, A3, GF-10, UI-STALE, TRG, WRITER, G1U-CLS, G-P09b, A3-S1, CANON-AM-G09, UD 둘
  - 그 밖은 기준과 같다. 모든 행이 5칸이다.

1. hash
- hash 238개가 파일에서 다시 계산해 모두 맞다.
  - 도구가 198개를 계산했다.
  - 경로 없이 적힌 39개는 따로 확인했다: G-P09b r8~r22, a3 r14~r27, writer r15~r17, a2b r10, hot-journal r1 3dde98d8·r2 02ab64f6, gf02 r2~r4, CANON r4 결과 97fde68b.
  - b-2 A2 봉인 기록 90b28e10은 같은 행 묶음에서 경로와 함께 맞다.
- 커밋·tree 표기(13583c8, 337a856b 등)는 git 객체로 맞다.

2. 사실 대조(경로 지정 판독)
- MAIN-13583C88이 push-main-13583c88.json(5d017bc7)·push-record.json(9ddad80a)과 맞는다:
  - 02:45:01Z, ff, 문서 전용 6파일
  - 공개 branch push 02:08:01Z, 재검토 98fcc882 ACCEPTABLE S3 0
  - CI 11/11, trailer 0·attribution 0·72자, tree 337a856b, ls-remote
  - fleet 1050·1051·1061행
- CANON-AM-G09 상태:
  - 'REVIEW_ACCEPTED — r4 수락(판정 r4, 02:57:26Z) … 이 배정표 갱신(RECORDS-R5)과 같은 문서 전용 공개 commit에 실린다'가 판정 r1 Q3('accepted, published in this records commit')와 canon 판정 r4와 맞는다.
  - r3 경위(CANON3-01 → 판정 r3, AM-18 뺌, AM-20 보류)와 'r2는 공개됐다(13583c8)'도 맞다.
- 판정 r1 Q2: G-P09b 근거 칸에 b-2 r1 851f6a09, b-3a r1 0c435a7a·r2 faab2420가 들어갔다. 각 요지(BB-01·BB-03·BB-04·Q-B2 / BT-01~05·Q-3A / 수락 S3 3·Q-3A-11·FR-BH)가 판정 파일과 맞는다.
- G-P09b: 상태가 DESIGN에서 WORKING으로 바뀌었다(b-2 S1 r2·S2a r2 후보 수락, b-4 구현 S1 진행). 다음이 원문과 맞는다:
  - b3b-r/seal.json: 03:14:41Z, R 960 + 63, 변이 5 + 23
  - b2 A1: 02:14:11Z, 78·20
  - b2 A2: 03:14:41Z, 78 → 81, 20 → 22, 상한 100,000·200,000, BACKUP_INCOMPLETE·OPEN_NORMALLY_FIRST
  - b-2 판정 r2(03:16:20Z), b-4 decisions-impl-r1(03:21:21Z: 분기 5 INTERNAL_ERROR, Q-B4S1-1·2)
  - g-p09b r18·r20~r22 요지
- A3·A3-S1:
  - A4 봉인(02:31:25Z)
  - S7a r2 ACCEPTABLE S3 0(fleet 1055)
  - r25(S7c1), r26(C2a 전 중단은 승인 소모 → ApprovalRefused), r27(S7c2b S2 1·S3 1, C3 byte 사본)
  - S7b·S7c2b r2 배정(r555·r556·r568)
- TRG·WRITER: fleet 1057행 'WRITER HEAVY through stage F'(02:30:54Z)와 '13583c88은 문서 전용이라 코드·시험 bytes는 5ff8dd44와 같다'가 git(5ff8dd44..13583c88 바뀐 경로 6개 모두 docs/)과 맞다.
- HOT-JOURNAL-COPY: 판정 r1(셋 모두 hash, 원본 열기·쓰기 0, ATTACH 없음)·r2(super-journal은 끝 기록)와 탐침 results.json·README가 맞다: SQLite 3.45.3, H 3000/0, main만 2869, SJ-ABSENT 되감기 안 됨, SJ-ORPHAN sentinel 지워짐.
- A2A-INSPECT-JOURNAL: g-p09b r19 S2-1('follow-up unit A2A-INSPECT-JOURNAL after a-2b publishes (small impact, not blocking)'), 범위 r1 검토 ACCEPTABLE S3 2, 범위 r2 |F| 26 + 8 = 34·AJM이 원문과 맞다.
- 기록이 보여 주지 않는 사건을 적은 곳은 없다. 모든 진행 행이 '(2026-12-27T03:22:38Z 기준)'으로 끝난다(fleet 1079행).

3. 지적
- RECR5-01(S3, CANON-AM-G09 행의 역할·범위 칸이 r4를 따라가지 않음):
  - 상태와 근거 칸은 r3·r4를 담는다. 그러나 역할 칸은 아직 'w5:pA 초안 r1·r2 / root 하위 문서 검토자 r1(CHANGES_REQUESTED S2 2)·r2(ACCEPTABLE S3 1)'이고, r3(CHANGES_REQUESTED S2 1)·r4(ACCEPTABLE S3 0) 검토와 pA 초안 r3·r4가 빠졌다.
  - 범위 칸은 r2 묶음('정본 AM 16 … 4파일(기준 main 5ff8dd44 blob)')만 적는다. 이 commit에 실리는 r4는 g09 한 파일, AM-17·19·21, 기준 main 13583c88이다.
  - 적용 때 두 칸에 한 마디씩 더하면 된다:
    - 역할: '초안 r1~r4', '검토 r3(CHANGES_REQUESTED S2 1)·r4(ACCEPTABLE S3 0)'
    - 범위: 'r4: g09 AM-17·19·21(기준 13583c88)'

4. 형식과 글
- 새 행 셋은 기존 꼴(역할 / 범위 / 근거 / 상태 — 사실)을 따르고, 칸 안에 여분의 '|'가 없다.
- 새 상태어 RECORDED(HOT-JOURNAL-COPY)는 표에 이미 있는 말이다.
- 문장은 평이한 한국어다.

5. 운영
- git은 --no-optional-locks show/rev-parse/apply --check/cat-file만 썼다(쓰기 0, --cached 0, 임시 index 0).
- Python은 -I -B로 이 폴더 안에서만 썼다.
