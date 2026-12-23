ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 4

> **root 저장 메모.** 하위 에이전트의 .md 쓰기를 하네스가 막아서, 반환 본문을 root가 저장했다. 읽기 전용 검토라 대조할 증거 파일은 없다. 판정·근거·요구는 반환 본문 그대로다. root 판정은 `build/g-p13b-contract/decisions-r2.json`에 있다.

# G-P13b 계약 r2 비작성자 재확인(root 대행)

- **검토자.** root(rcy-claude04)를 대행하는 비작성자 재확인 에이전트다. 작성자 rcy-claude-p9가 아니다. 같은 모델끼리의 검토이며(D06 예외), 인간 전문가 검토나 실장비 검증을 대체하지 않는다.
- **대상.** `build/g-p13b-contract/r2/`. 아래 sha256은 작성자 보고 §5와 모두 일치했다. 모든 파일이 LF(CR 0)다.
  - `report.md` `dfbbc75f1b85fcae…`(DRAFT_READY)
  - `contract.md` `ea769387…`
  - `cases.md` `79b38c94…`
  - `response.md` `3e8d7a80…`
  - `work/case_ids.py` `edbb4630…`
  - `work/case-ids.json` `597b5ce0…`
- **입력.** r1 검토 `46d4c627…`, root 판정 `decisions-r1.json` `3325bf91…`.
- **기준.** main `e76cf56`. `9b7ad0a..e76cf56` 사이에 src에서 바뀐 것은 `schema.py`와 `ui/privacy.py`뿐이다. 수명 경로는 바뀌지 않았다.
- **방법.** 읽기 전용이다. git 조회, 표준 라이브러리 `python -I` 독립 집계, sha256만 실행했다. pytest·변이·모달·모델·네트워크는 0이다.

## 1. 판정 요약

| ID | 등급 | 요지 |
| --- | --- | --- |
| GP13B-R1-01 ~ R1-13 | — | 13건 모두 **CLOSED**(§2) |
| GP13B-R2-01 | S3 | C-a4 ⓐ에서 "users 판정 → retire → 새 복제"를 한 lock 구간으로 묶는다는 규정이 없다. 그래서 retire가 no-op이 되는 경쟁에서는 freeze 꼬리가 낯선 이름이 섞인 옛 사본을 공유로 돌려준다. 제품에서는 도달하지 않는다 |
| GP13B-R2-02 | S3 | §4 진행 중 표가 G-P09b 변경 파일을 `ui/main.py`로만 적었다. 실제로는 `ui/privacy.py`도 포함된다. 이 파일은 c-e 공통 oracle과 F-01 key의 출처다 |
| GP13B-R2-03 | S3 | C-a7 문구: "복제 직후 free는 reserve − 할당 여유"는 등식이 아니라 하한이다. "파일 3~4개"도 적게 잡은 값이다(Whisper는 최대 8개). 결론은 그대로다 |
| GP13B-R2-04 | S3 | D13 A에 조건이 빠졌다: 줄 수 유지, 그리고 "동작 0"을 확인할 oracle(AST 동일). `artifacts.py`의 뒤쪽 줄을 인용하는 문서가 아직 살아 있다 |

S2 이상은 0이다. S3 4건은 계약 문서를 고치면 닫히고, 구현 착수를 막지 않는다. 제품 안전 쪽 S0·S1도 0이다.

## 2. R1 지적 재판정

| ID | 판정 | 근거 |
| --- | --- | --- |
| R1-01 S2 | **CLOSED** | 대조 위치는 option 2다(contract.md:95, `_decode` 뒤, try 밖). 이 위치에서는 `except ProviderError`(`process.py:240-241`)가 code를 보존하므로 D7 A가 성립한다. 파일 집합은 8개이고 `tests/unit/test_diarization.py`를 포함한다(:96-107). fake 3곳의 적응도 코드와 맞다: `_success_child` `:271`, `_spawn_probe` `:322`, `make_child` `:506`(`args[6]` = description). 바꾸지 않는 곳 세 군데의 이유도 맞다. 위치 변이 MGb-8은 필수다 |
| R1-02 S2 | **CLOSED** | 해제 절차 ①~⑤와 C-a3이 적혀 있다. A-17은 hook 안에서 획득하고 `is`·users 1·sealed·release 뒤 CLOSED를 본다. A-18은 역순으로 DISK_RESERVE를 본다. 필수 변이는 MLA-10·MLA-17이다. hook 위치 함정과 `join(5)` 규약도 맞다 |
| R1-03 S3 | **CLOSED** | C-a4 ⓑ는 판정 (가)와 같고, A-07과 MLA-11·12가 있다. 남은 경쟁 세부는 R2-01로 넘겼다 |
| R1-04 S3 | **CLOSED** | 인자표는 7축에 구동·경쟁·사본 수를 더했다. Ω→F→E와 축약 근거, 공용 예비량 함수(C-a6, MLA-13·14)가 있다. 빠졌던 분할 5종(볼륨 등급, 조회 경로, 다중 사본, 역할, listdir 오류)에 모두 행이 생겼다 |
| R1-05 S3 | **CLOSED** | 임계는 `free < reserve − 256 MiB`이고, 두 볼륨 등급 모두 경계 행이 있다(A-10~13). 손 계산도 일치한다 |
| R1-06 S3 | **CLOSED** | 변이 정의가 맞다. ME-1은 지역 span, ME-2는 `Yes \| Cancel`·`!= No`, ME3는 `main.py:772`, ME4는 `attestationChanged.emit(None)`이다. 모달 중 `_tick` 값이 들어가 E는 18행이다 |
| R1-07 S3 | **CLOSED** | F-02는 `[0, 0, 2000]`이고 MF-5가 잡는다. F-01은 요약 key 불변을 단언한다. MF-4는 checkpoint 쪽만 남겼다 |
| R1-08 S3 | **CLOSED** | G-03은 다른 bytes를 쓴다. G-04와 G-05를 나눴다. G-06은 손 literal이다. MGb-3을 삭제했다. G-01은 `by_hand`를 쓴다 |
| R1-09 S3 | **CLOSED** | 단위 d를 분리했다. c는 c-e·c-f·c-i로 나눠 공개할 수 있다 |
| R1-10 S3 | **CLOSED** | 기준이 e76cf56이다. I4의 근거가 HEAD 순서와 맞다. 진행 중 표가 있다. 다만 G-P09b 행의 누락은 R2-02로 넘겼다 |
| R1-11 S3 | **CLOSED** | I6·§3.3에서 c-f는 autouse fixture로 vault를 먼저 바꾸고, a는 `world` fixture의 가짜 vault를 쓴다 |
| R1-12 S3 | **CLOSED** | (가)~(바)를 판정 완료 표로 옮겼다. 새 결정은 D13·D14·D16이다 |
| R1-13 S3 | **CLOSED** | `case_ids.py`가 표에서 센 값과 §0의 주장을 대조한다 |

## 3. 산술·ID 재계산(독립 스크립트)

- **행.** 50행이고 ID는 모두 고유하다. 층은 unit 28, ui 22다.
  - A 21(unit 19 / ui 2)
  - G 7(unit)
  - E 18(ui)
  - F 2(ui)
  - I 2(unit)
- **번호와 순서.** 가족마다 번호가 연속이다. E는 직적 순서다. 저장소에 `G13B-` ID 충돌은 0이다.
- **축약.** A-S 12 → 10 → 4, A-L 16 → 12 → 5, A-R1 16 → 6이다. 손으로 다시 세었고, 합계 21이 맞다.
- **경계값.** 4 GiB는 reserve 1073741824, 임계 805306368이다. 100 GiB는 reserve 10737418240, 임계 10468982784다.
- **필수 변이.** 33개(a 19 / b 6 / c 8)다. 모든 변이에 검출 행이 있다.

## 4. 필수 변이 손 추적과 등가 재검토

각 변이가 해당 행에서 실패하는 이유를 손으로 따라갔다.
- a 수명: MY8·MY1
- a 이름 목록: MLA-1·2·11·12
- a 해제 판정: MLA-3·7·13·14·16·4·5·6·9·8·15
- a 경쟁: MLA-10·17
- b: MGb-1·8·2·5·7·9
- c: MX1, ME-1·2·3·4, MF-1·4·5

새 등가 변이는 0이다. 다만 다음 두 가지를 기록해 둔다.
- **MGb-2.** 제품 경로에서는 description digest와 evidence digest가 항상 같아서 등가다. 시험 seam(G-03)으로만 판별된다. 구현 보고에 이 점을 적기를 권한다.
- **MLA-13 괄호의 "식 복제".** 동작 변이가 아니다. 구현 검토에서 정적으로 확인할 항목이다(O-2).

## 5. 새 결정 D13·D14·D16

| ID | 판정 | 이유 |
| --- | --- | --- |
| D13 A | **조건부 동의(R2-04)** | 주석이 G13R1-04의 오해를 그대로 담고 있다. B로 가면 G13R1-04가 반만 닫힌다. 파일 겹침은 0이고, 주석을 단언하는 시험도 0이다 |
| D14 A | **동의** | 같은 함수 `_exact_listing`이 같은 code를 낸다. 화자 child의 이름 목록 거부도 이미 이 code다. hash 불일치(`DIARIZATION_MODEL_CHECKSUM`)와의 구분도 유지된다 |
| D16 A | **동의** | 미완료 결과에는 turns가 없다. B는 child 오류 code를 덮어 진단을 잃는다. A의 범위는 `_decode`의 config 결속과 같다. G-07과 MGb-7이 둘을 가른다 |

## 6. 새 지적

### GP13B-R2-01 · S3 — C-a4 ⓐ의 판정과 표 제거가 한 lock 구간이 아니다

`_retire`(`_artifact_io.py:768-773`)는 lock을 다시 잡는다. 이때 `users != 0`이거나 `_BUNDLES.get(record) is not use`이면 아무것도 하지 않는다. 그 사이에 재사용 경로(`:819-822`)가 users를 올리면, freeze 꼬리(`:824-833`)가 옛 사본을 공유로 돌려준다.

**요구.**
- ⓐ·ⓑ 판정과 표 제거를 한 `_LOCK` 구간에서 한다.
- pop은 `users == 0 and _BUNDLES.get(record) is use`일 때만 하고, 닫기는 lock 밖에서 한다.
- 조건이 맞지 않으면 ⓑ(거부)로 간다.
- 행·변이는 선택이다.

### GP13B-R2-02 · S3 — 진행 중 표의 G-P09b 파일 누락

contract.md:177에는 G-P09b 파일로 `ui/main.py`만 있다. 실제 목록(`g09-migration-backup-cases.md:388`)에는 `ui/maintenance.py·main.py·privacy.py`가 있다.

**요구.**
- 표에 `ui/privacy.py`를 더한다.
- 공개 시점 재확인 목록에 c-e 공통 oracle(`_fact_epochs`·`_command_nonces`)과 F-01 key를 넣는다.

### GP13B-R2-03 · S3 — C-a7 근거 문구의 정밀도

**요구.**
- "free는 reserve − 할당 여유"를 "이상"으로 고친다.
- 파일 수 상한을 역할별로 적는다(Whisper 최대 8개).
- 결론은 그대로다.

### GP13B-R2-04 · S3 — D13 A의 조건

`gs04-provider-facts-cases.md:36`과 untracked `g09a-readiness-review.md:84`가 `artifacts.py`의 뒤쪽 줄을 인용한다.

**요구.**
- 정정 주석을 `:37-39`의 3줄 안에서 끝낸다(줄 수 불변).
- 검증에 두 가지를 더한다: 전후 `ast.dump` 동일, diff는 `#` 줄뿐.
- 단위 d의 유형 칸에 "정책·설계(문서 정정) + src 주석 1파일"이라고 적는다.

## 7. 관찰(등급 없음)

- **O-1.** `refresh_cleanup`에서 해제를 먼저 하고 그다음 `cleanup_pending()` 집계를 하기를 권한다.
- **O-2.** C-a6의 "식 한 벌"은 정적 확인 항목이다.
- **O-3.** MLA-10에서 객체 동일성만 빼는 부분 변형은 A-17이 잡지 못한다. 선택 행 후보다.
- **O-4.** 작성자 보고는 `decisions-r1.json`을 LF로 표기했다. 실제는 CRLF(CR 23)이고, hash는 원본 bytes 기준이다.
- **O-5.** A-17의 hook은 준비 획득 뒤에 건다.

## 8. 안전과 단위 경계

- 네트워크, 다운로드, 비밀은 0이다. 가짜 vault가 의무다.
- 녹음 경로는 바뀌지 않는다. 해제는 users 0인 사본만 닫는다.
- 다른 bytes를 실행하는 경로는 0이다. 모두 거부 쪽으로 실패한다.
- 단위 경계는 다음과 같다.
  - d는 별도이고 조건은 R2-04다.
  - c는 나눠 공개할 수 있다.
  - a → b는 직렬이다.
  - c-e·c-f는 X1·G11b가 공개된 뒤 HEAD 기준으로 다시 고정한다.
  - CI는 windows-latest다.

## 9. 동의하는 사항

재감사 8항목의 file:line이 e76cf56 bytes에서 맞다. OBS-13b-2의 48행과 (e) helper 함정도 맞다.

## 10. 보지 않은 것

- 시험, 변이, 실제 모달, Qt escape 규칙, NTFS hardlink·junction, 해제 시간은 실행하지 않았다.
- 손 추적은 정적 추론이다.
