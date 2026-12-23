"""Exact full-funded model of bound E3 graphs and mechanically transformed E4 graphs."""
import fraction_base as fb
from fraction_base import Case,z,bt,h,pack,unpack,display
from fractions import Fraction
from pathlib import Path
from collections import Counter
import json,copy,hashlib,sys,fcntl,os,signal,time
sys.setrecursionlimit(50000)
D=Path(__file__).resolve().parent
ROOT=D.parent/'inputs'/'dot-deliveries'
def locate(n):return next(ROOT.glob('*-'+str(n).zfill(4)+'-*'))
def load(p):return json.loads(p.read_bytes())
def enc(d):return (json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n').encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def show(v):return v if type(v)==int else display(v)
def poolval(pool,l):
    v=pool[l]
    if type(v)==int:return v
    if v[0]=='tuple':return tuple(poolval(pool,x) for x in v[1])
    if v[0]=='case':return Case(v[1],v[3],poolval(pool,v[4]))
    if v[0]=='natural':return int(v[2][::-1],2)
    raise ValueError(v)
NEW={'mul','divmod','shl','shr','and','or','xor'}
def primitive(op,x,y):
    if type(x)!=int or type(y)!=int:return Case('option',0,()),h(x)+h(y)+1,0
    a,b=bt(x),bt(y);m=max(a,b);p=bt(2*(a+b+2))
    if op=='mul':
        v=x*y;return v,4*(a+b)+8*p+2*a*b,bt(v)
    if op=='divmod':
        if y==0:return (0,x),a+b+4,3
        q,r=divmod(x,y);R=a+4
        if a<b:return (q,r),a+b+3*R+8*p,a+4
        B=b+1;K=a-b+1
        return (q,r),a+b+R+B+8*p+2*B+2*K*(3*B+1)+2*b+3,3+bt(q)+bt(r)
    if op=='shl':
        assert b<=20,'shift cap';R=a+(1<<b)-1;p=bt(2*(R+2));v=x<<y
        return v,a+b+R+4*p+b+1+R,bt(v)
    if op=='shr':
        p=bt(2*(a+2));v=x>>y
        if b>bt(a):return v,a+b+1+4*p+1,1
        R=max(1,a-(0 if b==1 else 1<<(b-1)))
        return v,a+b+R+4*p+b+R,bt(v)
    if op=='and':v=x&y;R=min(a,b)
    elif op=='or':v=x|y;R=m
    elif op=='xor':v=x^y;R=m
    else:raise ValueError(op)
    return v,a+b+R+4*p+2*(m+1),bt(v)
class Meter(fb.Meter):
    def __init__(self,doc,cap=10000000):
        self.doc=doc;self.W=self.C=self.E=0;self.rows=Counter();self.cap=cap;self.cache={};self.pools={}
    def pay(self,row,w,c):
        self.E+=1
        if self.E>self.cap:raise RuntimeError('event-cap')
        self.W+=w;self.C+=c
    def entry(self,payload):
        self.pay('entry',1,0);return self.call(self.doc['program']['entry'],[payload])
    def call(self,d,args):
        k=(d,tuple(args));a=(self.W,self.C,self.E)
        if k in self.cache:
            v,w,c,e=self.cache[k];self.W+=w;self.C+=c;self.E+=e
            if self.E>self.cap:raise RuntimeError('event-cap')
            return v
        v=super().call(d,args)
        if len(self.cache)<100000:
            self.cache[k]=(v,self.W-a[0],self.C-a[1],self.E-a[2])
        return v
    def eval(self,d,s,env):
        op,*a=self.doc['program']['definitions'][d]['sites'][s]
        if op=='literal':
            self.pay('literal',1,0)
            if a[0] not in self.pools:self.pools[a[0]]=poolval(self.doc['pool'],a[0])
            return self.pools[a[0]]
        if op=='prim' and a[0] in NEW:
            x,y=(self.eval(d,c,env) for c in a[1]);v,w,c=primitive(a[0],x,y);self.pay(a[0],w,c);return v
        return super().eval(d,s,env)
    def price(self):return [self.W,self.C,self.E]
# Definition constructors directly emit resolved trees from tiny expression notation.
V=lambda x:('v',x);L=lambda x:('l',x);P=lambda op,a,b:('prim',op,a,b)
C=lambda name,*args:('call',name,args);G=lambda a,i:('get',a,L(i));T=lambda *args:('tuple',args)
B=lambda v,a,b:('let',v,a,b)
Q=lambda a,b,lo,eq,hi:('caseof',P('compare',a,b),[(0,None,lo),(1,None,eq),(2,None,hi)])
Z=L('zero');I=L('one')
def define(doc,name,params,body):
    sites={}
    def walk(e,sc):
        k='e'+str(len(sites));sites[k]=None;op,*a=e
        def E(x):return walk(x,sc)
        if op=='v':n=['local',sc[a[0]]]
        elif op=='l':n=['literal',a[0]]
        elif op=='prim':n=['prim',a[0],[E(a[1]),E(a[2])]]
        elif op=='call':n=['call',a[0],[E(x) for x in a[1]]]
        elif op=='get':n=['get',E(a[0]),E(a[1])]
        elif op=='tuple':n=['tuple',[E(x) for x in a[0]]]
        elif op=='let':n=['let',E(a[1]),walk(a[2],{**sc,a[0]:name+'.'+k})]
        elif op=='caseof':
            n=['case_of',E(a[0]),'order',[[j,walk(b,{**sc,**({v:name+'.'+k+'.b'+str(i)} if v else {})})] for i,(j,v,b) in enumerate(a[1])],None]
        else:raise ValueError(op)
        sites[k]=n;return k
    ps=params.split();r=walk(body,{p:name+'.'+p for p in ps})
    doc['program']['definitions'][name]={'parameters':ps,'root':r,'sites':sites}
def children(n):
    if n[0]=='let':return n[1:]
    if n[0]=='prim':return n[2]
    if n[0]=='get':return n[1:]
    if n[0]=='length':return n[1:]
    if n[0]=='case':return n[3:]
    if n[0]=='call':return n[2]
    if n[0]=='tuple':return n[1]
    if n[0]=='case_of':return [n[1],*[r[1] for r in n[3]],*([n[4]] if n[4] is not None else [])]
    return []
a,b,n,d,w=map(V,('a','b','n','d','w'))
def rewrite(old,kind):
    out=copy.deepcopy(old);defs=out['program']['definitions']
    if kind=='system':
        # Same direct future-Mul body, no loop. Keep all validation.
        define(out,'mul','a b',P('mul',a,b));del defs['mulLoop']
        return out
    define(out,'nmul','a b',P('mul',a,b))
    # All remaining calls to ladder with literal weight one use divmod directly.
    for fn,f in defs.items():
        if fn=='ladder':continue
        for site,node in list(f['sites'].items()):
            if node[0]=='call' and node[1]=='ladder':
                assert f['sites'][node[2][2]]==['literal','one'],(fn,node)
                f['sites'][site]=['prim','divmod',node[2][:2]]
        used=set()
        def walk(s):
            if s in used:return
            used.add(s)
            for c in children(f['sites'][s]):walk(c)
        for r in [f['root']] if 'root' in f else [r['body'] for r in f['rules']]:walk(r)
        f['sites']={s:n for s,n in f['sites'].items() if s in used}
    del defs['ladder']
    if 'q_rem' in defs:define(out,'q_rem','n d',G(P('divmod',n,d),'one'))
    return out
def docs():
    out={}
    for kind,num in [('integer',303),('fraction',310),('polynomial',313)]:
        old=load(locate(num)/'PROGRAM.json');out[kind]=(old,rewrite(old,kind))
    src=load(locate(270)/'START-SOLUTION.json')
    # Original graph has only the constant pool needed by written literals; keep full input catalogue too? 
    # Select declared literal closure (not example operand payloads), so new input can share content.
    labels=set()
    def include(l):
        if l in labels:return
        labels.add(l);v=src['pool'][l]
        if type(v)==list:
            if v[0]=='tuple':
                for k in v[1]:include(k)
            elif v[0]=='case':include(v[4])
    for f in src['program']['definitions'].values():
        for site in f['sites'].values():
            if site[0]=='literal':include(site[1])
    for l in src['builtin_pool']:include(l)
    old={k:src[k] for k in ('program','declarations','pool','builtin_pool')};old['pool']={k:v for k,v in src['pool'].items() if k in labels}
    out['system']=(old,rewrite(old,'system'))
    return out
def start(doc,payload,W,C,key,profile):
    pool=copy.deepcopy(doc['pool']);by={poolval(pool,k):k for k in pool}
    counts=dict(doc['declarations']);counts.update(order=3,option=2,truth=2)
    def install(v):
        if v in by:return by[v]
        if type(v)==int:assert v>=0;val=v
        elif isinstance(v,Case):val=['case',v.ch,counts[v.ch],v.j,install(v.v)]
        else:val=['tuple',[install(x) for x in v]]
        k='pnew'+str(len(pool))
        assert k not in pool;by[v]=k;pool[k]=val;return k
    label=install(payload)
    return {'batch':'DOT0316','start':key,'context':{'admission':'dot0316','admission_map':'dot0316-map','build':'dot-study','descriptors':{'canonical':'K0','hash':'H0','profile':profile},'export':'b','program':'arithmetic-libraries','schedule':'no-external-interruption','scope':'serial-root'},'pool':pool,'admissions':{'input':label},'offered':['input'],'grant':{'W':W,'C':C},'declarations':doc['declarations'],'program':doc['program'],'selection':[doc['program']['entry'],'entry',1],'builtin_pool':doc['builtin_pool']}
def cmd(doc,ch,op,payload):
    # Use written order from exact previous operation declaration.
    ops={'zcmd':['fromnat','neg','add','sub','cmp','mul','div','size','check'],
         'qcmd':['fromint','read','neg','add','sub','mul','cmp','inv','div','gcd','harmeach','harmfinal','checkadd','checkmul','solve'],
         'pcmd':['add','sub','mul','scale','eval','eq','sos','ns','nestedadd','nestedmul']}
    return Case(ch,ops[ch].index(op),payload)
def ipay(op,args):
    if op=='fromnat':p=args[0]
    elif op in ('neg','size'):p=z(args[0])
    else:p=tuple(map(z,args))
    return cmd(None,'zcmd',op,p)
def q(x):r=Fraction(x);return (z(r.numerator),r.denominator)
def fpay(op,p):return cmd(None,'qcmd',op,p)
def ppay(op,p):return cmd(None,'pcmd',op,p)
def signed(x):return Case('signed',int(x<0),abs(x))
def spay(A,b,n,cert):
    def vec(x):return tuple(map(signed,x))
    c=Case('certificate',0,(cert[1],vec(cert[2]))) if cert[0]=='solution' else Case('certificate',1,vec(cert[1]))
    return (len(A),n,tuple(vec(row) for row in A),vec(b),c)
def list_(xs):
    r=()
    for x in reversed(list(xs)):r=(x,r)
    return r
def poly(xs):return list_((e,q(c)) for e,c in sorted(xs.items()) if c)
def padd(a,b):
    r=a.copy()
    for e,c in b.items():r[e]=r.get(e,Fraction(0))+c
    return {e:c for e,c in r.items() if c}
def pmul(a,b):
    r={}
    for e,c in a.items():
        for f,d in b.items():
            g=tuple(x+y for x,y in zip(e,f));r[g]=r.get(g,Fraction(0))+c*d
    return {e:c for e,c in r.items() if c}
def OK(v):return Case('pout',0,v)
def predrows():
    for kind,num in [('integer',303),('fraction',310),('polynomial',313)]:
        # prior input panels in original order, polynomial complete ordinary rows (197).
        seen=set()
        for p in sorted(locate(num).glob('PREDICTIONS-*.jsonl')):
            for line in p.read_text().splitlines():
                r=json.loads(line)
                if r.get('observer','ordinary')!='ordinary' or r['key'] in seen:continue
                seen.add(r['key'])
                if kind=='integer':p0=ipay(r['op'],r['args'])
                elif kind=='fraction':p0=fpay(r['op'],unpack(r['payload']))
                else:p0=ppay(r['op'],unpack(r['payload']))
                # retain 500 integer and fraction, selecting deterministic operation-balanced split below
                yield kind,r['key'],p0,r['shown'],[r['W'],r['C'],r['E']],r['op']
    for f in sorted(locate(270).glob('SYSTEMS-*.jsonl')):
        for line in f.read_text().splitlines():
            r=json.loads(line);p=spay(r['A'],r['b'],r['n'],r['certificate'])
            yield 'system',str(r['id']),p,'truth.1(⟨⟩)',r['price']+[r['paid_events']],r['kind']
def panel():
    all_=list(predrows())
    for kind in ['integer','fraction','system']:
        data=[r for r in all_ if r[0]==kind]
        # Equal stride across full prior panel, 500 exactly. At least one long class; harmonic selected may reach cap.
        for i in range(500):yield data[(i*(len(data)-1))//499]
    data=[r for r in all_ if r[0]=='polynomial'];assert len(data)==197
    yield from data
    # 303 new exact distinct two-term polynomial operations; same documented API.
    for i in range(303):
        e=(i%7,(i//7)%7,(i//49)%7)
        a={(0,0,0):Fraction(i+1,2),e:Fraction(-1,3)};b={(1,0,0):Fraction(2,3),(0,1,1):Fraction(1)}
        op=['add','mul','sub'][i%3]
        v=padd(a,b) if op=='add' else pmul(a,b) if op=='mul' else padd(a,{f:-c for f,c in b.items()})
        yield 'polynomial','new-'+str(i),ppay(op,(poly(a),poly(b))),show(OK(poly(v))),None,op
def curves():
    # Fixed width points bracket historical 40 decimal digit ceiling; integer and fractional larger rows are desk only.
    for w in [1,2,3,4,8,16,32,64,96,128,133,160,192,256,384,512,768,1024,1536,2048]:
        x=(1<<w)-1;y=max(1,(1<<w)-3)
        for j,(op,args) in enumerate([('mul',[x,y]),('mul',[0,x]),('mul',[x,1]),('div',[x,1]),('div',[x,y])]):
            v=x*y if args==[x,y] and op=='mul' else args[0]*args[1] if op=='mul' else divmod(*args)
            want=show(z(v)) if op=='mul' else show(tuple(map(z,v)))
            tag=f'{op}-{j}-{w}'
            yield 'integer',tag,ipay(op,args),want,None,'curve'
        A=Fraction(x,1<<w);Bq=Fraction((1<<w)+1,1<<w)
        yield 'fraction',f'fraction-mul-{w}',fpay('mul',(q(A),q(Bq))),show(Case('qout',0,q(A*Bq))),None,'envelope-fraction'
    # Small exact educational dense systems of ones, witness z=ones, d=1; no solver or generated large search instance.
    for n in [1,2,4,6,8,12,16,24,32,48,64,96,128,160,192]:
        A=[[1]*n for _ in range(n)];b=[n]*n
        yield 'system',f'dense-{n}',spay(A,b,n,['solution',1,[1]*n]),'truth.1(⟨⟩)',None,'envelope-system'
    # Square of a univariate support, coefficient ones; bounded list sizes preserve simple expected convolution.
    for n in [1,2,3,4,6,8,12,16,24,32,48,64,96]:
        a={(i,0,0):Fraction(1) for i in range(n)}
        b={(i,0,0):Fraction(1) for i in range(n)}
        yield 'polynomial',f'square-{n}',ppay('mul',(poly(a),poly(b))),show(OK(poly(pmul(a,b)))),None,'envelope-polynomial'
def gcd_doc():
    doc={'program':{'entry':'main','definitions':{}},'declarations':[['gcmd',2]],'pool':{'zero':0,'one':1,'empty':['tuple',[]]},'builtin_pool':[]}
    eq=lambda x,y,yes,no:Q(x,y,no,yes,no)
    sh=lambda x:P('shr',x,I)
    even=lambda x,yes,no:eq(P('and',x,I),Z,yes,no)
    define(doc,'division','a b',eq(b,Z,a,C('division',b,G(P('divmod',a,b),'one'))))
    diff=lambda x,y:P('sub',x,y)
    bothodd=Q(a,b,C('stein',a,sh(diff(b,a))),a,C('stein',sh(diff(a,b)),b))
    core=even(a,even(b,P('shl',C('stein',sh(a),sh(b)),I),C('stein',sh(a),b)),even(b,C('stein',a,sh(b)),bothodd))
    define(doc,'stein','a b',eq(a,Z,b,eq(b,Z,a,core)))
    # top-level input (arm,a,b), arm natural 0 Euclid else 1 Stein.
    t=V('t')
    define(doc,'main','t',eq(G(t,'zero'),Z,C('division',G(t,'one'),G(t,'two')),C('stein',G(t,'one'),G(t,'two'))))
    doc['pool']['two']=2
    return doc
def gcdpanel():
    import math
    for w in [1,2,4,8,16,32,64,128,256,512,1024]:
        # Fibonacci family selected by width threshold; no search beyond elementary deterministic recurrence.
        a,b=1,1
        while bt(a)<w:a,b=a+b,a
        for name,x,y in [('equal',(1<<w)-1,(1<<w)-1),('powtwo',1<<(w-1),max(1,1<<(max(0,w//2-1)))),('fib',a,b),('near',(1<<w)-1,max(1,(1<<w)-3)),('one',(1<<w)-1,1)]:
            for arm in [0,1]:yield f'gcd-{w}-{name}-{arm}',(arm,x,y),math.gcd(x,y),w,name,arm
def runrow(kind,key,payload,expected,recorded,cohort,ds):
    row={'kind':kind,'key':key,'payload':pack(payload) if not(kind=='system' and cohort=='envelope-system' and int(key.split('-')[-1])>=24) else ['dense-ones',int(key.split('-')[-1])],'expected':expected,'cohort':cohort,'prior':recorded}
    for arm,doc in zip(['old','new'],ds[kind]):
        m=Meter(doc)
        try:
            signal.alarm(20);got=m.entry(payload);s=show(got)
            row[arm]={'answer':s,'price':m.price(),'match':s==expected or (type(s)==int and type(expected)==str and str(s)==expected)}
            if arm=='old' and recorded is not None:row[arm]['prior_price_match']=m.price()==recorded
            raw=enc(start(doc,payload,*m.price()[:2],kind+'-'+key,'a3b-pair' if arm=='old' else 'a4-pair'))
            row[arm].update(sha256=sha(raw),bytes=len(raw))
        except (RuntimeError,RecursionError,MemoryError,TimeoutError) as e:
            row[arm]={'incomplete':str(e),'prefix':m.price()}
        finally:signal.alarm(0)
    return row
def limit_handler(signum,frame):raise TimeoutError('model-wall-cap')
def main():
    signal.signal(signal.SIGALRM,limit_handler)
    ds=docs()
    for kind,arms in ds.items():
        for arm,doc in zip(['old','new'],arms):(D/f'{kind}-{arm}-program.json').write_bytes(enc(doc))
    gd=gcd_doc();(D/'gcd-program.json').write_bytes(enc(gd))
    counts=Counter()
    rows=list(panel());assert Counter(r[0] for r in rows)=={k:500 for k in ds}
    # Native candidate panel uses fixed first representative per library and selected operation categories, not data-dependent score.
    # All 2000 exact model rows; native replay budget separately declared.
    for mode,data in [('panel',rows),('curves',list(curves()))]:
        todo=list(enumerate(data))
        while todo:
            with open(os.environ['LOOM_LOCK'],'a+b') as lk:
                fcntl.flock(lk,fcntl.LOCK_EX);beg=time.monotonic();nn=0
                while todo and nn<100 and (nn==0 or time.monotonic()-beg<4):
                    i,(kind,key,payload,expected,prior,cohort)=todo.pop(0);nn+=1
                    r=runrow(kind,key,payload,expected,prior,cohort,ds)
                    with (D/f'{mode}-{i//25:03}.jsonl').open('a') as f:f.write(json.dumps(r,ensure_ascii=False,separators=(',',':'))+'\n')
                    counts[mode+':'+kind]+=1
                    if any(not r[a].get('match') or not r[a].get('prior_price_match',True) for a in ['old','new']):print('NONPASS',kind,key,{a:{k:v for k,v in r[a].items() if k not in ('answer','sha256')} for a in ['old','new']},flush=True)
                    if i%50==0:print(mode,i,kind,key,flush=True)
    for i,(key,payload,want,w,name,arm) in enumerate(gcdpanel()):
        with open(os.environ['LOOM_LOCK'],'a+b') as lk:
            fcntl.flock(lk,fcntl.LOCK_EX);m=Meter(gd);got=m.entry(payload);raw=enc(start(gd,payload,*m.price()[:2],key,'a4-pair'))
        r=dict(key=key,payload=pack(payload),expected=want,price=m.price(),match=got==want,width=w,family=name,arm=arm,sha256=sha(raw),bytes=len(raw))
        with (D/f'gcd-{i//50:02}.jsonl').open('a') as f:f.write(json.dumps(r,separators=(',',':'))+'\n')
        if got!=want:print('GCD NONPASS',key)
    print('FINISHED',counts,flush=True)
if __name__=='__main__':main()
