# ask_compiled.py TREE DOCS OUT : the same documents at the compiler side, through run.py's own class Compiled
import sys,json,os,tempfile,concurrent.futures as cf
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'..','..','author','set'))
import run
tree,docs,out=sys.argv[1:4]
with tempfile.TemporaryDirectory() as f:
    C=run.Compiled(tree,f)
    def one(n):
        raw=open(os.path.join(docs,n),'rb').read(); raw=raw[:-1] if raw.endswith(b'\n') else raw
        r={'name':n[:-5]}
        try: got=C.answers(n[:-5].replace('.','-'),raw)
        except Exception as e: got='raised %s: %s'%(type(e).__name__,str(e)[:200])
        if isinstance(got,(str,tuple)): r['not_run']=got if isinstance(got,str) else got[0]; got={} if isinstance(got,str) else got[1]
        for o,(c,so,m) in got.items():
            x=dict(exit=c,ending=run.ending(c,so,m),words=m[-300:],sha=run.sha(so))
            if c==0 and x['ending']=='report': x['report']=json.loads(so.decode().rstrip('\n').split('\n')[-1])['report']
            r[o]=x
        return r
    with cf.ThreadPoolExecutor(os.cpu_count()) as p: rows=list(p.map(one,sorted(os.listdir(docs))))
open(out,'w').write(''.join(json.dumps(r,ensure_ascii=False)+'\n' for r in rows))
