from reproduce import *
import collections
# Reuse exactly the safe capacity updater already frozen and run; only its definition.
s=(D/'capacity.py').read_text();exec(s[s.index('def mutate('):s.index('for stem in')])
m0=load(P);m1=load(D/'certify.py')
obs=[json.loads(l) for l in (D/'CAPACITY.jsonl').read_text().splitlines() if l.startswith('{')]
rows=[]
for stem in ('depth-nested-62','depth-nested-63'):
 d,g=read(stem); bound=m1.check(d,g.encode(),digest(d))[1]
 for x in obs:
  if x.get('stem')!=stem or 'peak' not in x:continue
  key=x['table'];n=x['peak']
  for k in (n,n-1,bound[key],bound[key]-1):
   c=mutate(g.encode(),key,k)
   rows.append(dict(stem=stem,table=key,size=k,dynamic_peak=n,universal_bound=bound[key],old=m0.check(d,c,digest(d)),new=m1.check(d,c,digest(d))))
(D/'CAPACITY-STATIC.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in rows))
print(collections.Counter((r['size']==r['universal_bound'],r['new'][0]) for r in rows))
