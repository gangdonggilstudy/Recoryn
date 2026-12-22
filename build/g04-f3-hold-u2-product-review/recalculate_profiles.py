"""Recompute independent profile arithmetic from raw enqueue/grant/return events."""
import json
import math
from pathlib import Path

H=Path(__file__).resolve().parent
summaries={}
for label in ('lf-new89','lf-regression2338','crlf-new89','crlf-regression2338'):
    rows=[]
    for case in (9,10):
        paths=list((H/label/'pytest-temp').rglob(f'profile-{case}.json'))
        if not paths:continue
        assert len(paths)==1
        data=json.loads(paths[0].read_bytes())
        grants={};intervals={};pending=set();overtakes=[]
        for event,ordinal,kind,stamp in data['events']:
            if event=='enqueue' and kind=='capture':pending.add(ordinal)
            elif event=='grant':
                if kind!='capture' and pending:overtakes.append((ordinal,sorted(pending)))
                grants[ordinal]=(kind,stamp)
            elif event=='return':
                if ordinal in grants:
                    actual_kind,start=grants[ordinal];assert actual_kind==kind
                    intervals[ordinal]=(kind,start,stamp)
                pending.discard(ordinal)
        assert not overtakes
        samples=[]
        for sample in data['samples']:
            q=sample['ordinal'];kind,begin,end=intervals[q];assert kind=='capture'
            enqueue=sample['enqueue']
            ahead=[v for k,v in intervals.items() if k!=q and v[0]=='capture' and v[2]>enqueue and v[1]<begin]
            leading=[v for v in intervals.values() if v[0]!='capture' and v[1]<=enqueue<v[2]]
            assert len(leading)<=1 and len(ahead)<=1
            delta=leading[0][2]-enqueue if leading else 0.
            gamma=sum(v[2]-max(v[1],enqueue) for v in ahead)
            own=end-begin; elapsed=sample['done']-sample['entry'];residual=elapsed-delta-gamma-own
            assert residual>=0
            for k,v in [('delta',delta),('gamma',gamma),('s_own',own),('E',elapsed),('r',residual)]:assert abs(v-sample[k])<1e-9,(case,k)
            samples.append({'ordinal':q,'delta':delta,'gamma':gamma,'s_own':own,'r':residual,'E':elapsed})
        service=max(x['s_own'] for x in samples);residual=max(x['r'] for x in samples)
        emax=1.5+service+service+residual
        b,rate=(1,.5) if case==9 else (2,1.)
        required=b+math.ceil(rate*emax)
        delta=max(x['delta'] for x in samples)
        assert abs(emax-data['E_max'])<1e-9 and required==data['F_required']
        assert delta<=1.5 and required<=4
        rows.append({'case':case,'raw_path':str(paths[0].relative_to(H)),'injected_hold':data['injection']['inject_end']-data['injection']['inject_start'],'management_delta_max':delta,'s_cap':service,'s_own_bound':service,'Gamma_bound':service,'r_bound':residual,'E_max':emax,'b':b,'lambda':rate,'F_required':required,'F_actual':4,'no_overtakes':True,'samples':samples})
    summaries[label]=rows
with (H/'independent-profile-arithmetic.json').open('xb') as f:f.write((json.dumps(summaries,indent=2)+'\n').encode())
print(json.dumps({k:[{q:v for q,v in r.items() if q in ('case','management_delta_max','E_max','F_required')} for r in rows] for k,rows in summaries.items()}))
