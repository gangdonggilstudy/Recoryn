**REVIEW_READY — FIX-R22: pB recheck-r11의 S3 3건(U2P-R-19·20·21)을 고쳤다. 제품 코드는 바꾸지 않았고 시험 2파일과 safety 문서만 바꿨다. 자기 최종 승인 아님. U2P-R-12는 R20·R21 gate CI 3.11 결과까지 HOLD다.**

# FIX-R22 보고서 — G04-F3-HOLD-U2(decision-r22 `421990f4…`)

- **작성:** rcy-claude-pa(w5:pA)
- **근거:** pB recheck-r11 `4822b05f…`(HOLD, S2 1 / S3 3)
- **하위 에이전트·Workflow:** 0(이 단위)
- **Git 쓰기:** 0
- **interpreter:** 프로젝트 `.venv` 3.13.1
- **순서:** GS-P01c 비작성자 검토 R1(`build/gs-p01c/review-pa-r1/report.md` `665c7eda…`)을 마친 뒤 착수했다.

## 1. 후보(spec `spec-exact25-r22.json` `e0fd033c…`, 25파일 = 코드 21 + 문서 4)

R21 gate `18f9ca0` 대비 바뀐 것은 시험 2파일이다. 나머지 19 코드는 18f9ca0과 byte가 같다(대조 21개 중 차이 2).

| 파일 | R21 LF | R22 LF | 내용 |
|---|---|---|---|
| `tests/unit/test_library_db_lanes.py` | `a89cf56c…` | `37ebf8f4…` | R20-P9·P10 행(U2P-R-20) |
| `tests/integration/test_append_durability_crash.py` | `b8792d15…` | `8ce3e44a…` | 아래 3가지(U2P-R-21) |

G17 시험의 변경:
- writer별 oracle을 `crash_expectations()`로 분리했다. C 78행은 같은 helper를 쓰고 기대도 같다.
- T1 단언에 고유 메시지 `T1_REFUSAL`을 붙였다.
- 상시 음성 대조 2행(`test_t1_refuses_a_recorded_writer_without_its_files[journal|pcm]`)을 넣었다.

**diff:** `diffs/`. **제품 src는 R20·R21과 byte가 같다.** 그래서 decision-r22에 따라 R22 정확 tree는 자체 gate를 받는다.

**문서**
- `safety.md` `3cc0d600…`: §8 정정(U2P-R-19)과 머리말의 R22 판 표시
- `case-space.md` `5ee8fb4b…`: §10을 코드보다 먼저 썼다.
  - P9 첫 호출의 목록 수(2 → 1)는 실행 전 코드 읽기로 고쳤다. 경위는 해당 행에 적었다.

## 2. 발견별 처치

### U2P-R-20 — (P) 조건 2개에 행 추가

| 행 | 자극 | 결과(손 기대) | 고정하는 조건(R20 `library.py`) |
|---|---|---|---|
| `G04-HU2-R20-P9` | 기억을 만드는 fresh 관측에서 `_read_journal`이 OSError를 1회 낸다. 그 관측은 journal None으로 수락된다 | 첫 호출: HISTORY_UNAVAILABLE(prefetch 1, 본문 1, 목록 1). 두 번째 호출: 재사용 없이 전체 검증(1/1/2) 뒤 PASS | 3262 `memo.journal is None` |
| `G04-HU2-R20-P10` | 재사용 판단 안의 `_journal_stamp()`가 OSError를 1회 낸다(호출 frame이 `_verified_health_index`일 때만) | 전체 검증(1/1/2) 뒤 PASS. 분류되지 않은 OSError가 나가지 않는다 | 3271~3275 try → None |

pB의 span(`recheck-r11-evidence/prepare.py:67-73`)을 그대로 써서 검증했다:
- **M-P9:** KILLED(P9만, 두 번째 호출이 계속 거부됨)
- **M-P10:** KILLED(P10만, `OSError`가 그대로 나감)

### U2P-R-21 — T1 단언의 상시 음성 대조

- 기록(records)이 1건 이상이고 두 파일이 모두 있는 writer를 stage 10 이미지(C와 같은 cache)에서 고른다. 그 writer의 `blocks.jsonl`이나 `audio.pcm`을 지우면 `crash_expectations`가 `AssertionError(match=T1_REFUSAL)`을 낸다.
- **M-T1(T1 단언 삭제):** 두 음성 행이 "DID NOT RAISE"로 FAIL한다.
  - 이것은 정규 행이다(경쟁이 날 필요가 없다).
  - 메시지로 구별하므로, 다른 단언의 AssertionError가 대신 막을 수 없다.

### U2P-R-19 — safety §8 서술(문서만)

- **§8.1 조건 목록.**
  - `memo.journal is not None` 조건을 더했다. 일시 OSError가 journal None 관측을 수락하게 되는 경로(1047~1049행)를 근거로 적었다.
  - stamp 오류 처리(3271~3275행 try)의 근거를 적었다.
- **§8.2 게시 경로 근거.** 게시 지점마다 막는 조건을 코드 행으로 바로잡았다.

| 게시 지점 | 막는 조건 |
|---|---|
| 740·742행 | 새 객체 → 동일성 |
| 1104·1106행 | 새 객체 → 동일성 |
| 5227행 | 5213행 세대 증가 → 세대 조건(index는 5247행에서 제자리 수정) |
| 5656·5658행 | None → 동일성 |

  - 없는 `_set_index`를 지웠다.
  - MR20-P4(epoch 조건)는 네 지점 모두에서 함께 바뀌므로 동치로 남긴다.
- **'범위 밖'.** "최종 journal 디렉터리 (dev, ino, mtime)이 같게 남는 모든 외부 변화"로 넓혀 적었다(본문 제자리 수정, 항목 추가·삭제 뒤 `os.utime` 복원, 디렉터리 교체 후 복원). BASE 관리 health와 같은 범위이고, 근거를 `_index_current`에서 GS11-A(`tests/integration/test_deletion_history_authority.py` 208·273·307행)로 바꿨다.

## 3. 작성자 게이트(`tools/run_nodes.py`: ddbb909 archive + 25 overlay, 1회, retry 0)

| 실행 | 결과 |
|---|---|
| R20 행 10 + G17 모듈 122(`rows-lf`) | **132/132** |
| G17 모듈 CRLF(`g17-crlf`) | **122/122** |
| mod-A(lanes 포함 8 모듈) LF / CRLF | **654/654** / **654/654** |
| 정적(`static`) | ruff check 0, format 0(243), mypy 0(101 files) |
| 변이(`mutants/results-r22.json` `75900af2…`) | CONTROL 132/132. M-P9·M-P10·M-T1 **KILLED** 3/3, 의도한 행에서만 |

- **다시 돌리지 않은 것:** mod-B~E. 제품 src가 R20·R21과 byte가 같고 바뀐 시험 2파일은 mod-A와 G17에만 들어 있으므로, R20의 A~E LF·CRLF 2,768 결과가 그대로 해당한다고 본다.
- **변이 실행 분류:** 4회, 각 약 52 s, 단일 프로세스라 가벼운 확인이다.
- **L34:** 최저 RAM 11.6 GB, 커밋 8.1 GB. 동시 시험은 1개였다. TEMP는 정리했다.

## 4. 남는 것

- **U2P-R-12(S2) HOLD.** R20 gate `101b1ea`, R21 gate `18f9ca0`의 3.11 원격 CI 결과를 기다린다(root).
- **T2(G17-C-STAGE14).** U2 공개 뒤 별도 단위다(decision-r21).
- **3.11 실측 없음.**
- **쓰기 범위.** `fix-r22/` 아래와 C: TEMP뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
