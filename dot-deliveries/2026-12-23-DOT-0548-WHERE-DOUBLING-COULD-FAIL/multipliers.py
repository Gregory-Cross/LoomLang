"""Assemble exact and interval rows only from verified predecessor and new searches."""
import pathlib,json,sys,csv
root=pathlib.Path(sys.argv[1]);out=pathlib.Path(sys.argv[2])
old1=next(root.glob('*0531*'));old2=next(root.glob('*0539*'))
def bits(n):return max(1,n.bit_length())
def B(w):return w*(w+1)//2-1
exact={0:0,1:0};upper={};lower={}
def setexact(n,c):
 assert exact.setdefault(n,c)==c,(n,c,exact[n])
for f in old1.glob('SEARCH-*.txt'):
 for l in f.read_text().splitlines():
  s=l.split()
  if len(s)>=3 and s[0].isdigit() and s[1].isdigit():setexact(int(s[0]),int(s[1]))
for f in [old2/'targets.log',old2/'retry-targets.log',out/'targeted-multipliers.log',out/'retry-multipliers.log']:
 if not f.exists():continue
 for l in f.read_text().splitlines():
  s=l.split()
  if len(s)<5 or s[0]!='0':continue
  n=int(s[1])
  if s[2]=='EXACT':setexact(n,int(s[3]))
  elif s[2]=='UNKNOWN':
   lower[n]=max(lower.get(n,0),int(s[3]));upper[n]=min(upper.get(n,10**9),int(s[4]))
# E10 map complete within width 24, theorem equality beyond.
e10={int(n):int(e) for n,e in json.loads((old2/'reader-full-E10.jsonl').read_text().splitlines()[-1])['targets'].items()}
cap=10
exact_cap=10
for n,e in e10.items():
 if n<=1501:setexact(n,B(bits(n))+e)
# Read only a completed newly generated class with exact target map.
rf=out/'reader-E11.jsonl'
if rf.exists():
 final=json.loads(rf.read_text().splitlines()[-1]);assert 'targets' in final and not final.get('failures')
 mapping={int(k):int(e) for k,e in final['targets'].items()};cap=11;exact_cap=11
 for n,e in mapping.items():
  if n<=1501:setexact(n,B(bits(n))+e)
partial=out/'reader-E12-W24.jsonl'
if partial.exists():
 final=json.loads(partial.read_text().splitlines()[-1]);assert final['complete_through']==24 and 'targets' in final
 # For targets at most 1501, overshoot beyond width24 alone costs >12 extra.
 # This permits exact classifications at these widths, not all-width doubling theorem.
 exact_cap=12
 for n,e in final['targets'].items():
  n=int(n)
  if n<=1501:setexact(n,B(bits(n))+e)
for E in (11,12):
 f=out/f'E{E}.log'
 if f.exists() and f.read_text().strip().endswith('status EXACT_CLASS') and 'CANDIDATE ' not in f.read_text():
  cap=max(cap,E);exact_cap=max(exact_cap,E)
  for line in f.read_text().splitlines():
   if line.startswith('T '):
    _,n,e=line.split();n=int(n);e=int(e)
    if n<=1501:setexact(n,B(bits(n))+e)
# append doubling of an exact ≤10 defect, proved 0539.
for n in range(2,1502):
 if n%2==0 and n//2 in exact and exact[n//2]-B(bits(n//2))<=cap:
  setexact(n,exact[n//2]+bits(n))
def U(n):
 if n<=1:return 0
 return U(n//2)+bits(n//2*2)+(bits(n) if n%2 else 0)
def bounds(n):
 if n in exact:return exact[n],exact[n]
 lo=max(lower.get(n,0),B(bits(n))+exact_cap+1) # absent from complete class on these widths at width cutoff means excess exceeds cap
 hi=min(upper.get(n,10**9),U(n))
 for a,b,k in ((n//2,2,0),):
  if n%2==0 and a in exact:hi=min(hi,exact[a]+bits(n))
  if n%2 and a in exact:hi=min(hi,exact[a]+bits(2*a)+bits(n))
 if n%3==0 and n//3 in exact:hi=min(hi,exact[n//3]+bits(2*(n//3))+bits(n))
 assert hi>=lo,(n,lo,hi)
 return lo,hi
needed=sorted({3*n for n in range(1,501)}|{2*n+1 for n in range(1,501)})
if '--plan' in sys.argv:
 print(*[n for n in needed if n not in exact]);sys.exit(0)
with (out/'MULTIPLIERS.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['n','C_n','C3n_lo','C3n_hi','C2n1_lo','C2n1_hi','delta3_lo','delta3_hi','delta2n1_lo','delta2n1_hi','excess3diff_lo','excess3diff_hi','excess2n1diff_lo','excess2n1diff_hi'])
 for n in range(1,501):
  a=exact[n];b,c=bounds(3*n);d,e=bounds(2*n+1);f3=B(bits(3*n))-B(bits(n));f2=B(bits(2*n+1))-B(bits(n))
  w.writerow([n,a,b,c,d,e,b-a,c-a,d-a,e-a,b-a-f3,c-a-f3,d-a-f2,e-a-f2])
print('exact n baseline',sum(n in exact for n in range(1,501)))
print('exact C3n rows',sum(bounds(3*n)[0]==bounds(3*n)[1] for n in range(1,501)))
print('exact C2n+1 rows',sum(bounds(2*n+1)[0]==bounds(2*n+1)[1] for n in range(1,501)))
for n in range(1,501):
 if bounds(3*n)[0]==bounds(3*n)[1] and bounds(3*n)[0]-exact[n] != bits(2*n)+bits(3*n):
  print('first failure append triple equality',n,exact[n],bounds(3*n)[0]);break
for n in range(1,501):
 if bounds(3*n)[0]-B(bits(3*n)) > exact[n]-B(bits(n))+2:
  print('first verified failure triple excess <=2',n,exact[n],bounds(3*n));break
for n in range(1,501):
 if bounds(2*n+1)[1]-B(bits(2*n+1)) < exact[n]-B(bits(n)):
  print('first verified negative excess odd successor',n,exact[n],bounds(2*n+1));break
