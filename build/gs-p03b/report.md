REVIEW_READY — GS-P03b(CLI·오디오 export 출력 회귀, 시험만). 계약 r4 단위 b 52행을 HEAD `e76cf56`에 구현했다(e2e 49, ui 3, 제품 변경 0). HEAD LF·CRLF 52/52, 수집 ID가 계약과 같다, 필수 변이 MB-01·02·04·05·07 5/5 KILLED, 관련 기존 6모듈 LF·CRLF 110/110, tree 안 ruff PASS. 계약 작성자(p9)가 구현했으므로 검토는 다른 세션이 한다.

# GS-P03b 구현 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r46. 작성자는 rcy-claude-p9(w5:p9)이고, GS-P03 계약 작성자다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다. 검토는 p9·pB가 아닌 세션이 한다(decisions-r5 `assign_b`) |
| 계약 | GS-P03 계약 r4 단위 b(`build/gs-p03-contract/r4/`, contract `3702cc7c…`, cases `ffe6cc40…`). root 판정 `decisions-r5.json`이 받아들였다. 재확인 `r4-review-root/report.md` §5에 따라 b는 바로 착수할 수 있다 |
| BASE | main `e76cf56`. 단위 b가 읽는 파일(`cli.py`·`ui/main.py`·`storage/library.py`·`app/recording.py`·`tests/ui/conftest.py`)은 `9b7ad0a`와 bytes가 같다. 행 번호는 HEAD로 다시 고정했다(`main.py`는 계약 표기보다 +26) |
| 경우의 수 | `case-space.md`를 코드보다 먼저 봉인했다(`6a22b83f…`, 2026-12-23T05:04:53Z, 후보 없음) |
| 선행 | G-P09b 착수 전에 공개한다(b → c → G-P09b). 공개 시점 확인은 root가 한다 |

## 1. 후보(3파일, `build/gs-p03b/candidate/`)

| 파일 | 행 | 내용 |
| --- | ---: | --- |
| 신규 `tests/e2e/test_gsp03b_cli_output.py` | 49 | CR CLI 3, CE 40 + KBI, RE-01·03·04·05·06. in-process `cli.main`, `Library` 클래스 메서드 주입, 손 표 oracle |
| 신규 `tests/ui/test_gsp03b_output_ui.py` | 3 | CR-04·05(`Library` spy, 창 생성 전 멈춤), RE-02(`export_selected` 두 번, `main.py`의 `time_ns`만 대리 객체로 주입). conftest 격리 + `USERPROFILE`·`HOME` patch |
| 신규 `docs/testing/gs-p03b-cli-output-cases.md` | — | 경우의 수와 게이트 결과 |

- 모든 node ID에 계약 ID(`GSP03B-…`)가 들어간다.
- 기대를 만들려고 `cli`의 code 함수·닫힌 집합을 import하지 않는다.
- 제품 파일 변경은 0이다.

## 2. 게이트 결과(사례 문서 §6에도 같다)

| 게이트 | 결과 |
| --- | --- |
| 신규 52행, HEAD | LF 52/52(5.7초), CRLF 52/52(5.2초). skip 0 |
| 수집 ID | 계약 r4 `case-ids.json`의 b 52개와 같다(초과·누락 0) |
| 필수 변이 MB-01·02·04·05·07 | 5/5 KILLED. 검출 행은 CR-03, CE 40행, RE-06, RE-04, RE-05로 계약 예상과 같다 |
| 관련 기존 6모듈 | LF·CRLF 각 110/110 |
| 정적(tree 안) | ruff check, ruff format --check 모두 PASS |

- **작성 중 고친 것.** 처음 bytes는 tree 안 ruff check에서 I001(import 순서) 1건이 났다. 후보 폴더 위치에서 돌린 ruff가 `tests.e2e…`를 third-party로 분류했기 때문이다. tree 안 분류(first-party)에 맞춰 순서를 고쳤고, 최종 bytes로 모든 게이트를 다시 돌렸다. 1차 기록은 `runs-v1/`에 보존했다.
- **HEAVY.** 요청하지 않았다. 신규 모듈은 합쳐 약 5초이고, 변이 5개는 각 5초다. 판정이 실행을 지시한 필수 변이다.

## 3. 미검증·한계

- 실제 GUI 클릭, Windows 실장비 audio device, Python 3.11, 원격 CI는 돌리지 않았다.
- RE는 합성 녹음(simulate 0.02초)만 쓴다.
- G-P10·G-P09b가 `_output_directory`·`cli._export`를 바꾸면 RE·CE-EXPORT seam의 적응이 필요하다(계약 r4 §7).
- 선택 변이 MB-08·09는 돌리지 않았다.

## 4. 운영

- **메모리:** 매 실행 전 L34 기준을 실행기 안에서 확인했다. 최저값은 RAM 8.0 GB, 커밋 여유 7.3 GB였다(root의 GS-P01b a11y HEAVY와 같은 시기였다). 제 쪽 시험 프로세스는 1개였다.
- **중간 배정:** 작업 중 G11b r2c(문서 두 문장)를 먼저 끝냈다. 그동안 GS-P03b 게이트 재실행은 백그라운드에서 계속 돌았다.
- **하위 에이전트:** 0이다. Workflow 도구도 쓰지 않았다.
- **쓰기 범위:** `build/gs-p03b/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 5. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `case-space.md` | 8281 | `6a22b83f5d935a8b0044a5f4c217264691f95601bfb32153033ce85f3527c750` |
| `work/case-space-seal.txt` | 135 | `937d1b8f47b0ae315422cc795fa512e121c92e7a81b9417909669c28840ec271` |
| `candidate/tests/e2e/test_gsp03b_cli_output.py` | 11107 | `47dadc87e374fbfe8181d425847e2f6b2ca26ecb4215e8f268c8f7e467d1e426` |
| `candidate/tests/ui/test_gsp03b_output_ui.py` | 3902 | `39393d704649569293e5052eafc488c0146f5a808c961bdea260beb91f4ec662` |
| `candidate/docs/testing/gs-p03b-cli-output-cases.md` | 8161 | `c1a9ee5c41e680c1a57f8abc40101147bab3cbf21089c1c4f20d70cb46bd296d` |
| `work/run_tests.py` | 5221 | `10042d4dc9c8074b084976dd752451c8b66b16dcab14926e901695dde80fa012` |
| `work/run_static.py` | 1820 | `9ba7992270f6ee10f5e82942ef8250df66c037806096f57552cc358ebe5aeb8b` |
| `work/make_mutants.py` | 3123 | `2e92938feadf051fb18d4238766f799c08979b5d9db279816b300b1612197049` |
| `work/mutants/mutants.json` | 1142 | `b4bd220c514c15d28ae01c40cbfa12d734e175ab130e576f6fad50add67727a3` |
| `work/gate_results.md` | 1840 | `b8e07f72540cd2e8de54823c090af32b95b1ac9ffacf4d2c5bf4b5b78d9e8ed4` |
| `work/make_report.py` | 5322 | `2c7f0805c2e9eaa21dbbdb59b7ffacfd6ffa5a2ee94a9c66803b6aa3bd7480e1` |
