# GS-P01 GUI 상태·경고·안전 선택 — 계약 r2

상태: **초안 r2(DRAFT)**, 제품·시험 코드 변경 0.
- 작성: rcy-claude-p9(w5:p9, D06 Claude 세션). 자기 결과를 최종 승인하지 않는다. 같은 모델 사이의 작업이며 인간 전문가나 실장비 검증을 대체하지 않는다(D06 예외).
- 배정: r6b GS-P01-CONTRACT-R2. r7 재개 뒤 OBS-1 분리 지시를 반영했다.
- r1 파일(`build/gs-p01-contract/contract-draft.md`·`cases-draft.md`)은 고치지 않았다.
- 경우의 수는 [cases.md](cases.md), 평가 발견별 대응은 [response.md](response.md)에 있다.

입력:

- root 판정 `build/gs-p01-contract/decisions-r1.json` raw `512c4d517271464c5779d41affe0a8f98720160a129d6afc9e25f7a9a9c13495`(GD 18건 권고 채택, GD-10·11·21·22 변경, F1~F8 구현 전 수정)
- 독립 평가 `build/gs-p01-contract/root-eval/eval.md` raw `71b7e3acd6d3edace4c2746e84c148a94e82976278699348fbb13ac2def82c30`(AGREE 18 / DISAGREE 4 / 사실 오류 8, 범위 위험 R1~R9)
- OBS-1 판정 `build/gs-p01-obs1/severity-decision.json` `da070656…`(S1, 별도 단위 GS-P01-OBS1-FIX)와 p8 재현 `build/gs-p01-obs1/report.md` `0e8b8803…`(REPRODUCED)
- r1 근거(재감사 `414ae1d9…`, 계획 P01·§5, 배정표 543행 GS APPROVED ②)와 r1 조사 3개
- 같은 세션 하위 에이전트 2개의 r2 정적 조사 `r2/research/unit-b.md`·`unit-c.md`. 핵심 사실은 내가 원문 행으로 다시 확인했다(report.md "직접 확인한 것").

기준: main `fb6c500`(TEST-G16S-AUDIT-01 공개). `cf1e561..fb6c500`의 src 차이는 0이라 아래 HEAD 행은 두 commit에서 같다. main.py 단위는 PRIV-QTIMER-S3 공개 후보 `4d7b297`(task 브랜치, parent fb6c500) 위에서 행을 다시 고정한다. 이동은 HEAD 475~1481행 +3, 1488행 이후 +7이며, 이 값은 조사와 직접 diff로 확인했다.

## 1. 판정 반영표

| GD | 판정 | r2 반영 |
| --- | --- | --- |
| GD-01~07 | 권고 채택 | 단위 a. GD-03 조건: key 저장 오류도 지운다(E3 행). GD-06 조건: L≥3 미검증 명시 + 고정 seed 상태열 8행 |
| GD-08 | 권고 채택(조건) | 단위 c C-O7 결과 영역 수명. 방식은 새 결정 GD-08a(권고 LT-B) |
| GD-09 | 권고 채택(조건) | 단위 c C-O4: 두 닫힌 code만 정확 일치, 나머지는 Task 규칙 유지(F5). 변형은 GD-09a(권고 α-M). `tasks.py`는 계획 R2-O1 행의 범위에 들어 있지만(F3) 바꾸지 않는다 |
| GD-10 | **변경: 제품 변경** | 단위 c C-O6: 장치 alert 중에도 삭제 결과를 결과 영역에 쓴다. 재시도 결과 포함은 GD-10a |
| GD-11 | **변경: S1** | 단위 c C-O5: 작업 결과 경로 6곳(내보내기 포함)을 결과 영역으로. 전원 알림·즉시 안내는 범위 밖(C-O8). 녹음 시작 결과는 GD-11a |
| GD-12 | 권고 채택 | 단위 c C-O9 |
| GD-13 | 권고 채택 | 단위 b: GS-P01은 main.py 호출 지점 격리·패널 초기화만. read model은 main.py 안에 두고 추출은 P10(eval 근거). 근거 문구 정정(F2) |
| GD-14 | 권고 채택 | 정지 허용 방향(C-A)은 OBS1-FIX 수정 원칙(stop/pause fail-open)과 같다. 다만 r1 C-A는 재개를 비활성으로 두었고 pause_button은 일시정지·재개 토글이라 PAUSED에서 두 원칙이 갈릴 수 있다. `_update_controls` 계약은 OBS1-FIX가 정한다 |
| GD-15 | 권고 채택(조건) | 단위 b C-L: 캐시 key (session_id, epochs), L11 의미, L13. busy 중 재개 epoch 변경은 GD-15a |
| GD-16 | 권고 채택 | 단위 b C-R6·C-R9 |
| GD-17 | 권고 채택(조건) | 단위 b C-R1~C-R1d: `_inventory_pool`(직렬·shutdown 대기)·합치기, 대기 표시, 닫기·파괴 guard, 명시 상세 우선. 근거를 계획 R2-O2 행으로 고침 |
| GD-18 | 권고 채택 | 단위 b C-R8 |
| GD-19 | 권고 채택 → **OBS-1 S1 분리로 대체** | Q6 재현은 p8이 수행해 REPRODUCED. root가 S1로 판정하고 GS-P01-OBS1-FIX로 분리. 단위 b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)과 Q6 2행 제외. 귀속은 OBS1-FIX 계약과 root가 정함 |
| GD-20 | 권고 채택 | 단위 b C16P·C16W, (b)는 `test_recovery_ui.py:432` 대응 |
| GD-21 | **변경: 3단위** | a privacy(독립), b 안전 읽기, c 경고 slot. 순서 PRIV-QTIMER-S3 → OBS1-FIX → b → c. 경우의 수 문서도 단위별 |
| GD-22 | **변경: 필수 29** | 29개 중 M1·M2·M9는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠져 GS-P01 필수에서 뺐다. OBS1-FIX 필수로 넘길지는 root 확인. GS-P01 3단위 필수는 26(a 6, b 11, c 9). 권고 추가 후보 12개(b·c)는 GD-22a |

## 2. 공통 불변식

r1과 같다(I1 화면 문구는 권한을 만들지 않음, I2 alert 우선과 결과 별도 표시, I3 조회 실패를 허용으로 처리하지 않음, I4 정지 요청을 막지 않음, I5 저장소 불변, I6 닫힌 code, I7 늦은 결과 미적용, I8 GUI thread 새 열거 금지). 근거 정정은 다음 두 가지다.

- I5의 근거는 `main.py:776-777` 주석과 계획 R2-O2 행의 "손상 이력을 허용으로 처리하면 안 된다"다.
- I4는 OBS1-FIX의 fail-open 정지 원칙이 구현한다.

## 3. 단위·파일·순서

| 단위 | 실패 계약 | 제품 | 시험·문서(새 파일) | 선행·직렬 |
| --- | --- | --- | --- | --- |
| GS-P01a 동의 패널 status | G02B-01 ①~④ | `src/recoryn/ui/privacy.py` | `tests/ui/test_gsp01a_consent_status_ui.py`, `docs/testing/gs-p01a-consent-status-cases.md` | main.py 직렬과 독립. privacy.py의 GS-P04b와 순서는 배정 때 정함(eval R6) |
| GS-P01-OBS1-FIX(별도 우선 단위, 작성 p8) | OBS-1 busy 고착(S1) | `src/recoryn/ui/main.py`(`operation()`·`_update_controls()`) | 그 단위 계약이 정함 | PRIV-QTIMER-S3 공개 뒤 |
| GS-P01b 안전 읽기 | R2-O2, G01BR-12, G01BR-16(c) | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01b_safe_reads_ui.py`, `docs/testing/gs-p01b-safe-reads-cases.md`. 기존 `tests/ui/test_track_health_ui.py` 최소 조정은 GD-27 | OBS1-FIX 공개 뒤. content 패널 API는 G-P12c와 순서 고정 또는 API 동결(eval R2) |
| GS-P01c 경고 slot | R2-O1, G05R-07, GD-10·GD-11 | `src/recoryn/ui/main.py` | `tests/ui/test_gsp01c_warning_slot_ui.py`, `docs/testing/gs-p01c-warning-slot-cases.md` | GS-P01b 공개 뒤(삭제 실패 재조회가 OBS1-FIX의 `_update_controls` 안전화와 b의 C-R9에 기댐) |

- **공통 조건**
  - 각 main.py 단위는 앞 단위 공개 tree에서 행을 다시 고정한다.
  - 그 다음은 G-P16b → P10 순서다.
- **공개 시점**
  - 공개는 U2 뒤다. U2 공개 tree에서 X1·X2 예외 형, `.tmp-` fixture, `delete_session`·`pending_deletions` 사실을 다시 확인한다(eval R4).
  - 배정표 manifest 행도 U2 뒤에 쓴다.
- **바꾸지 않는 파일:** `ui/tasks.py`(GD-09), `ui/content.py`·`ui/ai_bridge.py`(GD-13·GD-18), `app/desktop.py`(GD-12), U2 동결 파일 전부.
- **선행 상태(F6)**
  - PRIV-QTIMER-S3는 r1 작성 때 "미배정"이었다.
  - 지금은 검토가 닫혔고(pB ACCEPTABLE, p8 문서 R2 ACCEPTABLE), 공개 후보 `4d7b297`(parent fb6c500, 4파일)이 task 브랜치에 있다(fleet 352행).
