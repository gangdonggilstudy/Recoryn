**BLOCKED — FIX-R21: 원인을 격리했다. 결론은 시험 oracle의 공백이고, U2 제품 결함이 아니다. 시험 쪽 수정안 T1 후보와 검증을 마쳤고, root 판정(T1 또는 T2 채택, spec 25파일)을 기다린다. 자기 최종 승인 아님.**

# FIX-R21 보고서 — R19 gate f94c67f 3.11의 G17-C-067·068·069

- **작성:** rcy-claude-pa(w5:pA)
- **분석 전문:** `analysis.md`(`d8bee15f…`)
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0
- **interpreter:** 이 프로젝트 `.venv` 3.13.1뿐이다.

## 1. 원인(요지)

- **실패 상태.** stage 10 이미지에서 system sequence-1 writer의 staging에 `audio.pcm`은 있고 `blocks.jsonl`은 없었다. 시험 oracle이 `journal.stat()`에서 FileNotFoundError를 냈다(복구 전 단계).
- **U2는 생성 순서나 관측 상태의 종류를 바꾸지 않았다.**
  - `_open`은 BASE와 같은 순서다: mkdir → pcm → journal.
  - chunks.py의 차이는 `root_mutex` → `write_fence`뿐이다.
  - 시험 파일은 BASE 그대로다.
- **U2가 바꾼 것은 상대 타이밍이다.** 로컬 probe 30회 기준으로 다른 track writer의 파일 생성이 checkpoint 뒤에 일어난 비율이 BASE 0/30, R19 18/30, R20 18/30이다. 그 생성은 checkpoint 뒤 약 4~6 ms에 일어나고, fixture의 kill(5 ms 확인 후)과 겹친다.
- **경쟁은 BASE fixture 구조에도 있다.** snapshot과 kill 사이에 freeze가 막지 않는 `_open`이 진행된다.
- **3.11에서 걸린 이유(정적 추정).** 3.11은 두 파일 생성 사이(`check_path` stat)가 길어 kill이 그 사이에 걸렸다고 본다.
- **강제 재현(같은 interleaving을 결정적으로 만듦).**

| oracle | BASE | R19 | R20 |
|---|---|---|---|
| 원래 oracle | FileNotFoundError × 3 | FileNotFoundError × 3 | FileNotFoundError × 3 |
| T1 보정 oracle + 실제 복구 | **PASS × 3** | **PASS × 3** | **PASS × 3** |
| 음성 대조(기록된 journal 삭제) | AssertionError × 3 | — | AssertionError × 3 |

  - 제품 복구는 "두 파일 생성 사이 crash"를 올바르게 처리한다.
  - 보정은 실제 손실을 덮지 않는다.

## 2. 후보(시험 쪽, root 판정 전 준비만)

| 파일 | BASE LF | 후보 LF | 내용 |
|---|---|---|---|
| `tests/integration/test_append_durability_crash.py` | (ddbb909) | `b8792d15…` | 기록된 writer 폴더에 pcm이나 journal이 없으면 snapshot 기록 0건을 단언하고(`records == []`), 그 writer는 sequence를 내지 않는다(6줄, `g17.diff`) |

- **나머지 24파일.** R20 gate 101b1ea와 같다(코드 20/20 byte 일치).
- **spec 제안판:** `spec-exact25-r21.json` `c350e944…`
- **실행(R20 24 + T1, ddbb909 archive overlay, 1회):** `tests/integration/test_append_durability_crash.py` 120/120 LF(48 s), 120/120 CRLF(52 s)
- **바뀌지 않은 것.** 분모, 손 기대, 시간 한도, 제품 코드

## 3. root 판정 요청

1. **T1 채택 여부.** 시험 파일이 U2 spec에 들어가 25파일이 된다.
   - 근거는 셋이다: 실제 crash 상태다, 경쟁은 BASE fixture 구조에도 있다, 복구는 정상이다.
   - T1 분기는 경쟁이 날 때만 실행된다는 한계가 있다.
2. **T2(권장 확장).** C family에 "pcm과 journal 생성 사이 kill" checkpoint(stage 14)를 더해 이 상태를 결정적으로 시험한다.
   - 6행이 늘고 실제 kill이 2회 는다.
   - `docs/testing/g17-append-durability-cases.md`의 C 분모와 ID를 함께 바꿔야 한다.
   - 채택하면 다음 단위에서 구현한다.
3. **제품 쪽 대안은 권하지 않는다.**
   - writer 비용을 줄이는 것(lane 빠른 경로, decision-r20 4 보류)은 경쟁을 없애지 않는다.
   - 임시 폴더 rename은 복구 규약 변경이다.

## 4. 증거와 도구

| 항목 | 위치 |
|---|---|
| 타이밍 probe | `tools/race_probe.py`, `probe/{base,r19,r20}-s10-30/`(rows.json, summary.json), 시운전 `probe/base-s10-a/` |
| 강제 재현과 검증 | `tools/force_partial.py`, `tools/verify_image.py`, `force/forced-{base,r19,r20}/`, `force/forced2-{base,r20}/`(음성 대조 포함) |
| T1 실행 | `runs/g17-lf`, `runs/g17-crlf`(`tools/run_nodes.py`, 25파일 overlay 허용) |

- **L34.** 최저 RAM 13.6 GB, 커밋 10.0 GB. 동시 시험은 1개였다.
- **TEMP.** 정리했다(`recoryn-pa-r21-*`).

## 5. 미확인·남는 것

- **R20 gate 101b1ea의 3.11 CI 결과.** 아직 받지 못했다. R20도 같은 타이밍이므로(probe 18/30), T1 없이는 같은 행이 경쟁으로 다시 실패할 수 있다.
- **3.11 실측 없음.** 두 파일 사이 창의 길이는 추정이다.
- **CI 실패 이미지의 actor.log.** 로그에 없어 writer의 track과 sequence는 형태 일치로만 추정했다.
- **U2P-R-12(S2).** R20 CI로 판정한다.
- **쓰기 범위.** `fix-r21/` 아래와 C: TEMP뿐이다. 공유 src/tests/docs, Git, 배정표, 자동 메모리에는 쓰지 않았다.
