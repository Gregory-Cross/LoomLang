"""Complete finite cover for zero-observed-kill variants. Baseline unknown remains explicit."""
import json,pathlib,base64,collections,itertools
P=pathlib.Path(__file__).resolve().parent
def load(n):return list(map(json.loads,(P/n).open()))
def put(n,o):(P/n).write_text(json.dumps(o,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def bits(x):
 while x:
  v=x&-x;yield v.bit_length()-1;x-=v
base=load('BASELINE.jsonl');docs=load('FIXTURES.jsonl')+load('TARGETED.jsonl');lookup={(d['group'],d['id']):d for d in docs};rows=json.loads((P/'DISPOSITIONS.json').read_text());prov={r['id']:r for r in rows if r['base_kills']==0}; assert len(prov)==30
camp={r['id']:r for r in load('CAMPAIGN.jsonl')};coverage=collections.defaultdict(set);witness=collections.defaultdict(list)
for m,r in prov.items():
 for i in bits(int(camp[m]['kill'],16)>>860):
  x=base[i+860];d=(x['group'],x['id']);coverage[d].add(m);witness[m].append((d,x['observer']))
for r in load('TARGETED-RESULTS.jsonl'):
 if r['killed']:
  d=(r['group'],r['id']);m=r['mutant'];coverage[d].add(m);witness[m].append((d,r['observer']))
def size(d):return len(base64.b64decode(lookup[d]['raw']))
U=set(witness);remain=set(U);greedy=[]
while remain:
 d,c=max(coverage.items(),key=lambda kv:(len(kv[1]&remain),-size(kv[0]),kv[0]));greedy.append(d);remain-=c
unique={}
for d,c in coverage.items():
 key=frozenset(c)
 if key not in unique or(size(d),d)<(size(unique[key]),unique[key]):unique[key]=d
sets=[(d,set(c))for c,d in unique.items() if not any(c<z for z in unique)]
best=greedy;nodes=0;cap=False
def dfs(rem,chosen):
 global best,nodes,cap
 nodes+=1
 if nodes>100000:cap=True;return
 if not rem:
  if len(chosen)<len(best):best=chosen
  return
 largest=max(len(c&rem)for d,c in sets)
 if len(chosen)+(len(rem)+largest-1)//largest>=len(best):return
 m=min(rem,key=lambda m:sum(m in c for _,c in sets))
 for d,c in sets:
  if m in c and not cap:dfs(rem-c,chosen+[d])
if U:dfs(U,[])
result=dict(scope='provisional zero-observed original kills; 17 baseline TIME cells prevent full-panel survivor claim',provisional=len(prov),witnessed=len(U),unwitnessed=sorted(prov.keys()-U),cover_optimum_proved=not cap,search_nodes=nodes,greedy=len(greedy),selected=[dict(group=d[0],id=d[1],bytes=size(d),covers=sorted(coverage[d]))for d in best],minimum_witnesses={m:dict(group=d[0],id=d[1],observer=o,bytes=size(d))for m,opts in witness.items() for d,o in[min(opts,key=lambda opt:(size(opt[0]),opt))]})
put('COVER.json',result);print(json.dumps(result,indent=2))
