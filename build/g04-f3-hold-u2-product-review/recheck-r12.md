**ACCEPTABLE(조건부) — OPEN: S0 0 / S1 0 / S2 0 / S3 0.**
- **U2P-R-19·20·21:** 모두 CLOSED. R22 gate tree에서 LF·CRLF 132/132이고, 변이 M-P9·M-P10·M-T1은 의도한 행에서만 KILLED다.
- **U2P-R-12:** root가 통지한 R20 gate CI 결과(3.11·3.13·optional 모두 success)를 근거로 **조건부 CLOSED**다. **조건:** R22 gate `9135500`의 원격 CI 3.11이 실패하거나 시간 한도로 취소되면 HOLD로 되돌린다.
- **새 발견:** 0건

# G04-F3-HOLD-U2 비작성자 재확인 r12(rcy-claude-pb)

- **배정:** root r66
- **작성자:** pA(FIX-R22). 검토자는 작성자가 아니다(같은 Claude, D06 예외).
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 고정 입력

| 항목 | 값 |
|---|---|
| 대상 보고 | `build/g04-f3-hold-u2-implementation/fix-r22/report.md` `6ee51542…` |
| 판정 기준 | `build/g04-f3-hold-u2-scope/decision-r22.json` `421990f4…` |
| R22 gate | `9135500514371eeb…`(parent ddbb909, 25파일). R21 gate `18f9ca0` 대비 시험 2파일만 다르다(`git diff --stat`: `test_append_durability_crash.py` +36/−8, `test_library_db_lanes.py` +52) |
| 제품 src | R20 gate `101b1ea`과 R22 gate 사이 차이 0(`git diff --stat 101b1ea 9135500 -- src` 빈 출력) |
| 문서(tree 밖) | `fix-r22/safety.md` `3cc0d600…`, `fix-r22/case-space.md` `5ee8fb4b…`(§10), spec `e0fd033c…` |
| 직전 재확인 | `recheck-r11.md` `4822b05f…` |

## 판정 요약

| ID | 심각도 | 상태 | 요지 |
|---|---|---|---|
| U2P-R-12 | S2 | **조건부 CLOSED** | §4 |
| U2P-R-19 | S3 | **CLOSED** | safety §8의 조건 목록·게시 지점 근거·'범위 밖'이 R22 tree 원문과 맞다(§1) |
| U2P-R-20 | S3 | **CLOSED** | R20-P9·P10 행이 r11 제안대로 들어왔다. 내 r11 변이 span으로 M-P9·M-P10이 각각 P9·P10에서만 KILLED다(§2) |
| U2P-R-21 | S3 | **CLOSED** | 상시 음성 행 2개가 T1 단언을 메시지로 고정한다. T1 단언을 지운 변이는 정규 행 2개에서 FAIL하고, 약화 변이 2개도 KILLED다(§3) |

## 1. U2P-R-19 — safety.md §8(문서)

R22 tree(`git show 9135500:src/recoryn/storage/library.py`, R20과 같음)와 줄 단위로 대조했다.

| safety 인용 | 원문 | 결과 |
|---|---|---|
| §8.1 `memo.journal is not None`(3262) | 3262 `or memo.journal is None` | 맞음 |
| 근거 1047~1049 | `except (ValueError, OSError):` → `journal, names, content_failure = None, frozenset(), False` | 맞음 |
| stamp 오류 처리 3271~3275 | `try: if memo.stamp != self._journal_stamp(): return None` / `except (ValueError, OSError): return None` | 맞음 |
| 게시 ① 740·742 | 740 `_published_observation = …`, 742 `_intent_journal = generations` | 맞음 |
| 게시 ② 1104·1106 | 1104 `_published_observation = observed.epoch`, 1106 `_intent_journal = observed.journal` | 맞음 |
| 게시 ③ 5227, 세대 5213, 제자리 수정 5247 | 5213 `_history_version += 1`, 5227 게시, 5247 `_intent_journal[session_id] = generation` | 맞음 |
| 게시 ④ 5656·5658 | 5656 `_intent_journal = None`, 5658 게시 | 맞음 |
| `_set_index` 삭제 | R22 `library.py`에 0회. BASE(ddbb909) 937행 정의 | 맞음 |
| '범위 밖' GS11-A 208·273·307 | 208 `test_full_audit_detection_and_the_explicit_unnotified_window`, 273 `os.utime(...)` 복원, 307 window 기대식 | 맞음 |

- r11 §3.3의 세 제안(조건 목록, 근거 세 곳, '범위 밖'의 넓이와 GS11-A 근거)이 모두 반영됐다.
- MR20-P4 동치 서술(epoch 조건이 네 지점 모두에서 함께 바뀜)도 원문과 맞다.

## 2. U2P-R-20 — R20-P9·P10 행

- **P9.**
  - 첫 fresh 관측의 `_read_journal`을 OSError로 1회 실패시킨다. 첫 호출은 `DELETION_HISTORY_UNAVAILABLE`(prefetch 1, 본문 1, 목록 1)이다.
  - 두 번째 호출은 재사용 없이 전체 검증(1/1/2)을 한 뒤 PASS다. r11 §3.4 제안과 같다.
  - 첫 호출의 목록 수 1은 case-space §10에 정정 경위가 있다.
- **P10.**
  - 재사용 판단 안의 `_journal_stamp()`만 OSError로 1회 실패시킨다. 호출 frame 이름 `_verified_health_index`로 범위를 좁힌다.
  - 결과는 전체 검증(1/1/2) 뒤 PASS다.
  - 행이 `hits == [1]`을 단언하므로, 호출 위치가 바뀌면 헛통과하지 않고 실패한다.
- **내 변이**(r11 `recheck-r11-evidence/prepare.py`의 span 그대로, R22 tree + 변이, R20 행 10개):

| 변이 | 결과 | FAIL 행과 이유 |
|---|---|---|
| M-P9(`or memo.journal is None` 제거) | 1 failed / 9 passed | P9만: 두 번째 호출이 `('StateConflict', ('DELETION_HISTORY_UNAVAILABLE',))` ≠ `('PASS', ())` |
| M-P10(stamp stat의 try 제거) | 1 failed / 9 passed | P10만: `('OSError', ('transient stamp stat',))` ≠ `('PASS', ())`. 분류되지 않은 OSError가 밖으로 나간다 |

## 3. U2P-R-21 — T1 상시 음성 대조

**변경(diff 18f9ca0 → 9135500).**
- C 행의 writer별 oracle을 `crash_expectations()`로 옮겼다. 가운데 본문은 diff 문맥에서 바뀌지 않았고, `return expected, optional`만 더해졌다.
- T1 단언에 `T1_REFUSAL` 메시지를 붙였다.
- 새 행 `test_t1_refuses_a_recorded_writer_without_its_files[journal|pcm]`을 더했다.
  - stage 10·2 track 이미지에서 기록이 있고 두 파일이 모두 있는 첫 writer의 파일 하나를 지운다.
  - `pytest.raises(AssertionError, match=T1_REFUSAL)`로 helper를 직접 부른다.

**내 변이**(R22 tree + 변이):

| 변이 | 정규 음성 행 2개 | 의미 |
|---|---|---|
| M-T1(T1 단언 삭제) | **2/2 FAIL** "DID NOT RAISE" | U2P-R-21이 요구한 검출. 경쟁 없이 정규 행에서 잡힌다 |
| M-T1b(내 변이: 둘 다 없을 때만 T1 허용) | **2/2 FAIL**(FileNotFoundError) | 조건을 좁히면 `stat`에서 깨진다 |
| M-T1c(내 변이: 기록 1건 이하 writer 허용) | **2/2 FAIL** "DID NOT RAISE" | 실제 손실(기록 1건)을 허용하는 약화도 잡힌다 |

**refactor 뒤 r11 대조 재실행.** r11의 대조 16행을 R22 모듈에 그대로 덧붙여 다시 돌렸다. 바꾼 것은 보고 줄을 가장 안쪽 frame으로 잡은 것 하나다(`probes/g17_t1_tail_r22.py` `0764752c…`).

| tree | 결과 |
|---|---|
| R22 gate | **16/16 PASS** |
| M-T1 | 4 FAIL |

- **R22 gate 세부:** 기록 writer의 journal·pcm 삭제 12행은 모두 `assert info["records"] == [], T1_REFUSAL`에서 FAIL했다. 기록 0건 writer 4행은 통과했다.
- **M-T1 세부:**
  - 정규 음성 2행이 FAIL했다.
  - 내 대조 2행(`2t-s10-kill`, `2t-s7-tear`의 마지막 기록 writer journal 삭제)도 FAIL했다. 이 두 경우는 r11과 같이 다른 어떤 단언에도 걸리지 않았다.
  - 즉 r11의 구멍은 C 행 단독으로는 그대로이지만, 이제 상시 행이 단언 삭제를 막는다.
- **경쟁의 비결정성:** 이번 gate 실행의 stage 10 이미지에는 기록 0건 writer가 없었다(r11에서는 있었다). 상시 음성 행은 기록 writer만 쓰므로 이 경쟁과 무관하다.

## 4. U2P-R-12(S2) — 조건부 CLOSED

- **근거(root 통지, 배정 r66):** R20 정확 tree gate `101b1ea`의 원격 CI가 core 3.11·3.13·optional 모두 success다.
- **독립 확인 못 함:** 이 세션의 `gh`가 인증되어 있지 않다(`gh auth login` 요구). 그래서 원격 실행 기록을 직접 보지 못했다.
- **판단.**
  - R19 gate 3.11의 실패(G17-C-067~069)는 FIX-R21 분석에서 시험 oracle의 경쟁 공백으로 분류됐다. T1(R21)과 이번 상시 음성 행(R22)이 시험 쪽에서 다룬다(recheck-r11 §7, 이 문서 §3).
  - R20 gate는 제품 src가 R22와 byte가 같다(고정 입력). 그 3.11 job이 시간 한도 안에 성공했다는 것은 U2의 시간 위험(safety §8.4)이 그 runner에서 드러나지 않았다는 뜻이다.
  - R20 gate에는 T1이 없다. 그러므로 R20의 3.11 성공은 경쟁이 그 실행에서 나지 않았다는 뜻이지, 경쟁이 없다는 뜻은 아니다.
- **되돌림 조건(root 지시):** R22 gate `9135500`의 원격 CI 3.11이 실패하거나(어떤 행이든) 시간 한도로 취소되면 U2P-R-12를 HOLD로 되돌린다. R21 gate `18f9ca0`은 R22와 src가 같고 시험이 R22의 부분이므로, R22 결과가 우선한다.

## 5. 실행 기록(R22 gate archive, blob 대조, 시험 프로세스 한 번에 1개)

| 실행 | 범위 | 결과 | wall |
|---|---|---|---|
| `r22-lf` | R20 행 10 + G17 모듈 전체 122 | **132 passed** | 50.0 s |
| `r22-crlf` | 같음, `.py` 전부 CRLF | **132 passed** | 53.1 s |
| `probe-r22` | r11 T1 대조 16(변형 모듈) | 16 passed | 10.0 s |
| `mut-M-P9` / `mut-M-P10` | R20 행 10 | 1 failed(P9) / 1 failed(P10) | 6.7 / 6.8 s |
| `mut-M-T1` | 음성 2 + 대조 16 | 4 failed(음성 2 + 대조 2) | 11.7 s |
| `mut-M-T1b` / `mut-M-T1c` | 음성 2 | 2 failed / 2 failed | 6.0 / 5.6 s |

- **도구:** `recheck-r12-evidence/prepare_r12.py` `1ce1fd2a…`, `runner.py` `49ed7983…`(r11 실행기에서 TEMP만 바꿈)
- **실행기 방식:** 제품을 import하지 않는 부모, 정확 node 대조, 실행 전후 파일 불변, 소켓 audit 차단
- **메모리 gate:** RAM 9.6~9.7 GB, 커밋 여유 5.3~5.6 GB
- **정리:** 사본 tree와 TEMP(`recoryn-pb-r12`)는 지웠다.

## 6. 관찰(발견 아님)

- `match=T1_REFUSAL`은 정규식이다. 메시지의 `.`이 임의 문자와 맞지만, 메시지 자체가 들어 있는지를 보는 데는 영향이 없다.
- P10의 frame 이름 한정은 호출 위치 변경에 민감하다. 바뀌면 `hits == [1]`에서 크게 실패하므로 안전한 방향이다.
- mod-B~E를 다시 돌리지 않은 작성자 판단은 타당하다: 제품 src가 R20과 같고, 바뀐 시험 2파일은 mod-A와 G17 모듈에만 있다. 나도 R20 행과 G17 모듈만 다시 돌렸다.

## 7. 미실행·한계

- R22 gate의 원격 CI(3.11·3.13·optional)는 진행 중이다. R-12의 되돌림 조건이 그 결과에 걸려 있다.
- mod-A 654 전체, depth-4 shard, 전체 suite, coverage는 돌리지 않았다(작성자 게이트와 root 소관).
- 3.11 로컬 실행은 없다.
- **쓰기 범위:** `build/g04-f3-hold-u2-product-review/recheck-r12.md`와 `recheck-r12-evidence/`, C: TEMP(정리함)뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다. 미추적 보류 4건은 그대로다.
