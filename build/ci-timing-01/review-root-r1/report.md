ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 5

> root 저장 메모: 하위 에이전트의 .md 쓰기를 하네스가 막아, root가 반환 본문을 저장했다.
> - 대조한 증거: `run.sh` 1074ac54…, `mutants.py` 2e6d6960…, `runs/module-lf.xml` 12a2ca13…, `runs/mut-R1.xml` c1c7c286…
> - 판정, 표, 발견, 권고는 반환 보고 그대로다. root 판정은 `build/ci-timing-01/decisions-r2.json`이다.

# CI-TIMING-01 비작성자 검토 r1(root 대리)

- **검토자:** rcy-claude04 root가 배정한 비작성자 Claude 하위 에이전트다. 작성자는 rcy-claude-p8이다. 이 검토는 자기 승인이 아니다.
- **기준:** main `8e4e533` + 후보 시험 `64db5e5f…`(LF).
- **입력.** 작성자 보고 `743d1c3f…`, analysis `2e838ff7…`, diff `71250baa…`, 사례 문서 `e56c09fb…`의 sha256이 일치한다.
  - 문서 후보는 HEAD 문서 118,709 bytes를 그대로 두고 §18만 덧붙였다.
  - seal·등록 경로는 e76cf56과 8e4e533에서 같다.

## 1. G15 회귀 검출력

- **구조 논증.** 귀속 = 벽시계 − S다. S는 root를 쥔 thread의 `library._connection`·cursor 호출 구간 합이다. 따라서 lock 안의 비SQLite 일이 X초 늘면 귀속도 정확히 X초 는다.

| G15 회귀 | 후보에서 잡는 곳 | HEAD 대비 |
|---|---|---|
| `_verified`를 lock 안으로 | 새 구조 판정 `sealer_locked_verify` + 귀속 시간 | 같거나 강화 |
| `chunks.sync`를 lock 안으로 | 새 구조 판정 `sealer_locked_sync`(HEAD는 시간으로 못 잡음) | 강화(R1) |
| 준비 전체를 lock 안으로(MU7/V1) | 구조 판정 11/11 | 강화(HEAD는 seal0·0.2를 놓침) |
| decode, 기타 Python·파일 I/O·sleep | 귀속 시간 | 같음 |
| seal·등록을 소비자로, journal 읽기 | 기존 구조 판정 | 같음 |
| busy 대기를 root 안으로 | `test_append_fencing.py` 구조 판정 | 같음 |
| lock 안 무거운 SQL | REG·IDX 구조 판정 + IDX-SCALE 벽시계 판정 | 같음 |

- **변이 실행.** 사본은 `git archive 8e4e533` + 후보이고, 변이마다 원본으로 복원했으며 hash가 일치했다.

| ID | 주입 | 결과 |
|---|---|---|
| R1 | `_prepare`의 `sync(stream)`을 root 안으로 | 11/11 FAIL(구조 판정). 시간은 2.2~51.4ms라 HEAD 벽시계 판정은 놓친다 |
| R2 | `register_chunk` 트랜잭션 안에 0.6초 CPU 일 | 11/11 FAIL. 귀속 0.6008~0.6185초. 양성 대조 행도 귀속 0.6011로 FAIL |
| R3(속임 probe) | 같은 일을 `executemany` 지연 parameter 안에서 실행 | 3/3 PASS(SURVIVED, 예상대로). 귀속 0.0007~0.0009, CPU 열 0.59~0.61 |

## 2. SQLite 계측 속임

- **기전.** SQLite 호출 안에서 도는 Python(UDF·callback·adapter·Python row_factory·지연 iterator)은 S에 포함된다. 그래서 R3이 살아남았다.
- **제품 감사(8e4e533 src).** 위 경로는 0건이다. Library 연결의 `row_factory`는 C 구현 `sqlite3.Row`다. 유일한 authorizer는 다른 연결(JobStore)에 있다.
- **판단:** S3(CIT01R-05).

## 3. 독립 실행

| 실행 | 결과 |
|---|---|
| 수집 | HEAD 102, 후보 103. 차이는 `G15-LATQ-seal0-commit700ms` 하나다 |
| 모듈 LF | 103 passed, 292초 |
| 모듈 CRLF | 103 passed, 277초 |
| 정적 | ruff PASS |

- 정상 10행: 벽시계 2.5~33.3ms, 귀속 2.4~33.2ms.
- 양성 대조: LF는 벽시계 0.7025 / SQLite 0.7011 / 귀속 0.0014, CRLF는 0.7021 / 0.7013 / 0.0007. 세 단언이 모두 성립한다.
- 관찰(발견 아님): SQLite ≥ 0.7 단언의 여유가 1.1~2.5ms로 작다.

## 4. 분모

- LAT는 11, 선언 ID는 102(이전 101)이고, 중복 0이다.
- 수집 103은 parametrized 100 + 비parametrized 3이다.

## 5. 제품 위험과 심각도

- **d2c4f07.** 2트랙, 보유 3.6145초, 거부 378이다. 산술 보존은 성립한다. 다만 `assert_conserved` 앞에서 멈췄다.
- **사용자 고지는 있다.** 손실이 조용하지 않다.
  - `recording.py:615-641`이 `QUEUE_DROP` gap과 누계를 기록한다.
  - `ui/main.py:1555-1558`이 녹음 중 경고를 띄운다(`test_pending_deletion_ui.py:610`).
  - `status.py:74-83`이 상태를 표시한다.
- **귀속 정정.** 큐는 `max_blocks` 256으로, 1트랙 2.56초·2트랙 1.28초 분량이다.
  - dbff6b4(1트랙, 0.5177초, 거부 105)와 7a849e2(1트랙, 0.8243초, 거부 164)는 단일 보유가 큐 길이보다 짧다. 그래서 거부는 소비자 처리량에서 왔을 가능성이 크다. 소비자의 블록당 fsync 2회는 G-P17a 이후 root 밖에 있다.
  - d2c4f07은 두 설명 모두와 맞는다.
  - analysis §1의 "writer는 mutex 안에서 fsync" 전제는 G-P17a 이후 틀렸다.
- **DEF-G15-SLOWDISK 권고: S2.** 근거는 네 가지다.
  - 손실이 고지된다.
  - 손실이 정지 구간에 한정된다.
  - 느린 디스크에서만 재현된다.
  - G04-F3-HOLD(S2)·G-P17과 등급을 맞춘다.
  - 실장비에서 반복되면 S1로 올린다. 소유는 G-P17이 1순위다.

## 6. 발견(모두 S3)

| ID | 위치 | 문제 | 권고 |
|---|---|---|---|
| CIT01R-01 | 시험 416~418 주석, §18 머리, analysis §1 | 성분을 측정하지 않았는데 commit을 원인으로 단정한다. 7a849e2(0.8243초)가 빠졌다 | "0.52/0.82/3.61 s; the commit is the most likely cause, not yet measured by component". §18과 analysis에 7a849e2를 더한다 |
| CIT01R-02 | `long_holds()` 338~354(HB4·IDX-UI 호출처) | wrapper가 LAT에만 있다. 그래서 HB4·IDX-UI에서 SQLite 열이 늘 0.0으로 찍힌다 | 계측이 없으면 `null`로 찍는다. 또는 `meter()`에서 wrapper를 설치한다(호환성 확인 필요) |
| CIT01R-03 | report §1.4, analysis §1·§4·§7, §18.3, 주석 406~410 | 제품 위험의 귀속이 입증되지 않았다 | "느린 디스크 → QUEUE_DROP(소비자 PER_BLOCK fsync 처리량 + 가능하면 sealer의 root 안 commit)"으로 고친다. writer의 root acquire 대기를 기록한다 |
| CIT01R-04 | `__exit__` 269~289, probe 428~483 | (a) 구조 판정 배선 대조가 없다(선례에는 outside-call 양성 대조가 있다). (b) 과다 차감을 막는 상설 음성 대조가 없다. (c) `__exit__`에 try/finally가 없어, 기록 중 예외가 나면 root가 풀리지 않는다 | (a) lock 밖 sealer의 sync·verify 수 ≥ seal 수를 단언한다. (b) 선택. (c) release를 finally로 옮긴다 |
| CIT01R-05 | §18.3, `SQLiteCallMeter` | SQLite 호출 안 Python이 S에 포함된다(R3). 제품에는 0건이다 | §18.3에 한계와 감사 결과를 적는다. 선택으로 보유별 CPU < 0.5초 보조 판정을 둔다 |

발견으로 올리지 않은 것:
- 양성 대조 여유 1.1ms
- 짧은 보유에서 CPU 값이 벽시계보다 큼(측정 해상도 때문)
- D-2: HB4·IDX-UI의 벽시계 판정도 같은 흔들림을 다시 낼 수 있다. root가 정할 일이다.

## 7. D-1~D-3에 대한 의견

- **D-1:** (B) 귀속 보유에 동의한다. 검출력 손실이 없다.
- **D-2:** CIT01R-02를 먼저 정리하기를 권고한다.
- **D-3:** S2이고, 소유는 G-P17이 1순위다.

## 8. 미검증

- 원격 CI에서 실패가 사라지는지. N2(rename·생성)나 N3(선점)이 원인이면 다시 실패할 수 있다.
- 세 CI 실패의 실제 성분, 소비자의 root 대기 시간
- HEAD에 R1을 적용한 대조(추론만 했다)
- coverage 추적, 전체 suite, 정확 tree QA

## 9. 증거

`build/ci-timing-01/review-root-r1/`에 다음이 있다.
- run.sh, mutants.py
- runs/ 아래 module-lf·crlf, mut-R1·R2·R3, collect, ids

사본과 TEMP는 삭제했다. 저장소·git 쓰기는 0이다.
