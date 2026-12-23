# GS-P07 파생 오디오 Artifact 경우의 수

- **상태:** 구현 r2 + FU. r1의 비작성자 검토(p8 R1, CHANGES_REQUESTED S3 4)를 판정 r5대로 반영했다(§3 A-12~A-15). r2는 p8 재확인 R2에서 ACCEPTABLE을 받았고, 막지 않는 관찰 O-1~O-3을 판정 r6의 FU가 닫는다(§3 A-16~A-18). 작성자 게이트 결과는 §4에 있다. FU r1은 pB 검토 R1에서 CHANGES_REQUESTED S3 1(PB-FU-01)이었고, FU r2가 판정 r7대로 행 S-09b를 더했다(§3 A-16). FU r2의 재확인 전이다.
- **작성:** 구현 rcy-claude-p9(root 배정 r126, r2는 r133, FU는 r151, FU r2는 r159). 계약은 pB가 썼다. 같은 모델 사이의 작업이며(D06 예외), 인간 전문가나 실장비 검증을 대체하지 않는다.
- **근거:**
  - 계약 r3 `build/gs-p07-contract/r3/contract.md`(`c079013f…`)와 판정 decisions-r1~r5
  - p8 R1 `build/gs-p07/impl/review-p8-r1/report.md`(`eec437d5…`)와 판정 r5 `build/gs-p07-contract/decisions-r5.json`(`1fac0344…`)
  - p8 R2 `build/gs-p07/impl/review-p8-r2/report.md`(ACCEPTABLE, 관찰 O-1~O-3)와 판정 r6 `build/gs-p07-contract/decisions-r6.json`(`ebb84911…`)
  - pB FU 검토 R1 `build/gs-p07-fu/review-pb-r1/report.md`(`39abd877…`, CHANGES_REQUESTED S3 1)와 판정 r7 `build/gs-p07-contract/decisions-r7.json`(`1d10dbf6…`)
  - 판정 r4 `build/gs-p07-contract/decisions-r4.json`(`f5267af9…`): 파일 집합 7개는 모두 U2 밖이다. BASE는 OBS-AIB-01 공개 후보 r2 `44fa342`이고, gate 전에 공개된 main 위로 맞춘다
- **BASE:** FU는 GS-P07 공개 commit `2237acb`(지금 main) 위다. r2는 main `4837b90`(GS-P06b 공개, root r141). 구현과 r1·r2 가벼운 실행은 main `44fa342`(OBS-AIB-01 공개) 위였다. `44fa342..4837b90`의 6경로(`capture/queue.py`, 시험 3, 문서 2)는 이 단위의 7파일과 겹치지 않고, 이 단위가 바꾸는 `app/media.py`·`app/ai.py`·`ui/ai_bridge.py`의 blob도 두 commit에서 같다. 새 BASE에서 신규 2모듈(87 passed)과 전체 suite(§4, HEAVY 단계 3)를 다시 돌렸다
- **봉인(코드보다 먼저):** pB의 `build/gs-p07/case-space.md`(`b202810a…`, 45행, 변이 17). 이 문서는 그 요지와 결과다. 봉인과 달라진 점은 §3 추록에 적는다.

## 1. 바뀐 동작

| 항목 | 전 | 후 |
| --- | --- | --- |
| 생산 위치 | 최종 이름 `derived/audio-<hex>`·`speaker-<hex>`에 바로 `mkdir`하고 쓴다 | 신규 `recoryn.storage.derived`가 임시 이름 `.staging-<kind>-<hex>`에 만들고, 검증 뒤 rename 한 번으로 최종 이름에 게시한다 |
| 표지 | 없음 | `artifact.json`(schema 1): `artifact_id`, `kind`, `session_id`, `state`(STAGING/PUBLISHED), `created_utc`, `published_utc`, `producer`(kind별 닫힌 키), `files`(name·bytes·sha256). 경로·비밀·예외 문구는 넣을 수 없다 |
| 실패 | 부분 clip·0 B 파일이 최종 이름에 남는다 | 자기 임시 폴더를 지우고 원래 예외를 낸다. 정리가 실패해도 원래 예외가 이긴다 |
| 세션 트리 | `mkdir(parents=True)`와 `atomic_json`이 지워진 `sessions/<sid>`를 되살릴 수 있다 | `sessions/<sid>`는 만들지 않는다(없으면 `SESSION_TREE_MISSING`). `derived/`는 한 단계만 만들고, 밖의 쓰기는 부모를 만들지 않는다 |
| `root_mutex` 안 | 의도 확인과 `mkdir` | 의도 확인, `sessions/<sid>` stat, `derived/`·임시 `mkdir`, 활성 집합 등록, rename뿐이다. fsync·삭제·callback·재시도 대기는 밖이다 |
| 잔여 정리 | 없음 | 같은 세션의 새 생산 직전, 호출자가 Job lease를 넘길 때만 sweep한다. 활성 집합 밖의 임시 이름 **디렉터리**만 지운다(표지 상태 무관, 링크·임시 이름 파일 제외). 항목별 실패(잠금 `OSError`, 안의 링크, FU부터는 항목 점검 자체의 오류도)는 `SweepResult.failed`에 그 항목 이름과 오류 클래스 이름으로 남기고 다음 sweep에 맡긴다. sweep 실패는 새 생산을 실패시키지 않는다(r2) |
| 목록 | 없음 | `list_artifacts`: STAGING / PUBLISHED / LEGACY / UNKNOWN. 쓰기 0 |
| 호출처 | `prepare_clips`, `_diarization_audio`가 직접 만든다 | 둘 다 새 모듈을 쓴다. 전사(`app/ai.py`)와 화자 분리(`ui/ai_bridge.py`)는 Job lease(attempt)를 넘긴다. 반환 경로는 게시된 최종 경로다 |

**분류(손 표, 계약 §2.4).** 임시 이름 폴더는 표지와 관계없이 STAGING이고, `marker`는 `none`·`STAGING`·`PUBLISHED`·`damaged` 가운데 하나다.

| 폴더 | 분류 |
| --- | --- |
| 임시 이름 | STAGING(`marker`, `active`) |
| 최종 이름 + PUBLISHED 표지 + `files` 일치 | PUBLISHED |
| 최종 이름 + 표지 없음 | LEGACY(`audio-*`는 `clips.json` 유무로 `legacy_complete` true/false, `speaker-*`는 null) |
| 링크·재분석 지점, 문법 밖, 최종 이름 + 손상·미래·STAGING 표지, `files` 불일치, 최종 이름 안의 링크·폴더 | UNKNOWN |

- 폴더 안 `.tmp-<32hex>`는 `files` 대조에서 빼고 `stray_temp`로 센다.
- **API:** `begin(library, session_id, kind, *, producer, lease=None) → Production`(`Production.sweep`에 그 생산 직전 sweep의 결과), `Production.publish(*, extras, expected) → PublishResult`, `Production.abort()`, `sweep(root, session_id) → SweepResult(removed, failed)`, `list_artifacts(root, session_id)`, `remove_artifact(root, session_id, artifact_id)`, `active_ids(root)`, `set_publish_callback(root, callback)`.
- **rename 재시도:** `PermissionError`(Windows 잠금)일 때만 3회까지 한다. 시도 사이에는 `root_mutex`를 놓고 0.05초 기다린다. 대상이 있으면 `StateConflict("ARTIFACT_EXISTS")`다.
- **callback:** rename 직후 `root_mutex` 밖에서 한 번 부른다(`session_id`, `artifact_id`, `published_utc`). 예외는 `PublishResult.callback_error = "PUBLISH_CALLBACK_FAILED"`로만 남고, 게시는 유효하다. I/O는 0이다.

## 2. 행(봉인 45 + r2 4 + FU 2 = 51. unit 28 + integration 23, ID는 봉인 §3과 r2·FU 추록)

| 가족 | 행 | 파일 | 방법 |
| --- | ---: | --- | --- |
| L | 9 | unit | L-01은 실제 `begin`의 활성 임시, L-02~09는 손으로 만든 폴더. 기대는 손 분류 dict다. 목록 전후 bytes·`st_mtime_ns`가 같다. sweep primitive로 지워질 폴더를 손 표와 맞춘다 |
| M | 7 | unit | 표지 bytes 손 literal, 닫힌 code 손 literal. M-06은 `os.replace` 거부 |
| S | 6 + 2 + 2 | unit | lease는 불투명 token이다(S-01~05). S-06은 임시 `mkdir` primitive 직후 barrier(상한 10초). 6행 모두 녹음 독립(chunk bytes + `library.chunks`)을 단언한다(r2). r2 S-07은 임시 이름 **파일**, S-08은 실제로 열린 핸들로 잠긴 고아다. FU S-09는 고아 하나의 항목 점검(`_is_link`)이 `PermissionError`를 낼 때를 본다. 그 이름으로만 기록되고, 나머지 고아는 지워지며, 생산이 계속되고, 원인이 사라진 다음 sweep이 그 고아를 지운다. FU r2 S-09b는 같은 단언을 디렉터리 점검(`path.is_dir()`)의 `PermissionError`로 본다. 주입이 sweep의 그 점검에 닿았는지도 단언한다(`asked == [그 이름]`) |
| R | 1 | unit | `root_mutex` spy가 점유 중 호출을 기록하고 허용 목록과 비교한다. rename 1회 `PermissionError`로 재시도 대기도 지난다 |
| G | 1 | unit | callback 안에서 다른 스레드가 `root_mutex`를 바로 잡는지 본다. 예외 뒤 tree 불변 |
| P | 6 | integration | 실패 지점마다 seam 주입. 원래 예외, 임시 0, 활성 해제, 원본 bytes·catalog 불변 |
| K | 2 | integration | 실제 하위 프로세스를 지점 도달 신호 뒤 kill. 자식의 PYTHONPATH는 시험 대상 tree의 `src`이고, 자식이 보낸 `recoryn`·`derived`의 `__file__`이 그 아래인지 단언한다(r2). 다음 Job lease 아래 생산 뒤 임시 0 |
| D | 6 | integration | D-01·02·03·05는 실제 Job 묶음(`bind_session` + `claim`), D-04a·04b는 lease 없음. D-02·D-05는 원본 chunk bytes 불변을 단언한다(r2, A-15) |
| C | 4 | integration | 새 모듈을 쓰지 않는다(BASE PASS 기대). C-01은 실제 `AIService.transcribe` |
| SP | 2 | integration | `DesktopAI._diarization_audio`를 가짜 window로 부른다. SP-02는 실제 Job lease |
| FP | 1 | integration | `derived/`가 없는 세션의 첫 생산. `sessions/<sid>` 밖 파일 bytes·mtime 불변(SQLite `-wal`·`-shm` 제외) |
| LP | 2 | integration | r2. LP-01은 실제 `AIService.transcribe` 작업이 세션의 고아 임시 폴더를 지우는지 본다(제품에서 sweep이 돎). LP-02는 두 호출처가 `owned_worker` 안에서 Job attempt를 `lease=`로 넘기는지 AST로 고정한다 |

- **지정 행(FU, A-18):** "sweep 실패가 새 생산을 실패시키지 않음"(판정 r5, `begin`의 sweep 실패 처리)의 지정 행은 X-11이다. 변이 MG-23이 이 행에서 죽는다.

## 3. 봉인 대비 추록

| ID | 봉인 | 구현 | 사유 |
| --- | --- | --- | --- |
| A-1 | `list_artifacts(session_id)`, `remove_artifact(session_id, artifact_id)` | 모듈 함수라 첫 인자로 Library `root`를 받는다 | 모듈에 Library 상태가 없다. 호출자는 `library.root`를 넘긴다 |
| A-2 | lease는 Job lease | `lease`는 불투명 token이다. 모듈은 진위를 확인하지 않는다. 제품 호출처 두 곳은 `owned_worker` 안의 attempt를 넘긴다 | 확인하려면 `jobs`(U2 파일)를 storage에서 import해야 한다. 잘못 넘기면 sweep만 일어나며, sweep은 활성 집합 밖 임시 이름만 지운다 |
| A-3 | callback 연결 방식 미정 | `set_publish_callback(root, callback)` root별 등록 | `prepare_clips` 서명을 G-P14 때 다시 바꾸지 않기 위해서다. 등록이 없으면 부르지 않는다 |
| A-4 | MG-8 "P(정리 실패 주입)" | P-04 뒤쪽 단계에 `_remove_tree`가 `PermissionError`를 내는 주입을 넣었다. 행 수는 그대로다 | 원래 예외 우선, 활성 해제, 남은 임시가 다음 lease 생산의 sweep으로 지워짐을 한 행에서 본다 |
| A-5 | MG-12 "활성 집합을 `AIService` 인스턴스에 둠" | speaker producer가 모듈 활성 집합에 등록하지 않는 변이로 옮겼다 | 변이의 본질(전사와 화자 분리가 활성 집합을 공유하지 않음)을 같은 파일 안에서 재현한다 |
| A-6 | D-05 "삭제가 sweep 때문에 실패하지 않음" | 두 단계다. A: lease 아래 sweep을 지우기 직전에 멈추고 `delete_session` → DELETE_PENDING, 예외 0, 뒤에 DELETED_LOCAL. B: 삭제의 트리 제거 순간에 lease 없는 `begin` → 의도 거부, 고아 임시 그대로 → DELETED_LOCAL | 경쟁의 실패 결과(부분 제거)는 비결정이다. B는 그 전제(lease 없는 sweep 0)를 파일 사실로 본다. MG-9를 D-05에서도 잡는다 |
| A-7 | 봉인 §2 실패 지점 "rename 실패" | P-05는 `_new_hex`를 고정해 같은 최종 이름을 미리 만든다 | 무작위 hex를 oracle에 쓰지 않고 대상 있음을 만든다 |
| A-8 | 표지 손상의 자기 정리 | 자기 임시 폴더 표지가 읽히지 않으면(쓰다 실패) 자기 경로로 보고 지운다. 다른 `artifact_id`를 가리키는 유효한 표지면 지우지 않는다 | 계약 §2.3 "표지가 있으면 `artifact_id` 확인"의 해석. 손상 표지는 확인할 id가 없다 |
| A-9 | 45행 | 보조 행 X-01~X-10(31 node)을 단위 파일에 더했다(r2에서 X-11: sweep 목록 실패를 기록만 하고 생산 계속, 1 node). 봉인 분모와 변이 대상 밖이다. 단 X-11은 FU에서 MG-23의 지정 행이 됐다(A-18) | 표지 거부 표(21), 게시 두 번, extras 거부, rename 재시도 소진(3회·대기 2회), A-8 두 경우, 검증 거부, `begin` 거부와 해제, 안에 링크가 있는 임시 폴더, 분류 경계, `remove_artifact`. `storage` 묶음 coverage 예산(line 95 / branch 90)을 지키려는 것이다 |
| A-10 | BASE 사유 "지금은 되살림"(D-04a), "정리 없음"(P) | BASE에서는 새 모듈 import 실패로 먼저 실패하는 행이 많다(§4) | 되살림·정리 누락 자체는 변이 MG-10·MG-1이 같은 행에서 드러낸다 |
| A-11 | MG-6은 L-07, MG-7은 L-02도 잡아야 한다 | 첫 변이 실행에서 두 행이 지정 행을 놓쳤다(변이는 다른 행에서 죽음). L-07에 유효한 PUBLISHED 표지가 다른 `artifact_id`를 가리키는 최종 폴더를 더했다. L-02에는 실제 `begin` 뒤 정리가 실패해 남은 임시 폴더 node(`test_GS07_L_02_leftover_of_a_real_production`)를 더했다 | 봉인의 L-07 "손상 표지"는 M 가족 정의(손상·미래·`artifact_id` 불일치)를 따른다. 손으로 만든 L-02 폴더는 생산 이름을 관찰하지 못한다 |
| A-12 | (r2, P07-R1-01) 봉인에 없음 | LP-01(실제 전사 작업이 고아를 지움)과 LP-02(두 호출처의 `lease=attempt`를 AST로 고정)를 더했다. 변이 MG-18(`ai.py` 호출처 lease 제거)·MG-19(`ai_bridge.py` 호출처 lease 제거) | 봉인의 K·D·P-04 행은 API에 lease를 직접 넘겨, 호출처에서 인자가 빠져도 잡지 못했다(p8 RV-AI/BR-NOLEASE 생존). 화자 분리 task를 끝까지 돌리려면 Qt window·확인된 모델·승인 상태가 필요해 UI 시험 영역이다. 그래서 LP-02는 구조 고정이고, `_diarization_audio`가 lease를 받으면 sweep하는 것은 SP-02·S-01이 본다 |
| A-13 | (r2, P07-R1-02) sweep은 임시 이름 폴더를 지움 | 대상은 임시 이름 **디렉터리**뿐이다(파일 등은 UNKNOWN으로 남김). 항목별 `OSError`·`ValidationError`를 잡아 `SweepResult.failed`(이름, 오류 클래스)로 남기고 다음 sweep에 맡긴다. `begin`은 목록 자체의 실패도 기록만 하고 계속한다(그 뒤 1단계가 스스로 다시 확인). 행 S-07·S-08, 변이 MG-20(항목별 `OSError` 잡기 제거)·MG-21(디렉터리 확인 제거) | 임시 이름 파일 하나나 잠긴 고아 하나가 그 세션의 lease 생산을 모두 실패시켰다(p8 probe). 계약 §2.3의 "정리 실패는 다음 sweep 대상"과 분류의 UNKNOWN을 맞춘다. S-08의 잠금은 seam이 아니라 실제로 열린 파일 핸들이다(Windows는 열린 파일 삭제를 거부) |
| A-14 | (r2, P07-R1-03) K 행 자식 | 자식 env의 `PYTHONPATH`를 `tests/..` 기준 `src`로 정하고 `PYTHONNOUSERSITE=1`을 둔다. 자식이 READY 줄에 `recoryn.__file__`·`derived.__file__`을 싣고, 부모가 둘 다 그 `src` 아래인지 단언한다 | 정확 tree 사본에서 PYTHONPATH를 물려받지 못하면 편집 설치된 다른 tree를 import했다(p8 재현) |
| A-15 | (r2, P07-R1-04) 봉인 §5 "P·K·S·D 행은 chunk bytes와 `library.chunks` 불변" | S-01~06과 S-07·08은 둘 다 단언한다. D-02·D-05는 의도 기록 전의 chunk 목록을 잡아 두고, 의도 뒤에는 그 경로의 **bytes**만 비교한다 | 삭제 의도가 생기면 `library.chunks`가 그 세션 읽기를 거부한다(설계상). D-04a·D-04b는 각각 트리 삭제·chunk 0이라 해당하지 않는다(p8 §3 동의) |
| A-16 | (FU, p8 R2 O-1) A-13의 항목별 처리 | `sweep`의 항목 점검(`is_dir`, `_is_link`, `_is_active`)과 제거를 한 항목별 `try`로 묶었다. 점검의 `OSError`·`ValidationError`도 그 항목 이름으로 `failed`에 남고 다음 항목으로 넘어간다. 행 S-09(링크 점검)·S-09b(디렉터리 점검, FU r2), 변이 MG-22(세 점검을 모두 `try` 밖으로 되돌림)와 검토 변이 PB-F1(`is_dir`만 밖으로). `_is_active`는 메모리 집합만 읽어 I/O 예외가 없으므로 행을 두지 않는다(pB 확인) | r2에서는 점검 오류가 sweep 밖으로 나가 `begin`이 목록 실패 `("", 클래스)`로 기록했다. 그 sweep의 나머지 고아도 정리되지 않았다(p8 probe (c): 3개 모두 남음). Python 3.13 `Path.is_dir()`는 EACCES를 올린다 |
| A-17 | (FU, p8 R2 O-2) MG-20 제목 "sweep lets a removal OSError fail the production" | `mutants/index.json`의 제목을 "a removal OSError aborts the rest of the sweep (recorded as a listing failure)"로 고쳤다. 주입(항목별 `except`를 `ValidationError`로 좁힘)은 그대로다. FU 뒤 MG-20은 S-08과 S-09에서 죽는다 | r2부터 `begin`이 sweep 실패를 받으므로 생산은 실패하지 않는다. 실제 효과는 두 가지다: 실패가 목록 수준 `("", 클래스)`로 뭉개지고, 남은 고아의 정리가 멈춘다. S-09도 FU 뒤에는 점검 오류가 같은 `except`로 가므로 이 변이를 잡는다 |
| A-18 | (FU, p8 R2 O-3) 보조 행 X-11은 변이 대상 밖(A-9) | X-11을 "sweep 실패가 새 생산을 실패시키지 않음"의 지정 행으로 정했다(§2). 변이 MG-23(`begin`의 sweep 실패 처리를 `ValidationError`로 좁혀 `OSError`가 생산을 실패시킴. X-11의 `PermissionError`에서는 p8 RV-BEGIN-NOCATCH(처리 제거)와 같은 효과다)을 더했다 | 이 성질은 `begin`의 처리가 맡고, 항목별 처리가 있는 S-08은 이 변이를 잡지 못한다(p8 재현). X-11이 유일하게 잡는 행이다 |

## 4. 결과(작성자 게이트)

r1·r2의 가벼운 실행 기준은 main `44fa342`이고, r2 HEAVY 단계 3과 그 앞 확인은 main `4837b90`이다. 실행은 `git archive` + 후보 overlay이고, 모든 파일의 blob id를 확인했다. TEMP는 C:다. 도구는 r1 `build/gs-p07/impl/tools/run.py`, r2 `build/gs-p07/impl/r2/tools/run.py`(산출 경로만 다름)다. FU는 `build/gs-p07-fu/tools/run.py`이고 BASE는 `2237acb`다(overlay는 `derived.py`와 신규 2시험).

**FU r2(root r159, 판정 r7). 모두 2분 이하의 가벼운 실행이다(`build/gs-p07-fu/r2/runs/`, BASE `2237acb`).**

| 실행 | 결과 |
| --- | --- |
| `s09b-base`(BASE + 시험만) | S-09b FAIL: `failed`가 `(("", "PermissionError"),)`로 기록된다 |
| `s09b-cand`(S-09·S-09b·X-11) | 3 passed |
| `mod2-lf` / `mod2-crlf` | 89 passed / 89 passed |
| `mut-PB-F1`(검토 변이, `is_dir`만 `try` 밖) | 1 failed / 88 passed: S-09b. FU r1에서는 88 node가 모두 통과했다(PB-FU-01) |
| `mut-MG-22`, `mut-MG-20`, `mut-MG-21` | MG-22 → S-09·S-09b, MG-20 → S-08·S-09·S-09b, MG-21 → S-07·S-09b |
| `lint-ruff`, `lint-fmt`(unit 시험) | 통과 |

- `derived.py`는 FU r1과 bytes가 같다. 시험 파일 하나와 이 문서만 바뀌었다.

**FU(root r151, 판정 r6). 모두 2분 이하의 가벼운 실행이다(자원 규칙 L34·L35).**

| 실행(`build/gs-p07-fu/runs/`) | 결과 |
| --- | --- |
| `base2-lf`(BASE `2237acb` + 시험만) | 1 failed / 87 passed. 실패는 S-09뿐이다: `failed`가 `(("", "PermissionError"),)`로 기록된다(r2 동작) |
| `mod2-lf` / `mod2-crlf` | 88 passed / 88 passed |
| `related10-lf` / `related10-crlf` | 683 passed / 683 passed(r2의 관련 10모듈과 같은 목록, X-11·S-09 포함) |
| `lint-ruff`, `lint-fmt`, `lint-mypy` | 통과(mypy `src/recoryn scripts packaging` 102 source files) |
| sweep 관련 변이 8(`mut-MG-*`, 신규 2모듈) | 8/8 죽음, 지정 행 모두 FAIL. MG-2 → L-03·S-03·S-08, MG-3 → L-04~06·S-03, MG-4 → S-02·S-06, MG-15 → r2 행 + S-09, MG-20 → S-08·S-09, MG-21 → S-07, MG-22 → S-09, MG-23 → X-11 |

- 다른 변이 13개(MG-1, MG-5~14, MG-16·17)는 FU가 바꾸지 않은 코드를 겨눈다. 이번에는 다시 돌리지 않았다. 바뀐 sweep 루프 패턴은 MG-4·15·21에만 있어 그 셋을 갱신했다. MG-18·19는 FU가 바꾸지 않은 `ai.py`·`ui/ai_bridge.py` 대상이다.

**r2(root r133, 판정 r5).**

| 실행(`build/gs-p07/impl/r2/runs/`) | 결과 |
| --- | --- |
| `base-lf-2`(BASE + 시험만) | 82 failed / 5 passed. PASS는 D-03, C-01~04 그대로다. 새 행: S-07·S-08은 모듈 없음, LP-01은 고아가 남음(`assert not True`), LP-02는 호출처에 `lease` 없음 |
| `cand-lf-2` / `cand-crlf-2` | 87 passed / 87 passed(봉인 45행 51 node, r2 4행 4 node, 보조 X 32 node) |
| `cand-cov-derived-2` | `derived.py` statements 428, miss 0, branch 140, 부분 1(`_release`의 빈 root) |
| `lint-ruff-2`, `lint-fmt-2`, `lint-mypy` | CI 범위 통과(mypy 102 source files) |
| 변이 21(`heavy.json`, 04:52~04:58 KST) | 21/21 죽음, 지정 행 모두 FAIL. r2 변이: MG-18 → LP-01·LP-02, MG-19 → LP-02, MG-20 → S-08, MG-21 → S-07. 이 실행은 X-11을 더하기 전 단위 파일이고, X-11은 변이 대상이 아닌 보조 행이다 |
| 관련 10모듈 LF / CRLF(`related10-lf`·`-crlf`) | 681 passed / 681 passed. `test_media`, `test_ai_independent`, `test_diarization_independent`, `test_desktop_independent`, integration `test_packet_split`, unit `test_diarization`, `test_pending_deletions`, `test_selection_version_cas`, 신규 2(X-11 전) |
| `b4837-lf`(BASE `4837b90`, 신규 2모듈 LF) | 87 passed |
| HEAVY 단계 3(root r141, BASE `4837b90`): 전체 suite CRLF + CI core coverage 인자 + `scripts/check_coverage.py` | **32301 passed**, 실패 0(43분 32초, 2026-12-23T21:17:27Z~22:02:48Z). coverage 전체 line 94.25% / branch 88.25%(기준 85·80). 묶음 예산 7개 모두 PASS: storage 95.78% / 91.15%, domain 99.18% / 97.89%, capture 99.73% / 98.29%, jobs 98.95% / 94.92%, security 97.43% / 93.00%, content 98.31% / 99.02%. `derived.py`는 statements 428 / miss 0, branch 139 / 140 |

**r1(아래는 r1 기록 그대로).**

| 실행 | 결과 |
| --- | --- |
| BASE(시험만 overlay) LF | 77 failed / 5 passed. PASS는 D-03, C-01~04로 봉인 예상(FAIL 40 / PASS 5)과 같다. 실패 사유(r1 측정): 새 모듈 import 실패 37 node, 실제 동작 차이 8행(P-02 clip 잔여, P-06 speaker 잔여, K-01·02 자식에서 모듈 없음, D-01·SP-02 `lease` 인자 없음, D-04b 트리를 만들고 예외 없음, SP-01 표지 없음). 보조 행 31 node는 모두 FAIL |
| 후보 LF / CRLF | 82 passed / 82 passed(봉인 45행 51 node, 보조 31 node) |
| `derived.py` coverage(신규 2모듈만) | statements 415, miss 0, branch 138, 부분 1(`_release`의 빈 root, 99%) |
| ruff check·format, mypy(`src/recoryn scripts packaging`) | 통과(102 source files) |
| HEAVY 단계 1: 변이 17(root r128) | 17/17 죽음. 봉인 §6의 지정 행이 모두 FAIL이다(A-11 반영 뒤 재실행). 행별 결과는 표 아래 |
| HEAVY 단계 2: 관련 22모듈 후보 LF / CRLF | 2781 passed / 2781 passed(9분 45초 / 8분 30초). 이 실행은 A-11 전 단위 파일이다. A-11 뒤 신규 2모듈은 따로 LF·CRLF 82 passed |
| HEAVY 단계 3: 전체 suite CRLF + coverage 예산 | [root 승인 대기, 대기열 2번] |

**변이(손 표 = 봉인 §6과 r2, 관측 = r1 FAIL 행. r2 재실행에서 봉인 17개의 FAIL 행은 r1과 같거나 r2 행이 더해졌다: MG-1·MG-2·MG-15에 S-08, MG-15에 LP-01·X-08. FU 재실행에서는 MG-15·MG-20에 S-09가 더해졌다).**

| 변이 | 지정 행 | 관측 FAIL 행 |
| --- | --- | --- |
| MG-1 | P-01~06 | P-01~06, D-02, D-04a, L-01, L-02, M-06, S-01, S-03, S-05, X-03~06 |
| MG-2 | S-03 | S-03, L-03 |
| MG-3 | S-03, L-04~06 | S-03, L-04~06 |
| MG-4 | S-02 | S-02, S-06 |
| MG-5 | D-02 | D-02 |
| MG-6 | M-04, L-07 | M-04, L-07 |
| MG-7 | K-01·02, L-02 | K-01·02, L-02, D-02, L-01, M-06, P-04, P-05, R-01, S-01, S-02, S-05, X-04 |
| MG-8 | P(정리 실패 주입) | P-04, L-02 |
| MG-9 | S-05, D-05 | S-05, D-05 |
| MG-10 | D-04a | D-04a |
| MG-11 | R-01 | R-01 |
| MG-12 | S-02 | S-02 |
| MG-13 | S-06 | S-06 |
| MG-14 | G-01, R-01 | G-01, R-01 |
| MG-15 | L-08·09, K-01 | L-08·09, K-01, D-05, M-04, S-01, S-04 |
| MG-16 | D-04b | D-04b |
| MG-17 | D-04b | D-04b |
| MG-18(r2) | LP-01, LP-02 | LP-01, LP-02 |
| MG-19(r2) | LP-02 | LP-02 |
| MG-20(r2) | S-08 | S-08 |
| MG-21(r2) | S-07 | S-07 |
| MG-22(FU) | S-09 | S-09 |
| MG-23(FU) | X-11 | X-11 |
| PB-F1(FU r2, pB 검토 변이) | S-09b | S-09b |

- r1 관련 22모듈: 봉인 §7 회귀 12, 세션 삭제 6(`test_pending_deletion_restart`, `test_cli_pending_deletions`, `test_pending_deletion_case_space`, `test_deletion_history_races`, `test_deletion_history_authority`, `test_pending_deletion_ui`), `test_g13b_diarization_digest`, unit `test_packet_split`, 신규 2.

## 5. 남은 위험·미검증

- 전원 장애 뒤 rename·표지의 내구성은 주장하지 않는다(디렉터리 fsync 없음).
- Windows 폴더 rename 잠금의 빈도는 재지 않았다. 재시도 3회가 충분하다는 근거도 없다.
- lease의 진위는 모듈이 확인하지 않는다(A-2). 두 호출처의 전달은 LP-01(행동)·LP-02(구조)로 고정했다(A-12). 화자 분리 task 전체 경로는 UI 시험(`test_live_ui`)이 돌리지만 lease를 단언하지는 않는다.
- sweep이 남긴 항목(`SweepResult.failed`)은 메모리 결과로만 남는다. 지속되는 실패(예: 안에 링크가 있는 임시 폴더, 속성 읽기가 거부되는 고아)는 매 lease 생산마다 다시 시도되고 다시 남는다. FU 뒤로는 그런 항목 하나가 다른 항목의 정리를 막지 않는다. 사용자 고지는 없다.
- Job lease 동작에 기대는 행(D-01·02·03·05, K, P-04 뒤쪽, SP-02)은 U2가 먼저 공개되면 U2 tree에서 다시 돌린다(판정 r4).
- G-P14 협의(경계·callback 실패 처리)가 정해지면 G-01을 다시 쓴다.
