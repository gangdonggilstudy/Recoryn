# GS-P09a 사례 — 요약 신선도, 기계 latest 포인터, 게시자 분류 사건 기록

- **단위:** GS-P09a(GS-P09의 a). 본문 변경 0, DDL 0, `ui/ai_bridge.py` 변경 0
- **봉인과 추록:**
  - 경우의 수 봉인본 `build/gs-p09a/case-space.md`(`80289d61…`)
  - 추록 `build/gs-p09a/impl/seal-addenda.md`
  - 계약 `build/gs-p09-contract/r4/contract.md`
- **작성:** rcy-claude-pb(root 배정 r144)
- **기준:** U2 R25 gate `813f35b` + UI-S3-AB r2 후보 `6df4ce0`의 `ui/content.py`. 공개 때 U2·UI-S3-AB 공개 commit 위로 다시 맞춘다.

## 바뀐 동작

### 신선도(`content/store.py`)

- `summary_freshness(summary, active_transcript_id, requested_settings_key)`는 전사 축을 먼저 본다.
  - active 전사가 없거나 요약의 원 전사가 다르면 `OUTDATED`·`TRANSCRIPT`다.
  - 그다음 설정 key 둘이 있고 같으면 `CURRENT`, 다르면 `OUTDATED`·`SETTINGS`, 하나라도 없으면 `UNVERIFIED`·`KEY_MISSING`이다.
- `list_revisions`의 요약 행과 `summary()`에 `freshness`·`freshness_reason`이 붙는다. `stale`은 그대로다.
- `freshness == "CURRENT"`는 `summary_is_current`(선택 snapshot 기준)와 같다.

### Job 연결 읽기(`jobs/__init__.py`)

- `content_origins(connection, revision_ids)`는 주어진 연결로 jobs 표만 읽는다. JobStore 잠금은 잡지 않는다.
  - jobs 표가 없으면 `(False, {})`다.
  - `attempts.result_ref`(완결)·`job_checkpoints.result_ref`(부분)로 연결을 찾는다.
  - `job_checkpoints` 표가 없으면 부분 연결 0이다.
  - dangling 연결과 네 종류 밖의 `jobs.kind`는 그 revision만 `"unknown"`이다.
  - 그 밖의 SQLite 오류는 닫힌 `ValidationError("JOB_ORIGIN_UNAVAILABLE")`이다. 부분 결과는 내지 않는다.

### 포인터와 사건 기록(`content/store.py`)

- `content_pointers(session_id)`: active 전사·요약, 기계 latest 전사, 기계 latest 부분이다. 포인터마다 `revision_id`·`job_id`·`audio_revision_id`·`planned`를 싣는다.
  - 기계 latest는 `transcription` Job이 최종 결과로 게시한 완결 corrected 전사 가운데 마지막이다.
  - 부분은 그 Job의 checkpoint 가운데 마지막이고, 기계 latest보다 뒤일 때만 낸다.
  - 실시간 전사·화자 분리·편집·직접 생성·unknown은 넣지 않는다.
  - jobs 표가 없으면 기계 값은 None이고 `origin_known`은 false다.
- `event_log(session_id)`: `content_events` 순서다.
  - 게시는 분류(Job 종류, `user`, `user_or_direct`, `direct`, `unknown`)와 job·attempt ID를 싣는다.
  - 선택은 actor `user`, cause `selection`이다.
  - 분류 규칙은 위에서부터 첫 일치다: jobs 표 없음 → unknown, Job 연결 → Job 종류(kind가 edited여도), `edited_segment_id` → user, kind edited → user_or_direct, 그 밖 → direct.

### 화면(`ui/content.py`)

- 요약 영역 머리에 신선도 안내를 쓴다. 손 literal은 다음과 같다(CURRENT는 없음).
  - 전사: "이전 전사의 요약입니다. 근거는 당시 버전에 연결됩니다."
  - 설정: "이전 요약 설정의 결과입니다. 지금 요청한 설정으로 다시 요약하면 달라질 수 있습니다."
  - 설정 기록 없음: "요약 설정 기록이 없어 지금 설정과 같은지 확인할 수 없습니다."
- **렌더 캐시 key:** `(view_generation, revision_id, freshness, freshness_reason)`. 같은 revision에서 요청 key만 바뀌어도 다시 그린다.
- **기계 latest 안내:** 새 칸 "자동 전사 결과 안내"에 "선택되지 않은 새 자동 전사 결과가 있습니다 · 판 목록에서 비교한 뒤 선택하세요."를 쓴다. 기계 latest가 있고 active와 다를 때만이다.
  - 읽을 수 없으면(닫힌 오류 포함) slot 안에서 안내만 비운다. 신선도 안내는 jobs 표를 읽지 않으므로 그대로다.
  - reset·읽기 불가 화면(`show_transcript(None)`)은 안내를 지운다.
- 설정 key가 없는 기존 요약에는 설정 기록 없음 안내가 붙는다.

## 행

### 단위(`tests/unit/test_gsp09a_read_model.py`, 49행)

| 가족 | 행 | 내용 | BASE |
|---|---|---|---|
| F | 15 | 전사 축 3 × key 축 5 전수, 손 표 | FAIL 15 |
| P | 11 | active = 기계 latest / 편집본 active + 새 미선택 STT / active 없음 / 부분만 / 화자 분리 결과 제외 / 화자 분리 edited 제외 / 직접 생성 제외 / jobs 표 없음 / 계획 범위 / 실시간 제외 / 부분 순서 | FAIL 11 |
| E | 13 | STT 완결·부분, 화자 분리, 사용자 선택, 후보 선택, 옛 편집 `user_or_direct`, 직접 생성 `direct`, jobs 표 없음 `unknown`, 실시간, 요약 Job·직접, 편집본에서 시작한 화자 분리, 새 편집 본문 `user`, 읽기 실패 닫힌 오류 | FAIL 13 |
| J0 | 6 | attempts 연결 / checkpoint 연결 / 연결 없음 / jobs 표 없음 / `job_checkpoints` 표 없음 / dangling 둘·모르는 kind | FAIL 6 |
| X | 4 | 옛 본문 읽기 / `stale` 의미 / CURRENT ⇔ `summary_is_current` / 목록과 단건 일치 | PASS 2 / FAIL 2 |

### 화면(`tests/ui/test_gsp09a_freshness_ui.py`, 7행, 실제 MainWindow)

| ID | 내용 | BASE |
|---|---|---|
| U-01 | 설정 불일치 → 설정 안내 | FAIL |
| U-02 | 설정 기록 없음 → 그 안내 | FAIL |
| U-03 | 편집본 active + 새 기계 latest → 기계 latest 안내 | FAIL |
| U-04 | 후보 라벨 "이전 설정"(G-P12c 문구, 회귀) | PASS |
| U-05 | 후보 라벨 "설정 비교 불명"(회귀) | PASS |
| U-06 | 같은 revision·요청 key만 바뀐 poll → 설정 안내로 다시 그림 | FAIL |
| U-07 | poll 중 연결 읽기 실패 → 신선도 안내 유지, 기계 latest 안내 0, slot 밖 예외 0 | FAIL |

- **합:** 56행, BASE FAIL 52 / PASS 4(봉인 예상과 같음)
- **oracle:** 손 표·손 literal이다. 옛 본문·dangling 연결은 raw INSERT(encode 인자 손으로, FK 끈 별도 연결)다. 읽기 실패는 `recoryn.jobs._origin_rows` 대역이다. PI-3(경로·endpoint·key 모양 문자열 0)은 P-01·P-09·E-10·J0-06에서 본다.

## 변이(16, 모두 KILLED)

| 변이 | 잡은 행 |
|---|---|
| MF-1 key 무시 / MF-2 둘 다 없음 CURRENT / MF-3 key 축 먼저 / MF-4 active 없음을 key 축으로 | F-02 등 / F-05 / F-08·09·10·13·14·15 / F-11~15 |
| MP-1~5 화자 분리 결과 / 화자 분리 edited / 직접 corrected / kind·complete 판정 / 부분 순서 무시 | P-05 / P-06 / P-07 / P-10 / P-11 |
| ME-1 옛 편집 user / ME-2 kind edited 먼저 | E-06 / E-11 |
| MJ-1 checkpoint 무시 / MJ-3 `job_checkpoints` 가정 / MJ-4 읽기 실패 삼킴 | J0-02·E-02 / J0-05 / E-13 |
| MU-1 렌더 key에 freshness 없음 / MU-2 닫힌 오류가 slot 밖으로 | U-06 / U-07 |

## 한계

- U2 lane 아래 연결 읽기는 ContentStore의 R lane 읽기 transaction 안에서 SELECT만 한다. 새 잠금 간선은 없다(추록 A-9). 경계 문서 r6 대조는 HEAVY·공개 단계에서 한다.
- 실제 GUI 표시, 화면 낭독기, Windows 실장비는 자동 검증하지 않는다.

# GS-P09b 사례 — 본문 선택 필드, 상속, JSON 내보내기 projection, job_progress

- **작성:** 구현 rcy-claude-p9(root 배정 r163). 계약·봉인은 rcy-claude-pb다. 같은 모델 사이의 작업이며(D06 예외), 실장비 검증을 대체하지 않는다.
- **근거:** 봉인 `build/gs-p09b/case-space.md`(`95e2829b…`), 계약 r4 `build/gs-p09-contract/r4/contract.md` §2.4~2.7·§4.2, 판정 `decisions-r3.json`~`decisions-r6.json`, 구현 추록 `build/gs-p09b/impl/r2/seal-addenda.md`(A-1~A-12)
- **BASE:** 봉인의 임시 BASE tree다. `git archive 813f35b`(U2 R25 gate)에 `44fa342..2237acb`의 25파일(`2237acb` 판)과 GS-P09a 후보 6파일을 얹었다. U2와 GS-P09a가 공개되면 그 위로 다시 맞춘다.
- **파일:** `content/store.py`, `app/ai.py`, `ui/ai_bridge.py`, 새 시험 3개, `tests/unit/test_gsp09a_read_model.py`(A-7), 이 절이다. `jobs/__init__.py`, `ui/content.py`, DDL은 바꾸지 않았다.

## content body v1 선택 필드(판정 D-2)

새 revision에만, 최상위에 쓴다. store가 값을 확인한다. 규칙 밖 값은 **그 필드만** 빠지고 게시는 성공한다. 이 단위가 새로 만든 닫힌 거부는 없다. 16 MiB 상한(`CONTENT_REVISION_TOO_LARGE`)은 기존 거부이고, 필드를 빼서 상한을 맞추지 않는다.

| 필드 | 쓰는 게시 | 규칙 |
| --- | --- | --- |
| `producer` | job 게시 전부 | `provider_id`는 job 종류별 literal이다: 전사·실시간 전사는 `faster_whisper`·`openai`·`gemini`, 화자 분리는 `sherpa_onnx`, 요약은 `ollama`·`openai`·`anthropic`·`gemini`. literal 밖이거나 종류가 맞지 않으면 `producer` 전체가 없다 |
| `producer.model_label` | 같음 | `[A-Za-z0-9._:/-]{1,128}`. `://`를 포함하거나 `/`로 시작하면 없다(SD-3). 드라이브 문자와 콜론으로 시작하거나(`C:/…`, `C:models`), `/`로 나눈 조각에 `..`가 있거나, `sk-`·`AIza`로 시작해도 없다(SD-3 확장, 추록 A-9). `:/`를 담아도 없다(`file:/…`, `…/C:/…`, 추록 A-13). `library/qwen2.5:7b`·`qwen2.5:7b`·`host:8443/v1`은 통과한다. 로컬 STT는 `model_identity`가 64 소문자 hex일 때 앞 12자이고, 폴더 이름(`STTResult.model`)은 쓰지 않는다. 화자 분리는 같은 submit의 snapshot `artifact_digest` 앞 12자다 |
| `language` | 전사 job | `"auto"` 또는 `STTRequest` 정규식 |
| `language_detected` | 전사 job | 요청이 auto일 때만 쓴다. 형식 안의 감지 값이 0종이면 없고, 1종이면 그 값, 2종 이상이면 `"mixed"`다. 요청 언어의 반향은 감지가 아니다 |
| `confidence_availability` | 전사 job | `"none"`만(v1) |
| `segment_sources` | 전사 job | segment ID → 같은 본문 `coverage.source_ranges[].clip` 목록. 항목 하나라도 밖이면 필드 전체가 없고, 빈 dict는 쓰지 않는다 |
| `edited_segment_id` | 편집, 화자 분리 복사 | 같은 본문의 segment ID |

- **요약 revision:** `producer`만 쓴다(SD-7).
- **비정상 DTO:** 근거 DTO의 `provider_id`·`model`이 str이 아니면 그 필드만 빠지고 게시는 이어진다(추록 A-11). 두 clip 가운데 하나만 str이 아니어도 같다(추록 A-14).
- **`create_transcript`·`create_summary`:** 새 필드를 쓰지 않는다.

## 상속

| 새 revision | `producer` | 언어·confidence | `segment_sources` | `edited_segment_id` |
| --- | --- | --- | --- | --- |
| 사용자 편집 | 쓰지 않음 | 유지 | 편집한 segment 항목만 제거, 남은 것이 0이면 필드 없음 | 편집한 segment ID |
| 화자 분리 | `sherpa_onnx` + snapshot 라벨 | 복사 | 복사 | 원본에 있으면 복사 |
| 실시간 이어받기 | 이번 실행 DTO | 이번 요청 값, 감지는 base 값과 합쳐 셈 | base 항목 + 새 항목 | 쓰지 않음 |

## JSON 내보내기와 `job_progress`

- **JSON 내보내기:** `transcript()` 결과에서 11 key(`audio_revision_id`·`complete`·`content_hash`·`coverage`·`kind`·`parent_revision_id`·`revision_id`·`revision_type`·`schema_version`·`segments`·`session_id`)만 남긴다(allowlist).
  - 새 필드와 모르는 key는 사용자 파일로 나가지 않는다.
  - srt·vtt·txt는 그대로다.
  - 내보낸 JSON을 다시 encode한 sha256은 다음과 같다. canonical이고 `kind`가 있는 옛 본문은 `content_hash`와 같고, 새 필드가 있는 본문은 다르다. `content_hash`는 저장 본문의 식별자다. 근거는 계약 R3 probe다(O-1).
- **`AIService.job_progress(job_id)`:** 출력은 `{job_id, source, completed, total, unit, revision_id}`다(추록 A-3). `source`는 위에서부터 첫 일치로 정한다.
  - `"live"`: 메모리 사건이 있고 job이 `RUNNING`·`CANCEL_REQUESTED`임(추록 A-10). `BLOCKED`·`BACKOFF`·`QUEUED`의 오래된 사건은 `live`가 아니다
  - `"checkpoint"`: 전사·요약 종류이고 저장 기록이 있음. SUCCEEDED면 최종 결과, 아니면 마지막 checkpoint다. 수는 coverage에서 센다.
  - `"none"`: 그 밖(화자 분리 포함)
  - jobs 연결 읽기의 SQLite 오류("no such table" 제외)는 닫힌 `JOB_ORIGIN_UNAVAILABLE`이다(추록 A-2).
  - SD-6이다. `decisions-r5`가 SD-3·SD-6을 봉인대로 확인했고, `decisions-r6`이 SD-3을 넓히고(A-9) `live`를 좁혔다(A-10).

## 행(새 50: R 15, H 10, Q 10, J 6, S 5, C 4)

- **시험 파일:**
  - `tests/integration/test_gsp09b_body_fields.py`: R(R-06 제외)·S·C-01·02·04·J, 28행
  - `tests/integration/test_gsp09b_inheritance.py`: H·R-06·C-03, 12행. 화자 분리는 실제 MainWindow offscreen이다.
  - `tests/integration/test_gsp09b_export.py`: Q, 10행
  - `tests/unit/test_gsp09a_read_model.py`(GS-P09a 시험, A-7): E-06·J0-05 fixture를 raw INSERT 옛 편집 행으로 바꾸고 하위 단언을 더했다(A-12). 행 수는 49 그대로다
- **기대:** 손 literal과 손 표다. `_encode`·`_key`·store 직렬화를 기대에 import하지 않는다. 저장 본문 key는 읽기 전용 sqlite3로 `content_revisions.body`를 읽어 본다.

| 실행(`build/gs-p09b/impl/runs/`) | 결과 |
| --- | --- |
| r2 `all-cand-lf` / `all-cand-crlf`(새 50 + GS-P09a 49) | 99 passed / 99 passed |
| r2 `all-base-lf`(BASE + 시험) | 40 failed / 59 passed. 새 50은 39 failed / 11 passed(PASS C-01·C-04·Q-01~08·S-05, 봉인 §5와 같음). GS-P09a 49는 E-06 하나만 실패한다. 실패 자리는 A-12의 "실제 편집은 `user`" 하위 단언이고, 옛 행 부분은 통과한다 |
| r1 `new50-cand-lf` / `new50-cand-crlf` | 50 passed / 50 passed |
| `mut-MQ-1`·`mut-MQ-2`·`mut-MQ-3`(내보내기 시험) | MQ-1 → Q-01·03·04·08·09, MQ-2 → Q-01·02·03·04·09, MQ-3 → Q-09. 봉인 지정 행을 모두 포함한다 |
| r2 변이 MS-2(A-9 제거)·MJ-6(A-10 제거)·MR-12(A-11 제거) | S-03 / J-03 / R-09 |
| r2 GS-P09a 변이 ME-1·MJ-3(고친 fixture) | ME-1 → E-06·J0-05, MJ-3 → J0-05 외 17행 |
| `lint-ruff`·`lint-fmt`·`lint-mypy` | 통과(mypy `src/recoryn scripts packaging` 103 source files) |

- HEAVY 변이 15개(r2 bytes, `build/gs-p09b/impl/r2/heavy/`)는 L35 조건에서 두 묶음으로 돌렸고 15/15가 지정 행에서 죽었다. 봉인 18 + r2 추가 3 = 21개가 모두 실행·KILLED다.
- r3(`decisions-r7`)는 MS-2·MR-12와 새 MR-12b(model 거름 삭제)를 r3 bytes로 다시 돌렸다. 각각 S-03 / R-09 / R-09에서 죽었고, 후보 99행은 LF·CRLF 99/99다.
- 회귀는 U2·GS-P09a 공개 뒤 정확 tree CI gate가 대신한다(`decisions-r5`).

## 봉인 대비 달라진 점(추록 요지)

- **A-7(`decisions-r5`):** GS-P09a의 E-06·J0-05는 "옛 편집 행"을 `edit_segment`로 만들었다. 이 단위부터 편집이 `edited_segment_id`를 써 `user`로 분류되므로, 두 행의 fixture를 raw INSERT 옛 편집 행으로 바꾸고 그 시험 파일을 이 단위의 파일 집합에 넣었다. GS-P09a 의미(옛 편집 행 → `user_or_direct`)는 그대로다.
- **A-13·A-14(`decisions-r7`):** `model_label`의 `:/` 제외, R-09의 str·비str 섞인 경우 하위 단언과 변이 MR-12b다.
- **A-9~A-12(`decisions-r6`):** `model_label`의 드라이브·`..`·비밀 접두 제외, `live`를 `RUNNING`·`CANCEL_REQUESTED`로 좁힘, str이 아닌 DTO 값은 필드만 뺌, 그리고 GS-P09a 변이 재실행과 "실제 편집은 `user`" 하위 단언이다.
- **A-8:** S-05의 job 상태는 기존 동작대로 `BLOCKED`(CAPABILITY)이고, attempt가 `FAILED`다. 봉인의 "FAILED" 판독을 attempt 수준으로 읽었다.
- **직렬 표기(O-8):** 계약 직렬 표의 OBS-AIB-01 규모는 "r3·r4 후보" 표기다. 지금 OBS-AIB-01은 `44fa342`로 공개됐고, `ui/ai_bridge.py`·`app/ai.py`에서는 GS-P07(`2237acb`)이 먼저 공개됐다(판정 D-6). 이 단위는 그 위에 있다.

## 한계

- 실제 GUI 표시, 화면 낭독기, Windows 실장비는 자동 검증하지 않는다.
- 원격 제공업체 호출, 모델 다운로드, 실제 음성은 쓰지 않았다(손 대역).

## GS-P09a-FU — 새 기계 결과 낭독(decisions-r9 (a))

- **근거:** pA 검토 GSP09A-PA-01. 판정 `build/gs-p09-contract/decisions-r9.json` (a)안. r2는 pA 검토 R1 `build/gs-p09a-fu/review-pa-r1/report.md`와 판정 `build/gs-p09a-fu/decisions-r1.json`(PA-01~03)이다
- **봉인:** `build/gs-p09a-fu/case-space.md`(`e767caee…`, 코드보다 먼저)와 추록 `seal-addenda.md`(A-1~A-3). r2 덧붙임 A-4~A-9는 `build/gs-p09a-fu/r2/seal-addenda.md`(r2 코드보다 먼저)다
- **작성:** rcy-claude-pb(root r185, r2는 r205). BASE는 GS-P09a가 공개된 main `7795855`다.

### 바뀐 동작

- **낭독 표:** G12 표 `ui/a11y.py` `ANNOUNCEMENTS`에 `NEW_MACHINE_RESULT`(polite)를 더했다. 기존 13 항목(G12 Job 상태 12 + `NEW_ACTIVE_SUMMARY`)은 그대로다. G12 N 분모(`N_STATES` 12, 96행)도 바뀌지 않는다.
- **낭독 조건:** 같은 세션 안에서 기계 latest 전사 revision이 새 값으로 바뀌고, 그것이 선택되지 않았으면 한 번 낭독한다.
  - 대상은 "자동 전사 결과 안내" 칸이다. 문구는 그 안내 literal과 같다.
  - version은 (세션, revision)이고, 초점은 옮기지 않는다.
- **낭독하지 않는 것:**
  - 세션에 들어가 처음 보는 상태(이미 결과가 있어도. `NEW_ACTIVE_SUMMARY`와 같음). **세션 진입은 읽기 성공 여부와 상관없이 기록을 비운다**(r2). 사이에 본 세션을 읽지 못했어도(pointers만 실패, 또는 load 전체 실패) 돌아온 세션의 첫 관측은 기록만 한다.
  - 같은 결과의 poll 반복
  - 선택된 새 결과
  - 사용자의 선택 변경만으로 안내가 다시 보이는 경우
- **같은 세션 안의 읽기 실패:** 안내만 비우고 관측 기록은 그대로다. 낭독은 0이다. 실패 중에 생긴 새 결과는 회복 poll에서 한 번 낭독한다.

### 행(`tests/ui/test_gsp09a_fu_announce_ui.py`, 11행, 실제 MainWindow)

| ID | 내용 | BASE |
|---|---|---|
| GS09AFU-01 | 미선택 새 결과 → 낭독 1건(polite, 안내 칸, 안내 literal), 초점 불변 | FAIL |
| GS09AFU-02 | poll 3번 더 → 그대로 1건 | FAIL |
| GS09AFU-03 | 더 새 미선택 결과 → 합 2건 | FAIL |
| GS09AFU-04 | 선택된 새 결과 → 0건 | PASS |
| GS09AFU-05 | V 진입·U 복귀는 0건, 그 뒤 U의 새 결과 1건 | FAIL |
| GS09AFU-05b | V의 pointers를 읽지 못함 → U 복귀 때 그사이 결과 0건, 안내 글은 보임(r2) | PASS |
| GS09AFU-05c | V의 load 전체를 읽지 못함(`_show_unavailable`) → U 복귀 때 0건, slot 밖 예외 0(r2) | PASS |
| GS09AFU-06 | 선택 변경만으로 안내가 보임 → 0건 | PASS |
| GS09AFU-07 | 읽기 실패 poll 0건·안내 ""·slot 밖 예외 0, 회복 뒤에도 1건 | FAIL |
| GS09AFU-07b | 실패 중 생긴 결과 → 회복 poll에서 1건 더(합 2건)(r2) | FAIL |
| GS09AFU-08 | 표 = 손 dict 14개 | FAIL |

- **변이:**
  - MA-1(낭독 없음)·MA-2(poll마다)·MA-3(글 기준)·MA-4(선택된 결과도)·MA-5(첫 관측도)·MA-6b(실패 때 안내 유지)·MA-7(assertive)은 지정 행에서 죽는다.
  - MA-6(실패가 관측 기록을 (세션, None)으로)은 Announcer의 (generation, version, kind) 기억 때문에 등가다(추록 A-1).
  - r2: MA-6'(실패가 기록을 비움, pA)는 GS09AFU-07b, MA-8(진입 때 기록 비우기 없음)은 GS09AFU-05b·05c에서 죽는다.

### 결과(작성자, 이 PC, BASE = `7795855`)

| 실행 | 결과 |
|---|---|
| 새 11행 후보 LF / CRLF | 11 / 11 passed |
| 새 11행 BASE | 7 failed / 4 passed(추록 A-7 예상과 같음) |
| 변이 9(MA-6 제외) | 모두 KILLED |
| 관련: G-P12c slot 47, OBS-AIB-01 10, GS-P09a UI 7, content UI 3, G12 속성 7, G12 a11y UI 1,254 | 1,328 passed |
| ruff check·format(3파일), mypy(103) | 통과 |
