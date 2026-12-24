# GS-P09a-FU 새 미선택 기계 전사 결과 낭독 검토

GS-P09a(`7795855`)는 선택되지 않은 새 자동 전사 결과가 있으면 내용 패널의 안내 칸(`machine_notice`)에 글을 보인다. 그러나 낭독은 없어서, 화면 낭독기 사용자는 그 칸으로 가기 전에는 새 결과가 왔음을 알 수 없었다(GSP09A-PA-01). 판정 r9 (a)안대로 이 단위는 그 결과를 polite로, (세션, 기계 latest revision)마다 한 번 낭독한다. `ui/a11y.py`의 G12 공용 표 `ANNOUNCEMENTS`에 `"NEW_MACHINE_RESULT": POLITE` 한 항목을 더한다(기존 13 항목은 그대로, 합 14). `ui/content.py`는 마지막 관측 (세션, 기계 latest revision id)를 `_seen_machine`에 둔다. `content_pointers` 읽기가 성공하면 `_note_machine`이 기록을 새 관측으로 바꾼다. 직전 관측이 같은 세션이고, latest id가 새 값이며, 그 결과가 선택되지 않았을 때만 `announce("content", machine_notice, "NEW_MACHINE_RESULT", 안내 문구, version=(세션, revision))`을 부른다. 초점은 옮기지 않는다. 세션에 들어가 처음 본 상태(이미 결과가 있어도, SD-1), 같은 결과의 poll 반복, 선택된 결과, 선택 변경만으로 다시 보인 안내(SD-2)는 낭독하지 않는다. r2에서 `_enter_session()`이 기록을 비운다. 이 함수는 새 세션 load와 `_show_unavailable()`(load 전체 읽기 실패) 둘 다에서 불리므로, 읽기가 실패한 경로에서도 세션 진입이 진입으로 잡힌다. 그래서 U → V(읽지 못함) → U로 돌아온 첫 관측은 기록만 한다. 같은 세션 안의 `content_pointers` 읽기 실패는 안내만 비우고 기록은 그대로 둔다. 같은 세션의 load 전체 실패는 안내와 기록을 모두 그대로 둔다(G-P12c Q3, 이 단위가 바꾸지 않음). 어느 쪽이든 실패 중에 생긴 결과는 회복 poll에서 한 번 낭독된다. 사례 문서 FU 절의 "같은 세션 안의 읽기 실패" 문장은 pointers 실패 경로를 말한다(공개 문서 검토 GSP09AFU-DR-01, -r2에서 이 머리말과 메시지만 고침). store, jobs, DDL, 녹음 경로는 바뀌지 않고, 더한 제품 줄에 네트워크·파일 쓰기·로그는 없다.

이 문서는 rcy-claude-pa가 직접 쓴 비작성자 검토 파일 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). root가 저장한 사본이 아니며 'root 저장 메모'도 없다. 실린 bytes는 판정 r1·r2가 입력으로 적은 sha(`56e86960…`, `7163bab0…`)와 같고, 판정 뒤에 고치지 않았다.

- 근거: pA(rcy-claude-pa)의 GS-P09a 구현 검토 R1(`build/gs-p09a/impl/review-pa-r1/report.md` `7e4cea8e`) GSP09A-PA-01(S3, 계약 공백)은 새 기계 결과 안내가 나타나도 낭독되지 않는다는 것이다. 판정 r9(`87b6b37f`)는 GS-P09a를 바꾸지 않고 공개하고, (a)안(polite G12 낭독, (세션, 기계 latest revision)마다 한 번, `NEW_ACTIVE_SUMMARY`처럼, 행 1)을 GS-P09a 공개 뒤 후속 GS-P09a-FU(pB)로 정했다. 공개된 `docs/reviews/gs-p09a-review.md`도 이 일을 GS-P09a-FU에 넘긴다.
- 경우의 수 봉인: rcy-claude-pb가 코드보다 먼저 `build/gs-p09a-fu/case-space.md`를 봉인했다(`e767caee…`, 2026-12-24T02:42:44Z, 후보 0파일). 봉인은 8행(BASE FAIL 6 / PASS 2), 변이 7, 봉인 결정 SD-1(세션 진입의 첫 관측은 기록만)·SD-2(선택 변경만으로는 낭독 없음)이다. r1 추록 A-1~A-3(`575e5bb7`)은 MA-6을 등가로 적고(Announcer가 같은 generation 안의 (version, kind)를 기억한다), 검출용 MA-6b를 더했다.
- 작성자는 rcy-claude-pb다(GS-P09a 작성자, root 배정 r185, r2는 r205).
- 비작성자 검토 R1(pA, root 배정 r186, r1 대상): CHANGES_REQUESTED S3 2 / S4 1이다. PA-01은 사이에 본 세션을 읽지 못하면 원래 세션으로 돌아올 때 그동안 생긴 결과를 낭독해 SD-1이 깨진다는 것이다(탐침 FU-05b). PA-02는 읽기 실패 때 기록을 비우는 변이 MA-6'이 봉인 8행을 모두 통과한다는 것이다(탐침 FU-07b). PA-03은 보고의 '13'과 '12'가 다른 집합을 가리킨다는 문구 지적이다. 검토자 재현은 후보 LF·CRLF 9/9(봉인 8행 + FU-07b 탐침), BASE 7 실패 / 2 통과, 제안 수정 SUGGEST-1 위 10 passed다.
- 판정 r1(`0a11991c`): PA-01은 제품 수정(U → V 읽지 못함 → U도 새 세션 진입이며 낭독 없음)과 탐침의 행 추가, PA-02는 FU-07b 행 추가와 MA-6' 잡기, PA-03은 보고 문구 정정이다. 재확인은 pA가 가볍게 한다.
- r2(pB): r2 추록 `build/gs-p09a-fu/r2/seal-addenda.md`(`9de1d838…`, 앞부분은 r1 추록 bytes 전체)를 r2 코드·시험 변경 전에 고정했다(2026-12-24T05:45:55Z). A-4는 BASE를 `7795855`로 옮기고, A-5는 `_enter_session()`의 기록 비우기(제품 2줄), A-6은 행 FU-05b·05c·07b(8 → 11행), A-7은 BASE 예상 7 실패 / 4 통과, A-8은 변이 MA-6'·MA-8, A-9는 문구다.
- 작성자 실행(`git archive 7795855` + r2 후보): 새 11행은 LF·CRLF 11/11이고, BASE는 7 실패 / 4 통과로 A-7과 같다. 변이 9개(MA-1~5, MA-6b, MA-7, MA-6', MA-8)는 모두 지정 행에서 죽었고, MA-6은 등가라 다시 돌리지 않았다. 관련 6모듈(G-P12c slot, OBS-AIB-01, GS-P09a UI, content UI, G12 속성, G12 a11y UI)은 1,328 passed, ruff check·format(3파일)·mypy(`src/recoryn scripts packaging`, 103)는 통과다.
- 가벼운 재확인 R2(pA, root 알림 r207, r2 대상): ACCEPTABLE이다. PA-01~03은 닫혔고 새 지적은 없으며 관찰이 2건이다. O-1은 같은 세션의 load 전체 실패 경로를 고정하는 행이 없다는 것이고(판독으로는 기록을 지킨다), O-2는 `_note_active`(`NEW_ACTIVE_SUMMARY`)와 동작이 갈리는 점과 DEF-G13B-LIVESEL과의 병합 순서다. 검토자 재현(`-W error::ResourceWarning`)은 후보 LF·CRLF 11/11, BASE 7 실패 / 4 통과, MA-6' 1 실패(FU-07b), MA-8 2 실패(FU-05b·05c), MA-5 3 실패다. 관련 6모듈과 정적 검사는 작성자 기록을 판독만 했다.
- 판정 r2(`f5c8dd40`): r2를 받았다. `ui/content.py`의 공개 순서는 GS-P09a-FU가 먼저이고, DEF-G13B-LIVESEL(p9)이 그 위로 재정렬된다.
- 범위 밖: 기존 `_note_active`도 U → V(읽지 못함) → U에서 같은 모양을 가진다(pA 판독, 실행하지 않음). 이 단위는 진입 때 `_seen_machine`만 비우므로, SD-1이 같다고 한 두 규칙이 이 경로에서 갈린다. `_seen_active`도 비울지는 G12 공용 동작이라 별도 단위 몫이고, 판정 r1·r2는 이를 정하지 않았다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 부모 대조: 바꾸는 제품 2파일의 부모 blob은 `7795855`의 blob과 같다(`ui/a11y.py` `8134dd4051`, `ui/content.py` `e72f9d4a29`). 새 시험과 이 검토 문서는 부모에 없다. 시험 rig가 가져다 쓰는 `tests/ui/test_content_deletion_slots_ui.py`와 실패 주입 지점이 있는 `jobs/__init__.py`도 `7795855`와 같다. 부모는 `7795855` 뒤 5개 commit(`0c79d80`, `46ce863`, `c8b9833`, `9793644`, `bb1192a`)을 더 담고, 그 commit들은 29경로를 바꿨다. 제품 경로는 `46ce863` `app/ai.py`·`content/store.py`·`ui/ai_bridge.py`; `c8b9833` `app/recording.py`·`storage/library.py`이다. 새 11행은 실제 store로 기계 결과를 게시하므로, 부모 tree 위의 실행은 이 commit의 CI가 처음이다.
- 사례 문서 재정렬: 작성자 r2 문서(`8db8c3d9…`)는 `7795855` 문서 bytes 뒤에 `## GS-P09a-FU` 절을 붙인 것이다. 그 뒤 GS-P09b(`46ce863`)가 같은 문서 끝에 `# GS-P09b 사례` 절을 붙였고, `7795855` 뒤에 이 문서를 바꾼 commit은 그것 하나다. 사례 문서는 덧붙이기만 하므로(root 판정), 이 commit의 문서는 부모 문서 bytes 전체 뒤에 작성자 r2의 FU 절 bytes를 그대로 덧붙인 것이다. FU 절은 GS-P09b 절 뒤, 문서 끝에 온다. 부모 대비 차이는 끝에 덧붙인 FU 절 50줄뿐이고 지운 줄은 없다. 이렇게 이은 문서 전체는 검토자가 따로 보지 않았다(시험과 제품은 이 문서를 읽지 않는다).
- 미검증: 실제 화면 낭독기(Narrator) 발화는 외부 게이트다. 시험은 패널 announcer가 실제로 내보낸 Qt 낭독(sink)까지만 본다. Windows 실장비와 실제 STT 결과(시험은 store에 직접 게시)도 검증하지 않았다. `tests/ui` 전체 같은 넓은 회귀는 로컬에서 돌리지 않았다(L35).

- 비작성자 검토 R1(rcy-claude-pa, r1 대상, CHANGES_REQUESTED S3 2·S4 1): `build/gs-p09a-fu/review-pa-r1/report.md` SHA256 `56e86960a78552dce9258f191ac90359911ae799cb46fbeed207d623b5f77ce9`.
- 가벼운 재확인 R2(같은 검토자, r2 대상, ACCEPTABLE, 관찰 2): `build/gs-p09a-fu/review-pa-r2/report.md` SHA256 `7163bab013fd3197cc75d8be3e6158d6b9e2976e374e937a501c500416b2c274`.
- 작성자 증거와 판정: `build/gs-p09a/impl/review-pa-r1/report.md` `7e4cea8e63dc904f6f60e64a1c2ff409c8ad9f65a5baf78fe34f4ecff7d1a224`, `build/gs-p09-contract/decisions-r9.json` `87b6b37f53c2a561e4ef0ea7b7528f9dffb4ef856105b28c7c4b5433a745c40b`, `build/gs-p09a-fu/case-space.md` `e767caee711bad0c9f73b5faeecf3b8870f41bbf20d6430630dd6f1ffd6091e8`, `build/gs-p09a-fu/case-space-seal.txt` `f74eaa0b640296a9fa3844055e2bb1f37bb9a8adf7931481d0a183a5ba101366`, `build/gs-p09a-fu/seal-addenda.md` `575e5bb7230ed3577da6847446e4abd7973c2a86312eb33359d4ed7c2db6e983`, `build/gs-p09a-fu/report.md` `0f574c5f9ff000276bf14c3f1863e159b6d30ab012cbc4b43fafe811fe327531`, `build/gs-p09a-fu/decisions-r1.json` `0a11991c1dfa735f696ebcf3ce0de8266c1341f5ab922844fe75332992ad3829`, `build/gs-p09a-fu/r2/seal-addenda.md` `9de1d838fd81ab95b0930cf2145f6d800a6ffce62179c8e1537c7be95a451768`, `build/gs-p09a-fu/r2/seal-addenda-r2.txt` `25142022dd8098a26c12edac24b45038ab53a620c10a0c86d9704a1398b9522c`, `build/gs-p09a-fu/r2/report.md` `cd407e0a60beb860989fbe57b6b0cf11f21b3131a035e77c9a15ef6f1d594e1d`, `build/gs-p09a-fu/r2/candidate.diff` `10769cafa311ad5a251dd470a1ee42d532e68981a5dd2c5842dbcc18be7cbf8f`, `build/gs-p09a-fu/r2/r1-to-r2-product.diff` `d346f5f64dfe1f2fa97390742e7d9cede98ab8f84824384cb9a42648a66fa902`, `build/gs-p09a-fu/decisions-r2.json` `f5c8dd40e89d1b2f0d16ef1a9a42cdfdc8d0e5405a77ec0eb664ea1ac6a715c3`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/a11y.py `6714217f6b21ccb23d95a95be899d5137181a4fb7af41d61ec547905be993beb`
  - src/recoryn/ui/content.py `6434199a32123d9c7cf893382aa4c488220a8c9d9e1579f12ab4b6e12cd7d1e2`
  - tests/ui/test_gsp09a_fu_announce_ui.py `5380440cb7e8f427616735da95db0d05e80f146f9e90440234da660f6d041a77`
  - docs/testing/gs-p09a-read-model-cases.md `129dca0fbea4ec210943ff7428f9134b993dd2afe29f67a7154e663937eb1200`

## 비작성자 검토 R1(rcy-claude-pa, r1 대상, CHANGES_REQUESTED S3 2·S4 1) 원문

CHANGES_REQUESTED — S3 2(GSP09AFU-PA-01, GSP09AFU-PA-02), S4 1. GS-P09a-FU 비작성자 검토 R1(rcy-claude-pa, root 배정 r186, 작성 pB). 자기 최종 승인 아님.

# GS-P09a-FU 비작성자 검토 R1(pA)

## 0. 대상과 근거

| 항목 | 값(sha256 앞 16) |
|---|---|
| 보고 | `build/gs-p09a-fu/report.md` `0f574c5f9ff00027`(배정 값과 같음) |
| 봉인 | `case-space.md` `e767caee711bad0c`, 추록 `seal-addenda.md` `575e5bb7230ed357` |
| 후보 | `a11y.py` `6714217f6b21ccb2`, `content.py` `2b0c31e727a59057`, 시험 `b432c2fe30b8e335`, `candidate.diff` `b9fce4dbdfaff1dd`(모두 보고 §1과 같음) |
| 근거 | 내 GS-P09a R1 `build/gs-p09a/impl/review-pa-r1/report.md` `7e4cea8e` GSP09A-PA-01, 판정 `build/gs-p09-contract/decisions-r9.json`의 (a)안: "polite G12 낭독, (세션, machine latest revision)마다 한 번, NEW_ACTIVE_SUMMARY처럼" |

**bytes 대조:**
- `a11y.py`는 `813f35b` 대비 2줄 추가뿐이다(주석 1줄, `"NEW_MACHINE_RESULT": POLITE`). 기존 13 항목은 그대로다.
- `content.py`는 GS-P09a 후보 대비 28줄이 바뀌었다. 바뀐 곳은 `_seen_machine` 초기화, `_show_machine_notice`의 `latest_id` 추출과 `_note_machine` 호출, `_note_machine` 본문이다.

## 1. 판정 요약

| ID | 심각도 | 요지 |
|---|---|---|
| GSP09AFU-PA-01 | S3 | 사이에 본 세션의 content pointers를 읽지 못했으면, 원래 세션으로 돌아올 때 그동안 생긴 미선택 결과를 낭독한다. 봉인 SD-1("세션에 들어가 처음 보는 상태는 낭독하지 않는다")이 이 경로에서 깨진다 |
| GSP09AFU-PA-02 | S3 | "읽기 실패는 관측 기록을 바꾸지 않음" 규칙을 시험이 고정하지 않는다. 실패 때 기록을 비우는 변이 MA-6'이 봉인 8행을 모두 통과하고, 실패 중에 도착한 새 결과를 놓친다 |
| GSP09AFU-PA-03 | S4 | 보고 §1의 "기존 13 kind"와 §3의 "kind 목록(12)"가 다른 집합을 가리킨다(13 = `ANNOUNCEMENTS` 항목, 12 = G12 N의 `N_STATES`). 문구만 고친다 |

나머지 검토 항목은 문제가 없었다(§3).

## 2. 지적

### GSP09AFU-PA-01(S3): 읽지 못한 세션을 거쳐 돌아오면 SD-1이 깨진다

**원인(판독):**
- `_note_machine`은 "직전 기록이 없거나 다른 세션이면 기록만"으로 세션 진입을 판정한다.
- 그런데 기록은 읽기에 성공했을 때만 바뀐다. `_show_machine_notice`가 `_note_machine`을 부르는 곳은 `if pointers:` 안뿐이고, `_show_unavailable`는 그 함수를 부르지 않는다.
- 그래서 U → V(V의 pointers를 읽지 못함, 또는 V의 load가 unreadable) → U이면 기록이 계속 (U, 이전 id)다. U로 돌아온 것이 "같은 세션의 다음 관측"으로 판정된다.
- `_enter_session`은 Announcer generation을 넘긴다. 그래서 Announcer 기억도 이 낭독을 막지 않는다.
- 추록 A-1의 "세션을 바꾸면 기억이 비지만, 그때는 첫 관측이라 원래 낭독이 없다"도 이 경로에서는 맞지 않는다.

**재현(탐침 `test_pa_fu05b_…`, 아래 순서):**
1. `show(U)`
2. `_origin_rows` 실패를 주입하고 `show(V)`. V는 보이고 안내는 ""다.
3. 주입을 풀고, U에 미선택 결과 Y를 게시한다.
4. `show(U)`
- **기대(SD-1):** 안내 글은 보이고 낭독은 0건
- **후보:** 낭독 1건(`runs/probe2-cand`, `probe2-cand-all`: 1 failed). 실패 메시지는 `assert [(…, 'polite')] == []`다.

**영향:**
- 돌아올 때 polite 낭독이 1건 더 나온다. 중복 낭독은 아니고 실제로 새 결과다.
- 녹음과 데이터에는 영향이 없다. 그러나 이 단위가 봉인한 규칙(SD-1)이 깨지고, 그 규칙은 root 확인 요청 대상이다.

**제안(검토자 확인용, 제품 수정은 작성자 몫):**
- `_enter_session`에서 `self._seen_machine = None`으로 비운다(`mutants/SUGGEST-1.json`, 1줄).
- 결과: 봉인 8행과 탐침 2개 모두 **10 passed**(`runs/sug1-lf`)
- 실패 때 기록을 비우는 방식(MA-6')으로 고치면 PA-02 탐침이 깨진다. 그래서 세션 진입 쪽에서 비우는 것이 맞다.
- 행 추가: 탐침 FU-05b(아래 §4)를 봉인 추록과 함께 정식 행으로 둔다.

**참고(이 단위 범위 밖):**
- 같은 판정 방식인 기존 `_note_active`(`NEW_ACTIVE_SUMMARY`, BASE)도 같은 경로를 가진다. 판독만 했고 실행은 하지 않았다.
- 고칠지는 root가 정한다. SD-1이 "`_note_active`와 같다"고 정했으므로, 이 단위만 고치면 두 규칙이 갈린다는 점도 함께 판단해야 한다.

### GSP09AFU-PA-02(S3): 실패 중 기록 보존을 시험이 고정하지 않는다

- **봉인 MA-6:** 읽기 실패 때 기록을 (세션, None)으로 둔다.
  - 추록 A-1의 판단대로 관측상 등가다. 회복 poll이 같은 결과 X를 다시 요청해도 Announcer 기억이 막고, 새 결과 Y는 (U, None) 대비로 옳게 낭독된다.
  - 이 검토의 탐침으로도 9 passed다(`runs/mut-MA-6`).
- **변이 MA-6'(검토 추가):** 실패 때 기록을 `None`으로 비운다(`self._seen_machine = None`).
  - 봉인 8행은 **모두 통과**한다(`runs/mut-MA-6prime`: FU 8 passed, 탐침 1 failed).
  - 그러나 실패 중에 도착한 Y는 회복 poll에서 "첫 관측"으로 기록만 되어 낭독되지 않는다.
  - 보고 §1의 "읽기 실패는 기록을 바꾸지 않음"이 막아야 하는 바로 그 결과다.
- **탐침 FU-07b(`test_pa_fu07b_…`) 순서:**
  1. X가 낭독된다.
  2. 실패 poll
  3. 실패 중 Y 게시와 실패 poll
  4. 회복 poll
  - 기대: 낭독 2건
  - 결과: 후보 PASS, BASE FAIL, MA-6' KILLED
- **요청:**
  - FU-07b를 정식 행으로 더하고, MA-6'을 그 행의 지정 변이로 둔다.
  - MA-6은 등가로 두어도 된다(A-1 동의).

### GSP09AFU-PA-03(S4): 보고 문구

- §1은 "기존 13 kind 불변", §3은 "kind 목록(12)은 바꾸지 않았다"다.
- 13은 `a11y.ANNOUNCEMENTS` 항목 수다(12 G12 상태 + `NEW_ACTIVE_SUMMARY`). 12는 `test_basis_a11y_ui.py`의 `N_STATES`(G12 N 분모 96 = 12×2×2×2)다.
- 둘을 이름으로 구분해 적는다.

## 3. 문제없음으로 본 항목

| 항목 | 근거 |
|---|---|
| (세션, revision)마다 한 번, polite | `version=(session_id, latest_id)`, kind `NEW_MACHINE_RESULT`(표 POLITE). FU-01 1건, FU-02 poll 반복 뒤에도 1건, FU-03 X·Y 각 1건을 재현했다(후보 LF·CRLF) |
| 선택된 결과 | `unselected=bool(text)`. text는 latest ≠ active일 때만 생긴다. FU-04 낭독 0(BASE에서도 PASS, 회귀 행) |
| 선택 변경만 | latest id가 그대로면 낭독하지 않는다. FU-06 낭독 0(SD-2) |
| 세션 전환(읽기 성공 경로) | FU-05 재현. 읽기 실패 경로는 PA-01 |
| G12 낭독 규칙 | `g12-basis-a11y-cases.md:131` "일반 진행은 polite, 중요한 차단/UNKNOWN은 assertive"와 맞는다. 비슷한 정보성 kind인 `NEW_ACTIVE_SUMMARY`도 POLITE다 |
| G12 공용 표 권한 | `g12-basis-a11y-cases.md:937`은 표를 공용 계약으로 두고 새 kind에 root 판정을 요구한다. decisions-r9 (a)가 그 판정이다 |
| census | `813f35b` 시험에서 `ANNOUNCEMENTS`를 열거하는 곳은 없다(`git grep`). G12 N(96)은 Job 상태 12개의 곱이고, `ASSERTIVE` 집합(`test_basis_a11y_ui.py:798`)도 Job 상태다. 새 kind는 그 분모 밖이다. G12C census는 별도 family다(`:901`). 보고의 G12 UI 1,254 passed·속성 7 passed는 다시 돌리지 않았다(배정: 새 행만) |
| 녹음 경로 무영향 | 바뀐 곳은 `ui/content.py` 안내 칸과 `ui/a11y.py` 표뿐이다. `_note_machine`은 store를 부르지 않고 announcer만 부른다. `content_pointers` 읽기는 GS-P09a에 이미 있던 것이다. capture·recording·storage 파일은 diff에 없다 |
| 다른 UI 동작 무영향 | 안내 글 판정은 GS-P09a와 같은 식이다(`latest.get("revision_id")`를 변수로 뺐을 뿐). 초점은 FU-01이 낭독 전후 동일성으로 단언한다. slot 밖 예외 0은 FU-07이 단언한다 |
| oracle 독립성 | 문구 literal, 표 dict, 낭독 건수는 손으로 적은 값이다. 관측은 Announcer 필터 뒤 sink(`rig.said.seen`)이고, 대상은 `machine_notice` 동일성으로 거른다. 잘못된 대상에 낭독하면 FU-01이 0 ≠ 1로 잡는다 |
| 변이(표본 재현) | MA-2 KILLED(FU-02·03·05·06·07, 보고와 같음), MA-5 KILLED(FU-05), MA-6 등가 확인 |

## 4. 실행(이 PC, 새 행과 탐침만, 가벼운 실행, 각 실행 전 L34/L35 확인, pytest 한 번에 하나)

- **실행기:** `tools/run.py` `0f506768416b7c1c`
- **tree:** `813f35b` archive + `6df4ce0` `ui/content.py` + GS-P09a 후보 + FU 후보(`--base-product`면 FU src를 뺌) + 이 검토의 `probe-tests/`
- **조건:** import 출처 단언, `-W error::ResourceWarning`, TEMP 삭제 확인(`temp_removed` 모두 True)
- **탐침 파일 판:**
  - `fu-*`와 `mut-*`는 탐침 r1(FU-07b만, 9 node)로 돌렸다.
  - `probe2-*`와 `sug1-*`는 탐침 r2(FU-05b 추가, 10 node, 현재 `739bb151355bbd12`)로 돌렸다.
  - 각 판의 overlay 해시는 `runs/*/summary.json`에 있다.

| 실행 | 결과 | 비고 |
|---|---|---|
| `fu-cand-lf` / `fu-cand-crlf` | 9 passed / 9 passed | FU 8 + FU-07b |
| `fu-base`(GS-P09a 후보 + 새 시험) | 7 failed / 2 passed | FU-04·06 PASS(봉인 §4와 같음), FU-07b FAIL |
| `mut-MA-6` | 9 passed | 등가(A-1) |
| `mut-MA-6prime` | 1 failed / 8 passed | FU 8행 생존, FU-07b만 KILLED(PA-02) |
| `mut-MA-2` | 5 failed / 4 passed | KILLED |
| `mut-MA-5` | 1 failed / 8 passed | KILLED(FU-05) |
| `probe2-cand`, `probe2-cand-all` | 1 failed / 1 passed, 1 failed / 9 passed | FU-05b FAIL(PA-01) |
| `probe2-base` | 7 failed / 3 passed | BASE는 낭독이 없어 FU-05b가 PASS |
| `sug1-lf`(SUGGEST-1) | 10 passed | 제안 수정이 PA-01·02와 봉인 8행을 모두 만족 |
| `sug1-ma6p`(이름과 달리 후보 + MA-6') | 1 failed / 9 passed | FU-07b만 실패. MA-6' 방식은 FU-05b를 통과하지만 FU-07b를 깬다 |

**산출(이 폴더만):** `report.md`, `tools/run.py`, `probe-tests/tests/ui/test_pa_fu07b_probe.py`, `mutants/`(MA-2·MA-5·MA-6은 pB 정의를 복사, MA-6prime·SUGGEST-1은 검토 추가), `nodes.json`, `runs/`(12)

## 5. 미검증

- 실제 낭독기(Narrator) 발화는 외부 게이트다.
- G12 UI 1,254·관련 G-P12c 모듈은 다시 돌리지 않았다(HEAVY와 겹치지 않게, 배정: 새 행만).
- `_note_active`의 같은 경로는 판독만 했다.
- GS-P09a 공개 bytes 위 재정렬은 작성자 몫이다.

## 6. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 이 폴더와 scratchpad뿐이다. pB 산출과 미추적 보류 4건은 건드리지 않았다.
- DEF-G15-R3 HEAVY 조각 사이에 돌렸다. 검토 실행은 모두 10초 미만이다.

## 가벼운 재확인 R2(같은 검토자, r2 대상, ACCEPTABLE, 관찰 2) 원문

ACCEPTABLE — GS-P09a-FU r2 가벼운 재확인(rcy-claude-pa, R1 검토자, root 알림 r207, 작성 pB). R1의 PA-01~03은 닫혔다. 새 지적은 없고 관찰 2건이다. 자기 최종 승인 아님.

# GS-P09a-FU r2 재확인(pA)

## 0. 대상

| 항목 | sha256 앞 16 |
|---|---|
| 보고 `build/gs-p09a-fu/r2/report.md` | `cd407e0a60beb860`(배정 값과 같음) |
| r2 추록 `r2/seal-addenda.md` | `9de1d838fd81ab95` |
| 후보 `content.py` / `a11y.py` / 시험 / 문서 | `6434199a32123d9c` / `6714217f6b21ccb2` / `5380440cb7e8f427` / `8db8c3d9975d2853` |
| `r2/candidate.diff`(`7795855` 기준) | `10769cafa311ad5a` |
| 근거 | 내 R1 `review-pa-r1/report.md` `56e86960a78552dc` |

## 1. R1 지적별 확인

| R1 | r2 처리 | 확인 |
|---|---|---|
| **PA-01**(S3) 읽지 못한 세션을 거쳐 돌아오면 SD-1이 깨짐 | `_enter_session()`에 `self._seen_machine = None`(주석 1줄 + 1줄) | `r1-to-r2-product.diff`가 이 2줄뿐이다. 내 제안 SUGGEST-1과 같은 자리(`_rendered_summary = None` 뒤, `announcer.advance` 앞)이고 같은 문장이다. `_enter_session`은 새 세션 load와 `_show_unavailable` 둘 다에서 불리고, 같은 세션 안의 실패(pointers 실패, 같은 세션 load 실패)는 지나지 않는다(판독, pB §2와 같음) |
| 탐침 FU-05b를 행으로 | FU-05b | 내 탐침과 단계·주입(`_origin_rows`의 attempts 질의 실패)·단언(안내 글 보임, 낭독 0)이 같다. helper `_failing_attempts`로 주입만 묶었다 |
| (새) load 전체 실패 경로 | FU-05c(`active_transcript` 실패 → `_show_unavailable`) | R1이 판독으로만 짚은 두 번째 경로를 행으로 덮었다. `slot_errors == []`도 단언한다 |
| **PA-02**(S3) MA-6' 생존 | FU-07b + MA-6'를 필수 변이로 | FU-07b가 내 탐침과 같은 순서·기대(낭독 2건)다. `r2/mutants/MA-6prime.json`은 내 정의와 bytes가 같다(`8fa3660f1b989529`) |
| PA-01 회귀 변이 | MA-8(진입 비우기 제거) | FU-05b·05c에서 죽는다 |
| **PA-03**(S4) 문구 | r2 보고 §4와 사례 문서 FU 절 | "13 = `ANNOUNCEMENTS` 항목, 12 = `N_STATES`"로 구분했다. 이 단위 뒤에는 14다 |

## 2. 재현(가볍게, 새 모듈만, 한 번에 하나, 실행마다 L34/L35)

- **실행기:** pB `r2/tools/run.py`의 사본 `tools/run.py` `f33d8ed1b2effe0f`. 출력과 scratch 경로만 바꿨다.
- **tree:** `git archive 7795855` + r2 후보(base는 시험만), import 출처 단언, `-W error::ResourceWarning`. `meta.json`의 파일 hash는 §0과 같다.

| 실행(`runs/`) | 결과 | pB 보고와 |
|---|---|---|
| `c-lf` / `c-crlf` | 11 passed / 11 passed | 같음 |
| `b-lf`(제품 `7795855`) | 7 failed / 4 passed. 실패 FU-01·02·03·05·07·07b·08, 통과 FU-04·06·05b·05c | 같음(A-7). 05b·05c는 BASE에 낭독이 없어 통과한다 |
| `m-ma6p`(MA-6') | 1 failed(FU-07b) | 같음 |
| `m-ma8`(MA-8) | 2 failed(FU-05b·05c) | 같음 |
| `m-ma5`(MA-5) | 3 failed(FU-05·05b·05c) | 같음 |

- **다시 돌리지 않은 것:**
  - 관련 6모듈 1,328 passed와 정적 검사는 pB 기록을 판독만 했다. 가벼운 재확인 범위라서다.
  - 나머지 변이 MA-1~4·6b·7은 R1에서 표본을 재현했고, 시험 추가만으로 결과가 약해지지 않는다.

## 3. 관찰(지적 아님)

- **O-1:** 같은 세션의 load 전체 실패(poll 중 `active_transcript` 실패)는 `_enter_session`을 지나지 않아 기록을 지킨다. 판독으로는 맞지만, 행은 pointers 실패(FU-07·07b)만 있다. 이 경로를 바꾸는 변이를 지금 제품 구조에서 만들기 어려워 요청하지 않는다.
- **O-2:** pB §5의 root 확인 요청에 동의한다. 이제 `_seen_machine`만 진입 때 비우므로, SD-1이 "같다"고 한 `_note_active`(`NEW_ACTIVE_SUMMARY`)와 이 경로에서 동작이 갈린다. `_seen_active`도 비울지는 G12 공용 동작이라 별도 단위로 정할 일이다. `ui/a11y.py`를 함께 고치는 DEF-G13B-LIVESEL과의 병합 순서도 pB §6대로 공개 때 정한다.

## 4. 운영

- 하위 에이전트 0, Workflow 0, Git 쓰기 0, 자동 메모리 쓰기 0
- 쓰기는 `build/gs-p09a-fu/review-pa-r2/`와 scratchpad뿐이다. pB 산출과 미추적 보류 4건은 읽기만 했다.
