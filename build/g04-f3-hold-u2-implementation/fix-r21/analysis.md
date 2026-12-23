# FIX-R21 분석 — R19 gate f94c67f 3.11의 G17-C-067·068·069

- **작성:** rcy-claude-pa(w5:pA)
- **근거:** root 배정 r57, 로그 `fix-r19/ci/core311-f94c67f.log` 727행 이후
- **실행 interpreter:** 이 프로젝트 `.venv` 3.13.1뿐이다(3.11 실측 없음).
- **하위 에이전트·Workflow:** 0
- **Git 쓰기:** 0

## 1. 결론

**제품이 아니라 시험 oracle의 공백이다.**
- U2는 writer 폴더와 파일의 생성 순서나 kill 시점에 관측할 수 있는 상태의 종류를 바꾸지 않았다. 생성 순서는 staging mkdir → `audio.pcm` → `blocks.jsonl`이고, BASE와 코드가 같다(§3).
- 바뀐 것은 상대 타이밍이다. U2에서는 writer thread가 sealer보다 느려졌다(append마다 하는 `write_fence`와 `check_write_allowed` 비용).
- 그래서 다른 track writer의 `_open`이 checkpoint 뒤, kill 전으로 밀렸다. 로컬 실측으로 BASE는 0/30, R19·R20은 18/30이다(§4).
- G17 C fixture에서 이 창은 BASE부터 있던 경쟁이다. snapshot을 기록하는 시점과 kill하는 시점 사이에, freeze가 막지 않는 `_open`이 진행될 수 있다.
- 3.11에서는 두 파일 생성 사이(journal 경로의 `check_path` + open)가 더 길다. kill이 그 사이에 떨어지자, 시험 oracle이 실제로 있을 수 있는 crash 상태("pcm은 있고 journal은 없음")를 다루지 못하고 `journal.stat()`에서 FileNotFoundError를 냈다.

**제품 복구는 그 상태를 올바르게 처리한다.** 강제 재현에서 BASE·R19·R20 모두 PASS다(§5).

## 2. CI 사실

- **결과:** 3 failed / 31,367 passed, 2,990 s(R17의 7,128 s에서 줄었다). depth-4는 통과했다.
- **실패 행:** G17-C-067·068·069 = tracks 2, stage 10, persistence kill·sync-prefix·tear. 세 행이 같은 checkpoint 이미지를 쓴다(`checkpoint_image` cache).
- **위치:** `sessions/s/staging/994e913e…/blocks.jsonl`이 없다. `audio.pcm`의 stat은 성공했다(시험 258행, oracle 계산 단계이고 복구 전이다).
- **R17 CI(fb55c83)와의 관계:** 같은 계열 G17-C-076~078(stage 13)은 시간 초과였다. 원인이 다르다.

## 3. 시험 구조와 코드 대조

- **시험 파일은 BASE 그대로다.** `tests/integration/test_append_durability_crash.py`와 `tests/unit/test_append_durability.py`는 ddbb909과 f94c67f 사이에 바뀌지 않았다(`git diff --stat` 0). U2 23·24파일 밖이다.
- **stage 10의 동작.** 자식은 대상 chunk(sequence 1)의 `descriptor.json` sync hook 안에서 freeze RLock을 잡고 `checkpoint()`를 부른다. 거기서 writer 목록과 위치를 기록하고 `ready.json`을 쓴 뒤 영원히 멈춘다.
  - freeze는 `ChunkWriter.append`의 sequence 기록, write hook, sync hook만 막는다.
  - `_open`의 mkdir과 `open_file`은 막지 않는다.
- **부모의 동작.** `ready.json`을 5 ms 간격으로 읽고 kill한 뒤, 그 시점의 폴더를 이미지로 쓴다.
- **`ChunkWriter._open`(chunks.py 407~421행, BASE와 R19 동일).**
  - `check_media_write` → staging mkdir → `open_file(audio.pcm, "xb")` → `open_file(blocks.jsonl, "xb")`
  - `open_file`은 그때마다 `check_path`로 경로 전체를 검사한 뒤 연다.
  - BASE 대비 chunks.py의 차이는 `root_mutex(self.root)` → `write_fence(self.root, self.session_id)` 10곳뿐이다(diff 20줄). 생성 순서와 단계는 같다.
- **oracle의 가정.** 기록된 writer 폴더가 있으면 `audio.pcm`과 `blocks.jsonl`이 둘 다 있다고 본다. `if not path.exists(): continue`만 있고, 두 파일 생성 사이 crash는 다루지 않는다.

## 4. 타이밍 실측(`tools/race_probe.py`, stage 10, tracks 2, 각 30회, `probe/*/`)

- **방법.** 시험의 CHILD 원문을 tree에서 읽고, 분석 사본에만 계측 3개를 넣었다: `open_file` 시작·끝, checkpoint 순간. 부모는 fixture와 같게 5 ms 간격 확인 후 kill한다. 저장소 파일은 바꾸지 않았다.

| tree | checkpoint 뒤 파일 생성이 있던 이미지 | 짝이 깨진 이미지 |
|---|---:|---:|
| BASE ddbb909 | **0/30** | 0 |
| R19 gate f94c67f | **18/30** | 0 |
| R20 gate 101b1ea | **18/30** | 0 |

- **R19의 18회는 모두 같은 형태다.** writer thread `recoryn-writer-s`가 system sequence-1 writer의 파일을 연다.
  - `audio.pcm`: checkpoint 뒤 약 4.0~5.1 ms
  - `blocks.jsonl`: 약 5.2~6.0 ms
  - 이 writer의 snapshot 기록은 0건이다(그 뒤 write hook에서 freeze에 막힌다).
- **BASE의 30회.** 같은 writer가 checkpoint 전에 두 파일과 기록 1건을 모두 마쳤다.
- **해석.**
  - 한 writer thread가 mic → system 순으로 block을 처리하는 동안, sealer가 mic chunk를 봉인해 checkpoint에 이른다.
  - U2에서는 writer의 append당 비용(`write_fence`와 `check_write_allowed` 계열 lane·경로 검사)이 커서 system의 `_open`이 checkpoint 뒤로 밀린다.
  - kill은 5 ms 확인 + kill 지연 뒤에 온다. 그래서 정확히 이 창에 걸린다.
  - 로컬 3.13은 stat이 빨라 두 파일 사이가 약 0.1 ms라 짝 깨짐이 0이었다. 3.11은 `check_path`의 stat이 느린 경로라 이 창이 더 길다고 본다(정적 근거, 추정).

## 5. 강제 재현(`tools/force_partial.py` + `tools/verify_image.py`, `force/*/`)

**방법.** 분석 사본의 자식에 결정적 hook 2개를 넣었다.
1. `chunks._next`(root·fence 밖): system sequence-1 block만 checkpoint까지 기다린다(U2의 순서).
2. 그 writer의 `blocks.jsonl` `open_file` 직전에 멈춘다.

이렇게 CI와 같은 이미지를 만든다: system sequence-1 staging에 `audio.pcm`만 있고, 기록은 0이다. 그 이미지에 시험 본문(BASE 241~301행의 복제)을 세 가지로 돌린다.

| tree | strict(원래 oracle) kill·sync-prefix·tear | tolerant(아래 T1) | negative(기록이 있던 writer의 journal 삭제) |
|---|---|---|---|
| BASE | FileNotFoundError × 3 | **PASS × 3** | AssertionError × 3 |
| R19 | FileNotFoundError × 3 | **PASS × 3** | — |
| R20 | FileNotFoundError × 3 | **PASS × 3** | AssertionError × 3 |

- **같은 interleaving이면 BASE도 같은 실패를 낸다.** 그래서 U2의 제품 순서가 아니라 oracle의 공백이다.
- **tolerant 결과.** 그 writer만 건너뛰었고(기록 0), 기대값은 mic [0,1], system [0]이다. 실제 `recover_session`, 원본 bytes 불변, 반복 복구 같음, `capture_health` 단언이 모두 통과했다.
- **negative.** T1의 `records == []` 단언이 실제 손실(기록된 journal이 사라짐)을 막는다. 보정이 손실을 덮지 않는다.

## 6. 시험 쪽 수정안(root 판정 요청)

**T1(후보 준비, `candidate/tests/integration/test_append_durability_crash.py` `b8792d15…`, 6줄).** 기록된 writer 폴더에 `audio.pcm`이나 `blocks.jsonl`이 없으면 다음과 같이 한다.
- snapshot 기록이 0건임을 단언한다(`assert info["records"] == []`).
- 그 writer는 sequence를 내지 않고, truncation 대상도 아니다.
- 근거:
  - 두 파일 생성 사이의 kill은 실제 crash 상태다.
  - snapshot과 kill 사이의 진행은 fixture 구조상 BASE에도 있다.
  - 복구는 그 상태를 올바르게 처리한다(§5).
- 분모, 손 기대, 시간 한도는 바뀌지 않는다.
- 실행(R20 24 + T1, `runs/g17-*`): 이 모듈 120/120 PASS, LF·CRLF

**T2(권장 확장, 구현하지 않음).** T1의 분기는 경쟁이 날 때만 실행된다. 결정적으로 실행하려면 C family에 "`audio.pcm`과 `blocks.jsonl` 생성 사이 kill" checkpoint(stage 14)를 더한다.
- 같은 `open_file` hook으로 대상 writer의 journal 생성 직전에서 checkpoint를 낸다.
- 행이 6개 늘어난다(tracks 2 × persistence 3, 실제 kill 2회).
- `docs/testing/g17-append-durability-cases.md`의 C 분모(78/156)와 ID 부여도 바뀌므로, 문서와 함께 판정이 필요하다.

**제품 쪽 대안(권하지 않음).**
- writer의 append당 비용을 줄여 BASE 타이밍으로 되돌리는 것은 경쟁 자체를 없애지 않는다. lane 빠른 경로는 decision-r20 4로 보류 중이다.
- 두 파일을 임시 폴더에 만든 뒤 rename하는 것은 복구 규약 변경이다.

## 7. 미확인

- **3.11 실측 없음.** 두 파일 사이 창의 길이는 정적 추정이다.
- **R20 gate(101b1ea) 3.11 CI 결과.** 아직 받지 못했다(로컬에 로그 없음). R20도 §4·§5에서 R19와 같으므로 같은 행이 경쟁으로 다시 실패할 수 있다.
- **CI 실패 이미지의 actor.log.** 로그에 없어 writer track과 sequence는 확인하지 못했다. staging 위치와 "pcm 있음, journal 없음"은 §4의 system sequence-1 형태와 같다.
