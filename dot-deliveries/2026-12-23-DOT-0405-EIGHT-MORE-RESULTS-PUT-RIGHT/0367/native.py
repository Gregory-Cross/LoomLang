"""Serialized bounded Linux E3 captures, exact model comparator, no retries."""
from checker import *
import subprocess,tempfile,fcntl,resource,time,gzip
CAP=128*1024*1024;MEM=1<<30;TIME=4.8
def sha(x):return hashlib.sha256(x).hexdigest()
def limits():resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def capture(exe,d,raw,keep=None):
 t=time.monotonic();rc=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:rc=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=TIME,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+type(ex).__name__
  child=time.monotonic()-t;sz=o.tell();es=e.tell();o.seek(0);e.seek(0);err=e.read()
  if sz>=CAP or es>=CAP:fault='stream-cap'
  elif fault is None and rc is not None and rc<0:fault='signal-'+str(-rc)
  elif fault is None and rc==4:fault='storage-exhaustion'
  elif fault is None and (b'fatal error' in err.lower() or b'out of memory' in err.lower()):fault='fatal-abort'
  h=hashlib.sha256();paid=[0,0];E=0;rows=0;proj=[];ok=True;pre=0
  for line in o:
   h.update(line)
   if fault:continue
   try:
    r=json.loads(line)
    if r['kind']=='private-event':
     rows+=1
     if r['committed_prefix_before']!=E:ok=False
     paid=[paid[i]+r['event_debit'][i] for i in (0,1)];E=r['committed_prefix_after']
     if paid!=r['committed_pair']:ok=False
    elif r['kind']=='public-projection':proj.append(r['projection'])
    elif r['kind']=='pre-entry':pre+=1
   except (ValueError,KeyError,TypeError):ok=False
  if keep:
   keep.mkdir(exist_ok=True);k=d['start'];o.seek(0);(keep/(k+'.stdout.gz')).write_bytes(gzip.compress(o.read(),mtime=0));(keep/(k+'.stderr.gz')).write_bytes(gzip.compress(err,mtime=0));(keep/(k+'.start.json')).write_bytes(raw)
  return dict(exit=rc,cap=fault,stdout_bytes=sz,stdout_sha256=h.hexdigest(),stderr_bytes=es,stderr_sha256=sha(err),stderr_head=err[:300].decode('utf8','replace'),child_s=round(child,6),capture_s=round(time.monotonic()-t,6),paid=None if fault else paid,commits=None if fault else E,rows=None if fault else rows,consistent=None if fault else ok,pre=None if fault else pre,projection_count=len(proj) if not fault else None,projection=proj[0] if not fault and len(proj)==1 else None)
def main():
 exe=Path(sys.argv[1]).resolve();lock=Path(sys.argv[2]).resolve();pred=Path(sys.argv[3]);out=Path(sys.argv[4]);rawdir=Path(sys.argv[5]);assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 X=[r for r in map(json.loads,pred.read_text().splitlines()) if r['status']=='MODEL_RETURN'];X.sort(key=lambda r:(0 if r['cohort']=='shape' else 1,r['W'],r['key']));i=0;active=0;groups=0
 with out.open('x',buffering=1) as f:
  while i<len(X):
   with lock.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();batch=0
    while i<len(X) and batch<100 and (not batch or time.monotonic()-t<4.4):
     r=X[i];d=document(unpack(r['input']),r['key'],{'W':r['W'],'C':r['C']});raw=encode(d);assert sha(raw)==r['sha256'] and len(raw)==r['bytes'];a=capture(exe,d,raw,rawdir if r['key'] in ('ring','filled-triangle','sphere','false-1-00') else None)
     good=a['exit']==0 and not a['cap'] and not a['stderr_bytes'] and a['consistent'] and a['pre']==0 and a['paid']==[r['W'],r['C']] and a['commits']==r['E'] and a['projection_count']==1 and a['projection']['result']==r['result']
     a.update(key=r['key'],cohort=r['cohort'],expected=r['expected'],status='MATCH' if good else 'CAP' if a['cap'] else 'DIFF',input_sha256=r['sha256']);f.write(json.dumps(a,ensure_ascii=False,separators=(',',':'))+'\n');i+=1;batch+=1
     if a['status']!='MATCH':print(r['key'],a['status'],a['cap'],a['stderr_head'],flush=True)
     if a['status']=='DIFF':return 1
    active+=time.monotonic()-t;groups+=1
   time.sleep(.025);print('progress',i,'/',len(X),'groups',groups,'active',round(active,6),flush=True)
 print('complete',len(X),'groups',groups,'active',round(active,6),flush=True);return 0
if __name__=='__main__':raise SystemExit(main())
