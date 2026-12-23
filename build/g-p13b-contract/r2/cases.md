# G-P13b 경우의 수 초안 r2 — 단위 a·b·c(c-e·c-f·c-i)·d

상태: **초안(DRAFT)**. 행은 모두 **계획**이고 실행 집합 E는 0이다.
- 형식은 [시험 경우의 수 설계](../../../docs/testing/case-space.md)를 따른다.
- 행 수는 계약 r2(판정 `decisions-r1.json` + 권고 D13 A·D14 A·D16 A) 기준이다.
- 작성 rcy-claude-p9, 자기 최종 승인 0.
- **산술(R1-13).** `work/case_ids.py`(표준 라이브러리만)가 이 문서의 표를 읽어 ID·단위·층·변이 검출 행을 센다. 층별 수를 손 상수로 두지 않는다. 결과는 `work/case-ids.json`이다. §0 표의 수는 스크립트가 표에서 센 값과 대조한다.

## 0. 합계(스크립트 대조)

| 단위 | 가족 | 층 | 합계 |
| --- | --- | --- | ---: |
| G-P13b-a | A 21(A-S 4, A-L 5, A-R1 6, A-R2 1, A-R3 2, A-R4 1, A-T 2) | unit 19 / ui 2 | **21** |
| G-P13b-b | G 7 | unit 7 | **7** |
| G-P13b-c-e | E 18 | ui 18 | **18** |
| G-P13b-c-f | F 2 | ui 2 | **2** |
| G-P13b-c-i | I 2 | unit 2 | **2** |
| G-P13b-d | 문서(행 0) | — | **0** |
| 합계 | | unit 28 / ui 22 | **50** |

- **ID 접두.** 기존 G13 분모(정식 1,660, 보강 X-01~22)와 섞이지 않게 `G13B-<가족>-NN`을 쓴다. 기존 L 분모 100(`tests/integration/test_model_bundle.py:1128`)은 바꾸지 않는다. 구현 단계의 ID 감사는 수집된 node ID에서 센다.
- **선택지별 차이.** D14 B이면 화자 사용 중 불일치 행 1개를 더한다(A +1). D16 B이면 G-07 기대가 "checksum 거부"로 바뀐다(행 수 같음). D11 B이면 I에 하위 분기 2행을 더한다(+2, 제품 seam 변경 포함).

## 1. 공통 oracle 규약

- **기대는 손 literal과 손 계산이다.** `RESERVE_MINIMUM`·`RESERVE_FRACTION`·`_reserve`·공용 예비량 함수·해제 폭 상수·오류 code 상수를 import해 기대를 만들지 않는다. 경계값은 §a.4의 손 계산 표를 literal로 쓴다.
- **파일 시스템 진실은 시험이 직접 잰다.** 사본 폴더 존재와 소유 이름, 남의 파일(stray) 보존, 원본 모델 bytes, `state`(SEALED·CLOSED·CLEANUP_PENDING)다.
- **공간 주입.** 경로 선택형 `Disk` fake를 사본의 io로 쓴다. 사본 폴더 경로(`bundle.directory`)에만 지정한 `free`를 돌려주고, 다른 경로에는 충분한 값을 돌려준다. 조회 경로 목록을 기록해 `[bundle.directory]`(사본마다)임을 단언한다(D2, R1-04). 실제 디스크를 채우지 않는다.
- **경쟁.** hook과 스레드로 순서를 강제하고 sleep으로 순서를 만들지 않는다. hook 안의 획득은 별도 스레드에서 하고 `join(5)`로 기다린다. 시간 초과는 FAIL이다. 정상본에서는 순서가 결정적이라 기다림이 없다. lock 안 조회 같은 결함은 교착 대신 FAIL로 끝난다.
- **`_PENDING` 정리.** 정리 대기를 남기는 행은 끝에 stray를 지우고 `release_idle() == 0`을 단언한다.
- **실제 모델·네트워크·비밀 0.** 합성 모델 폴더, fake STT·화자 worker, 가짜 CredentialVault(MainWindow 행)를 쓴다.
- **시간 예산.** 신규 모듈마다 60초 이하가 목표다. 동시 시험 프로세스는 2개 이하다. 변이 묶음은 HEAVY 요청이다.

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

## 단위 b — 화자 응답 digest 결속(G13R-09 g)

### b.1 행

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-G-01 | 정상: `backend.compute`를 실제 봉인 사본과 fake sherpa·onnx·numpy 모듈로 직접 부른다(선례 `tests/contract/test_diarization_contract.py:331`) | unit | `complete`, `model_artifact_digest` = evidence `artifact_digest` = `by_hand(...)`(손 canonical digest, `tests/unit/test_manual_models.py:62`) | MGb-9 |
| G13B-G-02 | 부모 `diarize()`: fake child가 `"f"*64`를 보낸다(T22 선례 `tests/unit/test_manual_models.py:832-849`) | unit | `complete` False, turns `()`, `error_code == "DIARIZATION_MODEL_CHECKSUM"`. child 정리(`provider._process is None`), 봉인 사본 release | MGb-1, MGb-8 |
| G13B-G-03 | 부모 `diarize()`: `_seal`이 **다른 bytes**의 확인(`manifest(..., variant=b"-other")`, `test_manual_models.py:136-143`) 사본을 돌려준다. fake child는 받은 description의 digest를 그대로 보낸다 | unit | `DIARIZATION_MODEL_CHECKSUM`. 두 확인의 `by_hand` digest가 다름을 먼저 단언한다 | MGb-1, MGb-2 |
| G13B-G-04 | `process._decode`: `model_artifact_digest` 키 누락 | unit | `DIARIZATION_RESULT_INVALID` | MGb-5 |
| G13B-G-05 | `process._decode`: 알 수 없는 키 1개 초과(회귀, 기존 키 집합이 이미 거부) | unit | `DIARIZATION_RESULT_INVALID` | —(회귀) |
| G13B-G-06 | `DiarizationResult(..., model_artifact_digest="xyz")` | unit | `ProviderError("DIARIZATION_MANIFEST_INVALID")`(손 literal) | MGb-6(선택) |
| G13B-G-07 | 부모 `diarize()`: fake child가 오류 응답(`complete` False, `error_code="SYNTHETIC_CHILD_FAILED"`, digest `""`)을 보낸다 | unit | `error_code == "SYNTHETIC_CHILD_FAILED"`(보존, D16 A) | MGb-7 |

- **층.** 모두 신규 `tests/unit/test_g13b_diarization_digest.py`다. G-02·03·07의 fake child는 spawn이 import할 수 있게 모듈 최상위 함수로 둔다(선례 `tests/unit/test_diarization.py:260`).

### b.2 변이(필수 6)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MGb-1 | 부모 digest 대조 제거 | G-02, G-03 |
| MGb-2 | 부모가 evidence 대신 child에 넘긴 description의 `artifact_digest`와 대조 | G-03 |
| MGb-5 | `_decode`가 새 키를 요구하지 않음 | G-04 |
| MGb-7 | 미완료 응답도 대조 | G-07 |
| MGb-8 | 대조를 `_decode`의 `try` 안에 둠(code가 `DIARIZATION_RESULT_INVALID`로 바뀜) | G-02 |
| MGb-9 | `compute`가 digest를 싣지 않음(`""`) | G-01 |

- **등가·제외.**
  - MGb-3은 지운다(R1-08). "child 정리 누락" 절반은 정리가 `finally`(`process.py:244-249`)라 갈래와 무관하게 돌아 만들 수 없다. "결과를 버리지 않음" 절반은 MGb-1과 같다.
  - MGb-4(child가 재hash 대신 description의 digest를 보냄)는 정상 경로에서 등가다. `_description_entries`가 entries로 digest를 재계산해 같아야 통과시킨다(계약 C-b5).
- **선택.** MGb-6(형식 검사 제거 → G-06).

## 단위 c — 시험 보강(c-e·c-f·c-i)

### c-e 실제 모달(E 18)

role{Whisper, 화자} 2 × 답{Yes(Tab+Space), No(기본 버튼 Enter), Esc} 3 × 모달 중{없음, 세션 선택 변경, `window._tick()` 1회} 3이다.

- **구동.** 실제 `QMessageBox.question`을 `Modals`(`tests/ui/test_basis_a11y_ui.py:118-172`)식으로 키보드로 답한다. 신규 모듈이라 fake가 없다(D10).
- **fixture.** MainWindow에 합성 세션 2개를 둔다. 가짜 CredentialVault가 의무다(R1-11). 확인란(ack)은 모달 전에 켠다.
- **모든 행 공통 기대.**
  - 실제 모달의 기본 버튼은 No다.
  - privacy `_fact_epochs`·`_command_nonces`가 앞뒤로 같고 Job 수도 같다.
  - 실제 Credential Manager 접근은 0이다.
  - 세션 변경 행은 모달 뒤 선택 세션이 바뀌었음을 단언한다. tick 행은 tick 예외 0을 단언한다.
- **답별 기대.** Yes는 확인 기록(`registry.evidence(snapshot) is not None`)과 확인 버튼 꺼짐이다. No·Esc는 기록 0, 버튼 그대로, 상태 "확인하지 않았습니다(아니요/Esc)."다.

| ID | role | 답 | 모달 중 | 층 | 판별 변이 |
| --- | --- | --- | --- | --- | --- |
| G13B-E-01 | Whisper | Yes | 없음 | ui | ME4 |
| G13B-E-02 | Whisper | Yes | 세션 변경 | ui | ME3, ME4 |
| G13B-E-03 | Whisper | Yes | tick | ui | ME4, ME7(선택) |
| G13B-E-04 | Whisper | No | 없음 | ui | ME-1, ME-2 |
| G13B-E-05 | Whisper | No | 세션 변경 | ui | ME-1, ME-2 |
| G13B-E-06 | Whisper | No | tick | ui | ME-1, ME-2 |
| G13B-E-07 | Whisper | Esc | 없음 | ui | ME-2 |
| G13B-E-08 | Whisper | Esc | 세션 변경 | ui | ME-2 |
| G13B-E-09 | Whisper | Esc | tick | ui | ME-2 |
| G13B-E-10 | 화자 | Yes | 없음 | ui | ME4 |
| G13B-E-11 | 화자 | Yes | 세션 변경 | ui | ME3, ME4 |
| G13B-E-12 | 화자 | Yes | tick | ui | ME4, ME7(선택) |
| G13B-E-13 | 화자 | No | 없음 | ui | ME-1, ME-2 |
| G13B-E-14 | 화자 | No | 세션 변경 | ui | ME-1, ME-2 |
| G13B-E-15 | 화자 | No | tick | ui | ME-1, ME-2 |
| G13B-E-16 | 화자 | Esc | 없음 | ui | ME-2 |
| G13B-E-17 | 화자 | Esc | 세션 변경 | ui | ME-2 |
| G13B-E-18 | 화자 | Esc | tick | ui | ME-2 |

### c-f 공개 경로(F 2)

`tests/ui/test_live_ui.py`의 `ui` fixture·`Provider.calls`·`emit`·`wait_live`·`confirm_model`을 import한다. 모듈 autouse fixture가 `ui`보다 먼저 가짜 vault를 건다.

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-F-01 | emit(1) → live 성공(`stream_complete: True`) → 모델 폴더에 LICENSE 추가(terms만 바뀜) → emit(2) → tick(확인 필요로 보류) → 새 snapshot 확인 → `retry_live()`(Yes) | ui | `calls == [0, 2000]`. 두 draft의 `stream_scope.config_key`가 같다(`digest:cpu`). `processed_chunk_ids` 2개, `resolved_origin_ns` 유지. `privacy_panel.config_key("stt", session_id=s)`와 `config_key("summary", session_id=s)`가 앞뒤로 같다 | MF-1, MF-4 |
| G13B-F-02 | 대조: terms 대신 모델 bytes를 바꿈(digest 변경) → 새 확인 → 재개 | ui | `calls == [0, 0, 2000]`(손 기대: digest가 바뀌면 같은 scope의 base가 없다). `stream_scope.config_key`가 바뀐다 | MF-5 |

### c-i guard identity(I 2)

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-I-01 | 첫 파일 guard 직전 hook이 bundle 밖으로 `os.link`(alias)를 만든다 | unit | `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY`. bundle 부모가 비고, 원본은 무손상, alias는 시험 소유로 남는다 | MX1 |
| G13B-I-02 | 첫 파일 guard 직전 hook이 bundle 폴더를 옮기고 그 자리에 junction(`_winapi.CreateJunction`)을 만든다 | unit | 폴더 guard가 `GUARD_IDENTITY`다. 시험이 남은 target 폴더를 직접 치운다(`_remove_owned`가 junction을 따라감) | MX1 |

- **HEAD 기대.** E·F·I 22행은 모두 HEAD에서 PASS해야 한다(시험만). FAIL이면 제품 결함이므로 root가 원인 수정을 따로 배정한다.

### c.2 변이(필수 8, 대상은 HEAD 제품)

| ID | 결함(span) | 검출 행 |
| --- | --- | --- |
| MX1 | guard identity·reparse·link 대조(`_artifact_io.py:200-206`: 대조 조건 네 항 `:201-204`와 거부 `:206`) 제거 | I-01, I-02 |
| ME-1 | `ui/models.py:731-737`의 `a11y.confirm` 호출을 `QMessageBox.question(self, 제목, 본문, Yes \| No, Yes)`로 바꾸고 `accepted = answer == Yes`(지역 변이, 기본 버튼 Yes) | E-04, E-05, E-06, E-13, E-14, E-15 |
| ME-2 | 같은 span을 `QMessageBox.question(self, 제목, 본문, Yes \| Cancel, Cancel)`과 `accepted = answer != No`로 | E-04, E-05, E-06, E-07, E-08, E-09, E-13, E-14, E-15, E-16, E-17, E-18 |
| ME3 | `ui/main.py:772` `_session_selected` 첫 줄에 `self.model_panel._confirm_token += 1`(세션 변경 때 열린 확인을 폐기) | E-02, E-11 |
| ME4 | `ui/models.py:752` 뒤에 `self.attestationChanged.emit(None)`(기록이 privacy `_changed("summary")`를 부름) | E-01, E-02, E-03, E-10, E-11, E-12 |
| MF-1 | `ui/ai_bridge.py:858`을 `local_result_key(digest + snapshot.terms_digest, device)`로(순수 함수 밖 호출부만 terms를 섞음. `_transcribe`는 일괄·live 공용이라 일괄 key도 바뀐다) | F-01 |
| MF-4 | `app/ai.py:400`을 `seen = set()`으로(재개가 checkpoint의 `processed_chunk_ids`를 버림. checkpoint 쪽 절반만 남김) | F-01 |
| MF-5 | `ui/ai_bridge.py:858`을 `local_result_key(str(Path(model).absolute()), device)`로(digest 대신 경로로 결과 key) | F-02 |

- **ME-2의 No 행.** ME-2 아래에서는 No 버튼이 없어 Enter가 Cancel이 되고 승인된다. 그래서 No 6행도 Esc 6행과 함께 ME-2를 죽인다.
- **검출 행의 뜻.** 표의 검출 행은 답의 효과(기록 여부·부수효과)로 죽이는 행이다. 모든 E 행의 공통 단언 "실제 모달의 기본 버튼은 No"는 ME-1(Yes)·ME-2(Cancel)에서 18행 모두 실패하므로, 실제 검출은 표보다 넓다. `Modals`식 Yes 구동의 Tab 도달 단언(`tests/ui/test_basis_a11y_ui.py:157-158`)을 쓰면 ME-1에서 Yes 행도 실패할 수 있다(미실행 추정). 공통 단언을 빼더라도 표의 행이 남아 두 변이를 죽인다.
- **변이 이름.** 출처 이름을 그대로 쓴다. MY·MX는 검토 문서, ME3~ME7은 research(판정 R1-06도 이 이름), ME-1·ME-2·MF-·MLA-·MGb-는 계약이 붙였다.
- **제외.** MF-4의 `_live_snapshots` 절반은 등가다(`retry_live`가 `ai_bridge.py:1032`에서 이미 지움, R1-07).
- **선택.** MF-2(재개 nonce를 scope에 섞음 `app/ai.py:381` → F-01), MF-3(G13 모델 식별자를 원격 `_execution_key`에 섞음 → F-01의 원격 key 단언), ME5(모달 뒤 초점 복원 제거), ME7(`refresh_cleanup`이 `_confirm_token`을 올림 → E-03·E-12).
- **span 재고정.** ME3·MF-1·MF-5의 줄 번호는 공개 시점 HEAD(X1·G11b 뒤)에서 다시 고정한다(계약 §4).

## 단위 d — 문서 정정(G13R1-04)

행은 0이다. 검증은 인용 줄 대조와 비작성자 문서 검토다. D13 A이면 ruff와 `py_compile`을 더한다.

## 2. 시간 예산과 실행 방식

- **a:** unit 19행은 합성 폴더라 수 초다. 경쟁 2행은 스레드 `join(5)` 상한이 있다. ui 2행은 기존 `world` fixture를 쓴다.
- **b:** unit 7행이다. G-02·03·07은 spawn child를 띄운다(fake worker). G-01은 child 없이 `compute`를 직접 부른다.
- **c:** E 18행은 MainWindow와 실제 모달이 필요하다. F 2행은 `ui` fixture(실제 MainWindow·DesktopRecorder, 장치 없음)를 쓴다. I 2행은 Windows 실 OS의 hardlink·junction을 권한 없이 만든다.
- **변이 묶음은 HEAVY다.** 단위(부분 단위)마다 root 승인 1건씩 돌린다. 필수 합계는 a 19, b 6, c 8로 33이다.
