"""Run the evaluator on every edition 3 start, then a draw.py on each record; count outcomes by message.
usage: corpus.py EVALUATOR E3_DIR A3B_STARTS CACHE_DIR"""
import json,sys,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
ev,e3,a3b,cache=sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]),Path(sys.argv[4]); cache.mkdir(exist_ok=True)
docs=[]
def walk(x):
    if isinstance(x,dict):
        if {'program','batch','start','context','grant'}<=set(x): docs.append(x)
        else:
            for v in x.values(): walk(v)
    elif isinstance(x,list):
        for v in x: walk(v)
for f in sorted(e3.rglob('*.json'))+[a3b]:
    try: walk(json.loads(f.read_text()))
    except ValueError: pass
jobs=[]
for d in docs:
    raw=json.dumps(d,ensure_ascii=False,separators=(',',':')).encode()
    key=d.get('fixture_key') or d['batch']+'/'+d['start']
    for o in ('ordinary','linked-exact'): jobs.append((key,o,raw))
def run(j):
    k,o,raw=j; f=cache/(hashlib.sha256(raw).hexdigest()[:16]+'.'+o+'.jsonl')
    if not f.exists():
        r=subprocess.run([ev,k,o,'program-stdin',str(len(raw))],input=raw,capture_output=True,timeout=30)
        f.write_bytes(r.stdout if r.returncode==0 else b'')
    return f.stat().st_size
with ThreadPoolExecutor(2) as p: z=list(p.map(run,jobs))
print('start documents',len(docs),'runs',len(jobs),'with a record',sum(s>0 for s in z))
