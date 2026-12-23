ACCEPTABLE — OPEN S0 0 / S1 0 / S2 0 / S3 0 (R1-01~05 5/5 CLOSED, 새 발견 0)

> **root 저장 메모.** 하위 에이전트의 .md 쓰기를 하네스가 막아서, root가 반환 본문을 저장했다. 대조한 증거는 다음 셋이다.
> - `runs/ids.json` fe6df2ea…
> - `runs/head-lf/summary.json` 67f0363d…
> - `variants/variants.json` a079d91c…
>
> 판정·근거·실행 표는 반환 보고 그대로다.

# GS-P03b r2 비작성자 재확인(root 대리)

- **검토자.** rcy-claude04 root가 지정한 비작성자 하위 에이전트다. 작성자 rcy-claude-p9가 아니다.
- **기준.** main `e76cf56`(HEAD 확인). 미추적 문서 4개는 시작 snapshot과 같았고, 검토 뒤에도 같다.
- **입력.**
  - r1 검토 `23581bde…`, 판정 `decisions-r1.json` `c61cad2c…`
  - 작성자 r2 `r2/report.md` `6f30af9a…`(REVIEW_READY), `r2/response.md` `49bca21d…`
  - r2 후보: e2e `db8cfbf1…`, ui `6f6c3d4e…`, 문서 `4e26d8bd…`(모두 CR 0)
  - 계약 r4 `case-ids.json` `6909ff5d…`
- **쓰기 범위.** `build/gs-p03b/review-root-r2/`(scripts, variants, runs)에만 썼다. 다음은 모두 0이다.
  - 저장소 쓰기, Git 쓰기
  - herdr, 네트워크, 자동 메모리, Workflow, 하위 에이전트
  - TEMP와 실행 tree는 지웠다.

## 1. 결론

- r1의 S3 5건이 모두 닫혔다.
- r1 → r2 diff는 다섯 수정과 문서 주석뿐이다. 제품 파일 변경은 0이다.
- e76cf56에 r2를 덮은 tree에서 LF 52/52, CRLF 52/52다. 수집 ID는 계약 b 52와 같다.
- 강화된 단언이 실제로 결함을 잡는지 실행으로 확인했다.
  - R1-02: mkdir-first 변이 MB-05m을 r2는 RE-04로 KILLED했다. UNC 실 접근은 0이었다. 같은 변이가 r1에서는 SURVIVED였고, 실제 `os.mkdir('\\srv\share\out')`까지 갔다. 이 호출은 audit hook이 syscall 전에 막았다.
  - R1-01: stderr 누출 probe 2종을 r2에 돌리면 RE 5행(RE-01·03·04·05·06)이 FAIL한다. 같은 경로 probe를 r1에 돌리면 52/52 PASS다.
- MB-04는 RE-06에서, MB-07은 RE-05에서 KILLED다.

## 2. R1 항목별 판정

| ID | 판정 | 근거(r2 후보 줄) |
| --- | --- | --- |
| GP03B-R1-01 | **CLOSED** | e2e `:43-48` `run()`이 `(code, out, err)`를 돌려준다. `:80` `clean(text, *paths)`가 있다. 행별 점검 경로: RE-01 `:218` root·target, RE-03 `:236`, RE-04 `:244`·`:276` root·UNC, RE-05 `:288`·`:293` root·target·link·given, RE-06 `:307` root·empty |
| GP03B-R1-02 | **CLOSED** | e2e `:271` `os.mkdir`을 guard로 감쌌고, `:275`에서 `touched == []`를 단언한다. Python 3.13의 `Path.mkdir`은 `os.mkdir`을 거친다(`pathlib/_local.py:722`). resolve 경로는 문서 `:131` G-P10 메모에 적혀 있다 |
| GP03B-R1-03 | **CLOSED** | (a) ui `:90-91`에 `before`와 `assert before`, `:110`에 전후 비교가 있다. (b) e2e `:184-185`가 `media(root) == {}`를 단언하고 공허한 이유를 문서 `:76`에 적었다. (c) e2e `:213`에 `assert before`가 있다 |
| GP03B-R1-04 | **CLOSED** | 문서 `:101`에 482·484·485가 있다. 실행으로 확인했다(ls-tree 482, archive 482, 시험 2개를 덮은 tree 484) |
| GP03B-R1-05 | **CLOSED** | ui `:27` `pytestmark = pytest.mark.ui`. `pyproject.toml:58`에 등록돼 있고, `--strict-markers`에서도 수집·통과했다 |

**r1 → r2 diff 범위.**
- e2e: 8 hunk, 모두 R1-01·02·03에 해당한다.
- ui: 4 hunk(R1-03a, R1-05).
- 문서: r2 주석과 §4·§6·§7 수정.
- 행 수, ID, 범위 밖 변경은 0이다.

## 3. 실행

**실행 방식.**
- 실행기는 작성자와 무관하게 새로 썼다(`scripts/run.py` `00817a74…`).
- tree는 archive 482 member를 blob id로 대조해 만들었다. LF는 autocrlf=false, CRLF는 autocrlf=true(CRLF 419파일)다.
- pytest는 audit hook 안에서 in-process로 돌렸다. UNC 경로의 open·mkdir 등은 syscall 전에 막았고, socket 사건은 기록만 했다.
- `recoryn.cli`는 tree 안 `src`에서 import됐다. 시험 프로세스는 항상 1개였다.

| # | label | 후보 | cli.py | 직전 RAM / commit 여유(GB) | 결과 | 실패 행 | UNC 사건 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | head-lf | r2 | HEAD `67e538bb…` | 14.56 / 10.48 | **52 passed**. ruff PASS | — | 0 |
| 2 | head-crlf | r2 | HEAD(CRLF) | 14.49 / 10.49 | **52 passed** | — | 0 |
| 3 | m-MB-05m-r2 | r2 | MB-05m `e08b6f1e…` | 14.34 / 10.63 | **KILLED** | RE-04 | 0 |
| 4 | m-MB-05m-r1 | **r1** | MB-05m | 14.49 / 10.65 | 52 passed, **SURVIVED** | — | `os.mkdir('\\srv\share\out')` 1건(hook이 막음) |
| 5 | m-MB-04 | r2 | MB-04 `abceeff2…` | 14.43 / 10.74 | **KILLED** | RE-06 | 0 |
| 6 | m-MB-07 | r2 | MB-07 `49fef8a0…` | 14.82 / 10.86 | **KILLED** | RE-05 | 0 |
| 7 | p-PATH-r2 | r2 | P-PATH `aa890f86…` | 14.80 / 11.06 | 5 failed | RE-01·03·04·05·06 | 0 |
| 8 | p-PATH-r1 | **r1** | P-PATH | 15.00 / 11.36 | 52 passed(누출을 못 잡음) | — | 0 |
| 9 | p-ROOT-r2 | r2 | P-ROOT `eeaa15d6…` | 14.89 / 11.27 | 5 failed | RE-01·03·04·05·06 | 0 |

- 9회 모두 52행을 수집했고 계약과 같다. socket 사건은 매번 gethostname 1건뿐이다.
- 첫 head-lf 시도는 INTERNALERROR였다. 원인은 hook이 `\\.\nul`을 UNC로 잘못 본 것이다. hook을 고쳐 다시 돌렸다. 제품이나 후보의 실패가 아니다.
- CE·CR 행과 RE-02는 두 probe에서 PASS했다. RE-02에는 계약상 출력 점검 기대가 없으므로 결함이 아니다.

## 4. 세지 않은 관찰

- **N1.** `clean()`은 str 원문과 JSON escape 형태만 본다. G-P10이 경로 표기를 바꾸면 검사할 형태를 늘려야 한다.
- **N2.** RE-05의 `given`은 접두 `link`와 겹친다. 해는 없다.
- **N3.** RE-04의 `touched == []`는 제품이 except 범위를 넓힐 때를 대비한 이중 단언이다.
- **N4.** 작성자 tree는 485파일, 검토자 tree는 484파일이다. 실행 결과는 같다.
- **N5.** 작성자는 CRLF를 .py만 변환했고, 검토자는 autocrlf archive를 썼다. 둘 다 52/52다.

## 5. 미검증·한계

- 다음은 실행하지 않았다.
  - Python 3.11
  - 실제 GUI와 실장비
  - 원격 CI
  - 전체 suite와 coverage
  - 관련 6모듈 재실행
  - 원래 MB-05와 MB-01·02(작성자 기록으로 확인)
- 네트워크 0의 근거는 audit 사건, hook, spy다. OS 수준 패킷은 보지 않았다.
- RE oracle은 관계 oracle이다.

## 6. D06 예외

같은 모델 세션 사이의 비작성자 검토다. 작성자의 자기 승인은 0이다. 최종 판정과 통합은 root가 한다. 두 시험 파일은 한 commit으로 공개한다.
