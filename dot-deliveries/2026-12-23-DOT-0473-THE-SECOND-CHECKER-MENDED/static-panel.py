from reproduce import *
from collections import Counter
m0=load(P);m1=load(D/'certify.py')
# All emitter-supported bound stored starts, not only E3; record refusal categories and separately in-domain.
rows=[]
for p in sorted((I/'reference/ocaml').glob('*.json')):
 try:xs=json.loads(p.read_bytes())
 except:continue
 if not isinstance(xs,list):continue
 for i,d in enumerate(xs):
  if not isinstance(d,dict) or 'program' not in d:continue
  try:profile=d['context']['descriptors']['profile']
  except:continue
  row=dict(file=p.name,index=i,profile=profile,start=d.get('start'))
  try:
   b=a1_emit.written(d);c,_=a1_emit.emit(b,'production')
   subject=digest(d) if profile in ('a3a-pair','a3b-pair') else '0'*64
   row.update(c_sha256=hashlib.sha256(c).hexdigest(),old=m0.check(d,c,subject),new=m1.check(d,c,subject))
  except Exception as e:row['generation_refusal']=str(e)[:160]
  rows.append(row)
(D/'REPOSITORY.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in rows))
print('repo',len(rows),Counter((r['profile'],r.get('old',[None])[0],r.get('new',[None])[0]) for r in rows))
# Blind mutants, verify generator's manifest and exact baseline binding. Structural only, no execution.
B=Q/'blind-mutants';r=[]
for x in json.loads((B/'MANIFEST.json').read_text()):
 d,c=read(x['base']);mut=(B/x['mutant']).read_bytes()
 assert hashlib.sha256(c.encode()).hexdigest()==x['baseline_sha256'] and hashlib.sha256((G/(x['base']+'.json')).read_bytes()).hexdigest()==x['start_sha256'] and hashlib.sha256(mut).hexdigest()==x['mutant_sha256']
 z=dict(id=x['id'],base=x['base'],category=x['category'],old=m0.check(d,mut,digest(d)),new=m1.check(d,mut,digest(d)))
 r.append(z)
(D/'BLIND-RESULTS.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in r));print('blind',Counter((x['old'][0],x['new'][0]) for x in r))
print([x for x in r if x['new'][0]])
