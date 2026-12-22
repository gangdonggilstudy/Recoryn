DRAFT_READY

# GS-P01-CONTRACT-R2 작성 보고

- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션)
- 배정: r6b GS-P01-CONTRACT-R2. r7 재개 지시와 OBS-1 분리 지시(GS-P01-OBS1-FIX)를 반영했다.
- 자기 최종 승인은 하지 않았다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).

## 1. 산출

| 파일 | 내용 |
| --- | --- |
| `contract.md` | 판정 반영표, 공통 불변식, 단위·파일·순서, 단위 a·b·c의 현재 사실과 계약, 새 결정 요청 11건, 범위 밖 관찰, 미검증 |
| `cases.md` | 합계 465(a 276, b 120, c 69), 공통 oracle 규약, 변이 합계, 단위별 경우의 수 절(목표 문서 3개) |
| `response.md` | eval F1~F8, GD 조건·변경, 분모 재계산, 범위 위험 R1~R9 대응 |
| `factcheck.md` | 같은 세션 하위 에이전트의 원문 대조 결과(작성자 쪽 점검이며 독립 검토가 아님) |
| `work/` | 단위 조각(unit-a·b·c, contract-head·tail, cases-head), 조립 `assemble_r2.py`, 분모 열거 `case_ids_r2.py` → `case-ids-r2.json` |
| `research/` | 하위 에이전트 정적 조사 unit-b.md·unit-c.md(작성 근거, 계약 아님) |

hash는 §7에 있다. r1 파일(`contract-draft.md`·`cases-draft.md`·`report.md`·research·work)은 고치지 않았다.

## 2. 반영 요약

- **eval 사실 오류 F1~F8:** 모두 FIXED로 주장한다(response.md §1). 핵심은 다음과 같다.
  - F1: refresh 뒤 오류 기대를 "지워짐"으로 바꿨다.
  - F4: C-R1 oracle을 직접 호출 0으로 좁히고 잔여 GUI 읽기 G1~G8을 명시했다.
  - F5: 두 닫힌 code만 정확 일치로 매핑하고, C-O4b와 K1×F2 2행을 더했다.
  - F7: 직렬 pool로 비동기 C→B를 제외하고, 동기 C 경로 Q4S 2행을 더했다.
  - F8: C-R9를 더했다.
- **root 변경 GD-10·11·21·22:**
  - GD-10은 C-O6 제품 변경이다.
  - GD-11은 S1 작업 결과 경로 6곳이다.
  - GD-21은 3단위로 나누고 문서·시험도 단위별로 했다.
  - GD-22: 필수 29 중 M1·M2·M9는 OBS1-FIX 소관이다. 그래서 GS-P01 필수는 26이다.
- **OBS-1:** 자리표시 '[OBS-1 재현 결과 대기]'는 r2 어디에도 두지 않았다. 사실로 채운 내용은 다음과 같다.
  - p8 재현 REPRODUCED 10/10, root S1 판정 `da070656…`
  - 별도 단위 GS-P01-OBS1-FIX(작성 p8)
- **GS-P01b에서 뺀 것과 바꾼 것**
  - R1·R1c 20행, Q6 2행, C-R3, M1·M2·M9를 뺐다.
  - Q5 2행(실패 상태에서 정지 클릭)도 뺐다. 정지가 `operation()`→`_update_controls()`를 지나는 OBS-1 경로 그 자체라서이며, 작성자 판단이므로 root가 확인한다.
  - 이 행·변이를 OBS1-FIX의 회귀 행·필수 변이로 쓸지는 판정 파일에 없다. 그 단위 계약과 root가 정한다.
  - GS-P01b의 선행으로 OBS1-FIX를 참조한다(contract §3·b.0).
  - 단위 c의 선행 근거도 OBS1-FIX와 b C-R9로 바꿨다.

## 3. root 결정 요청(새 11건, contract §5)

| ID | 단위 | 권고 |
| --- | --- | --- |
| GD-23 | a | T·D 변경 때 명령 nonce 교체 A |
| GD-08a | c | 결과 영역 수명 LT-B |
| GD-09a | c | 삭제 α-M |
| GD-10a | c | 재시도 결과 포함 |
| GD-11a | c | STARTED 직접 쓰기 (b) |
| GD-15a | b | busy 중 재개 captured 하한 (a), L14 |
| GD-24 | b | AI 패널 AP-1 |
| GD-25 | b | 실패 시 이전 AI 내용 P-b(초기화) |
| GD-26 | b | `_tick` 순서 변경 + R6-XO |
| GD-27 | b | `test_track_health_ui.py` 최소 대기 조정을 GS-P01b 범위에 |
| GD-22a | a·b·c | 권고 추가 필수 변이 12개(채택 시 38) |

또 root가 확인할 것:
- M1·M2·M9를 OBS1-FIX 필수로 넘길지
- Q5를 b에서 뺀 판단
- R1·R1c·Q5·Q6 행의 OBS1-FIX 귀속

## 4. 직접 확인한 것(원문 행)

- main.py(fb6c500)
  - `_inventory_pool` max 1(`:164-165`), shutdown `waitForDone`(`:1491`)
  - 건강 대기 문구(`:818`), 동기 선택 분기(`:758-770`)
  - `refresh_sessions` → `_render_sessions`(`:600-616`)
  - `operation()`(`:454-484`), `_alert_text` 대입 1곳(`:1457`)·초기화 0
  - `recover_selected`(`:859-866`), `_retry_done`의 `_announce`(`:1293`)
- desktop.py: epochs 표현(`:88`), `CAPTURE_ACK_PENDING`(`:296`)
- privacy.py: `_action`의 오류 지움(`:1682`), `_refresh`(`:1514`) 호출처 0
- QTIMER 후보 `4d7b297`: success guard는 `done(result)` 뒤 두 줄만 감싼다. 행 이동은 +3/+7이다.
- OBS-1 판정·재현 파일 내용(위 hash)

## 5. 하위 에이전트 사용(D07, 동시 2개 이하)

- 정적 조사 2개: `research/unit-c.md`, `research/unit-b.md`. 결론 가운데 계약에 넣은 사실은 §4처럼 원문으로 다시 확인했다. 조사의 "추론" 표시 항목은 계약에서도 추론·미검증으로 적었다.
  - 예: Qt 같은 priority FIFO, `_tick` 순서 의미 동치, 같은 key previous 불변
- 사실 대조 1개: `factcheck.md`. 하위 에이전트는 비작성자 검토자가 아니다.
  - 집계는 `MISMATCH 5 / NOT_FOUND 1 / OVERSTATED 4 / MATCH 62`이고, 수정 전 hash 기준이다.
  - 10개 항목 모두 내가 원문으로 다시 확인했다. 9개는 고쳤고, 기록은 `work/apply_factcheck_r2.py` → `work/factcheck-fixes-r2.json`(30 edits)이다. 나머지 1개(NOT_FOUND, report.md 부재)는 이 파일로 해소했다.
  - L13·M17: epoch id가 시작·재개마다 새 uuid4라(`recording.py:264`) session_id만 뺀 변이는 동치다. 그래서 M17을 "key 비교 제거"로 다시 정의했다.
  - Task code 규칙: ①의 `.code`도 SAFE_CODES 안일 때만 남고, ②가 ①을 덮어쓴다는 점을 계약에 넣었다.
  - privacy `:1555`: 명령 응답 오류만 받는다(view 응답은 `:1545`에서 끝남).
  - 삭제 결과 문장을 좁혔다. 재시도 결과는 `deletion_status`(`:1195`·`:1221`)에 남는다.
  - 표기 정정: GD-22a 단위는 b·c이고, G05 표기는 alert{A0, A1}다.
  - 단정을 낮춤: OBS1-FIX 귀속, GD-14 C-A와 OBS1 원칙의 PAUSED 차이, OBS-3 content 부분은 root 채택 기록이 없는 eval 권고라는 점.
  - 수정 뒤의 재대조는 하위 에이전트로 다시 돌리지 않았다. 수정한 문장만 원문 행으로 직접 확인했다.
- 모두 쓰기 범위는 지정 파일 하나였고, Git·시험·네트워크 조작은 없었다.

## 6. 실행한 것과 하지 않은 것

- 실행: `case_ids_r2.py`(ID 열거·선언 분모 assert·중복 0)와 `assemble_r2.py`(조각 조립, LF·UTF-8 확인)뿐이다. 둘 다 `.venv` Python `-I`로 실행했다.
- 하지 않음
  - pytest·probe·변이 실행, 제품·시험·docs·배정표 수정
  - Git 쓰기, 자동 메모리 쓰기, 네트워크 호출
- `git status --short`는 시작 때와 같다(다른 세션의 미추적 4파일만 있음).

## 7. hash(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
| `contract.md` | 32291 | `597cc36de6de5e63d2080a7a87bdfead07ba8daf961ce7ba4c8f4a3aa79e7813` |
| `cases.md` | 16336 | `ece0b701cce99ef2fe414b253e6ce4731bc2d82a0be7ce1d219bdaec1aa0971f` |
| `response.md` | 8838 | `c5d1ea7dd59315f837865260a01f8ece34265ef4346cf1ad069c58af07df1c93` |
| `factcheck.md` | 20936 | `32304231c809b7812fc8a41f613165524ee8e6bd718c8bed1d9668a91eb6fa34` |
| `research/unit-b.md` | 46633 | `f743531e2c8ae451baf743daa458309a7c7cedeb75543088e48323dffdf9518b` |
| `research/unit-c.md` | 46236 | `58335d3850a38f6fef44a3faf3f8060cf617bb8ff2686bb09205fc0fd3602de4` |
| `work/unit-a.md` | 6889 | `959825885c42ec67372d2ed44953e19aac0d962299860bc8c9063ee13e273596` |
| `work/unit-b.md` | 13943 | `8ae4b915ebbeb2c3bec35971d30802509380f925ee214f8bb14c1df0bcb1f102` |
| `work/unit-c.md` | 11159 | `092d630af184a9b66b9d365d147810e3d62d1da5bed225244ac63eb06ee54553` |
| `work/contract-head.md` | 7137 | `6f9be4a420e276a59263c4984c1a012cb4d4fc29a56c6f48ea8e547cf42970e4` |
| `work/contract-tail.md` | 5299 | `af622e58f27391b5437a58cbb54eb809f5382de24f42935928a30123c222022c` |
| `work/cases-head.md` | 3774 | `9d283dfcaebde1e108c95a2c235fa74ae763664fc959fb2d3bbb1cd468f1c6e3` |
| `work/assemble_r2.py` | 1245 | `31cc4bfc80133718a9fe417e947f822fb959d85f6eaf393dabee9f07a828aa1a` |
| `work/case_ids_r2.py` | 6698 | `27140d9380d128a41a632dd008badb365eceeb3759ea4e752747742fd771c4c0` |
| `work/case-ids-r2.json` | 15822 | `04c24b88b2d84f7fbba64e5a3d36b236ed10ed967c95996b23ff68fa2a00ddb0` |
| `work/apply_factcheck_r2.py` | 9658 | `db833fc219f42b994d76d6fadae9768d196487582d112b7aeee0a8d160b119f6` |
| `work/factcheck-fixes-r2.json` | 9663 | `0c2c7531b3748661df4284942d534c2b698898a6d04165ac77e3070a7a73daeb` |
| `work/report-body.md` | 6792 | `5dbf0cbb26c46c136d9e05ed55ea9fa73635efeb3b285bfa981ed67282eaaa74` |
| `work/finalize_report.py` | 945 | `730c16607d8760f41c5e57b44867c13f7d079eb11ca875617a4a448f91f6b89f` |
