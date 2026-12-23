CHANGES_REQUESTED: OPEN S0 0 / S1 0 / S2 1 / S3 7 (제품 코드 변경 요구 0. 시험 1행과 사례 문서 갱신을 요구한다)

# GS-P01b 비작성자 검토 r1(root 하위 에이전트)

- **검토 대상:** GS-P01b 안전 읽기(R2-O2, G01BR-12, G01BR-16(c)). 작성자 보고 `build/gs-p01b/report.md` `8312dda5…`(REVIEW_READY)
- **작성자:** rcy-claude-p8
- **검토자:** rcy-claude04(root)의 하위 에이전트다. 작성자가 아니며 이 단위의 코드·시험·문서를 쓰지 않았다.
- **D06 예외:** 같은 모델(Claude) 사이의 비작성자 검토다. 인간 전문가 검토나 Windows 실장비 검증을 대체하지 않는다. 최종 판정은 root가 한다.
- **쓰기 범위:** `build/gs-p01b/review-root-r1/`만 썼다(report.md는 하네스가 거부했다). 저장소 파일, Git 쓰기, herdr, 네트워크, 자동 메모리, Workflow 도구는 쓰지 않았다. `git status --short`는 검토 전과 같다.
- **저장:** 하네스가 하위 에이전트의 report.md 쓰기를 막았다. root가 증거 hash를 대조한 뒤 반환 본문을 이 파일에 저장했다. 대조한 증거는 `evidence/main-diff-base-cand.patch` a7bb3a7a…, `evidence/test_review_gpb_probe.py` 38d00b13…, `evidence/mut.py` 5b66ca48…, `evidence/run.sh` 6cdb8bed…다.

## 0. 입력 확인(hash 직접 계산)

| 입력 | sha256(앞 8) | 확인 |
|---|---|---|
| 작성자 report.md | `8312dda5` | 일치 |
| 후보 `src/recoryn/ui/main.py` | `89feac97` | 일치. BASE 대비 +148/−40(`evidence/main-diff-base-cand.patch`) |
| 후보 `tests/ui/test_gsp01b_safe_reads_ui.py` | `69782410` | 일치 |
| 후보 `tests/ui/test_track_health_ui.py` | `9c09cf42` | 일치 |
| 후보 `docs/testing/gs-p01b-safe-reads-cases.md` | `4f8d47dd` | 일치(`case-space.md`와 같은 bytes) |
| BASE: `2b8275a46e92…` archive + X1 후보 3파일 | main.py `03105b52`, X1 시험 `1fe436cd`, X1 사례 `a033e791` | 일치 |
| 계약·판정 | contract r4·cases r4, decisions-r1·r2·r3, X1-SEVERITY-R1(GD-26) | 읽음 |

사본 tree는 다음과 같았고, 검토 끝에 모두 지웠다.
- `t/base`(LF)
- `t/cand`(LF)
- `t/crlf`(autocrlf=true archive에 덧씌운 7파일도 CRLF로 변환)
- 변이용 `t/mut`·`t/mut2`

## 1. 결론 요약

1. **main.py diff(검토 항목 1).** 계약 b.2의 다음 항목을 구현했다. 계약 밖 동작 변경은 찾지 못했다.
   - C-R1·C-R1b·C-R1c, C-R1d(일반화), C-R2(AP-1·P-b), C-R5, C-R6, C-R9, C-L(GD-26 대체)
   - `_render_sessions`가 `KeyError`도 잡게 됐다. C-R6 단일 상수를 쓴 결과다.
   - `recording is None`이면 tick마다 `수락된 오디오: 없음`을 쓴다(C-L).
   - closeEvent는 선택 세대를 올리고 대기 요청을 지운다(C-R1c).
   - 녹음 시작·정지·저장·쓰기 경로는 바뀌지 않았다. `pause_resume`은 읽기가 실패할 때만 메모리로 판단한다. 복구·확정 done은 결과 뒤의 고정 읽기만 guard한다.
   - 네트워크 호출은 0이다. `app/`, `storage/`, `content.py`, `ai_bridge.py`, `tasks.py`는 바뀌지 않았다.
   - 패널 초기화가 부르는 `versions.clear()`·`summary_candidates.clear()`는 index −1이라 slot이 바로 return한다(`content.py:675`·`:461`). 추가 저장소 읽기는 0이다. `panel._show_summary(None)`은 BASE `main.py:1180-1182`에 선례가 있다.
   - C-R6의 "모든 동기 guard가 상수 사용"은 문장 그대로 지켜지지 않았다(GPB-R1-08).
2. **C-R4의 X1 대응(검토 항목 2).**
   - 뺀 27행(R6 8 + R6-XO 1 + R7 18)은 계약 `r4/work/case-ids-r4.json`의 b 120 ID와 문서 93 ID의 차집합과 정확히 같다.
   - RV-01 방식 대응표는 행, 변이, 덮지 않는 부분(R6 D=N, R7 D=P·E, X4 단독)을 모두 적었다.
   - b 모듈은 X1 행과 겹치거나 어긋나지 않는다.
     - Q2는 b T2 행이고 captured는 `!= SENTINEL`만 본다.
     - L08의 숫자 captured는 seal 실패 seam이라 X1-C-S와 같다.
     - L11·L13은 busy 기반이라 GD-26의 '확인 불가'와 충돌하지 않는다.
   - X1 변이는 X1 tree에서 잰 것이고, b가 그 chunks 구간을 다시 짰다. 그래서 b 후보 tree에서 다시 쟀다. RM6과 RM7은 X1 행과 b Q2에서 모두 KILLED였다.
3. **재현(검토 항목 3).**
   - BASE는 67 FAIL / 26 PASS다. 93행 모두 문서 §5의 BASE 열과 행별로 일치한다.
   - 후보는 LF 93/93 ×2, CRLF 93/93 ×1이다.
   - 21행을 10회 돌려 210/210이었다.
   - 필수 변이 표본 5개와 X1 대응 2개는 KILLED였고, 검출 행은 작성자 기록과 같다.
   - **M22 동치 주장은 성립하지 않는다(GPB-R1-01).**
4. **작성자 결정(검토 항목 4).**
   - C-R1d 일반화, M3·M8·M15 차이, L11·L13 재정의는 수락할 수 있다.
   - Q1S의 주입 대체는 필요하지 않았다(GPB-R1-04).
   - R9는 A·P에서 수락할 수 있다. 조용한 return 분기는 행과 안내가 없다(GPB-R1-05).
5. **사례 문서(검토 항목 5).**
   - 산술은 맞다. T1 48 = 15+6+4+6+3+8+6, T2 21, L 13, C16P 8, C16W 3, 합 93이다.
   - ID는 유일하다. 93/93이고 `len(CASE_IDS)==93`이며, 수집 ID 집합이 문서 ID 집합과 같다.
   - 손 oracle은 리터럴이라 독립적이다. C16P만 `capture_status`를 시험 대상으로 부른다.
   - RV-02는 성립한다.
     - 모든 창 행이 새 Library·새 창을 쓰고 동작 전에 READY를 단언한다.
     - 순서 행은 `_history_needs_refresh is False`를 단언하고, 보류 중에는 감사를 부르지 않는다.
     - module 범위는 QApplication뿐이라 TEST-G16S-AUDIT-01 방식 감사 구동이 필요 없다.
   - **DEF-GS01-15a가 기록되지 않았다(GPB-R1-02).** §5 변이 열은 실측과 모순된다(GPB-R1-03).
6. **관련 모듈(검토 항목 6).** 후보에서 모두 PASS였다.
   - LF: `test_track_health_ui`·`test_desktop_ui`·`test_x1_tick_isolation_ui` 75/75, `test_blocked_reason_ui`·`test_recovery_ui`·`test_pending_deletion_ui` 332/332
   - CRLF: 앞 3모듈 75/75
   - 정적 검사: ruff check·format(3파일) PASS, mypy strict(`src/recoryn scripts packaging`) 100 files 오류 0

## 2. 발견(GPB-R1-NN)

| ID | 심각도 | 요지 | 근거 | 요구 |
|---|---|---|---|---|
| GPB-R1-01 | **S2** | M22("세대를 선택 변경 때만 증가")의 동치 주장이 틀렸다. 계약 C-R1의 "같은 선택 재렌더도 호출마다 세대 증가"를 잡는 행이 93행에 없다 | probe `test_probe_m22_superseded_same_selection_failure`(같은 선택의 읽기 2개: 진행 중 1개는 1회 실패, 최신 1개는 성공)는 후보 PASS, RM22 FAIL이다. RM22에서는 밀려난 실패가 적용돼 SAFE가 표시되고 패널이 비활성이 된다. 뒤이은 성공은 details만 쓰고 패널을 켜지 않는다. **최종 상태가 "정상 상세 + 비활성 패널"로 어긋난다.** 93행은 RM22에서 93/93 PASS다. refresh 1회가 동기 렌더와 inventory 렌더로 같은 선택 읽기 2개를 만드는 실제 경로다(`main.py:665`·`:738`) | 행을 추가한다(probe 이식 가능. 분모 93→94는 root가 정한다). 또는 root가 "비동치 SURVIVED"로 수락한다. §6·§8의 "동치" 문구를 고친다. decisions-r3 조건은 충족되지 않았다 |
| GPB-R1-02 | S3 | 사례 문서와 보고가 decisions-r3를 반영하지 않았다 | §2 GD-15a는 "미판정이라 L14를 추가하지 않는다"이고 `DEF-GS01-15a`가 0건이다. GD-24·25·27은 "판정 대기"로 남아 있고 머리말에 r3가 없다 | §2에 DEF-GS01-15a를 적는다. 내용은 busy 재개로 epoch가 바뀌면 0.00으로 떨어진다는 것, BASE와 같다는 것, L14가 없다는 것, 이후 main.py 단위에서 다시 본다는 것이다. GD-22a 결론과 r3 hash도 적는다 |
| GPB-R1-03 | S3 | §5 "필수 변이" 열이 실측과 모순된다 | Q1-{N,A,E}의 M3(RM3에서 Q1 PASS), Q8-review 2행의 M8(RM8에서 PASS), L09의 M15(§6에서도 미검출). Q2에는 M4가 없지만 RM4에서 Q2 3행이 FAIL이다 | 실측 기준으로 고치거나 "계약 표기 / 실측" 열로 나눈다 |
| GPB-R1-04 | S3 | Q1S를 주입으로 바꾼 것("실제 손상 형을 확정하지 못했다")은 필요하지 않았다 | 실제 정지로 FINALIZED가 된 세션의 `chunks.descriptor` 행을 SQLite에서 `{`로 손상시킨 probe가 후보 PASS다. `chunks`는 `ValidationError('Invalid JSON')`을 낸다(X4와 같은 리터럴). inventory 표시는 0(FINALIZED 제외)이고, 영수증은 READY를 유지한다. 새로고침 뒤 SAFE, WAIT 0, 패널 비활성, session 유지다. RM10·RX-SHOWN·RX-WAITALL을 잡는다. 계약 b.3의 예시 "chunk descriptor 손상"과도 같다 | 실제 손상으로 바꾸거나 판을 하나 더한다(분모는 root가 정한다). 최소한 §2·§7의 문구는 고친다 |
| GPB-R1-05 | S3 | R9에서 메모리가 {PAUSED, ACTIVE, STARTING} 밖이면 조용히 return한다. 이 분기는 행도 안내도 없다 | RX-R9SILENT는 R9·C16W 11행에서 SURVIVED다. OBS1 fail-open은 메모리 ENDED·STOPPING에서 읽기가 실패하면 일시정지 버튼을 켠다(`main.py:528-538`). 그때 클릭하면 아무 안내 없이 끝난다. 계약 C-R5 기대는 "안전 문구"다 | 이 분기 행을 추가하거나 기존 리터럴 재사용 여부를 root에 묻는다. A·P의 계속 동작(U3)은 수락할 수 있다 |
| GPB-R1-06 | S3 | C-R1d 일반화의 부작용이다. 바뀐 선택의 읽기가 대기 중일 때 다른 경로가 details에 덧붙이면, 다음 재렌더까지 `WAIT + 안내`가 남는다 | probe의 관측 최종값은 `'세션 상태 확인 중 · 원본과 상태를 변경하지 않습니다\nREVIEW-NOTE…'`다(ai_bridge `:653-654`와 같은 경로). 대기 중 선택이 None이 되면 WAIT가 남는다(추론). BASE는 그때 삭제된 세션 상세를 남기므로 회귀는 아니다 | 알려진 잔여로 §7에 적는다. 제품 변경은 요구하지 않는다 |
| GPB-R1-07 | S3 | GD-27 대기 4줄에 성공 단언이 없어 결과가 오지 않아도 통과한다 | RX-NOSTART(선택 읽기 미실행)에서 `test_g08_x_detail_query_is_worker_owned_and_stale_result_is_ignored`가 PASS다. 5 s 뒤 selected_text == WAIT이고 최종값도 WAIT다 | 대기 뒤 `assert "세션 상태 확인 중" not in selected_text`를 넣는다(의미 불변 범위) |
| GPB-R1-08 | S3 | C-R6 r4 "동기 guard 지점이 모두 그 상수를 쓴다"가 문장 그대로는 지켜지지 않았다 | `_recording_live` `main.py:530`이 문자열 tuple이다. 체크포인트 갱신 2에서 의도적으로 남겼지만 사례 문서에는 적지 않았다. 지금은 원소가 같다. 앞으로 어긋날 수 있고 M5가 닿지 않는다 | 상수로 바꾸거나 OBS1 소유 지점 예외로 적는다(root가 고른다) |

## 3. 작성자 결정과 검출 행 차이(decisions-r3 잠정 수락 항목)

| 항목 | 판정 | 근거 |
|---|---|---|
| C-R1d 일반화 | **수락** | 명시 상세 2종과 blocked 안내를 보호한다. RM21은 Q8-track-health 1행과 probe만 잡는다. 복구·확정은 세대 검사와 review 고정이 이중으로 막는다. RX-OWNCOUNT(자기 쓰기 계수)는 SURVIVED지만 동치로 본다. 자기 쓰기가 생기는 모든 지점이 같은 호출에서 세대를 올리기 때문이다. 즉 `_own_details_write`는 방어용으로 중복된 장치다. 부작용은 GPB-R1-06 |
| Q1S(chunks X4 주입) | 잠정 수락 가능, **변경 권고** | GPB-R1-04 |
| R9 | A·P는 **수락** | RX-R9INV를 R9 8행이 잡는다. 조용한 return 분기는 GPB-R1-05 |
| R10 | **수락** | RX-PINRAISE를 R10 6행이 잡는다 |
| M3가 Q1을 못 잡음 | **수락** | AP-1이면 Q1은 동기 분기로 간다(RM4가 Q1·Q2를 잡는다). RM3는 28행에서 KILLED다 |
| M8이 Q8-review를 못 잡음 | **수락** | 쓰기 계수 검사가 v0를 먼저 버린다. RM8은 Q4·Q4S 4행에서 KILLED다 |
| M15가 L09를 못 잡음 | **수락** | L09는 다른 리터럴(`…종료 확인 필요`, `_show_capture_status`)을 본다. 계약 대응표가 부정확했다. L08이 잡는다 |
| L11·L13 재정의(GD-26) | **수락** | L06만으로는 "busy면 갱신 안 함" 변형(0.05)과 구별되지 않는다. L11(0.06)은 그 변형과 M19(0.03)를 구별한다. L13은 M17(0.04)을 잡는 BASE PASS 회귀 행이다. 남는 틈은 실패 tick이 캐시를 오염시키는 변형을 잡는 행이 없다는 것이다(계약 미정의, 기록만) |
| M22 동치 | **기각** | GPB-R1-01 |

## 4. 검토자 변이(`evidence/mut.py` `5b66ca48`, 후보 원본에 정확히 1회 치환, 하나씩)

| 변이 | 정의 | 범위 | 결과 | 검출 행 |
|---|---|---|---|---|
| RM3 | 비동기 실패의 SAFE 쓰기 삭제 | 93 | KILLED | R2·R3·R5 27, Q1S |
| RM4 | 동기 guard `reset=False` | 93+probe | KILLED | R4 4, Q1 3, Q2 3 |
| RM5 | 상수에서 sqlite3.Error 제거 | 93+probe | KILLED | R4-X7, R8-X7, R9-X7-A·P |
| RM8 | 세대·선택 비교 삭제 | 93+probe | KILLED | Q4 2, Q4S 2, probe M22 |
| RM10 | worker 실패를 빈 chunks·가짜 세션으로 | 93+probe | KILLED | 27, Q1S, probe Q1S-real |
| RM6 | ai tick 격리 제거 | X1+93 | KILLED | X1-R-D·R-S, X1-TICK 4, 실타이머, b Q2 3 |
| RM7 | chunks 실패 때 return | X1+93 | KILLED | X1-R-* 4, X1-CHUNKS 4, 실타이머, b Q2-A·E |
| RM21 | 쓰기 계수 검사 삭제 | 93+probe | KILLED | Q8-track-health, probe NOTE |
| RM22 | 세대를 선택 변경 때만 | 93+probe | 93은 SURVIVED, **probe KILLED** | probe M22 |
| RX-R9INV | 메모리 판단 반전 | R9 8 | KILLED | R9 8 |
| RX-R9SILENT | 메모리 밖 분기의 return 삭제 | 11 | SURVIVED | 없음 |
| RX-SHOWN | `_selection_shown` 갱신 삭제 | 93+probe | KILLED | Q1S, probe |
| RX-WAITALL | 같은 선택에도 WAIT | 93+probe | KILLED | Q1S, probe |
| RX-OWNCOUNT | 자기 쓰기도 계수 | 93+probe | SURVIVED(동치) | — |
| RX-PINRAISE | `_pin_review` guard 제거 | 9 | KILLED | R10 6 |
| RX-NOSTART | 선택 읽기 미실행 | GD-27 시험 1 | 그 시험 PASS | GPB-R1-07 근거 |

변이를 돌릴 때마다 원본 `89feac97…`로 RESTORE했고, 출력으로 확인했다.

## 5. 실행 표(메모리는 각 실행 직전에 쟀다, GB)

- 동시 시험 프로세스는 최대 2개였고, module·node 수준만 돌렸다.
- HEAVY a11y, 전체 suite, coverage는 돌리지 않았다.
- TEMP와 basetemp는 이 폴더 `tmp/`에 두었고, 실행마다 지웠다. 마지막에 폴더째 지웠다.
- 최저 측정값은 RAM 10.90, 커밋 여유 7.01이다. RESOURCE 거부는 0건이다.

| label | RAM | commit | 결과 | exit |
|---|---:|---:|---|---|
| base-0-noxml | 11.11 | 7.03 | 67 failed, 26 passed | 1 |
| base-1 | 10.90 | 7.01 | 67 failed, 26 passed(행별 일치) | 1 |
| cand-lf-0-noxml | 11.35 | 7.54 | 93 passed | 0 |
| cand-lf-1 | 10.90 | 7.01 | 93 passed | 0 |
| cand-crlf-1 | 12.18 | 8.63 | 93 passed | 0 |
| det-01~10 | 11.71~11.94 | 8.12~8.55 | 각 21 passed(210/210) | 0 |
| probe-cand / probe-cand-2 | 12.18 / 11.77 | 8.63 / 8.68 | 2 / 3 passed | 0 |
| mut-RM3 | 11.77 | 8.66 | 28 failed, 65 passed | 1 |
| mut-RM4 | 11.46 | 8.17 | 10 failed, 86 passed | 1 |
| mut-RM5 | 11.46 | 8.18 | 4 failed, 92 passed | 1 |
| mut-RM8 | 11.53 | 7.98 | 5 failed, 91 passed | 1 |
| mut-RM10 | 11.53 | 7.98 | 29 failed, 67 passed | 1 |
| mut-RM6 | 12.02 | 8.27 | 10 failed, 99 passed | 1 |
| mut-RM7 | 12.02 | 8.27 | 11 failed, 98 passed | 1 |
| mut-RM21 | 11.97 | 8.01 | 2 failed, 94 passed | 1 |
| mut-RM22 | 11.99 | 8.26 | 1 failed(probe), 94 passed | 1 |
| mut-RX-R9INV | 11.97 | 8.01 | 8 failed | 1 |
| mut-RX-R9SILENT | 11.83 | 8.14 | 11 passed | 0 |
| mut-RX-SHOWN | 11.62 | 7.64 | 2 failed, 94 passed | 1 |
| mut-RX-WAITALL | 11.62 | 7.63 | 2 failed, 94 passed | 1 |
| mut-RX-OWNCOUNT | 11.96 | 8.29 | 96 passed | 0 |
| mut-RX-PINRAISE | 11.96 | 8.29 | 6 failed, 3 passed | 1 |
| mut-RX-NOSTART-gd27 | 12.81 | 8.54 | 1 passed | 0 |
| rel-lf-a(track_health·desktop·x1) | 11.82 | 8.41 | 75 passed | 0 |
| rel-lf-b(blocked_reason·recovery·pending_deletion) | 11.84 | 8.27 | 332 passed | 0 |
| rel-crlf-a(track_health·desktop·x1) | 11.84 | 8.27 | 75 passed | 0 |

`*-noxml` 두 실행은 실행기 경로 오류로 junit이 남지 않아 다시 돌렸다. 결과 줄은 두 번 모두 같다. 원 로그와 junit은 `runs/`, 표는 `evidence/runs-table.md`에 있다.

## 6. 한계

- **실행하지 않은 것**
  - HEAVY `test_basis_a11y_ui.py`(1254)는 지시대로 실행하지 않았고 root가 나중에 돌린다. 그래서 패널 초기화와 captured 문구의 a11y 영향은 확인하지 않았다.
  - 작성자의 28 모듈 회귀(3419)는 다시 돌리지 않았다. 6모듈만 표본으로 돌렸다(LF 407, CRLF 75).
  - MC-1·MC-2·M11·M15와 M17~M20·M23·M24는 다시 돌리지 않았다. 결과는 작성자 기록(`runs/mutation2-summary.json`)에 기댄다.
  - 실제 GUI 클릭, 창 모드, Windows 실장비, 실음성, 모델, 네트워크는 실행하지 않았다.
- **전제**
  - X1-TICK-FIX는 별도 검토 중이다. 여기서는 BASE로 받아들였고, X1 공개판이 달라지면 다시 고정해야 한다.
- **해석 범위**
  - 10회 반복은 한 기계·한 부하에서의 근거다. 느린 CI에서의 타이밍 여유는 보장하지 않는다.
  - probe는 검토자 시험이며 저장소에 넣지 않았다(`evidence/test_review_gpb_probe.py` `38d00b13`).

## 7. 증거(`build/gs-p01b/review-root-r1/evidence/`)

- `main-diff-base-cand.patch` `a7bb3a7a`
- `test_review_gpb_probe.py` `38d00b13`(probe 3종: M22, NOTE, Q1S 실제 손상)
- `mut.py` `5b66ca48`
- `run.sh` `6cdb8bed`(L34 메모리 미달이면 실행 거부)
- `parse_cases.py` `ed3397fd`, `case-rows.json` `e7db4eb1`
- 집계 스크립트: `junit.py`, `killed.py`, `compare_base.py`, `runs_table.py`
- `runs-table.md`
- 실행 기록: `runs/*.log`, `runs/*.xml`
