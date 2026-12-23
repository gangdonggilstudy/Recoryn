"""G-P12c r2b (decisions-r4): r2 doc e10062a0 -> r2b doc. Results below were all run."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SRC = ROOT / "r2/candidate/docs/testing/g12-basis-a11y-cases.md"
OUT = ROOT / "r2b/candidate/docs/testing/g12-basis-a11y-cases.md"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("e10062a0052fadfd"), "r2 doc"
PRE = "ee12eee6cc807fb288a17c6c96381b6766d28d688b554bc29c996f8ae6b68ece"
E = [
    ("r2는 rcy-claude-p8이 이어받았다(root r46, decisions-r3).",
     "r2는 rcy-claude-p8이 이어받았다(root r46, decisions-r3). r2b는 시험만 고쳤다(decisions-r4)."),
    ("  - AI 상태 블록의 `show_ai_status`가 `load-end` 뒤에 온다는 것은 C1-*-T 행에서만 단언한다. `show_ai_status` → `_live_tick` 순서는 단언하지 않는다.\n",
     "  - AI 상태 블록의 `show_ai_status`가 `load-end` 뒤에 온다는 것은 C1-*-T 행에서만 단언한다. `show_ai_status` → `_live_tick` 순서는 단언하지 않는다.\n"
     "  - **r2b(decisions-r4):** C1-*-T 행은 선택과 첫 tick 뒤 GS-P01b의 비동기 선택 읽기가 끝날 때까지 기다린 다음 결함을 넣는다(`selection_idle`). 그래서 결함 tick의 load는 읽기 시점과 무관하게 같은 세션 load(C1)다. C3는 선택 읽기를 요청하지 않으므로 바꾸지 않았다.\n"),
    ("  - 수정안(시험만): tick 행에서 선택과 첫 tick 뒤 선택 읽기 완료를 기다린 다음 결함을 넣는다. root 결정 대기이고, 이 판의 시험 bytes는 바꾸지 않았다.\n",
     "  - 수정(시험만): r2b(decisions-r4)에서 적용했다. 위 T 경로별 oracle과 아래 r2b 결과를 본다.\n"),
    ("| 8: r1과 같은 7 + C1-HISTORY-T(순서 의존, 아래 주의) |",
     "| 8: r1과 같은 7 + C1-HISTORY-T(순서 의존, 아래 주의). r2b 재실행 2회는 각 7(C1-*-T 0) |"),
    ("| 4: r1과 같은 3 + C1-HISTORY-T(순서 의존, 아래 주의) |",
     "| 4: r1과 같은 3 + C1-HISTORY-T(순서 의존, 아래 주의). r2b 재실행 2회는 각 3(C1-*-T 0) |"),
    ("| 15: r1과 같은 13 + T-AP1 + C1-HISTORY-T(순서 의존, 아래 주의) |",
     "| 15: r1과 같은 13 + T-AP1 + C1-HISTORY-T(순서 의존, 아래 주의). r2b 재실행 2회는 각 14(C1-*-T 0) |"),
]
for old, new in E:
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)
R2B = """### r2b 결과(작성자 rcy-claude-p8, decisions-r4, 공개 순서 stack)

- **후보:** 시험 `4845e885…`(r2 `e8dc2ad4…` 대비 `test_g12c_tick_row`의 대기 1곳과 주석). content.py `3cd3ef3e…`는 r2와 같다. 기록은 `build/g-p12c/r2b/runs/`다.

| 실행 | 결과 |
|---|---|
| tick 3행(C3, C1-INTENT-T, C1-HISTORY-T) stack LF 반복 | 20회 모두 3/3 |
| tick 3행 CRLF | 3/3 |
| 순서 고정 probe(`build/g-p12c/r2b/work/probe_slow_reader.py`: 선택 읽기가 결함 뒤 첫 tick 직전에 끝남) | r2 시험은 C1-INTENT-T·C1-HISTORY-T 실패, r2b 시험은 3/3 통과 |
| 모듈 전체 LF·CRLF | 47/47, 47/47 |
| BASE(stack + BASE content + r2b 시험) | FAIL 39 / PASS 8. 행별 결과가 r2 BASE와 같다 |
| MG-A·MG-B·MG-Q4 각 2회 | 7·3·14행, 모두 KILLED. C1-*-T 실패 0. 실패 행은 HEAVY r2 실측에서 C1-HISTORY-T를 뺀 집합과 같다 |
| 정적 | 시험 ruff check·format 통과 |
"""
anchor = "### 의존과 한계\n"
assert text.count(anchor) == 1
text = text.replace(anchor, R2B + "\n" + anchor)
assert hashlib.sha256(text[: text.index("## §G-P12c") - 1].encode()).hexdigest() == PRE
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
