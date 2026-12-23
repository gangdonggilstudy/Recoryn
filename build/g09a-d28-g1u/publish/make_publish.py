"""G09a-D28-G1U publish package (root assembles; scope p8, implementation pB, review p9). Stacked on OBS1-FIX 6a69f8c."""
import hashlib
import json
from pathlib import Path

REPO = Path("D:/project/Recoryn")
UNIT = REPO / "build/g09a-d28-g1u"
OUT = UNIT / "publish"
PARENT = "2b8275a46e92039b36b14e98f0fac2970866df61"
sha = lambda b: hashlib.sha256(b).hexdigest()

r1 = (UNIT / "review-p9-r1/report.md").read_bytes()
r2 = (UNIT / "review-p9-r2/report.md").read_bytes()
author = (UNIT / "impl/r5/report.md").read_bytes()
seal = (UNIT / "am0-seal.json").read_bytes()
for b in (r1, r2):
    assert b"\r" not in b and b.endswith(b"\n")
spec = json.loads((UNIT / "gate/r5/spec.json").read_text("utf8"))
files = dict(spec["files"])
for rel, src in files.items():
    assert b"\r" not in (REPO / src).read_bytes(), rel

header = f"""# G09a-D28 구 consent G1U 투영 확장 검토

규범의 G1U는 무타입 8열(앞 3열 PK) `security_grants`와 execution/sessions/local-endpoints로 이뤄진다. 실제 30703fe 파일 C04(U, user_version 0)·C05(U+V1)는 같은 8열에 type을 붙인 유형 지정 형태다. D16 inventory 투영은 `security_grants`를 등록 식별자로 몰라 이 파일들을 투영 단계에서 None으로 떨어뜨렸다. 이 단위는 유형 지정 형태(변형 key `G1U_TYPED8_FIRST3_PK`)만 KNOWN_LEGACY로 분류하고, 무타입 G1U는 계속 미지원(None)이다(검토 P9GP-01 반영).

이 단위는 private legacy 분류에 다음을 결속한다.
- 규범 개정 AM0: append 전용이다. 오케스트레이터가 봉인했다. `am0.md` 7904 B, raw SHA256 `571511678825716bd51196ffebf5223d012f14d73a67ca42939c560ee67cadbb`, 봉인 기록 raw SHA256 `{sha(seal)}`.
- S1 등록 식별자 `security_grants`
- legacy component 2개와 손 FP(690 B, 1047 B)
- profile 4개(physical 0/1)

old grant 승계는 0이다. 이 분류는 schema 사실일 뿐이며, 이행·owner·RolePath 권한을 주지 않는다. D18 native-memory 좌표는 그대로다(3390행 이전에서는 줄 수를 보존했다). 30703fe SQL은 literal로 재생한다. 신규 기능 행 24개와 감사 1개로 25행이고, 세 모듈 B는 1112다. 후속 관측도 하나 있다. 30703fe의 완료된 security 파일 C05는 규범상 계속 미지원(None)이며, 지원하려면 별도 규범 결정이 필요하다.

범위는 rcy-claude-p8이, 구현은 rcy-claude-pb가 썼다. 범위 판정과 AM0 봉인 전 재확인은 오케스트레이터 하위 에이전트가 했다(`build/g09a-d28-g1u/root-eval/`). 아래에는 비작성자 제품 검토 R1·R2(rcy-claude-p9)를 바이트 그대로 싣는다. 오케스트레이터는 본문을 고치지 않았다. 상태 표현은 작성 당시 기준이다. 모두 Claude 세션이므로 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다.

- R1 원문: 원 파일 `build/g09a-d28-g1u/review-p9-r1/report.md`, raw SHA256 `{sha(r1)}`. CHANGES_REQUESTED, S3 4. 제품 코드와 oracle은 수용했다. 변이 10개 중 8개 KILLED, 2개는 동치다.
- R2 원문: 원 파일 `build/g09a-d28-g1u/review-p9-r2/report.md`, raw SHA256 `{sha(r2)}`. ACCEPTABLE, P9G-01~04는 모두 CLOSED다.
- 작성자 증거: `build/g09a-d28-g1u/impl/r5/report.md`, raw SHA256 `{sha(author)}`. 오케스트레이터가 r5 후보로 세 모듈 B 1112를 LF·CRLF 각 1112 PASS로 실행했다(`build/g09a-d28-g1u/gate/b1112-r5/`).

## 검토 R1 원문

"""
review = header.encode("utf8") + r1 + "\n## 검토 R2 원문\n\n".encode("utf8") + r2
(OUT / "candidate/docs/reviews").mkdir(parents=True, exist_ok=True)
(OUT / "candidate/docs/reviews/g09a-legacy-g1u-d28-review.md").write_bytes(review)
files["docs/reviews/g09a-legacy-g1u-d28-review.md"] = "build/g09a-d28-g1u/publish/candidate/docs/reviews/g09a-legacy-g1u-d28-review.md"

message = (
    "feat: classify the old consent G1U security layout\n"
    "\n"
    "Teach the private inventory projection the old consent G1U layout so\n"
    "real legacy security files no longer drop out before classification.\n"
    "Register security_grants as an S1 identifier on the existing line,\n"
    "append two legacy components with hand-pinned fingerprints and four\n"
    "profiles with physical versions 0 and 1. Old grants are never\n"
    "inherited, and these schema facts confer no migration or ownership\n"
    "authority.\n"
    "\n"
    "Keep the native-memory coordinates and rebind the fixture source hash.\n"
    "Replay the 30703fe schema SQL as literals and add 24 functional cases\n"
    "and an audit, bringing the three-module selection to 1112.\n"
    "\n"
    "Append the sealed normative amendment AM0 to the case document, record\n"
    "the D28 plan, and record the independent review in\n"
    "docs/reviews/g09a-legacy-g1u-d28-review.md.\n"
)
(OUT / "message.txt").write_text(message, "utf8", newline="\n")
(OUT / "publish-spec.json").write_text(json.dumps({
    "branch": "task/g09a-d28-g1u-publish-r3", "parent": PARENT,
    "message_file": "build/g09a-d28-g1u/publish/message.txt", "files": files}, indent=2) + "\n", "utf8")
print("files", len(files), "review", len(review), sha(review))
