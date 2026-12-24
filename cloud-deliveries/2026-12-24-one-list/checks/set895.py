"""set895.py TREE EVALUATOR STEP WORKERS COMPILER...: every STEP-th start of edition 4's set, both observers. The verdict of linux-compile.py's compare() beside mine:
both programs once more into files, then cmp(1) on the files, the exits, stderr empty, and the last line read by me."""
import sys,os,json,subprocess,tempfile,collections,importlib.util,pathlib,concurrent.futures as F
T,EV=map(os.path.abspath,sys.argv[1:3]); sys.dont_write_bytecode=True
s=importlib.util.spec_from_file_location('lc',T+'/compiler/linux-compile.py'); lc=importlib.util.module_from_spec(s); s.loader.exec_module(lc)
def one(j):
    cc,i,raw=j
    with tempfile.TemporaryDirectory(dir='/dev/shm') as t:
        try: lc.build(raw,pathlib.Path(t,'p'),cc)
        except (ValueError,KeyError,OSError,subprocess.CalledProcessError): return cc,i,'NOT COMPILED'
        import a1_emit; w=[]; d=json.loads(raw); key=d.get('fixture_key') or d['batch']+'/'+d['start']; key+='/'+d['reading'] if 'reading' in d else ''
        for o in ('ordinary','linked-exact'):
            a,b=lc.evaluator(EV,raw,o),lc.compiled(pathlib.Path(t,'p'),raw,o); v=lc.compare(a,b,90)[0].split(':')[0].split(',')[0]; b.ready.close(); open(t+'/i','wb').write(raw); open(t+'/j','wb').write(a1_emit.prepare(raw,o)[1])
            r,q=os.pipe(); x=subprocess.run([EV,key,o,'program-stdin',str(len(raw))],stdin=open(t+'/i'),stdout=open(t+'/a','w'),stderr=subprocess.PIPE,env={}); y=subprocess.run([t+'/p/program'],stdin=open(t+'/j'),stdout=open(t+'/b','w'),stderr=subprocess.PIPE,env={'LOOM_M1_READY':str(q)},pass_fds=(q,)); os.close(r); os.close(q)
            eq=subprocess.run(['cmp','-s',t+'/a',t+'/b']).returncode==0; size=os.path.getsize(t+'/a'); last=open(t+'/a','rb').read()[-1:]
            me='SAME' if eq and size and last==b'\n' and (x.returncode,y.returncode)==(0,0) and not x.stderr+y.stderr else 'BOTH REFUSED' if x.returncode==y.returncode==2 and not size and eq else 'other'
            w.append(v if v==me or me=='other' and v in('BROKEN OFF','DIFFERENT') else f'SCRIPT {v}, I {me}')
        return cc,i,' / '.join(w)
e=pathlib.Path(T,'compiler/m2/editions/E4/tests/starts.jsonl').read_bytes().split(b'\n'); rows=[(i,b+b'\n') for i,b in enumerate(e) if b][::int(sys.argv[3])]
with F.ProcessPoolExecutor(int(sys.argv[4])) as p:
    for cc in sys.argv[5:]:
        done=list(p.map(one,[(cc,*r) for r in rows],chunksize=4)); print(lc.known(cc),len(rows),dict(collections.Counter(x[2] for x in done)),[x[1:] for x in done if 'SAME' not in x[2] and 'REF' not in x[2] and x[2]!='NOT COMPILED'][:8],flush=True)
