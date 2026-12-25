# GS-P11b 세션 목록 page 읽기(GUI thread 밖)와 CLI page 흐름 검토

이 문서는 비작성자 검토 네 개를 바이트 그대로 싣는다(네 원문 모두 LF). 둘은 검토자 rcy-claude-p9가 자기 검토 폴더에 직접 쓴 파일이다. r1 후보의 검토(`build/gs-p11b/review-p9-r1/report.md`)와 r3 재확인(`build/gs-p11b/review-p9-r2/report.md`)이다. 나머지 둘은 root가 띄운 하위 검토자(p9 대리)의 반환 본문을 root가 저장한 사본이다. r4 재확인(`build/gs-p11b/review-root-r4/report.md`)과 같은 검토자의 r5 재확인(`build/gs-p11b/review-root-r5/report.md`)이다. 하네스가 하위 검토자의 .md 쓰기를 막아 root가 반환 본문을 저장했고, 두 원문 각각의 셋째 줄 'root 저장 메모'가 이를 밝힌다. 그 머리는 고치지 않았다. 판정·지적·수치는 반환 본문 그대로이고, 일부 서술은 요지만 옮겼다(범위는 각 메모가 적는다). 이 단위의 작성자는 rcy-claude-pb(pB)다. p9와 하위 검토자는 이 단위의 작성자가 아니다. 실린 bytes는 판정 r2·r4·r5·r6이 입력으로 적은 sha(`ce584339fc720461`, `0a1b2993838eacd4`, `6c9a95d797bf329e`, `a1ef81bea9c40a00`)와 같다. 원문이 가리키는 `build/…` 경로와 그 안의 상대 경로(`r5/…`, `runs/…`, `tools/…`)는 작업 기록이며 저장소에 없다. 모든 세션이 Claude라서 교차 모델 검토 대신 같은 모델의 비작성자 검토를 쓴다(D06). 어느 검토도 최종 승인이 아니다.

목표(계약 `docs/testing/gs11-deletion-history-scale-cases.md` §4.1·§4.2, 봉인 §21): 공개 부모에서 `MainWindow._render_sessions`는 GUI thread에서 `Library.list_sessions()`로 모든 세션을 읽고 목록의 모든 행을 다시 만들었다. 기본 `recoryn list`도 전체 배열을 메모리에 만든 뒤 썼다. 둘 다 catalog 크기 S에 비례한다.

고침: 신규 `src/recoryn/app/library_view.py`(240줄)는 Qt 없는 page 상태기 `SessionPageView`다. 한 page는 11a의 keyset `sessions_page`로 읽는 128행 이하다. 실행 중 1 + 대기 최신 1로 합치고, 결과는 그 요청의 세대가 지금 최신일 때만 적용한다. cursor가 없거나 낡으면 첫 page부터 걷고 세 번째 stale이면 `STALE_SESSION_VERSION`으로 실패한다. 읽기 실패와 삭제 이력 권위 없음에서는 보이던 행을 두고 '미확인'으로 표시한다. `src/recoryn/ui/main.py`는 page 읽기를 기존 직렬 inventory pool의 `Task`로 돌리고, GUI thread는 메모리의 128행 이하만 그린다(GUI thread 목록 호출 0). 상태 줄과 이전/다음 버튼을 더했고, 절전 알림·이력 권위 교체·닫기에서 진행 중 읽기를 버린다. 기존 시험 회귀에서 찾은 제품 보완 둘(AD-7): refresh는 메모리 행을 다시 그리지 않아 방금 지운 선택을 다시 읽지 않고, page에 catalog 행으로 있는 id는 낡은 inventory의 DIRECTORY_ONLY보다 우선한다. `src/recoryn/cli.py`의 기본 `list`는 `_stream_list`로 page를 하나씩 읽어, 성공 때 이전과 같은 bytes를 쓰며 메모리는 page 상한이다. `list --page-size N`(1..128)은 한 실행 안에서 page마다 JSON 한 줄을 쓰고 오류 code는 닫힌 넷이다. `storage/library.py`는 바꾸지 않는다.

제품 변경은 부모 대비 `src/recoryn/cli.py` +115/−5, `src/recoryn/ui/main.py` +146/−18, `src/recoryn/app/library_view.py` 신규 240줄이다. AST로 `cli.py`는 top-level 함수 8개(`_arguments`, `_page_error_code`, `_page_size`, `_paged`, `_parser`, `_stream_list`, `_stream_pages`, `main`)만 바뀌었고, `ui/main.py`는 import 하나, 모듈 상수 6개(상태 문구 `PAGE_*`), `MainWindow` 메서드 16개(새 것 7개)만 바뀌었다. 더한 줄과 `library_view.py`에 네트워크·subprocess·파일 쓰기·로그·SQL 문·`time.sleep`·환경 변수 읽기가 없다. `cli.py`에 더한 `print` 셋은 `_stream_list`의 목록 출력이다(이 생성기 확인).

계약 재고정: pB는 봉인 전에 계약의 줄 참조 84개를 main `42e23f41`에 대응했다(`build/gs-p11b/repin/repin.md` `7ae8f516`, `refs.json` `70a9037d`, `repin/tools/repin.py` `95c4aa95`). 같은 줄 글이 다른 줄로 옮김 53, 같은 줄 2, 줄 글이 바뀌고 함수는 남음 23, 기준 tree가 저장소에 없음 5, 기준에서도 범위 밖 1이고, 사라진 함수는 0이다. 11b가 기대는 사실(GUI 동기 목록 `ui/main.py:842`, inventory pool `:216`·`:239`·`:263`, `defer_history=True` `:1828`, CLI `list` `cli.py:421`, `sessions_page` `storage/library.py:2467`)은 그 tree에서 그대로이거나 11a가 이미 닫았다. GS-P01은 세션 목록 read model을 만들지 않았으므로, 기존 inventory pool·`Task`·세대 패턴을 다시 쓴다. 이 생성기는 이 단위의 15경로가 `42e23f41`·`1872e6c6`·`204a880f`·부모 `5bf2dd2b`에서 blob이 같음을 확인했다. 그 사이 DEF-G15-R1이 `src/recoryn/storage/library.py`를 바꿔 `sessions_page`가 `:2467`에서 `:2475`로 옮겼으나, `sessions_page`·`list_sessions`·`authority_view`·`_require_history`의 AST는 `42e23f41`과 같다. 재고정의 줄 번호는 `42e23f41` 기준 기록이다.

봉인과 사례 문서: pB가 코드 편집 전에 `build/gs-p11b/case-space.md`(`33608e43`, 2026-12-25T06:39:00Z, `seal.txt`)를 봉인했다. 공개 사례 문서는 부모 문서(번호 절의 마지막이 §20) + 빈 줄 + 봉인본(§21.1~21.7, bytes 그대로) + r5 결과 절 §21.8~21.10(`r5/doc_section21_results.md` `c8f95a3f`)이고, 부모 대비 +246/−0줄 순수 덧붙임이다. 봉인 뒤 차이는 추록 `r5/case-space-addenda.md`(`04fa4a84`, AD-1~17)와 결과 절에 있다. 이 생성기는 r1~r5 모든 판의 사례 문서가 같은 부모 문서 + 빈 줄 + 봉인본 + 그 판의 결과 절임을 확인했다.

판정 경과: r1 보고(SCOPE_NEEDED, `4f9bd8ba`) 뒤 판정 r1(`76db7e65`)이 기존 시험 5파일의 최소 수정(`scope-request/proposed.diff` `cebf0d66`)을 승인하고 60초 게이트 넘침을 기록된 예외로 받았다. r2 보고(`a0056353`, 승인 5파일을 넣은 11파일)와 p9 검토 r1(CHANGES_REQUESTED S3 3, r1 보고와 진행 중이던 r2 후보 bytes를 봄) 뒤 판정 r2(`a6e600a5`)가 S3-1(상태 문구를 손 literal로), S3-2(S3A-R23-03 공통 꼬리 복원), S3-3(기본 `list`도 page로 흘려 쓰기)을 정했다. r3 보고(SCOPE_NEEDED, `85a773c9`) 뒤 판정 r3(`93416ca8`)이 AD-10을 받고 AD-14를 승인했다. p9 재확인(CHANGES_REQUESTED S3 1, 판정 r3의 문서 이행 누락) 뒤 판정 r4(`b37124ee`)가 그 이행을 같은 단위에 넣고 GS-P03b·c 사례 문서로 범위를 넓혔다. r4(`3f12dff4`)를 본 root 하위 재확인(CHANGES_REQUESTED S3 2) 뒤 판정 r5(`0de710ad`)가 여러 줄 실패 출력 셋의 문서화와 X-CLI-016의 터미널 폭 독립을 정했다. r5(`8abea21c`)와 같은 검토자의 재확인(ACCEPTABLE S3 0) 뒤 판정 r6(`89486930`)이 단위를 받고, 공개를 사슬 머리 `5bf2dd2b` 위 commit 하나로 정했다.

AD-10·AD-14·AD-15·AD-16:

- AD-10(판정 r2 S3-3, 판정 r3 수락, 판정 r5 보강 AD-17): 기본 `list`는 첫 page를 읽기 전에는 아무것도 쓰지 않는다. 성공과 첫 page 실패의 출력은 이전과 bytes가 같다. 첫 page 뒤 실패는 닫히지 않은 행 줄(유효 JSON 아님) + 닫힌 오류 줄(종료 1), 첫 page 뒤 Ctrl+C는 닫히지 않은 행 줄 + INTERRUPTED 줄(종료 130), 완전한 목록 뒤 `Library.close` 실패는 닫힌 목록 줄 + 오류 줄(종료 1)이다. 이전과 같은 bytes를 내려면 모든 행을 끝까지 쥐어야 해(메모리 O(S) 또는 디스크 spool) 계약 §4.1과 맞지 않으므로 받았다. 규칙은 '종료 코드가 0이 아니면 stdout은 불완전하다'이다. X-CLI-014·015·017·018이 각 출력을, root 하위 재확인의 탐침 P0~P5가 코드와 문서의 일치를 확인했다.
- AD-14(판정 r3 승인, `r3/scope-request/proposed.diff` `dd96efb2`): 기본 `list`가 `Library.list_sessions`를 부르지 않게 되어, 그 메서드에 오류를 주입하던 기존 CLI 오류 시험 6 node가 `[]`·종료 0이 됐다. 두 파일의 `"LIST"` 행 주입 지점을 `sessions_page`로 옮겼다(각 1줄). 첫 page에서 실패하므로 기대 출력(닫힌 오류 한 줄)은 그대로다.
- AD-15(판정 r3 기록, r5 R-1 정정): `recoryn list --help`의 description에 'stdout is incomplete whenever the exit code is non-zero.'를, `recoryn --help`의 `list` 줄에 같은 뜻의 짧은 문장 '(stdout is incomplete on a non-zero exit code)'를 넣었다. X-CLI-016이 description 문장을 `COLUMNS=1000`에서 고정한다(r4판 행은 터미널 폭 116~120 등에서 argparse의 하이픈 줄바꿈으로 거짓 실패했다).
- AD-16(판정 r4, r5에서 AD-17로 보강): 판정 r3의 문서 이행을 같은 단위에 넣었다. gs11 §21.10, 그리고 범위를 넓힌 `docs/testing/gs-p03b-cli-output-cases.md`(+15/−2: C-B2 예외, r5의 C-B3 예외, 상태 bullet, §2 표 뒤 지금 줄 번호, LIST 주입 지점 `cli.py:159`)와 `docs/testing/gs-p03c-cli-catch-all-cases.md`(+17/−2: C-C1 예외, §4 주입 표의 LIST → `sessions_page`, 상태 bullet, §2 표 뒤 지금 줄 번호)다. 옛 표는 그 기준 commit의 기록으로 둔다. 이 생성기는 공개 `cli.py` 159행이 `_stream_list`의 첫 `sessions_page` 호출임을 확인했다.

기존 시험 7파일의 승인된 수정(부모 대비 줄 수, 수정 전 실패 node는 BASE에서 모두 통과했다):

| 파일 | 부모 대비 | 수정 전 실패 | 이유 | 수정 | 근거 |
|---|---|---|---|---|---|
| `tests/ui/test_gsp01b_safe_reads_ui.py` | +24/−7 | T1-R8 3(X1·X6·X7) | GUI thread `list_sessions` 실패 → LIST_FAILED·0행이라는 옛 동작을 단언했다. 계약 §4.2·M16·M17이 바꾸는 동작이다 | 같은 오류를 worker의 `sessions_page`에 주입하고 page 상태 문구(손 literal)·행 유지·GUI thread 목록 호출 0을 단언한다 | 판정 r1, r2 S3-1 |
| `tests/ui/test_ui_s3a_ui.py` | +17/−7 | S3A-R23-03 | 같은 원인이다. 목록 실패로 선택이 사라진다고 단언했다 | 실패 뒤 행 `["o", "s"]`·선택 `s` 유지와 실패 문구(손 literal)를 단언하고, 원래 공통 꼬리의 `rig.said.unreadable(announced) == []`를 남긴다 | 판정 r1, r2 S3-1·S3-2 |
| `tests/ui/test_live_ui.py` | +2/−0 | `ui` fixture를 쓰는 6 | `refresh_sessions()` 바로 뒤 `setCurrentRow(0)`을 불러 동기 목록을 가정했다 | fixture에서 page가 올 때까지 기다리는 `spin` 한 줄(대기만) | 판정 r1 |
| `tests/integration/test_desktop_independent.py` | +16/−0 | b21 3 | 같은 가정이 두 곳에 있었다 | 10초 상한 대기 도우미 `page_loaded`(끝에 행 수 > 0 단언)를 두 곳에서 부른다 | 판정 r1 |
| `tests/ui/test_cost_cap_ui.py` | +9/−0 | `[clock]` 1 | privacy 비용 보기를 `processEvents()` 한 번 뒤 읽었다. GUI가 목록을 동기로 읽던 지연에 기대던 경합이다 | 문구가 '비용 정보 확인 중'이 아닐 때까지 5초 상한으로 기다린다(뒤 단언 그대로) | 판정 r1 |
| `tests/e2e/test_gsp03b_cli_output.py` | +1/−1 | `CE-LIST-*` 5 | 기본 `list` 오류를 `Library.list_sessions`에 주입했는데 이제 CLI가 그것을 부르지 않는다 | `"LIST"` 주입 지점을 `sessions_page`로(1줄). 기대 출력은 그대로다 | 판정 r3 AD-14 |
| `tests/e2e/test_gsp03c_cli_catch_all.py` | +1/−1 | `CE-LIST-TYPE` 1 | 같다 | 같다(1줄) | 판정 r3 AD-14 |

p9 검토 r1 §1.3과 재확인 §1.4의 판독으로는 약해진 단언이 없다. 기대가 바뀐 두 행(T1-R8, S3A-R23-03)은 계약 §4.2가 바꾼 동작에 맞춘 것이고 GUI thread 목록 호출 0을 더한다. 나머지 셋은 상한 있는 대기만 더하고, e2e 둘은 주입 지점만 옮긴다. r1에서 찾은 약화(S3A 공통 꼬리, S3-2)는 r3에서 되살렸다. 이 생성기는 부모 blob 위에 `cebf0d66`과 `dd96efb2`을 엄격히 적용해 제안 사본과 같음을 보았고, `r3/r2-to-r3.diff`(`2af3fe10`)·`r4/r3-to-r4.diff`(`408e1bde`)·`r5/r4-to-r5.diff`(`96d9600c`)를 차례로 적용하면 r5 후보의 시험·`cli.py`·GS-P03b·c 문서가 나오고 각 판에서 diff 밖 파일은 bytes가 같음을 확인했다. `test_live_ui.py`·`test_desktop_independent.py`·`test_cost_cap_ui.py`의 r5 bytes는 승인 diff 결과 그대로다.

실행(작성자 pB, 이 PC, 한 번에 pytest 하나): r1은 `git archive 42e23f41` + 6파일에서 새 2모듈 LF·CRLF 100/100(102.75·101.64초), 사슬 tree `dd16430c` 593 passed, 계약 변이 M15~M19 5/5 KILLED였다. r3는 검토 변이 RV-1a~f(상태 문구 여섯) 6/6과 RV-3~6(기본 `list`) 4/4를 죽였다. r4는 `1872e6c6` + 15파일에서 영향 56모듈 7,138 passed, 사슬 머리 `f04acb9d` + 15파일 665 passed였다. r5는 `204a880f` + 15파일에서 새 2모듈 + 수정 시험 7모듈 LF·CRLF 400/400, X-CLI 22행 `COLUMNS=120`·`60` 통과, ruff check·format 285파일, mypy 104파일 통과였다. 검토자 실행: p9 r1은 새 2모듈 LF·CRLF 100/100과 승인 5파일 226/226, 제품 문구를 바꾼 RV-1에서 67/67 통과(S3-1의 근거)를 보았다. p9 r2는 `1872e6c6` + r3 11파일 7모듈 LF·CRLF 335/335, 승인 2파일 62/62, RV-1a 16 failed, 자기 변이 RV-7 3 failed를 보았다. root 하위 r4는 172 passed, 탐침 P0~P5, `COLUMNS=120`의 X-CLI-016 1 failed(S3-2의 근거)를, r5는 174 passed, X-CLI-016~018 `COLUMNS` 120·80·43 각 3 passed, 탐침 PROBE_OK를 보았다. 이 생성기는 변이 15개의 편집 앵커가 공개 bytes(M15·M19는 부모의 `src/recoryn/storage/library.py`)에서 각각 정확히 한 번 맞음을 확인했다. 변이를 다시 돌리지는 않았다.

- 부모 대조: 부모 `5bf2dd2b`는 main `204a880f`(DEF-G15-R3 -r2) 위 사슬 CI-TIMING-06-FIX -r2 `f04acb9d` → DEF-G15-R1 `39a50dee` → TEST-QT-LIFETIME-02 `1822c692` → GC-P03 `0014f646` → DEF-DESKTOP-RETRY-SPIN `5bf2dd2b`의 맨 위다. 그 사이에 merge는 없다. `git diff --name-only 204a880f 5bf2dd2b`의 22경로와 이 단위 16경로(검토 문서 포함)의 겹침은 0이고, 그 범위의 commit 가운데 이 경로를 바꾼 것도 없다. 기존 12경로의 부모 blob은 `204a880f`(그리고 실행 기준 `42e23f41`·`1872e6c6`)의 blob과 같고, 새 3파일과 이 검토 문서는 부모에 없다. 그래서 15파일은 3-way 병합 없이 r5 후보 bytes 그대로 놓인다(`r5/sha256.txt` `dd6afbdc`와 같음).
- 부모 대비 줄 수(`git diff --no-index --numstat`, LF로 나눈 difflib 셈과 같음): `docs/testing/gs-p03b-cli-output-cases.md` +15/−2, `docs/testing/gs-p03c-cli-catch-all-cases.md` +17/−2, `docs/testing/gs11-deletion-history-scale-cases.md` +246/−0, `src/recoryn/app/library_view.py` +240/−0, `src/recoryn/cli.py` +115/−5, `src/recoryn/ui/main.py` +146/−18, `tests/e2e/test_gsp03b_cli_output.py` +1/−1, `tests/e2e/test_gsp03c_cli_catch_all.py` +1/−1, `tests/integration/test_desktop_independent.py` +16/−0, `tests/integration/test_session_page_scale.py` +947/−0, `tests/ui/test_cost_cap_ui.py` +9/−0, `tests/ui/test_deletion_history_scale_ui.py` +546/−0, `tests/ui/test_gsp01b_safe_reads_ui.py` +24/−7, `tests/ui/test_live_ui.py` +2/−0, `tests/ui/test_ui_s3a_ui.py` +17/−7. 이 검토 문서는 새 파일이다. 공개 경로는 이 16개다.
- 실행 tree와 부모: 작성자와 검토자의 실행은 모두 `42e23f41`(r1~r3)·`1872e6c6`(r4)·`204a880f`(r5) 또는 사슬 tree `dd16430c`·`f04acb9d` 위였다. `204a880f`와 부모 사이에 `src`와 conftest의 4경로가 다르다(경로 뒤는 그 경로를 바꾼 단위: `src/recoryn/app/desktop.py` DEF-DESKTOP-RETRY-SPIN, `src/recoryn/app/recording.py` DEF-G15-R1, `src/recoryn/storage/library.py` DEF-G15-R1, `tests/conftest.py` TEST-QT-LIFETIME-02). 그 밖에 GC-P03가 CI 설정을 바꿨다. 그래서 이 정확 tree(부모 + 15파일)의 실행은 없고, 첫 실행은 이 commit의 CI다. r5 실행의 gs11 문서는 r4판(`1c9a1b95`)이었다. 두 판은 결과 절만 다르고, 그 문서를 읽는 시험은 없다(시험·제품은 docstring·주석에서 이름만 적는다).
- 60초 게이트(판정 r1 gate_60s, AD-8): 새 2모듈이 계약 §8.2의 단위 60초 게이트를 넘는다. r1 LF·CRLF 102.75·101.64초, r5 LF·CRLF 109.5·111.3초(junit 시간 합)다. 대부분은 H = 10000 이력의 실제 열기 검증 한 번인 GS11-H-026(r5 LF 54.6초)이고, 다음은 S = 3000 준비가 드는 X-PAGE-001(약 10초)이다. 행을 줄이지 않고 기록된 예외로 받았다.
- CI 시간: GC-P03(`0014f646`)가 core job 한도를 120분에서 150분으로 늘렸다. 그 기록에서 pytest 단계는 3.11에서 53~113분, 3.13에서 60~77분이었다. 이 단위가 더하는 시간은 이 PC에서 새 2모듈 약 111초와, 수정 시험이 page나 비용 보기를 기다리는 상한 있는 대기다(r5의 9모듈 실행 전체가 LF 176.9초·CRLF 189.5초). 기록된 최악 113분에 2분 남짓을 더해도 150분 안이지만, CI runner에서 이 모듈들의 시간은 재지 않았다. 이 commit의 CI `--durations=50` 기록에서 본다(AD-8). GC-P03가 정한 core job 분리(G-P09a a-3 전)가 오면 이 모듈들의 배치도 그때 본다.
- 검토자와 작성자: 작성자는 pB다. p9와 root 하위 검토자는 이 단위의 작성자가 아니다. 모두 같은 모델의 비작성자 검토(D06)이고, 어느 검토도 최종 승인이 아니다.
- 미검증: 실장비 성능(HDD, 백신, S가 10,000 이상일 때의 GUI 체감)은 재지 않았다. I 행 p95(첫 page 1.86~2.58 ms)와 H 행 page walk(5.5~9.3 ms)는 이 PC 수치다. Python 3.11은 로컬에서 돌리지 않았다. 원격 CI가 증명이며, 이 commit의 CI(3.11·3.13)가 이 정확 tree의 첫 실행이다. r5 bytes 위의 영향 56모듈 전체 재실행(r4 bytes에서 7,138 passed, r5는 통합 시험 모듈 하나와 문서만 바뀜)과 공개 bytes 위의 변이 재실행도 하지 않았다. Windows 실장비 검증은 하지 않았다.
- 후속: 실행을 넘는 CLI cursor는 지원하지 않는다(AD-1). 11a의 cursor가 그 Library 열기의 이력 instance를 결속해 다음 실행에서는 늘 `STALE_SESSION_VERSION`이고, cursor 형식을 바꾸는 것은 `storage/library.py`라 이 단위 밖이다. G-P09b·GS-P10·G-P14가 뒤에 `ui/main.py`·`cli.py`를 바꾼다(판정 r1·r6).
- CI-TIMING-07: 뒤의 CI-TIMING-07은 `tests/integration/test_desktop_independent.py`를 이 단위와 3-way 병합한다. 바꾸는 줄이 다르다(판정 r6). 이 단위는 그 파일에 `import time`과 대기 도우미 `page_loaded`, b21 두 행의 호출을 더한다(+16/−0).
- 비작성자 검토 r1(rcy-claude-p9, root 배정 r277, CHANGES_REQUESTED S3 3, 검토자가 쓴 파일): `build/gs-p11b/review-p9-r1/report.md` SHA256 `ce584339fc720461ba61a23fdad2dacd5ea4c86eaee734086ee76f2ed5c6bb1f`.
- r3 비작성자 재확인(rcy-claude-p9, root 배정 r290, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일): `build/gs-p11b/review-p9-r2/report.md` SHA256 `0a1b2993838eacd4ff7779fae4b8c6911dfc3efaf20ce0a4dfbfb6bd6b8f1c9d`.
- r4 비작성자 재확인(root 하위 검토자, p9 대리, CHANGES_REQUESTED S3 2, root가 저장한 사본): `build/gs-p11b/review-root-r4/report.md` SHA256 `6c9a95d797bf329e453393b753879d7e9ca6506174e46d6ba6e9d86f3bbc10f6`.
- r5 비작성자 재확인(r4와 같은 root 하위 검토자, ACCEPTABLE S3 0, root가 저장한 사본): `build/gs-p11b/review-root-r5/report.md` SHA256 `a1ef81bea9c40a0092eff1a971f4a750dcbe7807dd91985c96fa38fdd25da269`.
- 판정, 작성자 기록, 봉인, 재고정, 승인 diff, 판 사이 diff, 변이 정의, 검토자 도구: `build/gs-p11b/decisions-r1.json` `76db7e65cb99bcd284d13e7da237e7e9e57d4bcaeca736ed6ff96d925ae647e6`, `build/gs-p11b/decisions-r2.json` `a6e600a574dded294da72a374fbcb76813b60f3de74d8de9d2525960ce693142`, `build/gs-p11b/decisions-r3.json` `93416ca8e7a0e2d47a2f9d6e7aa89f8d4c72be291daf914edd8c85d11153fc71`, `build/gs-p11b/decisions-r4.json` `b37124ee826b765965930ef6b7e907319e1da93bfc8f82f6e0aef84656982311`, `build/gs-p11b/decisions-r5.json` `0de710ad52f5b9b4d7649c9c8f7e1e1aab45f72517371a579ff70c149ba0f9a5`, `build/gs-p11b/decisions-r6.json` `894869303f41e2083cbe01cb220dd33c787c2a1660a14198274dcd28dfd4779f`, `build/gs-p11b/report.md` `4f9bd8ba8e081e005b83bea8bc446c5fce8b8ddf18cc15bfa3c58ebe06386062`, `build/gs-p11b/r2/report.md` `a00563531d7b77c43a67aa5452f06a45f69806e05495e17b2e388d4269d1e70b`, `build/gs-p11b/r3/report.md` `85a773c9711dd886ac4ca233d19176f154ae43c6e4f43e97065ec4ab45ed0edb`, `build/gs-p11b/r4/report.md` `3f12dff4cc4d529a6b762ce6bd95adc067eb63bc2bc63d32fa0532210b228a87`, `build/gs-p11b/r5/report.md` `8abea21c9c09edb565a09da79bebd392cf12f13632806fa6e1b3a445d6e4bcd7`, `build/gs-p11b/case-space.md` `33608e433afc33623f163434ba1817640dcae45f47bf4097731645349eb7c420`, `build/gs-p11b/seal.txt` `c42447c87175795cd9b618a65cee6f8f30da90205f61aa83e7215615090f70b9`, `build/gs-p11b/repin/repin.md` `7ae8f5167a9400a65ef866cf0ad11287f3c66dc2622880c607d0616a683bfbe5`, `build/gs-p11b/repin/refs.json` `70a9037d7a13c34e0511bbca8e7f1edf4578b9dd5ffc069663ac61ffefc9a183`, `build/gs-p11b/repin/tools/repin.py` `95c4aa953a8dc136226852c136e4da0aa138ed3ca0de01c234d8ef02df144d30`, `build/gs-p11b/case-space-addenda.md` `1239a6937f87917f43126f840ab893c00bee9ebfa8e932e614ca50799c8d3142`, `build/gs-p11b/r5/case-space-addenda.md` `04fa4a8410ed866e40ff7adfcbaecff4303c5fa6c14a09b290d0568cac506574`, `build/gs-p11b/r5/doc_section21_results.md` `c8f95a3f9b1cc6e3bbdbf79da7a9766fd138cc4157124f7c7d2c5b38b0cf6199`, `build/gs-p11b/scope-request/proposed.diff` `cebf0d66e6d65effa0e4daea6f40d995b3e577f73a43a9247898b8337196fd36`, `build/gs-p11b/scope-request/tools/make_proposed.py` `ba05c0eaae62fa21c7dbd42bcd432f3dd0ef111da65772ef4c0ed73ee5adf7fd`, `build/gs-p11b/r3/scope-request/proposed.diff` `dd96efb256ef05c293af67f18090de7ae6c47e1de3b754c2c11f2f2b5e7fc38e`, `build/gs-p11b/r3/scope-request/tools/make_proposed.py` `d6af1736fee92345f2b410315a847a78f937ae1ea3ab53427ed724c00f7bd385`, `build/gs-p11b/r3/r2-to-r3.diff` `2af3fe10f75b7ba362e02e6764d5c660408935dfa719ff4b4894cdee06fb83e5`, `build/gs-p11b/r4/r3-to-r4.diff` `408e1bdea330c01d2ed4479fd11d6f3ece454b1c568f399c38115e5676056170`, `build/gs-p11b/r5/r4-to-r5.diff` `96d9600c192e7ee2eafa50a06ffdd07601d514fbce59a522daf14b5127f4daf6`, `build/gs-p11b/sha256.txt` `17d88302d44ee51bafd4c0e73949508cd5c0cad9a615d9b31372bd81201fde15`, `build/gs-p11b/r2/sha256.txt` `1a88bac306506ffded117ab3fb21201cf3e6f263dd551acc85729a0fb09e5455`, `build/gs-p11b/r3/sha256.txt` `bd72baba683284c6b66b87fbfd64bd939bec11bc917b412de4c863a364cfb53b`, `build/gs-p11b/r4/sha256.txt` `56b1a888eddf059e7d36cfa88d0c455f45e50344b040d72089f0ffa41e68b5db`, `build/gs-p11b/r5/sha256.txt` `dd6afbdc30ad58d8d84c81fb53629e7cd285ec82a05e0d9f4466106c5f4b6576`, `build/gs-p11b/mutants/M15.json` `a1ef993e62ec26044128ba06960ecc3b49b4afc192f556e9cd73d0ac9029e490`, `build/gs-p11b/mutants/M16.json` `f7d3e8c395c27aaaa25075a90d420caf5099b04f5080868843c31b3ddcecacf8`, `build/gs-p11b/mutants/M17.json` `a336656265addec40daf138dd1177eb812648b33cc0d22a3d11f6ab1214fdd02`, `build/gs-p11b/mutants/M18.json` `0702af9a91b8e81669d4778e516829ca1f050b14213f62f86911277e943009be`, `build/gs-p11b/mutants/M19.json` `5f21a83121b0bdd41e46266e6a34468e1ccce8a48bd6afe19c41162897e7be9a`, `build/gs-p11b/r3/mutants/RV-1a.json` `dda8130b3295d582102f002a42a9735dafbb2cd9660f3713f4a63b29a250c783`, `build/gs-p11b/r3/mutants/RV-1b.json` `c8cee98fd0d8b57e1c801c42f3cf85389540e087209bbc7e76bc925497cf99e0`, `build/gs-p11b/r3/mutants/RV-1c.json` `456db24623dba0defc24dd7dd63465401478090737ddc86fc3838cd03589afef`, `build/gs-p11b/r3/mutants/RV-1d.json` `c89490b78c5014e23f51bc4359538cb25e16e9b6a92202720714dba3b2bb03a3`, `build/gs-p11b/r3/mutants/RV-1e.json` `72529746a581033426ac3518a7101d64cab7f897f25f47e8a5b5deaab5a64271`, `build/gs-p11b/r3/mutants/RV-1f.json` `7b5216add54c166982c39ad447b9013bc2f22d695be43773fcca06901cbd1eba`, `build/gs-p11b/r3/mutants/RV-3.json` `f44e3f3157c8c9fd9b7a8c1f62926c6dd2ba64c218806160bee0ee7cda403464`, `build/gs-p11b/r3/mutants/RV-4.json` `6018fe9141f5041d2629944113155a854d5b23a6a0b53b1ced7db21f199504f1`, `build/gs-p11b/r3/mutants/RV-5.json` `ee79ba6b03892f008c8783a65301dfc590a07a06c9b61b1450f238d01a0ee24d`, `build/gs-p11b/r3/mutants/RV-6.json` `65146149de77aa204b27ae3545810ca22349bbfb448b55b6341c2a6f3edb9aa2`, `build/gs-p11b/r5/tools/run.py` `9c404aba9c58671590b8945c04401e7befda6621d5b7b199d2be1169802a9593`, `build/gs-p11b/r5/tools/patch_r5_docs.py` `c847e71479b06264582c375cd91425243831f2706891a38ef4dd0c9d6a4df376`, `build/gs-p11b/r5/static.txt` `410ac5e9eb1a1f294c35ee5a4db05ebec44405176458711e01edbbef63605ed6`, `build/gs-p11b/review-p9-r1/tools/run.py` `53a23ef55bd135e4b4e5ebd087bbae6a63411b17e71a77098675b7a97943158c`, `build/gs-p11b/review-p9-r2/tools/run.py` `6a62aa17880eac035982aa6552b473332e94646714818d8910c08349a714c307`, `build/gs-p11b/review-p9-r2/edits/RV-7.json` `5a5fb6c7bbcfef5e41c4b7db95ecdcde56921226085c227a206a681b817bd20e`, `build/gs-p11b/review-root-r4/tools/run.py` `32acf805760682f4df6a0809232ac8b2a49db5736c1deb0cdcd28786ce528cc7`, `build/gs-p11b/review-root-r4/tools/probe.py` `5889c2de497d69ec313517e91771ab171f39cee5eb98ec4facc98e4cd393c6ef`, `build/gs-p11b/review-root-r4/tools/ast_compare.py` `ee082fe5e3d77d042f25b6722dc09111045a4803297a3d2ebbda3fc3ed0f72d0`, `build/gs-p11b/review-root-r5/tools/run.py` `7588905af979e536fc97c63b44d42209f2fe729422227657f6dc96a69838e56f`, `build/gs-p11b/review-root-r5/tools/probe.py` `5889c2de497d69ec313517e91771ab171f39cee5eb98ec4facc98e4cd393c6ef`, `build/gs-p11b/review-root-r5/tools/ast_compare.py` `4de36430715b03b6edb24acc9f156b54e8e56e96f06e47539017d92984cf931f`.
- 공개 파일(이 commit, LF SHA256, 원본 `build/gs-p11b/r5/candidate/`):
  - docs/testing/gs-p03b-cli-output-cases.md `ba66e4629247436ab0d625a061cf0a93cf08ed2e25f377cc1ce1131ccf961073`
  - docs/testing/gs-p03c-cli-catch-all-cases.md `ae5d94cd3c212342f688e3432a3f5b97c46ab94997f581c0fc2d820abec84a51`
  - docs/testing/gs11-deletion-history-scale-cases.md `30ae1d321dd0d1a1ce3db23461bf79e0cf2f7458b8913d05a0a865178452639c`
  - src/recoryn/app/library_view.py `64c723f4222594c4abadc3428dfacfc0d54a4baa95c3767879e9a5c7e3f35db8`
  - src/recoryn/cli.py `c8064bc412bc9df4f5b189440e8d0b831e44dc216440eb69fe351e6953fb99e5`
  - src/recoryn/ui/main.py `5a939222b63a10feaa53cfd9406a3a5ea87aabfe724c3768dbf4eba52f925c40`
  - tests/e2e/test_gsp03b_cli_output.py `39a397a4721add715a678832f952e5e03064cbf8fdec4ab645e0b5695df0b450`
  - tests/e2e/test_gsp03c_cli_catch_all.py `90d7b957f96664f597f6c5a17e5a00966eec4d3344e42d09703d52bc4eae58a1`
  - tests/integration/test_desktop_independent.py `97c37f83b99b9f4881a412671233f03bf7cf9bb624b48b4cdf15c35eb441b697`
  - tests/integration/test_session_page_scale.py `2e7a51f9e674db12dbcb58b9d5f86bb9563e23c2a4ad465cd6768a24e4c8e2b6`
  - tests/ui/test_cost_cap_ui.py `0eb511641ad077efb37a6110d672a255eb143ae2ebd8182ad77a9e69f6e0a5e6`
  - tests/ui/test_deletion_history_scale_ui.py `412f3dfc398abb55540f29926d781501728f10777c8abe1d616ecf33928d4092`
  - tests/ui/test_gsp01b_safe_reads_ui.py `7cd6c18ad7037e50d63545f07ad110a55e2f52289230b68877c4a5cf9e6cc866`
  - tests/ui/test_live_ui.py `051d81554deb941cc4ba37dcc78be26e511d58ffe0a408791482b28382c7ab02`
  - tests/ui/test_ui_s3a_ui.py `af9e332c5643abe98533beddb2b007185a76193744816947cf3cab229e9fd2b9`

## 비작성자 검토 r1(rcy-claude-p9, root 배정 r277, CHANGES_REQUESTED S3 3, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3 — GS-P11b 비작성자 검토 r1(rcy-claude-p9, root 배정 r277). 작성은 rcy-claude-pb, 대상은 `report.md` `4f9bd8ba8e081e00`와 `build/gs-p11b/` 전체(+ 진행 중인 `r2/`의 후보 bytes). 검토자 판정이며 최종 승인이 아니다.
- **맞는 것:**
  - **GUI thread 목록 호출 0:** main의 유일한 호출(`main.py:842`)이 사라졌다. 새 UI 모듈의 spy와 M16이 고정한다.
  - **page 상태기:** 세대 합치기(실행 1 + 최신 1), 늦은 결과 버림, stale walk 3회, 실패 시 행 유지와 `confirmed=False`가 계약 §4.2와 봉인 §21.2대로다.
  - **녹음 경로:** 바뀌지 않았다(제품 변경은 `library_view.py`·`ui/main.py`·`cli.py`뿐, H 행이 거부 0·bytes 일치).
  - **AD-7 제품 수정 둘:** 타당하다.
  - **CLI `--page-size`:** 1..128, 닫힌 code, 다른 옵션과의 충돌 거절
  - **변이:** M15~M19 다섯이 계약 성질을 겨누는 자리에 있다.
  - **봉인:** 06:39:00Z로, 코드 편집(06:41:39Z~)보다 앞이다.
  - **repin:** 핵심 참조를 main에서 직접 맞췄다.
  - **60 s 예외:** 판정 gate_60s와 r2 AD-8에 기록돼 있다.
- **내 재실행(후보 6파일, 그리고 승인 5파일 덧씌움 = 진행 중 r2의 11파일 bytes):**
  - 새 2모듈 LF·CRLF 각 **100/100**
  - 5모듈 LF·CRLF 각 **226/226**
- **고칠 것 셋(S3):**
  - **S3-1:** 새 UI 시험과 고친 T1·S3A 행이 상태 문구 기대값을 **제품 상수에서 import**한다. 봉인 §21.4-5의 "손 literal `==`"와 다르다. 계약 §4.2 문구를 바꾸는 제품 변이(RV-1)가 67/67 통과한다.
  - **S3-2:** 고친 S3A-R23-03이 일찍 `return`해, 원래 공통 꼬리의 `rig.said.unreadable(announced) == []`를 건너뛴다. 계약 변경과 무관한 단언 약화다. 되살려도 6/6 통과다(RV-2).
  - **S3-3:** 기본 CLI `list`가 전체 `list_sessions()`(메모리 O(S))를 그대로 쓴다. 계약 §4.1은 "CLI의 전체 출력도 … 스트리밍 페이지로 처리"다. 봉인 §21.2가 "지금과 같다"로 정했지만, 계약과 다른 이 선택의 근거·결정이 AD에 없다.

# GS-P11b 비작성자 검토 r1(p9)

## 0. 입력

| 항목 | sha256 앞 16 | 확인 |
| --- | --- | --- |
| 보고 `report.md` | `4f9bd8ba8e081e00` | 배정값과 같음(SCOPE_NEEDED판) |
| 판정 `decisions-r1.json` | | scope 승인(`proposed.diff` `cebf0d66`), gate_60s 예외, 검토자 p9 |
| 봉인 `case-space.md` / `seal.txt` | `33608e43` / 06:39:00Z | 후보 파일 시각(06:41:39Z~07:29:59Z)보다 앞 |
| 추록 | `case-space-addenda.md` `1239a693`(AD-1~7), 진행 중 `r2/case-space-addenda.md`(AD-8·AD-9 더함) | 읽음 |
| 후보 6파일 | `sha256.txt`와 같음, CR 0 | `library_view.py` `64c723f4`, `ui/main.py` `5a939222`, `cli.py` `d6b304ea`, 새 시험 `324be983`·`b4038375`, 문서 `d3ec5f9d` |
| 범위 5파일 | `scope-request/proposed/` | `git archive 42e23f41` + `proposed.diff`(`cebf0d66`)를 `git -c core.autocrlf=false apply`로 적용한 결과와 5/5 bytes 같음 |
| 진행 중 r2 후보(11파일) | | r1 6파일과 제안 5파일에 bytes까지 같음(r2 문서는 아직 r1판 `d3ec5f9d`) |

## 1. 확인 항목

### 1.1 GUI thread 목록 호출 0과 page 상태기

- **호출:** main `ui/main.py`의 `list_sessions` 호출은 `_render_sessions`의 `:842` 하나였다.
  - 후보에서 사라졌고, `_render_sessions`는 `session_view.rows`(≤ 128)와 inventory dict만 쓴다.
  - 남은 `library.chunks(session_id)`는 한 세션 읽기다.
  - 새 UI 모듈의 `Gate`·`Rig` spy가 `sessions_page`·`list_sessions`의 GUI thread 호출을 모두 센다. M16이 D-001·D-031로 죽는다.
- **`SessionPageView`(판독):**
  - 요청마다 `generation += 1`이다. 진행 중이면 `_pending`이 최신 하나로 바뀐다.
  - 결과는 `request.generation == self.generation`이고 닫히지 않았을 때만 적용된다(M18). `invalidate()`·`close()`도 세대를 올린다.
  - 실패·권위 없음은 rows·index·cursor를 두고 `confirmed=False`다(M17). `execute`는 요청만 읽는다(worker 안전).
- **GUI:**
  - page `Task`는 기존 `_inventory_pool`에서 돈다. 결과는 queued 연결이고, 닫기 때 pool ACK 대기에 포함된다.
  - 절전 알림·이력 재검사·닫기에서 무효화한다.
  - 다음 버튼은 확인된(`confirmed`) 결과에서만 켜진다. DIRECTORY_ONLY 행은 첫 page에서만, 128 이하로 그린다.

### 1.2 녹음 경로

- 제품 변경은 세 파일뿐이고 `app/recording.py`·`desktop.py`·`storage/*`는 그대로다.
- page 읽기는 inventory pool(GUI와 녹음 thread 밖)에서 `sessions_page`(11a의 read lane)를 쓴다.
- pB의 H 행은 1·2 트랙 녹음 중 page walk에서 거부 0·PCM bytes 일치다. 내 재실행에서도 H 8행이 통과했다.

### 1.3 기존 시험 5파일(승인 diff)

| 파일 | 판단 |
| --- | --- |
| `test_live_ui.py`(6 node) | 대기만 더함 |
| `test_desktop_independent.py` b21 | 대기 도우미 `page_loaded`(10 s 상한, 끝에 `count > 0` 단언 하나 더함) |
| `test_cost_cap_ui.py` `[clock]` | 대기만(5 s, 뒤 단언 그대로) |
| `test_gsp01b_safe_reads_ui.py` T1 X1·X6·X7 | 기대 변경이 계약 §4.2와 맞다: 실패 문구 + "마지막 확인 결과(미확인)" 꼬리 + 행 수 유지 + GUI 목록 호출 0. 꼬리 literal(`PAGE_KEPT`)이 행이 있을 때만 붙어 "행 유지"가 공허하지 않다. 다만 문구는 제품 상수다(S3-1) |
| `test_ui_s3a_ui.py` S3A-R23-03 | 기대 변경(행 `["o","s"]`·선택 `s` 유지·실패 문구)은 §4.2와 맞다. 그러나 `return`으로 공통 꼬리의 알림 단언을 건너뛴다(S3-2) |

### 1.4 AD-7 제품 수정 둘

- **(1):** `refresh_sessions`가 메모리 행을 다시 그리지 않는다. 다시 그리면 방금 지운 선택을 다시 읽었다. 결과가 올 때까지 표시가 그대로라 "확인 중" 상태와도 맞다.
- **(2):** page에 catalog 행이 있는 id는 낡은 inventory의 DIRECTORY_ONLY보다 우선한다(그리기와 선택 상세 둘 다).
  - inventory 실패 경로(`_render_sessions([])`)도 catalog 행을 view에서 그대로 그린다. 그래서 inventory 실패가 목록을 비우지 않는다.
- 둘 다 GUI thread 조회 0·bounded를 바꾸지 않는다.

### 1.5 CLI

- `--page-size`: ASCII 숫자 1..128(앞의 0은 받음). `--unfinished`·`--delete-pending`과 함께면 argparse 오류다.
- `_stream_pages`: page마다 JSON 한 줄, 메모리는 한 page다. 오류 code는 닫힌 넷이고 exit 1이다(AD-1).
- 기본 `list`는 그대로다(S3-3).

### 1.6 60 s 예외

- 판정 gate_60s가 받았고, 진행 중 r2 추록 AD-8이 기록한다.
- 내 측정: 새 2모듈 98.2 s(LF)·100.8 s(CRLF)다. 가장 긴 행은 GS11-H-026(H = 10000) 50.7 s, 다음은 X-PAGE-001 준비 9.0 s다.
- 판정은 "case 문서 결과에 추록"을 요구했다. r2 문서(지금 r1판)에 들어가는지는 r2에서 본다.

### 1.7 oracle 독립성

- **독립인 것:**
  - 기대 행 집합: 시험이 만든 id에서 손으로 계산한다(X-PAGE-CURSOR의 `changed_catalog` 등).
  - H 행: H끼리 exact 비교(H 무관 성질)
  - I 행: SQL 수 exact와 tracemalloc peak 비(AD-2)
  - 성공 상태 문구: 손으로 만든 `ready_text`
- **독립이 아닌 것:** 실패·권위 없음·로딩·꼬리 문구는 제품 상수(S3-1)다.

### 1.8 repin

- `refs.json` 84개, 분류 수가 보고와 같다(옮김 53, 글 바뀜 23, 기준 없음 5, 같음 2, 범위 밖 1).
- 핵심 참조를 main `42e23f41`에서 직접 맞췄다: `library.py:2467`(`def sessions_page`), `:2524`(cursor version 대조), `cli.py:421`(`list`), `ui/main.py:216`·`:239`·`:263`(pool 셋), `:1828`(`defer_history=True`)

## 2. 발견

### S3-1 — 상태 문구 oracle이 제품 상수다(봉인 §21.4-5 "손 literal"과 다름)

- **사실:**
  - `tests/ui/test_deletion_history_scale_ui.py`는 `PAGE_FAILED`·`PAGE_HISTORY`·`PAGE_KEPT`·`PAGE_LOADING`·`PAGE_NONE`·`PAGE_RETRY`를 `recoryn.ui.main`에서 import해 기대 문구를 만든다(`failed_text`·`history_text`, 로딩 단언).
  - 승인 diff의 T1·S3A 행도 같다. 이 문구들의 한국어 literal은 시험 두 모듈 어디에도 없다(`grep`).
  - 계약 §4.2는 실패 문구 "삭제 이력 확인 불가 — 검사/수선 필요"를 정했다.
- **재현(RV-1, `runs/rv1-history-text`):** 제품 `PAGE_HISTORY`를 다른 문구로 바꾼 tree에서 새 UI 모듈과 T1 행이 **67/67 통과**한다. 계약 문구 회귀를 suite가 잡지 못한다.
- **고칠 것(제안):** 시험에 손 literal을 두고 `==`로 비교한다. 또는 한 행이 여섯 상수를 손 literal과 같다고 단언한다.

### S3-2 — S3A-R23-03의 새 갈래가 공통 꼬리 단언을 건너뛴다

- **사실:**
  - main의 R23-03은 실패 갈래 뒤 공통 꼬리로 내려가 다음을 단언했다: `selected_session() is None`, `assert_no_session`, `rig.said.unreadable(announced) == []`(중립 문구를 알리지 않음), `slot_errors`.
  - 승인 diff는 계약대로 선택 유지로 바꾸며 `return`한다. 그래서 앞의 둘은 계약 변경으로 빠지는 게 맞다. 그러나 알림 단언은 계약과 무관한데 함께 빠진다.
- **재현(RV-2, `runs/rv2-s3a-tail`):** `return` 앞에 `assert rig.said.unreadable(announced) == []`를 넣은 tree에서 R23 6행이 모두 통과한다. 되살리는 비용이 없다.
- **고칠 것(제안):** 그 단언을 새 갈래에 넣는다.

### S3-3 — 기본 CLI `list`가 계약 §4.1의 스트리밍 요구와 다르고, 결정 기록이 없다

- **사실:**
  - 계약 §4.1의 표는 "list_sessions 호환 전체 반환 … CLI의 전체 출력도 worker/호출자 제어 경로에서 스트리밍 페이지로 처리"다.
  - 봉인 §21.2는 "`list`(옵션 없음)는 지금과 같은 출력이다(`list_sessions`, 배열 한 줄)"로 정했다.
  - 후보는 `--page-size`를 줄 때만 page로 흐르고, 기본 `list`는 전체 목록을 메모리에 만든다.
  - AD-1은 cursor·옵션 이름만 바꿨고, 이 차이의 근거와 결정은 어디에도 없다.
- **고칠 것(제안):** 둘 가운데 하나다.
  - (a) 기본 `list`도 내부에서 page로 읽어 같은 bytes(배열 한 줄)를 흘려 쓴다. 출력 호환과 메모리 O(k)를 함께 지킨다.
  - (b) 호환 유지를 계약과 다른 선택으로 추록하고 root 결정을 받는다.

## 3. 기록(심각도 없음)

- **R-1(refresh 비용):** refresh는 첫 page부터 anchor(선택 행)의 page까지 걷는다. 그래서 page 읽기 수가 위치/128에 비례한다(H와는 무관, worker에서만). §4.1 "한 페이지 O(log S + k)"는 한 page 읽기의 비용이고, GUI 한 callback은 128행 이하라 계약 위반은 아니다. 큰 S의 refresh 비용을 측정에 적으면 좋다.
- **R-2(T1 GUI 호출 단언):** 승인 diff의 "GUI-thread list reads 0"은 호출자 셋(`_render_sessions`·`_walk`·`list_sessions`)만 센다. 다른 GUI 함수의 호출은 새 UI 모듈의 spy가 덮는다.
- **R-3(T1 inventory 줄):** 고친 T1은 `recovery_status`를 더 보지 않는다. page 실패가 inventory 실패 문구로 바뀌지 않는다는 단언(예: `LIST_FAILED`가 아님)을 더하면 좋다.
- **R-4(`--page-size`):** "007"처럼 앞의 0이 있는 값을 받는다. 해는 없다.
- **R-5(r2 마무리):** r2의 보고와 문서(AD-8의 결과 절 기록)가 나오면 다시 본다. 이 검토의 실행은 r2 후보 11파일 bytes와 같다.

## 4. 실행(가벼움, 한 번에 하나, 시작 직전 RAM 19.4~20.5 GB · commit 9.7~10.9 GB)

| 실행(`runs/`) | tree | 결과 |
| --- | --- | --- |
| `new-lf` / `new-crlf` | `git archive 42e23f41` + 후보 6 | **100 passed / 100 passed**(98.2 s / 100.8 s) |
| `five-lf` / `five-crlf` | + 승인 5파일 | **226 passed / 226 passed** |
| `rv1-history-text` | + 5, 제품 `PAGE_HISTORY` 변경(RV-1) | **67 passed**(새 UI 모듈 + T1, 검출 0) |
| `rv2-s3a-tail` | + 5, S3A 꼬리 단언 복원(RV-2) | 6 passed(R23) |

- runner `tools/run.py`는 내 것이다. `sha256.txt` hash 단언, blob 확인, import 출처 단언, `-W error::ResourceWarning`, offscreen을 쓴다.
- ruff: 후보 src가 있는 tree에서 check·format 통과다.

## 5. 운영

- **쓰기:** `build/gs-p11b/review-p9-r1/` 안에만 썼다(이 보고, `tools/`, `edits/`, `runs/`). pB 산출은 읽기만 했다. scratch는 지웠다.
- 하위 에이전트 0, Git 쓰기 0, 자동 메모리 쓰기 0, HEAVY 0

## r3 비작성자 재확인(rcy-claude-p9, root 배정 r290, CHANGES_REQUESTED S3 1, 검토자가 쓴 파일) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 1 — GS-P11b r3 재확인(rcy-claude-p9, root 배정 r290). 작성은 rcy-claude-pb, 대상은 `r3/report.md` `85a773c9711dd886`과 `r3/` 전체, 그리고 승인된 2파일(`r3/scope-request/proposed.diff` `dd96efb256ef05c2`). 판정은 `decisions-r3.json`이다. 검토자 판정이며 최종 승인이 아니다.
- **r1 S3 셋은 닫혔다.**
  - **S3-1:** 시험 세 파일의 제품 상수 import가 0이고, 손 literal이 봉인 §21.2·계약 §4.2 문구와 글자까지 같다.
    - pB의 RV-1a~f는 상수 여섯을 하나씩 바꾼다.
    - 내 RV-1(= RV-1a) 재실행은 **16 실패**다(r1에서는 0 실패).
  - **S3-2:** S3A-R23-03 새 갈래에 `rig.said.unreadable(announced) == []`가 `slot_errors` 앞에 다시 있다.
  - **S3-3:** 기본 `list`가 `_stream_list`로 page를 흘려 쓴다.
    - 판독상 `_print`와 bytes가 같다(같은 `json.dumps` 인자, 행·page 사이 `", "`).
    - X-CLI-007~015가 손 줄과 BASE 식 두 oracle, page 수, `list_sessions` 0번, 상대 peak(S=3000 ≤ 1.2 × S=300 + 32 KiB)를 본다.
    - 내 변이 RV-7(page 사이 `","`)이 여러 page 행 셋에서 죽는다.
- **승인 2파일(AD-14):** 1872e6c6 main 대비 정확히 1줄씩(`"LIST"` 주입 지점 `list_sessions` → `sessions_page`)이다.
  - 기대(키 집합, `error`·`message`, 주입 지점 도달 `calls`, 닫힌 한 줄)는 그대로이고 약화가 없다.
  - 덧씌우지 않으면 정확히 그 6 node가 실패한다.
- **재실행(새 main `1872e6c6` + r3 11파일):**
  - 7모듈 LF·CRLF 각 **335/335**
  - 승인 2파일 LF·CRLF 각 **62/62**
- **남은 것(S3-1):** 판정 r3이 정한 문서 이행이 r3 후보에 없다. 판정은 r3 보고 뒤에 나왔다.
  - CLI 도움말에 "종료 코드가 0이 아니면 stdout은 불완전"이 없다.
  - gs11 문서가 AD-10을 아직 "root 확인 대상"으로 적는다.
  - GSP03b C-B2·GSP03c C-C1 사례 문서는 "JSON 한 줄"을 예외 없이 적고, 03c 주입 표가 LIST를 `list_sessions`로 적는다. 이 둘은 승인 범위 밖 파일이라 범위 결정이 필요하다.

# GS-P11b r3 재확인(p9)

## 0. 입력

| 항목 | 값 |
| --- | --- |
| r3 보고 | `r3/report.md` `85a773c9711dd886`(SCOPE_NEEDED) |
| 후보 | `r3/candidate/` 11파일, `r3/sha256.txt`와 모두 같음(runner가 hash·CR 0 단언) |
| 판정 | `decisions-r3.json`(10:15:58Z): AD-10 수락(부분 출력 + 같은 오류 줄 + exit 1, case 문서와 CLI 도움말에 "exit ≠ 0이면 stdout 불완전" 기록), AD-14 승인(`dd96efb2` 그대로) |
| 내 r1 | `review-p9-r1/report.md` `ce584339`(S3 3) |
| 기준 | 새 main `1872e6c6`. `42e23f41` 이후 main 변경(`schema.py`, `test_schema_catalog.py` 등 4파일)은 이 단위의 파일과 겹치지 않는다. `cli.py`·`ui/main.py`·`library.py`·시험 2파일·gs11 문서는 blob이 같다 |

## 1. 확인

### 1.1 S3-1(손 literal) — 닫힘

- `test_deletion_history_scale_ui.py`·`test_gsp01b_safe_reads_ui.py`·`test_ui_s3a_ui.py`의 `recoryn.ui.main` import는 `MainWindow`뿐이다.
- 문구 여섯(`LOADING_TEXT` … `RETRY_TAIL`, `PAGE_*_TEXT`·`*_TAIL`, S3A 인라인)은 봉인 `case-space.md` 52-56행 표와 같다. 권위 없음 문구는 계약 §4.2 "삭제 이력 확인 불가 — 검사/수선 필요"다.
- r2→r3 diff는 상수 이름을 손 literal로 바꾼 것뿐이다. 비교식 구조(`expected = … if x == "X1" else …`, `failed_text`·`history_text`)는 그대로다.
- **변이:**
  - pB RV-1a~f의 편집 대상은 `PAGE_HISTORY`·`PAGE_LOADING`·`PAGE_FAILED`·`PAGE_KEPT`·`PAGE_NONE`·`PAGE_RETRY`다. 여섯을 하나씩 바꾼다.
  - 내 `rv1a`(r1의 RV-1 편집 그대로)는 새 UI 모듈 + T1에서 **16 failed / 51 passed**다(pB 수치와 같음).

### 1.2 S3-2(꼬리 단언) — 닫힘

- R23-03 갈래 순서: `left == [0]` → 행 `["o","s"]` → 실패 문구(손 literal) → 선택 `s` 유지 → **`rig.said.unreadable(announced) == []`** → `slot_errors` → `return`이다.
- 원래 공통 꼬리의 알림 단언이 같은 자리에 있다. 선택 해제 둘은 계약 §4.2로 빠진 그대로다(AD-12).

### 1.3 S3-3(기본 `list` 스트리밍) — 닫힘

- **bytes:**
  - BASE `_print`는 `json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)`다.
  - `_stream_list`는 행마다 같은 인자로 dict를 dump하고, 행 사이와 page 사이를 `", "`로 잇는다. 첫 행 앞에 `[`, 끝에 `]`(행 0이면 `[]`)와 줄 끝을 쓴다.
  - 이것은 기본 구분자(`", "`)를 쓰는 배열 dump와 같은 bytes다.
- **빈 마지막 page(S = 128):** `items`가 비면 아무것도 쓰지 않는다(RV-6).
- **실패 경로:**
  - 첫 page 전 실패는 아무것도 쓰지 않는다(X-CLI-014).
  - 그 뒤 실패는 줄만 끝내고 다시 던진다. 바깥의 기존 except가 닫힌 오류 줄을 낸다(X-CLI-015: 닫히지 않은 첫 page + `BASE_ERROR`, `json.loads` 실패 단언).
- **oracle:**
  - `hand_list_line`은 json 없이 문자열로 만든다. `base_list_line`은 42e23f41 `list` 식을 그대로 쓴다. 둘이 먼저 서로 같음을 단언한다.
  - `probed_list`는 `sessions_page`·`list_sessions` 호출 수와 첫 page부터의 tracemalloc peak를 센다.
  - peak 단언은 같은 행 안의 상대 비교다(S=3000 ≤ 1.2 × S=300 + 32 KiB). 기계에 따라 흔들리지 않는다.
- **내 변이 RV-7(`edits/RV-7.json`, page 사이 구분자를 `","`로):** X-CLI-008(S=300)·009(S=3000)·013(S=129) **3 실패**다. 한 page뿐인 007·010~012는 통과한다(기대대로).

### 1.4 AD-14 기존 시험 2파일 — 약화 없음

- **bytes:** `scope-request/proposed/`의 두 파일은 main `1872e6c6` 원본과 줄 수가 같다(307·168). 다른 줄은 각 1줄, `"LIST"` 행의 주입 메서드 이름뿐이다. CR 0이다.
- **기대:**
  - `inject`는 클래스 메서드를 `refuse`로 바꾸고 `calls`를 센다.
  - 행은 `code == 1`, `one_json(out)`, 키 집합 `{"error","message"}`(LIST는 `CODED` 밖), `error`·`message` 값, `assert calls`, canary 누출 0을 본다. 모두 그대로다.
  - 이제 첫 `sessions_page` 호출에서 실패하므로, 출력은 여전히 닫힌 한 줄이다.
- **실행:**
  - `two-nolist-lf`(r3 후보, 2파일 덧씌움 없음): 정확히 `GSP03B-CE-LIST-*` 5와 `GSP03C-CE-LIST-TYPE` 1이 실패한다.
  - `two-cand-lf/crlf`(덧씌움): 62/62다.
- **덮는 범위:** CE-LIST 행은 첫 page 실패만 덮는다. 둘째 page 이후 실패는 X-CLI-015가 덮는다(R-1).

## 2. 발견

### S3-1 — 판정 r3의 문서 이행이 후보에 없다(CLI 도움말, gs11 문서, GSP03b·c 사례 문서)

- **판정 r3 AD-10:** "record in the case doc and the CLI help that stdout is incomplete whenever the exit code is non-zero"
- **후보 상태:**
  - **CLI 도움말:** `cli.py:46` `commands.add_parser("list", help="list stored sessions")`다. 불완전 출력 안내가 없다.
  - **gs11 문서:** `r3/candidate/docs/…` 1280행이 아직 "root 확인 대상이다"이다. 결정(수락)과 "exit ≠ 0이면 stdout 불완전"을 적어야 한다.
  - **GSP03b·c 사례 문서(1872e6c6, 승인 범위 밖):**
    - `docs/testing/gs-p03b-cli-output-cases.md` C-B2와 `gs-p03c-cli-catch-all-cases.md` C-C1이 오류 출력을 "JSON 한 줄"로 예외 없이 적는다. AD-10 뒤 기본 `list`의 둘째 page 이후 실패는 두 줄(닫히지 않은 행 줄 + 오류 줄)이다.
    - 03c 문서 71행 주입 표는 LIST를 `list_sessions`로 적는다. AD-14 뒤 시험과 다르다.
    - 03b 문서 39행의 줄 번호 참조도 확인할 대상이다.
- **고칠 것(제안):**
  - CLI 도움말 한 줄과 gs11 문서 결정 반영은 후보 안이다.
  - GSP03b·c 사례 문서 두 곳(계약 문장에 AD-10 예외, 03c 주입 표)은 범위 결정 뒤 같은 단위에 넣거나 root가 통합 때 넣는다.

## 3. 기록(심각도 없음)

- **R-1(실패 종류):** X-CLI-015는 둘째 page의 `ValidationError` 하나만 본다. 둘째 page에서 `OSError`·`TypeError`(catch-all)가 나도 바깥 handler는 같다. 그래서 출력 모양도 같아야 한다. 필요하면 parametrize 한 줄로 덮을 수 있다.
- **R-2(닫기 실패):** AD-10의 "완전한 목록 뒤 Library 닫기 실패 → 목록 줄 + 오류 줄"은 판독상 맞지만 행이 없다. `--page-size`(AD-1)와 같은 모양이라 낮은 우선이다.
- **R-3(r1 기록):** r1의 R-1(refresh 비용)·R-2·R-3·R-4는 그대로다. 판정 r2 범위 밖이다.
- **R-4(관찰):** `seven-lf`에서 `test_gsp01b_safe_reads_ui.py::test_l_accepted_time_label[GSP01B-L09]` teardown이 10.0 s였다. 실패는 아니고, r3 변경과 무관해 보인다(T1 밖 행). 원인은 보지 않았다.

## 4. 실행(`runs/`, 한 번에 하나, 시작 직전 RAM 19.2~19.5 GB · commit 9.6~9.9 GB, 합계 470 s)

| 실행 | tree | 결과 |
| --- | --- | --- |
| `seven-lf` / `seven-crlf` | `git archive 1872e6c6` + r3 11파일 | **335 / 335 passed**(H-026 52.3 s) |
| `two-cand-lf` / `two-cand-crlf` | + 승인 2파일 | **62 / 62 passed** |
| `two-nolist-lf` | 2파일 덧씌움 없음 | 6 failed(CE-LIST 5 + CE-LIST-TYPE 1), 56 passed |
| `rv1a` | + RV-1(`PAGE_HISTORY` 변경) | **16 failed**, 51 passed |
| `rv7-sep` | + RV-7(page 사이 `","`) | **3 failed**(X-CLI-008·009·013), 16 passed |

- runner `tools/run.py`는 r1 runner에서 기준을 `1872e6c6`으로, 후보를 r3 11파일로 바꾼 것이다(blob·hash·CR·import 출처 단언, `-W error::ResourceWarning`, offscreen). 묶음은 `tools/runs.sh`, 출력은 `runs.log`다.

## 5. 운영

- **쓰기:** `build/gs-p11b/review-p9-r2/` 안에만 썼다(이 보고, `tools/`, `edits/RV-7.json`, `runs/`, `runs.log`). pB 산출은 읽기만 했다. scratch tree는 지웠다.
- 하위 에이전트 0, Git 쓰기 0(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기 0, HEAVY 0

## r4 비작성자 재확인(root 하위 검토자, p9 대리, CHANGES_REQUESTED S3 2, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 2

> root 저장 메모: 하위 재확인자(p9 대리)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·지적·수치는 반환 본문 그대로이고 §1 표는 요지만 옮겼다. 증거는 같은 폴더의 `runs/`, `tools/`(run `32acf805`, probe `5889c2de`, ast_compare `ee082fe5`)다. root 판정은 `build/gs-p11b/decisions-r5.json`이다.

# GS-P11b r4 재확인(root 대리, p9 대신 짧은 delta 검토, D06, 작성 rcy-claude-pb, 최종 승인 아님)

## 0. 입력

- `r4/report.md` `3f12dff4`, 후보 15파일(`r4/sha256.txt` 15항목 일치, CR 0), 판정 r3·r4, 앞 검토 `review-p9-r2` `0a1b2993`, 기준 main `204a880f`(`1872e6c6..204a880f`의 9파일과 겹침 0).

## 1. 확인

- p9 r2 S3-1 닫힘: 도움말·description(`cli.py:46-53`), X-CLI-016, gs11 §21.10(수락), 03b C-B2·03c C-C1 예외, 03c 주입 표 LIST → `sessions_page`, 03b:39 줄 참조 모두 있음. 인용 줄 번호 모두 맞음.
- r3 → r4: 제품은 `list` 파서의 help·description뿐(AST), 시험은 X-CLI-016 추가와 승인 2파일(상수 1개씩), 나머지 9파일 bytes 같음. 기존 문서 두 편집은 최소이고 부모 blob(`2591a845`·`82e63dd3`)은 `204a880f`와 같다.
- 문구 대 코드 탐침(후보 tree, 129행 Library, 손 기대 bytes와 모두 같음):

| 탐침 | 주입 | rc | stdout | 문서에 있나 |
|---|---|---|---|---|
| P0 | 없음 | 0 | 완전한 목록 한 줄 | — |
| P1 | 둘째 page OSError | 1 | 128행 닫히지 않은 줄 + OSError 줄 | 예 |
| P2 | 둘째 page TypeError | 1 | 같은 줄 + INTERNAL_ERROR 줄 | 예 |
| P3 | 둘째 page KeyboardInterrupt | **130** | 같은 줄 + INTERRUPTED 줄 | **아니오**(§21.10은 "exit 1") |
| P4 | 완전한 목록 뒤 `Library.close` OSError | 1 | **닫힌 목록 줄** + OSError 줄 | **아니오** |
| P5 | 첫 page OSError | 1 | 오류 한 줄 | 예 |

## 2. 재실행

| 실행 | 결과 |
|---|---|
| LF 새 2모듈 + GSP03b + GSP03c | 172 passed(95.9 s) |
| CRLF GSP03b + GSP03c | 62 passed |
| X-CLI-016 CRLF / COLUMNS=80 / COLUMNS=120 | 통과 / 통과 / **1 failed** |
| 탐침 P0~P5 | PROBE_OK |

## 3. 발견

- **S3-1:** 실패 출력 문구(gs11 §21.10, 03b C-B2, 03c C-C1)가 둘째 page 실패 한 경로만 적는다. 닫기 실패(P4)는 닫힌 목록 줄 + 오류 줄(exit 1), 둘째 page 이후 Ctrl+C(P3)는 닫히지 않은 줄 + INTERRUPTED 줄(exit 130). §21.10의 "exit 1"은 P3에서 틀리고 C-B3(KBI)에는 예외 문장이 없다. 도움말의 일반 지침("exit ≠ 0이면 stdout 불완전")은 P1~P5 모두에서 맞다.
- **S3-2:** X-CLI-016이 터미널 폭에 따라 실패한다(argparse `textwrap.fill`의 `break_on_hyphens`로 `non-`/`zero.`가 끊김, 실패 폭 COLUMNS 23·26·32·43·44·59~63·116~120, Windows 콘솔 기본 120). 거짓 실패 위험이며 거짓 통과는 아니다. 제안: 시험에서 `COLUMNS`를 크게 고정하거나 정규화에서 하이픈 줄바꿈을 지운다.
- 기록: R-1 help와 description 문장이 다름(help는 같은 뜻의 다른 문장), R-2 "+105"는 근사(+106), R-3 결과 절이 r3 이력 일부 생략(build/에 남음), R-4 sha256.txt 한 줄의 기준 디렉터리, R-5 03c "그래서" 인과 약함.

## 4. 운영

- 쓰기는 `review-root-r4/` 안뿐, tree·TEMP 삭제, git은 모두 `--no-optional-locks`, `.git/index.lock` 없음.

## r5 비작성자 재확인(r4와 같은 root 하위 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 재확인자(r4와 같은 root 하위 검토자, p9 대리)의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 판정·수치는 반환 본문 그대로이고 §1 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`, `tools/`다. root 판정은 `build/gs-p11b/decisions-r6.json`이다.

# GS-P11b r5 재확인(root 대리, 짧은 delta, D06, 작성 rcy-claude-pb, 최종 승인 아님)

## 1. 확인

- S3-1 닫힘: gs11 §21.10 표가 다섯 경우(성공 0, 첫 page 실패 1, 첫 page 뒤 실패 = 닫히지 않은 행 줄 + 오류 줄 1, 첫 page 뒤 Ctrl+C = 닫히지 않은 줄 + INTERRUPTED 줄 130, 완전한 목록 뒤 `Library.close` 실패 = 닫힌 유효 목록 줄 + 오류 줄 1)를 코드와 똑같이 적는다. r5 tree 탐침 P0~P5 모두 기대 bytes와 같다(`PROBE_OK`). 03b C-B2·C-B3, 03c C-C1에 구절이 더해졌고 새 행 X-CLI-017(Ctrl+C, 130)·X-CLI-018(close OSError, 1)이 P3·P4를 고정한다.
- S3-2 닫힘: X-CLI-016이 `COLUMNS=1000`을 monkeypatch한다. 환경 COLUMNS 120·80·43에서 X-CLI-016~018 각 3 passed(r4에서 120·43 실패).
- R-1 닫힘: 보고·AD-15가 "전체 문장은 description, help 줄은 같은 뜻 짧은 문장"으로 고쳐짐.
- r4 → r5: 시험 1파일(`probed_list`에 `error` 인자, X-CLI-016 교체, X-CLI-017·018 추가)과 문서 3파일만. 제품 3파일 포함 나머지 11파일 bytes 같음. gs11 문서 = `204a880f`판 + `"\n"` + 봉인 `33608e43` + `r5/doc_section21_results.md` `c8f95a3f`. 03b·03c 부모 blob은 main `204a880f`와 같고 r4 대비 최소 변경.

## 2. 재실행(204a880f + r5 15파일, 출처 단언, 약 102 s)

| 실행 | 결과 |
|---|---|
| LF 새 2모듈 + GSP03b + GSP03c | 174 passed |
| X-CLI-016~018 at COLUMNS 120 / 80 / 43 | 3 / 3 / 3 passed |
| 탐침 P0~P5 | PROBE_OK |

## 3. 발견

- 없음. 기록: R-1 03c 상태 bullet 13행 "C-C1에 예외 하나"(지금은 구절 둘, 꾸밈 수준), R-2 C-C1의 닫기 실패 구절이 X-CLI-018(OSError, 잡히는 5종)을 인용하나 catch-all 닫기 실패는 판독으로만 같음.

## 4. 운영

- 쓰기는 `review-root-r5/` 안뿐, tree·TEMP 삭제, git은 모두 `--no-optional-locks`, `.git/index.lock` 없음.
