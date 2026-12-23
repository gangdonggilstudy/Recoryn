# GS-P03 안전한 전사 export와 CLI 출력 회귀 — 계약 초안 r1

상태: **초안(DRAFT)**. 제품·시험 코드 변경은 0이다.
- 작성: rcy-claude-pb(w5:pB, root 배정 r20). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- 경우의 수는 [cases-draft.md](cases-draft.md)에 있다.
- 근거 조사(이 세션의 하위 에이전트 2개, 결론은 내가 원문으로 다시 확인함): `research/code-facts.md`, `research/policy-facts.md`.

**기준.** 행 번호는 main `ddbb909` 기준이다. s3 계획과 원 지적에 적힌 행 번호는 옛 기준이다. 대응은 다음과 같다.
- `content.py:375/386/392` → `:944/952/958`
- `cli.py:420` → `:464-474`

## 0. 근거와 요구

| 출처 | 요구 |
| --- | --- |
| `docs/implementation/s3-bundle-plan.md:27` G01BR-15 | 사용자 선택 경로의 공통 검증이 없다. dialog의 덮어쓰기 확인 뒤 실제 `x` 모드가 실패한다. 경로·재분석·라이브러리 내부·기존 파일·실패 원자성 시험이 필요하다. 기존 파일 기본 거부와 명시 교체 중 계약을 먼저 정한다 |
| `s3-bundle-plan.md:22` GF-18 잔여 | default root 분기, 오디오의 서로 다른 대상 반복 export, 일반 CLI 오류 출력 전체 |
| `s3-bundle-plan.md:60` §4 P03 | app의 안전 export 대상·명령 모듈, `ui/content.py`·`cli.py` 연결, 실제 dialog 경로 UI 시험과 CLI·export e2e 시험. 공통 경로 검증 모듈 변경은 필요성을 확인한 뒤 승인받는다. G-P12 뒤에 하고, G-P09 경로 정책·G-P10 완료 marker와 대조해 exporter를 중복으로 만들지 않는다 |
| `s3-bundle-plan.md:79` §5 | P03은 export 경로만 맡는다. 같은 API를 이중으로 추가하지 않는다 |
| `s3-bundle-plan.md:88` §6-4 | 기존 파일 정책은 계약 단계에서 승인한다 |
| `build/d06-onboarding/next-wave-survey.md:202-214` §3-8 | 위와 같다. 선행 G-P12c, `cli.py`는 G-P10 11파일과 겹친다 |

## 1. 현재 사실(ddbb909, 직접 확인)

### 1.1 전사 GUI export(`src/recoryn/ui/content.py:941-961`)

- `QFileDialog.getSaveFileName`(`:944-949`)의 결과 문자열을 `Path`로 만들어(`:952`) **검증 없이** `path.open("x", encoding="utf-8", newline="\n")`로 최종 이름에 직접 쓴다(`:956-959`).
  - UNC, `\\?\`·`\\.\`, ADS(`a.srt:s`), 장치 이름, 링크·junction 조상, 라이브러리 내부가 모두 통과한다.
- **형식:** 확장자만으로 정한다(`:953`). dialog에서 고른 필터(`chosen`)는 버린다. 미지원 형식이면 store가 `ValidationError("UNSUPPORTED_TRANSCRIPT_EXPORT")`를 낸다(`content/store.py:1080-1081`). 이 검사는 파일을 만들기 전에 일어난다.
- **기존 파일:** Qt 저장 dialog의 기본 덮어쓰기 확인으로 사용자가 "예"를 골라도 `x` 모드가 `FileExistsError`로 실패한다(G01BR-15).
- **원자성:** 임시 파일·rename·fsync가 없다. 쓰기 중 실패하면 부분 파일이 최종 이름에 남는다.
- **실패 표시:** `failed` 콜백이 없다. 그래서 Task 공통 규칙(`ui/tasks.py:72-84`)이 `OPERATION_FAILED_MEDIA_PRESERVED`로 바꾸고, `ai_bridge.py:432`가 "AI 작업 중단: … · 원본은 보존됩니다."로 표시한다.
- **AI lane 거절:** AI lane이 바쁘면 `operation()`이 `False`를 돌려주고(`ai_bridge.py:381-382`) 아무 안내도 하지 않는다(`content.py:961`).
- **revision 시점:** revision은 dialog가 닫힌 **뒤**에 `self.revision`에서 읽는다(`:954`). poll `load`가 dialog 동안 revision을 바꿀 수 있는지는 미검증이다.
- **삭제 권위:** 본문은 `store.transcript`→`_load`→`_live`로 읽는다. 읽는 시점의 삭제 의도는 거부하지만, 읽은 뒤 쓰기 전에 생긴 의도는 막지 않는다(`content/store.py:437-454`).
- **시험:** 전사 GUI export 시험은 0건이다(`getSaveFileName`, `panel.export(` 0건). store 수준 형식 oracle은 `tests/unit/test_content.py:107-130`에 있다.

### 1.2 오디오 export(`src/recoryn/cli.py:192-287`, GUI `src/recoryn/ui/main.py:985-1001`)

- `_output_directory`(`:192-209`)가 거부하는 것: UNC 문자열, `lstat` 조상 링크·reparse, `resolve` 뒤 라이브러리 내부. 그 뒤 `mkdir(parents=True, exist_ok=False)`로 새 폴더만 허용한다.
  - 드라이브 종류, ADS, 장치 이름, 생성 뒤 재확인은 하지 않는다.
  - UNC·링크 거부 분기를 직접 고정하는 시험은 0건이다.
- 완료 marker는 `export.json`이다(`:282-287`, `"x"`로 직접 쓰고 fsync). 실패하면 marker 없이 부분 폴더가 남는다(`tests/e2e/test_health_export.py:75-90`).
- GUI는 private `cli._export`를 그대로 부른다(`main.py:995-997`). 대상 이름에 `time.time_ns()`를 붙여 매번 새 폴더를 만들고(`:992`), 성공 문구에 절대 경로를 보인다(`:1000`).
- **반복 export:** 같은 대상 재실행이 거부되는 것은 시험이 있다(`tests/e2e/test_cli.py:53`, `tests/integration/test_app_service.py:249-253`). 서로 다른 대상 두 곳의 결과 동일성은 시험이 없다(GF-18).

### 1.3 CLI 기본 root와 오류 출력

- **CLI 기본 root:** `_default_root`(`cli.py:21-23`)는 `LOCALAPPDATA`가 있으면 `LOCALAPPDATA/Recoryn`이고, 없거나 빈 문자열이면 `~/.local/share/recoryn`이다.
- **GUI 기본 root:** `run(None)`(`main.py:1508-1512`)은 `Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "Recoryn"`이다.
  - 변수가 없으면 `~/Recoryn`이다.
  - 빈 문자열이면 [추론] 상대 경로 `Recoryn`(cwd 기준)이 된다.
  - 두 진입점의 대체값이 다르다.
  - 시험에 `_default_root` 호출은 0건이고, 모든 CLI 시험이 `--root`를 명시한다(GF-18).
- **오류 payload:** `main`의 `except (ValueError, RuntimeError, OSError, sqlite3.Error, KeyError)`(`cli.py:464-474`)는 `{"error": 예외 타입 이름, "message": "Operation failed; media preserved"}`를 출력한다.
  - `code`는 삭제·finalize·recover·`list --unfinished`에만 붙는다.
  - 집합 밖 예외(예: `TypeError`, `wave.Error`)는 잡히지 않는다. [추론] 그러면 traceback이 stderr로 나가고, 경로나 메시지가 그대로 노출될 수 있다.
  - 출력 canary(경로·traceback·주입 문자열 부재) 단언은 삭제 계열의 stdout에만 있다(`tests/e2e/test_cli_pending_deletions.py:202-204`).

### 1.4 관련 정책·선행(대조 결과)

- **G-P10(APPROVED, `docs/collaboration/assignments.md:526`, 미추적 `docs/testing/g10-export-split-cases.md` 읽기만):**
  - 11파일 = 신규 `src/recoryn/app/export.py`·`src/recoryn/audio/wav.py`, 기존 `cli.py`·`storage/library.py`, 신규 시험 6, 문서 1(`g10:207-214`).
  - `_output_directory`의 새 폴더·덮어쓰기 금지·UNC·재분석·root 내부 거부를 유지한다(`g10:101`).
  - 모든 출력 확정 뒤에만 `export.json`을 **새 이름만 허용하는 원자 게시**로 쓴다. Windows에서 대상이 있으면 실패하는 rename을 쓴다(`g10:107`). 실패하면 marker 없이 부분 파일이 새 출력 폴더 안에 남는다(`g10:108`).
  - 파일명은 `track-NNNN-epoch-NNNN-part-NNNNNN.wav`, index는 schema v2로 바뀐다(`g10:58`, `:72`).
- **G-P09(backup/import, `docs/testing/g09-migration-backup-cases.md:94`, `:97`, `:356`):**
  - backup 대상은 root 밖 사용자 지정 로컬 **새** 디렉터리다. 포함 관계, 기존 디렉터리, 재분석, hardlink, UNC, 네트워크·동기화 위치는 거부한다.
  - 같은 볼륨 staging에 쓴 뒤 새 이름으로 게시하고, `backup.json`이 마지막 marker다.
  - 유지보수는 내보내기 입장도 막는다(`:70`). G-P09b가 `cli._export`를 reader 수명에 연결한다(`:356`).
  - `cli.py`는 G-P09b 15파일(`:388`)에도 있다.
- **G-P14b(미추적 `g14-retention-diagnostics-cases.md`, 읽기만):** `cli.py`를 포함하고(`:309`), 진단 export에 "새 로컬 파일, no-replace 원자 게시"라는 자체 정책을 적었다(`:151`).
- **공통 export 대상 경로 모듈은 없고 계획도 없다.** 비슷한 검사가 다섯 곳에 따로 있다.
  - `cli._output_directory`
  - `storage/_safe.py`: `check_path` `:114`, O_EXCL `open_file` `:155-157`, `atomic_json` `:192-207`. `atomic_json`은 `os.replace`로 덮어쓴다.
  - `security/_core.py`
  - `models/_artifact_io.local_path`(`:213-232`): UNC·`\\?\`·비절대·ADS·드라이브 종류·링크를 거부한다. 지금 가장 엄격한 사용자 경로 helper다.
  - `app/device_policy.py`
- **G-P12c:** p8이 진단을 마치고 범위 초안 단계다(`build/g-p12c/report.md`). `content.py`의 slot 경계와 load를 고치고, `export()`는 범위 밖이라고 명시했다. 같은 파일이므로 직렬로 진행한다.
- **`cli.py` 직렬 사슬:** G-P09a → G-P09b → G-P10 → G-P14b(`assignments.md:526`)이고 모두 `cli.py`를 쓴다.

## 2. 불변식

- **I1 원본 보존:** export는 라이브러리 원본·DB·journal을 바꾸지 않는다. 대상이 라이브러리 안이면 쓰기 전에 거부한다.
- **I2 사용자 파일 보존:** 기존 사용자 파일을 덮어쓰거나 지우지 않는다(GD-P03-01 권고 A). 실패한 export는 이 export가 만든 임시 파일만 정리한다.
- **I3 원자 완료:** 완료 표시("전사 내보내기를 완료했습니다.")는 최종 이름 게시가 성공한 뒤에만 나온다. 최종 이름에는 완전한 bytes만 나타난다.
- **I4 닫힌 표시:** 실패 표시와 CLI 출력에 예외 문자열, 경로, 비밀, traceback이 나오지 않는다. 닫힌 code와 고정 문구만 쓴다.
- **I5 이중 구현 금지:** 경로 정책은 한 곳에서 정한다. G-P10의 출력·분할·marker와 G-P09의 backup 게시를 다시 구현하지 않는다.
- **I6 삭제 권위:** 삭제 의도가 있는 세션의 전사는 게시하지 않는다(GD-P03-07).

## 3. 계약(권고안 기준)

### 3.1 GS-P03a 전사 export 대상과 게시

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-T1 | 새 app 모듈 `src/recoryn/app/export_target.py`(이름은 GD-P03-02)가 사용자 선택 **파일** 대상을 판정한다. 규칙은 `models/_artifact_io.local_path`와 같은 순서다: 문자열 판정(UNC·`\\?\`·`\\.\`·비절대·ADS) → 드라이브 종류 → 조상 링크·reparse → 라이브러리 root 포함 → 장치 이름·끝 점/공백 → 부모 존재·디렉터리 → 대상 부재 | 거부는 `ExportTargetError(code)`이고 code는 닫힌 집합이다: `EXPORT_TARGET_UNSAFE`, `EXPORT_TARGET_INSIDE_LIBRARY`, `EXPORT_TARGET_EXISTS`, `EXPORT_TARGET_UNSUPPORTED_FORMAT`. 판정 중 파일 시스템 쓰기는 0이다 |
| C-T2 | 기존 파일은 기본 거부한다(GD-P03-01 A). dialog에는 `DontConfirmOverwrite`를 줘서 "확인 뒤 실패" 모순을 없앤다 | 기존 파일 bytes와 mtime이 불변이다. 결과 표시는 `EXPORT_TARGET_EXISTS` 문구이고, 사용자가 다른 이름을 고르면 성공한다 |
| C-T3 | 게시: 같은 디렉터리에 고유 임시 파일을 O_EXCL로 만든다 → 전체 bytes를 쓴다 → flush·fsync → **대상이 있으면 실패하는** 원자 게시(Windows `os.rename`, GD-P03-03) | 게시 전 어떤 실패도 최종 이름을 만들지 않는다. 이 export가 만든 임시 파일은 identity 확인 뒤 지운다(실패하면 남은 이름을 결과에 기록). 다른 파일은 건드리지 않는다 |
| C-T4 | 형식: 확장자가 `srt`·`vtt`·`txt`·`json`(대소문자 무시)이면 그것을 쓴다. 확장자가 없으면 고른 필터의 확장자를 붙인다. 그 밖이면 거부한다(GD-P03-05) | bytes는 고정 손 전사의 손 literal과 정확히 같다(UTF-8, LF, BOM 없음) |
| C-T5 | revision은 클릭 시점(dialog 전)의 `revision_id`를 고정한다. dialog 동안 표시 revision이 바뀌어도 그 id를 export한다(GD-P03-06) | export 파일은 클릭 시점 revision의 bytes다 |
| C-T6 | 게시 직전에 삭제 권위를 다시 확인한다(store의 같은 `_live` 계약). 의도가 있으면 게시하지 않고 임시 파일을 지운다(GD-P03-07) | 최종 이름 0, 표시는 삭제 중 문구 |
| C-T7 | 실패는 worker가 잡아 결과로 돌려준다(GS-P01c의 α-M과 같은 형식). 패널은 닫힌 code를 손 문구로 `self.status`에 쓴다. `ui/tasks.py`의 `SAFE_CODES`는 바꾸지 않는다(GD-P03-08) | "AI 작업 중단"으로 표시하지 않는다. 예외 문자열 노출 0 |
| C-T8 | AI lane이 바쁘면 거절을 안내한다 | `self.status` = "다른 AI 작업이 끝난 뒤 다시 내보내세요."(문구는 구현 계약에서 고정), 파일 0 |

### 3.2 GS-P03b CLI·오디오 export 회귀

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-C1 | CLI `_default_root`의 세 분기(설정, 없음, 빈 문자열)를 시험으로 고정한다. 동작은 바꾸지 않는다 | 손 literal 경로. root 미노출 |
| C-C2 | GUI `run(None)`의 기본 root(설정, 없음)를 시험으로 고정한다. 빈 문자열 분기는 관찰로 넘긴다(GD-P03-09). `ui/main.py`는 바꾸지 않는다 | 손 literal 경로 |
| C-C3 | CLI 오류 출력 canary: 명령마다 잡히는 예외 5종에 canary 문자열(경로·토큰)을 넣는다 | stdout·stderr 모두 canary 0, "Traceback" 0. payload 키 집합과 `error` 이름, 명령별 `code` 유무, 종료 코드 1이 손 표와 같다 |
| C-C4 | 집합 밖 예외의 처리(GD-P03-10) | 권고 A: 최상위에서 `Exception`을 잡아 `{"error": "INTERNAL_ERROR", "message": "Operation failed; media preserved"}`, 종료 코드 1, traceback 0 |
| C-C5 | 오디오 반복 export: 같은 세션을 서로 다른 새 대상 두 곳에 export한다 | 두 결과의 (상대 경로 → bytes sha256) 사상이 같고 `export.json` bytes도 같다. 원본 불변. G-P10과 충돌하지 않도록 v1 파일명과 schema를 직접 단언하지 않는다 |
| C-C6 | 같은 대상 재export와 거부 분기(UNC, 링크 조상)를 고정한다 | 두 번째 시도는 거부되고 첫 결과 bytes는 불변이다. UNC·링크는 폴더를 만들기 전에 거부되고 출력 canary는 0이다 |

## 4. 결정 요청(GD-P03-NN)

| ID | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- |
| GD-P03-01 | 기존 파일 정책(§6-4) | **A 기본 거부**(dialog 덮어쓰기 확인 끔, `EXPORT_TARGET_EXISTS`) / B 명시 원자 교체(확인 뒤 같은 디렉터리 임시 → `os.replace`) / C dialog 확인 유지 + 거부(현행 모순) | **A.** G-P09 backup, G-P10 export, G-P14b 진단 export가 모두 "덮어쓰기 없음, no-replace 게시"를 택했으므로 같은 원칙을 따른다. B는 사용자 문서를 잃을 위험과 hardlink·권한·ACL 보존 문제가 있고, 교체 의미를 따로 시험해야 한다. 교체 UX가 필요하면 별도 결정으로 한다 |
| GD-P03-02 | 경로 정책의 위치 | **A 새 `src/recoryn/app/export_target.py`**(파일 대상 판정 + no-replace 게시 primitive). G-P10 `app/export.py`와 이름 충돌 0 / B G-P10의 `app/export.py` 안(G-P10 뒤로 밀림) / C `models/_artifact_io.local_path` 일반화(다른 소유 단위 파일 수정) / D content.py 안 지역 구현 | **A.** 규칙은 `local_path`와 같은 순서로 하되, 그 파일은 바꾸지 않는다. G-P10·G-P09b·G-P14b가 나중에 이 모듈을 재사용할지는 각 계약이 정한다. 이 단위는 `cli._output_directory`를 바꾸지 않는다(이중 수정 방지) |
| GD-P03-03 | no-replace 게시 primitive | **A `os.rename`(Windows는 대상이 있으면 실패)** + 게시 뒤 identity 확인 / B `os.link` + 임시 unlink / C O_EXCL로 최종 이름에 직접 쓰기(현행, 비원자) | **A.** G-P10 `g10:107`과 같다. POSIX에서 rename이 덮어쓰는 차이는 Windows 전용 제품이라 범위 밖으로 적되, 시험은 Windows에서 돈다. [미검증] 볼륨 종류별 rename 의미 |
| GD-P03-04 | 동기화 폴더(OneDrive 등) 허용 | **A 허용**(드라이브 종류가 로컬 고정이면 허용, 재분석 조상만 거부) / B G-P09처럼 거부 | **A.** 전사 export는 사용자 문서라 문서 폴더가 동기화 위치인 경우가 흔하다. backup의 무결성 이유가 여기에는 해당하지 않는다. [미검증] OneDrive 폴더의 reparse 속성 |
| GD-P03-05 | 형식 선택 | **A 확장자 우선, 없으면 필터 확장자 부착, 미지원은 거부** / B 필터 우선 / C 현행(확장자만, 필터 무시) | **A** |
| GD-P03-06 | revision 고정 시점 | **A 클릭 시점** / B dialog 닫힘 시점(현행) | **A.** 사용자가 본 버전을 내보낸다 |
| GD-P03-07 | 게시 직전 삭제 권위 재확인 | **A 재확인**(G-P10의 "완료 직전 권위"와 같음) / B 읽기 시점만(현행) | **A** |
| GD-P03-08 | 실패 표시 경로 | **A worker가 잡아 결과로 반환, 패널이 닫힌 문구 표시(`tasks.py` 불변)** / B `SAFE_CODES`에 code 추가(`tasks.py` 수정, GS-P01c GD-09와 충돌) | **A** |
| GD-P03-09 | GUI 기본 root(빈 `LOCALAPPDATA`의 상대 경로, CLI와 다른 대체값) | **A 이 단위는 기록만**(시험으로 현재 분기 고정, `ui/main.py` 소유 단위에 관찰 전달) / B 공통 기본 root 함수로 통일(기존 사용자 데이터 위치 변경 위험, 이행 결정 필요) | **A.** `ui/main.py`는 GS-P01b/c와 직렬이고, 기본 root 변경은 데이터 이행 결정이다 |
| GD-P03-10 | CLI 집합 밖 예외 | **A `cli.main` 최상위 catch-all(`INTERNAL_ERROR`, traceback 0)** / B 현행 유지와 관찰 기록 / C G-P10에 넘김 | **A.** 다만 `cli.py`는 G-P09a→G-P09b→G-P10→G-P14b 사슬에 있다. 이 hunk(최상위 except 한 곳)를 GS-P03b로 앞서 넣을지, 그 사슬의 다음 단위에 합칠지는 root가 정한다(GD-P03-11) |
| GD-P03-11 | 단위 분할과 순서 | **A 둘로 나눈다.** GS-P03a(`app/export_target.py` 신규, `ui/content.py`, 신규 UI·unit 시험, 사례 문서)는 G-P12c 공개 뒤에 한다. GS-P03b(신규 CLI e2e 시험 + GD-P03-10 hunk)는 `cli.py` 사슬 안 자리를 root가 정한다. hunk 없이 시험만이면 언제든 가능하다 / B 한 단위로 G-P12c와 G-P10 뒤 | **A.** a는 `cli.py`와 겹치지 않고 b는 `content.py`와 겹치지 않는다 |
| GD-P03-12 | 유지보수 gate | **A G-P09a가 공개되면 전사 export도 같은 입장 gate를 지난다**(구현 계약에서 API 재고정) / B 무시 | **A.** HEAD에는 gate가 없다. G-P09a 공개 전이면 사실로만 기록한다 |

## 5. 파일과 선행

| 단위 | 수정 파일(권고안) | 선행·직렬 |
| --- | --- | --- |
| GS-P03a | 신규 `src/recoryn/app/export_target.py`, `src/recoryn/ui/content.py`(`export()`만), 신규 `tests/unit/test_export_target.py`, 신규 `tests/ui/test_transcript_export_ui.py`, 신규 `docs/testing/gs-p03a-transcript-export-cases.md` | G-P12c 공개 뒤(같은 `content.py`). G-P09a 공개 여부에 따라 GD-P03-12 |
| GS-P03b | 신규 `tests/e2e/test_cli_output_regressions.py`, 신규 `docs/testing/gs-p03b-cli-output-cases.md`. GD-P03-10 A이면 `src/recoryn/cli.py`(최상위 except 한 곳) | `cli.py`를 쓰면 G-P09a→G-P09b→G-P10→G-P14b 사슬 안 자리(GD-P03-11). 시험만이면 독립이다. G-P10이 파일명·schema를 바꾸므로 C-C5는 관계 oracle만 쓴다 |

- **바꾸지 않는 파일:** `cli._output_directory`(G-P10 유지), `ui/main.py`(GS-P01 직렬), `ui/tasks.py`(GS-P01c GD-09), `models/_artifact_io.py`, `storage/_safe.py`, U2 동결 파일.
- **충돌 대조:**
  - U2·AUDIT·RECEIPT-02·G1U·GS-P01과 겹치는 파일은 0이다.
  - `content.py`는 G-P12c와, `cli.py`는 G-P09b·G-P10·G-P14b와 겹친다(위 순서 조건).
  - 배정표에 GS-P03 행은 아직 없다.

## 6. 범위 밖 관찰

- **OBS-P03-1:** GUI 오디오 export 성공 문구에 절대 경로가 그대로 나온다(`main.py:1000`). 사용자 선택 경로이므로 정보 노출은 아니다. 접근성·길이 문제는 G-P12와 조율한다.
- **OBS-P03-2:** `_output_directory`는 드라이브 종류·ADS·장치 이름을 검사하지 않는다. G-P10이 유지하기로 했으므로 이 단위는 바꾸지 않는다. G-P10이 `export_target`의 디렉터리 판정을 재사용할지 정하도록 넘긴다.
- **OBS-P03-3:** GUI 빈 `LOCALAPPDATA`의 cwd 상대 root(GD-P03-09)
- **OBS-P03-4:** `_safe.atomic_json`은 `os.replace`라 no-replace 게시에 쓸 수 없다. 이 단위는 그 함수를 바꾸지 않는다.

## 7. 미검증·한계

- 정적 읽기만 했다. 실행 0이다.
- 다음은 확인하지 못했다.
  - Qt 네이티브 저장 dialog의 실제 덮어쓰기 확인·확장자 부착 동작
  - 볼륨 종류별 rename 의미
  - OneDrive 폴더 속성
  - 빈 `LOCALAPPDATA` GUI 경로
  - 집합 밖 예외가 실제로 traceback을 내는지
  - dialog 동안 poll `load`의 revision 변경
- G-P09·G-P10의 최종 API, G-P12c 최종 범위, G-P14 개정본은 아직 정해지지 않았다. 구현 계약에서 다시 고정한다.
- 미추적 `docs/testing/g10-export-split-cases.md`와 `g14-retention-diagnostics-cases.md`는 읽기만 했다.
