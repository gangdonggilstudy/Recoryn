# GS-P03b CLI·오디오 export 출력 회귀 시험 검토

GS-P03 계약 r4의 단위 b다. 제품 코드는 바꾸지 않고, 현재 동작을 고정하는 시험만 더한다. 다음 단위들이 출력 경로를 바꿀 때 회귀를 잡기 위해서다: G-P09b(reader 수명), G-P10(export 형식), GS-P03c(catch-all).
- CR 5행: 기본 root와 GUI의 기본 root 결정을 고정한다. HOME·USERPROFILE을 patch하고 홈 생성 0을 단언한다.
- CE 41행: 명령 8종 × 오류 5종 + KBI. 출력 키 집합, `code`, `error` 이름, `message`를 손으로 만든 표와 대조한다. stdout·stderr에 canary·Traceback이 없음을 확인한다.
- RE 6행: 관계 oracle이다. 같은 세션을 두 대상에 export하고 `export.json`을 뺀 상대 경로 → sha256 사상이 같은지 본다. `export.json`은 parse해 비교한다. 원본 미디어 불변, 미리 있는 빈 디렉터리, UNC 거부(경로 접근·폴더 생성 0), 라이브러리 밖 junction 거부를 확인한다.

단위의 변경 파일은 3개다. 새 `tests/e2e/test_gsp03b_cli_output.py`(49행), 새 `tests/ui/test_gsp03b_output_ui.py`(3행), 새 `docs/testing/gs-p03b-cli-output-cases.md`. 이 검토 문서는 공개용으로 함께 싣는다(검토 S3-1 반영). 두 시험 파일은 import 순서 때문에 같은 commit으로 공개한다. 이 단위는 G-P09b 착수 전에 공개한다(판정 decisions-r5).

이 문서는 비작성자 검토 R1·R2를 바이트 그대로 싣는다. 두 검토는 오케스트레이터 rcy-claude04의 하위 에이전트가 했다. 하위 에이전트의 .md 쓰기는 하네스가 막았다. 그래서 오케스트레이터가 증거 hash를 대조한 뒤 원 파일에 저장했다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 작성자는 rcy-claude-p9다. 계약은 rcy-claude-pb(r1)와 rcy-claude-p9(r2~r4)가 썼다. 검토자는 이들과 다른 세션이다. 모두 Claude이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/gs-p03b/review-root-r1/report.md`, raw SHA256 `23581bde888ec34b05867a4121f24711170805bcb52bc0bf5a3a9bda662d5a16`. ACCEPTABLE, S3 5건(stderr 점검, 폴더 생성 0, 미디어 불변, 파일 수, marker).
- R2 원문: 원 파일 `build/gs-p03b/review-root-r2/report.md`, raw SHA256 `a1fcc78db11440c9d2707af866759cac62a1daaf7776b63dc83d1a49e7859f89`. ACCEPTABLE, 남은 발견 0. 강화한 단언이 mkdir-first 변이와 stderr 누출 probe를 잡는다.
- 계약·판정(raw SHA256):
  - `build/gs-p03-contract/r4/contract.md` `3702cc7c9a6115e7fa1b59129bd9770479a6f1693c4252a283c59550bc73d036`
  - `build/gs-p03-contract/decisions-r5.json` `ec2496a9fbef896ff5c1c9f8940166e08a05a8e54f819b7b9257dd4ebdd42921`
  - `build/gs-p03b/decisions-r1.json` `c61cad2cfb436aab1466652720eca589ab4ae6bb0b9092d151f5ba7d72568f64`
- 작성자 증거(raw SHA256):
  - `build/gs-p03b/report.md` `5cda4b4879cf164589fb104ccb2fec1521e8ef664ba04e154971cb6d191e9a72`
  - `build/gs-p03b/r2/report.md` `6f30af9a4c0cb5410f20a513d42326801ad29fa5ab7391476e6604773a1bb4e0`
  - 결과: HEAD e76cf56 LF·CRLF 52/52, 필수 변이 MB-01·02·04·05·07 KILLED
- 공개 파일(이 commit, LF SHA256):
  - tests/e2e/test_gsp03b_cli_output.py `db8cfbf191e271f0af12e97a379279ba5f8d07331eac5f1235535e45b90015a3`
  - tests/ui/test_gsp03b_output_ui.py `6f6c3d4e6676cc6772de612f35ed9859140daf504943657dc013a84865e35107`
  - docs/testing/gs-p03b-cli-output-cases.md `4e26d8bdd365bcb0cd739fa4ceec59a05f546ae99204830b333b0812ea3342ef`

## 검토 R1 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 반환 본문을 root가 저장했다. 대조한 증거는 다음과 같다.
> - `runs/ids.txt` a0b15c0d…
> - `runs/head-lf/summary.json` ef02eaca…
> - `runs/head-crlf/summary.json` 177577fd…
> - `mutants/mutants.json` 5c2134af…
>
> 본문은 반환 보고의 판정, 근거, 요구를 그대로 옮겼다. root 판정은 `build/gs-p03b/decisions-r1.json`이다.

# GS-P03b 구현 비작성자 검토 r1(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. 작성자 rcy-claude-p9가 아니다. p9는 GS-P03 계약 r2~r4의 작성자이기도 하다.
- **기준.** main `e76cf56`(HEAD 확인). 작업 트리에는 시작 snapshot과 같은 미추적 문서 4개만 있고, 검토 뒤에도 같다.
- **입력.**
  - `build/gs-p03b/report.md` `5cda4b48…9a72`(REVIEW_READY)
  - 후보 3파일: e2e `47dadc87…`, ui `39393d70…`, 문서 `c1a9ee5c…`. 모두 LF이고 CR은 0이다.
  - 계약 r4: `contract.md` `3702cc7c…`, `cases.md` `ffe6cc40…`, `work/case-ids.json` `6909ff5d…`
  - 판정 decisions-r4·r5와 r4 재확인 §5
- **쓰기 범위.** `build/gs-p03b/review-root-r1/` 안에만 썼다(scripts·mutants·runs). 다음은 모두 0이다.
  - 제품·시험·문서 쓰기
  - Git 쓰기
  - herdr, 네트워크
  - 자동 메모리 쓰기
  - Workflow 도구, 하위 에이전트

## 1. 결론

- 52행은 계약 r4 단위 b의 ID와 같다. 층과 파일도 계약 §5.1과 같다.
- HEAD에서 LF·CRLF 모두 52/52 PASS다.
- oracle은 제품 코드와 독립이다.
- 필수 변이 5개는 모두 계약이 예상한 행에서 죽는다. 3개는 내가 직접 돌렸고, 2개는 작성자 기록으로 확인했다.
- 제품 변경, 네트워크, 실제 음성 캡처는 모두 0이다. 비밀에는 손대지 않았고, tests/ui 격리를 확인했다.
- S3는 5건이다. R1-01~03은 고쳐도 HEAD에서 PASS가 유지된다. 공개 전에 반영하기를 권한다.

## 2. 점검 항목별 결과

| # | 항목 | 결과 |
| --- | --- | --- |
| 1 | 52행 ID·층·파일 | **일치**. 수집 52 = 계약 52, 중복·초과·누락 0(`runs/ids.txt`). e2e 49(CR 3, CE 41, RE 5), ui 3(CR-04·05, RE-02) |
| 2 | HEAD 독립 실행 LF·CRLF | **52/52, 52/52**. `git archive e76cf56` 482 blob 대조. CRLF는 autocrlf=true archive. `test_cli.py` + 신규 2모듈 + `test_recovery_ui.py` 한 프로세스 90/90 |
| 3 | oracle 독립 | **독립**. 아래 표 참조 |
| 4 | 필수 변이 | **5/5 KILLED**(§3) |
| 5 | 제품·네트워크·음성·비밀·격리 | **준수**. 아래 표 참조 |

**oracle 독립(항목 3)의 근거**

| 대상 | 근거 |
| --- | --- |
| 제품 코드 import | `_error_code`·`_deletion_error_code`·코드 집합을 import하지 않는다 |
| CE | 손 표다 |
| CR | 손 경로다 |
| RE | 관계 oracle이다. `export.json`을 뺀 sha256 사상과, `export.json`을 parse한 비교로 이뤄진다. HEAD에서 뺄 비결정 키는 0이다 |

**준수(항목 5)의 근거**

| 대상 | 근거 |
| --- | --- |
| 제품 | 후보는 시험 2파일과 문서 1파일이다 |
| 네트워크 | audit hook에서 socket 사건은 junitxml의 gethostname 1건뿐이다. UNC 사건은 0이다 |
| 음성 | SyntheticSource와 forbidden recorder만 쓴다 |
| 비밀 | CredentialVault의 set·delete는 0이다 |
| 격리 | CR-04·05가 USERPROFILE·HOME을 patch하고 홈 생성 0을 단언한다. RE-02는 홈을 쓰는 경로가 없다 |

**r4 재확인 조건 대조**
- S2-4, RE-05, RE-06, MB-05를 모두 확인했다.
- 행 번호 재고정은 HEAD 원문과 맞다.
- 읽는 6파일은 9b7ad0a와 bytes가 같다.

## 3. 변이

변이 대상은 HEAD `cli.py` `67e538bb…`다.

| ID | 실행 | 변이 | 결과 | 검출 행 |
| --- | --- | --- | --- | --- |
| MB-01 | 작성자 | `if base` → `if base is not None` | KILLED, 실패 1 | CR-03 |
| MB-02 | 작성자 | `message`를 `str(error)`로 | KILLED, 실패 40 | CE 40행 |
| MB-04 | 검토자 | `exist_ok=True` | KILLED, 실패 1 | RE-06 |
| MB-05 | 검토자 | UNC 검사 무력화(작성자 판과 bytes 다름) | KILLED. spy가 `ancestor.lstat()`에서 거부했다 | RE-04 |
| MB-07 | 검토자 | 링크·재분석 조건 무력화(lstat 순회는 남김) | KILLED, 실패 1 | RE-05 |

- MB-05를 audit hook을 켜고 다시 돌렸다. UNC·socket 연결 사건이 0이었다. 따라서 I7(변이본은 네트워크 접근 없이 죽는다)을 실행으로 확인했다.

## 4. 발견

### GP03B-R1-01 [S3] RE 행이 stderr를 읽지 않고, 사용자 지정 경로를 출력 점검에 넣지 않는다

- **현재.** e2e `run()`이 `redirect_stdout`만 쓴다. RE-01·03~06은 `clean(out, …)`에 stdout만 넘긴다.
- **계약 요구.** cases §1과 b.2 RE-03, C-B5는 stdout과 stderr 모두에서 canary·Traceback·root 경로가 0이어야 한다고 적었다.
- **빠진 경로.** RE-04의 UNC 문자열과 RE-05의 `link/out`이 점검 경로 목록에 없다.
- **수정.** `run()`이 `(code, out, err)`를 돌려주게 하고, RE 행은 `clean(out + err, root, <대상>, <사용자 지정 경로>)`로 본다. 고쳐도 HEAD에서 PASS가 유지된다.

### GP03B-R1-02 [S3] RE-04의 "폴더 생성 0"을 단언하지 않는다

- **현재.** 시험은 종료 1, `error == "ValueError"`, lstat·stat spy 호출 0만 본다. spy 집합에 `os.mkdir`이 없다.
- **수정.** 같은 guarded로 `os.mkdir`도 감싸 기록하고 거부한다. 그리고 `touched == []`를 함께 단언한다.
- **참고(세지 않음).** `Path.resolve()`는 `nt._getfinalpathname`을 거친다. G-P10 교차 메모에 "UNC 행 spy에 mkdir·resolve 경로 포함"을 덧붙이기를 권한다.

### GP03B-R1-03 [S3] 원본 미디어 불변 단언의 누락과 공허함

- **(a) RE-02.** C-B4가 요구하는 원본 미디어 불변 단언이 없다. `media(root)`를 실행 전후로 비교하게 한다.
- **(b) CE-DELETE.** "원본 미디어 불변" 단언이 없다. 행마다 빈 Library라서 단언해도 공허하다. `media(root) == {}`를 단언하거나, 사례 문서에 이유를 적는다.
- **(c) RE-01.** `assert before`가 없다. HEAD에서는 4파일이지만 fixture가 바뀌면 단언이 공허해질 수 있다.

### GP03B-R1-04 [S3] 사례 문서 §6의 파일 수가 틀렸다

- 문서는 "480파일 + 2 = 482"라고 적었다.
- 실제는 다르다. archive가 482 blob이고, 실행 tree는 484파일이다.

### GP03B-R1-05 [S3, 선택] UI 모듈에 `pytestmark = pytest.mark.ui`가 없다

- tests/ui 23모듈 중 18모듈이 이 marker를 둔다.
- 지금 CI 영향은 0이다.

### 세지 않은 관찰

- **N1.** UI 모듈의 import 순서는 e2e 모듈이 tree에 있을 때만 ruff를 통과한다. 그래서 두 시험 파일은 한 commit으로 공개해야 한다.
- **N2.** e2e 모듈이 `_winapi`를 최상위에서 import한다. 그래서 UI 3행도 Windows에 묶인다. CI는 windows-latest만 쓰므로 영향은 없다.
- **N3.** 작성자는 HEAVY 요청 없이 변이 5개(각 약 5초)를 돌렸다. root가 확인할 사항이다.

## 5. 실행 기록

시험 프로세스는 언제나 1개를 순차로 돌렸다. 메모리는 실행 직전에 쟀다.

| # | label | 내용 | 직전 RAM / 커밋 여유(GB) | 결과 |
| --- | --- | --- | --- | --- |
| 1 | head-lf | 신규 2모듈, HEAD LF | 7.80 / 4.46 | 52 passed |
| 2 | head-crlf | 같은 모듈, CRLF | 8.05 / 4.11 | 52 passed |
| 3 | m-MB-04 | 변이 MB-04 | 9.14 / 5.70 | 1 failed(RE-06) |
| 4 | m-MB-05 | 변이 MB-05 | 9.16 / 5.39 | 1 failed(RE-04) |
| 5 | m-MB-07 | 변이 MB-07 | 8.57 / 4.86 | 1 failed(RE-05) |
| 6 | probe | 사실 수집 | 9.53 / 6.32 | rc 0 |
| 7 | combo-lf | test_cli + 신규 2 + test_recovery_ui | 9.41 / 5.98 | 90 passed |
| 8 | audit-head-lf | HEAD, audit hook | 11.38 / 7.84 | 52 passed, UNC 0 |
| 9 | audit-m-MB-05 | MB-05, audit hook | 11.33 / 7.79 | 1 failed(RE-04), UNC 0 |
| — | static | ruff, e76cf56 + 후보 | — | check·format PASS |

## 6. 미검증·한계

- Python 3.11은 돌리지 않았다.
- 다음도 실행하지 않았다.
  - 실제 GUI와 실장비
  - 원격 CI
  - 전체 suite와 coverage
  - 선택 변이 MB-08·09
- 관련 기존 6모듈은 작성자 junit으로만 확인했다.
- 네트워크 0의 근거는 audit 사건과 spy다. OS 수준 패킷은 보지 않았다.
- RE oracle은 관계 oracle이다. 두 출력이 똑같이 틀리면 잡지 못한다.

## 7. D06 예외

같은 모델 세션 사이의 비작성자 검토다. 작성자의 자기 승인은 0이다. 이 보고서는 최종 승인이 아니며, 최종 판정과 통합은 root가 한다.

## 검토 R2 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 (R1-01~05 5/5 CLOSED, 새 발견 0)

> **root 저장 메모.** 하위 에이전트의 .md 쓰기를 하네스가 막아서, root가 반환 본문을 저장했다. 대조한 증거는 다음 셋이다.
> - `runs/ids.json` fe6df2ea…
> - `runs/head-lf/summary.json` 67f0363d…
> - `variants/variants.json` a079d91c…
>
> 판정·근거·실행 표는 반환 보고 그대로다.

# GS-P03b r2 비작성자 재확인(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. 작성자 rcy-claude-p9가 아니다.
- **기준.** main `e76cf56`(HEAD 확인). 미추적 문서 4개는 시작 snapshot과 같았고, 검토 뒤에도 같다.
- **입력.**
  - r1 검토 `23581bde…`, 판정 `decisions-r1.json` `c61cad2c…`
  - 작성자 r2 `r2/report.md` `6f30af9a…`(REVIEW_READY), `r2/response.md` `49bca21d…`
  - r2 후보: e2e `db8cfbf1…`, ui `6f6c3d4e…`, 문서 `4e26d8bd…`(모두 CR 0)
  - 계약 r4 `case-ids.json` `6909ff5d…`
- **쓰기 범위.** `build/gs-p03b/review-root-r2/`(scripts, variants, runs)에만 썼다. 다음은 모두 0이다.
  - 저장소 쓰기, Git 쓰기
  - herdr, 네트워크, 자동 메모리, Workflow, 하위 에이전트
  - TEMP와 실행 tree는 지웠다.

## 1. 결론

- r1의 S3 5건이 모두 닫혔다.
- r1 → r2 diff는 다섯 수정과 문서 주석뿐이다. 제품 파일 변경은 0이다.
- e76cf56에 r2를 덮은 tree에서 LF 52/52, CRLF 52/52다. 수집 ID는 계약 b 52와 같다.
- 강화된 단언이 실제로 결함을 잡는지 실행으로 확인했다.
  - R1-02: mkdir-first 변이 MB-05m을 r2는 RE-04로 KILLED했다. UNC 실 접근은 0이었다. 같은 변이가 r1에서는 SURVIVED였고, 실제 `os.mkdir('\\srv\share\out')`까지 갔다. 이 호출은 audit hook이 syscall 전에 막았다.
  - R1-01: stderr 누출 probe 2종을 r2에 돌리면 RE 5행(RE-01·03·04·05·06)이 FAIL한다. 같은 경로 probe를 r1에 돌리면 52/52 PASS다.
- MB-04는 RE-06에서, MB-07은 RE-05에서 KILLED다.

## 2. R1 항목별 판정

| ID | 판정 | 근거(r2 후보 줄) |
| --- | --- | --- |
| GP03B-R1-01 | **CLOSED** | e2e `:43-48` `run()`이 `(code, out, err)`를 돌려준다. `:80` `clean(text, *paths)`가 있다. 행별 점검 경로: RE-01 `:218` root·target, RE-03 `:236`, RE-04 `:244`·`:276` root·UNC, RE-05 `:288`·`:293` root·target·link·given, RE-06 `:307` root·empty |
| GP03B-R1-02 | **CLOSED** | e2e `:271` `os.mkdir`을 guard로 감쌌고, `:275`에서 `touched == []`를 단언한다. Python 3.13의 `Path.mkdir`은 `os.mkdir`을 거친다(`pathlib/_local.py:722`). resolve 경로는 문서 `:131` G-P10 메모에 적혀 있다 |
| GP03B-R1-03 | **CLOSED** | (a) ui `:90-91`에 `before`와 `assert before`, `:110`에 전후 비교가 있다. (b) e2e `:184-185`가 `media(root) == {}`를 단언하고 공허한 이유를 문서 `:76`에 적었다. (c) e2e `:213`에 `assert before`가 있다 |
| GP03B-R1-04 | **CLOSED** | 문서 `:101`에 482·484·485가 있다. 실행으로 확인했다(ls-tree 482, archive 482, 시험 2개를 덮은 tree 484) |
| GP03B-R1-05 | **CLOSED** | ui `:27` `pytestmark = pytest.mark.ui`. `pyproject.toml:58`에 등록돼 있고, `--strict-markers`에서도 수집·통과했다 |

**r1 → r2 diff 범위.**
- e2e: 8 hunk, 모두 R1-01·02·03에 해당한다.
- ui: 4 hunk(R1-03a, R1-05).
- 문서: r2 주석과 §4·§6·§7 수정.
- 행 수, ID, 범위 밖 변경은 0이다.

## 3. 실행

**실행 방식.**
- 실행기는 작성자와 무관하게 새로 썼다(`scripts/run.py` `00817a74…`).
- tree는 archive 482 member를 blob id로 대조해 만들었다. LF는 autocrlf=false, CRLF는 autocrlf=true(CRLF 419파일)다.
- pytest는 audit hook 안에서 in-process로 돌렸다. UNC 경로의 open·mkdir 등은 syscall 전에 막았고, socket 사건은 기록만 했다.
- `recoryn.cli`는 tree 안 `src`에서 import됐다. 시험 프로세스는 항상 1개였다.

| # | label | 후보 | cli.py | 직전 RAM / commit 여유(GB) | 결과 | 실패 행 | UNC 사건 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | head-lf | r2 | HEAD `67e538bb…` | 14.56 / 10.48 | **52 passed**. ruff PASS | — | 0 |
| 2 | head-crlf | r2 | HEAD(CRLF) | 14.49 / 10.49 | **52 passed** | — | 0 |
| 3 | m-MB-05m-r2 | r2 | MB-05m `e08b6f1e…` | 14.34 / 10.63 | **KILLED** | RE-04 | 0 |
| 4 | m-MB-05m-r1 | **r1** | MB-05m | 14.49 / 10.65 | 52 passed, **SURVIVED** | — | `os.mkdir('\\srv\share\out')` 1건(hook이 막음) |
| 5 | m-MB-04 | r2 | MB-04 `abceeff2…` | 14.43 / 10.74 | **KILLED** | RE-06 | 0 |
| 6 | m-MB-07 | r2 | MB-07 `49fef8a0…` | 14.82 / 10.86 | **KILLED** | RE-05 | 0 |
| 7 | p-PATH-r2 | r2 | P-PATH `aa890f86…` | 14.80 / 11.06 | 5 failed | RE-01·03·04·05·06 | 0 |
| 8 | p-PATH-r1 | **r1** | P-PATH | 15.00 / 11.36 | 52 passed(누출을 못 잡음) | — | 0 |
| 9 | p-ROOT-r2 | r2 | P-ROOT `eeaa15d6…` | 14.89 / 11.27 | 5 failed | RE-01·03·04·05·06 | 0 |

- 9회 모두 52행을 수집했고 계약과 같다. socket 사건은 매번 gethostname 1건뿐이다.
- 첫 head-lf 시도는 INTERNALERROR였다. 원인은 hook이 `\\.\nul`을 UNC로 잘못 본 것이다. hook을 고쳐 다시 돌렸다. 제품이나 후보의 실패가 아니다.
- CE·CR 행과 RE-02는 두 probe에서 PASS했다. RE-02에는 계약상 출력 점검 기대가 없으므로 결함이 아니다.

## 4. 세지 않은 관찰

- **N1.** `clean()`은 str 원문과 JSON escape 형태만 본다. G-P10이 경로 표기를 바꾸면 검사할 형태를 늘려야 한다.
- **N2.** RE-05의 `given`은 접두 `link`와 겹친다. 해는 없다.
- **N3.** RE-04의 `touched == []`는 제품이 except 범위를 넓힐 때를 대비한 이중 단언이다.
- **N4.** 작성자 tree는 485파일, 검토자 tree는 484파일이다. 실행 결과는 같다.
- **N5.** 작성자는 CRLF를 .py만 변환했고, 검토자는 autocrlf archive를 썼다. 둘 다 52/52다.

## 5. 미검증·한계

- 다음은 실행하지 않았다.
  - Python 3.11
  - 실제 GUI와 실장비
  - 원격 CI
  - 전체 suite와 coverage
  - 관련 6모듈 재실행
  - 원래 MB-05와 MB-01·02(작성자 기록으로 확인)
- 네트워크 0의 근거는 audit 사건, hook, spy다. OS 수준 패킷은 보지 않았다.
- RE oracle은 관계 oracle이다.

## 6. D06 예외

같은 모델 세션 사이의 비작성자 검토다. 작성자의 자기 승인은 0이다. 최종 판정과 통합은 root가 한다. 두 시험 파일은 한 commit으로 공개한다.
