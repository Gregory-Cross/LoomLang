"""Bounded ordinary E3 compiler/reference replay and pure record-output mutation campaign."""
import argparse,collections,contextlib,fcntl,hashlib,json,os,pathlib,re,resource,subprocess,sys,tempfile,time
from pathlib import Path
MEM=1024**3;CAP=8000000;UNITS=('child.c','m1_admission.c','m1_nat.c','m1_runtime.c','m1_records.c','live.c','program.c');OBS=('ordinary','linked-exact')
FLAGS=('-std=gnu11','-O0','-Wall','-Wextra','-DA1_DEVELOPMENT=0')
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def dump(p,x):p.write_text(json.dumps(x,ensure_ascii=False,indent=2)+'\n')
def jline(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'))+'\n'
def rows(p):return [json.loads(l) for l in p.read_bytes().splitlines()] if p.exists() else []
@contextlib.contextmanager
def locked(path):
 with path.open('a') as l:
  fcntl.flock(l,fcntl.LOCK_EX);yield;fcntl.flock(l,fcntl.LOCK_UN)
def call(a,argv,timeout=30):
 with locked(a.lock):
  start=time.monotonic()
  with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
   try:p=subprocess.run(argv,stdout=out,stderr=err,timeout=timeout,check=False);code=p.returncode;error=None
   except subprocess.TimeoutExpired:code=None;error='timeout'
   out.seek(0);err.seek(0);o=out.read(CAP+1);e=err.read(CAP+1)
 return dict(status=code,error=error or ('stream-cap' if len(o)>CAP or len(e)>CAP else None),seconds=round(time.monotonic()-start,5),stdout_sha256=sha(o),stderr_sha256=sha(e),stderr=e.decode(errors='replace')[:1000])

def panel(a):
 e3=a.public/'compiler/m2/editions/E3';check=load(e3/'checks.json');p=[]
 for name,x in check['examples'].items():
  raw=(e3/x['file']).read_bytes();assert sha(raw)==x['sha256'];p.append(('E3',name,raw,x))
 for name,x in check['derived_predictions'].items():p.append(('E3',name,(e3/'derived'/(name+'.json')).read_bytes(),x))
 C=load(a.prior/'CHOSEN.json');assert len(C['selected_documents'])==52
 for x in C['selected_documents']:
  raw=(a.prior/'chosen-starts'/(x['id']+'.json')).read_bytes();assert sha(raw)==x['sha256'];p.append(('0304',x['id'],raw,x['observations']))
 assert len(p)==252
 out=[];d=a.work/'docs';d.mkdir(exist_ok=True)
 for bank,name,raw,pred in p:
  id=bank+'-'+name;f=d/(id+'.json');f.write_bytes(raw);out.append(dict(id=id,bank=bank,name=name,sha256=sha(raw),bytes=len(raw),prediction=pred))
 dump(a.work/'panel.json',out);return out

def prepare(a):
 import a1_bundle,a1_emit
 P=panel(a);td=a.work/'bundles';td.mkdir(exist_ok=True);offers=a.work/'offers';offers.mkdir(exist_ok=True);prepared=[]
 for r in P:
  raw=(a.work/'docs'/(r['id']+'.json')).read_bytes()
  try:
   units,meta=a1_bundle.bundle(raw,'production',None,0)
   digest=sha(b''.join(k.encode()+b'\0'+bytes.fromhex(sha(v)) for k,v in sorted(units.items())))
   folder=td/digest;folder.mkdir(exist_ok=True)
   for k,v in units.items():
    if (folder/k).exists():assert (folder/k).read_bytes()==v
    else:(folder/k).write_bytes(v)
   offered={}
   for ob in OBS:
    _,offer,info=a1_emit.prepare(raw,ob);p=offers/(r['id']+'-'+ob+'.json');p.write_bytes(offer);offered[ob]=sha(offer)
   prepared.append(dict(id=r['id'],bundle=digest,unit_sha={k:sha(v) for k,v in sorted(units.items())},offer_sha=offered,problem=None))
  except Exception as exc:prepared.append(dict(id=r['id'],bundle=None,problem=type(exc).__name__+': '+str(exc)[:300]))
 dump(a.work/'prepared.json',prepared);print('prepared',len(prepared),'supported',sum(x['bundle'] is not None for x in prepared),'unique bundles',len({x['bundle'] for x in prepared if x['bundle'] is not None}),flush=True)

class Builder:
 def __init__(self,a):
  self.a=a;self.objects=a.work/'objects';self.images=a.work/'images';self.variants=a.work/'variant-sources';self.logs=a.work/'build-logs'
  for p in (self.objects,self.images,self.variants,self.logs):p.mkdir(exist_ok=True)
  self.faults=[f for f in load(a.delivery/'FAULTS.json') if f['id']!='N03'];self.keys=[x for x in self.faults if x['kind']=='pure-record-key'];self.by={x['id']:x for x in self.faults}
 def units(self,bundle):return {p.name:p.read_bytes() for p in (self.a.work/'bundles'/bundle).iterdir() if p.is_file()}
 def writer(self,units,variant):
  if variant=='base':return units
  result=dict(units);faults=self.keys if variant=='markers' else [self.by[variant]]
  by=collections.defaultdict(list)
  for f in faults:by[f['file']].append(f)
  for p,rs in by.items():
   raw=(self.a.public/p).read_bytes();assert sha(raw)==rs[0]['base_sha256'];text=raw.decode()
   for f in sorted(rs,key=lambda x:x['offset'],reverse=True):
    k=f['offset'];assert text[k:k+len(f['old'])]==f['old'];text=text[:k]+f['new']+text[k+len(f['old']):]
   if variant!='markers':assert sha(text.encode())==rs[0]['mutated_sha256']
   name='m1_records.c' if p.endswith('/a1_records.c') else Path(p).name
   assert result[name].endswith(raw);result[name]=result[name][:-len(raw)]+text.encode()
  return result
 def object(self,folder,units,name):
  # Conservative include identity: all headers plus one translation unit. The per-variant path is irrelevant to these sources.
  key=sha(repr(FLAGS).encode()+b''.join(n.encode()+bytes.fromhex(sha(v)) for n,v in sorted(units.items()) if n.endswith('.h'))+units[name]);path=self.objects/(key+'.o');log=self.logs/(key+'.json')
  if not log.exists():
   status=call(self.a,['gcc',*FLAGS,'-I'+str(self.a.standins),'-I'+str(folder),'-c',str(folder/name),'-o',str(path)])
   if status['status']==0 and path.exists():status.update(object_sha256=sha(path.read_bytes()),unit=name)
   # Never publish local paths: log diagnostics only in scratch, aggregate reason later.
   dump(log,status)
  status=load(log);return path,status
 def build(self,bundle,variant):
  base=self.units(bundle);changed=self.writer(base,variant);bdir=self.a.work/'bundles'/bundle
  if variant=='base':folder=bdir
  else:
   folder=self.variants/(bundle+'-'+variant);folder.mkdir(exist_ok=True)
   # Only changed writer compilation reads mutated printer headers; all other units are exactly baseline objects.
   for k,v in changed.items():
    if k.endswith('.h') or k=='m1_records.c':(folder/k).write_bytes(v)
  objects=[];statuses=[]
  for n in UNITS:
   x,st=self.object(folder,changed,n) if n=='m1_records.c' else self.object(bdir,base,n);statuses.append(st)
   if st['status']!=0 or st['error'] is not None:return None,dict(status='compile-error',unit=n,detail=st)
   objects.append(x)
  key=sha(b''.join(x.name.encode() for x in objects));image=self.images/(key+'.exe');log=self.logs/(key+'-link.json')
  if not log.exists():
   st=call(self.a,['gcc',*map(str,objects),'-o',str(image)])
   if st['status']==0 and image.exists():st['image_sha256']=sha(image.read_bytes())
   dump(log,st)
  st=load(log)
  if st['status']!=0 or st['error'] is not None:return None,dict(status='link-error',detail=st)
  return image,dict(status='built',image_sha256=st['image_sha256'],writer_object_sha256=statuses[4]['object_sha256'],compile_seconds=round(sum(x['seconds'] for x in statuses),4),link_seconds=st['seconds'])

def child(a,exe,offer):
 with locked(a.lock):
  start=time.monotonic();r,w=os.pipe()
  try:
   with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
    p=subprocess.Popen([str(exe.resolve())],stdin=subprocess.PIPE,stdout=out,stderr=err,env={'LC_ALL':'C.UTF-8','LOOM_M1_READY':str(w)},pass_fds=(w,));os.close(w);w=None
    try:p.communicate(offer,timeout=2);code=p.returncode;error=None
    except subprocess.TimeoutExpired:p.kill();p.communicate();code=None;error='timeout'
    ready=os.read(r,2);out.seek(0);err.seek(0);data=out.read(CAP+1);diag=err.read(CAP+1)
  finally:
   os.close(r)
   if w is not None:os.close(w)
 elapsed=round(time.monotonic()-start,5)
 if error is None and (len(data)>CAP or len(diag)>CAP):error='stream-cap'
 if error is None and (code is not None and code<0):error='fatal-signal'
 if error is None and ready!=b'R':error='readiness'
 return dict(exit=code,error=error,ready=ready==b'R',seconds=elapsed,sha256=sha(data),bytes=len(data),stderr_sha256=sha(diag),stderr_bytes=len(diag)),data,diag

def ref(a,raw,d,ob):
 with locked(a.lock):
  start=time.monotonic()
  with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
   try:p=subprocess.run([str(a.evaluator.resolve()),d['batch']+'/'+d['start'],ob,'program-stdin',str(len(raw))],input=raw,stdout=out,stderr=err,timeout=2,check=False);code=p.returncode;error=None
   except subprocess.TimeoutExpired:code=None;error='timeout'
   out.seek(0);err.seek(0);data=out.read(CAP+1);diag=err.read(CAP+1)
 if error is None and (len(data)>CAP or len(diag)>CAP):error='stream-cap'
 if error is None and (code is not None and code<0):error='fatal-signal'
 return dict(exit=code,error=error,seconds=round(time.monotonic()-start,5),sha256=sha(data),bytes=len(data),stderr_sha256=sha(diag),stderr_bytes=len(diag)),data,diag

def capture_file(a,place,id,ob,body,err):
 p=a.work/place;p.mkdir(exist_ok=True);(p/(id+'-'+ob+'.jsonl')).write_bytes(body);(p/(id+'-'+ob+'.err')).write_bytes(err)
def complete(x,body):
 if x['error'] is not None or x['exit']!=0 or not body or not body.endswith(b'\n'):return False
 try:r=[json.loads(l) for l in body.splitlines()]
 except (ValueError,UnicodeDecodeError):return False
 return len(r)>0 and r[-1].get('kind') in ('public-projection','pre-entry')
def first_diff(a,b):
 A,B=a.splitlines(keepends=True),b.splitlines(keepends=True)
 for i,(x,y) in enumerate(zip(A,B),1):
  if x!=y:return i
 return min(len(A),len(B))+1 if len(A)!=len(B) else None

def baseline(a):
 prep=load(a.work/'prepared.json');builder=Builder(a);dst=a.work/'baseline.jsonl';done={(x['id'],x['observer']) for x in rows(dst)};idx=0
 with dst.open('a') as out:
  for r in prep:
   if all((r['id'],ob) in done for ob in OBS):continue
   image=None;build={'status':'emitter-refused','detail':r['problem']}
   if r['bundle']:image,build=builder.build(r['bundle'],'base')
   for ob in OBS:
    if (r['id'],ob) in done:continue
    if image is None:meta=None;ok=False
    else:
     offer=(a.work/'offers'/(r['id']+'-'+ob+'.json')).read_bytes();assert sha(offer)==r['offer_sha'][ob];meta,b,e=child(a,image,offer);capture_file(a,'baseline-raw',r['id'],ob,b,e);ok=complete(meta,b)
    out.write(jline(dict(id=r['id'],observer=ob,bundle=r['bundle'],build=build,run=meta,complete=ok)));out.flush();idx+=1
   if idx%40==0:print('baseline new rows',idx,flush=True)
 print('baseline all',len(rows(dst)),flush=True)

def reference(a):
 assert a.evaluator.is_file();exe_sha=sha(a.evaluator.read_bytes());dst=a.work/'reference.jsonl';done={(x['id'],x['observer']) for x in rows(dst)};panel=load(a.work/'panel.json');base={(x['id'],x['observer']):x for x in rows(a.work/'baseline.jsonl')}
 with dst.open('a') as out:
  for p in panel:
   raw=(a.work/'docs'/(p['id']+'.json')).read_bytes();d=json.loads(raw)
   for ob in OBS:
    if (p['id'],ob) in done:continue
    meta,b,e=ref(a,raw,d,ob);capture_file(a,'reference-raw',p['id'],ob,b,e);r=base.get((p['id'],ob));agree=False;first=None
    if r and r['complete'] and complete(meta,b):
     old=(a.work/'baseline-raw'/(p['id']+'-'+ob+'.jsonl')).read_bytes();err=(a.work/'baseline-raw'/(p['id']+'-'+ob+'.err')).read_bytes();agree=(old==b and err==e and r['run']['exit']==meta['exit']);first=first_diff(old,b)
    out.write(jline(dict(id=p['id'],observer=ob,evaluator_sha256=exe_sha,run=meta,complete=complete(meta,b),exact_agreement=agree,first_difference_line=first)));out.flush()
 print('reference total',len(rows(dst)),flush=True)

def markers(a):
 builder=Builder(a);base=rows(a.work/'baseline.jsonl');dst=a.work/'markers.jsonl';done={(x['id'],x['observer']) for x in rows(dst)};tokens={('"'+f['new']+'":').encode():('"'+f['old']+'":').encode() for f in builder.keys};token_ids={('"'+f['new']+'":').encode():f['id'] for f in builder.keys};pattern=re.compile(b'|'.join(re.escape(k) for k in tokens));count=0
 with dst.open('a') as out:
  for r in base:
   id,ob=r['id'],r['observer']
   if (id,ob) in done:continue
   if not r['complete']:result=dict(id=id,observer=ob,status='baseline-incomplete',notices={})
   else:
    image,build=builder.build(r['bundle'],'markers')
    if image is None:result=dict(id=id,observer=ob,status='build-error',detail=build,notices={})
    else:
     offer=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=child(a,image,offer);capture_file(a,'marker-raw',id,ob,data,err);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();oe=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();rev=pattern.sub(lambda m:tokens[m[0]],data)
     valid=(run['exit']==r['run']['exit'] and run['ready'] and run['error'] is None and rev==old and err==oe and not pattern.search(old));vis={}
     if valid:
      for i,line in enumerate(data.splitlines(),1):
       for m in pattern.finditer(line):vis.setdefault(token_ids[m[0]],i)
     result=dict(id=id,observer=ob,status='validated' if valid else 'reversal-mismatch',run=run,build=build,notices=vis,first_reverse_difference=first_diff(old,rev))
   out.write(jline(result));out.flush();count+=1
   if count%50==0:print('markers new',count,flush=True)
 print('markers total',len(rows(dst)),flush=True)

def singles(a):
 builder=Builder(a);base={(x['id'],x['observer']):x for x in rows(a.work/'baseline.jsonl')};mark=rows(a.work/'markers.jsonl');refrows={(x['id'],x['observer']):x for x in rows(a.work/'reference.jsonl')};dst=a.work/'singles.jsonl';done={x['mutation'] for x in rows(dst)};available=[r for r in base.values() if r['complete']];assert available
 tokens={('"'+f['new']+'":').encode():('"'+f['old']+'":').encode() for f in builder.keys};pattern=re.compile(b'|'.join(re.escape(k) for k in tokens));count=0
 with dst.open('a') as out:
  for f in builder.keys:
   mid=f['id']
   if mid in done:continue
   witnesses=[r for r in mark if r['status']=='validated' and mid in r['notices']];agreed=[r for r in witnesses if refrows.get((r['id'],r['observer']),{}).get('exact_agreement')];chosen=(agreed or witnesses)[0] if witnesses else None
   baseline=base[chosen['id'],chosen['observer']] if chosen else available[0];image,build=builder.build(baseline['bundle'],mid);result=dict(mutation=mid,build=build,witness=None,status='built-not-run-no-observed-witness' if image else 'build-error')
   if image is not None and chosen:
    id,ob=chosen['id'],chosen['observer'];off=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=child(a,image,off);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();combined=(a.work/'marker-raw'/(id+'-'+ob+'.jsonl')).read_bytes();target=('"'+f['new']+'":').encode();pred=pattern.sub(lambda m:m[0] if m[0]==target else tokens[m[0]],combined);expected_err=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();ok=(run['error'] is None and run['exit']==baseline['run']['exit'] and run['ready'] and data==pred and data!=old and err==expected_err)
    result.update(status='verified' if ok else 'single-mismatch',witness=dict(id=id,observer=ob,reference_agreed=bool(agreed),first_difference_line=first_diff(old,data),predicted_sha256=sha(pred),actual=run))
   out.write(jline(result));out.flush();count+=1
   if count%25==0:print('singles new',count,flush=True)
 print('singles total',len(rows(dst)),flush=True)

def numeric(a):
 builder=Builder(a);base=rows(a.work/'baseline.jsonl');dst=a.work/'numeric.jsonl';done={(x['mutation'],x['id'],x['observer']) for x in rows(dst)};count=0
 with dst.open('a') as out:
  for f in builder.faults:
   mid=f['id']
   if f['kind']!='pure-record-number':continue
   for r in base:
    id,ob=r['id'],r['observer']
    if (mid,id,ob) in done:continue
    if not r['complete']:result=dict(mutation=mid,id=id,observer=ob,status='baseline-incomplete')
    else:
     image,build=builder.build(r['bundle'],mid)
     if image is None:result=dict(mutation=mid,id=id,observer=ob,status='build-error',build=build)
     else:
      off=(a.work/'offers'/(id+'-'+ob+'.json')).read_bytes();run,data,err=child(a,image,off);old=(a.work/'baseline-raw'/(id+'-'+ob+'.jsonl')).read_bytes();oe=(a.work/'baseline-raw'/(id+'-'+ob+'.err')).read_bytes();ok=run['error'] is None and run['exit']==r['run']['exit'] and run['ready'] and err==oe
      result=dict(mutation=mid,id=id,observer=ob,status='noticed' if ok and data!=old else 'unchanged' if ok else 'unknown',run=run,first_difference_line=first_diff(old,data),build_sha=build['image_sha256'])
    out.write(jline(result));out.flush();count+=1
   print(mid,'numeric new cumulative',count,flush=True)
 print('numeric total',len(rows(dst)),flush=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('mode',choices=['prepare','baseline','reference','markers','singles','numeric']);
 for name in ('public','work','delivery','prior','standins','lock','evaluator'):p.add_argument('--'+name,type=Path,required=name!='evaluator')
 a=p.parse_args();
 for n in ('public','work','delivery','prior','standins','lock','evaluator'):
  if getattr(a,n) is not None:setattr(a,n,getattr(a,n).resolve())
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));sys.path.insert(1,str(a.public/'compiler/m2/machine'));
 if a.mode=='numeric':raise SystemExit('Retired direct numeric entry point; use safe batch-campaign-replay.py')
 globals()[a.mode](a)
if __name__=='__main__':main()
