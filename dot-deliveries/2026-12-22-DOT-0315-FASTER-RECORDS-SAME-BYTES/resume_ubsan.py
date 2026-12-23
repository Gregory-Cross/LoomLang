"""Safe ordinary UBSan replay, exact source and output comparison; no faults."""
import argparse,time,subprocess,os,json,hashlib,sys,collections
from pathlib import Path as P
import driver
from patches import transform
from run_study import ref_run,native_run,good
class GroupEnd(Exception):pass
class BuildError(Exception):pass
class BindingError(Exception):pass
def now():return time.monotonic()
def available(end,min_s=.15):
    r=end-now()
    if r<min_s:raise GroupEnd()
    return r
def command(argv,cwd,a,end):
    cap=available(end,.3)-.05
    t=now()
    try:p=subprocess.run(argv,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=cap)
    except subprocess.TimeoutExpired:
        driver.append(a.buildlog,dict(argv=[str(x) for x in argv],exit=124,seconds=now()-t,reason='scheduler group cap; incomplete'))
        raise GroupEnd()
    row=dict(argv=[str(x) for x in argv],exit=p.returncode,seconds=now()-t,stdout=p.stdout.decode(errors='replace')[-4096:],stderr=p.stderr.decode(errors='replace')[-8192:])
    driver.append(a.buildlog,row)
    if p.returncode:raise BuildError(row['stderr'])
def bound_image(doc,arm,a,end):
    raw=doc.read_bytes()
    units,_=a.bundle.bundle(raw,'production',None,0)
    h=hashlib.sha256()
    for n,b in sorted(units.items()):h.update(n.encode()+b'\x00'+len(b).to_bytes(8,'big')+b)
    h.update(arm.encode())
    k=h.hexdigest();wd=a.work/'images'/k;output=wd/'image'
    dest=output/(arm+'.exe');binding=output/(arm+'.json')
    if dest.exists() and binding.exists():
        b=json.loads(binding.read_bytes())
        if driver.sha(dest)==b['program']:return dest
        raise BindingError('cached image digest mismatch')
    if arm!='baseline':units['m1_records.c']=transform('combined' if arm=='ubsan-combined' else arm)(units['m1_records.c'])
    headers=b''.join(units[n] for n in sorted(units) if n.endswith('.h'))
    cache=a.work/'images'/'object-cache';cache.mkdir(parents=True,exist_ok=True)
    flags=driver.FLAGS+['-fsanitize=undefined','-fno-sanitize-recover=all','-isystem',str(a.includes)]
    objects=[]
    for name,b in sorted(units.items()):
        if not name.endswith('.c'):continue
        key=hashlib.sha256(b+headers+(' '.join(flags)).encode()).hexdigest()[:32]
        fold=cache/key;fold.mkdir(exist_ok=True);obj=fold/'unit.o'
        if not obj.exists():
            for n,v in units.items():
                if n==name or n.endswith('.h'):(fold/n).write_bytes(v)
            temp=fold/'unit-group.tmp.o'
            command(['gcc',*flags,'-c',name,'-o',temp.name],fold,a,end)
            temp.replace(obj)
        objects.append(str(obj))
    output.mkdir(parents=True,exist_ok=True)
    temp=output/(arm+'-group.tmp.exe')
    command(['gcc','-fsanitize=undefined','-fno-sanitize-recover=all',*objects,'-o',str(temp)],output,a,end)
    temp.replace(dest)
    _,offer,b=a.emit.prepare(raw,'ordinary')
    (output/(arm+'.offer')).write_bytes(offer)
    driver.dump(binding,dict(program=driver.sha(dest),wire=driver.sha(output/(arm+'.offer')),sources={n:hashlib.sha256(v).hexdigest() for n,v in units.items()},subject=b,flags=flags))
    return dest
def execute(doc,o,a,end,phase):
    # Build and execute all comparable arms with the same original sources,
    # tool flags, observer and byte comparator. Partial group attempts remain
    # separate logs, never reported as a completed measurement.
    imgs={};errs={}
    for arm in ('ubsan-combined',):
        try:imgs[arm]=bound_image(doc,arm,a,end)
        except (GroupEnd,BindingError):raise
        except Exception as e:errs[arm]=str(e)[-1800:]
    row=dict(phase=phase,id=doc.stem,document=driver.sha(doc),observer=o,native={})
    c=a.work/'gate-tmp';c.mkdir(exist_ok=True)
    nominal=1.5 if phase=='UBSAN-DRAW' else 5
    def budget():
        return min(nominal,available(end,.2)-.05)
    def checkcap(m,cap):
        if m.get('cap')=='TIME' and cap<nominal:
            driver.append(a.work/'SCHEDULER-INCOMPLETE.jsonl',dict(id=doc.stem,phase=phase,observer=o,partial=row,reason='shortened group timeout, no completed row'))
            raise GroupEnd()
    cap=budget();rf,r=ref_run(doc,o,a,c,held=True,timeout=cap);row['reference']=r
    checkcap(r,cap)
    for arm in ('ubsan-combined',):
        if arm in errs:row['native'][arm]=dict(emitter_or_build_refusal=errs[arm]);continue
        try:
            cap=budget();_,m=native_run(doc,o,arm,imgs[arm],rf,a,c,held=True,timeout=cap)
            row['native'][arm]=m;checkcap(m,cap)
        except GroupEnd:raise
        except Exception as e:row['native'][arm]=dict(error=str(e)[-1000:])
    base=row['native'].get('baseline',{});combined=row['native'].get('combined',{})
    row['baseline_combined_agree']=good(base,True) and good(combined,True) and base.get('sha256')==combined.get('sha256')
    return row
def main():
    p=argparse.ArgumentParser()
    for x in ('source','panel','reference','work','includes','lock'):p.add_argument('--'+x,type=P,required=True)
    p.add_argument('phase',choices=['UBSAN','UBSAN-DRAW'])
    a=p.parse_args()
    for k in ('source','panel','reference','work','includes','lock'):setattr(a,k,getattr(a,k).resolve())
    a.buildlog=a.work/'GROUPED-BUILD.jsonl';a.bundle,a.emit=driver.source_modules(a.source)
    docs=sorted([p for p in (a.source/'compiler/m2/editions/E3').rglob('*.json') if 'program' in json.loads(p.read_bytes())]) if a.phase=='UBSAN' else sorted(a.panel.glob('D*.json'))
    planned=[(d,o) for d in docs for o in ('ordinary','linked-exact')]
    log=a.work/(a.phase+'.jsonl')
    prev=[json.loads(l) for l in log.read_text().splitlines()] if log.exists() else []
    done={(r['id'],r['observer']) for r in prev}
    assert len(done)==len(prev) and done<=set((d.stem,o) for d,o in planned)
    todo=[(d,o) for d,o in planned if (d.stem,o) not in done]
    print('resume',a.phase,'complete',len(done),'todo',len(todo),flush=True)
    i=0;no_progress=0
    while i<len(todo):
        if (a.work/'STOP_AFTER_GROUP').exists():break
        old_i=i
        with driver.lockfile(a.lock):
            begin=now();end=begin+4.6
            while i<len(todo) and now()<end-.2:
                d,o=todo[i]
                try:row=execute(d,o,a,end,a.phase)
                except GroupEnd:
                    driver.append(a.work/'SCHEDULER-INCOMPLETE.jsonl',dict(id=d.stem,phase=a.phase,observer=o,reason='group deadline; observer not yet completed'))
                    break
                driver.append(log,row);i+=1
                if (a.work/'STOP_AFTER_GROUP').exists():break
            elapsed=now()-begin
        print(a.phase,'group added',i-old_i,'done',len(done)+i,'active',round(elapsed,3),flush=True)
        # Repeated compiler/group exhaustion is a bounded stop, not an infinite retry.
        no_progress=no_progress+1 if i==old_i else 0
        if no_progress>=3:
            print('STOP after three groups without completed row; exact remainder missing',flush=True);break
    print('checkpoint',a.phase,len(done)+i,'/',len(planned),flush=True)
if __name__=='__main__':main()
