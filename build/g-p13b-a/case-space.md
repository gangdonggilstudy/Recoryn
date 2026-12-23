# G-P13b-a 경우의 수 — 대기 봉인 사본의 해제 조건

상태: **봉인(코드보다 먼저). 봉인 기록은 `work/case-space-seal.txt`**. 작성 rcy-claude-p9(root 배정 r60). 자기 최종 승인 0. 같은 모델 사이의 작업이다(D06 예외).

- **계약.** G-P13b r2 단위 a(`build/g-p13b-contract/r2/`, contract `ea769387…`, cases `79b38c94…`)다. 판정은 `decisions-r1.json`·`decisions-r2.json`이다. 분모·행·필수 변이는 §A(계약 cases r2 단위 a 절, bytes 그대로)를 따른다. A 21행, 필수 변이 19다.
- **BASE.** main `8e4e533`. `e76cf56` 이후 바뀐 파일은 `ui/main.py`뿐이다. 이 단위의 대상 파일(`models/_artifact_io.py`, `ui/models.py`, `ui/ai_bridge.py`, 두 시험 모듈, g13 사례 문서)은 `e76cf56`과 bytes가 같다. 그래서 계약의 줄 번호를 그대로 쓴다.
- **유형.** 기능·오류 수정. 실제 모델 다운로드·STT·네트워크는 0이다.

## 0. 파일(계약 §3.1)

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/models/_artifact_io.py` | 공용 예비량 함수, 해제 폭 상수, 해제 함수, 재사용 경로의 이름 목록 검사, `__all__` |
| `src/recoryn/ui/models.py` | `refresh_cleanup`(`:770-777`)이 해제 → `cleanup_pending()` 집계 순서로 부른다(O-1) |
| `tests/unit/test_manual_models.py` | A-01~A-19(19행)와 helper |
| `tests/ui/test_manual_model_ui.py` | A-20·A-21(2행, 기존 module `world` fixture, 가짜 vault `:460-472`) |
| `docs/testing/g13-manual-model-cases.md` | 끝에 절 `§G-P13b-a`(append-only) |

`ui/ai_bridge.py`는 바꾸지 않는다. tick이 이미 `refresh_cleanup`을 try 없이 부른다(`:1357-1359`).

## 1. 구현 계약(판정 반영)

- **공용 예비량(C-a6, R1-04).** `_reserve_bytes(total) = max(RESERVE_MINIMUM, total * RESERVE_FRACTION // 100)` 한 벌을 둔다. `_reserve`(`:628-636`)와 해제가 함께 부른다. 식 한 벌은 정적 확인 항목이다(O-2).
- **해제 폭.** `RELEASE_MARGIN = 256 MiB`다(판정 (다)).
- **해제 함수(C-a1~C-a3).** 이름은 `release_low_space()`이고, 닫은 수를 돌려준다.
  1. lock 안에서 `users == 0`이고 `sealed`인 (record, use) 목록을 뜬다.
  2. lock 밖에서 각 사본 io(`bundle._io`)로 `disk_usage(bundle.directory)`를 조회한다. 모든 조회가 어떤 닫기보다 먼저다(판정 (나)).
  3. `free < _reserve_bytes(total) − RELEASE_MARGIN`이거나 조회가 OSError이면 고른다(D4 A).
  4. lock 안에서 고른 것마다 `users == 0 and _BUNDLES.get(record) is use`일 때만 pop한다.
  5. lock 밖에서 `_close_now`로 닫는다.
- **재사용 경로(C-a4, R2-01).**
  1. 원본 재검사 뒤 lock 밖에서 `_exact_listing(bundle.directory, set(bundle.names), 획득의 io)`를 한다. OSError도 불일치다.
  2. 그다음 **한 `_LOCK` 구간**에서 판정한다.
     - 일치하고 sealed이며 같은 객체이면 `users += 1`이고 재사용한다(기존).
     - 불일치이면서 `users == 0 and _BUNDLES.get(record) is use`이면 pop한다(ⓐ). 그리고 lock 밖에서 닫고 새로 복제한다.
     - 그 밖의 불일치는 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다(ⓑ, D14 A).
  3. lock을 다시 잡아 판정하는 `_retire`는 이 갈래에 쓰지 않는다.
- **O-1.** `refresh_cleanup`은 `release_low_space()`를 먼저 부른 뒤 `cleanup_pending()`을 센다.
- **I4.** 해제 함수는 `disk_usage`의 OSError를 밖으로 내지 않는다. 닫기 실패는 기존 `_close_now` 규칙(정리 대기)이다.
- **R2-03(C-a7 문구).** 복제 직후 free는 "`reserve − 할당 여유` **이상**"이다. 할당 여유는 파일 수 × cluster 크기 이하다. 파일 수 상한은 Whisper 8개(필수 3 + 선택 3 + license 최대 2), 화자 5개(3 + license 2)다. NTFS cluster는 최대 2 MiB이므로 할당 여유는 16 MiB 이하다. 이 값은 256 MiB보다 훨씬 작다. 결론(복제 직후 해제 없음, 사용자가 공간을 비우기 전에는 반복 없음)은 그대로다.

## 2. 시험 구동(helper, `tests/unit/test_manual_models.py`)

- **`Space(ArtifactIo)`.** 경로 선택형 공간과 hook을 둔다.
  - `low_at`(경로 집합)이면 `free = low`, `everywhere`이면 모든 경로에서 `low`다. 그 밖은 충분한 `high`(1 TiB)다.
  - `total`은 볼륨 크기다.
  - `fail_usage`(경로 집합)는 `disk_usage` OSError, `fail_listdir`(경로 집합)는 `listdir` OSError다.
  - `queried`는 `disk_usage` 인자 기록이다. `copies`는 `open_new` 수다(X-15 `Count` 선례).
  - hook 셋: `on_usage`(첫 `disk_usage` 1회), `on_remove`(첫 `remove` 1회), `before_release`(감싼 Guard의 첫 `release` 진입 1회)다.
- **hook 무장 시점(O-5).** 준비 획득(`acquire`로 사본 생성)이 끝난 뒤에 건다. 그래서 준비 중의 `disk_usage`·`guard`에는 걸리지 않는다.
- **감싼 Guard.** `Guard` 하위 클래스가 `release()` 진입에서 hook을 먼저 돌리고 원래 release를 부른다. 그래서 hook 시점에 `held`가 아직 참이다. 제품 `Guard.release`(`:89-92`)는 들어오자마자 `_release`를 None으로 바꾸므로, 감싼 쪽에 건다.
- **경쟁 hook 안의 획득.** 별도 스레드에서 하고 `join(5)`로 기다린다. 살아 있으면 FAIL이다.
- **사용자 수.** 사용 중 행은 `_artifact_io._BUNDLES[record].users`를 직접 읽는다(white-box, 수명 규칙의 정의 자체다).
- **정리.** 정리 대기를 남기는 행은 stray를 지우고 `release_idle() == 0`을 단언한다. 모든 행은 끝에 `release_idle() == 0`이다.
- **반환값.** `release_low_space()`의 반환값은 단언하지 않는다. 같은 프로세스의 다른 대기 사본(실제 io)이 실제 디스크 상태로 닫힐 수 있기 때문이다. 행이 만든 사본의 상태만 본다.
- **UI 행.** A-20·A-21은 `world.bridge.tick()`으로 구동한다(X-21 `:693-706` 선례). `Space`는 unit 모듈에서 import한다.

## 3. 게이트

- 신규 21행: HEAD 위 후보 tree에서 LF·CRLF PASS다. 수집 ID는 §A의 21개와 같다.
- 관련 모듈 회귀(LF·CRLF): `tests/unit/test_manual_models.py` 전체, `tests/ui/test_manual_model_ui.py` 전체, `tests/integration/test_model_bundle.py`, `tests/unit/test_diarization.py`, `tests/integration/test_diarization_independent.py`, `tests/unit/test_inference.py`
- 정적: tree 안 ruff check·format(변경 4파일), mypy(`src/recoryn/models/_artifact_io.py src/recoryn/ui/models.py`, 저장소 설정).
- 필수 변이 19: §A a.5 정의를 HEAD 후보에 하나씩 적용한다. 신규 21행이 든 두 모듈로 판정한다. **HEAVY 요청**(`heavy-request.md`) 뒤에 돌린다.
- 실행 전 L34를 확인한다. 동시 시험 프로세스는 2개 이하다.

## 4. 선택·관찰

- **O-3.** MLA-10에서 객체 동일성만 뺀 부분 변형은 A-17이 잡지 못한다. 선택 변이 MLA-10b로 기록하고 실행 결과를 보고한다(생존 예상).
- **R2-01 선택.** 판정과 pop을 두 lock 구간으로 나누는 변이는 결정적 행이 없다. 기록만 한다.
- MLA-18·MLA-19는 계약의 선택 변이다.

---

## §A. 계약 cases r2 단위 a(bytes 그대로)

## 단위 a — 대기 사본 해제(G13R1-01·02·03)

### a.1 인자와 동치류(R1-04)

| 인자 | 동치류 |
| --- | --- |
| 상태 | 대기(users 0) / 사용 중(users ≥ 1) |
| evidence | 유효 / 새 세대로 무효(`new_generation()`) |
| 트리거 획득 | 같은 record / 같은 root 다른 확인 / 다른 root |
| 이름 목록 | 같음 / 남의 이름 추가 / 소유 이름 누락 / `listdir` OSError |
| free(해제 판정) | `reserve − 256 MiB` / 1 byte 적음 / 0 / 조회 OSError |
| 볼륨 등급 | 최소값 지배(4 GiB, reserve 1 GiB) / 비율 지배(100 GiB, reserve 10 GiB) |
| 역할 | Whisper / 화자 |
| 구동 | 함수 직접 / tick(`refresh_cleanup`) |
| 경쟁 | 없음 / 조회 중 획득 / 표에서 뺀 뒤 획득 |
| 같은 볼륨 대기 사본 수 | 1 / 2 |

### a.2 부분 가족별 Ω → F → E와 축약 근거

| 부분 가족 | 축 | Ω | F | E | 축약 근거 |
| --- | --- | ---: | ---: | ---: | --- |
| A-S `_sweep` 수명 | 상태 2 × evidence 2 × 트리거 3 | 12 | 10 | 4 | 불가능 2: 무효 evidence 자신의 같은 record 획득은 `_sweep` 전에 거부된다(`_artifact_io.py:801-802`, 상태 2개). 기존 덮음 3: 대기·유효·같은 record(재사용), 사용 중·유효·같은 record(users 2), 대기·유효·같은 root 다른 확인(교체로 닫힘)은 X-15(`test_manual_models.py:1178-1213`)가 본다. 판별 불가 2: 대기·무효·같은 root 다른 확인은 교체 갈래와 무효 갈래가 함께 참이라 MY1을 가르지 못한다. 사용 중·유효·다른 root는 어느 필수 변이에서도 유지된다. 동작 중복 1: 사용 중·무효·같은 root 다른 확인은 A-01·A-02와 같은 항(`users == 0`)으로만 갈린다 |
| A-L 재사용 이름 목록 | 상태 2 × 이름 목록 4 × 역할 2 | 16 | 12 | 5 | 불가능 4: 소유 이름 누락(상태 2 × 역할 2)은 실제 NTFS에서 guard(share-delete 거부)가 막는다. `_exact_listing`의 부분집합 갈래는 child·verify 경로(`_artifact_io.py:610`·`:932`)에서 이미 쓰인다. 역할 무관 5: 판정은 `_exact_listing`과 `users` 확인뿐이고 역할을 보지 않는다(D14 A). 그래서 화자는 대기·추가(A-08)만 두고 대기·같음, 사용 중·같음, 사용 중·추가, 대기·OSError, 사용 중·OSError를 줄인다. 같은 예외 1: 사용 중·OSError(Whisper)는 사용 중·추가(A-07)와 같은 예외 갈래다(`_artifact_io.py:622-623` → 같은 code). 같은 갈래 1: 사용 중·같음(Whisper)은 목록이 같으면 `users`를 보지 않으므로 A-06과 같은 재사용 갈래다(X-15도 users 2 재사용을 본다) |
| A-R1 해제 판정 | 상태 2 × free 4 × 등급 2 | 16 | 16 | 6 | 사용 중 7: ①이 사용 중 사본을 조회하지 않으므로 free·등급과 무관하다. 그래서 가장 해제를 부르는 값(free 0, 최소 등급) 1행(A-14)만 둔다. 같은 갈래 2: 대기·free 0은 같은 등급의 "1 byte 적음"(A-11·A-13)과 같은 갈래다. 등급 무관 1: 대기·OSError는 usage 값이 없어 등급을 쓰지 않는다(A-15 1행) |
| A-R2 같은 볼륨 사본 수 | 사본 수 2(1 / 2) | 2 | 2 | 1 | 사본 1은 A-R1이 덮는다. 사본 2는 최소 등급·낮은 free 1조합(A-16)만 둔다. 사본별 판정은 A-R1과 같은 식이다 |
| A-R3 경쟁 | 순서 3(없음 / 조회 중 획득 / 표에서 뺀 뒤 획득) | 3 | 3 | 2 | 없음은 A-R1이 덮는다. 두 순서는 최소 등급·낮은 free 대기 1사본에서 둔다(A-17·A-18) |
| A-R4 재복제 회귀 | 해제 뒤 같은 확인 재획득 1 | 1 | 1 | 1 | 없음(A-19, C-a7) |
| A-T tick 결선 | 낮은 free / OSError | 2 | 2 | 2 | 없음 |

### a.3 행

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-A-01 | A-S: 사용 중 옛 확인 + 같은 root 다른 확인 획득 | unit | 옛 사본 sealed, PRESENT hash 불변. release 뒤 다음 획득에서 CLOSED·폴더 삭제 | MY8 |
| G13B-A-02 | A-S: 사용 중 + `new_generation()` + 다른 root 확인 획득 | unit | 옛 사본 sealed(무효 갈래만 참) | MY8 |
| G13B-A-03 | A-S: 대기 + `new_generation()` + 다른 root 확인 획득 | unit | 옛 대기 사본 CLOSED, 폴더 없음, `cleanup_pending() == 0` | MY1 |
| G13B-A-04 | A-S 대조: 대기 + 유효 + 다른 root 확인 획득 | unit | 옛 사본 sealed(같은 곳이 아니면 교체가 아님) | MLA-19(선택) |
| G13B-A-05 | A-L: 대기 Whisper 사본에 `stray.tmp` 추가 → 같은 확인 재획득 | unit | 새 사본(`is not` 옛 것), sealed, `whisper_files` 성공, 복제 1(복제 수 io, X-15 `Count` 선례). 옛 사본 `CLEANUP_PENDING`, stray 보존, 옛 소유 이름 삭제. 정리 뒤 `release_idle() == 0` | MLA-1 |
| G13B-A-06 | A-L 대조: 이름 목록 그대로 → 같은 확인 재획득 | unit | 같은 사본(`is`), 복제 0 | MLA-2 |
| G13B-A-07 | A-L: 사용 중 Whisper 사본(holder 1)에 stray 추가 → 같은 확인 재획득 → holder release → 다시 획득 | unit | 첫 재획득은 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`이고 복제 0이다. holder 사본은 sealed이고 users 1이다. release 뒤 획득은 A-05와 같다(새 사본, 옛 사본 `CLEANUP_PENDING`, stray 보존) | MLA-11, MLA-12 |
| G13B-A-08 | A-L: 대기 화자 사본에 stray 추가 → 같은 확인 재획득(`data=` 검증 bytes) | unit | 새 사본, sealed, `diarization_files` 성공, 복제 1. 옛 사본 `CLEANUP_PENDING`, stray 보존 | MLA-1 |
| G13B-A-09 | A-L: 대기 Whisper 사본, 재획득 io의 `listdir`가 옛 사본 폴더에만 OSError | unit | 새 사본, sealed, 복제 1. 옛 사본 CLOSED(남의 파일 없음) | MLA-1 |
| G13B-A-10 | A-R1 최소 등급: 대기, `free = 805306368`(1 GiB − 256 MiB) | unit | 유지(sealed), 조회 경로 `[bundle.directory]` | MLA-3, MLA-7 |
| G13B-A-11 | A-R1 최소 등급: 대기, `free = 805306367` | unit | CLOSED, 폴더 삭제 | MLA-4, MLA-14, MLA-16 |
| G13B-A-12 | A-R1 비율 등급: 대기, `free = 10468982784`(10 GiB − 256 MiB) | unit | 유지 | MLA-3, MLA-7 |
| G13B-A-13 | A-R1 비율 등급: 대기, `free = 10468982783` | unit | CLOSED, 폴더 삭제 | MLA-4, MLA-13, MLA-16 |
| G13B-A-14 | A-R1: 사용 중, `free = 0` → 호출 → release → 호출 | unit | 첫 호출 뒤 유지, release 뒤 호출에서 CLOSED | MLA-5 |
| G13B-A-15 | A-R1: 대기, `disk_usage` OSError → 호출 | unit | 예외 0, CLOSED(D4 A) | MLA-6, MLA-9 |
| G13B-A-16 | A-R2: 같은 Disk를 쓰는 대기 사본 2개(Whisper·화자), 최소 등급 `free = 805306367` → 호출 1회. 첫 사본의 소유 이름 삭제 hook이 free를 충분한 값으로 올린다 | unit | 두 사본 모두 CLOSED(판정 (나), 조회가 닫기보다 먼저) | MLA-15 |
| G13B-A-17 | A-R3 경쟁: 대기, 낮은 free. 첫 `disk_usage` hook이 별도 스레드에서 같은 확인을 획득한다 | unit | 획득은 같은 객체(`is`)를 받고 users 1이다. 호출 뒤 사본은 sealed다. release 뒤 다음 호출에서 CLOSED다 | MLA-10, MLA-18(선택) |
| G13B-A-18 | A-R3 경쟁 역순: 대기, 모든 경로 낮은 free. 옛 사본의 첫 guard release hook이 별도 스레드에서 같은 확인을 획득한다 | unit | 획득은 `RESOURCE_EXHAUSTED/DISK_RESERVE`이고, 옛 사본 객체를 받지 않는다. 옛 사본은 CLOSED다 | MLA-17 |
| G13B-A-19 | A-R4 재복제 회귀: A-11 뒤 같은 확인 재획득(모든 경로 `free = 805306367`) | unit | `RESOURCE_EXHAUSTED/DISK_RESERVE`, 복제 0(C-a7) | —(`_reserve` 회귀, 경계는 X-14) |
| G13B-A-20 | A-T: 대기 사본, 낮은 free → `world.bridge.tick()` 1회 | ui | 사본 CLOSED, `cleanup_status` 빈 문자열, tick 예외 0 | MLA-4, MLA-8 |
| G13B-A-21 | A-T: `disk_usage` OSError → tick 1회 | ui | tick 예외 0, 사본 CLOSED | MLA-6, MLA-9 |

- **층.** unit 19는 `tests/unit/test_manual_models.py`이고, ui 2(A-20·21)는 `tests/ui/test_manual_model_ui.py`다(X-21 `:693-706`처럼 `world.bridge.tick()` 구동, 가짜 vault `:460-472`).
- **함정(계약 §1).** A-02·A-03의 트리거는 다른 root다. A-03에서 무효 evidence 자신으로 획득하면 `_sweep` 전에 거부되어 트리거가 되지 않는다.
- **A-16 hook.** 첫 사본을 닫은 뒤 다시 조회하는 결함이면 둘째 사본이 남는다. 조회를 모두 먼저 하는 정상본은 둘 다 닫는다.
- **A-18 hook 위치.** 시험 io의 `guard()`가 돌려주는 감싼 Guard의 `release` 진입이다. 원래 `release`를 부르기 전에 hook을 돈다. 제품 `Guard.release`(`_artifact_io.py:89-92`)는 들어오자마자 `_release`를 None으로 바꾸므로, hook은 감싼 쪽에만 건다. 이때 `sealed`는 아직 참이다. 표에서 빼지 않고 닫는 결함이면 획득이 닫히는 사본을 돌려받는다.

### a.4 경계값 손 계산(GiB = 2³⁰, MiB = 2²⁰)

| 등급 | total | reserve = max(1 GiB, total × 10 // 100) | 해제 임계 = reserve − 256 MiB | 유지 행 free | 해제 행 free |
| --- | ---: | ---: | ---: | ---: | ---: |
| 최소값 지배 | 4294967296 | 1073741824 | 805306368 | 805306368 | 805306367 |
| 비율 지배 | 107374182400 | 10737418240 | 10468982784 | 10468982784 | 10468982783 |

`work/case_ids.py`가 같은 값을 다시 계산해 이 표와 대조한다.

### a.5 변이(필수 19, 실행 0)

| ID | 결함(span) | 검출 행 |
| --- | --- | --- |
| MY8 | `_sweep` `:738`의 `use.users == 0 and` 제거 | A-01, A-02 |
| MY1 | `_sweep` `:738`을 `use.users == 0 and replaced`로 | A-03 |
| MLA-1 | 재사용 경로의 이름 목록 검사 제거 | A-05, A-08, A-09 |
| MLA-2 | 이름 목록이 같아도 retire | A-06 |
| MLA-3 | 해제 판정을 `free <= 임계`로 | A-10, A-12 |
| MLA-4 | 해제 함수가 아무것도 닫지 않음 | A-11, A-13, A-20 |
| MLA-5 | 해제가 사용 중 사본도 닫음 | A-14 |
| MLA-6 | 조회 OSError 때 유지 | A-15, A-21 |
| MLA-7 | 해제 폭 없음(`free < reserve`) | A-10, A-12 |
| MLA-8 | `refresh_cleanup`에서 해제 함수 호출 제거 | A-20 |
| MLA-9 | 조회 OSError를 밖으로 냄 | A-15, A-21 |
| MLA-10 | ④에서 `users`·객체 동일성을 재확인하지 않고 닫음 | A-17 |
| MLA-11 | 사용 중 불일치 때 검사를 건너뛰고 옛 사본을 공유(HEAD와 같은 결과) | A-07 |
| MLA-12 | 사용 중 불일치 때 거부 대신 새로 복제 | A-07 |
| MLA-13 | 해제 임계에 `RESERVE_MINIMUM`만 씀(공용 함수 대신 식 복제) | A-13 |
| MLA-14 | 해제 임계에 비율만 씀(`max` 없음) | A-11 |
| MLA-15 | 한 번 호출에 사본 하나만 닫음, 또는 닫을 때마다 다시 조회 | A-16 |
| MLA-16 | 조회 경로를 사본 폴더 대신 그 부모(TEMP)로 | A-11, A-13 |
| MLA-17 | 표에서 빼지 않고(또는 닫은 뒤에 빼고) 닫음 | A-18 |

- **선택.** MLA-18(조회를 `_LOCK` 안에서 함 → A-17이 시간 초과로 FAIL), MLA-19(`_sweep`의 `same_place` 제거 → A-04). MY7·MY9는 이미 KILLED(검토 문서 `:234-235`)라 회귀로 둔다.
- **판정 줄 구분.** MLA-3과 MLA-7은 같은 유지 행(A-10·12)이 죽이지만 결함이 다르다. MLA-3은 비교 연산자, MLA-7은 폭이다.

