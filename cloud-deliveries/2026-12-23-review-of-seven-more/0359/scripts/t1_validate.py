"""Validate engine (own interpreter) against the reference evaluator and the author's 310 predictions. Also wrong kinds at every position."""
from common import *; import loomrun,random,time
from collections import Counter
e=Eng(); panel=[json.loads(l) for l in open(WORK+'/arch/PREDICTIONS.jsonl')]
def norm(out):  # engine text -> evaluator text
    t=out.split();i=0
    def p():
        nonlocal i
        w=t[i];i+=1
        if w=='(':
            r=[]
            while t[i]!=')':r.append(p())
            i+=1;return '⟨'+','.join(r)+'⟩'
        if w=='{':
            a=t[i];b=t[i+1];i+=2;q=p();i+=1;return f'{a}.{b}({q})'
        return w
    return p()
def evcmp(v,cnt,lab):
    r=e.run(v); 
    try: x=loomrun.run(doc(v))
    except Exception as ex: cnt[lab,'exc',str(ex)[:50]]+=1;return None
    good=x['status']=='return' and x['result']==norm(r['out']) and x['paid']==[r['W'],r['C']] and x['commits']==r['E']
    cnt[lab,'MATCH' if good else 'DIFF',x['status'],norm(r['out'])]+=1
    if not good: print('DIFF',lab,x['status'],x['paid'],x.get('result'),x['stderr'][:200],r)
    return good
if __name__=='__main__':
    c=Counter()
    for r in panel:
        q=e.run(J(r['input']));o=norm(q['out'])
        exp=norm(tx(C((r['out'][0],r['out'][1],())))) if isinstance(r['out'],list) else r['out']
        c['panel',(q['W'],q['C'],q['E'])==(r['W'],r['C'],r['E']) and o==exp,o]+=1
    print(c); c=Counter(); t=time.time()
    rng=random.Random(1)
    for r in panel[:18]+rng.sample(panel[18:],42): evcmp(J(r['input']),c,'panel-sample')
    # every position of the triangle/loop and K5 certificates: replace by wrong kind / odd values
    byk={r['key']:J(r['input']) for r in panel}
    odd=[C(('truth',1,())),C(('planar',0,())),C(('order',1,())),(),(0,),10**40]
    def pos(v,p=()):
        yield p
        if type(v) is tuple:
            for i,a in enumerate(v): yield from pos(a,p+(i,))
    def put(v,p,x):
        return x if not p else v[:p[0]]+(put(v[p[0]],p[1:],x),)+v[p[0]+1:]
    n=0
    for k,step in (('loop',1),('parallel',2),('K5',5),('petersen',11)):
        P=[(p,x) for p in pos(byk[k]) for x in odd]
        for p,x in P[::step]:
            v=put(byk[k],p,x)
            if v==byk[k]: continue
            if x==10**40:   # beyond 64 bit: evaluator only, must refuse
                x_=loomrun.run(doc(v)); c['big '+k,x_['status'],x_['result']]+=1
            else: evcmp(v,c,'kind '+k)
            n+=1
    for k,v in sorted(c.items(),key=str): print(k,v)
    print('mutated',n,'sec',round(time.time()-t))
