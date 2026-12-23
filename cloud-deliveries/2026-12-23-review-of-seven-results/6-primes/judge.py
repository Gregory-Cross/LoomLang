"""usage: judge.py DELIVERY UNNOTICED.jsonl OUT.jsonl PART PARTS. The unnoticed damaged programs on a large labelled set:
corpus.py, and A every prime < 1500 with the least and the largest generator (primes < 60: every generator);
B, for faults in addmod, mmul, mmstep, pow, powstep: every n < 64 and n = 64,72,81,96,108,125,128, every g < n, all true factors of n-1 with their children. Only inputs that come to the damaged site are run (reach.py).
unsound: a false statement gets a positive answer. incomplete: a right claim doesn't get its answer. loose: a wrong certificate
of a true statement is accepted. noend: more than 40000 calls. odd: another value than the documented no. none: no difference."""
import json,sys,collections,time
from interp import *;from quick import *;import faults,corpus,spec,reach
from corpus import CL,NODE,rows
def gens(n):
    fs=[a for a,_ in spec.factor(n-1)];ok=lambda g:all(pow(g,(n-1)//a,n)!=1 for a in fs)
    if n<60: return [g for g in range(2,n) if ok(g)]
    return [next(g for g in range(2,n) if ok(g)),next(g for g in range(n-1,1,-1) if ok(g))]
def sets():
    C=corpus.corpus()
    A=[((n,CL(0,NODE(g,rows(n)))),'prime') for n in range(3,1500) if spec.is_prime(n) for g in gens(n)]
    big=[64,72,81,96,108,125,128]
    B=[]
    for n in list(range(4,64))+big:
        r=rows(n)
        for g in range(2,n): x=(n,CL(0,NODE(g,r)));B.append((x,corpus.expected(x)))
    return C,A,B
if __name__=='__main__':
    b,un,out,i,n=sys.argv[1:];i,n=int(i),int(n);t=time.time()
    p=json.load(open(b+'/PROGRAM-E3.json'));C,A,B=sets();X=C+A+B;q=Quick(p)
    r=[q.run(x) for x,_ in X];assert all(label(v)==e for (v,_),(_,e) in zip(r,X))
    R=reach.sites(p,[x for x,_ in X])
    U=[json.loads(l) for l in open(un)];want={tuple(u[:4]) for k,u in enumerate(U) if k%n==i};tot=collections.Counter();runs=0
    f=open(out,'w')
    for d,s,k,tx,df in faults.faults(p):
        if (d,s,k,tx) not in want: continue
        m=q.damaged(d,df);ex={};c=collections.Counter();lim=len(X) if d in('addmod','mmul','mmstep','pow','powstep') else len(C)+len(A)
        for j in R.get((d,s),[]):
            if j>=lim: break
            x,e=X[j];a=label(m.run(x,40000)[0]);runs+=1
            if a==e: continue
            z='noend' if a=='stop' else 'incomplete' if e!='refused' else 'odd' if a=='odd' else 'unsound' if not corpus.truth(x,a) else 'loose'
            c[z]+=1;y=json.dumps(corpus.js(x),separators=(',',':'))
            if z not in ex or len(y)<len(ex[z][0]): ex[z]=[y,e,a]
            if c['unsound']>60 or c['noend']>60: break
        z=next((z for z in('unsound','incomplete','loose','odd','noend') if z in ex),'none');tot[z]+=1
        f.write(json.dumps([d,s,k,tx,z,dict(c),ex])+'\n')
    print(f'part {i}/{n}: inputs {len(C)}+{len(A)}+{len(B)}, healthy most calls {max(c for _,c in r)}, runs {runs};',dict(tot),'s',round(time.time()-t),flush=True)
