# GS-P01b r3 응답(root r37·r37 보충, decisions-r4)

- 작성자: rcy-claude-p8(w5:p8). 같은 모델 비작성자 검토(D06 예외)를 대체하지 않는다. 자기 최종 승인은 하지 않는다.
- 입력: 검토 `build/gs-p01b/review-root-r1/report.md` `470eaa78…`(CHANGES_REQUESTED S2 1 / S3 7), 판정 `build/gs-p01b/decisions-r4.json` `174d14fa…`, root r37 보충(R4 주입 위치, `build/g-p12c/decisions-r2.json` P8).
- 제품: `src/recoryn/ui/main.py`는 r2와 bytes가 같다(`89feac975da6…`). 그래서 GS-P01c BASE도 유효하다.

| 발견 | 처리 | 근거 |
|---|---|---|
| GPB-R1-01 (S2) M22 동치 주장 오류 | 검토 probe를 정규 행 `GSP01B-Q10-superseded-same-selection-failure`로 옮겨 94행이 됐다. §6·§8의 동치 문구를 고쳤다 | r3 M22 KILLED(Q10 1행, `runs/r3-mut-M22`). 같은 행을 M8도 잡는다(r3 M8 5행) |
| GPB-R1-02 판정 반영 | 머리말 상태·판정 줄에 decisions-r3 `13c77de6…`(경로 `build/gs-p01-contract/`)와 r4 `174d14fa…`를 적었다. GD-24·25·27은 채택, GD-15a는 `DEF-GS01-15a`(§2와 §7), GD-22a는 M17~M24 선택이고 M22는 Q10 KILLED로 정리했다 | 사례 문서 §0·§2·§7 |
| GPB-R1-03 변이 열 | §5 열을 "변이: 계약 표기 / 실측"으로 나눴다. 필수 9와 M22의 실측은 r3 재실행 값이고, 선택 M17~M21·M23·M24는 r2 값이다 | `r3/work/measured-r3.json` |
| GPB-R1-04 Q1S | X4 주입 대신 실제 손상을 쓴다. 실제 녹음·정지로 FINALIZED가 된 세션의 `chunks.descriptor`를 `{`로 바꾼다. ID·분모는 같다. D는 "E 변형(선택 대상 = 끝난 녹음 세션 자신)"으로 고쳤다(§2 U9·U10 r3 주석) | 시험이 손상 직후 `ValidationError('Invalid JSON')`, inventory 0, 영수증 READY를 직접 단언한다. 후보 PASS, BASE PASS(예상과 같음), M3·M10 검출 |
| GPB-R1-05 pause_resume 조용한 return | 제품은 바꾸지 않았다. 알려진 S3 잔여 `DEF-GS01-R9S`로 §7에 적었다 | — |
| GPB-R1-06 C-R1d 부작용 | §7 알려진 잔여로 적었다(WAIT + 안내 잔류, 회귀 아님) | — |
| GPB-R1-07 GD-27 성공 단언 | `test_track_health_ui.py` 대기 뒤에 `assert "세션 상태 확인 중" not in selected_text`를 넣었다(1줄, 의미 같음) | LF·CRLF 각 43/43 |
| GPB-R1-08 `_recording_live` tuple | 제품은 바꾸지 않았다. C-R6 행에 OBS1 소유 예외로 적었다(M5가 닿지 않음) | 사례 문서 §1 C-R6 |
| r37 보충(r3b) R4 주입 위치 | R4 X1·X2·X5·X7 주입을 main.py 호출 지점 `window.ai_bridge.selection` wrapper로 옮겼다. 호출자 `_session_selected`·세션 B일 때 원 함수 호출 전에 예외를 낸다. content.load 내부와 무관하다. 보조 단언은 wrapper 호출 수다 | 후보 PASS, BASE FAIL 유지, M4 10행 그대로 KILLED |

## 산출

| 파일 | sha256 |
|---|---|
| `r3/candidate/src/recoryn/ui/main.py` | `89feac975da6085f…`(r2와 같음) |
| `r3/candidate/tests/ui/test_gsp01b_safe_reads_ui.py` | `cc50dae26de73435…`(1673줄, 수집 94) |
| `r3/candidate/tests/ui/test_track_health_ui.py` | `7517453b11610244…`(314줄) |
| `r3/candidate/docs/testing/gs-p01b-safe-reads-cases.md` = `r3/case-space.md` | `07117f9cbeec60b9…`(94행) |
| 생성기 `work/make_cases_r3.py`, 편집 `work/r3_case_edits.py` | `2f8a0ff0…`, `4deded1c…` |
| 변이 하네스 `r3/work/mutants_b3.py`(b2와 정의 같음, status.py 원본 경로만 `r3/work/status-2b8275a.py` `6987c7a5…`로 바꿈) | `494e6dbc…` |

## 확인하지 못한 것

- G-P12c를 적용한 tree에서 R4를 실행하지 않았다. 주입이 content.load보다 앞이라 영향이 없다는 것은 추론이다.
- 선택 변이 M17~M21·M23·M24는 r3에서 다시 돌리지 않았다(§5 실측 열은 r2 값).
- 관련 28 모듈 회귀는 r2 값이다. r3에서 다시 본 것은 표본 5 모듈(207/207)뿐이고, 바뀐 시험 2개를 함께 넣었다.
- HEAVY a11y는 root 큐에 있다. 결과는 받지 않았다.
