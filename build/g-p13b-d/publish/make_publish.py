"""G-P13b-d and G-P13b-c-i publish packages (root assembles; author p9; review p8). d stacked on G11b 8a11ecf, c-i stacked on d."""
import hashlib
import json
import sys
from pathlib import Path

REPO = Path("D:/project/Recoryn")
sha = lambda b: hashlib.sha256(b).hexdigest()
which = sys.argv[1]
contract = (REPO / "build/g-p13b-contract/r2/contract.md").read_bytes()
dec2 = (REPO / "build/g-p13b-contract/decisions-r2.json").read_bytes()
if which == "d":
    UNIT = REPO / "build/g-p13b-d"; PARENT = "8a11ecf1c45e804c5082c29add30bee4d969d938"; branch = "task/g-p13b-d-publish-r2"
    rev = (UNIT / "review-p8-r1.md").read_bytes(); author = (UNIT / "report.md").read_bytes()
    files_src = {"src/recoryn/models/artifacts.py": UNIT / "candidate/src/recoryn/models/artifacts.py",
                 "docs/testing/g13-manual-model-cases.md": UNIT / "candidate/docs/testing/g13-manual-model-cases.md"}
    review_path = "docs/reviews/g-p13b-d-review.md"
    title = "G-P13b-d 수동 모델 문서·주석 정정(G13R1-04) 검토"
    body = ("G-P13b 계약 r2의 단위 d다. G13R1-04가 지적한 두 가지를 바로잡는다. 하나는 사례 문서의 vocabulary 정책 서술(\"둘 중 하나만\", \"NOT_RUN\")이고, 다른 하나는 `src/recoryn/models/artifacts.py:37-39` 주석이다. 주석은 같은 3줄 안에서만 고쳤다. 판정 D13 A의 조건 네 가지를 작성자와 검토자가 모두 독립 재현했다(검토 S3-2 반영).\n"
            "- 37-39행 줄 수 유지(파일 383줄)\n- 전후 `ast.dump` 동일(bytecode와 주석을 뺀 token 열도 같음을 더 확인함)\n- diff는 `#` 줄 3개뿐\n- 단위 유형 표기: 정책·설계(문서 정정) + src 주석 1파일\n"
            "사례 문서는 HEAD bytes 뒤에 절 하나만 덧붙였다(삭제 0). 동작은 바뀌지 않았다. 두 vocabulary 파일이 함께 있으면 여전히 `CAPABILITY_UNSUPPORTED/VOCABULARY_AMBIGUOUS`로 거부한다. 바로잡은 것은 거부의 근거다. SDK 요구가 아니라 G13 정책이며, CTranslate2는 json을 쓰고 txt는 무시한다(검토 S3-1 반영).")
    message = ("docs: correct the reason for refusing both vocabulary files\n\n"
               "The case document and the artifacts module comment said a folder\n"
               "holding both vocabulary forms is ambiguous, as if the SDK required one.\n"
               "Correct the reason: either form is optional and, with both, CTranslate2\n"
               "uses vocabulary.json and ignores vocabulary.txt. G13 still refuses both\n"
               "by policy so an unused file never enters the digest; behavior is\n"
               "unchanged. The comment stays on the same three lines and the module's\n"
               "syntax tree is unchanged. Record the independent review in\n"
               "docs/reviews/g-p13b-d-review.md.\n")
else:
    UNIT = REPO / "build/g-p13b-ci"; PARENT = sys.argv[2]; branch = "task/g-p13b-ci-publish-r2"
    rev = (UNIT / "review-p8-r1.md").read_bytes(); author = (UNIT / "report.md").read_bytes()
    files_src = {"tests/unit/test_g13b_guard_identity.py": UNIT / "candidate/tests/unit/test_g13b_guard_identity.py",
                 "docs/testing/g13-manual-model-cases.md": UNIT / "publish/compose/g13-manual-model-cases.md"}
    review_path = "docs/reviews/g-p13b-ci-review.md"
    title = "G-P13b-c-i 수동 모델 guard identity 시험(G13R-09 (i)) 검토"
    body = ("G-P13b 계약 r2의 단위 c-i다. 제품 코드는 바꾸지 않고 시험만 둔다. 새 `tests/unit/test_g13b_guard_identity.py` 2행은 첫 파일 guard 직전에 bundle을 바꾸고, guard identity 검사가 그 변경을 거부하는지 확인한다.\n"
            "- G13B-I-01: bundle 밖 hardlink alias\n- G13B-I-02: junction 교체\n"
            "HEAD에서 LF·CRLF 모두 PASS이고, 필수 변이 MX1을 2/2 KILLED로 잡는다.\n"
            "사례 문서는 앞 단위 d의 절 뒤에 이 단위의 절을 그대로 덧붙였다. 오케스트레이터는 두 절을 기계적으로 이어 붙였고, 각 절은 원 후보와 바이트가 같다.")
    message = ("test: pin the manual model guard identity checks\n\n"
               "Add two rows that swap the bundle right before the first file guard:\n"
               "a hard-link alias outside the bundle and a junction replacement. Both\n"
               "are refused by the guard identity check. No product code changes.\n"
               "Record the cases in docs/testing/g13-manual-model-cases.md and the\n"
               "independent review in docs/reviews/g-p13b-ci-review.md.\n")
OUT = UNIT / "publish"
assert b"\r" not in rev and rev.endswith(b"\n")
for rel, src in files_src.items():
    b = src.read_bytes(); assert b"\r" not in b and b.endswith(b"\n"), rel
header = (f"# {title}\n\n{body}\n\n"
          "이 문서는 비작성자 검토 R1(rcy-claude-p8)을 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. "
          "작성자는 rcy-claude-p9다. p9는 G-P13b 계약의 작성자이기도 하며, 검토자는 작성자와 다른 세션이다. 모두 Claude이므로 D06 예외다. 인간 전문가나 실장비 검증을 대체하지 않는다.\n\n"
          f"- R1 원문: 원 파일 `{(UNIT / 'review-p8-r1.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(rev)}`. ACCEPTABLE, 열린 발견 0.\n"
          f"- 작성자 증거: `{(UNIT / 'report.md').relative_to(REPO).as_posix()}`, raw SHA256 `{sha(author)}`.\n"
          f"- 계약과 판정: `build/g-p13b-contract/r2/contract.md` `{sha(contract)}`, `build/g-p13b-contract/decisions-r2.json` `{sha(dec2)}`.\n"
          "- 공개 파일(이 commit, LF SHA256):\n"
          + "".join(f"  - {rel} `{sha(src.read_bytes())}`\n" for rel, src in files_src.items())
          + "\n## 검토 R1 원문\n\n")
review = header.encode("utf8") + rev
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
rp = OUT / "candidate" / review_path; rp.write_bytes(review)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
files = {rel: src.relative_to(REPO).as_posix() for rel, src in files_src.items()}
files[review_path] = rp.relative_to(REPO).as_posix()
(OUT / "publish-spec.json").write_text(json.dumps({"branch": branch, "parent": PARENT, "message_file": (OUT / "message.txt").relative_to(REPO).as_posix(), "files": files}, indent=2) + "\n", "utf8")
print(which, "files", len(files), "review", len(review), sha(review)[:12])
