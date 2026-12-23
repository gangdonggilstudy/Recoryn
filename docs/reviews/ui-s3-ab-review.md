# UI-S3-AB 세션 패널·녹음 조작 S3 묶음 검토

main.py·content.py에 남아 있던 S3 여섯 건을 한 단위로 고친다. (1) 선택한 세션이 삭제되면 패널을 끄고 details를 비운다(OBS-G12C-R2-3). (2) 세션이 없을 때 요약 영역이 요약을 권하지 않는다(OBS-G12C-R2-1). (3) 내용 패널 slot의 `OSError`·`sqlite3.Error` 읽기 실패가 excepthook까지 새지 않고 패널 안에서 처리된다(OBS-G12C-1). (4) 상태 읽기에 실패한 뒤 일시정지·재개를 누르면 조용히 돌아가지 않고 안내를 낸다(DEF-GS01-R9S). (5) 작업 중 epoch가 바뀌어도 녹음 시간 표시가 0으로 돌아가지 않는다(DEF-GS01-15a). (6) `LOCALAPPDATA`가 비어 있으면 라이브러리를 현재 폴더가 아닌 home 아래에 만든다(DEF-P03-1). main.py 변경은 G16 정책 블록 밖이다.

이 문서는 비작성자 검토 두 개를 바이트 그대로 싣는다(두 원문 모두 LF). 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-pb가 r1을 검토했다. CHANGES_REQUESTED, S3 1건(PB-01 같은 세션 읽기 실패 때 '표는 그 판 그대로'를 단언하지 않음)이다.
- 검토 R2: rcy-claude-pb가 r2를 재확인했다. ACCEPTABLE이다.
- r3는 G-P16b-2와 떼어 main 위로 다시 맞춘 판이다. 오케스트레이터가 r3의 main.py 변경 줄(+37/−6, 빈 줄 2 포함)이 r2와 같고 content.py·시험 3파일·g12 문서가 r2 bytes와 같음을 기계로 확인했다. 그래서 R2 판정이 r3에 이어진다. `ui-s3-ab-cases.md`는 기준 줄과 r3 재실행 결과만 바뀌었고, 공개 문서 검토가 r3 실행 기록과 대조했다.
- 아래 작성자 증거의 `r3/report.md`·`r2/report.md`(G-P16b-2)는 HEAVY 결과 절을 덧붙인 판이다. 덧붙이기 전 판은 각각 `3efd8934…`·`5ef095dc…`이다.
- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행: 새 57행(BASE 실패 51), 관련 UI 15모듈 LF·CRLF, 변이 38, 그리고 G-P16b-2 r2와 묶은 tree에서 `tests/ui` 전체 LF·CRLF 4,334/4,334다. 전체 suite는 이 commit의 CI가 맡는다.

- 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1): `build/ui-s3-ab/review-pb-r1/report.md` SHA256 `f80660774468ec6be32b7f1b3c463893620b461e651e32c87f12b46141a4794a`.
- 검토 R2(rcy-claude-pb, r2 대상, ACCEPTABLE): `build/ui-s3-ab/review-pb-r2/report.md` SHA256 `4befc180e11f919405dcdc269173447bedf0a5f8763640d472ef11c6ae218afa`.
- 작성자 증거와 판정: `build/ui-s3-ab/report.md` `07ce024f309eece41478373fef721c2f8ba75abdead0c09f94779f1335bf8b4f`, `build/ui-s3-ab/r2/report.md` `e4b68cf897ebfa424c46c106197645818e29923bb69f373cd7887c518d150aab`, `build/ui-s3-ab/r3/report.md` `a69f30422e766d41a8b74cdbda9969abbcdb5eb803818886ce1543de7d6557e6`, `build/ui-s3-ab/seal-addenda.md` `cb4a3224be8d52d2cfc2d676df3fcbcf4431f142a9bca2876fe5737e50d235bb`, `build/ui-s3-ab/heavy/README.md` `b015614b0fa3d1d2cc6d54693264d94c150a5333913b1fde303631a07011bc51`, `build/ui-s3-a/case-space.md` `0142ca045554ebc07b559606f8e4372f0dc3a41583cc7744faad2eb0e0a6c4ba`, `build/ui-s3-b/case-space.md` `8bab4d53ffbd80f0841ec0b4f813b7dc4173db3a01187e1b26156951017799a5`, `build/main-py-s3-memo/report.md` `cf73894835075a808d2e4914747c1e7d5be1252c949f26163b94b46e4946d37f`, `build/main-py-s3-memo/decisions-r1.json` `9d1a88d592d1ad16a96cbdfdd78e5b6ea9e24ef065796481a9d14467751aa954`, `build/main-py-s3-memo/decisions-r2.json` `0ad544e975c73a7d8e3b5071a010527f232e26ee49dff51157d546de24bbbf04`, `build/main-py-s3-memo/decisions-r3.json` `05f751b2f44e4c610688e4026d1cbcf3df6fdb62ed4a11c21cd87723d37d6fca`, `build/main-py-s3-memo/decisions-r4.json` `005e64d2198b8a6cc30b570b7ef5f9f33d923a19ef0129b959cd9b553c096338`.
- 사례 문서 `g12-basis-a11y-cases.md`는 N-GUARD-T 한 줄만 고쳤다. OBS-G12C-1로 `sqlite3.Error`·`OSError`가 패널 집합에 들어가 그 행의 주입 형이 일반 `ValueError`로 바뀌었기 때문이다. 나머지 줄은 부모 commit과 같다. `ui-s3-ab-cases.md`는 새 문서다.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/ui/main.py `c4f4e2ddc37a664b8213fad833b5f23bbf2335f9fcf99a1e9e33178f4bf8f067`
  - src/recoryn/ui/content.py `be20ccb4c821c3cf9210d754abe27a97bb1625f6fe0bd6c324b2cc1edf2135d9`
  - tests/ui/test_ui_s3a_ui.py `e2ab87263100ef06f1b7a1bc3c3ad93d95b519562e3204a04c7c442f58689a70`
  - tests/ui/test_ui_s3b_ui.py `4c8e70b02a5b95822146a553b3f3b1377676ddbc0b2473b35a9edd3cd5e50b44`
  - tests/ui/test_content_deletion_slots_ui.py `3ff209412fc2aedb6d61db3d40fc747ab62e9cc1439cfb5bf2a1bcf396b5b51e`
  - docs/testing/g12-basis-a11y-cases.md `aa3019de2d1ab8f64f498e8836fd1c05531deb99a501d19f858d19662ebbc81d`
  - docs/testing/ui-s3-ab-cases.md `555887937582085b68f07503d55abf22ae0cc5c5a5d9d62f0168ae7357835016`

## 검토 R1(rcy-claude-pb, r1 대상, CHANGES_REQUESTED S3 1) 원문

CHANGES_REQUESTED

# UI-S3-AB 비작성자 검토 r1(pB)

- **배정:** root r128. 작성자 rcy-claude-p8, 검토 rcy-claude-pb(작성자 아님). 자기 최종 승인 아님.
- **대상:** `build/ui-s3-ab/` report `07ce024f309eece4` REVIEW_READY, 추록 `seal-addenda.md` `cb4a3224`
- **근거:**
  - 봉인 A `build/ui-s3-a/case-space.md` `0142ca04`, 봉인 B `build/ui-s3-b/case-space.md` `8bab4d53`
  - 판정 `build/main-py-s3-memo/decisions-r1.json` `9d1a88d5`, `decisions-r2.json` `0ad544e9`
  - GS-P10 `decisions-r1.json` D-2 (A), 계약 r2 §7, p9 R1 §3
- **BASE:** ad4a7b1 + OBS-AIB-01 r4(`ai_bridge.py` `8d6c811c`, `content.py` `7cb35dd0`) + G-P16b-2 r1(`main.py` `2dcb9cdc`, 짝 시험 `test_device_policy_ui.py` `c716d989`, 추록 AB-1)
  - `9e6543f`에서 `ai_bridge.py`·`content.py`가 위 bytes와 같은지 따로 확인했다.
- **후보 sha256 앞 16:**

  | 파일 | sha |
  |---|---|
  | `main.py` | `007a8646e77f5b55` |
  | `content.py` | `be20ccb4c821c3cf` |
  | `test_ui_s3a_ui.py` | `99ab7f5c6548b8f2` |
  | `test_ui_s3b_ui.py` | `4c8e70b02a5b9582` |
  | `test_content_deletion_slots_ui.py` | `3ff209412fc2aedb` |

## 0. 판정 요지

- **S3 1건(PB-01):** 봉인 A §3.3 LC 행의 기대 "표는 그 판 그대로"를 시험이 단언하지 않는다.
  - 같은 세션에서 새 두 형(`OSError`·`sqlite3.Error`)일 때만 표를 비우는 변이 PB-LCCLEAR2가 관련 3모듈 94행을 모두 통과해 살아남았다.
- **그 밖:**
  - 여섯 결함 수정은 봉인 §1과 같다.
  - `main.py` hunk 13개는 모두 G-P16b-2 정책 hunk 밖이다.
  - 명시 판정이 없던 결정 7건은 모두 타당하다.
  - 변이 표본 15개(비정상 종료했던 7개 모두 포함)는 작성자 기록과 같은 행에서 죽었다.
  - oracle은 독립이다.
- **관찰 5건(차단 아님):** §5

## 1. 결함별 대조(후보 diff ↔ 봉인 §1)

| 결함 | 후보 | 봉인과 같은가 | 행(BASE → 후보) |
|---|---|---|---|
| 삭제 완료 뒤 패널(OBS-G12C-R2-3) | `_session_selected`: `changed`이고 None이면 `_disable_panel(reset=True)`, `_selection_shown = None`, `_set_selection_details("")`(선택 소유 쓰기). None → None은 그대로 | 같음. `_disable_panel(reset=True)`에 D-S3A-4 (a) 두 줄 추가 | R23-01·02·03·06 FAIL → PASS. R23-04·05 PASS 유지 |
| 무세션 요약 권유(OBS-G12C-R2-1) | `_show_summary(None)`: key `(view_generation, None, no_session)`, 세션 None이면 `_NO_SESSION_TEXT` | 같음. 패널 생성 때는 `_show_summary`를 부르지 않아 시작 상태가 바뀌지 않음을 확인 | R21-01~04·06 FAIL → PASS. R21-05 PASS 유지 |
| OBS-G12C-1 excepthook | `_UNREADABLE_ERRORS`에 `OSError`·`sqlite3.Error` 추가. literal 다섯 자리(N·CC·SC1·SS·CL)는 상수 사용(SS는 `AttributeError`·`TypeError` 유지). `_unreadable_reason`은 두 형을 code 검사 **앞에서** "unreadable"로 보냄 | 같음. `content.py`에 literal 예외 tuple이 남아 있지 않음(0). `load`는 같은 except 갈래라 `_load_refused`도 같이 섬. 집합 밖 형은 그대로 새어 나감(MG-10은 OUTSIDE 행이 잡음) | G1 24행 FAIL → PASS |
| 읽기 실패 뒤 일시정지·재개 안내(DEF-GS01-R9S) | 메모리 모드가 셋 밖이면 `self._announce(_PAUSE_UNKNOWN)` 뒤 return | 같음. 작업 시작 0, warning은 `_announce` 규칙(알림 우선)을 따름 | R9S 8행 FAIL → PASS |
| busy 중 epoch 변경 시간 표시(DEF-GS01-15a) | 캐시 key가 다르면 같은 세션의 `_captured_shown`을 하한으로 쓰고 새 key로 캐시. 매 숫자 tick에 `_captured_shown` 갱신. 비busy tick은 `chunks`로 정확값을 다시 계산 | 같음. "확인 불가" tick은 `_captured_shown`을 건드리지 않음. 세션이 다르면 `{}`(L13) | 15A-01·02·03·05·06 FAIL → PASS. 15A-04 PASS |
| 빈 LOCALAPPDATA root(DEF-P03-1) | `_default_root(environ)`: `base`가 참일 때만 `Path(base)`, 아니면 `Path.home()`. `run()`이 이것을 부름 | 같음. GUI 대체값(`~/Recoryn`) 불변 | P03-01~04 FAIL → PASS. 05·06 PASS |
| GPB-R1-08 | `_recording_live`의 except가 `_SAFE_READ_ERRORS` | 같음(동작 같음) | R108-01 FAIL → PASS |

- **15a 하한의 방향:** 하한(직전 표시 = 봉인 합 + 그때까지 끝 epoch 수락분)은 busy 뒤 정확값(봉인 합 + 끝 epoch 봉인분 + 새 수락분)을 넘지 않는다. 끝 epoch 봉인분이 수락분 이상이기 때문이다. 그래서 표시는 줄어들지 않는다.
  - 예외는 저장 실패로 수락분이 봉인되지 못한 경우다. 그때는 저장 오류 알림이 따로 뜬다[추론, 실행 0].
- **GS-P10 D-2 (A)의 조건 셋(p9 R1 §3, 계약 r2 §7):** 셋 다 충족한다.
  - ① 자리: decisions-r1의 순서 G-P16b-2 → B → OBS-AIB-01 → A → GS-P09 안이다.
  - ② 구동: 신호·클릭·보류된 완료 콜백을 `deliver`로 넘긴다. LS 행 끝의 tick 1회는 "같은 화면 1회" 보조 단언일 뿐이다.
  - ③ 단언: `_unreadable`을 부르는 갈래는 일반 문구를 손 literal로 단언한다. 부르지 않는 다섯 갈래는 각자 원래 동작을 단언한다.

## 2. `main.py` hunk 위치

- **방법:** difflib(n=0)로 계산했다.
  - ad4a7b1 → `2dcb9cdc`가 G-P16b-2 정책 hunk다.
  - `2dcb9cdc` → `007a8646`이 이 단위의 hunk다.
- **이 단위(2dcb9cdc 줄):** 9, 69, 253, 610, 702, 895, 945, 1705, 1706, 1709, 1710, 1781, 1784-1786
- **정책:** 14-15, 122-126, 128-130, 134, 137-169, 261-266, 454-455, 1558-1572, 1575, 1580-1581, 1584-1594, 1740-1743
- **결과:** 겹침 0. 가장 가까운 것은 9행과 정책 14행으로 5줄 떨어져 있다(추록 AB-4와 같음). G-P16b-2 r2에 다시 맞출 때는 9행 import(`Mapping`)를 먼저 보면 된다.

## 3. 명시 판정이 없던 결정 7건

| 결정 | 적용 | 의견 |
|---|---|---|
| D-S3A-1 (A) | 요약 영역도 `_NO_SESSION_TEXT` | 타당하다. 새 문구가 0이고 decisions-r3 규칙과 같다. 같은 문장이 두 번 보이는 것은 봉인이 밝힌 비용이다 |
| D-S3A-2 (A) | 무선택 details = 빈 글 | 타당하다. 선택 없이 시작한 상태와 같다. R23-04가 시작 상태 불변을 지킨다 |
| D-S3A-3 (A) | G-P12c N-GUARD의 주입 형을 `ValueError`로 | **필요하고 타당하다.** 옛 N-GUARD(sqlite3)를 후보에서 돌리면 실패한다(`cand-old-nguard`: `'load-raised'`가 없고 events는 `['load:t', 'ai_status', 'load-end']`). 새 형으로 바꾼 행은 BASE·후보 모두 PASS다(관련 5모듈 495 BASE·후보). sqlite3 선택 경로는 LS-SQL이 새 기대로 고정한다. 공유 파일 두 곳(시험 1곳, g12 문서 1줄)만 바뀌었고, diff로 확인했다 |
| D-S3A-4 (a) | `candidate_info` 비우기 + `select_summary_button` 비활성 | 타당하다. 다만 버튼 줄은 잡는 행이 없다(관찰 PB-O1) |
| D-S3A-4 (b) | OBS-S3A-2 기록만 | 타당하다. "세션 None" 규칙으로 닫히지 않는다. owner 지정은 남는다(PB-O5) |
| D-S3B-1 | 제안 문구 | 타당하다. 결과 영역에 닫힌 안내를 쓰고, 사용자가 할 일(새로고침)을 적는다 |
| D-S3B-2 (A) | 하한 이어받기 | 타당하다. (B) 멈추기보다 정보가 많다. §1에서 본 대로 하한은 정확값을 넘지 않는다 |
| D-S3B-3 | GPB-R1-08 포함 | 타당하다. 동작이 같은 상수 정리이고 AST 행 1개가 지킨다 |

## 4. 독립 재현

### 4.1 도구

- **위치:** `review-pb-r1/tools/`. 실행은 한 번에 시험 프로세스 1개이고, 실행마다 L34를 확인했다(RAM 10.8 GB 안팎).

  | 파일 | sha | 하는 일 |
  |---|---|---|
  | `build_tree.py` | `3f7bacbb` | `git -c core.autocrlf=false archive ad4a7b1` → 덮을 파일 8개의 sha 단언 → 후보 덮기 → 변이 정확 치환(1회 단언) → `.py`의 CR 0 단언 → CRLF 변환 |
  | `run.sh` | `ba64d4f8` | L34 단언, import 출처 단언, `-W error::ResourceWarning`, junit 기록 |
  | `own_mutants.py` | `692e1ee8` | 제 변이 4개 |
  | `mut.sh` | `436ec272` | 변이 첫 묶음 |
  | `mut2.sh` | `2283c46b` | 변이 둘째 묶음 |
  | `junit.py` | `e6daea0c` | junit 요약 |

- **변이 정의:** 작성자의 `work/mutants.py`에서 치환 문자열만 데이터로 읽었다. tree 조립과 실행은 이 도구로 따로 했다.

### 4.2 결과

| 실행 | 결과 | 기록 |
|---|---|---|
| BASE 새 57행 + census 2 | FAIL 51 / PASS 8. PASS는 census 2와 R23-04, R23-05, R21-05, 15A-04, P03-05, P03-06(봉인의 PASS 행과 같음) | `runs/base-new` |
| 후보 LF / CRLF | 59/59 / 59/59. CRLF tree의 줄바꿈 수 확인: main 1821/1821, content 1167/1167, s3a 589/589 | `runs/cand-new`, `cand-new-crlf` |
| 관련 5모듈(G-P12c, OBS-AIB-01, GS-P01b, X1 tick, device policy) | 후보 LF 495, 후보 CRLF 495, BASE LF 495 | `runs/cand-rel-*`, `base-rel-lf` |
| 옛 N-GUARD(ad4a7b1 시험 파일)를 후보에서 | 1 failed(G12C-N-GUARD-T) / 46 passed | `runs/cand-old-nguard` |
| 후보, 5모듈 한 프로세스(작성자 첫 변이 루프와 같은 구성) | 210 passed, 비정상 종료 0 | `runs/cand-combo` |
| ruff check / format --check(5파일) | 통과 / 통과 | — |

- mypy는 다시 돌리지 않았다(작성자 101파일 0).

### 4.3 변이 표본

- 작성자 정의 15개(38개 중)와 제 변이 4개를 돌렸다. 묶음별 프로세스 실행이고, 결합 실행 2회는 따로 적었다. 기록은 `runs/mutants.txt`, `runs/mutants2.txt`다.

| 변이 | 돌린 모듈 | 죽인 행 | 작성자 기록과 |
|---|---|---|---|
| MG-1 | s3a | G1 24행 전부 | 같음(A-5: 11자리 모두) |
| MG-2 | s3a | `*-SQL` 11행 + V-REAL + V-CLS = 13 | 같음 |
| MG-3 | s3a | `*-OS` 11행 | 같음 |
| MG-5 / MG-6 | s3a | CC 2행 / SC1 2행 | 같음 |
| MG-10 | G-P12c + s3a | G12C-A-OUTSIDE, C2-OUTSIDE, N-GUARD-T, S3A-R21-03 | 같음 |
| MG-11 | s3a | LC 2행 | 같음 |
| MG-9 | s3a | V-CLS | 같음 |
| MA-4 | s3a | R23-04 | 같음(A-11 보강 뒤) |
| MC-1 | s3a | R23-01·02·03·06, R21-01~04 | 같음 |
| MQ-2(G-P12c 재확인) | G-P12c | N-PANEL만(N-DELETE-T는 더 잡지 않음) | 같음 |
| M15-2 | s3b + GS-P01b L | 15A-02, L06, L11 | 같음(B-6) |
| M15-4 | s3b + GS-P01b L | L13(실제 값 `mic 0.06초`) | 같음(B-5) |
| M15-6 | s3b | 15A-03, 15A-05 | 같음 |
| MR9-4 | s3b | R9S-08 | 같음 |
| **PB-NOCACHE**(제 것: 하한을 새 key로 캐시하지 않음) | s3b + GS-P01b L | 15A-02 | — |
| **PB-BTN**(제 것: reset의 버튼 줄 삭제) | s3a | **생존**(37 passed) | 추록 A-4와 같음 → PB-O1 |
| **PB-LCCLEAR**(제 것: 같은 세션·새 형에서도 `_show_unavailable`) | s3a + G-P12c + OBS-AIB-01 | LS-OS, LS-SQL만(뒤 tick이 화면을 다시 만들어 두 번째 알림). **LC 행은 잡지 못함** | — |
| **PB-LCCLEAR2**(제 것: 같은 세션·새 형에서 표만 비움) | s3a + G-P12c + OBS-AIB-01 | **생존**(94 passed) | → PB-01 |

## 5. 지적과 관찰

### PB-01(S3, 수정 요청): LC 행이 봉인 기대 "표는 그 판 그대로"를 단언하지 않는다

- **봉인:** A §3.3 LC 행의 기대는 "`status` == 일반, **표는 그 판 그대로**. 알림 일반 1건. 주입을 걷고 `panel.load(a)` 한 번 더 → `status`가 주입 전 값으로 돌아옴"이다.
- **시험:** `test_ui_s3a_ui.py`의 `g1_panel` LC 갈래는 status·알림·다시 그리기만 본다. 표·판(`view(panel)`)은 보지 않는다.
- **결과:** 같은 세션에서 `OSError`·`sqlite3.Error`일 때만 표를 비우는 변이가 살아남는다(PB-LCCLEAR2, s3a·G-P12c·OBS-AIB-01 94 passed).
  - 도메인 거부(G-P12c 같은 세션 행)는 형이 달라 이 변이에 닿지 않는다.
  - LS 행은 새 세션이라 표가 원래 0행이다.
  - 그래서 이 형별 결함을 잡을 수 있는 행은 LC 두 행뿐이다. 봉인이 자리 × 형 22행을 줄이지 않은 이유("한 자리·한 형만 빠뜨리는 결함도 잡기 위해")와 같은 경우다.
- **고칠 것(제안):**
  - LC 갈래에서 `deliver` 전에 `before_view = view(panel)`을 잡는다.
  - 실패 직후 `view(panel) == before_view`를 단언한다(세션, 판, 표 행 수, 판 목록, index).
  - 같은 자리의 PB-LCCLEAR2가 죽는지 실행으로 보인다.
- 제품 변경은 필요 없다. 후보 제품은 같은 세션 거부에서 표를 건드리지 않는다.

### 관찰(차단 아님)

- **PB-O1 D-S3A-4 (a)의 버튼 줄:**
  - `select_summary_button.setEnabled(False)`를 지워도 잡는 행이 없다(PB-BTN 생존, 추록 A-4와 같음). reset 전에 버튼이 켜진 행이 없어서 `not isEnabledTo(panel)` 단언이 비어 있다.
  - 패널이 꺼진 동안 버튼은 어차피 쓸 수 없다. 패널을 다시 켜는 길은 `selection` → `load` → `_show_candidate`에서 버튼 값을 다시 정한다. 그래서 사용자에게 보이는 차이는 없을 것으로 본다(등가에 가까운 변이)[추론].
  - 제안: 사례 문서에 "방어 줄, 관찰 가능한 차이 없음"으로 적는다. 또는 후보를 열람해 버튼이 켜진 뒤 삭제하는 단언을 R23-01에 붙인다.
- **PB-O2 결합 실행 비정상 종료(추록 A-12):**
  - 재현 결과:
    - 실패 행이 많은 변이를 5모듈 한 프로세스로 돌리면 2/2 재현됐다. MG-1, MG-2 모두 exit 139, "Fatal Python error: Aborted" + "access violation"이었다.
    - 모듈별 프로세스로 돌린 변이 실행 19회(같은 MG-1·MG-2 포함)는 0이었다.
    - 변이 없는 후보 결합 실행은 0(210 passed)이었다.
  - 스택:
    - MG-1에서 주 스레드는 s3b `rigs` 정리 중이었다(`closeEvent` → `operation` → `_update_controls` → `_recording_live` → `Library.get_session` → `_live`, `_mutex` 보유). 종료 작업 스레드는 `get_session`의 `with self._mutex`에서 기다렸다. 그래서 SQLite 동시 사용은 아니다.
    - MG-2에서 주 스레드는 **"Garbage-collecting"** 중이었다(GS-P01b `Rigs.release` → `wait`).
  - 해석:
    - 실패한 시험이 남긴 객체(pytest 실패 보고의 frame, 새어 나간 예외의 traceback)가 뒤 시험에서 GC로 정리된다. 그때 Qt 객체나 thread가 엉뚱한 맥락에서 파괴되는 것으로 보인다[추론].
    - 이 단위의 제품 결함은 아니다. 영향은 실패가 있을 때 행별 결과를 잃는 것뿐이다. exit가 0이 아니므로 실패가 가려지지는 않는다.
  - 제안: UI 시험 고정물의 teardown 위생(정리 뒤 `gc.collect()`와 이벤트 처리 등)을 별도 항목으로 둘지 root가 정한다. HEAVY 전체 실행에서도 지켜본다.
- **PB-O3 봉인 공통 단언의 일부 생략:**
  - 창 행(LS·N)은 `raw_content` 불변을 보지 않는다(패널 행은 `world.raw()`로 본다).
  - "녹음 사실 불변"은 이 고정물에 녹음이 없어 비어 있다.
  - E 행의 "편집 trigger 복원"은 `_edit_pending is False`로 대신했다.
  - 위험이 낮아 차단하지 않는다. PB-01을 고칠 때 LS·N에도 `raw` 단언을 붙이면 좋다.
- **PB-O4 R23-04의 손 literal(추록 A-11):**
  - `panel.isEnabled()`를 손 literal로 단언하면 "시작 때 패널이 켜져 있음"에 묶인다. 봉인은 다른 단위가 바꿀 수 있다며 이것을 피하려 했다.
  - 봉인 §1의 "None → None은 지금과 같다(시작 상태 불변)"가 근거이고, MA-4를 잡는 데 필요하므로 받아들일 만하다.
  - 시작 상태를 바꾸는 후속 단위는 이 행을 고쳐야 한다는 사실을 사례 문서에 한 줄 적기를 권한다.
- **PB-O5 남은 관찰의 owner:** 다음 둘은 이 단위 밖으로 남는다. root가 owner를 정할 필요가 있다.
  - OBS-S3A-2(거부된 새 세션의 요약 권유, D-S3A-4 (b))
  - OBS-S3B-1(공백·상대 경로 `LOCALAPPDATA`, 세 진입점)

## 6. oracle 독립

- 기대 문구는 모두 시험 안의 손 literal이다. 제품 상수(`_NO_SESSION_TEXT`·`_UNREADABLE_TEXT`·`_PAUSE_UNKNOWN`·`_SAFE_READ_ERRORS` 등)를 import해 기대를 만들지 않는다(grep 확인).
  - `main_module._default_root`는 대상 함수 호출이다.
  - R108의 `_SAFE_READ_ERRORS`는 AST 이름 비교다.
- excepthook은 시험이 바꾼 hook으로 센다(`slot_errors`, `reported`).
- 알림은 announcer sink, 쓰기 0은 읽기 전용 SQLite(`world.raw()`)로 본다.
- 수락 시간은 손 계산(480/48,000 = 0.01초, 441/44,100 = 0.01초)이다.
- 경로는 tmp home·cwd로 손으로 만들었다.
- 순서는 Event·`pump`·`wait`로 만들고 sleep은 쓰지 않는다.

## 7. 미검증

- `tests/ui` 전체·a11y 전체 LF·CRLF(HEAVY 대기열)
- 변이 38개 중 23개는 다시 돌리지 않았다(작성자 기록만 봄).
- mypy 재실행
- G-P16b-2 r2·OBS-AIB-01 공개본 위의 재정렬(decisions-r2: gate 전)
- 실제 GUI·화면 낭독기, Windows 실장비
- §1의 15a 하한 방향 중 저장 실패의 경우는 추론이다.

## 검토 R2(rcy-claude-pb, r2 대상, ACCEPTABLE) 원문

ACCEPTABLE

# UI-S3-AB r2 재확인(pB)

- **배정:** root r131. 작성자 rcy-claude-p8, 재확인 rcy-claude-pb(작성자 아님). 자기 최종 승인 아님.
- **대상:** `build/ui-s3-ab/r2/` report `e4b68cf897ebfa42` REVIEW_READY
- **근거:** pB R1 `build/ui-s3-ab/review-pb-r1/report.md` `f8066077`(PB-01), 판정 `build/main-py-s3-memo/decisions-r3.json` `05f751b2`
- **판정:** OPEN 0. PB-01은 닫혔다. PB-O1 문장은 판정 문구와 같다.

## 1. 제품 bytes와 BASE

- **r1 대비 바뀐 파일:** 두 개다(sha256 앞 16).
  - `tests/ui/test_ui_s3a_ui.py`: `99ab7f5c` → `e2ab8726`
  - `docs/testing/ui-s3-ab-cases.md`: `1edd5202` → `563b1b16`
- **그대로인 파일:** 나머지 5개는 r1과 bytes가 같다.

  | 파일 | sha |
  |---|---|
  | `main.py` | `007a8646` |
  | `content.py` | `be20ccb4` |
  | `test_ui_s3b_ui.py` | `4c8e70b0` |
  | `test_content_deletion_slots_ui.py` | `3ff20941` |
  | `g12-basis-a11y-cases.md` | `aa3019de` |

  제품 변경은 0이다.
- **candidate.diff:** `f0bf3a01`. 순수 BASE tree(아래)에 `git -c core.autocrlf=false apply`하면 7파일이 모두 r2 후보와 같다(`cmp`).
  - 순수 BASE tree는 ad4a7b1 archive + r4 `ai_bridge.py`·`content.py` + G-P16b-2 r1 `main.py`·`test_device_policy_ui.py`다.
- **CR:** 바뀐 두 파일과 diff 모두 0이다.
- **main 44fa342(OBS-AIB-01 공개):**
  - `ai_bridge.py`·`content.py`·`main.py`·`test_obs_aib_01_ui.py`가 `9e6543f`와 bytes가 같다.
  - `git diff 9e6543f 44fa342 -- src tests`도 비어 있다.
  - 그래서 r2의 BASE는 공개 main 위에서도 바뀌지 않는다. G-P16b-2 r2 재정렬은 남는다.

## 2. PB-01: LC 갈래

- **diff(+6줄):**
  - 보류된 `done`을 꺼낸 직후, `deliver` 전에 `lc_view = view(panel)`을 잡는다.
  - 선행 조건 `session == "v"`, `rows == len(SEGMENTS)`(1)를 확인한다.
  - 실패 직후 `assert view(panel) == lc_view`를 단언한다. `view`는 G-P12c 시험 helper이고, 세션·보던 판·표 행 수·판 목록(이름·id)·index를 담는다.
  - 판정 decisions-r3 PB-01의 다섯 항목과 같다. 다른 행과 단언은 바뀌지 않았다.
- **oracle:**
  - 기대값은 실패 전 같은 패널의 관찰값이다. 제품 상수나 함수로 만들지 않는다.
  - `len(SEGMENTS)`는 고정물 데이터다.
- **단언 위치:** `world.slot_errors`·`raw` 단언 뒤, status 단언 앞이다. BASE에서는 그보다 앞의 excepthook 단언에서 먼저 실패하므로 BASE 예상(FAIL)은 바뀌지 않는다.

## 3. 재현(검토 도구, 시험 프로세스 1개씩)

### 3.1 도구

- **위치:** `review-pb-r2/tools/`. R1 도구에서 경로와 기대 hash만 r2로 바꿨다.

  | 파일 | sha | 하는 일 |
  |---|---|---|
  | `build_tree.py` | `ffbf1aec` | archive → 덮을 파일 sha 단언 → 변이 1회 치환 → CR 0 단언 → CRLF 변환. `pure` 종류 추가 |
  | `run.sh` | `2a66b5ab` | L34 단언(RAM 10.66 GB / 커밋 6.25 GB, 대기 0), import 출처 단언, `-W error::ResourceWarning` |

- **변이 정의:** PB-LCCLEAR2는 R1 `review-pb-r1/tools/own_mutants.py`(`692e1ee8`) 그대로다.

### 3.2 결과

| 실행 | 결과 | 기록 |
|---|---|---|
| BASE `test_ui_s3a_ui.py` | 33 failed / 4 passed. PASS는 census, R23-04, R23-05, R21-05(r1·봉인과 같음) | `runs/base-s3a` |
| 후보 LF | 37 passed | `runs/cand-s3a-lf` |
| 후보 CRLF | 37 passed. `.py` 247개 CRLF, s3a 595/595 | `runs/cand-s3a-crlf` |
| **PB-LCCLEAR2 + r2 시험** | **2 failed / 35 passed: LC-OS, LC-SQL.** 실패 줄은 새 단언 `view(panel) == lc_view`이고, 차이는 `{'rows': 0} != {'rows': 1}`다 → KILLED | `runs/mut-PB-LCCLEAR2` |
| ruff check / format --check(바뀐 시험) | 통과 / 통과 | — |

- R1에서 같은 변이는 r1 시험과 G-P12c·OBS-AIB-01을 합친 94행에서 살아남았다. 이번에는 LC 두 행이 잡는다.

## 4. PB-O1 사례 문서 문장

- 새 절 "행이 고정하지 않는 줄과 행의 전제"에 다음을 적었다.
  - "reset의 `select_summary_button` 비활성(D-S3A-4 (a)): 방어 줄이다. 관찰 가능한 차이가 없다."
  - 근거 둘: PB-BTN 생존, 패널을 다시 켜는 길(`selection` → `load` → `_show_candidate`)이 버튼 값을 다시 정함
- decisions-r3 PB-O1의 첫째 안(방어 줄로 기록)과 같다. 내용도 R1 관찰과 맞다.
- 같은 절에 PB-O4(R23-04 시작 상태의 전제)도 한 줄 있다.
- **다른 변경:**
  - G1 행 설명에 LC 기대 한 구절을 더했다.
  - 변이 표 제목이 "작성자 38 + 검토 pB 1"로 바뀌고 PB-LCCLEAR2 줄이 더해졌다.
  - 실행 범위 문장이 더해졌다.
  - 실행 기록과 맞는다.

## 5. 남은 것(차단 아님)

- **PB-O2:** 판정대로 기록만 한다.
- **PB-O3:** 창 행의 `raw` 단언 등은 판정에 없어 그대로다. 위험이 낮다(R1 의견 유지).
- **PB-O5:** OBS-S3A-2·OBS-S3B-1의 owner는 root 몫이다.
- **미검증:**
  - `tests/ui` 전체·a11y 전체 LF·CRLF(HEAVY 대기열)
  - G-P16b-2 r2 위 재정렬
  - 변이 38개 재실행(제품 무변경이고, 바뀐 것은 단언 추가뿐이다)
  - 원격 CI, 실제 GUI·화면 낭독기, Windows 실장비
