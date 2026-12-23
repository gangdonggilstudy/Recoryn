"""Write build/g-p13b-ci/report.md (first line verdict) with the output hash table."""

import hashlib
import json
from pathlib import Path

UNIT = Path(__file__).resolve().parent.parent
EOL = chr(10)
FILES = [
    "case-space.md",
    "work/case-space-seal.txt",
    "candidate/tests/unit/test_g13b_guard_identity.py",
    "candidate/docs/testing/g13-manual-model-cases.md",
    "work/section.md",
    "work/cases-doc.diff",
    "work/run_tests.py",
    "work/run_static.py",
    "work/make_mutants.py",
    "work/mutants/mutants.json",
    "checkpoint.md",
    "work/make_report.py",
]

BODY = """REVIEW_READY — G-P13b-c-i(guard identity, 시험만, 제품 변경 0). 신규 `tests/unit/test_g13b_guard_identity.py` 2행(G13B-I-01 hardlink, G13B-I-02 junction)이 HEAD `e76cf56`에서 LF·CRLF 모두 PASS다(`test_manual_models.py`와 같은 프로세스 820/820). 필수 변이 MX1은 2/2 KILLED다. tree 안 ruff는 PASS다. 계약 작성자(p9)가 구현했으므로 검토는 다른 세션이 한다.

# G-P13b-c-i 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 배정 r57. 작성자는 rcy-claude-p9이고, G-P13b 계약 작성자다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 근거 | 계약 G-P13b r2 §3.3·cases c-i(`build/g-p13b-contract/r2/`), 판정 `decisions-r2.json`(계약 수락) |
| 기준 | main `e76cf56` |
| 경우의 수 | `case-space.md`를 코드보다 먼저 봉인했다(`e908d079…`, 2026-12-23T06:41:51Z, 후보 없음). Ω 8 → F 7 → E 2, 축약 근거는 §2에 있다 |

## 1. 후보(`candidate/`, 2파일)

| 파일 | 내용 |
| --- | --- |
| 신규 `tests/unit/test_g13b_guard_identity.py` | `Hook(ArtifactIo)`가 첫 파일 guard 직전에 한 번 바꾼다(X-20·X-22 seam). I-01은 bundle 밖 `os.link` alias, I-02는 `os.replace` + `_winapi.CreateJunction`이다. `freeze(..., io=Hook(...))`를 직접 부른다. helper(`FILES`·`write`·`confirm`)는 `tests/unit/test_manual_models.py`에서 import한다 |
| `docs/testing/g13-manual-model-cases.md` | 끝에 `§G-P13b-c-i`를 덧붙였다(`work/cases-doc.diff`, 삭제 0) |

**손 oracle.** 두 행 모두 다음을 단언한다.
- code `"MODEL_CHECKSUM_MISMATCH"`, `detail == "GUARD_IDENTITY"`
- bundle 부모가 비고, 원본 모델 bytes가 그대로다
- I-01: alias는 시험 소유로 남는다(link 수 1, 원래 bytes)
- I-02: 옮긴 폴더에 파일이 남지 않는다
- 잔여물(alias·junction·옮긴 폴더)은 `finally`에서 지운다

## 2. 게이트(실행기 `work/run_tests.py`, 기록 `runs/<label>/`)

| 게이트 | 결과 |
| --- | --- |
| HEAD LF: 신규 2행 + `tests/unit/test_manual_models.py`(한 프로세스) | 820/820(11.1초, `g-lf`). 신규 2행 PASS, skip 0 |
| HEAD CRLF: 같은 묶음 | 820/820(10.9초, `g-crlf`) |
| 수집 ID | `G13B-I-01`, `G13B-I-02`(계약 cases c-i와 같음) |
| MX1(`_artifact_io.py:200-206` 제거, `work/mutants/MX1.py` `6061d09a…`) | 2/2 KILLED(`m-MX1`). 두 행 모두 `assert 'CAPABILITY_UNSUPPORTED' == 'MODEL_CHECKSUM_MISMATCH'`로 실패했다 |
| 정적(tree 안) | ruff check PASS, ruff format --check PASS |

- **MX1 아래 실패 모양.** guard가 통과한 뒤 `_verify_bundle` → `hash_file` → `local_path` → `check_path`가 hardlink·junction 조상을 `PATH_LINK`(`CAPABILITY_UNSUPPORTED`)로 거부한다. case-space §4의 예상과 같다. 다중 방어가 같은 창을 닫는다는 FIX1 F6의 서술과도 맞는다. 이제 guard 자신의 거부가 시험된다.
- **tree.** `git archive e76cf56` 482파일을 blob id로 대조하고 신규 시험 1파일을 덮었다(483). 사례 문서 후보는 게이트 뒤에 썼다(실행에 쓰이지 않음).
- **실행 방식.** 시험 프로세스는 1개씩 순차로 돌렸다. 실행 전 L34 최저값은 RAM 14.3 GB, commit 10.5 GB였다. TEMP 잔여는 0이다. HEAVY는 요청하지 않았다(2행, 각 약 2초).

## 3. 미검증·공개 메모

- **축약한 분기.** volume·index 항 단독 변이(결정적 트리거 없음, D11 A 관찰)와 파일 symlink(권한 필요)는 확인하지 않았다. Windows 밖 플랫폼도 확인하지 않았다(`guard`가 `GUARD_UNSUPPORTED`).
- **같은 사례 문서를 쓰는 단위.** 단위 d(`build/g-p13b-d/`)도 같은 문서 끝에 절을 덧붙인다. 두 후보는 각각 HEAD 위에 만들었다. 나중에 공개하는 쪽은 먼저 공개된 절 뒤에 자기 절을 그대로 붙인다(내용 변경 0).
- **Windows 전용.** 모듈이 `_winapi`를 최상위에서 import한다. CI는 windows-latest다.
- **쓰기 범위.** `build/g-p13b-ci/`와 C: TEMP(삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다. 하위 에이전트는 0이다.

## 4. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
"""


def main() -> None:
    for label in ("g-lf", "g-crlf"):
        assert json.loads((UNIT / "runs" / label / "summary.json").read_text(encoding="utf-8"))["returncode"] == 0
    assert json.loads((UNIT / "runs/m-MX1/summary.json").read_text(encoding="utf-8"))["returncode"] == 1
    rows = []
    for name in FILES:
        data = (UNIT / name).read_bytes()
        assert chr(13).encode() not in data, name
        rows.append(f"| `{name}` | {len(data)} | `{hashlib.sha256(data).hexdigest()}` |")
    text = BODY + EOL.join(rows) + EOL
    (UNIT / "report.md").write_bytes(text.encode("utf-8"))
    print(hashlib.sha256(text.encode("utf-8")).hexdigest())


if __name__ == "__main__":
    main()
