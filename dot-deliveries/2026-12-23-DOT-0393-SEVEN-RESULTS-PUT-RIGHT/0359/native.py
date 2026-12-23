"""Frozen exact native purchases; bounded shared-lock groups, no hidden retries."""
from checker import *
from fixtures import unpack
import fcntl,resource,subprocess,tempfile,time,gzip,os
CAP=128*1024*1024;MEM=1<<30;TIME=4.8

def compact(x):return json.dumps(x,ensure_ascii=False,separators=(',',':'),sort_keys=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def normalize(v):
    if type(v)==list and len(v)==3 and isinstance(v[0],str):return f'{v[0]}.{v[1]}({normalize(v[2])})'
    if type(v)==list:return '⟨'+','.join(str(normalize(x))for x in v)+'⟩'
    return v

def limit():
    resource.setrlimit(resource.RLIMIT_AS,(MEM,MEM));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))

def capture(exe,raw,d,rawdir=None):
    start=time.monotonic();e=None;incomplete=None
    with tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        try:e=subprocess.run([str(exe),d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(raw))],input=raw,stdout=out,stderr=err,timeout=TIME,preexec_fn=limit,check=False).returncode
        except subprocess.TimeoutExpired:incomplete='timeout'
        except OSError as exc:incomplete='launch-error:'+type(exc).__name__
        child=time.monotonic()-start;size=out.tell();esize=err.tell();out.seek(0);err.seek(0);diag=err.read()
        if size>=CAP or esize>=CAP:incomplete='stream-cap'
        if incomplete is None:
            if size>=CAP or esize>=CAP:incomplete='stream-cap'
            elif e is not None and e<0:incomplete='signal:'+str(-e)
            elif b'out of memory' in diag.lower() or b'fatal error' in diag.lower():incomplete='fatal-abort'
            elif e!=0:incomplete='tool-error:'+str(e)
        H=hashlib.sha256();count=0;paid=[0,0];commits=0;proj=None;first=None;last=None;consistent=True
        for line in out:
            H.update(line);count+=1
            if incomplete:continue
            try:
                row=json.loads(line)
                if row.get('kind')=='private-event':
                    if first is None:first=row
                    if row['committed_prefix_before']!=commits:consistent=False
                    paid=[paid[i]+row['event_debit'][i] for i in (0,1)];commits=row['committed_prefix_after'];last=row
                    if paid!=row['committed_pair']:consistent=False
                elif row.get('kind')=='public-projection':
                    if proj is not None:consistent=False
                    proj=row['projection']
            except (ValueError,TypeError,KeyError):consistent=False
        if rawdir is not None:
            rawdir=Path(rawdir);out.seek(0);a=out.read();assert len(a)==size
            (rawdir/(d['start']+'.stdout.gz')).write_bytes(gzip.compress(a,mtime=0));(rawdir/(d['start']+'.stderr.gz')).write_bytes(gzip.compress(diag,mtime=0));(rawdir/(d['start']+'.start.json')).write_bytes(raw)
        return {'exit':e,'incomplete':incomplete,'stdout_bytes':size,'stdout_sha256':H.hexdigest(),'stderr_bytes':esize,'stderr_sha256':sha(diag),'stderr_head':diag[:500].decode('utf8','replace'),
              'child_seconds':round(child,6),'lines':count,'paid':None if incomplete else paid,'commits':None if incomplete else commits,'projection':proj,'record_consistent':consistent if incomplete is None else None,'last_site':None if last is None else [last['definition'],last['occurrence'],last['visit']]}


def main(exe,lock,predpath,outpath,rawdir):
    exe=Path(exe).resolve();assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
    rows=[json.loads(x) for x in Path(predpath).read_text().splitlines()]
    rows=[r for r in rows if r['status']=='MODEL_RETURN']
    planned=sorted(rows,key=lambda r:(0 if r.get('cohort') in ('headliner','control') else 1,r['key']))
    count=0;active=0.;groups=0
    Path(rawdir).mkdir(exist_ok=True)
    with Path(outpath).open('x') as out,open(lock,'r+b') as lk:
        idx=0
        while idx<len(planned):
            wait=time.monotonic();fcntl.flock(lk,fcntl.LOCK_EX);group_start=time.monotonic();lag=group_start-wait;groups+=1;ng=0
            try:
                while idx<len(planned) and ng<100 and (ng==0 or time.monotonic()-group_start<4.4):
                    r=planned[idx];idx+=1;name=r['key'];root=unpack(r['input'])
                    assert sha(compact(value_json(root)).encode())==r['root_sha256']
                    d=document(root,name,{'W':r['W'],'C':r['C']});raw=(compact(d)+'\n').encode();assert sha(raw)==r['sha256'] and len(raw)==r['bytes']
                    before=time.monotonic()
                    ans=capture(exe,raw,d,rawdir if name in ('triangle','loop','petersen','false-plan-000') else None)
                    elapsed=time.monotonic()-before;active+=elapsed;ng+=1;count+=1
                    p=ans['projection']or{};ok=ans['exit']==0 and ans['incomplete'] is None and ans['stderr_bytes']==0 and ans['record_consistent'] and ans['paid']==[r['W'],r['C']] and ans['commits']==r['E'] and p.get('result')==normalize(r['out'])
                    ans.update(key=name,cohort=r['cohort'],expected=r['expected'],status='MATCH'if ok else 'CAP' if ans['incomplete'] else 'DIFF',input_sha256=sha(raw),active_seconds=round(elapsed,6),group=groups,lock_wait_seconds=round(lag if ng==1 else 0.,6))
                    print(compact(ans),file=out,flush=True)
                    if count%10==0 or not ok:print(name,ans['status'],ans['paid'],ans['stdout_bytes'],'active',round(active,3),flush=True)
                    if ans['status']=='DIFF':print('mismatch',name,flush=True);return 1
            finally:fcntl.flock(lk,fcntl.LOCK_UN)
            print('progress',count,'/',len(planned),'groups',groups,'active seconds',round(active,6),flush=True)
            time.sleep(.03)
    print('launched',count,'groups',groups,'active seconds',round(active,6),flush=True)
    return 0
if __name__=='__main__':raise SystemExit(main(*sys.argv[1:]))
