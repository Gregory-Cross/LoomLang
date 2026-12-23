"""Ordinary bounded Linux byte and timing comparison, no fault injection."""
import argparse,collections,hashlib,json,pathlib,sys,time,subprocess,re,resource,statistics,itertools
from pathlib import Path as P
import driver
from patches import transform
ARMS=('baseline','clean','literal','macro','clean-literal','clean-macro')
RECIPES={'plain-O0':['-std=c11','-O0','-Wall','-Wextra','-Werror'],
         'project':['-std=c11','-O0','-fno-inline','-fno-lto','-Wall','-Wextra','-Werror']}
FAMILIES=('chain-512','wide-2048','live-64','equal-64','deep-32')
ROW=re.compile(r'[^\t]*:\d+:\d+:(\w+)\t(\d+)\t([\w,]+)')
GEN=re.compile(r'root|definition_\d+|fill')
class GroupEnd(Exception):pass
class BuildError(Exception):pass
class BindingError(Exception):pass
def h(b):return hashlib.sha256(b).hexdigest()
def available(end,min_s=.15):
    r=end-time.monotonic()
    if r<min_s:raise GroupEnd()
    return r
def command(argv,cwd,a,end):
    cap=available(end,.3)-.05;t=time.monotonic()
    try:p=subprocess.run(argv,cwd=cwd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,stdin=subprocess.DEVNULL,timeout=cap)
    except subprocess.TimeoutExpired:
        driver.append(a.work/'BUILD.jsonl',dict(argv=list(map(str,argv)),exit=124,seconds=time.monotonic()-t,reason='scheduler build deadline; incomplete'));raise GroupEnd()
    row=dict(argv=list(map(str,argv)),exit=p.returncode,seconds=time.monotonic()-t,stderr=p.stderr.decode(errors='replace')[-4000:],stdout=p.stdout.decode(errors='replace')[-3000:])
    driver.append(a.work/'BUILD.jsonl',row)
    if p.returncode:raise BuildError(row['stderr'])
def key(raw,phase):
    try:
        d=json.loads(raw)
        if phase=='PEER':return d['batch']+'/'+d['start']
        k=d.get('fixture_key',d['batch']+'/'+d['start']);return k+('/'+d['reading'] if 'reading'in d else '')
    except Exception:return 'x/x'
def terminal(path,m):
    if m.get('cap'):return 'cap:'+m['cap']
    if m.get('exit')!=0:
        s=m.get('stderr','')
        if 'pre-entry faults'in s:return 'tool-refusal:grounds'
        if 'analysis'in s and 'operand'in s:return 'tool-refusal:analysis-operand'
        return 'tool-refusal:exit'+str(m.get('exit'))
    last=None
    with path.open('rb') as f:
        for last in f:pass
    if not last:return 'empty'
    try:j=json.loads(last)
    except Exception:return 'decode-error'
    if j.get('kind')=='pre-entry':return 'pre-entry:'+str(j.get('report',{}).get('category','unknown'))
    p=j.get('projection',{})
    if 'result'in p:return 'return'
    if 'failure'in p:return 'failure'
    if 'stop'in p:
        s=p['stop'];return 'stop:'+str(s.get('axis',s.get('cause','unknown'))) if isinstance(s,dict) else 'stop'
    return j.get('kind','other')
def good(m,native=False):
    return m.get('exit')==0 and not m.get('cap') and not m.get('stderr') and (not native or m.get('ready')=='R')
def case(doc,a):
    raw=doc.read_bytes();rd=h(raw);folder=a.work/'cases'/rd;meta=folder/'case.json'
    if meta.exists():return json.loads(meta.read_bytes()),folder
    folder.mkdir(parents=True,exist_ok=True)
    c=dict(document=rd,offers={})
    try:
        units,m=a.bundle.bundle(raw,'production',None,0)
        hashes={n:h(b) for n,b in units.items()}
        k=h(json.dumps(hashes,sort_keys=True,separators=(',',':')).encode())
        ud=a.work/'units'/k;ud.mkdir(parents=True,exist_ok=True)
        info=ud/'units.json'
        graph=a.bundle.generated(raw)
        if info.exists():
            old=json.loads(info.read_bytes())
            if old['hashes']!=hashes or old['graph']!=graph:raise BindingError('same unit key but graph/hash drift')
        else:
            for n,b in units.items():(ud/n).write_bytes(b)
            driver.dump(info,dict(hashes=hashes,graph=graph,subject=m.get('subject'),program_bytes=len(units['program.c']),entry_cells=m.get('entry_cells')))
        c.update(unit=k,hashes=hashes,graph=graph,subject=m.get('subject'))
        for o in ('ordinary','linked-exact'):
            try:
                _,wire,b=a.emit.prepare(raw,o)
                if b.get('subject')!=m.get('subject'):raise BindingError('offer subject differs from bundle')
                p=folder/(o+'.offer');p.write_bytes(wire);c['offers'][o]=dict(sha256=h(wire),subject=b['subject'])
            except BindingError:raise
            except Exception as e:c['offers'][o]=dict(refusal=str(e)[:1200])
    except BindingError:raise
    except Exception as e:c['emitter_refusal']=str(e)[:2000]
    driver.dump(meta,c)
    return c,folder
def object_for(name,b,headers,flags,a,end,stack=False):
    key=h(b+headers+(' '.join(flags)).encode()+bytes([int(stack)]))
    d=a.work/'objects'/key;d.mkdir(parents=True,exist_ok=True);obj=d/'unit.o'
    if not obj.exists():
        for n,data in a.current_units.items():
            if n==name or n.endswith('.h'):(d/n).write_bytes(b if n==name else data)
        cmd=['gcc',*flags,*(['-fstack-usage'] if stack else []),'-c',name,'-o','unit-tmp.o']
        command(cmd,d,a,end)
        if stack:(d/'unit-tmp.su').replace(d/'unit.su')
        (d/'unit-tmp.o').replace(obj)
    return obj
def guard(doc,c,recipe,a,end):
    if 'emitter_refusal'in c:return dict(accepted=False,phase='emitter',reason=c['emitter_refusal'])
    ud=a.work/'units'/c['unit'];p=ud/(recipe+'-guard.json')
    if p.exists():return json.loads(p.read_bytes())
    units={n:(ud/n).read_bytes() for n in c['hashes']}
    if {n:h(b) for n,b in units.items()}!=c['hashes']:raise BindingError('staged generated unit digest mismatch')
    a.current_units=units
    headers=b''.join(units[n] for n in sorted(units) if n.endswith('.h'))
    flags=RECIPES[recipe]+['-isystem',str(a.includes),'-I','.']
    obj=object_for('program.c',units['program.c'],headers,flags,a,end,stack=True)
    su=(obj.parent/'unit.su').read_text()
    r=dict(unit=c['unit'],recipe=recipe,program_sha256=c['hashes']['program.c'],object_sha256=driver.sha(obj),stack_report=su)
    try:
        frames={}
        for line in su.splitlines():
            m=ROW.fullmatch(line)
            if not m:raise BuildError('GCC stack report line '+line[:180])
            if GEN.fullmatch(m[1]):
                if m[1] in frames or m[3]!='static' or int(m[2])<=0:raise BuildError('nonstatic or duplicate generated frame')
                frames[m[1]]=int(m[2])
        assert set(frames)==set(c['graph'])
        r['frames']=frames
        finished,meta=a.bundle.finish(doc.read_bytes(),'production',None,frames,0)
        if {n:h(b) for n,b in finished.items()}!=c['hashes']:raise BindingError('finish source unit digest mismatch')
        limit=resource.getrlimit(resource.RLIMIT_STACK)[0]
        if limit!=resource.RLIM_INFINITY and meta['B']+meta['stack']['M']>limit:raise BuildError('inherited stack limit below B+margin')
        r.update(accepted=True,B=meta['B'],stack_limit=limit,object=str(obj.relative_to(a.work)),source_subject=meta['subject'])
    except BindingError:raise
    except Exception as e:r.update(accepted=False,phase='frame-guard',reason=str(e)[:1500])
    driver.dump(p,r);driver.append(a.work/'GUARDS.jsonl',r)
    return r
def image(doc,c,arm,recipe,a,end):
    g=guard(doc,c,recipe,a,end)
    if not g['accepted']:return None,g
    ud=a.work/'units'/c['unit'];base={n:(ud/n).read_bytes() for n in c['hashes']}
    if {n:h(b) for n,b in base.items()}!=c['hashes']:raise BindingError('staged image unit digest mismatch')
    units=base.copy();units['m1_records.c']=transform(arm)(base['m1_records.c'])
    if any(units[n]!=base[n] for n in base if n!='m1_records.c'):raise BindingError('unrelated generated unit changed')
    a.current_units=units
    folder=a.work/'images'/c['unit']/recipe;folder.mkdir(parents=True,exist_ok=True)
    exe=folder/(arm+'.exe');bind=folder/(arm+'.json')
    hashes={n:h(b) for n,b in units.items()}
    if exe.exists() and bind.exists():
        b=json.loads(bind.read_bytes())
        if driver.sha(exe)!=b['sha256'] or b['units']!=hashes:raise BindingError('native image binding mismatch')
        return exe,g
    headers=b''.join(units[n] for n in sorted(units) if n.endswith('.h'))
    flags=RECIPES[recipe]+['-isystem',str(a.includes),'-I','.']
    obj=a.work/g['object']
    if driver.sha(obj)!=g['object_sha256']:raise BindingError('program object digest mismatch')
    objects=[str(obj)]
    for n,b in sorted(units.items()):
        if n.endswith('.c') and n!='program.c':objects.append(str(object_for(n,b,headers,flags,a,end)))
    temp=folder/(arm+'.tmp.exe')
    command(['gcc',*objects,'-o',str(temp)],folder,a,end);temp.replace(exe)
    b=dict(unit=c['unit'],recipe=recipe,arm=arm,sha256=driver.sha(exe),units=hashes,program_object=g['object_sha256'])
    driver.dump(bind,b);driver.append(a.work/'IMAGES.jsonl',b);return exe,g
def capture(doc,phase,o,a,end,exe=None,offer=None,label='ref',nominal=5):
    folder=a.work/'capture';folder.mkdir(exist_ok=True)
    out=folder/(label+'.jsonl');err=folder/(label+'.err');cap=min(nominal,available(end,.2)-.05)
    if exe is None:
        raw=doc.read_bytes()
        m=driver.run_child(a.reference,doc,out,err,folder,(key(raw,phase),o,'program-stdin',len(raw)),a.lock,held=True,timeout=cap)
    else:m=driver.run_child(exe,offer,out,err,folder,lock=a.lock,held=True,timeout=cap)
    m.update(terminal=terminal(out,m),stderr_sha256=driver.sha(err),stderr_bytes=err.stat().st_size)
    if m.get('cap')=='TIME' and cap<nominal:raise GroupEnd()
    return m,out,err
def grouped(a,todo,process,log,name):
    done=0;stalls=0
    while done<len(todo):
        if (a.work/'STOP_AFTER_GROUP').exists():break
        before=done
        with driver.lockfile(a.lock):
            start=time.monotonic();end=start+4.6
            while done<len(todo) and time.monotonic()<end-.2:
                item=todo[done]
                try:r=process(item,end)
                except GroupEnd:
                    driver.append(a.work/'SCHEDULER-INCOMPLETE.jsonl',dict(phase=name,item=str(item)[:400],reason='group deadline incomplete; no completed row'));break
                driver.append(log,r);done+=1
                if (a.work/'STOP_AFTER_GROUP').exists():break
            elapsed=time.monotonic()-start
        print(name,'group',done-before,'done',done,'/',len(todo),'active',round(elapsed,3),flush=True)
        stalls=stalls+1 if done==before else 0
        if stalls>=3:print('STOP 3 empty groups, remainder NOT RUN',flush=True);break
    return done
def bench(a):
    log=a.work/'BENCH.jsonl'
    old=[json.loads(l) for l in log.open()] if log.exists() else []
    completed={(r['id'],r['recipe'],r['arm'],r['repeat']) for r in old}
    plan=[]
    # Size-only guard rows, no execution.
    for recipe in RECIPES:
        for fam in ('live-128','equal-128'):
            plan.append((fam,recipe,'size-only',-1))
    for recipe in RECIPES:
        for fam in FAMILIES:
            for i in range(7):
                for arm in ARMS[i%6:]+ARMS[:i%6]:plan.append((fam,recipe,arm,i))
    todo=[x for x in plan if x not in completed]
    def one(item,end):
        fam,recipe,arm,i=item;doc=a.panel/(fam+'.json')
        row=dict(id=fam,recipe=recipe,arm=arm,repeat=i,document=driver.sha(doc))
        c,folder=case(doc,a)
        try:
            if arm=='size-only':
                g=guard(doc,c,recipe,a,end);row['guard']=g;return row
            img,g=image(doc,c,arm,recipe,a,end)
            if img is None:row['refusal']=g;return row
            offer=folder/'ordinary.offer'
            if driver.sha(offer)!=c['offers']['ordinary']['sha256']:raise BindingError('benchmark offer digest mismatch')
            # Exact reference cached per frozen benchmark doc, not timed.
            rdir=a.work/'bench-ref'/fam;rdir.mkdir(parents=True,exist_ok=True)
            rp=rdir/'ref.jsonl';rm=rdir/'ref.json'
            if not rm.exists():
                mr,out,err=capture(doc,'BENCH','ordinary',a,end)
                rp.write_bytes(out.read_bytes());driver.dump(rm,mr)
            mr=json.loads(rm.read_bytes())
            mt,out,err=capture(doc,'BENCH','ordinary',a,end,img,offer,'bench')
            row.update(mt,match=good(mr) and good(mt,True) and driver.files_equal(rp,out),reference=mr['sha256'],image=driver.sha(img),program_object=g['object_sha256'])
        except (GroupEnd,BindingError):raise
        except Exception as e:row['error']=str(e)[:1500]
        return row
    n=grouped(a,todo,one,log,'BENCH');print('benchmark checkpoint',len(completed)+n,'/',len(plan),flush=True)
def choose(a):
    rows=[json.loads(l) for l in (a.work/'BENCH.jsonl').open()]
    grouped_rows=collections.defaultdict(list)
    for r in rows:
        if r['arm']!='size-only':grouped_rows[(r['id'],r['recipe'],r['arm'])].append(r)
    metrics={};criteria=[];passed=True
    for fam in FAMILIES:
        for recipe in RECIPES:
            for arm in ARMS:
                rr=grouped_rows[fam,recipe,arm];goodrows=[r for r in rr if r.get('match')]
                if len(goodrows)!=7:passed=False
                if goodrows:
                    t=[r['seconds'] for r in goodrows];metrics[(fam,recipe,arm)]=(statistics.median(t),max(t)-min(t))
            for x,y in [('macro','literal'),('clean-macro','clean-literal')]:
                try:
                    mx,_=metrics[fam,recipe,x];my,spread=metrics[fam,recipe,y];mb,_=metrics[fam,recipe,'baseline']
                    ok=mx<=my+max(.03*mb,spread)
                    criteria.append(dict(family=fam,recipe=recipe,macro=x,comparison=y,macro_median=mx,comparison_median=my,tolerance=max(.03*mb,spread),within=ok));passed=passed and ok
                except KeyError:passed=False
    selected='macro' if passed else 'literal'
    driver.dump(a.work/'DECISION.json',dict(selected=selected,criteria=criteria,all_benchmark_exact=all(len(g)==7 and all(r.get('match') for r in g) for g in grouped_rows.values()),rule='frozen median tolerance max(3% baseline, comparator range), exact all seven'))
    print('selected',selected,flush=True)
def documents(a,phase):
    if phase=='DRAW':return sorted(a.panel.glob('D*.json'))
    if phase=='PEER':
        return sorted(a.peer.glob('*.json'))
    eddir=a.source/'compiler/m2/editions'/phase
    ds=[]
    for p in eddir.rglob('*.json'):
        try:j=json.loads(p.read_bytes())
        except Exception:continue
        if isinstance(j,dict) and 'program'in j:ds.append(p)
    return sorted(ds)
def gate(a,phase):
    docs=documents(a,phase);expected={'DRAW':2000,'PEER':132,'E3':200,'E2':22,'E1':5}[phase];assert len(docs)==expected,(phase,len(docs))
    selected=json.loads((a.work/'DECISION.json').read_bytes())['selected']
    arms=ARMS if phase!='DRAW' else ('baseline','clean',selected,'clean-'+selected)
    log=a.work/(phase+'.jsonl');prev=[json.loads(l) for l in log.open()] if log.exists() else []
    done={(r['id'],r['observer']) for r in prev};assert len(done)==len(prev)
    # IDs include relative path to avoid names that repeat across directories.
    plan=[(str(doc),o) for doc in docs for o in ('ordinary','linked-exact')]
    todo=[x for x in plan if x not in done]
    def one(item,end):
        path,o=item;doc=P(path);c,folder=case(doc,a);row=dict(id=path,tag=doc.stem,phase=phase,observer=o,document=driver.sha(doc),native={})
        imgs={};errs={}
        for arm in arms:
            if 'emitter_refusal'in c:errs[arm]=dict(phase='emitter',reason=c['emitter_refusal']);continue
            if 'refusal'in c['offers'].get(o,{}):errs[arm]=dict(phase='offer',reason=c['offers'][o]['refusal']);continue
            try:
                img,g=image(doc,c,arm,'project',a,end)
                if img is None:errs[arm]=g
                else:imgs[arm]=img
            except (GroupEnd,BindingError):raise
            except Exception as e:errs[arm]=dict(phase='build',reason=str(e)[:1500])
        mr,rf,re=capture(doc,phase,o,a,end,nominal=1.5 if phase=='DRAW' else 5)
        row['reference']=mr;outputs={}
        for arm in arms:
            if arm in errs:row['native'][arm]={'refusal':errs[arm]};continue
            offer=folder/(o+'.offer')
            if driver.sha(offer)!=c['offers'][o]['sha256']:raise BindingError('offer digest mismatch')
            mt,out,err=capture(doc,phase,o,a,end,imgs[arm],offer,arm,nominal=1.5 if phase=='DRAW' else 5)
            mt.update(reference_exact=good(mr) and good(mt,True) and driver.files_equal(rf,out),image=driver.sha(imgs[arm]),offer=driver.sha(offer))
            row['native'][arm]=mt;outputs[arm]=(out,err)
        b=row['native']['baseline']
        for arm,n in row['native'].items():
            if arm=='baseline':continue
            if arm in outputs and 'baseline'in outputs:
                bo,be=outputs['baseline'];p,e=outputs[arm]
                n['baseline_bytes_equal']=driver.files_equal(bo,p)
                n['baseline_stderr_equal']=driver.files_equal(be,e)
                n['baseline_state_equal']=n['baseline_bytes_equal'] and n['baseline_stderr_equal'] and all(n.get(k)==b.get(k) for k in ('exit','cap','ready','terminal'))
            elif 'refusal'in n and 'refusal'in b:
                n['same_refusal']=n['refusal'].get('phase')==b['refusal'].get('phase') and n['refusal'].get('reason')==b['refusal'].get('reason')
        return row
    n=grouped(a,todo,one,log,phase);print('gate checkpoint',phase,len(done)+n,'/',len(plan),flush=True)
def main():
    ap=argparse.ArgumentParser()
    for x in ('source','panel','peer','reference','work','includes','lock'):ap.add_argument('--'+x,type=P,required=True)
    ap.add_argument('phase',choices=['BENCH','CHOOSE','PEER','E3','E2','E1','DRAW'])
    a=ap.parse_args()
    for k in ('source','panel','peer','reference','work','includes','lock'):setattr(a,k,getattr(a,k).resolve())
    a.work.mkdir(exist_ok=True);a.bundle,a.emit=driver.source_modules(a.source)
    if a.phase=='BENCH':bench(a)
    elif a.phase=='CHOOSE':choose(a)
    else:gate(a,a.phase)
if __name__=='__main__':main()
