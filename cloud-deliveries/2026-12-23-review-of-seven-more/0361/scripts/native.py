"""Batches of direct public calls on the reference evaluator, value and price against oracle and model.
usage: native.py LIB seed per-op [EXTRACTOR-DIR]"""
import sys,json,collections,time
sys.path.insert(0,'../../ev')
from interp import *;from oracle import *;from gen import G
from build import define,Pool,start
from lite import run
def batch(lib,calls):
    """calls: [(op,args)] -> start document whose result is the tuple of answers"""
    p=json.loads(json.dumps(lib));P=Pool(p['pool']);L=lambda n:('lit',P.put(n))
    def enc(v): return v if type(v) is int else ('t',*map(enc,v)) if type(v) is tuple else (v.c,v.j,enc(v.v))
    body=('tup',*[('call',op,*[('get',('get',('v','in'),L(i)),L(j)) for j in range(len(x))]) for i,(op,x) in enumerate(calls)])
    d=dict(p['program']['definitions']);d['main']=define('main',['in'],body)
    return start(d,[*p['declarations'],['order',3]] if 0 else p['declarations'],P.p,enc(tuple(tuple(x) for _,x in calls))),tuple(tuple(x) for _,x in calls)
def go(lib,calls):
    doc,v=batch(lib,calls);m=M(doc);r=run(doc);mv=m.start(v)
    return r,mv,m
def main():
    lib=json.load(open(sys.argv[1]));g=G(int(sys.argv[2]));per=int(sys.argv[3]);cs=[]
    ks=['small','edge','mid','bad','bad']
    lim=int(sys.argv[4]) if len(sys.argv)>4 else 4000;m=M(lib);skipped=0
    for i in range(per):
        for op in ARITY:
            best=None
            for _ in range(15):            # keep the first input within LIM model events, else the cheapest of 15
                x=g.args(op,'mid' if i%12==2 else ks[i%5] if i%5!=2 else 'edge');m.call(op,x)
                if best is None or m.E<best[0]: best=(m.E,x)
                if m.E<=lim: break
                skipped+=1
            x=best[1]
            cs.append((op,x))
    print('calls planned',len(cs),'redrawn above',lim,'events:',skipped,flush=True)
    c=collections.Counter();b=0;by=0;t=time.time();runs=0
    for i in range(0,len(cs),12):
        q=cs[i:i+12];r,mv,m=go(lib,q);runs+=1;by+=r['bytes']
        if runs%20==0: print(runs,by>>20,'MB',round(time.time()-t),'s',flush=True)
        e=tuple(expect(o,x) for o,x in q)
        if r['status']!='return' or str(r['result'])!=show(e) or [m.W,m.C]!=r['paid'] or m.E!=r['commits']: b+=1;print('BAD',r['status'],r['stderr'][:200],str(r['result'])[:200],show(e)[:200],r['paid'],m.W,m.C,q)
        else:
            for (o,x),y in zip(q,e): c[o,'refusal' if refused(o,y) else 'value']+=1
    print('starts',runs,'calls',sum(c.values()),'bad starts',b,'stream MB',by>>20,'seconds',round(time.time()-t))
    for o in ARITY: print(o,c[o,'value'],c[o,'refusal'],sep='\t')
if __name__=='__main__': big(main)
