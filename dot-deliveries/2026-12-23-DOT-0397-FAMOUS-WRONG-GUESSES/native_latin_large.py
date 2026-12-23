import pathlib,sys,json,resource,subprocess,tempfile,time,hashlib
from checkers_latin_inverse import start
from checkers_compact import start as compact
P=pathlib.Path(sys.argv[1]);exe=pathlib.Path(sys.argv[2]).resolve()
assert hashlib.sha256(exe.read_bytes()).hexdigest()=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
resource.setrlimit(resource.RLIMIT_AS,(1073741824,)*2);resource.setrlimit(resource.RLIMIT_FSIZE,(268435457,)*2);resource.setrlimit(resource.RLIMIT_CORE,(0,0))
xs=json.loads((P/'LATIN-INVERSE-PANEL.json').read_text())
for k in sys.argv[3:]:
 x=next(z for z in xs if z['kind']==k and z['name']=='historic');d=(compact if k=='mersenne' else start)(k,x['input'],'historic');b=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode();t=time.monotonic()
 with tempfile.TemporaryFile() as f,tempfile.TemporaryFile() as g:
  rc=None;err=None
  try:
   p=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=f,stderr=g,timeout=20,close_fds=False);rc=p.returncode
  except subprocess.TimeoutExpired:err='timeout'
  n=f.tell();m=g.tell()
  if n>268435456 or m>268435456:err='stream-cap'
  elif rc is not None and rc<0:err='signal:'+str(rc)
  elif rc not in (0,None) and not err:err='tool-error'
  f.seek(0);g.seek(0);stderr=g.read(1000).decode(errors='replace')
  h=hashlib.sha256();paid=[0,0];count=0;last=None
  if err is None:
   try:
    for l in f:
     h.update(l);r=json.loads(l);last=r
     if r.get('kind')=='private-event':
      count+=1
      for i,v in enumerate(r['event_debit']):paid[i]+=v
    if not last or last['kind']!='public-projection':err='no projection'
   except Exception as e:err='parse:'+repr(e)
  else:
   for a in iter(lambda:f.read(1<<20),b''):h.update(a)
  result=last['projection'].get('result') if err is None else None
  print(json.dumps({'kind':k,'rc':rc,'error':err,'result':result,'match':result==2 and err is None,'paid':paid if err is None else None,'events':count if err is None else None,'seconds':time.monotonic()-t,'stdout_bytes':n,'stdout_sha256':h.hexdigest(),'doc_sha256':hashlib.sha256(b).hexdigest(),'stderr':stderr,'last_projection':last if err is None else None},ensure_ascii=False,separators=(',',':')),flush=True)
