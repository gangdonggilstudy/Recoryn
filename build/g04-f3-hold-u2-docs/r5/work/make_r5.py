"""Assemble the r5 LF candidates of the four U2 documents (root assignment r69).

Inputs (hash-pinned): the r4 candidates of boundary/cases/review and the r4b assignments
candidate, the BASE blobs of main 8e4e533 (cases, assignments), the seven bound review
originals, and the r5 row files in work/. Every edit is an exact-once replacement, a pinned
line replacement or an anchored insertion. Proofs: cases keeps the BASE prefix; review keeps
R1..R7 byte-identical; assignments = BASE + inserted rows + status cells of listed BASE rows;
only the placeholders [공개 대기] and [R22 gate CI 결과 대기] remain. Writes only under r5/.
"""

from __future__ import annotations

import hashlib
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE.parent
REPO = OUT.parents[2]
DOCS = REPO / "build/g04-f3-hold-u2-docs"
MAIN = "8e4e533843b2192cd8ea23929fdb7eaf43b037a7"
INPUTS = {
    "boundary": (DOCS / "r4-d06/candidate/g04-management-commit-boundary.md", "c046e3dc4f7c93e9dcf076b27dd5ffa8334d637c7176bbc522f3e1786b7f7d4a"),
    "cases": (DOCS / "r4-d06/candidate/g04-unfinished-session-cases.md", "cc239355e12c1429f8a567cefe61e5c78966d02fb38ddc3de7ffc46f04adbf66"),
    "review": (DOCS / "r4-d06/candidate/g04-f3-hold-review.md", "cadefe208d47693bfc91a40be8b7a86e476d93edf2b1e31a933e651d705fef2c"),
    "assignments": (DOCS / "r4b-d06/candidate/assignments.md", "07e6a2d830e866bf05d9e01cfbca9ae9a8213b00a147926f58af52aa8609349e"),
}
NAMES = {
    "boundary": "g04-management-commit-boundary.md",
    "cases": "g04-unfinished-session-cases.md",
    "review": "g04-f3-hold-review.md",
    "assignments": "assignments.md",
}
REVIEWS = [
    ("R1", "report.md", "4a59a42eb890ad95bc8f64288bc1f4a483e73be3facd5f51a2e11c2bb0f2c90e"),
    ("R2", "recheck-r2.md", "ced07782888e8e48401ade182446ef78cd73a999f1058a4f3b7ce24b66a8d821"),
    ("R3", "recheck-r3.md", "8122358fe1caea7a89da517f81932feb8ab6016eb2083fc4455b26a4fe28bb3a"),
    ("R4", "recheck-r4.md", "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49"),
    ("R5", "recheck-r5.md", "5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a"),
    ("R6", "recheck-r6.md", "381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9"),
    ("R7", "recheck-r7.md", "92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3"),
]
PLAN = [  # recheck r4..r12 for the inclusion plan: (label, file, raw sha256, bytes, first-line verdict, bound here)
    ("recheck-r4", "recheck-r4.md", "e8a491287bb15ca95bf4f321bf72c4f324d478f7db26cc1e6b36445f06272b49", 11226, "RECHECKED_ACCEPTABLE OPEN0", True),
    ("recheck-r5", "recheck-r5.md", "5fbec3790863bc5ec9ee98a6fb5fa95831d9419f649dafdc3d58c2cf81a1931a", 15484, "CHANGES_REQUESTED S2 1", True),
    ("recheck-r6", "recheck-r6.md", "381ee677d4c70783c8338e652e76c2370a78cfd40f94b9ce482b93d99e40b5f9", 13168, "CHANGES_REQUESTED S2 1", True),
    ("recheck-r7", "recheck-r7.md", "92c082d414224952466ef70b7117606343cc35a19b87433a7ebdefa5095682f3", 23769, "CHANGES_REQUESTED S2 2/S3 3", True),
    ("recheck-r8", "recheck-r8.md", "2b84d21716bdb68c4bb5589c5997f10b7cf21215c19c622b5807cf63dba90b47", 22232, "CHANGES_REQUESTED S2 1/S3 3", False),
    ("recheck-r9", "recheck-r9.md", "d7f03b6950ed7e2ab417ee343d9e114d2934b31bfd413ef33e65ac2525bd35e2", 16285, "CHANGES_REQUESTED S2 1/S3 3", False),
    ("recheck-r10", "recheck-r10.md", "7bed24460062d574ac572a7144e5759a5de06c4777b4b0858395640bf67e68e3", 12542, "HOLD(U2P-R-12 원격 CI 대기) S2 1/S3 1", False),
    ("recheck-r11", "recheck-r11.md", "4822b05ff8dee74d149851f8454247e75545900d4179d739e6ea73d7ef262273", 21046, "HOLD(U2P-R-12: R20·R21 gate CI 3.11 대기) S2 1/S3 3", False),
    ("recheck-r12", "recheck-r12.md", "1889e99935a785c20b7214019272b96b293ce0eed6dfe5765781e1dd52afdfbb", 10303, "ACCEPTABLE(조건부) OPEN0", False),
]
PLACEHOLDERS = ["[공개 대기]", "[FIX-R23 결과 대기]"]
RETIRED = ["[R16 결과 대기]", "[r8 판정 대기]", "[r7 판정 대기]", "[정확25 QA 결과 대기]", "[검토 대기]", "[R22 gate CI 결과 대기]",
           "[CI 결과 대기]", "[HEAVY 결과 대기]", "[봉인 대기]", "[구현 결과 대기]", "[판정 대기]"]
SEP = " ⟫ "

# ---------------------------------------------------------------- boundary ----
B_LINE3 = """이 문서는 U2의 관리 commit 경계를 설명한다. 공개 범위는 정확25파일 = runtime7 + 시험14 + 문서4다(`fix-r22/spec-exact25-r22.json` e0fd033c…). 시험14는 FIX-R5의 8에 root 범위 개정 U2-AM3의 관측 적응3, U2-AM4의 관측 적응1, root 결정 R20 `3_split`의 `tests/property/test_pending_deletion_case_space.py`(depth-4 분할), R21 `T1`의 `tests/integration/test_append_durability_crash.py`를 더한 수다. 작성자 gate tree는 FIX-R17부터 main `ddbb909` 위에 만들었고, 공개 때 root가 그때의 main HEAD 위에 같은 25파일을 다시 얹는다. root는 25파일이 `ddbb909` 이후 main과 공개 대기 사슬의 어느 변경과도 겹치지 않음을 확인했다(2026-12-23T08:18:08Z). 이 판(r5)의 사실 기준은 그 시점 main `8e4e533`이다. FIX-R15까지의 U2 실행 증거(QA tree, 전체 실행 등)는 `cf1e561` 기준 그대로다.

재확인을 받은 마지막 작성자 제출은 FIX-R22(pA, `fix-r22/report.md` 6ee51542…, 제품 변경0, 시험2·safety 문서)다. 비작성자 재확인 r12(pB, `recheck-r12.md` 1889e999…)가 이를 ACCEPTABLE(조건부) OPEN0으로 판정했다. 조건은 U2P-R-12(S2 성능, 공개 차단)다. r12는 root가 통지한 R20 gate `101b1ea`의 원격 CI success3을 근거로 U2P-R-12를 조건부 CLOSED로 두었고, R22 gate `9135500`의 core3.11이 실패하거나 시간 한도로 취소되면 HOLD로 되돌린다고 적었다. 그 뒤 R22 gate의 core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. root는 U2를 HOLD로 되돌렸다(root 기록 2026-12-23T09:06:27Z). 다음 순서는 root 하위 에이전트의 독립 진단 → pA FIX-R23 초안 → root 결정이고, 결과는 [FIX-R23 결과 대기]다. FIX-R16~R22, r8~r12, gate CI의 경과는 아래 'FIX-R16~R22' 절에 있다.

작성은 단계①~④·FIX-R1~R13·FIX-R16~R22가 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB r1~r6(D04 당시 Codex 세션)과 r7~r12(D06에 따라 같은 pane의 다른 Claude 세션)다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 문서 초안은 p9(final은 같은 pane의 이전 Codex 세션, r3~r5는 D06 새 Claude 세션)·검토 p8, 통합·판정은 root다. final 단계의 문서 1단계(`04362291…`, 조립 전 후보3·행 조각·메시지)와 2단계(`e6daf44a…`, 최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z) ACCEPTABLE OPEN0은 그 판에 한정하며 이 판의 검토를 대신하지 않는다. root가 FIX-R5 후보15를 제품 후보로 인수한 뒤 정확19 QA-R1에서 전체 suite·coverage가 실패해 FIX-R6~R22가 이어졌다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). **G04-F3-HOLD는 OPEN_S2**이고 공개 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 문서 검토·공개 tree CI·공개는 별도 게이트다."""

B_SECTION = """## FIX-R16~R22: U2P-R-12 성능·3.11 CI·T1·R22 gate HOLD

FIX-R16(pA, `fix-r16/report.md` a886ca0a…)은 r7의 U2P-R-07~10과 U2P-PERF-01(P1·P2)을 고쳤다. 신규89는 LF·CRLF 89/89, 작성자 변이 묶음은 23/23 KILLED(CONTROL 5/5)였고, isolation I10은 강제 순서로 바꿨다. r8(`recheck-r8.md` 2b84d217…)은 U2P-R-07~10과 PERF-01을 CLOSED로 판정하고 새 S3 U2P-R-11·13·14와 S2 U2P-R-12를 열었다. U2P-R-12는 읽기마다 R 연결을 새로 빌리는 비용이다. r8은 R15 tree `85a16d4`의 CI(run 51079962623) core3.13에서 G05-TRACE depth-4가 시간 한도를 넘은 것(pA `fix-r16/prop-timeout`)을 근거로 이를 열었다. root 결정 R17-RECHECK-R8(`decision-r17-recheck-r8.json` 0cd21d61…)은 R16 gate `2e38575`의 core3.11 FAIL(같은 node timeout)을 입력으로 더해, 이를 공개 차단 S2로 수락하고 읽기당 R 연결 비용을 줄이되 시험 timeout은 올리지 않게 했다. gate는 현재 main 위 정확 tree의 원격 CI다.

FIX-R17(`fix-r17/report.md` 39a336b2…, r9가 인용한 판은 da77bea3… BLOCKED)은 `_library_db.py`에 P-POOL(idle 상한 2)·P-ACQ·P-ID(resolve 생략)를 넣고 U2P-R-11·13·14를 고쳤다. 61 trace 측정에서 BASE 대비 plain은 1.36~1.42배(R16 2.68~2.96배), branch coverage는 1.57~1.9배(R16 2.80~4.11배)였고, identity 확인은 trace당 969회에서 477회로 줄었다. 작성자 변이 24개 중 23 KILLED였고 MP8 1개는 설계상 동치다(r10 수용). FIX-R18(caf4626f…)은 r9의 S3 셋을 고쳤다. `_PLAIN_READ_HEADS`에서 EXPLAIN을 빼 pool 상태 문제를 없앴고(U2P-R-15), 공허한 close 단언(U2P-R-16)과 safety 문서(U2P-R-17)를 고쳤다. R18의 별도 gate는 두지 않았다.

FIX-R19(4d4ab019…, BLOCKED: root 결정 요청 3건)의 (A)는 identity 확인 비용을 줄였다. `_DatabaseIdentity.check`는 DB 파일의 `os.lstat` 1회, 마지막 구성 요소, (dev, ino) 비교만 하고, 조상 전체를 보는 `check_path`는 결속 시점(owner 생성의 `read`와 connect 앞뒤의 `_open`)에만 한다. 의미 변화는 하나다. 같은 파일을 가리키는 조상 junction을 사용 때가 아니라 결속 때만 거부한다. trace당 stat+lstat은 BASE 4,257회, R18 8,656회(×2.03), R19 5,362회(×1.26)였고, `check_path`는 308 / 649 / 375회였다. root 결정 R20(`decision-r20.json` 22d25708…) `1_A`가 이를 수락했다. pB r11은 R18 대비 바뀐 의미가 '조상 junction → 같은 파일' 하나뿐임을 확인했고, 변이 M-A6의 생존은 사실상 동치로 보아 발견으로 세지 않았다.

FIX-R20(678758e6…)의 (P)는 관리 사전 검증(`_health_authority`의 `_journal_prefetch(fresh=True)`)을 기억(`_health_verified`)이 현재일 때 생략한다. 재사용 조건은 같은 세대, 그 뒤 게시 없음, 같은 index 객체, settled, 실패 기억 없음, `memo.journal is not None`, stamp가 `_intent_stamp`·현재 `_journal_stamp()` 둘 다와 같음(stat 오류면 재사용하지 않음), history 있음·열림이다(R22판 `fix-r22/safety.md` §8). 결정 시점 재확인에 실패하면 HISTORY_UNAVAILABLE이다. journal 본문 읽기는 trace당 8.0회에서 2.5회로 줄었지만 HEAVY 합계 시간에는 차이가 보이지 않았다(R19 190.7초, R20 191.3초). 결정 R20 `2_P`가 채택했다. 같은 판의 depth-4 분할(결정 `3_split`)은 한도 증가가 아니라 node당 작업량 조정이다. `DEPTH4_SHARDS = 4`로 depth-4 trace를 4 node(`G05-TRACE-depth-4-shard-{k}of4`)로 나누고, census node가 크기 [601, 600, 600, 600]·합 2,401·중복 0을 단언한다. 선언 trace 분모 2,801과 worker당 600초는 그대로이고 depth node는 5개에서 8개가 됐다. 이 분할 시험 파일이 정확 범위의 24번째 파일이다. 결정 `4_lane`(lane 분리)은 R20 정확 tree CI가 그래도 3.11 한도를 넘을 때만 하기로 미뤘다.

R19 gate `f94c67f`의 core3.11은 depth-4는 통과했지만 G17-C-067~069(2트랙, stage 10, kill·sync-prefix·tear)에서 `blocks.jsonl`이 없어 시험의 `journal.stat()`가 FileNotFoundError로 실패했다(3/31,370). FIX-R21(dfcf3c59…, BLOCKED)의 분석(`fix-r21/analysis.md` d8bee15f…)에 따르면 U2는 생성 순서(mkdir → pcm → journal, `storage/chunks.py`)를 바꾸지 않았다. 바뀐 것은 상대 타이밍이고, checkpoint 뒤에 파일이 생기는 비율이 BASE 0/30, R19·R20 각 18/30이었다. 이 경쟁은 BASE fixture 구조에도 있다(3.11에서 창이 더 길다는 것은 정적 추정이다). 강제 재현에서 원래 oracle은 BASE·R19·R20 모두 FileNotFoundError ×3이었다. root 결정 R21(`decision-r21.json` 4030645f…)은 제품 대안을 채택하지 않고 시험 oracle T1을 채택했다. snapshot 기록이 0건인 writer 폴더에 한해 pcm이나 journal이 없어도 받아들이며, 그 writer는 sequence를 내지 않는다. 분모·손 기대·한도는 그대로이고 이 시험 파일이 25번째 파일이다. stage 14에서 pcm 생성과 journal 생성 사이를 결정적으로 kill하는 6행(T2)은 U2 공개 뒤 별도 단위 G17-C-STAGE14다.

FIX-R22는 r11의 S3 셋을 고쳤다. U2P-R-19는 safety §8 서술의 정밀도다. 조건 목록에 `memo.journal is None`이 빠졌고, 게시 지점 근거(세대 조건, MR20-P4 동치 근거 포함)를 바로잡았으며, '범위 밖' 서술을 고쳤다. U2P-R-20은 (P) 조건 행 P9(`memo.journal is None`)·P10(stamp stat 오류)이다. U2P-R-21은 T1의 음성 대조다. 기록이 있는 writer의 파일이 없으면 거부하는 `T1_REFUSAL`과 상시 행 2개를 더했다(r11 대조에서는 T1 단언이 없으면 마지막 기록 writer의 journal 손실 2/4가 통과했다). 작성자 변이 M-P9·M-P10·M-T1은 3/3 KILLED였고, r12에서 M-T1b·M-T1c까지 KILLED였으며 r11 대조 16행은 R22 tree에서 16/16 PASS였다. root 결정 R22(`decision-r22.json` 421990f4…)는 U2P-R-12를 R20/R21 gate CI 3.11 결과까지 HOLD로 두고, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 갖는다고 정했다. r12는 root 지시(r66)에 따라 R20 결과만으로 U2P-R-12를 조건부 종결했다. 그 뒤의 R21 gate `18f9ca0` core3.11은 G17-C-076의 actor ready timeout 30초(빈 로그)와 C-077·078의 FileExistsError 연쇄로 실패했다.

R22 gate `9135500`의 core3.13은 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 냈고, 그것이 DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED로 이어져 녹음 저장이 멈췄다. U2가 들여온 경로에서 시간 만료가 녹음 저장을 멈춘 것이다. 원본 미디어는 보존됐다(오류 code 이름). root는 U2를 HOLD로 되돌렸고(root 기록 2026-12-23T09:06:27Z), 다음 순서는 root 하위 에이전트의 독립 진단 → pA FIX-R23 초안 → root 결정이다. FIX-R23과 그 재확인·gate 결과는 [FIX-R23 결과 대기]다.

작성자 gate tree의 원격 CI는 다음과 같다(root 기록, 문서 작성자의 원격 조회0).

| gate(작성자 판) | parent | core3.11 | core3.13 | optional |
| --- | --- | --- | --- | --- |
| R16 `2e38575`, run 51139185635 | fb6c500 | FAIL: G05-TRACE depth-4 timeout(1 failed/31,327 passed), coverage 단계 미도달 | success | 기록 없음 |
| R17 `fb55c83`, run 51224546720 | ddbb909 | FAIL: depth-4 node가 10분 한도를 넘음(03:34Z), teardown 연쇄, job 120분에 취소(04:05Z) | success | success |
| R18 | — | 별도 gate 없음(작성자는 R17 CI가 R18에도 해당한다고 보고 재실행 여부를 root에 넘김) | — | — |
| R19 `f94c67f` | ddbb909 | FAIL 3/31,370: G17-C-067~069 FileNotFoundError(depth-4 PASS) | 기록 없음 | 기록 없음 |
| R20 `101b1ea` | ddbb909 | success | success | success |
| R21 `18f9ca0` | ddbb909 | FAIL: G17-C-076 actor ready timeout 30초(빈 로그), C-077·078 FileExistsError 연쇄 | 기록 없음 | 기록 없음 |
| R22 `9135500` | ddbb909 | 결과 미기록 | FAIL: GS06-W-020 `register_chunk` commit의 `_PermitExpired` → 녹음 저장 중단 | 기록 없음 |

R19~R22 gate의 run ID는 root 기록에 없다(R21·R22 결과는 root 기록 2026-12-23T09:06:27Z). R15 tree `85a16d4`의 run 51079962623 core3.13도 G05-TRACE depth-4 subprocess timeout 1건과 UI 영수증 결함 6건(G11-UB-43~48, 뒤의 TEST-UI-RECEIPT-02)으로 실패했다. U2P-R-12는 r8 OPEN(S2) → r9 검증 대기 → r10 CI 대기 → r11 HOLD → r12 조건부 CLOSED로 바뀌었다. 단위 U2는 그 뒤 R22 gate core3.13 실패로 HOLD다.

"""

BOUNDARY_EDITS = [
    ("line", 3, "이 문서는 main `fb6c500b7e314ba69c5c583af98741c73f3930ba` 위 U2의", B_LINE3),
    ("sub", "FIX-R12~R15 보고에는 profile 수치가 없고, FIX-R16은 [R16 결과 대기]다.",
     "FIX-R12~R22 보고에는 이 형식(Δ·E_max·F)의 전체 CRLF suite profile 수치가 없다(FIX-R16의 isolation I10 강제 순서 변경은 아래 FIX-R16~R22 절)."),
    ("sub", 'r7은 이것이 "Capture paths unchanged"와 어긋난다고 보았고, stop 경로는 예외를 DEFERRED로 처리해 원본 손실은 관측하지 못했다.',
     'r7은 이것이 "Capture paths unchanged"와 어긋난다고 보았다. 원본 손실은 없고 fail-closed 거부·복구 지연으로 나타나며, 전제 조건이 좁아 자연 발생 재현은 관측하지 못했다.'),
    ("sub", "구현 충족은 [R16 결과 대기], 재확인은 [r8 판정 대기]다.",
     "FIX-R16이 그 조건을 적용했다. r8은 r7 capture probe를 byte 그대로 R16에서 돌려 3/3 PASS(LF·CRLF, R15는 0/3)를 확인했고, capture에서도 경합 재시도하는 독립 변이(r7 M05와 같은 의미)를 L21이 잡아 U2P-R-07을 CLOSED로 판정했다(`recheck-r8.md` 2b84d217… :23·:40~41)."),
    ("sub", "경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이며 FIX-R6~R15에서 formal ID·분모를 바꾸지 않았다. 시험 파일은 U2-AM3의 관측 적응3(`test_blocked_reason_flow.py`·`test_publication_case_space.py`·`test_track_health.py`)과 U2-AM4의 close ACK 관측 적응1(`test_deletion_history_authority.py`)을 더해 12개다.",
     "경우의 수는 L24/A12/D12/I14/P24=기능86과 감사3이며 FIX-R6~R22에서 formal ID·분모를 바꾸지 않았다(FIX-R16 보고 '새 파일 0, 새 시험 ID 0, 분모 89(기능 86 + 감사 3) 불변'). FIX-R17~R22는 그 밖의 회귀·조건 행을 더했다: R17 RP 28 node와 L21 안의 R-11 52행, R19 6 node, R20 (P) P1~P8·depth-4 census 1·shard 4(선언 trace 분모 2,801 불변, depth node 5→8), R22 4 node(R20-P9·P10, G17 T1 음성 대조 2). 시험 파일은 U2-AM3의 관측 적응3(`test_blocked_reason_flow.py`·`test_publication_case_space.py`·`test_track_health.py`), U2-AM4의 close ACK 관측 적응1(`test_deletion_history_authority.py`), root 결정 R20의 `tests/property/test_pending_deletion_case_space.py`, R21의 `tests/integration/test_append_durability_crash.py`를 더해 14개다."),
    ("sub", "FIX-R16 후보의 정확 tree QA는 [R16 결과 대기]다.",
     "FIX-R16부터는 로컬 정확 tree QA 대신 root가 작성자 gate tree의 원격 CI(core 3.11·3.13·optional, 전체 suite·coverage 단계 포함)를 돌렸다. 결과는 아래 FIX-R16~R22 절의 gate 표에 있다."),
    ("sub", "구현은 [R16 결과 대기], 재확인은 [r8 판정 대기]다. 지원 규모에 따른 S1 상향 임계는 정해지지 않았다.",
     "FIX-R16이 P1(`_db_intents`, 페이지당 한 문장)·P2(감사 `fetchall` 1회)를 적용했다. 작성자 측정은 N=8,000 생성자 직후 첫 목록 1.458초 성공(R15는 19.3초 뒤 거부), N=1,000 0.135초(R15 4.44초)였다. r8은 독립 측정 N=8,000 0.693초 성공(R15는 11.2초 뒤 거부)과 DATABASE_REPLACED 탐지 약화 없음을 확인하고 U2P-PERF-01을 CLOSED로 판정했다(root 판정 범위 P1·P2). 남은 읽기당 R 연결 비용은 r8이 U2P-R-12(S2)로 따로 열었다(아래 절). 지원 규모에 따른 S1 상향 임계는 정해지지 않았다."),
    ("sub", "관측 지점만 바꿨고 입력·손 oracle·ID·분모는 그대로다.",
     "AM3·AM4 적응은 관측 지점만 바꿨고 입력·손 oracle·ID·분모는 그대로다. R20 분할은 depth-4 node ID를 shard 4개와 census로 바꿨고(선언 분모·손 기대·한도 불변), R21 T1은 G17 시험 oracle의 공백을 메웠다(분모·손 기대·한도 불변)."),
    ("insert_before", "## DDL·시험·남은 게이트", B_SECTION),
    ("sub", "→ r8 [r8 판정 대기] 순이다.",
     "→ r8 `2b84d217…` CHANGES_REQUESTED(07~10·PERF-01 CLOSED, 새 R-11·13·14 S3·R-12 S2) → r9 `d7f03b69…` CHANGES_REQUESTED(11·13·14 CLOSED, 새 15~17 S3) → r10 `7bed2446…` HOLD(15~17 CLOSED, MP8 동치 수용, 새 18 S3) → r11 `4822b05f…` HOLD(18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19~21 S3) → r12 `1889e999…` ACCEPTABLE(조건부) OPEN0(19~21 CLOSED, R-12 조건부 CLOSED) 순이다."),
    ("sub", "r7 K4/SURVIVED1은 각각 당시 source 결과이며 합산하지 않는다.",
     "r7 K4/SURVIVED1, r8 독립 M05 KILLED, r10 M-a·M-b·M-c KILLED, r11 M-A6 생존(동치 관찰)·M-P9·M-P10 생존(U2P-R-20), r12 M-P9·M-P10·M-T1·M-T1b·M-T1c KILLED는 각각 당시 source 결과이며 합산하지 않는다."),
    ("sub", "결과는 [R16 결과 대기]다. 문서 r4를 포함한 정확 공개 tree의 full/coverage7/wheel·실제3.11·새 같은 SHA CI·실장비·음성·모델·vault·전원 장애 검증은 이 문서 작성 시점 NOT RUN이며, 공개 SHA와 CI는 [R16 결과 대기]다.",
     "FIX-R16이 R16-T01·T05·T06a·T07·T08·T10과 R16-M05-A/B/C 행으로 이를 채웠고 r8이 U2P-R-10을 CLOSED로 판정했다. 문서 r5를 포함한 공개 tree의 같은 SHA CI와 실장비·음성·모델·vault·전원 장애 검증은 이 문서 작성 시점 NOT RUN이다. 작성자 gate tree의 원격 CI는 위 FIX-R16~R22 절의 표에 있고, 공개 SHA와 같은 SHA CI는 [공개 대기]다."),
]

# ------------------------------------------------------------------- cases ----
C_LINE1200 = """공개 범위는 runtime7+시험14+문서4=정확25파일이다(`fix-r22/spec-exact25-r22.json` e0fd033c…). 시험14는 FIX-R5의 8에 U2-AM3의 관측 적응3, U2-AM4의 관측 적응1, root 결정 R20의 depth-4 분할 파일(`tests/property/test_pending_deletion_case_space.py`), R21의 T1 파일(`tests/integration/test_append_durability_crash.py`)을 더한 수다. 작성자 gate tree는 FIX-R17부터 main `ddbb909` 위에 만들었고, 공개 때 root가 그때의 main HEAD 위에 같은 25파일을 다시 얹는다(root 확인: `ddbb909` 이후 main·공개 대기 사슬과 겹침0, 2026-12-23T08:18:08Z). 이 판(r5)의 사실 기준은 main `8e4e533`이다. 아래 FIX-R15까지의 U2 실행 증거는 `cf1e561` 기준 그대로다. 의존 단위 TEST-G16S-AUDIT-01(시험1·사례 문서1·검토 문서1)은 별도 단위로 main `fb6c500`으로 공개됐다(parent `cf1e561`, 3파일, root 공개 기록 fleet 2026-12-22T17:38:59Z, 같은 SHA 후보 CI `51096229121` success3). 구현은 단계①~④·FIX-R1~R13·FIX-R16~R22가 pA, FIX-R14·R15가 root(D05 직접 작성)다. 제품 검토는 pB(r1~r6 D04 당시 Codex 세션, r7~r12 D06 Claude 세션), 문서 초안 p9(final은 같은 pane의 이전 Codex 세션, r3~r5는 D06 새 Claude 세션)/검토 p8, 공개는 root다. 같은 모델 사이의 검토는 D06 예외이며 인간 전문가나 실장비 검증을 대체하지 않는다. 재확인을 받은 마지막 작성자 제출은 FIX-R22(`fix-r22/report.md` `6ee51542…`)이고, r12(`recheck-r12.md` `1889e999…`)가 ACCEPTABLE(조건부) OPEN0으로 판정했다(조건: U2P-R-12, R22 gate core3.11). 그 뒤 R22 gate의 core3.13 실패(GS06-W-020, U2가 들여온 경로의 permit 만료로 녹음 저장 중단)로 root가 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z, 아래 '현재 상태'). FIX-R23은 [FIX-R23 결과 대기]다. FIX-R15 `fix-r15/candidate/`19파일과 report 현재 raw `bc3228b284c80c1abe30cf7e7229e88bbf08075bd5ece7f2ac62a948093782c9`(작성 시점 판 `63b7af5f…`는 D08 백업 commit `fa4c3e0`), FIX-R5 `fix-r5/candidate/`15파일과 report `f706ed4ec4235bd3fa3358f9d0cd31c6daefaadfaf2047f0a544403ffa1bd080`은 아래 이력의 당시 입력이다. 이 절은 BASE 뒤 append이고 §16 FIX5·§18 B안 및 원 실패를 소급 고치지 않는다. final 단계의 문서 1단계 p8 `04362291…`(조립 전 후보3·행 조각·메시지)와 2단계 `e6daf44a…`(최종 문서 delta와 원문 조립, fleet 2026-12-03T05:38Z)는 ACCEPTABLE OPEN0이었다. 그 뒤의 r3은 p8 검토 `b843c012…` CHANGES_REQUESTED, r4·r4b는 p8 재확인 `ee5f1d71…` CHANGES_REQUESTED(S3 8)였고, 이 판(r5)의 검토는 별도다."""

C_R8_ROWS = """| recheck-r8 `2b84d217…` / FIX-R16 | probes18 18/18, r8 probe 55/57(실패 2건 = U2P-R-11), 원 GS02 24/24, 독립 M05 KILLED, D08 20/20, 신규89 CRLF 89/89 | 07~10·PERF-01 CLOSED, 새 R-11·13·14 S3·R-12 S2 CHANGES_REQUESTED. 전체·coverage·wheel은 root의 gate 원격 CI |
| recheck-r9~r12 / FIX-R17~R22 | 아래 'FIX-R16~R22와 재확인 r8~r12' 절 | 같은 절 |"""

C_MUT_ROWS = """| r8 독립 M05(capture에서도 경합 재시도) | L21 FAIL, KILLED. 작성자 묶음 23/23 요약도 직접 대조 |
| r10 M-a·M-b·M-c | KILLED |
| r11 M-A6((A)의 의미 변형) | SURVIVED. 사실상 동치로 보아 발견으로 세지 않음 |
| r11 M-P9·M-P10((P) 조건 제거) | 작성자 행 14개를 모두 통과해 SURVIVED → U2P-R-20 |
| r12 M-P9·M-P10·M-T1·M-T1b·M-T1c | 의도한 행에서만 FAIL, KILLED |"""

C_SECTION = """### FIX-R16~R22와 재확인 r8~r12

설계·성능·CI 측면의 경과는 [관리 commit 경계](../implementation/g04-management-commit-boundary.md)의 'FIX-R16~R22' 절에 있다. 이 절은 시험·변이·재확인 결과만 적는다.

| 작성자 제출(pA) | 첫 줄 | 시험 변화 | 작성자 실행·변이 |
| --- | --- | --- | --- |
| FIX-R16 `a886ca0a…` | REVIEW_READY | 새 node 0(분모89 불변). lanes L21에 부분 경로 R16-C/Q/D/P/N/R/T/M05, isolation I10 강제 순서 | 신규89 LF·CRLF 89/89, 변이 23/23 KILLED·CONTROL 5/5, probe 18/18·r7b 5/5. 관찰 R16-OBS-D08 1회 실패 |
| FIX-R17 `39a336b2…`(r9 인용판 `da77bea3…` BLOCKED) | REVIEW_READY | RP 28 node, L21 안의 R-11 52행, isolation R-13(Δ)·R-14(D08 두 순서)·lane_map_audit | 관련 18 모듈 2,754 LF·CRLF PASS, 변이 23/24 KILLED(MP8 동치) |
| FIX-R18 `caf4626f…` | REVIEW_READY | 새 node 0, 바뀐 node 2(RP-C05 확장, lane-audit 단계별 양성 단언) | rows LF 2/2·CRLF 3/3, modA 638/638·modD 383/383, 변이 MR15·MR16a·MR16b 3/3 KILLED |
| FIX-R19 `4d4ab019…` | BLOCKED(결정 요청 3건) | 새 node 6, 바뀐 node 1(RP-H01) | A~E 2,760/2,760 LF·CRLF, 변이 7/7 KILLED(CONTROL 34/34) |
| FIX-R20 `678758e6…` | REVIEW_READY | (P) P1~P8, depth-4 census 1, depth-4 1 node → shard 4(depth node 5→8, 선언 분모 2,801 불변), 24번째 파일 | rows 16/16, A~E 2,768/2,768 LF·CRLF, 변이 KILLED 9·SURVIVED 1(MR20-P4 동치), HEAVY shard 47.3~48.8초(합 191.3초) |
| FIX-R21 `dfcf3c59…`(analysis `d8bee15f…`) | BLOCKED → root T1 채택 | 새 node 0, 25번째 파일에 T1 | G17 모듈 LF 120/120·CRLF 120/120, probe의 checkpoint 뒤 생성 비율 BASE 0/30·R19 18/30·R20 18/30 |
| FIX-R22 `6ee51542…` | REVIEW_READY | 새 node 4(R20-P9·P10, G17-T1-NEG 2) | rows-lf 132/132, G17 CRLF 122/122, mod-A 654/654 LF·CRLF, 변이 M-P9·M-P10·M-T1 3/3 KILLED(CONTROL 132/132) |

formal 기능86+감사3 분모와 손 기대는 FIX-R22까지 그대로다. 위 새 node는 그 밖의 회귀·조건 행이다. T1은 시험 oracle의 공백을 메운 root 결정 R21이며, 기존 G17 손 기대의 약화가 아니다(기록이 있는 writer는 여전히 파일이 있어야 하고, 그 음성 대조가 R22의 `T1_REFUSAL` 행이다).

| 재확인(pB) | 첫 줄 | CLOSED | 새 발견 |
| --- | --- | --- | --- |
| r8 `2b84d217…` / FIX-R16 | CHANGES_REQUESTED S2 1/S3 3 | U2P-R-07~10, U2P-PERF-01(P1·P2 범위) | U2P-R-11·13·14(S3), U2P-R-12(S2) |
| r9 `d7f03b69…` / FIX-R17 | CHANGES_REQUESTED S2 1/S3 3 | U2P-R-11·13·14 | U2P-R-15·16·17(S3), R-12 검증 대기 |
| r10 `7bed2446…` / FIX-R18 | HOLD(U2P-R-12 원격 CI 대기) S2 1/S3 1 | U2P-R-15~17, MP8 동치 수용 | U2P-R-18(S3) |
| r11 `4822b05f…` / FIX-R19·R20 | HOLD(U2P-R-12: R20·R21 gate 3.11 대기) S2 1/S3 3 | U2P-R-18, (A)·E1·W·(P)·분할 수용 | U2P-R-19·20·21(S3) |
| r12 `1889e999…` / FIX-R22 | ACCEPTABLE(조건부) OPEN0 | U2P-R-19~21, U2P-R-12 조건부 | 없음 |

r8 실행은 probes18 18/18, r8 probe 55/57(실패 2건이 U2P-R-11), 원 GS02 24/24, 독립 M05 KILLED, D08 20/20, 신규89 CRLF 89/89였다. r12 실행은 R22 gate tree LF·CRLF 132/132, M-P9·M-P10·M-T1·M-T1b·M-T1c KILLED, r11 대조 16행 16/16 PASS였다. pB는 `gh` 인증이 없어 원격 CI 결과를 root 통지로 받았다(`recheck-r12.md` :103). R21·R22 gate 실패와 U2 HOLD는 경계 문서의 절과 아래 '현재 상태'에 있다.

"""

C_LINE1435 = """재확인을 받은 마지막 작성자 제출은 FIX-R22(`fix-r22/report.md` `6ee51542…`)이고, r12(`recheck-r12.md` `1889e999…`)가 ACCEPTABLE(조건부) OPEN0으로 판정했다. U2P-R-01~04는 독립 검토 이력상 CLOSED, U2P-R-05는 r6에서 writer 중단 원인 정정이 확인돼 OPEN 집계에서 빠졌다. U2P-R-06은 r7, U2P-R-07~10·U2P-PERF-01은 r8, U2P-R-11·13·14는 r9, U2P-R-15~17은 r10, U2P-R-18은 r11, U2P-R-19~21은 r12에서 CLOSED다. U2P-R-12(S2)는 r12에서 조건부 CLOSED였다(조건: R22 gate core3.11). 그러나 R22 gate `9135500`의 core3.13이 GS06-W-020에서 실패했다. sealer의 `register_chunk` commit이 U2의 `_without_root` 경로에서 `_PermitExpired`를 내 녹음 저장이 멈췄다(DELETION_HISTORY_UNAVAILABLE → STORAGE_FAILED_PARTIAL_MEDIA_PRESERVED). R21 gate `18f9ca0`의 core3.11도 G17-C-076 actor ready timeout과 C-077·078 FileExistsError 연쇄로 실패했다. root는 U2를 HOLD로 되돌렸고(2026-12-23T09:06:27Z), 다음 순서는 root 하위 에이전트의 독립 진단 → pA FIX-R23 초안 → root 결정이다. FIX-R23과 그 재확인·gate는 [FIX-R23 결과 대기]다. 정확25 QA(`fix-r15/qa-exact25-r1`)는 정적 단계 뒤 메모리 부족으로 강제 중단됐고(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록) 다시 실행하지 않았다. FIX-R16부터는 root가 작성자 gate tree를 원격 CI로 돌렸다(gate 표는 경계 문서의 'FIX-R16~R22' 절). 공개 SHA·같은 SHA CI는 [공개 대기]다. 문서 r5 검토는 별도이며, 실장비·음성·모델·vault·전원 장애 검증은 이 절 작성 시점 NOT RUN이다. **G04-F3-HOLD OPEN_S2 유지**, 해소 후보는 이 단위 공개 예정이며 공개 tree·같은 SHA CI 성공 뒤 다음 단위에서 종결 기록한다. 공개 inspector는 별도 U0 PARTIAL·UD-INSPECTOR-01 사용자 결정 대기/P1 HOLD다."""

CASES_EDITS = [
    ("line", 1200, "공개 기준은 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`다.", C_LINE1200),
    ("line", 1316, "| recheck-r8 / FIX-R16 | [r8 판정 대기] | [r8 판정 대기] |", C_R8_ROWS),
    ("line", 1409, "| r8 / FIX-R16 | [r8 판정 대기] |", C_MUT_ROWS),
    ("line", 1435, "재확인을 받은 마지막 작성자 제출 FIX-R15는 r7에서 CHANGES_REQUESTED였다.", C_LINE1435),
    ("sub", "고치기로 했다(아래 r7 절). 구현은 [R16 결과 대기], 재확인은 [r8 판정 대기]다.",
     "고치기로 했다(아래 r7 절). FIX-R16이 P1·P2를 적용했고 r8이 CLOSED로 판정했다. 남은 읽기당 R 연결 비용은 U2P-R-12다(아래 'FIX-R16~R22와 재확인 r8~r12' 절)."),
    ("sub", "FIX-R16(pA) 구현과 시험 결과는 [R16 결과 대기], 재확인 r8(pB)은 [r8 판정 대기]다.",
     "FIX-R16~R22와 재확인 r8~r12는 다음 절에 있다."),
    ("insert_before", "### 현재 상태와 남은 게이트", C_SECTION),
]

# ------------------------------------------------------------------ review ----
R_LINE3 = """이 단위는 runtime7·시험14·문서4=정확25파일이다(`fix-r22/spec-exact25-r22.json` e0fd033c…). 작성자 gate tree는 FIX-R17부터 main `ddbb909` 위에 만들었고, 공개 때 root가 그때의 main HEAD 위에 같은 25파일을 다시 얹는다(root 확인: `ddbb909` 이후 main·공개 대기 사슬과 겹침0, 2026-12-23T08:18:08Z). 이 판(r5)의 사실 기준은 main `8e4e533`이다. FIX-R15까지의 U2 실행 증거는 `cf1e561` 기준 그대로다. 구현은 단계①~④·FIX-R1~R13·FIX-R16~R22가 pA, FIX-R14·R15가 root(D05 직접 작성)다. 비작성자 제품 검토는 pB, 문서 초안 p9/검토 p8, 최종 판정/공개는 root다. 원 r1과 재확인 r2~r12는 서로 다른 후보 hash의 기록이며 원 S1/S2 발견·실패를 후속 판정으로 덮지 않는다. G04-F3-HOLD의 OPEN_S2는 공개 tree·같은 SHA CI 성공 뒤 다음 단위의 종결 기록 전까지 유지한다."""

R_LINE5 = """검토 세션 기록: r1~r6은 D04 당시 w5:pB의 Codex 세션이 썼다. r7~r12는 D06(2026-12-22)에 따라 같은 pane의 다른 세션인 Claude 세션 w5:pB가 썼다. r7이 본 변경의 작성자(R12/R13 pA, R14/R15 root)와 r8~r12가 본 FIX-R16~R22의 작성자(pA)는 모두 검토 세션과 다른 세션이다. 그러나 같은 모델(Claude) 사이의 검토는 D06 예외로 기록한다. 이 검토는 인간 전문가나 실장비 검증을 대체하지 않는다. 이 머리말의 초안 작성자도 같은 pane(w5:p9)의 다른 세션이다(final은 이전 Codex 세션, r3~r5는 D06 새 Claude 세션)."""

R_DECISIONS = """  - R17-RECHECK-R8 `decision-r17-recheck-r8.json` 0cd21d61…(U2P-R-12 공개 차단 S2 수락: 읽기당 R 연결 비용을 줄이고 시험 timeout은 올리지 않음, R-11·13·14 S3, gate는 현재 main 위 정확 tree 원격 CI)
  - R20 `decision-r20.json` 22d25708…((A) 수락, (P) 채택, depth-4 분할 채택으로 24파일, lane 분리는 R20 CI가 그래도 3.11 한도를 넘을 때만)
  - R21 `decision-r21.json` 4030645f…(시험 oracle T1 채택으로 25파일, 제품 대안 불채택, T2는 U2 공개 뒤 G17-C-STAGE14)
  - R22 `decision-r22.json` 421990f4…(r11 S3 셋 수정 지시, U2P-R-12는 R20/R21 gate 3.11 결과까지 HOLD, R22가 시험·문서만 바꾸면 R22 정확 tree가 자기 gate를 가짐)
  - FIX-R18·R19의 근거는 별도 결정 파일이 아니라 root 배정(fleet r31·r42)이다"""

R_LINE26 = """- 작성자 제출 FIX-R6~R22(`build/g04-f3-hold-u2-implementation/`): R6 76c7bfca…, R6-CONT d384bcf5…, R6-AM3 1989d81d…, R7 8af243c4…, R8 8c68a040…, R9 b53792a0…, R9-CONT 071a881b… REVIEW_READY, R10 5f4f1093…, R11 10a74d7c… REVIEW_READY, R12 0c25954c…, R13 e2594b7b…, R14 f5351779…(root), R15 현재 bc3228b2…(root, PENDING. 작성 시점 판 63b7af5f…는 D08 백업 commit `fa4c3e0`에 있고, 차이는 AUD-R1-01 문구 정정), R16 a886ca0a… REVIEW_READY, R17 39a336b2… REVIEW_READY(r9가 인용한 판 da77bea3…는 BLOCKED), R18 caf4626f… REVIEW_READY, R19 4d4ab019… BLOCKED(결정 요청 3건), R20 678758e6… REVIEW_READY, R21 dfcf3c59… BLOCKED(분석 `fix-r21/analysis.md` d8bee15f…, root T1 채택), R22 6ee51542… REVIEW_READY. 원 FAIL/INVALID와 이전 봉인은 각 fix의 prior-submission과 원 경로에 남아 있다."""

R_LINE32 = """- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`: 정적 단계 뒤 메모리 부족으로 강제 중단(RESOURCE, fleet 2026-12-22T15:01:39Z 진행 기록·15:15:32Z 자원 기록), 재실행하지 않았다. FIX-R16부터는 로컬 정확 tree QA 대신 root가 작성자 gate tree를 원격 CI로 돌렸다: R16 `2e38575` run 51139185635(core3.11 FAIL depth-4 timeout, core3.13 success), R17 `fb55c83` run 51224546720(core3.11 FAIL depth-4 10분 한도·job 120분 취소, core3.13·optional success), R19 `f94c67f`(core3.11 FAIL G17-C-067~069), R20 `101b1ea`(success3), R21 `18f9ca0`(core3.11 FAIL G17-C-076 actor ready timeout·C-077·078 FileExistsError 연쇄), R22 `9135500`(core3.13 FAIL GS06-W-020: `register_chunk` commit의 `_PermitExpired`로 녹음 저장 중단, U2가 들여온 경로). 이에 따라 root는 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). FIX-R23은 [FIX-R23 결과 대기]다."""

R_ROWS46 = """| recheck-r8 `2b84d217…` | CHANGES_REQUESTED(S2 1/S3 3). 07~10·PERF-01 CLOSED(capture probe 3/3, 독립 M05 KILLED, N=8,000 첫 목록 0.693초). 새 U2P-R-12 S2(읽기당 R 연결 비용, 공개 차단)·11·13·14 S3 |
| recheck-r9 `d7f03b69…` | CHANGES_REQUESTED(S2 1/S3 3). 11·13·14 CLOSED, 새 15(EXPLAIN과 pool 상태)·16(공허한 close 단언)·17(safety 문서) S3, 12 검증 대기 |
| recheck-r10 `7bed2446…` | HOLD(U2P-R-12 원격 CI 대기, S2 1/S3 1). 15~17 CLOSED, MP8 동치 수용, 새 18 S3(safety 문서 줄 번호) |
| recheck-r11 `4822b05f…` | HOLD(U2P-R-12: R20·R21 gate 3.11 대기, S2 1/S3 3). 18 CLOSED, (A)·E1·W·(P)·depth-4 분할 수용, 새 19(safety §8 서술 정밀도: 조건 목록·근거·'범위 밖')·20((P) 조건 행 둘)·21(T1 음성 대조) S3 |
| recheck-r12 `1889e999…` | ACCEPTABLE(조건부) OPEN0. 19~21 CLOSED. U2P-R-12는 R20 gate 101b1ea success3을 근거로 조건부 CLOSED, R22 gate 9135500의 core3.11이 실패하거나 시간 한도로 취소되면 HOLD |"""

R_LINE48 = """root는 r4 판정과 FIX-R5 report f706ed4e…/seal04a27072…를 근거로 `fix-r5/candidate/`15파일을 제품 후보로 인수했었다. 그 뒤 정확19 QA-R1이 실패해 FIX-R6~R22가 이어졌다. r5·r6은 각각 새 S2로, r7은 새 S2 2건과 S3 3건으로 CHANGES_REQUESTED였다. root는 R16-RECHECK-R7으로 r7 발견을 수락했고, r8의 U2P-R-12를 R17-RECHECK-R8로 공개 차단 S2로 수락했다. 그 뒤 R20·R21·R22 결정으로 (A)·(P)·depth-4 분할·T1이 정해졌고, r12가 FIX-R22를 ACCEPTABLE(조건부)로 판정했다. 그러나 R22 gate의 core3.13이 GS06-W-020(U2 경로의 permit 만료로 녹음 저장 중단)에서 실패해 root가 U2를 HOLD로 되돌렸다(2026-12-23T09:06:27Z). FIX-R23과 그 재확인은 [FIX-R23 결과 대기]다. root의 제품 후보 인수 기록은 FIX-R5 뒤로 없다. root의 계약 결정①·②, R12-ACK01·R13HAND01·R16-RECHECK-R7·R17-RECHECK-R8·R20·R21·R22는 원 판정대로 기록하며 그 수정을 단순 관측 정정으로 축소하지 않는다. 제품 후보 인수는 문서/공개 tree/같은 SHA CI·공개 승인이나 G04-F3-HOLD 종결을 대신하지 않는다."""


def review_plan() -> str:
    rows = []
    for label, name, digest, size, verdict, bound in PLAN:
        raw = (REPO / "build/g04-f3-hold-u2-product-review" / name).read_bytes()
        assert sha(raw) == digest and len(raw) == size and b"\r" not in raw, name
        reject_build_links(raw)
        state = "결속됨(byte 확인)" if bound else "미결속 — root가 공개 때 덧붙임"
        rows.append(f"| {label} | `{digest}` | {size} | {verdict} | {state} |")
    return ("\n원문 수록 계획(recheck-r4~r12, 수록은 root):\n\n"
            "| 원문 | raw SHA256 | bytes | 첫 줄 판정 | 이 후보 |\n| --- | --- | ---: | --- | --- |\n"
            + "\n".join(rows) + "\n\n"
            "- 형식은 위 R1~R7과 같다. 각 원문 앞에 `\\n\\n## Product review Rn - verbatim\\n\\n`을 두고 원문을 byte 그대로 붙이며, 마지막 원문 뒤는 EOF다. r8~r12 원문은 모두 LF이고 build Markdown 링크가 없다(작성자 확인).\n"
            "- root는 덧붙인 뒤 각 원문 위치의 sha256이 표의 값과 같은지 확인하고, 아래 '마지막 결속 재확인' 줄을 recheck-r12로 바꾼다.\n"
            "- 원문이 공개 전에 다시 갱신되면 그 판의 hash로 다시 pin한다. FIX-R23 뒤의 재확인 원문도 같은 방식으로 이어 붙인다.\n"
            "- 이 설명 줄 자체가 같은 머리 문자열을 inline code로 담고 있다. 머리 개수로 검사할 때는 inline code 밖만 센다.")


def review_edits() -> list:
    return [
        ("line", 3, "이 단위는 main `fb6c500b7e314ba69c5c583af98741c73f3930ba`(D27", R_LINE3),
        ("line", 5, "검토 세션 기록: r1~r6은 D04 당시 w5:pB의 Codex 세션이 썼다.", R_LINE5),
        ("line", 26, "- 작성자 제출 FIX-R6~R16(", R_LINE26),
        ("line", 32, "- 정확25 QA `build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1`:", R_LINE32),
        ("line", 46, "| recheck-r8 | [r8 판정 대기] |", R_ROWS46),
        ("line", 48, "root는 r4 판정과 FIX-R5 report f706ed4e…/seal04a27072…를 근거로", R_LINE48),
        ("insert_after", "  - R16-RECHECK-R7 `decision-r16-recheck-r7.json` 75a575c6…(r7 발견 07~10·PERF-01 수락, FIX-R16 pA·r8 pB, 정확23 범위 유지)", R_DECISIONS),
        ("sub", "recheck-r8 원문은 도착 뒤 같은 방식으로 덧붙인다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.",
         "recheck-r8~r12 원문은 아래 수록 계획에 따라 root가 공개 때 같은 방식으로 덧붙인다. 문서 작성자의 제품 시험·변이·QA 재실행0이다.\n" + review_plan()),
        ("sub", "CHANGES_REQUESTED(S2 2/S3 11)였고, 이 r4가 그 발견을 처리한다.",
         "CHANGES_REQUESTED(S2 2/S3 11)였고, r4·r4b는 p8 재확인 `r4-d06-review-p8.md` ee5f1d71… CHANGES_REQUESTED(S3 8)였다. 이 판(r5)이 그 발견을 처리한다."),
        ("sub", "첫 상태 CHANGES_REQUESTED. recheck-r8: [r8 판정 대기].",
         "첫 상태 CHANGES_REQUESTED. recheck-r8~r12는 위 원문 수록 계획에 따라 root가 덧붙인다."),
    ]


# ----------------------------------------------------------------- helpers ----
def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def blob(path: str) -> bytes:
    raw = subprocess.check_output(["git", "-c", "core.autocrlf=false", "cat-file", "blob", f"{MAIN}:{path}"], cwd=REPO)
    assert b"\r" not in raw and raw.endswith(b"\n")
    return raw


def reject_build_links(raw: bytes) -> None:
    text = raw.decode("utf-8")
    text = re.sub(r"(?ms)^(```|~~~)[^\n]*\n.*?^\1[^\n]*(?:\n|$)", "", text)
    text = re.sub(r"(`+)(?:(?!\1).)*?\1", "", text, flags=re.S)
    targets = re.findall(r"(?<!!)\[[^\]\n]+\]\(([^)\n]+)\)", text) + re.findall(r"(?m)^\s*\[[^\]]+\]:\s*(\S+)", text)
    assert not any("build/" in t.replace("\\", "/") for t in targets), "build link"


def apply(text: str, edits: list, log: list, label: str) -> str:
    lines = text.split("\n")
    line_edits = sorted((e for e in edits if e[0] == "line"), key=lambda e: -e[1])
    for _, number, prefix, new in line_edits:  # original numbering, bottom-up
        old = lines[number - 1]
        assert old.startswith(prefix), (label, number, old[:60])
        lines[number - 1] = new
        log.append({"doc": label, "kind": "line", "line": number, "old_sha256": sha(old.encode()), "new_sha256": sha(new.encode())})
    text = "\n".join(lines)
    for edit in edits:
        kind = edit[0]
        if kind == "line":
            continue
        if kind == "sub":
            _, old, new = edit
            assert text.count(old) == 1, (label, old[:60], text.count(old))
            text = text.replace(old, new, 1)
        else:
            _, anchor, block = edit
            hits = [i for i, line in enumerate(text.split("\n")) if line == anchor]
            assert len(hits) == 1, (label, anchor[:60], len(hits))
            parts = text.split("\n")
            i = hits[0]
            block_lines = block.rstrip("\n").split("\n")
            if kind == "insert_before":
                parts[i:i] = block_lines + ([""] if block.endswith("\n\n") else [])
            else:
                parts[i + 1:i + 1] = block_lines
            text = "\n".join(parts)
        log.append({"doc": label, "kind": kind, "anchor_sha256": sha(edit[1].encode())})
    return text


def cells(line: str) -> list[str]:
    return line.rstrip("\n").split("|")


def key_of(line: str) -> str | None:
    if not line.startswith("| ") or line.startswith("| --- "):
        return None
    parts = cells(line)
    return parts[1].strip() if len(parts) >= 6 else None


# -------------------------------------------------------------------- main ----
def main() -> None:
    data = {}
    for name, (path, digest) in INPUTS.items():
        raw = path.read_bytes()
        assert sha(raw) == digest and b"\r" not in raw and raw.endswith(b"\n"), name
        data[name] = raw.decode("utf-8")
    proof: dict = {"main": MAIN, "inputs": {n: d for n, (_, d) in INPUTS.items()}, "documents": {}, "placeholders": {}}
    log: list = []
    out = OUT / "candidate"
    out.mkdir(exist_ok=True)

    # boundary (new document)
    boundary = apply(data["boundary"], BOUNDARY_EDITS, log, "boundary")
    assert subprocess.check_output(["git", "ls-tree", "--name-only", MAIN, "--", "docs/implementation/g04-management-commit-boundary.md"], cwd=REPO) == b""

    # cases: BASE prefix kept, edits only in the appended part
    base_cases = blob("docs/testing/g04-unfinished-session-cases.md").decode("utf-8")
    assert data["cases"].startswith(base_cases)
    cases = apply(data["cases"], CASES_EDITS, log, "cases")
    assert cases.startswith(base_cases + "\n## 19.") or cases[len(base_cases):].lstrip("\n").startswith("## 19.")

    # review: preface edits, originals R1..R7 byte-identical
    review = apply(data["review"], review_edits(), log, "review")
    rb = review.encode("utf-8")
    offsets = []
    for label, name, digest in REVIEWS:
        raw = (REPO / "build/g04-f3-hold-u2-product-review" / name).read_bytes()
        assert sha(raw) == digest
        header = ("\n\n## Product review " + label + " - verbatim\n\n").encode("ascii")
        assert rb.count(header + raw) == 1, label
        offsets.append({"label": label, "offset": rb.index(header + raw) + len(header), "bytes": len(raw), "raw_sha256": digest})
    assert rb.endswith(raw)  # R7 is last; EOF follows

    # assignments: r4b + replaced inserted rows + status cells + new rows
    text = data["assignments"]
    replace = {key_of(row): row for row in (HERE / "rows-r5-replace.txt").read_text(encoding="utf-8").splitlines()}
    for key, new in replace.items():
        hits = [row for row in text.split("\n") if key_of(row) == key]
        assert len(hits) == 1 and len(cells(new)) == len(cells(hits[0])) == 7, key
        text = text.replace(hits[0], new, 1)
    audit_old = "root 공개 기록(fleet 2026-12-22T17:38:59Z) 전사·로컬 origin/main=fb6c500 확인·새 원격 조회0."
    assert text.count(audit_old) == 1
    text = text.replace(audit_old, "root 공개 기록(fleet 2026-12-22T17:38:59Z) 전사·새 원격 조회0(공개 당시 main=fb6c500).", 1)
    status_changes = {}
    for line in (HERE / "status-r5.txt").read_text(encoding="utf-8").splitlines():
        append = " ⟫+ " in line
        key, _, value = line.partition(" ⟫+ " if append else SEP)
        hits = [row for row in text.split("\n") if key_of(row) == key]
        assert len(hits) == 1 and "|" not in value, key
        parts = cells(hits[0])
        if append:
            prior = parts[-2].rstrip()
            parts[-2] = prior + ("" if prior.endswith(".") else ".") + " " + value + " "
        else:
            parts[-2] = " " + value + " "
        new_line = "|".join(parts)
        text = text.replace(hits[0], new_line, 1)
        status_changes[key] = "append" if append else "replace"
    new_rows = (HERE / "rows-r5-new.txt").read_text(encoding="utf-8").splitlines()
    anchor = [row for row in text.split("\n") if key_of(row) == "TEST-CODEC-ORDER-S3"]
    assert len(anchor) == 1
    existing = {key_of(row) for row in text.split("\n")}
    assert all(len(cells(r)) == 7 and key_of(r) not in existing for r in new_rows)
    text = text.replace(anchor[0], anchor[0] + "\n" + "\n".join(new_rows), 1)
    assignments = text

    # proof: assignments = BASE + inserted rows + status cells of listed BASE rows
    base = blob("docs/collaboration/assignments.md").decode("utf-8")
    base_keys = {key_of(row) for row in base.split("\n")} - {None}
    restored = []
    for line in assignments.split("\n"):
        k = key_of(line)
        if k is not None and k not in base_keys:
            continue  # rows inserted by r4/r4b/r5
        restored.append(line)
    base_lines = base.split("\n")
    assert len(restored) == len(base_lines)
    changed = {}
    for got, want in zip(restored, base_lines, strict=True):
        if got != want:
            k = key_of(want)
            assert k is not None and cells(got)[:-2] == cells(want)[:-2], (k, got[:60])
            changed[k] = True
    allowed = {"G09a-D27-PUBLISH", "G04-F3-HOLD-U1-U2-PROGRESS", "G04-F3-HOLD", "PRIV-QTIMER-S3"} | set(status_changes)
    assert set(changed) <= allowed, sorted(set(changed) - allowed)

    docs = {"boundary": boundary, "cases": cases, "review": review, "assignments": assignments}
    for name, text in docs.items():
        raw = text.encode("utf-8")
        assert b"\r" not in raw and raw.endswith(b"\n") and not raw.startswith(b"\xef\xbb\xbf"), name
        for old in RETIRED:
            assert old not in text, (name, old)
        if name != "review":
            reject_build_links(raw)
        (out / NAMES[name]).write_bytes(raw)
        proof["documents"][name] = {"candidate": NAMES[name], "bytes": len(raw), "raw_sha256": sha(raw)}
        proof["placeholders"][name] = {p: text.count(p) for p in PLACEHOLDERS}
    proof["documents"]["cases"]["base_prefix_bytes"] = len(base_cases.encode("utf-8"))
    proof["documents"]["review"]["originals"] = offsets
    proof["documents"]["assignments"].update(
        base_rows_status_changed=sorted(changed), status_changes_r5=status_changes,
        rows_replaced_r5=sorted(replace), rows_new_r5=[key_of(r) for r in new_rows],
        inserted_rows_total=len(assignments.split("\n")) - len(base_lines))
    (OUT / "work/docs-proof-r5.json").write_text(json.dumps(proof, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    (OUT / "work/edits-r5.json").write_text(json.dumps(log, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")
    for name, d in proof["documents"].items():
        print(name, d["bytes"], d["raw_sha256"][:16], proof["placeholders"][name])


if __name__ == "__main__":
    main()
