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

## TEST-QT-LIFETIME-02 경우의 수(Qt 모듈 끝 숨은 최상위 위젯 삭제)

이 절은 TEST-QT-LIFETIME-02 공개 commit이 덧붙였다. 위의 TEST-QT-LIFETIME-01 부분은 한 바이트도 바꾸지 않았다. 두 단위가 같은 두 시험 파일(`tests/conftest.py`, `tests/ui/test_qt_lifetime_guard_ui.py`)을 바꾸므로 사례를 이 문서에 이어 둔다. 아래는 TEST-QT-LIFETIME-02 구현 작성자 p9의 경우의 수 기록 5개를 봉인 순서대로 바이트 그대로 잇는다(원문 모두 LF). 공개 생성기가 더한 것은 이 절 제목과 머리말, 각 원문 앞의 `## … 원문` 제목뿐이다. 검토자는 이 이은 문서가 아니라 아래 원본 파일을 보았다. 구현 검토 r1(root 하위 검토자)은 봉인 `87debbc7`을, 재확인 r2는 부록 r2 `2d59c6a5`를, 재확인 r3는 부록 r3 `03ee2309`와 r3b `ca7057eb`를 적었다. 원문 안의 상대 경로(`pre-seal/`, `probe/`, `mutants/`, `runs/`, `tools/`, `impl/…` 등)는 원본이 있던 `build/test-qt-lifetime-02/impl/`(부록 r2는 `r2/`, 부록 r3·r3b는 `r3/`)의 작업 기록을 가리키며, 그 기록은 저장소에 없다. 설계(pA의 `design-r3.md`)와 probe 22행의 코드도 저장소에 없다. 봉인 §0의 DV-1(fixture 소유 hook을 `pytest_configure`에서 등록하는 plugin 객체로 둠)은 root 판정 r3가 설계 r3를 받으며 묶어 바꾼 것이다. 봉인 뒤 관측 기록 1의 P-4는 봉인 §5의 변이 묶음 수 '8 + 7'을 '7 + 8'로 바로잡는다. 부록 r3의 P-1 원인 정정은 r2 보고의 읽기('tooltip label 재사용')를 근거 없음으로 돌리고, 지워진 MainWindow의 대기 콜백이라는 읽기를 추정으로 적는다. 검토 원문과 판정 요약은 `docs/reviews/test-qt-lifetime-02-review.md`에 있다.

- TEST-QT-LIFETIME-02 봉인(impl/case-space.md): `build/test-qt-lifetime-02/impl/case-space.md` SHA256 `87debbc7cf45233ff9d54f01867b241d2c785f78b05e92bf30e0d42fa2fcef47`. 봉인 기록 `case-space-seal.txt`: 2026-12-24T14:35:55Z, conftest·guard 편집 전.
- TEST-QT-LIFETIME-02 봉인 뒤 관측 기록 1(impl/case-space-post-1.md): `build/test-qt-lifetime-02/impl/case-space-post-1.md` SHA256 `13e1cbc6dd8ebcb7a98f348d3910172f06cc1dea7cf27d2490a4f0a9647aa55d`. 봉인 기록 없음. 첫 항목이 봉인 `87debbc7cf45233f`(14:35:55Z)를 바꾸지 않았다고 적고, r1 보고(판정 r4의 입력)가 이 파일의 sha(`13e1cbc6`)를 적었다.
- TEST-QT-LIFETIME-02 부록 r2(impl/r2/case-space-addendum-r2.md): `build/test-qt-lifetime-02/impl/r2/case-space-addendum-r2.md` SHA256 `2d59c6a58a6ada6f219208cd0fcb80abd09119cd60b2d6d7f90e963c530a61b9`. 봉인 기록 `r2/case-space-addendum-r2-seal.txt`: 2026-12-25T07:54:02Z, guard 편집 전.
- TEST-QT-LIFETIME-02 부록 r3(impl/r3/case-space-addendum-r3.md): `build/test-qt-lifetime-02/impl/r3/case-space-addendum-r3.md` SHA256 `03ee230925486428476359aeecda6cacf6650562707cfff56970dc03204324ea`. 봉인 기록 `r3/case-space-addendum-r3-seal.txt`: 2026-12-25T09:17:17Z, guard 편집 전.
- TEST-QT-LIFETIME-02 부록 r3b(impl/r3/case-space-addendum-r3b.md): `build/test-qt-lifetime-02/impl/r3/case-space-addendum-r3b.md` SHA256 `ca7057eb6af9ff532e4b9f913e1b310316a6243380f3b039a809eb605f11b3b6`. 봉인 기록 `r3/case-space-addendum-r3b-seal.txt`: 2026-12-25T09:18:41Z, guard 편집 뒤·r3 실행 전.

## TEST-QT-LIFETIME-02 봉인(impl/case-space.md) 원문

# TEST-QT-LIFETIME-02 구현 경우의 수(rcy-claude-p9, root r253) — 코드 변경 전 봉인

- **설계:** `build/test-qt-lifetime-02/design-r3.md` `986e4236ca03417b`(pA). 판정 `decisions-r3.json`이 D-1b 하나를 묶어 바꿨다.
  - 이 문서는 설계의 규칙 B + Q1 + G, fixture 소유 보호, 행 22·변이 15·H-2 8묶음을 구현 단위로 내린 것이다.
  - 설계와 다른 곳은 §0의 DV로 적는다.
- **기준:** main `b14bf09a`. `tests/conftest.py` `ee860aa67eef87b8`, `tests/ui/test_qt_lifetime_guard_ui.py` `e3db9cb7fd2b9209`는 TQL-01 그대로다.
  - 판정 r3 이후 main에 더해진 5f90435(LIVESEL)·b14bf09(FINALIZE)는 두 파일을 건드리지 않는다.
- **바뀔 파일:** `tests/conftest.py`, `tests/ui/test_qt_lifetime_guard_ui.py`. 제품 bytes 0
- **환경:** pytest 9.2.0, PySide6 6.12.0, Python 3.13.1(이 PC). 3.11·CI runner·실제 GUI는 확인하지 않는다.
- **봉인 전 관측(`pre-seal/`):**
  - `k4_probe.py`: k4 실례가 있다. `QToolTip.showText(QPoint, text)`가 만드는 `QTipLabel`은 C++가 만든 부모 없는 최상위다. 그 wrapper로 `hide()`하면 숨은 채 산다. 지워도 다음 `showText`가 새 label을 만든다.
  - `qt-modules-b14bf09a.txt`: TQL-01 판별로 다시 센 Qt 모듈은 59개다(c8b9833의 57에서 3개 더하고 1개 빠짐).

## 0. 설계와 다른 곳(DV)

| ID | 내용 | 근거 |
|---|---|---|
| DV-1 | D-1b는 `pytest_fixture_setup` hookwrapper를 가진 `_FixtureOwner` 객체다. `tests/conftest.py`의 `pytest_configure`에서 `config.pluginmanager.register(_FixtureOwner(), "test-qt-lifetime-02-fixture-owner")`로 등록한다 | 판정 r3. p9 r3 재확인의 실제 배치 실행 |
| DV-2 | guard 새 행 이름은 `test_qtl2_guard_*`(설계 G-02~05)다. TQL-01 행(`test_qtl_guard_01`·`02a`·`02b`)은 바꾸지 않는다 | 이름 충돌 회피 |
| DV-3 | 건너뜀 항목은 둘이다. G는 `("busy-ui", thread 이름, 접두 표지)`, Q1은 `("pool", 위젯 표지)`. 위젯 표지는 `objectName()`이고, 비면 class 이름이다 | 설계 표의 tuple을 하나로 정함 |
| DV-4 | Q2-10은 `QTipLabel` 실례로 한다. 그래서 MQ2-9는 동치가 아니라 Q2-10이 판별한다 | 봉인 전 관측 |
| DV-5 | MQ2-8("모듈 fixture 정리 전")은 "모듈 마지막 시험의 protocol 시작(그 시험 setup 전)에 넓힌 삭제"로 정의한다 | 한 번 편집으로 만들 수 있는 정의 |
| DV-6 | conftest가 모듈 끝마다 `_last_module_end = {"module", "deleted", "skipped"}`를 남긴다. probe가 건너뜀 tuple을 읽는 기록이다. 판정은 probe가 따로 본 유효·무효로 한다 | 설계 §5.3 "건너뜀 기록" |
| DV-7 | Q2-16a·16b의 key 변경은 제품 `PrivacyPanel._action(kind, "save")`로 한다. 막는 곳은 probe의 `DummyVault` 하위 클래스 `write`(`CredentialVault` backend)다 | 설계 "제품 `key_done`" |
| DV-8 | H-2 모듈 집합은 59(b14bf09a 재계수). 묶음 규칙은 TQL-01과 같다: integration / property·unit / ui 앞 17 / ui 나머지 | 설계 §6.4 "공개 commit에서 다시 센다" |

## 1. 구현 명세(`tests/conftest.py`)

- **상수(모듈 속성, 호출 때 읽음):**
  - `_END_BUDGET_S = 10.0`, `_BUSY_WAIT_S = 5.0`, `_BUSY_POLL_S = 0.05`
  - `_BUSY_PREFIXES = (("ui", <recoryn/ui/ 정규화 절대 경로>), ("security", <recoryn/security/ 정규화 절대 경로>))`
  - 경로는 `importlib.util.find_spec("recoryn")`의 `submodule_search_locations`에서 만든다(Qt를 import하지 않음). 정규화는 `os.path.normcase(os.path.abspath(...))`이고 끝에 `os.sep`를 붙인다.
- **`_busy_threads(prefixes)`** → `[(thread 이름, 표지)]`
  - `sys._current_frames()`에서 주 thread가 아닌 각 thread의 frame 사슬을 본다. `co_filename`의 정규화 경로가 어느 접두로 시작하면, 처음 맞은 표지로 그 thread를 하나 센다.
  - 이름은 `threading` 등록 이름이고, 없으면 ident 문자열이다.
  - 접두가 디렉터리면 끝 `os.sep`까지 비교한다. 접두가 파일이면(G-03) 같은 경로를 비교한다.
- **`_delete_hidden_top_levels(protected, *, budget_s, busy, busy_wait_s)`** → `(지운 수, 건너뜀 목록)`
  1. 앱(`sys.modules`의 `PySide6.QtWidgets.QApplication.instance()`)이 없으면 `(0, [])`
  2. 기한 = 지금 + `budget_s`
  3. **G:** `names = busy()`. 비어 있지 않으면 `min(busy_wait_s, 남은 예산)` 동안 `_BUSY_POLL_S` 간격으로 다시 본다. 끝까지 있으면 `(0, [("busy-ui", 이름, 표지) …])`
  4. **후보:** `topLevelWidgets()` 가운데 다음을 모두 만족하는 것
     - ① `not isVisible()`, ② `parent() is None`, ③ `shiboken6.createdByPython`
     - ④ `protected`의 어느 집합에도 없음
     - ⑤ `recoryn.ui.main.MainWindow` 인스턴스가 아님(`sys.modules`에 있을 때)
  5. **Q1:** 후보마다 자식 `QThreadPool`(`findChildren`) 가운데 `activeThreadCount() > 0`인 것이 있으면 남은 예산(ms, 0 이상)으로 `waitForDone`
     - 그래도 활성이면 그 후보만 `("pool", 표지)`로 건너뛴다.
     - 예산이 0이면 기다리지 않고 활성 여부만 본다. 한가한 후보는 대기 없이 지운다.
  6. 남은 후보 `deleteLater()`. 지운 수는 그 개수다.
- **D-1:** freeze 갈래에서 `_module_start_tops[0] = _top_level_set()`. `_top_level_set()`은 앱이 없으면 빈 `weakref.WeakSet()`이다.
- **D-1b(DV-1):** `_FixtureOwner.pytest_fixture_setup`(hookwrapper)
  - `fixturedef.scope`가 `"session"`·`"package"`이면 setup 전 `_top_level_set()`을 찍는다(조건에 `sys.modules`를 쓰지 않음).
  - `yield` 뒤 새로 생긴 최상위를 `_fixture_owned_tops`(session 동안의 `WeakSet`)에 더한다.
  - 다른 범위는 그냥 지난다.
- **D-2(모듈 끝, `_watched` 안):**
  - `_deliver_deferred_deletes()` → `_delete_closed_windows()` → `_last_module_end = …_delete_hidden_top_levels((_module_start_tops[0], _fixture_owned_tops), budget_s=_END_BUDGET_S, busy=lambda: _busy_threads(_BUSY_PREFIXES), busy_wait_s=_BUSY_WAIT_S)` → `_deliver_deferred_deletes()` → `_unfrozen[0] = None` → (블록 밖) `gc.collect()`
- **바꾸지 않는 것:** Qt 판별, 시험마다 배달·수거, freeze, session 끝 처리, `_watched`, TQL-01 guard 셋

## 2. guard 행(`tests/ui/test_qt_lifetime_guard_ui.py`, 손 literal)

| 행 | 내용 | 기대 |
|---|---|---|
| `test_qtl2_guard_02_rule` | 시험 시작에 (d)를 만든다. 보호 집합 S = `WeakSet(topLevelWidgets())`을 찍고, 그 뒤 (a)(b)(c)(e)(f)(g)(h)를 만든다. (g)는 따로 만든 `WeakSet` O에 넣는다. `_delete_hidden_top_levels((S, O), budget_s=0.05, busy=lambda: [], busy_wait_s=0.0)` 뒤 배달 | 반환 `(2, [("pool", "qtl2-f")])`. 무효 {a, e}, 유효 {b, c, d, f, g, h} |
| | (a) 숨은 부모 없는 `QWidget` · (b) 보이는 부모 없는 `QWidget` · (c) (b)를 부모로 한 숨은 `QDialog` · (d) S 전에 만든 숨은 `QWidget` · (e) 한가한 자식 `QThreadPool`을 가진 숨은 `QWidget` · (f) 자식 pool 작업이 Event로 막힌 숨은 `QWidget`(`objectName` "qtl2-f", Event는 1 s 뒤 `threading.Timer`가 품) · (g) O에 넣은 숨은 `QWidget` · (h) 숨은 열린 `MainWindow(Library)` | 시험 끝에 (h) `close()`·정착, 나머지 정리 |
| `test_qtl2_guard_03a_busy_stays` | 이 파일의 함수를 도는 thread를 Event로 막는다. 숨은 후보 하나를 만들고, 접두 `(("guard", 이 파일 정규화 경로),)`, `busy_wait_s=0.2`, `budget_s=5.0` | `(0, [("busy-ui", thread 이름, "guard")])`, 후보 유효 |
| `test_qtl2_guard_03b_busy_clears` | 같은 모양, 0.1 s 뒤 Timer가 풂, `busy_wait_s=2.0` | `(1, [])`, 후보 무효 |
| `test_qtl2_guard_03c_prefixes` | `_BUSY_PREFIXES`를 guard가 따로 계산한 `recoryn` 패키지 경로(`Path(recoryn.__file__).parent`)와 비교 | 표지 `("ui", "security")`와 각 경로가 같음 |
| `test_qtl2_guard_04_wiring` | conftest AST | 모듈 끝 블록이 `_delete_closed_windows` → `_delete_hidden_top_levels` → `_deliver_deferred_deletes` 순서로 부르고, 넓힌 삭제 호출의 첫 인자에 `_module_start_tops`와 `_fixture_owned_tops`가 있다. 블록 뒤 `gc.collect`. freeze 갈래가 `_module_start_tops`에 대입한다. `pytest_configure`가 `_FixtureOwner()`를 `register`한다. `_FixtureOwner.pytest_fixture_setup`이 `_fixture_owned_tops`에 `add`한다 |
| `test_qtl2_guard_05a_fixture_owned` | 이 모듈의 session 범위 fixture `qtl2_session_widget`(앱을 스스로 만들고 숨은 `QWidget` "qtl2-session"을 돌려줌, finalizer는 `deleteLater`·배달) | 그 위젯이 conftest `_fixture_owned_tops`에 있다 |
| `test_qtl2_guard_05b_owned_is_protected` | 같은 fixture. P = 그 위젯만 뺀 지금 최상위의 `WeakSet` | `_delete_hidden_top_levels((P, conftest._fixture_owned_tops), budget_s=0.05, busy=lambda: [], busy_wait_s=0.0)` = `(0, [])`, 위젯 유효 |

- guard는 CI에서 저장소 배치(rootdir = `pyproject.toml`, conftest = `tests/conftest.py`)로 돈다. 그래서 05a가 실제 배치의 등록을 본다.

## 3. probe 행(설계 §5.2의 22행, scratch 전용)

- **배치(R-L 실제 배치 행):**
  - tree는 `git archive b14bf09a`에 후보 두 파일과 probe 파일을 얹은 것이다.
  - rootdir는 tree의 `pyproject.toml`이고, conftest는 `tests/conftest.py`(후보 또는 BASE)다.
  - probe 모듈은 `tests/ui/qtl2probe/test_qtl2p_*.py`, probe conftest는 `tests/ui/qtl2probe/conftest.py`(session `qapp`·`shared`), plugin은 tree root `qtl2_probe.py`(`-p qtl2_probe`)다.
  - 판정 모듈은 마지막에 도는 `test_qtl2p_99_check.py`다. 행마다 시험 하나(id = 행 ID)로, 기대 literal(env `QTL2_EXPECT=cand|base`)을 단언한다.
- **plugin(`qtl2_probe.py`):**
  - `track(row, label, obj)`로 weakref와 `destroyed` 기록기(thread ident·시각)를 쥔다.
  - 가장 바깥 hookwrapper(tryfirst)가 모듈 끝 정리 뒤에 추적 객체의 `shiboken6.isValid`, conftest `_last_module_end`(있으면), Qt 경고(메시지 처리기, "thread" 포함)를 그 모듈 이름으로 적는다.
  - `pytest_collection_finish`에서 앱과 Q2-05c 위젯을 만든다.
- **실행 묶음:**
  - **P-main:** Q2-01~06, 08b, 09~17(20행)
  - **P-risk:** Q2-07·08a. BASE는 따로 된 pytest 프로세스로 기록만 한다.

| 행 | 모듈(차례) | CAND 기대 | BASE 기대 |
|---|---|---|---|
| Q2-01 | m01: 실제 PrivacyPanel, `close_privacy` 뒤 숨김(자기 연결), 저장소 닫힘 | m01 끝 뒤 무효, `destroyed` 1회 주 thread | 유효 |
| Q2-02 | m02: 실제 `ModelPanel(tmp)`(자식 pool 한가), 숨김 | 무효, `destroyed` 주 thread | 유효 |
| Q2-03 | m03: 자기 연결 `Window` + 자식 `QComboBox`(popup 한 번 열고 닫음) + 자기 참조 lambda 연결로 사는 부모 없는 `QListWidget`·`QTabWidget`, 숨김 | 셋 무효, popup 무효. m03 `deleted == 3` | 모두 유효 |
| Q2-04 | m04: `Window` + `QComboBox`, 보임 | 유효(다음 모듈이 닫음) | 유효 |
| Q2-05a | m05a·m05b·m05c가 session `shared`를 요청(m05a가 처음, Qt 모듈) | m05a·m05b 끝 뒤 유효, m05c 메서드 호출 성공 | 유효·성공 |
| Q2-05b | m05a가 보이는 위젯 V를 stash, m05b가 숨김, m05c가 씀 | m05a·m05b 끝 유효, m05c 성공 | 같음 |
| Q2-05c | plugin `pytest_collection_finish`가 만든 숨은 위젯 | 모든 모듈 끝 유효 | 유효 |
| Q2-06 | m06a가 숨은 위젯을 stash(자기 연결 없음), m06b가 씀 | m06a 끝 뒤 무효, m06b 접근 `RuntimeError` | 유효, 접근 성공 |
| Q2-08b | m08a: 숨은 위젯을 holder가 쥐고, 제품 `Task`가 holder `QThreadPool`에서 그 위젯을 쥔 채 Event로 막힘. m08a 마지막 시험이 `_BUSY_WAIT_S = 0.5`. m08b가 풂·복원 | m08a 끝 건너뜀 `[("busy-ui", *, "ui")]`, 위젯 유효 | 유효 |
| Q2-09 | m09: 자기 연결 위젯 + 자식 pool의 probe runnable(200 ms, probe 파일 안, G 밖), 마지막 시험 끝에 시작 | 무효, `task_end <= destroyed` | 유효("파괴 0") |
| Q2-10 | m10: `QToolTip.showText` 뒤 `QTipLabel` wrapper `hide()` | 유효(③) | 유효 |
| Q2-11 | m11: module fixture 숨은 자기 연결 위젯, 시험 둘과 finalizer가 메서드 호출 | 둘째 시험·finalizer 성공, m11 끝 뒤 무효 | 앞은 성공, 끝 뒤 유효 |
| Q2-12 | m12: 참조 0인 숨은 위젯(만든 시험 끝에 이미 무효) | m12 `deleted == 0`, 무효 | 무효 |
| Q2-13 | m13: 보이는 `Window` W + `QDialog(W)` 숨김 | dialog·W 유효(다음 모듈이 닫음) | 유효 |
| Q2-14a | m14a: 실제 PrivacyPanel(닫지 않음)에 `backend.submit(op, reply=panel.work_ready.emit)`. op는 probe 함수로, 300 ms Timer가 풀 때까지 막힘 | 무효, `job_end <= destroyed`, 주 thread, m14a 건너뜀 `[]` | 유효 |
| Q2-14b | m14b1: 같은 모양, op가 m14b2에서 풀림. 마지막 시험이 `_BUSY_WAIT_S = 0.5`. m14b2가 풂, `backend.idle`까지 기다림, 복원 | m14b1 끝 건너뜀 `[("busy-ui", "recoryn-privacy*", "ui")]`, 패널 유효. m14b2에서 패널 `work_ready` 수신 1 | 유효, 수신 1 |
| Q2-15 | m15a: k1 모양 X(자식 pool의 probe runnable이 m15b까지 막힘, objectName "qtl2-15x") + Q2-01 모양 Y. 마지막 시험이 `_END_BUDGET_S = 0.3`. m15b가 풂·복원 | X 유효, Y 무효, m15a 건너뜀 `[("pool", "qtl2-15x")]` | X·Y 유효 |
| Q2-16a | m16a: 실제 PrivacyPanel(`configure`), key 텍스트 뒤 `_action("stt", "save")`. vault backend `write`가 300 ms Timer까지 막힘 | 무효, `key_end <= destroyed`, 주 thread, 건너뜀 `[]` | 유효 |
| Q2-16b | m16b1: 같은 모양, write가 m16b2에서 풀림. `_BUSY_WAIT_S = 0.5`. m16b2가 풂, `backend.idle`까지 기다림 | m16b1 끝 건너뜀 `[("busy-ui", "recoryn-key*", "security")]`, 패널 유효. m16b2에서 패널 `work_ready` 수신 ≥ 1 | 유효 |
| Q2-17 | m17: `MainWindow(Library)` 숨김(닫지 않음). 다음 모듈이 `close()`·정착 | 유효(⑤) | 유효 |
| Q2-07 | P-risk m07a: 자기 연결 없는 위젯 + probe executor 작업(위젯과 `sig.emit`을 쥐고 m07b까지 막힘). 시험은 참조를 버림 | m07a 끝 뒤 무효, `destroyed` 주 thread, m07b에서 풀린 작업의 `emit`이 `RuntimeError`(작업이 기록), Qt thread 경고 0 | 기록(rc·경고·파괴 thread) |
| Q2-08a | P-risk m08x: 같은 모양, holder `QThreadPool`의 probe `QRunnable` | 무효, 주 thread, 경고 0 | 기록 |

- **기대 기호:** `*`는 접두 일치다. thread 이름이 정해지지 않는 W2(Qt pool thread)는 `*` 하나로 둔다.
- **판정 모듈:** `QTL2_EXPECT=base`이면 conftest 건너뜀 기록은 보지 않는다. BASE conftest에는 그 속성이 없다.

## 4. oracle 독립성

- 유효·무효는 probe가 쥔 객체의 `shiboken6.isValid`이고, 파괴 thread는 probe가 이은 `destroyed` 기록기다. 둘 다 conftest를 읽지 않는다.
- 사건 순서는 probe 작업이 남긴 `monotonic` 시각과 `destroyed` 시각의 비교다.
- 기대는 모두 손 literal(수·tuple·예외형)이다.
- 건너뜀 tuple만 conftest 기록(DV-6)이다. 같은 행의 유효 기대가 그것을 따로 확인한다.

## 5. 변이(후보 위, 정확히 한 번 편집, `mutants/MQ2-*.json`)

| ID | 편집 | 죽여야 할 행 |
|---|---|---|
| MQ2-1 | 모듈 끝 블록의 `_delete_hidden_top_levels(...)` 호출 제거 | Q2-01·02·03·06·09·11·14a·15(Y)·16a, guard 04 |
| MQ2-2 | ② `parent() is None` 조건 제거 | Q2-13, guard 02 (c) |
| MQ2-3a | 넓힌 삭제 호출에서 `_module_start_tops[0]` 제거(보호 = 소유만) | Q2-05b·05c, guard 04 |
| MQ2-3b | `pytest_configure`의 `register` 제거 | Q2-05a, guard 05a |
| MQ2-4 | ① `not isVisible()` 조건 제거 | Q2-04·05b·13, guard 02 (b) |
| MQ2-5 | 넓힌 삭제 뒤 `_deliver_deferred_deletes()` 제거 | Q2-01(바깥 hook 시점에 유효), guard 04 |
| MQ2-6 | Q1(`waitForDone`·건너뜀) 제거 | Q2-09·15, guard 02 (f) |
| MQ2-7 | 넓힌 삭제를 모듈 끝 조건 밖(시험마다)으로 | Q2-11 |
| MQ2-8 | DV-5: 마지막 시험 protocol 시작에 넓힌 삭제 | Q2-11 |
| MQ2-9 | ③ `createdByPython` 조건 제거 | Q2-10 |
| MQ2-10 | G 제거(`busy()` 결과 무시) | Q2-08b·14b·16b, guard 03a |
| MQ2-11 | G가 기다리지 않음(첫 `busy()`가 비지 않으면 바로 건너뜀) | Q2-14a·16a, guard 03b |
| MQ2-12 | Q1 초과해도 지움(건너뜀 없이 `deleteLater`) | Q2-15(멈춤 → faulthandler 20 s 종료), guard 02 (f) |
| MQ2-13 | `_BUSY_PREFIXES`에서 `security` 제거 | Q2-16b(·16a), guard 03c |
| MQ2-14 | ⑤ MainWindow 제외 제거 | Q2-17, guard 02 (h) |

- **묶음:** 8(MQ2-1~6, 3a·3b) + 7(MQ2-7~14)이다. 변이마다 P-main과 guard 모듈을 돈다.
- MQ2-12는 `-o faulthandler_timeout=20 -o faulthandler_exit_on_timeout=true`로 돈다.
- 각 변이는 표의 행 가운데 하나 이상에서 실패해야 KILLED다. 표의 행을 모두 기록한다.

## 6. 실행 계획

- **자원:** 가벼운 실행은 한 번에 하나, 시작 직전 RAM ≥ 6 GB·commit ≥ 6 GB를 runner가 단언한다.
- **H-2:** HEAVY 조건이다(묶음 10분 안팎, 시작 직전 RAM·commit ≥ 6 GB, 다른 HEAVY 없음을 python 프로세스 목록으로 확인).
- **정적:** ruff check·format(두 파일, 저장소 root stdin 방식), CR 0, `candidate.diff`(b14bf09a 대비) 왕복
- **guard:** 후보 guard 모듈 LF·CRLF. BASE에서 새 행이 실패하는 것도 한 번 본다(이름 없는 helper → 실패).
- **probe:** P-main CAND·BASE, P-risk CAND·BASE(따로 된 프로세스)
- **변이:** §5
- **회귀(가벼움):** `test_privacy_ui.py`·`test_consent_scope_ui.py` CAND
- **H-2 8묶음(HEAVY):**
  - 59모듈, CAND·BASE 각 4묶음
  - census: pA `census_x.py` 위에 CAND 필드(건너뜀, fixture 소유 크기, 정리 전 후보의 `destroyed` thread)를 더한 `probe/census_x3.py`
  - **판정:** CAND 모든 Qt 모듈 끝에서 다음이 0이다.
    - 규칙 B 후보(유효), 건너뜀, 바쁜 thread(ui·security), 보이는 최상위
    - 주 thread 밖 `destroyed`
    - TQL-01 항목: 닫힌·열린 유효 창, 필터, 활성 타이머
  - 끝 freeze 0, 묶음 통과, Fatal 0
  - BASE는 기록만 한다.

## 7. 위험·미검증

- **Q2-07·08a BASE:** worker thread 파괴는 abort나 경고를 낼 수 있다. 그래서 따로 된 프로세스이고 기록만 한다.
- **Q2-14·16:** `_on_work_ready`가 probe 응답(`tag="probe"`)과 늦은 key 응답을 어떻게 다루는지는 판독 범위만큼만 안다. 수신 수는 probe 기록기로 센다.
- **H-2 CAND:** 넓힌 삭제가 다른 행을 깨는지는 H-2와 회귀 실행으로만 본다.
- **fixture 소유:** setup 뒤에 만든 위젯은 B의 한계다(설계 §3.2). 지금 tree에 0이다.

## TEST-QT-LIFETIME-02 봉인 뒤 관측 기록 1(impl/case-space-post-1.md) 원문

# TEST-QT-LIFETIME-02 구현 봉인 뒤 관측 기록 1(p9)

- **봉인:** `case-space.md` `87debbc7cf45233f`(14:35:55Z)는 바꾸지 않았다.
- **바뀐 것:** probe 구성만 바뀌었다. 후보 두 파일, 행 기대, oracle은 그대로다.

## P-1. bound method 연결은 PySide6 위젯을 살리지 않는다(probe의 h1 구성)

- **관측:** 첫 `p-main-cand-lf`에서 Q2-02·03·09가 전제 단계에서 실패했다. 모듈 끝 정리 전(`before`)에 이미 무효였다.
  - probe `Window`의 자기 연결은 `self.poked.connect(self.on_poke)`(bound method)였다. 그런 위젯(Window, PoolWidget)은 시험 끝에 사라졌다.
  - 같은 시험의 `QListWidget`·`QTabWidget`(lambda closure 연결)은 살아 있었다.
  - 연결 없는 `ModelPanel`도 시험 끝에 사라졌다.
- **읽기:** PySide6는 bound method 연결의 수신자를 약하게 쥔다. 위젯을 끝까지 살리는 것은 C++ 연결이 쥔 Python closure다.
  - 그래서 설계 §1이 P-3 생존 원인의 예로 든 `privacy.py:824` `work_ready.connect(self._on_work_ready)`(bound method)는 그 자체로는 원인이 아니다.
  - 실제 PrivacyPanel은 살아남았다(Q2-01 `before` 유효). 다른 closure 연결이 쥐는 것으로 읽힌다. 어느 연결인지는 재지 않았다.
- **고친 것:** probe 구성만 바꿨다.
  - `Window`는 `self.poked.connect(lambda: self.on_poke())`(closure)
  - ModelPanel 행은 `rows.hold_self(panel)`(자기 `objectNameChanged`에 closure)
  - 행 기대(k1·k2, 숨김, h1)는 그대로다.

## P-2. 응답 계수는 그 행의 tag만

- **관측:** Q2-14b의 패널 `work_ready` 수신이 3이었다. 패널 자신의 view 응답이 섞였다.
- **고친 것:** 계수기는 행의 tag만 센다. 14b는 `"probe"`, 16a·16b는 `"key"`다. 기대(14b 수신 1, 16b ≥ 1)는 그대로다.

## P-3. `RuntimeError` 분류는 예외형으로

- **관측:** Q2-07 후보에서 늦은 `emit`이 `RuntimeError("Signal source has been deleted")`를 냈다. probe의 `call` 분류기는 "already deleted" 문구만 `RuntimeError`로 셌다.
- **고친 것:** 예외형으로 분류하고, 문구는 `<name>:message`에 따로 둔다. 기대(`RuntimeError`)는 그대로다.

## P-4. 봉인 §5의 묶음 수

- §5는 "8(MQ2-1~6, 3a·3b) + 7(MQ2-7~14)"이라고 적었다. 실제 수는 7(MQ2-1·2·3a·3b·4·5·6)과 8(MQ2-7~14)이다.
- 두 묶음 모두 L35 기준(10 이하)이다.

## P-6. 최종 probe로 다시 돈 주 묶음

- `p-main-cand-lf`·`p-main-cand-crlf`·`p-main-base-lf`의 처음 판은 P-3 이전 probe(`qtl2_probe.py`)로 돌았다. 그래서 셋을 최종 bytes로 다시 돌렸다. 결과는 각 47 passed이고 판정은 같다.
- 첫 재시도에서 `p-main-cand-lf` 하나는 묶음 스크립트의 대기를 지난 직후, runner의 자체 확인에서 commit 5.9 GB로 막혔다(실행 0).
  - runner가 결과 폴더를 먼저 지우는 순서라 이전 결과도 없어졌다.
  - 바로 다시 돌렸다(RAM 17.6 GB, commit 7.3 GB, 47 passed).

## P-5. guard BASE 실행

- 봉인 §6은 "BASE에서 새 행이 실패하는 것도 본다"였다. 처음 `g-base-lf`는 main의 guard 파일(3행)로 돌아 이를 보지 못했다.
- 그래서 main conftest에 후보 guard만 얹어(`probe/guard-extra/`) 다시 돌렸다. 결과는 3 passed(TQL-01 행), 7 failed(새 행 전부)다.

## TEST-QT-LIFETIME-02 부록 r2(impl/r2/case-space-addendum-r2.md) 원문

# TEST-QT-LIFETIME-02 구현 r2 부록(guard만, 코드 변경 전 봉인) — rcy-claude-p9

- **근거:**
  - 판정 `decisions-r4.json`(root r273)
  - 비작성자 검토 `review-root-r1/report.md` `fbb46a6166154f09`(S3 3, N-1~N-3)
- **이전:** 구현 봉인 `impl/case-space.md` `87debbc7`, 관측 `impl/case-space-post-1.md`
- **기준:** main `42e23f41`. `tests/conftest.py`·guard는 r1 기준 `b14bf09a`와 blob이 같다.
- **바뀌는 파일:** `tests/ui/test_qt_lifetime_guard_ui.py` 하나. conftest는 r1 후보 `377864d669da0ff3` 그대로이고, 제품 bytes 0이다.

## 1. 행

| ID | 근거 | 내용 | 기대(손 literal) |
|---|---|---|---|
| G-04 보강 | S3-1 | 모듈 끝 `_delete_hidden_top_levels(...)` 호출의 keyword를 `ast.unparse`로 고정 | `budget_s` = `_END_BUDGET_S`, `busy` = `lambda: _busy_threads(_BUSY_PREFIXES)`, `busy_wait_s` = `_BUSY_WAIT_S`. keyword 이름 집합은 정확히 이 셋 |
| 03d(새) | S3-2 | `recoryn` 패키지 경로에서 `ui/qtl2_synthetic_ui.py`, `security/qtl2_synthetic_security.py`, `app/qtl2_synthetic_app.py`라는 **이름만**(파일은 만들지 않음) 가진 함수를 `compile()`로 만든다. 각각을 이름 있는 thread(`qtl2-ui-busy`·`qtl2-security-busy`·`qtl2-app-busy`)에서 Event로 막는다 | conftest `_busy_threads(_BUSY_PREFIXES)` 결과 가운데 `qtl2-`로 시작하는 것 = `[("qtl2-security-busy", "security"), ("qtl2-ui-busy", "ui")]`. app 경로는 접두 밖(음성 대조) |
| 02c(새) | N-1 | `QToolTip.showText` 뒤 `QTipLabel` wrapper를 `hide()`. 보호 집합 = 그 label을 뺀 지금 최상위 | helper `(0, [])`, label 유효(③). 시험 끝에 label 정리 |

- **02 정리(N-2·N-3):**
  - `finally`의 `window.close()`와 정착은 `shiboken6.isValid(window)`일 때만 한다. MQ2-14에서 그 `RuntimeError`가 단언 diff를 가리지 않게 한다.
  - Timer는 `gate.set()` 뒤 `release.cancel()`을 한다. 행 기대는 그대로다.

## 2. 변이(후보 위, 정확히 한 번 편집)

| ID | 편집 | 죽여야 할 guard 행 |
|---|---|---|
| R-M1 | conftest 모듈 끝 호출 `busy=lambda: _busy_threads(_BUSY_PREFIXES)` → `busy=lambda: []` | 04 |
| R-M2 | `_busy_threads`의 `filename == path or filename.startswith(path)` → `filename == path` | 03d |
| MQ2-9 | ③ `createdByPython` 조건 제거(r1과 같은 편집) | 02c |
| MQ2-14 | ⑤ 제거(r1과 같은 편집) | 02((h) 무효). N-2로 실패 메시지가 단언 diff다 |
| MQ2-1 | 넓힌 삭제 호출 제거(r1) | 04(여전히) |
| MQ2-13 | security 접두 제거(r1) | 03c와 03d |

- 6개로, L34의 묶음 10 이하다. 각 변이마다 guard 모듈 LF를 돈다.

## 3. 실행

- guard 모듈 LF·CRLF(후보)
- guard + `test_consent_scope_ui.py`·`test_privacy_ui.py` LF(r1 검토자 재실행과 같은 묶음)
- main conftest에 r2 guard만 얹은 BASE 1회(새 행 실패 확인)
- 변이 6
- ruff check·format, CR 0, AST(바뀐·더한 정의, TQL-01 정의 불변), `candidate.diff`(main 대비) 왕복

## 4. 보고 정정(S3-3)

- r1 보고 §4의 "conftest가 센 삭제 수는 876이다. 차이 10은 시험이 이미 `deleteLater`를 걸어 둔 것" 가운데 10은 다음 둘이다.
  - 9: 시험이 걸어 둔 `deleteLater`. 모듈 끝 첫 배달이 지운다.
  - 1: guard의 session fixture 위젯 `qtl2-session`. session 끝 finalizer가 지운다.
- r2 보고에 적는다. r1 보고 파일은 바꾸지 않는다.

## TEST-QT-LIFETIME-02 부록 r3(impl/r3/case-space-addendum-r3.md) 원문

# TEST-QT-LIFETIME-02 구현 r3 부록(guard만, 코드 변경 전 봉인) — rcy-claude-p9

- **근거:**
  - 판정 `decisions-r5.json`(root r282)
  - 재확인 `review-root-r2/report.md` `be9beadaae02317f`(S3 1, N-R2-1~4)
- **이전:** r2 부록 `impl/r2/case-space-addendum-r2.md` `2d59c6a5`, r2 guard `d8cdddaf`
- **기준:** main `42e23f41`
- **바뀌는 파일:** `tests/ui/test_qt_lifetime_guard_ui.py` 하나. conftest는 r1 `377864d669da0ff3` 그대로이고, 제품 bytes 0이다.

## 1. 바꾸는 것

| ID | 근거 | 내용 | 기대 |
|---|---|---|---|
| 02c 정리 | S3-R2-1 | `finally`: `QToolTip.hideText()`와 배달 뒤, `if shiboken6.isValid(tip): tip.deleteLater()`, 다시 `deliver()` | 이어서 `topLevelWidgets()` 가운데 `metaObject().className() == "QTipLabel"`인 것이 0개. 행 기대(`(0, [])`, label 유효)는 그대로 |
| 02c 주석 | N-R2-1 | 시작부의 "앞 행이 남긴 label" 주석을 바로잡는다 | 문구만. "앞 행의 대기 사건(지워진 MainWindow의 콜백 등)을 먼저 비운다. 새 label은 앱 전역 event filter를 걸어 그런 사건에 닫힐 수 있다" |
| 03e(새) | N-R2-2 | conftest 상수 둘을 손 literal로 | `_END_BUDGET_S == 10.0`, `_BUSY_WAIT_S == 5.0` |

- **P-1 원인 정정(N-R2-1):** r2 보고 §3 P-1의 "tooltip label은 하나를 재사용한다. 앞 행이 남긴 label 상태가 02c에 들어왔다"는 근거가 없다.
  - guard 앞 행과 main src·tests의 `QToolTip` 사용은 0이다(재확인 r2).
  - 더 맞는 읽기(추정)는 이렇다. MQ2-14에서 지워진 MainWindow의 대기 콜백(`main.py:826`·`:1398`)이 02c가 만든 새 label의 전역 event filter에 닿아 label을 닫았다.
  - r2에서 고친 "시작에서 `hideText()`·배달"은 그 사건들을 label이 생기기 전에 비워서 맞게 작동했다.
  - r3 보고에 적고, r2 보고 파일은 바꾸지 않는다.

## 2. 변이(후보 위, 정확히 한 번 편집, guard 모듈 LF)

| ID | 편집 | 죽여야 할 행 |
|---|---|---|
| R-M3 | conftest `_END_BUDGET_S = 10.0` → `20.0` | 03e |
| R-M4 | conftest `_BUSY_WAIT_S = 5.0` → `0.0` | 03e |
| R-M1, R-M2 | r2와 같음 | 04, 03d |
| MQ2-9, MQ2-14, MQ2-1, MQ2-13 | r1과 같음 | 02c, 02, 04, 03c·03d |

- 모두 8개로, L34 묶음 10 이하다.

## 3. 실행

- guard LF·CRLF
- guard + `test_live_ui.py` + `test_cost_cap_ui.py` LF(재확인 r2의 smoke와 같은 묶음)
- main conftest + r3 guard(BASE)
- 변이 8
- 02c 뒤 QTipLabel 0개: 행 자신의 단언, 그리고 guard 모듈 실행 뒤 다음 모듈 시작에 label이 없음(guard + `test_live_ui.py` 묶음에서 행 단언으로)
- `runs.sh`·`runs.log`는 이 r3의 모든 최종 실행을 담는다(N-R2-4).
- 정적: ruff, CR 0, AST(r2 대비), `candidate.diff`(main 대비) 왕복

## TEST-QT-LIFETIME-02 부록 r3b(impl/r3/case-space-addendum-r3b.md) 원문

# TEST-QT-LIFETIME-02 구현 r3 부록 b(확인만 더함, 실행 전 봉인) — rcy-claude-p9

- **근거:** r3 부록 `case-space-addendum-r3.md` `03ee230925486428`(09:17:17Z 봉인)
- **목적:** guard 편집 뒤, 실행 전에 확인 둘을 더한다. 행·기대·후보 bytes는 바꾸지 않는다.

| ID | 내용 | 기대 |
|---|---|---|
| R-M5(변이) | guard 02c `finally`의 `if shiboken6.isValid(tip): tip.deleteLater()` 두 줄을 지운다(r2 동작) | 02c가 끝의 `left == []`에서 실패한다(S3-R2-1 수정이 단언으로 지켜짐) |
| 다음 모듈 탐침 | 후보가 아닌 탐침 `probe/next-module/tests/ui/test_qtl2_r3_next_module_ui.py`를 guard 뒤에 돌린다(QTipLabel 0개 단언) | 후보: 통과. R-M5: 02c와 탐침 둘 다 실패(탐침이 남은 label을 실제로 보는지 대조) |

- 변이는 r3 부록 8개와 합쳐 9개다. L34 묶음 10 이하다.
- 탐침 파일은 runner의 `--extra`로만 얹는다. 후보·diff에는 들어가지 않는다.
