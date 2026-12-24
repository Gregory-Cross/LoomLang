"""Generate public ordinary mathematical evidence, independent cost predictions.
No attacks, malformed hosts, or runtime mutations."""
import copy,json,sys,itertools
from pathlib import Path
from allow11 import M_of,bound
def cycle(n):
 G=[[i,(i+1)%n] for i in range(n)]
 R=[[2*i,2*((i-1)%n)+1] for i in range(n)]
 H=[[2*i for i in range(n)],[1]+[2*i+1 for i in range(n-1,0,-1)]]
 D=[None]*(2*n)
 for i in range(n):
  for d in (2*i,2*i+1):
   u=i if d%2==0 else (i+1)%n
   h=0 if d%2==0 else 1;D[d]=[u,R[u].index(d),h,H[h].index(d),d^1]
 A=[[0,0,n]]+[[0,i,i-1] for i in range(1,n)]
 return [n,G,0,[R,D,H,A]]
def nonplan(mode,s,iso):
 Q=list(itertools.combinations(range(5),2)) if mode==1 else list(itertools.product(range(3),range(3,6)))
 b=5 if mode==1 else 6; G=[];P=[];O=[[1,i] for i in range(b)]
 for k,(u,v) in enumerate(Q):
  V=[u]
  for _ in range(s):
   V.append(len(O));O.append([k+2,len(V)-1])
  V.append(v);E=[]
  for x,y in zip(V,V[1:]):E.append(len(G));G.append([x,y])
  P.append([V,E])
 O.extend([[0,0] for _ in range(iso)])
 return [len(O),G,mode,[list(range(b)),P,O]]
def lean(v):
 if type(v)==int:return f'(.nat {v})'
 return '(.tuple ['+','.join(map(lean,v))+'])'
rows=[]
def add(label,v,expected):
 m=M_of(v);rows.append(dict(name=label,input=v,expected=expected,M=m,grant=bound(m)))
for n in (3,5,10,17,25):
 x=cycle(n);add(f'cycle{n}-right',x,'planar.0')
 y=copy.deepcopy(x);y[3][1][-1][4]=0;add(f'cycle{n}-wrong-dart',y,'truth.0')
 y=copy.deepcopy(x);y[3][3][-1][1]=0;add(f'cycle{n}-wrong-forest',y,'truth.0')
for mode,s,iso in itertools.product((1,2),(0,1,2),(0,2)):
 x=nonplan(mode,s,iso);tag=f'mode{mode}-sub{s}-iso{iso}';add(tag+'-right',x,f'planar.{mode}')
 y=copy.deepcopy(x);y[3][0][-1]=0;add(tag+'-wrong-branch',y,'truth.0')
 y=copy.deepcopy(x);y[3][1][-1][1][-1]=0;add(tag+'-wrong-last-path',y,'truth.0')
 if iso:
  y=copy.deepcopy(x);y[3][2][-1]=[0,1];add(tag+'-wrong-last-owner',y,'truth.0')
o=Path(sys.argv[1]);o.mkdir(exist_ok=True)
(o/'PANEL11.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
for i in range(0,len(rows),12):
 part=rows[i:i+12]
 text='import Price11\nopen LoomE3 LoomE3.ExactPlan663\nset_option maxRecDepth 100000\nset_option maxHeartbeats 60000000\n'
 for row in part:
  text+=f'#eval ("{row["name"]}",price11 {lean(row["input"])} 256)\n'
 (o/f'Panel11_{i//12}.lean').write_text(text)
print(len(rows))
