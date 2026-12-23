# G16 / G-P16 장치 실행 정책 저장·복원 계약안

상태: **구현 완료 — G16 IMPLEMENTATION_READY, 독립 검토·C00 통합 대기**. 계약 작성 w5:p8 Codex(기준 `90c612378e0cdb991319098124f9139fac4817fd`), 구현 Claude(C00 배정 G-P16, 기준 `b6da7e0`). C00 결정 ①–⑤를 승인 조건(실제 진입점 `run()` 배선 시험)과 함께 반영했다. 1–9절은 승인된 계약안이며 구현·설계 결정·실행 결과는 §10이다. Narrator 실사용·실장비·다른 PC 복원·실제 G-P09 backup 대조는 외부 게이트로 남는다.

G-P16b-1(G16R-01~04 단위 1: 읽기 상한 재시도, 미관측 저장 CONFLICT, 위치 자리 판정, 훑기·확정 상태기계와 재조회 API)의 자기완결 경우의 수와 구현 결과는 §11이다(r2 보강 §11.13, r3 보강 §11.14). 비작성자 재확인 대기이며, 단위 2(main.py 배선)는 아직 없다.

## 1. 요구·위험·직접 확인한 근거

정본은 `docs/implementation/v1-gap-plan.md`의 G-P16 행과 G-P11 재대조에 대한 C00 결정 ⑤(나)다. 장치 정책을 비밀이 아닌 일반 설정으로 저장한다. 매번 CPU_ONLY로 초기화하여 사용자가 고른 Ollama 실행 정책을 잃는 문제를 해결하되, 저장된 정책을 전송 동의·모델 확인·비용 승인으로 사용하지 않는다. 녹음은 설정 I/O·AI 실패와 독립한다.

다음 줄번호는 작업 트리 src가 아니라 **`git show 90c6123:<경로>`로 읽은 코드**다. 미완성 G-P15b·G-P07 변경을 커밋된 구현처럼 인용하지 않는다.

| 기준 근거 | 직접 확인한 사실과 계약 영향 |
| --- | --- |
| `90c6123:src/recoryn/ui/main.py:267` | 콤보박스 항목은 CPU_ONLY, GPU_ONLY, GPU_WITH_CPU_FALLBACK_ALLOWED 순이다. 저장·복원 연결이 없어 CPU_ONLY가 초기값이다 |
| `90c6123:src/recoryn/models/resources.py:61` | 실제 정책 문자열은 위 세 가지다. AUTO 문자열은 허용되지 않는다. GPU_ONLY는 GPU 부재 시 거부하고 fallback 정책만 CPU를 허용한다 |
| `90c6123:src/recoryn/ui/ai_bridge.py:169` | 전사 준비 때 GUI에서 정책을 읽어 worker closure로 전달한다. 새 설정을 작업 도중 위젯에서 다시 읽는 경로를 만들지 않는다 |
| `90c6123:src/recoryn/ui/ai_bridge.py:222` | 로컬 STT 키는 모델 digest와 **선택된 실제 device**로 구성된다. 정책 enum·저장 revision을 추가하지 않는다. 실제 device가 달라지면 기존 계획 키가 달라지는 사실과 구별한다 |
| `90c6123:src/recoryn/ui/ai_bridge.py:286` | 요약은 privacy의 실행 준비를 사용한다. 설정 복원이 동의·비용 준비를 생략하게 해서는 안 된다 |
| `90c6123:src/recoryn/ui/main.py:79`, `:101` | 녹음 제어와 미확정 목록용 worker pool이 있다. 설정 디스크 I/O를 GUI나 녹음 제어 pool의 긴 작업으로 넣지 않는다 |
| `90c6123:src/recoryn/ui/main.py:1155`, `90c6123:src/recoryn/cli.py:21` | 기본 library root는 LOCALAPPDATA 아래지만 명시 root도 지원한다. 아래 권고의 사용자·PC 설정 위치는 library root 선택과 독립한다 |
| `90c6123:src/recoryn/storage/_safe.py:73`, `:95`, `:155`, `:192` | 중복 키·타입·크기 검사, 로컬 경로·열기 identity 검사, 임시 파일/fsync/replace 패턴이 있다. 마지막 helper는 기존 JSON의 schema를 먼저 검증하므로 손상 파일을 묵시 수선하는 수단으로 사용하지 않는다. 디렉터리 fsync/전원 장애 내구성 보장은 없다 |
| `90c6123:docs/architecture-v1.md:91`, `:205`, `:235` | 의미 Job과 실행 조정을 구별하고, CPU 무동의 전환을 막으며, 키·헤더·본문을 일반 설정/로그/지원 번들에 넣지 않는다 |

계약 근거는 별도로 구분한다. G-P11 `§개정 요청` 2·3·6은 Ollama strict 차단, 정책 저장의 후속 분리, 명시 계속의 새 snapshot을 요구한다. G-P07 §3.5와 실행 결과의 `execution_policy` 탐색 행동은 정책 위치로 이동할 뿐 값을 변경·저장하지 않는다. 둘 다 90c6123에 구현되어 있다는 뜻이 아니다. G-P09 §3·§5와 개정은 backup 구성요소 정본을 정하므로 아래 제외 결정을 인계한다.

주요 위험은 이전 정책 소실(S2), 손상 설정의 권한 완화·기존 작업 변경(S2), 설정 오류가 녹음 시작을 막는 회귀(S1)다. 정책 설정은 같은 사용자 권한의 악성 프로그램에 맞서는 보안 권위가 아니다.

## 2. 권고 계약: 범위·형식·API

### 2.1 저장 범위와 정책 이름

**사용자·PC 단위, library root와 독립한 일반 설정 파일**을 권고한다. Windows 위치는 `%LOCALAPPDATA%/Recoryn/preferences/device-policy.json`이다. LOCALAPPDATA가 없거나 안전한 로컬 절대 경로로 판정할 수 없으면 임의 cwd/모델 폴더로 대체하지 않고 CPU_ONLY·저장 위치 확인 필요를 표시한다. OS 경로 resolver는 주입 가능하게 하여 시험이 실제 사용자 설정을 읽거나 쓰지 않게 한다. 실행 중 임의 파일 경로를 입력받아 로드하지 않는다.

파일은 UTF-8 JSON, 최대 **4,096 bytes**이며 허용 필드는 다음 둘뿐이다.

```json
{"schema_version":1,"execution_policy":"CPU_ONLY"}
```

- v1 수락은 version의 정확한 int 1(bool 제외), policy의 정확한 str 세 enum 중 하나를 요구한다. 누락·추가 키·중복 키·NaN·잘못된 UTF-8·비객체·초과 길이는 거부하고 float를 v1 version/policy로 수락하지 않는다. **parse 가능한 객체의 version이 정확한 int이고 1보다 크면 v1의 나머지 키·policy 타입 검사보다 먼저 FUTURE_VERSION으로 보존**한다. 미래 형식의 추가 필드·다른 policy 구조를 v1 손상으로 오인해 재설정으로 덮지 않는다. 이 헤더 검사에는 JSON의 합법적 float를 전역 거부하는 기존 strict_json을 그대로 쓰지 않는다. 미래 본문에 `[0.5]` 같은 값이 있어도 실행 정책으로 해석하지 않고 보존한다. 추가 키의 값이 비밀이어도 파서 오류/로그에 값을 복사하지 않는다.
- UI의 **AUTO는 GPU_WITH_CPU_FALLBACK_ALLOWED의 표시 별칭**이다. 네 번째 정책을 만들지 않고 파일·ResourceRequest에는 기존 enum을 쓴다. literal `AUTO` 저장 입력은 타입상 문자열이어도 미지원 값이다. UI는 “AUTO — GPU 우선, CPU 사용 허용”으로 뜻을 드러낸다.
- CPU_ONLY/GPU_ONLY는 이 PC의 owned 추론 약속이다. REMOTE에는 “이 PC의 장치 정책 적용 안 됨”, Ollama에는 G-P11의 server_unknown/사전 차단을 그대로 표시한다. 저장 성공을 GPU 실행 가능·서버 GPU 보장으로 표시하지 않는다.

### 2.2 읽기 결과와 안전 실패

신규 `app/device_policy.py`에 frozen `PolicyPreference`와 `PolicyReadResult`, `PolicyWriteResult`, `DevicePolicyStore`를 제안한다. `load()`는 예외가 MainWindow 생성으로 전파되지 않는 안전 결과를 반환한다. `save(policy, *, observed_revision)`·`reset_invalid(policy, *, observed_revision, confirmed)`는 worker에서만 파일을 변경한다. revision은 안전하게 읽은 원본의 digest/identity 또는 ABSENT를 나타내는 충돌 검사용 값이며 Job/config identity가 아니다. 임의 caller가 전달한 blob을 그대로 저장하지 않는다.

| 입력/상황 | 현재 실행 기본값·상태 | 원본 설정 처리 |
| --- | --- | --- |
| 파일 없음 | CPU_ONLY / DEFAULT | 읽기만으로 파일 생성하지 않음 |
| 정상 v1 | 저장한 enum / RESTORED | 읽기·복원은 저장 이벤트가 아님 |
| 손상·타입/알 수 없는 enum·옛 미지원 version | CPU_ONLY / INVALID | 자동 재작성·삭제 없음. 사용자 명시 재설정 전 보존 |
| 미래 version | CPU_ONLY / FUTURE_VERSION | 읽기 전용. save/reset 모두 덮어쓰기 거부, 지원 버전 앱 또는 사용자의 별도 파일 정리 안내 |
| I/O·경로·잠금 문제 | CPU_ONLY / UNAVAILABLE | 녹음·로컬 CPU 요청 가능. 설정 원문/예외 경로를 오류 본문으로 노출하지 않음 |
| 다른 앱/worker가 원본을 바꿈 | 현재 메모리 값 유지 / CONFLICT | observed revision 불일치 저장 거부·재조회 안내. 새 파일을 옛 UI 확인으로 덮지 않음 |

이 상태는 **설정 표시 상태**이며 새 Job 오류 코드가 아니다. 초기 확인 중에는 CPU_ONLY와 “설정 확인 중”을 보여 준다. 초기 설정에 의존하는 AI 준비는 미접수 안내로 잠시 보류할 수 있으나 녹음·정지·복구·삭제 UI를 보류하지 않는다. 사용자가 확인 중 명시 정책을 선택하면 그 선택을 현재 실행에 적용하고 옛 load 응답은 폐기한다. 파일 오류가 ResourceRequest에 None/임의 enum을 넣는 사유가 되지 않는다.

### 2.3 쓰기·경쟁·실패

정상 설정에서 사용자가 콤보박스를 **실제로 활성화한 선택**을 저장한다. 프로그램의 초기 복원·poll·탭 탐색은 저장하지 않는다. 바뀐 정책은 현재 실행의 새 요청에 즉시 적용하고 “저장 중”으로 표시한다. 저장 실패에는 “현재 실행: <정책> · 저장 안 됨, 다음 시작에 유지되지 않을 수 있음”을 표시한다. 이미 캡처된 작업 정책을 롤백하거나 녹음을 중단하지 않는다. 사용자가 명시 선택한 AUTO와 손상 파일에서 자동으로 AUTO를 복원하는 것을 구별한다.

- 설정 전용 직렬 worker와 사용자·PC 설정 위치의 **협력 프로세스 간 잠금**을 사용한다. 잠금 대기는 monotonic 상한 2초, GUI·Library root mutex·JobStore/security transaction 밖이다. 새 의존성 설치 없이 표준 라이브러리의 OS 잠금으로 구성한다. 같은 경로의 load/save/reset은 이 경계를 공유하고, revision 재검사와 replace 사이에 협력 writer가 끼지 못하게 한다. 악성 동일 권한 앱의 임의 파일 치환을 완전히 방어한다는 주장은 하지 않는다.
- 읽기와 쓰기 전에 비로컬 namespace/UNC/네트워크 매핑을 판정하여 거부하고, 로컬 경로의 구성요소·reparse/hardlink·열기 identity를 확인한다. 비로컬 경로를 먼저 realpath/stat으로 해석하지 않는다. 기존 작은 안전 파일 helper를 재사용하되 private Library journal/잠금을 복제하지 않는다.
- 검증된 새 payload만 같은 디렉터리의 고유 TEMP 파일에 쓰고 short write 검사→file fsync→원자 replace 순으로 게시한다. 이전 파일은 replace 전까지 유지된다. 성공은 완전한 v1 파일 게시까지이며 전원 장애 내구성 보장은 아니다. TEMP 정리 실패는 알려 주되 원본 설정이나 임의 경로를 지우지 않는다.
- 손상/옛 형식 설정은 일반 선택만으로 덮지 않는다. “설정 재설정”에서 현재 정책·손상 파일 교체 범위를 안내하고 기본 No·Esc 취소를 거쳐야 한다. 같은 revision과 지원 가능한 대상인지 worker에서 다시 검사한다. 미래 version과 검사할 수 없는 경로는 이 동작으로 우회하지 않는다.
- 같은 프로세스 저장은 선택 순서대로 직렬 처리한다. load 응답·save 응답에 UI generation을 붙여 늦은 응답이 새 선택·새 저장 상태를 덮지 못하게 한다. 다른 앱의 revision 충돌은 자동 덮어쓰기 재시도로 숨기지 않는다. 닫힌 창으로 돌아온 callback은 무시하며 저장 결과를 AI 자동 실행 신호로 쓰지 않는다.

## 3. 실행 snapshot·동의·계획 동일성

MainWindow는 안전한 현재 enum과 메모리 generation을 제공하고 G-P11a의 ResourceRequest 조립은 준비 시 이를 **한 번** 캡처한다. 저장 중/저장 실패도 현재 사용자가 고른 유효 enum을 바꾸지 않는다. QUEUED/RUNNING의 request/Attempt는 이후 UI 변경·디스크 재읽기로 수정하지 않는다. 디스크 저장 revision·시각·schema version·policy enum을 결과 config_key에 추가하지 않는다.

G-P07의 명시 계속은 현재 정책을 새 실행 snapshot으로 캡처하되 expected_job_id/version과 같은 입력·의미 키 검사, 실제 reader 종료 ACK를 유지한다. BLOCKED 일반 재요청은 자동 resume하지 않고, REMOTE_UNKNOWN은 계속으로 재개하지 않는다. **정책만 바뀌고 같은 의미/실제 device인 경우** 처리한 실시간 청크 재전송·요약 checkpoint 상실이 없어야 한다. 로컬 STT에서 실제 device가 달라지는 경우는 기존 `digest:device` 계약에 따라 CONTINUE_PLAN_CHANGED일 수 있으며 G-P16이 키에서 device를 제거하지 않는다.

G-P11 표의 REMOTE 적용 제외, Ollama CPU_ONLY/GPU_ONLY 차단, LOCAL_SHERPA의 GPU 미지원, profile UNKNOWN 실행 허용을 재정의하지 않는다. CPU_ONLY로 안전 실패하면 Ollama가 차단된다는 사실과 정책 설정 위치를 명확히 알린다. 경고를 없애려고 AUTO를 자동 선택하지 않는다. 정책 복원은 live STT checkbox, 모델 확인, grant/SendPermit, 키 reference, 가격/예산·UNKNOWN 정산 상태를 복원하지 않는다.

## 4. UI·비밀·G-P09 인계

기존 AI 실행 정책 control에 접근성 이름 “AI 실행 정책”, 설명 “새 요청에 적용, 진행 중인 작업은 기존 정책 유지”를 둔다. 현재 실행 정책과 저장 상태를 별도 label로 표시한다. 저장 중/손상/미래/저장 실패를 색만으로 구별하지 않는다. Tab/화살표/Enter/Space로 선택하고 설정 재설정은 별도 버튼·기본 거부 확인이다. 같은 상태 poll은 새 알림·디스크 쓰기를 만들지 않는다. G-P07 `execution_policy` 탐색은 탭/초점 이동만 하며 저장하지 않는다. G-P12의 접근성 adapter가 먼저 있으면 그 API에 연결하고 새 알림 체계를 중복 구현하지 않는다. Narrator 실사용 검증은 외부 게이트다.

파일은 policy/version만 담는다. credential 값·reference·provider endpoint·본문·모델 경로·grant·비용 상태·사용자 식별자를 추가하지 않는다. Credential Manager/SQLite에 정책을 중복 저장하지 않는다. 로드 오류의 원문 JSON/예외 문자열을 로그·진단·export에 넣지 않는다. 정책 같은 안전 enum의 상태 설명과 비밀/원문 기록을 구별한다.

**G-P09 backup 구성요소에는 넣지 않는 안을 권고**한다. 사용자·PC 자원 설정이므로 library/project bundle·restore/import·미디어 export·지원 번들로 옮기지 않는다. 같은 PC에서 다른 library를 열거나 restore하면 현재 PC의 유효 설정을 쓰고, 설정이 없는 새 PC라면 CPU_ONLY다. 어느 경우에도 가져온 bundle 값으로 현재 정책·grant·permit을 승격하지 않는다. G-P09b에 다음을 인계한다: preferences 디렉터리 제외, bundle에 해당 이름/필드가 있어도 정책으로 자동 채택 금지, 새 root의 권한 세대 규칙 유지. G-P16은 새 DB component/migration을 요구하지 않는다. 실제 G-P09 backup/restore 통합 대조는 그 단위의 후속 시험이며 여기서 fake PASS로 완료 처리하지 않는다.

## 5. 입력 분할·계획 분모

유한 대표 8가족을 전수로 계획한다. 각 가족 안의 Ω=F이며 거부 입력도 분모에 포함한다. 가족끼리 입력 축을 모두 곱한 전체 시스템 전수라고 주장하지 않는다. 각 ID는 한 의미 trace이고 내부 여러 assertion/같은 행의 계층 교차 확인을 중복 합산하지 않는다.

| 가족 / 유일 ID | 대표 입력 Ω=F | 계획 행 | 독립 oracle |
| --- | --- | ---: | --- |
| L / G16-L-001…096 | 파일 입력24 × library A/B2 × 첫 열기/재시작2 | 96 | 같은 PC의 다른 library에서도 저장 enum, 오류는 CPU_ONLY와 정확한 상태, 읽기 부수효과0 |
| P / G16-P-01…32 | 경로8 × read/save2 × 권한 정상/거부2 | 32 | 비로컬 접근0, 링크 거부, 오류가 창/녹음으로 전파되지 않음 |
| W / G16-W-001…108 | 기존 enum3 × 새 enum3 × 쓰기 결과6 × 같은 실행/재시작2 | 108 | 완전한 옛/새 JSON만 존재, 실패 과장0, 현재 명시 선택과 다음 시작 값을 구별 |
| S / G16-S-001…180 | 옛 정책3 × 새 정책3 × Job 단계5 × backend4 | 180 | 불변 snapshot·같은 의미 키·명시 계속·UNKNOWN 금지·독립 권한 검사 |
| R / G16-R-01…72 | 명명 순서8 × 옛 정책3 × 새 정책3 | 72 | 늦은 load/save callback이 새 선택을 덮지 않음, 창 닫힘·협력 writer 충돌 |
| F / G16-F-01…32 | 기존 설정 상태8 × 동작4 | 32 | 미래/검사불가 보존, 손상 재설정은 확인·revision 일치만, No/Esc 쓰기0 |
| U / G16-U-01…80 | UI 상태10 × 실제 키4 × 동일poll/새 의미2 | 80 | label·초점·중복 알림·저장 호출 수와 fail safe 안내 |
| N / G16-N-01…36 | 정책3 × load/change/reset3 × canary 종류4 | 36 | 저장 allowlist, secret/vault/SQLite/전송/모델 factory0, 녹음 독립 |
| **합계** | 96+32+108+180+72+32+80+36 | **636** | 구현·실행0 |

L24는 순서대로 파일 없음/정상CPU/정상GPU/정상fallback/빈파일/깨진JSON/잘못된UTF-8/중복키/배열/version누락/version0/version2/version=True/version="1"/policy누락/policy=None/policy=True/policy=1/미지원문자열/literal AUTO/추가키/정상JSON+공백 총4095/총4096/총4097 bytes다. 마지막 경계는 valid JSON 뒤 허용 공백으로 길이만 바꾼다. 이름이 다른 invalid 입력을 하나의 “전부 예외” assertion으로 합치지 않는다.

P8은 fixed 로컬/상대/UNC/extended namespace/device namespace/network mapping/reparse/hardlink다. 권한 거부 flag는 거부 경로에서는 도달하지 않아야 하는 가짜 OS 응답이며 그 조합을 제외하지 않는다. removable/RAM disk·상위 링크 변형은 같은 허용/거부 규칙의 속성 보강으로 별도 ID 접두사에 기록한다.

W6은 성공/TEMP열기거부/short write/fsync실패/replace실패/협력잠금timeout이다. fault hook에 도달하지 않는 멱등 경로라면 호출0도 검증한다. 재시작은 새 store 인스턴스로 실제 TEMP 파일을 읽으며 기존 메모리 enum을 expected로 사용하지 않는다. 별도 정리 경고 보강은 G16-X- ID로 구분하며, rename 뒤 이미 사라진 TEMP의 unlink 실패를 불가능한 기본 조합으로 넣지 않는다.

S의 단계5는 준비/QUEUED/RUNNING/알려진 BLOCKED/REMOTE_UNKNOWN, backend4는 CT2-STT/SHERPA-화자/OLLAMA-요약/REMOTE-STT다. 각 행은 변경 전 요청, 사용자 선택, 변경 후 새 요청 또는 명시 계속의 trace다. 실제 장치 선택과 정책 enum을 분리한 손작성 기대표를 쓴다. 같은 의미 키 유지 행과 실제 device 변경으로 계속 거부되는 행을 함께 관측한다. 지원되지 않는 정책/backend도 거부 행이다. G-P11 자원 탐지 조합 전체를 여기서 재계수하지 않는다.

R8은 (1) load응답→선택→save응답, (2) 선택→load응답→save응답, (3) 선택→save응답→옛load응답, (4) 선택1/저장1완료→선택2/저장2완료, (5) 선택1→선택2→옛save1응답→save2응답, (6) 두 저장은 순서대로 commit했으나 GUI 응답2→응답1, (7) 저장 중 창닫힘→늦은 응답, (8) 다른 프로세스의 revision 변경→옛revision 저장 거부다. 정책쌍이 같아도 중복 이벤트/알림·쓰기 수를 관측한다. 앞3개는 선택<save라는 DAG의 linear extension 3개이며, 나머지5개는 명명 경합 trace다. 모든 길이의 명령열 전수라고 부르지 않는다.

F8은 미래기본/미래+추가필드/미래+v1과다른policy타입/깨진JSON/현재형식타입오류/UTF-8오류/경로·권한검사불가/정상설정, 동작4는 load/일반선택저장/확인한재설정/취소한재설정이다. 취소는 No/Esc를 같은 trace 안에서 각각 확인한다. 오류가 겹치면 비로컬·경로검사→bounded read→문법/중복/객체형식→version 타입·미래판정→현재version의 필드집합·policy 타입·enum 순으로 안전 판정하며, 읽을 수 없는 파일을 정상 부재로 취급하지 않는다. 미래3상태 모두 FUTURE_VERSION이고 모든 쓰기/재설정 경로에서 원본 bytes를 보존한다.

U10은 확인중/기본값/복원됨/저장중/저장됨/손상/미래/저장실패/충돌/창닫힘이다. 키4는 Tab/Enter/Space/화살표이며 실제 Qt 입력으로 control·reset·탐색을 통과한다. N4는 key 값/credential reference/grant 표식/비용·본문 표식이다. 작은 비민감 canary를 전달한 오류와 관련 패널 fake를 두고 저장 파일·오류 label·캡처 로그·내보내기/지원 번들 경계에 원문이 없음을 확인한다.

## 6. 독립 oracle·기존 시험·계층

- load 기대표는 제품 parser/enum 변환/정책 표를 import하지 않고 문자열과 고정 bytes로 손작성한다. 파일 hash는 표준 hashlib를 쓸 수 있으나 제품 serializer를 expected 파일 생성에 사용하지 않는다. 저장한 payload의 **정확한 두 키와 타입**, 다음 인스턴스가 읽은 값, 이전 파일 bytes 불변을 함께 대조한다.
- ResourceRequest fake는 요청마다 캡처한 enum을 기록한다. Job 상태·config_key·checkpoint·청크 호출 수·grant/비용 fake의 호출 수를 독립 관찰한다. 정책만 바꾼 실시간 요청에서 이미 처리한 청크 재전송0, 같은 의미 요약 checkpoint 유지가 핵심이다. REMOTE/Ollama의 권한 차단과 UNKNOWN 재전송 금지는 설정 성공과 별개로 검사한다.
- Event/barrier로 R의 순서를 강제하고 GUI thread의 파일/잠금 호출을 spy로 거부한다. 잠금 경합은 두 store thread와 소유 subprocess로 검사하며 자식 PYTHONPATH와 import origin이 TEMP 사본임을 확인한다. 잠금 timeout은 fake monotonic으로 경계를 검증하고 CI 속도에 의존하는 짧은 sleep assertion을 만들지 않는다.
- 작은 실제 TEMP 파일·fault writer로 W/F/P를 검증한다. 실제 사용자 설정·Credential Manager·GPU·weights·Ollama 서버·네트워크·설치를 사용하지 않는다. fake recorder의 start/submit/stop이 설정 손상·저장 대기 중에도 완료됨을 N에서 확인한다. 이것을 실제 장치 검증으로 집계하지 않는다.
- `90c6123:tests/unit/test_models.py::test_gpu_policy_has_no_silent_fallback`은 scheduler의 기존 세 정책 동작이며 저장/재시작 검증은 아니다. `tests/ui/test_gpu_runtime_ui.py::test_gpu_only_without_gpu_shows_the_reason`은 기존 오류 표시 회귀다. G-P11a의 신규 `test_resource_policy_ui.py`와 G-P07의 `test_blocked_reason_ui.py`는 선행 구현 후 실제 node를 연결한다. 아직 없는 시험 결과를 PASS로 옮기지 않는다.

신규3파일은 unit에 L/P의 순수 분할·독립 ID manifest, integration에 W/R/F/N의 파일·재시작·협력 process, UI에 S/U·일부 N의 실제 Qt/fake service를 배치한다. 같은 ID의 교차 assertion을 중복 집계하지 않는다. 계획 manifest 636과 수집/실제 assertion ID를 비교해 missing/duplicate/extra=0, skip0을 수락 조건으로 한다. 보강 행은 G16-X- 접두사로 분리한다. 새3시험 합계 **60초** 게이트, 초과 시 축약 전에 측정값·최적화/축약안을 C00에 보고한다.

## 7. mutation 계획

정상본 PASS 뒤 OS TEMP의 pyproject/src/tests/scripts/packaging 사본에서 하나씩 실행한다. PYTHONPATH를 사본 src로 고정하고 자식 import origin도 확인한다. assertion 실패만 검출이며 수집/import/권한/timeout은 invalid다. 실제 workspace 파일을 변이하지 않는다.

| ID | 명명 결함 | 검출 목표 |
| --- | --- | --- |
| M01 | 정상 저장값을 읽지 않고 항상 CPU_ONLY | L/W 재시작 |
| M02 | 손상 입력을 AUTO로 복원 | L/F 안전 기본값 |
| M03 | version의 bool을 int로 수락 | L 정확한 타입 |
| M04 | literal AUTO·미지원 enum을 정상 저장 | L/N 정확한 allowlist |
| M05 | 미래 version을 v1으로 자동 덮어씀 | F 원본 bytes 보존 |
| M06 | TEMP/replace 없이 원본 직접 쓰기 | W 중단 전후 완전한 파일 |
| M07 | short write/fsync 실패를 저장 성공으로 표시 | W/U 정확한 결과 |
| M08 | 늦은 load 응답의 generation 검사 제거 | R 새 선택 보존 |
| M09 | 옛 save 응답이 새 상태를 덮음 | R/UI 최신 상태 |
| M10 | 정책 enum·저장 revision을 config_key에 추가 | S 청크 재전송0/checkpoint 유지 |
| M11 | 실행 중 ResourceRequest를 현재 UI 값으로 수정 | S queued/running snapshot |
| M12 | 정책 선택으로 BLOCKED를 암묵 resume | S G-P07 명시 계속 |
| M13 | REMOTE_UNKNOWN 계속 허용 | S UNKNOWN/dispatch0 |
| M14 | 복원 완료를 AI 자동 실행·grant 복원으로 연결 | N 독립 권한·호출0 |
| M15 | 임의 필드/오류 원문을 설정·로그에 기록 | L/N canary·두 키 schema |
| M16 | 설정 I/O·잠금 대기를 GUI/녹음 제어 경로로 이동 | R/N thread spy·녹음 독립 |
| M17 | 협력 잠금/revision 재검사 제거 | R/F 두 writer·미래 파일 보호 |
| M18 | 저장 실패로 MainWindow 생성/녹음·기존 snapshot 실패 | N 창/원본·진행 작업 보존 |

## 8. 정확한 제안 쓰기 범위·착수 순서

**9파일**을 제안한다. 지금 허용은 이 문서 하나다. 구현은 **G-P07 → G-P11a push 뒤 C00 신호**로 착수한다. G-P11b·G-P12·G-P13과 ai_bridge가 겹치므로 동시에 쓰지 않고 C00가 순서를 고정한다. G-P11b/G-P12가 먼저 들어오면 그 snapshot·a11y·ACK 변경을 보존한다.

| 종류 | 파일 |
| --- | --- |
| 신규 source1 | `src/recoryn/app/device_policy.py` |
| 기존 UI2 | `src/recoryn/ui/main.py`, `src/recoryn/ui/ai_bridge.py` — 설정 control·worker·snapshot 조립만 |
| 신규 시험3 | `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`, `tests/ui/test_device_policy_ui.py` |
| 신규 시험 격리1 | `tests/ui/conftest.py` — 정책 resolver를 각 시험 TEMP로 격리, 제품 초기화/실제 load를 무조건 성공 fake로 우회하지 않음 |
| 선행 UI fixture1 | `tests/ui/test_resource_policy_ui.py` — G-P11a 뒤 초기 load 대기·명시 선택 fixture만 적응 |
| 문서1 | `docs/testing/g16-device-policy-cases.md` |

90c6123에는 tests/ui/conftest.py가 없음을 확인했다. G-P11a 착수 후 새 파일 충돌 여부를 다시 확인한다. 목록 밖 기존 fixture의 실제 실패가 나오면 최소 변경과 근거를 먼저 요청한다. jobs/failures·models/resources·app/ai·security·storage·cli·G-P09 문서는 이번 쓰기 범위 밖이며 기존 API로 snapshot 연결이 불가능하면 구현 전에 보고한다.

수락: 새3시험·case ID/시간·mutation18, tests/ui 전체·G-P02/P02b/P03/P06/P07/P11a 회귀, ruff check/format·`python -m mypy src/recoryn scripts packaging`, 정확한 선행 HEAD+허용파일 TEMP 사본에서 전체 오프라인 회귀와 CI 동등 coverage 전 묶음이다. 시험은 `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, 고유 OS TEMP basetemp, `-W error::ResourceWarning`을 사용한다. 별도 독립 검토와 C00 통합이 필요하다.

## 9. 대안·C00 결정 요청

| 대안 | 장점 | 한계/권고 |
| --- | --- | --- |
| 매번 CPU_ONLY·저장 안 함 | 가장 단순 | 승인된 G-P16 문제를 해결하지 못함 |
| 사용자·PC JSON / 권고 | 작은 명시 schema·정확한 타입/버전·다른 library에도 같은 PC 정책 | worker·협력 잠금·오류 상태 필요, 다른 PC로 자동 이식하지 않음 |
| library 내부 설정·backup 포함 | 프로젝트별 선택·복원 편의 | PC 자원 설정이 다른 PC로 옮겨져 혼동, root별 초기값 소실. 선택하면 G-P09 component/restore 검증 추가와 분모 재산정 필요 |
| QSettings/레지스트리 | Qt 저장 기능 재사용 | 저장 위치·형식/미래 version·타입 검증을 별도 정의해야 함. headless 단위 시험·명시 backup 제외 증거가 복잡 |
| SQLite/Credential Manager | 기존 store 재사용 가능 | 비밀 아닌 한 enum에 DB migration/비밀 저장소 의존을 추가함. 녹음 시작을 그 오류와 결합할 이유 없음 |

C00 결정 요청: **①사용자·PC JSON 위치·AUTO 별칭·기본 CPU_ONLY, ②비동기 복원/저장과 현재 선택·저장 결과 분리, 손상 명시 재설정/미래 보존·협력 잠금, ③정책은 새 snapshot에만·config_key 불변 및 G-P07 계속 경계, ④G-P09 backup 구성요소 제외와 후속 인계, ⑤9파일·636행·mutation18·새3시험60초·직렬 착수**. 최종 문서 점검에서 미래 형식의 추가 필드/타입도 보존하는 F 8행을 더해 중간 보고의 628행을 636행으로 보완했다. 이 문서 작성으로 제품 구현/보안/실장비 검증이 완료된 것은 아니다.

## 10. 구현 결과 (G-P16, 기준 `b6da7e0`)

### 10.1 C00 결정과 적용

| 결정 | 적용 |
| --- | --- |
| ① 사용자·PC JSON·AUTO 별칭·기본 CPU_ONLY | `%LOCALAPPDATA%/Recoryn/preferences/device-policy.json`(`user_location`), 두 키 v1 payload, 화면 별칭 “AUTO — GPU 우선, CPU 사용 허용”. 파일·ResourceRequest에는 세 enum만 쓴다 |
| ② 비동기 복원/저장·현재 선택과 저장 결과 분리·손상 명시 재설정·미래 보존·협력 잠금 | 설정 전용 QThreadPool(최대 1), “현재 실행: <정책>”과 저장 상태를 한 label 안에서 분리한 문장, 손상일 때만 활성인 “설정 재설정”(기본 아니요), FUTURE_VERSION은 save/reset 모두 REFUSED, OS byte-range 잠금(msvcrt/fcntl)·monotonic 2초 상한 |
| ③ 새 snapshot에만·config_key 불변·G-P07 명시 계속=새 snapshot | bridge의 `_selected_policy()` 요청당 1회 캡처를 유지한다. config_key와 CT2 `digest:device` 키에 정책·revision을 넣지 않는다. 계속은 기존 G-P07 경로가 현재 선택을 새 snapshot으로 캡처한다 |
| ④ G-P09 backup 제외 | 설정은 library root 밖 사용자·PC 위치다. DB component/migration을 추가하지 않는다. G-P09b 인계는 §4 그대로다 |
| ⑤ 9파일·636행·mutation 18·새3시험 60초·직렬 착수 | §10.5–10.7. `tests/ui/test_resource_policy_ui.py`는 적응이 필요 없어 변경하지 않았다 |

### 10.2 파일별 구현

- `src/recoryn/app/device_policy.py`(신규): `PolicyPreference`·`PolicyReadResult`·`PolicyWriteResult`·`DevicePolicyStore`(+`PolicyIo`, `PolicyLock`)와 GUI 측 `PolicyController`·`PolicyView`·`status_text`. 읽기 판정은 §5 F 순서(크기 → 문법·중복 키·UTF-8·NaN → 객체 → version 누락 → 정확한 int>1 미래 → 미지원 version → 필드 집합 → policy enum)다. UNC·`\\?\`·`\\.\`는 문자열만으로, 네트워크·알 수 없는 드라이브는 `GetDriveTypeW`(0/1/4)만으로 거부하고 열지 않는다. 로컬 경로는 `storage._safe.check_path`로 reparse/hardlink를 거부한다. 쓰기는 같은 디렉터리의 고유 TEMP → short write 검사 → fsync → `os.replace`다. replace의 공유 위반은 **그 호출 안에서만** 잠금 상한까지 재시도하고 실패는 FAILED이며 지속 상태를 남기지 않는다(GS02R-01 교훈). TEMP 정리 실패는 `WRITE_FAILED_TEMP_LEFT`로 구분한다. 같은 bytes면 쓰지 않고 SAVED(멱등)다. revision은 sha256(원본)+크기 또는 ABSENT다. 읽기는 잠금 파일·디렉터리를 만들지 않는다.
- `src/recoryn/ui/main.py`: `PolicyComboBox`, `default_policy_store()`, `user_window()`, `MainWindow(policy_store=...)`, 상태 label·재설정 버튼, 설정 worker, 닫기 처리.
- `src/recoryn/ui/ai_bridge.py`: 접근성 설명만 변경(“새 요청에 적용, 진행 중인 작업은 기존 정책 유지”, AUTO 의미, 저장 위치, 기존 “자동으로 바뀌지 않음” 유지). `_selected_policy()`는 그대로 `currentText()`(enum)를 캡처한다.
- `tests/ui/conftest.py`(신규): tests/ui의 모든 MainWindow가 창마다 TEMP의 실제 `DevicePolicyStore`를 쓰도록 `default_policy_store`만 교체한다. 제품 초기화와 실제 load/save는 그대로 실행되며 LOCALAPPDATA도 TEMP다.

### 10.3 설계 결정 (C00 승인, 조건 포함)

1. **store=None은 메모리 전용**: store 없이 만든 창은 `default_policy_store()`가 정하며 기본값 None은 읽기·쓰기 0, “이 창은 설정을 저장하지 않음”(NO_STORE)이다. 통합 시험·도구가 만드는 창은 사용자 설정을 건드리지 않는다.
2. **실제 진입점 배선(C00 조건)**: `run()` → `user_window(library)` → `MainWindow(library, policy_store=DevicePolicyStore.for_user())`. G16-X-01은 LOCALAPPDATA를 TEMP로 돌리고 `QApplication.exec`만 대체해 `run()`을 두 번 실행한다. 첫 실행은 DEFAULT/CPU_ONLY에서 실제 ↓ 키로 GPU_ONLY를 저장하고 파일이 정확히 v1 GPU_ONLY bytes다. 두 번째 실행은 RESTORED/GPU_ONLY다. “run()이 None을 넘기는” 변이 M19를 검출한다.
3. **conftest**는 factory만 창별 TEMP 실제 store로 바꾼다. 항상 성공하는 fake로 우회하지 않는다.
4. **콤보 AUTO 별칭·enum 호환**: 표시 텍스트는 별칭, `currentText()`는 item data(enum), `setCurrentText(enum|표시 문자열)`은 data를 먼저 찾는다. 기존 호출부와 G-P11/G-P07/G-P12 시험은 수정 없이 통과한다.
5. **프로그램 선택 규칙**: `currentIndexChanged`는 사용자·프로그램 모두 현재 실행에 즉시 적용하고 generation을 올린다. 늦은 초기 load 응답은 그 선택을 덮지 않고 저장도 하지 않는다(G16-X-02). 복원 값 적용은 guard로 선택 이벤트를 다시 만들지 않는다.
6. **저장은 사용자 `activated`에서만**: Qt는 닫힌 콤보의 화살표 키에도 `activated`를 내므로 키보드 선택도 사용자 선택으로 저장한다(U Arrow 행). 복원·poll(tick)·Tab·G-P07 `execution_policy` 탐색은 저장하지 않는다(U Tab/same 행, S 준비 행의 탐색 확인).
7. **worker 측 revision 사슬**: load가 FIFO로 먼저 관측 revision을 기록하고, 직렬로 대기한 저장은 앞 저장의 새 revision을 이어받는다. CONFLICT 이후 이미 대기하던 저장은 자동 덮어쓰기 대신 CONFLICT로 보고한다. 사용자가 충돌 표시를 본 뒤 다시 고르면 새 관측 revision으로 저장한다.
8. **늦은 응답**: 저장 응답은 최신 ticket만 반영하고, load 응답은 그 뒤 저장 요청이 있으면 상태를 덮지 않는다. 닫힌 창의 응답은 무시하되 이미 시작된 쓰기는 shutdown의 `waitForDone`으로 끝까지 완료한다(U CLOSED 행의 파일은 v1 CPU_ONLY).
9. **손상·미래 파일에서의 일반 선택**: 현재 실행에는 적용하고, 저장 요청은 worker의 store가 잠금 안에서 다시 판정해 거부한다(RESET_REQUIRED/FUTURE_VERSION, 원본 bytes 불변). 그 사이 표시는 잠시 “저장 중”이다. 재설정은 손상 상태에서만 활성이며 확인(기본 아니요·Esc) 뒤 같은 revision일 때만 교체한다.
10. **알림**: G-P12 adapter(`a11y.qt_announce`, POLITE/ASSERTIVE)를 쓰고 같은 (상태, 정책)은 다시 알리지 않는다. 손상·미래·위치 문제·저장 실패·충돌은 ASSERTIVE다. 상태는 문장으로 구별한다. CPU_ONLY/GPU_ONLY에는 “로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)”을 덧붙이며 AUTO를 자동 선택하지 않는다.

### 10.4 시험 fixture 해석·편차

- U의 Enter/Space는 실제 키로 재설정 버튼에 도달한다. Enter=예, Space=아니요 응답으로 배치했고 두 키 모두 확인창 1회·중복 실행 0이다. No/Esc 각각의 쓰기 0은 F 취소 행이 같은 trace에서 확인한다.
- U 행은 같은 창의 콜백(`_policy_submit`, `_show_policy`)에 행마다 새 PolicyController를 묶어 상태를 만든다. 생성자 배선은 S 환경·CLOSED 창·X-01이 실제 생성자로 확인한다. U store는 GUI thread 호출을 즉시 실패시키는 감시를 둔다.
- S의 CT2 장치 계획은 이 fixture의 GPU 없음 손작성 표(CPU_ONLY/AUTO→cpu, GPU_ONLY→DEVICE_UNAVAILABLE)로 `scheduler.prepare`를 대체한다. G-P11 자원 탐지는 재계수하지 않는다. 거부 조합의 옛 capture는 같은 backend의 허용 정책으로 접수한 뒤 거부 capture를 보관한다(G11 Ua 주석의 “이 빌드 이전 capture”). CT2 행은 같은 의미 키를 공유하므로 행별 request nonce를 bridge가 기억하는 방식으로 둔다.
- S 환경은 창 타이머를 멈추므로(결정적 tick), 그 tick이 하던 삭제 이력 주기 감사(창 `HistoryAuditCoordinator`, 5초 요청 간격)를 S 행마다 시작에서 창의 `_request_history()`로 명시 구동한다. 감사가 due인지는 창 coordinator가 정하고, 감사가 시작됐으면 응답 전달까지 기다린 뒤 행마다 `deletion_history_status()`가 READY임을 단언한다. 정책 선택·요청·Job 동작이 아니므로 분모와 oracle은 그대로다. 이 구동이 없으면 S 구간이 초기화 때 영수증의 시작 후 30초를 넘는 실행에서 영수증이 만료되고, 그 뒤 S의 claim·block_pending·명시 계속(resume)이 실행 시간만으로 HISTORY_UNAVAILABLE로 거부된다(fail은 acknowledgement 경로라 거부되지 않는다). TEST-G16S-AUDIT-01의 영수증 수명 6초 기제 시험에서 BASE 원 fixture는 FAIL이었고(개수는 실행 속도에 따라 다르다, 예: 26), 수정본은 180 PASS였다.
- 구현으로 확인한 G-P07 동작: CAPABILITY(PV)로 BLOCKED된 Ollama 작업도 명시 계속 대상이다. 현재 선택이 AUTO이면 새 snapshot으로 재접수되고, CPU_ONLY/GPU_ONLY이면 준비 전 PV로 기존 Job BLOCKED가 유지된다(T30 규칙과 같음). 초기 시험 기대값의 오류였고 제품 변경은 없다.
- P의 network mapping은 `GetDriveTypeW` 응답(4)을 fake로 주어 마운트 표 조회 1회 외 접근 0을 확인한다(실제 공유 미사용). reparse는 실제 NTFS junction, hardlink는 실제 hardlink다.
- W 잠금 timeout은 fake monotonic이다. 실제 프로세스 간 잠금 경합은 보강 X-04(자식 import origin=사본 src), 두 store 동시 저장은 X-05다.
- N의 녹음 독립은 실제 `RecordingService`·Library에 fake PCM block을 넣어 설정 worker가 막힌 동안 start/submit/stop 완료를 본다. 실제 장치 검증으로 집계하지 않는다.
- 보강 행(분모 636 밖): X-01 진입점 배선, X-02 프로그램 선택 호환, X-03 복원 시 AI 요청·준비·Job·dispatch 0과 접근성 이름/설명/별칭, X-04 프로세스 간 잠금, X-05 동시 저장, X-06 LOCALAPPDATA 없음(CPU_ONLY·위치 확인 필요·cwd 대체 0), X-07 NaN/Infinity·float version(미래로 오인 0), X-08 그 사이 다른 앱이 고친 손상 파일의 확인 재설정=CONFLICT와 미확인 재설정 I/O 0, X-09 TEMP 정리 실패 보고(`WRITE_FAILED_TEMP_LEFT`, 그 TEMP만 남김), X-10 충돌 전에 대기한 두 저장의 쓰기 0, X-11 worker 응답 누락의 안전 실패.

### 10.5 시험 배치·case ID 감사·시간

| 파일 | 정식 행 | 보강·manifest | 수집 node |
| --- | --- | --- | ---: |
| `tests/unit/test_device_policy.py` | L96·P32 | 분모 manifest 1 | 129 |
| `tests/integration/test_device_policy.py` | W108·R72·F32·N36 | X-02·X-04–X-11, manifest 1 | 258 |
| `tests/ui/test_device_policy_ui.py` | S180·U80 | X-01·X-03, manifest 1 | 263 |
| 합계 | **636** | 14 | **650** |

수집된 매개변수 ID를 손으로 쓴 계획 집합(L/W/S 세 자리, 나머지 두 자리)과 대조한 감사 결과 missing 0·duplicate 0·extra 0·skip 0이다(가족별 F32·L96·N36·P32·R72·S180·U80·W108). 신규 3파일은 정확한 사본에서 650 passed, **19.93초**다(60초 게이트). 기대값은 모두 손작성 bytes·문자열·표이며 제품의 parser·enum 표·label·serializer로 만들지 않는다. N은 vault·SQLite 호출을 **설정 worker thread에서만** 실패시키는 감시로 load·save·reset 전 구간을 덮고(녹음 thread의 SQLite는 허용), 저장 경로에 SQLite 호출을 넣은 즉석 변이를 N 24행이 검출했다.

### 10.6 mutation

OS TEMP의 `pyproject.toml`·`src`·`tests`·`scripts`·`packaging` 사본에서 한 번에 하나씩 적용했다. PYTHONPATH는 사본 src이며 매 변이 전에 `recoryn.__file__`이 사본 아래인지 확인했다. 판정은 pytest 종료 코드 1·failed>0·error 0·assertion 실패 줄 존재일 때만 KILLED다. 작업 트리 파일은 변이하지 않았다.

| ID | 명명 결함(적용 위치) | 결과 | 검출 행(예) |
| --- | --- | --- | --- |
| M01 | 정상 값을 읽어도 항상 CPU_ONLY (`_observe`) | KILLED 118 | L 정상 입력·W 재시작 |
| M02 | 손상 입력을 AUTO로 복원 (`_observe`) | KILLED 80 | L 손상 입력 |
| M03 | version bool을 int로 수락 (`classify`) | KILLED 4 | L version=True |
| M04 | literal AUTO·미지원 enum 저장 (`PolicyPreference`) | KILLED 36 | N AUTO 저장 거부 |
| M05 | 미래 version을 일반 저장으로 덮음 (`_write_locked`) | KILLED 3 | F 미래 3상태 선택 저장 |
| M06 | TEMP/replace 없이 원본 직접 쓰기 | KILLED 72 | W short write·fsync·TEMP 거부, N |
| M07 | 쓰기 실패를 SAVED로 표시 | KILLED 60 | W 실패 결과, N 저장 실패 |
| M08 | 늦은 load 응답 guard(ticket·generation) 제거 | KILLED 19 | R 선택→load, X-02 |
| M09 | 옛 save 응답이 최신 상태를 덮음 | KILLED 9 | R 선택1→선택2→옛 응답 |
| M10 | 정책을 config_key·CT2 키에 추가 (bridge) | KILLED 16 | S 명시 계속 재접수 |
| M11 | 선택 시 capture된 ResourceRequest를 현재 값으로 수정 | KILLED 144 | S QUEUED/RUNNING/BLOCKED capture 동일성 |
| M12 | 선택이 BLOCKED를 암묵 계속 (`_policy_activated`) | KILLED 26 | S 선택 단독 요청·준비 0 |
| M13 | REMOTE_UNKNOWN 계속 허용 (bridge) | KILLED 2 | S REMOTE_UNKNOWN 계속 거부 |
| M14 | 복원 완료를 AI 실행으로 연결 (`_show_policy`) | KILLED 1 | X-03 |
| M15 | 손상 파일 원문을 로그에 기록 | KILLED 24 | N canary·로그 |
| M16 | 설정 I/O를 GUI thread에서 실행 (`_policy_submit`) | KILLED 80 | U(store의 GUI thread 감시) |
| M17 | revision 재검사 제거 | KILLED 15 | R 다른 프로세스 변경 |
| M18 | 저장 실패를 예외로 전파 (controller) | KILLED 21 | U 저장 실패, N |
| M19 (C00 조건) | `run()`이 store None을 넘김 (`user_window`) | KILLED 1 | X-01 |

19/19 KILLED, error 0이다. UI 대상 M10–M14·M16·M19는 최종 UI 시험본, integration 대상 M01–M09·M15·M17·M18은 X-06–X-11 추가 직전 integration 시험본으로 실행했다(그 뒤 변경은 시험 함수 추가뿐이다). 첫 회차에서 M12는 생존했다. 기본 fixture에서 동의 준비가 CONSENT_REQUIRED로 멈춰 암묵 계속이 재접수까지 가지 않았고, S가 “선택 자체가 요청·준비를 만들지 않음”을 관측하지 않았다. S에 동의 준비가 가능한 상태에서도 선택 단독으로는 요청·준비·config가 0임을 확인하는 단계를 넣어 검출했다. M19는 처음에 FileNotFoundError(무효 판정)로 실패해, X-01이 창의 store 경로를 먼저 assertion으로 확인하도록 고쳤다. M13은 S의 REMOTE_UNKNOWN 행 중 계속 대상이 설정되는 2행에서만 검출된다. REMOTE_UNKNOWN 계속 금지의 주 검증은 G-P07 시험이다. 보강 즉석 변이로 저장 경로의 SQLite 호출(N 24행)과 멱등 생략 제거(R 같은 정책쌍·W 51행)도 검출됨을 확인했다.

### 10.7 회귀·coverage·정적 검사

정확한 사본은 `git archive b6da7e0`에 허용 9파일만 덮어쓴 OS TEMP 트리다. 기준 트리와의 차이는 신규 6파일과 `main.py`·`ai_bridge.py` 2개뿐이다(`test_resource_policy_ui.py`는 기준과 동일). PYTHONPATH와 `recoryn.__file__`은 사본 src이고, 자식 프로세스 import origin은 X-04가 확인한다. `QT_QPA_PLATFORM=offscreen`, `-p no:cacheprovider`, 고유 TEMP basetemp, `-W error::ResourceWarning`을 썼다.

| 검사 | 결과 |
| --- | --- |
| CI 동등 전체(`--cov=recoryn --cov-branch --cov-fail-under=85`) | **25,306 passed**, failures·errors·skipped 0, 1,567.0초, 전체 coverage 92.62% |
| `scripts/check_coverage.py coverage.json` | domain·capture·jobs·storage·security·content·all 전부 PASS(all line 93.96%·branch 88.66%) |
| `src/recoryn/app/device_policy.py` coverage | 95.89%. 미실행은 비 Windows `fcntl` 분기, `try_lock`의 예외 정리 분기, 경로 검사 예외 변환 일부, store 없는 창의 사용자 선택 분기 |
| tests/ui 전체(conftest 포함) | 2,949 passed, 121.0초 |
| 신규 3파일 | 650 passed, 19.93초 |
| ruff check·ruff format --check | 통과(205파일) |
| `python -m mypy src/recoryn scripts packaging` | 93 source files, issue 0 |

G-P02/P02b/P03/P05/P06/P07/P11a/P12 회귀는 전체 실행에 포함된다. 기존 `MainWindow(library)` 호출부(tests/integration 등)는 store 없음이므로 사용자 설정을 읽거나 쓰지 않는다. 시험 중 GUI 진입점 `run()`을 부르는 것은 X-01뿐이며 LOCALAPPDATA를 TEMP로 돌린다.

### 10.8 남은 위험·미검증

- 외부 게이트: Narrator 등 화면 읽기 프로그램 실사용, 실제 네트워크 드라이브·로밍 프로필·다른 Windows 사용자, GPU 실장비에서 GPU_ONLY 계속 시 키 변화, 다른 PC로 옮긴 library의 실제 복원, 실제 G-P09 backup/restore 대조(G-P09b 인계).
- 저장 완료는 완전한 v1 파일의 replace 성공까지다. 디렉터리 fsync가 없어 전원 장애 내구성은 보장하지 않는다.
- 잠금은 협력 잠금이다. 잠금을 존중하지 않는 같은 권한 프로그램의 파일 치환은 revision 재검사 범위에서만 감지하며 완전 방어를 주장하지 않는다.
- 손상·미래 파일에서 일반 선택을 하면 worker 판정 전까지 잠시 “저장 중”이 보인 뒤 거부 상태로 돌아온다.
- U 행은 행마다 controller를 새로 묶는 fixture를 쓴다. 생성자 배선은 S·CLOSED·X-01이 따로 고정한다.

## 11. G-P16b-1 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·훑기와 확정(구현, 단위 1)

- **상태:** 구현 작성 rcy-claude-pa(구현 작성자)이고, 비작성자 검토를 기다린다. 계약 작성자는 rcy-claude-pb다.
- **기준:** main `8e4e533`. G16 기존 분모는 636이다.
- **근거:** 계약 r3(contract `8dceda0e…`, cases `6f9fe2a5…`), root 판정 decisions-r1~r4, 비작성자 재확인 R3(ACCEPTABLE S3 6).
  - decisions-r4의 조건은 구속력이 있으며 모두 반영했다(§11.1.9).
- **자기완결(R3-06):** 계약과 사례 문서 r2·r3는 `build/`(버전 관리 밖)에 있다. 그래서 이 절은 구현에 필요한 표와 정의를 모두 옮겨 적는다. 단위 2의 예정 범위도 §11.10에 옮겼다.
- **봉인:** 이 절의 11.1~11.11은 코드보다 먼저 쓴 경우의 수 봉인본(sha256 `14e5e988f2a003f1ed895f2ff4ce9f6e5fb4eeecb316e3a037e55f82e30d3f74`)과 본문이 같다. 절 번호만 11.x로 바꿨다. 구현 결과는 §11.12다.
- **원칙:** 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 계산하지 않는다. revision 기대는 시험 안에서 `hashlib.sha256(bytes).hexdigest() + ":" + str(len(bytes))`로 따로 계산한다.

### 11.1 단위 1 계약(구현이 따를 명세)

#### 11.1.1 범위와 불변

- **파일 집합(닫힘):**
  - `src/recoryn/app/device_policy.py` 전체(store, controller 상태기계, 재조회 일정과 활성화 API, 훑기·확정 API, 문구, 응답 우선순위)
  - `tests/unit/test_device_policy.py`, `tests/integration/test_device_policy.py`
  - `tests/ui/test_device_policy_ui.py`의 01b 영향 1곳(:700)
  - `docs/testing/g16-device-policy-cases.md`
  - `src/recoryn/ui/main.py`는 바꾸지 않는다(단위 2).
- **G16 불변:**
  - 녹음·시작·AI guard와 독립이다.
  - 설정 I/O는 직렬 worker에서만 한다.
  - 안전 실패는 CPU_ONLY다.
  - 미래·손상 파일은 보존한다.
  - 정책은 새 snapshot에만 적용하고, config_key는 바꾸지 않는다.
  - 복원·재조회는 AI 요청·준비·Job·dispatch·consent를 만들지 않는다.
  - 네트워크는 0이다.
  - 비밀·SQLite·로그·내보내기에 정책 원문은 0이다.
  - 전원 장애 내구성은 주장하지 않는다.
- **덮기 불변(R3-01, 계약 :23 교체):** **미관측 맹목 덮기 0.** 모든 저장은 요청 전에 worker가 만든 관측과 비교하거나, 그렇지 않으면 `UNOBSERVED`를 돌려준다.
  - 예외 1: G16 시작 load의 의미(`select_load_save`). 시작 load work가 FIFO로 먼저 관측을 채택한다. 사용자가 그 결과를 보기 전에 확정한 저장도 그 관측과 비교한다.
  - 예외 2: KC-01(LOADING 중 훑은 뒤의 확정). 예외 1과 같은 이유다.
- **단위 1만 공개된 사이의 동작:**
  - main.py는 그대로다. `activated`가 `select(user=True)`, 곧 browse 뒤 commit이므로 G16과 같이 저장한다.
  - 표시 없는 `currentIndexChanged`는 `select(user=False)`, 곧 program browse다.
  - 재조회 poller는 붙지 않는다(`enable_retry_poll` 미호출). 그래서 재조회 일정도 "잠시 뒤 다시 확인합니다" 꼬리도 없다.
  - load 안의 읽기 상한 재시도(C-R1)는 바로 효과가 있다.

#### 11.1.2 C-R1 load의 읽기 일시 거부 상한 재시도

- **위치:** 재시도는 `load()` 경로의 관측에만 둔다. save·reset의 잠금 안 사전 관측은 재시도하지 않고 `FAILED/IO_ERROR`다(RB-13·14).
- **잠금:** load는 협력 잠금을 쥔 채 관측한다(`_acquire(create=False)` 성공 시). 잠금 파일이 없으면 잠금 없이 읽는다.
- **deadline 둘:** 잠금 대기와 읽기 재시도는 **각각** `lock_timeout`(2.0 s) deadline을 가진다.
  - 읽기 deadline은 잠금을 얻은 뒤 **첫 읽기 실패 판정 때의 시계**로 시작한다.
  - 패턴: 시도 → 실패 → `monotonic() >= deadline`이면 포기 → `sleep(0.01)`
- **대상:** `PermissionError`만 재시도한다. Windows에서 공유 위반과 ACL 거부는 둘 다 PermissionError라 구별하지 않는다. ACL 거부도 재시도한 뒤 `READ_BUSY`가 된다(문서화된 한계).
- **결과:**
  - 상한 안에 풀리면 정상 관측이다.
  - 상한을 넘으면 `UNAVAILABLE`/`READ_BUSY`(새 닫힌 code)다.
  - 그 밖의 OSError는 `IO_ERROR`다.
- **재시도하지 않는 것:** 부재(`io.read`가 None), `_Unavailable` 계열, `ValidationError`(load에서 `PATH_UNSAFE`)
- **최악 시간:** 한 load는 잠금 2 s + 읽기 2 s 안이며 worker에서만 흐른다.

#### 11.1.3 C-R2 시작 읽기 실패 뒤 재조회

- **활성화:** `enable_retry_poll() -> None`을 부른 controller만 재조회 일정을 둔다(기본 꺼짐).
  - 꺼져 있으면 `next_retry_at()`은 None, `poll_retry()`는 False, 문구의 `retrying` 꼬리는 0이다.
  - 결과를 처리한 뒤에 켜면 기준 시각 t0는 (결과 처리 시각, 활성화 시각) 중 늦은 쪽, 곧 활성화 시각이다.
- **시계:** `PolicyController(store, submit, notify, *, monotonic=time.monotonic)`. 기존 세 인자 호출은 그대로 유효하다. 일정, `next_retry_at()`, `poll_retry()`는 이 시계 하나를 쓴다.
- **일정 대상:** 다음을 모두 만족할 때만 일정을 둔다.
  - 처리된 마지막 읽기 결과가 UNAVAILABLE이고 reason이 `{LOCK_TIMEOUT, READ_BUSY}`(일시 code)다.
  - poller가 켜져 있다.
  - 시작 뒤 save·reset 요청이 0회다(`_ticket == 0`).
  - 재조회를 3회 다 쓰지 않았다.
- **일정:** 1차 t0 + 5 s, 2차 (1차 결과 처리 시각) + 15 s, 3차 (2차 결과 처리 시각) + 45 s. 3차 결과도 일시 code이면 멈춘다.
- **정지 조건:**
  1. save·reset 요청. 요청 즉시 일정을 취소한다.
  2. 일시가 아닌 결과(DEFAULT, RESTORED, INVALID, FUTURE_VERSION, 영구 code)
  3. 창 닫힘(CLOSED)
  4. 3회 소진
- **영구 code(재조회 안 함):** `PATH_NOT_LOCAL`, `PATH_NOT_ABSOLUTE`, `PATH_UNSAFE`, `LOCATION_UNAVAILABLE`, `IO_ERROR`
- **요청 표지:**
  - `_Chain.requested`(bool, 처음 False)를 둔다.
  - GUI는 **처음** save·reset을 요청할 때만 `chain.lock`을 잡고 `requested = True`로 세운 뒤 work를 제출한다.
  - 표지는 다시 내려가지 않는다. 두 번째 요청부터는 GUI가 표지를 보고 lock을 잡지 않는다. 표지를 쓰는 쪽은 GUI뿐이다.
- **R3-I1(root 대안 채택):** 첫 요청의 lock 안에서, 재조회 work가 채택했지만 GUI가 아직 #4 행으로 표시하지 않은 revision이 있으면 `chain.revision`을 None으로 되돌린다.
  - 그러면 그 요청의 저장은 미관측 저장이 된다. 파일이 RESTORED이면 `CONFLICT/UNOBSERVED`다(RR-41, RR-44).
  - 표시 여부는 GUI 쪽 표지로 안다. 재조회 결과가 #4 행으로 적용될 때 세운다.
- **재조회 work:**
  - 시작할 때 controller가 닫혔으면 store I/O 없이 끝난다(RR-39).
  - 아니면 `store.load()` 뒤 `chain.lock` 안에서 `not chain.requested and chain.revision is None and not chain.conflicted`일 때만 채택한다. 채택은 revision 대입이고, revision이 None이 아니면 "재조회 채택" 표지를 세운다.
  - 조건이 맞지 않으면 채택하지 않고 결과만 돌려준다.
  - `not chain.conflicted`는 도달 불가 방어다(PM-21 등가). conflicted는 저장 work만 세우고, 저장 work는 첫 요청 뒤에만 있어 그때는 `requested`가 이미 True다.
- **재조회 요청의 generation(기준 generation):** BROWSING이면 진입 generation, 아니면 현재 generation이다.
- **늦은 복원:** 재조회 결과는 C-R7 #4 행일 때만 현재 실행에 적용한다. #4는 시작 뒤 save 요청 0(#2 통과), generation 같음, BROWSING 아님을 뜻한다. 알림은 POLITE 1회다(RESTORED). INVALID·FUTURE는 ASSERTIVE다.
- **API(단위 2가 쓰는 것):** `enable_retry_poll()`, `next_retry_at() -> float | None`(예약된 다음 재조회 시각, controller 시계 기준), `poll_retry() -> bool`(시각이 됐고 조건이 맞으면 재조회를 제출하고 True)

#### 11.1.4 C-R3 미관측 저장은 덮지 않는다

- **서명:** `save(policy, *, observed_revision)`와 `reset_invalid(policy, *, observed_revision, confirmed)`의 `observed_revision`은 기본값 없는 필수 keyword다. None은 "관측하지 못함"이다.
- **잠금 안 재관측 결과에 따른 동작(None일 때):**

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재(DEFAULT) | 저장(덮을 대상 없음) | CONFLICT/NOT_INVALID(G16과 같음) |
| RESTORED | **CONFLICT/UNOBSERVED**, current = 새 관측, 쓰기 0(같은 정책이어도) | CONFLICT/NOT_INVALID |
| INVALID | REFUSED/RESET_REQUIRED(G16과 같음) | **CONFLICT/UNOBSERVED**, 쓰기 0 |
| FUTURE_VERSION | REFUSED/FUTURE_VERSION | REFUSED/FUTURE_VERSION |

- **controller 채택:** CONFLICT와 REFUSED 응답의 `current`를 사슬에 채택한다.
  - BROWSING 중 도착한 CONFLICT는 채택하지 않고 그림자에만 기록한다(관측 포함). revert로 그 CONFLICT를 표시할 때 채택한다.
  - REFUSED 채택은 BROWSING 중에도 즉시 한다. 쓰기를 만들지 않기 때문이다.
- **controller 상태:** CONFLICT 응답에서 current가 INVALID이면 INVALID(재설정 활성), FUTURE_VERSION이면 FUTURE_VERSION, 그 밖이면 CONFLICT를 표시한다.
- **대기 저장:** `chain.conflicted` 상태의 대기 저장은 사슬이 기억한 **원래 reason**(REVISION 또는 UNOBSERVED)으로 CONFLICT를 낸다.
- **`_Chain` 잠금(R3-04 6):** `chain.lock`은 재진입하지 않는다. 그래서 한 임계 구역 안에서는 `adopt()`를 부르지 않고 필드를 직접 대입한다.

#### 11.1.5 C-R4 위치 구성요소가 비정규면 UNAVAILABLE

- **판정 대상 자리 5개:**
  - 설정 파일의 세 조상(`LOCALAPPDATA`, `…\Recoryn`, `…\preferences`): 존재하고 디렉터리가 아니면 비정상이다.
  - 설정 파일 자리(`device-policy.json`), 잠금 자리(`device-policy.lock`): 존재하고 일반 파일이 아니면 비정상이다.
- **결과:** load는 `UNAVAILABLE`/`PATH_UNSAFE`, save·reset은 `FAILED`/`PATH_UNSAFE`. 잠금 자리가 디렉터리일 때의 LOCK_TIMEOUT 오분류를 바로잡는다.
- **판정 순서:** 비로컬 판정(문자열·절대·drive type) 뒤, 경로 점검(`check_path`)·잠금·읽기 전에 `PolicyIo.lstat`로 바깥에서 안쪽 순으로 한다.
  - 비로컬이면 lstat을 하지 않는다(PF-17). 생성은 0이다.
  - 없는 자리(FileNotFoundError·NotADirectoryError)는 건너뛴다.
- 영구 code이므로 재조회하지 않는다.

#### 11.1.6 C-R5 replace 일시 거부 행(시험만)

제품은 바꾸지 않는다. 시계는 §11.3.2 곱 모형이다.

#### 11.1.7 C-R6 훑기·확정 상태기계

- **`browse(policy, *, source="user")`**, source는 `"user"`·`"program"`이다.
  - 닫혔거나 지원하지 않는 정책이면 무동작이다(R3-04 3).
  - **store가 있으면:**
    - 처음 들어갈 때 진입 기록을 남긴다. 진입 generation은 **browse 직전(증가 전)** generation이다(R3-04 1). origin은 **진입 직전 current**다(R3-04 2). 그림자 (상태, 정책)의 처음 값은 그때의 (표시 상태, current)다.
    - 그다음 current = policy, generation + 1, 상태 `BROWSING`. 저장 0, 알림 0(notify announce=False)
    - 마지막 browse의 source를 기억한다.
  - **NO_STORE이면:** current = policy, generation + 1, 상태는 NO_STORE 그대로다. BROWSING에 들어가지 않는다.
- **`commit(*, implicit=False)`:**
  - 닫혔으면 무동작이다. NO_STORE이면 명시 commit은 emit만, 암묵 commit은 무동작이다.
  - 암묵(`implicit=True`, FocusOut Tab·Backtab·Mouse·Shortcut, busy 검사 뒤 창 닫기): **BROWSING이고 마지막 browse의 source가 `"user"`일 때만** 명시 commit과 같다. 아니면 무동작(저장 0, 알림 0)이다.
  - 명시(Enter·목록 선택): 현재 값을 확정 저장 요청으로 보낸다. BROWSING이었으면 끝낸다(그림자를 버린다).
    - 비BROWSING에서도 같은 동작이다. 같은 bytes면 store가 멱등 생략한다.
    - **예외(R3-02 (i)):** LOADING 중의 비훑기 명시 commit은 무동작이다(저장 0, 상태와 문구 불변, notify 0).
- **`revert()`(Escape):**
  - 닫혔거나 비BROWSING(NO_STORE 포함)이면 무동작이다.
  - BROWSING이면:
    - current ← 그림자 정책. 훑기 동안 load·재조회가 진입 generation으로 결과를 냈으면 그 정책이 origin을 대신한다(R2-I3).
    - generation ← 진입 generation
    - 상태 ← 그림자 상태. BROWSING을 끝낸다. 저장 0
    - 그림자 CONFLICT를 표시하면 이때 그 관측 revision을 채택한다.
  - **알림:**
    - 그림자 상태가 긴급(INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT)이고 그 (상태, 정책)을 아직 알리지 않았으면 1회다(ASSERTIVE).
    - RESTORED는 1회다(POLITE). 이미 알린 같은 (상태, 정책)이면 0이다.
    - SAVED와 그 밖은 0이다.
- **`reset(*, confirmed)`(R3-03 (i)):**
  - 허용 조건 `reset_allowed` = 상태 INVALID **또는** (BROWSING이고 그림자 상태 INVALID)
  - 허용되지 않으면 무동작이다.
  - 확인 아니면 notify만 한다.
  - 확인이면 대상은 현재(훑은) current다. BROWSING을 명시 commit처럼 끝내고 reset work를 제출한다.
  - `PolicyView.reset_allowed`도 같은 조건이다.
- **기존 `select(policy, *, user)`는 유지한다.**
  - 닫혔거나 지원하지 않는 정책이면 무동작이다.
  - `user=True` = `browse(policy, source="user")` 뒤 `commit()`
  - `user=False` = `browse(policy, source="program")`
  - 그래서 프로그램 선택은 닫기·FocusOut으로 저장되지 않는다.

#### 11.1.8 C-R7 응답 우선순위와 C-R8 문구

모든 load·재조회·save·reset 응답은 요청 때의 (generation, ticket)을 지닌다.

| # | 도착 때 상태 | 처리 |
|---|---|---|
| 1 | CLOSED | 무시 |
| 2 | ticket이 바뀜(그 뒤 새 save·reset 요청) | 무시 |
| 3 | BROWSING | **파일 쪽만** 갱신한다(`read_state`, `file_policy`). REFUSED current는 채택하고, CONFLICT는 채택하지 않는다(그림자에 기록). 그림자 (상태, 정책)을 G16 규칙으로 계산한다(generation 비교는 진입 generation). 저장 응답은 그림자 정책을 바꾸지 않는다. notify announce=False |
| 4 | 그 밖, 요청 generation = 현재 generation | G16 규칙 그대로(표시와 알림) |
| 5 | 그 밖, 요청 generation ≠ 현재 generation | 방어 행: 파일 쪽만 갱신하고 표시는 바꾸지 않는다. 정상 구현에서는 도달하지 않는다 |

- 재조회 일정은 #2를 통과한 읽기 결과마다 다시 계산한다(#3·#4·#5 공통).

**문구:** `status_text(current, state, file_policy=None, *, reason=None, retrying=False, source="user", read_state=None)`

- `<run>` = "현재 실행: " + label(current). AUTO의 label은 "AUTO — GPU 우선, CPU 사용 허용"이다.
- NOTE = ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)". current가 AUTO가 아닐 때만 붙는다.

| 상태·조건 | 문장 |
|---|---|
| BROWSING, read_state INVALID(source 무관, R3-03) | `<run>` + " · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE |
| BROWSING, read_state FUTURE_VERSION(source 무관, R3-03) | `<run>` + " · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" + NOTE |
| BROWSING, 그 밖, source user | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| BROWSING, 그 밖, source program | `<run>` + " · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 있음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: " + label(file_policy) + "). 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, reason UNOBSERVED, file_policy 없음 | `<run>` + " · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| CONFLICT, 그 밖의 reason | 기존 문장 그대로 |
| UNAVAILABLE, retrying | `<run>` + " · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| 그 밖 | 기존 문장 그대로 |

controller가 넘기는 값:
- `reason`: 표시 중인 CONFLICT의 reason
- `retrying`: poller가 켜져 있고 재조회가 예약 중
- `source`: BROWSING의 마지막 browse 출처
- `read_state`: 현재 `read_state`
- 전달 경로는 기존 `PolicyView.text`다.

#### 11.1.9 decisions-r4 조건의 반영 위치

| 조건 | 반영 |
|---|---|
| R3-I1 첫 요청 lock에서 미표시 재조회 채택 revision을 None으로 | §11.1.3. RR-41 기대 CONFLICT/UNOBSERVED, N1 행 = RR-44, PM-49. PM-42는 RR-36이 검출 |
| R3-I2 lock spy(표지 획득만 셈)와 요청 2회 행 | §11.3.5 SpyLock 정의. RR-36 spy, RR-45, PM-53 |
| R3-I3 입력 표지 수명 | 단위 2(§11.10). 표지는 그 키·휠 이벤트를 처리하는 동안만 유효하다 |
| R3-I4 | 수락(r3 그대로) |
| R3-01 :23 교체와 예외 목록 | §11.1.1 덮기 불변 |
| R3-02 (i) LOADING 중 비훑기 명시 commit 무동작 | §11.1.7. KC-18, PM-50 |
| R3-03 (i) BROWSING이고 그림자 INVALID면 reset 허용 | §11.1.7. G16-N reset 12행은 그대로 둔다. KC-19, TX-09·10, PM-51·52 |
| R3-04 명세 정밀도 6건 | 1: §11.1.7 진입 generation, 2: §11.1.7 origin, 3: §11.1.7 닫힌 뒤 무동작, 4: §11.1.8 #3 notify(announce=False), 5: §11.10 입력 표지 수명, 6: §11.1.4 `_Chain` 직접 대입 |
| R3-05 oracle 6건 | 1: RR-36·45 spy, 2: §11.10 KB-46·Escape의 저장 0 = store save 호출 spy, 3: §11.10 U 재기대 문장, 4: PM-27 이름 정정과 PM-48 분리(§11.7), 5: RR-40 fake 시계 주입, 6: X-B1 약 8 s |
| R3-06 자기완결, 계약 cases r3 §2.3 회귀 목록은 단위 1에도 실행 전용 | 이 문서 전체, §11.6 |

### 11.2 작성자 해석(구현 검토자 확인 대상)

| ID | 해석 | 이유 |
|---|---|---|
| I-1 | R3-I1의 "표시"는 #4 행 적용만 뜻한다. revert의 그림자 표시와 BROWSING 문구는 표시로 세지 않는다 | 판정 문구 "(#4)"를 그대로 따른다. 결과는 보수적이다: 그 경우 첫 저장은 CONFLICT/UNOBSERVED로 파일 값을 보이고 쓰기 0이다. 덮기는 생기지 않는다 |
| I-2 | TX-09·10의 문장은 작성자가 정했다 | 판정은 "저장 약속 없음"만 정했다. 두 문장 모두 사실만 말한다 |
| I-3 | REFUSED 채택(C-R3)과 revert의 그림자 CONFLICT 채택도 GUI가 `chain.lock`을 잡는다 | R3-05 1의 "GUI 획득 = 표지 1 + CONFLICT 채택 1"은 RR-36 순서의 계수다. 대기 저장 work가 lock을 쥔 동안 GUI가 짧게 기다릴 수 있는 것은 G16의 CONFLICT 채택과 같은 성질이다(한계 §11.11) |
| I-4 | `_saved(ticket, result, generation=None)`, `_loaded(generation, ticket, result, adopted=False)` | 기존 UI 시험(closed_window)이 `controller._saved(ticket, result)`를 직접 부른다. 단위 1은 그 파일을 :700 한 줄만 바꿀 수 있어 서명을 호환으로 둔다. generation이 None이면 현재 generation으로 본다 |
| I-5 | 자리 판정을 `path()` 안에서 drive type 판정 뒤, `check_path` 전에 둔다 | 조상이 파일이면 그 아래 구성요소의 lstat이 FileNotFoundError(winerror 3)가 되어 `check_path`가 건너뛴다. 실측했다. 계약의 "비로컬 판정 뒤, 잠금·읽기 전"을 만족한다 |
| I-6 | PM-27은 "status_text가 UNOBSERVED 문장 대신 REVISION 문장을 냄"이다. "대기 저장이 원래 reason 대신 REVISION을 냄"은 PM-48로 나눈다 | R3-05 4. 하나의 변이로 두 위치를 가리킬 수 없다 |
| I-7 | `select(user=True)`는 정책을 먼저 검사한다. 지원하지 않는 정책이면 browse도 commit도 하지 않는다 | G16-N의 `select("AUTO", user=True)`가 저장 요청을 만들지 않아야 한다(분리 호출이면 commit이 현재 값을 저장한다) |
| I-8 | LOADING 중 비훑기 명시 commit은 notify도 하지 않는다 | R3-02 "status unchanged" |

### 11.3 공통 모형

#### 11.3.1 ID와 tuple 대응

- 가족마다 축 순서를 고정한다. 행 ID는 `G16B-<가족>-NN`(두 자리)이다.
- 가족 접두: RB, RR, UO, PF, RT, TX, KC. 서로 겹치지 않는다.
- 곱 가족은 `itertools.product`로 행을 만들고, 이름 행은 손 목록으로 붙인다. census 행이 매개변수 ID의 순서와 개수를 손으로 쓴 기대(곱의 크기, `G16B-<가족>-01…NN`)와 대조한다.

#### 11.3.2 fake 시계(RB·RT·PF-16)

- **Tick:** `now = n × 0.01`이다(n = 지금까지의 sleep 호출 수, 곱셈).
  - `sleep(d)`는 `d == 0.01`을 단언하고 n을 1 늘린다.
  - 읽기·잠금 시도·replace는 시계를 움직이지 않는다.
- **산술 확인:** 제품 재시도 패턴을 표준 Python으로 모사해 RB 12칸의 sleep 수를 셌다(제품 미사용). §11.5.1 표와 같다.
  - 잠금 199 busy 뒤 영구 읽기 실패: 읽기 deadline은 1.99 + 2.0이고, 포기는 n = 399다.

#### 11.3.3 fake io(RB·RT·PF)

- **ScriptIo(PolicyIo 하위):** 실제 TEMP 파일 위에서 일부 OS 단계만 바꾼다.
  - 계수: read, try_lock, open_new, write, fsync, replace, remove, makedirs, lstat
  - replace 시점의 대상 bytes snapshot을 기록한다.
- **"쓰기 0"**은 open_new·replace·remove·makedirs가 모두 0이라는 뜻이다.
- RB의 잠금 fake는 실제 OS 잠금 대신 해제만 하는 표지를 돌려준다(free = 즉시, busy N = None을 N회 뒤 표지, 영구 = 항상 None).

#### 11.3.4 fake store와 controller 장치(RR·UO·KC·X-B3)

- **ScriptedStore(DevicePolicyStore 하위):** `load()`가 손으로 쓴 `PolicyReadResult` 목록을 앞에서부터 돌려준다. 목록 항목이 None이거나 목록이 비면 실제 load를 한다. save·reset은 실제 store다. 호출 이름을 순서대로 기록한다.
- **Manual worker:** 기존 G16 장치다. 시험이 work 실행(worker thread)과 done 전달(GUI thread = 시험 thread)을 따로 진행한다.
- **Views:** notify마다 view를 기록하고, announce=True인 view를 따로 기록한다.
  - **알림 분류(손 집합):** main.py가 긴급 상태 {INVALID, FUTURE_VERSION, UNAVAILABLE, SAVE_FAILED, CONFLICT}를 ASSERTIVE로, 나머지를 POLITE로 낸다.
  - 그래서 controller 행의 "ASSERTIVE 1"은 announce된 view 1개의 상태가 긴급 집합이라는 뜻이고, "POLITE 1"은 그 상태가 RESTORED 또는 SAVED라는 뜻이다.
- **Clock:** 행이 값을 직접 정하는 controller 시계다(`t = 100.0`에서 시작). `monotonic=` keyword로 주입한다.

#### 11.3.5 SpyLock(R3-I2, R3-05 1)

- `_Chain.lock`을 같은 의미의 lock으로 바꾸고, 획득마다 획득한 thread를 기록한다.
- **"표지 획득"은 GUI thread가 요청 호출(`commit`·`select`·`reset`) 안에서 한 획득이다.** 시험은 요청 호출 직전과 직후의 GUI thread 획득 수 차이로 센다. done 전달 안의 CONFLICT 채택 획득은 세지 않는다.
- `_chain` 접근은 시험 seam이다(사적 속성, 행 기대에는 쓰지 않음).

### 11.4 가족과 분모(단위 1)

| 가족 | 축·행 | 행 |
|---|---|---:|
| **RB** | 읽기 fault {없음, PermissionError 1회, 199회, 영구} × 잠금 {free, 199 busy 뒤 획득, 영구 busy} = 12(RB-01~12, 읽기 바깥·잠금 안쪽). RB-13 save 사전 관측 PermissionError, RB-14 reset 사전 관측 PermissionError, RB-15 read ValidationError, RB-16 파일 부재 | 16 |
| **RR** | ① 일시 reason {LOCK_TIMEOUT, READ_BUSY} × 재조회 결과 {DEFAULT, RESTORED(GPU), INVALID, FUTURE, 일시 지속, 영구(PATH_UNSAFE)} × 그 사이 선택 {없음, 훑기(AUTO, user)} = 24(RR-01~24). ② 영구 시작 code {PATH_NOT_LOCAL, PATH_NOT_ABSOLUTE, PATH_UNSAFE, LOCATION_UNAVAILABLE, IO_ERROR} × {없음, 훑기} = 10(RR-25~34). ③ RR-35·36. ④ RR-37~40. ⑤ RR-41~43. ⑥ **RR-44(N1, R3-I1)·RR-45(요청 2회, R3-I2)**. ⑦ **RR-46(r2, R3-03 × R3-I1)·RR-47(r3, R3-I1 × revert)** | 47 |
| **UO** | 현재 파일 {부재, RESTORED 같은 정책, RESTORED 다른 정책, INVALID, FUTURE, PATH_NOT_LOCAL(fake drive)} × 동작 {save, reset_invalid(확인)} = 12. 연쇄 UO-13·14·15 | 15 |
| **PF** | 자리 {LOCALAPPDATA, Recoryn, preferences, 설정 파일 자리(디렉터리), 잠금 자리(디렉터리)} × 동작 {load, save, reset} = 15. PF-16 대조, PF-17 비로컬 | 17 |
| **RT** | replace PermissionError {1회, 199회, 상한 초과} × 기존 파일 {부재, RESTORED} = 6. RT-07 실패 뒤 새 저장, RT-08 비-PermissionError OSError | 8 |
| **TX** | `status_text` 직접: TX-01~03 BROWSING(user) × {AUTO, CPU_ONLY, GPU_ONLY}, TX-04·05 UNOBSERVED × file_policy {있음, 없음}, TX-06·07 UNAVAILABLE × retrying {참, 거짓}, TX-08 BROWSING(program), **TX-09 BROWSING(user)·read_state INVALID, TX-10 BROWSING(program)·read_state FUTURE_VERSION(R3-03)** | 10 |
| **KC** | KC-01~08 진행 중 응답 {초기 load RESTORED, save SAVED, save CONFLICT, save FAILED} × 끝 {commit, revert}. KC-09~17(r3). **KC-18(R3-02)·KC-19(R3-03)** | 19 |
| **합** | | **132** |

- r3 손 계산 124에 decisions-r4가 정한 6행(RR-44, RR-45, TX-09, TX-10, KC-18, KC-19)을 더해 130이 됐다. 그 뒤 검토로 RR-46(r2, decisions-r5)과 RR-47(r3, decisions-r6)을 더해 132다
- 가족 안은 곱 전수이고, 가족 사이는 전수라고 주장하지 않는다.
- 단위 2는 63행 예정이다(§11.10). 합계 예정은 132 + 63 = 195, G16 분모 636 + 195 = 831이다. 단위 2가 확정한다.
- **보강 행(분모 밖):** X-B1(실제 시간), X-B3(01b 반례 B 재현형), X-02 재기대

### 11.5 행 기대(손 표)

공통으로 쓰는 값이다.

| 이름 | 값 |
|---|---|
| CPU | `"CPU_ONLY"` |
| GPU | `"GPU_ONLY"` |
| FALLBACK | `"GPU_WITH_CPU_FALLBACK_ALLOWED"`(표시 AUTO) |
| v1(p) | `b'{"schema_version":1,"execution_policy":"' + p + b'"}'` |
| r(bytes) | 손 revision |
| NOTE | ". 로컬 Ollama 요약은 이 정책에서 차단됩니다(필요하면 AUTO를 직접 선택)" |

#### 11.5.1 RB(C-R1, 곱 시계, unit)

- 파일은 실제 TEMP v1(GPU)다(RB-16 제외).
- store는 `DevicePolicyStore(path, io=ScriptIo, monotonic=tick, sleep=tick)`이다.

| 행 | 읽기 fault | 잠금 | 결과(state/reason, policy) | read | try_lock | sleep |
|---|---|---|---|---:|---:|---:|
| RB-01 | 없음 | free | RESTORED, GPU, r(v1 GPU) | 1 | 1 | 0 |
| RB-02 | 없음 | 199 busy | RESTORED | 1 | 200 | 199 |
| RB-03 | 없음 | 영구 busy | UNAVAILABLE/LOCK_TIMEOUT, CPU, None | 0 | 201 | 200 |
| RB-04 | 1회 | free | RESTORED | 2 | 1 | 1 |
| RB-05 | 1회 | 199 busy | RESTORED | 2 | 200 | 200 |
| RB-06 | 1회 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |
| RB-07 | 199회 | free | RESTORED | 200 | 1 | 199 |
| RB-08 | 199회 | 199 busy | **RESTORED**(deadline 둘, PM-25) | 200 | 200 | 398 |
| RB-09 | 199회 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |
| RB-10 | 영구 | free | **UNAVAILABLE/READ_BUSY**, CPU, None | 201 | 1 | 200 |
| RB-11 | 영구 | 199 busy | READ_BUSY | 201 | 200 | 399 |
| RB-12 | 영구 | 영구 busy | LOCK_TIMEOUT | 0 | 201 | 200 |

- RB-01~12 모두 쓰기 0이다.
- **RB-13:** `save(GPU, observed_revision=r(v1 GPU))`이고 read가 PermissionError를 낸다. 결과는 FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0이다.
- **RB-14:** `reset_invalid(CPU, observed_revision=r(v1 GPU), confirmed=True)`, 같은 fault다. 결과는 FAILED/IO_ERROR, read 1, sleep 0, 쓰기 0이다.
- **RB-15:** read가 ValidationError를 낸다. 결과는 UNAVAILABLE/PATH_UNSAFE, read 1, sleep 0이다.
- **RB-16:** 파일 부재. 결과는 DEFAULT, CPU, revision "ABSENT", read 1, sleep 0이다.

#### 11.5.2 RR(C-R2, controller 시계, integration)

**장치**
- ScriptedStore, Manual, Views, Clock(t0 = 100.0)
- 따로 적지 않으면 `enable_retry_poll()` 뒤 `start()`다.
- 시작 load(job 0)를 실행·전달한 시각이 t0다.

**시작 결과 처리 직후 공통 기대(일시 시작)**
- 상태 UNAVAILABLE, current CPU
- `next_retry_at() == 105.0`
- 문구 = "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE
- 알림 1(UNAVAILABLE)

**① RR-01~24**
- 진행:
  1. (훑기 행이면 `browse(FALLBACK, source="user")`)
  2. 시계 105.0
  3. `poll_retry()` → True(job 1 제출)
  4. job 1 실행·전달. 재조회 결과는 손 PolicyReadResult다.
- 일시 지속 결과는 시작과 같은 reason이다. 영구 결과는 UNAVAILABLE/PATH_UNSAFE다.
- 모든 행:
  - store 호출은 `["load", "load"]`다(save·reset 0).
  - 시작 뒤 추가 알림은 아래 표의 수다.

| 재조회 결과 | 선택 없음 | 훑기(AUTO, user) |
|---|---|---|
| DEFAULT | 상태 DEFAULT, current CPU, 알림 +0, 예약 None, 문구 "현재 실행: CPU_ONLY · 저장된 설정 없음 · 기본값" + NOTE | 표시 BROWSING, current FALLBACK, 알림 +0, read_state DEFAULT, file_policy None, 예약 None, 문구 T-U(AUTO) |
| RESTORED(GPU) | RESTORED, current GPU, 알림 +1(RESTORED), 예약 None | BROWSING, current FALLBACK, 알림 +0, read_state RESTORED, file_policy GPU, 예약 None, 문구 T-U(AUTO) |
| INVALID | INVALID, CPU, 알림 +1(INVALID), reset_allowed 참, 예약 None | BROWSING, FALLBACK, 알림 +0, read_state INVALID, reset_allowed 참, 예약 None, 문구 T-INV(AUTO) |
| FUTURE | FUTURE_VERSION, CPU, 알림 +1(FUTURE_VERSION), 예약 None | BROWSING, FALLBACK, 알림 +0, read_state FUTURE_VERSION, reset_allowed 거짓, 예약 None, 문구 T-FUT(AUTO) |
| 일시 지속 | UNAVAILABLE, CPU, 알림 +0, 예약 120.0(105 + 15), 문구 retrying | BROWSING, FALLBACK, 알림 +0, read_state UNAVAILABLE, 예약 120.0, 문구 T-U(AUTO) |
| 영구 | UNAVAILABLE, CPU, 알림 +0, 예약 None, 문구 "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함" + NOTE | BROWSING, FALLBACK, 알림 +0, 예약 None, 문구 T-U(AUTO) |

AUTO 문구는 NOTE가 없다.

| 이름 | 문장 |
|---|---|
| T-U(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" |
| T-INV(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 설정 파일 손상" |
| T-FUT(AUTO) | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" |

**② RR-25~34**
- 시작 결과 = UNAVAILABLE/<영구 code>다.
- 기대:
  - `next_retry_at()` None
  - 시계 1100.0에서 `poll_retry()` False
  - store 호출 `["load"]`
  - 문구: 선택 없음이면 꼬리 없는 UNAVAILABLE 문장(위 영구 칸), 훑기면 T-U(AUTO)

**③**
- **RR-35:** 일시 시작(LOCK_TIMEOUT) → 시계 103.0에서 `select(FALLBACK, user=True)` → `next_retry_at()` None → 시계 200.0에서 `poll_retry()` False → store 호출 `["load", "save"]`
  - 실제 파일 부재, save 결과 SAVED
- **RR-36(FIFO):**
  - 실제 파일 v1(GPU), 시작은 손 UNAVAILABLE/LOCK_TIMEOUT이다.
  - 진행:
    1. 시계 105.0, `poll_retry()`(job 1, 미실행)
    2. `select(FALLBACK, user=True)`(job 2)
    3. job 1 실행
    4. job 2 실행
    5. job 1 전달
    6. job 2 전달
  - 기대:
    - job 1 뒤 `chain.revision is None`(채택 0)
    - job 1 전달은 무시된다(notify 0)
    - job 2 결과 CONFLICT/UNOBSERVED, current RESTORED GPU
    - 표시 CONFLICT, 문구 = T-CU(AUTO, GPU), 알림 +1(CONFLICT)
    - 파일 = v1(GPU) bytes(store.save 1, 쓰기 0)
    - **표지 획득 = 1**(요청 호출 1회 동안 GUI 획득 차이)
  - T-CU(AUTO, GPU) = "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다"

**④**
- **RR-37:** 일시 시작(READ_BUSY). 재조회 세 결과 = 일시, 일시, RESTORED(GPU)다.
  - 예약 시각 기대: 105.0, 120.0(105 + 15), 165.0(120 + 45)
  - 각 시각에 시계를 맞추고 poll·실행·전달한다.
  - 마지막에 RESTORED, current GPU, 알림 +1이다.
- **RR-38:** 재조회 세 결과가 모두 일시다.
  - 3차 전달 뒤 `next_retry_at()` None, 시계 1000.0에서 `poll_retry()` False
  - 문구는 꼬리 없는 UNAVAILABLE 문장, store load 4
- **RR-39:** 일시 시작 → 시계 105.0 `poll_retry()`(job 1) → `close()` → job 1 실행 → job 1 전달
  - store 호출 `["load"]`(재조회 I/O 0), close 뒤 notify 0, 알림 +0
- **RR-40:** 실제 `DevicePolicyStore(path, io=영구 PermissionError read, monotonic=tick, sleep=tick)`(R3-05 5)
  - 시작 결과 UNAVAILABLE/READ_BUSY(store sleep 200), t0 = 100.0, `next_retry_at() == 105.0`

**⑤**
- **RR-41(R3-I1 경계):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. job 1 실행. 채택되어 `chain.revision` = r(v1 GPU)가 된다.
    3. 전달 전에 `select(FALLBACK, user=True)`(job 2). 첫 요청이 미표시 채택을 None으로 되돌린다.
    4. job 1 전달(ticket 바뀜, 무시)
    5. job 2 실행·전달
  - 기대: CONFLICT/UNOBSERVED, 표시 CONFLICT, 문구 T-CU(AUTO, GPU), 알림 +1, 파일 = v1(GPU)(쓰기 0)
- **RR-42:** 일시 시작 → `close()` → 시계 105.0 → `poll_retry()` False, 제출 0(jobs 1)
- **RR-43:** `enable_retry_poll()` 없이 시작, 손 UNAVAILABLE/LOCK_TIMEOUT
  - 기대:
    - `next_retry_at()` None, `poll_retry()` False
    - 문구 = 꼬리 없는 UNAVAILABLE 문장
    - 시계 10100.0에서도 `poll_retry()` False, jobs 1

**⑥**
- **RR-44(N1, R3-I1):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. `browse(FALLBACK, source="user")`
    3. job 1 실행(채택) → 전달(#3, 그림자 RESTORED GPU, file_policy GPU, 표시 BROWSING, 알림 +0)
    4. `commit()`(job 2) → 실행 → 전달
  - 기대: CONFLICT/UNOBSERVED, 표시 CONFLICT, 문구 T-CU(AUTO, GPU), 알림 +1, 파일 = v1(GPU)
- **RR-45(R3-I2, 요청 2회):**
  - 실제 파일 v1(GPU), 손 일시 시작이다.
  - 진행:
    1. 시계 105.0 `poll_retry()`(job 1)
    2. `select(FALLBACK, user=True)`(job 2)
    3. `select(CPU, user=True)`(job 3)
    4. job 1~3 순서대로 실행
    5. 순서대로 전달
  - 기대:
    - 표지 획득 = 1(두 요청 호출 동안 GUI 획득 차이의 합)
    - job 2 결과 CONFLICT/UNOBSERVED, job 3 결과 CONFLICT, reason UNOBSERVED(I/O 0, store.save 1)
    - 표시 CONFLICT, 문구 = T-CU(CPU, GPU) = "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다" + NOTE
    - 파일 = v1(GPU)

#### 11.5.3 UO(C-R3, integration)

**UO-01~12**
- 실제 TEMP이고, preferences 디렉터리는 미리 있다.
- 정책은 CPU다. "같은 정책" 파일은 v1(CPU), "다른 정책" 파일은 v1(GPU), INVALID는 `b"{"`, FUTURE는 `b'{"schema_version":2}'`다.
- PATH_NOT_LOCAL은 drive type 4를 주는 fake io다.
- 호출은 `save(CPU, observed_revision=None)`와 `reset_invalid(CPU, observed_revision=None, confirmed=True)`다.

| 현재 파일 | save(None) | reset_invalid(None, 확인) |
|---|---|---|
| 부재 | UO-01: SAVED, 파일 = v1(CPU) | UO-02: CONFLICT/NOT_INVALID, current DEFAULT, 쓰기 0 |
| RESTORED 같은 정책 | UO-03: **CONFLICT/UNOBSERVED**, current RESTORED CPU, 쓰기 0 | UO-04: CONFLICT/NOT_INVALID |
| RESTORED 다른 정책 | UO-05: **CONFLICT/UNOBSERVED**, current RESTORED GPU, 원본 bytes 불변, 쓰기 0 | UO-06: CONFLICT/NOT_INVALID |
| INVALID | UO-07: REFUSED/RESET_REQUIRED, current INVALID | UO-08: **CONFLICT/UNOBSERVED**, current INVALID, 쓰기 0 |
| FUTURE | UO-09: REFUSED/FUTURE_VERSION | UO-10: REFUSED/FUTURE_VERSION |
| PATH_NOT_LOCAL | UO-11: FAILED/PATH_NOT_LOCAL | UO-12: FAILED/PATH_NOT_LOCAL |

- 모든 행에서 파일 bytes는 UO-01을 빼고 원본과 같다. TEMP 잔여도 0이다.

**연쇄 행**
- 공통: ScriptedStore 시작 = 손 UNAVAILABLE/LOCK_TIMEOUT(chain None), poller 꺼짐
- **UO-13:** 파일 v1(GPU)
  1. `select(CPU, user=True)` → 실행·전달
     - 상태 CONFLICT, file_policy GPU, 알림 +1(CONFLICT)
     - 문구 = T-CU(CPU, GPU), 파일 v1(GPU)
  2. `select(CPU, user=True)` → SAVED, 파일 v1(CPU)
- **UO-14:** 파일 v1(GPU)
  1. `select(CPU, user=True)`, `select(FALLBACK, user=True)`(job 1·2)
  2. 둘 다 실행: job 1 CONFLICT/UNOBSERVED, job 2 CONFLICT, reason **UNOBSERVED**, store.save 1
  3. 둘 다 전달
     - 상태 CONFLICT
     - 문구 = T-CU(AUTO, GPU)
     - 파일 v1(GPU)
- **UO-15:** 파일 `b"{"`
  1. `select(GPU, user=True)` → REFUSED/RESET_REQUIRED(current INVALID) → 상태 INVALID, reset_allowed 참
  2. `reset(confirmed=True)` → SAVED, store 호출 = `["load", "save", "reset"]`, CONFLICT 0, 파일 v1(GPU)

#### 11.5.4 PF(C-R4, integration)

- 실제 TEMP다. 각 행 전에 놓은 것의 tree(경로, 종류, bytes)를 기록하고, 뒤에 같은지 대조한다(생성 0, 불변).
- 놓는 것:
  - **LOCALAPPDATA:** appdata 경로가 파일(`b"g16b"`)이다.
  - **Recoryn:** appdata 디렉터리 아래 `Recoryn`이 파일이다.
  - **preferences:** `Recoryn` 아래 `preferences`가 파일이다.
  - **설정 자리:** `preferences/device-policy.json`이 디렉터리다.
  - **잠금 자리:** `preferences/device-policy.lock`이 디렉터리이고, 설정 파일 v1(GPU)도 있다.
- 동작:
  - **load:** controller(start → 실행·전달)로 한다. job 0 결과 = UNAVAILABLE/PATH_UNSAFE, 상태 UNAVAILABLE, 알림 1(UNAVAILABLE)
  - **save:** `save(GPU, observed_revision=None)` → FAILED/PATH_UNSAFE
  - **reset:** `reset_invalid(CPU, observed_revision=None, confirmed=True)` → FAILED/PATH_UNSAFE
- **PF-16:** 모두 부재다.
  - load(Tick·계수 io): DEFAULT, revision "ABSENT", read 1, sleep 0
  - 그 뒤 `save(GPU, observed_revision="ABSENT")`가 디렉터리와 v1(GPU)을 만든다.
- **PF-17:** drive type 4. load = UNAVAILABLE/PATH_NOT_LOCAL, lstat 0

#### 11.5.5 RT(C-R5, integration)

- store는 `DevicePolicyStore(path, io=ScriptIo(replace fault), monotonic=tick, sleep=tick)`다. 잠금은 실제다.
- 기존 파일: 부재는 `save(GPU, observed_revision="ABSENT")`, RESTORED v1(CPU)는 `save(GPU, observed_revision=r(v1 CPU))`다.

| 행 | replace PermissionError | 기존 | 결과 | replace | sleep | 파일 |
|---|---|---|---|---:|---:|---|
| RT-01 | 1회 | 부재 | SAVED | 2 | 1 | v1(GPU) |
| RT-02 | 1회 | RESTORED | SAVED | 2 | 1 | v1(GPU) |
| RT-03 | 199회 | 부재 | SAVED | 200 | 199 | v1(GPU) |
| RT-04 | 199회 | RESTORED | SAVED | 200 | 199 | v1(GPU) |
| RT-05 | 상한 초과(영구) | 부재 | FAILED/WRITE_FAILED | 201 | 200 | 부재, replace 시점 snapshot = 부재 |
| RT-06 | 상한 초과(영구) | RESTORED | FAILED/WRITE_FAILED | 201 | 200 | v1(CPU), replace 시점 snapshot = v1(CPU) |

- 모든 행에서 TEMP 잔여는 0이다.
- **RT-07:** RT-06 뒤 fault를 끄고 새 저장(observed r(v1 CPU))을 한다. SAVED, replace 1, 파일 v1(GPU)
- **RT-08:** replace가 `OSError`(PermissionError 아님)를 낸다. FAILED/WRITE_FAILED, replace 1, sleep 0, 파일 v1(CPU)

#### 11.5.6 TX(C-R8, unit, 손 리터럴)

| 행 | 호출 | 기대 문장 |
|---|---|---|
| TX-01 | `(FALLBACK, "BROWSING", None, reason=None, retrying=False, source="user", read_state=None)` | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" |
| TX-02 | `(CPU, "BROWSING", …, source="user")` | "현재 실행: CPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| TX-03 | `(GPU, "BROWSING", …, source="user")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르거나 다른 곳으로 이동하면 저장합니다" + NOTE |
| TX-04 | `(CPU, "CONFLICT", GPU, reason="UNOBSERVED")` | "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다(파일: GPU_ONLY). 다시 선택하면 저장합니다" + NOTE |
| TX-05 | `(CPU, "CONFLICT", None, reason="UNOBSERVED")` | "현재 실행: CPU_ONLY · 저장 안 됨 · 저장된 설정을 먼저 확인했습니다. 다시 선택하면 저장합니다" + NOTE |
| TX-06 | `(CPU, "UNAVAILABLE", None, retrying=True)` | "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함 · 잠시 뒤 다시 확인합니다" + NOTE |
| TX-07 | `(CPU, "UNAVAILABLE", None, retrying=False)` | "현재 실행: CPU_ONLY · 설정 위치 확인 필요 · 저장된 설정을 읽지 못함" + NOTE |
| TX-08 | `(GPU, "BROWSING", None, source="program")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE |
| TX-09 | `(GPU, "BROWSING", None, source="user", read_state="INVALID")` | "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE |
| TX-10 | `(FALLBACK, "BROWSING", None, source="program", read_state="FUTURE_VERSION")` | "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨 · 다른(새) 버전의 설정을 보존" |

- 각 행은 표의 keyword를 모두 넘긴다(적지 않은 keyword는 기본값을 명시해 넘긴다).

#### 11.5.7 KC(C-R6·C-R7, integration, 실제 파일·Manual·Views)

| 행 | 진행 | 기대 |
|---|---|---|
| KC-01 | 파일 v1(FALLBACK). start(LOADING) → `browse(GPU)` → job 0 실행·전달(RESTORED FALLBACK) → `commit()` → job 1 실행·전달 | 훑기 구간: 표시 BROWSING, 알림 0, file_policy FALLBACK, current GPU. 끝: SAVED, current GPU, 알림 [SAVED], 파일 v1(GPU) |
| KC-02 | 같은 진행에서 load 전달 뒤 `revert()` | current FALLBACK, RESTORED, 알림 [RESTORED], jobs 1, 파일 v1(FALLBACK) |
| KC-03 | 파일 v1(CPU). load 실행·전달(알림 [RESTORED]) → `select(GPU, user=True)`(job 1) → `browse(FALLBACK)` → job 1 실행·전달 → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0, file_policy GPU. 끝: SAVED, current FALLBACK, 알림 +1(SAVED), store.save 2, 파일 v1(FALLBACK) |
| KC-04 | KC-03의 job 1 전달 뒤 `revert()` | current GPU, SAVED, 알림 +0, 파일 v1(GPU) |
| KC-05 | 파일 v1(CPU). load → `select(GPU, user=True)`(job 1) → 다른 writer `save(FALLBACK, observed_revision=r(v1 CPU))` → `browse(CPU)` → job 1 실행·전달(CONFLICT/REVISION) → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0, file_policy FALLBACK. job 2 결과 CONFLICT/REVISION(store.save 1). 끝: CONFLICT, 알림 +1(CONFLICT), `chain.revision == r(v1 FALLBACK)`, 파일 v1(FALLBACK) |
| KC-06 | KC-05의 job 1 전달 뒤 `revert()` → `commit()`(job 2) → 실행·전달 | revert: CONFLICT, current GPU, 알림 +1(CONFLICT), `chain.revision == r(v1 FALLBACK)`. 끝: SAVED, 파일 v1(GPU) |
| KC-07 | 파일 v1(CPU), store io의 fsync가 1회 실패. load → `select(GPU, user=True)`(job 1) → `browse(FALLBACK)` → job 1 실행·전달(FAILED) → `commit()`(job 2) → 실행·전달 | job 1 전달 뒤: BROWSING, 알림 +0. 끝: SAVED, store.save 2, 파일 v1(FALLBACK) |
| KC-08 | KC-07의 job 1 전달 뒤 `revert()` | SAVE_FAILED, current GPU, 알림 +1(SAVE_FAILED), 파일 v1(CPU) |
| KC-09 | 파일 v1(CPU). load → `browse(GPU)` → `revert()` | current CPU, RESTORED, 알림 +0(시작 1 그대로), jobs 1, `_generation` = browse 전 값 |
| KC-10 | 파일 v1(CPU). load → `commit()` | jobs 2, SAVED, 알림 +1(SAVED), 파일 v1(CPU), 파일 (ino, mtime_ns) 불변 |
| KC-11 | 파일 v1(FALLBACK). start → `browse(GPU)` → `revert()` → job 0 실행·전달 | revert 직후: LOADING, current CPU, 알림 0. 끝: RESTORED, current FALLBACK, 알림 [RESTORED] |
| KC-12 | 파일 v1(GPU). load → `select(FALLBACK, user=True)`(job 1) → `browse(CPU)` → `revert()` → job 1 실행·전달 | revert 직후: current FALLBACK, SAVING, 알림 +0. 끝: SAVED, current FALLBACK, 알림 +1(SAVED), 파일 v1(FALLBACK) |
| KC-13 | ScriptedStore 시작 손 UNAVAILABLE/LOCK_TIMEOUT, 파일 v1(FALLBACK), poller. t0 = 100.0, 시계 105.0 `poll_retry()`(job 1) → `browse(GPU)` → `revert()` → job 1 실행·전달 | RESTORED, current FALLBACK, 알림 +1(RESTORED) |
| KC-14 | store None. `start()` → `browse(GPU)` → `commit()` → `revert()` → `browse(FALLBACK)` → `commit(implicit=True)` | 상태 내내 NO_STORE, current FALLBACK, submit 0, 문구 "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 이 창은 설정을 저장하지 않음" |
| KC-15 | 파일 v1(GPU). load → `commit(implicit=True)` | jobs 1, RESTORED, 알림 +0, notify +0 |
| KC-16 | 파일 v1(CPU). load → `browse(GPU, source="program")` → `commit(implicit=True)` → `commit()` → 실행·전달 | 암묵 commit 뒤: jobs 1, BROWSING, 문구 "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE. 끝: SAVED, 파일 v1(GPU) |
| KC-17 | 파일 v1(GPU). load → `revert()` | current GPU, RESTORED, `_generation` 불변, 알림 +0, notify +0 |
| KC-18 | 파일 v1(GPU). start(LOADING) → `commit()` → job 0 실행·전달 | commit 뒤: jobs 1, LOADING, notify +0. 끝: RESTORED, current GPU, 알림 [RESTORED], 파일 v1(GPU)(쓰기 0) |
| KC-19 | 파일 `b"{"`. load(INVALID, reset_allowed 참) → `browse(GPU)` → `reset(confirmed=True)`(job 1) → 실행·전달 | browse 뒤: BROWSING, reset_allowed 참, 문구 "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨 · 설정 파일 손상" + NOTE. reset 뒤 SAVING. 끝: SAVED, current GPU, store 호출에 reset 1, 파일 v1(GPU) |

- browse의 source는 따로 적지 않으면 user다.
- "알림 [X]"는 그 행에서 announce된 view 상태 목록이다. "+n"은 앞 단계 대비 증가다.

#### 11.5.8 보강 행(분모 밖)

- **X-B1(integration, 실제 시간, Windows):**
  - 자식 프로세스가 `CreateFileW(share 0)`으로 설정 파일을 연다.
  - (a) 1.0 s 보유 중의 `load()`는 상한 재시도 안에 RESTORED(GPU)가 된다(sleep 1회 이상).
  - (b) 3.0 s 보유 중에는 controller(poller, 실제 시계)의 시작 load가 READ_BUSY가 되고, 그 뒤 예약 시각(t0 + 5 s)까지 기다린 재조회가 RESTORED가 된다.
  - 1회 실행이고 약 8 s다.
- **X-B3(integration):**
  - ScriptedStore 시작 = 손 UNAVAILABLE/LOCK_TIMEOUT
  - 다른 writer가 부재 파일에 FALLBACK을 저장한다(observed "ABSENT").
  - `select(CPU, user=True)` → CONFLICT(UNOBSERVED), 파일 v1(FALLBACK)
  - 다시 `select(CPU, user=True)` → SAVED, 파일 v1(CPU)
- **X-02 재기대(integration 304~320):** 프로그램 선택 뒤 늦은 load
  - 상태 RESTORED → **BROWSING**
  - current FALLBACK, file_policy GPU, 저장 0은 그대로다.
  - 문구는 TX-08 형(AUTO, program) "현재 실행: AUTO — GPU 우선, CPU 사용 허용 · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다"이다.

### 11.6 다시 기대를 쓰는 기존 행과 회귀 대상(새 분모 아님)

| 위치 | 바꾸는 것 |
|---|---|
| integration :285(R other_process_changed의 다른 앱 저장) | `observed_revision=DevicePolicyStore(path).load().revision`. 행 의도 유지 |
| integration :372(X-04 해제 뒤 저장) | 같은 방식 |
| integration :498·:506(X-09) | 같은 방식 |
| integration :521(X-10 다른 앱 저장) | 같은 방식 |
| ui :700(U CONFLICT 수립) | 같은 방식 |
| integration :611 | 영향 없음(FUTURE는 미관측이어도 REFUSED) |
| X-02 | §11.5.8 |

- **회귀 목록(단위 1에서 실행만, R3-06):**
  - G16 3파일 전체
  - `tests/ui`의 정책 사용 모듈: `test_resource_policy_ui.py`, `test_gpu_runtime_ui.py`(`setCurrentText` 14곳)
  - `tests/integration/test_resource_policy.py`(:181 `setCurrentText` → program browse)
  - `tests/integration/test_deletion_history_authority.py`(:681·:738 MainWindow에 store 전달)

### 11.7 필수 변이와 검출 행(단위 1)

| ID | 주입 | 검출 행 |
|---|---|---|
| PM-01 | 읽기 재시도 제거 | RB-04·05·07·08 |
| PM-02a | 부재 결과(read None)도 재시도 | RB-16, PF-16 |
| PM-02b | ValidationError도 재시도 | RB-15 |
| PM-03 | READ_BUSY 대신 IO_ERROR | RB-10·11, RR-40 |
| PM-04 | 재조회 일정 제거 | RR ① 24행, RR-37·38 |
| PM-05 | 영구 code도 재조회 | RR ② 10행 |
| PM-06 | 늦은 복원이 generation·BROWSING 무시 | RR ① RESTORED×훑기 2행, KC-01·02 |
| PM-07 | 재조회가 저장 요청 | RR ① 전 행(store save 0) |
| PM-08 | 미관측 비교 복귀(BASE) | UO-03·05·08·13 |
| PM-09 | 미관측이면 부재도 CONFLICT | UO-01 |
| PM-10 | 미관측에서도 멱등 생략 | UO-03 |
| PM-11 | 자리 검사 제거 | PF 15행 |
| PM-12 | replace 재시도 제거 | RT-01~04 |
| PM-13 | replace 재시도를 모든 OSError에 | RT-08 |
| PM-20 | 저장 요청 뒤에도 재조회 | RR-35 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | KC-01·03·05·07(훑기 구간), RR ① 훑기×RESTORED 2행 |
| PM-23 | REFUSED current 미채택 | UO-15 |
| PM-24 | LOCALAPPDATA·잠금 자리 검사 누락 | PF LOCALAPPDATA 3·잠금 3행 |
| PM-25 | 잠금·읽기 deadline 공유 | RB-08 |
| PM-27 | status_text가 UNOBSERVED 문장 대신 REVISION 문장(I-6) | TX-04·05, UO-13·14, RR-36·41·44·45 |
| PM-28 | 닫힌 뒤 대기 재조회 work가 I/O | RR-39 |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | KC-06·08 |
| PM-37 | revert가 진입 generation을 되돌리지 않음 | KC-11·12·13 |
| PM-38 | BROWSING 중 CONFLICT를 즉시 채택 | KC-05 |
| PM-40 | 암묵 commit이 BROWSING·source 조건 무시 | KC-15·16 |
| PM-41 | poller 없이 일정·꼬리 | RR-43 |
| PM-42 | 재조회 work가 요청 표지 무시 | RR-36 |
| **PM-48** | 대기 저장이 원래 reason 대신 REVISION을 냄(I-6) | UO-14, RR-45 |
| **PM-49** | 첫 요청이 미표시 재조회 채택을 None으로 되돌리지 않음(R3-I1) | RR-41·44 |
| **PM-50** | LOADING 중 비훑기 명시 commit이 저장(R3-02) | KC-18 |
| **PM-51** | BROWSING·그림자 INVALID의 reset 거부(R3-03) | KC-19, G16-N reset 12행 |
| **PM-52** | BROWSING INVALID·FUTURE 문구가 저장을 약속(R3-03) | TX-09·10, RR ① 훑기×{INVALID, FUTURE} 4행 |
| **PM-53** | 요청마다 표지 lock 획득(R3-I2) | RR-45 |

- **필수 합계: 단위 1 33개.** r3의 27개에 decisions-r4와 R3-05에서 나온 6개(PM-48~53)를 더했다.
- **PM-21(재조회 채택이 conflicted 무시)은 도달 불가 방어로 등가 선언한다(r3, R2-02 판정).** white-box 단언을 두지 않는다.
- **선택 변이(실행한다):**

| ID | 주입 | 검출 행 |
|---|---|---|
| PM-44 | revert가 그림자 CONFLICT를 채택하지 않음 | KC-06 |
| PM-45 | 비BROWSING revert가 origin 복귀 | KC-17 |
| PM-46 | NO_STORE가 BROWSING 진입 | KC-14 |
| PM-47 | program BROWSING이 user 문구 | TX-08, KC-16 |

- **판정:** 변이는 정확 tree 사본에서 하나씩 적용한다. 대상 노드 실행이 failed > 0, error 0, 검출 행 포함일 때 KILLED다. 적용 실패나 수집 오류는 INVALID다.
- **기존 G16 변이 M01~M19·GM1~GM10의 회귀 재실행은 HEAVY 요청으로 root가 정한다.**

### 11.8 BASE FAIL 손 예상(착수 때 실측)

| 가족 | 예상 BASE FAIL | 근거 |
|---|---:|---|
| RB | 6 | 읽기 fault {1회, 199회, 영구} × 잠금 {free, 199 busy}. BASE는 PermissionError를 IO_ERROR로 낸다 |
| RR | 45 | 활성화·일정·훑기 API가 없다 |
| UO | 5 | UO-03·05·08·13·14. UO-15는 BASE도 PASS할 수 있다(BASE `reset_invalid(None)`가 비교 없이 진행) |
| PF | 15 | BASE는 자리 검사가 없다(조상 파일 → DEFAULT 또는 IO_ERROR, 설정 디렉터리 → IO_ERROR, 잠금 디렉터리 → LOCK_TIMEOUT 2 s). PF-16·17은 PASS |
| RT | 0 | BASE에 replace 재시도가 있다 |
| TX | 10 | 새 keyword |
| KC | 19 | 새 API |
| 합 | **100** | |

- X-02 재기대, X-B1, X-B3도 BASE에서 FAIL 예상이다. 01b로 고친 6곳은 BASE에서도 PASS다.

### 11.9 배치·시간·게이트

| 파일 | 새 행 |
|---|---|
| `tests/unit/test_device_policy.py` | RB 16, TX 10, census |
| `tests/integration/test_device_policy.py` | RR 45, UO 15, PF 17, RT 8, KC 19, X-B1·X-B3, X-02 재기대, 01b 5곳, census |
| `tests/ui/test_device_policy_ui.py` | :700 한 줄(01b) |

- **시간:** BASE의 G16 3파일 시간을 착수 첫 실행에서 잰다. 목표는 단위 1 새 행 + 10 s 안이다. 실제 시간 행은 X-B1 하나(약 8 s)다.
- **게이트:**
  - 이 문서 봉인 → 코드
  - BASE FAIL 실측 → 후보 PASS
  - 새 행 LF 3회·CRLF 1회
  - 필수 변이 33 전수와 선택 4
  - G16 3파일과 §11.6 회귀 목록
  - 정적 3종(ruff check, ruff format --check, mypy)
  - 정확 tree CRLF 전체 회귀 + coverage 7종은 HEAVY(root)

### 11.10 단위 2 예정(자기완결용 사본, 단위 2가 확정)

- **파일:** `src/recoryn/ui/main.py`의 정책 블록 배선만, `tests/ui/test_device_policy_ui.py`, g16 문서. GS-P01c 공개와 G-P16b-1 공개 뒤다.
- **C-W1 재조회 타이머:**
  - `start()` 전에 `enable_retry_poll()`을 부르고 single-shot QTimer 하나를 둔다.
  - 매 notify 뒤 다시 건다. `next_retry_at()`이 None이면 멈추고, 아니면 max(0, 예약 − controller 시계 현재)로 건다.
  - 만료 때 `poll_retry()`를 부른다.
  - closeEvent의 busy 검사 뒤 멈추고 다시 걸지 않는다(PM-19). `_tick`에는 넣지 않는다.
- **C-W2 입력 분류:**
  - Enter·Return → `commit()`. Escape(목록 닫힘) → `revert()`
  - 닫힌 상태의 탐색 키·휠·타입어헤드 → 사용자 입력 표지. 그 뒤의 `currentIndexChanged`는 `browse(source="user")`다.
    - **R3-I3: 표지는 그 키·휠 이벤트를 처리하는 동안만 유효하다.**
  - 표지 없는 `currentIndexChanged`(복원 guard 밖) → `browse(source="program")`
  - 목록에서 온 `activated` → `commit()`. 닫힌 키·휠에서 온 `activated`는 무시한다.
  - focusOutEvent 이유 Tab·Backtab·Mouse·Shortcut → `commit(implicit=True)`. 그 밖의 이유는 무시한다.
- **C-W3 닫기:** `if self.busy: return` → `policy.commit(implicit=True)` → 재조회 타이머 정지 → `policy.close()`
  - 닫기 지연 상한 = 시작된 work 1개 + 대기 저장 work 수 × 약 4 s. 대기 저장을 합치지 않는다.
- **C-W4:** 기존 `_show_policy`가 표시와 알림을 한다. BROWSING은 알림 0이다.
- **가족(r3):**

| 가족 | 행 | 내용 |
|---|---:|---|
| KB | 47 | 훑기 입력 {↓, End, 휠, 타입어헤드} × 끝 {없음, Enter, 목록, Tab, Backtab, 마우스, 단축키, Escape, 창 닫기} 36. 연쇄 2, Enter만 1, busy 닫기 1, 비확정 초점 {Popup, ActiveWindow} 2, 훑기 없는 {Backtab, 마우스, 단축키, 닫기} 4, 프로그램 선택 뒤 닫기 1 |
| RG | 8 | Qt 신호 사실(닫힌 ↓·휠·Alt+↓·클릭의 `activated`, 닫힌 Enter의 `activated` 0, Space·F4 목록 열림, FocusOut 이유 Tab·Backtab·Mouse·Shortcut, Popup·ActiveWindow) |
| RW | 8 | 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기}. controller 시계를 창 생성 전에 `partial(PolicyController, monotonic=fake)`로 주입한다 |

- **R3-05 2:** KB-46(닫기)과 Escape 행의 "저장 0"은 store save 호출 수(spy)로 정의한다. 파일 bytes만으로는 같은 bytes 멱등 저장 변이를 구별하지 못한다.
- **R3-05 3:** U 재기대 문장. 실제 ↓ → 저장 0·BROWSING. 이어 Enter → 저장 1. 알림은 SAVED면 POLITE 1이다. INVALID·FUTURE·SAVE_FAILED이면 REFUSED·FAILED 응답이고 ASSERTIVE 1이다.
- **필수 변이(단위 2, 11):** PM-14, 15, 16, 17, 18, 19, 26, 30, 31, 39, 43
- **보강:** X-B2(창 닫기 뒤 재조회 타이머 0, 시작된 재조회 응답 무시)

### 11.11 한계

- Windows에서 PermissionError의 공유 위반과 ACL 거부를 구별하지 않는다. ACL 거부 파일은 READ_BUSY로 보이고, 재조회 3회 뒤 멈춘다.
- **I-1 결과:** 재조회 결과가 훑는 중에 도착해 그림자로만 반영되면, revert로 본 뒤라도 첫 저장은 CONFLICT/UNOBSERVED가 된다. 사용자는 한 번 더 선택해야 한다(덮기 0).
- **I-3:** GUI가 REFUSED·CONFLICT 채택 때 `chain.lock`을 잡는다. 대기 저장 work가 store I/O 중이면 그 work가 끝날 때까지 기다릴 수 있다. G16의 CONFLICT 채택과 같은 성질이며, 상한은 work 1개 약 4 s다.
- Qt 신호 사실은 단위 2의 RG에서 실측한다.
- 전원 장애 내구성은 주장하지 않는다.

### 11.12 구현 결과(G-P16b-1, 기준 `8e4e533`)

#### 11.12.1 파일별 구현

| 파일 | 내용 |
| --- | --- |
| `src/recoryn/app/device_policy.py` | store: load 읽기 상한 재시도(READ_BUSY, 별도 deadline), 미관측 저장 UNOBSERVED, 위치 자리 판정(`PolicyIo.lstat`, `_check_places`). controller: `browse`·`commit`·`revert`, BROWSING 그림자와 응답 우선순위 #1~#5, 요청 표지와 R3-I1, 재조회 API(`enable_retry_poll`·`next_retry_at`·`poll_retry`, `monotonic=`), 문구 keyword(`reason`·`retrying`·`source`·`read_state`), BROWSING·그림자 INVALID의 reset. `select(policy, *, user)`는 browse(+commit)로 유지 |
| `tests/unit/test_device_policy.py` | RB 16, TX 10, census 1 |
| `tests/integration/test_device_policy.py` | RR 45, UO 15, PF 17, RT 8, KC 19, X-B1·X-B3, census 1, 01b 5곳, X-02 재기대 |
| `tests/ui/test_device_policy_ui.py` | :700 01b 한 곳(관측 revision을 넘김) |

#### 11.12.2 실측

- **BASE FAIL**(BASE 제품 + 후보 시험): RB 6(RB-04·05·07·08·10·11), RR 45, UO 5(UO-03·05·08·13·14), PF 15, RT 0, TX 10, KC 19 = **100**. §11.8의 손 예상과 같다.
  - 보강 행 X-02 재기대·X-B1·X-B3도 FAIL이다. UO-15는 예상대로 BASE PASS다.
- **작성 중 정정 1건:** 첫 BASE 실측에서 UO-13~15가 BASE에 없는 `monotonic=` keyword 때문에 TypeError로 실패했다. 시험 장치가 poller 없는 행에도 시계를 넘겼기 때문이다. 시계는 poller가 있을 때만 넘기도록 고쳐 의미 차이로 실패하게 했다.
- **영향 실측:** 새 제품 + 기존 시험은 21 FAIL이었고, 모두 §11.6의 01b 목록(R-64~72, X-02, X-04, X-09, X-10, U-65~72)이다. N reset 12행은 R3-03으로 그대로 PASS다.

| 게이트 | 결과 |
| --- | --- |
| G16 3파일 LF(3회) | 784 passed ×3(31.6~32.4 s). BASE 650 passed 23.5 s |
| G16 3파일 CRLF(1회) | 784 passed |
| 회귀 목록(§11.6) LF | 896 passed |
| ruff check · ruff format --check · mypy | 통과(244파일 · 100 source files) |
| 시간 | +8.6 s 중 X-B1 8.2 s. 나머지 새 행은 약 0.4 s(목표 +10 s 안) |

#### 11.12.3 변이(HEAVY, root 승인)

- **방법:** 8e4e533 archive + 후보 5파일 사본에서 한 번에 하나씩 적용했다. 단일 프로세스, 순차 실행이다.
  - 노드는 unit·integration 두 파일이다. 실제 시간 행 X-B1은 제외해 520 노드다.
  - span은 모두 정확히 1회 출현을 확인했다.
- **판정:** exit 1, failed > 0, error 0, 기대 검출 행 전부 실패일 때 KILLED다.
- **CONTROL:** 520 passed
- **결과:** 필수 **33/33 KILLED**, 선택 **4/4 KILLED**. 기대 검출 행 누락 0, error 0, 합계 약 11.5분이다.

| ID | 주입 | 결과(failed 수) | 기대 검출 행 |
| --- | --- | --- | --- |
| PM-01 | 읽기 재시도 제거 | KILLED 7 | RB-04·05·07·08 |
| PM-02a | 부재 결과도 재시도 | KILLED 6 | RB-16, PF-16 |
| PM-02b | ValidationError도 재시도 | KILLED 1 | RB-15 |
| PM-03 | READ_BUSY 대신 IO_ERROR | KILLED 3 | RB-10·11, RR-40 |
| PM-04 | 재조회 일정 제거 | KILLED 35 | RR-01~24, RR-37·38 |
| PM-05 | 영구 code도 재조회 | KILLED 14 | RR-25~34 |
| PM-06 | 늦은 응답이 generation·BROWSING 무시 | KILLED 16 | RR-04·16, KC-01·02 |
| PM-07 | 재조회가 저장 요청 | KILLED 31 | RR-01~24 |
| PM-08 | 미관측 비교 복귀(BASE) | KILLED 10 | UO-03·05·08·13 |
| PM-09 | 미관측이면 부재도 CONFLICT | KILLED 3 | UO-01 |
| PM-10 | 미관측에서도 멱등 생략 | KILLED 1 | UO-03 |
| PM-11 | 자리 검사 제거 | KILLED 15 | PF-01~15 |
| PM-12 | replace 재시도 제거 | KILLED 6 | RT-01~04 |
| PM-13 | replace 재시도를 모든 OSError에 | KILLED 1 | RT-08 |
| PM-20 | 요청이 재조회 일정을 끝내지 않음 | KILLED 1 | RR-35 |
| PM-22 | 훑기 중 늦은 응답이 SAVED·RESTORED 표시 | KILLED 22 | KC-01·03·05·07, RR-04·16 |
| PM-23 | REFUSED current 미채택 | KILLED 1 | UO-15 |
| PM-24 | LOCALAPPDATA·잠금 자리 미검사 | KILLED 6 | PF-01~03·13~15 |
| PM-25 | 잠금·읽기 deadline 공유 | KILLED 2 | RB-08 |
| PM-27 | UNOBSERVED에 REVISION 문장 | KILLED 8 | TX-04·05, UO-13·14, RR-36·41·44·45 |
| PM-28 | 닫힌 뒤 대기 재조회 work가 I/O | KILLED 1 | RR-39 |
| PM-29 | revert가 그림자 긴급 상태를 알리지 않음 | KILLED 2 | KC-06·08 |
| PM-37 | revert가 진입 generation을 되돌리지 않음 | KILLED 4 | KC-11·12·13 |
| PM-38 | BROWSING 중 CONFLICT 즉시 채택 | KILLED 1 | KC-05 |
| PM-40 | 암묵 commit이 BROWSING·source 무시 | KILLED 2 | KC-15·16 |
| PM-41 | poller 없이 일정·꼬리 | KILLED 1 | RR-43 |
| PM-42 | 재조회가 요청 표지 무시 | KILLED 2 | RR-36 |
| PM-48 | 대기 저장이 REVISION을 냄 | KILLED 2 | UO-14, RR-45 |
| PM-49 | 첫 요청이 미표시 재조회 채택을 유지 | KILLED 2 | RR-41·44 |
| PM-50 | LOADING 중 비훑기 명시 commit이 저장 | KILLED 1 | KC-18 |
| PM-51 | BROWSING·그림자 INVALID의 reset 거부 | KILLED 15 | KC-19, G16-N reset 12 |
| PM-52 | BROWSING INVALID·FUTURE 문구가 저장 약속 | KILLED 7 | TX-09·10, RR-06·08·18·20 |
| PM-53 | 요청마다 표지 lock 획득 | KILLED 1 | RR-45 |
| PM-44(선택) | revert가 그림자 CONFLICT 미채택 | KILLED 1 | KC-06 |
| PM-45(선택) | 비BROWSING revert가 origin 복귀 | KILLED 1 | KC-17 |
| PM-46(선택) | NO_STORE가 BROWSING 진입 | KILLED 1 | KC-14 |
| PM-47(선택) | program BROWSING이 user 문구 | KILLED 3 | TX-08, KC-16 |

- PM-21은 도달 불가 방어로 등가 선언했다(§11.7). 실행하지 않았다.
- **기존 G16 변이 M01~M19·GM1~GM10의 회귀 재실행은 하지 않았다.** root 판정(r71)에 따라 정확 tree QA 때 정한다.

#### 11.12.4 남은 위험·미검증

- Qt 신호 사실과 main.py 배선(재조회 타이머, 입력 분류, 닫기 확정)은 단위 2에서 실측한다. 단위 1만 공개된 동안은 poller가 없어 재조회가 일어나지 않는다.
- 작성자 해석 I-1~I-8(§11.2)은 비작성자 검토 대상이다.
- 정확 tree CRLF 전체 회귀와 coverage 7종은 root HEAVY다.
- 전원 장애 내구성은 주장하지 않는다. 실제 Credential Manager·네트워크는 쓰지 않았다.

### 11.13 r2 보강 — R3-03 × R3-I1 교차 칸(GP16B1-P9-01, decisions-r5 (a))

- **근거:**
  - 비작성자 검토 R1(p9): ACCEPTABLE, S3 GP16B1-P9-01. "그림자에서만 채택된 INVALID 위의 reset" 칸을 고정하는 행이 없었다.
  - root 판정 decisions-r5 (a): 지금의 안전한 동작을 유지하고 행 1개로 고정한다.
- **제품 변경:** 0
- **칸의 결과(판정으로 확정):**
  - 일시 시작 → 사용자 훑기 → 재조회가 INVALID를 읽어 채택한다. 훑는 중이라 그림자에만 반영되고 #4 표시는 아니다. 이때 `reset_allowed`는 참이다(R3-03).
  - **첫 reset:** R3-I1이 R3-03보다 앞선다. 첫 요청이 미표시 재조회 채택을 None으로 되돌리므로 `reset_invalid(None)`이 CONFLICT/UNOBSERVED를 낸다. 표시는 INVALID(current = 훑은 값, `reset_allowed` 참)이고, 파일은 그대로(쓰기 0), 알림은 [UNAVAILABLE, INVALID]다. 이 표시 때 관측 revision을 채택한다.
  - **두 번째 reset:** SAVED, 파일 = 훑은 값 v1이다. store 호출은 `["load", "load", "reset", "reset"]`이다.
- **행 G16B-RR-46**(`reset_after_shadow_adoption`, RR ⑥ 이름 행 뒤): 위 단계를 손 기대로 고정한다.
  - INVALID 문구: "현재 실행: GPU_ONLY · 설정 파일 손상 · 저장 안 됨, 다음 시작에 유지되지 않을 수 있음. ‘설정 재설정’으로 교체할 수 있습니다" + NOTE
- **분모:** r2에서 RR 45 → 46, 단위 1 130 → 131, G16 예정 합계 829 → 830이었다. r3에서 RR 47, 단위 1 132, 831로 다시 고쳤다(§11.4, §11.14).
- **변이:**
  - MP9-6(검토자 변이: reset 경로에서만 `_begin_request()` 앞뒤로 `chain.revision`을 보존해 R3-I1을 건너뜀)은 **KILLED**다.
  - RR-46만 실패한다. 첫 reset 결과가 ('SAVED', '')이고, 기대는 ('CONFLICT', 'UNOBSERVED')다.
  - span 변이는 검토자의 변이 파일과 byte가 같다.
- **실측(8e4e533 + r2 후보 5파일):**
  - RR-46 단독 LF PASS
  - integration 파일 LF·CRLF 366 passed
  - G16 3파일 LF 785 passed
  - 정적 3종 통과
- **TX-09 관찰:** 바꾸지 않는다(판정 r5: 문구가 저장을 약속하지 않음).

### 11.14 r3 보강 — R3-I1 × revert 칸(GP16B1-RC-01, decisions-r6 (a))

- **근거:**
  - root 비작성자 재확인(r2 RECHECK_PASS)이 r2 범위 밖 S3 GP16B1-RC-01을 냈다. 재확인자 변이 RC-3(revert가 그림자를 보이면 "표시됨"으로 취급)이 G16 785행을 모두 통과했다.
  - root 판정 decisions-r6 (a): 지금의 안전한 동작을 유지하고 행 1개로 고정한다. O-2는 §11.4 분모 표를 r3 값으로 고친다.
- **제품 변경:** 0
- **칸의 결과(작성자 해석 I-1, 판정으로 확정):**
  - 일시 시작 → 사용자 훑기 → 재조회 RESTORED가 그림자에만 채택된다.
  - **Escape(revert):** RESTORED를 표시하고 알린다. 그래도 revert 표시는 #4 행이 아니므로 "재조회 채택 표시"로 세지 않는다.
  - **이어지는 첫 선택:** R3-I1이 그 채택을 None으로 되돌린다. CONFLICT/UNOBSERVED이고 파일은 그대로(쓰기 0)이며, 문구는 "먼저 확인했습니다(파일: …)"다.
  - **두 번째 선택:** CONFLICT 표시 때 관측 revision을 채택했으므로 SAVED다.
- **행 G16B-RR-47**(`select_after_shadow_revert`, RR-46 뒤): 위 단계를 손 기대로 고정한다(파일 v1(GPU), 훑기 AUTO, 선택 CPU_ONLY).
  - store 호출은 `["load", "load", "save", "save"]`다.
  - 알림은 [UNAVAILABLE, RESTORED, CONFLICT]다.
- **분모:** RR 47, 단위 1 **132**, G16 예정 합계 831(단위 2의 63 포함). §11.4 표와 합계 문장을 이 값으로 고쳤다. census의 RR 기대는 47이다.
- **변이:**
  - RC-3(재확인자 변이)은 **KILLED**다. RR 이름 행 중 RR-47만 실패한다(첫 선택이 바로 SAVED가 됨).
  - MP9-6(r2)은 KILLED를 유지한다(RR-46).
- **실측(8e4e533 + r3 후보 5파일):**
  - RR 이름 행 13 + census PASS
  - integration 파일 LF·CRLF 367 passed
  - G16 3파일 LF 786 passed
  - 정적 3종 통과

## 12. DEF-G16-GUIDE — Ollama 정책 거부 안내의 저장 서술(S3 후속, 기준 `580d6ee`)

- **배정:** root r92. 작성 rcy-claude-p8.
- **근거:** `build/g-p16b-contract/decisions-r1.json` OBS-1(stale guidance, S3), 조사 `build/d06-onboarding/next-wave-survey-02.md:105`(§C)
- **경우의 수:** `build/def-g16-guide/case-space.md`(r1, 2026-12-23T12:42:42Z)와 `build/def-g16-guide/r2/case-space-r2.md`(r2, 2026-12-23T13:07:45Z). 둘 다 코드보다 먼저 봉인했다.
- **r2(판정 `build/def-g16-guide/decisions-r1.json`):** 같은 낡은 문장이 있던 `src/recoryn/ui/models.py`의 `OLLAMA_POLICY_NOTE`까지 범위를 넓혔다.
- **바꾼 것:**
  - `src/recoryn/ui/ai_bridge.py`의 `_GUIDANCE["RESOURCE_POLICY_UNVERIFIED"]` 꼬리 한 문장
  - `src/recoryn/ui/models.py`의 `OLLAMA_POLICY_NOTE` 한 문장과 그 표시 코드의 낡은 주석 두 줄
  - `tests/ui/test_resource_policy_ui.py`의 새 4행
  - 제품 동작은 바뀌지 않는다.

### 12.1 사실과 문구

- 정책 저장(§10, §11): 직접 고른 정책은 `%LOCALAPPDATA%/Recoryn/preferences/device-policy.json`에 저장되고, 다음 시작에 복원된다(RESTORED). CPU_ONLY는 설정이 없거나(DEFAULT), 손상(INVALID)·새 버전(FUTURE_VERSION)·읽기 실패(UNAVAILABLE)일 때의 안전값이다. `1366de2`와 `bf33c6d`의 `device_policy.py` 모두 같다.
- 옛 꼬리 " · 정책은 자동으로 바뀌지 않으며, 앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다"는 G16 이후 사실이 아니었다.
- 새 꼬리는 " · 정책은 자동으로 바뀌지 않으며, 직접 고른 정책은 이 PC 사용자 설정에 저장됩니다(설정이 없거나 손상·새 버전·읽기 실패이면 CPU_ONLY로 시작)"다. 저장 문장은 같은 파일 POLICY_DESCRIPTION(`ai_bridge.py:164-169`)과 같은 말이다.
- 저장 실패·충돌·저장하지 않는 창·아직 확정하지 않은 선택에서는 저장되지 않는다. 이 경우는 정책 상태 줄이 알린다.
- **모델 패널 노트(r2):** `OLLAMA_POLICY_NOTE`(`ui/models.py:39-45`)의 "정책은 자동으로 바꾸지 않으며, 앱을 다시 시작하면 기본값 CPU_ONLY로 돌아갑니다."를 "정책은 자동으로 바꾸지 않으며, 직접 고른 정책은 이 PC 사용자 설정에 저장됩니다(설정이 없거나 손상·새 버전·읽기 실패이면 CPU_ONLY로 시작)."로 고쳤다. 나머지 문장은 그대로다. 표시 코드의 주석("until the policy is remembered (G-P16) the default CPU_ONLY refuses local Ollama on every start")도 G-P16 이후 사실로 고쳤다.

### 12.2 시험

- 기존 단언 중 이 꼬리나 모델 패널 노트를 보는 것은 0이었다(`git grep` 전수). 그래서 바뀐 기존 기대는 0이다. 앞부분을 부분 단언하는 행(`test_resource_policy_ui.py:294`·`:467`, `test_device_policy_ui.py:457`)은 그대로 참이다.
- 새 행은 `policy_block_status`를 직접 부르고, 손으로 쓴 문구 전체와 정확히 비교한다.

| ID | 입력 | 기대 |
|---|---|---|
| DEF-G16-GUIDE-01 | `RESOURCE_POLICY_UNVERIFIED`, `CPU_ONLY` | 접두 + 앞부분(CPU_ONLY) + 새 꼬리, CAPABILITY, `execution_policy` |
| DEF-G16-GUIDE-02 | 같은 code, `GPU_ONLY`, 접두 `AI: BLOCKED` | 접두 + 앞부분(GPU_ONLY) + 새 꼬리 |
| DEF-G16-GUIDE-03 | `RESOURCE_GPU_UNSUPPORTED`, `GPU_ONLY` | 바뀌지 않은 GU 문구(회귀 고정) |
| DEF-G16-GUIDE-04(r2) | 실제 MainWindow의 `model_panel.ollama_policy_note.text()` | 새 노트 문구 전체(정확 일치) |

### 12.3 실행 결과(작성자, 이 PC)

| 실행 | 결과 |
|---|---|
| BASE(`580d6ee` + r2 시험만) | 01·02·04 FAIL(옛 문구), 03 PASS |
| 관련 5모듈 `580d6ee` + r2 후보 LF / CRLF | 1,211 / 1,211 |
| 같은 5모듈 main `6d10bfd` + r2 후보 LF | 1,211 |
| r1(참고) | `580d6ee` LF·CRLF, `1366de2` LF 각 1,210 |
| 정적 | ruff check·format PASS, `mypy src/recoryn scripts packaging` 100파일 0 issue |

- 관련 5모듈은 `tests/ui/test_resource_policy_ui.py`, `tests/ui/test_device_policy_ui.py`, `tests/unit/test_resource_policy.py`, `tests/unit/test_resource_followup.py`, `tests/integration/test_resource_policy.py`다.

**변이(두 UI 모듈 467 node, r2)**

| 변이 | 결과 |
|---|---|
| MG1 꼬리를 옛 문장으로 | 01·02만 FAIL. 새 행 전에는 이 회귀를 잡는 시험이 없었다 |
| MG2 안전값 괄호 삭제 | 01·02만 FAIL |
| MG3 PV 앞부분의 `{policy}`를 CPU_ONLY로 고정 | 02와 기존 `test_aux_blocked_policy_job_without_a_capture_is_shown_honestly` FAIL |
| MG4 GU의 "자동 변경 없음" 삭제 | 03과 기존 G11-UA-085~088 FAIL |
| MG5 노트 문장을 옛 문장으로 | 04만 FAIL |
| MG6 노트의 원격 제공업체 문장 삭제 | 04만 FAIL |

### 12.4 남는 것

- r1이 보고한 `ui/models.py` 노트는 r2에서 고쳤다.
- a11y 전체(1,254)는 HEAVY라 돌리지 않았다. POLICY_DESCRIPTION은 바뀌지 않았고, a11y 시험에는 이 code의 단언이 없다.
- 원격 CI, 실제 GUI 표시 폭

## 13. G-P16b-2 — 정책 블록 배선(main.py, 구현, 단위 2)

- **배정:**
  - r1: root r82(구현), r83(16b-1 r3 먼저), r111(HEAVY 승인, BASE `ad4a7b1`). 작성 rcy-claude-pa, 계약 작성 rcy-claude-pb.
  - r2: root r134(판정 decisions-r7·r8). r2 변경분 작성 rcy-claude-p8.
- **근거:** 계약 r3 §4 C-W1~C-W4, cases r3 §2.2·§3·§4, decisions-r1~r8, 단위 1 API(§11), 검토 R1(`build/g-p16b-2/review-root-r1/report.md`, RV-01~06)
- **경우의 수:**
  - 봉인본 `build/g-p16b-2/case-space.md` `60d67307…`(r1)
  - r2 추록 `build/g-p16b-2/r2/case-space-r2.md` `2d1525eb…`. r2 코드보다 먼저 봉인했다.
  - 봉인본은 문서 절을 §12로 적었으나, §12는 DEF-G16-GUIDE가 먼저 쓰므로 이 절은 §13이다.
- **BASE(r2):** UI-S3-AB r3 후보(main `44fa342` 위)
  - r1 BASE는 main `ad4a7b1`이었다.
  - 두 BASE에서 정책 관련 bytes(`device_policy.py`, G16 시험 3파일, 이 문서의 §12까지)는 같다. `main.py`의 차이는 UI-S3-AB 변경뿐이고, 정책 블록 밖이다.
- **바꾼 파일(BASE 대비):** `src/recoryn/ui/main.py`(+95/−8), `tests/ui/test_device_policy_ui.py`(+649/−13), 이 문서(§13). `device_policy.py`는 바꾸지 않는다.

### 13.1 배선 명세

**C-W2 입력 분류(`PolicyComboBox`)**

| 입력 | 처리 |
|---|---|
| 닫힌 콤보의 Enter·Return | 신호 `confirmed(False)`(명시 commit). 이벤트를 받는다 |
| 닫힌 콤보의 Escape | 신호 `reverted`. 이벤트를 받는다 |
| 그 밖의 keyPress(↓·↑·PageUp·PageDown·Home·End·타입어헤드), wheel | 처리하는 **동안만** 입력 표지 `user_input` = 참(R3-I3). 처리 뒤 거짓. Space·F4·Alt+↓는 목록을 연다(Qt 그대로) |
| focusOut, 이유 Tab·Backtab·Mouse·Shortcut | `confirmed(True)`(암묵 commit). 목적지가 활성 재설정 버튼이면 창이 무시한다(r2 RV-02, 아래) |
| focusOut, 그 밖의 이유(Popup·ActiveWindow·Other) | 무시 |

**MainWindow 정책 슬롯**

| 슬롯 | 동작 |
|---|---|
| `_policy_changed(index)` | 복원 guard면 무시. 아니면 `policy.browse(policy, source="user" if 표지 else "program")` |
| `_policy_activated(index)` | 표지가 참이면 무시(닫힌 키·휠은 이미 browse). 아니면 `policy.commit()`(목록 선택. 표지 없는 합성 emit도 같음) |
| `confirmed(implicit)` | **r2 RV-02 (a):** implicit이고, 재설정 버튼이 활성이고, `QApplication.focusWidget()`이 그 버튼이면 아무것도 하지 않는다. 버튼 press가 재설정 질문으로 이어진다. 그 밖에는 `policy.commit(implicit=implicit)` |
| `reverted` | `policy.revert()` |

- **RV-02 적용 범위:**
  - focusOut의 암묵 확정에만 적용된다. 닫기의 암묵 commit은 closeEvent가 controller를 직접 부르므로 그대로다.
  - 버튼에서 다시 다른 곳으로 가면 콤보에 초점이 없으므로 확정이 없다.
  - 재설정 질문에 예이면 훑은 값으로 손상 파일을 교체한다. 아니요이면 쓰기 0이고 BROWSING이다.

**C-W1 재조회 타이머**

- `policy.start()` 전에 `enable_retry_poll()`을 부른다. single-shot `QTimer` `_policy_retry`를 둔다.
- 매 `_show_policy` 뒤 `next_retry_at()`이 None이면 정지한다. 아니면 `math.ceil(max(0, 예약 − policy._clock()) × 1000)` ms로 다시 건다. r2에서 반올림을 올림으로 바꿨다(RV-01).
- 만료하면, 닫는 중이 아닐 때 `poll_retry()`를 부른다.
- **C-W1 추록(r2, RV-01):** `poll_retry()`가 False이고 예약이 남아 있으면 같은 규칙으로 다시 건다.
  - False인데 예약이 남는 경우는 "시계 < 예약" 하나뿐이다. `_ticket ≠ 0`·닫힘·poll 없음이면 `next_retry_at()`이 None이다(`device_policy.py` :712·:717·:722·:756·:823-824).
  - 그래서 재무장 간격은 1 ms 이상이다. 0 ms 반복은 없다.
- `_tick`에는 넣지 않는다. PreciseTimer는 쓰지 않는다(판정상 선택. 이른 만료는 재무장이 바로잡는다).

**C-W3 닫기:** closeEvent는 `busy` 확인 → `policy.commit(implicit=True)` → `_policy_retry.stop()` → 기존 닫기 순서다. 대기 저장은 합치지 않는다. shutdown의 `_policy_pool.waitForDone()`이 시작된 쓰기와 대기 쓰기를 끝낸다(지연은 §13.8).

**C-W4:** 기존 `_show_policy`가 표시와 알림을 한다. BROWSING은 controller가 announce=False로 notify하므로 알림 0이다.

**작성자 해석(구현 검토자 확인 대상)**

| ID | 해석 | 이유 |
|---|---|---|
| I-U2-1 | 표지 없는 `activated`는 목록 선택으로 보고 명시 commit한다 | RG 실측: 닫힌 키·휠의 `activated`는 그 이벤트 처리 중 동기로 난다. 기존 `select()` 장치(`setCurrentIndex` 뒤 `activated.emit`)가 "사용자 확정 = 저장"으로 계속 판정된다 |
| I-U2-2 | 타이머 간격에 `policy._clock`(controller 단조 시계)을 쓴다 | 계약 C-W1 "policy 시계의 현재". 단위 1에 공개 시계가 없고 단위 2는 `device_policy.py`를 바꾸지 않는다. 검토 R1은 다음 단위 1 변경 때 공개 접근자를 권했다 |
| I-U2-3 | 단축키 초점 이동은 `widget.setFocus(Qt.ShortcutFocusReason)`로 만든다 | 창에 mnemonic이 없다. buddy 단축키가 Qt 안에서 주는 이유 값과 같다(RG-07) |

### 13.2 Qt 실측(봉인 전, BASE 창, offscreen)

**r1 RG**

| 행 | 입력 | 실측 |
|---|---|---|
| RG-01 | 닫힌 ↓ | `activated` 1, `currentIndexChanged` 1, index 0 → 1 |
| RG-02 | 휠 아래 1칸 | `activated` 1, changed 1, index 0 → 1 |
| RG-03 | Alt+↓ → ↓ → Enter | 목록 열림, `activated` 1 |
| RG-04 | 목록 열고 항목 2 클릭 | `activated` 1, index → 2 |
| RG-05 | 닫힌 Enter | `activated` 0, changed 0 |
| RG-06 | Space, F4 | 목록 열림, `activated` 0 |
| RG-07 | Tab·Backtab·마우스·단축키 | FocusOut 이유 Tab·Backtab·Mouse·Shortcut 각 1 |
| RG-08 | 목록 열기 / 다른 창 활성화 | [Popup, Other] / [ActiveWindow] |

계약 C-W2의 가정과 모두 일치했다. RG 행은 후보 창에서 같은 사실을 다시 확인하는 사실 기록 행이다.

**r2 F(INVALID 파일, 재설정 버튼 활성, 콤보 초점)**

| ID | 조작 | 콤보 FocusOut 때 `QApplication.focusWidget()` |
|---|---|---|
| F-1 | Tab | 재설정 버튼(이유 Tab) |
| F-2 | 재설정 버튼 마우스 클릭 | 재설정 버튼(이유 Mouse). press가 버튼에 닿는다 |
| F-3 | Backtab | "모델 폴더 선택" 버튼 |
| F-4 | `local_model` 마우스 클릭 | `local_model` |
| F-5 | (RESTORED, 버튼 비활성) 버튼에 단축키 초점·Tab·마우스 | 버튼은 초점을 받지 않는다(콤보, 다음 체크박스, 콤보) |

Qt는 FocusOut을 보내기 전에 새 초점 위젯을 정한다. 그래서 RV-02의 목적지 판정이 focusOut 처리 안에서 가능하다.

### 13.3 가족과 분모(단위 2)

**KB(50행, 행마다 새 Library·새 창):**
- 초기 상태는 설정 파일 v1(CPU_ONLY), RESTORED, 알림 비움이다. KB-48~50만 `b"{"`(INVALID)에서 시작한다.
- "저장"은 호출 기록 store의 `save` 호출 수다(R3-05 2).
- **r2 RV-03:** 키·휠로 훑는 모든 행은 훑기 입력 직후 `(save, 상태) == (0, BROWSING)`를 단언한다(helper `kb_browse`). 대상은 KB-01~38·40~42·48~50이다.
- KB-01~36 = 입력 {↓→GPU_ONLY, End→AUTO, 휠→GPU_ONLY, 타입어헤드 "A"→AUTO}(바깥) × 끝 {없음, Enter, 목록, Tab, Backtab, 마우스, 단축키, Escape, 닫기}(안쪽)

| 끝 | 손 기대 |
|---|---|
| 없음 | save 0, BROWSING, current = 착지 값, 알림 [], 문구 = BROWSING user 문장, 파일 v1(CPU) |
| Enter, 목록, Tab, Backtab, 마우스, 단축키 | save 1, SAVED, 파일 v1(착지 값), 알림 [(SAVED 문장, polite)] |
| 닫기 | 창이 닫힌 뒤 save 1, 파일 v1(착지 값) |
| Escape | save 0, current CPU, RESTORED, 알림 [], 파일 v1(CPU) |

| 이름 행 | 진행 | 기대 |
|---|---|---|
| KB-37 | ↓ ↓ → Enter | save 1, 파일 v1(FALLBACK), SAVED |
| KB-38 | ↓ → ↑ → Tab | save 1(멱등), 파일 v1(CPU), (ino, mtime_ns) 불변, SAVED POLITE 1 |
| KB-39 | Enter만 | save 1(멱등), SAVED |
| KB-40 | ↓ → busy → `close()` | 닫기 거부, save 0, BROWSING. busy 해제 → `close()` → save 1, 파일 v1(GPU) |
| KB-41 | ↓ → Alt+↓ → `hidePopup()` | save 0, BROWSING |
| KB-42 | ↓ → 다른 창 활성화 | save 0, BROWSING |
| KB-43~46 | 훑기 없이 {Backtab, 마우스, 단축키, 닫기} | save 0, 파일 v1(CPU). 닫기 외 RESTORED |
| KB-47 | `setCurrentText("GPU_ONLY")`(program browse) | 문구 "현재 실행: GPU_ONLY · 선택 중 · 저장 안 됨, Enter를 누르면 저장합니다" + NOTE. 이어 `close()` → save 0 |
| KB-48(r2) | INVALID → ↓ → 재설정 버튼 마우스 클릭(답 예) | 질문 1(그때 초점 버튼), SAVED, current GPU, 파일 v1(GPU), `save` 0(재설정은 `reset_invalid`), 알림 [(SAVED 문장(GPU), polite)] |
| KB-49(r2) | INVALID → ↓ → Tab → Space(답 아니요) | Tab 뒤 초점 버튼, save 0, BROWSING, 버튼 활성. Space 뒤 질문 1, 파일 `b"{"` 불변, BROWSING, store 호출 ["load"] |
| KB-50(r2) | INVALID → ↓ → `local_model` 마우스 클릭 | 암묵 commit save 1, REFUSED/RESET_REQUIRED → INVALID, 파일 `b"{"` 불변, 알림 우선순위 ["assertive"], 질문 0 |

**RG(8행):** §13.2 r1 RG를 단언으로 둔다.

**RW(9행):**
- 조합(RW-01~08): 재조회 결과 {RESTORED, 3회 실패} × 창 {열림, 닫기 직전} × 선택 {없음, 훑기}
- **r2 RV-04:** 훑기 입력은 **End(→ AUTO)**다. 파일의 GPU_ONLY와 다른 값이라, 덮어쓰기가 있었다면 bytes가 달라진다.
  - r1의 ↓(GPU)는 store의 멱등 저장(`device_policy.py` :432-434) 때문에 같은 값 덮어쓰기를 bytes로도 identity로도 볼 수 없었다.
- 장치: controller 시계는 `partial(PolicyController, monotonic=fake)`로 주입한다(t0 = 100.0). 시작 load는 UNAVAILABLE/LOCK_TIMEOUT이다. 시험은 fake 시계를 옮긴 뒤 `timeout.emit()`으로 발화한다.
- 공통 기대: 시작 뒤 타이머 활성, 간격 5000 ms

| 경우 | 기대 |
|---|---|
| RESTORED × 열림 × 없음 | 발화 → current GPU, RESTORED, 알림 [(RESTORED 문장, polite)], 타이머 비활성, AI 호출 0 |
| RESTORED × 열림 × 훑기 | BROWSING 유지, current AUTO 유지, 알림 0, file_policy GPU, 타이머 비활성 |
| 3회 실패 × 열림 × {없음, 훑기} | 간격 5000 → 15000 → 45000 → 비활성. UNAVAILABLE 또는 BROWSING 유지 |
| 둘 × 닫기 직전 × 없음 | `close()` → 타이머 비활성, store load 1, save 0, 파일 v1(GPU)·identity 불변 |
| 둘 × 닫기 직전 × 훑기 | 타이머 비활성, load 1. 암묵 commit save 1이다. 관측 없음이라 save(None)이고, 파일 v1(GPU)이 있으면 CONFLICT/UNOBSERVED다. 파일 v1(GPU)·identity 불변 |

**RW-09(r2, RV-01 이른 만료):**
- fake 시계를 예약(105.0) 직전으로 옮기고 `timer.stop()` → `timeout.emit()`으로 single-shot 만료를 모사한다.
- 시각은 이진수로 정확한 값을 쓴다. 판정의 "−0.001 s"는 `105 − 0.001`의 부동소수 오차로 `1.0000000000047748` ms가 되고, 올림하면 2가 된다.

| 단계 | fake 시계 | 기대 |
|---|---|---|
| 1 | 100.0 | UNAVAILABLE, 활성, 5000 |
| 2 | 105 − 2⁻¹⁰ | load 1, 활성, 간격 1, `next_retry_at()` 105.0, 문구 불변, 알림 [] |
| 3 | 105 − 2⁻¹² | load 1, 활성, 간격 1(반올림이면 0) |
| 4 | 105.0 | load 2, RESTORED, current GPU, 비활성, 알림 [(RESTORED 문장, polite)], save 0 |

**분모:**

| 가족 | r1 | r2 |
|---|---:|---:|
| KB | 47 | 50 |
| RG | 8 | 8 |
| RW | 8 | 9 |
| 단위 2 합 | 63 | **67** |

- G16 합계는 636 + 132(단위 1 r3, §11.14) + 67 = **835**다.
- **분모 밖 보강 행:**
  - X-B2: 재조회 제출 뒤 `close()`. 늦은 응답은 무시되고, 재조회 work의 store I/O는 0이다.
  - 가족 census 1행(`test_declared_g16b_ui_denominators_are_complete_and_unique`): KB 50, RW 9
- UI 시험 파일은 BASE 263행에서 후보 332행이 된다(+69).

### 13.4 다시 기대를 쓰는 기존 행(새 분모 아님)

- **U 45행(Arrow 18 ∪ poll new 36):**
  - 실제 ↓ → 저장 0, BROWSING, 알림 0. 이어 Enter → 저장 1.
  - 끝 알림(R3-05 3): SAVED는 POLITE 1, 거부·실패는 ASSERTIVE 1.
  - 행마다 `audit_window(window)`(SEnv.audit에서 옮긴 module 함수, 기대 불변)
- **X-01:** ↓ 뒤 Enter로 저장한다.

### 13.5 변이와 결과(r2, UI 파일 332행)

판정 기준은 사본에서 하나씩 적용해 failed > 0, error 0, 지정 행 포함이다. CONTROL은 332 passed다.

| ID | 주입 | 지정 검출 행 | r2 결과(실패 행 수) |
|---|---|---|---|
| PM-14 | 닫힌 키·휠 훑기를 확정으로(BASE 동작) | KB-01~36 | KILLED 94 |
| PM-15 | FocusOut 확정 누락 | KB Tab·Backtab·마우스·단축키 16, KB-50 | KILLED 18: 16행 + KB-38·50 |
| PM-16 | 닫기 확정 누락 | KB 닫기 4, KB-40, RW-04·08 | KILLED 7: 지정 7행 |
| PM-17 | 훑기에도 알림 | KB 없음 4 | KILLED 89 |
| PM-18 | 휠을 훑기에서 뺌 | KB 휠 9 | KILLED 9: KB-19~27 |
| PM-19 | 닫기 때 타이머 정지 누락 | RW-03·07 | KILLED 3: RW-03·07, X-B2 |
| PM-26 | Popup에서 확정 | KB-41, KB 목록 4 | KILLED 5: 지정 5행 |
| PM-30 | Escape가 저장 | KB Escape 4 | KILLED 4: 지정 4행 |
| PM-31 | 닫힌 Enter를 `activated`에 기댐 | KB Enter 4, KB-39 | KILLED 52 |
| PM-39 | FocusOut·닫기가 명시 commit | KB-43~46 | KILLED 25: KB-43~49, RW-03·07 포함 |
| PM-43 | 표지 없는 changed를 user browse로 | KB-47 | KILLED 1: KB-47 |
| PM-44(r2) | False 뒤 재무장 없음(r1 동작) | RW-09 | KILLED 1: RW-09 |
| PM-45(r2) | 간격 반올림(r1 식) | RW-09 | KILLED 1: RW-09 |
| PM-46(r2) | 재설정 버튼 목적지 건너뜀 없음(r1 동작) | KB-48·49 | KILLED 2: KB-48·49 |
| PM-47(r2) | 목적지 판정 없이 "버튼 활성이면" 건너뜀 | KB-50 | KILLED 1: KB-50 |
| PM-48(r2, 동등) | 활성 판정 없이 "목적지가 버튼이면" 건너뜀 | 없음 | 기대대로 생존(332 passed). 비활성 버튼은 초점을 받지 않는다(F-5) |

- 기존 G16 변이 M01~M19·GM1~GM10은 root가 정확 tree QA 때 정한다(r71).
- **SV-04(민감도, 필수 변이 아님):** store의 UNOBSERVED 거부를 끈 `device_policy.py` 사본에서 RW-04·08만 돌렸다. r1 시험(↓ = 파일과 같은 GPU)은 2 passed로 덮어쓰기를 보지 못했다. r2 시험(End = AUTO)은 2 failed다. 파일이 v1(FALLBACK)으로 덮어써진 것을 bytes 단언이 잡았다(`runs/sv04-r1`, `runs/sv04-r2`).

### 13.6 BASE FAIL 실측(BASE `main.py` + r2 시험)

- **101 FAIL / 231 PASS(수집 332), 봉인 추록의 손 예상과 같다:**
  - U 45
  - KB 45: 01~42, 48~50
  - RW 9
  - X-01
  - X-B2
- KB의 훑기 44행은 모두 훑기 직후 단언에서 실패한다(`(1, 'SAVING') == (0, 'BROWSING')`). BASE는 닫힌 ↓에서 바로 저장하기 때문이다. KB-39는 Enter만으로는 저장되지 않아 실패한다.
- KB-43~47과 RG 8은 PASS다.
- r1에서는 KB 확정 끝 행이 BASE에서도 PASS했다("저장 1, SAVED"와 우연히 같아졌다). RV-03의 훑기 직후 단언으로 이 행들도 BASE를 판별한다.

### 13.7 구현 결과(r2 작성자, 이 PC, BASE + 후보 코드 2파일)

| 게이트 | 결과 |
|---|---|
| BASE FAIL | 101 / 231(§13.6) |
| UI 파일 후보 | 332 passed |
| G16 3파일 LF ×3 / CRLF | 855 / 855 / 855 / 855 passed |
| 변이 | CONTROL 332 passed, 필수 15/15 KILLED, error 0, PM-48 동등 생존(§13.5) |
| SV-04 | r1 시험 2 passed(검출 못 함) / r2 시험 2 failed(검출) |
| 통합 회귀(`test_resource_policy.py`, `test_deletion_history_authority.py`) | 692 passed |
| 정적 | ruff check 0, format 260 파일 통과, mypy 101 파일 0 issue |
| `tests/ui` 전체 LF / CRLF | 실행하지 않음. HEAVY 요청(UI-S3-AB r3와 묶음, root 승인 뒤) |

- r1 결과(`ad4a7b1` 위)는 `build/g-p16b-2/report.md`에 이력으로 남긴다. G16 851 ×4, 변이 11/11, `tests/ui` 전체 4,261 ×2, 통합 692였다.

### 13.8 닫기 지연 실측(r2 RV-05, probe)

- **장치:** 실제 창과 실제 store, 이 PC의 TEMP(C:)다. 파일 v1(CPU), RESTORED에서 시작한다.
  - GUI 스레드에서 이어서 `browse(v, source="user")` + `commit()`을 1+n번 부른다. v는 GPU → AUTO → CPU로 돌아 모든 저장이 실제로 쓴다.
  - 곧바로 `close()`를 부르고 `_closing`이 참이 될 때까지를 `perf_counter`로 쟀다. 기준선(n = −1)은 저장이 없다.
  - 각 5회다(`build/g-p16b-2/r2/probes/rv05.jsonl`).

| 대기 n(저장 1+n) | 실행된 save | 중앙값 | 최대 |
|---:|---:|---:|---:|
| 기준선(저장 없음) | 0 | 9.8 ms | 10.6 ms |
| 0 | 1 | 14.0 ms | 17.8 ms |
| 1 | 2 | 19.9 ms | 22.0 ms |
| 4 | 5 | 39.7 ms | 42.1 ms |
| 16 | 17 | 105.4 ms | 129.9 ms |
| 64 | 65 | 320.3 ms | 363.3 ms |

- **결과:**
  - 모든 경우 실행된 save 수는 1+n이고, 끝 파일은 마지막으로 확정한 값이다.
  - 닫기 지연은 저장 1개당 약 4.8 ms씩 선형으로 는다((320.3 − 9.8) / 65).
- **해석과 한계:**
  - 저장은 확정할 때마다 하나씩 쌓이고 합치지 않는다(C-W3). 그래서 실제 n은 앞 저장이 끝나기 전에 사용자가 다시 확정한 횟수다.
  - 측정은 이 PC의 SSD와 offscreen에서만 했다. 느린 디스크, 백신 검사, 다른 드라이브의 설정 경로에서는 더 길 수 있고, 이 표는 그 보장이 아니다.

### 13.9 봉인본·판정과 다른 점

- **PM-18 검출 행:** r1에서는 4행(KB-19·20·21·26)이었다. r2는 RV-03의 훑기 직후 단언으로 봉인본 예상대로 휠 9행이 됐다.
- **절 번호:** 봉인본 §7의 "g16 문서 §12"는 §13이다(DEF-G16-GUIDE가 §12를 먼저 씀).
- **RW-09 시각(r2):** 판정의 "예약 −0.001 s" 대신 이진수로 정확한 −2⁻¹⁰ s와 −2⁻¹² s를 쓴다(§13.3).
- **KB-50(r2, 작성자 추가):** 판정 r7의 KB 두 행(48·49) 밖이다. 목적지 판정을 뺀 변이 PM-47을 죽이려고 더했다.
- **SV-04(r2):** 판정 r7 RV-04에 대한 민감도 확인이다. 필수 변이가 아니다.

### 13.10 남는 것

- 비작성자 재확인(root 하위 에이전트)
- `tests/ui` 전체 LF·CRLF HEAVY(UI-S3-AB r3와 묶음, root 승인 뒤, `build/g-p16b-2/r2/heavy-request.md`)
- root 정확 tree gate(원격 CI)
- **관찰(이 단위 밖):**
  - BROWSING user 문장의 "다른 곳으로 이동하면 저장합니다"에서 재설정 버튼 이동만 예외다(RV-02 (a)).
  - 탭 전환·앱의 `setFocus()`(OtherFocusReason)는 확정하지 않는다. 판정 r7은 이를 나중 계약 노트로 남겼다.
- Windows 실장비의 실제 키보드·마우스·스크린 리더 확인은 하지 않았다(offscreen만).
