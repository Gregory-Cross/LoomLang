from pathlib import Path
import json,collections,sys
for f in sys.argv[1:]:
 r=[json.loads(l) for l in Path(f).read_text().splitlines()]
 by={}
 for t in range(1,13):
  a=[x['status'] for x in r if x['task']==t]
  by[t]=next((s for s in ('PRE_ENTRY','PHYSICAL_CAP','TOO_DEAR','WRONG','RIGHT') if s in a),'NOT_SUBMITTED')
 print(json.dumps(dict(file=Path(f).name,tasks=collections.Counter(by.values()),by_task=by,tests=collections.Counter(x['status'] for x in r if 'test'in x),attempted_test_rows=sum('test'in x for x in r)),sort_keys=True))
