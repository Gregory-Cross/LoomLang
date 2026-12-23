"""Bounded ordinary Linux replay, actual public outputs only."""
from pathlib import Path as P
import argparse,hashlib,json,statistics,itertools,sys,os,contextlib,time
import driver
from patches import transform
from benchgen import SIZES
def digest(b):return hashlib.sha256(b).hexdigest()
def compact(d):return json.dumps(d,ensure_ascii=False,separators=(',',':'))
def key(d):
    return d.get('fixture_key',d['batch']+'/'+d['start'])+('/'+d['reading'] if 'reading' in d else '')
def good(m,native=False):
    return m.get('exit')==0 and not m.get('cap') and not m.get('stderr') and (not native or m.get('ready')=='R')
def public_end(p,status):
    if status.get('cap'):return 'cap'
    if status.get('exit')!=0:return 'tool-exit:'+str(status.get('exit'))
    last=None
    with p.open('rb') as f:
        for last in f:pass
    if not last:return 'empty'
    j=json.loads(last)
    if j.get('kind')=='pre-entry':return 'pre-entry'
    if j.get('kind')!='public-projection':return 'other:'+str(j.get('kind'))
    pr=j.get('projection',{})
    return 'return' if 'result' in pr else 'stop' if 'stop' in pr else 'failure' if 'failure' in pr else 'other-projection'
def image(doc,arm,a):
    raw=doc.read_bytes()
    units,_=a.bundle.bundle(raw,'production',None,0)
    h=hashlib.sha256()
    for n,b in sorted(units.items()):h.update(n.encode()+b'\x00'+len(b).to_bytes(8,'big')+b)
    h.update(arm.encode())
    k=h.hexdigest()
    wd=a.work/'images'/k;dst=wd/'image'/(arm+'.exe')
    if not dst.exists():
        wd.mkdir(parents=True,exist_ok=True)
        patch=None if arm=='baseline' else ('m1_records.c',transform('combined' if arm=='ubsan-combined' else arm))
        old=driver.FLAGS[:]
        if arm=='ubsan-combined':driver.FLAGS.extend(['-fsanitize=undefined','-fno-sanitize-recover=all'])
        # Driver's link step normally only forwards -pg. UBSan requires
        # the sanitizer library; for this arm use explicit wrapper below.
        try:
            if arm=='ubsan-combined':
                build0=driver.build_cmd
                def build(args,*pos,**kwargs):
                    if args[0]=='gcc' and '-c' not in args:args=args[:1]+['-fsanitize=undefined','-fno-sanitize-recover=all']+args[1:]
                    return build0(args,*pos,**kwargs)
                driver.build_cmd=build
            dst,_=driver.make_image(raw,arm,a.source,wd,a.includes,a.lock,a.buildlog,patch)
        finally:
            driver.FLAGS[:]=old
            if arm=='ubsan-combined':driver.build_cmd=build0
    return dst
def ref_run(doc,observer,a,directory,held=False,timeout=5):
    raw=doc.read_bytes();d=json.loads(raw)
    out=directory/('ref-'+observer+'.jsonl')
    met=driver.run_child(a.reference,doc,out,directory/'ref.err',directory,(key(d),observer,'program-stdin',len(raw)),a.lock,held=held,timeout=timeout)
    try:met['terminal']=public_end(out,met)
    except Exception as e:met['terminal']='decode-error:'+str(e)[:400]
    return out,met
def native_run(doc,observer,arm,img,ref,a,directory,repeat=None,held=False,timeout=5):
    of=directory/(arm+'-'+observer+'.offer')
    of.write_bytes(a.emit.prepare(doc.read_bytes(),observer)[1])
    out=directory/(arm+'-'+observer+'.jsonl')
    met=driver.run_child(img,of,out,directory/'native.err',directory,lock=a.lock,held=held,timeout=timeout)
    met.update(image=driver.sha(img),offer=driver.sha(of),match=good(met,True) and driver.files_equal(ref,out),arm=arm,repeat=repeat)
    try:met['terminal']=public_end(out,met)
    except Exception as e:met['terminal']='decode-error:'+str(e)[:400]
    return out,met
def bench(a):
    arms=['baseline','clean','literal','balance','combined']
    for f,s in SIZES.items():
        doc=a.panel/f'{f}-{s[-1]}.json';d=a.work/'bench'/doc.stem;d.mkdir(parents=True,exist_ok=True)
        ref,r=ref_run(doc,'ordinary',a,d)
        driver.append(a.work/'REFERENCES.jsonl',dict(id=doc.stem,**r))
        imgs={}
        for arm in arms:
            try:imgs[arm]=image(doc,arm,a)
            except Exception as e:driver.append(a.work/'BENCH.jsonl',dict(id=doc.stem,arm=arm,error=str(e)[-2000:]))
        for i in range(7):
            for arm in arms[i%5:]+arms[:i%5]:
                if arm not in imgs:continue
                try:
                    out,m=native_run(doc,'ordinary',arm,imgs[arm],ref,a,d,i)
                    m.update(id=doc.stem,reference_good=good(r),reference_sha256=r.get('sha256'))
                    driver.append(a.work/'BENCH.jsonl',m)
                except Exception as e:driver.append(a.work/'BENCH.jsonl',dict(id=doc.stem,arm=arm,repeat=i,error=str(e)[-2000:]))
        print('BENCH',doc.stem,flush=True)
def gate(a,docs,phase,arms):
    outlog=a.work/(phase+'.jsonl')
    for i,doc in enumerate(docs):
        d=a.work/'gate-tmp';d.mkdir(exist_ok=True)
        imgs={};errs={}
        for arm in arms:
            try:imgs[arm]=image(doc,arm,a)
            except Exception as e:errs[arm]=str(e)[-1800:]
        for o in ('ordinary','linked-exact'):
            row=dict(phase=phase,id=doc.stem,document=driver.sha(doc),observer=o)
            try:
                # Scheduling-only amendment: small drawn documents get a
                # single lock for the 3 planned children. Cap 1.5s each.
                grouped=phase=='DRAW'
                with (driver.lockfile(a.lock) if grouped else contextlib.nullcontext()):
                    start=time.monotonic()
                    ref,r=ref_run(doc,o,a,d,held=grouped,timeout=1.5 if grouped else 5)
                    row['reference']=r;row['native']={}
                    for arm in arms:
                        if arm in errs:row['native'][arm]=dict(emitter_or_build_refusal=errs[arm]);continue
                        if grouped and time.monotonic()-start>3.4:
                            row['native'][arm]=dict(error='batch budget elapsed; NOT RUN');continue
                        try:
                            _,m=native_run(doc,o,arm,imgs[arm],ref,a,d,held=grouped,timeout=1.5 if grouped else 5)
                            row['native'][arm]=m
                        except Exception as e:row['native'][arm]=dict(error=str(e)[-1000:])
                base=row['native'].get('baseline',{});combined=row['native'].get('combined',{})
                row['baseline_combined_agree']=good(base,True) and good(combined,True) and base.get('sha256')==combined.get('sha256')
            except Exception as e:row['error']=str(e)[-1000:]
            driver.append(outlog,row)
        if i%20==0:print(phase,i+1,'/',len(docs),doc.stem,flush=True)
def main():
    p=argparse.ArgumentParser()
    for x in ('source','panel','reference','work','includes','lock'):p.add_argument('--'+x,type=P,required=True)
    p.add_argument('phase',choices=['bench','e3','draw','ubsan'])
    a=p.parse_args()
    for k in ('source','panel','reference','work','includes','lock'):setattr(a,k,getattr(a,k).resolve())
    a.work.mkdir(exist_ok=True)
    a.buildlog=a.work/'BUILD.jsonl';a.bundle,a.emit=driver.source_modules(a.source)
    e3=a.source/'compiler/m2/editions/E3'
    docs=sorted(p for p in e3.rglob('*.json') if 'program' in json.loads(p.read_bytes()))
    assert len(docs)==200
    if a.phase=='bench':bench(a)
    elif a.phase=='e3':gate(a,docs,'E3',['baseline','combined'])
    elif a.phase=='draw':
        # The root approved concurrent independent native lock users; a
        # separate scratch DRAW worker may already be executing this phase.
        if (a.work/'DRAW-DELEGATED').exists():print('DRAW delegated to isolated scratch; no duplicate replay',flush=True)
        else:gate(a,sorted(a.panel.glob('D*.json')),'DRAW',['baseline','combined'])
    else:gate(a,docs,'UBSAN',['ubsan-combined'])
if __name__=='__main__':main()
