FACTCHECK — OK 95 / LINE 6 / WRONG 0 / UNCHECKABLE 0

# GS-P03 계약 r2 인용 사실 대조

- **대상:**
  - `build/gs-p03-contract/r2/contract.md`(C)
  - `cases.md`(K)
  - `response.md`(R)
- **기준:** main `ddbb909`(`git show ddbb909:<path>`)이다. 다음 문서는 작업 트리 원문을 읽기만 했다.
  - 미추적 `docs/testing/g10-export-split-cases.md`·`g14-retention-diagnostics-cases.md`
  - 추적되지 않는 `build/d06-onboarding/next-wave-survey.md`·`build/g-p12c/scope-draft.md`
  - 표준 라이브러리 `ntpath.py`(Python 3.13.1)
- **방법과 범위:**
  - 실행은 0이다(pytest·제품 코드·probe 미실행).
  - 판단 대상은 인용이 원문과 맞는지뿐이다. 설계 판단은 하지 않았다.
  - 같은 근거를 여러 위치에서 인용하면 한 행으로 묶었다.
  - `파일:행` 형식이 아닌 참조(root eval §번호, 문서 hash)는 대조 대상에서 뺐다.
- **판정:**
  - OK: 인용과 주장이 원문과 맞는다.
  - LINE: 주장은 맞고 행 번호만 어긋난다.
  - WRONG: 주장이 원문과 다르다.
  - UNCHECKABLE: 원문으로 확인할 수 없다.

## 1. contract.md

| 번호 | 문서와 위치 | 인용 | 주장 요지 | 판정 | 원문 근거 |
| --- | --- | --- | --- | --- | --- |
| 1 | C 머리 기준 표 1행 | `content.py:375/386/392` → `:944/952/958` | 옛 dialog·Path·open(x) 행의 새 위치 | OK | s3-bundle-plan.md:27 "content.py:375의 dialog, :386의 Path, :392의 직접 path.open(x)". content.py:944 `QFileDialog.getSaveFileName(`, :952 `path = Path(filename)`, :958 `with path.open("x", encoding="utf-8", newline="\n")` |
| 2 | C 머리 기준 표 2행 | `cli.py:420` → `:464-474` | 옛 안전 오류 payload의 새 위치 | OK | s3-bundle-plan.md:22 "cli.py:21의 기본 root, :420의 안전 오류 payload". cli.py:464 `except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError) as error:`~:474 |
| 3 | C 단위 표 열 제목 | `push-units.md:7` | 유형 "기능·오류 수정 / 시험 보강"의 출처 | **LINE** → `push-units.md:9-14`(행 :12·:13) | :7은 단위 경계 문단("한 단위는 하나의 사용자 동작·실패 계약…")이다. 유형 표는 :9-14에 있다. :12 "기능·오류 수정 \| 구현·필요한 회귀…", :13 "시험 보강 \| 기존 계약의 누락 조합…" |
| 4 | C §0 1행 | `s3-bundle-plan.md:27` | G01BR-15: 보안 검토 필수, 공통 검증 없음, overwrite 확인 뒤 x 실패, 경로·재분석·라이브러리 내부·기존 파일·실패 원자성 시험 필요 | OK | :27 "유효, S3 유지하되 보안 검토 필수. 사용자 선택 경로에 대한 공통 검증이 없고, dialog의 overwrite 확인 뒤 실제 x 모드 실패도 남는다" / "경로/재분석·라이브러리 내부·기존 파일·실패 원자성 시험" |
| 5 | C §0 2행 | `s3-bundle-plan.md:22` | GF-18 잔여: 기본 root, 오디오 반복 export, 일반 CLI 오류 출력 전체 **(일반 오류·삭제·확정/복구 분기)** | **LINE** → 요지는 `:22`, 괄호 세부는 `:48` | :22 "기본 root 분기, 독립 golden bytes, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체". 괄호 안 분기 목록은 :22에 없고 :48에 있다("CLI 오류는 일반 오류·삭제·확정/복구 분기를 구분하고 canary…") |
| 6 | C §0 3행 | `s3-bundle-plan.md:60` §4 P03 | app 안전 export 모듈, content.py·cli.py 연결, tests/ui dialog·tests/e2e 시험, 공통 경로 모듈 변경은 승인, G-P12 뒤, G-P09·G-P10 대조, exporter 중복 금지 | OK | :60 P03 행 원문과 같다. §4 제목은 :52 |
| 7 | C §0 4행 | `s3-bundle-plan.md:79` §5 | P03은 export 경로만 맡고 같은 API를 이중으로 더하지 않는다 | OK | :79 "P03은 export 경로만, P09는 … 같은 API를 이중 추가하지 않는다". §5 제목은 :71 |
| 8 | C §0 5행 | `s3-bundle-plan.md:88` §6-4 | 기존 파일 정책은 계약 단계에서 승인 | OK | :88 "4. P03의 기존 파일 기본 거부/명시 원자 교체 중 정책 … 계약 단계에서 승인한다". §6 제목은 :83 |
| 9 | C §0 6행 | `next-wave-survey.md:202-214` §3-8 | 선행 G-P12c. cli.py는 G-P10과 겹친다(G10 착수 전 공개 또는 계약 조정) | OK | :202 "### 8. GS-P03"(§3 제목은 :58). :211 "`cli.py`는 G-P10 계약 11파일과 겹친다. G10 착수 전에 공개하거나 계약을 조정한다". :212 "선행. G-P12c 뒤" |
| 10 | C §1.1 제목·경로 검증 없음 | `content.py:941-961`, `:944-949`, `:947`, `:952`, `:956-959` | dialog 결과를 Path로 만들고 검증 없이 x 모드, utf-8, newline LF로 직접 쓴다. 기본 이름은 `transcript.srt` | OK | :941 `def export`, :944-949 getSaveFileName, :947 `"transcript.srt"`, :952 `Path(filename)`, :956-959 `def write()` 안 :958 `path.open("x", encoding="utf-8", newline="\n")`. 사이에 경로 검사가 없다 |
| 11 | C §1.1 형식 | `:953` | 확장자만으로 형식을 정하고 `chosen`은 버린다 | OK | :953 `format = path.suffix.lower().lstrip(".")`. :944의 `chosen`은 이후 쓰이지 않는다 |
| 12 | C §1.1 형식 | `content/store.py:1074-1081` | 미지원 형식이면 파일을 만들기 전에 `ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")` | OK | :1080-1081 `if format not in ("srt", "vtt"): raise ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")`. content.py:957이 :958 open보다 먼저 호출한다 |
| 13 | C §1.1 txt | `store.py:1078-1079`, `:1086-1087`, `tests/unit/test_content.py:108-113` | txt는 `"\n".join`만 하고 CR을 남긴다. srt·vtt만 CR→LF와 빈 줄 제거를 한다. 기존 시험이 txt의 CR을 기대한다 | OK | :1079 `return "\n".join(item["text"] for item in value["segments"])`. :1086 `.replace("\r\n", "\n").replace("\r", "\n")`, :1087 `if line.strip()`. test_content.py:112 `== "한글\n&<tag>\r\n\r\n끝"` |
| 14 | C §1.1 json | `store.py:27-33`, `:546` | `_encode`는 sort_keys·separators·ensure_ascii=False를 쓴다. 값에 uuid4 `revision_id`와 행 sha256 `content_hash`(`_load`)가 있다 | OK | :28-30 `json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False)`. :546 `revision_id = uuid4().hex`. :477 `value["content_hash"] = row["sha256"]` |
| 15 | C §1.1 실패 표시 1 | `ui/ai_bridge.py:385-433`, `:409-420` | failed 콜백이 없다. CODE_GROUPS code나 DELETION_HISTORY_UNAVAILABLE 특례는 NormalizedFailure → `_show_preparation(kind="stt")` | OK | content.py:961에 `failed=` 인자가 없다. ai_bridge.py:390-399에서 특례와 `normalized.code != "TASK_FAILED"`면 반환. :413-415 `_show_preparation(value, kind=preparation_kind…)`, :377 기본 `"stt"`. failures.py:93-98 MemoryError→OOM |
| 16 | C §1.1 실패 표시 2 | `ui/tasks.py:69-84`, `ai_bridge.py:432` | OSError 등은 TASK_FAILED로 다시 던져지고, Task가 OPERATION_FAILED_MEDIA_PRESERVED로 바꾼다. 문구는 `panel.job_status`에 쓴다 | OK | ai_bridge.py:402 `raise`. tasks.py:82-84 `code = "OPERATION_FAILED_MEDIA_PRESERVED"` → `failed.emit`. ai_bridge.py:432 `self.panel.job_status.setText("AI 작업 중단: " + code + " · 원본은 보존됩니다.")`. OSError에는 `code` 속성이 없다(failures.py:92·97) |
| 17 | C §1.1 AI lane | `ai_bridge.py:381-382`, `content.py:961` | busy면 False를 돌려주고 아무 안내도 하지 않는다 | OK | :381-382 `if self.busy or self._shutting_down: return False`. content.py:961은 반환값을 버린다. ContentPanel.operation은 ai_bridge.py:348에서 주입된다 |
| 18 | C §1.1 revision 시점 | `:942-943`, `:954`, `:622-624` | revision이 None이면 return. id는 dialog 뒤에 읽는다. `show_transcript(None)`이면 [추론] TypeError | OK | :942-943 `if self.revision is None: return`. :954 `revision_id = self.revision["revision_id"]`. :622 `def show_transcript(self, revision…)`, :624 `self.revision = revision` |
| 19 | C §1.1 삭제 권위 | `store.py:364-382` | transcript → _load → _live. 읽는 시점의 `deleted_sessions`는 CONTENT_SESSION_DELETED로 거부 | OK | :605-608 transcript→_load, :454 `self._live(...)`, :372-375 `SELECT 1 FROM deleted_sessions …` → `StateConflict("CONTENT_SESSION_DELETED")` |
| 20 | C §1.1 시험 | `tests/unit/test_content.py:107-122` | store 수준 형식 oracle | OK | :107 `test_exports_have_independent_timestamp_and_unicode_oracles`~:121 |
| 21 | C §1.2 제목 | `cli.py:192-287`, `ui/main.py:985-1001` | 오디오 export 범위 | OK | cli.py:192 `_output_directory`, :212 `_export`~:287 return. main.py:985 `export_selected`~:1001 |
| 22 | C §1.2 `_output_directory` | `:192-209`, `:208` | `\\`·`//` 문자열, lstat 조상 링크·재분석, resolve 뒤 라이브러리 내부를 거부한다. mkdir(exist_ok=False). 드라이브·ADS·장치 검사는 없다 | OK | :193-194, :196-204, :205-207, :208 `resolved.mkdir(parents=True, exist_ok=False)`. 다른 검사는 없다 |
| 23 | C §1.2 완료 marker | `:282-287`, `tests/e2e/test_health_export.py:75-90` | export.json을 "x"로 쓰고 fsync한다. 실패하면 marker 없이 부분 폴더가 남는다 | OK | :283 `.open("x", encoding="utf-8")`, :286 `os.fsync`. 시험 :90 `assert not (... / "export.json").exists()`. 비고: 시험은 marker 부재만 단언한다. 부분 폴더 잔존의 근거는 코드다(:208 mkdir 뒤 :252 `capture-health.jsonl` 생성) |
| 24 | C §1.2 WAV | `:343` | WAV는 `open("xb")` | OK | :343 `stack.enter_context((destination / filename).open("xb"))` |
| 25 | C §1.2 GUI | `main.py:995-997`, `:992`, `:1000` | private `cli._export`, `time_ns` 붙인 새 폴더, 성공 문구에 절대 경로 | OK | :995 `from recoryn.cli import _export`, :997 `return _export(...)`, :992 `("Recoryn-" + session_id[:12] + "-" + str(time.time_ns()))`, :1000 `"오디오 내보내기 완료: " + str(destination)` |
| 26 | C §1.2 반복 export 시험 | `tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-252` | 같은 대상 재실행 거부, 첫 결과 bytes 불변, **원본 불변**이 이미 단언돼 있다 | **LINE** → `test_app_service.py:249-253` | test_cli.py:53 `... "--output", str(output)).returncode == 1`. app_service:249-252는 거부와 첫 결과 불변이다. 원본 불변은 :253 `assert all(path.read_bytes() == content for path, content in originals.items())` |
| 27 | C §1.3 CLI 기본 root | `cli.py:21-23`, `:40` | LOCALAPPDATA가 비어 있지 않으면 그 아래 Recoryn, 아니면 `~/.local/share/recoryn`. 파싱 때마다 평가한다 | OK | :22-23 `base = os.environ.get("LOCALAPPDATA")` / `... if base else Path.home() / ".local" / "share" / "recoryn"`. :40 `default=_default_root()`(`_parser()` 호출마다). tests에 `_default_root` 단언 0건 |
| 28 | C §1.3 GUI 기본 root | `ui/main.py:1508-1512`, `pyproject.toml:41` | `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"`. 진입점은 `recoryn.ui:launch` → `run(None)` | OK | main.py:1511 원문과 같다. pyproject.toml:41 `recoryn-desktop = "recoryn.ui:launch"`. ui/__init__.py:4-7 `launch(root=None)` → `run(root)` |
| 29 | C §1.3 위치 원칙 | `app/device_policy.py:95-100`, `tests/integration/test_device_policy.py:412-415` | 빈 LOCALAPPDATA는 사용 불가이고 cwd 대체는 금지 | OK | :97-99 `if not base: raise _Unavailable("LOCATION_UNAVAILABLE")`, :96 "never cwd". 시험 :412-413 "nothing falls back to the working directory", :415 `{"LOCALAPPDATA": ""}` |
| 30 | C §1.3 명령 분기 | `:391-474`, `:393-400`, `:411-412` | gui는 try 밖이다. simulate가 아니면 `check_management_history` 먼저 | OK | :393-400 gui 분기(자체 `except ImportError`만 있음), :407 `try:`, :411-412 `if args.command != "simulate": library.check_management_history()` |
| 31 | C §1.3 잡히는 예외 | `:461-463`, `:464-474` | KBI는 INTERRUPTED·recovery_available·130. 5종은 `type(error).__name__`과 고정 message·1. sqlite3.Error의 이름은 "Error". StateConflict·ValidationError는 자기 이름이다 | OK | :462 `{"error": "INTERRUPTED", "recovery_available": True}`, :463 `return 130`. :466 `{"error": type(error).__name__, "message": "Operation failed; media preserved"}`, :474 `return 1`. domain/__init__.py:25·:29 `(ValueError)` 하위 |
| 32 | C §1.3 code 키 | `:404-406`, `:130-137`, `:108-117` | 삭제 2종은 `_deletion_error_code`. finalize·recover·`list --unfinished`는 `_error_code`(KeyError→NOT_FOUND, 거부 집합 밖 StateConflict→STATE_CONFLICT, 그 밖→STORAGE_ERROR). 그 밖 명령은 code 없음 | OK | :467-472 분기. :112-117 `_error_code`. :130-137 `_deletion_error_code`. export·simulate·inspect·plain list·일반 delete에는 code 대입이 없다 |
| 33 | C §1.3 일반 delete | `:440-444` | deletion=False. ConsentStore를 열어 revoke_session한 뒤 delete_session | OK | :442 `ConsentStore(library.root / "security.sqlite")`, :443 `revoke_session`, :444 `library.delete_session(args.session_id)`. :405 `retry_only`일 때만 deletion |
| 34 | C §1.3 canary 범위 | `tests/e2e/test_cli_pending_deletions.py:30-41`, `:176-209` | 32행 = 4명령 × 4 fixture × 2 mode. stdout만 본다. 일반 delete와 stderr는 보지 않는다 | OK | :30-35 COMMANDS 4종(일반 delete 없음), :36 FIXTURES 4, :37 MODES 2. :203-204 `stdout`만 검사. :146 process 모드는 `completed.stdout`만 반환한다 |
| 35 | C §1.4 G-P10 | `assignments.md:526`, `g10:207-214` | APPROVED. 11파일 = 신규 export.py·wav.py, 기존 cli.py·library.py, 신규 시험 6, 문서 1 | OK | assignments:526 "APPROVED … 11파일(app/export.py·audio/wav.py 신규, cli.py, storage/library.py, 신규 시험 6, 경우의 수 문서)". g10:207 "11파일 = source4 + 신규 시험6 + 문서1", :211-214 |
| 36 | C §1.4 G-P10 세부 | `g10:101`, `:107-108`, `:58`, `:72` | `_output_directory` 거부 유지, export.json 새 이름 원자 게시, 파일명·schema v2 | OK | :101 "root 밖/새 디렉터리·UNC/재분석 경로 거부를 유지한다". :107 "새 이름만 허용하는 원자 게시". :58 `track-0001-epoch-0001-part-000001.wav`. :72 "schema_version은 2를 제안한다" |
| 37 | C §1.4 G-P09 | `g09:94`, `:97`, `:70`, `:356` | backup 대상은 root 밖 로컬 새 디렉터리(포함·기존·재분석·hardlink·UNC·네트워크·동기화 거부), backup.json은 마지막 marker, 유지보수는 내보내기 입장을 막는다, G-P09b가 `cli._export`를 reader 수명에 연결한다 | OK | :94 원문과 같다. :97 `backup.json # 마지막 완료 marker`. :70 "새 capture/AI/내보내기/삭제 입장을 막고". :356 "G-P09b는 기존 cli._export도 이 reader 수명에 연결한다" |
| 38 | C §1.4·§6.1 (e) | `g09:387-388` | cli.py는 G-P09b의 8 source에만 있고 G-P09a의 12 source에는 없다(F1). G-P09a는 cli.py를 쓰지 않는다 | OK | :387 G-P09a source 12개(schema.py … gateway.py)에 cli.py가 없다. :388 G-P09b "… cli.py(같은 source root, 8개)" |
| 39 | C §1.4 G-P14b | `g14:309`, `:151` | G-P14b는 cli.py를 포함한다. 진단 export는 새 로컬 파일, 같은 디렉터리 소유 TEMP, 원자 no-replace 게시 | OK | :309 "gateway/CLI2 \| … `src/recoryn/cli.py`". :151 "새 로컬 파일만 허용 … 같은 디렉터리의 소유 TEMP … 원자 no-replace 게시 … cleanup 실패를 별도 표시" |
| 40 | C §1.4 `_safe.py` | `:114-131`, `:155`, `:178`, `:187`, `:192-207` | check_path(조상 링크·재분석·hardlink·특수 파일), O_EXCL open_file, write_all, sync, atomic_json(os.replace) | OK | :114 `def check_path`, :126-131 세 거부. :155 `def open_file`, :157 `os.O_EXCL`. :178 `def write_all`. :187 `def sync`. :192 `def atomic_json`, :207 `os.replace(temporary, path)` |
| 41 | C §1.4 `_artifact_io` | `local_path :213-230`, `:56` | UNC·`//`·비절대·ADS·드라이브 종류·링크(check_path 재사용)를 거부한다. DRIVE_ALLOWED = {2, 3, 6} | OK | :216, :219, :221, :223-224 `io.drive_type(...) not in DRIVE_ALLOWED`, :227 `io.check` → :109-110 `check_path(path)`. :56 `DRIVE_ALLOWED = frozenset({2, 3, 6})  # removable, fixed, RAM disk` |
| 42 | C §1.4 G-P12c | `assignments.md:532`(+ `build/g-p12c/scope-draft.md`) | PLANNED. content.py slot 경계와 load. export()는 범위 밖 | OK | :532 "PLANNED — … ui/content.py의 slot 경계 … poll의 load". scope-draft.md:28 "957 lambda와 write는 operation의 failure 경로를 탄다. 범위 밖이다" |
| 43 | C §1.4 cli.py 사슬 (e) | `assignments.md:526`·`:536`, `g09:388` | cli.py를 쓰는 사슬은 G-P09b → G-P10 → G-P14b | OK | g09:388 G-P09b에 cli.py. assignments:526 G-P10에 cli.py, "G-P09 push 뒤". :536 G-P14b, "G-P09·G-P10 push 뒤". 비고: G-P14b의 cli.py 포함 근거는 :536이 아니라 g14:309다(:536은 순서만 준다) |
| 44 | C §1.4 GS-P09 | `s3-bundle-plan.md:66` | ui/content.py·content/store.py·ui/ai_bridge.py를 포함하고 provenance를 바꿀 수 있다 | OK | :66 "P09 content·Job provenance … content/models.py·store.py, jobs/__init__.py, app/ai.py, ui/content.py·ai_bridge.py" |
| 45 | C §3.2 GD-P03-10a | `cli.py` `_error_code`·`_deletion_error_code`(행 없음) | 집합 밖 예외는 두 함수 모두 STORAGE_ERROR. `_error_code`는 RuntimeError·ValueError에도 STORAGE_ERROR | OK | :112-117(KeyError·StateConflict가 아니면 :117 STORAGE_ERROR). :132-137(인자가 `_DELETION_CODES`나 `"Unsafe identifier"`·`"Reserved identifier"`가 아니면 :137 STORAGE_ERROR). 비고: 단일 인자가 그 문자열인 예외만 예외다. canary 인자는 해당하지 않는다 |
| 46 | C §4.2 C-A7 | `g10:105` | 삭제는 이미 완료한 외부 export를 지우지 않는다 | OK | :105 "이미 완료한 외부 export를 source 삭제의 일부로 지우지 않는다" |
| 47 | C §5.1 | `push-units.md:45` | 실패하는 시험만 공개하는 것은 금지 | OK | :45 "실패를 xfail/skip으로 숨기거나 실패하는 시험만 main에 push하지 않는다" |
| 48 | C §5.1 | `tests/ui/conftest.py:18-36` | default_policy_store와 LOCALAPPDATA를 TEMP로 바꾼다. e2e에는 이 격리가 없다 | **LINE** → `tests/ui/conftest.py:18-35`(파일은 35행) | :18 `@pytest.fixture(scope="module", autouse=True)`, :30 `patch.setattr(main_module, "default_policy_store", store)`, :31 `patch.setenv("LOCALAPPDATA", …)`, :35 `patch.undo()`. ddbb909의 conftest는 tests/integration·release·ui에만 있다 |
| 49 | C §5.2 C-B5·K b.2 RE-04~06 | `cli.py`(행 없음) | UNC·링크 거부는 `error == "ValueError"`이고 폴더 생성 0. 빈 기존 디렉터리는 `"FileExistsError"`. UNC는 lstat 없이 거부 | OK | :193-194 `raise ValueError("Network export paths…")`(lstat 앞). :204 `raise ValueError("Linked export paths…")`(mkdir 앞). :208 `mkdir(exist_ok=False)` → FileExistsError. :466 `type(error).__name__` |
| 50 | C §7 GS-P10 | `s3-bundle-plan.md:67` | P10은 CLI가 공유할 공개 exporter를 만든다 | OK | :67 "CLI에서 공유할 공개 exporter" |
| 51 | C §8 OBS-P03-1 | `main.py:1000` | GUI 성공 문구에 절대 경로 | OK | :1000 `"오디오 내보내기 완료: " + str(destination)`, :992 `Path(base) / …` |

## 2. response.md

| 번호 | 문서와 위치 | 인용 | 주장 요지 | 판정 | 원문 근거 |
| --- | --- | --- | --- | --- | --- |
| 52 | R §1 R-01a (e) | `g09-migration-backup-cases.md:387-388` | G-P09a 12 source에 cli.py가 없고, G-P09b 8 source에 있다 | OK | 38행과 같다 |
| 53 | R §1 R-01b | `store.py:1078-1079`, `:1086-1087`, `:546`, `:27-33`, `tests/unit/test_content.py:108-113` | txt CR 유지, srt·vtt만 정규화, uuid4, `_encode` | OK | 13·14행과 같다 |
| 54 | R §1 R-01c | `test_cli_pending_deletions.py:30-41`, `:202-204`, `cli.py:404-406`·`:440-444` | COMMANDS 4종, stdout만, 일반 delete는 deletion=False | OK | 33·34행과 같다 |
| 55 | R §1 R-01d | `tests/integration/test_app_service.py:249-252` | RE-03이 새로 더하는 것은 canary뿐이다(거부·첫 결과·원본 불변은 기존 단언) | **LINE** → `:249-253` | 26행과 같다. 원본 불변은 :253이다 |
| 56 | R §1 R-01e | `models/_artifact_io.py:56` | 허용 드라이브 = {removable, fixed, RAM} | OK | :56 `frozenset({2, 3, 6})  # GetDriveTypeW: removable, fixed, RAM disk` |
| 57 | R §1 R-01f | `ui/ai_bridge.py:385-433`, `jobs/failures.py:90-101`, `ui/tasks.py:69-84` | CODE_GROUPS code는 STT 준비 문구로, TASK_FAILED는 job_status로 간다 | OK | failures.py:90 `def normalize_failure`, :97-98 CODE_GROUPS 밖은 TASK_FAILED. 15·16행과 같다 |
| 58 | R §1 R-02 | `push-units.md:7`, `:45` | 하나의 실패 계약, 실패하는 시험만 push 금지 | OK | :7 "하나의 사용자 동작·실패 계약 … 실패하는 시험만 선행 공개하지 않는다". :45는 47행과 같다 |
| 59 | R §1 R-03a·K b.5 MB-04 | `cli.py:208`, `:343` | exist_ok=False. RE-03에서는 첫 WAV `open("xb")`가 exist_ok=True 변이를 가려 생존한다 | OK | :208, :343. 같은 대상에서 mkdir가 통과해도 :239 → :343 첫 WAV가 이미 있어 FileExistsError가 난다(WAV 쓰기가 :252·:283보다 앞선다) |
| 60 | R §1 R-03c | `cli.py:193-194`, `:196-204` | 문자열 검사가 없으면 UNC 조상마다 lstat한다 | OK | :193-194 문자열 검사. :196-198 `for ancestor in (absolute, *absolute.parents): … ancestor.lstat()` |
| 61 | R §1 R-04·K §0 | `work/case_ids.py`, `work/case-ids.json` | a 52, b 52, c 8 = 112 | OK | case-ids.json `"counts": {"a": 52, "b": 52, "c": 8, "total": 112}`. ID 접두 집계: TF 14, TP 20, TL 2, TA 9, TR 4, TU 2, TD 1, CR 5, CE 41, RE 6, C-CE 8 |
| 62 | R §1 R-05a | `s3-bundle-plan.md:66` | GS-P09 교차 메모 근거 | OK | 44행과 같다 |
| 63 | R §1 R-05b | `g10:101`, `:107-108`, `:207-214` | G-P10 교차 메모 근거 | OK | 35·36행과 같다 |
| 64 | R §1 R-05c | `g14:151`, `:309` | G-P14b 교차 메모 근거 | OK | 39행과 같다 |
| 65 | R §1 R-06 | `tests/ui/conftest.py:18-36` | policy store·LOCALAPPDATA 격리, e2e에는 conftest 없음 | **LINE** → `:18-35` | 48행과 같다 |
| 66 | R §1 R-06 | (표준 라이브러리) | Windows `Path.home()`은 USERPROFILE을 쓴다 | OK | Python 3.13.1 `Lib/ntpath.py:360-361` `if 'USERPROFILE' in os.environ: userhome = os.environ['USERPROFILE']`(HOME은 보지 않는다) |
| 67 | R §4 N-01 | `cli.py:466` | sqlite3.Error의 `type(error).__name__`은 "Error" | OK | :466 `type(error).__name__`. `sqlite3.Error` 클래스 이름은 "Error"다(표준) |
| 68 | R §4 N-02 | `ui/content.py:942-954`, `:622-624` | None이면 return. dialog 뒤 :954에서 읽는다. show_transcript(None)이면 [추론] TypeError | OK | 18행과 같다 |
| 69 | R §4 N-03 | `app/recording.py:112` | simulate의 첫 Library 쓰기는 `RecordingService.__init__`의 `library.create_session` | OK | :112 `library.create_session(self.session_id)`. :60-111에는 Library 메서드 호출이 없다(속성 대입만). cli.py:161 `RecordingService(library, formats)`가 `_simulate`의 첫 문장이다 |
| 70 | R §4 N-04 | `security/consent.py:715-722` | revoke_session은 없는 세션에도 upsert만 하고 던지지 않는다 | OK | :715 `def revoke_session`, :716 `identifier(session_id)`, :719-722 `INSERT … ON CONFLICT(session_id) DO UPDATE …`. 세션 존재 검사가 없다 |
| 71 | R §4 N-05 | `domain/__init__.py:25`, `:29` | StateConflict·ValidationError는 ValueError 하위 | OK | :25 `class ValidationError(ValueError):`, :29 `class StateConflict(ValueError):` |
| 72 | R §4 N-06 | `cli.py:219-220` | `_export`는 `write_manifest`로 projection을 마칠 수 있다 | OK | :219 주석 "Finish a pending DB projection…", :220 `library.write_manifest(session_id)`. library.py:2732 `atomic_json`, :2735-2740 `UPDATE sessions SET manifest_sync_pending=0` |
| 73 | R §4 N-07 | `tests/e2e/test_cli_pending_deletions.py:202-204` | 출력 canary 시험은 stdout만 보고 stderr traceback은 어디서도 보지 않는다 | OK | :203-204 stdout만 검사. ddbb909 tests 전체에서 `Traceback`은 이 :204 한 곳뿐이다. e2e의 stderr 사용은 실패 메시지 문자열뿐이다 |

## 3. cases.md

| 번호 | 문서와 위치 | 인용 | 주장 요지 | 판정 | 원문 근거 |
| --- | --- | --- | --- | --- | --- |
| 74 | K §1 symlink | `tests/e2e/test_cli_finalize.py:249` | junction은 `_winapi.CreateJunction`(선례) | OK | :249 `_winapi.CreateJunction(str(outside), str(link))` |
| 75 | K a.3 srt (a) | 손 literal | `"1\n00:00:00,000 --> 00:00:00,001\n한글\n\n2\n00:59:59,999 --> 01:00:00,001\n&<tag>\n끝\n"` | OK | 손 추적 결과는 다음과 같다. **같다.** |
| | | | | | • `_timestamp`(store.py:1094-1098): 0→`00:00:00,000`, 1→`00:00:00,001`, 3599999→divmod (3599,999)·(59,59)·(0,59)→`00:59:59,999`, 3600001→(3600,1)·(60,0)·(1,0)→`01:00:00,001` |
| | | | | | • 본문 2: :1086 CR 치환 → `&<tag>\n\n끝`, :1087 빈 줄 제거 → `&<tag>\n끝` |
| | | | | | • cue: :1090 `f"{number}\n{start} --> {end}\n{text}\n"`, :1091 `"\n".join(cues)` |
| | | | | | • test_content.py:113-115의 srt 기대도 literal과 같다 |
| 76 | K a.3 vtt (a) | 손 literal | `"WEBVTT\n\n1\n00:00:00.000 --> 00:00:00.001\n한글\n\n2\n00:59:59.999 --> 01:00:00.001\n&amp;&lt;tag&gt;\n끝\n"` | OK | 손 추적 결과는 다음과 같다. **같다.** |
| | | | | | • :1098 vtt 구분자는 `.`이다 |
| | | | | | • :1089 `html.escape("&<tag>\n끝")` → `&amp;&lt;tag&gt;\n끝` |
| | | | | | • :1091 접두는 `"WEBVTT\n\n"`이다 |
| | | | | | • test_content.py:117 `startswith("WEBVTT\n\n1\n00:00:00.000 --> 00:00:00.001")`, :118 `"&amp;&lt;tag&gt;" in vtt`와도 모순이 없다 |
| 77 | K a.3 txt (a) | 손 literal | `"한글\n&<tag>\r\n\r\n끝"`(segment 안 CR 유지) | OK | store.py:1079 join 결과와 같다. test_content.py:112 기대와 같다. models.py:49 `text_value`는 NUL만 거부하고 CR은 허용한다(:11) |
| 78 | K a.3 json 손 dict (b) | `store.py:546-556`, `models.py:33-41`, `store.py:52-60` | 키 11개와 값(아래 근거) | OK | 키와 값이 모두 같다. |
| | | | | | • `_create_transcript` body(:547-557): schema_version 1, revision_id, session_id, kind, segments(`asdict`), parent_revision_id None, complete, coverage, audio_revision_id None |
| | | | | | • `create_transcript` 기본값(:584) kind="corrected". complete=True이면 :551에 따라 "corrected"가 유지된다 |
| | | | | | • `_load`가 :475 `revision_type`="transcript"와 :477 `content_hash`를 더한다 |
| | | | | | • Segment 필드(models.py:34-41) 기본값: speaker None, provenance "audio", track_id None, timing_quality "model" |
| | | | | | • `_coverage(None, ["s","hour"])`(:53-60, :84, :94): planned·completed=["s","hour"], failed=[], missing=[]. :112에서 complete=True |
| | | | | | • export json은 :1077 `_encode(value)`이며 `_load` 값 그대로다 |
| 79 | K a.3 json ⓑ | (store.py:27-33) | BOM 없음, 끝 개행 없음, 같은 인자 재직렬화와 바이트 동일 | OK | `_encode`는 `json.dumps(..., sort_keys=True, ensure_ascii=False, separators=(",", ":"))` 결과를 그대로 돌려준다(개행을 붙이지 않음). 같은 인자로 재직렬화하면 같은 문자열이다(allow_nan은 정상 값에 영향 없음) |
| 80 | K a.5 | `tests/unit/test_content.py:107-122`, `tests/e2e/test_ai_workflow.py:139` | store 형식 oracle, 고정 전사 SRT 재생성 동일성 | OK | 20행과 같다. ai_workflow:139 `assert content.export_transcript(transcript["revision_id"], "srt") == first` |
| 81 | K b.1 preflight | `cli.py:411-412` | 공통 preflight `check_management_history` | OK | 30행과 같다 |
| 82 | K b.1 EXPORT (d) | `Library.get_session`(`_export` 첫 호출) | check 다음 첫 Library 메서드 | OK | cli.py:446 → :216 `library.get_session(session_id)`. 이 호출이 :230 `_output_directory`보다 앞서므로 `<tmp>/out` 생성 0과도 맞는다 |
| 83 | K b.1 SIMULATE (d) | `Library.create_session`(`app/recording.py:112`) | preflight가 없는 simulate의 첫 Library 메서드 | OK | cli.py:411(simulate 제외) → :414 `_simulate` → :161 `RecordingService(...)`(try 밖) → recording.py:71-111은 대입만 → :112 `library.create_session` |
| 84 | K b.1 INSPECT (d) | `Library.get_session` | 첫 Library 메서드 | OK | cli.py:429 `session = library.get_session(args.session_id)` |
| 85 | K b.1 LIST (d) | `Library.list_sessions` | 첫 Library 메서드 | OK | cli.py:424 `for item in library.list_sessions()` |
| 86 | K b.1 LISTU (d) | `Library.unfinished_sessions` | 첫 Library 메서드 | OK | cli.py:416 `result = library.unfinished_sessions()` |
| 87 | K b.1 FINALIZE (d) | `Library.finalize_unfinished` | 첫 Library 메서드 | OK | cli.py:427 `result = library.finalize_unfinished(args.session_id)` |
| 88 | K b.1 RECOVER (d) | `Library.recover_session` | 첫 Library 메서드 | OK | cli.py:438 `result = library.recover_session(args.session_id)` |
| 89 | K b.1 DELETE (d) | `Library.delete_session`(앞선 revoke_session은 실행) | 첫 Library 메서드 | OK | cli.py:442-443 ConsentStore·revoke_session(Library 메서드 아님, `library.root` 속성만 읽음) → :444 `library.delete_session` |
| | | | | | 보강: 주입 대상 7개 메서드는 Library 생성자(library.py:226-394)와 `check_management_history`(:1299-1306)에서 불리지 않는다. 내부 호출은 :1155·:1189·:1282·:1560·:1696·:1735·:1838·:2400·:2689·:2844·:2995·:3001·:3270·:3293·:3297·:3310뿐이고 모두 다른 함수 안이다 |
| 90 | K b.2 CE `error` 표 (c) | 손 표 | VALUE "ValueError", RUNTIME "RuntimeError", OS "OSError", SQLITE "Error", KEY "KeyError" | OK | cli.py:464 잡는 5종, :466 `type(error).__name__`. 기본 클래스를 직접 던지면 각 이름이 나온다(N-05 주의와 맞음) |
| 91 | K b.2 CE 키·code (c) | 손 표 | LISTU·FINALIZE·RECOVER: 키 {error, code, message}, KEY→NOT_FOUND, 그 밖→STORAGE_ERROR. EXPORT·SIMULATE·INSPECT·LIST·DELETE: {error, message}. 종료 1 | OK | :467-468 `deletion`은 일반 delete에서 False(:405). :469-472 finalize·recover·`list --unfinished`만 `_error_code`. :112-113 KeyError→NOT_FOUND. plain ValueError·RuntimeError·OSError·sqlite3.Error는 StateConflict가 아니므로 :117 STORAGE_ERROR. :474 `return 1` |
| 92 | K b.2 CE-KBI | `check_management_history` 주입 | `{"error": "INTERRUPTED", "recovery_available": true}`, 130 | OK | :411-412 → :461-463. 메서드를 통째로 바꾸므로 library.py:1305의 `except (ValueError, OSError, sqlite3.Error)`와 무관하다 |
| 93 | K b.2 CR-01~05 | 손 경로 | CLI 설정·없음·빈 값, GUI 설정·없음의 기대 경로, `defer_history=True` | OK | cli.py:22-23(빈 문자열은 거짓). main.py:1511 없음이면 `str(Path.home())`, :1513 `Library(data, defer_history=True)`. main.py:60 `from recoryn.storage import Library`(spy 지점) |
| 94 | K b.2 RE-02 | 폴더 이름 | `Recoryn-<sid12>-<t>`. `getExistingDirectory`를 주입한다 | OK | main.py:989 `QFileDialog.getExistingDirectory(...)`, :992 이름 규칙 |
| 95 | K b.4 | `tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-260` | 같은 대상 거부, 첫 결과·원본 불변, 라이브러리 내부 거부 | OK | app_service:250 `== 1`, :252 첫 결과, :253 원본, :254-260 `root / "forbidden"` 거부와 미생성 |
| 96 | K b.4 | `tests/e2e/test_cli_finalize.py:108`, `:121-137` | 성공 출력의 root 미노출, refusal 키 집합 | OK | :108 `assert str(root) not in first.stdout`. :137 `set(output) == {"error", "code", "message"}` |
| 97 | K b.4 | `tests/ui/test_recovery_ui.py:549-576` | GUI 오디오 export 1회 | OK | :549 `test_u5_finalize_then_export_from_the_list`, :573 `window.export_selected()` 1회, :576 `glob("*/export.json")` |
| 98 | K b.4 | `tests/e2e/test_cli_pending_deletions.py:176-209` | 삭제 계열 32행 | OK | 34행과 같다 |
| 99 | K c.2 | (cli.py:464) | BASE에서 TypeError 8행은 FAIL한다(main 밖 전파) | OK | :464 튜플에 TypeError가 없고, 그 밖의 except가 없다(:461·:464 두 개뿐) |
| 100 | K a.2·§2 산술 | (문서 내부) | a: TF 14 + TP 20 + TL 2 + TA 9 + TR 4 + TU 2 + TD 1 = 52. unit 31 + UI 21 | OK | 합산 52, 31 + 21 = 52. case-ids.json 접두 집계와 같다(61행) |
| 101 | C §5.1 파일 수 | (문서 내부) | e2e: CR 3 + CE 41 + RE 5 = 49, ui: CR 2 + RE 1 = 3 | OK | 49 + 3 = 52 = b 분모 |

## 4. LINE 목록

1. **3번.** contract 단위 표 `push-units.md:7`(유형) → 유형 표는 `:9-14`이고, 기능·오류 수정은 `:12`, 시험 보강은 `:13`이다.
2. **5번.** contract §0 `s3-bundle-plan.md:22` → 괄호 "(일반 오류·삭제·확정/복구 분기)"의 출처는 `:48`이다.
3. **26번.** contract §1.2 `test_app_service.py:249-252` → 원본 불변 단언까지 포함하려면 `:249-253`이다.
4. **48번.** contract §5.1 `tests/ui/conftest.py:18-36` → 파일이 35행이므로 `:18-35`이다.
5. **55번.** response R-01d `test_app_service.py:249-252` → `:249-253`이다.
6. **65번.** response R-06 `tests/ui/conftest.py:18-36` → `:18-35`이다.

## 5. 부수 관찰(판정 집계 밖, 인용 정확성과 별개)

- **O1. 문서 사이 불일치.**
  - contract C-B4는 "원본 bytes·**DB hash**가 불변"을 기대한다.
  - 그런데 response N-06과 cases RE-01은 "DB hash 대신 원본 미디어 bytes, 두 번째 export 전후 라이브러리 파일 bytes"를 본다.
  - 원문 근거:
    - `_export`는 매번 `write_manifest`(cli.py:220)를 부른다.
    - `write_manifest`는 `atomic_json`(library.py:2732)으로 manifest.json을 다시 게시하고, `UPDATE sessions`(:2735-2740)도 실행한다.
  - [추론, 미실행] 그래서 DB 파일과 WAL bytes가 바뀔 수 있다. 이 경우 C-B4의 DB hash 기대와 RE-01의 "라이브러리 파일 집합·bytes 불변" 기대는 HEAD에서 깨질 수 있다. 작성자가 확인할 사항이다.
- **O2.** contract §1.3은 "모든 CLI 시험이 `--root`를 명시한다"고 한다.
  - `tests/e2e/test_cli.py:25` `run_cli("--version")`은 `--root`가 없다.
  - 그러나 `--version`은 root를 쓰기 전에 끝나고, "기본 root 단언 0"이라는 결론은 그대로다(tests의 `_default_root` 참조는 0건).
