"""Current E3 current-base comparisons; no new structure/loop row."""
import pathlib,json,fcntl,sys,hashlib,time
from capture64 import capture,sha
P=pathlib.Path('q0413');sys.path.insert(0,str(P/'short-code'))
from encode import head,line,wire
from decode import decode,readhead
def purchase(f,o):
 b=f.read_bytes();d=json.loads(b);return capture(P/'build/evaluator',[d['batch']+'/'+d['start'],o,'program-stdin',str(len(b))],b,15),b
a=next((P/'inputs/dot-deliveries').glob('*0410*'))
with open('loom-workshop-r5/build.lock','a')as lk:
 fcntl.flock(lk,fcntl.LOCK_EX)
 for f in sorted(a.glob('*wrong-kind.json'))+list(a.glob('sub-constructioncheck.json')):
  for o in ('ordinary','linked-exact'):
   (r,x,y),b=purchase(f,o)
   old=(a/(f.stem+'-'+o+'.jsonl')).read_bytes()
   print(json.dumps(dict(card='0410',name=f.name,observer=o,same_bytes=x==old,input_sha256=sha(b),**r),ensure_ascii=False),flush=True)
 a=next((P/'inputs/dot-deliveries').glob('*0412*'))
 old={r['task']:r for r in map(json.loads,(a/'NATIVE-E3.jsonl').open())}
 for f in sorted((a/'E3-STARTS').glob('*.json')):
  (r,x,y),b=purchase(f,'ordinary');e=old[f.stem];rows=list(map(json.loads,x.splitlines())) if not r['incomplete'] and r['exit']==0 else []
  events=[v for v in rows if v['kind']=='private-event'];pr=[v['projection']for v in rows if v['kind']=='public-projection'];paid=events[-1]['committed_pair']if events else None;count=events[-1]['committed_prefix_after']if events else None
  print(json.dumps(dict(card='0412',name=f.stem,same_bytes=sha(x)==e['stdout_sha256'],same_projection=pr==e['projection'],same_paid=paid==e['paid'],same_E=count==e['E'],paid=paid,E=count,projection=pr,input_sha256=sha(b),**r),ensure_ascii=False),flush=True)
 # short records from exact archived 0411 starts, both observers
 for fam in ('native','native-distinct'):
  src=P/'short-historical'/fam
  for f in sorted(src.glob('*.json')):
   for o in ('ordinary','linked-exact'):
    (r,x,y),b=purchase(f,o);old=(src/(f.stem+'-'+o+'.jsonl')).read_bytes()
    rec=dict(card='0411',name=f.stem,observer=o,same_bytes=x==old,input_sha256=sha(b),**r)
    if r['exit']==0 and not r['incomplete'] and x.endswith(b'\n'):
     h=head(b);hh=readhead(wire(h));size=len(wire(h));n=0;t=time.monotonic()
     for raw in x.splitlines(keepends=True):
      c=line(raw,h);assert decode(c,hh)==raw;size+=len(c);n+=1
     rec.update(short_bytes=size,lines=n,inverse=True,codec_s=time.monotonic()-t)
    print(json.dumps(rec,ensure_ascii=False),flush=True)
