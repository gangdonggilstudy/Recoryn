ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. root 판정은 `build/gs-p03-contract/decisions-r5.json`이다.

# GS-P03 계약 r4 비작성자 재확인(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. r1 작성자 rcy-claude-pb도, r2~r4 작성자 rcy-claude-p9도 아니다. 같은 모델 사이의 검토이며(D06 예외), 인간 전문가나 Windows 실장비 검증을 대체하지 않는다.
- **기준.** main `9b7ad0a`(HEAD 확인). 작업 트리에는 미추적 문서 4개만 있다(시작 snapshot과 같다).
- **읽기만 했다.**
  - pytest·probe·변이 실행은 0이다. 제품 코드 import도 0이다.
  - 제품·시험·문서 쓰기, Git 쓰기, herdr, 네트워크, 자동 메모리 쓰기는 0이다. 이 보고서 파일 쓰기는 하네스가 거부했다.
  - 실행한 것은 두 가지다. `work/case-ids.json`을 표준 라이브러리로 다시 센 `python -I -c`(r3 JSON과의 차집합 포함)와 sha256·CR 바이트 계산이다.
  - 그 밖에는 `sed`·`grep`·`git diff`·`git show`로 읽기만 했다.
- **입력 hash.** 재계산했고 r4 `report.md` §6과 모두 일치한다. 모든 파일이 LF이고 CR은 0이다.
  - `contract.md` `3702cc7c…d073`(47829 B), `cases.md` `ffe6cc40…374f`(33653 B), `response.md` `41a4985c…1008`(4969 B)
  - `report.md` `e9e64b0e…c399`(첫 줄 `DRAFT_READY`)
  - `work/case_ids.py` `02366d80…b43b`, `work/case-ids.json` `6909ff5d…7df5`, `work/edit_contract.py` `5c61dd1f…fe5f`, `work/edit_cases.py` `25f81758…ad37`
  - `decisions-r2.json` `357b6ab4…765e`, `decisions-r3.json` `a873f6fe…b820`, `decisions-r4.json` `151ff5d1…a0a8`
  - 이전 재검토 `r3-review-root/report.md` `43bcd764…20b2`(decisions-r4 `input`과 일치)
- **수정 적용.** 두 수정 스크립트는 r3 hash를 검사하고(`edit_contract.py:88`, `edit_cases.py:71`), 수정마다 정확히 1회 일치하는지 검사하며(`:91`, `:74`), CR이 없는지 확인한다(`:94`, `:77`). r3→r4 `diff`로 바뀐 곳을 모두 대조했다.

표의 행 번호는 r4 `contract.md`(C)·`cases.md`(K) 기준이다. 코드 행 번호는 `9b7ad0a` 기준이다.
- `git diff --stat ddbb909 9b7ad0a`는 11파일이다. 이 가운데 `cli.py`·`content/store.py`·`storage/library.py`·`tests/unit/test_content.py`는 bytes가 같다.
- `schema.py`의 첫 hunk는 `:87`이다. 그래서 r4가 새로 인용한 `:57`과 `:922-926`은 그대로다.

## 1. r3 재검토 항목 상태(decisions-r4 기준)

| 항목 | decisions-r4 요구 | 상태 | 근거(file:line) |
| --- | --- | --- | --- |
| S2-N1 [c] MB-11 등가 하위 변이 | 옵션 1. MB-11을 "삭제 계열 catch-all의 `code` 키 누락"으로 좁힌다(LISTD·RETRY가 죽임). 함수 바꿔치기는 canary 입력 아래 등가(정적 검토). C-C2에 관측 조건. b/c 행 불변 | **CLOSED** | K:484 MB-11 좁힘, K:486 등가(양방향)와 정적 검토, C:318 관측 조건. b 52·c 10 불변(`case-ids.json`, r3와의 차집합은 TV 2뿐). 코드로 다시 확인했다. `TypeError(canary)`가 들어가면 `_error_code`는 KeyError도 StateConflict도 아니므로 `:117` `"STORAGE_ERROR"`다. `_deletion_error_code`는 인자가 1개라 `code=canary`이고, `_DELETION_CODES`(`cli.py:120-127`)에도 identifier 문구(`:135`)에도 없으므로 `:137` `"STORAGE_ERROR"`다. 분기는 `cli.py:467-472`다. 좁힌 MB-11은 LISTD·RETRY의 키 집합 기대(K:466)로 죽는다 |
| S3-N1 [a] 삭제 완료 KeyError | ⓐ §1.1 기록, ⓑ TR-03·04 의도 대기, ⓒ `EXPORT_FAILED` 문구는 보존 단정 금지, KeyError → `EXPORT_FAILED` 유지 | **CLOSED**(표기 잔여 S3-R4-4) | ⓐ C:78. `library.py:3921` `DELETE FROM sessions`, `schema.py:57` CASCADE, FK ON(`store.py:292`·`library.py:295`), `store.py:449-450` KeyError가 `:454` `_live`보다 먼저다. 시험 `test_content.py:178-183`, 범위 초안 `scope-draft.md:50`. ⓑ K:238(열린 ChunkWriter, 선례 `test_content.py:170-175`가 맞다), K:240, K:243. 즉시 완료 조건은 `library.py:3329` docstring "remove media when no owner remains"와 맞다. ⓒ C:260, K:266, 선택 MA-29(K:327). 매핑 유지는 C:269. 문구 체계는 G-P12c `decisions-r2.json:6` P7 "fourth generic wording"(후보 `content.py:49` "unreadable")과 맞다 |
| S3-N2 [a] 계층 | `export_target`은 PySide6가 없다. worker는 read·recheck callable을 받아 닫힌 실패 종류를 돌려준다. content.py가 code·문구로 매핑하고 `_DELETED_CODES`를 재사용한다. TA-01은 실패 종류를 본다. G-P14b가 CLI에서 import 가능 | **CLOSED**(잔여 S3-R4-2·R4-3) | C:196-197, C:202, C:219 C-A4 ③·⑦, C:222 C-A7, C:263 실패 종류와 매핑, C:265-266 분류는 content.py, K:214-221(TA-01 `READ_REFUSED`), C:327 G-P14b. 계층 사실은 §3에서 확인했다 |
| S3-N3 [a] TP-14·16 UI 행 | UI 2행(a 59, 합 121) | **CLOSED**(잔여 S3-R4-1) | K:17, K:99, K:156-157, K:92·K:207 표시 문장을 TV로 돌림, 선택 MA-30(K:328), `case-ids.json` a 59 |
| S3-N4 decisions-r3 동기화 | c 별도·G-P09b 전, G-P09b 회귀에 c 10행, DEF-P03-1 owner root·GS-P03b 뒤, a → GS-P09 확정, r3 문구 | **CLOSED**(cases 머리 잔여 S3-R4-5) | C:35, C:37, C:309, C:329("또는 병합"은 0, 문서 전체 grep), C:330(c 10행과 `cli.py:216` seam), C:337-341, C:325 "확정", C:183, C:350 "이 r4도". r4 report에 결정 요청 절이 없다 |
| S3-N5 [a] 표기 | 4건 | **CLOSED** | C:77 `args[0]`만 비교(후보 `:61`). C:266 상수만 재사용, `_unreadable_reason`(후보 `:58`)은 쓰지 않음, DHU 형 무관(`:62`). C:259·K:246 "같은 체계·같은 사실"(후보 `:47` 문구와 대조). C:233 `_mb_name`의 CON·PRN·AUX·NUL과 base 비교(`schema.py:924`) |

## 2. 분모·층·ID·변이 재계산

### 2.1 분모와 층

| 단위 | 산식(내 재계산) | 층 | 합 | r4 주장 |
| --- | --- | --- | ---: | --- |
| a | TF 15 + TP 20 + TL 2 + TA 9 + TR 5 + TU 2 + TD 1 + TW 3 + TV 2 | unit 31(TP·TL·TA) / UI 28 | 59 | 59, K:17·K:494·`case_ids.py` 단언과 일치 |
| b | CR 5 + CE 41(8×5 + KBI) + RE 6 | e2e 49 / ui 3(CR-04·05, RE-02) | 52 | 52, 일치 |
| c | CE-TYPE 10(8 + LISTD + RETRY) | e2e 10 | 10 | 10, 일치 |
| 합계 | | | **121** | decisions-r4 "a 59 / b 52 / c 10 = 121"과 일치 |

### 2.2 ID

- `python -I` 재계수 결과는 121개이고 중복은 0이다.
- 접두사는 단위와 맞다(`GSP03A`·`GSP03B`·`GSP03C`).
- 선택 확장(b +10)과 겹치는 ID는 0이다.
- r3 JSON 대비 추가는 `GSP03A-TV-01`·`TV-02`, 삭제는 0이다.
- K:104-157의 ID 표를 펼치면 59개이고 JSON과 같다.

### 2.3 변이(MB-11 좁힘 뒤)

- **a, MA-01~30(30개).**
  - 등가: 01·15(K:288)
  - 필수 17: 02~14, 16, 23~25(K:294-312)
  - 선택 11: 17~22, 26~30(K:316-328)
  - 중복과 누락은 0이다.
- **b.** 필수 5(MB-01·02·04·05·07), 선택 2(08·09)
- **c.**
  - 필수 3: MB-03, MB-06, 좁힌 MB-11
  - 선택 1: MB-10
  - 등가 하위 변이(바꿔치기 양방향)는 정적 검토다(K:486)
- MB-01~11은 모두 정의돼 있다. 필수 수 a 17 / b 5 / c 3은 r4 response §2와 같다.
- 좁힌 MB-11은 c 행으로 죽는다. 함수 선택은 이제 정적 검토 의무다. 그래서 GS-P03c 구현 검토 checklist에 그 항목이 들어가야 한다(K:486이 이미 적었다).
- 덧붙임: catch-all에서 code를 `"STORAGE_ERROR"` literal로 고정하는 변이도 같은 등가류다. 따로 셀 필요는 없다.

## 3. `export_target` 계층(PySide6 독립) 사실 확인

| 확인 | 결과 | 근거 |
| --- | --- | --- |
| 선택 의존 | 성립 | `pyproject.toml:12` `dependencies = []`, `:15` `desktop`=PySide6, `:16-20` `local-ai` |
| PySide6 top-level import 위치 | `src/recoryn/ui/` 아래뿐 | `ui/a11y.py:15-17`, `ai_bridge.py:15`, `content.py:16-18`, `main.py:14-16`, `models.py:11-12`, `power.py:15`, `privacy.py:18-19`, `tasks.py:8`. ui 밖의 ui import는 `cli.py:395`(gui 분기 안 지연 import) 하나다 |
| 제안 경로 `src/recoryn/app/export_target.py`(C:196)의 패키지 init | PySide6 없음 | `app/__init__.py:3`는 `app.recording`만 import한다. 그 모듈은 capture·domain·storage만 import한다(`recording.py:16-27`) |
| I5가 요구하는 재사용 import | PySide6 없음, local-ai 없음 | `storage/_safe.py:5-15`는 stdlib와 domain만 쓴다. `models/_artifact_io.py:14-31`은 stdlib, domain, providers, `_safe`, `.artifacts`를 쓴다. 이 import는 `models/__init__.py:3-18`(manager·resources, stdlib만)과 `providers/contracts.py:16` → `security/__init__.py:3-16`을 끌어온다. 모두 stdlib(`http.client`·`ctypes` 등)다. local-ai 패키지는 저장소 어디에도 정적 import 문이 없다(grep 0) |
| 드라이브 probe | 재사용 가능 | `DRIVE_ALLOWED` `_artifact_io.py:56`, `ArtifactIo.drive_type` `:98`, 선례 `local_path` `:213-230` |
| CLI 무네트워크 시험과의 관계 | 충돌 없음 | `tests/integration/test_network_boundary.py:12-70`은 import closure가 아니라 실행 중 `socket.*` audit 사건을 본다. import만으로는 사건이 0이다 |

- **결론.** C:202·C:327의 주장("G-P14b는 CLI에서 PySide6 없이 `export_target`을 import할 수 있다")은 HEAD 사실과 맞다. 단, 그 상태는 다음을 지킬 때만 유지된다.
  - export_target이 `recoryn.ui`(특히 `_DELETED_CODES`)를 import하지 않는다.
  - 분류를 content.py에 둔다(C:265).
- 이 불변식을 행이나 단언으로 지키는 장치는 아직 없다(S3-R4-2).
- 덧붙임: `_artifact_io`를 import하면 CLI import closure에 `recoryn.security` 전체(transport·gateway)가 들어온다. CLI는 이미 `cli.py:145`·`:440`에서 `recoryn.security`를 지연 import하므로 새 종류의 의존은 아니다. 지연 import로 둘지는 G-P14b가 정한다.

## 4. r4가 새로 넣은 내용의 사실 확인과 새 발견

### 4.1 사실 확인(OK)

| # | r4 주장(위치) | 판정 | 근거 |
| --- | --- | --- | --- |
| 1 | 삭제 완료 → CASCADE → `_live`보다 먼저 `KeyError(revision_id)`(C:78) | OK | `library.py:3921`, `schema.py:57`, `store.py:449-450`·`:454`, `test_content.py:178-183` |
| 2 | 열린 ChunkWriter → `deleted` False → `StateConflict`(C:78, K:238) | OK | `test_content.py:170-175` |
| 3 | 후보 `_DELETED_CODES` `:54`, `args[0]` `:61`, `_unreadable_reason` `:58`, DHU 형 무관 `:62`, history 문구 `:47`(C:77·C:259·C:266) | OK | `build/g-p12c/impl/candidate/src/recoryn/ui/content.py:44-68` |
| 4 | `content.py:16-18` PySide6, `pyproject.toml:15`(C:202) | OK | §3 |
| 5 | `_mb_name` 집합과 base 비교 `:924`(C:233) | OK | `schema.py:922-926`(9b7ad0a에서도 같은 행) |
| 6 | C-C2 관측 조건(C:318), 등가(K:486) | OK | §1 S2-N1 근거 |
| 7 | G-P09b 회귀에 c 10행, seam `cli.py:216`(C:330) | OK | `cli.py:216` `library.get_session` |
| 8 | TA 실패 종류와 content.py 매핑이 서로 맞음(C:219·C:263, K:217-220) | OK | TA-05는 `PUBLISH_EXISTS`에서 EXISTS로, TA-09는 `PLATFORM_UNSUPPORTED`에서 FAILED로 간다. C-A4 기대 열의 최종 code와 모순이 없다 |
| 9 | 필수 변이 검출 행이 실패 종류 전환 뒤에도 유효함(MA-05·06·07·08·13·24·25) | OK | MA-05는 `os.replace`면 DONE이 되어 TA-05 기대가 깨진다. MA-08·24·25는 UI 행(TR-03, TW-01, TR-05)이 본다 |

### 4.2 S3(5건): 구현 계약에서 보완하거나 문서를 맞춘다. 착수를 막지 않는다

**S3-R4-1 [a] TV 2행의 손 기대(oracle) 블록이 없다.**
- a.3(K:159-268)에는 TF·TP·TL·TA·TR·TU·TD·TW 절만 있다. TV 절은 없다.
- K:99와 K:207은 TV를 "표시 문구를 본다"고만 적었다.
- `case-space.md`의 독립 oracle 요구에 맞게 TV 절을 둔다. 다음 단언을 적는다.
  - content `status`가 그 code의 손 문구와 같다(INSIDE_LIBRARY·EXISTS).
  - `job_status`가 불변이다. "AI 작업 중단"·STT 준비 문구·canary가 0이다.
  - 대상 디렉터리 목록이 전후 같다.
  - TV-02는 기존 파일의 bytes·mtime이 불변이다.
  - TV-01은 라이브러리 원본이 불변이다.
  - 경로는 worker ①이 `TARGET_REFUSED`를 돌려주는 사전 판정 경로다(TW-03의 `PUBLISH_EXISTS`와 다른 매핑 경로).
- 참고(세지 않음): `EXPORT_TARGET_UNSAFE` 문구와 그 `TARGET_REFUSED` 매핑을 보는 UI 행은 여전히 0이다. decisions-r4가 TP-14·16의 2행으로 정한 범위이므로 열린 항목으로 세지 않는다. 다만 보안 검토 단위이므로, 구현 계약에서 TV 행 하나에 "code → 문구 표" 부수 단언을 두면 분모를 바꾸지 않고 닫힌다.

**S3-R4-2 [a] PySide6 독립(decisions-r4 S3-N2의 계층 불변식)을 지키는 단언이 없다.**
- K:221 "worker는 unit에서 PySide6 없이 import된다"는 사실 서술이다. 어느 행의 기대도 아니다.
- 시험 환경에는 desktop extra가 있다. 그래서 export_target이 `recoryn.ui.content`를 import하는 변이는 59행 모두에서 살아남는다.
- 구현 계약에서 TA 행 하나에 부수 단언을 둔다(분모 불변). 방법은 새 `python -I` 하위 프로세스에서 `sys.modules["PySide6"] = None`으로 막은 뒤 `import recoryn.app.export_target`이 성공하고, `recoryn.ui` 모듈이 0개인지 보는 것이다. 선례는 `tests/release/test_release.py:223`(`sys.modules[...] = None`, "Any application import must fail")이다. 선택 변이(예: "export_target이 `ui.content._DELETED_CODES`를 import")도 함께 둔다.

**S3-R4-3 [a] 닫힌 실패 종류(C:263)의 완전성과 worker 인터페이스 두 곳이 정해지지 않았다.**
- C-A8(C:223)은 "worker가 모든 실패를 잡는다"이고 C:263은 "닫힌" 집합이다. 그런데 다음 생산자는 종류가 정해져 있지 않다.
  - ⑦ 재확인 중 recheck callable 밖의 검사, 곧 대상·임시 `check_path`와 라이브러리 포함 검사(C:219)가 거부할 때. 가능한 갈래는 `TARGET_REFUSED`(UNSAFE·INSIDE)와 `IO_FAILED`다.
  - OSError가 아닌 예상 밖 예외(①~⑧ 안). 이것은 `IO_FAILED`로 접는지, 아니면 별도 종류를 두는지가 정해지지 않았다.
- read callable 시그니처도 정해지지 않았다. 형식은 worker ①의 C-A1 순서 6(C:236)이 정한다. 따라서 content.py가 감싸 넘기는 `store.export_transcript(revision_id, format)`(C:219 ③)는 worker가 정한 형식을 인자로 받아야 한다. 그러지 않으면 content.py가 C-A5를 다시 구현하게 되어 I5에 어긋난다.
- **요구.** 구현 계약에서 다음 두 가지를 고정한다.
  - 모든 예외가 정확히 한 종류로 가는 전사 표
  - callable 시그니처(read는 `(format) -> str`, recheck는 `() -> None` 등)
- C:263의 "이름은 구현 계약에서 고정한다" 범위 안이므로 S3로 둔다.

**S3-R4-4 [a] C:78 "`StateConflict(…deletion intent)`는 의도가 아직 대기 중일 때만 나온다"는 범위를 한정해야 사실이다.**
- 삭제가 끝난 뒤에도 `deleted_sessions` 행은 남는다(`DELETED_LOCAL`이 `_DELETION_STATUSES`에 있다, `library.py:146`). 그래서 `_writer_intent`가 True를 돌려준다(`:1041` `or row is not None`). 그 결과 **세션 기준 읽기**(`get_session`·`active_transcript` 등)는 삭제 완료 뒤에도 같은 `StateConflict`를 낸다(`:1139`). G-P12c 범위 초안 `scope-draft.md:47`도 이렇게 적었다.
- export 경로는 revision 기준 `_load`라서 KeyError가 먼저 난다. 그래서 그 경로에서만 "대기 중일 때만"이 참이다.
- C:74는 "`deleted_sessions` 행이나 journal 의도가 있으면" StateConflict라고 쓴다. 이 문장과 C:78을 함께 읽으면 서로 어긋나 보인다.
- **수정.** C:78에 "export의 revision 기준 읽기(`_load`)에서는"을 덧붙인다.
- 함께 고칠 것이 있다. C:76의 "세션이 없으면 `get_session`의 KeyError(`library.py:1290-1291`)"는 FK CASCADE 아래 export 경로에서 도달하지 않는다. revision 행이 먼저 없어지기 때문이다(r3 재검토 §3 #3 보충). 이 사실을 한 줄로 적는다.
- 행 기대(TR-03·04 대기 fixture, TW-01 KeyError)는 영향이 없다.

**S3-R4-5 [전 단위] cases.md 머리와 a.2 표의 동기화가 남았다.**
- K:1 제목이 "경우의 수 r3"이다.
- K:5 "행 수는 root 판정 r1·r2와 계약 r3 기준"이다. decisions-r3·r4와 계약 r4로 고친다.
- K:8 "작성: … r2·r3 rcy-claude-p9"에 r4가 없다.
- K:22 소제목이 "r2(112)에서 바뀐 수(+7)"이다. 그런데 아래 표(K:24-30)는 r4 +2 행까지 더해 +9이고, 112 + 9 = 121이다. 소제목을 "+9(r3 +7, r4 +2)"로 고친다.
- K:94 TA 가족 층 설명이 "결과 code·파일 시스템만 관측"이다. 이는 K:214 "닫힌 실패 종류"(S3-N2)와 어긋난다.
- (사소) r4 report.md는 §4 다음이 §6이다.

## 5. 단위 b: 영향 없음, 구현 착수 가능

- **행.** ID 52개가 r3와 같다(JSON 차집합 0).
- **문서 차이.** r3→r4 diff에서 계약 §5(C:272-299)와 cases b(K:330-441)는 hunk가 0이다. b에 닿는 변경은 순서 문장뿐이다(C:34·C:37·C:330). decisions-r4 `unit_b`와 맞다.
- **사실은 9b7ad0a에서도 성립한다.**
  - `cli.py`는 bytes가 같다. `_default_root` `:21`, parser default `:40`, `_output_directory` `:192-208`, `_export`·seam `:212`·`:216`, `:411-412`, `:461-474`.
  - `ui/main.py`는 +26행 밀렸다. `export_selected` `:1011`, `time_ns` `:1018`, `_export` 호출 `:1023`, `run` `:1534`, `Library(…defer_history=True)` `:1539`.
  - OBS1-FIX의 `MainWindow.operation` 변경(hunk `:457`·`:485`)은 Task 생성이나 `pool.start` 예외 때 busy를 되돌리는 실패 경로뿐이다. RE-02의 성공 경로와 CR-04·05(창 생성 전 `Library` spy)에는 영향이 없다.
- **조건.**
  - b 구현 계약에서 행 번호를 그때의 HEAD로 다시 고정한다(C:22가 이미 요구한다). C:93·C:100·C:280·C:283의 `ddbb909`·`main.py:985-1001` 표기가 그 대상이다.
  - 선행 "G-P09b 착수 전"은 공개 시점에 root가 확인한다. 나는 G-P09b 착수 여부를 배정표 `assignments.md:525` 문구 이상으로 확인하지 않았다.
- **결론.** b는 r4 DRAFT_READY 기준으로 구현을 시작해도 된다. 위 S3 5건은 모두 a·문서 표기라 b 행과 무관하다.

## 6. 미검증·한계

- 실행 0의 정적 검토다.
  - S2-N1의 등가는 `cli.py:108-137`·`:464-474`를 코드로 읽어 판단했다.
  - §3 계층 판단은 import 문을 grep·sed로 읽은 결과다. 실제 desktop 없는 설치에서 import해 보지 않았다.
  - 동적 import(`importlib`)로 끌어오는 모듈은 정적 읽기로 다 보지 못했을 수 있다.
- S3-R4-4의 세션 기준 StateConflict는 `library.py` 원문과 G-P12c 범위 초안으로 확인했다. 재현 실행은 0이다.
- G-P12c `_DELETED_CODES`·문구·`_unreadable_reason`은 미공개 후보 기준이다. GS-P03a 구현 계약에서 공개본으로 다시 고정한다(r4 report §3과 같다).
- r3의 미검증 목록(C:351-357)과 Windows 경로 해석·UNC anchor 추론은 그대로 유효하다.
