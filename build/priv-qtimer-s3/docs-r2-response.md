# PRIV-QTIMER-S3 문서 r2 응답 (docs-review-p8-r1 대응)

- 대상 검토: `build/priv-qtimer-s3/docs-review-p8-r1.md`(CHANGES_REQUESTED, S3 11).
- r1 보존: `build/priv-qtimer-s3/candidate-r1-docs/priv-qtimer-s3-cases.md`(11191 B, sha256 `31e7e60dead1f506169c76f0abd71b285b84e0777e425d2aad707414b14c4a9b`, 수정 전 bytes 그대로).
- r2: `build/priv-qtimer-s3/candidate/docs/testing/priv-qtimer-s3-cases.md`(LF, CR 0, 201행). bytes와 sha256은 이 응답의 마지막 절에 적는다.
- 작성: rcy-claude04(root)의 하위 에이전트(D07). root 확인 전이며 단독 승인이 아니다. 재확인은 검토자 p8이 한다.
- 수정 범위는 문서 1개뿐이다. 코드 2파일(`candidate/src/recoryn/ui/main.py`, `candidate/tests/ui/test_desktop_ui.py`)은 바꾸지 않았다. 시험 실행 0, Git 쓰기 0, 네트워크 0이다.
- 처리 구분: **반영**은 증거를 더해 누락·오기를 고친 것이다. **축소**는 증거가 뒷받침하지 못하는 주장을 실제 범위로 줄인 것이다.

## 발견별 대응

행 번호는 r2 문서 기준이다.

| ID | 처리 | r2 변경(절·행) | 근거 증거 |
| --- | --- | --- | --- |
| PQ-01 | 축소 | §1 R4(26~29): 관측값을 BASE와 같은 timer 비활성·`_closing`·filter 수·경고·재 close로 한정하고, 성공 뒤 `self.close()`(창 닫힘)는 oracle 범위 밖이라고 명시. §5(122), §6 관측 범위(131), §8 표 뒤(189), §9(195)에 같은 한계 | `candidate/tests/ui/test_desktop_ui.py` 172~210행(`show()` 없음, 단언 200·201·203·206행), `candidate/src/recoryn/ui/main.py` 1493~1494행, `mutants.json`(close 제거 mutant 없음), `red.xml`(BASE 01·02·05·06 PASS). 시험 보강(close 관측)은 시험 code 변경이 필요해 이 문서 수정으로 해결하지 못했다. pB 검토와 오케스트레이터에 넘길 항목이다 |
| PQ-02 | 반영 | §6 순서(130): "sleep 없이" → 호출 순서로 강제, `settle`의 `time.sleep(0.001)`은 1 ms 폴링 간격. §6 seed/bound(132): 5초 deadline은 `settle` 구간만, 파괴 행의 소멸자 대기는 시험 상한 없음. §6(133): 외부 상한은 subprocess timeout(1200초·280초)뿐, `faulthandler_timeout = 600`은 traceback 출력 설정 | 시험 26~32·193·195·207~209행, `verify/run_tests.py`(`timeout=1200`), `probe/mutants.py`(`timeout=280`), `verify/lf/pyproject.toml` 47행, `diagnosis.md` §1 4번·§4(pool 소멸자의 shutdown 대기) |
| PQ-03 | 반영 | §2.1 신설(41~59): 사건 a·w·d·c, HB a→w·a→d·w→c, d·c 무관계, w 위치 축약 근거, linear extension 2! = 2 = D2, 순서별 강제·관측 행 표, handoff된 shutdown 완료 근거, d 도중 c는 X5. §5(104): 계층에 동시성(호출 순서로 양순서 강제) 추가. §4(79): 행별 순서 | 시험 181·187·190·193~198·207~210행, 후보 `main.py` 487·1505행, `diagnosis.md` §1 4번·§4, `probe/test_zz_mechanism_probe.py` 38행, `probe-tree-red.log`, `red.xml`, `verify/runs/lf-desktop.xml`·`crlf-desktop.xml`(16 PASS) |
| PQ-04 | 반영(일부 축소) | §8(160~189): 소스(`tree-green` main.py CRLF 1516줄·70528 B, LF sha256 `47dc60f4…`), harness 경로·sha256 `ebd8a1a6…`, 1회 치환 단언과 복원, 변이 명령 전문, `<unit>`·`<TEMP>` 정의, env, timeout 280초, `-s`·`-W error::ResourceWarning` 미사용, 정상본 대조, 1회 실행·미재실행, `tree-mut` 부재, `mutants.json` sha256 `2397f4d4…`, mutant별 xml, 실패 단언 행 196·197·201. 축소: 진단 단계 정상본 실행(`green.log`)의 명령 인자는 증거에 없어 "남아 있지 않다"로 적고, `tree-mut`의 `main.py` 밖 내용은 확인 불가로 적었다 | `probe/mutants.py`, `mutants.json`, `mutant-M1…M6-*.xml`(tests 8, errors 0, 실패 위치 행), `green.log`·`green.xml`, `tree-green/src/recoryn/ui/main.py`(LF 변환 sha256 직접 계산), 증거 폴더 목록(`tree-mut` 없음), `report.md` §5(재실행 안 함) |
| PQ-05 | 반영 | §1(9~19): 3-node 전체 node ID 코드 블록, 첫 node의 module `env` 선생성 전제, 둘째·셋째 2-node는 재현 안 됨(`run1-two-nodes.log`, 2 passed)과 그 이유. §7(146): 자연 재현은 §1의 3-node, 2-node 비재현 | `diagnosis.md` §1 4번·§2(최소 재현 블록), `run1-two-nodes.log`, `run2-three-nodes.log`, `run3-three-nodes-offscreen.log`, `natural-repeat.log`, `verify/lf/tests/ui/test_basis_a11y_ui.py` 257~258·1517~1519·1564~1566·1585행(`env` module 범위, node별 fixture) |
| PQ-06 | 반영 | §7(137~143): "CRLF" → EOL 혼재로 고침. `main.py` 세 사본 CRLF, `tree` 시험 CRLF 133줄, `tree-red`·`tree-green` 시험 8729 B = 앞 133줄 CRLF + 추가 77줄 bare LF, LF 변환 내용은 후보·BASE와 같음(`36d37b17…`, `47dc60f4…`, `194d6ae9…`), 순수 CRLF 판정은 `verify/crlf`(8806 B·CRLF 210줄, `main.py` 70528 B·CRLF 1516줄)로 한정 | `tree`·`tree-red`·`tree-green`·`verify/crlf`의 두 파일 EOL을 직접 집계(byte 단위 CRLF·bare LF 수와 위치)하고 LF 변환 sha256을 계산. `report.md` §1(BASE·후보 sha256) |
| PQ-07 | 축소 | §3 X1(67): "구성 불가" → 제품 도달 경로 없음으로 범위 제외. fixture 구성은 가능할 것으로 보나 미실행. 후보 1487행 `a11y.alive(self.timer)`는 timer 생존만 보므로 이 상태도 덮는 분기이나 코드 읽기이며 미시험 | 후보 `main.py`에서 `self.timer`가 207·208·209·1487·1488행에만 나옴(grep, 삭제 호출 없음), `verify/lf/src/recoryn/ui/a11y.py` 41~43행(`alive` = `shiboken6.isValid`) |
| PQ-08 | 축소 | §2 D2(38): 실행으로 확인한 대응을 두 범위로 한정. bare 중첩 `QEventLoop`는 probe의 성공·timer stopped 1조합, 실제 `QMessageBox.question`은 자연 재현(성공 완료). §3 X2(68): `shiboken6.delete`·GC·실패 완료의 자연 경로는 같은 상태로 수렴한다는 추정이며 미검증. §9(196) | `probe/test_zz_mechanism_probe.py` 22·31·38~46행, `probe-tree-red.log`, `probe-tree-green.log`, `diagnosis.md` §1 4번(셋째 node의 실제 `QMessageBox.question` exec), `natural-repeat.log`. 검토 제안과 다른 점: `QMessageBox` 경로는 probe가 아니라 자연 재현 3-node에서 실행됐으므로(BASE 5/5, 후보 0/5) "미검증"이 아니라 "자연 재현 성공 1경로에서 관측"으로 적었다 |
| PQ-09 | 축소 | §3 X4(70): 근거 계약을 증거에서 찾지 못해 제외 사유로 쓰지 않음. §9(197)로 옮김: shutdown 미완료 시 파괴 행의 `sendPostedEvents` 안에서 pool 소멸자가 계속 기다리고 GUI thread가 돌아오지 않음(코드 경로 추론, 미실행), 시험 상한 없음 | `diagnosis.md` §1 4번·§4, 시험 193행. `build/priv-qtimer-s3/` 증거와 후보 code에는 연결할 ACK 계약 문서·절·node가 없어 링크하지 않았다 |
| PQ-10 | 축소 | §2 D1(37): 실패 대표를 shutdown 마지막 단계 `ledger.close()`(1503행) 실제 실행 뒤 1회 실패로 명시하고 부분 실패와의 동치 근거가 없음을 적음. §3 X6(72~75) 신설: 부분 실패는 분모 밖. 살아 있는 창은 기존 node가 다룸. §9(198): 파괴된 창의 부분 실패는 재시도 경로가 없을 수 있음(추정, 미검증), BASE도 같은 경로에서 예외(red 07·08) | 후보 `main.py` 1496~1505행(shutdown 단계 순서), 476~477행, 시험 177~186행, `verify/lf/tests/integration/test_desktop_independent.py` 499~537행(`StateConflict("MODEL_DOWNLOAD_ACK_PENDING")`, `closed_ai == [True]`), `verify/runs/lf-independent.xml`·`crlf-independent.xml`(각 29 PASS, 해당 node 포함), `red.xml` |
| PQ-12 | 반영 | §5(106~120): helper 이름 대신 node ID. 01 근방은 `test_ui_has_no_implicit_device_start_and_keyboard_actions`와 `finish_window`(325~327행)를 쓰는 `test_control_task_is_nonblocking_and_delivers_completion_on_gui_thread`·`test_normal_native_status_is_not_presented_as_capture_failure`. 02 근방(timer stopped) 5 node 추가. 05 근방은 부분 실패(X6)임을 적음 | `verify/lf/tests/integration/test_desktop_independent.py` 325~327·330~362·365~390행, `window.timer.stop()` 548·591·625·675·816행과 각 node의 `finish_window` 577·613·659·705·873행, `verify/runs/lf-independent.xml`·`crlf-independent.xml`(node 존재, 실패 0) |

## 관찰 대응

- **PQ-11(관찰, 발견 수 제외):** §5(99)를 "`_tasks`·`busy`만 정리한 뒤 return. `_capture_request` 해제, 경고, 컨트롤 갱신은 건너뜀"으로 고쳤다. 근거는 후보 `main.py` 473~483행이다.
- 상태 행(3)을 "후보 r2 / 검토 r1 반영, 재검토 전"으로 바꾸고, 행 번호 기준 파일(`main.py` LF 69012 B, 시험 LF 8596 B)을 적었다.

## 해결하지 못한 것

- **PQ-01의 시험 공백:** 살아 있는 창에서 성공 뒤 `self.close()` 호출은 여전히 시험이 고정하지 않는다. 문서는 주장을 줄였을 뿐이다. 시험 보강은 시험 code 변경이라 이 작업 범위 밖이며, pB 검토와 오케스트레이터 결정에 넘긴다.
- **PQ-04의 증거 결손:** 진단 단계 정상본 실행(`green.log`)의 정확한 명령과 `tree-mut`의 `main.py` 밖 내용은 증거에 남아 있지 않다. 다시 만들려면 mutation 재실행이 필요하다(이번에는 실행하지 않음).
- **PQ-07·PQ-10의 미실행 구성:** timer만 삭제한 fixture와 파괴된 창의 부분 실패는 구성·실행하지 않았다. 둘 다 분모 밖 제외 또는 잔여 위험으로만 적었다.

## r2 파일 값

- `build/priv-qtimer-s3/candidate/docs/testing/priv-qtimer-s3-cases.md`: LF 23233 B, CR 0, sha256 `8e6c0d0c9ec715f390921b569419a16a58942f989639e07f64f50b4ffaeaea39`.
