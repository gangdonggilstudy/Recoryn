# GS-P01-OBS1-FIX r2 체크포인트(root 긴급 공지: 공유 계정 주간 한도 97%, 2026-12-23)

- **배정:** root r15 GS-P01-OBS1-FIX r2. pA 비작성자 검토 `review-pa-r1/report.md`(sha256 `8b2d7229…`, CHANGES_REQUESTED S2 2 / S3 3)에 대응한다.
- **작성자:** rcy-claude-p8(w5:p8, Claude).
- **이전 배정 G-P12c(r14):** r15 지시로 멈췄다. 체크포인트는 `build/g-p12c/checkpoint.md`다. 순서는 이 단위 r2를 끝낸 뒤 G-P12c다.
- **멈춘 지점:** 분석과 설계까지 끝났다. r2 후보 파일, 시험 실행, 사본 tree, 하위 에이전트는 모두 0이다. 이 폴더의 파일은 이 체크포인트뿐이다. 미완 실행은 없다.

## 1. 끝난 것

- pA 검토 원문 전부, r1 후보 시험·문서·변이 정의(`work/mutants.py`), r1 후보 main.py의 `operation`·`_recording_live`·`_update_controls`·`_finalize_allowed`를 읽었다.
- 제품 코드(BASE `4d7b297` blob, scratchpad 사본)를 읽었다: `app/desktop.py`의 `capture_progress`·`stop`·`close`, `app/recording.py`의 `stop`·`_consume`·`health_snapshot`, `storage/library.py`의 `_live`·`_writer_intent`·`_writer_names`·`_index_current`.
- **RV1-01 원인 확인:**
  - `DesktopRecorder.stop`은 `recording.stop` 결과가 `finalized: False`(health DEFERRED, DB PAUSED)여도 `_control_mode = "ENDED"`로 바꾼다.
  - `CaptureProgress`에는 finalized 여부가 없다. `manifest_sync_pending`은 정상 확정에서도 True일 수 있어 구별 수단이 못 된다.
  - r1의 "ENDED = 메모리상 비활성" 규칙이 틀렸다.
- **RV1-02 기제 확인(코드 근거, 실행 확인은 아직):**
  - 잔여 `.tmp-`가 생기면 `Library._writer_names`가 `ValidationError("Incomplete deletion intent")`를 낸다. 그러면 `_live`가 DHU를 낸다.
  - writer의 `_consume`은 block마다 `ChunkWriter.append`(intent 검사)를 한다.
  - `windows.recording()`의 `Source.start`가 낸 첫 block을 writer가 **잔여 생성 전에 append했으면** writer는 깨끗하다(W0). 첫 정지는 `recording.stop` 첫 `get_session`에서 DHU로 끝나고, 치유 뒤 첫 닫기가 완료된다.
  - **잔여 뒤에 append하면** writer 오류가 난다(W1, storage_failed True). `_mark_interrupted`도 DHU로 실패해 DB는 RECORDING에 남는다. 그래서 치유 뒤 첫 닫기는 `_drain` → `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`로 실패하고, 두 번째 닫기가 완료된다.
  - `_checkpoint_health` 실패는 `_defer_health`로 바뀌므로 writer 오류를 만들지 않는다. pA의 결론과 같다.

## 2. 정한 설계(아직 코드·문서에 반영하지 않음)

경우의 수 문서를 먼저 고친다. `case-space.md`를 복사해 `r2/candidate/docs/testing/gs-p01-obs1-cases.md`로 만들고 r2 개정 절을 붙인다.

1. **RV1-01(S2) 수정안 (a):** `_recording_live`에서 `if mode == "ENDED": return False` 두 줄을 지운다. 그러면 ENDED도 STOPPING처럼 저장소를 읽는다.
   - DEFERRED(DB PAUSED)이면 활성: 정지·일시정지가 열리고 시작·장치는 닫힌다. 두 번째 정지가 FINALIZED로 끝난다(BASE와 같은 동작).
   - 정상 확정(DB FINALIZED)이면 비활성이다.
   - 읽기가 실패하면 알 수 없음이다.
   - 메모리 단락은 STARTING·ACTIVE·PAUSED만 남긴다. RV1-04(a)의 ACTIVE + DB INTERRUPTED는 정지가 소스를 해제하므로 의도된 동작으로 유지하고, 문서에 pA probe 결과와 함께 적는다.
   - 이 수정으로 r1 변이 X6은 수정 방향이 되므로 폐기한다.
2. **새 행 OB-08 DEFERRED-STOP:** pA `probe/r4`와 같은 주입을 쓴다. library 인스턴스의 `capture_health_pending`이 True를 내고, `recover_session`이 1회 예외를 낸다. 둘 다 worker thread에서 불린다.
   - 기대: 첫 정지 뒤 mode ENDED, DB PAUSED, 컨트롤 LIVE(정지·일시정지 활성, 시작·장치 비활성), 현재 세션 확정 버튼 비활성.
   - 이어서 두 번째 정지 → DB FINALIZED, 컨트롤 IDLE.
   - 예상 결과: BASE PASS, r1 FAIL, r2 PASS.
   - 새 변이 X9 "ENDED를 무조건 비활성"(= r1 형태)으로 확인한다.
3. **RV1-02(S2) OB-05 분할:** 시험 seam으로 `recoryn.app.recording.ChunkWriter`를 감싼다. subclass의 `append`가 끝나면 Event를 set하고, `monkeypatch.context` 안에서 쓴다.
   - **OB-05a W0:** 첫 append 완료를 기다린 뒤 잔여를 만든다. 정지 → STOPPING, 알 수 없음 컨트롤 → 치유 → 첫 닫기 완료.
   - **OB-05b W1:** 잔여를 만든 뒤 `source.emit()`로 block을 하나 더 낸다. `capture_progress().storage_failed`가 True가 될 때까지 기다린다. 정지 → STOPPING, 알 수 없음 → 치유 → 첫 닫기 실패(busy False, `_closing` False, 경고에 STORAGE_FAILED) → 두 번째 닫기 완료(시도 상한 2).
   - "writer 실패 녹음은 닫기가 두 번 필요하다"는 범위 밖 관측으로 root에 넘긴다.
4. **RV1-03(S3):** RM-03을 5종으로 parametrize한다: `ValidationError(DHU)`, `StateConflict`, `KeyError`, `OSError`, `sqlite3.Error`. `ReadFailure`의 always 모드가 지정한 예외를 낸다.
   - RM-02는 oracle을 "ENDED + 읽기 실패 → 호출 1, 알 수 없음"으로 바꾼다.
   - 새 RM-04 "ENDED + FINALIZED 읽기 성공 → 호출 1, IDLE"을 더한다.
   - 새 변이 X10~X13은 except 목록에서 KeyError, ValueError, OSError, sqlite3.Error를 하나씩 뺀 것이다(기존 X7은 ValueError 제거와 같으므로 정리한다).
   - R1 15행이 접히는 대응은 문서 §3에 적는다.
5. **RV1-05(S3):** 새 행 OB-09 STOP-RESIDUE-HEAL-PAUSED를 더한다. 일시정지(`pause_resume`) 뒤 잔여 → 정지 → 알 수 없음 → 치유 → 첫 닫기 완료. PAUSED에서는 drain이 끝나 writer가 idle이라 결정적이다. root 대응표의 Q5×P를 충족한다.
6. **RV1-04(S3):** (a) 보고 §4.2의 "드문 경우" 표현을 writer·sealer 실패 주 경로와 pA probe 관측으로 고친다. (b) 문서 §5의 RM-03 서술을 "always wrapper 주입"으로 고친다.
7. **작성자 게이트:**
   - BASE·r1·r2 세 사본에서 새 시험을 실행한다. 행별 예상(BASE FAIL→r2 PASS, 회귀 행은 r1 FAIL→r2 PASS)을 표로 대조한다.
   - LF·CRLF r2 PASS를 확인한다.
   - 변이 X1~X5·X7~X13을 다시 실행한다.
   - ruff·format·mypy를 돌린다.
   - 관련 기존 25 모듈을 LF·CRLF로 다시 실행한다. 기존 25 모듈은 3287개라 HEAVY 기준(1000개 이상 모듈)에 들지는 않지만 오래 걸리므로 하위 에이전트 1개에 맡긴다. a11y 1254는 HEAVY라 root 승인이 필요하다.
   - 결정성: OB-05a·b 각 10회 반복한다.

## 3. 다음 할 일 순서

1. 메모리를 확인한다(RAM 6 GB 미만 또는 커밋 여유 2 GB 미만이면 보류).
2. 경우의 수 문서 r2를 작성한다(코드보다 먼저).
3. r2 후보 main.py를 만든다(r1 후보 + §2-1의 2줄 삭제, 정확 치환 1회 단언). 이어서 시험 r2를 작성한다.
4. 사본을 만든다: 4d7b297 archive LF와 CRLF, r1 후보 사본, r2 후보 사본, 변이 사본.
5. §2-7의 게이트를 실행한다.
6. `response.md`(RV1-01~05 대응표)와 `report.md`(첫 줄 REVIEW_READY 또는 BLOCKED)를 쓴다.
7. 사본 tree를 지운다(증거는 남긴다).
8. G-P12c를 재개한다(`build/g-p12c/checkpoint.md`).

## 4. 후보 파일과 sha256

- **r1 후보(보존, 고치지 않음):** `build/gs-p01-obs1-fix/candidate/`
  - `src/recoryn/ui/main.py` `a738307cad3d2929302980fb8b9ac43e14f2d18e229f14412db8b3f792a9e368`
  - `tests/ui/test_operation_busy_ui.py` `e7283087a7405ddcaf39a4aced5f26f3bef6e653d716b15e79d31d42743a0681`
  - `docs/testing/gs-p01-obs1-cases.md` `72ce1eb301bc3c6ae19a25f1ffe1faa3594f58d19b876509a17ea8215cc10770`
- **BASE:** `4d7b297`(이제 main). `src/recoryn/ui/main.py` LF `47dc60f4…`.
- **r2 후보:** 아직 없음.

## 5. 주의

- RM-02의 r1 oracle(ENDED 호출 0, IDLE)은 r2에서 뒤집힌다. r1 대비 기대값 변경으로 문서와 응답에 명시한다.
- OB-08 주입 함수(`capture_health_pending`, `recover_session`)는 worker thread에서 불린다. `monkeypatch.setattr`은 library 인스턴스에 하고, 행이 끝나면 복구한다.
- OB-05b의 W1 강제는 잔여 생성 뒤 `source.emit()`가 True를 돌려줘야(queue 수락) 성립한다. emit 반환값과 `storage_failed` 대기를 함께 단언한다.
- 사본 작업은 커밋 메모리 규칙을 따른다. 동시 시험은 2개 이하, 하위 에이전트는 2개 이하로 둔다. 끝나면 사본 tree와 pytest-temp를 지운다.
- 쓰기는 `build/gs-p01-obs1-fix/r2/` 안에서만 한다. Git은 읽기만 하고, Claude 자동 메모리에는 쓰지 않는다.
