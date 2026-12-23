# GS-P03 안전한 전사 export와 CLI 출력 회귀 — 계약 r4

상태: **계약 초안 r4(DRAFT)**. 제품·시험 코드 변경은 0이다.

- **작성자:**
  - r1: rcy-claude-pb(w5:pB, root 배정 r20)
  - r2: rcy-claude-p9(w5:p9, root 배정 r29)
  - r3: rcy-claude-p9(w5:p9, root 대기 입력 "G11b 다음")
  - r4: rcy-claude-p9(w5:p9, root 배정 r40)
  - 모두 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- **입력:**
  - r1 `../contract-draft.md`(`caa480f9…`), `../cases-draft.md`(`6655b17c…`), `../report.md`(`4a77698d…`)
  - root 판정 `../decisions-r1.json`(GS-P03-DECISIONS-R1)
  - root 독립 평가 `../root-eval/eval.md`(`89439833…`, AGREE 11 / DISAGREE 1 / factual 6, CONDITIONAL)
  - r2 `../r2/contract.md`(`cfac5ef9…`), root 비작성자 검토 `../r2-review-root/report.md`(`9ae9c543…`, S2 6 / S3 10)
  - root 판정 `../decisions-r2.json`(GS-P03-DECISIONS-R2), `../decisions-r3.json`(GS-P03-DECISIONS-R3)
  - r3 `../r3/contract.md`(`9dc46af5…`), root 비작성자 재검토 `../r3-review-root/report.md`(`43bcd764…`, S2 1 / S3 5)
  - root 판정 `../decisions-r4.json`(GS-P03-DECISIONS-R4)
- **경우의 수:** [cases.md](cases.md)에 있다.
- **r3 대비 바뀐 점과 그 근거:** [response.md](response.md)에 항목별로 있다. 그 전 판 대비는 `../r3/response.md`·`../r2/response.md`다.

**기준.** 행 번호는 main `ddbb909` 기준이다. r3 작성 중(2026-12-23 12:23 KST) main이 `9b7ad0a`로 fast-forward됐다(`2b8275a` OBS1-FIX, `9b7ad0a` G1U). 바뀐 11파일 가운데 이 계약 인용에 걸리는 것은 `ui/main.py`뿐이고, 인용한 함수는 모두 +26행 밀렸다(`export_selected` `:985`→`:1011`, `run` `:1508`→`:1534`). `ai_bridge.py`·`content.py`·`content/store.py`·`cli.py`·`storage/`는 bytes가 같다. g09 문서의 인용 행(`:356`·`:388`)은 그대로다. 구현 계약에서 그때의 HEAD로 다시 고정한다. s3 계획과 원 지적의 행 번호는 옛 기준이다.

| 옛 기준 | ddbb909 |
| --- | --- |
| `content.py:375/386/392` | `:944/952/958` |
| `cli.py:420` | `:464-474` |

**단위 분할(root 판정 GD-P03-11).** 이 계약은 세 단위로 나눈다. 단위마다 절이 따로 있다.

| 단위 | 유형(`push-units.md:9-14`) | 내용 | 선행 |
| --- | --- | --- | --- |
| **GS-P03a** | 기능·오류 수정 | 안전한 전사 export(신규 `app/export_target.py`, `ui/content.py`의 `export()`) | G-P12c 공개 뒤. **보안 검토 필수** |
| **GS-P03b** | 시험 보강(시험만) | CLI 기본 root, CLI 잡히는 예외의 출력, 오디오 반복 export | **G-P09b 착수 전**(그래서 G-P10 전도 만족) |
| **GS-P03c** | 기능·오류 수정 | `cli.main` 최상위 catch-all과 집합 밖 예외 행 | **b 다음, 별도 단위로 G-P09b 착수 전에 공개**(decisions-r3). G-P09b의 승인된 15파일은 바꾸지 않는다 |

순서(root 판정 decisions-r2·r3): **b → c → G-P09b**. a는 G-P12c 공개 뒤·GS-P09 전이다(확정).

## 0. 근거와 요구

| 출처 | 요구 | 단위 |
| --- | --- | --- |
| `docs/implementation/s3-bundle-plan.md:27` G01BR-15 | **보안 검토 필수.** 사용자 선택 경로의 공통 검증이 없다. dialog의 덮어쓰기 확인 뒤 실제 `x` 모드가 실패한다. 경로·재분석·라이브러리 내부·기존 파일·실패 원자성 시험이 필요하다 | a |
| `s3-bundle-plan.md:22`·`:48` GF-18 잔여 | 기본 root 분기, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체(일반 오류·삭제·확정/복구 분기). 같은 행의 "독립 golden bytes"는 P08 배분(`s3-bundle-plan.md:65`)이라 이 계약 범위 밖이다 | b, c |
| `s3-bundle-plan.md:60` §4 P03 | app의 안전 export 대상·명령 모듈, `ui/content.py`·`cli.py` 연결, `tests/ui`의 실제 dialog 경로 시험, `tests/e2e`의 CLI·export 시험. 공통 경로 검증 모듈 변경은 필요성을 확인한 뒤 승인받는다. G-P12 뒤에 하고, G-P09 경로 정책·G-P10 완료 marker와 대조해 exporter를 중복으로 만들지 않는다 | a, b, c |
| `s3-bundle-plan.md:79` §5 | P03은 export 경로만 맡는다. 같은 API를 이중으로 추가하지 않는다 | a |
| `s3-bundle-plan.md:88` §6-4 | 기존 파일 정책은 계약 단계에서 승인한다 → root 판정 GD-P03-01 A | a |
| `build/d06-onboarding/next-wave-survey.md:202-214` §3-8 | 선행 G-P12c. `cli.py`는 G-P10과 겹친다(G10 착수 전에 공개하거나 계약을 조정) | b, c |

## 1. 현재 사실(ddbb909, r2에서 원문 재확인)

### 1.1 전사 GUI export(`src/recoryn/ui/content.py:941-961`)

- **경로 검증 없음.** `QFileDialog.getSaveFileName`(`:944-949`, 기본 이름 고정 `"transcript.srt"` `:947`)의 결과를 `Path`로 만든다(`:952`). 그다음 **검증 없이** `path.open("x", encoding="utf-8", newline="\n")`로 최종 이름에 직접 쓴다(`:956-959`). UNC, `\\?\`·`\\.\`, ADS(`a.srt:s`), 장치 이름, 링크·junction 조상, 라이브러리 내부가 모두 통과한다.
- **형식.**
  - 확장자만으로 정한다(`:953`). 고른 필터 `chosen`은 버린다.
  - 미지원 형식이면 `ContentStore.export_transcript`가 파일을 만들기 전에 `ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")`를 낸다(`content/store.py:1074-1081`).
  - **txt**는 segment 본문을 `"\n".join`으로 잇기만 한다(`:1078-1079`). segment 안의 `\r\n`·`\r`이 그대로 남는다. srt·vtt는 CR을 LF로 바꾸고 빈 줄을 버린다(`:1086-1087`). 쓰기 모드 `newline="\n"`은 CR을 바꾸지 않는다. 그래서 **txt 파일 bytes에는 CR이 있을 수 있다**(정정 F2, `tests/unit/test_content.py:108-113`).
  - **json**은 `_encode`(`store.py:27-33`, `sort_keys`, `separators=(",", ":")`, `ensure_ascii=False`)로 revision 값을 쓴다. 이 값에는 생성 때 `uuid4().hex`로 만든 `revision_id`(`:546`)와 행 sha256인 `content_hash`(`_load`)가 들어 있다. 그래서 **순수 손 literal로는 json bytes를 고정할 수 없다**(정정 F2).
- **기존 파일.** Qt 저장 dialog의 기본 덮어쓰기 확인에서 사용자가 "예"를 골라도 `x` 모드가 `FileExistsError`로 실패한다(G01BR-15).
- **원자성.** 임시 파일·rename·fsync가 없다. 쓰기 중 실패하면 부분 파일이 최종 이름에 남는다.
- **실패 표시**(정정 F6, `ui/ai_bridge.py:385-433`). `failed` 콜백이 없고, 예외에 따라 둘로 갈린다.
  - `normalize_failure`가 `CODE_GROUPS` 안의 code를 내는 예외(MemoryError → OOM, `StateConflict("DELETION_HISTORY_UNAVAILABLE")` 특례 등): `NormalizedFailure`로 돌아와 `_show_preparation(kind="stt")`로 **STT 준비 문구**가 나간다(`:409-420`).
  - 그 밖(`OSError`·`FileExistsError` 등, code `TASK_FAILED`): 다시 던져져 `Task`가 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾼다(`ui/tasks.py:69-84`). 그 뒤 **`panel.job_status`**에 "AI 작업 중단: … · 원본은 보존됩니다."가 쓰인다(`ai_bridge.py:432`). content `status`가 아니다.
- **AI lane 거절.** AI lane이 바쁘면 `operation()`이 `False`를 돌려주고(`ai_bridge.py:381-382`) 아무 안내도 하지 않는다(`content.py:961`).
- **revision 시점.**
  - 클릭 때 `self.revision`이 None이면 아무것도 하지 않는다(`:942-943`).
  - revision id는 dialog가 닫힌 **뒤** `self.revision["revision_id"]`로 읽는다(`:954`). `getSaveFileName`은 modal 중첩 event loop라서 그동안 poll `load`가 돌 수 있다(root eval GD-P03-06).
  - [추론, 미실행] `load`가 `show_transcript(None)`(`:622-624`)을 부르면 `:954`에서 `TypeError`가 Qt slot 밖으로 나간다.
- **삭제 권위(정정, r2 검토 S2-1).**
  - 본문은 `store.transcript` → `_load` → `ContentStore._live`(`store.py:364-382`)로 읽는다.
  - GUI 경로의 `transcript`는 store 연결 `self._db`를 넘긴다(`store.py:608`). `_live`는 넘겨받은 연결이 `self._db`일 때 먼저 `self.library.get_session`을 부른다(`:370-371`). `self._db`는 Library와 같은 `db_path`에 연결된다(`:286-288`).
  - `Library._live`(`library.py:1124-1139`)가 내는 신호는 두 가지다.
    - `deleted_sessions` 행이나 journal 의도가 있으면 `_writer_intent`(`:1005-1041`, `deleted_sessions` 행 확인은 `:1027-1041`)가 True가 되어 `StateConflict("Session has a deletion intent")`를 낸다.
    - 이력을 검증할 수 없으면 `ValidationError("DELETION_HISTORY_UNAVAILABLE")`를 낸다(`:1135-1137`).
  - 그래서 GUI export에서 `StateConflict("CONTENT_SESSION_DELETED")`(`store.py:375`)는 사실상 도달하지 않는다. revision이 없으면 `KeyError`(`store.py:450`), 세션이 없으면 `get_session`의 `KeyError`(`library.py:1290-1291`)다.
  - 같은 두 예외를 G-P12c 범위 초안도 명시한다(`build/g-p12c/scope-draft.md:15`). G-P12c 후보는 `content.py` 모듈 상수 `_DELETED_CODES = {"Session has a deletion intent", "CONTENT_SESSION_DELETED"}`를 두고 `args[0]`만 비교한다(`build/g-p12c/impl/candidate/src/recoryn/ui/content.py:54`, `:61`). root G-P12c 판정은 "KeyError 문구를 삭제 문구와 분리(거짓 삭제 안내 금지)"다.
  - **삭제 완료 갈래(S3-N1).** 삭제가 끝나면 `DELETE FROM sessions`(`library.py:3921`)가 실행되고, FK·`ON DELETE CASCADE`(`schema.py:57`)로 revision 행도 지워진다. 그래서 `_load`는 `_live`(`store.py:454`)보다 먼저 `KeyError(revision_id)`(`:449-450`)를 낸다(기존 시험 `tests/unit/test_content.py:178-183`, G-P12c 범위 초안 `build/g-p12c/scope-draft.md:50`). `StateConflict("Session has a deletion intent")`는 의도가 **아직 대기 중일 때만** 나온다(선례 `tests/unit/test_content.py:170-175`, 열린 ChunkWriter 때문에 `deleted`가 False).
  - 읽은 뒤 쓰기 전에 생긴 의도는 지금 막지 않는다.
- **시험.** 전사 GUI export 시험은 0건이다. store 수준 형식 oracle은 `tests/unit/test_content.py:107-122`에 있다.

### 1.2 오디오 export(`src/recoryn/cli.py:192-287`, GUI `src/recoryn/ui/main.py:985-1001`)

- **`_output_directory`(`:192-209`).**
  - 거부하는 것: `\\`·`//`로 시작하는 문자열, `lstat` 조상 링크·재분석, `resolve` 뒤 라이브러리 내부.
  - 그 뒤 `mkdir(parents=True, exist_ok=False)`(`:208`)로 새 폴더만 허용한다.
  - 하지 않는 것: 드라이브 종류, ADS, 장치 이름 검사.
  - UNC·링크 거부 분기를 직접 고정하는 시험은 0건이다.
- **완료 marker.** `export.json`(`:282-287`)이다. `"x"`로 직접 쓰고 fsync한다. 실패하면 marker 없이 부분 폴더가 남는다(`tests/e2e/test_health_export.py:75-90`).
- **파일 쓰기와 같은 대상 재실행.**
  - WAV는 `open("xb")`(`:343`)로 쓴다. 같은 대상 재실행은 `mkdir` 단계에서 거부된다.
  - `exist_ok=True` 변이에서도 첫 WAV `open("xb")`가 `FileExistsError`를 낸다(root eval §3.4).
- **GUI.** private `cli._export`를 그대로 부른다(`main.py:995-997`). 대상 이름에 `time.time_ns()`를 붙여 매번 새 폴더를 만들고(`:992`), 성공 문구에 절대 경로를 보인다(`:1000`).
- **반복 export 시험.** 같은 대상 재실행의 거부, 첫 결과 bytes 불변, 원본 불변은 이미 단언돼 있다(`tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-253`, 정정 F4). 서로 다른 대상 두 곳의 결과 동일성은 시험이 없다(GF-18).

### 1.3 CLI 기본 root와 오류 출력(`src/recoryn/cli.py`)

- **CLI 기본 root.** `_default_root`(`:21-23`)는 `LOCALAPPDATA`가 비어 있지 않으면 `LOCALAPPDATA/Recoryn`이다. 없거나 빈 문자열이면 `Path.home()/.local/share/recoryn`이다.
  - `_parser()`가 `default=_default_root()`(`:40`)로 파싱 때마다 평가한다. 그래서 시험에서 "호출 0"이 아니라 **"단언 0"**이다. `--version`(`tests/e2e/test_cli.py:25`)과 `--help`(`tests/integration/test_network_boundary.py:49`) 호출을 빼면 모든 CLI 시험이 `--root`를 명시한다.
- **GUI 기본 root.** `run(None)`(`ui/main.py:1508-1512`)은 `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"`이다.
  - 변수가 없으면 `~/Recoryn`이다.
  - 빈 문자열이면 상대 경로 `Recoryn`(cwd 기준)이다.
  - GUI 진입점은 `pyproject.toml:41` `recoryn-desktop = recoryn.ui:launch` → `run(None)`이다.
- **두 진입점의 대체값이 다르다.** 제품의 사용자 위치 원칙은 빈 `LOCALAPPDATA`를 "사용 불가, cwd 금지"로 다룬다(`app/device_policy.py:95-100`, `tests/integration/test_device_policy.py:412-415`). GUI의 cwd 상대 root는 이 원칙과 어긋난다(§8 DEF-P03-1).
- **명령 분기(`main` `:391-474`).**
  - `gui`(`:393-400`)는 `try` 밖이다.
  - 그 밖의 명령은 `with Library(args.root)` 안에서 실행된다. `simulate`가 아니면 먼저 `library.check_management_history()`(`:411-412`)를 부른다.
- **잡히는 예외.**
  - `except KeyboardInterrupt`(`:461-463`): `{"error": "INTERRUPTED", "recovery_available": true}`, 종료 130
  - `except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError)`(`:464-474`): `{"error": type(error).__name__, "message": "Operation failed; media preserved"}`, 종료 1
    - `sqlite3.Error`의 `__name__`은 `"Error"`다.
    - `StateConflict`·`ValidationError`는 `ValueError`의 하위라서 자기 클래스 이름이 나온다.
- **`code` 키.**
  - 삭제 계열 `list --delete-pending`·`delete --retry-only`(`deletion`, `:404-406`): `_deletion_error_code`(`:130-137`)
  - `finalize`·`recover`·`list --unfinished`: `_error_code`(`:108-117`). KeyError는 NOT_FOUND, 거부 집합 밖 StateConflict는 STATE_CONFLICT, 그 밖은 STORAGE_ERROR다.
  - 그 밖의 명령(`export`·`simulate`·`inspect`·plain `list`·일반 `delete`)에는 `code` 키가 없다.
- **일반 `delete`**(`:440-444`)는 `deletion=False`다. `ConsentStore`를 열어 `revoke_session`한 뒤 `library.delete_session`을 부른다.
- **집합 밖 예외**(예: `TypeError`, `wave.Error`)는 잡히지 않는다. [추론, 미실행] 그러면 traceback이 stderr로 나가 경로나 메시지가 노출될 수 있다.
- **출력 canary 시험의 현재 범위**(정정 F3).
  - 기존 32행 = {plain `list`, `list --unfinished`, `list --delete-pending`, `delete --retry-only`} × fixture 4 × mode 2(`tests/e2e/test_cli_pending_deletions.py:30-41`, `:176-209`)다.
  - 이 행들은 stdout에서만 root 경로·`Traceback`·`injected`의 부재를 본다.
  - **일반 `delete`, 예외 종류 축, stderr는 보지 않는다.**

### 1.4 관련 정책·선행(대조 결과)

- **G-P10**(APPROVED, `docs/collaboration/assignments.md:526`, 미추적 `docs/testing/g10-export-split-cases.md` 읽기만).
  - 11파일 = 신규 `src/recoryn/app/export.py`·`audio/wav.py`, 기존 `cli.py`·`storage/library.py`, 신규 시험 6, 문서 1(`g10:207-214`).
  - `_output_directory`의 거부를 유지한다(`g10:101`). 거부 대상은 root 밖·새 디렉터리 아님·UNC·재분석이다.
  - 모든 출력 확정 뒤에만 `export.json`을 **새 이름만 허용하는 원자 게시**로 쓴다(`g10:107-108`).
  - 파일명과 index는 v2로 바뀐다(`g10:58`, `:72`).
- **G-P09**(`docs/testing/g09-migration-backup-cases.md`).
  - backup 대상은 root 밖 사용자 지정 로컬 **새** 디렉터리다. 포함 관계, 기존 디렉터리, 재분석, hardlink, UNC, 네트워크·동기화 위치를 거부한다. `backup.json`이 마지막 marker다(`:94`, `:97`).
  - 유지보수는 내보내기 입장도 막는다(`:70`).
  - G-P09b가 `cli._export`를 reader 수명에 연결한다(`:356`).
  - **`cli.py`는 G-P09b의 8 source에만 있고, G-P09a의 12 source에는 없다**(`:387-388`, 정정 F1).
- **G-P14b**(미추적 `g14-retention-diagnostics-cases.md`, 읽기만). `cli.py`를 포함하고(`:309`), 진단 export에 다음을 요구한다(`:151`).
  - 새 로컬 파일
  - 같은 디렉터리 소유 TEMP
  - 원자 no-replace 게시
- **공통 export 대상 경로 모듈은 없다.** 비슷한 검사가 다섯 곳에 따로 있다.
  - `cli._output_directory`
  - `storage/_safe.py`: `check_path` `:114-131`(조상 링크·재분석·hardlink·특수 파일), O_EXCL `open_file` `:155`, `write_all` `:178`, `sync` `:187`, `atomic_json` `:192-207`(`os.replace`로 덮어씀)
  - `security/_core.py`
  - `models/_artifact_io.local_path`(`:213-230`): UNC·`//`·비절대·ADS·드라이브 종류(`DRIVE_ALLOWED = {2, 3, 6}` removable·fixed·RAM disk, `:56`)·링크(`check_path` 재사용)를 거부한다.
  - `app/device_policy.py`
- **G-P12c**(PLANNED, `assignments.md:532`, 범위 초안 `build/g-p12c/scope-draft.md`). `content.py`의 slot 경계와 load를 고친다. `export()`는 범위 밖이다. 같은 파일이므로 직렬로 진행한다.
- **`cli.py`를 쓰는 사슬**은 G-P09b → G-P10 → G-P14b다(`assignments.md:526`·`:536`, `g09:388`). G-P09a는 `cli.py`를 쓰지 않는다(정정 F1). 사슬 순서 G-P09a → G-P09b → G-P10 → G-P14는 그대로다.
- **GS-P09**(`s3-bundle-plan.md:66`)는 `ui/content.py`·`content/store.py`·`ui/ai_bridge.py`를 포함한다. 전사 JSON 필드(provenance)를 바꿀 수 있다.

## 2. 불변식

- **I1 원본 보존.** export는 라이브러리 원본·DB·journal을 바꾸지 않는다. 대상이 라이브러리 안이면 쓰기 전에 거부한다.
- **I2 사용자 파일 보존.** 기존 사용자 파일을 덮어쓰거나 지우지 않는다(GD-P03-01 A). 실패한 export는 이 export가 만든 임시 파일만 정리한다.
- **I3 원자 완료.** 완료 표시는 최종 이름 게시가 성공한 뒤에만 나온다. 최종 이름에는 완전한 bytes만 나타난다.
- **I4 닫힌 표시.** 실패 표시와 CLI 출력(stdout·stderr)에 예외 문자열, 경로, 비밀, traceback이 나오지 않는다. 닫힌 code와 고정 문구만 쓴다.
- **I5 이중 구현 금지.**
  - 경로 판정은 기존 판정을 **import해 재사용**한다(`storage/_safe.check_path`, `_artifact_io.DRIVE_ALLOWED`와 드라이브 probe). 수정하지 않는다. 여섯 번째 복제본을 만들지 않는다.
  - G-P10의 출력·분할·marker와 G-P09의 backup 게시를 다시 구현하지 않는다.
- **I6 삭제 권위.** 삭제 의도가 있는 세션의 전사는 게시하지 않는다(GD-P03-07).
- **I7 무네트워크.** 시험과 변이 실행은 UNC 이름 해석이나 SMB 접근을 하지 않는다(§5 MB-05 spy).

## 3. root 판정과 남은 결정

### 3.1 판정 반영(decisions-r1 "others: adopt the remaining recommendations")

| ID | 판정 | 이 계약의 반영 |
| --- | --- | --- |
| GD-P03-01 기존 파일 | **A** 기본 거부 + **고유한 기본 이름** | C-A2, C-A3. 권위 있는 거부는 게시 시점의 no-replace rename이다. 사전 판정은 안내용이다. `DontConfirmOverwrite`를 쓴다. 대소문자만 다른 기존 이름도 거부한다 |
| GD-P03-02 경로 정책 위치 | **A**(조건) | C-A1. 신규 `app/export_target.py`. 판정은 `check_path`·`DRIVE_ALLOWED`·드라이브 probe를 import해 재사용한다. G-P14b 재사용 메모(§7) |
| GD-P03-03 no-replace primitive | **A**(조건) | C-A4. Windows `os.rename`. 조건 ①: win32가 아니면 fail closed(`EXPORT_FAILED`). 조건 ②: 게시 뒤 identity 확인 요구는 **뺀다**. 이유는 §4.2 C-A4 |
| GD-P03-04 동기화 폴더 | **A**(조건) | C-A1. 허용 드라이브 = {removable 2, fixed 3, RAM 6}(정정 F5). 재분석 조상 거부가 우선한다. OneDrive 자리표시자는 실장비 관찰 게이트 |
| GD-P03-05 형식 | **A** | C-A5. 필터 → 확장자는 손 표다. 알 수 없는 필터는 거부한다 |
| GD-P03-06 revision 시점 | **A**(명확화) | C-A6. 항상 클릭 시점 id를 쓴다. 거부는 store 권위로만 한다 |
| GD-P03-07 게시 직전 권위 | **A** | C-A7. 재확인과 rename 사이의 잔여 창을 수용한다 |
| GD-P03-08 실패 표시 | **A**(조건) | C-A8. 전용 결과 형. content `status`에 표시한다. G-P12c 문구와 조율한다 |
| GD-P03-09 GUI 기본 root | **A**(보강) | C-B1. CR GUI 행은 현행 고정이다. 빈 값 GUI는 S3 결함으로 인계한다(§8 DEF-P03-1) |
| GD-P03-10 CLI 집합 밖 예외 | **A**(조건) | 단위 c. 조건 ①·② 세부는 §3.2에서 결정 요청 |
| GD-P03-11 분할 | **A′ 세 단위** | 이 문서의 단위 a·b·c |
| GD-P03-12 유지보수 gate | **A** | C-A9. G-P09a 공개 전에는 사실로만 기록한다 |

### 3.2 r2에서 요청한 결정(root 판정 decisions-r2: 모두 A)

판정은 GD-P03-10a A, GD-P03-10b A, GD-P03-13 A(`transcript-<session12>-<revision8>.<ext>`)다. R-08(a 행 수)은 수용됐다. decisions-r3는 119행 수용, c는 별도 단위로 G-P09b 전, DEF-P03-1은 owner root로 GS-P03b 뒤 자기 단위다. decisions-r4는 MB-11 좁힘, worker 계층(S3-N2), a 59·합 121이다. 아래 표는 결정 근거 기록이다.

| ID | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- |
| GD-P03-10a | 집합 밖 예외 payload의 `code` 키(eval GD-P03-10 조건 ①) | **A 명령별 키 집합 유지.** `code`를 갖는 명령(삭제 2종, finalize·recover·`list --unfinished`)은 기존 닫힌 함수(`_deletion_error_code`·`_error_code`)로 code를 계산한다. 집합 밖 예외는, 첫 인자가 닫힌 code 집합이나 identifier 문구(`_deletion_error_code`의 `Unsafe identifier`·`Reserved identifier`)와 맞지 않으면 두 함수 모두 `STORAGE_ERROR`를 낸다. 새 code 값은 0이다 / B 새 code `INTERNAL_ERROR`를 닫힌 집합에 더한다 / C 집합 밖 예외에는 `code` 키를 넣지 않는다 | **A.** 소비자가 보는 명령별 키 집합과 code 값 집합이 바뀌지 않는다. `STORAGE_ERROR`는 이미 "잡힌 그 밖의 예외"의 일반 code다(`_error_code`는 RuntimeError·ValueError에도 STORAGE_ERROR). `error` 값만 `"INTERNAL_ERROR"`로 둔다 |
| GD-P03-10b | `gui` 분기 포함 여부(eval GD-P03-10 조건 ②) | **A 제외.** `gui`는 `try` 밖 그대로 둔다 / B 포함 | **A.** `gui`는 저장소를 열기 전에 GUI 수명(GS-P01 사슬)으로 넘어간다. JSON 한 줄 계약과 맞지 않는다. 범위 밖 관찰 OBS-P03-5로 남긴다 |
| GD-P03-13 | 고유 기본 이름 형식(GD-P03-01 A 조건) | **A** `transcript-<session_id 앞 12자>-<revision_id 앞 8자>.<ext>`(ext는 처음 선택된 필터 SRT의 `srt`) / B 시각(`time_ns`) 포함 / C 고정 이름 유지 | **A.** 결정적이라 손 literal로 시험할 수 있다. 다른 revision이나 다른 세션의 export와 겹치지 않는다. 같은 revision을 같은 폴더에 다시 내보내면 `EXPORT_TARGET_EXISTS`로 거부하고 다른 이름을 고르라고 안내한다(내용이 같은 파일이 이미 있다) |

## 4. 단위 a — GS-P03a 안전한 전사 export

### 4.1 범위·파일·선행·검토

- **파일(5).**
  - 신규 `src/recoryn/app/export_target.py`: **PySide6를 import하지 않는다**(S3-N2). 대상 판정, worker, no-replace 게시 primitive를 둔다
  - `src/recoryn/ui/content.py`(`export()`와 그 결과 표시만): worker에 read·recheck callable을 넘기고, 돌아온 실패 종류와 삭제 예외를 `EXPORT_*` code·문구로 바꾼다
  - 신규 `tests/unit/test_gsp03a_export_target.py`
  - 신규 `tests/ui/test_gsp03a_transcript_export_ui.py`
  - 신규 `docs/testing/gs-p03a-transcript-export-cases.md`
- **선행.** G-P12c 공개 뒤, GS-P09 전이다(root 판정 decisions-r2 order, 같은 `content.py`). G-P09a가 먼저 공개되면 C-A9를 구현 계약에서 고정한다.
- **계층(S3-N2, decisions-r4).** `ui/content.py`는 import 때 PySide6를 읽는다(`content.py:16-18`). PySide6는 선택 의존 `desktop`이다(`pyproject.toml:15`). 그래서 분류(`_DELETED_CODES` 재사용)는 `content.py`에 두고, `export_target`은 ui를 import하지 않는다. G-P14b는 CLI에서 PySide6 없이 `export_target`을 import할 수 있다.
- **검토.** 계획 G01BR-15에 따라 비작성자 검토자 배정에 **보안 관점**(경로 판정, 경쟁, 노출)을 명시한다.
- **바꾸지 않는 파일.**
  - `ui/tasks.py`(GS-P01c GD-09)
  - `ui/ai_bridge.py`
  - `content/store.py`
  - `storage/_safe.py`·`models/_artifact_io.py`(import만)
  - `cli.py`
  - `ui/main.py`

### 4.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-A1 | **대상 판정.** `export_target`이 사용자 선택 **파일** 대상을 판정한다. 판정 중 파일 시스템 쓰기는 0이다. 순서는 아래 (1)~(7)이다 | 거부는 `ExportTargetError(code)`다. code는 닫힌 집합 `EXPORT_TARGET_UNSAFE`·`EXPORT_TARGET_INSIDE_LIBRARY`·`EXPORT_TARGET_EXISTS`·`EXPORT_TARGET_UNSUPPORTED_FORMAT`이다 |
| C-A2 | **기존 파일 기본 거부**(GD-P03-01 A). dialog에 `QFileDialog.Option.DontConfirmOverwrite`를 준다 | 기존 파일의 bytes·mtime이 불변이다. 표시는 `EXPORT_TARGET_EXISTS` 문구다. 대소문자만 다른 기존 이름도 같다 |
| C-A3 | **고유 기본 이름**(GD-P03-13 A) | dialog 기본 이름 = `transcript-<session 12>-<revision 8>.<ext>`. 처음 선택된 필터가 SRT이므로 기본값은 `.srt`다 |
| C-A4 | **worker 순서와 게시**(I5, r2 검토 S3-3·S3-10). worker 순서를 고정한다: ① C-A1 판정 → ② win32 guard(아니면 임시 생성 전에 `EXPORT_FAILED`) → ③ 넘겨받은 read callable 호출(content.py가 `store.export_transcript`를 감싸 넘긴다) → ④ 같은 디렉터리 고유 임시 이름을 `_safe.open_file(path, "xb")`로 연다(O_EXCL, 열기 전후 `check_path`, identity, `_safe.py:155-170`) → ⑤ `_safe.write_all`(0바이트 진행 → OSError, `:178-184`) → ⑥ `_safe.sync`(`:187-189`) → ⑦ C-A7 재확인(넘겨받은 recheck callable + 대상·임시의 `check_path` + 라이브러리 포함 검사, `atomic_json` 선례 `:205-206`) → ⑧ **대상이 있으면 실패하는** `os.rename`. 새 쓰기 primitive를 만들지 않는다. worker는 결과로 **닫힌 실패 종류**(§4.3)를 돌려주고, read·recheck에서 난 예외는 그 객체를 실패 종류 `READ_REFUSED`·`RECHECK_REFUSED`에 담아 그대로 넘긴다(분류는 content.py) | 게시 전 실패는 최종 이름을 만들지 않는다. 게시 경쟁(사전 판정 뒤 대상 출현)은 rename 실패가 최종 권위이고, 결과는 `EXPORT_TARGET_EXISTS`다. 이 export가 만든 임시 파일은 identity(만들 때 연 handle의 file id) 확인 뒤 지운다. 지우지 못하면 남은 임시 이름을 결과에 기록한다. 다른 파일은 건드리지 않는다. win32가 아니면 임시 생성 전에 `EXPORT_FAILED`다(임시 0, rename 0). TR-04의 "임시 생성 0"은 ③이 ④보다 앞서기 때문이다 |
| C-A5 | **형식**(GD-P03-05 A). 확장자가 `srt`·`vtt`·`txt`·`json`(대소문자 무시)이면 그것을 쓴다. 확장자가 없으면 고른 필터의 확장자를 붙인다(필터 → 확장자 손 표). 그 밖의 확장자나 알 수 없는 필터는 거부한다 | 최종 bytes = store가 낸 문자열의 UTF-8 encode, 개행 변환 0, BOM 0. txt는 segment 안 CR을 그대로 둔다. json은 구조 oracle이다(cases a.3) |
| C-A6 | **revision 시점**(GD-P03-06 A). 클릭 시점(dialog 전)의 `revision_id`를 고정한다. dialog 동안 패널 revision이 바뀌거나 비워져도 그 id를 export한다. 거부는 store 권위로만 한다 | export 파일은 클릭 시점 revision의 bytes다. `:954`의 dialog 뒤 읽기와 [추론] TypeError 경로가 없어진다 |
| C-A7 | **게시 직전 삭제 권위**(GD-P03-07 A, S2-1). rename 직전에 worker가 recheck callable을 부른다. content.py가 넘기는 callable은 **`self.store.transcript(revision_id)`**다(공개 API, `_load` → `_live` → `library.get_session`, 읽기와 같은 권위). 예외가 나면 worker는 게시하지 않고 임시 파일을 지운 뒤 `RECHECK_REFUSED`(예외 객체 포함)를 돌려준다. content.py가 §4.3 분류 규칙으로 code를 정한다 | 최종 이름 0, 표시는 분류된 code의 문구다(삭제 의도면 삭제 중 문구). 재확인과 rename 사이의 잔여 창은 "의도보다 먼저 끝난 export"와 같은 의미로 수용한다. 삭제는 외부 export를 지우지 않는다(`g10:105`와 같은 원칙) |
| C-A8 | **결과 표시**(GD-P03-08 A, S3-9). worker가 모든 실패를 잡아 **전용 결과 형**으로 돌려준다(`NormalizedFailure`·`AIStatus`가 아니어야 함). 실제 `DesktopAI.operation`의 실패 경로(`ai_bridge.py:426-432`, 항상 `job_status`에 "AI 작업 중단")를 타지 않는다. 패널은 닫힌 code를 손 문구로 content `status`에 쓴다. 완료·실패 문구는 패널이 클릭 때의 `session_id`·`view_generation`에 그대로 있을 때만 쓴다(기존 guard `content.py:606-607`과 같음). 세션이 바뀌었으면 문구를 쓰지 않는다(파일 결과는 그대로) | "AI 작업 중단"·STT 준비 문구 0, 예외 문자열·경로 노출 0, `panel.job_status` 불변. 문구는 G-P12c 삭제 안내와 같은 label이므로 체계를 맞춘다 |
| C-A9 | **AI lane busy·유지보수.** lane이 바쁘면(`operation()`이 False) 거절을 안내한다. G-P09a가 공개되면 유지보수 입장 gate를 지난다(GD-P03-12, API는 구현 계약에서 고정) | busy 안내 문구가 나오고 파일 0이다 |

**C-A1 판정 순서**(`local_path` 순서를 따르되 그 함수는 바꾸지 않는다).
1. 문자열: `\\`·`//` 접두(UNC·`\\?\`·`\\.\`), 비절대(드라이브 문자 아님), 드라이브 뒤 `:`(ADS) → `EXPORT_TARGET_UNSAFE`
2. 드라이브 종류가 `DRIVE_ALLOWED` 밖 → `EXPORT_TARGET_UNSAFE`
3. 조상·대상 링크·재분석: `_safe.check_path` 재사용 → `EXPORT_TARGET_UNSAFE`
4. 라이브러리 root 포함(대소문자 무시, `resolve` 뒤) → `EXPORT_TARGET_INSIDE_LIBRARY`
5. 장치 이름(확장자 무관, 대소문자 무시), 끝 점·끝 공백 → `EXPORT_TARGET_UNSAFE`. 집합은 하나로 정한다(I5, S3-4). 저장소에 이미 있는 세 집합의 합집합이다.
   - `_safe.identifier`(`_safe.py:27-35`): `CON`·`PRN`·`AUX`·`NUL`·`COM0`~`COM9`·`LPT0`~`LPT9`
   - `schema._mb_name`(`schema.py:922-926`): `CON`·`PRN`·`AUX`·`NUL`·`CLOCK$`·`CONIN$`·`CONOUT$`와 `COM`·`LPT` × `1`~`9`·`¹`~`³`(base, 첫 `.` 앞에서 끝 공백을 뺀 이름을 비교, `:924`)
   - `domain` 식별자 검사(`domain/__init__.py:45-46`): `CON`·`PRN`·`AUX`·`NUL`·`COM1`~`9`·`LPT1`~`9`
   - `export_target` 안에 이 합집합 상수 하나를 두고, 출처 세 곳을 주석으로 적는다
6. 형식(C-A5) → `EXPORT_TARGET_UNSUPPORTED_FORMAT`
7. 부모가 존재하는 디렉터리인지 → 아니면 `EXPORT_TARGET_UNSAFE`. 대상(대소문자 무시)이 없는지 → 있으면 `EXPORT_TARGET_EXISTS`

**판정 순서 1 안의 두 검사 겹침(S2-2).** 순서 1의 `\\`·`//` 접두 검사와 "드라이브 문자 아님" 검사는 UNC 계열(TP-02~05)을 같은 code로, I/O 없이 함께 거부한다(선례 `local_path`도 두 검사를 겹쳐 둔다, `_artifact_io.py:216-220`). 그래서 접두 검사 하나만 지우는 변이는 등가다. 경우의 수는 "순서 1 전체 제거"를 필수 변이로 두고, TP-02~05에서 드라이브 종류 probe 호출 0을 I7 spy로 단언한다.

**잔여 위험(S3-3).** `check_path`는 협력 프로세스 경계다. 같은 사용자 권한으로 디렉터리를 바꿔치기하는 경쟁은 막지 않는다(`_safe.py:117-118`). 보안 검토 대상으로 적는다.

**C-A4에서 게시 뒤 identity 확인을 뺀 이유**(eval GD-P03-03 조건 ②).
- 대상이 있으면 실패하는 rename이 성공했다면, 그 순간 최종 이름은 이 export의 파일이다.
- 게시 뒤 불일치를 발견해도 할 수 있는 일이 없다. 사용자 소유가 된 이름은 지울 수 없다.
- 그래서 요구에서 빼고, TA 행도 더하지 않는다.
- 임시 파일 정리 전의 identity 확인은 유지한다. 남의 파일을 지우지 않기 위해서다.

### 4.3 결과 code와 표시(손 문구는 구현 계약에서 고정)

| code | 뜻 | 표시(content `status`) |
| --- | --- | --- |
| 완료 | 게시 성공 | "전사 내보내기를 완료했습니다."(현행 문구 유지) |
| `EXPORT_TARGET_EXISTS` | 같은 이름(대소문자 무시) 파일·디렉터리가 있음 | 같은 이름이 있어 내보내지 않았다는 안내와 다른 이름을 고르라는 행동 안내 |
| `EXPORT_TARGET_UNSAFE` | 네트워크·링크·장치·ADS·상대·부모 문제 | 이 위치에는 내보낼 수 없다는 안내 |
| `EXPORT_TARGET_INSIDE_LIBRARY` | 라이브러리 안 | 라이브러리 밖 폴더를 고르라는 안내 |
| `EXPORT_TARGET_UNSUPPORTED_FORMAT` | 형식 거부 | 지원 형식(SRT·VTT·TXT·JSON) 안내 |
| `EXPORT_SESSION_DELETED` | store 권위(읽기 시점 또는 게시 직전)가 삭제 의도를 봄(분류 규칙 1) | 삭제 중 세션이라 내보내지 않았다는 안내(G-P12c 문구 체계) |
| `EXPORT_HISTORY_UNAVAILABLE` | 삭제 이력을 검증할 수 없음(분류 규칙 2) | G-P12c와 같은 체계·같은 사실을 export에 맞춘 손 문구(G-P12c 문구 "…내용을 다시 표시하지 못했습니다", 후보 `content.py:47`은 export 결과로는 사실이 아니므로 그대로 쓰지 않는다) |
| `EXPORT_FAILED` | 그 밖의 모든 실패(`KeyError`, store 무결성, 임시·쓰기·fsync·rename 기타, win32 아님) | 내보내지 못했다는 안내. **원본 보존을 단정하지 않는다**(S3-N1: `KeyError`는 삭제 완료일 수 있다, G-P12c의 넷째 일반 문구 체계와 같은 방식). 남은 임시 이름이 있으면 그 이름(사용자가 고른 폴더 안의 파일 이름만)을 덧붙인다 |
| busy | `operation()`이 False | 다른 AI 작업이 끝난 뒤 다시 내보내라는 안내 |

**worker의 닫힌 실패 종류(S3-N2).** `DONE`, `TARGET_REFUSED`(`ExportTargetError` code를 담음), `READ_REFUSED`·`RECHECK_REFUSED`(원 예외 객체를 담음, 문자열 아님), `IO_FAILED`, `PUBLISH_EXISTS`, `PLATFORM_UNSUPPORTED`. 남은 임시 이름은 결과의 별도 필드다. 이름은 구현 계약에서 고정한다. content.py는 `TARGET_REFUSED`→ 그 code, `PUBLISH_EXISTS`→`EXPORT_TARGET_EXISTS`, `IO_FAILED`·`PLATFORM_UNSUPPORTED`→`EXPORT_FAILED`, `READ_REFUSED`·`RECHECK_REFUSED`→ 아래 분류 규칙으로 바꾼다.

**store 예외의 분류 규칙(S2-1).** content.py에서 한다. 메시지 문자열을 파싱하지 않는다(`jobs/failures.py:91`). 예외 형과 `args` 튜플의 **정확 일치**만 쓴다(인자 1개이고 그 값이 일치). G-P12c 후보는 `args[0]`만 비교한다(후보 `content.py:61`). 재사용할 때는 `len(error.args) == 1` 조건을 함께 둔다.
- GS-P03a는 G-P12c 공개 뒤에 같은 `content.py`에서 G-P12c의 **상수** `_DELETED_CODES`만 재사용한다. G-P12c의 분류 함수(`_unreadable_reason`, 후보 `:58-`)는 쓰지 않는다. 그 함수는 DHU를 예외 형과 무관하게 보고(후보 `:62`) KeyError 문구도 다르다(S3-N5). G-P12c가 그 상수를 공개하지 않으면 아래 정확 일치를 이 단위가 둔다(선례 `app/desktop.py:366-367`).
1. `StateConflict`이고 `args`가 `("Session has a deletion intent",)` 또는 `("CONTENT_SESSION_DELETED",)` → `EXPORT_SESSION_DELETED`
2. `ValidationError` 또는 `StateConflict`이고 `args == ("DELETION_HISTORY_UNAVAILABLE",)` → `EXPORT_HISTORY_UNAVAILABLE`
3. `KeyError`(세션·revision 없음) → `EXPORT_FAILED`. 삭제 문구를 쓰지 않는다(거짓 삭제 안내 금지)
4. 그 밖 → `EXPORT_FAILED`

## 5. 단위 b — GS-P03b CLI·오디오 export 회귀(시험만)

### 5.1 범위·파일·선행

- **파일(3).**
  - 신규 `tests/e2e/test_gsp03b_cli_output.py`: CR CLI 3, CE 41, RE CLI 5
  - 신규 `tests/ui/test_gsp03b_output_ui.py`: CR GUI 2, RE GUI 1
  - 신규 `docs/testing/gs-p03b-cli-output-cases.md`
- **제품 변경은 0이다.** 모든 행은 HEAD(ddbb909) 동작을 고정한다. 공개 때 모든 행이 PASS여야 한다(`push-units.md:45`, 실패하는 시험만 공개 금지).
- **선행.** **G-P09b 착수 전에 공개한다**(root 판정 decisions-r2 S2-5).
  - G-P09b는 `cli.py`·`ui/main.py`를 쓰고(`g09-migration-backup-cases.md:388`), `cli._export`를 reader 수명에 연결한다(`:356`).
  - G-P09b 뒤에 공개하면 CE-EXPORT seam(`cli.py:216`), RE-01·03~06, RE-02(`main.py:985-1001`)가 HEAD 기준과 어긋날 수 있다. G-P09b의 15파일 집합으로는 b 시험을 적응할 수 없다.
  - G-P10은 G-P09 push 뒤에 시작하므로(`assignments.md:526`) G-P10 전 조건도 따라 만족한다.
  - 다른 단위와 쓰기 겹침은 0이다.
- **GUI 행의 위치.** GUI 행은 `tests/ui/`에 둔다. 이유는 `tests/ui/conftest.py:18-35`의 격리를 받기 위해서다.
  - `default_policy_store`를 TEMP로 바꾼다.
  - `LOCALAPPDATA`를 TEMP로 바꾼다.
  - `tests/e2e`에는 이 격리가 없다(root eval §3.5).

### 5.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-B1 | **기본 root를 고정한다.** CLI `_default_root`는 설정·없음·빈 문자열 3분기, GUI `run(None)`은 설정·없음 2분기(현행 고정, characterization) | 손 literal 경로, 디렉터리 생성 0. "없음·빈 값" 행은 `USERPROFILE`·`HOME`도 tmp로 바꾼다. 그래서 spy가 실패해도 실제 홈에 `Recoryn`·`.local/share/recoryn`이 생기지 않는다. GUI는 `recoryn.ui.main.Library`를 spy로 바꿔 경로만 받고, 창을 만들기 전에 멈춘다 |
| C-B2 | **잡히는 예외의 출력.** 명령 8개({export, simulate, inspect, list, list --unfinished, finalize, recover, 일반 delete}) × 잡히는 예외 5종에 canary 메시지를 넣는다. 주입 지점은 명령별 고유 호출이다(cases b.1) | stdout은 JSON 한 줄이다. 키 집합·`error` 값·`code` 값·종료 1이 손 표와 같다. stdout·stderr 모두 canary 0, `Traceback` 0, root 경로 0. 주입 지점이 1회 이상 불렸다(공허 통과 방지) |
| C-B3 | **KeyboardInterrupt.** 공통 preflight `check_management_history`에 주입한다 | `{"error": "INTERRUPTED", "recovery_available": true}`, 종료 130, canary 0 |
| C-B4 | **오디오 반복 export.** 같은 세션을 서로 다른 새 대상 두 곳에 export한다(CLI 1, GUI 1) | 두 결과의 (상대 경로 → bytes sha256) 사상이 **`export.json`을 뺀 모든 파일에서** 같다(S2-4). `export.json`은 parse 뒤 비교하고, G-P10이 자기 계약에 목록화할 비결정 키를 뺀다(HEAD에서는 뺄 키 0이라 parse 결과 전체가 같다). 원본 미디어(`audio.pcm`·`blocks.jsonl`) bytes가 불변이다. DB·`manifest.json`은 비교하지 않는다(`_export`가 매번 `write_manifest`로 `manifest.json`을 다시 쓰고 `UPDATE sessions`를 함, `cli.py:220`, `storage/library.py:2712-2741`). v1 파일명·schema 값은 단언하지 않는다(G-P10 v2) |
| C-B5 | **거부 분기**: 같은 대상 재export, UNC, 링크 조상, **미리 있는 빈 디렉터리** | 모두 종료 1, 출력 canary 0이다. 재export는 첫 결과 사상이 불변이다(새로 더하는 것은 canary뿐, F4). UNC·링크는 폴더 생성 0이고 `error == "ValueError"`다. 빈 디렉터리는 계속 비어 있고 `error == "FileExistsError"`다. UNC 행은 `Path.lstat` spy로 UNC 인자를 즉시 실패시킨다(I7) |

## 6. 단위 c — GS-P03c CLI catch-all

### 6.1 범위·파일·선행

- **파일(3).**
  - `src/recoryn/cli.py`(`main`의 기존 except 바로 뒤에 `except Exception` 한 곳)
  - 신규 `tests/e2e/test_gsp03c_cli_catch_all.py`
  - 신규 `docs/testing/gs-p03c-cli-catch-all-cases.md`
- **선행.** **b 다음**이다(S3-10, root 판정 order b → c). c의 회귀 근거인 b의 CE 41행은 b가 main에 있어야 성립한다. **별도 단위로 G-P09b 착수 전에 공개한다**(decisions-r3, 순서 b → c → G-P09b). G-P09b의 승인된 15파일 집합은 바꾸지 않는다.
  - 단위 b와는 쓰기 겹침이 0이다.
  - G-P09a는 `cli.py`를 쓰지 않으므로 순서 제약이 없다(F1).

### 6.2 계약

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-C1 | `cli.main`이 잡히는 5종 밖의 `Exception`을 최상위에서 잡는다(GD-P03-10 A) | stdout은 JSON 한 줄 `{"error": "INTERNAL_ERROR", "message": "Operation failed; media preserved"}`이고 종료 1이다. stdout·stderr 모두 canary 0, `Traceback` 0 |
| C-C2 | `code` 키 규칙(GD-P03-10a A) | `code`를 갖는 명령은 기존 닫힌 함수로 계산한다. 삭제 계열 2종(`list --delete-pending`, `delete --retry-only`)은 `_deletion_error_code`, finalize·recover·`list --unfinished`는 `_error_code`다. 집합 밖 예외는, 첫 인자가 닫힌 code 집합이나 identifier 문구와 맞지 않으면 두 함수 모두 `STORAGE_ERROR`다(`_deletion_error_code`는 예외 형을 보지 않고 첫 인자만 본다, `cli.py:130-137`). 그 밖의 명령은 `code` 키가 없다. 새 code 값은 0이다. 세 payload 분기 모두 **키 집합**에 대해 행이 있다(삭제 계열 2행 포함, S2-6). **관측 조건(S2-N1):** 두 함수 중 어느 것을 쓰는지는 첫 인자가 닫힌 code나 identifier 문구일 때만 관측된다. c 행은 `TypeError(canary)`만 주입하므로 키 집합과 `STORAGE_ERROR`만 본다. 함수 바꿔치기는 이 입력 아래 등가이므로 정적 검토로 확인한다 |
| C-C3 | 범위 | `gui` 분기는 제외한다(GD-P03-10b A). `KeyboardInterrupt`·`SystemExit`(argparse 포함)는 `Exception` 밖이라 동작이 그대로다. 기존 잡히는 5종의 출력은 바뀌지 않는다(단위 b CE 41행이 회귀) |

## 7. 교차 계약 메모(상대 단위 계약에 적을 것)

| 상대 | 메모 |
| --- | --- |
| **GS-P09**(`content.py`·store·`ai_bridge.py`, 전사 JSON 필드) | GS-P03a → GS-P09 순서는 확정이다(decisions-r2 order). GS-P09가 transcript json 필드(provenance 등)를 바꾸면, GS-P03a TF json 행의 손 dict를 GS-P09 파일 집합 안에서 적응한다. GS-P03a의 `export()`·결과 형은 GS-P09가 다시 만들지 않는다 |
| **G-P10**(`cli.py`·`app/export.py`·`library.py`) | ① 다음 세 가지가 G-P10 뒤에도 성립하도록 유지하거나, G-P10이 GS-P03b 시험 적응을 자기 파일 집합에 넣는다: GS-P03b의 주입 seam(명령별 고유 호출, cases b.1), RE의 `export.json` parse 동일성(G-P10이 비결정 필드를 더하면 그 키 목록을 G-P10 계약에 적고 비교에서 뺀다), RE-04·05의 `error == "ValueError"`와 RE-06의 `error == "FileExistsError"`(G-P10이 `_output_directory`를 옮기며 예외 형을 바꾸면 이름이 바뀐다), GS-P03c의 seam(b.1과 같은 주입 지점). RE 사상은 `export.json`을 빼고, `export.json`은 G-P10이 목록화한 비결정 키를 뺀 parse 비교다. ② G-P10의 11파일은 C00이 승인한 집합이다(`assignments.md:526` "11파일"). 그래서 "G-P10이 GS-P03b 시험 적응을 자기 파일 집합에 넣는다"는 G-P10 계약 개정이 필요하다(S3-7). ③ `export_target`의 파일 판정 재사용 여부는 G-P10이 정한다. 이 단위는 `_output_directory`를 바꾸지 않는다(OBS-P03-2) |
| **G-P14b**(`cli.py`, 진단 export) | 진단 export의 "새 로컬 파일 + 같은 디렉터리 TEMP + no-replace 게시 + cleanup 실패 별도 표시"는 `export_target`의 primitive를 **import해 재사용**한다. import만 하므로 G-P14b 20파일은 늘지 않는다. 진단 export의 완료 파일 이름·오류 이름은 G-P14b가 정한다. 이 단위의 `EXPORT_*` code와 섞지 않는다. **순서(S3-8):** `export_target`은 GS-P03a 공개 뒤에만 존재하고, G-P14b는 G-P10 뒤다(`assignments.md:536`). GS-P03a가 먼저 공개되면 import 재사용이고, 아니면 primitive 소유를 다시 정한다. `export_target`은 PySide6를 import하지 않으므로 CLI에서 import해도 desktop 의존이 생기지 않는다(S3-N2) |
| **G-P12c**(`ui/content.py`) | GS-P03a는 G-P12c 공개 뒤에 한다. G-P12c Q4(세션 변경 시 패널 비움)는 TR-02의 전제다. content `status` label의 삭제 안내 문구 체계를 맞춘다 |
| **G-P09a/G-P09b** | GS-P03c는 별도 단위로 G-P09b 착수 전에 공개한다(decisions-r3). GD-P03-12 gate는 G-P09a 공개 뒤 구현 계약에서 고정한다 |
| **G-P09b**(`cli.py`·`ui/main.py`, `g09:388`) | **GS-P03b는 G-P09b 착수 전에 공개한다**(S2-5). G-P09b가 `cli._export`를 reader 수명에 연결하면(`g09:356`) GS-P03b의 CE-EXPORT seam·RE 행·RE-02(`export_selected`)가 G-P09b의 회귀가 된다. c도 G-P09b보다 먼저 공개되므로 **GS-P03c 10행**(특히 CE-EXPORT-TYPE의 `_export` seam, `cli.py:216`)도 G-P09b의 회귀다(S3-N4). G-P09b는 그 행들을 깨지 않거나, 깬다면 자기 계약에 적응을 넣는다 |
| **GS-P10**(UI→app 경계, 공개 exporter, `s3-bundle-plan.md:67`) | GS-P03b의 GUI RE 행은 `export_selected`의 공개 호출로 구동한다. GS-P10이 `cli._export` 사용을 공개 exporter로 바꾸면 그 행의 seam을 GS-P10이 적응한다 |
| **GS-P01a/b/c, OBS1-FIX, X1-tick-fix**(`ui/main.py`) | 쓰기 겹침은 0이다. GS-P03b의 CR GUI·RE GUI 행은 `main.py` 동작을 **읽는다**. 표시 문구가 아니라 파일 시스템·spy 결과를 단언한다. GS-P03a는 DesktopAI lane이므로 결과 형 조건(C-A8)을 GS-P01c α-M과 따로 둔다 |
| **U2·AUDIT·RECEIPT-02·G1U** | 쓰기 겹침 0 |

## 8. 범위 밖 관찰과 결함 인계

- **DEF-P03-1(S3 결함, 보류 기록, owner root).**
  - GUI `run(None)`은 빈 `LOCALAPPDATA`에서 cwd 상대 root `Recoryn`을 쓴다.
  - 이는 `device_policy.user_location`의 "사용 불가, cwd 금지" 원칙과 어긋난다.
  - 이 계약은 고치지 않는다. 그 분기는 CR 분모에도 넣지 않는다(결함을 현행 고정하지 않는다).
  - root 판정(decisions-r3): owner는 root이고, GS-P03b 뒤 자기 단위로 잡는다. 그 단위가 원인 수정과 원 반례를 함께 갖는다.
- **OBS-P03-1.** GUI 오디오 export 성공 문구에 절대 경로가 나온다(`main.py:1000`). 사용자가 고른 경로라 정보 노출은 아니다. 접근성·길이는 G-P12와 조율한다.
- **OBS-P03-2.** `_output_directory`는 드라이브 종류·ADS·장치 이름을 검사하지 않는다. G-P10이 유지하기로 했으므로 바꾸지 않는다. `export_target` 재사용은 G-P10이 정한다.
- **OBS-P03-3.** GUI와 CLI의 "없음" 대체값이 다르다(`~/Recoryn` 대 `~/.local/share/recoryn`). 통일은 데이터 위치 이행 결정이다. CR-04·05가 현행을 고정하므로, 통일하는 단위가 그 행을 적응한다.
- **OBS-P03-4.** `_safe.atomic_json`은 `os.replace`라 no-replace 게시에 쓸 수 없다. 바꾸지 않는다.
- **OBS-P03-5.** `cli main`의 `gui` 분기는 `try` 밖이다. `launch`의 ImportError 밖 예외는 traceback을 낼 수 있다(GD-P03-10b A, [추론]).

## 9. 미검증·한계

- 이 r4도 정적 읽기만 했다. pytest·probe·변이 실행은 0이다.
- 다음은 실장비나 실행으로 확인하지 못했다.
  - Qt 네이티브 저장 dialog의 실제 덮어쓰기 확인과 확장자 부착
  - 볼륨 종류별 rename 의미(no-replace 보장)
  - OneDrive 자리표시자 폴더의 reparse 노출
  - dialog 중 실제 tick·`load` 발생과 `:954` TypeError
  - 집합 밖 예외의 실제 traceback
  - Windows `time_ns` 해상도
- G-P09·G-P10의 최종 API, G-P12c 최종 범위, G-P14 개정본은 아직 정해지지 않았다. 각 단위의 구현 계약에서 행 번호와 seam을 다시 고정한다.
- 미추적 `docs/testing/g10-export-split-cases.md`와 `g14-retention-diagnostics-cases.md`는 읽기만 했다.
