# ask.py REF DOCS OUT : asks an evaluator for every document of a folder under both observers, one LF taken off
import sys,json,os,concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','author','set'))
import run
ref,docs,out=sys.argv[1:4]
def one(n):
    raw=open(os.path.join(docs,n),'rb').read(); raw=raw[:-1] if raw.endswith(b'\n') else raw
    r={'name':n[:-5]}
    for o in run.OBSERVERS:
        c,so,m=run.ask_evaluator(ref,raw,o)
        x=dict(exit=c,ending=run.ending(c,so,m),words=m[:300],sha=run.sha(so))
        if c==0:
            last=json.loads(so.decode().rstrip('\n').split('\n')[-1])
            if last['kind']=='pre-entry': x['report']=last['report']
        r[o]=x
    return r
with cf.ThreadPoolExecutor(os.cpu_count()) as p: rows=list(p.map(one,sorted(os.listdir(docs))))
open(out,'w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
