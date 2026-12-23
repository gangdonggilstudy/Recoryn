# FIX-R23 작성자 독립 분석(root 진단을 읽기 전, rcy-claude-pa)

- 기준: U2 R22 후보(`fix-r22/candidate`, gate 9135500)와 main(8a11ecf). 시험 실행 0. 근거는 코드와 CI 기록 읽기다.
- root 독립 진단(`build/g04-f3-hold-u2-ci-r22/analysis-root/`)은 이 문서를 쓴 시점에 보고서가 없었다. 읽은 뒤의 대조는 response.md에 둔다.

## 1. 실패 1(GS06-W-020, core 3.13, 9135500)의 인과

기록: `build/ci-observations/core313-9135500.log:741-842, 1019-1022, 1121`

1. sealer thread의 `register_chunk`가 `deadline = now + original_timeout_ms/1000`(5.0 s, `_library_db.py:812`)을 정하고 `_sql_bound_scope("register", deadline)`에 들어간다(R22 `library.py:2740-2746`).
2. 등록 transaction의 `COMMIT`은 `_SQLAccess.commit` → `_sql_call`에서 `_without_root()` 안에서 실행된다. root를 놓고 문장을 실행한 뒤 `finally`에서 root를 다시 잡는다(`library.py:5787-5810, 5822`).
3. 재획득은 `_acquire_sql_root`다. kind가 register이면 남은 기한만큼만 기다리고, 기한이 지나면 `_defer_sql_bound()` → `_PermitExpired`를 낸다(`library.py:5757-5767`). 기록의 `state.failed=True`, `deadline=876.02`가 이 경로다.
4. 이 예외는 `operation()`이 **끝난 뒤** `finally`에서 났다(`primary is None` → 그대로 raise). 그래서 **COMMIT은 이미 성공했다**[코드 추론: 등록 행과 manifest pending은 DB에 있다].
5. `_sql_call`의 `except _sql._LaneError`가 이것을 known failure로 보고 `ValidationError(DELETION_HISTORY_UNAVAILABLE)`로 바꾼다(`library.py:5823-5831`).
   - `_sql_reservation`은 deadline이 있는 등록 요청이면 `_PermitExpired`를 다시 올려 adapter의 BUSY 매핑에 맡긴다(`library.py:5884-5887`). `_sql_call`에는 같은 예외 처리가 없다.
6. seal loop는 등록의 모든 예외를 writer 실패로 처리한다(`recording.py:818-829`). 녹음은 `STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED`로 끝난다(`recording.py:960`).

## 2. 결함

| ID | 내용 | 근거 | 성격 |
|---|---|---|---|
| R23-A | 성공한 COMMIT 뒤의 root 재획득이 기한 때문에 실패하고, 그 실패가 등록 실패로 보고된다(실패 ACK) | 위 3~6. U2-D06 "commit 중 clock 만료를 강제 성공/취소로 바꾸지 않음·실패 ACK0", U2-D07 | 제품, U2 계약 위반 |
| R23-B | `_sql_call`이 private `_PermitExpired`를 HISTORY_UNAVAILABLE로 바꾼다. register adapter의 permit-only BUSY 매핑(U2-D06)을 우회하고, 다른 채널로 private 실패를 보낸다 | `library.py:5823-5831` 대 `5884-5887` | 제품, U2 계약 위반 |
| R23-C | 등록의 in-process 대기(lane permit D, gate, root 획득·재획득, writer 관측, write_fence spin, sealed read)가 등록 기한 하나(5 s)에 묶여 있다. main은 root 대기에 기한이 없고, 기한은 native SQLite BUSY 재시도(와 sealed read 자체 1 s)에만 있다 | main `register_chunk`(`with self._mutex:` 무기한, BUSY만 `deadline` 재시도), R22 `_library_db.py:312-314`, `library.py:1301-1306, 5757-5767, 5846-5856`, `_coordination.py:107-120, 270-272` | 설계(U2-D06 채택안)와 root 새 불변식의 충돌 |

- R23-C가 있는 한, 느린 디스크에서 다른 holder가 root·lane을 오래 쥐면 녹음이 **시간만으로** 실패할 수 있다. root의 새 불변식("녹음 경로는 시간 만료로 실패하지 않는다")과 맞지 않는다.
- R23-A·B만 고치면 이번 기록의 실패 모양(HISTORY_UNAVAILABLE)은 BUSY로 바뀐다. 그래도 seal loop가 실패로 처리하므로 녹음은 계속 시간 때문에 멈출 수 있다. **R23-C까지 닫아야 불변식이 선다.**

## 3. 실패 2(G17-C-076, core 3.11, 18f9ca0)

기록: `build/ci-observations/core311-18f9ca0.log:735-822, 952-955`

- **사실:**
  - actor(stage 13, tracks 2)가 30 s 안에 ready.json을 쓰지 못했다.
  - actor.log는 비었다. 예외 traceback이 없으므로 actor가 그 시점에 아직 돌고 있었거나 멈춰 있었다[추론].
  - job 전체는 5,204 s(1:26:44)였다. R19 gate 3.11은 2,990 s였다.
- **연쇄:** C-077·078은 같은 key의 `checkpoint_image`가 `artifact.mkdir()`(exist_ok 없음)을 다시 해서 FileExistsError가 났다(`test_append_durability_crash.py:186`). 시험 장치의 연쇄 결함으로, 원 실패를 가린다.
- **판단에 필요한 것(미확인):**
  - stage 13 actor의 ready 시간 분포가 main과 U2에서 어떤지
  - actor 안에서 등록이 permit 대기에 막혔는지(R23-C와 같은 뿌리인지), 아니면 runner 전체가 느렸을 뿐인지
- root 진단의 probe B(actor main/r22 반복)가 이것을 잰다. 그 결과로 판단한다.

## 4. 수정 방향(작성자 안, response.md에서 확정)

1. **R23-A·B:** 문장 실행 뒤의 root 재획득은 기한으로 실패하지 않는다(register는 막는 획득). `_sql_call`은 `_PermitExpired`를 HISTORY_UNAVAILABLE로 바꾸지 않는다(방어).
2. **R23-C:** 녹음 등록의 in-process 대기는 main처럼 무기한이다(D·gate·root·writer 관측·write_fence). 시간 예산은 native SQLite BUSY에만 둔다(main과 같은 5 s 재시도).
   - 그 5 s의 시작 시점은 판정 대상이다. main은 등록 진입이고, 안은 첫 native BUSY다.
   - 교착이 없다는 근거는 U2-D03 rank, U2-D04 capture 우선 arbiter, 그리고 "삭제 게시 phase에서 H/K/D/C를 모두 놓은 뒤 S 획득"이다. 이것을 행으로 고정한다.
3. **G17 연쇄:** checkpoint 실패를 cache해서 같은 key의 다음 행이 원 실패를 다시 보고하게 한다(시험만). 30 s 한도는 root의 "한도 늘리기 대신 원인" 원칙에 따라 probe B 결과를 보고 판단한다.
