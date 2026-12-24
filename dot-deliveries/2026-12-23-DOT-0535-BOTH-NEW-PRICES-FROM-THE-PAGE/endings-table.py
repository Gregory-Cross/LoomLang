from pathlib import Path
import csv,lzma,json,hashlib,collections
p=Path('q0535/work');d=Path('q0535/delivery')
sets={t:list(csv.DictReader((p/f'{t}-SET.tsv').open(),delimiter='\t')) for t in ['old','new']}
starts={t:(p/f'{t}-starts.jsonl').read_bytes().split(b'\n')[:-1] for t in sets}
last={}
for t in sets:
 with lzma.open(p/f'{t}-records.jsonl.xz','rt') as f:
  last[t]={(n,o):json.loads(s.splitlines()[-1]) if s else None for n,o,s in map(json.loads,f)}
def sem(l):
 if l is None:return None
 if 'projection' in l:return {k:l['projection'][k] for k in ('result','stop','failure','public_actions','later_readable_state') if k in l['projection']}
 if 'report' in l:return {'report':l['report']}
 return {'kind':l.get('kind')}
def paths(a,b,path=''):
 if type(a)!=type(b):return [path]
 if isinstance(a,dict):
  return [px for k in sorted(set(a)|set(b)) if a.get(k)!=b.get(k) or k not in a or k not in b for px in ([path+'/'+k] if k not in a or k not in b else paths(a[k],b[k],path+'/'+k))]
 if isinstance(a,list):
  return [path] if a!=b else []
 return [path] if a!=b else []
changed=[]
with (d/'RETUNED-GRANTS.tsv').open('w') as f:
 f.write('document\told_W\tnew_W\tC\tother_start_fields_changed\n')
 for i,r in enumerate(sets['old']):
  if starts['old'][i]==starts['new'][i]:continue
  x,y=[json.loads(starts[t][i]) for t in ['old','new']]
  name=r['name'];changed.append(i)
  assert x['grant']['C']==y['grant']['C'] and {k:x[k] for k in x if k!='grant'}=={k:y[k] for k in y if k!='grant'}
  f.write(f"{name}\t{x['grant']['W']}\t{y['grant']['W']}\t{x['grant']['C']}\t0\n")
with (d/'CHANGED-ENDINGS.tsv').open('w') as f:
 f.write('name\tobserver\tchanged_start\tchanged_terminal_fields\tsemantic_changed\tdisposition\n')
 for i,r in enumerate(sets['old']):
  for o in ['ordinary','linked-exact']:
   k=r['name'],o;a,b=last['old'][k],last['new'][k]
   if a==b:continue
   diff=paths(a,b)
   assert sem(a)==sem(b)
   f.write('\t'.join([k[0],o,str(int(i in changed)),','.join(diff),'0','intended price/grant/account update; semantic outcome preserved'])+'\n')
(p/'changed-index.json').write_text(json.dumps(changed)+'\n')
print('changed starts',len(changed),'all only W; terminal lines',len((d/'CHANGED-ENDINGS.tsv').read_text().splitlines())-1)
