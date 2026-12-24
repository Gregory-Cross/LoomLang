"""Check staged input patches and Lean files against the digests B binds. usage: inputs.py DELIVERY INPUTS"""
import json,sys,hashlib
from pathlib import Path
d,i=map(Path,sys.argv[1:3]);n=bad=0
for f in sorted(d.glob('INPUT-FILES-*.json')):
    t=json.loads(f.read_text());t=t if type(t)==list else next(v for v in t.values() if type(v)==list)
    for e in t:
        p=i/e['path']
        if p.is_file():
            n+=1;ok=hashlib.sha256(p.read_bytes()).hexdigest()==e['sha256'];bad+=not ok
            if not ok:print('DIFFERS',e['path'])
print('compared',n,'different',bad)
