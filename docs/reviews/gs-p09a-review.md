# GS-P09a 요약 신선도·기계 전사 포인터·게시자 분류 읽기 모델 검토

지금까지 요약 화면은 요약의 원 전사가 active 전사와 다른지(`stale`)만 보였고, 요약 설정이 지금 요청과 다른지나 확인할 수 없는지는 보이지 않았다. 이 단위는 GS-P09의 a 묶음으로 읽기 모델과 화면만 바꾼다. `content/store.py`는 요약 신선도를 전사 축 먼저, 그다음 설정 key 축으로 판정해 `list_revisions`의 요약 행과 `summary()`에 `freshness`·`freshness_reason`(CURRENT, OUTDATED·TRANSCRIPT, OUTDATED·SETTINGS, UNVERIFIED·KEY_MISSING)을 붙인다. `stale`은 그대로다. 또 계산 포인터 `content_pointers`(active 전사·요약, `transcription` Job이 최종 결과로 게시한 마지막 완결 corrected 전사인 기계 latest, 그보다 뒤인 기계 latest 부분)와 `content_events` 순서의 `event_log`(게시마다 Job 종류·`user`·`user_or_direct`·`direct`·`unknown` 분류와 job·attempt ID)를 낸다. Job 출처는 새 `jobs.content_origins`가 `attempts`·`job_checkpoints`의 결과 연결에서 끌어낸다. ContentStore가 빌린 R 연결의 같은 읽기 트랜잭션 안에서 SELECT만 하고, JobStore 잠금·root·D lane을 잡지 않는다. jobs 표가 없으면 기계 값은 없고 분류는 `unknown`이며, `job_checkpoints` 표가 없으면 부분 연결이 0이다. dangling 연결과 모르는 kind는 그 revision만 `unknown`이고, 그 밖의 SQLite 오류는 닫힌 `JOB_ORIGIN_UNAVAILABLE`이다. `ui/content.py`는 요약 영역에 이유별 신선도 안내를 쓰고, 렌더 캐시 key에 신선도를 넣어 바뀔 때 다시 그린다. active와 다른 기계 latest가 있으면 새 칸 '자동 전사 결과 안내'를 보이고, jobs 읽기 실패는 slot 안에서 그 안내만 비운다. 설정 key가 없는 기존 요약에는 "요약 설정 기록이 없어 지금 설정과 같은지 확인할 수 없습니다." 안내가 붙는다. revision 본문, DDL, `ui/ai_bridge.py`, `app/ai.py`는 바뀌지 않는다. 네트워크·subprocess·파일 쓰기를 더하지 않으므로 외부 전송은 없고, 녹음 경로는 바뀌지 않는다.

이 문서는 비작성자 구현 검토 하나를 바이트 그대로 싣는다(원문 LF). 오케스트레이터는 본문을 고치지 않았다.

- 계약: rcy-claude-pb가 GS-P09 계약 r1~r4를 썼다. root가 띄운 하위 검토자가 r1~r4를 재확인했다(r1 CHANGES_REQUESTED, r2·r3 RECHECK_FAIL, r4 RECHECK_PASS S3 3). 판정 r1이 단위를 a(신선도·포인터·event_log·UI, 본문 변경 0)와 b(본문 필드·상속·내보내기 투영·job_progress)로 나눴고, 판정 r4가 계약 r4를 구조 기준으로 받았다.
- 경우의 수 봉인: rcy-claude-pb가 코드보다 먼저 `build/gs-p09a/case-space.md`를 봉인했다(2026-12-23T17:42:12Z, 후보 0파일). 판정 r4의 R4-01~03은 봉인에서 닫았고(GS-P09b 몫은 봉인 §8에 이월 확정), 구현 중 결정은 추록 A-1~A-19(`seal-addenda.md`)에 있다.
- 구현 작성자는 rcy-claude-pb다(root 배정 r144).
- 구현 검토 R1: rcy-claude-pa(U2 작성자, GS-P09a 작성자 아님)가 검토했다(root 배정 r175). ACCEPTABLE, S3 1건(GSP09A-PA-01: 새 기계 결과 안내 칸이 낭독되지 않는 계약 공백)이다. U2 연결 읽기·잠금 순서 유지, 녹음 경로 영향 0, 외부 전송 0을 확인했고, 새 2모듈을 자기 실행기로 BASE 52 failed / 4 passed, 후보 LF·CRLF 56/56, 표본 변이 MU-2·MJ-4 KILLED로 재현했다.
- 판정 r9: 구현을 받았다. GSP09A-PA-01은 (a)안(새 미선택 기계 결과를 (세션, 기계 latest revision)마다 한 번 polite로 낭독, 행 1)으로 GS-P09a 공개 뒤 후속 GS-P09a-FU(pB)가 한다. GS-P09a는 바꾸지 않고 공개한다. 검토 관찰 O-1~O-5는 집계하지 않은 관찰이다.
- A-7: 판정 r5로 GS-P09a 행 E-06·J0-05의 fixture는 뒤에 GS-P09b 안에서 옛 편집 행의 raw INSERT로 바뀌고, `tests/unit/test_gsp09a_read_model.py`는 GS-P09b 파일 집합에 들어간다(봉인 E-06의 뜻은 그대로). 이 commit은 그 파일을 지금 bytes(`ca3d3d22…`)로 싣고, 검토도 이 bytes를 봤다.
- 검토자는 작성자가 아니다. 모두 Claude이므로 D06 예외다.
- 작성자 실행(BASE = U2 R25 gate `813f35b` + `6df4ce0`의 `ui/content.py`): 새 56행은 BASE 52 FAIL / 4 PASS(X-01·X-02·U-04·U-05, 봉인 예상과 같음)에서 후보 LF ×3·CRLF ×2 56/56으로 바뀐다. 변이 16은 모두 봉인 기대 행에서 KILLED이고, ruff·mypy(102파일)는 통과다. 관련 모듈은 LF 5모듈 1,611 passed / 6 failed, CRLF 가벼운 실행 9파일 1,749 passed / 6 failed다. 6건은 BASE에서도 실패한다(OBS-AIB-01 5건은 U2 gate와 그 시험 주입의 어긋남이고 U2 공개 commit이 그 주입을 `Library._writer_names`로 옮겼다. G12C-N-GUARD-T 1건은 BASE 구성 문제다).
- HEAVY 판정 r1: 55파일 CRLF는 15,179개 가운데 실패 2, error 0이다. G12C-N-GUARD-T는 BASE 구성 문제이고, G04-HU2-D08은 간헐 실패로 같은 node를 후보 CRLF tree에서 5번 다시 돌려 모두 통과했다. 둘 다 GS-P09a 귀속이 아니다. LF 묶음(55파일, `tests/ui` 전체)은 판정 r1·r9대로 정확 tree gate의 CI 전체 suite(3.11·3.13)가 대신한다. `tests/ui` 전체 CRLF는 돌리지 않았다.
- 검토 원문 §1.6의 "55파일 CRLF는 미실행(pB HEAVY)이다"는 검토자가 적은 해시 그대로인 `heavy-local-r160.md`의 앞 절(r160 가벼운 실행 기록)에 남은 "55파일 CRLF: 미실행이다" 줄과 같다. 그러나 같은 파일 뒤에 이미 있던 55파일 결과 절(15,179개 가운데 실패 2, error 0)과는 맞지 않는다. 검토자는 그 결과를 재현하지 않았다(원문 §4).
- 바꾸는 3파일의 부모 blob은 작성자 BASE와 같다(`813f35b`: `content/store.py` `9765b83e12`, `jobs/__init__.py` `68a037698d`; `6df4ce0`: `ui/content.py` `92c9770e71`). 새 3파일은 부모에 없다. 공개 commit 위의 재실행은 하지 않았고, 이 commit의 CI가 정확 tree를 다시 돌린다.
- 미검증: 실제 GUI 표시, 화면 낭독기, Windows 실장비.

- 구현 검토 R1(rcy-claude-pa, ACCEPTABLE S3 1): `build/gs-p09a/impl/review-pa-r1/report.md` SHA256 `7e4cea8e63dc904f6f60e64a1c2ff409c8ad9f65a5baf78fe34f4ecff7d1a224`.
- 작성자 증거와 판정: `build/gs-p09a/impl/report.md` `5abd86c6049ae8969a53e68f5deea7217cc0829c3e583338f315ef763b3f0a55`, `build/gs-p09a/impl/seal-addenda.md` `4c948f29bb81febe2edf29b03ac590b81ca315de3ce90eba0988e55edcce9e30`, `build/gs-p09a/impl/heavy-request.md` `04a2fd5927f6db6cbbbe7e4256158a3a73ceaa64833ef4f50e36735adf1776c5`, `build/gs-p09a/impl/heavy-local-r160.md` `fe2df106951e68241bb622118b095cd5287e13dc6fe4b43565117033e4882cbc`, `build/gs-p09a/heavy-decision-r1.json` `b8677262b74e790a36179712958d090b61740af7ab437051b3edc47c8da65e2a`, `build/gs-p09a/case-space.md` `80289d61142651b8d383bc0fca836f0f36396e8f2fa11ec93b330fa852889c23`, `build/gs-p09a/case-space-seal.txt` `2c386a49a4be170ef4a177c9bf79d8d60e11861f113c1e5cf2e9b38ab666c271`, `build/gs-p09-contract/r4/contract.md` `e56874095a12bd73258bc8a7ec3fff66e9b7e050189ca13e70ca43f368b8c394`, `build/gs-p09-contract/decisions-r1.json` `6169314e2eb4a7c63cdf93ebc909afd07df44c53d91e36ece86b23a9ac7ed014`, `build/gs-p09-contract/decisions-r4.json` `d6b46629b0d6fb9a8c0d9f78a8028da4bcd8d0b1bcc04e76825516513358918d`, `build/gs-p09-contract/decisions-r5.json` `f2aaf5a17004a653fa7262b29f6feddd01202891663e8ea3691f2980b9934cd7`, `build/gs-p09-contract/decisions-r9.json` `87b6b37f53c2a561e4ef0ea7b7528f9dffb4ef856105b28c7c4b5433a745c40b`.
- 공개 파일(이 commit, LF SHA256):
  - src/recoryn/content/store.py `c17883306c0aa0e3ad30c926cfb4d26173ac8d6979e47e94c5780d383b312479`
  - src/recoryn/jobs/__init__.py `dba22df3df3b9aebda1cac80d8e90eddaa68c3c829a572699de7530497a18346`
  - src/recoryn/ui/content.py `9311aae16c74ebc6edf865d0dd51d71cba33b2edfad65d3b038c15599ac08d13`
  - tests/unit/test_gsp09a_read_model.py `ca3d3d226f8713eb9f8597c9f3bb9c0197963931764280143db0826d03d424f3`
  - tests/ui/test_gsp09a_freshness_ui.py `0679c745352ce2d2e20927cc350f6f516602c2471b6567de47f612d3afeb731d`
  - docs/testing/gs-p09a-read-model-cases.md `2cf7b0ecead9170f68916391079a935e0405e79203850c5b4070e706dcce5d65`

## 구현 검토 R1(rcy-claude-pa, ACCEPTABLE S3 1) 원문

ACCEPTABLE — GS-P09a 구현 비작성자 검토 R1(rcy-claude-pa, U2 작성자), 작성자 rcy-claude-pb, root 배정 r175. OPEN S0 0 · S1 0 · S2 0 · S3 1. U2 연결 읽기와 잠금 순서는 지켜진다: 새 jobs 읽기는 ContentStore가 빌린 R 연결의 한 읽기 트랜잭션 안에서 SELECT만 하고, JobStore 잠금·root·D lane을 잡지 않는다. 녹음 경로 영향과 외부 전송은 0이다. 새 2모듈을 독립 실행기로 재현했다: 후보 LF·CRLF 56/56, BASE 52 failed / 4 passed(통과 행이 봉인과 같음), 표본 변이 2/2 KILLED. S3 1건은 새 기계 결과 안내 칸의 낭독 여부(계약 공백)로, root 판단을 요청한다. 검토자 판정이며 최종 승인 아님

# GS-P09a 구현 검토 R1(pA)

## 0. 대상과 근거

| 항목 | 내용 |
|---|---|
| 대상 | `build/gs-p09a/impl/`: `report.md` `5abd86c6049ae896`, `seal-addenda.md`(A-1~A-19), `candidate/` 6파일, `candidate.diff`, `runs/`, `mutants/`, `heavy-local-r160.md` `fe2df106951e6824` |
| 후보 sha256 앞 16(재현 overlay에서 확인) | `content/store.py` `c1788330`, `jobs/__init__.py` `dba22df3`, `ui/content.py` `9311aae1`, 시험 `ca3d3d22`·`0679c745`, 문서 `2cf7b0ec` |
| 근거 | 봉인 `build/gs-p09a/case-space.md` `80289d61`, 계약 `build/gs-p09-contract/r4/`, 판정 `decisions-r3~r6.json`(r5·r6의 A-7) |
| BASE | `813f35b`(U2 R25 gate) + `6df4ce0`의 `ui/content.py`(`be20ccb4`) |
| 방법 | candidate.diff와 U2 `813f35b` `content/store.py`·`jobs/__init__.py`·`ui/a11y.py`를 대조해 읽었다. 새 2모듈은 내 실행기(`tools/run.py`, pB 도구를 쓰지 않음)로 재현했다. 하위 에이전트·Workflow는 0이다 |

## 1. root가 지정한 항목

### 1.1 read model·freshness와 U2 연결 읽기·잠금 순서 — **지켜짐**

- **연결:** `content_pointers`·`event_log`·`list_revisions`·`summary()`의 새 읽기는 모두 기존 `with self._connection_read():` 안에서 `self._db`로 한다.
  - U2 `_connection_read`(`813f35b` `store.py:1149~1170`)는 `self._sql_owner.borrow("R")`와 `loan.transaction()`으로 블록 전체를 **한 읽기 트랜잭션**에 넣고, 그 연결을 `self._db`로 노출한다.
  - 그래서 내용 행 → `sqlite_master` → `attempts`/`job_checkpoints` join → 본문 읽기가 같은 snapshot이다. 동시 게시 사이에서 분류(`direct` 대 Job 연결)가 섞이지 않는다.
- **잠금:**
  - 블록 안에서 쥐는 것은 `ContentStore._mutex`다. 이것은 ContentStore 자신의 `threading.RLock()`이고(`813f35b` `store.py:283`) Library root가 아니다. 그래서 새 SQL은 root 보유를 늘리지 않는다.
  - `content_origins`는 넘겨받은 연결 위에서 SELECT만 하고 JobStore `_lock`을 잡지 않는다(A-9, 코드 확인). 순서 "R loan → content `_mutex`"는 기존 읽기와 같고, 새 잠금 간선은 0이다.
  - D lane·쓰기·DDL은 0이다.
- **오류 사상:**
  - `content_origins`는 `sqlite3.Error`만 닫힌 `ValidationError("JOB_ORIGIN_UNAVAILABLE")`로 바꾸고, 부분 결과를 내지 않는다.
  - lane 실패는 기존 `_connection_read`가 그대로 사상한다(`CONTENT_STORE_CLOSED`·`UNSUPPORTED_CONTENT_LIBRARY_SCHEMA`). 넘겨받은 연결은 `loan._raw()`라 lane 예외가 이 함수 안에서 생기지 않는다.
- **파라미터 상한:** `_ORIGIN_BATCH = 400`으로 `IN (...)`을 나눈다.
- **표 부재:** `sqlite_master`를 먼저 읽는다. `jobs`·`attempts`가 없으면 standalone이고, `job_checkpoints`가 없으면 부분 연결 0이다. 그 밖의 오류는 닫힌 오류다(A-8과 같음).

### 1.2 녹음 경로 무영향 — **맞음**

- 바뀐 3파일(`content/store.py`, `jobs/__init__.py`, `ui/content.py`)은 녹음·seal·등록 경로(`recording.py`, Library capture)에 없다.
- 새 읽기는 R lane 읽기 트랜잭션뿐이다. WAL에서 쓰기를 막지 않고 root·D를 잡지 않으므로, sealer 등록과 관리 쓰기를 기다리게 하지 않는다.

### 1.3 외부 전송 0 — **맞음**

- 추가 코드에 네트워크·subprocess·파일 쓰기가 없다.
- 읽기 모델 출력에 로컬 경로·DB 경로·비밀 형식이 없음을 PI-3 손 목록이 P-01·P-09·E-10·J0-06에서 대조한다(A-18).

### 1.4 oracle 독립성 — **적절**

- 기대값은 손 표다(시험 머리말).
- `summary_is_current`는 X-03에서 **검증 대상 관계**(CURRENT ⇔ `summary_is_current`)로만 쓰고, 이를 머리말에 밝혔다.
- J0는 `content_origins`의 결과를 손 tuple `(job_id, attempt_id, kind, link)`와 비교한다.
- E-13·U-07은 `recoryn.jobs._origin_rows`를 바꿔 실제 질의 하나에서 `sqlite3.DatabaseError`를 낸다.

### 1.5 BASE 52 FAIL 대비 행 — **재현됨**

| 실행(내 실행기, `-W error::ResourceWarning`) | 결과 | `runs/` |
|---|---|---|
| BASE(후보 src 제외, 후보 시험) | 52 failed / 4 passed. 통과 4행 = `test_x01`·`test_x02`·`test_u04`·`test_u05`(봉인 §4와 같음) | `rev-base` |
| 후보 LF | 56 passed | `rev-cand-lf` |
| 후보 CRLF | 56 passed | `rev-cand-crlf` |

### 1.6 변이 16과 CRLF 결과 — **보고와 일치(표본 재현)**

- **보고:** 16 KILLED, 모두 봉인 기대 행 포함(보고 §2 표). 재현은 표본 2개로 했다. 닫힌 오류 경로가 U2 경계와 가장 가깝기 때문이다.

  | 변이(pB span 그대로) | 결과 |
  |---|---|
  | MU-2(UI가 `JOB_ORIGIN_UNAVAILABLE`을 slot 안에서 잡지 않음) | 1 failed = U-07 |
  | MJ-4(jobs 읽기 실패를 `(False, {})`로 삼킴) | 1 failed = E-13 |

- **CRLF:** 새 2모듈은 위에서 재현했다(56). 관련 모듈 CRLF(`heavy-local-r160.md`)는 1,749 passed / 6 failed다. 6건은 BASE에서도 같이 실패한다.
  - OBS-AIB-01 5건은 U2P-R-28이다. FIX-R26이 시험 주입을 고쳤고 R26 gate에 들어갔다.
  - N-GUARD 1건은 BASE 구성 문제다.
  - 두 원인 모두 판독과 맞다. 55파일 CRLF는 미실행(pB HEAVY)이다.
- **사고(23:37~23:45 UTC 구동기 겹침):** 그 구간의 LF 출력은 무효 처리됐다. 보고의 가벼운 실행·CRLF 증거와는 시간이 겹치지 않는다(기록 확인).

### 1.7 UI 요약 안내와 새 칸의 접근성 — **명시 규칙은 지킴, 낭독은 공백(GS09A-PA-01)**

- **요약 신선도 안내:**
  - 기존 stale 안내와 같은 자리(요약 HTML 머리의 굵은 문단)와 같은 방식으로 나온다. 이유별 손 literal이고, `html.escape`를 거친다.
  - 렌더 캐시 key가 `(view_generation, revision_id, freshness, freshness_reason)`라 뜻이 같은 poll은 다시 그리지 않는다. 그래서 G12의 "바뀌지 않은 poll은 초점을 옮기지 않음" 규칙이 유지된다(U-06·MU-1).
- **새 칸 `machine_notice`:**
  - 접근 이름 "자동 전사 결과 안내"가 있고 `setWordWrap(True)`다.
  - 안내가 없으면 빈 문자열이다. 다른 상태 칸도 빈 문자열로 두므로 관례와 같다.
  - 읽기 실패는 slot 안에서 잡아 안내만 비운다(U-07). reset·읽기 불가에서 지운다.
- **낭독:** 아래 S3

## 2. 발견

### GSP09A-PA-01 (S3, 계약 공백) — 새 기계 결과 안내가 나타나도 낭독되지 않는다

- **사실:**
  - 패널의 낭독은 `a11y.Announcer`와 G12 §5.2 표(`ui/a11y.py` `ANNOUNCEMENTS`)로만 한다.
  - 그 표에는 "새 active 요약 도착"(`NEW_ACTIVE_SUMMARY`, polite)이 있다. 그러나 "선택되지 않은 새 자동 전사 결과"는 없다.
  - `machine_notice`는 poll 때 글만 바뀌고 낭독은 없다. 계약 r4와 봉인 U-03·U-07도 문구만 정하고 낭독은 정하지 않았다.
- **영향:** 화면 낭독기 사용자는 그 칸으로 이동하기 전에는 새 결과가 왔음을 알 수 없다. 데이터·동작 결함은 아니다.
- **요청(root 판단):** 둘 중 하나를 정한다.
  - (a) G12 표에 polite 항목을 더하고, (세션, 기계 latest revision)마다 한 번 낭독한다. `NEW_ACTIVE_SUMMARY`와 같은 방식이고, 행 하나를 더한다.
  - (b) 의도적으로 낭독하지 않음을 사례 문서에 적는다.
  - 공개를 막지는 않는다.

## 3. 관찰(집계하지 않음)

- **O-1 UI 스레드 읽기 비용:**
  - `content_pointers`는 transcription Job에 연결된 전사 본문을 **모두** 불러 완결·종류를 판정한다. `list_revisions`도 같은 load에서 본문을 읽는다.
  - 판 수가 많은 세션에서는 패널 load마다 본문 JSON 읽기가 두 번 돈다. 이 동안 content `_mutex`(R 트랜잭션)를 쥔다.
  - 끝에서부터 훑어 첫 완결 연결에서 멈추면 비용이 판 수와 무관해진다. 측정은 하지 않았다.
- **O-2:** `_show_machine_notice`는 `_UNREADABLE_ERRORS` 전체(이력 거부 code 포함)를 안내 비움으로 처리한다. 같은 load의 앞부분이 이미 그 거부를 처리하므로 맞다.
- **O-3:** KEY_MISSING 문구 "요약 설정 기록이 없어 …"는 요약 쪽 key가 있고 요청 key만 없는 경우에도 나온다. 봉인 U-02의 정의대로이지만 문구는 넓게 읽힌다.
- **O-4 HEAVY 조정:** pB의 `heavy-crlf.sh`는 기다리다가 커밋 6 GB가 되면 시작한다. 같은 조건으로 시작하는 다른 HEAVY(예: 제 R3 HEAVY)와 겹칠 수 있다. 저는 실행 전 그 구동기 프로세스가 없는지 확인한다.
- **O-5 A-7:** 판정 r5·r6으로 E-06·J0-05 fixture 변경과 시험 파일은 GS-P09b 파일 집합으로 넘어갔다. GS-P09a는 지금 bytes(`ca3d3d22`)로 공개된다. 이 검토도 그 bytes를 봤다.

## 4. 미검증

- 변이 16 중 14개(재현은 표본 2)
- 관련 55파일 CRLF와 `tests/ui` 전체(pB HEAVY·root CI)
- 실제 GUI·화면 낭독기·Windows 실장비
- U2 경계 문서 r6과의 문서 대조(코드 대조는 §1.1)

## 5. 운영

- 쓰기는 `build/gs-p09a/impl/review-pa-r1/`(이 보고, `tools/run.py`, `mutants/` 2개, `nodes.json`, `runs/`)뿐이다.
- 실행은 pytest 한 번에 하나, 실행 전 L34. RAM 11 GB 안팎, 커밋 6.0~6.7 GB였다.
- Git·자동 메모리 쓰기·하위 에이전트는 0이다. TEMP는 실행마다 지웠다.
