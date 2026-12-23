**ACCEPTABLE — S0 0 / S1 0 / S2 0 / S3 1.**
- 공개 후보 814c4c8은 parent e76cf56 대비 정확히 4파일만 바꾼다.
- 코드·시험·사례 문서 blob은 r2 후보와 bytes가 같다.
- 리뷰 문서에 실린 R1·R2 원문은 원 파일과 바이트가 같고, raw SHA 6개가 모두 일치한다.
- commit 메시지는 사실과 맞고 trailer는 0이다.
- **S3 1건(X1PUB-PB-01):** 머리말이 X1 공개 파일 hash 3줄을 "오케스트레이터 무거운 실행" 항목 아래에 두었다. 그 실행 tree의 main.py와 X1 시험은 이 hash가 아니다.

X1-TICK-FIX-PUBLISH-DOCS-R1 검토다(root 배정 r49 (1)).
- **검토자:** rcy-claude-pb(w5:pB). X1 작성자(p8)가 아니다.
- **자기 대조 부분:** 리뷰 문서에 실린 R1·R2는 내가 쓴 원문이다. 그 부분은 바이트 일치만 확인했고, 머리말의 R1·R2 요약은 내 원문과 대조했다(작성자 자신의 대조).
- **방법:** 읽기와 git 읽기만 했다. 시험 실행과 하위 에이전트는 0이다. D06 예외이고 자기 최종 승인은 0이다.

## 1. 대상

| 항목 | 값 |
|---|---|
| commit | `814c4c884bfb6e2953a5dee21ecfd9c18559b768` = `task/gs-p01-x1-tick-fix-publish`, tree `6149f994…`. 추가 header(gpgsig 등)는 0이다 |
| parent | `e76cf5630f30…` = 현재 `main` |
| root 기록 | `publish/` 아래 message.txt, publish-spec·result |

## 2. (c) 변경 범위

`git diff --name-status e76cf56 814c4c8`의 결과는 정확히 4개다. 모두 mode 100644이고 CR은 0이다.

| 상태 | 파일 | blob | LF sha256 |
|---|---|---|---|
| A | `docs/reviews/gs-p01-x1-tick-fix-review.md` | `64f660cf…` | `d3139625…`(`publish/candidate`와 같음) |
| A | `docs/testing/gs-p01-x1-tick-cases.md` | `d0d683da…` | `0273bf25…` |
| M | `src/recoryn/ui/main.py` | `5ac0cd38…` | `03105b52…` |
| A | `tests/ui/test_x1_tick_isolation_ui.py` | `32f71f03…` | `1871ed6f…` |

수정된 main.py의 parent 쪽 blob은 e76cf56과 2b8275a에서 같다(`c3c703d9…`). 그래서 공개 diff는 내 r1·r2 검토가 2b8275a 위에서 본 diff와 같다.

## 3. (b) blob = r2 후보

`r2/candidate/`의 세 파일 sha256(`03105b52…`, `1871ed6f…`, `0273bf25…`)이 commit 내용과 같다. 이는 r2 보고·내 R2 검토의 고정값과도 같다.

## 4. (a) 리뷰 문서: 원문 바이트와 머리말

### 4.1 원문 바이트

리뷰 문서(27766 B)는 정확히 다음과 같이 나뉜다. 남는 바이트는 0이다.
- 머리말 3980 B(끝이 `## 검토 R1 원문\n\n`)
- R1 원 파일 전체
- `\n## 검토 R2 원문\n\n`
- R2 원 파일 전체

| 원 파일 | raw sha256(현재) | 머리말 기재 | 문서 안 등장 |
|---|---|---|---|
| `review-pb-r1/report.md` | `48d05b1d…6415b7` | 같음 | 1회, 바이트 일치 |
| `review-pb-r2/report.md` | `f79baf0a…b11c4` | 같음 | 1회, 바이트 일치 |
| `build/x1-live-tick/report.md` | `fed6267e…09bc3` | 같음 | (hash만) |
| `build/x1-live-tick/severity-decision.json` | `6047f5c2…1096` | 같음 | (hash만) |
| 작성자 `report.md` / `r2/report.md` | `85a9a25d…f370e` / `be9c87c3…1420b` | 같음 | (hash만) |

### 4.2 머리말 서술 대조

| 서술 | 근거 | 결과 |
|---|---|---|
| 잔여 + 임시 전사 켬 → `_live_tick`이 tick마다 DHU, `_tick` 밖으로 나감. 저장 정지인데 뒤 구간이 모두 건너뜀. 임시 전사를 꺼도 chunks에서 같은 예외 | 재현 보고 §1(a)(b)(b′)·§2 | 맞음 |
| S1(판정 GD-26) | `severity-decision.json`: verdict S1, GD-26은 수정 방식 결정 | 맞음(S1과 GD-26이 같은 파일에 있음) |
| 수정 범위: 구간을 AI tick 앞으로, AI tick·chunks를 안전 집합으로 격리(그 밖은 전파), 확인 불가 뒤 계속, 녹음·저장·STT 경로 불변 | 공개 main.py diff(r1 검토 §1.1·1.2), ai_bridge 미변경 | 맞음 |
| 16행이 R-S·R-D·R-S-off를 뒤집고, 삭제 대기 순서와 호출 순서를 고정한다 | r2 시험, 내 R2 §1 | 맞음 |
| 보조 방어는 G11b | 판정 unit 항목 | 맞음 |
| 두 검토 원문 무수정, 작성자 p8, 재현은 root 하위 에이전트 | 원문 바이트 일치, 재현 보고 머리 | 맞음 |
| R1: ACCEPTABLE S3 2 / R2: ACCEPTABLE, 남은 0, 16/16 두 base LF·CRLF, MR4 15행 | 내 원문 첫 줄과 §1 | 맞음(자기 대조) |
| 작성자 r2: XT1~XT11 11/11 KILLED | r2 보고 게이트 표 | 맞음 |
| **"오케스트레이터 무거운 실행: GS-P01b와 합친 tree에서 a11y 1254 LF·CRLF PASS, `Internal C++ object` 0"** | `build/gs-p01b/heavy-root/report.md` `39ba3a4f…` | 문장 자체는 맞다. **그 아래에 들여 쓴 파일 hash 3줄은 이 실행 tree와 다르다 → X1PUB-PB-01** |

## 5. (d) commit 메시지

- **원문:** 제목 1줄과 본문 3문단이다. `publish/message.txt`와 바이트가 같다(`cmp`).
- **trailer:** `git interpret-trailers --parse` 결과 0줄이다. 생성·서명 문구, 모델·도구 이름도 0이다(대소문자 무시 grep).
- **형식:** 72자를 넘는 줄은 0이다.
- **사실 대조:**
  - 1문단: 잔여 + 임시 전사 tick 예외, 저장 오류·장치 alert·건강·수락 오디오·미터·삭제 대기 갱신 전에 탈출, 화면은 정상 녹음 표시. 재현과 맞다.
  - 2문단: 구간을 AI tick 앞으로, AI tick·chunk 읽기 격리, 확인 불가 뒤 계속, 녹음·저장 경로 불변. diff와 맞다.
  - 3문단: 16행(재현 뒤집기와 구간 순서 고정), 두 문서. 공개 파일과 맞다.

## 6. 발견

### X1PUB-PB-01 · S3 — HEAVY 항목 아래 파일 hash의 귀속

- 머리말의 "오케스트레이터 무거운 실행" 항목 아래에 다음 세 줄이 하위 목록으로 들여 쓰여 있다.
  - `src/recoryn/ui/main.py` `03105b52…`
  - `tests/ui/test_x1_tick_isolation_ui.py` `1871ed6f…`
  - `docs/testing/gs-p01-x1-tick-cases.md` `0273bf25…`
- 그래서 이 파일들로 a11y HEAVY가 돌았다고 읽힌다.
- **실제 HEAVY tree**(`heavy-root/report.md` §정확 트리 검증):
  - 2b8275a + X1 후보 + GS-P01b r3이다.
  - **main.py는 GS-P01b의 `89feac97…`**이다(X1 main.py `03105b52…`를 대체).
  - **X1 시험은 r1판 `1fe436cd…`**이다(r2 `1871ed6f…`가 아님).
- 즉 X1 단독 공개 commit(814c4c8)의 main.py로 a11y를 돌린 기록은 없다. 결합 tree(GS-P01b 공개 뒤의 끝 tree)로만 돌렸다.
- GS-P01a 공개 문서 머리말에서는 같은 파일 hash 목록이 "작성자 증거" 아래에 있었다.
- **제안:**
  - hash 3줄을 "작성자 증거" 아래로 옮긴다.
  - HEAVY 항목에는 그 tree(main.py `89feac97…`, X1 시험 r1)를 밝힌다.
  - X1 단독 commit의 a11y는 원격 CI나 끝 tree 판정으로 대신한다고 적는다.

## 7. 쓰기 범위

- 이 파일 하나만 썼다.
- C: TEMP 임시 사본 2개(`pb-x1pub-msg.txt`, `pb-x1pub-review.md`)는 끝난 뒤 지운다.
- Git 쓰기, 공유 src/tests/docs, 배정표, 자동 메모리에는 쓰지 않았다.
