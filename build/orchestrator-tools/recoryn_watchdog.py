"""Poll existing Recoryn sessions; wake the current orchestrator for authorized follow-up work.

This helper never writes Git/product/assignment files and never answers an approval UI.
Disable through build/orchestrator-watchdog/config.json: enabled=false.

Root wake methods (config "root_kind"):
- "claude": `herdr agent prompt <root_name>` only while the root is idle/done.
  Never while blocked: a Claude blocked state is an approval/question UI, and
  herdr itself rejects a prompt to a blocked agent before writing any input.
- "codex": native `codex queue --thread <id> --resume` (a thread message, never UI input).
"""
from __future__ import annotations

import argparse
import json
import msvcrt
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

REPO=Path(__file__).resolve().parents[2]
OUT=REPO/'build/orchestrator-watchdog'
OUT.mkdir(exist_ok=True)
CONFIG=OUT/'config.json'
ENV={**os.environ,'GCM_INTERACTIVE':'never','PYTHONIOENCODING':'utf-8',
     'PYTHONDONTWRITEBYTECODE':'1','GIT_OPTIONAL_LOCKS':'0'}
WAKE_STATES={'claude':{'idle','done'},'codex':{'idle','done','blocked'}}

def stamp():return datetime.now(timezone.utc).isoformat()
def save(name,value):
    target=OUT/name
    staged=target.with_suffix(target.suffix+'.next')
    staged.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    staged.replace(target)
def event(kind,**fields):
    with (OUT/'events.jsonl').open('a',encoding='utf-8') as stream:
        stream.write(json.dumps({'at':stamp(),'event':kind,**fields},ensure_ascii=False)+'\n')

def settled_workers(workers):
    """Track individual completions and blockers, independent of other workers."""
    settled = {}
    for pane, worker in workers.items():
        status = worker.get('agent_status')
        if status in {'idle', 'done'}:
            settled[pane] = (
                'settled', worker.get('completion_seq') or worker.get('state_change_seq'),
            )
        elif status in {'blocked', 'unknown', 'unavailable'}:
            settled[pane] = (status, worker.get('state_change_seq'), worker.get('error'))
    return settled

def previous_wake():
    """Recover observed events when the local watchdog is restarted."""
    notified = {}
    ci_key = None
    log = OUT / 'events.jsonl'
    if log.exists():
        for line in log.read_text(encoding='utf-8').splitlines():
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            # wake_attempt is written before submission, so an attempt whose
            # outcome was never recorded still counts as notified (HP03-WD-01).
            if entry.get('event') in {'native_wake_queued', 'wake_delivery_uncertain',
                                      'herdr_wake_sent', 'wake_attempt'}:
                notified.update(settled_workers(entry.get('worker_states', {})))
                ci_key = json.dumps(entry.get('ci', {}), sort_keys=True)
    return notified, ci_key

def run(args,timeout=25):
    return subprocess.run(args,cwd=REPO,env=ENV,capture_output=True,text=True,
                          encoding='utf-8',errors='replace',timeout=timeout)
def agent(pane,kind):
    result=run(['herdr','agent','get',pane])
    if result.returncode:raise RuntimeError('Herdr agent get failed: '+pane)
    value=json.loads(result.stdout)['result']['agent']
    if value.get('agent')!=kind or Path(value.get('cwd','')).resolve()!=REPO.resolve():
        raise RuntimeError('Unexpected agent kind/cwd: '+pane)
    return {key:value.get(key) for key in ['pane_id','name','agent','agent_status',
                                          'state_change_seq','completion_seq']}
def ci():
    head=run(['git','rev-parse','HEAD']).stdout.strip()
    if len(head)!=40:raise RuntimeError('Could not resolve HEAD')
    tracking=run(['git','rev-parse','refs/remotes/origin/main']).stdout.strip()
    heads=list(dict.fromkeys([head,tracking] if len(tracking)==40 else [head]))
    rows=[]
    for selected in heads:
        result=run([sys.executable,'build/q-ci-read.py',selected,'--jobs'],50)
        rows.extend(json.loads(line) for line in result.stdout.splitlines() if line.strip())
    return {'head':head,'last_verified_origin_main':tracking,'queried_heads':heads,
            'runs':[item for row in rows for item in row.get('runs',[])],
            'jobs':[item for row in rows for item in row.get('jobs',[])],
            'errors':[row for row in rows if 'error' in row]}
def prompt(config,workers,ci_state):
    states=', '.join(pane+'='+str(value.get('agent_status')) for pane,value in workers.items())
    label=config.get('root_label','Recoryn 오케스트레이터')
    return ('[Recoryn 자동 점검: 사용자가 승인한 연속 작업의 재개 알림] '
      '당신은 '+label+'('+config['root']+')입니다. 이 알림은 새 권한 부여가 아닙니다. '
      'AGENTS.md와 최신 docs/collaboration/assignments.md 머리말(H02~H04), '
      'build/orchestrator-watchdog/status.json을 읽고 현재 배정과 소유권을 확인하세요. '
      '관측 세션: '+states+'. '
      '완료·대기 세션의 get/read와 실제 산출물/hash/검증 결과를 먼저 확인하고, '
      '완료된 작업은 독립 검토/통합/CI 게이트를 닫고 승인된 큐의 후속 작업을 배정하세요. '
      '기존 지시가 이미 전달됐으면 중복 전송하지 마세요. '
      '진행 중 작업에는 간섭하지 말고, 범위 충돌·자기 승인·기준 혼입을 피하세요. '
      '공유 Git·배정표는 오케스트레이터만 작성합니다. 작성자는 자기 결과를 최종 승인하지 않습니다. '
      'push 전에 실제 선행 CI 성공·정확 tree·commit 전체 메시지/trailer 금지를 확인하세요. '
      '현재 CI 자료의 head='+str(ci_state.get('head'))+'이며 실제 결론은 새로 확인하세요. '
      '새 pane/서버 종료·승인 UI 대리 입력·실음성/모델/유료 호출은 금지입니다. '
      'blocked는 승인 입력 허가가 아닙니다. 사용자 결정이 꼭 필요하면 사유를 보고하세요. '
      '사용자에게 한국어로 진행을 알리세요. '
      '사용자 중단/복귀 지시나 승인된 작업의 완료 시 config.json의 enabled=false로 점검을 종료하세요.')

def wake(config,message):
    """Return (action, receipt). One submission attempt; never a blind retry.

    A timeout or spawn error leaves the outcome unknown (the CLI may already have
    delivered), so it is reported as wake_delivery_uncertain, never raised.
    """
    kind=config.get('root_kind','codex')
    try:
        if kind=='claude':
            result=run(['herdr','agent','prompt',config['root_name'],message],60)
            sent=result.returncode==0
            return ('herdr_wake_sent' if sent else 'wake_delivery_uncertain',
                    (result.stdout.strip() or result.stderr.strip())[:400])
        result=run([config['codex_executable'],'queue','--thread',
                    config['root_thread_id'],'--message',message,'--resume'])
        return ('native_wake_queued' if result.returncode==0 else 'wake_delivery_uncertain',
                result.stdout.strip()[:400])
    except (subprocess.TimeoutExpired,OSError,KeyError) as error:
        return ('wake_delivery_uncertain',(type(error).__name__+': '+str(error))[:400])

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--once',action='store_true')
    parser.add_argument('--dry-run',action='store_true',
                        help='observe and report the decision; never send a wake')
    args=parser.parse_args()
    if os.environ.get('HERDR_ENV')!='1':raise SystemExit('HERDR_ENV must be 1')
    lock=(OUT/'watchdog.lock').open('a+b')
    lock.seek(0,2)
    if lock.tell()==0:lock.write(b'1');lock.flush()
    lock.seek(0)
    try:msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
    except OSError:raise SystemExit('A Recoryn watchdog already holds this lock')
    if not args.dry_run:
        save('process.json',{'pid':os.getpid(),'started_at':stamp(),'script':str(Path(__file__))})
    event('started',pid=os.getpid(),once=args.once,dry_run=args.dry_run)
    notified_workers,last_sent_ci=previous_wake()
    last_wake=0.0;last_ci=-1e9;ci_state={}
    initial_due=True
    config={}
    while True:
        started=time.monotonic()
        try:
            config=json.loads(CONFIG.read_text(encoding='utf-8'))
            if not config.get('enabled'):
                event('disabled');break
            root_id=config['root'];worker_ids=config['workers']
            root_kind=config.get('root_kind','codex')
            worker_kind=config.get('worker_kind','codex')
            if root_kind not in WAKE_STATES:raise RuntimeError('Unknown root_kind: '+root_kind)
            root=agent(root_id,root_kind)
            if root_kind=='claude' and root.get('name')!=config.get('root_name'):
                raise RuntimeError('Root name mismatch: '+str(root.get('name')))
            workers={}
            for pane in worker_ids:
                try:workers[pane]=agent(pane,worker_kind)
                except Exception as error:
                    workers[pane]={'pane_id':pane,'agent_status':'unavailable',
                                   'error':type(error).__name__}
            if started-last_ci>=config.get('ci_poll_seconds',300):
                ci_state=ci();last_ci=started
            settled=settled_workers(workers)
            new_settled=any(notified_workers.get(pane)!=state for pane,state in settled.items())
            ci_key=json.dumps(ci_state,sort_keys=True)
            terminal=any(item.get('status')=='completed' for item in ci_state.get('runs',[]))
            eligible=new_settled or \
                     ((terminal or ci_state.get('errors')) and ci_key!=last_sent_ci) or \
                     (initial_due and config.get('initial_checkpoint',False))
            action='observe'
            wake_states=WAKE_STATES[root_kind]
            if root.get('agent_status') in wake_states and eligible and \
               started-last_wake>=config.get('wake_cooldown_seconds',120):
                root=agent(root_id,root_kind)
                if root.get('agent_status') in wake_states:
                    message=prompt(config,workers,ci_state)
                    if args.dry_run:
                        action='dry_run_would_wake'
                        event(action,worker_states=workers,ci_head=ci_state.get('head'),
                              root_status=root.get('agent_status'))
                    else:
                        # Mark this observation notified and record the attempt durably
                        # BEFORE submitting: an unknown outcome is never resubmitted,
                        # also after a restart (HP03-WD-01). Next pass inspects state.
                        attempt=stamp()
                        event('wake_attempt',attempt=attempt,worker_states=workers,ci=ci_state)
                        notified_workers.update(settled)
                        last_sent_ci=ci_key;last_wake=started
                        initial_due=False
                        action,receipt=wake(config,message)
                        event(action,attempt=attempt,worker_states=workers,ci=ci_state,
                              receipt=receipt)
            elif root.get('agent_status')=='blocked':action='blocked_no_input'
            elif root.get('agent_status')=='working':action='working_no_input'
            if not args.dry_run:
                save('status.json',{'observed_at':stamp(),'pid':os.getpid(),'root':root,
                    'root_kind':root_kind,'root_name':config.get('root_name'),
                    'workers':workers,'ci':ci_state,'action':action,'pending_followup':eligible,
                    'poll_seconds':config.get('poll_seconds',60),
                    'direct_git_product_assignment_writes':False,'approval_ui_input':False})
            if args.once:
                print(json.dumps({'action':action,'eligible':bool(eligible),'root':root,
                                  'workers':workers,'ci_head':ci_state.get('head'),
                                  'ci_runs':ci_state.get('runs'),'dry_run':args.dry_run},
                                 ensure_ascii=False))
                break
        except Exception as error:
            event('check_error',type=type(error).__name__,message=str(error)[:240])
            save('last-error.json',{'at':stamp(),'type':type(error).__name__,
                                    'message':str(error)[:240]})
            if args.once:raise
        time.sleep(config.get('poll_seconds',60) if isinstance(config,dict) else 60)
    lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_UNLCK,1);lock.close()

if __name__=='__main__':main()
