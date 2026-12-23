# GS-P03a 안전한 전사 export(G01BR-15) 보안 관점 검토

GS-P03 계약 r4의 단위 a다. 전사 export가 고른 경로에 바로 쓰던 것을, 신규 `recoryn.app.export_target`(PySide6 없음)이 쓰기 전에 판정하게 한다. UNC·장치 이름·링크·junction 조상을 거부하고, 라이브러리 안은 두 겹(양쪽 realpath 뒤 어휘 비교, 대상 조상의 file identity 비교)으로 거부하며, 같은 이름의 기존 파일은 묻지 않고 거부해 사용자 파일을 바꾸지 않는다. 쓰기는 같은 폴더의 임시 파일(O_EXCL)에 쓰고 sync한 뒤, 게시 직전 같은 판정으로 다시 확인하고 덮어쓰지 않는 이름 바꾸기로 게시한다. 남은 임시 파일 이름은 결과 문구에 붙인다. 실패는 닫힌 결과 문구로 content 상태에 표시하고, 예외 문자열·경로는 보이지 않는다. 원본 미디어와 라이브러리 원본, 녹음 경로는 바뀌지 않고 네트워크는 0이다. 행은 72개다.

이 문서는 두 비작성자 보안 관점 검토를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 검토 R1: rcy-claude-p8이 했다. CHANGES_REQUESTED이고 S2 1건(8.3 짧은 이름으로 라이브러리 포함 판정 우회, 실측)과 S3 3건이었다. 판정 decisions-r1이 identity 비교 추가와 행·변이를 요구했다.
- r2 재확인: p8이 main 1366de2에서 했다. RECHECK_PASS이고 S2와 S3가 모두 닫혔으며 보안 변이 9개가 모두 잡힌다. 새 S3 1건(identity 갈래가 덮는 별칭 범위를 넓게 적음)은 판정 decisions-r2에 따라 작성자 r3에서 주석·문서만 고쳤다.
- root는 r3의 `export_target.py`가 docstring을 뺀 AST로 r2와 같고, 나머지 코드·시험 3파일이 r2와 bytes가 같음을 기계적으로 확인했다.
- 구현 작성자는 rcy-claude-pb다(GS-P03 계약 r1 작성자이기도 하다). 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 인간 보안 전문가, subst·DOS 장치 별칭 실측, 실장비 검증을 대체하지 않는다.

- R1 원문: `build/gs-p03a/review-p8-r1/report.md`, raw SHA256 `d0b22cb9b0f54c8505136502f6b7c0f666111df552e5368f175a1d3bb2982759`.
- r2 재확인 원문: `build/gs-p03a/r2-recheck-p8/report.md`, raw SHA256 `bf108857f4a4899ec380d2473736e05be3776dcdfc0547ce7cbbabcfbca269aa`.
- 작성자 증거: `report.md` `bd575a6b9ba8a72937f91e5bc7c779068ebbd95deacb1ff315caffcf67112494`, `r2/report.md` `710af3348d4d8faa099215560e9f275bc32762a1314605a525411144f3bd0f0a`, `r3/report.md` `b053d275b867bc1490e9fa97c64bf2a91222fe131eecaae91ecf0b83cd9ae813`.
- 판정: `build/gs-p03a/decisions-r1.json` `fa3ba5ccd1194f7362ab54fdbc9845cee0a463ba4e16989f47967cfbf59e125a`, `decisions-r2.json` `c0fb965195f46868dc9ddace1d1a95b9ab53d67d7cbc1eb05a42d4e096aaef2b`, `build/gs-p03-contract/decisions-r5.json` `ec2496a9fbef896ff5c1c9f8940166e08a05a8e54f819b7b9257dd4ebdd42921`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/app/export_target.py `62395659d191de0005f00b4dccea24b5043859335d799c44b95dc688314699e5`
  - src/recoryn/ui/content.py `9f2decf804edb12e42a320b1030060d85231f1c893a611c4d299de0c32a83889`
  - tests/unit/test_gsp03a_export_target.py `dc3074f37c2d79cb9a4babe3ef9efc4ca6d21eb8708bb300af1b67a295654550`
  - tests/ui/test_gsp03a_transcript_export_ui.py `09ecef36d5c1d48212de24d7cb8599224efe606c90fe383fcb7904e6da471c91`
  - docs/testing/gs-p03a-transcript-export-cases.md `0b8e6c692839604cbc774efc223e33d98464a752fa80e18949c11f44c0044069`

## 검토 R1 원문

CHANGES_REQUESTED — GS-P03A-REVIEW-R1(보안 관점 비작성자) / OPEN S0 0 · S1 0 · S2 1 · S3 3. 8.3 짧은 이름으로 라이브러리 포함 판정을 우회해 라이브러리 안에 쓸 수 있다(실측). `deletion-journal`에 들어가면 라이브러리 전체 삭제 이력이 UNAVAILABLE이 된다(실측). 나머지 경로 판정·순서·노출·계층·네트워크는 계약대로다. 신규 2모듈 LF×2·CRLF 각 60 passed / 1 skipped 재현, 변이 9개 중 등가 1·생존 3. 검토자 판정이며 최종 승인 아님

# GS-P03a 비작성자 검토 R1(보안 관점, rcy-claude-p8)

## 0. 배정과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r77. 검토자 p8은 구현 작성자(pB)도 계약 작성자(pB r1, p9 r2~r4)도 아니다 |
| 대상 | `build/gs-p03a/` report `bd575a6b…`(REVIEW_READY), case-space `b6240cc5…`, 후보 5파일(아래 hash가 작성자 보고와 같음) |
| 기준 | 계약 `build/gs-p03-contract/r4/` contract `3702cc7c…`·cases `ffe6cc40…`의 단위 a, decisions-r5 `ec2496a9…`(S3-R4-1~5) |
| BASE | main `8a11ecf` |
| 하위 에이전트 | 1개(Agent, 정적 보안 검토, 파일 쓰기·시험 실행 0). 결론은 이 문서에서 직접 실측으로 다시 확인한 것만 판정에 썼다. 추론으로 남은 것은 [추론]이라고 적었다 |
| 쓰기 | `build/gs-p03a/review-p8-r1/`와 scratchpad뿐이다. Git 쓰기·공유 src/tests/docs·자동 메모리 쓰기는 0이다 |

후보 hash(sha256 앞 16): export_target `cfa54bec69d0fe1a`, content `42bb514715841fd2`, unit 시험 `e2bd0674b11bc5fc`, UI 시험 `d69bf4a52a4a0467`, 사례 문서 `1511a81588426c70`

## 1. 독립 재현(이 세션 실행, 기록 `runs/`)

- **실행 tree:**
  - `tree` = `git archive 8a11ecf`(autocrlf=false) + 후보 5파일
  - `crlf` = autocrlf=true archive + 후보 .py 4파일 CRLF(src·tests .py 238개 중 LF 전용 0)
- **실행기:** `work/run.sh`. 한 번에 시험 프로세스 1개, L34 확인(RAM 8.2 GB 안팎, 커밋 여유 4.6 GB 이상), `-W error::ResourceWarning`, TEMP는 scratchpad

| 실행 | 결과 |
|---|---|
| `lf-1`, `lf-2` | 각 60 passed, 1 skipped(TP-11) |
| `crlf-1` | 60 passed, 1 skipped(TP-11) |

## 2. 발견

### GSP03A-R1-01(S2) 라이브러리 포함 판정이 대상 쪽 경로를 정규화하지 않는다 — 8.3 짧은 이름 우회(I1, C-A1 순서 4, C-A4 ⑦′)

- **근거:**
  - `export_target.py:144-150` `_inside`는 root만 `resolve()`하고 대상은 `os.path.abspath`(어휘 처리)만 한다.
  - `abspath`는 8.3 짧은 이름을 펼치지 않는다. `ntpath.commonpath`는 대소문자는 무시하지만 `RECORY~1`과 `Recoryn Library Long Name`은 다른 성분으로 본다.
  - 같은 함수를 게시 직전 재확인(⑦′, `:309`)에서도 쓰므로 재확인도 같이 통과한다.
  - 계약 순서 4는 "`resolve` 뒤" 포함 검사다. CLI 선례 `_output_directory`(`cli.py:205-206`)도 양쪽을 `resolve()`한다.
- **실측 1(`work/probe_short_name.py` `7837bde0…`, `runs/probe-short-tree.txt`):**
  - 라이브러리 root를 `…\probe\Recoryn Library Long Name`으로 두고 `GetShortPathNameW`로 `sessions`의 짧은 이름 `…\RECORY~1\sessions`를 얻었다.
  - 긴 이름 대상: `EXPORT_TARGET_INSIDE_LIBRARY`(정상)
  - 짧은 이름 대상: `judge` **ACCEPTED**, `export_file` **DONE**, 라이브러리 `sessions` 안에 `short.srt`가 생겼다.
- **실측 2(영향, `work/probe_journal_impact.py` `a4a73fd2…`, `runs/probe-journal-tree.txt`):**
  - 실제 `Library`(긴 이름 폴더)와 세션 1개를 만들었다. export 전에는 `verify_deletion_history(fresh=True)` = READY였다.
  - `deletion-journal`의 짧은 이름으로 SRT를 export하자 결과는 DONE이었고, journal에 `transcript.srt`가 생겼다.
  - 새로 연 `Library`에서 `verify_deletion_history(fresh=True)`와 `deletion_history_status()`가 모두 `{UNAVAILABLE, DELETION_HISTORY_UNAVAILABLE}`이 됐다. `get_session`은 성공했다.
  - 원인은 journal 읽기가 `.json`이 아닌 항목을 `ValidationError("Unrecognized deletion history")`로 거부하는 것이다(`deletion_history.py:156-161`). 사용자가 파일을 직접 지울 때까지 라이브러리 전체 삭제 권위가 막힌다(G-P12c·GS-P01c의 DHU 체계로 표시됨).
- **덮어쓰기는 없다.** O_EXCL과 no-replace rename 덕분이다. 원본 미디어와 DB를 바꾸지는 않지만, I1의 "대상이 라이브러리 안이면 쓰기 전에 거부"가 깨지고 라이브러리 상태가 나빠진다.
- **도달성:**
  - 이 PC의 C:는 8.3 이름 생성이 켜져 있다(probe에서 짧은 이름이 실제로 생김).
  - 사용자 이름이나 라이브러리 경로 성분이 8자를 넘거나 공백이 있으면 별칭이 있다.
  - [추론] Qt 네이티브 dialog가 짧은 이름 입력을 긴 이름으로 바꿔 돌려주는지는 미검증이다. `export_target`은 PySide6 없는 CLI(G-P14b)의 재사용도 전제로 하므로, 문자열 입력 경로에서는 그대로 열린다.
  - [추론, 미실행] subst 드라이브와 DefineDosDevice 별칭도 `commonpath`의 드라이브 불일치(ValueError → "밖")로 같은 우회가 될 수 있다. 전역 드라이브 매핑을 바꾸는 시험이라 실행하지 않았다.
- **수정 제안(참고 probe로 확인):**
  - `_inside`의 대상 쪽을 존재하는 부모의 `realpath`로 펼친 뒤 비교한다. 예: `normcase(join(realpath(path.parent), path.name))`. root도 `realpath`로 펼친다.
  - 조상 링크는 순서 3에서 이미 거부됐고 UNC는 순서 1에서 걸러지므로, 펼치는 동안 네트워크 접근이나 링크 추종은 없다.
  - 대안은 대상의 존재하는 조상 `(st_dev, st_ino)`를 root identity와 비교하는 것이다. 8.3, subst, 대소문자 대응 차이를 모두 덮는다.
  - 참고 수정 tree(`fix`)에서 확인한 결과:
    - 짧은 이름 대상이 `INSIDE_LIBRARY`로 거부됐고 파일 0개(`runs/probe-short-fix.txt`)
    - journal probe는 READY 유지(`runs/probe-journal-fix.txt`)
    - 신규 2모듈은 60 passed / 1 skipped(`runs/fix-lf.log`)
    - 이 수정은 검토자 probe일 뿐 후보가 아니다.
- **시험 제안:** TP 행 "8.3 별칭 조상"을 더한다. tmp 아래 긴 이름 라이브러리를 두고 `GetShortPathNameW`로 별칭을 얻는다. 별칭이 긴 이름과 같으면(8.3 꺼진 볼륨) UNVERIFIED skip한다. 기대는 INSIDE이고 쓰기 0이다. ⑦′에도 같은 판정이 쓰이는지 TA 한 행으로 고정한다. 사례 문서의 분모와 변이 표도 함께 갱신한다.

### GSP03A-R1-02(S3) 보안 동작 세 곳을 고정하는 행이 없다(검토자 보안 변이 생존 3)

| 변이(`work/mutants_p8.py` `c67ad2d8…`) | 내용 | 결과 |
|---|---|---|
| MS-01 | `_cleanup`이 identity·일반 파일 확인 없이 임시 이름의 파일을 지움 | **생존**(60/1 skip) |
| MS-02 | ⑦′의 대상·임시 `check_path`와 라이브러리 재검사 제거 | **생존** |
| MS-03 | 장치 이름 합집합을 `CON PRN AUX NUL COM0-9 LPT0-9`로 축소(`CLOCK$ CONIN$ CONOUT$`·위첨자 COM/LPT 제거) | **생존** |

- MS-01: 작성자 보고 §6의 "남의 파일은 지우지 않는다(TA-07)"는 근거가 맞지 않다. TA-07은 `remove` 실패만 주입한다. 임시 이름 자리의 파일이 바뀐(identity 불일치) 경우는 어느 행도 만들지 않는다.
  - 제안: TA 행. 예를 들어 sync 고장 주입 때 임시를 지우고 같은 이름으로 다른 파일을 만든다. 그러면 결과는 IO_FAILED이고, leftover는 그 이름이며, 그 파일의 bytes는 그대로여야 한다.
- MS-02: 계약 C-A4 ⑦("대상·임시의 `check_path` + 라이브러리 포함 검사")를 판별하는 행이 없다.
  - 제안: recheck callable 안에서 임시를 hardlink로 만든다(`nlink` 2 → `check_path` 거부). 기대는 TARGET_REFUSED(UNSAFE), 최종 이름 0이다. 또는 io 주입으로 ⑦′ 호출을 단언한다.
- MS-03: TP-07은 `CON.srt` 한 갈래만 본다. 계약 C-A1 순서 5가 요구하는 "세 출처 합집합"은 상수 내용이 바뀌어도 시험이 모른다.
  - 제안: TP-07을 표로 늘린다. `CLOCK$`, `CONIN$`, `CONOUT$`, `COM¹`, `LPT³`, `COM0`, 소문자 `nul.txt`, `NUL .srt`, 확장자 없는 `COM1`을 넣고 모두 I/O 0이어야 한다.

### GSP03A-R1-03(S3) 남은 임시 파일 이름이 EXPORT_FAILED에서만 표시된다(R-I3 서술과 불일치)

- **실측(`work/probe_leftover.py` `b90f4f66…`, `runs/probe-leftover.txt`):** leftover가 있는 결과를 `_export_text`에 넣었다.
  - 이름이 **표시되지 않음:** TARGET_REFUSED(UNSAFE·INSIDE), PUBLISH_EXISTS, RECHECK_REFUSED의 삭제 의도·이력 불가
  - 이름이 표시됨: KeyError와 IO_FAILED(EXPORT_FAILED)
  - 원인은 `content.py:108-109`의 `code == "EXPORT_FAILED"` 조건이다.
- 계약 §4.3은 EXPORT_FAILED에만 덧붙이라고 적었으므로 계약 위반은 아니다. 그러나 다음 두 가지가 맞지 않는다.
  - R-I3(작성자 보고 §3)은 "남은 파일은 지우지 않고 이름만 알린다"고 서술하지만, 그 경로(TARGET_REFUSED UNSAFE)는 이름을 표시하지 않는다.
  - 삭제 의도로 게시를 거부했는데 정리가 실패하면(예: 백신이 파일을 잡고 있음), 사용자 폴더에 전사 전체 사본인 임시 파일이 조용히 남는다. 사용자는 "삭제 중" 문구만 본다. I6(삭제 권위)의 취지에 어긋난다.
- **제안(root 판정):**
  - (A) leftover가 있으면 모든 code에 이름을 덧붙인다(문구 표와 TV-01 갈래 추가).
  - 또는 (B) 현행을 수용하고 R-I3 서술과 사례 문서의 남은 위험에 "비 FAILED 결과의 leftover는 표시하지 않음"을 적는다.
  - 검토자는 (A)를 권한다.

### GSP03A-R1-04(S3) TP-11은 권한 없이 검증할 수 있다

- **실측(`work/probe_tp11.py` `abe36209…`, `runs/probe-tp11-*.txt`):**
  - Windows가 기본으로 둔 디렉터리 symlink `C:\Users\All Users`(→ `C:\ProgramData`) 아래의 `C:\Users\All Users\Microsoft\<고유 이름>.srt`를 `judge`에 넣었다.
  - 후보는 `EXPORT_TARGET_UNSAFE`, MA-04(`check_path` 제거) 변이는 **ACCEPTED**였다. `judge`는 쓰기를 하지 않으며, 실행 뒤 대상은 없다.
  - 부모(`…\Microsoft`)가 링크를 거친 실제 디렉터리이므로 순서 3만 거부할 수 있다. 부모를 `All Users` 자체로 두면 순서 7(부모 lstat가 디렉터리 아님)에서 UNSAFE가 나므로 판별하지 못한다. 이 함정은 피해야 한다.
- **의견:**
  - 위험은 낮다. `check_path`의 거부 조건은 `S_ISLNK or st_file_attributes & 0x400`(`_safe.py:126`)이다. Windows symlink는 둘 다 만족하고, 0x400 갈래는 TP-12(junction)가 이미 고정한다.
  - 그래도 UNVERIFIED를 남길 이유가 없다. TP-11에 "OS 기본 symlink로 판정만 하는 대체 경로"를 두고, 그 링크가 없거나 symlink가 아닐 때만 UNVERIFIED skip하도록 권한다.
  - `os.symlink` 생성 행은 개발자 모드나 권한이 있는 CI에서만 돈다. 이 PC는 개발자 모드가 꺼져 있다(하위 에이전트가 레지스트리 키가 없음을 확인).
  - 이 행은 차단 사유가 아니다.

## 3. 변이 표본(이 세션 실행, 신규 2모듈, 한 번에 1개)

| 변이 | 출처 | 실패 행 | 판정 |
|---|---|---|---|
| MA-03 포함 검사 제거 | 작성자 재현 | TP-14, TP-15 | KILLED(작성자 표와 같음) |
| MA-04 `check_path` 제거 | 작성자 재현 | TP-12, TP-13 | KILLED(같음) |
| MA-05 `os.rename` → `os.replace` | 작성자 재현 | TA-05, TW-03 | KILLED(같음) |
| MS-01 정리 identity 확인 제거 | 검토자 보안 | — | **생존**(R1-02) |
| MS-02 게시 직전 재검사 제거 | 검토자 보안 | — | **생존**(R1-02) |
| MS-03 장치 이름 합집합 축소 | 검토자 보안 | — | **생존**(R1-02) |
| MS-04 포함 비교에서 대상 `normcase` 제거 | 검토자 보안 | — | **등가.** `ntpath.commonpath`는 성분을 대소문자 무시로 비교하고 `paths[0]`(normcase된 root) 형태를 돌려준다(실측 `commonpath(['c:\lib\root','C:\LIB\Root\x.srt']) == 'c:\lib\root'`) |
| MS-05 leftover를 전체 경로로 | 검토자 보안(I4) | TA-07 | KILLED |
| MS-06 순서 1을 ADS 검사만 남김 | 검토자 보안(I7) | TP-01, TP-02, TP-03 | KILLED. TP-04·05(`\\?\`·`\\.\`)는 남은 ADS 검사(`C:`의 콜론)가 I/O 없이 거부한다 |

## 4. 보안 관점 점검표(root 지정 항목)

| 항목 | 판정 | 근거 |
|---|---|---|
| UNC·`\\?\`·`\\.\`·섞인 슬래시 | 문제 없음 | `:160` 접두와 `:163` drive 길이 검사가 겹친다. `\/srv/share`·`/\?\C:`·`\??\C:`도 drive 형태 또는 비절대로 I/O 없이 UNSAFE다(하위 에이전트 어휘 확인). TP-02~05가 probe 0을 단언하고, MS-06이 죽는다 |
| 상대 경로(드라이브 상대 `C:foo`, 루트 상대 `\foo`) | 문제 없음 | `is_absolute()` False → UNSAFE. TP-01 |
| ADS | 문제 없음 | `":" in text[2:]`가 부모 성분과 `::$DATA`까지 덮는다. TP-06, MA-02(작성자) |
| 장치 이름·끝 점·끝 공백 | 코드 문제 없음, 시험 부족 | 상수는 세 출처의 합집합이다(`:56-59`). base 계산은 `schema._mb_name`과 같다. 시험은 CON 한 갈래뿐이다(R1-02 MS-03). R-I1(I/O 전으로 이동)은 보안상 나아지므로 수용을 권한다 |
| junction·symlink·hardlink | 문제 없음 | `check_path` 재사용. TP-12·13 실측. symlink는 R1-04 대체 실측. 대상 hardlink는 존재 판정에서 EXISTS, 임시는 `nlink == 1` |
| 라이브러리 안·밖 | **결함** | 대소문자는 TP-15로 고정됐지만 8.3 별칭이 우회한다(R1-01) |
| 기존 파일·빈 디렉터리·대소문자만 다른 이름 | 문제 없음 | `casefold` 목록과 `lstat`. TP-16~18. 최종 권위는 no-replace rename(MA-05가 TA-05로 죽음) |
| 쓰기 전 재검사·TOCTOU | 순서는 계약대로, 시험 부족 | ①~⑧ 순서는 C-A4와 같다(하위 에이전트 줄 대조, 검토자 원문 확인). ⑦′ 판별 행 없음(R1-02 MS-02). 남는 창은 같은 사용자 권한의 바꿔치기뿐이다(계약 S3-3 수용 범위, 관찰 O-1) |
| 원본 미디어·라이브러리 원본 불변 | 덮어쓰기 없음, 포함 우회 있음 | 쓰기는 대상 부모의 임시와 rename뿐이다. TV-01이 `audio.pcm`·`blocks.jsonl` 불변을 단언한다. 그러나 R1-01로 라이브러리 안에 새 파일이 생길 수 있고, journal이면 DHU가 된다(실측) |
| 비밀·consent | 문제 없음(이 단위 범위) | export 내용은 `read` callable 결과뿐이다. 그 결과는 `store.export_transcript` → `store.transcript` → `_load`(hash 검증된 revision 본문 + `revision_type`)다(`store.py:1074-1091`, `:437-`). 비밀은 제품 불변식상 SQLite에 없다. 이 단위는 내용을 바꾸지 않는다. 본문 필드 감사는 범위 밖이다 |
| 네트워크 0 | 문제 없음 | 어휘 검사(순서 1·5′)가 모든 I/O보다 먼저다. probe는 로컬 mount table(`GetDriveTypeW`)이고, `check_path`는 위에서 아래로 lstat해 링크 조상에서 멈춘다. import는 관찰 O-4 |
| PySide6 없이 import(S3-R4-2) | 문제 없음 | 독립 실측(`runs/import-no-desktop.txt`): `sys.modules['PySide6']=None`, `-I`에서 import 성공, `recoryn.ui` 0, PySide6 미적재. TA-01 단언과 MA-31(작성자)도 있다 |
| 예외 → 실패 종류 표(S3-R4-3) | 표와 코드 일치 | ①·③·④·⑤·⑥·⑦·⑦′·⑧과 정리가 case-space §1.4와 1:1이다. 쓰기와 닫기 실패가 겹치면 첫 실패가 남는다. 사소한 점은 관찰 O-2 |
| 사용자 문구의 경로·비밀 노출 | 문제 없음 | 고정 문구 표 `_EXPORT_TEXT`뿐이다. leftover는 코드가 만든 `.recoryn-export-<hex>.tmp` 이름이다(MS-05가 TA-07로 죽음). TW-02 canary가 있다. 표시 범위는 R1-03 |

## 5. 작성자 해석(R-I1~R-I5)

- **R-I1 수용 권고:** 장치 경로에 probe나 lstat을 하지 않는다. 라이브러리 안 장치 이름이 INSIDE 대신 UNSAFE가 되는 차이는 행 0이다.
- **R-I2 수용:** 예외 객체는 표시되지 않는다. repr은 관찰 O-3.
- **R-I3:** 남의 파일을 지우지 않는 판단은 맞다. 다만 "이름만 알린다"는 표시와 맞지 않는다(R1-03).
- **R-I4 수용:** G-P12c 선례다.
- **R-I5 수용:** 대소문자 구분 디렉터리도 대비한다. 최종 권위는 rename이다.

## 6. 관찰(차단 아님)

- **O-1(TOCTOU, W3):**
  - ⑦′는 `check_path(임시)`만 보고, `:282`에서 기록한 identity와 `S_ISREG`를 rename 직전에 다시 보지 않는다. `check_path`는 디렉터리를 허용한다(`_safe.py:130`).
  - 그래서 닫은 뒤 임시 이름이 같은 사용자에 의해 바뀌면 바뀐 것이 게시된다.
  - 계약 S3-3이 수용한 같은 사용자 경쟁이지만, identity가 이미 있으므로 `lstat(임시)` 대조는 비용이 거의 없다. 판단은 root에 맡긴다.
- **O-2:**
  - `_cleanup`은 `OSError`만 잡는다. 임시 이름 생성(`uuid4`, `:253`)은 try 밖이다.
  - docstring의 "Never raises an Exception"은 엄밀히는 참이 아니다. 새면 `ai_bridge` guarded 경로로 가서 "AI 작업 중단"이 나온다(C-A8). 도달 가능성은 매우 낮다.
  - ④의 `FileExistsError`(uuid 충돌)는 남의 파일을 "남은 임시 파일"로 이름 붙인다. 무해하다.
- **O-3:** `ExportResult.error`가 dataclass 기본 repr에 들어간다. 나중에 결과를 로그로 남기면 OSError 경로가 섞일 수 있다. `field(repr=False)`를 권한다.
- **O-4:**
  - `export_target` import가 `recoryn.models` 패키지 `__init__`을 거쳐 `recoryn.security.*`(transport·gateway·vault 등)와 stdlib `http`·`ssl`·`socket`을 import한다(실측).
  - 호출이나 전송은 아니고, `DRIVE_ALLOWED` 재사용(I5) 때문에 생긴 기존 구조다. G-P14b CLI에서 import 비용과 부작용 범위를 볼 때 참고하라.
- **O-5:** 작성자 문서(case-space, report, 사례 문서)와 계약에 8.3·subst 언급이 0건이다. 경우의 수 분할에 "경로 별칭(8.3, subst, DOS 장치)" 축을 더하기를 권한다.

## 7. 미검증

- Qt 네이티브 dialog가 짧은 이름이나 subst 경로를 어떤 형태로 돌려주는지(실장비 관찰)
- subst·DefineDosDevice 우회(전역 매핑 변경이라 미실행)와 그 드라이브의 `GetDriveTypeW` 값
- FAT·exFAT·RAM disk에서 no-replace rename 의미와 file id identity의 강도
- NTFS 대소문자 대응표와 `normcase`의 차이(`ı` 등)
- 원격 CI, a11y 전체, 관련 7모듈 회귀. 신규 2모듈만 재현했다(배정 범위).
- 하위 에이전트의 정적 줄 대조 중 이 문서에 실측 근거를 적지 않은 것: 섞인 슬래시 UNC 어휘 결과, 개발자 모드 레지스트리 키 부재

## 8. 산출과 기록

| 경로 | 내용 |
|---|---|
| `work/run.sh` | 실행기(L34 확인, 시험 프로세스 1개) |
| `work/mutants_p8.py` `c67ad2d8…` | 변이 9개(작성자 3 재현 + 검토자 보안 6) |
| `work/probe_short_name.py` `7837bde0…` | 8.3 우회 probe |
| `work/probe_journal_impact.py` `a4a73fd2…` | 우회 뒤 삭제 이력 영향 probe |
| `work/probe_tp11.py` `abe36209…` | TP-11 대체 probe(판정만) |
| `work/probe_leftover.py` `b90f4f66…` | leftover 표시 probe |
| `runs/` | `lf-1`·`lf-2`·`crlf-1`, `mut-*` 9, `fix-lf`, `probe-*` 7, `import-no-desktop.txt` |

- scratchpad 사본(`p03a/`)은 이 보고 뒤 지운다.

## r2 재확인 원문

RECHECK_PASS — GS-P03a r2 보안 관점 재확인(rcy-claude-p8, R1 검토자). S2 GSP03A-R1-01이 닫혔다. 짧은 이름 대상은 INSIDE로 거부되고 쓰기는 0이며, journal은 READY로 남는다(R1 probe 재실행). 두 겹 판정(realpath 어휘 + 조상 identity)이 ⑦′에도 쓰인다. S3 R1-02·03·04도 닫혔다. 1366de2 + 후보로 신규 2모듈 LF×2·CRLF 각 74/74(skip 0). 보안 변이 9개 모두 KILLED. 신규 OPEN S0 0 / S1 0 / S2 0 / S3 1(별칭 설명이 실제보다 넓음, 차단 아님). 검토자 판정이며 최종 승인 아님

# GS-P03a r2 보안 관점 재확인

## 0. 입력과 기준

| 항목 | 내용 |
|---|---|
| 배정 | root r90. 작성자 pB. 재확인자 p8은 R1 검토자다(작성자 아님) |
| 대상 | `build/gs-p03a/r2/` report `710af334…`(REVIEW_READY), case-space-r2 `dea7a18a…` |
| 후보(sha256 앞 16, 작성자 표와 같음) | export_target `3a78d08a3226408a`, content `9f2decf804edb12e`, unit 시험 `dc3074f37c2d79cb`, UI 시험 `09ecef36d5c1d482`, 사례 문서 `83a1839d30ac5ec7` |
| 판정 | `build/gs-p03a/decisions-r1.json` `fa3ba5cc…` |
| BASE | main `1366de2` |
| 하위 에이전트·Workflow | 0 |
| 쓰기 | `build/gs-p03a/r2-recheck-p8/`와 scratchpad뿐이다. Git·공유 파일·자동 메모리 쓰기 0 |

## 1. R1 발견별 재확인

| ID | 판정 | 근거(이 세션 실측) |
|---|---|---|
| **GSP03A-R1-01(S2)** | **CLOSED** | 아래 §2 |
| R1-02(S3) MS-01·02·03 | **CLOSED** | 행이 생겼다: TA-11(다른 파일 미삭제), TA-12(hardlink 임시 → ⑦′ UNSAFE), TP-22~30(장치 이름 9, I/O 0). 내 변이를 r2 원문에 다시 정의해 돌렸다. MS-01 → TA-11, MS-02 → TA-10·TA-12, MS-03 → TP-22~26에서 각각 FAIL이다(§3) |
| R1-03(S3) 옵션 A | **CLOSED** | `content.py:108`이 `if result.leftover:`다. TV-01에 비 FAILED 5갈래(UNSAFE, INSIDE, PUBLISH_EXISTS, SESSION_DELETED, HISTORY_UNAVAILABLE + leftover)가 더해졌다. 변이 MS-12(r1 조건 복원) → TV-01 FAIL이다. DONE은 정리를 하지 않으므로 leftover가 생기지 않는다 |
| R1-04(S3) TP-11 | **CLOSED** | symlink 권한이 없는 이 PC에서 TP-11이 skip 없이 돈다(`%SystemDrive%\Users\All Users\Microsoft\<고유>.srt`, 판정만, 링크가 없을 때만 skip). 작성자 MA-04를 다시 정의한 MA-04r이 TP-11·12·13에서 FAIL이다 |

## 2. S2 GSP03A-R1-01 상세

### 2.1 코드(후보 `export_target.py`)

- `_root_identity`(`:145-151`): `lstat(realpath(library_root))`의 `(st_dev, st_ino)`를 구한다. `st_ino`가 0이면 None이다(R2-I1).
- `_inside`(`:154-179`)는 두 겹이다.
  - ① `normcase(realpath(root))`와 `normcase(join(realpath(parent), name))`의 `commonpath`
  - ② 대상 부모부터 위로 존재하는 조상을 `io.lstat`해 `(st_dev, st_ino)`가 root identity와 같으면 "안"
  - 드라이브가 다르면(ValueError) ②로 넘어간다.
- 판정 순서 4(`:207-209`)가 root identity를 잡아 `ExportTarget.root_identity`에 담는다. ⑦′(`:339`)는 같은 `_inside`를 **판정 때의 identity로** 부른다(R2-I2).
- 판정 r1의 문장("walk the target's existing ancestors … in addition to the lexical check after realpath-expanding both sides; use the same judgment at … step 7'")과 같다.

### 2.2 R1 probe 재실행(`build/gs-p03a/review-p8-r1/work/`의 같은 파일, hash `7837bde0…`·`a4a73fd2…`)

| probe | r1 후보(R1 기록) | r2 후보(이번) |
|---|---|---|
| `probe_short_name` | 짧은 이름 `judge` ACCEPTED, `export_file` DONE, 라이브러리 `sessions`에 파일 생김 | **짧은 이름 `judge` INSIDE, `export_file` TARGET_REFUSED INSIDE, 라이브러리 파일 0**(`runs/probe_short_name-r2.txt`) |
| `probe_journal_impact` | journal에 `transcript.srt`, 이력 UNAVAILABLE | **export TARGET_REFUSED INSIDE, journal 항목 0, 새 Library에서 이력 READY**(`runs/probe_journal_impact-r2.txt`) |

### 2.3 두 겹이 각각 무엇을 덮나(변이 tree에서 probe)

| 입력 | 후보 | identity 제거(MS-07) | 어휘 펼침 제거(MS-10) |
|---|---|---|---|
| 8.3 짧은 이름(실제 별칭) | INSIDE | INSIDE(어휘가 잡음) | INSIDE(identity가 잡음) |
| 없는 드라이브 문자를 **라이브러리 폴더**에 잇는 별칭(subst 흉내, `work/probe_alias_identity.py` 경우 A) | **INSIDE** | ACCEPTED | INSIDE |
| 같은 별칭을 **라이브러리 아래 폴더**(`sessions`)에 이음(경우 B) | ACCEPTED | ACCEPTED | ACCEPTED |
| 판정 뒤 라이브러리 폴더가 대상 폴더 경로로 옮겨 옴(TA-10) | INSIDE | FAIL(행) | — |

- 별칭 흉내는 시험용 ExportIo가 없는 드라이브 문자(이번엔 `Z:`)를 실제 폴더로 이어 `check`·`lstat`·`listdir`를 하게 한다. 그 문자는 실제로 없으므로 realpath가 펼치지 못하고, 그래서 identity 갈래만 판단한다. 판정만 하며 쓰기는 0이다. 전역 DOS 장치 매핑은 바꾸지 않았다.
- **대소문자 별칭:** 어휘 갈래의 `normcase`(TP-15)와 identity 갈래가 둘 다 덮는다.
- **경우 B:** 대상 경로가 라이브러리 폴더 이름을 지나지 않으므로 조상 identity로는 보이지 않는다. 실제 subst·DefineDosDevice라면 realpath(`GetFinalPathNameByHandle`)가 밑 볼륨 경로로 펼쳐 어휘 갈래가 잡을 것으로 본다. [추론, 미실행] 전역 매핑을 바꾸는 시험이라 돌리지 않았다. → G03AR2-RC-01

## 3. 실행(이 세션, 기록 `runs/`)

- **tree:**
  - `tree` = `git archive 1366de2` + 후보 5파일
  - `crlf` = autocrlf=true archive + 후보 5파일 CRLF(src·tests .py 242개 중 LF 전용 0)

| 실행 | 결과 |
|---|---|
| `lf-1`, `lf-2` | 각 **74 passed**, skip 0 |
| `crlf-1` | **74 passed**, skip 0 |

**보안 변이(각 1회, 신규 2모듈, `work/mutants_r2.py` `9060c063…`)**

| 변이 | 내용 | 실패 행 |
|---|---|---|
| MS-01 | 정리가 identity·일반 파일 확인 없이 지움 | TA-11 |
| MS-02 | ⑦′ 재검사(check_path 두 개 + 포함) 제거 | TA-10, TA-12 |
| MS-03 | 장치 이름 합집합 축소 | TP-22~26 |
| MS-05 | leftover를 전체 경로로 | TA-07 |
| MS-07 | identity 갈래 제거 | TA-10 |
| **MS-09(새 것)** | ⑦′가 root identity를 판정 때 값 대신 경로에서 다시 구함 | TA-10 |
| **MS-10(새 것)** | 어휘 갈래가 대상을 펼치지 않음(realpath는 root만) | TP-21 |
| MS-12 | leftover를 EXPORT_FAILED에서만 표시(r1 방식) | TV-01 |
| MA-04r | 판정에서 check_path 제거(작성자 MA-04를 다시 정의) | TP-11, TP-12, TP-13 |

- 9/9 KILLED이고, 실패 행은 작성자 대응 변이(MA-33~38, MA-04)의 표와 같다.

## 4. 신규 발견

### G03AR2-RC-01(S3, 설명 정확도) — identity 갈래가 덮는 별칭의 범위를 실제보다 넓게 적음

- **위치:**
  - `_inside` docstring(`export_target.py:161-162`): "The identity walk also catches what a name cannot show (subst or DOS-device aliases, …)"
  - 작성자 보고 §6: "subst·DefineDosDevice 별칭 … identity 갈래가 이론상 덮는다"
- **사실(§2.3 실측):**
  - identity 갈래가 덮는 것은 대상 경로가 라이브러리 폴더(또는 그 위 조상)를 지나는 별칭이다. 별칭이 라이브러리 폴더이거나 그 조상이면 덮인다.
  - 라이브러리 **아래** 폴더를 가리키는 별칭은 identity로는 보이지 않고, realpath가 펼치는지에 달린다.
- **영향:** 실제 subst는 realpath가 펼칠 것으로 보여 우회 실측은 없다. 다만 설명을 믿고 어휘 갈래를 약하게 바꾸면 그 범위가 열린다.
- **제안:**
  - docstring과 사례 문서·보고의 남은 위험 문장을 이렇게 좁힌다: "identity 갈래는 라이브러리 폴더나 그 조상을 거치는 별칭과 옮겨 온 폴더를 잡는다. 라이브러리 아래 폴더의 DOS 장치 별칭은 realpath 펼침에 맡긴다(미실행)."
  - 필요하면 경우 B를 남은 위험 행으로 적는다. 코드 변경은 요구하지 않는다.

## 5. 관찰(차단 아님)

- **O-1:** r2의 순서 4는 대상 부모를 realpath로 펼치므로, r1(어휘만)과 달리 handle을 연다. 순서 3이 조상 링크를 먼저 거부하므로 정상 경로에서는 링크를 따라가지 않는다. 순서 3과 4 사이에 같은 사용자가 부모를 UNC junction으로 바꾸는 경쟁은 계약 S3-3 범위(같은 사용자 바꿔치기)에 든다.
- **O-2:** R2-I3(TA-10처럼 대상 폴더째 옮겨지면 임시가 함께 옮겨져 알림 없이 남음)는 작성자가 남은 위험에 적었다. 같은 사용자 경쟁이고, 남의 파일을 건드리지 않는 원칙과 맞다.
- **O-3:** R1의 관찰 O-1~O-5는 판정 범위 밖이라 반영되지 않았다(작성자 §2). 변화 없다.

## 6. 미검증

- 실제 subst·DefineDosDevice에서 realpath 동작(전역 매핑 변경이라 미실행)
- 8.3이 꺼진 볼륨(TP-21은 그때 UNVERIFIED skip). 이 PC에서는 실행됐다.
- FAT·exFAT·RAM disk의 file id, Qt 네이티브 dialog, 원격 CI

## 7. 산출

| 경로 | 내용 |
|---|---|
| `work/run.sh` | 실행기(L34 확인, 시험 프로세스 1개) |
| `work/mutants_r2.py` `9060c063…` | 보안 변이 9개 |
| `work/probe_alias_identity.py` `dcdbc21f…` | 별칭 흉내 probe(판정만) |
| `runs/` | `lf-1`·`lf-2`·`crlf-1`, `mut-*` 9, `probe_short_name-r2`·`probe_journal_impact-r2`, `probe-alias-*`, MS-07·MS-10 위 probe |
