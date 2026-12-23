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
