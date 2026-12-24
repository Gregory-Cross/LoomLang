from pathlib import Path
import re,collections,sys
d=Path(__file__).parent
def end(s,i):
 n=1;j=i+1
 while n:
  if s[j]=='[':n+=1
  if s[j]==']':n-=1
  j+=1
 return j
for name in sys.argv[1:]:
 p=d/'candidate2'/name;s=p.read_text();out=[]
 blocks=re.split(r'(?m)(?=^theorem )',s)
 for b in blocks:
  if not b.startswith('theorem '):out.append(b);continue
  i=b.index(' := by\n')+len(' := by\n');h,b=b[:i],b[i:]
  counts=collections.Counter()
  for m in re.finditer(r'\b(?:Computes|Passes) shelf \[',b):
   i=m.end()-1;j=end(b,i)
   counts[b[i:j]]+=1
  repl={a:'env'+str(j) for j,(a,c) in enumerate(counts.most_common()) if c>=3 and len(a)>25}
  # substitute exact longest first; names every distinct computed environment once
  for a,n in sorted(repl.items(),key=lambda kv:-len(kv[0])):b=b.replace(a,n)
  defs=''.join(f'  let {n} : List Value := {a}\n' for a,n in repl.items())
  out.append(h+defs+b)
 q=d/'candidate3'/name;q.parent.mkdir(exist_ok=True);q.write_text(''.join(out));print(name,p.stat().st_size,q.stat().st_size)
