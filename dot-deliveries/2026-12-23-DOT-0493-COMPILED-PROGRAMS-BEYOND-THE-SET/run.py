from pathlib import Path
import sys, os, json, hashlib, shutil, subprocess as sp, resource, time, random, fcntl, csv, importlib.util, tempfile
sys.set_int_max_str_digits(0)
root=Path(__file__).resolve().parent.parent
inp=root/'inputs'; out=root/'delivery'; work=root/'work'; work.mkdir(exist_ok=True)
assets=next((inp/'dot-deliveries').glob('*0302*'))
tool=root.parent/'loom-workshop-r5'; opt=tool/'prefix/bin/ocamlopt'; lock=tool/'build.lock'
os.environ['PATH']=str(opt.parent)+':'+os.environ['PATH']; os.environ['LC_ALL']='C.UTF-8'
def cap(): resource.setrlimit(resource.RLIMIT_AS,(4*1024**3,4*1024**3))
def run(args, cwd, timeout, data=None, pass_fds=(),env=None):
    return sp.run(list(map(str,args)),cwd=cwd,input=data,stdout=sp.PIPE,stderr=sp.PIPE,timeout=timeout,preexec_fn=cap,pass_fds=pass_fds,env=env)
def check(args,cwd,timeout):
    p=run(args,cwd,timeout)
    if p.returncode: raise RuntimeError(p.stderr.decode(errors='replace')[:500])
    return p
def sha(b): return hashlib.sha256(b).hexdigest()
def build_ref():
    r=work/'ref'; r.mkdir(exist_ok=True)
    spec=importlib.util.spec_from_file_location('ref_run',inp/'reference/ocaml/run.py')
    mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)
    locks=mod.lock_entries(mod.SOURCE_LOCK+mod.SWITCH_LOCKS['regular'],18)
    names=mod.stage_sources(r,False,locks)
    expected=locks.copy()
    for name,bound in mod.REGULAR_SOURCES.items(): expected[Path(name)]=mod.expected_binding(name,bound)
    for name in names: assert mod.binding(r/name,name)==expected[Path(name)]
    shutil.copy(assets/'evaluator/compat.ml',r/'compat.ml')
    check([opt,'-c','compat.ml'],r,20)
    for m in mod.MODULES:
        if (r/(m+'.mli')).exists():check([opt,'-open','Compat','-c',m+'.mli'],r,20)
        check([opt,'-open','Compat','-c',m+'.ml'],r,20)
    check([opt,'-o','evaluator','compat.cmx',*[m+'.cmx' for m in mod.MODULES]],r,20)
    return r/'evaluator'
sys.path.insert(0,str(inp/'compiler/m2/machine'))
from a1_bundle import bundle
from a1_emit import prepare
template=json.loads(next((inp/'dot-deliveries').glob('*0487*/second/documents/add-10.json')).read_bytes())
def doc(kind,n,variant=0):
    d=json.loads(json.dumps(template)); d['batch']='DOT0493';d['start']=f'{kind}-{n}-{variant}';d['grant']={'W':1000000000,'C':1000000000}
    d['pool']={'a':2,'b':1}; sites={'a':['local','d.p']}
    defs=d['program']['definitions']; d['selection']=['d','r',1]
    if kind in ('add','sub','compare','compare-unequal','add-short'):
        d['pool']={'a':2**n-1,'b':1}
        if kind.startswith('compare'):d['pool']={'a':2**n+1,'b':2**n if kind=='compare' else 2**n-1}
        if kind=='add-short':d['grant']['C']=n
        sites.update(b=['literal','b'],r=['prim','compare' if kind.startswith('compare') else 'add' if kind.startswith('add') else 'sub',['a','b']])
    elif kind=='decimal':
        d['pool']={'a':10**n+1};sites={'r':['local','d.p']}
    elif kind=='tuple':
        sites={f'x{i}':['local','d.p'] for i in range(n)};sites['r']=['tuple',list(sites)]
    elif kind=='nest':
        for i in range(n):sites[f'x{i}']=['tuple',['a' if i==0 else f'x{i-1}']]
        sites['r']=sites.pop(f'x{n-1}')
    elif kind=='depth':
        # tuple after call ensures continuation; actual frame count n including root.
        for i in range(1,n):
            name=f'f{i}'; ss={'p0':['local',name+'.p']}
            if i<n-1: ss.update(c=['call',f'f{i+1}',['p0']],r=['tuple',['c']])
            else:ss['r']=ss.pop('p0')
            defs[name]={'parameters':['p'],'sites':ss,'root':'r'}
        sites.update(c=['call','f1',['a']],r=['tuple',['c']])
    elif kind=='arity':
        sites={f'x{i}':['local','d.p'] for i in range(n)};sites['r']=['call','f',list(sites)]
        defs['f']={'parameters':[f'p{i}' for i in range(n)],'sites':{'r':['local','f.p0']},'root':'r'}
    defs['d']['sites']=sites
    return json.dumps(d,separators=(',',':')).encode()
panel=[(k,n,0) for k,ns in [('add',[31,32,33,64,65,66,128,20000]),('sub',[31,32,33,64,65,128,20000]),('compare',[31,32,33,64,128,20000]),('compare-unequal',[31,32,33,64,128]),('decimal',[8,9,10,18]),('tuple',[7,8,9,16,32,64,100,200]),('nest',[15,16,17,32]),('depth',[63,64,65,128]),('arity',[3,4,5,8,40]),('add-short',[31,32,33,64,20000])] for n in ns]
rng=random.Random(493)
panel += [(rng.choice(['tuple','add','sub','compare','nest','arity','add-short']), rng.choice([9,16,32,40,64,100,128,200]),i+1) for i in range(1000)]
def dig(p):
    b=p.stdout
    return [p.returncode,len(b),sha(b),b.count(b'\n'),p.stderr.decode(errors='replace')[:170].replace('\n',' ')]
def native(exe,offer):
    rd,wr=os.pipe()
    try:
        env=dict(os.environ,LOOM_M1_READY=str(wr));p=run([exe],exe.parent,12,offer,pass_fds=(wr,),env=env)
        os.close(wr);wr=-1
        ready=os.read(rd,1)
        if ready!=b'R': raise RuntimeError('child readiness '+repr(ready))
        return p
    finally:
        os.close(rd)
        if wr>=0:os.close(wr)
def compile_bundle(raw):
    units,meta=bundle(raw,'production',None,0)
    b=work/'c';b.mkdir(exist_ok=True);shim=work/'shim';shim.mkdir(exist_ok=True)
    for name in ['windows.h','io.h']:shutil.copy(assets/'compiler'/name,shim/name)
    key=sha(b''.join(units[n] for n in sorted(units) if n!='program.c'))
    for name,content in units.items():(b/name).write_bytes(content)
    flags=['gcc','-std=gnu11','-O2','-DA1_DEVELOPMENT=0','-I'+str(shim)]
    if not (b/'runtime.key').exists() or (b/'runtime.key').read_text()!=key:
        for name in units:
            if name.endswith('.c') and name!='program.c':check(flags+['-c',name],b,20)
        (b/'runtime.key').write_text(key)
    check(flags+['program.c',*[n[:-2]+'.o' for n in units if n.endswith('.c') and n!='program.c'],'-o','image'],b,20)
    return b/'image'
if __name__=='__main__':
    start=time.monotonic()
    with open(lock,'a') as f:
        fcntl.flock(f,fcntl.LOCK_EX)
        ref=build_ref()
    with (out/'runs.csv').open('w') as f:
        w=csv.writer(f);w.writerow(['id','kind','size','observer','start_sha','ref_exit','ref_bytes','ref_sha','ref_lines','ref_diag','native_exit','native_bytes','native_sha','native_lines','native_diag','result','seconds'])
        for k,n,v in panel:
            if time.monotonic()-start>330:break
            raw=doc(k,n,v); d=json.loads(raw); key=d['batch']+'/'+d['start'];beg=time.monotonic()
            with open(lock,'a') as l:
                fcntl.flock(l,fcntl.LOCK_EX)
                try:exe=compile_bundle(raw); err=''
                except Exception as e:exe=None;err=str(e)
                for ob in ['ordinary','linked-exact']:
                    r=['','','','','']; c=r.copy(); result=''
                    try:
                        rp=run([ref,key,ob,'program-stdin',len(raw)],ref.parent,12,raw);r=dig(rp)
                    except Exception as e:r[-1]=str(e)
                    if exe:
                        try:
                            _,offer,_=prepare(raw,ob);cp=native(exe,offer);c=dig(cp)
                            result='equal' if r[0]==c[0]==0 and r[1]>0 and rp.stdout==cp.stdout else 'nonagreement'
                        except Exception as e:c[-1]=str(e)
                    else:c[-1]=err
                    w.writerow([key,k,n,ob,sha(raw),*r,*c,result or 'not-completed',round(time.monotonic()-beg,3)]);f.flush()
