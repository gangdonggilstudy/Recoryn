# G-P13b-c-i 경우의 수 — guard identity(MX1) 시험만

상태: **봉인(코드보다 먼저). 봉인 기록은 `work/case-space-seal.txt`**. 작성 rcy-claude-p9(root 배정 r57). 자기 최종 승인 0. 같은 모델 사이의 작업이다(D06 예외).

- **기준.** main `e76cf56`. 계약 G-P13b r2(`build/g-p13b-contract/r2/`, 판정 `decisions-r2.json`이 수락) §3.3·cases c-i.
- **유형.** 시험 보강(시험만). 제품 변경은 0이다. 모든 행은 HEAD에서 PASS해야 한다(`push-units.md:45`).
- **파일.**
  - 신규 `tests/unit/test_g13b_guard_identity.py`
  - `docs/testing/g13-manual-model-cases.md` 끝에 절 `§G-P13b-c-i`를 덧붙인다(append-only)

## 1. 대상(HEAD `e76cf56`, `src/recoryn/models/_artifact_io.py`)

| 대상 | 위치 |
| --- | --- |
| `_windows_guard` | `:151-210`. 이름을 share-read로 열고, 열린 handle의 정보와 이름의 `lstat`을 대조한다 |
| 이름 `lstat` | `:196` `named = path.lstat()` |
| 대조 조건 네 항 | `:200-205`: volume(`:201`), file index(`:202`), reparse 속성 `0x400`(`:203`), 파일의 link 수 ≠ 1(`:204`, 폴더는 보지 않음) |
| 거부 | `:206` `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY` |
| `freeze`의 guard 순서 | `:691-694`: 파일마다 guard(`:692`), 그다음 폴더 guard(`:693`), 그다음 `_verify_bundle`(`:694`) |
| 실패 정리 | `freeze` except(`:696-699`): guard 해제 → `_remove_owned(directory, names, io)`(`:699`) |

- **seam.** `ArtifactIo.guard` override(선례 X-20 `tests/unit/test_manual_models.py:1312-1331`, X-22 `:1334-1353`)다. 첫 파일 guard 직전에 주입한다.
- **OS 조작 선례.** `tests/integration/test_model_bundle.py:503-513`(`os.replace` + `_winapi.CreateJunction`, `os.link` alias)이다. 둘 다 관리자 권한 없이 만든다.

## 2. 축과 분모

축은 대조 항 4(volume, index, reparse, link 수) × guard 종류 2(파일, 폴더)다. Ω = 8이다.

| 조합 | 판정 | 근거 |
| --- | --- | --- |
| link 수 × 폴더 | 불가능 | 폴더는 link 수를 보지 않는다(`:204` `not directory and`) |
| volume × 파일·폴더, index × 파일·폴더 | 축약(4) | handle과 이름이 다른 객체를 가리켜야 한다. share-read handle이 연 객체의 이름 변경·삭제를 막으므로, CreateFileW와 `lstat` 사이의 경쟁 치환이 필요하다. 결정적 트리거가 없다(판정 D11 A, 관찰로 남김) |
| reparse × 파일 | 축약(1) | 파일 symlink는 SeCreateSymbolicLink 권한(또는 개발자 모드)이 필요하다. 권한 없이 만들 수 없다. `check_path`도 symlink를 따로 거부한다 |
| **link 수 × 파일** | **E: G13B-I-01** | 첫 파일 guard 직전에 bundle 밖으로 `os.link` alias를 만든다 |
| **reparse × 폴더** | **E: G13B-I-02** | 첫 파일 guard 직전에 bundle 폴더를 옮기고 그 자리에 junction을 만든다 |

Ω 8 → F 7(불가능 1) → E 2(축약 5).

## 3. 행과 손 oracle

| ID | 주입(첫 파일 guard 직전, 1회) | 기대 |
| --- | --- | --- |
| G13B-I-01 | `os.link(<bundle>/<첫 파일>, <tmp>/alias.bin)`. alias는 bundle 부모 밖이다 | `freeze`가 `ProviderError`를 던진다. code는 `"MODEL_CHECKSUM_MISMATCH"`, `detail`은 `"GUARD_IDENTITY"`다(손 literal). bundle 부모는 빈다. 원본 모델 3파일의 bytes는 그대로다. alias는 시험 소유로 남고(link 수 1, 첫 파일의 원래 bytes) 행 끝에 시험이 지운다 |
| G13B-I-02 | `os.replace(<bundle>, <tmp>/moved)` 뒤 `_winapi.CreateJunction(<tmp>/moved, <bundle>)`. 옮긴 폴더는 bundle 부모 밖이다 | 같은 code·`detail`이다. 파일 guard는 junction을 통과해 성공하고, 폴더 guard가 reparse 속성으로 거부한다. bundle 부모는 빈다(정리가 junction 자체를 지움). 원본 모델 bytes는 그대로다. 옮긴 폴더에는 파일이 남지 않는다(정리가 junction을 따라 소유 이름을 지움). 시험이 빈 폴더를 지운다 |

- **공통.** Whisper 합성 폴더(`FILES`, `tests/unit/test_manual_models.py:49-53`)를 확인하고 `freeze(evidence, parent=<tmp>/bundles, io=Hook())`를 직접 부른다. 실제 모델·네트워크·비밀은 0이다.
- **oracle 독립.** code·detail은 손 literal이다. `_windows_guard`·`check_path`의 결과를 기대 계산에 쓰지 않는다.
- **잔여물.** 행 끝 `finally`에서 alias·옮긴 폴더·junction을 지운다. `_PENDING`은 건드리지 않는다(`freeze` 실패 경로는 대기 목록을 쓰지 않음).

## 4. 필수 변이

| ID | 정의(HEAD `_artifact_io.py`) | 예상 검출 |
| --- | --- | --- |
| MX1 | `:200-206`의 대조 조건과 거부(`if (...): raise ...GUARD_IDENTITY`)를 지운다(검토 문서 MX1: guard의 handle-이름 identity·reparse·link 대조 제거) | I-01, I-02. 예상 경로: guard가 통과한 뒤 `_verify_bundle`의 `hash_file` → `local_path` → `check_path`가 hardlink·junction 조상을 `CAPABILITY_UNSUPPORTED/PATH_LINK`로 거부한다. 그래서 code가 달라 행이 실패한다(실행으로 확인) |

## 5. 게이트

- HEAD LF·CRLF에서 2/2 PASS다. 수집 node ID는 `G13B-I-01`·`G13B-I-02`와 같다.
- MX1에서 2/2 FAIL(KILLED)이다.
- 같은 프로세스에서 `tests/unit/test_manual_models.py`와 함께 돌려 상호 간섭 0을 확인한다(모듈 전역 `_BUNDLES`·`_PENDING`).
- tree 안 ruff check·format.
- 신규 모듈 60초 이하가 목표다. 동시 시험 프로세스는 1개다. 실행 전 L34를 확인한다.
