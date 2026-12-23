import sys, json, copy, hashlib
from pathlib import Path
from checker import PROGRAM,document,Meter,show,unpack,encode
root=Path(__file__).parent
# Compared against authored stable program, not independently generated implementation.
assert PROGRAM==json.loads((root/'PROGRAM.json').read_text())
plans={r['key']:r for r in map(json.loads,(root/'R1-NATIVE-PLAN.jsonl').read_text().splitlines())}
added=json.loads((root/'ADDED-TESTS.json').read_text())
author=json.loads((root/'R1-ADDED-MUTATIONS.json').read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def children(node):
 op,*a=node
 if op in ('literal','local'):return []
 if op in ('call','prim'):return a[1]
 if op=='case_of':return [a[0],*[x[1] for x in a[2]],*([a[3]] if a[3] is not None else [])]
 if op in ('let','get'):return a
 if op=='case':return [a[2]]
 if op=='length':return [a[0]]
 raise ValueError(node)
def reachable(sites,root):
 seen=set();pending=[root]
 while pending:
  k=pending.pop()
  if k not in seen:seen.add(k);pending.extend(children(sites[k]))
 return seen
def run(doc):
 m=Meter(doc,100000);v=show(m.run())
 return dict(result=v,W=m.W,C=m.C,E=m.E)
targets=[('added-0','vecScan','s5'),('added-1','orthRow','s5'),('added-2','sequence','s5')]
for key,d,s in targets:
 r=plans[key];assert r['prog']=='p' and r['cohort']=='new'
 a=added[int(key[6:])]
 assert d+':'+s in a['catches']
 doc=copy.deepcopy(document(unpack(r['obj']),key,{'W':100000,'C':10**9}))
 clean=run(doc)
 assert clean['result']=='truth.0(⟨⟩)'
 f=doc['program']['definitions'][d]
 sites=f['sites'];before=set(sites);assert reachable(sites,f['root'])==before
 old=sites[s];assert old[0]=='call'
 sites[s]=['literal','true']
 keep=reachable(sites,f['root']);removed=sorted(before-keep)
 for k in removed:del sites[k]
 assert set(sites)==keep
 mutant=run(doc)
 outcome=mutant['result']!=clean['result']
 assert outcome and mutant['result']=='code.2(⟨⟩)'
 compare=next(y for y in author if y['key']==key and y['guard']==d+':'+s)['mutant']
 path=root/(key+'-mutant.json')
 path.write_bytes(encode(doc))
 print(json.dumps(dict(key=key,guard=d+':'+s,old=old,new=sites[s],removed=removed,document_sha256=sha(path.read_bytes()),healthy=clean,mutant=mutant,killed=outcome,author_mutant_comparison={k:mutant[k]==compare[k] for k in mutant}),ensure_ascii=False),flush=True)
