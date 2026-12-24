import sys,subprocess,json,pickle,concurrent.futures as cf,glob,pathlib
sys.path.insert(0,'new'); import run_sheet as r
ev,out,*files=sys.argv[1:]; jobs=[]
for f in files:
    b=pathlib.Path(f).read_bytes()
    docs=[l+b'\n' for l in b.splitlines()] if f.endswith('.jsonl') else [b]
    for i,d in enumerate(docs):
        for o in ('ordinary','linked-exact'): jobs.append((f.split('editions/')[-1],i,o,d))
def go(j):
    f,i,o,b=j; k=r.key(b); p=subprocess.run([ev,k,o,'program-stdin',str(len(b))],input=b,capture_output=True)
    return (f,i,o,b,None,k,p.returncode,p.stdout,p.stderr)
with cf.ThreadPoolExecutor(8) as e: pickle.dump(list(e.map(go,jobs)),open(out,'wb'))
