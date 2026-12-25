# DEF-HISTORY-CLOCK-STEP 검토 기록

- 단위: 관리 작업의 삭제 이력 영수증 갱신이 작은 시계 조정 뒤에도 되도록 고친 제품 견고성 결함(S3, 기록 손실 0). 작성 rcy-claude-pa, 원인 분석 rcy-claude-p8, 공개 root rcy-claude04.
- 결함: 마지막 영수증 뒤 wall clock이 허용폭(3.13 약 2 ms, 3.11 약 31 ms)을 넘게 조정되면 `_refresh_finalization_history`가 시계 비일관 영수증을 갱신하지 않고 지나가, 관리 확정·복구가 health 회복 DEFERRED(`DELETION_HISTORY_UNAVAILABLE`)로 끝났다. `c661d6b7` CI 3.11의 G04-F3-PERF-finalize-900 실패(판정 decision-ci-flake-r14)를 p8이 +3 ms 계단 모형으로 결정적으로 재현했다.
- 고침: 두 경과값이 음수가 아니고 |Δmono − Δwall| ≤ 1 s(`MANAGEMENT_CLOCK_SKEW_RENEW_NS`)이면 관리 갱신 지점에서 1회 갱신한다. 그보다 큰 skew와 역행은 지금처럼 닫힌 실패라 봉인 행 G04-F3-AUTH-09·10의 기대는 그대로다(GS11a 문장과 DEF-FINALIZE-RECEIPT 계약은 사례 문서 추록으로 개정, 판정 r1). 갱신이 READY가 아니면 지금처럼 DEFERRED다. 이력 거부가 `HEALTH_UNREADABLE`로 가려지던 이름도 맞췄고, G04-F3-PERF 행의 실패 메시지에 관리 결과를 싣는다.
- 시험: 새 모듈 17행(100 ms 계단, 0.9 s 갱신·1.5 s 닫힘·역행 경계, 분해능 축 3.11 15.625 ms / 3.13 1 ms, 10 ms 계단 행). HEAVY(작성자): 변이 6/6 KILLED, 여러 모듈 회귀 8파일 750 passed LF·CRLF. 검토자 실행: 새 모듈 17 passed(기본·거친 분해능·3.11 양자화 모형), F3-AUTH 14 passed.
- 봉인 순서 이탈: 추록 r1 봉인이 코드와 실행 5건보다 늦었다. root가 판정 r2로 명시 수용했다(손 oracle은 판정 문장에서, BASE 열은 검토자가 독립 도출). 추록 r2는 변경 전에 봉인됐다.
- 부모: `64af9192`. `93ea258b`와 부모 사이 commit(64af9192)은 이 여섯 경로를 바꾸지 않는다.
- 미검증: 실제 Python 3.11 실행(분해능은 모형으로만), Windows 실장비의 시간 동기화 크기·빈도. 이 정확 tree의 전체 suite는 이 commit의 CI가 처음 돌린다.
- 근거:
  - `build/orchestrator-resource/decision-ci-flake-r14.json` `72fe4ee0b52a9c01`
  - `build/orchestrator-resource/decision-ci-flake-r14-addendum.json` `3f1d18c598df2f0b`
  - `build/def-g15-r1-fu-f4/triage-r14/report.md` `e6aa8e19ead85d46`
  - `build/def-history-clock-step/decisions-r1.json` `47dc28a7faf12dd7`
  - `build/def-history-clock-step/decisions-r2.json` `ea0ec3f3fb368b04`
  - `build/def-history-clock-step/r3/report.md` `4e6801964b33ac90`
  - `build/def-history-clock-step/r3/heavy-hv1.md` `3f5991e9e7a1f9cb`
  - `build/def-history-clock-step/r3/sha256.txt` `b998e10ad1be7c18`
  - `build/ci-evidence/c661d6b7-311.log` `fb59dc73b4d9faf7`
  - 공개 `src/recoryn/storage/library.py` `6e39c8b3a505e77e`
  - 공개 `tests/integration/test_history_clock_step.py` `ef3bcc34ad958010`
  - 공개 `tests/integration/test_unfinished_recovery.py` `a4b641e94ef25b20`
  - 공개 `docs/testing/history-clock-step-cases.md` `c75c8ae575f7fb2b`
  - 공개 `docs/testing/gs11-deletion-history-scale-cases.md` `536c86542e345c3e`
  - 공개 `docs/testing/g04-unfinished-session-cases.md` `543fc7103ba2076a`

## 비작성자 코드 검토 r1(root 하위 검토자, CHANGES_REQUESTED S1 2·S3 2, root가 저장한 사본) 원문

CHANGES_REQUESTED — OPEN S0 0 / S1 2 / S2 0 / S3 2

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·ID·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`(cand-f3auth `03ec6dfb`, base-f3auth `bf103961`, cand-new-coarse `359b7d94`, var-cand-coarse `76480808`, var-base-coarse `0cc301ce`, cand-new `295f7b51`, base-new `b46d5b32`, mut-M1~M4, cand/base-g04f), `tools/`, `overlap/`다.

# DEF-HISTORY-CLOCK-STEP 비작성자 코드 검토 r1(D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 report `2409a330`(sha256.txt 17항목 일치), 기준 `93ea258b`(library.py `235b1286`), 판정 r14 addendum `3f1d18c5`, p8 분석 `f095aec6`.
- **봉인:** 문서 hash = 봉인 sha `498f5cee`, mtime 순서 문서 → 봉인 → 코드. 이탈(성공 결과에 `finalized` 키 없음 → `state`·`chunk_count`로 봄)은 보고서에만 있음(S3-2).
- **P-A 논리:** 진리표상 바뀐 칸은 (renew F, 비일관)·(renew T, 비일관) → 갱신. capture scope·영수증 없음·needs_fresh·clock 예외는 여전히 None. 갱신이 READY 아니면 `ValidationError` → DEFERRED 그대로. 비용 상한: 갱신 지점 셋(`:4019`, `:5145`, `:4577`), 지점마다 ≤ 1회, 실패하면 receipt None 또는 needs_fresh라 반복 없음.
- **이름 맞춤·T-A:** 소비처는 status만 분기, code는 표시·전달만 — 영향 없음. T-A는 메시지·`.get` 정규화 뒤 AST 같음, 기대 불변. G04-F3-PERF-finalize-900 후보 42.6 s / 기준 41.4 s 통과.
- **행·변이:** 후보 LF 11 passed, 기준 5 failed(봉인 BASE 집합과 같음). M1~M4 KILLED.
- **겹침:** a-2a·TPOST와 library.py hunk 겹침 0, 세 후보 3-way merge 충돌 0.

| ID | 심각도 | 요지 |
|---|---|---|
| S1-1 | **S1** | P-A가 봉인 계약을 뒤집는다: GS11a "clock 역행/불일치 … 는 자동 회복하지 않는다"(`gs11-deletion-history-scale-cases.md`), DEF-FINALIZE-RECEIPT 계약 r2 `:56`·`g04-unfinished-session-cases.md:1593`. 이를 지키는 봉인 행 G04-F3-AUTH-09(mono 101 s / UTC 99 s)·10(mono 101 s / UTC 131 s)이 후보에서 `DID NOT RAISE ValidationError`로 실패(F3-AUTH 14행: 후보 2 failed / 기준 14 passed). HCS-01c(UTC −3 ms)와 AUTH-09는 크기만 다른 같은 칸인데 기대가 정반대. root 판정 필요: (a) 계약 대체, (b) P-A를 작은 불일치(예: ≤ 1 s)로 축소, (c) 철회 |
| S1-2 | **S1** | 새 행 HCS-01a·01b·01c·03이 CI core 3.11에서 결정적으로 실패한다: 3.11.15의 `time`·`monotonic` 분해능이 0.015625 s라 허용폭이 31.25 ms 이상이고 ±3 ms 계단은 그 안. 분해능 모형에서 후보 4 failed. 계단 100 ms 변형은 두 분해능 모두 후보 11 passed / 기준 5 failed. 봉인에 분해능 축이 없고 p8의 "문턱 약 2 ms"도 3.13 값(3.11은 약 31 ms) |
| S3-1 | S3 | "coordinator's due()" 표현이 부정확: 규칙은 `DeletionHistoryIndex.due()`와 같으나 호출처 0, 실제 `HistoryAuditCoordinator`는 영수증과 무관하게 monotonic 5 s 간격 |
| S3-2 | S3 | 봉인 대비 이탈(`finalized` 대신 `state`·`chunk_count`, S1 판정 결과, 분해능 축)을 추록으로 |

- 미검증: `test_unfinished_recovery` 모듈 전체, 작성자 HEAVY 회귀, CRLF, 실제 3.11 실행(분해능 모형만).

## 비작성자 재확인 r2(같은 검토자, ACCEPTABLE S3 1, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 1

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 `runs/`(cand-new `eac43dfd`, base-new `41a13b8f`, cand-f3auth `ba634a35`, coarse·q311 네 개, mut-M1·M5·M6), `tools/run_tree.py` `71c93a33`, `overlap/`다.

# DEF-HISTORY-CLOCK-STEP r2 재확인(r1 검토자, D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 `r2/` report `5a3e93ce`(sha256.txt 일치), 판정 r1 (b), 기준 `93ea258b`. 후보 library.py `6e39c8b3`(+16/−3), 새 시험 `20cfe58a`, T-A `a4b641e9`(r1과 같음), 문서 셋.
- **S1-1 해결:** 새 상수 `MANAGEMENT_CLOCK_SKEW_RENEW_NS = 1_000_000_000`. 비일관 영수증은 두 경과 ≥ 0이고 skew ≤ 1 s일 때만 갱신, 그 밖은 기준처럼 닫힌 실패. AUTH-09(wall < 0)·AUTH-10(skew 30 s) 막힘. F3-AUTH 14 passed(내 LF 실행), 작성자 `test_unfinished_recovery.py` 전체 LF·CRLF 63/63(junit). 계약 개정은 추록 §6.1(판정 문장과 같음) + gs11 GS11a 뒤·g04:1593 뒤 가리키는 줄. 계약 r2 `:56` 파일은 그대로(추록이 개정 수단). 다른 봉인 문장(gs11:63·979, g09 행 14) 의미 불변.
- **S1-2 해결:** 계단 100 ms, 경계 07a(0.9 s 갱신)·07b(1.5 s 닫힘)·07c(역행 닫힘), 분해능 행 06a~c, +1 ms 대조 유지. 새 모듈 후보 17 passed / 기준 8 failed(추록 BASE 열과 같음), 거친 분해능(15.625 ms)·3.11식 양자화 모형에서도 같음. 변이 M1(7행)·M5(07b·AUTH-10)·M6(07c) KILLED.
- **r1 S3-1·S3-2 해결**(추록 §6.5). a-2a·TPOST와 3-way 충돌 0.

| ID | 심각도 | 요지 |
|---|---|---|
| S3-1(새) | S3 | 추록 봉인(15:27:56Z)이 코드(00:18~00:20 KST)와 base-lf·gate 실행(00:21~00:26)보다 늦다. 보고서 §0은 "코드보다 늦다"만 밝힘. 완화: 손 oracle은 판정 문장에서 나왔고, 검토자가 제품 규칙에서 BASE 열을 따로 끌어내 실제와 같음을 확인. root의 명시 수용 기록과 §0에 "봉인 전 실행 5건" 문장 필요 |

- 정보: HCS-06c의 실제 3.11 여유는 최소 0.125 ms(GetTickCount64 ms 내림 지터 ≤ 0.875 ms) — 06a·06c 계단을 약 10 ms로 넓히면 대비 유지(06a는 31 ms 안, 06c는 2 ms 밖). `mono < 0` 검사를 지우는 변이를 잡는 행 없음(운영상 동치). 아직: 작성자 HEAVY(여러 모듈 회귀·변이 6), 실제 3.11 실행.

## 비작성자 재확인 r3(같은 검토자, ACCEPTABLE S3 0, root가 저장한 사본) 원문

ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0

> root 저장 메모: 하위 검토자가 하네스 거부 정책으로 쓰지 않은 보고를 root가 반환 본문에서 저장했다. 판정·수치는 반환 본문 그대로이고 서술은 요지만 옮겼다. 증거는 같은 폴더의 runs/ 세 쌍(기본 2ae63e55, 거친 분해능 fdc6caa3, 3.11 양자화 322dc9cb)이다.

# DEF-HISTORY-CLOCK-STEP r3 재확인(D06, 작성 rcy-claude-pa, 최종 승인 아님)

- 대상 r3/report.md 4e680196(sha256.txt 일치), 판정 r2(현재 ea0ec3f3; 작성자 인용 055cfcc2는 root가 conformance_r2 줄을 덧붙이기 전 hash), 기준 93ea258b.
- 계단 폭: HCS-06a·06c 3 ms → 10 ms. 06a는 거친 허용폭 31.25 ms 안 약 20 ms 여유, 06c는 고운 허용폭 2 ms 밖 약 7 ms 여유(r2의 0.125 ms에서 커짐), 둘 다 1 s 안.
- 봉인 순서: 추록 r2 봉인 15:40:13Z가 시험 수정(00:40:22 KST)·실행보다 먼저. r3 문서 = r2 문서 4f5d2d22 + 추록 r2 f0fc8c0f(c75c8ae5).
- 보고서 §0과 추록 §7.2에 "추록 봉인 전 실행 5건" 표.
- r2 대비 변경: 시험 두 값·주석 세 줄, 문서 추록뿐(library.py 6e39c8b3, T-A a4b641e9, gs11·g04 문서, 변이 6개 같음). 64af9192는 관련 7파일을 건드리지 않음.
- 재실행(93ea258b + r3 LF, 트리 안 import): 기본·거친 분해능·3.11 양자화 모두 17 passed. 작성자 기준 실행은 8 failed(06a 통과, 06c 실패)로 추록 BASE 열과 같음.

## 설계 정합 확인 r2(r14 분석 작성자 rcy-claude-p8, CONFORMS) 원문

CONFORMS — DEF-HISTORY-CLOCK-STEP r2(pA, `r2/report.md` `5a3e93ce9e4912d5`)가 판정 `decisions-r1.json`(S1-1 (b) 1 s 축소, S1-2 100 ms·경계·분해능 축, S3 둘)과 r14 분석 의도(평상시 시간 동기화 조정 뒤 관리가 미뤄지지 않게, 큰 점프는 지금처럼 닫힌 실패)에 맞다(rcy-claude-p8, root 배정 r354). 판독만 했다(FU-F4 HEAVY 묶음 중이라 실행 0, pA의 junit만 읽음). 자기 최종 승인 아님

## 0. 입력

| 항목 | 값 |
|---|---|
| 판정 | `build/def-history-clock-step/decisions-r1.json`(`47dc28a7`): S1-1 (b), S1-2, S3-1·S3-2, gate, note_p8 |
| 구현 | `r2/base-to-candidate.diff`(6파일 +488/−5), `r2/candidate/src/recoryn/storage/library.py` `6e39c8b3`, 시험 `20cfe58a`, 추록 `case-space-addendum-r1.md` `9d511e2b`(봉인 `addendum-r1-seal.txt`) |
| 분석 | `build/def-g15-r1-fu-f4/triage-r14/report.md`(§4 P-A·T-A, §8 정정: 3.11 허용폭 약 31 ms, P-A가 GS11a·AUTH-09·10과 부딪힘) |
| 앞 정합 | `conformance-p8/report.md`(r1, CONFORMS 뒤 보류) |

## 1. S1-1 (b) 대 제품(`library.py`)

| 판정 문장 | 구현 | 판정 |
|---|---|---|
| 새 이름 상수, 평상시 시간 동기화 범위 1 s | `MANAGEMENT_CLOCK_SKEW_RENEW_NS = 1_000_000_000`(`:164-167`, 주석에 판정과 GS11a 개정) | 맞음 |
| 시계 일관 영수증은 지금 그대로 | `if now.within(receipt.started, elapsed + 1): if not renew: return None` → 젊으면 건너뛰고 늙었으면 갱신(BASE와 같음) | 맞음 |
| 비일관 영수증은 두 경과값이 음수가 아니고 \|Δmono − Δwall\| ≤ 1 s일 때만 그 자리에서 갱신 | `else:` 갈래에서 `mono < 0 or wall < 0 or abs(mono - wall) > MANAGEMENT_CLOCK_SKEW_RENEW_NS`면 return None(지금의 닫힌 실패), 아니면 갱신으로 감 | 맞음 |
| 갱신이 READY가 아니면 지금처럼 DEFERRED | 갱신 뒤 줄은 바뀌지 않음 | 맞음 |
| 수명·불확실성(P-B)·`can_publish`·capture scope·`needs_fresh`는 범위 밖 | 바뀌지 않음 | 맞음 |

- **갈래 확인:**
  - `within()`의 수명 인자가 `elapsed + 1`이고, `elapsed = max(Δmono + span, Δwall)`이다. 그래서 일관 갈래는 수명 만료로 거짓이 되지 않는다.
  - else 갈래는 두 시계 불일치(불확실성 초과)나 역행일 때만 탄다. 판정의 "clock-inconsistent"와 같은 집합이다.
- **이름 맞춤(r1과 같음):** `ValidationError("DELETION_HISTORY_UNAVAILABLE")`가 제 이름으로 나간다(`:4216-4220`).
- **AUTH-09·10:** pA gate `runs/tur-lf`·`tur-crlf` junit에서 `test_f3_finalization_refresh_requires_current_coherent_expiry[G04-F3-AUTH-09]`·`[AUTH-10]`이 봉인 oracle 그대로 통과한다(모듈 63/63, 실패·오류 0). 판정의 "AUTH-09(2 s)·AUTH-10(30 s) 봉인 oracle 불변"과 맞다.

## 2. S1-2·S3 대 시험·추록

| 판정 | 구현(추록 §6.2~§6.5, 시험 17행) | 판정 |
|---|---|---|
| 계단은 분해능 기반이나 고정 100 ms(1 s 안, 3.11 허용폭 약 31 ms 밖) | HCS-01a·01b·03·06b가 +100 ms | 맞음 |
| 경계 행(예: 0.9 s 갱신, 1.5 s 갱신 안 함) | HCS-07a(+0.9 s → FINALIZED, 갱신 1), 07b(+1.5 s → DEFERRED, 갱신 0, 청크 불변) | 맞음 |
| (판정의 "regression") | HCS-07c(Δmono 0.2 s, Δwall −0.1 s → DEFERRED, 갱신 0), 01c(Δwall 뒤로 갔지만 경과는 양수, skew 0.1 s → 갱신) | 맞음. 역행과 "벽시계가 뒤로 가되 경과는 양수"를 갈랐다 |
| 분해능 축(3.11 15.625 ms, 3.13 1 ms) | HCS-06a(3.11 모형, +3 ms → 허용폭 안, 갱신 0), 06b(3.11, +100 ms → 갱신 1), 06c(3.13 모형, +3 ms → 갱신 1). 시연 `coarse-cand`·`coarse-base`(로그 `precision_ns=15625000`) | 맞음. r14 §8 정정과 같은 사실을 행으로 고정 |
| +1 ms 대조 유지 | HCS-02·02b(갱신 0) | 맞음 |
| S3-1 `due()` 표현 | §6.5: 규칙은 `DeletionHistoryIndex.due()`와 같지만 그 호출처는 0이고, coordinator는 5 s 주기라고 고침 | 맞음(r14 분석의 "coordinator `due()`" 표현도 같은 정정 대상) |
| S3-2 이탈 기록 | §6.5: `state`·`chunk_count`로 성공 판정, 청크 bytes 비교 범위, 이 판정의 축소 규칙, 분해능 축 | 맞음 |
| 변이 | M1(BASE로 되돌림), M2(늘 갱신), M3(늙은 일관 미갱신), M4(이름 되돌림), **M5(skew 상한 없음 = r1 P-A, HCS-07b·AUTH-10)**, **M6(역행 허용, HCS-07c)** | 맞음. M5가 r1의 넓은 P-A 자체를 죽이는 변이라 판정 S1-1의 경계가 지켜진다. 실행은 HEAVY 슬롯 대기 |
| gate(새 모듈만이 아니라 `test_unfinished_recovery.py` 전체와 F3-AUTH, LF·CRLF) | `tur-lf`·`tur-crlf` 63/63 | 맞음 |

## 3. r14 분석 의도와의 정합

- **의도:** 평상시 시간 동기화 조정(ms~수십 ms) 뒤 첫 관리가 스스로 다시 확인하고 진행한다. 큰 점프는 지금처럼 닫힌다.
- r2는 그 범위를 1 s로 이름 붙여 좁혔다. CI 3.11에서 r14 메커니즘이 성립하는 범위(31 ms 넘고 1 s 아래)가 이제 갱신으로 처리된다.
- 1 s 넘는 skew와 역행은 AUTH-09·10 봉인대로 DEFERRED다(fail-safe, 원본 손실 0).
- T-A(`test_unfinished_recovery.py` G04-F3-PERF 메시지)는 r1과 같은 bytes(`a4b641e9`)다. 그래서 다음 재발 때 code가 남는다.

## 4. 관찰(심각도 없음)

- **O-1 봉인 순서:** 추록을 코드보다 늦게 봉인했다(`library.py` 00:18:49 → 추록 봉인 00:27:56 KST, r2 보고 §0에 공개). 내용은 판정 문장을 옮긴 것이고 봉인 뒤 변경은 0이다. 규칙 이탈의 처리는 root 판단이다.
- **O-2 DEF-FINALIZE-RECEIPT 계약 r2 `:56`:** 다른 build 산출이라 고치지 않았고, 추록 §6.1이 대체 문장이다. 같은 한 줄을 그 파일에도 둘지는 root가 재배정할 일이다.
- **O-3(r1 정합 O-1 그대로):** 영수증이 아예 없을 때(게시 때 창 밖 → `receipt is None`) 관리 갱신 지점은 여전히 None이다. 범위 밖 후속 후보다.

## 5. 운영

- **쓰기:** `build/def-history-clock-step/conformance-p8-r2/report.md` 하나
- **0인 것:** 실행, 하위 에이전트, Git 쓰기, 자동 메모리, 네트워크
- 읽기 전용 git은 `--no-optional-locks`로 했다.
