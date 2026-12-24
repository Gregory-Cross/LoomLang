"""Replay witness costs, crosscheck exact overlaps and summarize pair deltas."""
import pathlib,re,json,sys
from collections import defaultdict
p=pathlib.Path(sys.argv[1]);d=defaultdict(dict)
def bits(n):return max(1,n.bit_length())
def cost(m,a,b,z):return bits(max(a,b)) if m==3 else bits(z)+(0 if m==4 else m)
for f in sorted(list(p.glob('variant-*.log'))+[p/'targets.log',p/'no-sub-crosscheck.log']+list(p.glob('retry-targets.log'))):
 for l in f.read_text().splitlines():
  s=l.split()
  if len(s)<5 or s[2]!='EXACT':continue
  m,n,C=map(int,(s[0],s[1],s[3]));S={0,1};cc=0
  for token in s[5:]:
   a,op,b,c=re.fullmatch(r'(\d+)([+-])(\d+):(\d+)',token).groups();a,b,c=map(int,(a,b,c))
   assert a in S and b in S and (m!=4 or op=='+')
   z=a+b if op=='+' else max(a-b,0)
   assert z not in S and c==cost(m,a,b,z);S.add(z);cc+=c
  assert n in S and C==cc
  assert d[m].setdefault(n,C)==C
for m,T in sorted(d.items()):
 pair=[(n,T[n],T[2*n],cost(m,n,n,2*n)) for n in sorted(T) if n>=1 and 2*n in T]
 bad=[x for x in pair if x[2]!=x[1]+x[3]]
 print('variant',m,'exact targets',len(T),'pairs',len(pair),'failures',bad)
for f in sorted(p.glob('offset-*.log')):
 k=int(f.stem.split('-')[1]);T={}
 for l in f.read_text().splitlines():
  q=l.split()
  if len(q)<5 or q[2]!='EXACT':continue
  n,C=int(q[1]),int(q[3]);S={1};cc=0
  for z in map(int,q[5:]):
   assert z not in S and any(z-x in S for x in S);S.add(z);cc+=bits(z)+k
  assert n in S and C==cc;T[n]=C
 assert sorted(T)==list(range(1,len(T)+1))
 bad=[(n,T[n],T[2*n],bits(2*n)+k) for n in sorted(T) if 2*n in T and T[2*n]!=T[n]+bits(2*n)+k]
 print('no-sub-offset',k,'targets',len(T),'pairs',len(T)//2,'first failure',bad[:1])
 if k==0: assert all(T[n]==v for n,v in d[4].items() if n in T)
# Compare bound historical table (only exact witness lines) with current mode0.
old={}
for f in pathlib.Path(sys.argv[2]).glob('SEARCH-*.txt'):
 for l in f.read_text().splitlines():
  z=l.split()
  if len(z)>=3 and z[0].isdigit() and z[1].isdigit():old[int(z[0])]=int(z[1])
overlap=set(old)&set(d[0]);assert all(old[n]==d[0][n] for n in overlap)
all0=dict(old,**{})|d[0];pairs=[(n,all0[n],all0[2*n]) for n in sorted(all0) if n>0 and 2*n in all0]
bad=[(n,u,v) for n,u,v in pairs if v!=u+bits(2*n)]
print('old overlap',len(overlap),'union exact',len(all0),'doubling pairs',len(pairs),'failures',bad)
for n in (191,743,1479,2951,5895,375494703):
 print('target pair',n,all0.get(n,'UNKNOWN'),all0.get(2*n,'UNKNOWN'))
