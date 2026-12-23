# FIX-R17 U2P-R-12 안전 논증 — R 연결 재사용(P-POOL)

> **FIX-R18 판(pB recheck-r9 반영).** 본문은 R17 판이다. 바뀐 곳은 두 군데다.
> - §2: handle 결속 정정과 ABA 도달 가능성(U2P-R-17)
> - §5b: EXPLAIN 제외(U2P-R-15)
>
> 줄 번호 `_library_db.py`는 R17 후보 기준이다. R18은 `_PLAIN_READ_HEADS` 정의 위에 주석 2줄이 늘었다. 판을 밝힌 번호는 그 판 기준이다.
>
> **FIX-R22 판(pB recheck-r11 U2P-R-19).** §8.1 조건 목록(`memo.journal is None`, stamp 오류 처리 근거), §8.2 게시 지점별 근거, '범위 밖'(GS11-A 기준)을 R20 코드 행에 맞췄다. 코드는 R20과 같다.
>
> **FIX-R19 판(3.11 CI depth-4 한도 초과, pB recheck-r10 U2P-R-18).** 바뀐 곳은 §2의 줄 번호(U2P-R-18)와 끝의 §7이다.

- **작성:** rcy-claude-pa(작성자). 독립 안전 검토는 다른 세션이나 하위 에이전트가 하고, 이 문서는 자기 승인이 아니다.
- **대상:** `fix-r17/candidate/src/recoryn/storage/_library_db.py`(R16 대비 diff는 `diffs/_library_db.py.diff`).
- **기준 줄 번호:** R17 후보 LF.

## 0. 바꾼 것(전부)

1. `_DatabaseOwner._idle_readers`: idle R 연결 목록이다. `_condition`으로 보호하고, 상한은 `_READ_POOL_LIMIT = 2`다.
2. `try_borrow`: R이고 slot이 비어 있으면 먼저 `_idle_reader()`(OPEN일 때만 pop)를 쓴다. 있으면 `_reuse_reader`, 없으면 지금처럼 `_open`이다.
3. `_reuse_reader`: `_configure(readonly=True)` 전체를 다시 하고, row_factory(legacy 값 또는 None)와 trace callback(owner 현재 값 또는 None)을 맞춘다. 실패하면 연결을 닫는다. 닫기가 실패하면 `failed_readers`·`cleanup_errors`로 보내고 note를 단다.
4. `_ConnectionLoan.release`(R): 정리 오류가 없고 body 예외도 없을 때만 `_retain_reader`를 부른다.
   - `_retain_reader`는 트랜잭션이 없고, authorizer와 trace를 해제할 수 있고, owner가 OPEN이고, 상한 미만일 때 idle로 보낸다.
   - 그 밖에는 지금처럼 close한다. close가 실패하면 `failed_readers`로 간다.
   - `_retain_reader`가 예외를 내면 정리 오류로 모으고 close한다.
5. `_close_native`: `_active == 0` 대기와 slot·failed_readers 정리 뒤 idle 연결을 모두 닫는다. 닫기가 실패하면 `failed_readers`로 보내 다음 `close()`가 다시 닫는다.

6. **P-ACQ(계측 뒤 추가).**
   - `_ConnectionLoan.acquired_checked`는 try_borrow가 **새** loan을 반환하기 직전에 True가 된다. try_borrow는 진입 확인 뒤 owner 내부 동작(open 또는 재사용 설정)만 하고 반환한다. 중첩 반환(depth+1) 경로에서는 세우지 않는다.
   - `_check(acquisition=True)`만 이 표식으로 identity 확인을 대신한다. 다른 모든 `_check`는 표식을 지운 뒤 확인한다.
   - `acquisition=True`를 쓰는 곳은 `_SQLAccess.execute`의 R materialize 한 곳이다. 이 경로는 `with owner.borrow("R") as loan:` 바로 안에서 한 문장을 실행하고 fetchall한 뒤 반환한다. 대출과 문장 사이에 호출자 코드가 없다.
7. **P-ID(계측 뒤 추가).** `_DatabaseIdentity.check`를 `check_path(self.path)`와 `self.path.stat()`의 (st_dev, st_ino) 비교로 바꿨다. `read()`(생성 시 resolve와 정규 경로)는 그대로다.

loan 객체, 대출과 반환 지점, coordinator push/pop, `_active`, `_local.current`, slot mutex, root 해제·재획득(`Library._sql_call`의 `_without_root`)은 **바꾸지 않았다.**

## 1. lane/root 불변식

| 불변식 | 근거 | P-POOL 뒤 |
|---|---|---|
| R 대출은 root를 놓은 상태에서만 하고, 다시 잡기 전에 반환한다 | `_SQLAccess.execute`는 `run(operation)` 안에서 borrow와 release를 한다(`Library._sql_call` → `_without_root`) | 같다. idle 연결은 loan이 아니며, 어떤 thread도 idle 연결을 쥔 채 root를 기다리지 않는다 |
| `Library.close`/`_close_native`는 모든 실제 loan이 반환될 때까지 기다린다 | `_active` 계산 | 같다. idle push는 release 안에서 `_returned`(`_active -= 1`)보다 **먼저** 일어난다. 그래서 `_active == 0`을 본 시점에는 push가 모두 끝났다 |
| CLOSING 뒤에는 새 대출이 없다 | try_borrow가 `_condition` 안에서 state를 본다 | 같다. `_idle_reader`도 OPEN일 때만 pop하고, `_retain_reader`도 OPEN일 때만 push한다. 그래서 CLOSING 중 반환은 닫힌다(RP-B04) |
| R 연결은 D/C 권한이 없는 readonly다 | `mode=ro` URI, `query_only=ON`, `busy_timeout=0` | 같은 handle(처음부터 `mode=ro`)이다. `query_only`, `busy_timeout`, `foreign_keys`는 대출마다 다시 쓴다(RP-C01) |
| 중첩 readonly_snapshot은 부모와 다른 실제 연결이다 | `_independent_read`가 새 `_Slot`을 쓴다 | 같다. idle pop은 목록에서 **제거**하므로 두 loan이 같은 연결을 쥘 수 없다(RP-A02) |
| 한 연결은 동시에 한 loan만 쓴다 | slot mutex | 같다. idle 목록의 pop과 push는 `_condition` 안에서만 일어난다 |

## 2. DATABASE_REPLACED 탐지

**R16의 확인 지점(R 문장 1개, materialize 경로):**
1. try_borrow 진입
2. `_open` connect 앞
3. `_open` connect 뒤
4. `_check`(문장 앞)

**P-POOL의 확인 지점:**
- 새로 열 때: 위와 같다(1~4).
- 재사용할 때:
  - (1) try_borrow 진입: idle pop과 `_configure` 문장보다 **앞**이다.
  - (4) `_check`: 호출자 문장 앞이다.
  - `_CursorLoan`의 fetch 앞 확인도 그대로다.

**빠진 (2)·(3)이 지키던 것.**
- `_open`은 **경로로 새 파일을 연다.** (2)는 열기 전 경로가 소유 DB인지, (3)은 방금 연 파일이 여전히 그 경로의 파일인지 확인한다. 곧 경로 → handle 결속의 TOCTOU를 막는다.
- 재사용 연결은 경로로 다시 열지 않는다. 처음 열 때 쓴 handle을 그대로 쓰므로 새로 결속할 것이 없다. 그래서 (2)·(3)이 다룰 **새** TOCTOU는 없다.
- **FIX-R18 정정(U2P-R-17).** 이 handle은 "(2)·(3)으로 확인한 inode의 handle"이 아니다. 정확히는 **connect 직전(2)과 직후(3)에 경로가 기대 (dev, ino)였던 handle**이다. `_open`의 두 확인(R17 `_library_db.py:860`·`:871`, R18 `:862`·`:873`, R19 `:883`·`:895`)은 모두 handle이 아니라 경로를 본다(U2P-R-18 정정: 이 문장은 R18 판에서 R18 번호를 R17 번호로 잘못 적었다).
  - **ABA 반례:** connect 순간 경로가 B로 바뀌었다가 (3) 전에 A로 돌아오면, B에 결속된 handle이 (3)을 통과한다. 이 창은 R16에도 있었다.
  - **R16과의 차이:** R16은 그 handle을 문장 1회에 쓰고 닫았다. R17·R18은 idle pool에 남겨 handle 수명 동안(상한 2개, owner close까지) 재사용한다. 노출이 1회 읽기에서 handle 수명으로 늘어난다.
  - **도달 가능성(제품 형태, 작성자가 원문으로 확인).**
    - 세 owner가 모두 legacy 연결을 연 채로 `_DatabaseOwner`를 만든다: Library(`library.py:402-404`, `legacy=connection`), ContentStore(`store.py:328-334`, `legacy=self._connection`), JobStore(`jobs/__init__.py:174-182`, 메모리 DB 제외).
    - legacy는 owner close(`_close_native`)에서만 닫힌다.
    - SQLite Windows VFS는 DB 파일을 `FILE_SHARE_DELETE` 없이 연다. 그래서 owner가 OPEN인 동안 DB 파일이나 상위 디렉터리를 rename·교체할 수 없다(이 부분은 **정적 지식이고 실측이 아니다**, pB r9 §2 인용).
    - 따라서 위 ABA는 제품 형태에서 도달할 수 없다.
    - 남는 경로는 위협 모형 밖이다. 같은 사용자가 DOS device를 재정의하는 경우, legacy 없는 시험용 owner가 그 예다. `_safe.check_path`의 모형은 협력 프로세스 경계다(§2c 5).
  - **선택 강화("legacy가 있는 owner만 retain")는 적용하지 않았다.**
    - 제품의 세 owner는 모두 legacy가 있어 동작이 같다.
    - legacy 없는 시험 owner로 pool을 검사하는 RP 행들이 대상을 잃는다.
    - 적용 여부는 root 결정 사항으로 보고한다.

**교체가 일어날 수 있는 각 시점.**
- **idle 중 교체:** 다음 대출의 (1)이 실패한다. `_configure` 문장도 실행되지 않는다. RP-D02는 문장 0을 단언한다.
- **(1) 뒤, 첫 `_check` 전 교체:** 그 사이에는 owner 내부 설정·검증 문장만 있다. 결과는 호출자에게 가지 않는다. 호출자 문장 앞의 `_check`가 실패한다. R16에서 (3)과 `_check` 사이 교체와 같은 결과(거부)다.
- **문장 실행 중 교체:** R16과 같다. 두 경우 모두 열린 handle은 원래 inode를 읽는다. 결과 수용 전 마지막 확인(다음 `_check`·fetch 확인·감사의 rollback 확인)은 바뀌지 않았다.

**k번째 확인 지속 실패.** pB r8 G probe 형식이다. 따뜻한 pool에서 list(fence 없음·있음), get_session(fence), chunks(fence), audit(fresh)의 모든 k가 거부되어야 한다(RP-D03).

### 2b. P-ACQ: materialize 읽기의 대출당 1회 확인

**불변식.** R16과 R17 모두 다음이 성립한다. "호출자 SQL 문장마다, 그 직전 호출자 SQL 문장(또는 대출) 뒤에 수행한 identity 확인이 앞선다."
- **R16 materialize 경로의 순서:** 진입 확인 → (open: 확인·connect·설정·확인) → `_check` 확인 → 문장
- **R17 materialize 경로의 순서:** 진입 확인 → (재사용: 설정) → 문장
  - 진입 확인과 문장 사이에는 owner 내부 설정 문장(재사용 때 5문장, 약 14~20 µs)만 있다.
  - 그 결과는 호출자에게 가지 않는다. 설정이 실패하면 대출 자체가 실패한다.

**탐지 집합의 차이.**
- 진입 확인 **뒤**, 설정이 실행되는 수십 µs 동안의 교체는 이 문장 앞에서 잡히지 않는다. 다음 대출의 진입 확인에서 잡힌다.
- R16에서도 확인과 문장 실행 사이의 교체(확인은 원자적이지 않다)는 같은 방식으로 남는다. 열린 handle은 원래 inode를 읽으므로, 결과는 교체 직전 상태의 읽기와 같다.
- 그러므로 차이는 같은 종류의 창이 설정 시간만큼 앞으로 늘어난 것이다. "교체가 확인 전에 끝났으면 반드시 거부"라는 성질은 그대로다.
- k번째 지속 실패 행(RP-D03)에서도 list_plain은 확인 4회로 줄었지만 모든 k가 거부된다.

**적용하지 않은 곳.**
- M/W loan: 대출 뒤 root 재획득(대기 가능)과 section 본문(파일 작업)이 첫 문장보다 먼저 온다.
- 다문장 R loan(readonly_snapshot, ContentStore·JobStore의 read transaction)
- `loan.execute`·fetch 경로

이들은 모두 R16처럼 매 사용 전에 확인한다.

**행.** RP-G01은 재사용 읽기 1회, 새로 열기 3회를 단언한다. RP-G02는 사용된 loan과 중첩 대출이 표식을 물려받지 않음을 단언한다.

### 2c. P-ID: identity 확인 구현

**R16 규칙.** `self != read(self.path)`. 곧 `check_path(self.path)`, 그다음 `canonical = self.path.resolve(strict=True)`, 그다음 `canonical.stat()`이다. 마지막으로 (canonical, dev, ino)를 저장값과 비교한다.

**R17 규칙.** `check_path(self.path)`, 그다음 `self.path.stat()`이다. (dev, ino)를 저장값과 비교한다.

**동치 근거.**
1. `self.path`는 생성 때 `read()`가 resolve한 정규 경로다. 시험과 제품에서 identity는 모두 `read()`로 만든다(grep: 직접 생성 0, path 교체 0).
2. `check_path`가 통과하면 그 시점에 존재하는 모든 구성요소가 symlink도 reparse point(junction, mount point 포함)도 아니다. 파일은 hard link가 아닌 일반 파일이다. 그래서 `self.path`는 우회 없이 자기 파일에 닿는다.
3. 이때 `resolve(self.path)`가 낼 수 있는 값은 `self.path` 자신이다. 구성요소 이름이 바뀌면 `self.path`가 존재하지 않아 두 규칙 모두 FileNotFoundError를 낸다. 대소문자 차이는 WindowsPath 동등 비교가 원래 무시한다.
4. 따라서 경로 비교는 `check_path`가 통과한 경우 항상 참이다. 남는 판정은 두 규칙 모두 (dev, ino) 비교다.
5. **TOCTOU.** 시스템 호출이 줄어 창이 좁아진다. `_safe.check_path`의 위협 모형은 같은 사용자 권한의 경쟁자를 막는 OS sandbox가 아니라 협력 프로세스 경계다. 이 점도 그대로다.

**행.** RP-H01은 독립 파일에서 R16 규칙과 R17 규칙을 차등 비교한다. 상태는 변경 없음, 파일 교체, 디렉터리 교체, 같은 파일을 가리키는 junction, 삭제의 5가지이고, 손 기대값과 함께 같다.

**기대 identity 교체 방식.** 실제 파일 교체는 Windows에서 열린 DB를 rename·삭제할 수 없어 쓰지 않는다. R16-R01과 pB G probe처럼 owner의 기대 identity를 바꿔치기한다.

## 3. 설정·검증 동치

재사용 대출은 새로 연 연결과 같은 순서로 같은 것을 거친다.
1. `PRAGMA foreign_keys=ON`
2. `busy_timeout=0`
3. `query_only=ON`
4. `journal_mode`가 wal인지 검증. 아니면 DATABASE_NOT_WAL.
5. `validate_read_version`이면 `user_version` 검증. 아니면 DATABASE_VERSION_INVALID.
6. row_factory와 trace callback 적용

**R16과의 차이는 두 가지다.**
- **row_factory.** R16 `_open`은 legacy가 없으면 row_factory를 건드리지 않는다. 새 연결이라 None이다. 재사용은 명시적으로 None을 쓴다. 결과는 같다.
- **trace.** R16 `_open`은 owner trace가 None이면 설정하지 않는다. 새 연결이라 None이다. 재사용은 `set_trace_callback(None)`을 쓴다. 결과는 같다.
- trace는 `_configure` **뒤**에 설치되므로, 설정 문장은 두 경로 모두 trace되지 않는다(RP-C03).

**idle 중 외부 변화.**
- `user_version` 변경은 다음 재사용의 5에서 거부된다. literal은 새로 연 owner와 같다(RP-D01).
- `journal_mode` 변경은 열린 연결이 있으면 WAL을 해제할 수 없으므로 구성할 수 없다(제외). 검증 문장은 남긴다.

**재사용 연결에 남을 수 있는 그 밖의 연결 상태.**
- **제품 코드:** R 연결에 그런 상태를 만들지 않는다.
  - 근거(grep, R17 후보 `src/recoryn`): `create_function`, `create_collation`, `create_aggregate`, `set_progress_handler`, `text_factory`, `setlimit`, `ATTACH`는 0건이다.
  - PRAGMA 대입은 생성자의 legacy 연결과 write section(M/W loan)에서만 한다.
- **authorizer:** 반환 때 None으로 지운다(RP-C04).
- **busy_timeout·query_only·foreign_keys:** 대출마다 다시 쓴다(RP-C01).
- **열린 트랜잭션:** release가 rollback한다. 실패하면 닫는다(RP-B03).
- **열린 cursor:** release가 닫는다. 실패하면 닫는다(RP-B02).

## 4. 스냅샷 신선도

- WAL에서 트랜잭션 밖의 연결은 문장마다(또는 BEGIN마다) 새 read snapshot을 연다.
- idle 연결은 트랜잭션이 없음(`in_transaction` False)을 확인한 뒤에만 남는다.
- 그래서 재사용 대출이 보는 상태는 새로 연 연결이 보는 최신 committed 상태와 같다.
- readonly_snapshot의 "writer guard 중에도 신선한 committed R"도 같다.
- 차등 행 RP-F01: G05 trace 14개를 pool 기본값과 0(R16 경로)에서 실행한다. 두 쪽 모두 손 모델과 같고 committed 행이 같아야 한다.

## 5. 수명과 자원

- **idle 상한:** owner당 2개다. 동시 thread가 상한을 넘으면 나머지는 지금처럼 닫힌다(RP-A03).
- **close:** close가 idle을 닫는다(RP-E01). 실패하면 기존 failed reader 의미로 재시도한다(RP-E02).
- **재사용 준비 실패:** 그 연결을 닫는다. `_active`와 slot mutex는 try_borrow의 기존 except가 되돌린다(RP-E03).
- **닫지 않은 owner:** 그 owner의 idle 연결은 GC 때 ResourceWarning을 낸다. 이는 지금 L·M·W slot이 이미 가진 수명과 같은 조건이다. 모든 Library·Content·Job owner는 close 경로를 가진다.
- **파일 handle:** Library가 legacy 연결로 DB를 항상 열어 두므로, idle R이 새로 막는 파일 작업은 없다.

## 5b. 독립 안전 검토(하위 에이전트 C) 반영 — 이 절이 §3·§4의 해당 주장을 대체한다

**SR17-01: close 순서.**
- WAL 연결은 SHARED lock을 쥐므로, idle R이 남아 있으면 마지막 RW close가 checkpoint와 WAL 삭제를 하지 못한다.
- `_close_native`가 `_active == 0` 뒤 idle을 **먼저** 닫고, 그다음 slot과 failed_readers를 닫도록 고쳤다.
- idle close 실패는 이번 호출의 failed_readers 재시도 뒤에 `failed_readers`로 넘긴다. 그래서 다음 `close()`가 다시 닫고, RP-E02 의미가 유지된다.
- 행 RP-E04.

**SR17-02·03: raw 노출.**
- `in_transaction`이 False여도 미완 raw cursor는 read snapshot을 고정할 수 있다. 그래서 §4의 "트랜잭션 없음 ⇒ 최신"은 raw 노출 loan에 대해 거짓이었다.
- 이제 R 연결은 raw handle이 모듈 밖으로 나가지 않은 loan에서만 남는다.
  - 모듈 밖 R 대출(ContentStore·JobStore의 read transaction)은 `_raw()`를 쓴다. `_raw()`는 `reusable=False`로 표시한다.
  - 모듈 안 경로(`_CursorLoan`, materialize)는 cursor를 직접 닫는다.
  - raw 노출 loan은 R16처럼 닫힌다. handle도 다시 쓸 수 없다.
- 행 RP-B05(raw 노출 뒤 최신 값, handle 닫힘)와 B06(store owner idle 0).

**SR17-04: `_configure` 밖 연결 상태.**
- 모듈이 실행한 문장이 모두 순수 읽기여야 남긴다(`_plain_read`). 순수 읽기는 SELECT·WITH·VALUES·BEGIN·COMMIT·END·ROLLBACK, 그리고 `=`나 `(`가 없는 PRAGMA다.
  - **FIX-R18(U2P-R-15):** R17은 EXPLAIN도 순수 읽기로 봤다. 그러나 `EXPLAIN PRAGMA x=v`는 `mode=ro`·`query_only` 연결에서도 x를 바꾼다(pB 실측 `pb01-explain-pragma.json`). 그래서 EXPLAIN을 목록에서 뺐고, 이제 EXPLAIN loan은 R16처럼 닫힌다.
  - 제품 호출처는 0이다. 시험의 `EXPLAIN QUERY PLAN`(track_health)은 결과가 같고 연결만 재사용하지 않는다.
  - 행은 RP-C05 확장(EXPLAIN loan·view, 분류 손 표)이고, 변이는 MR15다.
- 그 밖의 문장(PRAGMA 대입·호출형, ATTACH 등)을 실행한 loan의 연결은 닫는다.
- §3의 "그 밖의 연결 상태" 근거는 grep(제품 0건)에서 구조적 차단으로 바뀌었다.
- 행 RP-C01(a), C05.

**SR17-05: P-ACQ 경계.**
- 표식은 try_borrow가 아니라 `_SQLAccess.execute`의 R 읽기가 대출 직후 세운다. 곧바로 이어지는 `_check()`가 그것을 소비한다.
- 정당성: try_borrow는 어느 경로로 반환하든(새 loan, 중첩) 반환 직전에 identity를 확인한다. 중첩이면 진입 확인과 기존 loan의 `_check` 2회다. 그 사이에는 owner 내부 동작만 있다.
- 모든 네이티브 사용은 인자 없는 `_check()`를 지난다. 기존 시험의 `_ConnectionLoan._check` hook도 모든 사용을 본다. 처음 구현에서 내부 경로를 다른 이름으로 바꿨다가 이 hook을 우회해 30행이 실패했고, 되돌렸다(`runs/gate1-lf`).
- 행 RP-G03(M·R loan 묶음 view는 첫 문장도 확인).

**OBS-1(P09): 재사용 설정 중 교체의 창.** §2b가 인정한 창이고 RP-G 설계와 같다. pool 0이면 `_open`의 사후 확인이 거부한다. root 판정이 "대출당 1회 확인"을 선택지로 열어 두었으므로, 범위 판단은 비작성자 검토와 root에 남긴다.

## 6. 남는 위험과 미검증

- **cross-process 교체 중 재사용.** 판단은 위 §2와 같다. 실제 OS 교체는 구성하지 않았다(Windows 제약).
- **Python 3.11 동작 차이.** `set_authorizer(None)`은 3.11부터 지원된다. 원격 CI 3.11에서 확인할 대상이다.
- **원격 CI 시간 한도 통과.** root 원격 CI가 확인한다. 이 세션은 로컬 CRLF 사본의 node wall과 호출 수로 보인다.

## 7. FIX-R19 — 사용 때의 경로 검사 비용(3.11 CI depth-4)

### 7.1 바꾼 것(제품 2파일)

| 위치(R19) | 바뀐 것 |
|---|---|
| `_library_db.py` `_DatabaseIdentity.check` | DB 파일 `os.lstat` 1회, `_final_component`(check_path의 구성요소 규칙 그대로), (dev, ino) 비교. 조상 전체 검사와 별도 stat은 하지 않는다 |
| `_library_db.py` `_open` | connect 앞뒤에 `check_path(self.identity.path)`를 둔다(결속 시점 조상 전체 검사). `identity.check()` 2회는 그대로라 기존 hook 시험의 호출 수가 같다 |
| `library.py` `_list_journal` | `safe_path` 바로 뒤의 같은 경로 `check_path`를 뺐다(BASE부터 있던 중복 검사) |
| `library.py` `_writer_intent`·`_writer_names`·`_journal_restamp` | 같은 쌍의 두 번째 관측은 journal 디렉터리를 stat 1회로 다시 stamp한다(thread-local `_writer_revisit`) |

### 7.2 DATABASE_REPLACED 탐지는 약해지지 않는다

- 사용 확인은 매번 실제 파일의 (dev, ino)를 기대값과 비교한다. 다음 경우 모두 값이 달라져 거부된다.
  - 파일 교체
  - 디렉터리 교체
  - 조상을 다른 파일로 돌리는 링크·reparse
- 확인 횟수와 위치(try_borrow, `_check`, coordinator, `_open`)는 R18과 같다. k번째 확인 실패 행(RP-D03, pB GW)과 기존 hook 시험은 그대로 통과한다(관련 모듈 2,760개 LF·CRLF).
- 마지막 구성요소의 링크·reparse·hard link·특수 파일 규칙은 사용 때도 그대로다(R19-ID02, MR19-A2).

### 7.3 바뀐 의미: 같은 파일을 가리키는 조상 junction(판정 요청)

- **R18:** 사용 확인 때마다 조상까지 전부 검사해 거부했다.
- **R19:** 결속 시점에만 거부한다. 결속 시점은 owner 생성의 `read()`와 새 연결의 `_open`이다. 사용 때는 같은 파일이므로 교체가 아니다(RP-H01, R19-ID03).
- **도달 가능성.**
  - R19-ID03에서 reader가 열려 있는 동안 DB 상위 디렉터리 rename이 `PermissionError`임을 **실측했다**(Windows 11, 로컬). U2P-R-17에서 정적 지식으로 두었던 근거다.
  - 제품 owner 셋은 legacy 연결을 연 채 OPEN이다. 그래서 OPEN 동안 조상을 바꿀 수 없고, 이 상태는 legacy 없는 시험 owner에서만 생긴다.
- **BASE와 비교.**
  - BASE에는 사용 때 identity 확인이 없었다.
  - Library의 조상 정책 검사는 BASE와 같게 `Library._db` 접근마다 남는다(trace당 약 159회).

### 7.4 두 번째 관측(W)

- 첫 관측이 방금 `safe_path`로 같은 경로를 검사했다.
- 두 번째 관측의 stamp가 달라지면 목록 경로로 가고, 목록 경로는 다시 전부 검사한다. 디렉터리 교체·redirect, 항목 추가는 모두 (dev, ino, mtime)을 바꾼다.
- 관측 사이에 시작된 `.tmp-` 게시는 두 번째 관측이 본다(R19-W2).
- 표식은 `finally`에서 끈다(R19-W1, MR19-W1).

### 7.5 남는 위험

- 3.11 CI 시간은 로컬 3.13에서 추정한 값이다.
  - stat: trace당 BASE의 1.26배(R18 2.03배)
  - 줄 사건: 2.07배(R18 2.51배)
  - coverage 벽시계: 1.23~1.30배
- main의 depth-4가 500 s라면 R19는 약 615~650 s로 한도 밖일 수 있다. HEAVY 실측과 root 판정이 필요하다.

## 8. FIX-R20 — 관리 사전 검증 재사용(P)과 depth-4 분할(decision-r20 `22d25708…`)

### 8.1 (P) 바꾼 것(`library.py`)

- **기억:** `_health_verified`. `_health_authority`(비캡처)가 fresh 사전 검증 관측을 `_accept_observation`으로 받아들인 직후, 그 관측을 기억한다.
- **재사용 판단 `_verified_health_index()`(root 안).** 다음을 모두 만족할 때만 기억한 관측을 돌려준다.
  - 같은 세대: `memo.version == _history_version`
  - 그 뒤 게시 없음: `memo.epoch == _published_observation`
  - 같은 index 객체: `memo.journal is _intent_journal`
  - 안정된 관측: `memo.settled`
  - 실패 기억 없음: `content_failure` 거짓, `_intent_failure is None`
  - 기억한 관측에 본문이 있음: `memo.journal is not None`(R20 `library.py:3262`, FIX-R22 U2P-R-19 추가). 본문 읽기 중 일시 OSError가 나면 `_journal_prefetch`가 journal None·stamp S인 관측을 만들고, 그 관측도 수락된다(1047~1049행). 이 조건이 그 기억을 재사용하지 않게 해 다음 호출이 전체 검증으로 회복한다(행 R20-P9, M-P9 KILLED)
  - stamp가 `_intent_stamp`와 같고, 지금 `_journal_stamp()`와도 같다. stamp를 읽다 OSError·ValueError가 나면 재사용하지 않는다(3271~3275행의 try). 그래서 그 오류는 분류되지 않은 채 `_health_authority` 밖으로 나가지 않고 전체 검증 경로로 간다(행 R20-P10, M-P10 KILLED)
  - history 있음, 열림
- **생략 시점.** 사전 검증 자리에서 위 판단이 참이면 `_journal_prefetch(fresh=True)`를 하지 않는다.
- **결정 시점(D/C 구간 안) 재확인.** 같은 판단이 여전히 같은 기억을 돌려주어야 하고, 기억한 index의 이 세션 세대가 authority 기대와 같아야 한다. 아니면 HISTORY_UNAVAILABLE이다(fail closed). fresh 관측이 수락되지 않을 때와 같은 결과다.

### 8.2 낡거나 교체된 index는 전체 검증을 거친다

**index를 낡게 하는 사건과 막는 조건.**

| 사건 | 막는 조건 | 행 |
|---|---|---|
| journal 항목 추가·삭제·이름 변경, 디렉터리 교체·redirect | 디렉터리 (dev, ino, mtime)가 바뀌므로 stamp 조건 | P2 |
| 같은 tick 안의 변화 | settled 조건 | P4 |
| history 세대 증가(`_history_version += 1`, 예약 의도 등) | 세대 조건 | P3 |
| 다른 경로의 관측 게시 | 게시 지점마다 막는 조건이 다르다(FIX-R22 U2P-R-19 정정, R20 `library.py` 행): ① 감사 게시 740·742행은 새 index 객체 → 동일성 조건 ② `_accept_observation` 1104·1106행은 새 index 객체(`observed.journal`) → 동일성 조건 ③ 삭제 의도 게시 5227행은 그 앞 5213행에서 세대를 올리고 index를 같은 객체로 제자리 수정한다(5247행) → 세대 조건 ④ close 5656·5658행은 index를 None으로 → 동일성 조건. epoch 조건은 이 네 지점 모두에서 함께 바뀌므로 다중 방어다(MR20-P4 동치). R18 판의 `_set_index`는 R19·R20 코드에 없다(BASE 937행에만 있음) | P3, P5, P6 |
| 판단과 결정 사이의 교체 | 결정 시점 재확인 | P7 |
| 재사용 index가 이 세션에 대해 authority와 다름 | fresh 경로와 같은 세대 비교 | P8 |

**범위 밖(BASE 관리 health와 같음, FIX-R22 U2P-R-19 정정).**
- 재사용이 받아들이는 범위는 "최종 journal 디렉터리의 (dev, ino, mtime)이 같게 남는 모든 외부 변화"다. 다음이 모두 포함된다.
  - 본문 제자리 수정
  - 항목을 추가·삭제한 뒤 `os.utime`으로 mtime을 되돌린 경우
  - 디렉터리를 바꿨다가 되돌린 경우
- 이 범위는 BASE 관리 health의 범위와 같다. BASE 시험 GS11-A가 이미 고정한다: `tests/integration/test_deletion_history_authority.py` 208행 `test_full_audit_detection_and_the_explicit_unnotified_window`, 273행 `os.utime` 복원, 307행 window 기대.
- R18·R20 판은 BASE의 `_index_current`를 근거로 들었다. 하지만 BASE 관리 health는 `_index_current`를 쓰지 않으므로 GS11-A가 맞는 근거다.
- root 판정은 "BASE 본문 검증 빈도로 복귀"로 받아들였다(decision-r20 2_P).

**쓰기 0, root 밖 원칙 유지.**
- 재사용 경로는 목록과 본문 읽기를 하지 않는다(P1: prefetch 0, 본문 0, 목록 0).
- 재사용 판단의 `_journal_stamp()`는 stat이다. BASE도 root 안에서 stamp를 읽었다.
- G08-X(관리 health가 root 밑에서 목록을 읽지 않음)는 track_health 383/383이 통과한다.

### 8.3 depth-4 분할(`tests/property/test_pending_deletion_case_space.py`)

- **분할 방식.** `DEPTH4_SHARDS = 4`, `trace_indexes(4, k) = depth-4 indexes[k::4]`. node ID는 `G05-TRACE-depth-4-shard-{k+1}of4`다.
- **바뀌지 않은 것.** 모델, 손 전이표, prefix마다 하는 불변식 검사, worker당 `wait(600)`, faulthandler 600 s, 분모 시험(2,801)
- **분할 census.** 크기는 [601, 600, 600, 600]이고, 합집합은 depth-4 전체와 같고 중복은 0이다. ID 순서도 고정한다. MR20-S1(중복)과 MR20-S2(누락)가 검출된다.
- **실측(HEAVY, 로컬 3.13, `--cov --cov-branch`와 자식 추적, `PYTHON_CPU_COUNT=4`, LF).**

| tree | 결과 |
|---|---|
| BASE | node 138.8 s |
| R19 | node 190.7 s |
| R20 | shard 47.3~48.8 s, 합계 191.3 s, 4/4 PASS |

### 8.4 남는 위험

- **job 전체 시간.** U2는 저장소를 많이 쓰는 시험을 로컬 기준 약 1.3~1.4배 느리게 한다. CI 3.11 job 전체(120분 한도)는 runner 속도에 따라 여유가 작을 수 있다.
  - R16 gate는 93분이었다.
  - fb55c83은 느린 runner에서 120분에 취소됐다.
- **판정 대상.** lane 빠른 경로 보류(decision-r20 4)는 R20 정확 tree CI 결과로 다시 판정한다.
