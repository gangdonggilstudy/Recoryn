# CHECKPOINT — FIX-R21(root r57) / rcy-claude-pa(w5:pA)

**갱신 1(착수·분석).**

- **입력:**
  - R19 gate f94c67f의 3.11 CI는 3 failed / 31,367 passed, 2,990 s다. depth-4는 통과했다.
  - 실패는 G17-C-067·068·069(tracks=2, stage=10, kill·sync-prefix·tear)이고 세 행이 같은 checkpoint 이미지를 공유한다.
  - 로그는 `fix-r19/ci/core311-f94c67f.log` 727행 이후다.
- **실패 사실:**
  - writer 폴더는 `sessions/s/staging/994e913e…`다.
  - `audio.pcm`의 stat은 성공했고 `blocks.jsonl`의 stat에서 FileNotFoundError가 났다(시험 258행 oracle 계산 단계).
- **시험 구조(BASE와 같은 파일, U2 23·24파일 밖):**
  - 자식은 stage 10에서 대상 chunk의 `descriptor.json` sync hook 안에서 freeze RLock을 잡는다. 거기서 writer 위치를 기록하고 `ready.json`을 쓴 뒤 영원히 멈춘다.
  - freeze는 append·write·sync hook만 막는다. `_open`의 mkdir과 파일 생성은 막지 않는다.
  - 부모는 5 ms 간격으로 `ready.json`을 읽은 뒤 kill하고 그 상태를 이미지로 쓴다.
- **`ChunkWriter._open` 순서(BASE와 R19 동일):** `check_media_write` → staging mkdir → `open_file(audio.pcm)`(check_path 전체 + open) → `open_file(blocks.jsonl)`. 차이는 `root_mutex` → `write_fence`뿐이다.
- **가설:**
  - H1(경쟁): 다른 track의 writer가 checkpoint 전에 append hook을 지나 `_open` 중이다가, kill이 pcm 생성과 journal 생성 사이에 떨어졌다. 이 경쟁은 시험 구조상 BASE에도 있고, U2가 `_open` 앞 단계(`write_fence`, `check_write_allowed`)를 느리게 해 시점을 kill 쪽으로 밀었을 수 있다.
  - H2(제품): U2가 생성 순서나 관측 상태를 바꿨다. 코드상 순서는 같다.

**갱신 2: 분석 완료와 T1 후보.**

- **probe(30회 × 3 tree):** checkpoint 뒤 파일 생성이 BASE 0, R19 18, R20 18이었다. 짝이 깨진 이미지는 0이다(로컬 3.13).
- **강제 재현:** strict는 BASE·R19·R20 모두 FileNotFoundError, tolerant는 모두 PASS × 3, negative는 AssertionError × 3이다.
- **T1 후보:** G17 시험에 6줄을 넣었다(`b8792d15…`). R20 24 + T1에서 G17 모듈은 LF·CRLF 120/120이다.
- **spec 제안판:** `spec-exact25-r21.json` `c350e944…`. 후보 24파일은 R20 gate 101b1ea와 20/20 코드 byte가 같다.
- **analysis.md 작성.** R20 CI는 아직 받지 못했다.

**갱신 3: report.md 작성(첫 줄 BLOCKED, root 판정 T1/T2 대기).** TEMP 정리를 마쳤다. 다음은 판정 반영 또는 R20 CI 결과 확인이다.
