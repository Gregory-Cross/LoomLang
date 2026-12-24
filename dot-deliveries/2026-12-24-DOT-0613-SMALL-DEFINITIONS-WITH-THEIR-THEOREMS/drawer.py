"""Copy one self-contained definition. No calls, no custom declared choices."""
from pathlib import Path
import json,copy,sys
NAMES=('eq','lt','le','min','max','mul','quotient','remainder','bit','mask')
def P(op,a,b):return ('prim',op,a,b)
def L(a):return ('local',a)
def N(a):return ('literal',a)
def C(v):return ('case','option',1,v)
def none():return ('literal',('case','option',2,0,('tuple',)))
def O(a,b,arms):return ('case_of',P('compare',a,b),'order',arms,none())
def body(k):
 x,y=L('x'),L('y')
 if k=='mask':return O(x,x,[(1,C(P('sub',P('shl',N(1),x),N(1))))])
 if k in ('eq','lt','le','min','max'):
  vals={'eq':[N(0),N(1),N(0)],'lt':[N(1),N(0),N(0)],'le':[N(1),N(1),N(0)],'min':[x,x,y],'max':[y,y,x]}[k]
  return O(x,y,[(j,C(v)) for j,v in enumerate(vals)])
 v={'mul':C(P('mul',x,y)),'bit':C(P('and',P('shr',x,y),N(1))), 'quotient':O(N(0),y,[(0,C(('get',P('divmod',x,y),N(0))))]),'remainder':O(N(0),y,[(0,C(('get',P('divmod',x,y),N(1))))])}[k]
 return O(x,y,[(0,v),(1,v),(2,v)])
def intern(pool,v):
 def dec(k,stack=()):
  if k in stack:raise ValueError('cyclic pool')
  a=pool[k]
  if type(a)==int:return a
  if a[0]=='tuple':return ('tuple',*(dec(t,stack+(k,)) for t in a[1]))
  if a[0]=='case':return ('case',a[1],a[2],a[3],dec(a[4],stack+(k,)))
  if a[0]=='natural':return sum((c=='1')<<i for i,c in enumerate(a[2]))
  raise ValueError('unsupported value pool')
 for k in pool:
  if dec(k)==v:return k
 if type(v)==int:raw=v
 elif v[0]=='tuple':raw=['tuple',[intern(pool,z) for z in v[1:]]]
 elif v[0]=='case':raw=['case',v[1],v[2],v[3],intern(pool,v[4])]
 else:raise ValueError('unsupported value')
 i=0
 while 'drawer_'+str(i) in pool:i+=1
 k='drawer_'+str(i);pool[k]=raw;return k
def install(doc,k):
 if k not in NAMES:raise ValueError('unknown drawer definition')
 d=copy.deepcopy(doc);defs=d['program']['definitions'];name=k;i=0
 while name in defs:
  i+=1;name=k+'_'+str(i)
 s={}
 def walk(t):
  q='s'+str(len(s));s[q]=None;o=t[0]
  if o=='local':a=[o,name+'.'+t[1]]
  elif o=='literal':a=[o,intern(d['pool'],t[1])]
  elif o=='prim':a=[o,t[1],[walk(t[2]),walk(t[3])]]
  elif o=='get':a=[o,walk(t[1]),walk(t[2])]
  elif o=='case':a=[o,t[1],t[2],walk(t[3])]
  elif o=='case_of':a=[o,walk(t[1]),t[2],[[j,walk(v)] for j,v in t[3]],walk(t[4])]
  else:raise ValueError('unknown expression')
  s[q]=a;return q
 root=walk(body(k));defs[name]={'parameters':['x'] if k=='mask' else ['x','y'],'root':root,'sites':s}
 return d,name
def load(p):
 def unique(ps):
  d={}
  for k,v in ps:
   if k in d:raise ValueError('duplicate key')
   d[k]=v
  return d
 return json.loads(Path(p).read_text(),object_pairs_hook=unique)
if __name__=='__main__':
 p,k,o=sys.argv[1:];d,n=install(load(p),k);Path(o).write_text(json.dumps(d,separators=(',',':'))+'\n');print(n)
