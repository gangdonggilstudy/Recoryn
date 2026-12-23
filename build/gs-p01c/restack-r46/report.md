REVIEW_READY: GS-P01c 재적층(root r46·decisions-r4). G-P12c r2b 위에서 후보 3파일 bytes 그대로 GS-P01c 70 + G-P12c 47 = 117/117(LF·CRLF), BASE 70 FAIL, 필수 변이 11개 실패 행이 이전 실측과 11/11 같음, 관련 34 모듈 LF·CRLF 각 4,363/4,363. 자기 최종 승인 아님

# GS-P01c 재적층 보고(rcy-claude-p8)

- **원래 보고:** `build/gs-p01c/report.md` `a3a7bc81…`(REVIEW_READY). 당시 BASE는 2b8275a + X1 r2 + GS-P01b r3였다.
- **이 보고:** 공개 순서를 바뀐 BASE 위에서 다시 확인한 결과다.

## 새 stack

| 층 | 파일 |
|---|---|
| main | `e76cf56` |
| X1-TICK-FIX r2 후보 | main.py `03105b52…`(GS-P01b가 덮음), test_x1 `1871ed6f…`, 문서 `0273bf25…` |
| GS-P01b r3c 후보 | main.py `89feac97…`, test_gsp01b `cc50dae2…`, test_track_health `7517453b…`, 문서 `b5c14216…` |
| G-P12c r2 content + r2b | content.py `3cd3ef3e…`, 시험 `4845e885…`, 문서 `ef66b933…` |
| GS-P01c 후보(bytes 그대로) | main.py `d6e301c6…`, 시험 `2b8c4ef3…`, 문서 `6ff979b4…` |

- 조립: `work/build_trees_r2b.sh`. 첫 r2 기준 조립은 `work/build_trees.sh`다.
- 실행기: `work/run.sh`. 기록은 `runs/`다.

**GS-P01c 후보를 다시 만들 필요가 없는 이유:**
- GS-P01c main.py의 BASE는 b main.py `89feac97…`이고, 이 파일은 2b8275a와 e76cf56에서 같다. e76cf56은 main.py·content.py·track_health를 바꾸지 않았다.
- G-P12c r2·r2b는 content.py, 자체 시험, g12 문서만 바꾼다. GS-P01c 파일과 겹치지 않는다.
- e76cf56에서 `tests/ui/test_secret_lifetime_ui.py`가 바뀌었다(GS-P01a). 이 모듈은 GS-P01c가 `library.delete_session` 호출 형태를 지켜야 하는 대상이라 회귀 목록에 넣었다.

## 게이트(모두 이 세션 실행)

| 항목 | 결과 | 기록 |
|---|---|---|
| GS-P01c + G-P12c 모듈 LF | 117/117 | `c2-cand-lf`(r2b 위), `c-cand-lf-1`(r2 위) |
| 같은 두 모듈 CRLF(src·tests .py LF 전용 0) | 117/117 | `c2-cand-crlf` |
| GS-P01c BASE(새 stack + GS-P01c 시험만) | 70 FAIL | `c2-base-lf`, `c-base-lf-1` |
| 필수 변이 11(`../work/mutants_c.py`) | R05b 2, R05d 2, MO-1 26, MO-2 66, MO-3 66, MO-4 7, MO-5 12, MO-7 8, MO-8 4, MG10 31, MG11 3. **실패 행 집합이 이전 실측(`../work/mutation-c-summary.json`)과 11/11 같다**. RESTORE hash는 후보와 같다 | `c-mut-*` |
| 관련 34 모듈 LF | 4,363/4,363(515초) | `reg2-lf` |
| 관련 34 모듈 CRLF | 4,363/4,363(526초) | `reg2-crlf` |

**34 모듈 구성:** G-P12c r2 회귀 33 모듈(GS-P01c 원래 28 + basis_a11y_case_space + claim_basis + basis_publication + GS-P01a + G-P12c 시험)에 GS-P01c 시험을 더했다. 목록은 `work/reg-modules.txt` `dca8a5a1…`다.

**변이를 r2 stack에서 돌린 것:**
- 변이 실행은 G-P12c r2b 전, r2 시험 stack(`build_trees.sh`)에서 했다.
- 변이는 main.py만 바꾸고 GS-P01c 시험 모듈만 실행한다. r2b가 바꾼 것은 G-P12c 시험 파일뿐이므로 결과는 그대로 유효하다.

## 실행 경위

- 첫 회귀 `reg-lf`(r2 stack)는 G-P12c HEAVY 승인 직후 HEAVY 우선으로 멈췄다. TaskStop을 했고, 남은 내 pytest 프로세스 2개를 확인한 뒤 종료했다. 결과는 없고 로그에 "중단(HEAVY 우선)"을 적었다.
- 그 뒤 decisions-r4(G-P12c r2b)가 나와서, 회귀는 r2b 위 tree에서 `reg2-*`로 다시 돌렸다.

## 미검증·잔여

- HEAVY a11y 1,254는 GS-P01c 원래 보고에서 요청한 상태다. GS-P01c는 새 QLabel(접근성 이름 `작업 결과`)을 더하므로 대상이다.
  - G-P12c r2 HEAVY의 a11y 실행 tree에는 GS-P01c main.py가 없었다.
  - 따라서 GS-P01c를 포함한 a11y 1,254는 아직 실행되지 않았다. **HEAVY 요청을 유지한다.**
- GS-P01c 원래 보고의 잔여는 그대로다. `_deletion_failure_code` 중복, 실제 timer 행 관측 근거, DEF-GS01-R9S 결정, MO-6a 생존이다.
- 정리: `run/` 사본은 이 보고 뒤 지운다.
