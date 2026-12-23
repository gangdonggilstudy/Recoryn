# G-P16b-1 HEAVY 요청 (rcy-claude-pa, 구현 작성자)

## 요청 A — 필수 변이 33 + 선택 4 묶음(권장 승인)

- **대상:** `build/g-p16b-1/mutants/*.json` 37개(봉인 case-space §7). span은 `tools/make_mutants.py`가 후보에서 모두 정확히 1회 출현을 확인했다(적용 뒤 compile 통과).
- **방법:** `tools/run.py`(8e4e533 archive + 후보 5파일, LF)로 한 번에 하나씩 적용한다.
  - 노드는 `tests/unit/test_device_policy.py`와 `tests/integration/test_device_policy.py`다. 실제 시간 행 X-B1은 `--deselect`로 뺀다(변이 검출 행이 아님).
  - PM-51의 검출 행 G16-N reset 12행은 integration 파일 안에 있어 함께 돈다.
- **CONTROL:** 같은 노드를 변이 없이 먼저 1회 돌린다.
- **판정:** failed > 0, error 0, 기대 검출 행 포함이면 KILLED다. span 적용 실패나 수집 오류는 INVALID다.
- **규모:** 단일 프로세스, 순차 실행이다. 회당 약 12 s(일부 변이는 실제 시계 행 지연으로 수 s 더) × 38 ≈ **10~12분**이다. 동시 시험은 1개다.
- **L34(요청 시점):** RAM 10.2 GB, 커밋 여유 6.2 GB
- **이미 끝난 가벼운 게이트(시험 결과):**

| 게이트 | 결과 |
|---|---|
| BASE FAIL | 손 예상 100과 같음 |
| G16 3파일 LF | 784 passed ×3 |
| G16 3파일 CRLF | 784 passed ×1 |
| 회귀 목록 | 896 passed |
| 정적 3종 | 통과 |

## 요청 B(선택, root 판단) — 기존 G16 변이 M01~M19·GM1~GM10 회귀 재실행

- 계약 cases r3 §4는 "단위 1·2 회귀로 다시 돌린다(HEAVY 요청)"이다.
- 다만 정확한 span 기록이 없다. 설명만 있다: g16 문서 §10.6 표, `docs/reviews/g16-device-policy-review.md:140-146`.
- 다시 돌리려면 설명에서 span을 새로 만들어야 한다. 이번 변경으로 뜻이 바뀐 것도 있다. 예: M08(load 응답 guard)은 이제 browse·generation 규칙과 함께 봐야 한다.
- **권장:** 이번 묶음에서는 하지 않는다. 정확 tree QA(root HEAVY) 때 정할 대상으로 둔다. 요청하면 span 재구성안(29개)부터 내겠다.
