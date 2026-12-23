"""G-P12c (pA author): bring the candidate's G-P12c case section to decisions-r2 (cf3113ab):
P7, the alert kind, P8 publish order, P9 combined row (33 rows), and the pre-HEAVY results.
Each span must occur exactly once; the bytes before the section stay ee12eee6.

usage: python -I doc_r2.py
"""

import hashlib
from pathlib import Path

DOC = Path("D:/project/Recoryn/build/g-p12c/impl/candidate/docs/testing/g12-basis-a11y-cases.md")
PREFIX_SHA = "ee12eee6cc807fb288a17c6c96381b6766d28d688b554bc29c996f8ae6b68ece"
PREFIX_LEN_MARK = "\n## §G-P12c 범위와 구현(ddbb909 기준)\n"

EDITS = [
    (
        "- **넷째 문구는 root Q7의 세 문구에 더한 작성자 제안이다(P7).**",
        "- **넷째 문구는 root가 채택했다(decisions-r2 P7, `build/g-p12c/decisions-r2.json`).**",
    ),
    (
        "`a11y.ANNOUNCEMENTS`는 공용 계약이라 새 kind를 만들지 않았다. 새 kind를 둘지는 root가 정할 일이다.",
        "`a11y.ANNOUNCEMENTS`는 공용 계약이라 새 kind를 만들지 않았다. root가 재사용을 확정했다(decisions-r2).",
    ),
    (
        "  - 공개 순서에 따른 단일화는 root 결정이다(P9).\n",
        "  - 두 상태는 각자의 trigger에 둔다(decisions-r2 P9). 둘이 함께 걸리는 경우는 결합 행"
        " `G12C-C2-INTENT-AP1-T`가 단언한다.\n",
    ),
    ("### 분모(32행)와 손 oracle\n", "### 분모(33행)와 손 oracle\n"),
    (
        "| D2 | D2 × INTENT | 1 |\n| **합계** | | **32** |\n",
        "| D2 | D2 × INTENT | 1 |\n"
        "| 결합(decisions-r2 P9) | C2 × INTENT × AP1-T(선택 읽기 거부 뒤 tick load 거부) | 1 |\n"
        "| **합계** | | **33** |\n",
    ),
    (
        "**ID 형식:** `G12C-{경로}-{결함}[-{REAL|U-MOVED|T}]`. T 접미 덕분에 실제 `_tick` 행이 C1 행과 겹치지 않는다.",
        "**ID 형식:** `G12C-{경로}-{결함}[-{REAL|U-MOVED|T|AP1-T}]`. T 접미 덕분에 실제 `_tick` 행이"
        " C1 행과 겹치지 않는다. 32행은 decisions-r1의 분모이고, 결합 1행은 decisions-r2 P9가 더했다.",
    ),
    (
        "- **C3:** 위 T 사건열에 더해 KeyError 문구를 보고 \"삭제\"가 없는지 확인한다. 패널은 새 id(`f`)를 비운 상태다.\n",
        "- **C3:** 위 T 사건열에 더해 KeyError 문구를 보고 \"삭제\"가 없는지 확인한다. 패널은 새 id(`f`)를 비운 상태다.\n"
        "- **결합 행(P9):** 실제 MainWindow에서 o를 보던 중 t에 삭제 의도를 걸고 t를 고른다.\n"
        "  - trigger 1: 선택 읽기가 거부된다. 지금 tree에서는 main.py 선택 guard이고, GS-P01b에서는 AP-1이다."
        " load 0, slot 예외 0, 패널 비활성이다.\n"
        "  - trigger 2: 다음 tick의 load(t)가 거부된다(C2). T 사건열이 성립한다.\n"
        "  - 순서와 무관한 단언: `session_id`는 None이나 t이고 o가 아니다. revision None, 표 0, 콤보 0,"
        " 후보 0이며 o 요약 문구가 없다. 패널은 비활성 그대로이고 `MainWindow.warning`은 그대로다.\n"
        "  - 이 tree의 정확 단언: 선택 거부가 먼저이므로 C2가 마지막이다. `session_id == t`, 삭제 안내 1회,"
        " \"전체 전사를 실행하세요\" 없음. GS-P01b 공개 뒤 다시 고정할 때 이 정확 단언을 다시 정한다(decisions-r2 P8).\n",
    ),
    ("**문구 표 8행(32행 밖, 같은 모듈).**", "**문구 표 8행(33행 밖, 같은 모듈).**"),
    (
        "| MG-C | load 경계 제거 | C1, C2, D2, T, C3, 문구 표 |\n",
        "| MG-C | load 경계 제거 | C1, C2, D2, T, C3, 결합, 문구 표 |\n",
    ),
    (
        "| MG-SC | 집합에서 StateConflict 제거 | INTENT·GONE 행 |\n",
        "| MG-SC | 집합에서 StateConflict 제거 | INTENT·GONE 행, 결합 |\n",
    ),
    (
        "| MG-Q4(추가) | C2 안내를 비우기 앞에 씀 | C2 결함 행, C3, 문구 표 |\n",
        "| MG-Q4(추가) | C2 안내를 비우기 앞에 씀 | C2 결함 행, C3, 결합, 문구 표 |\n",
    ),
    (
        "변이 묶음은 HEAVY 요청 대상이다.",
        "변이 묶음은 root가 HEAVY로 승인했다(decisions-r2).",
    ),
    (
        "| 후보 LF·CRLF | 41/41(census 1, 32행 중 panel 29, 문구 표 8, T 3) |\n",
        "| 후보 LF·CRLF | 42/42(census 1, 33행 = panel 29 + T 3 + 결합 1, 문구 표 8) |\n",
    ),
    (
        "| BASE 제품 + 새 시험 | PASS 7(census, 대조 6), FAIL 34.",
        "| BASE 제품 + 새 시험 | PASS 7(census, 대조 6), FAIL 35.",
    ),
    (
        "| X1-TICK-FIX tree(6a69f8c + p8 후보 3파일), BASE content + 새 시험 | PASS 7, FAIL 34. T 3행은",
        "| X1-TICK-FIX tree(6a69f8c + p8 후보 3파일), BASE content + 새 시험 | PASS 7, FAIL 35. T 3행과 결합 행은",
    ),
    (
        "| X1 tree + 수정본 LF·CRLF | 57/57(G-P12c 41 + X1 16) |\n",
        "| X1 tree + 수정본 LF·CRLF | 58/58(G-P12c 42 + X1 16) |\n",
    ),
    (
        "`tests/ui/test_basis_a11y_ui.py`(1,254개)와 변이 묶음은 HEAVY 승인 뒤에 실행한다.\n",
        "`tests/ui/test_basis_a11y_ui.py`(1,254개)와 변이 묶음의 결과는 작성자 보고서에 적는다"
        " (root HEAVY 승인, decisions-r2).\n",
    ),
    (
        "- **X1-TICK-FIX(p8, S1):** `_tick` 순서를 바꾸고 `ai_bridge.tick()`을 guard하더라도 T행 판별력이"
        " 유지됨을 실행으로 확인했다. 어느 쪽이 먼저 공개되든 T행 기대는 같다. X1이 먼저면 이 절의 BASE"
        " 행 번호만 다시 고정한다.\n",
        "- **공개 순서(decisions-r2 P8):** X1 → GS-P01b → G-P12c다. G-P12c는 공개 때 이 절의 BASE와 행 번호를"
        " 다시 고정한다.\n"
        "- **X1-TICK-FIX(p8, S1):** `_tick` 순서를 바꾸고 `ai_bridge.tick()`을 guard하더라도 T행과 결합 행의"
        " 판별력이 유지됨을 실행으로 확인했다.\n",
    ),
    (
        "  - R4 주입 지점이 load 안의 store 읽기이므로, G-P12c 뒤에는 호출 지점으로 옮겨야 한다(root eval §6"
        " 조치 (1), P8). GS-P01b 시험은 이 단위의 쓰기 범위 밖이다.\n"
        "  - 표시 불가 상태 두 가지의 단일화는 root 결정이다(P9).\n",
        "  - GS-P01b가 R4 주입을 호출 지점으로 옮긴다(decisions-r2 P8). 그래서 그 행은 `content.load` 내부에"
        " 기대지 않는다. GS-P01b 시험은 이 단위의 쓰기 범위 밖이다.\n"
        "  - 두 표시 불가 상태는 각자의 trigger에 두고, 함께 걸리는 경우는 결합 행이 단언한다(decisions-r2 P9).\n",
    ),
    (
        "- **이벤트 집합:** `(KeyError, StateConflict, ValidationError)`.",
        "- **이벤트 집합:** `(KeyError, StateConflict, ValidationError)`.",
    ),
]


def main() -> None:
    text = DOC.read_bytes().decode("utf8")
    head = text[: text.index(PREFIX_LEN_MARK)]
    assert hashlib.sha256(head.encode("utf8")).hexdigest() == PREFIX_SHA, "prefix changed"
    for old, new in EDITS:
        if old == new:
            continue
        assert text.count(old) == 1, old[:60]
        text = text.replace(old, new)
    after = text[: text.index(PREFIX_LEN_MARK)]
    assert hashlib.sha256(after.encode("utf8")).hexdigest() == PREFIX_SHA
    DOC.write_bytes(text.encode("utf8"))
    print(hashlib.sha256(text.encode("utf8")).hexdigest())


if __name__ == "__main__":
    main()
