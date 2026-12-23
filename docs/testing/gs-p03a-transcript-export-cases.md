# GS-P03a 안전한 전사 export 경우의 수(G01BR-15)

- **상태:** 구현(기능·오류 수정) r3. 보안 관점 검토 R1의 지적을 r2에서 반영했고, 작성자 게이트와 HEAVY 변이를 통과했다. 보안 관점 재확인(r2, RECHECK_PASS)의 새 S3 G03AR2-RC-01에 따라 r3에서 별칭 설명만 좁혔다(주석·문서만).
- **작성:** 구현 rcy-claude-pb(root 배정 r71, HEAVY r75; r2는 r79, HEAVY r85; r3는 r91). 계약은 r1 pB, r2~r4 p9가 썼다. 같은 모델 사이의 작업이며(D06 예외), 인간 전문가나 실장비 검증을 대체하지 않는다.
- **근거:**
  - 계약 GS-P03 r4(`build/gs-p03-contract/r4/`, contract `3702cc7c…`, cases `ffe6cc40…`) 단위 a, 판정 decisions-r1~r5
  - 보안 관점 검토 R1(`build/gs-p03a/review-p8-r1/report.md` `d0b22cb9…`, CHANGES_REQUESTED S2 1 / S3 3)과 판정 `build/gs-p03a/decisions-r1.json` `fa3ba5cc…`
- **구현 계약과 봉인(코드보다 먼저):**
  - r1 `build/gs-p03a/case-space.md` `b6240cc5…`(2026-12-23T09:14:12Z, 후보 0파일)
  - r2 변경분 `build/gs-p03a/r2/case-space-r2.md` `dea7a18a…`(2026-12-23T11:07:13Z, 제품 변경 0 상태)
  - 이 문서는 그 요지와 결과다.
- **기준:** main `8a11ecf`. 공개 전 main `f1e08bf`에서도 신규 2모듈 74/74를 확인했다.

## 1. 바뀐 동작

| 항목 | 전(`content.py:1059-1079`) | 후 |
| --- | --- | --- |
| 대상 검증 | 없음. 고른 이름에 `open("x")`로 바로 쓴다 | 신규 `recoryn.app.export_target.judge`가 쓰기 없이 판정한다. 거부 code는 `EXPORT_TARGET_UNSAFE`·`_INSIDE_LIBRARY`·`_EXISTS`·`_UNSUPPORTED_FORMAT` |
| 라이브러리 안 | 검사 없음 | 두 겹으로 거부한다(r2, R1-01). ① 양쪽을 `realpath`로 펼친 뒤의 어휘 비교(8.3 짧은 이름·대소문자) ② 대상의 존재하는 조상 `(st_dev, st_ino)`와 라이브러리 root identity 비교(라이브러리 폴더나 그 조상을 거치는 별칭, 옮겨 온 폴더). file id가 없는 볼륨(`st_ino` 0)에서는 ②를 건너뛴다. 게시 직전 재확인(⑦′)도 판정 때 잡은 root identity로 같은 함수를 쓴다 |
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
  5. 라이브러리 안(두 겹)
  6. 형식
  7. 부모 디렉터리와 같은 이름
- **계층:** `export_target`은 PySide6와 `recoryn.ui`를 import하지 않는다. store 예외 분류는 content.py가 한다(G-P12c `_DELETED_CODES` 재사용, args 정확 일치).

**문구(손 표).** 남은 임시 파일이 있으면 **어느 결과든** 끝에 " · 남은 임시 파일: <이름>"을 붙인다(r2, R1-03 (A)).

| 결과 | content `status` |
| --- | --- |
| 완료 | 전사 내보내기를 완료했습니다. |
| EXISTS | 같은 이름의 파일이나 폴더가 있어 내보내지 않았습니다 · 다른 이름을 고르세요. |
| UNSAFE | 이 위치에는 내보낼 수 없습니다 · 네트워크·링크·장치 이름이 아닌 로컬 폴더에서 새 이름을 고르세요. |
| INSIDE_LIBRARY | 라이브러리 폴더 안에는 내보낼 수 없습니다 · 라이브러리 밖 폴더를 고르세요. |
| UNSUPPORTED_FORMAT | 지원하지 않는 형식입니다 · SRT·VTT·TXT·JSON 중 하나로 저장하세요. |
| SESSION_DELETED | 이 세션은 삭제됐거나 삭제가 진행 중이라 내보내지 않았습니다. |
| HISTORY_UNAVAILABLE | 삭제 이력을 확인할 수 없어 내보내지 않았습니다. |
| FAILED | 전사를 내보내지 못했습니다. |

## 2. 행(72 = unit 44 + UI 28, ID는 계약 r4 cases a.2와 r2 변경분)

| 가족 | 행 | 층·구동 |
| --- | ---: | --- |
| TF 형식 | 15 | UI. 실제 `ContentPanel.export`, `getSaveFileName` 대역, 동기 operation |
| TP 경로 거부 | 30 | unit, `judge`. 쓰기 0, I7 spy(UNC 인자 즉시 실패) |
| TL 허용 | 2 | unit, `export_file`(드라이브 2 주입, 일반 폴더) |
| TA 원자성 장애 | 12 | unit, `export_file` + `ExportIo` 장애 주입. 닫힌 실패 종류와 파일 시스템만 본다 |
| TR 시점·권위 | 5 | UI, hook barrier(dialog 중, ⑥ 뒤·⑦ 전) |
| TU 취소·busy | 2 | UI |
| TD dialog 인자 | 1 | UI, 인자 spy |
| TW 실제 operation | 3 | 실제 MainWindow의 `DesktopAI.operation`과 content panel. 가짜 CredentialVault |
| TV 거부 표시 | 2 | UI. TV-01에 결과 → 문구 표 전체 부수 단언(leftover 덧붙임 갈래 포함) |

**r2에서 더한 행(R1).**

| ID | 내용 |
| --- | --- |
| TP-21 | tmp 아래 긴 이름 라이브러리의 `sessions` 8.3 별칭(`GetShortPathNameW`). 기본 io와 file id 없는 io 모두 INSIDE, 쓰기 0. 별칭이 없는 볼륨에서만 UNVERIFIED skip |
| TP-22~30 | 장치 이름 표: `CLOCK$`, `CONIN$`, `CONOUT$`, `COM¹`, `LPT³`, `COM0`, `nul.txt`, `NUL .srt`, 확장자 없는 `COM1`. 모두 UNSAFE, lstat·stat·probe 0 |
| TA-10 | ⑦ 재확인 중 라이브러리 폴더가 대상 폴더 경로로 옮겨진다 → `TARGET_REFUSED(INSIDE_LIBRARY)`(identity 갈래만 잡는다) |
| TA-11 | 게시 장애 중 임시 이름 자리에 다른 파일이 생긴다 → `IO_FAILED`, leftover = 그 이름, 그 파일 bytes 불변 |
| TA-12 | ⑦ 재확인 중 임시에 hardlink가 생긴다 → `TARGET_REFUSED(UNSAFE)`, 최종 0 |
| TP-11(변경) | 권한이 없으면 OS 기본 디렉터리 symlink `C:\Users\All Users\Microsoft\<고유>.srt`로 판정만 한다. 이 PC에서 skip 0 |

- **기대:** 손 literal(srt·vtt·txt bytes, json 구조 oracle과 표준 라이브러리 재직렬화)과 손 문구다. 제품의 code 상수·장치 이름 집합·필터 표·`DRIVE_ALLOWED`·`_DELETED_CODES`·store 직렬화 함수는 기대를 만드는 데 쓰지 않는다.
- **TA-01 부수 단언(S3-R4-2):** `python -I` 하위 프로세스에서 PySide6를 막아도 import되고, `recoryn.ui` 모듈은 0이다.

## 3. 결과(작성자 게이트, 기준 `8a11ecf`)

| 게이트 | r1 | r2 |
| --- | --- | --- |
| BASE | 8a11ecf + 시험: unit 수집 오류, UI 18 FAIL / 10 PASS | r1 제품 + r2 시험: 74 node 중 3 FAIL(TP-21, TA-10, TV-01), 나머지 PASS(예상과 같음) |
| 신규 2모듈 LF 3회 / CRLF 1회 | 61 중 60 passed, 1 skipped(TP-11) | **74/74**(skip 0) |
| 관련 7모듈 LF / CRLF | 1,836 / 1,836 | **1,836 / 1,836** |
| main `f1e08bf` + 후보 LF | — | 74/74 |
| 정적(tree 안) | ruff·format·mypy(101) PASS | 같음 |
| 변이(HEAVY) | 27/27 KILLED(r75) | **33/33 KILLED**(r85, 필수 23/23 = r1 17 + r2 6, 선택 10/10) |

**r2 새 필수 변이.**

| ID | 결함 | 검출 행 |
| --- | --- | --- |
| MA-33 | identity 갈래 제거 | TA-10만 |
| MA-34 | realpath를 root에만(대상은 abspath) | TP-21만 |
| MA-35(MS-01) | 정리의 identity·일반 파일 확인 제거 | TA-11 |
| MA-36(MS-02) | ⑦′ check_path·포함 재검사 제거 | TA-10, TA-12 |
| MA-37(MS-03) | 장치 이름 합집합 축소 | TP-22~26 |
| MA-38 | leftover를 FAILED에만 | TV-01 |

- r1 필수 17과 선택 10의 검출 행은 r1 절과 같다. MA-03은 TP-21에서도, MA-04는 TP-11에서도 실패한다.
- MA-01·MA-15는 계약대로 등가다.

## 4. 남은 위험·미검증

- **잔여 경쟁:** `check_path`는 협력 프로세스 경계다. 같은 사용자 권한의 디렉터리 바꿔치기와, 재확인과 rename 사이의 짧은 창은 남는다(계약 S3-3, GD-P03-07 수용).
- **검토 관찰 O-1~O-5(판정 범위 밖, 반영 안 함):** O-1 rename 직전 임시 identity 재대조, O-2 정리의 예외 범위, O-3 결과 repr, O-4 import 범위, O-5 별칭 축 문서화. 처리 상태는 r2 보고에 있다.
- **실장비 관찰:** Qt 네이티브 dialog의 확장자 부착·덮어쓰기 질문 생략·짧은 이름 입력의 반환 형태, OneDrive 자리표시자, 볼륨 종류별 rename 의미와 file id 강도(FAT·exFAT·RAM disk)
- **별칭 범위(r3, G03AR2-RC-01):** identity 갈래는 라이브러리 폴더나 그 조상을 거치는 별칭과 옮겨 온 폴더를 잡는다. 라이브러리 아래 폴더의 DOS 장치 별칭은 realpath 펼침에 맡긴다(미실행).
- **라이브러리 아래 폴더를 가리키는 subst·DefineDosDevice 별칭(보안 재확인 r2의 경우 B):** 대상 경로가 라이브러리 폴더 이름을 지나지 않으므로 조상 identity로는 보이지 않는다. realpath(`GetFinalPathNameByHandle`)가 밑 볼륨 경로로 펼칠 때만 어휘 갈래가 거부한다. 전역 매핑을 바꾸는 시험이라 실행하지 않았고, 우회 실측도 없다. 어휘 갈래(양쪽 realpath)를 약하게 바꾸면 이 범위가 열린다.
- **G-P09a 유지보수 gate(GD-P03-12):** G-P09a가 공개되지 않아 사실로만 기록했다.
- **CI core 전체(CRLF checkout + coverage 예산):** root gate가 맡는다.
