"""predicted.py EVALUATOR FILE : lines OBSERVER TAB EXIT TAB SHA256 TAB WHY TAB START, as starts.mjs of the second evaluator writes them;
the evaluator's exit and the SHA-256 of its whole record must be the predicted ones."""
import sys,json,subprocess,hashlib,collections
from concurrent.futures import ThreadPoolExecutor
ev,f=sys.argv[1:3]
def one(l):
    o,x,h,w,d=l.rstrip('\n').split('\t'); s=json.loads(d); b=d.encode()
    try: p=subprocess.run([ev,s['batch']+'/'+s['start'],o,'program-stdin',str(len(b))],input=b,capture_output=True,timeout=30)
    except subprocess.TimeoutExpired: return 'timeout',s['start']
    ok=str(p.returncode)==x and (x!='0' or hashlib.sha256(p.stdout).hexdigest()==h)
    return ('same exit '+x if ok else 'DIFFERENT %d for %s'%(p.returncode,x)),s['start']
with ThreadPoolExecutor(4) as t: r=list(t.map(one,open(f,encoding='utf-8')))
c=collections.Counter(k for k,_ in r); print(f.split('/')[-1],dict(c),[s for k,s in r if k[0] in 'Dt'][:5])
