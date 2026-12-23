ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 6

> root 저장 메모: 하위 에이전트의 보고 .md 쓰기를 하네스가 막아, root가 반환 본문을 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 판정·반례·권고는 반환 본문 그대로다. root 판정은 `build/g-p16b-contract/decisions-r4.json`이다.

# G-P16b 계약 r3 비작성자 재확인 R3 (root 대리)

## 0. 검토 정보

| 항목 | 내용 |
| --- | --- |
| 배정 | root(rcy-claude04)를 대리하는 하위 에이전트의 비작성자 재확인이다. 작성자는 rcy-claude-pb이고 검토자는 작성자가 아니다. 같은 Claude끼리의 검토라 D06 예외에 해당한다 |
| 기준 | main `8e4e533843b2…` |
| 대상(raw sha256) | `r3/contract.md` `8dceda0e8a94dab6…`, `r3/cases.md` `6f9fe2a52a1b0e91…`, `r3/response.md` `5f62dd0dd1136908…`, `r3/report.md` `e7ffc901fcccda83…` |
| 입력 | R2 `71caee91…`, decisions-r1 `d6f3ac10…`, decisions-r2 `d88b463f…`, decisions-r3 `eec0f308…` |
| 방법 | 읽기 전용이다. 시험·Git 쓰기·네트워크·herdr는 0이다. stdlib로 RB·RT 시계 산술만 다시 셌다(저장소 밖 scratchpad의 임시 스크립트 1개) |

## 1. 기준·행 번호

- 계약이 인용한 행을 원문과 대조했다. 모두 맞다.
- 01b 영향 목록(integration 285·372·498·506·521, ui 700)도 맞다. 다만 R2-I1로 인한 영향 1곳이 빠졌다(R3-03).

## 2. R2 발견 10건 판정

| R2 | 판정 | 근거(r3) |
| --- | --- | --- |
| R2-01 | **CLOSED** | contract.md:155·:168·:172-175·:101·:197-199·:260, cases.md:174-176(KC-11~13), :232(PM-37) |
| R2-02 | **CLOSED**. 남은 경계는 R3-I1이다 | contract.md:88-99, cases.md:26·:46·:118-125(RR-36)·:236(PM-42) |
| R2-03 | **CLOSED** | contract.md:125-127·:170·:197·:202, KC-05·06, PM-38 |
| R2-04 | **CLOSED** | contract.md:164·:183·:244·:263, KB-43~46, KC-15, PM-39·40 |
| R2-05 | **CLOSED** | cases.md:17-22(곱 시계), RB-15·16, RR-39. UO BASE FAIL 5행을 손 추적으로 확인했다. UO-15는 PM-23의 검출 행으로 유효하다 |
| R2-06 | **CLOSED** | contract.md:248-250 |
| R2-07 | **CLOSED** | contract.md:152·:156-160·:164·:176-179·:223, TX-08, KC-14·16, KB-47, PM-43, X-02 |
| R2-08 | **CLOSED** | contract.md:45·:70-71·:213·:227-228, RR-43, PM-41 |
| R2-09 | **CLOSED** | contract.md:73·:110·:163·:171·:234-237, KC-10·17, RW |
| R2-10 | **CLOSED** | X-B 정의, RG-07·08, `audit_window`, KB 초기 상태, KC 접두, 회귀 목록, `_GUIDANCE`, R2-I2 근거 |

## 3. 손 반례 재실행

**R2 반례는 모두 이제 불가능하다.**
- R2-01 A는 KC-12에서 SAVED(AUTO)이고 POLITE 1이며, 상태가 고착되지 않는다.
- R2-01 B는 KC-11에서 RESTORED(AUTO)이고 POLITE 1이다.
- R2-01 재조회 변형은 KC-13에서 X가 표시된다.
- R2-02는 RR-36에서 표지 때문에 채택하지 않는다. save1은 CONFLICT/UNOBSERVED이고 쓰기는 0이다.
- R2-03은 KC-05에서 그림자에만 기록된다. save2는 I/O 없이 CONFLICT를 받아 Z를 덮지 않는다.

**새 순서 탐색.**

| # | 순서 | 결과 | 판정 |
| --- | --- | --- | --- |
| N1 | 요청 전에 채택된 재조회 RESTORED(X)가 훑는 중에 도착해 그림자에만 반영된다. 그 뒤 확정한다 | save1(rX)이 SAVED가 되어, 보지 못한 X를 덮는다 | R3-I1의 넓은 형이다. 행이 없다 → R3-01 |
| N2 | LOADING에서 훑기 없이 Enter를 누른다 | 자리표시 CPU_ONLY 저장이 저장된 X를 덮는다 | 한 키짜리 새 경로다 → R3-02 |
| N3 | INVALID → 훑기 → reset | 정해지지 않았다. BASE guard면 무동작이다 | → R3-03 |
| N4~N9 | REFUSED 채택, reset CONFLICT, 그림자 CONFLICT 중 닫기, generation 재사용, SAVED 뒤 revert, reset·닫기가 첫 요청인 경우 | 모두 안전하다 | — |

- 거짓 "저장됨" 알림이 나오는 순서는 찾지 못했다.
- 보지 못한 값을 덮는 경로는 N1·N2 둘이다. 둘 다 G16 의미 안이라 S3로 분류했다. 다만 계약 :23 문장은 거짓이 된다.

## 4. 분모·변이 재계산

| 단위 | 가족별 계산 | 합 |
| --- | --- | --- |
| 단위 1 | RB 16, RR 43, UO 15, PF 17, RT 8, TX 8, KC 17 | **124** |
| 단위 2 | KB 47, RG 8, RW 8 | **63** |
| 전체 | 단위 1 + 단위 2 = 187, G16 636 + 187 | **823** |

- 필수 변이는 38개(단위 1 27, 단위 2 11)이고 중복은 0이다. 38개 모두 검출 행이 있다.
- PM-39의 KB-46(닫기)은 파일만 보므로, 같은 bytes를 멱등 저장하는 변이는 살아남을 수 있다(R3-05).
- 시계 산술은 곱 모형으로 계산하면 RB 12칸이 모두 표와 같다(199×영구 = 399, 덧셈 모형이면 400). PM-25를 넣으면 199×199 행이 READY 대신 READ_BUSY가 되어 드러난다.
- PM-21 등가 선언과 #5 도달 불가 주장은 유효하다.
- BASE FAIL은 RB 6, UO 5, TX 8을 손 추적으로 확인했다. RR 43과 KC 17은 새 API이므로 FAIL이다.

## 5. 작성자 해석 권고

| ID | 권고 |
| --- | --- |
| R3-I1 | **조건부 수락.** 넓은 형 N1도 R3-I1에 포함된다고 적고, 행 1개(SAVED, 파일 = 훑은 값)로 고정한다. :23은 고친다. **root 대안:** 첫 요청의 lock에서, 재조회가 채택했지만 GUI가 아직 #4로 표시하지 않은 revision이 있으면 `chain.revision`을 None으로 되돌린다. 그러면 두 형이 모두 닫히고, RR-41 기대는 CONFLICT/UNOBSERVED가 된다 |
| R3-I2 | **조건부 수락.** RR-36의 lock spy 정의를 바로잡는다(표지 획득만 센다. GUI 획득은 표지 1회 + CONFLICT 채택 1회). 요청 2회 행을 더한다 |
| R3-I3 | **조건부 수락.** C-W2 입력 표지의 수명을 정한다 |
| R3-I4 | **수락** |

## 6. 단위·파일 집합

- 파일 집합은 닫혀 있다. 단위 1이 고칠 기존 행은 모두 단위 1 파일 안에 있다.
- 단위 1을 단독으로 공개할 때의 동작 문장(contract.md:43-46)은 사실이다.
- 다만 :23 불변식과 §2.3 회귀 목록의 단위 표시는 착수 전에 고친다.

## 7. 신규 발견

| ID | 심각도 | 요약 |
| --- | --- | --- |
| GP16B-R3-01 | S3 | :23 "사용자가 보지 못한 설정을 확정 저장으로 덮지 않는다, 예외 R3-I1 하나"가 실제 동작과 어긋난다. 어긋나는 경우는 G16 LOADING 중 확정, KC-01, N1이다. 실제 보장에 맞춘 문장은 "미관측 맹목 덮기 0"이다 |
| GP16B-R3-02 | S3 | LOADING 중 Enter 한 번이 자리표시 CPU_ONLY로 저장된 값을 덮는다. 이 경우를 다루는 행이 없다. 권고는 (i) LOADING 중 비BROWSING 명시 commit을 무동작으로 하거나, (ii) 지금 동작을 예외로 적는 것이다. 어느 쪽이든 KC 1행을 더한다 |
| GP16B-R3-03 | S3 | BROWSING 중 reset()이 정해져 있지 않다. 그래서 기존 G16-N reset 12행(integration :726-727)이 깨지는데, 영향 목록에 없다. INVALID에서 훑으면 재설정 버튼이 꺼진다. INVALID·FUTURE의 BROWSING 문구는 저장을 약속하지만 사실이 아니다. 권고는 (i) BROWSING이고 그림자 read_state가 INVALID이면 reset을 허용하거나, (ii) 무동작으로 두고 N 12행을 다시 기대로 쓰는 것이다. 공통으로 KC 1행과 TX 문구 리터럴을 더한다 |
| GP16B-R3-04 | S3 | 명세 정밀도 6건(아래) |
| GP16B-R3-05 | S3 | oracle 정밀도(아래) |
| GP16B-R3-06 | S3 | 문서 자기완결성과 단위 표시. r3가 r2 표와 정의에 기대는데, `build/`는 gitignore 대상이라 g16 문서에 전부 옮겨야 한다. §2.3 회귀 목록은 단위 1에도 적용된다 |

**R3-04 명세 정밀도 6건.**
1. 진입 generation은 "browse 직전(증가 전) generation"이다.
2. origin은 "진입 직전 current"이고, 훑는 중 RESTORED가 오면 R2-I3대로 바꾼다.
3. 닫힌 뒤의 browse·commit·revert는 무동작이다.
4. BROWSING 중 응답도 notify(announce=False)한다.
5. 입력 표지는 그 이벤트를 처리하는 동안만 유효하다.
6. `_Chain.adopt`는 재진입이 안 되는 lock을 쓴다. 그래서 한 임계 구역 안에서 필드를 직접 대입한다.

**R3-05 oracle 정밀도.**
1. RR-36 lock spy를 정의하고, 요청 2회 행을 더한다.
2. KB-46·Escape의 "저장 0"은 store save 호출 수(spy)로 정의한다.
3. U 재기대 문장을 고친다(INVALID·FUTURE·SAVE_FAILED는 REFUSED·FAILED이고 ASSERTIVE).
4. PM-27 이름을 바로잡는다.
5. RR-40에 fake monotonic·sleep을 주입한다.
6. X-B1 시간은 약 8 s로 적는다.

## 8. 안전

- 비밀, 네트워크, 녹음 경로에 새 경로는 0이다.
- R2-02와 R2-03이 지적한 덮기는 닫혔다.
- N1과 N2는 worker가 관측한 뒤의 확정이고 G16 의미 안이다.
- 단위 1 착수를 막는 S2 이상은 없다. R3-01과 R3-03은 경우의 수를 봉인하기 전에 반영하기를 권한다.

## 9. 한계

- 시험은 실행하지 않았다. 반례는 손 추적이다.
- Qt 신호 사실은 지식에 근거했다. RG에서 실측해야 한다.
- BASE FAIL 수와 시간은 실측하지 않았다.
