"""Reader 2's own evaluators of the written program graphs (no code of the author).
priced(prog, x): plain walk of the graph, counts work, construction, events. Prices from E3-b / E4-b as stated in PROOF.md.
Fast(prog): translates each definition to a Python function (values only, memo). The two are compared in test_interp.py."""
import sys
sys.setrecursionlimit(20000)
class K:                                  # a case: choice, number, payload
    __slots__=('ch','t','v','h')
    def __init__(s,ch,t,v): s.ch=ch;s.t=t;s.v=v;s.h=hash((ch,t,v))
    def __hash__(s): return s.h
    def __eq__(s,o): return s is o or (isinstance(o,K) and s.h==o.h and (s.ch,s.t,s.v)==(o.ch,o.t,o.v))
    def __repr__(s): return f'{s.ch}.{s.t}({s.v})'
LT,EQ,GT=(K('order',i,()) for i in range(3)); NONE=K('option',0,()); T=K('truth',1,()); F=K('truth',0,())
CONST={'zero':0,'one':1,'two':2,'three':3,'four':4,'empty':(),'true':T,'false':F,'none':NONE,
 'prime':K('prime',0,()),'composite':K('composite',0,()),'unknown':K('unknown',0,())}
class Touched(Exception): pass
class S:                                  # a stand-in: any use of its value raises Touched
    def __init__(s,n): s.n=n
bl=lambda n: n.bit_length() or 1
def compare(a,b):
    if type(a) is int and type(b) is int: return LT if a<b else EQ if a==b else GT
    if type(a) is S or type(b) is S: raise Touched
    return NONE
def add(a,b):
    if type(a) is int and type(b) is int: return a+b
    if type(a) is S or type(b) is S: raise Touched
    return NONE
def sub(a,b):
    if type(a) is int and type(b) is int: return a-b if a>b else 0
    if type(a) is S or type(b) is S: raise Touched
    return NONE
def mul(a,b):
    if type(a) is int and type(b) is int: return a*b
    if type(a) is S or type(b) is S: raise Touched
    return NONE
def dm(a,b):
    if type(a) is int and type(b) is int: return divmod(a,b) if b else (0,a)
    if type(a) is S or type(b) is S: raise Touched
    return NONE
def length(a):
    if type(a) is tuple: return len(a)
    if type(a) is S: raise Touched
    return NONE
def get(a,i):
    if type(a) is S or type(i) is S: raise Touched
    return a[i] if type(a) is tuple and type(i) is int and i<len(a) else NONE
OPS={'compare':compare,'add':add,'sub':sub,'mul':mul,'divmod':dm}

def h(x): return bl(x) if type(x) is int else 1
def price(op,x,y,z):
    a,b=h(x),h(y)
    if type(x) is not int or type(y) is not int: return a+b+1,0
    m=max(a,b);p=bl(2*(a+b+2))
    if op=='add': return a+b+3*(m+1)+4*p,bl(z)
    if op=='sub': return a+b+a+4*p+2*(m+1),bl(z)
    if op=='compare': return a+b+4+4*p+(2*m if a==b else 0),2
    if op=='mul': return 4*(a+b)+8*p+2*a*b,bl(z)
    q,r=z;c=3+bl(q)+bl(r)
    if a<b: return a+b+3*(a+4)+8*p,c
    B=b+1;k=a-b+1
    return a+b+a+4+B+8*p+2*B+2*k*(3*B+1)+2*b+3,c
def priced(prog,x,cap=10**6):
    acct=[1,0,1]; D=prog['definitions']           # entry costs 1 work
    def pay(w,c):
        acct[0]+=w;acct[1]+=c;acct[2]+=1
        if acct[2]>cap: raise OverflowError('event cap')
    def ev(d,s,env):
        while True:
            n=D[d]['sites'][s];k=n[0]
            if k=='local': pay(1,0);return env[n[1]]
            if k=='literal': pay(1,0);return CONST[n[1]]
            if k=='let': env={**env,d+'.'+s:ev(d,n[1],env)};s=n[2];continue
            if k=='call':
                a=[ev(d,c,env) for c in n[2]];pay(1,0);d=n[1]
                env={d+'.'+p:v for p,v in zip(D[d]['parameters'],a)};s=D[d]['root'];continue
            if k=='case_of':
                v=ev(d,n[1],env)
                if not(isinstance(v,K) and v.ch==n[2]): return NONE
                j=[i for i,b in enumerate(n[3]) if b[0]==v.t][0]
                env={**env,f'{d}.{s}.b{j}':v.v};s=n[3][j][1];continue
            if k=='tuple':
                a=tuple(ev(d,c,env) for c in n[1]);pay(sum(map(h,a))+len(a)+1,len(a)+1);return a
            if k=='length':
                a=ev(d,n[1],env);r=length(a)
                pay(1+(bl(r) if type(r) is int else h(a)),bl(r) if type(r) is int else 0);return r
            if k=='get':
                a=ev(d,n[1],env);i=ev(d,n[2],env);pay(h(a)+h(i)+1,0);return get(a,i)
            if k=='prim':
                a,b=[ev(d,c,env) for c in n[2]];z=OPS[n[1]](a,b);pay(*price(n[1],a,b,z));return z
            raise ValueError(k)
    e=prog['entry']
    v=ev(e,D[e]['root'],{e+'.'+D[e]['parameters'][0]:x})
    return v,acct[0],acct[1],acct[2]

class Fast:
    """hook: name of a definition whose recursive calls return ('CALL',args) instead of running, or None"""
    def __init__(self,prog,hook=None):
        D=prog['definitions'];src=['import functools'];self.hook=hook
        for d,df in D.items():
            sites=df['sites'];ctr=[0];names={}
            nm=lambda b: names.setdefault(b,'v%d'%len(names))
            for p in df['parameters']: nm(d+'.'+p)
            out=[]
            def ex(s,ind):                         # emits statements, gives an expression for the value
                n=sites[s];k=n[0];pad='    '*ind
                if k=='local': return nm(n[1])
                if k=='literal': return 'c_'+n[1]
                if k=='prim': a,b=[ex(c,ind) for c in n[2]];return tmp(f"o_{n[1]}({a},{b})",pad)
                if k=='length': return tmp(f'length({ex(n[1],ind)})',pad)
                if k=='get': a=ex(n[1],ind);return tmp(f'get({a},{ex(n[2],ind)})',pad)
                if k=='tuple': return tmp('('+''.join(ex(c,ind)+',' for c in n[1])+')',pad)
                if k=='call':
                    a=','.join(ex(c,ind) for c in n[2])
                    return tmp((f"('CALL',({a},))" if n[1]==hook==d else f'f_{n[1]}({a})'),pad)
                if k=='let':
                    v=ex(n[1],ind);out.append(f'{pad}{nm(d+"."+s)}={v}');return ex(n[2],ind)
                if k=='case_of':
                    v=ex(n[1],ind);r=f't{ctr[0]}';ctr[0]+=1
                    out.append(f'{pad}if type({v}) is S: raise Touched')
                    out.append(f'{pad}if type({v}) is not K or {v}.ch!={n[2]!r}: {r}=c_none')
                    for j,(t,b) in enumerate(n[3]):
                        out.append(f'{pad}elif {v}.t=={t}:');q='    '*(ind+1)
                        out.append(f'{q}{nm(f"{d}.{s}.b{j}")}={v}.v')
                        e=ex(b,ind+1);out.append(f'{q}{r}={e}')
                    out.append(f'{pad}else: raise ValueError("uncovered")')
                    return r
                raise ValueError(k)
            def tmp(e,pad):
                r=f't{ctr[0]}';ctr[0]+=1;out.append(f'{pad}{r}={e}');return r
            r=ex(df['root'],1)
            memo='' if d in('rows','check') else '@functools.lru_cache(200000)\n'
            src.append(f"{memo}def f_{d}({','.join(nm(d+'.'+p) for p in df['parameters'])}):\n"+'\n'.join(out)+f'\n    return {r}')
        ns={'K':K,'S':S,'Touched':Touched,'length':length,'get':get,**{'o_'+k:v for k,v in OPS.items()},**{'c_'+k:v for k,v in CONST.items()}}
        exec('\n'.join(src),ns);self.f={d:ns['f_'+d] for d in D};self.ns=ns
    def __call__(self,x): return self.f['check'](x)

def val(j):                               # author's compact certificate form -> value
    if type(j) is int: return j
    if len(j)==3 and isinstance(j[0],str): return K(j[0],j[1],val(j[2]))
    return tuple(map(val,j))
