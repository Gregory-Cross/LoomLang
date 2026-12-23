import json,pathlib,sys
import graph,mathcheck
q=pathlib.Path(sys.argv[1]);d=q/'delivery';sys.setrecursionlimit(30000)
def e(f,p,shift=0):return dict(f=f,kind='eisenstein',p=p,shift=shift)
def fac(f,a,b):return dict(f=f,kind='factor',a=a,b=b)
def mod(f,*rows):return dict(f=f,kind='mod',rows=[dict(p=p,factors=fs) for p,fs in rows])
good=[
fac([-1,0,1],[-1,1],[1,1]),e([2,0,1],2),e([-3,0,0,1],3),e([1,0,0,0,1],2,1),
mod([1,1,1],(2,[[1,1,1]])),mod([1,0,1],(3,[[1,0,1]])),mod([1,1,1,1,1],(2,[[1,1,1,1,1]])),
mod([1,-1,1],(2,[[1,1,1]])),mod([1,1,0,1],(2,[[1,1,0,1]])),
mod([1,0,5,3,1],(2,[[1,1],[1,1,0,1]]),(3,[[1,0,1],[1,0,1]])),
fac([2,1,2,1],[2,1],[1,0,1]),e([1,0,0,1,0,0,1],3,1)]
bad=[]
for i in range(25):
 a=i+1
 bad += [
 ('factor-product',fac([a+1,0,1],[a,1],[a,1])),
 ('factor-constant',fac([a,1],[1],[a,1])),
 ('nonmonic',e([2*a,0,2],2)),
 ('composite-prime',e([4*a,0,1],4)),
 ('lower-nondivisibility',e([2*a,1,1],2)),
 ('constant-square',e([4*a,0,1],2)),
 ('mod-reducible',mod([2*a-1,0,1],(2,[[1,0,1]]))),
 ('mod-product',mod([2*a,1,1],(2,[[1,1,1]]))),
 ('degree-common',mod([2*a-1,0,1],(2,[[1,1],[1,1]]))),
 ]
cases=[dict(id=f'P{i:02}',cert=c) for i,c in enumerate(good)]+[dict(id=f'X{i:03}',class_=k,cert=c) for i,(k,c) in enumerate(bad)]
(d/'POLYNOMIALS.json').write_text(json.dumps(cases[:12],indent=2)+'\n')
(d/'WRONG.jsonl').write_text(''.join(json.dumps(x)+'\n' for x in cases[12:]))
(d/'PROGRAM.json').write_text(json.dumps(graph.DOC,ensure_ascii=False,separators=(',',':'))+'\n')
for row in cases:
 c=row['cert'];expect=mathcheck.check(c);assert expect==row['id'].startswith('P'),row
 try:
  out,m=graph.model(c)
  tag=out.j if isinstance(out,graph.Case) and out.ch=='answer' else None;got=tag is not None
  assert got==expect,(row,tag,expect,out)
  item=dict(id=row['id'],expected=expect,tag=tag,shown=fbdisplay if False else graph.fb.display(out),W=m.W,C=m.C,E=m.E,rows=dict(m.rows))
 except RuntimeError as e:item=dict(id=row['id'],expected=expect,cap=str(e))
 print(json.dumps(item,ensure_ascii=False),flush=True)
