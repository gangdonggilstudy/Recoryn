# GF-10 경우의 수(봉인) — 손상 DB의 읽기 전용 미디어 inventory

- **봉인 입력:**
  - 계약 r3 `build/c3-gf/gf10/r3/contract-draft.md` `4e883a62`, 경우의 수 r3 `case-space-draft.md` `68166478`
  - 판정 `gf10/decisions-r1.json`~`decisions-r3.json`(r3: 계약·경우의 수 수락, 봉인 때 C-6 "끝 ≤ 64 KiB"와 행 "bundle마다 ≤ 4 KiB"를 하나로)
  - 재확인 `review-p8-r3` `0d011015`
- **기준:** 사슬 머리 `93ea258b`. 구현은 사슬이 비운 뒤(소유자 배정 대기)이고, 구현 첫 단계에서 그때 머리로 줄을 다시 맞춘다.
- **파일 자리:** 구현 commit에서 `docs/testing/gf10-inventory-cases.md`로 넣는다.
- **봉인 때 편집(전부):**
  - (1) journal 끝 읽기 규칙을 하나로 했다: 끝 4 KiB를 먼저 읽고, 그 안에 완전한 마지막 줄이 없을 때만 64 KiB + 1까지 한 번 넓힌다(C-6 두 곳).
  - (2) 그 넓힘 갈래의 행 하나(합성 긴 마지막 줄)와 변이 GI-24를 더했다(44 → 45행).
  - (3) 아래 두 문서의 머리 줄을 봉인 문서 안의 절 제목으로 바꿨다.
  - 그 밖의 bytes는 r3과 같다.

## 계약(r3, 봉인)

**GF-10 계약 초안 r3(rcy-claude-pb, root 배정 r353, 판정 `gf10/decisions-r2.json`, 재확인 `review-p8-r2` `9c93c507` S3 1·관찰 2). r2(`../r2/contract-draft.md` `ff73b8f3`)에 새 S3와 관찰 둘만 고쳤다. 설계만 했다: 코드 0, 실행 0. git 읽기(`--no-optional-locks`)와 판독뿐이다. 자기 최종 승인 아님. 재확인은 p8이다.**

# GF-10 — 손상 DB의 읽기 전용 미디어 inventory(계약 초안 r3)

## 0. 요지

- **설계:**
  - arch:158: DB가 손상되면 미디어 목록을 재구축할 수 있으나 동의·편집·작업 이력이 복원됐다고 보지 않는다. 동의는 없어진 것으로 처리한다.
  - arch:160: DB 손상이나 삭제 이력의 완전성을 확인할 수 없으면 읽기 전용 inventory만 허용하고 자동 재등록·게시를 보류한다.
- **판정(C3 r1, GF-10 r1):** v1은 읽기 전용 inventory이고 CLI가 먼저다. 쓰기 재구축은 이후다.
- **계약:** `recoryn --root R inventory [--verify]`는 Library를 만들지 않는다.
  - DB는 a-2a C0 무쓰기 검사로만 판정한다.
  - 미디어 tree를 직접 읽어 세션마다 한 줄 JSON을 흘려 쓴다.
  - 기본은 **구조 검사**(descriptor, `audio.pcm` 크기, journal 크기와 **마지막 줄 하나**, bundle마다 상수 비용)이고, `--verify`면 `verify_bundle`로 journal 전체 줄과 sha256까지 본다.
- **보장:** root 아래 쓰기 0(루트·lock 파일 생성 포함), DB 등록·manifest 게시·staging 채택·동의 복원 0

### 표 0a. r2 → r3

| 검토 | 고친 것 | 위치 |
|---|---|---|
| **S3-1(새, 판정 r2)** | STRUCTURE의 journal 검사를 상수 비용으로: 크기 > 0과 마지막 줄 하나만 읽어 해석하고, 그 레코드가 마지막 블록인지(`offset + length = byte_count`, `metadata.sequence = last_sequence`, 마지막 fragment) 본다. 전체 줄 수는 `--verify`(sha256과 함께)로 옮긴다. C-6 비용 칸을 p8 측정(10 ms 블록 줄 ≈ 오디오의 60%)으로 바로잡는다. 가운데 줄이 빠진 journal은 STRUCTURE 통과·`--verify` 실패(기본의 알려진 한계) | C-6, 경우의 수 |
| O-1 | inventory는 자기 중단을 처리하고 끝 줄만 찍는다. CLI 공용 `{"error": "INTERRUPTED", "recovery_available": true}` 줄은 찍지 않는다(분기가 공용 try 밖) | C-2, 경우의 수 E |
| O-2 | 루트의 `.deletion-stage-*`·`.deletion-atomic-*`는 파일(`.json`)이다 | §2, C-3, 경우의 수 C |

### 표 0. r1 → r2

| 검토 | 고친 것 | 위치 |
|---|---|---|
| **S3-1** | 분기는 `main()`에서 `Library(args.root)` **앞**(gui 분기 옆)이다. Library 생성 0. 루트가 없거나 디렉터리가 아니면 `{"error": "LIBRARY_ROOT_MISSING"}`, 종료 1, 생성 0. 행 셋, 변이 둘 | C-1, 경우의 수 |
| **S3-2** | 안 (가): 기본은 구조 검사, `--verify`면 전체 sha256. lock은 실행 내내 쥐고 그동안 앱·CLI 열기가 거절됨을 도움말에 적는다. 시작에 lock 파일이 없었는데 실행 중 생기면 `complete: false`. 행 다섯, 변이 둘 | C-1, C-2, C-6, 경우의 수 |
| **S3-3** | 종료 코드 셋: 0(끝까지), 1(입장·중간 실패), **130(중단)**. 중간 실패·중단은 끝 줄 `{"sessions": n, "complete": false, "error": CODE}`. 0이 아니면 stdout 불완전(GS-P11b AD-10) | C-2, 경우의 수 E |
| O-1 | 세션의 `quarantine/` 항목 수를 센다. `recovery-work/`·`derived/`와 루트의 `.deletion-stage-*`·`.deletion-atomic-*`는 세지 않음을 명시한다 | C-2, C-3 |
| O-2 | manifest 판정은 `read_json(limit 8 MiB)` + schema만 한다. `write_manifest`의 격리 rename 경로(`library.py:4430-4452`)를 쓰지 않는다. 손상 manifest 파일은 그대로 남는다 | C-3 |
| O-3 | `deleted` → **`deletion_requested`**: 삭제 의도 기록(`deletion-journal/<sid>.json`, `DELETE_REQUESTED`)이 있음. 완료 여부는 모른다. `list --delete-pending`(DB 필요)과의 관계 | C-2 |
| O-4 | CLI 구문은 `recoryn --root R inventory`(`--root`는 주 parser, `cli.py:39-41`) | C-1 |
| O-5 | 기준 줄을 사슬 머리 `93ea258b`로 다시 맞췄다(§2) | §2 |
| O-6 | 메모리: 세션 이름 목록은 O(S)(정렬), 세션 내용은 하나씩 | C-2, 경우의 수 큰 S |

## 1. 입력

| 항목 | 값 |
|---|---|
| 판정 | `build/c3-gf/decisions-r1.json` GF-10, `gf10/decisions-r1.json`(r2로 S3 셋·관찰 여섯, 재확인 p8) |
| 검토 | `gf10/review-p8-r1/report.md` `1a507d12` |
| 설계 | `docs/architecture-v1.md` 158·160 |
| G-P09a | a-2 설계 r2(`build/g-p09a/a2/design-r2/design.md`): a-2a `inspect_current`(C0 무쓰기), 삭제 이력 canonical/staged 공용 검사 |
| 코드 기준 | 사슬 머리 `93ea258b`(`library.py`·`chunks.py`는 `5bf2dd2b`와 같고, `cli.py`는 GS-P11b 뒤) |

## 2. 현황(`93ea258b`)

| 자리 | 지금 |
|---|---|
| CLI 진입 | `cli.py:496-513` `main()`: `gui`만 앞에서 돌아오고, 나머지는 모두 `with Library(args.root)` 안이다. `--root`는 주 parser 옵션이다(`:39-41`). 중단은 `{"error": "INTERRUPTED", "recovery_available": true}`, 130(`:567-569`) |
| Library 생성 | `library.py:339` 루트 `mkdir`, `:344` `_acquire_lock()`, `:355` `PRAGMA journal_mode=WAL`, `sqlite3.connect`. 손상 DB면 여기서 닫힌 실패 |
| lock | `_acquire_lock`(`:948-968`): `.writer.lock`을 `O_RDWR|O_CREAT`로 열고 비면 `\0`을 쓰고 byte 0에 `msvcrt.locking(LK_NBLCK, 1)`. 실패하면 "Library already locked or lock unavailable" |
| 미디어 tree | `sessions/<sid>/tracks/<track>/<epoch>/<bundle>/{descriptor.json, audio.pcm, blocks.jsonl}`, `sessions/<sid>/staging/`, `sessions/<sid>/quarantine/`(`:4451`), `sessions/<sid>/recovery-work/`, `sessions/<sid>/derived/`(`storage/derived.py`), `sessions/<sid>/manifest.json`. 루트의 `.deletion-stage-*.json`·`.deletion-atomic-*.json` **파일**(`:5545-5546`), `deletion-journal/` |
| bundle 검증 | `chunks.py:278` `verify_bundle` → `scan_prefix(strict=True)`(`:187-198`)가 `audio.pcm`·`blocks.jsonl`을 `"rb"`로 읽어 모든 block의 sha256을 대조한다(오디오 bytes 전체). 쓰기 열기 없음 |
| manifest | `_manifest`(`:4398`), `write_manifest`(`:4430-4452`, 읽기 실패 시 `quarantine/`으로 rename = 쓰기) |
| 기존 inventory | `_inventory_item`(`:4935`), `_inspect_media_path`(`:4977`) |
| 삭제 이력 | journal `deletion-journal/<sid>.json`(`DELETE_REQUESTED`)은 파일만으로 읽힌다. library 코드에 journal 항목을 지우는 곳이 없다(누적 기록, p8 확인). stamp는 디렉터리 stat(`:1156`) |

## 3. 계약

### C-1 명령, 분기, 입장(S3-1·S3-2·O-4)

- **구문:** `recoryn --root R inventory [--verify]`
- **분기 위치(S3-1):** `main()`에서 `gui` 분기 옆, **`Library(args.root)`를 만들기 전**이다. inventory 경로는 `Library`를 만들지도 import 경로의 생성자를 부르지도 않는다.
- **입장 순서:**
  1. **루트:** `R`이 없거나 디렉터리가 아니거나 경로 안전 검사(UNC·reparse·hardlink)를 통과하지 못하면 `{"error": "LIBRARY_ROOT_MISSING"}`(또는 `"LIBRARY_ROOT_UNSAFE"`), 종료 1이다. 아무것도 만들지 않는다.
  2. **lock:** `.writer.lock`이 있으면 **만들지 않고**(`O_RDWR`, `O_CREAT` 없음) 열어 byte 0에 비차단 lock을 한 번 건다.
     - 실패하면 `{"error": "LIBRARY_BUSY"}`, 종료 1이다.
     - 성공하면 **실행이 끝날 때까지 쥔다**. 그동안 앱·다른 CLI의 Library 열기는 "Library already locked"로 거절된다.
     - lock 파일에 쓰지 않는다.
     - 파일이 없으면 lock 없이 간다(쓰는 프로세스는 늘 이 파일을 만든다).
  3. **DB 판정:** a-2a `inspect_current(root)`(C0 무쓰기)의 kind·code를 첫 줄 `database`에 적는다. SQLite로 열지 않는다. DB가 정상이어도 inventory는 돈다(대조용, 첫 줄 notes에 "DB 정상 · 일반 `list`를 쓰세요").
  4. **삭제 이력:** a-2a 공용 검사로 VALID / STAGED / QUARANTINED / MISSING이다.
- **lock 없이 시작한 실행:** 끝날 때 `.writer.lock`이 새로 생겼으면(쓰는 프로세스가 열림) 끝 줄은 `{"sessions": n, "complete": false, "error": "LIBRARY_CHANGED"}`, 종료 1이다.

### C-2 출력(줄 흐름, S3-3·O-1·O-3·O-6)

- **첫 줄:** `{"inventory": 1, "verification": "STRUCTURE"|"FULL", "database": {"kind", "code"}, "deletion_history": "VALID|STAGED|QUARANTINED|MISSING", "consent": "NOT_RESTORED", "notes": [...]}`
- **세션마다 한 줄(id 순):**
  - 칸: `{"session_id", "deletion_requested": true|false|null, "tracks": {track: {"epochs": n, "bundles_ok": n, "bundles_bad": n, "frames": n, "seconds": x}}, "staging_entries": n, "quarantine_entries": n, "manifest": "VALID|INVALID|MISSING", "inspection_error": null|"INSPECTION_UNSAFE"|"INSPECTION_UNAVAILABLE"}`
  - `bundles_ok`의 뜻은 첫 줄 `verification`을 따른다: STRUCTURE면 구조만 맞음, FULL이면 sha256까지 맞음.
  - `frames`·`seconds`는 descriptor 값의 합이다(`bundles_ok`만).
  - `quarantine_entries`(O-1): `quarantine/` 바로 아래 항목 수다. 내용은 읽지 않는다.
- **`deletion_requested`(O-3):**
  - 이력이 VALID면 그 세션의 journal 항목(`DELETE_REQUESTED`)이 있으면 true, 없으면 false다.
  - VALID가 아니면 null이고, 첫 줄 notes에 "삭제 이력 확인 불가 · 삭제 요청된 세션이 섞여 있을 수 있음"을 둔다(arch:160).
  - **완료 여부는 모른다.** 완료 표시는 DB(`deleted_sessions`)에 있다. 삭제가 끝난 세션은 보통 폴더가 없어 목록에 나오지 않는다.
  - `list --delete-pending`은 DB가 있어야 하는 완료·미완료 구분이다. inventory는 그 구분을 하지 않는다.
- **끝 줄:**
  - 끝까지 보면 `{"sessions": n, "complete": true}`, 종료 0이다.
  - 중간 실패: `{"sessions": k, "complete": false, "error": CODE}`, 종료 1이다.
  - **중단(KeyboardInterrupt, S3-3):** `{"sessions": k, "complete": false, "error": "INTERRUPTED"}`, **종료 130**이다.
    - inventory 분기는 `main()`의 공용 try(`cli.py:566-569`) 밖이다. 그래서 inventory가 중단을 스스로 받아 이 끝 줄만 찍는다. 공용 `{"error": "INTERRUPTED", "recovery_available": true}` 줄은 찍지 않는다(inventory에는 복구할 것이 없다, r3 O-1).
  - 입장 실패(C-1)는 그 오류 한 줄뿐이고 종료 1이다.
  - **규칙(GS-P11b AD-10):** 종료 코드가 0이 아니면 stdout은 불완전하다. 끝 줄이 없으면(강제 종료) 불완전이다.
- **메모리(O-6):** 세션 이름 목록은 정렬을 위해 O(S)로 먼저 모은다. 세션 내용(트랙·bundle 결과)은 한 세션씩 만들고 쓴 뒤 버린다.
- 경로·장치 이름·파일 내용을 쓰지 않는다. 상대 id만 쓴다.

### C-3 읽기 전용(무쓰기, O-1·O-2)

- root 아래 파일 집합, 각 파일 bytes·크기·mtime이 명령 전후 같다(lock 파일 포함). 루트가 없으면 여전히 없다.
- DB 파일과 그 `-wal`·`-shm`·`-journal`이 새로 생기지 않는다.
- **manifest(O-2):** `read_json(path, limit = 8 MiB)` + schema 검사만 한다. `write_manifest`·격리 rename 경로를 쓰지 않는다. 손상 manifest는 그 자리에 그 bytes로 남는다.
- **세지 않는 것(O-1):** 세션의 `recovery-work/`·`derived/` 폴더, 루트의 `.deletion-stage-*.json`·`.deletion-atomic-*.json` 파일(r3 O-2), 그 밖의 모르는 파일·폴더. 따라가지도 결과에 넣지도 않는다.
- 경로 안전 검사를 통과하지 못한 항목은 따라가지 않는다(`inspection_error`).

### C-4 복원으로 보지 않는 것

- **동의:** `consent: "NOT_RESTORED"`. `security.sqlite`를 읽지 않는다. 출력으로 어떤 전송도 허용되지 않는다.
- **편집·전사·요약·작업 이력:** 읽지도 적지도 않는다(notes 한 줄).
- **세션 상태:** DB 없이 정하지 않는다. manifest가 VALID면 그 generation만 적는다.

### C-5 범위 밖(이후)

- 쓰기 재구축(새 DB, 동의 소실 상태), GUI 노출(C3-U2), 자동 재등록, 손상 DB 수선

### C-6 검증 수준과 비용(S3-2, 안 가)

| 수준 | 하는 일 | 읽는 bytes | 기본 |
|---|---|---|---|
| STRUCTURE | descriptor `read_json` + `ChunkDescriptor.from_dict`, `audio.pcm` 크기 = `byte_count`(stat만, 열지 않음), `blocks.jsonl` 크기 > 0(stat), **끝에서 마지막 줄 하나만** 읽는다(아래) | bundle마다 descriptor + **journal 끝 4 KiB**. 마지막 줄이 그 안에 없을 때만 **64 KiB + 1까지 한 번** 넓힌다. 보통 줄 하나 ≈ 0.6 KiB라 넓힘은 없다. 녹음 길이와 무관한 상수 | **예** |
| FULL(`--verify`) | `verify_bundle`(journal 전체 줄, 줄 수 = `block_count`, 모든 블록 sha256·offset·sequence 대조) | 오디오 전체 + journal 전체. journal은 오디오의 약 15~60%다(p8 측정: 48 kHz 모노 s16 10 ms 블록 줄 572~579 B 대 오디오 960 B ≈ 60%, 스테레오 f32는 ≈ 15%). 예: 모노 100시간 ≈ 오디오 34.6 GB + journal 20 GB | 아니오 |

- **STRUCTURE의 마지막 줄 검사(판정 r2):**
  - **끝 읽기 규칙(봉인, 하나):** `blocks.jsonl`의 끝 4 KiB를 읽어 마지막 완전한 줄(`\n`으로 끝나고 그 앞에 줄 경계가 있는 것)을 찾는다.
    - 4 KiB 안에 그 줄의 시작이 없으면 끝 `MAX_JSON_BYTES + 1`(64 KiB + 1)까지 한 번 넓힌다.
    - 그래도 완전한 줄이 없으면(찢김·과대) `bundles_bad`다.
    - 그래서 bundle마다 journal 읽기는 보통 ≤ 4 KiB, 최악 ≤ 64 KiB + 1이다.
  - 그 줄이 엄격 JSON이고 키 집합이 정확히 `{schema_version, metadata, offset, length, payload_sha256, record_sha256}`이며, `record_sha256`이 나머지의 정본 JSON sha256과 같아야 한다.
  - 그 레코드가 마지막 블록이어야 한다: `offset + length = byte_count`, `metadata.sequence = last_sequence`, 마지막 fragment.
    - 레코드에 블록 번호 칸은 없다. 그래서 판정의 "마지막 블록 번호 = `block_count − 1`"은 이 세 조건으로 본다.
  - 줄 수(= `block_count`)는 전체를 읽어야 하므로 FULL로 옮긴다.
- **기본의 알려진 한계:**
  - 가운데 줄이 빠지거나 바뀐 journal(마지막 줄과 크기는 맞음)은 STRUCTURE를 통과하고 `--verify`에서만 `bundles_bad`가 된다.
  - 오디오 내용 위조(크기 같음)도 같다(r2부터).
  - 첫 줄 `verification: "STRUCTURE"`와 도움말이 이 한계를 밝힌다.

- **도움말:** "읽기 전용입니다. 동의·편집·작업 이력은 복원하지 않습니다. 실행 중에는 앱과 다른 명령이 이 라이브러리를 열 수 없습니다. 기본 검사는 파일 크기와 마지막 기록만 봅니다. `--verify`는 모든 오디오와 기록을 읽어(오디오의 약 1.2~1.6배) 오래 걸립니다."
- **진행:** 세션 줄이 곧 진행이다(줄 흐름).

## 4. 순서와 바뀔 파일

| 파일 | 바뀌는 것 | 겹침 |
|---|---|---|
| 새 `src/recoryn/app/inventory.py` | 읽기 전용 walker(경로 안전, 구조·전체 검증, manifest 판정, 이력 판정 호출, lock) | 없음 |
| `src/recoryn/cli.py` | `inventory` subparser(`--verify`), `main()`에서 Library 앞 분기 | GS-P11b(공개), G-P09b·G-P10·GF-02 |
| 새 `tests/integration/test_inventory.py`, `tests/e2e/test_cli_inventory.py` | — | — |
| 새 `docs/testing/gf10-inventory-cases.md` | — | — |

- **형식:** 0
- **선행:** G-P09a a-2a(`inspect_current`, 이력 공용 검사)

## 5. 경우의 수

- `case-space-draft.md`(같은 폴더, r2)

## 6. 결정 요청

1. **DB 정상일 때:** inventory도 돈다(권고) / 거절
2. **삭제 요청 세션:** 줄에 `deletion_requested: true`로 남김(권고) / 줄을 뺌
3. **`.writer.lock`이 없을 때:** lock 없이 진행하고 끝에 생김 검사(권고) / 거절
4. **세션 상태 추정:** 하지 않음(권고)
5. **모듈 위치:** `app/inventory.py`(권고)
6. **검증 기본(S3-2):** 안 (가) 구조 검사 + `--verify`(권고) / (나) 전체 기본 / (다) lock을 입장에만

## 7. 한계

- 판독만 했다. `scan_prefix`·구조 검사가 쓰기 0인지(열기 모드, atime)는 구현 첫 probe로 단언한다.
- a-2a API 이름은 설계 r2 이름이다. 구현에서 바뀌면 따른다.
- NTFS atime은 켜져 있을 수 있어 mtime·bytes·집합만 단언한다.
- lock을 실행 내내 쥐므로 `--verify`가 긴 동안 앱을 열 수 없다. 도움말에 적고, 기본은 구조 검사다.

## 경우의 수(r3, 봉인)

**GF-10 경우의 수 초안 r3(rcy-claude-pb, root 배정 r353). `contract-draft.md`(r3)와 짝이다. r2(`../r2/case-space-draft.md` `6b7f03ab`)에 p8 재확인 r2의 S3 하나·관찰 둘을 반영했다. 봉인 전 초안이고 자기 최종 승인 아님.**

# GF-10 경우의 수 초안 r3

## 1. 축

| 축 | 값 | 수 |
|---|---|---|
| A DB 상태 | 정상(CURRENT) / 파일 없음 / 쓰레기 bytes / 잘린 파일 / 부분 스키마(INDETERMINATE) / 판 불명 | 6 |
| B 삭제 이력 | VALID(요청 기록 있음) / VALID(없음) / STAGED / QUARANTINED / MISSING | 5 |
| C 미디어 tree | 빈 root / **root 없음** / **root가 파일** / 정상 bundle / **구조 실패 bundle(크기 불일치)** / **내용 실패 bundle(sha 위조, 크기 같음)** / staging만 / **quarantine 항목** / manifest 손상 / 위험 경로 / **작업 폴더·파일·모르는 파일**(`recovery-work/`·`derived/` 폴더, `.deletion-stage-*.json`·`.deletion-atomic-*.json` 파일) / 큰 S(3000) | 12 |
| D lock | 파일 없음 / 있음·비어 있음 / 다른 프로세스가 쥠 / **실행 중 다른 Library 열기** / **시작에 없던 lock 파일이 실행 중 생김** | 5 |
| F 검증 수준 | STRUCTURE(기본) / FULL(`--verify`) | 2 |
| 분모 | 6 × 5 × 12 × 5 × 2 = 3,600 | |

## 2. 선택 행(45)

| 군 | 행 | 수 |
|---|---|---|
| **W 무쓰기(모든 행 공통)** | 명령 전후 root 아래 파일 집합·bytes·크기·mtime이 같다. DB `-wal`·`-shm`·`-journal` 0, lock 파일 생성 0, 루트 생성 0 | (공통) |
| **A** | A 6값 × (B VALID 없음, C 정상, D 없음, F 구조): 첫 줄 `database`가 a-2a `inspect_current`와 같고 세션 줄이 손 tree와 같다 | 6 |
| **B** | B 5값 × (A 쓰레기, C 정상): `deletion_requested`가 VALID면 journal대로, 아니면 null. notes 문구 | 5 |
| **C(r1 8값)** | 빈 root, 정상 bundle, 검증 실패 bundle(F 전체에서 `bundles_bad`), staging만, manifest 손상(**파일이 그 자리에 그 bytes로 남음**, O-2), 위험 경로(`INSPECTION_UNSAFE`, 따라가지 않음), 모르는 파일(**작업 폴더 넷 포함, 세지 않고 결과 영향 0**, O-1), 큰 S | 8 |
| | 큰 S(O-6): 줄 흐름. peak 메모리에서 세션당 증가가 이름 하나 정도다(peak(3000) − peak(300) ≤ 2 700 × 512 B, 세션 결과를 모으면 세션당 KiB 단위로 넘는다) | (위에 포함) |
| **S3-1 분기·루트** | root 없음 → `{"error": "LIBRARY_ROOT_MISSING"}`, 종료 1, root가 여전히 없음 | 1 |
| | root가 파일 → 같은 code, 종료 1, 파일 bytes 그대로 | 1 |
| | 손상 DB(쓰레기)에서 `Library.__init__` 호출 0(spy), inventory 완료(종료 0) | 1 |
| **S3-2 검증·lock** | 내용 실패 bundle(sha 위조, 크기 같음): 기본(STRUCTURE)은 `bundles_ok`로 세고 첫 줄 `verification: "STRUCTURE"`. `--verify`(FULL)는 `bundles_bad` | 2 |
| | 구조 실패 bundle(크기 불일치): 두 수준 모두 `bundles_bad` | (위 C 검증 실패와 같은 묶음, 행 0) |
| | 기본 실행에서 `audio.pcm` 열기 0(open spy) | 1 |
| | **(r3) 기본 실행에서 bundle마다 `blocks.jsonl` 읽기 ≤ 4 KiB**(open·read spy, 정상 줄 약 0.6 KiB, 블록 1,000개 bundle). 넓힘 0 | 1 |
| | **(봉인) 넓힘 갈래(합성):** 마지막 줄이 10 KiB인 레코드(키 집합·`record_sha256`·`offset + length`·sequence·마지막 fragment는 맞고, metadata 안 긴 칸으로 길이만 늘림. STRUCTURE 갈래만 판정) → 읽기 ≤ 64 KiB + 1, `bundles_ok`. 같은 모양에서 마지막 줄이 64 KiB를 넘으면 `bundles_bad` | 1 |
| | **(r3) 가운데 줄 하나가 빠진 journal(마지막 줄·크기는 맞음):** STRUCTURE는 `bundles_ok`, `--verify`는 `bundles_bad`(기본의 알려진 한계) | 1 |
| | **(r3) 마지막 줄이 찢김(`\n` 없음) 또는 마지막 레코드의 `offset + length ≠ byte_count`:** 두 수준 모두 `bundles_bad` | 1 |
| | lock 보유 중(walker를 첫 세션 뒤 Event로 붙잡음) 다른 `Library(root)` 열기 → `StateConflict("Library already locked or lock unavailable")`. 놓은 뒤 열림 | 1 |
| | 시작에 lock 파일이 없고 실행 중 생김 → 끝 줄 `complete: false`, `error: "LIBRARY_CHANGED"`, 종료 1 | 1 |
| **quarantine(O-1)** | `quarantine/` 항목 2개 → `quarantine_entries: 2`, 내용 읽기 0 | 1 |
| **D** | 다른 프로세스가 lock을 쥠 → `LIBRARY_BUSY`, 종료 1, 출력 한 줄 | 1 |
| | lock 파일 없음 → 진행, 파일이 생기지 않음 | 1 |
| | lock 파일 있음(비어 있음) → 진행, bytes 그대로 | 1 |
| **R 복원 아님** | `consent = "NOT_RESTORED"`, `security.sqlite` 열기 0(spy), 편집·작업 notes | 2 |
| **N 개인정보** | 출력에 절대 경로·장치 이름·canary(파일 이름에 넣음) 0 | 2 |
| **E 중간 실패·중단(S3-3)** | 세션 셋째에서 읽기 `OSError` → 앞 두 줄 + 끝 줄 `{"sessions": 2, "complete": false, "error": "INVENTORY_READ_FAILED"}`, 종료 1 | 1 |
| | 세션 셋째에서 KeyboardInterrupt → 앞 두 줄 + 끝 줄 `{"sessions": 2, "complete": false, "error": "INTERRUPTED"}`, **종료 130**. CLI 공용 줄(`recovery_available`) 0(r3 O-1) | 1 |
| **X 대조** | DB 정상 root에서 inventory 세션 id 집합 = `list` 집합(삭제 요청 제외) | 1 |
| | 이력 VALID일 때 `deletion_requested: true` 세션은 `list --delete-pending`에 나온다(완료 전) | 1 |
| **CLI** | 구문 `recoryn --root R inventory [--verify]`, 도움말 문구(읽기 전용·복원 아님·실행 중 열기 불가·`--verify` 비용), 다른 옵션 충돌 거절 | 2 |
| 합계 | | **45** |

## 3. oracle 원칙

- 기대 tree는 시험이 손으로 만든다: 세션·트랙·epoch·bundle 수, frame 수, 위조 sha, 크기 불일치, quarantine 항목, 작업 폴더.
- 손상 DB는 bytes를 직접 쓴다. 부분 스키마는 a-2 fixture를 쓴다.
- **무쓰기:** `os.walk` + `stat`(크기·mtime_ns) + sha256 snapshot 전후 비교다. atime은 제외한다. 루트 없음 행은 "여전히 없음"이다.
- **a-2a 판정과의 일치:** 같은 root의 `inspect_current` 결과와 비교한다. 재사용 확인이고 독립성은 a-2a 시험이 맡는다.
- **끝 줄·종료 코드:** 손 literal이다.

## 4. 변이

| ID | 변이 | 죽일 행 |
|---|---|---|
| GI-1 | lock 파일이 없으면 만듦 | D 파일 없음(W) |
| GI-2 | DB를 `sqlite3.connect`로 엶 | A 쓰레기·잘린 파일(W) |
| GI-3 | 검증 성공 bundle을 DB에 등록 | W |
| GI-4 | 이력 VALID인데 journal 무시 | B 요청 기록 행 |
| GI-5 | 이력 QUARANTINED인데 `deletion_requested: false` 단정 | B QUARANTINED |
| GI-6 | 위험 경로를 따라감 | C 위험 경로 |
| GI-7 | 검증 실패 bundle을 ok로 셈 | C 검증 실패 |
| GI-8 | 모든 세션 결과를 모은 뒤 한 번에 출력 | C 큰 S |
| GI-9 | 절대 경로 출력 | N |
| GI-10 | consent 칸 생략 또는 `security.sqlite` 읽기 | R |
| GI-11 | 중간 실패에 종료 0 | E 중간 실패 |
| **GI-12(S3-1)** | 분기를 `with Library(args.root)` 안에 둠 | S3-1 손상 DB 행(생성자 실패 또는 spy 1) |
| **GI-13(S3-1)** | 루트가 없으면 `mkdir` | S3-1 root 없음 |
| **GI-14(S3-2)** | `--verify`에서도 sha 검사 생략 | S3-2 내용 실패 FULL |
| **GI-15(S3-2)** | lock을 입장에서만 쥐고 바로 놓음 | S3-2 lock 보유 중 열기 |
| **GI-16(S3-2)** | 실행 중 생긴 lock 파일 검사 없음 | S3-2 LIBRARY_CHANGED |
| **GI-17(S3-3)** | 중단에 종료 0 또는 끝 줄 없음 | E 중단 |
| **GI-18(O-2)** | manifest 판정에 `write_manifest` 격리 경로 재사용 | C manifest 손상(W, 자리·bytes) |
| **GI-19(O-1)** | `quarantine_entries` 생략 또는 0 고정 | quarantine |
| **GI-20(S3-2)** | 기본 수준에서 `audio.pcm` 열어 sha 계산 | S3-2 `audio.pcm` 열기 0 |
| **GI-21(r3 S3-1)** | STRUCTURE가 journal 전체를 읽어 줄 수를 셈(r2 모양) | r3 journal 읽기 ≤ 4 KiB |
| **GI-22(r3 S3-1)** | STRUCTURE가 마지막 줄 검사를 건너뜀 | r3 찢긴 마지막 줄 |
| **GI-23(r3 O-1)** | inventory 중단에 공용 INTERRUPTED 줄도 찍음 | E 중단(공용 줄 0) |
| **GI-24(봉인)** | 끝 4 KiB 안에 줄이 없으면 넓히지 않고 `bundles_bad` | 봉인 넓힘 갈래(10 KiB 줄) |

## 5. 열린 것

- 계약 결정 1·2·6에 따라 X·B·S3-2 기대가 바뀐다.
- 큰 S 행(3000 세션 tree 만들기)은 module fixture로 한 번 만든다. 메모리 기준은 구현 첫 측정에서 상수를 확인한다.

---

<!-- impl-note-1.md sha256 dc85a98f6bf5565fab0fff5c9f52c3fe4825df35f2eb06ad42a1ddfaeb523602 (appended unchanged) -->

# GF-10 구현 추록 1 — 봉인 해석과 구현 결정(코드 작성 전 봉인)

- **작성:** rcy-claude-pb, root 배정 r363
- **봉인 문서:** `build/c3-gf/gf10/seal/gf10-inventory-cases.md` `f349292a`. 그 bytes는 바꾸지 않는다.
  - 이 추록은 봉인 계약·행을 구현하려고 정한 해석이다. 봉인 확인(p9)이 S2 이상을 내면 그때 맞춘다(r363).
- **probe(코드 변경 전, 읽기 전용):** scratch tree에서 `inspect_current`를 A축 입력마다 불렀다. 결과는 아래 I-2와 같다.

## I-1. 선행 의존: a-2a는 아직 사슬에 없다

- 계약 §4의 선행 G-P09a a-2a(`MaintenanceFacade.inspect_current`, `staged_name`, `read_format_one` 공용 규칙)는 사슬 머리 `64af9192`에 없다.
  - a-2a는 pA 후보(`build/g-p09a/a2a/`, 상태 PARTIAL, HEAVY 대기)에만 있다.
- **구현 tree:** `git archive 64af9192` 위에 a-2a 후보 11파일을 그 `sha256.txt` 그대로 얹는다.
  - a-2a 파일들의 기준 bytes는 `5bf2dd2b`와 `64af9192`에서 같아 충돌이 없다.
  - GF-10 후보에는 GF-10 파일만 둔다. a-2a 파일은 의존 입력이고 내 산출이 아니다.
- **공개 순서:** a-2a가 먼저이고, 그다음이 GF-10이다. a-2a가 공개 전에 바뀌면 GF-10을 다시 얹고 단일 모듈을 다시 돈다.

## I-2. `database` 칸

- 호출은 `MaintenanceFacade().inspect_current(DatasetLayout(root, (RolePath("library", root / "library.sqlite"),)))` 하나다.
  - library 역할만 넘긴다. `security.sqlite`는 넘기지도 읽지도 않는다(C-4).
- 정상 반환이면 `{"kind": schema.kind, "code": schema.reason}`이다.
- `MaintenanceError`면 `{"kind": null, "code": error.code}`이다.
  - 삭제 이력이 staged이거나 손상이면 a-2a가 `MAINTENANCE_RESUME_REQUIRED`(QUARANTINED)를 낸다.
  - source `-shm`이 있으면 `MAINTENANCE_BUSY`를 낸다.
- **probe 사실(`64af9192` + a-2a):**

| 입력 | kind / code |
|---|---|
| `Library(root)`가 만든 DB(물리 1) | `KNOWN_LEGACY` / `MIGRATION_REQUIRED` |
| 파일 없음 · 쓰레기 bytes · 1/3로 자른 파일 · a-2 `to_corrupt` | `INDETERMINATE` / `SCHEMA_INSPECTION_UNAVAILABLE` |
| a-2 `to_partial` | `INVALID` / `SCHEMA_COMPONENT_MISMATCH` |
| a-2 `to_future3` | `UNSUPPORTED` / `UNSUPPORTED_SCHEMA` |
| a-2 `to_current2` | `CURRENT` / `NONE` |
| 루트에 `.deletion-stage-<32hex>.json` | `MaintenanceError("MAINTENANCE_RESUME_REQUIRED")` |

- **A축 이름표:** 봉인 A축의 "정상(CURRENT)"과 "부분 스키마(INDETERMINATE)"는 설명용 이름이다. oracle은 봉인 §3대로 "같은 root의 `inspect_current` 결과와 같음"이다.
  - A 정상 행은 두 입력(Library DB = `KNOWN_LEGACY`, `to_current2` = `CURRENT`)으로 돈다. 행 수는 그대로고 시험 매개변수만 하나 는다.
- **"DB 정상" note(C-1 3):** kind가 `CURRENT` 또는 `KNOWN_LEGACY`일 때 붙인다. 둘 다 일반 Library가 여는 판이다.

## I-3. `deletion_history` 4값(a-2a 공용 규칙)

- 판정 순서:
  1. 루트 바로 아래 항목 이름이 a-2a `staged_name`에 맞으면 **STAGED**다.
  2. `deletion-journal`이 없으면(lstat `FileNotFoundError`) **MISSING**이다.
  3. `read_format_one(root)`가 성공하면 **VALID**다. 그 `records`의 키가 삭제 요청 세션 집합이다.
  4. `read_format_one`이 `ValidationError`·`ValueError`를 내면 **QUARANTINED**다. journal이 파일이거나, `.tmp-`가 있거나, 레코드가 손상된 경우다.
- 이 판정 중 그 밖의 `OSError`가 나면 첫 줄 없이 입장 오류 `{"error": "INVENTORY_READ_FAILED"}`, 종료 1이다.
  - a-2a도 `OSError`를 내용 손상으로 바꾸지 않는다.
- **C 작업 파일 행과의 관계(봉인 해석):**
  - 루트의 `.deletion-stage-<32hex>.json`·`.deletion-atomic-<32hex>.json`은 a-2a 공용 규칙상 staged 파일이다. 그래서 첫 줄은 `STAGED`가 된다(B STAGED 행과 같은 입력).
  - C 행의 "세지 않고 결과 영향 0"은 **세션 줄**(세는 칸)에 대한 단언으로 구현한다.
  - 시험은 같은 tree에서 작업 파일을 뺀 경우와 세션 줄이 bytes까지 같음을 보고, 첫 줄은 `STAGED`라고 단언한다.

## I-4. 오류 code 닫힌 집합

| 때 | 출력 | 종료 |
|---|---|---|
| 루트가 없거나 디렉터리가 아님 | `{"error": "LIBRARY_ROOT_MISSING"}` | 1 |
| UNC·네트워크 drive·reparse·hardlink 루트, 또는 `sessions`·`.writer.lock`이 안전 검사 실패 | `{"error": "LIBRARY_ROOT_UNSAFE"}` | 1 |
| lock을 열거나 걸지 못함(lock 파일 없음 제외) | `{"error": "LIBRARY_BUSY"}` | 1 |
| 첫 줄 전 `OSError`(이력 판정 등) | `{"error": "INVENTORY_READ_FAILED"}` | 1 |
| 첫 줄 전 그 밖의 예외 | `{"error": "INTERNAL_ERROR"}` | 1 |
| 세션 중 `OSError`(`FileNotFoundError`·`NotADirectoryError` 제외) | 끝 줄 `error: "INVENTORY_READ_FAILED"` | 1 |
| 세션 중 그 밖의 예외 | 끝 줄 `error: "INTERNAL_ERROR"` | 1 |
| `KeyboardInterrupt`(첫 줄 전 포함) | 끝 줄 `error: "INTERRUPTED"`(첫 줄 전이면 `sessions: 0`) | 130 |
| lock 없이 시작했는데 끝에 `.writer.lock`이 있음 | 끝 줄 `error: "LIBRARY_CHANGED"` | 1 |

- **세션 안:**
  - 경로 안전 실패(`ValidationError`)면 `inspection_error: "INSPECTION_UNSAFE"`다. 따라가지 않는다.
  - 걷는 도중 항목이 사라지면(`FileNotFoundError`·`NotADirectoryError`) `"INSPECTION_UNAVAILABLE"`이다.
  - 둘 다 세는 칸(`tracks`·`staging_entries`·`quarantine_entries`·`manifest`·`manifest_generation`)을 null로 둔다. `deletion_requested`는 이력에서 오므로 그대로 둔다.
- **bundle 안:** 파일 없음·정규 파일 아님·`ValidationError`·`ValueError`·`KeyError`·`TypeError`는 `bundles_bad`다. 손상이지 실행 오류가 아니다.
- **E 행:** 셋째 세션의 `PermissionError`(OSError)는 위 표대로 `INVENTORY_READ_FAILED`다.

## I-5. STRUCTURE 세부(C-6 봉인 규칙 구현)

- descriptor, `audio.pcm`, `blocks.jsonl`이 모두 정규 파일(lstat)이어야 한다.
- descriptor는 `read_json` + `ChunkDescriptor.from_dict`이고, 위치 일치(`relative_path`의 마지막 6부분 = bundle 경로)를 본다. FULL의 `_verified`와 같은 조건이다.
- `audio.pcm`은 lstat 크기 = `byte_count`이고, 열지 않는다.
- **끝 읽기:**
  - `_safe.open_file`로 연다. 크기는 fstat이고, > 0이어야 한다.
  - 끝 `min(size, 4096)` bytes를 읽는다.
    - `\n`으로 끝나지 않으면 bad(찢김)다.
    - 마지막 `\n` 앞의 `\n`을 찾으면 그 뒤가 줄이다.
    - 창이 파일 전체면 파일 전체가 줄이다.
  - 못 찾으면 **앞쪽 모자란 부분만** 더 읽어 창을 `min(size, 65537)`로 넓힌다. 그래서 합계는 ≤ 64 KiB + 1이다.
  - 그래도 줄 시작이 없으면 bad(과대)다.
- 줄 검사는 봉인 C-6대로다: 엄격 JSON(≤ 64 KiB), 키 집합, `schema`, `record_sha256`, `offset + length = byte_count`, `metadata.sequence = last_sequence`, `fragment_index + 1 = fragment_count`.
- **FULL:** 세 파일 lstat 정규 확인 뒤 `verify_bundle`이다.

## I-6. 줄 칸

- 세션 줄 칸은 C-2 목록에 `"manifest_generation": int | null`을 더한다.
  - C-4 "manifest가 VALID면 그 generation만 적는다"를 따른 것이다. VALID이고 `generation`이 0 이상 정수일 때만 값이 있다.
  - C-2 목록에 없는 칸이라 봉인 확인에 알린다.
- `seconds`는 `bundles_ok` bundle마다 `frame_count / sample_rate`를 더하고 `round(·, 6)`한다.
- **세션 열거:**
  - `sessions/` 바로 아래에서 `identifier`를 통과한 이름만 이름순으로 본다.
  - 디렉터리면 걷는다. reparse·symlink면 `INSPECTION_UNSAFE` 줄을 낸다. 파일·모르는 이름은 건너뛴다(세지 않음).
- **세션 안 열거:**
  - `tracks/<track>/<epoch>/<bundle>`에서 이름이 `identifier`가 아니거나 디렉터리가 아니면 건너뛴다.
  - 따라가기 전에 `check_path`로 본다. bundle은 세 파일까지 본다(library `_inspect_media_path`와 같다).
  - `epochs`는 트랙 아래 epoch 디렉터리 수다.
- **notes(닫힌 문구):**
  - 늘: "동의·편집·전사·요약·작업 이력은 복원하지 않음"
  - kind가 CURRENT·KNOWN_LEGACY이면: "DB 정상 · 일반 `list`를 쓰세요"
  - 이력이 VALID가 아니면: "삭제 이력 확인 불가 · 삭제 요청된 세션이 섞여 있을 수 있음"

## I-7. lock

- `.writer.lock`을 `check_path`로 본다. 그다음 `O_RDWR | O_BINARY | O_NOFOLLOW`로 연다(`O_CREAT` 없음).
  - `FileNotFoundError`면 lock 없이 진행한다.
  - 열린 fd가 이름과 같은 파일이고(dev·ino), 정규 파일이며 nlink 1이 아니면 `LIBRARY_ROOT_UNSAFE`다.
- byte 0에 비차단 lock을 건다(Windows `msvcrt.locking(LK_NBLCK, 1)`, 그 밖 `flock`). 실패하면 `LIBRARY_BUSY`다.
- 쓰지 않는다. 끝(`finally`)에 풀고 닫는다.

## I-8. 구조와 시험 seam

- `recoryn.app.inventory.run_inventory(root, *, verify, emit) -> int`이다. CLI는 줄마다 flush하는 JSON emitter를 넘긴다.
  - 큰 S 메모리 행은 버리는 emitter로 잰다. capsys 버퍼가 O(S)라서다.
- 제품 seam은 0이다. 시험은 다음을 monkeypatch한다.
  - 모듈 함수 `_session_line`: Event 붙잡기, 셋째 세션 OSError·KeyboardInterrupt 주입
  - `recoryn.storage._safe.open_file`(모듈 속성으로 부른다), `os.open`, `io.open`·`builtins.open` spy
- CLI는 `main()`에서 `gui` 분기 다음, `Library` import 앞에서 돌아온다. 공용 try 밖이다.
- **"다른 옵션 충돌 거절" 행:** `inventory --page-size 3`, `inventory SID`, `inventory --verify --verify=x`를 넣으면 argparse 종료 2이고 루트를 만들지 않는다.

## I-9. 메모리 상수

- 큰 S 행의 "peak(3000) − peak(300) ≤ 2 700 × 512 B"는 봉인 수치다.
- 세션 모양은 트랙 둘이고 각 epoch 하나(bundle 0)다. 3,000개를 module fixture로 한 번 만든다.
- 구현 첫 측정에서 스트리밍 판과 모으기 판(GI-8 모양)의 세션당 증가를 재어 보고서에 적는다. 모으기 판이 512 B를 넘지 못하면 행 모양을 바꾸지 않고 보고한다.

## 운영

- 이 추록은 코드 작성 전에 쓴다. 봉인 기록은 `impl-note-1.json`이다.

---

<!-- impl-note-2.md sha256 7f185c1fbc2ad802b5aea050d69fad6991e5eb417ef77aaec046d51f36d268cd (appended unchanged) -->

# GF-10 구현 추록 2 — 출력 문구를 locale에 안전하게(코드 작성 전 봉인)

- **작성:** rcy-claude-pb, root 배정 r363. 추록 1 `dc85a98f`에 더하고, 추록 1의 I-6 notes 문구와 봉인 C-6 도움말 문구를 갈음한다.
- **사실:** `PYTHONIOENCODING=cp1252`에서 `print("동의")`가 `UnicodeEncodeError`로 끝난다(이 PC에서 확인).
  - Python 3.13 Windows의 pipe stdout은 locale 인코딩이고, 영문 Windows와 CI runner는 cp1252다.
  - 지금 CLI 출력과 도움말은 ASCII다(`cli.py` 비ASCII는 2 byte이고 주석이다).
  - 봉인 계약의 한국어 notes·도움말을 그대로 내면, 그런 환경에서 inventory 첫 줄과 `--help`가 traceback으로 끝난다(GS-P03c 닫힌 줄 규칙 위반).

## I-10. notes는 닫힌 ASCII code, 도움말은 영어

- **notes:**

| code | 봉인 계약의 뜻(한국어 문구) | 조건 |
|---|---|---|
| `CONSENT_AND_HISTORY_NOT_RESTORED` | 동의·편집·전사·요약·작업 이력은 복원하지 않음(C-4) | 늘 |
| `DATABASE_READABLE_USE_LIST` | DB 정상 · 일반 `list`를 쓰세요(C-1 3) | kind가 CURRENT·KNOWN_LEGACY |
| `DELETION_HISTORY_UNCONFIRMED` | 삭제 이력 확인 불가 · 삭제 요청된 세션이 섞여 있을 수 있음(C-2) | 이력이 VALID가 아님 |

- **도움말(영어):** 봉인 C-6 도움말의 네 요점을 모두 담는다. CLI 행의 단언은 이 네 요점의 영어 낱말이다.
  - 읽기 전용(read-only)
  - 복원 아님(consent, edits and job history are not restored)
  - 실행 중 열기 불가(the app and other commands cannot open this library while it runs)
  - `--verify` 비용(reads all audio and journal records, about 1.2-1.6x the audio size)
  - 기본 검사의 한계(file sizes and the last journal record only)
  - stdout 불완전 규칙(AD-10)도 담는다.
- **시험:** `PYTHONIOENCODING=cp1252` 하위 프로세스에서 `inventory`와 `inventory --help`가 traceback 없이 끝난다. 이 단언은 CLI 행 안에 둔다(행 수 불변).
- 봉인 확인(p9)과 root에 알리는 편차다. 한국어 문구로 돌리려면 출력 인코딩 결정(예: UTF-8 강제)이 따로 필요하다.

---

<!-- impl-post-1.md sha256 9e276a78a81bb8ef7dfa63cf156beded2234a2b2367b6ffa6d7f6a1cbc0f8228 (appended unchanged) -->

# GF-10 구현 관측 기록 post-1(추록 1·2 봉인 뒤)

- **작성:** rcy-claude-pb. 추록 1 `dc85a98f`·추록 2 `7f185c1f`의 bytes는 바꾸지 않는다. 아래는 그 뒤 측정·실행에서 바꾼 것과 이유다.

## P-1. 하위 항목 안전 검사를 한 단계로(제품, 측정)

- **관측:** 세션 3,000개(트랙 둘, epoch 하나) tree에서 한 실행이 10.0 s였다. 대부분이 `_safe.check_path`의 조상 전체 lstat이었다.
  - 항목마다 경로 깊이(scratch 약 13단계)만큼 lstat한다. 세션당 약 6회 × 13 = 78 lstat이다.
- **고침:** `_entry(path)` 하나로 그 항목만 lstat해 `check_path`와 같은 규칙을 적용한다: link·reparse 거절, 정규 파일 nlink 1, 정규 파일·디렉터리만.
  - 조상은 내려오는 길에 이미 검사했다. 루트는 `root_path`(= `check_path`)로, 그 아래 디렉터리는 들어가기 전에 본다.
  - 파일을 여는 곳(`read_json`·`open_file`·`verify_bundle`)은 그대로 `check_path`를 거친다.
- **결과:** 같은 tree에서 3.3 s다. 추록 1 I-6의 "따라가기 전에 `check_path`로 본다"는 이 한 단계 검사로 구현했다. 보장(따라가기 전 그 항목이 link·reparse·hardlink·특수 파일이 아님)은 같다.

## P-2. 메모리 상수(추록 1 I-9의 첫 측정)

- 세션 300 대 3,000, 버리는 emitter, 따로 한 번 데운 뒤 `tracemalloc` peak을 쟀다.

| 판 | 세션당 peak 증가 |
|---|---|
| 스트리밍(후보) | **62.7 B**(이름 목록) |
| 모으기(GI-8 모양: 줄을 list에 보관) | **940.9 B** |

- 봉인 문턱 512 B는 두 판을 양쪽 모두 1.8배 이상 차이로 가른다. 행 모양(트랙 둘·epoch 하나·bundle 0)을 그대로 쓴다.

## P-3. W oracle: `DirEntry.stat()` 대신 `os.lstat`(시험)

- **관측:** B4(이력 QUARANTINED)에서 W가 실패했다. `deletion-journal/` 디렉터리 mtime이 실행 전후로 +1.13 s 달랐다.
- **판별:**
  - 같은 순서를 진단 시험(scratch만, 지웠다)으로 재현했다.
  - inventory를 돌리지 않고 snapshot 두 번만 해도 값이 달랐다. 반면 `os.stat(deletion-journal).st_mtime_ns`는 파일 생성 뒤 내내 같았다.
  - 원인은 Windows `os.scandir`의 `DirEntry.stat()`이 부모 디렉터리 색인에 복제된 정보를 준다는 점이다. NTFS는 하위 디렉터리 mtime의 그 사본을 늦게 갱신한다. 제품 쓰기가 아니라 oracle 결함이다.
- **고침:** snapshot은 항목마다 `os.lstat(entry.path)`로 실제 레코드를 읽는다. 그 뒤 45행이 모두 통과했다.

## P-4. D1: 다른 프로세스가 쥔 lock 파일은 읽을 수 없다(시험)

- Windows byte-range lock은 필수 잠금이다. 그래서 다른 프로세스가 byte 0을 쥐면 그 파일의 `read_bytes()`가 `PermissionError`다.
- **고침:** D1의 W는 이름 집합(`os.walk`)과 lock 파일 lstat(크기·mtime)으로 본다. `run(w=False)`이면 snapshot을 아예 찍지 않는다.

## P-5. 첫 줄 출력도 중단 처리 안으로(제품)

- 판독 중에 찾았다. 첫 줄 `emit`이 두 try 사이에 있었다. 그 순간 `KeyboardInterrupt`가 오면 닫힌 끝 줄 없이 traceback이 났다.
- 첫 줄 `emit`을 세션 try 안으로 옮겼다. 중단이면 `{"sessions": 0, "complete": false, "error": "INTERRUPTED"}`, 130이다.

## 실행(조립 tree = `64af9192` + a-2a 후보 11파일 + GF-10 후보, `-W error::ResourceWarning`)

| 실행 | 결과 |
|---|---|
| `tests/integration/test_inventory.py` LF | 45 passed(17.0 s) |
| `tests/e2e/test_cli_inventory.py` LF | 5 passed(2.1 s) |
| 같은 두 모듈 CRLF(archive `core.autocrlf=true` + a-2a·후보 CRLF) | 45 · 5 passed |
| 회귀 단일 모듈 LF: `test_cli` · `test_gsp03c_cli_catch_all` · `test_gsp03b_cli_output` | 7 · 13 · 49 passed |
| ruff check · format(4파일), mypy strict(`src/recoryn` 94파일) | 통과 |

---

<!-- impl-note-3.md sha256 ca5a51d91138bd6579df4c29973d303bc567866851fd34cd3eb627d02cabd380 (appended unchanged) -->

# GF-10 구현 추록 3 — 코드 검토 r1 반영(시험 편집 전 봉인)

- **작성:** rcy-claude-pb, root 배정 r404
- **근거:** 판정 `build/c3-gf/gf10/decisions-r5.json`, 검토 `impl/review-root-r1/report.md` `27aa1ff4`(S2 1·S3 2)
- 봉인 문서 `f349292a`, 추록 1 `dc85a98f`·2 `7f185c1f`, post-1 `9e276a78`의 bytes는 그대로다.
- root가 추록 2(닫힌 ASCII code·영어 도움말)와 `manifest_generation` 칸을 수락했다(판정 r5 O-1).
- **제품 bytes 변경 0.** 바뀌는 것은 시험과 문서뿐이다.

## I-11. W oracle에 루트 디렉터리 자신의 mtime(S2-1)

- 모든 행의 snapshot에 `os.lstat(root).st_mtime_ns`를 넣는다. 루트 바로 아래에서 파일을 잠깐 만들었다 지우면(예: SQLite `-wal`·`-shm`·`-journal`) 이 값이 바뀐다.
- **V9만 이 칸을 뺀다:** 시험 자신이 실행 중 `.writer.lock`을 만들기 때문이다. 대신 `.writer.lock`을 뺀 나머지 항목은 그대로 비교한다.
- 루트가 없거나 파일인 행(S1·S2), UNC 루트 행은 지금처럼 "여전히 없음·같은 bytes"이거나 W 해당 없음이다.

## I-12. "루트 아래 경로 `sqlite3.connect` 0" spy(S2-1)

- **대상:** A 행 일곱 매개변수 모두(A1·A1b·A2~A6)
- **방법:** 명령 동안 `sqlite3.connect` 호출 인자를 기록한다.
- **단언:**
  - 정규화한 경로가 루트 아래인 호출은 0이다.
  - **양성 대조:** DB 파일이 있는 행(A2 "파일 없음" 제외)에서는 루트 밖(a-2a `inspect_current`의 TEMP 사본) connect가 1번 이상 기록된다. spy가 실제로 connect를 본다는 증거다.
  - A2는 a-2a가 파일이 없으면 열지 않으므로 connect가 0이다(그것도 단언한다).
- **GI-2 기대 행:** 봉인 §4는 "A 쓰레기·잘린 파일(W)"이었다. 실제로 쓰레기 파일 `connect` + `PRAGMA`는 W에 흔적을 남기지 않아, 구현 r1은 GI-2 기대를 기록 없이 A2·A1로 바꿨다(검토 S2-1).
  - 이 추록부터 GI-2를 죽일 행은 **A 일곱 모두**다. connect spy가 잡고, A2는 W(`library.sqlite` 생성)도 잡는다.
  - `mutants/GI-2.json`의 기대를 A1·A1b·A2~A6으로 바꾼다. 슬롯 변이 때 A1이 GI-2를 죽이는지 확인한다(판정 r5).

## I-13. 새 행 둘(S3-1)

| ID | 입력 | 기대 |
|---|---|---|
| **S4** | (가) 루트 `\\server\share\lib`(UNC 문자열) | (가) `{"error": "LIBRARY_ROOT_UNSAFE"}` 한 줄, 종료 1. UNC 판정은 문자열만 보므로 파일 시스템 접근이 없다. W 해당 없음 |
| | (나) 루트가 junction(로컬 tmp, 대상 폴더에 세션 하나) | (나) 같은 한 줄, 종료 1. W: junction 자신과 대상 폴더 snapshot이 같다. 대상 쪽 `os.scandir`·open 0이다(따라가지 않음) |
| **E3** | `run_inventory`에 첫 `emit`(첫 줄)에서 `KeyboardInterrupt`를 내는 emitter | 그다음 emit 기록이 정확히 `[{"sessions": 0, "complete": false, "error": "INTERRUPTED"}]`이고, 반환 130. 공용 `recovery_available` 줄 0. W |

- 행 수: 봉인 45 + 이 추록 2 = **47**(통합 모듈에 둘 다)

## I-14. 알려진 공백(행 없음, 판독·probe만)

| code·상태 | 나오는 때 | 왜 행이 없나 |
|---|---|---|
| `LIBRARY_ROOT_UNSAFE`: `sessions` junction, lock 파일 hardlink·식별 불일치, 네트워크 drive(type 4)·없는 drive | 루트 아래 구성요소의 안전 검사 실패 | 같은 `_Stop` 경로다. S4가 대표하고, 하드 링크·drive type은 실장비 성격이다 |
| 입장 `INVENTORY_READ_FAILED` | 이력 판정 중 `OSError`(검토 O-2: 이 경우 inventory 전체가 멈춤) | 계약 변경 없이 유지(판정 r5가 요구하지 않음). 주입하려면 a-2a `inspect_current`와 GF-10 `_history`를 함께 흔들어야 한다 |
| 입장·세션 중 `INTERNAL_ERROR` | 예상하지 못한 예외 | 닫힌 줄 형태는 E1(세션 중 `INVENTORY_READ_FAILED`)과 같은 갈래 구조다 |
| 세션 `INSPECTION_UNAVAILABLE` | 걷는 도중 항목이 사라짐 | 경쟁 주입이 필요하다. 출력 칸 형태는 C6(`INSPECTION_UNSAFE`)과 같다 |
| `.writer.lock`이 디렉터리 | `LIBRARY_BUSY`(검토 O-3) | 판독으로 기록만 한다 |

## I-15. 운영 기록(S3-2)

- 실행 로그마다 첫 줄에 시작 때 커밋 여유를 적는다.
- r3 산출에 `candidate.diff`를 넣는다.
- `impl/sha256.txt`(r1)는 r1 산출 목록이다. r2부터는 각 폴더의 `sha256.txt`가 대신한다(r2 `impl/r2/sha256.txt`, r3 `impl/r3/sha256.txt`).

---

<!-- impl-post-2.md sha256 61159a32ebc20a3dbc296214784ea9162234b092efa8a685041d8a2a057409b4 (appended unchanged) -->

# GF-10 구현 관측 기록 post-2(추록 3 봉인 뒤)

- **작성:** rcy-claude-pb
- **고정된 bytes:** 추록 3 `ca5a51d9`(2026-12-26T18:28:58Z, 시험 편집 전)와 앞 봉인·추록·post-1은 바꾸지 않는다. 아래는 그 뒤 편집·실행의 기록이다.

## Q-1. GI-2 기대 행의 이력(판정 r5 S2-1 "post 기록에")

| 판 | GI-2 기대 행 | 근거 |
|---|---|---|
| 봉인 §4 | A 쓰레기·잘린 파일(W) | 봉인 문서 |
| 구현 r1·r2 `mutants/GI-2.json` | A2·A1 | **기록 없이 바뀌었다**(검토 S2-1). 쓰레기·잘린 파일에 `connect` + `PRAGMA`를 하면 W에 흔적이 남지 않아, 봉인 행이 이 변이를 죽이지 못한다는 것을 r1 작성 때 알고도 문서에 적지 않았다 |
| **r3(추록 3 I-12)** | **A 일곱 모두**(A1·A1b·A2~A6) | "루트 아래 `sqlite3.connect` 0" spy가 잡는다. A2는 W(새 `library.sqlite`)로도 잡는다. 정의 `r3/mutants/GI-2.json`(`tools/make_mutants.py`) |

- 슬롯 변이 때 A1(그리고 일곱 모두)이 GI-2를 죽이는지 확인한다. 아직 실행 0이다.

## Q-2. 고친 것(시험만, 제품 bytes 0)

- **`snapshot()`:** 루트 디렉터리 자신의 mtime을 `"<root mtime>"` 키로 넣는다.
  - V9는 시험이 만든 `.writer.lock`과 함께 이 키를 양쪽에서 뺀다.
  - D1(lock이 다른 프로세스에 잡혀 읽을 수 없음)은 원래 이름 집합과 lock stat만 보므로 그대로다.
- **A 행:** 명령 동안 spy로 `sqlite3.connect`를 기록한다.
  - 루트 아래 경로 0
  - DB 파일이 있는 여섯 행은 루트 밖(a-2a TEMP 사본) connect가 1번 이상 있다(양성 대조)
  - A2는 connect 0
- **새 행:**
  - S4: UNC 루트 → `LIBRARY_ROOT_UNSAFE`. spy 인자에 "server" 0이다. junction 루트도 → 같은 줄이고, 대상 snapshot이 같으며 대상·링크 아래 open·scandir 0이다.
  - E3: 첫 줄 emit 중 `KeyboardInterrupt` → `[{"sessions": 0, "complete": false, "error": "INTERRUPTED"}]`, 130, W
- 통합 모듈은 47행(봉인 45 + 추록 3의 2)이 시험 47개다(A1b 매개변수·V7 둘·S4 한 함수에 두 갈래 포함, 행 수와 node 수가 우연히 같다).

## Q-3. 실행(`runs/`, 기준 `93ea258b` + a-2a r3 13파일 + GF-10 r3 5파일, 로그 첫 줄에 시작 때 커밋 여유)

| 실행 | 시작 때 여유 | 결과 |
|---|---|---|
| `lf-1/test_inventory` | 9.94 GB | **47 passed** |
| `lf-1/test_cli_inventory` | 9.54 GB | **5 passed** |
| `crlf-1/test_inventory` | 9.49 GB | **47 passed** |
| `crlf-1/test_cli_inventory` | 9.64 GB | **5 passed** |
| ruff check·format(시험 모듈) | — | 통과(형식 변경 0) |

- 제품 bytes가 r2와 같아 CLI 회귀 셋(`test_cli`·`gsp03b`·`gsp03c`)은 다시 돌리지 않았다. r2 결과(7·13·49 passed)가 그대로다.

---

<!-- impl-note-4.md sha256 259e1cd0d7d0b1e389150a41cf875e17c63065f99c0908b218f1b998ce38a7b4 (appended unchanged) -->

# GF-10 구현 추록 4 — 사슬 맨 위 재기준(후보 bytes 만들기 전 봉인)

- **작성:** rcy-claude-pb, root 배정 r423
- **근거:** 판정 `build/c3-gf/gf10/decisions-r6.json` `fa2a8da9`(코드 검토 닫힘, HEAVY 대기), GF-14 검토 기록 R-5(`c95dab89:docs/reviews/gf-14-review.md:160-161`)
- 봉인 문서 `f349292a`, 추록 1 `dc85a98f`·2 `7f185c1f`·3 `ca5a51d9`, post-1 `9e276a78`·post-2 `61159a32`의 bytes는 그대로다.
- **r4는 재기준만 한다.** 제품·시험·문서의 뜻은 바꾸지 않는다. r3 5파일 중 병합이 필요한 것은 `cli.py` 하나다.

## I-16. 새 기준

- **기준:** 사슬 맨 위 `c95dab891e1719fa1a756f595a9a862891f2c7a6`(GF-14). a-2a 공개본 `f73b4a8a`를 포함한다.
- **r3 기준과의 차이:** r3은 `93ea258b` + a-2a r3 후보 13파일 overlay였다(`r3/tools/run.py`).
  - `c95dab89`에서 overlay 13파일 중 11파일은 bytes가 같다.
  - `storage/library.py`는 CLOCK-STEP·TPOST·GF-14 병합으로 다르다.
  - `tests/integration/test_migration_backup.py`는 a-2a r4 MAG-14 행으로 다르다.
- **r4 tree:** `git archive c95dab89` + GF-10 후보 5파일. a-2a overlay는 없다.

## I-17. 파일별 방법

| 파일 | 사슬에 대응 파일 | 방법 |
|---|---|---|
| `src/recoryn/app/inventory.py` | 없음(새 파일) | r3 bytes 그대로(`7183b344`) |
| `tests/integration/test_inventory.py` | 없음 | r3 bytes 그대로(`bf87b267`) |
| `tests/e2e/test_cli_inventory.py` | 없음 | r3 bytes 그대로(`483e7ee9`) |
| `docs/testing/gf10-inventory-cases.md` | 없음 | r3 bytes 그대로(`168fe43d`). 재기준 사실은 이 추록과 보고에 적는다 |
| `src/recoryn/cli.py` | 있음(GF-14가 +14·−1) | `git merge-file -p`로 3-way 병합한다. base `93ea258b:src/recoryn/cli.py`(blob `d1c543e`), ours r3 후보(`c8ecf0fb`), theirs `c95dab89:src/recoryn/cli.py`(blob `081154b`) |

## I-18. 병합 수락 규칙(병합 전에 정함)

1. **충돌 0.** 충돌이 나면 멈추고 root에 보고한다. 손으로 풀지 않는다.
2. **양쪽 차이 보존:**
   - (가) 병합본 대비 `c95dab89` 차이 = r3의 GF-10 hunk 셋(subparser·`_print_flushed`·inventory 분기)과 같은 추가 줄
   - (나) 병합본 대비 r3 차이 = GF-14 hunk 둘(import 두 줄·`StorageRootRejected` except 갈래)과 같은 줄
   - 도구가 줄 집합으로 단언한다.
3. **순서 의미:**
   - inventory 분기는 GF-14의 import(`from recoryn.app.storage_root import storage_root_text`, `StorageRootRejected`)보다 앞이고, 공용 `try`(`with Library(args.root)`) 밖에 남는다. GF-10 계약 "Library보다 먼저, 공용 try 밖"이다.
   - 그래서 GF-14의 `STORAGE_ROOT_*` JSON은 inventory에 나오지 않는다. inventory의 루트 입장은 자기 `_admit_root`(`_safe.root_path` + `check_path`)다.
     - UNC, 알 수 없는·없는·네트워크 드라이브(GetDriveType 0·1·4), 경로 구성요소(조상 포함) 링크 → `LIBRARY_ROOT_UNSAFE`
     - 동기화 폴더 → 읽는다(읽기 전용)
   - 이것은 GF-14 검토 기록 R-5와 GF-14 사례 RV-01·SR-07b(`root_path`는 동기화 판별을 부르지 않음)와 맞는다. 병합으로 바뀌지 않음을 확인한다.
   - GF-14 검토 머리의 "CLI 모든 명령에서 … `STORAGE_ROOT_*` 거부"에는 inventory가 설계된 예외로 남는다. 문서에 적을지는 root가 정한다.
4. **`_safe.root_path`의 사슬 변경**(GF-14가 drive type 조회를 `_drive_type`으로 옮김)은 뜻이 같아야 한다:
   - UNC → 거부, 0·1·4 → 거부, 그다음 `check_path`
   - 판독으로 확인하고, 시험 S4(UNC·junction 루트)가 실행으로 본다.
5. **변이 고정 문자열:** 24개 모두 r4 tree에서 고정 문자열 수 1이어야 한다. 특히 `cli.py`의 GI-12(두 편집)·GI-23이다. 도구가 단언한다.

## I-19. 실행

- 단일 모듈 LF 각 1회만 한다: `test_inventory`(기대 47 passed), `test_cli_inventory`(기대 5 passed).
- 한 번에 pytest 하나. 시작마다 커밋 여유 ≥ 3 GB(2 GB 미만 보류). 로그 첫 줄에 시작 때 여유를 적는다.
- 결과가 기대와 다르면 시험을 고치지 않는다. 기록하고 root에 보고한다.
- HEAVY(회귀 7모듈 LF·CRLF + 변이 24)는 `r4/tools/heavy.sh`로 슬롯 차례에 돈다. `run.py`는 BASE를 `c95dab89`로, a-2a overlay를 빼고, 나머지는 r3와 같다.

---

<!-- impl-note-5.md sha256 c52abdc500c181bd5321fd878d5f0a43afae556926abd9b20511164f76f9f258 (appended unchanged) -->

# GF-10 구현 추록 5 — 판정 r7 Q-1·Q-2 문서 반영(문서 편집 전 봉인)

- **작성:** rcy-claude-pb, root 판정 r426
- **근거:** 판정 `build/c3-gf/gf10/decisions-r7.json`(Q-1·Q-2), r4 보고 `impl/r4/report.md` `1a09888b`
- 봉인 문서와 추록 1~4·post-1·2의 bytes는 그대로다.
- **제품·시험 bytes 변경 0.** 바뀌는 것은 문서 셋이다.
- **GF-10 파일 집합(판정 r7):** 5 → 7. 새로 드는 것은 `docs/testing/gs-p03b-cli-output-cases.md`, `docs/testing/gs-p03c-cli-catch-all-cases.md`다. 둘 다 `c95dab89` blob에서 고친다.

## I-20. Q-1: inventory는 GF-14 "모든 CLI 명령 거부"의 설계된 예외

**사실(r4 보고 §2):**
- inventory 분기는 공용 `try`와 `Library` 생성보다 앞이다. 그래서 GF-14의 `STORAGE_ROOT_*` 거부(`Library.__init__`의 `active_store_root`)도, GS-P03c catch-all도 거치지 않는다.
- 루트는 자기 입장 `_safe.root_path` + `check_path`로 본다. UNC·네트워크·없는 드라이브·조상 포함 링크는 `{"error": "LIBRARY_ROOT_UNSAFE"}`와 종료 1이다.
- 동기화 폴더는 거부하지 않고 읽는다.
- 예상하지 못한 예외는 자기 닫힌 줄 `INTERNAL_ERROR`와 종료 1이다(사례 문서 `:350`·`:352`).

**넣을 문장(고정):**

1. **gs-p03b** §4의 GF-14 예외 문장 끝에 덧붙인다:
   > 단 `inventory`(GF-10, 판정 `build/c3-gf/gf10/decisions-r7.json`)는 설계된 예외다: `Library`를 만들지 않고 공용 try보다 먼저 자기 입장(`_safe.root_path`)으로 루트를 보므로 UNC·네트워크·없는 드라이브·링크는 `{"error": "LIBRARY_ROOT_UNSAFE"}`와 종료 1로 끝나고, 동기화 폴더는 거부하지 않고 읽는다(읽기 전용, `docs/testing/gf10-inventory-cases.md`).
2. **gs-p03c** 같은 자리의 GF-14 예외 문장 끝에 덧붙인다:
   > 단 `inventory`(GF-10, 판정 `build/c3-gf/gf10/decisions-r7.json`)는 설계된 예외다: 그 분기는 공용 try 밖이라 GF-14 거부도 이 catch-all도 거치지 않는다. 루트는 자기 입장(`_safe.root_path`)으로 보아 UNC·네트워크·없는 드라이브·링크는 `{"error": "LIBRARY_ROOT_UNSAFE"}`와 종료 1이고, 동기화 폴더는 읽는다. 예상하지 못한 예외는 자기 닫힌 줄 `INTERNAL_ERROR`(종료 1)로 끝난다(`docs/testing/gf10-inventory-cases.md`).
3. **GF-10 사례 문서:** 이 추록이 그대로 문서 끝에 붙는다.
   > inventory는 GF-14 "모든 CLI 명령이 거부된 루트에서 `Library` 생성 전에 끝난다"의 설계된 예외다. 읽기 전용이고 `root_path`를 써서 동기화 루트도 읽는다(GF-14 검토 기록 R-5, 사례 RV-01·SR-07b).

## I-21. Q-2: 알려진 위험 KR-1(동기화 폴더의 클라우드 전용 파일)

- 동기화 폴더(OneDrive·Dropbox 등) 안의 클라우드 전용 placeholder 파일을 inventory가 읽으면 동기화 클라이언트가 그 파일을 내려받는다.
  - 기본 검사도 세션마다 작은 JSON(manifest·descriptor)과 저널 끝(4 KiB, 넓혀도 65,537 bytes)을 읽는다.
  - `--verify`는 오디오와 저널 전부를 읽는다.
  - 크기만 보는 stat은 내려받기를 일으키지 않는다.
- 이것은 Recoryn이 외부 제공자로 보내는 전송이 아니다. GF-10은 이를 막지 않고 r4도 바꾸지 않는다(판정 r7 Q-2).
- **미검증:** 실장비 동기화 클라이언트에서 내려받는 양과 걸리는 시간, 오프라인일 때 읽기 실패가 `INVENTORY_READ_FAILED`·`complete: false` 중 어디로 드러나는지.

## I-22. 함께 고치는 것(GF-14 선례, 두 문서가 GF-10 파일 집합에 듦)

**머리 한 줄:** 두 문서의 GF-14 머리 줄 바로 뒤에 넣는다.
- gs-p03b:
  > - **GF-10(2026-12-27, `build/c3-gf/gf10/` 판정 r7).** 새 `inventory` 명령은 아래 GF-14 예외 문장의 설계된 예외다(그 문장 끝). CE 행은 `inventory`를 쓰지 않아 기대가 그대로다. `cli.py` 지금 줄 번호를 GF-10 줄 이동(`:69` 뒤 +18, `:199` 뒤 +23, `:505` 뒤 +32)에 맞췄다.
- gs-p03c: 같은 문장이다. 다만 "CE 행" 자리를 "CE-TYPE 행"으로 쓰고, "공용 try 밖이라 이 catch-all도 거치지 않는다"를 더한다.

**지금 줄 번호 다시 맞춤:**
- 대상은 두 문서의 "GS-P11b 뒤 위치" 절, 곧 GF-14가 `c95dab89`에 맞춘 지금 줄이다.
- 대응은 r4 병합 `cli.py`(`cd86f8ba`)의 hunk에서 온다:
  - `c95dab89` 줄 N이 69 이하면 그대로다.
  - 70~199는 N+18, 200~505는 N+23, 506 이상은 N+32다.
- 인용 줄 32개의 내용이 두 파일에서 같음을 확인했다.

| 문서 | 지금 | 새 |
|---|---|---|
| gs-p03b | UNC `:298`, 링크 `:309`, `mkdir` `:313`, `_export` `:321`, `check_management_history` `:519`, KBI `:569`, payload `:574` | `:321`, `:332`, `:336`, `:344`, `:551`, `:601`, `:606` |
| gs-p03b | LISTU `:523`, FINALIZE `:535`, RECOVER `:546`, DELETE `:552`, LIST `:159` | `:555`, `:567`, `:578`, `:584`, `:177` |
| gs-p03c | `_error_code` `:213-222`, `_deletion_error_code` `:235-242` | `:236-245`, `:258-265` |
| gs-p03c | `_retry_deletion` `:247`, `_simulate` `:266`, `_export` `:321` | `:270`, `:289`, `:344` |
| gs-p03c | `Library` import `:508`, `deletion` `:511-513`, preflight `:519` | `:540`, `:543-545`, `:551` |
| gs-p03c | 고유 호출 `:523`·`:525`·`:527`·`:535`·`:537`·`:546`·`:552`, LIST `:159` | `:555`·`:557`·`:559`·`:567`·`:569`·`:578`·`:584`, `:177` |
| gs-p03c | `_print(result)` `:555`, 그 뒤 `:556-568`, KBI `:569-571`, 5종 `:572-595`, catch-all `:596-608` | `:587`, `:588-600`, `:601-603`, `:604-627`, `:628-640` |

- 그대로 두는 것:
  - `_default_root` `:21-23`, parser default `:40`(69 이하)
  - 옛 기준 표(`e76cf56`·`8a11ecf`)·변이 표의 HEAD 줄. 그때의 기록이다.

## I-23. 실행

- 문서만 바뀐다. 두 gs 문서를 읽는 시험은 없다(`tests/` 안 이름은 docstring 둘뿐: `test_gsp03b_cli_output.py:6`, `test_gsp03c_cli_catch_all.py:12`). 그래서 다시 돌리지 않는다.
- r4 단일 모듈 결과(LF `test_inventory` 47, `test_cli_inventory` 5)는 그대로다.
- HEAVY는 r4 bytes(문서 포함 7파일)로 슬롯 차례에 돈다. 회귀 묶음의 `test_gsp03b_cli_output`·`test_gsp03c_cli_catch_all`이 제품 `cli.py`를 다시 본다.
