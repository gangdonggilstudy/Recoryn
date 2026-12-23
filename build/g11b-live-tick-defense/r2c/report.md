REVIEW_READY — G11b-LIVE-TICK-DEFENSE r2c. 재확인 R3(ACCEPTABLE, S3 1)의 G11B-R3-01에 따라 사례 문서 두 문장만 고쳤다. 제품 `ai_bridge.py`(`1327f9e2…`)와 시험(`9e8efd52…`) bytes는 r2b와 같다. 확인은 공개 문서 검토에서 함께 한다(root).

# G11b-LIVE-TICK-DEFENSE r2c 작성자 보고

- **작성:** rcy-claude-p9(w5:p9, root 대기 입력). 자기 최종 승인은 0이다.
- **입력:** 재확인 `../review-root-r3/report.md`(ACCEPTABLE, S3 1), r2b 사례 문서 `../r2b/candidate/docs/testing/g11-resource-policy-cases.md`(`7efea562…`)

## 바뀐 것(`g11-r2b-to-r2c.diff`, `edit_r2c.py`가 r2b hash를 확인한 뒤 고침)

| 행 | r2b | r2c |
| --- | --- | --- |
| 1025 | "X1 유무와 무관하게 **판별하는** 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다." | "X1 유무와 무관하게 **무조건 성립을 요구하는** 단언은 ai_bridge frame 0, 안내 0, 저장 오류 표시다(X1이 있으면 이 중 판별은 안내 0이 맡는다)." |
| 1026 | "X1이 있으면 **tick 예외가 0이라** frame 단언은 판별하지 못한다." | "X1이 있으면 **안전 집합 예외를 X1이 삼키므로** frame 단언은 판별하지 못한다." |

- 그 밖의 줄은 바뀌지 않았다. BASE(`ddbb909`) 951줄 변경도 0이다.
- 시험 실행은 0이다(문서만 바뀜). r2b의 게이트·HEAVY 결과는 그대로 유효하다.

## 운영

- 쓰기 범위는 `build/g11b-live-tick-defense/r2c/`뿐이다. Git, 공유 파일, 자동 메모리에는 쓰지 않았다.
- GS-P03b 최종 게이트 재실행은 그동안 백그라운드에서 계속 돌았다. 쓰기·판단이 없는 안전한 지점이다.

## 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `g11-resource-policy-cases.md` | 131881 | `a093f51df166227d0ab34af49e11f9acdc1078bfc27edc10f86d5b92e803bfa5` |
| `g11-r2b-to-r2c.diff` | 1981 | `5dfa7a78f567c10377ce9b0b2a3e0db2110e8c44d02ba20705dfba54f41625d9` |
| `edit_r2c.py` | 1401 | `a99bdc4085ca0f8fd9992c3c6d2a40a6941409f59d449e4a79b49f1c639788ad` |
