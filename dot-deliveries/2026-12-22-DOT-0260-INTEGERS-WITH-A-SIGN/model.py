"""Bounded E3 candidate mathematical interpreter. No repository imports."""
from pathlib import Path
from collections import Counter, defaultdict
import csv,json,sys,hashlib,time
D=Path(__file__).resolve().parent
B=json.loads((D/'PROGRAM.json').read_text())
defs=B['program']['definitions']
counts={'zsign':2,'zcmd':7,'order':3,'truth':2,'option':2}
OPS=['zadd','zsub','zmul','zcmp','neg','abs','zdiv']
def iscase(x):return isinstance(x,tuple) and len(x)==3 and isinstance(x[0],str)
def isnat(x):return type(x)==int and x>=0
def istuple(x):return isinstance(x,tuple) and not iscase(x)
def bits(x):assert isnat(x);return max(1,x.bit_length())
def h(x):return bits(x) if isnat(x) else 1
NONE=('option',0,())
def encode(x):return ('zsign',int(x<0),abs(x))
def decode(x):
    assert iscase(x) and x[0]=='zsign' and x[1] in (0,1) and isnat(x[2]) and not(x[1] and x[2]==0),x
    return -x[2] if x[1] else x[2]
def mathdiv(x,y):
    if not y:return 0,x
    q,r=divmod(x,abs(y));return (q if y>0 else -q),r
def mathematical(oper,x,y):
    return {'zadd':lambda:x+y,'zsub':lambda:x-y,'zmul':lambda:x*y,'zcmp':lambda:(x>y)-(x<y)+1,
            'neg':lambda:-x,'abs':lambda:abs(x),'zdiv':lambda:mathdiv(x,y)}[oper]()
def result(oper,z):
    if oper=='zcmp':assert z[0]=='order' and z[2]==();return z[1]
    if oper=='zdiv':assert istuple(z) and len(z)==2;return tuple(decode(i) for i in z)
    return decode(z)
def validate():
    assert B['program']['entry']=='main' and len(defs['main']['parameters'])==1
    assert len(B['declarations'])==2 and dict(B['declarations'])=={'zsign':2,'zcmd':7}
    for d,definition in defs.items():
        p=definition['parameters'];s=definition['sites'];seen=set()
        assert p and len(set(p))==len(p) and all(x and x!='entry' for x in p)
        def check(i,scope):
            assert i in s and i not in seen
            seen.add(i);e=s[i];k=e[0]
            if k=='local':assert e[1] in scope
            elif k=='literal':assert e[1] in B['pool']
            elif k=='let':check(e[1],scope);check(e[2],scope|{d+'.'+i})
            elif k=='call':
                assert e[1] in defs and len(e[2])==len(defs[e[1]]['parameters'])>0
                for a in e[2]:check(a,scope)
            elif k=='case':
                assert 0<=e[2]<counts[e[1]];check(e[3],scope)
            elif k=='case_of':
                check(e[1],scope);assert e[3] is not None and e[4] is None
                assert [x[0] for x in e[3]]==list(range(counts[e[2]]))
                for pos,(_,a) in enumerate(e[3]):check(a,scope|{d+'.'+i+'.b'+str(pos)})
            elif k=='tuple':
                for a in e[1]:check(a,scope)
            elif k in ('prim','get'):
                if k=='prim':assert e[1] in ('add','sub','compare') and len(e[2])==2
                children=e[2] if k=='prim' else e[1:]
                for a in children:
                    t=a
                    while s[t][0]=='let':t=s[t][2]
                    # E3 B14 direct/leading-let analysis forbidden.
                    assert s[t][0]!='case_of'
                    check(a,scope)
            else:raise AssertionError(e)
        check(definition['root'],{d+'.'+a for a in p})
        assert seen==set(s)
    return len(defs),sum(len(d['sites']) for d in defs.values())
def price(k,vs):
    if k in ('entry','literal','local','call'):return (1,0)
    if k=='case':return h(vs[0])+2,2
    if k=='tuple':return sum(h(x) for x in vs)+len(vs)+1,len(vs)+1
    if k=='get':
        t,i=vs
        return (2+bits(i),0) if istuple(t) and isnat(i) and i<len(t) else (h(t)+h(i)+1,0)
    a,b=vs
    if not(isnat(a) and isnat(b)):return h(a)+h(b)+1,0
    A,B=bits(a),bits(b);m=max(A,B);p=bits(2*(A+B+2))
    if k=='add':return A+B+3*(m+1)+4*p,bits(a+b)
    if k=='sub':return A+B+A+4*p+2*(m+1),bits(max(a-b,0))
    if k=='compare':return A+B+4+4*p+(2*m if A==B else 0),2
    raise AssertionError(k)
class E3:
    def __init__(self,cmd):
        self.w=self.c=self.paid=self.lets=self.analyses=self.calls=self.activations=0
        self.hits=self.misses=self.positions=0
        self.used=set();self.intern=set();self.events=Counter();self.maxdepth=0
        def seed(v):
            if iscase(v):seed(v[2])
            elif istuple(v):
                for x in v:seed(x)
            else:assert isnat(v)
            self.intern.add(v)
        for x in [0,1,(),NONE,cmd]:seed(x)
        self.seed_count=len(self.intern)
    def pay(self,k,vs,value=None):
        w,c=price(k,vs);self.paid+=1;self.w+=w;self.c+=c;self.events[k]+=1
        if c:
            if value in self.intern:self.hits+=1
            else:self.misses+=1;self.intern.add(value)
        return self.paid
    def run(self,cmd):
        self.pay('entry',[]);return self.invoke('main',[cmd],1)[0]
    def invoke(self,d,vs,depth):
        self.activations+=1;self.maxdepth=max(self.maxdepth,depth)
        definition=defs[d]
        return self.eval(d,definition['root'],{d+'.'+a:v for a,v in zip(definition['parameters'],vs)},depth)
    def eval(self,d,i,env,depth):
        e=defs[d]['sites'][i];k=e[0];ev=lambda i:self.eval(d,i,env,depth)
        if k=='literal':return {'empty':(),'none':NONE,'n0':0,'n1':1}[e[1]],self.pay(k,[])
        if k=='local':return env[e[1]],self.pay(k,[])
        if k=='let':
            v,_=ev(e[1]);self.lets+=1
            return self.eval(d,e[2],{**env,d+'.'+i:v},depth)
        if k=='case_of':
            v,_=ev(e[1]);self.analyses+=1
            if not iscase(v) or v[0]!=e[2]:raise AssertionError('outside case on admitted canonical domain')
            pos=next(j for j,(n,_) in enumerate(e[3]) if n==v[1])
            return self.eval(d,e[3][pos][1],{**env,d+'.'+i+'.b'+str(pos):v[2]},depth)
        if k=='call':
            obtained=[ev(a) for a in e[2]]
            vs=[a for a,_ in obtained]; origins=[t for _,t in obtained]
            assert len(set(origins))==len(origins) and all(0<t<=self.paid and t not in self.used for t in origins)
            self.used.update(origins);self.positions+=len(origins);self.calls+=1
            ticket=self.pay('call',vs)
            v,_=self.invoke(e[1],vs,depth+1)
            return v,ticket
        if k=='case':
            v,_=ev(e[3]);z=(e[1],e[2],v);return z,self.pay(k,[v],z)
        if k=='tuple':
            vs=[ev(a)[0] for a in e[1]];z=tuple(vs);return z,self.pay(k,vs,z)
        if k=='get':
            t,j=(ev(a)[0] for a in e[1:])
            assert istuple(t) and isnat(j) and j<len(t), (t,j)
            return t[j],self.pay(k,[t,j])
        if k=='prim':
            a,b=(ev(i)[0] for i in e[2]);k=e[1];assert isnat(a) and isnat(b)
            z=a+b if k=='add' else max(a-b,0) if k=='sub' else ('order',(a>b)-(a<b)+1,())
            return z,self.pay(k,[a,b],z)
        raise AssertionError(k)
# Draft B14 and canonical content checks; no admission-map creation.
print('python',sys.version)
print('graph',validate())
stats=defaultdict(Counter); totals=Counter(); maximums=defaultdict(Counter)
with (D/'RUNS.csv').open('w',newline='') as f:
    w=csv.writer(f);w.writerow(['operation','x','y','result','W','C','paid','activations','lets','analyses','call_positions','construction_hits','construction_misses','logical_depth'])
    for j,oper in enumerate(OPS):
        pairs=((x,None) for x in range(-30,31)) if oper in ('neg','abs') else ((x,y) for x in range(-30,31) for y in range(-30,31))
        for x,y in pairs:
            cmd=('zcmd',j,encode(x) if y is None else (encode(x),encode(y)))
            M=E3(cmd);actual=result(oper,M.run(cmd));want=mathematical(oper,x,y)
            assert actual==want,(oper,x,y,actual,want)
            assert M.calls+1==M.activations and M.positions==len(M.used)
            assert len(M.intern)==M.seed_count+M.misses and M.hits+M.misses<=M.paid
            d={'runs':1,'W':M.w,'C':M.c,'paid':M.paid,'activations':M.activations,'lets':M.lets,'analyses':M.analyses,'call_positions':M.positions,'construction_hits':M.hits,'construction_misses':M.misses}
            stats[oper].update(d);totals.update(d)
            for k,v in d.items():maximums[oper][k]=max(maximums[oper][k],v)
            maximums[oper]['logical_depth']=max(maximums[oper]['logical_depth'],M.maxdepth)
            w.writerow([oper,x,y,json.dumps(actual,separators=(',',':')),M.w,M.c,M.paid,M.activations,M.lets,M.analyses,M.positions,M.hits,M.misses,M.maxdepth])
# Separate quotient representation arithmetic, with redundant representatives.
# Canonical normalization is defined using truncated subtraction, not Python signed subtraction.
def norm(p,n):return max(p-n,0),max(n-p,0)
def posneg(x):return max(x,0),max(-x,0)
def vpair(z):return z[0]-z[1]
def eqpair(a,b):return a[0]+b[1]==a[1]+b[0]
def q_div(a,b):
    p,n=norm(*a);u,v=norm(*b);m=p+n;d=u+v
    if d==0:return (0,0),(p,n)
    q,r=divmod(m,d)
    if n and r:q+=1;r=d-r
    return ((q,0) if bool(n)==bool(v) else (0,q)),(r,0)
qcounts=Counter()
for x in range(-30,31):
    p,n=posneg(x)
    for shift in range(4):
        a=(p+shift,n+shift)
        assert norm(*a)==(p,n)
        assert vpair(norm(a[1],a[0]))==-x
        assert sum(norm(*a))==abs(x)
        qcounts['unary']+=3
    for y in range(-30,31):
        r,s=posneg(y)
        for i in range(4):
            for j in range(4):
                a=(p+i,n+i);b=(r+j,s+j);A,B=a;C,E=b
                addp=norm(A+C,B+E);subp=norm(A+E,B+C);mulp=norm(A*C+B*E,A*E+B*C)
                assert vpair(addp)==x+y and vpair(subp)==x-y and vpair(mulp)==x*y
                assert min(addp)==min(subp)==min(mulp)==0
                assert eqpair(a,b)==(x==y)
                assert ((A+E>B+C)-(A+E<B+C))==((x>y)-(x<y))
                q,rem=q_div(a,b);assert (vpair(q),vpair(rem))==mathdiv(x,y)
                qcounts['pair_signed_operations']+=6;qcounts['representative_pairs']+=1
# Mathematical signed builtin candidate has exact sign bit and magnitude key;
# representations and operations are not executable E3 additions to the evaluator.
# Check normalization and atomic result size rule on the same signed domain.
for x in range(-30,31):
    for y in range(-30,31):
        for z in [x+y,x-y,x*y]:
            sign=int(z<0);m=abs(z);assert (sign,m)==(encode(z)[1],encode(z)[2]);assert 1+bits(m)>=2
            qcounts['builtin_result_size_controls']+=1
R={'source_graph':{'definitions':len(defs),'sites':sum(len(d['sites']) for d in defs.values())},
 'program_sha256':hashlib.sha256((D/'PROGRAM.json').read_bytes()).hexdigest(),
 'per_operation':stats,'max_per_run':maximums,'totals':totals,'quotient_controls':qcounts,'status':'author mathematical model only'}
(D/'RESULTS.json').write_text(json.dumps(R,indent=2)+'\n')
print(json.dumps(R,indent=2))
