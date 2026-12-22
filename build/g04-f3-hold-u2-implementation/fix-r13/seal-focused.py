"""Keep the full raw-copy seal, with a practical primary judgement inventory."""
from pathlib import Path
import hashlib,json,shutil
s=Path(__file__).resolve().parent;own=s.parent
read=lambda p:json.loads(p.read_text('utf8'))
def rec(p):
 b=p.read_bytes();lf=b.replace(b'\r\n',b'\n')
 return {'bytes':len(b),'raw_sha256':hashlib.sha256(b).hexdigest(),'lf_bytes':len(lf),'lf_sha256':hashlib.sha256(lf).hexdigest()}
old=read(s/'seal.json');assert len(old['inventory'])==49110
assert not (s/'seal-broad-r1.json').exists()
shutil.copyfile(s/'seal.json',s/'seal-broad-r1.json')
manifest=read(s/'observations-manifest.json');selected={}
for n,v in manifest.items():
 p=Path(n)
 if len(p.parts)==4 or p.name in {'query-only.json','entry-wait.json'}:selected[n]=v
focused={'method':'primary judgement/profile JSON only; all native fixture duplicate copies retained unchanged and covered by seal-broad-r1.json','selected':selected,'copied_raw_files_total':len(manifest),'copied_judgement_files':len(selected),'original_full_copy_manifest':rec(s/'observations-manifest.json'),'prior_full_copy_seal':rec(s/'seal-broad-r1.json'),'no_product_or_test_rerun':True}
(s/'judgement-focus.json').write_bytes((json.dumps(focused,indent=2)+'\n').encode())
inventory={}
for n,v in old['inventory'].items():
 rel=Path(n).relative_to('fix-r13').as_posix() if n.startswith('fix-r13/') else None
 if rel is not None and rel.startswith('observations/') and rel not in selected:continue
 inventory[n]=v
for n in ('seal-broad-r1.json','judgement-focus.json','seal-focused.py'):inventory['fix-r13/'+n]=rec(s/n)
for n,v in inventory.items():assert rec(own/n)==v,n
new={**old,'inventory':inventory,'evidence_scope':'primary judgement inventory; original 49110-entry raw fixture-copy seal retained by digest','broad_seal':rec(s/'seal-broad-r1.json'),'native_duplicate_copies_deleted':0,'native_duplicate_entries_in_prior_broad_inventory_only':49110-(len(inventory)-3),'judgement_file_count':len(selected)}
(s/'seal.json').write_bytes((json.dumps(new,indent=2)+'\n').encode());shutil.copyfile(s/'seal.json',own/'seal.json')
print(json.dumps({'status':'BLOCKED','report':rec(own/'report.md')['raw_sha256'],'final':rec(own/'final.json')['raw_sha256'],'seal':rec(own/'seal.json')['raw_sha256'],'primary_inventory':len(inventory),'full_raw_copy_inventory_preserved':49110,'judgement_files':len(selected)}))
