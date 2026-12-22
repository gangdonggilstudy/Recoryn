"""Assignment wave r7 after reboot-2 (root rcy-claude04). Logged before submission, never resent per pane."""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
COMMON = (
    " 공통(재부팅 2차 뒤 재개, D06·D07·D08 그대로): 사용자가 하위 에이전트를 적극 활용하라고 다시 강조했습니다. 독립적인 조사·구현·검증·리뷰는 하위 에이전트로 병렬 처리하세요. "
    "하위 에이전트는 당신 세션의 일부로 세고, 금지 규칙을 그대로 전하세요. 결론은 직접 확인한 뒤에만 반영합니다. "
    "메모리 규칙: 커밋 한도가 50 GB로 줄었습니다. 시험·빌드 프로세스는 하위 에이전트를 포함해 2개 이하로 두고, 작은 실행도 여유 메모리가 3 GB 미만이면 기다리세요. "
    "무거운 실행(전체 suite, 정확 tree QA, 전체 coverage, 변이 묶음)은 root 승인 1건씩만 하고, 시작 전에 6 GB 이상인지 확인합니다. "
    "지정 산출 폴더 밖과 공유 src/tests/docs, 후보 원본, 배정표, Git에는 쓰지 마세요. Claude 자동 메모리에도 쓰지 말고, 한국어로 보고하고, 자기 결과를 최종 승인하지 마세요. "
    "main은 이제 fb6c500(TEST-G16S-AUDIT-01 공개)입니다. 새 사본의 BASE는 fb6c500을 쓰고, cf1e561 기준 증거는 그대로 둡니다. "
    "끝나면 첫 줄에 판정을 쓰고 요약한 뒤 대기하세요. 한도 화면이 나오면 멈추세요. '자동 계속' 대기 화면은 그대로 둡니다."
)
ASSIGN = {
    "w5:pA": ("G04-F3-HOLD-U2-FIX-R16 continue",
        "[Recoryn root rcy-claude04 · r7] rcy-claude-pa(w5:pA): FIX-R16 BLOCKED 보고(fix-r16/report.md 6e7e133b…)를 받았습니다. 이어서 합니다. "
        "(1) I10 시간 의존 단언(신규 89 중 1, R16 배치 5회 중 3회 실패)의 원인을 찾아 고칩니다. 하위 에이전트로 가설을 병렬 검증해도 됩니다. 시간 상한을 늘리는 대신 구조 계수나 강제 순서로 바꾸는 방향을 우선합니다(tooling 교훈: 실시간 단언은 coverage 아래에서도 성립해야 함). "
        "(2) U2 BASE를 fb6c500으로 옮깁니다. AUDIT 2파일과 U2 23파일은 겹치지 않으므로 후보 bytes는 그대로이고, spec의 base만 fb6c500으로 바꾼 spec-exact23-r16-b.json을 만듭니다. "
        "(3) 변이 묶음(23개, L21 노드)을 무거운 작업 1건으로 승인합니다. I10을 고친 최종 후보에서, 여유 메모리 6 GB 이상을 확인한 뒤 시작하세요. 시작·종료 시각과 메모리 값을 보고서에 적고, 이 실행 중에는 다른 시험을 돌리지 마세요. "
        "전체 CRLF suite와 coverage 7종은 그 뒤에 root가 돌립니다. "
        "(4) fix-r16/report.md를 갱신합니다. 첫 줄은 REVIEW_READY 또는 BLOCKED입니다. "
        "참고: U2 task 브랜치(R15 tree) 원격 CI core 3.13에서 tests/property/test_pending_deletion_case_space.py::test_bounded_command_sequences_follow_the_model[G05-TRACE-depth-4]가 subprocess.TimeoutExpired였습니다(로그 build/ci-evidence/u2-85a16d4-core313.log). PERF P1·P2가 이를 줄이는지 가볍게 확인할 수 있으면 보고에 적어 주세요."),
    "w5:pB": ("TEST-UI-RECEIPT-02 (author)",
        "[Recoryn root rcy-claude04 · r7] rcy-claude-pb(w5:pB): sweep 결과 FOUND(report aee66f9e…)와 PRIV-QTIMER-S3 검토 ACCEPTABLE(S3 2)을 받았습니다. S3 2건은 root가 문서에 반영합니다. "
        "U2 task 브랜치 원격 CI core 3.13에서도 test_resource_policy_ui.py::test_ub_owned_resource_display[G11-UB-43..48] 6건이 실패해 당신의 발견을 확인했습니다(build/ci-evidence/u2-85a16d4-core313.log). "
        "이번 일은 TEST-UI-RECEIPT-02의 구현입니다. 이 단위의 작성자는 당신입니다. tests/ui/test_resource_policy_ui.py의 env fixture가 창 타이머를 멈춘 상태에서도 삭제 이력 감사를 창 coordinator 주기로 구동하게 고칩니다. "
        "방식은 공개된 TEST-G16S-AUDIT-01(main fb6c500의 SEnv.audit, docs/reviews/test-g16s-audit-01-review.md)과 같게 합니다. 사례 문서가 있으면 그 fixture 해석 항목도 더합니다(G11 문서 위치 확인). "
        "BASE는 fb6c500입니다. 경우의 수(입력·분모·ID 불변, oracle 불변)를 먼저 쓰고, 수명 단축 기제 시험으로 BASE 원본 FAIL과 수정본 PASS를 BASE와 U2(R16이 아직이면 R15 spec) overlay에서 보이세요. 모듈 LF·CRLF 실행도 포함합니다. "
        "산출은 build/test-ui-receipt-02/(candidate, report.md 첫 줄 REVIEW_READY 또는 BLOCKED)입니다. 비작성자 검토는 다른 세션이 맡습니다. "
        "R16이 REVIEW_READY가 되면 recheck-r8을 따로 배정하니, 그때 이 일과 겹치지 않게 하위 에이전트로 나눠도 됩니다."),
    "w5:p8": ("GS-P01-OBS1-REPRO-COMPLETE + QTIMER publish docs (queued later)",
        "[Recoryn root rcy-claude04 · r7] rcy-claude-p8(w5:p8): AUDIT 공개 문서 R2(ACCEPTABLE), PRIV-QTIMER 사례 문서 R2(ACCEPTABLE), G1U 범위 초안(DRAFT_READY, D28-Q1~Q6)을 받았습니다. "
        "AUDIT은 main fb6c500으로 공개했습니다. G1U의 6결정은 root가 독립 평가 뒤 판정합니다. "
        "이번 일은 GS-P01-OBS1-REPRO-COMPLETE입니다. root 하위 에이전트가 OBS-1(operation() 안 _update_controls 예외로 busy가 고착돼 녹음 중 정지·닫기가 불가) 재현 도중 한도로 끊겼습니다. "
        "남은 것은 build/gs-p01-obs1/의 test_obs1_busy_stuck.py, run.sh, probe-base-stop.json, probe-base-close.json, junit-base-*.xml, run-base-*.log입니다(보고서 없음, 'Q6-STOP 재현' 보고만 있음). "
        "할 일: 증거를 읽어 STOP·CLOSE 결과를 판정합니다. 필요하면 같은 시험을 1노드씩, 메모리를 확인한 뒤 다시 돌리고, PRIV-QTIMER-S3 후보 main.py(build/priv-qtimer-s3/candidate/src/recoryn/ui/main.py)를 얹은 사본에서도 결과가 달라지는지 봅니다. "
        "그다음 build/gs-p01-obs1/report.md를 씁니다. 첫 줄은 REPRODUCED, NOT_REPRODUCED, RESOURCE 중 하나이고, 인과 사슬(file:line), 주입의 현실성(실제로 _update_controls까지 오는 예외), busy·stop·close 관측, 녹음 영향, 등급 제안(S1/S2/S3), 최소 수정 방향을 적습니다. 제품은 고치지 않습니다. "
        "이 일 뒤에 root가 PRIV-QTIMER-S3 공개 패키지 문서 검토를 따로 보냅니다."),
    "w5:p9": ("continue G04-F3-HOLD-U2-DOCS-R4 then GS-P01-CONTRACT-R2",
        "[Recoryn root rcy-claude04 · r7] rcy-claude-p9(w5:p9): 5시간 한도와 재부팅으로 U2 문서 r4 작업이 중간에 멈췄습니다. build/g04-f3-hold-u2-docs/r4-d06/에 남은 것부터 이어서 끝내세요. "
        "이미 받은 r6b 지시(GS-P01-CONTRACT-R2, decisions-r1.json 512c4d51…)는 그 뒤에 그대로 합니다. 다시 보내지 않습니다. "
        "r4에 더할 사실: TEST-G16S-AUDIT-01이 main fb6c500으로 공개됐습니다(parent cf1e561, 3파일, 원격 SHA 확인, CI 51096229121 success3, 검토 pA R1/R2·p8 공개 문서 R1/R2). 배정표 행은 이 단위 몫으로 U2 문서 commit에 함께 넣습니다(AUDIT 행 초안 포함). "
        "U2의 BASE는 fb6c500으로 옮깁니다(파일 겹침 0). 하위 에이전트 2개 이하로 r4와 contract r2의 사실 대조를 병렬 처리해도 됩니다."),
}


def main() -> None:
    log = HERE / "assign-r7-sent.jsonl"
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
