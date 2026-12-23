REVIEW_READY — GS-P03a(안전한 전사 export, G01BR-15). 기준 main `8a11ecf`, 후보 5파일(제품 2, 시험 2, 사례 문서 1). 신규 59행이 LF 3회·CRLF 1회 모두 60 passed / 1 skipped(TP-11 symlink 권한 없음, UNVERIFIED)이고, 관련 7모듈 LF·CRLF 1,836/1,836이다. 정적 3종 PASS. HEAVY 변이 27/27 KILLED(필수 17/17, 선택 10/10), 모두 손 표의 검출 행에서 실패했다. 판정 r5의 S3-R4-1~5는 구현 계약에서 닫았다. 보안 관점 비작성자 검토가 필수다. 자기 최종 승인 아님.

# GS-P03a 구현 보고(구현 작성자 rcy-claude-pb)

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r71(구현), r75(HEAVY 승인, 요청서 `deb9dee0…`). pB는 GS-P03 계약 r1 작성자다. decisions-r5가 계약 작성자의 구현을 허용했다. 검토자는 root가 보안 관점 비작성자로 정한다 |
| 계약 | `build/gs-p03-contract/r4/` contract `3702cc7c…`, cases `ffe6cc40…` 단위 a. 판정 decisions-r1~r5(`ec2496a9…`) |
| BASE | main `8a11ecf`(G-P12c·GS-P03b·G11b 공개 뒤). 행 번호는 이 commit으로 다시 고정했다(case-space §0) |
| 경우의 수·구현 계약 | `case-space.md` `b6240cc5…`. 코드보다 먼저 봉인했다(`case-space-seal.txt`: 2026-12-23T09:14:12Z, 후보 0파일) |
| 하위 에이전트·Workflow | 0 |
| Git 쓰기 | 0 |

## 1. 후보(`candidate/`, sha256 LF)

| 파일 | bytes | sha256 | 내용 |
| --- | ---: | --- | --- |
| `src/recoryn/app/export_target.py`(신규) | 12702 | `cfa54bec69d0fe1a…` | `judge`(C-A1), `export_file`(C-A4 worker), `ExportIo`(기존 primitive 위임만), `ExportResult`와 닫힌 실패 종류 7개, `FILTERS`·`DIALOG_FILTER`·`default_name`, 장치 이름 합집합 상수 |
| `src/recoryn/ui/content.py` | 54135 | `42bb514715841fd2…` | `export()` 재작성(클릭 시점 고정, `DontConfirmOverwrite`, 고유 기본 이름, worker 위임, 같은 세션 화면일 때만 표시, busy 안내), `_EXPORT_TEXT` 손 문구, `_export_refusal`(args 정확 일치, G-P12c `_DELETED_CODES` 재사용), `_export_text`. 쓰지 않게 된 `Path` import 제거 |
| `tests/unit/test_gsp03a_export_target.py`(신규) | 13246 | `e2bd0674b11bc5fc…` | TP 20, TL 2, TA 9, census |
| `tests/ui/test_gsp03a_transcript_export_ui.py`(신규) | 23542 | `d69bf4a52a4a0467…` | TF 15, TR 5, TU 2, TD 1, TW 3, TV 2, census |
| `docs/testing/gs-p03a-transcript-export-cases.md`(신규) | 8962 | `1511a81588426c70…` | 바뀐 동작, 문구 표, 행, 결과, 남은 위험 |

- **바꾸지 않은 파일(계약 §4.1):** `ui/tasks.py`, `ui/ai_bridge.py`, `content/store.py`, `storage/_safe.py`, `models/_artifact_io.py`(import만), `cli.py`, `ui/main.py`

## 2. 판정 r5 S3-R4-1~5를 닫은 방법(case-space §1)

| ID | 처리 |
| --- | --- |
| S3-R4-1 | TV 기대 블록을 뒀다: 손 문구, `job_status` 불변, 폴더 목록 불변, TV-02 bytes·mtime, TV-01 라이브러리 원본(실제 녹음의 `audio.pcm`·`blocks.jsonl`). TV-01에 결과 → 문구 표 전체(16 갈래) 부수 단언을 뒀다. UNSAFE 문구도 여기서 고정된다 |
| S3-R4-2 | TA-01이 `python -I` 하위 프로세스에서 `sys.modules["PySide6"] = None`으로 막고 `import recoryn.app.export_target` 성공과 `recoryn.ui` 모듈 0을 단언한다. 선택 변이 MA-31(ui.content import)은 이 단언 **하나만** 잡았다(프로세스 안 순환 import는 조용히 성립) |
| S3-R4-3 | 예외 → 실패 종류 전사 표를 고정했다(case-space §1.4). ①·④~⑧의 예상 밖 예외는 `IO_FAILED`로 접는다. callable 서명은 `read(format) -> str`, `recheck() -> None`이다. 형식은 worker가 정해 read에 넘긴다(content.py는 형식을 다시 정하지 않음) |
| S3-R4-4 | C:78을 "export의 revision 기준 읽기(`_load`)에서는"으로 한정했다. C:76(`get_session` KeyError)은 FK CASCADE 아래 export 경로에서 도달하지 않음을 적었다 |
| S3-R4-5 | 분모 59(unit 31 / UI 28), 근거 decisions-r3·r4·r5, 작성 이력, +9(r3 +7, r4 +2), TA 층 = 닫힌 실패 종류로 동기화했다 |

## 3. 구현 해석(검토 요청)

| ID | 해석 | 이유와 영향 |
| --- | --- | --- |
| **R-I1** | 계약 판정 순서 5(장치 이름·끝 점·끝 공백)를 순서 1 바로 뒤(5′)로 옮겼다 | I/O가 없는 문자열 검사다. 장치 경로(`COM1.srt` 등)에 GetDriveType·lstat을 부르지 않게 한다. code는 같고, 라이브러리 안 장치 이름만 INSIDE 대신 UNSAFE가 된다(행 0). TP-07~09가 lstat·stat·probe 0을 단언한다 |
| R-I2 | `IO_FAILED`에도 원 예외 객체를 담는다(표시 안 함) | MA-13(`str(error)` 표시)이 TW-02 canary로 죽게 한다. 문자열 필드(`kind`·`code`·`leftover`)에는 예외 문자열이 들어가지 않는다 |
| R-I3 | 임시를 열다 `ValidationError`가 나면(`_safe.open_file`의 identity·check 실패) `TARGET_REFUSED(UNSAFE)`다. identity를 모르므로 남은 파일은 지우지 않고 이름만 알린다 | 남의 파일을 지우지 않는다(C-A4 정리 규칙) |
| R-I4 | TR-03·04의 대기 삭제 의도는 claim된 reader Job으로 만든다(G-P12c 선례) | 계약이 예로 든 열린 ChunkWriter와 같은 효과(`deleted` False) |
| R-I5 | 같은 이름 판정은 부모 목록의 `casefold` 비교와 대상 `lstat` 둘 다 쓴다 | 대소문자 구분 디렉터리에서도 대소문자만 다른 이름을 거부한다. 최종 권위는 여전히 no-replace rename이다 |

## 4. 게이트(시험 프로세스 한 번에 1개)

- **실행 tree:** `git archive 8a11ecf`(blob 대조)에 후보를 얹었다.
- **실행기:** `tools/runner.py` `c1447ef9…`. 제품을 import하지 않는 부모, 정확 node 대조, 실행 전후 파일 불변, 소켓 audit 차단, `-W error::ResourceWarning`, 메모리 gate다.
- **준비:** `tools/prepare.py` `57d69ae1…`

| 게이트 | 결과 |
| --- | --- |
| BASE `base-final`(시험 2파일만, 최종 시험 bytes) | unit 31: 수집 오류(`export_target` 없음). UI 28: 18 FAIL / 10 PASS. PASS는 TF-01~08·14와 TU-01(현행 동작과 맞는 회귀 방어 행)이다. 실측된 현행 결함: TR-02 `TypeError`(dialog 뒤 revision 읽기), TR-01 다른 revision bytes, TV-01 라이브러리 안에 쓰고 "완료" |
| `final-lf-1~3`, `final-crlf` | 각 61 node 중 60 passed, 1 skipped(TP-11) |
| `final5-lf`(사례 문서 포함 5파일) | 60 passed, 1 skipped |
| `final-related-lf` / `-crlf` | 1,836 / 1,836. 대상: `tests/unit/test_content.py`, `tests/ui/test_content_ui.py`·`test_content_deletion_slots_ui.py`·`test_basis_a11y_ui.py`, `tests/integration/test_ai_independent.py`·`test_basis_publication.py`, `tests/property/test_basis_a11y_case_space.py` |
| 정적(tree 안) | ruff check·format(변경 4파일) PASS, `mypy src/recoryn scripts packaging` 101파일 0 issue |
| 메모리 | 게이트 시작 RAM 13.9 GB, 커밋 여유 9.5 GB |

- **작성 중 고친 것:**
  - mypy가 `getattr(error, "args", ())`를 빈 tuple 형으로 추론해, 형을 명시했다. 그 뒤 게이트를 모두 다시 돌렸다(`final-*`). 앞의 `cand-*`·`related-*` 실행은 고치기 전 bytes다.
  - 시험 2파일의 import 정렬을 tree 기준으로 맞췄다(동작 동일).
  - `open_new` 실패 때 정리를 건너뛰던 초안을, 결과 변수 하나로 흐르게 고쳤다(R-I3).

## 5. 변이(HEAVY r75, `tools/mutants.py` `309488e6…`, `run_mutants.py` `96e41e7f…`)

- **방식:** 27개를 순차로 돌렸다. 변이마다 8a11ecf + 후보 + 변이 1개, 신규 2모듈, 한 프로세스다. 합계 wall 230.5초(7.1~10.9초).
- **판정:** 손 표 `DETECT`의 행이 모두 FAIL이면 KILLED다. 결과는 `runs/mutants-summary.json` `72cbee37…`다.

| 묶음 | 결과 |
| --- | --- |
| 필수 17 | **17/17 KILLED**: MA-02(TP-06), 03(TP-14·15), 04(TP-12·13), 05(TA-05, TW-03), 06(TA-03…), 07(TA-03~08…), 08(TR-03·TA-05), 09(TR-01·02), 10(TD-01), 11(TF-09~12), 12(TP-07), 13(TW-02…), 14(TP-10, TL-01·02), 16(TU-02), 23(TP-01~06), 24(TW-01, TV-01), 25(TR-05, TV-01) |
| 선택 10 | **10/10 KILLED**: MA-17(TA-04…), 18(TP-08·09), 20(TA-09), 21(TD-01), 22(TF 다수), 26(TF-15), 27(TR-02), 29(TW-01·02, TV-01), 30(TV-01·02, TW-03), 31(TA-01만) |

- MA-23은 순서 1 블록을 제품 원문에서 잘라 정의했다(백슬래시 이스케이프 오류 방지).
- MA-01·15는 계약대로 등가다.
- MA-19(대소문자 처리 제거)와 MA-28(임시 생성을 read 앞으로)은 정의하지 않았다. MA-19는 Windows lstat이 대소문자를 무시해 단일 치환으로 만들 수 없다. MA-28은 구조 변경이다.

## 6. 보안 검토에 넘기는 관점

- **경로 판정:**
  - UNC·`\\?\`·`\\.\`·ADS·장치 이름은 I/O 전에 거부한다.
  - 드라이브 종류는 로컬 mount table만 본다.
  - 조상 링크·재분석·hardlink는 `check_path`로 막는다.
  - 라이브러리 포함은 `normcase` + `commonpath`로 본다.
- **경쟁:**
  - 판정 → 임시(O_EXCL, open 전후 `check_path`, identity) → 재확인(store 권위 + 대상·임시 `check_path` + 라이브러리) → no-replace rename 순서다.
  - 남는 창: 같은 사용자 권한의 디렉터리 바꿔치기, 재확인과 rename 사이(계약 S3-3, GD-P03-07 수용)
- **노출:** 표시는 고정 문구뿐이다. 남은 임시는 파일 이름만 보인다. 결과의 문자열 필드에 예외 문자열이 없다. TW-02 canary, TA 결과 문자열 canary 0으로 확인했다.
- **정리:** 자기 임시만, identity가 같을 때만 지운다. 남의 파일은 지우지 않는다(TA-07).

## 7. 미검증·남은 것

- TP-11(조상 symlink)은 권한이 없어 UNVERIFIED다. junction(TP-12·13)은 검증했다.
- **실장비 관찰:** Qt 네이티브 dialog의 확장자 부착과 덮어쓰기 질문 생략, OneDrive 자리표시자, 볼륨 종류별 rename 의미
- G-P09a 유지보수 gate(GD-P03-12)는 G-P09a가 공개되지 않아 사실로만 기록했다.
- CI core 전체(CRLF checkout + coverage 예산)와 정확 tree QA는 root gate가 맡는다.
- **쓰기 범위:** `build/gs-p03a/`와 C: TEMP(`recoryn-pb-gsp03a`, 정리함)뿐이다. 공유 src/tests/docs, 배정표, Git, 자동 메모리에는 쓰지 않았다. 미추적 보류 4건은 그대로다.
