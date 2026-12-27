# GF-10 검토 기록

- 단위: 데이터베이스를 믿을 수 없는 library의 media 폴더를 읽기 전용으로 나열하는 `recoryn --root R inventory [--verify]`. Library를 만들거나 데이터베이스를 열지 않고, 기존 writer lock을 실행 내내 쥐며, root 아래에 아무것도 만들지 않는다. 작성·검토 이력은 아래 원문 표의 검토 보고에 있다. 공개 준비는 비작성자 rcy-claude-p9(이 단위의 봉인 검토자였고 구현·HEAVY 작성자는 아님), 공개 root rcy-claude04.
- 증거: HEAVY(판정 r8)는 잔류 process 검사 래퍼 아래 잔류 0, 회귀 LF·CRLF 각 168 passed, 변이 24/24 KILLED다. GI-15는 시험 본문의 `pytest.raises`가 'DID NOT RAISE'로 실패했고, 봉인 규칙(종료 코드)으로 KILLED다.
- 병합: `docs/testing/gs-p03b-cli-output-cases.md`에서 사슬 `1c919eb`의 한 토큰 변경과 GF-10의 줄 번호 갱신이 맞닿아 충돌했다. 공개 준비가 사슬의 그 한 줄을 GF-10 본문에 옮겨 풀었다(`merge-record.md`, 결과 − theirs = ours − base 단언). 문서 파일이라 실행에는 영향이 없다.
- WRITER와 함께 도는 확인은 이 commit의 CI가 맡는다. `inventory.py`는 WRITER가 바꾼 `chunks.py`에서 `verify_bundle`·`ChunkDescriptor`를 쓰지만, WRITER는 `ChunkWriter` 안쪽과 모듈 상수 `WRITE_BATCH_MS`만 더하거나 바꿨고 `verify_bundle`·`ChunkDescriptor`와 파일 형식은 같다.
- 부모: UI-STALE 공개 commit(그 부모는 `13470007`). UI-STALE과 바뀐 파일이 겹치지 않는다. 7파일만 `13470007` 위에 얹은 tree는 `c4aef81a`이고, 이 commit의 tree는 공개 기록에 적는다. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮긴다.
- 원문 42개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 설계 | `build/c3-gf/gf10/contract-draft.md` | `41ce1887db228d03` | 9194 | hash만 | 계약 r1 |
| 설계 | `build/c3-gf/gf10/case-space-draft.md` | `787346678368e2b8` | 4344 | hash만 | 경우의 수 r1 |
| 설계 | `build/c3-gf/gf10/r2/contract-draft.md` | `ff73b8f38697c2cf` | 13108 | hash만 |  |
| 설계 | `build/c3-gf/gf10/r2/case-space-draft.md` | `6b7f03ab0dc48b7e` | 7096 | hash만 |  |
| 설계 | `build/c3-gf/gf10/r2/report.md` | `69e367221a251fea` | 3003 | hash만 |  |
| 설계 | `build/c3-gf/gf10/r3/contract-draft.md` | `4e883a622190d3ef` | 16045 | hash만 | 계약 r3(판정 r3 수락) |
| 설계 | `build/c3-gf/gf10/r3/case-space-draft.md` | `68166478be63b544` | 7983 | hash만 |  |
| 설계 | `build/c3-gf/gf10/r3/report.md` | `306d11825860ff83` | 2260 | hash만 |  |
| 봉인 | `build/c3-gf/gf10/seal/gf10-inventory-cases.md` | `f349292a43e6d71d` | 26156 | hash만 | 봉인 경우의 수 |
| 봉인 | `build/c3-gf/gf10/seal/seal.json` | `3a31a642cc81261c` | 360 | hash만 |  |
| 봉인 | `build/c3-gf/gf10/seal/report.md` | `60b5fdf8da75e57d` | 1697 | hash만 |  |
| 검토 | `build/c3-gf/gf10/review-p8-r1/report.md` | `1a507d1222c67bd4` | 10866 | 아래 원문 |  |
| 검토 | `build/c3-gf/gf10/review-p8-r2/report.md` | `9c93c50701e89c13` | 7077 | 아래 원문 |  |
| 검토 | `build/c3-gf/gf10/review-p8-r3/report.md` | `0d011015ad032daa` | 4861 | 아래 원문 |  |
| 검토 | `build/c3-gf/gf10/review-p9-seal/report.md` | `5c42ecd4798d7857` | 3623 | 아래 원문 | 봉인 검토 |
| 검토 | `build/c3-gf/gf10/impl/review-root-r1/report.md` | `27aa1ff43834a4e9` | 3609 | 아래 원문 |  |
| 검토 | `build/c3-gf/gf10/impl/review-root-r3/report.md` | `c64d32ed4a56d843` | 1838 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/impl-note-1.md` | `dc85a98f6bf5565f` | 10249 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/impl-note-2.md` | `7f185c1fbc2ad802` | 2179 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/report.md` | `34ba58320f660da2` | 6207 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r2/report.md` | `2abae3d09232b64c` | 5228 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r3/impl-note-3.md` | `ca5a51d91138bd65` | 4465 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r3/report.md` | `5e175cab2176b0d1` | 4127 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/impl-note-4.md` | `259e1cd0d7d0b1e3` | 4386 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/impl-note-5.md` | `c52abdc500c181bd` | 6277 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/report.md` | `d1fa871165488e20` | 8155 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/heavy/note.md` | `a805ec1ed5bceae3` | 1998 | 아래 원문 | HEAVY 실행 전 기록 |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/heavy/note-seal.txt` | `fc46972ec338a9e1` | 394 | hash만 |  |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/impl/r4/heavy/report.md` | `54ce4838c45ac2a4` | 2454 | 아래 원문 | HEAVY(판정 r8 수락) |
| 구현·HEAVY 보고 | `build/c3-gf/gf10/publish-prep/merge-record.md` | `19211d2c24474982` | 2790 | 아래 원문 | 공개 기준 위 gs-p03b 사례 문서 병합(충돌 1, 해결) |
| 사후 관찰 | `build/c3-gf/gf10/impl/impl-post-1.md` | `9e276a78a81bb8ef` | 3882 | 아래 원문 |  |
| 사후 관찰 | `build/c3-gf/gf10/impl/r3/impl-post-2.md` | `61159a32ebc20a3d` | 2788 | 아래 원문 |  |
| 판정 | `build/c3-gf/gf10/decisions-r1.json` | `a167d6f8c724b07d` | 475 | hash만 |  |
| 판정 | `build/c3-gf/gf10/decisions-r2.json` | `6aafd74341026f87` | 1041 | hash만 |  |
| 판정 | `build/c3-gf/gf10/decisions-r3.json` | `d5203ac3280eb688` | 474 | hash만 | 설계 r3 수락 |
| 판정 | `build/c3-gf/gf10/decisions-r4.json` | `0fd2247b9b4cb332` | 268 | hash만 | 봉인 수락 |
| 판정 | `build/c3-gf/gf10/decisions-r5.json` | `43d8623b79a12085` | 1261 | hash만 |  |
| 판정 | `build/c3-gf/gf10/decisions-r6.json` | `fa2a8da91aca4ec2` | 615 | hash만 | 코드 검토 닫힘 |
| 판정 | `build/c3-gf/gf10/decisions-r7.json` | `b67185196ee7aca7` | 935 | hash만 |  |
| 판정 | `build/c3-gf/gf10/decisions-r8.json` | `f28fd8321fbeffdb` | 523 | hash만 | HEAVY 수락, WRITER 뒤 공개 |
| 판정 | `build/orchestrator-resource/decision-heavy-procs-r1.json` | `e11d3e1b4e87b425` | 1223 | hash만 | 잔류 검사 도구 |
| 판정 | `build/orchestrator-resource/decision-heavy-tree-location-r1.json` | `a08a574be5b7c2e5` | 541 | hash만 | HEAVY tree 위치 |

- 공개 파일:
  - `docs/testing/gf10-inventory-cases.md` `888b5191c088fe97`
  - `docs/testing/gs-p03b-cli-output-cases.md` `ab776babb292f928`
  - `docs/testing/gs-p03c-cli-catch-all-cases.md` `9c6cea675c8b5914`
  - `src/recoryn/app/inventory.py` `7183b34499385525`
  - `src/recoryn/cli.py` `cd86f8bad1e78633`
  - `tests/e2e/test_cli_inventory.py` `483e7ee946ed758f`
  - `tests/integration/test_inventory.py` `bf87b267cebd696b`

## 검토: `build/c3-gf/gf10/review-p8-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3, 관찰 6 — GF-10 초안 비작성자 검토 r1(rcy-claude-p8, root 배정 r336). 작성 rcy-claude-pb. 대상 `gf10/contract-draft.md` `41ce1887db228d03`, `gf10/case-space-draft.md` `787346678368e2b8`. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다

- **맞는 것:**
  - C3 판정 r1(v1은 읽기 전용 inventory, CLI 먼저, 쓰기 재구축은 이후)과 arch:158·160(동의 복원 아님, 삭제 이력 완전성을 확인할 수 없으면 읽기 전용만)을 지킨다.
  - 무쓰기를 공통 oracle로 두고, SQLite로 열지 않는다(C0 판정만).
  - a-2a 판정을 재사용해 두 판정이 갈라지지 않게 한다.
  - 줄 흐름 출력과 `complete` 끝 줄, 경로·장치 이름 0, 동의 `NOT_RESTORED`가 있다.
- **S3 셋:**
  - **S3-1:** CLI `main()`은 gui를 뺀 모든 명령을 `with Library(args.root)` 안에서 돈다. 그 생성자는 루트 `mkdir`, lock 파일 생성과 `\0` 쓰기, `sqlite3.connect`와 WAL 전환을 한다. 초안은 inventory 분기가 그 앞이어야 한다는 것과 루트가 없을 때의 동작을 적지 않았다.
  - **S3-2:** `verify_bundle`은 모든 오디오 bytes를 읽는다. 그래서 시간이 전체 녹음 크기에 비례한다. 그런데 초안은 그 비용과, 그동안 `.writer.lock`을 쥐어 앱 열기를 막는 기간을 적지 않았다(결정 1: DB 정상이어도 실행).
  - **S3-3:** 종료 코드가 문서 사이에 다르다. 계약은 0/1이고, 경우의 수 E 행은 KeyboardInterrupt를 130 + INTERRUPTED 줄로 둔다.

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 대상 | 계약 `41ce1887`, 경우의 수 `78734667`(pB, root 배정 r309) |
| 판정 | `decisions-r1.json` GF-10 "in v1 as a read-only inventory (architecture-v1:160), CLI first; a write rebuild with consent loss is later". r2~r4에는 GF-10 항목이 없다 |
| 설계 | `docs/architecture-v1.md`(main `5bf2dd2b`) `:158`(DB 손상 → 미디어 목록 재구축 가능, 동의·편집·작업 이력 복원 아님), `:160`(DB 손상·삭제 이력 완전성 불명 → 읽기 전용 inventory만) |
| 코드 | main `5bf2dd2b`: `cli.py`, `storage/library.py`, `storage/chunks.py`, `storage/deletion_history.py`, `storage/derived.py` |
| 선행 설계 | `build/g-p09a/a2/design-r2/design.md`(a-2a `inspect_current`, 삭제 이력 공용 검사, SD-A7·SD-A10) |
| 방법 | 판독, `git --no-optional-locks show`·`grep`. 실행 0, 하위 에이전트 0 |

## 1. 맞는 것(대조)

- **판정·설계 정합:** C-4(동의 `NOT_RESTORED`, `security.sqlite` 읽기 0, 편집·작업 이력 0)와 C-5(쓰기 재구축·GUI·자동 재등록 범위 밖)는 판정 r1·arch:158·160과 맞는다.
- **선행 판단:** a-2a의 `inspect_current`는 main에 아직 없다. 있는 것은 `schema.py:3571` `_inspect_current_candidate`뿐이다. 그러니 "a-2a 뒤"(§4)는 맞는 순서다. 판정을 따로 구현하면 갈라진다는 위험 진술도 맞다.
- **삭제 이력을 DB 없이 판정할 수 있는가(검토자 확인):**
  - `DeletionHistoryIndex`의 journal 쪽(`deletion_history.py:138-170` `FormatOneJournal`, `deletion-journal/<sid>.json`, `DELETE_REQUESTED`)은 파일만으로 읽힌다.
  - library의 이력 stamp는 journal 디렉터리의 stat(`library.py:1155-1157`)이라 DB가 필요 없다.
  - library 코드에 journal 항목을 지우는 곳이 없다. 그래서 journal은 삭제 요청의 누적 기록이다.
  - 그러므로 "DB 손상 + 이력 VALID → `deleted`가 journal대로"는 성립한다.
  - 반대로 journal 디렉터리가 없을 때(`library.py:353-354` `_missing_deletion_history`는 DB가 있어야 판정)는 옛 라이브러리인지 지워진 것인지 가를 수 없다. 그래서 MISSING → `deleted: null`(C-2)이 맞다.
- **무쓰기 판독:**
  - `verify_bundle`(`chunks.py:278`)은 `read_json(descriptor.json)`이다.
  - `scan_prefix`(`chunks.py:187-198`)는 `audio.pcm`·`blocks.jsonl`을 `"rb"`로 연다. 쓰기 열기는 없다.
- **lock 상호 배제:** Library는 `.writer.lock`을 `O_RDWR|O_CREAT`로 열어 비어 있으면 `b"\0"`을 쓰고, byte 0에 `msvcrt.locking(LK_NBLCK, 1)`를 건다(`library.py:948-967`). 초안 C-1의 "있으면 만들지 않고 열어 비차단 lock 한 번, 쓰지 않음"은 이와 상호 배제되고 쓰기 0이다. Windows는 EOF 너머 byte 잠금도 허용하므로 빈 파일에서도 성립한다.
- **경우의 수 산술:** 분모 6 × 5 × 8 × 3 = 720, 선택 행 6 + 5 + 8 + 3 + 2 + 2 + 2 + 2 + 2 = 32다. a-2a 일치 행을 "독립 oracle이 아니라 재사용 확인"이라고 밝힌 것도 맞다.

## 2. S3

### S3-1 — CLI 분기 위치와 루트가 없을 때

- **사실:**
  - `cli.py:391-410`(5bf2dd2b) `main()`은 `gui` 분기만 앞에서 돌아온다. 나머지 모든 명령은 `with Library(args.root) as library:` 안에서 갈린다.
  - `Library.__init__`(`library.py:339-372`)는 루트 `mkdir`, `_acquire_lock()`(lock 파일 생성, 비었으면 `\0` 쓰기), `sqlite3.connect`(파일이 없으면 만듦), `PRAGMA journal_mode=WAL`을 한다. 손상 DB면 여기서 fail-closed로 끝난다.
  - 계약 §4는 `cli.py`에 "inventory subparser와 분기"라고만 적었다. 루트가 없을 때의 동작(C-1·C-2)도 없다. 경우의 수 C축에는 "빈 root"는 있지만 "root 없음"은 없다.
- **영향:**
  - 분기를 기존 자리(`with Library` 안)에 두면 손상 DB에서 명령이 아예 돌지 않는다(이 단위의 목적이 깨짐).
  - 정상 DB에서는 lock·WAL·DB 쓰기가 생긴다. W oracle과 GI-1·GI-2가 잡기는 하지만, 계약 문장으로 막아 두는 편이 싸다.
  - 루트가 없을 때 만들면 무쓰기 보장을 깬다.
- **요구:**
  - C-1에 적는다: "inventory 분기는 `Library(args.root)` 앞(gui 분기 옆)이다. Library를 만들지 않는다."
  - 루트가 없거나 디렉터리가 아니면 닫힌 오류 한 줄(예: `{"error": "LIBRARY_ROOT_MISSING"}`), 종료 1, 생성 0으로 한다.
  - 경우의 수에 "root 없음"(만들어지지 않음) 행과 변이(분기를 `with Library` 안에 둠, 루트 `mkdir`)를 더한다.

### S3-2 — 검증 비용과 lock 보유 기간

- **사실:**
  - `verify_bundle` → `scan_prefix(strict=True)`는 모든 block의 payload와 sha256을 대조하므로 `audio.pcm` 전체를 읽는다.
  - 예: 48 kHz 스테레오 f32는 384 KB/s다. 그래서 100시간 라이브러리면 약 138 GB를 읽는다.
  - C-1은 `.writer.lock`을 쥔 채 도는 것으로 읽힌다. 그 동안 Library 생성자의 비차단 lock이 실패하므로 앱·CLI 열기가 "Library already locked"로 거절된다.
  - 결정 1(권고: DB 정상이어도 실행)이면 이 차단이 정상 라이브러리에서도 생긴다.
- **요구:** 다음 셋 가운데 하나를 계약에 정한다.
  - (가) 기본은 구조 검사(descriptor·크기·journal 줄 수)만 하고, 전체 sha256은 `--verify` 선택으로 한다.
  - (나) 전체 검증을 기본으로 두되 비용(읽는 bytes)·진행 줄·lock 보유를 계약과 도움말에 밝힌다.
  - (다) lock을 입장 판정에만 쓰고 놓는다(그 뒤 쓰는 프로세스가 생기면 `complete: false`로 끝냄).
  - 어느 쪽이든 경우의 수에 lock 보유 중 다른 Library 열기 행을 둔다.

### S3-3 — 중단 종료 코드

- **사실:**
  - 계약 C-2: 종료 코드는 0(끝까지 봄) / 1(입장·중간 실패)이다.
  - 경우의 수 E: KeyboardInterrupt → "앞 줄 + INTERRUPTED 줄, 130"
- **요구:** 계약 C-2에 중단 동작(130, 끝 줄 모양: `{"interrupted": true, "complete": false}` 등)을 더하거나, 경우의 수 행을 계약에 맞춘다. GS-P11b AD-10의 규칙(0이 아니면 stdout 불완전)과도 맞춘다.

## 3. 관찰(심각도 없음)

- **O-1 세션 폴더의 다른 하위와 루트의 삭제 작업 폴더:**
  - 실제 세션 폴더에는 `quarantine/`·`recovery-work/`(`library.py:4450`·`:4702`)와 `derived/`(`derived.py:525`)가 있다. 루트에는 `.deletion-stage-*`·`.deletion-atomic-*`가 있다.
  - 계약은 `tracks`·`staging`·`manifest.json`만 적었다.
  - arch:158 "불명확한 데이터는 격리한다"의 격리 media는 사용자의 녹음이다. 그러니 `quarantine_entries` 개수 정도는 보이기를 권한다.
  - 나머지(`recovery-work`, `derived`, 루트 삭제 작업 폴더)는 "세지 않음"으로 명시하고 C축 "모르는 파일"에 이름을 적는다.
- **O-2 manifest 판정 경로:** 기존 `write_manifest`(`library.py:4444-4452`)는 읽기 실패 시 manifest를 `quarantine/`으로 rename한다(쓰기). inventory의 VALID/INVALID/MISSING은 `read_json(limit=8 MiB)` + `schema`만 하고 이 경로를 재사용하지 않는다고 적기를 권한다.
- **O-3 `deleted`의 뜻:** "tombstone"보다 "삭제 의도 기록(`deletion-journal/<sid>.json`, `DELETE_REQUESTED`)이 있음, 완료 여부 무관"으로 적기를 권한다. 기존 `list --delete-pending`(완료되지 않은 삭제, 읽기 전용)과의 관계(완료·미완료 구분을 할지)도 적는다.
- **O-4 CLI 구문:** `--root`는 주 parser 옵션이다(`cli.py:39-41`). 그래서 계약의 `recoryn inventory --root R`은 `recoryn --root R inventory`가 맞다. 아니면 subparser에 따로 둔다고 적는다.
- **O-5 기준 줄 번호:** 초안은 `204a880f`·`42e23f4` 줄을 썼다. main `5bf2dd2b`(R1이 `library.py` +56)에서는 다음처럼 옮겨졌다.
  - `_inventory_item` `:4927` → `:4935`
  - `_inspect_media_path` `:4966` → `:4977`
  - manifest `:4437` → `:4445`
  - 생성자 `:334-346`(42e23f4) → `:339-372`
  - bundle에는 `blocks.jsonl`도 있다(`chunks.py:198`).
- **O-6 "메모리는 세션 하나":** id 순 출력은 세션 이름 전체를 먼저 모아 정렬해야 한다(O(S) 문자열). "세션 내용은 하나씩, 이름 목록은 O(S)"로 적고, 큰 S 행의 메모리 기준을 그에 맞춘다.

## 4. 경우의 수에 더할 행·변이(요약)

| 묶음 | 행 | 변이 |
|---|---|---|
| S3-1 | root 없음(생성 0, 종료 1), 루트가 파일 | 분기를 `with Library` 안에 둠, 루트 `mkdir` |
| S3-2 | lock 보유 중 다른 Library 열기(선택한 안에 따라 거절 또는 성공), `--verify` 있음·없음(가를 택하면) | sha 검사 생략(가: `--verify`에서), lock 미해제(다) |
| S3-3 | KeyboardInterrupt의 종료 코드·끝 줄 | 중단에 종료 0 |
| O-1·O-2 | `quarantine/` 개수, `recovery-work/`·`derived/`·`.deletion-stage-*` 무시, 손상 manifest 파일이 그대로 남음 | manifest 격리 이동 재사용 |

## 5. 운영

- **쓰기:** `build/c3-gf/gf10/review-p8-r1/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/c3-gf/gf10/review-p8-r2/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1, 관찰 2 — GF-10 r2 비작성자 재확인(rcy-claude-p8, root 배정 r352). 작성 rcy-claude-pb. 대상 `gf10/r2/report.md` `69e367221a251fea`, `contract-draft.md` `ff73b8f38697c2cf`, `case-space-draft.md` `6b7f03ab0dc48b7e`. 판독 + journal 줄 크기 측정 1회(pytest 아님). 검토자 판정이며 최종 승인이 아니다

- **r1 지적은 모두 닫혔다.** S3-1(분기 위치·루트 없음), S3-2(안 가: 구조 검사 기본 + `--verify`, lock 보유 명시, `LIBRARY_CHANGED`), S3-3(0/1/130, 끝 줄), 관찰 O-1~O-6이다.
- **새 S3 하나:** 기본 검사(STRUCTURE)의 "`blocks.jsonl` 줄 수 = `block_count`"는 journal 파일 전체를 읽어야 한다. 그런데 journal은 작지 않다.
  - 측정: 48 kHz 모노 s16의 10 ms 블록 줄은 572~579 bytes로, 오디오 960 bytes의 약 60%다.
  - 그래서 계약 C-6의 "읽는 bytes: descriptor·journal 줄(작음)"은 틀리다.
  - 기본 실행도 lock을 쥔 채 오디오의 15~60%를 읽는다. S3-2가 기본을 싸게 하려던 목적이 반쯤 깨진다.

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 판정 | `gf10/decisions-r1.json`(pB r2로 S3 셋·관찰 여섯, 재확인 p8) |
| 앞 검토 | `gf10/review-p8-r1/report.md` `1a507d1222c67bd4` |
| 코드 | 사슬 머리 `93ea258b`(`cli.py` `:496-500`·`:566-569`, `library.py` `:339`·`:344`·`:355`·`:948`·`:1156`·`:4398`·`:4430`·`:4451`·`:5545-5546`. 모두 r2 §2 인용과 일치) |
| 측정 | scratch에서 `ChunkWriter`로 블록 셋을 봉인하고 `blocks.jsonl` 줄 길이를 쟀다(`9f751236` 제품 = `93ea258b` 제품). 지운 뒤 끝 |

## 1. r1 지적의 닫힘

| r1 | 판정 | 근거(r2) |
|---|---|---|
| **S3-1** 분기·루트 | **닫힘** | C-1: `main()`에서 gui 옆, `Library(args.root)` 앞, Library 생성 0. 루트 없음·파일·안전하지 않음이면 `LIBRARY_ROOT_MISSING`/`_UNSAFE`, 종료 1, 생성 0. 행 셋(root 없음, root가 파일, 손상 DB에서 `Library.__init__` 0 spy), 변이 GI-12·GI-13 |
| **S3-2** 비용·lock | **닫힘(문서상)**, 단 §2 새 S3 | C-6 안 (가): 기본 STRUCTURE, `--verify`면 전체 sha256. lock은 실행 내내 쥐고 도움말에 밝힘. lock 없이 시작했는데 끝에 생기면 `LIBRARY_CHANGED`. 행 다섯(내용 위조 두 수준, `audio.pcm` 열기 0, lock 보유 중 열기 거절, `LIBRARY_CHANGED`), 변이 GI-14·15·16·20, 첫 줄 `verification` |
| **S3-3** 중단 | **닫힘** | C-2: 0(끝까지)/1(입장·중간 실패)/**130**(중단). 끝 줄은 `{"sessions": k, "complete": false, "error": "INTERRUPTED"}`, AD-10 규칙. 경우의 수 E 두 행, GI-17 |
| O-1 | 닫힘 | `quarantine_entries`(행·GI-19). `recovery-work/`·`derived/`·루트 `.deletion-stage-*`·`.deletion-atomic-*`는 세지 않음(C-3, C축 "작업 폴더·모르는 파일") |
| O-2 | 닫힘 | manifest는 `read_json(8 MiB)` + schema만, `write_manifest` 격리 rename 재사용 금지. 손상 파일이 그 자리·bytes로 남음을 단언(GI-18) |
| O-3 | 닫힘 | `deleted` → `deletion_requested`(journal `DELETE_REQUESTED`, 완료 여부 모름). `list --delete-pending`과의 관계와 대조 행 |
| O-4 | 닫힘 | `recoryn --root R inventory [--verify]` |
| O-5 | 닫힘 | §2 줄을 `93ea258b`로 맞춤(대조 일치) |
| O-6 | 닫힘 | 이름 목록 O(S), 내용은 세션마다. 큰 S 행 기준을 세션당 증가 ≤ 512 B로 |

- **산술:**
  - 분모 6 × 5 × 12 × 5 × 2 = 3,600
  - 선택 행 6 + 5 + 8 + 3 + 5 + 1 + 3 + 2 + 2 + 2 + 2 + 2 = 41
  - 변이 GI-1~GI-20

## 2. S3-1(새) — STRUCTURE의 journal 줄 수 검사는 작지 않다

- **사실:**
  - C-6 표: STRUCTURE = descriptor `read_json` + `from_dict`, `audio.pcm` 크기 = `byte_count`, **`blocks.jsonl` 줄 수 = `block_count`**. 읽는 bytes는 "descriptor·journal 줄(작음)"이라고 적었다.
  - 줄 수를 세려면 `blocks.jsonl` 전체를 읽어야 한다.
  - 측정(48 kHz 모노 s16, 블록 480 frames = 960 bytes): journal 한 줄은 **572·578·579 bytes**다. 레코드마다 메타데이터와 `payload_sha256`·`record_sha256`(각 64 hex)이 들어 있다.
- **크기:** journal은 오디오 대비 약 60%(모노 s16)에서 약 15%(스테레오 f32, 블록 3,840 bytes)다.
  - 예: 모노 마이크 100시간이면 오디오 약 34.6 GB, journal 약 20 GB다.
  - 그러니 기본 실행도 수 GB~수십 GB를 읽는다. 그동안 lock을 쥐므로(C-1) 앱·CLI 열기가 막힌다.
- **요구(하나를 고른다):**
  - (가) STRUCTURE의 journal 검사를 상수 비용으로 바꾼다. `blocks.jsonl`을 stat(크기 > 0)하고, 끝에서 마지막 레코드 한 줄만 읽어 그 레코드의 순번·frame 끝이 descriptor의 `block_count`·`frame_count`와 맞는지 본다.
  - (나) 줄 수 검사를 두되 C-6 비용 칸과 도움말을 사실대로 고친다("오디오의 약 15~60%를 읽음").
  - (다) journal을 STRUCTURE에서 빼고 descriptor + `audio.pcm` 크기만 본다. 그러면 구조 실패 행의 기대가 바뀐다.
- **경우의 수:**
  - 기본 실행에서 `blocks.jsonl` 읽기 bytes 상한 행을 하나 둔다. 예: (가)라면 bundle마다 읽기 ≤ 4 KiB(open·read spy).
  - 변이도 하나 둔다(가: 전체 읽기로 되돌림).

## 3. 관찰(심각도 없음)

- **O-1 중단 줄의 겹침:**
  - 지금 `main()`의 공용 처리(`cli.py:566-569`)는 `KeyboardInterrupt`에 `{"error": "INTERRUPTED", "recovery_available": true}`를 찍고 130을 돌려준다.
  - inventory 분기가 Library 앞이라 이 try 밖에 놓이면, inventory가 스스로 중단을 받아 C-2 끝 줄만 찍어야 한다.
  - 안에 놓이면 공용 줄이 하나 더 붙는다. `recovery_available`도 inventory에는 맞지 않는 뜻이다.
  - 계약 C-2에 "inventory는 자기 중단 처리를 하고 공용 줄을 찍지 않는다"를 적고, E 중단 행에 "공용 줄 0"을 단언으로 더하기를 권한다.
- **O-2 이름:** C축 값 "작업 폴더·모르는 파일"의 루트 `.deletion-stage-*`·`.deletion-atomic-*`는 폴더가 아니라 `.json` 파일이다(`library.py:5545-5546`). 행 기대(세지 않음)는 같고, 이름만 "작업 파일"로 고치면 된다.

## 4. 요약 표

| ID | 대상 | 심각도 | 요지 |
|---|---|---|---|
| r1 S3-1~3, O-1~6 | 계약·경우의 수 | 닫힘 | 분기·루트, 검증 수준·lock, 종료 130, quarantine, manifest, `deletion_requested`, 구문, 줄, 메모리 |
| S3-1(새) | C-6 STRUCTURE | S3 | journal 줄 수 검사가 오디오의 15~60%를 읽는다. "작음"은 틀림. 상수 비용(끝 줄만) 또는 비용 표기 수정 |
| O-1 | C-2·E | — | 공용 INTERRUPTED 줄과 겹치지 않게 |
| O-2 | C축 이름 | — | `.deletion-*`는 파일 |

## 5. 운영

- **쓰기:** `build/c3-gf/gf10/review-p8-r2/report.md` 하나(측정 scratch는 지움)
- **0인 것:** pytest, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.
- FU-F4 HEAVY 묶음이 도는 중이라 시험 실행은 하지 않았다.

## 검토: `build/c3-gf/gf10/review-p8-r3/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0, 관찰 1(봉인 때 한 줄 정정 권고) — GF-10 r3 비작성자 재확인(rcy-claude-p8, root 배정 r354). 작성 rcy-claude-pb. 대상 `gf10/r3/report.md` `306d11825860ff83`, `contract-draft.md` `4e883a622190d3ef`, `case-space-draft.md` `68166478be63b544`. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다

- r2 재확인의 S3 하나(STRUCTURE의 journal 전체 읽기)와 관찰 둘(공용 INTERRUPTED 줄, `.deletion-*`는 파일)이 판정 `gf10/decisions-r2.json`대로 닫혔다.
- 마지막 줄 검사는 코드 사실과 맞다.
  - 키 집합
  - `record_sha256` 계산
  - 레코드에 블록 번호 칸 없음 → `offset + length = byte_count`·`sequence = last_sequence`·마지막 fragment로 대신 봄
- **관찰 하나:** 계약 C-6은 "끝 ≤ 64 KiB" 읽기를 허용하는데, 새 행은 bundle마다 "≤ 4 KiB"를 단언한다. 봉인 때 둘 중 하나로 맞추기를 권한다(§2).

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 판정 | `gf10/decisions-r2.json`(S3: STRUCTURE는 descriptor + journal 크기·마지막 줄만, 전체 줄 수는 `--verify`로, C-6 비용 문구는 p8 측정으로, 가운데 줄 빠짐은 기본의 알려진 한계 행. 관찰 둘) |
| 앞 재확인 | `gf10/review-p8-r2/report.md` `9c93c50701e89c13` |
| 코드 | 사슬 머리 `93ea258b` `storage/chunks.py`: 읽기 쪽 키 검사 `:208-216`, 쓰기 쪽 레코드 `:458-467`(`record_sha256 = sha256(canonical(record))`를 키를 더하기 전에 계산, `MAX_JSON_BYTES` 검사), `ChunkDescriptor` `:60-72`(`byte_count`·`first_sequence`·`last_sequence`·`block_count`), `_safe.py:18` `MAX_JSON_BYTES = 64 * 1024` |
| 방법 | 판독, `git --no-optional-locks show`·`grep` |

## 1. 닫힘

| 항목 | 판정 | 근거(r3) |
|---|---|---|
| **S3-1(r2) STRUCTURE 비용** | **닫힘** | C-6: STRUCTURE = descriptor + `audio.pcm` 크기(stat) + `blocks.jsonl` 크기 > 0(stat) + 끝의 마지막 완전한 줄 하나 |
| | | 그 줄: 엄격 JSON, 키 집합 정확, `record_sha256` 맞음, `offset + length = byte_count`, `metadata.sequence = last_sequence`, 마지막 fragment |
| | | 전체 줄 수 = `block_count`는 FULL로 옮겼다 |
| | | 비용 칸은 "녹음 길이와 무관한 상수"로, FULL은 "오디오 + journal(오디오의 약 15~60%, p8 측정)"으로 고쳤다. 도움말도 같이 고쳤다(`--verify`는 오디오의 약 1.2~1.6배를 읽음, 15~60%와 맞음) |
| | | 알려진 한계(가운데 줄 빠짐·바뀜, 오디오 내용 위조 → STRUCTURE 통과, `--verify`만 bad)를 계약과 첫 줄 `verification`·도움말에 밝혔다 |
| | | 행 셋(읽기 ≤ 4 KiB, 가운데 줄 빠짐, 찢긴 마지막 줄·끝 offset 불일치), 변이 GI-21(전체 읽기로 되돌림)·GI-22(마지막 줄 검사 생략) |
| | 코드 대조 | 판정 문장의 "마지막 블록 번호 = `block_count − 1`"은 레코드에 그 칸이 없어(`:458-465`) 그대로는 볼 수 없다. r3의 세 조건은 descriptor `byte_count`·`last_sequence`와 레코드 `offset`·`length`·`metadata`로 같은 사실(마지막 블록임)을 본다. `record_sha256` 검증식도 쓰기 쪽(`canonical(record)`, 키 추가 전)과 같다 |
| **O-1(r2) 중단 줄** | **닫힘** | C-2: 분기가 공용 try(`cli.py:566-569`) 밖이라 inventory가 스스로 중단을 받아 끝 줄만 찍고, 공용 `recovery_available` 줄은 0. E 중단 행 단언, GI-23 |
| **O-2(r2) 이름** | **닫힘** | `.deletion-stage-*.json`·`.deletion-atomic-*.json`은 파일. C 값 "작업 폴더·파일·모르는 파일" |

- **산술:** 행 41 + 3 = 44, 분모 3,600 그대로, 변이 GI-1~GI-23

## 2. 관찰(심각도 없음, 봉인 때 정정 권고)

- **O-1 끝 읽기 상한 두 값:**
  - 계약 C-6은 STRUCTURE가 끝의 마지막 줄을 "≤ `MAX_JSON_BYTES` 64 KiB"에서 찾고, 비용을 "journal 끝 ≤ 64 KiB"라고 한다.
  - 경우의 수 r3 행은 "블록 1,000개 bundle에서 bundle마다 `blocks.jsonl` 읽기 ≤ 4 KiB"를 단언한다.
  - 끝 64 KiB를 한 번에 읽는 구현은 계약에는 맞지만 이 행에서 실패한다. 그러면 GI-21(전체 읽기)과 구별하는 힘은 그대로지만, 정상 구현이 떨어진다.
  - **권고(하나):**
    - (가) 계약에 읽기 방식을 적는다: "끝에서 4 KiB를 읽어 줄 경계를 찾고, 없을 때만 64 KiB까지 늘린다(줄 하나의 상한)". 행은 그대로 둔다.
    - (나) 행의 상한을 64 KiB + 1 B로 바꾼다.
  - (가)가 보통 비용(≈ 0.6 KiB 줄)을 행으로 고정하므로 낫다.

## 3. 운영

- **쓰기:** `build/c3-gf/gf10/review-p8-r3/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다. FU-F4 HEAVY 묶음이 도는 중이다.

## 검토: `build/c3-gf/gf10/review-p9-seal/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 — GF-10 봉인 확인(rcy-claude-p9, root 배정 r361). 작성은 rcy-claude-pb, 대상은 `seal/report.md` `60b5fdf8da75e57d`와 봉인 문서 `seal/gf10-inventory-cases.md` `f349292a43e6d71d`, 판정 `decisions-r3.json`. 검토자 판정이며 최종 승인이 아니다. 실행 0. pB의 `make_seal.py`는 돌리지 않고 diff로 독립 대조했다.
- **판정 r3대로다.** 봉인 문서는 r3 계약(`4e883a622190d3ef`)과 r3 경우의 수(`68166478be63b544`)를 이은 것에 머리와 보고가 적은 편집 (1)~(3)만 더했다.
  - (1) C-6 두 곳: 끝 4 KiB 먼저, 없으면 64 KiB + 1까지 한 번 넓힘
  - (2) 넓힘 갈래 행 하나와 GI-24, 44 → 45행
  - (3) 절 제목 둘
  - 지워진 줄은 5개뿐이고, 모두 (1)·(2)의 대상이다.
- **C-6과 4 KiB 행이 하나의 규칙이 됐다.** 문서 안의 "64 KiB"·"4 KiB" 언급(C-6 표·규칙, 4 KiB 행, 넓힘 행, GI-21, GI-24)이 모두 같은 규칙과 맞는다. p8 r3 관찰 O-1이 닫혔다.
- **hash:** `sha256.txt` 넷이 파일과 같다. `seal.json`(15:43:07Z)은 판정 r3(15:41:08Z) 뒤다. 봉인 문서 CR 0
- **기록 둘(심각도 없음):** 줄 경계에 파일 시작을 넣을 것, 머리 문구 "바꿨다".

# GF-10 봉인 확인(p9)

## 1. 대조 방법과 결과

- r3 계약 + 빈 줄 + r3 경우의 수(각 끝 줄바꿈 정리)를 이어, 봉인 문서와 줄 단위로 diff했다.
- **지운 줄 5:**
  - C-6 표의 STRUCTURE 행
  - C-6 규칙 줄("≤ `MAX_JSON_BYTES` 64 KiB")
  - "## 2. 선택 행(44)"
  - 4 KiB 행
  - "합계 44"
- **더한 줄:** 봉인 머리를 빼면 위 다섯을 갈음하는 줄들, 절 제목 둘(`## 계약(r3, 봉인)`, `## 경우의 수(r3, 봉인)`), 4 KiB 행의 "넓힘 0", 넓힘 갈래 행, "합계 45", GI-24 행이다.
- **분모:** 3,600(6 × 5 × 12 × 5 × 2)은 그대로다. 행 45, 변이 GI-1~GI-24다.

## 2. 규칙의 일관성

- **C-6:** 표는 "journal 끝 4 KiB, 없을 때만 64 KiB + 1까지 한 번"이고, 규칙 줄은 "찾음 → 한 번 넓힘 → 그래도 없으면 `bundles_bad`, 보통 ≤ 4 KiB, 최악 ≤ 64 KiB + 1"이다. 둘이 같다.
- **경계값:** 줄 길이 상한은 줄바꿈 포함 `MAX_JSON_BYTES`(64 KiB)다(`chunks.py`의 `len(encoded) > MAX_JSON_BYTES` 거절, 읽기 `readline(MAX_JSON_BYTES + 1)`). 그래서 줄 시작을 확인하려면 앞 줄바꿈 1 byte까지 64 KiB + 1이 필요하다. 상한 값이 맞다.
- **행과 변이:**
  - 4 KiB 행은 기본 갈래(넓힘 0)이고, 넓힘 행은 넓힘 갈래와 64 KiB 초과 거절을 본다.
  - GI-21(전체 읽기)은 4 KiB 행이, GI-24(넓힘 없음)는 넓힘 행이 죽인다.

## 3. 기록(심각도 없음, 구현 때)

- **R-1(줄 경계에 파일 시작):** 규칙의 "그 앞에 줄 경계가 있는 것"에 **파일 시작**이 들어가야 한다.
  - 레코드 하나짜리 journal(짧은 bundle)은 마지막 줄 앞에 `\n`이 없다.
  - "앞 줄의 `\n` 또는 파일 시작"으로 적고, 레코드 하나 bundle(0.6 KiB, 그리고 10 KiB 넓힘)의 행을 구현 때 두면 좋다.
- **R-2(머리 문구):** 봉인 머리 (3)은 "두 문서의 머리 줄을 … 절 제목으로 바꿨다"라고 한다. 실제로는 머리 줄 위에 절 제목을 **더했고**, 원래 머리 줄은 남아 있다. 보고서의 "붙였다"가 맞다. 구현 commit에 넣을 때 한 단어를 고치면 좋다.

## 4. 운영

- **쓰기:** `build/c3-gf/gf10/review-p9-seal/report.md` 하나만 썼다. diff는 메모리 안에서 했다.
- 실행 0, 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0

## 검토: `build/c3-gf/gf10/impl/review-root-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 2

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·ID·수치는 반환 본문 그대로다. 증거는 같은 폴더의 `runs/`(lf-test_inventory `cff75c16`, lf-test_cli_inventory `a438704c`, chain-test_inventory `6a5bc010`), 실행기·probe 넷이다.

# GF-10 구현 r2 비작성자 코드 검토 r1(D06, 작성 rcy-claude-pb, 최종 승인 아님)

- 대상 `impl/r2/` report `2abae3d0`(sha256.txt 40줄 일치, 후보 5파일·변이 24는 r1과 같음), 기준 tree `93ea258b` + a-2a r3 13파일 + GF-10 r2 5파일, 봉인 `f349292a`, 추록 1 `dc85a98f`·2 `7f185c1f`·post-1 `9e276a78`, 판정 r1~r4.
- **순서:** 봉인 15:43:07Z → 판정 r4 15:49:43Z → 추록 1·2 → 후보 15:59:06Z~ → post-1(코드 뒤 기록, 봉인 기대 불변). 사례 문서 `a8a03448` = 봉인 + 추록 1·2 + post-1.
- **제품 대 계약 충족:** 쓰기 0(lock은 `O_RDWR` 무 `O_CREAT`, 나머지 `rb`, DB는 a-2a `inspect_current` TEMP 사본), Library 생성 0(`cli.main` gui 다음·Library import 앞), lock 실행 내내·없던 lock 생기면 `LIBRARY_CHANGED`, journal 끝 4 KiB(줄 시작 없으면 합계 ≤ 65,537), 닫힌 ASCII JSON 줄(경로·계정·SQL 0), 종료 0/1/130(argparse 2), INTERRUPTED 끝 줄은 공용 줄과 분리, 네트워크 0(audit hook probe 사건 0).
- **시험:** 봉인 45행 → 50개, 손 literal oracle, spy 부정 단언마다 양성 대조, 변이 GI-1~24 ID·의도 봉인과 같음(anchor 1회·컴파일 확인).
- **겹침:** 사슬 머리 `f2c5057e` + a-2a r3에 3-way 병합 충돌 0(`library.py` merge-file 무충돌·컴파일), 병합 tree에서도 test_inventory 45 passed. a-2a r4는 test_migration_backup만 다름.
- **실행(LF, 하나씩, commit ≥ 9.97 GB, 출처 단언):** test_inventory 45 passed, test_cli_inventory 5 passed, 병합 tree test_inventory 45 passed, ruff 통과.

| ID | 심각도 | 요지 |
|---|---|---|
| S2-1 | **S2** | W snapshot에 루트 디렉터리 자신의 mtime이 없어 루트 바로 아래의 일시 생성·삭제(`-wal`·`-shm`)를 못 봄(probe: 기본 `sqlite3.connect`가 만들고 지워도 snapshot 같음). 봉인 C-1.3 'SQLite로 열지 않음'·C-3을 잡는 행이 A2 하나뿐, GI-2 기대 행이 기록 없이 A2·A1로 바뀜. 고침: snapshot에 `os.lstat(root).st_mtime_ns`(V9는 lock 생성 때문에 이 칸 제외), A 행(또는 R1)에 'root 아래 경로 `sqlite3.connect` 0' spy(a-2a TEMP 사본 connect가 양성 대조), GI-2 변경을 post 기록에, 고친 뒤 A1도 GI-2를 죽여야 함 |
| S3-1 | S3 | `LIBRARY_ROOT_UNSAFE`(UNC·junction 루트·sessions junction·hardlink lock), 입장 단계 `INVENTORY_READ_FAILED`·`INTERNAL_ERROR`, 세션 `INSPECTION_UNAVAILABLE`, 첫 줄 중단(sessions 0·130)에 단언 행 없음(probe로는 추록대로) — 봉인 추록으로 UNC·junction 루트 1행과 첫 줄 KeyboardInterrupt 1행, 또는 알려진 공백 기록 |
| S3-2 | S3 | r2 로그에 커밋 여유 줄 없음, r2에 candidate.diff 없음, r1 sha256.txt 자기 줄 |

- 관찰: O-1 추록 2(닫힌 ASCII code·영어 도움말)와 `manifest_generation` 칸 수락 권고(root 결정), O-2 이력 OSError가 inventory 전체를 멈춤(계약 변경 필요, 지금은 요구 안 함), O-3 `.writer.lock`이 디렉터리면 BUSY, O-4 공용 try 밖의 좁은 traceback 창, O-5 inspect_current는 매번 DB 전체를 TEMP로 복사(비용·도움말 언급 없음), O-6 network boundary 시험 목록에 inventory 추가 권고(범위 밖).

## 검토: `build/c3-gf/gf10/impl/review-root-r3/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 실행 로그 둘·실행기 둘·probe 하나다.

# GF-10 구현 r3 짧은 재확인(impl r2 검토자, D06, 작성 rcy-claude-pb, 최종 승인 아님)

- S2-1 닫힘: snapshot에 `"<root mtime>"` 칸, V9는 이 칸과 `.writer.lock` 제외, A 일곱 행 '루트 아래 `sqlite3.connect` 0'(DB 있는 여섯 행 TEMP connect ≥ 1 양성 대조, A2 0), GI-2 기대와 이력은 post-2 Q-1. 검토자 probe 재실행: 기본 connect의 `-wal`·`-shm` 생성·삭제를 `<root mtime>`이 잡고, URI `mode=ro`는 spy의 `under()`를 피하지만 `-wal`·`-shm`을 남겨 W가 잡음.
- S3-1·S3-2 닫힘: 추록 3의 S4(UNC·junction 루트 → `LIBRARY_ROOT_UNSAFE`)·E3(첫 줄 중단 → sessions 0, 130)·I-14 알려진 공백 표, 로그 첫 줄 커밋 여유, `candidate.diff`를 `93ea258b`에 patch하면 후보 5파일과 bytes 같음, I-15.
- 순서·bytes: 추록 3(18:28:58Z)이 시험 수정(18:29:49Z)보다 앞섬, 사례 문서는 봉인~post-2를 그대로 이은 bytes, 제품 3파일은 r2와 같음, 사슬 `f73b4a8a`에서 `cli.py` 그대로·`library.py`는 검토자 3-way 병합(`52d0d4f4`)과 같음.
- 실행(`93ea258b` + a-2a r3 13파일 + r3 후보, LF, 하나씩): test_inventory 47 passed(10.16 GB), test_cli_inventory 5 passed(10.05 GB), `recoryn.__file__` tree 안 확인, 변이 24 anchor·컴파일·기대 ID 점검 통과(실행 없음).
- 막지 않는 참고: `under()`는 `file:` URI를 풀지 못함(TEMP 아래 허용 목록이 더 엄격), S4 junction 갈래는 링크 아래 connect를 빼고 봄, S4·E3에 새 변이 없음.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/impl-note-1.md`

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

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/impl-note-2.md`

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

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/report.md`

PARTIAL — GF-10 구현(rcy-claude-pb, root 배정 r363)
- 봉인: `build/c3-gf/gf10/seal/gf10-inventory-cases.md` `f349292a`
- 구현 추록(코드 전 봉인): 1 `dc85a98f`(15:54:25Z), 2 `7f185c1f`(15:58:06Z). 그 뒤 기록은 post-1 `9e276a78`이다.
- **상태:** 제품·시험·문서가 끝났고 단일 모듈 실행은 LF·CRLF 모두 통과했다. **남은 것은 HEAVY 슬롯의 여러 모듈 회귀와 변이 24다.** 그 결과를 §4에 채우면 REVIEW_READY다.
- **선행 의존(중요):** a-2a(`inspect_current`·이력 공용 규칙)가 사슬 머리 `64af9192`에 아직 없다. 그래서 pA a-2a 후보 11파일(PARTIAL, HEAVY 대기)을 얹은 tree에서 구현했다. **공개 순서는 a-2a 다음 GF-10이다.**
- 자기 최종 승인 아님. 코드 검토는 root 하위 검토자다.

# GF-10 구현 보고

## 1. 바뀐 것(`candidate.diff` `09aaee61`, 기준 `64af9192` + a-2a 후보)

| 파일 | sha256(앞 16) | 내용 |
|---|---|---|
| 새 `src/recoryn/app/inventory.py` | `7183b344` | `run_inventory(root, *, verify, emit) -> int`(+490). 입장(루트·lock·C0·이력·세션 이름) → 첫 줄 → 세션 줄 흐름 → 끝 줄. Library·SQLite source 연결·쓰기 0 |
| `src/recoryn/cli.py` | `c8ecf0fb` | `inventory [--verify]` subparser(영어 도움말: 읽기 전용·복원 아님·실행 중 열기 불가·기본 검사 한계·`--verify` 비용·AD-10). `main()`에서 `gui` 다음, `Library` import 앞, 공용 try 밖에서 분기한다. 줄마다 flush하는 `_print_flushed`(+32) |
| 새 `tests/integration/test_inventory.py` | `590fefb4` | 봉인 43행 = 시험 45개(A1b 매개변수 하나, V7 둘) |
| 새 `tests/e2e/test_cli_inventory.py` | `483e7ee9` | CLI 2행 = 시험 5개(새 프로세스·in-process·cp1252·도움말·옵션 충돌 4) |
| 새 `docs/testing/gf10-inventory-cases.md` | `a8a03448` | 봉인 문서 bytes 그대로 + 추록 1·2·post-1(각 sha 고정, `tools/make_doc.py`) |

- **의존:** a-2a 후보의 `recoryn.app.maintenance.MaintenanceFacade`, `recoryn.maintenance`, `storage/deletion_history.staged_name`, 시험 helper `tests/g09a_layouts.py`
  - `tools/run.py tree`가 a-2a `sha256.txt` 값을 확인한 뒤 얹는다.
  - a-2a가 바뀌면 다시 얹고 단일 모듈을 다시 돈다.

## 2. 봉인 해석과 편차(검토가 볼 곳)

- **추록 1:**
  - `database` 칸 매핑: 정상 반환은 kind·code, `MaintenanceError`는 kind null·error code. library 역할만 넘긴다.
  - probe 사실: Library DB는 `KNOWN_LEGACY`이고, a-2 `to_partial`은 `INVALID`다. 봉인 A축의 "CURRENT"·"INDETERMINATE" 이름표는 설명용이다. A 정상 행은 Library DB와 `to_current2` 두 입력이다.
  - 이력 4값의 판정 순서
  - 오류 code 닫힌 표
  - STRUCTURE 세부: 위치 일치, 앞쪽만 더 읽는 넓힘
  - `manifest_generation` 칸 추가(C-4 "generation만 적는다", C-2 목록에는 없음)
  - lock은 `O_CREAT` 없이 연다.
  - 제품 seam은 0이다.
- **추록 2(편차):** 봉인 계약의 한국어 notes와 한국어 도움말을 **닫힌 ASCII code와 영어 도움말**로 바꿨다.
  - 이유: cp1252 stdout(영문 Windows·CI)에서 한국어 `print`는 `UnicodeEncodeError`다(이 PC에서 확인). 지금 CLI 출력과 도움말도 모두 ASCII다.
  - 대응표는 추록 2에 있다. cp1252 하위 프로세스 단언은 CLI1 행에 있다.
- **C 작업 파일 행:** 루트의 `.deletion-stage-<32hex>.json`·`.deletion-atomic-…`는 a-2a 공용 규칙상 staged 파일이다. 그래서 첫 줄이 `STAGED`가 된다.
  - "결과 영향 0"은 세션 줄 칸에 대한 단언으로 구현했다(C7 두 단계).
- **post-1:**
  - P-1: 하위 항목 검사를 한 단계 lstat으로 바꿨다. 같은 규칙이고, 세션 3,000개 실행이 10.0 → 3.3 s가 됐다.
  - P-2: 메모리 실측. 스트리밍은 세션당 62.7 B, 모으기는 940.9 B이고 문턱은 512 B다.
  - P-3: W oracle이 `DirEntry.stat()`의 NTFS 지연 사본에 속았다. `os.lstat`으로 고쳤다. 제품 쓰기가 아님을 진단으로 확인했다.
  - P-4: D1은 lock 파일을 읽을 수 없어 stat으로 본다(Windows 필수 잠금).
  - P-5: 첫 줄 출력을 중단 처리 안으로 옮겼다.

## 3. 실행(지금, 단일 모듈만)

| 실행(`runs/`) | 결과 |
|---|---|
| `lf-1`: `test_inventory.py` · `test_cli_inventory.py` | **45 · 5 passed** |
| `crlf-1`: 같은 두 모듈(archive `core.autocrlf=true` + a-2a·후보 CRLF) | **45 · 5 passed** |
| `reg-lf-1`: `test_cli` · `test_gsp03c_cli_catch_all` · `test_gsp03b_cli_output`(cli.py 회귀, 하나씩) | 7 · 13 · 49 passed |
| 정적 | ruff check·format(4파일), mypy strict(`src/recoryn` 94파일) 통과 |
| 변이 정의 | GI-1~GI-24(`mutants/`, `tools/make_mutants.py`). 모든 anchor가 후보와 도구 tree에서 정확히 한 번 맞고, 적용본이 컴파일되며, 기대 시험이 있다. **실행 0** |

- 시작마다 커밋 여유는 7.5~8.5 GB였고, 다른 pytest는 0이었다.
- `tools/run.py tree`로 다시 조립한 tree가 손 조립 tree와 bytes까지 같다(캐시 제외).

## 4. HEAVY 결과(슬롯 뒤 채움) — `tools/heavy.sh SCRATCH`

- 여러 모듈 회귀 7파일(새 둘 + CLI e2e 다섯: `test_cli`·`gsp03b`·`gsp03c`·`test_cli_pending_deletions`·`test_cli_finalize`) LF·CRLF: 미실행
- 변이 24(LF, 변이마다 기대 행 `-x`): 미실행

## 5. 남는 것·미검증

- a-2a 공개 전에는 GF-10을 통합할 수 없다. a-2a 검토에서 `inspect_current`의 반환·오류가 바뀌면 추록 1 I-2 표와 A·B 기대가 바뀐다.
- 큰 S 행은 한 번에 약 12 s다(module fixture 4.3 s + 실행 7.3 s).
- 실장비, 실사용자 손상 DB, 네트워크 drive(UNC 문자열 거절만 시험)는 검증하지 않았다.
- POSIX lock 경로(`fcntl.flock`)는 실행하지 않았다(Windows 전용 확인).

## 6. 운영

- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0
- 쓰기는 `build/c3-gf/gf10/impl/`뿐이다(r365 GF-07 확인 보고는 `build/c3-gf/gf07/review-pb-seal/`). a-2a 폴더는 읽기만 했다.
- scratch tree·probe는 마지막에 지웠다. 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r2/report.md`

PARTIAL — GF-10 구현 r2: a-2a r3 위로 다시 맞춤(rcy-claude-pb, root 배정 r399, a-2a 판정 `build/g-p09a/a2/decisions-r9.json`). 제품·시험 bytes는 r1과 같고, 단일 모듈은 LF·CRLF 모두 통과했다. **남은 것은 HEAVY(회귀 7모듈 LF·CRLF, 변이 24)다. a-2a가 사슬에 공개된 뒤 그 위로 다시 맞추고 슬롯 차례에 돈다.** 자기 최종 승인 아님. 코드 검토는 root 하위 검토자다.

# GF-10 구현 r2

## 0. 기준과 산출(`build/c3-gf/gf10/impl/r2/`)

- **기준 tree:** `git archive 93ea258b`(a-2a r3의 기준) + a-2a r3 후보 13파일 + GF-10 후보 5파일
  - `tools/run.py tree`가 a-2a r3 `sha256.txt`(13개)를 확인한 뒤 얹는다. 예: `app/maintenance.py` `c30818c7`
  - GF-10의 `cli.py`는 `64af9192`와 `93ea258b`에서 같으므로, r1 후보 `cli.py`가 그대로 맞는다.
- **후보:** r1과 같은 bytes 5파일(`candidate/`)

| 파일 | sha256(앞 16) |
|---|---|
| `src/recoryn/app/inventory.py` | `7183b34499385525` |
| `src/recoryn/cli.py` | `c8ecf0fb74dc209e` |
| `tests/integration/test_inventory.py` | `590fefb4875eeca1` |
| `tests/e2e/test_cli_inventory.py` | `483e7ee946ed758f` |
| `docs/testing/gf10-inventory-cases.md` | `a8a03448e9cbb7fe` |

- **도구:**
  - `tools/run.py`: BASE `93ea258b`, A2A `build/g-p09a/a2a/r3`
  - `tools/make_mutants.py`, `tools/heavy.sh`(`rm -rf`에 빈 값 가드 `${WORK:?}`를 넣었다)
- **변이:** `mutants/` GI-1~GI-24(r1과 같은 정의). anchor가 r2 후보와 새 tree에서 모두 정확히 한 번 맞고, 적용본이 컴파일된다. 실행은 0이다.

## 1. a-2a r1 → r3 변경이 GF-10에 주는 영향

| a-2a r3 변경 | GF-10 쪽 | 기대 변화 |
|---|---|---|
| `inspect_current`: 삭제 이력 읽기 `OSError`이면 library 역할을 INDETERMINATE로 둔다(raise 안 함). 검증 실패(`ValidationError`)는 여전히 `MaintenanceError("MAINTENANCE_RESUME_REQUIRED", QUARANTINED)` | B3(STAGED)·B4(QUARANTINED)는 검증 실패 경로라 `database = {null, MAINTENANCE_RESUME_REQUIRED}` 그대로다 | 없음 |
| | 이력 `OSError`는 GF-10 자체 `_history`가 받아 입장 오류 `INVENTORY_READ_FAILED`를 낸다(추록 1 I-3). r1에서도 같은 줄이 났다(그때는 C0가 QUARANTINED로 raise했지만 첫 줄 전 단계라 출력에 보이지 않음) | 없음(관측 출력 같음). 이 경우의 행은 봉인에 없다 |
| `_inspect_file`: `sqlite3.DatabaseError`만 UNAVAILABLE로 받는다. 그 밖의 예외는 버그로 올라온다 | GF-10 `_database`는 `MaintenanceError`만 받는다. 그 밖은 `run_inventory` 입장 단계에서 `OSError` → `INVENTORY_READ_FAILED`, 그 밖 → `INTERNAL_ERROR` 닫힌 줄이다(추록 1 I-4) | 없음. 쓰레기·잘린 파일은 SQLite가 `DatabaseError`를 내므로 A3·A4는 그대로 INDETERMINATE다 |
| 분류 호출이 `maintenance.classify`로 옮겨졌다. role 없는 security, `_ROLE_COMPONENT` 추가 | GF-10은 library 역할만 넘긴다(security 0) | 없음 |
| `security` 패키지의 `check_path` 공개 export | GF-10은 `recoryn.storage._safe.check_path`·자체 `_entry`를 쓴다 | 없음 |
| `tests/g09a_layouts.py` 161줄 변경 | GF-10 시험이 쓰는 `build_legacy`·`to_current2`·`to_partial`·`to_future3`의 서명이 같다 | 없음 |

- **결론:** 봉인 45행의 기대가 바뀐 것은 없다. 그래서 구현 추록을 더하지 않았다.
- A 행의 probe 값(추록 1 I-2 표)도 그대로다. A1 `KNOWN_LEGACY`, A1b `CURRENT`, A2~A4 INDETERMINATE, A5 `INVALID`, A6 `UNSUPPORTED`를 손 literal과 `inspect_current` 일치로 다시 통과했다.

## 2. 실행(이 PC, 한 번에 pytest 하나, `-W error::ResourceWarning`, 시작마다 커밋 여유 확인)

| 실행(`runs/`) | 시작 때 여유 | 결과 |
|---|---|---|
| `lf-1/test_inventory` | 4.70 GB | **45 passed** |
| `lf-1/test_cli_inventory` | 4.65 GB | **5 passed** |
| `crlf-1/test_inventory`(archive `autocrlf=true` + a-2a r3·후보 CRLF) | 4.74 GB | **45 passed** |
| `crlf-1/test_cli_inventory` | 4.74 GB | **5 passed** |
| `reg-lf-1`: `test_cli` · `test_gsp03c_cli_catch_all` · `test_gsp03b_cli_output` | 4.78 · 4.76 · 4.60 GB | 7 · 13 · 49 passed |
| 정적 | — | ruff check·format(4파일), mypy strict(`src/recoryn` 94파일) 통과 |

## 3. 남은 것(순서)

1. root가 a-2a를 사슬 머리에 공개하면 그 commit 위로 다시 맞춘다(`tools/run.py`의 BASE·A2A를 공개 commit 하나로 바꾸고 a-2a 덧씌우기를 뺀다). `cli.py`가 그사이 바뀌었으면 3-way 병합한다(GF-14와의 병합은 GF-14 r2 재확인 R-5에서 충돌 0을 확인했다).
2. 그 위에서 단일 모듈을 다시 확인한다.
3. HEAVY 슬롯 차례에 `tools/heavy.sh`를 돈다(회귀 7모듈 LF·CRLF, 변이 24).
4. **결정 대기(r1 보고 §2):**
   - 추록 2(한국어 notes·도움말을 ASCII code·영어로 바꾼 편차)
   - `manifest_generation` 칸
   - 봉인 확인(p9)의 결과

## 4. 운영

- 쓰기는 `build/c3-gf/gf10/impl/r2/`뿐이다. a-2a 폴더는 읽기만 했다. scratch tree는 지웠다.
- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0, 변이 실행 0
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r3/impl-note-3.md`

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

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r3/report.md`

PARTIAL(재확인 대기) — GF-10 구현 r3(rcy-claude-pb, root 배정 r404, 판정 `build/c3-gf/gf10/decisions-r5.json`, 코드 검토 `impl/review-root-r1/report.md` `27aa1ff4` S2 1·S3 2). 제품 bytes 변경 0. 시험·문서만 고쳤고, 단일 모듈은 LF·CRLF 모두 통과했다. 재확인은 같은 검토자다. HEAVY(회귀 7모듈, 변이 24)는 a-2a 공개 뒤 슬롯 차례에 돈다. 자기 최종 승인 아님.

# GF-10 구현 r3

## 0. 봉인·기록

| 파일 | sha256(앞 16) | 시각 |
|---|---|---|
| `impl-note-3.md`(추록 3, 시험 편집 전 봉인) | `ca5a51d9` | 2026-12-26T18:28:58Z(`impl-note-3.json`) |
| `impl-post-2.md`(편집·실행 뒤 기록, GI-2 기대 이력 포함) | `61159a32` | — |

- 앞 봉인(`f349292a`), 추록 1·2, post-1의 bytes는 그대로다.
- 사례 문서 `candidate/docs/testing/gf10-inventory-cases.md` `168fe43d` = r2 문서 bytes 그대로 + 추록 3 + post-2. `tools/make_doc.py`가 앞 부분 sha256을 모두 고정 확인한다.

## 1. 지적별

| 판정 r5 | 반영 |
|---|---|
| **S2-1** | **W:** snapshot에 루트 자신의 mtime(`"<root mtime>"`). V9만 이 키와 `.writer.lock`을 뺀다 |
| | **spy:** A 일곱 행에 "루트 아래 경로 `sqlite3.connect` 0" 단언. 양성 대조는 DB 파일이 있는 여섯 행에서 루트 밖 a-2a TEMP 사본 connect ≥ 1이다. A2는 connect 0 |
| | **GI-2:** 기대 행을 A 일곱 모두로 바꿨다(`mutants/GI-2.json`). 봉인 → r1·r2 → r3 이력은 post-2 Q-1에 적었다. A1이 죽이는지는 슬롯 변이 때 확인한다 |
| **S3-1** | 추록 3 행 둘을 넣었다 |
| | **S4:** UNC 루트 → `LIBRARY_ROOT_UNSAFE`, spy 인자에 "server" 0이다. junction 루트 → 같은 줄, 대상 snapshot이 같고 대상·링크 아래 open·scandir 0이다 |
| | **E3:** 첫 줄 emit 중 `KeyboardInterrupt` → `[{"sessions": 0, "complete": false, "error": "INTERRUPTED"}]`, 130, W |
| | 나머지 미시험 code는 추록 3 I-14 알려진 공백 표에 적었다: sessions junction·hardlink lock·drive type, 입장 `INVENTORY_READ_FAILED`(O-2), `INTERNAL_ERROR`, `INSPECTION_UNAVAILABLE`, lock 디렉터리(O-3) |
| **S3-2** | 로그마다 첫 줄에 시작 때 커밋 여유를 적는다. `candidate.diff`를 넣었다. r1 `impl/sha256.txt`는 r1 목록이고 r2부터는 각 폴더 `sha256.txt`가 대신한다(추록 3 I-15) |
| O-1 | root가 추록 2와 `manifest_generation`을 수락했다. 추록 3 머리에 적었다 |

## 2. 후보(`candidate/`, `candidate.diff` = `93ea258b` 대비 5파일)

| 파일 | r2 대비 | sha256(앞 16) |
|---|---|---|
| `src/recoryn/app/inventory.py` | 같음 | `7183b344` |
| `src/recoryn/cli.py` | 같음 | `c8ecf0fb` |
| `tests/e2e/test_cli_inventory.py` | 같음 | `483e7ee9` |
| `tests/integration/test_inventory.py` | **바뀜**(snapshot root mtime, `under()`, A spy, V9, S4, E3) | `sha256.txt` 참조 |
| `docs/testing/gf10-inventory-cases.md` | **바뀜**(추록 3·post-2 덧붙임) | `168fe43d` |

## 3. 실행(`runs/`, 기준 `93ea258b` + a-2a r3 13파일 + r3 5파일, 한 번에 pytest 하나, 로그 첫 줄 = 시작 때 커밋 여유)

| 실행 | 결과 |
|---|---|
| `lf-1/test_inventory` | **47 passed**(9.94 GB) |
| `lf-1/test_cli_inventory` | **5 passed**(9.54 GB) |
| `crlf-1/test_inventory` | **47 passed**(9.49 GB) |
| `crlf-1/test_cli_inventory` | **5 passed**(9.64 GB) |
| 정적 | ruff check·format 통과(시험 모듈 형식 변경 0). 제품 bytes가 r2와 같아 mypy(r2: 94파일 통과)는 그대로다 |
| 변이 | 24개 재생성(`tools/make_mutants.py`). GI-2 기대만 바뀌었다. 실행 0 |

## 4. 남은 것

1. 같은 검토자의 짧은 재확인
2. a-2a 공개 뒤 그 commit 위로 다시 맞춘다(`tools/run.py` BASE·A2A)
3. HEAVY 슬롯 차례에 `tools/heavy.sh`를 돈다(회귀 7모듈 LF·CRLF, 변이 24, GI-2가 A1에서 죽는지 포함)

## 5. 운영

- 쓰기는 `build/c3-gf/gf10/impl/r3/`뿐이다. scratch tree는 지웠다.
- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0, 변이 실행 0
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r4/impl-note-4.md`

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

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r4/impl-note-5.md`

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

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r4/report.md`

REVIEW_READY(HEAVY 대기) — GF-10 구현 r4 + r4 추록(판정 r7 문서 셋, §7): 사슬 맨 위 재기준(rcy-claude-pb, root 배정 r423, 판정 `build/c3-gf/gf10/decisions-r6.json` 코드 검토 닫힘). r3 5파일을 `c95dab891e1719fa1a756f595a9a862891f2c7a6` 위로 옮겼다. 뜻은 바꾸지 않았고, `cli.py`만 3-way 병합했다(충돌 0). 단일 모듈 LF 둘이 통과했다. HEAVY(회귀 7모듈 LF·CRLF + 변이 24)는 r4 bytes로 슬롯 차례에 돈다. 자기 최종 승인 아님.

# GF-10 구현 r4

## 0. 봉인·기록

| 파일 | sha256(앞 16) | 시각 |
|---|---|---|
| `impl-note-4.md`(추록 4, 재기준 메모, 후보 bytes 전 봉인) | `259e1cd0d7d0b1e3` | 2026-12-26T19:54:41Z(`impl-note-4.json`) |

- 앞 봉인 `f349292a`, 추록 1~3, post-1·2의 bytes는 그대로다.
- 수락 규칙은 추록 4의 I-18(1~5)이다. 병합 전에 정했고, `tools/make_r4.py`가 1·2·3·5를 단언한다. 4는 판독으로 확인했다.

## 1. 후보(`candidate/`, `candidate.diff` `0efe246f` = `c95dab89` 대비 5파일)

| 파일 | r3 대비 | sha256(앞 16) |
|---|---|---|
| `src/recoryn/cli.py` | **3-way 병합**: base `93ea258b`, ours r3 `c8ecf0fb`, theirs `c95dab89` | `cd86f8bad1e78633` |
| `src/recoryn/app/inventory.py` | 같음 | `7183b34499385525` |
| `tests/integration/test_inventory.py` | 같음 | `bf87b267cebd696b` |
| `tests/e2e/test_cli_inventory.py` | 같음 | `483e7ee946ed758f` |
| `docs/testing/gf10-inventory-cases.md` | 같음 | `168fe43d864bfb11` |

- `cli.py`의 `c95dab89` 대비 차이는 r3의 GF-10 hunk 셋과 같다: subparser `@@ -66`, `_print_flushed` `@@ -197`, inventory 분기 `@@ -503`.
- r3 대비 차이는 GF-14 hunk 둘과 같다(I-18(2), 줄 단위 단언).

## 2. inventory 분기와 GF-14 루트 거부의 순서(I-18(3)·(4))

- **병합본 순서:**
  - inventory 분기 `:529`
  - GF-14 import `from recoryn.app.storage_root import storage_root_text` `:539`·`StorageRootRejected` `:541`
  - 공용 `try:` `:546`
  - `with Library(args.root)` `:547`
  - `isinstance(error, StorageRootRejected)` 갈래
  - inventory는 GF-14 import보다 앞이고 공용 try 밖이다(GF-10 계약 그대로).
- **뜻:**
  - GF-14의 루트 거부는 `Library.__init__`의 `active_store_root`(`c95dab89:src/recoryn/storage/library.py:280`)에서 난다. inventory는 `Library`를 만들지 않으므로 `STORAGE_ROOT_*` JSON이 inventory에 나오지 않는다.
  - inventory의 루트 입장은 자기 `_admit_root`(`_safe.root_path` + `check_path`)다.
    - UNC, GetDriveType 0·1·4(알 수 없음·없음·네트워크), 경로 구성요소(조상 포함, `check_path` docstring) 링크는 모두 `LIBRARY_ROOT_UNSAFE`다.
    - 동기화 폴더(OneDrive·Dropbox)는 거부하지 않고 읽는다(읽기 전용).
  - 이것은 다음과 맞는다.
    - GF-14 검토 기록 R-5(`c95dab89:docs/reviews/gf-14-review.md:160-161`)
    - GF-14 사례 RV-01·SR-07b(`root_path`는 동기화 판별을 부르지 않음, `gf14-sync-root-cases.md:304`·`:322`)
  - 사슬의 `root_path`는 drive type 조회를 `_drive_type`으로 옮겼을 뿐 뜻이 같다(UNC → 거부, 0·1·4 → 거부, 그다음 `check_path`).
  - inventory의 C0 진단(a-2a `inspect_current`)은 `tempfile.mkdtemp` TEMP 사본만 쓰고 `Library`를 만들지 않는다(`c95dab89:src/recoryn/app/maintenance.py:93`). 그래서 GF-14가 그 경로에도 닿지 않는다.

## 3. root 확인 요청(뜻 변경 0, 기록)

- **Q-1:** GF-14 검토 머리의 "CLI 모든 명령에서 lane code보다 먼저인 `STORAGE_ROOT_*` 거부"에 GF-10 공개 뒤 inventory가 설계된 예외로 남는다.
  - 공개 문서(GF-10 검토 기록이나 GF-14 사례)에 한 줄 적을지 정해 달라.
  - 권고: GF-10 공개 검토 기록에 "inventory는 `root_path` 입장(`LIBRARY_ROOT_UNSAFE`)을 쓰고 동기화 루트를 읽는다(GF-14 R-5)"를 적는다.
- **Q-2(관찰):** 동기화 폴더 안 클라우드 전용 placeholder 파일을 inventory가 읽으면 동기화 클라이언트가 내려받는다.
  - 기본 검사는 크기와 저널 끝 4 KiB~65,537 bytes만 읽고, `--verify`는 전부 읽는다.
  - 이것은 Recoryn이 외부 제공자로 보내는 전송이 아니다. GF-14는 placeholder 속성을 동기화 증거로 쓴다.
  - inventory가 그런 루트를 막을지는 GF-10 계약 밖이다. r4는 바꾸지 않는다.

## 4. 실행(`runs/lf-1/`, tree = `git archive c95dab89` + r4 5파일, 한 번에 pytest 하나)

| 실행 | 시작 때 커밋 여유 | 결과 |
|---|---|---|
| `test_inventory`(LF) | 7.89 GB | **47 passed in 21.04s** |
| `test_cli_inventory`(LF) | 7.58 GB | **5 passed in 2.37s** |
| tree 안 정적 | — | ruff check 4파일 통과, `ruff format --check` 4파일 형식 그대로, mypy `cli.py`·`inventory.py` "no issues" |

- **tree 확인:**
  - `pyproject.toml` `pythonpath = ["src"]`
  - tree의 `cli.py` = `cd86f8ba`, `library.py` = `c95dab89`의 `a622110d`
  - import 출처는 tree의 `src`다.
- `build/` 경로에서 ruff를 직접 돌리면 import 정렬(I001) 4건이 나온다. GF-14가 쓴 그대로의 줄(`cli.py:539-541`)도 잡히므로 경로 문맥 탓이다. tree 안에서는 0건이다.
- scratch tree 둘은 지웠다.

## 5. HEAVY 준비(`tools/`)

- **`run.py`:** r3 대비 BASE를 `c95dab89`로 바꾸고 a-2a overlay 블록과 `hashlib` import를 뺐다. 나머지(L34 대기 ≥ 3 GB, 회귀 7모듈, 변이 실행)는 같다. ruff 통과.
- **`heavy.sh`:** r3와 같은 bytes다(`IMPL`이 r4를 가리킨다).
- **변이 24:** `mutants/`는 r3 사본이다. 고정 문자열 24개 모두 r4 tree에서 1회다(`cli.py`의 GI-12 두 편집·GI-23 포함).
- GI-2가 A1에서 죽는지는 HEAVY에서 본다(판정 r6).
- **슬롯 차례에 돌릴 명령:** `sh build/c3-gf/gf10/impl/r4/tools/heavy.sh <scratch>`

## 7. r4 추록(판정 r7, root r426)

**봉인:** `impl-note-5.md` `c52abdc500c181bd`를 2026-12-26T20:01:29Z에 봉인했다(`impl-note-5.json`). 문서를 고치기 전이다. 제품·시험 bytes는 바뀌지 않았다.

**파일 집합:** 5 → 7(`candidate.diff` `460bb062`, `c95dab89` 대비)

| 파일 | 바뀐 것 | sha256(앞 16) |
|---|---|---|
| `docs/testing/gs-p03b-cli-output-cases.md`(새로 듦) | 머리 줄 GF-10, GF-14 예외 문장 끝에 inventory 예외 문장(Q-1), 지금 `cli.py` 줄 번호 GF-10 이동 반영 | `5a16723125023581` |
| `docs/testing/gs-p03c-cli-catch-all-cases.md`(새로 듦) | 같은 셋. 예외 문장에 "공용 try 밖이라 GF-14 거부도 이 catch-all도 거치지 않는다, 예상하지 못한 예외는 자기 `INTERNAL_ERROR`"를 더함 | `9c6cea675c8b5914` |
| `docs/testing/gf10-inventory-cases.md` | r3 bytes(`168fe43d` 고정) 뒤에 추록 4·5를 그대로 붙임. Q-1 문장과 Q-2 알려진 위험 KR-1이 추록 5에 있다 | `888b5191c088fe97` |
| 그 밖 넷(`cli.py`·`inventory.py`·시험 둘) | 그대로 | `cd86f8ba`·`7183b344`·`bf87b267`·`483e7ee9` |

**도구:** `tools/make_docs_r4.py`가 다음을 단언한다.
- 넣은 문장은 추록 5의 고정 문장과 같다.
- 바꾼 문자열은 모두 정확히 한 번 나온다.
- 추록 4·5와 r3 문서 bytes는 고정 hash와 같다.

**줄 번호 다시 맞춤:**
- 판정 r7은 "한 줄씩"이었다. 머리 줄과 줄 번호는 GF-14 선례를 따라 함께 고쳤다. 두 문서가 GF-10 파일 집합에 들었고, GF-10이 `cli.py` 줄을 옮기기 때문이다.
- 대응은 `c95dab89` 줄 N → 70~199는 +18, 200~505는 +23, 506 이상은 +32다. 인용 32줄의 내용이 같음을 확인했다.
- 원치 않으면 `make_docs_r4.py`의 해당 `edit`를 지우고 다시 돌리면 된다.

**실행:** 문서만 바뀌었다. 두 gs 문서를 읽는 시험은 없어(`tests/` 안 docstring 이름 둘뿐) 다시 돌리지 않았다. §4 결과는 그대로다. HEAVY는 7파일 r4 bytes로 슬롯 차례에 돈다.

## 6. 운영

- **쓰기:** `build/c3-gf/gf10/impl/r4/`뿐이다(그리고 scratch tree, 지움).
- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기, 변이 실행, CRLF 실행
- 미추적 보류 4건은 그대로다.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r4/heavy/note.md`

**GF-10 r4 HEAVY 실행 전 기록(rcy-claude-pb, HEAVY 슬롯 `heavy-slot.json` `6f8f8e13`, root 알림 r585 = `decision-heavy-procs-r1.json` `e11d3e1b`, 판정 GF-10 r7, 실행 전 봉인).** 자기 최종 승인 아님.

# GF-10 r4 HEAVY 실행 전 기록

## 1. 무엇을 돌리나

- r4 보고 §5와 §7의 묶음이다. 후보는 r4 `candidate/` 7파일(`candidate.diff` `460bb062`)이다.
- **tree:** `run.py tree`가 `git archive c95dab89`(LF와 `core.autocrlf=true` CRLF 둘)에 후보를 얹는다. 자리는 `heavy/scratch/`다.
- **순서:**
  1. 회귀 7모듈 LF(pytest 하나)
  2. 같은 회귀 CRLF
  3. 변이 GI-1~24(LF, 변이마다 기대 행)
- 원본 `tools/heavy.sh`와 같은 순서다.
- **판정 규칙:** r4 `run.py` 그대로(봉인 GF-10 변이 규칙). 변이 pytest 종료 코드가 0이 아니면 KILLED다. GI-2가 A1에서 죽는지는 로그로 본다(판정 r6).

## 2. r585에 따른 실행기 변경(원본 `tools/heavy.sh`는 그대로 둔다)

- **`heavy/heavy-hp.sh`:** 원본과 같은 단계와 순서에 단계 가드를 더했다.
  - 가드는 시작과 각 단계 뒤에 부르는 `heavy_procs.py check --owner pB`다(명령 치환으로 혼자 부름).
  - 0이 아니면 `HEAVY-STOPPED`이고 exit 3이다.
  - 기록은 `runs/heavy-stages.txt`다.
- **묶음 전체:** `heavy_procs.py run --owner pB --label gf10-r4 -- sh heavy/heavy-hp.sh heavy/scratch`로 감싼다. 래퍼 종료 4면 그 묶음의 잔류 증거는 무효다.
- **메모리:** `run.py`가 pytest와 변이마다 commit 여유 3 GB 이상을 기다린다. RAM 6 GB 이상은 시작 전에 내가 따로 확인한다(L34).

## 3. 결과 읽기

| 대상 | 읽는 법 |
|---|---|
| 회귀 | `runs/heavy-lf/regress.log`, `runs/heavy-crlf/regress.log`의 passed 수 |
| 변이 | `runs/mutants-lf/results.json`(KILLED·SURVIVED)과 변이별 log |
| 잔류 | 래퍼 끝 줄과 `runs/heavy-stages.txt` |

- 기대와 다르면 고치기 전에 `heavy/post-*.md`에 먼저 적는다.

## 구현·HEAVY 보고: `build/c3-gf/gf10/impl/r4/heavy/report.md`

HEAVY 끝 — GF-10 r4(rcy-claude-pb, HEAVY 슬롯, root 알림 r585, 판정 GF-10 r6·r7)

- **실행 전 기록:** `note.md` `a805ec1e`, 2026-12-27T04:36:04Z 봉인
- 자기 최종 승인 아님.

# GF-10 r4 HEAVY 보고

## 1. 묶음

- **명령:** `heavy_procs.py run --owner pB --label gf10-r4 -- sh heavy/heavy-hp.sh heavy/scratch`
- **시각:** 2026-12-27T04:38:47Z~04:40:47Z
- **래퍼:** 종료 0, `leftovers=0`(`run.log`)
- **`heavy-hp.sh` `1c75bafc`:** `tools/heavy.sh`(`c8d88364`)와 같은 단계·순서에 `heavy_procs.py check --owner pB` 가드를 더했다. 가드는 시작과 각 단계 뒤에 있다.
- **tree:** `run.py`(`286c16ce`)가 `git archive c95dab89`의 LF와 CRLF(`core.autocrlf=true`) 위에 r4 후보 7파일(`candidate.diff` `460bb062`)을 얹었다. 끝에 지웠다.

## 2. 결과

| 단계 | 결과 |
|---|---|
| 가드 4곳(start, regress-lf, regress-crlf, mutants) | 모두 `heavy_procs pB 0`(`runs/heavy-stages.txt`) |
| 회귀 7모듈 LF(pytest 하나, 시작 commit 8.57 GB) | **168 passed**(30.83 s, `runs/heavy-lf/regress.log`) |
| 같은 회귀 CRLF(시작 8.70 GB) | **168 passed**(30.15 s) |
| 변이 GI-1~24(LF, 변이마다 기대 행, `-x`) | **24/24 KILLED**(`runs/mutants-lf/results.json`, 시작 commit 최저 8.05 GB) |

- **판정 r6 질문(GI-2가 A1에서 죽는가):** 그렇다. GI-2의 첫 실패는 `test_a_database_fact_is_the_c0_inspection_and_lines_match_the_hand_tree[GF10-A1]`이고, AssertionError다.
- **변이별 실패 꼴(로그 판독):**
  - 23개는 시험 본문 단언(AssertionError, 또는 pytest가 앞머리를 뗀 `assert …`)에서 첫 실패가 났다.
  - **GI-15**만 `test_v8_lock_is_held_for_the_whole_run`의 `pytest.raises`가 `Failed: DID NOT RAISE StateConflict`로 실패했다. 시험 본문의 검사이고, GF-10 봉인 규칙(pytest 종료 코드가 0이 아니면 KILLED)으로는 KILLED다. b 계열의 더 엄격한 규칙(본문 `assert`의 AssertionError만)으로 읽으면 세지 않는 꼴이라 관찰로 적는다.

## 3. 운영

- **L34:** 한 번에 pytest 하나였다. 시작 전 RAM·commit을 확인했고, `run.py`가 pytest와 변이마다 commit 3 GB 이상을 기다렸다.
- **쓰기:** `impl/r4/heavy/`와 `impl/r4/runs/`(heavy-lf, heavy-crlf, mutants-lf, heavy-stages.txt)다. tree는 `heavy/scratch/`에 두었고 묶음이 지웠다.
- **0인 것:** Git 쓰기, 자동 메모리 쓰기, 하위 에이전트, `build/` 재귀 검색

## 구현·HEAVY 보고: `build/c3-gf/gf10/publish-prep/merge-record.md`

# GF-10 공개 후보 병합 기록(root 배정 r592) — rcy-claude-p9(비작성자)

- **후보:** GF-10 r4 `impl/r4/candidate/`(7파일). r4 후보와 HEAVY(판정 r8)는 `c95dab89` 위다.
- **공개 기준:** WRITER commit `13470007`(아직 main 아님). 계산은 `3be2fc3b` + WRITER r7 후보로도 같이 했다(`prep.md`).
- `c95dab89`은 `1c919eb`(같은 제목)의 rebase 전 판이라 main의 조상이 아니다.

## 1. 후보 7파일의 기준 대 공개 기준

| 파일 | `c95dab89` | `3be2fc3b` | `13470007` | 처리 |
| --- | --- | --- | --- | --- |
| `docs/testing/gf10-inventory-cases.md` | 없음 | 없음 | 없음 | 새 파일 그대로 |
| `docs/testing/gs-p03b-cli-output-cases.md` | `19a1b57f` | `10f42590` | `10f42590` | **3-way**(아래) |
| `docs/testing/gs-p03c-cli-catch-all-cases.md` | `19ec16c0` | 같음 | 같음 | 그대로 |
| `src/recoryn/app/inventory.py` | 없음 | 없음 | 없음 | 그대로 |
| `src/recoryn/cli.py` | `081154b1` | 같음 | 같음 | 그대로 |
| `tests/e2e/test_cli_inventory.py` | 없음 | 없음 | 없음 | 그대로 |
| `tests/integration/test_inventory.py` | 없음 | 없음 | 없음 | 그대로 |

- (값은 blob id 앞 8자다.) WRITER·UI-STALE 후보와 겹치는 파일은 0이다.

## 2. `docs/testing/gs-p03b-cli-output-cases.md` 3-way

- **판독 사본:** `merge/base/`(`c95dab89:`), `merge/theirs/`(`13470007:`). ours는 r4 후보다.
- **사슬의 변경:** `1c919eb`이 한 줄을 바꿨다. `ui/main.py` 줄의 "GF-14 공개 때 root가 공개 부모 `f8a73fdf` 위 병합본…"에서 `f8a73fdf`가 `c049ba0f`가 됐다.
- **GF-10의 변경:** 다섯 줄(GF-10 문단 추가, `cli.py` 줄 번호 갱신 세 줄, 예외 문장 끝)이다. 그 가운데 LISTU·LIST 줄이 사슬이 바꾼 줄 바로 위에 붙어 있다.
- **`git merge-file -p --diff3`: 종료 1(충돌 1).** 서로 다른 줄을 고쳤지만 맞닿은 줄이라 한 덩어리 충돌이 됐다.
- **해결(`tools/resolve_gsp03b.py`, 단언):** ours 본문에 theirs의 한 줄 변경만 옮긴다.
  - theirs − base가 정확히 그 한 줄이고, 바뀐 것이 그 토큰 하나임을 단언했다.
  - ours가 그 줄을 건드리지 않았음을 단언했다.
  - 결과 − ours = 그 한 줄, 결과 − theirs = ours − base(줄 집합 같음)를 단언했다.
  - 끝 줄바꿈은 유지한다(CR 0).
- **결과:** sha256 `ab776babb292f928ecc6b9b45f59ab3655c4eff3614dc77ab97f3ac28240eea8`, `merge/out/`과 `candidate/`
- **실행 영향:** 문서 파일이라 시험 실행에는 영향이 없다. 내용이 맞는지는 docs 검토에서 본다. 바뀐 것은 공개 부모 표기 한 토큰이다.

## 3. 공개 후보(`candidate/`)

- r4 후보 7파일이다. 위 문서만 해결본이고, 나머지 여섯은 r4 bytes 그대로다.

## 사후 관찰: `build/c3-gf/gf10/impl/impl-post-1.md`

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

## 사후 관찰: `build/c3-gf/gf10/impl/r3/impl-post-2.md`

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
