# FIX-R17 U2P-R-12 적대적 안전 검토(하위 에이전트 C, pA 전사, 승인 아님)

**전사 경위.** 하네스가 하위 에이전트의 .md 작성을 막았다. 그래서 pA가 2026-12-23 최종 보고 원문의 요점을 옮겼다.
- 원문 자료는 `findings.json`(발견 5, 관찰 4), probe `test_r17_safety_probes.py`(28개, 최종 PASS), `evidence/`, `junit-*.xml`, `run-*.log`다.
- 대상은 R17 후보 `_library_db.py` `865e0cba…`(r17c)다. 이후 pA가 아래 처치를 반영했다.

| ID | 심각도 | 내용 | pA 처치 |
|---|---|---|---|
| SR17-01 | S2 | `_close_native`가 RW slot을 idle R보다 먼저 닫아 WAL이 checkpoint되지 않는다. 정상 재열기에는 손실이 없다 | idle을 먼저 닫는다. RP-E04, 변이 MS4 |
| SR17-02 | S3 | raw 노출 loan의 미완 cursor가 snapshot을 고정한 채 retain된다. 제품 형태(frame_local)는 무해했다 | `_raw()`로 노출을 표시하고 retain하지 않는다. RP-B05·B06, MS1·MS2·MS5a·b |
| SR17-03 | S3 | 반환된 raw handle이 살아 있고 다음 loan이 같은 연결을 받는다 | 위와 같음 |
| SR17-04 | S3 | `_configure` 밖 상태(reverse_unordered_selects, case_sensitive_like, ATTACH, PRAGMA 호출형)가 남는다 | `_note`·`_plain_read`. RP-C01(a)·C05, MS3 |
| SR17-05 | S3 | P-ACQ 경계 변이 MX14가 RP와 L01~L24에서 생존한다(P08로만 사망) | RP-G03, MX14·MP13 |

**확인한 불변식(반례 없음).**
- idle pop·push는 `_condition` 안에서만 일어난다.
- push가 `_returned`보다 먼저라 close가 모든 push를 본다.
- CLOSING 중에는 pop과 retain이 거부된다.
- 예외 경로는 R16과 같다.
- P07(25회 × 4 thread × limit 2/0 × legacy 유무): 열린 연결 0, `_active` 0.
- P-ACQ 위반 0(P05).
- P-ID 재현 7종이 R16 규칙과 같다(8.3 이름, 대소문자, 부모 교체, 파일↔디렉터리, hard link, 부모 삭제).

**관찰 OBS-1(P09).** 재사용 설정 중에 identity가 교체되면 그 읽기는 원래 inode를 읽는다. pool 0이면 거부된다. safety.md §2b가 인정한 창이고, 범위 판단은 비작성자 검토(pB)에 남겼다.

**미확인.**
- Python 3.11 실제 실행
- CRLF·전체 suite·coverage·변이 묶음(규칙상 미실행)
- 실제 OS 파일 교체, subst 드라이브
