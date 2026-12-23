CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 1 / S3 3 — GS-P01a(G02B-01) root 비작성자 검토 R1.
- privacy.py 후보는 C-G1~C-G5, GD-01~07, GD-23 A를 그대로 구현했다. 신규 시험 276행도 독립 재현했다.
- 변경 요청은 GPA-R1-01(S2) 하나다. 채택된 `test_secret_lifetime_ui.py:869` 한 줄 때문에 그 회귀 시험이 PRIVR-01 계열 helper 결함을 더는 판별하지 못한다.

# GS-P01a root 비작성자 검토 R1

- **검토자.** 오케스트레이터 rcy-claude04의 하위 에이전트다. 작성자는 rcy-claude-pa(조사·설계)와 rcy-claude-p9(이어받은 뒤 구현)이며, 검토자는 두 작성자가 아니다. 같은 모델이므로 D06 예외이고, 단독 최종 승인이 아니다.
- **저장.** 하위 에이전트의 .md 쓰기를 하네스가 막았다. root가 증거 hash를 대조한 뒤 이 본문을 저장했다.
  - `evidence/runs-summary.json` ca900f6d…
  - `evidence/analysis.json` 1dc2fae8…
  - `work/variants/test_rv869_refresh.py` 121c1c2c…
- **대상.** 작성자 report.md 809768af…(REVIEW_READY). 작성자 보고 §9의 산출 hash 22개는 모두 다시 계산해 일치했다. 후보 4파일(LF)은 다음과 같다.
  - privacy.py `ba778379…`
  - 신규 시험 `ac83599c…`
  - test_secret_lifetime_ui.py `29e3282c…`
  - 사례 문서 `d147db49…`
- **BASE.** main ddbb909.
- **규칙 이탈(공개).** 검토 초기에 BASE privacy.py 비교본을 지정 폴더 밖에 두 번 썼다.
  - `/tmp`에 쓴 것은 즉시 삭제했다.
  - scratchpad에 쓴 2개는 `evidence/`로 옮겼다.
  - 저장소 편집과 Git 쓰기는 0이다.

## 1. 발견

| ID | 심각도 | 요약 | 권고 |
| --- | --- | --- | --- |
| GPA-R1-01 | S2 | 869행 채택 뒤 `test_settle_privacy_checking_other_kind_cannot_mask_rejected_scope`가 PRIVR-01 계열 helper 결함을 놓친다(아래 §2 표). 원 1차 helper는 회복 단계 timeout으로 우연히 걸릴 뿐이다. 같은 intent 재요청(`_action("stt","refresh")`) driver 변형에서는 두 제품 모두 attempt1과 attempt1b가 고정 단언으로 FAIL해 판별력이 돌아온다 | root 재판정. (a) 현 node를 두고 낡은 캐시 모양을 보존하는 refresh driver node를 하나 더한다. 또는 (b) driver를 바꾼다. 어느 쪽이든 사례 문서의 "목적 유지" 문장을 고친다 |
| GPA-R1-02 | S3 | pending 중 같은 문맥 오류가 있을 때 view 응답이 도착하면 status가 PENDING이 아니라 오류 code가 된다(`_on_work_ready` 오류 우선 :1570, BASE 그대로). C-G2 문구와 다르다. allow·revoke는 비활성이라 권한 영향은 없다 | 오류 우선을 C-G2의 명시 예외로 계약에 적거나, 행을 더한다 |
| GPA-R1-03 | S3 | 사례 문서가 낡았거나 틀렸다. 아래 네 군데다 | 공개 전에 고친다 |
| GPA-R1-04 | S3 | GD-23 A의 부수 결과로 `reset_clock` commit 결과가 버려지면 두 가지가 생략된다. ① balance 재설정 표시 ② 다른 kind의 view 재조회(:1631-1635). 다른 kind에는 다음 재조회까지 이전 표시가 남을 수 있다. 실행 준비 때 다시 읽으므로 권한 영향은 없다(정적 추론) | 부수 결과 목록에 더한다 |

**869행 시험의 판별력(GPA-R1-01)**

| 조합 | 결과 |
| --- | --- |
| BASE판 시험 + attempt1b | FAIL(고정 단언). BASE판은 PRIVR-01 계열을 잡는다 |
| 후보판 시험 + attempt1b | **PASS**. 후보판은 놓친다 |

**사례 문서의 문제(GPA-R1-03)**
- ① 머리말이 DRAFT이고 E 열이 0이다.
- ② 입력 hash 4개가 실제와 다르다.
  - contract `2162becd…`, 실제 `cc36dc48…`
  - cases `c52187c7…`, 실제 `4df90e70…`
  - privacy.diff `2e61d9c9…`, 실제 `60da3d3f…`
  - takeover-notes `8f768abd…`, 실제 `dda65c1f…`
- ③ §7 helper 목록이 실제 import와 다르다.
- ④ 머리말 변경 파일 목록에 `test_secret_lifetime_ui.py`가 빠졌다.

**관찰(발견 아님).** RM-5(T·D에 `invalidate_kind` 추가)는 신규 모듈에서는 살아남는다. 다만 기존 관련 모듈 6개(정상본 1335 PASS)에서 55건이 KILLED다. 사례 문서 §10.1 (3)에 한 줄 더하기를 권한다. 신규 모듈 시간은 LF 62.8 s, CRLF 65.1 s다(수용됨).

## 2. 확인 요약

**계약 구현**
- C-G1~C-G6, GD-23 A의 위치와 실행 근거를 확인했다.
- 계약 밖 변화로 `select_session`의 `blockSignals`가 있다. 결과는 BASE와 같다.
- 전송, 동의 저장 쓰기, 네트워크는 0이다. audit hook에서 socket 이벤트 0을 확인했다.

**독립 재현**
- 신규 277 node: BASE에서 LF·CRLF 각 220 FAIL / 57 PASS, 후보에서 277/277이다.
- 검토자 변이 7개: RM-1 63, RM-2 6, RM-3 16, RM-4 70, RM-6 12, RM-7 16 KILLED. RM-5만 신규 모듈에서 살아남았다(관찰 참조).
- 결정성: 20 node × 10회 200 PASS. RM-2 6행 × 10회 60 FAIL.
- 정적 3종 PASS.

**ID·oracle**
- 유일 ID 276개가 계약 열거와 집합·순서 모두 같다. hand pin `eb2c98bf…`도 일치한다.
- 손 oracle은 독립적이다. 시험은 제품 렌더 함수나 상수를 import하지 않는다.
- RV-02는 해당하지 않는다(MainWindow·Library 0).

**실행 규칙**
- 시험 프로세스 41개를 돌렸다. 최저 RAM 9.86 GB, 커밋 여유 5.90 GB였다.
- 동시 실행은 최대 2개였다. HEAVY 재실행은 0이다.

## 3. 한계

- HEAVY(a11y 1254, 작성자 변이 MG1~9)는 다시 돌리지 않았다.
- 관련 12모듈 중 6모듈만 돌렸다.
- 실제 GUI, 실장비, Python 3.11, 원격 CI, 전체 suite·coverage는 미실행이다.
- GPA-R1-04는 정적 추론이다.
- 증거는 `build/gs-p01a/review-root-r1/`(runs, work, evidence)에 있다.
