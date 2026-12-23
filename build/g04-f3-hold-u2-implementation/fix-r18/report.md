**REVIEW_READY — FIX-R18: U2P-R-15·16·17(S3 3건) 수정. 자기 최종 승인 아님.**
- **U2P-R-12(S2):** 원격 CI(정확 tree fb55c83, R17)와 pB 판정 대기로 OPEN 유지
- **비작성자 검토 필요:** R-15·R-16 코드·시험, R-17 문서 서술

# FIX-R18 보고서 — G04-F3-HOLD-U2, pB recheck-r9 대응

- **작성:** rcy-claude-pa(w5:pA), FIX-R17 작성자이자 이번 수정 작성자
- **근거:** pB `build/g04-f3-hold-u2-product-review/recheck-r9.md`(`d7f03b69…`, CHANGES_REQUESTED S2 1·S3 3)와 root 지시(변이 묶음 뒤, G-P12c보다 먼저)
- **하위 에이전트·Workflow:** 이번 작업에서는 0개다. G-P12c 결합 조사 하위 에이전트 1개는 별건이다.
- **Git 쓰기:** 0

## 1. 바꾼 것(R17 후보 대비 3파일, 나머지 16파일은 byte 동일)

| 파일 | R17 LF sha | R18 LF sha | 내용 |
|---|---|---|---|
| `src/recoryn/storage/_library_db.py` | `86f04b1c…` | `c0a042fd…` | `_PLAIN_READ_HEADS`에서 `"EXPLAIN"`을 뺐다(주석 2줄 추가). 다른 변경은 없다 |
| `tests/unit/test_library_db_lanes.py` | `ba3c0873…` | `884a7f16…` | RP-C05를 확장했다(아래 표). 손 표 `_R18_PLAIN_READ`를 추가했다 |
| `tests/integration/test_management_commit_isolation.py` | `af355fea…` | `60024322…` | lane-audit의 close 단언을 단계별 양성으로 바꿨다. helper `_closed_connection`, 증거 필드 2개를 추가했다 |

RP-C05 확장 내용:
- EXPLAIN loan 1개
- EXPLAIN view 2개(PRAGMA 설정형, QUERY PLAN)
- 양성 대조(SELECT는 retain)
- 분류 손 표 15행

**문서**
- `safety.md`(`f998b63f…`)
  - §2: U2P-R-17 정정. handle은 "connect 전후 경로가 기대 identity였던 handle"이다. ABA 반례와 R16 대비 노출 증가를 적고, 도달 불가 근거를 작성자가 원문으로 확인했다.
  - §5b: EXPLAIN 제외
- `case-space.md`(`b45d9fcc…`)
  - §7을 코드보다 먼저 썼다(`ff730f40…` 시점).
  - R17 서술 2곳(§1 handle, §4b 목록)에 정정 표시를 달았다.

**spec**
- `spec-exact23-r18.json` `6d958ba3…`
- base는 main `ddbb909b…`이다. 23개 경로의 blob은 4d7b297과 ddbb909에서 같다. 17개는 `git rev-parse` 일치를 확인했고, 6개는 두 base 모두에 없는 신규 파일이다.
- R17 대비 바뀐 것은 위 3파일뿐이다(`make_spec.py` 출력).

## 2. 발견별 처치

### U2P-R-15(S3) — EXPLAIN 연결 상태의 pool 잔존

- **처치:** EXPLAIN(`EXPLAIN QUERY PLAN` 포함)은 순수 읽기가 아니다. 그런 loan은 R16처럼 닫는다. `_note`가 `reusable=False`를 세운다.
  - pB 제안 두 가지 중 "목록에서 빼기"를 골랐다.
  - 이유: 머리 단어만으로는 내부 문장을 알 수 없다. 제품 호출처가 0이라 재사용 손실도 없다.
- **compat 경로:** `_LooseSQLAccess`(`library.py:6375`)의 R 분류는 그대로 두었다. R loan이 닫히므로 상태가 남지 않는다.
- **행(RP-C05):** 다음 경우 모두 `_idle_readers == []`이고, loan 연결은 닫힌다.
  - (c) `EXPLAIN PRAGMA case_sensitive_like=1` loan
  - (d) view `EXPLAIN PRAGMA reverse_unordered_selects=1`
  - (e) view `EXPLAIN QUERY PLAN SELECT 1`

  그 뒤 양성 대조로 `SELECT 1` view를 실행하면 idle이 1이 된다. 다음 loan은 기본값(`reverse 0`, `'a' LIKE 'A' = 1`, `["main"]`)을 본다. 분류 손 표 15행이 모두 일치한다.
- **시험의 EXPLAIN 사용처:** `tests/integration/test_track_health.py:1691` 1곳(`EXPLAIN QUERY PLAN`)이다. 결과는 같고 연결만 재사용하지 않는다. mod-D LF·CRLF가 383/383 PASS다.

### U2P-R-16(S3) — lane-audit close 단언 공허화

pB 제안대로 단계를 나누어 각각 양성으로 단언한다.
- **운영 단계(녹음 정지 뒤):**
  - store read transaction(`content.list_revisions`)은 `_raw()`로 R을 쓰므로 retain하지 않는다. 그 close로 계수가 1 이상 늘어야 한다(실측 1). 이때 `rejections == []`다.
  - Library read view(`get_session`) 뒤 idle reader가 1개 이상이어야 한다(실측 1).
- **close 단계:**
  - probe close 전후 계수 차이 == 1(시험 자신의 몫을 분리)
  - store close 동안 증가 ≥ idle 수(실측 5 ≥ 1)
  - 기록한 idle 연결은 모두 닫혔다(`execute`가 `ProgrammingError`)
- **증거:** `runs/rows-lf-2/evidence/.../lane-audit.json`에 `operational_r_closes 1`, `idle_readers_before_close 1`, `connection.close 1`(운영 단계)이 있다.

### U2P-R-17(S3) — 안전 논증 서술

- **문서만 정정했다**(§1의 safety.md §2).
- **작성자가 원문으로 확인한 것:**
  - `_open`의 확인은 connect 전 `:862`, 후 `:873` 모두 `identity.check()`, 곧 경로 stat이다.
  - 세 owner 모두 `legacy=`로 연결을 가진다: Library `library.py:402-404`, ContentStore `store.py:328-334`, JobStore `jobs/__init__.py:174-182`(메모리 DB 제외).
- **실측하지 않은 것:** Windows VFS 공유 모드(`FILE_SHARE_DELETE` 없음)는 정적 지식이다.
- **선택 강화(legacy 있는 owner만 retain)는 적용하지 않았다.**
  - 제품 동작이 같다.
  - legacy 없는 시험 owner를 쓰는 RP 행들이 대상을 잃는다.
  - **root 결정 사항**이다.

## 3. 실행(작성자, `tools/run_nodes.py`, BASE ddbb909 archive 473개 + R18 정확 23 overlay)

각 실행은 1회이고 자동 retry는 0이다. TEMP는 `C:\Users\gangd\AppData\Local\Temp\recoryn-pa-r18\`이고 실행 뒤 지웠다. 시작 때 L34는 RAM 11.7 GB, 커밋 여유 7.6 GB였다.

| 실행 | 대상 | 결과 | 시간(s) |
|---|---|---|---:|
| `rows-lf`, `rows-lf-2` | RP-C05 + lane-audit | 2/2 PASS(2회째는 증거 필드 추가 뒤) | 4.9 / 6.3 |
| `rows-crlf` | RP-C05 + RP-E04 + lane-audit | 3/3 PASS | 6.1 |
| `static-lf` | ruff check / format / mypy(src·scripts·packaging) | 0 / 0(243 formatted) / 0(101 files) | 13 |
| `modA-lf` / `modA-crlf` | 8 모듈(lanes, management, races, storage, deletion_history_index, content, jobs, pending_deletions) | 638 / 638 PASS | 196 / 213 |
| `modD-lf` / `modD-crlf` | test_track_health(EXPLAIN QUERY PLAN 사용) | 383 / 383 PASS | 115 / 114 |

### 변이(`tools/make_r18_mutants.py`, `mutants/results-r18.json` `17425e9d…`)

| ID | 주입 | 결과 | 검출 단언 |
|---|---|---|---|
| CONTROL | 없음 | 3/3 PASS | — |
| MR15 | `"EXPLAIN"`을 다시 넣음 | **KILLED** | RP-C05: EXPLAIN loan이 idle에 남음 |
| MR16a | `_raw()`가 `reusable=False`를 세우지 않음 | **KILLED** | lane-audit: `operational_closes > 0`(0 > 0) |
| MR16b | `_close_native`가 idle을 닫지 않음 | **KILLED** | lane-audit: idle 연결이 열려 있음, RP-E04: WAL 남음 |

**두 가지를 함께 밝힌다.**
- **MR16b:** 계수 조건(5 ≥ 1)만으로는 살아남는다. 직접 닫힘 확인이 있어야 검출된다. 그래서 이 확인을 넣었다.
- **HEAVY 분류:** 이 변이 실행은 변이 3개 × node 3개를 순차 1프로세스로 돌린 것이고, 합계 약 21 s였다. 그래서 작성자가 가벼운 확인으로 분류해 승인 없이 실행했다. root가 이 분류를 받아들이지 않으면 해당 결과는 참고로만 쓰고 다시 승인받겠다.

## 4. 남은 것과 의존

- **U2P-R-12(S2):** R18은 연결 재사용 경로를 바꾸지 않는다. EXPLAIN loan만 재사용 대상에서 빠지고, 제품 호출처는 0이다.
  - 그러므로 R17 정확 tree(fb55c83) 원격 CI의 성능·depth-4 결과가 R18에도 해당한다고 본다(작성자 판단).
  - R18 정확 tree로 CI를 다시 돌릴지는 root가 정한다.
- **pB 관찰 PB-OBS-1~3:** 이번 범위가 아니다. PB-OBS-1(AST로 "모듈 밖 R raw는 `_raw()`만"을 고정)은 후속 후보로 남긴다.
- **미실행:** 전체 suite, coverage, wheel, depth-4 node(HEAVY, root CI 소관), 실장비, 3.11
- **쓰기 범위:** `fix-r18/` 아래와 C: TEMP뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
- **G-P12c:** 일시 중지 상태다(`build/g-p12c/impl/checkpoint.md` 갱신 2·3). 다음 차례로 재개한다.
