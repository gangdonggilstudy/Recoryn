# GS-P03 근거 조사: 전사 export·오디오 export·CLI 출력의 현재 코드 사실

- 기준: main `ddbb909` (조사 시 `git rev-parse --short HEAD` = `ddbb909`). 작업 트리의 미추적 문서 4개(`docs/reviews/g09a-readiness-*.md`, `docs/testing/g10-export-split-cases.md`, `docs/testing/g14-retention-diagnostics-cases.md`)는 ddbb909에 없는 파일이다.
- 방법: 코드·시험·문서를 읽기만 했다. pytest·ruff·mypy·제품 import·앱 실행은 하지 않았다. 아래 동작 서술은 코드 읽기에서 나온 것이며 실행 확인이 아니다.
- 표기: 근거는 `파일:행`. 코드에서 직접 읽히지 않는 판단은 **[추론]**으로 표시한다.
- 계획 문서와 행 번호 차이: `s3-bundle-plan.md:27`의 `content.py:375/386/392`, `g01-gap-ai-security-ui-review.md:73`의 `content.py:352-372`·`cli.py:96-113`, `g01-gap-recording.md:193`의 `cli.py:302-308`는 모두 **옛 행 번호**다. ddbb909 기준 실제 위치는 아래 각 절에 적었다(dialog `content.py:944`, Path `:952`, `open("x")` `:958`; CLI 안전 오류 payload `cli.py:464-474`; 경로 검증 `cli.py:192-209`).

## 1. 전사 export (GUI, `src/recoryn/ui/content.py`)

### 1.1 진입점과 흐름

- 버튼: `QPushButton("TXT / SRT / VTT / JSON 내보내기")`, `clicked` → `self.export` (`content.py:149-151`). 버튼을 비활성화하는 코드는 파일 안에 없다(`export` 문자열은 `:149-151`, `:941-961`에만 나온다).
- `ContentPanel.export()` 전체: `content.py:941-961`.
  - `self.revision is None`이면 아무 표시 없이 반환한다(`:942-943`).
  - `QFileDialog.getSaveFileName(self, "고정 전사 버전 내보내기", "transcript.srt", "SRT (*.srt);;VTT (*.vtt);;Text (*.txt);;JSON (*.json)")` (`:944-949`). options 인자가 없다. 돌려받은 선택 필터 `chosen`은 쓰지 않는다(`:944`에서 받기만 함).
  - 파일명이 비면 반환한다(`:950-951`).
  - `path = Path(filename)` (`:952`). 형식은 **확장자에서만** 정한다: `format = path.suffix.lower().lstrip(".")` (`:953`).
  - `revision_id = self.revision["revision_id"]` (`:954`). 대화상자가 닫힌 **뒤에** 읽는다.
  - worker 함수 `write()` (`:956-959`): `data = self.store.export_transcript(revision_id, format)` (`:957`) 뒤에 `with path.open("x", encoding="utf-8", newline="\n") as stream: stream.write(data)` (`:958-959`).
  - `self.operation(write, lambda value: self.status.setText("전사 내보내기를 완료했습니다."))` (`:961`). 반환값을 확인하지 않는다.
- `self.operation`은 `DesktopAI.operation`이다. `ContentPanel(self.store, self.operation)` (`ui/ai_bridge.py:348`), 정의 `ai_bridge.py:371-437`.

### 1.2 형식 생성과 본문 출처 (content store API)

- `ContentStore.export_transcript(revision_id, format) -> str` (`content/store.py:1074-1091`). 본문은 `self.transcript(revision_id)` (`store.py:1075`)에서 읽는다. 이것은 ID로 고정된 immutable revision이고, 화면 표의 편집 중 값이 아니다.
  - `transcript()` → `_load(self._db, revision_id, "transcript")` (`store.py:605-608`). `_load`는 식별자 검사(`:445`), 행이 없으면 `KeyError`(`:449-450`), 세션 live 검사 `_live`(`:451-454`), 형식 불일치 `ValidationError("CONTENT_REVISION_TYPE_MISMATCH")`(`:455-456`), 본문 sha256 무결성 `ValidationError("CONTENT_REVISION_INTEGRITY")`(`:457-462`), 스키마 검사(`:463-474`)를 한다. 반환값에 `revision_type`·`kind`·`content_hash`를 붙인다(`:475-477`).
  - `_live` (`store.py:364-382`): `library.get_session` 호출(`:370-371`, Library 쪽에서 삭제 의도가 있으면 `StateConflict("Session has a deletion intent")`, `storage/library.py:1124-1139`·`:1284-1292`), `deleted_sessions` 행이면 `StateConflict("CONTENT_SESSION_DELETED")`(`:372-375`), 세션 행이 없으면 `StateConflict("CONTENT_SESSION_MISSING")`(`:376-382`).
- 형식별 출력:
  - `json`: `_encode(value)` (`store.py:1076-1077`). sort_keys, `ensure_ascii=False`, compact separator, `allow_nan=False`, 16 MiB를 넘으면 `ValidationError("CONTENT_REVISION_TOO_LARGE")` (`store.py:24`, `:27-33`). 끝 줄바꿈이 없다. 본문 필드는 저장 body(`schema_version, revision_id, session_id, kind, segments, parent_revision_id, complete, coverage, audio_revision_id`, `store.py:547-557`)와 `_load`가 붙인 3개다.
  - `txt`: 세그먼트 `text`를 `"\n"`으로 잇는다(`store.py:1078-1079`). 세그먼트 안의 `\r\n`은 정규화하지 않는다. 시험도 `"한글\n&<tag>\r\n\r\n끝"`을 기대한다(`tests/unit/test_content.py:112`). 파일 쓰기는 `newline="\n"`(`content.py:958`)이라 변환하지 않는다. 따라서 CR이 파일에 그대로 남는다 **[추론]**.
  - `srt`/`vtt`: 그 밖의 형식은 `ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")` (`store.py:1080-1081`). cue 번호, 시작/끝 시각(`_timestamp`, SRT는 `,`, VTT는 `.`, `store.py:1094-1098`), 줄바꿈 정규화, 빈 줄 제거(`:1086-1087`). VTT만 `html.escape` (`:1088-1089`). VTT 머리말 `"WEBVTT\n\n"` (`:1091`).
- export_transcript를 부르는 곳은 GUI `content.py:957` 하나다. 전사 export용 CLI 명령은 없다(`grep export_transcript src` 결과는 `store.py:1074`, `content.py:957`뿐). src 전체에서 `export` 문자열이 나오는 파일은 `ui/main.py`, `content/store.py`, `cli.py`, `ui/content.py` 4개이며, app 계층에 export 모듈은 없다.

### 1.3 dialog overwrite 확인과 `x` 모드의 충돌

- dialog에 options를 주지 않는다(`content.py:944-949`). Qt 기본값이면 기존 파일을 고를 때 덮어쓰기 확인 창이 뜬다 **[추론: Qt 기본 동작, 실행 확인 안 함]**.
- 사용자가 덮어쓰기를 확인해도 실제 쓰기는 `path.open("x")`(`content.py:958`)다. Python `x` 모드는 배타적 생성이므로 기존 파일이면 `FileExistsError`가 난다 **[추론: Python 의미]**. 기존 파일은 바뀌지 않는다.
- 이 실패가 사용자에게 보이는 경로(1.4)는 "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED · 원본은 보존됩니다."이다. 덮어쓰기 거부라는 안내는 없다.

### 1.4 실패 처리와 사용자 문구

- `DesktopAI.operation`의 `guarded` (`ai_bridge.py:386-402`):
  - `StateConflict("DELETION_HISTORY_UNAVAILABLE")`는 `NormalizedFailure`로 바꾼다(`:390-396`).
  - 그 밖에는 `normalize_failure(error)`(`jobs/failures.py:90-101`)를 거친다. `OSError` 계열(`FileExistsError`, `PermissionError` 등)은 `code` 속성이 없다. `UNSUPPORTED_TRANSCRIPT_EXPORT`·`CONTENT_SESSION_DELETED`·삭제 의도 문장 같은 StateConflict/ValidationError 인자는 `CODE_GROUPS`(`failures.py:10-50`)에 없다. 그래서 모두 `TASK_FAILED`가 되고 다시 raise된다(`ai_bridge.py:397-402`).
  - `MemoryError`만 `OOM` → `NormalizedFailure` → `finished`의 `_show_preparation(value, kind="stt", ...)` (`ai_bridge.py:410-415`, `:476-499`)로 간다. 즉 AI 준비 실패 표시가 된다 **[추론: export 문맥에서 OOM 경로]**.
- `Task.run` (`ui/tasks.py:68-86`): 다시 raise된 예외는 `SAFE_CODES`(`tasks.py:20-61`) 밖이면 `"OPERATION_FAILED_MEDIA_PRESERVED"`가 된다(`:82-84`). 예외 문자열이나 경로는 UI로 나가지 않는다(`:73` 주석, `:74-84`).
- `failure(code)` (`ai_bridge.py:426-432`): export는 `failed=`를 넘기지 않는다(`content.py:961`). 그래서 `panel.job_status`에 `"AI 작업 중단: " + code + " · 원본은 보존됩니다."`만 쓴다(`ai_bridge.py:432`). `self.status`(전사 상태 줄)는 실패 때 바뀌지 않는다.
- 성공: `done` → `self.status.setText("전사 내보내기를 완료했습니다.")` (`content.py:961`, 호출 `ai_bridge.py:423-424`). 세션·generation guard가 없어서 다른 세션으로 옮긴 뒤에도 그 화면에 완료 문구를 쓴다 **[추론: lambda에 guard 없음]**. 경로는 표시하지 않는다. announcer를 쓰지 않는다(다른 경로는 `self.announcer.announce` 사용, 예 `content.py:594-600`).
- 바쁨 거부: `DesktopAI.operation`은 `self.busy or self._shutting_down`이면 `False`를 반환한다(`ai_bridge.py:381-382`). export는 반환값을 보지 않는다(`content.py:961`). 그래서 dialog에서 파일을 골랐는데도 아무 일도, 아무 안내도 없을 수 있다. 비교하면 `select_candidate`는 `False`일 때 `failed("AI_BUSY")`를 부른다(`content.py:611-619`).

### 1.5 부분 쓰기·원자성

- 본문 생성(`content.py:957`)이 파일 생성(`:958`)보다 먼저다. 따라서 store 검증 실패(미지원 형식, 무결성, 세션 삭제, 크기 초과)로는 파일이 생기지 않는다.
- `open("x")` 뒤 `write`나 close에서 실패하면(디스크 가득 참, 장치 오류 등) 0바이트 또는 일부만 쓴 파일이 남는다. 정리 코드(try/finally·unlink)가 없다(`content.py:956-959`).
- 임시 파일과 rename, `flush`/`fsync`가 없다(`content.py:956-959`). 같은 저장소의 원자 쓰기 helper `_safe.atomic_json`(`storage/_safe.py:192-213`)이나 `DevicePolicyStore._write_locked`(`app/device_policy.py:375-389`)의 temp→fsync→replace→실패 시 temp 제거 패턴을 쓰지 않는다.
- 저장 텍스트에는 lone surrogate가 들어갈 수 없다 **[추론]**. 저장할 때 `encoded.encode("utf-8")`로 hash를 만들기 때문이다(`store.py:484-492`). 그래서 export에서 `UnicodeEncodeError`가 날 가능성은 낮다.

### 1.6 초점·slot 예외

- `export()`의 GUI 스레드 부분(`content.py:942-954, 961`)에는 try가 없다.
- `self.revision is None` 검사(`:942`)는 dialog **앞**에 있고, `self.revision["revision_id"]` 읽기(`:954`)는 dialog **뒤**에 있다. dialog가 열린 동안에도 250 ms 타이머(`ui/main.py:207-209` → `_tick` → `ai_bridge.tick`, `ai_bridge.py:1354-1391`)가 돈다면, poll `panel.load()`(`ai_bridge.py:1388-1391`, busy가 아닐 때만)나 삭제 결과 처리 `panel.show_transcript(None)`(`ui/main.py:1059-1063`)가 `self.revision`을 바꾸거나 None으로 만들 수 있다. None이 되면 `:954`의 `TypeError`가 Qt slot 밖으로 나간다 **[추론: 모달 dialog의 중첩 event loop에서 timer가 처리된다는 가정. 실행 확인 안 함]**. None이 아니라 다른 revision으로 바뀐 경우에는 클릭할 때 보던 것과 다른 revision을 export한다 **[추론]**.
- 편집 중 검사 `_editing()`(`content.py:743`, `_claim_clicked`의 `:915`에서 사용)를 export는 하지 않는다. export는 저장된 revision을 쓰므로 편집 중인 미저장 값은 들어가지 않는다(`:954-957`).
- src 전체에 `sys.excepthook` 설정이 없다(`grep excepthook src` 0건).

### 1.7 경로 검증 (라이브러리 root 안/밖, 재분석)

- 전사 export 경로에는 검증이 **전혀 없다**: dialog 문자열 → `Path` → `open("x")` (`content.py:944-958`). UNC(`\\server\share`, `\\?\`, `\\.\`), 매핑된 네트워크 드라이브, 상위 구성요소의 symlink/junction/reparse, `..`, ADS(`name:stream`), 예약 장치 이름(CON/NUL 등), hard link, 라이브러리 root 내부 여부를 검사하지 않는다. 대상 파일 자체가 이미 있으면 `x` 모드가 거부한다. 중간 디렉터리의 junction은 따라간다 **[추론: OS 의미]**.
- ContentPanel은 `self.store`만 갖는다. 라이브러리 root는 `self.store.library`(`store.py:371`에서 `self.library` 사용)를 통해 닿을 수 있다. Library root는 `root_path`로 검증된 값이다(`storage/library.py:233`).

## 2. 오디오 export (GUI·CLI 공용 `cli._export`)

### 2.1 GUI `MainWindow.export_selected` (`src/recoryn/ui/main.py:985-1001`)

- 버튼 "오디오 내보내기" → `self.export_selected` (`main.py:319`, `:325-327`).
- 세션이 선택되지 않았거나 `self.busy`면 반환한다(`main.py:986-988`). FINALIZED 여부는 dialog 전에 확인하지 않는다. `_export` 안에서 `ValueError("Only finalized sessions can be exported")`로 실패한다(`cli.py:216-218`).
- `QFileDialog.getExistingDirectory(self, "내보낼 상위 폴더 선택")` (`main.py:989`). 빈 값이면 반환한다(`:990-991`).
- 대상: `Path(base) / ("Recoryn-" + session_id[:12] + "-" + str(time.time_ns()))` (`main.py:992`). 클릭할 때마다 새 하위 폴더 이름을 만든다. 그래서 같은 상위 폴더로 반복 export하면 매번 다른 새 폴더가 생긴다.
- worker: `from recoryn.cli import _export; return _export(self.library, session_id, destination)` (`main.py:994-997`). GUI가 CLI의 private 함수를 직접 쓴다.
- `MainWindow.operation` (`main.py:454-487`): busy면 조용히 반환한다(`:457-458`). 성공 문구는 `"오디오 내보내기 완료: " + str(destination)`이다(`main.py:1000`). **절대 경로를 경고 slot에 표시**한다. 실패 문구는 `"작업 실패: " + code + " · 보존된 원본과 복구 정보를 확인하세요."`(`main.py:481`)이고, code는 `Task.run`의 닫힌 집합이다(대부분 `OPERATION_FAILED_MEDIA_PRESERVED`, `tasks.py:82-84`).
- dialog 전에만 `self.busy`를 검사한다(`main.py:987`). dialog 동안 다른 operation이 시작되면 `self.operation`이 조용히 반환한다(`main.py:457-458`) **[추론]**.

### 2.2 `cli._export` (`src/recoryn/cli.py:212-287`)

- 순서:
  1. FINALIZED 확인(`:216-218`)
  2. `library.write_manifest(session_id)` (`:220`, 원본 라이브러리 쪽 projection 쓰기)
  3. 각 chunk `verify_bundle` sha256 비교(`:223-226`)와 PCM sample type 확인(`:227-228`)
  4. **그 다음에** `_output_directory`가 대상 폴더를 만든다(`:230`)
  5. epoch별 format 혼합 검사(`:235-236`)와 4 GiB WAV 크기 검사(`:237-238`)
  6. `_export_contiguous_runs` (`:239`)
  7. capture-health.jsonl (`:247-276`)
  8. `export.json` (`:283-286`)
- 즉 1~3의 실패는 폴더를 만들지 않는다(시험 `test_cli_finalize.py:194-195`, `test_unfinished_sessions.py:499-502`). 5의 format 혼합·크기 초과는 **폴더를 만든 뒤** 검사하므로, 앞 group의 WAV가 이미 써진 부분 폴더가 남을 수 있다(`:230` 뒤 `:232-239` 루프) **[추론: 루프 순서]**.
- 기존 대상: `_output_directory`의 `resolved.mkdir(parents=True, exist_ok=False)`(`cli.py:208`) 때문에 대상 폴더가 이미 있으면 `FileExistsError`가 난다. 없는 상위 폴더는 만든다. 개별 파일은 `open("xb")`(`:252`, `:343`)와 `open("x")`(`:283`)로 배타적으로 생성한다.
- 원자성과 완료 표시:
  - 임시 폴더나 rename이 없고, 대상 폴더에 바로 쓴다.
  - `capture-health.jsonl`은 flush+fsync(`:267-268`), `export.json`은 flush+fsync(`:285-286`)한다. **WAV 파일에는 fsync가 없다**(`:343-344`, ExitStack close만). 디렉터리 fsync도 없다.
  - 완료 표시는 마지막에 쓰는 `export.json`이다(`:282` 주석 "partial outputs without it are not complete"). 실패하면 부분 폴더를 지우지 않는다. 시험은 marker가 없는지만 본다(`tests/e2e/test_health_export.py:75-90`, `tests/integration/test_pending_deletion_restart.py:1013-1016`).
  - 건강 snapshot이 바뀌면 `ValueError("HEALTH_SNAPSHOT_CHANGED")` (`:269-270`).
- 원본 읽기는 `library.root / chunk.relative_path`의 `blocks.jsonl`·`audio.pcm`을 평범한 `Path.open`으로 연다(`cli.py:303-306`). `_safe.open_file`(identity 재확인)은 쓰지 않는다. 읽은 길이가 다르면 `ValueError("Source media changed during export")` (`:363-366`).
- 출력 내용: track·epoch별 WAV로 나누고, gap(`SEQUENCE_GAP`/`DEVICE_POSITION_GAP`/`BACKEND_DISCONTINUITY`)에서 `-partNNNN` 파일로 나눈다(`:308-344`). f32는 int16으로 바꾼다(`:346-350`, `:367-370`). 결과 dict는 `{"session_id", "files", "complete": True}`(`:287`)이고, files에는 상대 파일명과 매핑(source_ranges 등)만 있다(`:352-386`). 대상 절대 경로는 넣지 않는다.

### 2.3 대상 경로 검증 `_output_directory` (`cli.py:192-209`)

- 문자열 접두가 `\\` 또는 `//`이면 `ValueError("Network export paths are not supported")` (`:193-194`). UNC, `\\?\`, `\\.\`가 여기에 걸린다.
- `path.absolute()` (`:195`)를 쓴다. `os.path.abspath`가 아니어서 `..`를 어휘적으로 접지 않는다(비교: `_safe.check_path`는 `os.path.abspath`, `_safe.py:120`).
- 존재하는 모든 조상(자기 자신 포함)을 `lstat`해서 symlink나 `FILE_ATTRIBUTE_REPARSE_POINT`이면 `ValueError("Linked export paths are not supported")` (`:196-204`).
- `resolve()` 뒤 `library_root.resolve()` 아래이면 `ValueError("Exports must be outside the source library")` (`:205-207`).
- **검사하지 않는 것**:
  - 드라이브 종류(매핑된 네트워크 드라이브). `GetDriveTypeW`를 쓰지 않는다. 비교: `_safe.root_path` `_safe.py:99-109`, `_artifact_io.local_path` `models/_artifact_io.py:223`, `DevicePolicyStore.path` `app/device_policy.py:278`
  - ADS `:`. 비교: `_safe.safe_path` `:140-141`, `local_path` `:221-222`
  - 예약 장치 이름. 비교: `_safe.identifier` `:27-35`는 식별자 전용
  - hard link·특수 파일. 비교: `_safe.check_path` `:128-131`
- 검사와 `mkdir` 사이, `mkdir`과 파일 생성(`:252`, `:283`, `:343`) 사이에 재검사가 없다(TOCTOU) **[추론]**.

### 2.4 반복 export

- CLI, 같은 대상: 두 번째 실행은 `FileExistsError` → exit 1 (`cli.py:208`, `:464-474`). 시험은 `tests/e2e/test_cli.py:53`(종료 코드만)과 `tests/integration/test_app_service.py:249-252`(종료 코드 1, 기존 출력 바이트와 원본 불변. 출력 payload는 `capsys.readouterr()`로 버리고 검사하지 않는다)이다.
- CLI·함수, 서로 다른 대상: 각 대상에 새 폴더가 생긴다. 상태 모델 시험이 반복 호출은 한다(`tests/unit/test_unfinished_sessions.py:494-497`, `tests/property/test_pending_deletion_case_space.py:115-117`). 그러나 `export.json` 존재나 `complete`만 확인하고, 두 export의 WAV 내용·frame·매핑이 같은지는 비교하지 않는다.
- GUI: 클릭마다 `time_ns` 하위 폴더를 만든다(`main.py:992`). GUI 반복 export 시험은 없다(GUI export 시험은 `tests/ui/test_recovery_ui.py:569-576` 한 번뿐).

## 3. CLI (`src/recoryn/cli.py`)

### 3.1 기본 root

- `_default_root()`: `LOCALAPPDATA`가 있고 비어 있지 않으면 `Path(LOCALAPPDATA)/"Recoryn"`, 없거나 빈 문자열이면 `Path.home()/".local"/"share"/"recoryn"` (`cli.py:21-23`). parser를 만들 때 default로 평가한다(`:39-41`).
- GUI 진입점의 기본값은 **다르다**: `run(root=None)`이면 `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"` (`ui/main.py:1508-1512`).
  - `LOCALAPPDATA`가 없으면 `~/Recoryn`이 되어 CLI의 `~/.local/share/recoryn`과 다르다.
  - `LOCALAPPDATA=""`이면 `Path("")/"Recoryn"`, 즉 현재 작업 디렉터리 기준 상대 경로 `Recoryn`이 된다 **[추론: get이 빈 문자열을 돌려줌]**. 다만 Library가 `root_path`에서 `os.path.abspath`로 절대화한다(`_safe.py:98`, `library.py:233`).
  - `recoryn gui`는 CLI root를 넘긴다(`cli.py:393-397`). `recoryn-desktop` gui-script는 `recoryn.ui:launch`(`pyproject.toml:40-41`) → `launch(root=None)`(`ui/__init__.py:4-7`)이라 GUI 기본값을 쓴다.
- Library root 검증: `Library.__init__`의 `self.root = root_path(root)` (`library.py:233`). `root_path`는 UNC/`//` 거부, `GetDriveTypeW` 0·1·4(알 수 없음·root 없음·네트워크) 거부, 그리고 `check_path`를 한다(`_safe.py:95-111`).

### 3.2 명령 목록·출력·종료 코드

- 진입: `pyproject.toml:37-38` `recoryn = "recoryn.cli:main"`, `__main__.py`는 `raise SystemExit(main())`.
- 전역 옵션: `--version`(`cli.py:38`), `--root`(`:39-41`).
- 하위 명령(`:42-71`): `gui`, `simulate [--seconds]`, `list [--unfinished | --delete-pending]`, `inspect ID`, `recover ID`, `export ID --output DIR`(필수, help "new local directory", `:59-60`), `delete ID [--retry-only] [--expected-generation N]`, `finalize ID`.
- parser 오류: argparse `SystemExit(2)`. `--expected-generation`에 `--retry-only`가 없으면 `parser.error`(`:88-89`). 시험은 Library를 만들지 않는지 본다(`tests/e2e/test_cli_pending_deletions.py:212-218`, `tests/e2e/test_cli.py:62-66`).
- `gui`: `launch(str(args.root))`의 반환값. `ImportError`면 `{"error":"DESKTOP_DEPENDENCY_MISSING","install":"recoryn[desktop]"}`, exit 1 (`:393-400`).
- 나머지 명령: `with Library(args.root)`(`:408`). `simulate`가 아니면 `library.check_management_history()`(`:411-412`)를 먼저 한다. 결과는 `_print`(`json.dumps(..., ensure_ascii=False, sort_keys=True, allow_nan=False)`, `:93-94`)로 stdout에 한 줄로 쓴다(`:447`).
  - `export` 성공 출력: `{"complete":true,"files":[...],"session_id":...}` (`:287`). 대상 경로는 없다.
  - `inspect`: state, state_version, chunks(`to_dict`, 라이브러리 상대 `relative_path` 포함 `storage/chunks.py:95-105`), capture_health (`cli.py:428-436`).
- 종료 코드:
  - 기본은 0 (`:460`).
  - `recover`/`finalize` 결과의 `health_recovery.status == "DEFERRED"`면 2 (`:448-451`).
  - `delete --retry-only`는 `deleted is True and state == "DELETED_LOCAL"`일 때만 0, 그 밖에는 2 (`:452-459`).
  - `KeyboardInterrupt`는 `{"error":"INTERRUPTED","recovery_available":true}`, exit 130 (`:461-463`).
  - 잡힌 오류는 1 (`:464-474`).

### 3.3 안전 오류 payload와 일반 예외

- 잡는 범위: `except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError)` (`cli.py:464`). 여기에는 하위 클래스인 `ValidationError`/`StateConflict`(ValueError, `domain/__init__.py:25`, `:29`), `RecordingError`(RuntimeError, `app/recording.py:45`), `SecurityError`(RuntimeError, `security/_core.py:25`), `FileExistsError`·`PermissionError`, JSON 해석 오류(ValueError)가 들어간다.
- payload: `{"error": type(error).__name__, "message": "Operation failed; media preserved"}` (`:466`). 예외 문자열과 repr은 출력하지 않는다(`:465` 주석). **예외 클래스 이름은 출력한다**(예 `FileExistsError`, `ValidationError`, `OperationalError`).
  - `code` 키는 삭제 계열(`list --delete-pending`, `delete --retry-only`)에서 `_deletion_error_code`(`:120-137`, 닫힌 4종과 `INVALID_SESSION_ID`, `STORAGE_ERROR`)로 붙는다(`:467-468`).
  - `finalize`·`recover`·`list --unfinished`에서는 `_error_code`(`:97-117`, `NOT_FOUND`/닫힌 refusal 5종/`STATE_CONFLICT`/`STORAGE_ERROR`)로 붙는다(`:469-472`).
  - `export`·`inspect`·`simulate`·일반 `list`·일반 `delete`에는 `code`가 없다.
- **잡히지 않는 예외**: `TypeError`, `AttributeError`, `AssertionError`(예 `cli.py:362`의 `assert`), `wave.Error`(Exception 하위), `MemoryError`, `IndexError` 등. 이것들은 `main` 밖으로 나가 Python 기본 traceback을 stderr로 쓰고 exit 1이 된다 **[추론: Python 기본 동작]**. traceback에는 예외 메시지와 설치 소스 경로가 들어간다. `_print(result)`도 try 안(`:447`)이라, NaN 같은 직렬화 ValueError는 안전 payload가 되지만 `TypeError`(직렬화 불가)는 traceback이 된다 **[추론]**.

## 4. 공통 경로·원자 쓰기 도구

### 4.1 `src/recoryn/storage/_safe.py`

| 이름 | 행 | 의미 |
| --- | --- | --- |
| `identifier` | `:24-36` | `[A-Za-z0-9][A-Za-z0-9_-]{0,127}`, CON/PRN/AUX/NUL/COM0-9/LPT0-9 거부 |
| `canonical` | `:51-57` | sort_keys·compact·`allow_nan=False` UTF-8 JSON bytes |
| `strict_json` / `read_json` | `:73-87` / `:173-175` | 크기 제한·중복 키·float 거부 JSON 읽기 |
| `root_path` | `:95-111` | `\\`·`//` 거부 → `os.path.abspath` → Windows `GetDriveTypeW` 0·1·4 거부 → `check_path` |
| `check_path` | `:114-131` | abspath의 모든 존재 구성요소를 lstat: symlink·reparse(0x400) 거부, 일반 파일 hard link(`st_nlink != 1`) 거부, 일반 파일·디렉터리가 아니면 거부. docstring: 같은 사용자 권한 공격자의 경쟁 교체에 대한 OS sandbox는 아님(`:115-119`) |
| `safe_path` | `:134-146` | root 아래 상대 부분만 허용(절대·drive·`..`·`\`·`:` 거부), `is_relative_to(root)`, `check_path` |
| `mkdir` | `:149-152` | `check_path` → `mkdir(parents, exist_ok=True)` → `check_path` |
| `open_file` | `:155-170` | `rb` 또는 `O_CREAT|O_EXCL`(+`O_NOFOLLOW`) 생성, 열기 전후 `check_path`, fd와 이름의 (dev, ino) 비교, 일반 파일·`nlink==1` 확인 |
| `write_all` / `sync` | `:178-184` / `:187-189` | short write 반복 / flush+fsync |
| `atomic_json` | `:192-213` | 8 MiB 제한, 기존 파일 schema 확인, 같은 폴더 `.tmp-<uuid>`를 `open_file("xb")`로 쓰고 fsync → `check_path` 두 번 → `os.replace` → finally에서 temp 제거. 디렉터리 fsync 없음, 전원 장애 보장 없음(`:208-209` 주석) |
| `remove_tree` | `:220-231` | `check_path`하면서 재귀 삭제 |

- 사용처(import): `storage/library.py:52-67`(atomic_json 등 대부분), `storage/chunks.py:22`, `storage/deletion_history.py:24`, `storage/_coordination.py:17`, `app/media.py:20`(atomic_json·mkdir·open_file·safe_path), `app/device_policy.py:29`, `app/ai.py:38`, `ui/ai_bridge.py:40`, `ui/models.py:35`, `ui/pcm_playback.py:24`, `diarization/process.py:17`·`backend.py:15`·`models.py:11`, `models/manager.py:16`, `models/ollama.py:24`, `models/gpu_runtime.py:49`, `models/_artifact_io.py:29`.
- `root_path` 사용: `library.py:233`, `chunks.py:279`·`:376`, `models/manager.py:172`, `models/gpu_runtime.py:400`, `models/ollama.py:33`·`:143`·`:147`·`:164`, `diarization/models.py:18`.
- `atomic_json` 사용: `library.py:2732`·`:3643`, `app/media.py:351`, `models/manager.py:198`·`:219`.
- **`cli.py`와 `ui/content.py`는 `_safe`를 import하지 않는다.** cli는 자체 `_output_directory`(2.3)를 쓰고, content.py는 아무 검증도 하지 않는다.

### 4.2 그 밖의 경로 검증·원자 교체 helper

- `models/_artifact_io.local_path(path, io)` (`:213-230`): 사용자가 고른 외부 모델 경로용이다. `\\`·`//` 거부(UNC, `\\?\`, `\\.\`), 절대 경로이며 `X:` 드라이브 형식이어야 함, `text[2:]`에 `:`가 있으면 ADS로 거부, `GetDriveTypeW`가 `DRIVE_ALLOWED={2,3,6}`(이동식·고정·RAM, `:56`)이어야 함, `os.path.normpath` 뒤 `check_path`. 실패하면 닫힌 `ArtifactError("CAPABILITY_UNSUPPORTED", PATH_NOT_LOCAL/PATH_NOT_ABSOLUTE/PATH_STREAM/PATH_LINK)`. 이것이 현재 코드에서 **사용자 선택 경로를 가장 엄격하게 거르는 helper**이다. I/O seam은 `ArtifactIo`(`:95-148`)이다.
- `app/device_policy.DevicePolicyStore.path()` (`:268-284`): `\\`·`//` 거부, 절대 경로 요구, `_DRIVE_REJECTED=(0,1,4)`(`:53`), `check_path`. 쓰기 `_write_locked`(`:359-389`)는 `.device-policy.json.<uuid>.tmp`를 `open_file("xb")`로 만들고 write_all, fsync, `_replace`(PermissionError를 시한 안에서 재시도, `:391-404`)한다. 실패하면 temp를 제거하고, 제거마저 실패하면 `WRITE_FAILED_TEMP_LEFT`. I/O seam은 `PolicyIo`(`:163-236`)이다.
- `security/_core.check_path` (`:78-91`): `\\`·`//` 거부, link·reparse·hard link 거부를 하고 `SecurityError("UNSAFE_PATH")`를 낸다. `security/ledger.py:87`·`:151`·`:359-406`(witness temp → `os.replace` `:367`), `security/_core.py:158`·`:177`·`:220`, `security/consent.py:583`·`:730`에서 쓴다.
- 그 밖의 `os.replace`: `models/gpu_runtime.py:451`·`:519`(staging 교체, 자체 reparse 검사 `:211`·`:286`·`:305`), `storage/library.py:3601`·`:3647`, `diagnostics/__init__.py:97`(로그 회전).
- backup/import: ddbb909의 src에는 사용자 경로로 backup이나 import를 하는 코드가 없다(`grep -i backup|restore src` 결과는 device_policy 상태명, schema의 `RestoreEffect`, diagnostics 로그 회전, a11y focus restore뿐). G-P09 backup/import 경로 정책은 코드로 확인할 수 없다.

## 5. 기존 시험

### 5.1 export·CLI 관련 시험이 고정하는 것

- `tests/e2e/test_cli_finalize.py`
  - `:95-112` finalize 두 번(멱등). **`:108` `assert str(root) not in first.stdout`**: finalize **성공** 출력에 root 경로가 없음.
  - `:115-137` finalize refusal 2종(`DELETE_PENDING`, `NOT_FOUND`): exit 1, `code`, `message == "Operation failed; media preserved"`, 키 집합 `{"error","code","message"}`(`:133-137`). 매개변수 decorator는 `:121`, 함수는 `:122`. 출력 안의 경로·canary는 검사하지 않는다.
  - `:174-217` kill→recover→finalize→export 체인. 이른 export는 exit 1이고 대상 폴더가 생기지 않음(`:194-195`). export WAV 바이트 결합이 기대값과 같음(`:207-215`).
  - `:230-275` junction·hard link 세션 격리(`INSPECTION_UNSAFE`). export 대상 경로 검사는 아니다.
- `tests/e2e/test_cli.py`: help/version이 저장소를 만들지 않음(`:22-26`). simulate→inspect→list→export→WAV 형식/frame(`:29-52`). **같은 대상 재export는 exit 1**(`:53`, 종료 코드만). 잘못된 duration은 exit 2이고 root를 만들지 않음(`:62-66`). 모든 호출이 `--root`를 명시한다.
- `tests/e2e/test_ai_workflow.py:110-142`: `content.export_transcript(..., "srt")`가 `"00:00:00,000 --> 00:00:00,500"`을 포함함(`:121-122`). 편집으로 새 revision이 생긴 뒤에도 **원 revision의 SRT가 처음과 같음**(`:139`). store API 수준이며 GUI나 파일 쓰기는 거치지 않는다.
- `tests/unit/test_content.py:107-121`: txt/srt/vtt/json의 독립 oracle(한글, `&<tag>`, CRLF, 1시간 경계)과 미지원 형식 `ValidationError`. `:124-130`: 빈 전사의 srt `""`, vtt `"WEBVTT\n\n"`.
- `tests/integration/test_app_service.py`
  - `:214-260`: CLI export의 WAV 샘플을 확인한다. 같은 대상 재실행은 exit 1이고 기존 출력·원본 바이트는 불변(`:249-253`, payload는 `:251`에서 버림). 라이브러리 내부 대상 `root/"forbidden"`은 exit 1이고 생성되지 않음(`:254-260`).
  - `:263-288`: sequence 순서.
  - `:352-395`: gap 보존과 frame 매핑.
- `tests/e2e/test_health_export.py:22-72`: 건강 snapshot export. `:75-90`: 건강 상세 실패 시 `export.json`이 없음(부분 출력이 미완료로 남음).
- `tests/e2e/test_recording_control.py:201-217`: 한 chunk 안의 source gap 분할(CLI `main`).
- `tests/integration/test_pending_deletion_restart.py:962-1016`: 복사 뒤 삭제해도 외부 사본 불변(`:971-975`), 삭제 뒤 export는 StateConflict이고 폴더 미생성(`:976-980`), export 도중 삭제 경쟁(`:981-1016`, 입력이 사라지면 OSError이고 `export.json` 없음).
- `tests/integration/test_unfinished_recovery.py`: `:1036-1039` 미확정 세션 `_export`는 `ValueError("Only finalized")`. `:1064-1069` 확정 뒤 `_export` 오디오 바이트가 기대값과 같고 `export.json`이 있음(O6). `:1454-1469` 다른 프로세스가 Library를 잡고 있을 때 `main finalize`는 exit 1, `code == "STATE_CONFLICT"`, `"message" in output`.
- `tests/e2e/test_cli_pending_deletions.py:176-209`: 삭제 계열 CLI 32행(process/main). exit 1이면 `code`·`message`, 키 집합 ⊆ `{"error","message","code"}`(`:197-199`). **root 경로(원문·JSON 이스케이프)가 없고 `"Traceback"`·`"injected"`가 없음**(`:202-204`). 현재 CLI 출력 canary는 이것 하나다(삭제 계열 한정, stdout만).
- UI
  - `tests/ui/test_recovery_ui.py:549-576`: `getExistingDirectory`를 monkeypatch해서 확정 → **오디오 export 1회**. 경고가 `"오디오 내보내기 완료"`로 시작하고 `exports/*/export.json`이 있음. 실패 경로와 반복 export는 없다.
  - `tests/ui/test_pending_deletion_ui.py:836-843`: 경고 slot에 놓인 "오디오 내보내기 완료: …" 문구를 tick이 덮지 않음.
  - **전사 GUI export(`ContentPanel.export`) 시험은 없다**: tests 전체에 `getSaveFileName`과 `panel.export(` 호출이 0건이다. `"전사 내보내기"` 문구 검사도 0건이다.
- `_export` 직접 호출(경로 검증 외의 목적): `tests/unit/test_media.py:89`, `tests/ui/test_track_health_ui.py:34-43`, `tests/integration/test_track_health.py:983`, `tests/integration/test_network_boundary.py:63`(CLI export가 네트워크를 쓰지 않음).
- `_output_directory`의 UNC·링크·reparse 거부를 직접 고정하는 시험은 찾지 못했다. tests에서 `Network export`·`Linked export`·`_output_directory` 문자열이 0건이다. 라이브러리 내부 거부는 `test_app_service.py:254-260`에 있다.

### 5.2 GF-18 잔여의 현재 타당성

- **기본 root 분기 미시험: 맞다.** tests에 `_default_root` 0건. 모든 CLI 시험이 `--root`를 명시한다. GUI `run()`도 명시 root로만 부른다(`tests/ui/test_device_policy_ui.py:915`, `:917`). tests의 `LOCALAPPDATA` 설정은 device policy 격리용이다(`tests/ui/conftest.py:31`, `tests/integration/test_device_policy.py:415`). 문서 근거 `docs/reviews/g01-gap-recording.md:129`(G1A-50).
- **오디오 반복 export(서로 다른 새 대상)의 의미 동일성 미시험: 맞다.** 반복 호출은 있지만(`test_unfinished_sessions.py:494-497`, `test_pending_deletion_case_space.py:115-117`) WAV 내용·frame·매핑을 서로 비교하지 않는다. 같은 대상 재실행 거부만 확인한다(`test_cli.py:53`, `test_app_service.py:249-252`). GUI 반복 export 시험은 없다. 전사 SRT 재생성 동일성은 `test_ai_workflow.py:139`가 덮는다(`s3-bundle-plan.md:47`이 이미 정정).
- **일반 CLI 오류 canary 미시험: 맞다.** canary(경로·Traceback·주입 문자열)는 삭제 계열에만 있다(`test_cli_pending_deletions.py:202-204`). export·inspect·recover·simulate·일반 list의 오류 출력 내용은 검사하지 않는다(종료 코드만: `test_cli.py:53`, `test_cli_finalize.py:195`, `test_app_service.py:250`, `:254-259`). finalize·recover 오류는 키 집합·code만 본다(`test_cli_finalize.py:133-137`, `test_unfinished_recovery.py:1461-1463`). 잡히지 않는 예외(3.3)의 stderr traceback을 다루는 시험도 없다. 문서 근거 `g01-gap-recording.md:193`(G1A-113, 옛 행 `cli.py:302-308` 인용).

## 6. G-P12c와 `ui/content.py` export 코드의 겹침

- G-P12c 범위(`docs/collaboration/assignments.md:532`): 선택 쓰기 완료 콜백의 `_refresh_candidates()`, 전사 버전 콤보 `_version_changed`, poll `load`에서 삭제 의도 `StateConflict`가 Qt slot 밖으로 나가는 문제.
- ddbb909 기준 행:
  - `_refresh_candidates` 정의 `content.py:344-410`. 계획의 `:603`은 `select_candidate.done` 안의 **호출 위치**다(`:587-604`, 호출 `:603`, 이어서 `focus.restore` `:604`).
  - `_version_changed` `content.py:674-676`(`self.store.transcript(...)`를 GUI 스레드에서 try 없이 호출, `:676`).
  - `load` `content.py:288-341`. poll 호출은 `ai_bridge.py:1388-1391`, 선택 호출은 `ai_bridge.py:474`.
- export `content.py:941-961`과 **겹치는 행은 없다**. 같은 함수도 아니다.
- 공유 상태와 경로(직렬 배정이 필요한 근거):
  - `self.revision`: `show_transcript`가 설정한다(`content.py:622-624`). `load`(`:338`)·`_version_changed`(`:676`)·`_claim_clicked`(`:923`)가 `show_transcript`를 부른다. export는 이것을 `:942`·`:954`에서 읽는다. G-P12c가 `_version_changed`/`load`의 실패를 어떻게 처리하느냐(예: 실패 시 `self.revision` 유지 또는 None)에 따라 export 대상 revision이 정해진다.
  - `self.status` QLabel: export 성공 문구(`:961`), `show_transcript`(`:653-664`), `_claim_clicked`(`:916`, `:921`, `:933`)가 같은 slot을 쓴다.
  - `self.operation`(ai_bridge 단일 busy lane): export(`:961`), `select_candidate`(`:611`), `select_version`(`:684`), 편집 저장이 함께 쓴다. ai_bridge의 busy 동안 poll `load`가 억제된다(`ai_bridge.py:1389`).
- export worker의 예외는 `Task`/`guarded`가 닫힌 code로 바꾸므로 slot 밖으로 나가지 않는다(1.4). export의 slot 예외 위험은 GUI 스레드 부분(`:954`)뿐이다 **[추론, 1.6]**.
- 미추적 문서 `docs/testing/g10-export-split-cases.md`(ddbb909 밖, 작성자 w5:p8)는 G-P10이 `cli._export`/`_export_contiguous_runs`를 공유 exporter로 고친다는 계획이다(같은 문서 `:12`, `:14`). GS-P03이 `cli._export`나 `_output_directory`를 건드리면 G-P10과 파일이 겹친다.

## 계약에 중요한 사실 요약

1. 전사 GUI export는 경로 검증이 전혀 없다. dialog 문자열을 그대로 `open("x")`한다(`content.py:944-958`). UNC·링크·라이브러리 내부·ADS·장치 이름이 모두 통과한다.
2. dialog의 덮어쓰기 확인 뒤 `x` 모드가 `FileExistsError`로 실패하고, 사용자에게는 "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED"만 보인다(`ai_bridge.py:432`, `tasks.py:82-84`).
3. 전사 export는 temp·rename·fsync가 없고, 쓰기 중 실패한 부분 파일을 정리하지 않는다(`content.py:956-959`). store 검증 실패는 파일 생성 전이다(`:957`).
4. 형식은 확장자만으로 정하고 선택 필터는 무시한다(`:953`, `:944`). busy 거부(`operation`이 False)는 아무 안내 없이 무시된다(`:961`, `ai_bridge.py:381-382`).
5. 오디오 export 경로 검증 `_output_directory`(`cli.py:192-209`)는 UNC 문자열, 조상 링크·reparse, 라이브러리 내부를 막는다. 매핑 네트워크 드라이브·ADS·장치 이름·hard link는 막지 않는다. `_safe`/`local_path`와 따로 구현됐다.
6. 오디오 export는 새 폴더(`exist_ok=False`)에 바로 쓰고 `export.json`(fsync)을 완료 표시로 쓴다. WAV에는 fsync가 없고, 실패한 부분 폴더는 남는다. 일부 검사(`:235-238`)는 폴더 생성 뒤에 한다.
7. GUI 오디오 export는 private `cli._export`를 재사용하고(`main.py:995-997`), 대상 이름에 `time_ns`를 붙여 매번 새 폴더를 만든다. 성공 문구에 절대 경로를 표시한다(`main.py:1000`).
8. CLI 오류 payload는 예외 문자열 대신 **예외 클래스 이름**을 출력한다(`cli.py:466`). `code`는 삭제·finalize·recover·list --unfinished에만 붙는다. 잡히는 예외 집합(`:464`) 밖의 예외는 stderr traceback이 된다.
9. 기본 root는 CLI(`cli.py:21-23`)와 GUI(`main.py:1510-1511`)의 대체값이 다르다(LOCALAPPDATA가 없거나 빈 경우).
10. GF-18 잔여 3건(기본 root, 서로 다른 대상 반복 export의 의미 동일성, 일반 CLI 오류 canary)은 지금도 시험이 없다. 전사 GUI export 시험은 0건이다.

## 확인하지 못한 것

- Qt `getSaveFileName`(Windows 네이티브 dialog)이 기본으로 덮어쓰기 확인을 띄우는지, 확장자 없이 입력하면 선택 필터의 확장자를 자동으로 붙이는지. 코드에 `setDefaultSuffix`나 options가 없다는 사실만 확인했다. 실행 확인은 하지 않았다.
- 모달 dialog가 열린 동안 250 ms 타이머의 poll `load`가 실제로 실행되어 `self.revision`을 바꾸거나 None으로 만드는지(1.6의 TypeError 경로). 코드 경로만 확인했다.
- `_output_directory`에 `NUL`·`CON` 같은 장치 이름이나 `dir:stream` ADS를 주었을 때 Python 3.13 Windows의 `lstat`/`resolve`/`mkdir` 실제 결과. 매핑된 네트워크 드라이브에서 `resolve()`가 UNC로 바뀌는지와 그에 따른 라이브러리 내부 비교 결과.
- OneDrive 등 name-surrogate가 아닌 reparse point에서 `lstat`이 reparse 속성을 보고하는지(`check_path`와 `_output_directory` 공통).
- 잡히지 않는 예외가 실제로 일어나는 구체 입력(예: 손상된 `blocks.jsonl`의 타입 오류, `wave.Error`)과 그 traceback 내용. 경로를 정해 재현하지 않았다.
- `MemoryError`(OOM)가 export에서 `_show_preparation(kind="stt")`로 어떤 문구를 내는지(`ai_status(preparation=...)`의 OOM 문구는 읽지 않았다).
- G-P09 backup/import 경로 정책. ddbb909의 src에서 해당 코드를 찾지 못해 대조하지 못했다. 배정표의 G-P09 현재 상태 전체도 정독하지 않았다.
- 시험은 grep과 해당 행 읽기로만 확인했다. 실행하지 않았으므로 통과 여부와 coverage는 확인하지 않았다.
