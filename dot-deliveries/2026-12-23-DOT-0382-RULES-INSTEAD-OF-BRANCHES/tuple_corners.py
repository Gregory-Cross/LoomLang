from corners import *
from native import cap,exe,lock,encode
import subprocess,resource,time,fcntl
def extra():
 k=K(1,V('a'));fallback=(V('b'),'zero')
 yield small('X01',Case('option',1,7),[(k,'a')],'7')
 key,s,r,p=small('X02',(Case('option',1,Case('option',1,7)),),[(K(1,K(1,V('a'))),'a'),fallback],'7',paid=[8,0])
 d=s['program']['definitions']['main'];d['sites']['call']=['call','f',['pick']];d['sites']['pick']=['get','read','index'];d['sites']['index']=['literal','zero'];yield key,s,r,p
 yield small('X03',Case('option',1,(Case('option',1,7),)),[(K(1,K(1,V('a'))),'a'),fallback],'0')
with open(P/'TUPLE-CORNERS.jsonl','w') as f:
 for key,s,r,p in extra():
  b=encode(s)
  with open(lock,'a') as l:
   fcntl.flock(l,fcntl.LOCK_EX)
   with open(Q/'extra.out','w+b') as o,open(Q/'extra.err','w+b') as e:
    t=time.monotonic()
    try:st=subprocess.run([str(exe),s['batch']+'/'+s['start'],'ordinary','program-stdin',str(len(b))],input=b,stdout=o,stderr=e,preexec_fn=cap,timeout=12).returncode
    except subprocess.TimeoutExpired:st='TIMEOUT'
    sec=time.monotonic()-t;o.seek(0);e.seek(0);raw=o.read();err=e.read()
   fcntl.flock(l,fcntl.LOCK_UN)
  lines=list(map(json.loads,raw.splitlines()));proj=lines[-1].get('projection',{});last=[x for x in lines if x.get('kind')=='private-event'][-1];sel=[x for x in lines if x.get('kind')=='private-structure' and x.get('selection') in ('matched','unmatched','unreached')]
  exact=st==0 and not err and str(proj.get('result'))==r and last.get('committed_pair')==p
  save(P/'corner-starts'/(key+'.json'),s)
  (P/'captures'/(key+'-raw.gz.b64')).write_bytes(base64.b64encode(gzip.compress(raw,mtime=0))+b'\n')
  print(json.dumps({'key':key,'status':st,'result':proj,'paid':last.get('committed_pair'),'expected':r,'expected_paid':p,'exact':exact,'seconds':sec,'selection':sel,'raw_sha':sha(raw),'bytes':len(raw)}),file=f)
