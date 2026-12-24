from pathlib import Path
import json,sys
from measure import run
ev=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve()
for id,p,e in [('exact',(2376,167),True),('minusW',(2375,167),False),('minusC',(2376,166),False)]:
 r=run([17,1,4,3],id,e,ev,lock,p)
 print(json.dumps(r,ensure_ascii=False),flush=True)
