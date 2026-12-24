# TEST-QT-LIFETIME-01 경우의 수(시험 하네스의 Qt 객체 수명)

이 문서는 TEST-QT-LIFETIME-01 작성자 rcy-claude-p9의 경우의 수 기록 8개를 봉인·고정 순서대로 바이트 그대로 잇는다(원문 모두 LF). 공개 생성기가 더한 것은 이 머리말과 각 원문 앞의 `## … 원문` 제목뿐이다. 검토자는 이 이은 문서가 아니라 아래 원본 파일을 보았다. r1 검토(root 하위 검토자)는 봉인·P-1·A-1·P-2·A-2의 sha를, r2 재확인(rcy-claude-pb)은 A-3의 sha를, r3 재확인(rcy-claude-pb)은 A-4의 sha를 적었다. P-3은 root 판정 r3가 sha로 입력에 적었다. 원문 안의 상대 경로(`runs/…`, `tools/…`, `heavy/…`, `../review-pb-r2/…` 등)는 원본이 있던 `build/test-qt-lifetime-01/`(A-3은 `r2/`, A-4는 `r3/`)의 작업 기록을 가리키며, 그 기록은 저장소에 없다. 원문의 "56"(Qt 모듈 수)은 잘못 센 수였다. HEAVY 보고 추록이 `c8b9833`에서 봉인의 정규식이 잡는 시험 모듈을 57개로 정정했고(오탐 `test_management_codec_no_io.py` 포함), A-3이 판별을 AST로 바꾼 뒤로는 그 오탐이 빠지고 guard가 더해져 57개다. 시험 docstring과 주석의 'addendum A-3.5'와 'A-4.2'는 아래 A-3·A-4 원문의 절을 가리킨다. 검토 원문과 판정 요약은 `docs/reviews/test-qt-lifetime-01-review.md`에 있다.

- 봉인(case-space.md): `build/test-qt-lifetime-01/case-space.md` SHA256 `ca9e2346d5955e212f32364e61c5106a10c973293ab177726b7cb019c7c288c9`. 봉인 기록 `seal.txt`: 2026-12-24T08:34:45Z, 후보 파일 전.
- 실행 뒤 관측 P-1(case-space-post-1.md): `build/test-qt-lifetime-01/case-space-post-1.md` SHA256 `8dc8976cfc10383c6fad9dfcc2ec93a1ef1ad8a3d82db67956004d78cfe5bcb6`. 봉인 기록 없음. 제목에 '봉인 `ca9e2346…` 뒤, 추록 A-1 전'이라 적혀 있고, A-1이 이 파일을 근거로 든다.
- 추록 A-1(case-space-addendum-a1.md): `build/test-qt-lifetime-01/case-space-addendum-a1.md` SHA256 `d74a458750fc42563cda192d4cfc942180d9c576472d78d3d467d32c739cc3b7`. 고정 기록 `addendum-a1.txt`: 2026-12-24T08:43:17Z, T-3 변경 전.
- 실행 뒤 관측 P-2(case-space-post-2.md): `build/test-qt-lifetime-01/case-space-post-2.md` SHA256 `02f2cad5504435688ba0d76c7bfe8e4191923eff4f175f06ebd7744669f3cb5e`. 봉인 기록 없음. 제목에 '추록 A-1 `d74a4587…` 뒤, 추록 A-2 전'이라 적혀 있고, A-2가 이 파일을 근거로 든다.
- 추록 A-2(case-space-addendum-a2.md): `build/test-qt-lifetime-01/case-space-addendum-a2.md` SHA256 `d021c5d9995877894fd86f5754f68bd947635ff44eb5c55cfbaa726bfa8260c6`. 고정 기록 `addendum-a2.txt`: 2026-12-24T08:56:01Z, 판정식만 고침, e2 실행 전.
- 추록 A-3(r2/case-space-addendum-a3.md): `build/test-qt-lifetime-01/r2/case-space-addendum-a3.md` SHA256 `e27e00104cfd26dc92ab63683d84516fe754602af87993df3c483c4de966125e`. 고정 기록 `r2/addendum-a3.txt`: 2026-12-24T09:57:51Z, r2 후보 파일 전.
- 실행 뒤 관측 P-3(case-space-post-3.md): `build/test-qt-lifetime-01/case-space-post-3.md` SHA256 `26e801cf29505af303c1b166f555c93a2bf25cc4f4850c689e1c12f56f7d4597`. 봉인 기록 없음. HEAVY H-2가 끝난 2026-12-24T09:58:28Z(`heavy/heavy-log.txt`) 뒤의 관측이고 r2 실행 `p3-privacy`의 기록을 담는다. r2 보고(판정 r2 입력, 2026-12-24T11:36:26Z)가 이 파일을 가리키고, 판정 r3(2026-12-24T11:58:11Z)가 이 sha를 입력으로 적었다.
- 추록 A-4(r3/case-space-addendum-a4.md): `build/test-qt-lifetime-01/r3/case-space-addendum-a4.md` SHA256 `d43f48429ee090939da04b2535a452f2070efa7c8bb9911f8a08fb07aedf1675`. 고정 기록 `r3/addendum-a4.txt`: 2026-12-24T11:38:05Z, r3 후보 파일 전.

## 봉인(case-space.md) 원문

# TEST-QT-LIFETIME-01 경우의 수 봉인(시험만, 코드보다 먼저)

- **근거:**
  - root 판정 `build/def-privacy-gc-abort/decision-r1.json` `70afa6b1…`: S3 시험 하네스 Qt 객체 수명, 제품 결함 없음, 공개 비차단
  - 분석 `build/def-privacy-gc-abort/report.md` `e5ae5d12…`
  - 배정 root r214 2번
- **작성:** rcy-claude-p9. 비작성자 검토는 root가 정한다. 자기 최종 승인이 아니다.
- **기준 tree:** G-P08b 공개 후보 `c8b98332254e0b5d7cb6de39cbb293246cc25a78`(CI abort가 난 chain top)
  - `tests/ui`와 이 단위가 바꿀 두 시험 파일은 main `7795855`와 bytes가 같다(`git diff --stat 7795855 c8b9833 -- tests/ui`가 비어 있다). 분석 tree(`7795855` 사본)와 같은 시험이다.
- **제품 bytes는 0이다.** Announcer 부모 지정(S4)은 판정대로 이 단위에 없다.

## 1. 결함 모델(분석 + 봉인 전 probe)

| ID | 남는 것 | 근거 | 결과 |
| --- | --- | --- | --- |
| L1 | Python 순환이 쥔 Qt 위젯 트리(예: gsp03a `env → dialog → during(lambda) → env`) | 분석 §0·§1. 분석 계측 `c1-int-ui-v2.diag`의 GC 해제 4,680건은 모두 만든 시험이 아닌 **뒤 시험** 도중에 일어났다(made ≠ now) | 뒤의 할당이 부른 순환 GC가 임의 시점·임의 thread(Qt pool·privacy worker)에서 C++ 트리를 파괴하면 native abort가 난다 |
| L2 | `deleteLater()`가 보낸 지연 삭제 | probe `k0-devpol`: device-policy 모듈 끝에 닫혔지만 C++가 살아 있는 MainWindow가 73개다. 다음 모듈(desktop)의 QT-S3 행이 부른 `sendPostedEvents(DeferredDelete)` 안에서 한꺼번에 파괴됐다(끝에는 3개만 남음) | 최상위 `processEvents()`는 지연 삭제를 배달하지 않는다. 그래서 앞 모듈의 창이 다른 시험 도중에 파괴된다 |
| L3 | 닫힌 MainWindow(지연 삭제 없음) | probe `p2-desktop` 보유자 사슬: 창 ← closure cell ← `_start_inventory`·`_start_pending`의 lambda ← **C++가 쥠**(신호 연결) | 창이 process 끝까지 산다(분석: 끝에 333개). PrivacyPanel의 타이머(1000 ms, 50 ms)가 뒤 시험 동안 계속 돈다(`k1-devpol`: 모듈 끝에 활성 타이머 123개, 모두 닫힌 창의 PrivacyPanel 아래). heap도 커진다 |
| L4 | 설치된 채 남은 전원 필터 | `k0-devpol`: QT-S3-07·08. 종료가 실패한 채 창이 파괴돼 `closed()`가 돌지 않는다(행 기대 제거 0) | 앱 수준 native filter가 process 끝까지 남고, 그 callback은 파괴된 창을 가리킨다 |

- `GSP01B-QG-destroyed`는 분석 진단에서 "unclosed"로 보였다. 그러나 `Rigs.shutdown_resources`가 필터를 이미 제거한다(판독). 진단은 `_closing`만 봤다. L4가 아니다.

## 2. 봉인 전 측정(이 PC, Python 3.13.1, L34)

- **수집 뒤 heap**(`c0-all`, `--collect-only tests`):
  - 32,790 항목, 추적 객체 669,631개
  - 전체 `gc.collect()` 198 ms, `gc.freeze()` 뒤에는 0.0 ms
  - `tests/ui`만 수집하면 137,047개, 54 ms
- **방식 비교 `x1`:**
  - 대상: 3모듈(`test_basis_a11y_ui` 1,254, `test_device_policy_ui` 332, `test_gsp01a_consent_status_ui` 277 = 1,863행)을 **전체 수집 heap 위에서**(`tests -k …`, CI와 같은 heap) 돌렸다.
  - 도구: `probe/proto_run.py`

  | 방식 | pytest 시간 | 배수 | hook 합 |
  | --- | --- | --- | --- |
  | off(BASE) | 166.8 s | 1.00 | 0 |
  | h0(분석안: Qt 시험마다 지연 삭제 배달 + 전체 수거) | 772.5 s | **4.63** | 600.9 s |
  | hm(아래 설계: Qt 모듈 시작에 freeze, 시험마다 배달 + 수거) | 189.8 s | **1.14** | 14.9 s |

  - 분석의 2.0배(UI 앞 묶음, UI만 수집)는 heap이 작아서였다. CI는 전체를 수집하므로 h0는 4배를 넘는다.
- **보유자(`p2-desktop`):** 닫힌 창의 Python 참조는 C++가 쥔 lambda에서 끝난다. 이 순환은 Python GC가 끊을 수 없고, C++ 창을 지워야 풀린다.

## 3. 설계(구현이 따를 것)

### D-1 범위: Qt 모듈의 시험만

- **판별:** 시험 모듈 소스에 `^[ \t]*(from|import)[ \t]+(PySide6|recoryn\.ui)\b`(여러 줄)가 있으면 Qt 모듈이다. 경로마다 한 번 읽어 cache한다.
  - 지금 56개 모듈이 해당한다.
  - 제품에서 PySide6를 import하는 곳은 `src/recoryn/ui`뿐이다(grep). Qt 클래스를 쓰면서 이 import가 없는 시험 모듈은 0개다(grep).
  - 문자열로만 언급하는 release 5개와 `tests/unit/test_gsp03a_export_target.py`(PySide6를 막는 subprocess 시험)는 빠진다.
- **Qt를 import하지 않는다:** hook은 PySide6를 스스로 import하지 않는다(`sys.modules`만 본다). PySide6가 없는 환경에서도 그대로 돈다.
- 그 밖의 시험에는 아무것도 하지 않는다.

### D-2 Qt 시험마다(teardown 뒤, `pytest_runtest_protocol` hookwrapper의 yield 뒤)

1. 지연 삭제를 배달한다: `QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)`(앱이 있을 때)
2. 그 모듈의 마지막 시험이면(`nextitem`이 없거나 다른 경로) 다음을 한다. 이때는 모듈 fixture가 이미 정리됐다.
   - **닫힌 MainWindow 삭제:** `QApplication.topLevelWidgets()` 가운데 `recoryn.ui.main.MainWindow`이고 `_closing is True`인 창에 `deleteLater()`를 부른 뒤 다시 배달한다(L3).
   - **모듈 끝에만 하는 이유:** 모듈 fixture의 창을 모듈 도중에 지우지 않기 위해서다.
3. `gc.collect()`를 이 thread(GUI thread)에서 한다(L1).

### D-3 수거 비용: freeze

- Qt 모듈의 첫 시험 setup **전**에 `gc.collect()`를 하고 `gc.freeze()`를 한다. 그 모듈 이전에 살아 있던 것(수집된 항목, import, 앞 모듈의 남은 것)은 그 모듈의 수거 대상에서 빠진다.
- 모듈 안에서 만든 객체는 얼리지 않는다. 그래서 모듈 fixture가 만든 순환도 모듈 끝의 수거가 거둔다.
- **session 끝(`pytest_sessionfinish`):** 얼린 것이 있으면 `gc.unfreeze()`, 배달, `gc.collect()`를 한 번 한다. 얼린 뒤에 쓰레기가 된 것도 결국 GUI thread에서 거둔다.

### D-4 시험 파일의 정리(알려진 순환과 남는 필터)

- **T-1 `tests/ui/test_gsp03a_transcript_export_ui.py`:**
  - `Env.close()` 첫 줄에서 `self.dialog.during = None`
  - `real` fixture의 `finally`에서 `dialog.during = None`
  - L1의 이름 붙은 순환이다.
  - 패널 내부의 다른 순환(KeyActivation 등)은 D-2가 거둔다. 그래서 T-1은 그것만으로 GC 해제를 0으로 만든다고 주장하지 않는다(행 QTL-K).
- **T-2 `tests/ui/test_desktop_ui.py` QT-S3:**
  - `request.addfinalizer`로, 원래의 `QApplication.removeNativeEventFilter`(monkeypatch 전에 잡은 `real_remove`)를 그 창의 `power_filter`에 부른다(L4).
  - 이미 제거된 필터(01~06)에는 아무 일도 없다(Qt의 제거는 없는 필터에 no-op).
  - 행의 단언과 `removed` 계수는 그대로다. finalizer는 단언 뒤 teardown에서 돌고, 계수 wrapper를 거치지 않는다.
- **타이머:** QT-S3-07·08의 타이머는 창과 함께 파괴된다(행이 `isValid(timer)` 거짓을 단언). 닫힌 창의 PrivacyPanel 타이머는 D-2의 창 삭제로 멈춘다. 그래서 따로 멈출 코드는 없고, census가 0을 확인한다(QTL-C).

### D-5 파일 집합(시험만)

| 파일 | 변경 |
| --- | --- |
| `tests/conftest.py` | 새 파일: D-1~D-3 |
| `tests/ui/test_gsp03a_transcript_export_ui.py` | T-1(두 줄과 주석) |
| `tests/ui/test_desktop_ui.py` | T-2(인자 하나와 finalizer 한 줄, 주석) |

- 대기 중인 UI 단위(GS-P09a-FU, DEF-G13B-LIVESEL, GS-P09b)의 후보 폴더에는 이 세 경로가 없다(find).

## 4. 입력 분할

| 축 | 값 |
| --- | --- |
| A 시험 모듈 | Qt(56) / Qt 아님 |
| B 모듈 안 위치 | 첫 / 가운데 / 마지막 |
| C 남는 것 | L1 순환 / L2 지연 삭제 / L3 닫힌 창 / L4 필터 / 없음 |
| D GC 압력 | 기본(2000, 10, 10) / e2(50, 2, 2) |
| E 줄바꿈 | LF / CRLF |
| F 실행 범위 | 한 모듈 / 가벼운 묶음(≤ 11모듈) / HEAVY(UI 앞 묶음, 56모듈, 전체) |

## 5. 행(기대는 손 literal)

| ID | 입력 | 기대(CAND) | BASE 기록 |
| --- | --- | --- | --- |
| **QTL-E2** | 분석의 e2 조건 그대로: `run_tree2.py`(분석 도구, 읽기만) + `DIAG_GC_THRESHOLD=50,2,2`, gsp03a 모듈 단독, `-W error::ResourceWarning` | 30회 모두 `Fatal Python error` 0, exit 0. 진단의 `OBJ-DEL` 가운데 made ≠ now 0, NON-MAIN 0 | 20회. abort 수와 made ≠ now를 기록한다(분석: 7회 중 1회 abort) |
| **QTL-X** | 가벼운 묶음 L8(아래 §7) + `run_tree2.py`, 기본 GC | `OBJ-DEL` made ≠ now **0**, NON-MAIN **0**, Fatal 0, 전부 통과 | made ≠ now > 0을 기록한다 |
| **QTL-C** | L8 + `probe/census.py`(모든 모듈 끝, conftest 정리 뒤) | 모든 Qt 모듈 끝에서 닫힌 유효 창 0, 열린 유효 창 0, 설치된 필터 `[]`, 활성 QTimer 0, 유효 최상위 위젯 0. 끝(`pytest_unconfigure`)의 freeze 수 0 | `k0`·`k1` 값: device-policy 끝 73 / 123 / 1,312, desktop 끝 필터 2 |
| **QTL-T** | `x1` 3모듈, 전체 수집 heap, plain pytest | CAND / BASE ≤ **1.25** | 같은 날 BASE를 다시 잰다 |
| **QTL-N** | Qt 아닌 모듈만(가벼운 표본 3모듈) + census | 모든 모듈 끝의 freeze 수 0. hook이 아무것도 하지 않는다 | — |
| **QTL-R** | 바뀐 두 시험 모듈 LF·CRLF, `x1`, L8 | 모두 통과 | — |
| **QTL-S** | 바뀐 두 시험 파일의 AST | 모든 `assert` 문이 BASE와 같은 순서·같은 dump. 바뀐 것은 T-1·T-2의 문뿐 | — |
| **QTL-K**(기록) | T-1만의 효과: CAND에서 D-2의 `gc.collect()`를 뺀 변이 MQ-2 + e2 계측 | gsp03a TR·TW 행이 만든 객체의 GC 해제 수를 BASE와 비교해 기록한다(oracle 아님) | 기록 |

## 6. 변이(CAND 위, 정확히 한 번 편집)

| ID | 변경 | 죽여야 할 행 |
| --- | --- | --- |
| MQ-1 | 지연 삭제 배달 둘을 모두 뺀다 | QTL-C(device-policy 끝 닫힌 유효 창 > 0) |
| MQ-2 | `gc.collect()`(시험마다)를 뺀다 | QTL-X(made ≠ now > 0) |
| MQ-3 | `gc.freeze()`를 뺀다 | 시간 행 QTL-T′: `x1` 가운데 device-policy 모듈 단독, 전체 수집 heap. CAND / BASE ≤ 1.25이어야 하는데 MQ-3은 넘어야 한다 |
| MQ-4 | 모듈 끝의 닫힌 창 삭제를 뺀다 | QTL-C(desktop 끝 닫힌 유효 창 > 0, 활성 타이머 > 0) |
| MQ-5 | Qt 판별이 늘 거짓 | QTL-C(device-policy 끝 닫힌 유효 창 > 0) |
| MQ-6 | session 끝의 unfreeze를 뺀다 | QTL-C의 끝 freeze 수 > 0 |
| MT-2 | T-2의 finalizer를 뺀다 | QTL-C(desktop 끝 필터 2) |

- MT-1(T-1 되돌림)은 oracle 행이 없다(QTL-K가 기록일 뿐이다). 그래서 변이로 세지 않는다.

## 7. 실행 계획(L34·L35)

- **가벼운 묶음 L8(8모듈, CI 순서):**
  - `tests/integration/test_deletion_history_authority.py`, `tests/integration/test_desktop_independent.py`
  - `tests/ui/test_blocked_reason_ui.py`, `test_desktop_ui.py`, `test_device_policy_ui.py`, `test_gsp01b_safe_reads_ui.py`, `test_gsp01c_warning_slot_ui.py`, `test_gsp03a_transcript_export_ui.py`
  - L1~L4가 모두 나는 모듈들이다.
- **가볍게(한 번에 하나, 실행마다 L34):**
  - QTL-E2(BASE 20 + CAND 30, 한 모듈씩 짧은 반복)
  - QTL-X·QTL-C(BASE·CAND)
  - QTL-T(BASE·CAND)
  - QTL-N, QTL-R, QTL-S
  - 변이 7(10개 이하)
  - ruff check·format(세 파일)
- **HEAVY(root 승인 뒤, 커밋 ≥ 6 GB, 10분 이하 묶음):**
  - H-1: 분석의 UI 앞 묶음 25모듈(`c1-list.txt`) BASE·CAND. 시간, made ≠ now, Fatal을 잰다.
  - H-2: Qt 56모듈 CAND 통과 + census(10분 이하 묶음 여럿)
  - H-3: 전체 suite CAND 한 번(통과, Fatal 0, 시간)
  - 이 단위의 가벼운 게이트는 H 없이 REVIEW_READY로 낸다. H는 root가 정한다.

## 8. 한계·미검증

- **3.11:** 로컬 3.11에는 PySide6가 없다. CI의 3.11 abort 조건은 e2(GC 임계 50)로 앞당겨 흉내 낼 뿐이다.
- **freeze의 부작용:**
  - Qt 모듈 시작 때 살아 있던 객체가 그 뒤 순환 쓰레기가 되면, session 끝까지 거두지 않는다.
  - 그 사이 그 객체의 finalizer 경고(`ResourceWarning`)는 session 끝으로 미뤄진다.
  - 시험 안의 `gc.collect()`는 그 시험이 만든 객체에는 그대로 작동한다. 지금 그런 곳은 세 곳이고, 모두 시험 안에서 만든 객체다(판독).
- **닫힌 창 삭제는 모듈 끝에만 한다:** 모듈 안에서는 닫힌 창(지연 삭제 없음)의 타이머가 BASE처럼 돈다.
- **제품 쪽 관찰(S4, 이 단위 밖):** 닫힌 MainWindow가 C++ 연결의 closure로 살아 남고, PrivacyPanel 타이머가 닫힌 뒤에도 돈다. 앱에서는 창이 앱 수명과 같아 영향이 없다(판독).
- **이 단위가 막는 범위:** GC가 시험 사이에 Qt 트리를 파괴하는 경로다. 같은 시험 **안에서** 생긴 순환이 그 시험 도중에 GC되는 경우는 BASE와 같다. 분석 계측에서는 0건이었다(made = now 해제 0).

## 실행 뒤 관측 P-1(case-space-post-1.md) 원문

# TEST-QT-LIFETIME-01 실행 뒤 관측 P-1(봉인 `ca9e2346…` 뒤, 추록 A-1 전)

- **실행:** `runs/c-cand`(QTL-C, L8, 후보 = 봉인 설계 D-1~D-4)
  - 후보 hash: `tests/conftest.py` `9689142e…`, `test_desktop_ui.py` `5562d3d1…`, `test_gsp03a_transcript_export_ui.py` `b696d30e…`
- **어긋남:**
  - `test_deletion_history_authority.py` 모듈 끝에 다음이 남았다: 열린 유효 창 1, 설치된 필터 1(`test_GS11_X_POWER_window_revokes_before_suspend_and_rechecks_after_resume`), 활성 타이머 2, 최상위 위젯 14.
  - 봉인 QTL-C의 기대(모두 0)와 다르다.
  - 나머지 7모듈 끝은 모두 0이었다.
  - BASE(`runs/c-base`)에서도 같은 모듈 끝에 열린 창 1·필터 1이 남는다.
- **원인(판독):**
  - 그 시험의 `finally`는 `window.close()` 뒤 `processEvents()`를 한 번만 하고 `with Library` 밖으로 나간다.
  - `closeEvent`의 종료는 비동기라, 창은 "닫는 중"인 채로 남는다.
  - 다음 모듈(`test_desktop_independent.py`)의 시험이 event를 처리할 때에야 완료가 배달된다. 그때 recorder·ledger 정리와 필터 제거가 돈다. census에서 그 모듈 끝의 필터가 0인 이유가 이것이다.
  - 봉인 §1의 L1~L4에 없는 다섯째 모양이다: **L5, 시험이 끝난 뒤에도 끝나지 않은 닫기**
- **판정에 쓰지 않음:** 이 실행의 QTL-C 결과는 판정에 쓰지 않는다. 추록 A-1 뒤 다시 잰다.

## 추록 A-1(case-space-addendum-a1.md) 원문

# TEST-QT-LIFETIME-01 추록 A-1(실행 뒤 관측 P-1에 따라, 코드 변경 전)

- **근거:** `case-space-post-1.md`(P-1). 봉인 `case-space.md` `ca9e2346…`는 그대로 두고 이 추록이 더한다.

## A-1.1 결함 모델에 L5를 더한다

| ID | 남는 것 | 결과 |
| --- | --- | --- |
| L5 | 시험이 끝났는데 끝나지 않은 MainWindow 닫기(`close()` 뒤 완료를 기다리지 않음) | 완료가 다른 모듈의 시험 도중에 배달된다. 그때 그 창의 종료 작업(recorder·ledger 정리, 필터 제거)이 남의 시험 안에서 돈다 |

## A-1.2 T-3(시험 파일 하나 더)

- **파일:** `tests/integration/test_deletion_history_authority.py`, `test_GS11_X_POWER_window_revokes_before_suspend_and_rechecks_after_resume`
- **변경:** `finally`의 `window.close()` 뒤에서, 한 번의 `processEvents()` 대신 `window._closing`이 될 때까지 기다린다.
  - 같은 모듈의 다른 대기와 같은 모양이다: 10 s 상한, `processEvents()` + `time.sleep(0.001)`.
  - 상한 안에 닫히지 않으면 `AssertionError`를 낸다.
  - 그래서 종료는 그 시험 안, `with Library`가 아직 열린 동안 끝난다.
- **oracle 보존:** 이 시험의 단언 9개는 그대로다. 바뀐 것은 정리 단계뿐이다(QTL-S가 AST로 확인한다).
- **파일 집합(D-5 개정):** `tests/conftest.py`, `tests/ui/test_gsp03a_transcript_export_ui.py`, `tests/ui/test_desktop_ui.py`, `tests/integration/test_deletion_history_authority.py` 넷

## A-1.3 행과 변이

- **QTL-C:** 기대는 봉인과 같다(모든 Qt 모듈 끝 0). A-1 뒤 BASE·후보를 다시 잰다.
- **QTL-R:** 바뀐 모듈에 `tests/integration/test_deletion_history_authority.py`를 더한다(LF·CRLF).
- **QTL-S:** 같은 파일을 더한다.
- **새 변이 MT-3:** T-3를 되돌린다(한 번의 `processEvents()`). `test_deletion_history_authority.py` 끝에 열린 창 1·필터 1이 남아 QTL-C에서 죽어야 한다.
  - 변이 수는 7 + 1 = 8이다(10 이하).

## 실행 뒤 관측 P-2(case-space-post-2.md) 원문

# TEST-QT-LIFETIME-01 실행 뒤 관측 P-2(추록 A-1 `d74a4587…` 뒤, 추록 A-2 전)

- **실행:** `runs/x-base`, `runs/x-cand`
  - QTL-X: L8, 분석 계측 `run_tree2.py` `22d27c74…`, 기본 GC
  - 후보는 A-1 판(`tests/conftest.py` `9689142e…`, `test_deletion_history_authority.py` `8c4b6785…` 포함)
- **어긋남:**
  - 봉인 QTL-X·QTL-E2의 기대 "`OBJ-DEL` 가운데 made ≠ now 0"이 후보에서 3,891건이었다(BASE 3,907건).
  - 진단 줄의 위치로 나눴다(`tools/diag_count.py`). 기준은 `now` 시험의 `TEARDOWN` 줄보다 앞인지 뒤인지다.

  | 분류 | BASE | 후보 |
  | --- | --- | --- |
  | 남의 시험의 setup·call·teardown 도중(`TEARDOWN` 앞) | **55**(gen0 33, gen1 22, 모두 같은 모듈의 앞 시험이 만든 것) | **0** |
  | 만든 모듈의 마지막 시험 teardown 뒤(D-2 모듈 끝 정리) | 0 | 39 |
  | 마지막 시험(session 끝)의 teardown 뒤, 앞 모듈이 만든 것 | 3,852 | 3,852 |
  | NON-MAIN thread | 0 | 0 |

- **원인:** 봉인의 식이 틀렸다.
  - 설계 D-2는 닫힌 창을 **모듈 끝**에 지운다(L3). 그래서 그 창에 딸린 wrapper는 만든 시험이 아니라 모듈의 마지막 시험 뒤에 풀린다.
  - session 끝에 풀리는 3,852건은 BASE와 같은 수다. C++ 쪽 보유(Qt pool 등)가 process 끝에 놓이면서 refcount로 풀리는 것으로 보인다(판독, 미확인).
  - 둘 다 다른 시험이 돌지 않을 때 GUI thread에서 일어난다. 위험 모양(남의 시험 도중, 임의 thread)이 아니다.
- **판정에 쓰지 않음:** 이 두 실행은 추록 A-2의 고친 판정식으로만 판정한다. 원래 식의 수치(3,907 / 3,891)는 그대로 보고한다.

## 추록 A-2(case-space-addendum-a2.md) 원문

# TEST-QT-LIFETIME-01 추록 A-2(실행 뒤 관측 P-2에 따라, 판정식만 고침)

- **근거:** `case-space-post-2.md`(P-2). 봉인 `ca9e2346…`·추록 A-1 `d74a4587…`는 그대로다.
- **코드 변경은 없다.** 바뀌는 것은 QTL-X·QTL-E2의 기대와 그 계수 방법뿐이다.

## A-2.1 계수(`tools/diag_count.py`, 분석 계측의 `run.diag`)

- **`cross_in_test`:** made ≠ now이고, `now` 시험의 `TEARDOWN` 줄보다 **앞**에 적힌 `OBJ-DEL`
  - 한 시험이 만든 Qt wrapper가 다른 시험의 setup·call·teardown 도중에 풀린 것이다. CI abort의 모양이다.
- **`cross_after_teardown`:** made ≠ now이고, 그 줄보다 **뒤**에 적힌 것. 세부는 다음 둘이다.
  - **모듈 끝:** `now`가 `made`와 같은 모듈의 마지막 시험이다.
  - **session 끝:** `now`가 전체의 마지막 시험이다.

## A-2.2 고친 기대(손 literal)

| 행 | 기대(CAND) |
| --- | --- |
| QTL-X | `cross_in_test` **0**, NON-MAIN 0, Fatal 0, 모두 통과. `cross_after_teardown`은 모두 "모듈 끝" 또는 "session 끝"이다(그 밖 0) |
| QTL-E2(30회) | 매회 Fatal 0, exit 0, `cross_in_test` 0, NON-MAIN 0 |

- BASE의 같은 수치는 기록한다.
- 원래 식(made ≠ now 전체)의 수치도 보고서에 그대로 적는다.

## 추록 A-3(r2/case-space-addendum-a3.md) 원문

# TEST-QT-LIFETIME-01 추록 A-3(r2, 코드 변경 전)

- **근거:**
  - 비작성자 검토 `review-root-r1/review.md` `b5408293…`(ACCEPTABLE, S3 6)
  - 판정 `decisions-r1.json` `de68216c…`
  - 배정 root r221
- **기준:**
  - tree는 그대로 `c8b98332254e0b5d…`다.
  - r1 후보(`candidate/`)와 봉인·추록 A-1·A-2는 그대로 두고 이 추록이 더한다.
  - 공개 위치는 CI-TIMING-05-FIX 다음이다(root `decision-stack-r1`).
- **바뀌는 파일:**
  - `tests/conftest.py`(S3-1·3·4·5)
  - 새 시험 `tests/ui/test_qt_lifetime_guard_ui.py`(S3-6)
  - r1의 시험 편집 셋(T-1~T-3)은 bytes 그대로다.
  - 파일 집합은 5개가 된다.

## A-3.1 S3-1: Qt 모듈 판별을 AST로

- **판별:** 모듈 소스를 `ast.parse`해서 아래 셋 가운데 하나가 있으면 Qt 모듈이다. 결과는 경로마다 cache한다.
  1. `Import`의 이름이 `PySide6`·`shiboken6`·`recoryn.ui`이거나 그 하위 모듈이다(함수 안의 import 포함).
  2. `ImportFrom`(`level == 0`)의 module이 위와 같거나, `from recoryn import ui`다.
  3. 호출 `importorskip(…)`·`import_module(…)`·`__import__(…)`의 첫 인자가 그런 이름의 문자열 literal이다. `pytest.importorskip("PySide6…")` 형태를 잡는다.
- **판별 밖:** 문자열 안의 import 문(subprocess용 코드 등)은 AST에서 import가 아니므로 잡히지 않는다.
- **parse 실패:** Qt 모듈로 본다. 비용 쪽으로만 틀린다. 그런 모듈은 수집에서도 실패한다.
- **기대(c8b9833 + r2):** r1 정규식의 57개에서 `tests/integration/test_management_codec_no_io.py`(검토의 오탐)가 빠지고, 새 guard 모듈이 더해진다. 그 밖의 판별은 r1과 같다. 행 R2-D가 표로 확인한다.

## A-3.2 S3-3: 범위 서술 정정(동작 변경 없음)

- **고치는 문장:** conftest docstring의 "Other tests are untouched"를 정확한 범위로 고친다.
- **고친 범위:**
  - **얼리는 기간:** 첫 Qt 모듈 시작부터 session 끝까지 얼린 상태가 이어진다.
  - **얼린 뒤의 다른 시험:** 그 뒤 Qt가 아닌 시험도 얼린 heap 위에서 돈다.
    - 시험 안의 `gc.collect()`는 마지막 Qt 모듈 시작 때 살아 있던 객체를 거두지 않는다.
    - `gc.get_objects()`·`gc.get_referrers()`는 그 객체들을 보지 않는다.
    - 자동 GC의 시점도 달라진다.
  - **Qt 모듈 전:** 첫 Qt 모듈 전의 시험은 BASE와 같다.

## A-3.3 S3-4: freeze 뒤 쓰레기의 finalizer 경고

- **기록:** Qt 모듈 시작 때 살아 있다가 뒤에 순환 쓰레기가 된 객체가 있다. 그 finalizer 경고(`ResourceWarning` 등)는 r1에서 session 끝 수거 때 나왔다. pytest의 `pytest_unconfigure`가 그것을 stderr로만 찍었다.
  - warnings summary에서 빠지고, 시험 귀속도 없다.
  - exit code gate는 BASE에서도 이 경로를 실패로 만들지 않는다(검토 §1 실험).
- **변경(싸다):** `pytest_sessionfinish`의 unfreeze·배달·수거 바로 뒤에 pytest의 `_pytest.unraisableexception.collect_unraisable(config)`를 부른다(있을 때만).
  - 그러면 그 경고가 warnings plugin의 `pytest_sessionfinish` wrapper 안에서 경고가 된다. 그래서 terminal 요약보다 먼저 warnings summary에 들어간다.
  - 함수가 없으면(pytest 내부 변경) 아무것도 하지 않는다. 그때는 r1처럼 stderr에 나온다.
  - `-W error` 아래에서 그 경고가 오류가 되면 그대로 올린다. BASE의 unconfigure에서 같은 경고가 오류가 되는 것과 같은 결과다.
- **남는 차이:** 시험 귀속은 여전히 없다("config" 단계 경고).

## A-3.4 S3-5: hook 정리에 faulthandler 시간 제한

- **이유:** pytest의 faulthandler wrapper는 `trylast`라 안쪽이다. 그래서 hook의 yield 뒤 정리는 시간 제한 밖에서 돈다.
- **변경:** Qt 시험의 정리 구간 전체를 감싼다. 구간은 배달, 모듈 끝 창 삭제, 수거다. 모듈 시작의 수거와 freeze도 같이 감싼다.
  - 시작에서 `faulthandler.dump_traceback_later(timeout, file=fd)`
  - 끝에서 `faulthandler.cancel_dump_traceback_later()`
- **값:**
  - `timeout`: ini `faulthandler_timeout`. 0이면 감싸지 않는다.
  - `fd`: pytest가 stash에 둔 stderr 복사본(`_pytest.faulthandler.fault_handler_stderr_fd_key`). 없으면 `sys.__stderr__`다.
  - `exit`: ini `faulthandler_exit_on_timeout`. 없으면 False다.
- **효과:** 정리 중 멈춤이 job 제한 전에 traceback을 찍는다.

## A-3.5 S3-6: suite 안 guard(새 파일 `tests/ui/test_qt_lifetime_guard_ui.py`)

- **G-01 판별 범위:**
  - `tests/` 아래의 모든 `test_*.py`를 AST로 읽는다.
  - 코드에 Qt 이름이 있으면(`Name`·`Attribute`·import alias가 아래 집합) 그 모듈은 conftest 판별이 참이어야 한다. 이 모듈 자신도 참이어야 한다.
    - 집합: `QApplication`, `QCoreApplication`, `QGuiApplication`, `QWidget`, `QObject`, `QTimer`, `QThreadPool`, `QEventLoop`, `QDialog`, `QMessageBox`, `QFileDialog`, `MainWindow`, `ContentPanel`, `PrivacyPanel`, `ModelPanel`
    - 문자열은 보지 않는다.
  - oracle은 conftest의 import 판별과 독립인 이름 사용 검사다.
- **G-02a / G-02b(같은 모듈, 차례대로):**
  - **G-02a가 남기는 것 둘:**
    - 부모 없는 `QWidget`을 자기 참조 dict 순환 안에 둔다. 시험 안에서 `gc.collect()`를 한 번 해 가장 늙은 세대로 보내고, weakref를 남긴다.
    - `deleteLater()`를 보낸 `QObject`. 최상위 `processEvents()` 한 번으로는 배달되지 않는다.
  - **G-02b의 단언(손 literal):**
    - 앞의 weakref가 죽었다.
    - 앞의 `QObject`가 `shiboken6.isValid` 거짓이다.
    - `gc.get_freeze_count() > 0`이다.
  - G-02a가 돌지 않았으면 skip한다.
  - conftest의 시험마다 정리(배달·수거)가 회귀하면 CI에서 G-02b가 실패한다.
- **비용:** 3행, 1초 안팎.

## A-3.6 행(r2)

| ID | 입력 | 기대 |
| --- | --- | --- |
| R2-D | c8b9833 + r2 tree의 168 시험 모듈. r1 정규식 판별과 r2 판별 | 다른 것은 `test_management_codec_no_io.py`(참 → 거짓)와 새 guard 모듈(새로 참)뿐이다 |
| R2-G | guard 모듈, r2 | 3 passed |
| R2-R | r2 후보로 바뀐 시험 3모듈 + guard + `test_management_codec_no_io.py`, LF·CRLF | 모두 통과 |
| R2-H | 정리에 3 s 지연을 넣는 probe 편집 + `-o faulthandler_timeout=1`, desktop 모듈의 한 행 | r2: stderr에 `Timeout (0:00:01)!`와 conftest 정리 함수의 traceback이 있다. r1 bytes에 같은 편집: 그런 dump가 없다 |
| R2-W | probe 시험 셋(scratch tree에만 둔다). 비Qt 모듈이 닫지 않은 파일을 쥔 순환 객체를 module global에 둔다 → Qt 모듈 → 다음 비Qt 모듈이 global을 지워 순환 쓰레기로 만든다 | r2: warnings summary에 `PytestUnraisableExceptionWarning`(ResourceWarning)이 있다. r1: summary에는 없고 stderr에만 있다 |
| R2-T | device-policy 단독, 전체 수집 heap(QTL-T′와 같은 조건) | r2 / BASE ≤ 1.25 |

## A-3.7 변이(r2 후보 위, 정확히 한 번 편집)

| ID | 변경 | 죽여야 할 행 |
| --- | --- | --- |
| MG-1 | hook의 yield 뒤 정리를 통째로 뺀다 | R2-G(G-02b) |
| MG-2 | 시험마다 배달을 뺀다 | R2-G(G-02b: `isValid`) |
| MG-3 | 시험마다 수거를 뺀다 | R2-G(G-02b: weakref) |
| MG-4 | 판별이 `ImportFrom`을 보지 않는다 | R2-G(G-01) |
| MG-5 | 판별이 늘 거짓 | R2-G(G-01·G-02b) |
| MH-1 | faulthandler 감싸기를 뺀다 | R2-H |
| MW-1 | `collect_unraisable` 호출을 뺀다 | R2-W |

- 변이는 7개다(10 이하).
- MG-1~MG-5는 **suite 자체가 실패**해야 KILLED로 센다(rc ≠ 0). r1 변이가 probe로만 죽던 한계(S3-6)를 보이는 행이다.

## A-3.8 S3-2와 실행 계획

- **S3-2:** 보고 추록에서 CI 영향 행을 r1 8,785행(57모듈)으로 고친다. r2에서는 오탐 18행이 빠지고 guard 3행이 더해진다.
  - 시간 추정은 H-1(같은 수집 heap에서 BASE·후보 비교)과 x1(전체 수집 heap)의 행당 차이로 범위를 적는다.
  - 공개 commit CI와 BASE CI의 시간 비교를 권고로 남긴다.
- **가볍게(한 번에 하나, L34):** R2-D(정적), R2-G, R2-R, R2-H, R2-W, R2-T, 변이 7
- **HEAVY(판정 `decisions-r1.json`의 heavy 항목, 조건 그대로):**
  - H2-a′: 판별이 바뀐 묶음. 통합 13모듈(`test_management_codec_no_io.py` 포함), r2 + census
  - G-batch: guard 모듈 + h2-c의 UI 17모듈, r2 + census

## 실행 뒤 관측 P-3(case-space-post-3.md) 원문

# TEST-QT-LIFETIME-01 실행 뒤 관측 P-3(HEAVY H-2 뒤, 추록 A-3과 별개)

- **실행:**
  - `heavy/h2-a`~`h2-d`: r1 후보, Qt 57모듈, census
  - root 판정 `heavy-decision-r1.json` `c6d3a4f3…`
- **맞는 것:** 57모듈 모두 끝에서 다음이 0이었다(L8 밖 49모듈 포함, 검토 §4의 확인 항목).
  - 닫힌 유효 창, 열린 유효 창, 설치된 필터, 활성 QTimer
  - 4묶음 모두 통과, Fatal 0, `pytest_unconfigure` 때 freeze 0
- **어긋남:** 봉인 QTL-C가 L8에 둔 기대 "유효 최상위 위젯 0"이 L8 밖 모듈에서는 성립하지 않았다. 최상위 위젯이 모듈 끝에 남고, 계단식으로 늘어 묶음 끝까지 간다.

  | 묶음 | 늘어난 모듈(앞 → 뒤) | 종류 |
  | --- | --- | --- |
  | h2-a | `test_cost_cap.py` 0 → 390 | `PrivacyPanel`, `QFrame` |
  | h2-b | `test_secret_lifetime_case_space.py` 0 → 60, `test_gpu_runtime.py` → 62, `test_secret_lifetime.py` → 82 | `PrivacyPanel`, `ModelPanel`, `QFrame` |
  | h2-c | `test_basis_a11y_ui.py` 0 → 15, `test_consent_scope_ui.py` → 3,048, `test_cost_cap_ui.py` → 3,580, `test_gsp01a_consent_status_ui.py` → 6,340 | `PrivacyPanel`, `QFrame`, `QListWidget`, `QTabWidget`, `Window`, `Root` |
  | h2-d | `test_privacy_ui.py` 0 → 180, `test_secret_lifetime_ui.py` → 1,470 | `PrivacyPanel`, `QFrame` |

- **판독:**
  - 시험이 MainWindow 없이 따로 만든 PrivacyPanel·ModelPanel과 시험용 최상위 위젯(`Window`, `Root` 등)이 남는다. `QFrame`은 그 안 combobox의 popup이다.
  - L3와 같은 모양(C++ 연결이 Python closure를 쥐어 끝까지 산다)으로 보인다. 다만 이번에는 MainWindow가 아니라서 D-2의 모듈 끝 삭제 대상이 아니다.
  - 모듈 끝의 활성 타이머가 0이고 GC가 거둘 수 없는(살아 있는) 객체라, 시험 사이에 파괴되는 위험 모양은 아니다.
  - 그러나 다음 경우에는 다른 thread에서 파괴될 수 있다(미확인): 그 위젯의 마지막 참조가 나중에 worker thread의 작업 끝에서 놓이는 경우
- **처리:**
  - r2 범위(판정 `decisions-r1.json`의 S3-1~6)에는 넣지 않았다.
  - 고치려면 모듈 끝 삭제를 "닫혔거나 숨은 최상위 위젯 전부"(또는 알려진 제품 패널 클래스)로 넓혀야 한다. 그러면 57모듈 전부의 동작이 바뀌어 H-2 전체를 다시 돌려야 한다. 승인된 재실행 범위(판별이 바뀐 묶음 + guard 묶음)를 넘으므로 root가 정한다.
  - r2 가벼운 실행 `r2/runs/p3-privacy`에 남은 thread와 보이는 위젯 수를 더 기록한다.
- **추가 기록(`r2/runs/p3-privacy`, r2 후보, `test_privacy_ui.py` + `test_secret_lifetime_ui.py`):**
  - 두 모듈 끝의 최상위 위젯은 180 / 1,470개다(H-2와 같다). 보이는 것은 0 / 0개다.
  - 주 thread 밖에 살아 있는 thread도 0이다.
  - 그래서 그 위젯의 참조를 나중에 놓을 worker가 없다. 위의 "다른 thread에서 파괴" 경로는 이 두 모듈에서는 닫혀 있다(나머지 모듈은 미확인).

## 추록 A-4(r3/case-space-addendum-a4.md) 원문

# TEST-QT-LIFETIME-01 추록 A-4(r3, 코드 변경 전)

- **근거:**
  - pB 재확인 `../review-pb-r2/report.md` `90b3378f…`(CHANGES_REQUESTED, S3 2)
  - 판정 `../decisions-r2.json` `69e067c9…`
  - 배정 root r224
- **기준:** tree는 그대로 `c8b9833`다. 이전 봉인·추록(A-1~A-3)은 그대로 둔다.
- **바뀌는 파일:**
  - `tests/conftest.py`: `pytest_sessionfinish` 주변만 바꾼다. 판별(`_QT_ROOTS`, `_imports_qt`, `_module_uses_qt`)과 시험마다의 정리는 r2 bytes 그대로다.
  - `tests/ui/test_qt_lifetime_guard_ui.py`: G-01만 바꾼다.
  - T-1~T-3 세 파일은 r1 bytes 그대로다.

## A-4.1 PB-QTL-R2-01: guard G-01이 import 경로의 판별 회귀도 잡는다

- **바뀐 oracle:** G-01이 Qt 모듈로 세는 것은 다음 둘의 합집합이다. 모든 모듈이 conftest 판별에서 참이어야 한다.
  1. 지금의 이름 사용(`names_qt`, 문자열 제외)
  2. guard가 **따로 쓴** AST walk로 본 import. 구현은 conftest와 다르게 쓴다.
     - `Import`의 이름이 `PySide6`·`shiboken6`·`recoryn.ui`이거나 그 하위 모듈이다.
     - `ImportFrom`(`level 0`)에서 module 자체나 `module.name`이 그렇다. 그래서 `from recoryn import ui`도 잡힌다.
     - `importorskip`·`import_module`·`__import__`의 첫 문자열 인자가 그렇다.
- **기대:**
  - 지금 tree에서 G-01은 통과한다. guard의 import 판별은 conftest 판별과 같은 집합을 낸다.
  - pB 변이 **MP-A**(`_QT_ROOTS`에서 `"recoryn.ui"` 제거)에서는 G-01이 실패하고, suite가 rc 1이다.
    - 빠지는 모듈은 7개다: `test_gsp07_derived_failures.py`, `test_model_bundle.py`, `test_secret_lifetime_case_space.py`, `test_claim_basis.py`, `test_manual_models.py`, `test_pcm_playback.py`, `test_power.py`
  - r2 변이 MG-1~MG-5도 r3에서 그대로 suite를 실패시킨다(다시 확인).

## A-4.2 PB-QTL-R2-02: session 끝 finalizer 경고가 요약을 지우지 않는다

- **고친 동작:**
  - `pytest_sessionfinish`에서 `collect_unraisable(session.config)`가 던지는 예외를 hook **안에서** 잡는다.
    - `-W error` 등 경고가 오류일 때다. `PytestUnraisableExceptionWarning`이나 `ExceptionGroup`이 이에 해당한다.
  - 잡은 예외는 conftest의 `pytest_terminal_summary`가 pytest 요약 안에 절 하나로 찍는다.
    - 제목은 "TEST-QT-LIFETIME-01: session-end finalizer errors"
    - 내용은 traceback 전문이다.
  - `session.exitstatus`가 `OK`였으면 `TESTS_FAILED`로 바꾼다. 경고가 오류라는 사용자 설정을 지키기 위해서다. 이미 실패였으면 그대로 둔다.
  - terminal reporter가 없으면(`-p no:terminal`) `pytest_unconfigure`에서 `sys.__stderr__`로 찍는다.
- **그대로인 것:** CI 플래그(`-W error::ResourceWarning`)에서는 경고가 warnings summary에 들어간다(r2 S3-4, 실패 아님).

## A-4.3 행(r3)

| ID | 입력 | 기대 |
| --- | --- | --- |
| R3-G | guard 모듈, r3 | 3 passed |
| R3-GM | guard × MP-A, MG-1~MG-5 | 모두 suite rc 1. MP-A는 G-01에서 7모듈 누락 |
| R3-R | guard + 바뀐 시험 3 + `test_management_codec_no_io.py`, LF·CRLF | 모두 통과 |
| R3-W1 | probe 셋(scratch tree만): 얼린 순환 + 무관한 실패 시험 + `-W error` | r3: 요약이 남는다(`1 failed, 3 passed`). 실패 내용(그 시험의 assert)과 short summary, conftest 절이 있다. rc 1. r2: 요약이 없다(pB `wf-cand-Werror` 재현). BASE: 요약이 있다 |
| R3-W2 | 같은 probe에서 실패 시험 없이 `-W error` | r3: 요약 `3 passed`, conftest 절, rc 1. BASE: 요약 뒤 정리 단계 traceback, rc 1 |
| R3-W3 | R3-W1의 probe를 CI 플래그로 | r3: `1 failed, 3 passed, 1 warning`, warnings summary에 `PytestUnraisableExceptionWarning`, rc 1(실패 시험 때문) |
| R3-D | conftest r2 → r3의 판별·정리 정의 AST | `_QT_ROOTS`·`_IMPORT_CALLS`·`_qt_name`·`_imports_qt`·`_module_uses_qt`·`_deliver_deferred_deletes`·`_delete_closed_windows`·`_watched`·`pytest_runtest_protocol`이 같다. 그래서 판별 결과가 같고 HEAVY는 없다(배정) |

## A-4.4 변이(r3 후보 위, 정확히 한 번 편집)

| ID | 변경 | 죽여야 할 행 |
| --- | --- | --- |
| MP-A | conftest `_QT_ROOTS`에서 `"recoryn.ui"` 제거(pB 변이) | R3-GM(G-01) |
| MW-2 | sessionfinish의 예외 가두기 제거(r2 동작) | R3-W1(요약 없음) |
| MW-3 | 가둔 뒤 exit status를 바꾸지 않음 | R3-W2(rc 0) |

- MG-1~MG-5는 r2 변이를 r3 bytes에 다시 적용한 것이다. 변이는 모두 9개다(10 이하).
