"""evaluator.py EVALUATOR FILES OUT N: does the evaluator refuse what page.py refuses, and nothing else? OUT is dump.lean's output: grounds and the screen come from there. The first N."""
import subprocess,sys,json,collections,page
from concurrent.futures import ThreadPoolExecutor
ev,fs,ls,n=sys.argv[1],open(sys.argv[2]).read().split(),open(sys.argv[3],encoding='utf-8').read().split('\n'),int(sys.argv[4])
def one(z):
    f,l=z; b=open(f,'rb').read()
    try: page.says(b); mine='meaning'
    except page.Bad as e: mine='bad'
    try: d=json.loads(b); key='%s/%s'%(d['batch'],d['start'])         # the evaluator wants the document's own key
    except Exception: key='b/s'
    r=subprocess.run([ev,key,'ordinary','program-stdin',str(len(b))],input=b,capture_output=True); said=json.loads(l)[0]
    return mine,said,r.returncode
c=collections.Counter()
with ThreadPoolExecutor(3) as x:
    for k in x.map(one,list(zip(fs,ls))[:n]): c[k]+=1
for k,v in sorted(c.items()): print(v,'page.py: %s, Lean: %s, evaluator: exit %d'%k)
