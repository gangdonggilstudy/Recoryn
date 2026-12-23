# GS-P01a 이어받기 메모(rcy-claude-p9, root r18 (2))

- 이어받은 지점: pA `build/gs-p01a/checkpoint.md`(12075 B, "조사와 설계까지 끝났고 산출물 작성 전"). pA가 만든 산출물은 그 체크포인트 하나뿐이다.
- 이어받은 범위: §6 재개 순서 2단계(정적 확인)부터 끝까지. case-space, 후보 privacy.py, 시험, 사례 문서, 게이트, report.md를 모두 p9가 만든다. pA의 몫은 조사·설계(체크포인트 §1~§5)다.
- BASE: main 4d7b297. `src/recoryn/ui/privacy.py` LF sha256 `186e3cf7…`, 1752줄. fb6c500·cf1e561과 같다.

## 체크포인트 §3-6 정적 확인(p9, BASE 행)

- (a) 생성자는 콤보를 연결한 뒤 `_show_scope(kind)`를 직접 부른다(922행). 콤보 index는 바꾸지 않는다. 다만 `select_session`이 changed일 때 `control.scope.setCurrentIndex(0)`을 부른다(1037행). scope 콤보에 새 `_scope_changed`를 연결하면, 범위가 L에서 S로 돌아갈 때 그것도 호출된다(index가 실제로 바뀔 때만). 그 경우에도 세대가 이미 바뀌었으므로 nonce 교체·오류·캐시 제거는 무해하다. 다만 select_session이 쓰는 status와 순서가 겹친다. 설계에서 status는 select_session이 마지막에 쓰게 한다.
- (b) `invalidate_kind`(305~310행)는 plan 무효화와 revision 증가만 한다. `revoke_pending`(312~330행)은 패널이 만든 grant(`self.granted[kind]`)만 철회한다. 그래서 seed grant로는 MG7(T가 `_changed` 호출)을 grant 유무로 검출할 수 없다. MG7은 T 직후 status("설정 변경 — …" ≠ CHECKING)로 검출한다.
- (c) 데이터 종류 콤보 항목(684~700행 부근): stt는 audio 하나, summary는 transcript·context 둘이다. 그래서 D 사건은 summary에만 있다(case ID와 같음).
- (d) `SETTLEMENT_CONFIRMATION_REQUIRED`는 287행과 448행 두 곳이다. E2 경로의 hop 수는 시험 작성 때 확인한다.

## 진행 기록(p9)

- case-space 봉인: 2026-12-23T00:47:01Z(`case-space.md` `cf128cc1…`). 후보 코드보다 먼저다.
- 후보: `apply_candidate.py`로 BASE LF에 정확 치환. 최종 privacy.py는 `80fc6e40…`이다(ruff format에 맞춰 콤보 연결 한 줄로 재생성. 처음 판 `cd62970d…`와는 형식만 다르다).
- 시험: `test_gsp01a_consent_status_ui.py` 최종 `ac83599c…`(지역 app fixture, ruff check·format PASS).
- 개발 실행(처음 후보, 최종과 형식만 다름): cand-lf 277/277 PASS. base-lf는 277 중 220 FAIL(G2A 168, G2C 10, G2S 8, G2B 34 = 신규 행 BASE FAIL 220). BASE PASS 57은 ID 시험 1과 G2B 56(같은 문맥·기준선·ECR 세대 변경 행)이다.
- G2S 잔여 경로: s202에 pending 중 T·R이 있으나, 뒤이은 T가 캐시를 지워 같은 선택 복귀 때 잔여 NONE이 드러나는 행은 0이다(모델 규칙 계산).
- 중단 1건: 처음 후보로 돌던 CRLF·관련 모듈 묶음을 format 수정 때문에 멈췄다. 고아 프로세스가 0임을 확인했고, tree와 TEMP를 지웠다. 결과는 쓰지 않는다.
- HEAVY 요청: `heavy-request.md`(H1 변이 9, H2 a11y 1254 LF·CRLF).
- 정정(2026-12-23 KST 10:3x): 정적 확인 (a)의 "nonce 교체는 무해하다"는 틀렸다. 대화상자 중 세션이 바뀌면, 확인된 명령(Yes)이 programmatic 범위 되돌리기에서 생긴 nonce 교체 때문에 버려졌다(a11y G12-F 12행, HEAVY v1). 후보 `ba778379…`는 되돌리기 동안 콤보 신호를 막는다.
