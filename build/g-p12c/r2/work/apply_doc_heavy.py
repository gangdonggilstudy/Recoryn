"""G-P12c r2 HEAVY update (root approval): add the stack-measured column to the mutation table
and the HEAVY results to the r2 results of docs/testing/g12-basis-a11y-cases.md.
Input: the r2 doc 5b444d55 (work/apply_doc.py). Tests and product bytes are unchanged."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
DOC = ROOT / "r2/candidate/docs/testing/g12-basis-a11y-cases.md"
text = DOC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("5b444d55ed9abbe2"), "r2 doc"
PRE = "ee12eee6cc807fb288a17c6c96381b6766d28d688b554bc29c996f8ae6b68ece"
FLAKY = "C1-HISTORY-T(순서 의존, 아래 주의)"
COLUMN = {
    "MG-A": f"8: r1과 같은 7 + {FLAKY}",
    "MG-B": f"4: r1과 같은 3 + {FLAKY}",
    "MG-C": "19: r1과 같은 18 + T-AP1",
    "MG-D": "2: r1과 같음",
    "MG-E": "3: r1과 같음",
    "MG-F": "1: r1과 같음",
    "MG-R": "2: C2-OUTSIDE + N-GUARD-T",
    "MG-V": "3: r1과 같음",
    "MG-SC": "20: r1과 같은 19 + T-AP1",
    "MG-VE": "11: r1과 같음",
    "MG-KE": "3: r1과 같음",
    "MG-AN": "34: r1과 같은 33 + T-AP1",
    "MG-KM": "3: r1과 같음",
    "MG-Q4": f"15: r1과 같은 13 + T-AP1 + {FLAKY}",
    "MN-1(r2)": "5: AP1-T, T-AP1, N-GUARD-T, N-DELETE-T, N-PANEL",
    "MN-2(r2)": "6: MN-1의 5 + N-EMPTY-T",
    "MN-3(r2)": "5: MN-1과 같음",
}
old_head = "| ID | 주입 | 계약 표기 | r1 실측 |\n|---|---|---|---|\n"
assert text.count(old_head) == 1
text = text.replace(old_head, "| ID | 주입 | 계약 표기 | r1 실측 | r2 실측(stack, HEAVY) |\n|---|---|---|---|---|\n")
for ident, cell in COLUMN.items():
    start = text.index(f"| {ident} | " if ident.startswith("MN-") or ident not in ("MG-AN", "MG-KM", "MG-Q4") else f"| {ident}(")
    end = text.index("\n", start)
    line = text[start:end]
    assert line.endswith(" |") and line.count("\n") == 0, ident
    if ident.startswith("MN-"):
        assert line.endswith("| 아래 r2 결과 |"), (ident, line[-30:])
        line = line[: -len("아래 r2 결과 |")] + "— |"
    text = text[:start] + line + f" {cell} |" + text[end:]
E = [
    ("열 설명(r2 정정, GP12C-PB-02): \"계약 표기\"는 r1 범위의 예상이다. \"r1 실측\"은 ddbb909 + r1 후보·r1 시험 33행에서 실패한 행이고(`build/g-p12c/impl/mutants/results.json`), 문구 표 8행(`T:*`)을 포함한다. r2 stack에서 MG-*를 다시 돌리는 일은 HEAVY 요청(`build/g-p12c/r2/heavy-request.md`)이다.\n",
     "열 설명(r2 정정, GP12C-PB-02): \"계약 표기\"는 r1 범위의 예상이다. \"r1 실측\"은 ddbb909 + r1 후보·r1 시험 33행에서 실패한 행이고(`build/g-p12c/impl/mutants/results.json`), 문구 표 8행(`T:*`)을 포함한다. \"r2 실측\"은 root 승인 HEAVY로 공개 순서 stack + r2 후보·r2 시험 38행에서 실패한 행이다(`build/g-p12c/r2/runs/heavy-mutants-summary.json`). 문구 표 8행은 r1과 같은 행이다(표기만 parametrize ID).\n"),
    ("- r1 MG-* 14개와 a11y 1,254를 stack에서 다시 돌리는 일은 HEAVY 요청(`build/g-p12c/r2/heavy-request.md`)이고, 작성자는 실행하지 않았다.\n",
     "- **HEAVY(root 승인, 무거운 작업 1건, 실행 중 다른 시험 0):**\n"
     "\n"
     "  | 실행 | 결과 |\n"
     "  |---|---|\n"
     "  | `tests/ui/test_basis_a11y_ui.py` LF·CRLF | 1,254 / 1,254 통과(각 51초) |\n"
     "  | r1 변이 MG-* 14개 + CONTROL(stack) | CONTROL 47/47. 14개 모두 KILLED, INVALID 0. 변이별 실패 행은 위 표의 r2 실측 열이다 |\n"
     "\n"
     "- **주의(순서 의존 행, HEAVY에서 발견):** T 행 `G12C-C1-HISTORY-T`·`G12C-C1-INTENT-T`는 선택 뒤 GS-P01b의 비동기 선택 읽기가 끝나기를 기다리지 않는다.\n"
     "  - 그 읽기가 결함 주입 뒤에 끝나면 읽기가 거부되어 AP-1 reset이 오고, 다음 tick의 load가 같은 세션 load(C1)가 아니게 된다. 결과는 HISTORY에서 session None, INTENT에서 C2 비움이다.\n"
     "  - probe(`build/g-p12c/r2/work/probe_flake.py`, 읽기를 주입 뒤로 늦춤)에서 두 행 모두 결정적으로 재현했다. HEAVY 변이 실행 14회 중 3회(MG-A·MG-B·MG-Q4)에서 `C1-HISTORY-T`가 이 순서로 실패했다. 후보 직접 실행 6회(LF 4·CRLF 1·CONTROL 1)에서는 0회였다.\n"
     "  - 제품 결함은 아니다. 늦게 끝난 선택 읽기의 거부는 GS-P01b P-b 설계대로 패널을 reset한다. 시험이 이 순서를 고정하지 않은 결함이다.\n"
     "  - 수정안(시험만): tick 행에서 선택과 첫 tick 뒤 선택 읽기 완료를 기다린 다음 결함을 넣는다. root 결정 대기이고, 이 판의 시험 bytes는 바꾸지 않았다.\n"
     "  - MG-A·MG-B·MG-Q4의 KILLED 판정은 이 행을 빼도 그대로다(각 7·3·14행).\n"),
]
for old, new in E:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
assert hashlib.sha256(text[: text.index("## §G-P12c") - 1].encode()).hexdigest() == PRE
DOC.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
