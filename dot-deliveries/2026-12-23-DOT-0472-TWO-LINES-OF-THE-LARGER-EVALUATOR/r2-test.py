import test,json,pathlib,random,collections
from test import q,d,doc,two,write
def e3():
 rng=random.Random(472)
 for prof in ['a3a-pair','a3b-pair']:
  for i in range(100):
   op=['add','sub','compare','get','length','tuple','case'][i%7];x=rng.randrange(256);y=rng.randrange(256)
   yield two('old','combined',doc(f'{prof}-{i}',prof,x,y,op))
def divisions():
 # reconstruct exact frozen input pair/name from R1 projections; no outcome-conditioned choice.
 rows=[json.loads(s) for s in (d/'DIVISIONS.jsonl').read_text().splitlines()]
 assert len(rows)==1000
 for r in rows:
  x,y=r['x'],r['y'];z=doc(r['name'],'a4-pair',x,y,'divmod')
  a=two('r2','combined',z);expected=(0,x) if y==0 else divmod(x,y);want=f'⟨{expected[0]},{expected[1]}⟩'
  a.update(x=x,y=y,expected=want,math_ok=a['after']['projection'].get('result')==want,old_baseline_equal=r['before']['sha256']==a['before']['sha256'])
  yield a
def borders():
 for name,x,y in [('short-wide',256,512),('funded-q-wide',256,1),('funded-r-wide',768,512),('zero-reuses',256,0),('equal-q',255,1)]:
  yield two('probe-new','probe-r2',doc(name,'a4-pair',x,y,'divmod'))
 # same actual-width hold without requiring materialization.
 N=8000000;R=1<<23;w=1+23+R+4*(2*(R+2)).bit_length()+23+1+R+3
 yield two('new','r2',doc('giant-exact-hold','a4-pair',1,N-1,'shl',w,N,'hold'))
 for name,ww,cc,stop in [('oversize',w,N+1,None),('work-short',w-1,N+1,None),('construction-short',w,N,None),('hold',w,N+1,'hold'),('commit',w,N+1,'commit')]:
  yield two('new','r2',doc('giant-'+name,'a4-pair',1,N,'shl',ww,cc,stop))
 # exact aggregate mutant after its build; isolated probe only
 if (q/'aggregate-probe-build/evaluator').exists():
  yield two('probe-r2','aggregate-probe',doc('aggregate-plant','a4-pair',255,1,'divmod'))
if __name__=='__main__':
 write('R2-BORDERS.jsonl',borders());write('R2-E3.jsonl',e3());write('R2-DIVISIONS.jsonl',divisions())
