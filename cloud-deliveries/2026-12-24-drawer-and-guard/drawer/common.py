"""For the scripts beside it. DRAWER: the folder of package 0613; BASE: a tree with edition 4 in; EVALUATOR: what `linux-quickstart.py FOLDER build` leaves there."""
import os,sys,json,copy,subprocess,itertools,hashlib
from pathlib import Path
sys.path.insert(0,os.environ['DRAWER']); import drawer
from native import start
def run(d):
    b=(json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
    p=subprocess.run([os.environ['EVALUATOR'],d['batch']+'/'+d['start'],'ordinary','program-stdin',str(len(b))],input=b,capture_output=True)
    return p.returncode,p.stdout,p.stderr[:200]
def summary(o):
    W=C=0;ev=[];last=None
    for l in o[1].splitlines():
        r=json.loads(l);last=r
        if r.get('kind')=='private-event': a,c=r.get('event_debit',[0,0]);W+=a;C+=c;ev.append((r.get('event'),a,c))
    return o[0],last and last.get('kind'),(last or {}).get('projection') and (last['projection'].get('result'),last['projection'].get('stop')) or json.dumps(last,ensure_ascii=False)[:260],W,C,o[2]
import importlib.util
R=Path(os.environ['BASE'])
s=importlib.util.spec_from_file_location("sr",R/"examples/run.py");m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
cat=json.loads((R/'examples/catalogue.json').read_text())
def load(name,i,profile):
    row=next(r for r in cat if r['name'].startswith(name)); 
    t=json.loads((R/f"examples/{row['name']}/program.json").read_text()); x=json.loads((R/f"examples/{row['name']}/input-{i}.json").read_text())
    return m.make_start(t,row['kind'],x,profile)[0]
