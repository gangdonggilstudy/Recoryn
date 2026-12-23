# G-P13b 수동 로컬 모델 후속(S3) — 계약 초안 r1

상태: **초안(DRAFT)**. 제품·시험 코드 변경은 0이다.

- **작성:** rcy-claude-p9(w5:p9, root 배정 r39). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며, 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- **경우의 수:** [cases.md](cases.md)에 있다.
- **재감사 근거(이 세션의 하위 에이전트 2개, 읽기 전용):** `research/lifecycle-guard.md`, `research/ui-response-docs.md`. 결론은 내가 원문으로 다시 확인했다(report §3).
- **기준:** main `9b7ad0a`. 대상 제품 파일은 RECHECK 1 기준 tree와 bytes가 같다(`_artifact_io.py`·`app/inference.py`·`diarization/process.py`). 그래서 검토 문서의 변이 결과를 그대로 쓴다.
- **실행 금지:** 실제 모델 다운로드·실음성·유료 호출. 이 초안은 실행 0이다.

## 0. 근거와 범위

| 출처 | 요구 |
| --- | --- |
| `docs/collaboration/assignments.md:534` G13b 행(PLANNED) | G13R1-01~04, G13R-09 (e)(f)(g)(i), crash 뒤 TEMP 고아 사본 자동 정리(G-P14와 조율)를 목록에 둔다. G13R-08은 G-P09 인계다 |
| root 배정 r39, `build/d06-onboarding/next-wave-survey.md:170` | 제외: G13R-08(G-P09 인계), crash 뒤 TEMP 고아 정리(G-P14와 조율). 배정표 행과 달리 고아 정리는 이 계약에서 뺀다 |
| `docs/reviews/g13-manual-model-review.md:153-163` | G13R-09 (e)(f)(g)(i) |
| 같은 문서 `:225-237` | 변이 MY8·MY1 생존(→ G13R1-03), MX1 생존(→ (i)) |
| 같은 문서 `:245-251`, `:300-361` | R3 판정, R5 (a), R6 G13R1-01~04 |
| `build/d06-onboarding/next-wave-survey.md:162-183` §6 | 목표·추정 파일·역할(p9 계약 → p8 검토 → pA 구현 → pB 검토) |

**범위 밖(이 계약은 다루지 않음).**
- G13R-08: `new_generation()` 제품 호출, 실제 Library 식별자, `release_idle` 결선. G-P09 인계다.
- crash 뒤 TEMP 고아 사본 자동 정리: G-P14와 조율한다. 배정표 행(`assignments.md:534`)에는 있지만, root 배정 r39와 survey `:170`이 이 계약에서 뺐다.
- 검토 문서 본문(`docs/reviews/g13-manual-model-review.md`): 동결이다. 정정은 사례 문서의 새 절에 쓴다.

## 1. 재감사(main `9b7ad0a`, 모두 OPEN)

| 항목 | 판정 | 현재 사실(file:line) |
| --- | --- | --- |
| **G13R1-01** 대기 사본이 공간과 무관하게 남음 | OPEN | `release`(`models/_artifact_io.py:836-845`)는 사용자 수만 줄인다. 예비 검사 `_reserve`(`:628-636`)를 부르는 곳은 복제(`:669`)뿐이다. 대기 사본을 닫는 경로는 `_sweep`(`:729-741`, 다음 획득)·`_retire`(`:768-773`)·`release_idle`(`:848-860`)뿐이다. `release_idle`의 제품 호출자는 종료(`ui/ai_bridge.py:1590`)와 모델 삭제(`ui/models.py:657`) 둘이다. `DesktopAI.tick`(`ai_bridge.py:1354-1445`)에는 공간 검사가 없다. 이미 매 tick(250 ms, `ui/main.py:209`) `model_panel.refresh_cleanup()`(`ai_bridge.py:1357-1359` → `ui/models.py:770-777`)을 부른다 |
| **G13R1-02** 재사용 때 사본 이름 목록을 안 봄 | OPEN | 재사용 경로(`_artifact_io.py:812-822`)는 `_recheck_source`로 원본만 다시 보고 `bundle.sealed` 플래그를 본다. `_exact_listing`(`:617`)은 `:610`·`:897`·`:932`에서만 부른다. child는 load 오류 code만 보낸다(`app/inference.py:123`, detail 없음). 부모는 그 code를 `:272-277`에서 그대로 올리므로 `BUNDLE_CHANGED`와 `BUNDLE_DESCRIPTION`을 구별하지 못한다. T22 digest 불일치는 child가 보내는 code가 아니라 부모 `load()`의 별도 대조 분기다(`:229-232`). 상위 호출자에게는 셋 모두 `MODEL_CHECKSUM_MISMATCH`다. 그 사본은 폐기하지 않고 `release`만 한다(`:298-304`) |
| **G13R1-03** MY8·MY1 생존 | OPEN | `_sweep` 판정 줄 `:738` `if use.users == 0 and (replaced or not use.evidence.valid()):`. 기존 X-15(`tests/unit/test_manual_models.py:1178-1213`)에는 "사용 중이면서 교체·무효"인 record가 없다. 수명 시험에서 `new_generation()`을 부르는 행은 0이다 |
| **G13R-09 (e)** 실제 모달 Esc·세션 변경 | OPEN | `tests/ui/test_manual_model_ui.py:131-137`이 모듈 전체에서 `QMessageBox.question`을 fake로 바꾼다. `:276`에서 Yes·No·Esc가 모두 `Key_Return`이다. 세션 변경은 `processEvents()`(`:272-273`)뿐이다 |
| **G13R-09 (f)** T27 공개 경로 | OPEN | T27(`tests/unit/test_manual_models.py:968-985`)은 순수 함수 `local_result_key`와 registry만 본다. provider 호출 수, checkpoint `processed_chunk_ids`, 원격 `config_key`를 보는 G13 행은 0이다 |
| **G13R-09 (g)** 화자 응답 digest 결속 | OPEN | 화자 응답은 `model_manifest_sha256=config.manifest_sha256`을 되돌린다(`diarization/backend.py:201-206`). 부모도 config 값과 비교한다(`diarization/process.py:84`, `:224-231`). `diarization_files`는 계산한 digest를 버린다(`_artifact_io.py:929` `directory, entries, _ =`). Whisper는 child가 재hash digest를 보내고 부모가 evidence와 대조한다(`transcription/adapters.py:211-212`, `app/inference.py:228-232`). 응답 계약은 `providers/contracts.py`가 아니라 `diarization/contracts.py:104-138` `DiarizationResult`다 |
| **G13R-09 (i)** MX1 생존 | OPEN | guard의 identity·reparse·link 대조(`_artifact_io.py:196` `lstat`, 대조 조건 `:200-205`, 네 항 `:201-204`, 거부 `:206`)를 지워도 통과한다. X-20·X-22의 hook은 bytes 덮어쓰기와 새 이름 추가만 한다. 파일 identity를 바꾸는 행이 없다 |
| **G13R1-04** 문서 정정 | OPEN | 사례 문서 `docs/testing/g13-manual-model-cases.md:506`("둘 중 하나만", "files의 vocabulary.txt 읽기 NOT_RUN")과 `:679`(외부 게이트)가 FIX1 문구 그대로다. 정정 절이 없다. 코드 주석 `models/artifacts.py:37-39`("ambiguous and refused")도 같은 오해를 담는다 |

**재감사에서 새로 확인한 사실(계약에 영향).**
- **사본의 볼륨.** 제품은 `bundle_parent`를 넘기지 않는다. 그래서 복제 대상과 `_reserve`가 보는 볼륨은 **TEMP 볼륨**이다(`_artifact_io.py:669` `parent or Path(tempfile.gettempdir())`). 녹음 라이브러리 볼륨이 아니다. G13R1-01의 "녹음 볼륨 점유"는 TEMP와 라이브러리가 같은 볼륨일 때만 성립한다(Windows 기본 설치에서는 흔하다).
- **lock.** `_LOCK`(`:717`)은 재진입이 안 되고, `_close_now`가 그 lock을 다시 잡는다(`:723`). 새 해제 경로는 `_retire`처럼 lock 안에서 표에서 빼고 lock 밖에서 닫아야 한다. 공간 조회도 lock 밖에서 한다.
- **`_PENDING`은 모듈 전역이다**(`:716`). 정리 대기를 남기는 시험 행은 끝에 정리해야 한다. 그러지 않으면 같은 프로세스의 X-13·X-17·X-21 개수 단언이 깨진다.
- **MY1 처치 행의 함정.** 트리거 획득은 다른 root여야 한다. 같은 폴더면 `replaced`로 닫혀 MY1이 생존한다. 무효 evidence 자신의 `acquire`는 `_sweep` 전에 거부된다(`:801-802`).
- **child 응답 때 폐기하는 대안은 쓰지 않는다**(검토 원문 `:340` "child의 `BUNDLE_CHANGED` 응답 때 폐기"). 부모가 받는 child code로는 `BUNDLE_CHANGED`와 `BUNDLE_DESCRIPTION`을 구별하지 못한다(`inference.py:272-277`). T22 불일치는 부모 자신의 별도 분기(`:229-232`)라 이 응답 처리 지점에 오지 않는다. 또 `tests/unit/test_inference.py:80-86`이 그 오류 뒤 같은 child의 재사용을 단언한다.
- **(e) helper 함정.** `tests/ui/test_basis_a11y_ui.py:118-172`의 `Modals`는 생성 시점의 `QMessageBox.question`을 실물로 잡는다(`:127`). 그런데 `test_manual_model_ui.py`의 모듈 `env`가 이미 fake로 바꿔 둔다. 같은 모듈에 행을 두면 실제 모달이 열리지 않는다.
- **(f) 전제.** "재전송 0"은 직전 live draft가 `stream_complete: True`일 때만 성립한다(`app/ai.py:388-401`). REMOTE_OUTCOME_UNKNOWN 뒤 명시 재개는 `[0, 0, 2000]`으로 재전송하는 것이 현재 계약이다(`tests/ui/test_live_ui.py:229-256`).

## 2. 불변식

- **I1 사용 중 사본 불가침.** 어떤 해제 경로도 `users > 0`인 사본을 닫지 않는다(`_retire` `:770`의 재확인을 재사용).
- **I2 원본·남의 파일 보존.** 사본 정리는 소유 이름만 지운다. 사용자 원본 모델 폴더와 남의 파일은 지우지 않는다.
- **I3 녹음 경로 무변경.** `app/recording.py`·`app/desktop.py`·`capture/*`는 바꾸지 않는다. 이들은 `_artifact_io`를 참조하지 않는다.
- **I4 tick 무예외.** tick에서 부르는 새 검사는 예외를 밖으로 내지 않는다. `ai_bridge.tick()`은 녹음 상태 표시보다 먼저 실행된다(X-1, G11b).
- **I5 다른 bytes 실행 0.** 응답 결속과 이름 목록 검사는 확인된 bytes가 아닌 입력으로 실행되지 않게 한다. 실패는 안전 측(실행 거부)이다.
- **I6 무네트워크.** 실제 모델 다운로드·네트워크·유료 호출 0.

## 3. 단위 분할(한 실패 계약씩)

| 단위 | 유형(`push-units.md:9-14`) | 실패 계약 | 항목 |
| --- | --- | --- | --- |
| **G-P13b-a** | 기능·오류 수정 | 대기 봉인 사본의 해제 조건(공간 부족·이름 목록 변경·교체·무효). 사용 중 사본은 닫지 않는다 | G13R1-01, G13R1-02, G13R1-03, G13R1-04(문서 절, 결정 D12) |
| **G-P13b-b** | 기능·오류 수정 | 화자 응답은 child가 실제로 연 bundle의 digest를 싣고, 부모는 확인 evidence와 대조한다 | G13R-09 (g) |
| **G-P13b-c** | 시험 보강(시험만) | 실제 모달 Esc·모달 중 세션 변경, T27 공개 경로, guard identity(MX1). 제품 변경은 0이다 | G13R-09 (e)(f)(i) |

### 3.1 G-P13b-a 대기 사본 해제 조건

- **파일(5).**
  - `src/recoryn/models/_artifact_io.py`: 새 함수 `release_short_space()`(이름은 구현 계약), 재사용 경로의 이름 목록 검사
  - `src/recoryn/ui/models.py`: `refresh_cleanup`(`:770-777`)에서 새 함수를 부른다
  - `tests/unit/test_manual_models.py`: 새 행
  - `tests/ui/test_manual_model_ui.py`: tick 결선 행
  - `docs/testing/g13-manual-model-cases.md`: 새 절 `§G-P13b-a`. G13R1-04 정정도 같은 절에 넣는다(D12)
- **`ui/ai_bridge.py`는 바꾸지 않는다.** tick이 이미 `refresh_cleanup`을 부르기 때문이다. 그래서 G11b와 파일이 겹치지 않는다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-a1 | **공간 부족 해제(G13R1-01, D1 A).** tick의 `refresh_cleanup`이 새 함수를 부른다. 이 함수는 대기 사본(`users == 0`)마다 그 사본 볼륨의 `free`를 조회한다(사본이 가진 io, `_artifact_io.py:509`). `free < reserve`(`reserve = max(RESERVE_MINIMUM, total × RESERVE_FRACTION // 100)`, `_reserve`와 같은 식)이면 그 사본을 닫는다 | `free == reserve`면 유지, `free == reserve − 1`이면 CLOSED·폴더 삭제다. 사용 중 사본은 공간이 0이어도 유지하고, release 뒤 다음 검사에서 닫는다. 해제 뒤 재복제는 `free ≥ size + reserve`를 요구하므로, 해제와 재복제가 되풀이되지 않는다 |
| C-a2 | **조회 실패(D4 A).** `disk_usage`가 OSError이면 그 대기 사본을 닫는다(`_reserve`의 `DISK_UNKNOWN` 거부와 같은 방향) | 예외가 밖으로 나가지 않는다(I4). 사본은 CLOSED다 |
| C-a3 | **lock 규율.** 공간 조회와 닫기는 `_LOCK` 밖에서 한다. 표에서 빼는 것만 lock 안에서 하고 `users == 0`을 다시 확인한다(`_retire`와 같은 패턴) | 동시 `acquire`와 겹쳐도 사용 중 사본을 닫지 않는다(I1) |
| C-a4 | **재사용 직전 이름 목록 검사(G13R1-02, D6 A).** 재사용 경로가 원본 재검사 뒤 `_exact_listing(bundle.directory, 소유 이름)`(`listdir` 1회)을 한다. 다르면 그 record를 `_retire`하고 새로 복제한다 | 이번 Job은 새 사본으로 진행한다. 옛 사본의 소유 이름은 지워지고, 남의 파일은 보존된다. 옛 사본은 `CLEANUP_PENDING`이 된다. 새 복제는 예비 검사를 거친다(부족하면 `RESOURCE_EXHAUSTED/DISK_RESERVE`) |
| C-a5 | **`_sweep` 수명 규칙 시험(G13R1-03).** 제품 동작은 바꾸지 않는다. 사용 중이면서 교체·무효인 record는 닫지 않는다(MY8). 무효 evidence의 대기 사본은 다음 획득에서 닫는다(MY1) | cases a 가족 행이 두 변이를 죽인다 |
| C-a6 | **문서 정정(G13R1-04, D12 A).** 사례 문서 새 절에서 `:483`·`:506`·`:679`를 인용해 정정한다. 기존 문장은 고치지 않는다(append-only 관례 `:351`, `:475`) | 정정 내용은 다음 두 가지다. ① "두 vocabulary가 다 있으면 SDK는 json을 쓰고 txt를 무시한다. G13은 쓰이지 않는 입력을 확인 digest에 넣지 않으려고 거부한다(G13 정책)." ② 외부 게이트를 "실가중치·실모델 파일 목록"으로 좁힌다. detail 코드 `VOCABULARY_AMBIGUOUS`는 이름을 바꾸지 않는다(X-08 시험과 UI 문구가 쓴다) |

### 3.2 G-P13b-b 화자 응답 digest 결속

- **파일(7).**
  - `src/recoryn/diarization/contracts.py`: `DiarizationResult`에 `model_artifact_digest: str = ""`를 더하고, `__post_init__` 형식 검사(`:132-134`)에 포함한다
  - `src/recoryn/models/_artifact_io.py`: `diarization_files`가 재계산 digest도 돌려준다(`whisper_files`와 같은 모양)
  - `src/recoryn/diarization/backend.py`: `bundle_models`(`:83-94`)가 받은 digest를 결과에 싣는다(`:201-206`)
  - `src/recoryn/diarization/process.py`: `_decode`(`:64-98`)의 키 집합에 새 필드를 넣고, 기대 digest를 `self.model_evidence.snapshot.artifact_digest`로 대조한다(`:224-231`)
  - 신규 `tests/unit/test_g13b_diarization_digest.py`, 그리고 `tests/integration/test_diarization_independent.py`(decode 표 `:396-437` 적응)
  - 문서 절 `§G-P13b-b`(사례 문서에 추가)
- **`ui/ai_bridge.py`는 바꾸지 않는다(D8 A).** bridge 2차 대조와 checkpoint 기록은 하지 않는다. bridge 수준 fake 결과 시험 7곳(`DiarizationResult` 직접 생성)은 기본값 `""`라서 바뀌지 않는다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-b1 | child가 실제로 연 bundle의 재계산 digest를 응답에 싣는다 | 정상 응답의 `model_artifact_digest` = 확인 evidence의 `artifact_digest` |
| C-b2 | 부모는 응답 digest를 **확인 evidence**와 대조한다. config나 description 값과 비교하지 않는다 | 다르면 결과를 버리고 child를 정리한다. 오류 code는 D7이다 |
| C-b3 | decode는 새 키를 정확히 요구한다 | 키 누락·초과·형식 불량은 `DIARIZATION_RESULT_INVALID`(`process.py:98`) |
| C-b4 | 한계 기록 | 응답 결속은 부모 → child 채널 혼동(다른 bundle 설명 전달)을 막는다. child가 hash를 건너뛰는 결함은 막지 못한다(Whisper T22와 같은 한계). 그래서 child가 description digest를 되돌리는 변이는 정상 경로에서 등가다(cases MGb-4) |

### 3.3 G-P13b-c 시험 보강(시험만)

- **파일(4, 모두 신규 시험 + 문서 절).**
  - 신규 `tests/ui/test_g13b_real_modal_ui.py`: (e). 모듈을 분리해 `Modals` 함정을 피한다
  - 신규 `tests/ui/test_g13b_live_terms_ui.py`: (f). `tests/ui/test_live_ui.py`의 `ui` fixture와 helper를 import한다
  - 신규 `tests/unit/test_g13b_guard_identity.py`: (i)
  - 문서 절 `§G-P13b-c`(사례 문서에 추가)
- **제품 변경은 0이다.** 공개 때 모든 행이 HEAD에서 PASS여야 한다(`push-units.md:45`). 한 행이라도 HEAD에서 FAIL하면 제품 결함이므로, root가 원인 수정 단위를 따로 배정한다.

| ID | 요구 | 기대 |
| --- | --- | --- |
| C-c1 | **(e)** 실제 `QMessageBox.question`을 키보드로 답한다(`Modals` 선례: Yes는 Tab+Space, No는 기본 버튼 Enter, Esc). 모달 중 MainWindow의 세션 선택을 바꾼다 | 기본 버튼은 No다. No·Esc는 확인 기록 0이고 Yes만 기록한다. 세션 변경은 모델 확인에 영향 0이다(모델 확인은 세션 입력이 아님, `test_manual_model_ui.py:273`). 전송 grant 부수효과 0이다(C 가족 계약 oracle이 아직 단언하지 않는 항목) |
| C-c2 | **(f)** 공개 경로에서 terms만 바뀐 재확인 뒤 live 재개를 본다 | provider 호출 `[0, 2000]`(재전송 0)이다. 두 draft의 `stream_scope.config_key`가 같고 `processed_chunk_ids`는 2개다. `privacy_panel.config_key("stt", session_id=…)`는 불변이다. 전제는 직전 draft의 `stream_complete: True`다 |
| C-c3 | **(i)** 첫 파일 guard 직전에 bundle 밖으로 실제 hardlink를 만든다(`ArtifactIo.guard` override + `os.link`, 선례 `tests/integration/test_model_bundle.py:511-513`·X-20·X-22) | `MODEL_CHECKSUM_MISMATCH/GUARD_IDENTITY`다. bundle 부모는 비고 원본은 무손상이다. MX1 아래에서는 `check_path`의 `PATH_LINK`(`CAPABILITY_UNSUPPORTED`)로 바뀌어 죽는다 |

## 4. 구현 순서와 파일 겹침

| 순서 | 근거 |
| --- | --- |
| **a → b** | 같은 `_artifact_io.py`와 같은 사례 문서를 쓴다 |
| **c**는 언제든 가능(사례 문서 절만 직렬) | 시험 파일이 모두 신규다 |
| **G11b와 무관** | 세 단위 모두 `ui/ai_bridge.py`를 바꾸지 않는다. 단 D8을 B(bridge 2차 대조)로 정하면 b는 G11b 공개 뒤에 한다 |

- **다른 단위와의 겹침.**
  - `ui/models.py`: G-P09b의 파일 목록(`g09-migration-backup-cases.md:388`)에 없다.
  - `_artifact_io.py`·`diarization/*`: 진행 중인 다른 배정과 겹침을 찾지 못했다(배정표 기준). 배정 때 root가 다시 확인한다.
- **역할**(survey §6): p9 계약 → p8 검토 → pA 구현 → pB 검토. 이 초안의 비작성자 검토는 p9가 아닌 세션이 한다.

## 5. root 결정 목록

| ID | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- |
| D1 | G13R1-01 해제 시점 | **A tick 공간 검사**(`refresh_cleanup` 결선) / B 실시간 전사 꺼짐 / C 일정 시간 미사용 / D `acquire`·`release` 시점만 | **A.** 혼자 G13R1-01을 닫는 것은 A뿐이다. D만으로는 Job 없이 녹음만 하는 R5 시나리오를 못 본다. D를 보완으로 함께 둘지는 구현 계약에서 정한다 |
| D2 | 기준 볼륨 | **A 사본 자기 볼륨(TEMP)** / B 녹음 라이브러리 볼륨도 함께 본다 | **A.** 사본이 실제로 점유하는 곳이다. TEMP와 라이브러리가 다른 볼륨이면 해제해도 녹음 공간은 늘지 않는다. 이 경우를 문서에 적는다 |
| D3 | 검사 빈도 | **A 매 tick**(대기 사본마다 `GetDiskFreeSpaceExW` 1회) / B n초마다(시계 seam 필요) | **A.** 대기 사본은 보통 0~2개다. UI 스레드 비용은 구현 때 잰다 |
| D4 | 공간 조회 실패 | **A 해제** / B 유지 | **A.** `_reserve`의 `DISK_UNKNOWN` 거부와 같은 방향이다 |
| D5 | 해제 때 UI 스레드 동기 삭제(수 GB) | **A 그대로**(선례 `delete_selected` `ui/models.py:655-657`) / B worker로 | **A.** 시간은 구현 때 재고 관찰로 남긴다 |
| D6 | G13R1-02 불일치 때 | **A 옛 사본 retire + 새 복제로 이번 Job 진행** / B 이번 Job을 `BUNDLE_CHANGED`로 거부하고 폐기만 | **A.** 사용자가 다시 확인할 수 없는 막힘(검토 R6)을 바로 푼다 |
| D7 | (g) 불일치 오류 code | **A `DIARIZATION_MODEL_CHECKSUM`**(화자 도메인, `process.py:275`) / B `MODEL_CHECKSUM_MISMATCH`(Whisper와 같음) / C `DIARIZATION_RESULT_INVALID` | **A.** 화자 경로의 기존 checksum code다 |
| D8 | (g) bridge 2차 대조·checkpoint 기록 | **A 하지 않음** / B 함(`ai_bridge.py:1112-1125`, 저장 형식 변경) | **A.** 부모 process 대조로 충분하다. `ai_bridge.py`(G11b와 같은 파일)를 피한다 |
| D9 | (g) child의 config manifest와 bundle `manifest.json` 교차 검사 | A 포함 / **B 범위 밖 관찰** | **B.** 범위를 늘린다. 별도 관찰로 둔다 |
| D10 | (e) 행의 모듈 | **A 신규 모듈** / B 기존 모듈에서 fake 해제 | **A.** `Modals` 함정을 피한다 |
| D11 | (i) guard index·volume 하위 분기 | **A 이번에는 hardlink 행만**(MX1 정의대로 네 분기 동시 제거를 죽인다) / B guard `:196`의 `path.lstat()`를 `io.stat(path)`로 바꿔 하위 분기 seam을 만든다(제품 변경) | **A.** c를 시험만으로 유지한다. 하위 분기 단독 변이는 실제 NTFS에서 share-read handle이 이름 변경을 막아 트리거가 드물다. 관찰로 남긴다 |
| D12 | G13R1-04 위치 | **A a의 문서 절에 함께** / B 별도 문서 단위 | **A.** 문서만 바뀌는 작은 항목이다. 코드 주석 `models/artifacts.py:37-39` 정정은 a의 파일 집합에 넣지 않는다(문서만). 원하면 a에 파일 1개를 더한다 |

## 6. 범위 밖 관찰

- **OBS-13b-1.** `ui/models.py`의 `delete_selected`(`:639-658`)는 확인 모달 **전**에만 `can_modify()`를 본다. 같은 파일 `remove_gpu`(`:367-370`)는 모달 뒤에 다시 검사한다. 모델 삭제(L 가족) 범위의 후보다.
- **OBS-13b-2.** C 가족 144행 중 실제로 다른 동작은 48행이다. Esc 48행은 No 행과 입력이 같고, 세션 change 72행은 keep 행과 동작이 같다(검토 G13R-09 (e)의 결과). c의 E 행이 실제 구분을 더한다. 기존 분모는 바꾸지 않는다.
- **OBS-13b-3.** (g)의 D9(manifest 교차 검사).
- **OBS-13b-4.** TEMP와 라이브러리가 다른 볼륨일 때의 녹음 공간(D2).

## 7. 미검증·한계

- 재감사는 정적 읽기다. 변이 결과는 검토 문서 RECHECK 1(같은 bytes tree)의 것을 썼다.
- 다음은 실행하지 않았다.
  - 수 GB 사본 해제의 UI 스레드 시간
  - 실제 NTFS에서 hardlink guard 거부
  - 실제 모달 키 동작
  - live 재개 공개 경로
- 실가중치 모델, 실음성, 네트워크는 이 계약 범위에서 쓰지 않는다(외부 게이트).
