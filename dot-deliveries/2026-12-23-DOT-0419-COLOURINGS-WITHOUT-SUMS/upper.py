"""Problem-specific forced-colour trees only for Schur(3,14), W(2,3;9).
No SAT, general instance language, clause solver, or heuristic search."""
import json,pathlib,hashlib
from e3 import *
from model import model
P=pathlib.Path('.');work=P/'../work'
def new_conflict(kind,p):
    # last integer k necessarily largest in new monochromatic pattern.
    k=len(p)
    if kind=='schur':
        for a in range(1,k//2+1):
            b=k-a
            if p[a-1]==p[b-1]==p[k-1]:return [a,b,k]
    else:
        for d in range(1,(k-1)//2+1):
            a=k-2*d;b=k-d
            if p[a-1]==p[b-1]==p[k-1]:return [a,b,k]
    return None
def create(kind,n,r,p):
    bad=new_conflict(kind,p)
    if bad:return [p,0,bad]
    if len(p)==n:raise ValueError('unexpected good complete colouring')
    return [p,1,[create(kind,n,r,p+[c]) for c in range(r)]]
def audit(kind,n,r,node,expected,counts):
    # independent checker: trust *neither* proposed conflicts nor tree paths.
    if type(node)!=list or len(node)!=3 or node[0]!=expected:raise ValueError('bad prefix')
    p,f,x=node
    counts['nodes']+=1;counts['maxdepth']=max(counts['maxdepth'],len(p))
    if not all(type(v)==int and 0<=v<r for v in p) or not 1<=len(p)<=n:raise ValueError('domain')
    if f==0:
        counts['leaves']+=1
        if type(x)!=list or len(x)!=3 or not all(type(v)==int and 1<=v<=len(p) for v in x):raise ValueError('indices')
        a,b,c=x
        if kind=='schur' and a+b!=c:raise ValueError('not sum')
        if kind=='vdw' and not(a<b<c and a+c==2*b):raise ValueError('not progression')
        if len({p[j-1] for j in x})!=1:raise ValueError('not monochromatic')
        return
    if f!=1 or len(p)>=n or type(x)!=list or len(x)!=r:raise ValueError('branch coverage')
    counts['branches']+=1
    for c,child in enumerate(x):audit(kind,n,r,child,p+[c],counts)
def upper_graph(kind,n,r):
    defs={'ordtotal':totalizer()}
    def adddef(name,params,exp):defs[name]=defn(name,params,exp)
    p=loc('p'); q=loc('q'); i=loc('i'); m=loc('m'); c=loc('c')
    plus=lambda a,b:prim('add',a,b)
    minus=lambda a,b:prim('sub',a,b)
    # Compare all parent slots before extension slot.
    adddef('prefixeq',['p','q','i','m'],
           cmp(i,m,guard_eq(get(p,i),get(q,i),call('prefixeq',p,q,plus(i,const(1)),m)),T,F,F))
    child=loc('child')
    adddef('branchchild',['p','child','c'],
           bind('q',get(child,const(0)),
             bind('m',length(p),
               guard_eq(length(q),plus(m,const(1)),
                 guard_eq(get(q,m),c,cond(call('prefixeq',p,q,const(0),m),call('verify',child),F))))))
    e=loc('e')
    # All witness positions in 1..depth; natural compare fail closed.
    a=loc('a');b=loc('b');z=loc('z')
    def bounded(x):
        return guard_lt(const(0),x,guard_lt(x,plus(length(p),const(1))))
    if kind=='schur':relation=guard_eq(plus(a,b),z)
    else:relation=all_of([guard_lt(a,b),guard_lt(b,z),guard_eq(plus(a,z),plus(b,b))])
    mono=all_of([guard_eq(get(p,minus(a,const(1))),get(p,minus(b,const(1)))),
                 guard_eq(get(p,minus(a,const(1))),get(p,minus(z,const(1))))])
    leaf=guard_eq(length(e),const(3),
        bind('a',get(e,const(0)),bind('b',get(e,const(1)),bind('z',get(e,const(2)),all_of([bounded(a),bounded(b),bounded(z),relation,mono])))))
    adddef('leaf',['p','e'],leaf)
    node=loc('node');flag=loc('flag')
    branches=guard_lt(length(p),const(n),guard_eq(length(e),const(r),all_of(
        [call('branchchild',p,get(e,const(c0)),const(c0)) for c0 in range(r)])))
    verify=guard_eq(length(node),const(3),bind('p',get(node,const(0)),bind('e',get(node,const(2)),bind('flag',get(node,const(1)),
        cmp(flag,const(0),F,call('leaf',p,e),guard_eq(flag,const(1),branches),F)))))
    adddef('verify',['node'],verify)
    # Root restriction to first colour zero is justified by arbitrary permutation.
    entry=bind('p',get(node,const(0)),guard_eq(length(p),const(1),
          guard_eq(get(p,const(0)),const(0),call('verify',node))))
    adddef('check',['node'],entry)
    return dict(entry='check',definitions=defs)
def main():
    rows=[]
    for name,kind,n,r in [('S3-upper','schur',14,3),('W3-upper','vdw',9,2)]:
        tree=create(kind,n,r,[0])
        counts=dict(nodes=0,leaves=0,branches=0,maxdepth=0)
        audit(kind,n,r,tree,[0],counts)
        graph=upper_graph(kind,n,r)
        (P/(name+'.tree.json')).write_bytes(raw(tree))
        (P/(name+'.program.json')).write_bytes(raw(graph))
        # W3 small enough for 10M, S3 maybe also; deliberately conservative 50M logical grant.
        doc=make_start(graph,tree,max(n,r+2),name,W=50_000_000,C=10_000_000)
        data=raw(doc);(work/(name+'.start.json')).write_bytes(data)
        price=model(doc);assert price['output'][:3]==('case','truth',1)
        m=dict(key=name,kind=kind,n=n,r=r,counts=counts,model=price,start_sha256=hashlib.sha256(data).hexdigest(),start_bytes=len(data))
        rows.append(m);print(m)
        # Remove one root child, alter a branch prefix, invalidate one leaf witness.
        import copy
        def leafref(x):
            return x if x[1]==0 else leafref(x[2][0])
        for fault in ('missing_child','prefix','bad_leaf'):
            x=copy.deepcopy(tree)
            if fault=='missing_child':x[2].pop()
            elif fault=='prefix':x[2][0][0][-1]=(x[2][0][0][-1]+1)%r
            else:leafref(x)[2]=[0,0,0]
            rejected=False
            try:audit(kind,n,r,x,[0],dict(nodes=0,leaves=0,branches=0,maxdepth=0))
            except ValueError:rejected=True
            assert rejected
            d=make_start(graph,x,max(n,r+2),name+'-'+fault,W=50_000_000,C=10_000_000)
            mm=model(d);assert mm['output'][:3]==('case','truth',0)
            rows.append(dict(key=name+'-'+fault,kind=kind,model=mm,start_sha256=hashlib.sha256(raw(d)).hexdigest()))
    (P/'UPPER-MODEL.jsonl').write_text(''.join(json.dumps(m,ensure_ascii=False,separators=(',',':'))+'\n' for m in rows))
if __name__=='__main__':main()
