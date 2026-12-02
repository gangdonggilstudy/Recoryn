# G09a D27 LC prefix legacy — 제품 결속 독립 검토

BASE는 D26 공개 `0c3bcafac726eafd9b279060216d275d2bcce44a`다. root가 범위 `dd24ac34…`로 기능17+감사1·D27-AM1·역할을 채택했고, pB 구현을 p8이 독립 검토했다. p8의 범위 검토 참여와 구현 작성 여부를 구분한다. 아래는 해당 제품 증분의 한정 ACCEPTABLE/OPEN0 판정이며, 전체 G09a·public inspector/운영 권위·정확 tree QA·공개/CI 또는 v1 완료 승인이 아니다.

원문은 `build/g09a-legacy-lcprefix-d27-product-review/report.md`, raw SHA256 `e4598de38039559df2553bd3685cf313dbe4220dadc739fd0546e03c968a3b84`다. 머리말 뒤부터 EOF까지 p8 원문 bytes를 그대로 수록한다. 원문은 저장소 밖 build 대상을 inline code로 적으며 저장소 밖 Markdown 링크0이다.

문서 초안 p9, 문서 검토 p8, 정확 tree QA p9(v2), 최종 인수·통합·공개 root다. 문서 작성자는 자기 결과를 최종 승인하지 않는다.

<!-- p8 원문 시작 -->

**ACCEPTABLE — S0 OPEN 0 / S1 OPEN 0 / S2 OPEN 0 / S3 OPEN 0**

G09a-D27-PRODUCT-REVIEW-R1 / 작성 pB·비작성자 검토 p8(D04 역할 추가). p8은 D27 범위 검토에 참여했지만 이번 구현 작성자는 아니다. 제품 증분의 이번 검토에 한정하며 전체 G09a·public CURRENT/실제 권위·공개/CI를 승인하지 않는다. D27P-NN 필수 발견은 없다. 최종 인수·통합은 root 소관이다.

## 고정 대상·정적 대조

BASE `0c3bcafac726eafd9b279060216d275d2bcce44a` / tree `5159469fd72d61abdbacde04c5cb4134f703e951`. CI46902089791 success3는 root 통지로 인수했고 새 원격 조회0이다. 채택 `adopted.json`의 17+1 축소·D27-AM1·D27이 U2보다 먼저 공개될 수 있다는 BASE/역할 결정을 기준으로 했다. 원 범위안의 U2 선공개 순서를 현재 결정으로 오인하지 않았다.

- 작성자 seal의 파일81개를 전수 재hash했고 실행 후 다시 일치했다. 원 후보·보고·손 oracle·공유 파일을 수정하지 않았다.
- **source:** 끝 표 LC4 tuple 추가뿐이다. 네 이름/구성요소/`(1,)`을 채택 표·golden 손 literal과 직접 대조했다. 기존18을 포함한 whole22 감사가 통과했다. 추가분을 역제거하면 BASE raw 전체가 복원되며 이전 모든 함수 AST/좌표가 같다. D22/current/EMPTY·실제 predicate·권위 경로 변경0이다.
- **unit:** 기존 top-level hand/constants/imports/시험 AST를 대조했다. 기존 함수 변경은 `_native_memory_fixture`, `test_private_legacy_desktop`, `test_private_legacy_security_literal_audit`뿐이다. loader의 새 D26 역복구/해시 결속을 되돌리면 기존 함수 텍스트 전체가 같고 D26 감사는 `[:18]` 비교 한 곳만 다르다. AM1의 prefix 선택과 LC DTO branch 두 접점을 역제거하면 기존 desktop 시험 AST(원 decorator 포함)가 같다. D25 원 행/입력/None literal·LD030·다른 기대는 보존됐다.
- **fixture/property:** JSON leaf diff는 source binding1+rebinding3의 정확4 hash 값뿐이다. 원 값 역치환·동일 serializer로 D26 fixture `6131d4a2…` 전체 raw가 복원된다. 기존 역복구 사슬 시험도 실제 통과했다. property는 순수 선택 함수1+union1을 제거하면 BASE AST 전체와 같다.
- **손 oracle:** 신규17 입력·whole22 정책 및 component version/FP/객체를 고정 golden과 대조했다. embedded hand/AM1은 코드 전 `hand-oracle.json`과 같다. 제품 반환값을 expected로 역생성하지 않았다. 동결 D25의 정적 DDL/PRAGMA 응답 모델에서 LC C18 객체만 독립 crop하고 header/문자열 UTF-8 비용을 다시 합산해 **75 query / R321 / T43673B** 및 각 세부 누계가 일치했다. R/T exact·−1의 마지막 stamp row/header 경계도 실제 통과했다.

직접 정적 근거는 이 폴더의 `static_review.py`, `static-result.json`, 세 diff 파일, `history-and-observations.json`이다. 저장소 밖 build 경로는 링크가 아닌 inline code로 적는다.

## 직접 실행

`git -c core.autocrlf=false archive` BASE468파일에 후보4만 byte overlay했다. 별도 LF 사본과 CRLF 텍스트 변환 사본을 만들되 `.gitattributes -text`의 canonical fixture/notice bytes를 보존했다. archive 기반 CRLF 조건 모사이며 실제 Git Windows checkout 실행이라고 주장하지 않는다. 실행 전후 각 조건의 전체468 raw 및 비소유464 보존을 검증했고 두 사본의 정규화 raw map이 같다(`checkout-proof.json`). U2·공유 dirty 자료 혼입0이다.

Python3.13.1·base interpreter 실제 자식(-I/-B/ResourceWarning error)·명시 사본 src/cwd/rootdir/PYTHONPATH·offscreen·cacheprovider/플러그인 자동로드0·고유 basetemp를 사용했다. 부모 PID/실 spawn PPID·실행 파일·module/code/globals 파일/hash를 직접 기록했다. SQLite는 소유 TEMP/memory만, socket은 audit hook으로 차단했다. helper 진입을 profile로 관측하며 제품 함수를 대역으로 바꾸지 않았다.

| 조건 / 세 모듈(property·schema·API) | 수집·call PASS | setup/teardown | 실패/error/skip | 부모 command wall / child pytest |
| --- | ---: | --- | --- | ---: |
| LF | 1087/1087 | 각1087 PASS | 각0 | 14.305s / 13.638s |
| CRLF | 1087/1087 | 각1087 PASS | 각0 | 14.157s / 13.539s |

B1069+신규18의 정확 집합·중복0이며 property 감사가 새18을 포함해 통과했다. LF/CRLF 관측2174를 고유2174행으로 세지 않는다. 신규17+감사1은 PASS4/VERSION3/SHAPE2/MATCH4/QUOTA4, formal 증분0이다. 축소 전제 LL004/009/010과 AM1 LD017–020 모두 실제 helper 진입1회 후 PASS였다. 새 양성4는 sequence 부재, LC015의 jobs.core-only 입력은 실제 AUTOINCREMENT 효과인 sequence를 유지한다. 기존 AM14의 sequence 잔존 입력을 바꾸지 않았다. 신규 기능17의 caller 상태/close·helper I/O/write0 단언이 통과했고 외부 DB/socket 거부 시도0이었다.

## 단일 변이 — 최대6 직접 실행

각각 원 source의 정확 한 span만 새 사본에서 바꿨다. 원 후보 hash의 정상 대상 PASS를 위 실행에서 확인했고 mutant에서 control PASS·실제 helper 진입1회·목표 **call assertion FAIL**을 확인했다. 감사도 관측하기 위해 신규18을 선택했고 M04만 정상 LL001 control1을 추가했다. 감사 실패만을 동적 kill로 세지 않는다.

| 변이 | 결함 | control → 목표 | 실제 목표 실패 | 정책 감사 | 판정 |
| --- | --- | --- | --- | --- | --- |
| M01 | C18 profile 제거 | LC001 PASS → LC004 FAIL | unit:52485, shape SQL prefix 부재 | FAIL | KILLED |
| M02 | C18 uv0 허용 | LC004 PASS → LC008 FAIL | unit:52507, INVALID 대신 KNOWN_LEGACY | FAIL | KILLED |
| M03 | C18 uv2 허용 | LC004 PASS → LC009 FAIL | unit:52507, INVALID 대신 KNOWN_LEGACY | FAIL | KILLED |
| M04 | exact 객체를 subset으로 완화 | LL001 PASS → LC013 FAIL | unit:52485, 금지된 shape 읽기19개 | PASS | KILLED |
| M05 | legacy FP 비교 생략 | LC004 PASS → LC011 FAIL | unit:52485, FP mismatch 뒤 shape 읽기 지속 | PASS | KILLED |
| M06 | component마다 shape usage reset | LC004 PASS → LC018 FAIL | unit:52485, LIMIT 뒤 금지된 version 읽기 | PASS | KILLED |

KILLED6 / 감사만 검출0 / SURVIVED0 / MASKED0 / INVALID0. timeout·setup/teardown error0이다. 변이별 예상 동반 FAIL과 원 XML/longrepr은 전부 보존했다. 정상2+변이6의 부모 command wall 합계73.806초이며 준비·정적 검토 전체 wall이나 신규18 단독 측정값이 아니다. 신규18 별도 중복 실행0이다.

## 작성 실패 이력·한계

lint-fix1의 I001/B007, 첫 LC015 준비 FAIL, final-static-proof-invalid1과 후속 decorator 원인 정정을 원 파일로 읽고 seal로 보존 확인했다. `preparation-invalid1/unit-before.txt`에 선언 대상 DDL 선택 정정 한 span만 적용하면 최종 unit 전체 bytes가 같고 기대/hand 수정0이다. 첫 FAIL은 helper 전 준비 집합 단언이며 제품 FAIL로 바꾸거나 최종 PASS로 소급하지 않았다. 코드 전 plan/hand seal은 현재도 같다. 작성자의 마지막 정적 감사 오류를 독립 제품 검토 결과로 세지 않았다.

미실행: 전체 오프라인 회귀·정확8 full·coverage7·offline wheel·실3.11·원격 CI/공개·Windows 실제 checkout/장치/사용자 DB·모델/vault/유료/네트워크. 작성자 Ruff/format/mypy 로그는 확인했지만 이번에 독립 재실행하지 않았다. Git/공유 src/tests/docs/배정표 쓰기·새 agent/pane·다른 pane 입력0이다. 읽기 Git의 사용자 ignore 파일 권한 경고는 archive/검증 실패 없이 보존했고 제품 실패로 분류하지 않았다. 보고서 생성용 stdin의 f-string 구문 오류1회는 실행 전 실패로 파일 작성0이었으며 시험 재실행 없이 수정했다. Codex 한도 화면은 관측하지 않았다.

## 고정 입력 raw SHA256

아래 hash는 직접 재계산했다. 전체 입력·출처·XML·변이 hash와 원 실패 기록은 이 폴더의 `static-result.json`, `results.json`, `review-summary.json`, 각 실행 하위 폴더 및 `review-seal.json`에 보존한다.

- `build/g09a-legacy-lcprefix-d27-implementation/report.md`: `f3c0523b779ac30999a7a2f040a8316edc61bc2830733328edac88e4f3300db1` / 9629B.
- `build/g09a-legacy-lcprefix-d27-implementation/seal.json`: `2297e5475c4f663824cf201373a2cc1b0a071b52d995c08cd9fc093628ebf0f0` / 12500B.
- `build/g09a-legacy-lcprefix-d27-implementation/plan.md`: `5dc7e8819091fb607d23a319dda85627ae57bd9bca0933771dc2ecb1b67a48a5` / 48122B.
- `build/g09a-legacy-lcprefix-d27-implementation/hand-oracle.json`: `23c00129ba42c723c197cc06f510e4afc21d4ee0d158f61c8dfa134471b9ea6f` / 510117B.
- 후보 `src/recoryn/schema.py`: `ceaab4a3c982cee82851f1d19443bff151faa1958d0b0a4061068492f7c9b578` / 145711B(raw=LF).
- 후보 `tests/unit/test_schema_catalog.py`: `a373765fefc43990743b9570263c14d230630ba17de5959070fa99236a8ba08a` / 4152822B(raw=LF).
- 후보 `tests/fixtures/g09_inventory_native_memory_literals_v1.json`: `de7490be20520ac5cf7356abb99a28884c18dcd85eb84e512700f90f4a283d15` / 183259B(raw=LF).
- 후보 `tests/property/test_management_wire_case_space.py`: `b9aa53a1f01a0d747738a31e6a8def10ffca44d42cb717440e23009fc881ee0a` / 14765B(raw=LF).
- `build/g09a-legacy-lcprefix-d27-scope/proposal.md`: `47d1f4a67a83798e849c1fdfe28407a91ef76321c560d59270e2f666a2239e76`.
- `build/g09a-legacy-lcprefix-d27-scope/adopted.json`: `dd24ac3410566b01a5985568e653fc96c60bbe83395b3c79ed40c6947a99beb5`.
