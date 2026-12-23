"""Independent tenth-sample replay: transport only uses bank.raw, no author parser.
Must be launched after patched ledger is complete. Each invocation reads fixed selection.
"""
from pathlib import Path
import argparse, collections, hashlib, json, os, resource, subprocess, tempfile, time, fcntl, sys
HERE=Path(__file__).resolve().parent
Q=HERE.parent
D=Q/'delivery'
EXE=Q/'patched-build/evaluator'
LOCK=Q.parent/'loom-workshop-r5/build.lock'
CAP=128*1024*1024
SHA=lambda s:hashlib.sha256(s).hexdigest()
def digest(p):return SHA(p.read_bytes())
def read(p):return json.loads(p.read_bytes())
def rows(mask):
    for path in sorted(D.glob(mask)):
        for ln in path.read_bytes().splitlines():yield json.loads(ln)
def key(x):return (x['card'],x['kind'],x['key'],x['observer'])
def bind():
    counts=collections.Counter()
    for x in read(Q/'public-inputs.json')['files']:
        path=Q/'inputs'/x['path']
        # All reference subtree may be staged outside inputs, and not needed for reader.
        if not path.is_file():
            if x['path'].startswith('reference/ocaml/'):counts['not-used-reference-subtree']+=1;continue
            raise AssertionError(('missing',x['path']))
        assert digest(path)==x['sha256'],x['path']
        counts['checked']+=1
    assert digest(D/'REVIEW-RULE.md')=='37d199b705c9c077418340ebbd6759e6f94300126cb1210ae0ec7420eba2b76f'
    assert digest(EXE)==(D/'PATCHED-EXECUTABLE.sha256').read_text().split()[0]
    for line in (D/'FREEZE.sha256').read_text().splitlines():
        h,fn=line.split(maxsplit=1);p=D/fn.strip('* ')
        if p.is_file():assert digest(p)==h,p
    print('bind',dict(counts),'exe',digest(EXE),'transport-bank',digest(D/'bank.py'))
def freeze_selection():
    plan={key(r):r for r in rows('PLAN-*.jsonl')}
    a=list(rows('PATCHED-RUNS-*.jsonl')); assert len(a)==len(set(map(key,a)))
    hist=[{'file':p.name,'sha256':digest(p),'bytes':p.stat().st_size} for p in sorted(D.glob('PATCHED-RUNS-*.jsonl'))]
    complete=sorted([r for r in a if r['outcome']=='return' and r['exit']==0 and r['incomplete'] is None],key=key)
    selected=[]
    for i,r in enumerate(complete[::10]):
        p=plan[key(r)];assert p['sha256']==r['doc_sha']
        # Explicitly separate frozen identities from expected captured output.
        selected.append({'index':10*i,'plan':p,'author':r})
    f=HERE/'selection.json'
    assert not f.exists()
    s={'n_plan':len(plan),'n_ledger':len(a),'n_complete':len(complete),'outcomes':dict(collections.Counter(x['outcome'] for x in a)),'history':hist,'sample':selected}
    f.write_text(json.dumps(s,ensure_ascii=False,separators=(',',':'))+'\n')
    print('freeze',len(plan),len(a),len(complete),len(selected),s['outcomes'],digest(f))
def ref(x):return tuple(x) if type(x)==list else x
def poolmap(doc):
    vals={('canonical','natural-zero'):('natural',0)}
    for name,thing in doc['pool'].items():
      if type(thing)==int:vals[name]=('natural',thing)
      elif thing[0]=='natural':vals[name]=('natural',int(thing[2][::-1],2))
      elif thing[0]=='tuple':vals[name]=('tuple',tuple(map(ref,thing[1])))
      elif thing[0]=='case':vals[name]=('case',thing[1],thing[3],ref(thing[4]))
      else:raise ValueError(('pool form',thing))
    return vals
def normref(x,vals):
    x=ref(x)
    if vals.get(x)==('natural',0):return ('canonical','natural-zero')
    return x
def publish(vals,p):
    for n in p.get('natural_stages',[]):publish(vals,n)
    if 'reference' not in p:return
    r=ref(p['reference']);v=None
    if 'natural' in p:
        v=('natural',int(p['natural']))
        if 'binary_digits' in p:assert int(p['binary_digits'],2)==v[1]
    elif 'header' in p:
        h=p['header'];ss=tuple(ref(x) for x in p.get('slots',[]))
        if h['kind']=='tuple':assert len(ss)==h['arity'];v=('tuple',ss)
        elif h['kind']=='case':assert len(ss)==1;v=('case',h['choice'],h['alternative'],ss[0])
        else:raise ValueError(('header',h))
    if v is None:return
    if r in vals:
        def nn(z):
            if z[0]=='case':return (*z[:3],normref(z[3],vals))
            if z[0]=='tuple':return ('tuple',tuple(normref(x,vals) for x in z[1]))
            return z
        assert nn(vals[r])==nn(v),('conflicting publication',r,vals[r],v)
    vals[r]=v
def result_from_access(p,vals):
    """Follow ordered private projection accesses; render authorized published values."""
    aa=p['private_projection_accesses'];i=0
    def take(typ,r):
        nonlocal i
        a=aa[i];i+=1
        assert a['phase']=='Projection' and a['access']==typ and normref(a['reference'],vals)==normref(r,vals),(a,typ,r)
        return a
    def walk(r):
        r=normref(r,vals);v=vals[r]
        if v[0]=='natural':take('natural-payload',r);return v[1]
        take('construction-header',r)
        def child(j,rr):
            a=take('construction-slot',r)
            assert a['position']==j and normref(a['obtained_reference'],vals)==normref(rr,vals)
            return walk(rr)
        if v[0]=='tuple':return '\u27e8'+','.join(str(child(j,rr)) for j,rr in enumerate(v[1],1))+'\u27e9'
        if v[0]=='case':return f'{v[1]}.{v[2]}({child(1,v[3])})'
        raise ValueError(('value',v))
    assert aa
    result=walk(ref(aa[0]['reference']));assert i==len(aa),(i,len(aa))
    return result
def parse(stdout,doc,obs):
    vals=poolmap(doc);remaining=[doc['grant']['W'],doc['grant']['C']];paid=[0,0];n=0;projections=0;lines=0;result=None;linked=None;cut=None;last=None
    stdout.seek(0);h=hashlib.sha256()
    for line in stdout:
        h.update(line);assert line.endswith(b'\n');row=json.loads(line);lines+=1;last=row['kind']
        assert row['batch']==doc['batch'] and row['start']==doc['start'] and row['observer']==obs
        if last=='private-event':
            commits=[z for z in row['fragments'] if z['phase']=='Commit']
            assert len(commits)==1,('noncommitting in normal return',row['site'])
            z=commits[0];n+=1;a=z['paid_event'];delta=z['debit'];assert a['commit_ordinal']==n
            assert a['definition']==row['definition'] and a['occurrence']==row['occurrence'] and a['visit']==row['visit']
            assert all(type(x)==int and x>=0 for x in delta) and delta[0]>0
            assert row['balances_before']==remaining
            for j in range(2):paid[j]+=delta[j];remaining[j]-=delta[j]
            assert min(remaining)>=0 and row['settled']==remaining
            assert row['committed_prefix_before']==n-1 and row['committed_prefix_after']==n and row['committed_pair']==paid and row['event_debit']==delta
            publish(vals,z['publication'])
            if [a['definition'],a['occurrence'],a['visit']]==doc['selection']:
                assert cut is None;cut=[delta[:],remaining[:]]
        elif last=='public-projection':
            projections+=1;result=result_from_access(row,vals)
            assert result==row['projection']['result'],('projected value differs',result,row['projection']['result'])
            if obs=='linked-exact':
                linked=[row['projection']['selected_debit'],row['projection']['available']];assert cut==linked,('linked sample',cut,linked)
        elif last!='private-structure':raise ValueError(('unexpected',last))
    assert last=='public-projection' and projections==1
    return {'stdout_sha':h.hexdigest(),'actual':result,'paid':paid,'events':n,'lines':lines,'linked':linked,'remaining':remaining}
def caps():
    resource.setrlimit(resource.RLIMIT_AS,(1<<30,1<<30));resource.setrlimit(resource.RLIMIT_FSIZE,(CAP+1,CAP+1));resource.setrlimit(resource.RLIMIT_CORE,(0,0))
def execute(p,bank):
    b=bank.raw(p);assert SHA(b)==p['sha256'];doc=json.loads(b);obs=p['observer']
    argv=[str(EXE),doc['batch']+'/'+doc['start'],obs,'program-stdin',str(len(b))]
    tic=time.monotonic();ans={'key':key(p),'doc_sha':SHA(b)}
    with tempfile.TemporaryFile() as inp,tempfile.TemporaryFile() as out,tempfile.TemporaryFile() as err:
        inp.write(b);inp.seek(0)
        try:r=subprocess.run(argv,stdin=inp,stdout=out,stderr=err,timeout=30,preexec_fn=caps);ans['exit']=r.returncode
        except subprocess.TimeoutExpired:ans['exit']='timeout'
        ans['stdout_bytes']=out.tell();ans['stderr_bytes']=err.tell();ans['wall_s']=round(time.monotonic()-tic,6)
        if ans['exit']!=0 or ans['stdout_bytes']>CAP or ans['stderr_bytes']>CAP:
            ans['status']='nonpass';return ans
        try:ans.update(parse(out,doc,obs));ans['status']='parsed'
        except Exception as e:
            ans['status']='parse-failure';ans['reason']=repr(e)[:700]
            # Keep a digest for checking even if independent parse failed.
            out.seek(0);ans['stdout_sha']=hashlib.file_digest(out,'sha256').hexdigest()
        return ans
def run():
    sys.path.insert(0,str(D));import bank # Transport only; raw doc checked against original digest.
    s=read(HERE/'selection.json')
    for h in s['history']:assert digest(D/h['file'])==h['sha256']
    log=HERE/'replay.jsonl';done=set()
    if log.exists():done={tuple(x['key']) for x in map(json.loads,log.read_text().splitlines())}
    selected=[x for x in s['sample'] if key(x['plan']) not in done]
    with open(LOCK,'a') as lock,log.open('a') as f:
        cycle=time.monotonic()
        for x in selected:
            fcntl.flock(lock,fcntl.LOCK_EX)
            try:
                ans=execute(x['plan'],bank)
                a=x['author'];ans['expected_stdout_sha']=a['stdout_sha']
                ans['byte_match']=ans.get('stdout_sha')==a['stdout_sha']
                ans['matched_fields']={k:ans.get(k)==a.get(k) for k in ('actual','paid','events','lines','linked','stdout_bytes')}
                ans['pass']=ans['status']=='parsed' and ans['byte_match'] and all(ans['matched_fields'].values())
                f.write(json.dumps(ans,ensure_ascii=False,separators=(',',':'))+'\n');f.flush()
            finally:fcntl.flock(lock,fcntl.LOCK_UN)
            # Every bounded child releases the slot. Brief yield for other cards.
            time.sleep(.01)
            if time.monotonic()-cycle>=600:break
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('mode',choices=('bind','select','run'));a=p.parse_args();{'bind':bind,'select':freeze_selection,'run':run}[a.mode]()
