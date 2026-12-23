# CHECKPOINT — FIX-R18(root, pB recheck-r9 `d7f03b69…` CHANGES_REQUESTED) / rcy-claude-pa(w5:pA), 작성자

**갱신 1(착수).**

- **대상:** 새 S3 3건(R-12는 CI 대기로 OPEN 유지)
  - U2P-R-15: `_plain_read`가 `EXPLAIN`을 순수 읽기로 본다. 그래서 `EXPLAIN PRAGMA x=v`로 바뀐 연결 상태가 idle pool에 남는다.
  - U2P-R-16: lane-audit의 `connection.close > 0` 단언이 finally 뒤로 갔다. 시험 자신의 probe close로 항상 참이 되어 공허하다.
  - U2P-R-17: safety.md §2의 handle 결속 서술이 부정확하다(사후 확인은 경로를 본다).
- **기반:**
  - FIX-R17 후보 19파일을 `fix-r18/candidate`로 복사했다(`base-r17-hashes.txt`).
  - 23개 spec 파일은 4d7b297과 ddbb909 사이에 바뀌지 않았다(`git diff --name-only`는 resource-policy 3파일뿐).
  - 그래서 spec base는 main ddbb909로 한다.
- **도구:** fix-r17/tools를 복사했다.
- **G-P12c:** `build/g-p12c/impl/checkpoint.md` 갱신 2·3에서 일시 중지 중이다.

**갱신 2: 구현과 행 실행.**

- **case-space §7:** 코드보다 먼저 썼다(`ff730f40…`, R-15 분류 손 표, R-16 단계별 양성, R-17 문서, 변이 3).
- **제품:** `_library_db.py`의 `_PLAIN_READ_HEADS`에서 `EXPLAIN`을 뺐고 주석을 달았다.
- **시험:**
  - RP-C05 확장: EXPLAIN loan·view 2종, 양성 대조, 분류 손 표 15행
  - lane-audit 수정
    - 운영 단계: store read close가 1 이상이어야 한다.
    - idle reader가 형성되어야 한다.
    - probe close는 정확히 1이다.
    - store close 단계: close 수가 idle 수 이상이고, idle 연결이 모두 닫혀야 한다.
- **실행:** `runs/rows-lf-2`에서 2/2 PASS. 감사 증거는 `operational_r_closes 1`, `idle_readers_before_close 1`이다.
- **변이:** `mutants/MR15·MR16a·MR16b.json`(`tools/make_r18_mutants.py`). 실행은 HEAVY 요청 대상이라 아직 하지 않았다.

**갱신 3: 게이트 완료, REVIEW_READY.**

- **변이:** CONTROL PASS, MR15·MR16a·MR16b 모두 KILLED(`mutants/results-r18.json` `17425e9d…`). 3 × 3 node, 약 21 s라 가벼운 확인으로 분류했다. 이 분류는 보고서에 밝혔다.
- **정적 3종:** 통과
- **관련 모듈:** mod-A 638, mod-D 383. LF·CRLF 모두 PASS다.
- **바뀐 행 CRLF:** 3/3
- **문서:**
  - `safety.md`(`f998b63f…`): §2 R-17 정정, §5b EXPLAIN
  - `case-space.md`(`b45d9fcc…`)
- **spec:** `spec-exact23-r18.json` `6d958ba3…`(base ddbb909, R17 대비 3파일)
- **report.md:** 첫 줄 REVIEW_READY
- **diff:** `diffs/`
- **다음:** G-P12c를 재개한다.
