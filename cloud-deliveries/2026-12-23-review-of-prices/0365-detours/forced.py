"""usage: forced.py WORK SRC365. Refusals of the first programs; equal arms that `else` would write once; 0/1 answers compared with 1 again."""
import sys,json,copy,collections as C
from ev import *
from panel import load
from refrun import ref
from sample import out
W,X=sys.argv[1:3];S,at=load(X)
print('1. the first programs (R0): same inputs, reference evaluator, and my evaluator, which does not know rule B14')
for card,m in(('0354',{'PROGRAM-snf.json':'PROGRAM-snf-R0.json','PROGRAM-ob.json':'PROGRAM-ob-R0.json'}),('0359',{'PROGRAM.json':'PROGRAM-R0.json'})):
    dif=C.Counter();no=ok=0;msg=set();add=0
    for n,k,f,g,pool,x,dec in S:
        if n!=card:continue
        a=json.load(open(at(n)+'/'+m[f]));h=a.get('program',a);acc,size,last,err=ref(h,x,pool,dec,k);no+=size==0 and b'live primitive operand'in err;msg.add(err.decode().strip()[:110])
        acc,size,last,err=ref(g,x,pool,dec,k);ok+=size>0
        v0,t0,_,_=run(h,pool,x);v,t,ac,_=run(g,pool,x);assert repr(v0)==repr(v);add+=t[0]-t0[0]
    print('  ',card,'R0 refused before entry',no,', repaired version runs',ok,', the repair costs',add,'W over its six starts;',msg)
graphs={}
for n,k,f,g,*_ in S:graphs[n,f]=g
print('2. written sites in a further copy of an equal arm of the same analysis (binders renamed)')
allc=allt=0;ladd=0
for q,g in graphs.items():
    cut=0
    for d,f in g['definitions'].items():
        Z=f['sites']
        def text(s,env):
            z=Z[s];o=z[0]
            if o=='local':return env.get(z[1],z[1])
            if o=='literal':return("'",z[1])
            if o=='let':return(o,text(z[1],env),text(z[2],{**env,f'{d}.{s}':('b',len(env))}))
            if o=='case_of':return(o,z[2],text(z[1],env),tuple((j,text(t,{**env,f'{d}.{s}.b{i}':('b',len(env))}))for i,(j,t)in enumerate(z[3])),z[4]and text(z[4],env))
            if o in('call','prim'):return(o,z[1],*[text(t,env)for t in z[2]])
            if o=='tuple':return(o,*[text(t,env)for t in z[1]])
            if o=='case':return(o,z[1],z[2],text(z[3],env))
            return(o,*[text(t,env)for t in z[1:]])
        def size(s,merge):
            z=Z[s];o=z[0]
            if o in('local','literal'):return 1
            if o=='case_of':
                arms={}
                for i,(j,t)in enumerate(z[3]):arms.setdefault(text(t,{f'{d}.{s}.b{i}':'payload'})if merge else j,[]).append(t)
                # an else has no payload: arms that read it cannot be merged; one else serves one class
                c=[(len(v)-1)*size(v[0],merge)for t,v in arms.items()if'payload'not in str(t)]
                return 1+size(z[1],merge)+sum(size(t,merge)for v in arms.values()for t in v)-(max(c,default=0)if merge else 0)
            kids=z[2]if o in('call','prim')else z[1]if o=='tuple'else[z[3]]if o=='case'else z[1:]
            return 1+sum(size(t,merge)for t in kids)
        for r in([f['root']]if'root'in f else[u['body']for u in f['rules']]):cut+=size(r,0)-size(r,1)
    tot=sum(len(f['sites'])for f in g['definitions'].values());allc+=cut;allt+=tot;print('  ',*q,cut,'of',tot)
print('   together',allc,'of',allt)
print('3. compare(p, one) where p can only be 0 or 1 (a predicate written as a number)')
by=C.Counter();num=C.Counter();br=C.Counter()
for n,k,f,g,pool,x,dec in S:
    D=g['definitions'];P={d for d in D}
    def leaf(d,s):
        z=D[d]['sites'][s];o=z[0]
        if o=='literal':return z[1]in('zero','one')
        if o=='let':return leaf(d,z[2])
        if o=='case_of':return all(leaf(d,t)for _,t in z[3])and(z[4]is None or leaf(d,z[4]))
        if o=='call':return leaf(d,z[2][0])if z[1]in('bridge','f_bridge')else z[1]in P
        return False
    while 1:
        Q={d for d in P if all(leaf(d,r)for r in([D[d]['root']]if'root'in D[d]else[u['body']for u in D[d]['rules']]))}
        if Q==P:break
        P=Q
    _,t,acc,_=run(g,pool,x)
    for d,f_ in D.items():
        Z=f_['sites']
        for s,z in Z.items():
            if z[0]=='prim'and z[1]=='compare'and Z[z[2][1]]==['literal','one']and Z[z[2][0]][0]=='call'and leaf(d,z[2][0]):
                w=sum(v[0]for(a,b_,r),v in acc.items()if a==d and b_ in(s,z[2][1]));by[n]+=w;num[n]+=sum(v[2]for(a,b_,r),v in acc.items()if a==d and b_==s)
print('   events',dict(num),sum(num.values()),'; W with the read of 1',dict(by),sum(by.values()))
print('4. both rewrites carried out on all 40 starts')
def prune(D):
    for d,f in D.items():
        Z=f['sites'];keep={};todo=[f['root']]if'root'in f else[u['body']for u in f['rules']]
        while todo:
            s=todo.pop();z=keep[s]=Z[s];o=z[0]
            todo+=[]if o in('local','literal')else z[2]if o in('call','prim')else z[1]if o=='tuple'else[z[3]]if o=='case'else[z[1]]+[t for _,t in z[3]]+([z[4]]if z[4]else[])if o=='case_of'else z[1:]
        f['sites']=keep
def merge(g):
    g=copy.deepcopy(g)
    for d,f in g['definitions'].items():
        Z=f['sites']
        def text(s,env):
            z=Z[s];o=z[0]
            if o=='local':return env.get(z[1],z[1])
            if o=='literal':return("'",z[1])
            if o=='let':return(o,text(z[1],env),text(z[2],{**env,f'{d}.{s}':('b',len(env))}))
            if o=='case_of':return(o,z[2],text(z[1],env),tuple((j,text(t,{**env,f'{d}.{s}.b{i}':('b',len(env))}))for i,(j,t)in enumerate(z[3])),z[4]and text(z[4],env))
            return(o,*[text(t,env)if isinstance(t,str)and t in Z and not(o in('call','prim','case')and i==0)else tuple(text(q,env)for q in t)if isinstance(t,list)else t for i,t in enumerate(z[1:])])
        todo=[[s,z]for s,z in Z.items()if z[0]=='case_of'and z[4]is None];new={}
        for s,z in todo:
            c={}
            for i,(j,t)in enumerate(z[3]):c.setdefault(text(t,{f'{d}.{s}.b{i}':'payload'}),[]).append((i,j,t))
            c=[v for t,v in c.items()if len(v)>1 and'payload'not in str(t)]
            if c:
                v=max(c,key=len);rest=[(i,j,t)for i,(j,t)in enumerate(z[3])if(i,j,t)not in v]
                if all(i==q or not any(y==['local',f'{d}.{s}.b{i}']for y in Z.values())for q,(i,j,t)in enumerate(rest)):new[s]=['case_of',z[1],z[2],[[j,t]for _,j,t in rest],v[0][2]]
        Z.update(new)
    prune(g['definitions']);return g
def truth(g):
    g=copy.deepcopy(g);D=g['definitions'];P=set(D)
    def leaf(d,s):
        z=D[d]['sites'][s];o=z[0]
        return z[1]in('zero','one')if o=='literal'else leaf(d,z[2])if o=='let'else all(leaf(d,t)for _,t in z[3])and(z[4]is None or leaf(d,z[4]))if o=='case_of'else(leaf(d,z[2][0])if z[1]in('bridge','f_bridge')else z[1]in P)if o=='call'else False
    while 1:
        Q={d for d in P if all(leaf(d,r)for r in([D[d]['root']]if'root'in D[d]else[u['body']for u in D[d]['rules']]))}
        if Q==P:break
        P=Q
    lit=set()
    def mark(d,s):
        z=D[d]['sites'][s];o=z[0]
        if o=='literal':lit.add((d,s))
        elif o=='let':mark(d,z[2])
        elif o=='case_of':[mark(d,t)for _,t in z[3]]
        elif o=='call'and z[1]in('bridge','f_bridge'):mark(d,z[2][0])
    for d in P:[mark(d,r)for r in([D[d]['root']]if'root'in D[d]else[u['body']for u in D[d]['rules']])]
    for d,f in D.items():
        Z=f['sites']
        for s,z in list(Z.items()):
            if z[0]=='case_of'and Z[z[1]][0]=='prim'and Z[z[1]][1]=='compare':
                a,b_=Z[z[1]][2]
                if Z[b_]==['literal','one']and Z[a][0]=='call'and leaf(d,a):
                    mark(d,a);arm=dict(map(tuple,z[3]));Z[s]=['case_of',a,'truth',[[0,arm[0]],[1,arm[1]]],None]
    for d,s in lit:D[d]['sites'][s]=['literal',{'zero':'false','one':'true'}[D[d]['sites'][s][1]]]
    prune(D);return g
tr=lambda v:v.t if isinstance(v,Case)and v.n=='truth'else v
a=b=0;A=B=0;cut=0;done=set()
for n,k,f,g,pool,x,dec in S:
    v,t,_,_=run(g,pool,x);m=merge(g);v1,t1,_,_=run(m,pool,x);a+=repr(v)==repr(v1)and t==t1
    if(n,f)not in done:done.add((n,f));cut+=sum(len(q['sites'])for q in g['definitions'].values())-sum(len(q['sites'])for q in m['definitions'].values())
    u=truth(g);v2,t2,_,_=run(u,pool,x);b+=repr(tr(v))==repr(tr(v2));A+=t[0]-t2[0]
    if k in('P01','OB','positive-13','P02','harmonic','P03'):
        for h,w in((m,t1),(u,t2)):
            z,size,last,err=ref(h,x,pool,dec,k);B+=[sum(q[i]for q in z.values())for i in range(3)]==w or print(k,last[:200],err[:200])or 0
print('   equal arms written once: same result, W, C, E on',a,'starts; sites removed',cut)
N=16
print('   answers truth.0/truth.1 in place of 0/1: same result (1 read as truth.1) on',b,'starts; W saved',A,'; reference evaluator agrees on',B,'of',N,'runs')
