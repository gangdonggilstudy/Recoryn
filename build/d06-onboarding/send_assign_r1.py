"""D06 first assignments (root rcy-claude04). One message per pane, logged before submission, never resent.

usage: python -I send_assign_r1.py <pane> [<pane> ...]
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = (
    " 공통: ACK는 수락했습니다. 질문 답변 — ① 독립성은 세션(대화) 단위입니다. 새 Claude 세션은 같은 pane의 이전 Codex가 작성한 산출물의 작성자가 아닙니다. 다만 검토 기록에는 '같은 pane, 다른 세션'이라고 적으세요. "
    "② 같은 모델(Claude) 사이의 검토는 D06 예외이며, 인간 전문가나 실장비 검증을 대체하지 않는다고 기록에 적으세요. "
    "③ Claude 자동 메모리(~/.claude/projects/D--project-Recoryn/memory)에는 쓰지 마세요. 그 안의 역할 서술은 root의 것입니다. "
    "④ root가 정확 25 전체 QA(build/g04-f3-hold-u2-implementation/fix-r15/qa-exact25-r1)를 돌리는 중입니다. 끝났다는 알림 전에는 전체 suite나 coverage 전체 실행, 무거운 병렬 실행을 하지 마세요(시간 측정을 흔듭니다). 모듈·노드 단위 실행은 됩니다. "
    "⑤ 지정 산출 폴더 밖에는 쓰지 말고, 후보·원 보고서·공유 src/tests/docs·배정표·Git은 고치지 마세요. 시험 실행은 build 아래 자기 사본에서 하고, PYTHONPATH는 사본 src, TEMP는 C: 아래에 두세요. "
    "⑥ 끝나면 산출 보고서 첫 줄에 판정을 쓰고 화면에 짧게 요약한 뒤 대기하세요. 자기 결과를 최종 승인하지 않습니다. 한국어로 씁니다. 한도 화면이면 멈추고 알리세요."
)
ASSIGN = {
    "w5:pB": (
        "G04-F3-HOLD-U2-PRODUCT-RECHECK-R7",
        "[Recoryn root rcy-claude04 · 배정 G04-F3-HOLD-U2-PRODUCT-RECHECK-R7 · 작성자 아닌 Claude 세션 검토(D06 예외)] "
        "rcy-claude-pb(w5:pB)에게 U2 제품 비작성자 재확인 r7을 배정합니다. 대상: BASE cf1e561 + 정확 23 = spec build/g04-f3-hold-u2-implementation/fix-r15/spec-exact23-r15.json(c154fca8…). "
        "출처는 fix-r15/candidate 19와 docs 4입니다. 직전 재확인은 build/g04-f3-hold-u2-product-review/recheck-r6.md(381ee677…)로, CHANGES_REQUESTED였고 U2P-R-06 S2 OPEN이었습니다(GS02 tick의 chunks가 SESSION_OPERATION_IN_PROGRESS). "
        "그 뒤의 root 판정과 수정은 다음과 같습니다. build/g04-f3-hold-u2-scope/decision-r12-ack01.json(460dd1b7…)은 get_session, chunks, sessions_page, list_sessions를 query-only 읽기로 정했습니다. "
        "decision-r13-hand01.json(986ef0c0…)은 query-only 읽기가 fence stamp를 유지하고, stamp 0은 엄격 제어·쓰기 재조정 뒤에만 요구하기로 정했습니다. "
        "구현 보고는 fix-r12/report.md(0c25954c…)와 fix-r13/report.md(e2594b7b…), 시험 적응은 fix-r14/report.md(f5351779…)와 fix-r15/report.md(63b7af5f…)입니다. 이 네 보고서의 작성자는 root입니다. "
        "할 일: (1) R12/R13 제품 변경(_query_only_read, _query_only_cut, _TargetFences stamp, _reconcile_entry_target 경로)을 비작성자로 검토하고, R12-ACK01과 R13HAND01 조항에 맞는지, 엄격 쓰기·제어의 옛 snapshot이 새 fence를 지우지 못한다는 불변식이 유지되는지 봅니다. "
        "(2) U2P-R-06이 닫혔는지 확인합니다. recheck-r6-evidence의 원 GS02 harness(execution-pins.json에 고정된 원 bytes)를 정확 23 CRLF 새 사본 3개에서 다시 돌리고, 실패가 있으면 원본을 보존합니다. "
        "(3) R14/R15 시험 적응(fix-r14와 fix-r15의 delta-*.diff)이 엄격 oracle을 약화하지 않았는지, R15 coverage 부분 경로의 손 oracle이 구현을 복제하지 않았는지 봅니다. "
        "(4) U2P-PERF-01: fix-r15/report.md 'UI 실패 분류' 4항(_library_db._DatabaseIdentity.read가 lane 진입마다 check_path·resolve·stat을 하는 비용, S 180 case에서 30,424회·cProfile 16.3 s)이 결함인지, 받아들일 비용인지, 후속 단위가 필요한지 판단 근거를 냅니다. 제품 수정안은 제안만 하세요. "
        "(5) 신규 89 노드 LF·CRLF를 재실행합니다(전체 suite는 root QA가 끝난 뒤에만, 필요하다고 판단할 때). "
        "산출: build/g04-f3-hold-u2-product-review/recheck-r7.md(첫 줄 판정과 OPEN S0~S3 수) + recheck-r7-evidence/. 이전 recheck와 같은 형식이고, 발견 ID는 U2P-R-07부터 씁니다.",
    ),
    "w5:pA": (
        "TEST-G16S-AUDIT-01-REVIEW-R1",
        "[Recoryn root rcy-claude04 · 배정 TEST-G16S-AUDIT-01-REVIEW-R1 · 작성자 아닌 Claude 세션 검토(D06 예외)] "
        "rcy-claude-pa(w5:pA)에게 시험 fixture 단위 TEST-G16S-AUDIT-01의 비작성자 검토를 배정합니다(작성자는 root). "
        "기준판: build/test-g16s-audit-01/report.md(cfaf44a9…, REVIEW_READY). 후보는 candidate/tests/ui/test_device_policy_ui.py(LF 41108 B, 910a06e0…)와 candidate/docs/testing/g16-device-policy-cases.md(LF 46015 B, 22119b83…)이고, BASE 원본은 base/에 있습니다. "
        "증거: delta.diff, apply_audit.py, apply_doc.py, short_lifetime.py, trace_audits.py, run_module.py, runs/*/summary.json·trace.json, qa-exact1-r1/qa.json(8a56a460…). "
        "볼 것: (1) 고친 fixture가 제품 실패를 가리지 않는지 봅니다. 창 자신의 _request_history와 HistoryAuditCoordinator 주기를 따르는지, READY 단언이 맞는지, 정책·Job 동작이나 분모(S180·모듈 263)·oracle이 바뀌지 않았는지 확인합니다. "
        "(2) 기제 주장을 독립 재현합니다. 자기 사본에서 수명 6 s로 BASE+원 fixture는 HISTORY_UNAVAILABLE로 실패하고 BASE+수정본은 180 PASS인지, U2 overlay+수정본도 PASS인지 봅니다. root의 run_module.py를 쓰지 말고 자기 실행기를 쓰면 더 독립적입니다. "
        "(3) 근본 원인 서술(타이머 정지로 감사가 0회, 30 s 영수증 만료, 첫 실패 누적 29.9 s)이 증거와 맞는지 봅니다. "
        "(4) §10.4 문서 항목의 정확성을 봅니다. "
        "(5) 같은 패턴의 다른 UI 모듈(타이머 정지와 모듈 범위 Library를 함께 쓰는 곳)에 잠복 위험이 있는지는 목록과 근거만 냅니다(수정 금지). "
        "산출: build/test-g16s-audit-01/review-pa-r1/report.md(첫 줄 ACCEPTABLE 또는 CHANGES_REQUESTED와 OPEN S0~S3 수) + 그 폴더의 증거.",
    ),
    "w5:p8": (
        "D06-WATCHDOG-CHECK-R1",
        "[Recoryn root rcy-claude04 · 배정 D06-WATCHDOG-CHECK-R1 · 작성자 아닌 Claude 세션 확인(D06 예외, 런북의 Codex 독립 확인 대체)] "
        "rcy-claude-p8(w5:p8)에게 root가 D06 재기동에서 바꾼 감시기 설정의 독립 확인을 배정합니다. "
        "대상: build/orchestrator-watchdog/config.json과 원본 config.before-d06.json의 차이(worker_kind codex→claude, d06 메모)입니다. "
        "또 스크립트 build/orchestrator-tools/recoryn_watchdog.py가 바뀌지 않았는지(sha256 4bda923f…), process.json(PID 36348), status.json heartbeat의 신선도, events.jsonl의 2026-12-22 started·dry-run 기록을 확인하고, "
        "build/orchestrator-current.json의 directive_D06과 watchdog 항목, build/orchestrator-watchdog/fleet-events.log의 마지막 WATCHER_START·RESUME 두 줄이 실제 파일·herdr 상태와 맞는지 봅니다. "
        "herdr는 읽기 명령(agent list/get)만 써도 됩니다. 입력·rename·prompt는 금지입니다. 감시기 프로세스를 멈추거나 설정을 바꾸지 마세요. "
        "기준은 D:/project/Maestryn/docs/runbooks/restart-recovery.md의 2단계와 Recoryn 행입니다. "
        "산출: build/d06-onboarding/watchdog-check-p8.md(첫 줄 CONFIRMED 또는 ISSUES와 발견 목록).",
    ),
    "w5:p9": (
        "G04-F3-HOLD-U2-DOCS-R3-DRAFT",
        "[Recoryn root rcy-claude04 · 배정 G04-F3-HOLD-U2-DOCS-R3-DRAFT · 문서 초안] "
        "rcy-claude-p9(w5:p9)에게 U2 문서 4개(docs/collaboration/assignments.md 행, docs/implementation/g04-management-commit-boundary.md, docs/reviews/g04-f3-hold-review.md, docs/testing/g04-unfinished-session-cases.md)의 다음 판 초안을 배정합니다. "
        "현재 공개 후보는 build/g04-f3-hold-u2-docs/final/(candidate, manifest)이고 fix-r5 시점 기준이라 그 뒤의 결정과 수정이 빠져 있습니다. "
        "반영할 이력은 다음과 같습니다. 개정 AM2–AM4(build/g04-f3-hold-u2-scope/amendment-am2~4.json), R7-DEAD-01(decision-r7-dead-01.json), R12-ACK01(decision-r12-ack01.json), R13HAND01(decision-r13-hand01.json), "
        "fix-r6~fix-r15 보고서(build/g04-f3-hold-u2-implementation/fix-r*/report.md 등), 제품 재확인 recheck r1~r6의 발견과 처리(U2P-R-01~06, build/g04-f3-hold-u2-product-review/), U2P-PERF-01 관찰, 그리고 의존 단위 TEST-G16S-AUDIT-01입니다. "
        "할 일: final의 각 문서에서 바꿀 절을 찾아 BASE cf1e561 원문 대비 LF 후보를 만들고, 바꾼 이유를 원 기록(파일·hash)에 대어 표로 남깁니다. 수치·hash·ID는 원 기록에서 옮기고 새로 만들지 않습니다. "
        "pB의 recheck-r7이 진행 중이므로 그 판정이 필요한 문장은 '[r7 판정 대기]' 자리표시로 두세요. 사실을 추정으로 채우지 않습니다. "
        "산출: build/g04-f3-hold-u2-docs/r3-d06/(candidate/ 4개, sources.md에 원 기록 대응표, report.md 첫 줄 DRAFT_READY 또는 BLOCKED). final/과 원 후보는 고치지 마세요.",
    ),
}


def main() -> None:
    log = HERE / "assign-r1-sent.jsonl"
    sent = set()
    if log.exists():
        sent = {json.loads(line)["pane"] for line in log.read_text("utf8").splitlines() if line.strip()}
    for pane in sys.argv[1:]:
        if pane in sent:
            print("SKIP already sent", pane)
            continue
        assign_id, body = ASSIGN[pane]
        text = body + COMMON
        entry = {
            "at": datetime.now(timezone.utc).isoformat(),
            "pane": pane,
            "assignment": assign_id,
            "sha256": hashlib.sha256(text.encode("utf8")).hexdigest(),
            "text": text,
        }
        with log.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        result = subprocess.run(
            ["herdr", "agent", "prompt", pane, text],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
        )
        print(pane, assign_id, result.returncode, result.stderr[:160])


if __name__ == "__main__":
    main()
