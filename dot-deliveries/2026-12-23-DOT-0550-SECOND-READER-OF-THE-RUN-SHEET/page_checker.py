"""Independent page-derived sheet checker; no author imports."""
import hashlib,json,pathlib
def fp(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def inspect(folder):
    p=pathlib.Path(folder); s=json.loads((p/'run.json').read_bytes())
    files={k:(p/n).read_bytes() for k,n in [('start','start.json'),('record','record.jsonl'),('stderr','stderr.txt')]}
    if any(fp(v)!=s[k] for k,v in files.items()): return 'No'
    r,e=files['record'],files['stderr']
    if s['stopped'] or s['taken']!=len(files['start']): return 'unfinished'
    if s['exit']==2 and not r and e.strip(): return 'refused'
    if s['exit'] or e or not r.endswith(b'\n'): return 'unfinished'
    try: rows=[json.loads(line) for line in r.splitlines()]
    except (ValueError,TypeError): return 'unfinished'
    if not rows or not isinstance(rows[-1],dict):return 'unfinished'
    x=rows[-1]
    if x.get('kind')=='pre-entry' and isinstance(x.get('report'),dict):return 'refused'
    if x.get('kind')=='check-reader':return 'finished' # older reader terminal, page does not specify shape
    z=x.get('projection')
    return 'finished' if x.get('kind')=='public-projection' and isinstance(z,dict) and any(k in z for k in ('result','stop','failure')) else 'unfinished'
