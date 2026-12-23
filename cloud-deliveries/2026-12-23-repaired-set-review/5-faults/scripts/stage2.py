import json,subprocess,sys,re,os,shutil
from pathlib import Path
from plant import plant
S=Path('..').resolve(); out=[]
for x in map(json.loads,open('faults.jsonl')):
    if x["side"]=="evaluator":
        t=Path('ev')/x["id"]/'ref'
        if not t.exists(): plant(x,S/'ref-decided-src',t.parent)
        t=t.resolve()
    else: t=plant(x,S/'repo-decided',Path('tr')/x["id"]).resolve()
    p=subprocess.run([sys.executable,'-B','run.py',x["side"],str(t),'-','decided'],cwd='E3/tests',capture_output=True,text=True)
    Path('runs/%s.txt'%x["id"]).write_text(p.stdout+p.stderr)
    names=sorted(set(re.findall(r'^FAILED (\S+?), ',p.stdout,re.M)))
    r=dict(id=x["id"],side=x["side"],guess=x["guess"],exit=p.returncode,noticed=p.returncode==1,documents=len(names),first_documents=names[:8])
    if x["side"]=="compiled":
        q=subprocess.run([sys.executable,'-B','onecompiled.py',str(t),x["witness"]],capture_output=True,text=True)
        g=subprocess.run([sys.executable,'-B','onecompiled.py',str(S/'repo-decided'),x["witness"]],capture_output=True,text=True)
        r["witness_right_tree"]=[l for l in g.stdout.split('\n') if l]; r["witness_faulty_tree"]=[l for l in q.stdout.split('\n') if l]
        if q.returncode or g.returncode: print(q.stderr[-500:],g.stderr[-500:])
        shutil.rmtree(t)
    out.append(r); print(json.dumps(r)[:420],flush=True)
open('stage2.json','w').write(json.dumps(out,indent=1))
