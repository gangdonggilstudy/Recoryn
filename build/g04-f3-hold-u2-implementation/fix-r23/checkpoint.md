# FIX-R23 checkpoint (rcy-claude-pa, U2 구현 작성자)

- 배정: root r71. U2 gate CI 실패 대응. 먼저 경우의 수와 수정안(response.md, DRAFT), root 판정 뒤 구현.
- 실패 1: R22 gate 9135500 core 3.13, tests/integration/test_packet_split.py GS06-W-020. register_chunk commit 뒤 `_without_root` 재획득이 `_PermitExpired`(library.py:5767·5805·5822) → `_sql_call`이 DELETION_HISTORY_UNAVAILABLE(5831) → writer 오류 → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED. 기록 build/ci-observations/core313-9135500.log.
- 실패 2: R21 gate 18f9ca0 core 3.11, G17-C-076 actor가 30 s 안에 ready.json 미작성(actor.log 빔) → C-077·078 FileExistsError 연쇄. job 1:26:44(매우 느림). 기록 build/ci-observations/core311-18f9ca0.log.
- root 독립 진단: build/g04-f3-hold-u2-ci-r22/analysis-root/(진행 중) — 읽은 뒤 수정안.
- 불변식(root): 녹음 경로는 시간 만료로 실패하지 않는다.

## 갱신 1

- [x] 실패 1 traceback 정독: 등록 permit 기한 만료가 `_sql_call`의 `_LaneError` 처리로 HISTORY_UNAVAILABLE이 된다(등록 경로의 PermitExpired → SQLITE_BUSY 변환을 우회). commit 뒤 재획득 단계라 commit 완료 여부 확인 필요.

## 갱신 2

- [x] analysis-pa.md(작성자 독립 분석, root 진단 읽기 전): R23-A(COMMIT 뒤 실패 ACK), R23-B(`_sql_call` 채널), R23-C(in-process 대기 기한, U2-D06).
- [x] 사실: U2는 "root 보유 중 5 s 뒤 origin=permit BUSY"를 계약으로 시험에 고정했다(management_commit_isolation :302-312·:963, lanes :3598-3640). F1이면 재기대 대상이다.
- [x] response.md DRAFT(F1 권장, F0·F2 비교, 판정 요청 6), case-space.md DRAFT(26행, 변이 11).
- [ ] root 진단 보고서(아직 없음) 대조 → response §6 채움

## 갱신 3 (root r73: 진단·판정 반영)

- [x] root 진단 report.md ce577aae…, 판정 decision-r23 774266e1… 정독. probe 데이터(A: V4 U2 FAIL·main PASS, A2 chunk 1·INTERRUPTED, B actor 중앙값 r22 0.73/main 0.51 s) 확인.
- [x] response.md DRAFT r2: F1(분류, P2 adoption 포함)·F2(COMMIT 반환 뒤 상한 60 s + 진단 고리 + lock-order 감사), 회귀 6행·변이 5, (B) 하네스 4항목과 근거, 잔여 위험(COMMIT 전 만료는 계약대로 BUSY), root 확인 요청 4.
- [x] case-space.md DRAFT r2(U23 6행, MF 5, B probe 3). r1의 R23-C 가족은 판정 범위 밖이라 뺐다.
- [ ] root 확인 → 봉인 → lock-order-audit.md → 구현

## 갱신 4 (root r75 구현 승인, decision-r24 803a0e56…)

- [x] candidate = fix-r22/candidate 복사(21 코드). 문서는 넣지 않음(§6-3).
- [x] lock-order-audit.md(구현 전): 반례 0. D/H/K/C·loan·gate 입구 guard(`_outside`/try-only/`_sql_outside`)와 sealer 보유 자원 대조.
- [x] case-space.md r3 봉인(코드 0인 상태). 해시는 아래 줄.
8fef510901a1f1d145d9815e919f207c7f90f2be9b0b580687c42b3f52471956

## 갱신 5 (구현·가벼운 게이트 완료, HEAVY 요청)

- [x] 제품: library.py F1(`_sql_call` register PermitExpired 재발생), F2(`_acquire_publication_root`, 60 s/0.5 s, `_publication_clock`, `_PublicationStalled`), 진단 고리 32·warning.
- [x] 시험: lanes U23-V4a·S1·L1, append_fencing U23-V4b·R1·R2, G17 하네스(B).
- [x] BASE(R22 제품): U23 6/6 의미 FAIL. 정정 1건: L1이 R22에 없는 상수 때문에 AttributeError → `raising=False`로 의미 FAIL(ValidationError)로 드러냄. 봉인본의 L1 R22 예상("정상 반환")은 틀렸다(JUMP 아래 R22는 HISTORY_UNAVAILABLE). 손 기대는 그대로다.
- [x] U23 LF 3·CRLF 1, G17 LF·CRLF 122, B probe 2, 정적 통과.
- [x] 변이 5 span 생성(make_r23_mutants.py).
- [x] heavy-request.md. HEAVY 자리는 pB 뒤(root r75).
- [ ] HEAVY 승인 → 변이·모듈 A~E LF·CRLF → report.md
