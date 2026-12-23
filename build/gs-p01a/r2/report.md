REVIEW_READY — GS-P01a r2. root 비작성자 검토 R1(CHANGES_REQUESTED S2 1 / S3 3)과 판정 R2를 반영했다. 제품 `privacy.py`와 신규 모듈은 r1과 bytes가 같다. 바뀐 것은 `test_secret_lifetime_ui.py`의 새 node 하나와 사례 문서다. 새 node는 BASE판·후보판 모두에서 PRIVR-01 계열 helper(attempt1·attempt1b)를 고정 단언으로 잡는다. 관련 모듈은 LF·CRLF 모두 PASS다. root 재확인(비작성자)을 요청한다.

# GS-P01a r2 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root r30(우선순위 변경). GS-P03-CONTRACT-R2는 이미 DRAFT_READY라서 그 상태로 멈췄다(`build/gs-p03-contract/r2/checkpoint.md`) |
| 작성자 | r1은 rcy-claude-pa(조사·설계)와 rcy-claude-p9(이어받은 뒤 구현). r2는 rcy-claude-p9 |
| 입력 | 검토 `../review-root-r1/report.md` `38cc4cee…`, 판정 `../decisions-r2.json`, 검토 변형 `test_rv869_refresh.py` `121c1c2c…` |
| BASE | main `ddbb909`. 실행 tree는 r1처럼 `4d7b297` archive이고, 차이 3파일은 모두 돌린 모듈 밖이다 |
| 독립성 | 같은 모델 Claude(D06 예외). 자기 최종 승인은 0이다 |

## 1. 후보(단위 파일 집합 4, `build/gs-p01a/r2/candidate/`)

| 파일 | sha256(LF) | r1 대비 |
| --- | --- | --- |
| `src/recoryn/ui/privacy.py` | `ba778379…`(73949 B) | 같음 |
| `tests/ui/test_gsp01a_consent_status_ui.py` | `ac83599c…`(16640 B) | 같음 |
| `tests/ui/test_secret_lifetime_ui.py` | `89007a69…`(42803 B, 993줄) | 새 node `test_settle_privacy_checking_other_kind_cannot_mask_refreshed_stale_view` 하나 추가(+59줄). 채택한 869 node는 그대로다. ddbb909 대비 변경은 869행 한 줄 + 새 함수다 |
| `docs/testing/gs-p01a-consent-status-cases.md` | `1bfcfb97…`(50730 B) | GPA-R1-01~04, RM-5, E 열, §9 r2 결과 |

발견별 대응과 위치·근거는 `response.md`에 있다.

## 2. 게이트 결과(r2, 상세는 사례 문서 §9, 기록은 `runs/`)

| 게이트 | 결과 |
| --- | --- |
| 새 node 검출(LF, 각 1회) | BASE판·후보판 정상 helper에서 PASS. attempt1·attempt1b × 두 판 4경우 모두 `CHECKING_OTHER_KIND_MUST_NOT_MASK_REFRESHED_STALE_VIEW`로 FAIL |
| 869 node 대조 | 후보판 attempt1b PASS(놓침, 검토 R1 재현), 후보판 attempt1 FAIL(timeout). BASE판은 채택 줄 때문에 늘 FAIL(예상) |
| 결정성(후보판) | 새 node 정상 5/5 PASS, attempt1b 5/5 FAIL(같은 단언) |
| 관련 12모듈(새 node 포함) | LF 2518/2518(243.3초), CRLF 2518/2518(226.3초) |
| 빠졌던 13번째 관련 모듈 `tests/ui/test_local_server_notice_ui.py` | LF·CRLF 각 72/72 |
| 신규 모듈 | LF 277/277(76.6초), CRLF 277/277(78.5초) |
| 정적 3종(LF, 3 files) | ruff check, ruff format --check, mypy 100 files 모두 PASS |
| HEAVY | 다시 돌리지 않았다. 제품과 신규 모듈이 r1과 bytes가 같아 r1 HEAVY v2(변이 10/10 KILLED, a11y 1254 LF·CRLF 0 FAIL)가 유효하다 |

## 3. 자기 발견(r2)

- **관련 모듈 목록 누락.**
  - PrivacyPanel을 쓰는 시험 모듈은 14개다. r1의 12모듈 목록에서 `tests/ui/test_local_server_notice_ui.py`가 빠져 있었다(`test_basis_a11y_ui.py`는 HEAVY로 따로 돌림).
  - r2에서 LF·CRLF PASS를 확인했고, 사례 문서 §9에 정정했다.
- **C-G2 예외 위치.** §2.1 표는 "계약 문구 그대로"라서 예외를 표 안에 넣지 않고 표 아래 문단에 적었다.

## 4. 남은 것

- **계약 다음 판에 반영할 것:** C-G2 명시 예외(GPA-R1-02), X4 문구(r1 판정 ④). 둘 다 사례 문서에 기록했다.
- **미검증:**
  - 실제 GUI 클릭, Windows 실장비, Python 3.11, 원격 CI, 정확 tree 전체 suite·coverage는 실행하지 않았다.
  - GPA-R1-04(reset_clock 부수 결과)는 정적 추론이고 행 추가는 없다.

## 5. 운영

- **메모리:** 매 실행 전 L34 기준(RAM 6 GB 이상, 커밋 여유 2 GB 이상)을 실행기 안에서 확인했다. 최저값은 RAM 11.2 GB, 커밋 여유 7.6 GB였다. 동시 시험 프로세스는 1개였다.
- **하위 에이전트:** 0이다. Workflow 도구도 쓰지 않았다.
- **쓰기 범위:** `build/gs-p01a/r2/`, `build/gs-p03-contract/r2/checkpoint.md`(멈춤 기록), C: TEMP(실행 뒤 삭제)뿐이다. r1 산출, Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `candidate/src/recoryn/ui/privacy.py` | 73949 | `ba778379825af75b197702d65d20490b6b56e7b6b5ecd9874e621964eba99b0d` |
| `candidate/tests/ui/test_gsp01a_consent_status_ui.py` | 16640 | `ac83599c4dbd34165739c8b72e999476d6e9e5a5651e69c8b6e76e00f9b2789d` |
| `candidate/tests/ui/test_secret_lifetime_ui.py` | 42803 | `89007a6931c1b2ce6d2d9e7c638164b23973e68665e6d9d23042eb291f14ed1a` |
| `candidate/docs/testing/gs-p01a-consent-status-cases.md` | 50730 | `1bfcfb979f51f5e31e44aa5aac8ffa51bfa7ae5ac9106771f7cea4a803f5bdc5` |
| `response.md` | 6416 | `0db54e26feb84239c397ab733113e0f94417250fc94df7ad23f2b71724419e6f` |
| `work/run_tests.py` | 5652 | `c219d86929022e70136f0e5326c7d7a0071ad01e71e2b1004234906e80ff9af7` |
| `work/run_static.py` | 1974 | `d78df00bb483d3f0e7f70267e085ee0404aaabe99324fdd77974ba664bf3a19c` |
| `work/make_helper_variants.py` | 2592 | `a67bab268bf2ebb272b2c8c70b9375b517333190ca3de3a1be2fbbfb6fe331eb` |
| `work/helper-variants/test_secret_lifetime_ui.attempt1.py` | 41139 | `75bee1cce830e023db795cddcdcecc280749332b74b8eeaa379f0067c45084be` |
| `work/helper-variants/test_secret_lifetime_ui.attempt1b.py` | 41295 | `f02aff60e138b69e0cb8bd3e6d07560c408a77c1593dbb5c8a9b7d4c4b3dfb77` |
| `work/helper-variants/helper-variants.json` | 431 | `80b44e5c3e1bce742d81a1031ed4ffedfa4a22cdd6acd2da29f3917b8f547bfe` |
| `work/edit_doc.py` | 11137 | `2bbc6e69f3d18ce5a22fa327e610b84ab14718475c65d49b094d79af651fb6c2` |
| `work/edit_doc_gates.py` | 4480 | `7290d07243a694c236c3455e8462fe2fbc08d75a486089dea7ab41c5c806c47c` |
| `work/make_report.py` | 5635 | `4cdecf7944ace7f05d7de206c3ae11e30a056922065aaeb656420cb6c6d01419` |
