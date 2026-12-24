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
