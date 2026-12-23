DOC-CHECK — 불일치 7건(S3? 4 / S4? 3 제안) / 확인 85건

- 작성: rcy-claude-pb 하위 에이전트(읽기 전용). 쓴 파일은 이 파일 하나다. 시험 실행 0, 제품 import 0, Git 쓰기 0.
- 대상: `build/g-p12c/impl/candidate/docs/testing/g12-basis-a11y-cases.md`(이하 doc) 891~1072행, 후보 시험 `.../tests/ui/test_content_deletion_slots_ui.py`(이하 test), 후보 `.../src/recoryn/ui/content.py`(이하 cand), BASE `ddbb909` 파일은 `git show`로 읽었다.
- 계산은 `.venv` python `-I -B` stdin 스크립트로 했다. 표준 라이브러리만 썼고 test는 ast로 읽었다.
- 판정이나 승인은 하지 않는다. 사실만 적는다.

## 불일치 요약

| # | 위치 | 차이 | S 제안 |
|---|---|---|---|
| 1 | doc:1025-1040, doc:1062 | mutation 표의 "검출 행(예상)" 칸이 실제 실패 집합과 다른 변이가 5개다(MG-SC, MG-VE, MG-AN, MG-KE, MG-KM). 그래서 doc:1062 "손 기대와 정확히 같다"는 문서 표 기준으로는 성립하지 않는다. 정확 일치는 `tools/summarize_mutants.py:29-52` EXPECT 기준으로만 성립한다 | S3? |
| 2 | doc:995, doc:999, doc:1002 | T 사건열에 "AI 상태 블록의 `show_ai_status`"를 넣고 C3·결합 행에도 같은 사건열이 성립한다고 쓴다. 그러나 test가 AI 상태 블록 `ai_status`를 단언하는 곳은 C1-*-T 2행뿐이다(test:957). `show_ai_status` → `_live_tick` 순서는 어느 행에서도 단언하지 않는다 | S3? |
| 3 | doc:975-980 | 공통 oracle "A를 뺀 행에서는 초점이 바뀌지 않는다"와 "raw SQLite content 표 3개가 같다"가 T 3행과 결합 1행에는 적용되지 않는다(test:915-993에 초점·raw 단언 없음). D-NONE에도 raw 비교가 없다(test:592-595) | S3? |
| 4 | doc:1044, doc:1052-1053 | "정적 통과"와 "관련 모듈 1,976개"는 실행이 최종 후보가 아닌 overlay에서 나온 값이다. 시험 모듈은 `5fc25d06`(결합 행 추가 전), doc은 `ee12eee6`였다. 문서는 이를 밝히지 않는다(report:100은 밝힌다). 최종 시험 `2dc8eaac`의 ruff check·format을 증명하는 실행은 없다 | S3? |
| 5 | test:7, test:686, test:88 | 시험 주석이 낡았다. "32 rows", "outside the 32 rows"는 doc의 33행과 다르다. "Hand tokens per exception class (Q7)"은 doc:922 "문구는 예외 클래스가 아니라 거부 code를 따른다"와 다르다 | S4? |
| 6 | 봉인 case-space r1 → doc | report §2 끝 7개 목록에 없는 변경이 있다. 쓰기 0 oracle 방식, r1 §9 제외 목록·§3 넓은 Q2 대안·§7 시간 예산 누락, MG-SC의 "(B 제외)" 삭제다 | S4? |
| 7 | eval K5·K7 → doc | K5의 선택 변이("같은 세션 실패 시 비움")와 K7의 "`state_version` 차이 보강"이 반영되지 않았다. 미채택 사유도 기록되지 않았다 | S4? |

## 1. 산술

| # | 항목 | 근거 file:line | 결과 | 차이·비고 |
|---|---|---|---|---|
| 1-1 | 분모 33 = 12+6+4+2+2+1+2+2+1+1 | doc:952-964, test:67-78, test:120-121 | 일치 | FAMILY_SIZES 합 33 |
| 1-2 | 경로 축 합 | doc 표 전개(계산) | 일치 | A 9, B 4, C1 5, C2 6, C3 1, D 3, D2 1, E 4. 합 33 |
| 1-3 | 결함 축 합 | doc 표 전개(계산) | 일치 | INTENT 11, HISTORY 9, NONE 6, GONE 4, MISSING 1, OUTSIDE 2. 합 33. 결함 행(NONE·OUTSIDE 제외)은 25 |
| 1-4 | 시험 함수 축 panel 29 + T 3 + 결합 1 | doc:1048, test:80-82, test:127 | 일치 | TICK_ROWS는 C3 1행 + C1 T 2행 |
| 1-5 | 문구 표 8행, 33행 밖 | doc:1006-1013, test:688-697, test:121 | 일치 | 1+1+2+1+1+1+1 = 8. census는 ROWS(33)만 센다 |
| 1-6 | 42 node = 1 + 33 + 8 | doc:1048, report:24, `runs/cand-lf-6`·`cand-crlf-2` junit | 일치 | 두 junit 모두 tests 42, failures 0 |
| 1-7 | 변이 14개 실패 행 수 | report:106-121, `mutants/results.json` | 일치 | A 7, B 3, C 18, D 2, E 3, F 1, R 1, V 3, SC 19, VE 11, KE 3, AN 33, KM 3, Q4 13. 14개 모두 KILLED이고 matches_expectation true다. ERROR·INVALID 0, CONTROL "42 passed", 중복 0 |
| 1-8 | MG-AN 33 = 결함 25 + 문구 표 8 | report:119, results.json:187-228 | 일치 | passed 9 = census 1 + 대조 6 + OUTSIDE 2 |
| 1-9 | 결과 표 산술 | doc:1049-1053, doc:1059 | 일치 | base-lf-3·x1-base-lf-3 junit 7+35 = 42, 58 = 42+16, 566+692+718 = 1,976, heavy 1,254/1,254 |
| 1-10 | doc mutation 표의 검출 행과 실제 | doc:1025-1040, doc:1062, results.json, tools/summarize_mutants.py:29-52 | **불일치 #1** | 아래 표 |

**불일치 #1 상세**

| 변이 | doc 기대 | 실제(results.json) | 차이 |
|---|---|---|---|
| MG-SC(doc:1035) | "INTENT·GONE 행, 결합" | 19행. INTENT 계열 10(A, A-REAL, A-U-MOVED, B, C1, C1-T, C2, D, D2, E), GONE 3(A·C2·E), 결합 1, 문구 표 5(intent, deleted, dhu-sc, missing, closed) | 문구 표 5행이 빠졌다. "GONE 행"은 B-GONE을 포함하는데 B-GONE은 실패하지 않는다(KeyError). 봉인 r1 case-space:118에는 "(B 제외)"가 있었다 |
| MG-VE(doc:1036) | "HISTORY 행" | 11행 = HISTORY 9 + 문구 표 2(dhu-ve, integrity) | 문구 표 2행이 빠졌다 |
| MG-AN(doc:1038) | "모든 결함 행" | 33행 = 결함 25 + 문구 표 8 | 문구 표 8행이 빠졌다(report:119는 "결함 25 + 문구 표 8"로 적었다) |
| MG-KE(doc:1037), MG-KM(doc:1039) | "B-GONE, C3, 문구 표" | 3행 = B-GONE, C3-MISSING-T, T:key | "문구 표"는 8행 중 KeyError 1행뿐이다(make_mutants.py는 "text table KeyError"라고 적었다) |
| MG-C(doc:1029) | "C1, C2, D2, T, C3, 결합, 문구 표" | 18행. C1·C2는 결함 행만 실패하고 C1-NONE, C2-NONE, C2-OUTSIDE는 통과한다 | 해석상 일치. MG-A처럼 "결함 행"이라는 한정어는 없다 |
| 나머지 8개(A, B, D, E, F, R, V, Q4) | — | — | 일치 |

## 2. ID

| # | 항목 | 근거 file:line | 결과 | 차이·비고 |
|---|---|---|---|---|
| 2-1 | doc 표를 전개한 33 ID와 test ROWS | doc:952-966, test:52-79 | 일치 | 집합, 개수, 가족 순서가 모두 같다(ast 계산). 가족 순서는 핵심·대조·gone·REAL·U-MOVED·C3·T·집합 밖·D2·결합이다 |
| 2-2 | 중복 ID | test:121 | 일치 | 0 |
| 2-3 | ID 형식 `G12C-{경로}-{결함}[-{REAL\|U-MOVED\|T\|AP1-T}]` | doc:966, test:83-86 | 일치 | regex의 경로·결함·접미 집합이 같다 |
| 2-4 | T 축(decisions-r1 "T axis to IDs") | decisions-r1.json:11, doc:966, test:126 | 일치 | T 접미를 떼면 G12C-C1-INTENT와 G12C-C1-HISTORY가 충돌한다(계산). 접미로 분리되고 census가 `{C1-INTENT, C1-INTENT-T, C2-INTENT}` ⊆ ROWS를 단언한다 |
| 2-5 | 결합 행 `G12C-C2-INTENT-AP1-T` | doc:944, doc:963, doc:1000-1004, test:65, test:960-993, cand-lf-6 junit | 일치 | |
| 2-6 | parametrize 실제 순서 | cand-lf-6 junit | 일치 | census → panel 29 → 문구 표 8 → tick 3(C3-MISSING-T, C1-INTENT-T, C1-HISTORY-T) → 결합 1. 문구 표 ID 8개는 repr로 유일하고, 순서는 doc:1007-1013과 TEXT_TABLE(test:688-697)이 같다 |
| 2-7 | census 범위 | test:119-127 | 일치(비고) | census는 FAMILIES literal을 고정 목록으로 쓴다. 42 node 총수와 문구 표 ID는 census가 단언하지 않는다(doc도 33행 밖이라고 적었다) |
| 2-8 | 시험 주석 | test:7, test:686, test:88 | **불일치 #5** | test:7 "32 rows", test:686 "outside the 32 rows"는 33행과 다르다. test:88 "per exception class (Q7)"은 doc:922(code 기준)와 다르다. 실행 결과에는 영향이 없다 |

## 3. 손 oracle 독립성

| # | 항목 | 근거 file:line | 결과 | 비고 |
|---|---|---|---|---|
| 3-1 | 제품 import 목록 | test:34-42 | 일치 | `recoryn.app.desktop.DesktopRecorder`, `recoryn.content.{Claim, ContentStore, Segment}`, `recoryn.domain.{AudioFormat, StateConflict, ValidationError}`, `recoryn.jobs.JobStore`, `recoryn.storage.Library`, `recoryn.ui.a11y`, `recoryn.ui.ai_bridge.DesktopAI`, `recoryn.ui.content.ContentPanel`, `recoryn.ui.main.MainWindow` |
| 3-2 | 경계 helper·문구 상수 import 0 | test 전문 | 일치 | `_UNREADABLE_ERRORS`, `_UNREADABLE_TEXT`, `_unreadable_reason`, `_DELETED_CODES`, `_MISSING_CODES`, `_unreadable`를 참조하는 곳이 0이다 |
| 3-3 | 기대 문구는 손 리터럴 | test:89-97 | 일치 | DELETED, HISTORY, MISSING, GENERIC, RUN_TRANSCRIPTION, SELECTION_SAVED, EDIT_SAVED, ASSERTIVE |
| 3-4 | a11y 사용 범위 | test:243-250 | 일치 | `FocusReturn.restore` spy(원래 함수 호출)만 쓰고 `ANNOUNCEMENTS`는 쓰지 않는다. ASSERTIVE는 리터럴 "assertive"이고 BASE a11y.py:19 값과 같다 |
| 3-5 | 기대 분기 함수 | test:106-116 | 일치 | 손 표다. B-GONE은 MISSING, 그 밖의 GONE은 DELETED다 |
| 3-6 | 문구 표 입력 | test:688-697 | 일치 | code 문자열은 리터럴이다. 제품 예외 클래스는 입력을 만드는 데만 쓴다 |

## 4. 문구 4종(바이트 비교, NFC 동일)

| # | 항목 | 근거 file:line | 결과 | 비고 |
|---|---|---|---|---|
| 4-1 | DHU "삭제 이력을 확인할 수 없어" | test:90, cand:47, doc:926 | 일치 | test 토큰이 cand 문자열과 doc 절에 바이트 그대로 있다 |
| 4-2 | 의도·`CONTENT_SESSION_DELETED` "삭제됐거나 삭제가 진행 중" | test:89, cand:46, doc:927 | 일치 | |
| 4-3 | KeyError·`CONTENT_SESSION_MISSING` "찾을 수 없습니다", "목록이 바뀌었을 수 있습니다" | test:91, cand:48, doc:928 | 일치 | cand:48 전문에 "삭제"가 0회다 |
| 4-4 | 일반 "지금 이 내용을 읽을 수 없어" | test:97, cand:49, doc:929 | 일치 | "삭제"가 0회다 |
| 4-5 | 갈래 간 토큰 교차 | cand:46-49 | 일치 | 각 cand 문구에 다른 갈래의 test 토큰이 0개다 |
| 4-6 | 접두 "요약 선택은 저장됐습니다 · ", "편집은 저장됐습니다 · " | cand:692, cand:815, doc:932, test:94-95 | 일치 | test는 " · " 없는 부분 문자열로 본다. A 접두는 `selected`가 참일 때만 붙는다(cand:692). 이 조건은 doc에 따로 적혀 있지 않다(commit된 경우라는 서술과는 맞는다) |
| 4-7 | code → 갈래 매핑 | cand:58-68, doc:924-929, decisions-r2.json:6 | 일치 | KeyError는 missing, DHU는 두 클래스 모두 history, SC 의도·DELETED는 deleted, SC MISSING은 missing, 그 밖은 unreadable이다 |

## 5. decisions·K·F·변경 목록 반영

**5a. decisions-r1 조건(decisions-r1.json:11-12)**

| 조건 | 근거 | 결과 | 비고 |
|---|---|---|---|
| KeyError 문구를 삭제 문구와 분리 | doc:928 | 일치 | |
| select_version 완료 경로(content.py:686, F7) | doc:915, doc:962, doc:992, test:601-630 | 일치 | BASE content.py:686 = `lambda value: self.load(session_id)`다. doc 절은 `:686`을 인용하지 않고 test:602가 인용한다 |
| 32행 | doc:966 | 일치 | 32 + P9 1 = 33 |
| 변이 11 이상 | doc:1023-1040 | 일치 | 필수 11(MG-A~MG-KE), 권장 2(AN·KM), 추가 1(Q4) |
| finally-restore와 read-before-assign 구별 | doc:961, doc:1032-1033, results MG-F·MG-R | 일치 | 각각 A-OUTSIDE와 C2-OUTSIDE만 실패한다 |
| KeyError 문구 구별 | doc:1037, doc:1039, results MG-KE·MG-KM | 일치 | |
| T 축 ID | doc:966, test:126 | 일치 | |
| F3 행 수 | doc 숫자 전반 | 일치 | 33, 42, 29/3/1이 서로 맞는다 |
| coupling(R4·R6 주입 지점, C-R4 순서 대 T oracle, 표시 불가 상태, GS-P03a·GS-P09 직렬) | doc:943-944, doc:994-997, doc:1066-1071 | 일치 | |

**5b. eval K1~K11(eval.md:164-181)**

| K | doc 근거 | 결과 | 비고 |
|---|---|---|---|
| K1 | doc:946, doc:961, doc:1032 | 일치 | |
| K2 | doc:961, doc:990, doc:1033 | 일치 | |
| K3 | doc:1037 | 일치 | |
| K4 | doc:962 | 일치 | |
| K5 | doc:941, doc:988, test:512, test:521 | **부분(#7)** | oracle은 일치한다. 선택 변이 "같은 세션 실패 시 비움"은 14개에 없고 미채택 기록도 없다 |
| K6 | doc:994-998 | 일치 | C3·결합 행의 ai_status는 #2 참고 |
| K7 | doc:980, doc:987 | **부분(#7)** | intent raw와 gone "추가 쓰기 0"은 일치한다. "쓰기 counter를 raw 행 수와 `state_version` 차이로 보강"은 반영되지 않았다. doc은 content 표 3개 동등만 본다. BASE content store.py에 `state_version`이 0회라 적용 대상이 없을 수 있지만, 그 설명이 없다 |
| K8 | doc:978-979 | 일치(패널 행) | T·결합 행의 초점은 #3 참고 |
| K9 | doc:958, doc:985 | 일치 | U-MOVED × {INTENT, HISTORY} |
| K10 | doc:1015-1021 | 일치 | |
| K11 | doc:942, doc:989, test:566-572 | 일치 | |
| eval §5 끝 "import 금지 명시" | doc:975 | 일치 | |

**5c. F1~F7(eval.md:143-151).** doc:898은 근거로 "F1~F7"을 들 뿐이고, 정정 목록은 없다.

| F | 결과 | 비고 |
|---|---|---|
| F1(ai_bridge.py:424), F2(main.py:1421, :1061-1063) | 해당 없음 | doc 절에 해당 행 인용이 없다 |
| F3 | 일치 | 행 수 일관 |
| F4 | 일치 | T 접미, 고정 목록 |
| F5 | 일치 | doc:995에서 `_live_tick` 1회가 T 사건열에 있고, doc:997이 X1 guard를 설명한다 |
| F6 | 일치 | doc:928 |
| F7 | 일치 | D2 |

**5d. 봉인 r1 대비 7가지(report:65-73).** doc은 이것을 "r1 대비 변경" 목록으로 표시하지 않고, 현재 계약 안에 적었다.

| # | 변경 | doc 근거 | 결과 |
|---|---|---|---|
| 1 | 알림 kind `SELECTION_CONFLICT` | doc:935 | 일치 |
| 2 | 넷째 문구와 code 분류 | doc:922-931 | 일치 |
| 3 | 같은 거부 1회 | doc:936, doc:988 | 일치 |
| 4 | E 읽기 순서 | doc:947 | 일치 |
| 5 | A 대조 행 초점 "패널 안" | doc:986 | 일치 |
| 6 | 알림 spy(실제 sink, 대상 위젯) | doc:978 | 일치 |
| 7 | 문구 표 8, 결합 행, MG-Q4 | doc:1006, doc:963, doc:1040 | 일치 |

**5e. 7개 목록 밖의 r1 대비 변경(불일치 #6)**

- **쓰기 0 oracle:** r1 case-space:80은 "ContentStore 쓰기 함수 spy와 raw DB 행 수, `state_version` 차이"였다. doc:980은 raw content 표 3개 동등만 남겼고, test에 쓰기 spy가 없다.
- **절에 옮기지 않은 r1 내용(doc 절 grep 0):**
  - r1 §9 제외 목록(case-space:145-150): E×T, A×T, D·C1×GONE 대표, D2×HISTORY 대표, `_last_snapshot`·OBS-4 범위 밖
  - r1 §3 넓은 Q2 44행 대안(case-space:71)
  - r1 §7 시간 예산(case-space:135)
- **MG-SC 기대:** r1 case-space:118 "INTENT·GONE(B 제외)" → doc:1035 "INTENT·GONE 행, 결합". "(B 제외)"가 사라졌다.
- **경미:** r1 T oracle(case-space:95)에 `load-end`·`tick-end`가 더해졌다. doc:994가 "결합 조사 반영"으로 표기했다.

## 6. 문서 사실 서술 대조(표본 28개)

| # | 서술 | 근거 | 결과 | 비고 |
|---|---|---|---|---|
| S1 | BASE ddbb909 | `git rev-parse` = ddbb909b317856a22ee072577b5ae7ff1dd95aa2, runs summary.json `base` | 일치 | |
| S2 | 절 앞 LF sha256 ee12eee6… (doc:894) | BASE 문서 96,563 bytes sha = ee12eee6cc80…8ece. 후보 앞 96,563 bytes는 바이트 동일하다. 두 파일 모두 CRLF 0 | 일치(비고) | heading 바로 앞까지는 96,564 bytes(BASE + 빈 줄 "\n")이고 sha는 c9cb9e49…이다. tools/doc_r2.py:13 PREFIX_LEN_MARK 정의(heading 앞 "\n" 제외)와 맞는다 |
| S3 | library.py:421 StateConflict(DHU) | BASE library.py:421 | 일치 | |
| S4 | library.py:445 ValidationError(DHU) | BASE library.py:445 | 일치 | |
| S5 | library.py:729 StateConflict(DHU) | BASE library.py:729 | 일치 | |
| S6 | 예외 집합 = 같은 파일의 기존 경계(doc:918) | BASE content.py:427, :471, :550, :920은 같은 집합이다. :808은 AttributeError·TypeError가 더 붙은 상위 집합이다 | 일치 | |
| S7 | `_candidate_unavailable`(G-P12b)의 `SELECTION_CONFLICT` assertive(doc:935) | BASE content.py:486-495, BASE a11y.py:30 `"SELECTION_CONFLICT": ASSERTIVE` | 일치 | |
| S8 | failed 경로 "요약을 선택하지 못했습니다"(doc:1018) | BASE content.py:608 | 일치 | |
| S9 | 빈 전사 "전체 전사를 실행하세요"(doc:942) | BASE content.py:658 | 일치 | |
| S10 | 거부 code와 클래스(doc:924-929, 1007-1013) | BASE store.py:336 CLOSED(SC), :375 DELETED(SC), :382 MISSING(SC), :462 INTEGRITY(VE). library.py:1139·1604 "Session has a deletion intent"(SC). 두 클래스 모두 ValueError 하위(domain/__init__.py:25·29) | 일치 | |
| S11 | G12 2,555행, 별도 family(doc:899) | BASE tests/property/test_basis_a11y_case_space.py:89 `== 2_555`, BASE doc:674·748 | 일치 | 후보에는 그 파일이 없다(3파일뿐) |
| S12 | GS-P01b가 쓰는 패널 멤버 4개(doc:948) | BASE main.py:1061-1063(session_id=None, show_transcript(None), _show_summary(None)). `versions`는 coupling.json:75·243(GS-P01b 후보 `_disable_panel`) | 일치 | GS-P01b 소스 자체는 보지 않았다 |
| S13 | load 읽기 3개와 바뀌는 상태 4종(doc:940) | cand:334-341(`_enter_session`), cand:357 이후 try 블록(diff) | 일치 | |
| S14 | C2 비움 = 전사 None·콤보 0·후보 0·요약 None(doc:942) | cand:343-355, `_show_candidate(None)` → `_show_summary(None)`(cand:618) | 일치 | |
| S15 | content 표 3개(doc:980) | BASE store.py:296·302·308(revisions·selections·events), test:162-177 | 일치 | 넷째 표 content_summary_requests는 비교하지 않는다 |
| S16 | T 사건열의 제품 근거 | BASE ai_bridge.py:1391 load, :1419 show_ai_status, :1445 `_live_tick` | 일치 | |
| S17 | 후보 42/42 LF·CRLF(doc:1048) | cand-lf-6·cand-crlf-2 junit 42/0. overlay는 content c57183bb, test 2dc8eaac | 일치 | |
| S18 | BASE PASS 7, FAIL 35와 사유(doc:1049) | base-lf-3 PASSED: census + *-NONE 6. 실패 메시지: 결함·결합 행은 excepthook 기록, A-OUTSIDE `(0 - 0) == 1`, C2-OUTSIDE `'t' == 'o'`, 문구 표는 제품 예외 | 일치 | |
| S19 | X1 tree PASS 7, FAIL 35(doc:1050) | x1-base-lf-3 junit. T 3행과 결합은 `load-raised`·`tick-raised`가 있고 `live`가 없어 실패한다. excepthook 단언(test:945·980)은 통과 | 일치(비고) | doc "`load-raised`·`_live_tick` 부재"는 "load-raised 존재, _live_tick 부재"로 읽어야 맞다 |
| S20 | X1 tree 구성(6a69f8c + p8 후보 3파일) | x1-* summary.json base 6a69f8ce…, extra overlay 3개(gs-p01-x1-tick-cases.md, main.py, test_x1_tick_isolation_ui.py) | 일치 | |
| S21 | X1 + 수정본 58/58 | x1-cand-lf-3·crlf-3 junit 58/0 | 일치 | |
| S22 | HEAVY a11y 1,254/1,254 LF·CRLF(doc:1059) | heavy-a11y-lf·crlf junit 1254/0. overlay content c57183bb, test 2dc8eaac | 일치 | |
| S23 | 변이 14 + CONTROL(doc:1060) | mut-* 15개 summary 모두 overlay content c57183bb, test 2dc8eaac, base ddbb909 | 일치 | |
| S24 | decisions-r2 인용(P7·alert·P8·P9·HEAVY·OBS-G12C-1) | decisions-r2.json:6-11 | 일치 | |
| S25 | 파일 hash(report:23-25, 14-15, 104) | cand content c57183bb…, test 2dc8eaac…, doc 2504bd5d…(모두 LF, CRLF 0). case-space a92ebc43 12,266 bytes, results.json 41bb35f0, decisions-r1 20793aeb, r2 cf3113ab(raw CRLF 기준), eval 1ce32260, coupling 1e4bf2fd | 일치 | |
| S26 | "정적 통과", "관련 모듈 1,976"(doc:1052-1053) | static-lf·rel-G1~G3 summary.json overlay: test **5fc25d06**, doc **ee12eee6** | **불일치 #4** | 최종 test 2dc8eaac에는 ruff check·format 실행 근거가 없다. mypy 범위 src·scripts·packaging에는 tests가 없다. rel 모듈 목록(rel-G1 nodes)에 새 모듈은 없다. 최종 doc 2504bd5d를 overlay한 실행은 0이다(cand a5df2a85, heavy·mut bd92ef12). tests/ 아래에서 이 문서를 읽는 곳이 0이라 doc 차이는 실행 결과에 영향이 없다 |
| S27 | T 사건열 성립 범위(doc:995, doc:999, doc:1002) | test:905-912(`assert_tick_completed`), test:951-957, test:979-993 | **불일치 #2** | AI 상태 블록 `ai_status`는 C1-*-T에서만 단언하고(test:957), C3·결합에서는 단언하지 않는다. `ai_status` < `live` 순서는 단언하지 않는다 |
| S28 | 공통 oracle 적용 범위(doc:975-980) | test:915-993, test:592-595 | **불일치 #3** | T 3행과 결합 1행에 초점 불변·raw 동등 단언이 없다. D-NONE에 raw 비교가 없다 |
| — | 역할 "root r28 배정"(doc:893) | docs/collaboration/assignments.md:532 G12c 행 "미정 / PLANNED" | 확인 불가 | 저장소 파일에서 r28 배정 근거를 찾지 못했다 |

## 확인하지 못한 것

- **시험 실행:** 하지 않았다. 모든 수치는 `impl/runs/*` junit·summary와 results.json에서 읽었다.
- **C3·결합 행에서 AI 상태 블록의 `show_ai_status` 호출 여부:** 후보 PASS 로그에 사건열이 출력되지 않아 실제 발생 여부를 모른다(#2는 단언 부재만 다룬다).
- **최종 test 2dc8eaac의 ruff check·format 결과:** 실행 근거가 없다(#4).
- **GS-P01b 후보 소스:** `versions.clear()`는 coupling.json 서술로만 확인했다.
- **root r28 배정 기록:** herdr·root 메시지 쪽은 보지 않았다.
- **실행 단계 일부:** `tools/run.py`의 archive·overlay 구성 코드와 mutant 적용 경로는 정독하지 않았다. summary.json의 overlay hash만 대조했다.
