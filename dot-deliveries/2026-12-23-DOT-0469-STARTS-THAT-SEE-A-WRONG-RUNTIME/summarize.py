import pathlib,collections,json,itertools,time
D=pathlib.Path(__file__).resolve().parent
def rows(n):
 return [json.loads(x) for pre in ('','TARGET-') for p in [D/(pre+n+'.jsonl')] if p.exists() for x in p.read_text().splitlines()]
f=json.loads((D/'FAULTS.json').read_text()); m=rows('MATRIX'); b=rows('BASELINE'); c=rows('MUT-COMPILE')
eligible={(x['id'],x['observer']) for x in b if x.get('eligible')}
cells={(x['fault'],x['start'],x.get('observer')):x for x in m if 'observer' in x}
faults=[x['id'] for x in f]; cases=sorted(eligible)
mask={x:sum(1<<i for i,n in enumerate(faults) if cells.get((n,*x),{}).get('test_result')=='DIFFERENT') for x in cases}
full=0
for k in mask.values():full|=k
byobs={}
for o in ('ordinary','linked-exact'):
 k=0
 for x,v in mask.items():
  if x[1]==o:k|=v
 byobs[o]=k
# Dominance and duplicate elimination preserves existence of a cardinality-optimal cover.
 unique={}
 for x,v in mask.items():
  if v:unique.setdefault(v,x)
 cand=[(v,x) for v,x in unique.items() if not any(v!=w and v&w==v for w in unique)]
left=full;best=[]
while left:
 v,x=max(cand,key=lambda z:(z[0]&left).bit_count());best.append(x);left&=~v
if not full:best=[]
nodes=0;finished=True;deadline=time.monotonic()+15
def search(left,cur):
 global best,nodes,finished
 nodes+=1
 if time.monotonic()>deadline:finished=False;return
 if not left:
  if len(cur)<len(best):best=cur
  return
 if len(cur)>=len(best)-1:return
 maxgain=max((v&left).bit_count() for v,x in cand)
 if len(cur)+(left.bit_count()+maxgain-1)//maxgain>=len(best):return
 options=min(([a for a in cand if a[0]&(1<<i)] for i in range(len(faults)) if left&(1<<i)), key=len)
 for v,x in sorted(options,key=lambda z:-(z[0]&left).bit_count()):
  if not finished:return
  search(left&~v,cur+[x])
if full:search(full,[])
def names(k):return [x for i,x in enumerate(faults) if k&(1<<i)]
with (D/'COVERAGE.tsv').open('w') as out:
 print('fault',*['/'.join(x) for x in cases],sep='\t',file=out)
 for n in faults:print(n,*[cells.get((n,*x),{}).get('test_result','NOT RUN') for x in cases],sep='\t',file=out)
oldfull=0; newfull=0; targeted=0
for (st,o),v in mask.items():
 if int(st[1:])<30:oldfull|=v
 elif int(st[1:])<35:newfull|=v
 else:targeted|=v
res=dict(targeted_visible=names(targeted),targeted_only=names(targeted&~(oldfull|newfull)),old_visible=names(oldfull),new_visible=names(newfull),new_only=names(newfull&~oldfull),eligible=len(eligible),baseline_rows=len(b),compiled=len(c),completed_faults=[n for n in faults if cases and all((n,*x) in cells for x in cases)],attempted_cells=len(cells),status=collections.Counter(x.get('test_result',x['status']) for x in m),visible=names(full),unseen=names(((1<<len(faults))-1)^full),only_ordinary=names(byobs['ordinary']&~byobs['linked-exact']),only_linked=names(byobs['linked-exact']&~byobs['ordinary']),cover=best,optimal_within_measured=finished,search_nodes=nodes,good_run_seconds=sum(x['good']['seconds'] for x in b if x.get('eligible') and (x['id'],x['observer']) in best))
(D/'COUNTS.json').write_text(json.dumps(res,indent=1)+'\n');print(json.dumps(res))
