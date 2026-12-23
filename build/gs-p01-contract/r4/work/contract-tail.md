## 5. root 결정 요청(r2·r4에서 새로 생긴 것)

r1의 GD-01~GD-22는 `decisions-r1.json`으로 정해졌다. 아래는 r2 작성 중 새로 드러난 결정이다. **GD-23·GD-11a는 `decisions-r2.json`으로 정해졌고, GD-22a는 MG10·MG11만 필수로 정해졌다.** 나머지(GD-08a·09a·10a·15a·24~27, GD-22a의 남은 10개)와 r4의 GD-22b(MG9)는 판정 대기다. 표의 "권고" 열은 r2 그대로 두고, 정해진 행은 "판정"을 앞에 적었다.

| ID | 단위 | 결정 | 선택지 | 권고 |
| --- | --- | --- | --- | --- |
| GD-23 | a | 범위·데이터 종류 변경(T·D) 뒤 도착하는 이전 문맥의 명령 응답 | A T·D에서 명령 nonce 교체로 적용 안 함 / B 현행(같은 세대·nonce라 적용) | **판정 A(R2).** G2B E2·E3 × ECR × T·D 6행의 oracle이 닫혔다(단위 a C-G3b) |
| GD-08a | c | 결과 영역 수명 방식 | LT-A 시작 때 비움 / **LT-B 완료 기준** / LT-B′ 절전 연쇄 제외 / LT-C 비우지 않음(불가) | LT-B. LT-A는 같은 callback 안의 `_drain_power` 연쇄가 방금 쓴 결과를 지운다. success 비움은 `done` 앞 두 번째 alive guard 안에서 한다(QTIMER guard는 done 뒤 두 줄만 감쌈) |
| GD-09a | c | 삭제 α의 변형 | **α-M** worker가 모두 잡고 같은 `Task.SAFE_CODES` 규칙으로 code를 정한 뒤 재조회 / α-R 두 code 밖은 재전파 | α-M. α-R은 intent 기록 뒤 F1에서 대기 목록이 오래된 채 남는다 |
| GD-10a | c | 재시도 결과(`_retry_done`)도 결과 영역에 | **포함**(단일 helper의 자연 결과, +4행) / 삭제만(호출처별 helper 필요) | 포함. g05 계약 `:454`가 사용자 삭제·재시도 결과를 같은 규칙으로 묶음 |
| GD-11a | c | 녹음 시작 결과(STARTED)의 warning(**판정 (b) + I2 명시 예외, R2**) | (a) `_announce`로 통일 / **(b) 결과 영역과 warning에 직접** / (c) `_announce` + 시작 때 `_alert_text=None` | (b). 시작 성공은 alert 원천이 끝나는 시점이고 `_alert_text`는 지워지지 않으므로, (a)는 이전 녹음의 alert를 무기한 남김 |
| GD-15a | b | busy 중 재개로 epoch가 바뀔 때 captured | (a) 마지막 표시 합계를 하한으로 이어받음 / (b) 문구 동결 / 현행(0.00으로 감소) | (a). 정해지면 L14 1행을 더함 |
| GD-24 | b | 선택 때 AI 패널 처리 | **AP-1** `ai_bridge.selection`은 slot에서 동기+호출 지점 guard, details만 비동기 / AP-2 패널도 결과까지 대기 | AP-1. AP-2는 선택 직후 패널을 쓰는 기존 시험 다수에 대기 조건이 필요함(`test_recovery_ui.py:675-703`, `test_blocked_reason_ui.py:782-799` 등) |
| GD-25 | b | 선택 실패 때 이전 AI 내용 | P-a 비활성+유지(DIRECTORY_ONLY 선례) / **P-b 비활성+초기화**(`_delete_result` 선례) | P-b. 실패한 `content.load`가 `session_id`만 새 id로 바꿔 두기 때문. 초기화 대상 위젯(전사 표, 요약, versions 콤보)을 명시. 같은 선택 재읽기 실패는 비활성+유지 |
| GD-26 | b | `_tick` 순서 보장 방식 | **순서 변경 + 안전 집합 격리 + R6-XO 1행** / ai_bridge.tick만 Exception 전체 격리 | 순서 변경. AI 실패가 녹음 표시를 가리지 않는다는 불변식을 구조로 지킴(eval 구현 참고 6) |
| GD-27 | b | `tests/ui/test_track_health_ui.py:292-300`(선택 직후 details 캡처)의 대기 조정 | GS-P01b 소유 범위에 넣음 / details 비동기를 건강 상세 경로와 분리 | 넣음(최소 대기만, 기대 의미 불변) |
| GD-22b(r4 새) | a | MG9(T·D nonce 교체 제거, C-G3b의 유일한 검출 변이)를 필수로 올릴지 | 선택 유지 / 필수(29) | GD-23 A도 GD-10·GD-11처럼 root가 정한 제품 변경이므로 GD-22a와 같은 논리로 필수를 권한다(pB 관찰). 동작은 G2B 6행으로 이미 고정된다 |
| GD-22a | b·c | 권고 추가 필수 변이 | b: M17~M24 8개, c: MG10·MG11·MO-12·MLT-1 4개 | **판정(R2): MG10·MG11 필수 → GS-P01 필수 28.** 남은 10개(M17~M24, MO-12, MLT-1)를 모두 채택하면 38이다. 단위 a의 MG9(C-G3b 검출)는 선택으로 두었다 |

## 6. 범위 밖 관찰(r1 OBS-2~7의 갱신)

| ID | 관찰 | r3 처리 |
| --- | --- | --- |
| OBS-1 | busy 고착 | **S1로 판정되어 GS-P01-OBS1-FIX로 분리**(`severity-decision.json` `da070656…`, 재현 REPRODUCED). GS-P01b는 선행으로 참조하고, 뺀 변이·행은 RV-01 대응표(단위 b b.0)로 추적 |
| OBS-2 | 장치 alert의 tick 재주장 | 단위 c C-O9 사실 기록 |
| OBS-3 | `content.load`·`ai_bridge.tick` 선대입 | decisions scope는 OBS-3·4를 ai_bridge(G11b) 관찰로 귀속했다. content 부분(`content.py:311`)을 G-P12c 범위로 넓히거나 새 관찰 행으로 두자는 것은 eval R2 권고이며 root 채택 기록은 없다(참고) |
| OBS-4 | ai_bridge의 StateConflict 한정 매핑 | decisions scope: G11b 관찰 |
| OBS-5 | G02B ⑤⑥⑦ | 별도 S3 관찰(GD-05) |
| OBS-6 | 저장 실패 INTERRUPTED 때 정지 비활성 | 미재현. OBS1-FIX의 fail-open 정지 원칙과 함께 그 단위가 판단 |
| OBS-7 | closeEvent의 `recorder.close` 예외 | decisions scope: QTIMER에 붙이지 않음. 별도 관찰 |
| OBS-8(r3 새) | 목록 조회 실패로 선택이 사라질 때 details가 이전 세션 내용으로 남음 | `_render_sessions`에서 `list_sessions`가 실패하면 목록이 비고 선택이 사라진다(fb6c500 `main.py:701-705`·`:731-734`). 그런데 `_session_selected`는 None에서 바로 return한다(`:756-757`). 그래서 details·AI 패널이 이전 선택의 내용을 그대로 보인다(정적 읽기, 실행 미확인). I3(조회 실패를 허용으로 처리하지 않음)와 C-R2의 "이전 세션 내용 없음" 취지에 닿지만, r3는 행·조항을 더하지 않고 기록만 한다. GS-P01b 범위에 넣을지는 root가 정한다 |
| (r2 새) | warning label의 접근성 이름 "경고 및 처리 결과"가 새 결과 영역과 의미 겹침 | G-P12 접근성과 조율(단위 c 구현 때) |

## 7. 미검증·한계

- 이 계약의 사실은 정적 읽기, 재감사·OBS-1 재현 기록, r2·r3 조사에 근거한다. 이 세션이 r2·r3에서 실행한 것은 분모 열거·조립 스크립트뿐이다. 제품 시험·probe·변이 실행은 0이다.
- Qt의 같은 priority FIFO, pool 소멸 대기, `_tick` 순서를 바꿔도 의미가 같은지, 같은 key 안에서 previous가 바뀌지 않는지, AP-2에서 기존 시험이 실제로 실패하는지는 실행으로 확인하지 않았다.
- QTIMER `4d7b297`은 이제 main이다. 이 계약의 행은 fb6c500 기준이고, 이동은 머리말 표를 따른다.
- RV-01 대응은 OBS1-FIX 사례 문서의 행·변이 이름과 결과 표를 읽어 맞춘 것이다. OBS1-FIX 자체를 검토하지 않았다.
- GD-23 A에서 key 상태가 다음 view의 provider 사실로 보이는지는 확인하지 않았다(단위 a).
- 신규 행의 실행 시간·메모리는 재지 않았다(eval R9). 모듈 60초 이하, 동시 프로세스 2개 이하를 수락 기준으로 둔다.
