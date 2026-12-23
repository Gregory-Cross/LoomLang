"""Serial exact metered captures, one child at a time, release lock in short batches."""
import pathlib,sys,json,time,hashlib,subprocess,resource,tempfile,fcntl,collections
from panel_r1 import lib_cases,checker_cases,load_lib,load_checkers
from model import start,wrap
from rewrites_r1 import rewrite
Q=pathlib.Path(sys.argv[1]);oldexe=sys.argv[2];newexe=sys.argv[3];LOCK=sys.argv[4];domain=sys.argv[5]
CAP=64*1024*1024
def sha(b):return hashlib.sha256(b).hexdigest()
def limit():
 resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def capture(exe,doc,inp,key,ed,pred,keep=False):
 data=(json.dumps(start(doc,inp,key,ed,pred['cost'][0],pred['cost'][1]),ensure_ascii=False,separators=(',',':'))+'\n').encode()
 t=time.monotonic();rc=None;fault=None
 with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
  try:rc=subprocess.run([exe,'DOT0373/'+key,'ordinary','program-stdin',str(len(data))],input=data,stdout=out,stderr=err,timeout=12,preexec_fn=limit).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as e:fault='launch-'+str(e.errno)
  out.seek(0);h=hashlib.sha256();n=0;paid=[0,0];E=0;projection=None;parse=None
  for line in out:
   h.update(line);n+=len(line)
   if parse is not None:continue
   try:
    r=json.loads(line)
    if r['kind']=='private-event':
     paid=[a+b for a,b in zip(paid,r['event_debit'])];E=r['committed_prefix_after']
     assert paid==r['committed_pair']
    elif r['kind']=='public-projection':projection=r['projection']
   except Exception as e:parse=type(e).__name__
  err.seek(0);eb=err.read()
  if n>CAP or len(eb)>CAP:fault='stream-cap'
  elif rc is not None and rc<0:fault='signal-'+str(-rc)
  elif rc==4:fault='storage-limit'
  result=str(projection.get('result')) if projection and 'result'in projection else None
  ok=(not fault and rc==0 and not eb and not parse and result==pred['value'] and [*paid,E]==pred['cost'])
  if keep:
   p=Q/'native-samples';p.mkdir(exist_ok=True)
   stem=p/(key+'-e'+str(ed));stem.with_suffix('.input').write_bytes(data)
   if n<=CAP:out.seek(0);stem.with_suffix('.out').write_bytes(out.read())
   stem.with_suffix('.err').write_bytes(eb)
  return dict(key=key,edition=ed,expected=pred['value'],expected_cost=pred['cost'],result=result,paid=[*paid,E] if not fault else None,exit=rc,fault=fault,parse=parse,match=ok,stdout_bytes=n,stdout_sha256=h.hexdigest(),stderr_sha256=sha(eb),diagnostic=eb[:600].decode(errors='replace'),input_sha256=sha(data),seconds=round(time.monotonic()-t,6))
def main():
 preds={ (r['kind'],r['id']):r for r in map(json.loads,(Q/(domain+'.jsonl')).open())}
 if domain=='library':
  a,b,_=load_lib();cache={};cases=[]
  for key,op,inp,expected,prior in lib_cases():
   if op not in cache:cache[op]=wrap(a,op),wrap(b,op)
   cases.append((op,key,inp))
 else:
  a=load_checkers();cache={k:(v,rewrite(v,k)[0]) for k,v in a.items()};cases=[(k,id,v)for k,id,v,_,_ in checker_cases()]
 # Library: first 3 per op plus first case with increased work, by original frozen order.
 # Checkers: all draft starts, old samples first two per checker + largest affordable <=2000 events.
 select=[];seen=collections.Counter();more=set()
 for k,id,inp in cases:
  p=preds[k,id];n=seen[k];seen[k]+=1
  extra=p['new']['cost'][0]>p['old']['cost'][0] and k not in more
  if extra:more.add(k)
  if domain=='library' and not (n<3 or extra):continue
  if n<2 or domain=='library':select.append((k,id,inp,3))
  select.append((k,id,inp,4))
 # interleave: first two of every family then additional in frozen source order.
 select.sort(key=lambda t:(0 if (t[0],t[1]) in {(k,id) for k,id,inp in cases[:2]} else 1, 0 if t[3]==3 else 1))
 done=set()
 dest=Q/('native-r1-'+domain+'.jsonl')
 if dest.exists():done={(r['kind'],r['id'],r['edition']) for r in map(json.loads,dest.open())}
 prior=Q/('native-'+domain+'.jsonl')
 if prior.exists():done|={(r['kind'],r['id'],r['edition']) for r in map(json.loads,prior.open()) if r['match']}
 begin=time.monotonic()
 with open(LOCK,'ab') as l,dest.open('a',buffering=1) as log:
  held=False;slot=0
  try:
   for k,id,inp,ed in select:
    if (k,id,ed) in done:continue
    if time.monotonic()-begin>300:break
    p=preds[k,id]['old'if ed==3 else 'new'];doc=cache[k][ed-3]
    if not held or time.monotonic()-slot>4:
     if held:fcntl.flock(l,fcntl.LOCK_UN);held=False;time.sleep(.02)
     fcntl.flock(l,fcntl.LOCK_EX);held=True;slot=time.monotonic()
    r=capture(oldexe if ed==3 else newexe,doc,inp,k+'-'+id,ed,p,keep=(domain=='checkers' and id in ('positive-2','negative-2','P00','p2') and ed==4))
    r.update(kind=k,id=id);log.write(json.dumps(r,ensure_ascii=False)+'\n')
  finally:
   if held:fcntl.flock(l,fcntl.LOCK_UN)
 (Q/('native-'+domain+'-scheduled.json')).write_text(json.dumps([dict(kind=k,id=id,edition=ed)for k,id,inp,ed in select],indent=2)+'\n')
if __name__=='__main__':main()
