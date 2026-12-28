# TEST-RESIDUAL-GUARD 검토 기록

- 단위: 시험 세션 끝에 남은 non-daemon thread를 찾아 그 thread를 처음 남긴 시험과 stack을 보이고 실패시키며, 실행 중 정체한 시험을 기한에 따라 dump·종료하는 잔류 감시를 `tests/conftest.py`에 둔다. 작성·검토 이력은 아래 원문 표의 검토 보고에 있다. 공개 준비 rcy-claude-p9(작성자), 공개 root rcy-claude04.
- 증거: 변이 22/22 KILLED(TRG r2 HEAVY). WRITER와 처음 함께 돈 합친 실행(판정 r5)은 잔류 process 검사 래퍼 아래 잔류 0이고, WRITER 새 두 모듈 69, 병합한 durability 모듈 152, TRG 모듈 54, 전체 suite 33,839 passed(junit 실패·오류·skip 0)다. 잔류 감시 출력은 어느 단계에도 없었다.
- 병합: `tests/integration/test_append_durability_crash.py`는 WRITER와 TRG가 함께 바꾼다. 충돌은 0이고 결과가 하나로 정해진다(pB 병합 재확인). 이 공개는 그 결과 bytes다.
- 사슬: 부모는 GF-10 공개 commit `ae1d14aa`(그 아래 UI-STALE `7feaaf18`, WRITER `13470007`)다. UI-STALE과 GF-10의 자체 CI는 각각 3.11 shard 하나가 runner 조건의 일시 실패로 판정됐다(`decision-ci-flake-r19.json`, `-r20.json`). 이 commit의 CI가 모두 통과하면 main을 이 commit으로 옮겨 세 단위를 함께 올린다.
- 5파일만 `ae1d14aa` 위에 얹은 tree는 `2bb73ccc`이고, 이 문서를 더한 commit tree는 공개 기록에 적는다.
- 원문 56개. 검토·보고·사후 관찰의 md는 아래에 원문 그대로 싣고, 로컬 절대 경로가 든 것과 설계·봉인·판정 기록은 hash만 싣는다.

| 범주 | 원문 | sha256 앞 16 | bytes | 본문 | 메모 |
|---|---|---|---|---|---|
| 설계 | `build/test-residual-guard/design.md` | `e3ec701ffed7702c` | 27890 | hash만 | 설계 r1 |
| 설계 | `build/test-residual-guard/design-v2.md` | `bd5755dfc07c61eb` | 26483 | hash만 | 설계 v2(판정 r2 수락) |
| 봉인 | `build/test-residual-guard/impl/case-space.md` | `a3ce4471d495bc19` | 14756 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/seal.txt` | `0327803b04be2b23` | 149 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/case-space-addendum-1.md` | `159be5ed722664a2` | 2058 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/case-space-addendum-1-seal.txt` | `5660c7d5fff660ce` | 168 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/case-space-addendum-2.md` | `85ff9aab81140184` | 1414 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/case-space-addendum-2-seal.txt` | `108efed9d67f6b9d` | 148 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/r2/case-space-addendum-3.md` | `c9b50f0675a23e1c` | 4335 | hash만 |  |
| 봉인 | `build/test-residual-guard/impl/r2/case-space-addendum-3-seal.txt` | `c85dde4232748336` | 184 | hash만 |  |
| 검토 | `build/test-residual-guard/review-p8-r1/report.md` | `e3054b29e58184de` | 10785 | 아래 원문 |  |
| 검토 | `build/test-residual-guard/review-p8-r2/report.md` | `ca4bcf93caceab33` | 6757 | 아래 원문 |  |
| 검토 | `build/test-residual-guard/review-p8-impl-r1/report.md` | `1a7263c8aeb64bff` | 8206 | 아래 원문 |  |
| 검토 | `build/test-residual-guard/review-pb-heavy/report.md` | `8b465696a88fc586` | 11049 | hash만 |  |
| 검토 | `build/test-residual-guard/review-pb-r2/report.md` | `dd69d997339c6a9c` | 4925 | 아래 원문 | r2 재확인(writer 판정 r16) |
| 검토 | `build/test-residual-guard/review-pb-r2/procs-recheck.txt` | `5352d16d297d50e7` | 66 | hash만 |  |
| 검토 | `build/def-writer-throughput/impl/r7/review-pb/review.md` | `a9bb8b50ffc6fa0f` | 6548 | 아래 원문 | WRITER r7·TRG r3 병합 재확인(pB); S3 판정은 root |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/HANDOFF.md` | `8cdcac5edc323c02` | 2416 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/report.md` | `9a91d2984a8ec026` | 7005 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/report-heavy-r403.md` | `03ab9bec70b52491` | 6618 | hash만 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r2/report.md` | `ef31a3b5889c3c9a` | 4566 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r2/heavy/slot-note.md` | `f041042565928b83` | 1150 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r2/heavy/report.md` | `3f134f0cdc6e02b4` | 3512 | 아래 원문 | 변이 22/22 KILLED |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r2/heavy/mutants-check.txt` | `1f97b4d49272aa9d` | 2603 | hash만 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r3/rebase-note.md` | `8be7143e2a1d728d` | 3424 | 아래 원문 | 5ff8dd44 재기준(실행 전 봉인) |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r3/rebase-note-seal.txt` | `858a380f07795671` | 119 | hash만 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r3/merge-record.md` | `81d8c4d89bde83f9` | 1430 | 아래 원문 | pyproject 충돌 0 |
| 구현·HEAVY 보고 | `build/test-residual-guard/impl/r3/report.md` | `a56ede889de587b8` | 3061 | 아래 원문 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/merge-record.md` | `a79b387689abe023` | 2081 | 아래 원문 | WRITER 뒤 test_append_durability_crash.py 병합 |
| 구현·HEAVY 보고 | `build/def-writer-throughput/impl/r6/heavy/slot-note.md` | `d0c49fa648c19814` | 3638 | 아래 원문 | 공통 슬롯 기록 |
| 사후 관찰 | `build/test-residual-guard/impl/case-space-post-1.md` | `abcbd01f780c2eab` | 2699 | 아래 원문 |  |
| 사후 관찰 | `build/test-residual-guard/impl/case-space-post-2.md` | `995c14f697c179dd` | 2825 | hash만 |  |
| 사후 관찰 | `build/test-residual-guard/impl/case-space-post-3.md` | `4bc8fb0bb89a809b` | 4221 | 아래 원문 |  |
| 사후 관찰 | `build/test-residual-guard/impl/case-space-post-4.md` | `b7e86d7b7d4cca69` | 3104 | 아래 원문 |  |
| 사후 관찰 | `build/test-residual-guard/impl/r2/post-1.md` | `6730147d12f88fb2` | 1505 | 아래 원문 |  |
| 사후 관찰 | `build/test-residual-guard/impl/r2/heavy/post-1.md` | `6af346918966352e` | 2199 | 아래 원문 | P-T1 고아 worker |
| 판정 | `build/test-residual-guard/decisions-r1.json` | `2ecae7fb336eac41` | 1079 | hash만 |  |
| 판정 | `build/test-residual-guard/decisions-r2.json` | `ebeac36f7850c4e4` | 564 | hash만 | 설계 수락 |
| 판정 | `build/test-residual-guard/decisions-r3.json` | `22e2d5868f4016b1` | 601 | hash만 | 구현 p9·검토 p8 |
| 판정 | `build/test-residual-guard/decisions-r4.json` | `ebf81be51452aa78` | 926 | hash만 |  |
| 판정 | `build/def-writer-throughput/decisions-r15.json` | `b1a0dadb2c38391a` | 1186 | hash만 | TRG 포함 |
| 판정 | `build/def-writer-throughput/decisions-r16.json` | `d7f13263a8e60132` | 904 | hash만 | TRG r2 수락 |
| 판정 | `build/def-writer-throughput/decisions-r17.json` | `91da3c754914068f` | 991 | hash만 | TRG 3-way와 작은 재실행 |
| 판정 | `build/def-writer-throughput/decisions-r18.json` | `6903c80d0def0f68` | 1558 | hash만 | HEAVY 결과 수락, P-T1, 공개 순서 WRITER → TRG |
| 판정 | `build/orchestrator-resource/decision-heavy-procs-r1.json` | `e11d3e1b4e87b425` | 1223 | hash만 | 잔류 검사 도구 수락 |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/combined-slot-note.md` | `f72570aa88ed09e7` | 5647 | 아래 원문 | 합친 실행 계획(실행 전 봉인) |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/combined-slot-note-seal.txt` | `64231df60489dd06` | 126 | hash만 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/combined-slot-note-addendum-1.md` | `55aa7b64d6edd53f` | 1535 | 아래 원문 | 추록 1: 기준 13470007, TEMP tree 기록 |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/combined-slot-note-addendum-1-seal.txt` | `29e1c5c3ef72fe1b` | 137 | hash만 |  |
| 구현·HEAVY 보고 | `build/test-residual-guard/publish-prep/combined-report.md` | `12e840ee66d38103` | 4257 | hash만 | 합친 실행 C0~C4(전체 33,839 passed, 잔류 0) |
| 사후 관찰 | `build/test-residual-guard/publish-prep/combined-post-1.md` | `cc1a9405abd2f5d8` | 1030 | hash만 | P-C1 시작 로그 줄(영향 0) |
| 사후 관찰 | `build/test-residual-guard/publish-prep/combined-post-1-seal.txt` | `36b5fb1264308722` | 123 | hash만 |  |
| 사후 관찰 | `build/test-residual-guard/publish-prep-r2/post-1.md` | `a1c11479ed25ddcb` | 1541 | 아래 원문 | P-R2-1 ae1d14aa의 status.py는 UI-STALE 공개분 |
| 사후 관찰 | `build/test-residual-guard/publish-prep-r2/post-1-seal.txt` | `89b3b06cda57127a` | 114 | hash만 |  |
| 판정 | `build/test-residual-guard/decisions-r5.json` | `898256ed50f124a6` | 956 | hash만 | 합친 실행 수락 |
| 판정 | `build/orchestrator-resource/decision-heavy-tree-location-r1.json` | `a08a574be5b7c2e5` | 541 | hash만 | HEAVY tree 위치 |

- 공개 파일:
  - `docs/testing/test-residual-guard-cases.md` `ba02c41b1e977f1f`
  - `pyproject.toml` `33495057b8cdde4e`
  - `tests/conftest.py` `869880306fd31bb7`
  - `tests/integration/test_append_durability_crash.py` `fdd45d849c4a1e08`
  - `tests/integration/test_residual_guard.py` `bef4b18b3fe70642`

## 검토: `build/test-residual-guard/review-p8-r1/report.md`

CHANGES_REQUESTED — OPEN S0 0 / S1 0 / S2 0 / S3 3 — TEST-RESIDUAL-GUARD 설계 v1 비작성자 검토 r1(rcy-claude-p8, root 배정 r295). 작성 rcy-claude-pb, 대상 `build/test-residual-guard/design.md` `e3ec701ffed7702c`. 판독과 소스 확인만 했다(시험 실행 0). 검토자 판정이며 최종 승인이 아니다

- **맞는 것(직접 확인):**
  - **CPython 종료 순서:** `threading._shutdown`이 `_threading_atexits`를 `reversed`로 부른 뒤 non-daemon을 join한다(3.13.1 소스). 그래서 R-A1(stdlib `concurrent.futures`를 먼저 import한 뒤 등록)이 `_python_exit`의 무한 join보다 앞선다.
  - **pytest 9.2 faulthandler:** `faulthandler_exit_on_timeout` ini가 있고, `pytest_exception_interact`·`pytest_enter_pdb`가 타이머를 취소한다. 실패한 시험의 남은 단계가 감시 밖이라는 "추가 발견"은 맞다.
  - **pytest-cov 7.1:** `pytest_runtestloop` 안에서 보고와 fail-under를 끝낸다. 그래서 가의 `os._exit`가 coverage json을 잃지 않는다.
  - **CI 로그:**
    - 4eea3ec3 3.11: 요약 16:38:55Z → 취소 16:48:59Z
    - dd16430c 3.11: 요약 16:53:33Z → 취소 17:06:38Z
    - 두 로그 모두 잔류 이름 `recoryn-writer/sealer-w0/w1`이다(G15-START 실패 행). 설계 §2와 같다.
  - **TEST-QT-02 위 설계:** root가 적은 `1822c692`는 체인의 TQL-02 commit이다. 그 `tests/conftest.py`(sha256 `377864d6`)가 설계의 기반 bytes와 같다.
    - `test_qtl2_guard_04_wiring`은 `pytest_configure`에 `config.pluginmanager.register`와 `_FixtureOwner()`가 **있는지만** 본다. 그래서 등록 한 줄을 더해도 깨지지 않는다.
  - **오탐 처리:** daemon·`_DummyThread`·QThread 제외, idle executor 깨움, 작업 중 worker·긴 Timer 실패가 인터프리터가 실제로 join하는 집합과 같다.
  - **값:** G 120 s, T_test 1200 s(r16·u2 run을 62%에서 죽이지 않음), 600 s 진단 유지는 근거가 있다.
- **고칠 것(S3 셋):**
  - **S3-1:** R1의 건강 thread `recoryn-health-<sid>`(`daemon=False`)가 제품 non-daemon 목록(§3.6)과 오탐 표(§5)에 없다. 스레드를 세는 기존 시험 목록(§3.7)에도 R1의 `test_health_checkpoint_thread.py:124`가 없다.
    - 구현 기준 `1822c692`의 부모가 R1 공개 commit `39a50de`라, guard가 돌 tree에는 이 thread가 있다.
  - **S3-2:** 기준 진술이 낡았다. 설계 §1은 TQL-02를 "공개 대기, 부모 `f04acb9d`"로, 목록은 main `1872e6c` 기준으로 적었다.
    - 실제 구현 기준은 `1822c692`(TQL-02, 부모 R1 `39a50de`)다.
    - 줄 번호와 목록, 그리고 전체 suite probe(§9)의 tree를 이 기준으로 다시 잡아야 한다.
  - **S3-3:** 변이에 빠진 것이 있다. watchdog이 non-daemon인 경우, R-A7 종료 타이머 없음, R-B2 진단 반복, notice 1 s 문턱, process pool 깨움, logstart 박동 없음(§3).

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 대상 | `build/test-residual-guard/design.md` `e3ec701ffed7702c` |
| 근거 | `build/ci-time-budget/proposal.md`(설계가 읽은 판 `28767fba`, 배정 인용 `52c3cdc1`), 판정 `build/ci-time-budget/decisions-r1.json`(guards → 이 단위, TQL-02 main 뒤 구현, GC-P03 지금 채택) |
| 확인한 것 | `.venv`(3.13.1)의 `threading._shutdown`, `_pytest/faulthandler.py`(9.2), `pytest_cov.plugin.CovPlugin.pytest_runtestloop`(7.1) 소스 |
| | `build/ci-evidence/4eea3ec3-core311.log`(`485ec3c2`)·`dd16430c-core311.log`(`aa07e75b`)의 요약·취소 줄과 잔류 이름 |
| | `git --no-optional-locks`로 `1822c692`(TQL-02)·`39a50de`(R1)·`1872e6c`(main)의 `tests/conftest.py`, `recording.py`, `test_qt_lifetime_guard_ui.py`, 스레드 세는 시험 grep |
| 하지 않은 것 | 시험·probe 실행, 3.11 인터프리터 확인(설계가 introspection으로 함) |

## 1. 지정 항목별 판단

### 1.1 세션 끝 잔류 non-daemon 빠른 실패 규칙과 오탐

- **대상 집합(R-A2):** `daemon is False` 그리고 살아 있음, main 제외다. 인터프리터 `_shutdown`의 join 집합과 같다.
  - `_thread.start_new_thread`·`_DummyThread`·QThread가 대상이 아닌 것도 맞다.
- **executor 깨움(R-A3):** `_python_exit`의 앞 두 단계(`_shutdown=True`, queue에 `None`)만 비차단으로 먼저 한다. 그래서 idle worker는 끝나고 작업 중 worker만 남는다. 오탐을 만들지 않는 올바른 모양이다.
  - asyncio 기본 executor도 `ThreadPoolExecutor`라 같은 길로 간다.
- **대기 중 끝난 잔류(R-A5):** notice만이다. G(120 s) 안의 느린 종료(closure 51 s)를 실패로 바꾸지 않는다. 판단에 동의한다.
- **R1 건강 thread(→ S3-1):** `recoryn-health-<sid>`는 non-daemon이다(`39a50de` `recording.py:901-902`).
  - 정상 경로에서는 stop·`join_writer`와 소비자 수명에 묶여 끝난다(R1 계약 판독).
  - 녹음을 멈추지 않고 끝난 시험에서는 writer·sealer와 함께 잔류가 된다. 대상이 맞고 오탐이 아니다. 다만 목록과 probe 기대에 넣어야 한다.

### 1.2 정지 감시와 `faulthandler_timeout` 600 s의 관계

- **지금:** 600 s 덤프만 있고 종료는 없다. 실패 뒤 남은 단계는 감시가 없다.
- **설계:**
  - pytest C 타이머를 1200 s + exit로 바꾼다(R-B1).
  - 600 s 덤프는 Python watchdog이 맡는다(R-B2).
  - 실패 뒤 단계와 시험 밖은 watchdog의 1260·1200 s가 맡는다(R-B3).
  - 진단(600)과 종료(1200)를 나눈 것은 r16·u2(62%에서 600 s 덤프 뒤 스스로 실패하고 계속됨) 증거와 맞는다.
- **바뀌는 점(관찰 O-1):** 지금은 GIL을 쥔 정지에서도 C 타이머가 600 s에 덤프한다.
  - R-B2는 Python thread라 GIL을 쥔 정지에서는 600 s 덤프가 없고, 1200 s C 타이머의 덤프+종료만 남는다. 진단이 늦어지는 것뿐이라 막지는 않는다.
  - 설계 §12의 "덮지 못하는 것"에 이 한 줄을 더하면 정확하다.
- **TQL-02 `_watched`:** ini를 읽어 같은 값을 쓴다(`tests/conftest.py:253-276`, `1822c692`). 변경 0이 맞다.

### 1.3 4eea3ec·dd16430 CI 로그 대조

- 시각과 잔류 이름은 §0 요지와 같다.
- **덧붙임(관찰 O-2):** 두 run은 pytest 시간 1:49:07·1:45:54에 설치 시간을 더하면 job 120분 상한에 닿는다. 그래서 "10·13분 뒤 취소"는 정지 길이가 아니라 job timeout 시각이다.
  - 잔류 non-daemon이 join을 영원히 막았다는 해석은 로그의 잔류 이름과 맞는다.
  - 설계대로면 요약 + 120 s에 종료 코드 1(실패)로 끝난다.
- **GC-P03와의 순서(관찰 O-3):** 판정은 job 상한을 150분으로 올리는 GC-P03를 **지금** 채택했다. 이 단위는 TQL-02 main 뒤다.
  - 그 사이에 잔류 정지가 생기면 취소까지 150분이 걸린다. 설계 §6의 "150분 상향은 이 단위 뒤에만 안전"과 판정 순서가 어긋난다.
  - root가 알고 받아들일 위험으로 적는다.

### 1.4 R1이 더하는 health thread(→ S3-1)

- **§3.6 제품 non-daemon:** writer·sealer·executor 둘만 적었다. `recoryn-health-*`를 더한다.
- **§5 오탐 표:** non-daemon이고 정상 종료 경로에서 join됨을 적는다.
- **§3.7 스레드 세는 시험:** `1822c692` 기준으로 다시 센다.
  - `test_health_checkpoint_thread.py:124`(R1, `recoryn-health` 접두 필터)가 더해진다. watchdog 이름은 접두가 달라 영향 0이다.
  - 줄 이동: isolation `1899` → `1945`, seal_mutex `1737` → `1741`
  - `tests/conftest.py:159`(TQL 이름 사전)도 목록에 넣으면 완전하다.
- **§9 전체 suite probe:** R1이 들어간 tree(`1822c692` 이상)에서 돌아야 한다. 건강 thread의 정상 종료가 G 안인지도 probe 기대에 넣는다.

### 1.5 TEST-QT-02 conftest 위 설계인지(→ S3-2)

- **bytes는 맞다:** `1822c692:tests/conftest.py` = `377864d6` = 설계 기반.
- **진술이 다르다:**
  - 설계 §1은 TQL-02를 "공개 대기, 부모 `f04acb9d`"로 적었다. 실제 체인은 `f04acb9` → `39a50de`(R1) → `1822c69`(TQL-02)다.
  - §3·§9의 목록·줄 번호는 main `1872e6c`(TQL-01) 기준이다.
- **요구:** 구현 기준을 `1822c692`(또는 그때의 체인 맨 위)로 적고, 목록을 그 tree에서 다시 낸다.
- **wiring:** 등록 한 줄 추가는 `test_qtl2_guard_04_wiring`(존재 단언만)을 깨지 않는다. 설계 §9 판단이 맞다.

## 2. 변이(S3-3)

설계 G1~G15 외에 다음을 권한다.

| 제안 ID | 변이 | 죽일 행 |
|---|---|---|
| G16 | watchdog을 non-daemon으로 | 7.1 "잔류 없음" 행. watchdog 자신이 잔류가 되어 실패하거나 종료를 막는다 |
| G17 | R-A7 종료 타이머 없음 | R-A7 행(종료 단계 정지가 T_fin에 끝남) |
| G18 | R-B2 진단이 5 s마다 반복 | 진단 행의 "덤프 1회" |
| G19 | notice 1 s 문턱 뒤집기(늘 또는 안 함) | idle worker·짧은 Timer 행의 notice 개수 |
| G20 | process pool 깨움 없음 | "suite에 0, 행으로 고정"이라 적은 process pool 행. 행을 실제로 두고 죽인다 |
| G21 | logstart 박동 없음(시험 안 backstop 기준점이 앞 시험) | `-p no:faulthandler` call 정지 행의 벽시계 하한 |

- **pdb 행:** 수동이라 변이로 덮을 수 없다. 설계가 수동이라 적었다.

## 3. 기존 시험 영향

| 대상 | 판단 |
|---|---|
| TQL-02 wiring | 영향 없음(확인) |
| 스레드 세는 시험 | 영향 없음. 목록은 S3-1대로 다시 센다 |
| 자식 pytest 둘 | 자식 timeout(40 s)이 G보다 먼저라 지금과 같다 |
| `faulthandler_timeout` 600을 적은 주석·문서 | `test_append_durability_crash.py:278`의 "inside faulthandler_timeout=600" 주석이 R-B1 뒤 낡는다. 바뀔 파일이나 후속 문서 정리에 적는다(관찰 O-4) |
| 시간 민감 시험 | 시험당 `enumerate()` 한 번과 5 s daemon. 영향 미미 판단에 동의한다. 측정은 probe 몫이다 |

## 4. 요약 표

| ID | 심각도 | 요지 |
|---|---|---|
| S3-1 | S3 | R1 non-daemon 건강 thread와 R1 스레드 시험이 목록(§3.6·§3.7·§5)·probe 기대에 없음 |
| S3-2 | S3 | 구현 기준이 `1822c692`(부모 R1)인데 설계는 "부모 `f04acb9d`"와 main `1872e6c` 목록·줄 번호 |
| S3-3 | S3 | 변이 G16~G21 |
| O-1 | — | GIL 쥔 정지의 600 s 덤프가 1200 s로 늦어짐(한계 목록에 추가) |
| O-2 | — | 두 run의 "10·13분"은 job 120분 상한 시각 |
| O-3 | — | GC-P03(150분)이 이 단위보다 먼저 들어가는 동안의 정지 비용 |
| O-4 | — | `faulthandler_timeout=600` 주석 낡음 |

## 5. 운영

- **쓰기:** `build/test-residual-guard/review-p8-r1/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 네트워크, 자동 메모리

## 검토: `build/test-residual-guard/review-p8-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0, 관찰 3 — TEST-RESIDUAL-GUARD 설계 v2 비작성자 재확인 r2(rcy-claude-p8, root 배정 r333). 작성 rcy-claude-pb. 대상 `design-v2.md` `bd5755dfc07c61eb`. 판독만 했다(실행 0). 검토자 판정이며 최종 승인이 아니다

- r1 검토(`../review-p8-r1/report.md` `e3054b29e58184de`)의 S3 셋은 모두 닫혔다.
  - **S3-1:** R1 `recoryn-health-<sid>`(non-daemon)가 제품 목록·오탐 표·제품 모양 행에 들어갔다. `test_health_checkpoint_thread.py:124`도 스레드 세는 시험에 들어갔다.
  - **S3-2:** 기준이 `1822c692`로 옮겨졌고, 줄 번호·해시·사슬 진술이 그 tree와 맞는다.
  - **S3-3:** 변이 G16~G21이 제안 여섯과 하나씩 같고, 각 변이를 죽일 행이 §7에 있다.
- r1 관찰 O-1~O-4와 판정의 덧붙임(주석 정리, 150분 위험)도 반영됐다.
- 새 관찰 셋(심각도 없음): G16 죽임 행의 전제 문구, Timer 개수, FU-F4와 겹칠 때의 줄 이동

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 대상 | `build/test-residual-guard/design-v2.md` `bd5755dfc07c61eb`(pB) |
| 판정 | `decisions-r1.json`(S3-1~3, 주석 정리 구현 범위, 150분 위험) |
| 앞 검토 | `review-p8-r1/report.md` `e3054b29e58184de`(CHANGES_REQUESTED S3 3, O 4) |
| 대조 | `1822c692`(TEST-QT-02) tree. 사슬 머리 `c71281ec`(07B)까지 `git diff --name-only` |
| 방법 | 판독, `git --no-optional-locks show`·`grep`·`diff`. 실행 0, 하위 에이전트 0 |

## 1. r1 발견의 닫힘

| r1 | 판정 | 근거(`1822c692`) |
|---|---|---|
| **S3-1** R1 health thread 누락 | **닫힘** | `app/recording.py:899-903`의 `name=f"recoryn-health-{self.session_id}"`, `daemon=False`는 v2 §3.6 표 `:901-902`와 맞다. `_join_workers :1365`는 writer·health·sealer를 한 deadline 안에서 join한다(v2 §3.6). 오탐 표 §5에 정상 stop이면 잔류 0, stop하지 않은 시험이면 맞는 실패로 들어갔다. 제품 모양 행 §7.1에 writer·sealer·health 셋이 잔류면 exit 7, 정상 stop이면 0으로 들어갔다. `test_health_checkpoint_thread.py:124`(`recoryn-health` 접두 필터)는 §3.7에 있다 |
| **S3-2** 기준·사슬 진술 | **닫힘** | 사슬 `1822c692` ← `39a50dee` ← `f04acb9d` ← `204a880f`(git log 일치). `tests/conftest.py` sha256 앞 8자 `377864d6` 일치. `pyproject.toml:47` `faulthandler_timeout = 600` 일치. `test_append_durability_crash.py:273-278` 주석의 "faulthandler_timeout=600"(`:278`) 일치. 위 사슬이 guard 대상 파일(`tests/conftest.py`·`pyproject.toml`·`recording.py`·`test_append_durability_crash.py`)을 건드리지 않는다는 진술은 v2가 적은 `0014f646`·`5bf2dd2b`뿐 아니라 그 뒤 `24bde6da`(GS-P11b)·`c661d6b`(07)·`c71281ec`(07B)까지 성립한다(`git diff --name-only 1822c692 c71281ec`에 넷 모두 없음) |
| **S3-3** 변이 누락 | **닫힘** | G16 non-daemon watchdog, G17 R-A7 타이머 없음, G18 R-B2 반복, G19 notice 1 s 문턱, G20 process pool 깨움 없음, G21 logstart 박동 없음이 r1 제안 여섯과 같다. 죽일 행은 각각 §7.1 "watchdog 자신"·"R-A7 종료 단계 정지"·§7.2 "진단 1회"·§7.1 A축의 문턱 위·아래 두 값·"idle process pool"·§7.2 "backstop 벽시계 하한"이다 |
| O-1 GIL 쥔 정지 진단 지연 | 반영 | §12 |
| O-2 "10·13분"의 뜻 | 반영 | §2(job 120분 상한 시각, 정지 길이는 모름) |
| O-3 150분 비용 | 반영 | §0·§6·§12 |
| O-4 주석 | 반영 | §10(값은 그대로, 문구만) |

- **스레드 세는 시험(§3.7) 대조:** `threading.enumerate()`·`active_count()`를 쓰는 곳 여섯(`conftest.py:159`, `test_append_durability_crash.py:240`, `test_health_checkpoint_thread.py:124`, `test_management_commit_isolation.py:1945`, `test_seal_mutex.py:1741`, `test_manual_model_ui.py:622`)이 grep 결과와 같다.
- **`Thread.start`를 바꾸는 시험:** v2가 적은 셋(`test_health_checkpoint_thread.py:499-509`·`:610-620`, `test_seal_mutex.py:1728-1737`) 말고 `test_management_codec_no_io.py:118`도 grep에 걸린다. 그러나 자식 프로세스 스크립트 문자열 안(모듈 수준 `sys.addaudithook`)이라 guard 플러그인이 실리지 않는다. 그래서 누락이 아니다.

## 2. 관찰(심각도 없음)

- **O-1 G16 죽임 행의 전제:**
  - R-B3은 watchdog이 "가의 콜백 시작에서 멈춘다"고 한다. G16(non-daemon watchdog)이 "watchdog 자신" 행(잔류 없는 run의 guard 줄 0, 종료 < 5 s)에서 죽으려면 "멈춘다"가 **감시만 멈추고 스레드는 살아 있음**이어야 한다. 그러면 non-daemon watchdog이 R-A2 대상으로 남아 G 뒤 exit 7이 된다.
  - 구현이 "멈춘다"를 스레드 종료(Event set → 곧바로 루프 탈출)로 읽으면, non-daemon watchdog도 1 s 안에 끝난다. 그러면 notice 0·종료 < 5 s로 G16이 살아남는다.
  - 문구를 "콜백 시작에서 감시를 멈추되 스레드는 끝내지 않는다(daemon이라 인터프리터와 함께 사라진다)"로 고정하기를 권한다. 아니면 in-process 구조 단언 행(`watchdog.daemon is True`)을 더한다.
- **O-2 Timer 개수:** 표 0은 "시험에 7곳"이라 하지만 §3.8 목록과 `1822c692` grep은 6곳이다(`test_health_checkpoint_thread.py:826`, `test_seal_backpressure.py:1407`·`:1479`, `test_gsp01b_safe_reads_ui.py:1298`, `test_qt_lifetime_guard_ui.py:185`·`:285`). 판정(모두 G 안)은 같다.
- **O-3 FU-F4와 겹칠 때(구현 순서 참고):**
  - DEF-G15-R1-FU-F4(p8, 사슬 끝 시험 commit 예정)는 `test_health_checkpoint_thread.py`에 줄을 더한다. 그래서 v2가 가리키는 `:124`·`:499-509`·`:610-620`·`:826`이 밀린다. 구현 문서에서는 함수 이름(`health_threads`, L6·T3 행, F5d)으로 가리키기를 권한다.
  - FU-F4가 더하는 시험 스레드는 행 안에서 join된다. 그래서 세션 끝 잔류 0 기대와 맞는다.
    - O2의 `r1-o2-feeder`(non-daemon, `join(15)`)
    - F8 `held_root`의 holder(release Event, `join(10)`)
  - FU-F4의 `HealthThreadGate`(track_health)는 스레드를 만들지 않는다.

## 3. 요약 표

| ID | 대상 | 심각도 | 요지 |
|---|---|---|---|
| r1 S3-1~S3-3 | §3·§5·§7·§8 | 닫힘 | health thread, 기준 `1822c692`, 변이 G16~G21 |
| O-1 | R-B3·G16 | — | "멈춘다"의 뜻을 고정하거나 daemon 구조 단언 행 |
| O-2 | 표 0·§3.8 | — | Timer 7 → 6 |
| O-3 | §3.7·§3.8 | — | FU-F4 뒤 줄 이동, 함수 이름으로 가리키기 |

## 4. 운영

- **쓰기:** `build/test-residual-guard/review-p8-r2/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 네트워크, 자동 메모리
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/test-residual-guard/review-p8-impl-r1/report.md`

ACCEPTABLE(가벼운 부분) — OPEN S0 0 / S1 0 / S2 0 / S3 0, 관찰 2 — TEST-RESIDUAL-GUARD 구현 코드 검토 r1(rcy-claude-p8, root 배정 r360). 작성 rcy-claude-p9. 대상 `build/test-residual-guard/impl/report.md` `9a91d2984a8ec026`, 후보 5파일(`candidate.diff` `3ad53afc27d770f6`). 판독 + 단일 모듈 실행 3회. 변이 22·영향 모듈 묶음·전체 suite probe는 p9의 HEAVY 차례라 이 검토 밖이다. 검토자 판정이며 최종 승인이 아니다

- **봉인 선행:** 경우의 수 봉인(15:08:31Z) → 첫 코드 파일(15:08:38Z, `pyproject.toml`·주석). 추록 둘은 시험 모듈·첫 실행 전, 사후 기록(post-1)은 고침 전이다. 파일 시각과 일치한다.
- **설계 v2·판정 r2·r3 정합:** 세션 끝(R-A1~A9), 실행 중(R-B1~B5), 관찰 셋(O-1 감시만 멈춤 + daemon 구조 행 S03, O-2 Timer는 사슬 머리 7곳, O-3 줄 번호 0)이 구현과 맞다.
- **거짓 실패 확인:** 후보 conftest·pyproject를 실은 `93ea258b` tree에서 잔류 위험이 있는 기존 모듈 셋을 하나씩 돌렸다. 모두 exit 0이고, 부모 stderr·stdout의 `TEST-RESIDUAL-GUARD` 줄은 0이다.
- **관찰 둘(심각도 없음):** watchdog의 flush thread 시작 실패 처리, MJ1형 실제 사례를 전체 probe에 쓰기

## 0. 입력과 방법

| 항목 | 값 |
|---|---|
| 판정 | `decisions-r2.json`(설계 v2 수락, 관찰 셋), `decisions-r3.json`(p9가 마침, 검토 p8) |
| 설계 | `design-v2.md` `bd5755df`, 내 재확인 `review-p8-r2/report.md` `ca4bcf93`(관찰 셋) |
| 후보 | `tests/conftest.py` `869880306fd31bb7`(`_ResidualGuard`, `pytest_addoption`, 등록 한 줄), `pyproject.toml` `e4b87818e3f49fb0`(`faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`), `test_append_durability_crash.py` 주석, 새 `test_residual_guard.py`(53 node), 사례 문서 |
| 방법 | 코드 판독, 봉인 파일 시각 대조, `git --no-optional-locks grep`(Timer 수), 단일 모듈 실행 3(한 번에 하나, 시작 커밋 여유 8.1~8.3 GB) |

## 1. 봉인 순서

| 파일 | 시각(KST) |
|---|---|
| `case-space.md`·`seal.txt` | 00:08:31(= 15:08:31Z) |
| `candidate/pyproject.toml`, `candidate/tests/integration/test_append_durability_crash.py` | 00:08:38 |
| `case-space-addendum-1.md` | 00:11:10 |
| `case-space-addendum-2.md` | 00:14:30 |
| `case-space-post-1.md` | 00:18:32 |
| `candidate/tests/conftest.py`, `candidate/tests/integration/test_residual_guard.py`(최종) | 00:18:44 |

- 코드보다 경우의 수가 먼저이고, 사후 기록(P-1 출력 경로, P-2 B08)은 고침 12초 전이다. 맞다.

## 2. 코드 대 설계(`tests/conftest.py`)

| 설계 | 구현 | 판정 |
|---|---|---|
| R-A1 `threading._register_atexit`, `concurrent.futures.thread`·`.process` 먼저 import(역순이라 먼저 돎), 없으면 unconfigure(trylast) 대체 | `pytest_configure`에서 두 모듈 import 뒤 등록, `at_exit_registered`가 거짓이면 `pytest_unconfigure`(trylast)에서 `_at_exit()` | 맞음 |
| R-A2 대상 = main 아님·non-daemon·살아 있음 | `targets` 같은 식(현재 thread 제외) | 맞음 |
| R-A3 thread·process pool 깨움(비차단) | `_wake_pools`: `_global_shutdown_lock` 아래 `_shutdown = True` + 각 queue `None`, process `_global_shutdown` + 각 wakeup | 맞음(S01이 비공개 이름 존재를 단언) |
| R-A4 0.1 s 조각, G 120 s, 상태 2면 10 s, 대기 중 Ctrl+C는 곧바로 보고 | `alive[0].join(0.1)` 고리, `status == 2`면 interrupted grace, `KeyboardInterrupt` 갈래 | 맞음 |
| R-A5 끝난 잔류는 대기 ≥ 1 s일 때만 notice | `targets and waited >= notice_s` | 맞음 |
| R-A6 헤더·스레드 줄·전체 dump·`os._exit(상태 또는 7)` | `_residual_exit` | 맞음 |
| R-A7 통과면 `dump_traceback_later(300, exit=True)` | `final > 0`이면 같음, `file=self.err_fd` | 맞음 |
| R-A8 logfinish마다 처음 본 non-daemon에 nodeid(`WeakKeyDictionary`) | 같음 | 맞음 |
| R-A9 `-p no:test-residual-guard`면 0 | `register(_ResidualGuard(), name)`이고, 부수효과는 플러그인 자기 `pytest_configure`(historic 호출) 안. 차단되면 register가 None | 맞음 |
| R-B1 pyproject 2줄 | `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`(실행 tree에서 확인) | 맞음 |
| R-B2·B3 진단 600 s 시험당 1회, 시험 안 backstop 1260 s, 시험 밖 phase 1200 s, daemon, 박동 목록, pdb 멈춤 | `_watch`(주기 `min(5, max(0.05, 최소/10))`), `diagnosed` 표지, 박동 hook 여덟, `pytest_enter_pdb`·`leave_pdb` | 맞음 |
| (판정 r2 O-1) 콜백은 감시만 멈추고 watchdog은 끝내지 않음 | `_at_exit`: `self.monitoring = False`만. watchdog은 `continue`로 남음. S03이 daemon을 단언 | 맞음. G16(non-daemon watchdog)이면 `targets`에 들어 G 뒤 exit 7이 된다 |
| (판정 r2 O-2) Timer 수 | 사슬 머리 `93ea258b` grep 7곳(`test_desktop_stop_retry.py:472`가 더해짐). 내 r2 관찰의 6곳은 `1822c692` 기준이었다 | 맞음 |
| (판정 r2 O-3) 줄 번호 대신 함수 이름 | 문서·주석·시험의 guard 관련 줄 번호 참조 0 | 맞음 |
| 출력 경로(post-1 P-1) | configure에서 `os.dup(2)`한 사본에 `os.write`. pytest 잡기가 configure 동안 멈춰 있는 것은 pytest 자체 faulthandler 플러그인과 같은 전제다 | 맞음(새 모듈 B행이 자식 stderr에서 줄을 본다) |

## 3. 거짓 실패 확인(단일 모듈, `runs/summary.txt`)

- **tree:** `git archive 93ea258b` + 후보 5파일. 실행 tree의 conftest sha `869880306fd31bb7`, pyproject `e4b87818e3f49fb0`, `_ResidualGuard` 1개를 확인했다(scratch, 끝나고 지움).

| 모듈 | 고른 이유 | 결과 | guard 줄 |
|---|---|---|---|
| `tests/ui/test_models_ui.py` | 컨텍스트 관리 없이 만든 시험 executor(오탐 표의 예) | **6 passed**, exit 0, 전체 1 s | 0(idle worker가 깨워져 1 s 안에 끝남) |
| `tests/integration/test_desktop_stop_retry.py` | 새 Timer(`cancel_after`), 실제 recorder | **40 passed**, exit 0 | 0 |
| `tests/integration/test_seal_mutex.py` | `threading.Thread.start` 교체, `recoryn-` 접두 thread 세기, 4eea3ec 잔류 사례의 모듈 | **104 passed**, exit 0(264 s) | 0 |

- p9 실행(새 모듈 LF·CRLF 53/53, TQL guard 모듈 13/13, 부모 guard 줄 0)과 합치면, 가벼운 범위에서 기존 시험의 거짓 실패는 보이지 않았다.
- 전체 suite probe(설계 §9)는 p9의 HEAVY 차례다.

## 4. 관찰(심각도 없음)

- **O-1 watchdog의 flush thread 시작 실패:**
  - `_flush(timeout=2.0)`은 진단·종료 직전에 새 thread(`pytest-residual-guard-flush`)를 시작한다.
  - 시험이 `threading.Thread.start`를 잠깐 바꾸는 창(`test_health_checkpoint_thread.py`의 L6·T3, `test_seal_mutex.py`)에서 진단(600 s)이나 종료가 겹치면, `start()`가 실패해 watchdog thread가 예외로 끝난다.
  - 그 예외는 `threading.excepthook`으로 가는데, R1 rig의 `hooks` fixture는 이를 모아 0을 단언한다. 그래서 보호를 잃고 그 시험이 실패한다.
  - 겹칠 확률은 매우 낮다(바꾸는 창은 ms, 진단은 600 s). `worker.start()`를 try로 감싸 실패하면 직접 flush로 내려가기를 권한다.
- **O-2 실제 잔류 사례:**
  - 이 검토와 같은 시간에 돈 FU-F4 HEAVY 묶음에서, R1 변이 MJ1(health thread가 끝나지 않음)의 pytest가 결과를 낸 뒤 non-daemon thread 때문에 종료에서 9분 넘게 멈췄다(guard 없는 conftest, 내가 끝냄. `build/def-g15-r1-fu-f4/report.md` §5).
  - guard가 있었다면 G(120 s) 뒤 이름과 stack을 남기고 exit 7이 된다.
  - 전체 probe나 변이 묶음에서 이 모양(R1 MJ1을 적용한 `test_health_checkpoint_thread.py` 두 행)을 "guard 켬 → exit 7, 세 이름 보고"의 실제 사례 행으로 한 번 돌려 보기를 권한다. 합성 행 A30(제품 모양)과 같은 성질을 실제 제품 결함으로 보이는 셈이다.

## 5. 운영

- **쓰기:** `build/test-residual-guard/review-p8-impl-r1/`(이 보고, `tools/run_one.sh`, `runs/`)
- **0인 것:** 저장소 파일 변경, Git 쓰기, 하위 에이전트, 자동 메모리, 네트워크
- 읽기 전용 git은 `--no-optional-locks`로 했다.

## 검토: `build/test-residual-guard/review-pb-r2/report.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1 — TEST-RESIDUAL-GUARD r2 비작성자 재확인(rcy-claude-pb, root 순서 r461, 판정 r4 `ebf81be51452aa78`·r15 `b1a0dadb2c38391a`). 작성 rcy-claude-p9. 대상은 `impl/r2/report.md` `82912f30ecb7ba4b`, `candidate.diff` `ca40fefe2fedfa76`. 내 HEAVY 확인(`review-pb-heavy/report.md` `8b465696`)의 S3 둘을 고쳤는지 본다. 자기 최종 승인 아님.

# TEST-RESIDUAL-GUARD r2 재확인

## 0. 판정 요지

- **S3-1(G5) 닫힘.**
  - G5를 시험 빈틈(생존)으로 기록하고, 그것을 가르는 새 행 A04c를 더했다. `mutants/G5.json`의 expect도 A04 → A04c로 바꿨다(편집은 그대로).
  - A04c는 G5를 목표 단언에서 죽인다. 내 실행으로 확인했다(§2).
- **S3-2(G10) 닫힘.**
  - 봉인 사상 G10 → B15가 틀렸음을 사례 문서 §7에 적었다. 사후 정정 expect는 [B06, A25]이고, 이 정정이 보조 실행 결과 뒤에 했다는 사실도 밝혔다. 새 행은 0이다.
  - 보조 실행 `impl/runs/mutmod-G10/junit.xml`에서 G10 아래 B06·A25가 둘 다 `AssertionError`로 실패한다. B06은 단계 이름(`'test test_case.py::test_x' == 'sessionfinish'`), A25는 귀속이다.
- **집계 문장:** "봉인 사상 기준 죽임 20/22"이고 "21/22나 22/22라고 쓰지 않는다". 내 HEAVY 확인의 권고 문장과 같다.
- **후보 bytes:**
  - r1 → r2에서 바뀐 것은 `test_residual_guard.py`와 사례 문서 둘뿐이다(`diff -rq`).
  - `tests/conftest.py` `869880306fd31bb7`, `pyproject.toml` `e4b87818e3f49fb0`, crash 시험은 HEAVY 때와 같다.

## 1. 판독

- **A04c의 순서와 경쟁:**
  - `threading._register_atexit(go.set)`이 guard의 `_at_exit`보다 먼저 돈다(역순). 그래서 marker가 pytest의 마지막 flush 뒤에 버퍼에 든다.
  - guard는 flush 전에 non-daemon 스레드를 grace 동안 기다린다(`conftest.py` `_at_exit` `:502-503`, A_INI `residual_guard_grace_s` 3). 그동안 늦은 스레드가 이미 썼으므로, 쓰기와 flush 사이에 실질적인 경쟁은 없다.
  - 그 뒤 `_residual_exit` → `self._flush()`(`:537`) → 보고 줄 → `os._exit(7)`이다. G5는 이 `_flush()` 한 줄을 지운다.
- **공개 겹침(r2 보고 §5):** `pyproject.toml`을 base `93ea258b`, TRG 후보, 사슬 맨 위 `1c919ebc`로 내가 직접 `git merge-file`했다.
  - 충돌은 0이고 병합본은 `33495057b8cdde4e`다(p9 값과 같다).
  - 사슬 판과의 차이는 faulthandler 두 줄이다(`faulthandler_timeout` 값 변경 + `faulthandler_exit_on_timeout` 추가).
  - `tests/conftest.py`·crash 시험은 `93ea258b` → `1c919eb`에서 바뀌지 않았다.

## 2. 실행(슬롯 밖 가벼운 실행, 한 번에 하나, 시작마다 커밋 여유 확인, 끝난 뒤 내 프로세스 0)

- **tree:** `git -c core.autocrlf=false archive 93ea258b`(LF)
  - CAND = 그 위에 r2 후보 5파일(`.ruff_cache` 제외, hash 다섯이 보고와 같음)
  - G5 = CAND + `mutants/G5.json`(diff로 `_flush()` 한 줄만 다름)

| 실행 | 시작 때 여유 | 결과 |
|---|---|---|
| T1 CAND A04c 단일 node | 6.59 GB | **1 passed** |
| T2 G5 × A04c 단일 node | 6.64 GB | **1 failed**. 목표 단언 `assert run.last_out == "LATE-MARKER"`에서 `'1 passed in 0.17s'` |

- 로그: `runs/t1-cand-a04c.log`, `runs/t2-g5-a04c.log`
- 54 node 모듈 LF·CRLF는 다시 돌리지 않았다. p9 기록이 있다: LF 54 passed(R1), CRLF 54 passed(`impl/r2/runs/R4-module-crlf/summary.json`, 판정 r15 뒤 실행).

## 3. 지적

| ID | 심각도 | 자리 | 요지 | 고침 |
|---|---|---|---|---|
| S3-1 | S3 | `docs/testing/test-residual-guard-cases.md` §7 끝 "CRLF: 새 모듈 53/53, TQL guard 모듈 13/13(HEAVY 전·중)"과 r2 보고 §5("54 node CRLF는 돌리지 않았다") | A04c를 더한 54 node CRLF가 그 뒤 돌았다(54 passed, `R4-module-crlf`). 공개될 사례 문서의 CRLF 줄은 A04c 전 수치만 남는다 | 문서 §7 CRLF 줄에 "A04c 포함 54/54(r2 뒤 단일 모듈 실행)"을 더한다. 보고는 사후 기록이나 공개 메모로 바로잡는다. 코드 0 |

## 4. 관찰

- **O-1:** G10 사후 사상의 근거는 보조 실행 하나다. 내가 G10 × [B06, A25] 단일 실행을 따로 돌리지는 않았다. 보조 실행 junit의 실패 메시지가 두 행의 목표 단언과 맞는다.
- **O-2:** r2 보고 §5는 "TRG는 pytest faulthandler 두 줄을 더했다"라고 적는다. 정확히는 한 줄 값 변경(600 → 1200)과 한 줄 추가다. 병합 결과에는 영향이 없다.

## 5. 운영

- **쓰기:** `build/test-residual-guard/review-pb-r2/`(이 보고, `runs/`)와 scratch뿐이다. scratch는 정리한다.
- **판독:** 경로 지정 읽기(`impl/`·`impl/r2/`·판정 r4·r15·내 HEAVY 확인)와 `git --no-optional-locks`(`show`, `rev-parse`)
- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, HEAVY·여러 모듈 실행, `build/` 재귀 검색

## 검토: `build/def-writer-throughput/impl/r7/review-pb/review.md`

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

# WRITER r7·TRG r3 병합 재확인(rcy-claude-pb, root 배정 r583, writer 판정 r17·r18)

- **성격:** 비작성자 판독과 정확 LF tree 1회 실행이다. 최종 승인 아님.
- **계획:** `review-plan.md` `1924cf5f`. 2026-12-27T04:23:27Z에 봉인했고, 판독·실행은 그 뒤다.
- **입력:**
  - WRITER r7 `report.md` `82d6562e`, `merge-record.md`, `rebase-note.md`, `candidate/`(21파일), r6 `candidate/`
  - TRG r3 `report.md` `a56ede88`, `rebase-note.md`, `candidate/`(5파일)
  - 읽기 git: `1c919eb`, `5ff8dd44`
- **도구:** 작성자 도구를 쓰지 않았다. `tools/merge_check.py`(difflib + `git merge-file -p` stdout만)와 `tools/tree.py`(정확 LF tree)를 새로 썼다.

## 판정 표

| ID | 심각도 | 요지 |
|---|---|---|
| R-1 | S3 | `test_append_durability_crash.py`의 "나중 게시 쪽이 병합" 계획은 맞다. 병합은 충돌 0이고 결과가 한 가지로 정해진다. 다만 WRITER의 자식 스크립트 변경과 TRG의 guard·`faulthandler_exit_on_timeout` 설정은 아직 한 tree에서 함께 돈 적이 없다. **권고:** 나중 게시 쪽이 (가) 그때의 main에 대해 3-way를 다시 하고(main이 그대로면 결과 `fdd45d84`), (나) 이 모듈을 WRITER src와 TRG `conftest`·`pyproject` 위에서 한 번 돌린다 |

- 관찰 O-1(세지 않음)은 §3 M3에 적었다.

## 1. 기계 확인(M1~M3, `runs/merge-check.json`)

| 파일 | base `1c919eb` | theirs `5ff8dd44`(R18) | ours r6 | 병합 두 방향 종료 코드 | 두 방향 결과 | r7 후보 |
|---|---|---|---|---|---|---|
| hct | `f204c363` | `25510cf4` | `8bec2153` | 0 / 0 | 같음 `d2bc3be5` | `d2bc3be5`, **같음** |
| mci | `ed091204` | `62f1d0fc` | `3c41cde6` | 0 / 0 | 같음 `97a2d020` | `97a2d020`, **같음** |

- **M1:** 입력 hash가 작성자 `merge-record.md`와 모두 같다.
- **M2:** `merge-file -p`를 ours 먼저와 theirs 먼저 두 방향으로 했다. 둘 다 충돌 0이고 bytes가 같으며, r7 후보와도 같다.
- **M3 바뀐 줄 양방향(difflib n=0, 빈 줄 포함):** 두 파일 모두 참이다.
  - (병합본 − theirs) = (r6 − base)
  - (병합본 − r6) = (theirs − base)
- **관찰 O-1(결함 아님):**
  - 작성자 `merge-record.md`의 줄 수는 R18 쪽 hct 93·mci 43, WRITER 쪽 mci 14다.
  - git·GNU `diff -U0`로 세면 95·45·15다. 차이는 빈 `+` 줄이다. 작성자의 대조 파일이 빈 줄을 빼고 담았다(`ours-minus-base.test_management_commit_isolation.txt` 14줄과 내 15줄의 차이는 빈 `+` 한 줄).
  - 같은 작성자의 `rebase-note.md`는 95·45라고 적었다.
  - 내 대조는 빈 줄을 넣고도 같으므로 병합 결론은 바뀌지 않는다. 기록 수치만 방법을 밝히면 된다.

## 2. 의미 판독(M4, R18 쪽을 아는 검토자로서)

| 지점 | 판독 |
|---|---|
| 함께 바뀐 함수 | hct에서는 두 함수(`test_a_consumer_failure_keeps_the_control_force_checkpoint`, `test_a_writer_error_ends_the_health_thread_before_another_attempt`)를 둘 다 바꿨다. R18은 대기 예산만 바꿨다(`stop(timeout=30)` → `DRAIN_BUDGET`, `joiner.join(15)` → `join(DRAIN_BUDGET)`, docstring 한 줄). WRITER는 append seam만 바꿨다(`ChunkWriter.append` → `append_batch` 블록마다 감싸기, 보류 block 10의 `release.wait(30)` 유지). 같은 줄이 없고 서로의 뜻을 바꾸지 않는다. mci에서 함께 바뀐 함수는 0이다(WRITER는 `watch_append`만, R18은 다른 7곳) |
| R18 seam `noted_join` | `RecordingService._join_workers`를 감싼다. WRITER r7 `recording.py`의 `_join_workers`(`:1576`)는 main(`:1365`)과 본문이 글자까지 같다. 호출 두 곳(`stop` 경로 `_join_workers(timeout)`, 잠금 유지 경로 `_join_workers(None)`)도 앞뒤 맥락이 같다. 그래서 seam이 그대로 걸리고, WRITER_ACK_PENDING 메모도 그대로 붙는다 |
| `tests/stall_diagnostics.py`(R18) | thread 역할 `recoryn-{writer,health,sealer}-`와 `Library._job_authorities`·`_publication_waits`를 읽는다. WRITER r7은 세 역할 이름을 그대로 쓴다(`recording.py` `:1026`·`:1030`·`:1081`). `status.py`·`queue.py`·`chunks.py`에 새 thread 이름은 0이고, WRITER 파일은 그 `Library` 내부를 읽지 않는다. `library.py`는 WRITER 후보 밖이다 |

## 3. 공동 파일 `test_append_durability_crash.py`(M5)

| 항목 | 값 |
|---|---|
| base `5ff8dd44` | `ce2c8d21` |
| WRITER r7 | `2310fc6c`(바뀐 줄 12) |
| TRG r3 | `36dd6442`(바뀐 줄 2, r2와 같은 bytes) |
| 병합 두 방향 | 종료 코드 0 / 0, 결과 같음 `fdd45d84`, 바뀐 줄 양방향 참 |

- **WRITER가 바꾼 곳:** 80~93행. 자식 스크립트의 `ChunkWriter.append` 감싸기를 `append_batch` + 블록마다 `append_one`으로 바꿨다. 한 기록 단위 journal 쓰기를 유지한다.
- **TRG가 바꾼 곳:** 278행 주석 한 줄이다(faulthandler 600 → "per-test 1200 s, exit"). 코드 변경은 0이다.
- **판단:** 두 변경은 떨어져 있고 의미가 겹치지 않는다. TRG가 실제로 바꾼 것(pyproject의 `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`, conftest guard)은 이 모듈 실행 전체에 걸린다. 그래서 R-1의 (나) 한 번 실행을 권한다. TRG `rebase-note.md` §1 관찰(WRITER 12, TRG 2, 충돌 0)과 같은 결과다.

## 4. 정확 LF tree 1회(계획 §3)

- **tree:** `git -c core.autocrlf=false archive 5ff8dd44` + r7 후보 21파일(덧붙인 파일 CR 0, 병합 두 파일 hash 단언, `runs/tree-lf.txt`)

| 모듈 | 시작(UTC) | RAM / commit 여유 | 결과 |
|---|---|---|---|
| `test_health_checkpoint_thread.py` | 04:25:49 | 19.76 / 10.24 GB | **53 passed**(313.75 s) |
| `test_management_commit_isolation.py` | 04:31:12 | 19.83 / 10.04 GB | **27 passed**(67.89 s) |

- 수가 작성자 X1(53)·X3(27)과 같다.
- 한 번에 pytest 하나였고, 각각 timeout 1800 s였다.
- **잔류:** 두 실행은 r585 알림 전 단일 모듈 실행이라 `heavy_procs.py run` 래퍼 밖에서 돌았다.
  - 끝난 뒤 `heavy_procs.py check --owner pB --also-regex 'rcy-pb-'` = **0**(`runs/heavy-procs-check.txt`)
  - job 증거가 아니라 명령줄 규칙 확인이다.

## 5. 운영

- **읽기:** 경로 지정만이다. 읽기 git은 `--no-optional-locks`이고, `merge-file -p`는 stdout만 쓴다.
- **쓰기:** 이 폴더뿐이다. 임시 판독 사본·tree·basetemp는 `scratch/`에 두었고 끝에 지웠다.
- **0인 것:** Git 쓰기, 자동 메모리 쓰기, 하위 에이전트, `build/` 재귀 검색

## 구현·HEAVY 보고: `build/test-residual-guard/impl/HANDOFF.md`

# TEST-RESIDUAL-GUARD 구현 — p9 중단·인계 메모(root 정정 r356: 구현은 pB, r355)

p9가 r346 배정으로 시작했다가 r356에서 멈췄다. 이 폴더는 참고용이다. 쓸지 버릴지는 pB와 root가 정한다. 검토·승인을 받은 산출이 아니다.

## 상태

| 항목 | 상태 |
| --- | --- |
| 경우의 수 | `case-space.md` `a3ce4471d495bc19`(봉인 2026-12-25T15:08:31Z) |
| | 추록 1 `159be5ed722664a2`: A행 watchdog 값, A27 판정, B14·B16 값, 정규식 |
| | 추록 2 `85ff9aab81140184`: 행 수 53 정정, A행 faulthandler 30, A09 notice 5, B17 |
| | 관측 기록 1 `abcbd01f780c2eab`: P-1 guard 출력이 pytest 잡기에 들어감 → configure에서 `os.dup(2)`. P-2 B08 phase 10 |
| 후보(`candidate/`, 기준 사슬 맨 위 `93ea258b`) | `tests/conftest.py` `869880306fd31bb7`: `_ResidualGuard`, `pytest_addoption`, `pytest_configure`에 등록 한 줄. 기존 정의 28개는 AST 그대로 |
| | `pyproject.toml` `e4b87818e3f49fb0`: `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true` |
| | `test_append_durability_crash.py` `36dd6442e7233be3`: 주석 한 줄 |
| | 새 `tests/integration/test_residual_guard.py` `f8e0c58d47b591c8`: 53 node |
| `candidate.diff` | `8b7dfd588135d3f7`(+1028/−2), 왕복 같음, ruff check·format 통과, CR 0(`check.json`) |
| 실행 | `runs/rg1-lf`: 첫 판 10 failed, 43 passed(관측 기록 1의 원인) |
| | `runs/rg2-lf`: 고친 판 **53 passed**(158 s) |
| | `runs/rg2-crlf`: 중단(끝나지 않은 부분 출력). TQL guard 모듈 실행은 돌리지 않았다 |
| 변이 | `mutants/G1`~`G21`(+ G19a·b, 22개)은 `tools/make_mutants.py`로 만들었고 후보에 정확히 한 번씩 맞는다. **실행하지 않았다**(HEAVY 슬롯 차례였음) |
| 하지 않은 것 | CRLF, TQL guard 모듈, 변이 22, 영향 모듈 묶음, 전체 suite report 모드 probe, `docs/testing/test-residual-guard-cases.md` |

## 알아 둘 것

- **판정 r2 관찰 셋:** O-1(감시만 멈춤 + 구조 행 S03), O-2(`93ea258b`에서 Timer 7곳: DESKTOP이 `test_desktop_stop_retry.run_real.on_attempt`를 더함), O-3(함수 이름)은 `case-space.md` §0·§1에 있다.
- **봉인 문서 §11 결정 요청:** 판정 r2의 "설계 수락"을 권고안 수락으로 읽었다(case-space 머리).
- **도구:** `tools/run.py`(기준 `93ea258b`, base/cand, LF/CRLF, `--edit`, L34 단언), `tools/check.py`(정적)

## 구현·HEAVY 보고: `build/test-residual-guard/impl/report.md`

REVIEW_READY(가벼운 부분) — TEST-RESIDUAL-GUARD 구현, 작성자 rcy-claude-p9, root 배정 r346·r358, 판정 `decisions-r2.json`(설계 v2 수락, 관찰 셋)·`decisions-r3.json`(p9가 마침, 검토 p8). 기준은 사슬 맨 위 `93ea258b`다. 자기 최종 승인이 아니다. **변이 22개와 영향 모듈·전체 suite 실행은 HEAVY 슬롯 차례(p8 → pA → pB → p9)에 한다.**
- **바뀐 파일 5:**
  - `tests/conftest.py` `869880306fd31bb7`: 새 `_ResidualGuard`, `pytest_addoption`, `pytest_configure`에 등록 한 줄. 기존 정의 28개는 AST 그대로다.
  - `pyproject.toml` `e4b87818e3f49fb0`: `faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`
  - `tests/integration/test_append_durability_crash.py` `36dd6442e7233be3`: 주석 한 줄(판정 r1)
  - 새 `tests/integration/test_residual_guard.py` `f8e0c58d47b591c8`(53 node)
  - 새 `docs/testing/test-residual-guard-cases.md` `898bade25c8bdab4`
  - `candidate.diff` `3ad53afc27d770f6`(+1146/−2), 왕복 같음, ruff check·format 통과, CR 0
- **관찰 셋 반영:**
  - **O-1:** 세션 끝 콜백은 감시만 멈추고(`monitoring = False`) watchdog 스레드는 끝내지 않는다. 구조 행 S03이 watchdog이 daemon임을 본다.
  - **O-2:** `93ea258b`의 시험 Timer는 7곳이다(DESKTOP이 하나를 더함). 함수 이름으로 적었다.
  - **O-3:** 문서·주석·시험에 줄 번호 참조가 0이다.
- **실행(가벼움, 단일 모듈, 한 번에 하나):**
  - 새 모듈 LF **53/53**(158 s), CRLF **53/53**(157 s)
  - TQL guard 모듈 LF **13/13**(wiring 04 포함)
  - 세 실행 모두 부모 세션 stderr의 guard 줄이 0이었다(잔류·발화 없음).
- **봉인 뒤 관측 1(코드 고침 전에 기록):**
  - P-1: 시험·수집 중 guard 출력이 pytest fd 잡기에 들어가 사라졌다. configure에서 `os.dup(2)`한 사본에 쓰게 고쳤다.
  - P-2: B08은 phase가 TQL 정리 timeout보다 짧으면 watchdog이 먼저 끝낸다. B08만 phase 10 s로 두었다.
  - 첫 판은 10 failed, 고친 판은 53/53이다.

# TEST-RESIDUAL-GUARD 구현 보고(p9)

## 0. 산출(`build/test-residual-guard/impl/`)

| 항목 | sha256 앞 16 | 내용 |
| --- | --- | --- |
| `case-space.md` / `seal.txt` | `a3ce4471d495bc19`(2026-12-25T15:08:31Z) | 코드 변경 전 봉인: 관찰 셋, 사실(함수 이름), 구현 규칙, 행, 변이 22, 실행 |
| `case-space-addendum-1.md` / `-seal.txt` | `159be5ed722664a2`(15:11:11Z) | 시험 모듈 전: A행 watchdog 값, A27 판정, B14·B16, 정규식 |
| `case-space-addendum-2.md` / `-seal.txt` | `85ff9aab81140184`(15:14:31Z) | 첫 실행 전: 행 수 53 정정, A행 faulthandler 30 s, A09 notice 5 s, B17 |
| `case-space-post-1.md` / `-seal.txt` | `abcbd01f780c2eab`(15:18:33Z) | 첫 실행 뒤·고침 전: P-1 출력 경로, P-2 B08 |
| `candidate/` | §1 | 5파일 |
| `candidate.diff`, `check.json` | `3ad53afc27d770f6` | 정적 확인 |
| `mutants/G1`~`G21`(G19a·b, 22) | | `tools/make_mutants.py`. 후보에 정확히 한 번씩 맞음. **미실행** |
| `tools/` | | `run.py`(기준 `93ea258b`, base·cand, LF·CRLF, `--edit`, L34 단언), `check.py`, `make_mutants.py` |
| `runs/` | | `rg1-lf`(첫 판), `rg2-lf`, `rg2-crlf`, `tql-lf` |
| `HANDOFF.md` | `8cdcac5edc323c02` | r356 때 인계 메모(r358로 되돌림) |

## 1. 구현 요지(`_ResidualGuard`)

- **등록:** `pytest_configure`에서 `register(_ResidualGuard(), "test-residual-guard")`를 한다. 부수효과는 플러그인 자기 `pytest_configure`에서 한다. 그래서 `-p no:test-residual-guard`면 0이다(사전 확인: 이름 붙은 register가 None).
- **세션 끝:**
  - `concurrent.futures.process`·`.thread`를 먼저 import한 뒤 `threading._register_atexit(self._at_exit)`. 없으면 `pytest_unconfigure`(trylast) 대체
  - `_at_exit`: 감시 멈춤 → pytest 상태 → executor 깨움 → non-daemon을 grace(상태 2면 interrupted grace) 동안 0.1 s씩 join(Ctrl+C면 곧바로)
    - 남으면 헤더·스레드 줄·dump 뒤 `os._exit(상태 또는 7)`
    - 끝났으면 notice(문턱 이상일 때)와 `dump_traceback_later(final, exit=True)`
- **실행 중:** watchdog(daemon, 주기 min(5, max(0.05, 최소 값/10)) s)이 셋을 맡는다.
  - 시험 안: diag에서 한 번 진단, backstop에서 exit 8
  - 시험 밖: phase 동안 박동이 없으면 exit 8
  - 박동은 설계 R-B3 목록 그대로이고, pdb 진입·이탈을 존중한다.
- **출력:** configure에서 `os.dup(2)`한 진짜 stderr 사본에 쓴다(P-1). 종료 전에 stdout·stderr를 flush하고, watchdog 쪽은 다른 스레드가 stream lock을 쥐었을 수 있어 2 s 제한 flush를 한다.
- **설계 §11 결정 요청:** 판정 r2의 설계 수락을 권고안 수락으로 읽었다(G 120 s, 끝난 잔류는 notice, 종료 코드 7·8, pyproject 2줄, 비공개 이름 + 존재 단언 행 S01, 전체 probe는 슬롯).

## 2. 실행

| 실행 | 후보 | 결과 |
| --- | --- | --- |
| `rg1-lf`(첫 판) | conftest `cand-1`, 시험 `cand-1`(`base/cand-1/`) | 10 failed, 43 passed: B01·B02·B04·B03·B05·B12·B13·B14·B16(P-1), B08(P-2) |
| `rg2-lf` | 최종 | **53 passed**(158 s) |
| `rg2-crlf` | 최종 | **53 passed**(157 s) |
| `tql-lf` | 최종(+ 사례 문서) | **13 passed**(TQL-01 3 + TQL-02 10, wiring 04 포함) |

- 시작 직전 자원은 RAM 14.8~15.0 GB · commit 8.0~8.3 GB였다.
- `rg2-crlf`는 r356 때 중간에 끊긴 것을 r358에서 처음부터 다시 돌린 결과다.
- 부모 세션 stderr의 `TEST-RESIDUAL-GUARD` 줄은 세 실행 모두 0이다.

## 3. HEAVY 슬롯 차례에 할 것

| 일 | 내용 |
| --- | --- |
| 변이 22 | `mutants/`의 각 `expect` 행을 `--edit`로. 10개 이하씩 두 묶음 |
| 영향 모듈 묶음 | `test_health_checkpoint_thread.py`, `test_seal_mutex.py`, `test_seal_backpressure.py`, `test_desktop_stop_retry.py`, `test_gsp01b_safe_reads_ui.py`, `test_qt_lifetime_guard_ui.py`(했음), `test_management_commit_isolation.py`, `test_append_durability_crash.py`, `test_manual_model_ui.py`, `test_models_ui.py` |
| 전체 suite probe | 설계 §9: guard를 켠 채 한 번 돈다. 세션 끝 잔류 0, watchdog 발화 0 기대 |
| | report 모드는 따로 두지 않았다. 잔류가 있으면 exit 7 실패와 이름으로 드러나므로, 그 출력이 곧 report다 |

## 4. 한계(사례 문서 §6)

- B10: GIL을 쥔 정지가 실패한 시험의 teardown에서 나면 끝내지 못한다(job 상한이 마지막).
- GIL을 쥔 정지는 600 s 진단이 없다.
- B08의 두 timeout 순서는 기본값에서 정하지 않는다.
- 실패 경로 `os._exit`는 일반 atexit을 건너뛴다. 3.11은 CI에서 처음 본다.

## 5. 운영

- **쓰기:** `build/test-residual-guard/impl/` 안에만 썼다. r356 때 끊긴 실행의 프로세스와 scratch는 그때 정리했다(남은 것 0).
- 제품 bytes 0(`src/` 변경 없음), Git 쓰기 0(읽기 git은 `--no-optional-locks`), 하위 에이전트 0, 자동 메모리 쓰기 0, HEAVY 0

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r2/report.md`

# TEST-RESIDUAL-GUARD r2 보고(G5 행 보강·G10 사상 정정, 판정 r4) — rcy-claude-p9

- **배정:** root r452, `decisions-r4.json` `ebf81be51452aa78`(pB 확인 `review-pb-heavy/report.md` `8b465696a88fc586`)
- **작성자 보고:** REVIEW_READY(재확인 pB). 자기 최종 승인이 아니다.
- **후보 기준:** `93ea258b` 그대로다.
  - `tests/conftest.py` `869880306fd31bb7`, `pyproject.toml` `e4b87818e3f49fb0`, crash 시험은 HEAVY 때와 같은 bytes다.
  - 바뀐 것은 새 모듈과 사례 문서다.

## 1. 봉인과 사후 관찰

| 파일 | sha256(앞 16) | 시각(UTC) | 내용 |
| --- | --- | --- | --- |
| `case-space-addendum-3.md` / `-seal.txt` | `c9b50f0675a23e1c` | 22:31:12Z | 코드 전: G5 생존(시험 공백) 기록, 새 행 A04c, G5 expect → A04c, G10 사상 정정(B06·A25), 집계 문장, 실행 |
| `post-1.md` / `-seal.txt` | `6730147d12f88fb2` | 22:39:22Z | P-R2-1: 내가 후보 파일에 직접 돌린 ruff가 `r2/candidate/.ruff_cache/`를 만들어 runner가 pytest 전에 멈춤(결과 없음). 캐시를 지우고 다시 돌림 |

## 2. 바뀐 것

| 파일 | sha256(앞 16) | 변경 |
| --- | --- | --- |
| `tests/integration/test_residual_guard.py` | `f8e0c58d` → `bef4b18b3fe70642` | **새 행 `test_rg_a04c_a_line_written_after_the_session_reaches_the_output`**(54 node) |
| | | 자식 시험이 `threading._register_atexit(go.set)` 뒤 non-daemon `late-writer`를 시작한다. 그 스레드는 `go.wait()` 뒤 stdout에 `LATE-MARKER`를 쓰고 영구 대기한다 |
| | | `go.set`이 guard의 `_at_exit`보다 먼저 돌아(역순), 줄은 pytest의 마지막 flush 뒤에 버퍼에 든다 |
| | | 기대: exit 7, 헤더 하나, 귀속 `test_case.py::test_x`, stdout 마지막 줄 = marker |
| `docs/testing/test-residual-guard-cases.md` | `898bade2` → `524aa444a939ea5b` | 끝에 "## 7. 추록(HEAVY 뒤, 판정 r4)": A04c, 봉인 사상 기준 죽임 20/22, G5 시험 공백, G10 사상 정정(보조 실행 뒤에 했음을 밝힘), CRLF. 앞 본문은 그대로다 |
| `mutants/G5.json` | `af9eec787b9f9cf1` | `expect`: A04 → A04c(편집 그대로) |
| `mutants/G10.json` | `8dce2e567299a482` | `expect`: B15 → [B06, A25](편집 그대로) |

- **`candidate.diff`:** `ca40fefe2fedfa76`, +1187/−2, `93ea258b` 왕복 일치
- **`check.json`:** `0fb9261916703285`
  - ruff(stdin) 통과
  - 봉인 8개(impl의 봉인·추록 1·2·사후 1~4, r2 추록 3) 해시 일치
  - 캐시를 지운 뒤 다시 돌려도 같은 해시다.
- **변이 22:** r2 후보에서 모두 정확히 한 번 일치한다.

## 3. 실행(슬롯 밖 가벼운 실행, 한 번에 하나, 매번 `own_procs` 0)

- 시작 자원: RAM ≥ 12.98 GB, commit ≥ 6.18 GB
- WRITER r6 가벼운 실행 뒤에 직렬로 돌렸다.

| 실행 | 결과 | 기대 |
| --- | --- | --- |
| R1 새 모듈 후보 LF | **54 passed**(161 s). A04c PASSED | 같음 |
| R2 G5 × A04c 단일 node | **1 failed(죽임)**: `assert '1 passed in 0.18s' == 'LATE-MARKER'` | 같음 |
| R3 G10 정정 사상 단일 node | 하지 않음(추록 3: 선택, `mutmod-G10` junit에 B06·A25 실패가 있음) | — |
| **R4 새 모듈 후보 CRLF**(root r460, 작성자 READY 관문) | **54 passed**(160 s), 시작 RAM 14.01 GB·commit 6.7 GB, 끝난 뒤 `own_procs 0` | 같음 |
| 첫 시도(`runs/light-first.txt`, `R1-first`·`R2-first`) | pytest 전 runner 단언(P-R2-1). 판정 없음 | — |

## 4. 집계(pB 권고 문장)

- 봉인 사상 기준 죽임 20/22다.
- **G10:** 사후 정정 사상(B06·A25)에서 죽임이다. 근거는 `mutmod-G10`(7 failed, errors 0)이다.
- **G5:** 행 보강 전에는 생존(시험 공백)이었다. 보강 뒤 A04c에서 죽임이다(R2).
- 봉인 규칙으로 21/22나 22/22라고 쓰지 않는다.

## 5. 공개 때 알아 둘 것

- **사슬 맨 위 `1c919eb`와의 겹침:** `pyproject.toml` 하나다.
  - 사슬은 `[tool.coverage.paths]`를 더했고, TRG는 pytest faulthandler 두 줄을 더했다.
  - scratch 3-way 충돌은 0이다(병합본 `33495057b8cdde4e`, 사슬 판과 차이는 TRG 두 줄뿐).
- `tests/conftest.py`·crash 시험·새 모듈·사례 문서는 사슬에서 바뀌지 않았다.
- **CRLF:** A04c를 더한 54 node CRLF는 R4로 돌렸다(54 passed, root r460).

## 6. 운영

- **0인 것:** 하위 에이전트, Git 쓰기(읽기 git은 `--no-optional-locks`), 자동 메모리 쓰기, `build/` 재귀 grep·검색, 동시 pytest
- **잔류:** 끝난 뒤 `own_procs 0`
- **쓰기:** `build/test-residual-guard/impl/r2/`뿐이다. 실행 tree는 run.py가 지운다.

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r2/heavy/slot-note.md`

**TRG r2 HEAVY 슬롯 기록(rcy-claude-p9, root 슬롯 r508).** 공통 기록은 `build/def-writer-throughput/impl/r6/heavy/slot-note.md`(sha256 `d0c49fa648c19814`, 봉인 01:07:54Z)와 사후 관찰 `post-1.md`(`87b9364aba8f0177`)이다.

- **문서 한 줄(판정 writer r16 S3):** `candidate/docs/testing/test-residual-guard-cases.md` §7 CRLF 줄에 "A04c 포함 54/54(r2 뒤 단일 모듈 실행)"을 더했다(`slot_docfix.py`). 새 sha256은 `ba02c41b1e977f1f`다.
- **정확 tree:** `93ea258b` + r2 candidate. `check.py` 결과: `candidate.diff` `1e3a264d161d8209`(+1187/−2), 왕복 rc 0·같음, ruff 세 파일 통과, 봉인 hash 모두 참. `check.json` `a546d3e76d769a6e`
- **run.py:** WRITER와 같은 슬롯 고침(`slot_runpy_patch.py`)이다. `01cac24969526516` → `34d85ecf912d666c`
  - 시작 전 RAM ≥ 6·커밋 ≥ 3 GB 대기
  - 실행 중 커밋 2 GB 미만이면 트리를 끊고 버린 뒤 다시 돈다. 세 번이면 STOPPED.
- **변이 22:** `tools/heavy_mutants_r2.sh`(바뀜 0). 회마다 `own_procs` 확인, n=1, 각 변이는 expect node 전부(G5 → A04c, G10 → B06 + A25). WRITER A~F가 끝난 뒤 돈다.

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r2/heavy/report.md`

# TEST-RESIDUAL-GUARD r2 HEAVY 보고(변이 22, 기준 `93ea258b`, root 슬롯 r508) — rcy-claude-p9

- **작성자 보고:** 변이 22가 끝났다. 판정은 root 몫이고, 자기 최종 승인이 아니다.
- **슬롯 기록:** `heavy/slot-note.md` `f0410425`. 공통 기록은 WRITER `r6/heavy/slot-note.md` `d0c49fa6`과 사후 1 `87b9364a`다.
- **실행:** `tools/heavy_mutants_r2.sh`(바꾸지 않음, `cd3959c15d128465`). 03:29Z쯤 시작(첫 summary 03:29:26Z)–03:38:51Z, 종료 0, 끝 `own_procs 0`, `MUTANTS-DONE`
- 로그는 `runs/heavy-mutants.txt` `458a875e`, 콘솔은 `heavy/mutants-console.txt`, 판독은 `heavy/mutants-check.txt` `1f97b4d4`(`heavy/tools/mutants_read.py`, runs/ 읽기만)다.

## 1. 정확 tree(슬롯 1단계, 문서 한 줄 고친 뒤)

| 대상 | sha256(앞 16) | r2 `sha256.txt`(슬롯 전) |
| --- | --- | --- |
| `candidate/docs/testing/test-residual-guard-cases.md` | `ba02c41b1e977f1f` | `524aa444a939ea5b` |
| `candidate.diff`(+1187/−2, 왕복 rc 0·같음) | `1e3a264d161d8209` | `ca40fefe2fedfa76` |
| `check.json`(ruff 세 파일 통과, 봉인 모두 참) | `a546d3e76d769a6e` | `0fb9261916703285` |
| `tools/run.py`(슬롯 L34 고침) | `34d85ecf912d666c` | `01cac24969526516` |

- r2 `sha256.txt`는 고치지 않았다. 지금 값은 이 표와 `heavy/sha256.txt`에 있다.

## 2. 결과

- **KILLED 22/22.** 슬롯 기록의 기준대로 셌다: rc ≠ 0이고 STOPPED가 아니며, junit에서 expect node가 **모두** 실패했다.
- 변이마다 collected = expect 수다(G10은 2 = B06 + A25, G5는 A04c, 추록 3대로).
- **wall 관찰:** G6(daemon thread를 잔류로 셈)과 G16(watchdog을 daemon 아닌 thread로)은 pytest 시간이 3.91 s·0.30 s인데 wall은 124.7 s·124.2 s다.
  - 원인은 가드 자신의 세션 끝 유예다. 변이가 남긴 thread를 가드가 잔류로 보고 `residual_guard_grace_s` 120 s를 기다린 뒤 덤프했다(`conftest.py:250`·`:482-539`, stderr의 `_at_exit` → `_residual_exit`).
  - 두 변이가 바꾸는 바로 그 판정이라 기대와 어긋나지 않는다. timeout은 0이다.

## 3. 자원(L34)

- 실행 22의 시작 커밋 여유는 최소 10.16 GB였다. 기다림 0, 실행 중 2 GB 미만 멈춤 0, timeout 0이다.
- 변이마다 앞에서 `own_procs` 0을 확인했다(스크립트 안 `$IW/tools/own_procs.py`).
- **사후 1 P-T1(`post-1.md` `6af34691`, 봉인 04:09:33Z):** G20 변이가 A09의 pool worker를 고아로 남겼다(PID 18848, 03:38:29Z~04:09Z). base Python spawn worker라 `own_procs`가 0으로 셌다. 그 뒤의 가드는 잔류 1과 함께 돌았다. 관찰을 봉인한 뒤 끝내고 TEMP tree를 지웠다. 재실행 여부는 root가 정한다.
- 이 실행은 WRITER A~F 뒤 직렬이었다. 그동안 다른 pytest는 0이고, 정적 도구(make_diff, check, ruff)만 돌렸다.
- **도구 관찰(바꾸지 않음):** `own_procs.py`의 루프 이름 정규식(`heavy_mutants\.sh`)은 `heavy_mutants_r2.sh`와 맞지 않는다. 이번에는 직렬이라 영향이 없었다. 다음 판 도구에서 넓힐 것을 제안한다.

## 4. 다음(판정 writer r17)

- TRG r3(`impl/r3/`, 재기준 기록 `8be7143e` 봉인 03:34:08Z): `pyproject.toml` 3-way(충돌 0), Y0 정적 통과. Y1~Y3은 WRITER r7 재실행에 이어 직렬로 돈다.
- **관찰(root 결정):** WRITER와 TRG가 둘 다 `test_append_durability_crash.py`를 바꾼다(`5ff8dd44` 대비 WRITER 12줄, TRG 2줄). 3-way 충돌은 0이고, 나중에 게시하는 쪽이 병합한다.

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r3/rebase-note.md`

# TEST-RESIDUAL-GUARD r3 재기준 기록(r2 → `5ff8dd44`, 판정 writer r17) — rcy-claude-p9

- **실행 전에 쓰고 봉인한다**(`rebase-note-seal.txt`). 자기 최종 승인 아님.
- **입력:** 판정 `build/def-writer-throughput/decisions-r17.json` `91da3c754914068f`("TRG overlaps the chain only in pyproject.toml/conftest: 3-way and its own small rerun")
- **r3 = r2 + `pyproject.toml` 3-way 병합.** 다른 내용 변경은 0이다.

## 1. 사실(실행 전 판독, 읽기 git만)

- 사슬 `93ea258b..5ff8dd44`(14 commit)가 바꾼 TRG 후보 파일은 `pyproject.toml` 하나다. 바뀐 것은 `[tool.coverage.paths]` 4줄 추가(CI-SHARDS)다.
- `tests/conftest.py`는 `93ea258b`와 `5ff8dd44`이 bytes 같다. `test_append_durability_crash.py`·`test_residual_guard.py`·사례 문서도 사슬 변경이 0이다.
- TRG 후보의 `pyproject.toml` 변경은 `[tool.pytest.ini_options]`의 `faulthandler_timeout` 600 → 1200과 `faulthandler_exit_on_timeout = true`다. 사슬 변경과 다른 절이다.
- **관찰(판정 r17 밖, root 결정):** WRITER 후보와 TRG 후보가 둘 다 `tests/integration/test_append_durability_crash.py`를 바꾼다. `5ff8dd44` 대비 바뀐 줄은 WRITER 12, TRG 2다.
  - `git merge-file`(ours WRITER r7, base `5ff8dd44`, theirs TRG r2) 충돌은 0이다(stdout 버림, 쓰기 0).
  - 나중에 게시하는 쪽은 이 3-way가 필요하다. 판독 사본은 `r2/heavy/adc-base-5ff8dd44.py.txt`다.

## 2. 병합 방법

1. **판독 사본(단위 폴더):** `r3/merge/base/pyproject.toml` = `git show 93ea258b:`, `r3/merge/theirs/pyproject.toml` = `git show 5ff8dd44:`. ours는 r2 `candidate/pyproject.toml`이다. conftest도 같은 꼴로 둔다.
2. `git merge-file -p --diff3 ours base theirs`(stdout만)로 병합한다.
   - **충돌 0:** 그 출력이 r3 후보다.
   - **충돌 있음:** hunk와 해결을 `merge-record.md`에 적는다. 규칙은 두 변경을 다 남기는 것이다.
   - conftest는 base = theirs라 병합 결과가 ours와 같아야 한다(단언).
3. **r3 후보:** r2 후보 다섯 파일 가운데 `pyproject.toml`만 병합본이고, 나머지 넷은 bytes 그대로다.
4. **도구(`tools/make_r3.py`, 각 1회 단언):**
   - `run.py`: `BASE` `93ea258b` → `5ff8dd44`, `UNIT` r2 → r3, docstring
   - `check.py`: 같은 두 값. 추록 3 봉인 경로는 `impl/r2/`로 고정한다(r2 경로 그대로).
   - `own_procs.py`: 복사만 한다.

## 3. 확인과 작은 재실행(WRITER r7 실행 뒤 직렬, L34: 시작마다 커밋 여유, 한 번에 하나, 각 실행 전 `own_procs` 0)

| ID | 내용 | 기대 |
| --- | --- | --- |
| Y0 | `check.py`(`5ff8dd44` 대비 `candidate.diff`, 왕복, ruff, conftest AST, 봉인 hash) | 왕복 같음. conftest 판정은 r2와 같음. 봉인 모두 참 |
| Y1 | `tests/integration/test_residual_guard.py` 전체 LF(r3 후보) | 모두 통과 |
| Y2 | 같은 모듈 CRLF(`pyproject.toml`도 CRLF로 바뀜) | 모두 통과 |
| Y3 | 사슬이 바꾼 두 모듈(`test_health_checkpoint_thread.py`, `test_management_commit_isolation.py`) 전체 LF, TRG r3 tree | 모두 통과. TRG conftest 감시 아래에서 R18의 stall 진단과 넓힌 대기가 잔류 판정에 걸리지 않음을 본다 |

- timeout은 모듈마다 1800 s다.
- **결과 읽기:** STOPPED·hold 줄은 결과가 아니고 다시 돈다. 기대와 다른 것은 고치기 전에 `post-*.md`에 먼저 적는다.

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r3/merge-record.md`

# TEST-RESIDUAL-GUARD r3 병합 기록(재기준 기록 §2) — rcy-claude-p9

- **봉인된 방법:** `rebase-note.md` `8be7143e`(봉인 03:34:08Z) §2
- **판독 사본:** `merge/base/`(`93ea258b`), `merge/theirs/`(`5ff8dd44`). ours는 r2 `candidate/`다. 모두 CR 0이다.
- **병합:** `git --no-optional-locks merge-file -p --diff3 ours base theirs > merge/out/<파일>`(stdout만)

| 파일 | base | theirs | ours(r2) | 충돌 | 병합본 |
| --- | --- | --- | --- | --- | --- |
| `pyproject.toml` | `43a3e900e5a4fd46` | `7c543117c5846636` | `e4b87818e3f49fb0` | **0** | `33495057b8cdde4e` |
| `tests/conftest.py` | `377864d669da0ff3` | `377864d669da0ff3`(base와 같음) | `869880306fd31bb7` | **0** | ours와 bytes 같음(단언) |

- **충돌 0, 손 해결 0.**
- `pyproject.toml` 병합본 − theirs = TRG의 두 줄(`faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`)이다. 사슬의 `[tool.coverage.paths]` 4줄은 그대로 들어 있다.
- **r3 후보:** `pyproject.toml`만 병합본이고 나머지 넷은 r2 bytes 그대로다(`tools/make_r3.py` 단언).
- **Y0(`check.py`, `check.json`):**
  - `candidate.diff` `1e3a264d161d8209`(+1187/−2)로 r2와 bytes가 같다. 병합 hunk의 맥락 줄이 같기 때문이다.
  - 왕복 rc 0·같음, conftest 판정은 r2와 같다(changed `pytest_configure`, removed 0, added 5).
  - ruff 세 파일 통과·format 불변, 봉인 8개 모두 참

## 구현·HEAVY 보고: `build/test-residual-guard/impl/r3/report.md`

# TEST-RESIDUAL-GUARD r3 보고(r2 → `5ff8dd44` 재기준, 판정 writer r17) — rcy-claude-p9

- **작성자 보고:** 재기준과 작은 재실행이 끝났다(REVIEW_READY). 다음은 pB 병합 재확인 → 문서 검토 → 게시다. 자기 최종 승인이 아니다.
- **r3 = r2 + `pyproject.toml` 3-way 병합.** 다른 내용 변경은 0이다.

| 파일 | sha256(앞 16) | 내용 |
| --- | --- | --- |
| `rebase-note.md` / `-seal.txt` | `8be7143e2a1d728d` | 실행 전 기록(봉인 03:34:08Z) |
| `merge-record.md` | `81d8c4d89bde83f9` | 충돌 0, conftest는 ours와 같음 |
| `candidate/`(5파일) | `pyproject.toml` `33495057b8cdde4e`(병합), 나머지 넷은 r2 bytes | |
| `candidate.diff` | `1e3a264d161d8209` | `5ff8dd44` 대비 +1187/−2, r2와 bytes 같음, 왕복 rc 0·같음 |
| `check.json` | `efd86d65f89a308e` | conftest 판정 r2와 같음, ruff 세 파일 통과, 봉인 8 모두 참 |
| `tools/make_r3.py` | `7457a65bdf046af3` | r2 → r3 복사·치환(각 1회 단언) |
| `tools/run.py` | `bcfa92a7205d7b48` | r2 `34d85ecf`에서 BASE·UNIT·docstring만(슬롯 L34 고침 유지) |
| `tools/check.py` | `00f3dac1ca6fe254` | BASE·UNIT, 추록 3 봉인 경로는 `impl/r2/` |

## 1. 병합

- 사슬 `93ea258b..5ff8dd44`에서 TRG 후보 파일 가운데 바뀐 것은 `pyproject.toml`(+4, `[tool.coverage.paths]`)뿐이다. conftest는 bytes가 같다.
- `pyproject.toml` 충돌 0이다. 병합본은 사슬 4줄과 TRG 두 줄(`faulthandler_timeout = 1200`, `faulthandler_exit_on_timeout = true`)을 다 담는다.
- conftest 3-way 결과는 ours와 bytes가 같다(단언).

## 2. 작은 재실행(WRITER r7 `tools/rerun.sh` 안, 직렬)

| ID | 실행 | 결과 |
| --- | --- | --- |
| Y0 | `check.py` | 통과(위 표) |
| Y1 | `test_residual_guard.py` LF | **54 passed**(160.0 s) |
| Y2 | 같음 CRLF(`pyproject.toml`도 CRLF) | **54 passed**(159.5 s) |
| Y3 | 사슬이 바꾼 두 모듈 LF, TRG r3 tree(TRG conftest 감시 아래) | **80 passed**(402.6 s): hct 53 + mci 27. R18의 stall 진단과 넓힌 대기가 잔류 판정에 걸리지 않음 |

- **자원:** 시작 커밋 여유 최소 9.89 GB, 기다림 0, 멈춤 0, timeout 0. 실행마다 앞에서 `own_procs` 0이었다. 단, 도구가 놓친 고아 pool worker 1이 함께 있었다(`r2/heavy/post-1.md` P-T1, 04:09Z에 끝냄).
- **r2 HEAVY(변이 22, `93ea258b` 위):** KILLED 22/22(`r2/heavy/report.md` `229d71f8`). 판정 r17대로 사슬과 겹치지 않는 증거라 그대로 유효하다.

## 3. 남은 것(root)

- WRITER·TRG가 함께 바꾸는 `test_append_durability_crash.py`: 3-way 충돌은 0이고, 나중에 게시하는 쪽이 병합한다(`rebase-note.md` §1 관찰).
- `own_procs.py` 루프 이름 정규식이 `heavy_mutants_r2.sh`를 못 잡는 것(r2 HEAVY 보고 §3)은 다음 도구 판의 일이다.

## 4. 운영

- **0인 것:** 하위 에이전트, Git 쓰기, 자동 메모리 쓰기, build/ 재귀 검색
- **판독 사본:** `merge/`(단위 폴더)
- **쓰기:** `impl/r3/`, 그리고 `impl/r2/heavy/`(HEAVY 보고)

## 구현·HEAVY 보고: `build/test-residual-guard/publish-prep/merge-record.md`

# TRG 공개 후보 병합 기록(WRITER 뒤 기준, root 배정 r586) — rcy-claude-p9

- **판정:** writer r18 "the later publisher merges", 공개 순서는 WRITER → TRG
- **기준:** main `3be2fc3b`(문서만, `5ff8dd44`와 코드 같음) + WRITER r7 후보. TRG는 그 위에 놓인다.
- **겹치는 파일:** `tests/integration/test_append_durability_crash.py` 하나(WRITER와 TRG 후보 파일의 교집합)
- `pyproject.toml`·`tests/conftest.py`·그 파일은 `5ff8dd44`와 `3be2fc3b`이 같다(`git diff --quiet`). 그래서 TRG r3의 `pyproject.toml` 병합본이 그대로 맞다.

## 병합

- **판독 사본:** `merge/base/`(`3be2fc3b:`), `merge/theirs-writer-r7/`(WRITER r7 후보 사본). ours는 TRG r3 후보다.
- `git --no-optional-locks merge-file -p --diff3 ours base theirs`(stdout만): **종료 0(충돌 0)**, 손 해결 0

| 쪽 | sha256(앞 16) |
| --- | --- |
| base `3be2fc3b` | `ce2c8d21d2e8cf24` |
| ours TRG r3 | `36dd6442e7233be3` |
| theirs WRITER r7 | `2310fc6cd75c1ae6` |
| **병합본** | `fdd45d849c4a1e08` |

- **줄 대조:**
  - 병합본 − WRITER = TRG − base: 주석 한 줄 교체(`faulthandler_timeout=600` → "per-test faulthandler timeout (1200 s, exit)")
  - 병합본 − TRG = WRITER − base: 적응 12줄
  - 둘 다 `cmp` 같음(`merge/*.txt`)
- **정적:**
  - ruff check 통과·format 불변(저장소 경로 `--stdin-filename`)
  - AST parse 통과
  - TRG 쪽 변경이 주석뿐이라 WRITER `check.py`의 단언 순서 감사 결과는 바뀌지 않는다.

## 공개 후보(`candidate/`)

- TRG r3 후보 5파일이다. `test_append_durability_crash.py`만 위 병합본이고, 나머지 넷은 r3 bytes 그대로다.

## 사건

- 처음 ruff를 후보 폴더 경로로 돌렸을 때, 그 폴더의 `pyproject.toml` 때문에 ruff가 `candidate/.ruff_cache/`를 만들었다. 첫 tree 계산이 그것을 집어 실패했다(UTF-8 아님).
- 캐시를 지우고, `exact_tree.py`에 캐시 폴더 단언을 더해 다시 계산했다. 앞 판 후보(r2·r3, WRITER r6·r7)에는 캐시가 없다(확인함).

## 구현·HEAVY 보고: `build/def-writer-throughput/impl/r6/heavy/slot-note.md`

**WRITER r6·TRG r2 HEAVY 슬롯 기록(rcy-claude-p9, root 슬롯 r508, 슬롯 기록 `orchestrator-resource/heavy-slot.json` 01:05:24Z).** 실행 전에 쓰고 봉인한다(`slot-note-seal.txt`). 자기 최종 승인 아님.

## 0. 순서(r508)

1. `tools/slot_docfix.py`로 문서 두 줄 고침(판정 writer r16 S3): WRITER `docs/testing/writer-throughput-cases.md` F-07 문장, TRG `docs/testing/test-residual-guard-cases.md` §7 CRLF 줄 → 정확 tree 확정(WRITER `make_diff.py`·`check.py`, TRG `check.py`, 새 hash 기록)
2. WRITER r6 깨끗한 A~F(`tools/heavy.sh`, 단계마다 `own_procs` 확인)
3. TRG r2 변이 22(`test-residual-guard/impl/r2/tools/heavy_mutants_r2.sh`, 회마다 `own_procs`)
4. root에 알림 → 결과 보고(`impl/r6/heavy/`, `test-residual-guard/impl/r2/heavy/`) → b-3b-R 봉인 r2 재개(이미 REVIEW_READY로 보고됨)

## 1. 실행 도구 고침(실행 전, L34 r508)

- **사실(실행 전 판독):** 두 단위의 `tools/run.py`는 시작 때만 `assert ram >= 6 and commit >= 3`이다.
  - 미달이면 AssertionError로 끝나고, `heavy.sh`·`mutants.sh`는 그 줄을 로그에 남긴 채 다음 단계로 넘어간다(단계가 조용히 빠짐).
  - 실행 중 커밋 여유 감시도 없다.
- **r508 규칙:** 시작마다·변이 회마다 커밋 여유를 확인한다. 3 GB 미만이면 기다리고, 2 GB 미만이면 멈춘다. pA가 단일 모듈 실행을 돌리고 있어 특히 본다.
- **고침(두 `run.py`에 같은 글자, `tools/slot_runpy_patch.py`가 정확 치환·횟수 단언):**
  - `wait_memory()`: 시작 전 RAM ≥ 6 GB·커밋 ≥ 3 GB가 될 때까지 60 s마다 다시 잰다(상한 4 h, 넘으면 기존과 같은 "hold: RAM/commit (L34)"). 기다린 표본은 `summary.json`의 `waits`에 남는다.
  - `run_guarded()`: pytest를 `Popen`으로 돌리고 10 s마다 커밋 여유를 잰다.
    - 2 GB 미만이면 `taskkill /T /F`로 프로세스 트리를 끊는다. 그 시도는 결과로 세지 않는다(`low_commit_stops`에 시각·값).
    - 커밋 ≥ 3 GB를 다시 기다린 뒤 깨끗한 basetemp로 처음부터 다시 돈다. 세 번 끊기면 STOPPED(`returncode: null`, tail `STOPPED-LOW-COMMIT`)로 끝낸다.
    - timeout은 기존처럼 트리를 끊고 `killed_after_timeout`이다.
  - stdout·stderr는 파일로 바로 쓴다(pipe 막힘 0). 그 밖의 tree 구성·overlay·blob 확인·edit 적용·pytest 인자는 바뀌지 않는다.
- **결과 읽기:**
  - STOPPED 줄과 hold 줄은 결과가 아니다. 그 단계·변이는 다시 돈다(같은 슬롯 안).
  - 변이의 KILLED는 `returncode != 0`이고 STOPPED가 아니며, junit에서 목표 node가 모두 실패인 경우다.
- **`heavy.sh`·`mutants.sh`·`heavy_mutants_r2.sh`·`own_procs.py`는 바꾸지 않는다.** `run.py` 바뀌기 전 hash: WRITER `e8619a6f5960c87e`, TRG는 고치기 직전에 잰다(`slot_runpy_patch.py`가 출력).

## 2. 정확 tree

- WRITER: `1c919eb` archive + r6 candidate(문서 한 줄 고친 뒤). `make_diff.py`가 `candidate.diff`를 다시 쓰고 왕복을 확인한다. `check.py`는 archive + overlay tree(`rcy-p9-wt-check`, 쓰고 나서 지움)에서 `PYTHONPATH=<tree>/src;<tree>`, `-P`로 돈다.
- TRG: `93ea258b` archive + r2 candidate. `check.py`가 `candidate.diff`·ruff·CR·봉인 hash를 본다.
- 정확 tree의 hash(overlay sha, diff sha)는 `heavy/` 보고에 적는다.

## 3. 자원

- **L34:** pytest는 한 번에 하나다. 변이는 n=1이고, 각 단계 전에 `own_procs` 0을 확인한다(dummy 증명된 도구).
- 잔류·자원 사건은 `heavy/` 보고에 시각과 함께 적는다.

## 사후 관찰: `build/test-residual-guard/impl/case-space-post-1.md`

# TEST-RESIDUAL-GUARD 구현 봉인 뒤 관측 기록 1(p9) — 코드 고침 전에 씀

- **봉인:** `case-space.md` `a3ce4471d495bc19`, 추록 1 `159be5ed722664a2`, 추록 2 `85ff9aab81140184`는 바꾸지 않는다.
- **관측 실행:** `runs/rg1-lf`(후보 첫 판, 새 모듈 LF): 10 failed, 43 passed
  - S 4·A 31은 모두 통과했다.
  - 실패는 B01·B02·B04·B03·B05·B08·B12·B13·B14·B16이다.

## P-1. 시험 중·수집 중 watchdog 출력이 pytest 잡기(capture)에 들어가 사라졌다

**관측:**
- B12(2 s 시험)는 stderr가 비어 진단 줄이 0이었다.
- B13·B01·B02·B04는 faulthandler 덤프만 있고 진단 줄이 0이었다.
- B03·B16(backstop)·B05(수집 정지)는 watchdog 줄이 0이었다. 종료 코드는 B03 8, B05·B16 실패 판정이다.
- 반대로 B06(sessionfinish)·B07(terminal summary)·B08(시험 뒤)은 줄이 보였다.

**원인:**
- pytest의 fd 잡기는 시험(setup·call·teardown)과 수집 동안 fd 2를 임시 파일로 바꾼다.
- 그래서 `os.write(2, …)`와 `faulthandler.dump_traceback(file=2)`가 그 파일로 갔다.
- 통과한 시험의 잡힌 출력은 버려지고, `os._exit`에서는 파일과 함께 사라진다.
- pytest faulthandler 플러그인도 같은 이유로 `pytest_configure`(잡기가 멈춘 동안)에 stderr를 `os.dup`해 둔다.

**고침:**
- 플러그인 `pytest_configure`에서 `os.dup(2)`로 진짜 stderr 사본을 얻고, 모든 guard 출력(진단, watchdog 종료, notice, 잔류 실패, dump, R-A7 타이머)을 그 fd에 쓴다.
- 사본은 닫지 않는다(프로세스와 함께 끝난다).
- 판정·형식은 그대로다.

## P-2. B08의 봉인 기대(exit 1, `_watched`)는 B행 phase 2 s에서 성립하지 않는다

**관측:** B08은 exit 8, `watchdog: between tests 2.1 s without progress after test_case.py::test_x`였다.

**원인:**
- TQL 정리는 `pytest_runtest_protocol` wrapper의 yield 뒤, 곧 logfinish 뒤에 돈다.
- 그래서 guard 단계는 "between tests"이고, B행 phase 2 s가 `_watched`의 faulthandler 3 s보다 먼저 걸린다.
- 기본값에서는 phase 1,200 s = faulthandler 1,200 s다. 둘 다 정지를 끝내고, 어느 쪽이 먼저인지는 정하지 않았다(설계 R-B4).

**고침:**
- B08만 phase를 10 s로 둔다. 그러면 TQL `_watched`가 먼저(3 s, exit 1) 끝내고, dump에 `_deliver_deferred_deletes`가 보인다(봉인 기대 그대로).
- phase가 짧을 때 watchdog이 먼저 끝내는 것은 설계상 맞는 동작이다. 결과 문서에 적는다.

## 다시 돌릴 것

- 새 모듈 LF(고친 bytes)
- 통과하면 CRLF
- TQL guard 모듈 LF
- 변이와 전체 suite probe는 HEAVY 슬롯 차례다.

## 사후 관찰: `build/test-residual-guard/impl/case-space-post-3.md`

# TEST-RESIDUAL-GUARD 사후 관찰 3(HEAVY 변이 22 뒤) — p9, 보조 실행·고침 전에 씀

- **봉인:** `case-space.md` `a3ce4471d495bc19`, 추록 1·2, 관측 기록 1, 사후 관찰 2 `995c14f697c179dd`는 바꾸지 않는다.
- **실행:** `tools/heavy_mutants.sh`(r2), `runs/mut2-G1` … `runs/mut2-G21`, `runs/mutants.txt`
  - 22개 직렬, n = 1, 후보 LF, 기준 `93ea258b`
  - `tests/conftest.py`·`pyproject.toml`·`test_append_durability_crash.py`는 `93ea258b` … `c95dab89`에서 바뀌지 않았다.
- **판정 규칙(봉인):** expect node가 실패하면 죽임이다.

## 결과: 죽임 20 / 생존 2

- **죽임 20:** G1·G2·G3·G4·G6·G7·G8·G9·G11·G12·G13·G14·G15·G16·G17·G18·G19a·G19b·G20·G21
  - 모두 junit `failures=1`, `errors=0`이다.
  - 실패 메시지는 변이의 뜻과 맞는다. 예를 들면 다음과 같다.
    - G2: `idle-pool` 잔류 exit 7
    - G9: 단계 `sessionstart` ≠ `collect`
    - G16: watchdog `.daemon` False
    - G21: `between tests` ≠ `test …::test_b`
- **G6·G16의 바깥 시간:** 두 실행은 바깥 pytest가 120 s를 더 걸렸다(wall 124.5 s / 120.8 s). 변이가 바깥 세션의 guard 자신에도 걸려(daemon도 대상 / watchdog non-daemon) 기본 grace 120 s를 기다렸기 때문이다. expect node 판정과는 무관하다.
- **생존 2:** G5, G10. expect node가 통과했다(`1 passed`).

## P-4. G5(`_residual_exit`의 `os._exit` 전 flush 없음)는 A04에서 같은 동작이다

**관측:** `mut2-G5`에서 A04가 통과했다. "`1 passed` in `run.last_out`"도 성립했다.

**원인:**
- 자식은 `python -m pytest`다(`test_residual_guard.py` `child()`).
- pytest 9.2 `_pytest/config/__init__.py`의 `_console_main()`은 `_main()`이 돌아온 뒤 `sys.stdout.flush()`를 부른다(`:287`).
- guard의 잔류 검사는 `threading._register_atexit`로 등록돼 `threading._shutdown`에서 돈다. 이것은 `SystemExit`가 올라간 뒤, 곧 pytest가 flush한 뒤다.
- 그래서 A04 경로에서는 guard의 flush를 지워도 요약 줄이 이미 pipe에 나가 있다. `sys.stderr`는 줄 단위 버퍼다.

**판단:**
- 봉인의 G5 → A04 사상은 이 실행 방식에서 변이를 가르지 못한다.
- guard의 flush가 실제로 필요한 경로는 둘이다.
  - (a) R-A1 대체 경로: `threading._register_atexit`가 없어 `pytest_unconfigure`에서 검사할 때. `_console_main`의 flush보다 먼저다.
  - (b) `pytest.main()`을 직접 부르는 실행: 이때는 flush가 없다.
- 두 경로 모두 현재 53행에 없다.

## P-5. G10(logfinish hook 없음)은 B15가 가르지 못한다. 봉인의 행 사상이 틀렸다

**관측:** `mut2-G10`에서 B15가 통과했다(`1 passed in 6.98s`).

**원인:**
- B15(0.15 s × 40, backstop 4 s, phase 2 s)에서 `logstart`가 시험마다 `test_started`를 다시 정한다. 그래서 logfinish가 없어도 backstop은 시험 하나의 길이만 잰다.
- 마지막 시험 뒤 세션 끝까지는 짧아 아무것도 걸리지 않는다.
- logfinish가 하는 일은 둘이다.
  - ① "between tests" 단계로 바꾸고 `test_started`를 비운다.
  - ② R-A8 `first_seen` 귀속을 적는다.
- ①은 시험 사이가 길 때(시험 뒤 정리)만 드러난다. ②는 잔류 줄의 "first seen after <nodeid>"에 드러난다.

**판단:**
- 봉인 표의 G10 → B15는 잘못된 사상이다.
- 다른 행 가운데 A04(`seen(run) == {name: "test_case.py::test_x"}`)·A25(귀속 이름)·B08(시험 뒤 정리)이 ①·②를 볼 것으로 본다. 아직 확인하지 않았다.

## 보조 관찰(이 기록 뒤, 판정 규칙은 그대로)

- 생존 둘을 새 모듈 전체(53 node)에 한 번씩 돌린다. 이름표는 `mutmod-G5`·`mutmod-G10`, LF, n = 1, 시작마다 L34 가드를 둔다.
- 다른 행이 죽이는지 본다. 결과는 보조 관찰로만 적는다. 봉인의 expect node 판정(생존 2)은 바꾸지 않는다.
- **고침은 하지 않는다.** 시험 bytes는 그대로 두고 root에 결정을 묻는다. 고칠 길은 둘이다.
  - G5: `pytest.main()`을 직접 부르는 자식 변형 행을 더한다.
  - G10: 봉인 표의 expect node를 정정한다(보조 관찰 결과에 따라).

## 사후 관찰: `build/test-residual-guard/impl/case-space-post-4.md`

# TEST-RESIDUAL-GUARD 사후 관찰 4(슬롯 끝 정리 때 발견) — p9

- **봉인:** 앞 기록(봉인·추록·관측 1, 사후 2 `995c14f6`, 사후 3 `4bc8fb0b`)은 바꾸지 않는다.
- **발견:** 2026-12-27 07:08 KST, 임시 tree를 정리하다가 `rcy-p9-rg-mut-G9` pytest가 돌고 있는 것을 보았다.

## P-6. 멈췄다고 여긴 r1 변이 루프가 살아서 돌았다(운영 결함, L34 위반)

**관측:**
- r1 루프(`heavy_mutants.sh` r1, bash PID 43512, 03:13 시작)를 04:28에 TaskStop했다. 이때 G3 python 넷도 내가 멈췄다.
- 그러나 TaskStop은 바깥 셸만 끝냈다. bash 루프는 살아남아 다음 변이를 계속 띄웠다.
  - 모두 빈 node(전체 suite)였고 각 1,800 s 상한에서 -9로 끝났다.
  - G4 04:28–04:58, G5 04:58–05:28, G6 05:28–05:58, G7 05:58–06:29, G8 06:29–06:59, G9 06:59–07:08(내가 멈춤)
- TaskStop 뒤 확인은 그때 있던 python 프로세스만 봤다. bash 루프 자체는 보지 않았다.
- 07:08에 bash 셋, python 넷, `du` 하나를 멈췄다. 남은 것은 0이다.

**결과:**
- **동시 pytest:** 04:28–07:08에 내 다른 pytest 실행이 모두 이 루프와 동시에 돌았다. L34 "pytest 한 번에 하나"를 어겼다.
  - 이 단위: `mut2-G1..G21`(04:29–04:37), `mutmod-G5`·`mutmod-G10`·`tql-crlf`(04:37–04:43). 모두 r1 G4(04:28–04:58)와 겹쳤다.
  - WRITER r5 묶음 A~F(04:43–06:57), G04-F1 반복(06:57–06:59)
  - G9(06:59:55–07:08)는 내 pytest와 겹치지 않았다.
- **결과 파일 섞임:** `runs/mutants.txt`의 `MUTANTS-DONE` 뒤에 r1 줄 다섯(G4~G8, -9)이 덧붙었다(`heavy-mutants.log`에도 G4~G9 `FileNotFoundError`).
  - 원본은 그대로 두었다: `mutants.txt` `bc63c6c5ee4607d6`
  - 분리본 `runs/mutants-r2.txt` `5236485ae2bf15c5`는 r2 22줄 + `MUTANTS-DONE`이다. 보고 `report-heavy-r403.md`가 처음 적은 해시와 같다.
  - 분리본 `runs/mutants-r1-stray.txt` `fe6c49ab020be7f6`는 r1 다섯 줄이다.
- **자원:** r1 실행들의 시작 commit은 G4 10.6 → G8 6.94 GB였다. hold는 0이었다. 내가 본 가장 낮은 commit 여유는 06:54의 3.45 GB(두 suite 동시)였다.

**판정에 미친 영향(판단):**
- **통과·생존:** 부하 아래에서 통과한 행은 더 나쁜 조건에서 통과한 것이다. 생존 G5·G10은 코드 분석으로 원인이 섰다(사후 3, G5는 모듈 53 통과, G10은 모듈 7 실패).
- **죽임 20:** 부하로 생긴 거짓 죽임일 수 있는지 봤다.
  - 각 실패 메시지가 변이의 뜻과 맞는다. 예: G3·G7·G8·G17은 자식이 bound까지 끝나지 않음(`code None`), G13은 짧은 대기 대신 3.0 s, G9는 단계 이름.
  - 시간 경계에 걸린 실패는 보이지 않는다.
- **깨끗한 재실행:** 하지 않았다. root가 정한다. 22개 다시 돌기는 약 25분이다.

**재발 막기(이 단위 도구):**
- 배경 루프를 멈출 때는 bash 루프 PID부터 멈추고, 명령줄로 남은 bash·python을 다시 센다.
- 루프 스크립트가 시작할 때 자기 PID를 `runs/`에 적게 한다(다음 판).

## 사후 관찰: `build/test-residual-guard/impl/r2/post-1.md`

# TEST-RESIDUAL-GUARD r2 사후 관찰 1(R1·R2 첫 시도 뒤, 고침 전) — rcy-claude-p9

- **봉인:** `r2/case-space-addendum-3.md` `c9b50f0675a23e1c`는 바꾸지 않는다.
- **실행:** `runs/light.txt`

## P-R2-1. 후보 폴더에 ruff 캐시가 생겨 runner가 시작 전에 멈췄다(도구·운영, 시험 결과 아님)

**관측:**
- `R1-module-lf`와 `R2-g5-a04c` 모두 pytest 전에 `run.py`가 `AssertionError: .ruff_cache/0.15.22/158357511538147647`로 끝났다.
- pytest는 돌지 않았다. 결과 판정은 없다.

**원인:**
- 시험 편집 뒤 `ruff check`·`ruff format --check`를 `r2/candidate/tests/integration/test_residual_guard.py`에 직접 돌렸다.
- ruff는 가장 가까운 `pyproject.toml`인 `r2/candidate/pyproject.toml`을 프로젝트 루트로 잡고, 그 아래에 `.ruff_cache/`를 만들었다.
- `run.py`는 후보 폴더의 모든 파일이 overlay 목록에 맞는지 단언하므로 거기서 멈췄다.
- WRITER r6 후보는 `pyproject.toml`을 담지 않아 캐시가 저장소 루트에 생겼다. r6 후보 폴더는 깨끗하다(확인함).
- `check.py`는 정해진 파일 목록과 stdin ruff를 쓰므로 영향이 없다(`check.json`의 diff·왕복·봉인 그대로).

**고침(이 기록 뒤):**
- `r2/candidate/.ruff_cache/`를 지운다. 내가 만든 캐시이고, 후보 bytes가 아니다.
- R1·R2를 같은 스크립트로 처음부터 다시 돈다.
- 다음부터 TRG 후보 파일의 ruff는 `check.py`(stdin)로만 돌린다.

## 사후 관찰: `build/test-residual-guard/impl/r2/heavy/post-1.md`

# TRG r2 HEAVY 사후 관찰 1(재실행 뒤 정리 때 발견) — rcy-claude-p9

- **봉인:** `heavy/slot-note.md` `f0410425`와 공통 슬롯 기록 `d0c49fa6`은 바꾸지 않는다. 고치기 전에 쓴다.

## P-T1. G20 변이가 남긴 고아 worker를 `own_procs`가 놓쳤다(L34 잔류)

**관측:**
- 재실행이 끝난 뒤 TEMP에 `rcy-p9-rg-mutr2-G20`이 남았다. 지우려 하자 `tmp/bt/test_rg_a09_an_idle_process_po0/project`가 "Device or resource busy"였다.
- 프로세스 PID 18848이 살아 있었다.
  - 명령줄: base Python `Python313\python.exe -B -s -X utf8 -c "from multiprocessing.spawn import spawn_main; spawn_main(parent_pid=43760, …)" --multiprocessing-fork`
  - 생성 03:38:29Z로 G20 실행 중이다. 부모 43760은 이미 없다. 작업 집합 16.2 MB, 자식 0
- **원인(판독):**
  - G20 = "process pool 깨움 없음"이다(`mutants/G20.json`이 `_threads_wakeups` 순회를 빈 목록으로 바꿈). 목표 행 A09는 닫지 않은 `ProcessPoolExecutor`다(`case-space.md:120`·`:187`).
  - 변이 아래에서 pool worker가 깨워지지 않았고, 시험 process가 끝난 뒤 worker가 고아로 남았다.
  - `own_procs.py`는 명령줄의 `rcy-p9-`나 runner 경로로 내 python을 찾는다. multiprocessing worker는 base Python(`sys._base_executable`)으로 뜨고, 명령줄에 둘 다 없어 0으로 셌다.
- **영향:**
  - 03:38:29Z부터 이 관찰까지, `own_procs 0`이라 적은 이후의 가드(TRG 변이 G21과 끝, WRITER r7 X0~X6, TRG r3 Y1~Y3)는 사실 잔류 1개와 함께 돌았다.
  - 유휴 process라 CPU 부하는 없고, 커밋 여유는 그 사이 9.89 GB 이상이었다. 결과 판정을 바꿀 근거는 보지 못했다(판단).
  - 그래도 L34 "잔류 0"은 지켜지지 않았다.

**처리:**
1. 이 관찰을 봉인한 뒤 PID 18848을 `taskkill /T /F`로 끝내고, TEMP tree를 지운다. 둘 다 내 실행이 남긴 것이다.
2. 결과 재실행은 하지 않는다. root가 정한다.
3. **도구 제안(다음 판):** `own_procs.py`에 "부모가 없는 `multiprocessing.spawn` worker"와 "cwd·명령줄이 내 TEMP tree를 가리키는 process" 규칙을 더하고, dummy로 증명한다.

## 구현·HEAVY 보고: `build/test-residual-guard/publish-prep/combined-slot-note.md`

# TRG 합친 실행 슬롯 기록(계획, root 판정 writer r19 `9235a18b20865521`, r589) — rcy-claude-p9

- **실행 전에 쓰고 봉인한다**(`combined-slot-note-seal.txt`). 슬롯을 받으면 이 순서대로 바로 시작한다. 자기 최종 승인 아님.
- **목적(판정 r19 "R-1 and TRG"):** TRG는 나중에 게시하는 쪽이다.
  - 그때 main과 3-way를 다시 하고, 합친 정확 tree에서 HEAVY 슬롯 안(`heavy_procs` 래퍼)으로 네 가지를 돈다.
  - WRITER 새 두 모듈, 병합 durability 모듈, TRG 모듈, 전체 suite 1회다.

## 1. 기준(B)과 TRG 후보

- **B = 슬롯 시작 때의 main(`git --no-optional-locks rev-parse main`).**
  - WRITER가 공개됐으면 B는 WRITER 공개 commit이나 그 뒤다.
  - 아직이면 B = `3be2fc3b` + WRITER r7 후보(overlay)다.
  - B는 아래 S0이 `combined-base.json`에 적고 따로 봉인한다(`combined-base-seal.txt`). 이 기록은 바꾸지 않는다.
- **S0 확인(pytest 전):**
  1. WRITER 공개 확인: B의 tree에서 WRITER 21파일의 blob id가 `tree-writer.json`의 새 blob과 같아야 한다.
     - 다르면(공개 때 고친 것) 다른 파일·줄을 `post-*.md`에 적는다. 그 bytes를 기준으로 삼고 계속한다.
     - WRITER 파일이 B에 없으면 B = `3be2fc3b` + WRITER r7 overlay로 둔다.
  2. **TRG 3-way 다시:** TRG 5파일마다 ours = `candidate/<f>`, base = 준비 때 기준(tree `f8de23d2`의 `<f>`, 새 파일이면 없음), theirs = B의 `<f>`다.
     - theirs = base이면 결과는 ours다.
     - 다르면 `git merge-file -p --diff3`(stdout만, 판독 사본은 `scratch/remerge/`)로 병합한다.
     - 충돌이면 멈추고 기록한다(root 결정). 충돌 0이면 병합본과 줄 대조를 기록한다.
     - 최종 후보는 `candidate-final/`이다(바뀐 것이 0이면 `candidate/`의 bytes 사본).
  3. `tools/exact_tree.py --base B --overlay [WRITER r7 overlay 필요할 때] --overlay candidate-final --compare (base|1)`로 합친 tree T와 바뀐 파일 목록을 적는다(`tree-combined.*`).
  4. `combined-base.json` = {B, overlays, T}를 쓰고 봉인한다.
     - 실행기 `tools/run.py`가 실행마다 tree를 조립한 뒤 tree id를 다시 계산해 T와 같음을 단언한다.

## 2. 실행기와 자원

- **`tools/run.py`:** TRG r3 `run.py`(`bcfa92a7`) 꼴이다.
  - 바뀌는 것: 기준·overlay를 `combined-base.json`에서 읽고, 조립한 tree의 tree id = T를 단언한다(`exact_tree.tree_id`).
  - 그대로인 것: L34 슬롯 고침(시작 RAM ≥ 6·커밋 ≥ 3 GB 대기, 실행 중 커밋 < 2 GB면 트리를 끊고 버린 뒤 다시, 세 번이면 STOPPED), blob 확인, CR 0, import origin, `-W error::ResourceWarning`, offscreen
  - 결과는 `runs/<label>/`에 둔다.
- **실행 tree 자리(규칙 예외, root가 막으면 따름):** 실행 tree와 basetemp는 지금까지의 모든 HEAVY처럼 OS TEMP `rcy-p9-cmb-<label>`에 둔다.
  - 이유 하나: 같은 조건(저장소 작업 디렉터리 밖, 경로 길이)에서 앞 증거와 비교한다.
  - 이유 둘: `tests/property/test_publication_case_space.py`가 `root / ".git/index"`를 참조한다. tree를 저장소 안 `scratch/`에 두면 바깥 저장소가 보일 수 있다.
  - 그 밖의 임시 파일(판독 사본, 병합 중간, 로그 사본)은 `scratch/`에만 둔다. 실행이 끝나면 TEMP tree는 실행기가 지운다.
- **잔류(판정 writer r18, `decision-heavy-procs-r1`):** 묶음 전체를 래퍼로 감싼다.
  - `heavy_procs.py run --owner p9 --label trg-combined -- bash tools/combined.sh`
  - 각 단계 앞에서 `heavy_procs.py check --owner p9 --also-regex 'rcy-p9-'`를 한다. 0이 아니면 그 자리에서 멈춘다.
  - 래퍼 끝 종료 4(남은 것 있음)이면 그 기록을 `post-*.md`로 옮긴다.
- **L34:** pytest는 한 번에 하나, 슬롯 안에서만 돈다. 시작마다 커밋 여유를 확인하고(실행기), 다른 세션의 실행은 커밋 여유로만 본다.

## 3. 단계와 기대(합친 tree T, LF)

| ID | 실행 | timeout | 기대 |
| --- | --- | --- | --- |
| C0 | 전체 `tests` `--collect-only` | 600 s | 수 N을 적는다. B = WRITER 공개 commit(그 뒤 시험 변경 0)이면 N = **33,839**(WRITER F 33,785 + TRG 모듈 54). 다르면 사유를 적는다(B의 시험 변경 등) |
| C1 | `tests/integration/test_writer_batch.py tests/unit/test_writer_load.py` | 1800 s | **69 passed**(r6 A·E와 같은 node 수), 종료 0. TRG 잔류 감시 아래 세션 끝 실패(종료 7) 0 |
| C2 | `tests/integration/test_append_durability_crash.py`(병합 모듈) | 1800 s | **152 passed**(r6 C와 같음), 종료 0 |
| C3 | `tests/integration/test_residual_guard.py` | 1800 s | **54 passed**(r3 Y1과 같음), 종료 0 |
| C4 | 전체 `tests` 1회 | 14400 s | 모두 통과(junit failures 0·errors 0), 수 = C0의 N, 종료 0. guard 줄(notice·진단)이 있으면 그대로 적는다(실패가 아님) |

- **변이:** 이 묶음에는 변이가 없다. 변이를 다시 걸 일이 생기면 KILLED는 판정 r19의 봉인 표 기준이다. rc ≠ 0이고 STOPPED가 아니며, 봉인 죽일 행 가운데 적어도 한 행의 node가 모두 실패해야 한다.
- **결과 읽기:**
  - STOPPED·hold 줄은 결과가 아니고, 같은 슬롯 안에서 다시 돈다.
  - 기대와 다른 것(실패, 수 차이, 종료 7·8, 잔류)은 고치기 전에 `post-*.md`에 먼저 적는다. 남은 단계는 계속 돌고, 고침은 root가 정한다.
- **보고:** `combined-report.md`(단계별 결과, 시각, 자원, 잔류, tree T)와 `sha256.txt`. 그다음 root에 알리고 슬롯을 놓는다.

## 구현·HEAVY 보고: `build/test-residual-guard/publish-prep/combined-slot-note-addendum-1.md`

# TRG 합친 실행 슬롯 기록 추록 1(root 판정 r592) — rcy-claude-p9

- **봉인된 계획:** `combined-slot-note.md` `f72570aa`(04:45:47Z)는 바꾸지 않는다. 이 추록이 둘을 더한다.

## A1-1 기준 B(판정 r592 "합친 실행 기준은 그 commit으로")

- **B = WRITER commit `134700079f084cce98aca01edecbba15b9a1139b`**(tree `30ddcd0e`)다.
  - 슬롯 시작 때 main이 그것이면 `s0.py` 기본값(main)이 곧 B다.
  - 아니면(CI 중 등) `s0.py --base 13470007`로 돌리고, 그 사실을 보고에 적는다.
- **미리 확인(`scratch/dry13`, pytest 0):**
  - S0 판정은 WRITER "published"(21/21 준비 blob 그대로)이고, TRG 5파일은 모두 "B unchanged since preparation"이다.
  - 합친 tree는 **`7bb0f40699b01567db9a7390251fc22241a3a02e`**(640파일)다.
  - 실행기 `--assemble-only`도 같은 id를 단언하고 통과했다.
  - 슬롯 시작 때 B가 같으면 T도 이 값이어야 한다. 다르면 사유를 적는다.
- **C0 기대 수:** B 위에서 계획대로 33,839다. `13470007`이 더한 것은 `docs/reviews/` 문서 하나라 시험 수는 같다.

## A1-2 실행 tree 기록(`decision-heavy-tree-location-r1.json` `a08a574b`)

- 실행 tree·basetemp는 OS TEMP `rcy-p9-cmb-<label>`이다(판정 수락).
- 실행기 `tools/run.py`가 `summary.json`에 셋을 적는다:
  - `temp_tree`(경로)
  - `temp_tree_created`(만든 시각)
  - `temp_tree_removed`(실행 뒤 지운 것을 확인)
- 보고 `combined-report.md`에 실행마다 이 셋을 옮긴다.

## 사후 관찰: `build/test-residual-guard/publish-prep-r2/post-1.md`

# TRG 공개 준비 r2 사후 관찰 1(S0 멈춤, root 판정 r628) — rcy-claude-p9

- **봉인:** `publish-prep/combined-slot-note.md` `f72570aa`와 추록 1 `55aa7b64`는 바꾸지 않는다. 이 관찰을 쓴 뒤 `--accept-writer-diff`로 S0를 다시 돈다(계획 §1 S0-1 "다르면 post에 적고 그 bytes를 기준으로 계속").

## P-R2-1. B = `ae1d14aa`에서 WRITER 21파일 가운데 `status.py`만 준비 blob과 다르다

- **관측(`s0.py --base ae1d14aa`, 06:37:21Z):** WRITER published 20, differ 1(`src/recoryn/app/status.py`), 종료 2(S0-STOP)
- **원인(판독):**
  - 그 파일을 바꾼 것은 `13470007..ae1d14aa` 가운데 UI-STALE 공개 commit `7feaaf1` 하나다(`git log -- status.py`).
  - `ae1d14aa`의 `status.py`(blob `4464fae407d2`)는 sha256 `9c6d4cf17fc0087e`다. 이것은 UI-STALE r2 후보 `status.py`와 같다.
  - 그 후보는 WRITER 판에 22줄을 더한 것이다(줄 삭제 0, UI-STALE 공개 준비 `prep.md` §3).
  - 그래서 WRITER가 바뀐 것이 아니라, 그 위에 UI-STALE이 더해진 것이다.
- **TRG에의 영향:**
  - TRG 5파일과 `13470007..ae1d14aa`가 바꾼 15파일의 교집합은 0이다.
  - 그래서 3-way 결과는 TRG 후보 bytes 그대로일 것이다(다음 S0가 확인).
- **처리:** `--accept-writer-diff`로 S0를 다시 돌려 tree를 계산한다. 시험 재실행은 하지 않는다.
  - 판정 r628: UI-STALE·GF-10과 함께 돈 확인은 각 공개 commit의 CI 몫이다.
  - 합친 실행(`decisions-r5` 수락)은 `13470007` 위였다.
