"""D07 supplement (root rcy-claude04): subagent parallelism for current assignments. Logged, never resent.

usage: python -I send_d07_supplement.py <pane> [<pane> ...]
"""
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT = (
    "[Recoryn root rcy-claude04 · D07 보충, 현재 배정 유지] 사용자 지시 D07(D:/project/Maestryn/directives/D07-2026-12-22-run-all-workers.md, "
    "원문 '한도 여유 충분하니 작업자 다 돌려' / 'subagent 까지 돌려서 작업 속도 극대화'): 진행 중인 배정을 멈추지 말고 그대로 이어서 하세요. "
    "독립적인 조사·재현·검증·검토 하위 작업은 Claude 하위 에이전트(Agent 도구)로 병렬 처리해 속도를 올려도 되고, 그렇게 하기를 권합니다. "
    "규칙: ① 하위 에이전트도 당신 세션의 일부로 셉니다. 작성자 세션의 하위 에이전트는 그 작성물의 비작성자 검토자가 될 수 없습니다. "
    "② 같은 파일을 두 에이전트가 동시에 쓰지 않도록 지정 산출 폴더 안에서 하위 폴더나 파일을 나눠 맡기고, 최종 보고서는 당신이 직접 씁니다. "
    "③ 하위 에이전트에게도 같은 금지 규칙을 그대로 전하세요: Git 조작 금지, 지정 폴더 밖 쓰기 금지, 공유 src/tests/docs·후보·배정표 수정 금지, "
    "실음성·모델 다운로드·유료/외부 네트워크 호출 금지, Claude 자동 메모리 쓰기 금지, herdr 입력·pane 조작 금지, 한국어 보고. "
    "④ 하위 에이전트의 결론은 당신이 산출물·로그로 확인한 뒤 보고서에 넣고, 확인하지 못한 것은 미검증으로 표시하세요. "
    "⑤ root의 정확 25 전체 QA(fix-r15/qa-exact25-r1)가 끝났다는 알림 전에는 전체 suite·전체 coverage 실행 금지가 그대로입니다. "
    "하위 에이전트를 포함해 동시에 도는 시험 프로세스는 3개 이하(모듈·노드 단위)로 제한하세요. 시간에 민감한 시험이 부하로 흔들리지 않게 하려는 것입니다. "
    "알림이 오면 이 제한을 풉니다."
)


def main() -> None:
    log = HERE / "d07-supplement-sent.jsonl"
    sent = set()
    if log.exists():
        sent = {json.loads(line)["pane"] for line in log.read_text("utf8").splitlines() if line.strip()}
    for pane in sys.argv[1:]:
        if pane in sent:
            print("SKIP already sent", pane)
            continue
        entry = {
            "at": datetime.now(timezone.utc).isoformat(),
            "pane": pane,
            "sha256": hashlib.sha256(TEXT.encode("utf8")).hexdigest(),
            "text": TEXT,
        }
        with log.open("a", encoding="utf8") as fh:
            fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        result = subprocess.run(
            ["herdr", "agent", "prompt", pane, TEXT],
            capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60,
        )
        print(pane, result.returncode, result.stderr[:200])


if __name__ == "__main__":
    main()
