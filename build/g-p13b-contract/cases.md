# G-P13b 경우의 수 초안 r1 — 단위 a(대기 사본 해제)·b(화자 응답 결속)·c(시험 보강)

상태: **초안(DRAFT)**. 행은 모두 **계획**이고 실행 집합 E는 0이다.
- 형식은 [시험 경우의 수 설계](../../docs/testing/case-space.md)를 따른다.
- 행 수는 계약 r1 권고안(D1~D12의 A, D9 B) 기준이다.
- 작성 rcy-claude-p9, 자기 최종 승인 0.
- ID 산술은 `work/case_ids.py`(표준 라이브러리만)로 계산했다. 결과는 `work/case-ids.json`이다.

## 0. 합계

| 단위 | 가족별 분모 | 층 | 합계 |
| --- | --- | --- | ---: |
| G-P13b-a | A 사본 해제 12 | unit 10 / ui 2 | **12** |
| G-P13b-b | G 응답 결속 5 | unit 4 / integration 1 | **5** |
| G-P13b-c | E 실제 모달 12, F 공개 경로 2, I guard identity 2 | ui 14 / unit 2 | **16** |
| 합계 | | | **33** |

- **ID 접두.** 새 행은 기존 G13 분모(정식 1,660, 보강 X-01~22)와 섞이지 않게 `G13B-<가족>-NN`을 쓴다. 기존 L 분모 100(`tests/integration/test_model_bundle.py:1128`)은 바꾸지 않는다.
- **선택지별 차이.**
  - D6 B(이번 Job 거부): A-04 기대가 "거부 + 폐기"로 바뀌고, 행 수는 같다.
  - D4 B(조회 실패 때 유지): A-09 기대가 "유지"로 바뀐다.
  - D11 B: I 가족에 하위 분기 행 2개가 더해진다(+2). 이때는 제품 seam 변경이 함께 들어간다.

## 1. 공통 oracle 규약

- **기대는 손 literal과 손 계산이다.** `RESERVE_MINIMUM`·`RESERVE_FRACTION`·`_reserve`·`DRIVE_ALLOWED`·오류 code 상수를 import해 기대를 만들지 않는다. 예비량은 손으로 계산한다(`max(1 GiB, total × 10 // 100)`, X-14 선례).
- **파일 시스템 진실은 시험이 직접 잰다.**
  - 사본 폴더 존재와 소유 이름
  - 남의 파일(stray) 보존
  - 원본 모델 bytes
  - `state`(SEALED·CLOSED·CLEANUP_PENDING)
- **공간 주입.** 기존 `Disk` fake(`tests/unit/test_manual_models.py:1148-1153`, `free`·`total` 가변)를 사본의 io로 쓴다. 실제 디스크를 채우지 않는다.
- **`_PENDING` 정리.** 정리 대기를 남기는 행은 끝에 stray를 지우고 `release_idle() == 0`을 단언한다. 모듈 전역이라 다른 행의 개수 단언을 깨지 않게 한다.
- **실제 모델·네트워크 0.** 합성 모델 폴더, fake STT·화자 worker를 쓴다.
- **경쟁.** barrier와 hook으로 순서를 강제한다. sleep으로 순서를 만들지 않는다.
- **시간 예산.** 신규 모듈마다 60초 이하가 목표다. 동시 시험 프로세스는 2개 이하다. 변이 묶음은 HEAVY 요청이다.

## 단위 a — 대기 사본 해제(G13R1-01·02·03)

### a.1 인자와 동치류

| 인자 | 동치류 |
| --- | --- |
| 사본 상태 | 대기(users 0) / 사용 중(users ≥ 1) |
| evidence | 현재 / 같은 root 다른 확인(replaced) / 새 세대로 무효 |
| 트리거 획득 | 같은 확인 / 같은 root 다른 확인 / **다른 root** 확인 |
| 사본 폴더 이름 목록 | 같음 / 남의 이름 추가 |
| 사본 볼륨 free | `reserve` / `reserve − 1` / 0 / 조회 OSError |
| 구동 | 함수 직접 / tick(`refresh_cleanup`) |

### a.2 가족과 분모

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-A-01 | MY8 갈래 A: 사용 중 옛 확인 + 같은 root 다른 확인 획득 | unit | 옛 사본 `sealed`, PRESENT hash 불변. release 뒤 다음 획득에서 CLOSED·폴더 삭제 | MY8 |
| G13B-A-02 | MY8 갈래 B: 사용 중 + `new_generation()` + **다른 root** 확인 획득 | unit | 옛 사본 `sealed`(무효 갈래만 판정) | MY8 |
| G13B-A-03 | MY1: 대기 사본 + `new_generation()` + **다른 root** 확인 획득 | unit | 옛 대기 사본 CLOSED, 폴더 없음, `cleanup_pending() == 0` | MY1 |
| G13B-A-04 | G13R1-02: 대기 사본에 `stray.tmp` 추가 → 같은 확인 재획득 | unit | 새 사본(`is not` 옛 것), `sealed`, `whisper_files` 성공. 옛 사본 `CLEANUP_PENDING`, stray 보존, 옛 소유 이름 삭제. 정리 뒤 `release_idle() == 0` | MLA-1 |
| G13B-A-05 | 대조: 이름 목록 그대로 → 같은 확인 재획득 | unit | 같은 사본 재사용(`is`), 복제 0 | MLA-2 |
| G13B-A-06 | 대기 사본, `free == reserve` → 검사 | unit | 유지(`sealed`) | MLA-3 |
| G13B-A-07 | 대기 사본, `free == reserve − 1` → 검사 | unit | CLOSED, 폴더 삭제 | MLA-4 |
| G13B-A-08 | 사용 중 사본, `free == 0` → 검사 → release → 검사 | unit | 첫 검사 뒤 유지, release 뒤 검사에서 CLOSED | MLA-5 |
| G13B-A-09 | 대기 사본, `disk_usage` OSError → 검사 | unit | 예외 0, CLOSED(D4 A) | MLA-6 |
| G13B-A-10 | A-07 뒤 같은 확인 재획득(`free = reserve − 1`) | unit | `RESOURCE_EXHAUSTED/DISK_RESERVE`, 새 사본 0(재복제 반복 없음) | —(`_reserve` 회귀 행. 경계는 X-14가 본다. MLA-7은 A-06이 잡는다) |
| G13B-A-11 | tick 결선: 대기 사본, `free < reserve` → `ai_bridge.tick()` 1회 | ui | 사본 CLOSED, `cleanup_status` 빈 문자열, tick 예외 0 | MLA-8 |
| G13B-A-12 | tick 결선: `disk_usage`가 OSError → tick 1회 | ui | tick 예외 0, 사본 CLOSED | MLA-9 |

- **층.** unit 10(A-01~10, `tests/unit/test_manual_models.py`), ui 2(A-11·12, `tests/ui/test_manual_model_ui.py`, X-21 `:693-706`처럼 `world.bridge.tick()` 구동).
- **함정(계약 §1).** A-02·A-03의 트리거는 다른 root다. A-03에서 무효 evidence 자신으로 획득하면 `_sweep` 전에 거부되어 트리거가 되지 않는다.

### a.3 변이(필수 11, 실행 0)

| ID | 결함(span) | 검출 행 |
| --- | --- | --- |
| MY8 | `_sweep` `:738`의 `use.users == 0 and` 제거 | A-01, A-02 |
| MY1 | `_sweep` `:738`을 `use.users == 0 and replaced`로 | A-03 |
| MLA-1 | 재사용 경로의 이름 목록 검사 제거 | A-04 |
| MLA-2 | 이름 목록이 같아도 retire | A-05 |
| MLA-3 | 해제 임계를 `free <= reserve`로 | A-06 |
| MLA-4 | 공간 해제 함수가 아무것도 닫지 않음 | A-07, A-11 |
| MLA-5 | 공간 해제가 사용 중 사본도 닫음 | A-08 |
| MLA-6 | 조회 OSError 때 유지 | A-09, A-12 |
| MLA-7 | 해제 임계를 `free < size + reserve`로(재복제 기준과 같게) | A-06(정확히 reserve에서 닫힘) |
| MLA-8 | `refresh_cleanup`에서 새 함수 호출 제거 | A-11 |
| MLA-9 | 조회 OSError를 tick 밖으로 냄 | A-12 |

선택: MY7·MY9는 이미 KILLED(검토 문서 `:234-235`)다. 회귀로 둔다.

## 단위 b — 화자 응답 digest 결속(G13R-09 g)

### b.1 가족과 분모

| ID | 시나리오 | 층 | 기대 | 판별 변이 |
| --- | --- | --- | --- | --- |
| G13B-G-01 | 정상: child가 실제 bundle을 재hash한 digest를 보낸다 | unit | 수락. `model_artifact_digest` = evidence `artifact_digest` | — |
| G13B-G-02 | child 응답 digest를 `"f"*64`로 바꾼다(T22 선례 `tests/unit/test_manual_models.py:832-849`) | unit | D7 code로 거부, 결과 버림, child 정리 단언 | MGb-1, MGb-3 |
| G13B-G-03 | 부모가 child에 **다른 확인의 bundle 설명**을 넘긴다. config의 manifest SHA는 같다 | unit | D7 code로 거부(evidence 대조만 잡는다) | MGb-1, MGb-2 |
| G13B-G-04 | decode: 새 키 누락 / 초과 키 | integration(`process._decode` 직접, `tests/integration/test_diarization_independent.py:396-437` 표 확장) | `DIARIZATION_RESULT_INVALID` | MGb-5 |
| G13B-G-05 | `DiarizationResult(model_artifact_digest="xyz")` | unit | 형식 거부(`__post_init__`) | MGb-6 |

### b.2 변이(필수 4)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MGb-1 | 부모 digest 대조 제거 | G-02, G-03 |
| MGb-2 | 부모가 evidence 대신 description·config 값과 대조 | G-03 |
| MGb-3 | 불일치 때 결과를 버리지 않거나 child 정리 누락 | G-02 |
| MGb-5 | decode가 새 키를 요구하지 않음 | G-04 |

- **등가(제외):** MGb-4(child가 재hash 대신 description의 digest를 보냄). `_description_entries`가 entries로 digest를 재계산해 같아야 통과시키므로 정상 경로에서 등가다(계약 C-b4).
- **선택:** MGb-6(형식 검사 제거 → G-05).

## 단위 c — 시험 보강(G13R-09 e·f·i)

### c.1 가족과 분모

**E 실제 모달(12).** role{Whisper, 화자} 2 × 답{Yes, No(기본 버튼 Enter), Esc} 3 × 모달 중{없음, MainWindow 세션 선택 변경} 2.
- ID는 `G13B-E-01`~`12`(role, 답, 모달 중 순서의 직적 순서)다.
- 구동: 실제 `QMessageBox.question`을 `Modals`(`tests/ui/test_basis_a11y_ui.py:118-172`)식으로 키보드로 답한다. 신규 모듈이라 fake가 없다(D10).
- 기대:
  - 기본 버튼이 No다.
  - Yes만 확인을 기록한다(`registry.evidence(snapshot) is not None`). No·Esc는 0이다.
  - 세션 변경은 결과에 영향 0이다.
  - 전송 grant 부수효과 0이다(privacy grant 수 불변).
  - 확인 버튼 상태: Yes 뒤 꺼짐, No·Esc 뒤 그대로다.

**F 공개 경로(2).** `tests/ui/test_live_ui.py`의 `ui` fixture·`Provider.calls`·`emit`·`wait_live`·`confirm_model`을 import한다.

| ID | 시나리오 | 기대 |
| --- | --- | --- |
| G13B-F-01 | emit(1) → live 성공(`stream_complete: True`) → 모델 폴더에 LICENSE 추가(terms만 바뀜) → emit(2) → tick(확인 필요로 보류) → 새 snapshot 확인 → `retry_live()`(Yes) | `calls == [0, 2000]`. 두 draft의 `stream_scope.config_key`가 같다(`digest:cpu`). `processed_chunk_ids` 2개, `resolved_origin_ns` 유지. `privacy_panel.config_key("stt", session_id=s)` 불변 |
| G13B-F-02 | 대조: terms 대신 모델 bytes를 바꿈(digest 변경) → 새 확인 → 재개 | `stream_scope.config_key`가 바뀌고 base가 없어 모든 청크를 다시 보낸다. 기대 호출 목록은 구현 계약에서 손으로 고정한다(현행 동작 기준) |

**I guard identity(2).**

| ID | 시나리오 | 기대 |
| --- | --- | --- |
| G13B-I-01 | 첫 파일 guard 직전 hook이 bundle 밖으로 `os.link`(alias) | `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY`. bundle 부모가 비고, 원본은 무손상, alias는 시험 소유로 남는다 |
| G13B-I-02 | 첫 파일 guard 직전 hook이 bundle 폴더를 옮기고 그 자리에 junction(`_winapi.CreateJunction`) | 폴더 guard가 `GUARD_IDENTITY`. 시험이 남은 target 폴더를 직접 치운다(`_remove_owned`가 junction을 따라감) |

- **HEAD 기대.** E·F·I 16행은 모두 HEAD에서 PASS해야 한다(시험만). FAIL이 나오면 제품 결함이므로 root가 원인 수정을 따로 배정한다.

### c.2 변이(필수 5, 대상은 HEAD 제품)

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MX1 | guard identity·reparse·link 대조(`_artifact_io.py:201-204`) 제거 | I-01, I-02 |
| ME-1 | 확인 모달의 기본 버튼을 Yes로 | E No(Enter) 4행 |
| ME-2 | Esc를 승인으로 처리 | E Esc 4행 |
| MF-1 | live 호출부만 결과 key에 terms를 섞음 | F-01 |
| MF-4 | 확인 갱신이 `_live_snapshots`·checkpoint를 지움 | F-01 |

선택: MF-2(재개 nonce가 base 선택을 끊음 → F-01), MF-3(G13 모델 식별자를 원격 `_execution_key`에 섞음 → F-01의 원격 key 단언).

## 2. 시간 예산과 실행 방식

- **a:** unit 10행은 합성 폴더라 수 초다. ui 2행은 기존 모듈의 world fixture를 쓴다.
- **b:** unit 4행, integration 1행(G-04)이다. child를 실제로 띄우는 행은 fake worker로 둔다.
- **c:** E 12행은 MainWindow가 필요하다. F 2행은 `ui` fixture(실제 MainWindow·DesktopRecorder, 장치 없음)를 쓴다. I 2행은 Windows 실 OS의 hardlink·junction을 쓰고, 권한 없이 만든다.
- **변이 묶음은 HEAVY다.** 단위마다 root 승인 1건씩 돌린다.
