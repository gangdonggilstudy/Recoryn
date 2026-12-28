# G-P09a a-2b1 검토 기록

- 단위: 모든 store(library, jobs, content, chunks, recording, consent, cost, credentials)가 열기 전에 app data control namespace의 key별 유지보수 control header를 확인한다. 유지보수로 잡힌 key는 MAINTENANCE_BUSY 또는 MAINTENANCE_RESUME_REQUIRED, 손상·읽기 불가 header나 쓸 수 없는 app data 위치는 닫힌 이유와 함께 MAINTENANCE_CONTROL_UNAVAILABLE이다. 시작 때 거부되면 창을 열지 않고 닫힌 메시지 뒤 exit 1이다. 작성 rcy-claude-pa, 비작성자 검토 root 하위 검토자들과 교차 모델 검토 rcy-codex05, 공개 root rcy-claude04.
- 증거: HEAVY hv1(LF·CRLF 33,644 passed, 변이 30/33, 산 셋은 AG·RG 행이 죽임). 공개 후보 교차 모델 검토(rcy-codex05)는 GF-10 사슬 끝 `ae1d14aa` 위 정확 tree에서 독립 실행 496 passed, 병합 C-1~C-3(ui/main.py 둘, recording.py 하나)이 양쪽 뜻을 보존함을 확인했고, 추록 r20의 재확인 기록이 없던 열린 점을 코드·정상 실행·보존된 변이 증거로 닫았다.
- 사슬: 부모는 GF-10 공개 commit `ae1d14aa`(그 아래 UI-STALE `7feaaf18`, WRITER `13470007`)다. UI-STALE과 GF-10의 자체 CI는 각각 3.11 shard 하나가 runner 조건의 일시 실패로 판정됐다(`decision-ci-flake-r19.json`, `-r20.json`). TRG(`1761048d`)는 자기 시험의 3.11 결함으로 사슬 꼭대기가 되지 못해(`build/test-residual-guard/decisions-r6.json`) 고친 뒤 이 commit 위에 다시 올린다. 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮겨 UI-STALE·GF-10·a-2b1을 함께 올린다.
- 사용자 경로: 유지보수 입장을 닫는 진입은 아직 사용자 경로가 없고 재개 API와 이행 facade가 공개될 때까지 시험 전용이다.
- 19파일만 `ae1d14aa` 위에 얹은 tree의 파일별 hash는 공개 준비 기록과 같다. 이 문서를 더한 commit tree는 공개 기록에 적는다.
- 원문 43개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 봉인 | `build/g-p09a/a2/seal/case-space.md` | `c813ee1af91876f2` | 26578 | hash만 | a-2 경우의 수 봉인 |
| 봉인 | `build/g-p09a/a2/seal/seal.txt` | `fc9c3b7d37edc740` | 608 | hash만 | a-2 봉인 기록 |
| 봉인 | `build/g-p09a/a2b/b1/seal-addendum-r6.md` | `0b8af98534815328` | 7276 | hash만 | 추록 r6 |
| 봉인 | `build/g-p09a/a2b/b1/seal-addendum-r7.md` | `69c1e55a5b001753` | 15866 | hash만 | 추록 r7 |
| 봉인 | `build/g-p09a/a2b/b1/seal-addendum-r8.md` | `baa581e3ba0cd459` | 11885 | hash만 | 추록 r8 |
| 봉인 | `build/g-p09a/a2b/b1/seal-addendum-r9.md` | `ceec39fc92d89b3f` | 6867 | hash만 | 추록 r9 |
| 봉인 | `build/g-p09a/a2b/b1/r2/seal-addendum-r10.md` | `2829fa71d3c6e397` | 5712 | hash만 | 추록 r10 |
| 봉인 | `build/g-p09a/a2b/b1/r3/seal-addendum-r17.md` | `407a6c2d7f907a77` | 4464 | hash만 | 추록 r17 |
| 봉인 | `build/g-p09a/a2b/b1/r3/seal-addendum-r18.md` | `fb45783462d0d3e2` | 4063 | hash만 | 추록 r18 |
| 봉인 | `build/g-p09a/a2b/b1/r3b/seal-addendum-r19.md` | `c11d4597e8a95671` | 2693 | hash만 | 추록 r19 |
| 봉인 | `build/g-p09a/a2b/b1/r3b/seal-addendum-r20.md` | `09c198258ca7d36b` | 1699 | hash만 | 추록 r20 |
| 판정 | `build/g-p09a/a2b/decisions-r1.json` | `0299c4c92f591cba` | 3202 | hash만 | r1 |
| 판정 | `build/g-p09a/a2b/decisions-r2.json` | `722abe88161a66b7` | 1805 | hash만 | r2 |
| 판정 | `build/g-p09a/a2b/decisions-r3.json` | `3bb44888a54b5a5e` | 1918 | hash만 | r3 |
| 판정 | `build/g-p09a/a2b/decisions-r4.json` | `9665e3742c8372f4` | 1565 | hash만 | r4 |
| 판정 | `build/g-p09a/a2b/decisions-r5.json` | `b0db651a7506850d` | 1947 | hash만 | r5 |
| 판정 | `build/g-p09a/a2b/decisions-r6.json` | `f05e797e640ed89b` | 586 | hash만 | r6 |
| 판정 | `build/g-p09a/a2b/decisions-r7.json` | `8415142879382141` | 3049 | hash만 | r7 |
| 판정 | `build/g-p09a/a2b/decisions-r8.json` | `c74ec061b7479aa6` | 2381 | hash만 | r8 |
| 판정 | `build/g-p09a/a2b/decisions-r9.json` | `61d71143cb40556f` | 1780 | hash만 | r9 |
| 판정 | `build/g-p09a/a2b/decisions-r10.json` | `95347d9e86beee18` | 1324 | hash만 | r10 |
| 판정 | `build/g-p09a/a2b/decisions-r11.json` | `c74c883c78eec265` | 1128 | hash만 | r11 |
| 판정 | `build/g-p09a/a2b/decisions-r12.json` | `503351461e6bdf24` | 619 | hash만 | r12 |
| 판정 | `build/g-p09a/a2b/decisions-r13.json` | `bdd74311f0066861` | 1023 | hash만 | r13 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/report.md` | `cfd1abd0bd696af2` | 10853 | 아래 원문 | b1 r1 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/r2/report.md` | `fe69f64652248b5b` | 6143 | 아래 원문 | b1 r2 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/heavy/heavy-hv1.md` | `9eda0807054512ce` | 11789 | 아래 원문 | HEAVY hv1 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/r3/report.md` | `08057bbaef521cf2` | 8743 | 아래 원문 | b1 r3 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/r3b/report.md` | `1272f32d8353b648` | 4031 | 아래 원문 | b1 r3b |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/rebase-survey/report.md` | `8275a804a4c145bf` | 7716 | 아래 원문 | 공개 준비 조사 |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/publish-notes/notes.md` | `30ced45e37d22c42` | 11940 | 아래 원문 | 공개 기록 재료 |
| 검토 | `build/g-p09a/a2b/b1-seal-check-p8/report.md` | `1ebac3a5357dba06` | 10849 | 아래 원문 | 추록 r6 봉인 확인(p8) |
| 검토 | `build/g-p09a/a2b/b1/review-root-r1/report.md` | `b9e247d001685aaa` | 4188 | 아래 원문 | 코드 검토 r1 |
| 검토 | `build/g-p09a/a2b/b1/review-root-r2/report.md` | `5d9df1b36dd5a654` | 1656 | 아래 원문 | r2 재확인 |
| 검토 | `build/g-p09a/a2b/b1/r3/review-root/review.md` | `a1731ec46eb156ea` | 4756 | 아래 원문 | r3 델타 검토 |
| 검토 | `build/g-p09a/a2b/b1/r3b/review-root/review.md` | `e232b27164bd8187` | 2456 | 아래 원문 | r3b 정리 재확인(r19까지) |
| 공개 준비 | `build/def-writer-throughput/impl/r7/report.md` | `82d6562e7e6481f8` | 4106 | hash만 | WRITER r7 보고 |
| 공개 준비 | `build/def-writer-throughput/impl/r7/candidate.diff` | `38efa23c86222ff8` | 136324 | hash만 | WRITER r7 후보 diff |
| 공개 준비 | `build/g-p09a/a2b/b1/publish-prep/work/merge-record.json` | `277fe54aed2eec08` | 5266 | hash만 | 병합 기록 |
| 공개 준비 | `build/g-p09a/a2b/b1/publish-prep/a2b1-publish.diff` | `e33b2aa970916d05` | 192242 | hash만 | a-2b1 공개 diff(main + WRITER 대비) |
| 검토 | `build/g-p09a/a2b/b1/publish-prep-r2/review-codex/review.md` | `f8d7c9f11f5f3ab7` | 10634 | 아래 원문 | 교차 모델 검토 rcy-codex05 ACCEPTABLE S3 0(r20 재확인 포함) |
| 구현·HEAVY 보고 | `build/g-p09a/a2b/b1/publish-prep-r2/report.md` | `f667731eb725d2bd` | 6021 | 아래 원문 | 공개 준비 r2(ae1d14aa 바탕, 병합 C-1~C-3) |
| 판정 | `build/g-p09a/a2b/decisions-r14.json` | `7fe49ae6a9750e08` | 836 | hash만 | Codex 검토로 공개 판정 |

- 공개 파일:
  - `src/recoryn/app/maintenance.py` `7e139ecc9c68d0b7`
  - `src/recoryn/app/recording.py` `ee592e3af45c3446`
  - `src/recoryn/content/store.py` `a1de80d8a0d926d1`
  - `src/recoryn/jobs/__init__.py` `8c2170378c41e0fa`
  - `src/recoryn/maintenance/__init__.py` `af52ee99454b94ad`
  - `src/recoryn/security/_core.py` `5088ef281a237cce`
  - `src/recoryn/security/consent.py` `c9cd95aa4333cf6a`
  - `src/recoryn/security/credentials.py` `22c847c5ad1548a4`
  - `src/recoryn/security/ledger.py` `bdb5d90707a8c933`
  - `src/recoryn/storage/_coordination.py` `48012fb4512d9f68`
  - `src/recoryn/storage/_library_db.py` `3f4b824627cf0b5f`
  - `src/recoryn/storage/chunks.py` `9f33c1e964c2f268`
  - `src/recoryn/storage/library.py` `9edc0f3822636acf`
  - `src/recoryn/ui/main.py` `64bdd5f64ea7858d`
  - `tests/conftest.py` `daf3bac161d727e5`
  - `tests/integration/test_maintenance_crash.py` `221d0f350c63acc6`
  - `tests/integration/test_migration_backup.py` `dd1aaf677d0a694a`
  - `tests/ui/test_ui_s3b_ui.py` `d4c8178cb64535d9`
  - `tests/unit/test_maintenance.py` `0da8b0ba0fe51945`

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/report.md`

**a-2b1 작성 보고(rcy-claude-pa, root 배정 r406, 판정 r413·r414·r420·r425). REVIEW_READY: 행 75 모두 구현하고 단일 모듈 실행(LF·CRLF)이 통과했다. 여러 모듈 회귀와 변이는 HEAVY 슬롯 차례다. 자기 최종 승인 아님. 비작성자 코드 검토(a-2a 검토자)가 추록 r7~r9와 R7-5를 함께 본다.**

# a-2b1 보고

## 0. 기준과 봉인

| 항목 | 값 |
|---|---|
| base | `f73b4a8a1002e5698ef54b3a252eba04d0099f49`(a-2a 공개 bytes). 공개 때 사슬 맨 위로 다시 얹는다(판정 r3 order) |
| 봉인 | a-2 봉인 `c813ee1a`, 추록 r1~r5(바꾸지 않음) |
| 추록 r6 | `0b8af985`, 2026-12-26T18:49:14Z(BQ-1~9, R6-3 일반 입장 표, HC-01~06) |
| 추록 r7 | `69c1e55a`, 19:20:50Z(control_reason, 앱 시작 출구, C0 읽기, AM 대상, BQ-7 문장, C1 trigger 공개 조건, 구현 해석) |
| 추록 r8 | `baa581e3`, 19:34:33Z(R7-3·R6-4·edge 판정, B 경계 보정, S12, S13, U2-05·09) |
| 추록 r9 | `ceec39fc`, 19:54:00Z(C2-S 규칙 = 판정 r4 안 (가), 정본 이름 대응, fixture, MAG-73) |
| 판정 | r1 `0299c4c9`, r2 `722abe88`, r3 `3bb44888`, r4 `9665e374`, a-3 r6 Q-H `99cb6e58` |

- **순서 기록:**
  - S4·S11·facade 코드는 r7 봉인보다 먼저 쓰였다(R7-8에 이탈로 적음).
  - MAG-73 guard는 r9 봉인 전에 들어갔다(번호와 행만 r9에서 봉인).
  - 그 밖의 r7·r8·r9 관련 코드는 각 봉인 뒤에 썼다. 봉인 기록 `.txt`에 봉인 시점 후보 상태가 있다.

## 1. 파일(`candidate.diff`, 19파일, 4243줄)

| 파일 | 상태 | +/- | 내용 |
|---|---|---|---|
| `storage/_coordination.py` | 수정 | +1077 | S0 backend(LockFileEx, anchor, header, 일반 입장), 권위 API(S1~S3), S11 registry·seal, S4 C1, `_control_refusal`·`_peek_control`, staging view 등록부(C2-S) |
| `app/maintenance.py` | 수정 | +255/-2 | facade trigger(`_core_factory`, `_assemble_core`, `_assemble_operating`, `_close_admission`, C2-S `_protocol_guard`), S13 `current_data`/`CurrentDataLease` |
| `maintenance/__init__.py` | 수정 | +36/-1 | `EffectKind`, `ControlReason`, `control_reason()`, domain import |
| `storage/_library_db.py` | 수정 | +35 | S12 `_observe`·`_CoordinatorObservation`·`observed()`. `snapshot`·kind·rank·`_coordinator_for` 본문 불변 |
| `storage/library.py` | 수정 | +63/-12 | 생성자 예약 자리, staging view 등록·해제, `_staging_pending_ack`(C2-S S10) |
| `storage/chunks.py`, `jobs`, `content/store.py`, `app/recording.py`, `security/consent.py`·`ledger.py`·`credentials.py` | 수정 | | 생성자 예약 자리(CT 8 constructor) |
| `security/_core.py` | 수정 | +12 | `safe_operation`이 maintenance 거부 셋을 같은 instance로 통과 |
| `ui/main.py` | 수정 | +52/-1 | R7-2 앱 시작 출구(r414 파일 집합 추가) |
| `tests/conftest.py` | 수정 | +12 | R8-2 세션 `LOCALAPPDATA` 격리(r420 파일 집합 추가) |
| `tests/ui/test_ui_s3b_ui.py` | 수정 | +21/-3 | R8-1 S3B-P03-04·05 기대 변경(r420 파일 집합 추가) |
| `tests/unit/test_maintenance.py` | 새 | +750 | S0·S1·S11·S4, CV, CF, OB, REG 6, MAG 짝 |
| `tests/integration/test_maintenance_crash.py` | 새 | +810 | CT 16, FX 5, C2-S 12, HC 11, LE 4, U2-05·09 |
| `tests/integration/test_migration_backup.py` | 수정 | +356/-1 | ID-01·04·05, B 33, b1 행 ID 대조 |

## 2. 행

| 묶음 | 수 | primary | 상태 |
|---|---|---|---|
| CT | 16 | `test_maintenance_crash.py::test_constructor_birth_linearization` | 통과 |
| FX-PC·AB·HP | 5 | `test_maintenance_crash.py` 함수 셋 | 통과 |
| B | 33 | `test_migration_backup.py::test_busy_budget_case`(action OPEN = C1 입장) | 통과 |
| ID | 3 | `test_migration_backup.py::test_constructor_physical_binding[ID-01·04·05]` | 통과 |
| REG | 6 | `unit/test_maintenance.py::test_registration_completion_binding` | 통과 |
| C2-S | 12 | `test_maintenance_crash.py::test_root_protocol_refusal`(r9) | 통과 |
| **합(분모)** | **75** | | **75 통과** |

- **분모 밖 보강:**
  - HC-01~09·07R·07E(11)
  - CV-01~05, CF-01, OB-01~05, LE-01~04
  - U2-05·U2-09
- **C2-S가 행마다 단언하는 것(R9-2):**
  - facade 결과(S10은 `MAINTENANCE_BUSY`, 나머지는 `MAINTENANCE_RESUME_REQUIRED`+`QUARANTINED`)
  - seal·header·C1·pending 0
  - 원본 snapshot과 protocol 파일의 이름·bytes 불변
  - 같은 상태에서 `verify_deletion_history(fresh=True)`가 BASE 그대로 `UNAVAILABLE`, 그 뒤에도 파일 불변
  - 원인 귀속 양성 대조: 파일 없을 때 C1 성공. S10은 actor 완료 뒤 C1 성공
- **MAG 짝**(변이는 HEAVY 차례):

| MAG | guard | 잡는 시험 |
|---|---|---|
| MAG-30~49 | 10 API × instance·identity. b1 18/20(`_publish_lease_completion` 2는 a-2b2) | `test_s1_forged_or_old_epoch_objects_grant_nothing`(6 API), `test_mag_reserve_prepare_commit_instance_and_identity`(3 API) |
| MAG-50~56 | nonce·ticket 7. b1 6/7(publish는 a-2b2) | `test_s1_wrong_nonce_is_refused`(3), `test_mag_tickets_are_used_once`(3) |
| MAG-57 | 원인 바꿔 싣기 | HC-01·02·04·05·08·09, 단위 header 표 |
| MAG-58 | C0 읽기가 namespace를 만듦 | CV-01 |
| MAG-59 | `run()` 출구가 다시 올림 | HC-07·07R·07E |
| MAG-60 | lease close 이중·복사 | LE-03 |
| MAG-72 | `control_reason` 읽기가 하위 타입·args 불일치에도 값을 줌 | `test_control_reason_reads_only_the_exact_refusal` |
| MAG-73 | `_revalidate_use` 재사용 guard(r9 R9-4) | `test_mag_tickets_are_used_once[revalidate]` |
| C2.M05·M06(정본 후보) | guard의 ATOMIC 이름 거르기, S10 판정의 instance·nonce 검사(r9 R9-5) | C2-S01·07, C2-S11·12 |

## 3. 실행(단일 모듈만, 시작마다 커밋 여유 확인)

- 모두 `f73b4a8a` + 후보, `-W error::ResourceWarning`이다.
- 실행기 `tools/run.py`가 tree마다 `LOCALAPPDATA`를 실행 tmp로 바꾼다(도구 격리). 그 위에서 conftest fixture가 세션 basetemp로 다시 바꾼다(CF-01).
- 커밋 여유는 7.5~9.7 GB였고, 3 GB 미만은 0이었다.
- 최종 후보 기준이다(C2-S, ChunkWriter·CredentialService birth 순서 수정 뒤).

| 모듈 | LF | CRLF | 정적(ruff check·format·mypy, tree 기준) |
|---|---|---|---|
| `unit/test_maintenance.py` | 48 | 48 | 0·0·0 |
| `integration/test_maintenance_crash.py` | 50 | 50 | 0·0·0 |
| `integration/test_migration_backup.py` | 264 | 264 | 0·0·0 |
| `ui/test_ui_s3b_ui.py`(r8 뒤) | 22 | 22 | 0·0·0 |
| `unit/test_storage.py` | 94 | 94 | 0·0·0 |
| `unit/test_secret_lifetime.py` | 335 | | |
| `integration/test_append_fencing.py` | 185 | | |
| `unit/test_cost_cap.py`(r7 뒤) | 377 | | |

- **그 전 단계 단일 실행:** jobs 79, security 76, content 103, track_health 384
- **HEAVY 차례(미실행):**
  - 여러 모듈 회귀 전체(LF·CRLF)
  - 변이(MAG-30~60·57~59·72·73, 정본 CTID·FX·C2.M05·M06·GS05.REG-M01~M05)
  - r7 이후 `_coordination`·Library 변경이 생성자 모듈 전체에 주는 영향은 그 회귀로 확인한다.

## 4. 구현 중 찾아 고친 결함

| 결함 | 결과 | 고침 |
|---|---|---|
| `CostLedger` 기존 v2 분기가 `try` 안 `return`으로 `_birth_finish`를 건너뜀 | 예약 pending 잔류, 참여자 0, C1 늘 BUSY | `if/else`(`executescript` bytes는 BASE와 같음) |
| `ChunkWriter`가 BASE 인자 검증 전에 birth를 엶 | 잘못된 이름에서 예약이 남아 다음 호출이 `MAINTENANCE_BUSY`(BASE `test_storage::test_path_and_hardlink_defenses` 실패로 발견) | birth를 인자 처리 뒤·첫 파일 효과 앞으로, finish 실패면 닫음 |
| `CredentialService` birth와 finish 사이의 속성 읽기 | 실패 시 같은 누수 가능(예방) | birth를 필드 설정 뒤로, finish 실패면 닫음 |
| seal이 디렉터리 key의 참여자를 `[]`로 조회 | KeyError(CT·FX 21건) | `.get(key, ())` |
| `_finish_effect`가 BIRTH 아닌 effect에도 참여자를 다시 등록 | epoch 전진, seal stale | BIRTH 때 한 번 |
| `_revalidate_use` 재사용 guard 없음 | lock 없는 use 발급 | `used` 표시(MAG-73) |
| facade SQLITE 경계가 읽기 전용 읽기 | 쓰기 잠금 보유자를 못 봄 | `BEGIN IMMEDIATE`(대기 0) + `ROLLBACK` 탐지(R8-5) |
| 존재하는 조상 없는 birth 경로 | control 거부로 BASE와 달랐음 | `FileNotFoundError`(R7-8) |
| header 쓰기 오용 | control 거부로 보고 | `MAINTENANCE_AUTHORITY_INVALID`(R7-1) |

## 5. 이탈·검토 질문

- **B 시험 oracle:** before snapshot을 peer가 lock 파일을 열기 전에 찍고, `-shm`(공유 메모리 색인)은 비교에서 뺀다.
- **a-2a 시험 영향:**
  - `test_constructor_physical_binding`에 `ids`를 주어 a-2a ID-02·03 node id가 `[G09a-X-ID-02]`·`[G09a-X-ID-03]`이 된다(정본 node와 같아짐).
  - a-2a 행 대조는 b1 행을 `A2B1_ROWS`로 빼고 그대로 186·digest를 확인한다. b1 행은 `test_a2b1_row_ids_match_the_seal`이 대조한다.
- **C2-S S11·S12 fixture:** BASE에 공개 생성 경로가 없다. 그래서 살아 있는 Library의 `_staged_files`에 `_stage_intent`와 같은 tuple을 둔다(r9 R9-3).
- **`_staging_pending_ack`의 lock:** lock 없이 RAM을 읽는다(dict·set 단일 조회). guard는 C0 관측이고, 실제 배제는 C1 X·drain이 맡는다.
- **private 의존:** facade가 `recoryn.security._core.Coordinator`(private)를 import한다. 공개 export가 필요한지 검토자 질문이다.
- **SECURITY 경계 잔여:** 다른 process의 `.security-lock` 파일 byte는 facade 경계가 보지 않는다(R8-5).
- **SQLITE 탐지:** 참여자가 열려 있지 않은 WAL DB라면 `-wal`·`-shm`을 잠깐 만들 수 있다. 원본 bytes는 불변이다.
- **B의 `_TRY_SLICE`:** 시험이 0.25로 바꿔 fake clock을 정확한 2진 값으로 만든다. 제품 값은 0.005다.

## 6. 공개 기록(root)

- **R8-1:** `LOCALAPPDATA` 없음·빈 값에서 앱은 창 대신 닫힌 원인 대화상자를 띄우고 1로 끝난다(드문 환경의 동작 변경). `docs/testing/ui-s3-ab-cases.md:74-75`의 글은 b1이 바꾸지 않았다.
- **R7-7:** C1 trigger는 a-2b2·a-3 공개 전 사용자 경로 노출 0이다. `_close_admission`·`_core_factory`·`_assemble_core`의 src 호출자는 0(시험만)이다. S13 `current_data`도 src 호출자가 0이고 C1 trigger를 부르지 않는다.
- **R7-2:** GF-14 후보와 같은 `run()`을 고친다(통합 때 except 둘).
- **R7-5:** 검토 때 확인한다(판정 r4 process).

## 7. 정리

- 실행 tree TEMP `recoryn-pa-a2b1-runs`는 마지막 실행 뒤 지운다. 실행 기록은 `runs/`에 있다.
- 앞서 정리 대상으로 적은 a-2a 판독 보조 파일 둘(`pa-g09.md`, `pa-schema.py`)은 위치를 몰라 그대로 두었다(판정 r4 note: build 아래 재귀 검색 금지).
- `sha256.txt`는 후보 파일, `candidate.diff`, 추록 r6~r9, C2-S 판정 요청, `design-s4-s11.md`, 이 보고의 해시다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/r2/report.md`

**a-2b1 r2 작성 보고(rcy-claude-pa, root 판정 r429). 코드 검토 r1(S2 1·S3 6)을 추록 r10 규칙대로 반영했다. 단일 모듈 실행(LF·CRLF)이 통과했다. 자기 최종 승인 아님. 같은 검토자가 다시 확인한다.**

# a-2b1 r2 보고

## 0. 기준

| 항목 | 값 |
|---|---|
| base | `f73b4a8a1002e5698ef54b3a252eba04d0099f49` |
| 출발 | b1 후보(report `cfd1abd0`)의 복사 |
| 검토 | `build/g-p09a/a2b/b1/review-root-r1/report.md` `b9e247d0` |
| 판정 | `build/g-p09a/a2b/decisions-r5.json` `b0db651a` |
| 추록 r10 | `seal-addendum-r10.md` `2829fa71`, 2026-12-26T20:20:54Z. 봉인 때 r2 후보는 b1 후보와 같았다(봉인 기록 `.txt`). 그 뒤 모든 r2 코드를 썼다 |
| 산출 | `candidate/`, `candidate.diff`(base → r2, 19파일, 4475줄), `r1-to-r2.diff`(b1 → r2, 3파일, 431줄), `sha256.txt`, `runs/` |

## 1. 지적별 반영

| ID | 반영 | 자리 | 시험 |
|---|---|---|---|
| **S2-1** | 단일 예약 자리를 대상 없는 birth(`target_key is None`)에만 건다. 기존 대상은 예약마다 등록부 항목(자리 + nonce)을 가지고 use를 공유한다. 항목 key는 등록 때 예약에 저장하므로, 생성 파일 결속이 key를 바꾸지 않는다. pending 예약의 C1 차단은 그대로다 | `_reserve_birth`, `_forget_birth`, `_BirthReservation.pending` | BT-01~03(ChunkWriter·JobStore·ContentStore): 첫 생성자를 `effect.before_first`에서 멈춘 채 두 번째가 기다림 없이 열림, 참여자 +2·epoch +2. ID-04(대상 없음 두 번째 BUSY)는 그대로 통과 |
| S3-1 | `_Anchor` 생성은 비Windows면 `msvcrt` import 전에 `NAMESPACE_UNAVAILABLE`이다 | `_Anchor.__init__` | 플랫폼을 바꿔 끼우고 `sys.modules["msvcrt"] = None` → 닫힌 거부(ImportError 아님) |
| S3-2 | HC-05 읽기 연결을 `closing`으로 닫는다. S0 자식 process에 tree `src`를 `PYTHONPATH`로 준다 | 시험 둘 | 모든 실행 log의 Warning 0 |
| S3-3 | 손 literal golden: 고정 key `(1234, 5678, DB)`의 `encoded()` bytes·anchor 이름, 고정 header의 integrity·파일 bytes | 단위 GL-01·02 | 값은 제품 코드 없이 형식 정의로 따로 계산했다 |
| S3-4 | FX node를 정본대로 한다: `test_peer_birth_anchor_linearization[G09a-X-FX-PC-01A/01B]`, `test_committed_freeze_header_pending[G09a-X-FX-HP-01]`. b1 행 감사 `test_a2b1_rows_match_the_seal`이 세 모듈 collect-only로 75행 전부(CT 16, FX 5, C2-S 12, REG 6, ID 3, B 33)를 literal 대조한다 | 시험 | 감사 1 |
| S3-5 | 사용자 영향을 공개 기록에 적는다(§3) | 보고 | — |
| S3-6 | `_ByteLock.release`는 unlock 실패에도 계수를 내리고 마지막 handle을 닫는다(`finally`). `_release_all`은 모두 놓은 뒤 첫 예외를 올린다 | `_ByteLock.release`, `_release_all` | RL-01: 첫 unlock 실패 주입 → 두 번째도 해제, anchor handle 0, 다시 X 획득 가능, 예외 1회 |
| R7-5 | store 층 code 셋은 정본 AM 대상이다(root 목록, R10-3) | 추록 | — |

- **스스로 찾은 시험 결함:** b1 시험 네 곳이 `monkeypatch.undo()`를 썼다.
  - 위치: 단위 S1 위조 시험, `old_issuer_call`, HP-01, C2-S finally
  - 문제: undo는 `control` fixture의 `LOCALAPPDATA`까지 되돌린다. 그래서 그 뒤의 읽기가 시험별 namespace가 아니라 세션 namespace를 봤다. HP-01의 "generation 미초기화" 단언은 빈 namespace에서 통과하고 있었다.
  - 고침: 바꾼 속성 하나만 원래 값으로 되돌린다. 고친 뒤 그 단언들이 실제 namespace에서 통과한다.
  - a-2a 시험 `test_migration_backup.py:1308`의 undo는 control fixture를 쓰지 않아 영향이 없다.

## 2. 실행(단일 모듈만, 시작마다 커밋 여유 확인, 7.2~7.5 GB)

- `f73b4a8a` + r2 후보, `-W error::ResourceWarning`이다.
- 실행기는 `tools/run.py`(TMPROOT `recoryn-pa-a2b1r2-runs`)다.

| 모듈 | LF | CRLF | 정적(ruff check·format·mypy, tree 기준) |
|---|---|---|---|
| `unit/test_maintenance.py` | 52 | 52 | 0·0·0 |
| `integration/test_maintenance_crash.py` | 54 | 54 | 0·0·0 |
| `integration/test_migration_backup.py` | 264 | 264 | |
| `unit/test_storage.py` | 94 | | |
| `integration/test_append_fencing.py` | 185 | | |
| `integration/test_track_health.py` | 384 | | |

- 경고: 모든 실행 log에서 Warning 0(HC-05 ResourceWarning 해소)
- **HEAVY 차례(미실행):**
  - 여러 모듈 회귀 LF·CRLF
  - 변이: b1 목록 + MAG-74(단일 자리 재적용) + MAG-75(`_release_all` 첫 예외에서 멈춤)

## 3. 공개 기록에 더할 사용자 영향(R10-4, S3-5)

- **anchor 파일 누적:** control namespace(`%LOCALAPPDATA%\Recoryn\control\v1`)의 anchor 파일은 GC가 0이다. 열어 본 DB·디렉터리 key마다 빈 파일 하나가 남는다.
- **열기 비용:** 생성자 열기가 약 1 ms 늘었다(검토 probe: Library 6.05 → 7.05 ms, JobStore 2.23 → 3.03 ms).
- **junction:** `LOCALAPPDATA` 경로에 junction·reparse가 있으면 모든 store가 `NAMESPACE_UNAVAILABLE`이다(앱은 R7-2 시작 출구로 끝남).
- **시작 출구 없는 거부:** MainWindow가 여는 `ConsentStore`·`CostLedger.open_for_ui`의 security 거부는 시작 출구가 없다.
  - a-2b1만 공개된 동안은 도달 0이다(header `CLOSED`가 생길 길 없음, 손상·환경 거부는 Library에서 먼저 끝남).
  - a-3·b 입력이다.
- **이미 적은 것(b1 보고 §6):** S3B 동작 변경, C1 trigger 노출 0, GF-14 `run()` 겹침

## 4. 공개 겹침(판정 r5 publish_overlap)

- `library.py`: c95dab89와 충돌 0
- `ui/main.py`: hunk 둘(둘 다 남김)
- WRITER가 먼저이고, 그 뒤 a-2b1을 다시 얹을 때 `recording.py` hunk를 맞춘다(`_writer_load`를 `_birth_open` 앞으로).
- r2는 이 세 파일을 b1에서 바꾸지 않았다(`r1-to-r2.diff`는 `_coordination.py`와 시험 둘뿐).

## 5. 정리

- 실행 tree TEMP `recoryn-pa-a2b1r2-runs`는 보고 뒤 지운다. 실행 기록은 `runs/`에 있다.
- `sha256.txt`는 r2 후보 파일, `candidate.diff`, 추록 r10(md·txt)의 해시다. 이 보고와 `r1-to-r2.diff`의 해시는 보고 메시지에 적는다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/heavy/heavy-hv1.md`

**a-2b1 r2 HEAVY 보고 hv1(rcy-claude-pa, root 슬롯 r450, 판정 decisions-r6 `f05e797e`). 자기 최종 승인 아님. 검토와 판정은 root와 a-2b 검토자 몫이다.**

# a-2b1 r2 HEAVY hv1

## 1. 결론

| 항목 | 결과 |
|---|---|
| LF 회귀(전체 suite 186 파일, 13 묶음) | 33644 passed, failures·errors·skipped 0 |
| CRLF 정확 tree QA(= CRLF 회귀) | 33644 passed, failures·errors·skipped 0. ruff 0, mypy 0, coverage 관문 통과 |
| 변이 33 | **KILLED 30, SURVIVED 3**(MAG-32·33·34). PARTIAL·INVALID 0 |
| 자원 | 시작 관문 59번 모두 바로 통과(대기 0), 실행 중 멈춤 0, 단계 사이 자기 잔여 프로세스 0 |

- 세 생존은 제품 결함이 아니다. 봉인 죽일 행이 그 guard 부분만 따로 시험하지 못한다(§4).
- 보강 행을 b1 r3 델타에 넣을지는 root가 판정한다(§4.3).

## 2. 정확 tree

- **기준:** `git archive f8a73fdf`(archive sha256 `41f05988…3df323`, 621 파일)
- **후보:** `heavy/candidate/`, 19 파일, manifest sha256 `f3a6de71…058b25`
  - 18 파일은 b1 r2 후보(`b1/r2/candidate`)와 byte가 같다.
  - `storage/library.py`만 `git merge-file`로 3-way(base f73b4a8a, ours b1 r2, theirs f8a73fdf TPOST)를 했고 충돌은 0이었다.
  - `ui/main.py`는 b1 r2 bytes다. 그 파일은 f73b4a8a와 f8a73fdf가 같다(GF-14는 아직 main이 아니다).
- **회귀 집합:** `work/regression.json`(`6d3eae25`)
  - 전체 186 파일을 돌렸다.
  - 봉인 38, a2a-r3 추가 7, b1 후보 시험 4가 모두 그 안에 든다(도구가 부분집합임을 단언한다).
  - 영향 importer는 148이다. 바뀐 모듈 14를 import하지 않는 38 파일도 함께 돌렸다.
  - 묶음: `work/batches-full.json`(`aae8de8a`)
- **실행 조건:** 기준 실행기 `tools/run.py`(`94147940`). tree마다 `LOCALAPPDATA`를 실행 tmp로 바꾸고 `-W error::ResourceWarning`을 쓴다.

## 3. 회귀와 QA

### 3.1 LF 회귀(`runs/hv-reg-lf`, 2026-12-26T22:18Z~23:22Z, 3871 s)

- 정적: ruff check 0, ruff format 0(298 파일), mypy 0(106 파일)

| 묶음 | 시험 | 초 | 최저 커밋 여유 GiB |
|---|---|---|---|
| unit-1 | 1574 | 43 | 8.77 |
| unit-2 | 2051 | 75 | 9.37 |
| unit-3 | 3335 | 99 | 8.77 |
| integration-1 | 3588 | 570 | 8.49 |
| integration-2 | 487 | 666 | 5.54 |
| integration-3 | 1345 | 268 | 5.41 |
| integration-4 | 1678 | 1207 | 6.42 |
| property-1 | 13449 | 106 | 7.28 |
| property-2 | 1097 | 218 | 6.96 |
| ui-1 | 2837 | 246 | 6.37 |
| ui-2 | 966 | 143 | 6.25 |
| ui-3 | 675 | 123 | 6.78 |
| e2e-contract-release | 562 | 38 | 6.68 |
| **합계** | **33644** | | |

### 3.2 CRLF 정확 tree QA(`runs/hv-qa-crlf`, 23:24Z~00:36Z, 4315 s)

- **CRLF 변환:** 557 파일
- **CI 핵심 단계:**
  - ruff check 0, ruff format 0(298 파일), mypy 0(`src/recoryn scripts packaging`, 106 파일)
  - pytest는 묶음마다 coverage를 이어 붙였다.
  - `coverage report --fail-under=85`는 종료 0(TOTAL 93%)이고, `scripts/check_coverage.py`도 종료 0이다.
- **CRLF 회귀를 겸함:** 같은 13 묶음, 같은 186 파일을 돌렸다. 회귀를 따로 한 번 더 돌리지 않은 것은 root에 미리 알린 합침이다.

| 묶음 | 시험 | 초 | 최저 커밋 여유 GiB |
|---|---|---|---|
| unit-1 | 1574 | 51 | 6.99 |
| unit-2 | 2051 | 92 | 7.55 |
| unit-3 | 3335 | 156 | 6.67 |
| integration-1 | 3588 | 640 | 6.59 |
| integration-2 | 487 | 676 | 6.39 |
| integration-3 | 1345 | 279 | 6.75 |
| integration-4 | 1678 | 1310 | 6.55 |
| property-1 | 13449 | 129 | 7.66 |
| property-2 | 1097 | 260 | 7.25 |
| ui-1 | 2837 | 281 | 7.26 |
| ui-2 | 966 | 166 | 7.37 |
| ui-3 | 675 | 146 | 7.41 |
| e2e-contract-release | 562 | 60 | 6.84 |
| **합계** | **33644** | | |

- `check_coverage.py`:

| 범위 | line(기준) | branch(기준) |
|---|---|---|
| domain | 99.18%(95) | 97.89%(90) |
| capture | 99.73%(95) | 98.29%(90) |
| jobs | 97.01%(95) | 92.18%(90) |
| storage | 95.77%(95) | 90.63%(90) |
| security | 97.13%(95) | 92.80%(90) |
| content | 97.19%(95) | 95.17%(90) |
| all | 94.44%(85) | 88.48%(80) |

## 4. 변이(`runs/hv-m-*`, 23:23Z~23:25Z)

- **규칙:** 변이 하나씩, LF 정확 tree에서 봉인 죽일 행만 돌린다. KILLED는 봉인 행 전부 실패이고 errors 0이다. 행이 일부만 실패하면 PARTIAL, 모두 통과하면 SURVIVED, 오류·누락·시간 초과는 INVALID다.
- **적용 확인:** 실행기가 변이 범위가 파일에 정확히 한 번 나올 때만 적용한다. 33개 모두 적용됐다.

### 4.1 판정

| 변이 | 결함 | 봉인 죽일 행 | 판정 |
|---|---|---|---|
| MAG-30·31 | `_reserve_birth` instance·identity | `test_mag_reserve_prepare_commit_instance_and_identity` | KILLED·KILLED |
| **MAG-32·33** | `_acquire_use` instance·identity | `test_s1_forged_or_old_epoch_objects_grant_nothing[acquire]` | **SURVIVED·SURVIVED** |
| **MAG-34**·35 | `_revalidate_use` instance·identity | `…[revalidate]` | **SURVIVED**·KILLED |
| MAG-36·37 | `_admit_effect` | `…[admit]` | KILLED·KILLED |
| MAG-38·39 | `_validate_fast` | `…[validate]` | KILLED·KILLED |
| MAG-40·41 | `_finish_effect` | `…[finish]` | KILLED·KILLED |
| MAG-42·43 | `_close_use` | `…[close]` | KILLED·KILLED |
| MAG-44~47 | `_prepare_freeze`·`_commit_c1` | `test_mag_reserve_prepare_commit_instance_and_identity` | KILLED ×4 |
| MAG-50·52 | ticket 한 번 쓰기(acquire·admit) | `test_mag_tickets_are_used_once[acquire·admit]` | KILLED·KILLED |
| MAG-53·54·55 | nonce(validate·finish·close) | `test_s1_wrong_nonce_is_refused[…]` | KILLED ×3 |
| MAG-57 | 원인 바꿔 싣기 | `test_control_header_effect[HC-01·08·04]` | KILLED |
| MAG-58 | C0 읽기가 namespace를 만듦 | CV-01 | KILLED |
| MAG-59 | `run()` 출구가 다시 올림 | HC-07 | KILLED |
| MAG-60 | lease close 이중·복사 | LE-03 | KILLED |
| MAG-72 | `control_reason` 하위 타입·args | `test_control_reason_reads_only_the_exact_refusal` | KILLED |
| MAG-73(= MAG-51) | `_revalidate_use` 재사용 | `test_mag_tickets_are_used_once[revalidate]` | KILLED |
| MAG-74 | 단일 자리 재적용 | `test_shared_existing_target_birth[BT-01·02·03]` | KILLED |
| MAG-75 | `_release_all`이 첫 예외에서 멈춤 | `test_release_all_keeps_releasing_after_an_unlock_failure` | KILLED |
| C2.M05 | guard의 ATOMIC 이름 거르기 | C2-S01·S07 | KILLED |
| C2.M06 | S10 판정의 instance·nonce 검사 | C2-S11·S12 | KILLED |

- **변이 모양(MAG-30~47):** 짝수는 instance 부분을 뺀다. 그러면 객체 자기 issuer의 발급 목록만 보고, 지금 root epoch의 issuer인지는 보지 않는다. 홀수는 identity 부분을 뺀다. 그러면 `issuer is _issuer`만 보고, 발급 목록 소속은 보지 않는다(같은 필드 복사가 통과한다).
- **세지 않은 것:**
  - MAG-51은 MAG-73과 같은 변이(DEDUP)다.
  - MAG-48·49·56(`_publish_lease_completion`)은 a-2b2 몫이다.
- **만들지 않은 것(열린 사항, 이미 root에 알림):** 정본 CTID 11, FX 5, GS05.REG-M01~M05. 정본 문서에 이름표만 있고 정의가 없어 만들 수 없었다.

### 4.2 세 생존의 원인(제품 bytes는 원래 guard로 거부한다)

- **MAG-32·33(`_acquire_use`):**
  - 행이 쓰는 reservation은 `birth_of`가 이미 acquire해서 state가 `USED`다. 같은 필드 복사(`dataclasses.replace`)도 `USED`를 물려받는다.
  - 그래서 두 변이 모두 guard를 지난 뒤 `state != "RESERVED"` 검사에서 같은 `AUTHORITY_INVALID`로 거부된다. state 검사가 guard 결손을 가린다.
- **MAG-34(`_revalidate_use` instance 빠짐):**
  - 옛 epoch 경우에 행이 `_PreparedUse(reservation.issuer, "n", reservation, [])`를 새로 만든다. 그 객체는 옛 issuer에게도 발급된 적이 없다.
  - 그래서 "자기 issuer 발급 목록" 검사만 남은 변이도 이를 거부한다. 진짜로 발급된 옛 epoch 객체가 아니어서 instance 결손을 가르지 못한다.
- **MAG-35는 KILLED다.** 같은 행의 위조 경우가 지금 issuer를 단 미발급 객체여서 identity만 남은 변이를 통과해 bind까지 가고, 그래서 행이 실패한다.

### 4.3 보강 제안(root 판정 필요, 아직 쓰지 않음)

- 아래 세 행을 `tests/unit/test_maintenance.py`에 더한다. 제품 bytes는 바꾸지 않는다.

  | 행 | 입력 | 기대(제품) | 죽일 변이 |
  |---|---|---|---|
  | AG-01 | 아직 `RESERVED`인 새 reservation의 같은 필드 복사로 `_acquire_use` | `AUTHORITY_INVALID`, byte를 잡지 않음, 원본은 여전히 `RESERVED` | MAG-33 |
  | AG-02 | `RESERVED` reservation을 만든 뒤 `_issuer`를 새 epoch로 바꾸고 `_acquire_use` | `AUTHORITY_INVALID`, byte를 잡지 않음 | MAG-32 |
  | RG-01 | reserve·acquire로 진짜 발급된 `_PreparedUse`를 만든 뒤 `_issuer`를 새 epoch로 바꾸고 `_revalidate_use` | `AUTHORITY_INVALID`, bind 없음. 행이 잡은 use byte를 직접 놓는다 | MAG-34 |

- **제안 자리:** b1 r3 델타(시험만). 코드 전에 추록 r18로 봉인한다.
  - b2 r2는 `test_maintenance.py`를 3-way로 맞춰 같은 행을 싣는다.
  - MAG-32·33·34 재실행은 다음 슬롯 차례에 a-2b2 HEAVY와 MAG-91과 함께 한다(지금 r2 제품에서 세 행이 통과함은 단일 실행 차례에 확인).
- **대안:** a-2b2 후보에서만 고치고 b1 공개 기록에 "MAG-32·33·34 봉인 행 약함, a-2b2에서 보강"을 적는다.

## 5. 자원(L34)

| 단계 | 시작 관문 | 관문 최저 GiB | 실행 중 최저 GiB | 대기 | 멈춤 |
|---|---|---|---|---|---|
| LF 회귀 | 13 | 6.45 | 5.41 | 0 | 0 |
| 변이 | 33 | 7.44 | 7.44 | 0 | 0 |
| CRLF QA | 13 | 7.11 | 6.39 | 0 | 0 |

- **관문 규칙:** 시작은 commit 여유 3 GiB 이상일 때만 했다(아니면 30초마다 다시 본다). 실행 중에는 10초마다 보고 2 GiB 미만이면 그 tree를 멈추게 했다. 실행기 lock으로 한 번에 하나만 돌았다.
- **단계 사이 잔여 검사(`runs/stages.jsonl`):** after-lf, after-mutants, after-qa 모두 자기 잔여 0이고 멈춘 것 0이다.
  - **수동 기록 한 줄(일탈):** 변이 단계가 도는지 보려고 `probe-now`를 손으로 한 번 돌렸다. 그때 found [7124, 35112]는 돌고 있던 변이 실행기 자신이었고 멈추지 않았다.
- **끝난 뒤:**
  - 남은 python 프로세스는 모두 다른 작업의 것이었다(watchdog, def-ci-flake-r18 등). 자기 것은 0이다.
  - TEMP `recoryn-pa-b1heavy-runs`는 비어 있어 지웠다.

## 6. 도구(sha256)

| 파일 | sha256 |
|---|---|
| `tools/run.py` | `941479403a0bf19d01ea87eaf1fe04b00c8aebdf366811bf7f8713e2a21e8ba3` |
| `tools/heavy_tree.py` | `4609aecf2fd5b15bf36f594864acd69bca7e06a93bcc8f0d8f6e174606ef9554` |
| `tools/mutants.py` | `cd25a3b00b987a3eb237e86a9cd494135a9511089e86cc2080efdf58058d2a54` |
| `tools/make_mutants.py` | `8251a23097f14dbc90260473d68e7c5040b0e0cac3dbf30627fc3489125fd267` |
| `tools/make_c2_mutants.py` | `ac3064970dd34b580e26b85a60a3b93fe6c62f4055b4f50d1c0d85e781410d26` |
| `tools/plan_regression.py` | `ac0fd62469aaa61273f529f277aa5769e4ca200819e41ee7bbfcf7a5e5b1acb8` |
| `tools/leftovers.py` | `69829158ae22165cdd17fee4b41eb6905af69417729ed2137b5d54e40c7a0194` |
| `tools/chain.sh` | `b6409026346fc0869fe762ac78ff80e295cace18deaa020216bc860688bf4119` |

## 7. 다음(root 판정 r465대로)

1. HEAVY 슬롯을 반납한다(다음은 p9).
2. 단일 실행을 한 번에 하나씩, 시작마다 커밋 여유를 확인하고 한다.
   - b1 r3: crash LF·CRLF(정적 포함), unit maintenance, migration_backup. 옛 코드(`b1/r3/oldcode`)로 U2-12C 실패를 기록한다.
   - b2 r2: 영향 모듈 LF·CRLF.
3. §4.3 판정에 따라 추록 r18을 봉인하고 행을 쓴다.
4. MAG-91과 a-2b2 HEAVY(+ §4.3이면 MAG-32·33·34)는 다음 슬롯 차례에 한다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/r3/report.md`

**a-2b1 r3 델타 보고(rcy-claude-pa, root 판정 r465 = decisions-r9 `61d71143`, r509 = decisions-r10 `95347d9e`). 자기 최종 승인 아님. 재확인은 a-2b 검토자, 판정은 root 몫이다.**

# a-2b1 r3 델타

## 1. 요약

- **결함:** a-2b1 r2의 `_close_admission`(C1 trigger)이 Library root를 쥔 채 security Coordinator를 만들고(경로 검사 = I/O) security lock을 기다렸다. 이는 U2-12(I-10b, root 보유 중 RAM만) 위반이다.
- **수정:** 추록 r16 R16-5 / r17 R17-1의 방식 그대로다.
  - security Coordinator는 root 밖에서 먼저 만든다.
  - root와 모든 security lock을 시도마다 try-only로 함께 잡는다. 하나라도 실패하면 모두 놓고 공유 잔여 안에서 다시 시도한다.
  - 결과 코드는 같다(`MAINTENANCE_BUSY`).
- **시험:** U2-12를 경합 행으로 강화했다. U2-12L(peer가 root를 쥠)과 U2-12C(다른 holder가 `library.sqlite`의 security lock을 쥠)다.
- **옛 코드 확인:** b1 r2 제품 bytes에서 U2-12C가 실패함을 기록했다(§4).
- **보강 행(판정 r10, 추록 r18):** HEAVY hv1에서 살아남은 MAG-32·33·34를 하나씩 겨누는 AG-01·AG-02·RG-01을 더했다(시험만, §3.2).
- **실행:** 단일 실행 9개가 모두 기대대로 끝났다. 정적 검사 0, 자기 잔여 프로세스 0.

## 2. 산출

| 파일 | sha256 |
|---|---|
| `seal-addendum-r17.md`(봉인 2026-12-26T22:55:16Z, 코드 전) | `407a6c2d7f907a771cedeb273ca1199459e78965d45483aaea90330989ff3f61` |
| `seal-addendum-r17.txt` | `57cab9b939dfb798e7ae09bd7b1a78119813ecc15e707421e5e6173f3caceadd` |
| `seal-addendum-r18.md`(봉인 2026-12-27T01:06:41Z, 행 코드 전) | `fb45783462d0d3e218fd065407358145b4af7e610dc0c7fcf864f45d6af5ef12` |
| `seal-addendum-r18.txt` | `90d73ac009221957cb32f9cb288fadbb3940a287dfc0e8496b3378941f4db8a6` |
| `r2-to-r3.diff`(237줄, b1 r2 후보 → r3 후보) | `49bf0790c86c0579073ab0dc80a2b82ccb7c76bf7f5a1792ce0237a454c39298` |
| `candidate/`(19 파일 manifest) | `6ac9082ca66639e79446c7e2b0155c6d9a45ce1f3b2c2801ed97318007a29087` |
| `candidate/src/recoryn/app/maintenance.py` | `7e139ecc9c68d0b71a8f373defba05a98218fb272f63b3bc1832b1c04760461d` |
| `candidate/tests/integration/test_maintenance_crash.py` | `221d0f350c63acc6cc2c888b982005c8a294d4442f11891e397e62dc3f65c88c` |
| `candidate/tests/unit/test_maintenance.py` | `a93db541d244e2cff2a518aca7bf49990b0b2bb65997a965420894c0f0dd69ea` |
| `oldcode/`(b1 r2 제품 + r3 crash 시험, 19 파일 manifest) | `33736609a06ab3bb8398e56e5ea16153f642c7d6bc1a6dce29ec5f90c867dd8a` |

- **바뀐 파일은 셋이다.** 나머지 16 파일은 b1 r2 후보와 byte가 같다.
- `r2-to-r3.diff`의 앞 166줄(제품과 crash 시험)은 보강 행 전의 diff와 byte가 같다.

| 파일 | 줄 | 내용 |
|---|---|---|
| `src/recoryn/app/maintenance.py` | +21 −7 | `_close_admission`의 cut latch 획득(`take_cut_latches`) |
| `tests/integration/test_maintenance_crash.py` | +119 | `_FixedBudget`, `_open_layout`, `test_u2_root_hold_is_ram_only[U2-12L, U2-12C]` |
| `tests/unit/test_maintenance.py` | +62 | `_refusal`, `_use_free`, `test_mag_guard_isolated[AG-01, AG-02, RG-01]` |

## 3. 행

### 3.1 U2-12(추록 r17 R17-1)

- **관측:** 시험이 `sqlite3.connect`, `c._write_header`, `c._read_header`, `security_core.Coordinator.__init__`, `c._backend_wait`를 감싼다. C1 trigger thread가 root mutex를 쥔 동안 이것들이 불리면 기록한다.
- **흐름:**
  1. 첫 C1 시도는 고정 예산(`now` 7000, wait는 시계만 민다)으로 한다. 기대는 `MAINTENANCE_BUSY`, 예산 끝(≥ 7010), root 아래 사건 0, 동결 없음, root 놓임이다.
  2. holder를 놓고 다시 C1을 시도한다. 기대는 성공, root 아래 사건 0, 두 header가 `("CLOSED", 1)`이다. 그 뒤 해제한다.

| 행 | holder | r3 후보 | 옛 코드(b1 r2 제품) |
|---|---|---|---|
| U2-12L | peer가 root를 쥠 | 통과 | 통과(기준 행) |
| U2-12C | 다른 holder가 `library.sqlite` security lock을 쥠 | 통과 | **실패**: `under_root`에 2002건(첫 건 `security-path`, 다음 `wait` …) |

### 3.2 guard 부분 격리(추록 r18, 판정 r10)

- **primary:** `tests/unit/test_maintenance.py::test_mag_guard_isolated`
- **원칙:** 각 경우에 아직 쓸 수 있는 진짜 객체를 쓴다. 그래야 state·used 검사가 guard 결손을 가리지 않는다.
  - 기대는 모두 `AUTHORITY_INVALID`이고 부수 효과는 0이다.
  - 끝에서는 원래 issuer에서 같은 원본으로 acquire → revalidate → admit → `_abort_birth`까지 정상 진행하고 정리한다.
  - 변이가 권한을 잘못 주면(반환값이 생기면) `_refusal`이 그 객체가 잡은 lock을 먼저 놓고 `("GRANTED",)`를 돌려준다. 그래서 행은 실패로 끝나고 오류는 0이다.

| 행 | 입력 | 제품 기대(통과) | 겨누는 변이 |
|---|---|---|---|
| AG-01 | `RESERVED`인 reservation의 같은 필드 복사로 `_acquire_use` | INVALID, 원본은 `RESERVED`, db key USE S 0 | MAG-33 |
| AG-02 | `RESERVED` reservation을 만든 뒤 issuer를 새 epoch로 바꾸고 `_acquire_use` | INVALID, `RESERVED`, USE S 0 | MAG-32 |
| RG-01 | 진짜 발급된 `_PreparedUse`를 만든 뒤 issuer를 새 epoch로 바꾸고 `_revalidate_use` | INVALID, `used` 거짓, locks 그대로(bind 0) | MAG-34 |

- **죽일 행 교체(r18 R18-2):** MAG-32 → AG-02, MAG-33 → AG-01, MAG-34 → RG-01. 전의 `…grant_nothing[acquire·revalidate]`는 회귀 행으로 남는다(MAG-35는 그대로 `[revalidate]`).
- **변이 재실행:** pA의 다음 슬롯 차례에 a-2b2 HEAVY, MAG-91과 함께 한다(판정 r10). 지금은 제품이 세 행을 통과하는 것만 확인했다.

## 4. 실행(단일, 한 번에 하나, `tools/singles.py`)

- **조건:** 기준 `f73b4a8a`(archive `e3a91101`)에 후보를 얹었다. 모두 `-W error::ResourceWarning`이다.
- **관문:** 시작마다 커밋 여유를 확인했다(7.1~8.7 GiB, 대기 0). 실행이 끝날 때마다 자기 잔여 python 프로세스는 0이었다. 기록은 `runs/singles.jsonl`에 있다.

| 실행 | 모듈 | EOL | 결과 | 정적(ruff check·format·mypy) |
|---|---|---|---|---|
| `r3-crash-lf` | `integration/test_maintenance_crash.py` | LF | 56 passed | 0·0·0(106 파일) |
| `r3-crash-crlf` | 같음 | CRLF(555 파일) | 56 passed | 0·0·0 |
| `r3-old-u212` | `…::test_u2_root_hold_is_ram_only`, `--candidate oldcode` | LF | U2-12L 통과, **U2-12C 실패**(기대대로) | |
| `r3-unit-lf` | `unit/test_maintenance.py` | LF | 52 passed | |
| `r3-unit-crlf` | 같음 | CRLF | 52 passed | |
| `r3-mb-lf` | `integration/test_migration_backup.py` | LF | 264 passed | |
| `r3-mb-crlf` | 같음 | CRLF | 264 passed | |
| `r3-static-r18` | 정적만(보강 행 뒤) | LF | | 0·0·0 |
| `r3-unit-r18-lf` | `unit/test_maintenance.py`(보강 행 포함) | LF | 55 passed(AG-01·AG-02·RG-01 포함) | |
| `r3-unit-r18-crlf` | 같음 | CRLF | 55 passed | |

- **영향 모듈:** `app/maintenance.py`를 import하는 시험은 위 셋뿐이고, root가 준 목록과 같다. 보강 행은 시험만 바꿔 unit maintenance만 다시 돌렸다.
- **HEAVY 근거:** 나머지 바이트(b1 r2)의 근거는 `heavy/heavy-hv1.md`(`9eda0807`)다.
  - LF 회귀와 CRLF QA는 모두 33644 passed다.
  - 변이는 KILLED 30, SURVIVED 3(MAG-32·33·34, 봉인 행 약함)이다. 판정 r10대로 보강 행을 더했다(§3.2).
- **MAG-91**(옛 모양, root를 쥔 채 security polling)은 U2-12C와 b2 U2-11이 잡는다. 다음 슬롯 차례에 a-2b2 HEAVY와 함께 돌린다.

## 5. 공개 기록(동작 변경)

- C1 trigger(유지관리 진입)는 Library root를 쥔 채 기다리거나 I/O를 하지 않는다.
- security lock이 경합하면 root를 놓고 공유 잔여 안에서 다시 시도한다. 잔여가 끝나면 전과 같이 `MAINTENANCE_BUSY`다.
- 사용자에게 보이는 결과 코드와 문구는 바뀌지 않는다.
- 경합 중에는 시도 사이에 root를 놓으므로 다른 root 사용자(녹음 등록, 읽기)가 그 사이에 root를 얻을 수 있다. 이것을 직접 재는 행은 없고, U2-12C는 root 아래 사건 0만 본다.

## 6. 일탈과 열린 것

- **재귀 검색 일탈:** importer를 찾으려고 `b1/r3/candidate` 아래에서 재귀 Grep을 한 번 했다(build/ 재귀 검색 금지 위반). 결과는 §4의 세 모듈이다.
- **MAG-32·33·34 재실행:** 다음 슬롯 차례에 한다(열림).
- **b2 r2:** 이 델타 위로 재기반했다(추록 r17 R17-2).
  - `app/maintenance.py`는 b1 r3와 byte가 같고, U2-12 행은 이 델타의 것만 남는다.
  - 보강 행은 `git merge-file`(ours b2 r2, base b1 r2, theirs b1 r3)로 충돌 없이 실었다. b2 unit LF·CRLF는 각 73 passed다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/r3b/report.md`

**a-2b1 r3b 정리 델타 보고(rcy-claude-pa, root 판정 r517 = decisions-r11 `c74c883c`, 배정 r522). b1 r3 검토 S3-1(`b1/r3/review-root/review.md` `a1731ec4`)과 MAG-35 번짐을 고친다. 시험만 바꾸고 제품 bytes는 0 변경이다. 자기 최종 승인 아님. 재확인은 a-2b 검토자다.**

# a-2b1 r3b 정리 델타

- **판 기록:** 이 보고는 r20까지 반영한 r3b다. r19만 반영한 앞판(보고 `d9e7fa41`, 후보 manifest `0195529d`)은 대체됐다. 검토는 지금 판으로 해 주기 바란다.

## 1. 바꾼 것(시험 `tests/unit/test_maintenance.py`만)

| 추록 | 봉인 | 바꾼 것 |
|---|---|---|
| r19 | `seal-addendum-r19.md` `c11d4597`, 2026-12-27T01:33:08Z | `test_mag_guard_isolated`(AG-01·AG-02·RG-01) 본문을 `try/finally`로 감쌌다. `finally`는 issuer를 되돌리고, 묶이지 않은 prepared lock을 놓고, `_abort_birth`를 언제나 부른다 |
| r20 | `seal-addendum-r20.md` `09c19825`, 01:38:33Z(root r522) | 기존 b1 r2 행 `test_s1_forged_or_old_epoch_objects_grant_nothing`(6 param)도 같은 꼴로 바꿨다(아래) |

- **r20의 바뀐 점:**
  - 위조·옛 epoch 호출을 `pytest.raises` 대신 `_refusal`로 받는다. 기대는 같다(`ValidationError`, args == INVALID).
  - `_refusal`은 잘못 주어진 `_EffectPermit`도 돌려준다(새 갈래 하나).
  - 본문은 `try/finally`다. 정상 경로의 끝은 그대로 `_abort_birth(reservation, use, permit)` 한 번이다.
  - 실패 경로(변이)에서만 permit, use, reservation을 따로 정리하고, 변이가 이미 놓은 부분의 예외는 삼킨다.
- 행 정의·입력·기대와 MAG-30~43의 봉인 죽일 행·KILLED 판정은 바뀌지 않는다.
- **크기:** `r3-to-r3b.diff` 155줄(+70 −53). 제품 파일과 다른 시험은 b1 r3와 byte가 같다(19 파일 중 18).

## 2. 실행(단일 모듈, 한 번에 하나, 시작마다 커밋 여유 확인)

| 실행 | 결과 |
|---|---|
| `r3b-r20-unit-lf`(정적 포함) | 55 passed. ruff check·format 0, mypy 0 |
| `r3b-r20-unit-crlf` | 55 passed |
| `r3b-r20-mut-MAG-32`·`33`·`34` | 각 1 failed: `test_mag_guard_isolated[AG-02]`·`[AG-01]`·`[RG-01]`만 |
| `r3b-r20-mut-MAG-35` | 1 failed: `…grant_nothing[revalidate]`만(r19 판에서는 11 failed) |
| `r3b-r20-mut-MAG-36`~`43` | 각 1 failed: 그 변이의 봉인 행(`[admit]`·`[validate]`·`[finish]`·`[close]`)만 |
| `r3b-r20-mut-MAG-30`·`31` | 각 2 failed: 봉인 행 `test_mag_reserve_prepare_commit_instance_and_identity` + `test_release_all_keeps_releasing_after_an_unlock_failure`(§3) |

- 변이는 HEAVY 정의 JSON 그대로 적용했다(`b1/heavy/mutants/`). unit 모듈 전체를 돌렸다.
- 모든 실행에서 errors 0, 자기 잔여 프로세스 0이었다.
- **S3-1과 MAG-35 확인:** MAG-32~43 아래에서 GS05-REG 6행과 `test_release_all_…`은 통과한다. 실패는 그 변이의 봉인 행 하나로 좁혀졌다.

## 3. 남은 번짐 하나(이번 델타 밖, 기록)

- MAG-30·31(`_reserve_birth` guard) 아래에서는 기존 b1 r2 행 `test_mag_reserve_prepare_commit_instance_and_identity`가 실패하면서 `test_release_all_…` 한 행으로 번진다.
- 같은 원인(실패 행이 정리에 닿지 않음)으로 보인다. 그 행은 r522 범위 밖이라 고치지 않았다.
- KILLED 판정(봉인 행만 돌림)에는 영향이 없다. 고칠지는 root가 정한다.

## 4. 산출

| 파일 | sha256 |
|---|---|
| `seal-addendum-r19.md` | `c11d4597e8a9567166cb26d64b81ca6c7345d2a1e4139566c4094e1dc3524d43` |
| `seal-addendum-r20.md` | `09c198258ca7d36b388f228f50a3cb0b0e98ff9e7915230228ce7bb8fd3a9e13` |
| `candidate/`(19 파일 manifest) | `4a7ca0ed86e964379bcf702a37da7484338be4af4ad26017b14d0c006fd82b93` |
| 그 밖(txt 기록, diff, 시험 파일, 도구) | `sha256.txt` |

- 실행 기록은 `runs/`(`singles.jsonl`)에 있다.
- 실행기 `tools/run.py`(STAGE b1/r3b, TMPROOT `recoryn-pa-a2b1r3b-runs`), 계획 `tools/plan-singles.json`·`plan-singles-r20.json`, diff 도구 `tools/delta_diff.py`

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/rebase-survey/report.md`

**a-2b1 r3b 공개 준비 조사(rcy-claude-pa, root 배정 r522). 새 main `5ff8dd44` 위 3-way 병합 시험과, 공개 순서 WRITER → {UI-STALE, a-2b1} → a-2b2에서 겹치는 파일·줄을 정리한다. 작업 폴더 안 scratch만 썼고 git 쓰기는 0이다. 자기 최종 승인 아님.**

# a-2b1 r3b 공개 준비 조사

## 1. 결론

| 단계 | 결과 |
|---|---|
| a-2b1 r3b → main `5ff8dd44` | 19 파일 가운데 17은 main이 기준 이후 바꾸지 않아 그대로 얹힌다. `storage/library.py`는 3-way 충돌 0이다(TPOST·GF-14와 합쳐짐). **`ui/main.py`는 GF-14와 2곳 충돌**이다 |
| WRITER r6 → main | 21 파일 충돌 0 |
| UI-STALE r2 → main + WRITER | 6 파일 충돌 0 |
| a-2b1 r3b → main + WRITER(+ UI-STALE) | **`app/recording.py` 1곳(WRITER)** + `ui/main.py` 2곳(GF-14). UI-STALE과는 충돌 0 |
| 두 순서(W → U → A, W → A → U) | 최종 tree가 byte까지 같다. UI-STALE과 a-2b1의 순서는 결과에 영향이 없다 |
| 제안 풀이 뒤 정적 검사 | main + a-2b1, main + WRITER + UI-STALE + a-2b1 두 tree 모두 ruff check 0, ruff format 0(302 파일), mypy 0(109 파일) |

- 충돌 셋은 모두 "같은 자리에 양쪽이 각자 더함" 꼴이다. "둘 다 둔다"로 풀리고, 판정 r6의 "GF-14 위, ui/main.py 두 hunk, keep both"와 같다(§4).

## 2. 기준

| 단위 | 후보 | 기준 |
|---|---|---|
| a-2b1 r3b | `build/g-p09a/a2b/b1/r3b/candidate`(19, 추록 r20까지, manifest `4a7ca0ed`) | `f73b4a8a` |
| WRITER r6 | `build/def-writer-throughput/impl/r6/candidate`(21) | `1c919eb`(main 사슬) |
| UI-STALE r2 | `build/ui-stale-warning/impl/r2/candidate`(6) | `c95dab89` + WRITER r5 21 파일(`writer-r5-files.txt`) |
| main | `5ff8dd44`(사슬 착지: `f8a73fd` → `b3178bf` → `c049ba0` → `1c919eb` GF-14 → `5ff8dd4`) | |

- **UI-STALE 기준의 WRITER 몫:** WRITER r6의 제품 4 파일은 r5와 byte가 같다(21 가운데 16 같음, 다른 5는 WRITER 시험·문서로 UI-STALE이 싣지 않음). 그래서 `status.py` 기준으로 WRITER r6 bytes를 쓰고, r5 목록 hash와 같음을 단언했다.
- **줄끝:** 세 후보 모두 LF다.

## 3. 겹치는 파일·줄(main `5ff8dd44` 좌표)

- 범위는 바뀐 main 줄(시작–끝)이다. `[n, n−1]`은 n행 앞에 삽입이라는 뜻이다. "가까움"은 3줄 안이다.
- UI-STALE은 main + WRITER 좌표인데, WRITER가 손대지 않은 파일(`ui/main.py`)에서는 main과 같다.

| 파일 | 단위 | a-2b1 hunk(자리) | 상대 hunk(자리) | 가까운 쌍 | 병합 |
|---|---|---|---|---|---|
| `src/recoryn/app/recording.py` | A·W | `[38,37]` import, **`[349,355]` `__init__`**, `[1622,1621]` `join_writer` | W: `[16,15]`·`[20,19]`·`[59,58]` 모듈, `[254,253]` `_copy_track`, **`[349,348]` `__init__`**, `[484,483]` `health_snapshot`, `[843,842]` `_begin_epoch`, `[1269]`~`[1285,1299]` `_consume` | **`__init__` 349행 1쌍** | **충돌 1** |
| `src/recoryn/storage/chunks.py` | A·W | `[17,16]` 모듈, `[406,405]` `__init__`, `[603]`·`[607,606]` `_release`, `[676,675]` `abort` | W: `[10,9]`·`[46,45]` 모듈, `[423]`·`[424]` `append`, `[439,443]`~`[491,495]` `_append` | 없음(가장 가까운 것: A 406 ↔ W 423, 17줄) | 충돌 0 |
| `src/recoryn/ui/main.py` | A·U(+ main GF-14) | `[71,70]` import, `[2071]`·`[2073]` `_show_root_rejection` 자리(start 거부 helper), `[2081]`·`[2085]` `run` | U: `[67,66]` import, `[116,115]` `_resolution`, `[1640,1641]` `_supersede` | 없음(import 71 ↔ 67, 4줄) | U와 충돌 0. **GF-14(main)와 충돌 2** |
| `src/recoryn/app/status.py` | W·U | (a-2b1 없음) | W: `track_health_lines`·`storage_backlog_lines`. U: 모듈 2곳, `failure_text` | U가 WRITER 위 기준이라 따로 셈 | 충돌 0 |
| `src/recoryn/storage/library.py` | A(+ main) | a-2b1 변경 | main: `f8a73fd` TPOST, `1c919eb` GF-14 | | 충돌 0 |

- 시험·문서 파일은 세 단위 사이에 겹치지 않는다. a-2b1 시험 5개는 WRITER·UI-STALE 목록에 없다.

## 4. 충돌 지점과 제안 풀이(scratch에만 적용, `tools/resolve.py`)

| # | 파일 | 양쪽 | 풀이 |
|---|---|---|---|
| C-1 | `ui/main.py` 시작 거부 helper(`run` 앞) | a-2b1: `_CONTROL_START_TEXT`, `_control_start_text`, `_show_control_refusal` / GF-14: `_show_root_rejection` | 둘 다 둔다. 두 helper 본문은 같은 한 줄(`QMessageBox.critical(None, "Recoryn", text)`)이고, 각자 함수로 남긴다 |
| C-2 | `ui/main.py` `run()`의 `Library(...)` except | a-2b1: `except StateConflict`(control 거부 글, 아니면 다시 올림) / GF-14: `except StorageRootRejected` | 둘 다 둔다. GF-14 절을 앞에 둔다(루트 검사 → 유지보수 거부, A2 AQ-01 순서). `StorageRootRejected`는 `ValidationError` 하위형이고 `StateConflict`와 따로여서 순서가 결과를 바꾸지 않는다. 두 절 모두 `return 1` |
| C-3 | `app/recording.py` `RecordingService.__init__` | WRITER: `self._writer_load = _WriterLoad()`를 `create_session` 앞에 / a-2b1: `create_session`~등록을 birth scope(`_birth_open`·`_birth_finish`, 실패 시 `_retire_resource`)로 감쌈 + `_retire_resource` 메서드 | WRITER 한 줄을 a-2b1 블록 앞에 둔다(예외 경로 밖의 속성 초기화) |

- **풀이 tree의 파일 hash(앞 16):**

  | tree | 파일 | hash |
  |---|---|---|
  | main + a-2b1 | `ui/main.py` | `226381ac6efed20d` |
  | main + a-2b1 | `storage/library.py` | `9edc0f3822636acf` |
  | 전체(W → U → A) | `app/recording.py` | `ee592e3af45c3446` |
  | 전체(W → U → A) | `ui/main.py` | `64bdd5f64ea7858d` |
  | 전체(W → U → A) | `storage/chunks.py` | `9f33c1e964c2f268` |

  나머지는 `resolve.json`에 있다.
- **정적:** 두 풀이 tree 모두 ruff check 0, ruff format 0, mypy 0이다(`resolve.json`).

## 5. 공개 때 주의

- **HEAVY 근거와의 차이:** a-2b1 HEAVY hv1은 `f8a73fdf` + 3-way `library.py`(TPOST) 위였다. 그 뒤 GF-14(`1c919eb`)가 `library.py`·`ui/main.py`·`cli.py`·`storage/_safe.py`를 바꿨다.
  - `library.py`는 충돌 없이 합쳐지지만, GF-14와 함께 도는 a-2b1 줄은 HEAVY로 돈 적이 없다.
  - `ui/main.py`는 C-1·C-2 풀이가 새 코드다.
  - 공개 tree에서 영향 단일 모듈(crash, unit maintenance, migration_backup, ui s3b, gf14 sync root 단위, WRITER 쪽 recording·chunks 모듈)을 한 번씩 돌리기를 권한다. 이번 조사는 정적 검사까지다(pytest 0).
- **WRITER가 먼저 공개되면:** a-2b1은 C-3 한 줄만 손으로 풀면 된다. `chunks.py`는 자동으로 합쳐진다.
- **UI-STALE과 a-2b1:** 서로 충돌이 없고 순서도 결과에 영향이 없다. 다만 `ui/main.py` import 줄이 4줄 간격으로 가깝다.
- **a-2b2(뒤):** 이번 범위 밖이다. a-2b2 r2b는 `app/recording.py`·`chunks.py`·`library.py`를 더 바꾸므로, WRITER 공개 뒤 같은 조사를 한 번 더 해야 한다.

## 6. 산출(`build/g-p09a/a2b/b1/rebase-survey/`)

| 파일 | 내용 |
|---|---|
| `tools/survey.py` | 병합 흉내·겹침 계산(읽기 전용 git, `git merge-file -p` on scratch) |
| `tools/resolve.py` | C-1~C-3 풀이 규칙(모르는 충돌은 단언 실패) + 풀이 tree 정적 검사 |
| `survey.json` | 단계별 파일 결과·충돌 구역·겹침 hunk |
| `resolve.json` | 풀이 tree 파일 hash·정적 결과 |
| `work/merge/<단계>/…` | 단계별 병합 결과(충돌 표시 포함, 판독용) |
| (지움) `work/tree-A`, `work/tree-WUA` | 풀이 tree(각 43 MB scratch). 정적 검사 뒤 지웠고 `tools/resolve.py`로 다시 만든다 |
| `sha256.txt` | 위 도구·결과의 sha256 |

- git은 `--no-optional-locks show/archive/rev-parse`와 `merge-file -p`(stdout)만 썼다. index·ref·작업 트리 쓰기는 0이다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/publish-notes/notes.md`

**a-2b1 공개 기록 초안(rcy-claude-pa, root 판정 r529 = `build/g-p09a/a2b/decisions-r13.json` `bdd74311`). root가 만들 검토 기록 문서의 머리말 재료다. 자기 최종 승인 아님.**

# G-P09a a-2b1 공개 기록 재료

## 0. 한 줄 요약

- **무엇:** Recoryn의 저장소들이 열릴 때마다 "지금 유지보수 중인지"를 확인하는 바탕(유지보수 control)과, 유지보수가 데이터를 잠그는 첫 단계(C1)의 권위 코드다.
- **공개 대상:** a-2b1 r3b 후보. 공개 때는 WRITER 착지 뒤의 main 위로 기록된 세 풀이대로 병합한다(판정 r13).
- **사용자 경로:** 유지보수를 실제로 시작하는 길(C1 trigger)은 아직 열리지 않는다. a-2b2와 a-3가 공개될 때까지 사용자 경로에서 닿지 않는다(§3).

## 1. 동작 변경(번호·한 줄)

| # | 바뀐 것 | 근거 |
|---|---|---|
| 1 | 저장소 8종(Library, JobStore, ContentStore, ChunkWriter, RecordingService, ConsentStore, CostLedger, CredentialService)이 열릴 때 유지보수 control 상태를 먼저 본다 | 추록 r6 R6-3, 판정 r1 BQ-1·2 |
| 2 | control 상태가 손상됐거나, 읽을 수 없거나, 앱 데이터 위치(LOCALAPPDATA)를 쓸 수 없으면 그 저장소는 열리지 않는다. 오류는 `StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")`이고, 원인은 `control_reason()`으로 읽는다(HEADER_CORRUPT·HEADER_UNREADABLE·NAMESPACE_UNAVAILABLE) | 추록 r7, 판정 r2 S2-2 |
| 3 | 끝나지 않은 유지보수가 있으면 `MAINTENANCE_RESUME_REQUIRED`, 다른 유지보수가 진행 중이면 `MAINTENANCE_BUSY`로 열리지 않는다 | 추록 r6 R6-3 |
| 4 | 앱 시작 때 Library가 위 이유로 열리지 않으면, 창 없이 원인을 적은 대화상자를 띄우고 종료 코드 1로 끝난다 | 추록 r7 R7-2, 행 HC-07 |
| 5 | LOCALAPPDATA가 없거나 비어 있는 드문 환경에서 앱은 창 대신 4번 대화상자로 끝난다. 전에는 창이 떴다(UI 행 S3B-P03-04·05의 기대가 바뀜) | 판정 r3 R7-3, 추록 r8 R8-1 |
| 6 | 저장소를 열 때마다 `%LOCALAPPDATA%\Recoryn\control\v1` 아래에 작은 anchor 파일이 생긴다(열어 본 DB·폴더마다 빈 파일 하나) | 판정 r1 BQ-1, r2 보고 §3 |
| 7 | 아직 없는 같은 파일을 두 곳에서 동시에 처음 만들면 한쪽만 진행하고 다른 쪽은 `MAINTENANCE_BUSY`다. 대소문자만 다른 경로도 같은 파일로 본다. 이미 있는 파일은 여러 저장소가 함께 연다 | 판정 r1 BQ-4, 판정 r5 S2-1, 행 CT·ID-01·BT-01~03 |
| 8 | 보안 저장소의 작업 감싸개(`safe_operation`)는 유지보수 거부를 바꾸지 않고 같은 예외 그대로 올린다 | b1 보고 §1 |
| 9 | 유지보수 진입(C1 trigger)은 Library root를 쥔 채 기다리거나 디스크를 읽지 않는다. 보안 잠금이 경합하면 root를 놓고 남은 시간 안에서 다시 시도한다. 결과 코드는 같다 | 추록 r17, b1 r3 |

- **시험만 바뀐 것(사용자 영향 없음):**
  - 시험 세션이 실제 LOCALAPPDATA를 건드리지 않도록 `tests/conftest.py`가 세션마다 임시 폴더를 쓴다(R6-4).
  - a-2a 시험 node ID 둘(`G09a-X-ID-02·03`)이 정본 node 이름과 같아졌다.

## 2. 사용자 영향

- **anchor 파일이 쌓인다:** 6번의 빈 파일은 지우는 기능(GC)이 없다. 열어 본 DB·폴더 수만큼 남는다.
- **여는 시간이 조금 는다:** 저장소를 열 때 약 1 ms 늘었다(검토 측정: Library 6.05 → 7.05 ms, JobStore 2.23 → 3.03 ms).
- **LOCALAPPDATA에 junction이 있으면:** 그 경로에 junction이나 reparse point가 있으면 모든 저장소가 열리지 않는다(NAMESPACE_UNAVAILABLE). 앱은 4번 대화상자로 끝난다.
- **LOCALAPPDATA가 없으면:** 5번처럼 앱이 창을 띄우지 않고 끝난다.
- **아직 닿지 않는 것:** 동의·비용 저장소(`ConsentStore`·`CostLedger.open_for_ui`)가 유지보수로 거부될 때는 시작 출구가 없다. a-2b1만 공개된 동안은 그 상태가 생길 길이 없어 닿지 않는다(a-3·b 몫).

## 3. 공개 조건

- **C1 trigger 노출 0:** `_close_admission`·`_core_factory`·`_assemble_core`와 S13 `current_data`의 제품 호출자는 0이다(시험만). a-2b2(재개 API)와 a-3가 공개될 때까지 사용자 경로에 두지 않는다(판정 r2 O-1, 추록 r7 R7-7).
- **병합:** WRITER 착지 뒤의 main 위로, 조사(`b1/rebase-survey/report.md` `8275a804`)가 기록한 세 풀이로 병합한다.
  - `ui/main.py`: 시작 거부 helper 둘(a-2b1과 GF-14)을 모두 두고, except는 GF-14 절을 앞에 둔다.
  - `app/recording.py`: WRITER의 `_writer_load` 한 줄을 a-2b1 블록 앞에 둔다.
- **공개 전 실행:** GF-14와 함께 도는 a-2b1 줄은 HEAVY에서 돈 적이 없다. 그래서 공개 tree에서 영향 단일 모듈을 LF·CRLF로 한 번씩 돌린다(판정 r13).

## 4. 남은 위험

| 위험 | 크기 | 대응·상태 |
|---|---|---|
| 공개 tree(GF-14 + WRITER와 합친 것)는 HEAVY 회귀 밖이다 | 중 | 판정 r13: 공개 tree 영향 단일 모듈 LF·CRLF. 조사 단계의 풀이 tree는 정적 검사만 통과했다 |
| C1 trigger 수정(r3, `_close_admission`)은 HEAVY 뒤의 제품 변경이다 | 낮음 | r3 단일 실행 crash·unit·migration_backup LF·CRLF 통과, 옛 코드에서 U2-12C 실패 확인. 사용자 경로 노출 0. MAG-91은 a-2b2 HEAVY 차례 |
| anchor 파일 GC 0 | 낮음 | 기록(사용자 영향). 정리 기능은 뒤 단위 몫 |
| facade가 private `recoryn.security._core.Coordinator`를 import한다 | 낮음 | b1 보고 §5 검토 질문으로 남음 |
| 다른 process의 `.security-lock` 파일 byte는 facade 경계가 보지 않는다 | 낮음 | 추록 r8 R8-5 기록. C1 trigger 노출 0 동안 닿지 않음 |
| SQLite 쓰기 잠금 탐지가 참여자 없는 WAL DB에서 `-wal`·`-shm`을 잠깐 만들 수 있다(원본 bytes는 그대로) | 낮음 | C1 trigger 경로에서만, 노출 0 |
| 저장소 층 거부 code의 정본 글 | 낮음 | CANON-AM-G09 r2가 `:825`에 `MAINTENANCE_CONTROL_UNAVAILABLE`을 넣는다(공개 확정, `build/canon-am-g09/decisions-r2.json` `256a3ba6`). 판정 r5 R7-5의 저장소 층 셋(`MAINTENANCE_RESUME_REQUIRED`(StateConflict), `MAINTENANCE_AUTHORITY_INVALID`, `MAINTENANCE_CONTROL_UNAVAILABLE` + `control_reason`) 가운데 `MAINTENANCE_AUTHORITY_INVALID`와 저장소 층 StateConflict 꼴은 아직 정본 AM 묶음에 없다 |
| 정본 변이 CTID 11·FX 5·GS05.REG-M01~05는 만들지 못했다 | 낮음 | 정본에 이름만 있고 정의가 없다(HEAVY hv1 보고 §4.1) |
| MAG-30·31 아래에서 기존 행 실패가 `test_release_all_…` 한 행으로 번진다 | 낮음 | KILLED 판정에는 영향이 없고 귀속만 흐려진다(r3b 보고 §3) |
| 추록 r20(기존 행 정리)은 아직 재확인 전이다 | 낮음 | a-2b 검토자 재확인 대기 |

## 5. 봉인 행과 추록

- **봉인:** a-2 경우의 수 봉인 `build/g-p09a/a2/seal/case-space.md` `c813ee1a`(봉인 기록 `seal.txt` `fc9c3b7d`)
- **a-2b1 분모 75행(모두 통과):**

  | 묶음 | 수 | primary |
  |---|---|---|
  | B | 33 | `tests/integration/test_migration_backup.py::test_busy_budget_case` |
  | CT | 16 | `tests/integration/test_maintenance_crash.py::test_constructor_birth_linearization` |
  | C2-S | 12 | `…test_maintenance_crash.py::test_root_protocol_refusal` |
  | REG | 6 | `tests/unit/test_maintenance.py::test_registration_completion_binding` |
  | FX(PC·AB·HP) | 5 | `…test_maintenance_crash.py` 함수 셋 |
  | ID | 3 | `…test_migration_backup.py::test_constructor_physical_binding[ID-01·04·05]` |

- **분모 밖 보강:** HC 11(01~09·07R·07E), CV-01~05, CF-01, OB-01~05, LE-01~04, U2-05·09, BT-01~03, RL-01, GL-01·02, U2-12L·C, AG-01·AG-02·RG-01, MAG 짝 시험
- **추록(a-2b1 몫, sha256 앞 16):**

  | 추록 | hash | 봉인(UTC) | 내용 |
  |---|---|---|---|
  | r6 | `0b8af98534815328` | 2026-12-26 18:49:14 | BQ-1~9, 일반 입장 표(R6-3), HC-01~06 |
  | r7 | `69c1e55a5b001753` | 19:20:50 | `control_reason`, 앱 시작 출구, C0 읽기, AM 대상, C1 trigger 공개 조건 |
  | r8 | `baa581e3ba0cd459` | 19:34:33 | LOCALAPPDATA 규칙(R7-3), 시험 격리(R6-4), S12·S13, U2-05·09 |
  | r9 | `ceec39fc92d89b3f` | 19:54:00 | C2-S 규칙, 정본 이름 대응, MAG-73 |
  | r10 | `2829fa71d3c6e397` | 20:20:54 | 검토 r1 반영(단일 자리는 없는 대상만, 손 literal golden, `_release_all`) |
  | r17 | `407a6c2d7f907a77` | 22:55:16 | `_close_admission` root 보유 중 대기 제거, U2-12 경합 행 |
  | r18 | `fb45783462d0d3e2` | 2026-12-27 01:06:41 | MAG-32·33·34 보강 행 AG-01·AG-02·RG-01 |
  | r19 | `c11d4597e8a95671` | 01:33:08 | 새 행의 실패 쪽 정리(try/finally) |
  | r20 | `09c198258ca7d36b` | 01:38:33 | 기존 행 `…grant_nothing`의 실패 쪽 정리 |

  - r11~r16은 a-2b2 몫이다.

## 6. HEAVY 근거

| 근거 | 내용 |
|---|---|
| hv1(`b1/heavy/heavy-hv1.md` `9eda0807`, b1 r2 bytes on `f8a73fdf` + `library.py` TPOST 3-way) | LF 회귀 186 파일 33644 passed. CRLF 정확 tree QA 33644 passed(ruff·mypy 0, coverage 관문 통과). 변이 33 중 KILLED 30, SURVIVED 3(MAG-32·33·34, 봉인 행이 guard를 따로 시험하지 못함) |
| r18 보강 확인(`b1/r3/review-root/review.md` `a1731ec4`) | 검토자가 HEAVY 정의 JSON 그대로 MAG-32·33·34를 돌렸고, AG-02·AG-01·RG-01에서 죽었다 |
| r3b 재확인(`b1/r3b/review-root/review.md` `e232b271`) | MAG-32 → AG-02만, MAG-33 → AG-01만, MAG-34 → RG-01만 실패한다. errors 0, GS05-REG 번짐 해소 |
| r20 실행(`b1/r3b/report.md` `1272f32d`) | MAG-32~43 각각 그 변이의 봉인 행 하나만 실패한다. unit LF·CRLF 55 passed |
| r3 단일 실행(`b1/r3/report.md` `08057bba`) | crash 56, unit 55, migration_backup 264 passed(LF·CRLF). 옛 코드에서 U2-12C 실패 |

- 다음 슬롯의 a-2b2 HEAVY에서 MAG-91과 MAG-32~34를 다시 확인한다.

## 7. 검토 이력(D06 같은 모델 비작성자 검토, 최종 승인 아님)

| 단계 | 검토자 | 판정 | 기록 hash | root 판정 |
|---|---|---|---|---|
| 추록 r6 봉인 확인 | p8(rcy-claude-p8) | CHANGES_REQUESTED S2 2·S3 3 | `b1-seal-check-p8/report.md` `1ebac3a5` | r2 `722abe88` |
| 코드 검토 r1 | a-2a 검토자(root 하위) | CHANGES_REQUESTED S2 1·S3 6 | `b1/review-root-r1/report.md` `b9e247d0` | r5 `b0db651a` |
| r2 재확인 | 같은 검토자 | ACCEPTABLE S3 0 | `b1/review-root-r2/report.md` `5d9df1b3` | r6 `f05e797e`(HEAVY 다음) |
| HEAVY hv1 | (작성자 실행) | KILLED 30 / SURVIVED 3 | `b1/heavy/heavy-hv1.md` `9eda0807` | r10 `95347d9e`(보강 행) |
| r3 델타 | a-2b 검토자 `a002977e0ced27b01` | ACCEPTABLE S3 1 | `b1/r3/review-root/review.md` `a1731ec4` | r11 `c74c883c` |
| r3b 정리 | 같은 검토자 | ACCEPTABLE S3 0 | `b1/r3b/review-root/review.md` `e232b271` | r12 `50335146` |
| 공개 준비 조사 | (작성자 조사) | 충돌 셋, keep both | `b1/rebase-survey/report.md` `8275a804` | r13 `bdd74311` |
| r20 | a-2b 검토자 | **대기** | | |

- **그 밖의 판정:**

  | 판정 | hash | 내용 |
  |---|---|---|
  | r1 | `0299c4c9` | BQ-1~9, 범위 나눔 |
  | r3 | `3bb44888` | LOCALAPPDATA 규칙, 시험 격리 |
  | r4 | `9665e374` | C2-S 규칙 |
  | r7 | `84151428` | a-2b2 판정(B2Q-5: b1 r2 bytes 위에서 b2 시작, b1 HEAVY 생존 변이가 나오면 b1 보강 먼저) |
  | r8 | `c74ec061` | a-2b2 r2 |
  | r9 | `61d71143` | `_close_admission` 수정을 b1 r3 델타로 |

## 8. 이 초안의 근거 파일

- 보고:

  | 보고 | hash |
  |---|---|
  | `b1/report.md` | `cfd1abd0` |
  | `b1/r2/report.md` | `fe69f646` |
  | `b1/r3/report.md` | `08057bba` |
  | `b1/r3b/report.md` | `1272f32d` |
  | `b1/heavy/heavy-hv1.md` | `9eda0807` |
  | `b1/rebase-survey/report.md` | `8275a804` |

- 판정: `build/g-p09a/a2b/decisions-r1.json` ~ `decisions-r13.json`(hash는 §7)

## 검토: `build/g-p09a/a2b/b1-seal-check-p8/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 2 / S3 3, 관찰 1 — G-P09a a-2 봉인 추록 r6 비작성자 봉인 확인(rcy-claude-p8, root 배정 r412). 작성 rcy-claude-pa. 대상 `build/g-p09a/a2b/b1/seal-addendum-r6.md` `0b8af98534815328`, `seal-addendum-r6.txt`. 판독만 했다(실행 0, pA 파일 쓰기 0). 검토자 판정이며 최종 승인이 아니다

- **(1) BQ-1~9:** 빠짐·왜곡 없이 규칙이 됐다(BQ-7의 범위 문장 하나만 빠짐, S3-3). BQ-3 행 75 = B 33 + CT 16 + ID 3 + C2-S 12 + REG 6 + FX 5, 나머지 50, 합 125가 판정과 같다.
- **(2) 정본 literal:** CT B·ID-01 `StateConflict("MAINTENANCE_BUSY")`와 ID-01 물리 key 묶음이 정본 행과 맞다. 봉인 `c813ee1a`·추록 r1~r5와 직접 모순은 찾지 못했다.
- **(4) 봉인 순서:** 봉인 18:49:14Z(KST 03:49:14)가 첫 후보 파일(03:53:58)보다 앞서고, 봉인 기록이 "candidate empty at seal"이다.
- **(3)과 BQ-2 보충에서 둘을 고쳐야 한다.**
  - S2-1: R6-3의 "사용자에게 보이는 출구" 주장이 앱 시작 경로에서는 성립하지 않는다.
  - S2-2: 거부 원인 셋이 code 하나뿐이다. a-3 설계 r6 §4.7의 원인별 guidance와 인터페이스가 맞지 않는다.

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 판정 | `build/g-p09a/a2b/decisions-r1.json`(BQ-1~9, process) |
| 봉인 사슬 | 봉인 `c813ee1a`, 추록 r1 `3a066566`·r2 `5b792f32`(`a2/seal/`), r3 `fd5e0245`(`a2a/r2/seal-addendum-r3.md`), r4 `4cea6b8c`(`a2a/r3/`), r5 `9866cdcf`(`a2a/r4/`) |
| a-3 대조 | `build/g-p09a/a3/design-r6.md` `967aa5abef813465` §4.1 C2·§4.3·§4.7 |
| 코드(`f73b4a8a`) | `ui/main.py` `run()`(`:2070-2076`), `app/desktop.py` start(`:200-212`, `START_FAILED`), `_library_db.py` `begin_close`·`retire`·`_coordinator_for`(`:415`·`:435`·`:488`) |
| 정본 | `docs/testing/g09-migration-backup-cases.md` ID-01(`:1203`), C0 규칙(`:933`), 오류 표(`:1061-1072`), `:825` |
| 시각 | `b1/` 파일 mtime, `progress.md`(pA 작업 노트, 읽기만) |

## 1. (1) BQ-1~9 → R6-2·R6-3

| BQ | 판정 r1 | 추록 r6 | 판정 |
|---|---|---|---|
| BQ-1 | LockFileEx·FAIL_IMMEDIATELY·잔여 안 짧은 재시도, `%LOCALAPPDATA%\Recoryn\control\v1\`·sha256 anchor, 시험은 LOCALAPPDATA 교체(제품 override 0), fstat ID, S→X = S 해제 → X try(byte 0 X가 gap), Windows 전용 닫힌 오류, LOCALAPPDATA 없음 = 닫힌 입장 거부(BUSY 아님) | R6-2 BQ-1 + R6-3 마지막 행 + R6-4 첫 줄 | 맞음 |
| BQ-2 | 작은 JSON header·tmp + replace(byte 0 X)·GC 0·integrity 불일치 거부·자동 수리 0. 손상·읽기 불가 header의 일반 입장 효과와 행, 출구 없이 녹음을 막지 않음, 거부는 닫힌 reason을 실음, a-3이 수리·출구 | R6-2 BQ-2 + R6-3 표·HC-01~06 | **일부**: 출구(S2-1)와 원인 reason(S2-2) |
| BQ-3 | a-2b1 = S0~S4·S11~S13 + 생성자 예약, 행 75 내역, U2-05·09, MAG-30~56·60, 나머지 50, 합 125, 늦은 commit 규칙 | R6-2 BQ-3, R6-6 | 맞음(합 산술 확인) |
| BQ-4 | CT B·ID-01 `StateConflict("MAINTENANCE_BUSY")`, ID-01은 물리 (volume, file) key | R6-2 BQ-4 | 맞음. 정본 `:1203` ID-01 "independent handle/stat identity is same" 결과 같음 |
| BQ-5 | C1 gate는 `_coordination`(header + process cut), `_library_db`는 읽기 hook만(D-2), `begin_close`·`retire`는 a-3 | R6-2 BQ-5 | 맞음. a-3 r6 §4.1 C2(`_library_db.py` 변경 0, S12 hook 읽기)와도 맞음 |
| BQ-6 | operating factory receipt 없으면 `MAINTENANCE_BUSY`, 승격 0 | R6-2 BQ-6 | 맞음 |
| BQ-7 | a-2b2에서 `app/history.py`를 런타임 파일 집합(16)에 계약 변경으로. **바뀌는 것은 작업 입장 등록·게시 guard·실제 반환 ACK뿐**. a-2b1은 건드리지 않음 | R6-2 BQ-7 | 범위 문장 빠짐(S3-3) |
| BQ-8 | Gateway 유지, private `_finish_cleanup`, 정본 EgressGateway 대응은 결과 절 | R6-2 BQ-8 | 맞음 |
| BQ-9 | a-2b 행 UD 의존 0, C 분기 k행 PENDING | R6-2 BQ-9 | 맞음 |
| process | 추록 먼저 봉인 → a-2b1만 구현, 단일 모듈, 여러 모듈·변이는 HEAVY | R6-6 | 맞음 |

## 2. 지적

### S2-1 손상·환경 거부는 앱 시작에서 사용자 출구가 없다(BQ-2 "출구 없이 녹음을 막지 않음")

- R6-3은 "위 거부는 모두 … 생성자·`RecordingService.start`에서 예외로 나온다. 데스크톱은 기존 시작 실패 경로(`START_FAILED`)로 받는다. 그래서 … 출구 없이 막히지 않는다"고 한다.
- **사실(`f73b4a8a`):**
  - 앱 진입 `ui/main.py` `run()`(`:2070-2076`)은 **창을 만들기 전에** `with Library(data, defer_history=True)`를 연다.
  - HC-01·HC-02(손상), HC-04(`LOCALAPPDATA` 없음), 그리고 HC-03(`CLOSED` + 쥔 쪽 없음)은 모두 `Library(root)` 생성자 거부다. 그래서 이 상태에서 앱은 **창 없이 예외로 끝난다**.
  - `START_FAILED`(`desktop.py:200-212`)는 이미 창이 뜬 뒤 `RecordingService.start` 실패에만 해당한다.
- **결과:** 손상 header 하나나 `LOCALAPPDATA` 미설정만으로 앱 실행 자체가 막힌다. BASE는 `LOCALAPPDATA`가 필요 없었으므로 환경 회귀다. 수리 출구(a-3 `plan_repair`/`repair_control`, b 문구)도 창이 없으면 닿을 수 없다.
- **권고(추록 r7 또는 R6-3 보정):**
  1. R6-3에 "앱 시작(`run()`)의 Library 생성자 거부는 창 없이 끝남"을 사실로 적고, 행 HC-07 "앱 시작 경로에서 HC-01 상태 → 결과"를 더한다.
  2. 출구 담당을 정한다.
     - 앱 시작의 거부 처리(창 없는 오류 → 안내·수리 진입)는 `ui/main.py`(a-2 파일 집합 밖, b 소관)다.
     - 그래서 **a-2b1 공개는 사용자 release에 b의 시작 출구와 함께 가야 한다**는 공개 조건을 root 기록에 남긴다.
     - 또는 a-2b1이 생성자 거부를 앱 시작 전용 읽기 확인으로 앞당겨 b가 받을 수 있는 typed 결과로 내는 대안이 있다(파일 집합 변경 필요).
  3. `LOCALAPPDATA` 없음은 수리로 못 고치는 환경 원인이다(아래 S2-2). 안내만 가능하다.

### S2-2 거부 원인 셋이 code 하나라 a-3 §4.7의 원인별 guidance를 만들 수 없다(인터페이스)

- **추록 R6-3:** 손상·읽기 불가·`LOCALAPPDATA` 없음/namespace 실패가 모두 `StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")` 하나다(args 하나).
- **a-3 r6 §4.7(판정 a-3 r5 R5-01):**
  - facade가 같은 code를 올리되 guidance를 원인별로 가른다. 손상·읽기 불가는 `REPAIR_CONTROL_STATE`, 환경은 `CHECK_APP_DATA_LOCATION`이다.
  - "원인은 a-2b가 닫힌 reason으로 함께 준다"를 전제한다.
  - BQ-2도 "the refusal carries the closed reason"이라 했다.
- **어느 쪽을 고칠지(의견): a-2b(추록 r7).**
  - 거부 예외에 닫힌 부가 사유를 싣는다. 예: `StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")`에 속성 `control_reason ∈ {HEADER_CORRUPT, HEADER_UNREADABLE, NAMESPACE_UNAVAILABLE}`
    - args는 하나로 둔다. 기존 `error.args == (code,)` 비교와 정본 literal을 깨지 않기 위해서다.
  - HC-01·02 → `HEADER_CORRUPT`, 읽기 불가 → `HEADER_UNREADABLE`, HC-04·anchor 실패 → `NAMESPACE_UNAVAILABLE`을 행에서 단언한다.
  - pA가 지금 b1 코드를 쓰는 중이라 이 단계에서 더하는 비용이 가장 작다.
- **대안(권하지 않음):** a-3 앱 층이 `LOCALAPPDATA`·namespace·header를 다시 진단한다. a-2b 판정 논리를 두 곳에 두게 되어 어긋날 위험이 있다.

### S3-1 C0(plan·inspect)의 control 읽기는 anchor를 만들면 안 된다

- R6-3은 일반 입장(store birth·effect)이 anchor를 "처음 쓸 때 만든다"고 한다.
- 정본 `:933`은 C0를 "constructor/mkdir/source open-for-write/lock O_CREAT … 0"으로 정한다. a-3 plan(§3 순서 0 관리 흔적)과 a-2a `inspect_current`가 control 상태를 볼 때 이 규칙을 지켜야 한다.
- **권고:** a-2b가 "만들지 않는 읽기"(anchor 없음 = `OPEN/0`으로 보고, 파일·디렉터리 생성 0)를 C0용으로 두고 추록에 적는다. a-3 r6 §4.7·§3 순서 0은 그것을 쓴다.

### S3-2 새 store 거부 code의 정본 근거

- `StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")`는 정본 오류 표(`:1061-1072`)와 store 거부 literal에 없는 새 닫힌 code다.
- a-3 r6 Q-AM은 facade `:825`만 다룬다. store 층 code 추가도 정본 AM이 필요하다. 추록 r6(또는 r7)에 "정본 AM 대상"으로 적고 root AM 목록에 묶기를 권한다.

### S3-3 BQ-7 범위 문장

- 판정 BQ-7의 "only task admission registration, the publish guard and the real return ACK change"가 R6-2에 없다. a-2b2 범위 판정의 근거가 되므로 그대로 옮기기를 권한다.

## 3. (3) a-3 설계 r6 §4.7과의 인터페이스

| 항목 | 추록 r6 | a-3 r6 | 판정·고칠 쪽 |
|---|---|---|---|
| control 거부 code | `MAINTENANCE_CONTROL_UNAVAILABLE`(store) | 같은 이름으로 facade까지(BUSY 아님) | 맞음 |
| 원인 구분 | 없음(args 하나) | 원인별 guidance 전제 | **a-2b 고침**(S2-2) |
| `CLOSED` + 쥔 쪽 없음 | 일반 입장 `MAINTENANCE_RESUME_REQUIRED`(HC-03) | 앱 층 F0 판정 → a-2b 재개 API, 아니면 RESUME_REQUIRED | 맞음. 재개 API는 a-3 권고대로 a-2b2(이 추록 범위 밖, 모순 아님) |
| header 필드 | `original_key, nonce, generation, state, integrity` | 형식 변경 없음, `CLOSED`는 operation 참조 없이 | 맞음 |
| header 재작성 | 자동 수리 0(a-2b) | X 소유 근거 재작성 API(a-2b2) + a-3 `repair_control` | 맞음(a-2b2 계약 때 API 행) |
| C0 읽기 | 언급 없음 | §3 순서 0이 control 상태를 봄 | a-2b가 만들지 않는 읽기를 둠(S3-1) |
| `begin_close`·`retire` | a-3(BQ-5) | C2에서 `begin_close` 직후 `retire`, `_library_db.py` 변경 0 | 맞음 |
| 앱 시작 출구 | `START_FAILED`로 받는다고 적음 | b 문구·수리 진입 전제 | 추록 보정 + b 공개 조건(S2-1) |

## 4. 관찰

- **O-1 a-2b1만 있는 중간 상태:**
  - a-2b1은 C1 prepare/commit과 header `CLOSED/g+1`, facade trigger를 포함한다(`progress.md` 4단계).
  - 이 trigger 중 process가 죽으면 header가 `CLOSED`로 남는다. 그런데 F0 재개(a-2b2)·a-3 resume이 아직 없으므로, HC-03에 따라 모든 store 생성자가 `MAINTENANCE_RESUME_REQUIRED`가 되고 S2-1처럼 앱이 뜨지 않는다.
  - 그 trigger는 UI에 연결되지 않아 사용자 도달은 없다(판독). 그래도 "a-2b1 facade trigger는 a-2b2·a-3 공개 전 사용자 경로에 노출하지 않음"을 root 공개 조건에 함께 적기를 권한다.

## 5. 운영

- **쓰기:** `build/g-p09a/a2b/b1-seal-check-p8/report.md` 하나
- **0인 것:** 실행, pA 파일 쓰기, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/g-p09a/a2b/b1/review-root-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 6

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문에서 요지를 저장했다. 판정·ID·심각도·수치는 반환 본문 그대로다. 증거는 같은 폴더의 `probe_births.py` `1e79a134`·`logs/probe_births.json` `fad004ca`·`probe_cost.py` `0b7d924c`·`logs/probe_cost.txt` `c99ac38b`·`logs/{unit,crash,hcleak,mb,s3b}.log`·`merge/*.conflicts.txt`·`runone.sh`다.

# G-P09a a-2b1 비작성자 코드 검토 r1(a-2a 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 report `cfd1abd0`, candidate 19파일(sha256.txt 일치), 추록 r6 `0b8af985`·r7 `69c1e55a`·r8 `baa581e3`·r9 `ceec39fc`, base `f73b4a8a`. 추록 r6~r9는 각 관련 코드보다 먼저 봉인(R7-8 이탈·MAG-73 기록됨), 75행 node 1:1(B 33 정본 제외 규칙과 같음), R7-7 제품 C1 trigger 호출자 0·`app.maintenance` import 0, control 거부·HC 원인·`safe_operation` 통과·conftest 격리·S3B-P03-04·05는 판정과 맞음. S0 backend(LockFileEx 1 byte FAIL_IMMEDIATELY, 공유 계수·handle, fstat key, M29, header tmp+fsync+replace, C1 prepare/commit 순서) 맞음.
- R7-5: 정본(`f73b4a8a`)에 store 층 `StateConflict("MAINTENANCE_RESUME_REQUIRED")`·`ValidationError("MAINTENANCE_AUTHORITY_INVALID")`·`StateConflict("MAINTENANCE_CONTROL_UNAVAILABLE")`+`control_reason` 모두 없음(RESUME_REQUIRED는 facade code로만) — 셋 다 AM 대상. S12 `_observe`의 RETIRED는 owner 0·active 0·borrower 0, 교체 파일은 ABSENT, process 안만(a-3 R7-02 충족).
- 공개 겹침 예고: c95dab89와 library.py 충돌 0(GF-14 `active_store_root`가 birth보다 먼저), ui/main.py hunk 2(둘 다 남김), WRITER r5와 chunks.py 0·recording.py hunk 1(`_writer_load`를 `_birth_open` 앞).
- 실행(f73b4a8a + 후보, LF, commit 7.38~7.57 GB): unit test_maintenance 48, crash 50(경고 1), migration_backup 264, s3b 22 passed. 실제 `%LOCALAPPDATA%\Recoryn\control`은 전후 모두 없음.

| ID | 심각도 | 요지 |
|---|---|---|
| S2-1 | **S2** | 같은 역할 생성자가 같은 기존 파일을 동시에 열면 나중 것이 기다리지 않고 `StateConflict("MAINTENANCE_BUSY")` — `_reserve_birth`의 단일 예약 자리가 `target_key`가 있어도 적용(정본 ID-04는 'nonexistent DB birth', CT r3_lifetime 'no exclusive-per-object'), probe로 ChunkWriter·JobStore·ContentStore 재현(BASE에 없음), 녹음 chunk 회전과 다른 thread `_salvage`의 ChunkWriter가 1 ms 안에 겹치면 `_consume` → `_fail`로 녹음이 끊김, 어디에도 기록 없음 — 단일 자리를 `target_key is None`으로 한정(또는 ChunkWriter를 녹음 use 자식 birth로), 행 '기존 대상에 같은 역할 birth 둘 → 둘 다 열림, BIRTH 끝 참여자 둘' |
| S3-1 | S3 | 비Windows + LOCALAPPDATA 있음이면 `_Anchor.__init__`의 `import msvcrt`가 닫힌 거부보다 먼저 ModuleNotFoundError(R7-1 표와 다름, CI 영향 0) |
| S3-2 | S3 | HC-05 `with sqlite3.connect(db)`가 연결을 닫지 않아 작성자·검토자 실행 모두 ResourceWarning 1(보고 없음), S0 교차 process 자식이 환경의 recoryn을 import(자식 env에 tree src 명시) |
| S3-3 | S3 | header·anchor 영속 형식에 손 literal golden 없음(시험이 제품 `_read_header` 등으로 읽음) — 고정 key → anchor 이름, 고정 header → bytes·integrity golden |
| S3-4 | S3 | FX-PC-01A·01B·HP-01 node ID가 정본(`test_peer_birth_anchor_linearization[...]`, `test_committed_freeze_header_pending[...]`)과 다름, b1 행 감사가 ID·B만 봄(CT·C2-S·REG·FX 미대조) |
| S3-5 | S3 | 공개 기록에 빠진 사용자 영향: control anchor 파일 누적(GC 0), 열기 비용 +약 1 ms(Library 6.05 → 7.05 ms, JobStore 2.23 → 3.03 ms), LOCALAPPDATA 경로 junction이면 모든 store `NAMESPACE_UNAVAILABLE`, MainWindow의 ConsentStore·`CostLedger.open_for_ui` security 거부는 시작 출구가 없음(a-2b1만 공개된 동안 도달 0, a-3·b 입력) |
| S3-6 | S3 | `_ByteLock.release`가 UnlockFileEx 실패를 `users -= 1` 전에 던지고 `_release_all`이 첫 예외에서 멈춰 남은 lock·fd가 샘 |

## 검토: `build/g-p09a/a2b/b1/review-root-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `logs/*.log`, `logs/probe_births.json` `65994f8a`, `runone.sh`다.

# G-P09a a-2b1 r2 재확인(r1 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- S2-1 해결: 단일 예약 자리는 대상 없는 birth에만, 기존 대상은 예약마다 자리+nonce 항목. 검토자 probe_births.py를 r2 tree에서 재실행 — 같은 역할 birth가 열린 동안 ChunkWriter·JobStore·ContentStore 모두 OPEN, 두 thread 실행에서도 둘째 OPEN(r1은 BUSY). BT-01~03 참여자 +2·epoch +2, ID-04(대상 없는 둘째 BUSY) 통과. 변이 MAG-74·75는 추록 R10-5에 이름·대상 행으로 봉인(편집 파일은 HEAVY 때), 코드상 BT-01~03·RL-01이 잡음.
- S3-1~6 해결: 비Windows는 msvcrt import 전 `NAMESPACE_UNAVAILABLE`, HC-05 `closing()`(네 모듈 Warning 0), S0 자식에 tree src(PYTHONPATH 없이도 통과), anchor 이름·header bytes·integrity golden을 hashlib·json으로 재계산 일치, FX node 정본대로·75행 감사 통과, 보고 §3·R10-4에 사용자 영향 넷, unlock 실패에도 계수·fd 정리 후 첫 예외 재발생(RL-01).
- 순서·범위: 추록 r10 봉인 20:20:54Z 뒤 r2 수정(20:21:21Z~20:23Z), b1 대비 `_coordination.py`와 시험 둘만 바뀌고 16파일 bytes 같음.
- 실행(f73b4a8a + r2, LF, commit 6.24~6.66 GB): unit 52, crash 54, migration_backup 264, s3b 22 passed, 실제 control 폴더 생성 0.

## 검토: `build/g-p09a/a2b/b1/r3/review-root/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

# a-2b1 r3 델타 비작성자 재검토

- **검토자:** a-2b 검토자 `a002977e0ced27b01`. D06 같은 모델 비작성자 검토이며 최종 승인이 아니다.
- **대상:** `build/g-p09a/a2b/b1/r3/`
  - `report.md` `08057bba…`, `r2-to-r3.diff`
  - 추록 r17(07:55:16 KST)·r18(10:06:41)
  - `sha256.txt` 전 항목 OK
- **근거:** a2b 판정 r9(`_close_admission` 수정, U2-12 강화)·r10(AG-01·AG-02·RG-01), HEAVY `heavy/heavy-hv1.md` `9eda0807…`

## 1. 요지

- `_close_admission` 수정이 판정 r9 그대로다.
  - security Coordinator는 root 밖에서 만든다.
  - root와 security lock은 한 시도 안에서 함께 try-only로 잡는다.
  - 하나라도 실패하면 잡은 것을 모두 거꾸로 놓고, 공유 잔여 안에서 다시 시도한다.
  - 코드는 `MAINTENANCE_BUSY` 그대로다.
- security lock은 `threading.RLock`(RAM)이다. 그래서 root 아래 남은 일은 RAM뿐이다.
- U2-12C는 옛 코드에서 실패하고 새 코드에서 통과한다(직접 확인). AG-01·AG-02·RG-01은 각각 겨눈 생존 변이를 죽인다(직접 확인).
- 남는 것은 S3 하나다. 새 행이 실패할 때 정리를 하지 않아 같은 모듈 뒤 행으로 실패가 번진다.

## 2. 확인

| 항목 | 결과 | 근거 |
|---|---|---|
| 바뀐 파일 | 셋 | 후보 19파일 가운데 b1 r2와 다른 것은 `app/maintenance.py`(+21 −7), crash 시험(+119), unit 시험(+62)이다. oldcode와 후보의 차이도 maintenance·unit 둘뿐이다 |
| 봉인 순서 | mtime 정합 | r17 07:55:16 → maintenance 07:56:01, crash 07:56:09. r18 10:06:41 → unit 10:07:17(KST) |
| U2-12 | 성립 | `sqlite3.connect`·header 읽기·쓰기·security `Coordinator.__init__`·`_backend_wait`를 root 소유 중에 관측한다. L·C 두 칸이 모두 통과한다 |
| 옛 코드 | U2-12C 실패 | oldcode `maintenance.py`로 바꿔 돌렸다: U2-12L 통과, U2-12C `assert under_root == []` 실패(`['security-pa…', 'wait', …]`). 되돌린 뒤 `cmp` 같음 |
| AG·RG | 각 생존 변이를 죽임 | HEAVY 정의 JSON 그대로 적용, unit 모듈 결과는 §3 |
| 실행 | 통과 | unit 55, crash 56, migration_backup 264 passed(LF). ruff check·format 0 |

## 3. MAG-32~35 (HEAVY 정의 그대로, unit 모듈 전체)

| 변이 | 새 행 결과 | 모듈 결과 |
|---|---|---|
| MAG-32(`_acquire_use` 현재 issuer 검사 빠짐) | AG-02 실패(+ RG-01) | 8 failed |
| MAG-33(`_acquire_use` 발급 목록 검사 빠짐) | AG-01 실패(+ AG-02·RG-01) | 9 failed |
| MAG-34(`_revalidate_use` 현재 issuer 검사 빠짐) | RG-01 실패 | 7 failed |
| MAG-35 | 기존 `[revalidate]` + 새 셋 | 11 failed |

- 세 생존 변이 모두 지정 행(AG-02·AG-01·RG-01)에서 죽는다.
- 시작마다 commit 여유는 8.66~8.79 GB였고, 매번 후보를 복사해 되돌린 뒤 `cmp`로 확인했다.

## 4. 지적

### S3-1 AG·RG 행은 실패할 때 정리하지 않아, 같은 모듈 뒤 행으로 실패가 번진다

- 위 변이 실행에서 `test_registration_completion_binding[GS05-REG-01~05, 07]`(6)이 실패했다. MAG-35에서는 `test_release_all_keeps_releasing_after_an_unlock_failure`도 실패했다.
- 같은 변이에서 그 행만 따로 돌리면 7/7 passed다(`mut-MAG-32-reg`·`mut-MAG-35-reg`). 그러니 위 실패는 번진 것이다.
- **원인:** 변이가 권한을 잘못 주면 `_refusal`은 잡힌 lock만 놓는다. 단언이 실패하면 행 끝의 `_abort_birth`에 닿지 않는다. 그래서 reservation·pending birth가 전역에 남는다.
- **영향:** kill 여부는 그대로다. 그러나 HEAVY 기록에서 행별 귀속과 PARTIAL 판정 같은 분류가 흐려질 수 있다. 보고 §3.2의 "행은 실패로 끝나고 오류는 0"이라는 설명보다 넓게 번진다.
- **권고:** 행 본문을 `try/finally`로 감싸 원래 reservation을 정리한다(`_abort_birth` 또는 pending 정리). 변이 아래에서 뒤 행이 통과함을 한 번 확인한다.
- b2 r2는 3-way 병합으로 같은 행을 싣고 있어 같은 수정이 필요하다.

## 5. 공개 기록

- 보고 §5(root 위 대기 0, 경합 때 root를 놓고 재시도, 코드 불변, 시도 사이에 다른 root 사용자가 들어올 수 있음)는 코드와 맞는다.

## 6. 환경

- **tree:** `git -c core.autocrlf=false archive f73b4a8a`에 b1 r3 후보 19파일을 덮었다(`cmp` 같음).
- **환경:** 검토 플러그인이 recoryn·tempdir·LOCALAPPDATA가 review-root 안인지 확인했다. 한 번에 pytest 하나만 돌렸다(여유 8.36~8.79 GB).
- 쓰기는 이 review-root 안뿐이다. tree와 temp는 지웠다.
- 저장소 편집, git 쓰기, 네트워크, herdr, auto-memory, 하위 에이전트는 모두 0이다.

## 검토: `build/g-p09a/a2b/b1/r3b/review-root/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

# a-2b1 r3b·a-2b2 r2b 정리 델타 짧은 재확인 (b1 r3 검토 S3-1)

- **검토자:** a-2b 검토자 `a002977e0ced27b01`. D06 같은 모델 비작성자 검토이며 최종 승인이 아니다.
- **대상:**
  - `b1/r3b/`(`report.md` `d9e7fa41…`, 추록 r19 10:33:08 KST → 시험 10:38:48)
  - `b2/r2b/`(`report.md` `6d5d0a5b…`)
  - `sha256.txt` 둘 다 전 항목 OK
- **기준:** 명시된 기준 그대로다. f73b4a8a + b1 r3(19파일) / + b2 r2(21파일). main 5ff8dd44는 쓰지 않았다.

## 확인

| 항목 | 결과 | 근거 |
|---|---|---|
| 바뀐 파일 | 각 하나 | b1: 19 가운데 `tests/unit/test_maintenance.py`만. b2: 21 가운데 같은 파일만. 두 diff의 ± 줄이 바이트 단위로 같다(+27 −21) |
| 단언 불변 | 성립 | AG-01·AG-02·RG-01의 단언은 모두 그대로다: `_refusal(...) == INVALID`, `RESERVED`·`_use_free`, `not used`·`locks == held`·`not _use_free`, 끝의 `_use_free and not _pending_births`. 바뀐 것은 세 가지뿐이다. 본문을 `try`로 감쌌고, RG-01에서 `prepared`를 먼저 잡게 했으며(`issued = prepared = …`), `finally`가 issuer 복원 → 묶이지 않은 prepared lock 해제 → `_abort_birth`를 한다 |
| 실패를 가리지 않음 | 성립 | HEAVY 정의 그대로 적용했다. MAG-32 → AG-02만, MAG-33 → AG-01만, MAG-34 → RG-01만 실패하고 errors는 0이다. 실패는 모두 행 자기 단언 `assert ('GRANTED',) == ('MAINTENANCE…ITY_INVALID',)`에서 난다. `finally`의 예외가 원래 실패를 바꾸지 않았다. b1·b2 모두 같다 |
| 번짐 해소 | 성립 | 전에 함께 실패하던 GS05-REG 6행과 `release_all`이 통과한다 |
| MAG-35 | 보고와 같음 | 11 failed, errors 0. 첫 실패는 기존 b1 r2 행 `…grant_nothing[revalidate]`이고, 이번 델타 밖이다(root가 추록 한 줄로 지시) |
| 정상 실행 | 통과 | unit b1 55, b2 73 passed(LF) |
| 추록 r19 | 있음 | R19-1 정리, R19-2 U2-04c 입력 한 줄(내 b2 r2 일탈 수락 기록) |

## 환경

- 단일 모듈만 한 번에 하나씩 돌렸다. 시작마다 commit 여유는 8.49~8.81 GB였다.
- 변이는 매번 후보를 복사해 되돌린 뒤 `cmp`로 확인했다.
- 쓰기는 두 review-root 안뿐이다(b2 쪽 실행 로그는 `b2/r2b/review-root/logs`). tree와 temp는 지웠다.
- git 쓰기, 네트워크, herdr, auto-memory, 하위 에이전트는 모두 0이다.

## 검토: `build/g-p09a/a2b/b1/publish-prep-r2/review-codex/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

# a-2b1 공개 후보 교차 모델 비작성자 검토

- 배정: root r633, 검토자 rcy-codex05(rev, w5:pD). a-2b1 작성 이력 없음. 검토 대상 작성자는 rcy-claude-pa다.
- 이 판정은 지정 후보의 검토 의견이다. 배정·발견 종결·통합·commit·push 및 최종 게이트 판정은 root 소관이다.
- 기준: `ae1d14aabfba2f1363e332f552bb4fe10e0ca165` archive에 공개 후보 19파일을 덮은 LF tree. 13470007 → UI-STALE → GF-10 사슬을 사용했다.
- 대상 보고: `../report.md` SHA256 `f667731eb725d2bde319bcccd1fab57632fda1913d0516d87ace6b3e42c95354`.
- 대상 diff: `../a2b1-publish.diff` SHA256 `9904e8a9f41e4093941df4b672c6b2af9b2dc77dbc2a81c4ca167b085cbcc3af`.
- 19파일의 실제 bytes와 `../work/merge-record.json` 해시가 전부 일치한다. `publish-prep/sources.md`에 적힌 경로·해시 40건도 실제 파일과 일치한다. 봉인 원문은 변경하지 않았다.

## 발견 사항

| ID | 심각도 | 요지 | 재현·판독 근거 |
| --- | --- | --- | --- |
| 없음 | 해당 없음 | 이번 검토 범위에서 새 수정 요구를 발견하지 못했다 | 아래 독립 실행·코드 대조 및 `scratch/audit.json` |

## r20 재확인

추록 `r3b/seal-addendum-r20.md`(`09c198258ca7d36b`)와 공개 후보 `tests/unit/test_maintenance.py:381,447`을 대조했다. 앞선 `r3b/review-root/review.md`(`e232b27164bd8187`)는 r19까지이므로 r20의 근거로 소급하지 않았다.

1. 여섯 param의 위조·옛 issuer 입력은 유지된다. 기대는 여전히 `ValidationError`의 `args == ("MAINTENANCE_AUTHORITY_INVALID",)`다. `_refusal`이 다른 예외를 성공으로 바꾸지 않으며, 잘못 반환된 권위 객체는 정리한 후 `("GRANTED",)`를 반환하므로 원래 목표 단언이 실패한다.
2. 새 `_EffectPermit` 갈래는 잘못 부여된 admission byte를 `_abort_birth(None, None, granted)`로 반환한다. 기존 prepared·bound use 갈래도 남아 있다.
3. `finally`는 먼저 원래 issuer를 복원한다. 정상 경로는 기존과 같이 한 번의 `_abort_birth(reservation, use, permit)`이며, 실패 경로만 permit → use → reservation을 각각 정리한다. 일부가 이미 해제된 경우의 정리 예외만 삼키므로 본문의 실패를 통과로 바꾸지 않는다. `monkeypatch.undo()`를 호출하지 않아 control namespace도 유지된다.
4. 공개 후보 unit 모듈을 직접 실행해 **55 passed**, 실패·오류·skip 0을 확인했다. 공개 후보의 시험 파일 해시는 보존된 r20 변이 실행의 `overlay_lf_sha256`와 동일하다. `_coordination.py`의 변이 전 해시도 같다.
5. 경로를 지정해 보존된 `r3b/runs/r3b-r20-mut-MAG-32`~`43`의 `summary.json`·`junit.xml` **12쌍**을 독립 파싱했다. 각 55건 가운데 목표 assertion 실패 1, errors 0이며 GS05-REG 6행과 `test_release_all_…`은 모두 통과한다. MAG-35는 정확히 `…grant_nothing[revalidate]` 한 행의 `GRANTED != INVALID` 실패다. r19판의 11실패를 r20판의 결과로 섞지 않았다.

이 기록으로 **r20 코드·정상 동작·보존된 실패 쪽 증거를 재확인**한다. 새 변이 실행은 하지 않았다. HEAVY 슬롯을 배정받지 않았으므로 기존 실행을 이번 검토자의 독립 변이 재실행으로 주장하지 않는다. 원 MAG-30·31의 별도 행(`test_mag_reserve_prepare_commit_instance_and_identity`)에서 release_all로 번지는 기존 사항은 작성자 보고 §3 그대로 범위 밖 관찰이며, 이 확인으로 종결하지 않는다.

## 동작과 병합

| 확인 대상 | 확인 결과·근거 |
| --- | --- |
| store birth | Library·JobStore(파일 DB)·ContentStore·ConsentStore·CostLedger·RecordingService·ChunkWriter·CredentialService의 관련 생성 경로에서 `_birth_open`이 첫 DB/원본 파일 효과보다 앞선다. `_reserve_birth` → `_acquire_use` → `_revalidate_use` → `_admit_effect`로 이어지며, admission S 아래 header를 읽고 거부한다. JobStore `:memory:`는 파일 dataset이 없어 기존 별도 경로다 |
| 닫힌 오류 | `_admit_effect`의 살아 있는 X 경합은 BUSY, 소유자 없는 CLOSED는 RESUME_REQUIRED, 손상/읽기 불가/환경 실패는 CONTROL_UNAVAILABLE다. `control_reason`은 닫힌 enum이며 security `safe_operation`에서도 해당 예외를 다시 만들지 않고 전달한다. 정상·손상·거부·동시 생성·process 사이 byte 배제 시험을 포함한 다섯 모듈 실행 통과 |
| 앱 시작 | `ui/main.py:2165` 부근의 Library 생성 거부에서 메시지 1회 후 exit 1이며 `user_window`에 이르지 않는다. HC-07·07R·07E 및 S3B-P03-04·05가 창 0·LOCALAPPDATA 없음/빈 값·원본 불변을 확인한다. 정상 경로와 기타 예외 전달도 보존 |
| anchor·C0 | 일반 입장은 anchor만 만들고 header 없음은 OPEN/0이다. `_peek_control`은 만들지 않는 조회다. HC·CV·GL 시험의 파일 불변, 고정 key/header bytes, use/admission byte 수명 단언을 확인했다. anchor GC 0 및 LOCALAPPDATA junction 거부는 이미 기록된 사용자 영향이다 |
| C-1 helpers | `_show_control_refusal`과 GF-14 `_show_root_rejection`에 각각 `QMessageBox.critical` 몸체가 남는다. GF-14 helper의 AST는 ae1d14aa와 같다 |
| C-2 run | 같은 try에 GF-14 `StorageRootRejected` 분기와 유지보수 `StateConflict` 분기가 각각 exit 1을 갖는다. 잡는 타입이 다르며, 유지보수 표에 없는 StateConflict는 다시 올린다. GF-14 99개와 UI 22개 및 HC 시작 시험 통과 |
| C-3 recording | `_writer_load = _WriterLoad()`가 a-2b1 birth보다 먼저 한 번 초기화된다. a-2b1은 세션 생성 전 birth 및 실패 정리, 실제 writer join 뒤 retire를 보존한다. WRITER 쪽 부하 추적 코드와 충돌해 한쪽을 지운 흔적 없음 |
| UI-STALE | `_stale_resolution`·`MainWindow._supersede`의 AST가 ae1d14aa와 동일하다. 병합 해결이 기존 warning 정리의 분기/단언을 바꾸지 않았다 |
| C1 사용자 노출 | ae1d14aa의 src를 Git 객체에서 확인하고 후보 제품 파일들의 실제 Call 노드를 대조했다. `_close_admission`·`_core_factory`·`_assemble_core`·`_assemble_operating` 제품 호출은 0이다. `_commit_c1` 호출은 private `_close_admission` 하나이고 header 쓰기는 `_commit_c1`·`_release_c1` 안뿐이다. GF-10의 `app/inventory.py`는 MaintenanceFacade를 import하므로 r7의 과거 ‘제품 import 0’ 문구를 현재 사실로 반복하지 않는다. 이 import는 C0 진단 경로이며 C1 노출이 아니다 |

이 확인은 a-2b1의 birth·control header·최소 C1 범위다. 기존 actor의 모든 effect와 drain/ACK를 구현하는 a-2b2 또는 실제 운영·수리 진입 a-3까지 완료됐다는 뜻은 아니다.

## 시험 충분성과 독립 실행

봉인 311 전체를 이번 단위 분모로 재정의하지 않았다. r6의 b1 배분은 B 33 + CT 16 + ID 3 + C2-S 12 + REG 6 + FX 5 = **75**이며, HC/CV/GL/BT/AG/RG/U2 등의 추록 보강은 별도다. 수집 496을 봉인 행 496 또는 모든 경우의 수 증명으로 세지 않는다.

oracle는 봉인·추록의 닫힌 오류 literal, 고정 wire/key bytes, 독립 파일 snapshot·SQLite 조회, Event 순서, fake clock의 BEFORE/AT/NOT_RELEASED 기대다. 제품의 전이 함수 반환을 그대로 기대값으로 import한 형태로 보지 않았다. r20의 cleanup 함수는 자원 반환 용도이고, 허용/거부 기대값은 `INVALID` 손 literal이다. 변이의 실패 노드는 원문 JUnit에서 대조했다.

실행 명령은 저장소의 `.venv/Scripts/python.exe -B -I <review-codex>/scratch/review_runner.py <label> <module>`이다. 래퍼는 `ae1d14aa` archive+후보 tree를 cwd로 사용하고, `PYTHONPATH`도 그 tree의 src로 제한한다. 각 pytest는 `-p no:cacheprovider --basetemp <scratch>/<label>/bt -W error::ResourceWarning`과 JUnit 기록을 쓴다. TMP/TEMP·LOCALAPPDATA·Hypothesis 저장소는 같은 scratch 아래다.

| 모듈 | 결과 | 시작 커밋 여유(GiB) | 래퍼 경과(초) |
| --- | ---: | ---: | ---: |
| tests/unit/test_maintenance.py | 55 passed | 26.56 | 3.42 |
| tests/ui/test_ui_s3b_ui.py | 22 passed | 26.37 | 8.60 |
| tests/integration/test_migration_backup.py | 264 passed | 25.96 | 39.81 |
| tests/integration/test_maintenance_crash.py | 56 passed | 26.09 | 7.08 |
| tests/unit/test_gf14_sync_root.py | 99 passed | 25.85 | 1.88 |

**합계 496 passed, failure/error/skip 0.** 배정문 마지막 GF-14 경로는 integration이 아니라 실제 존재하는 unit 경로를 사용했다. 다섯 모듈은 묶음 없이 하나씩 직렬 실행했다. 각 실행 후 소유 pytest PID의 Python 직접 자식 잔류 0이다. migration 실행 사이에 새로 보인 Python 4개는 별도 부모 PID 14372에서 이어진 사슬이었고, 후속 PID 지정 재확인 때 모두 사라져 있었다. 다른 세션 프로세스를 종료하지 않았다.

증거는 `scratch/<label>.json`, `scratch/<label>/stdout.log`, `scratch/<label>/stderr.log`, `scratch/<label>/junit.xml`이다. 입력 manifest는 `scratch/inputs.json` SHA256 `01fe76c4111c8cf838b8e9973ffa4a0fdab26bcdca9e9cfc5ee0d907cb0a0105`, 정적·r20 감사는 `scratch/audit.json` SHA256 `79169860f67a05140404cad9329b978e304837f84c74cc885c6dd015fad44dcb`다.

## 한계와 운영 기록

- 이번 검토는 LF의 지정 모듈과 코드·근거 대조다. 새 HEAVY/변이, CRLF, 전체 회귀·coverage·wheel·CI·실장비 검증은 수행하지 않았다. 녹음·모델 다운로드·유료 호출·네트워크 사용 0이다. 최종 정확 commit/tree 및 공개 게이트는 root가 별도로 확인한다.
- 최초 래퍼 준비에서 CIM 프로세스 조회가 실패했고 cp949 디코딩 오류도 발생했다. pytest 시작 전이므로 제품 실패가 아니다. 권한 상승 없이 Toolhelp32 일반 프로세스 목록 API로 바꿔 실행했으며 승인 UI·권한 상승 요청은 하지 않았다.
- **검토자 운영 일탈:** scratch tree의 `src` 디렉터리를 대상으로 `rg` 재귀 검색을 한 차례 수행했다. build 아래 재귀 검색 금지에 어긋난다. 쓰기·원문 변경은 없었고 이후에는 경로 지정 읽기 및 Git 객체 조회로 바꿨다. 이 사실을 채팅에도 보고했다.
- 쓰기는 이번 배정의 `review-codex/` 안뿐이다. Git 쓰기·인덱스 변경·후보 수정·다른 세션 제어는 하지 않았다. 이 보고로 기존 보류나 후속 단위의 최종 승인을 대신하지 않는다.

## 구현·HEAVY 보고: `build/g-p09a/a2b/b1/publish-prep-r2/report.md`

REVIEW_READY — a-2b1 공개 준비 r2(push 없음, rcy-claude-pa, root 입력 r597)

- **공개 사슬:** WRITER → UI-STALE → GF-10 → a-2b1(r597). 그래서 a-2b1 r3b를 13470007 + UI-STALE 6 + GF-10 7 위에 다시 얹었다.
- **작성 이력:** a-2b1은 내 작성 단위다. 이 준비의 확인은 root·문서 검토자가 한다. 자기 최종 승인 아님.
- **Git 쓰기 0:** `merge-file -p`는 stdout만 썼다. 나머지 git은 `--no-optional-locks`의 `rev-parse`·`show`·`archive`만 썼다.

# a-2b1 공개 준비 r2

## 1. 바탕과 겹침(`tools/build_publish_r2.py` `5d556e92`)

| 층 | 내용 | 단언 |
|---|---|---|
| **13470007** | WRITER 공개 commit(`task/def-writer-throughput-publish`, main 아님) | 부모가 main `3be2fc3b`인 한 commit이다 |
| | WRITER r7 후보 21파일 | 13470007의 그 21파일 bytes가 r7 `sha256.txt`와 모두 같다(기록) |
| **UI-STALE** | `build/ui-stale-warning/publish-prep/tree-ui-on-13470007.json` `1cd83f11`의 6파일(`impl/r2/candidate`) | 경로마다 기록 sha256, 13470007의 old blob이 같다 |
| **GF-10** | `build/c3-gf/gf10/publish-prep/tree-gf10-on-13470007.json` `fa764057`의 7파일(`publish-prep/candidate`) | 같음 |

- **겹침(단언):**
  - UI-STALE ∩ GF-10 = 0
  - GF-10 ∩ a-2b1 = 0
  - UI-STALE ∩ a-2b1 = {`src/recoryn/ui/main.py`}
- **tree:** 13470007 archive 638 + UI-STALE 새 파일 3 + GF-10 새 파일 4 + a-2b1 새 파일 2 = **647 files**
- 파일 목록은 모두 경로 지정이다(json의 `changed[].path`, a-2b1 19 목록).

## 2. a-2b1 3-way(ours = r3b, base = `f73b4a8a`, theirs = 13470007 + UI-STALE + GF-10)

- **풀이:** 기록된 규칙 C-1~C-3(`rebase-survey/tools/resolve.py` `b43a6631`)만 썼다. 모르는 충돌은 단언 실패다.
- **비교 기준(독립 예측):**
  - 조사 `rebase-survey/resolve.json`의 tree-WUA(W → U → A 모의, UI-STALE r2) 결과
  - 공개 준비 r1(`publish-prep/work/merge-record.json` `277fe54a`)

| 파일 | theirs | 충돌 | 풀이 | 병합본 | 조사 W→U→A | r1 |
|---|---|---|---|---|---|---|
| `src/recoryn/app/recording.py` | 13470007(WRITER) | 1 | C-3 | `ee592e3a` | 같음 | 같음 |
| `src/recoryn/storage/chunks.py` | 13470007(WRITER) | 0 | — | `9f33c1e9` | 같음 | 같음 |
| `src/recoryn/storage/library.py` | 13470007 | 0 | — | `9edc0f38` | — | 같음 |
| `src/recoryn/ui/main.py` | 13470007 + **UI-STALE** | 2 | C-2, C-1 | **`64bdd5f6`** | **같음** | 다름(UI-STALE 줄 때문) |

- **나머지 15파일:** r3b bytes 그대로다(theirs = base). 그래서 r1과 같다.
- **UI-STALE과의 병합:** 새 충돌은 없다. 충돌은 r1과 같은 C-1·C-2 둘뿐이다(GF-14와의 겹침).
- **UI-STALE 변경 보존:**
  - UI-STALE이 13470007 대비 더한 44줄은 병합본 `ui/main.py`에 모두 있다.
  - UI-STALE이 지운 2줄은 병합본에 남지 않았다.
- **공개 diff(13470007 + UI-STALE + GF-10 대비 a-2b1 19파일):** `a2b1-publish.diff` `9904e8a9`(4,687줄)
  - 19파일 모두 r1 diff(`e33b2aa9`, main + WRITER 대비)와 +/- 줄 다중집합이 같다.
  - hash가 다른 까닭은 `ui/main.py` hunk의 문맥 줄과 위치다.
- **기록:** `work/merge-record.json` `eb0294f0`. 바탕·WRITER 대조·겹침 근거 hash·행별 비교가 들어 있다.
- **후보:** `candidate/`(19, 병합본)

## 3. 정확 LF tree 실행(모듈 단위 직렬, 각 실행 전 commit 여유 ≥ 3 GiB 단언, 잔류 0, scratch 비움)

| 실행 | 결과(junit) | 시작 여유 | 걸린 시간 |
|---|---|---|---|
| ruff check·format(전체) | 0 / 311 files | 10.17 GiB | — |
| mypy strict(전체) | 0(110 files) | 같음 | 5.96 s(정적 합) |
| `tests/unit/test_maintenance.py` | **55 passed** | 10.31 | 1.9 s |
| `tests/ui/test_ui_s3b_ui.py` | **22 passed** | 10.31 | 5.3 s |
| `tests/integration/test_migration_backup.py` | **264 passed** | 10.24 | 31.9 s |
| `tests/integration/test_maintenance_crash.py` | **56 passed** | 9.74 | 6.1 s |
| `tests/unit/test_gf14_sync_root.py` | **99 passed** | 8.84 | 1.5 s |
| `tests/ui/test_ui_stale_warning_ui.py`(UI-STALE) | **24 passed** | 8.78 | 7.7 s |
| `tests/unit/test_stale_resolution.py`(UI-STALE) | **364 passed** | 10.03 | 1.4 s |

- 모두 failures 0, errors 0, skipped 0이다.
- **실행 범위:**
  - 배정 r597의 일곱 모듈과 정적 검사를 LF로 돌렸다.
  - CRLF와 GF-10 시험 모듈(`tests/integration/test_inventory.py`, `tests/e2e/test_cli_inventory.py`)은 돌리지 않았다. GF-10은 a-2b1과 겹치는 파일이 0이다.

## 4. root가 볼 것

1. **13470007이 main에 들어간 뒤:** 공개 commit의 바탕이 13470007과 같은지 다시 단언한다. UI-STALE·GF-10 공개 commit의 bytes가 두 tree 기록과 같은지도 단언한다. 다르면 이 도구를 다시 돌린다.
2. **commit 메시지:** `publish-prep/commit-message.txt` `4006a9be`를 그대로 쓸 수 있다. 공개 내용(a-2b1 +/- 줄)이 r1과 같기 때문이다.
3. **원문 목록:** `publish-prep/sources.md`에는 이 r2의 바탕 근거(UI-STALE·GF-10 tree 기록, 이 보고)가 없다. 공개 검토 기록에 실을 때 더할지 정해 달라.
4. **추록 r20 재확인:** r1 보고 §3의 열린 항목 그대로다.
5. **b-2·a-3 후보 쌓기의 `ui/main.py`:** p8 방식 `d3a4a131`은 UI-STALE이 없는 바탕이다. a-2b1이 공개되면 공개 bytes로 다시 고정해야 한다.

## 5. 산출(`build/g-p09a/a2b/b1/publish-prep-r2/`)

| 파일 | 내용 |
|---|---|
| `report.md` | 이 보고 |
| `tools/build_publish_r2.py`, `tools/run.py` | 도구(`run.py`는 r1과 bytes가 같다) |
| `candidate/`(19), `a2b1-publish.diff`, `work/merge-record.json` | 공개 후보, diff, 병합 기록 |
| `runs/` | `static-lf`, `unit-maint`, `ui-s3b`, `migration-backup`, `maintenance-crash`, `gf14`, `ui-stale`, `stale-resolution`, `trees/publish-lf` |
| `sha256.txt` | sha256 |

- **운영:** Git 쓰기·자동 메모리 쓰기·하위 에이전트·`build/` 재귀 열거·검색 0. 임시 파일은 이 폴더 `scratch/`만 쓰고 비웠다.
