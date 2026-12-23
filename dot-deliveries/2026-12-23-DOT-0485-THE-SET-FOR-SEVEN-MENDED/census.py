import json,pathlib,collections
q=pathlib.Path(__file__).resolve().parents[1];d=q/'delivery';s=next((q/'inputs/cloud-deliveries').glob('*set-for-seven'))/'set'
def sig(d):
 s=d['context']['schedule']
 if not isinstance(s,dict):return None
 fn,site,visit=s['selection']; f=d['program']['definitions'].get(fn,{});sites=f.get('sites',{});a=sites.get(site,[])
 if not a or a[0]!='prim':return None
 # exact site reference positions, rather than literal payload string.
 def children(v):
  t=v[0]
  if t=='prim':return v[2]
  if t=='tuple':return v[1]
  if t=='let':return v[1:3]
  if t=='case':return [v[-1]]
  if t=='case_of':return [v[1]]+[p[1] for p in v[3]]+([v[4]] if v[4] else [])
  if t=='get':return v[1:3]
  if t=='length':return [v[1]]
  if t=='call':return v[2]
  return []
 p=[v[0] for k,v in sites.items() if site in children(v)]
 if any(r['body']==site for r in f.get('rules',[])):p.append('rule')
 return a[1],s['after'],tuple(sorted(p))
old=collections.Counter(sig(x) for x in map(json.loads,(s/'starts.jsonl').open()))
out=['name\toperation\tstop\tparent-form\told_count\n']
for x in list(map(json.loads,(d/'NEW-STARTS.jsonl').open()))[10:]:
 a,b,c=sig(x);out.append(f"{x['start']}\t{a}\t{b}\t{','.join(c)}\t{old[(a,b,c)]}\n")
(d/'CONTEXT-CENSUS.tsv').write_text(''.join(out))
