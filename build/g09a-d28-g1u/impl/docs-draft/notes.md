# D28 문서 초안 메모 — 사실 차이·질문

작성: rcy-claude-pb 하위 에이전트(문서 2곳 D28 절 초안 전용). 쓰기는 이 폴더 3파일뿐이다. Git 쓰기·시험·빌드 실행은 0이다. golden JSON의 `G1U_named_source_target_policy`를 읽으려고 `python -I` stdlib json 읽기를 1회 했다(제품 import 0, 파일 쓰기 0). 나머지는 파일 읽기, grep, 읽기 전용 git(`show`, `log`, `rev-parse`)이다.

## 1. 범위·재검토 문서와 실제 저장소의 차이

1. **X-G1U 행 위치.** r2 재검토 R2-05는 "§5 X-G1U 행"으로 참조하라고 했다. 그런데 `G09a-X-G1U-01~07` 행은 g09 cases의 "G09 잔여 a 코어 유효 규범 조립안" **§10.2 "Existing selected named115"** 표에 있다. 그 문서의 §5는 preview 승인 core다. 초안은 "유효 규범 조립안 §10.2"로 적었다.
2. **X-G1U-05/06의 "분류 전제만 충족"(범위 §10).** formal 입력은 `"G1U":"UNTYPED8_FIRST3_PK"`(무타입)이고, D28은 무타입을 투영 None으로 둔다(GU014). 그래서 formal 행 그대로는 D28 뒤에도 분류 전제가 **충족되지 않는다**. GU003/GU007이 고정하는 것은 유형 지정 변형뿐이다. 초안은 "유형 지정 변형에 한해" 고정한다고 한정하고, formal 입력은 계속 None이라고 적었다. 범위 §10 표현과 다르니 범위 작성자(p8)와 root의 확인이 필요하다.
3. **역할.** 범위 §12는 "구현·property는 pA, 제품 검토는 pB"다. 호출자 설명은 "pB가 D28 구현 작성자"다. 재배정 근거(D27의 "D04 재배정" 같은 기록)를 docs에서 찾지 못했다. 그래서 역할과 제품 검토자는 자리표시로 남겼다. pB가 작성자라면 제품 검토는 다른 비작성자 세션이 맡아야 한다.
4. **AM1 채택 기록.** D26-AM1은 구현 중에 생긴 별도 root 채택 hash(`a3438b7b…`)가 있었다. D28-AM1은 범위 r1(§5)과 r2(§7)에 들어 있어 판정 G09a-D28-DECISIONS-R1의 "Q1~Q6 채택"에 포함된 것으로 보인다. 다만 decisions JSON에 AM1을 명시한 문장은 없다. 별도 채택 기록이 있는지 확인이 필요하다(자리표시 `<!-- AM1 adoption record TBD -->`).
5. **소스 행번호.** R2-08이 정정한 범위는 이렇다(읽기 전용 `git show 30703fe:src/recoryn/security/consent.py`로 확인).
   - consent executescript: 65~77행
   - `expires` 열 탐지 + 조건부 ALTER: 78~85행
   - INSERT: 86~89행
   - ledger executescript: 38~47행
   범위 §4(AM0 1항)의 "65~76"은 오기다. R2-05 지시에 따라 초안에는 행번호를 넣지 않고 commit·blob·내용 설명만 적었다. blob은 불변이라 행번호가 표류하지는 않는다. 시험 literal 주석과 plan에는 정정된 범위를 쓰는 것이 맞다. 9d46b4a의 consent.py도 같은 blob `be085f2c…`임을 확인했다.
6. **단계 이름.** 범위 §9.1은 "D22 → inventory 1 → inventory 2 → legacy shape → version"이다. D26·D27 절은 phase를 "d22 / inventory2(I2) / legacy-shape / U"로 쓴다. 초안은 선례 표기를 따랐다.
7. **version 블록(R2-06 3771~3787).** 문서에는 행번호 없이 "version 판정 블록(INVALID fallback 포함) byte 동일"로만 적었다. plan에는 3771~3787을 쓴다.

## 2. 선례 형식과 R2-05의 충돌

1. D27의 v1-gap-plan 절은 `build/v1-next-survey/root-decision.json`을 직접 인용했다. D26 cases 절도 `attempt4/ld030-hand.json`이라는 build 상대 경로를 인용했다. R2-05는 규범 문서(g09 cases)의 build 경로와 "C:NNN" 인용을 금지한다. 초안은 두 문서 모두 build 경로를 쓰지 않고 결정 ID, 시각, 짧은 hash만 썼다. v1-gap-plan에도 같은 금지를 적용할지는 root가 정해야 한다.
2. **제목 수준.** D26은 `###`(D-계열 하위 절)이고 D27은 `##` 아래 `###` 소절이다. 초안은 최신 선례인 D27을 따랐다. 두 초안 모두 첫 줄이 제목이므로, append할 때 앞에 빈 줄 하나를 둔다(선례 diff와 같다).
3. **AM0 제목 중복 가능성.** 초안에는 `### G09a-D28-AM0: …(봉인 원문)` 소절 제목, 안내 문단, 자리표시 한 줄이 있다. 봉인될 `am0.md` bytes에 자체 제목(범위 §4 초안의 굵은 "**G09a-D28-AM0 — …**")이 들어가면 제목이 겹친다. am0.md가 확정되면 소절 제목이나 안내 문단을 조정해야 한다.
4. **profile 표가 AM0과 겹친다.** D26·D27 형식에 따라 profile 표를 두었다. 열은 golden family, profile_id, component, physical, 근거, target이다. 그런데 AM0 4항도 profile_id 4개를 고정하고, R2-10을 반영하면 family 대응도 AM0에 들어간다. 정본이 둘이 되지 않도록 초안에 "이 표는 AM0 요약, FP 전문은 AM0이 정본"이라고 적었다. 봉인 뒤 값을 기계 대조하거나 표를 줄여야 한다.
5. **비권위 문장도 AM0과 겹칠 수 있다.** R2-02가 권한 비권위 문장과 R2-04가 권한 공개 S1 문구를 초안 본문에도 넣었다. AM0에도 들어가면 같은 내용이 두 번 나온다. 내용이 같으면 무해하지만 문서 검토에서 일치를 확인해야 한다.

## 3. 초안에서 추론하거나 계산한 값(작성자 확인 필요)

1. **N24/P0.** 범위안에는 N/P 분모가 없다. g09 cases 정의상 N은 실제 SQLite, P는 protocol double이다. GU 24행에 protocol double 입력이 계획되어 있지 않아 N24/P0으로 적었다.
2. **계열 148+25=173.** 범위안에 없는 값이다. D27의 "D23~D27 계열130+18=148"에 신규25를 더했다(D23 43+D24 17+D25 43+D26 27+D27 18=148).
3. **BASE tree.** `git rev-parse fb6c500^{tree}` = `ed86588eee37c96f7efd8c198019ae9ea56ff7cc`. fb6c500의 CI 결과는 확인하지 못해 자리표시로 남겼다. U2가 먼저 공개되면 BASE와 tree를 다시 고정한다.
4. **AM2 "기존 감사5".** D27 절의 "기존 감사4 + D27 감사1"을 근거로 D24 `[:7]`·D25 `[:15]`·D26 `[:18]` 불변만 적었다. 감사 개수(5)는 본문에 쓰지 않았다.

## 4. 시험 범위에 대한 질문

1. **공개 S1 거부.** R2-04는 "`security.grants_legacy`·`security.consent.legacy`를 공개 S1에 주면 ValueError 유지"를 AM0 문구로 권했다. 그런데 GU 24행과 감사 어디에도 공개 `component_shape_wire`/`expected_shape_wire`가 두 legacy 이름을 거부하는지 직접 확인하는 행이 없다(M5는 `_IDENTIFIERS` 일반 확장만 다룬다). 초안은 "공개 S1 component가 아니다"까지만 쓰고 ValueError 주장은 넣지 않았다. 감사에 포함할지, 기존 H05~H07로 충분한지 결정이 필요하다.
2. **G1U+CONS2 local3.** golden family `G1U_CONS2`는 local3/local4를 구별하지 않는다. D28 profile은 `…_CONS2_LOCAL4`뿐이다. 유형 지정 `security_grants`+CONS2_LOCAL3이 None이라는 것을 고정하는 MATCH 행이 없다(GU019는 meta를 뺀 부분 CONS2다). 비목표에 "CONS2 local3"이 있으므로 의도된 생략인지 확인이 필요하다.
3. **시험 식별자.** R2-03은 "시험 식별자도 T 단독은 피한다"고 했다. 그런데 `r2/hand-wires.json`의 key는 `"GR_typed"`, `"T"`다. `_D28_HAND`로 옮길 때 key 이름을 바꿀지 구현 작성자가 정해야 한다.
4. **P1 보류 근거.** G1U-ORDER-01의 question 문구에 "P1 held by user decision UD-INSPECTOR-01"이 있다. 이 ID는 docs에서 0건이다. 초안은 ID 없이 "보류 중인 public inspector(P1)"로만 적었다.
5. **배정표의 원 순서 문구.** `docs/collaboration/assignments.md`의 V1-NEXT-SURVEY 행에도 "D27→public inspect_schema(path) 설계/격리 입증→G1U 투영 확장 순서"가 있다. U2 소유 파일이라 D28에서 고치지 않는다. 초안은 U2 뒤 별도 문서 commit에서 다룬다고만 적었다.

## 5. 자리표시 목록

g09-cases-d28.md:
- `<!-- BASE CI TBD -->`(범위·채택·BASE 첫 문단)
- `<!-- AM0 adoption record and re-review hash TBD -->`(같은 소절 끝 문단)
- `<!-- AM0 sealed bytes go here verbatim (root-adopted sha256 TBD) -->`(AM0 소절)
- `<!-- QUOTA hand budget TBD (plan seal) -->`(준비·손 oracle 소절 셋째 문단)
- `<!-- AM1 adoption record TBD -->`(D28-AM1 첫 문단)
- `<!-- AM1 trace TBD -->`(AM1 표 마지막 칸)
- `<!-- RESULTS TBD -->`(실행 결과 소절)

v1-gap-plan-d28.md:
- `<!-- BASE CI TBD -->`(첫 문단)
- `<!-- AM0 sha256 TBD -->`(셋째 문단)
- `<!-- ROLES TBD -->`(다섯째 문단 끝)
- `<!-- RESULTS TBD -->`(여섯째 줄)
