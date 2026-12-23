"""usage: variants.py WORK SRC365 [--ref]. The products of the 40 starts with other multiplications written in E3, and with mul."""
import sys,copy,collections as C
from ev import *
from panel import load
W,X=sys.argv[1:3]
def build(name,ps,e):
    S={}
    def em(e,env):
        s='s%d'%len(S);S[s]=0;k=e[0]
        if k=='v':n=['local',env[e[1]]]
        elif k=='n':n=['literal',WORDS[e[1]]]
        elif k=='let':a=em(e[2],env);n=['let',a,em(e[3],{**env,e[1]:f'{name}.{s}'})]
        elif k=='cmp':a=em(('p','compare',e[1],e[2]),env);n=['case_of',a,'order',[[j,em(b,env)]for j,b in e[3].items()],em(e[4],env)if e[4]else None]
        elif k=='p':n=['prim',e[1],[em(x,env)for x in e[2:]]]
        elif k=='call':n=['call',e[1],[em(x,env)for x in e[2:]]]
        elif k=='tup':n=['tuple',[em(x,env)for x in e[1:]]]
        elif k=='get':a=em(e[1],env);n=['get',a,em(('n',e[2]),env)]
        S[s]=n;return s
    return {'parameters':ps.split(),'root':em(e,{p:f'{name}.{p}'for p in ps.split()}),'sites':S}
V=lambda x:('v',x);N=lambda i:('n',i);add=lambda a,b:('p','add',a,b);sub=lambda a,b:('p','sub',a,b);T=lambda *x:('tup',*x);G=lambda x,i:('get',V(x),i);call=lambda d,*x:('call',d,*x)
cmp=lambda a,b,arms,els=None:('cmp',a,b,arms,els);let=lambda x,a,b:('let',x,a,b)
a,b,n,s,w=map(V,'abnsw')
old=lambda top:cmp(a,b,{0:top(a,b)},top(b,a))
top1=lambda x,y:('get',call('ladmul',x,N(1),y),0)
# the author's zero tests, with factors 0 and 1 answered; same none for a factor that is no number
def unit(rest,safe=True):
    return cmp(a,N(1),{0:N(0),1:cmp(b,N(0),{},b) if safe else b,2:cmp(b,N(1),{0:N(0),1:a,2:rest})})
# ladder that stops one step earlier: called with s <= n, so the largest step needs no test
lad2=cmp0=let('q',add(s,s),cmp(V('q'),n,{2:T(w,sub(n,s))},let('t',call('ladmul',n,V('q'),add(w,w)),cmp(s,G('t',1),{2:V('t')},T(add(G('t',0),w),sub(G('t',1),s))))))
# same with doubling on the way back (Horner)
lad3=let('q',add(s,s),cmp(V('q'),n,{2:T(w,sub(n,s))},let('t',call('ladmul',n,V('q'),w),let('d',add(G('t',0),G('t',0)),cmp(s,G('t',1),{2:T(V('d'),G('t',1))},T(add(V('d'),w),sub(G('t',1),s)))))))
# with n in 2 and 3 answered by additions
def small(x,y):return cmp(x,N(3),{0:add(y,y),1:add(add(y,y),y)},top1(x,y))
# smallest step needs no pair: answer the lowest bit in the top function (n >= 2)
def low(top,x,y):  # ladder from step 2, then the rest is 0 or 1
    return let('t',call('ladmul',x,N(2),add(y,y)),cmp(G('t',1),N(0),{1:G('t',0)},add(G('t',0),y)))
OLDL=None
def renamed(f):
    import json
    f=json.loads(json.dumps(f).replace('"ladder.','"ladmul.'))
    for q in f['sites'].values():
        if q[0]=='call':q[1]='ladmul'
    return f
VAR={'the ledger':None,
 'A test for 0 and 1, old ladder':(unit(old(top1)),OLDL),
 'A0 as A, 1 times b answers b unchecked':(unit(old(top1),False),OLDL),
 'B A and a ladder that stops one step earlier':(unit(old(top1)),lad2),
 'C B, lowest bit without a pair':(unit(old(lambda x,y:low(None,x,y))),lad2),
 'D C, factors 2 and 3 by additions':(unit(old(lambda x,y:cmp(x,N(3),{0:add(y,y),1:add(add(y,y),y)},low(None,x,y)))),lad2),
 'D0 as D, 1 times b answers b unchecked':(unit(old(lambda x,y:cmp(x,N(3),{0:add(y,y),1:add(add(y,y),y)},low(None,x,y))),False),lad2),
 'E C, doubling on the way back':(unit(old(lambda x,y:let('t',call('ladmul',x,N(2),y),let('d',add(G('t',0),G('t',0)),cmp(G('t',1),N(0),{1:V('d')},add(V('d'),y)))))),lad3),
}
def change(g,nm,which):
    g=copy.deepcopy(g);D=g['definitions']
    if which=='mul':
        for f in D.values():
            for s,q in f['sites'].items():
                if q[0]=='call'and q[1]==nm:f['sites'][s]=['prim','mul',q[2]]
        return g
    if VAR[which] and nm in D:  # other callers of ladder (division) keep it
        body,l=VAR[which];D[nm]=build(nm,'a b',body)
        D['ladmul']=build('ladmul','n s w',l) if l else renamed(D['ladder'])
    return g
if __name__=='__main__':
    # same value as the ledger's product, also where a factor is no number (A0 and D0 differ there on purpose)
    import random;random.seed(365);g0=next(q[3]for q in load(X)[0]if q[0]=='0353')
    E0={'entry':'top','definitions':{**{d:g0['definitions'][d]for d in('mul','ladder')},'top':build('top','p',call('mul',('get',V('p'),0),('get',V('p'),1)))}}
    odd=[(),(3,),Case('truth',1),NONE];pairs=[(i,j)for i in range(20)for j in range(20)]+[(i,j)for i in[*odd,0,1,2,7]for j in[*odd,0,1,2,7]]+[(random.getrandbits(random.randrange(1,60)),random.getrandbits(random.randrange(1,60)))for _ in range(200)]
    for which in VAR:
        h=change(E0,'mul',which);bad=[p for p in pairs if repr(run(h,std_pool(),p)[0])!=repr(run(E0,std_pool(),p)[0])];numbad=[p for p in bad if all(type(q)is int for q in p)]
        print('  same answers on',len(pairs)-len(bad),'of',len(pairs),'pairs, numbers wrong',len(numbad),':',which)
    h=change(E0,'mul','D C, factors 2 and 3 by additions');lit=h['definitions']['ladmul']['sites'];q=next(s for s,z in lit.items()if z[:2]==['prim','sub']);lit[q][1]='add';print('  planted fault (add for sub): wrong on',sum(run(h,std_pool(),p)[0]!=p[0]*p[1]for p in pairs if all(type(q)is int for q in p)),'number pairs')
    S,_=load(X);base=None;fam=sorted({q[0]for q in S});res={};runs={}
    if '--ref'in sys.argv:from refrun import ref
    for which in[*VAR,'mul']:
        tot=[0]*3;by=C.Counter();sites=set();cases=0;agree=0
        for nn,k,f,g,pool,x,dec in S:
            nm='mul'if nn=='0353'else'nmul'
            h=change(g,nm,which);v,t,acc,_=run(h,pool,x)
            r=runs.setdefault((nn,k),(repr(v),t[0]));assert r[0]==repr(v),(which,k)
            res[which,nn,k]=t[0];tot=[p+q for p,q in zip(tot,t)];by[nn]+=t[0]
            if '--ref'in sys.argv and which!='mul'and which!='the ledger'and(nn in('0354','0360','0361')or k in('positive-2','positive-13','positive-61'))and nm in g['definitions']:
                z,*_=ref(h,x,pool,dec,k);cases+=1;agree+=[sum(q[i]for q in z.values())for i in range(3)]==t
        base=base or tot[0]
        print(f'{which:46}',tot,'of ledger',f'{100*tot[0]/base:.1f}%',dict(by),f'reference {agree}/{cases}'if cases else'')
    print('saving of mul against each, W and % : all / without 0353 / median start')
    import statistics
    for which in VAR:
        d={q:(res[(which,)+q],res[('mul',)+q])for q in runs}
        def pc(k):o=sum(d[q][0]for q in k);m=sum(d[q][1]for q in k);return o-m,round(100*(o-m)/o,1)
        print(f'{which:46}',pc(d),pc([q for q in d if q[0]!='0353']),round(statistics.median(100*(o-m)/o for o,m in d.values()),2),'worse with mul:',[q[1]for q,(o,m)in d.items()if m>o])
    print('single starts, W: '+' / '.join(z.split()[0] if z!='the ledger'else'ledger'for z in[*VAR,'mul']))
    for q in[('0353','positive-2'),('0353','positive-13'),('0353','positive-61'),('0353','positive-199'),('0354','P07'),('0361','harmonic'),('0361','two-equations'),('0360','P03')]:print(' ',*q,*[res[(z,)+q]for z in[*VAR,'mul']])
