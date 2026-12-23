"""G-P16b-1 (pA author): build the self-contained section 11 of the g16 case document from
the sealed case-space (R3-06) plus the implementation results file, into the candidate.

usage: python -I make_doc.py   (reads case-space.md, doc-results.md; writes candidate doc)
"""

import hashlib
import re
from pathlib import Path

STAGE = Path("D:/project/Recoryn/build/g-p16b-1")
DOC = STAGE / "candidate/docs/testing/g16-device-policy-cases.md"
BASE_DOC_SHA = "c80c0f733919aea5"  # the 8e4e533 document (LF)
MARK = "\n## 11. G-P16b-1"
STATUS = (
    "G-P16b-1(G16R-01~04 단위 1: 읽기 상한 재시도, 미관측 저장 CONFLICT, 위치 자리 판정, "
    "훑기·확정 상태기계와 재조회 API)의 자기완결 경우의 수와 구현 결과는 §11이다. "
    "비작성자 검토 대기이며, 단위 2(main.py 배선)는 아직 없다."
)

HEAD = """
## 11. G-P16b-1 — 정책 저장 읽기 재시도·미관측 저장·위치 판정·훑기와 확정(구현, 단위 1)

- **상태:** 구현 작성 rcy-claude-pa(구현 작성자)이고, 비작성자 검토를 기다린다. 계약 작성자는 rcy-claude-pb다.
- **기준:** main `8e4e533`. G16 기존 분모는 636이다.
- **근거:** 계약 r3(contract `8dceda0e…`, cases `6f9fe2a5…`), root 판정 decisions-r1~r4, 비작성자 재확인 R3(ACCEPTABLE S3 6).
  - decisions-r4의 조건은 구속력이 있으며 모두 반영했다(§11.1.9).
- **자기완결(R3-06):** 계약과 사례 문서 r2·r3는 `build/`(버전 관리 밖)에 있다. 그래서 이 절은 구현에 필요한 표와 정의를 모두 옮겨 적는다. 단위 2의 예정 범위도 §11.10에 옮겼다.
- **봉인:** 이 절의 11.1~11.11은 코드보다 먼저 쓴 경우의 수 봉인본(sha256 `{seal}`)과 본문이 같다. 절 번호만 11.x로 바꿨다. 구현 결과는 §11.12다.
- **원칙:** 기대는 손 리터럴·손 표·fake 계수·raw bytes로 둔다. 제품의 `status_text`·`classify`·label·serializer로 기대를 계산하지 않는다. revision 기대는 시험 안에서 `hashlib.sha256(bytes).hexdigest() + ":" + str(len(bytes))`로 따로 계산한다.
"""


def main() -> None:
    seal = (STAGE / "case-space.md").read_bytes()
    text = seal.decode("utf8")
    body = text[text.index("\n## 1. ") :]
    assert body.count("§2.3 회귀 목록") == 1  # the contract's section, not this document's
    body = body.replace("§2.3 회귀 목록", "계약 cases r3 \x00 회귀 목록")
    body = re.sub(r"§(\d+(?:\.\d+)*)", r"§11.\1", body)
    body = body.replace("\x00", "§2.3")
    body = re.sub(r"(?m)^### (\d+)\.(\d+) ", r"#### 11.\1.\2 ", body)
    body = re.sub(r"(?m)^## (\d+)\. ", r"### 11.\1 ", body)
    results = (STAGE / "doc-results.md").read_text("utf8").strip("\n")
    doc = DOC.read_text("utf8")
    if MARK in doc:
        doc = doc[: doc.index(MARK)]
    else:
        assert hashlib.sha256(doc.encode("utf8")).hexdigest()[:16] == BASE_DOC_SHA
        lines = doc.split("\n")
        assert lines[2].startswith("상태: **구현 완료 — G16")
        lines.insert(3, "")
        lines.insert(4, STATUS)
        doc = "\n".join(lines)
    head = HEAD.replace("{seal}", hashlib.sha256(seal).hexdigest())
    doc = doc.rstrip("\n") + "\n" + head + body.rstrip("\n") + "\n\n" + results + "\n"
    DOC.write_text(doc, "utf8", newline="\n")
    print(len(doc.splitlines()), hashlib.sha256(doc.encode("utf8")).hexdigest()[:16])


if __name__ == "__main__":
    main()
