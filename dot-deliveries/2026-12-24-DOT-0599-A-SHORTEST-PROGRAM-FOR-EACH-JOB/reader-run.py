"""One exact served start, stream digest, exact debit sum and public result.
Never retain raw records. Caller holds shared heavy slot per process."""
import sys,pathlib,subprocess,tempfile,hashlib,os,time,json,resource
from reader_jobs import build,grid,raw
CAP=64*1024*1024;LINE=1024*1024;TIME=30

def run(exes,job,n,arm,control):
 d,want=build(job,n,arm,control);b=raw(d);exe=pathlib.Path(exes)/('eval3' if arm.endswith('3') else 'eval4')
 out=dict(job=job,n=n,arm=arm,control=control,start_sha=hashlib.sha256(b).hexdigest(),start_bytes=len(b));h=hashlib.sha256();size=lines=0;paid=[0,0];count=0;last=None;reason=None;t=time.monotonic()
 with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as err:
  inp.write(b);inp.seek(0)
  p=subprocess.Popen(['timeout','--signal=TERM','--kill-after=2s',str(TIME),str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],stdin=inp,stdout=subprocess.PIPE,stderr=err,preexec_fn=lambda:resource.setrlimit(resource.RLIMIT_AS,(4<<30,4<<30)))
  while True:
   l=p.stdout.readline(LINE+1)
   if not l:break
   h.update(l);size+=len(l);lines+=1
   if len(l)>LINE:reason='line-cap';break
   if size>CAP:reason='stream-cap';break
   try:r=json.loads(l)
   except ValueError:reason='bad-record-json';break
   if r.get('kind')=='private-event':
    debit=r.get('event_debit')
    if type(debit)!=list or len(debit)!=2 or not all(type(v)==int and v>=0 for v in debit):reason='bad-debit';break
    paid=[a+c for a,c in zip(paid,debit)];count+=int('commit' in r.get('terminal',{}))
    if r.get('committed_pair')!=paid or r.get('committed_prefix_after')!=count:reason='accounting';break
   last=r
  p.stdout.close();_,st,ru=os.wait4(p.pid,0);rc=os.waitstatus_to_exitcode(st);p.returncode=rc;err.seek(0);e=err.read(1_000_001)
 if rc:reason=reason or ('timeout' if rc==124 else 'fatal-abort' if rc<0 or rc in (134,137,139) else 'nonzero-exit')
 if e and not reason:reason='stderr'
 if not last or last.get('kind')!='public-projection':reason=reason or 'incomplete-record'
 matched=not reason and last['projection'].get('result')==want
 # Never print private event context, or actual record content.
 out.update(exit=rc,status='COMPLETE' if not reason else 'INCOMPLETE',reason=reason,answer_match=bool(matched),W=paid[0] if not reason else None,C=paid[1] if not reason else None,record_bytes=size,record_lines=lines,record_sha=h.hexdigest(),stderr_bytes=len(e),stderr_sha=hashlib.sha256(e).hexdigest(),seconds=round(time.monotonic()-t,6),peak_rss_kib=ru.ru_maxrss)
 return out
if __name__=='__main__':
 args=sys.argv[1:]
 if args[0]=='list':
  for job,n,arm,ctrl in grid():print(job,n,arm,ctrl)
 else:
  print(json.dumps(run(args[0],args[1],int(args[2]),args[3],args[4]),separators=(',',':')))
