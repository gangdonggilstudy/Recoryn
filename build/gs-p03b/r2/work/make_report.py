"""Write build/gs-p03b/r2/report.md (first line verdict) with the output hash table."""

import hashlib
from pathlib import Path

R2 = Path(__file__).resolve().parent.parent
FILES = [
    "candidate/tests/e2e/test_gsp03b_cli_output.py",
    "candidate/tests/ui/test_gsp03b_output_ui.py",
    "candidate/docs/testing/gs-p03b-cli-output-cases.md",
    "response.md",
    "checkpoint.md",
    "work/run_tests.py",
    "work/run_static.py",
    "work/make_report.py",
]
INPUTS = ["../review-root-r1/report.md", "../decisions-r1.json", "../report.md"]
EOL = chr(10)

BODY = """REVIEW_READY — GS-P03b r2(시험만, 제품 변경 0). 비작성자 검토 r1(ACCEPTABLE S3 5)의 R1-01~05를 판정 `decisions-r1.json`대로 반영했다. HEAD `e76cf56` LF·CRLF 52/52, 수집 ID = 계약 b 52, MB-04·05·07 KILLED(같은 bytes에서 MB-01·02도 KILLED), 관련 6모듈 LF 110/110, tree 안 ruff PASS. 재확인은 root 하위 에이전트가 한다.

# GS-P03b r2 작성자 보고

## 0. 배정

| 항목 | 내용 |
| --- | --- |
| 배정 | root 대기 입력(우선). 작성자는 rcy-claude-p9다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 입력 | 검토 `../review-root-r1/report.md`, 판정 `../decisions-r1.json`, r1 보고 `../report.md`(hash는 §4) |
| 산출 | `candidate/`(시험 2, 사례 문서 1), `response.md`, 이 보고서, `runs/`, `work/` |
| G-P13b r2 | 이 입력보다 먼저 DRAFT_READY(`build/g-p13b-contract/r2/report.md` `dfbbc75f…`)로 끝났다. 멈출 작업은 없었다 |

## 1. 바뀐 것(항목별 대응은 response.md)

- **R1-01.** `run()`이 `(code, out, err)`를 돌려준다. RE 행은 `out + err`를 root·대상·사용자 지정 경로로 점검한다. RE-04는 UNC 문자열, RE-05는 `link`·`link/out`까지 본다.
- **R1-02.** RE-04는 `os.mkdir`도 같은 spy로 막고 `touched == []`를 단언한다.
- **R1-03.**
  - RE-02는 원본 미디어를 전후로 비교한다(전 값이 비지 않음도 단언).
  - CE-DELETE 5행은 `media(root) == {}`를 단언한다. 공허한 이유는 사례 문서 §4에 적었다.
  - RE-01은 `assert before`를 단언한다.
- **R1-04.** 사례 문서 §6의 파일 수를 고쳤다(archive 482, tree 484, 이 문서까지 485). 실행기가 두 수를 따로 기록한다.
- **R1-05.** UI 모듈에 `pytestmark = pytest.mark.ui`를 넣었다.
- **사례 문서 §7.** G-P10 교차 메모(UNC spy와 `Path.resolve()` 경로)를 더했다.
- **그대로인 것.** 행 수, ID, 제품, 필수 변이 정의(`../work/mutants/`)는 r1과 같다.

## 2. 게이트(r2 최종 bytes)

| 게이트 | 결과 |
| --- | --- |
| HEAD 52행 | LF 52/52(7.0초, `runs/g-new-lf`), CRLF 52/52(6.6초, `runs/g-new-crlf`). skip 0 |
| 수집 ID | 계약 r4 `case-ids.json`의 b 52개와 같다(LF·CRLF 모두 초과·누락 0) |
| 필수 변이 | MB-04 → RE-06, MB-05 → RE-04, MB-07 → RE-05. 모두 KILLED 1행이다. 같은 bytes에서 MB-01 → CR-03, MB-02 → CE 40행도 KILLED다 |
| 관련 기존 6모듈 | LF 110/110(29.4초) |
| 정적(tree 안) | ruff check PASS, ruff format --check PASS(대상 hash가 최종 시험과 같음) |

- **tree.** archive 482파일을 blob id로 대조했다. 실행 tree는 485파일이다(시험 2 + 사례 문서 1).
- **사례 문서.** 게이트 뒤에 §6 수치를 채웠다. 실행에는 쓰이지 않는 문서다.
- **실행 방식.** 시험 프로세스는 1개씩 순차로 돌렸다. 각 실행 직전에 실행기 안에서 L34를 확인했다. 최저값은 RAM 9.4 GB, commit 5.6 GB였다. HEAVY는 요청하지 않았다(판정 N3: 가벼운 실행으로 수락). TEMP 잔여는 0이다.

## 3. 미검증·한계

- 실제 GUI 클릭, Windows 실장비 audio device, Python 3.11, 원격 CI는 돌리지 않았다.
- 관련 6모듈 CRLF는 r1에서 110/110이다. r2는 신규 두 모듈만 바뀌어 다시 돌리지 않았다.
- 공개는 두 시험 파일을 한 commit에 넣는다(판정 `publish`, N1).
- 쓰기 범위는 `build/gs-p03b/r2/`와 C: TEMP(실행 뒤 삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다. 하위 에이전트는 0이다.

## 4. 입력·산출(sha256, LF)

| 입력 | sha256 |
| --- | --- |
{inputs}

| 산출 | bytes | sha256 |
| --- | ---: | --- |
"""


def main() -> None:
    inputs = EOL.join(f"| `{n}` | `{hashlib.sha256((R2 / n).read_bytes()).hexdigest()}` |" for n in INPUTS)
    rows = []
    for name in FILES:
        data = (R2 / name).read_bytes()
        assert chr(13).encode() not in data, name
        rows.append(f"| `{name}` | {len(data)} | `{hashlib.sha256(data).hexdigest()}` |")
    text = BODY.replace("{inputs}", inputs) + EOL.join(rows) + EOL
    (R2 / "report.md").write_bytes(text.encode("utf-8"))
    print(hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
