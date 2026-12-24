"""Exact replay and restricted transformation tests on bound 0531 optimal witnesses.
No search for alternative optimal original chains; first failure in this finite witness panel only.
"""
import re,pathlib,sys,functools
def bits(z):return max(1,z.bit_length())
def op(a,b,o):return a+b if o=='+' else max(a-b,0)
def old(path):
 d={}
 for f in sorted(path.glob('SEARCH-*.txt')):
  for l in f.read_text().splitlines():
   q=l.split()
   if len(q)<3 or not q[0].isdigit() or not q[1].isdigit():continue
   n,c=int(q[0]),int(q[1]);S={0,1};steps=[];C=0
   for token in q[3:]:
    a,o,b=re.fullmatch(r'(\d+)([+-])(\d+)',token).groups();a,b=int(a),int(b);z=op(a,b,o)
    assert a in S and b in S and z not in S
    steps.append((a,o,b,z));S.add(z);C+=bits(z)
   assert C==c and n in S
   d[n]=(c,steps)
 return d
def repair(S,a,b,o,z,alt=False):
 assert a in S and b in S
 if z in S:return S,0
 if alt and any(x+y==z or max(x-y,0)==z for x in S for y in S):return S|{z},bits(z)
 r=op(a,b,o)
 assert abs(r-z)<=1
 s=set(S);c=0
 if r not in s:s.add(r);c+=bits(r)
 if z not in s:s.add(z);c+=bits(z)
 return frozenset(s),c
def fixed(steps,ceil=False,alt=False):
 S=frozenset((0,1));h=lambda x:(x+ceil)//2;c=0
 for a,o,b,z in steps:
  S,k=repair(S,h(a),h(b),o,h(z),alt);c+=k
 return c
def flexible(steps,alt=False):
 # exact sign-choice dynamic tree for this fixed witness only; keep all mapped contents.
 # Initial 1 may map to 0 or 1, both initially available.
 best=10**9;nodes=0
 def rec(i,m,S,c):
  nonlocal best,nodes
  nodes+=1
  if c>=best:return
  if i==len(steps):best=c;return
  a,o,b,z=steps[i]
  for v in sorted({z//2,(z+1)//2}):
   T,k=repair(S,m[a],m[b],o,v,alt);m[z]=v
   rec(i+1,m,T,c+k);del m[z]
 for x in (0,1):rec(0,{0:0,1:x},frozenset((0,1)),0)
 return best,nodes
def even_cut(steps,target):
 S={0,1};c=0;best=10**9
 for j,(a,o,b,z) in enumerate(steps):
  if z==target//2:best=min(best,c+bits(z))
  if o=='+' and a==b:
   ss=set(S);cc=c;good=True
   for x,o2,y,t in steps[j+1:]:
    if t%2 or x%2 or y%2 or x//2 not in ss or y//2 not in ss:
     good=False;break
    u=t//2
    if u not in ss:ss.add(u);cc+=bits(u)
   if good and target//2 in ss:best=min(best,cc)
  S.add(z);c+=bits(z)
 return best if best<10**9 else None
if __name__=='__main__':
 d=old(pathlib.Path(sys.argv[1]));first={};count=0;totals=[0]*4;mx=0
 for n in sorted(d):
  if 2*n not in d or n<1:continue
  C,steps=d[2*n];cap=C-bits(2*n);a=fixed(steps,alt=True);b=fixed(steps,True,alt=True);c,nn=flexible(steps,alt=True);e=even_cut(steps,2*n);mx=max(mx,nn);count+=1
  for j,v in enumerate((a,b,c,e)):
   if v is None or v>cap:totals[j]+=1;first.setdefault(j,(n,cap,a,b,c,e,steps))
 print('pairs',count,'fail counts floor,ceil,flex,cut',totals,'max sign tree',mx)
 for j,(n,cap,a,b,c,e,steps) in sorted(first.items()):
  print('first',j,'n',n,'cap',cap,'floor',a,'ceil',b,'flex',c,'cut',e,'steps',steps)
