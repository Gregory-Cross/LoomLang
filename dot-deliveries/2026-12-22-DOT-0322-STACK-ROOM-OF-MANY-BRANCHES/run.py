"""Run only admitted hash-bound Linux images and independent reference captures."""
from pathlib import Path as P
import sys,json,os,resource,selectors,signal,hashlib,time,shutil,itertools
from measure import locked,append,digest
CAP=32*1024*1024
class GroupEnd(Exception):pass
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def equal(a,b):
    if a.stat().st_size!=b.stat().st_size:return False
    with a.open('rb') as x,b.open('rb') as y:
        while q:=x.read(65536):
            if q!=y.read(65536):return False
        return not y.read(1)
def child(exe,stdin,out,err,cwd,args,timeout,native):
    start=time.monotonic();fds=[]
    fdin=os.open(stdin,os.O_RDONLY);fdout=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600);fderr=os.open(err,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
    env={'LC_ALL':'C.UTF-8','LANG':'C.UTF-8'}
    if native:
        for k,n in [('ready','LOOM_M1_READY'),('live','LOOM_M2_LIVE')]:
            r,w=os.pipe();os.set_inheritable(w,True);fds.append((r,w,k));env[n]=str(w)
        env['LOOM_M2_CHALLENGE']='0123456789abcdef0123456789abcdef'
    pid=os.fork()
    if pid==0:
        try:
            os.setsid();os.chdir(cwd)
            resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
            resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
            for i,f in enumerate((fdin,fdout,fderr)):os.dup2(f,i)
            for f in (fdin,fdout,fderr):os.close(f)
            for r,w,k in fds:os.close(r)
            os.execve(str(exe),[str(exe),*map(str,args)],env)
        except BaseException:os._exit(126)
    for f in (fdin,fdout,fderr):os.close(f)
    sel=selectors.DefaultSelector();buf={}
    for r,w,k in fds:
        os.close(w);os.set_blocking(r,False);sel.register(r,selectors.EVENT_READ,k);buf[k]=bytearray()
    status=use=None;cap=None
    def kill():
        try:os.killpg(pid,signal.SIGKILL)
        except ProcessLookupError:
            try:os.kill(pid,signal.SIGKILL)
            except ProcessLookupError:pass
    while True:
        if time.monotonic()-start>timeout:
            cap='TIME';kill();_,status,use=os.wait4(pid,0);break
        p,s,u=os.wait4(pid,os.WNOHANG)
        if p:status,use=s,u;break
        for key,_ in sel.select(.001):
            b=os.read(key.fd,65536)
            if not b:sel.unregister(key.fd);os.close(key.fd)
            else:
                buf[key.data].extend(b)
                if len(buf[key.data])>65536:cap='CHANNEL';kill();break
        if cap:
            _,status,use=os.wait4(pid,0);break
    for key in list(sel.get_map().values()):
        try:
            while b:=os.read(key.fd,65536):
                if len(buf[key.data])<=65536:buf[key.data].extend(b)
        except BlockingIOError:pass
        sel.unregister(key.fd);os.close(key.fd)
    sel.close();code=os.waitstatus_to_exitcode(status)
    if code==-signal.SIGXFSZ:cap='STREAM'
    result=dict(exit=code,cap=cap,seconds=time.monotonic()-start,rss_KiB=use.ru_maxrss,bytes=out.stat().st_size,sha256=digest(out),stderr=err.read_text(errors='replace')[-2000:])
    if native:result.update(ready=bytes(buf['ready']).decode(errors='replace'),live=bytes(buf['live']).decode(errors='replace')[:2000])
    return result
def terminal(p,m):
    if m['cap']:return 'process cap '+m['cap']
    if m['exit']:return 'nonzero exit '+str(m['exit'])
    last=None
    with p.open('rb') as f:
        for last in f:pass
    if not last:return 'empty'
    j=json.loads(last)
    if j.get('kind')=='pre-entry':return 'pre-entry'
    projection=j.get('projection',{})
    if 'result' in projection:return dict(kind='return',result=projection['result'])
    if 'stop' in projection:return dict(kind='stop',stop=projection['stop'])
    if 'failure'in projection:return dict(kind='failure',failure=projection['failure'])
    return j.get('kind','unknown')
def first_diff(a,b):
    def summary(p):
        if p is None:return None
        try:
            j=json.loads(p);keys=('kind','definition','occurrence','event','source','committed_prefix_before','committed_prefix_after','terminal','projection')
            return dict(sha256=hashlib.sha256(p).hexdigest(),bytes=len(p),fields={k:j[k] for k in keys if k in j})
        except Exception:return dict(bytes=len(p),sha256=hashlib.sha256(p).hexdigest())
    with a.open('rb') as x,b.open('rb') as y:
        for i,(p,q) in enumerate(itertools.zip_longest(x,y),1):
            if p!=q:return dict(line=i,reference=summary(p),native=summary(q))
def good(m,native=False):return m.get('exit')==0 and not m.get('cap') and not m.get('stderr') and (not native or m.get('ready')=='R')
def main():
    work,ref,lock=map(lambda x:P(x).resolve(),sys.argv[1:])
    panels=[work/'panel',work/'panel-r1',work/'panel-select']
    designs=[]
    for panel in panels:
        for r in json.loads((panel/'PREDICTIONS.json').read_text()):
            designs.append((panel,r))
    emits={v:{r['design']:r for r in map(json.loads,(work/('emitted-'+v)/'EMIT.jsonl').read_text().splitlines())} for v in ('old','new')}
    selection={v:{r['design']:r for r in map(json.loads,(work/('SELECT-BIND-'+v+'.jsonl')).read_text().splitlines())} for v in ('old','new')}
    finishes={(r['version'],r['design']):r for v in ('old','new') for r in map(json.loads,(work/('FINISH-'+v+'.jsonl')).read_text().splitlines())}
    builds={(r['version'],r['design']):r for r in map(json.loads,(work/'BUILD-RESULTS.jsonl').read_text().splitlines())}
    plan=[]
    for panel,r in designs:
        for spec in r['docs']:
            for o in spec.get('observers',('ordinary','linked-exact')):plan.append((panel,r,spec,o))
    log=work/'RUN.jsonl';done={(r['doc'],r['observer']) for r in map(json.loads,log.read_text().splitlines())} if log.exists() else set()
    todo=[x for x in plan if (x[2]['path'],x[3]) not in done]
    temp=work/'run-tmp';temp.mkdir(exist_ok=True);captures=work/'captures';captures.mkdir(exist_ok=True)
    i=0;stalls=0
    while i<len(todo):
        if (work/'STOP_AFTER_GROUP').exists():break
        before=i
        with locked(lock):
            start=time.monotonic();end=start+4.6
            while i<len(todo) and time.monotonic()<end-.2:
                panel,r,spec,o=todo[i];doc=panel/spec['path'];assert digest(doc)==spec['sha256']
                row=dict(design=r['design'],family=r['family'],size=r['size'],branch=spec['branch'],doc=spec['path'],sha256=spec['sha256'],observer=o,selection_supplement=panel.name=='panel-select',native={})
                if not any(emits[v][r['design']].get('emitted') for v in ('old','new')):
                    row['reference']={'not_run':'original syntactically refused design'}
                    for v in ('old','new'):row['native'][v]={'not_run':emits[v][r['design']]['error']}
                    append(log,row);i+=1;continue
                def limit():
                    left=end-time.monotonic()-.05
                    if left<.15:raise GroupEnd()
                    return min(5,left)
                try:
                    inp=json.loads(doc.read_bytes());out=temp/'ref.jsonl';cap=limit()
                    a=child(ref,doc,out,temp/'ref.err',temp,(inp['batch']+'/'+inp['start'],o,'program-stdin',doc.stat().st_size),cap,False)
                    row['reference']=a
                    if a['cap']=='TIME' and cap<5:raise GroupEnd()
                    try:a['terminal']=terminal(out,a)
                    except Exception as e:a['terminal']='decode error: '+str(e)[:300]
                    for v in ('old','new'):
                        key=(v,r['design']);f=finishes.get(key,{});b=builds.get(key,{})
                        if not f.get('accepted') or not b.get('built'):
                            row['native'][v]={'not_run':f.get('reason') or b.get('reason') or 'not built'}
                            continue
                        d=work/('emitted-'+v)/r['design'];img=d/'image.exe'
                        assert digest(img)==b['sha256']
                        offers=selection[v][r['design']]['offers'] if panel.name=='panel-select' else emits[v][r['design']]['offers']
                        offer=next(q for q in offers if q['doc']==spec['path'] and q['observer']==o)
                        if 'refusal'in offer:row['native'][v]={'not_run':offer['refusal']};continue
                        wire=d/offer['offer'];assert digest(wire)==offer['sha256']
                        out2=temp/(v+'.jsonl');cap=limit()
                        n=child(img,wire,out2,temp/(v+'.err'),temp,(),cap,True)
                        row['native'][v]=n
                        if n['cap']=='TIME' and cap<5:raise GroupEnd()
                        try:n['terminal']=terminal(out2,n)
                        except Exception as e:n['terminal']='decode error: '+str(e)[:300]
                        n.update(exact_reference=good(a) and good(n,True) and equal(out,out2),image_sha256=b['sha256'])
                        if not n['exact_reference']:n['first_difference']=first_diff(out,out2)
                        if r['family']=='flat' and r['size']==1000:
                            shutil.copyfile(out,captures/(doc.stem+'-'+o+'-ref.jsonl'))
                            shutil.copyfile(out2,captures/(doc.stem+'-'+o+'-'+v+'.jsonl'))
                    if all(v in row['native'] and 'sha256'in row['native'][v] for v in ('old','new')):
                        row['old_new_equal']=equal(temp/'old.jsonl',temp/'new.jsonl')
                    append(log,row);i+=1
                except GroupEnd:
                    append(work/'RUN-INCOMPLETE.jsonl',dict(doc=spec['path'],observer=o,reason='scheduler group deadline; incomplete observer not counted',partial=row));break
                if (work/'STOP_AFTER_GROUP').exists():break
            active=time.monotonic()-start
        print('run group',i-before,'done',len(done)+i,'/',len(plan),'active',round(active,3),flush=True)
        stalls=stalls+1 if i==before else 0
        if stalls>=3:
            print('STOP three groups without progress; remainder NOT RUN',flush=True);break
    print('run completed',len(done)+i,'/',len(plan),flush=True)
if __name__=='__main__':main()
