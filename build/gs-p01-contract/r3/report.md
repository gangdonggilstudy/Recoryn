DRAFT_READY

# GS-P01-CONTRACT-R3 작성 보고

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: root r12. 입력은 pA 비작성자 검토 `r2-review-pa/report.md` `5e045f20…`(ACCEPTABLE, S3 2)와 root 판정 R2 `decisions-r2.json` `cc12dc1f…`이다.
- 자기 최종 승인은 하지 않았다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- r1·r2 파일은 고치지 않았다.

## 1. 반영 요약(상세는 response.md)

- **GD-23 A.** T·D에서 명령 nonce를 교체한다(C-G3b). G2B E2·E3 × ECR × T·D 6행의 oracle을 닫았다(늦은 응답 적용 0). 검출 변이 MG9는 선택에 두었다. 부수 결과 두 가지를 기록했다: 철회 저장 알림 생략(기존 성질), E3 key 결과 비표시.
- **GD-22a.** MG10·MG11을 필수로 올렸다. GS-P01 필수는 28(a 6, b 11, c 11)이고, OBS1-FIX 대응 3은 따로 추적한다. 남은 권고 후보는 10개다.
- **RV-01.** 단위 b b.0에 대응표를 넣었다(M1→X7, M2→X4·X5, M9→X1·X2, Q5→OB-01·OB-05, Q6→OB-01·OB-02). 대응이 덮지 않는 3부분(Q5-P, R1 예외 종류 축, R1c)은 기록만 했다.
- **RV-02.** contract §2.1에 영수증 전제와 fixture 범위 여섯 문장과 분류 집계를 넣었다.
  - 기본은 행마다 새 창 + 새 Library + READY 단언이다.
  - 공유 창은 b D=N T1 주입 28행에서만 허용하고, 그때 `audit()`을 쓴다.
  - 예외 행은 b 10행과 c 2행이다.
  - 단위 a에는 해당하지 않는다.
  - Q1S의 손상 방식을 세션 데이터 손상으로 정했다. Q4 순서 단언은 선택 읽기 task 사이로 좁혔다.
- **GD-11a.** §2에 I2 명시 예외 문단을 넣었다. C-O5를 판정 (b)로 바꾸고 S1 STARTED 기대를 더했다.
- **갱신.** QTIMER가 main에 공개됐다(`4d7b297`). 행 번호는 fb6c500 기준으로 두고 행 대응표를 붙였다. OBS-1 재현 report hash 두 값과 OBS1-FIX REVIEW_READY도 반영했다.
- **새 관찰 OBS-8.** 목록 조회가 실패해 선택이 사라지면 details에 이전 세션 내용이 남는다. 행은 더하지 않았고 root 판단으로 넘겼다.
- **분모·ID.** r2와 같은 465행이다(a 276, b 120, c 69). `case-ids-r3.json`은 r2 `case-ids-r2.json`과 byte 단위로 같다(`04c24b88…`).

## 2. 직접 확인한 것(원문 행)

- **privacy.py**(fb6c500 = 4d7b297): `_changed`의 nonce 교체(`:1175`), `_action`(`:1681`), 응답 검사(`:1546-1550`), 제안 재검사(`:1565-1570`), 철회 알림(`:1587-1603`)
- **main.py**(fb6c500)
  - `_alert_text`(`:162`·`:1457`), `_announce` 조건(`:1189`), STARTED(`:561`)
  - 생성자 `initially_verified`(`:170-172`), 전원 사건 무효화(`:422-427`)
  - `_render_sessions` 실패·선택 소실(`:701-705`·`:731-734`), `_session_selected` None return(`:756-757`)
  - inspection_error 분기(`:758-763`)
- **library.py**(fb6c500): `_require_history` 호출 지점(`:1121`·`:1250`·`:1304`·`:1370`·`:1403`·`:3357`·`:3398`·`:3831`), `list_sessions`→`sessions_page`(`:1418`), `get_session`(`:1284-1291`, 직접 요구 없음), 생성자 fresh 감사(`:384-386`), `_health_input`의 HISTORY_UNAVAILABLE
- **QTIMER 공개:** `git diff -U0 fb6c500 4d7b297` hunk 4개, `main`·`origin/main` = `4d7b297`, fleet PUSH 행(18:55:17Z)
- **OBS1-FIX:** `case-space.md` 58~67행, 96~103행, 140~147행(`72ce1eb3…`), `report.md` `48f9a320…`

## 3. 하위 에이전트(D07, 동시 1개씩, 실행 전 메모리 확인)

- **RV-02 정적 조사 1개.** 결과는 `research/rv02-receipt.md`(DONE)다. 실행 전 RAM 13.7 GB, 커밋 여유 5.1 GB였다. 핵심 주장은 원문으로 다시 확인했다.
  - Q1S 결함 후보를 받아들였다.
  - Q1S 집계는 "설계 확인"에서 "직접 요구"로 옮겼다(b 102/16).
- **r3 변경분 사실 대조 1개.** 결과는 `factcheck.md`이고, 수정 전 hash 기준으로 `MISMATCH 2 / NOT_FOUND 1 / OVERSTATED 1 / MATCH 62`였다. 실행 전 RAM 12.4 GB, 커밋 여유 9.1 GB였다.
  - 4건 모두 원문으로 확인했다. 3건은 고쳤다: 철회 알림 범위 `:1587-1603`, `:731-734`, Q5-P 문언 완화.
  - 나머지 NOT_FOUND 1건(report.md 부재)은 이 파일로 해소했다.
  - 그 에이전트가 남긴 주의도 반영했다: Q1S 손상이 inventory `inspection_error`를 만들면 기대가 달라진다.
  - 수정 뒤의 재대조는 하지 않았다.
- 하위 에이전트는 비작성자 검토자가 아니다. 쓰기는 각자 지정 파일 하나였다.

## 4. 실행한 것과 하지 않은 것

- **실행:** `case_ids_r3.py`(ID 열거·선언 분모·중복 0 assert)와 `assemble_r3.py`(조각 조립, LF·UTF-8 확인)뿐이다.
- **하지 않음**
  - pytest·probe·변이 실행
  - 제품·시험·docs·배정표 수정
  - Git 쓰기(읽기만 했다)
  - 자동 메모리 쓰기, 네트워크
- `git status --short`는 시작 때와 같다(다른 세션의 미추적 4파일만 있음).

## 5. 남은 것

- **root 판정 대기:** GD-08a·09a·10a·15a·24·25·26·27, GD-22a의 남은 10개, OBS-8 처리
- **미검증:** GD-23 A에서 key 상태가 다음 view에 보이는지, Q1S 세션 데이터 손상의 실제 실패 형, b 112행을 행마다 새 창으로 돌릴 때 모듈 60초 예산
- **다음 게이트:** 비작성자 재확인(pA 또는 다른 세션)과 root 판정

## 6. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 44407 | `4b68917371f6eafe72312a07f7d95c99234593b38dc71ae0e550c6c6fdb6a9f6` |
| `cases.md` | 19800 | `a5528e8b4772374fd1fdc8cb64ccfc6dfea15cdc79ac8747607faa0a6b5c7daf` |
| `response.md` | 7241 | `741eaf79d966764659af0f9d55779d2c00f35fa5262e820f6a2f0f3b3d19ac3a` |
| `factcheck.md` | 15433 | `65ae21abb09683164d281b7c0f412460f676c85b382ec20ed762510eba32a202` |
| `research/rv02-receipt.md` | 41840 | `eeba44e194ae85bba724b4a8c026be37b721cb07b749684be845c7192ebd15f6` |
| `work/case-ids-r3.json` | 15822 | `04c24b88b2d84f7fbba64e5a3d36b236ed10ed967c95996b23ff68fa2a00ddb0` |
| `work/case_ids_r3.py` | 6698 | `27140d9380d128a41a632dd008badb365eceeb3759ea4e752747742fd771c4c0` |
| `work/assemble_r3.py` | 1245 | `16b797fe78aeeb2285714e0774e72a28691eed4bbe701bac57a5f1f8585749ce` |
| `work/edits-r3.json` | 35062 | `cb8447ace3ec4fef9cf9698d3a2a42d0bb530a428dfa0ee7af0e5efc1ecc731b` |
| `work/unit-a.md` | 8727 | `ff685aa3ab125b3fdf15f0dfba231650baf09861da1bed08e0b4339a0584fdf3` |
| `work/unit-b.md` | 16887 | `109f6034c0c196bf7786717b3648f5124ee823ecbcbcabf579963785db7538db` |
| `work/unit-c.md` | 12496 | `3078553c6f184c4d1ef45819605592195a0a8e44892968c947892ff332b8d969` |
| `work/contract-head.md` | 14669 | `71c172d57d4fc5d3d077b2817ff7e50bfee28b1ddf035931c377bf6848d947ba` |
| `work/contract-tail.md` | 6745 | `254d234f339476b0b39f36195154a0aabab4334528e28317ec07b2cc301edf78` |
| `work/cases-head.md` | 4257 | `69cf711e80cd3777492ab76810e0f5bcfd754530cad8023bd0b55e51e28d9805` |
