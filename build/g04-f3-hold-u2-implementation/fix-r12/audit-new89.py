from pathlib import Path
import collections,hashlib,json,sys,xml.etree.ElementTree as ET,re,math
s=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_text('utf8'))
def rec(p):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'LF_sha256':hashlib.sha256(lf).hexdigest()}
pin=read(s/'full-preparation-pin.json');expected=read(s/'nodes-new89.json');assert len(expected)==89
for label in sys.argv[1:]:
 e=s/label;inp=read(e/'input.json');audit=read(e/'audit.json');parent=read(e/'process-input.json');phases=read(e/'phases.json');root=Path(inp['root'])
 assert read(e/'nodes.json')==expected==inp['required_nodes'] and len(set(expected))==89
 assert len(phases)==267 and all(p['outcome']=='passed' and not p.get('wasxfail') for p in phases)
 assert all(sum(p['when']==w for p in phases)==89 for w in ('setup','call','teardown'))
 assert read(e/'collection-errors.json')==[] and read(e/'process.json')['returncode']==0
 assert audit['config']['rootpath']==audit['cwd']==str(root) and audit['config']['inipath']==str(root/'pyproject.toml')
 assert parent['parent_product_imports']==[] and parent['parent_pid']==audit['ppid']
 assert all(Path(v).resolve().is_relative_to(root.resolve()) for v in audit['origins'].values())
 assert audit['nonoverlay_count']==454 and audit['nonoverlay_equal'] and audit['overlay_equal']
 names=set(inp['base_files'])|set(inp['overlay']);assert len(names)==473
 for n,h in inp['base_files'].items():
  if n not in inp['overlay']:assert rec(root/n)['raw_sha256']==h,n
 for n,h in inp['overlay'].items():assert rec(root/n)['raw_sha256']==h,n
 for n,h in inp['canonical_LF_candidate19'].items():assert rec(root/n)['LF_sha256']==h==pin['candidate23'][n],n
 if inp['eol']=='crlf':
  assert all(b'\n' not in (root/n).read_bytes().replace(b'\r\n',b'') for n in names if n.endswith('.py'))
 cases=ET.parse(e/'results.xml').getroot().findall('.//testcase');assert len(cases)==89
 assert not any(c.find(k) is not None for c in cases for k in ('failure','error','skipped'))
 assert b'warnings summary' not in (e/'stdout.log').read_bytes().lower()
 groups=collections.defaultdict(float)
 for p in phases:
  m=re.search(r'G04-HU2-([A-Z])',p['node'])
  if m:group=m[1]
  else:
   assert p['node'] in {n for n in expected if '[' not in n}
   group='audit:'+p['node'].rsplit('::',1)[1]
  groups[group]+=p['duration']
 assert all(v<=60 for v in groups.values()),groups
 profiles={}
 for i in (9,10,11):
  p=next((e/'pytest-temp').rglob('profile-'+str(i)+'.json'));v=read(p)
  summary={k:v.get(k) for k in ('F','F_required','E_max','s_cap','s_own','r','gamma_bound','b','arrival_rate','n_ahead_budget','sealers','FIFO_ok','independent_delta_ok','overtakes','registered_in_original_deadline','outcomes','E_scope')}
  summary.update(max_measured_delta=max(row['delta'] for row in v['samples']),raw=rec(p),path=str(p.relative_to(s)))
  if i!=11:
   assert summary['max_measured_delta']<=1.5 and v['independent_delta_ok'] and v['FIFO_ok'] and v['F']==5
   assert v['F_required']==v['b']+math.ceil(v['arrival_rate']*v['E_max'])<=v['F']
   assert not v['overtakes']
  profiles[str(i)]=summary
 data={'status':'PASS_AUTHOR_ONLY','label':label,'actual89':True,'XML':rec(e/'results.xml'),'phase267_PASS':True,'skip_xfail_error0':True,
  'family_all_phases_seconds':dict(groups),'profiles':profiles,'process':read(e/'process.json'),'child_wall':audit['wall'],
  'nonoverlay454_raw_equal':True,'source473_equal':True,'parent':parent,'config':audit['config'],'origins':audit['origins'],
  'candidate19':inp['canonical_LF_candidate19'],'self_final_approval':False}
 out=e/'result-audit.json';assert not out.exists();out.write_bytes((json.dumps(data,indent=2)+'\n').encode())
 print(json.dumps({'label':label,'count':89,'family_seconds':dict(groups),'profile10':profiles['10'],'wall':audit['wall']}))
