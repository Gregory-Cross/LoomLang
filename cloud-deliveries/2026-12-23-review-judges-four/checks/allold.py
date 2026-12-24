"""allold.py TREE BASE NEW : every start of the 13 older suites, the E3 documents and the examples, both observers, by two builds. Output, exit and words must be equal."""
# every start of reference/ocaml/*starts.json, graphs, examples, E3 documents, run by BASE and by NEW, both observers, whole answers
import json,sys,subprocess,glob,os,collections,runpy
root,a,b=sys.argv[1:4]
from concurrent.futures import ThreadPoolExecutor
r=runpy.run_path(root+'/reference/ocaml/run.py')
jobs=[]
for suite,(gen,count) in r['SUITES'].items():
    for n,os_,*args in gen({}):
        for o in os_: jobs.append((suite,n,o,args))
def one(exe,j):
    s,n,o,args=j; data=None
    if args[0]=='program' and len(args[1])>=120000: data=bytes.fromhex(args[1]); args=['program-stdin',str(len(data))]
    if args[0]=='RAW':
        data=args[1]; args=['program-stdin',str(len(data))]
        try: q=json.loads(data); n=q['batch']+'/'+q['start']
        except Exception: pass
    p=subprocess.run([exe+'/evaluator',n,o,*args],input=data,capture_output=True,timeout=60); return p.returncode,p.stdout,p.stderr
tests=root+'/compiler/m2/editions/E3/tests/'
for f in sorted(glob.glob(tests+'documents/*.json')):
    for o in ('ordinary','linked-exact'): jobs.append(('E3doc',os.path.basename(f),o,['RAW',open(f,'rb').read()]))
for f in sorted(glob.glob(root+'/examples/*/*.json')):
    d=open(f,'rb').read()
    if b'"program"' in d and b'"profile"' in d:
        for o in ('ordinary','linked-exact'): jobs.append(('examples',f,o,['RAW',d]))
c=collections.Counter(); bad=[]
with ThreadPoolExecutor(4) as ex:
    for j,x,y in zip(jobs,ex.map(lambda j:one(a,j),jobs),ex.map(lambda j:one(b,j),jobs)):
        c[j[0]+' exit %d'%x[0]]+=1
        if x!=y: c[j[0]+' DIFFERENT']+=1; bad.append((j[0],j[1],j[2],x,y))
for k,v in sorted(c.items()): print(k,v)
print('total',len(jobs),'different',len(bad))
import difflib
for q in bad[:1]:
    x,y=q[3][1].decode(),q[4][1].decode(); print(q[:3]); 
    i=next(i for i in range(len(x)) if x[i]!=y[i]); print(x[i-60:i+80]); print(y[i-60:i+80])
print(sorted({(q[0],q[1]) for q in bad})[:40])
