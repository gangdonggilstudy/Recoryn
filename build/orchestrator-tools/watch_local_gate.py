"""Wake the existing X00 thread once when its local integration check finishes."""

import json
from pathlib import Path
import subprocess
import sys
import time


repo = Path(__file__).resolve().parents[2]
config_path = repo / 'build/orchestrator-watchdog/config.json'
state_path = repo / 'build/gs11a-x00-review/state.json'
run_name = sys.argv[1]
assert Path(run_name).name == run_name and run_name.startswith('recoryn-gs11a-x00-')
evidence = state_path.parent / run_name
receipt = evidence / 'completion-wake.json'


def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def record(value):
    receipt.write_text(json.dumps(value, indent=2) + '\n', encoding='utf-8')


deadline = time.monotonic() + 7800
while time.monotonic() < deadline:
    config = read(config_path)
    if not config['enabled'] or config['root'] != 'w5:p9':
        break
    state = read(state_path)
    if Path(state['evidence']).name != run_name:
        break
    if state['status'] != 'RUNNING':
        if receipt.exists():
            break
        message = (
            '[Recoryn 로컬 통합 검증 완료] X00 기존 배정의 재개 알림입니다. 새 권한이 아닙니다. '
            'build/gs11a-x00-review/state.json의 동일 실행을 열어 실제 결과를 확인하고 '
            '독립 검토·정확 tree·선행 CI 게이트에 따라 다음 작업을 진행하세요.'
        )
        record({'gate_status': state['status'], 'delivery': 'SUBMITTING'})
        result = subprocess.run(
            [config['codex_executable'], 'queue', '--thread', config['root_thread_id'],
             '--message', message, '--resume'],
            cwd=repo, capture_output=True, text=True, encoding='utf-8', errors='replace',
            timeout=35,
        )
        record({'gate_status': state['status'], 'exit': result.returncode,
                'delivery': 'QUEUED' if result.returncode == 0 else 'UNCERTAIN',
                'receipt': result.stdout.strip()[:300]})
        break
    time.sleep(30)
