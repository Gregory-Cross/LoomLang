"""
Post-freeze solver: lower-bound anchors are pairwise disjoint supports, so a 14-cover must choose exactly one row per anchor and no outside row.
Each minimal-support column must be covered. Enumerate assignments with forced propagation and memo.
No blind fault inputs used; does not alter previously frozen discovery set.
"""
import json,pathlib,sys,time
q=pathlib.Path(sys.argv[1]);out=q/'delivery'
d=json.loads((out/'MUTATION-MATRIX.json').read_text());rows=[int(x['bits'],16)for x in d['order']];bank=d['bank']
lb=json.loads((out/'COVER-LOWER-BOUND.json').read_text());anchors=[bank.index(x) for x in lb['proof_mutants']]
full=0
for b in rows:full|=b
support={i:sum(1<<r for r,b in enumerate(rows) if b>>i&1)for i in range(len(bank)) if full>>i&1}
unique={}
for i,b in support.items():unique.setdefault(b,i)
minimal=[]
for b,i in sorted(unique.items(),key=lambda p:p[0].bit_count()):
 if not any(a&b==a for a,j in minimal):minimal.append((b,i))
cols=[i for b,i in minimal];target=(1<<len(cols))-1
domains=[]
for i in anchors:
 cand={}
 for r,b in enumerate(rows):
  if b>>i&1:
   reduced=sum(1<<k for k,c in enumerate(cols) if b>>c&1)
   cand.setdefault(reduced,r)
 kept=[]
 for b,r in sorted(cand.items(),key=lambda p:-p[0].bit_count()):
  if not any(b&v==b for v,j in kept):kept.append((b,r))
 domains.append(kept)
assert all(not support[a]&support[b]for j,a in enumerate(anchors)for b in anchors[j+1:])
memo=set();nodes=0;timed=False;deadline=time.monotonic()+45
domain_masks=[0 for _ in domains]
for i,ds in enumerate(domains):
 for b,r in ds:domain_masks[i]|=b
def search(todo,left,chosen):
 global nodes,timed
 nodes+=1
 if nodes%1024==0 and time.monotonic()>deadline:timed=True
 if timed:return None
 if not left:return chosen+[domains[i][0][1]for i in range(len(domains))if todo>>i&1]
 if not todo:return None
 state=(todo,left)
 if state in memo:return None
 avail=[i for i in range(len(domains))if todo>>i&1]
 # For each uncovered constraint, if only one anchor domain can cover it, force that group to satisfy all such constraints.
 must={i:0 for i in avail}
 for j in range(len(cols)):
  if left>>j&1:
   choices=[i for i in avail if domain_masks[i]>>j&1]
   if not choices:memo.add(state);return None
   if len(choices)==1:must[choices[0]]|=1<<j
 opts={i:[(b,r)for b,r in domains[i] if b&must[i]==must[i]]for i in avail}
 if any(not o for o in opts.values()):memo.add(state);return None
 i=min(avail,key=lambda i:(len(set(b&left for b,r in opts[i])),-must[i].bit_count()))
 seen=set()
 for b,r in sorted(opts[i],key=lambda p:-(p[0]&left).bit_count()):
  b&=left
  if b in seen:continue
  seen.add(b)
  ans=search(todo^(1<<i),left&~b,chosen+[r])
  if ans is not None:return ans
  if timed:return None
 memo.add(state);return None
res=search((1<<len(domains))-1,target,[])
if res:
 union=0
 for r in res:union|=rows[r]
 assert union==full
status='found 14' if res else 'unknown' if timed else 'proved 14 impossible; 15 optimum'
ans={'status':status,'anchor_count':len(anchors),'minimal_columns':len(cols),'group_sizes':[len(a)for a in domains],'nodes':nodes,'memo':len(memo),'alternative_rows':res}
(out/'COVER-EXACT.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans)
