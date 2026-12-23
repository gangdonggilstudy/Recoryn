FACTCHECK — OK 101 / LINE 1 / WRONG 1 / UNCHECKABLE 1

# GS-P03 계약 r3 인용 사실 대조

- **대상:** `r3/contract.md`(C), `r3/cases.md`(K), `r3/response.md`(R). 위치는 `문서:행`이다.
- **기준:** `git show ddbb909:<path>`. 미추적 `docs/testing/g10-export-split-cases.md`·`g14-retention-diagnostics-cases.md`와 `build/` 아래 파일은 작업 트리를 읽었다.
- **방법:** 원문 읽기만 했다(Read, Grep, `git show`, `git log`/`git reflog`, `sha256sum`). `python -I -c`는 `work/case-ids.json` 계수에만 썼다. pytest·제품 코드·probe 실행은 0이다.
- **우선순위:** r2→r3 diff(`diff r2/contract.md r3/contract.md`)와 R 표의 변경 목록을 먼저 대조했다. r2에서 바뀌지 않은 인용은 같은 기준(`ddbb909`)으로 다시 읽어 묶음 행으로 적었다(95~104행).
- **판정:**
  - OK: 주장과 행이 원문과 맞다.
  - LINE: 주장은 맞고 행 번호만 어긋나거나 모자란다.
  - WRONG: 주장이 원문과 다르다.
  - UNCHECKABLE: 원문으로 확인할 수 없다.

## 1. 대조표

| 번호 | 문서와 위치 | 인용 | 주장 요지 | 판정 | 원문 근거 |
| --- | --- | --- | --- | --- | --- |
| 1 | C:19, R:11 | main `ddbb909` | `ddbb909`는 "r3 작성 때 HEAD와 같고", r1 이후 src·tests 변경은 0이다 | **WRONG** | `git reflog show main`: `9b7ad0a main@{2026-12-23 12:23:28 +0900}: merge 9b7ad0a…: Fast-forward`. r3 파일 mtime은 checkpoint 12:32, edit_contract.py 12:33, contract·cases 12:36, response 12:37이다. 그래서 r3를 쓸 때 HEAD는 이미 `9b7ad0a`였다. `git diff --stat ddbb909 9b7ad0a`: `src/recoryn/schema.py`(+73/-), `src/recoryn/ui/main.py`(+42/-16), `tests/ui/test_operation_busy_ui.py`(신규 624), `tests/unit/test_schema_catalog.py`, `tests/property/test_management_wire_case_space.py`, `docs/testing/g09-migration-backup-cases.md`(+209) 등 11파일. 영향: 기준을 `ddbb909`로 못박았으므로 행 인용 자체는 유효하다. 다만 현재 HEAD에서는 `ui/main.py`가 :485 뒤로 +26행 밀린다(`export_selected` :985→:1011, `time_ns` :992→:1018, `run` :1508→:1534). g09 :356·:388은 HEAD에서도 같은 행이다. 정정안: "ddbb909(r3 작성 때 HEAD는 9b7ad0a, ddbb909..9b7ad0a는 schema.py·ui/main.py·tests 변경)" |
| 2 | C:41 | `s3-bundle-plan.md:65` | 같은 GF-18 행의 "독립 golden bytes"는 P08 배분이다 | OK | :65 "P08 미디어 메타데이터/descriptor 호환 \| GF-15의 미디어 부분, GF-18의 golden bytes". :22에 "독립 golden bytes"가 있다 |
| 3 | C:68 | `store.py:364-382` | 본문은 `store.transcript` → `_load` → `ContentStore._live`로 읽는다 | OK | :605-608 `transcript`가 `self._load(self._db, revision_id, "transcript")`를 부른다. :451-454에서 `checked_session is None`이면 `self._live(connection, row["session_id"])`를 부른다. :364 `def _live`. :1075 `export_transcript`도 `self.transcript`를 부른다 |
| 4 | C:69 앞 | `store.py:286-288` | GUI store 연결 `self._db`는 Library와 같은 `db_path`다 | OK | :286-288 `self._db = sqlite3.connect(library.db_path, …)`. GUI store는 `ui/ai_bridge.py:325` `ContentStore(window.library)`다 |
| 5 | C:69 뒤 | `:370-371` | 그래서 `_live`는 먼저 `self.library.get_session`을 부른다 | OK(근거 보충) | :370 `if connection is self._db:`, :371 `self.library.get_session(session_id)`. 이 호출은 deleted_sessions 검사(:372-375)보다 앞이다. 다만 분기 조건은 db_path가 같다는 사실이 아니라 **연결 객체의 동일성**이다. 실제 근거는 `transcript`가 `self._db`를 넘기는 것(:608)이다. "그래서"의 근거로는 :286-288보다 :605-608이 맞다 |
| 6 | C:70 | `library.py:1124-1139` | `Library._live`가 내는 신호는 두 가지다 | OK(비고) | :1133-1137: `_writer_intent`가 `(ValueError, OSError, sqlite3.Error)`를 내면 `ValidationError(_HISTORY_UNAVAILABLE)`가 된다. :1138-1139: `intent`이면 `StateConflict("Session has a deletion intent")`다. 비고: 두 예외 말고도 :1131 `identifier`(ValidationError)와 :1132 `self._db`가 있다. 닫힌 Library에서 :1132는 :789-791에 따라 `ValueError("Library is closed")`를 낸다. 이것은 try 밖이라 DHU로 바뀌지 않는다. 둘 다 삭제 신호는 아니다 |
| 7 | C:71, R:62(N3-01) | `_writer_intent :1005-1041`, `:1027-1041` | deleted_sessions 행이나 journal 의도가 있으면 True가 되어 deletion intent StateConflict를 낸다. 행 확인은 :1027-1041이다 | OK(비고) | :1005 `def _writer_intent`. :1027-1030 `SELECT generation,status FROM deleted_sessions …`, :1031-1034 검증, :1041 `return f"{session_id}.json" in names or row is not None`. 비고: :1021-1025의 `_reserved_intents`·`_authority.known`도 True를 돌려준다 |
| 8 | C:72 | `:1135-1137` | 이력을 검증할 수 없으면 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`다 | OK | :1135-1137. :147 `_HISTORY_UNAVAILABLE = "DELETION_HISTORY_UNAVAILABLE"` |
| 9 | C:73 앞 | `store.py:375` | GUI export에서 `StateConflict("CONTENT_SESSION_DELETED")`는 사실상 도달하지 않는다 | OK(추론 성립) | :371 `get_session` → `library.py:1286` `_live` → `_writer_intent`(:1027-1041)가 같은 `deleted_sessions` 행을 먼저 본다. 행이 있으면 True(:1041)가 되어 :1139이고, 행이 이상하면 :1034·:1038을 거쳐 DHU(:1137)다. 두 검사는 같은 `root_mutex`(store.py:282, library.py:234) 안에서 돈다. 남는 경로는 다른 프로세스의 경쟁뿐이라 "사실상"이 맞다 |
| 10 | C:73 뒤 | `:450` | 세션이나 revision이 없으면 `KeyError`다 | **LINE**(보충) | revision 없음: `store.py:449-450` `if row is None: raise KeyError(revision_id)`. 세션 없음(행은 있고 sessions 행이 없을 때): `library.py:1290-1291` `if row is None: raise KeyError(session_id)`(`get_session`). `store.py:450`만으로는 세션 갈래를 덮지 못한다. 제안: "`store.py:450`, `library.py:1290-1291`" |
| 11 | C:74 앞 | `build/g-p12c/scope-draft.md:15` | G-P12c 범위 초안도 같은 두 예외를 명시한다 | OK | :15 "`StateConflict("Session has a deletion intent")` … `ValidationError("DELETION_HISTORY_UNAVAILABLE")`, `.tmp-` 잔여 … 출처는 `ContentStore._live` … → `Library._live`(… 1124~1139)" |
| 12 | C:74 중, R:63(N3-02) | `build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54` | 후보는 모듈 상수 `_DELETED_CODES`로 정확히 일치하는 args만 분류한다 | OK(비고) | :54 `_DELETED_CODES = frozenset({"Session has a deletion intent", "CONTENT_SESSION_DELETED"})`. 분류 함수 :58-68 `_unreadable_reason`: KeyError → "missing", `code = error.args[0] if error.args else None`, `code == "DELETION_HISTORY_UNAVAILABLE"` → "history", `isinstance(error, StateConflict) and code in _DELETED_CODES` → "deleted". 비고: 후보는 **첫 인자** 정확 일치다. C §4.3이 적은 "args 튜플 정확 일치"(`args == (…,)`)와 미세하게 다르다(인자가 2개 이상이면 갈림). 이력 문구는 :47 `_UNREADABLE_TEXT["history"]`에 있다 |
| 13 | C:74 뒤 | root G-P12c 판정 | "KeyError 문구를 삭제 문구와 분리(거짓 삭제 안내 금지)" | OK | `build/g-p12c/decisions-r1.json:11` "separate the KeyError (missing/folder-only, C3) message from the deleted-session message (no false deletion notice)" |
| 14 | C:95, R:29(S3-2) | `tests/integration/test_network_boundary.py:49`, `tests/e2e/test_cli.py:25` | `--version`과 `--help` 호출을 빼면 모든 CLI 시험이 `--root`를 명시한다 | OK | network_boundary :49 `sys.argv = ["recoryn", "--help"]`. test_cli :25 `run_cli("--version")`. `git grep`으로 tests의 `run_cli(`·`main([`·`"recoryn",` 가운데 `--root`가 없는 호출을 찾았다. 이 둘과 정의 행만 나왔다 |
| 15 | C:179 | decisions-r2 | GD-P03-10a·10b·13 A, R-08 수용, DEF-P03-1 보류 | OK | `../decisions-r2.json` root_decisions: "GD-P03-10a": "A", "GD-P03-10b": "A", "GD-P03-13": "A (transcript-<session12>-<revision8>.<ext>)", "R-08": "accept a 52 (+UI rows from S2-3 recounted)", "DEF-P03-1": "held, assign later" |
| 16 | C:185, C:213 | GD-P03-13 | 기본 이름 `transcript-<session12>-<revision8>.<ext>`, ext는 처음 필터 SRT의 `srt` | OK | decisions-r2 GD-P03-13. `ui/content.py:948` 필터 문자열이 `"SRT (*.srt);;…"`로 시작한다 |
| 17 | C:197, C:34 | decisions-r2 order | a는 G-P12c 공개 뒤·GS-P09 전, b → c, b는 G-P09b 전 | OK | decisions-r2 "order": "b -> c; b before G-P09b; a after G-P12c publish and before GS-P09" |
| 18 | C:214 ④ | `_safe.py:155-170` | `open_file(path, "xb")`: O_EXCL, 열기 전후 `check_path`, identity | OK | :156 `check_path(path)`, :157 `os.O_WRONLY \| os.O_CREAT \| os.O_EXCL`("rb"가 아니면), :158 `O_NOFOLLOW`, :161 `check_path(path)`, :162-164 `(st_dev, st_ino)` 비교 → "File changed during open", :165-166 일반 파일·nlink 1, :168-170 실패 시 fd를 닫는다 |
| 19 | C:214 ⑤ | `:178-184` | `write_all`: 0바이트 진행이면 OSError | OK | :182-183 `if written is None or written <= 0: raise OSError("Short write")`, :184 나머지를 다시 쓴다 |
| 20 | C:214 ⑥ | `:187-189` | `sync` | OK | :188 `stream.flush()`, :189 `os.fsync(stream.fileno())` |
| 21 | C:214 ⑦ | `atomic_json` 선례 `:205-206` | 게시 직전 대상·임시의 `check_path` | OK | :205 `check_path(path)`, :206 `check_path(temporary)`, :207 `os.replace`(OBS-P03-4와 일치) |
| 22 | C:217 | C-A7 | rename 직전 `self.store.transcript(revision_id)`를 다시 부른다. 공개 API이고 `_load` → `_live` → `library.get_session`이다 | OK | store.py :605-608(공개 메서드), :454, :370-371. ③의 `export_transcript`도 :1075에서 같은 `transcript`를 부른다. 권위가 같다 |
| 23 | C:218 | `ai_bridge.py:426-432` | 실제 `DesktopAI.operation`의 실패 경로는 항상 `job_status`에 "AI 작업 중단"을 쓴다 | OK | :426 `def failure(code)`, :429 `if not self._shutting_down:`, :432 `self.panel.job_status.setText("AI 작업 중단: " + code + " · 원본은 보존됩니다.")`. "항상"은 종료 중이 아닐 때다 |
| 24 | C:218, R:36(S3-9) | `content.py:606-607` | 기존 guard는 `session_id`·`view_generation`이 같을 때만 쓴다 | OK | :606 `def failed(code: str) -> None:`, :607 `if self.session_id == session_id and self.view_generation == generation:` |
| 25 | C:226, R:31(S3-4), R:64(N3-03) | `_safe.py:27-35` | `_safe.identifier`의 예약 집합은 CON·PRN·AUX·NUL·COM0~9·LPT0~9이고, 대소문자를 무시하며, 상수가 아니라 함수 안 집합이다 | OK | :27 `if value.upper() in {`, :28-31 "CON"·"PRN"·"AUX"·"NUL", :32 `*(f"COM{i}" for i in range(10))`, :33 `*(f"LPT{i}" for i in range(10))`, :35 `raise ValidationError("Reserved identifier")`. 함수 `identifier`(:24) 안의 literal이다 |
| 26 | C:226 | Windows 예약 이름 | `CONIN$`·`CONOUT$`와 위첨자 `COM¹~³`·`LPT¹~³`는 Windows 예약 이름이다 | UNCHECKABLE | 저장소 밖 Windows 문서 사실이라 원문 읽기로 확인할 수 없다. 저장소 안 선례: `ddbb909:src/recoryn/schema.py:925-926` `_mb_name`이 `{"CON","PRN","AUX","NUL","CLOCK$","CONIN$","CONOUT$"}` + `COM`/`LPT` × `"123456789¹²³"`를 거부한다. §3 관찰 2를 본다 |
| 27 | C:230, R:18(S2-2) | `_artifact_io.py:216-220` | `local_path`도 접두 검사와 "드라이브 문자 아님" 검사를 겹쳐 둔다 | OK | :216-217 `text.startswith(("\\\\", "//"))` → `PATH_NOT_LOCAL`, :219-220 `not candidate.is_absolute() or len(candidate.drive) != 2 or candidate.drive[1] != ":"` → `PATH_NOT_ABSOLUTE`. 선례의 세부 reason은 서로 다르다. 상위 code는 둘 다 `CAPABILITY_UNSUPPORTED`다 |
| 28 | C:232, R:30(S3-3) | `_safe.py:117-118` | `check_path`는 협력 프로세스 경계이고, 같은 사용자 권한의 디렉터리 교체 경쟁은 막지 않는다 | OK | :117-118 "This is a cooperating-process boundary, not an OS sandbox against an attacker with the same user's permissions racing directory replacement." |
| 29 | C:254 | `jobs/failures.py:91` | 메시지 문자열을 파싱하지 않는다 | OK | :91 `"""Never parse exception messages or persist arbitrary SDK text."""` |
| 30 | C:255 | `app/desktop.py:366-367` | 정확 args 일치 선례 | OK | :366 `except StateConflict as error:`, :367 `if error.args != ("Session has a deletion intent",):` → :368 `raise` |
| 31 | C:256-258 | 분류 규칙 1~3 | 규칙 1의 두 문자열, 규칙 2의 DHU가 ValidationError 또는 StateConflict, 규칙 3의 KeyError가 실제 신호와 맞는다 | OK | 규칙 1: library.py:1139, store.py:375. 규칙 2: library.py:1137 `ValidationError`. `StateConflict("DELETION_HISTORY_UNAVAILABLE")` 선례는 ai_bridge.py:390-392와 후보 content.py:51-52 주석이다. 규칙 3: store.py:450, library.py:1291 |
| 32 | C:271, C:319, R:21(S2-5) | `g09-migration-backup-cases.md:388` | G-P09b는 `cli.py`·`ui/main.py`를 쓰고 15파일이다 | OK | :388 "G-P09b \| maintenance/__init__.py·backup.py·restore.py, app/maintenance.py, ui/maintenance.py·main.py·privacy.py, cli.py(같은 source root, 8개) \| 신규/공유6 … 이 문서1 \| 15" |
| 33 | C:271, C:319, R:21 | `g09:356` | G-P09b가 `cli._export`를 reader 수명에 연결한다 | OK | :356 "G-P09b는 기존 cli._export도 이 reader 수명에 연결한다" |
| 34 | C:272 | `cli.py:216`, `main.py:985-1001` | CE-EXPORT seam과 RE-02 위치 | OK | cli :216 `session = library.get_session(session_id)`(`_export` 첫 줄). main :985 `def export_selected` ~ :1001. 현재 HEAD에서는 :1011-1027이다(1번) |
| 35 | C:273, R:21 | `assignments.md:526` | G-P10은 G-P09 push 뒤에 시작한다 | OK | :526 "구현은 G-P04·G-P05·G-P09 push 뒤", "④G-P15·G-P08·G-P09a/b 선행" |
| 36 | C:287 | `cli.py:220`, `storage/library.py:2712-2741` | `_export`가 매번 `write_manifest`로 `manifest.json`을 다시 쓰고 `UPDATE sessions`를 한다 | OK | cli :220 `library.write_manifest(session_id)`. library :2712 `def write_manifest`, :2720 `sessions/{session_id}/manifest.json`, :2737 `"UPDATE sessions SET manifest_sync_pending=0 "` |
| 37 | C:298 | G-P09b 승인 15파일 | 병합하면 G-P09b의 승인된 15파일 집합을 개정해야 한다 | OK | assignments.md:525 G-P09 "APPROVED — 계약안 46e9cc60…9412 C00 승인(조건: 두 push 단위로 분할)". g09:388 15 |
| 38 | C:183, C:307 | `_error_code`·`_deletion_error_code` | 집합 밖 예외는 두 함수 모두 `STORAGE_ERROR`다 | OK(비고) | `_error_code` :112-117: KeyError·StateConflict가 아니면 :117 STORAGE_ERROR다. 집합 밖 예외는 ValueError 하위가 아니므로 StateConflict일 수 없어 항상 STORAGE_ERROR다. `_deletion_error_code` :130-137은 **예외 형을 보지 않고** 단일 `args[0]`만 본다. 집합 밖 예외라도 인자가 `_DELETION_CODES` 원소(:120-127)이거나 `"Unsafe identifier"`·`"Reserved identifier"`이면 그 code나 `INVALID_SESSION_ID`가 된다. canary 행(K c.2)에서는 STORAGE_ERROR가 맞다. r2 대조 45행과 같은 비고다 |
| 39 | C:307 | C-C2 분기 | 삭제 계열 2종은 `_deletion_error_code`, finalize·recover·`list --unfinished`는 `_error_code`, 그 밖은 `code`가 없다 | OK | cli :404-406 `deletion` 정의, :467-468 `if deletion: payload["code"] = _deletion_error_code(error)`, :469-472 `elif args.command in {"finalize", "recover"} or (… unfinished): _error_code` |
| 40 | C:315 ②, R:34(S3-7) | `assignments.md:526` "11파일" | G-P10의 11파일은 C00 승인 집합이다 | OK | :526 "계약안 §9의 11파일", "C00 승인", "11파일 유지" |
| 41 | C:315 ①, C:288 | RE-06 `FileExistsError`, RE-04·05 `ValueError` | `_output_directory`의 예외 형 | OK | cli :193-194 UNC → `ValueError`, :201-204 링크·재분석 → `ValueError`, :208 `mkdir(parents=True, exist_ok=False)` → 기존 디렉터리면 `FileExistsError`. :464의 `OSError`로 잡혀 :466 `type(error).__name__`이 된다 |
| 42 | C:316, R:35(S3-8) | `assignments.md:536` | G-P14b는 G-P10 뒤이고 20파일이다 | OK | :536 "G-P14b(진단 20파일)", "구현은 G-P04·G-P05·G-P08·G-P09·G-P10 push 뒤" |
| 43 | C:11-15, R:5-7 | 입력 해시 | r1 `caa480f9…`·`6655b17c…`·`4a77698d…`, root eval `89439833…`, r2 contract `cfac5ef9…`, r2 cases `6bd4acb0…`, 검토 `9ae9c543…` | OK | `sha256sum` 앞 16자: contract-draft `caa480f9ae7a3572`, cases-draft `6655b17ce6115d5e`, report `4a77698de3d75553`, root-eval/eval `89439833676026df`, r2/contract `cfac5ef90c569ae6`, r2/cases `6bd4acb0faa158cf`, r2-review-root/report `9ae9c54370533fd5`(decisions-r2 input과 같다) |
| 44 | R:9 | `work/edit_contract.py` | 정확히 한 번 적용되는 수정 28개 | OK | `EDITS` 튜플 28개(`grep -c '^    ('` = 28), :130 `assert text.count(old) == 1`. "행 번호 정정 1개"는 스크립트 밖 작업이라 확인 대상에서 뺐다 |
| 45 | R:17(S2-1) | 확인한 원문 열 | `store.py:286-288`·`:370-371`·`:375`·`:450`, `library.py:1005-1041`·`:1124-1139`, `desktop.py:366-367`, 후보 `content.py:54`, `jobs/failures.py:91` | OK | 4·5·9·10·7·6·30·12·29번 행과 같다. `:450`의 세션 갈래 보충은 10번 행이다 |
| 46 | R:17 반영 | S2-1 반영 위치 | C §1.1 재작성, §4.3 분류 규칙, `EXPORT_HISTORY_UNAVAILABLE`, C-A7 API, TR-03·04 수정, TR-05 추가, TW-01 규칙 3, MA-24·25 필수 | OK | C:67-75, C:250, C:254-259, C:217. K:230-238, K:257, K:302-303 |
| 47 | R:18(S2-2) | 반영 위치 | MA-01·15 등가, MA-23 필수, I7 spy에 드라이브 probe, TP-02~05 probe 0, 필수 17, C §4.2 겹침 문단 | OK | K:278-281, K:301, K:55-56, K:205, K:276 "필수 17", C:230 |
| 48 | R:19(S2-3) | `ai_bridge.py:426-432` | TW 3행, MA-13 → TW-02, TA unit 재정의, unit 31 / UI 26, TP 표시는 TP-14·16 | OK | 23번 행. K:96, K:150-152, K:298, K:92, K:16, K:90·:202 |
| 49 | R:20(S2-4) | `cli.py:283-284` | `export.json`은 `"x"`로 쓰는 완료 marker다 | OK | :282 주석 "The index is the completion marker", :283 `(destination / "export.json").open("x", encoding="utf-8")`, :284 `json.dump(manifest, …)`. 반영: C:287, K:395-396, C:315 |
| 50 | R:21(S2-5) | `g09:356`·`:388`, `assignments.md:526` | b는 G-P09b 착수 전, §7 G-P09b 행 | OK | 32·33·35번 행. C:31, C:270-274, C:319 |
| 51 | R:22(S2-6), K:444-445 | `cli.py:130-137`, `:142`, `:418`, `:467-468` | LISTD 주입은 `pending_deletions`, RETRY 주입은 `deletion_generation`, 삭제 계열 code 분기 | OK | :418 `result = library.pending_deletions()`, :142 `generation = library.deletion_generation(session_id)`(`_retry_deletion`의 첫 Library 호출), :130-137 `_deletion_error_code`, :467-468. 두 명령 모두 앞선 Library 호출은 :412 `check_management_history`뿐이다 |
| 52 | R:28(S3-1) | `s3-bundle-plan.md:65` | golden bytes는 P08이다 | OK | 2번 행 |
| 53 | R:30(S3-3) | `_safe.py:117-118`·`:155-170`·`:178-189`·`:205-206` | 재사용 primitive와 잔여 위험 | OK | 18~21·28번 행 |
| 54 | R:43-48 | root 판정 반영 위치 | GD-P03-10a → §3.2·C-C2, 10b → C-C3, 13 → §3.2·C-A3, R-08 → K §0 a 57, order → 단위 표·§4.1·§5.1·§6.1, DEF-P03-1 → §8 | OK | C:177-185, C:307-308, C:213, K:16, C:34·:197·:270·:298, C:326-330 |
| 55 | R:52, K:31 | "합 114" | 판정 문구 114는 a 52 + b 52 + c 10이다 | OK | decisions-r2 S2-6 "(c 10, total 114)", R-08 "accept a 52" |
| 56 | R:65(N3-04) | `cli.py:140-148` | `_retry_deletion`의 첫 Library 호출은 `deletion_generation`이고, ConsentStore는 그 뒤에 연다 | OK | :142 `deletion_generation`, :143-144 None이면 NOT_PENDING, :145-148 `ConsentStore(…)` → `revoke_session` |
| 57 | R:69 | decisions-r2 next_review | 비작성자 검토는 pB·p9가 아닌 세션이 한다 | OK | decisions-r2 "next_review": "non-author (not pB, not p9)" |
| 58 | K:170 | `store.py:546-557`, `models.py:33-41`, `store.py:52-60`, `:475-477` | json 손 dict의 근거. r2 검토가 원문과 대조했다 | OK | store :546 `revision_id = uuid4().hex`, :547-557 body 키 9개. models :33-41 Segment 8필드(기본값 speaker None, provenance "audio", track_id None, timing_quality "model"). store :52-60 기본 coverage. :475-477 `revision_type`·`kind` setdefault·`content_hash`. r2-review-root/report.md:77-83이 대조를 기록했다(그 문서는 body를 `:547-557`로 적는다) |
| 59 | K:332 | `cli.py:411-412` | KBI 주입 지점은 공통 preflight다 | OK | :411 `if args.command != "simulate":`, :412 `library.check_management_history()`. :461-463 `except KeyboardInterrupt` |
| 60 | K:337 | `cli.py:216` | EXPORT 주입은 `_export`의 첫 `get_session`이다 | OK | :216. 그 앞 Library 호출은 :412뿐이다 |
| 61 | K:338 | `app/recording.py:112` | SIMULATE 주입은 `RecordingService.__init__`의 `create_session`이다 | OK | :112 `library.create_session(self.session_id)`. simulate는 :411에서 preflight를 건너뛴다 |
| 62 | K:455 | c.2 LISTD·RETRY `code` | `_deletion_error_code(TypeError(canary))` = `"STORAGE_ERROR"` | OK(손 추적) | :132 `code = error.args[0] if len(error.args) == 1`이므로 code는 canary 문자열 `"GSP03_CANARY C:\GSP03\secret tok-5f1e"`다. :133 `_DELETION_CODES`(:120-127) 4원소에 없다. :135 `"Unsafe identifier"`·`"Reserved identifier"`도 아니다. 그래서 :137 `"STORAGE_ERROR"`다. 인자가 없거나 2개 이상이어도 code=None → :137이다 |
| 63 | K:454 | c.2 LISTU·FINALIZE·RECOVER `code` | `_error_code(TypeError)` = `"STORAGE_ERROR"` | OK | :112 KeyError 아님, :114 StateConflict 아님 → :117 |
| 64 | K:458 | c.2 BASE 10행 FAIL | ddbb909에서는 TypeError가 `main` 밖으로 나간다 | OK | :464 `except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError)`에 TypeError가 없고, 그 뒤에 except가 없다(:474가 끝) |
| 65 | K:235-238 | TR-05 | 실제 `deletion-journal/.tmp-` 잔여 → ③에서 `ValidationError("DELETION_HISTORY_UNAVAILABLE")` | OK(원문 추적) | library :1054 `unfinished = any(name.startswith(".tmp-") …)` → :1058 `raise ValidationError("Incomplete deletion intent")` → :1036-1037 그대로 다시 던짐 → `_live` :1135-1137 DHU. 항목이 바뀌면 `_index_current`(:954-961)가 False다 |
| 66 | K:256-257 | TW-01 | revision을 지우면 ③에서 `KeyError`(삭제 문구 아님) | OK(비고) | store :446-450 행이 없으면 `_live` 전에 `KeyError(revision_id)`다. 비고: ContentStore에는 revision 삭제 공개 API가 없다(`DELETE FROM content_revisions` 0건). :314-316 trigger는 UPDATE만 막는다. 그래서 fixture는 직접 SQL을 쓴다 |
| 67 | K:58 | `tests/e2e/test_cli_finalize.py:249` | junction은 `_winapi.CreateJunction`으로 만든다 | OK | :249 `_winapi.CreateJunction(str(outside), str(link))` |
| 68 | K:273-274 | `tests/unit/test_content.py:107-122`, `tests/e2e/test_ai_workflow.py:139` | store 형식 oracle, 고정 전사 SRT 재생성 동일성 | OK | test_content :107 함수 정의 ~ :121. test_ai_workflow :139 `assert content.export_transcript(transcript["revision_id"], "srt") == first` |
| 69 | K:410-413 | b.4 기존 시험 | `test_cli.py:53`, `test_app_service.py:249-260`, `test_cli_finalize.py:108`·`:121-137`, `test_recovery_ui.py:549-576`, `test_cli_pending_deletions.py:176-209` | OK | test_cli :53 같은 대상 재export `returncode == 1`. app_service :249-253 거부·첫 결과·원본 불변, :254-260 `root / "forbidden"` 거부. finalize :108 root 미노출, :121-137 refusal 키 집합. recovery_ui :549 `test_u5_finalize_then_export_from_the_list` ~ :576. pending_deletions :176-209 32행 parametrize |
| 70 | K:16 | §0 a | TF 15 + TP 20 + TL 2 + TA 9 + TR 5 + TU 2 + TD 1 + TW 3 = 57 | OK | 산술 57. case-ids.json counts a 57, 가족별 {TF 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3} |
| 71 | K:16 | §0 층 | unit 31(TP·TL·TA) / UI 26(TF·TR·TU·TD·TW) | OK | 20+2+9 = 31, 15+5+2+1+3 = 26. case-ids.json에서 TP·TL·TA 31, 나머지 26 |
| 72 | K:17 | §0 b | CR 5 + CE 41(8×5+1) + RE 6 = 52, e2e 49 / ui 3 | OK | 52. e2e = CR CLI 3 + CE 41 + RE CLI 5 = 49. ui = CR GUI 2 + RE-02 1 = 3. case-ids.json b 52(CR 5, CE 41, RE 6) |
| 73 | K:18-19 | §0 c·합 | c 10, 합 119 | OK | case-ids.json c 10, total 119. 119개 ID가 모두 다르다(`len(set)` 119). 파일 sha256 `85876237eb99…`가 checkpoint `85876237…`와 같다 |
| 74 | K:21-28 | r2 112 → +7 | a +3 +1 +1, c +2 | OK | r2/cases.md:16 "**112**". 112 + 5 + 2 = 119 |
| 75 | K:33 | 선택지별 차이 | 삭제 계열 2명령을 b CE에 넣으면 +10 | OK | 2 × 5 = 10. case-ids.json "optional": {"b": 10}. 분모와 교집합은 0이다(case_ids.py assert) |
| 76 | K:89-97 | a.2 표 | TF 산식 8+4+1+1+1 = 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3, 합계 57 | OK | 산술과 70번 행 |
| 77 | K:101-152 | a.2 ID 대응 | TF-01~15, TP-01~20, TL-01~02, TA-01~09, TR-01~05, TU-01~02, TD-01, TW-01~03 | OK | case-ids.json a 57개와 하나씩 같다 |
| 78 | K:276-303 | a.6 필수 | 필수 17이고, 검출 행 ID가 존재한다 | OK | 필수 ID: MA-02~14·16·23·24·25 = 13 + 1 + 3 = 17. 검출 행 TP-06·14·15·11·12·07·10·01~06, TA-05·03·04·06·08, TW-03·02·01, TR-03·01·02·05, TD-01, TF-09~12, TU-02. 모두 case-ids.json에 있다. 괄호 안 언급 TP-16·TA-02·TA-09도 있다 |
| 79 | K:305-317 | a.6 선택 | MA-17~22·26~28(9), 검출 행 ID | OK | TA-04, TP-08·09·15·17, TA-09, TD-01, TF-01~06·09~12·14, TF-15, TR-02, TR-04·05. 모두 있다. MA-01~28이 빠짐과 중복 없이 쓰였다(01·15는 등가로 분류) |
| 80 | K:415-430 | b.5 | 필수 5(MB-01·02·04·05·07), 검출 행, MB-08 15행 | OK | CR-03, CE 40행(KBI 제외 8×5), RE-06·03·04·05가 있다. MB-08 = LISTU·FINALIZE·RECOVER 3 × 5 = 15. MB-09 CE-KBI가 있다 |
| 81 | K:467-475 | c.4 | 필수 3(MB-03·06·11), MB-11 → CE-LISTD·RETRY-TYPE 2행, MB-10 5행 | OK | `GSP03C-CE-LISTD-TYPE`·`GSP03C-CE-RETRY-TYPE`가 case-ids.json c에 있다. MB-10 = LISTU·FINALIZE·RECOVER·LISTD·RETRY 5. MB-01~11이 b·c에 걸쳐 중복 없이 쓰였다 |
| 82 | C:266-267 | §5.1 b 파일별 행 | CR CLI 3, CE 41, RE CLI 5 / CR GUI 2, RE GUI 1 | OK | K:325-327과 같고, 합 49 + 3 = 52 |
| 83 | K:479-487 | §2 실행 방식 | a unit 31(TP 20, TL 2, TA 9) / UI 26(TF 15, TR 5, TU 2, TD 1, TW 3), b RE 5(CLI), UI 3 | OK | 70~72번 행과 같다 |
| 84 | K:30 | 분류 규칙 대응 | 규칙 1은 TR-03·04, 규칙 3은 TW-01, 규칙 2는 TR-05 | OK | K:230-238, K:257. C §4.3 규칙 번호(C:256-258)와 같다 |
| 85 | R:54-56 | +3 TW, +1 TF-15, +1 TR-05 | a 57 = 52 + 5 | OK | 74번 행 |
| 86 | R:37(S3-10) | MA-07 검출에서 TA-09 제외, TA-09 임시·rename·store 읽기 0 | 반영 확인 | OK | K:292 "TA-03·04·05·06·08(… TA-09는 임시를 만들지 않음)", K:218 |
| 87 | C:49 | `src/recoryn/ui/content.py:941-961` | 전사 GUI export 위치 | OK | :941 `def export` ~ :961 `self.operation(write, …)` |
| 88 | C:51 | `:944-949`, `:947`, `:952`, `:956-959` | dialog, 고정 기본 이름, Path, 검증 없는 `open("x")` | OK | :944-949 `getSaveFileName(...)`, :947 `"transcript.srt"`, :952 `path = Path(filename)`, :958 `path.open("x", encoding="utf-8", newline="\n")` |
| 89 | C:53-56 | `:953`, `store.py:1074-1081`, `:1078-1079`, `:1086-1087`, `tests/unit/test_content.py:108-113`, `store.py:27-33`, `:546` | 형식·txt CR·json 비결정 | OK | content :953 `path.suffix.lower().lstrip(".")`. store :1081 `UNSUPPORTED_TRANSCRIPT_EXPORT`, :1079 `"\n".join`, :1086-1087 CR 치환·빈 줄 제거, :27-33 `_encode`(sort_keys·separators·ensure_ascii=False), :546 uuid4. test_content :110·:112 |
| 90 | C:59-62 | `ui/ai_bridge.py:385-433`, `:409-420`, `ui/tasks.py:69-84`, `ai_bridge.py:432`, `:381-382`, `content.py:961` | 실패 표시 두 갈래, AI lane 거절 | OK | ai_bridge :390-399 NormalizedFailure, :410-415 `_show_preparation(value, kind=preparation_kind, …)`, :402 `raise`. tasks :82-84 `OPERATION_FAILED_MEDIA_PRESERVED`. ai_bridge :432 job_status, :381-382 `return False`. content :961은 반환값을 무시한다 |
| 91 | C:64-66 | `:942-943`, `:954`, `:622-624` | revision None이면 무동작, dialog 뒤 revision 읽기, `show_transcript(None)` | OK | :942-943, :954 `self.revision["revision_id"]`, :622 `def show_transcript`, :624 `self.revision = revision` |
| 92 | C:76 | `tests/unit/test_content.py:107-122` | store 형식 oracle | OK | 68번 행 |
| 93 | C:78-90 | `cli.py:192-287`·`:192-209`·`:208`·`:282-287`·`:343`, `main.py:985-1001`·`:995-997`·`:992`·`:1000`, `tests/e2e/test_health_export.py:75-90`, `test_cli.py:53`, `test_app_service.py:249-253` | 오디오 export 현재 사실 | OK | cli :193-208, :283-286 export.json "x"·fsync, :343 `open("xb")`. main :992 `time.time_ns()`, :995-997 `_export`, :1000 절대 경로 문구. health_export :88-90 export.json 없음. 69번 행 |
| 94 | C:94-118 | `cli.py:21-23`·`:40`·`:391-474`·`:393-400`·`:411-412`·`:461-463`·`:464-474`·`:404-406`·`:130-137`·`:108-117`·`:440-444`, `ui/main.py:1508-1512`, `pyproject.toml:41`, `app/device_policy.py:95-100`, `tests/integration/test_device_policy.py:412-415`, `tests/e2e/test_cli_pending_deletions.py:30-41`·`:176-209` | CLI·GUI 기본 root, 명령 분기, 잡히는 예외, 기존 32행 | OK | cli :22-23, :40 `default=_default_root()`, :393-400 gui 분기는 try 밖, :442-444 일반 delete. main :1511 `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"`. pyproject :41 `recoryn-desktop = "recoryn.ui:launch"`. device_policy :98-99 `if not base: raise _Unavailable`. test_device_policy :412-415. pending :30-41 COMMANDS 4 × FIXTURES 4 × MODES 2 = 32 |
| 95 | C:122-132 | `g10:207-214`·`:101`·`:107-108`·`:58`·`:72`, `g09:94`·`:97`·`:70`·`:356`·`:387-388`, `g14:309`·`:151` | 선행 계약 대조 | OK | g10 :207 "11파일 = source4 + 신규 시험6 + 문서1", :101, :107, :58 파일명, :72 schema_version 2. g09 :94, :97 `backup.json`, :70 내보내기 입장 차단, :387-388. g14 :309 `cli.py`, :151 새 로컬 파일·소유 TEMP·원자 no-replace. 미추적 문서 mtime은 11-23·11-24로 r2 이후 바뀌지 않았다 |
| 96 | C:136-144 | `_safe.py:114-131`·`:155`·`:178`·`:187`·`:192-207`, `_artifact_io.local_path :213-230`·`:56`, `assignments.md:532`·`:526`·`:536`, `g09:388`, `s3-bundle-plan.md:66` | 기존 경로 검사 다섯 곳, G-P12c PLANNED, 사슬, GS-P09 파일 | OK | 18~21번 행, _artifact_io :56 `DRIVE_ALLOWED = frozenset({2, 3, 6})`, :213-230. assignments :532 "PLANNED". s3 :66 "content/models.py·store.py, …, ui/content.py·ai_bridge.py" |
| 97 | C:40-45 | `s3-bundle-plan.md:27`·`:22`·`:48`·`:60`·`:79`·`:88`, `next-wave-survey.md:202-214` | §0 근거 | OK | s3 :27 G01BR-15 "보안 검토 필수", :22 GF-18, :48 분기 구분, :60 P03, :79 "P03은 export 경로만", :88 "P03의 기존 파일 기본 거부/명시 원자 교체 중 정책 … 계약 단계에서 승인". survey :202 "### 8. GS-P03", :211 G10 착수 전 |
| 98 | C:28 | `push-units.md:9-14` | 단위 유형 표 | OK | :12 "기능·오류 수정", :13 "시험 보강" |
| 99 | C:269 | `push-units.md:45` | 실패하는 시험만 공개 금지 | OK | :45 "실패하는 시험만 main에 push하지 않는다" |
| 100 | C:275-278 | `tests/ui/conftest.py:18-35` | GUI 행 격리(default_policy_store, LOCALAPPDATA) | OK | :18 autouse fixture, :30 `patch.setattr(main_module, "default_policy_store", store)`, :31 `patch.setenv("LOCALAPPDATA", …)`, :35 `patch.undo()` |
| 101 | C:21-24 | 옛 기준 대응 | `content.py:375/386/392` → `:944/952/958`, `cli.py:420` → `:464-474` | OK | 새 행 :944 dialog, :952 Path, :958 open("x"). cli :464-474 except 블록 |
| 102 | C:320, C:331 | `s3-bundle-plan.md:67`, `main.py:1000` | GS-P10 공개 exporter, 절대 경로 성공 문구 | OK | s3 :67 "CLI에서 공유할 공개 exporter". main :1000 `"오디오 내보내기 완료: " + str(destination)` |
| 103 | C:85 | `tests/e2e/test_health_export.py:75-90` | 실패하면 marker 없이 부분 폴더가 남는다 | OK | :84-90 `capture_health_details` OSError 주입 → `not (tmp_path / "out" / "export.json").exists()` |
| 104 | C:287·K:395 | RE·C-B4 원본 미디어 | 원본은 `audio.pcm`·`blocks.jsonl`이다 | OK | cli :305-306 `(bundle / "blocks.jsonl")`·`(bundle / "audio.pcm")` |

## 2. WRONG·LINE·UNCHECKABLE 목록

- **1 WRONG**(C:19, R:11). "r3 작성 때 HEAD와 같다"는 틀렸다.
  - main은 12:23:28에 `9b7ad0a`로 fast-forward됐고, r3 파일은 12:32~12:37에 쓰였다.
  - `ddbb909..9b7ad0a` 사이에 src(`schema.py`, `ui/main.py`)와 tests 변경이 있다.
  - 행 기준을 ddbb909로 못박았으므로 인용 행 자체는 유효하다.
  - 정정안: "ddbb909 기준이다. r3 작성 때 HEAD는 9b7ad0a이고, 그 차이는 schema.py·ui/main.py(:485 뒤 +26행)·tests다."
  - 대조 지시문의 "main HEAD `ddbb909`" 전제도 같은 이유로 현재와 다르다.
- **10 LINE**(C:73). "세션이나 revision이 없으면 KeyError(`:450`)"에서 `:450`은 revision 갈래만 덮는다. 세션 갈래는 `library.py:1290-1291`(`get_session`)이다.
- **26 UNCHECKABLE**(C:226). `CONIN$`·`CONOUT$`·위첨자 숫자가 Windows 예약 이름이라는 것은 저장소 밖 사실이다. 저장소 안 선례로 `schema.py:925-926`이 있다.

## 3. 부수 관찰(판정에 넣지 않음)

1. **현재 HEAD 행 이동.** `9b7ad0a`에서는 `ui/main.py` 인용이 +26행 밀린다. 예: `:985-1001`→`:1011-1027`, `:992`→`:1018`, `:1000`→`:1026`, `:1508-1512`→`:1534-1538`. 구현 계약에서 행을 다시 고정할 때 반영한다(C §9가 이미 그렇게 적었다).
2. **예약 이름 집합은 이미 세 곳에 있다.** C-A1 순서 5는 "`_safe.identifier` 집합 + Windows 이름, 출처 두 곳"이라고 적는다. 그러나 ddbb909에는 다음 둘도 있다.
   - `src/recoryn/schema.py:925-926` `_mb_name`: CON·PRN·AUX·NUL·**CLOCK$**·CONIN$·CONOUT$, COM/LPT 1~9·¹²³. COM0·LPT0은 없다.
   - `src/recoryn/domain/__init__.py:45-46` `_identifier`: CON·PRN·AUX·NUL, COM/LPT 1~9.
   - 제안 상위 집합에는 `schema.py`에 있는 `CLOCK$`가 없다. 설계 평가는 하지 않고 사실만 적는다.
3. **G-P12c 후보의 비교 방식.** 후보는 `error.args[0]`만 정확 일치로 비교한다(후보 content.py:61). C §4.3은 "args 튜플 정확 일치"(`args == (…,)`)라고 적는다. 인자가 하나이면 같고, 둘 이상이면 갈린다. "재사용"과 "튜플 일치"를 함께 적을 때 이 차이를 의식할 필요가 있다.
4. **`_deletion_error_code`는 예외 형을 보지 않는다**(38번 비고). GD-P03-10a A와 C-C2의 "집합 밖 예외는 두 함수 모두 STORAGE_ERROR"는 canary처럼 인자가 닫힌 집합·identifier 문구와 맞지 않을 때만 참이다. K c.2는 이 범위를 정확히 적었다.
5. **C:230 문단 제목.** 제목은 "판정 순서 1과 2의 겹침"이다. 그러나 본문이 말하는 겹침은 순서 1 **안의** 두 검사(접두, 드라이브 문자 아님)다. 순서 2(드라이브 probe)와는 "probe 호출 0" 단언으로만 관계한다.
6. **K:269의 단정.** K a.4는 CONTENT_SESSION_DELETED가 "GUI 경로에서 도달하지 않는다"고 단정한다. C:73은 "사실상"으로 한정했다. 다른 프로세스의 경쟁(9번 행)은 남는다.
7. **TW-01 fixture.** ContentStore에는 revision 삭제 공개 API가 없다. 그래서 TW-01의 "revision을 store에서 지운다"는 직접 SQL(`DELETE FROM content_revisions`)이 된다. UPDATE trigger만 있고 selection의 FK는 없다(store.py:302-316).
8. **C:69의 "그래서".** `get_session` 호출의 근거는 db_path가 같다는 사실(:286-288)이 아니다. `transcript`가 `self._db`를 넘기고(:608) `_live`가 `connection is self._db`를 검사한다(:370)는 사실이다. 결론은 같다.
