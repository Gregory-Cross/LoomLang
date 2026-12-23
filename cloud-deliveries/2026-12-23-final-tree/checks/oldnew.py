"""oldnew.py REPO OLD NEW: every start document that REPO keeps (json, jsonl, also inside texts and gz), both observers: exit, stdout and stderr of two evaluators."""
import gzip,hashlib,json,subprocess,sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
root,old,new=Path(sys.argv[1]),sys.argv[2],sys.argv[3]; sys.set_int_max_str_digits(0); seen={}
def walk(x):
    if isinstance(x,dict):
        if 'program' in x and 'pool' in x and isinstance(x.get('context'),dict): yield x
        else:
            for y in x.values(): yield from walk(y)
    elif isinstance(x,list):
        for y in x: yield from walk(y)
    elif isinstance(x,str) and '"pool"' in x and x.lstrip()[:1]=='{':
        try: yield from walk(json.loads(x))
        except ValueError: pass
for f in sorted(p for p in root.rglob('*') if p.is_file() and '.git' not in p.parts and p.suffix in('.json','.jsonl','.gz')):
    b=f.read_bytes(); b=gzip.decompress(b) if f.suffix=='.gz' else b
    if f.parent.name=='documents': seen.setdefault(b.rstrip(b'\n'),f.name); continue
    t=b.decode('utf-8','replace')
    for part in [t]+([] if f.suffix=='.json' else t.splitlines()):
        try: d=json.loads(part)
        except ValueError: continue
        for s in walk(d): seen.setdefault(json.dumps(s,ensure_ascii=False,separators=(',',':')).encode(),f.name)
        if part is t: break
def run(ev,b,o):
    try: d=json.loads(b); key=d['batch']+'/'+d['start']
    except Exception: key='x/x'
    try: p=subprocess.run([ev,key,o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=8)
    except subprocess.TimeoutExpired: return ('time',)
    except (OSError,ValueError): return ('not started',)
    return p.returncode,hashlib.sha256(p.stdout).hexdigest(),p.stderr
def one(j):
    b,o=j; x,y=run(old,b,o),run(new,b,o); return x[0],y[0],x==y,b,o
c=Counter(); diff=[]
for x,y,same,b,o in ThreadPoolExecutor(3).map(one,[(b,o) for b in seen for o in('ordinary','linked-exact')]):
    c[x,y,'same' if same else 'DIFFERENT']+=1
    if not same: diff.append((seen[b],o,x,y,b[:120]))
print('documents',len(seen)); [print(k,v) for k,v in sorted(c.items(),key=str)]
p=Counter()
for b in diff[:12]: print(b)
