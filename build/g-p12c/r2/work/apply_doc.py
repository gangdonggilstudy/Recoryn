"""G-P12c r2: r1 candidate docs/testing/g12-basis-a11y-cases.md -> r2 (decisions-r3).
Only the section G-P12c changes; the bytes before it keep their pinned hash."""
import hashlib
import pathlib

ROOT = pathlib.Path("D:/project/Recoryn/build/g-p12c")
SRC = ROOT / "impl/candidate/docs/testing/g12-basis-a11y-cases.md"
OUT = ROOT / "r2/candidate/docs/testing/g12-basis-a11y-cases.md"
RESULTS = ROOT / "r2/work/doc_results_r2.md"
text = SRC.read_bytes().decode("utf-8")
assert hashlib.sha256(text.encode()).hexdigest().startswith("2504bd5d6eb2582a"), "r1 doc"
HEAD = "## §G-P12c 범위와 구현(ddbb909 기준)\n"
PRE = "ee12eee6cc807fb288a17c6c96381b6766d28d688b554bc29c996f8ae6b68ece"
# The pinned hash is the BASE file itself: everything before the separating blank line.
assert hashlib.sha256(text[: text.index(HEAD) - 1].encode()).hexdigest() == PRE
NEUTRAL = "세션 상태 확인 필요 · 삭제 중이거나 목록이 바뀌었을 수 있습니다. 새로고침하세요."
RUN = "전사 결과가 없습니다. 로컬 모델을 설정한 뒤 전체 전사를 실행하세요."
E = [
    (HEAD, "## §G-P12c 범위와 구현(r1 ddbb909, r2 공개 순서 stack 기준)\n"),
    ("- **역할:** 범위 작성자는 rcy-claude-p8, 구현 작성자는 rcy-claude-pa이다(root r28 배정). 이 절은 작성자 기록이며 독립 검토와 root 통합은 별도다.\n",
     "- **역할:** 범위 작성자는 rcy-claude-p8, r1 구현 작성자는 rcy-claude-pa이다(root r28 배정). r2는 rcy-claude-p8이 이어받았다(root r46, decisions-r3). 이 절은 작성자 기록이며 독립 검토와 root 통합은 별도다.\n"),
    ("  - root 평가 K1~K11과 F1~F7\n",
     "  - root 평가 K1~K11과 F1~F7\n"
     "  - r2: 검토 `build/g-p12c/review-pb-r1/report.md`(ACCEPTABLE S3 2), root 판정 `build/g-p12c/decisions-r3.json`, 보충 경우의 수 `build/g-p12c/r2/case-space.md`\n"
     "- **r2 BASE(공개 순서 stack):** main `e76cf56` + X1-TICK-FIX r2 후보 + GS-P01b r3c 후보. e76cf56은 2b8275a와 비교해 main.py·content.py·이 문서의 blob이 같다.\n"),
    ("  - 두 상태는 각자의 trigger에 둔다(decisions-r2 P9). 둘이 함께 걸리는 경우는 결합 행 `G12C-C2-INTENT-AP1-T`가 단언한다.\n",
     "  - 두 상태는 각자의 trigger에 둔다(decisions-r2 P9). 둘이 함께 걸리는 경우는 결합 2행 `G12C-C2-INTENT-AP1-T`·`G12C-C2-INTENT-T-AP1`이 순서별로 단언한다(decisions-r3).\n"),
    ("- **GS-P01b가 직접 쓰는 패널 멤버 4개의 의미는 바꾸지 않았다(결합 C5).** `session_id`, `show_transcript(None)`, `_show_summary(None)`, `versions`다.\n",
     "- **GS-P01b가 직접 쓰는 패널 멤버 4개의 호출 형태는 바꾸지 않았다(결합 C5).** `session_id`, `show_transcript(None)`, `_show_summary(None)`, `versions`다. r2에서 바뀐 것은 `show_transcript(None)`의 status 문구 하나다. `session_id`가 None이면 아래 무세션 문구를 쓴다(decisions-r3). main.py는 바꾸지 않았다.\n"
     "\n"
     "**무세션 상태(r2, decisions-r3 GP12C-PB-01)**\n"
     f"- **N1:** 패널 `session_id`가 None인 채 `show_transcript(None)`이 불리면(실패한 선택 뒤 GS-P01b AP-1 reset, 동기 선택 guard reset, 삭제 완료 뒤 reset) 빈 전사 권유 \"{RUN}\"를 쓰지 않는다. 대신 `{NEUTRAL}`를 쓴다. C-R2 안전 문구 계열이며, 삭제 중인지 단정하지 않고 그럴 수 있다고만 말한다.\n"
     "- **N2:** 권유는 살아 있는 세션에 revision이 정말 없을 때만 남는다.\n"
     "- **N3:** 결합 경우의 최종 status는 삭제 사실을 잃지 않는다. C2의 삭제 안내이거나 무세션 문구이고, 어느 순서에서도 권유는 0이다.\n"
     "- **N5:** 무세션 문구는 status에만 쓰고 알리지 않는다. 새 알림 종류는 없다.\n"
     "- 요약 영역의 `_show_summary(None)` 권유(\"요약 결과가 없습니다…\")는 decisions-r3 범위 밖이라 그대로 두었다(관찰 OBS-G12C-R2-1, root 보고).\n"),
    ("### 분모(33행)와 손 oracle\n", "### 분모(38행)와 손 oracle\n"),
    ("| 결합(decisions-r2 P9) | C2 × INTENT × AP1-T(선택 읽기 거부 뒤 tick load 거부) | 1 |\n| **합계** | | **33** |\n",
     "| 결합(decisions-r2 P9, r2 재작성) | C2 × INTENT × {AP1-T(AP-1 reset 먼저, tick load 나중), T-AP1(tick load 먼저, AP-1 reset 나중)} | 2 |\n"
     "| 무세션(decisions-r3) | N × {GUARD-T(동기 guard reset), DELETE-T(삭제 완료 reset), PANEL(패널 단위), EMPTY-T(살아 있는 빈 세션 대조)} | 4 |\n"
     "| **합계** | | **38** |\n"),
    ("**ID 형식:** `G12C-{경로}-{결함}[-{REAL|U-MOVED|T|AP1-T}]`. T 접미 덕분에 실제 `_tick` 행이 C1 행과 겹치지 않는다. 32행은 decisions-r1의 분모이고, 결합 1행은 decisions-r2 P9가 더했다.\n",
     "**ID 형식:** `G12C-{경로}-{결함}[-{REAL|U-MOVED|T|AP1-T|T-AP1}]`이고, 무세션은 `G12C-N-{GUARD|DELETE|PANEL|EMPTY}[-T]`다. T 접미 덕분에 실제 `_tick` 행이 C1 행과 겹치지 않는다. 32행은 decisions-r1의 분모이고, 결합 1행은 decisions-r2 P9가, 결합 순서 1행과 무세션 4행은 decisions-r3가 더했다.\n"),
    ("**공통 oracle(제품의 경계 helper나 문구 상수를 import하지 않는다)**\n",
     "**공통 oracle(제품의 경계 helper나 문구 상수를 import하지 않는다)**\n"
     "- **적용 범위(r2 정정, GP12C-PB-02):** 아래 다섯 항목은 패널 행 29개에 적용한다. 앞의 세 항목(excepthook, 손 토큰, 알림)은 T·결합·무세션 행에도 적용하고, 알림 횟수는 행 명세를 따른다. \"초점 불변\"과 \"raw content 표 3개 동등\"은 T·결합·무세션 행에는 적용하지 않는다.\n"),
    ("  - 결함 tick 1회 안의 사건열은 다음과 같다: `load:s` → `load-end`(load가 예외 없이 끝남) → AI 상태 블록의 `show_ai_status` → `_live_tick` 1회 → `tick-end`.\n",
     "  - 결함 tick 1회 안에서 시험이 단언하는 사건열은 다음과 같다(r2 정정, GP12C-PB-02): `load:s` 1회, 그 뒤 `load-end`(load가 예외 없이 끝남), `load-end` 뒤 `_live_tick` 1회, 마지막 `tick-end`. `load-raised`·`tick-raised`는 없다.\n"
     "  - AI 상태 블록의 `show_ai_status`가 `load-end` 뒤에 온다는 것은 C1-*-T 행에서만 단언한다. `show_ai_status` → `_live_tick` 순서는 단언하지 않는다.\n"),
    ("- **결합 행(P9):** 실제 MainWindow에서 o를 보던 중 t에 삭제 의도를 걸고 t를 고른다.\n"
     "  - trigger 1: 선택 읽기가 거부된다. 지금 tree에서는 main.py 선택 guard이고, GS-P01b에서는 AP-1이다. load 0, slot 예외 0, 패널 비활성이다.\n"
     "  - trigger 2: 다음 tick의 load(t)가 거부된다(C2). T 사건열이 성립한다.\n"
     "  - 순서와 무관한 단언: `session_id`는 None이나 t이고 o가 아니다. revision None, 표 0, 콤보 0, 후보 0이며 o 요약 문구가 없다. 패널은 비활성 그대로이고 `MainWindow.warning`은 그대로다.\n"
     "  - 이 tree의 정확 단언: 선택 거부가 먼저이므로 C2가 마지막이다. `session_id == t`, 삭제 안내 1회, \"전체 전사를 실행하세요\" 없음. GS-P01b 공개 뒤 다시 고정할 때 이 정확 단언을 다시 정한다(decisions-r2 P8).\n",
     "- **결합 2행(P9, r2에서 공개 순서 stack 기준으로 다시 씀, decisions-r3):** 실제 MainWindow에서 o를 보던 중 t에 삭제 의도를 걸고 t를 고른다.\n"
     "  - trigger 1(선택): 선택 slot의 load(t)가 일어나고, G-P12c 경계가 삭제 거부를 흡수한다(C2: session t, 삭제 안내 1회). 그래서 main.py 선택 guard는 발동하지 않는다(`load-end` 있음, `load-raised` 없음).\n"
     "  - trigger 2(AP-1): GS-P01b의 비동기 선택 읽기가 t를 거부하고 패널을 reset한다(session None, 비활성, 이전 내용 비움).\n"
     "  - trigger 3(tick): 다음 tick의 load(t)가 거부된다(C2). T 사건열이 성립한다.\n"
     "  - 시험은 선택 읽기 worker를 Event로 잡아 trigger 2와 3의 순서를 행마다 고정한다. 실제로는 worker와 250 ms tick 중 먼저 끝난 쪽이 앞선다.\n"
     f"  - **AP1-T(AP-1 먼저, tick 나중):** reset 직후 session None, status == `{NEUTRAL}`, 권유 0. tick 뒤 C2가 마지막이다. session t, 삭제 안내, 알림 2회(reset 뒤 다른 화면 세대로 다시 들어왔으므로 G-P12b 규칙대로 다시 알림).\n"
     "  - **T-AP1(tick 먼저, AP-1 나중):** tick 뒤 session t, 삭제 안내. 마지막 reset 뒤 session None, status == 무세션 문구, 알림 1회(무세션 문구는 알리지 않음).\n"
     "  - 두 행 공통: 어느 관측에서도 \"전체 전사를 실행하세요\"가 없다. 최종 status는 삭제 안내(DELETED 토큰)이거나 무세션 문구이고, 둘 다 \"삭제\"를 포함한다. revision None, 표·콤보·후보 0, o 요약 문구 없음, 패널 비활성, `MainWindow.warning` 그대로, slot 예외 0, 선택 읽기는 t 1회다.\n"
     "- **무세션 4행(decisions-r3):**\n"
     f"  - **N-GUARD-T:** 패널 store의 `active_transcript`가 t에서 `sqlite3.OperationalError`(집합 밖)를 낸다. 선택 guard가 잡아 reset하므로 session None, status == 무세션 문구, details == C-R2 문구다. tick의 load(t)도 다시 실패하지만 X1 격리로 slot 예외 0이고 무세션 문구가 그대로다. 주입 지점 도달 2회 이상, unreadable 알림 0이다.\n"
     "  - **N-DELETE-T:** 선택한 s를 `delete_selected()`로 지운다. 목록 [o], 선택 None, session None, status == 무세션 문구, warning \"로컬 삭제를 완료했습니다.\", 알림 0이다. 패널 활성과 details 잔류는 GS-P01b OBS-8 계열이라 단언하지 않는다(r2 보충 §3).\n"
     f"  - **N-PANEL:** 패널 단위로 `session_id = None` 뒤 `show_transcript(None)`이면 무세션 문구, `session_id = \"a\"` 뒤 `show_transcript(None)`이면 권유 원문 \"{RUN}\"이다. 알림은 0이다.\n"
     "  - **N-EMPTY-T(대조):** 전사 없는 살아 있는 세션 e를 고르면 session e, status == 권유 원문, 알림 0이다.\n"),
    ("**문구 표 8행(33행 밖, 같은 모듈).**", "**문구 표 8행(38행 밖, 같은 모듈).**"),
    ("### mutation(14)\n", "### mutation(r1 14 + r2 3)\n"),
    ("| ID | 주입 | 검출 행(예상) |\n|---|---|---|\n"
     "| MG-A | A 경계 제거 | A 결함 행 |\n"
     "| MG-B | B 경계 제거 | B 결함 행 |\n"
     "| MG-C | load 경계 제거 | C1, C2, D2, T, C3, 결합, 문구 표 |\n"
     "| MG-D | D 경계 제거 | D 결함 행 |\n"
     "| MG-E | E 경계 제거 | E 결함 행 |\n"
     "| MG-F | A restore를 `finally`에서 순차 위치로 옮김 | A-OUTSIDE |\n"
     "| MG-R | 읽기 전에 `session_id` 대입 | C2-OUTSIDE |\n"
     "| MG-V | B 콤보 되돌림 제거 | B 결함 행 |\n"
     "| MG-SC | 집합에서 StateConflict 제거 | INTENT·GONE 행, 결합 |\n"
     "| MG-VE | 집합에서 ValidationError 제거 | HISTORY 행 |\n"
     "| MG-KE | 집합에서 KeyError 제거 | B-GONE, C3, 문구 표 |\n"
     "| MG-AN(권장) | 알림 누락 | 모든 결함 행 |\n"
     "| MG-KM(권장) | KeyError를 삭제 문구로 | B-GONE, C3, 문구 표 |\n"
     "| MG-Q4(추가) | C2 안내를 비우기 앞에 씀 | C2 결함 행, C3, 결합, 문구 표 |\n",
     "열 설명(r2 정정, GP12C-PB-02): \"계약 표기\"는 r1 범위의 예상이다. \"r1 실측\"은 ddbb909 + r1 후보·r1 시험 33행에서 실패한 행이고(`build/g-p12c/impl/mutants/results.json`), 문구 표 8행(`T:*`)을 포함한다. r2 stack에서 MG-*를 다시 돌리는 일은 HEAVY 요청(`build/g-p12c/r2/heavy-request.md`)이다.\n\n"
     "| ID | 주입 | 계약 표기 | r1 실측 |\n|---|---|---|---|\n"
     "| MG-A | A 경계 제거 | A 결함 행 | 7: A 결함 행 전부(REAL·U-MOVED 포함) |\n"
     "| MG-B | B 경계 제거 | B 결함 행 | 3: B-INTENT·HISTORY·GONE |\n"
     "| MG-C | load 경계 제거 | C1, C2, D2, T, C3, 결합, 문구 표 | 18: C1 결함 2, C1-*-T 2, C2 결함 3, 결합, C3, D2, 문구 표 8 |\n"
     "| MG-D | D 경계 제거 | D 결함 행 | 2: D-INTENT·HISTORY |\n"
     "| MG-E | E 경계 제거 | E 결함 행 | 3: E-INTENT·HISTORY·GONE |\n"
     "| MG-F | A restore를 `finally`에서 순차 위치로 옮김 | A-OUTSIDE | 1: A-OUTSIDE |\n"
     "| MG-R | 읽기 전에 `session_id` 대입 | C2-OUTSIDE | 1: C2-OUTSIDE |\n"
     "| MG-V | B 콤보 되돌림 제거 | B 결함 행 | 3: B-INTENT·HISTORY·GONE |\n"
     "| MG-SC | 집합에서 StateConflict 제거 | INTENT·GONE 행, 결합 | 19: INTENT 행 9, GONE 행 3(A·C2·E; B-GONE은 KeyError라 아님), 결합, 문구 표 5(StateConflict 의도·DELETED·DHU-SC·MISSING·CLOSED), 그 밖 C1-INTENT-T |\n"
     "| MG-VE | 집합에서 ValidationError 제거 | HISTORY 행 | 11: HISTORY 행 9, 문구 표 2(DHU-VE·INTEGRITY) |\n"
     "| MG-KE | 집합에서 KeyError 제거 | B-GONE, C3, 문구 표 | 3: B-GONE, C3, 문구 표 KeyError |\n"
     "| MG-AN(권장) | 알림 누락 | 모든 결함 행 | 33: 결함 행 25, 문구 표 8 |\n"
     "| MG-KM(권장) | KeyError를 삭제 문구로 | B-GONE, C3, 문구 표 | 3: B-GONE, C3, 문구 표 KeyError |\n"
     "| MG-Q4(추가) | C2 안내를 비우기 앞에 씀 | C2 결함 행, C3, 결합, 문구 표 | 13: C2 결함 3, 결합, C3, 문구 표 8 |\n"
     "| MN-1(r2) | 무세션 분기 제거(권유 복귀) | AP1-T, T-AP1, N-GUARD-T, N-DELETE-T, N-PANEL | 아래 r2 결과 |\n"
     "| MN-2(r2) | 분기 반전(세션 있을 때 무세션 문구) | N-EMPTY-T, N-PANEL | 아래 r2 결과 |\n"
     "| MN-3(r2) | 무세션 문구에서 삭제 언급 제거 | 무세션 문구 정확 일치 행 5 | 아래 r2 결과 |\n"),
    ("변이마다 실패한 행 집합은 위 mutation 표의 손 기대와 정확히 같다.\n",
     "변이마다 실패한 행 집합은 r1 작성자 도구(`tools/summarize_mutants.py`)의 EXPECT와 정확히 같다(r2 정정, GP12C-PB-02). 이 문서의 계약 표기 열과의 차이는 위 표의 r1 실측 열에 적었다.\n"),
    ("- **공개 순서(decisions-r2 P8):** X1 → GS-P01b → G-P12c다. G-P12c는 공개 때 이 절의 BASE와 행 번호를 다시 고정한다.\n",
     "- **공개 순서(decisions-r2 P8):** X1 → GS-P01b → G-P12c다. r2는 그 stack(main e76cf56 + X1 r2 + GS-P01b r3c)을 BASE로 고정했다.\n"),
]
for old, new in E:
    n = text.count(old)
    assert n == 1, (old[:70], n)
    text = text.replace(old, new)
anchor = "### 의존과 한계\n"
assert text.count(anchor) == 1
text = text.replace(anchor, RESULTS.read_text(encoding="utf-8").rstrip("\n") + "\n\n" + anchor)
assert hashlib.sha256(text[: text.index("## §G-P12c") - 1].encode()).hexdigest() == PRE
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(text.encode("utf-8"))
print(len(text.encode()), hashlib.sha256(text.encode()).hexdigest())
