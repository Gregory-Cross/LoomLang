"""Strict, bounded mathematical input converter. No solver."""
import json,hashlib,sys
from pathlib import Path
DIR=Path(__file__).resolve().parent
def need(b,msg):
 if not b: raise ValueError(msg)
def nat(x,lim=10**6):
 need(type(x)==int and 0<=x<=lim,"expected bounded whole nonnegative number");return x
def load(p):
 def unique(pairs):
  d={}
  for k,v in pairs: need(k not in d,"duplicate member");d[k]=v
  return d
 b=Path(p).read_bytes();need(len(b)<=65536,"file too long")
 return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _:need(False,"nonfinite number"))
def tokens(p):
 b=Path(p).read_bytes();need(len(b)<=65536,"file too long")
 return [l.split() for l in b.decode('ascii').splitlines() if l.strip()]
def num(s): need(s.isascii() and s.isdecimal() and len(s)<=7,"expected decimal integer token");return nat(int(s))
def mask(xs,n):
 need(type(xs)==list,"expected list of places")
 z=0
 for i in xs:
  nat(i,64);need(i>=1,"places are one-based")
  need(not(z & (1<<(i-1))),"repeated cover/cut place cannot be represented")
  z|=1<<(i-1)
 return z
def parse(kind,p,s):
 t=tokens(p);e=load(s)
 if kind=='flow':t=[r for r in t if r[0]!='c']
 need(bool(t),"empty problem")
 h,*a=t
 if kind=='matching':
  if len(h)==4 and h[:2]==['p','binary']:
   l,r=map(num,h[2:]);need(1<=l<=32 and 1<=r<=32 and len(a)==l,'matrix dimensions')
   need(all(len(z)==r and all(x in ('0','1') for x in z) for z in a),'matrix entries must be 0 or 1')
   a=[['e',str(i+1),str(j+1)] for i,row in enumerate(a) for j,b in enumerate(row) if b=='1'];h=['p','bipartite',str(l),str(r),str(len(a))]
  need(len(h)==5 and h[:2]==['p','bipartite'],"expected p bipartite l r m")
  l,r,m=map(num,h[2:]);need(1<=l<=32 and 1<=r<=32 and m<=256 and len(a)==m,"dimension or edge count")
  rows=[0]*l
  for x in a:
   need(len(x)==3 and x[0]=='e',"expected e i j");i,j=map(num,x[1:])
   need(1<=i<=l and 1<=j<=r,"edge outside declared sides");b=1<<(j-1);need(not(rows[i-1]&b),"duplicate edge");rows[i-1]|=b
  need(type(e)==dict and set(e)=={'mates','left','right'} and type(e['mates'])==list,"expected mates, left, right")
  # Map zero sentinel and all positive entries without repairing invalid math.
  mates=[r if nat(j,64)==0 else (j-1 if j<=r else j) for j in e['mates']]
  return [l,r,rows,mates,mask(e['left'],l),mask(e['right'],r)]
 if kind=='flow':
  need(len(h)==4 and h[:2]==['p','max'],"expected p max n m");n,m=map(num,h[2:]);need(2<=n<=32 and m<=256,"dimension or arc count")
  nodes={};arcs=[]
  for x in a:
   if len(x)==3 and x[0]=='n':
    need(x[2] in ('s','t') and x[2] not in nodes,"duplicate/unknown terminal");nodes[x[2]]=num(x[1])
   else:
    need(len(x)==4 and x[0]=='a',"expected a u v capacity");u,v,c=map(num,x[1:]);need(1<=u<=n and 1<=v<=n,"arc outside declared places");arcs.append([u-1,v-1,c])
  need(set(nodes)=={'s','t'} and all(1<=v<=n for v in nodes.values()) and nodes['s']!=nodes['t'] and len(arcs)==m,"terminal or arc count")
  need(type(e)==dict and set(e)=={'flows','cut','value'} and type(e['flows'])==list and len(e['flows'])==m,"one flow per written arc")
  return [n,nodes['s']-1,nodes['t']-1,[a+[nat(f)] for a,f in zip(arcs,e['flows'])],mask(e['cut'],n),nat(e['value'])]
 need(kind=='sorting' and len(h)==4 and h[:2]==['p','comparators'],"expected p comparators n m")
 n,m=map(num,h[2:]);need(1<=n<=10 and m<=256 and len(a)==m and e=={},"sorting bounds/solution must be {}")
 pairs=[]
 for x in a:
  need(len(x)==3 and x[0]=='c',"expected c i j");i,j=map(num,x[1:]);need(i>=1 and j>=1,"one-based wires");pairs.append([i-1,j-1])
 return [n,pairs]
def start(kind,value):
 p=load(DIR/'programs'/f'{kind}.json');pool=p['pool']
 def intern(v):
  if type(v)==list:v=['tuple',[intern(a) for a in v]]
  for k,x in pool.items():
   if type(x)==type(v) and x==v:return k
  k='input_'+str(len(pool));need(k not in pool,"pool collision");pool[k]=v;return k
 root=intern(value);entry=p['program']['entry'];site=p['program']['definitions'][entry]['root']
 return dict(batch='bring-own',start=kind,context=dict(admission='A',admission_map='M',build='B',descriptors=dict(canonical='K0',hash='H0',profile='a4-pair'),export='b',program='P',schedule='no-external-interruption',scope='serial-root'),pool=pool,admissions={'input':root},offered=['input'],builtin_pool=p['builtin_pool'],grant={'W':10**15,'C':10**15},declarations=p['declarations'],program=p['program'],selection=[entry,site if kind=='flow' else 'entry',1])
if __name__=='__main__':
 try:
  k,p,s,o=sys.argv[1:];Path(o).write_text(json.dumps(start(k,parse(k,p,s)),separators=(',',':'))+'\n')
 except (ValueError,KeyError,TypeError,OSError) as e:sys.exit(str(e))
