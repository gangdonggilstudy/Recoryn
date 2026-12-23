# FIX-R17 S3 초안 종합(하위 에이전트 B, pA 전사)

**전사 경위.** 하네스가 하위 에이전트의 보고 파일 작성을 막았다. 그래서 pA가 2026-12-23 최종 보고 원문의 요점을 옮겼다.
- 근거 원문은 `r11/notes.md`, `r13/notes.md`, `r14/notes.md`와 각 `runs/`다.
- pA는 네 patch를 직접 검토해 `fix-r17/candidate`에 적용했다. 통합 뒤 검증은 pA가 했다(`fix-r17/runs/mod*`).

## 출발점

- patch base는 `fix-r16/candidate` 19개 파일이다. 착수 시점 `fix-r17/candidate`와 같았다.
- 확인 tree는 `git archive 4d7b297` + 19개 + 초안 patch로 만들었다.

| patch | 파일 | sha256 |
|---|---|---|
| `r11/r11-product.patch` | library.py | `1beb7ec8…` |
| `r11/r11-tests.patch` | test_library_db_lanes.py | `f50a0835…` |
| `r13/r13-tests.patch` | test_management_commit_isolation.py | `bb5cbb1d…` |
| `r14/r14-tests.patch` | test_management_commit_isolation.py | `ba5392b8…` |

## U2P-R-11

**방안.**
- page proof(kind="page")의 journal 오류(`.tmp-` 이름 오류와 OSError)를 `journal_error`에 담는다.
- loan 안에서 version → history_error → journal_error 순서로 던진다.
- 비page는 바꾸지 않았다(literal 차이 없음).

**시험.** L21 부분 경로 `_r17_r11_combined_states`, 52행.
- J{none,tmp,touch,gone} × D{none,corrupt,uv2,corrupt_uv2} − R16 단일 4 = 12상태, × 4조회 = 48행
- race_tmp × {none,uv2} × {page,list} = 4행

**실행.**
- R16 제품: FAIL 10행. tmp_uv2, tmp_corrupt_uv2, gone_uv2, gone_corrupt_uv2, race_tmp_uv2 × {page, list}
- 초안 제품: 52/52 PASS(LF·CRLF)
- pB `test_review_r8.py`: 57/57
- 변이: M-R11a(gone 4행), M-R11b(race 2행) KILLED

## U2P-R-13

**방안.**
- `requested_end`를 기록한다. 시험 연장 구간 `[requested_end, inject_end]` 가운데 enqueue 뒤에 겹친 부분만, leading M이 주입 M1일 때 Δ에서 뺀다.
- 1.5 s 판정과 시간 상한은 그대로다. r은 raw Δ로 계산한다.

**실행.**

| 구성 | 결과 |
|---|---|
| R16 시험 + 관측 지연 2.0 s | FAIL(Δ 2.03) |
| 초안, 관측 지연 0/0.6/2.0/3.0 s(LF), 0/0.6/2.0 s(CRLF) | PASS(판정 Δ 0.46–0.64) |
| 제품 M COMMIT 뒤 +1.5 s | FAIL(PERFORMANCE_DELTA) |
| 제품 W COMMIT 뒤 +1.5 s | FAIL(FIFO) |

## U2P-R-14

**원인.** writer의 주기 health COMMIT 직후, try-only root 재획득이 실패하면 `_HealthDeferred`가 나고 fence가 게시된다(`_sql_section` except). 그 뒤 sealer `_mark_interrupted`는 거부되고 이 거부는 삼켜진다.

**방안.** 정당한 이중 결과로 보고 D08 안에서 두 순서를 강제한다.
- mark-first: INTERRUPTED/2, stamp 0
- fence-first: RECORDING/1, stamp > 0
- `_d08_order_facts`가 강제한 순서가 실제로 일어났음을 사실로 단언한다.

**실행.** CRLF 20/20. 45행이 각 순서마다 한 형태로만 나왔다.

## 결합 확인

- new89 LF·CRLF 89/89
- ruff, format, mypy 통과

## 남은 위험(B 원문)

- **R-11:** 변이는 2개만 돌렸다. race 행은 monkeypatch로 만든 것이다.
- **R-13:** PCM 경로 지연이 Δ에서 빠진다. 상한은 `until` 15 s다.
  - 관측이 약 4.5 s 넘게 늦으면 등록 기한 5 s에 걸릴 것으로 추정한다.
  - CRLF에서 F_required가 한계 5까지 나왔다. 기존 seal 시간 의존이다.
- **R-14:** sealer 충돌은 강제하지 않았다. `_global_fence_subtraces`는 mark-first에서만 돈다. D08이 약 5–8 s 늘었다.
- **운영:**
  - `rep-d08-crlf-a`(10회)가 180 s를 넘어 도구가 백그라운드로 옮겼다. 다른 pytest는 띄우지 않았다.
  - 처음 `git apply`가 CRLF를 썼고, 고친 뒤 LF를 단언했다(`NOTE-mixed-eol.txt`).
