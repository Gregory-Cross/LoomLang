"""Exact frozen E3 Linux capture, serial slot, fixed caps, no hidden retry."""
from checker import *
import subprocess,tempfile,fcntl,resource,hashlib,time,sys,pathlib,gzip,json
CAP=128*1024*1024;MEM=1<<30;TIME=4.8
def sha(x):return hashlib.sha256(x).hexdigest()
def limits():
 resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
 resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
def capture(exe,doc,raw,keep=None):
 begin=time.monotonic();rc=None;fault=None
 with tempfile.TemporaryFile() as o,tempfile.TemporaryFile() as e:
  try:rc=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=o,stderr=e,timeout=TIME,preexec_fn=limits).returncode
  except subprocess.TimeoutExpired:fault='timeout'
  except OSError as ex:fault='launch-'+type(ex).__name__
  child=time.monotonic()-begin;sz=o.tell();es=e.tell();o.seek(0);e.seek(0);err=e.read()
  if sz>=CAP or es>=CAP:fault='stream-cap'
  elif fault is None and rc is not None and rc<0:fault='signal-'+str(-rc)
  elif fault is None and rc==4:fault='storage-exhaustion'
  elif fault is None and (b'fatal error' in err.lower() or b'out of memory' in err.lower()):fault='fatal-abort'
  h=hashlib.sha256();paid=[0,0];E=0;rows=0;proj=[];consistent=True;pre=0
  for line in o:
   h.update(line)
   if fault:continue
   try:
    r=json.loads(line)
    if r['kind']=='private-event':
     rows+=1
     if r['committed_prefix_before']!=E:consistent=False
     paid=[paid[i]+r['event_debit'][i] for i in (0,1)];E=r['committed_prefix_after']
     if paid!=r['committed_pair']:consistent=False
    elif r['kind']=='public-projection':proj.append(r['projection'])
    elif r['kind']=='pre-entry':pre+=1
   except (ValueError,KeyError,TypeError):consistent=False
  if keep is not None:
   keep.mkdir(exist_ok=True);k=doc['start'];o.seek(0)
   (keep/(k+'.stdout.gz')).write_bytes(gzip.compress(o.read(),mtime=0));(keep/(k+'.stderr.gz')).write_bytes(gzip.compress(err,mtime=0));(keep/(k+'.start.json')).write_bytes(raw)
  return dict(exit=rc,cap=fault,stdout_bytes=sz,stdout_sha256=h.hexdigest(),stderr_bytes=es,stderr_sha256=sha(err),stderr_head=err[:400].decode('utf8','replace'),
   child_s=round(child,6),capture_s=round(time.monotonic()-begin,6),paid=None if fault else paid,commits=None if fault else E,rows=None if fault else rows,consistent=None if fault else consistent,pre=None if fault else pre,projection_count=len(proj) if not fault else None,projection=proj[0] if not fault and len(proj)==1 else None)
def main():
 exe=pathlib.Path(sys.argv[1]).resolve();lock=pathlib.Path(sys.argv[2]).resolve();pred=pathlib.Path(sys.argv[3]);output=pathlib.Path(sys.argv[4]);rawdir=pathlib.Path(sys.argv[5]);assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
 rows=list(map(json.loads,pred.read_text().splitlines()));rows=[r for r in rows if r['status']=='MODEL_RETURN'];rawdir.mkdir(exist_ok=True)
 rows.sort(key=lambda r:(0 if r['cohort'] in ('literature-plain','literature-strong','control') else 1,r['key']))
 i=0;active=0;groups=0
 with output.open('x',buffering=1) as out:
  while i<len(rows):
   with lock.open('ab') as l:
    fcntl.flock(l,fcntl.LOCK_EX);t=time.monotonic();batch=0
    while i<len(rows) and batch<100 and (not batch or time.monotonic()-t<4.4):
     r=rows[i];key=r['key'];x=unpack(r['input']);doc=document(x,key,{'W':r['W'],'C':r['C']});raw=encode(doc)
     assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
     ans=capture(exe,doc,raw,rawdir if key in ('Hamming7-plain','Hamming7-strong','Hamming7-too-large','zero-rows') else None)
     good=ans['exit']==0 and not ans['cap'] and not ans['stderr_bytes'] and ans['consistent'] and ans['pre']==0 and ans['paid']==[r['W'],r['C']] and ans['commits']==r['E'] and ans['projection_count']==1 and ans['projection']['result']==r['out']
     ans.update(key=key,cohort=r['cohort'],expected=r['expected'],code=r.get('code',''),status='MATCH' if good else 'CAP' if ans['cap'] else 'DIFF',input_sha256=r['sha256'])
     out.write(json.dumps(ans,ensure_ascii=False,separators=(',',':'))+'\n');i+=1;batch+=1
     if ans['status']!='MATCH':print(key,ans['status'],ans['cap'],ans['stdout_bytes'],flush=True)
     if ans['status']=='DIFF':return 1
    active+=time.monotonic()-t;groups+=1
   time.sleep(.02);print('progress',i,'/',len(rows),'groups',groups,'active',round(active,6),flush=True)
 print('complete',len(rows),'groups',groups,'active',round(active,6),flush=True)
 return 0
if __name__=='__main__':raise SystemExit(main())
