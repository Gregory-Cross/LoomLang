"""Replay a discovered baseline discrepancy; no changed input or tuning."""
from pathlib import Path as P
from types import SimpleNamespace
import sys,json,itertools,driver
from run_study import image,ref_run,native_run
source,panel,ref,work,inc,lock=[P(x).resolve() for x in sys.argv[1:]]
work.mkdir(exist_ok=True); bundle,emit=driver.source_modules(source)
a=SimpleNamespace(source=source,panel=panel,reference=ref,work=work,includes=inc,lock=lock,bundle=bundle,emit=emit,buildlog=work/'DC-BUILD.jsonl')
doc=source/'compiler/m2/editions/E3/derived/DC-ordinary.json'
# Reuse already compiled benchmark study cache, exact image-generation key, no new compile if present.
for o in ('ordinary','linked-exact'):
 d=work/o;d.mkdir(exist_ok=True)
 rf,r=ref_run(doc,o,a,d)
 row={'id':doc.stem,'observer':o,'document':driver.sha(doc),'reference':r,'native':{}}
 for arm in ('baseline','combined'):
  img=image(doc,arm,a)
  out,m=native_run(doc,o,arm,img,rf,a,d)
  row['native'][arm]=m
  with open(rf,'rb') as x,open(out,'rb') as y:
   for i,(u,v) in enumerate(itertools.zip_longest(x,y),1):
    if u!=v:
     def rec(b):
      if b is None:return None
      j=json.loads(b)
      keys=['kind','event','definition','occurrence','committed_prefix_before','committed_prefix_after','attempted_debit','terminal','projection','source','event_debit']
      return dict(bytes=len(b),sha256=__import__('hashlib').sha256(b).hexdigest(),selected={k:j[k] for k in keys if k in j})
     row[arm+'_first_difference']=dict(line=i,reference=rec(u),native=rec(v),reference_raw_preview=u[:256].decode(errors='replace') if u else None,native_raw_preview=v[:256].decode(errors='replace') if v else None)
     # Exact difference lines if modest enough to keep public packet small.
     for tag,b in [('reference',u),(arm,v)]:
      if b is not None and len(b)<100000:(d/f'{tag}-first-difference.jsonl').write_bytes(b)
     break
 print(json.dumps(row,separators=(',',':')),flush=True)
