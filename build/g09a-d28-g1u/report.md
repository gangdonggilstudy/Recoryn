**DRAFT_READY — G09a-D28-G1U-SCOPE-DRAFT r1 / 범위 초안 `scope-draft.md` 작성 완료. 채택 전에 root 결정 6건(D28-Q1~Q6)이 필요하다. 그중 Q1(결속할 G 형태)은 규범 개정 여부를 정한다. 코드 변경 0, 자기 최종 승인 0.**

- 배정: root r5(2). 작성자는 rcy-claude-p8(w5:p8, Claude)이다. 비작성자 범위 검토는 p8이 아닌 세션이 해야 한다.
- 산출: `build/g09a-d28-g1u/scope-draft.md`(이 폴더). 근거 자료는 `analysis/`의 `code-path.md`, `probe_d28_g1u.py`, `probe-output.json`, `probe-stdout.txt`(하위 에이전트 산출, D07)다.

## 핵심

1. **목표와 규범 사이에 틀이 있다.** root 목표는 "무타입 8열 G1U를 인식해 C04/C05가 투영에서 None이 되지 않게"였다. 그런데 실제 과거 생성자(30703fe·9d46b4a)의 `security_grants`는 **유형 지정**이다. 무타입 DDL은 src 이력에 없고 시험 fixture에만 있다(`git log -S`, 직접 확인). golden G1U(FP `7c59f858…`)는 그 fixture에서 왔다. 무타입만 결속하면 C04와 업그레이드 파일이 G 객체는 맞지만 FP가 달라 **INVALID**가 된다.
2. **권고안 R:**
   - 유형 지정 G를 명명 변형으로 추가한다(규범 개정 AM0). golden은 고치지 않고 사례 문서와 손 자료에 적는다.
   - G1U_ONLY = T+G(C04)로 정한다.
   - S 4 family(G1U_ONLY, G1U_CONS2, +COST1, +COST2)를 각 physical (0,1)로 더해 22행 → 26행이 된다. L 계열 16행은 미룬다.
3. **C05(G1U+V1, CONS2 없음)는 규범상 미지원이다.** 투영은 성공하게 되지만 분류는 None으로 남는다(GU014). 투영 성공과 분류 지원을 구별했다.
4. **D16 helper 변경이 필요하다.**
   - legacy 전용 component 표, `_IDENTIFIERS`에 토큰 `security_grants` 1개, legacy 루프의 component 출처 확장. `_CATALOG`와 `_CP_COMPONENTS`는 건드리지 않는다(12/30 검사, 공개 S1 API 보호).
   - D23~D27의 "끝에 tuple만, helper 변경 0, D18 좌표 불변" 전제가 깨지므로 root 수락이 필요하다(Q5, 위험 R2).
5. **분모(권고안):** 새 기능 22(PASS 8 / VERSION 2 / SHAPE 2 / MATCH 6 / QUOTA 4) + 감사 1. 기존 적응은 AM1(LS016 → KNOWN_LEGACY)과 AM2(D27 exact-22 감사 → [:22])다. 실행 결과가 아닌 설계 수다.
6. **파일:** 정확 공개 7(runtime 4 + 문서 3). 배정표는 U2 뒤 별도 문서 commit이다. U2와 code 중첩은 0이다.

## 확인 방법

**직접 확인(이 세션):**
- 결정 기록: `g09a-g1u-order-decision.json`, `v1-next-survey/root-decision.json`
- next-wave §3-1
- 사례 문서 C:786~808, C:1229~1235
- gap plan D23·D26·D27 절
- 혼합 조사 조합표와 security 관측 절
- D27 범위안 구조와 `adopted.json`
- golden G1U(wire, FP, 정책 20행, 미지원 플래그) JSON parse
- `git log -S`로 무타입·유형 지정 DDL의 이력
- consent.py의 옛 G 참조 0
- `schema.py`:155~161·292~300·2828~2836·3112~3118
- `test_schema_catalog.py`:40360(U_DDL)·40377~40378·44683~44690·52659~52663
- `test_consent_scope.py`:68~100

**분석 문서에만 근거:**
- probe 결과(토큰 추가 시 투영 성공, T 모델 일치, 무타입 :297 경로)
- golden 출처 기록(`manifest-golden-review-r1.md:89`)
- consent.py :183~248 동작과 ledger UNIQUE 이력
- golden sha 결속 11곳의 행
- H05~H07 영향

## 실행·규칙

- 이 세션의 실행은 git 읽기와 짧은 JSON parse뿐이다.
- 하위 에이전트는 probe python 1회(여유 메모리 7.88 GB에서 시작, 사본 src)를 실행했다. 지시 밖의 짧은 python 2회(golden parse, noop 출력)가 있었다고 스스로 보고했고 영향은 없다. pytest·coverage·변이·네트워크는 0이다.
- 쓰기는 `build/g09a-d28-g1u/` 안에서만 했다. 공유 src/tests/docs, 배정표, Git, 메모리 쓰기는 0이다. `git status`는 미추적 보류 4건 그대로다.
- 하위 에이전트는 동시에 1개였다.

## root에게

1. Q1~Q6에 결정이 필요하다(`scope-draft.md` §3). 특히 Q1에서 무타입만 고르면 목표(C04 분류)와 충돌한다.
2. 이 초안의 비작성자 범위 검토자를 배정해야 한다(p8 아닌 세션).
3. Q6의 업그레이드 사슬 관측 조사를 할지 정해야 한다(가벼운 사본 실행).
4. 구현 검증의 B 전체 실행은 HEAVY다(메모리 규칙).
