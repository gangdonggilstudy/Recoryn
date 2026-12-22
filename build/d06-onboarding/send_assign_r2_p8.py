"""D07 second assignment to w5:p8 (root rcy-claude04). Logged before submission, never resent."""
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PANE = "w5:p8"
TEXT = (
    "[Recoryn root rcy-claude04 · 배정 r2 · D07 병렬] rcy-claude-p8(w5:p8): D06-WATCHDOG-CHECK-R1 결과 CONFIRMED를 받았습니다. "
    "발견 D06WD-01과 D06WD-02는 root가 정정했습니다(build/orchestrator-current.json의 record_corrections와 status 항목, fleet-events.log 끝의 RCY CORRECTION 줄). "
    "이번 배정은 세 가지이며, 서로 독립이므로 하위 에이전트로 병렬 처리하세요(D07). "
    "(A) D06-WATCHDOG-CHECK-R2: 정정 내용이 실제 영수증(assign-r1-sent.jsonl, d07-supplement-sent.jsonl)·mtime과 맞는지 다시 확인하고, D06WD-01/02를 CLOSED 또는 OPEN으로 판정합니다. "
    "산출은 build/d06-onboarding/watchdog-check-p8-r2.md입니다. 원 r1 파일은 고치지 마세요. "
    "(B) GS-P01-REAUDIT(읽기 전용 재감사): docs/implementation/s3-bundle-plan.md의 P01 묶음(§4 P01 행, §5 ui/main.py 행)과 docs/collaboration/assignments.md 543행 근처(GS 계획 APPROVED ②)를 기준으로 봅니다. "
    "항목은 G02B-01(세션 전환 뒤 '동의 활성' 문구 잔류), G05R-07, G-P05b R2-O1/O2, G01BR-12 잔여, G01BR-16(b)(c)입니다. 계획 뒤 G-P16, GS-P04a, GS-P05, 494342a 등이 src/recoryn/ui/main.py와 privacy.py를 바꿨으므로, HEAD cf1e561 기준으로 각 항목이 OPEN, CLOSED, PARTIAL 중 무엇인지 판정합니다. "
    "근거로 소스 행, 시험, 관련 commit diff를 대고, 필요하면 모듈·노드 단위 재현을 build 아래 자기 사본에서 돌립니다. "
    "남은 항목의 최소 범위(수정 파일, 경우의 수 문서 필요 여부, 선행 관계)를 제안합니다. 참고로 PRIV-QTIMER-S3이 곧 ui/main.py를 고칠 예정이라 직렬이어야 합니다. "
    "산출은 build/gs-p01-reaudit/report.md(첫 줄 판정 요약)와 증거입니다. "
    "(C) G09a-LEGACY-REMAINDER-SURVEY(읽기 전용 조사): 규범 §2.2의 명명 legacy 목록과 현재 private 분류 행(D23~D27)을 대조해, 남은 명명형, 각 형식의 관측 여부, public inspector fallback(INVALID/UNSUPPORTED)에 닿는 경로를 표 하나로 정리합니다. "
    "근거 위치는 docs/testing/g09-migration-backup-cases.md 804행 근처, docs/implementation/v1-gap-plan.md 355행 근처(D26), build/d06-onboarding/next-wave-survey.md §3-9입니다. powerset은 만들지 않습니다. "
    "산출은 build/g09a-legacy-remainder-survey/report.md입니다. "
    "공통: 공유 src/tests/docs·배정표·Git은 쓰지 마세요. 지정한 세 산출 위치에만 씁니다. "
    "root의 정확 25 QA가 끝났다는 알림 전에는 전체 suite를 돌리지 말고, 하위 에이전트를 포함한 동시 시험 프로세스를 3개 이하로 유지하세요. "
    "하위 에이전트는 당신 세션의 일부로 세고, 금지 규칙을 그대로 전달하세요. 결론은 직접 확인한 뒤 반영합니다. "
    "Claude 자동 메모리에는 쓰지 말고, 한국어로 보고하고, 자기 결과를 최종 승인하지 않습니다. 끝나면 화면에 짧게 요약하고 대기하세요."
)

log = HERE / "assign-r2-p8-sent.jsonl"
assert not log.exists(), "already sent"
entry = {"at": datetime.now(timezone.utc).isoformat(), "pane": PANE,
         "assignment": "D06-WATCHDOG-CHECK-R2 + GS-P01-REAUDIT + G09a-LEGACY-REMAINDER-SURVEY",
         "sha256": hashlib.sha256(TEXT.encode("utf8")).hexdigest(), "text": TEXT}
log.write_text(json.dumps(entry, ensure_ascii=False) + "\n", "utf8")
result = subprocess.run(["herdr", "agent", "prompt", PANE, TEXT], capture_output=True, text=True,
                        encoding="utf-8", errors="replace", timeout=60)
print(PANE, result.returncode, result.stderr[:200], entry["at"])
