import json,pathlib,sys,time,collections,random
q=pathlib.Path(sys.argv[1]);out=q/'delivery'
d=json.loads((out/'MUTATION-MATRIX.json').read_text());mat=[int(r['bits'],16)for r in d['order']]
full=0
for m in mat:full|=m
ids=[i for i in range(len(d['bank'])) if full>>i&1]
supports={i:sum(1<<j for j,m in enumerate(mat) if m>>i&1) for i in ids}
# Distinct minimal-support columns: if A subset B, hitting A hits B.
uniq={}
for i,a in supports.items():uniq.setdefault(a,i)
minimal=[]
for a,i in sorted(uniq.items(),key=lambda z:z[0].bit_count()):
 if not any(a&b==b for b,j in minimal):minimal.append((a,i))
N=len(minimal);adj=[sum(1<<j for j,(b,k) in enumerate(minimal) if a&b==0)for a,i in minimal]
# A clique of pairwise-disjoint support sets proves lower bound, regardless of optimality of packing.
best=[];visited=0;stop=time.monotonic()+12;expired=False
def clique(cand,stack):
 global best,visited,expired
 visited+=1
 if visited%1024==0 and time.monotonic()>stop:expired=True
 if expired:return
 if len(stack)>len(best):best=stack[:]
 while cand:
  if len(stack)+cand.bit_count()<=len(best):return
  # high degree first
  j=max((i for i in range(N) if cand>>i&1),key=lambda k:(adj[k]&cand).bit_count())
  cand^=1<<j
  clique(cand&adj[j],stack+[j])
  if expired:return
clique((1<<N)-1,[])
chosen=[minimal[j][1]for j in best]
assert all(not supports[a]&supports[b] for i,a in enumerate(chosen)for b in chosen[i+1:])
ans=dict(lower_bound=len(best),proof_mutants=[d['bank'][i]for i in chosen],minimal_support_columns=N,packing_search_complete=not expired,search_nodes=visited)
(out/'COVER-LOWER-BOUND.json').write_text(json.dumps(ans,indent=2)+'\n');print(ans)
