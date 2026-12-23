# GS-P03a 구현 계약과 경우의 수 — 안전한 전사 export(G01BR-15)

- **상태:** 구현 작성자 rcy-claude-pb의 봉인본이다. 시험·제품 코드보다 먼저 썼다. 자기 최종 승인은 하지 않는다. 보안 관점 비작성자 검토가 필수다(계약 §4.1).
- **근거:**
  - 계약 r4: `build/gs-p03-contract/r4/contract.md` `3702cc7c…` §4, `cases.md` `ffe6cc40…` 단위 a
  - 판정: `decisions-r5.json` `ec2496a9…`(S3-R4-1~5, unit_a "after G-P12c publish, with security review")
  - 그 전 판정: decisions-r1~r4
- **기준:** main `8a11ecf`(G-P12c·GS-P03b·G11b 공개 뒤). 행 번호는 이 commit으로 다시 고정했다.

| 인용 | 8a11ecf |
|---|---|
| 전사 GUI export | `src/recoryn/ui/content.py:1059-1079`(`export`) |
| G-P12c 분류 상수 | `content.py:54` `_DELETED_CODES` |
| 표시 guard 선례 | `content.py:653`·`:675`(`session_id`·`view_generation`), `view_generation`은 `_enter_session`(`:342`)에서만 오른다 |
| 실제 operation | `src/recoryn/ui/ai_bridge.py:381-442`. 예외는 `guarded`(`:396-412`)가 `NormalizedFailure`로 바꾸거나 다시 던져 `job_status` "AI 작업 중단"(`:442`)으로 간다 |
| 경로 판정 재사용 | `storage/_safe.py` `check_path` `:114-131`, `open_file` `:155-170`, `write_all` `:178-184`, `sync` `:187-189`. `models/_artifact_io.py` `DRIVE_ALLOWED` `:56`, `ArtifactIo.drive_type` `:98-107`, 선례 `local_path` `:213-230` |
| store | `content/store.py` `transcript` `:605-608`, `export_transcript` `:1074-1091` |
| 장치 이름 출처 | `_safe.identifier` `:24-37`, `schema._mb_name` `:922-926`, `domain/__init__.py:45-46` |

## 1. 구현 계약(계약 r4 위에서 판정 r5 S3-R4-1~5를 닫는다)

### 1.1 파일(5, 계약 §4.1과 같음)

1. 신규 `src/recoryn/app/export_target.py`. PySide6와 `recoryn.ui`를 import하지 않는다.
2. `src/recoryn/ui/content.py`: `export()`와 그 결과 표시(문구 표, 분류)만 바꾼다.
3. 신규 `tests/unit/test_gsp03a_export_target.py`(TP 20, TL 2, TA 9 = 31)
4. 신규 `tests/ui/test_gsp03a_transcript_export_ui.py`(TF 15, TR 5, TU 2, TD 1, TW 3, TV 2 = 28)
5. 신규 `docs/testing/gs-p03a-transcript-export-cases.md`(이 문서의 §1~§4 요지와 결과)

### 1.2 `export_target` 공개 API

| 이름 | 뜻 |
|---|---|
| `EXPORT_TARGET_UNSAFE`·`EXPORT_TARGET_INSIDE_LIBRARY`·`EXPORT_TARGET_EXISTS`·`EXPORT_TARGET_UNSUPPORTED_FORMAT` | 판정 거부 code(닫힌 집합) |
| `ExportTargetError(code)` | 판정 거부. `.code`가 위 넷 중 하나 |
| `FILTERS` | 필터 문자열 → 확장자 손 표: `"SRT (*.srt)"`→srt, `"VTT (*.vtt)"`→vtt, `"Text (*.txt)"`→txt, `"JSON (*.json)"`→json(현행 dialog 필터와 같은 문자열) |
| `DIALOG_FILTER` | `";;".join(FILTERS)`(dialog에 넘기는 문자열) |
| `default_name(session_id, revision_id)` | `transcript-<session 앞 12>-<revision 앞 8>.srt`(GD-P03-13 A) |
| `ExportIo` | 판정·worker의 OS 연산 전부. 기본 구현은 기존 함수에 위임만 한다: `drive_type`→`ArtifactIo().drive_type`, `check`→`_safe.check_path`, `open_new`→`_safe.open_file(path, "xb")`, `write`→`_safe.write_all`, `sync`→`_safe.sync`, `lstat`·`listdir`·`remove`·`rename`→`os`. 새 쓰기 primitive는 없다(I5) |
| `judge(filename, chosen_filter, library_root, *, io=None) -> ExportTarget` | C-A1 판정. 쓰기 0. `ExportTarget(path, format)`을 돌려주거나 `ExportTargetError`를 낸다 |
| `export_file(filename, chosen_filter, library_root, *, read, recheck, io=None, platform=sys.platform) -> ExportResult` | C-A4 worker. **어떤 `Exception`도 밖으로 내지 않는다**(C-A8). `BaseException`(KeyboardInterrupt 등)은 잡지 않는다 |
| `ExportResult(kind, code=None, error=None, leftover=None)` | 닫힌 결과. 문자열 필드는 `kind`·`code`·`leftover`(파일 이름만)뿐이다 |
| 실패 종류 | `DONE`, `TARGET_REFUSED`(code 포함), `READ_REFUSED`·`RECHECK_REFUSED`(원 예외 객체), `IO_FAILED`(원 예외 객체, 표시 안 함), `PUBLISH_EXISTS`, `PLATFORM_UNSUPPORTED` |

- **callable 서명(S3-R4-3):**
  - `read(format: str) -> str`: worker가 판정한 형식을 받는다. content.py는 형식을 다시 정하지 않는다(I5).
  - `recheck() -> None`: 예외를 내면 게시하지 않는다.
- **`IO_FAILED`에 원 예외 객체를 담는 이유:** 표시는 하지 않는다. 변이 MA-13("실패 표시에 `str(error)` 포함")이 TW-02 canary로 죽을 수 있게 한다.

### 1.3 판정 순서(C-A1, 구현 해석 R-I1 포함)

입력 `filename`(dialog 결과 문자열)에서 최종 이름을 먼저 정한다.
- 확장자(마지막 `.` 뒤, 소문자)가 `srt`·`vtt`·`txt`·`json`이면 그 형식이다(필터 무시, TF-14).
- 확장자가 없고 필터가 `FILTERS`에 있으면 그 확장자를 붙인 이름이 최종 이름이다(TF-09~12).
- 그 밖(다른 확장자, 확장자 없음 + 알 수 없는 필터)은 형식 거부 후보다. 형식 거부는 아래 6에서 낸다.

| 순서 | 검사(최종 이름 기준) | code | I/O |
|---|---|---|---|
| 1 | `\\`·`//` 접두, 비절대 또는 드라이브 문자 아님(`len(drive) != 2` 또는 `drive[1] != ":"`), 드라이브 뒤 `:`(ADS) | UNSAFE | 없음 |
| 5′ | 장치 이름(합집합 상수, base = 첫 `.` 앞에서 끝 공백을 뺀 대문자), 끝 점·끝 공백 | UNSAFE | 없음 |
| 2 | `io.drive_type(anchor)`가 `{2, 3, 6}`(`DRIVE_ALLOWED` import) 밖 | UNSAFE | probe |
| 3 | `io.check(final)` = `_safe.check_path`. `ValidationError`, 또는 FNF 아닌 `OSError`(조상을 확인할 수 없음) | UNSAFE | lstat |
| 4 | 라이브러리 root 포함: `normcase(abspath)` 기준 `commonpath`(대소문자 무시) | INSIDE_LIBRARY | resolve |
| 6 | 형식 거부 후보 | UNSUPPORTED_FORMAT | 없음 |
| 7 | 부모 `lstat`이 디렉터리가 아님 또는 없음 → UNSAFE. 부모 목록에 최종 이름과 `casefold`가 같은 항목이 있음, 또는 최종 이름 `lstat`이 성공 → EXISTS | UNSAFE / EXISTS | lstat, listdir |

- **R-I1(구현 해석, 검토 요청):** 계약의 순서 5(장치 이름·끝 점·끝 공백)는 I/O가 없는 문자열 검사다. 그래서 순서 1 바로 뒤(5′)로 옮겼다.
  - 이유: 장치 경로(`COM1.srt` 등)에 GetDriveType·lstat을 부르지 않게 한다. 장치 경로에 대한 open·stat은 장치 handle을 건드릴 수 있다.
  - 효과: code는 같다. 라이브러리 안의 장치 이름만 INSIDE 대신 UNSAFE가 된다(행 0).
  - 시험: TP-07~09가 lstat·stat·probe 호출 0을 함께 단언한다.
- **장치 이름 합집합(출처 셋, 주석으로 적음):** `CON`·`PRN`·`AUX`·`NUL`·`CLOCK$`·`CONIN$`·`CONOUT$`, `COM0`~`COM9`·`LPT0`~`LPT9`, `COM¹`~`COM³`·`LPT¹`~`LPT³`
- 판정 순서 1 안의 두 검사 겹침과 MA-01·MA-15 등가는 계약대로다.

### 1.4 worker 순서와 예외 → 실패 종류 전사 표(C-A4, S3-R4-3)

| 단계 | 연산 | 예외 → 종류 |
|---|---|---|
| ① | `judge` | `ExportTargetError` → `TARGET_REFUSED(code)`. 그 밖의 `Exception` → `IO_FAILED` |
| ② | `platform != "win32"` | → `PLATFORM_UNSUPPORTED`(임시 0, rename 0, read 0) |
| ③ | `data = read(format).encode("utf-8")` | 모든 `Exception`(encode 오류 포함) → `READ_REFUSED(error)` |
| ④ | 임시 = 같은 부모의 `.recoryn-export-<uuid4 hex>.tmp`, `io.open_new(임시)` | `ValidationError` → `TARGET_REFUSED(EXPORT_TARGET_UNSAFE)`. 그 밖 → `IO_FAILED`. 열린 handle의 `(st_dev, st_ino)`를 기록한다 |
| ⑤ | `io.write(stream, data)` | `Exception` → `IO_FAILED` |
| ⑥ | `io.sync(stream)` 뒤 닫기 | `Exception` → `IO_FAILED` |
| ⑦ | `recheck()` | `Exception` → `RECHECK_REFUSED(error)` |
| ⑦′ | `io.check(최종)`·`io.check(임시)`·라이브러리 포함 재검사 | `ValidationError` → `TARGET_REFUSED(UNSAFE)`, 포함 → `TARGET_REFUSED(INSIDE_LIBRARY)`, 그 밖 → `IO_FAILED` |
| ⑧ | `io.rename(임시, 최종)`(Windows `os.rename`: 대상이 있으면 실패) | `FileExistsError` → `PUBLISH_EXISTS`. 그 밖 → `IO_FAILED` |
| 정리 | ④ 뒤의 모든 실패: `lstat(임시)`의 `(st_dev, st_ino)`가 기록과 같고 일반 파일일 때만 `io.remove(임시)` | 불일치·실패 → `leftover = 임시 이름`. 종류는 바뀌지 않는다 |

- 모든 예외는 정확히 한 종류로 간다. ①·④~⑧의 예상 밖 예외는 `IO_FAILED`로 접는다(표시는 `EXPORT_FAILED`).

### 1.5 content.py(C-A2·A3·A6·A8·A9)

- **클릭 시점에 고정:** `session_id`, `revision_id`, `view_generation`, `store`, 라이브러리 root(`store.library.root`)(C-A6)
- **dialog:** `QFileDialog.getSaveFileName(self, "고정 전사 버전 내보내기", default_name(...), DIALOG_FILTER, "", QFileDialog.Option.DontConfirmOverwrite)`. 취소면 아무것도 하지 않는다.
- **operation:** `self.operation(work, done, failed=failed)`
  - `work`는 `export_file(..., read=lambda f: store.export_transcript(revision_id, f), recheck=…store.transcript(revision_id)…)`
  - `False`면 busy 문구를 쓴다(C-A9).
  - G-P09a는 아직 공개되지 않았으므로 유지보수 gate는 사실로만 기록한다(GD-P03-12).
- **표시:** `done`·`failed` 모두, 클릭 때의 `session_id`·`view_generation`이 그대로일 때만 `status`에 쓴다(C-A8). `job_status`는 건드리지 않는다.
- **매핑:**
  - `DONE` → 완료
  - `TARGET_REFUSED` → 그 code
  - `PUBLISH_EXISTS` → EXISTS
  - `IO_FAILED`·`PLATFORM_UNSUPPORTED` → FAILED
  - `READ_REFUSED`·`RECHECK_REFUSED` → 분류 규칙
- **분류 규칙(계약 §4.3, `len(args) == 1` 정확 일치):**
  1. `StateConflict`이고 `args[0] in _DELETED_CODES`(G-P12c 상수 재사용) → SESSION_DELETED
  2. `ValidationError`·`StateConflict`이고 `args == ("DELETION_HISTORY_UNAVAILABLE",)` → HISTORY_UNAVAILABLE
  3. 그 밖(`KeyError` 포함) → FAILED

**손 문구 표(content `status`).**

| code | 문구 |
|---|---|
| 완료 | `전사 내보내기를 완료했습니다.`(현행 유지) |
| EXPORT_TARGET_EXISTS | `같은 이름의 파일이나 폴더가 있어 내보내지 않았습니다 · 다른 이름을 고르세요.` |
| EXPORT_TARGET_UNSAFE | `이 위치에는 내보낼 수 없습니다 · 네트워크·링크·장치 이름이 아닌 로컬 폴더에서 새 이름을 고르세요.` |
| EXPORT_TARGET_INSIDE_LIBRARY | `라이브러리 폴더 안에는 내보낼 수 없습니다 · 라이브러리 밖 폴더를 고르세요.` |
| EXPORT_TARGET_UNSUPPORTED_FORMAT | `지원하지 않는 형식입니다 · SRT·VTT·TXT·JSON 중 하나로 저장하세요.` |
| EXPORT_SESSION_DELETED | `이 세션은 삭제됐거나 삭제가 진행 중이라 내보내지 않았습니다.`(G-P12c "deleted" 문구 체계) |
| EXPORT_HISTORY_UNAVAILABLE | `삭제 이력을 확인할 수 없어 내보내지 않았습니다.`(G-P12c "history" 체계, export 사실) |
| EXPORT_FAILED | `전사를 내보내지 못했습니다.` 원본 보존을 단정하지 않는다. 남은 임시가 있으면 ` · 남은 임시 파일: <이름>`을 붙인다 |
| busy | `다른 AI 작업이 진행 중이라 내보내지 않았습니다 · 끝난 뒤 다시 내보내세요.` |

### 1.6 S3-R4-4(사실 범위 한정)

- 계약 C:78 "`StateConflict(…deletion intent)`는 의도가 아직 대기 중일 때만 나온다"는 **export의 revision 기준 읽기(`_load`)에서만** 참이다.
  - 삭제가 끝나면 FK CASCADE로 revision 행이 먼저 없어져 `KeyError(revision_id)`가 난다.
  - 세션 기준 읽기(`get_session`·`active_transcript`)는 삭제 완료 뒤에도 `deleted_sessions` 행 때문에 같은 `StateConflict`를 낸다.
- 계약 C:76의 "세션이 없으면 `get_session`의 KeyError"는 FK CASCADE 아래 export 경로에서 도달하지 않는다.
- 행 기대(TR-03·04 대기 의도, TW-01 KeyError)는 바뀌지 않는다.

### 1.7 S3-R4-5(경우의 수 머리 동기화)

- 이 단위의 분모는 **59**다: TF 15, TP 20, TL 2, TA 9, TR 5, TU 2, TD 1, TW 3, TV 2. 층은 unit 31(TP·TL·TA), UI 28이다.
- 근거는 계약 r4와 decisions-r3·r4·r5다. 작성은 r1 pB, r2~r4 p9, 구현 계약은 pB다. r2(112)에서 바뀐 수는 +9(r3 +7, r4 +2)이고, 합 121이다.
- **TA 가족 층:** unit이다. worker가 돌려준 **닫힌 실패 종류**와 파일 시스템만 본다(code·문구는 content.py 매핑, TW·TV가 본다).

### 1.8 시험 seam

- **unit:** `judge`·`export_file`을 직접 부른다. 장애는 `ExportIo` 하위 클래스로 넣는다.
- **UI:**
  - TF·TR·TU·TD·TV는 실제 `ContentPanel.export`를 쓴다. `getSaveFileName`은 monkeypatch한다. operation은 동기 실행 대역(action을 부르고 결과로 done을 부름)이다.
  - 장애·barrier는 `export_target.ExportIo`의 메서드를 클래스 수준에서 monkeypatch한다. 제품에 시험 전용 seam을 더하지 않는다.
- **TW:** 실제 `MainWindow`의 `ai_bridge.operation`(QThreadPool Task)과 `ai_bridge.panel`(ContentPanel)을 쓴다. 가짜 CredentialVault를 쓰고(읽기 None, 쓰기·삭제 fail), 행마다 새 Library·창이다.
- **TR-03·04 대기 의도 fixture:** G-P12c 선례(`tests/ui/test_content_deletion_slots_ui.py`의 `fault("INTENT")`)대로 claim된 reader Job으로 `delete_session`을 `DELETE_PENDING`에 둔다. 계약이 든 열린 ChunkWriter와 같은 효과(`deleted` False)다.

## 2. 입력 분할과 분모(계약 r4 cases a.1·a.2와 같은 ID)

- **TF 15:** {srt, vtt, txt, json} × {소문자, 대문자} 8 + 확장자 없음 × 필터 4 + 확장자 없음 × `"Other (*.*)"` 1 + `.doc` 1 + `.txt` + SRT 필터 1
- **TP 20:**
  - TP-01 상대, 02 `\\srv\share`, 03 `//srv/share`, 04 `\\?\C:\…`, 05 `\\.\…`, 06 ADS
  - 07 `CON.srt`, 08 끝 점, 09 끝 공백
  - 10 드라이브 4, 11 조상 symlink(권한 없으면 UNVERIFIED skip), 12 조상 junction, 13 대상 자체가 링크(대상 이름 자리에 junction)
  - 14 라이브러리 안, 15 대소문자 변형, 16 기존 파일, 17 대소문자만 다른 기존 파일, 18 기존 디렉터리
  - 19 부모 없음, 20 부모가 파일
- **TL 2:** 드라이브 2(주입), 일반 폴더
- **TA 9:**
  - 01 read가 무결성 예외
  - 02 임시 open 실패, 03 쓰기 ENOSPC, 04 fsync 실패, 05 게시 경쟁
  - 06 게시 기타 OSError, 07 정리 실패, 08 짧은 쓰기(0바이트 진행), 09 win32 아님
- **TR 5:**
  - 01 dialog 중 다른 revision 표시
  - 02 dialog 중 세션 변경
  - 03 ⑥ 뒤·⑦ 전 삭제 의도(대기)
  - 04 dialog 중 삭제 의도(대기)
  - 05 dialog 중 `deletion-journal/.tmp-` 잔여
- **TU 2:** dialog 취소, busy
- **TD 1:** dialog 호출 인자
- **TW 3:** 실제 operation + {revision 행 삭제 → `KeyError`, ⑤ `OSError(canary)`, 게시 경쟁}
- **TV 2:** UI에서 라이브러리 안 대상, UI에서 기존 파일 대상
- **합 59.** 직적 전수를 만들지 않는 근거와 제외는 계약 r4 cases a.1·a.4 그대로다.

## 3. 독립 oracle

- **공통:** 기대는 손 literal과 손 표다. `export_target`의 code 상수·장치 이름 상수·`FILTERS`, `_DELETED_CODES`, `DRIVE_ALLOWED`, `ContentStore._encode`·`_timestamp`는 기대를 만드는 데 쓰지 않는다. 시험 대상 함수만 부른다.
- **TF:** 계약 r4 cases a.3의 srt·vtt·txt 손 literal(UTF-8, BOM 0)과 json 구조 oracle(parse = 손 dict, `revision_id`는 생성 반환값, `content_hash`는 소문자 hex 64, 표준 라이브러리 재직렬화와 bytes 같음)
  - 대상 폴더에는 최종 파일 하나만 남고 임시는 0이다. 완료 문구, `job_status` 불변
  - TF-13·15는 형식 문구, 파일 0이다.
- **TP:** `ExportTargetError.code`가 순서표대로다.
  - 판정 중 `builtins.open`·`os.open`·`os.mkdir`·`os.rename`·`os.replace` 호출 0
  - 폴더 목록 불변, 기존 파일 bytes·mtime 불변
  - TP-02~05·07~09는 lstat·stat·probe 호출 0(I7 spy, UNC 인자는 즉시 AssertionError)
- **TL:** `DONE`, 최종 bytes = srt literal
- **TA:** 닫힌 실패 종류, 최종 이름 0, 임시 정리(TA-07은 `leftover`에 임시 이름, 다른 파일 불변). 결과 문자열 필드에 canary 0
  - TA-05: 경쟁 파일 bytes 불변
  - TA-09: read·임시·rename 0
  - **TA-01 부수 단언(S3-R4-2):** 새 `python -I` 하위 프로세스에서 `sys.modules["PySide6"] = None` 뒤 `import recoryn.app.export_target`이 성공하고, `recoryn.ui` 모듈이 0개다.
- **TR:**
  - TR-01: A의 bytes
  - TR-02: 예외 0, A의 bytes, 새 세션 `status`는 세션 변경 뒤 값 그대로
  - TR-03: SESSION_DELETED 문구, 최종 0, 임시 정리
  - TR-04: SESSION_DELETED 문구, 임시 0
  - TR-05: HISTORY 문구, 임시 0
  - 모두 `job_status` 불변
- **TU:**
  - TU-01: 파일 0, `status` 불변
  - TU-02: busy 문구, 파일 0
- **TD:** options에 `DontConfirmOverwrite`, 기본 이름 손 literal
- **TW:**
  - 공통: `status` = 손 문구. `job_status` 불변이고 "AI 작업 중단"·STT 준비 문구·canary·`Traceback` 0
  - TW-01: FAILED 문구이고, 삭제 문구 아님, "보존" 0
  - TW-02: FAILED, 최종 0, 임시 정리
  - TW-03: EXISTS, 경쟁 파일 불변
- **TV(S3-R4-1):**
  - `status` = 그 code의 손 문구(INSIDE_LIBRARY·EXISTS)
  - `job_status` 불변, "AI 작업 중단"·STT 준비 문구·canary 0
  - 대상 폴더 목록 전후 같음
  - TV-01: 라이브러리 원본(실제 녹음 세션의 `audio.pcm`·`blocks.jsonl`) bytes 불변
  - TV-02: 기존 파일 bytes·mtime 불변
  - 경로: worker ①의 `TARGET_REFUSED` 사전 판정 경로
  - **TV-01 부수 단언:** content.py의 결과 → 문구 함수가 모든 종류·code(UNSAFE·UNSUPPORTED·DELETED·HISTORY·FAILED와 leftover 덧붙임 포함)에서 §1.5 손 문구 표와 같다.

## 4. 변이

**필수 17(계약 r4 cases a.6과 같은 ID·검출 행):**

| ID | 결함 | 검출 행 |
|---|---|---|
| MA-02 | ADS 검사 제거 | TP-06 |
| MA-03 | 라이브러리 포함 검사 제거 | TP-14, TP-15 |
| MA-04 | `check_path` 호출 제거 | TP-11, TP-12 |
| MA-05 | 게시를 `os.replace`로 | TA-05, TW-03 |
| MA-06 | 임시 없이 최종 이름에 직접 쓰기(정리 없음) | TA-03 |
| MA-07 | 임시 정리 생략 | TA-03·04·05·06·08 |
| MA-08 | ⑦ 재확인 생략 | TR-03 |
| MA-09 | revision을 dialog 뒤에 읽기 | TR-01, TR-02 |
| MA-10 | `DontConfirmOverwrite` 생략 | TD-01 |
| MA-11 | 확장자 없을 때 필터 확장자 미부착 | TF-09~12 |
| MA-12 | 장치 이름 검사 제거 | TP-07 |
| MA-13 | 실패 표시에 `str(error)` 포함 | TW-02 |
| MA-14 | 드라이브 종류 검사 제거 | TP-10 |
| MA-16 | busy 안내 생략 | TU-02 |
| MA-23 | 판정 순서 1 전체 제거 | TP-01~06 |
| MA-24 | `KeyError`를 삭제 의도로 분류 | TW-01 |
| MA-25 | DHU를 삭제 의도나 FAILED로 분류 | TR-05 |

- **선택:** MA-17~22·26~30(계약 r4 그대로)
- **새 선택 변이:**
  - MA-31: `export_target`이 `recoryn.ui.content`를 import(S3-R4-2) → TA-01 부수 단언
  - MA-32: 장치 이름 검사를 I/O 뒤로(R-I1 되돌림) → TP-07 spy
- **등가:** MA-01·MA-15(계약대로)
- **판정:** 각 필수 변이는 검출 행 각각에서 FAIL이어야 KILLED다. 변이 묶음은 HEAVY 요청으로 root 승인 뒤 돌린다.

## 5. 실행 계획

1. 시험 2파일을 쓰고, BASE(8a11ecf, 제품 무변경)에서 실행해 FAIL을 실측한다. 예상: unit 31은 `export_target` 없음으로 모두 FAIL, UI 28은 대부분 FAIL. 현행 동작과 우연히 맞는 행(TU-01 등)은 기록한다.
2. 제품을 구현한다.
3. 후보 tree(8a11ecf + 5파일)에서 59행 + census를 LF 3회·CRLF 1회 돌린다.
4. 관련 모듈 LF·CRLF: `tests/ui/test_content_ui.py`, `test_content_deletion_slots_ui.py`, `test_basis_a11y_ui.py`, `tests/unit/test_content.py`, `tests/integration/test_ai_independent.py`, `test_basis_publication.py`, `tests/property/test_basis_a11y_case_space.py`
5. 정적 3종: ruff check·format, `mypy src/recoryn scripts packaging`
6. HEAVY 요청(필수 변이 17 + 선택 일부) 뒤 report.md(REVIEW_READY)를 낸다.
