"""Ordinary public-source benchmark, no mutation/fault harness. Linux only."""
import argparse,contextlib,fcntl,hashlib,json,os,pathlib,resource,selectors,signal,subprocess,sys,time,statistics
P=pathlib.Path
CAP=128*1024*1024
BASE='724fd4f12a90571677c37e7b324894c4d02a4260'
FLAGS=['-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror']
def sha(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def dump(p,d):p.write_text(json.dumps(d,indent=2,sort_keys=True)+'\n')
def source_modules(root):
    sys.path.insert(0,str(root/'compiler/m2/machine'))
    import a1_bundle,a1_emit
    return a1_bundle,a1_emit
def lockfile(path):
    @contextlib.contextmanager
    def locked():
        with open(path,'a') as f:
            fcntl.flock(f,fcntl.LOCK_EX)
            yield
    return locked()
def build_cmd(args,log,lock,cwd,held=False):
    with (contextlib.nullcontext() if held else lockfile(lock)):
        t=time.monotonic()
        try:
            p=subprocess.run(args,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=90)
            row=dict(argv=[P(args[0]).name]+[str(x) for x in args[1:]],exit=p.returncode,seconds=round(time.monotonic()-t,6),stdout=p.stdout.decode(errors='replace')[-4096:],stderr=p.stderr.decode(errors='replace')[-8192:])
        except subprocess.TimeoutExpired:row=dict(argv=args,exit=124,seconds=90,stderr='compiler timed out')
    # Keep relative diagnostic paths in public log by callers sanitizing work/root.
    with open(log,'a') as f:f.write(json.dumps(row,separators=(',',':'))+'\n')
    if row['exit']:raise RuntimeError(row['stderr'])
def make_image(doc,variant,root,work,includes,lock,log,patch=None):
    a1_bundle,a1_emit=source_modules(root)
    units,meta=a1_bundle.bundle(doc,'production',None,0)
    if patch:
        unit,fn=patch
        units[unit]=fn(units[unit])
    h=b''.join(units[k] for k in sorted(units) if k.endswith('.h'))
    cache=work.parent/'object-cache';cache.mkdir(exist_ok=True)
    flags=FLAGS+['-isystem',str(includes)]+(['-pg'] if variant.startswith('pg') else [])
    objects=[]
    group=None;begun=0.0
    def ensure_lock():
        nonlocal group,begun
        if group is None or time.monotonic()-begun>=5:
            if group is not None: group.close()
            group=open(lock,'a');fcntl.flock(group,fcntl.LOCK_EX);begun=time.monotonic()
    try:
        for name in sorted(units):
            if not name.endswith('.c'):continue
            key=hashlib.sha256(units[name]+h+(' '.join(flags)).encode()).hexdigest()[:32]
            fold=cache/key;fold.mkdir(exist_ok=True)
            obj=fold/'unit.o'
            if not obj.exists():
                for k,b in units.items():
                    if k==name or k.endswith('.h'):(fold/k).write_bytes(b)
                ensure_lock()
                build_cmd(['gcc',*flags,'-c',name,'-o','unit.o'],log,lock,fold,held=True)
            objects.append(str(obj))
        output=work/'image';output.mkdir(exist_ok=True)
        image=output/(variant+'.exe')
        ensure_lock()
        build_cmd(['gcc',*(['-pg'] if variant.startswith('pg') else []),*objects,'-o',str(image)],log,lock,output,held=True)
    finally:
        if group is not None:group.close()
    _,wire,binding=a1_emit.prepare(doc,'ordinary')
    offer=output/(variant+'.offer')
    offer.write_bytes(wire)
    dump(output/(variant+'.json'),dict(program=sha(image),wire=sha(offer),sources={n:hashlib.sha256(b).hexdigest() for n,b in units.items()},subject=binding,flags=flags))
    return image,offer
def run_child(executable,stdin,out,err,cwd,refargs=(),lock=None,held=False,timeout=30):
    # The environment is generated from scratch: no owner environment, keys,
    # or credential stores. Ordinary Linux FD stand-ins only.
    cm=contextlib.nullcontext() if held else lockfile(lock)
    with cm:
        t=time.perf_counter_ns()
        descriptors=[]
        stdinfd=os.open(stdin,os.O_RDONLY)
        outfd=os.open(out,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
        errfd=os.open(err,os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
        env={'LANG':'C.UTF-8','LC_ALL':'C.UTF-8'}
        if not refargs:
            r1,w1=os.pipe();r2,w2=os.pipe()
            os.set_inheritable(w1,True);os.set_inheritable(w2,True)
            env.update(LOOM_M1_READY=str(w1),LOOM_M2_LIVE=str(w2),LOOM_M2_CHALLENGE='0123456789abcdef0123456789abcdef')
            descriptors=[(r1,w1,'ready'),(r2,w2,'live')]
        pid=os.fork()
        if pid==0:
            try:
                os.setsid();os.chdir(cwd);resource.setrlimit(resource.RLIMIT_AS,(1024**3,1024**3))
                resource.setrlimit(resource.RLIMIT_FSIZE,(CAP,CAP))
                for i,fd in enumerate((stdinfd,outfd,errfd)):os.dup2(fd,i)
                for fd in (stdinfd,outfd,errfd):os.close(fd)
                for r,w,_ in descriptors:os.close(r)
                os.execve(str(executable),[str(executable),*map(str,refargs)],env)
            except BaseException:os._exit(126)
        for fd in (stdinfd,outfd,errfd):os.close(fd)
        sel=selectors.DefaultSelector();bufs={}
        for r,w,k in descriptors:
            os.close(w);os.set_blocking(r,False);sel.register(r,selectors.EVENT_READ,k);bufs[k]=bytearray()
        status=None;usage=None;cap=None
        while True:
            now=time.perf_counter_ns()
            if (now-t)/1e9>timeout:
                try:os.killpg(pid,signal.SIGKILL)
                except ProcessLookupError:
                    try:os.kill(pid,signal.SIGKILL)
                    except ProcessLookupError:pass
                _,status,usage=os.wait4(pid,0);cap='TIME';break
            who,status0,use=os.wait4(pid,os.WNOHANG)
            if who:status,usage=status0,use;break
            for key,_ in sel.select(.001):
                b=os.read(key.fd,65536)
                if not b:sel.unregister(key.fd);os.close(key.fd)
                else:bufs[key.data].extend(b)
        # Drain residual channel bytes after child closure.
        for key in list(sel.get_map().values()):
            try:
                while (b:=os.read(key.fd,65536)):bufs[key.data].extend(b)
            except BlockingIOError:pass
            sel.unregister(key.fd);os.close(key.fd)
        sel.close()
        wall=(time.perf_counter_ns()-t)/1e9
    code=os.waitstatus_to_exitcode(status)
    if code==-signal.SIGXFSZ:cap='STREAM'
    result=dict(seconds=wall,user=usage.ru_utime,sys=usage.ru_stime,rss_KiB=usage.ru_maxrss,exit=code,cap=cap,stderr=err.read_text(errors='replace')[-2000:])
    if not refargs:result.update(ready=bytes(bufs['ready']).decode(errors='replace'),live=bytes(bufs['live']).decode(errors='replace')[:1000])
    if str(out)!='/dev/null':result.update(bytes=out.stat().st_size,sha256=sha(out))
    return result
def inspect(p):
    paid=0;pair=None;lines=0;last=None;private=None
    with p.open('rb') as f:
        for b in f:
            lines+=1;last=b
            if b'"kind":"private-event"' in b:private=b
    assert last and last.endswith(b'\n')
    j=json.loads(last);assert j['kind']=='public-projection' and 'result' in j['projection']
    r=json.loads(private)
    return dict(events=r['committed_prefix_after'],pair=r['committed_pair'],result=j['projection']['result'],lines=lines)
def files_equal(a,b):
    if a.stat().st_size!=b.stat().st_size:return False
    with a.open('rb') as x,b.open('rb') as y:
        while (p:=x.read(1048576)):
            if p!=y.read(1048576):return False
        return not y.read(1)
def append(path,r):
    with path.open('a') as f:f.write(json.dumps(r,separators=(',',':'),ensure_ascii=False)+'\n')
def docs(panel):
    from benchgen import SIZES
    return [panel/f'{f}-{n}.json' for i in range(4) for f,ss in SIZES.items() for n in (ss[i],)]
def prepare_case(doc,p,args,variant='normal',patch=None):
    cwd=p/variant;cwd.mkdir(parents=True,exist_ok=True)
    image,offer=make_image(doc.read_bytes(),variant,args.root,p,args.includes,args.lock,args.buildlog,patch)
    return cwd,image,offer
def gate(doc,args):
    p=args.work/doc.stem;p.mkdir(parents=True,exist_ok=True)
    cwd,image,offer=prepare_case(doc,p,args)
    raw=json.loads(doc.read_bytes())
    ref=p/'reference.jsonl';child=p/'compiled.jsonl'
    a=run_child(args.reference,doc,ref,p/'ref.err',cwd,(raw['batch']+'/'+raw['start'],'ordinary','program-stdin',doc.stat().st_size),args.lock)
    b=run_child(image,offer,child,p/'child.err',cwd,lock=args.lock)
    match=a['exit']==b['exit']==0 and not a['stderr'] and not b['stderr'] and b['ready']=='R' and not a['cap'] and not b['cap'] and files_equal(ref,child)
    info=None
    if match:
        try:info=inspect(ref)
        except Exception as e:match=False
    row=dict(id=doc.stem,agree=match,reference=a,compiled=b,inspection=info,document=sha(doc),image=sha(image),offer=sha(offer))
    append(args.work/'GATE.jsonl',row)
    print('GATE',doc.stem,match,info and (info['events'],info['pair']),flush=True)
    return match
def one_run(doc,p,args,variant='normal',sink='file',repeat=0,profile=False,held=False):
    cwd=p/variant;cwd.mkdir(exist_ok=True)
    image=p/'image'/(variant+'.exe');offer=p/'image'/(variant+'.offer')
    path=cwd/'timed.jsonl' if sink=='file' else P('/dev/null')
    met=run_child(image,offer,path,cwd/'timed.err',cwd,lock=args.lock,held=held)
    met.update(id=doc.stem,variant=variant,sink=sink,repeat=repeat,agree=(files_equal(p/'reference.jsonl',path) if sink=='file' and met['exit']==0 else None))
    met['healthy']=met['exit']==0 and not met['cap'] and not met['stderr'] and met.get('ready')=='R' and (met['agree'] is True if sink=='file' else True)
    if profile and (cwd/'gmon.out').exists():
        dest=cwd/f'gmon-{sink}-{repeat}.out';(cwd/'gmon.out').rename(dest)
        report=subprocess.run(['gprof','-b',str(image),str(dest)],capture_output=True,timeout=30)
        text=cwd/f'gprof-{sink}-{repeat}.txt';text.write_bytes(report.stdout)
        met.update(gprof_exit=report.returncode,gprof_sha=sha(text),gmon_sha=sha(dest))
    append(args.work/'TIMES.jsonl',met)
    return met
def phase_gate(args):
    good={}
    for i,d in enumerate(docs(args.panel)):
        try:good[d.stem]=gate(d,args)
        except Exception as e:
            good[d.stem]=False;append(args.work/'GATE.jsonl',dict(id=d.stem,agree=False,error=str(e)[-2000:]));print('GATE ERROR',d.stem,str(e)[-500:],flush=True)
        if i==9:
            print('FIRST TEN',sum(good.values()),'of 10',flush=True)
            if not all(good.values()):return
def expected_result(id):
    f,n=id.rsplit('-',1);n=int(n)
    if f=='wide':return 3*(1<<(n-1))
    return 1 if f=='deep' else 0

def phase_times(args,variant='normal'):
    gates={r['id']:r for r in map(json.loads,(args.work/'GATE.jsonl').read_text().splitlines())}
    from benchgen import SIZES
    group=None;begun=0.0
    try:
        for d in docs(args.panel):
            if not gates.get(d.stem,{}).get('agree'):continue
            assert gates[d.stem]['inspection']['result']==expected_result(d.stem),d.stem
            p=args.work/d.stem
            tasks=[('file',i) for i in range(5)]
            if int(d.stem.rsplit('-',1)[-1])==SIZES[d.stem.split('-')[0]][-1]:tasks += [('null',i) for i in range(5)]
            for sink,i in tasks:
                if group is None or time.monotonic()-begun>=5:
                    if group is not None:group.close()
                    group=open(args.lock,'a');fcntl.flock(group,fcntl.LOCK_EX);begun=time.monotonic()
                met=one_run(d,p,args,variant,sink,i,held=True)
                print('TIME',d.stem,variant,sink,i,round(met['seconds'],5),met['healthy'],flush=True)
    finally:
        if group is not None:group.close()

def sample_seconds(text):
    # gprof flat profile rows: percent, cumulative seconds, self seconds,
    # optional calls, self ms/call, total ms/call, function name.
    import re
    if 'no time accumulated' in text:return 0.0
    part=text.split('Call graph')[0]
    rows=re.findall(r'^\s*[0-9.]+\s+([0-9.]+)\s+[0-9.]+\s+',part,re.M)
    return max(map(float,rows),default=0.0)

def phase_profile(args):
    gates={r['id']:r for r in map(json.loads,(args.work/'GATE.jsonl').read_text().splitlines())}
    from benchgen import SIZES
    for f,ss in SIZES.items():
        d=args.panel/f'{f}-{ss[-1]}.json';p=args.work/d.stem
        if not gates.get(d.stem,{}).get('agree'):continue
        try:prepare_case(d,p,args,'pg')
        except Exception as e:append(args.work/'TIMES.jsonl',dict(id=d.stem,variant='pg',error=str(e)[-2000:],healthy=False));continue
        group=None;begun=0.0
        try:
            for sink in ('file','null'):
                sample=0.0
                for i in range(10):
                    if group is None or time.monotonic()-begun>=5:
                        if group is not None:group.close()
                        group=open(args.lock,'a');fcntl.flock(group,fcntl.LOCK_EX);begun=time.monotonic()
                    m=one_run(d,p,args,'pg',sink,i,True,held=True)
                    print('PROFILE',d.stem,sink,i,m['healthy'],flush=True)
                    if not m['healthy']:break
                    gprof=(p/'pg'/f'gprof-{sink}-{i}.txt')
                    if gprof.exists():sample+=sample_seconds(gprof.read_text(errors='replace'))
                    if sample>=0.10:break
                cwd=p/'pg';gmons=sorted(cwd.glob(f'gmon-{sink}-*.out'))
                if len(gmons)>1:
                    report=subprocess.run(['gprof','-b',str(p/'image'/'pg.exe'),*map(str,gmons)],capture_output=True,timeout=30)
                    (cwd/f'gprof-{sink}-aggregate.txt').write_bytes(report.stdout)
        finally:
            if group is not None:group.close()
def main():
    ap=argparse.ArgumentParser()
    for x in ('root','panel','work','includes','reference'):ap.add_argument('--'+x,type=P,required=True)
    ap.add_argument('--lock',required=True);ap.add_argument('--phase',choices=['gate','times','profile'],required=True)
    a=ap.parse_args()
    for x in ('root','panel','work','includes','reference'):setattr(a,x,getattr(a,x).resolve())
    a.lock=str(P(a.lock).resolve());a.work.mkdir(exist_ok=True);a.buildlog=a.work/'BUILD.jsonl'
    {'gate':phase_gate,'times':phase_times,'profile':phase_profile}[a.phase](a)
if __name__=='__main__':main()
