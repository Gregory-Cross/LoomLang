import pathlib,subprocess,sys,os
from concurrent.futures import ThreadPoolExecutor as X
S=pathlib.Path(os.environ["S"]); jobs=[]
for p in sorted((S/"shelf/examples").glob("[0-9]*")):
    for d in ([p] if (p/"program.json").exists() else [q for q in sorted(p.iterdir()) if (q/"program.json").exists()]):
        for i in (1,2):
            q=d if (d/("input-%d.json"%i)).exists() else p
            jobs.append((str(d.relative_to(S/"shelf/examples")),q/("input-%d.json"%i),i))
def one(j):
    n,i,k=j; o=S/("st-"+n.replace("/","+")); o.mkdir(exist_ok=True); t=o/("tmp%d"%k)
    r=subprocess.run([sys.executable,"-B",str(S/"shelf/examples/run.py"),n,"--input",str(i),"--prepare","--records",str(t)],capture_output=True,text=True)
    got=sorted(t.glob("*")) if t.exists() else []
    if not got: return n,k,r.stdout[-200:],r.stderr[-300:]
    os.replace(got[0],o/("input-%d.start.json"%k))
with X(4) as x: print([r for r in x.map(one,jobs) if r], len(jobs))
