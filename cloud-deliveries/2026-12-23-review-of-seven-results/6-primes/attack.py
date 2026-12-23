"""usage: attack.py DELIVERY [NBOX]. Is a composite accepted as prime by the delivered program?
Box: every n < NBOX, g in 0..n+2, every sequence of rows (q,e,t,child), q,t in 0..n+1, e in 0..5, child = leaf or an accepted
certificate of q. Sequences of any length: a copy of the program whose `rows` returns the product instead of the last test gives
each step (prev,acc) -> (q,acc'); all states that can be reached are walked. An acceptance is confirmed on the whole program.
Targeted: see kinds() below."""
import json,sys,copy,time,math,collections
from interp import *;from quick import *;import spec,corpus
from corpus import CL,NODE,LEAF,rows,cert
p=json.load(open(sys.argv[1]+'/PROGRAM-E3.json'));N=int(sys.argv[2]) if len(sys.argv)>2 else 24
def box(prog,N):
    v=copy.deepcopy(prog);X=json.loads(json.dumps(v['definitions']['rows']).replace('"rows','"rowx'));v['definitions']['rowx']=X;S=X['sites'];root=S['s0'];end=root[3][1][1]
    acc=S[S[end][1]][2][0];root[3][1][1]=acc                    # i = len: give back acc
    step=Quick(v);full=Quick(prog);good={};n_steps=0;t0=time.time()
    for n in range(0,N):
        if label(full.run((n,CL(0,LEAF)))[0])=='prime': good[n]=LEAF
        for g in range(0,n+3):
            seen={(1,1):()};todo=[(1,1)]
            while todo:
                pr,ac=todo.pop()
                for q in range(0,n+2):
                    for e in range(0,6):
                        for t in range(0,n+2):
                            for ch in {LEAF,good.get(q,LEAF)}:
                                n_steps+=1;step.left[0]=CALLS;r=(q,e,t,ch)
                                a=step.ns['f_rowx'](n,n-1 if n else 0,g,(r,),0,pr,ac,1)
                                if type(a) is int and (q,a) not in seen: seen[q,a]=seen[pr,ac]+(r,);todo.append((q,a))
            for (q,a),rs in seen.items():
                if n not in good and label(full.run((n,CL(0,NODE(g,rs))))[0])=='prime': good[n]=NODE(g,rs)
    P=[n for n in range(N) if spec.is_prime(n)]
    return n_steps,[n for n in good if n not in P],[n for n in P if n not in good],round(time.time()-t0,1)
print('box n <',N,'| (rows tried, composites accepted, primes lost, s) =',box(p,N),flush=True)
bad=copy.deepcopy(p);D=bad['definitions']['prime'];s=[s for s,n in D['sites'].items() if n[0]=='case_of' and n[2]=='order' and D['sites'][D['sites'][n[1]][2][0]][:2]==['call','pow']][0];D['sites'][s]=['literal','true']
print('planted: last power test gone, n < 10:',box(bad,10),flush=True)
def kinds():
    comp=lambda n:n>3 and not spec.is_prime(n)
    yield 'Carmichael < 20000',[n for n in range(3,20000,2) if comp(n) and all(e==1 and (n-1)%(q-1)==0 for q,e in spec.factor(n))]
    yield 'base 2 or 3 pseudoprimes < 5000',[n for n in range(4,5000) if comp(n) and (pow(2,n-1,n)==1 or pow(3,n-1,n)==1)]
    yield 'prime powers < 3000',sorted(q**k for q in range(2,55) if spec.is_prime(q) for k in range(2,12) if q**k<3000)
    yield 'products of a prime and factors of its own certificate',sorted({m for n in range(5,120) if spec.is_prime(n) for q,_ in spec.factor(n-1) for m in(n*q,n*n,(n-1),n*(n-1)+n) if comp(m)})
    yield 'all composites < 300',[n for n in range(4,300) if comp(n)]
def tries(n):
    U=[g for g in range(2,min(n,3000)) if pow(g,n-1,n)==1][:40];G=dict.fromkeys(U+[2,3,5,n-2,n-1,n+1,n+2]);R=rows(n);fs=[q for q,_ in spec.factor(n)]
    for g in G:
        yield NODE(g,R);yield NODE(g,R[1:]);yield NODE(g,R[:1])
        for i,(q,e,t,c) in enumerate(R):
            yield NODE(g,R[:i]+[(q,1,t,c)]+R[i+1:]);yield NODE(g,R[:i]+[(q,e,1,c)]+R[i+1:]);yield NODE(g,R[:i]+[(q**e,1,(n-1)//q**e,c)]+R[i+1:])
        yield NODE(g,[(n-1,1,1,cert(n-1))]);yield NODE(g,[(n,1,1,LEAF)]);yield NODE(g,[(q,1,(n-1)//q,cert(q)) for q in fs])
    for q in fs: yield cert(q)
    yield LEAF
q=Quick(p);c=collections.Counter();t=time.time()
for name,L in kinds():
    k=f=0
    for n in L:
        for x in dict.fromkeys(tries(n)):
            k+=1;f+=x.t==1 and pow(x.v[0],n-1,n)==1
            a=label(q.run((n,CL(0,x)))[0]);c[a]+=1
            if a!='refused': print('NOT REFUSED',n,a,corpus.js(x))
    print(name,'| numbers',len(L),'| certificates',k,'| with g^(n-1)=1:',f,flush=True)
print(dict(c),'s',round(time.time()-t,1))
