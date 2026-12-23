import json, glob, os
rows = []
for s in sorted(glob.glob('runs/*/summary.json')):
    d = json.load(open(s, encoding='utf-8'))
    if 'runs' not in d:
        continue
    agg = {}
    for r in d['runs']:
        for k, v in (r.get('outcomes') or {}).items():
            agg[k] = agg.get(k, 0) + v
    rows.append({'label': d['label'], 'eol': d['eol'], 'product': os.path.basename(d['product']), 'processes': len(d['runs']),
                 'outcomes': agg, 'wall_s': [r['wall_s'] for r in d['runs']][:3],
                 'mem_min_ram_commit': [min(r['memory']['ram_gb'] for r in d['runs']), min(r['memory']['commit_free_gb'] for r in d['runs'])],
                 'args': d['pytest_args']})
open('evidence/runs-summary.json', 'w', encoding='utf-8').write(json.dumps(rows, ensure_ascii=False, indent=1) + '\n')
for r in rows:
    print(r['label'], r['eol'], r['product'], r['processes'], r['outcomes'], r['wall_s'], r['mem_min_ram_commit'])
