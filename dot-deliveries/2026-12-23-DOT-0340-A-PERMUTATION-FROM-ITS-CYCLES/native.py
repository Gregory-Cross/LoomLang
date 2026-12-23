"""Bounded ordinary purchase of a single E3 document on the public Linux evaluator.
Hashes exact captured bytes, classifies signals/fatal aborts vs timeouts, and sums paid events.
"""
import fcntl,resource,subprocess,tempfile,time,json,hashlib,gzip,os,signal
from pathlib import Path
from transport import bytes_doc,digest
CAP=64*1024*1024;MEM=1024*1024*1024;TIME=5

def limits():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM))
    resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))

def capture(exe,lock,doc,raw_prefix=None):
    data=bytes_doc(doc);exitcode=None;err=None;elapsed=0.0
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as diagnostic:
        with Path(lock).open('r+b') as held:
            fcntl.flock(held,fcntl.LOCK_EX)
            start=time.monotonic()
            try:
                run=subprocess.run([str(exe),doc['batch']+'/'+doc['start'],'ordinary','program-stdin',str(len(data))],input=data,stdout=out,stderr=diagnostic,timeout=TIME,check=False,preexec_fn=limits)
                exitcode=run.returncode
            except subprocess.TimeoutExpired:err='timeout'
            except OSError as ex:err='launch-error:'+type(ex).__name__
            finally:
                elapsed=time.monotonic()-start;fcntl.flock(held,fcntl.LOCK_UN)
        size=out.tell();dsize=diagnostic.tell();out.seek(0);diagnostic.seek(0)
        ds=diagnostic.read();h=hashlib.sha256();paid=[0,0];events=0;rows=0;proj=[];pre=[];last=None;parse_error=False
        for line in out:
            h.update(line);rows+=1
            try:r=json.loads(line)
            except (json.JSONDecodeError,UnicodeDecodeError):parse_error=True;continue
            if r['kind']=='private-event':
                d=r['event_debit'];paid[0]+=d[0];paid[1]+=d[1];events+=r['committed_prefix_after']-r['committed_prefix_before'];last=r
            elif r['kind']=='public-projection':proj.append(r['projection'])
            elif r['kind']=='pre-entry':pre.append(r)
        if raw_prefix is not None:
            out.seek(0);raw=out.read();assert len(raw)==size
            Path(str(raw_prefix)+'.stdout.gz').write_bytes(gzip.compress(raw,mtime=0))
            Path(str(raw_prefix)+'.stderr.gz').write_bytes(gzip.compress(ds,mtime=0))
            Path(str(raw_prefix)+'.start.json').write_bytes(data)
        if err is None:
            if size>=CAP or dsize>=CAP:err='stream-cap'
            elif exitcode is not None and exitcode<0:err='signal:'+str(-exitcode)
            elif b'out of memory' in ds.lower() or b'fatal error' in ds.lower():err='fatal-abort'
            elif exitcode==2:err='pre-entry/tool-error'
            elif exitcode!=0:err='unexpected-exit'
            elif parse_error:err='invalid-record-stream'
        outcome='incomplete' if err else 'unknown';result=None
        if err is None and len(proj)==1:
            p=proj[0]
            if 'result' in p:outcome='return';result=p['result']
            elif 'stop' in p:outcome='cut';result=p['stop']
            elif 'failure' in p:outcome='failure';result=p['failure']
        cumulative=last.get('committed_pair',[0,0]) if last else [0,0]
        status={'start':doc['start'],'input_sha256':digest(data),'exit':exitcode,'incomplete':err,'outcome':outcome,'result':result,
          'W':paid[0],'C':paid[1],'events':events,'rows':rows,'sum_agrees':paid==cumulative,'stdout_bytes':size,'stdout_sha256':h.hexdigest(),
          'stderr_bytes':len(ds),'stderr_sha256':digest(ds),'stderr_head':ds[:500].decode('utf8','replace'),'wall_s':round(elapsed,6),
          'last_site':[last['definition'],last['occurrence'],last['visit']] if last else None}
        return status
