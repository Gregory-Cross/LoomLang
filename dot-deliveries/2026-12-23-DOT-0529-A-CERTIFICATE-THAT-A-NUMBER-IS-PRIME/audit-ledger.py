"""Rebind every recorded start to frozen corpus and source program before sealing."""
import json,hashlib,sys,collections
from pathlib import Path
p=Path(__file__).parent
sys.path.insert(0,str(p/'examples/11-prime-certificate'))
from produce import raw,make_start,input_of
from make_program import build
from panel import mutants
def sha(x):return hashlib.sha256(x).hexdigest()
def readj(path):return [json.loads(l) for l in path.open()]
corpus=readj(p/'CORPUS.jsonl');rows=readj(p/'RUNS.jsonl')
by={x['key']:x for x in corpus};assert len(by)==len(corpus)
seen={x['key']:x for x in rows};assert len(seen)==len(rows)
order=(p/'ORDER.txt').read_text().splitlines();assert len(order)==len(set(order))==len(corpus) and set(order)==set(by)
assert sha((p/'CORPUS.jsonl').read_bytes())=='e6e7a566debdf21a41f8a48ef18406380a191e1f3759d00bf2367eab8a7cde7b'
assert sha((p/'ORDER.txt').read_bytes())=='4eb14ad4c7643d6091f2288b6223d25dd66977a3477b8d52117805d169db7333'
normal=build();mu={k:z for k,_,_,_,z in mutants()}
assert sha(raw(normal))==sha((p/'examples/11-prime-certificate/program.json').read_bytes())
issues=[]; matched=0; outcomes=collections.Counter()
for r in rows:
 k=r['key'];x=by[k];assert x['data'] is not None
 assert x['expected']==r['expected'] and x['kind']==r['kind']
 program=mu.get(k,normal);assert sha(raw(program))==x['program_sha256']
 d=make_start(input_of(x['data']),program);assert sha(raw(d))==r['start_sha256'],k
 a,b=r['reference'],r['model']
 comp='match' if a.get('exit')==b.get('exit')==0 and a['sha256']==b['sha256'] and a['size']==b['size'] else 'different' if a.get('exit')==b.get('exit')==0 else 'incomplete'
 assert comp==r['comparison']
 if comp=='match':
  assert a['size']>0 and a['lines']==b['lines'] and a['lines']>0
  if r['reference_status']==r['model_status']==x['expected']:matched+=1
  else:issues.append([k,'result',r['reference_status'],r['model_status'],x['expected']])
  if tuple(a.get('paid') or ())!=tuple(map(int,b.get('paid') or ())) or a.get('ndiv')!=b.get('ndiv') or tuple(a.get('div') or ())!=tuple(map(int,b.get('div') or ())):
   issues.append([k,'price extraction'])
 else:issues.append([k,comp,r['reference_status'],r['model_status']])
 outcomes[r['kind'],comp]+=1
missing=[k for k in order if k not in seen]
with (p/'NOT-RUN.tsv').open('w') as f:
 print('key\tkind\texpected\tstanding',file=f)
 for k in missing:print(k,by[k]['kind'],by[k]['expected'],'NOT RUN / no completed actual pair recorded',sep='\t',file=f)
report={'frozen':len(corpus),'actual_rows':len(rows),'matched_expected_complete':matched,'unrecorded':len(missing),'first_unrecorded':missing[0] if missing else None,'issues':issues,'by_kind_and_comparison':[{'kind':k,'comparison':c,'count':n} for (k,c),n in sorted(outcomes.items())],'note':'Start hashes and program/corpus hashes recomputed. Actual streams retained only SHA-256, byte length, count, terminal and debit summaries; raw records not stored. At outer time cap, first unrecorded key may have been interrupted during execution or slot wait; no affirmative claim.'}
(p/'AUDIT.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))
