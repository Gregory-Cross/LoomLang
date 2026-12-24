"""Public mathematical finite sample: all 1x1, 1x2, 2x1, 2x2 and a fixed 3x3 draw.
For each G generate exact lower words and one nonzero minimum witness when one exists.
No model outputs consulted."""
import itertools,random,json,sys
from pathlib import Path
from allow_code650 import grant
def short(n,m,d):
 B=max(1,max(6,n,m,2**m,d).bit_length());c=(4*B+4).bit_length();k=(n+3)*(2**m+3*m+4)
 return k*(25*B+20*c+62),k*(2*B+6)
def rows(G,n):return [[sum(G[i][j] for i in range(len(G)) if a>>i&1)%2 for j in range(n)] for a in range(2**len(G))]
cases=[]
def add(G,n,m,name):
 L=rows(G,n);good=[(sum(w),i) for i,w in enumerate(L) if any(w)]
 if good:
  d,a=min(good);coef=[a>>i&1 for i in range(m)];word=L[a];expect='code.0'
 else: d=1;coef=[0]*m;word=[0]*n;expect='truth.0'
 for wrong in (False,True):
  q=d+1 if wrong else d
  v=(n,G,q,0,[coef,word],L)
  cases.append(dict(name=name+('-wrong' if wrong else '-base'),values=v,expected=('truth.0' if wrong else expect),refined=grant(n,m,q),short=short(n,m,q),n=n,m=m,d=q))
for m,n in ((1,1),(1,2),(2,1),(2,2)):
 for idx,raw in enumerate(itertools.product((0,1),repeat=m*n)):
  add([list(raw[i*n:(i+1)*n]) for i in range(m)],n,m,f'm{m}n{n}g{idx}')
rng=random.Random(663)
for i in range(12):
 add([[rng.randrange(2) for _ in range(3)] for _ in range(3)],3,3,f'draw3-{i}')
def lean(v):
 if type(v)==int:return f'(.nat {v})'
 return '(.tuple ['+','.join(map(lean,v))+'])'
o=Path(sys.argv[1]);o.mkdir(exist_ok=True)
(o/'PANEL13.json').write_text(json.dumps(cases,separators=(',',':'))+'\n')
for i in range(0,len(cases),16):
 s='import Price13_663\nopen LoomE3 LoomE3.ExactCode646\nset_option maxRecDepth 100000\nset_option maxHeartbeats 60000000\n'
 for row in cases[i:i+16]:s+=f'#eval ("{row["name"]}",plainPrice {lean(row["values"])} 256)\n'
 (o/f'Panel13_{i//16}.lean').write_text(s)
print(len(cases))
