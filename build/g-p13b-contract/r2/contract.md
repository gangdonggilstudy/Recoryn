# G-P13b 수동 로컬 모델 후속(S3) — 계약 초안 r2

상태: **초안(DRAFT)**. 제품·시험 코드 변경은 0이다.

- **작성:** rcy-claude-p9(w5:p9). r1은 root 배정 r39, r2는 root 대기 입력(GS-P03b 다음)이다. 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- **입력:** r1(`../contract.md`·`../cases.md`), 비작성자 검토 `../review-root-r1/report.md`(CHANGES_REQUESTED S2 2 / S3 11), root 판정 `../decisions-r1.json`. 항목별 대응은 [response.md](response.md)에 있다.
- **경우의 수:** [cases.md](cases.md)에 있다. ID·층 산술은 `work/case_ids.py`가 cases 표에서 센다(R1-13).
- **기준:** main `e76cf56`(R1-10). r1 기준 `9b7ad0a`와 비교하면 두 commit이 `ui/privacy.py`의 `select_session`·`_scope_changed`와 `schema.py`를 바꿨다. 수명 제품 파일(`_artifact_io.py`·`app/inference.py`·`diarization/*`)은 RECHECK 1 tree와 bytes가 같다. 그래서 MY8·MY1·MX1 생존 결과를 그대로 쓴다(검토 §0).
- **실행 금지:** 실제 모델 다운로드·실음성·유료 호출. 이 초안은 시험 실행 0이다.

## 0. 근거와 범위

| 출처 | 요구 |
| --- | --- |
| `docs/collaboration/assignments.md:534` G13b 행(PLANNED) | G13R1-01~04, G13R-09 (e)(f)(g)(i). 행에 있는 crash 뒤 TEMP 고아 정리는 G-P14로 간다(판정 R1-12 (마): root가 U2 문서 commit에서 행을 고친다) |
| root 배정 r39, `build/d06-onboarding/next-wave-survey.md:170` | 제외: G13R-08(G-P09 인계), crash 뒤 TEMP 고아 정리(G-P14) |
| `docs/reviews/g13-manual-model-review.md:153-163`, `:225-237`, `:245-251`, `:300-361` | G13R-09 (e)(f)(g)(i), MY8·MY1·MX1 생존, R3·R5 (a)·R6 G13R1-01~04 |
| `../decisions-r1.json` | D1~D11 권고 채택(D7은 R1-01 위치 조건), D12 B, R1-01~R1-13 처리 |

**범위 밖.**
- G13R-08: `new_generation()` 제품 호출, 실제 Library 식별자, `release_idle` 결선. G-P09 인계다.
- crash 뒤 TEMP 고아 사본 자동 정리: G-P14다.
- 검토 문서 본문(`docs/reviews/g13-manual-model-review.md`): 동결이다. 정정은 단위 d의 사례 문서 새 절에 쓴다.
- 정리 대기(`CLEANUP_PENDING`) 사본의 tick 재시도: 이번 범위가 아니다(기존 `_retry_pending`은 획득·`release_idle` 때 돈다).

## 1. 재감사(main `e76cf56`, 모두 OPEN)

r1 §1 표의 8항목 판정과 file:line은 검토가 e76cf56에서 다시 맞다고 확인했다(검토 §2). 아래는 r1 문장을 유지하고, r2에서 새로 인용하는 사실만 더한다.

| 항목 | 판정 | 현재 사실(file:line) |
| --- | --- | --- |
| **G13R1-01** 대기 사본이 공간과 무관하게 남음 | OPEN | `release`(`models/_artifact_io.py:836-845`)는 `users`만 줄인다. 대기 사본을 닫는 경로는 `_sweep`(`:729-741`)·`_retire`(`:768-773`)·`release_idle`(`:848-860`)뿐이다. `DesktopAI.tick`(`ui/ai_bridge.py:1354-1445`)에는 공간 검사가 없고, 매 tick `model_panel.refresh_cleanup()`(`:1357-1359` → `ui/models.py:770-777`)을 부른다. 예비량 식은 `_reserve`(`_artifact_io.py:628-636`) 안에만 있다 |
| **G13R1-02** 재사용 때 사본 이름 목록을 안 봄 | OPEN | 재사용 경로 `:812-822`는 `_recheck_source`와 `sealed` 플래그만 본다. `_retire`는 `users != 0`이면 아무것도 하지 않는다(`:768-771`). 그래서 다른 Job이 쓰는 중에 이름 목록 검사를 넣으면 `freeze` 뒤 `:824-833`이 새 사본을 닫고 옛 사본을 공유로 돌려준다(검토 R1-03). 획득 쪽 이름 목록 거부 code는 `_exact_listing`의 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`(`:617-625`)다. 화자 child도 이름 목록에서는 같은 code를 쓴다(`_artifact_io.py:932`, 시험 `tests/unit/test_manual_models.py:1239-1240`). 화자 hash 불일치만 `DIARIZATION_MODEL_CHECKSUM`(`_artifact_io.py:937`)이다 |
| **G13R1-03** MY8·MY1 생존 | OPEN | `_sweep` 판정 줄 `:738`. X-15(`tests/unit/test_manual_models.py:1178-1213`)에는 "사용 중이면서 교체·무효"인 record가 없다 |
| **G13R-09 (e)** 실제 모달 Esc·세션 변경 | OPEN | `tests/ui/test_manual_model_ui.py:131-137`이 `QMessageBox.question`을 fake로 바꾼다. `:276`의 세 답이 모두 `Key_Return`이다. 세션 변경은 `processEvents()`(`:272-273`)뿐이다. 확인 모달 호출은 `ui/models.py:731-737`(`a11y.confirm`)이고, 기록 뒤 버튼 끄기는 `:752`다. 세션 선택 처리기는 `ui/main.py:772`(`_session_selected`)다 |
| **G13R-09 (f)** T27 공개 경로 | OPEN | T27(`tests/unit/test_manual_models.py:968-985`)은 순수 함수 `local_result_key`(`ui/ai_bridge.py:281-285`)와 registry만 본다. 순수 함수 밖 호출부는 `_transcribe`(`ui/ai_bridge.py:743-909`) 안의 `:834`(`digest = snapshot.artifact_digest`)와 `:858`(`key = local_result_key(digest, device)`)이다. 이 함수는 일괄 전사와 live(`provisional=True`)가 함께 쓴다. base 선택과 checkpoint는 `app/ai.py:381`(scope)·`:388-400`(`seen`)이다 |
| **G13R-09 (g)** 화자 응답 digest 결속 | OPEN | 응답은 config 값을 되돌린다(`diarization/backend.py:201-206`). `diarization_files`(`_artifact_io.py:926-939`)는 `_description_entries`(`:869-879`)가 계산한 digest를 버린다(`:929`). 부모 `diarize()`(`diarization/process.py:167-249`)는 `_decode`(`:64-98`)를 `:225-231`에서 부른다. `_decode`는 다섯 예외 종류(`ProviderError`·`ValidationError`·`TypeError`·`ValueError`·`KeyError`)를 `:97-98`에서 `DIARIZATION_RESULT_INVALID`로 바꾸고, config 결속은 `complete`일 때만 본다(`:82-95`). `diarize()`의 `except ProviderError`(`:240-241`)는 code를 보존하고, child 정리는 `finally`(`:244-249`)다 |
| **G13R-09 (i)** MX1 생존 | OPEN | guard 대조 `_artifact_io.py:196`·`:200-206`. X-20은 bytes만, X-22는 새 이름만 바꾼다 |
| **G13R1-04** 문서 정정 | OPEN | 사례 문서 `docs/testing/g13-manual-model-cases.md:506`·`:679`에 정정 절이 없다. 코드 주석 `models/artifacts.py:37-39`도 같다 |

**재감사 사실(r1에서 유지).**
- **사본의 볼륨.** 제품은 `bundle_parent`를 넘기지 않는다. 그래서 복제와 `_reserve`가 보는 곳은 TEMP 볼륨이다(`_artifact_io.py:669`).
- **lock.** `_LOCK`(`:717`)은 재진입이 안 되고, `_close_now`가 lock을 다시 잡는다(`:720-726`). 새 해제 경로는 lock 안에서 표에서 빼고, lock 밖에서 닫는다.
- **`_PENDING`은 모듈 전역이다**(`:716`). 정리 대기를 남기는 시험 행은 끝에 정리한다.
- **MY1 함정.** 트리거 획득은 다른 root여야 한다. 무효 evidence 자신의 `acquire`는 `_sweep` 전에 거부된다(`:801-802`).
- **child 응답 때 폐기하는 대안은 쓰지 않는다.** 근거는 r1 §1 그대로다(`app/inference.py:272-277`, `tests/unit/test_inference.py:80-86`).
- **(e) helper 함정.** `Modals`(`tests/ui/test_basis_a11y_ui.py:118-172`)는 생성 시점의 `QMessageBox.question`을 잡는다(`:127`). 그래서 E 행은 새 모듈에 둔다.
- **(f) 전제.** "재전송 0"은 직전 live draft가 `stream_complete: True`일 때만 성립한다(`app/ai.py:388-397`).

## 2. 불변식

- **I1 사용 중 사본 불가침.** 어떤 해제 경로도 `users > 0`인 사본을 닫지 않는다. 재확인은 lock 안에서 `users == 0`과 객체 동일성(`_BUNDLES.get(record) is use`)으로 한다(`_retire` `:770`과 같은 식).
- **I2 원본·남의 파일 보존.** 사본 정리는 소유 이름만 지운다. 사용자 원본 모델 폴더와 남의 파일은 지우지 않는다.
- **I3 녹음 경로 무변경.** `app/recording.py`·`app/desktop.py`·`capture/*`는 바꾸지 않는다.
- **I4 tick 무예외.** tick에서 부르는 새 검사는 예외를 밖으로 내지 않는다.
  - HEAD `e76cf56`에서는 `ai_bridge.tick()`(`ui/main.py:1447`)이 녹음 관찰·표시(`:1448-`)보다 먼저 돈다. 그래서 예외가 나가면 같은 tick의 녹음 표시를 건너뛴다.
  - X1-TICK-FIX가 공개되면 이 순서가 바뀐다. 그래도 I4는 순서와 무관하게 유지한다(R1-10).
- **I5 다른 bytes 실행 0.** 응답 결속과 이름 목록 검사는 확인된 bytes가 아닌 입력을 실행하지 않게 한다. 실패는 안전 측(실행 거부)이다.
- **I6 무네트워크·무비밀.** 실제 모델 다운로드·네트워크·유료 호출은 0이다. 새 MainWindow fixture는 모두 가짜 CredentialVault를 쓴다(R1-11, §3.3).

## 3. 단위 분할(한 실패 계약씩)

| 단위 | 유형(`push-units.md:9-14`) | 실패 계약 | 항목 |
| --- | --- | --- | --- |
| **G-P13b-a** | 기능·오류 수정 | 대기 봉인 사본의 해제 조건(공간 부족·이름 목록 변경·교체·무효). 사용 중 사본은 닫지 않는다 | G13R1-01, G13R1-02, G13R1-03 |
| **G-P13b-b** | 기능·오류 수정 | 화자 응답이 child가 연 bundle의 digest를 싣고, 부모가 확인 evidence와 대조한다 | G13R-09 (g) |
| **G-P13b-c** | 시험 보강(시험만). 부분 단위 **c-e·c-f·c-i**로 따로 공개할 수 있다(판정 R1-09 (바)) | c-e 실제 모달, c-f T27 공개 경로, c-i guard identity. 제품 변경은 0이다 | G13R-09 (e)(f)(i) |
| **G-P13b-d** | 정책·설계(문서 정정, 판정 D12 B) | 사례 문서의 FIX1 문구 정정 | G13R1-04 |

### 3.1 G-P13b-a 대기 사본 해제 조건

- **파일(5).**
  - `src/recoryn/models/_artifact_io.py`
    - 공용 예비량 함수(이름은 구현 계약, 예 `_reserve_bytes(total)`). `_reserve`와 새 해제 함수가 함께 쓴다.
    - 새 해제 함수(이름은 구현 계약, 예 `release_low_space()`)
    - 재사용 경로의 이름 목록 검사
  - `src/recoryn/ui/models.py`: `refresh_cleanup`(`:770-777`)에서 새 해제 함수를 부른다
  - `tests/unit/test_manual_models.py`: 새 행. 모듈 수준 helper `by_hand`(`:62`)·`Disk`(`:1148-1153`)·`manifest`(`:136-143`)를 쓴다. 경로 선택형 Disk(기존 `Disk`는 경로를 보지 않음)와 복제 수 io(X-15의 지역 클래스 `Count` `:1183-1188` 선례)는 새로 만든다
  - `tests/ui/test_manual_model_ui.py`: tick 결선 행(기존 X `world` fixture, 가짜 vault `:460-472`)
  - `docs/testing/g13-manual-model-cases.md`: 새 절 `§G-P13b-a`
- **`ui/ai_bridge.py`는 바꾸지 않는다.** tick이 이미 `refresh_cleanup`을 부르기 때문이다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-a1 | **공간 부족 해제(G13R1-01, D1 A).** 새 해제 함수는 다음 순서로 돈다. ① lock 안에서 대기 봉인 사본(`users == 0`이고 `sealed`) 목록을 뜬다. ② lock 밖에서 각 사본 **폴더 경로**(`bundle.directory`, D2 A)의 `disk_usage`를 그 사본의 io(`_artifact_io.py:509`)로 조회한다. 모든 조회는 어떤 닫기보다 먼저 한다. ③ `free < reserve − 256 MiB`인 사본을 모두 고른다(판정 (다)). `reserve`는 공용 예비량 함수의 값이다(판정 R1-04). ④ lock 안에서 고른 사본마다 `users == 0`과 객체 동일성을 다시 확인하고 표에서 뺀다. ⑤ lock 밖에서 닫는다 | `free == reserve − 256 MiB`이면 유지하고, 1 byte 적으면 CLOSED·폴더 삭제다. 볼륨 등급 두 가지(최소값 지배 4 GiB, 비율 지배 100 GiB) 모두에서 같은 식이다. 사용 중 사본은 공간이 0이어도 유지하고, release 뒤 다음 호출에서 닫는다. 같은 볼륨에서 낮은 대기 사본은 한 번의 호출로 모두 닫는다(판정 (나)) |
| C-a2 | **조회 실패(D4 A).** `disk_usage`가 OSError이면 그 대기 사본을 닫는다(`_reserve`의 `DISK_UNKNOWN` 거부와 같은 방향) | 예외가 밖으로 나가지 않는다(I4). 사본은 CLOSED다 |
| C-a3 | **경쟁(R1-02).** 조회(②)와 닫기(⑤)는 `_LOCK` 밖이다. ④의 재확인이 동시 획득을 막는다. 표에서 뺀 뒤(④)의 획득은 그 사본을 받지 못한다 | ② 중의 동시 획득: 사본은 sealed이고 같은 객체이며 users는 1이다. release 뒤 다음 호출에서 CLOSED다. ④ 뒤의 동시 획득: 새 복제 또는 `RESOURCE_EXHAUSTED/DISK_RESERVE`이고, 닫히는 사본은 돌려받지 않는다 |
| C-a4 | **재사용 직전 이름 목록 검사(G13R1-02).** 재사용 경로가 원본 재검사 뒤 `_exact_listing(bundle.directory, 소유 이름, 획득의 io)`(`listdir` 1회)를 한다. `listdir` OSError도 불일치다(`:621-623`). 불일치 때는 lock 안에서 `users`를 본다. ⓐ `users == 0`(대기): 그 record를 retire하고 새로 복제해 이번 Job을 진행한다(D6 A). ⓑ `users > 0`(사용 중): 복제하지 않고 이번 Job을 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`로 거부한다. 그 사본은 마지막 release 뒤 다음 획득에서 ⓐ로 retire된다(판정 (가)). Whisper·화자 두 역할에 같다 | ⓐ 새 사본(`is not` 옛 것)이고 sealed다. 옛 사본의 소유 이름은 지워지고 남의 파일은 남는다(옛 사본 `CLEANUP_PENDING`). 새 복제는 예비 검사를 거친다. ⓑ 거부이고 복제 0이다. 사용 중 사본은 sealed이고 users는 그대로다 |
| C-a5 | **`_sweep` 수명 규칙 시험(G13R1-03).** 제품 동작은 바꾸지 않는다. 사용 중이면서 교체·무효인 record는 닫지 않는다(MY8). 무효 evidence의 대기 사본은 다른 root의 다음 획득에서 닫는다(MY1) | cases A-S 행이 두 변이를 죽인다 |
| C-a6 | **공용 예비량 식(판정 R1-04).** `reserve = max(RESERVE_MINIMUM, total × RESERVE_FRACTION // 100)`를 한 함수에 두고 `_reserve`와 해제가 함께 부른다. 식을 두 벌 두지 않는다 | `_reserve` 동작은 바뀌지 않는다(X-14 회귀) |
| C-a7 | **hysteresis 근거(판정 (다), R1-05).** 복제는 `free ≥ size + reserve`를 요구한다. 복제 직후 `free`는 `reserve − 할당 여유`(cluster 반올림, 파일 3~4개 × 최대 2 MiB)이고, 이 값은 256 MiB보다 훨씬 작다. 그래서 복제 직후 바로 해제되지 않는다. 해제 뒤 바로 다시 복제하려면 할당 여유가 256 MiB를 넘어야 한다. 따라서 사용자가 공간을 비우기 전에는 해제와 복제가 되풀이되지 않는다 | 경계 행(A-R1)과 재복제 회귀 행(A-19)이 본다 |

### 3.2 G-P13b-b 화자 응답 digest 결속

- **대조 위치(판정 R1-01 option 2).** 부모 `diarize()`가 `_decode`가 돌려준 **뒤**, `_decode`의 `try` **밖**에서 대조한다(`process.py:225-231` 바로 뒤). 그래서 불일치는 `except ProviderError`(`:240-241`)에서 code가 보존된다. `DIARIZATION_MODEL_CHECKSUM`(D7 A)이 성립한다. `_decode`의 서명은 바꾸지 않는다.
- **파일(8).**
  - `src/recoryn/diarization/contracts.py`: `DiarizationResult`(`:105-`)에 `model_artifact_digest: str = ""`를 더한다. `__post_init__` 형식 검사 루프(`:132-134`)에 넣는다
  - `src/recoryn/models/_artifact_io.py`: `diarization_files`(`:926-939`)가 `whisper_files`처럼 `(paths, digest)`를 돌려준다
    - 직접 호출 2곳은 화자 반환 모양에 기대지 않는다. `tests/integration/test_model_bundle.py:582`는 `result`를 화자에서 쓰지 않고, `tests/unit/test_manual_models.py:1240`은 `raises`만 본다. 그래서 바꾸지 않는다. 구현 게이트에서 두 모듈을 돌려 확인한다
  - `src/recoryn/diarization/backend.py`: `bundle_models`(`:83-94`)가 digest도 돌려주고, `compute`가 결과(`:201-206`)에 싣는다
  - `src/recoryn/diarization/process.py`
    - `_decode`의 키 집합(`:69-78`)에 새 필드를 넣는다
    - `diarize()`의 대조: `result.complete`이고 `result.model_artifact_digest != self.model_evidence.snapshot.artifact_digest`이면 `ProviderError("DIARIZATION_MODEL_CHECKSUM")`이다(D16 A: 미완료 응답은 대조하지 않음. `_decode`의 config 결속 `:82`와 같은 범위)
  - 신규 `tests/unit/test_g13b_diarization_digest.py`(G 7행)
  - `tests/unit/test_diarization.py`: fixture 적응(아래)
  - `tests/integration/test_diarization_independent.py`: fixture 적응(아래)
  - 사례 문서 절 `§G-P13b-b`
- **fixture 적응(root 승인 항목, 판정 R1-01, 기대 변경 0).** 부모를 거쳐 `complete`인 응답을 보내는 fake child는 받은 description의 `artifact_digest`를 응답에 싣는다.

  | 위치 | fake | 적응 |
  | --- | --- | --- |
  | `tests/unit/test_diarization.py:260-277` | `_success_child` | `model_artifact_digest=bundle["artifact_digest"]`. 이 fake를 쓰는 `:413-426` 행의 기대는 그대로다 |
  | `tests/integration/test_diarization_independent.py:301-330` | `_spawn_probe` | 같은 적응. 이 fake를 쓰는 `:333-393` 행(`:389` `complete`)의 기대는 그대로다 |
  | 같은 파일 `:441-527` | `make_child` | `kwargs["args"][6]["artifact_digest"]`(child 인자 7번째가 description, `process.py:203-211`). `:527` TIMEOUT/CANCELLED 기대는 그대로다 |

  - **바꾸지 않는 곳.**
    - `tests/contract/test_diarization_contract.py:385-400`: `_decode`를 직접 부르고 `asdict`가 새 필드(`""`)를 싣는다. 서명이 그대로이므로 통과한다.
    - decode 표(`test_diarization_independent.py:396-437`): `asdict` 기반이라 새 키를 싣는다.
    - `:552-575`: `_worker` 직접 호출이고 부모를 거치지 않는다.
    - bridge 수준 fake 3곳(`test_ai_independent.py:742`, `test_selection_version_cas.py:707`, `test_live_ui.py:424`): `LocalDiarizationProcess` 자체를 바꾸므로 부모 대조를 거치지 않는다(D8 A).
- **`ui/ai_bridge.py`는 바꾸지 않는다(D8 A).**

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-b1 | child가 실제로 연 bundle의 재계산 digest를 응답에 싣는다 | 정상 응답의 `model_artifact_digest` = 확인 evidence의 `artifact_digest` = 손 계산 digest |
| C-b2 | 부모는 `complete` 응답의 digest를 **확인 evidence**와 대조한다. child에 넘긴 description이나 config 값과 비교하지 않는다 | 다르면 결과를 버리고(`complete` False, turns 없음) child를 정리한다. code는 `DIARIZATION_MODEL_CHECKSUM`이다(D7 A, `_decode` try 밖) |
| C-b3 | decode는 새 키를 정확히 요구한다 | 키 누락·초과는 `DIARIZATION_RESULT_INVALID`다. 형식 불량 digest는 생성자에서 `DIARIZATION_MANIFEST_INVALID`(`contracts.py:30-32`)다 |
| C-b4 | 미완료 응답 | child 오류 응답(`complete` False, digest `""`)의 code를 보존한다 |
| C-b5 | 한계 기록 | 응답 결속은 부모 → child 채널 혼동(다른 bundle 설명 전달)을 막는다. child가 hash를 건너뛰는 결함은 막지 못한다(Whisper T22와 같은 한계, cases MGb-4 등가) |

### 3.3 G-P13b-c 시험 보강(시험만, 부분 단위 c-e·c-f·c-i)

- **부분 단위(판정 R1-09 (바)).** 셋은 서로 독립인 공백이다. 각각 따로 공개할 수 있다. 사례 문서 절만 직렬로 쓴다.

| 부분 단위 | 파일 | 행 |
| --- | --- | --- |
| c-e | 신규 `tests/ui/test_g13b_real_modal_ui.py`(D10 A, `Modals` 함정 회피), 사례 문서 절 | E 18 |
| c-f | 신규 `tests/ui/test_g13b_live_terms_ui.py`(`tests/ui/test_live_ui.py:109-138`의 `ui` fixture와 helper를 import한다), 사례 문서 절 | F 2 |
| c-i | 신규 `tests/unit/test_g13b_guard_identity.py`, 사례 문서 절 | I 2 |

- **제품 변경은 0이다.** 공개 때 모든 행이 HEAD에서 PASS여야 한다(`push-units.md:45`). FAIL이면 제품 결함이므로 root가 원인 수정 단위를 따로 배정한다.
- **가짜 CredentialVault 의무(R1-11).** 새로 MainWindow를 만드는 모든 fixture(c-e)와 c-f 모듈은 `security.CredentialVault`를 가짜로 바꾼다. 선례는 `tests/ui/test_manual_model_ui.py:460-472`다.
  - 가짜의 읽기는 None을 돌려주고, 쓰기·삭제는 `pytest.fail`이다.
  - c-f는 import한 `ui` fixture가 vault를 바꾸지 않는다(`test_live_ui.py:109-138`). 그래서 모듈의 autouse fixture로 `ui`보다 먼저 바꾼다(같은 function 범위에서는 autouse가 먼저 만들어진다). 행 시작에서 창의 vault가 가짜임을 단언한다(속성 경로는 구현 계약).
  - 실제 Credential Manager 접근은 0이다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-c1 | **(e)** 실제 `QMessageBox.question`을 키보드로 답한다(`Modals` 선례: Yes는 Tab+Space, No는 기본 버튼 Enter, Esc). 모달 중 값은 세 가지다: 없음, MainWindow 세션 선택 변경, `window._tick()` 1회(판정 R1-06) | 실제 모달의 기본 버튼은 No다. No·Esc는 확인 기록 0이고 Yes만 기록한다. 세션 변경과 tick은 결과에 영향 0이다(모델 확인은 세션 입력이 아님, `test_manual_model_ui.py:273`). 기록은 전송 쪽 부수효과가 0이다. privacy의 `_fact_epochs`·`_command_nonces`(`ui/privacy.py:1186-1194`)와 Job 수가 앞뒤로 같다 |
| C-c2 | **(f)** 공개 경로에서 terms만 바뀐 재확인 뒤 live 재개 | provider 호출 `[0, 2000]`(재전송 0)이다. 두 draft의 `stream_scope.config_key`가 같고 `processed_chunk_ids`는 2개다. `privacy_panel.config_key("stt", session_id=…)`와 `config_key("summary", session_id=…)`가 앞뒤로 같다(R1-07). 대조 행(bytes 변경)은 `[0, 0, 2000]`이다(손 기대, 선례 `tests/ui/test_live_ui.py:256`) |
| C-c3 | **(i)** 첫 파일 guard 직전에 bundle 밖으로 실제 hardlink, 또는 폴더 자리에 junction | `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY`다. bundle 부모는 비고 원본은 무손상이다. MX1 아래에서 죽는다 |

### 3.4 G-P13b-d 문서 정정(G13R1-04, D12 B)

- **파일(1, D13에 따라 2).** `docs/testing/g13-manual-model-cases.md` 새 절 `§G-P13b-d`. D13 A이면 `src/recoryn/models/artifacts.py:37-39` 주석도 고친다(주석만, 동작 0).
- **내용.** `:483`·`:506`·`:679`를 인용해 정정한다. 기존 문장은 고치지 않는다(append-only 관례 `:351`·`:475`).
  - ① 두 vocabulary가 다 있으면 SDK는 json을 쓰고 txt를 무시한다. G13은 쓰이지 않는 입력을 확인 digest에 넣지 않으려고 거부한다(G13 정책).
  - ② 외부 게이트를 "실가중치·실모델 파일 목록"으로 좁힌다.
  - detail code `VOCABULARY_AMBIGUOUS`는 이름을 바꾸지 않는다(X-08 시험과 UI 문구가 쓴다).
- **검증.** 링크·인용 줄 대조, 비작성자 문서 검토. D13 A이면 ruff와 `py_compile`을 더한다.

## 4. 구현 순서, 파일 겹침, 진행 중 단위

| 순서 | 근거 |
| --- | --- |
| **a → b** | 같은 `_artifact_io.py`와 같은 사례 문서를 쓴다 |
| **c-e·c-f·c-i·d**는 언제든 가능 | 시험 파일이 모두 신규다(d는 문서). 사례 문서 절만 직렬로 쓴다 |
| **a·b는 `ui/ai_bridge.py`를 바꾸지 않는다** | 판정 `order` |
| **c-e·c-f UI 행은 공개 시점 HEAD에서 다시 확인한다** | X1-TICK-FIX와 G11b 공개 뒤의 HEAD다(판정 `order`). 변이 span(ME3 `main.py:772`, MF-1·MF-5 `ai_bridge.py:858`)도 그 HEAD에서 다시 고정한다 |

**진행 중 단위(R1-10, 작성 시점 2026-12-23).**

| 단위 | 바꾸는 곳 | 이 계약에 미치는 영향 |
| --- | --- | --- |
| G11b-LIVE-TICK-DEFENSE(r2c REVIEW_READY) | `ui/ai_bridge.py`: `tick()`을 `_selected_tick()`과 `finally _live_tick()`으로 나눈다 | §1의 `ai_bridge.py:1354-1445`·`:1357-1359` 줄 번호가 바뀐다. a의 tick 행(A-20·21)은 `bridge.tick()` 진입을 쓰므로 기대는 그대로다. 공개 시점에 `refresh_cleanup` 호출이 tick 경로에 남는지 다시 확인한다 |
| X1-TICK-FIX r2 | `ui/main.py` `_tick`: `ai_bridge.tick()`을 녹음 구획 뒤로 옮긴다 | I4의 근거 문장(순서)이 바뀐다. I4 자체는 유지한다 |
| GS-P01b·GS-P01c·priv-qtimer-s3·G-P09b | `ui/main.py` | c-e의 MainWindow 행과 ME3 span을 공개 시점 HEAD에서 다시 확인한다 |

- `ui/models.py`는 G-P09b 파일 목록(`g09-migration-backup-cases.md:388`)에 없다.
- **역할**(survey §6): p9 계약 → p8 검토 → pA 구현 → pB 검토. r2의 비작성자 재확인은 p9가 아닌 세션이 한다.

## 5. root 결정

**판정 완료(`../decisions-r1.json`).**

| ID | 결정 |
| --- | --- |
| D1 | A tick 공간 검사(`refresh_cleanup` 결선) |
| D2 | A 사본 자기 볼륨. 조회 경로는 사본 폴더다 |
| D3 | A 매 tick |
| D4 | A 조회 실패 때 해제 |
| D5 | A UI 스레드 동기 삭제(시간은 구현 때 재고 관찰로 남김) |
| D6 | A 대기 사본 불일치 때 retire + 새 복제 |
| D7 | A `DIARIZATION_MODEL_CHECKSUM`. 대조는 `diarize()`의 decode 뒤, try 밖(R1-01) |
| D8 | A bridge 2차 대조 없음 |
| D9 | B manifest 교차 검사는 범위 밖 관찰 |
| D10 | A (e) 신규 모듈 |
| D11 | A (i) hardlink·junction 행만 |
| D12 | B G13R1-04는 별도 문서 단위 d |
| (가) | 사용 중 + 이름 목록 불일치: 복제 없이 이번 Job 거부. 마지막 release 뒤 다음 획득에서 retire |
| (나) | 낮은 볼륨의 대기 사본은 한 번에 모두 해제 |
| (다) | hysteresis: `free < reserve − 256 MiB`일 때만 해제 |
| (라) | (g) 대조 위치는 option 2. 시험 파일 집합과 fixture 적응은 §3.2 |
| (마) | 배정표 G13b 행 정정(TEMP 고아 정리 → G-P14)은 root가 U2 문서 commit에서 한다 |
| (바) | c는 c-e·c-f·c-i로 따로 공개할 수 있다 |

**r2에서 새로 필요한 결정.**

| ID | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- |
| D13 | `models/artifacts.py:37-39` 주석 정정 | **A d에 포함**(주석만) / B 고치지 않음(사례 문서 정정 절이 인용해 바로잡음) | **A.** 같은 오해를 한 단위에서 함께 고친다. 동작 변경은 0이다 |
| D14 | (가) 거부 code의 구체값 | **A 두 역할 모두 `MODEL_CHECKSUM_MISMATCH/BUNDLE_CHANGED`**(`_exact_listing`의 기존 code) / B 화자만 `DIARIZATION_MODEL_CHECKSUM/BUNDLE_CHANGED` | **A.** 같은 함수의 같은 code다. 화자 child의 이름 목록 거부도 이미 이 code다(`_artifact_io.py:932`, `test_manual_models.py:1240`). A에서는 code가 역할과 무관해 화자 사용 중 행을 줄였다(cases a.2 A-L). B이면 화자 사용 중 불일치 행 1개를 더한다(A +1) |
| D16 | (g) 대조 범위 | **A `complete` 응답만** / B 모든 응답 | **A.** B는 child 오류 응답(digest `""`)의 code를 모두 checksum으로 덮는다. A는 `_decode`의 config 결속(`process.py:82`)과 범위가 같다. G-07이 둘을 가른다 |

(D15는 쓰지 않는다. hysteresis 폭 256 MiB는 판정 (다)가 정했다.)

## 6. 범위 밖 관찰

- **OBS-13b-1.** `ui/models.py`의 `delete_selected`(`:639-658`)는 확인 모달 **전**에만 `can_modify()`를 본다. 모델 삭제(L 가족) 범위의 후보다.
- **OBS-13b-2.** C 가족 144행 중 실제로 다른 동작은 48행이다. 이 수는 검토 G13R-09 (e)(`g13-manual-model-review.md:159`)의 지적에서 작성자가 계산했다: 역할 2 × event 4 × 실효 답 2(fake Esc와 No가 같은 `Key_Return`, `test_manual_model_ui.py:276`) × generation 3. 세션 축(keep/change)은 동작에 영향이 없다. c-e의 E 행이 실제 구분을 더한다. 기존 분모는 바꾸지 않는다.
- **OBS-13b-3.** (g)의 D9(manifest 교차 검사).
- **OBS-13b-4.** TEMP와 라이브러리가 다른 볼륨이면 해제해도 녹음 공간은 늘지 않는다(D2).
- **OBS-13b-5.** `CLEANUP_PENDING` 사본의 tick 재시도는 없다(§0 범위 밖).

## 7. 미검증·한계

- 재감사는 정적 읽기다. 변이 결과는 검토 문서 RECHECK 1(같은 bytes tree)의 것을 썼다.
- 다음은 실행하지 않았다.
  - 수 GB 사본 해제의 UI 스레드 시간
  - 실제 NTFS의 hardlink·junction guard 거부
  - 실제 모달 키 동작과 Qt escape 버튼 규칙
  - live 재개 공개 경로
  - NTFS cluster 할당 여유의 실측(C-a7의 "≤ 파일 수 × 2 MiB"는 NTFS 최대 cluster 기준 추정이다)
- 실가중치 모델, 실음성, 네트워크는 쓰지 않는다(외부 게이트).
