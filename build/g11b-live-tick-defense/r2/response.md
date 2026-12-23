# G11b-LIVE-TICK-DEFENSE r2 대응표 — root 비작성자 검토 R1과 판정 R1에 대한 응답

- **작성:** rcy-claude-p9(w5:p9, root 대기 입력 "GS-P03 r4 다음"). 자기 최종 승인은 0이다.
- **입력:** 검토 `../review-root-r1/report.md`(`2063e3a0…`, CHANGES_REQUESTED S2 1 / S3 5), 판정 `../decisions-r1.json`
- **r1 대비 바뀐 파일.** 제품 `src/recoryn/ui/ai_bridge.py`(`1327f9e2…`)는 r1과 bytes가 같다.

  | 파일 | r1 | r2 | 변경 방식 |
  | --- | --- | --- | --- |
  | `tests/ui/test_g11b_live_tick_defense_ui.py` | `c020b4de…` | `801729eb…` | `work/edit_test.py`, 수정 11개 |
  | `docs/testing/g11-resource-policy-cases.md` | `e274e804…` | `71dc63c2…` | `work/edit_doc.py`, 수정 9개 + 게이트 결과 교체. BASE 951줄은 그대로 |

## 1. 발견별 대응

| ID | 판정 | 대응 | 근거·결과 |
| --- | --- | --- | --- |
| G11B-R1-01(S2) | (a) | RS 시험을 `test_reproduction_rows_hold_with_or_without_x1`로 바꿨다. 단언은 X1 유무와 무관한 불변식이다. ① 모든 tick에서 ai_bridge frame 0. ② 잔여 행의 tick 예외는 None이거나 DHU이면서 frame이 `main.py _tick` → `library.py chunks`. ③ excepthook 보고는 0개 또는 1개이고 ai_bridge frame 0. ④ RS-03은 ai_bridge frame 0, 안내 0, 저장 오류 표시만. 사례 문서 RS 설명과 report §2를 고쳤다 | X1 없는 tree(ddbb909 LF·CRLF, 9b7ad0a LF) 25/25. X1 후보 main.py를 얹은 tree(9b7ad0a + `03105b52…`, LF·CRLF) 25/25 |
| G11B-R1-02(S3) | 행 추가 | LI-04: 정상 경로의 호출 순서가 `["selected", "live"]`다. `request_attestation_check`·`_transcribe` spy로 본다 | R1-M1 KILLED(LI-04). BASE에서도 PASS(순서가 BASE와 같다, 회귀 방지) |
| G11B-R1-03(S3) | 행 추가 | LN-05: 세션 A에서 H → `stop_recording` → `start_recording`(새 세션 B) → H → 안내 2회. 정지 중에는 live tick을 부르지 않는다 | R1-M2 KILLED(LN-05). BASE에서는 예외가 나가 FAIL |
| G11B-R1-04(S3) | 알려진 잔여로 수용 | 사례 문서 "남은 위험"에 안내가 가려지는 사건열을 적었다. 제품은 바꾸지 않았다. 검토가 적은 "1429행"은 실제로 `:1437`(`show_ai_status`)·`:1447`(`job_status.setText`)라서 바로잡아 적었다 | `content.py:282-283` |
| G11B-R1-05(S3) | 알려진 잔여로 수용 | 사례 문서에 안전 집합이 `_live_step` 전체를 덮는다는 점을 적었다. `INVALID_RESOURCE_REQUEST` 같은 읽기가 아닌 거부도 일반 보류 문구로 보이고 traceback이 남지 않는다. P10에서 다시 본다 | `models/resources.py:178`, `:368` |
| G11B-R1-06(S3) | 정정 | 실행 tree 파일 수를 473(ddbb909)·477(9b7ad0a)로 고쳤다. 9b7ad0a 재확인 `runs/m9-*`(부록 `recheck-9b7ad0a.md`)를 사례 문서와 report §2에 넣었다 | r2 runs summary의 `files` |

## 2. 분모와 BASE

| 가족 | r1 | r2 |
| --- | ---: | ---: |
| LA | 10 | 10 |
| LN | 4 | 5(+LN-05) |
| LI | 3 | 4(+LI-04) |
| RS | 6 | 6(기대만 바뀜) |
| 합계 | 23 | **25** |
| BASE FAIL / PASS | 19 / 4 | **20 / 5** |

## 3. HEAVY

r2 후보로 다시 요청한다(`heavy-request.md`).
- 변이 12개: ML-01~10은 r1과 hash가 같다. ML-11·12는 검토 R1-M1·M2와 같다.
- `test_basis_a11y_ui` 1254 LF·CRLF
- root 큐 차례를 기다린다.
