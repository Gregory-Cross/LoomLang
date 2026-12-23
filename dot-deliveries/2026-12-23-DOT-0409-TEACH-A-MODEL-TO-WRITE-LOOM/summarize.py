"""Summarize exact test-level and strict task-level categories without converting caps to passes."""
from pathlib import Path
import json,collections,sys
for f in sys.argv[1:]:
 rows=[json.loads(l) for l in Path(f).read_text().splitlines()]
 tasks={}
 for i in range(1,11):
  a=[r['status'] for r in rows if r['task']==i]
  tasks[i]=next((s for s in ('PRE_ENTRY','PHYSICAL_CAP','TOO_DEAR','WRONG','RIGHT') if s in a),'NOT_SUBMITTED')
 print(json.dumps(dict(file=Path(f).name,tests=collections.Counter(r['status'] for r in rows if 'test'in r),tasks=collections.Counter(tasks.values()),by_task=tasks),sort_keys=True))
