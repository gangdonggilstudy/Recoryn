**ACCEPTABLE — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**

G04-F3-HOLD-U2-DOCS-R1-P2 비작성자 문서·메시지 재확인이다. BASE는 `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. p9의 최종 문서 delta와 pB 원문 조립을 검토했으며 제품을 재승인하거나 정확 tree QA·공개를 승인하는 판정이 아니다. 기존 p8 1단계 보고 `04362291…`는 당시 초안의 검토 이력으로만 재사용했다. 발견 목록은 없다.

## 변경 사실과 수락 경계

- fleet-events 276행의 `2026-12-03T02:32Z` U2 VERDICT는 후속 공개 호출의 committed R 재조정 후 진행/미확정 거부, P10/13/14 적응·P11 부정 유지 및 timeout/stamp 부정 표본 추가를 명시한다. 278행의 `02:59Z` 판정은 target별 fence와 전역 none/best_effort 정책을 명시한다. 최종 boundary/cases/preface는 이를 **root의 계약 결정**으로 귀속하며 단순 관측 정정이나 기존 모든 기대 불변이라고 쓰지 않는다.
- 재조정의 공유 1초 예산은 try-only root/S·별도 readonly R·timeout0·재시도0과 함께 서술하고, native I/O를 선점 취소하는 hard timeout 보장을 명시적으로 부정한다. 관리 기여 Δ1.5초와도 구분한다. none11/best_effort5·9함수/16지점, optional repair 예외와 원 목록 SQL/journal 오류의 구분은 pB r3 원문과 일치한다.
- FIX-R2의 local primary와 원 outer-handled 반례, FIX-R3/4의 target/global 정책, FIX-R5의 native debt/frame 정정을 실패 이력과 연결했다. 논리 fence를 R로 해제하는 것과 M/W/L의 실제 transaction 정리 ACK를 구분하고, 업무 SQL 전 rollback/recheck 또는 거부라고 기록한다. pB r3의 새 U2P-R-04 S1과 r4의 종결을 별도 시점으로 유지한다.
- pB r2는 원01/02 CLOSED·새03 S2, r3는 원01~03 CLOSED·새04 S1, r4는 RECHECKED_ACCEPTABLE OPEN0/04 CLOSED다. 최종 머리말과 배정표는 이 순서를 정확히 전사한다. root-final-intake의 후보15 인수는 publication_approved=false이며 문서도 제품 후보 인수를 최종 공개 승인으로 확대하지 않는다.
- G04-F3-HOLD는 OPEN_S2이고 정확 tree/full/coverage7/wheel·실3.11·같은 SHA CI 뒤 다음 단위에서 종결 기록한다. U2OBS17의 36 FAIL, TEST-CODEC-ORDER-S3와 inspector의 사용자 결정/P1 HOLD를 해소로 쓰지 않는다.

## 직접 대조한 저장 증거

이번 검토에서는 실행을 추가하지 않고 기존 XML/JSON·source AST·원문 bytes를 읽었다. 아래 실행 숫자는 작성자/제품 검토자의 실행을 저장 증거에서 재계수한 것이며 문서 검토자의 실행 결과가 아니다.

| FIX-R5 작성자 선택 | XML testcase | PASS / call FAIL | ERROR / SKIP | child / parent wall(s) |
| --- | ---: | --- | --- | --- |
| LF 신규89 | 89 | 89 / 0 | 0 / 0 | 103.667444 / 103.977467 |
| CRLF 신규89 | 89 | 89 / 0 | 0 / 0 | 103.073141 / 103.378394 |
| CRLF 회귀2338 | 2338 | 2302 / 36 | 0 / 0 | 558.113267 / 558.883526 |
| CRLF 민감4모듈1회 | 288 | 288 / 0 | 0 / 0 | 370.083384 / 370.554888 |

원자료는 `build/g04-f3-hold-u2-implementation/fix-r5/`의 각 선택별 `results.xml`, `audit.json`, `process.json`, `result-audit.json`이다. setup/teardown 전수 PASS·call 수를 확인했다. child wall은 해당 audit의 측정 구간이며 pytest 출력 시간이나 전체 command wall로 바꾸지 않았다. 현재 R5 LF 회귀2338 NOT_RUN을 과거 LF 결과로 대체하지 않았다. 최종 회귀 FAIL36의 node 집합은 독립 BASE `base-common2282/results.xml`과 직접 일치했고 저장 감사의 different_BASE_sites/unexpected는0이다.

같은 result-audit의 I09/I10 profile 8개에서 Δ/E_max를 소수6자리로 대조했다. 각 `E_max=1.5+gamma_bound+s_own+r`, `F=b+ceil(arrival_rate*E_max)`를 다시 계산해 I09 2/4·I10 4/4, overtakes0과 일치했다. boundary의 6개 profile 및 cases의 추가 민감4모듈 2개 수치도 일치한다. 유한 로컬 측정과 I11의4초 한계를 미래 무손실·상한 보장으로 확대하지 않는다.

pB r4의 저장 XML은 LF/CRLF 각각89 PASS, independent10은9 PASS/1 call FAIL(ROOT_SQL_REENTRY), frame-harness-fix는1 PASS다. 문서는 최초 오류를 harness INVALID1로 보존하며 원 실행을10 PASS로 바꾸지 않는다. M01~M04 각 XML은 control L01 PASS 뒤 목표 call assertion FAIL1·ERROR/SKIP0이다. D08·L14·독립 no-effect CLEANUP_BEFORE_LOAN_BODY와 문서의 목표가 맞는다. 원 r1 K7/MASKED2/정책1, r2 K3/정책1, r3 K3/MASKED2/INVALID1은 해당 원문과 일치하며 최종 source kill 합계로 합산하지 않는다. pA M01/D08과 pB 독립4건도 구분했다.

## 원문 보존·범위·조립

- 최종 sha256.txt의 22개 항목을 raw SHA로 재계산해 모두 일치했다. manifest의 정확19 전부 실제 source bytes/크기와 일치하고 runtime7+시험8+문서4다. 제품·시험15의 source 경로는 pA `fix-r5/candidate/`다.
- 신규 설계는 boundary 조각과 byte 동일하다. cases는 실제 BASE blob + LF1 + cases-u2.md와 byte 동일하다. 배정표에서 추가11행을 제거하고 지정3행의 상태 칸만 되돌리면 BASE blob 전체가 복원된다. 그 밖 칸/이전 행 변경은 없다.
- phase1-preserved의17개와 r2-preserved의95개 항목을 실제 보존 사본에서 재hash했다. P1→final의 boundary/cases 변경은 최종 이력·계약·관측·잔여 gate에 해당하며 rows는 U2 세 행만, status-updates는 U2 progress 값만 달라졌다. D27 마무리·codec·inspector 행은 P1과 같다. `r2-to-final-docs.patch`는 여섯 입력 조각의 독립 unified diff를 생성했을 때 raw 전체가 동일했다.
- 신규 review는 preface·binding·구분선과 아래 네 원문으로 조립됐다. 문서에 기재된 각 offset에서 bytes를 잘라 실제 원 파일과 비교했고 각 원문은 한 번씩 끝까지 존재한다.

| 원문 | byte 수 | raw SHA256 |
| --- | ---: | --- |
| R1 report.md | 12347 | `4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e` |
| R2 recheck-r2.md | 8198 | `ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821` |
| R3 recheck-r3.md | 15399 | `8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a` |
| R4 recheck-r4.md | 11226 | `e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49` |

원문 경로는 모두 `build/g04-f3-hold-u2-product-review/` 아래다. 머리말은 네 시점의 판정·한계를 정확히 요약한다. runtime7 AST의 CREATE TABLE/INDEX/TRIGGER 문자열 multiset은 기존6파일 BASE와 동일하고 새 primitive DDL0, sys.exception/sys.exc_info 호출0도 정적으로 확인했다. 이는 문서의 제한된 사실 확인이며 제품 안전성 전수 재승인이 아니다.

문서4의 fenced/inline code를 제외한 상대 Markdown 링크26개가 BASE+정확19 가상 파일 집합에서 모두 해석된다. build/ Markdown 링크0이다. message는 `fix:` subject·최장70자, `git interpret-trailers --parse` 빈 출력이며 자동 attribution/서명 문구가 없다. 관리 lane/연결 부채·중첩·계약 결정·설계/cases/review/배정표 변경을 요약하고 HOLD 후속 종결을 유지한다.

## 고정 입력 raw SHA256

| 입력 | raw SHA256 |
| --- | --- |
| final/sha256.txt | `3fe9020fc09be3109b5669a18f352669a64fd5145274a3209f88b9d191684cf2` |
| final/manifest.json | `dd5d860fe99ae87fe9cb8a584d3e48bca658ed5b42ac3d703d4fd088600ea819` |
| final/candidate/g04-management-commit-boundary.md | `6091912a7ed79c8a6a5f8e965ccdd64dfd42da1cee047d58a886e3f49eeea0bf` |
| final/candidate/g04-unfinished-session-cases.md | `3cfbe1c80bc1384a622c15ff3319fa84e59367b7f0f1f1542e830485e36a2dad` |
| final/candidate/assignments.md | `3c22c9326f6a0c70349d8fc40304f96286092fa55e5c8820fe91505e4657ab8c` |
| final/candidate/g04-f3-hold-review.md | `93ec81296c5e8de634cd8e491136ea66e06762bb2a73b55b9a2f50798f087977` |
| final/r2-to-final-docs.patch | `988b0adfb13b5bb50996ef92d0041bbb3e88e16fd7149a21da5a105e38274c4b` |
| final/root-final-intake.json | `2e899205d33267c7e15c4b9e674882369f2b4191da6959f03c693f5beeaad02a` |
| final/message.txt | `6edb52621ab9cc73954ed2f9975ee575c72903f738d7323018edff3fdc059b0d` |

위 상대 입력은 `build/g04-f3-hold-u2-docs/` 아래다. 추가 직접 읽은 pA report는 `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`, seal은 `04a2707276a97c25c033eaed96da598ce9af486895fb0646b87e7691afaa20a9`다. fleet-events.log는 읽은 시점 raw `8782f6e5f388d7ac1103ef63719314023e9705986d1f71464888e9a3a6067244`(55486B)이고 후속 live append 불변을 주장하지 않는다. pB 네 입력 SHA는 위 표와 같다. 문서 후보는 raw=LF이며 원 보고와 공유 후보를 수정하지 않았다.

미실행: 제품/시험/DB·probe/변이·생성기·QA 도구 실행, 정확19 tree full·coverage·wheel·실3.11·새 CI/네트워크 조회·실장비/음성/모델/vault. read-only Git blob/목록/trailer parse와 stdlib AST/문자/hash/JSON/XML 대조만 수행했다. 쓰기는 이 보고서 하나이며 공유 파일/Git/배정표/다른 pane/위임/승인 UI 입력0이다. 이번 한정 문서 판정 OPEN0과 기존 결함 G04-F3-HOLD OPEN_S2는 서로 다른 상태다.
