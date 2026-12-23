"""Finite, mathematical successful-grant desk model of the two generated graphs."""
from pathlib import Path
from functools import lru_cache
import json,hashlib,csv,sys
P=Path(__file__).resolve().parent
sys.setrecursionlimit(5000)
EMPTY=('tuple',)
def tag(c,j,p=EMPTY):return ('case',c,j,p)
NONE=tag('option',0)
TRUE=tag('truth',1);FALSE=tag('truth',0)
def tup(*x):return ('tuple',*x)
LIT={'zero':0,'one':1,'two':2,'three':3,'true':TRUE,'false':FALSE}
def nat(x):return type(x) is int and x>=0
def tupQ(x):return type(x) is tuple and len(x)>0 and x[0]=='tuple'
def caseQ(x):return type(x) is tuple and len(x)==4 and x[0]=='case'
def bw(x):assert nat(x);return max(1,x.bit_length())
def h(x):return bw(x) if nat(x) else 1
def fee(op,x,y):
    if op not in ('add','sub','compare','mul','divmod'):raise ValueError(op)
    if not nat(x) or not nat(y):
        assert op in ('add','sub','compare')
        return NONE,h(x)+h(y)+1,0
    a,b=bw(x),bw(y);m=max(a,b);p=bw(2*(a+b+2))
    if op=='compare':return tag('order',0 if x<y else 1 if x==y else 2),a+b+4+4*p+(2*m if a==b else 0),2
    if op=='add':z=x+y;return z,a+b+3*(m+1)+4*p,bw(z)
    if op=='sub':z=max(x-y,0);return z,a+b+a+4*p+2*(m+1),bw(z)
    if op=='mul':z=x*y;R=a+b;return z,a+b+R+8*p+2*(a*b+R),bw(z)
    assert y>0
    q,r=divmod(x,y);K=max(1,a-b+1);L=min(a,b);R=3+K+L
    return tup(q,r),a+b+R+8*p+2*R+(b+1+8*a*(b+1) if a>=b else 0),3+bw(q)+bw(r)
# q,w,c,paid,activations,depth. Model compositions, no wire/identity state.
def ret(v,w=0,c=0,n=0,a=0,d=0):return (v,w,c,n,a,d)
def combine(v,parts,w=0,c=0,n=0,a=0,d=0):
    for p in parts:w+=p[1];c+=p[2];n+=p[3];a+=p[4];d=max(d,p[5])
    return ret(v,w,c,n,a,d)
def pat_match(p,v,env,f,rule):
    if p[0]=='var':env[f'{f}.r{rule}.{p[1]}']=v;return True
    if not(caseQ(v) and v[1:3]==tuple(p[1:3])):return False
    return pat_match(p[3][0],v[3],env,f,rule) if p[3] else v[3]==EMPTY
class Graph:
    def __init__(self,program):
        self.prog=program
        defs=program['definitions'];self.defs=defs
        self.scopecheck()
        self.runf=lru_cache(maxsize=20000)(self._runf)
    def scopecheck(self):
        for f,d in self.defs.items():
            sites=d['sites'];visited=set()
            def walk(k,scope):
                assert k in sites and k not in visited,(f,k)
                visited.add(k);v=sites[k];o=v[0]
                if o=='local':assert v[1] in scope,(f,k,v,scope)
                elif o=='literal':assert v[1] in LIT
                elif o=='let':
                    walk(v[1],scope);walk(v[2],scope|{f+'.'+k})
                elif o=='case_of':
                    assert v[2]=='truth' and sorted(j for j,b in v[3])==[0,1] and v[4] is None
                    walk(v[1],scope)
                    for i,(j,b) in enumerate(v[3]):walk(b,scope|{f+'.'+k+'.b'+str(i)})
                else:
                    kids=v[2] if o in ('call','prim') else v[1] if o=='tuple' else v[1:]
                    if o=='call':
                        assert v[1] in self.defs and len(kids)==len(self.defs[v[1]]['parameters'])>0
                    if o in ('call','prim','get','length'):
                        assert all(sites[c][0]=='local' for c in kids)
                        assert len({sites[c][1] for c in kids})==len(kids)
                    for c in kids:walk(c,scope)
            if 'root' in d:
                walk(d['root'],{f+'.'+p for p in d['parameters']})
            else:
                assert len(d['rules'])>0
                def variables(p):
                    return [p[1]] if p[0]=='var' else sum([variables(x) for x in p[3]],[])
                for i,r in enumerate(d['rules']):
                    vv=sum([variables(x) for x in r['patterns']],[])
                    assert len(r['patterns'])==len(d['parameters']) and len(set(vv))==len(vv)
                    walk(r['body'],{f'{f}.r{i}.{p}' for p in vv})
                assert all(p[0]=='var' for p in d['rules'][-1]['patterns'])
            assert visited==set(sites)
    def _runf(self,f,args):
        d=self.defs[f];assert len(d['parameters'])==len(args)
        if 'root' in d:r=self.ev(f,d['sites'],d['root'],{f+'.'+p:v for p,v in zip(d['parameters'],args)})
        else:
            for i,rule in enumerate(d['rules']):
                env={}
                if all(pat_match(p,v,env,f,i) for p,v in zip(rule['patterns'],args)):
                    r=self.ev(f,d['sites'],rule['body'],env);break
            else:raise AssertionError('unmatched')
        return (r[0],r[1],r[2],r[3],r[4]+1,r[5]+1)
    def ev(self,f,sites,k,env):
        v=sites[k];o=v[0]
        def ev(s):return self.ev(f,sites,s,env)
        if o=='local':return ret(env[v[1]],1,0,1)
        if o=='literal':return ret(LIT[v[1]],1,0,1)
        if o=='let':
            a=ev(v[1]);b=self.ev(f,sites,v[2],dict(env,**{f+'.'+k:a[0]}));return combine(b[0],(a,b))
        if o=='case_of':
            a=ev(v[1]);s=a[0]
            if not(caseQ(s) and s[1]==v[2]):return combine(NONE,[a])
            for idx,(j,b) in enumerate(v[3]):
                if s[2]==j:
                    r=self.ev(f,sites,b,dict(env,**{f+'.'+k+'.b'+str(idx):s[3]}));return combine(r[0],(a,r))
            assert v[4] is None;return combine(NONE,[a])
        if o=='call':
            a=[ev(s) for s in v[2]];b=self.runf(v[1],tuple(x[0] for x in a))
            return combine(b[0],a+[b],1,0,1)
        if o=='prim':
            a=[ev(s) for s in v[2]];z,w,c=fee(v[1],*(x[0] for x in a));return combine(z,a,w,c,1)
        if o=='tuple':
            a=[ev(s) for s in v[1]];z=tup(*(x[0] for x in a))
            return combine(z,a,sum(h(x[0]) for x in a)+len(a)+1,len(a)+1,1)
        if o=='length':
            a=ev(v[1]);s=a[0]
            if tupQ(s):j=len(s)-1;return combine(j,[a],1+bw(j),bw(j),1)
            return combine(NONE,[a],h(s)+1,0,1)
        if o=='get':
            a,b=ev(v[1]),ev(v[2]);s,i=a[0],b[0]
            if tupQ(s) and nat(i) and i<len(s)-1:return combine(s[i+1],[a,b],2+bw(i),0,1)
            return combine(NONE,[a,b],h(s)+h(i)+1,0,1)
        raise ValueError(v)
    def run(self,c):
        r=self.runf('main',(c,))
        return (r[0],r[1]+1,r[2],r[3]+1,r[4],r[5])
# Small elementary trial division independent of checker.
def prime(n):
    return n>=2 and all(n%d for d in range(2,n) if d*d<=n)
def factors(n):
    out=[];d=2
    while d*d<=n:
        while n%d==0:out.append(d);n//=d
        d+=1
    if n>1:out.append(n)
    return out
def list_c(xs):
    t=tag('factors',0)
    for x in reversed(xs):t=tag('factors',1,tup(x,t))
    return t
def base():return tag('pratt',0)
def node(p,a,cs):return tag('pratt',1,tup(p,a,list_c(cs)))
@lru_cache(None)
def certificate(p):
    assert prime(p)
    if p==2:return base()
    qs=factors(p-1)
    a=next(a for a in range(2,p) if pow(a,p-1,p)==1 and all(pow(a,(p-1)//q,p)!=1 for q in set(qs)))
    return node(p,a,[certificate(q) for q in qs])
def composite_cert(n):
    assert not prime(n) and n>2
    qs=factors(n-1)
    # Ordinary intentionally wrong mathematical claim: take first base passing Fermat
    # if one exists, otherwise base 2. Keep complete positive factor witnesses.
    a=next((a for a in range(2,n) if pow(a,n-1,n)==1),2)
    return node(n,a,[certificate(q) for q in qs]),a
def start(program,cert,pair):
    pool={};intern={}
    def add(x,name=None):
        if x in intern:return intern[x]
        if nat(x):item=x
        elif tupQ(x):item=['tuple',[add(k) for k in x[1:]]]
        else:
            assert caseQ(x)
            item=['case',x[1],{'option':2,'order':3,'truth':2,'pratt':2,'factors':2}[x[1]],x[2],add(x[3])]
        label=name if name is not None else 'v'+str(len(pool))
        assert label not in pool
        pool[label]=item;intern[x]=label
        return label
    add(EMPTY,'empty');add(NONE,'none')
    for k,v in LIT.items():add(v,k)
    root=add(cert)
    return dict(batch='DOT0262',start='prime3',context=dict(admission='desk-admission',admission_map='desk-map',build='desk-model-only',
       descriptors=dict(canonical='K0',hash='H0',profile='a3b-pair'),export='b',program='pratt-check',schedule='no-external-interruption',scope='serial-root'),
       pool=pool,admissions={'input':root},offered=['input'],grant={'W':pair[0],'C':pair[1]},declarations=[['pratt',2],['factors',2]],program=program,
       selection=['main','entry',1],builtin_pool=['empty','none'])
composites=[4,6,8,9,10,12,15,21,25,27,33,35,49,55,65,77,85,91,121,143,169,221,341,403,561,1105,1729,2465,2821,2993]
assert len(composites)==len(set(composites))==30 and all(not prime(n) for n in composites)
def malformed():
    return [
       ('noncert',4),('base-payload',tag('pratt',0,1)),('node-payload',tag('pratt',1,tup(3,2))),
       ('wrong-kind-p',tag('pratt',1,tup(EMPTY,2,list_c([base()])))),
       ('wrong-kind-a',tag('pratt',1,tup(3,EMPTY,list_c([base()])))),
       ('a-too-small',node(3,1,[base()])),('a-outside',node(3,3,[base()])),('p-too-small',node(2,2,[base()])),
       ('missing-factor',node(5,2,[base()])),('extra-factor',node(3,2,[base(),base()])),
       ('unsorted-factor',node(7,3,[certificate(3),base()])),
       ('factor-tag-payload',tag('pratt',1,tup(3,2,tag('factors',0,1)))),
       ('factor-node-short',tag('pratt',1,tup(3,2,tag('factors',1,tup(base()))))),
       ('nested-invalid',node(7,3,[base(),node(3,1,[base()])]))]
def run():
    g1=json.loads((P/'PROGRAM-E3.json').read_bytes());g2=json.loads((P/'PROGRAM-FUTURE-NOT-E3.json').read_bytes());models=[Graph(g1),Graph(g2)]
    primes=list(filter(prime,range(2,2000)));larger=list(filter(prime,range(2000,3000)))[:20]
    cases=[('prime',n,certificate(n),True) for n in primes]+[('larger-prime',n,certificate(n),True) for n in larger]+[('composite',n,composite_cert(n)[0],False) for n in composites]+[('malformed-'+label,0,c,False) for label,c in malformed()]
    total=0
    rows=[];groups={};allvals=[]
    for k,p,c,expected in cases:
        results=[]
        for engine in models:
            r=engine.run(c);assert (r[0]==TRUE)==expected,(k,p,r)
            total+=r[3]
            assert total<=120_000_000,'CAPPED: total paid event budget'
            assert r[5]<=2000,'CAPPED: activation depth'
            results.append(dict(accept=r[0]==TRUE,W=r[1],C=r[2],paid=r[3],activations=r[4],depth=r[5]))
        rows.append({'class':k,'number':p,'certificate':c,'E3':results[0],'future':results[1]})
        if k not in groups:groups[k]=dict(count=0,E3_W=0,future_W=0,E3_paid=0,future_paid=0,max_W_E3=0,max_W_future=0)
        z=groups[k];z['count']+=1
        for name,r in zip(('E3','future'),results):
            z[name+'_W']+=r['W'];z[name+'_paid']+=r['paid'];z['max_W_'+name]=max(z['max_W_'+name],r['W'])
    (P/'RUNS.json').write_text(json.dumps(rows,separators=(',',':'))+'\n')
    c3=certificate(3);r3=models[0].run(c3)
    (P/'START-3.json').write_text(json.dumps(start(g1,c3,r3[1:3]),separators=(',',':'))+'\n')
    result={'primes_under_2000':len(primes),'larger_primes':larger,'composites':composites,'malformed_count':len(malformed()),'cases':len(cases),'model_runs':len(cases)*2,'total_modeled_paid':total,'groups':groups,'start_3':dict(W=r3[1],C=r3[2],paid=r3[3],activations=r3[4],depth=r3[5]),'cache':[{k:v for k,v in x.runf.cache_info()._asdict().items()} for x in models]}
    (P/'RESULTS.json').write_text(json.dumps(result,indent=2)+'\n')
    print(sys.version); print(json.dumps(result,indent=2))
if __name__=='__main__':run()
