"""Build only measured-frame-admitted production images; repeat actual object .su."""
from pathlib import Path as P
import sys,json,hashlib,time,resource
from measure import FLAGS,parse_su,command,locked,append,digest,GEN
def hashbytes(b):return hashlib.sha256(b).hexdigest()
class GroupEnd(Exception):pass
class Refuse(Exception):pass
def run(argv,cwd,end,log):
    r=command(argv,cwd,end,log)
    if r is None:raise GroupEnd()
    if r['exit']:raise Refuse(r['stderr'] or str(r['exit']))
    return r
def build(v,r,d,work,inc,end,log):
    m=json.loads((d/'finish.json').read_text())
    target=d/'image.exe'
    if target.exists() and (d/'native-binding.json').exists():
        b=json.loads((d/'native-binding.json').read_text())
        if digest(target)!=b['sha256']:raise Refuse('existing executable binding mismatch')
        return b
    if m['B']+m['S_fill']+m['stack']['M']>resource.getrlimit(resource.RLIMIT_STACK)[0]!=resource.RLIM_INFINITY:
        raise Refuse('Linux inherited stack limit below measured B plus provisional margin')
    cache=work/('cache-'+v);cache.mkdir(exist_ok=True)
    units={n:(d/n).read_bytes() for n in m['sources']}
    assert all(hashbytes(b)==m['sources'][n] for n,b in units.items())
    headers=b''.join(units[n] for n in sorted(units) if n.endswith('.h'))
    flags=FLAGS+['-isystem',str(inc),'-I','.','-fstack-usage']
    objects=[];runtime_reports={}
    for n,b in sorted(units.items()):
        if not n.endswith('.c') or n=='program.c':continue
        key=hashbytes(b+headers+(' '.join(flags)).encode());folder=cache/key;folder.mkdir(exist_ok=True)
        obj=folder/'unit.o';su=folder/'unit.su'
        if not obj.exists():
            for x,c in units.items():
                if x==n or x.endswith('.h'):(folder/x).write_bytes(c)
            run(['gcc',*flags,'-c',n,'-o','unit.tmp.o'],folder,end,log)
            (folder/'unit.tmp.su').replace(su);(folder/'unit.tmp.o').replace(obj)
        runtime_reports[n]=dict(sha256=digest(su),rows=parse_su(su.read_text()))
        objects.append(str(obj))
    pobj=d/'program-born.o';psu=d/'program-born.su'
    if not pobj.exists():
        run(['gcc',*flags,'-c','program.c','-o','program-born.tmp.o'],d,end,log)
        (d/'program-born.tmp.su').replace(psu);(d/'program-born.tmp.o').replace(pobj)
    actual=parse_su(psu.read_text())
    actual_gen={k:v['bytes'] for k,v in actual.items() if GEN.fullmatch(k) and v['kind']=='static'}
    if actual_gen!=m['frames']:
        raise Refuse('actual program.o measured frames differ from admitted sizing-only frame vector: '+json.dumps(actual_gen))
    run(['gcc',*objects,str(pobj),'-o','image.tmp.exe'],d,end,log)
    (d/'image.tmp.exe').replace(target)
    result=dict(sha256=digest(target),stack_frames=actual_gen,program_object_su_sha256=digest(psu),runtime_reports=runtime_reports,B=m['B'],margin=m['stack']['M'],stack_limit=resource.getrlimit(resource.RLIMIT_STACK)[0])
    (d/'native-binding.json').write_text(json.dumps(result,separators=(',',':'))+'\n')
    return result
def dedicated_object(v,r,d,work,inc,end,log):
    m=json.loads((d/'finish.json').read_text())
    assert v=='new' and r['size']==1000 and r['accepted']
    assert digest(d/'program.c')==m['sources']['program.c']
    flags=FLAGS+['-isystem',str(inc),'-I','.','-fstack-usage']
    run(['gcc',*flags,'-c','program.c','-o','program-born.tmp.o'],d,end,log)
    psu=d/'program-born.tmp.su'
    actual={k:x['bytes'] for k,x in parse_su(psu.read_text()).items() if GEN.fullmatch(k) and x['kind']=='static'}
    if actual!=m['frames']:raise Refuse('dedicated actual object stack differs from admitted sizing frame vector')
    psu.replace(d/'program-born.su');(d/'program-born.tmp.o').replace(d/'program-born.o')
    append(work/'DEDICATED-OBJECT.jsonl',dict(version=v,design=r['design'],actual_frames=actual,object_sha256=digest(d/'program-born.o'),su_sha256=digest(d/'program-born.su')))

def main():
    work,inc,lock=map(lambda x:P(x).resolve(),sys.argv[1:])
    todo=[]
    for v in ('old','new'):
        for r in map(json.loads,(work/('FINISH-'+v+'.jsonl')).read_text().splitlines()):
            if r.get('accepted'):todo.append((v,r,work/('emitted-'+v)/r['design']))
    out=work/'BUILD-RESULTS.jsonl';log=work/'BUILD-COMMANDS.jsonl'
    done={(r['version'],r['design']) for r in map(json.loads,out.read_text().splitlines())} if out.exists() else set()
    todo=[x for x in todo if (x[0],x[1]['design']) not in done]
    i=0;stalls=0
    while i<len(todo):
        if (work/'STOP_AFTER_GROUP').exists():break
        before=i
        v0,r0,d0=todo[i]
        if v0=='new' and r0['size']==1000 and not (d0/'program-born.o').exists():
            with locked(lock):
                begin=time.monotonic()
                try:dedicated_object(v0,r0,d0,work,inc,begin+30.0,log)
                except GroupEnd:
                    append(out,dict(version=v0,design=r0['design'],family=r0['family'],size=r0['size'],built=False,reason='dedicated object compile 30s timeout; NOT RUN'));i+=1
                except Exception as e:
                    append(out,dict(version=v0,design=r0['design'],family=r0['family'],size=r0['size'],built=False,reason=str(e)[:2000]));i+=1
            print('dedicated object batch active',round(time.monotonic()-begin,3),flush=True)
            if i!=before:continue
        with locked(lock):
            begin=time.monotonic();end=begin+4.6
            while i<len(todo) and time.monotonic()<end-.3:
                v,r,d=todo[i]
                if v=='new' and r['size']==1000 and not (d/'program-born.o').exists():break
                row=dict(version=v,design=r['design'],family=r['family'],size=r['size'])
                try:
                    b=build(v,r,d,work,inc,end,log);row.update(built=True,**{k:v for k,v in b.items() if k!='runtime_reports'})
                except GroupEnd:break
                except Exception as e:row.update(built=False,reason=str(e)[:2000])
                append(out,row);i+=1
                if (work/'STOP_AFTER_GROUP').exists():break
            elapsed=time.monotonic()-begin
        print('build group',i-before,'done',i,'/',len(todo),'active',round(elapsed,3),flush=True)
        stalls=stalls+1 if i==before else 0
        if stalls>=3:
            print('STOP: three empty groups; remaining images NOT BUILT',flush=True);break
    print('build completed',len(done)+i,'/',len(done)+len(todo),flush=True)
if __name__=='__main__':main()
