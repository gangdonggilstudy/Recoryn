"""Write build/g-p13b-d/report.md (first line verdict) with the output hash table."""

import hashlib
import json
from pathlib import Path

UNIT = Path(__file__).resolve().parent.parent
EOL = chr(10)
FILES = [
    "case-space.md",
    "work/case-space-seal.txt",
    "candidate/src/recoryn/models/artifacts.py",
    "candidate/docs/testing/g13-manual-model-cases.md",
    "work/section.md",
    "work/artifacts.diff",
    "work/cases-doc.diff",
    "work/verify.py",
    "runs/verify/summary.json",
    "checkpoint.md",
    "work/make_report.py",
]

BODY = """REVIEW_READY — G-P13b-d(G13R1-04 문서 정정 + `models/artifacts.py:37-39` 주석). 유형은 정책·설계(문서 정정) + src 주석 1파일이고, 동작 변경은 0이다. 주석은 같은 3줄 안에서 끝나 줄 수가 383으로 그대로다. 전후 `ast.dump(include_attributes=True)`·bytecode·주석을 뺀 token 열이 같고, diff는 `#` 줄 3개뿐이다. 사례 문서는 HEAD bytes 뒤에 절 하나만 덧붙였다(삭제 줄 0). 부정 대조 4개가 모두 FAIL했다. 계약 작성자(p9)가 구현했으므로 검토는 다른 세션이 한다.

# G-P13b-d 작성자 보고

## 0. 배정과 기준

| 항목 | 내용 |
| --- | --- |
| 배정 | root 배정 r57. 작성자는 rcy-claude-p9이고, G-P13b 계약 작성자다. 같은 모델 사이의 작업이다(D06 예외). 자기 최종 승인은 0이다 |
| 근거 | 계약 G-P13b r2 §3.4(`build/g-p13b-contract/r2/`), 판정 `decisions-r2.json` D13 A(R2-04 조건: 줄 수 유지, `ast.dump` 동일, diff는 `#` 줄뿐, 유형 표기) |
| 기준 | main `e76cf56` |
| 경우의 수 | `case-space.md` 봉인 `9c6bd525…`(2026-12-23T06:44:00Z). 시험 파일이 없는 단위라 검증 항목을 경우로 적었다. **순서:** 주석 후보는 봉인 몇 분 전에 썼다. 사례 문서 후보와 검증기는 봉인 뒤에 썼다(봉인 기록에 적음) |

## 1. 후보(`candidate/`, 2파일)

| 파일 | 변경 |
| --- | --- |
| `src/recoryn/models/artifacts.py` | `:37-39` 주석 3줄 → 같은 3줄(`work/artifacts.diff`). "both … ambiguous and refused"를 "either form is optional. With both, CTranslate2 uses json, ignores txt; G13 refuses both by policy: an unused file never enters the digest (G13R1-04)"로 바꿨다 |
| `docs/testing/g13-manual-model-cases.md` | 끝에 `§G-P13b-d`(3소절)를 덧붙였다(`work/cases-doc.diff`, 삭제 0) |

- **§1** vocabulary 근거 정정: `:506`의 "따라서 … 둘 중 하나만"은 SDK 근거가 아니다. 검토 `:295-298` 실측에 따르면 CT2는 json을 쓰고 txt를 무시하므로, 둘 다 있을 때의 거부는 G13 정책이다. 동작과 `VOCABULARY_AMBIGUOUS`는 그대로다.
- **§2** 외부 게이트 좁힘: `:506` 끝과 `:679`. vocabulary 읽기는 검토가 합성 가중치로 실행했으므로(`:256-258`), 남는 게이트는 실가중치 로드와 실모델 파일 목록이다.
- **§3** 주석 정정 기록과 무동작 증거를 둔다.

## 2. 검증(`work/verify.py`, `runs/verify/summary.json`)

| ID | 항목 | 결과 |
| --- | --- | --- |
| V-01 | 줄 수(`\\n` 개수) 383 = 383 | PASS |
| V-02 | 바뀐 줄 = {37, 38, 39}, 전후 모두 `#` 줄 | PASS |
| V-03 | `ast.dump(include_attributes=True)` 동일 | PASS |
| V-04 | `marshal.dumps(compile(...))` 동일(줄 표 포함) | PASS |
| V-05 | COMMENT·NL을 뺀 token 열 동일 | PASS |
| V-06 | tree 안 ruff check·format --check(`artifacts.py`) | PASS |
| V-07 | tree 안 `tests/unit/test_manual_models.py` | 818 passed(10.8초) |
| D-01 | 후보 문서 = HEAD bytes + `\\n## §G-P13b-d…` | PASS |
| D-02 | 새 절의 인용 14개가 손 표에 있고, HEAD 해당 줄에 지정 문자열이 있음 | PASS |
| D-03 | 시험이 인용하는 절(3, 4, 4.2, 6, 7, 7.1) 제목 위치가 같음 | PASS |
| D-04 | `VOCABULARY_AMBIGUOUS`가 `_artifact_io.py:322`와 X-08에 그대로 있음 | PASS |

**부정 대조(검증기가 FAIL해야 함).** 모두 지정 항목에서 FAIL했다.

| ID | 입력 | FAIL한 항목 |
| --- | --- | --- |
| N-1 | `WHISPER_VOCABULARIES` 원소 순서 바꿈 | V-02, V-03, V-04, V-05 |
| N-2 | 주석 한 줄 추가 | V-01~V-05 |
| N-3 | 문서 `:506` 한 글자 변경 | D-01, D-02 |
| N-4 | 새 절의 `:506` 인용을 `:507`로 | D-02 |

- **tree.** `git archive e76cf56` 482파일을 blob id로 대조하고 두 후보를 덮었다. TEMP는 C:이고 실행 뒤 지웠다. 실행 전 L34는 RAM 13.4 GB, commit 10.2 GB였다(최종 실행).

## 3. 사실 정정과 공개 메모

- **계약 문구 정정(작은 사실).** 계약 r2 §3.4는 `VOCABULARY_AMBIGUOUS`를 "X-08 시험과 UI 문구가 쓴다"고 적었다. 실제로는 `_artifact_io.py:322`와 X-08(`tests/unit/test_manual_models.py:1070-1076`)만 쓰고, `src/recoryn/ui`에는 0건이다. 결론(이름을 바꾸지 않음)은 같다. 사례 문서 절에는 사실대로 적었다.
- **같은 사례 문서를 쓰는 단위.** c-i(`build/g-p13b-ci/`)도 같은 문서 끝에 절을 덧붙인다. 두 후보는 각각 HEAD 위에 만들었다. 나중에 공개하는 쪽은 먼저 공개된 절 뒤에 자기 절을 그대로 붙인다(내용 변경 0, 순서만).
- **다른 문서의 뒤쪽 줄 인용.** 줄 수가 그대로라 유효하다(`gs04-provider-facts-cases.md:36`, untracked `g09a-readiness-review.md:84`).

## 4. 미검증·운영

- 실가중치 모델, 실제 CTranslate2 실행, 네트워크는 쓰지 않았다(외부 게이트).
- 시험 프로세스는 V-07 1개다. 하위 에이전트는 0이다.
- 쓰기 범위는 `build/g-p13b-d/`와 C: TEMP(삭제)뿐이다. Git, 공유 src·tests·docs, 배정표, 자동 메모리에는 쓰지 않았다.

## 5. 산출(sha256, LF)

| 파일 | bytes | sha256 |
| --- | ---: | --- |
"""


def main() -> None:
    summary = json.loads((UNIT / "runs/verify/summary.json").read_text(encoding="utf-8"))
    assert all(summary["V"].values()) and all(summary["D"].values()) and all(n["ok"] for n in summary["N"].values())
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
