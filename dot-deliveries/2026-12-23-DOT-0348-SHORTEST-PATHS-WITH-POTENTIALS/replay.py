"""Frozen exact native purchases; bounded shared-lock groups, no hidden retries."""
from checker import *
from fixtures import freeze,scale
import fcntl,resource,subprocess,tempfile,time,gzip,os
CAP=128*1024*1024;MEM=1<<30;TIME=5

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

def main(exe,lock,modelpath,phase,outpath,rawdir):
    exe=Path(exe).resolve();assert sha(exe.read_bytes())=='c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad'
    models=[json.loads(x)for x in Path(modelpath).read_text().splitlines()];pred={x['name']:x for x in models if 'name'in x}
    panel=freeze();assert (json.dumps(panel,separators=(',',':'),ensure_ascii=False)+'\n').encode()==Path('PANEL.json').read_bytes()
    if phase=='main':planned=panel['primary']+panel['wrong']+panel['reader'];budget=300
    else:
        summary=next(x for x in models if x.get('kind')=='scale-summary');lo=summary['largest_measured_fit']
        rows=[x for x in models if x.get('kind')=='scale' and (x.get('probe')=='grid' or x.get('n')==lo)]
        planned=[scale(x['n'])for x in rows];budget=120
    count=0;active=0.;groups=0
    with Path(outpath).open('x') as out,open(lock,'r+b') as lk:
        idx=0
        while idx<len(planned):
            if active+TIME>budget:
                for p in planned[idx:]:print(compact({'name':p['name'],'kind':p['kind'],'status':'NOT RUN','reason':'active budget'}),file=out,flush=True)
                break
            wait=time.monotonic();fcntl.flock(lk,fcntl.LOCK_EX);group_start=time.monotonic();lag=group_start-wait;groups+=1;ng=0
            try:
                while idx<len(planned) and active+TIME<=budget and ng<100 and (ng==0 or time.monotonic()-group_start<4.5):
                    r=planned[idx];idx+=1;name=r['name'];model=pred[name]
                    if model['model_status']!='complete':
                        print(compact({'name':name,'kind':r['kind'],'status':'NOT RUN','reason':model['model_status']}),file=out,flush=True);continue
                    assert sha(compact(value_json(r['root'])).encode())==model['root_sha256']
                    d=document(r['root'],name,{'W':model['W'],'C':model['C']});raw=(compact(d)+'\n').encode();assert sha(raw)==model['start_sha256']
                    before=time.monotonic()
                    ans=capture(exe,raw,d,rawdir if phase=='main' and name in ('parallel','relevant-negative-cycle','disconnected','reader-not-shortest')else None)
                    elapsed=time.monotonic()-before;active+=elapsed;ng+=1;count+=1
                    p=ans['projection']or{};ok=ans['exit']==0 and ans['incomplete'] is None and ans['stderr_bytes']==0 and ans['record_consistent'] and ans['paid']==[model['W'],model['C']] and ans['commits']==model['E'] and p.get('result')==normalize(model['model_result'])
                    ans.update(name=name,kind=r['kind'],status='MATCH'if ok else 'CAP' if ans['incomplete'] else 'DIFF',input_sha256=sha(raw),active_seconds=round(elapsed,6),group=groups,lock_wait_seconds=round(lag if ng==1 else 0.,6))
                    print(compact(ans),file=out,flush=True)
                    if count%20==0 or not ok or phase=='scale':print(name,ans['status'],ans['paid'],ans['stdout_bytes'],'active',round(active,3),flush=True)
            finally:fcntl.flock(lk,fcntl.LOCK_UN)
            time.sleep(.05)
    print('phase',phase,'launched',count,'groups',groups,'active seconds',round(active,6),flush=True)
if __name__=='__main__':main(*sys.argv[1:])
