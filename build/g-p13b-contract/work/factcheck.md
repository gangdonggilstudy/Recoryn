FACTCHECK — OK 96 / LINE 7 / WRONG 4 / UNCHECKABLE 1

# G-P13b 계약 r1·사례 r1 사실 대조

- 기준: main `9b7ad0a8c85d7e6ddbd2a922e80c185bbe1af13c`. 추적 파일의 작업 트리와 HEAD 차이는 0이다(`git diff --stat 9b7ad0a -- src tests docs` 빈 출력).
- 방법: 원문 읽기만 했다(Read·Grep·sed·`git rev-parse <tree>:<path>`·`git diff --stat`). pytest·제품 코드·probe는 실행하지 않았다. 네트워크는 0이다.
- 대상: `build/g-p13b-contract/contract.md`(C), `build/g-p13b-contract/cases.md`(K), `work/case-ids.json`.
- 판정 범위: 인용 file:line과 그 주장, 문서 안 행 수·ID·변이 대응이다. 설계 판단은 평가하지 않았다.
- 변이 판정(MY8·MY1·MLA-7·MX1)은 실행 없이 코드를 손으로 따라간 결과다.

| 번호 | 문서와 위치 | 인용 | 주장 요지 | 판정 | 원문 근거 |
| --- | --- | --- | --- | --- | --- |
| 1 | C 머리 L8 | RECHECK 1 tree | `_artifact_io.py`·`app/inference.py`·`diarization/process.py`가 RECHECK 1 tree와 bytes가 같다 | OK | 검토 `:201` tree `2d25249b…`. 세 파일 blob이 HEAD와 같다(`763aa224`, `d390a241`, `b780c5f2`). 관찰: 그 뒤 `ui/models.py` +1행(`self.preview.clear()`, `:572`)과 `tests/ui/test_manual_model_ui.py` fixture 1곳(`:512-514`)이 바뀌었다. 둘 다 변이 구간과 무관하다 |
| 2 | C §0 L15 | `assignments.md:534` | G13b PLANNED. 항목은 G13R1-01~04와 G13R-09 (e)(f)(g)(i). 제외는 G13R-08과 crash 뒤 TEMP 고아 정리 | **WRONG**(부분) | PLANNED와 G13R-08 G-P09 인계는 맞다. 그러나 이 행은 TEMP 고아 정리를 G13b **항목으로 나열**한다: "(i)·MX1 guard 이름·identity 변이 seam, crash 뒤 TEMP 고아 사본 자동 정리(G-P14와 조율). G13R-08(…)은 G-P09 인계." "제외" 표현은 survey `:170`의 것이다 |
| 3 | C §0 L16 | 검토 `:153-163` | G13R-09 (e)(f)(g)(i) | OK | `:153` 제목, `:159`~`:163`이 (e)~(i)이다 |
| 4 | C §0 L17 | 검토 `:225-237` | MY8·MY1 생존, MX1 생존 | OK | `:231` MX1 생존, `:236` MY8 생존, `:237` MY1 생존 |
| 5 | C §0 L18 | 검토 `:245-251`, `:300-361` | R3 판정, R5 (a), R6 G13R1-01~04 | OK | R3 표는 `:241-252`이고, 인용 범위가 G13R-03~09 행을 덮는다. R5 `:300`, R5(a) `:302-310`, R6 `:321-355`. `:357-361`은 R7이다 |
| 6 | C §0 L19 | survey `:162-180` §6 | 목표, 추정 파일, 역할(p9→p8→pA→pB) | LINE | 역할은 `:183`("p9 경우의 수·계약 → p8 검토 → pA 구현 → pB 검토")에 있다. 맞는 범위는 `:162-183`이다 |
| 7 | C §1 G13R1-01 | `_artifact_io.py:836-845` | `release`는 사용자 수만 줄인다 | OK | `:841-844`에서 등록된 bundle은 `users`만 줄이고 True를 돌려준다. 미등록 bundle만 `:845` `_close_now`로 간다 |
| 8 | C §1 G13R1-01 | `:628-636`, `:669` | `_reserve`의 호출자는 복제(`:669`)뿐이다 | OK | `_reserve(` grep(src): 정의 `:628`, 호출 `:669` 1곳 |
| 9 | C §1 G13R1-01 | `_sweep` `:729-741`, `_retire` `:768-773`, `release_idle` `:848-860` | 대기 사본을 닫는 경로는 이 셋뿐이다 | OK | 범위가 맞다. `release_idle`은 `:861` `return cleanup_pending()`에서 끝난다. 그 밖의 `:806-808`은 봉인 아닌 record를 표에서 뺄 뿐이고, `:832`는 미등록 중복 사본이다 |
| 10 | C §1 G13R1-01 | `ai_bridge.py:1590`, `ui/models.py:657` | `release_idle`의 제품 호출자는 종료와 모델 삭제 둘이다 | OK | src grep에서 `release_idle()` 호출은 두 곳뿐이다 |
| 11 | C §1 G13R1-01 | `ai_bridge.py:1354-1445` | `DesktopAI.tick`에 공간 검사가 없다 | OK | `class DesktopAI` `:322`, `tick` `:1354`~`:1445` `self._live_tick()`. ai_bridge에 `disk_usage`가 0건이다 |
| 12 | C §1 G13R1-01 | `ui/main.py:209`, `ai_bridge.py:1357-1359`, `ui/models.py:770-777` | 250 ms마다 tick이 `refresh_cleanup`을 부른다 | OK | `:209` `self.timer.start(250)` → `_tick` `:1447` `self.ai_bridge.tick()` → `:1357-1359` → `refresh_cleanup` `:770-777` |
| 13 | C §1 G13R1-02 | `_artifact_io.py:812-822` | 재사용은 `_recheck_source`로 원본만 보고 `bundle.sealed`를 본다 | OK | `:814` `_recheck_source`, `:820` `use.bundle.sealed` |
| 14 | C §1 G13R1-02 | `:617`, `:610`·`:897`·`:932` | `_exact_listing` 호출은 이 셋뿐이다 | OK | src grep 결과가 같다 |
| 15 | C §1 G13R1-02 | `app/inference.py:123` | child는 load 오류 code만 보낸다 | OK | `replies.put((token, error.code if request == "load" else "INFERENCE_PROCESS_FAILED"))` |
| 16 | C §1 G13R1-02 | `inference.py:273-278` | 부모는 `MODEL_CHECKSUM_MISMATCH` 하나로 받아 구별하지 못한다 | OK | `_LOAD_CODES` `:22-30`에 MODEL_CHECKSUM_MISMATCH가 있다. child의 BUNDLE_CHANGED(`_artifact_io.py:910`)·BUNDLE_DESCRIPTION(`:879`)·SOURCE_CHANGED_DURING_READ(`:272`)는 같은 문자열이다. 주의: "digest 불일치"가 T22를 뜻한다면 #40과 같은 문제다 |
| 17 | C §1 G13R1-02 | `inference.py:298-304` | 폐기하지 않고 `release`만 한다 | OK | `close()` `:298-304` → `release(bundle)`. `_retire` 호출은 없다 |
| 18 | C §1 G13R1-03 | `_artifact_io.py:738` | 판정 줄 문구 | OK | `if use.users == 0 and (replaced or not use.evidence.valid()):` |
| 19 | C §1 G13R1-03 | `test_manual_models.py:1178-1213` | X-15에 "사용 중이면서 교체·무효" record가 없다 | OK | `:1208` `other`는 다른 root라 replaced가 False이고 replacement는 유효하다. `:1211` 시점의 replacement는 `:1209`에서 이미 release됐다 |
| 20 | C §1 G13R1-03 | — | 수명 시험에서 `new_generation()`을 부르는 행은 0이다 | OK | 호출은 unit `:348`(A 가족)·`:693`(T-13), integration `:1007`(I 가족), ui `:257`·`:271`(C 가족), property `:186`뿐이다. L 가족(`test_model_bundle.py:639-803`)·X-15·X-17에는 없다 |
| 21 | C §1 (e) | `test_manual_model_ui.py:131-137` | 모듈 전체에서 `QMessageBox.question`을 fake로 바꾼다 | OK | `Env.__init__` `:137` `mp.setattr`이 module 범위 fixture `env`(`:180-190`)에서 실행된다 |
| 22 | C §1 (e) | `:276` | Yes·No·Esc가 모두 `Key_Return`이다 | OK | 원문 그대로다 |
| 23 | C §1 (e) | `:272-273` | 세션 변경은 `processEvents()`뿐이다 | OK | 원문 그대로다 |
| 24 | C §1 (f) | `test_manual_models.py:968-985` | T27은 순수 함수 `local_result_key`와 registry만 본다 | OK | `:972`~`:984` |
| 25 | C §1 (f) | — | provider 호출 수·`processed_chunk_ids`·원격 `config_key`를 보는 G13 행은 0이다 | OK | G13 시험 4파일에서 `processed_chunk_ids`·`config_key`가 0건이다. `.calls`는 SDK factory와 IO spy다 |
| 26 | C §1 (g) | `diarization/backend.py:201-206` | 응답이 `config.manifest_sha256`을 되돌린다 | OK | `:205` |
| 27 | C §1 (g) | `process.py:84`, `:224-231` | 부모도 config 값과 비교한다 | OK | `:84` `!= manifest_hash`, `:230` `self.config.manifest_sha256` |
| 28 | C §1 (g) | `_artifact_io.py:929` | `diarization_files`가 digest를 버린다 | OK | `directory, entries, _ = _description_entries(description, DIARIZATION)` |
| 29 | C §1 (g) | `transcription/adapters.py:211-212`, `app/inference.py:228-232` | Whisper는 child가 digest를 보내고 부모가 evidence와 대조한다 | OK | `adapters.py:145`·`:172` `whisper_files`의 digest → `:212`. 부모 대조는 `:229-232`다(`:228`은 facts 형식 검사) |
| 30 | C §1 (g) | `diarization/contracts.py:104-140` | `DiarizationResult`는 여기 있고 `providers/contracts.py`에는 없다 | LINE | 파일이 138행이다. 클래스는 `:104-138`(decorator `:104`, class `:105`)이다. src 전체에서 class 정의는 1곳뿐이다 |
| 31 | C §1 (i) | `_artifact_io.py:194-205` | guard의 identity·reparse·link 대조 | LINE | 대조 조건은 `:200-205`(네 항 `:201-204`)이고 raise는 `:206`이다. `:194-199`는 정보 구조, `lstat`, `GetFileInformationByHandle` 준비 단계다. 사례 c.2는 `:201-204`로 적어 두 문서가 다르다 |
| 32 | C §1 (i) | X-20·X-22 | hook은 bytes 덮어쓰기와 새 이름 추가만 한다 | OK | `test_manual_models.py:1316-1323` `path.write_bytes`, `:1338-1342` `extra.bin` |
| 33 | C §1 G13R1-04 | `g13-manual-model-cases.md:506`, `:679` | FIX1 문구("둘 중 하나만", vocabulary.txt NOT_RUN, 외부 게이트)가 그대로다 | OK | `:506` "(둘 중 하나만)" … "실가중치 외부 게이트(NOT_RUN)다", `:679` 외부 게이트 문장 |
| 34 | C §1 G13R1-04 | — | 정정 절이 없다 | OK | 문서에 `G13R1` 문자열이 0건이다. 마지막 절은 F7(`:683`)이다 |
| 35 | C §1 G13R1-04 | `models/artifacts.py:37-39` | 주석 "ambiguous and refused" | OK | `:39` |
| 36 | C §1 새 사실(볼륨) | `_artifact_io.py:669` | 제품은 `bundle_parent`를 넘기지 않으므로 TEMP 볼륨이다 | OK | `ai_bridge.py:257` `LocalSTTProcess(self.model_path, model_evidence=…, **options)`의 options는 device·gpu_runtime·device_index·compute_type다. `:275` `LocalDiarizationProcess(self.config, model_evidence=…)`. `mkdtemp(None)`도 TEMP다 |
| 37 | C §1 새 사실(lock) | `:717`, `:723` | `_LOCK`은 재진입이 안 되고 `_close_now`가 다시 잡는다 | OK | `:717` `threading.Lock()`, `:723` `with _LOCK:` |
| 38 | C §1 새 사실 | `:716` | `_PENDING`은 전역이고, 남기면 X-13·X-17·X-21 개수 단언이 깨진다 | OK | X-13 ui `:663-689`(PENDING_TEXT "1개" `:646`), X-17 unit `:1262-1270`, X-21 ui `:693-706` |
| 39 | C §1 새 사실 | `:801-802` | MY1 함정: 같은 폴더면 replaced로 닫히고, 무효 evidence는 `_sweep` 전에 거부된다 | OK | `:737` `replaced = same_place and … record != keep.record_id`. 새 확인은 새 uuid(`artifacts.py:337`)라 같은 root이면 replaced가 True다. `:801-802`가 `:804` `_sweep`보다 먼저 거부한다 |
| 40 | C §1 새 사실 | `inference.py`(위치 미기재) | child 응답 code는 BUNDLE_CHANGED·BUNDLE_DESCRIPTION·**T22 불일치**를 구별하지 못한다 | **WRONG**(부분) | child가 보내는 문자열(`:272-277`)에서 BUNDLE_CHANGED와 BUNDLE_DESCRIPTION을 구별할 수 없다는 것은 맞다. T22는 child가 보내는 code가 아니다. 부모 `load()`가 직접 대조하는 별도 분기(`:229-232` `self.close()` → `raise ProviderError("MODEL_CHECKSUM_MISMATCH")`)다. 그래서 child 응답 처리 지점에는 T22가 오지 않는다. 상위 호출자에게는 셋 모두 같은 code다. 검토 원문의 대안은 "child의 `BUNDLE_CHANGED` 응답 때 그 record를 폐기"다(`:340`) |
| 41 | C §1 새 사실 | `tests/unit/test_inference.py:80-86` | 그 오류 뒤 같은 child 재사용을 단언한다 | OK | `:86` `assert reused._process is child and child.is_alive()` |
| 42 | C §1 새 사실 | `test_basis_a11y_ui.py:118-172`, `:127` | `Modals`는 생성 시점의 `question`을 실물로 잡는다. 같은 모듈이면 fake가 잡힌다 | OK | `:127` `self.real = QMessageBox.question`. 주의: fake가 되는 것은 module `env`가 이미 만들어진 뒤일 때다(모듈 안 실행 순서에 의존) |
| 43 | C §1 새 사실 (f) | `app/ai.py:388-401` | 재전송 0은 직전 draft가 `stream_complete: True`일 때만 성립한다 | OK | `:395` `checkpoint.get("stream_complete") is True`일 때만 base가 되고 `:400-401`의 `seen`이 정해진다 |
| 44 | C §1 새 사실 (f) | `tests/ui/test_live_ui.py:229-256` | REMOTE_OUTCOME_UNKNOWN 뒤 명시 재개는 `[0, 0, 2000]`이다 | OK | `:256` `assert provider.calls == [0, 0, 2000]` |
| 45 | C §2 I1 | `_artifact_io.py:770` | `_retire`가 users를 다시 확인한다 | OK | `if use.users != 0 or _BUNDLES.get(record) is not use:` |
| 46 | C §2 I3 | — | `app/recording.py`·`app/desktop.py`·`capture/*`는 `_artifact_io`를 참조하지 않는다 | OK | grep 0건 |
| 47 | C §2 I4 | — | `ai_bridge.tick()`이 녹음 상태 표시보다 먼저 실행된다 | OK | `ui/main.py:1447` `ai_bridge.tick()` → `:1448` `recorder.observations()`. 출처 표기 "X-1, G11b"는 대조하지 않았다 |
| 48 | C §3 | `push-units.md:9-14` | 단위 유형 표 | OK | `:9-14` |
| 49 | C §3.1 | `ui/models.py:770-777` | `refresh_cleanup` 위치 | OK | 원문 그대로다 |
| 50 | C §3.1 | — | `ai_bridge.py`를 바꾸지 않으므로 G11b와 파일이 겹치지 않는다 | OK | G11b 후보(`build/g11b-live-tick-defense/candidate`, `r2/candidate`)는 `ui/ai_bridge.py`·`tests/ui/test_g11b_live_tick_defense_ui.py`·`g11-resource-policy-cases.md`뿐이다 |
| 51 | C C-a1 | `_artifact_io.py:509` | 사본이 io를 가진다 | OK | `self._io = io` |
| 52 | C C-a1 | `_reserve` | 예비량 식이 `_reserve`와 같다 | OK | `:634` `max(RESERVE_MINIMUM, usage.total * RESERVE_FRACTION // 100)`. 상수는 `:59` 1 GiB, `:60` 10이다 |
| 53 | C C-a1 | `_reserve` `:635` | 해제 뒤 재복제가 되풀이되지 않는다 | OK(조건부) | 복제는 `free ≥ needed + reserve`일 때만 된다(`:635`). 복제 소비가 needed와 같으면 복제 뒤 free ≥ reserve라서 해제 조건 `free < reserve`가 성립하지 않는다. 해제 직후에는 free < reserve + needed이므로 재복제가 거부된다. 한계: 실제 할당(cluster·MFT)이 needed보다 크면 [needed+reserve, needed+reserve+overhead)의 좁은 띠에서 Job마다 복제와 해제가 반복될 수 있다 |
| 54 | C C-a2 | `_reserve` | 조회 실패의 `DISK_UNKNOWN` 거부와 같은 방향이다 | OK | `:632-633` |
| 55 | C C-a4 | — | 옛 사본 CLEANUP_PENDING, 소유 이름 삭제, 남의 파일 보존, 새 복제의 DISK_RESERVE | OK | `_retire` → `_close_now` → `close` `:528-536` → `_remove_owned` `:539-554`(stray 때문에 rmdir 실패 → False) → CLEANUP_PENDING, `_PENDING` 추가 `:723-725`. 새 복제 `:823` → `:669` |
| 56 | C C-a6 | 사례 `:483`·`:506`·`:679`, append-only `:351`·`:475` | 정정 대상 행과 append-only 관례 | OK | `:483` G13R-01 행(VOCABULARY_AMBIGUOUS). `:351` "바이트 단위로 그대로 두고 이 절만 추가", `:475` "그대로 두고 이 절만 추가" |
| 57 | C C-a6 | — | `VOCABULARY_AMBIGUOUS`는 X-08 시험과 UI 문구가 쓴다 | OK | `test_manual_models.py:1076`. UI는 `ui/models.py:698` `failed(getattr(value, "detail", value.code))` → `:688`로 detail을 그대로 표시한다 |
| 58 | C §3.2 | "파일(6)" | b의 파일이 6개다 | **WRONG** | 나열은 7개다. `diarization/contracts.py`, `_artifact_io.py`, `backend.py`, `process.py`, 신규 `test_g13b_diarization_digest.py`, `test_diarization_independent.py`, 사례 문서. §3.1은 사례 문서를 5개 안에 센다 |
| 59 | C §3.2 | `contracts.py:132-134` | `__post_init__` digest 형식 검사 | OK | `for digest in (self.audio_sha256, self.model_manifest_sha256): if digest: sha256(digest)` |
| 60 | C §3.2 | `backend.py:83-94`, `:201-206` | `bundle_models`와 결과 생성 | OK | `:87` `diarization_files(bundle)`, `:201-207` 결과 생성 |
| 61 | C §3.2 | `process.py:64-98`, `:224-231` | `_decode` 키 집합, 부모 대조 | OK | 키 7개 `:69-77`, `:98` |
| 62 | C §3.2 | `test_diarization_independent.py:390-437` | decode 표 | LINE | 표 시험은 `:396-437`(parametrize `:396`, 함수 `:409`)이다. `:390-394`는 앞 시험의 finally다 |
| 63 | C §3.2 | — | bridge 수준 fake 결과 시험 7곳(`DiarizationResult` 직접 생성) | OK(셈 주석) | 생성 지점은 3곳이다. `test_ai_independent.py:742`(race 3), `test_selection_version_cas.py:707`(1), `test_live_ui.py:424`(race 3). node로 세면 7이다. 시험 전체의 직접 생성은 9곳이다 |
| 64 | C C-b3 | `process.py:98` | `DIARIZATION_RESULT_INVALID` | OK | 원문 그대로다 |
| 65 | C C-b4 | `_description_entries` | child가 description digest를 되돌리는 변이는 정상 경로에서 등가다 | OK | `:874-877` entries로 재계산한 digest가 `description["artifact_digest"]`와 같을 때만 반환한다 |
| 66 | C §3.3 | `push-units.md:45` | HEAD FAIL은 제품 결함이고 root가 원인 수정을 배정한다 | OK | "시험으로 제품 결함이 발견되면 root가 해당 원인 수정+원 반례를 별도 단위 … 재배정 … 실패하는 시험만 main에 push하지 않는다" |
| 67 | C C-c1 | `Modals` | Yes는 Tab+Space, No는 기본 Enter, Esc | OK | `test_basis_a11y_ui.py:156-163` |
| 68 | C C-c1 | `test_manual_model_ui.py:272` | 모델 확인은 세션 입력이 아니다 | LINE | 문구는 `:273` 주석 "another session selected: not a model input"이다. `:272`는 `if session == "change":`다 |
| 69 | C C-c1 | — | 기본 버튼은 No다 | OK | `ui/a11y.py:248` "default and Escape are No", `ui/models.py:195` |
| 70 | C C-c1 | — | 전송 grant 부수효과는 C 가족 oracle이 단언하지 않는다 | OK | `test_manual_model_ui.py`에 grant 단언이 0건이다 |
| 71 | C C-c3 | `test_model_bundle.py:511-513` | `os.link` 선례 | OK | `:513` `os.link(target, real.parent / (target.name + ".alias"))` |
| 72 | C C-c3 | `_windows_guard`·`check_path` | 기대는 GUARD_IDENTITY이고, MX1 아래에서는 PATH_LINK로 바뀐다 | OK | 원본: `:204` `info.links != 1` → `:206`. MX1: guard 통과 → `_verify_bundle` `:694` → `hash_file` `:242` `local_path` → `io.check` → `check_path` `storage/_safe.py:128-129`(`st_nlink != 1`) → `_artifact_io.py:229` `CAPABILITY_UNSUPPORTED/PATH_LINK`(ArtifactError라 `:700-701`에서 그대로 전파) |
| 73 | C §4 | — | 세 단위 모두 `ui/ai_bridge.py`를 바꾸지 않는다 | OK | §3.1·§3.2·§3.3 파일 목록에 ai_bridge가 없다. §3.1·§3.2의 명시 문장과도 일치한다 |
| 74 | C §4 | `g09-migration-backup-cases.md:388` | `ui/models.py`는 G-P09b 파일 목록에 없다 | OK | `:388` source는 maintenance/__init__.py·backup.py·restore.py, app/maintenance.py, ui/maintenance.py·main.py·privacy.py, cli.py |
| 75 | C §5 D3 | — | 대기 사본마다 `GetDiskFreeSpaceExW` 1회 | UNCHECKABLE | `shutil.disk_usage` → `nt._getdiskusage`(`Python313/Lib/shutil.py:1394`)까지만 확인했다. 그 C 구현 원문은 저장소와 설치본에 없다 |
| 76 | C §5 D5 | `ui/models.py:655-657` | `delete_selected`가 UI 스레드에서 동기로 `release_idle`을 부른다 | OK | `:657` |
| 77 | C §5 D7 | `process.py:275` | 화자 checksum code | OK | `raise ProviderError("DIARIZATION_MODEL_CHECKSUM")` |
| 78 | C §5 D8 | `ai_bridge.py:1112-1125` | bridge 2차 대조와 checkpoint 기록 | OK | `:1112-1116` config 대조, `:1121-1126` checkpoint(`manifest_sha256`은 `:1126`) |
| 79 | C §5 D11 | `_artifact_io.py:196` | `path.lstat()` | OK | `named = path.lstat()` |
| 80 | C §6 OBS-13b-1 | `ui/models.py:639-658`, `:367-370` | `delete_selected`는 모달 전에만 `can_modify`를 보고, `remove_gpu`는 모달 뒤에 다시 검사한다 | OK | `:641`만 검사한다. `remove_gpu` `:349`는 `:352`와 `:368`에서 검사한다 |
| 81 | C §6 OBS-13b-2 | — | C 144행 중 다른 동작은 48행, Esc 48, change 72 | OK | `test_manual_model_ui.py:710` `2 * 4 * 3 * 3 * 2`(축: role, event, button, generation, session; `:228`). {Yes,No}×keep = 48 |
| 82 | K §0 | 합계 표 | a 12(unit 10/ui 2), b 5, c 16(ui 14/unit 2), 합 33 | OK | 각 절 표와 `case-ids.json` counts·layers·ids가 모두 같다 |
| 83 | K §0 | — | 기존 G13 분모는 정식 1,660과 보강 X-01~22다 | OK | 검토 `:223` |
| 84 | K §0 | `test_model_bundle.py:1128` | L 분모 100 | OK | `assert len(L_CASES) == 5 * 5 * 2 * 2 == 100` |
| 85 | K §1 | X-14 선례 | 예비량을 손으로 계산한다 | OK | `test_manual_models.py:1165` `max(1024**3, total // 10)` |
| 86 | K §1 | `test_manual_models.py:1148-1153` | `Disk` fake(free·total 가변) | OK | `self.free, self.total` 인스턴스 속성 |
| 87 | K a.2 A-01 | `_sweep`·`acquire` | MY8을 죽인다 | OK | 같은 root 다른 확인 K로 `acquire`하면 `_sweep(K)`에서 옛 record는 same_place이고 replaced가 True다. 원본은 `users == 1`이라 유지하고, MY8(`users == 0 and` 제거)은 닫는다. 기대 "sealed"가 깨지므로 검출된다 |
| 88 | K a.2 A-02 | 같음 | MY8을 죽인다(무효 갈래) | OK | `new_generation()`이 `_records`를 비운다(`artifacts.py:316-320`). 그래서 옛 evidence는 무효가 되고, 다른 root라 replaced는 False다. 원본은 users 1이라 유지하고 MY8은 닫는다 |
| 89 | K a.2 A-03 | 같음 | MY1을 죽인다 | OK | 대기(users 0)·무효·다른 root(replaced False)다. 원본은 `not valid`로 닫고, MY1(`users == 0 and replaced`)은 유지한다. 기대 CLOSED·폴더 없음이 깨진다 |
| 90 | K a.2 A-04 | — | 새 사본, 옛 사본 CLEANUP_PENDING, stray 보존, `release_idle() == 0` | OK | #55와 같다. `_retry_pending` `:776-781` → `close` → rmdir 성공 → CLOSED |
| 91 | K a.2 A-10 | 판별 변이 MLA-7 | A-10이 MLA-7을 판별한다 | **WRONG** | MLA-7은 해제 임계만 `free < size + reserve`로 바꾼다. A-07 상태(free = reserve − 1)에서는 원본과 변이가 모두 닫는다. 재획득은 `_reserve` `:635`가 둘 다 DISK_RESERVE로 거부한다. 그래서 A-10은 MLA-7 아래에서도 PASS한다. a.3은 MLA-7 검출을 A-06으로 적어 두 표가 다르다(A-06은 실제로 MLA-7을 죽인다) |
| 92 | K a.2 층 | X-21 `:693-706` | unit 10, ui 2, `world.bridge.tick()` 구동 | OK | `test_manual_model_ui.py:701`·`:705` |
| 93 | K a.2 함정 | — | A-02·A-03의 트리거는 다른 root여야 한다 | OK | #39와 같다 |
| 94 | K a.3 | 변이 표 | 필수 11개이고 검출 행 ID가 모두 있다 | OK | MY8·MY1·MLA-1~9 = 11. A-01~A-12가 모두 a.2에 있다 |
| 95 | K a.3 | 검토 `:233-235` | MY7·MY9는 이미 KILLED | LINE | `:234` MY7, `:235` MY9다. `:233`은 MX11이다 |
| 96 | K b.1 G-02 | `test_manual_models.py:832-849` | T22 선례 | OK | `:844` `"f" * 64` |
| 97 | K b.1 G-04 | `test_diarization_independent.py:390-437` | decode 표 확장 | LINE | `:396-437`(#62와 같다) |
| 98 | K b.2 | MGb-4 | 정상 경로에서 등가 | OK | #65와 같다 |
| 99 | K b.2 | 변이 표 | 필수 4개이고 검출 행이 있다 | OK | MGb-1·2·3·5. G-02~G-04가 b.1에 있다. b.1의 판별 변이 열과도 맞는다 |
| 100 | K c.1 E | — | 12 = 2×3×2, ID는 role·답·모달 중 순서 | OK | `case-ids.json` e_rows 순서가 같다 |
| 101 | K c.1 E | `test_basis_a11y_ui.py:118-172` | `Modals` 위치 | OK | 원문 그대로다 |
| 102 | K c.1 F | `test_live_ui.py` | `ui` fixture·`Provider.calls`·`emit`·`wait_live`·`confirm_model`, `retry_live`, `privacy_panel.config_key` | OK | fixture `:109-110`, `Provider` `:44-50`, `confirm_model` `:64`, `emit` `:140`, `wait_live` `:160`. `ai_bridge.py:1027` `retry_live`, `ui/privacy.py:1219` `config_key(kind, *, session_id)` |
| 103 | K c.1 F-01 | — | `config_key`는 `digest:cpu`다 | OK | T27 `test_manual_models.py:983` `== after.artifact_digest + ":cpu"` |
| 104 | K c.1 I-01 | `_windows_guard` `:151-210`, `local_path`, `check_path` `storage/_safe.py:114-131` | 원본은 GUARD_IDENTITY, MX1 아래에서는 PATH_LINK | OK | #72와 같다. hook(첫 파일 `config.json` guard 직전)이 `os.link`하면 links가 2가 된다. 정리는 `:696-699`에서 소유 이름만 지운다. bundle 밖 alias는 남는다 |
| 105 | K c.1 I-02 | 같음 | 폴더 guard에서 GUARD_IDENTITY, `_remove_owned`가 junction을 따라간다 | OK | 파일 guard는 중간 junction을 따라 실제 파일을 열어 identity가 일치하고 통과한다. 폴더 guard(`flags` reparse 열기 `:171`)에서 `attributes & 0x400`(`:203`)에 걸린다. MX1 아래에서는 `check_path` `:126`이 junction 구성요소를 거부한다(PATH_LINK). 정리 때 `io.remove`는 junction을 따라 target의 파일을 지우고, `rmdir`은 junction만 지운다 |
| 106 | K c.2 | `_artifact_io.py:201-204` | MX1 span | OK | 네 대조 항이 정확히 이 행들이다 |
| 107 | K c.2 | ME-1·ME-2 | No(Enter) 4행, Esc 4행 | OK | No는 E-03·04·09·10, Esc는 E-05·06·11·12 |
| 108 | K c.2 | 변이 표 | 필수 5개이고 검출 행이 있다 | OK | MX1·ME-1·ME-2·MF-1·MF-4. I-01·I-02·F-01·E 행이 모두 있다 |

## 부수 관찰(판정 수에 넣지 않음)

- **K b.1 G-04 층 표기.** 층을 "unit"으로 적었지만, 위치는 `tests/integration/test_diarization_independent.py` 표 확장이다. §0의 "b unit 5"는 이 표기를 따른 것이다. 계약 §3.2도 그 파일을 "적응"으로 적는다. 행을 신규 unit 파일에 둘지 integration 표에 둘지 정해야 층 수가 확정된다.
- **K a.2 A-10.** #91을 고치면 A-10을 판별하는 필수 변이가 없어진다. `_reserve`의 회귀 행일 뿐이며, 경계는 X-14가 이미 본다.
- **MX1 span.** 계약 §1은 `:194-205`, 사례 c.2는 `:201-204`로 적었다. 같은 변이를 두 문서가 다르게 적는다.
- **I-01 "bundle 부모가 비고".** alias를 bundle 부모 폴더 밖에 만들어야 성립한다.
- **C-a1 경계 띠.** #53의 할당 overhead 띠(Job마다 복제와 해제)는 구현 계약에서 다룰 후보다.
- **조사 문서 `research/ui-response-docs.md:233-240`.** 직접 생성 목록 8곳에서 `test_diarization_independent.py:554`(error 결과)가 빠졌다. 계약 판정에는 영향이 없다.
- **`diarization_files` 반환형 변경의 영향.** 시험 호출자 `test_model_bundle.py:582`는 화자 결과를 검사하지 않는다. `test_manual_models.py:1240`은 예외만 본다. 그래서 반환형을 바꿔도 이 두 파일은 깨지지 않는다(정적 판단).
