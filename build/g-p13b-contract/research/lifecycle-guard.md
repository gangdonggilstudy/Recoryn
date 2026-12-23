AUDIT — G13R1-01 OPEN / G13R1-02 OPEN / G13R1-03 OPEN / G13R-09(i) OPEN

# G-P13b 재감사: 대기 사본 수명·재사용 목록·`_sweep` 변이·guard identity

- 감사자: rcy-claude-p9가 만든 읽기 전용 재감사 하위 에이전트(A). 이 파일 하나만 썼다.
- 기준: main HEAD `9b7ad0a`. 작업 트리의 `src/`·`tests/`는 HEAD와 같다(`git diff --stat HEAD -- src tests` 출력 0).
- 실행: pytest·제품 코드·probe·변이를 **실행하지 않았다**. Read·Grep·`git diff`·`git log`·`sed`로 읽기만 했다. 네트워크·모델 다운로드는 0이다.
- RECHECK 1 결과의 승계: 검토 RECHECK 1 대상 tree `2d25249b`와 HEAD를 비교했다. 아래 파일은 바이트 단위로 같다(`git diff --stat 2d25249b 9b7ad0a` 0).
  - `models/_artifact_io.py`·`app/inference.py`·`diarization/process.py`
  - `tests/unit/test_manual_models.py`·`tests/integration/test_model_bundle.py`·`tests/unit/test_inference.py`
  - 차이가 있는 파일은 둘이고 둘 다 수명 경로와 무관하다. `ui/models.py`의 +1행(`self.preview.clear()`, :572)과 `tests/ui/test_manual_model_ui.py`의 `prepare_execution` 패치 위치 4행이다.
  - `ui/ai_bridge.py`는 75행이 바뀌었다(5dda553). `3566862..HEAD` diff에 `release_idle`·`refresh_cleanup`·`disk_usage`·`def tick` 변경 줄은 0이다.
  - 따라서 RECHECK 1의 변이 결과(MY8·MY1·MX1 생존, MY7·MY9 KILLED)는 HEAD에 그대로 적용된다. 재실행은 하지 않았다.
- 변이 원문: `build/review-trees/g13b-probe/mutate.py:94-158`(검토자 스크립트)을 읽었다. 원문 문자열은 HEAD 행과 글자 그대로 일치한다(§5).

## 1. `src/recoryn/models/_artifact_io.py`(961행) 행 지도와 현재 동작

| 대상 | 행 | 현재 동작 |
| --- | --- | --- |
| 상수 | 54-60 | `BUNDLE_PREFIX="recoryn-model-bundle-"`(57), `RESERVE_MINIMUM = 1024**3`(59), `RESERVE_FRACTION = 10`(60, 볼륨 전체의 %) |
| `Guard` | 79-92 | release 콜백 하나를 쥔다. `held`는 콜백 유무(85-87)다. `release()`는 한 번만 닫는다(89-92) |
| `ArtifactIo`(OS seam) | 95-148 | `stat`=`path.lstat()`(112-113), `listdir`(118-119), `mkdtemp(parent)`(133-134), **`disk_usage(path)`=`shutil.disk_usage`(136-137)**, `remove`(139-140), `rmdir`(142-143). `guard`(145-148)는 win32가 아니면 `CAPABILITY_UNSUPPORTED/GUARD_UNSUPPORTED`, 맞으면 `_windows_guard` |
| `_windows_guard` | 151-210 | `CreateFileW(GENERIC_READ, FILE_SHARE_READ, OPEN_EXISTING, FILE_FLAG_OPEN_REPARSE_POINT[+BACKUP_SEMANTICS])`(170-173). 실패하면 `INPUT_INVALID/GUARD_FAILED`(174-175) |
| └ handle-이름 identity·reparse·link 대조 | **195-206** | `named = path.lstat()`(**196, `io.stat` seam을 거치지 않는 직접 호출**). `GetFileInformationByHandle`(197-198), index 조합(199). 다음 넷 중 하나면 `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY`(206): volume≠`st_dev & 0xFFFFFFFF`(201), index≠`st_ino`(202), `attributes & 0x400`(reparse, 203), 파일인데 `links != 1`(204). 예외면 handle을 닫는다(207-209) |
| `FrozenModelBundle` | 489-536 | `snapshot`·`directory`·`names`·`_guards`, **`_io`(509: freeze에 쓴 io를 보관)**, `state="SEALED"`(510). `sealed`(512-514)는 `state=="SEALED"`이고 모든 guard가 held일 때 참이며 **파일시스템을 조회하지 않는다**. `close()`(528-536)는 guard 해제 → `_remove_owned` → `CLOSED`, 실패하면 `CLEANUP_PENDING` |
| `_remove_owned` | 539-554 | 소유 이름만 unlink하고 rmdir한다. 남의 파일이 있으면 rmdir이 실패해 False다 |
| `_verify_bundle` | 607-614 | `_exact_listing`(610) → 각 entry `hash_file`(612)과 대조한다. 다르면 `BUNDLE_CHANGED`(614). `hash_file`은 먼저 `local_path`(242) → `io.check` → `check_path`를 거친다 |
| `_exact_listing` | 617-625 | `io.listdir`가 실패하거나(621-623), 이름 집합이 정확히 같지 않으면(624-625) `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`. 사용처는 **610(freeze 직후)·897(child Whisper)·932(child 화자)뿐**이다 |
| `_reserve` | **628-636** | `usage = io.disk_usage(target)`(631). OSError면 `RESOURCE_EXHAUSTED/DISK_UNKNOWN`(632-633). `reserve = max(RESERVE_MINIMUM, usage.total * RESERVE_FRACTION // 100)`(634). `usage.free < needed + reserve`면 `RESOURCE_EXHAUSTED/DISK_RESERVE`(635-636). **호출자는 `freeze`:669 하나**다 |
| `freeze` | 639-707 | evidence 검사(654-655) → Whisper `recheck_whisper`(662-663)/화자 data 대조(664-667) → 취소 확인(668). → `_reserve(parent or tempfile.gettempdir(), 복제 bytes 합)`(669) → `mkdtemp`(670-673). → 복제(677-684) → 원본 root identity·입력 이름 재대조(685-690). → 파일 guard(691-692) → 폴더 guard(693) → `_verify_bundle`(694) → 반환(695). 예외면 guard 해제·소유 이름 삭제 뒤 코드 변환(696-707) |
| 사본 표·record | **710-717** | `_Use`(710-712)는 `bundle`·`evidence`·`users`뿐이다(**마지막 사용 시각 없음**). `_BUNDLES: dict[record_id, _Use]`(715), `_PENDING: list[FrozenModelBundle]`(716, 모듈 전역), `_LOCK = threading.Lock()`(717, 재진입 불가) |
| `_close_now` | 720-726 | `bundle.close()`가 실패하면 **`_LOCK`을 잡고** `_PENDING`에 넣는다(723-725). 따라서 `_LOCK`을 쥔 채 부르면 교착이다 |
| `_sweep(keep)` | **729-741** | `_LOCK` 안에서 호출된다(803-804). `same_place`=(root_identity, kind)가 keep과 같다(733-736). `replaced`=same_place이고 record≠keep.record_id(737). **`if use.users == 0 and (replaced or not use.evidence.valid())`**(738)면 표에서 빼고 stale로 반환한다(739-741) |
| `_recheck_source` | 744-765 | Whisper는 `recheck_whisper`로 **원본만** 다시 본다(749-751). 화자는 data의 (len, sha)를 snapshot과 대조한다(752-765) |
| `_retire(record, use)` | **768-773** | `_LOCK` 안에서 **`if use.users != 0 or _BUNDLES.get(record) is not use: return`**(770). 아니면 표에서 빼고(772) 락 밖에서 `_close_now`(773) |
| `_retry_pending` | 776-781 | `_PENDING`을 비우고 각각 다시 `_close_now`한다 |
| `acquire` | 784-833 | evidence 무효면 `MODEL_CONFIRMATION_REQUIRED`(801-802, **`_sweep`보다 먼저**). `_LOCK` 안에서 `_sweep(evidence)`, 같은 record 조회, 봉인이 풀린 record 제거(803-808). 락 밖 stale 닫기(809-810) → `_retry_pending`(811) |
| └ 재사용 경로 | **812-822** | `_recheck_source`(814). 실패하면 CANCELLED가 아닐 때 `_retire` 후 raise(815-818). `_LOCK` 안에서 `use.bundle.sealed`이고 표의 같은 객체면 `users += 1` 후 반환(819-822). **봉인 사본 폴더 이름 목록 재검사 없음** |
| └ 새 복제 경로 | 823-833 | `freeze`(823)(`_reserve` 포함) → 표에 없으면 등록(users=1). 그 사이 다른 Job이 봉인했으면 새 사본을 닫고 공유본을 반환한다(830-833) |
| `release(bundle)` | **836-845** | 표에 있으면 **`users = max(0, users - 1); return True`**(840-844). 사본은 닫지 않고 공간도 확인하지 않는다. 표에 없을 때만 `_close_now`(845) |
| `release_idle()` | **848-861** | `_LOCK` 안에서 **`if use.users == 0 or not use.bundle.sealed`**(855)인 record를 모두 pop한다(851-857). → `_retry_pending` → 각각 `_close_now` → `cleanup_pending()` 반환 |
| `cleanup_pending` | 864-866 | `len(_PENDING)` |
| `whisper_files`(child) | 882-923 | `local_path`(894) → `_exact_listing(directory, PRESENT 이름 ∪ licenses)`(897) → entry별 `hash_file` 대조(908-910) |
| `diarization_files`(child) | 926-939 | `_exact_listing`(932) → hash가 다르면 `DIARIZATION_MODEL_CHECKSUM/BUNDLE_CHANGED`(936-937) |

- 볼륨 조회 seam은 `ArtifactIo.disk_usage`(136-137) 하나다. src 전체의 `disk_usage`·`GetDiskFreeSpace` 사용처는 136-137과 631뿐이다.
- 시험은 `ArtifactIo` 하위 클래스로 바꿔 끼운다. 그 io는 `FrozenModelBundle._io`(509)에 남으므로, 나중의 공간 검사도 사본별 io로 주입할 수 있다.

## 2. 제품 호출자(`src/` 전체 grep)

| 호출 | 위치 | 동작 |
| --- | --- | --- |
| `acquire` (Whisper) | `app/inference.py:185-198` `LocalSTTProcess._start` | `self.close()`(188) 뒤 `acquire(self.model_evidence, parent=self.bundle_parent, cancel=…)`(196-198) |
| `acquire` (화자) | `diarization/process.py:251-276` `_seal` | `verified_bundle` → `diarization_snapshot` → (root, artifact, terms) 대조(268-275) 뒤 `acquire(evidence, data=files, parent=self.bundle_parent, …)`(276) |
| `release` | `app/inference.py:282-304` `close` | child join 뒤에 호출한다. 살아 있으면 `INFERENCE_ACK_PENDING`(295, 봉인 유지). 그 뒤 `release(bundle)`(300-304) |
| `release` | `diarization/process.py:284-309` `_reap` | child가 남으면 `DIARIZATION_ACK_PENDING`(297·301). 그 뒤 `release(bundle)`(302-309) |
| `freeze` | 제품 호출은 `acquire`:823 하나다. 시험은 직접 호출한다 | — |
| `release_idle` | `ui/ai_bridge.py:1588-1590` `DesktopAI.close` | pool·service·privacy backend 종료 확인 뒤에 호출한다 |
| `release_idle` | `ui/models.py:655-657` `ModelPanel.delete_selected` | 삭제 확인 Yes 뒤 **UI 스레드에서 동기 호출**하고, 그다음 `manager.delete`(658)를 실행한다 |
| `cleanup_pending` | `ui/models.py:770-777` `refresh_cleanup` | 정리 대기 N개를 표시한다 |
| `new_generation()` | 제품 호출 **0**(정의 `models/artifacts.py:316-320`뿐) | MY1 분기는 현재 제품에서 도달하지 않는다 |
| bundle 부모 폴더 | `ui/ai_bridge.py:257` `OwnedSTT.open`, `:275` `OwnedDiarization.open` | 제품은 `bundle_parent`를 넘기지 않는다. 따라서 `_reserve` 대상과 사본 위치는 `tempfile.gettempdir()`(669·134)다 |

### 2.1 `DesktopAI.tick`(`ui/ai_bridge.py:1354-1445`)

- `_name_policy_control()`과 `request_attestation_check()`를 부른다(1355-1356).
- **`refresh = getattr(self.window.model_panel, "refresh_cleanup", None); refresh()`**(1357-1359)는 정리 대기 표시만 한다.
- 이어서 세션 상태를 표시하고, 끝에 `self._live_tick()`(1445)을 부른다.
- **공간 검사와 `release_idle` 호출은 없다.** `_live_tick`(1500-1546)은 `live_stt.isChecked()`(1504)를 보고 다음 provisional Job을 만들 뿐이다.
- 구동 경로: `MainWindow`의 `QTimer`가 **250 ms**마다 돈다(`ui/main.py:207-209`). `_tick`(1440)에서 `_closing_requested`면 반환하고(1442), `self.ai_bridge.tick()`(1447)을 부른 **다음에** `self.recorder.observations()`와 녹음 상태 표시(1448~)가 이어진다.

### 2.2 child의 `BUNDLE_CHANGED`를 부모가 받는 방식

- **Whisper.**
  - child `_worker`는 load 오류의 `error.code`만 큐에 넣는다(`app/inference.py:123`). detail(`BUNDLE_CHANGED`)은 사라진다.
  - 부모 `_call`(241-280)은 load 요청이고 `_LOAD_CODES`(22-31, `MODEL_CHECKSUM_MISMATCH` 포함 :28)에 있는 코드면 `ProviderError(result)`를 던진다(273-278). transcribe 단계 실패는 `INFERENCE_PROCESS_FAILED`다.
  - 이 경로에는 **`_retire`·record 폐기·close가 없다.** Job이 끝나면 `close()` → `release()`이고, 사용자 수만 0으로 줄어 같은 사본이 대기 상태로 남는다.
  - T22 digest 불일치(`load` 231-232)도 `close()` → `release()`라 폐기하지 않는다. 부모가 받는 코드 `MODEL_CHECKSUM_MISMATCH`는 `_exact_listing` 실패와 구별되지 않는다.
- **화자.** child `compute`가 `bundle_models` → `diarization_files`(`backend.py:83-87` → `_artifact_io.py:932`)에서 실패한다. `ProviderError` → `DiarizationResult(error_code=…)`이 된다(`process.py:52-54`). 부모 `diarize`는 결과를 돌려주고 `_reap` → `release`만 한다.
- **기존 시험의 제약.** `tests/unit/test_inference.py:54-90`(G13R-09 a)은 load 단계 `MODEL_CHECKSUM_MISMATCH` 뒤에도 **같은 child가 살아서 재사용됨**을 단언한다(80-86). 부모가 응답 시점에 사본을 닫으면 child가 아직 그 사본을 쓰는 중이다. `_retire`도 `users != 0`이면 거부한다(770).

## 3. 판정

### G13R1-01 · OPEN — 대기 봉인 사본이 여유 공간과 무관하게 남는다

- `release`(836-845)는 사용자 수만 줄이고 사본을 닫지 않는다. 공간도 확인하지 않는다.
- `_reserve`(628-636)의 호출자는 `freeze`:669 하나다. 재사용 경로(812-822)와 `release`는 공간을 보지 않는다.
- 대기 사본이 풀리는 경로는 셋뿐이다.
  - `_sweep`(729-741): 다음 `acquire`(804) 때, 교체됐거나 무효인 사본만
  - `_retire`(768-773): 재검사 실패(817) 때
  - `release_idle`(848-861): `DesktopAI.close`(ai_bridge.py:1588-1590)와 모델 삭제(ui/models.py:655-657)에서만 호출된다
- `DesktopAI.tick`(1354-1445)에는 공간 검사와 `release_idle` 호출이 없다(§2.1).
- 녹음 시작·실시간 전사 끄기(`ai_bridge.py:1199`·`main.py:433`)·절전은 `_artifact_io`를 호출하지 않는다.
- 결론: 검토 R5 (a)의 시나리오가 HEAD에서 그대로 성립한다. 로컬 전사를 한 번 쓴 뒤 STT 없이 장시간 녹음하면 대기 사본이 실행 내내 남는다.

### G13R1-02 · OPEN — 재사용 경로가 사본 폴더 이름 목록을 다시 보지 않는다

- 재사용 경로(812-822)의 검사는 둘뿐이다.
  - `_recheck_source`(814) → `recheck_whisper`(453-486)로 **원본**만 다시 본다.
  - `use.bundle.sealed`(820)는 상태 문자열과 guard 플래그만 본다(512-514).
- `_exact_listing`의 사용처는 610·897·932뿐이고, 재사용 경로에는 없다.
- 대기 사본 폴더에 남의 이름이 생기면 다음과 같이 된다.
  - `_sweep`은 같은 record이고 valid이므로 대상이 아니다.
  - `sealed`는 True이므로 같은 사본이 다시 나간다.
  - child `whisper_files`:897이 매번 `BUNDLE_CHANGED`를 낸다.
  - 부모는 폐기하지 않는다(§2.2).
- 검토 probe_reuse 5(같은 사본 3회, 3회 모두 거부)와 코드가 일치한다.

### G13R1-03 · OPEN — `_sweep`의 사용 중·무효 갈래가 시험되지 않는다(MY8·MY1 생존)

- 두 변이의 원문 `if use.users == 0 and (replaced or not use.evidence.valid()):`는 HEAD 738과 같다.
- 시험 파일과 `_artifact_io.py`가 RECHECK 1 tree와 바이트 동일하므로 생존 결과도 그대로다.
- 생존 이유를 코드로 확인했다.
  - **MY8(사용 중 사본도 닫음).** 기존 시험 중 `_sweep(keep)` 시점에 **사용 중이면서 replaced 또는 무효**인 record가 있는 경우는 0이다.
    - X-15(`tests/unit/test_manual_models.py:1178-1213`)에서 `acquire(other)`(1208) 때 사용 중인 `replacement`는 다른 root라 replaced가 아니고 valid다.
    - `acquire(again)`(1211) 때는 이미 `release(replacement)`(1209) 뒤다.
    - L 가족의 waiter(`test_model_bundle.py:717-718`)는 같은 evidence라 replaced가 아니다.
  - **MY1(무효 evidence의 대기 사본을 남김).** `acquire` 수명 시험 중 `new_generation()`을 부르는 시험은 0이다. T13(`test_manual_models.py:685-696`)은 `freeze`만 부르고, property:161은 registry만 본다.
- 제품 도달성
  - MY1 분기: `new_generation()`의 제품 호출이 0이다(§2). G-P09가 붙이면 도달한다.
  - MY8 분기: owned-heavy lease가 단일 holder라 같은 종류의 Job 둘이 동시에 획득하지 않는다(검토 R4.5). STT와 화자는 kind가 달라 `same_place`가 아니다.
  - 따라서 두 분기 모두 지금은 모듈 보장의 미시험이다.

### G13R-09 (i) · OPEN — MX1(guard의 identity·reparse·link 대조 제거) 생존

- MX1 원문은 HEAD 201-204 네 줄과 같다.
- guard 직전 hook 시험 X-20과 X-22는 bundle 파일의 **identity**를 바꾸지 않는다.
  - X-20(`test_manual_models.py:1312-1331`)은 bytes를 덮어쓴다. `_verify_bundle`의 digest가 잡는다.
  - X-22(1334-1354)는 새 이름을 만든다. `_exact_listing`이 잡는다.
- P 가족 child 단계의 link 종류는 OS 응답 fake `Spy(link=True)`다(`test_model_bundle.py:546-547`, 주석 "a sealed bundle is never relinked: the OS answer"). 봉인 사본을 실제로 다시 연결하는 시험은 0이다.
- T21(`test_manual_models.py:810-829`)은 정상 guard의 쓰기·이름 변경 거부만 본다.
- `_windows_guard`의 이름 쪽 stat은 `path.lstat()` 직접 호출이다(196). 그래서 T17식 `Swap`(745-752, `io.stat` 위조)로는 index·volume 분기를 주입할 수 없다.

## 4. 시험 seam(가족·helper·fixture·새 행 위치)

> 주의: L·R 가족은 `tests/unit/test_manual_models.py`가 아니라 **`tests/integration/test_model_bundle.py`(1129행)**에 있다. unit 파일에는 A·B·K·T와 X-07~X-22의 일부가 있다. L 분모는 `test_declared_integration_denominators`(1126-1129)가 100으로 고정한다. 그래서 새 수명 행은 L에 끼우지 말고 **X-23부터** 두는 편이 분모를 바꾸지 않는다. X-23 이상은 저장소·문서 어디에서도 쓰이지 않는다(grep 0). unit 분모 시험(1357-1359)은 A·B·K만 센다.

### 4.1 `tests/unit/test_manual_models.py`(1359행)

| 항목 | 행 | 용도 |
| --- | --- | --- |
| 모듈 import | 31-40 | `ArtifactIo`·`freeze`·`whisper_files` 등. `acquire`·`release`·`release_idle`은 X 행 안에서 지역 import한다(1181·1249·1266) |
| `write`·`confirm` | 92-96 · 99-100 | 합성 폴더 생성, 명시 Yes 확인 |
| `Factory`·`whisper_native` | 103-116 · 119-134 | 가짜 loader, freeze → provider.load → close |
| `manifest`·`diarization_of`·`diarization_native` | 137-170 · 173-182 · 185-199 | 화자 합성 bundle과 `_seal` 경로 |
| `LinkIo`·`NetworkIo` | 202-206 · 209-211 | OS 응답 fake |
| autouse `_idle_copies_released` | **226-232** | 매 행 뒤 `release_idle()`. 대기 사본 단언은 이 fixture보다 **먼저** 해야 한다 |
| `Watch` | 614-635 | 호출 순서 기록 |
| T17 `Swap` | 745-752 | `io.stat`의 `st_ino` 위조. guard에는 닿지 않는다(196이 `path.lstat()`이므로) |
| `Faulty` | 759-765 | 쓰기 실패 주입 |
| `x(cid)`·`accepted()` | 1034-1035 · 1038-1043 | X 행 parametrize와 "거부되면 단언 실패" |
| **`Disk(free, total)`** | **1148-1153** | 유일한 fake `disk_usage`다. `SimpleNamespace(total, used, free)`를 돌려준다. 속성이 가변이라 행 중간에 `disk.free`를 바꿀 수 있다 |
| X-14 | 1156-1175 | 예비 경계: 100 GiB의 −1 거부·같으면 허용, 4 GiB의 1 GiB 하한 |
| **X-15** | **1178-1213** | 재사용 수명. `Count` io로 복제 수를 세고, 원본 변경 → 대기 사본 폐기, 다른 확인 → 폐기, 마지막 `release_idle()==0`을 본다 |
| X-16 | 1216-1243 | 봉인 사본에 새 이름 → child `BUNDLE_CHANGED` |
| X-17 | 1246-1271 | `Stuck`(remove 실패) → `cleanup_pending()==1` → 재시도 |
| X-19 | 1293-1309 | 위조 digest → loader 0 |
| **X-20·X-22** | **1312-1331 · 1334-1354** | **guard 직전 hook 패턴**: `ArtifactIo.guard`를 override해 `super().guard` 전에 bundle을 바꾼다. 이 저장소의 copy→seal "barrier"는 이 단일 스레드 io hook이다 |

### 4.2 `tests/integration/test_model_bundle.py`(1129행)

| 항목 | 행 | 용도 |
| --- | --- | --- |
| import | 37-50 | `acquire`·`release`·`release_idle`·`freeze`를 모듈에서 import한다 |
| autouse `_idle_copies_released` | 238-242 | 위와 같다 |
| R 가족 | 245-415 | `R_TIMES`(247)는 preview·yes·queued·copy·sealed·native다. `Hook`(255-265)은 첫 쓰기 직후 원본을 바꾸는 hook이고, **원본만** 바꾼다 |
| P 가족 | 420-605 | `Spy`(449-478). `p_path`(491-522)에 **실제 junction(`_winapi.CreateJunction`, 504-509)과 실제 hardlink(`os.link`, 511-513) 생성 선례**가 있다 |
| X-01·X-06 | 609-617 · 620-636 | — |
| **L 가족** | **639-801** | `L_STATES`(641)×`L_EVENTS`(642)×waiter×role. `Child`(647-663)·`Channel`(666-674)·`l_owner`(677-680)·`l_seal`(683-689, Whisper는 `acquire`)·`l_close`(692-696). 수명 단언은 782-794, `release_idle()`은 788·800 |
| L-015 · L-019 | 행 번호 계산(product 순서) | i−1=14 → (QUEUED, delete_model, waiter=True, whisper), i−1=18 → (QUEUED, replace_source, waiter=True, whisper) |
| 분모 | 1126-1129 | R144·P112·L100·D48·I64·J64 고정 |

### 4.3 `tests/ui/test_manual_model_ui.py`(710행)

- `Window`(448-526)는 `window.timer.stop()`(474)으로 tick을 수동화한다. `LocalSTTProcess`·`LocalDiarizationProcess`·`runner.submit`은 기록용 fake로 바꾼다.
- module-scope fixture `world`(528-538).
- `_StuckIo`(628-644)·`pending_bundle`(649-660)는 정리 실패 사본을 만든다.
- X-13(663-690)은 `panel.refresh_cleanup()`을 직접 부른다. **X-21(693-706)은 `world.bridge.tick()`으로 정리 대기 표시와 해제를 본다.** bridge tick 수준의 새 행(G13R1-01 (a))은 X-21 옆에 같은 `world` fixture로 둘 수 있다.

### 4.4 barrier·동시성 helper

- 네 시험 파일에 `threading.Barrier`·`Thread` helper는 없다(grep 0).
- 두 Job의 동시 사용은 `release` 없이 `acquire`를 두 번 불러 순차로 흉내 낸다(X-15 1193-1194, L waiter 717-718).
- 경계 주입은 io 메서드 override다(`Hook.write`, `guard` override).
- `_retire`(770)와 재사용 경로(819-822)는 lock 안에서 users와 표의 객체 동일성을 다시 보는 구조다. 그래서 "검사와 users 증가 사이" 경쟁도 순차 호출로 재현할 수 있다(검토 R4.4).

## 5. 변이 span과 처치 시나리오

| ID | 파일:행 | 원문 → 변이(`mutate.py`) | 현재 결과 |
| --- | --- | --- | --- |
| MY8 | `_artifact_io.py:738` | `if use.users == 0 and (replaced or not use.evidence.valid()):` → `if replaced or not use.evidence.valid():` | 생존 |
| MY1 | `_artifact_io.py:738` | 같은 줄 → `if use.users == 0 and replaced:` | 생존 |
| MY7 | `_artifact_io.py:770` | `if use.users != 0 or _BUNDLES.get(record) is not use:` → `if _BUNDLES.get(record) is not use:` | KILLED 2(L-015·L-019) |
| MY9 | `_artifact_io.py:855` | `if use.users == 0 or not use.bundle.sealed  # unused, or already closed` → `if True  # …` | KILLED 62(L 가족 788-790) |
| MX1 | `_artifact_io.py:201-204` | `info.volume != named.st_dev & 0xFFFFFFFF` / `or index != named.st_ino` / `or info.attributes & 0x400` / `or (not directory and info.links != 1)` → `False` | 생존 |

### 5.1 MY8 처치 행(제안 X-23, unit, `test_manual_models.py` X-15 뒤)

- 갈래 A(replaced, 사용 중)
  1. `folder` 하나, `registry = ConfirmationRegistry()`, `old = confirm(registry, whisper_snapshot(folder))`
  2. `in_use = acquire(old, parent=tmp_path)`: Job 1이 사용 중이다(users 1).
  3. `newer = confirm(ConfirmationRegistry(), whisper_snapshot(folder))`: 같은 root·kind, 다른 record. X-15 1210의 기법이다. `old`는 valid로 남아 **replaced 갈래만** 본다.
  4. `second = acquire(newer, parent=tmp_path)`
  5. 관측: `second is not in_use`, **`in_use.sealed is True`**, `in_use.directory`의 PRESENT entry hash가 snapshot과 같다.
  6. `release(in_use)`, `release(second)`, `third = acquire(newer, …)`
  7. 관측: `third is second`, `in_use.state == "CLOSED"`, `not in_use.directory.exists()`. 사용이 끝난 뒤에야 폐기된다.
- 갈래 B(무효, 사용 중): `in_use = acquire(old)` → `registry.new_generation()` → `other = confirm(registry, whisper_snapshot(folder_B))` → `acquire(other)` → **`in_use.sealed is True`**. 다른 root라 replaced가 아니므로 `not valid()` 갈래만 본다.
- MY8 아래에서는 4단계(갈래 B는 `acquire(other)`) 직후 `in_use`가 닫혀 `sealed`가 False가 된다. 단언이 실패하므로 KILLED다.

### 5.2 MY1 처치 행(제안 X-24, unit)

1. `old = confirm(registry, whisper_snapshot(folder_A))`, `idle = acquire(old, parent=tmp_path)`, `release(idle)`. 대기 상태로 봉인돼 있다.
2. `registry.new_generation()`, `assert not old.valid()`. G-P09의 restore·import를 흉내 낸다.
3. `fresh = confirm(registry, whisper_snapshot(folder_B))` — **반드시 다른 root**다.
4. `release(acquire(fresh, parent=tmp_path))`
5. 관측(autouse `release_idle` 전에): `idle.state == "CLOSED"`, `not idle.directory.exists()`, `cleanup_pending() == 0`
- 함정이 둘 있다.
  - 3단계에 같은 `folder_A`를 쓰면 `replaced`가 참이 되어 MY1 아래에서도 닫힌다. 그러면 MY1이 생존한다.
  - `acquire(old)`를 트리거로 쓰면 801-802가 `_sweep` 전에 `MODEL_CONFIRMATION_REQUIRED`로 거부한다. 트리거가 되지 않는다.
- 검토 권고 문구 "`new_generation()` 뒤 다른 확인 획득"의 "다른"은 **다른 root(또는 kind)**여야 한다.

### 5.3 MY7·MY9(이미 KILLED, 참고)

- MY7(770)
  - 순서: L-015·L-019에서 waiter가 같은 evidence로 획득한다(users 1, 717-718). 원본이 삭제되거나 교체된다(729-732). owner `l_seal`(754) → `acquire` → `_recheck_source` 실패 → `_retire`(817).
  - 원본 코드는 users≠0이라 그대로 둔다. MY7은 사용 중 사본을 닫아 `other_bundle.sealed`(794)가 실패한다.
  - 화자 대응 행(L-016·L-020)은 `_seal`이 `verified_bundle`·digest 대조(process.py:262-275)에서 `acquire` 전에 거부하므로 `_retire`에 닿지 않는다. 그래서 검출이 Whisper 2 node로 얇다.
  - 화자 재사용 경로 `_recheck_source`의 실패 분기(752-765)는 `_seal`의 사전 대조와 같은 조건이다. 제품 경로로는 사실상 도달하지 않는다.
- MY9(855): L 가족 788 `release_idle()` 뒤 `bundle.sealed is in_use`(790)가 사용 중 사본의 생존을 단언한다.

### 5.4 MX1 처치 행(제안 X-25, unit, Windows 실 OS, 새 seam 없음)

- 갈래 1(hardlink → `links != 1` 분기), 최소안
  ```python
  class Alias(ArtifactIo):
      done = False
      def guard(self, path, *, directory):
          if not self.done and not directory:
              self.done = True
              os.link(path, outside / (path.name + ".alias"))  # bundle 폴더 밖: 이름 목록은 그대로
          return super().guard(path, directory=directory)
  ```
  - `outside = tmp_path / "outside"`, `bundles = tmp_path / "bundles"`로 둔다. `freeze(evidence, parent=bundles, io=Alias())`
  - 기대: `ProviderError`, `code == "MODEL_CHECKSUM_MISMATCH"`, **`detail == "GUARD_IDENTITY"`**, `list(bundles.iterdir()) == []`, 원본 bytes 무손상. alias는 시험 소유로 남는다.
  - MX1 아래에서는 guard가 통과한다. 다음 순서로 거부되고, 코드·detail이 달라 KILLED다.
    1. 폴더 guard(693)
    2. `_verify_bundle` → `_exact_listing` 통과(이름 동일)
    3. `hash_file` → `local_path`(242) → `io.check` → `check_path`의 `st_nlink != 1`(`storage/_safe.py:128`)
    4. 결과 `CAPABILITY_UNSUPPORTED/PATH_LINK`(`_artifact_io.py:228-229`)
  - 선례: hardlink 생성은 P 가족 511-513, guard hook은 X-20·X-22다.
- 갈래 2(junction → 폴더 `attributes & 0x400` 분기), 선택
  - 첫 파일 guard hook에서 `os.replace(directory, target)`, `_winapi.CreateJunction(str(target), str(directory))`를 한다. 이 시점에는 열린 handle이 없어 이름 변경이 된다.
  - 원본 코드: 파일 guard는 중간 component를 따라가 통과하고, 폴더 guard(693)가 `GUARD_IDENTITY`를 낸다. MX1 아래에서는 `check_path`의 reparse 거부(`_safe.py:126-127`)로 `PATH_LINK`가 된다.
  - 정리 주의: 실패 경로의 `_remove_owned`는 junction을 통해 target의 소유 이름을 지우고 junction만 rmdir한다. 시험은 남은 `target` 폴더를 직접 치운다(검토 §6의 "`_remove_owned`는 삭제 전 `check_path`를 하지 않는다"와 같은 성질).
- index·volume 분기(201-202)는 이 두 갈래로 따로 죽지 않는다.
  - 하위 변이까지 잡으려면 seam이 필요하다. 196의 `path.lstat()`를 `io.stat(path)`로 바꾸면 제품 동작은 같다(`ArtifactIo.stat`=`path.lstat()`, 112-113). 그러면 T17식 `Swap`으로 `st_ino`를 위조할 수 있다.
  - 실제 NTFS에서는 share-read handle이 이름 변경을 막는다. 그래서 이 분기의 현실 트리거는 junction 조상 재지정 경쟁이나 ReFS·128비트 `st_ino`(검토 §6)뿐이다. 이는 계약 결정 사항이다.
- F6(`docs/testing/g13-manual-model-cases.md:675`)는 "Win32 handle 정보만 다르게 주입하려면 guard에 새 seam이 필요하다"고 적는다. 정의된 MX1(네 분기 동시 제거)은 갈래 1만으로 seam 없이 죽는다.

### 5.5 G13R1-02·G13R1-01 수정 후 회귀 행 초안

- G13R1-02(제안 X-26, unit)
  1. `b1 = acquire(e)` → `release(b1)` → `(b1.directory / "stray.tmp").write_bytes(b"x")`
  2. `b2 = acquire(e)`
  3. 기대: `b2 is not b1`, `b2.sealed`, `whisper_files(b2.description())` 성공(handle은 닫는다). `b1.state == "CLEANUP_PENDING"`, `cleanup_pending() == 1`, stray 보존, b1의 소유 이름은 모두 삭제됐다.
  4. 정리: `release(b2)`, stray 삭제, `release_idle() == 0`
  - 현재 코드에서는 `b2 is b1`이 되어 실패한다.
  - `_PENDING`은 모듈 전역이다(716). 정리를 빼면 같은 프로세스의 X-13·X-17·X-21이 단언하는 정확한 개수(`== 1`, `== 0`)가 깨진다.
  - 대안 기대값(이번 Job은 `BUNDLE_CHANGED`로 거부하고 폐기만 한다)은 계약에서 정한다.
- G13R1-01(제안 X-27 unit + X-28 ui)
  1. `disk = Disk(size + reserve, 100 GiB)`로 복제가 가능하게 한다(X-14 경계).
  2. `b = acquire(e, parent=bundles, io=disk)`, `release(b)`
  3. `disk.free = reserve` → 검사 → `b.sealed`(경계에서는 유지)
  4. `disk.free = reserve - 1` → 검사 → `b.state == "CLOSED"`, 폴더 없음
  5. 사용 중 변형: release 전에 `disk.free = 0` → 검사 → `b.sealed`(사용 중은 절대 닫지 않는다) → release → 검사 → CLOSED
  6. 조회 실패 변형: `disk_usage`가 OSError → 계약이 정한 쪽(해제 권장, `_reserve`의 DISK_UNKNOWN 거부와 일관)
  7. 마지막 `acquire(e, io=disk)` → `RESOURCE_EXHAUSTED/DISK_RESERVE`(재복제 thrash 없음)
  - ui 행은 X-21(693-706)처럼 `world.bridge.tick()`을 검사 트리거로 쓴다.

## 6. G13R1-01 설계 선택지

녹음 경로 확인 결과는 다음과 같다.

- `_artifact_io`를 참조하는 src 파일은 6개다(grep `-l`): `app/inference.py`·`diarization/backend.py`·`diarization/process.py`·`transcription/adapters.py`·`ui/ai_bridge.py`·`ui/models.py`.
- `app/recording.py`·`app/desktop.py`·`capture/*`의 참조는 0이다. `desktop.py:185`의 "acquire"는 녹음 gate 주석이다.
- 어느 선택지든 녹음 코드를 고치지 않는다.

| 선택지 | 사실 근거 | 장점 | 단점 |
| --- | --- | --- | --- |
| **(a) bridge tick 공간 검사** | tick은 250 ms마다 돈다(`main.py:209`). 이미 매 tick `model_panel.refresh_cleanup()`을 부른다(`ai_bridge.py:1357-1359` → `ui/models.py:770-777`). 사본은 자기 io를 갖는다(`_artifact_io.py:509`) | R5 시나리오(STT 없이 장시간 녹음)를 직접 닫는다. 녹음 시작·실시간 여부와 무관하게 공간만 본다. 임계 `free < reserve`(=`_reserve(dir, 0, io)`)이면 해제 뒤 새 복제가 `free ≥ size+reserve`를 요구하므로 해제와 재복제가 되풀이되지 않는다. 검사와 해제를 `_artifact_io`의 새 함수로 두고 `refresh_cleanup` 안에서 부르면 **`ai_bridge.py`(G11b와 공유)를 고치지 않아도 된다** | UI 스레드다. 매 tick마다 사본별 `GetDiskFreeSpaceExW` 1회가 들고, 해제 시 수 GB unlink가 UI 스레드에서 동기 실행된다. 같은 UI 스레드 선례는 `delete_selected`:655-657이고, 시간은 미측정이다. `_tick`에서 `ai_bridge.tick()`(1447)이 녹음 상태 표시(1448~)보다 먼저라, 예외가 나면 그 회차 표시를 건너뛴다. 따라서 새 검사는 예외를 내지 않아야 한다. 간격 조절(n초 1회) 여부도 정해야 한다. `disk_usage`는 lock 밖에서 하고 해제는 `_retire`(770의 재확인)를 써야 한다 |
| (b) 실시간 전사 꺼짐 시 해제 | `live_stt`는 `QCheckBox`다(`main.py:383-385`). 끄는 곳은 `cancel`(`ai_bridge.py:1199`)·절전(`main.py:433`)·사용자이고, bridge에 `toggled` 연결은 없다 | 폴링이 없고 결정적이다. 대기 사본의 주 수혜자인 실시간 Job이 끝나는 시점과 맞는다 | 일반 STT·화자로 생긴 사본은 해제하지 않는다. R5 예시가 바로 이 경우다. 실시간 전사가 **켜진 채** 디스크가 차는 경우(녹음과 사본이 함께 있는 가장 흔한 때)는 막지 못한다. 시그널 연결 위치(`main.py` 또는 `ai_bridge.py`)를 새로 정해야 한다 |
| (c) 일정 시간 미사용 해제 | `_Use`(710-712)에 마지막 사용 시각이 없다. 시계 seam과 주기 구동자(결국 tick)가 필요하다. 실시간 Job 간격은 청크 96,000 frame(`recording.py:66`, 48 kHz 기준 약 2초) 이상이다 | 공간과 무관하게 점유 시간과 crash 고아 노출을 제한한다 | 빠르게 차는 디스크에 반응하지 않는다. 여유가 많아도 해제해 재복제 비용이 다시 생긴다. (a)와 같은 tick 결선에 상태 필드와 시계 seam이 더 든다 |
| (d) `acquire`/`release` 시점 검사 | `release`(836-845)는 child ACK 뒤 worker 쪽에서 호출된다(`inference.py:300-304`, `process.py:302-309`). 재사용 경로(812-822)는 현재 공간을 보지 않는다 | `_artifact_io.py` 한 파일로 끝난다. UI 스레드를 쓰지 않는다. `Disk` fake로 바로 시험할 수 있다. 사용 종료 순간의 부족은 즉시 푼다 | 마지막 Job 뒤 Job이 없는 동안(R5 시나리오)은 다시 보지 않으므로 G13R1-01을 혼자 닫지 못한다. `release`에서 닫을 때는 `_LOCK` 밖에서 닫아야 한다(`_close_now`가 `_LOCK`을 잡는다, 723) |

- 판단 근거 요약: G13R1-01을 혼자 닫는 것은 (a)뿐이다. (d)는 값싼 보완이다(사용 종료 순간). (b)·(c)는 공간 조건을 직접 보지 않는다.
- 공통 주의
  - 사용 중 사본은 어느 선택지에서도 닫지 않는다. `_retire`의 users 재확인(770)을 재사용한다.
  - `release_idle()`은 모든 대기 사본을 닫는다. 볼륨이 부족한 사본만 닫으려면 새 함수가 필요하다.
  - `_reserve`는 라이브러리(녹음) 볼륨을 보지 않는다. 복제 대상 볼륨만 본다. 제품 대상은 TEMP다(§2). TEMP와 라이브러리가 다른 볼륨일 때도 같은 예비를 둘지 정해야 한다.

## 7. 계약 작성자가 알아야 할 사실

1. L·R 가족은 integration 파일에 있다. L 분모가 100으로 고정돼 있으므로(1128) 새 행은 X-23부터 둔다.
2. MY1을 죽이는 행의 트리거 확인은 **다른 root**여야 한다. 같은 폴더면 `replaced`로 닫혀 MY1이 생존한다. 무효 evidence 자신의 `acquire`는 `_sweep` 전에 거부된다(801-802).
3. child는 load 오류의 code만 보낸다(`inference.py:123`). 부모에게 `BUNDLE_CHANGED`·`BUNDLE_DESCRIPTION`·T22 digest 불일치는 모두 같은 `MODEL_CHECKSUM_MISMATCH`다.
   - `test_inference.py:80-86`은 그 오류 뒤 같은 child의 재사용을 단언한다.
   - 따라서 "child 응답 때 폐기"는 사용 중 사본 닫기 금지(770)와 부딪힌다. 재사용 직전 `_exact_listing`이 `_artifact_io.py` 한 파일 안의 해법이다.
4. MX1은 새 seam 없이 실제 hardlink 한 행으로 죽는다(`GUARD_IDENTITY` 대 `PATH_LINK`). seam이 필요한 것은 index·volume 하위 분기뿐이다. 이유는 196이 `path.lstat()` 직접 호출이기 때문이다.
5. tick은 이미 매 250 ms `refresh_cleanup()`을 부른다. (a)는 `ai_bridge.py`를 건드리지 않고 `_artifact_io.py`와 `ui/models.py`만으로 결선할 수 있다. `ai_bridge.tick()`은 녹음 상태 표시보다 먼저 실행되므로 새 검사는 절대 예외를 내지 않아야 한다.
6. `_LOCK`은 재진입이 불가하고 `_close_now`가 다시 잡는다(723). 새 해제 경로는 "lock 안에서 pop, lock 밖에서 close" 패턴(`_retire`·`release_idle`)을 따라야 한다. 공간 조회도 lock 밖에서 한다.
7. `_PENDING`은 모듈 전역이다. 남의 파일을 남기는 새 행은 끝에 정리해 `release_idle()==0`을 맞춰야 한다. 그러지 않으면 다른 X 행의 정확한 개수 단언이 깨진다.
8. `new_generation()`의 제품 호출은 0이다. MY1 분기는 G-P09 전까지 제품에서 도달하지 않고, MY8 분기는 단일 lease holder라 도달하지 않는다. 둘 다 "모듈 보장 시험"으로 분류된다.
