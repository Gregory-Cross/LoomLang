# own model from PRICE.md; values: int | ('t',[..]) mutable-id objects | ('c',name,j,payload)
import json,sys,itertools,random
from collections import Counter
sys.setrecursionlimit(20000)
D=sys.argv[1].rstrip('/')+'/'
FAULT=sys.argv[2] if len(sys.argv)>2 else ''
class T:
    __slots__=('f',)
    def __init__(s,f): s.f=list(f)
class K:
    __slots__=('n','j','p')
    def __init__(s,n,j,p): s.n,s.j,s.p=n,j,p
class N:
    __slots__=('v',)
    def __init__(s,v): s.v=v
B=lambda n: len(bin(n))-2
BUILT={'option':2,'order':3,'truth':2}
def table(extra={'key':2}):
    d={**BUILT,**extra}
    return {k:i for i,k in enumerate(sorted(d,key=lambda k:(len(k.encode()),k.encode(),d[k])))}
R0=table()
class Stop(Exception): pass
class Purse:
    def __init__(s,W=None,C=None): s.W,s.C=W,C; s.w=s.c=0; s.log=[]
    def pay(s,tag,w,c=0):
        if s.W is not None and s.w+w>s.W: raise Stop('work',tag)
        if s.C is not None and s.c+c>s.C: raise Stop('construction',tag)
        s.w+=w; s.c+=c; s.log.append((tag,w,c))
def kd(v): return 0 if isinstance(v,N) else 1 if isinstance(v,T) else 2
def cmp(a,b): return -1 if a<b else 1 if a>b else 0
STEP=Counter()
def walk(a,b,P,R,cnt=None,memo=None):
    """returns (sign,path tuple or None, reason). cnt counts bit-level steps"""
    if FAULT=='share' and a is b: P.pay('hdr',2); return 0,None,None
    P.pay('hdr',2)
    if cnt is not None: cnt[0]+=2          # read both headers (kind test included)
    x,y=kd(a),kd(b)
    if x!=y: return cmp(x,y),(),'kind'
    def meta(p,q):
        P.pay('meta',B(p)+B(q)+1)
        if cnt is not None: cnt[0]+=min(B(p),B(q))+1 # digit pairs + verdict
        return cmp(p,q)
    if x==0:
        s=meta(B(a.v),B(b.v))
        if s: return s,(),'width'
        P.pay('scan',2*B(a.v)-(1 if FAULT=='scan' else 0))
        s=cmp(a.v,b.v)
        if cnt is not None:
            l=B(a.v); d=a.v^b.v
            cnt[0]+=2*(l if d==0 else l-d.bit_length()+1)
        return s,(() if s else None),('digits' if s else None)
    if x==1:
        s=meta(len(a.f),len(b.f))
        if s: return s,(),'arity'
        kids=list(zip(a.f,b.f))
    else:
        s=meta(R[a.n],R[b.n])
        if s: return s,(),'choice'
        s=meta(a.j,b.j)
        if s: return s,(),'ordinal'
        kids=[(a.p,b.p)]
    for i,(p,q) in enumerate(kids):
        P.pay('slot',2)
        if cnt is not None: cnt[0]+=4  # two reference reads + push + pop of a frame
        s,pa,r=walk(p,q,P,R,cnt)
        if s: return s,(i,)+pa,r
    return 0,None,None
def ask(a,b,mode,P,R=R0,cnt=None):
    s,pa,r=walk(a,b,P,R,cnt); w=P.w
    if mode=='bool': P.pay('truth',3,2); out={'case':['truth',int(s==0),[]]}
    elif s==0: out={'case':['option',0,[]]}
    else:
        for i in pa: P.pay('index',1+B(i),B(i))
        P.pay('path',sum(map(B,pa))+len(pa)+1,len(pa)+1); P.pay('wit',3,2)
        out={'case':['option',1,list(pa)]}
    return s,pa,r,out,w
def mk(x):
    if type(x) is int: return N(x)
    if type(x) is list: return T(map(mk,x))
    n,j,p=x['case']; return K(n,j,mk(p))
def shared(d,leaf=7):
    v=N(leaf)
    for _ in range(d): v=T([v,v])
    return v
def copied(d,leaf=7): return N(leaf) if d==0 else T([copied(d-1,leaf),copied(d-1,leaf)])
def T_B(v,m=None):
    m={} if m is None else m
    if id(v) in m: return m[id(v)]
    if kd(v)==0: r=(1,B(v.v))
    else:
        k=[T_B(c,m) for c in (v.f if kd(v)==1 else [v.p])]; r=(1+sum(a for a,_ in k),sum(b for _,b in k))
    m[id(v)]=r; return r
def H(v): return 1 if kd(v)==0 else 1+max((H(c) for c in (v.f if kd(v)==1 else [v.p])),default=0)
bad=0
def chk(name,ok,info=''):
    global bad; bad+=not ok
    print('ok  ' if ok else 'FAIL',name,info)
# ---- (1) archived numbers
rows=[json.loads(l) for l in open(D+'CONTROLS.jsonl')]; m=0;seen=Counter()
for r in rows:
    k=r['key']; g=r.get('grant',[None,None])
    if k=='sharing':
        a=copied(r['d']) if r['type']=='copy-copy' else shared(r['d'])
        b=a if r['type']=='alias' else shared(r['d']) if r['type']=='shared-shared' else copied(r['d'])
    elif k=='huge-prefix': a,b,g=shared(1000),shared(1000),[1000,100]
    elif k.startswith('reader'):
        p=mk([1,2]); a=T([p,p]); b=mk([[1,2],[1,2 if 'equal' in k else 3]])
    else:
        q=[p for p in json.load(open(D+'CONTROL-PREDICTIONS.json')) if p['key']==k and p['mode']==r['mode']][0]; a,b=mk(q['a']),mk(q['b'])
    P=Purse(*g); mode=r.get('mode','evidence')
    try: s,pa,re,out,w=ask(a,b,mode,P); kind='return'
    except Stop as e: kind='stop'; ax=e.args[0]
    if 'result' in r or k=='sharing':
        z=r.get('result',r.get('actual')); ok=z['kind']==kind and [P.w,P.c]==r['paid'] and (z.get('out')==out if kind=='return' else z['axis']==ax)
    else:
        z=r['actual']; ok=z['paid']==[P.w,P.c] and z['out']==out and z['sign']==s and z['reason']==re and tuple(z['path'])==pa and z['events']==len(P.log)
    m+=ok; seen[k,kind]+=1
chk('CONTROLS',m==len(rows)==110,f'{m}/{len(rows)}')
n=0
for r in map(json.loads,open(D+'ORDER.jsonl')):
    P=Purse(); s,*_=ask(mk(r['a']),mk(r['b']),'bool',P); n+=s==r['sign'] and r['paid']==[P.w,P.c]
chk('ORDER',n==169,n)
n=0;S=[json.loads(l) for l in open(D+'SEPARATORS.jsonl')]
for r in S:
    a=mk([2,2]);b=mk([3,2] if r['key']=='early' else [2,3]);P=Purse(*r.get('grant',[None,None]))
    try: ask(a,b,'evidence' if r['mode']=='evidence' else 'bool',P)
    except Stop: pass
    n+=r['paid']==[P.w,P.c]
chk('SEPARATORS paid',n==6,n)
print('     separator archived metric',S[0]['a'],'mine T,B,H',T_B(mk([2,2])),H(mk([2,2])))
n=tot=0
for r in map(json.loads,open(D+'RESULTS.jsonl')):
    t=r['task']; key=lambda x:{'case':['key',1,x]}
    if t=='trees': pairs=[(shared(6),copied(6))]
    elif t=='lists': pairs=[(mk([1,2,3,5]),mk([1,2,3,5]))]
    elif t=='matrices': pairs=[(mk([[1,2],[3,4]]),mk([[1,2],[3,4]]))]
    elif t=='checker': pairs=[(mk([7,3]),mk([7,4]))]
    elif t=='lookup': pairs=[(mk(key([1,2])),mk(key([2,1]))),(mk(key([2,1])),mk(key([2,1])))]
    else:
        A=[[1,2],[2,1],[1,2],[3,0]]; pairs=[]
        for i in range(4):
            for j in range(i):
                pairs.append((mk(A[j]),mk(A[i])))
                if A[i]==A[j]: break
    ok=len(pairs)==len(r['comparisons'])
    for (a,b),z in zip(pairs,r['comparisons']):
        P=Purse(); s,pa,re,out,w=ask(a,b,r['mode'],P); tot+=1
        ok&=[w,0]==z['walk'] and [P.w,P.c]==z['paid'] and out==z['out'] and len(P.log)==z['events']
    n+=ok
chk('RESULTS comparison invoices',n==12,f'{n}/12 rows, {tot} comparisons')
# ---- (5) all small values
base=[0,1,2,3,[]]
lev=[0,1,2,3,4,[]]
def cases(xs): return [{'case':[c,j,x]} for c,js in (('option',(0,1)),('truth',(0,1)),('key',(1,))) for j in js for x in xs]
V1=lev+cases([0,1,[]])+[[x] for x in (0,1,2,[])]+[[x,y] for x in (0,1,2,[]) for y in (0,1,[])]
V=V1+[[x] for x in V1[6:]]+[[0,x] for x in V1[6:]]+[[x,0] for x in V1[6:]]+cases(V1[21:30])
def key(v):
    if type(v) is int: return (0,v)
    if type(v) is list: return (1,len(v),[key(x) for x in v])
    c=v['case']; return (2,(len(c[0]),c[0]),c[1],key(c[2]))
uniq={json.dumps(v):v for v in V}; V=list(uniq.values()); O=[mk(v) for v in V]; KS=[key(v) for v in V]; L=len(V)
wrong=0; cnts=Counter(); ratio=0; sg=[[0]*L for _ in V]; bw=0;bc=0;worst=None; leakpos=0
for i in range(L):
    for j in range(L):
        P=Purse();c=[0];s,pa,re,out,w=ask(O[i],O[j],'evidence',P,cnt=c); sg[i][j]=s
        e=cmp(KS[i],KS[j]) if KS[i]!=KS[j] else 0
        cnts[re or 'equal']+=1
        ok=s==e and ((s==0)==(json.dumps(V[i])==json.dumps(V[j])))
        if s: # witness: values at path exist in both and differ; earlier siblings equal
            x,y=V[i],V[j]
            for q in pa:
                if type(x) is dict: x,y=x['case'][2],y['case'][2]
                else: ok&=len(x)==len(y) and x[:q]==y[:q]; x,y=x[q],y[q]
            ok&=x!=y
        wrong+=not ok
        if c[0]/w>ratio: ratio=c[0]/w;worst=(V[i],V[j],c[0],w)
        t1,b1=T_B(O[i]);t2,b2=T_B(O[j]);TT=t1+t2;BB=b1+b2;Kk=3;J=min(t1,t2)
        bw+= w>(4*Kk+9)*TT+2*BB; bc+= P.c>J*(B(TT)+1)+3 or P.w-w>2*J*(B(TT)+1)+4
chk('small values exact',wrong==0,f'{L} values {L*L} pairs wrong={wrong} kinds={dict(cnts)}')
tr=sum(1 for i in range(L) for j in range(L) if sg[i][j]<=0 for k in range(L) if sg[j][k]<=0 and sg[i][k]>0)
an=sum(sg[i][j]!=-sg[j][i] for i in range(L) for j in range(L))
chk('order laws',tr==0 and an==0,f'trans viol {tr}/{L**3} anti {an}')
chk('upper bound of PROOF',bw==0 and bc==0,f'{bw} {bc}')
print('     max steps/work',round(ratio,3),worst)
# ---- (2) sharing: random DAG vs. its full copy, all grants
rnd=random.Random(403); diff=0;N_=0;outc=Counter()
def rdag(k):
    pool=[N(rnd.randrange(4)) for _ in range(3)]+[T([])]
    for _ in range(k):
        pool.append(T([rnd.choice(pool[-4:]) for _ in range(rnd.randrange(3))]) if rnd.random()<.7 else K('option',rnd.randrange(2),rnd.choice(pool[-3:])))
    return pool[-1]
def cp(v): return N(v.v) if kd(v)==0 else T(map(cp,v.f)) if kd(v)==1 else K(v.n,v.j,cp(v.p))
def tweak(v):
    k=kd(v)
    if k==0: return N(v.v^1)
    if k==2: return K(v.n,v.j,tweak(v.p))
    if not v.f: return T([N(0)])
    i=rnd.randrange(len(v.f)); return T([tweak(c) if q==i else c for q,c in enumerate(v.f)])
for _ in range(400):
    a=rdag(7); b=a if rnd.random()<.4 else tweak(a) if rnd.random()<.8 else rdag(7)
    f=Purse();
    for mode in('bool','evidence'):
        P0=Purse(); ask(a,b,mode,P0); W,C=P0.w,P0.c
        gr=[(None,None),(W,C),(W-1,C),(W,C-1)]+[(rnd.randrange(W+1),rnd.randrange(C+1)) for _ in range(4)]
        for g in gr:
            res=[]
            for x,y in ((a,b),(cp(a),b),(a,cp(b)),(cp(a),cp(b))):
                P=Purse(*g)
                try: r=('ret',ask(x,y,mode,P))
                except Stop as e: r=('stop',e.args)
                res.append(repr((r,P.log)))
            N_+=1; diff+=len(set(res))!=1; outc[r[0]]+=1
chk('sharing invariance (result, refusal, event list)',diff==0,f'{diff}/{N_} {dict(outc)}')
# ---- exponential: exact price by DAG program, no walk
def eqprice(v,m):  # walk of v against an equal value
    if id(v) in m: return m[id(v)]
    if kd(v)==0: r=2+2*B(B(v.v))+1+2*B(v.v)
    elif kd(v)==1: r=2+2*B(len(v.f))+1+sum(2+eqprice(c,m) for c in v.f)
    else: r=2+2*B(R0[v.n])+1+2*B(v.j)+1+2+eqprice(v.p,m)
    m[id(v)]=r; return r
ok=all(eqprice(shared(d),{})==24*2**d-11 for d in (0,1,5,10,1000)); chk('price of equal by DAG, d=1000',ok,f'bits {B(eqprice(shared(1000),{}))}')
w=lambda d:3*d+ d*2 # forming cost shown separately
for d in (10,20,30,64): print('     d',d,'forming W,C (tuple.form s+j+1 / j+1 per level):',5*d,3*d,'compare with itself W',24*2**d-11)
# ---- rank depends on unrelated declarations / spelling
x=mk({'case':['option',0,[]]})
for ex in ({},{'a':1,'b':1},{'key':2},{'zz%d'%i:1 for i in range(30)}):
    P=Purse(); ask(x,x,'bool',P,R=table(ex)); print('     none=none, extra choices',len(ex),list(ex)[:3],'rank',table(ex)['option'],'paid',P.w,P.c)
for nm in ('b','zzzzzzzzz'):
    ex={nm:2,'c':1}; P=Purse(); v=K(nm,0,mk([])); ask(v,v,'bool',P,R=table(ex)); print('     rename choice',nm,'rank',table(ex)[nm],P.w,P.c)
# ---- compare price against E3 row on two naturals of equal width
for n in (1,2,8,64,1024):
    p=B(2*(2*n+2)); print('     width',n,'E3 compare',2*n+4+4*p+2*n,'proposed bool',2+2*B(n)+1+2*n+3)
# ---- event list path size on a chain
for d in (100,200,400):
    v=N(7)
    for _ in range(d): v=T([v])
    P=Purse(); ask(v,v,'evidence',P); print('     chain',d,'W',P.w,'path entries if every line carries its path',sum(3*i for i in range(d))+3*d)
# none hazard
print('     equality of two absent reads: none vs none ->',ask(x,x,'evidence',Purse())[3])
print('BAD',bad)
