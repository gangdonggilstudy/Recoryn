# CHECKPOINT — GS-P01a 구현(p9 이어받음, root r18 (2))

- 이어받은 지점: pA `../checkpoint.md`(조사·설계 끝, 산출 0). 메모는 `takeover-notes.md`에 있다.
- 끝난 것:
  - case-space(`../case-space.md`, 봉인 00:47:01Z)
  - 후보 privacy.py `80fc6e40…`
  - 시험 `ac83599c…`
  - 사례 문서 초안(하위 에이전트, `../candidate/docs/testing/`)
  - 변이 9 정의(`../work/mutants/`)
  - 정적 3종 LF PASS(`../runs/static-lf/`)
  - HEAVY 요청서(`../heavy-request.md`)
- 진행 중: 최종 bytes 게이트 6회(g-cand-lf/crlf, g-base-lf/crlf, g-related-lf/crlf)가 백그라운드에서 순차로 돈다.
- 다음:
  1. 게이트 결과를 확인한다.
  2. 사례 문서 §9·§10.1을 채우고 계약 대비 차이 3개를 처리한다.
  3. report.md를 쓴다. HEAVY(변이 9, a11y 1254)가 남아 있으므로 첫 줄은 BLOCKED이고, 승인 뒤 REVIEW_READY로 바꾼다.
  4. 'HEAVY 요청'을 보고한다.
- 게이트 결과(최종 bytes):
  - 새 모듈: g-cand-lf 277/277, g-cand-crlf 277/277(66초 내외).
  - BASE: g-base-lf·crlf 각 220 FAIL(G2A 168, G2S 8, G2C 10, G2B 34) / 57 PASS.
  - 관련 12모듈 LF: 2517 중 1 FAIL. g-related-crlf는 진행 중이다.
- **충돌 발견:** `tests/ui/test_secret_lifetime_ui.py:869`의 `assert panel._views["stt"] is previous_view`(범위 변경 뒤에도 캐시 유지라는 BASE 동작)가 계약 C-G4(T 때 캐시 무효화)와 정면으로 충돌한다.
  - 결정적이다: BASE PASS, 후보 FAIL(KeyError).
  - 제안: 그 단언 1줄을 `assert "stt" not in panel._views`로 바꾼다(`proposal/tests/ui/test_secret_lifetime_ui.py`). 후보에서 PASS, BASE에서 FAIL이다. 시험 목적(settle이 거부된 새 범위 view를 가리지 않음)은 유지된다.
  - 이 단위는 "기존 시험 파일 불변"이므로 root 결정이 필요하다. 그때까지 report 첫 줄은 BLOCKED다.
- HEAVY 승인을 받았다(변이 9 → a11y LF·CRLF -s). g-related-crlf가 끝나면 `work/run_heavy.py`로 시작한다.
- HEAVY v1 완료(2026-12-23T01:16:10Z~01:29:56Z, 시작 RAM 14.8·커밋 9.7 GB): 변이 9 모두 KILLED, a11y 1254 LF·CRLF 각 12 FAIL(Internal C++ object 0). 결과는 `runs/heavy-v1/`에 보존했다.
- a11y 12 FAIL 원인: `select_session`의 programmatic 범위 되돌리기가 새 `_scope_changed`를 불러 nonce를 바꿨고, 그래서 확인된 명령(G12-F, Yes·세션 변경)이 버려졌다. 수정은 되돌리기 동안 콤보 신호를 막는 것이다. 후보는 `ba778379…`이고, 12노드와 새 모듈 PASS를 확인했다.
- 가벼운 게이트를 재실행 중이다(v2-cand-crlf, v2-related-lf·crlf, static). HEAVY v2 요청은 `heavy-request.md`(변이 10 = 9 + MSB, a11y LF·CRLF)다.
- 남은 root 결정: `test_secret_lifetime_ui.py:869` 단언 1줄(C-G4 충돌).
- v2 가벼운 게이트를 마쳤다: 후보 `ba778379…` 신규 LF·CRLF 277/277, 관련 12모듈 LF·CRLF 각 2516/1(869행 충돌만), 정적 3종 PASS.
- 사례 문서 §3.2·§9·§10을 갱신했다. HEAVY v2 자리표시 1곳이 남았다.
- report.md를 BLOCKED로 썼다(869행 root 결정, HEAVY v2 승인 대기). 다음은 root 답을 받은 뒤 HEAVY v2를 실행하고 §9·report를 갱신하는 것이다.
- root 판정(r?, 2026-12-23):
  - ① 869행 수정 채택: 단위 4파일에 넣었다(`candidate/tests/ui/test_secret_lifetime_ui.py` `29e3282c…`). 실행기는 BASE·후보 tree 모두에 덮어쓴다.
  - ② HEAVY v2 승인
  - ③ 74초 수용(후속 관측)
  - ④ X4 문구는 다음 계약 판에서 고친다.
- v3 가벼운 게이트: 바뀐 노드 BASE LF·CRLF FAIL, 관련 12모듈 LF·CRLF 2517/2517, 정적 3종(3 files) PASS.
- HEAVY v2 시작: 2026-12-23T01:58Z(RAM 13.7·커밋 7.1 GB). 실행 중 다른 시험은 0이다. 끝나면 §9·report를 갱신한다.
- HEAVY v2 완료(2026-12-23T01:58:08Z~02:13:36Z): 변이 10/10 KILLED(MSB 12 = G12-F), a11y 1254 LF·CRLF 0 FAIL, Internal C++ object 0.
- 사례 문서 §8.2·§9·§10.2를 확정했다(`d147db49…`, 자리표시 0).
- report.md를 REVIEW_READY로 썼다(`809768af…`). proposal/은 후보로 옮긴 뒤 지웠다. 이 단위의 작성 작업은 끝났고, 비작성자 검토를 기다린다.
