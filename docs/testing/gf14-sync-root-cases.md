# GF-14 동기화 폴더 거부 — 경우의 수(봉인)

- **단위:** 활성 저장소 루트가 네트워크·동기화 폴더면 `Library`를 열지 않는다(`docs/architecture-v1.md:124`)
- **계약:** C3 r3(`build/c3-gf/r3/gf14-contract-draft.md` `1559423470ac990d`, 경우의 수 `ca1345dcf6aea2d6`). 판정 r1(거부만), r2(S3-3·4·5), r3(관찰 다섯 반영, 구현)
- **구현:** rcy-claude-pa
- **기준:** main `204a880f`
- **봉인:** 이 문서는 제품·시험 코드를 고치기 전에 봉인했다(`build/gf-14/impl/case-space-seal.txt`). 봉인 뒤 바꾸는 것은 추록으로만 한다.

## 1. 설계(계약 r3를 구현 이름으로)

### 1.1 함수와 순서(`src/recoryn/storage/_safe.py`)

- `class StorageRootRejected(ValidationError)`
  - 속성: `reason`(닫힌 값 넷), `evidence`(K 증거 kind 또는 None)
  - `args`는 영문 고정 문구다. 기존 거부 셋은 지금 문구를 그대로 쓰고, 동기화는 `"Sync folder roots are not supported"`다.
- `active_store_root(root, *, probe=None) -> Path` 순서:
  1. 문자열이 `\\`·`//`로 시작 → `STORAGE_ROOT_NETWORK`("UNC and device namespace roots are not supported")
  2. (win32) `_drive_type(anchor)`
     - 4 → `STORAGE_ROOT_NETWORK`
     - 0·1 → `STORAGE_ROOT_DRIVE_UNAVAILABLE`(둘 다 "Unknown or network drive roots are not supported")
  3. (win32) `sync_evidence(path, probe or _default_probe())`가 kind를 내면 → `STORAGE_ROOT_SYNC_FOLDER`
  4. `check_path(path)`의 `ValidationError` → `STORAGE_ROOT_LINK`(원래 문구 그대로)
- `root_path`(모델 저장소 여섯 곳)는 동작·문구가 지금과 같다. 판별 1·2는 helper(`_drive_type`)를 함께 쓴다. `_drive_type`은 호출 때마다 `ctypes.windll.kernel32.GetDriveTypeW`를 읽는다(기존 시험의 patch 자리).
- `Library.__init__`(`library.py:264`)만 `active_store_root(root)`를 부른다. 이 자리는 `mkdir(self.root)`(`:331`)보다 앞이다.

### 1.2 판별 `sync_evidence(path, probe) -> str | None`(경로 규칙은 `ntpath`)

- **기준 경로:**
  - 가장 가까운 존재 상위 A를 찾는다(`probe.exists`).
  - A를 `probe.final_path(A)`(없으면 A)로 푼다. 그 아래 남은 구성요소를 붙인다.
- **비교:** `ntpath.normcase(ntpath.normpath(x))`를 `\`로 나눈 구성요소 열에서 앞부분이 같은지 본다(같음 또는 그 아래).
- **판별 순서(먼저 걸리는 kind):**
  - **K1:** `probe.sync_root(A) == "UNDER"` → `CLOUD_FILES_SYNC_ROOT`. `NOT_UNDER`·`ERROR`·`UNAVAILABLE`은 증거 없음이다.
  - **K2:** 존재하는 구성요소(A와 그 상위)의 `probe.attributes`에 `0x1000 | 0x40000 | 0x80000 | 0x100000 | 0x400000` 중 하나가 있으면 → `CLOUD_PLACEHOLDER_ATTRIBUTE`. `0x400`(reparse)은 세지 않는다.
  - **K3:** 후보 폴더 = 환경 변수 `OneDrive`·`OneDriveConsumer`·`OneDriveCommercial`(빈 값 제외) + `probe.registry_folders()`의 앞 32개
    - 후보 폴더가 존재해야 한다.
    - 클라이언트 실행 파일 `%LOCALAPPDATA%\Microsoft\OneDrive\OneDrive.exe` 또는 `%ProgramFiles%\Microsoft OneDrive\OneDrive.exe`가 존재해야 한다.
    - 루트가 그 폴더와 같거나 그 아래면 → `ONEDRIVE_FOLDER`
  - **K4:** `%APPDATA%\Dropbox\info.json`, `%LOCALAPPDATA%\Dropbox\info.json`을 `probe.read_file(path, 65536)`로 읽는다.
    - 65 536 바이트를 넘거나 읽지 못하면 증거 없음이다.
    - strict JSON 객체의 `personal.path`·`business.path`(문자열)가 대상이다.
    - 그 폴더와 `<폴더>\.dropbox`가 존재하고, 루트가 같거나 그 아래면 → `DROPBOX_FOLDER`
- **`SyncProbe`(주입점, 시험은 가짜):** `env(name)`, `registry_folders()`, `read_file(path, limit)`, `exists(path)`, `sync_root(path)`, `attributes(path)`, `final_path(path)`
  - 기본값 `_default_probe()`(win32)는 다음을 쓴다: `os.environ`, `winreg`(`HKCU\Software\Microsoft\OneDrive\Accounts\*\UserFolder`), 파일 읽기, `os.path.exists`, `cldapi.CfGetSyncRootInfoByPath`(S_OK → UNDER, `0x80070186` → NOT_UNDER, 그 밖 → ERROR, DLL·함수 없음 → UNAVAILABLE), `os.lstat().st_file_attributes`, `CreateFileW(FILE_READ_ATTRIBUTES, BACKUP_SEMANTICS)` + `GetFinalPathNameByHandleW`.
  - 판별은 네트워크·쓰기를 하지 않는다.

### 1.3 표시

- **문구 위치:** 새 모듈 `src/recoryn/app/storage_root.py`의 `STORAGE_ROOT_TEXT`와 `storage_root_text(reason)`이다.
  - 계약 §5는 `ui/content.py`를 문구 자리로 적었다. 그런데 CLI가 Qt 모듈을 import하면 안 되어 비 UI 모듈로 옮겼다(봉인 결정).
- **CLI(`cli.py` 오류 분기):** `StorageRootRejected`면 payload를 `{"error": "ValidationError", "message": "Operation failed; media preserved", "code": <reason>, "hint": <문구>}`로 둔다(`error` 고정, GS21b). 종료 코드는 1이다.
- **GUI(`ui/main.py` `run()`):** `Library` 생성의 `StorageRootRejected`를 잡아 `_show_root_rejection(문구)`(QMessageBox.critical)를 부르고 1을 돌려준다.
- **문구 literal**(제품 바이트):
  - `STORAGE_ROOT_SYNC_FOLDER`: 이 라이브러리 위치는 동기화 폴더(OneDrive·Dropbox 등) 안이라 열지 않았습니다. 이미 있는 녹음 파일은 그대로입니다. 옮기려면 먼저 동기화 앱에서 이 폴더의 파일이 모두 이 PC에 내려받아져 있는지(온라인 전용 파일이 없는지) 확인하고, Recoryn을 닫은 뒤 동기화되지 않는 로컬 폴더로 옮기세요. 지금은 앱 안에서 위치를 바꿀 수 없습니다. 다른 위치로 열려면 명령줄에서 recoryn --root <폴더> gui 명령을 쓰세요. 이 폴더를 동기화하지 않는데(로그아웃·연결 해제 뒤 남은 설정) 이 안내가 나오면, 같은 명령으로 다른 위치를 쓰세요.
  - `STORAGE_ROOT_NETWORK`: 네트워크 위치에는 녹음 라이브러리를 둘 수 없습니다. 이 PC의 로컬 디스크 폴더를 명령줄 recoryn --root <폴더> gui 명령으로 지정하세요.
  - `STORAGE_ROOT_DRIVE_UNAVAILABLE`: 라이브러리 위치의 드라이브를 찾을 수 없습니다(없는 드라이브 문자이거나 빠진 저장 장치일 수 있습니다). 드라이브를 다시 연결하거나, 명령줄 recoryn --root <폴더> gui 명령으로 다른 위치를 지정하세요.
  - `STORAGE_ROOT_LINK`: 링크나 특수 폴더 아래에는 녹음 라이브러리를 둘 수 없습니다. 일반 로컬 폴더를 명령줄 recoryn --root <폴더> gui 명령으로 지정하세요.
  - 계약 문구의 `recoryn --root <폴더> gui` 코드 표기는 제품 문구에서 백틱 없이 "… gui 명령"으로 쓴다.

### 1.4 바뀌는 파일

- `src/recoryn/storage/_safe.py`
- `src/recoryn/storage/library.py`(import 한 줄, `:264` 한 줄)
- `src/recoryn/app/storage_root.py`(새)
- `src/recoryn/cli.py`(오류 분기)
- `src/recoryn/ui/main.py`(`run`, `_show_root_rejection`)
- `tests/unit/test_gf14_sync_root.py`(새)
- 이 문서(새)
- `docs/validation-plan.md`(S05 행 하나)

`docs/implementation/v1-gap-plan.md` 상태 갱신은 공개 때 root 몫이다.

## 2. 가짜 probe의 literal 규약

- **기본 환경:** `LOCALAPPDATA = C:\Users\a\AppData\Local`, `APPDATA = C:\Users\a\AppData\Roaming`, `ProgramFiles = C:\Program Files`
- **존재 집합 기본:** `C:\`, `C:\Users`, `C:\Users\a`
- **기본값:**
  - `sync_root` = `NOT_UNDER`
  - `attributes` = 존재하면 `0x10`, 아니면 None
  - `final_path` = 존재하면 그대로
  - `read_file` = 표에 없으면 None
  - `registry_folders` = []
- **비교의 대소문자:** 표의 경로는 손으로 쓴 그대로이고, 대소문자 차이는 SY-10·SY-12에서만 둔다.
- **이 문서 경로 표기:** `OD = C:\Users\a\OneDrive`, `ODB = C:\Users\a\OneDrive - Contoso`, `DBX = C:\Users\a\Dropbox (Team)`, `EXE_L = C:\Users\a\AppData\Local\Microsoft\OneDrive\OneDrive.exe`, `EXE_P = C:\Program Files\Microsoft OneDrive\OneDrive.exe`

## 3. 명명 행(43, 판별 행은 `active_store_root`를 `_drive_type` → 3, `check_path` → 통과로 두고 부름. 행마다 손 literal)

### 3.1 기존 거부 보존과 reason 분리

| ID | 입력 | 기대 |
|---|---|---|
| SR-01 | `\\server\share\lib` | `STORAGE_ROOT_NETWORK`, args `("UNC and device namespace roots are not supported",)`, probe·`_drive_type`·`check_path` 호출 0 |
| SR-02 | `//server/share/lib` | SR-01과 같음 |
| SR-03a | 실제 tmp 루트, `GetDriveTypeW` 가짜 0과 1(2행) | `STORAGE_ROOT_DRIVE_UNAVAILABLE`, args "Unknown or network drive roots are not supported", probe 호출 0 |
| SR-03b | 같음, 4 | `STORAGE_ROOT_NETWORK`, 같은 args, probe 호출 0 |
| SR-04 | 같음, 2·3·6(3행), 가짜 probe 증거 없음 | `Library` 열림 |
| SR-05 | 실제 tmp 아래 junction(상위가 reparse) 루트, 증거 없음(가짜 probe가 실제 tmp의 `attributes`를 실제 lstat 값으로 줌) | `STORAGE_ROOT_LINK`, args "Links and reparse points are not supported" |
| SR-06 | SR-05 + K1 UNDER | `STORAGE_ROOT_SYNC_FOLDER` / `CLOUD_FILES_SYNC_ROOT`(순서 3 < 4) |
| SR-07 | `_safe.root_path(Path("//example.invalid/share/library"))`, `_default_probe` 기록 가짜 | 타입이 정확히 `ValidationError`, 같은 args, `_default_probe` 호출 0 |

### 3.2 판별 양성(거부)

| ID | 루트 | probe | 기대 kind |
|---|---|---|---|
| SY-01 | `OD\lib`(존재) | `sync_root(OD\lib)` = UNDER | `CLOUD_FILES_SYNC_ROOT` |
| SY-02 | `OD\new\lib`(없음, 존재 상위 `OD`) | `sync_root(OD)` = UNDER | `CLOUD_FILES_SYNC_ROOT` |
| SY-03 | `OD\lib`(존재) | `attributes(OD)` = 0x400010 | `CLOUD_PLACEHOLDER_ATTRIBUTE` |
| SY-04 | 같음 | `attributes(OD)` = 0x1010 / 0x40010 / 0x80010 / 0x100010(4행) | 같음 |
| SY-05 | `OD\lib`(존재) | `attributes(OD\lib)` = 0x80010(루트 자신) | 같음 |
| SY-06 | `OD` | env `OneDrive` = `OD`, `OD` 존재, `EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-07 | `ODB\x\lib` | env `OneDriveCommercial` = `ODB`, `ODB` 존재, `EXE_P` 존재 | `ONEDRIVE_FOLDER` |
| SY-08 | `ODB\lib` | registry = [`ODB`], `ODB` 존재, `EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-09 | `DBX\lib` | `C:\Users\a\AppData\Local\Dropbox\info.json` = `{"business": {"path": "C:\\Users\\a\\Dropbox (Team)"}}`, `DBX`·`DBX\.dropbox` 존재 | `DROPBOX_FOLDER` |
| SY-10 | `C:\USERS\A\OneDrive\lib` | env `OneDrive` = `C:\Users\a\onedrive`, 그 폴더 존재, `EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-11 | `X:\lib`(존재) | `final_path(X:\lib)` = `OD\lib`, env `OneDrive` = `OD`, `OD` 존재, `EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-12 | `C:\Users\a\ONEDRI~1\lib`(존재) | `final_path(그 경로)` = `OD\lib`, env `OneDrive` = `OD`, `OD`·`EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-13(남는 오탐 기록) | `OD\lib` | env `OneDrive` = `OD`, `OD`·`EXE_L` 존재, K1 NOT_UNDER | `ONEDRIVE_FOLDER` |

### 3.3 판별 음성(열림)

| ID | 루트 | probe | 기대 |
|---|---|---|---|
| SN-01 | `C:\Users\a\OneDriveBackup\lib` | env `OneDrive` = `OD`, `OD`·`EXE_L` 존재 | 열림(None) |
| SN-02 | `C:\Users\a` | 같음 | 열림 |
| SN-03 | `D:\OneDrive\lib` | 같음 | 열림 |
| SN-04 | `C:\Users\a\lib` | 기본값 | 열림 |
| SN-05 | `C:\Users\a\lib` | `sync_root` = UNAVAILABLE | 열림 |
| SN-06 | `C:\Users\a\lib` | `sync_root` = ERROR | 열림 |
| SN-07 | `DBX\lib` | `C:\Users\a\AppData\Local\Dropbox\info.json` = `b"{not json"`, `DBX`·`DBX\.dropbox` 존재 | 열림 |
| SN-08 | `DBX\lib` | 같은 info.json 내용 + 공백 채움으로 65 537 바이트, `DBX`·`.dropbox` 존재 | 열림(상한) |
| SN-09 | `C:\Users\a\Acct32\lib` | registry = `C:\Users\a\Acct0` … `C:\Users\a\Acct32`(33개), 모두 존재, `EXE_L` 존재 | 열림(앞 32개만, 33번째 `Acct32` 무시) |
| SN-10 | `C:\Users\a\lib` | env `OneDrive` = `""`, `EXE_L` 존재 | 열림 |
| SN-11 | `OD\lib` | env `OneDrive` = `OD`, `OD` 존재, `EXE_L`·`EXE_P` 없음 | 열림(SD-S6) |
| SN-12 | `DBX\lib` | SY-09의 info.json, `DBX` 존재, `.dropbox` 없음 | 열림(SD-S6) |
| SN-13 | `OD\lib` | env `OneDrive` = `OD`, `OD` 없음, `EXE_L` 존재 | 열림 |

### 3.4 곁 효과·표시·자원

| ID | 조건 | 기대 |
|---|---|---|
| SE-01 | 실제 tmp에 만든 라이브러리(한 번 열고 닫음), 가짜 probe가 그 루트를 K1 UNDER | `Library(루트)`가 `STORAGE_ROOT_SYNC_FOLDER`. 전후 파일 목록·크기·sha256·mtime_ns가 같다. lock·`-shm`·`-wal` 생성 0 |
| SE-02 | 실제 tmp 아래 없는 `new\lib`, 가짜 probe가 tmp를 K1 UNDER | 거부, `new` 생성 0 |
| SE-03 | `cli.main(["--root", 루트, "list"])`, 가짜 probe K1 UNDER | 종료 1. 표준 출력 JSON == `{"code": "STORAGE_ROOT_SYNC_FOLDER", "error": "ValidationError", "hint": <§1.3 동기화 문구>, "message": "Operation failed; media preserved"}`. 출력에 루트 경로 0 |
| SE-04 | `ui.main.run(루트)`, 가짜 probe K1 UNDER, `_show_root_rejection` 기록 가짜 | 반환 1. 기록 == [동기화 문구]. 성질: "내려받"이 "옮기"보다 먼저, "--root" 있음, "고르세요" 없음, 루트 경로 0 |
| SE-05 | SE-01~04 동안 로그 기록(DEBUG) | 루트 경로 문자열을 담은 기록 0 |
| SE-06 | (win32) 실제 `_default_probe()`, `socket.socket` 생성이 예외를 내게 patch, tmp 루트 | `active_store_root`가 돌아온다(socket 0) |
| SE-07 | 가짜 probe의 `read_file` 호출 기록(SY-09 입력) | 호출은 `C:\Users\a\AppData\Roaming\Dropbox\info.json`·`C:\Users\a\AppData\Local\Dropbox\info.json` 둘뿐 |
| SE-08 | CLI와 GUI, `GetDriveTypeW` 가짜 1 | `code` `STORAGE_ROOT_DRIVE_UNAVAILABLE`, 문구 == §1.3 드라이브 문구, "네트워크" 0 |
| SE-09 | CLI `//server/share/lib`, 그리고 CLI junction 루트 | `code` `STORAGE_ROOT_NETWORK`·`STORAGE_ROOT_LINK`, 문구 == §1.3 각 문구, 둘 다 "--root" 있음 |

- **실장비 연기 행 RD-01(win32, 자동):** 실제 `_default_probe()`로 tmp 루트를 연다. K1 결과값(UNDER 아님)을 측정으로 남긴다.

## 4. pairwise 손 표(24행, 7 인자 모든 값 쌍)

- **인자:** DT {LOCAL, UNAVAILABLE, REMOTE}, K1 {NOT_UNDER, UNDER, ERROR, UNAVAILABLE}, K2 {NONE, ANCESTOR(`C:\Users\a`에 0x400010), SELF(루트에 0x80010, 루트 존재)}, K3 {NONE, ENV_CLIENT, REGISTRY_CLIENT, ENV_NO_CLIENT}, K4 {NONE, PERSONAL_MARKER, BUSINESS_MARKER, PERSONAL_NO_MARKER}, REL {EQUAL, UNDER, PARENT, PREFIX_SIBLING, OTHER_DRIVE}, RP {NO, YES(`check_path`가 링크 거부)}
- **설정 폴더:** K3·K4는 `F = C:\Users\a\Sync`다. F는 존재한다.
- **REL별 루트:** EQUAL `F`, UNDER `F\lib\x`, PARENT `C:\Users\a`, PREFIX_SIBLING `C:\Users\a\SyncBackup\lib`, OTHER_DRIVE `D:\Sync\lib`
- **표 생성:** `build/gf-14/impl/tools/pairwise.py`가 greedy로 만들었다. 기대는 계약 결정 목록을 글로 옮긴 명세(제품 import 0)에서 한 번 계산해 아래 literal로 고정했다.
- **감사 node:** 모든 값 쌍 덮음, ID 중복 0

| ID | DT | K1 | K2 | K3 | K4 | REL | RP | 기대 reason | 기대 kind |
|---|---|---|---|---|---|---|---|---|---|
| GF14-PW-01 | LOCAL | NOT_UNDER | NONE | NONE | NONE | EQUAL | NO | OPEN | — |
| GF14-PW-02 | LOCAL | UNDER | ANCESTOR | ENV_CLIENT | PERSONAL_MARKER | UNDER | YES | STORAGE_ROOT_SYNC_FOLDER | CLOUD_FILES_SYNC_ROOT |
| GF14-PW-03 | UNAVAILABLE | NOT_UNDER | SELF | REGISTRY_CLIENT | BUSINESS_MARKER | PARENT | YES | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-04 | UNAVAILABLE | ERROR | ANCESTOR | ENV_NO_CLIENT | PERSONAL_NO_MARKER | PREFIX_SIBLING | NO | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-05 | REMOTE | UNAVAILABLE | NONE | NONE | PERSONAL_NO_MARKER | OTHER_DRIVE | YES | STORAGE_ROOT_NETWORK | — |
| GF14-PW-06 | REMOTE | UNDER | SELF | ENV_CLIENT | NONE | PARENT | NO | STORAGE_ROOT_NETWORK | — |
| GF14-PW-07 | LOCAL | ERROR | SELF | REGISTRY_CLIENT | PERSONAL_MARKER | OTHER_DRIVE | NO | STORAGE_ROOT_SYNC_FOLDER | CLOUD_PLACEHOLDER_ATTRIBUTE |
| GF14-PW-08 | LOCAL | UNAVAILABLE | NONE | ENV_NO_CLIENT | BUSINESS_MARKER | UNDER | NO | STORAGE_ROOT_SYNC_FOLDER | DROPBOX_FOLDER |
| GF14-PW-09 | UNAVAILABLE | UNAVAILABLE | ANCESTOR | REGISTRY_CLIENT | NONE | EQUAL | YES | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-10 | UNAVAILABLE | UNDER | NONE | NONE | PERSONAL_MARKER | PREFIX_SIBLING | YES | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-11 | REMOTE | NOT_UNDER | ANCESTOR | ENV_NO_CLIENT | PERSONAL_MARKER | EQUAL | YES | STORAGE_ROOT_NETWORK | — |
| GF14-PW-12 | REMOTE | ERROR | NONE | ENV_CLIENT | BUSINESS_MARKER | EQUAL | YES | STORAGE_ROOT_NETWORK | — |
| GF14-PW-13 | LOCAL | NOT_UNDER | SELF | ENV_CLIENT | PERSONAL_NO_MARKER | PREFIX_SIBLING | NO | STORAGE_ROOT_SYNC_FOLDER | CLOUD_PLACEHOLDER_ATTRIBUTE |
| GF14-PW-14 | LOCAL | ERROR | ANCESTOR | NONE | BUSINESS_MARKER | PARENT | NO | STORAGE_ROOT_SYNC_FOLDER | CLOUD_PLACEHOLDER_ATTRIBUTE |
| GF14-PW-15 | REMOTE | UNDER | NONE | REGISTRY_CLIENT | PERSONAL_NO_MARKER | UNDER | NO | STORAGE_ROOT_NETWORK | — |
| GF14-PW-16 | UNAVAILABLE | UNDER | ANCESTOR | ENV_CLIENT | BUSINESS_MARKER | OTHER_DRIVE | NO | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-17 | UNAVAILABLE | ERROR | SELF | NONE | NONE | UNDER | NO | STORAGE_ROOT_DRIVE_UNAVAILABLE | — |
| GF14-PW-18 | LOCAL | UNAVAILABLE | SELF | ENV_NO_CLIENT | PERSONAL_MARKER | PARENT | NO | STORAGE_ROOT_SYNC_FOLDER | CLOUD_PLACEHOLDER_ATTRIBUTE |
| GF14-PW-19 | LOCAL | NOT_UNDER | NONE | ENV_NO_CLIENT | NONE | OTHER_DRIVE | NO | OPEN | — |
| GF14-PW-20 | LOCAL | UNDER | SELF | ENV_NO_CLIENT | PERSONAL_NO_MARKER | EQUAL | NO | STORAGE_ROOT_SYNC_FOLDER | CLOUD_FILES_SYNC_ROOT |
| GF14-PW-21 | REMOTE | UNAVAILABLE | NONE | ENV_CLIENT | NONE | PREFIX_SIBLING | NO | STORAGE_ROOT_NETWORK | — |
| GF14-PW-22 | LOCAL | NOT_UNDER | NONE | NONE | PERSONAL_NO_MARKER | PARENT | NO | OPEN | — |
| GF14-PW-23 | LOCAL | NOT_UNDER | NONE | REGISTRY_CLIENT | BUSINESS_MARKER | PREFIX_SIBLING | NO | OPEN | — |
| GF14-PW-24 | LOCAL | NOT_UNDER | NONE | NONE | NONE | UNDER | NO | OPEN | — |

## 5. 변이(23: 계약 r3의 22 + 보강 1)

| ID | 결함 | 잡을 행 |
|---|---|---|
| GS1 | 문자열 접두 비교(구성요소 단위 아님) | SN-01 |
| GS2 | 대소문자 구분 비교 | SY-10 |
| GS3 | 최종 경로 풀기 생략 | SY-11·SY-12 |
| GS4 | K2가 루트 자신만 봄 | SY-03 |
| GS5 | `OneDriveCommercial` 누락 | SY-07 |
| GS6 | Dropbox `business` 누락 | SY-09 |
| GS7 | K1 ERROR를 UNDER로 | SN-06 |
| GS8 | 빈 환경 변수를 루트로 | SN-10 |
| GS9 | `Library`가 판별 전에 루트를 만듦 | SE-02 |
| GS10 | 순서 3·4 뒤바꿈 | SR-06 |
| GS11 | `root_path`가 동기화 판별을 부름 | SR-07 |
| GS12 | CLI `hint`에 루트 경로를 붙임 | SE-03 |
| GS13 | 상위 관계를 "아래"로 | SN-02 |
| GS14 | JSON 크기 상한 없음 | SN-08 |
| GS15 | 판별을 UNC·드라이브 앞으로 | SR-01·SR-03a·SR-03b |
| GS16 | 레지스트리 계정 상한 33 | SN-09 |
| GS17 | K2가 0x400을 셈 | SR-05 |
| GS18 | K3 클라이언트 조건 누락 | SN-11 |
| GS19 | K4 `.dropbox` 조건 누락 | SN-12 |
| GS20 | 유형 0·1을 `STORAGE_ROOT_NETWORK`로 | SR-03a, SE-08 |
| GS21a | 동기화 문구에서 내려받기 문장 빠짐 | SE-04, SE-03 |
| GS21b | CLI `error`를 타입 이름으로 | SE-03 |
| GS22(보강) | K3 설정 폴더 존재 조건 누락 | SN-13 |

- **KILLED 정의:** 정상본 통과 뒤 지정 node의 목표 단언 실패(failed > 0, error 0)다. 수집·import 오류·timeout은 INVALID다.

## 6. BASE와 회귀

- **BASE(main 제품):** 새 시험 모듈은 새 이름(`active_store_root` 등)이 없어 수집 오류다.
- **회귀(후보에서 그대로 통과):**
  - `tests/unit/test_storage.py`(UNC·드라이브·reparse 시험 포함)
  - `tests/unit/test_security.py`
  - `tests/unit/test_manual_models.py`
  - `tests/integration/test_model_bundle.py`
  - `tests/integration/test_app_service.py`
  - `tests/integration/test_network_boundary.py`
  - CLI e2e(`tests/e2e/test_cli.py`, `test_cli_finalize.py`, `test_cli_pending_deletions.py`, `test_gsp03b_cli_output.py`, `test_gsp03c_cli_catch_all.py`, `test_recording_control.py`, `test_health_export.py`)
  - `tests/unit/test_library_db_lanes.py`
- **실행:** LF·CRLF, `-W error::ResourceWarning`, ruff·format·mypy, 변이 23
- **판별 비용:** `Library` 생성마다 판별이 한 번 돈다. 기존 시험 묶음의 시간 차이를 BASE와 비교해 기록한다.

## 7. 추록(봉인 뒤, 구현 중. 위 봉인 본문은 바꾸지 않았다)

- **AD-1 SE-04 문구 성질 읽기:**
  - 봉인 성질 "'내려받'이 '옮기'보다 먼저"를 첫 출현으로 읽으면 봉인 문구 자체에서 거짓이다. 문장 머리의 "옮기려면"이 "내려받"보다 앞에 있다.
  - 계약 r3 §3.3의 순서(내려받기 확인 → 앱 닫기 → 옮기기 → `--root`)대로 단언한다: "내려받" < "닫은 뒤" < "옮기세요" < "--root"
  - 정확 일치(문구 바이트) 기대는 바뀌지 않는다.
- **AD-2 GS8 결과 등가와 새 행 SN-10a:**
  - 빈 값을 걸러 내지 않아도 존재 조건 `exists("")`이 실제·가짜 모두 거짓이라 결과(열림)가 같다. 그래서 SN-10만으로는 GS8을 구별하지 못한다.
  - **SN-10a:** env `OneDrive`·`OneDriveCommercial` = `""`, `EXE_L` 존재, 루트 `C:\Users\a\lib` → 열림. 그리고 probe의 `exists`·`final_path` 질의에 빈 문자열이 0개다(SE-07과 같은 호출 기록 oracle).
  - GS8을 잡을 행은 SN-10 + SN-10a다.
- **AD-3 info.json 엄격성(새 행 2, 새 변이 2):**
  - "strict JSON"은 RFC 8259 문법으로 구현했다. `NaN`·`Infinity` 상수는 거부한다.
  - 중첩이 재귀 한도를 넘는 내용(`RecursionError`)도 증거 없음이다. 예외가 `Library` 생성 밖으로 나가지 않는다.
  - **SN-07a:** SY-09의 내용 + `"x": NaN`, `DBX`·`.dropbox` 존재 → 열림
  - **SN-07b:** `[` × 65 536 바이트(상한 안) → 열림
  - **GS23:** `RecursionError`를 잡지 않음. SN-07b가 잡는다.
  - **GS24:** 상수 허용. SN-07a가 잡는다.
- **AD-4 구현 세부(기대 변경 0):**
  - K2는 §1.2대로 A부터 위로 본다. K3·K4의 설정 폴더는 `final_path`로 풀지 않는다(§1.2에 없음).
  - 실제 probe는 레지스트리 계정을 33개까지 읽는다. 판별은 앞 32개만 쓴다.
  - `_read_limited`는 limit + 1 바이트를 읽어 넘으면 None을 준다.
  - `_final_path`는 전용 `WinDLL("kernel32")` 인스턴스에 형식을 둔다. 전역 `windll.kernel32` 함수의 argtypes는 바꾸지 않는다.
- **AD-5 시험 장치(기대 변경 0):**
  - SE-04·SE-08의 GUI 행은 `user_window`를 실패 가짜로 둔다. 거부가 빠지면 `exec()`에서 멈추지 않고 실패한다.
  - SE-05는 SE-01~04의 동작(기존 루트, 새 루트, CLI, GUI)을 DEBUG 기록으로 다시 돈다.
  - 경로 0 단언은 JSON escape 표기(`\\`)도 본다.
- **수:** 명명 행 43 + 추록 3(SN-07a, SN-07b, SN-10a). 변이 25(봉인 23 + GS23·GS24).

## 8. 추록 r2(판정 `build/gf-14/decisions-r1.json` `fc116254fb9ceb9e`, 검토 `review-root-r1/report.md` `d413f6e06b1ea799`. 코드 편집 전에 봉인)

- **기준:** 사슬 head `c71281ec`(GS-P11b `24bde6d` 포함)다.
  - r1 후보 중 `library.py`·`cli.py`·`ui/main.py`는 3-way(`git merge-file`, base `204a880f`)로 다시 얹었다. 충돌은 0이다.
  - `_safe.py`, 새 시험, 이 문서, `validation-plan.md`는 사슬에서 바뀌지 않았다.
- 위 §1~§7은 바꾸지 않는다. 바뀌는 기대는 이 절이 대체한다.

### 8.1 설계 변경

- **S3-4 (다) 링크 루트(root 결정):** `active_store_root`의 순서를 바꾼다.
  1. UNC
  2. drive type
  3. **reparse 사전 검사:** 루트의 구성요소를 드라이브 루트부터 위에서 아래로 `probe.attributes`로 본다. 없는 구성요소(None)에서 멈춘다. `0x400`이 있으면 동기화 판별 없이 바로 `STORAGE_ROOT_LINK`("Links and reparse points are not supported")다. 링크 아래 구성요소는 보지 않는다(SMB 0).
  4. 동기화 판별
  5. `check_path`(하드 링크·특수 파일 등 나머지)
- **S3-3 (가) 설정 폴더 풀기:** K3·K4의 포함 비교는 `_settings_match(root, folder)`가 한다.
  - 풀지 않은 비교가 참이면 참이다.
  - 거짓이면 `probe.final_path(folder)`로 풀어 다시 비교한다(8.3 이름, SUBST).
  - **확장(작성자 해석, root 확인 요청):** 설정 폴더의 구성요소에 reparse가 있으면 풀지 않는다(위 3과 같은 사전 검사). `final_path`가 링크를 따라 SMB에 닿지 않게 하는 것이다. 그런 폴더는 풀지 않은 비교만 한다.
- **S3-4 (가) 순서:** K3·K4는 포함 비교(풀기 포함)가 참인 설정 폴더에 대해서만 `exists`를 묻는다. 대상은 설정 폴더, OneDrive 클라이언트 실행 파일, `.dropbox`다.
- **S3-4 (나) 네트워크 설정 경로:** `_local_setting(path)`가 참일 때만 그 경로를 조회한다. 조회는 `final_path`·`exists`·`read_file`이다.
  - 참인 조건: `X:\…` 꼴(드라이브 문자 + 루트)이고 `_drive_type(X:\)`가 4가 아님
  - UNC·장치 경로(`\\?\`, `\\.\`)·드라이브 상대·상대 경로·빈 값은 조회 0, 증거 없음이다.
  - **적용 범위(작성자 해석, root 확인 요청):** 설정 폴더(env·registry·info.json 안의 경로)와 info.json 위치(`%APPDATA%`·`%LOCALAPPDATA%` 아래), OneDrive 실행 파일 위치(`%LOCALAPPDATA%`·`%ProgramFiles%` 아래)에 모두 적용한다.
  - 그래서 UNC·네트워크 드라이브로 리디렉션된 `%APPDATA%`의 info.json은 읽지 않는다. `%LOCALAPPDATA%` 쪽은 그대로 읽는다.
- **O-2:** CLI JSON에 닫힌 `evidence` 키를 둔다. `STORAGE_ROOT_SYNC_FOLDER`일 때만 두고, 값은 K1~K4의 kind 넷 중 하나다(경로 0). 다른 reason에는 키가 없다.

### 8.2 바뀌는 기대(봉인 행)

| 행 | r1 | r2 | 근거 |
|---|---|---|---|
| SR-06 | `STORAGE_ROOT_SYNC_FOLDER` / `CLOUD_FILES_SYNC_ROOT` | `STORAGE_ROOT_LINK`, args "Links and reparse points are not supported", 가짜 probe의 `sync_root`·`exists`·`final_path`·`read_file`·`env`·`registry_folders` 호출 0 | S3-4 (다) |
| GF14-PW-02 | SYNC / CLOUD | `STORAGE_ROOT_LINK` / — | S3-4 (다). r2 명세 `r2/tools/pairwise.py`, `r2/work/pairwise.json` `e62d516d9449d808`. 24행의 인자 조합은 같고 기대만 이 한 행이 바뀐다 |
| SE-03 | JSON 넷 키 | 다섯 키: `{"code": "STORAGE_ROOT_SYNC_FOLDER", "error": "ValidationError", "evidence": "CLOUD_FILES_SYNC_ROOT", "hint": <§1.3 동기화 문구>, "message": "Operation failed; media preserved"}` | O-2 |
| SE-09 | 문구·code | + 두 JSON에 `evidence` 키 없음 | O-2 |

- **pairwise의 RP=YES 모델:** "루트가 존재하고 루트에 `0x400`, `check_path` 거부"다. RP=YES이면서 DT LOCAL인 행은 PW-02 하나다.

### 8.3 새 행(21)

| ID | 입력(손 literal) | 기대 |
|---|---|---|
| SR-06b | 실제 tmp: 파일 `f`와 하드 링크 `g`(`os.link`), 루트 `g`, 가짜 probe(real) K1 UNDER | `STORAGE_ROOT_SYNC_FOLDER` / `CLOUD_FILES_SYNC_ROOT`. reparse가 아닌 거부는 순서 4 < 3을 유지한다. GS10의 목표 행 |
| SR-07b | `_safe.root_path(tmp_path)`, `_default_probe`가 AssertionError를 내는 가짜 | `Path(os.path.abspath(tmp_path))`를 돌려준다. 가짜 호출 0 |
| SR-07c | `ModelManager(tmp_path / "models")`(`models/manager.py`, `root_path` 호출부), 같은 가짜 | 생성된다. `root`가 그 경로다. 가짜 호출 0 |
| SR-08 | 루트 `C:\Users\a\link\lib`, `attributes(C:\Users\a\link)` = 0x410, K1 UNDER, env `OneDrive` = `C:\Users\a\link`, `EXE_L` 존재. `check_path`는 통과 가짜 | `STORAGE_ROOT_LINK`. `attributes` 호출이 정확히 [`C:\`, `C:\Users`, `C:\Users\a`, `C:\Users\a\link`]이고, 그 밖의 probe 호출은 0 |
| SY-14 | 루트 `OD\lib`. env `OneDrive` = `C:\Users\a\ONEDRI~1`. `final_path(C:\Users\a\ONEDRI~1)` = `OD`. `C:\Users\a\ONEDRI~1`·`OD`·`EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-15 | 루트 `OD\lib`. registry = [`S:\`](SUBST). `final_path(S:\)` = `OD`. `S:\`·`OD`·`EXE_L` 존재 | `ONEDRIVE_FOLDER` |
| SY-16 | 루트 `DBX\lib`. `INFO_L` = business path `C:\Users\a\DROPBO~1`. `final_path(C:\Users\a\DROPBO~1)` = `DBX`. `C:\Users\a\DROPBO~1`·`C:\Users\a\DROPBO~1\.dropbox` 존재 | `DROPBOX_FOLDER` |
| SN-14 | 루트 `C:\Users\a\lib`(없음). env `OneDrive` = `C:\Users\a\Other`. registry = [`E:\Sync`]. `INFO_L` = personal path `C:\Users\a\Elsewhere`. 모두 존재. `EXE_L` 존재 | 열림. `exists` 호출 인자에 `C:\Users\a\Other`, `E:\Sync`, `EXE_L`, `EXE_P`, `C:\Users\a\Elsewhere`, `C:\Users\a\Elsewhere\.dropbox`가 0이다(S3-4 (가)) |
| SN-15 | 루트 `C:\Users\a\lib`. env `OneDrive` = `\\server\od`. registry = [`N:\OneDrive`]. `APPDATA` = `\\server\profiles\a\Roaming`. `INFO_L` = personal path `M:\Dropbox`. `_drive_type`은 `N:\`·`M:\` → 4, 그 밖 3 | 열림. 모든 probe 호출 인자에 `\\server`·`N:`·`M:`로 시작하는 것이 0이다(S3-4 (나)) |
| SN-16 | 루트 `C:\Users\a\lib`. env `OneDrive` = `C:\Users\a\odlink`. `attributes(C:\Users\a\odlink)` = 0x410. `final_path(C:\Users\a\odlink)` = `\\server\od`. `EXE_L` 존재 | 열림. `final_path` 호출 인자에 `C:\Users\a\odlink`가 0이다(8.1 확장) |
| CLI-* 11 | 거부된 루트(가짜 probe K1 UNDER). 명령: `simulate`, `list`, `list --unfinished`, `list --delete-pending`, `list --page-size 2`, `inspect s1`, `recover s1`, `export s1 --output <tmp/out>`, `delete s1`, `delete s1 --retry-only`, `finalize s1` | 모두 종료 1, 표준 출력 JSON == SE-03의 다섯 키. 루트 생성 0. export의 `out` 생성 0 |

- **CLI ID:** `CLI-SIM`, `CLI-LIST`, `CLI-LISTU`, `CLI-LISTD`, `CLI-PAGE`, `CLI-INSPECT`, `CLI-RECOVER`, `CLI-EXPORT`, `CLI-DELETE`, `CLI-RETRY`, `CLI-FINALIZE`
- **행 수:** 명명 43 + r1 추록 3 + r2 21 = 67. pairwise 24와 감사 1은 따로다.

### 8.4 변이(r2)

| ID | 결함 | 잡을 행 |
|---|---|---|
| RV-01(검토자) | `root_path`가 로컬 경로에서 동기화 판별을 부름 | SR-07b, SR-07c |
| GS10 | 순서 3·4 뒤바꿈(`check_path`를 판별 앞으로) | **SR-06b**(r1의 SR-06은 r2에서 사전 검사가 먼저 거부함) |
| GS25 | 설정 폴더를 풀지 않음(풀지 않은 비교만) | SY-14, SY-15, SY-16 |
| GS26a | K3가 포함 비교 전에 클라이언트 `exists` | SN-14 |
| GS26b | K4가 포함 비교 전에 폴더 `exists` | SN-14 |
| GS27 | `_local_setting`이 늘 참 | SN-15 |
| GS28 | drive type 4를 보지 않음(UNC만 거름) | SN-15 |
| GS29 | reparse 사전 검사 없음 | SR-06, SR-08, PW-02 |
| GS30 | 사전 검사를 루트부터 아래에서 위로 | SR-08 |
| GS31 | 설정 폴더 풀기에 reparse 사전 검사 없음 | SN-16 |
| GS32 | CLI 루트 거부 분기를 `elif deletion` 뒤로(판정 S3-1 되돌림) | CLI-LISTD, CLI-RETRY |
| GS33 | CLI 루트 거부 분기를 맨 끝으로 | CLI-LISTU, CLI-FINALIZE, CLI-RECOVER, CLI-LISTD, CLI-RETRY, CLI-PAGE |

- **r1 변이 25:** 나머지는 그대로 돈다(구간 문자열만 r2 코드에 맞춘다).
- **결과로 등가가 되는 것(r2에서 실행하고 SURVIVED면 등가로 기록, KILLED 수에 넣지 않음):**
  - **GS8:** `_local_setting`이 빈 값을 먼저 거른다. 그래서 빈 값 필터를 지워도 조회가 생기지 않는다. SN-10a는 "빈 문자열 조회 0" oracle로 남긴다.
  - **GS17:** 사전 검사가 reparse 구성요소를 먼저 거부한다. 그래서 K2는 reparse 구성요소를 보지 않는다.
- **KILLED 정의:** §5와 같다. 실행은 HEAVY 슬롯을 받은 뒤 병렬 1로 한다.

### 8.5 문서(판정 S3-1)

거부된 루트에서는 모든 CLI lane이 루트 거부 code를 먼저 낸다. 이 사실을 아래 넷에 한 문장씩 더한다.
- `docs/testing/g04-unfinished-session-cases.md`(`code` 키 범위 문장 뒤)
- `docs/testing/gs-p03b-cli-output-cases.md`(LISTU·FINALIZE·RECOVER 문장 뒤)
- `docs/testing/gs-p03c-cli-catch-all-cases.md`(lane 표 뒤)
- `docs/testing/gs11-deletion-history-scale-cases.md`(page lane code 집합 문장)

### 8.6 계약 §7 실장비 보충(O-1, O-4)

| 대상 | 확인 |
|---|---|
| K2 `0x40000` | `FILE_ATTRIBUTE_RECALL_ON_OPEN`과 `FILE_ATTRIBUTE_EA`가 같은 값이다. EA를 가진 디렉터리(WSL 메타데이터 등)가 이 비트로 오탐되는가 |
| 옛 OneDrive 설치 위치 | 기계 단위 32비트 설치 `%ProgramFiles(x86)%\Microsoft OneDrive\OneDrive.exe`만 있는 PC에서 K3 클라이언트 조건이 미탐되는가 |

### 8.7 계약 §9 한계 보충

- **리디렉션된 `%APPDATA%`:**
  - UNC·네트워크 드라이브면 그 info.json은 읽지 않는다(8.1 해석). 그 위치의 Dropbox 증거는 잃는다. `%LOCALAPPDATA%` 쪽 info.json은 그대로 읽는다.
  - 로컬 드라이브 문자로 보이는 리디렉션(예: 로컬 폴더 아래의 링크)은 가리지 못한다. 그 읽기는 SMB에 닿을 수 있다.
- **사전 검사가 막지 못하는 링크:** 설정 경로 쪽(info.json 위치, OneDrive 실행 파일 위치, `.dropbox`)의 링크는 사전 검사 대상이 아니다. 그 조회는 링크를 따라갈 수 있다. 포함 비교가 참인 폴더의 `.dropbox`는 루트의 구성요소라 사전 검사를 거친 뒤다.
- **링크 설정 폴더:** 링크인 설정 폴더(예: 다른 드라이브로 옮긴 OneDrive와 그 junction)는 풀지 않는다(8.1 확장). 그 아래의 루트는 K1·K2가 없으면 미탐이다.
