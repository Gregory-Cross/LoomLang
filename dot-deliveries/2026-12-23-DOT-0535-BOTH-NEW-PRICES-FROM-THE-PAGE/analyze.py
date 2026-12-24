from pathlib import Path
import csv,json,lzma,hashlib,collections
p=Path('q0535/work')
d=Path('q0535/delivery')
def sha(b):return hashlib.sha256(b).hexdigest()
def tab(f):return list(csv.DictReader(f.open(),delimiter='\t'))
sets={t:tab(p/f'{t}-SET.tsv') for t in ['old','sweep','new']}
starts={t:(p/f'{t}-starts.jsonl').read_bytes().split(b'\n')[:-1] for t in sets}
expected={t:{(x['name'],x['observer']):x for x in tab(p/f'{t}-expected.tsv')} for t in sets}
archive={}
for t in sets:
 rr={}
 with lzma.open(p/f'{t}-records.jsonl.xz','rt') as f:
  for n,o,s in map(json.loads,f):
   b=s.encode();e=expected[t][n,o];assert len(b)==int(e['bytes']) and sha(b)==e['sha256'],(t,n,o)
   # No archive event bodies leave scratch. Deserialize for semantic comparison only.
   r=[json.loads(l) for l in s.splitlines()]
   rr[n,o]=r
 assert len(rr)==1104
 archive[t]=rr
print('archive SHA/length confirmed 3312/3312')
names=[x['name'] for x in sets['old']]
assert all([x['name'] for x in sets[t]]==names for t in sets)
def sem(r):
 if not r:return None
 l=r[-1]
 if 'projection' in l:
  return {k:l['projection'][k] for k in ('result','stop','failure','public_actions','later_readable_state') if k in l['projection']}
 if 'report' in l:return {'report':l['report']}
 return {'kind':l.get('kind')}
def status(s):
 if s is None:return 'no record'
 if 'report' in s:return 'pre-entry:'+str(s['report'].get('cause'))
 if 'stop' in s:return 'stop:'+str(s['stop'].get('axis') or s['stop'].get('cause'))
 if 'failure' in s:return 'failure:'+str(s['failure'].get('cause') or s['failure'].get('kind'))
 if 'result' in s:return 'return'
 return '+'.join(sorted(s))
def changed_paths(a,b,path=''):
 if type(a)!=type(b):return [path]
 if isinstance(a,dict):
  o=[]
  for k in sorted(set(a)|set(b)):
   if k not in a or k not in b:o.append(path+'/'+k)
   elif a[k]!=b[k]:o+=changed_paths(a[k],b[k],path+'/'+k)
  return o
 if isinstance(a,list):
  if len(a)!=len(b):return [path+'/length']
  o=[]
  for i,(x,y) in enumerate(zip(a,b)):
   if x!=y:o+=changed_paths(x,y,path+'/'+str(i))
  return o
 return [path] if a!=b else []
def starts_delta(i):
 try:return changed_paths(json.loads(starts['old'][i]),json.loads(starts['new'][i]))
 except:return ['invalid JSON text'] if starts['old'][i]!=starts['new'][i] else []
def event_id(x):
 return tuple(x.get(k) for k in ('definition','occurrence','activation','visit','event'))
def one_short(r):
 return [(event_id(x),x['deficits']) for x in r if x.get('deficits') and 1 in x['deficits'] and (x.get('phase') in ('Refused','WorkCheck','ConstructionCheck') or not x.get('event_debit'))]
# Actual stopping refusal from archive, not generated fact.
def selected_events(r):
 return {event_id(e):e for e in r if 'deficits' in e and e.get('kind')=='private-event'}
for before,after in [('old','sweep'),('sweep','new'),('old','new')]:
 rc=collections.Counter();dc=collections.defaultdict(set)
 for i,name in enumerate(names):
  if starts[before][i]!=starts[after][i]:rc['start']+=1;dc['start'].add(name)
  for o in ['ordinary','linked-exact']:
   k=(name,o);a,b=archive[before][k],archive[after][k];e1,e2=expected[before][k],expected[after][k]
   for typ,cond in [('record',e1['sha256']!=e2['sha256'] or e1['exit']!=e2['exit']),('ending',(a[-1:]!=b[-1:] or e1['exit']!=e2['exit'])),('semantic',sem(a)!=sem(b) or e1['exit']!=e2['exit'])]:
    if cond:rc[typ]+=1;dc[typ].add(name)
 print(before,after,dict(rc),{t:len(v) for t,v in dc.items()})
# Detailed final-versus-old endings (ordinary and exact usually semantic identical).
with (d/'CHANGED-ENDINGS.tsv').open('w') as f:
 f.write('name\tobserver\told_end\tnew_end\tstart_changed\tchanged_start_paths\n')
 for i,name in enumerate(names):
  for o in ['ordinary','linked-exact']:
   k=(name,o);a,b=archive['old'][k],archive['new'][k]
   if sem(a)!=sem(b) or expected['old'][k]['exit']!=expected['new'][k]['exit']:
    f.write('\t'.join([name,o,status(sem(a)),status(sem(b)),str(int(starts['old'][i]!=starts['new'][i])),','.join(starts_delta(i))])+'\n')
# One-unit exact refusal controls: record event paid status and new actual deficits at same reached event.
with (d/'THRESHOLDS.tsv').open('w') as f:
 f.write('document\tobserver\tevent\told_deficit\tnew_deficit\tnew_terminal\tstart_changed\n')
 for i,n in enumerate(names):
  for o in ['ordinary','linked-exact']:
   k=(n,o);a,b=archive['old'][k],archive['new'][k]; bb=selected_events(b)
   for e,df in one_short(a):
    q=bb.get(e)
    f.write('\t'.join([n,o,str(e),str(df),str(q['deficits']) if q else 'unreached',status(sem(b)),str(int(starts['old'][i]!=starts['new'][i]))])+'\n')
# Candidate digest proof, split rows <85KB. Exposed first SET fact disclosed separately.
pred=[json.loads(x) for x in (p/'new-private.jsonl').read_text().splitlines()]
head='name\tobserver\tstart_sha256\texit\tbytes\tsha256\tmatch\n'
lines=[head]; size=len(head); part=1
for x in pred:
 n=names[x['index']];e=expected['new'][(n,x['observer'])]
 eq=(x['exit'],x['bytes'],x['sha256'])==(int(e['exit']),int(e['bytes']),e['sha256'])
 line='\t'.join(str(t) for t in [n,x['observer'],x['start_sha256'],x['exit'],x['bytes'],x['sha256'],int(eq)])+'\n'
 if size+len(line)>84000:(d/f'PREDICTED-{part:02}.tsv').write_text(''.join(lines));part+=1;lines=[head];size=len(head)
 lines.append(line);size+=len(line)
if len(lines)>1:(d/f'PREDICTED-{part:02}.tsv').write_text(''.join(lines))
