import json,subprocess,sys,re,shutil
from pathlib import Path
from plant import plant
S=Path('..').resolve(); m=json.load(open('newmap.json')); out={}
F={x["id"]:x for x in map(json.loads,open('faults.jsonl'))}
for k in m:
    x=F[k]
    t=(Path('ev')/k/'ref').resolve() if x["side"]=="evaluator" else plant(x,S/'repo-decided',Path('tr')/k).resolve()
    p=subprocess.run([sys.executable,'-B','run.py',x["side"],str(t),'-','decided'],cwd='E3x/tests',capture_output=True,text=True)
    names=sorted(set(re.findall(r'^FAILED (\S+?), ',p.stdout,re.M)))
    first=re.search(r'^FAILED .*\n.*',p.stdout,re.M)
    out[k]=dict(document=m[k],exit=p.returncode,noticed_by=names,first=first and first[0][:300]); print(k,p.returncode,names,first and first[0][:260],flush=True)
    if x["side"]=="compiled": shutil.rmtree(t)
json.dump(out,open('stage3.json','w'),indent=1)
