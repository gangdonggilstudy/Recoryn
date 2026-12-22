**CHANGES_REQUESTED — S2 OPEN 1건(U2P-R-03), S0·S1·S3 OPEN 0건.**

pA `fix-r1/candidate/`의 비작성자 재확인이다. BASE `cf1e561f8972f19c72f1417590fca8e69cdb6cde`. 원 R1 보고·후보·봉인과 공유 source/시험/Git는 변경하지 않았다. 최종 채택은 root다.

| 원 항목 | 재확인 상태 |
|---|---|
| U2P-R-01 | CLOSED. LF/CRLF 신규89가 모두 수집·실행됨. 고정 hand의 CRLF→LF, 잔여 CR0·31430B·원 SHA 단언과 물리 raw 출처 분리가 내용 변경 검출을 유지함 |
| U2P-R-02 | 원 cursor 반례 CLOSED. 원 독립 반례2를 bytes 그대로 새 source에서 실행해 FAIL→PASS, native fetch primary `is` 보존. 추가 scalar 정상/이중 장애/close-only와 bootstrap body-primary/finish-only도 PASS. 다만 아래 새 bootstrap 경계 때문에 전체 cleanup 수락은 불가 |
| 원 RM05 | MASKED 유지, production 보호 재확인. 같은 span을 새 source에 적용하자 열린 Job owner가 남은 `retire()`의 무조건 owner-count guard가 먼저 거부. 정상 L18의 실제 Library close→같은 Job get/create는 신규89에서 PASS |
| 원 RM07 | MASKED 유지, production 보호 재확인. 같은 span에서 실제 loan `_check()`→bound `owner.outside()`→`ROOT_SQL_REENTRY`가 native commit 호출 전에 거부. 해당 보호는 시험 observer에만 있는 것이 아님. 정상 I06은 PASS |

위 MASKED를 원 목표 KILLED로 바꾸지 않는다. 이 **동일 span·정상 production binding 경로**의 보호를 인정하며, raw 연결을 먼저 보유한 뒤 새 root 획득을 추가하는 다른 프로그램 전체까지 차단한다고 일반화하지 않는다.

**U2P-R-03 / S2 OPEN — 바깥에서 처리 중인 예외가 bootstrap close-only 오류를 삼키게 한다.**

근거: `src/recoryn/storage/_library_db.py:969~976`, `_bootstrap_write`의 `cleanup_primary = sys.exception()`. 이 값은 해당 body에서 발생한 primary에 한정되지 않는다. 정상 bootstrap을 이미 다른 예외를 처리하는 `except ValueError` 안에서 호출하면 그 바깥 예외를 가져온다. 따라서 body 성공 뒤 finish-only 오류도 note로 삼켜 버린다.

독립 정상 대조의 동일 helper·입력·기대(`test_bootstrap_finish_cleanup(False, ...)`)를 다음 호출 맥락에서 실행했다.

```python
try:
    raise prior_value_error
except ValueError:
    exercise_finish_only_with_same_oracle()
```

실제 SQLite 연결과 실제 coordinator의 finish를 끝낸 뒤 명시 OSError를 주입했다. queue가 비고 real-finish가 한 번 완료된 것까지 확인했지만, 호출자에게 전달된 예외는 `None`이었다. `BOOTSTRAP_PRIMARY_OR_CLOSE_ONLY_IDENTITY`가 실제 call FAIL했고, 원 바깥 ValueError에는 `secondary SQL cleanup error: OSError` note가 붙었다. setup/teardown은 PASS다. native finish 장애나 production incident를 관측했다는 주장은 아니다. **정의된 close-only 오류 채널이 정상 반환으로 바뀌는 결정적 반례**다.

최소 정정안: 보호 body 진입 전에 local primary를 `None`으로 두고, 그 body의 `except BaseException`에서만 실제 객체를 저장한다. finally는 이 local 값으로 primary/close-only를 구분해야 한다. `sys.exc_info()[1]`로 단순 교체해도 바깥 handled exception을 가져오는 문제를 해결하지 못한다. 같은 호출 맥락의 반례를 보강하고 실제 body-primary·close-only·정상 성공을 재확인한다. 후보는 수정하지 않았다. 원자료는 `recheck-r2-evidence/bootstrap-handled-outer/`에 있다.

**범위·정적 대조**

R4→FIX1 변경은 `_library_db.py`, `_coordination.py`, isolation 시험 loader, lane 시험 L14/L18의 정확4파일이며 나머지11은 raw 동일하다. 제품 변경은 `_closing_cursor`, cursor 사용4곳, bootstrap의 primary 보호/변수명 정정과 필요한 import뿐이다. 기존 lane assertion·decorator와 DDL literal은 그대로다. L14/L18은 기존 ID에 named subtrace를 추가했다.

나머지 cleanup 표본은 readonly rollback/close, loan release/borrow, Library reservation, Job transaction의 primary 전달과 RAM rank 반납을 구분해 보았다. 네 cursor 지점은 새 helper로 닫히지만 bootstrap에는 위 OPEN이 있다. 원 hash 식9개의 분류와 신규 raw 출처 기록2식을 구분했다. 같은 LF 고정파일 pin 문제는 loader 한 곳이다. embedded 프로그램6개는 호스트4파일이 R4와 byte 동일함으로 원 감사를 연결했으며, 여섯 개를 새로 모두 복원·실행했다고 주장하지 않는다.

**직접 실행**

동일 archive469+후보15, 부모 product import0·물리 interpreter 직접 spawn/PPID·사본 src origin·cwd/rootdir/설정/PYTHONPATH·raw 전후 동일성을 확인했다. offline, offscreen, no-bytecode, ResourceWarning error, no:cacheprovider, 별도 basetemp를 유지했다. CRLF 조건은 별도 사본의 Python 줄끝만 바꾸었으며 fixture/라이선스는 보존했다. 자동 retry0이다.

| 실행 | PASS / FAIL | error / skip | 부모 wall 초 |
|---|---:|---:|---:|
| Ruff / format / mypy(새 cache) | 모두 exit0 | 해당 없음 | .239 / .157 / 5.267 |
| LF 신규89 | 89 / 0 | 0 / 0 | 102.383 |
| CRLF 신규89 | 89 / 0 | 0 / 0 | 105.030 |
| 원 cleanup2 + scalar3 + bootstrap2 | 7 / 0 | 0 / 0 | 3.532 |
| 독립 loader/AST 정상 대조 | 2 / 0 | 0 / 0 | 3.393 |
| bootstrap 바깥 handled-exception 반례 | 0 / 1 | 0 / 0 | 3.593 |

LF/CRLF 신규89는 수집·setup/call/teardown 각각89 PASS, XML 완결·ID 중복0이다. 추가 probe를 formal 분모에 더하지 않는다. 원 RM05/RM07 재적용은 각각 control1 PASS/target1 call FAIL, setup/teardown PASS이며 위 MASKED 보호 확인으로만 센다.

**변경 코드 단일 변이4개**

| 변이 | 첫 목표 실패 | 판정 |
|---|---|---|
| N01 primary 대신 close secondary 전파 | 원 독립 cleanup:40, native primary identity | KILLED |
| N02 secondary note 누락 | L14 lane:259, `[]`≠원 note 목록 | KILLED |
| N03 loader raw hash 경로 복귀 | CRLF 실제 loader 호출 isolation:41, CR0/길이 단언 | KILLED |
| N04 CR0 단언만 제거 | 독립 AST 계약:20 | 정책 감사만 검출 |

각 사본 단일 연속 span·정역복구, control의 세 phase PASS 및 target setup PASS를 확인했다. N03은 수집 오류를 kill로 센 것이 아니라 정상 caller 대조가 PASS한 동일 loader 호출의 실제 assertion FAIL이다. N04는 고정 SHA 자체도 CR 없는 정본을 결속하므로, 중복된 명시 CR0 조건의 제거를 동적 의미 kill로 주장하지 않는다. 신규 변이 KILLED3 / 정책감사1 / MASKED·SURVIVED·INVALID·CONTROL_BROKEN0. 원 MASKED 재확인2는 이 수와 별도다.

**고정 입력·미검증**

작성 report `1482b39810c698be7733b9da37e20060b5b5394b1caa99db0b800e364f86f774`, seal `51a2cb098fe6f0222a8f41255242c013235f6f11753f5f9b18bfd212851cb083`, 변이 제안 `13664513ddff0a4e9d44170b47ea60037b3cf73bbaeb6809763bf015101aeb15`을 고정했다. 후보 runtime pin은 `_library_db.py` `4155c7334e435941784b70a1250e6d2d4087adbb5d6460076031b9982b830718`, `_coordination.py` `9512c9d107f50cf6a3f1c1ffc1be81d027595298df077f4ed410aace9d463724`다. 원 보고·봉인과 후보15·전체 읽기 pin은 `recheck-r2-evidence/inputs.json` SHA `b5f3ca39c63165bf5c2f46bf97569b66c8c1e840a5a1b8d1934be902512d6085`에 있다. phase/XML/log·원 assert 및 정역 patch는 같은 폴더의 최종 evidence/seal로 결속한다.

정적 scanner가 literal 프로그램만으로 6개를 세려던 준비 가정은 보존하고, 변경 없는 호스트 byte 대조로 좁혀 정정했다. 집계의 코드 escape 정규화도 raw excerpt로 정정했다. 이 메타데이터 정정으로 제품·시험을 재실행하지 않았다. 원 R1 이력은 유지한다.

회귀2338·전체 suite·coverage/wheel·실3.11·새 원격 CI는 이번에 실행하지 않았다. 작성자의 회귀2302/36 보고를 독립 R2 결과로 소급하지 않는다. 실사용자 DB·서비스·장치·음성·모델·vault·네트워크·공유/Git 쓰기0이다. 새 OPEN 정정·재확인과 이후 정확 tree QA는 별도 gate다.
