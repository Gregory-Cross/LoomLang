"""Independent parse of mathematical files and inverse of exact start value."""
import json,sys
from pathlib import Path
def back(k,d):
 pool=d['pool']
 def read(ref,stack=()):
  if ref in stack:raise ValueError("cyclic pool")
  a=pool[ref]
  if type(a)==int:return a
  if a[0]!='tuple':raise ValueError("expected tuple")
  return [read(x,stack+(ref,)) for x in a[1]]
 v=read(d['admissions'][d['offered'][0]])
 # Bind whole program, builtin pool, declarations and literal pool preimages.
 p=json.loads((Path(__file__).resolve().parent/'programs'/f'{k}.json').read_text())
 if any(d[x]!=p[x] for x in ('program','declarations','builtin_pool')) or any(pool[x]!=a for x,a in p['pool'].items()):raise ValueError("wrong program")
 entry=p['program']['entry']
 if d['selection']!=[entry,'s0' if k=='flow' else 'entry',1] or d['context']['descriptors']['profile']!='a4-pair':raise ValueError("wrong execution profile/selection")
 def places(bits):return [i+1 for i in range(bits.bit_length()) if bits>>i&1]
 if k=='matching':
  l,r,rows,ms,A,B=v
  return [l,r,sorted((i+1,j) for i,z in enumerate(rows) for j in places(z)),[0 if m==r else m+1 if m<r else m for m in ms],places(A),places(B)]
 if k=='flow':
  n,s,t,a,b,w=v;return [n,s+1,t+1,[tuple((u+1,v+1,c)) for u,v,c,_ in a],[f for *_,f in a],places(b),w]
 n,a=v;return [n,[tuple((i+1,j+1)) for i,j in a]]
def expected(k,p,s):
 # Independent integer parsing and canonical content, not converter output.
 lines=[x.split() for x in Path(p).read_text().splitlines() if x.strip()]
 if k=='flow':lines=[x for x in lines if x[0]!='c']
 h,*a=lines;e=json.loads(Path(s).read_text())
 if k=='matching':
  if h[1]=='binary':
   l,r=map(int,h[2:]);assert len(a)==l and all(len(z)==r for z in a)
   es=[(i+1,j+1) for i,row in enumerate(a) for j,v in enumerate(row) if int(v)==1]
  else:
   l,r,m=map(int,h[2:]);assert m==len(a);es=sorted(tuple(map(int,x[1:])) for x in a)
  return [l,r,es,e['mates'],sorted(e['left']),sorted(e['right'])]
 if k=='flow':
  n,m=map(int,h[2:]);nodes={x[2]:int(x[1]) for x in a if x[0]=='n'};arcs=[tuple(map(int,x[1:])) for x in a if x[0]=='a'];assert m==len(arcs)
  return [n,nodes['s'],nodes['t'],arcs,e['flows'],sorted(e['cut']),e['value']]
 return [int(h[2]),[tuple(map(int,x[1:])) for x in a]]
if __name__=='__main__':
 k,d,p,s=sys.argv[1:]
 try:
  a=back(k,json.loads(Path(d).read_text()));b=expected(k,p,s)
  if a!=b:raise ValueError("different mathematical content")
  print("MATCH",json.dumps(a,separators=(',',':')))
 except (ValueError,KeyError,TypeError,AssertionError,IndexError) as e:sys.exit("MISMATCH: "+str(e))
