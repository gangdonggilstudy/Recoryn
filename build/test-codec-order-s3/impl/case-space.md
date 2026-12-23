# TEST-CODEC-ORDER-S3 경우의 수 — 관리 codec 무I/O와 이름 길이 경계

상태: **코드 작성 전에 쓴 계획**이다. 실행 집합 E는 0이다. 작성 rcy-claude-pb(w5:pB, root 배정 r26). 자기 최종 승인은 하지 않는다. 형식은 [시험 경우의 수 설계](../../../docs/testing/case-space.md)를 따른다.

- **판정:** `build/test-codec-order-s3/decision-r1.json`(`fe456cfb…`)의 제품안 a2
- **진단:** `build/test-codec-order-s3/report.md`(`2bb62794…`) §5 스케치(분모 551)
- **BASE:** G1U 공개 후보 commit `b1ad8f3facc060e37ecac454305e6602db9f2235`. `src/recoryn/schema.py` LF `da01c7a7…`(G1U 최종)가 prior다

## 1. 요구사항과 위험

- **R1 무I/O 계약.** 관리 codec 경로(`decode_management`·`encode_management`와 그 안의 `_mb_name`)는 실행 중에 I/O·import·codec 검색을 하지 않는다. 근거는 `docs/testing/g09-migration-backup-cases.md:1477`의 "관리 codec의 무I/O는 별도 경계"다.
  - 현재 위험: `schema.py:933`의 `value.encode("utf-16-le")`가 첫 호출에서 `encodings.search_function` → `__import__`를 부른다. PySide6(shiboken6)나 다른 `__import__` 대체 hook이 있으면 그 hook이 `os.stat`·원문 읽기를 한다(진단 §1).
- **R2 길이 의미 보존.** 이름의 UTF-16LE 바이트 수가 510 이하일 때만 수락한다. 이 의미가 codec 없이 같아야 한다.
- **R3 순서 독립.** 진단의 36 node가 GS11 뒤에서도 PASS여야 한다. 원 실패: `tests/unit/test_schema_catalog.py:520`.

## 2. 인자와 동치류

| 인자 | 동치류 | 수 |
| --- | --- | ---: |
| E 환경(`builtins.__import__`) | `none`(교체 없음) / `shiboken`(실제 `import PySide6.QtCore`, 교체됐음을 단언) / `synthetic`(시험이 설치한 합성 hook: 호출마다 `os.stat`을 부른 뒤 원래 `__import__`에 위임) | 3 |
| W codec 상태(측정 전, guard 밖에서 만듦) | `cold`(`encodings.utf_16_le` 미적재를 단언) / `module`(`import encodings.utf_16_le`만) / `warm`(`codecs.lookup("utf-16-le")`) | 3 |
| C 관리 입력(wire fixture `tests/fixtures/g09_management_wire_literals_v1.json`) | `caw` 26행(raw_hex) + `can` 14행 × {양성 `positive_raw`, 기록 `raw_utf8`} 28 + `hand6` 6 kind | 60 |
| L 이름 길이 경계(`_mb_name`) | 아래 §3.2의 8행 | 8 |
| O 시험 순서(기존 node, 새 node 아님) | GS11→CAW-01 / CAW-01→GS11 / GS11→진단 36 node | 3 |

- **경로 P:** 진단의 5 경로(bindings 정상·malformed, encode_management, plan physical name, CAN-18)는 C 60행 안에 들어 있다. 별도 축으로 곱하지 않는다.
- **직적 전수는 E×W×C만 한다.** L과 O는 환경과 독립인 의미·순서 행이다.

## 3. 분모와 유일 ID

| 가족 | 산식 | 층 | Ω=F / E |
| --- | --- | --- | --- |
| N 무I/O | E 3 × W 3 × C 60 | 새 fresh subprocess 9개(E·W마다 1개, 60 case를 한 프로세스 안에서 차례로 측정) | **540 / 0** |
| L 길이 경계 | 8 | in-process unit | **8 / 0** |
| O 순서 | 3 | 기존 node의 정확 선택 실행(게이트) | **3 / 0** |
| 합계 | | | **551 / 0** |

- **ID**
  - N: `CODEC-N-<E>-<W>-<C id>`. C id는 `caw:<id>`, `can+:<id>`, `can-:<id>`, `hand6:<kind>`이다. pytest node는 `test_management_codec_no_io[<E>-<W>]` 9개이고, 각 node가 60 case ID를 단언한다.
  - L: `CODEC-L-01`~`08`
  - O: `CODEC-O-01`~`03`
- **진단 스케치와의 차이:** O-03을 r06형(U2 5 module 뒤 36 node, 710 node)이 아니라 GS11→36 node(r14형, 37 node)로 둔다. root 배정 r26이 "GS11→36 순서에서 PASS"를 요구했기 때문이다. r06형은 HEAVY 요청으로 넘기고 분모에 넣지 않는다.

### 3.1 N의 측정과 기대(손 oracle)

**측정 구간:** 각 case는 시험 guard 안에서 `decode_management(raw, kind=...)`을 부르고, 수락되면 이어서 `encode_management(document)`를 부른다. 구간 안의 계수는 네 가지다.
- `search`: `encodings/__init__.py`의 `search_function` 호출 수(`sys.setprofile`)
- `imports`: 측정 직전에 맨 바깥에 감싼 계수 wrapper가 본 `builtins.__import__` 호출 수
- `audit`: audit 사건 `import`·`open` 수
- `guard`: guard 대상 함수(아래) 호출 시도 수. guard는 시도를 기록하고 `AssertionError("MANAGEMENT_IO_ATTEMPT:<name>")`을 낸다

**guard 대상:** `tests/unit/test_schema_catalog.py`의 `_management_no_io`(`:294-349`) 목록을 이 시험 모듈 안에 복제한다. 저장소 관례상 시험 instrumentation은 모듈마다 복제한다(`:286`). 목록은 `builtins.open`, `io.open`, `sqlite3.connect`, socket 4종, `subprocess.Popen`, `threading.Thread.start`, ctypes 적재 함수들, `os`의 `open`·`fdopen`·`read`·`write`·`stat`·`lstat`·`listdir`·`scandir`·`mkdir`·`remove`·`unlink`·`rename`·`replace`·`system`이다.

**기대(모든 540행)**
- 계수: `search = imports = audit = guard = 0`
- 결과 종류: 손 표를 따른다(제품을 import해 기대를 만들지 않음).
  - `caw`: fixture `expected`가 `MALFORMED`면 `SchemaWireError` kind `MALFORMED`, `ROUNDTRIP_HAND_B1_FROZEN_IO0`면 decode·encode가 반환한다.
  - `can-`(`raw_utf8`): fixture `expected`(`MALFORMED` 10, `ROUNDTRIP` 4)를 따른다.
  - `hand6`: 반환한다.
  - `can+`(`positive_raw`): 시험에서 쓰인 적이 없는 필드라 기대가 명시돼 있지 않다. 그래서 `SchemaWireError` 밖의 예외 0만 요구하고, 반환·거부 수는 보조로 기록한다.
- 그 밖의 예외(guard의 AssertionError 포함)는 0이다. PASS를 xfail·skip으로 바꾸는 것은 금지다(`docs/testing/cases-u2.md:53`).
- **환경 전제 단언(공허한 통과 방지)**
  - `shiboken`: 측정 전 `builtins.__import__`가 교체돼 있다.
  - `synthetic`: 측정 전 합성 hook이 설치돼 있고, 측정 밖 확인 import 1회에서 hook의 `os.stat` 호출이 1 이상이다.
  - `cold`: `encodings.utf_16_le`가 `sys.modules`에 없다.
  - `warm`: lookup이 성공한다.

### 3.2 L 길이 경계(손 계산, UTF-16LE 바이트 = 2 × (길이 + 보조평면 문자 수), 510 이하 수락)

| ID | 입력 | 손 계산 | 기대 |
| --- | --- | --- | --- |
| CODEC-L-01 | `"a"*255` | 2×255 = 510 | 수락(같은 문자열 반환) |
| CODEC-L-02 | `"a"*256` | 2×256 = 512 | `SchemaWireError` MALFORMED |
| CODEC-L-03 | `"\U0001F600"*127 + "a"` | 2×(128+127) = 510 | 수락 |
| CODEC-L-04 | `"\U0001F600"*128` | 2×(128+128) = 512 | MALFORMED |
| CODEC-L-05 | `"\U0001F600"*127 + "aa"` | 2×(129+127) = 512 | MALFORMED |
| CODEC-L-06 | `"가"*255` | 2×255 = 510 | 수락 |
| CODEC-L-07 | `"a\ud800b"`(lone surrogate) | `_mb_text`가 길이 전에 거부 | MALFORMED |
| CODEC-L-08 | `""` | `not value` | MALFORMED |

- 각 행은 guard 안에서 실행하고, 계수 4종이 0이어야 한다.
- 수락 행은 반환값이 입력과 같은 객체·문자열이어야 한다.

### 3.3 O 순서(기존 node, 정확 선택 실행)

| ID | 선택 | 기대 |
| --- | --- | --- |
| CODEC-O-01 | `GS11-X-UI-initial` → `G09a-X-CAW-01`(진단 r07의 순서) | 2 PASS |
| CODEC-O-02 | 역순(r09) | 2 PASS |
| CODEC-O-03 | `GS11-X-UI-initial` → 진단 36 node(`u2obs17-nodes.txt` `d356956d…`, r14의 순서) | 37 PASS |

## 4. 제외와 사유

- **E × L:** 길이 판정은 codec 제거 뒤 순수 산술이라 환경과 독립이다. L 행에도 계수 0을 단언한다.
- **다른 codec 철자(`utf-8`, `utf8`):** C fast path라 lookup이 0이다(진단 §3).
- **`idna`(security/_core.py:116):** 관리 wire guard에 도달하지 않는다. 관찰로 둔다.
- **frozen(PyInstaller) 앱:** 실측하지 않는다(진단 §7).
- **r06형 순서:** HEAVY다(§3).
- **전 Unicode scalar 동치:** 시험 행이 아니라 작성자 검증 스크립트로 확인한다. 진단 p3과 별도로 새로 쓴 표준 라이브러리 스크립트이며, 1,112,064 scalar의 단문자와 경계 조합에서 `len(encode)`와 새 식을 비교한다. 결과는 보고에 적는다.

## 5. 기존 시험 대응

- 기존 무I/O guard 시험(`test_schema_catalog.py`·`test_management_wire_api.py`·property의 `_management_no_io` 계열)은 같은 process 안에서 돌기 때문에 수집 순서에 의존한다. 진단 r14처럼 GS11 뒤면 실패하고, release 시험이 먼저 수집되면 통과했다. N은 그 의존을 없애는 fresh subprocess 행이다.
- **native-memory 재결속:** `schema.py` LF sha가 바뀌므로 다음을 고친다.
  - fixture의 rebinding 3값과 source_binding 1값
  - `test_schema_catalog.py`의 `_native_memory_fixture` 기대
  - 복원 사슬에 G1U 단계 1개 추가(G1U fixture `0d16599b…`를 bytes까지 복원)
  - 좌표 값은 바뀌지 않는다(933행 1줄 제자리 교체, 3390행 이전 줄 수 보존).

## 6. 변이(필수 2, 실행은 HEAVY 요청)

| ID | 결함 | 기대 검출 |
| --- | --- | --- |
| MX-1 | 933행을 원래 `len(value.encode("utf-16-le")) > 510`으로 되돌림 | N에서 `W ∈ {cold, module}` × E 3 = 6 node FAIL. 최소 요구는 `shiboken`·`synthetic` × `cold`·`module` 4 node다. `none`은 search·import·audit 계수로 FAIL할 것으로 본다(진단 p5: 예열 없이 search 1, import 1, audit 2) |
| MX-2 | `ord(c) > 0xFFFF` 항 제거 | L-04, L-05 FAIL. 진단 스케치는 "astral 경계 3행"이라 했지만, 손 계산으로 L-03(510)은 항이 없어도 2×128 = 256으로 수락이라 FAIL하지 않는다 |

## 7. 시간 예산과 실행

- N 9 subprocess: PySide6 적재가 있어 node당 수 초다. 모듈 60초 이하를 목표로 하고 실제 시간을 잰다.
- L과 O는 1초 단위다.
- 동시 시험 프로세스는 2개 이하다. 세 모듈 B·변이 묶음·r06형은 HEAVY 요청이다.
