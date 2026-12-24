"""Run the pre-frozen plan, report only metadata/digests/verdicts."""
import sys,json
from pathlib import Path
from plan import specs,base,wire,sha
root=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(root/'second'))
import reader
command=sys.argv[1]
if command=='controls':
 for i in range(10):
  for complex,observer in [(False,'ordinary'),(True,'linked-exact')]:
   s,r,*_=base(i,complex,observer)
   s=wire(s);r=b''.join(map(wire,r))
   print(json.dumps(dict(i=i,complex=complex,observer=observer,start_sha256=sha(s),record_sha256=sha(r),start_class=reader.classify_start(s,observer)[0],verdict=reader.read(s,r,observer)),sort_keys=True))
else:
 lo=int(command);hi=int(sys.argv[2])
 frozen=[json.loads(l) for l in open(root/'blind-reader/PLAN.jsonl')]
 for j,(p,s,r,o) in enumerate(specs()):
  assert p==frozen[j],j
  if not lo<=j<hi:continue
  sc=reader.classify_start(s,o)[0]
  verdict=reader.read(s,r,o)
  empty=reader.read(s,b'',o) if p['category']=='start' else None
  ok=(sc=='DOCUMENT_REFUSED' and verdict[0]=='NO' and empty[0]=='YES') if p['category']=='start' else (sc=='ADMITTED' and verdict[0]=='NO')
  print(json.dumps(dict(**p,start_class=sc,verdict=verdict,empty_verdict=empty,matched=ok),sort_keys=True),flush=True)
