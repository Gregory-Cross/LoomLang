"""Verify an explicit finite certificate, not the search program."""
import json,itertools,csv
C=json.load(open('TRIMMED.json'));orig=json.load(open('CLOSURE.json'));maps=json.load(open('MAPS.json'))
def cycle_type(w):
 assert list(sorted(w))==list(range(len(w)))
 remaining=set(range(len(w)));cycles=[]
 while remaining:
  start=min(remaining);j=start;k=0
  while j in remaining:
   remaining.remove(j);j=w[j];k+=1
  assert j==start
  cycles.append(k)
 return tuple(sorted(cycles))
def inversion(w):
 # Different direction of count from producer.
 return sum(sum(w[j]>y for j in range(i)) for i,y in enumerate(w))
def descent(w): return [i+1 for i in range(len(w)-1) if w[i]>w[i+1]]
def expected_type(name):return {'22':(2,2),'33':(3,3),'G':(4,)}.get(name,(int(name) if name!='G' else 4,))
valid_maps={};mapids={}
for op,rows in maps.items():
 valid_maps[op]=[]
 for mid,(constant,payload) in enumerate(rows):
  L,a,A,C0,delta=constant;w,cut,side=payload
  assert len(w)==L and cut==a and cycle_type(w)==expected_type(op)
  assert 0<=a<=L
  if op in ('4','5','6','7','G'):assert 0<a<L
  ds=descent(w)
  old_cut=int(a in ds)
  dleft=int(a>0 and w[a-1]>=a);dright=int(a<L and w[a]<a)
  post=sum(i>a for i in ds)
  inv_cross= sum(w[i]>=a for i in range(a)) + sum(w[i]<a for i in range(a,L))
  A1=inv_cross-post-dright
  C1=inversion(w)-sum(i for i in ds if i!=a)-a*(dleft+dright)
  delta1=len(ds)-old_cut+dleft+dright
  if op=='G':
   assert side in ('left','right') and L==4
   label=a-1 if side=='left' else a
   i=w.index(label);assert i!=a-1 and i!=a
   C1+=((1 if i<a else -1) if side=='left' else (-1 if i<a else 1))
  else:assert side is None
  assert (A,C0,delta)==(A1,C1,delta1),(op,mid)
  valid_maps[op].append((L,a,A,C0,delta))
  mapids[op,mid]=payload
B=C['box'];states=[(p,{tuple(s) for s in S}) for p,S in C['states']]
assert len(states)==len(orig['states'])
assert C['edges']==orig['edges'] and C['roots']==orig['roots']
assert all(S and any(h==z==0 for x,h,z in S) and all(all(-b<=v<=b for v,b in zip(s,B)) for s in S) for p,S in states)
assert all(S<=set(map(tuple,orig['states'][i][1])) for i,(p,S) in enumerate(states))
def moves(p):return {'2':{'22':'2','3':'3','33':'3','4':'L','5':'L','6':'L','7':'L'},'3':{'33':'3','4':'L','5':'L','6':'L','7':'L'},'L':{'4':'L','5':'L','6':'L','7':'L','G':'L'}}[p]
expected={(i,o):q for i,(p,S) in enumerate(states) for o,q in moves(p).items()}
actual={}
for i,o,j in C['edges']:
 assert (i,o) not in actual;actual[i,o]=states[j][0]
assert actual==expected
root_types={'2':(2,),'22':(2,2),'3':(3,),'33':(3,3),'4':(4,),'5':(5,),'6':(6,),'7':(7,)}
root_w=[]
for name,i in C['roots'].items():
 t=root_types[name];n=sum(t)
 pool=[w for w in itertools.permutations(range(n)) if cycle_type(w)==t]
 for s in sorted(states[i][1]):
  x,h,z=s
  w=next((w for w in pool if n-2*len(descent(w))==x and 2*(inversion(w)-sum(descent(w)))==h*n+z),None)
  assert w is not None,(name,s);root_w.append((name,i,s,w))
def T(s,m):
 x,h,z=s;L,a,A,C0,d=m;H=h+2*A-a
 # Compute z from symbolic substituting at N=0; the N coefficient is H.
 return x+L-2*d,H,z+a*x+2*C0-H*L
oblig=[];used=set()
for i,op,j in C['edges']:
 src=states[i][1]
 wit={}
 for s in sorted(src):
  for mid,m in enumerate(valid_maps[op]):
   t=T(s,m)
   if t in states[j][1] and t not in wit:wit[t]=(s,mid)
 assert set(wit)==states[j][1],(i,op,j)
 for t,(s,mid) in sorted(wit.items()):
  oblig.append((i,op,j,s,t,mid));used.add((op,mid))
for name,op,mid in [('example','G',0)]:pass
# Word verification with independent exhaustive partition generation via multiplicity vector.
rows={}
with open('WITNESSES.tsv') as f:
 for line in csv.DictReader(f,delimiter='\t'):
  n=int(line['n']);p=tuple(map(int,line['partition'].split(',')));w=tuple(map(int,line['permutation'].split(',')))
  assert len(w)==n and cycle_type(w)==p and (n,p) not in rows
  iv=inversion(w);mj=sum(descent(w));assert iv==mj==int(line['inv'])==int(line['maj'])
  rows[n,p]=w
def parts(n,k):
 if n==0:yield ()
 elif k>0:
  for count in range(n//k+1):
   for t in parts(n-count*k,k-1):yield t+(k,)*count
expected_words={(n,p) for n in range(1,13) for p in parts(n,n)}
assert set(rows)==expected_words
json.dump(root_w,open('ROOT-WITNESSES.json','w'),separators=(',',':'))
json.dump(oblig,open('EDGE-WITNESSES.json','w'),separators=(',',':'))
json.dump([(op,i,mapids[op,i],valid_maps[op][i]) for op,i in sorted(used)],open('USED-MAPS.json','w'),separators=(',',':'))
legend={s:i for i,s in enumerate(sorted(set.union(set(),*(S for p,S in states))))}
with open('FINITE-TABLE.md','w') as f:
 f.write('# Trimmed finite inductive certificate\n\nState IDs: '+ '; '.join(str(i)+'='+str(s) for s,i in legend.items())+'\n\n')
 f.write('Roots: '+', '.join(k+'→'+str(v) for k,v in C['roots'].items())+'. Each row is a phase, its triple IDs, and its required transitions. A target row must be contained in the one-step image. All states listed in a row are simultaneously available as alternatives, not a single word.\n\n')
 f.write('|Row|Phase|State IDs|Required transitions op→row|\n|---:|---|---|---|\n')
 for i,(p,S) in enumerate(states):
  f.write('|'+str(i)+'|'+p+'|'+','.join(str(legend[s]) for s in sorted(S))+'|'+', '.join(o+'→'+str(j) for ii,o,j in C['edges'] if ii==i)+'|\n')
print('PASS maps',sum(map(len,valid_maps.values())),'rows',len(states),'transitions',len(C['edges']),'state memberships',sum(len(S) for p,S in states),'distinct triples',len(legend),'root witnesses',len(root_w),'edge obligations',len(oblig),'used maps',len(used),'permutations',len(rows))
