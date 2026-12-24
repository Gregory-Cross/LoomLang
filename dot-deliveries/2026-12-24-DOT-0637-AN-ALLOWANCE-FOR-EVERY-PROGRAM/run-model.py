"""Bound shelf count interpreter, mathematical output only. No native execution claimed by this file."""
import json,pathlib,sys,hashlib
D=pathlib.Path(__file__).parent;T=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(T))
import run,allow
from formulas import walk,planar
Q=pathlib.Path(sys.argv[2])
def M(x):
 if type(x)is int:return abs(x)
 if isinstance(x,list):return max(map(M,x),default=0)
 if isinstance(x,dict):return max(map(M,x.values()),default=0)
 return 0
def calc(num,x):
 q,e=x['question'],x['evidence'];n=q['n'];m=len(q['edges'])
 if num=='09':return walk(n,m,len(e['path']),M(x))
 return planar(n,m,len(e['faces']),sum(map(len,e['rotations'])),sum(map(len,e['faces'])),sum(i==r[0]for i,r in enumerate(e['forest'])),M(x))
out=[]
for r in json.loads((D/'PANEL.json').read_text()):
 num=r['number'];x=r['data'];base=next((Q/'examples').glob(num+'-*'));p=json.loads((base/'program.json').read_text());d,_,_=run.make_start(p,'shortest'if num=='09'else 'planarity',dict(data=x,grant=dict(W=1000000,C=1000000)))
 v=allow.count(d);up=calc(num,x);assert v and all(a<=b for a,b in zip(v[:2],up))
 z=dict(number=num,n=r['n'],paid=v[:2],bound=up,ending=v[2],ratios=[a/b for a,b in zip(up,v[:2])])
 out.append(z);print(json.dumps(z))
(D/'MODEL.json').write_text(json.dumps(out,indent=2)+'\n')
