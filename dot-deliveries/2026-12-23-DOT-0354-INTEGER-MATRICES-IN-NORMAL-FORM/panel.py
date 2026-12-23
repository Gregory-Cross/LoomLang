import json,sys,pathlib,copy
import snf,graph
p=pathlib.Path(sys.argv[1]);d=p/'delivery'
spec=[(0,0,[]),(0,2,[]),(2,0,[]),(1,1,[0]),(1,1,[2]),(1,2,[3]),(2,1,[4]),(2,2,[1,0]),(2,3,[2,6]),(3,3,[1,2,6]),(4,4,[1,2,4,8]),(5,5,[1,2,4,8,16])]
cases=[dict(id=f'P{i:02}',certificate=snf.plant(m,n,ds,73+i,steps=2)) for i,(m,n,ds) in enumerate(spec)]
def identitycase(m,n,D,q):
 return dict(m=m,n=n,A=copy.deepcopy(D),D=copy.deepcopy(D),B=copy.deepcopy(D),U=snf.eye(m),Ui=snf.eye(m),V=snf.eye(n),Vi=snf.eye(n),q=q)
controls=[]
for i in range(30):
 a=i+1
 # each is a separate isolated predicate in mathematical checker
 for target in ('shape','UA','BV','Uinv','Vinv','diagonal','sign','divisions'):
  c=identitycase(1,1,[[a]],[])
  if target=='shape':c['A']=[[]]
  if target=='UA':c['A'][0][0]+=1
  if target=='BV':c['D'][0][0]+=1
  if target=='Uinv':c['Ui'][0][0]=i+2
  if target=='Vinv':c['Vi'][0][0]=i+2
  if target=='diagonal':c=identitycase(2,2,[[a,i+1],[0,2*a]],[2])
  if target=='sign':c=identitycase(1,1,[[-i-1]],[])
  if target=='divisions':c=identitycase(2,2,[[a+1,0],[0,2*(a+1)+1]],[2])
  controls.append(dict(id=f'X{i:02}-{target}',target=target,certificate=c))
# Unique inputs across repeat a patterns; use distinct a for all.
# Override repeated 1x1 keys using i+1 and keep values small enough for model.
for i,c in enumerate(controls):
 pass
ob=dict(m=1,n=1,A=[[2]],b=[1],y=[1],g=2,q=[1],t=0,r=1)
obs=[dict(id='OB',certificate=ob)]
for k in ('g','r','q','t','b','y'):
 c=copy.deepcopy(ob)
 if k in ('q','b','y'):c[k][0]+=1
 else:c[k]+=1
 obs.append(dict(id='OB-'+k,certificate=c))
(d/'MATRICES.json').write_text(json.dumps(cases,indent=2)+'\n')
(d/'WRONG.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in controls))
(d/'OBSTRUCTION.json').write_text(json.dumps(obs,indent=2)+'\n')
for kind in ('snf','ob'):
 doc=graph.graph(kind)
 (d/f'PROGRAM-{kind}.json').write_text(json.dumps(doc,ensure_ascii=False,separators=(',',':'))+'\n')
sys.setrecursionlimit(30000)
for row in cases+controls+obs:
 c=row['certificate'];isob=row['id'].startswith('OB');kind='ob' if isob else 'snf';doc=graph.graph(kind)
 checks={'obstruction':snf.obstruction(**c)} if isob else snf.checks(c)
 expect=all(checks.values())
 if 'target' in row:assert [k for k,v in checks.items() if not v]==[row['target']],(row['id'],checks)
 try:
  out,met=graph.model(doc,graph.obinp(c) if isob else graph.inp(c));got=(out==1)
  assert got==expect,(row['id'],got,expect)
  result=dict(id=row['id'],expected=expect,got=got,W=met.W,C=met.C,E=met.E,rows=dict(met.rows),checks=checks)
 except RuntimeError as e: result=dict(id=row['id'],expected=expect,checks=checks,cap=str(e))
 print(json.dumps(result),flush=True)
