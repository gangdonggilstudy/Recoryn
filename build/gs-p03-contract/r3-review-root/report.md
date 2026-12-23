CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 입력 hash는 검토자가 r3 report §6과 대조했다. root 판정은 `build/gs-p03-contract/decisions-r4.json`이다.

# GS-P03 계약 r3 비작성자 재검토(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. r1 작성자 rcy-claude-pb도, r2·r3 작성자 rcy-claude-p9도 아니다. 같은 모델 사이의 검토이며(D06 예외), 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **기준.** main `9b7ad0a`(HEAD 확인). 작업 트리에는 미추적 문서 4개만 있다.
- **읽기만 했다.**
  - pytest·probe·변이 실행은 0이다.
  - 제품·시험·문서 쓰기와 Git 쓰기는 0이다.
  - 실행한 것은 `work/case-ids.json`을 표준 라이브러리로 다시 세는 `python -I -c` 1회와 sha256 계산뿐이다. 제품 코드는 import하지 않았다.
  - `docs/testing/g09-migration-backup-cases.md`(추적 파일)와 미추적 `g10-export-split-cases.md`는 읽기만 했다.
- **입력 hash.** 재계산했고 r3 `report.md` §6과 모두 일치한다.
  - `contract.md` `9dc46af5…996b`, `cases.md` `bf75a29c…a1cc`, `response.md` `79155b22…eed2`
  - `work/case_ids.py` `07bb39cb…9506`, `work/case-ids.json` `85876237…ab4a`, `work/factcheck.md` `18b5d2b3…400f`
  - `report.md` `9a72e191…b5bb`(첫 줄 `DRAFT_READY`)
  - `decisions-r2.json` `357b6ab4…765e`, `decisions-r3.json` `a873f6fe…b820`, 이전 검토 `r2-review-root/report.md` `9ae9c543…4d09`

표의 행 번호는 r3 `contract.md`(C)·`cases.md`(K)·`response.md`(R) 기준이다. 코드 행 번호는 `9b7ad0a` 기준이다. 아래에 인용한 src 파일은 `ui/main.py`와 `schema.py`를 빼면 `ddbb909`와 bytes가 같다(§3 사실 7).

## 1. r2 검토 S2·S3 항목 상태(decisions-r2 기준)

### 1.1 S2(6건): 모두 CLOSED

| 항목 | decisions-r2 요구 | 상태 | 근거(file:line) |
| --- | --- | --- | --- |
| S2-1 삭제 신호 사실 | §1.1 정정. G-P12c 분류기 재사용, 공개하지 않으면 `desktop.py:366-367`식 정확 args 일치. 매핑은 의도 → `EXPORT_SESSION_DELETED`, DHU → G-P12c 문구, KeyError → `EXPORT_FAILED`. 메시지 파싱 금지. C-A7 API 이름 고정 | **CLOSED**(잔여 S3-N1·N5) | C:67-75 정정. C:258-263 규칙 1~4와 파싱 금지. C:217은 `self.store.transcript(revision_id)`다. K:146·K:235-238 TR-05(규칙 2), K:257 TW-01(규칙 3), K:302-303 MA-24·25. 원문 대조: `store.py:370-371`·`:449-454`·`:608`, `library.py:1124-1139`·`:1290-1291`, `app/desktop.py:366-367`, `jobs/failures.py:91`, 후보 `build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`·`:61` |
| S2-2 MA-01·15 등가 | 옵션 1. 등가로 분류, 순서 1 전체 제거를 필수로, I7 spy에 drive probe, TP-02~05 probe 0 단언, 필수 구성 재기술 | **CLOSED** | C:234. K:54-57 spy, K:205 probe 0, K:278-281 등가, K:301 MA-23. 필수 17은 내가 셌다(§2.1). 겹친 두 검사의 선례는 `_artifact_io.py:216`·`:219`이고, probe는 `:223`이다 |
| S2-3 TA 층·MA-13 | 실제 `DesktopAI.operation` UI 행(store 거부, canary OSError 1, TA-05 EXISTS), MA-13 재대응, 층 재계산, TP 표시는 TP-14·16 | **CLOSED**(잔여 S3-N3) | K:96·K:150-152·K:249-259 TW-01~03. K:298 MA-13 → TW-02. K:16 층은 unit 31 / UI 26이다. K:90·K:202 TP 표시. C:218 C-A8. 패널이 실제 operation에 연결됨은 `ai_bridge.py:348`, 실패 경로는 `:426-432`에서 확인했다 |
| S2-4 `export.json` 사상 | `export.json`을 뺀 파일 hash 사상, `export.json`은 G-P10 비결정 키를 뺀 parse 비교 | **CLOSED** | C:291 C-B4, C:319 §7 G-P10, K:395-396 RE-01·02. "HEAD에서 뺄 키 0"도 성립한다. manifest(`cli.py:240-245`)의 `file`은 상대 이름이고(`:339`·`:353`), 절대 경로가 없다 |
| S2-5 b 선행 | b는 G-P09b 착수 전, §7에 G-P09b(`cli.py`·`ui/main.py`) | **CLOSED** | C:31·C:34·C:274-277·C:323. `g09-migration-backup-cases.md:356`·`:388`은 9b7ad0a에서도 같은 행이다(그 파일의 diff는 `:2335` 뒤에 덧붙인 것뿐이다) |
| S2-6 c 삭제 계열 | `GSP03C-CE-LISTD-TYPE`·`RETRY-TYPE`(c 10) | **CLOSED**(새 S2-N1) | K:438-447, `case-ids.json` c 10. 주입 지점은 `cli.py:418`(`pending_deletions`)과 `:142`(`deletion_generation`, ConsentStore보다 먼저 호출, `:146-147`)이다. 행은 닫혔다. 다만 r3가 더한 필수 변이 MB-11 정의에 등가 하위 변이가 들어 있다(§4 S2-N1) |

### 1.2 S3(10건): 모두 CLOSED

| 항목 | 상태 | 근거 |
| --- | --- | --- |
| S3-1 golden bytes 제외 사유 | CLOSED | C:41. `s3-bundle-plan.md:65`의 P08 행에 "GF-18의 golden bytes"가 있다 |
| S3-2 `--help`도 `--root` 없음 | CLOSED | C:95. `tests/integration/test_network_boundary.py:49` |
| S3-3 primitive 재사용·재확인·잔여 위험·worker 순서 | CLOSED(잔여 S3-N2) | C:214 ①~⑧, C:236. 원문은 `_safe.py:155-170`(O_EXCL, 전후 `check_path`, identity), `:178-184`, `:187-189`, `:205-206`, `:117-118`이다 |
| S3-4 장치 이름 집합 | CLOSED(표기 S3-N5) | C:226-230. 세 출처를 확인했다: `_safe.py:27-34`, `schema.py:925-926`, `domain/__init__.py:45-46`. 합집합은 CON·PRN·AUX·NUL·CLOCK$·CONIN$·CONOUT$, COM·LPT × 0~9, COM·LPT × ¹²³다 |
| S3-5 알 수 없는 필터 | CLOSED | K:110 TF-15, K:194, K:315 MA-26. decisions-r3가 TF-15를 수용했다 |
| S3-6 TR-01·RE-05 fixture | CLOSED | K:142·K:223(bytes가 다른 두 revision), K:399(junction 대상이 라이브러리 밖) |
| S3-7 G-P10 메모 | CLOSED | C:319 ①~③. `assignments.md:526`에 "11파일"과 C00 승인이 있다 |
| S3-8 G-P14b 순서 | CLOSED | C:320. `assignments.md:536` |
| S3-9 결과 표시 guard | CLOSED | C:218, K:229, K:316 MA-27. 기존 guard는 `content.py:606-607`이다 |
| S3-10 b → c, TA-09 시점 | CLOSED | C:32·C:302·K:459. C:214 ②(임시 생성 전). K:218 TA-09는 임시·rename·store 읽기가 0이다. K:292 MA-07에서 TA-09를 뺐다 |

## 2. 분모·ID·층 재계산

### 2.1 분모와 ID

| 단위 | 산식(내 재계산) | 합 | r3 주장 |
| --- | --- | ---: | --- |
| a | TF 15(8+4+1+1+1) + TP 20 + TL 2 + TA 9 + TR 5 + TU 2 + TD 1 + TW 3 | 57 | 57, 일치 |
| b | CR 5 + CE 41(8×5+KBI) + RE 6 | 52 | 52, 일치 |
| c | CE-TYPE 10(8+LISTD+RETRY) | 10 | 10, 일치 |
| 합계 | | **119** | 119. decisions-r3 "accept 119 rows"와 일치한다 |

- **ID.** `case-ids.json`을 `python -I`로 다시 셌다. 119개이고 중복은 0이다.
  - 접두사가 단위와 맞다(`GSP03A`·`GSP03B`·`GSP03C`).
  - 선택 확장(b +10)과 겹치는 ID는 0이다.
  - cases.md 표(K:101-152, K:346-350, K:447)와 JSON이 같다.
- **변이 ID.**
  - a: MA-01~28이다.
    - 등가: 01·15
    - 필수 17: 02~14, 16, 23~25
    - 선택: 17~22, 26~28
  - b: 필수 MB-01·02·04·05·07, 선택 08·09
  - c: 필수 MB-03·06·11, 선택 10
  - 중복과 누락은 0이다. 필수 수는 a 17 / b 5 / c 3으로 r3 report §1과 같다. 단, MB-11의 내용은 S2-N1을 본다.
- **r2 → r3 차이 +7.** TW +3, TF-15 +1, TR-05 +1, c +2다(K:21-31). 114 + 5 = 119다.

### 2.2 층별 수(S2-3 반영 뒤)

- **a.**
  - unit 31 = TP 20 + TL 2 + TA 9
  - UI 26 = TF 15 + TR 5 + TU 2 + TD 1 + TW 3
  - K:16, K:480-481, `case_ids.py`의 단언과 같다.
  - 단, K:90·K:202의 "TP-14·16 표시는 UI에서 관측"에는 UI 행이 없다(S3-N3).
- **b.** e2e 49(CR 3·CE 41·RE 5) + ui 3(CR-04·05, RE-02)이다. C:270-271과 같다.
- **c.** e2e 10이다.

## 3. r3가 새로 넣은 사실 재확인

| # | r3 주장(위치) | 판정 | 근거 |
| --- | --- | --- | --- |
| 1 | GUI 경로의 삭제 신호는 `StateConflict("Session has a deletion intent")`와 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` 둘이다(C:70-72) | **OK** | `store.transcript` → `_load(self._db…)`(`store.py:608`) → `_live` → `library.get_session`(`:370-371`) → `Library._live`(`library.py:1124-1139`). `.tmp-` 잔여의 경로는 `_writer_names`(`:1058`) → `_writer_intent` 재발생(`:1036`) → `_live`가 DHU로 바꿈(`:1135-1137`)이다. 그래서 TR-05 기대 VE(DHU)가 맞다 |
| 2 | `CONTENT_SESSION_DELETED`는 사실상 도달하지 않는다(C:73, K:269) | **OK** | 같은 프로세스의 같은 RLock이다(`_coordination.py:28-30`, store·Library 모두 `root_mutex(root)`) |
| 3 | KeyError 위치: revision 없음은 `store.py:450`, 세션 없음은 `library.py:1290-1291`(C:73) | **OK(보충 S3-N1)** | 행 번호가 맞다. 그러나 `content_revisions`는 `ON DELETE CASCADE`다(`schema.py:57`). 그래서 세션 행만 없고 revision이 남는 갈래는 FK 아래에서 생기지 않는다. 게다가 **삭제 완료**(`library.py:3921` `DELETE FROM sessions`)가 GUI export에서 `_live`보다 먼저 `store.py:449-450` `KeyError(revision_id)`로 나타난다(`:454`가 `_live`). 기존 시험 `tests/unit/test_content.py:166-183`과 G-P12c 범위 초안 `build/g-p12c/scope-draft.md:50`이 이를 확인한다. r3 §1.1에는 이 사실이 없다 |
| 4 | 예약 이름 합집합(`CLOCK$` 포함, C:226-230) | **OK(표기 S3-N5)** | 세 출처의 행이 맞다. `_mb_name`은 base(첫 `.` 앞, 끝 공백 제거)를 비교하므로 "확장자 무관"과 맞다(`schema.py:924`). C:228은 `_mb_name`의 CON·PRN·AUX·NUL을 적지 않았지만, 다른 출처에 있어 합집합은 같다 |
| 5 | G-P12c 재사용 조건: 후보는 `args[0]`만 비교하므로 재사용 때 `len(args)==1`을 둔다(C:258) | **OK(표기 S3-N5)** | 후보 `content.py:61`. 덧붙여 후보의 DHU 판정은 예외 형을 보지 않는다(`:62`, 형 무관). r3 규칙 2는 VE·SC로 한정한다. 그래서 r3가 재사용하는 것은 상수 `_DELETED_CODES`뿐이고 분류 함수 `_unreadable_reason`은 아니다. GUI 경로에는 VE(DHU)만 있으므로 동작 차이는 0이다. C:74의 "정확히 일치하는 args만 분류한다"는 C:258과 어긋난다 |
| 6 | 정확 일치 선례 `app/desktop.py:366-367`, 파싱 금지 `jobs/failures.py:91` | **OK** | `error.args != ("Session has a deletion intent",)`이고, docstring은 "Never parse exception messages"다 |
| 7 | 9b7ad0a 이동: 인용에 걸리는 것은 `ui/main.py` +26행뿐이다(C:19) | **OK** | `git diff ddbb909 9b7ad0a`의 main.py hunk 두 개(`:457`, `:485`)가 모두 인용 행보다 앞이다. 확인한 것은 `export_selected` 985→1011, `time_ns` 992→1018, `_export` 997→1023, `run` 1508→1534, `Library(…defer_history=True)` 1513→1539다. `schema.py`도 바뀌었지만 `:90` 같은 행 치환과 `:3744` 뒤뿐이라 `:922-926`은 그대로다. `ai_bridge.py`·`content.py`·`content/store.py`·`cli.py`·`storage/`·`_artifact_io.py`·`app/desktop.py`·`domain/__init__.py`·`jobs/failures.py`·`ui/tasks.py`는 bytes가 같다 |
| 8 | `_safe.open_file`·`write_all`·`sync`·`atomic_json` 재확인 행(C:214) | **OK** | `_safe.py:155-170`, `:178-184`, `:187-189`, `:205-206` |
| 9 | TW-01: ContentStore에는 revision 삭제 공개 API가 없어 직접 SQL로 지운다(K:256) | **OK** | store에 delete 계열 공개 메서드가 0이다. `content_revisions`에는 BEFORE UPDATE trigger만 있고 DELETE trigger는 없다(`schema.py:57`, `store.py:315`). 그래서 실행할 수 있다 |
| 10 | N3-04: `_retry_deletion`의 첫 호출은 `deletion_generation`이고 ConsentStore는 그 뒤다 | **OK** | `cli.py:142`, `:146-147` |

## 4. 새 발견

### S2(1건): c의 구현 계약 전에 닫는다

**S2-N1 [c] 필수 변이 MB-11의 "`_error_code` 사용" 하위 변이는 c 10행 아래에서 등가다(변이 계획 오류, S2-2와 같은 종류).**
- K:473은 MB-11을 "catch-all이 삭제 계열 분기를 빠뜨림(삭제 계열에 `code` 없음 **또는 `_error_code` 사용**)"으로 정의하고, 검출 행을 CE-LISTD·RETRY-TYPE 2행으로 둔다.
- c의 모든 행은 `TypeError(canary)` 하나만 주입한다(K:438).
  - `_error_code(TypeError(canary))`: KeyError도 StateConflict도 아니므로 `"STORAGE_ERROR"`다(`cli.py:108-117`).
  - `_deletion_error_code(TypeError(canary))`: 첫 인자 canary가 `_DELETION_CODES`에도 identifier 문구에도 없으므로 `"STORAGE_ERROR"`다(`cli.py:130-137`).
  - 그래서 두 함수를 바꿔 써도 stdout(키 집합과 `code`)이 10행 모두에서 같다. K:455와 C:311도 "두 함수 모두 `STORAGE_ERROR`"라고 적었다.
- 죽는 것은 "code 키 누락" 하위 변이뿐이다. "`_error_code` 대체"는 생존한다. 반대 방향("finalize 계열에 `_deletion_error_code`")도 같다.
- 그래서 C-C2(C:311)의 "삭제 계열 2종은 `_deletion_error_code`, finalize·recover·`list --unfinished`는 `_error_code`" 중 **함수 선택**은 c 행으로 검증되지 않는다. "세 payload 분기 모두 행이 있다"는 키 집합에 대해서만 참이다.
- **요구(root 결정).** 다음 중 하나를 택한다.
  - ① S2-2 옵션 1과 같은 처리다. MB-11을 "삭제 계열 catch-all에서 `code` 키 누락"(필수, 2행이 죽임)으로 좁힌다. "`_error_code` 대체"는 canary 입력 아래 등가로 분류하고 정적 검토로 돌린다. C-C2에 "함수 선택은 첫 인자가 닫힌 code나 identifier 문구일 때만 관측된다. c 행은 키 집합과 `STORAGE_ERROR`만 본다"를 적는다. 분모(119)와 필수 수(c 3)는 바뀌지 않는다.
  - ② 구별 행 1개를 더한다. 예: LISTD에 `TypeError("DELETION_HISTORY_UNAVAILABLE")`를 주입하고 `code == "DELETION_HISTORY_UNAVAILABLE"`을 기대한다. 이 기대는 GD-P03-10a A 문구(C:183)에서 나온다. 그러면 c 11, 합 120이 되어 decisions-r3의 119 수용을 다시 정해야 한다.

### S3(5건): 구현 계약에서 보완하거나 문서를 맞춘다

**S3-N1 [a] 삭제 완료는 `KeyError(revision_id)`로 나타난다. TR-03·04 fixture와 `EXPORT_FAILED` 문구에 영향이 있다.**
- 사실(§3 #3).
  - 삭제가 끝나면 `DELETE FROM sessions`(`library.py:3921`)가 실행되고, FK(`library.py:295`, `store.py:292`)와 CASCADE(`schema.py:57`)로 revision 행도 지워진다.
  - 그래서 `_load`는 `_live`(`store.py:454`)보다 먼저 `KeyError`(`:450`)를 낸다(`tests/unit/test_content.py:179-183`).
  - `EXPORT_SESSION_DELETED`는 **의도가 아직 대기 중일 때만**(DELETE_PENDING, journal 의도) 나온다. 선례는 `test_content.py:170-175`로, 열린 ChunkWriter 때문에 `deleted`가 False다.
- **요구.**
  - ⓐ §1.1에 이 갈래를 적는다.
  - ⓑ TR-03·04 fixture가 의도를 대기 상태로 유지하도록 적는다. 소유자 없는 세션에서 `delete_session`을 부르면 즉시 완료되어 KeyError → `EXPORT_FAILED`가 되고, 행 기대가 깨진다.
  - ⓒ §4.3 `EXPORT_FAILED`의 "원본 보존 안내"(C:255)는 삭제 완료 뒤에는 거짓 안내가 된다. 규칙 3(KeyError)에 대해서는 G-P12c의 "missing" 문구 체계(후보 `content.py:48`, G-P12c decisions-r2 P7 "fourth generic wording")처럼 보존을 단정하지 않는 문구로 정한다. KeyError → `EXPORT_FAILED` 매핑 자체는 decisions-r2 그대로 둔다.

**S3-N2 [a] worker와 분류기의 모듈 위치가 정해지지 않았다. 잘못 두면 계층이 역전된다.**
- C-A7(C:217)은 `self.store.transcript`(ContentPanel의 store)라고 쓴다. §4.3(C:259)은 분류를 "같은 `content.py`에서 `_DELETED_CODES` 재사용"이라고 쓴다.
- 반면 cases의 TA는 "unit(게시 primitive와 **worker 함수**)"이고(K:92), 파일은 `tests/unit/test_gsp03a_export_target.py`(C:194)다. TA-01(store 거부)의 결과 code도 unit에서 단언한다(K:213).
- `ui/content.py`는 모듈 import 때 PySide6를 읽는다(`content.py:16-18`). PySide6는 선택 의존 `desktop`이다(`pyproject.toml:15`).
  - 분류를 `app/export_target.py`에 두면서 `_DELETED_CODES`를 import하면 app이 ui에 의존하게 된다.
  - §7(C:320)대로 G-P14b가 CLI에서 `export_target`을 import하면 CLI도 PySide6를 요구하게 된다.
- **요구.** 구현 계약에서 정한다. 예: `export_target`의 worker는 read·recheck callable을 받아 원 예외를 닫힌 실패로 돌려주고, 분류는 `content.py`가 한다. 그에 맞춰 TA-01의 unit 관측 대상(code인지 실패 종류인지)을 다시 적는다.

**S3-N3 [a] "TP-14·16 표시는 UI에서 관측"(K:90, K:202)에 해당하는 UI 행이 없다.**
- TP 20행은 모두 unit 31에 들어 있다(K:16, `case_ids.py`의 unit 집합). UI 26에는 TP가 없다.
- 그래서 `EXPORT_TARGET_INSIDE_LIBRARY`·`EXPORT_TARGET_UNSAFE`의 표시 문구를 보는 UI 행이 0이다. EXISTS 문구는 TW-03이 본다. UNSUPPORTED_FORMAT은 TF-13·15가, 삭제·이력·FAILED·busy는 TR·TW·TU가 본다.
- **요구.** 다음 중 하나를 택한다.
  - TP-14·16의 UI 대응 행을 ID로 둔다(UI +2, 분모는 root 결정).
  - 그 관측을 기존 UI 행의 부수 단언으로 지정한다.
  - 문구를 빼고, 표시는 "code → 손 문구 표" 단언 한 곳으로 둔다.

**S3-N4 [전 단위] decisions-r3와 문서 동기화.** r3는 decisions-r3(12:54)보다 먼저 쓰였다(12:51). 순서 자체는 모순이 없지만(§5), 다음 문구가 결정 전 상태로 남아 있다.
- C:32·C:302·C:322: c는 "G-P09b 착수 전 공개 **또는 병합**(root 결정)"이다. 결정은 "별도 단위, G-P09b 착수 전, G-P09b 15파일 불변"이다.
- C:323 §7 G-P09b 행: c가 G-P09b보다 먼저 공개되므로 GS-P03c 10행(특히 CE-EXPORT-TYPE의 `_export` seam)도 G-P09b의 회귀다. 이를 더한다.
- C:330-334 §8 DEF-P03-1: "다음 `ui/main.py` 단위에 배정 요청"이다. 결정은 "owner root, GS-P03b 뒤 자기 단위"다.
- C:318: "GS-P03a → GS-P09 순서를 **권한다**"이다. decisions-r2 order는 확정이다(C:197과 같게).
- report §2의 결정 요청 3건은 모두 결정됐다. C:343의 "이 r2도"는 r3다.

**S3-N5 [a] 표기 정밀도.**
- C:74 "정확히 일치하는 args만 분류" → 후보는 `args[0]`만 비교한다(C:258과 맞춘다).
- C:258-259: r3가 재사용하는 것은 상수 `_DELETED_CODES`뿐이다. G-P12c 분류 함수와는 DHU 형 조건(후보 `:62`는 형 무관)과 KeyError 문구가 다르다는 것을 한 줄로 적는다.
- C:254 `EXPORT_HISTORY_UNAVAILABLE` "G-P12c와 **같은 문구**"(K:237도 같음) → G-P12c 문구는 "…내용을 다시 표시하지 못했습니다"(후보 `:47`)라서 export 결과로는 사실이 아니다. "같은 체계·같은 사실, export에 맞춘 손 문구"로 고친다.
- C:228: `_mb_name` 집합에 CON·PRN·AUX·NUL도 있다고 적는다(합집합은 같다).

## 5. 단위 순서 일관성(b → c → G-P09b, a는 G-P12c 뒤)

| 위치 | 서술 | decisions-r2·r3와의 관계 |
| --- | --- | --- |
| C:30, C:197, C:321 | a는 G-P12c 공개 뒤, GS-P09 전 | 일치 |
| C:31, C:274-277, C:323 | b는 G-P09b 착수 전(그래서 G-P10 전) | 일치 |
| C:32, C:34, C:302, K:459 | b → c | 일치 |
| C:32, C:302, C:322 | c는 G-P09b 전 공개 **또는 병합** | 모순은 아니다. 결정(별도·G-P09b 전) 미반영 → S3-N4 |
| C:318 | a → GS-P09 "권한다" | 확정 순서보다 약한 표현 → S3-N4 |
| C:320 | GS-P03a가 G-P14b보다 먼저면 import 재사용 | 일치(계층 조건은 S3-N2) |

- **결론.** 어느 절도 b → c → G-P09b나 "a는 G-P12c 뒤"와 충돌하지 않는다.
- 쓰기 겹침도 0이다.
  - a: `content.py`·`export_target`
  - b: 시험만
  - c: `cli.py` 한 hunk
- G-P09b 15파일 집합(`g09:388`, `assignments.md:525`)은 바뀌지 않는다.

## 6. 미검증·한계

- 실행 0의 정적 검토다. S2-N1의 등가 판단은 `cli.py:108-137` 코드 읽기에 근거한다. 확실하지만 실행으로 확인하지 않았다.
- S3-N1의 삭제 완료 → KeyError는 기존 시험(`test_content.py:179-183`)이 보장한다. GUI export 경로에서의 재현은 0이다.
- r3의 미검증 목록(C:344-351)과 S2-2 추론(Windows 경로 해석, UNC anchor의 `GetDriveTypeW`)은 그대로 유효하다.
- G-P12c `_DELETED_CODES`·문구는 미공개 후보 기준이다. GS-P03a 구현 계약에서 공개본으로 다시 고정해야 한다.
