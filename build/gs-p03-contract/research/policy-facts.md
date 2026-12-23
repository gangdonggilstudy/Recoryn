# GS-P03 계약 초안용 정책·선행 사실 조사

- **성격:** 조사 산출이다. 계약 결정·배정·구현 허가가 아니다.
- **작성:** rcy-claude-pb(GS-P03 계약 작성자)가 띄운 읽기 전용 하위 에이전트. 쓰기는 이 파일 하나다.
- **기준:** HEAD = `ddbb909`. 작업 트리에는 미추적 보류 4건만 있다(시작 시 `git status --short`). 제품 file:line은 모두 HEAD 기준이다.
  - `src/recoryn/cli.py`: 474줄, LF SHA-256 `67e538bb…32e4`(HEAD blob). 공개 `494342a` 때와 같은 hash다(`build/g09a-prep/g10-export-intake.md:136`).
  - `src/recoryn/ui/content.py`: 961줄, HEAD blob LF `29c9978d…24d5`. 마지막 변경은 `de27a81`(G-P12b)이다(`git log -1`).
  - `build/`는 `.gitignore:13`으로 추적되지 않는다. build 문서는 협업 정본이 아니라 작업 기록이다.
- **하지 않은 것:** 시험·ruff·mypy·제품 import 0, Git 쓰기 0, 다른 세션 입력 0. `docs/testing/g10-export-split-cases.md`는 읽기만 했다.
- **표기:** `[추론]`은 직접 읽은 줄에서 끌어낸 판단이고, 그 밖은 인용한 줄에 그대로 있는 사실이다.

---

## 1. 원 지적과 계획 행

### 1.1 G01BR-15 (`docs/reviews/g01-gap-ai-security-ui-review.md:73`)

- **근거 요구:** architecture §비밀과 데이터 수명의 "export/import 경로 정규화·root 이탈·symlink/reparse 검증"과 validation S03이다.
  - 원문: `docs/architecture-v1.md:241` "export/import 경로는 정규화하고 지정 root 이탈, 절대 경로, traversal, symlink/reparse point를 검증한다."
  - `docs/validation-plan.md:112`(S03): "지정 root 이탈 없음, 삭제 부활 없음, 파일·metadata 입력 한도와 version 검사".
  - `docs/validation-plan.md:33`(U05): "동일 revision export … 동일 콘텐츠 재생성, traversal 경로 거부".
- **지적 내용:**
  - 전사 내보내기가 대화상자 경로에 `path.open("x")`로 바로 쓴다.
  - reparse·링크 검사가 없고, 라이브러리 내부 금지 같은 검증도 없다.
  - CLI 오디오 내보내기는 이를 검사한다.
  - `"x"` 모드 때문에 대화상자에서 덮어쓰기를 확인해도 FileExistsError로 실패한다.
- **판정:** "행 추가, PARTIAL S3".
- **인접 지적 G01BR-14(`:72`):** UI가 `from recoryn.cli import _export`를 직접 쓴다. GS-P10 몫이다.
- **현재 코드(HEAD):**
  - `src/recoryn/ui/content.py:941-961` `ContentPanel.export`
    - `:944-949` `QFileDialog.getSaveFileName(self, "고정 전사 버전 내보내기", "transcript.srt", "SRT …;;VTT …;;Text …;;JSON …")`
    - `:952` `path = Path(filename)`
    - `:953` 형식은 확장자로 정한다(`path.suffix.lower().lstrip(".")`). 선택한 필터 `chosen`은 받기만 하고 쓰지 않는다(`:944`, 이후 사용 없음).
    - `:956-959` worker 안에서 `store.export_transcript(...)`로 문자열을 먼저 만든다. 그다음 `path.open("x", encoding="utf-8", newline="\n")`로 최종 이름에 직접 쓴다.
    - 임시 파일, fsync, 원자 게시, 경로 검사가 모두 없다.
    - `:961` `self.operation(write, lambda value: self.status.setText("전사 내보내기를 완료했습니다."))`이며 `failed` 콜백이 없다.
  - 내용 생성은 `src/recoryn/content/store.py:1074-1091` `export_transcript`다. json, txt, srt, vtt를 지원하고, 그 밖은 `ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")`다(`:1080-1081`).
    - `transcript()`(`:605-608`)는 `_load`(`:437-454`)를 거친다. `_load`가 `_live`(`:364-382`)를 부르므로 삭제 의도, tombstone, 세션 없음을 읽을 때 거부한다. body hash 무결성도 확인한다(`:458-462`).
    - [추론] 문자열을 만든 뒤 파일을 쓰기 전에 삭제 의도가 생겨도 파일은 쓰인다. 최종 게시 직전에 권위를 다시 확인하지 않는다.
  - 실패 표시 경로:
    - `ui/ai_bridge.py:386-402` `guarded`가 `normalize_failure`(`jobs/failures.py:90-101`)로 정규화한다. 코드가 `TASK_FAILED`이면 다시 raise한다.
    - `ui/tasks.py:68-84`가 SAFE_CODES(`:20-60`)에 없는 코드를 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾼다.
    - `ui/ai_bridge.py:426-432`가 `job_status`에 "AI 작업 중단: <code> · 원본은 보존됩니다."를 쓴다.
    - [추론] 따라서 FileExistsError 같은 전사 export 실패는 "AI 작업 중단: OPERATION_FAILED_MEDIA_PRESERVED"로 보인다. 전사 패널의 `status`에는 아무것도 표시되지 않는다.

### 1.2 GF-18 (`docs/reviews/g01-gap-recording.md:311`)

원문은 "시험만"이다. FINALIZING 복구, 기본 경로, golden bundle 바이트 fixture, 재내보내기 동일성, CLI 오류 출력 내용, `test_process_crash`의 finalize·manifest kill 단계를 다룬다. 등급은 S3이고 선행은 없다.

| 하위 | 원문 | 요구 |
| --- | --- | --- |
| G1A-24 | `g01-gap-recording.md:96` | FINALIZING 복구 시험 |
| G1A-50 | `:129` | "Git 저장소 밖 사용자 전용 로컬 경로". 기본값 `%LOCALAPPDATA%\Recoryn`(`cli.py:21-23`). 기본 경로 시험이 없다. 설계 원문은 `architecture-v1.md:124`다 |
| G1A-58 | `:137` | golden bytes fixture |
| G1A-93 | `:174` | 재실행 내보내기 동일성. 기존 node는 같은 경로 재실행 거부만 확인한다. 설계 원문은 `architecture-v1.md:178` "동일 입력은 동일 콘텐츠"다 |
| G1A-113 | `:193` | 오류 출력에 예외 repr·경로를 내지 않는다. 출력 내용을 확인하는 node가 없다. 계약 원문은 `product-contracts.md:17`이다 |
| V-F03 | `:239` | finalize·manifest kill 단계 |

### 1.3 S3 묶음 계획 (`docs/implementation/s3-bundle-plan.md`)

계획의 파일:줄은 `b925520` 기준이다(`:7`). 파일 목록과 순서는 제안이며, C00 승인 뒤 확정한다(`:13`, `:54`).

- **GF-18 행(`:22`):** 부분 해소된 것은 FINALIZING 복구, finalize/manifest kill(G-P04), 고정 전사 SRT 재생성이다.
  - 남은 것: 기본 root 분기, 독립 golden bytes, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체.
  - 배분: P03에 default root, 오디오 반복 export, 일반 CLI 오류 canary를 두고, P08에 golden fixture를 둔다. G04 kill 시험은 새로 만들지 않는다.
- **§3 GF-18(`:45-50`):**
  - 기본 root는 "LOCALAPPDATA 있음/없음 분기를 외부 파일 변경 없이 환경 fixture로" 검증한다(`:48`).
  - CLI 오류는 "일반 오류·삭제·확정/복구 분기를 구분하고 canary 비밀·원문·경로·repr가 출력에 없는지" 확인한다. 기존의 일부 닫힌 코드 시험을 대체하지 않는다(`:48`).
  - 오디오 반복 export는 "같은 고정 입력을 서로 다른 새 대상에 내보내 WAV 내용/frame·매핑의 의미 동일성"을 본다. "UUID 출력 경로를 그대로 비교하는 oracle는 피한다. G-P10의 향후 분할·완료 marker도 같은 oracle를 승계한다"(`:49`).
- **G01BR-15 행(`:27`):** "유효, S3 유지하되 보안 검토 필수". 사용자 선택 경로의 공통 검증이 없고, dialog overwrite 확인 뒤 x 모드 실패가 남는다.
  - P03 범위: "app의 공통 안전 export 대상 API, ui/content.py의 연결, 경로/재분석·라이브러리 내부·기존 파일·실패 원자성 시험. 기존 파일 기본 거부와 명시 교체 지원 중 계약을 먼저 결정".
  - 대조 대상: "G-P12 ui/content.py, G-P09a/b backup/import 경로 정책, G-P10 export 완료 marker. 공통 경로 정책을 복제하지 않는다."
- **§4 P03 행(`:60`):**
  - 포함 항목: G01BR-15와 GF-18의 default root, 반복 export, 일반 CLI 오류 잔여.
  - 파일: "app의 안전 export 대상/명령 모듈, src/recoryn/ui/content.py·cli.py의 연결, tests/ui의 실제 dialog 경로 시험·tests/e2e의 CLI/export 시험. 공통 경로 검증 모듈 변경은 필요성을 확인한 뒤 승인받는다."
  - 선행: "G-P12 ui/content.py 정리 뒤. G-P09 backup/import의 경로 정책과 G-P10 완료 marker/분할 정책을 대조하고 공유 exporter를 중복 만들지 않는다."
  - 순서: "3, 경로 계약을 먼저 고정하고 구현 순서는 G12/G09/G10과 조정".
- **§4 P10 행(`:67`):** "CLI에서 공유할 공개 exporter"를 app 명령으로 추출한다. 선행은 "P01/P03 및 … G-P09b/G-P10 동작이 정리된 뒤"다.
- **§5 ui/content.py 행(`:79`):** 충돌 단위는 G-P12, P03, P09/P10이다. "후보 선택/basis·접근성 계약은 G12 소유다. P03은 export 경로만, P09는 남은 provenance/latest/OUTDATED만 맡아 같은 API를 이중 추가하지 않는다."
- **§6-4(`:88`):** "P03의 기존 파일 기본 거부/명시 원자 교체 중 정책 … 계약 단계에서 승인한다. 이 분석이 제품 API 변경 승인은 아니다."
- **승인 기록:** 배정표 GS 행(`docs/collaboration/assignments.md:543`) APPROVED. ① P01~P10의 정식 ID를 GS-P01~GS-P10으로 한다. ④ 각 단위의 정책·API·형식은 착수 계약에서 승인한다. ⑤ 분모·oracle·변이는 착수 계약에서 정한다.

### 1.4 원문 요구의 분해(GS-P03 대상)

| 요구 | 원문 | HEAD 현황(직접 확인) |
| --- | --- | --- |
| 공통 경로 검증(정규화, root 이탈, 절대 경로, traversal, symlink/reparse) | `architecture-v1.md:241`, `validation-plan.md:112`, `:33` | 전사 export에는 없다(`content.py:952-958`). 오디오 export는 `cli.py:192-209` `_output_directory`가 맡는다. 아래 1.5 참고 |
| 라이브러리 내부 금지 | G01BR-15(`:73`), s3 `:27` | 오디오만 있다(`cli.py:206-207` `resolved.is_relative_to(library_root.resolve())`). 시험은 `tests/integration/test_app_service.py:254-260`(root 아래 `forbidden` 거부, 디렉터리 미생성) |
| 기존 파일 정책 | s3 `:27`, `:88` | 전사는 `"x"`로 FileExistsError가 난다(`content.py:958`). 오디오는 새 디렉터리만 허용한다(`cli.py:208` `mkdir(parents=True, exist_ok=False)`). 같은 출력으로 다시 export하면 exit 1이고 bytes는 그대로다(`test_app_service.py:249-253`, `tests/e2e/test_cli.py:53`) |
| 실패 원자성 | s3 `:27` | 전사는 최종 이름에 직접 쓴다(`content.py:958-959`). 오디오는 WAV를 최종 이름에 `"xb"`로 쓴다(`cli.py:339-343`). 완료 marker `export.json`도 최종 이름에 `"x"`, flush, fsync로 쓴다(`cli.py:282-286`). 주석은 "The index is the completion marker; partial outputs without it are not complete"(`:282`)다 |
| default root | GF-18/G1A-50, s3 `:48` | 아래 1.6 참고 |
| 반복 export | G1A-93, s3 `:49` | 전사: `tests/e2e/test_ai_workflow.py:121,139`(같은 revision의 SRT 문자열이 편집 뒤에도 같다). 오디오: 서로 다른 새 대상으로 두 번 내보내는 node가 없다(`test_app_service.py:249-250`은 같은 경로 재실행 거부만 확인한다) |
| 일반 CLI 오류 | G1A-113, s3 `:48` | 아래 1.7 참고 |

### 1.5 기존 경로 검사 구현의 위치(공통 모듈 여부)

공통 "export 대상" 모듈은 없다. 비슷한 검사가 다섯 곳에 따로 있다.

| 위치 | 하는 일 | 하지 않는 일 |
| --- | --- | --- |
| `src/recoryn/cli.py:192-209` `_output_directory`(오디오 export 전용) | 문자열이 `\\`·`//`로 시작하면 거부(`:193-194`). `absolute()` 조상 전체를 `lstat`해 symlink 또는 `FILE_ATTRIBUTE_REPARSE_POINT`를 거부(`:195-204`). `resolve()` 뒤 library root 내부를 거부(`:205-207`). `mkdir(parents=True, exist_ok=False)`(`:208`) | 드라이브 종류(`GetDriveTypeW`) 검사, `:` 대체 스트림 검사가 없다. mkdir 뒤 링크와 identity를 다시 확인하지 않는다. [추론] 검사와 생성 사이의 경쟁(TOCTOU)이 열려 있다 |
| `src/recoryn/storage/_safe.py:95-111` `root_path` | UNC 문자열 거부, `GetDriveTypeW` 0·1·4 거부, `check_path` | library root 전용이다 |
| `storage/_safe.py:114-131` `check_path` | 모든 조상의 링크·reparse 거부, 정규 파일 `st_nlink != 1` 거부, 특수 파일 거부. docstring은 "cooperating-process boundary, not an OS sandbox"(`:117-118`) | |
| `storage/_safe.py:134-146` `safe_path` | 상대 부분 경로의 절대·드라이브·`..`·`\\`·`:` 거부, root 이탈 거부 | |
| `storage/_safe.py:155-170` `open_file` | `O_CREAT\|O_EXCL\|O_NOFOLLOW`, 연 뒤 다시 `check_path`, fd와 경로의 (dev, ino) 일치, 정규 파일, `nlink==1` | |
| `storage/_safe.py:178-184` `write_all` | short write를 이어 쓰고, 0 진행이면 OSError | |
| `storage/_safe.py:192-213` `atomic_json` | 같은 디렉터리 `.tmp-<uuid>`에 `xb`, fsync, 재검사 뒤 **`os.replace`(덮어쓰기)** (`:207`). 주석은 "Directory fsync is not portable to Windows … not … a guarantee about … power loss"(`:208-209`) | no-replace 게시가 아니다 |
| `src/recoryn/security/_core.py:78-91` `check_path` | UNC 거부, 링크·reparse 거부, 하드링크 거부. `SecurityError("UNSAFE_PATH")` | |
| `src/recoryn/models/_artifact_io.py:213-230` `local_path` | UNC·`\\?\`·`\\.\` 거부, 절대 드라이브 경로 요구, `text[2:]`에 `:`가 있으면 ADS로 거부, `DRIVE_ALLOWED={2,3,6}`(`:56`), `io.check` | 닫힌 코드는 `PATH_NOT_LOCAL`, `PATH_NOT_ABSOLUTE`, `PATH_STREAM`, `PATH_LINK` |
| `src/recoryn/app/device_policy.py:268-284` | UNC 거부, 절대 경로 요구, `_DRIVE_REJECTED=(0,1,4)`(`:53`), `io.check` | |

- **시험 공백:** `_output_directory`의 UNC·링크 거부 분기를 부르는 시험은 tests에 없다(`grep -rln "_output_directory\|Linked export\|Network export\|outside the source library" tests` 0건). root 내부 거부만 `test_app_service.py:254-260`에 있다.
- **동기화 폴더:** 판별 코드가 src에 없다(`grep -rn "OneDrive\|CloudFiles\|RECALL_ON" src/recoryn` 0건). GF-14(`g01-gap-recording.md:307`)는 `v1-gap-plan.md:78` "이후"로 미뤄져 있다. architecture는 활성 저장소만 네트워크·동기화 폴더를 금지한다(`architecture-v1.md:124`).

### 1.6 기본 root(G1A-50)의 현재 사실

- **CLI:** `cli.py:21-23`이다. `LOCALAPPDATA`가 비어 있지 않으면 `<LOCALAPPDATA>/Recoryn`이고, 그 밖에는 `Path.home()/.local/share/recoryn`이다.
  - parser를 만들 때 평가된다(`cli.py:40` `default=_default_root()`).
  - `recoryn gui`는 `launch(str(args.root))`로 이 값을 넘긴다(`cli.py:393-397`).
- **GUI 직접 진입:** `pyproject.toml:41` `recoryn-desktop = "recoryn.ui:launch"` → `ui/__init__.py:4-7` `run(root=None)` → `ui/main.py:1508-1512`.
  - 식은 `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"`이다. LOCALAPPDATA가 없으면 `~/Recoryn`이다.
  - [추론] `LOCALAPPDATA=""`이면 `Path("")/"Recoryn"`, 즉 현재 디렉터리 기준 상대 경로가 된다. CLI는 같은 경우 `~/.local/share/recoryn`이다.
  - **두 진입점의 기본 root 식이 다르다.**
- **참고:** 장치 정책 저장 위치는 LOCALAPPDATA만 쓰고, 없으면 `LOCATION_UNAVAILABLE`이다(`app/device_policy.py:95-100`).
- **시험:**
  - `_default_root`를 직접 다루는 시험은 없다(`grep -rn "_default_root" tests` 0건).
  - 환경 fixture의 선례: `tests/integration/test_device_policy.py:412-415`(`{}`와 `{"LOCALAPPDATA": ""}`), `tests/ui/conftest.py:31`(UI 시험은 LOCALAPPDATA를 TEMP로 바꾼다).

### 1.7 일반 CLI 오류 출력(G1A-113)의 현재 사실

- **잡는 예외:** `cli.py:464-474`가 `(ValueError, RuntimeError, OSError, sqlite3.Error, KeyError)`를 잡는다.
  - payload는 `{"error": type(error).__name__, "message": "Operation failed; media preserved"}`이고 exit 1이다.
  - `code`는 deletion 계열(`:467-468`, `_deletion_error_code` `:130-137`)과 finalize·recover·`list --unfinished`(`:469-472`, `_error_code` `:108-117`)에만 붙는다.
  - **export, simulate, inspect, 일반 list, 일반 delete는 `code` 없이 예외 타입 이름만 나간다.**
- **예외 상속:** `ValidationError`와 `StateConflict`는 `ValueError`의 하위다(`domain/__init__.py:25,29`). `SecurityError`는 `RuntimeError`의 하위다(`security/_core.py:25`). 모두 위 tuple에 잡힌다.
  - [추론] tuple 밖 예외(TypeError 등)는 잡히지 않고 Python 기본 traceback이 stderr로 나간다.
- **그 밖의 출력 경로:** `KeyboardInterrupt`는 `{"error": "INTERRUPTED", "recovery_available": True}`와 130이다(`:461-463`). GUI 의존성 누락은 `DESKTOP_DEPENDENCY_MISSING`과 1이다(`:398-400`). `--expected-generation` 오용은 `parser.error`다(`:88-89`).
- **기존 단언:**
  - `tests/e2e/test_cli_finalize.py:108`: finalize 성공 stdout에 root 경로가 없다.
  - `:115-137`: finalize 거부의 닫힌 code와 message, 키 집합 `{"error","code","message"}`.
  - `tests/e2e/test_cli_pending_deletions.py:197-204`: stdout에 root(원문과 JSON escape)·"Traceback"·"injected"가 없다.
  - 위 단언은 모두 **stdout만** 본다. stderr, export 실패, simulate·inspect 실패의 출력 내용을 단언하는 node는 찾지 못했다.

---

## 2. G-P10(4 GiB 초과 export 분할, 완료 marker)

### 2.1 문서와 승인 상태

- **계약 문서:** `docs/testing/g10-export-split-cases.md`(미추적, 312줄).
  - 전체 LF SHA-256은 `9a0d1acb5598adcf…c3795186`이다(직접 계산).
  - 앞 31,572 bytes의 LF SHA-256은 `df3b9231…d53e`이다(직접 계산). 원문 승인본(`:238`)과 일치한다.
  - 머리 상태 문구(`:3`)는 "계약 승인 대기"다.
- **배정표(`assignments.md:526`):** APPROVED.
  - 원 계약 `df3b9231…d53e`를 C00이 승인했다(출력 bytes 기준 frame 분할, export.json v2, 원자 완료 marker, RF64 미지원).
  - "구현은 G-P04·G-P05·G-P09 push 뒤. G09 다음"이다.
  - 개정 요청(`9a0d1acb…5795`)도 C00이 승인했다. ① 삭제 권위의 독립 입장 거부와 is_live ② standalone export reader, 핸들 ACK, 완료 직전 권위·health CAS ③ 2,173행, mutation 29 ④ G-P15·G-P08·G-P09a/b 선행, 11파일 유지. 새 시험 6파일 60초 게이트는 유지한다.
- **build 쪽 G-P10 문서:** build 아래 g10 전용 폴더는 없다(`ls build | grep -i "g10|g-p10"` 0건). 유일한 G-P10 build 문서는 `build/g09a-prep/g10-export-intake.md`다(배정표 `:489` G10-INTAKE-PREP, INTAKE_READY, 494342a 정적 대조).

### 2.2 "G-P10 계약 11파일"의 정확한 목록 — `src/recoryn/cli.py`를 **포함**한다

`g10-export-split-cases.md:207-214`, 개정 `:308`, 배정표 `:526`, intake `:27-43` 모두 같은 목록이다.

| 구분 | 파일 | HEAD 존재 |
| --- | --- | --- |
| 신규 source 2 | `src/recoryn/app/export.py`, `src/recoryn/audio/wav.py` | 없음(`ls src/recoryn/app`, `src/recoryn/audio`) |
| 기존 source 2 | **`src/recoryn/cli.py`**, `src/recoryn/storage/library.py` | 있음 |
| 신규 시험 6 | `tests/unit/test_export_split.py`, `tests/unit/test_wav_writer.py`, `tests/property/test_export_split_case_space.py`, `tests/integration/test_export_split.py`, `tests/e2e/test_export_split.py`, `tests/ui/test_export_split_ui.py` | 없음(intake `:35-40`) |
| 문서 1 | `docs/testing/g10-export-split-cases.md` | 미추적 |

- `ui/main.py`는 읽기만 하고 기존 worker 호출을 재사용한다(`:216`).
- 기존 시험은 기본 쓰기 목록에서 제외한다. 실제 실패로 fixture 수정이 필요하면 먼저 요청한다(`:174`).

### 2.3 완료 marker

- **이름과 위치:** 출력 디렉터리 바로 아래의 `export.json`이다.
  - 현재: `cli.py:283` `(destination / "export.json").open("x")`, flush와 fsync(`:285-286`). 반환값 `complete: True`(`:287`).
  - 계획: `:107` "export.json을 게시한다". `:97`에 index 한도가 있다.
- **쓰는 시점(계획, `:107`):** 다음이 모두 끝난 **뒤에만** 게시한다.
  - 실제 WAV header patch, close, fsync
  - range·health sidecar
  - index 임시 파일 검증
- **게시 방식(계획, `:107`):** "임시 index를 flush/fsync한 뒤 **새 이름만 허용하는 원자 게시**를 사용한다. Windows에서 목적지 존재 시 실패하는 rename 등으로 기존 완료 파일을 교체하지 않는다." 현재(`cli.py:283`)는 최종 이름에 직접 쓴다. 차이는 intake `:75`가 지적했다.
- **실패 시(`:108`):** ENOSPC, short read, zero write, header patch, close, fsync, 취소, kill은 유효한 완료 marker를 남기지 않는다.
  - "부분 WAV·tmp·sidecar는 새 output 안에 미완료로 남을 수 있다. 다른 사용자 폴더를 정리하지 않으며 … 이어쓰기/자동 재개는 제공하지 않는다."
- **최종 cut(개정 `:263-267`):** export.json 원자 게시와 source authority, health, 유지보수 epoch 재확인을 한 짧은 commit 경계에 둔다. intent가 먼저면 새 export.json은 0이다. 게시가 먼저면 이후 삭제가 외부 export를 지우지 않는다(`:265`).
- **형식:** `schema_version` 2를 제안한다. v1 export는 다시 쓰지 않는다. 엄격한 v1 소비자는 v2를 거부할 수 있다(`:72`). G-P09 project backup 형식으로 자동으로 읽지 않는다(`:97`, `:9`).

### 2.4 분할 정책

- **출력 형식과 상한:** 출력 bytes 기준 frame 분할이다(`:18-40`). f32만 s16으로 파생 변환한다(`:20`).
  - 전체 파일 ≤ 0xFFFFFFFF 정책의 even payload+pad 예산은 4,294,967,250이고 Nmax=그 값//B다(intake `:78`).
- **엔진:** `app/export.py`에 단일 분할 엔진을 두고, `cli._export`는 호환 진입점으로 위임한다(`:46`). facade 제안은 `export_session(library, session_id, output, *, cancel=None)`이다(`:48`).
- **경계:** source gap과 크기 경계 중 먼저 만나는 쪽에서 나눈다. 빈 tail은 만들지 않는다. 동시 경계는 한 번만 나눈다. track·epoch는 합치지 않는다. 빈 FINALIZED는 `files=[]`다(`:50-56`).
- **파일명:** `track-0001-epoch-0001-part-000001.wav`이고 원래 ID는 index에 보존한다.
  - "같은 snapshot은 같은 순서/파일명을 만들고 새 출력 디렉터리에서만 exclusive 생성한다."
  - part 10,000개를 넘으면 `EXPORT_PART_LIMIT`다(`:58`).
  - 현재 파일명은 `{track}-{epoch}[-partNNNN].wav`이다(`cli.py:339-342`).
- **매핑 표현:** 64행까지는 inline이고 65행부터 `<stem>.ranges.jsonl` sidecar다(`:93-95`). index는 16 MiB·parts 10,000 한도다(`:97`).

### 2.5 export 대상 경로 규칙과 기존 파일 처리(G-P10)

- `:101` "기존 `_output_directory`의 root 밖/새 디렉터리·UNC/재분석 경로 거부를 유지한다. **덮어쓰기·자동 overwrite 재시도는 없다.**"
- named 거부 행:
  - T20 "기존 output 충돌"과 T24 "기존 index 충돌"은 안전 거부, 완료 미생성, 원본 불변이다(`:156`).
  - O4 "같은 새 output을 향한 두 export의 mkdir/publication"은 한 writer만 소유한다(`:152`).
- 입장 거부 사유는 닫힌 집합이다: `DELETE_PENDING`, `SESSION_LIVE`, `DELETION_HISTORY_UNAVAILABLE`, `DELETE_HISTORY_CONFLICT` 등. "일반 비FINALIZED 입력의 기존 오류 의미도 유지"한다(`:259`).
- UI는 기존 worker → `cli._export` 경로를 그대로 쓴다(`:110`, 현재 `ui/main.py:985-1001`, `:995`).
  - 대상 디렉터리 이름은 `"Recoryn-" + session_id[:12] + "-" + str(time.time_ns())`이다(`:992`).
  - 성공 문구에 절대 경로를 넣는다(`:1000`).
- **선행(`:8`, 개정 `:310`):** G-P04 → G-P05/05b → G-P15, G-P06 → G-P07 → G-P08, 이후 G-P09a → G-P09b push 뒤 C00 시작 신호다.
  - "G-P09b가 기존 비분할 export를 일반 reader registry에 먼저 연결하고, G-P10은 이를 확장하므로 G09→G10의 순서를 뒤집지 않는다."
- **새 시험 시간 게이트:** 신규 6파일 합계가 60초를 넘으면 축약 전에 보고한다(`:229`, `:312`). G06의 120초 특례는 적용하지 않는다(`:312`).

---

## 3. G-P09(backup/import 경로 정책)

### 3.1 문서와 승인

- **계약 문서:** `docs/testing/g09-migration-backup-cases.md`(추적됨). 머리 상태 문구(`:3`)는 "계약 승인 대기"다.
- **배정표(`assignments.md:525`):** APPROVED.
  - 원 계약 `46e9cc60…9412`(조건: 두 push로 분할), 개정 `e961d3c1…1d1b`.
  - ⑤ 32파일을 G-P09a 23과 G-P09b 15(공유 6)로, 분모 799/3,013으로 나눈다.
- **이후 범위 재편:** G09a는 a26/902행으로 재정의됐다(`g09:454-460`, intake `:124` "오래된 a23/799 … 만을 최신 인수 조건으로 사용하면 안 된다").
- **cli.py 소유:** G-P09b source 8에 **`src/recoryn/cli.py`가 들어 있다**(`g09:388`). 미추적 `docs/reviews/g09a-readiness-review.md:63`도 같다. a26 목록(`g09:462-487`)에는 cli.py가 없다.
- **진행 상태:**
  - `src/recoryn/maintenance/`는 없다(`ls` 실패). `src/recoryn/app/maintenance.py`도 없다. `src/recoryn/schema.py`만 있다.
  - next-wave-survey `:265`: "G09a 실제 프레임 / G09b backup·restore·import … 매우 큼 … G-P10, G-P14, GS-P07~P09의 선행"이다.

### 3.2 backup 대상 경로 규칙(`g09:94`)

- "기본은 root 밖의 **사용자 지정 로컬 새 디렉터리**다."
- 거부 대상: "원본/대상 포함 관계, 기존 디렉터리 덮어쓰기, 재분석 경로·hardlink·UNC·네트워크/동기화 저장 위치".
- 게시: "같은 볼륨의 고유 staging에 쓴 뒤 검증된 새 이름으로 게시한다. 실패한 staging은 미완료로 남고 완료 marker 없이 정상 backup 목록에 넣지 않는다. 기존 사용자 경로를 재귀 삭제하지 않는다."
- 완료 marker는 `<bundle>/backup.json`("마지막 완료 marker, 형식1", `:97`)이다. 한도는 backup.json 64 KiB, inventory 행 4 KiB, 파일 100,000이다(`:107`).
- 동일성 판정 순서: "경로/동일성 확인은 로컬 경로 방어 뒤에 수행하며 UNC/재분석 경로를 먼저 resolve하지 않는다"(`:71`).

### 3.3 restore/import 규칙

- `:130`: **새 로컬 root**에만 실행한다. "기존 라이브러리 덮어쓰기/기존 session으로 merge/ID 충돌을 덮어쓰기 하는 동작은 제공하지 않는다."
- `:132`: 일반 생성자 전에 TEMP·staging에서 manifest 형식, 크기, 상대 경로, 중복·대소문자 충돌, reparse·hardlink, hash, schema를 검증한다.
- `:120`: 기존 WAV/export.json은 `UNSUPPORTED_IMPORT_FORMAT`으로 구별한다.
- `:159`: 최종 publish는 marker를 마지막에 기록한다. 결과는 READY_LOCAL, READ_ONLY_QUARANTINE, RECONCILIATION_REQUIRED로 나눈다.
- **named 경로 경계 P01~32(`:220`):** 절대 경로, drive-relative, UNC, device 경로, `..`, ADS, symlink, reparse, hardlink, 대소문자 중복, Windows trailing dot·space 충돌, 기존 WAV/export.json 형식, 크기 한도 등. "거부 후 source·현재 권위 자료는 불변이다."
- **CLI(`:164-167`):** 쓰기 명령은 dry-plan 뒤 `--yes` 또는 대화형 확인이 필요하다. "기존 root 덮어쓰기/force-unlock … 플래그는 없다." exit 코드는 0 완료, 2 보류, 1 입력·검증 실패다. 폐쇄 코드는 15개다. "실제 예외 본문·SQL·키·전체 경로를 라벨/로그에 넣지 않는다."
- **유지보수 진입(`:70`):** "새 capture/AI/**내보내기**/삭제 입장을 막고, 실제 … owned reader … 종료 ACK"를 확인한다.
- **export reader(`:356`):** "G-P09a의 Library/maintenance core는 일반 owned-reader 등록·입장 gate를 제공하고, G-P09b는 기존 cli._export도 이 reader 수명에 연결한다 … 이후 G-P10은 같은 registry/receipt를 재사용하고 별도의 독립 reader 집합을 만들지 않는다."

### 3.4 공통 경로 검증 모듈이 있거나 계획됐는가

- **있다:** 1.5의 다섯 곳(storage/_safe.py, security/_core.py, models/_artifact_io.py, app/device_policy.py, cli.py). 이 가운데 "사용자 지정 export 대상" 전용 공통 모듈은 **없다**.
- **계획:** G09 32파일(`g09:284-291`)과 a26(`:462-487`)에 경로 전용 모듈이 없다. G-P10은 기존 `_output_directory`를 "유지"한다(`g10:101`). 문서 전체에서 `_output_directory`를 언급한 곳은 `g10:101` 하나다(grep).
- **G-P14b 진단 export(미추적 `docs/testing/g14-retention-diagnostics-cases.md:151`, 배정표 `:536` APPROVED):** 자체 규칙을 적는다. 이것이 네 번째 export 대상 정책이다.
  - 받는 것: "검증한 **새 로컬 파일**만".
  - 거부: "UNC/network mapping·reparse/하드링크·기존 파일·library 내부·모델/미디어/backup 경로".
  - 게시: "같은 디렉터리의 소유 TEMP에 완성→zip … 검증→**원자 no-replace 게시** … 배타적 게시를 지원하지 못하면 안전 실패 … os.replace로 덮는 fallback … 없다. 실패/취소는 소유 TEMP만 정리".
  - G-P14b 20파일에도 **`src/recoryn/cli.py`가 있다**(`g14:309`). `g14:9`는 공유 cli.py를 "G-P04·G-P05·G-P08·G-P09a/b·G-P10 push 뒤 C00 신호"로 수정한다고 적는다.
- **s3 계획의 지시:** "공통 경로 정책을 복제하지 않는다"(`s3:27`). "공통 경로 검증 모듈 변경은 필요성을 확인한 뒤 승인받는다"(`s3:60`).

---

## 4. G-P12c

- **배정표(`assignments.md:532`):** 담당 "미정", 검토 "하위 에이전트(C00 배정)", 상태 PLANNED.
  - 내용: G-P12b 검토 G12R-11(S3). 선택 쓰기 commit 뒤 완료 콜백 전에 삭제 의도가 생기면 `done → _refresh_candidates()`가 StateConflict를 Qt slot 밖으로 내고 `focus.restore`를 건너뛴다. 같은 경로가 `_version_changed`와 poll `load`에도 있다.
  - "GS-P09(content·Job provenance)와 같은 파일이라 순서 조정."
- **원 지적:** `docs/reviews/g12-basis-a11y-review.md:357-359`(경로 a·b), `:365`(G12R-11 S3 OPEN). 잘못된 쓰기는 0이고 앱은 계속 돈다(`:367`).
- **현재 상태:** `build/orchestrator-current.json:415-418` "p8 resumed 2026-12-23T00:33:23Z".
  - p8(rcy-claude-p8) 산출은 `build/g-p12c/`에 있다.
  - `report.md:1` "REPRODUCED · DRAFT_READY". main `4d7b297`과 U2 R16 tree에서 결정적으로 재현했다(`:3-4`).
  - `scope-draft.md:3` "범위 초안(DRAFT) … 제품·시험 코드 변경은 0".
  - `checkpoint.md:3-10` 갱신 4: 미검증 2건을 보강하는 중이다. "report.md와 scope-draft.md를 보강한다(hash가 바뀐다)". 현재 파일 hash는 report `b517c949…`, scope `68bcdfeb…`로 **보강 전 판**이다(직접 계산).
- **수정 예정(scope-draft `:136-143`, 정확 4):**
  - `src/recoryn/ui/content.py`
  - `tests/ui/test_content_deletion_slots_ui.py`(신규)
  - `docs/testing/g12-basis-a11y-cases.md`
  - `docs/reviews/g12-basis-a11y-review.md`
- **content.py 안 수정 대상 함수(`scope-draft:17-23`, `:41-56`):** 경계 helper 1개를 추가한다(private).
  - A `select_candidate` → `done`(`:587-604`)의 `_refresh_candidates()`, focus.restore를 `finally`로
  - B `_version_changed`(`:674-676`)
  - C `load`(`:288-342`)의 read-before-assign(OBS-3, `:311`)
  - D `select_version`(`:678-687`)
  - E `_edited` → `saved`(`:700-712`)
  - 줄 번호는 4d7b297 기준이다. content.py blob은 ddbb909와 같다.
- **export와의 관계:** `scope-draft:26` "worker thread 쪽: 612, 685, 721, 957 lambda와 write는 operation의 failure 경로를 탄다. 범위 밖이다." `report.md` §2도 같다.
  - [추론] G-P12c는 `export()`(`:941-961`)를 고치지 않는다. 다만 같은 파일이라 공개 순서는 직렬이다. G-P12c 뒤에는 줄 번호가 바뀐다.
- **root 결정 대기:** Q1~Q6(`scope-draft:125-134`). Q6 "content.py를 쓰는 GS-P03·GS-P09와 직렬로 한다 … 공개는 U2 뒤다."
- **U2 관계:** `ui/content.py`는 U2 23파일에 없다(`scope-draft:73`). `git diff main task/g04-f3-hold-u2 -- src/recoryn/cli.py src/recoryn/ui/content.py src/recoryn/storage/_safe.py`도 0이다(직접 확인).

---

## 5. 배정표·순서·역할 기록

- **배정표에 GS-P03 행은 없다.** `grep -n "GS-P03\|GS03" docs/collaboration/assignments.md`로 찾은 것은 0건이다. GS 계획 행 `:543`이 P01~P10 → GS-P01~GS-P10 정식 ID만 기록한다.
  - 배정표는 U2 소유이므로 새 행은 U2 공개 뒤에 쓴다(`build/d06-onboarding/next-wave-survey.md:30`).
- **현재 배정 기록:**
  - `build/d06-onboarding/assign-r20-sent.jsonl` 1행(2026-12-23T00:57:10Z, pane w5:pB, `GS-P03-CONTRACT-DRAFT`)이 있다. 작성자는 rcy-claude-pb다.
  - 산출은 `build/gs-p03-contract/`(contract-draft.md, cases-draft.md, report.md, 첫 줄 DRAFT_READY)다.
  - 결정 항목은 `GD-P03-NN` 형식이고, case-space 형식(입력 분할·분모·유일 ID·독립 oracle·변이)을 쓴다.
  - 선행: "ui/content.py는 G-P12c(p8 진단 중)와 직렬이고, cli.py는 G-P10 계약 11파일과 겹칩니다."
  - `build/orchestrator-current.json:428-430`: "pB contract draft assigned 2026-12-23T00:57:11Z".
- **next-wave-survey §3 8번(`:202-213`):**
  - 목표(`:204`): G01BR-15와 GF-18 잔여. 기존 파일 정책은 계약에서 정한다(§6-4). G-P10 완료 marker·분할과 G-P09 backup 경로 정책을 대조해 exporter를 이중으로 만들지 않는다.
  - 수정 파일(`:206-211`): app 안전 export 모듈(신규 가능), ui/content.py, cli.py, tests/ui dialog 경로 시험, tests/e2e CLI·export 시험, 경우의 수 문서.
    - "`cli.py`는 G-P10 계약 11파일과 겹친다. G10 착수 전에 공개하거나 계약을 조정한다."
  - 선행(`:212`): G-P12c 뒤(ui/content.py). 계약 초안은 지금 쓸 수 있다.
  - 역할(`:213`): "p9 경로 계약 → p8 검토 → pA → pB".
  - 순위표(`:52`): 8위, 지금 착수(경로 계약), 규모 M.
  - 공유 파일 직렬(`:33-36`): `ui/content.py`는 G-P12c, GS-P03, 장래 GS-P09가 쓴다. `ui/main.py`는 PRIV-QTIMER, GS-P01, G-P16b가 쓴다.
- **H02 이후 큐(`docs/collaboration/orchestrator-handoff-h02.md:47,49`):**
  - 저장소 큐: "… G-P09a → G-P17b → GS-P01 → GS-P11b → G-P09b → GS-P11c → G-P10 → G-P14".
  - S3 후속: "G-P08b, G-P12c, G-P13b, GS-P06b, G-P16b, GS-P03, GS-P08, 마지막 GS-P10".

---

## 6. 사례 문서 형식 규칙(`docs/testing/case-space.md`)

| 필수 요소 | 원문 |
| --- | --- |
| 입력 분할 | `:7` 인자별 동치류와 경계를 나누고 유한 대표 집합 D1…Dn을 둔다. `:9-15` 숫자·크기(min/max±1, 0, overflow), 타입(bool과 int 구분, None, NaN/±Inf), 상태·버전, identity·권한, 산출물·부분 성공 |
| 분모 | `:7` \|Ω\|=∏\|Di\|, 제약 후 \|F\|. 생성기와 별도로 분모를 산출해 누락과 중복을 대조한다. **거부해야 하는 입력을 F에서 빼지 않는다.** 제외에는 구체 근거와 독립 검토가 필요하다. t-wise를 쓰면 관측/전체 feasible tuple을 기록한다(`:23`) |
| 결정·경쟁 | `:21` 고위험 유한 결정은 전수, 다중 실패와 진단 우선순위. `:29` 상태열은 깊이 L까지. `:31` happens-before DAG와 linear extension을 Event/barrier로 강제한다(긴 sleep 금지). `:33` 취소↔게시, 삭제↔reader ACK의 양순서. timeout 직전·동일·직후. fixture 상태 파일도 원자 게시 |
| 유일 ID | `:39` "유일 case ID". `:52` "분모 산식·유일 case ID" |
| 독립 oracle | `:7` 요구·위험과 독립 oracle을 먼저 정한다. `:17` 구현 전이표를 import해 기대값으로 쓰지 않는다. `:43` 실제 임시 저장소·소유 subprocess·ENOSPC/short write/crash 뒤 독립 checksum. `:54` 검토자가 oracle의 구현 종속을 확인한다 |
| 변이 | `:44`, `:48` 임시 소스 사본에서 명명한 결함을 한 번에 하나씩 적용한다. 목표 assertion FAIL만 검출이다. import·수집·권한·timeout은 검출로 세지 않는다. survived/invalid/equivalent를 독립 검토한다 |
| 기존 시험 대응 | `:46` 기존 node ID를 연결하고, 같은 계산식을 복사한 시험으로 개수를 늘리지 않는다 |
| 제출 항목 | `:52` 요구/위험, 인자·동치류·경계, 제약·제외 사유, 분모 산식·유일 ID, 기존 시험 대응, 추가 node와 계층, 독립 oracle, 실제 관측 수/누락·중복·불가, seed/bound/오차, mutation 결과와 한계. 정의·예시·생성 개수·실제 실행을 구별한다 |
| **시간 예산** | **case-space.md에는 시간 예산 규칙이 없다**(`grep "시간 예산\|60초"` 0건, quality-system·workflow·push-units도 0건). 관례는 각 계약에 있다. `g10:229`·`:312`(신규 6파일 60초 초과 시 축약 전 측정값·원인·행 보존 최적화안 보고, 120초 특례 미적용), `g09:306`, `assignments.md:526`("새 시험 6파일 60초 게이트 유지") |

---

## GS-P03 계약에 대한 함의

### A. 중복 exporter 회피

1. **오디오 export 엔진을 GS-P03에서 새로 만들지 않는다.** 오디오 분할 엔진과 facade는 G-P10의 `app/export.py`(`export_session`)와 `audio/wav.py`다(`g10:46-48`). reader 수명은 G-P09a registry와 G-P09b 연결이다(`g09:356`).
   - [추론] s3 계획 P03의 "app의 안전 export 대상/명령 모듈"은 이름과 파일이 `app/export.py`와 부딪칠 수 있다. GS-P03 모듈은 "대상 경로 검증 + 단일 파일 no-replace 게시" 범위로 좁히고, G-P10·G-P09b·G-P14b가 재사용할 수 있게 하는 편이 계획 문구("공통 경로 정책을 복제하지 않는다", `s3:27`)와 맞는다.
2. **현재 오디오 대상 검사(`cli._output_directory`)는 G-P10이 "유지"하기로 한 것이다(`g10:101`).**
   - [추론] GS-P03이 이를 공통 모듈로 옮기거나 의미를 바꾸면(예: 드라이브 종류 검사 추가), 승인된 G-P10 문서의 전제와 줄 근거가 달라진다. 그러면 C00이 G-P10 착수 때 다시 고정해야 한다.
3. **전사 export는 "단일 새 파일" 대상이다.** G-P10의 marker는 "새 디렉터리 + 마지막 export.json"이라 그대로 옮기기 어렵다.
   - [추론] 가장 가까운 선례는 G-P14b 진단 zip의 "같은 디렉터리 소유 TEMP → 검증 → 원자 no-replace 게시, os.replace fallback 없음"(`g14:151`)과 G-P10의 "새 이름만 허용하는 원자 게시"(`g10:107`)다.
   - 기존 `_safe.atomic_json`은 **`os.replace`로 덮어쓰므로**(`_safe.py:207`) no-replace 게시에 그대로 쓸 수 없다.
4. **재사용 후보 부품:** `_safe.check_path`, `_safe.open_file`의 O_EXCL와 identity 재확인, `_safe.write_all`의 short write 처리(`_safe.py:114-184`), `_artifact_io.local_path`의 드라이브 종류와 ADS 검사(`:213-230`).
   - [추론] `storage/_safe.py`는 storage 소유 공용 파일이라(`product-contracts.md:14`) 수정하면 공용 계약 변경이 된다. 호출만 하면 범위 변경이 없다.
5. **CLI 오류 코드 설계가 겹친다.**
   - G-P10은 export의 닫힌 거부 사유를 정한다(`g10:259`, `EXPORT_PART_LIMIT` `:58`). G-P09b는 유지보수 계열 폐쇄 코드와 exit 0/1/2를 정한다(`g09:166-167`).
   - [추론] GS-P03이 export 오류 payload에 `code`를 새로 붙이면 G-P10의 코드 집합과 이름·우선순위를 맞춰야 한다. 그러지 않으면 G-P10이 GS-P03 시험을 깨거나 반대로 GS-P03이 G-P10 시험을 깬다.

### B. 선행·직렬 관계

| 공유 파일 | 다른 단위 | 사실 | 함의 |
| --- | --- | --- | --- |
| `src/recoryn/ui/content.py` | G-P12c(p8 진단·범위 초안, 결정 대기), 장래 GS-P09 | survey `:36`, `:212`, scope-draft Q6 `:134` | G-P12c가 먼저다. G-P12c는 `export()`를 건드리지 않지만(`scope-draft:26`) 줄이 바뀌므로 GS-P03은 G-P12c 공개 뒤 BASE에서 다시 고정한다 |
| `src/recoryn/cli.py` | **G-P09b**(`g09:388`), **G-P10**(`g10:212`), **G-P14b**(`g14:309`) | G-P10은 G-P09b 뒤(`assignments.md:526`, `g10:310`). G-P14는 G-P10 뒤(`g14:9`, `assignments.md:536`). G09a는 진행 중이고 maintenance 모듈이 없다 | survey `:211`은 G-P10만 적었다. 실제로는 세 단위와 겹친다. [추론] GS-P03을 G-P09b 전에 공개하면 세 단위 모두 GS-P03 위에서 재기준해야 한다. 늦추면 GS-P03이 G-P10 뒤로 밀린다(h02 `:47` 큐 기준 매우 뒤). C00의 순서 결정이 필요하다 |
| `src/recoryn/ui/main.py` | GS-P01, PRIV-QTIMER, G-P16b, G-P09b, G-P14b, GS-P10 | survey `:35`, `g09:388`, `g14:308`. GS-P01-OBS1-FIX 공개 후보 `6a69f8c`가 main.py를 바꾸지만 export 줄은 아니다(hunk `@@ -457`, `@@ -482`) | s3 P03 파일 경계에는 main.py가 없다. 오디오 UI export(`main.py:985-1001`)는 이미 `cli._export` → `_output_directory`를 거친다. GUI 기본 root(`main.py:1508-1512`)를 고치려면 main.py가 범위에 들어온다(결정 후보) |
| `src/recoryn/ui/tasks.py` 또는 `jobs/failures.py` | 다수 | 전사 export 실패 코드는 SAFE_CODES(`tasks.py:20-60`)나 CODE_GROUPS에 없으면 `OPERATION_FAILED_MEDIA_PRESERVED`가 된다(`tasks.py:82-83`) | [추론] 닫힌 실패 사유를 사용자에게 보이려면 이 파일들을 바꾸거나, export action이 예외 대신 결과 값을 돌려주는 설계가 필요하다(범위 결정) |
| 기존 시험 | G-P10은 기존 시험을 쓰기 목록에서 제외한다(`g10:174`) | | [추론] GS-P03이 새 e2e에서 v1 파일명(`{track}-{epoch}.wav`)이나 `schema_version==1`을 단언하면, G-P10(11파일, 그 시험 미포함)이 그것을 깬다. 반복 export oracle은 track_id·epoch_id·frame 내용·매핑 의미로 정하고 파일명과 schema version에 기대지 않는 편이 s3 `:49`("G-P10 … 같은 oracle를 승계")와 맞는다 |
| U2 | U2 23파일 | U2 branch 대비 cli.py·content.py·_safe.py diff 0 | 직접 파일 충돌은 없다. 공개는 U2 뒤가 기본 권고다(survey `:31`) |

### C. 결정 필요 항목 후보(GD-P03-NN 초안용, 권고는 쓰지 않음)

1. **기존 파일 정책**(s3 `:88`): 기본 거부와 명시적 원자 교체 중 무엇인가.
   - 형제 정책은 모두 거부다: CLI 오디오 `exist_ok=False`, G-P10 T20/T24 "덮어쓰기 없음", G-P09 backup "기존 디렉터리 덮어쓰기 거부", G-P14b "기존 파일 거부, os.replace fallback 없음".
   - [추론] 기본 거부를 고르면 Qt 저장 대화상자의 덮어쓰기 확인과 실제 동작이 어긋나는 문제(G01BR-15 후반)를 따로 풀어야 한다.
2. **모듈 위치와 이름:** 신규 app 모듈인가, G-P10 `app/export.py` 선점인가, `storage/_safe.py` 확장(공용 계약 변경)인가. G-P10·G-P09b·G-P14b가 재사용할 범위도 함께 정한다.
3. **허용 대상:**
   - 로컬 드라이브 종류(`{2,3,6}` 허용 대 `(0,1,4)` 거부)
   - 매핑된 네트워크 드라이브
   - 동기화 폴더(판별 코드 없음, GF-14 미착수)
   - ADS `:`, 장치·`\\?\` 경로, trailing dot·space, 예약 장치 이름
   - 대소문자 충돌
   - G09 P01~P32(`g09:220`)를 입력 분할로 재사용할지
4. **라이브러리 내부 판정:** 비교할 root(`store.library.root`, `content/store.py:281`, `storage/library.py:233`). 모델·미디어·backup 경로도 거부할지(G-P14b는 거부, `g14:151`).
5. **실패 원자성:** 같은 디렉터리 임시 이름 규칙, fsync, no-replace 게시 수단(Windows rename의 목적지 존재 실패 의미), 실패 때 정리 범위(자기 임시 파일만), cleanup 실패 표시. 전원 장애 내구성을 주장하지 않는다.
6. **검사와 생성 사이 경쟁(TOCTOU):** 생성 뒤 링크와 identity를 다시 확인할지. `_safe.open_file`(`:155-170`)은 다시 확인하고, `cli._output_directory`(`:208`)는 하지 않는다.
7. **최종 게시 직전 삭제 권위:** 전사 내용을 읽은 뒤 쓰기 전에 생긴 삭제 의도를 거부할지. 오디오는 G-P10 `:265`에서 거부한다.
8. **실패 표시:**
   - 닫힌 코드 집합(예: 대상 존재, 경로 불안전, 라이브러리 내부, 비로컬)을 둘지
   - 전사 패널 `status`에 표시할지, 지금처럼 `job_status` "AI 작업 중단: …"(`ai_bridge.py:432`)로 둘지
   - `ui/tasks.py` SAFE_CODES를 범위에 넣을지
9. **CLI 일반 오류:**
   - export 등 `code` 없는 분기(`cli.py:464-474`)에 닫힌 code를 붙일지
   - canary 범위에 stderr와 tuple 밖 예외 traceback을 넣을지
   - G-P10·G-P09b 코드와 어떻게 정합할지
10. **default root:** CLI(`cli.py:21-23`)만 시험할지, GUI(`ui/main.py:1508-1512`)와의 불일치(LOCALAPPDATA 없음 또는 빈 값)도 계약 범위로 고칠지(main.py가 범위에 들어온다).
11. **반복 export oracle:** 오디오는 서로 다른 새 대상으로 내보낸다. 무엇을 비교할지(WAV PCM bytes, frame, track·epoch, `source_ranges`, `gap_before`), 그리고 파일명과 schema version에 기대지 않는지. 전사는 같은 revision을 두 파일로 내보낸 bytes가 같은지(utf-8, `newline="\n"`, `content.py:958`).
12. **형식 선택:** 대화상자 필터 `chosen`을 무시하고 확장자로 형식을 정하는 현재 동작(`content.py:953`)을 유지할지, 확장자가 없을 때 처리를 어떻게 할지.
13. **유지보수 gate:** 전사 export도 G-P09 유지보수 "내보내기 입장 차단"(`g09:70`)의 대상인지. 대상이면 G-P09a/b registry와 연결할지, G-P09b에 넘길지.
14. **시간 예산:** 신규 시험 합계 60초 게이트를 그대로 쓸지(관례 `g10:229`, `assignments.md:526`).

---

## 서로 모순되거나 stale한 기록

1. **s3 계획의 file:line이 stale하다(`b925520` 기준, `s3:7`).**
   - `ui/content.py:375/386/392` → HEAD `:944/:952/:958`
   - `cli.py:420` 안전 오류 payload → HEAD `:464-474`
   - `tests/integration/test_unfinished_recovery.py:899` K5/K6/K8 → HEAD `:1081-1084`
   - G01BR-15 원문의 `content.py:352-372`와 `cli.py:96-113`, G01BR-14의 `main.py:430`(→ HEAD `:995`), G1A-113의 `cli.py:302-308`은 더 오래된 기준이다.
2. **G01BR-15의 "CLI 오디오 내보내기는 이를 검사한다"는 부분적으로만 맞다.** `_output_directory`(`cli.py:192-209`)에는 드라이브 종류와 ADS 검사, 생성 뒤 재확인이 없다. UNC·링크 거부 분기를 부르는 시험도 0건이다(1.5).
3. **기본 root가 두 진입점에서 다르다.** CLI는 `cli.py:21-23`, GUI 직접 진입은 `ui/main.py:1508-1512`와 `pyproject.toml:41`이다. G1A-50(`g01-gap-recording.md:129`)과 s3 `:48`은 CLI만 본다.
4. **G-P10 개정 hash 표기가 맞지 않는다.** 배정표 `:526`은 "9a0d1acb…5795"이고, 실제 전체 LF hash는 `…c3795186`이다(직접 계산, intake `:21`도 지적).
5. **계약 머리 상태 문구가 배정표와 다르다.** g10 `:3`, g09 `:3`, g14 `:3`은 "승인 대기"이고 배정표 `:526`, `:525`, `:536`은 APPROVED다. intake `:11`은 "최신 승인 상태는 배정표로 판단"한다고 적었다.
6. **G09 분할 수치가 여러 층으로 남아 있다.** 배정표 `:525`는 a23/b15, 799/3,013이다. g09 `:454-460`은 a26/902다. g10 `:242`는 "G09 … 3,812·a/b799/3,013 … C00 결정 대기 제안"이다(배정표 `:525`는 이미 승인). intake `:124`가 경고한다.
7. **g10의 UI export 근거 줄이 바뀌었다.** `:255`(`6072ef1` `ui/main.py:741~757`), intake `:76`(`494342a` `:982-998`) → HEAD `:985-1001`.
8. **next-wave-survey §3-8이 실제와 다르다.**
   - 역할 "p9 경로 계약 → p8 검토 → pA → pB"(`:213`)와 실제 배정 r20(작성자 pB, `assign-r20-sent.jsonl`)이 다르다.
   - cli.py 겹침을 G-P10만 적었다(`:211`). G-P09b(`g09:388`)와 G-P14b(`g14:309`)가 빠졌다.
9. **G-P12c 기록이 맞지 않는다.** 배정표 `:532`는 담당 "미정"인데, 실제로는 p8이 진단·범위 초안 중이다(`orchestrator-current.json:415-418`, `build/g-p12c/`). 배정표가 U2 소유라 갱신되지 않은 것으로 보인다(survey `:30`).
10. **G-P12c 범위 초안은 보강 예정 판이다.** `checkpoint.md:3-10`에 따르면 report와 scope는 hash가 바뀔 예정이다. 지금 파일(`b517c949…`, `68bcdfeb…`)을 최종 범위로 인용하면 stale해질 수 있다.
11. **기존 시험의 근거 범위.** `test_app_service.py:214-260`은 같은 경로 재실행 거부와 root 내부 거부만 본다. "반복 export 동일성"의 근거로 쓰면 과대 해석이다(GF-18/G1A-93 원문 `:174`도 같은 지적).

---

## 확인하지 못한 것

- Qt `QFileDialog.getSaveFileName`이 Windows 네이티브 대화상자에서 기본으로 덮어쓰기를 확인하는지, 상대 기본 이름 "transcript.srt"가 어느 디렉터리로 풀리는지는 실행하지 않았다(G01BR-15의 서술만 있다).
- Windows의 rename 계열 no-replace 게시가 FAT·exFAT·이동식·네트워크 볼륨에서 같은 의미를 갖는지 확인하지 않았다.
- GUI 기본 root에서 `LOCALAPPDATA=""`가 cwd 상대 `Recoryn`이 된다는 점은 코드 읽기에 근거한 [추론]이다. 실행하지 않았다.
- CLI tuple 밖 예외의 stderr traceback 발생 여부, 그 안의 경로 노출 여부는 [추론]이다. 재현하지 않았다.
- G-P09a/b, G-P10의 최종 공개 API 이름(`export_reader`, `export_session`, owned-reader registry)과 공개 시점. 계획 이름일 뿐 구현이 없다(intake `:43`, `:117`).
- G-P12c의 최종 범위(root 결정 Q1~Q6과 보강 판)와 공개 시점.
- G-P14 승인 개정본 전체. `g14:9`, `:151`, `:300-312` 부근만 읽었다. G-P14b의 진단 export 경로 규칙이 개정에서 바뀌었는지는 확인하지 않았다.
- U2 외 다른 진행 브랜치(예: `task/g09a-d28-g1u-gate-r5`)가 cli.py, content.py, _safe.py를 바꾸는지. U2 branch만 diff했다.
- 배정표의 G-P09a/b, G-P10 행 이후 갱신 사항 가운데 G09a 세부 행(약 290개)은 전수로 읽지 않았다. G-P09b 착수 여부는 maintenance 모듈 부재와 survey `:265`로만 판단했다.
- 시험, 변이, 시간 측정은 모두 실행하지 않았다. 위 시험 관련 사실은 소스를 정적으로 읽고 grep한 결과다.
