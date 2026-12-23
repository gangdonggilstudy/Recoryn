# GS-P03a 안전한 전사 export 경우의 수(G01BR-15)

- **상태:** 구현(기능·오류 수정). 작성자 게이트와 HEAVY 변이를 통과했고, 보안 관점 비작성자 검토를 기다린다.
- **작성:** 구현 rcy-claude-pb(root 배정 r71, HEAVY r75). 계약은 r1 pB, r2~r4 p9가 썼다. 같은 모델 사이의 작업이며(D06 예외), 인간 전문가나 실장비 검증을 대체하지 않는다.
- **근거:** 계약 GS-P03 r4(`build/gs-p03-contract/r4/`, contract `3702cc7c…`, cases `ffe6cc40…`) 단위 a, 판정 decisions-r1~r5(r5 S3-R4-1~5)
- **구현 계약과 봉인:** `build/gs-p03a/case-space.md`(`b6240cc5…`)를 코드보다 먼저 봉인했다(2026-12-23T09:14:12Z, 후보 0파일). 이 문서는 그 요지와 결과다.
- **기준:** main `8a11ecf`

## 1. 바뀐 동작

| 항목 | 전(`content.py:1059-1079`) | 후 |
| --- | --- | --- |
| 대상 검증 | 없음. 고른 이름에 `open("x")`로 바로 쓴다 | 신규 `recoryn.app.export_target.judge`가 쓰기 없이 판정한다. 거부 code는 `EXPORT_TARGET_UNSAFE`·`_INSIDE_LIBRARY`·`_EXISTS`·`_UNSUPPORTED_FORMAT` |
| 기존 파일 | dialog의 덮어쓰기 확인 "예" 뒤 `FileExistsError`(AI 작업 중단 표시) | `DontConfirmOverwrite`로 묻지 않는다. 같은 이름(대소문자 무시)이면 거부하고, 사용자 파일은 bytes·mtime 불변이다. 기본 이름은 고유하다: `transcript-<session 12>-<revision 8>.srt` |
| 쓰기 | 최종 이름에 직접. 실패하면 부분 파일이 남는다 | 같은 폴더의 `.recoryn-export-<uuid>.tmp`를 `_safe.open_file`(O_EXCL, 확인)로 열어 `write_all`·`sync` → store 재확인 → 대상·임시 `check_path`와 라이브러리 재검사 → 대상이 있으면 실패하는 `os.rename`으로 게시. 실패하면 identity가 같은 자기 임시만 지우고, 못 지우면 이름을 알린다 |
| revision | dialog 뒤에 읽는다(비면 TypeError, 바뀌면 다른 bytes) | 클릭 시점의 id를 고정한다 |
| 실패 표시 | STT 준비 문구 또는 `job_status` "AI 작업 중단" | worker가 닫힌 결과를 돌려준다. content `status`에 고정 문구를 쓴다. `job_status` 불변, 예외 문자열·경로 0. 같은 세션 화면일 때만 쓴다 |
| busy | 아무 안내 없음 | "다른 AI 작업이 진행 중이라 내보내지 않았습니다 · 끝난 뒤 다시 내보내세요." |

- **판정 순서:**
  1. 문자열(UNC·`\\?\`·`\\.\`·비절대·ADS)
  2. 5′ 장치 이름·끝 점·끝 공백(문자열, 구현 해석 R-I1: I/O 앞)
  3. 드라이브 종류 `{2, 3, 6}`
  4. `check_path`(조상 링크·재분석·hardlink)
  5. 라이브러리 안
  6. 형식
  7. 부모 디렉터리와 같은 이름
- **계층:** `export_target`은 PySide6와 `recoryn.ui`를 import하지 않는다. store 예외의 분류는 content.py가 한다(G-P12c `_DELETED_CODES` 재사용, args 정확 일치).

**문구(손 표).**

| 결과 | content `status` |
| --- | --- |
| 완료 | 전사 내보내기를 완료했습니다. |
| EXISTS | 같은 이름의 파일이나 폴더가 있어 내보내지 않았습니다 · 다른 이름을 고르세요. |
| UNSAFE | 이 위치에는 내보낼 수 없습니다 · 네트워크·링크·장치 이름이 아닌 로컬 폴더에서 새 이름을 고르세요. |
| INSIDE_LIBRARY | 라이브러리 폴더 안에는 내보낼 수 없습니다 · 라이브러리 밖 폴더를 고르세요. |
| UNSUPPORTED_FORMAT | 지원하지 않는 형식입니다 · SRT·VTT·TXT·JSON 중 하나로 저장하세요. |
| SESSION_DELETED | 이 세션은 삭제됐거나 삭제가 진행 중이라 내보내지 않았습니다. |
| HISTORY_UNAVAILABLE | 삭제 이력을 확인할 수 없어 내보내지 않았습니다. |
| FAILED | 전사를 내보내지 못했습니다. (남은 임시가 있으면 " · 남은 임시 파일: <이름>") |

## 2. 행(59 = unit 31 + UI 28, ID는 계약 r4 cases a.2)

| 가족 | 행 | 층·구동 |
| --- | ---: | --- |
| TF 형식 | 15 | UI. 실제 `ContentPanel.export`, `getSaveFileName` 대역, 동기 operation |
| TP 경로 거부 | 20 | unit, `judge`. 쓰기 0, I7 spy(UNC 인자 즉시 실패) |
| TL 허용 | 2 | unit, `export_file`(드라이브 2 주입, 일반 폴더) |
| TA 원자성 장애 | 9 | unit, `export_file` + `ExportIo` 장애 주입. 닫힌 실패 종류와 파일 시스템만 본다 |
| TR 시점·권위 | 5 | UI, hook barrier(dialog 중, ⑥ 뒤·⑦ 전) |
| TU 취소·busy | 2 | UI |
| TD dialog 인자 | 1 | UI, 인자 spy |
| TW 실제 operation | 3 | 실제 MainWindow의 `DesktopAI.operation`과 content panel. 가짜 CredentialVault |
| TV 거부 표시 | 2 | UI. TV-01에 결과 → 문구 표 전체 부수 단언(S3-R4-1) |

- **기대:** 손 literal(srt·vtt·txt bytes, json 구조 oracle과 표준 라이브러리 재직렬화)과 손 문구다. 제품의 code 상수·장치 이름 집합·필터 표·`DRIVE_ALLOWED`·`_DELETED_CODES`·store 직렬화 함수는 기대를 만드는 데 쓰지 않는다.
- **TA-01 부수 단언(S3-R4-2):** `python -I` 하위 프로세스에서 `sys.modules["PySide6"] = None` 뒤 `import recoryn.app.export_target`이 성공하고, `recoryn.ui` 모듈이 0개다.
- **TR-03·04의 대기 삭제 의도:** claim된 reader Job으로 `delete_session`을 `DELETE_PENDING`에 둔다(G-P12c 선례).
- **TR-05:** 실제 `deletion-journal/.tmp-` 잔여를 둔다.
- **TW-01:** revision 행을 SQL로 지워 `KeyError`를 만든다.

## 3. 결과(작성자 게이트, 기준 `8a11ecf`)

- **실행 tree:** `git archive 8a11ecf`를 blob과 대조하고 후보를 얹었다.
- **실행기:** 부모가 제품을 import하지 않고, 정확 node 대조, 실행 전후 파일 불변, 소켓 audit 차단, `-W error::ResourceWarning`이다.
- **증거:** `build/gs-p03a/runs/<label>/`

| 게이트 | 결과 |
| --- | --- |
| BASE(8a11ecf + 시험 2파일, 제품 무변경) | unit 31: 수집 오류(`export_target` 없음). UI 28: 18 FAIL / 10 PASS(TF-01~08·14, TU-01: 현행 동작과 맞는 회귀 방어 행). 실측된 현행 결함: TR-02 `TypeError`, TR-01 다른 revision bytes, TV-01 라이브러리 안 쓰기와 "완료" 표시 |
| 신규 2모듈 LF 3회 / CRLF 1회 | 61 node 중 60 passed, 1 skipped(TP-11 조상 symlink: 권한 없음, **UNVERIFIED**) |
| 관련 7모듈 LF / CRLF | 1,836 / 1,836(`test_content`, `test_content_ui`, `test_content_deletion_slots_ui`, `test_basis_a11y_ui`, `test_ai_independent`, `test_basis_publication`, `test_basis_a11y_case_space`) |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS, `mypy src/recoryn scripts packaging` 101파일 0 |

**변이(HEAVY r75, 27개 순차, 신규 2모듈, 합계 230.5초).** 모두 KILLED이고, 각 변이는 손 표의 검출 행 전부에서 FAIL했다.

| 필수 17/17 KILLED | 검출 행 |
| --- | --- |
| MA-02 ADS | TP-06 |
| MA-03 라이브러리 포함 | TP-14·15 |
| MA-04 `check_path` | TP-12(·13) |
| MA-05 `os.replace` | TA-05, TW-03 |
| MA-06 최종 이름 직접 쓰기 | TA-03 |
| MA-07 정리 생략 | TA-03·04·05·06·08 |
| MA-08 재확인 생략 | TR-03 |
| MA-09 dialog 뒤 revision | TR-01·02 |
| MA-10 `DontConfirmOverwrite` | TD-01 |
| MA-11 필터 확장자 | TF-09~12 |
| MA-12 장치 이름 | TP-07 |
| MA-13 `str(error)` 표시 | TW-02 |
| MA-14 드라이브 종류 | TP-10 |
| MA-16 busy 안내 | TU-02 |
| MA-23 순서 1 전체 | TP-01~06 |
| MA-24 KeyError → 삭제 | TW-01 |
| MA-25 DHU 오분류 | TR-05 |

| 선택 10/10 KILLED | 검출 행 |
| --- | --- |
| MA-17 fsync | TA-04 |
| MA-18 끝 점·공백 | TP-08·09 |
| MA-20 win32 guard | TA-09 |
| MA-21 기본 이름 고정 | TD-01 |
| MA-22 개행 변환 | TF-01 등 |
| MA-26 알 수 없는 필터 | TF-15 |
| MA-27 표시 guard | TR-02 |
| MA-29 FAILED 보존 단정 | TW-01 |
| MA-30 INSIDE·EXISTS 문구 뒤바뀜 | TV-01·02 |
| MA-31 export_target이 ui.content import | TA-01 |

- **MA-31:** 프로세스 안에서는 순환 import가 성립해 다른 행이 모두 통과했다. PySide6 차단 하위 프로세스 단언만 이 변이를 잡았다.
- **등가:** MA-01·MA-15는 등가다(계약대로).

## 4. 남은 위험·미검증

- **잔여 경쟁:** `check_path`는 협력 프로세스 경계다. 같은 사용자 권한으로 디렉터리를 바꿔치기하는 경쟁과, 재확인과 rename 사이의 짧은 창은 남는다(계약 S3-3, GD-P03-07 수용). 보안 검토 대상이다.
- **실장비 관찰:**
  - Qt 네이티브 저장 dialog의 실제 확장자 부착과 덮어쓰기 질문 생략(`DontConfirmOverwrite`)
  - OneDrive 자리표시자 폴더의 reparse 노출
  - 볼륨 종류별 `os.rename`의 no-replace 의미
- **TP-11:** 조상 symlink는 이 PC에서 권한이 없어 UNVERIFIED다. 조상 junction(TP-12)은 검증했다.
- **G-P09a 유지보수 gate(GD-P03-12):** G-P09a가 공개되지 않아 사실로만 기록했다.
- **CI core 전체(CRLF checkout + coverage 예산):** root gate가 맡는다.
