ACCEPTABLE — G11b-PUBLISH-DOCS-R1. (a)~(d)가 모두 사실과 맞다. R1·R2·R3 원문 3건은 바이트 그대로 실렸고 raw SHA 11건이 일치한다. G11B-R3-01은 r2c 1025·1026행에서 닫혔고 그 밖의 줄은 r2b와 같다. 제품·시험 blob은 r2b와 같다. 변경은 4파일이고 trailer는 0이다. 발견 0, 관찰 2

# G11b 공개 문서 확인 R1(rcy-claude-p8)

- **역할:** rcy-claude-p8(w5:p8)은 이 단위(작성 p9)의 작성자도, R1·R2·R3 검토자(root 하위 에이전트)도 아니다. D06 예외이며, 최종 판정과 공개는 root가 한다.
- **방법:** Git 읽기 명령, bytes 대조, AST 비교만 했다. 시험은 실행하지 않았다(배정대로).
- **대상:** commit `8a11ecf1c45e804c5082c29add30bee4d969d938`(branch `task/g11b-live-tick-defense-publish`)
  - parent `7a849e264e567475eda0be2c2ce4f7cd501e6860`(GS-P03b r2)
  - tree `8006b780…`
  - author·committer `gangdonggil`

## (a) 머리말과 원문

**실린 원문(raw bytes 대조):**

| 원문 | 원 파일 raw SHA256(실측 = 머리말) | 위치 |
|---|---|---|
| R1 `review-root-r1/report.md` | `2063e3a09ea823ae…`(19,126 B) | `## 검토 R1 원문\n\n` 바로 뒤 byte 3973부터 **바이트 동일**. 뒤는 `\n## 검토 R2 원문` |
| R2 `review-root-r2/report.md` | `d100f40b63c014de…`(8,654 B) | byte 23121부터 **바이트 동일**. 뒤는 `\n## 검토 R3 원문` |
| R3 `review-root-r3/report.md` | `5357d192cb0a8f00…`(4,918 B) | byte 31797부터 **바이트 동일**. 문서 끝(36,715 B)이 원문 끝과 같다 |

- 문서 CR은 0이다.
- **나머지 raw SHA256(실측, 모두 일치):** `decisions-r1.json` `6500da82…`, 작성자 `report.md` `b78b52c6…`·`r2/report.md` `c9f43dcd…`·`r2b/report.md` `e68360e0…`·`r2c/report.md` `aa828421…`
- **공개 파일 hash 3건:** `ai_bridge.py` `1327f9e2…`, 시험 `9e8efd52…`, 사례 문서 `a093f51d…`. 모두 commit blob과 같다.

**서술 대조:**

| 머리말 서술 | 근거 | 판정 |
|---|---|---|
| R1 CHANGES_REQUESTED, S2 1 / S3 5, RS 행이 X1 부재에 묶임 | R1 첫 줄(G11B-R1-01 S2: RS-01·02·03·06이 "X1이 없다"를 무조건 단언), decisions-r1 input | 맞음 |
| R2 ACCEPTABLE, S3 2(문구) | R2 첫 줄(R2-01 문서·주석 문구, R2-02 frame 판별력 기록) | 맞음 |
| R3 ACCEPTABLE, S3 1(1025·1026행 문구), r2c가 두 문장으로 반영 | R3 첫 줄과 §G11B-R3-01, r2c 보고 | 맞음. 아래 (b)에서 직접 판정했다 |
| 세 검토는 rcy-claude04 하위 에이전트가 했고, root가 hash 대조 뒤 원 파일에 저장했다 | 세 원문의 역할 절 | 맞음 |
| `_live_tick` 안전 읽기 오류 집합(KeyError, ValueError, OSError, sqlite3.Error)이면 그 tick의 임시 전사를 보류하고 예외를 밖으로 내지 않는다 | diff: `_LIVE_READ_ERRORS = (ValueError, KeyError, OSError, sqlite3.Error)`, `_live_step` 호출을 try로 감싸고 return | 맞음 |
| DHU면 "삭제 이력 확인 불가 · 임시 전사 보류"를 (녹음 세션, code)당 한 번 안내하고, 거부 없이 끝난 tick은 상태를 지운다 | `_LIVE_HOLD_TEXT`, `self._live_hold != (session, code)`일 때만 setText, 성공 뒤 `self._live_hold = None` | 맞음 |
| `tick`은 선택 세션 구간과 임시 전사 구간으로 나뉘고, 정상 순서는 BASE와 같으며, 선택 구간이 실패해도 임시 전사 구간이 실행된다 | `tick()` = `try: _selected_tick() finally: _live_tick()`. BASE는 tick 끝에서 `_live_tick()`을 불렀다(삭제된 줄) | 맞음 |
| 녹음·저장·STT·동의 불변 | ai_bridge.py diff(+37/−2)가 import 2, 상수, `_live_hold` 필드, tick 분할, live 방어뿐이다 | 맞음 |
| 시험 25행: BASE 20 FAIL / 5 PASS, X1 없는 tree와 X1 tree 모두 LF·CRLF 25/25 | r2 보고 1행·29행(양쪽 tree LF·CRLF 25/25, BASE 20/5), r2b 보고 36-37행(양쪽 LF 25/25) | 맞음. 관찰 O-2 참조 |
| 알려진 S3 잔여 둘(공유 label에서 안내가 가려짐, 안전 집합이 `_live_step` 전체를 덮어 비읽기 거부도 일반 문구·traceback 0, P10) | decisions-r1 R1-04·R1-05, R1 §G11B-R1-04 제목 | 맞음 |
| r2: HEAVY 변이 ML-01~12 KILLED, a11y 1254 LF·CRLF 통과, `Internal C++ object` 0 | r2 보고 1행·51행·66-67행 | 맞음 |

## (b) G11B-R3-01과 r2c 사례 문서

- **R3 지적:** 1025행의 "X1 유무와 무관하게 **판별하는** 단언은 frame 0, 안내 0, 저장 오류 표시"가 1026행의 "X1이 있으면 frame 단언은 판별하지 못한다"와 어긋난다. X1 tree에서 판별하는 것은 "안내 0"뿐이다.
- **r2c 1025행:** "X1 유무와 무관하게 **무조건 성립을 요구하는** 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다(**X1이 있으면 이 중 판별은 안내 0이 맡는다**)."
- **r2c 1026행:** "X1이 있으면 **안전 집합 예외를 X1이 삼키므로** frame 단언은 판별하지 못한다."
- **판정: CLOSED.**
  - 1025행은 이제 "성립 요구"와 "판별"을 나눈다. X1 아래의 판별자를 R3가 실측한 대로 "안내 0" 하나로 적었다.
  - 1026행과의 모순은 없다.
  - 1026행의 새 이유는 제품·X1 구조와도 맞다. X1의 `MainWindow._tick`이 `_SAFE_READ_ERRORS`로 AI tick을 격리하므로 frame 단언은 X1 tree에서 공허하다.
  - R3 제안 세 가지(바꿔 쓰기, 괄호 추가, 1026 이유 교체)를 모두 반영했다.
- **그 밖의 줄:**
  - r2b 문서(`7efea562…`)와 r2c 문서(`a093f51d…`)는 둘 다 1,080줄이다. 바뀐 줄은 {1025, 1026}뿐이다(numstat 2/2).
  - 작성자 `r2c/g11-r2b-to-r2c.diff`의 hunk 내용은 내 diff와 같다. hunk 머리의 문맥 꼬리만 다르다.
- **parent 대비:** commit 문서의 첫 951줄은 parent(= ddbb909 = e76cf56) 문서와 bytes가 같다. 앞부분이 그대로 접두사이고, G11b 절만 덧붙였다(+128/−0).

## (c) 제품·시험 blob

| 파일 | commit blob | r2b 후보 | 일치 |
|---|---|---|---|
| `src/recoryn/ui/ai_bridge.py` | `1327f9e2d96bfa3b…` | `1327f9e2d96bfa3b…` | 같음(r1·r2와도 같음) |
| `tests/ui/test_g11b_live_tick_defense_ui.py` | `9e8efd523ef2c7e8…` | `9e8efd523ef2c7e8…` | 같음 |
| `docs/testing/g11-resource-policy-cases.md` | `a093f51df166227d…` | (r2c `a093f51d…`) | r2c와 같음 |
| `docs/reviews/g11b-live-tick-defense-review.md` | `ba2082aa2662dc25…` | (`publish/candidate` 같음) | 같음 |

- 네 blob 모두 CR 0이다.
- parent의 `ai_bridge.py`(`23fc136f…`)는 e76cf56과 같다. 공개 순서 stack(X1·GS-P01b·G-P12c·GS-P03b)은 이 파일을 건드리지 않는다.

## (d) 변경 범위와 commit 메시지

- **parent 대비:** `A` review, `M` g11 사례 문서(+128/−0), `M` ai_bridge.py(+37/−2), `A` 시험(+594). 정확히 4파일이다(4 files, +1222/−2).
- **trailer:** `%(trailers)`는 빈 줄 하나이고, `git interpret-trailers --parse`는 0줄이다. `Co-authored-by`·`Signed-off-by`·"Generated with"·Claude·Anthropic 문구는 0이고 CR도 0이다. 메시지는 `publish/message.txt`와 같다(끝 줄바꿈 차이만).
- **사실 대조:**

  | 메시지 서술 | 판정 |
  |---|---|
  | live tick이 세션을 읽지 못하면(예: 삭제 이력 확인 불가) 매 tick AI tick 밖으로 예외를 냈다 | 맞음(X-1, BASE의 `_live_tick` 무방어) |
  | 그 tick의 임시 전사를 보류하고, 밖으로 아무것도 내지 않으며, 삭제 이력 보류를 세션·code당 한 번 알린다 | 맞음(안전 집합 한정. 집합 밖 예외는 원래대로 나간다) |
  | 선택 세션 구간과 live 구간이 독립으로 실행된다 | 맞음(`try/finally`) |
  | 녹음·저장·STT 호출·동의 처리는 바뀌지 않았다 | 맞음 |
  | MainWindow tick 격리 유무와 무관하게 성립하는 25행, 사례·검토 문서 경로 | 맞음 |

## 관찰(발견 아님)

- **O-1 "X1-TICK-FIX는 이미 main에 있다"(머리말 3행):**
  - 지금 로컬 `main`과 `origin/main`은 `e76cf56`이고, X1 commit `c5055bd`는 이 commit의 조상(공개 stack)에만 있다.
  - stack 순서대로 공개하면 이 commit이 main에 들어갈 때 X1도 함께 들어가므로 공개 시점에는 참이 된다.
  - root가 순서를 지켜 공개하는지만 확인하면 된다.
- **O-2 공개 시험 bytes의 CRLF 실행:**
  - CRLF 25/25는 r2 시험 bytes(`801729eb…`)로 돌린 결과다. 공개 bytes(r2b `9e8efd52…`)와의 차이는 `Rig.main_tick` docstring 1줄(278행)뿐이다.
  - 내가 docstring 9개를 지우고 비교한 AST는 r2와 r2b가 같다(R3 `work/ast_cmp.json`의 결론과 같다).
  - 동작이 같으므로 결론은 유효하다. 공개 bytes 자체로 CRLF를 돌린 기록은 없다.

## 미검증

- 시험은 실행하지 않았다(배정 범위). 25행 결과는 작성자·R2·R3 기록을 읽은 것이다.
- remote와 push 상태는 확인하지 않았다(Git 쓰기·네트워크 0).
- 쓰기는 이 파일 하나와 scratchpad 임시 파일뿐이다(임시 파일은 지웠다).
