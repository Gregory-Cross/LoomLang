"""Exact scope ledger for completed observer rows vs two frozen populations."""
from pathlib import Path as P
import json,sys,collections
source,panel,logs,dst=map(P,sys.argv[1:])
groups={
 'E3':sorted(x.stem for x in (source/'compiler/m2/editions/E3').rglob('*.json') if 'program' in json.loads(x.read_bytes())),
 'DRAW':sorted(x.stem for x in panel.glob('D*.json')),
}
out={}
for group,ids in groups.items():
 planned={(i,o) for i in ids for o in ('ordinary','linked-exact')}
 p=logs/(group+'.jsonl')
 observed=[]
 if p.exists():
  for line in p.read_text().splitlines():
   try:r=json.loads(line)
   except json.JSONDecodeError:continue
   observed.append((r['id'],r['observer']))
 c=collections.Counter(observed)
 assert all(k in planned and n==1 for k,n in c.items()),(group,'duplicate/outside')
 done=set(observed)
 out[group]=dict(planned_docs=len(ids),planned_rows=len(planned),completed_rows=len(done),completed_docs=sum((i,'ordinary') in done and (i,'linked-exact') in done for i in ids),missing_rows=[list(x) for x in sorted(planned-done)])
(dst/'COMPLETION.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
for k,r in out.items():print(k,r['completed_rows'],'/',r['planned_rows'],r['completed_docs'],'/',r['planned_docs'])
