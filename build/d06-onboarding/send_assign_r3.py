"""Assignment wave r3 (root rcy-claude04, D07 pipeline). Logged before submission, never resent per pane.

usage: python -I send_assign_r3.py <pane> [<pane> ...]
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = (
    " 공통: 하위 에이전트로 독립 하위 작업을 병렬 처리하세요(D07). 하위 에이전트는 당신 세션의 일부로 세고, 금지 규칙을 그대로 전하세요. "
    "결론은 직접 확인한 뒤에만 반영합니다. 지정 산출 폴더 밖과 공유 src/tests/docs, 후보 원본, 배정표, Git에는 쓰지 마세요. "
    "시험은 build 아래 자기 사본에서 돌리고, PYTHONPATH는 사본 src, TEMP는 C: 아래로 둡니다. "
    "root의 정확 25 QA가 끝났다는 알림 전에는 전체 suite를 돌리지 말고, 동시 시험 프로세스를 3개 이하로 유지하세요. "
    "Claude 자동 메모리에는 쓰지 말고, 한국어로 보고하고, 자기 결과를 최종 승인하지 마세요. 끝나면 첫 줄에 판정을 쓰고 화면에 요약한 뒤 대기합니다. 한도 화면이 나오면 멈추세요."
)
ASSIGN = {
    "w5:pA": ("TEST-G16S-AUDIT-01-REVIEW-R2 + G04-F3-HOLD-U2-FIX-R16",
        "[Recoryn root rcy-claude04 · 배정 r3] rcy-claude-pa(w5:pA): 두 일을 순서대로 합니다. "
        "(1) TEST-G16S-AUDIT-01-REVIEW-R2(짧게): 당신의 R1 발견 AUD-R1-01~03을 root가 정정했습니다. "
        "후보 문서는 build/test-g16s-audit-01/candidate/docs/testing/g16-device-policy-cases.md(LF 46217 B, c80c0f73…)이고, report.md 첫 줄과 검증 표, 그리고 fix-r15/report.md UI 실패 분류 1항이 바뀌었습니다. 정정 스크립트는 apply_r2_wording.py입니다. "
        "시험 code(910a06e0…)는 바뀌지 않았습니다. 세 발견을 CLOSED 또는 OPEN으로 판정하고, 산출은 build/test-g16s-audit-01/review-pa-r2/report.md입니다. "
        "(2) G04-F3-HOLD-U2-FIX-R16 구현(이번 수정의 작성자는 당신입니다): pB의 recheck-r7(build/g04-f3-hold-u2-product-review/recheck-r7.md)에 대한 root 판정이 build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json(75a575c6…)에 있습니다. "
        "그 판정대로 U2P-R-07(capture scope 안 query_only 진입 재조정 유지), U2P-R-08(두 번째 proof None이면 같은 1 s 예산 안에서 일반 조회 1회 재시도), "
        "U2P-R-09(proof 공개 오류 literal을 fence 없는 일반 경로와 같게. 기대값은 fence 없는 plain Library 차등으로 정함), U2P-R-10(M05 kill, R15 부분 경로 1/5/6a/7 판별력 확보 또는 주장 철회, 경로 8 도달 또는 철회, 경로 10 완전 복원), "
        "U2P-PERF-01(P2 감사 행 순회 fetchall, P1 sessions_page 행별 _db_intent를 페이지당 1문장으로. DATABASE_REPLACED 탐지는 약화 금지. 회귀는 시간이 아니라 identity 확인·R 연결 호출 수 단언으로 하고, N=1,000/8,000 probe로 생성자 직후 list_sessions 성공을 보임)를 고칩니다. "
        "출발점은 build/g04-f3-hold-u2-implementation/fix-r15/candidate(19 code)이고, 새 폴더 build/g04-f3-hold-u2-implementation/fix-r16/candidate에 복사해 고칩니다. 범위는 기존 정확 23 안이며, 새 파일이 필요하면 먼저 root에게 묻습니다. "
        "R16 착수 전에 경우의 수(입력 분할, 분모, 유일 ID, 독립 oracle)를 fix-r16/case-space.md에 먼저 씁니다. "
        "작성자 게이트: 바뀐 노드와 신규 89 노드의 LF·CRLF 실행, recheck-r7 probe들(recheck-r7-evidence/probes)의 재실행, 결함마다 변이 1개 이상 KILLED, ruff·format·mypy(src/recoryn scripts packaging). "
        "전체 CRLF suite와 coverage 7종은 root의 QA 알림 뒤에 build/orchestrator-tools/qa_crlf_tree_v2.py로 돌립니다(spec은 fix-r16/spec-exact23-r16.json, 문서 4는 fix-r15 spec과 같은 원본). "
        "보고는 fix-r16/report.md로 하고 첫 줄에 REVIEW_READY 또는 BLOCKED를 씁니다. 변경마다 판정 조항과 이유를 표로 적고, LF bytes와 sha256, 실행 결과를 남깁니다. 실패 실행도 보존합니다."),
    "w5:pB": ("TEST-UI-RECEIPT-SWEEP-01",
        "[Recoryn root rcy-claude04 · 배정 r3] rcy-claude-pb(w5:pB): recheck-r7 판정을 받았습니다. root 판정은 build/g04-f3-hold-u2-scope/decision-r16-recheck-r7.json입니다. "
        "R07~R10과 PERF-01을 모두 수용했고, FIX-R16은 pA가 구현합니다. 끝나면 당신에게 recheck-r8을 배정합니다. "
        "지금 일은 TEST-UI-RECEIPT-SWEEP-01입니다. TEST-G16S-AUDIT-01과 같은 잠복 결함이 다른 UI 모듈에 있는지 찾습니다. "
        "결함의 형태는 모듈 범위 Library와 window.timer.stop() 때문에 창의 5초 감사가 돌지 않고, 30 s 영수증이 만료된 뒤 job_authority나 _require_history가 거부되는 것입니다. "
        "후보는 tests/ui에서 timer.stop을 쓰는 모듈(약 12개)이고, pA 검토 OBS-01의 test_resource_policy_ui.py(U2에서 여유 3.3~6.4 s)부터 봅니다. "
        "방법: 수명만 줄이는 시험 전용 plugin(build/test-g16s-audit-01/short_lifetime.py 방식, 자기 사본)으로 BASE와 U2(task/g04-f3-hold-u2의 tree 9380c0fa, 또는 fix-r15 spec 사본)에서 모듈별로 돌립니다. "
        "실패가 영수증 만료 기제인지 trace로 확인하고, 모듈마다 위험(실제 30 s 대비 여유), 수정 방향(창 coordinator 구동 등), 수정 파일을 표로 냅니다. 수정은 하지 않습니다. "
        "동시 시험 프로세스는 3개 이하이고 전체 suite는 금지입니다. 산출은 build/test-ui-receipt-sweep-01/report.md와 증거입니다. "
        "이 일이 끝나기 전에 root가 PRIV-QTIMER-S3 후보 검토를 따로 요청하면 그쪽을 먼저 해도 됩니다."),
    "w5:p8": ("G04-F3-HOLD-U2-DOCS-R3-REVIEW-P8",
        "[Recoryn root rcy-claude04 · 배정 r3] rcy-claude-p8(w5:p8): r2 결과 3건을 받았습니다. watchdog r2는 CLOSED 2/2, GS-P01 재감사와 legacy 잔여 조사는 root가 다음 단위에 씁니다. "
        "이번 일은 p9가 만든 U2 문서 r3 초안(build/g04-f3-hold-u2-docs/r3-d06/, report.md ba75c55c…)의 비작성자 문서 검토입니다. "
        "R16과 r7 판정으로 내용이 더 바뀔 예정이므로, 지금은 전사 정확성을 봅니다. 대상은 R1~R15 이력, AM2~AM4, R7-DEAD-01, R12-ACK01, R13HAND01, U2P-R-01~06, TEST-G16S-AUDIT-01이며, 수치·hash·ID·상태가 원 기록과 맞는지 확인합니다. "
        "BASE 원문 대비 의도하지 않은 변경, 배정표 행 형식, 자리표시의 적절성도 봅니다. 새 판정 사실(r7 결과, R16)이 필요한 곳이 자리표시로 남았는지 확인합니다. "
        "산출은 build/g04-f3-hold-u2-docs-review/r3-d06-review-p8.md(첫 줄 ACCEPTABLE 또는 CHANGES_REQUESTED, OPEN S0~S3 수)입니다."),
    "w5:p9": ("GS-P01-CONTRACT-DRAFT",
        "[Recoryn root rcy-claude04 · 배정 r3] rcy-claude-p9(w5:p9): U2 문서 r3 초안(DRAFT_READY)을 받았고, p8이 검토합니다. R16 뒤 자리표시를 채우는 일은 나중에 다시 배정합니다. "
        "이번 일은 GS-P01-CONTRACT-DRAFT입니다. GUI 상태·경고·안전 선택 S3 묶음의 계약과 경우의 수 초안을 씁니다. "
        "입력은 p8의 재감사 build/gs-p01-reaudit/report.md(414ae1d9…; CLOSED 0 / PARTIAL 3 / OPEN 3), docs/implementation/s3-bundle-plan.md의 P01 행과 ui/main.py 행, docs/collaboration/assignments.md 543행 근처(GS 계획 APPROVED ②)입니다. "
        "남은 항목(G02B-01 잔여, G05R-07, G-P05b R2-O1·O2, G01BR-12 잔여, G01BR-16(c))마다 요구, 동치류와 경계, 제외 사유, 분모 산식과 유일 ID, 기존 시험 대응, 독립 oracle을 씁니다. 수정 파일과 선행 관계도 적습니다. "
        "R2-O1은 PRIV-QTIMER-S3와 같은 operation()을 고치므로 그 뒤에 직렬로 들어가야 합니다. "
        "docs/testing/case-space.md 형식을 따르고, 산출은 build/gs-p01-contract/(cases-draft.md, contract-draft.md, report.md 첫 줄 DRAFT_READY 또는 BLOCKED)입니다. 코드는 고치지 않습니다."),
}


def main() -> None:
    log = HERE / "assign-r3-sent.jsonl"
    sent = set()
    if log.exists():
        sent = {json.loads(line)["pane"] for line in log.read_text("utf8").splitlines() if line.strip()}
    for pane in sys.argv[1:]:
        if pane in sent:
            print("SKIP already sent", pane)
            continue
        assign_id, body = ASSIGN[pane]
        text = body + COMMON
        entry = {"at": datetime.now(timezone.utc).isoformat(), "pane": pane, "assignment": assign_id,
                 "sha256": hashlib.sha256(text.encode("utf8")).hexdigest(), "text": text}
        with log.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        result = subprocess.run(["herdr", "agent", "prompt", pane, text], capture_output=True, text=True,
                                encoding="utf-8", errors="replace", timeout=60)
        print(pane, assign_id, result.returncode, result.stderr[:160], entry["at"])


if __name__ == "__main__":
    main()
