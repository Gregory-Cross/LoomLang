from model import *
from predictions import PC,ranks
from pathlib import Path
import json
P=Path(__file__).parent
def make(reader,mode,grant=(10**15,10**15),trace=False):
 g=Graph({'key':2});p=g.tup((g.nat(1),g.nat(2)));T=g.tup((p,p))
 y=g.build([[1,2],[1,2 if reader=='equal' else 3]])
 m=Meter(g,mode=mode,grant=grant,trace=trace)
 return m,T,y
def run(m,x,y):
 try:v=m.compare(x,y);return {'kind':'return','out':serial(v)}
 except Cut as e:return {'kind':'stop','axis':e.args[0],'event':m.last}
 except Limit as e:return {'kind':'incomplete','reason':str(e)}
pairs=[('shape',[0],[0,0]),('kind',1,[1]),('width',1,3),('digit',2,3),('choice',{'case':['option',1,2]},{'case':['key',1,2]}),('ordinal',{'case':['option',0,[]]},{'case':['option',1,[]]}),('matrix',[[1,2],[3,4]],[[1,2],[3,5]])]
pred=[]
for k,x,y in pairs:
 for mode in ('bool','evidence'):
  p=PC(mode);p.equal(x,y);pred.append(dict(key=k,mode=mode,a=x,b=y,comparison=p.comparisons[0]))
(P/'CONTROL-PREDICTIONS.json').write_text(json.dumps(pred,separators=(',',':'))+'\n')
if __name__=='__main__':
 with open(P/'CONTROLS.jsonl','w') as f:
  for d in range(11):
   for typ in ('alias','shared-shared','shared-copy','copy-copy'):
    for mode in ('bool','evidence'):
     g=Graph({'key':2});a=g.copied(d) if typ=='copy-copy' else g.shared(d)
     b=a if typ=='alias' else g.shared(d) if typ=='shared-shared' else g.copied(d)
     m=Meter(g,mode=mode);r=run(m,a,b);w=24*2**d-11+(3 if mode=='bool' else 0);c=2 if mode=='bool' else 0
     ok=r['kind']=='return' and m.paid==[w,c] and m.rows['eq.header']==2**(d+1)-1
     print(json.dumps(dict(key='sharing',d=d,type=typ,mode=mode,actual=r,paid=m.paid,expected=[w,c],exact=ok,a=metric(a),b=metric(b),pair_visits=m.rows['eq.header'],peak_frames=m.maxframe),separators=(',',':')),file=f)
  g=Graph({'key':2});a,b=g.shared(1000),g.shared(1000);m=Meter(g,mode='evidence',grant=(1000,100));r=run(m,a,b)
  print(json.dumps(dict(key='huge-prefix',result=r,paid=m.paid,expected=[999,0],exact=r['kind']=='stop' and m.paid==[999,0] and r['event']['event']=='eq.header' and len(r['event']['detail']['path'])==111,a=metric(a),b=metric(b)),separators=(',',':')),file=f)
  for p in pred:
   g=Graph({'key':2});a,b=g.build(p['a']),g.build(p['b']);m=Meter(g,mode=p['mode']);r=run(m,a,b);ok=r['kind']=='return' and m.cmp[0]==p['comparison']
   print(json.dumps(dict(key=p['key'],mode=p['mode'],actual=m.cmp[0],expected=p['comparison'],exact=ok),separators=(',',':')),file=f)
  for tag,typ,mode,grant,paid in [('reader-equal-B','equal','bool',(72,2),[72,2]),('reader-equal-C','equal','evidence',(69,0),[69,0]),('reader-diff-B','diff','bool',(72,2),[72,2]),('reader-diff-C','diff','evidence',(81,7),[81,7]),('reader-cut-W','diff','evidence',(80,7),[78,5]),('reader-cut-C','diff','evidence',(81,6),[78,5]),('reader-cut-both','diff','evidence',(80,6),[78,5])]:
   m,a,b=make(typ,mode,grant,True);r=run(m,a,b);is_cut='cut' in tag;ok=m.paid==paid and r['kind']==('stop' if is_cut else 'return')
   if is_cut:ok=ok and r['event']['event']=='eq.witness' and r['axis']==('construction' if tag.endswith('-C') else 'work')
   elif typ=='diff':ok=ok and m.cmp[0]['path']==[1,1]
   print(json.dumps(dict(key=tag,mode=mode,grant=grant,result=r,paid=m.paid,expected=paid,exact=ok,trace=m.trace),separators=(',',':')),file=f)
 seq=[0,1,2,3,[],[0],[1],[0,0],[1,0],{'case':['option',0,[]]},{'case':['option',1,0]},{'case':['key',0,0]},{'case':['truth',1,[]]}]
 def key(v):
  if type(v)==int:return (0,v)
  if type(v)==list:return(1,len(v),tuple(map(key,v)))
  a=v['case'];return(2,ranks[a[0]],a[1],key(a[2]))
 matrix=[];n=0
 with open(P/'ORDER.jsonl','w') as f:
  for a in seq:
   row=[]
   for b in seq:
    g=Graph({'key':2});m=Meter(g,mode='order');r=run(m,g.build(a),g.build(b));expected=(key(a)>key(b))-(key(a)<key(b));got=m.cmp[0]['sign'];row.append(got)
    n+=got==expected;print(json.dumps(dict(a=a,b=b,sign=got,expected=expected,exact=got==expected,paid=m.paid),separators=(',',':')),file=f)
   matrix.append(row)
 K=len(seq);anti=all(matrix[i][j]==-matrix[j][i] for i in range(K) for j in range(K));ref=all(matrix[i][i]==0 for i in range(K));trans=all(not(matrix[i][j]<=0 and matrix[j][k]<=0) or matrix[i][k]<=0 in (True,) for i in [] for j in [] for k in []) if False else all(not(matrix[i][j]<=0 and matrix[j][k]<=0) or matrix[i][k]<=0 for i in range(K) for j in range(K) for k in range(K))
 (P/'ORDER-LAWS.json').write_text(json.dumps(dict(values=K,pairs=K*K,matched=n,reflexive=ref,antisymmetric=anti,transitive=trans,triples=K**3),indent=2)+'\n')
