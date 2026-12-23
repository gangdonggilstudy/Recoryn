# U2P-R-11 초안 근거 — 결합 상태의 page·list literal

작성: rcy-claude-pa(w5:pA)가 띄운 하위 에이전트 B, 2026-12-23. **초안이다.** 후보에 넣을지는 pA가 직접 확인해 정한다. 이 문서의 "확인"은 아래 실행으로 본 것이고, "추정"은 코드만 읽고 판단한 것이다.

## 1. 출발점과 patch

- **출발점(고정):** `fix-r16/candidate` 19개 파일이다. FIX-R17 착수 때 `fix-r17/candidate`와 bytes가 같았다(이 하위 에이전트가 착수 직후 19개 hash를 대조했다).
  - 작업 중 pA가 `fix-r17/candidate`의 `_library_db.py`와 `test_library_db_lanes.py`를 고치고 있었다(U2P-R-12).
  - 그래서 확인 tree는 고정 출발점으로 만들었다: `git archive 4d7b297` + 고정 19개 + 초안 patch.
  - live 후보에 대한 `git apply --check` 결과는 `../report.md` §5에 적었다.
- **patch**
  - `r11-product.patch`: `src/recoryn/storage/library.py`만 바꾼다(base LF `f4eb9a66…` → `3cdee32e…`).
  - `r11-tests.patch`: `tests/unit/test_library_db_lanes.py`만 바꾼다(base LF `7bd3096a…`). L21 부분 경로 목록에 1줄을 더하고, 함수 1개와 helper를 더한다.
  - 각 patch의 hash는 같은 이름의 `.patch.json`에 있다.

## 2. 원인(코드, R16 후보 줄 번호)

- **일반 page**(`sessions_page`, fence 없음)는 `_check_version()`을 먼저 하고(2444), 그다음 `_require_history()`를 한다(2445). journal 이름은 보지 않는다.
- **page proof**(`_query_only_read`, kind="page")의 순서는 이렇다.
  1. root 안에서 `_require_history()`를 부른다. 오류는 `history_error`에 담아 미룬다(R16, 1941–1946).
  2. root 밖에서 journal을 나열한다. `.tmp-` 이름이면 `ValidationError("Incomplete deletion intent")`, 나열·stat이 실패하면 `OSError`다.
  3. 이 오류는 `except (OSError, ValueError)`에서 **즉시** `DELETION_HISTORY_UNAVAILABLE`이 된다(1955–1966).
  4. 그 뒤에야 R loan에서 version을 검사한다(1972–1975).
- 그래서 `.tmp-` 이름이나 journal 디렉터리 부재가 `user_version=2`와 겹치면 결과가 갈린다. 일반 page는 schema literal을 내고, proof는 HISTORY_UNAVAILABLE을 낸다.

## 3. 초안 방안

R16이 `_require_history`에 한 방식을 journal 이름·존재 확인에도 그대로 적용한다. 변경은 kind="page"에만 한다.

- 예외가 나면 `journal_error = ValidationError(_HISTORY_UNAVAILABLE)`에 담는다. `present`는 빈 집합으로 시작한다.
- loan 안에서 version 검사 → `history_error` → `journal_error` 순서로 던진다(초안 줄 1978–1985).
- 비page(get_session/chunks)는 바꾸지 않는다. 지금처럼 즉시 HISTORY_UNAVAILABLE을 내고 `_query_only_unavailable`로 간다.
  - 근거: 일반 경로 `_live` → `_writer_intent`는 version 오류도 "Cannot verify writer deletion intent" → HISTORY_UNAVAILABLE로 바꾼다. 그래서 비page에서는 순서가 literal을 바꾸지 않는다(확인: 아래 행의 get/chunks 24+행 일치).
  - 모든 kind로 넓히면 비page에서 R loan을 하나 더 연다. 거부 경로의 동작도 바뀐다. 이득이 없으므로 택하지 않았다.

### 약화가 없다는 논증

- **fail-closed.** 미룬 오류는 loan 안에서 version 검사 바로 뒤에 던진다. 그 사이에 결과를 만드는 일은 없다. version 검사가 실패하면 schema literal로 거부되고, 성공하면 `history_error`나 `journal_error`로 거부된다.
  - 바뀌는 것은 "어느 거부 literal이 먼저 나오느냐"뿐이다. 값이 반환될 수 있는 경로는 늘지 않는다.
  - R loan open이 `DATABASE_VERSION_INVALID`/`DATABASE_REPLACED`로 실패하는 경우도 있다. 이때는 이전처럼 page 분기의 `_raise_sql_failure`로 간다. 일반 page에서도 `_check_version`의 lane 오류가 먼저 나는 것과 같은 순서다.
- **stamp.** page proof는 fence를 지우지 않는다. 바꾼 코드는 fence에 손대지 않는다. 확인: 52행 모두 `after == stamp > 0`.
- **부작용.** `_require_history`의 `_observe_history_stamp`/invalidate는 R16과 같은 시점(root 안)에 그대로 일어난다. 초안은 이 부분을 바꾸지 않는다.
  - 남는 차이(관찰, 초안 범위 밖): uv2 상태에서 일반 page는 `_require_history`에 닿지 않는다. 그래서 같은 stamp 관측의 무효화가 일어나지 않는다. proof는 R16과 같이 이미 `_require_history`를 불렀다. 행마다 새 Library 쌍을 쓰므로 이 차이는 이 시험의 literal에 나타나지 않는다. 같은 Library에서 이어지는 다음 조회에 영향을 주는지는 검증하지 않았다(추정: journal stamp가 바뀐 상태라 양쪽 모두 HISTORY_UNAVAILABLE).
- **미룬 오류가 여전히 load-bearing인지.** 변이 M-R11b(미룬 raise 삭제)는 아래 race 행이 잡는다(KILLED).

## 4. 시험 행(경우의 수)

**입력 분할.**
- J(조회 시점 journal 디렉터리): none, tmp(`.tmp-` 이름 존재), touch(만들고 지움 → stamp만 바뀜), gone(디렉터리 제거 → OSError 분기)
- D(committed DB): none, corrupt(`deleted_sessions`에 상태 손상 행. 트리거가 old를 숨기고 pending을 남긴다), uv2(`PRAGMA user_version=2`), corrupt_uv2
- R(공개 조회): get_session("old"), chunks("old"), sessions_page(), list_sessions()

**분모.**
- J×D = 4×4 = 16이다. R16이 이미 다룬 단일 상태 4칸(none×{none, corrupt, uv2}, tmp×none)을 뺀다. pB r7 D / r8 E probe와 R16 R09 분할이 이 4칸을 덮는다. 그래서 **12 상태**가 남는다.
- 12 상태 × 4 조회 = **48행**이다.
- 이 48행 안에 pB가 지정한 5 상태(tmp_corrupt, tmp_uv2, corrupt_uv2, touch, touch_corrupt)가 모두 있다. 나머지 7 상태(tmp_corrupt_uv2, touch_uv2, touch_corrupt_uv2, gone, gone_corrupt, gone_uv2, gone_corrupt_uv2)는 격자를 채우는 상태다.
  - 특히 gone_*은 같은 블록의 OSError 분기를 판별한다(M-R11a).
- **fail-closed 4행:** race_tmp × D{none, uv2} × {page, list}.
  - 주입: proof가 root 밖에서 하는 journal 나열(`_list_journal`, 호출자가 `_query_only_read`일 때만)에 `.tmp-` 이름을 더한다. root 안의 `_require_history`가 통과한 뒤 동시 게시가 생기는 경우를 흉내 낸 것이다.
  - 일반 page는 이름을 보지 않는다. 그래서 race_tmp(D=none)의 oracle은 손 literal뿐이다. plain 값은 증거로만 남긴다.
  - race_tmp_uv2는 plain 차등과 손 literal을 둘 다 쓴다.
- **합계 52행.** ID는 `R17-R11-<state>-<read>`이다(예: `R17-R11-tmp_uv2-sessions_page`). 시험이 유일성과 개수를 단언한다(`len == len(set) == 52`).
- pytest node는 새로 만들지 않았다. R16 방식대로 `test_library_db_lane[G04-HU2-L21]` 안의 부분 경로 `_r17_r11_combined_states`로 넣었다. 증거는 `L21-R17-r11-combined-states.json`이다.
  - 신규 node로 분리할지는 pA가 정한다(신규 89 분모 규칙).

**oracle(구현과 독립).**
1. 같은 상태의 fence 없는 plain Library와의 공개 결과 동치(예외 타입+args, 또는 값). 행마다 새 Library 쌍을 쓴다.
2. 손 literal(`_r17_hand`). 일반 경로의 프로그램 순서에서 손으로 적었다.
   - page/list: D에 uv2가 있으면 "Unsupported library schema", 없으면 HISTORY_UNAVAILABLE.
   - get/chunks: touch×none만 손 값(CREATED/0, `[]`)이고, 나머지는 HISTORY_UNAVAILABLE.
3. fenced 쪽 stamp 불변.
4. 상태 복원: 세 표(deleted/visible/pending) snapshot이 주입 전과 같다.

행은 모두 기록한 뒤 한 번에 단언한다. 그래서 실패 출력과 증거 JSON에 불일치 행이 전부 남는다.

## 5. 확인 실행(모두 새 tree, 한 번에 pytest 1개, 전경)

| 실행 | 구성 | 결과 |
|---|---|---|
| `g-r16prod-l21-lf` / `-crlf` | R16 제품 + 새 행, L21 | **FAIL**(LF·CRLF 같음). 불일치 10행: tmp_uv2·tmp_corrupt_uv2·gone_uv2·gone_corrupt_uv2·race_tmp_uv2 × {page, list}. 나머지 42행은 일치 |
| `g-draft-l21-lf` / `-crlf` | 초안 제품 + 새 행, L21 | **PASS**, 52/52(LF 25.4 s, CRLF 25.6 s) |
| `xprobe-r8-draft-lf` / `-crlf` | 초안 제품 + pB `test_review_r8.py`(57 node, 바이트 그대로) | **57/57 PASS**(R16에서 pB는 55/57) |
| `static2-draft-lf` | ruff check, ruff format --check(두 파일), mypy src/recoryn | 모두 통과 |
| `mut3-M-R11a-driver-lf` | OSError 분기를 즉시 거부로 되돌림 | **KILLED**: gone_uv2·gone_corrupt_uv2 × {page, list} 4행 |
| `mut3-M-R11b-driver-lf` | 미룬 `raise journal_error` 삭제 | **KILLED**: race_tmp × {page, list} 2행 |

- driver(`tools/test_r17_r11_driver.py`)는 부분 경로 하나만 부르는 개발용 node다. patch에 들어가지 않는다.
- 판정 증거는 L21 실행이다.
- `dev-*`, `mut-*`(48행 시절), `mut2-*` 실행도 보존했다.
  - `dev-r16prod-driver-lf`와 `dev-draft-driver-lf`는 runner 결함(전역 autocrlf로 patch 파일이 CRLF로 기록) 때문에 EOL이 섞여 있다. 각 폴더의 `NOTE-mixed-eol.txt`에 적었다. 판정에 쓰지 않는다.
  - `dev2-r16prod-driver-lf`는 `_r16t_shown`이 Session 목록을 그리지 못해 AttributeError로 끝났다(pB §5와 같은 진단성 문제). 그래서 `_r17_outcome`을 더했다.

## 6. 남은 위험·한계

- 변이는 2개뿐이다. 다른 변이(모든 kind로 넓히기, `journal_error`를 `history_error`보다 먼저 던지기)는 literal이 같아 등가로 추정하고, 돌리지 않았다.
- race 주입은 monkeypatch로 `_list_journal`의 반환에 이름을 더한다. 실제 동시 게시의 파일 시스템 순서를 재현한 것이 아니다.
- 같은 Library에서 조회를 이어 할 때의 부작용(§3 관찰)은 다루지 않았다.
- 대상 세션이 missing·db_row_only·public_deleted인 경우와 J의 결합은 다루지 않았다. page/list는 대상과 무관하다. get/chunks는 J 오류가 먼저 나므로 같은 literal로 추정한다.
- 실 3.11, 원격 CI, coverage, 전체 suite는 하지 않았다.
