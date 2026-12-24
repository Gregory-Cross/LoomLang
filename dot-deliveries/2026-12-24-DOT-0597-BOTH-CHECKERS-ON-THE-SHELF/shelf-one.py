import sys,pathlib,json,time,hashlib,resource
q=pathlib.Path(sys.argv[1]);T=pathlib.Path(sys.argv[2]);i=int(sys.argv[3]);mode=sys.argv[4]
sys.path[:0]=[str(q/'delivery/independent'),str(T/'compiler/m2/machine')]
import a1_emit
from source_plan import build,presentation_order
from canonical_writer import write,from_text
from rule_reader import parse,bind_source,body_check
from invariants import local_shape,plans,diagnostics,unscreened
from rule_machine import Machine
H=lambda b:hashlib.sha256(b).hexdigest()
f=T/'panel';r=json.loads((f/'index.json').read_text())[i];raw=(f/f'{i:03}.json').read_bytes();assert H(raw)==r['sha'];d=json.loads(raw);out={k:r[k] for k in ('i','name','edition','primary')};out['start_sha']=r['sha']
t=time.monotonic()
try:c,_=a1_emit.emit(raw,'production')
except Exception as e:out.update(status='NO_TEXT',reason=str(e)[:130]);print(json.dumps(out));sys.exit()
out.update(text_sha=H(c),text_bytes=len(c))
if mode=='static':
 try:
  m=build(d);direct=write(m);out['direct_equal']=direct==c;w=write(presentation_order(c,m));out.update(status='EXACT' if w==c else 'DIFFERENT',writer_sha=H(w),writer_bytes=len(w))
  if w!=c:out['offset']=next((j for j,(a,b) in enumerate(zip(c,w)) if a!=b),min(len(c),len(w)))
 except Exception as e:out.update(status='PLAN_NO',reason=str(e)[:120])
 out['seconds']=round(time.monotonic()-t,6);print(json.dumps(out));sys.exit()
# Old independent parsed-text relation, not generated plan.
try:
 m=parse(c);bind_source(d,m);m['source_parameters']={n:z['parameters'] for n,z in d['program']['definitions'].items()};unscreened(m);local_shape(m,d);plans(m);body_check(m);diagnostics(m)
except Exception as e:out.update(status='RELATION_NO',reason=str(e)[:130]);print(json.dumps(out));sys.exit()
try:
 ma=Machine(m,d,limit=50000);_,end,sample,steps=ma.run()
 # Compare only public ending and billed aggregate; detailed record bytes hashed.
 actual={end[0]:end[1] if end[0]=='result' else {'axis':end[1]} if end[0]=='stop' else end[1]}
 out['ending_match']=actual==r['end'];out['paid_match']=None if r['paid'] is None else ma.spent==r['paid']
 for obs in ('ordinary','linked-exact'):
  b=ma.printer.render(obs,end,sample)
  if len(b)>128*1024*1024:out[obs]={'status':'STREAM_CAP','bytes':len(b),'sha':H(b)}
  else:out[obs]={'status':'COMPLETE','bytes':len(b),'sha':H(b),'lines':b.count(b'\n')}
  del b
 out['status']='COMPLETE' if all(out[o]['status']=='COMPLETE' for o in ('ordinary','linked-exact')) else 'STREAM_CAP'
except Exception as e:out.update(status='MODEL_NO',reason=type(e).__name__+': '+str(e)[:100])
out['seconds']=round(time.monotonic()-t,6);out['rss_kib']=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss;print(json.dumps(out))
