"""Supplementary wall-time instrumentation of ordinary largest panel starts."""
import argparse,pathlib,sys,json,hashlib,subprocess,fcntl,time,collections
from driver import FLAGS,source_modules,build_cmd,run_child,files_equal,append,sha
from benchgen import SIZES
from patches import transform
P=pathlib.Path
def build(d,p,a):
    bundle,emit=source_modules(a.root)
    units,meta=bundle.bundle(d.read_bytes(),'production',None,0)
    units['m1_records.c']=transform('combined')(units['m1_records.c'])
    cache=a.work/'function-objects';cache.mkdir(exist_ok=True)
    headers=b''.join(units[k] for k in sorted(units) if k.endswith('.h'))
    flags=FLAGS+['-isystem',str(a.includes),'-finstrument-functions','-fno-pie','-g']
    objects=[];group=None;begun=0.0
    def acquire():
        nonlocal group,begun
        if group is None or time.monotonic()-begun>=5:
            if group is not None:group.close()
            group=open(a.lock,'a');fcntl.flock(group,fcntl.LOCK_EX);begun=time.monotonic()
    try:
        for n,b in sorted(units.items()):
            if not n.endswith('.c'):continue
            k=hashlib.sha256(b+headers+str(flags).encode()).hexdigest()[:32]
            f=cache/k;f.mkdir(exist_ok=True);o=f/'unit.o'
            if not o.exists():
                for h,x in units.items():
                    if h==n or h.endswith('.h'):(f/h).write_bytes(x)
                acquire();build_cmd(['gcc',*flags,'-c',n,'-o','unit.o'],a.buildlog,a.lock,f,held=True)
            objects.append(str(o))
        hooks=cache/'hooks';hooks.mkdir(exist_ok=True)
        hook_source=P(__file__).resolve().parent/'function-profiler.c'
        hookobj=hooks/'hook.o'
        if not hookobj.exists():
            (hooks/'hook.c').write_bytes(hook_source.read_bytes())
            acquire();build_cmd(['gcc','-std=c11','-O2','-Wall','-Wextra','-Werror','-fno-pie','-c','hook.c','-o','hook.o'],a.buildlog,a.lock,hooks,held=True)
        dst=p/'function';dst.mkdir(exist_ok=True)
        img=dst/'image.exe'
        acquire();build_cmd(['gcc','-no-pie',*objects,str(hookobj),'-o',str(img)],a.buildlog,a.lock,dst,held=True)
    finally:
        if group is not None:group.close()
    offer=dst/'offer.json';offer.write_bytes(emit.prepare(d.read_bytes(),'ordinary')[1])
    return dst,img,offer
def parse(dst,img,sink):
    raw=(dst/'function-times.tsv').read_text().splitlines()
    h=raw[0].split('\t');health=h[1]=='0' and h[3]=='0'
    rows=[x.split('\t') for x in raw[1:]];den=sum(int(x[2]) for x in rows)
    # Resolve exact names and generated source line with the local debug symbol
    # map. Published rows contain basenames, not virtual function addresses.
    addr=''.join('0x'+r[0]+'\n' for r in rows)
    sym=subprocess.run(['addr2line','-f','-e',str(img)],input=addr,text=True,capture_output=True,timeout=15)
    ids=sym.stdout.splitlines();assert len(ids)==2*len(rows)
    result=[]
    for i,(_,calls,selfns,incns) in enumerate(rows):
        f=ids[2*i];location=ids[2*i+1].split('/')[-1]
        result.append(dict(function=f,generated_source=location,calls=int(calls),self_ns=int(selfns),inclusive_ns=int(incns),share_pct=100*int(selfns)/den if den else None))
    result.sort(key=lambda r:r['self_ns'],reverse=True)
    out=dst/f'function-{sink}.json'
    out.write_text(json.dumps(dict(healthy=health,raw_sha256=sha(dst/'function-times.tsv'),max_depth=int(h[5]),sum_measured_self_ns=den,functions=result),indent=2)+'\n')
    return health,den,out
def main():
    ap=argparse.ArgumentParser()
    for x in ('root','panel','work','includes'):ap.add_argument('--'+x,type=P,required=True)
    ap.add_argument('--lock',required=True)
    a=ap.parse_args()
    for x in ('root','panel','work','includes'):setattr(a,x,getattr(a,x).resolve())
    a.lock=str(P(a.lock).resolve());a.buildlog=a.work/'BUILD.jsonl'
    for f,s in SIZES.items():
        d=a.panel/f'{f}-{s[-1]}.json';p=a.work/d.stem
        try:dst,img,offer=build(d,p,a)
        except Exception as e:append(a.work/'FUNCTION-TIMES.jsonl',dict(id=d.stem,health=False,error=str(e)[-2000:]));continue
        for sink in ('file',):
            tfile=dst/'function-times.tsv'
            if tfile.exists():tfile.unlink() # own temporary only, not user data
            out=dst/'capture.jsonl' if sink=='file' else P('/dev/null')
            met=run_child(img,offer,out,dst/'err',dst,lock=a.lock,timeout=5)
            equal=files_equal(out,a.work/'bench'/d.stem/'ref-ordinary.jsonl') if sink=='file' and met['exit']==0 else None
            healthy=met['exit']==0 and not met['stderr'] and met['ready']=='R' and not met['cap'] and (equal if sink=='file' else True)
            try:
                health,den,profile=parse(dst,img,sink)
                met.update(hook_health=health,sum_measured_self_ns=den,profile_sha=sha(profile))
                healthy=healthy and health
            except Exception as e:
                met['profile_error']=str(e);healthy=False
            met.update(id=d.stem,sink=sink,agree=equal,healthy=healthy)
            append(a.work/'FUNCTION-TIMES.jsonl',met)
            print('FUNCTION',d.stem,sink,healthy,round(met['seconds'],4),flush=True)
if __name__=='__main__':main()
