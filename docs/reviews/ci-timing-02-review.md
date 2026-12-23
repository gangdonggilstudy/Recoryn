# CI-TIMING-02 GUI tick·관리 보유 판정과 진단 기록 정리 검토

CI-TIMING-01의 후속이다(판정 `build/ci-timing-01/decisions-r3.json`). 시험과 g15 사례 문서만 바꾼다. HB4·IDX-UI의 관리·GUI tick·sealer root 보유 판정을 LAT sealer와 같은 귀속 보유(보유 − 그 안의 SQLite 호출)와 보유별 CPU 상한으로 바꾼다(공개 문서 검토 P9CIT-01 반영). `held()`가 진단 기록(details·waits)도 비우고, G-P17a 이후 사실과 다른 'append가 mutex 안에서 fsync한다'는 주석을 고친다. SQLite 안의 대기(빈틈 G)는 시간으로 판정하지 않으며, 한 호출의 결정적 지연은 IDX-SCALE 벽시계 행이 덮는다. 이 단위는 GUI tick 흔들림 위험을 줄이지 않고, 다음 흔들림 때 원인을 가를 기록을 더한다.

이 문서는 비작성자 재검을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다.

- 재검: root가 배정한 비작성자 하위 에이전트가 main f1e08bf에서 했다. ACCEPTABLE이고 S3 3건(사례 문서 덧붙이기 원칙, busy 대기 문장 범위, 기록 정밀도)이었다. 검토자 변이 6개 중 5개를 잡고, SQLite 안 대기(K5)는 기대대로 놓친다.
- 판정 decisions-r1에 따라 작성자 r2가 주석과 문서만 고쳤다. root는 r2 시험이 r1과 AST가 같고 사례 문서가 f1e08bf 문서 bytes 뒤에 §19만 덧붙였음을 기계적으로 확인했다.
- 작성자는 rcy-claude-p8이다. 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다. 원격 CI에서의 거동은 공개 뒤 기록으로 확인한다.

- 재검 원문: `build/ci-timing-02/recheck-root/report.md`, raw SHA256 `6ce4ea418d308ebfcee8c516d51d380c9c6600df553658383ffc1e0860a9b47f`.
- 작성자 증거: `build/ci-timing-02/report.md` `943dab8e54efb44a4801bc91a81ea77098fd36f6593046d25abbc08087e18c77`, `r2/report.md` `dc46d3c31c082abf2052dec4012abe35e9d2de3092c781239f18881e73b4dbfb`.
- 판정: `build/ci-timing-01/decisions-r3.json` `59bdee07e1ec584cd5b01e0051bb36a6a06f0e0108dba39100f7106fab3be0e8`, `build/ci-timing-02/decisions-r1.json` `629b5874c415436115f4cf3e22eed20094c823fe05a6fabf9b8a5652171d02b0`.
- 공개 파일(이 commit, LF SHA256):
  - tests/integration/test_seal_mutex.py `8775fa5098b3709912e73637bd0a40fb1ece2e27ae88ffb8e4d35019fd60adac`
  - docs/testing/g15-seal-mutex-cases.md `f4e486d99aa81449e27ae12125a5417ae178625c5b75334fbf5a53d53b36781b`

## 재검 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 3(점검 (6) 불충족 1건 포함, 판정·검출력 영향 없음)

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아 root가 반환 본문을 저장했다. 대조한 증거는 `scripts/mutants.py` ad50bcd5…, `scripts/run.sh` ec6104e4…다. 판정, 표, 발견은 반환 본문 그대로다. root 판정은 `build/ci-timing-02/decisions-r1.json`이다.

# CI-TIMING-02 비작성자 재검(root 대리)

- 검토 대상: 작성자 rcy-claude-p8, `build/ci-timing-02/report.md` `943dab8e…`(REVIEW_READY). 후보 시험 `a176a61f…`, 후보 문서 `11c53c1e…`, `candidate.diff` `57acb435…`, analysis `ca466279…`, case-space `2ce54bff…`(봉인 10:59:52Z)
- 기준: main `f1e08bf`(HEAD 그대로, 작업 트리의 대상 두 파일은 HEAD와 같음). 판정 근거는 `build/ci-timing-01/decisions-r3.json` `59bdee07…`
- 검토자 쓰기: 이 폴더뿐이다. 저장소 편집, Git 쓰기, herdr, 네트워크, 하위 에이전트, Workflow는 쓰지 않았다. 시험 프로세스는 한 번에 하나만 돌렸고, 매 실행 전에 메모리를 점검했다(RAM 12.5~12.9 GB, 커밋 여유 7.4~8.3 GB).
- 변이는 작성자의 `mutants_02.py`를 쓰지 않고 따로 정의했다(`scripts/mutants.py` `ad50bcd5…`, 위치와 방식이 다르다).

## 1. 점검 결과 요약

| # | 점검 | 결과 |
|---|---|---|
| 1 | 후보 기준 = `f1e08bf`, 차이는 (a)(b)(c)만 | **충족.** `f1e08bf` 시험 blob `41b05308…`, 문서 blob `99992705…`는 작성자가 적은 BASE와 같다. 내 `diff -u`(BASE→후보) hunk가 `candidate.diff` hunk와 같다(머리줄 제외). 시험 차이는 7 hunk이고 모두 (a)·(b)·(c)·분모에 속한다. 제품 코드 차이는 0이다 |
| 2 | (b) 새 판정의 검출력 | **충족.** 변이 6종(§3). SQLite 밖 대기는 귀속 판정, SQLite 안 CPU는 CPU 판정, sealer 검증을 root 안으로 옮긴 변이는 구조 판정이 잡는다. SQLite 안 대기(K5)는 4/4 생존해 빈틈 G를 확인했다. 수용할 수 있다고 본다(§4) |
| 3 | 모듈 LF·CRLF | **LF 104/104(294초), CRLF 104/104(271초).** JUnit 기준 tests 104, failures·errors·skipped 0 |
| 4 | (a) `held()` 기록 정리 | **충족.** REG·IDX-SCALE에서 `held()` 직전에 0.06초 setup 보유를 넣어 봤다. BASE 시험은 그 보유가 `long_holds`에 남고, 후보 시험은 4행 모두 `[]`다(§5) |
| 5 | (c) 주석이 현재 코드와 맞는가 | **충족.** `storage/chunks.py` 473~495행과 `6156b65`·`319a05f` 메시지로 확인했다(§6). 줄 범위 표기 하나만 어긋난다(CIT02R-03) |
| 6 | g15 문서는 HEAD 바이트 뒤에 덧붙이기만 | **불충족(CIT02R-01, S3).** §18.2의 두 줄을 제자리에서 고쳤다. 첫 차이는 byte 122094(1333행)다 |

## 2. 발견

| ID | 등급 | 위치 | 내용 | 권고 |
|---|---|---|---|---|
| CIT02R-01 | S3 | 후보 문서 1333·1337행, `work/apply_doc.py` `EDITS` | 점검 (6)을 충족하지 않는다. §18.2의 두 문장 끝에 "§19(CI-TIMING-02) 뒤로는 HB4·IDX-UI에도 계측이 있다."와 "§19에서 귀속·CPU 판정으로 바꿨다."를 덧붙였다. 그래서 HEAD 바이트가 후보의 접두가 아니다. 내용은 사실이고 오해를 낳지도 않는다. G-P15b(`319a05f`)가 머리 상태 줄을 고친 전례도 있다. 다만 직전 단위 CI-TIMING-01(`f1e08bf`)은 덧붙이기만 했다 | `EDITS` 두 개를 빼고 §19만 덧붙인다. §19.1이 이미 바뀐 사실을 적고 있다. 제자리 안내를 root가 허용하면 그대로 둬도 판정에는 영향이 없다 |
| CIT02R-02 | S3 | 후보 시험 주석(CI-TIMING-02 항목, 456~460행), 문서 §19.2 "빈틈 G" 항목 | "SQLite 안 busy 대기는 G-P17a 구조 시험이 root 밖으로 막는다"는 문장이 실제보다 넓다. 그 시험(`test_append_fencing.py` 638~870행)과 제품의 `busy_timeout=0` 후 root 밖 재시도는 등록(sealer), capture health(`_health_transaction`), 의도 투영(`_project_intent_retry`) 경로에만 있다. HB4의 관리 쓰기(`_transaction()`의 `BEGIN IMMEDIATE`, `library.py:801-810`)와 tick 읽기는 연결 기본 busy_timeout(5초, `library.py:284`)으로 root 안에서 돈다. 검출 손실은 없다. HB4·IDX-UI는 원래 SQLite 경합을 만들지 않으므로 BASE 벽시계도 이 경우를 보지 못했다 | 문장을 좁힌다. 예: "sealer 등록의 busy 대기는 G-P17a 구조 시험이 root 밖으로 막는다. 관리·tick 경로의 SQLite 안 대기는 시간으로 판정하지 않으며, 단일 호출의 결정적 지연은 IDX-SCALE 벽시계가 덮는다." |
| CIT02R-03 | S3 | 기록 정밀도 | (i) 봉인된 case-space §4의 MT4는 `unfinished_sessions`·HB4 inventory 3행이었다. 그런데 실행·보고된 MT4는 `finalize_unfinished`·HB4 finalize 3행이고, 바꾼 사실이 적혀 있지 않다. 내 K4가 9행 모두(inventory 포함)에서 같은 종류를 잡으므로 결론은 같다. (ii) 문서 §19.1(c)와 analysis가 인용한 `storage/chunks.py:439-497`은 실제로 `_append` 439~503행이다(root 구간은 473~495행). (iii) `candidate.diff` 머리줄 경로가 `basefiles/…`와 Windows 절대 경로라 `git apply`로 바로 적용되지 않는다. hunk 내용은 내 diff와 같다 | (i) report §4나 문서 §19.4에 한 줄로 공개한다. (ii) 줄 범위를 고친다. (iii) 참고만 한다 |

- D-2(작성자가 공개한 사항, 결함 아님): 이번 실행에서도 tick 보유의 SQLite 몫은 0.0001~0.0003초뿐이라 귀속 보유가 벽시계와 거의 같다(LF tick 벽시계 0.0022~0.0036초, 귀속 0.0021~0.0033초). 따라서 CPU 0으로 관측된 0.4518초 같은 SQLite 밖 off-CPU 지연(선점, GIL, 파일 시스템)은 새 판정에서도 그대로 실패한다. 이 단위는 흔들림 위험을 줄이지 않고, 원인 분리용 SQLite·CPU 열과 SQLite 안 CPU 판정을 더할 뿐이다. 작성자 권고(채택하고, 다음 흔들림 때 기록으로 원인을 가름)에 동의한다. 흔들림이 다시 나면 tick 계열 상한만 따로 정하는 안(예: 큐 여유 1.28초 안의 값)을 그때 검토할 수 있다.

## 3. (b) 검출력: 검토자 변이(각 1회, 대상 행만, `f1e08bf` src + 후보 시험, LF)

- 제품 변이는 판정 thread를 이름으로 골라, Library마다 첫 호출 한 번에만 지연을 넣는다. 발화 표식 `MUTANT-Kn-FIRED`가 행마다 찍혔다.
- 변이 뒤 src는 `f1e08bf` 바이트로 복원했고, 복원을 `diff`로 확인했다.

| 변이 | 주입 | 대상 | 결과 | 실패한 판정(측정) |
|---|---|---|---|---|
| K1 | `get_session` root 안, SQLite 밖 0.6초 sleep(tick) | IDX-UI 4 | **4/4 FAIL**(기대 FAIL) | `longest_attributable('g15-gui-tick')` 0.6013~0.6027초. CPU 0~0.0156초 |
| K2 | `get_session` root 안, SQLite 함수 속 0.6초 thread CPU(tick) | IDX-UI 4 | **4/4 FAIL**(기대 FAIL) | `longest_cpu` 0.6094초. 귀속은 0.0022~0.0034초라 빼기만으로는 숨는다 |
| K3 | sealer read-back 검증(`retry_sealed_read(_verified)`)을 root 안으로 | HB4 9 + IDX-UI 4 | **IDX-UI 4/4 FAIL, HB4 9/9 PASS**(기대와 같음) | IDX-UI: `sealer_locked_verify` 6·12·6·12로 구조 판정이 4행 모두 잡는다. 한 행은 그보다 먼저 sealer 귀속 0.71초에서 실패했다. HB4: park가 `_prepare` 경계(root 밖)라 관리가 기다리지 않고, sealer 벽시계도 0.016~0.024초라 BASE 벽시계도 못 잡는 경우다. HB4가 잡는 MU7형(park를 root 안에 둠)은 `finished_while_parked`(구조, 이번에 바뀌지 않음)로 판정된다 |
| K4 | `_require_history` root 안, SQLite 밖 0.6초 sleep(관리) | HB4 9 | **9/9 FAIL**(기대 FAIL) | 관리 귀속 0.6011~0.6018초 |
| K5 | `get_session` root 안, SQLite 함수 속 0.6초 sleep(tick) | IDX-UI 4 | **4/4 PASS = 생존**(빈틈 G, 기대와 같음) | 벽시계 0.6020~0.6029초, SQLite 0.6004~0.6008초, 귀속 0.0019~0.0038초. `long_holds`에는 기록된다 |
| K6 | `_require_history` root 안, SQLite 함수 속 0.6초 thread CPU(관리) | HB4 9 | **9/9 FAIL**(기대 FAIL) | 관리 CPU 0.6094초, 귀속 0.0013~0.0034초 |

- 작성자의 MT3 cand 4/4 PASS, base 4/4 FAIL과 내 K5 결과가 같다. 빈틈 G는 실재하고 기대대로다.

## 4. HB4·IDX-UI가 잡으려던 G15 회귀와 빈틈 G의 수용성

- **HB4:**
  - 핵심 성질은 "다른 세션 관리가 park된 seal을 기다리지 않음"이고, `finished_while_parked`가 구조로 판정한다. G15 검토 R1b·V1의 HB4 6행이 이것으로 검출됐다. 이번에 바뀌지 않았다.
  - 시간 판정은 G04 PERF 기대(관리의 root 보유가 짧음)와 sealer 보유를 뒷받침한다. 새 판정은 SQLite 밖 대기(K4)와 SQLite 안 CPU(K6)를 잡는다.
- **IDX-UI(G05R-02):**
  - 성질: tombstone 1,000에서도 GUI tick 대리의 root 보유가 짧고, 녹음 보존이 성립한다.
  - 색인 우회 회귀(IX4·IX5, G15 검토 V3·V4)는 `locked_journal_reads` 구조 판정이 n1000 행에서 잡는다. 그 시간 성분(journal 파일 읽기)도 SQLite 밖이라 귀속 판정에 남는다.
  - sealer sync·검증을 root 안으로 옮기는 회귀는 구조 판정이 잡는다(K3, 작성자 R1).
  - tick이 sealer를 기다리는 일은 acquire 대기로 나타난다. 이것은 이전에도 판정하지 않았고 sealer 보유 판정이 대신한다. sealer의 root 안 commit은 CI-TIMING-01 D-1 (B)로 이미 뺐다.
- **SQLite 안 대기(빈틈 G)에 숨을 수 있는 것:**
  1. tick·관리 경로가 root 안에서 commit(fsync)을 하게 되는 회귀. 디스크 지연에 따라 달라지며, 이 PC 디스크에서는 BASE 벽시계로도 0.5초에 못 미쳤을 것이다.
  2. 관리 쓰기의 busy 대기(외부 쓰기 잠금). HB4는 이런 상황을 만들지 않는다(CIT02R-02).
  3. 큰 라이브러리의 느린 색인 질의. 페이지 캐시 안에서 돌면 SQLite 안 CPU라 CPU 판정이 잡는다(K2·K6). cold I/O라면 놓친다.
- **IDX-SCALE은 여전히 벽시계다:** `held()`로 재고 SQLite 계측이 없으며, N {0, 100, 400, 1000} × create·get·register·list를 잰다. 그래서 `_live`·`get_session` 경로가 결정적으로 느려지는 SQLite 안 지연은 IDX-SCALE get_session 행이 잡는다. 코드를 읽고 한 추론이다. root 지시로 변이는 HB4·IDX-UI 행에만 돌렸다.
- `chunks()`의 `_chunk_rows`(세션 청크 수에 비례)는 이전에도 대규모 벽시계 행이 없었다. G15 검토의 남는 위험과 같다.
- **판단:** 수용할 수 있다. 근거는 LAT sealer에서 받아들인 D-1 (B)와 같다. 놓치는 범위는 실측으로 확인했다(K5). 다만 CIT02R-02처럼 남는 위험을 정확한 문장으로 적어야 한다.

## 5. (a) `held()` 확인(`scripts/probe_held.py` `7890d88e…`, 기록 `runs/probe-held.*`)

| 시험본 | REG n0 | IDX-SCALE create n0 | get n0 | register n0 |
|---|---|---|---|---|
| BASE(`f1e08bf`) | `[['MainThread', 0.0604, None, 0.0156, []]]` | `[['MainThread', 0.0602, …]]` | `[['MainThread', 0.0603, …]]` | `[['MainThread', 0.0602, …]]` |
| 후보 | `[]` | `[]` | `[]` | `[]` |

- 판정값(`root_hold_s`)은 두 시험본에서 같은 크기(0.0009~0.0031초)다. 판정은 바뀌지 않았다.
- 모듈 실행에서 REG·IDX-SCALE `long_holds`는 LF·CRLF 모두 합계 0이다.
- 대조 행 `G15-METER-held-alone`은 LF·CRLF 모두 통과했다. 두 단계 oracle(빈 기록 → 동작 보유 1건, waits 1건)은 case-space §3.1과 같다.

## 6. (c) 주석 확인

- `chunks.py` 473~495행이 새 주석과 맞는다. append의 root 구간은 셋이다: 허가 확인과 payload 쓰기(첫 블록이면 open), journal 쓰기, 상태 갱신. `sync(self._pcm)`·`sync(self._journal)`은 그 사이 root 밖에 있고, 둘이 끝난 뒤에야 append가 돌아온다.
- `6156b65` 메시지("append held the Library root mutex through its payload fsync and its journal fsync" → 바뀜, "append still returns only after the payload sync and then the journal sync")와 `319a05f` 메시지(0.23~1.04초)가 "Before G-P17a … 0.23-1.04 s"와 맞는다.
- HB4 주석("append hold is measured only")도 맞다. 후보 시험에 fsync가 mutex 안이라고 하는 다른 문장은 없다(검색 확인).

## 7. 실행 기록(`runs/`, 앞 16자리 sha256)

| 실행 | 결과 | log / xml |
|---|---|---|
| module-lf(`git -c core.autocrlf=false archive f1e08bf` + 후보 시험) | 104/104, 294초 | `fa5c1bfe…` / `63c94e30…` |
| module-crlf(autocrlf=true archive, src·tests .py 238개 모두 CRLF, 후보 시험 CRLF 변환) | 104/104, 271초 | `92281c18…` / `d10364df…` |
| probe-held | 8 passed | `06cd9d27…` / `fd073edc…` |
| mut-K1~K6 | §3 | K1 `7427b8fa…`, K2 `1fb9b1fc…`, K3 `ff28fd76…`, K4 `668fd72e…`, K5 `3ef693f6…`, K6 `5f03baa0…` |

- 실행기 `scripts/run.sh` `ec6104e4…`: `python.exe -I -B -X utf8 -m pytest -p no:cacheprovider -W error::ResourceWarning`, basetemp와 TEMP는 이 폴더 안이다.
- 요약기 `scripts/summarize.py` `cd2553fc…`. diff는 `tmp/test.diff` `53b50c80…`, `tmp/doc.diff` `8bbbe9c3…`다.
- 측정: HB4 관리 귀속 LF 0.0008~0.0028 / CRLF 0.0007~0.0028초. IDX-UI tick 귀속 LF 0.0021~0.0033 / CRLF 0.0017~0.0035초. sealer 귀속 최장 CRLF 0.0173초. 50ms 이상 보유 0, IDX-UI 거부 0.
- 정적: 후보 시험 `ruff check`·`ruff format --check` PASS(`--no-cache`, 트리의 pyproject). mypy 범위는 `src/recoryn`이라 해당 없다.
- 작업 트리(lf·crlf)와 basetemp는 지웠다. 저장소 `git status --short`는 시작 때와 같다(기존 미추적 4개).

## 8. 미실행·한계

- 원격 CI, Python 3.11, coverage 추적 상태, Windows runner 디스크, 다른 세션의 무거운 부하 아래에서 tick 보유 재현
- IDX-SCALE의 빈틈 G 보완은 코드를 읽고 추론했다(변이는 root 지시대로 HB4·IDX-UI 행에만)
- K3의 HB4 MU7형(park를 root 안에 둠)은 이번 변경과 무관해 돌리지 않았다
