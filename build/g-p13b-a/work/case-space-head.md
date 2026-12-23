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

