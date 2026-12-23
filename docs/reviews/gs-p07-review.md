# GS-P07 파생 오디오 산출물의 임시 단계·게시 검토

화자 분리와 STT가 쓰는 파생 오디오(clip WAV)를 지금까지는 최종 경로에 바로 썼다. 그래서 생산 도중 실패하거나 프로세스가 끝나면 반쯤 쓴 파일이 남고, 세션 삭제와 겹치면 지운 폴더가 되살아날 수 있었다. 이 단위는 새 `storage/derived.py`로 파생 산출물을 임시 이름 폴더(STAGING 표지)에 만들고 검증한 뒤 rename으로 게시(PUBLISHED)한다. 자기 STAGING만 정리하고, Job lease가 있을 때만 그 세션의 고아 임시 폴더를 sweep한다. 생산자는 임시 `mkdir` 전에 활성 집합에 등록하고, sweep은 지우기 직전에 다시 확인한다. 표지 fsync·삭제·게시 callback은 root_mutex 밖에서 한다. 세션 트리가 없으면 1단계에서 닫힌 오류로 끝나고 폴더를 만들지 않는다. sweep은 항목별 삭제 실패(OSError)를 기록하고 다음 sweep에 맡기며, 그 실패가 새 생산을 막지 않는다.`app/media.py`의 `prepare_clips`, `app/ai.py`, `ui/ai_bridge.py`의 화자 분리 오디오가 이 경로를 쓴다. 원본 녹음과 녹음 경로는 바뀌지 않는다.

이 문서는 비작성자 구현 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 계약: rcy-claude-pb가 썼다(r1~r3). 계약 검토는 rcy-claude-p9(R1)와 rcy-claude-p8(R2·R3 재확인)이 했고, 남은 S3는 경우의 수 봉인(pB)에서 닫았다.
- 구현 검토 R1: rcy-claude-p8이 r1을 검토했다. CHANGES_REQUESTED, S3 4건(제품 호출처 Job lease 전달 행 없음, sweep의 지우기 실패가 생산 전체를 실패시킴, 자식 프로세스 PYTHONPATH, 녹음 독립 공통 단언 누락)이다.
- 구현 검토 R2: rcy-claude-p8이 r2를 재확인했다. ACCEPTABLE이다. R2 대상 판은 BASE main `44fa342`, 보고 `b15d0a93…`, 사례 문서 `76e208bd…`이다. 재확인 뒤 작성자는 BASE를 `4837b90`으로 옮겼고(`44fa342..4837b90`의 6경로는 이 단위 7파일과 겹치지 않고, 수정 3파일의 blob이 두 commit에서 같다), HEAVY 단계 3(전체 suite CRLF + coverage) 결과를 보고서와 사례 문서에 더했다. 사례 문서의 BASE 줄, §4 첫 문장, 결과 표가 이때 바뀌었다. 코드·시험 bytes는 재확인 판과 같다. 사례 문서 첫 줄의 상태('p8 재확인 전')는 작성자가 재확인 전에 쓴 그대로다.
- R2 관찰 O-1~O-3(sweep의 링크·디렉터리 점검 오류가 항목별 처리 밖에 있음, 변이 MG-20 제목, 사례 문서의 X-11 지정)은 공개를 막지 않으며 후속 GS-P07-FU로 이월했다.
- 구현 작성자는 rcy-claude-p9이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행: 새 2모듈 LF·CRLF 87/87(BASE 82 실패), 변이 21/21과 관련 10모듈 681/681 LF·CRLF(이 둘은 X-11을 더하기 전 시험 파일로 돌렸다. 최종 파일에서는 p8 R2가 MG-18~21과 관련 10모듈 682 LF를 재현했다), 그리고 main `4837b90` 위 최종 파일로 전체 suite CRLF 32,301 passed·실패 0, coverage line 94.25% / branch 88.25%다. 이 commit의 CI가 정확 tree를 다시 돌린다.
- 이 commit은 G-P16b-2 위에 쌓는다. 바꾸는 3파일의 부모 blob은 작성자 BASE `4837b90`과 같다.

- 구현 검토 R1(rcy-claude-p8, r1 대상, CHANGES_REQUESTED S3 4): `build/gs-p07/impl/review-p8-r1/report.md` SHA256 `eec437d529fb4a9c2a3a49ec35efda53bdc2a90859979e6cc76d086dc7b842a0`.
- 구현 검토 R2(rcy-claude-p8, r2 대상, ACCEPTABLE): `build/gs-p07/impl/review-p8-r2/report.md` SHA256 `23395cc39ffd9b46738109175d6bb261bd0ab966972add373d1c3eb90d5a031c`.
- 작성자 증거와 판정: `build/gs-p07/impl/report.md` `e3a542eb535c61f42bac68cbe97a7480e5f47f333cb03295d2a8cbe5fd6237a7`, `build/gs-p07/impl/r2/report.md` `3da5588bd235e9804afceb8826f2112a34e78d686e3fb8ccda77e587e875d8bc`, `build/gs-p07/impl/r2/spec-gs07-r2.json` `b066ef936858718027cf7177dd524f8e27e04fc2376724d37a63f7ea470beec8`, `build/gs-p07/case-space.md` `b202810a3f666921d5c175a13c0fee411b1178b43afe30075e26b2d7700c2e20`, `build/gs-p07-contract/r3/contract.md` `c079013f3ba989f5fe72a73dc9584c57f658bd3a1ff1596f61f3cf49cb53772f`, `build/gs-p07-contract/decisions-r3.json` `c9d7158320695648771796ef9c1e8bb1596907aeca8b8a92f72c4f90d9b669c1`, `build/gs-p07-contract/decisions-r4.json` `f5267af952b99a6b7db9a9b6d7ee6361b2c2a0afa92a51d2dcfc3222ae299ddc`, `build/gs-p07-contract/decisions-r5.json` `1fac03445da899e3bdf17cb7609782fc167d4128c2fb9864b49cd584ff25d4f7`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/storage/derived.py `09d29b1253d6193086093ad147b7bbb255a9a18bd67ca7a17bb585c911165e8f`
  - src/recoryn/app/media.py `1fa4b33564d880952e25a63c4b8d6d050c3dbf26a259068eac3ad7489bed48b3`
  - src/recoryn/app/ai.py `72e943de52f60cc992a62c2f26506e191c144719756383cd144982b96d1385c5`
  - src/recoryn/ui/ai_bridge.py `c019911e3edf10c602c9f41737dbb9a1e68d5ac5872f6b12ebd8859ea8e67c1a`
  - tests/unit/test_gsp07_derived_catalog.py `b059d84f01392d75792c0ef230becde77c905bca36e989a86cc839f854c71d11`
  - tests/integration/test_gsp07_derived_failures.py `8d6107fb3d0a9a97b30a26b9e8ee2ba3a06f730cecb49f50346059e825051285`
  - docs/testing/gs07-derived-artifact-cases.md `1ec6f0d67571f506fab0085b9a0c108cdfea27d8d8f7bc3e41a2b1af3895f3fa`

## 구현 검토 R1(rcy-claude-p8, r1 대상, CHANGES_REQUESTED S3 4) 원문

CHANGES_REQUESTED — GS-P07 구현 r1 비작성자 검토(rcy-claude-p8, root 배정 r131). OPEN: S0 0 / S1 0 / S2 0 / S3 4.

**판단 요지.**
- `storage/derived.py`는 계약 r3·봉인의 구조를 그대로 구현했다.
  - 이름 문법, 닫힌 표지 codec, `root_mutex` 안 허용 목록(의도·stat·`mkdir`·등록·rename)
  - `mkdir` 전 등록과 지우기 직전 재확인, 밖에서의 fsync·삭제·callback
  - `SESSION_TREE_MISSING`, 부모를 만들지 않는 쓰기
- D-04a·D-04b·S-06은 봉인대로다. 변이 17은 기록과 재현 모두 지정 행에서 죽는다. 새 2모듈은 후보 82/82, BASE 77 실패 / 5 통과로 보고와 같다.
- 남은 넷은 모두 S3다.
  - **P07-R1-01:** 제품 호출처가 Job lease를 넘기는 것(= 제품에서 sweep이 도는 것)을 고정하는 행이 없다. 두 호출처에서 `lease=attempt`를 지운 변이가 155행을 모두 통과했다.
  - **P07-R1-02:** sweep이 지우기 실패를 삼키지 않는다. 임시 이름을 가진 파일이나 잠긴 고아 폴더 하나가 그 세션의 lease 생산 전체를 실패시킨다(probe 재현).
  - **P07-R1-03:** K 행의 자식 프로세스가 PYTHONPATH를 암묵적으로 물려받는다. 정확 tree 사본에서 PYTHONPATH가 없으면 설치된 다른 tree를 import한다(제 첫 실행에서 재현).
  - **P07-R1-04:** 봉인 §5의 "녹음 독립" 공통 단언이 S 6행과 D-02·D-05에 없고, 추록에도 없다.

# GS-P07 구현 r1 비작성자 검토

## 0. 대상·독립성·방법

- **배정:** root r131. 구현 rcy-claude-p9, 계약 rcy-claude-pb. 검토자 p8은 계약 r2·r3를 재확인했지만 구현과 봉인의 작성자가 아니다. 모두 Claude라 D06 예외이고, 인간 전문가나 실장비 검증을 대체하지 않는다.
- **근거:** 계약 r3 `build/gs-p07-contract/r3/contract.md`(`c079013f…`), 판정 `decisions-r3.json`·`decisions-r4.json`, 봉인 `build/gs-p07/case-space.md`(`b202810a…`, 봉인 기록 17:43:42Z, 후보 0)
- **대상(검토 중 고정 사본으로 봄):**

  | 파일 | sha256 앞 16 | 보고 기재 |
  |---|---|---|
  | `src/recoryn/storage/derived.py`(신규) | `760c4a76b275381d` | 같음 |
  | `src/recoryn/app/media.py` | `1fa4b33564d88095` | 같음 |
  | `src/recoryn/app/ai.py` | `72e943de52f60cc9` | 같음 |
  | `src/recoryn/ui/ai_bridge.py` | `c019911e3edf10c6` | 같음 |
  | `tests/unit/test_gsp07_derived_catalog.py` | `3463d64342542f29` | 같음 |
  | `tests/integration/test_gsp07_derived_failures.py` | `cd11f10db9435085` | 같음 |
  | `docs/testing/gs07-derived-artifact-cases.md` | `ce102e161a7fac0f` | 아래 |

  - **검토 중 바뀐 것(O-3):** 배정 시 `report.md` `2b3b3750…`였다. 04:27~04:28에 p9가 r131(main = `44fa342`)에 맞춰 BASE 표기를 고쳐, 보고 `e3a542eb…`, 사례 문서 `a2ea0e27…` → `ce102e16…`, `candidate.diff` `96bf4f11…` → `023c50fe…`, `hashes.json`이 다시 쓰였다. 제품·시험 bytes는 그대로다. 이 검토는 바뀐 뒤 bytes를 본다.
- **BASE:** main `44fa342`(OBS-AIB-01 공개). 후보 BASE 3파일(`media.py` `6512a120…`, `ai.py` `663dad9c…`, `ai_bridge.py` `8d6c811c…`)이 main과 같다.
- **방법:**
  - 코드 판독(제품 4파일 전문과 diff, 시험 2파일 전문, 사례 문서, 변이 정의)
  - p9 도구를 쓰지 않은 제 실행기로 가벼운 재현(§2)
  - probe 1개, 제 변이 3개(`work/review_mutants.py`)

## 1. 배정이 짚은 항목

| 항목 | 판단 | 근거(`derived.py` 줄) |
|---|---|---|
| 이름 문법·표지 codec | 맞음 | 최종 `(audio\|speaker)-[0-9a-f]{32}`, 임시 `.staging-…`(`:59-61`). 표지 키 집합 닫힘, producer는 kind별 닫힌 키·형이라 경로·비밀이 들어갈 수 없음(`:65-82`, `:204-265`). `decode_marker(folder=)`가 `artifact_id`와 폴더 이름 대조(`:273-282`) |
| begin | 맞음 | lease가 있으면 sweep(밖) → `root_mutex` 안: `get_session` → `sessions/<sid>` stat(없으면 `SESSION_TREE_MISSING`) → `derived/` 한 단계 → **등록** → 임시 `mkdir` → 밖에서 STAGING 표지 fsync. 구간 예외면 등록을 밖에서 해제(`:461-501`) |
| publish | 맞음 | 검증 재읽기 → extras·PUBLISHED 표지(fsync, 원자 교체) → rename(구간 안 `get_session` 재확인, 대상 있으면 `ARTIFACT_EXISTS`, `PermissionError`만 3회 재시도·대기는 밖) → 해제 → callback(밖, 예외는 `PUBLISH_CALLBACK_FAILED`)(`:346-403`) |
| abort | 맞음, A-8 해석 | 자기 경로만, 밖에서 지우고 실패는 삼킴, 해제는 finally(`:405-416`). 손상된 자기 표지는 자기 것으로 보고 지운다(O-1) |
| sweep | 구조는 맞음, 오류 처리에 결함 | 활성 집합 밖 임시 이름만, 지우기 직전 재확인, 링크 제외, `root_mutex` 밖(`:518-542`). **파일·`PermissionError` 처리 → P07-R1-02** |
| 활성 집합 | 맞음 | 모듈 수준 `_ACTIVE_LOCK`, root별 사전(`:93-124`). 잠금 순서는 `root_mutex` → 활성 잠금뿐이고, 활성 잠금을 쥔 채 `root_mutex`를 잡는 곳이 없다 |
| 분류·목록·제거 | 맞음 | 임시 → STAGING + marker 넷, 링크·문법 밖·최종+손상/미래/STAGING·`files` 불일치 → UNKNOWN, LEGACY의 `legacy_complete`(`:565-628`). `remove_artifact`는 PUBLISHED만(`:631-638`) |
| D-04a·D-04b | 맞음 | D-04a: 4단계 직후 lease 없이 `delete_session` → DELETED_LOCAL → 5단계 `OSError`, 트리 되살림 0, 활성 0. D-04b: `create_session`만 → `SESSION_TREE_MISSING`, 트리 없음. MG-10·16·17이 각자 이 행에서 죽는 것을 재현했다 |
| S-06 | 맞음 | barrier가 `_mkdir_temp` 직후(같은 구간 안)에서 기다리고, X의 sweep이 막히지 않는지(`x.is_alive()`)까지 본다. MG-13(구간 안 맞바꿈)이 이 행에서만 죽는 것을 재현했다 |
| `prepare_clips`·Job lease | 동작은 맞음, 고정 행 없음 | `ai.py`가 `owned_worker` 안의 `attempt`를 넘긴다(`:435`). 반환 clip 경로는 게시 뒤 최종 경로, `clips.json` bytes 형식은 예전 `atomic_json`과 같다(`canonical + "\n"`). **호출처 lease 전달을 잡는 행 없음 → P07-R1-01** |
| ai_bridge `_diarization_audio` | 맞음 | `begin(speaker)` → `audio.wav` 쓰기(실패면 abort) → `publish`. task가 `owned_worker` 안에서 `lease=attempt`를 넘긴다. 결과 경로는 `speaker-<hex>/audio.wav` |
| 원본 불변 | 맞음(행 일부 누락) | P 6·K 2·D-01·D-03이 chunk bytes·catalog 불변을 단언한다. S·D-02·D-05는 빠짐 → P07-R1-04 |
| 녹음 경로 | 영향 없음 | 녹음·capture 모듈은 바뀌지 않았다. 새 `root_mutex` 점유는 의도 확인·stat·`mkdir`·등록·rename뿐이고, 재시도 대기는 밖이다(R-01) |
| oracle 독립 | 맞음 | 표지 기대는 시험이 직접 만든 JSON·손 bytes(`M_BYTES`), sha256은 `hashlib`, 분류는 손 dict, 파일 사실은 `lstat`·`st_mtime_ns`. 신규 모듈 상수·codec으로 기대를 만들지 않는다. C-03만 재직렬화 비교다(O-5) |
| 변이가 의도한 행에서 죽는가 | 맞음 | p9 junit 17개에서 봉인 지정 행이 모두 FAIL(누락 0). MG-12는 A-5 재정의지만 본질(활성 집합 비공유)이 같다 |

## 2. 재현(이 PC, 제 실행기, 시험 프로세스 1개씩, `-W error::ResourceWarning`)

| 실행 | 결과 |
|---|---|
| 후보 새 2모듈 | **82 passed**(`cand-new2-v2`, 실패·오류·건너뜀 0) |
| BASE(`44fa342` + 시험만) | **77 failed / 5 passed**(`base-new2-v2`). 통과는 C-01~04·D-03으로 봉인 예상과 같다 |
| 후보 관련 8모듈(`test_media`, `test_ai_independent`, `test_diarization_independent`, `test_desktop_independent`, integration `test_packet_split`, unit `test_diarization`, `test_pending_deletions`, `test_selection_version_cas`) | **595 passed**(`cand-related`, 건너뜀 0) |
| p9 변이 MG-13 / MG-10 / MG-16 / MG-17(p9 변이 파일 그대로) | 각각 S-06 / D-04a / D-04b / D-04b **한 행만** FAIL |
| 제 변이 RV-AI-NOLEASE / RV-BR-NOLEASE(새 2모듈 + `test_ai_independent` + `test_diarization_independent`) | **둘 다 155 passed(생존)** → P07-R1-01 |
| 제 변이 RV-SWEEP-TRACKS(lease sweep이 세션 `tracks/`도 지움, 새 2모듈) | P-04, K-01, K-02 FAIL(S 행은 못 잡음) → P07-R1-04의 위험은 낮음 |
| probe `work/probe_sweep_errors.py` | 임시 이름 파일: 목록 UNKNOWN인데 lease `begin`이 `NotADirectoryError`. 잠긴 고아: lease `begin`이 `PermissionError` → P07-R1-02(`runs/probe-sweep-errors.json`) |
| p9 기록 대조 | HEAVY 단계 2 junit 2781/2781 LF·CRLF(건너뜀 0), 변이 junit 17개 |
| L34 | 실행마다 확인했고 대기 0 |

- **제 실행기 결함(정정):** 첫 실행(`cand-new2`)에서 K-01·02가 실패했다. 원인은 제 실행기의 PYTHONPATH가 깨져(`…\gsp07$TREE\src`), 자식 프로세스가 편집 설치된 작업 tree(`D:\project\Recoryn\src`, `derived` 없음)를 import한 것이다. 실행기를 고친 뒤 82/82다. 이 일이 P07-R1-03의 실제 재현이다.

## 3. 발견

### P07-R1-01 · S3 — 제품 호출처의 Job lease 전달(= 제품에서 sweep이 도는 것)을 고정하는 행이 없다

- **사실:**
  - 충돌·정리 실패 잔여물(K-01·02, 정리 실패한 P)을 치우는 길은 lease 아래 sweep 하나다. sweep은 `begin(lease=…)`일 때만 돈다.
  - 제품에서 lease를 넘기는 곳은 두 줄이다: `app/ai.py:435`(`prepare_clips(…, lease=attempt)`), `ui/ai_bridge.py:1116-1117`(`_diarization_audio(…, lease=attempt)`).
  - 봉인의 K·D·P-04 행은 API를 직접 부르며 lease를 시험이 넘긴다. C-01은 실제 `AIService.transcribe`를 돌리지만 경로 형식만 본다.
- **재현:** 두 줄에서 `lease=attempt`를 지운 변이 RV-AI-NOLEASE·RV-BR-NOLEASE가 새 2모듈과 `test_ai_independent`·`test_diarization_independent`(155행)를 모두 통과했다.
- **영향:** 이 인자가 회귀로 빠지면 제품에서 sweep이 영영 돌지 않는다. 그러면 충돌 잔여물이 계속 쌓인다. 이것은 GF-16이 막으려는 결과이고, 어떤 시험도 알려 주지 않는다.
- **제안:**
  - 제품 경로 행 1~2개를 더한다. 예: 세션 `derived/`에 고아 임시 폴더를 둔 뒤 실제 `AIService.transcribe` 작업을 끝까지 돌려, 고아가 사라지고 새 PUBLISHED가 생기는지 본다.
  - 화자 분리는 `DesktopAI` task 경로로 같은 행을 둔다. 무거우면 task가 `_diarization_audio`에 lease를 넘기는지 spy로 본다.
  - 변이 두 개(호출처 lease 제거)를 목록에 더한다.

### P07-R1-02 · S3 — sweep이 지우기 실패를 삼키지 않아, 파일 하나나 잠긴 고아 하나가 그 세션의 lease 생산을 모두 실패시킨다

- **코드:**
  - `sweep`(`:528-541`)은 `_TEMP` 이름이면 종류를 보지 않고 `_remove_tree`를 부른다. 그리고 `FileNotFoundError`·`ValidationError`만 잡는다.
  - `begin`은 sweep 예외를 그대로 낸다(`:474-475`).
- **재현(probe):**
  - (a) `derived/`에 `.staging-audio-<32 a>` **파일**이 있으면, 목록은 이것을 UNKNOWN으로 분류한다(GI-4상 지우지 않을 대상). 그런데 lease `begin`이 `remove_tree` → `iterdir`에서 `NotADirectoryError: [WinError 267]`로 실패한다.
  - (b) 고아 임시 폴더를 지우다 `PermissionError`가 나면 lease `begin`이 그 예외로 실패한다.
- **영향:**
  - (a)는 사람이 지우기 전까지 그 세션의 전사·화자 분리가 모두 실패한다.
  - (b)는 Windows의 일시 잠금(백신·색인)만으로도 새 작업이 실패한다.
  - 둘 다 녹음·원본에는 영향이 없다.
  - 계약 §2.3의 정리 원칙("정리가 실패하면 원래 예외가 우선이고, 폴더는 다음 sweep 대상으로 남는다")과, 분류가 UNKNOWN으로 남기는 것을 sweep이 지우려는 것이 서로 어긋난다.
- **제안:**
  - sweep은 디렉터리(링크 아님)인 임시 이름만 대상으로 한다. 파일 등은 UNKNOWN으로 남긴다.
  - 항목별로 `OSError`를 잡아 남기고 다음 sweep에 맡긴다. sweep 실패가 새 생산을 실패시키지 않게 한다.
  - 행 2개((a) 파일 유지 + 생산 성공, (b) 잠긴 고아 유지 + 생산 성공 + 다음 sweep에서 제거)와 변이를 더한다.

### P07-R1-03 · S3 — K 행의 자식 프로세스가 PYTHONPATH를 암묵적으로 물려받아, 정확 tree 사본에서 다른 tree를 시험할 수 있다

- **시험:** `_crash`(`test_gsp07_derived_failures.py:270-288`)는 `env=dict(os.environ)`로 자식을 띄운다. 자식이 어느 `recoryn`을 import할지 정하지 않는다.
- **기존 관례:** 같은 저장소의 자식 프로세스 시험은 이 checkout의 `src`를 명시한다(`test_diarization_independent.py:168`·`:609`, `test_health_crash.py:153`, e2e `test_cli_finalize.py:3` "Subprocesses import this checkout's src (PYTHONPATH) so an isolated copy tests itself").
- **재현:** 제 실행 환경에서 PYTHONPATH가 실제 tree를 가리키지 않자, 부모 pytest는 `pythonpath = ["src"]`로 맞는 tree를 썼다. 그러나 K 자식은 편집 설치된 작업 tree를 import해 `cannot import name 'derived'`로 실패했다(`runs/cand-new2.log`).
- **영향:** 지금은 실패로 드러났다. 하지만 작업 tree에 `derived.py`가 생긴 뒤(공개 뒤)에는, 사본 시험이 후보 대신 작업 tree의 코드로 K 행을 **조용히 통과**할 수 있다.
- **제안:**
  - 자식 env의 PYTHONPATH를 `Path(__file__).resolve().parents[2] / "src"`로 정한다.
  - 자식이 import한 `derived.__file__`이 그 tree 아래인지 READY 줄과 함께 확인한다.

### P07-R1-04 · S3 — 봉인 §5 "녹음 독립" 공통 단언이 S 6행과 D-02·D-05에 없고, 추록에도 없다

- **봉인 §5:** "P·K·S·D 행은 원본 chunk bytes와 `library.chunks` 결과가 바뀌지 않았음을 함께 단언한다."
- **시험:**
  - P 6·K 2·D-01·D-03은 단언한다(`_media`·`_clean_failure`).
  - 단위 파일의 S-01~06과 통합 D-02·D-05는 단언하지 않는다.
  - D-04a(트리 삭제)·D-04b(chunk 0)는 성질상 해당하지 않는다.
- **위험:** 낮다. 세션 `tracks/`를 지우는 제 변이는 P-04·K-01·02가 잡았다. 그래도 봉인 대비 차이가 추록 없이 남아 있다.
- **제안:** S 6행과 D-02·D-05에 같은 단언을 더한다(`record()`가 chunk를 만드므로 쉽다). 또는 사례 문서 §3에 추록으로 적는다.

## 4. 관찰(발견 아님)

- **O-1 A-8(손상된 자기 표지):** 자기 임시 폴더의 표지가 JSON으로 읽히지 않으면 자기 것으로 보고 지운다(`_owned` `:419-435`). 경로가 자기 무작위 hex라 남의 폴더일 수 없다. 다른 `artifact_id`의 유효한 표지면 지우지 않는다(X-05). 계약 문구("표지가 있으면 `artifact_id` 일치")의 해석으로 타당하다. 추록에 적혀 있다.
- **O-2 A-2(lease는 불투명 token):** 모듈이 진위를 확인하지 않는다. 지금은 두 제품 호출처의 규율에 기댄다. 그래서 P07-R1-01이 중요하다.
- **O-3 검토 중 산출 변경:** §0. BASE 표기 수정뿐이고 제품·시험 bytes는 그대로다.
- **O-4 데이터 파일 fsync:** clip WAV(`media.py:248`)와 speaker `audio.wav`는 fsync 없이 쓰고, PUBLISHED 표지만 fsync한다. BASE와 같고, 전원 장애 내구성은 주장하지 않는다(사례 §5). 잘린 파일은 `files` 불일치로 UNKNOWN이 되어 보수 쪽으로 실패한다.
- **O-5 C-03:** 기대가 읽은 값을 재직렬화한 bytes다. 형식(정렬 키·구분자·개행) 검사로는 충분하고, 키 집합·값은 따로 손으로 단언한다.
- **O-6 MG-11 범위:** 봉인 "폴더 삭제·fsync를 `root_mutex` 안에서"를 abort의 삭제만 안으로 옮겨 구현했다. fsync를 옮기는 경우는 R-01 spy가 `fsync`를 밖 집합에 요구하므로 같은 행이 잡을 것으로 본다[추론].

## 5. 확인하지 않은 것

- 전체 suite CRLF + coverage 예산(p9의 HEAVY 단계 3, 대기열 2번)
- p9의 HEAVY 단계 2(22모듈 2781) 전체 재실행. 기록 대조와 8모듈 재현으로 대신했다.
- U2 공개 뒤 lease 의존 행의 재실행(판정 r4)
- 실제 GUI, Windows 실장비의 rename 잠금 빈도, 원격 CI

## 6. 운영

- 하위 에이전트 0, Workflow 도구 미사용
- **쓰기:** `build/gs-p07/impl/review-p8-r1/`(report, checkpoint, `work/` 실행기·변이·probe, `runs/`), scratchpad `gsp07/`(지움)
- Git 쓰기, 구현 산출(`build/gs-p07/impl/` 본체)·공유 src·tests·docs 쓰기, 자동 메모리 쓰기 없음

## 구현 검토 R2(rcy-claude-p8, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE — GS-P07 구현 r2 재확인(rcy-claude-p8, R1 검토자, 배정 r137). P07-R1-01~04 네 건 모두 판정 r5대로 닫혔다. 새 행과 새 변이를 재현했다: 새 2모듈 LF ×2·CRLF 87/87, BASE 82 실패 / 5 통과, MG-18~21이 지정 행에서 죽음, 관련 10모듈 682/682. 막지 않는 관찰 3건(O-1 sweep 점검의 항목별 처리 누락, O-2 MG-20 제목, O-3 X-11만 지키는 성질)을 남긴다. 자기 최종 승인 아님

# GS-P07 구현 r2 재확인(p8)

## 0. 대상과 근거

| 항목 | 값 |
|---|---|
| 대상 | `build/gs-p07/impl/r2/`(작성 p9). 보고 `report.md` `b15d0a93…`, `candidate.diff` `be0ec163…`, `r1-to-r2.diff` `1295e037…`, `mutants/index.json` `d267a8e9…`, `runs/heavy.json` `72d0bf41…` |
| 근거 | 내 R1 `../review-p8-r1/report.md` `eec437d5…`, 판정 `build/gs-p07-contract/decisions-r5.json` |
| BASE | main `44fa342` |

**후보 bytes(r1 대비)**
- 바뀐 것: `derived.py` `760c4a76` → `09d29b12`, 시험 2파일, 사례 문서
- 같은 것: `media.py` `1fa4b335`, `ai.py` `72e943de`, `ai_bridge.py` `c019911e`
  - 제품 호출처 코드는 r1과 bytes가 같다.
  - `candidate/base/`의 세 파일은 `44fa342` blob과 같다(확인함).

## 1. R1 발견별 판정

| R1 | 판정 r5 요구 | r2 | 판정 |
|---|---|---|---|
| P07-R1-01 | 두 제품 호출처가 Job lease를 넘기는 것을 고정하는 행, `lease=attempt`를 지운 변이 | LP-01: 실제 `AIService.transcribe` 작업이 세션의 고아 임시 폴더를 지우고 PUBLISHED 1을 남긴다(녹음 독립 포함). LP-02: AST로 세 가지를 고정한다. 전사 `run(attempt)` → `prepare_clips(lease=attempt)`, `task`가 `owned_worker` 안에서 `run`을 부름, 화자 분리 `task(attempt)` → `owned_worker` 안 `_diarization_audio(lease=attempt)`. 변이 MG-18·19는 내 R1의 RV-AI-NOLEASE·RV-BR-NOLEASE와 같은 주입이다 | **닫힘.** 재현: MG-18 → LP-01·LP-02, MG-19 → LP-02 |
| P07-R1-02 | 임시 이름 디렉터리만 대상, 항목별 `OSError`를 잡아 기록하고 다음 sweep에 맡김, sweep 실패가 새 생산을 실패시키지 않음, 행 (a)(b), 변이 | `sweep`이 `is_dir()`인 임시 이름 항목만 다룬다. `_remove_tree`의 `OSError`·`ValidationError`를 항목별로 잡아 `SweepResult.failed`에 남긴다. `begin`은 sweep 자체의 실패도 기록만 하고 계속한다. 행 S-07(a)·S-08(b, 실제로 열린 핸들), 보조 X-11. 변이 MG-20·21 | **닫힘.** 재현: MG-20 → S-08, MG-21 → S-07. 내 R1 probe 두 경우가 이제 "begin ok"다. 항목 점검 쪽 빈틈은 O-1(막지 않음) |
| P07-R1-03 | K 자식에 시험 대상 tree를 가리키는 PYTHONPATH를 명시하고 `recoryn.__file__`을 단언 | 자식 env `PYTHONPATH = <시험 파일 기준 tree>/src`, `PYTHONNOUSERSITE=1`. 자식이 READY 줄에 `recoryn`·`derived`의 `__file__`을 싣고, 부모가 둘 다 그 `src` 아래인지 단언한다 | **닫힘.** 재현: 부모 PYTHONPATH를 일부러 작업 tree(`D:\project\Recoryn\src`)로 틀어 돌렸다. r2 K 2행은 통과했다. 같은 환경에서 r1 시험 파일은 2행 모두 실패했다(자식이 작업 tree를 import해 `cannot import name 'derived'`) |
| P07-R1-04 | 봉인 §5 녹음 독립 공통 단언을 S 6행과 D-02·D-05에 넣거나 이유를 추록 | S-01~06(과 S-07·08): chunk bytes + `library.chunks` 전후 비교. D-02·D-05: 의도 전 chunk 경로를 잡고 의도 뒤에는 그 경로의 bytes만 비교한다. 의도가 생기면 `library.chunks`가 거부하기 때문이며, 추록 A-15에 적었다 | **닫힘.** 재현: 내 R1 변이 RV-SWEEP-TRACKS(sweep이 tracks 폴더도 지움)가 r2 시험에서는 12행으로 죽는다(S-01~04·06~08, P-04, K-01·02, D-05, LP-01). R1에서는 P-04·K-01·K-02 3행이었다 |

- **함께 바뀐 것:** sweep 반환형이 `SweepResult`가 되어 L 행·S-06·X-08·X-09 단언이 맞춰졌다. X-08(안에 링크)은 이제 `failed`에 `ValidationError`로 남는다. 판정 r5와 맞다.
- **CI OS:** S-08은 Windows의 "열린 파일 삭제 거부"에 기댄다. CI는 `windows-latest`뿐이라(`.github/workflows/core.yml:12`, `:53`) 문제없다.

## 2. 재현(이 PC, 시험 프로세스 1개씩, `-W error::ResourceWarning`, PYTHONPATH는 사본 tree)

| 실행(`runs/`) | 결과 |
|---|---|
| `cand-new-1`, `cand-new-2`(새 2모듈, LF) | 87 / 87 passed |
| `cand-new-crlf`(`.py` 261개 모두 CRLF) | 87 passed |
| `base-new`(BASE + 새 시험만) | 82 failed / 5 passed. 통과 집합은 D-03, C-01~04로 p9 기록과 같다 |
| `mut-MG-18` / `-19` / `-20` / `-21` | 실패 행: LP-01·LP-02 / LP-02 / S-08 / S-07. 지정 행과 같고 error 0이다. X-11이 들어간 최종 단위 파일(87행)로 돌렸다. p9 `heavy.json`은 X-11 전 86행이다 |
| `mut-RV-BEGIN-NOCATCH`(내 변이: `begin`의 sweep 실패 catch 제거) | X-11 하나만 실패(O-3) |
| `mut-RV-SWEEP-TRACKS`(R1 변이를 r2 반환문에 다시 고정) | 12행 실패(위 P07-R1-04) |
| `k-wrongpath-r2` / `k-wrongpath-r1test` | 2 passed / 2 failed(r1 시험, 자식 import 오류) |
| `probe-sweep-r2.json` | (a) 임시 이름 파일: begin ok, 파일 남음. (b) 고아 1개 제거 실패(seam): begin ok, 나머지 2개 제거, 실패 1개 기록. (c) 고아 1개의 링크 점검이 `PermissionError`: begin ok, 하지만 **3개 모두 남음**, `failed = [("", "PermissionError")]`(O-1) |
| `cand-related10`(R1의 8모듈 + 새 2, LF) | 682 passed(p9 681 + X-11) |
| `heavy.json` 대조 | 21/21 `killed`·`all_designated` 참, l34 기록 비어 있음 |
| L34 | 모든 실행 대기 0, 최소 RAM 11.56 GB, 커밋 여유 5.84 GB |

**다시 돌리지 않은 것:**
- 봉인 변이 17개(p9 `heavy.json` 대조만)
- 관련 모듈 CRLF
- 전체 suite(HEAVY 단계 3)

## 3. 관찰(막지 않음, 심각도 없음 ~ 권고)

### O-1 sweep 항목 점검이 항목별 처리 밖에 있다(권고)

- **코드:** `derived.py` `sweep`의 루프에서 `path.is_dir()`, `_is_link(path)`(→ `_safe.check_path` → `lstat`), `_is_active`가 `try` 밖에 있다.
  - `_is_link`는 `ValidationError`만 잡는다.
  - Python 3.13 `Path.is_dir()`는 ENOENT 등만 삼키고 EACCES는 올린다.
- **영향:**
  - 점검에서 난 `OSError`는 sweep 밖으로 나간다. 그러면 `begin`이 목록 실패로 기록하고(`("", 클래스)`) 생산은 계속한다. 판정 r5의 "생산을 실패시키지 않음"은 지켜진다.
  - 다만 그 sweep의 나머지 항목은 정리되지 않는다. 기록도 항목이 아니라 목록 탓으로 남는다.
  - 원인이 지속되면(그 폴더의 ACL이 속성 읽기를 거부하는 경우) 그 세션의 정리가 매번 막힌다.
  - probe (c)에서 재현했다: 고아 3개가 모두 남았다.
- **빈도:** 사용자 자신의 앱 데이터 폴더에서 속성 읽기가 거부되는 일은 드물다. 그래서 막지 않는다.
- **권고:** 세 점검을 항목별 `try` 안으로 옮기고, 실패를 그 항목 이름으로 기록한다. 고칠 범위는 몇 줄이다. 지금 고칠지 다음 단위로 미룰지는 root가 정한다.

### O-2 MG-20 제목이 r2의 실제 효과와 다르다

- **제목:** "sweep lets a removal OSError fail the production"
- **실제 효과:** r2에서는 `begin`의 catch가 이 예외를 받으므로 생산은 실패하지 않는다. MG-20의 효과는 두 가지다.
  - 기록이 `("", "PermissionError")`가 된다.
  - 남은 항목의 정리가 멈춘다.
- **검출 근거:** S-08은 바로 이 두 차이(실패 기록의 이름, `removed` 집합)로 MG-20을 죽인다. 이 실패 메시지를 확인했다.
- **결론:** 검출은 맞고 제목만 고치면 된다. 예: "a removal OSError aborts the rest of the sweep". 대상은 `mutants/index.json`과 문서 §4다.

### O-3 "sweep 실패가 새 생산을 실패시키지 않음"을 지키는 행이 보조 행 X-11 하나다

- 판정 r5의 이 성질은 `begin`의 catch가 맡는다.
- 이 catch를 지운 내 변이 RV-BEGIN-NOCATCH는 X-11에서만 죽는다. S-08은 항목별 catch가 받아 통과한다.
- X-11은 문서에서 "보조 행, 변이 대상 밖"으로 적혀 있다.
- **권고:** 이 성질의 지정 행으로 X-11을 문서 §2·§4에 적거나, 변이 표에 한 줄을 더한다.

### 기타(동의)

- **LP-02는 이름 기반 AST 고정이다.** 리팩터 때 조용히 통과하지 않고 실패한다. 화자 분리 task 전 경로는 UI 영역이라는 A-12의 이유에 동의한다.
- **`SweepResult.failed`는 메모리에만 남고 사용자 고지가 없다.** p9가 미검증·한계로 적었다. 계약 §2.3의 "다음 sweep 대상" 범위 안이다.

## 4. 운영

- 하위 에이전트 0, Workflow 도구 미사용
- **쓰기:** `build/gs-p07/impl/review-p8-r2/`(report, `work/`, `runs/`), scratchpad `g7r2/`(지움)
- Git 쓰기, 대상·공유 파일 쓰기, 자동 메모리 쓰기 없음
- **다른 작업자 산출 처리:** p9 산출과 내 R1 폴더는 읽기만 했다. 내 R1 변이 RV-SWEEP-TRACKS는 r2 반환문에 맞춰 이 폴더의 `work/review_mutants.py`에서 다시 정의했다.
