import json,sys
from pathlib import Path
from finder import check
from measure import run
r=json.loads(Path(sys.argv[1]).read_text());v=[r[k] for k in ('n','k','e','a')]
assert check(*v), 'not a valid Proth certificate'
lock=Path(sys.argv[3] if len(sys.argv)>3 else 'own-proth.lock');lock.touch(exist_ok=True)
grant=tuple(map(int,sys.argv[4:6])) if len(sys.argv)==6 else (10**12,10**10)
ans=run(v,'own',True,Path(sys.argv[2]).resolve(),lock.resolve(),grant)
print(json.dumps(ans,ensure_ascii=False,indent=2))
if not ans['match']:sys.exit(1)
