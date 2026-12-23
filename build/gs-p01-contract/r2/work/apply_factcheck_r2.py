"""Apply verified factcheck-r2 fixes (items 1-5, 7-10) and the Q5 removal to r2 fragments.

Each pair must match exactly once. Log written to work/factcheck-fixes-r2.json.
"""
import json
from pathlib import Path

W = Path(__file__).resolve().parent
EDITS = {
    "unit-b.md": [
        ("- **GS-P01b에서 빠진 것.** 따라서 GS-P01b는 r1의 C-R3(`_update_controls` guard)를 갖지 않는다. 아래도 OBS1-FIX 몫이다.\n"
         "  - T1의 R1 15행과 R1 다른 호출처 5행\n"
         "  - T2의 Q6 2행\n"
         "  - 변이 M1(guard 제거), M2(정지까지 비활성), M9(busy 복구 누락)\n",
         "- **GS-P01b에서 뺀 것.** GS-P01b는 r1의 C-R3(`_update_controls` guard)를 갖지 않는다. `operation()`→`_update_controls()` 경로를 지나는 아래 행과 변이도 b에서 뺐다(root 지시 \"OBS-1 행과 Q6을 빼고\", 판정 파일 `gs_p01_effect`).\n"
         "  - T1의 R1 15행과 R1 다른 호출처 5행(R1c)\n"
         "  - T2의 Q5 2행과 Q6 2행. Q5(실패 상태에서 정지 클릭)는 정지가 `operation()`→`_update_controls()`를 지나는 OBS-1 경로 그 자체라 작성자 판단으로 함께 뺐다\n"
         "  - 변이 M1(guard 제거), M2(정지까지 비활성. 검출 행 R1·Q5가 모두 빠짐), M9(busy 복구 누락)\n"
         "- **귀속은 미정.** 이 행과 변이를 OBS1-FIX의 회귀 행·필수 변이로 쓸지는 판정 파일에 없다. 그 단위 계약과 root가 정한다. Q5를 뺀 것도 root 확인 대상이다.\n"),
        ("현재 epoch 수락 frame은 메모리 값이라 계속 갱신한다(GD-15 조건) |",
         "현재 epoch 수락 frame은 메모리 값이라 계속 갱신한다(GD-15 조건). key의 session_id는 epoch id가 시작·재개마다 새 uuid4라(`recording.py:264`) 중복 정보이며, `desktop.py:88` 형식에 맞추려고 둔다 |"),
        ("R1·R1c 20행은 OBS1-FIX로 이동 | **75 / 0** |", "R1·R1c 20행은 b에서 뺌(b.0) | **75 / 0** |"),
        ("Q5 2, Q7 2,", "Q7 2,"),
        ("Q6은 OBS1-FIX로 이동 | **23 / 0** |", "Q5·Q6은 b에서 뺌(b.0) | **21 / 0** |"),
        ("| 합계 | | **122 / 0** |", "| 합계 | | **120 / 0** |"),
        ("`… mic 0.01초`. key에서 session_id를 뺀 변이는 0.04다.",
         "`… mic 0.01초`. key 비교를 없앤 변이(M17, 마지막 캐시를 key와 무관하게 씀)는 0.03+0.01로 0.04다. session_id만 뺀 변이는 epoch id가 새 uuid4라 동치다(제외)."),
        ("  - L14(busy 중 재개 epoch 변경): GD-15a가 정해지면 추가한다.\n",
         "  - L14(busy 중 재개 epoch 변경): GD-15a가 정해지면 추가한다.\n"
         "  - key에서 session_id만 뺀 변이: epoch id가 시작·재개마다 새 uuid4(`recording.py:264`)라 key가 여전히 갈려 동치다.\n"),
        ("    - M17: 캐시 key에서 session_id 제거 → L13\n",
         "    - M17: 캐시 key 비교 제거(마지막 캐시 previous를 key와 무관하게 사용) → L13(0.04)\n"),
    ],
    "unit-a.md": [
        ("view·명령 응답의 오류(`:1555`)", "명령 응답의 오류(`:1555`. view 응답은 `:1545`에서 처리가 끝난다)"),
    ],
    "unit-c.md": [
        ("- `_delete_result`의 대기·행 없음(`:1044-1048`)과 NOT_FOUND(`:1049-1052`), 재시도 결과(`_retry_done`의 `:1293`·`:1297`)는 `_announce`를 쓴다. alert 표시 중이면 결과가 어디에도 남지 않는다.",
         "- `_delete_result`의 대기·행 없음(`:1044-1048`)과 NOT_FOUND(`:1049-1052`)는 `_announce`만 쓴다. 그래서 alert 표시 중이면 이 두 결과는 어디에도 남지 않는다. 재시도 결과(`_retry_done`의 `:1293`·`:1297`)도 같은 이유로 warning에는 남지 않지만, 완료 문구와 대기 문구는 `deletion_status`(`:1195`·`:1221`)에도 쓰인다."),
        ("- `Task` 실패 code 규칙(`tasks.py:68-84`): ① `getattr(error, \"code\", None)` ② `StateConflict`·`ValidationError`·`RecordingError`이고 args가 1개 str이며 `SAFE_CODES` 안이면 그 code ③ 그 밖은 `OPERATION_FAILED_MEDIA_PRESERVED`다.",
         "- `Task` 실패 code 규칙(`tasks.py:68-84`)은 세 단계다. ① `code = getattr(error, \"code\", None)` ② `StateConflict`·`ValidationError`·`RecordingError`이고 args가 1개 str이며 그 값이 `SAFE_CODES` 안이면 `code = args[0]`(①을 덮어씀) ③ 그 뒤 `code`가 str가 아니거나 `SAFE_CODES` 밖이면 `OPERATION_FAILED_MEDIA_PRESERVED`. 따라서 ①의 `.code`도 `SAFE_CODES` 안일 때만 남는다."),
    ],
    "contract-head.md": [
        ("| GD-14 | 권고 채택 | 정지 허용(C-A)은 OBS1-FIX 수정 원칙과 같다. `_update_controls` 소유는 OBS1-FIX로 이동 |",
         "| GD-14 | 권고 채택 | 정지 허용 방향(C-A)은 OBS1-FIX 수정 원칙(stop/pause fail-open)과 같다. 다만 r1 C-A는 재개를 비활성으로 두었고 pause_button은 일시정지·재개 토글이라 PAUSED에서 두 원칙이 갈릴 수 있다. `_update_controls` 계약은 OBS1-FIX가 정한다 |"),
        ("단위 b에서 OBS-1 행·Q6 제외 |",
         "단위 b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)과 Q6 2행 제외. 귀속은 OBS1-FIX 계약과 root가 정함 |"),
        ("| GD-22 | **변경: 필수 29** | 29개 중 M1·M2·M9는 OBS-1 분리로 OBS1-FIX 소관이 됐다. GS-P01 3단위 필수는 26(a 6, b 11, c 9). 권고 추가 후보 12개는 GD-22a |",
         "| GD-22 | **변경: 필수 29** | 29개 중 M1·M2·M9는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠져 GS-P01 필수에서 뺐다. OBS1-FIX 필수로 넘길지는 root 확인. GS-P01 3단위 필수는 26(a 6, b 11, c 9). 권고 추가 후보 12개(b·c)는 GD-22a |"),
    ],
    "contract-tail.md": [
        ("| GD-22a | a·b·c |", "| GD-22a | b·c |"),
        ("| decisions scope: ai_bridge 부분은 G11b 관찰. content 부분은 G-P12c 범위를 넓히거나 새 관찰 행(eval R2) |",
         "| decisions scope는 OBS-3·4를 ai_bridge(G11b) 관찰로 귀속했다. content 부분(`content.py:311`)을 G-P12c 범위로 넓히거나 새 관찰 행으로 두자는 것은 eval R2 권고이며 root 채택 기록은 없다(참고) |"),
    ],
    "cases-head.md": [
        ("| b GS-P01b | T1 75, T2 23, L 13, C16P 8, C16W 3 | **122** |", "| b GS-P01b | T1 75, T2 21, L 13, C16P 8, C16W 3 | **120** |"),
        ("| 합계 | | **467** |", "| 합계 | | **465** |"),
        ("r2 467행(+60)이다.", "r2 465행(+58)이다."),
        ("  - b(−11): R1·R1c 20행과 Q6 2행을 빼고,", "  - b(−13): R1·R1c 20행, Q5 2행, Q6 2행을 빼고,"),
        ("- **OBS1-FIX로 옮긴 행:** R1 15행, R1 다른 호출처 5행, Q6 2행은 GS-P01-OBS1-FIX의 회귀 행으로 옮겼다. 이 분모에 넣지 않는다.",
         "- **b에서 뺀 OBS-1 경로 행:** R1 15행, R1 다른 호출처 5행, Q5 2행, Q6 2행. 이 분모에 넣지 않는다. GS-P01-OBS1-FIX의 회귀 행으로 쓸지는 그 단위 계약과 root가 정한다."),
        ("OBS-1이 S1 별도 단위로 분리되면서 그 가운데 M1(`_update_controls` guard 제거), M2(조회 실패 시 정지까지 비활성), M9(operation 시작 busy 복구 누락)가 GS-P01-OBS1-FIX의 변이가 됐다.",
         "OBS-1이 S1 별도 단위로 분리되면서 그 가운데 M1(`_update_controls` guard 제거), M2(조회 실패 시 정지까지 비활성), M9(operation 시작 busy 복구 누락)는 검출 행(R1·R1c·Q5·Q6)이 모두 b에서 빠졌으므로 GS-P01 필수에서 뺐다."),
    ],
    "../response.md": [
        ("b에서 OBS-1 행(R1·R1c 20)·Q6 2행·C-R3·M1·M2·M9를 뺐고, 선행 단위로 참조한다 |",
         "b에서 OBS-1 경로 행(R1·R1c 20, Q5 2)·Q6 2행·C-R3·M1·M2·M9를 뺐고, 선행 단위로 참조한다. Q5(실패 상태 정지 클릭)는 `operation()`→`_update_controls()`를 지나므로 작성자 판단으로 함께 뺐다. 이 행·변이의 OBS1-FIX 귀속은 판정 파일에 없어 그 단위 계약과 root가 정한다 |"),
        ("OBS-1 분리로 M1·M2·M9가 OBS1-FIX 소관이 돼 GS-P01 필수는 26이다. 새 조항의 검출 변이 12개는 GD-22a로 올렸다. root가 확인할 사항이다 |",
         "OBS-1 분리로 M1·M2·M9의 검출 행이 모두 b에서 빠져 GS-P01 필수는 26이다. 셋을 OBS1-FIX 필수로 넘길지는 root가 확인할 사항이다. 새 조항의 검출 변이 12개(b·c)는 GD-22a로 올렸다 |"),
        ("L11은 0.06, L13 새 행을 더했다. busy 중 재개는 GD-15a |",
         "L11은 0.06, L13 새 행을 더했다. epoch id가 시작·재개마다 새 uuid4라 session_id만 뺀 변이는 동치이므로 M17은 key 비교 제거로 정의했다. busy 중 재개는 GD-15a |"),
        ("| b | 133(RO2T1 94, RO2T2 16, L12 12, C16 11) | 122 |", "| b | 133(RO2T1 94, RO2T2 16, L12 12, C16 11) | 120 |"),
        ("| | | | - 빠진 것: R1·R1c 20, Q6 2(OBS1-FIX로) |", "| | | | - 빠진 것: R1·R1c 20, Q5 2, Q6 2(OBS-1 경로) |"),
        ("+9 G05(4결과×A2 8 + 재시도 4 − r1 3)", "+9 G05(alert{A0, A1}×4결과 8 + 재시도 4 − r1 3)"),
        ("| 합계 | 407 | 467 | +60 |", "| 합계 | 407 | 465 | +58 |"),
    ],
}

log = []
for name, pairs in EDITS.items():
    path = W / name
    text = path.read_bytes().decode("utf-8")
    for old, new in pairs:
        count = text.count(old)
        assert count == 1, (name, count, old[:60])
        text = text.replace(old, new, 1)
        log.append({"file": name, "old": old, "new": new})
    path.write_bytes(text.encode("utf-8"))
(W / "factcheck-fixes-r2.json").write_bytes(json.dumps(log, ensure_ascii=False, indent=1).encode("utf-8"))
print(len(log), "edits")
