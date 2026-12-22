**DRAFT_READY — GS-P01-CONTRACT-DRAFT / 계약·경우의 수 초안 완료(권고안 기준 신규 407행·재사용 1행·필수 변이 24). root 결정 22건(GD-01~GD-22)이 필요하고, 제품·시험 코드 변경은 0, 자기 최종 승인은 0이다.**

작성 rcy-claude-p9(w5:p9, D06 Claude 세션). 계획(`s3-bundle-plan.md`)을 쓴 이전 w5:p8 Codex 세션, 재감사를 쓴 rcy-claude-p8과는 다른 세션이다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외). 다음 게이트는 비작성자 검토와 root 결정이다. 기준은 HEAD `cf1e561`이고 작업 트리의 src·tests는 HEAD와 차이가 0이다.

## 산출

| 파일 | raw SHA256 | 내용 |
| --- | --- | --- |
| `contract-draft.md` | `2cf88689a077529185d681efcdac999817945059af7471864c52e9d916b5c665` | 범위, 공통 불변식 I1~I8, 항목별 현재 사실과 계약(C-G·C-O·C-R), 수정 파일·push 단위·선행, root 결정 GD-01~22, 범위 밖 관찰 OBS-1~7 |
| `cases-draft.md` | `9db1d73adb93c1b127dae8d6ffce89aab2fce6cd4230722ce586142eaf95cc5a` | case-space 형식. 가족 10개의 입력 분할·경계·제외·분모·유일 ID·독립 oracle, 상태열·경쟁 순서, 기존 시험 대응, 변이 계획 |
| `work/calc/case_ids.py` → `case-ids.json` | `4b676712…` → `3f3a8853…` | 유일 case ID 407개 열거, 선언 분모 assert, 중복 0, 대안 규모 |
| `work/calc/enum_g02b.py` | `b326186f…` | G02B 사건열 분모의 독립 재계산(L=2/3/4: 21/109/566) |
| `collect-ui.txt` | `16a6e8a4…` | 관련 UI 7모듈의 collect-only 결과(957 node) |
| `research/g02b.md`·`warning.md`·`readmodel.md` | `e709bdc6…`·`f53ba8b3…`·`83c093c3…` | 하위 에이전트 정적 조사(아래 "하위 에이전트") |
| `factcheck.md` | `06bb364a…` | 하위 에이전트 사실 대조 원문(반영 전 초안 대상) |
| `work/factcheck-fixes.json` | `d99bfcf5…` | 사실 대조 지적 반영 17건의 정확 1회 치환 기록 |
| `work/src`·`work/tests`·`work/pyproject.toml` | — | `git archive cf1e561` 사본(11 MB, collect-only에만 사용, 캐시 0) |

## 요약

- **범위:** 6개 항목 G02B-01, G05R-07, R2-O1, R2-O2, G01BR-12 잔여, G01BR-16(b)(c).
- **새 관찰 ④(G02B-01):** 범위 콤보를 SESSION에서 LIBRARY로 바꾼 직후, A의 SESSION grant만 있는데도 status가 "동의 활성"이고 scope_info에 만료가 보인다. 재감사 probe 기록에 이미 있던 값이며, probe가 응답 뒤 값만 단언해 놓쳤다. 이를 계약 범위에 넣기를 권한다(GD-04).
- **두 push 단위로 나누기를 권한다(GD-21).**
  - GS-P01a: `privacy.py`. main.py 직렬과 독립이다.
  - GS-P01b: `main.py`. 순서는 PRIV-QTIMER-S3 → GS-P01b → G-P16b → P10이다.
- **R2-O1(GD-08~12):** 새 결과 영역을 두고, alert가 없을 때는 warning에도 쓴다. 기존 시험 3곳을 유지한다. 삭제 실패는 worker 안에서 닫힌 code로 바꾸고 `refresh_sessions()`로 재조회한다. `tasks.py`는 바꾸지 않는다.
- **R2-O2(GD-13~19):** 세대 검증 비동기 읽기를 쓴다. GS-P11b 재사용 전제(`gs11-deletion-history-scale-cases.md:380`)에 맞춘 것이다.
  - `_update_controls`는 예외를 내지 않는다. 조회가 실패하면 `capture_progress()`로 정지를 허용한다.
  - `_tick`은 읽기 실패를 격리한다.
  - `content.load` 내부와 `ai_bridge` 내부 재시도는 G-P12c 경계로 남긴다.
- **분모(권고안):**
  - G02B 238(L=2)
  - G05R-07 신규 3 + 재사용 1
  - R2-O1 33(축소)
  - G01BR-16(c) 11
  - R2-O2 110(T1 94 + T2 16)
  - G01BR-12 12
  - 합계 신규 407이다. 대안은 G02B L=3 872(합계 942), R2-O1 전체 64, R2-O2 동기안 108이다.

## 직접 확인한 것

하위 에이전트의 결론은 아래를 원문에서 직접 확인한 뒤 반영했다.

- **privacy.py**
  - status 쓰기 지점과 `select_session`(`:1026-1039`), `selection_pending`(`:1041-1050`), `_retry_scope_views`(`:1052-1054`), `_render_scope`의 pending 문구(`:1076`), `_show_scope`(`:1510-1512`)
  - view 응답 처리(`:1523-1545`)와 `_status_errors` 쓰기·제거 위치(`:1176`, `:1555`, `:1584`, `:1682`, `:1734`)
  - 콤보 연결(`:911-914`), `_changed`(`:1172-1180`), `invalidate_kind`(`:1178`) → `revoke_pending`(`:350`)
- **④의 probe 기록:** `build/gs-p01-reaudit/evidence/probe-probe-head.json`의 `g02b01_library_{stt,summary}.immediate`, probe 원문의 fixture(`_grant_a`는 A의 SESSION grant만 줌)
- **main.py**
  - `operation()`(`:454-484`), `_update_controls`(`:486-492`)와 호출처 7곳
  - 선택 slot(`:743-795`), `_delete_result`(`:1027-1060`)와 NOT_FOUND 문구(`:71`)
  - `_announce`(`:1187-1191`), `_tick`(`:1411-1454`), `_alert`(`:1456-1458`), 직접 `warning.setText` 위치
- **app/desktop.py:** `_health`가 `start()`(`:124-126`)에서만 비워지고 `observations()`(`:357-359`)는 비우지 않음, `capture_progress`(`:81`)와 `main.py:1383` 사용
- **ui/tasks.py:** SAFE_CODES에 삭제 이력 code가 0건, `ui/ai_bridge.py:384-398`의 StateConflict만 매핑
- **ui/content.py:** `:305-316`의 `session_id` 선대입, `ai_bridge.py:1388-1390`의 `_last_snapshot` 선대입
- **app/status.py:** `capture_status`의 우선순위(`:28-38`)
- **기존 시험과 문서**
  - `tests/ui/test_desktop_ui.py:67-68`의 실패 문구 단언
  - `build/priv-qtimer-s3/prototype-main.diff`의 hunk 범위(`@@ -466,12`, `@@ -1479,12`)
  - `docs/testing/gs11-deletion-history-scale-cases.md:149`·`:380`
- **분모:** G02B 사건열 분모를 독립 스크립트로 다시 계산해 조사 값과 같음을 확인했다. 가족별 ID 407개의 유일성과 선언 분모 일치를 스크립트로 확인했다.
- **수집:** UI 7모듈 collect-only 957 node.

## 하위 에이전트(D07)

| 하위 작업 | 산출 | 반영 방식 |
| --- | --- | --- |
| G02B-01 정적 조사 | `research/g02b.md` | 결론 ①~④·전이표·분모 제안을 위 "직접 확인"으로 검증한 뒤 반영. ⑤⑥⑦은 미재현이라 범위 밖 관찰 |
| 경고 슬롯 정적 조사(R2-O1·G05R-07·G01BR-16) | `research/warning.md` | alert 재주장, 재조회 0, SAFE_CODES, PRIV-QTIMER 관계를 확인 후 반영 |
| 선택·tick 읽기 정적 조사(R2-O2·G01BR-12) | `research/readmodel.md` | 읽기 지점 R1~R10, busy 고착 추론, `capture_progress`, captured 식을 확인 후 반영. 일부 행(예: `recording.py:248-254`)은 [조사]로 표시 |
| 두 초안 사실 대조 | `factcheck.md` | MISMATCH 1 / NOT_FOUND 1 / OVERSTATED 6. 모두 원문으로 확인한 뒤 17개 치환으로 반영(`work/factcheck-fixes.json`) |

- **동시 실행 수:** 조사 3개는 메모리 공지 전에 동시에 돌았다(그때 D07 범위). 공지(동시 2개 이하) 뒤에는 1개만 돌렸다.
- **하위 에이전트의 실행:** 모두 시험·probe·변이를 실행하지 않았고, 각자 지정 파일 하나만 썼다.
- **반영 뒤 재대조 없음:** 사실 대조 반영 뒤의 최종 초안은 하위 에이전트가 다시 대조하지 않았다.
- **독립 검토가 아님:** 이 대조는 같은 세션의 작업이라 비작성자 검토가 아니다.

## 실행과 자원

- **실행한 것:** collect-only 1회(1 프로세스, 7.31초)와 분모 산술 스크립트뿐이다. 제품 시험·probe·변이는 0이고 무거운 작업도 0이다. 임시 폴더는 비어 있고 사본에 캐시가 없다.
- **HEAVY 요청(구현 단계용, 지금은 아님):** 구현이 끝나면 다음 두 가지가 필요하다. 정확 tree QA와 변이 묶음은 root가 시작하는 무거운 작업이다.
  - 신규 시험 모듈 실행(G02B 238행 등)
  - 필수 변이 24개의 묶음 실행

## root에게 확인할 사항

계약 §5의 22건 가운데 먼저 정해야 할 것은 다음과 같다.

1. **GD-21 단위 분할:** GS-P01a·GS-P01b로 나눌지.
2. **GD-04 ④ 포함:** 범위 콤보 전환 직후의 잘못된 표시를 G02B-01 범위에 넣을지.
3. **GD-13 read model 위치:** main.py 안에 둘지, 새 app 모듈로 둘지. 새 모듈이 GS-P11b 재사용에 유리하지만 계획의 파일 목록 밖이다.
4. **GD-19 busy 고착:** OBS-1(S2 후보)을 구현 작성자가 수정 전에 먼저 재현하도록 할지.
5. **PRIV-QTIMER-S3 선행:** 배정표 118행의 PRIV-QTIMER-S3는 아직 미배정이다. GS-P01b가 그 뒤에 와야 한다.

## 미검증·한계

- 계약의 사실은 정적 읽기와 재감사 probe 기록에 근거한다.
- OBS-1·OBS-3·OBS-6, G02B ⑤⑥⑦은 재현하지 않았다.
- ⑤⑥⑦을 확인하는 행은 분모에 없다.
- 응답 전 창의 실제 길이, 시험 실행 시간, 메모리 사용량은 측정하지 않았다.
- 분모는 권고안 기준이라 root 결정이 바뀌면 다시 계산해야 한다(스크립트를 고쳐 다시 실행).

## 규칙 준수

- **쓰기:** `build/gs-p01-contract/` 안에서만 했다.
- **Git:** 읽기(`git show`, `git archive`, `git diff --stat`, `grep`)만 했다. add·commit·push·merge·reset·clean·stash·checkout은 0이고, `git status`는 배정 시작 때와 같다(미추적 보류 4건).
- **건드리지 않은 것:** 공유 src/tests/docs, 배정표, 후보 원본, 다른 build 폴더, Claude 자동 메모리, herdr, 다른 pane.
- **외부 호출:** 실음성·모델·유료/외부 네트워크 호출은 0이다.
