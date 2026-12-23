"""old.py REPO OUT: every start document that the repository keeps as a program start, for both observers (own collection)."""
import json,sys,pathlib,re
root=pathlib.Path(sys.argv[1]); out=open(sys.argv[2],'w'); seen=set(); n=0; prof={}
def walk(x):
    if isinstance(x,dict):
        if 'program' in x and 'pool' in x and 'context' in x and isinstance(x['context'],dict): yield x
        else:
            for y in x.values(): yield from walk(y)
    elif isinstance(x,list):
        for y in x: yield from walk(y)
    elif isinstance(x,str) and '"pool"' in x and x.lstrip()[:1]=='{':
        try: yield from walk(json.loads(x))
        except ValueError: pass
for f in sorted(root.rglob('*.json*')):
    if any(p in str(f) for p in ('node_modules',)) or f.stat().st_size>60_000_000: continue
    t=f.read_text(encoding='utf-8',errors='replace')
    try: docs=[json.loads(t)]
    except ValueError:
        docs=[]
        for l in t.splitlines():
            try: docs.append(json.loads(l))
            except ValueError: pass
    for d in docs:
        for s in walk(d):
            j=json.dumps(s,ensure_ascii=False,separators=(',',':'))
            if j in seen: continue
            seen.add(j); p=s['context'].get('descriptors',{}); p=p.get('profile') if isinstance(p,dict) else None; prof[p]=prof.get(p,0)+1
            for o in ('ordinary','linked-exact'): out.write(o+'\t'+j+'\n')
print(len(seen),prof)
