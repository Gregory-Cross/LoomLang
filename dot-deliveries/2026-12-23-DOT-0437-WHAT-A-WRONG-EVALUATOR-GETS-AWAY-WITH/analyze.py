"""Finite witness minima and set cover; independent holdout not consulted."""
import pathlib,json,collections,base64,hashlib,itertools,gzip
P=pathlib.Path(__file__).resolve().parent
def load(n):return list(map(json.loads,(P/n).open()))
def write(n,x):(P/n).write_text(json.dumps(x,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
def sha(b):return hashlib.sha256(b).hexdigest()
def bits(x):
 while x:
  t=x&-x;yield t.bit_length()-1;x-=t
base=load('BASELINE.jsonl');docs=load('FIXTURES.jsonl');bmap={(r['group'],r['id']):r for r in docs};camp=load('CAMPAIGN.jsonl');bank=json.loads((P/'BANK.json').read_text())
orig=(1<<860)-1; full=(1<<len(base))-1;seen={r['id']for r in camp}
# Record-only omissions: proof from emitted keys, no runtime rerun. Complete these analytically even if AST budget ended.
for x in bank:
 if x['id'] in seen or x['family']!='record-omit':continue
 k=u=0
 for i,q in enumerate(base):
  if type(q['result'][0])!=int:u|=1<<i
  elif x['key']in q['keys']:k|=1<<i
 camp.append(dict(id=x['id'],kill=hex(k),unknown=hex(u),evaluated=0,line_skip=len(base),analytic_after_cap=True))
by={r['id']:r for r in camp};meta={r['id']:r for r in bank}
counts=collections.Counter();rows=[];coverage=collections.defaultdict(set);mins=[]
for x in bank:
 r=by.get(x['id'])
 if r is None:
  status='NOT-RUN';r=dict(kill='0x0',unknown='0x0',evaluated=0,line_skip=0)
 else:
  k=int(r['kill'],16);u=int(r['unknown'],16)
  status='original-kill' if k&orig else 'original-unknown' if u&orig else 'survivor-witnessed' if k&~orig else 'survivor-unknown-candidates' if u&~orig else 'survivor-no-witness'
  # if original unknown, still provide witnessed candidate but unresolved survivor
 counts[x['family'],status]+=1
 k=int(r['kill'],16);u=int(r['unknown'],16)
 def key(i):
  z=base[i];d=bmap[z['group'],z['id']]
  return (len(base64.b64decode(d['raw'])),z['id'],z['observer'])
 hits=list(bits(k));minrow=min(hits,key=key) if hits else None
 z=dict(**x,status=status,base_kills=(k&orig).bit_count(),candidate_kills=(k&~orig).bit_count(),base_unknown=(u&orig).bit_count(),candidate_unknown=(u&~orig).bit_count(),executions=r['evaluated'],unreached_line_skips=r['line_skip'])
 if minrow is not None:z['minimal_witness']=dict(group=base[minrow]['group'],id=base[minrow]['id'],observer=base[minrow]['observer'],bytes=key(minrow)[0])
 rows.append(z)
 if status=='survivor-witnessed':
  mins.append(z)
  for i in bits(k&~orig):
   b=base[i];coverage[b['group'],b['id']].add(x['id'])
# Exact finite set cover if small. Group by identical cover sets, discard dominated sets safely.
U=set(x['id']for x in mins);remaining=set(U);greedy=[]
def size(d):return len(base64.b64decode(bmap[d]['raw']))
while remaining:
 d,c=max(coverage.items(),key=lambda kv:(len(kv[1]&remaining),-size(kv[0]),kv[0]));got=c&remaining
 assert got;greedy.append(d);remaining-=got
unique={}
for d,c in coverage.items():
 t=frozenset(c);prev=unique.get(t)
 if prev is None or(size(d),d)<(size(prev),prev):unique[t]=d
sets=[(d,set(c))for c,d in unique.items() if not any(c<cc for cc in unique)]
# greedy packing of mutually non-co-coverable obligations lower bound
lb=(len(U)+max(map(len,coverage.values()),default=1)-1)//max(map(len,coverage.values()),default=1)
uncovered=set(U);packing=[]
while uncovered:
 m=min(uncovered,key=lambda m:sum(m in c for d,c in sets));packing.append(m)
 hits=set().union(*(c for d,c in sets if m in c));uncovered-=hits
lb=max(lb,len(packing));best=greedy[:];nodes=0;cut=False
def search(rem,path):
 global nodes,best,cut
 nodes+=1
 if nodes>100000:cut=True;return
 if not rem:
  if len(path)<len(best):best=path[:]
  return
 unionmax=max((len(c&rem) for d,c in sets),default=0)
 if not unionmax or len(path)+(len(rem)+unionmax-1)//unionmax>=len(best):return
 m=min(rem,key=lambda m:sum(m in c for _,c in sets))
 for d,c in sorted(((d,c)for d,c in sets if m in c),key=lambda x:-len(x[1]&rem)):
  if cut:return
  search(rem-c,path+[d])
if lb<len(best):search(U,[])
proved=not cut or lb==len(best)
cover=dict(witnessed_survivors=len(U),candidate_documents=len(coverage),nondominated=len(sets),greedy=len(greedy),lower_bound=lb,packing=packing,search_nodes=nodes,search_cap=cut,optimum_proved=proved,selected=[dict(group=d[0],id=d[1],bytes=size(d),covers=sorted(coverage[d]))for d in best],coverage={d[1]:sorted(c) for d,c in sorted(coverage.items())})
write('COVER.json',cover);write('DISPOSITIONS.json',rows)
write('MINIMUM-WITNESSES.json',mins)
summary=dict(bank=len(bank),completed=sum(x['status']!='NOT-RUN'for x in rows),statuses=dict(collections.Counter(x['status']for x in rows)),families=[dict(family=f,status=s,count=n)for(f,s),n in sorted(counts.items())],base_observer_counts=dict(collections.Counter(str(x['result'][0])for x in base[:860])),reference_counts=dict(collections.Counter('same-status-output' if x['result'][0]==x['reference']['exit'] and (x['result'][0]!=0 or x['result'][1]==x['reference'].get('sha256')) else 'different-or-limit' for x in base[:860])),tested_cells=sum(r['evaluated']for r in camp),cover_size=len(best),cover_optimum_proved=proved)
write('SUMMARY.json',summary);print(json.dumps(summary,indent=2))
