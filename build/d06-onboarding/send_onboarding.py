"""D06 worker onboarding (root rcy-claude04). Sends one onboarding prompt per worker pane.

Each prompt is recorded (text + SHA256) in sent.jsonl before submission; never resent.
usage: python -I send_onboarding.py <pane> [<pane> ...]
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROLES = {
    "w5:p8": ("rcy-claude-p8", "문서 검토(비작성자 문서·기록 검토: 사례 문서, 검토 문서, 배정 행, 보고서 전사 정확성)"),
    "w5:p9": ("rcy-claude-p9", "문서 초안과 조사(사례 문서, gap 문서, 검토 문서, 배정 행 초안, 진단 조사)"),
    "w5:pA": ("rcy-claude-pa", "구현(제품 코드, 단위·통합·속성 시험, fixture)"),
    "w5:pB": ("rcy-claude-pb", "제품·시험 비작성자 검토와 정확 tree QA 실행"),
}


def message(pane: str) -> str:
    name, role = ROLES[pane]
    return (
        f"[Recoryn 오케스트레이터 rcy-claude04(w5:pC) · D06 작업자 온보딩] 당신은 Recoryn 작업자 {name}({pane})입니다. "
        "D06(D:/project/Maestryn/directives/D06-2026-12-22-all-claude-sessions.md, 사용자 원문 '세션들 다 claude로 변경됨 작업 재개')에 따라 "
        "이전 Codex 작업자 자리를 새 Claude 세션으로 이어받았습니다. 이번 지시는 교육과 ACK만이며 작업 배정이 아닙니다. "
        f"예정 역할: {role}. 실제 배정은 ACK를 확인한 뒤 따로 보냅니다. "
        "할 일: (1) AGENTS.md를 정독하고, 그 '새 세션 시작' 순서대로 docs/collaboration/onboarding.md의 필수 문서, docs/collaboration/workflow.md, "
        "docs/collaboration/assignments.md(머리말 H04와 최근 행), docs/quality-system.md, docs/testing/case-space.md, docs/collaboration/push-units.md를 읽으세요. "
        "(2) D06 파일과 build/orchestrator-current.json의 directive_D06 항목을 읽으세요. 현재 단위는 G04-F3-HOLD-U2(FIX-R15 PENDING, "
        "build/g04-f3-hold-u2-implementation/fix-r15/report.md)와 TEST-G16S-AUDIT-01(작성자 게이트 통과, 비작성자 검토 대기, build/test-g16s-audit-01/report.md)입니다. "
        "(3) git status --short로 현재 상태만 확인하세요(HEAD cf1e561, 미추적 보류 4건은 건드리지 않음). "
        f"(4) 결과를 build/d06-onboarding/{pane.replace(':', '-')}-ack.md 한 파일에만 한국어로 쓰세요. 첫 줄은 'ACK {name} {pane}'이고, 역할, 배정 ID(지금은 '없음, 읽기 전용 대기'), "
        "수정 가능한 파일, 수락 기준, 미검증 사항, 읽은 문서 목록과 이해한 금지 규칙을 적습니다. 그 뒤 화면에 짧게 요약하고 대기하세요. "
        "규칙: 이 ACK 파일 외에는 쓰지 마세요. git add/commit/push/merge/reset/clean/stash/checkout와 다른 세션 변경 취소는 금지입니다. "
        "승인 대화상자에 대신 답하거나 pane·세션·서버를 만들고 끄는 일도 금지이고, 하위 에이전트와 새 세션 재위임은 명시 배정이 있을 때만 합니다. "
        "실음성 캡처, 모델 다운로드, 유료·외부 네트워크 호출도 금지입니다. 자기 결과를 최종 승인하지 않습니다. "
        "모든 보고는 한국어로 합니다. Claude 사용 한도 화면이 나오면 멈추고 그 사실만 남기세요. "
        "다른 작업자 pane에는 입력하지 말고, 질문은 ACK 파일과 화면 요약에 적으면 오케스트레이터가 읽습니다."
    )


def main() -> None:
    log = HERE / "sent.jsonl"
    sent = set()
    if log.exists():
        sent = {json.loads(line)["pane"] for line in log.read_text("utf8").splitlines() if line.strip()}
    for pane in sys.argv[1:]:
        assert pane in ROLES, pane
        if pane in sent:
            print("SKIP already sent", pane)
            continue
        text = message(pane)
        entry = {
            "at": datetime.now(timezone.utc).isoformat(),
            "pane": pane,
            "name": ROLES[pane][0],
            "sha256": hashlib.sha256(text.encode("utf8")).hexdigest(),
            "text": text,
        }
        with log.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        result = subprocess.run(
            ["herdr", "agent", "prompt", pane, text],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
        )
        print(pane, result.returncode, result.stdout[:160].replace("\n", " "), result.stderr[:160])


if __name__ == "__main__":
    main()
