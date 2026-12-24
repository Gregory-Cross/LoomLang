import runpy,subprocess,json,collections,pathlib,sys,concurrent.futures as cf,gzip,pickle
sys.dont_write_bytecode=True
r=runpy.run_path('work/reference/ocaml/run.py'); ev=str(pathlib.Path('loom-linux/evaluator').resolve())
jobs=[]
for suite,(gen,count) in r['SUITES'].items():
    for n,os_,*a in gen({}):
        for o in os_:
            if a[0]=='program': jobs.append((suite,n,o,bytes.fromhex(a[1]),None))
            else: jobs.append((suite,n,o,None,a))
exp=[json.loads(x) for x in open('work/compiler/m2/editions/E3/tests/expected.jsonl',encoding='utf-8')]
for e in exp:
    b=pathlib.Path('work/compiler/m2/editions/E3/tests/documents',e['name']+'.json').read_bytes()
    assert b[-1:]==b'\n'; b=b[:-1]
    for o in e['answers']: jobs.append(('E3tests:'+e['answers'][o]['ending'],e['name'],o,b,None))
def go(j):
    suite,n,o,b,a=j
    key=n
    if suite.startswith('E3tests'):
        try:d=json.loads(b);key=d['batch']+'/'+d['start']
        except Exception:key='x/x'
        if '\0' in key: key='x/x'
    if b is not None: p=subprocess.run([ev,key,o,'program-stdin',str(len(b))],input=b,capture_output=True)
    else: p=subprocess.run([ev,n,o,*a],capture_output=True)
    return (suite,n,o,b,a,key,p.returncode,p.stdout,p.stderr)
with cf.ThreadPoolExecutor() as ex: res=list(ex.map(go,jobs))
pickle.dump(res,open('corpus.pkl','wb'))
c=collections.Counter(); ex={}
for suite,n,o,b,a,key,rc,out,err in res:
    if out:
        l=json.loads(out.splitlines()[-1]); k=l.get('kind'); p=l.get('projection'); 
        shape=(k,tuple(sorted(p)) if isinstance(p,dict) else None, tuple(sorted(p['stop'])) if isinstance(p,dict) and isinstance(p.get('stop'),dict) else None)
        extra=len({x for x in (json.loads(y).get('kind') for y in out.splitlines()[:-1])}&{'public-projection','pre-entry','check-reader'})
    else: shape,extra=('empty',),0
    prof=None
    try: prof=json.loads(b)['context']['descriptors']['profile'] if b else (a[0])
    except Exception: prof='?'
    kk=(prof,rc,bool(err),shape,extra,out[-1:]==b'\n'); c[kk]+=1; ex[kk]=(suite,n,o,err[:80])
for k,v in sorted(c.items(),key=str): print(v,k,ex[k][:3],ex[k][3] if k[2] else '')
print(len(res))
